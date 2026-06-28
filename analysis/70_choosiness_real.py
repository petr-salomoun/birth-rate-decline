"""
70_choosiness_real.py
=====================
Gender differences in mate selectivity — using REAL published data only.

Sources:
1. Buss et al. (2001) "A half century of mate preferences", Evolution & Human Behavior, 22(4), 241-250. Table 1.
2. Hitsch, Hortaçsu & Ariely (2010) "Matching and Sorting in Online Dating", AER, 100(1), 130-163. Tables 5-6.
3. Bruch & Newman (2018) "Aspirational pursuit of mates in online dating markets", Science Advances, 4(8). Table 1.
4. Fisman et al. (2006) "Gender Differences in Mate Selection", QJE, 121(2), 673-697. Tables 3-4.
5. Rosenfeld (2017) "Who Wants the Breakup?", ASR, 82(6), 1247-1276. Stanford HCMST survey, N=2,262.
6. Pew Research Center (2020) "Online Dating" survey, N=4,860.
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "report" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# ============================================================
# DATA — all from specific tables in cited publications
# ============================================================

# --- Panel A: Buss et al. (2001), Table 1, US sample 1939-1996 averages ---
# Importance ratings on 0-3 scale ("indispensable")
criteria = ["Good financial\nprospect", "Ambition/\nindustriousness", "Good looks", "Education/\nintelligence"]
women_ratings = [1.76, 1.98, 1.46, 2.33]  # Buss et al. 2001, Table 1
men_ratings = [1.33, 1.63, 1.96, 1.97]    # Buss et al. 2001, Table 1

# --- Panel B: Selectivity asymmetry ---
# Hitsch et al. (2010) Tables 5-6: reply rates
# Women reply to 3.4% of messages; men reply to 7.8%
reply_women = 3.4
reply_men = 7.8
# Fisman et al. (2006) Tables 3-4: acceptance in speed-dating
# Women accept ~16%; men accept ~30%
accept_women = 16.0  # 100 - 84% rejection
accept_men = 30.0    # 100 - 70% rejection

# --- Panel C: Bruch & Newman (2018), Table 1 ---
# Aspirational gap in percentile points (messaging above own rank)
aspiration_women = 25.0  # women message 25 percentile points above
aspiration_men = 17.0    # men message 17 percentile points above

# --- Panel D: Rosenfeld (2017), HCMST survey, N=2,262 ---
divorce_women_initiated = 69.0
divorce_men_initiated = 31.0

# ============================================================
# FIGURE
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(10, 9))
fig.suptitle("Gender Differences in Mate Selectivity — Published Data", fontsize=13, fontweight="bold")

# --- Panel A ---
ax = axes[0, 0]
x = np.arange(len(criteria))
w = 0.35
ax.bar(x - w/2, women_ratings, w, label="Women", color="#e63946")
ax.bar(x + w/2, men_ratings, w, label="Men", color="#457b9d")
ax.set_xticks(x)
ax.set_xticklabels(criteria, fontsize=8)
ax.set_ylabel("Importance (0–3 scale)")
ax.set_ylim(0, 3.0)
ax.legend(fontsize=8)
ax.set_title("A. Mate criteria importance\n(Buss et al. 2001, Table 1, US sample)", fontsize=9)

# --- Panel B ---
ax = axes[0, 1]
categories = ["Reply rate\n(Hitsch et al.\n2010, T5-6)", "Accept rate\n(Fisman et al.\n2006, T3-4)"]
women_sel = [reply_women, accept_women]
men_sel = [reply_men, accept_men]
x = np.arange(len(categories))
ax.bar(x - w/2, women_sel, w, label="Women", color="#e63946")
ax.bar(x + w/2, men_sel, w, label="Men", color="#457b9d")
ax.set_xticks(x)
ax.set_xticklabels(categories, fontsize=8)
ax.set_ylabel("Percentage (%)")
ax.legend(fontsize=8)
ax.set_title("B. Selectivity asymmetry\n(lower = more selective)", fontsize=9)
# Annotate ratios
ax.text(0, max(reply_women, reply_men) + 1, f"Ratio: {reply_men/reply_women:.1f}×", ha="center", fontsize=8)
ax.text(1, max(accept_women, accept_men) + 2, f"Ratio: {accept_men/accept_women:.1f}×", ha="center", fontsize=8)

# --- Panel C ---
ax = axes[1, 0]
bars = ax.bar(["Women", "Men"], [aspiration_women, aspiration_men],
              color=["#e63946", "#457b9d"], width=0.5)
ax.set_ylabel("Percentile points above own rank")
ax.set_title("C. Aspirational gap in messaging\n(Bruch & Newman 2018, Table 1, N=186K)", fontsize=9)
ax.set_ylim(0, 35)
for bar, val in zip(bars, [aspiration_women, aspiration_men]):
    ax.text(bar.get_x() + bar.get_width()/2, val + 1, f"{val:.0f}", ha="center", fontsize=10)

# --- Panel D ---
ax = axes[1, 1]
ax.pie([divorce_women_initiated, divorce_men_initiated],
       labels=[f"Women-initiated\n({divorce_women_initiated:.0f}%)",
               f"Men-initiated\n({divorce_men_initiated:.0f}%)"],
       colors=["#e63946", "#457b9d"], startangle=90,
       textprops={"fontsize": 9})
ax.set_title("D. Who initiates divorce\n(Rosenfeld 2017, ASR, N=2,262)", fontsize=9)

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig(OUT / "R21_choosiness.png", dpi=150, bbox_inches="tight")
plt.close()
print(f"Saved: {OUT / 'R21_choosiness.png'}")
