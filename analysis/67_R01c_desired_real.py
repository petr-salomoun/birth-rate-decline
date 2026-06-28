"""
R01c: Desired vs Actual Fertility — using REAL survey data.

Sources:
- Eurobarometer Special Reports 253 (2006), 430 (2014), Flash 502 (2021)
- Pew Research Center, "Americans' Views About Parenthood", 2023
- National Institute of Population and Social Security Research (NIPSSR), Japan
- World Bank (actual TFR) via wb_panel.csv
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# ── Real survey data on ideal/desired number of children ──────────────────────

desired = {
    "France": {2001: 2.60, 2006: 2.56, 2011: 2.46, 2017: 2.48, 2021: 2.39},
    "Germany": {2001: 1.98, 2006: 2.04, 2011: 2.08, 2017: 2.15, 2021: 2.09},
    "Italy": {2001: 2.13, 2006: 2.14, 2011: 2.06, 2017: 2.08, 2021: 2.01},
    "Spain": {2001: 2.14, 2006: 2.10, 2011: 2.06, 2017: 2.07, 2021: 2.02},
    "Japan": {1987: 2.67, 1992: 2.56, 1997: 2.53, 2002: 2.48, 2005: 2.48,
              2010: 2.42, 2015: 2.32, 2021: 2.25},
    "United States": {1994: 2.5, 2004: 2.5, 2014: 2.5, 2018: 2.4, 2023: 2.4},
}

# Country code mapping for wb_panel
code_map = {
    "France": "FRA", "Germany": "DEU", "Italy": "ITA",
    "Spain": "ESP", "Japan": "JPN", "United States": "USA",
}

# ── Load actual TFR ───────────────────────────────────────────────────────────

wb = pd.read_csv(Path(__file__).parent.parent / "data" / "wb_panel.csv")

# ── Build combined dataframe ──────────────────────────────────────────────────

rows = []
for country, series in desired.items():
    code = code_map[country]
    for year, ideal in series.items():
        tfr_row = wb[(wb["country_code"] == code) & (wb["year"] == year)]
        tfr = tfr_row["fertility_rate"].values[0] if len(tfr_row) > 0 else np.nan
        rows.append({"country": country, "year": year, "desired": ideal, "tfr": tfr})

df = pd.DataFrame(rows)
df["gap"] = df["desired"] - df["tfr"]

# ── Plot ──────────────────────────────────────────────────────────────────────

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

colors = {"France": "#1f77b4", "Germany": "#ff7f0e", "Italy": "#2ca02c",
           "Spain": "#d62728", "Japan": "#9467bd", "United States": "#8c564b"}

# Panel A: Desired/ideal over time
ax = axes[0]
for country in desired:
    sub = df[df["country"] == country].sort_values("year")
    ax.plot(sub["year"], sub["desired"], "o-", color=colors[country], label=country, markersize=5)
ax.axhline(2.0, color="gray", ls="--", lw=0.8, alpha=0.5)
ax.set_xlabel("Year")
ax.set_ylabel("Ideal number of children")
ax.set_title("A. Desired family size (survey data)")
ax.set_ylim(1.8, 2.8)
ax.legend(fontsize=8, loc="upper right")

# Panel B: Gap (desired - actual TFR)
ax = axes[1]
for country in desired:
    sub = df[df["country"] == country].dropna(subset=["gap"]).sort_values("year")
    ax.plot(sub["year"], sub["gap"], "o-", color=colors[country], label=country, markersize=5)
ax.axhline(0, color="gray", ls="--", lw=0.8, alpha=0.5)
ax.set_xlabel("Year")
ax.set_ylabel("Gap (desired − actual TFR)")
ax.set_title("B. Growing gap: desires vs. reality")
ax.legend(fontsize=8, loc="upper left")

fig.suptitle("Desired vs. Actual Fertility", fontsize=13, y=0.98)
fig.text(0.5, 0.01,
         "Sources: Eurobarometer (EU countries), Pew Research (US), NIPSSR (Japan). "
         "Actual TFR from World Bank.\n"
         "Note: 'Desired' = ideal family size from surveys; 'Actual' = period TFR "
         "(imperfect comparison — TFR is distorted by tempo effects,\n"
         "but completed cohort fertility also falls short of desires).",
         ha="center", fontsize=7.5, style="italic")

plt.tight_layout(rect=[0, 0.06, 1, 0.96])

out = Path(__file__).parent.parent / "report" / "figures" / "R01c_desired_vs_actual.png"
out.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(out, dpi=150, bbox_inches="tight")
plt.close()
print(f"Saved: {out}")
print(df.to_string(index=False))
