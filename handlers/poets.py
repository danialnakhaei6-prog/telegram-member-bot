from telegram import Update
from telegram.ext import ContextTypes

from services.ganjoor import ganjoor
from services.formatter import format_poet
from keyboards.inline import poets_keyboard


async def show_poets(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = await update.effective_message.reply_text(
        "⏳ در حال دریافت فهرست شاعران..."
    )

    data = await ganjoor.get_poets()

    if not data:

        await message.edit_text(
            "❌ دریافت فهرست شاعران ناموفق بود.\n"
            "لطفاً کمی بعد دوباره تلاش کنید."
        )
        return

    if isinstance(data, dict):

        poets = (
            data.get("items")
            or data.get("Items")
            or data.get("poets")
            or data.get("Poets")
            or []
        )

    elif isinstance(data, list):

        poets = data

    else:

        poets = []

    if not poets:

        await message.edit_text(
            "📚 در حال حاضر فهرستی برای نمایش وجود ندارد."
        )
        return

    keyboard = poets_keyboard(poets[:50])

    if not keyboard.inline_keyboard:

        await message.edit_text(
            "❌ اطلاعات دریافتی قابل نمایش نیست."
        )
        return

    await message.edit_text(
        "📚 <b>گنجینه شاعران فارسی</b>\n\n"
        "شاعر موردنظر خود را انتخاب کنید:",
        reply_markup=keyboard,
        parse_mode="HTML"
    )


async def show_poet_details(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    slug: str
):

    query = update.callback_query

    await query.answer()

    message = await query.message.reply_text(
        "⏳ در حال دریافت اطلاعات شاعر..."
    )

    data = await ganjoor.get_poet(slug)

    if not data:

        await message.edit_text(
            "❌ دریافت اطلاعات شاعر ناموفق بود."
        )
        return

    text = format_poet(data)

    await message.edit_text(
        text[:4000],
        parse_mode="HTML",
        disable_web_page_preview=True
    )
