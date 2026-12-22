import requests
import pandas as pd

# SEC requires you to identify yourself. Use your real name and email.
HEADERS = {"User-Agent": "prasharadha2407 prasharadhakumar@gmail.com"}


def get_10k_filings(cik):
    """Return a DataFrame of all recent 10-K filings for a company.

    cik: the company's CIK number as an integer or string, e.g. 320193
    """
    cik_padded = str(cik).zfill(10)  # EDGAR expects 10 digits
    url = f"https://data.sec.gov/submissions/CIK{cik_padded}.json"

    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()  # stops with a clear error if the request failed
    data = response.json()

    recent = data["filings"]["recent"]
    filings = pd.DataFrame({
        "form": recent["form"],
        "filing_date": recent["filingDate"],
        "report_date": recent["reportDate"],
        "accession_number": recent["accessionNumber"],
        "document": recent["primaryDocument"],
    })

    # Keep only annual reports
    filings = filings[filings["form"] == "10-K"].copy()

    # Build the direct link to each filing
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