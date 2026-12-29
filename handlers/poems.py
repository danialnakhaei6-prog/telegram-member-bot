from telegram import Update
from telegram.ext import ContextTypes

import logging

from services.ganjoor import ganjoor
from services.formatter import format_poem
from services.formatter import get_field
from keyboards.inline import poem_actions_keyboard
from database import get_favorites

logger = logging.getLogger(name)

MAX_MESSAGE_LENGTH = 4000

def split_text(text, limit=MAX_MESSAGE_LENGTH):
"""تقسیم متن طولانی بدون شکستن خطوط تا حد امکان."""

if not text:
    return []

chunks = []
current = ""

for line in text.splitlines(keepends=True):

    while len(line) > limit:
        if current:
            chunks.append(current)
            current = ""

        chunks.append(line[:limit])
        line = line[limit:]

    if len(current) + len(line) > limit:
        if current:
            chunks.append(current)
        current = line
    else:
        current += line

if current:
    chunks.append(current)

return chunks

def is_favorite(user_id, poem_id):
"""بررسی وضعیت علاقه‌مندی شعر."""

try:
    favorites = get_favorites(user_id)

    return any(
        int(item["poem_id"]) == int(poem_id)
        for item in favorites
    )

except Exception:
    logger.exception("Favorite status check failed")
    return False

async def send_poem(message, data, user_id):

poem_id = get_field(
    data,
    "id",
    "Id",
    default=None
)

if poem_id is None:
    await message.reply_text("شناسه شعر معتبر نیست.")
    return

text = format_poem(data)

if not text:
    await message.reply_text("متن شعر موجود نیست.")
    return

favorite_status = is_favorite(user_id, poem_id)

keyboard = poem_actions_keyboard(
    poem_id,
    is_favorite=favorite_status
)

chunks = split_text(text)

for index, chunk in enumerate(chunks):

    await message.reply_text(
        chunk,
        parse_mode="HTML",
        disable_web_page_preview=True,
        reply_markup=(
            keyboard
            if index == len(chunks) - 1
            else None
        )
    )

async def show_poem(
update: Update,
context: ContextTypes.DEFAULT_TYPE,
poem_id: int
):

query = update.callback_query

if query:
    await query.answer()
    message = query.message
else:
    message = update.effective_message

loading = await message.reply_text(
    "⏳ در حال دریافت شعر..."
)

try:

    data = await ganjoor.get_poem(int(poem_id))

    if not isinstance(data, dict):
        await loading.edit_text(
            "❌ دریافت شعر ناموفق بود."
        )
        return

    user_id = update.effective_user.id

    await send_poem(
        loading,
        data,
        user_id
    )

    await loading.delete()

except Exception:

    logger.exception("Show poem failed")

    await loading.edit_text(
        "⚠️ هنگام دریافت یا نمایش شعر خطایی رخ داد."
    )

async def random_poem(
update: Update,
context: ContextTypes.DEFAULT_TYPE
):

message = update.effective_message

loading = await message.reply_text(
    "🎲 در حال انتخاب یک شعر..."
)

try:

    data = await ganjoor.random_poem()

    if not isinstance(data, dict):
        await loading.edit_text(
            "❌ دریافت شعر تصادفی ناموفق بود."
        )
        return

    await send_poem(
        loading,
        data,
        update.effective_user.id
    )

    await loading.delete()

except Exception:

    logger.exception("Random poem failed")

    await loading.edit_text(
        "⚠️ دریافت شعر تصادفی با خطا مواجه شد."
    )
