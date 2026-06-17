import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def get_unread_emails(service):
    results = service.users().messages().list(
        userId="me",
        labelIds=["INBOX", "UNREAD"]
    ).execute()

    messages = results.get("messages", [])
    emails = []

    for msg in messages:
        msg_data = service.users().messages().get(
            userId="me",
            id=msg["id"]
        ).execute()

        headers = msg_data["payload"]["headers"]

        subject = next(h["value"] for h in headers if h["name"] == "Subject")
        sender = next(h["value"] for h in headers if h["name"] == "From")

        snippet = msg_data.get("snippet", "")

        emails.append({
            "id": msg["id"],
            "subject": subject,
            "sender": sender,
            "body": snippet
        })

    return emails


def send_email(service, to, subject, message_html):
    """
    Send an HTML email.
    `message_html` is expected to be a full HTML string.
    A plain-text fallback is stripped from it automatically.
    """
    msg = MIMEMultipart("alternative")
    msg["to"] = to
    msg["subject"] = "Re: " + subject

    # Plain-text fallback (strip tags naively; good enough for basic clients)
    import re
    plain_text = re.sub(r"<[^>]+>", "", message_html)
    plain_text = re.sub(r"\n{3,}", "\n\n", plain_text).strip()

    part_plain = MIMEText(plain_text, "plain", "utf-8")
    part_html = MIMEText(message_html, "html", "utf-8")

    # Attach plain first, HTML second (RFC 2046: last = preferred)
    msg.attach(part_plain)
    msg.attach(part_html)

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()

    service.users().messages().send(
        userId="me",
        body={"raw": raw}
    ).execute()


def mark_as_read(service, msg_id):
    service.users().messages().modify(
        userId="me",
        id=msg_id,
        body={"removeLabelIds": ["UNREAD"]}
    ).execute()