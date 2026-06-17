import os
import time
import signal
import logging
from dotenv import load_dotenv

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from gmail_auth import gmail_login
from gmail_utils import (
    get_unread_emails,
    send_email,
    mark_as_read
)
from llm import triage_email, generate_reply

load_dotenv()

console = Console()

POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", 30))
RUNNING = True

stats = {
    "processed": 0,
    "replied": 0,
    "skipped": 0,
    "errors": 0
}

logging.basicConfig(
    filename="agent.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


def stop_agent(sig, frame):
    global RUNNING

    console.print(
        "\n[bold red]Stopping Gmail Agent...[/bold red]"
    )

    console.print(
        f"""
Processed : {stats['processed']}
Replied   : {stats['replied']}
Skipped   : {stats['skipped']}
Errors    : {stats['errors']}
"""
    )

    RUNNING = False


signal.signal(signal.SIGINT, stop_agent)


def show_banner():
    console.print(
        Panel.fit(
            """
🤖 Autonomous Gmail Assistant

📧 Gmail API Connected
🧠 LLM: llama-3.3-70b-versatile
⚡ Powered by Groq
⏱ Polling every 30 sec
            """,
            title="Gmail AI Agent",
            border_style="green"
        )
    )


def show_stats():
    console.print(
        Panel.fit(
            f"""
Processed : {stats['processed']}
Replied   : {stats['replied']}
Skipped   : {stats['skipped']}
Errors    : {stats['errors']}
            """,
            title="Statistics",
            border_style="cyan"
        )
    )


def run_agent():
    service = None

    show_banner()

    while RUNNING:
        try:

            if service is None:
                console.print(
                    "[yellow]Authenticating Gmail...[/yellow]"
                )

                service = gmail_login()

                console.print(
                    "[green]Authentication Successful[/green]"
                )

            emails = get_unread_emails(service)

            if not emails:
                console.print(
                    "[blue]No unread emails found[/blue]"
                )

            else:
                console.print(
                    f"\n[bold cyan]Found {len(emails)} unread emails[/bold cyan]"
                )

                for email in emails:

                    stats["processed"] += 1

                    table = Table(
                        title="Incoming Email"
                    )

                    table.add_column("Field")
                    table.add_column("Value")

                    table.add_row(
                        "Sender",
                        email["sender"]
                    )

                    table.add_row(
                        "Subject",
                        email["subject"]
                    )

                    table.add_row(
                        "Preview",
                        email["body"][:120]
                    )

                    console.print(table)

                    triage = triage_email(email)

                    should_reply = triage.get(
                        "should_reply",
                        False
                    )

                    reason = triage.get(
                        "reason",
                        "No reason"
                    )

                    if should_reply:

                        console.print(
                            f"[green]REPLY[/green] | {reason}"
                        )

                        reply = generate_reply(email)

                        console.print(
                            Panel(
                                reply,
                                title="Generated Reply",
                                border_style="green"
                            )
                        )

                        send_email(
                            service,
                            email["sender"],
                            email["subject"],
                            reply
                        )

                        stats["replied"] += 1

                        logging.info(
                            f"REPLIED | {email['sender']} | {email['subject']}"
                        )

                    else:

                        console.print(
                            f"[yellow]SKIP[/yellow] | {reason}"
                        )

                        stats["skipped"] += 1

                        logging.info(
                            f"SKIPPED | {email['sender']} | {email['subject']}"
                        )

                    mark_as_read(
                        service,
                        email["id"]
                    )

                    console.print(
                        "[green]Marked as read[/green]"
                    )

                show_stats()

            time.sleep(POLL_INTERVAL)

        except Exception as e:

            stats["errors"] += 1

            logging.error(str(e))

            console.print(
                f"[red]ERROR:[/red] {e}"
            )

            service = None

            time.sleep(60)


if __name__ == "__main__":
    run_agent()
