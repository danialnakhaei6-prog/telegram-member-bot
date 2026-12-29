from telegram import Update
from telegram.ext import ContextTypes

from services.ganjoor import ganjoor
from services.formatter import format_poem


async def hafez_faal(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = await update.effective_message.reply_text(
        "🔮 در حال گشودن دیوان حافظ..."
    )

    data = await ganjoor.hafez_faal()

    if not data:
        await message.edit_text(
            "❌ دریافت فال حافظ ناموفق بود.\n"
            "لطفاً کمی بعد دوباره تلاش کن."
        )
        return

    if not isinstance(data, dict):
        await message.edit_text(
            "❌ اطلاعات دریافتی معتبر نیست."
        )
        return

    poem_text = format_poem(data)

    full_url = (
        data.get("fullUrl")
        or data.get("FullUrl")
    )

    result = (
        "🔮 <b>فال حافظ</b>\n"
        "━━━━━━━━━━━━━━\n\n"
        f"{poem_text}\n\n"
        "━━━━━━━━━━━━━━\n"
        "🌿 امیدواریم این غزل برایت الهام‌بخش باشد."
    )

    if full_url:
        result += (
            "\n\n"
            f'<a href="https://ganjoor.net{full_url}">'
            "📚 مشاهده شعر در گنجور</a>"
        )

    chunks = [
        result[i:i + 3800]
        for i in range(0, len(result), 3800)
    ]

    await message.edit_text(
        chunks[0],
        parse_mode="HTML",
        disable_web_page_preview=True
    )

    for chunk in chunks[1:]:
        await update.effective_message.reply_text(
            chunk,
            parse_mode="HTML",
            disable_web_page_preview=True
        )
