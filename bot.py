import os
import sqlite3
import logging

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

logging.basicConfig(level=logging.INFO)

db = sqlite3.connect(
    "channels.db",
    check_same_thread=False
)

db.execute("""
CREATE TABLE IF NOT EXISTS channels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER NOT NULL,
    chat_id INTEGER NOT NULL UNIQUE,
    username TEXT NOT NULL,
    description TEXT
)
""")

db.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    points INTEGER DEFAULT 0
)
""")

db.execute("""
CREATE TABLE IF NOT EXISTS completed (
    user_id INTEGER,
    channel_id INTEGER,
    PRIMARY KEY (user_id, channel_id)
)
""")

db.commit()


def get_points(user_id):
    db.execute(
        "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
        (user_id,)
    )
    db.commit()

    return db.execute(
        "SELECT points FROM users WHERE user_id=?",
        (user_id,)
    ).fetchone()[0]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id
    points = get_points(user_id)

    keyboard = [
        [
            InlineKeyboardButton(
                "➕ ثبت کانال",
                callback_data="add_help"
            )
        ],
        [
            InlineKeyboardButton(
                "📢 مأموریت‌ها",
                callback_data="tasks"
            )
        ],
        [
            InlineKeyboardButton(
                "📋 کانال‌های من",
                callback_data="mine"
            )
        ],
        [
            InlineKeyboardButton(
                "💰 امتیاز من",
                callback_data="points"
            )
        ]
    ]

    await update.message.reply_text(
        f"سلام! به ربات تبادل کانال خوش آمدی.\n\n"
        f"⭐ امتیاز شما: {points}\n\n"
        "از منوی زیر استفاده کن:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def add_help(update, context):

    await update.callback_query.answer()

    await update.callback_query.message.reply_text(
        "برای ثبت کانال از این دستور استفاده کن:\n\n"
        "/addchannel @username توضیحات کانال\n\n"
        "نکته: ربات باید در کانال ادمین باشد و "
        "شما نیز مدیر آن کانال باشید."
    )


async def add_channel(update, context):

    if len(context.args) < 2:
        await update.message.reply_text(
            "فرمت صحیح:\n"
            "/addchannel @channel توضیحات"
        )
        return

    username = context.args[0].replace("@", "")

    if not username.replace("_", "").isalnum():
        await update.message.reply_text(
            "نام کاربری کانال معتبر نیست."
        )
        return

    description = " ".join(context.args[1:])
    user_id = update.effective_user.id

    try:
        chat = await context.bot.get_chat("@" + username)

        bot_member = await context.bot.get_chat_member(
            chat.id,
            context.bot.id
        )

        if bot_member.status != "administrator":
            await update.message.reply_text(
                "ابتدا ربات را در کانال ادمین کن."
            )
            return

        owner = await context.bot.get_chat_member(
            chat.id,
            user_id
        )

        if owner.status not in ("administrator", "creator"):
            await update.message.reply_text(
                "فقط مدیران کانال می‌توانند آن را ثبت کنند."
            )
            return

        db.execute(
            """
            INSERT INTO channels
            (owner_id, chat_id, username, description)
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                chat.id,
                username,
                description
            )
        )

        db.commit()

        await update.message.reply_text(
            "✅ کانال با موفقیت ثبت شد!"
        )

    except sqlite3.IntegrityError:

        await update.message.reply_text(
            "این کانال قبلاً ثبت شده است."
        )

    except Exception as e:

        logging.error(str(e))

        await update.message.reply_text(
            "ثبت کانال انجام نشد. "
            "عمومی بودن کانال و دسترسی ربات را بررسی کن."
        )


