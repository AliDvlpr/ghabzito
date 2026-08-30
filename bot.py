import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, ContextTypes
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_USERNAME = os.getenv("BOT_USERNAME")
WEBAPP_URL = os.getenv("WEBAPP_URL", "http://localhost:8000")

bot = None
application = None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(
            text="🏠 Open Receipts App",
            web_app=WebAppInfo(url=f"{WEBAPP_URL}/login")
        )]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "Welcome to Receipts Manager! Click below to open the app.",
        reply_markup=reply_markup
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Use /start to open the Receipts Manager app."
    )


async def set_webhook():
    global application, bot
    if not BOT_TOKEN:
        return
    
    application = Application.builder().token(BOT_TOKEN).build()
    bot = application.bot
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    
    webhook_url = f"{WEBAPP_URL}/webhook"
    await bot.set_webhook(url=webhook_url, allowed_updates=Update.ALL_TYPES)
    await application.initialize()
    await application.start()


async def remove_webhook():
    global application
    if application:
        await application.stop()
        await application.shutdown()


async def process_update(update_data: dict):
    if application:
        update = Update.de_json(update_data, bot)
        await application.process_update(update)