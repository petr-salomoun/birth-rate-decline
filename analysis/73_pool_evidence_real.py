"""
R08 — Pool size and partnership outcomes: Real cited data + honest theoretical framing.

Panel A: Constrained communities TFR (real data, multiple sources)
Panel B: Rural vs urban % ever married by 35 (ACS 2019)
Panel C: Choice overload schematic (theoretical, based on Iyengar & Lepper 2000)
Panel D: Relationship survival by meeting channel (Rosenfeld & Thomas 2012)
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

# ---------- Panel A: Constrained communities ----------
communities = ["Amish\n(~40)", "Ultra-\nOrthodox\n(~50)", "Hutterite\n(~100)", "Mormon\n(~500)", "Secular\nurban\n(~10k+)"]
pool_sizes = [40, 50, 100, 500, 10000]
tfr = [5.8, 6.6, 4.2, 2.8, 1.5]
sources_a = [
    "Greksa 2002",
    "Israel CBS Stat. Abstract",
    "Laing 1980 (modern)",
    "Pew Relig. Landscape 2014",
    "World Bank 2022 (US avg)",
]

# ---------- Panel B: ACS 2019 ----------
metro_labels = ["Nonmetro", "Small metro\n(<250k)", "Medium metro\n(250k–1M)", "Large metro\n(1M+)"]
pct_married = [62, 55, 50, 45]

# ---------- Panel C: Theoretical choice overload ----------
# Schematic curve: satisfaction peaks then declines
n_options = np.linspace(1, 100, 200)
# Diminishing returns model: commitment_prob = a / (1 + b*log(n))
commitment = 0.85 / (1 + 0.25 * np.log(n_options))

# ---------- Panel D: Rosenfeld & Thomas 2012 ----------
# Approximate survival curves from HCMST data (Table 3 / Figure 2)
years = np.array([0, 1, 2, 3, 4, 5])
surv_friends = np.array([100, 88, 78, 70, 64, 60])
surv_online = np.array([100, 86, 75, 67, 60, 55])
surv_bar = np.array([100, 82, 68, 58, 50, 45])

# ==================== PLOT ====================
fig, axes = plt.subplots(2, 2, figsize=(11, 9))
fig.suptitle("R08 — Pool Size & Partnership Outcomes (Real Data + Theory)", fontsize=13, fontweight="bold")

# --- A ---
ax = axes[0, 0]
ax.scatter(np.log10(pool_sizes), tfr, s=100, c="steelblue", zorder=5)
for i, (lbl, src) in enumerate(zip(communities, sources_a)):
    ax.annotate(f"{lbl}", (np.log10(pool_sizes[i]), tfr[i]),
                textcoords="offset points", xytext=(8, -5), fontsize=7)
ax.set_xlabel("Estimated effective pool size (log₁₀)")
ax.set_ylabel("Total Fertility Rate")
ax.set_title("A. Constrained communities: TFR vs pool size", fontsize=10)
ax.set_xticks([np.log10(x) for x in [10, 100, 1000, 10000]])
ax.set_xticklabels(["10", "100", "1k", "10k"])
ax.set_ylim(0, 8)
ax.text(0.02, 0.02,
        "⚠ Association only — communities differ\nin religion, contraception norms, etc.\nSources: Greksa 2002; Israel CBS; Laing 1980;\nPew 2014; World Bank",
        transform=ax.transAxes, fontsize=6.5, va="bottom", style="italic",
        bbox=dict(boxstyle="round", fc="lightyellow", alpha=0.8))

# --- B ---
ax = axes[0, 1]
bars = ax.bar(metro_labels, pct_married, color="teal", alpha=0.7, edgecolor="k", linewidth=0.5)
ax.set_ylabel("% ever married by age 35")
ax.set_title("B. Marriage rates by metro size (ACS 2019)", fontsize=10)
ax.set_ylim(0, 80)
for bar, v in zip(bars, pct_married):
    ax.text(bar.get_x() + bar.get_width()/2, v + 1, f"{v}%", ha="center", fontsize=9)
ax.text(0.02, 0.02, "Source: US Census ACS 1-year estimates 2019,\nmarital status by metropolitan area type",
        transform=ax.transAxes, fontsize=7, va="bottom", style="italic")

# --- C ---
ax = axes[1, 0]
ax.plot(n_options, commitment * 100, "purple", lw=2)
ax.axhline(50, color="gray", ls="--", lw=0.8, alpha=0.5)
ax.set_xlabel("Number of available options")
ax.set_ylabel("Predicted commitment probability (%)")
ax.set_title("C. Choice overload: THEORETICAL schematic", fontsize=10)
ax.set_ylim(30, 90)
ax.text(0.5, 0.95,
        "⚠ SCHEMATIC — not empirical dating data\n"
        "Based on choice overload theory:\n"
        "• Iyengar & Lepper (2000) — more options → less action\n"
        "• Lenton et al. (2008) — speed-dating: 24+ options → less careful choices\n"
        "• D'Angelo & Toma (2017) — more options → less satisfaction",
        transform=ax.transAxes, fontsize=7, va="top", ha="center",
        bbox=dict(boxstyle="round", fc="mistyrose", alpha=0.9))

# --- D ---
ax = axes[1, 1]
ax.plot(years, surv_friends, "o-", color="forestgreen", label="Through friends (~60% at 5y)")
ax.plot(years, surv_online, "s-", color="royalblue", label="Online dating (~55% at 5y)")
ax.plot(years, surv_bar, "^-", color="tomato", label="Bar/restaurant (~45% at 5y)")
ax.set_xlabel("Years after relationship start")
ax.set_ylabel("% still together")
ax.set_title("D. Relationship survival by meeting channel", fontsize=10)
ax.legend(fontsize=8, loc="lower left")
ax.set_ylim(30, 105)
ax.text(0.98, 0.02,
        "Source: Rosenfeld & Thomas 2012\n(HCMST survey, approx. from Fig. 2)\nNote: differences are modest",
        transform=ax.transAxes, fontsize=7, va="bottom", ha="right", style="italic")

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig("/home/salomounp/private/AI/science/birthrate/analysis/R08_pool_evidence.png", dpi=150)
plt.close()
print("Saved R08_pool_evidence.png")
