# bot.py

import asyncio
from datetime import datetime, timedelta
from collections import defaultdict, deque
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, CallbackContext

# Bot token constant (replace with your actual bot token)
TOKEN = ''

# Constants for spam detection
STICKER_LIMIT = 3  # Maximum stickers allowed in the time window
TIME_WINDOW = 120  # Time window in seconds (2 minutes)
MUTE_DURATION = 60  # Mute duration in seconds (1 minute)

# Dictionary to track stickers per user: user_id -> deque of timestamps
user_stickers = defaultdict(deque)

async def handle_sticker(update: Update, context: CallbackContext) -> None:
    """
    Handler for sticker messages. Checks if the user is spamming stickers and mutes if necessary.
    """
    message = update.message
    user_id = message.from_user.id
    chat_id = message.chat_id
    current_time = datetime.now()

    # Add current timestamp to the user's sticker deque
    user_stickers[user_id].append(current_time)

    # Remove timestamps older than the time window
    while user_stickers[user_id] and (current_time - user_stickers[user_id][0]) > timedelta(seconds=TIME_WINDOW):
        user_stickers[user_id].popleft()

    # Check if sticker count exceeds the limit
    if len(user_stickers[user_id]) > STICKER_LIMIT:
        # Mute the user
        until_date = int((current_time + timedelta(seconds=MUTE_DURATION)).timestamp())
        await context.bot.restrict_chat_member(
            chat_id=chat_id,
            user_id=user_id,
            permissions={'can_send_messages': False},
            until_date=until_date
        )

        # Notify the user about the mute
        notification = (
            f"Вы были временно замучены на {MUTE_DURATION // 60} минуты за спам стикерами. "
            "Пожалуйста, не спамьте!"
        )
        await message.reply_text(notification)

        # Clear the deque after muting to reset the counter
        user_stickers[user_id].clear()

        # Schedule to unmute after duration (though restrict_chat_member handles until_date automatically,
        # but in case we need additional logic)
        # Note: Telegram handles the unmute automatically after until_date

def main() -> None:
    """
    Main function to set up and run the bot.
    """
    # Create the Application and pass it your bot's token
    application = Application.builder().token(TOKEN).build()

    # Add handler for sticker messages
    application.add_handler(MessageHandler(filters.STICKER, handle_sticker))

    # Run the bot until the user presses Ctrl-C
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
