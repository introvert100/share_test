"""
Fetches the AmarStock "Latest Share Price" page and extracts LTP (Last
Traded Price) + Change % for the symbols you ask for.

Two strategies are tried, in order, because we can't be 100% sure ahead
of time how the live page is structured (real <table> tag vs. a
JavaScript-rendered grid vs. anti-bot blocking):

  1. TABLE STRATEGY - look for a <table> whose header row contains
     "Trading code" and "LTP", then read cells row by row.
  2. TEXT-PATTERN STRATEGY (fallback) - take the page's plain visible
     text and, for each symbol, use a regex to find the symbol code
     immediately followed by two numbers (LTP and Change %). This works
     even if the data isn't inside a real <table> element, as long as
     it's present in the HTML at all.

If NEITHER strategy finds your symbols, the debug prints below will
show you exactly why (empty response? no tables? symbol text truly
absent?) - check those in your terminal or Render logs.
"""

import re
import requests
from bs4 import BeautifulSoup
from config import SOURCE_URL

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def _fetch_html():
    resp = requests.get(SOURCE_URL, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    return resp.text


def _strategy_table(soup, symbols_upper):
    """Try to parse a real <table> with 'Trading code' + 'LTP' header."""
    prices = {}
    tables = soup.find_all("table")
    print(f"[scraper] (table strategy) tables found: {len(tables)}")

    for table in tables:
        first_row_text = table.find("tr")
        header_text = first_row_text.get_text(" ", strip=True).lower() if first_row_text else ""
        if "trading code" not in header_text or "ltp" not in header_text:
            continue

        for row in table.find_all("tr"):
            cells = [c.get_text(strip=True) for c in row.find_all("td")]
            if len(cells) < 3:
                continue
            code = cells[0].upper()
            if code in symbols_upper:
                prices[code] = {"ltp": cells[1], "changePct": cells[2]}

    return prices


def _strategy_text_pattern(soup, symbols_upper):
    """
    Fallback: search the page's flattened visible text for
    'SYMBOL <number> <number>' patterns - matches the visual order data
    is shown in, regardless of whether it's a real table or JS-rendered
    divs/spans.
    """
    text = soup.get_text(" ", strip=True)
    prices = {}

    for symbol in symbols_upper:
        # Symbol, then two numbers (possibly negative/decimal), e.g.
        # "SQURPHARMA 220.30 -0.23"
        pattern = re.compile(
            rf"\b{re.escape(symbol)}\b\s+([\-]?\d[\d,]*\.?\d*)\s+([\-]?\d[\d,]*\.?\d*)"
        )
        match = pattern.search(text)
        if match:
            prices[symbol] = {"ltp": match.group(1), "changePct": match.group(2)}

    return prices


def get_ltp_for(symbols):
    """
    Returns a list of dicts: {symbol, ltp, changePct, found}
    """
    symbols_upper = [s.strip().upper() for s in symbols]

    html = _fetch_html()
    print(f"[scraper] raw HTML length: {len(html)} chars")
    for s in symbols_upper:
        print(f"[scraper] does raw HTML contain '{s}'? {s in html.upper()}")

    soup = BeautifulSoup(html, "lxml")

    prices = _strategy_table(soup, symbols_upper)
    print(f"[scraper] table strategy found: {list(prices.keys())}")

    missing = [s for s in symbols_upper if s not in prices]
    if missing:
        fallback_prices = _strategy_text_pattern(soup, missing)
        print(f"[scraper] text-pattern strategy found: {list(fallback_prices.keys())}")
        prices.update(fallback_prices)

    results = []
    for symbol in symbols_upper:
        hit = prices.get(symbol)
        results.append({
            "symbol": symbol,
            "ltp": hit["ltp"] if hit else None,
            "changePct": hit["changePct"] if hit else None,
            "found": bool(hit),
        })

    return results


if __name__ == "__main__":
    # Quick manual test: `python scraper.py`
    from config import SYMBOLS
    for r in get_ltp_for(SYMBOLS):
        print(r)
