from html import escape


def safe_text(value, default="نامشخص"):

    if value is None:
        return default

    value = str(value).strip()

    return escape(value) if value else default


def get_field(data, *names, default=None):

    if not isinstance(data, dict):
        return default

    for name in names:

        value = data.get(name)

        if value is not None:
            return value

    return default


def format_poet(poet):

    name = safe_text(
        get_field(
            poet,
            "nickname",
            "Nickname",
            "name",
            "Name"
        )
    )

    biography = safe_text(
        get_field(
            poet,
            "biography",
            "Biography"
        ),
        "زندگی‌نامه‌ای ثبت نشده است."
    )

    return (
        f"✍️ <b>{name}</b>\n\n"
        f"📖 <b>زندگی‌نامه:</b>\n"
        f"{biography}"
    )


def format_poem(poem):

    title = safe_text(
        get_field(
            poem,
            "title",
            "Title"
        ),
        "بدون عنوان"
    )

    poet = get_field(
        poem,
        "poet",
        "Poet",
        default={}
    )

    poet_name = safe_text(
        get_field(
            poet,
            "nickname",
            "Nickname",
            "name",
            "Name"
        )
    )

    content = get_field(
        poem,
        "plainText",
        "PlainText",
        "text",
        "Text"
    )

    if not content:

        verses = get_field(
            poem,
            "verses",
            "Verses",
            default=[]
        )

        lines = []

        for verse in verses:

            if isinstance(verse, dict):

                line = get_field(
                    verse,
                    "text",
                    "Text"
                )

                if line:
                    lines.append(str(line))

        content = "\n".join(lines)

    content = safe_text(
        content,
        "متن شعر در دسترس نیست."
    )

    return (
        f"📜 <b>{title}</b>\n"
        f"✍️ شاعر: {poet_name}\n\n"
        f"{content}"
    )
