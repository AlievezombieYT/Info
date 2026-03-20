import os
import requests
import threading
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from apscheduler.schedulers.background import BackgroundScheduler

# --- CONFIGURATION ---
BOT_TOKEN = "8383709940:AAEpn6jh-ij4ALZGPQdRutOsa68No-9NtRM"
# Render automatically provides the RENDER_EXTERNAL_URL environment variable
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL")

# --- WEB SERVER (For Render Health Checks) ---
flask_app = Flask(__name__)

@flask_app.route('/')
def home():
    return "Bot is running 24/7!"

def run_flask():
    # Render uses port 10000 by default
    flask_app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))

# --- AUTO PING SYSTEM ---
def ping_self():
    if RENDER_URL:
        try:
            requests.get(RENDER_URL)
            print(f"Pinged {RENDER_URL} successfully.")
        except Exception as e:
            print(f"Ping failed: {e}")
    else:
        print("Ping skipped: RENDER_EXTERNAL_URL not found.")

# --- BOT LOGIC ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome!\n\nUse:\n/info")

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    msg = f"👤 Name: {user.first_name}\n🆔 ID: {user.id}\n📛 Username: @{user.username}"
    await update.message.reply_text(msg)

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    # 1. Start Flask in a separate thread
    threading.Thread(target=run_flask, daemon=True).start()

    # 2. Setup Auto-Ping Scheduler (Every 2 minutes)
    scheduler = BackgroundScheduler()
    scheduler.add_job(ping_self, 'interval', minutes=2)
    scheduler.start()

    # 3. Build and Run Telegram Bot
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("info", info))

    print("Bot and Web Server starting...")
    app.run_polling()
  
