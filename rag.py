"""
rag.py — RAG system for Gmail AI Agent
=======================================
Three knowledge bases (ChromaDB collections), one per domain:
  - tech       → https://aasiiitech.com/
  - ecommerce  → https://ecommerce.aasiiitech.com/
  - logistics  → https://website.aasiiitech.com/

Flow:
  1. Classify email topic → pick collection
  2. Query collection for relevant chunks
  3. If collection is empty OR similarity score too low → scrape site, chunk,
     embed, store, then re-query
  4. Return context string to inject into LLM reply prompt
"""

import re
import time
import logging
import requests
import chromadb

from bs4 import BeautifulSoup
from sentence_transformers import SentenceTransformer

# ── Constants 

DOMAIN_CONFIG = {
    "tech": {
        "url":         "https://aasiiitech.com/",
        "collection":  "tech_knowledge",
        "keywords":    ["tech", "technology", "software", "hardware", "it", "development",
                        "programming", "cloud", "ai", "machine learning", "cybersecurity",
                        "network", "database", "api", "web", "app", "digital"],
    },
    "ecommerce": {
        "url":         "https://ecommerce.aasiiitech.com/",
        "collection":  "ecommerce_knowledge",
        "keywords":    ["ecommerce", "e-commerce", "shop", "store", "product", "order",
                        "cart", "payment", "shipping", "delivery", "buy", "sell",
                        "invoice", "purchase", "price", "discount", "refund", "return"],
    },
    "logistics": {
        "url":         "https://website.aasiiitech.com/",
        "collection":  "logistics_knowledge",
        "keywords":    ["logistics", "supply chain", "warehouse", "freight", "cargo",
                        "tracking", "dispatch", "fleet", "transport", "courier",
                        "shipment", "inventory", "distribution", "route"],
    },
}

CHUNK_SIZE        = 400    # characters per chunk
CHUNK_OVERLAP     = 80     # overlap between chunks
TOP_K             = 4      # chunks to retrieve
MIN_SCORE         = 0.35   # cosine similarity threshold (below = re-scrape)
SCRAPE_TIMEOUT    = 15     # seconds per HTTP request
MAX_PAGES         = 100     # max internal pages to crawl per site
CHROMA_PATH       = "./chroma_db"   # persisted on disk

# ── Singleton helpers 

_embed_model  = None
_chroma_client = None

def _get_embed_model() -> SentenceTransformer:
    global _embed_model
    if _embed_model is None:
        _embed_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embed_model


def _get_chroma() -> chromadb.PersistentClient:
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
    return _chroma_client


def _get_collection(name: str):
    return _get_chroma().get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )


# ── Text chunking 

def _chunk_text(text: str) -> list[str]:
    """
    Split text into overlapping chunks of ~CHUNK_SIZE characters,
    breaking on sentence boundaries where possible.
    """
    # Normalise whitespace
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []

    chunks = []
    start  = 0

    while start < len(text):
        end = start + CHUNK_SIZE

        if end >= len(text):
            chunks.append(text[start:].strip())
            break

        # Try to break at a sentence boundary (. ! ?)
        boundary = max(
            text.rfind(". ", start, end),
            text.rfind("! ", start, end),
            text.rfind("? ", start, end),
        )
        if boundary == -1 or boundary <= start:
            boundary = text.rfind(" ", start, end)
        if boundary == -1 or boundary <= start:
            boundary = end

        chunks.append(text[start:boundary + 1].strip())
        start = boundary + 1 - CHUNK_OVERLAP

    return [c for c in chunks if len(c) > 30]


# ── Web scraping 

