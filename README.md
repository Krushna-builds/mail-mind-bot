# 📧 Mail Mind Bot

A fully local AI-powered email assistant that reads, classifies, and manages your Gmail — controlled entirely through Telegram.

---

## 🏗️ Architecture

```
                        ┌─────────────────────────────────────┐
                        │            YOU                       │
                        │   types command in Telegram          │
                        └────────────────┬────────────────────┘
                                         │
                                         ▼
                        ┌─────────────────────────────────────┐
                        │         Telegram Bot                 │
                        │      python-telegram-bot             │
                        │   receives and handles commands      │
                        └────────────────┬────────────────────┘
                                         │
                                         ▼
                        ┌─────────────────────────────────────┐
                        │          security.py                 │
                        │   checks if user is authorized       │
                        │   blocks everyone except you         │
                        └────────────────┬────────────────────┘
                                         │
                                         ▼
                        ┌─────────────────────────────────────┐
                        │         email_reader.py              │
                        │   connects to Gmail via IMAP SSL     │
                        │   reads subject, sender, body        │
                        └────────────────┬────────────────────┘
                                         │
                                         ▼
                        ┌─────────────────────────────────────┐
                        │          classifier.py               │
                        │      qwen2.5-coder:7b via Ollama    │
                        │   classifies email into category     │
                        │   extracts interview date if any     │
                        │   scores priority 1-10               │
                        └────────────────┬────────────────────┘
                                         │
                                         ▼
                        ┌─────────────────────────────────────┐
                        │         telegram_bot.py              │
                        │   sends result back to you           │
                        └─────────────────────────────────────┘

                        ─────── Background Scheduler ───────

                        ┌─────────────────────────────────────┐
                        │           scheduler.py               │
                        │   APScheduler runs silently          │
                        │                                      │
                        │  ⏰ Every 5 mins                     │
                        │     → check for interview emails     │
                        │     → alert you instantly            │
                        │                                      │
                        │  🌅 Every day at 8am                 │
                        │     → send morning email digest      │
                        │                                      │
                        │  🗑️ Every Sunday at 9am              │
                        │     → auto delete promotional emails │
                        └─────────────────────────────────────┘
```

---

## 📁 Project Structure

```
mail-mind-bot/
├── telegram_bot.py     ← main entry point, all commands
├── email_reader.py     ← connects and reads Gmail
├── classifier.py       ← AI classifies emails
├── security.py         ← blocks unauthorized users
├── scheduler.py        ← cron jobs (auto tasks)
├── pyproject.toml      ← all dependencies (uv)
├── .env.example        ← example env file
└── .gitignore
```

---

## ⚡ Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.11+ | main language |
| uv | package manager |
| imaplib | reads Gmail (built into Python) |
| smtplib | deletes emails (built into Python) |
| python-telegram-bot | Telegram bot framework |
| APScheduler | cron jobs / scheduled tasks |
| Ollama | runs AI locally |
| qwen2.5-coder:7b | classifies and summarizes emails |
| python-dotenv | loads .env credentials |

---

## 🤖 Bot Commands

| Command | What it does |
|---|---|
| `/start` | starts the bot and scheduler |
| `/check` | reads and classifies your latest 5 emails |
| `/interviews` | shows only upcoming interview emails |
| `/digest` | shows today's email summary |
| `/deletepromo` | deletes all promotional emails |
| `/search <keyword>` | searches emails by keyword |

---

## 🚀 Setup & Run

### 1. Prerequisites

Install [Ollama](https://ollama.com) then pull the model:

```bash
ollama pull qwen2.5-coder:7b
```

### 2. Clone the project

```bash
git clone https://github.com/yourname/mail-mind-bot
cd mail-mind-bot
```

### 3. Install uv

```bash
# Mac/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 4. Install all dependencies

```bash
uv sync
```

### 5. Activate virtual environment

```bash
# Windows
.venv\Scripts\activate`

# Mac/Linux
source .venv/bin/activate
```

### 6. Create your `.env` file

Create a file called `.env` in the project folder:

```
GMAIL=your_gmail@gmail.com
GMAIL_APP_PASSWORD=your_app_password_here
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
ALLOWED_TELEGRAM_USERNAME=your_telegram_username
```

**How to get these:**

- **Gmail App Password** → Go to Google Account → Security → 2 Step Verification → App Passwords → generate one
- **Telegram Bot Token** → Open Telegram → search `@BotFather` → `/newbot` → copy the token
- **Telegram Username** → your Telegram username without the @

### 7. Run Ollama

```bash
ollama serve
```

### 8. Run the bot

```bash
python telegram_bot.py
```

Open Telegram, find your bot and type `/start` 🎉

---

## 🔒 Security

- Only **your Telegram username** can use the bot
- Anyone else who finds your bot gets blocked instantly
- Your Gmail credentials never leave your machine
- `.env` file is in `.gitignore` so it never gets pushed to GitHub

---

## ❓ FAQ

**Q: Does it need internet?**
Only to connect to Gmail and Telegram. The AI runs 100% locally!

**Q: Will it delete important emails?**
No! `/deletepromo` and the Sunday auto-delete only target emails classified as Promotional by the AI.

**Q: My friend wants to use it too?**
They need their own Gmail app password, Telegram bot token and their username in `.env`.