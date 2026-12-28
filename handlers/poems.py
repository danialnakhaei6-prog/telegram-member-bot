from telegram import Update
from telegram.ext import ContextTypes

from services.ganjoor import ganjoor
from services.formatter import format_poem
from keyboards.inline import poem_actions_keyboard


async def show_poem(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    poem_id: int
):

    query = update.callback_query

    await query.answer()

    message = await query.message.reply_text(
        "⏳ در حال دریافت شعر..."
    )

    data = await ganjoor.get_poem(poem_id)

    if not data:

        await message.edit_text(
            "❌ دریافت شعر ناموفق بود."
        )

        return

    text = format_poem(data)

    keyboard = poem_actions_keyboard(poem_id)

    # تلگرام برای هر پیام متنی محدودیت طول دارد.
    chunks = [
        text[i:i + 3800]
        for i in range(0, len(text), 3800)
    ]

    for index, chunk in enumerate(chunks):

        await message.reply_text(
            chunk,
            parse_mode="HTML",
            reply_markup=(
                keyboard
                if index == len(chunks) - 1
                else None
            )
        )

    await message.delete()


async def random_poem(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = await update.effective_message.reply_text(
        "🎲 در حال انتخاب یک شعر..."
    )

    data = await ganjoor.random_poem()

    if not data:

        await message.edit_text(
            "❌ دریافت شعر تصادفی ناموفق بود."
        )

        return

    text = format_poem(data)

    await message.edit_text(
        text[:4000],
        parse_mode="HTML",
        disable_web_page_preview=True
    )
