from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv
from security import is_authorized, unauthorized_message
from email_reader import get_latest_emails, delete_emails_by_ids
from classifier import classify_email
from scheduler import start_scheduler
from datetime import datetime
import os

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await unauthorized_message(update)
        return
    # start scheduler with this chat id
    start_scheduler(context.bot, update.effective_chat.id)
    await update.message.reply_text("""
👋 Welcome to Mail Mind Bot!

Commands:
/check — check latest 5 emails
/interviews — show upcoming interviews
/digest — today's summary
/deletepromo — delete all promotional emails
/search <keyword> — search emails
""")

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await unauthorized_message(update)
        return

    await update.message.reply_text("📬 Checking your emails...")
    emails = get_latest_emails(5)

    for e in emails:
        result = classify_email(e["subject"], e["sender"], e["body"])
        await update.message.reply_text(f"""
📧 From: {e['sender']}
📌 Subject: {e['subject']}
🏷 Category: {result['category']}
⚡ Priority: {result['priority']}/10
📝 Summary: {result['summary']}
""")

async def interviews(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await unauthorized_message(update)
        return

    await update.message.reply_text("🔍 Searching for upcoming interviews...")
    emails = get_latest_emails(50)
    today = datetime.now()
    found = []

    for e in emails:
        result = classify_email(e["subject"], e["sender"], e["body"])
        if result["category"] == "Interview" and result["interview_date"] != "None":
            try:
                interview_dt = datetime.strptime(result["interview_date"], "%Y-%m-%d %H:%M")
                if interview_dt > today:
                    found.append({**e, **result, "dt": interview_dt})
            except Exception:
                pass

    if not found:
        await update.message.reply_text("📭 No upcoming interviews found!")
        return

    found.sort(key=lambda x: x["dt"])
    await update.message.reply_text(f"🎯 Found {len(found)} upcoming interview(s)!")

    for e in found:
        await update.message.reply_text(f"""
🚨 UPCOMING INTERVIEW!
📧 From: {e['sender']}
📌 Subject: {e['subject']}
📅 Date: {e['interview_date']}
📝 Summary: {e['summary']}
""")

async def digest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await unauthorized_message(update)
        return

    await update.message.reply_text("📊 Building your digest...")
    emails = get_latest_emails(20)

    important = []
    interviews_list = []
    promos = []

    for e in emails:
        result = classify_email(e["subject"], e["sender"], e["body"])
        if result["category"] == "Important":
            important.append(f"• {e['subject']}")
        elif result["category"] == "Interview":
            interviews_list.append(f"• {e['subject']} — {result['interview_date']}")
        elif result["category"] == "Promotional":
            promos.append(e["subject"])

    message = "📊 Your Email Digest:\n\n"
    if interviews_list:
        message += "🎯 Interviews:\n" + "\n".join(interviews_list) + "\n\n"
    if important:
        message += "⚡ Important:\n" + "\n".join(important) + "\n\n"
    message += f"🛍 Promotional emails: {len(promos)}\n"

    await update.message.reply_text(message)

async def deletepromo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await unauthorized_message(update)
        return

    await update.message.reply_text("🗑️ Finding promotional emails...")
    emails = get_latest_emails(50)
    promo_ids = []

    for e in emails:
        result = classify_email(e["subject"], e["sender"], e["body"])
        if result["category"] == "Promotional":
            promo_ids.append(e["id"])

    if not promo_ids:
        await update.message.reply_text("✅ No promotional emails found!")
        return

    delete_emails_by_ids(promo_ids)
    await update.message.reply_text(f"✅ Deleted {len(promo_ids)} promotional emails!")

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update):
        await unauthorized_message(update)
        return

    keyword = " ".join(context.args)
    if not keyword:
        await update.message.reply_text("Usage: /search <keyword>")
        return

    await update.message.reply_text(f"🔍 Searching for: {keyword}")
    emails = get_latest_emails(50)
    found = [e for e in emails if keyword.lower() in e["subject"].lower() or keyword.lower() in e["body"].lower()]

    if not found:
        await update.message.reply_text("📭 No emails found!")
        return

    for e in found[:5]:
        await update.message.reply_text(f"""
📧 From: {e['sender']}
📌 Subject: {e['subject']}
📅 Date: {e['date']}
""")

def run_bot():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("check", check))
    app.add_handler(CommandHandler("interviews", interviews))
    app.add_handler(CommandHandler("digest", digest))
    app.add_handler(CommandHandler("deletepromo", deletepromo))
    app.add_handler(CommandHandler("search", search))
    print("🤖 Mail Mind Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    run_bot()