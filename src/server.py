from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from google import genai
import smtplib
from email.mime.text import MIMEText
import threading

# --------------------------
# 🔐 API Keys and Tokens
# --------------------------
SLACK_BOT_TOKEN = "xoxb"
SLACK_APP_TOKEN = "xapp-1-"
SENDER_EMAIL = ".."
APP_PASSWORD =".."
RECEIVER_EMAIL = ".."
GEMINI_API_KEY = ".."

# --------------------------
# ⚙️ Initialize Clients
# --------------------------
app = App(token=SLACK_BOT_TOKEN)
gemini = genai.Client(api_key=GEMINI_API_KEY)

# Store messages for React frontend
messages = []

# --------------------------
# 📧 Gmail Send Function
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
            print("📨 Email sent successfully!")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")

# --------------------------
# 💬 Slack Event Handler
# --------------------------
@app.event("message")
def handle_message(event, say):
    if "bot_id" in event:
        return  # ignore bot’s own messages

    user_id = event.get("user")
    text = event.get("text")

    # Get username
    try:
        user_info = app.client.users_info(user=user_id)
        username = user_info["user"]["profile"].get("display_name") or user_info["user"]["real_name"]
    except Exception:
        username = f"Unknown User ({user_id})"

    print(f"💬 Received from {username}: {text}")

    # Gemini response
    try:
        response = gemini.models.generate_content(model="gemini-2.5-flash", contents=text)
        answer = response.text.strip()
    except Exception as e:
        answer = f"Gemini error: {e}"

    say(f"*{username}*, Gemini says:\n{answer}")

    # Save message for React dashboard
    messages.append({
        "platform": "Slack",
        "username": username,
        "user_message": text,
        "ai_reply": answer,
    })

    # Send email
    subject = f"New Slack message from {username}"
    body = f"User message: {text}\n\nGemini's reply:\n{answer}"
    send_email(subject, body)


# --------------------------
# 🌐 FastAPI Server for React
# --------------------------
from fastapi import FastAPI
api = FastAPI()

api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@api.get("/api/messages")
def get_messages():
    return {"messages": messages}


# --------------------------
# 🚀 Run both Slack bot + API
# --------------------------
def start_slack_bot():
    print("🤖 Slack Bot started...")
    SocketModeHandler(app, SLACK_APP_TOKEN).start()

if __name__ == "__main__":
    threading.Thread(target=start_slack_bot).start()
    import uvicorn
    uvicorn.run(api, host="0.0.0.0", port=8000)
# --------------------------
# ⚙️ Initialize Clients
# --------------------------
slack_app = App(token=SLACK_BOT_TOKEN)
gemini = genai.Client(api_key=GEMINI_API_KEY)

# Store messages for React frontend
messages = []

# --------------------------
# 📧 Gmail Send Function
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
            print("✅ Email sent successfully!")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")

# --------------------------
# 💬 Slack Message Event Handler
# --------------------------
@slack_app.event("message")
def handle_message(event, say):
    # Ignore messages from bots (avoid loops)
    if "bot_id" in event:
        return

    user_id = event.get("user")
    text = event.get("text")

    # Fetch username
    try:
        user_info = slack_app.client.users_info(user=user_id)
        username = (
            user_info["user"]["profile"].get("display_name")
            or user_info["user"]["real_name"]
        )
    except Exception:
        username = f"Unknown User ({user_id})"

    print(f"💬 Received from {username}: {text}")

    # Get Gemini AI reply
    try:
        response = gemini.models.generate_content(
            model="gemini-2.0-flash",
            contents=text,
        )
        answer = response.text.strip()
    except Exception as e:
        answer = f"⚠️ Gemini Error: {e}"

    # Send message back to Slack
    say(f"*{username}*, Gemini says:\n{answer}")

    # Store for frontend
    messages.append({
        "platform": "Slack",
        "username": username,
        "user_message": text,
        "ai_reply": answer,
    })

    # Send email notification
    subject = f"New Slack message from {username}"
    body = f"User message: {text}\n\nGemini's reply:\n{answer}"
    send_email(subject, body)

# --------------------------
# 🌐 FastAPI Setup
# --------------------------
api = FastAPI()

api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@api.get("/api/messages")
def get_messages():
    return {"messages": messages}

# --------------------------
# 🚀 Run Both Slack + FastAPI
# --------------------------
def start_slack_bot():
    print("🤖 Starting Slack Bot...")
    SocketModeHandler(slack_app, SLACK_APP_TOKEN).start()

if __name__ == "__main__":
    threading.Thread(target=start_slack_bot, daemon=True).start()
    print("🌐 Starting FastAPI server at http://localhost:8000")
    uvicorn.run(api, host="0.0.0.0", port=8000)