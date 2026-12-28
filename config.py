import os

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

APP_NAME = "گنجینه پارسی"

GANJOOR_API = "https://api.ganjoor.net/api/ganjoor"

DATABASE_PATH = "data/ganjoor.db"

PAGE_SIZE = 10

ADMIN_IDS = []

REQUEST_TIMEOUT = 20

if not BOT_TOKEN:
    raise RuntimeError(
        "BOT_TOKEN environment variable is not configured."
    )
