from telegram import ReplyKeyboardMarkup, KeyboardButton


def get_main_menu():

    keyboard = [

        [
            KeyboardButton("📚 فهرست شاعران"),
            KeyboardButton("🔎 جستجوی اشعار")
        ],

        [
            KeyboardButton("🎲 شعر تصادفی"),
            KeyboardButton("🔮 فال حافظ")
        ],

        [
            KeyboardButton("❤️ علاقه‌مندی‌های من"),
            KeyboardButton("📖 آثار شاعران")
        ],

        [
            KeyboardButton("ℹ️ درباره گنجینه پارسی")
        ]

    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        is_persistent=True,
        input_field_placeholder="از گنجینه پارسی چه می‌خواهید؟"
    )
