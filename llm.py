# import os
# import json
# from langchain_groq import ChatGroq
# from langchain_core.messages import HumanMessage

# def get_llm():
#     return ChatGroq(
#         model="llama-3.3-70b-versatile",
#         api_key=os.getenv("GROQ_API_KEY")
#     )

# EMAIL_TEMPLATE = """
# <!DOCTYPE html>
# <html lang="en">
# <head>
#   <meta charset="UTF-8" />
#   <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
#   <style>
#     body {{
#       margin: 0;
#       padding: 0;
#       background-color: #f0f4f8;
#       font-family: 'Segoe UI', Arial, sans-serif;
#       color: #1a202c;
#     }}

#     .wrapper {{
#       max-width: 620px;
#       margin: 32px auto;
#       background: #ffffff;
#       border-radius: 12px;
#       overflow: hidden;
#       box-shadow: 0 4px 20px rgba(0,0,0,0.08);
#     }}

#     /* ── Header bar ── */
#     .header {{
#       background: linear-gradient(135deg, #2563eb 0%, #1e40af 100%);
#       padding: 28px 32px;
#       display: flex;
#       align-items: center;
#       gap: 14px;
#     }}
#     .header-icon {{
#       width: 40px;
#       height: 40px;
#       background: rgba(255,255,255,0.2);
#       border-radius: 50%;
#       display: flex;
#       align-items: center;
#       justify-content: center;
#       font-size: 20px;
#       line-height: 1;
#       padding: 0;
#     }}
#     .header-title {{
#       color: #ffffff;
#       font-size: 18px;
#       font-weight: 700;
#       letter-spacing: 0.3px;
#     }}
#     .header-sub {{
#       color: #bfdbfe;
#       font-size: 12px;
#       margin-top: 2px;
#     }}

#     /* ── Body content ── */
#     .body {{
#       padding: 32px;
#     }}

#     /* Highlighted subject box */
#     .subject-box {{
#       background: #eff6ff;
#       border-left: 4px solid #2563eb;
#       border-radius: 0 8px 8px 0;
#       padding: 12px 16px;
#       margin-bottom: 24px;
#       font-size: 13px;
#       color: #1e40af;
#       font-weight: 600;
#     }}
#     .subject-box .label {{
#       font-size: 10px;
#       text-transform: uppercase;
#       letter-spacing: 0.8px;
#       color: #93c5fd;
#       margin-bottom: 4px;
#     }}

#     /* Main message area */
#     .message {{
#       font-size: 15px;
#       line-height: 1.75;
#       color: #374151;
#       white-space: pre-wrap;
#     }}

#     /* Info / note box */
#     .info-box {{
#       margin: 28px 0 0;
#       background: #f0fdf4;
#       border: 1px solid #bbf7d0;
#       border-radius: 8px;
#       padding: 14px 18px;
#       display: flex;
#       align-items: flex-start;
#       gap: 12px;
#       font-size: 13px;
#       color: #166534;
#     }}
#     .info-box .icon {{
#       font-size: 16px;
#       flex-shrink: 0;
#       margin-top: 1px;
#     }}

#     /* ── Divider ── */
#     .divider {{
#       border: none;
#       border-top: 1px solid #e5e7eb;
#       margin: 28px 0;
#     }}

#     /* ── Signature box ── */
#     .signature-box {{
#       background: #1e293b;
#       border-radius: 8px;
#       padding: 16px 20px;
#       display: flex;
#       align-items: center;
#       gap: 14px;
#     }}
#     .sig-avatar {{
#       width: 42px;
#       height: 42px;
#       border-radius: 50%;
#       background: linear-gradient(135deg, #3b82f6, #8b5cf6);
#       display: flex;
#       align-items: center;
#       justify-content: center;
#       font-size: 18px;
#       color: #fff;
#       flex-shrink: 0;
#     }}
#     .sig-name {{
#       color: #f1f5f9;
#       font-size: 14px;
#       font-weight: 600;
#     }}
#     .sig-role {{
#       color: #94a3b8;
#       font-size: 12px;
#       margin-top: 2px;
#     }}

#     /* ── Footer ── */
#     .footer {{
#       background: #f8fafc;
#       padding: 16px 32px;
#       text-align: center;
#       font-size: 11px;
#       color: #94a3b8;
#       border-top: 1px solid #e2e8f0;
#     }}
#     .footer span {{
#       display: inline-block;
#       margin: 0 6px;
#     }}
#     .badge {{
#       display: inline-block;
#       background: #dbeafe;
#       color: #1d4ed8;
#       font-size: 10px;
#       font-weight: 700;
#       padding: 2px 8px;
#       border-radius: 999px;
#       letter-spacing: 0.5px;
#       vertical-align: middle;
#       margin-left: 6px;
#     }}
#   </style>
# </head>
# <body>
#   <div class="wrapper">

