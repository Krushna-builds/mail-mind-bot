import imaplib
import email
from email.header import decode_header
from dotenv import load_dotenv
import os

load_dotenv()

GMAIL = os.getenv("GMAIL")
PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

def connect_to_gmail():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(GMAIL, PASSWORD)
    return mail

def decode_subject(subject):
    decoded, encoding = decode_header(subject)[0]
    if isinstance(decoded, bytes):
        return decoded.decode(encoding or "utf-8", errors="ignore")
    return decoded

def get_body(msg):
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                body = part.get_payload(decode=True).decode(errors="ignore")
                break
    else:
        body = msg.get_payload(decode=True).decode(errors="ignore")
    return body[:2000]

def get_latest_emails(count=20):
    mail = connect_to_gmail()
    mail.select("inbox")
    _, messages = mail.search(None, "ALL")
    email_ids = messages[0].split()
    latest = email_ids[-count:]

    emails = []
    for eid in reversed(latest):
        _, msg_data = mail.fetch(eid, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])
        subject = decode_subject(msg["subject"] or "No Subject")
        sender = msg["from"]
        date = msg["date"]
        body = get_body(msg)

        emails.append({
            "id": eid,
            "subject": subject,
            "sender": sender,
            "date": date,
            "body": body,
        })

    mail.logout()
    return emails

def delete_emails_by_ids(email_ids: list):
    mail = connect_to_gmail()
    mail.select("inbox")
    for eid in email_ids:
        mail.store(eid, "+FLAGS", "\\Deleted")
    mail.expunge()
    mail.logout()