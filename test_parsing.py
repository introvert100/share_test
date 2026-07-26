"""
Standalone test: verifies the parsing logic actually extracts the right
values, using a locally-built sample that mirrors the real page's
structure (since the live site isn't reachable from this sandbox).
"""
from bs4 import BeautifulSoup
from scraper import _strategy_table, _strategy_text_pattern

# Sample 1: a real <table> structure (like a classic server-rendered page)
table_html = """
<html><body>
<table>
<tr><th>Trading code</th><th>LTP</th><th>Change %</th><th>High</th><th>Low</th></tr>
<tr><td>SQURPHARMA</td><td>220.30</td><td>-0.23</td><td>222.00</td><td>220.00</td></tr>
<tr><td>GP</td><td>258.20</td><td>-0.31</td><td>259.30</td><td>257.30</td></tr>
<tr><td>BEXIMCO</td><td>24.40</td><td>-4.69</td><td>25.80</td><td>24.20</td></tr>
</table>
</body></html>
"""

# Sample 2: div-based grid (no real <table> tag) - simulates JS-rendered grids
div_html = """
<html><body>
<div class="header">Trading code LTP Change % High Low</div>
<div class="row"><span>SQURPHARMA</span><span>220.30</span><span>-0.23</span></div>
<div class="row"><span>GP</span><span>258.20</span><span>-0.31</span></div>
<div class="row"><span>BEXIMCO</span><span>24.40</span><span>-4.69</span></div>
</body></html>
"""

symbols = ["SQURPHARMA", "GP", "BEXIMCO"]

print("=== Test 1: real <table> structure ===")
soup1 = BeautifulSoup(table_html, "html.parser")
result1 = _strategy_table(soup1, symbols)
print("Table strategy result:", result1)
assert result1["SQURPHARMA"]["ltp"] == "220.30"
assert result1["GP"]["ltp"] == "258.20"
assert result1["BEXIMCO"]["ltp"] == "24.40"
print("PASSED\n")

print("=== Test 2: div-based grid (table strategy should find nothing) ===")
soup2 = BeautifulSoup(div_html, "html.parser")
result2 = _strategy_table(soup2, symbols)
print("Table strategy result (expect empty):", result2)
assert result2 == {}
print("PASSED (as expected, falls through to text-pattern)\n")

print("=== Test 3: text-pattern fallback on the div-based grid ===")
result3 = _strategy_text_pattern(soup2, symbols)
print("Text-pattern strategy result:", result3)
assert result3["SQURPHARMA"]["ltp"] == "220.30"
assert result3["GP"]["ltp"] == "258.20"
assert result3["BEXIMCO"]["ltp"] == "24.40"
print("PASSED\n")

print("ALL TESTS PASSED")
