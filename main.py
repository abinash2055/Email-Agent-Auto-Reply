import os
import time
import signal
import logging
from dotenv import load_dotenv

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from gmail_auth import gmail_login
from gmail_utils import get_unread_emails, send_email, mark_as_read
from llm import triage_email, generate_reply, extract_plain_preview

load_dotenv()

console = Console()

POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", 30))
RUNNING = True

stats = {"processed": 0, "replied": 0, "skipped": 0, "errors": 0}

logging.basicConfig(
    filename="agent.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def stop_agent(sig, frame):
    global RUNNING
    console.print("\n[bold red]Stopping Gmail Agent...[/bold red]")
    _print_stats()
    RUNNING = False


signal.signal(signal.SIGINT, stop_agent)


def _print_stats():
    console.print(Panel.fit(
        f"Processed : {stats['processed']}\n"
        f"Replied   : {stats['replied']}\n"
        f"Skipped   : {stats['skipped']}\n"
        f"Errors    : {stats['errors']}",
        title="Statistics",
        border_style="cyan"
    ))


def show_banner():
    console.print(Panel.fit(
        "🤖 Autonomous Gmail Assistant\n\n"
        "📧 Gmail API Connected\n"
        "🧠 LLM: llama-3.3-70b-versatile\n"
        "⚡ Powered by Groq\n"
        f"⏱ Polling every {POLL_INTERVAL} sec",
        title="Gmail AI Agent",
        border_style="green"
    ))


def run_agent():
    service = None
    show_banner()

    while RUNNING:
        try:
            if service is None:
                console.print("[yellow]Authenticating Gmail...[/yellow]")
                service = gmail_login()
                console.print("[green]Authentication Successful[/green]")

            emails = get_unread_emails(service)

            if not emails:
                console.print("[blue]No unread emails found[/blue]")
            else:
                console.print(f"\n[bold cyan]Found {len(emails)} unread email(s)[/bold cyan]")

                for email in emails:
                    stats["processed"] += 1

                    # ── Display incoming email info ──
                    table = Table(title="Incoming Email")
                    table.add_column("Field")
                    table.add_column("Value")
                    table.add_row("Sender",  email["sender"])
                    table.add_row("Subject", email["subject"])
                    table.add_row("Preview", email["body"][:120])

                    if email.get("attachments"):
                        names = ", ".join(a["filename"] for a in email["attachments"])
                        table.add_row("Attachments", names)

                    console.print(table)

                    # ── Triage ──
                    triage = triage_email(email)
                    should_reply = triage.get("should_reply", False)
                    reason       = triage.get("reason", "No reason provided")

                    if should_reply:
                        console.print(f"[green]REPLY[/green] | {reason}")

                        reply_html, rag_note = generate_reply(email)

                        # Show plain-text preview in terminal (not raw HTML)
                        preview = extract_plain_preview(reply_html)
                        if rag_note:
                            console.print(f"[magenta]RAG[/magenta] | {rag_note}")
                        console.print(Panel(
                            preview,
                            title="Generated Reply (preview)",
                            border_style="green"
                        ))

                        send_email(service, email["sender"], email["subject"], reply_html)
                        stats["replied"] += 1
                        logging.info(f"REPLIED | {email['sender']} | {email['subject']} | {rag_note}")

                    else:
                        console.print(f"[yellow]SKIP[/yellow] | {reason}")
                        stats["skipped"] += 1
                        logging.info(f"SKIPPED | {email['sender']} | {email['subject']}")

                    mark_as_read(service, email["id"])
                    console.print("[green]Marked as read[/green]")

                _print_stats()

            time.sleep(POLL_INTERVAL)

        except Exception as e:
            stats["errors"] += 1
            logging.error(str(e))
            console.print(f"[red]ERROR:[/red] {e}")
            service = None
            time.sleep(60)


if __name__ == "__main__":
    run_agent()