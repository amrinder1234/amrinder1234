import re
from dataclasses import dataclass, field
from datetime import datetime
from html import unescape


@dataclass
class Email:
    id: str
    subject: str
    sender_name: str
    sender_email: str
    received_at: datetime
    body_preview: str
    body_text: str
    to_recipients: list[str] = field(default_factory=list)
    cc_recipients: list[str] = field(default_factory=list)
    conversation_id: str = ""
    importance: str = "normal"
    is_direct: bool = False
    has_user_replied: bool = False
    needs_reply: bool = False
    reply_score: float = 0.0
    reply_reasons: list[str] = field(default_factory=list)


def strip_html(html):
    text = re.sub(r"<br\s*/?>", "\n", html, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    return unescape(text).strip()


def parse_email(raw, user_email):
    from_data = raw.get("from", {}).get("emailAddress", {})
    to_list = [r["emailAddress"]["address"].lower() for r in raw.get("toRecipients", [])]
    cc_list = [r["emailAddress"]["address"].lower() for r in raw.get("ccRecipients", [])]

    body_html = raw.get("body", {}).get("content", "")
    body_text = strip_html(body_html) if body_html else raw.get("bodyPreview", "")

    received_str = raw.get("receivedDateTime", "")
    try:
        received_at = datetime.fromisoformat(received_str.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        received_at = datetime.now()

    return Email(
        id=raw.get("id", ""),
        subject=raw.get("subject", "(No subject)"),
        sender_name=from_data.get("name", ""),
        sender_email=from_data.get("address", "").lower(),
        received_at=received_at,
        body_preview=raw.get("bodyPreview", ""),
        body_text=body_text,
        to_recipients=to_list,
        cc_recipients=cc_list,
        conversation_id=raw.get("conversationId", ""),
        importance=raw.get("importance", "normal"),
        is_direct=user_email.lower() in to_list,
    )


def fetch_unread_emails(client, top=25):
    user_email = client.get_user_email()
    raw_emails = client.get_unread_emails(top=top)
    return [parse_email(raw, user_email) for raw in raw_emails]
