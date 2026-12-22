import pandas as pd

from fetch_filings import get_10k_filings
from extract_risk_factors import download_filing, html_to_text, extract_risk_factors

COMPANIES = {
    "Apple": 320193,
    "Microsoft": 789019,
    "Tesla": 1318605,
    "JPMorgan": 19617,
    "Goldman Sachs": 886982,
    "Amazon": 1018724,
    "Alphabet": 1652044,
    "Nvidia": 1045810,
    "Walmart": 104169,
    "Meta": 1326801,
}

rows = []
for name, cik in COMPANIES.items():
    print(f"Testing {name}...")
    try:
        latest = get_10k_filings(cik).iloc[0]
        text = html_to_text(download_filing(latest["url"]))
        risk = extract_risk_factors(text)
        n = len(risk)
        status = "OK" if 20_000 <= n <= 250_000 else "CHECK"
        note = ""
    except Exception as e:
        n, status, note = 0, "ERROR", str(e)[:80]
    rows.append({"company": name, "chars": n, "status": status, "note": note})

results = pd.DataFrame(rows)
print(results.to_string(index=False))