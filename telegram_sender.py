import requests
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID


def send_telegram(message: str) -> bool:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        resp = requests.post(
            url,
            data={"chat_id": TELEGRAM_CHAT_ID, "text": message},
            timeout=15,
        )
        ok = resp.status_code == 200 and resp.json().get("ok")
        if ok:
            print("[telegram] sent successfully")
        else:
            print(f"[telegram] failed: {resp.status_code} {resp.text}")
        return bool(ok)
    except Exception as e:
        print(f"[telegram] error: {e}")
        return False
