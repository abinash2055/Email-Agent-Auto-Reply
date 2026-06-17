import base64
import re
import io
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


# ── Attachment readers ──────────────────────────────────────────────────────

def _read_pdf_bytes(data: bytes) -> str:
    # ── Method 1: PyMuPDF via temp file (most reliable) ──
    try:
        import fitz
        import tempfile, os
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(data)
            tmp_path = tmp.name
        try:
            doc = fitz.open(tmp_path)
            text = "\n".join(page.get_text() for page in doc).strip()
            doc.close()
            if text:
                return text
        finally:
            os.unlink(tmp_path)
    except Exception:
        pass

    # ── Method 2: pdfplumber (great for tables & complex layouts) ──
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            text = "\n".join(
                page.extract_text() or "" for page in pdf.pages
            ).strip()
            if text:
                return text
    except Exception:
        pass

    # ── Method 3: pypdf (pure-python, no native deps) ──
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        text = "\n".join(
            page.extract_text() or "" for page in reader.pages
        ).strip()
        if text:
            return text
    except Exception:
        pass

    return "[PDF read error: all methods failed — file may be scanned/image-only]"


def _read_docx_bytes(data: bytes) -> str:
    try:
        from docx import Document
        doc = Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except Exception as e:
        return f"[DOCX read error: {e}]"


def _read_csv_bytes(data: bytes) -> str:
    """
    Read a CSV file and return a readable plain-text table.
    Tries UTF-8 first, then falls back to latin-1.
    Caps output at 100 rows to stay within LLM context limits.
    """
    try:
        import csv
        MAX_ROWS = 100

        text = None
        for encoding in ("utf-8", "utf-8-sig", "latin-1"):
            try:
                text = data.decode(encoding)
                break
            except UnicodeDecodeError:
                continue

        if text is None:
            return "[CSV read error: unable to decode file encoding]"

        reader = csv.reader(io.StringIO(text))
        rows = list(reader)

        if not rows:
            return "[CSV read error: file is empty]"

        header    = rows[0]
        data_rows = rows[1:MAX_ROWS + 1]
        truncated = len(rows) - 1 > MAX_ROWS

        # Calculate column widths for alignment
        col_widths = []
        for i in range(len(header)):
            col_max = len(str(header[i]))
            for r in data_rows:
                col_max = max(col_max, len(str(r[i])) if i < len(r) else 0)
            col_widths.append(col_max)

        def fmt_row(row):
            return " | ".join(
                str(row[i]).ljust(col_widths[i]) if i < len(row) else " " * col_widths[i]
                for i in range(len(header))
            )

        separator = "-+-".join("-" * w for w in col_widths)
        lines = [fmt_row(header), separator] + [fmt_row(r) for r in data_rows]

        if truncated:
            lines.append(f"... (showing first {MAX_ROWS} of {len(rows) - 1} rows)")

        return "\n".join(lines)

    except Exception as e:
        return f"[CSV read error: {e}]"


def _read_txt_bytes(data: bytes) -> str:
    """
    Read a plain-text file.
    Tries UTF-8 first, then latin-1.
    Caps output at 10,000 characters to stay within LLM context limits.
    """
    MAX_CHARS = 10_000
    try:
        text = None
        for encoding in ("utf-8", "utf-8-sig", "latin-1"):
            try:
                text = data.decode(encoding)
                break
            except UnicodeDecodeError:
                continue

        if text is None:
            return "[TXT read error: unable to decode file encoding]"

        text = text.strip()
        if not text:
            return "[TXT read error: file is empty]"

        truncated = len(text) > MAX_CHARS
        result = text[:MAX_CHARS]
        if truncated:
            result += f"\n\n... (truncated — showing first {MAX_CHARS} characters)"

        return result

    except Exception as e:
        return f"[TXT read error: {e}]"


