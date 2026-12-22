import os
import sqlite3
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")

db = sqlite3.connect("channels.db", check_same_thread=False)

db.execute("""
CREATE TABLE IF NOT EXISTS channels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT,
    description TEXT
)
""")
db.commit()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = """
سلام! به ربات تبادل تبلیغات خوش آمدی.

دستورات ربات:

/addchannel ثبت کانال
/channels نمایش کانال‌ها
/help راهنما

در این ربات می‌توانی کانالت را معرفی کنی
و با کانال‌های دیگر تبادل تبلیغات داشته باشی.
"""
    await update.message.reply_text(text)


async def addchannel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text(
            "فرمت صحیح:\n/addchannel @channel توضیحات"
        )
        return

    username = context.args[0]

    if not username.startswith("@"):
        await update.message.reply_text(
            "نام کانال باید با @ شروع شود."
        )
        return

    description = " ".join(context.args[1:])

    db.execute(
        "INSERT INTO channels (user_id, username, description) VALUES (?, ?, ?)",
        (update.effective_user.id, username, description)
    )
    db.commit()

    await update.message.reply_text(
        "کانال با موفقیت ثبت شد!"
    )


async def channels(update: Update, context: ContextTypes.DEFAULT_TYPE):
    result = db.execute(
        "SELECT username, description FROM channels"
    ).fetchall()

    if not result:
        await update.message.reply_text(
            "هنوز کانالی ثبت نشده است."
        )
        return

    text = "📢 فهرست کانال‌ها:\n\n"

    for username, description in result:
        text += f"{username}\n{description}\n\n"

    await update.message.reply_text(text)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/start - شروع\n"
        "/addchannel - ثبت کانال\n"
        "/channels - نمایش کانال‌ها"
    )


def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN تنظیم نشده است.")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("addchannel", addchannel))
    app.add_handler(CommandHandler("channels", channels))
    app.add_handler(CommandHandler("help", help_command))

    print("Bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
