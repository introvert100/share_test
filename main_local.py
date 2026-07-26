"""
Local always-on version. Use this if you're running on your own machine
or a server that never sleeps (a VPS, a Raspberry Pi, etc). For Render's
free tier, use app.py + an external pinger instead - see README.md.

Run:
    python main_local.py          # starts the scheduler, runs forever
    python main_local.py once     # runs a single check immediately (for testing)
"""

import sys
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from job import run_once

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "once":
        run_once()
        sys.exit(0)

    scheduler = BlockingScheduler(timezone="Asia/Dhaka")

    # Every 15 minutes, 10:00-14:45, Sunday-Thursday (DSE trading days)
    scheduler.add_job(
        run_once,
        CronTrigger(day_of_week="sun,mon,tue,wed,thu", hour="10-14", minute="0,15,30,45"),
    )
    # Also fire exactly at 15:00 (3:00 PM)
    scheduler.add_job(
        run_once,
        CronTrigger(day_of_week="sun,mon,tue,wed,thu", hour="15", minute="0"),
    )

    print("DSE Telegram alert scheduler started (local mode).")
    print("Runs every 15 min, 10:00 AM-3:00 PM (Asia/Dhaka), Sun-Thu.")
    scheduler.start()
