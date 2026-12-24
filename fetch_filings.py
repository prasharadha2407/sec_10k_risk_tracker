import requests
import pandas as pd

# SEC requires you to identify yourself. Use your real name and email.
HEADERS = {"User-Agent": "prasharadha2407 prasharadhakumar@gmail.com"}


import time


def get_10k_filings(cik):
    """Return a DataFrame of all 10-K filings for a company,
    including older ones stored in EDGAR's overflow files."""
    cik_padded = str(cik).zfill(10)
    url = f"https://data.sec.gov/submissions/CIK{cik_padded}.json"

    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    data = response.json()

    # Start with the "recent" block, then add each older overflow file
    blocks = [data["filings"]["recent"]]
    for f in data["filings"].get("files", []):
        time.sleep(0.2)  # stay under SEC's rate limit
        extra_url = f"https://data.sec.gov/submissions/{f['name']}"
        extra = requests.get(extra_url, headers=HEADERS)
        extra.raise_for_status()
        blocks.append(extra.json())

    frames = [
        pd.DataFrame({
            "form": b["form"],
            "filing_date": b["filingDate"],
            "report_date": b["reportDate"],
            "accession_number": b["accessionNumber"],
            "document": b["primaryDocument"],
        })
        for b in blocks
    ]
    filings = pd.concat(frames, ignore_index=True)

    filings = filings[filings["form"] == "10-K"].copy()
    filings = filings.sort_values("filing_date", ascending=False)

    filings["url"] = filings.apply(
        lambda row: (
            f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/"
            f"{row['accession_number'].replace('-', '')}/{row['document']}"
        ),
        axis=1,
    )
    filings["company"] = data["name"]
    return filings.reset_index(drop=True)


if __name__ == "__main__":
    apple_cik = 320193
    df = get_10k_filings(apple_cik)
    print(df[["company", "filing_date", "url"]])