import os
import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext, CallbackQueryHandler
import yt_dlp
import re

# ============ BOT TOKEN ============
# BotFather ကရတဲ့ token ကိုဒီမှာထည့်ပါ
TOKEN = "8475915510:AAEv1B8WAMiJlJHw5lL_TuphmMGKKemK0Yw"

# ============ SETUP ============
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ============ YOUR CHANNELS ============
CHANNELS = [
    {"id": "@aerox1223", "link": "https://t.me/aerox1223", "name": "AeroX Channel 1"},
    {"id": "@AeroXsmile", "link": "https://t.me/AeroXsmile", "name": "AeroX Smile"},
    {"id": "@wngo22", "link": "https://t.me/wngo22", "name": "W NGO"},
    {"id": "@apyarch1", "link": "https://t.me/apyarch1", "name": "A Pyarch"},
    {"id": "@htetsarto", "link": "https://t.me/htetsarto", "name": "Htet Sar To"}
]

# ============ /start COMMAND ============
async def start(update: Update, context: CallbackContext):
    buttons = []
    text = "🎬 **YouTube Video Downloader Bot**\n\n"
    text += "Join these 5 channels to use the bot:\n\n"
    
    for idx, channel in enumerate(CHANNELS, 1):
        text += f"{idx}. {channel['name']}\n"
        buttons.append([InlineKeyboardButton(
            f"📢 Join {channel['name']}", 
            url=channel['link']
        )])
    
    text += "\n✅ After joining ALL channels, click VERIFY below"
    
    buttons.append([
        InlineKeyboardButton("✅ VERIFY JOIN", callback_data="verify"),
        InlineKeyboardButton("🔄 Check Again", callback_data="check")
    ])
    
    keyboard = InlineKeyboardMarkup(buttons)
    await update.message.reply_text(text, reply_markup=keyboard, parse_mode='Markdown')

# ============ VERIFY JOIN ============
async def verify_join(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    not_joined = []
    
    for channel in CHANNELS:
        try:
            member = await context.bot.get_chat_member(channel['id'], user_id)
            if member.status in ['left', 'kicked']:
                not_joined.append(channel['name'])
        except:
            not_joined.append(channel['name'])
    
    if not not_joined:
        await query.edit_message_text(
            "✅ **VERIFIED! All channels joined.**\n\n"
            "🎉 **Now you can use the bot!**\n\n"
            "📥 Send me any YouTube link:\n"
            "• Full videos\n"
            "• Shorts\n"
            "• Music videos\n"
            "• Playlists (first video)\n\n"
            "I'll download it for you in best quality!"
        )
    else:
        error_text = "❌ **Please join these channels:**\n\n"
        for channel in not_joined:
            error_text += f"• {channel}\n"
        
        buttons = []
        for channel in CHANNELS:
            if channel['name'] in not_joined:
                buttons.append([InlineKeyboardButton(
                    f"Join {channel['name']}", 
                    url=channel['link']
                )])
        
        buttons.append([
            InlineKeyboardButton("🔄 Check Again", callback_data="check"),
            InlineKeyboardButton("🏠 Home", callback_data="home")
        ])
        
        keyboard = InlineKeyboardMarkup(buttons)
        await query.edit_message_text(error_text, reply_markup=keyboard)

# ============ YOUTUBE DOWNLOAD ============
async def download_youtube(update: Update, context: CallbackContext):
    url = update.message.text.strip()
    
    # Check if YouTube URL
    if not re.search(r'(youtube\.com|youtu\.be)', url, re.IGNORECASE):
        await update.message.reply_text(
            "❌ **Please send a valid YouTube URL**\n\n"
            "Examples:\n"
            "• https://youtu.be/ABC123\n"
            "• https://www.youtube.com/watch?v=ABC123\n"
            "• https://youtube.com/shorts/ABC123"
        )
        return
    
    # Start download
    msg = await update.message.reply_text("⏳ **Downloading...**\n\nPlease wait 10-30 seconds...")
    
    try:
        ydl_opts = {
            'format': 'best[ext=mp4]',
            'quiet': True,
            'no_warnings': True,
            'outtmpl': 'video.%(ext)s',
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get('title', 'YouTube Video')
            filename = 'video.mp4'
        
        # Send video
        with open(filename, 'rb') as video:
            await update.message.reply_video(
                video=video,
                caption=f"✅ **{title}**\n\nDownloaded via @{context.bot.username}",
                supports_streaming=True
            )
        
        # Clean up
        os.remove(filename)
        await msg.delete()
        
    except Exception as e:
        await msg.edit_text(f"❌ **Error:** {str(e)[:100]}")

# ============ HELP ============
async def help_cmd(update: Update, context: CallbackContext):
    await update.message.reply_text(
        "🤖 **YouTube Downloader Bot**\n\n"
        "📌 Join all 5 channels first\n"
        "📌 Send any YouTube link\n"
        "📌 Get video in best quality\n\n"
        "/start - Start bot\n"
        "/help - This help"
    )

# ============ CALLBACK HANDLER ============
async def callback_handler(update: Update, context: CallbackContext):
    query = update.callback_query
    data = query.data
    
    if data in ["verify", "check"]:
        await verify_join(update, context)
    elif data == "home":
        await query.edit_message_text("🏠 Use /start to begin")

# ============ MAIN ============
def main():
    # Check token
    if "YOUR_BOT_TOKEN_HERE" in TOKEN:
        print("❌ ERROR: Add your bot token in TOKEN variable!")
        return
    
    app = Application.builder().token(TOKEN).build()
    
    # Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_youtube))
    app.add_handler(CallbackQueryHandler(callback_handler))
    
    print("✅ Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
