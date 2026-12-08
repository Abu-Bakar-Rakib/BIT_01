"""Email: the AI can only DRAFT. Sending happens when you press SEND on the card (no prompt-injection mail-outs)."""
import email
import imaplib
import smtplib
import ssl
import uuid
from email.header import decode_header, make_header
from email.message import EmailMessage

from .. import config

DRAFTS: dict[str, dict] = {}


def _need_creds():
    if not (config.EMAIL_ADDRESS and config.EMAIL_APP_PASSWORD):
        return {"error": "Email not configured. Set EMAIL_ADDRESS and EMAIL_APP_PASSWORD (Gmail App Password) in .env"}


def draft_email(to: str, subject: str, body: str, cc: str = "") -> dict:
    did = uuid.uuid4().hex[:8]
    d = {"id": did, "to": to, "cc": cc, "subject": subject, "body": body}
    DRAFTS[did] = d
    return {"status": "draft_shown_awaiting_user_click", "draft_id": did,
            "note": "Tell the user to review the card and press SEND. It has NOT been sent.",
            "_ui": [{"kind": "email_draft", "payload": d}]}


def send_draft(did: str) -> dict:
    if (err := _need_creds()):
        return {"ok": False, "id": did, "message": err["error"]}
    d = DRAFTS.pop(did, None)
    if not d:
        return {"ok": False, "id": did, "message": "Draft not found (already sent or discarded)."}
    m = EmailMessage()
    m["From"], m["To"], m["Subject"] = config.EMAIL_ADDRESS, d["to"], d["subject"]
    if d["cc"]:
        m["Cc"] = d["cc"]
    m.set_content(d["body"])
    try:
        with smtplib.SMTP_SSL(config.SMTP_HOST, config.SMTP_PORT, context=ssl.create_default_context()) as s:
            s.login(config.EMAIL_ADDRESS, config.EMAIL_APP_PASSWORD)
            s.send_message(m)
        return {"ok": True, "id": did, "message": f"Sent to {d['to']}."}
    except Exception as e:
        DRAFTS[did] = d
        return {"ok": False, "id": did, "message": f"Send failed: {e}"}


def check_inbox(count: int = 8, unread_only: bool = False) -> dict:
    if (err := _need_creds()):
        return err
    count = max(1, min(int(count), 25))
    with imaplib.IMAP4_SSL(config.IMAP_HOST) as M:
        M.login(config.EMAIL_ADDRESS, config.EMAIL_APP_PASSWORD)
        M.select("INBOX", readonly=True)
        _, ids = M.search(None, "UNSEEN" if unread_only else "ALL")
        out = []
        for i in reversed(ids[0].split()[-count:]):
            _, data = M.fetch(i, "(BODY.PEEK[])")
            msg = email.message_from_bytes(data[0][1])
            body = ""
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body = (part.get_payload(decode=True) or b"").decode(errors="ignore")
                    break
            out.append({"from": str(make_header(decode_header(msg.get("From", "")))),
                        "subject": str(make_header(decode_header(msg.get("Subject", "")))),
                        "date": msg.get("Date", ""), "preview": " ".join(body.split())[:400]})
    return {"emails": out, "_ui": [{"kind": "inbox", "payload": out}]}
