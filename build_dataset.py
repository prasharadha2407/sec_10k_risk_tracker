import logging
from pathlib import Path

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
YEARS = 5
MIN_CHARS = 10_000

Path("data/raw").mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename="data/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


def get_html(row):
    """Download a filing, or reuse the cached copy on reruns."""
    cache = Path("data/raw") / f"{row['accession_number']}.html"
    if cache.exists():
        return cache.read_text(encoding="utf-8")
    html = download_filing(row["url"])
    cache.write_text(html, encoding="utf-8")
    return html


records, failures = [], []

for name, cik in COMPANIES.items():
    try:
        filings = get_10k_filings(cik).head(YEARS)
        if len(filings) < YEARS:
            logging.warning("%s: only %d filings found", name, len(filings))
            print(f"WARN  {name}: only {len(filings)} 10-Ks found")
    except Exception as e:
        logging.error("%s: could not fetch filing list: %s", name, e)
        failures.append({"company": name, "year": None, "reason": str(e)})
        continue

    for _, row in filings.iterrows():
        year = int((row["report_date"] or row["filing_date"])[:4])
        try:
            risk = extract_risk_factors(html_to_text(get_html(row)))
            if len(risk) < MIN_CHARS:
                raise ValueError(f"section too short ({len(risk)} chars)")
            records.append({
                "company": name,
                "fiscal_year": year,
                "filing_date": row["filing_date"],
                "url": row["url"],
                "length": len(risk),
                "text": risk,
            })
            logging.info("%s %s OK (%d chars)", name, year, len(risk))
            print(f"OK    {name} {year}")
        except Exception as e:
            logging.error("%s %s FAILED: %s", name, year, e)
            failures.append({"company": name, "year": year, "reason": str(e)})
            print(f"FAIL  {name} {year}: {e}")

pd.DataFrame(records).to_csv("data/risk_factors.csv", index=False)
pd.DataFrame(failures).to_csv("data/failures.csv", index=False)
print(f"\nSaved {len(records)} sections, {len(failures)} failures")