#     <!-- Header -->
#     <div class="header">
#       <div class="header-icon">✉️</div>
#       <div>
#         <div class="header-title">Gmail AI Assistant</div>
#         <div class="header-sub">Automated Reply &nbsp;·&nbsp; ASI Tech</div>
#       </div>
#     </div>

#     <!-- Body -->
#     <div class="body">

#       <!-- Subject tag -->
#       <div class="subject-box">
#         <div class="label">Regarding</div>
#         {subject}
#       </div>

#       <!-- Main message -->
#       <div class="message">{body}</div>

#       <!-- Auto-reply notice -->
#       <div class="info-box">
#         <span>
#           This reply was generated automatically.
#           If you need immediate human assistance, please reply directly or mark this message as urgent.
#         </span>
#       </div>

#       <hr class="divider" />

#       <!-- Signature -->
#       <div class="signature-box">
#         <div>
#           <div class="sig-name">ASI Tech<span class="badge">AI</span></div>
#           <div class="sig-role">via Gmail AI Agent</div>
#         </div>
#       </div>

#     </div><!-- /.body -->

#     <!-- Footer -->
#     <div class="footer">
#       <span>🤖 Gmail AI Agent</span>
#       <span>·</span>
#       <span>ASI Tech</span>
#       <span>·</span>
#       <span>This is an automated message</span>
#     </div>

#   </div>
# </body>
# </html>
# """


# def triage_email(email):
#     llm = get_llm()

#     prompt = f"""
# You are an Email Triage Engine.
# Your ONLY job is to decide whether an email requires a reply.
# You must NOT write replies.

# Rules:
# * Reply = true ONLY if the email contains:
#   * a question
#   * a request for action
#   * a requirement for human input
#   * a collaboration or business discussion
# * Reply = false if:
#   * newsletter / marketing / OTP / receipts / notifications
#   * automated system messages
#   * out-of-office replies with no new question

# IMPORTANT:
# * NEVER assume missing information.
# * NEVER generate email content.
# * NEVER hallucinate.
# * If unsure → set reply = true

# Output ONLY JSON:
# {{
# "should_reply": true,
# "reason": "short reason"
# }}

# Email Details:
# From: {email['sender']}
# Subject: {email['subject']}
# Body: {email['body']}
# """
#     response = llm.invoke([HumanMessage(content=prompt)])
#     try:
#         content = response.content.strip()
#         if content.startswith("```json"):
#             content = content[7:-3].strip()
#         elif content.startswith("```"):
#             content = content[3:-3].strip()
#         return json.loads(content)
#     except Exception as e:
#         print(f"Triage parse error: {e}")
#         return {"should_reply": True, "reason": "Error parsing triage; defaulting to true for safety."}


# def generate_reply(email):
#     llm = get_llm()

#     prompt = f"""
# You are a professional email writer.

# You will receive an email that already requires a reply.

# CRITICAL RULES:
# * Use ONLY information from the email.
# * NEVER invent facts, numbers, dates, or names.
# * NEVER use placeholders like [insert date].
# * If information is missing, ask a question instead of guessing.
# * Keep replies short, clear, and professional.
# * No unnecessary AI phrases.
# * Do NOT include a greeting or sign-off — those are added by the template.

# Style:
# * polite
# * direct
# * simple English

# Output:
# * ONLY the reply body text (no greeting, no sign-off, no JSON, no explanation)

# EMAIL DETAILS:
# From: {email['sender']}
# Subject: {email['subject']}
# Body: {email['body']}
# """
#     response = llm.invoke([HumanMessage(content=prompt)])
#     body_text = response.content.strip()

#     # Inject into the HTML template
#     html = EMAIL_TEMPLATE.format(
#         subject=email["subject"],
#         body=body_text
#     )
#     return html

import os
import re
import json
import html as html_lib
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

# ── LLM setup ───────────────────────────────────────────────────────────────

def get_llm():
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY")
    )


# ── No-reply / automated sender filter ─────────────────────────────────────

NO_REPLY_PATTERNS = [
    # Explicit no-reply prefixes
    r"^no[-_.]?reply@",
    r"^do[-_.]?not[-_.]?reply@",
    # Common automated local-parts
    r"^(notifications?|updates?|alerts?|system|automated?|automation|"
    r"robot|bot|newsletter|news|marketing|promotions?|offers?|campaign|"
    r"accounts?|security|verif(y|ication)|passwordreset|authentication|"
    r"billing|payments?|invoices?|receipts?|orders?|bookings?)@",
    # Well-known service no-reply addresses
    r"^no-reply@accounts\.google\.com$",
    r"^noreply@(github|linkedin|zoom|slack)\.com$",
    r"^notifications@github\.com$",
]

