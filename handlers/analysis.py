from telegram import Update
from telegram.ext import ContextTypes

from services.ganjoor import ganjoor
from services.formatter import get_field, safe_text

def format_rhyme_result(data):

if not isinstance(data, dict):
    return None

rhyme = get_field(data, "rhyme", "Rhyme")
rhyme_letter = get_field(
    data,
    "rhyme_letter",
    "RhymeLetter"
)

if not rhyme:
    return None

return (
    "🔍 <b>نتیجه بررسی قافیه</b>\n\n"
    f"قافیه: <b>{safe_text(rhyme)}</b>\n"
    f"حرف قافیه: <b>{safe_text(rhyme_letter)}</b>"
)

def format_rhythm_result(data):

if not isinstance(data, dict):
    return None

metre = get_field(data, "metre", "Metre")

if not isinstance(metre, dict):
    return None

rhythm = get_field(metre, "rhythm", "Rhythm")

if not rhythm:
    return None

confidence = get_field(
    data,
    "confidence",
    "Confidence"
)

result = (
    "📏 <b>نتیجه بررسی وزن عروضی</b>\n\n"
    f"وزن شعر:\n<b>{safe_text(rhythm)}</b>\n"
)

if confidence is not None:
    result += (
        f"\nمیزان اطمینان موتور تحلیل: "
        f"{safe_text(confidence)}"
    )

alternatives = get_field(
    data,
    "alternatives",
    "Alternatives",
    default=[]
)

if isinstance(alternatives, list) and alternatives:

    result += "\n\n<b>وزن‌های احتمالی دیگر:</b>\n"

    for item in alternatives[:3]:

        if not isinstance(item, dict):
            continue

        alternative = get_field(
            item,
            "rhythm",
            "Rhythm"
        )

        if alternative:
            result += f"• {safe_text(alternative)}\n"

return result

async def show_rhyme(
update: Update,
context: ContextTypes.DEFAULT_TYPE,
poem_id: int
):

query = update.callback_query
await query.answer()

data = await ganjoor.analyze_rhyme(poem_id)

result = format_rhyme_result(data)

if not result:

    await query.message.reply_text(
        "⚠️ برای این شعر قافیه قابل تشخیصی پیدا نشد."
    )
    return

await query.message.reply_text(
    result,
    parse_mode="HTML"
)

async def show_rhythm(
update: Update,
context: ContextTypes.DEFAULT_TYPE,
poem_id: int
):

query = update.callback_query
await query.answer()

data = await ganjoor.analyze_rhythm(poem_id)

result = format_rhythm_result(data)

if not result:

    await query.message.reply_text(
        "⚠️ تحلیل وزن این شعر موفق نبود یا وزن مشخصی پیدا نشد."
    )
    return

await query.message.reply_text(
    result,
    parse_mode="HTML"
)
