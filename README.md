# SEC 10-K Risk Factors Tracker

A Python pipeline that downloads annual reports (10-Ks) from SEC EDGAR, extracts the **Risk Factors** section (Item 1A), and measures how companies' stated risks change over time.

**Scope:** 10 companies, 5 filings each (2022 to 2026), 50 filings in total: Apple, Microsoft, Alphabet, Amazon, Meta, Nvidia, Tesla, Walmart, JPMorgan, Goldman Sachs.

## Why this project

Every US public company must list the risks that could hurt its business in its 10-K. These sections run to tens of thousands of words and are rarely read end to end. This project turns them into numbers, so you can see *what* companies worry about and *when* that changed.

## Key findings

![Keyword trends](images/keyword_trends.png)

Rates are mentions per 10,000 words, averaged across the 10 companies.

- **AI became a headline risk.** Average AI mentions rose from about 3 (2022 filings) to about 27 (2026 filings), roughly 8x. The biggest jump came in the 2024 filings (about 6 to 14), suggesting companies took about a year after ChatGPT's launch to write AI into formal risk language.
- **Late movers are visible.** JPMorgan went from 0 to 14.5 over four years, Apple from 6.1 to 37.3 in a single year, and Walmart stayed near 0 until 2024.
- **COVID faded**, from about 16.5 to 1.9 mentions per 10,000 words.
- **Tariffs surged recently**: flat at about 1.3 to 1.5 through 2024, then 2.9 (2025) and 4.5 (2026).
- **Cybersecurity** (6.9 to 10.9) and **geopolitical risk** (2.3 to 4.6) grew steadily.
- **Inflation** peaked in the 2023 filings (about 2.2) and has stayed near 2 since.
- **Climate** mentions fell in the latest filings (about 4.8 to 3.2). I have not investigated why.

### Caveats

- Only 10 large companies, so these findings describe *this sample*, not companies in general.
- Microsoft and Nvidia sell AI products, so their early AI mentions are not purely risk language.
- Timing patterns do not prove cause.
- Fiscal years differ by company (for example Walmart's year ends in January), so the analysis uses **filing year** to compare companies.

## How it works

1. **`fetch_filings.py`** queries the EDGAR submissions API for a company's 10-K list, including older filings stored in EDGAR's overflow files.
2. **`extract_risk_factors.py`** downloads a filing, converts the HTML to text, and extracts Item 1A with regular expressions.
3. **`build_dataset.py`** runs this for every company and year, caches downloads, logs failures, and saves `data/risk_factors.csv`.
4. **`analyze_length.py`** and **`analyze_keywords.py`** measure section length and keyword rates, and save charts and `results/keyword_rates.csv`.
5. **`app.py`** is a Streamlit dashboard over the results.

## Problems I had to solve

- **Table of contents matches.** "Item 1A. Risk Factors" appears in the table of contents and in cross-references, not only at the real section. The extractor tries every start match and keeps the longest span.
- **Split small-caps headings.** Microsoft's headings extract as `R ISK F ACTORS`, which broke the regex and returned 25 characters. A tolerant pattern that allows a stray space inside words fixed it.
- **Silently missing filings.** The pipeline reported no errors, but a chart showed some companies had fewer than 5 filings. EDGAR's `recent` block holds only the latest filings, and older ones live in overflow files. After fetching those too, every company had 5. I now log a warning whenever fewer than 5 filings are found.
- **Checking my own output.** I verified suspicious results by reading the raw text. For example, JPMorgan's 2025 section is shorter than 2024's, and it ends cleanly at the right place, so the change appears real.

## Run it yourself

```bash
git clone https://github.com/prasharadha2407/sec-10k-risk-tracker.git
cd sec-10k-risk-tracker
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

SEC requires a real contact in the request header. Edit `HEADERS` in `fetch_filings.py` with your name and email, then:

```bash
python build_dataset.py        # downloads filings into data/ (not committed)
python analyze_keywords.py     # writes results/ and images/
streamlit run app.py           # opens the dashboard
```

The dashboard only needs `results/keyword_rates.csv`, which is committed, so it runs without re-downloading anything.

## Tech

Python, requests, BeautifulSoup, lxml, pandas, matplotlib, Streamlit.

## Limitations and next steps

- Keyword counting is simple and does not understand context (a mention of "AI" can be a product or a risk).
- Possible extensions: TF-IDF to find distinctive words per year, and comparing language changes with stock returns.

Data source: [SEC EDGAR](https://www.sec.gov/edgar). This is a student project, not investment advice.