async def show_tasks(query, context):

    user_id = query.from_user.id

    result = db.execute(
        """
        SELECT id, chat_id, username, description
        FROM channels
        WHERE owner_id != ?
        """,
        (user_id,)
    ).fetchall()

    keyboard = []

    for channel_id, chat_id, username, description in result:

        done = db.execute(
            """
            SELECT 1 FROM completed
            WHERE user_id=? AND channel_id=?
            """,
            (user_id, channel_id)
        ).fetchone()

        if done:
            continue

        try:
            member = await context.bot.get_chat_member(
                chat_id,
                user_id
            )

            if member.status in (
                "member",
                "administrator",
                "creator"
            ):
                continue

        except Exception:
            continue

        keyboard.append([
            InlineKeyboardButton(
                "📢 @" + username,
                url="https://t.me/" + username
            ),
            InlineKeyboardButton(
                "بررسی عضویت",
                callback_data=f"verify_{channel_id}"
            )
        ])

    if not keyboard:

        await query.message.reply_text(
            "فعلاً مأموریت جدیدی وجود ندارد."
        )

        return

    await query.message.reply_text(
        "📢 مأموریت‌های موجود:\n\n"
        "در صورت تمایل وارد کانال شو و سپس "
        "عضویت خودت را بررسی کن.\n"
        "هر عضویت تأییدشده ۱۰ امتیاز دارد.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def verify(update, context):

    query = update.callback_query

    await query.answer()

    user_id = query.from_user.id

    channel_id = int(
        query.data.split("_")[1]
    )

    channel = db.execute(
        """
        SELECT chat_id, owner_id
        FROM channels
        WHERE id=?
        """,
        (channel_id,)
    ).fetchone()

    if not channel:
        await query.message.reply_text(
            "این مأموریت دیگر وجود ندارد."
        )
        return

    chat_id, owner_id = channel

    if owner_id == user_id:
        await query.message.reply_text(
            "نمی‌توانی برای کانال خودت امتیاز بگیری."
        )
        return

    done = db.execute(
        """
        SELECT 1 FROM completed
        WHERE user_id=? AND channel_id=?
        """,
        (user_id, channel_id)
    ).fetchone()

    if done:
        await query.message.reply_text(
            "این مأموریت قبلاً ثبت شده است."
        )
        return

    try:

        member = await context.bot.get_chat_member(
            chat_id,
            user_id
        )

        if member.status not in (
            "member",
            "administrator",
            "creator"
        ):

            await query.message.reply_text(
                "هنوز عضویت شما تأیید نشده است."
            )
            return

        db.execute(
            """
            INSERT INTO completed
            (user_id, channel_id)
            VALUES (?, ?)
            """,
            (user_id, channel_id)
        )

        db.execute(
            """
            INSERT OR IGNORE INTO users (user_id)
            VALUES (?)
            """,
            (user_id,)
        )

        db.execute(
            """
            UPDATE users
            SET points = points + 10
            WHERE user_id=?
            """,
            (user_id,)
        )

        db.commit()

        await query.message.reply_text(
            "✅ عضویت تأیید شد!\n"
            "⭐ ۱۰ امتیاز دریافت کردی."
        )

    except Exception as e:

        logging.error(str(e))

        await query.message.reply_text(
            "بررسی عضویت انجام نشد. "
            "دسترسی ربات را بررسی کن."
        )


async def my_channels(update, context):

    user_id = update.effective_user.id

    result = db.execute(
        """
        SELECT username, description
        FROM channels
        WHERE owner_id=?
        """,
        (user_id,)
    ).fetchall()

    if not result:

        await update.message.reply_text(
            "هنوز کانالی ثبت نکرده‌ای."
        )
        return

    text = "📋 کانال‌های شما:\n\n"

    for username, description in result:

        text += (
            f"📢 @{username}\n"
            f"{description}\n\n"
        )

    await update.message.reply_text(text)


async def points(update, context):

    user_id = update.effective_user.id

    amount = get_points(user_id)

    await update.message.reply_text(
        f"💰 موجودی امتیاز شما: {amount}"
    )


async def stats(update, context):

    if update.effective_user.id != ADMIN_ID:
        return

    users = db.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    channels = db.execute(
        "SELECT COUNT(*) FROM channels"
    ).fetchone()[0]

    completed = db.execute(
        "SELECT COUNT(*) FROM completed"
    ).fetchone()[0]

    await update.message.reply_text(
        "📊 آمار مدیریت\n\n"
        f"👤 کاربران: {users}\n"
        f"📢 کانال‌ها: {channels}\n"
        f"✅ عضویت‌های تأییدشده: {completed}"
    )


async def buttons(update, context):

    query = update.callback_query

    if query.data == "add_help":
        await add_help(update, context)

    elif query.data == "tasks":
        await query.answer()
        await show_tasks(query, context)

    elif query.data == "mine":
        await query.answer()
        await my_channels(update, context)

    elif query.data == "points":
        await query.answer()
        await points(update, context)


def main():

    if not TOKEN:
        raise RuntimeError(
            "BOT_TOKEN تنظیم نشده است."
        )

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("addchannel", add_channel))
    app.add_handler(CommandHandler("channels", my_channels))
    app.add_handler(CommandHandler("points", points))
    app.add_handler(CommandHandler("stats", stats))

    app.add_handler(
        CallbackQueryHandler(
            verify,
            pattern=r"^verify_\d+$"
        )
    )

    app.add_handler(
        CallbackQueryHandler(buttons)
    )

    print("BOT STARTED")

    app.run_polling()


if __name__ == "__main__":
    main()
