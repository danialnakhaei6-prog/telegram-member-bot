from telegram import Update
from telegram.ext import ContextTypes

from services.ganjoor import ganjoor
from services.formatter import get_field, safe_text


def extract_rhyme_words(poem):

    content = get_field(
        poem,
        "plainText",
        "PlainText",
        "text",
        "Text",
        default=""
    )

    if not content:
        return []

    lines = []

    for line in content.splitlines():

        line = line.strip()

        if not line:
            continue

        words = line.split()

        if words:
            lines.append(words[-1])

    return lines


async def show_rhyme(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    poem_id: int
):

    query = update.callback_query
    await query.answer()

    poem = await ganjoor.get_poem(poem_id)

    if not isinstance(poem, dict):

        await query.message.reply_text(
            "⚠️ دریافت شعر ناموفق بود."
        )

        return

    title = safe_text(
        get_field(
            poem,
            "title",
            "Title",
            default="بدون عنوان"
        )
    )

    rhyme_words = extract_rhyme_words(poem)

    if not rhyme_words:

        await query.message.reply_text(
            "⚠️ متن شعر برای بررسی قافیه در دسترس نیست."
        )

        return

    result = (
        "🔍 <b>بررسی قافیه شعر</b>\n\n"
        f"📜 عنوان: {title}\n\n"
        "واژه‌های پایانی مصراع‌ها:\n\n"
    )

    for index, word in enumerate(rhyme_words, 1):

        result += (
            f"{index}. {safe_text(word)}\n"
        )

    result += (
        "\n"
        "━━━━━━━━━━━━━━\n"
        "📌 این مرحله واژه‌های پایانی را استخراج می‌کند؛ "
        "تشخیص قطعی قافیه به بررسی آوایی نیاز دارد."
    )

    await query.message.reply_text(
        result,
        parse_mode="HTML"
    )
