import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

from config import BOT_TOKEN
from database import initialize_database
from services.ganjoor import ganjoor

from handlers.start import start_command
from handlers.poets import show_poets, show_poet_details
from handlers.poems import show_poem, random_poem
from handlers.search import start_search, receive_search_query
from handlers.hafez import hafez_faal
from handlers.favorites import toggle_favorite, show_favorites
from handlers.analysis import show_rhyme, show_rhythm


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


async def shutdown(application):
    await ganjoor.close()
    logger.info("Ganjoor API connection closed.")


async def callback_router(update, context):

    query = update.callback_query

    if not query or not query.data:
        return

    data = query.data

    try:

        if data.startswith("poet:"):
            await show_poet_details(
                update, context, data.split(":", 1)[1]
            )

        elif data.startswith("poem:"):
            await show_poem(
                update, context, int(data.split(":", 1)[1])
            )

        elif data.startswith("favorite:"):
            await toggle_favorite(update, context)

        elif data.startswith("rhyme:"):
            await show_rhyme(
                update, context, int(data.split(":", 1)[1])
            )

        elif data.startswith("rhythm:"):
            await show_rhythm(
                update, context, int(data.split(":", 1)[1])
            )

        elif data == "noop":
            await query.answer()

        else:
            await query.answer(
                "این قابلیت هنوز فعال نشده است.",
                show_alert=True
            )

    except Exception:
        logger.exception("Callback error")

        try:
            await query.answer(
                "خطایی رخ داد.",
                show_alert=True
            )
        except Exception:
            pass


async def menu_router(update, context):

    message = update.effective_message
    text = message.text

    if context.user_data.get("waiting_for_search"):
        await receive_search_query(update, context)
        return

    if text == "📚 فهرست شاعران":
        await show_poets(update, context)

    elif text == "🔎 جستجوی اشعار":
        await start_search(update, context)

    elif text == "🎲 شعر تصادفی":
        await random_poem(update, context)

    elif text == "🔮 فال حافظ":
        await hafez_faal(update, context)

    elif text == "❤️ علاقه‌مندی‌های من":
        await show_favorites(update, context)

    else:
        await message.reply_text(
            "این بخش هنوز فعال نشده است."
        )


async def error_handler(update, context):

    logger.error(
        "Unhandled exception",
        exc_info=context.error
    )


def main():

    initialize_database()

    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_shutdown(shutdown)
        .build()
    )

    application.add_handler(
        CommandHandler("start", start_command)
    )

    application.add_handler(
        CommandHandler("poets", show_poets)
    )

    application.add_handler(
        CallbackQueryHandler(callback_router)
    )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            menu_router
        )
    )

    application.add_error_handler(error_handler)

    logger.info("Ganjineh Parsi is starting...")

    application.run_polling(
        allowed_updates=Update.ALL_TYPES
    )


if __name__ == "__main__":
    main()
