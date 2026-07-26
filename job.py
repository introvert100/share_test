from datetime import datetime
from zoneinfo import ZoneInfo

from config import SYMBOLS
from scraper import get_ltp_for
from telegram_sender import send_telegram

DHAKA_TZ = ZoneInfo("Asia/Dhaka")


def format_message(results):
    now = datetime.now(DHAKA_TZ).strftime("%I:%M %p")
    lines = [f"📈 DSE LTP Update ({now})"]
    for r in results:
        if r["found"]:
            lines.append(f"{r['symbol']}: {r['ltp']} ({r['changePct']}%)")
        else:
            lines.append(f"{r['symbol']}: not found")
    return "\n".join(lines)


def run_once():
    print(f"[job] running at {datetime.now(DHAKA_TZ).isoformat()}")
    results = get_ltp_for(SYMBOLS)
    message = format_message(results)
    print(message)
    sent = send_telegram(message)
    return {"results": results, "message": message, "sent": sent}


def is_within_market_window():
    """Sun-Thu (DSE trading days), 10am-3pm, Asia/Dhaka."""
    now = datetime.now(DHAKA_TZ)
    is_trading_day = now.weekday() in (6, 0, 1, 2, 3)  # Sun=6,Mon=0,...Thu=3
    is_trading_hour = 10 <= now.hour <= 15
    return is_trading_day and is_trading_hour
