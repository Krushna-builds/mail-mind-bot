from dotenv import load_dotenv
import os

load_dotenv()

ALLOWED_USERNAME = os.getenv("ALLOWED_TELEGRAM_USERNAME")

def is_authorized(update) -> bool:
    username = update.effective_user.username
    if username != ALLOWED_USERNAME:
        return False
    return True

async def unauthorized_message(update):
    await update.message.reply_text("⛔ You are not authorized to use this bot!")