from apscheduler.schedulers.asyncio import AsyncIOScheduler
from email_reader import get_latest_emails, delete_emails_by_ids
from classifier import classify_email
from datetime import datetime

# this will be set from telegram_bot.py
bot = None
chat_id = None

async def check_interview_emails():
    """Runs every 5 minutes — alerts for upcoming interviews."""
    if not bot or not chat_id:
        return

    emails = get_latest_emails(20)
    today = datetime.now()

    for e in emails:
        result = classify_email(e["subject"], e["sender"], e["body"])

        if result["category"] == "Interview" and result["interview_date"] != "None":
            try:
                interview_dt = datetime.strptime(result["interview_date"], "%Y-%m-%d %H:%M")
                if interview_dt > today:
                    await bot.send_message(chat_id=chat_id, text=f"""
🚨 UPCOMING INTERVIEW ALERT!
📧 From: {e['sender']}
📌 Subject: {e['subject']}
📅 Interview Date: {result['interview_date']}
📝 Summary: {result['summary']}
""")
            except Exception:
                pass

async def send_morning_digest():
    """Runs every day at 8am — sends email summary."""
    if not bot or not chat_id:
        return

    emails = get_latest_emails(20)
    important = []
    interviews = []

    for e in emails:
        result = classify_email(e["subject"], e["sender"], e["body"])
        if result["category"] == "Important":
            important.append(f"• {e['subject']} — {result['summary']}")
        elif result["category"] == "Interview":
            interviews.append(f"• {e['subject']} — {result['interview_date']}")

    message = "🌅 Good Morning! Here's your email digest:\n\n"

    if interviews:
        message += "🎯 Upcoming Interviews:\n" + "\n".join(interviews) + "\n\n"
    if important:
        message += "⚡ Important Emails:\n" + "\n".join(important) + "\n\n"
    if not interviews and not important:
        message += "✅ No important emails or interviews today!"

    await bot.send_message(chat_id=chat_id, text=message)

async def auto_delete_promotions():
    """Runs every Sunday — deletes promotional emails."""
    if not bot or not chat_id:
        return

    emails = get_latest_emails(50)
    promo_ids = []

    for e in emails:
        result = classify_email(e["subject"], e["sender"], e["body"])
        if result["category"] == "Promotional":
            promo_ids.append(e["id"])

    if promo_ids:
        delete_emails_by_ids(promo_ids)
        await bot.send_message(chat_id=chat_id, text=f"🗑️ Auto deleted {len(promo_ids)} promotional emails!")

def start_scheduler(bot_instance, user_chat_id):
    global bot, chat_id
    bot = bot_instance
    chat_id = user_chat_id

    scheduler = AsyncIOScheduler()
    scheduler.add_job(check_interview_emails, "interval", minutes=5)
    scheduler.add_job(send_morning_digest, "cron", hour=8, minute=0)
    scheduler.add_job(auto_delete_promotions, "cron", day_of_week="sun", hour=9, minute=0)
    scheduler.start()
    print("⏰ Scheduler started!")
    return scheduler