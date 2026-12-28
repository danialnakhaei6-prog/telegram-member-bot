from telegram import Update
from telegram.ext import ContextTypes

from database import register_user
from keyboards.main_menu import get_main_menu


async def start_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = update.effective_user

    if user is None:
        return

    # ثبت یا به‌روزرسانی اطلاعات کاربر
    register_user(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name
    )

    welcome_message = (
        "🏛 <b>به گنجینه پارسی خوش آمدید!</b>\n\n"

        "اینجا خانه شعر، ادب و اندیشه فارسی است.\n\n"

        "📚 آشنایی با شاعران بزرگ\n"
        "📜 مطالعه آثار و اشعار\n"
        "🔎 جستجوی هوشمند در ادبیات\n"
        "🔮 فال حافظ\n"
        "❤️ کتابخانه شخصی اشعار\n\n"

        "از منوی پایین، بخش موردنظر خود را انتخاب کنید."
    )

    await update.effective_message.reply_text(
        welcome_message,
        reply_markup=get_main_menu(),
        parse_mode="HTML"
    )
