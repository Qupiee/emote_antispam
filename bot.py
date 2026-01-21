# bot.py
import asyncio
from datetime import datetime, timedelta
from collections import defaultdict, deque

from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

TOKEN = 'your_bot_token_here'

STICKER_LIMIT = 3
TIME_WINDOW = 120
MUTE_DURATION = 60

user_stickers = defaultdict(deque)

async def handle_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    if not message or not message.sticker:
        return

    user_id = message.from_user.id
    chat_id = message.chat_id
    now = datetime.utcnow()

    user_stickers[user_id].append(now)

    while user_stickers[user_id] and (now - user_stickers[user_id][0]) > timedelta(seconds=TIME_WINDOW):
        user_stickers[user_id].popleft()

    if len(user_stickers[user_id]) > STICKER_LIMIT:
        until = int((now + timedelta(seconds=MUTE_DURATION)).timestamp())

        await context.bot.restrict_chat_member(
            chat_id=chat_id,
            user_id=user_id,
            permissions={"can_send_messages": False},
            until_date=until
        )

        await message.reply_text(
            f"Вы замьючены на {MUTE_DURATION // 60} минуту за спам стикерами (больше {STICKER_LIMIT} за {TIME_WINDOW} сек)."
        )

        user_stickers[user_id].clear()

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(MessageHandler(filters.Sticker.ALL, handle_sticker))

    print("Bot started (v20+ style)")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
