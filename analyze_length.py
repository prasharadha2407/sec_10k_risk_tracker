from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("data/risk_factors.csv")

# One row per fiscal year, one column per company
pivot = df.pivot_table(index="fiscal_year", columns="company", values="length")
print(pivot.round(0))

Path("images").mkdir(exist_ok=True)
pivot.plot(marker="o", figsize=(10, 6))
plt.title("Length of 10-K Risk Factors section by company (characters)")
plt.xlabel("Fiscal year")
plt.ylabel("Characters")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("images/length_by_year.png", dpi=150)
print("Saved images/length_by_year.png")