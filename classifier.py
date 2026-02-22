import ollama
from datetime import datetime

def classify_email(subject: str, sender: str, body: str) -> dict:
    today = datetime.now().strftime("%Y-%m-%d %H:%M")

    prompt = f"""You are a smart email classifier. Today is {today}.

Classify this email and extract info.

Categories:
- Interview: job interviews, interview invitations, hiring, recruitment, job offers
- Important: bills, payments, banking, urgent matters
- Promotional: marketing, sales, discounts, newsletters
- Social: social media notifications
- Spam: suspicious or unwanted emails

Email:
Sender: {sender}
Subject: {subject}
Body: {body[:500]}

Reply in this EXACT format and nothing else:
Category: <category>
Priority: <1-10>
Summary: <one line summary>
InterviewDate: <YYYY-MM-DD HH:MM if interview email and date found in body, else None>"""

    response = ollama.chat(
        model="qwen2.5-coder:7b",
        messages=[{"role": "user", "content": prompt}]
    )

    result = response["message"]["content"].strip()
    lines = result.split("\n")

    data = {}
    for line in lines:
        if ":" in line:
            key, _, value = line.partition(":")
            data[key.strip()] = value.strip()

    return {
        "category": data.get("Category", "Unknown"),
        "priority": int(data.get("Priority", 5)),
        "summary": data.get("Summary", "No summary"),
        "interview_date": data.get("InterviewDate", "None"),
    }