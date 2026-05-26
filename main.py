import os
import asyncio
import threading
from flask import Flask
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from utils import check_ban
from waitress import serve  # Production standard ke liye integration

load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN") 

if not TOKEN:
    raise ValueError("❌ Error: TELEGRAM_TOKEN missing in .env file!")

# In-memory store (Production ke liye isme SQlite/MongoDB use karna sahi rahega)
user_languages = {}
nomBot = "FreeFire Guard"

# Flask setup for Uptime monitoring
app = Flask(__name__)

@app.route('/')
def home():
    return f"Telegram Bot {nomBot} is running flawlessly!"

def run_flask():
    # Render ke live port binding aur production WSGI server ke liye waitress use kiya hai
    port = int(os.environ.get("PORT", 10000))
    serve(app, host='0.0.0.0', port=port)

# Flask ko background thread mein start karna
threading.Thread(target=run_flask, daemon=True).start()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message: return
    user = update.effective_user
    lang = user_languages.get(user.id, "en")
    
    msg = (
        "Welcome! Use `/ID <UID>` to check status." 
        if lang == "en" else 
        "Bienvenue ! Utilisez `/ID <UID>` pour vérifier le statut."
    )
    await update.message.reply_text(msg, parse_mode='Markdown')

async def change_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message: return
    user = update.effective_user
    
    if not context.args:
        await update.message.reply_text("❌ Use: `/lang en` or `/lang fr`")
        return
    
    lang_code = context.args[0].lower()
    if lang_code not in ["en", "fr"]:
        await update.message.reply_text("❌ Invalid language. Available: `en`, `fr`")
        return

    user_languages[user.id] = lang_code
    message = "✅ Language set to English." if lang_code == 'en' else "✅ Langue définie sur le français."
    await update.message.reply_text(message)

async def check_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message: return
    user = update.effective_user
    lang = user_languages.get(user.id, "en")
    
    if not context.args:
        msg = "❌ **Invalid UID!**\n➡️ Use: `/ID 123456789`" if lang == "en" else "❌ **UID invalide !**\n➡️ Utilisez : `/ID 123456789`"
        await update.message.reply_text(msg, parse_mode='Markdown')
        return

    user_id = context.args[0]

    if not user_id.isdigit():
        msg = "❌ **Invalid UID!** (Numbers only)" if lang == "en" else "❌ **UID invalide !** (Chiffres uniquement)"
        await update.message.reply_text(msg)
        return

    # Simulate typing action safely
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        ban_status = await check_ban(user_id)
    except Exception as e:
        await update.message.reply_text(f"⚠️ API Error: {str(e)}")
        return

    if not ban_status:
        msg = "❌ Could not get information or UID doesn't exist." if lang == "en" else "❌ Impossible d'obtenir les informations."
        await update.message.reply_text(msg)
        return

    is_banned = int(ban_status.get("is_banned", 0))
    nickname = ban_status.get("nickname", "Unknown")
    region = ban_status.get("region", "N/A")
    period = ban_status.get("period", "N/A")

    if is_banned:
        title = "🛑 **Banned Account**" if lang == "en" else "🛑 **Compte banni**"
        reason = "Confirmed for using cheats." if lang == "en" else "Confirmé comme utilisant des hacks."
        details = (
            f"{title}\n\n"
            f"👤 **Nickname:** `{nickname}`\n"
            f"🆔 **ID:** `{user_id}`\n"
            f"🌎 **Region:** `{region}`\n"
            f"⏳ **Duration:** {period} months\n"
            f"📝 **Reason:** {reason}"
        )
        photo_path = "assets/banned.gif"
    else:
        title = "✅ **Clean Account**" if lang == "en" else "✅ **Compte non banni**"
        reason = "No evidence of cheat usage." if lang == "en" else "Aucune preuve de hacks."
        details = (
            f"{title}\n\n"
            f"👤 **Nickname:** `{nickname}`\n"
            f"🆔 **ID:** `{user_id}`\n"
            f"🌎 **Region:** `{region}`\n"
            f"📝 **Status:** {reason}"
        )
        photo_path = "assets/notbanned.gif"

    # Send GIF locally with safe exception handling
    try:
        if os.path.exists(photo_path):
            with open(photo_path, 'rb') as photo:
                await update.message.reply_animation(animation=photo, caption=details, parse_mode='Markdown')
        else:
            await update.message.reply_text(details, parse_mode='Markdown')
    except Exception as e:
        print(f"Failed to send GIF: {e}")
        await update.message.reply_text(details, parse_mode='Markdown')

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()
    
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('lang', change_language))
    application.add_handler(CommandHandler('ID', check_id))
    
    print("🚀 Telegram Bot is running safely with Production Server...")
    application.run_polling()
    
