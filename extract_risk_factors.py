import re
import time
import warnings
from pathlib import Path

import requests
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

from fetch_filings import HEADERS, get_10k_filings

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)


def download_filing(url):
    """Download the raw HTML of a filing."""
    time.sleep(0.2)  # SEC allows max 10 requests/second; be polite
    response = requests.get(url, headers=HEADERS)
    response.raise_for_status()
    return response.text


def html_to_text(html):
    """Strip HTML tags and clean whitespace."""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style"]):
        tag.decompose()
    text = soup.get_text(separator=" ")
    text = text.replace("\xa0", " ")
    return re.sub(r"\s+", " ", text)

def loose(phrase):
    """Regex that tolerates a stray space inside words.

    Small-caps headings (e.g. Microsoft's) get split in the HTML, so
    'RISK FACTORS' can come out as 'R ISK F ACTORS' after text extraction.
    """
    words = [r"\s?".join(re.escape(c) for c in w) for w in phrase.split()]
    return r"\s+".join(words)

def extract_risk_factors(text):
    """Return the Item 1A section, or an empty string if not found."""
    start_pattern = r"item\s*1a\.?\s*[-–—:]?\s*" + loose("risk factors")
    end_pattern = (
        r"item\s*(?:1b|1c|2)\.?\s*[-–—:]?\s*(?:"
        + "|".join(loose(w) for w in ["unresolved", "cybersecurity", "properties"])
        + ")"
    )

    starts = [m.start() for m in re.finditer(start_pattern, text, re.IGNORECASE)]
    ends = [m.start() for m in re.finditer(end_pattern, text, re.IGNORECASE)]

    best = ""
    for s in starts:
        later_ends = [e for e in ends if e > s]
        if not later_ends:
            continue
        section = text[s:later_ends[0]]  # up to the first end marker after s
        if len(section) > len(best):
            best = section
    return best


if __name__ == "__main__":
    filings = get_10k_filings(320193)  # Apple
    latest = filings.iloc[0]
    print(f"Processing {latest['company']} 10-K filed {latest['filing_date']}")

    html = download_filing(latest["url"])
    text = html_to_text(html)
    risk = extract_risk_factors(text)

    print(f"Full filing: {len(text):,} characters")
    print(f"Risk Factors: {len(risk):,} characters")
    print(risk[:500])

    Path("data").mkdir(exist_ok=True)
    Path("data/apple_latest_risk.txt").write_text(risk, encoding="utf-8")