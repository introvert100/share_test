"""
Edit these, or (recommended once deployed) set them as environment
variables on Render instead of hardcoding secrets here.
"""
import os

# Trading codes exactly as they appear on AmarStock (case-insensitive)
SYMBOLS = os.environ.get("SYMBOLS", "SQURPHARMA,GP,BEXIMCO").split(",")

# Page we scrape
SOURCE_URL = "https://www.amarstock.com/latest-share-price"

# ── Telegram Bot (see README.md for how to get these) ──
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "YOUR_CHAT_ID_HERE")

# A secret you make up yourself, used to protect the /run endpoint
# so random people on the internet can't trigger your job.
RUN_SECRET = os.environ.get("RUN_SECRET", "change-this-to-a-random-string")
