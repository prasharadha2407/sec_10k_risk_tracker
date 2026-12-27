import re
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("data/risk_factors.csv")
df["filing_year"] = pd.to_datetime(df["filing_date"]).dt.year
df["words"] = df["text"].str.split().str.len()

# (?i:...) makes only that part case-insensitive, so "AI" won't match "said"
TERMS = {
    "inflation": r"(?i:\binflation)",
    "AI": r"(?i:artificial intelligence)|\bAI\b",
    "cybersecurity": r"(?i:cyber)",
    "climate": r"(?i:climate)",
    "tariffs": r"(?i:\btariffs?\b)",
    "pandemic/COVID": r"(?i:pandemic|covid)",
    "geopolitical": r"(?i:geopolitic)",
    "interest rates": r"(?i:interest rates?)",
}

for term, pattern in TERMS.items():
    counts = df["text"].apply(lambda t: len(re.findall(pattern, t)))
    df[term] = counts / df["words"] * 10_000  # mentions per 10,000 words

# Save the numbers (results/ is committed, data/ is not)
Path("results").mkdir(exist_ok=True)
Path("images").mkdir(exist_ok=True)
cols = ["company", "fiscal_year", "filing_year", "words"] + list(TERMS)
df[cols].round(2).to_csv("results/keyword_rates.csv", index=False)

# Average across the 10 companies, by filing year
trend = df.groupby("filing_year")[list(TERMS)].mean()
print(trend.round(1))

fig, axes = plt.subplots(2, 4, figsize=(15, 7), sharex=True)
for ax, term in zip(axes.flat, TERMS):
    ax.plot(trend.index, trend[term], marker="o")
    ax.set_title(term)
    ax.grid(alpha=0.3)
    ax.set_xticks(trend.index)
fig.suptitle("Risk-factor keyword mentions per 10,000 words (average of 10 companies)")
fig.tight_layout()
fig.savefig("images/keyword_trends.png", dpi=150)

# AI by company: who talks about it most, and since when?
print("\nAI mentions per 10,000 words")
print(df.pivot_table(index="company", columns="filing_year", values="AI").round(1))