def _fetch_page(url: str) -> tuple[str, list[str]]:
    """
    Fetch one page. Returns (clean_text, internal_links).
    """
    try:
        resp = requests.get(
            url,
            timeout=SCRAPE_TIMEOUT,
            headers={"User-Agent": "Mozilla/5.0 (compatible; GmailAIAgent/1.0)"},
        )
        resp.raise_for_status()
    except Exception as e:
        logging.warning(f"[RAG] fetch failed {url}: {e}")
        return "", []

    soup = BeautifulSoup(resp.text, "html.parser")

    # Remove noise
    for tag in soup(["script", "style", "nav", "footer", "header",
                     "aside", "form", "iframe", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator=" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()

    # Collect internal links
    base = re.match(r"https?://[^/]+", url).group()
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("/"):
            href = base + href
        if href.startswith(base) and href not in (url,):
            links.append(href)

    return text, list(set(links))


def _scrape_site(base_url: str) -> list[str]:
    """
    BFS crawl of a site up to MAX_PAGES. Returns all text chunks.
    """
    logging.info(f"[RAG] scraping {base_url}")
    visited = set()
    queue   = [base_url]
    all_chunks: list[str] = []

    while queue and len(visited) < MAX_PAGES:
        url = queue.pop(0)
        if url in visited:
            continue
        visited.add(url)

        text, links = _fetch_page(url)
        if text:
            all_chunks.extend(_chunk_text(text))

        for link in links:
            if link not in visited:
                queue.append(link)

        time.sleep(0.3)   # polite crawl delay

    logging.info(f"[RAG] scraped {len(visited)} page(s), {len(all_chunks)} chunks")
    return all_chunks


# ── Indexing 

def _index_chunks(collection, chunks: list[str], source_url: str) -> None:
    """Embed and upsert chunks into ChromaDB."""
    model = _get_embed_model()

    # Batch embed (faster than one-by-one)
    embeddings = model.encode(chunks, show_progress_bar=False).tolist()

    ids       = [f"{source_url}::{i}" for i in range(len(chunks))]
    metadatas = [{"source": source_url, "chunk_index": i} for i in range(len(chunks))]

    # ChromaDB upsert in batches of 500
    BATCH = 500
    for i in range(0, len(chunks), BATCH):
        collection.upsert(
            ids=ids[i:i + BATCH],
            embeddings=embeddings[i:i + BATCH],
            documents=chunks[i:i + BATCH],
            metadatas=metadatas[i:i + BATCH],
        )

    logging.info(f"[RAG] indexed {len(chunks)} chunks into '{collection.name}'")


# ── Domain classifier 

def _classify_domain(email: dict) -> str | None:
    """
    Score each domain by keyword hits in subject + body.
    Returns the best-matching domain key or None if no match.
    """
    text = (email.get("subject", "") + " " + email.get("body", "")).lower()

    scores = {}
    for domain, cfg in DOMAIN_CONFIG.items():
        scores[domain] = sum(1 for kw in cfg["keywords"] if kw in text)

    best_domain = max(scores, key=scores.get)
    return best_domain if scores[best_domain] > 0 else None


# ── Core RAG query 

def query_rag(email: dict) -> dict:
    """
    Main entry point called from llm.py.

    Returns:
    {
        "domain":   str | None,
        "context":  str,          # text to inject into LLM prompt
        "source":   str,          # URL that was used
        "scraped":  bool,         # True if fresh scrape was done
    }
    """
    domain = _classify_domain(email)

    if domain is None:
        return {"domain": None, "context": "", "source": "", "scraped": False}

    cfg        = DOMAIN_CONFIG[domain]
    collection = _get_collection(cfg["collection"])
    model      = _get_embed_model()

    query_text = email.get("subject", "") + " " + email.get("body", "")
    query_vec  = model.encode([query_text])[0].tolist()

    scraped = False

    # ── Helper: safe query (guards against empty collection) 

    def _safe_query():
        count = collection.count()
        if count == 0:
            return [], []
        n = min(TOP_K, count)
        res = collection.query(
            query_embeddings=[query_vec],
            n_results=n,
            include=["documents", "distances"],
        )
        docs_     = res["documents"][0] if res["documents"] else []
        distances_= res["distances"][0]  if res["distances"] else []
        return docs_, distances_

    # ── Check if collection has data; scrape if empty 

    if collection.count() == 0:
        logging.info(f"[RAG] collection '{cfg['collection']}' empty — scraping")
        chunks = _scrape_site(cfg["url"])
        if chunks:
            _index_chunks(collection, chunks, cfg["url"])
        scraped = True

    # ── First query 

    docs, distances = _safe_query()

    # Guard: if scrape yielded nothing, return empty context
    if not docs:
        logging.warning(f"[RAG] no chunks available for '{cfg['collection']}' after scrape")
        return {"domain": domain, "context": "", "source": cfg["url"], "scraped": scraped}

    # distances in cosine space: 0 = identical, 2 = opposite
    # convert to similarity: 1 - (distance / 2)
    similarities = [1 - (d / 2) for d in distances]
    best_sim     = max(similarities) if similarities else 0

    # ── Re-scrape if best match is too weak 
    
    if best_sim < MIN_SCORE and not scraped:
        logging.info(
            f"[RAG] best similarity {best_sim:.2f} < {MIN_SCORE} — re-scraping {cfg['url']}"
        )
        chunks = _scrape_site(cfg["url"])
        if chunks:
            _index_chunks(collection, chunks, cfg["url"])
        scraped = True

        # Re-query after fresh scrape
        docs, distances = _safe_query()
        similarities    = [1 - (d / 2) for d in distances]

    # ── Build context string 
    # Only include chunks above MIN_SCORE
    relevant = [
        doc for doc, sim in zip(docs, similarities)
        if sim >= MIN_SCORE
    ]

    if relevant:
        context = "\n\n---\n\n".join(relevant)
    else:
        context = ""

    return {
        "domain":  domain,
        "context": context,
        "source":  cfg["url"],
        "scraped": scraped,
    }


# ── Manual refresh utility 

def refresh_domain(domain: str) -> None:
    """
    Force re-scrape and re-index a domain. Useful for CLI maintenance:
        python3 -c "from rag import refresh_domain; refresh_domain('tech')"
    """
    if domain not in DOMAIN_CONFIG:
        raise ValueError(f"Unknown domain '{domain}'. Choose from: {list(DOMAIN_CONFIG)}")

    cfg        = DOMAIN_CONFIG[domain]
    collection = _get_collection(cfg["collection"])

    # Clear existing data
    existing_ids = collection.get()["ids"]
    if existing_ids:
        collection.delete(ids=existing_ids)
        logging.info(f"[RAG] cleared {len(existing_ids)} chunks from '{cfg['collection']}'")

    chunks = _scrape_site(cfg["url"])
    if chunks:
        _index_chunks(collection, chunks, cfg["url"])
        print(f"[RAG] refreshed '{domain}' — {len(chunks)} chunks indexed")
    else:
        print(f"[RAG] no content scraped from {cfg['url']}")