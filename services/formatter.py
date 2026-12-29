from html import escape

def safe_text(value, default="نامشخص"):

if value is None:
    return default

value = str(value).strip()

if not value:
    return default

return escape(value, quote=True)

def get_field(data, *names, default=None):

if not isinstance(data, dict):
    return default

for name in names:

    value = data.get(name)

    if value is not None and value != "":
        return value

return default

def format_poet(poet):

if not isinstance(poet, dict):
    return "اطلاعات شاعر در دسترس نیست."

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

if not isinstance(poem, dict):
    return "اطلاعات شعر در دسترس نیست."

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

    if isinstance(verses, list):

        for verse in verses:

            if not isinstance(verse, dict):
                continue

            first = get_field(
                verse,
                "text",
                "Text"
            )

            second = get_field(
                verse,
                "text2",
                "Text2"
            )

            if first:
                lines.append(str(first))

            if second:
                lines.append(str(second))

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