_NO_REPLY_RE = re.compile(
    "|".join(NO_REPLY_PATTERNS),
    re.IGNORECASE,
)


def is_no_reply(sender: str) -> bool:
    """
    Extract the email address from a 'Display Name <addr>' string and
    test it against the no-reply pattern list.
    """
    match = re.search(r"<([^>]+)>", sender)
    address = match.group(1).strip() if match else sender.strip()
    local_part_and_domain = address.lower()
    return bool(_NO_REPLY_RE.search(local_part_and_domain))


# ── HTML template ────────────────────────────────────────────────────────────

EMAIL_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <style>
    body {{
      margin: 0;
      padding: 0;
      background-color: #f0f4f8;
      font-family: 'Segoe UI', Arial, sans-serif;
      color: #1a202c;
    }}
    .wrapper {{
      max-width: 620px;
      margin: 32px auto;
      background: #ffffff;
      border-radius: 12px;
      overflow: hidden;
      box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    }}
    .header {{
      background: linear-gradient(135deg, #2563eb 0%, #1e40af 100%);
      padding: 28px 32px;
      display: flex;
      align-items: center;
      gap: 14px;
    }}
    .header-icon {{
      width: 40px; height: 40px;
      background: rgba(255,255,255,0.2);
      border-radius: 50%;
      display: flex; align-items: center; justify-content: center;
      font-size: 20px;
    }}
    .header-title {{ color:#fff; font-size:18px; font-weight:700; }}
    .header-sub   {{ color:#bfdbfe; font-size:12px; margin-top:2px; }}
    .body {{ padding: 32px; }}
    .subject-box {{
      background:#eff6ff; border-left:4px solid #2563eb;
      border-radius:0 8px 8px 0; padding:12px 16px; margin-bottom:24px;
      font-size:13px; color:#1e40af; font-weight:600;
    }}
    .subject-box .label {{
      font-size:10px; text-transform:uppercase; letter-spacing:0.8px;
      color:#93c5fd; margin-bottom:4px;
    }}
    .message {{ font-size:15px; line-height:1.75; color:#374151; white-space:pre-wrap; }}
    .attachment-box {{
      margin-top: 24px;
      background: #fefce8;
      border: 1px solid #fde68a;
      border-radius: 8px;
      padding: 14px 18px;
      font-size: 13px;
      color: #92400e;
    }}
    .attachment-box .att-title {{
      font-weight: 700;
      margin-bottom: 6px;
    }}
    .info-box {{
      margin:28px 0 0; background:#f0fdf4; border:1px solid #bbf7d0;
      border-radius:8px; padding:14px 18px; font-size:13px; color:#166534;
    }}
    .divider {{ border:none; border-top:1px solid #e5e7eb; margin:28px 0; }}
    .signature-box {{
      background:#1e293b; border-radius:8px; padding:16px 20px;
      display:flex; align-items:center; gap:14px;
    }}
    .sig-name {{ color:#f1f5f9; font-size:14px; font-weight:600; }}
    .sig-role {{ color:#94a3b8; font-size:12px; margin-top:2px; }}
    .badge {{
      display:inline-block; background:#dbeafe; color:#1d4ed8;
      font-size:10px; font-weight:700; padding:2px 8px; border-radius:999px;
      letter-spacing:0.5px; vertical-align:middle; margin-left:6px;
    }}
    .footer {{
      background:#f8fafc; padding:16px 32px; text-align:center;
      font-size:11px; color:#94a3b8; border-top:1px solid #e2e8f0;
    }}
  </style>
</head>
<body>
  <div class="wrapper">
    <div class="header">
      <div class="header-icon">✉️</div>
      <div>
        <div class="header-title">Gmail AI Assistant</div>
        <div class="header-sub">Automated Reply &nbsp;·&nbsp; ASI Tech</div>
      </div>
    </div>
    <div class="body">
      <div class="subject-box">
        <div class="label">Regarding</div>
        {subject}
      </div>
      <div class="message">{body}</div>
      {attachment_section}
      <div class="info-box">
        This reply was generated automatically.
        If you need immediate human assistance, please reply directly or mark this message as urgent.
      </div>
      <hr class="divider" />
      <div class="signature-box">
        <div>
          <div class="sig-name">ASI Tech<span class="badge">AI</span></div>
          <div class="sig-role">via Gmail AI Agent</div>
        </div>
      </div>
    </div>
    <div class="footer">
      🤖 Gmail AI Agent &nbsp;·&nbsp; ASI Tech &nbsp;·&nbsp; This is an automated message
    </div>
  </div>
</body>
</html>
"""


def _build_attachment_section(attachments: list[dict]) -> str:
    """Render a small summary block listing which files were read."""
    if not attachments:
        return ""
    items = "".join(
        f"<div>📎 {html_lib.escape(a['filename'])}</div>"
        for a in attachments
    )
    return f"""
    <div class="attachment-box">
      <div class="att-title">📂 Attachments read by AI:</div>
      {items}
    </div>
    """


# ── Triage ───────────────────────────────────────────────────────────────────

def triage_email(email: dict) -> dict:
    """
    Fast no-reply check first; only call LLM when necessary.
    Returns {"should_reply": bool, "reason": str}
    """
    if is_no_reply(email["sender"]):
        return {
            "should_reply": False,
            "reason": "Sender is a no-reply / automated address."
        }

    llm = get_llm()

    attachment_note = ""
    if email.get("attachments"):
        names = ", ".join(a["filename"] for a in email["attachments"])
        attachment_note = f"\nAttachments present: {names}"

    prompt = f"""
You are an Email Triage Engine.
Your ONLY job is to decide whether an email requires a reply.
You must NOT write replies.

Rules:
* Reply = true ONLY if the email contains:
  - a question
  - a request for action
  - a requirement for human input
  - a collaboration or business discussion
  - a file/document sent for review or feedback
* Reply = false if:
  - newsletter / marketing / OTP / receipts / notifications
  - automated system messages
  - out-of-office replies with no new question

IMPORTANT:
* NEVER assume missing information.
* NEVER generate email content.
* If unsure → set reply = true

Output ONLY JSON:
{{
  "should_reply": true,
  "reason": "short reason"
}}

Email Details:
From: {email['sender']}
Subject: {email['subject']}
Body: {email['body']}{attachment_note}
"""
    response = llm.invoke([HumanMessage(content=prompt)])
    try:
        content = response.content.strip()
        if content.startswith("```"):
            content = re.sub(r"^```[a-z]*\n?", "", content)
            content = re.sub(r"\n?```$", "", content)
        return json.loads(content)
    except Exception as e:
        print(f"Triage parse error: {e}")
        return {"should_reply": True, "reason": "Parse error — defaulting to reply."}


# ── Reply generation ─────────────────────────────────────────────────────────

def generate_reply(email: dict) -> str:
    """
    Generate an HTML reply. Attachment contents are injected into the prompt
    so the LLM can reference them in its response.
    """
    llm = get_llm()

    attachment_context = ""
    if email.get("attachments"):
        parts = []
        for att in email["attachments"]:
            snippet = att["content"][:2000]   # cap per file to stay within context
            parts.append(f"--- File: {att['filename']} ---\n{snippet}")
        attachment_context = "\n\nATTACHMENT CONTENTS:\n" + "\n\n".join(parts)

    prompt = f"""
You are a professional email writer.

You will receive an email that already requires a reply.
If attachments are provided, acknowledge them and reference relevant details from their content.

CRITICAL RULES:
* Use ONLY information from the email and attachments below.
* NEVER invent facts, numbers, dates, or names.
* NEVER use placeholders like [insert date].
* If information is missing, ask a clarifying question instead of guessing.
* Keep replies short, clear, and professional.
* No unnecessary AI phrases.
* Do NOT include a greeting or sign-off — those are added by the template.

Style: polite · direct · simple English

Output: ONLY the reply body text (no greeting, no sign-off, no JSON, no explanation)

EMAIL DETAILS:
From: {email['sender']}
Subject: {email['subject']}
Body: {email['body']}{attachment_context}
"""
    response = llm.invoke([HumanMessage(content=prompt)])
    body_text = response.content.strip()

    # Safely escape dynamic values before injecting into template
    safe_subject = html_lib.escape(email["subject"])
    safe_body    = html_lib.escape(body_text)
    att_section  = _build_attachment_section(email.get("attachments", []))

    html = EMAIL_TEMPLATE.format(
        subject=safe_subject,
        body=safe_body,
        attachment_section=att_section,
    )
    return html


# ── Plain-text preview (for terminal display) ────────────────────────────────

def extract_plain_preview(html: str, max_chars: int = 300) -> str:
    """Strip HTML tags to get a readable terminal preview."""
    text = re.sub(r"<[^>]+>", "", html)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text[:max_chars] + ("…" if len(text) > max_chars else "")