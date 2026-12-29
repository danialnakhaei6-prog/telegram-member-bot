from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from database import add_favorite, get_favorites, remove_favorite
from services.ganjoor import ganjoor
from services.formatter import get_field, safe_text
from keyboards.inline import poems_keyboard


async def toggle_favorite(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    try:
        poem_id = int(query.data.split(":", 1)[1])
    except (ValueError, IndexError):
        await query.message.reply_text("شناسهٔ شعر معتبر نیست.")
        return

    user_id = query.from_user.id
    favorites = get_favorites(user_id)

    existing = any(int(item["poem_id"]) == poem_id for item in favorites)

    if existing:
        remove_favorite(user_id, poem_id)
        await query.message.reply_text("💔 شعر از علاقه‌مندی‌ها حذف شد.")
        return

    poem = await ganjoor.get_poem(poem_id)

    if not isinstance(poem, dict):
        await query.message.reply_text(
            "⚠️ دریافت اطلاعات شعر ممکن نشد. دوباره تلاش کن."
        )
        return

    title = get_field(poem, "title", "Title", default="شعر بدون عنوان")

    add_favorite(
        user_id=user_id,
        poem_id=poem_id,
        poem_title=title
    )

    await query.message.reply_text("❤️ شعر به علاقه‌مندی‌ها اضافه شد.")


async def show_favorites(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    favorites = get_favorites(user_id)

    if not favorites:
        await update.effective_message.reply_text(
            "❤️ <b>کتابخانهٔ شخصی تو</b>\n\n"
            "هنوز شعری به علاقه‌مندی‌ها اضافه نکرده‌ای.",
            parse_mode="HTML"
        )
        return

    buttons = []

    for item in favorites[:50]:
        poem_id = int(item["poem_id"])
        title = safe_text(item["poem_title"] or "شعر بدون عنوان")

        buttons.append([
            InlineKeyboardButton(
                text=f"📜 {title[:55]}",
                callback_data=f"poem:{poem_id}"
            )
        ])

    keyboard = InlineKeyboardMarkup(buttons)

    await update.effective_message.reply_text(
        f"❤️ <b>کتابخانهٔ شخصی تو</b>\n\n"
        f"تعداد اشعار ذخیره‌شده: {len(favorites)}\n"
        "برای مطالعهٔ هر شعر، روی عنوان آن بزن.",
        reply_markup=keyboard,
        parse_mode="HTML"
    )
