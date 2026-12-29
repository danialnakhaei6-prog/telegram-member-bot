import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

from config import BOT_TOKEN
from database import initialize_database

from handlers.start import start_command
from handlers.poets import show_poets, show_poet_details
from handlers.poems import show_poem, random_poem


# -----------------------------
# Logging
# -----------------------------

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


# -----------------------------
# Callback Router
# -----------------------------

async def callback_router(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    if query is None or not query.data:
        return

    data = query.data

    try:

        if data.startswith("poet:"):

            slug = data.split(":", 1)[1]

            await show_poet_details(
                update,
                context,
                slug
            )

        elif data.startswith("poem:"):

            poem_id = int(data.split(":", 1)[1])

            await show_poem(
                update,
                context,
                poem_id
            )

        elif data == "noop":

            await query.answer()

        else:

            await query.answer(
                "این قابلیت هنوز فعال نشده است.",
                show_alert=True
            )

    except (ValueError, IndexError):

        await query.answer(
            "اطلاعات درخواست معتبر نیست.",
            show_alert=True
        )

    except Exception:

        logger.exception("Callback error")

        await query.answer(
            "خطایی رخ داد. دوباره تلاش کنید.",
            show_alert=True
        )


# -----------------------------
# Menu Router
# -----------------------------

async def menu_router(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    text = update.effective_message.text

    if text == "📚 فهرست شاعران":

        await show_poets(update, context)

    elif text == "🎲 شعر تصادفی":

        await random_poem(update, context)

    else:

        await update.effective_message.reply_text(
            "این بخش در حال آماده‌سازی است."
        )


# -----------------------------
# Error Handler
# -----------------------------

async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
):

    logger.error(
        "Unhandled exception",
        exc_info=context.error
    )


# -----------------------------
# Main
# -----------------------------

def main():

    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing.")

    initialize_database()

    application = (
        Application.builder()
        .token(BOT_TOKEN)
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
