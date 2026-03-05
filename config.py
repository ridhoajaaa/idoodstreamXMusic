import os
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "")
STRING_SESSION = os.getenv("STRING_SESSION", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
MONGO_DB_URL = os.getenv("MONGO_DB_URL", "")
OWNER_ID = int(os.getenv("OWNER_ID", "123456789"))
LOGGER_ID = int(os.getenv("LOGGER_ID", "0"))
PREFIX = ["/", "!", "."]
COOKIE_URL = os.getenv("COOKIE_URL", None)