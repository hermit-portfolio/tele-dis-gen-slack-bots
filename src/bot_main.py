# server_discord_telegram.py
import asyncio
import threading
import smtplib
from email.mime.text import MIMEText
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import discord
from telethon import TelegramClient, events

# --------------------------
# 🔐 Keys & Tokens
# --------------------------
DISCORD_TOKEN = "Token"

# Telegram
TELEGRAM_BOT_TOKEN = "Token"
api_id = "app_id"
api_hash = "Token"

# Gmail
SENDER_EMAIL = "......@gmail.com"
APP_PASSWORD = "gmail_app_password"
RECEIVER_EMAIL = "gmail.com@gmail.com"

# --------------------------
# Store messages
# --------------------------
messages = []

# --------------------------
# Gmail function
# --------------------------
def send_email(subject, body):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECEIVER_EMAIL
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
    except Exception as e:
        print(f"❌ Failed to send email: {e}")

# --------------------------
# FastAPI app
# --------------------------
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/messages")
def get_messages():
    return {"messages": list(reversed(messages))}

# --------------------------
# Discord Bot
# --------------------------
discord_intents = discord.Intents.default()
discord_intents.message_content = True
discord_client = discord.Client(intents=discord_intents)

@discord_client.event
async def on_ready():
    print(f"✅ Discord logged in as {discord_client.user}")

@discord_client.event
async def on_message(message):
    if message.author == discord_client.user:
        return

    username = message.author.name
    content = message.content

    messages.append({
        "platform": "Discord",
        "username": username,
        "user_message": content,
        "bot_reply": "N/A",
    })
    print(f"Discord | {username}: {content}")
    send_email(f"Discord Message from {username}", content)

def run_discord():
    asyncio.run(discord_client.start(DISCORD_TOKEN))

# --------------------------
# Telegram Bot
# --------------------------
telegram_client = TelegramClient("disbot_session", api_id, api_hash)

@telegram_client.on(events.NewMessage)
async def telegram_handler(event):
    sender = await event.get_sender()
    username = sender.username or sender.first_name
    message_text = event.message.message

    messages.append({
        "platform": "Telegram",
        "username": username,
        "user_message": message_text,
        "bot_reply": "N/A",
    })
    print(f"Telegram | {username}: {message_text}")
    send_email(f"Telegram Message from {username}", message_text)

def run_telegram():
    async def main():
        await telegram_client.start(bot_token=TELEGRAM_BOT_TOKEN)
        print("✅ Telegram bot started")
        await telegram_client.run_until_disconnected()
    asyncio.run(main())

# --------------------------
# Run all bots + FastAPI
# --------------------------
if __name__ == "__main__":
    import uvicorn

    threading.Thread(target=run_discord, daemon=True).start()
    threading.Thread(target=run_telegram, daemon=True).start()

    print("🚀 FastAPI running on http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
