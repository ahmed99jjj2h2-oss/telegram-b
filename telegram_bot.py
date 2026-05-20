import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
# set higher logging level for httpx to avoid all GET and POST requests being logged
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

# Replace with your bot's token
TOKEN = "YOUR_BOT_TOKEN"

async def start(update: Update, context) -> None:
    """Sends a message with inline buttons on /start."""
    keyboard = [
        [InlineKeyboardButton("تحويل النص إلى صوت", callback_data='text_to_speech')],
        [InlineKeyboardButton("توليد فيديوهات بالذكاء الاصطناعي", callback_data='generate_video')],
        [InlineKeyboardButton("البحث عن قصص قصيرة", callback_data='search_stories')],
        [InlineKeyboardButton("البحث عن صور", callback_data='search_images')],
        [InlineKeyboardButton("البحث عن أغاني", callback_data='search_songs')],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text('أهلاً بك في البوت الذكي! اختر ما تريد:', reply_markup=reply_markup)

async def button(update: Update, context) -> None:
    """Parses the CallbackQuery and updates the message text."""
    query = update.callback_query
    await query.answer()

    if query.data == 'text_to_speech':
        keyboard = [
            [InlineKeyboardButton("صوت امرأة", callback_data='voice_female')],
            [InlineKeyboardButton("صوت رجل", callback_data='voice_male')],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text="اختر نوع الصوت:", reply_markup=reply_markup)
    elif query.data == 'voice_female' or query.data == 'voice_male':
        voice_type = 'امرأة' if query.data == 'voice_female' else 'رجل'
        context.user_data['voice_type'] = voice_type
        keyboard = [
            [InlineKeyboardButton("خليجي", callback_data='accent_khaleeji')],
            [InlineKeyboardButton("سعودي", callback_data='accent_saudi')],
            [InlineKeyboardButton("مصري", callback_data='accent_egyptian')],
            [InlineKeyboardButton("فصحى", callback_data='accent_fusha')],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text=f"اختر اللهجة لصوت {voice_type}:".format(voice_type=voice_type), reply_markup=reply_markup)
    elif query.data.startswith('accent_'):
        accent = query.data.split('_')[1]
        context.user_data['accent'] = accent
        await query.edit_message_text(text=f"تم اختيار صوت {context.user_data.get('voice_type', '')} بلهجة {accent}. الآن أرسل لي النص الذي تريد تحويله إلى صوت.")
        context.user_data['awaiting_text_for_speech'] = True
    elif query.data == 'generate_video':
        await query.edit_message_text(text="هذه الميزة تتطلب ترقية الاشتراك. يرجى التواصل مع الدعم الفني.")
        # Placeholder for video generation logic
    elif query.data == 'search_stories':
        await query.edit_message_text(text="أرسل لي الكلمات المفتاحية للقصص القصيرة التي تبحث عنها.")
        context.user_data['awaiting_search_query'] = 'stories'
    elif query.data == 'search_images':
        await query.edit_message_text(text="أرسل لي وصف الصورة التي تبحث عنها.")
        context.user_data['awaiting_search_query'] = 'images'
    elif query.data == 'search_songs':
        await query.edit_message_text(text="أرسل لي اسم الأغنية التي تبحث عنها.")
        context.user_data['awaiting_search_query'] = 'songs'

async def handle_message(update: Update, context) -> None:
    """Handles incoming text messages based on the bot's state."""
    if context.user_data.get('awaiting_text_for_speech'):
        text_to_convert = update.message.text
        voice_type = context.user_data.get('voice_type', 'رجل')
        accent = context.user_data.get('accent', 'فصحى')
        await update.message.reply_text(f"جاري تحويل النص '{text_to_convert}' إلى صوت {voice_type} بلهجة {accent}...")
        # Placeholder for actual text-to-speech API call
        # For now, just confirm receipt
        context.user_data['awaiting_text_for_speech'] = False
    elif context.user_data.get('awaiting_search_query') == 'stories':
        query = update.message.text
        await update.message.reply_text(f"جاري البحث عن قصص قصيرة تتعلق بـ '{query}'...")
        # Placeholder for story search API call
        context.user_data['awaiting_search_query'] = None
    elif context.user_data.get('awaiting_search_query') == 'images':
        query = update.message.text
        await update.message.reply_text(f"جاري البحث عن صور تتعلق بـ '{query}'...")
        # Placeholder for image search API call
        context.user_data['awaiting_search_query'] = None
    elif context.user_data.get('awaiting_search_query') == 'songs':
        query = update.message.text
        await update.message.reply_text(f"جاري البحث عن أغنية '{query}'...")
        # Placeholder for song search API call
        context.user_data['awaiting_search_query'] = None
    else:
        await update.message.reply_text("عذراً، لم أفهم طلبك. يرجى استخدام الأزرار المتاحة أو كتابة /start للبدء.")

def main() -> None:
    """Start the bot."""
    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
