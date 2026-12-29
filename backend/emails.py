import email
import imaplib
import os
from email import policy
from email.utils import parseaddr


def get_unread(limit=5):
    address = os.getenv("GMAIL_ADDRESS")
    password = os.getenv("GMAIL_APP_PASSWORD")
    if not address or not password:
        return ["Gmail is not set up."]

    try:
        with imaplib.IMAP4_SSL("imap.gmail.com", timeout=30) as mail:
            mail.login(address, password)
            mail.select("INBOX", readonly=True)
            _, data = mail.search(None, "X-GM-RAW", '"is:unread category:primary -from:alibaba -subject:verification -subject:OTP newer_than:1d"')
            ids = data[0].split()
            items = [f"Unread: {len(ids)}"]

            for message_id in reversed(ids[-limit:]):
                _, parts = mail.fetch(message_id, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT)])")
                message = email.message_from_bytes(parts[0][1], policy=policy.default)
                name, sender = parseaddr(str(message["From"] or ""))
                items.append(f"- {name or sender}: {message['Subject'] or '(no subject)'}")

        return items
    except (imaplib.IMAP4.error, OSError):
        return ["Could not check Gmail."]
