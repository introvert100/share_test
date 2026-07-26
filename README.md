# DSE → Telegram LTP Alert (Python, Render-hosted)

Sends the LTP (Last Traded Price) of stocks you choose, from
[amarstock.com/latest-share-price](https://www.amarstock.com/latest-share-price),
to your Telegram every 15 minutes, 10:00 AM–3:00 PM Bangladesh time,
Sunday–Thursday.

Telegram was picked over WhatsApp options because it's genuinely free with
no daily limits, no "join sandbox" friction, and no trial-account message
prefixes — just a 2-minute one-time setup.

## Important honest note on the scraper

I built the scraper with **two parsing strategies** (a real `<table>`
parser, and a text-pattern fallback that works even if the data isn't in
a real table) because I can't fetch amarstock.com from my own sandbox to
verify which structure the live page actually returns over a plain HTTP
request. Both strategies are unit-tested against realistic sample data
(see `test_parsing.py`) and both work correctly on that data — but you
should run `python scraper.py` yourself once to confirm it also works
against the real live site (see Step 1 below). If it doesn't find your
symbols, the debug print statements will show exactly why, and we can
adjust from there.

## 1. Test the scraper locally first (do this before anything else)

```bash
pip install -r requirements.txt
python scraper.py
```

You should see debug output ending with something like:
```
{'symbol': 'SQURPHARMA', 'ltp': '220.30', 'changePct': '-0.23', 'found': True}
{'symbol': 'GP', 'ltp': '258.20', 'changePct': '-0.31', 'found': True}
{'symbol': 'BEXIMCO', 'ltp': '24.40', 'changePct': '-4.69', 'found': True}
```

If any say `'found': False`, paste the full debug output (the lines
starting with `[scraper]`) back to me and we'll fix it together.

## 2. Set up a Telegram bot (free, ~2 minutes)

1. In Telegram, search for **@BotFather** and start a chat.
2. Send `/newbot`, give it a name and a username (must end in `bot`,
   e.g. `dse_alert_bot`).
3. BotFather replies with a **token** like
   `123456789:AAExampleTokenHere`. Copy it.
4. Now find your bot by its username and send it any message (e.g. "hi") —
   this is required so the bot is allowed to message you back.
5. Get your **chat ID**: open this URL in your browser (replace
   `<TOKEN>` with your token):
   ```
   https://api.telegram.org/bot<TOKEN>/getUpdates
   ```
   Look for `"chat":{"id":123456789,...}` in the response — that number
   is your `TELEGRAM_CHAT_ID`.

## 3. Configure the app

Edit `config.py` (or set these as environment variables later on Render):

- `SYMBOLS` — comma-separated trading codes, e.g. `"SQURPHARMA,GP,BEXIMCO"`
- `TELEGRAM_BOT_TOKEN` — from step 2
- `TELEGRAM_CHAT_ID` — from step 2
- `RUN_SECRET` — make up any random string yourself; protects your `/run`
  endpoint from strangers

## 4. Test sending a message end-to-end, locally

```bash
python main_local.py once
```

This runs one check immediately (ignores the schedule/time window) and
should send you a Telegram message right away.

## 5. Deploy to Render (free)

1. Push this folder to a GitHub repo.
2. On render.com, click **New → Web Service**, connect your repo.
3. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Instance Type:** Free
4. Under **Environment**, add `SYMBOLS`, `TELEGRAM_BOT_TOKEN`,
   `TELEGRAM_CHAT_ID`, `RUN_SECRET` as environment variables.
5. Deploy. Once live, note your URL, e.g. `https://dse-alert.onrender.com`.
6. Test it: visit
   `https://dse-alert.onrender.com/run-now?key=YOUR_RUN_SECRET`
   You should get a Telegram message within a few seconds (first request
   may take 20–50s if the free instance was asleep).

## 6. Schedule the pings with cron-job.org (free)

Render's free tier has no built-in cron, so an external free scheduler
pings your `/run` endpoint on a schedule — the ping wakes the app and
triggers the check.

1. Create a free account at cron-job.org.
2. Create a new cron job:
   - **URL:** `https://dse-alert.onrender.com/run?key=YOUR_RUN_SECRET`
   - **Schedule:** every 15 minutes
   - **Time range:** 10:00–15:00
   - **Days:** Sunday–Thursday
   - **Timezone:** Asia/Dhaka
3. Save and enable it.

`/run` double-checks the day/time window itself before sending, so a
stray ping outside those hours is skipped silently — `/run-now` skips
that check, for manual testing only.

## Alternative: skip Render entirely, run on your own always-on machine

If you have a VPS, home server, or Raspberry Pi that stays on:

```bash
pip install -r requirements.txt
python main_local.py
```

Leave it running (or use `pm2`/`systemd`/`screen`) — no Render, no
cron-job.org needed; it schedules itself.

## Files

- `scraper.py` — fetches + parses AmarStock (two strategies, debug logging)
- `telegram_sender.py` — sends messages via Telegram Bot API
- `job.py` — shared scrape → format → send logic, plus market-window check
- `app.py` — Flask app for Render (`/run`, `/run-now`)
- `main_local.py` — self-scheduling always-on alternative to Render
- `test_parsing.py` — offline tests proving the parsing logic works on
  realistic sample data

## Notes

- This scrapes a public webpage, not an official API — if AmarStock
  changes their page layout, `scraper.py` may need small tweaks.
- Some sites block plain scripted requests (anti-bot protection). If
  `python scraper.py` returns nothing at all even though the browser
  shows data fine, that's the likely cause, and we'd need a headless
  browser (Playwright) instead of plain `requests` — tell me if you hit
  this and I'll adapt the script.
- Respect AmarStock's terms of use — personal/light use, not high-frequency
  polling.
