from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def poets_keyboard(poets):

    buttons = []

    for poet in poets:

        if not isinstance(poet, dict):
            continue

        name = (
            poet.get("nickname")
            or poet.get("Nickname")
            or poet.get("name")
            or poet.get("Name")
        )

        slug = (
            poet.get("urlSlug")
            or poet.get("UrlSlug")
        )

        if not name or not slug:
            continue

        buttons.append([
            InlineKeyboardButton(
                str(name)[:60],
                callback_data=f"poet:{slug}"
            )
        ])

    return InlineKeyboardMarkup(buttons)


def poems_keyboard(poems):

    buttons = []

    for poem in poems:

        if not isinstance(poem, dict):
            continue

        title = (
            poem.get("title")
            or poem.get("Title")
            or "بدون عنوان"
        )

        poem_id = (
            poem.get("id")
            or poem.get("Id")
        )

        if poem_id is None:
            continue

        buttons.append([
            InlineKeyboardButton(
                str(title)[:60],
                callback_data=f"poem:{poem_id}"
            )
        ])

    return InlineKeyboardMarkup(buttons)


def pagination_keyboard(page, total_pages, prefix):

    buttons = []

    navigation = []

    if page > 1:

        navigation.append(
            InlineKeyboardButton(
                "⬅️ قبلی",
                callback_data=f"{prefix}:page:{page - 1}"
            )
        )

    if page < total_pages:

        navigation.append(
            InlineKeyboardButton(
                "بعدی ➡️",
                callback_data=f"{prefix}:page:{page + 1}"
            )
        )

    if navigation:
        buttons.append(navigation)

    buttons.append([
        InlineKeyboardButton(
            f"صفحه {page} از {total_pages}",
            callback_data="noop"
        )
    ])

    return InlineKeyboardMarkup(buttons)


def poem_actions_keyboard(poem_id, is_favorite=False):

    favorite_text = (
        "💔 حذف از علاقه‌مندی‌ها"
        if is_favorite
        else "❤️ افزودن به علاقه‌مندی‌ها"
    )

    return InlineKeyboardMarkup([

        [
            InlineKeyboardButton(
                favorite_text,
                callback_data=f"favorite:{poem_id}"
            )
        ],

        [
            InlineKeyboardButton(
                "📏 بررسی وزن شعر",
                callback_data=f"rhythm:{poem_id}"
            )
        ],

        [
            InlineKeyboardButton(
                "🔍 بررسی قافیه",
                callback_data=f"rhyme:{poem_id}"
            )
        ]

    ])
