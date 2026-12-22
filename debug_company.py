import re
import sys

from fetch_filings import get_10k_filings
from extract_risk_factors import download_filing, html_to_text

CIKS = {"microsoft": 789019, "meta": 1326801}
cik = CIKS[sys.argv[1]]

text = html_to_text(download_filing(get_10k_filings(cik).iloc[0]["url"]))

print("--- every 'risk factors' mention ---")
for m in re.finditer(r"risk\s+factors", text, re.IGNORECASE):
    print(m.start(), "|", text[max(0, m.start() - 40): m.start() + 60])

print("\n--- every 'item 1b / 1c / 2' mention ---")
for m in re.finditer(r"item\s*(1b|1c|2)\b", text, re.IGNORECASE):
    print(m.start(), "|", text[max(0, m.start() - 20): m.start() + 80])