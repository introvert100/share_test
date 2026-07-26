"""
Render deployment entry point.

Render's free web services spin down when idle and free Cron Jobs aren't
available, so instead: this exposes a /run endpoint, and a free external
scheduler (cron-job.org) pings it every 15 min during market hours. The
ping both wakes the service up and triggers the job. See README.md.
"""

from flask import Flask, request
from config import RUN_SECRET
from job import run_once, is_within_market_window

app = Flask(__name__)


@app.route("/")
def home():
    return "DSE Telegram alert service is running. Use /run?key=... to trigger a check."


@app.route("/run")
def run_endpoint():
    if request.args.get("key") != RUN_SECRET:
        return "Unauthorized: missing or wrong ?key=", 401

    if not is_within_market_window():
        msg = "Outside market window (10am-3pm, Sun-Thu, Asia/Dhaka) - skipped."
        print("[run]", msg)
        return msg, 200

    result = run_once()
    return f"OK - sent={result['sent']}\n\n{result['message']}", 200


@app.route("/run-now")
def run_now_endpoint():
    """Bypasses the time-window check - handy for manual testing."""
    if request.args.get("key") != RUN_SECRET:
        return "Unauthorized: missing or wrong ?key=", 401

    result = run_once()
    return f"OK - sent={result['sent']}\n\n{result['message']}", 200


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=port)