def _extract_attachments(service, msg_id: str, payload: dict) -> list[dict]:
    """
    Recursively walk MIME parts and return a list of
    {"filename": str, "content": str} for supported file types.
    """
    supported = {
        # PDF
        "application/pdf":                                                         _read_pdf_bytes,
        # DOCX
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": _read_docx_bytes,
        "application/msword":                                                      _read_docx_bytes,
        # CSV  (mailers use several MIME types for .csv)
        "text/csv":                                                                _read_csv_bytes,
        "text/comma-separated-values":                                             _read_csv_bytes,
        "application/csv":                                                         _read_csv_bytes,
        "application/vnd.ms-excel":                                                _read_csv_bytes,
        # TXT
        "text/plain":                                                              _read_txt_bytes,
    }

    # Extension-based fallback (e.g. Gmail sends .csv as text/plain)
    ext_fallback = {
        ".csv":  _read_csv_bytes,
        ".pdf":  _read_pdf_bytes,
        ".doc":  _read_docx_bytes,
        ".docx": _read_docx_bytes,
        ".txt":  _read_txt_bytes,
    }

    attachments = []

    def _walk(parts):
        if not parts:
            return
        for part in parts:
            mime = part.get("mimeType", "")
            filename = part.get("filename", "")
            body = part.get("body", {})

            # Resolve reader: MIME-type first, then file extension
            reader = supported.get(mime)
            if reader is None and filename and "." in filename:
                ext = "." + filename.rsplit(".", 1)[-1].lower()
                reader = ext_fallback.get(ext)

            if reader is not None and (filename or body.get("attachmentId")):
                att_id = body.get("attachmentId")
                raw_data = body.get("data")

                if att_id:
                    att = service.users().messages().attachments().get(
                        userId="me", messageId=msg_id, id=att_id
                    ).execute()
                    raw_data = att.get("data", "")

                if raw_data:
                    file_bytes = base64.urlsafe_b64decode(raw_data + "==")
                    text = reader(file_bytes)
                    attachments.append({"filename": filename or "attachment", "content": text})

            # Recurse into nested parts
            _walk(part.get("parts", []))

    _walk(payload.get("parts", []))
    return attachments


# ── Body extraction ─────────────────────────────────────────────────────────

def _decode_body(data: str) -> str:
    """Base64url → plain string."""
    try:
        return base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="replace")
    except Exception:
        return ""


def _extract_plain_body(payload: dict) -> str:
    """
    Walk MIME parts to find text/plain; fall back to text/html → strip tags.
    Returns the best available human-readable body.
    """
    def _walk(parts, mime_target):
        for part in parts:
            if part.get("mimeType") == mime_target:
                data = part.get("body", {}).get("data", "")
                if data:
                    return _decode_body(data)
            nested = part.get("parts", [])
            if nested:
                result = _walk(nested, mime_target)
                if result:
                    return result
        return ""

    parts = payload.get("parts", [])

    # 1. Try text/plain first
    if payload.get("mimeType") == "text/plain":
        data = payload.get("body", {}).get("data", "")
        if data:
            return _decode_body(data)

    plain = _walk(parts, "text/plain")
    if plain:
        return plain

    # 2. Fall back to text/html → strip tags
    if payload.get("mimeType") == "text/html":
        data = payload.get("body", {}).get("data", "")
        if data:
            html = _decode_body(data)
            return re.sub(r"<[^>]+>", "", html).strip()

    html_body = _walk(parts, "text/html")
    if html_body:
        return re.sub(r"<[^>]+>", "", html_body).strip()

    return ""


# ── Public API ──────────────────────────────────────────────────────────────

def get_unread_emails(service) -> list[dict]:
    results = service.users().messages().list(
        userId="me",
        labelIds=["INBOX", "UNREAD"]
    ).execute()

    messages = results.get("messages", [])
    emails = []

    for msg in messages:
        msg_data = service.users().messages().get(
            userId="me",
            id=msg["id"],
            format="full"          # need full payload for body + attachments
        ).execute()

        payload = msg_data.get("payload", {})
        headers = payload.get("headers", [])

        subject = next((h["value"] for h in headers if h["name"] == "Subject"), "(No Subject)")
        sender  = next((h["value"] for h in headers if h["name"] == "From"),    "(Unknown Sender)")

        body = _extract_plain_body(payload) or msg_data.get("snippet", "")
        attachments = _extract_attachments(service, msg["id"], payload)

        emails.append({
            "id":          msg["id"],
            "subject":     subject,
            "sender":      sender,
            "body":        body,
            "attachments": attachments,   # list of {"filename", "content"}
        })

    return emails


def send_email(service, to: str, subject: str, message_html: str) -> None:
    """Send an HTML email with a plain-text fallback."""
    msg = MIMEMultipart("alternative")
    msg["to"]      = to
    msg["subject"] = "Re: " + subject

    plain_text = re.sub(r"<[^>]+>", "", message_html)
    plain_text = re.sub(r"\n{3,}", "\n\n", plain_text).strip()

    msg.attach(MIMEText(plain_text,    "plain", "utf-8"))
    msg.attach(MIMEText(message_html,  "html",  "utf-8"))

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(
        userId="me",
        body={"raw": raw}
    ).execute()


def mark_as_read(service, msg_id: str) -> None:
    service.users().messages().modify(
        userId="me",
        id=msg_id,
        body={"removeLabelIds": ["UNREAD"]}
    ).execute()