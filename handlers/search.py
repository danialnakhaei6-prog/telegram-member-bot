from telegram import Update
from telegram.ext import ContextTypes

from config import PAGE_SIZE
from services.ganjoor import ganjoor
from keyboards.inline import poems_keyboard


async def start_search(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    context.user_data["waiting_for_search"] = True

    await update.effective_message.reply_text(
        "🔎 <b>جستجوی گنجینه پارسی</b>\n\n"
        "نام شاعر، عنوان شعر یا کلمه موردنظرت را وارد کن:",
        parse_mode="HTML"
    )


async def receive_search_query(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = update.effective_message
    term = (message.text or "").strip()

    if not term:
        await message.reply_text("لطفاً عبارت معتبری وارد کن.")
        return

    if len(term) > 100:
        await message.reply_text(
            "❌ عبارت جستجو نباید بیشتر از ۱۰۰ نویسه باشد."
        )
        return

    context.user_data["waiting_for_search"] = False

    status = await message.reply_text(
        "⏳ در حال جستجو در گنجور..."
    )

    data = await ganjoor.search_poems(
        term=term,
        page=1,
        page_size=PAGE_SIZE
    )

    if not data:
        await status.edit_text(
            "❌ ارتباط با گنجور برقرار نشد یا نتیجه‌ای دریافت نشد."
        )
        return

    if isinstance(data, list):
        poems = data

    elif isinstance(data, dict):
        poems = (
            data.get("items")
            or data.get("Items")
            or data.get("poems")
            or data.get("Poems")
            or []
        )

    else:
        poems = []

    if not poems:
        await status.edit_text(
            "🔍 نتیجه‌ای برای عبارت موردنظر پیدا نشد."
        )
        return

    keyboard = poems_keyboard(poems)

    if not keyboard.inline_keyboard:
        await status.edit_text(
            "❌ نتایج دریافتی قابل نمایش نیستند."
        )
        return

    await status.edit_text(
        f"📚 نتایج جستجو برای: <b>{term}</b>\n\n"
        f"نتایج نمایش‌داده‌شده: {len(poems)}",
        reply_markup=keyboard,
        parse_mode="HTML"
    )
