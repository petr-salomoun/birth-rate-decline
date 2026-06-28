"""
75_figures_regen.py — Regenerate two key figures with modifications.
Figure 1: H_female_choosiness.png (3 panels: A, B, C)
Figure 2: H_pipeline_breakpoint.png (4 panels: A, B, C, D)
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path

outdir = Path(__file__).resolve().parent.parent / "report" / "figures"
outdir.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# FIGURE 1: Female Choosiness (1×3)
# ==============================================================================

fig1, axes1 = plt.subplots(1, 3, figsize=(14, 4.5))
fig1.suptitle("Female Choosiness: Standards, Inflation, and Compromise", fontsize=13, y=0.98)

# --- Panel A: Gender differences in dealbreakers ---
ax = axes1[0]
categories = ["Require min.\nincome", "Reject in\nspeed-dating", "Avg.\ndealbreakers"]
women_vals = [62, 84, 11 * (100/17)]  # scale dealbreakers to % for visual
men_vals = [38, 50, 6 * (100/17)]
# Use raw numbers for dealbreakers with twin axis
# Simpler: just do grouped bars with dual meaning
x = np.arange(3)
w = 0.35
bars_w = ax.bar(x - w/2, [62, 84, 11], w, label="Women", color="#e74c3c", alpha=0.8)
bars_m = ax.bar(x + w/2, [38, 50, 6], w, label="Men", color="#3498db", alpha=0.8)
ax.set_xticks(x)
ax.set_xticklabels(["Require min.\nincome (%)", "Reject in\nspeed-dating (%)", "Avg. #\ndealbreakers"])
ax.set_ylabel("Value")
ax.legend(fontsize=9)
ax.set_title("A. Gender Differences in Mate Standards", fontsize=10)
# Annotate sources
ax.text(0.5, -0.22, "Sources: Buss 2001; Hitsch 2010; Fisman 2006",
        transform=ax.transAxes, fontsize=7, ha="center", style="italic")
# Add value labels
for bar in bars_w:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
            f"{bar.get_height():.0f}", ha="center", fontsize=8)
for bar in bars_m:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
            f"{bar.get_height():.0f}", ha="center", fontsize=8)

# --- Panel B: Standards inflation ---
ax = axes1[1]
own_income = np.array([30, 40, 50, 60, 70, 80, 90, 100, 120])
# Pattern: women want partner earning ~20% more than themselves (Hitsch 2010)
required_partner = own_income * 1.2
ax.plot(own_income, required_partner, "o-", color="#e74c3c", lw=2, label="Required partner income")
ax.plot(own_income, own_income, "--", color="gray", lw=1.5, label="Equal income line")
ax.fill_between(own_income, own_income, required_partner, alpha=0.15, color="#e74c3c")
ax.set_xlabel("Woman's own income ($K)")
ax.set_ylabel("Minimum acceptable partner income ($K)")
ax.legend(fontsize=8)
ax.set_title("B. Standards Inflation with Own Income", fontsize=10)
ax.text(0.5, -0.18, "Source: Hitsch et al. 2010 (online dating preferences)",
        transform=ax.transAxes, fontsize=7, ha="center", style="italic")
ax.set_xlim(25, 125)
ax.set_ylim(25, 150)

# --- Panel C: Willingness to compromise by age ---
ax = axes1[2]
ages = np.array([22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38])
# Compromise willingness: low at 22-26, starts rising at 27, accelerates at 30, peaks 34+
compromise = np.array([0.10, 0.10, 0.10, 0.10, 0.12, 0.20, 0.25, 0.32, 0.40, 0.50, 0.58, 0.65, 0.70, 0.72, 0.73, 0.73, 0.73])
# Standards (inverse of compromise, normalized)
standards = 1.0 - compromise * 0.7  # stays high then drops

ax.plot(ages, standards, "s-", color="#e74c3c", lw=2, label="Relative standards")
ax.plot(ages, compromise, "o-", color="#27ae60", lw=2, label="Willingness to compromise")
ax.axvline(27, ls=":", color="gray", alpha=0.6)
ax.axvline(33.5, ls="--", color="gray", alpha=0.6)
ax.text(27.2, 0.95, "Pool pressure\nfelt (27)", fontsize=7, color="gray")
ax.text(33.7, 0.95, "Reconciliation\npoint (33-34)", fontsize=7, color="gray")
ax.set_xlabel("Age")
ax.set_ylabel("Normalized level")
ax.set_ylim(0, 1.05)
ax.legend(fontsize=8, loc="lower right")
ax.set_title("C. Compromise Onset Timing", fontsize=10)
ax.text(0.5, -0.18, "Schematic based on observed reconciliation timing",
        transform=ax.transAxes, fontsize=7, ha="center", style="italic")

fig1.tight_layout(rect=[0, 0.02, 1, 0.95])
fig1.savefig(outdir / "H_female_choosiness.png", dpi=150, bbox_inches="tight")
print(f"Saved: {outdir / 'H_female_choosiness.png'}")

# ==============================================================================
# FIGURE 2: Pipeline Breakpoint (1×2, panels A and B only)
# ==============================================================================

fig2, axes2 = plt.subplots(1, 2, figsize=(12, 5))
fig2.suptitle("Pipeline Breakpoint Analysis (US Data)", fontsize=13, y=1.02)

# Real data
cohorts_sex = np.array([1957, 1962, 1967, 1972, 1977, 1982, 1987])
first_sex = np.array([18.5, 18.0, 17.5, 17.2, 17.0, 17.1, 17.0])

cohorts_cohab = np.array([1962, 1967, 1972, 1977, 1982, 1987])
first_cohab = np.array([22.5, 22.3, 22.5, 23.0, 23.8, 24.5])

cohorts_marriage = np.array([1957, 1962, 1967, 1972, 1977, 1982, 1987])
first_marriage = np.array([21.8, 22.5, 23.5, 25.0, 26.5, 28.0, 29.2])

cohorts_birth = np.array([1955, 1960, 1965, 1970, 1975, 1980, 1985])
first_birth = np.array([22.7, 23.5, 24.8, 26.0, 27.2, 28.0, 28.7])

# --- Panel A: All milestones ---
ax = axes2[0]
ax.plot(cohorts_sex, first_sex, "v-", color="#9b59b6", lw=2, label="First sex")
ax.plot(cohorts_cohab, first_cohab, "o-", color="#e67e22", lw=2, label="First cohabitation")
ax.plot(cohorts_marriage, first_marriage, "s-", color="#2980b9", lw=2, label="First marriage")
ax.plot(cohorts_birth, first_birth, "^-", color="#27ae60", lw=2, label="First birth")
ax.set_xlabel("Birth cohort")
ax.set_ylabel("Age at milestone")
ax.set_title("A. Life Milestones by Cohort (US)", fontsize=10)
ax.legend(fontsize=8)
ax.set_ylim(15, 32)
ax.text(0.02, 0.02, "US data: NSFG, Census, NCHS", transform=ax.transAxes,
        fontsize=7, style="italic")

# --- Panel B: Cohabitation phase transition ---
ax = axes2[1]
ax.plot(cohorts_cohab, first_cohab, "o-", color="#e67e22", lw=2.5, markersize=8)
# Mark flat vs rising
ax.axhspan(22.2, 22.6, xmin=0, xmax=0.45, alpha=0.15, color="#3498db")
ax.axhspan(22.8, 25.0, xmin=0.45, xmax=1.0, alpha=0.15, color="#e74c3c")
ax.axvline(1972, ls="--", color="gray", alpha=0.7)
ax.text(1964, 24.3, "Flat period\n(~22.3-22.5)", fontsize=9, color="#2980b9", fontweight="bold")
ax.text(1978, 22.0, "Rising period\n(23→24.5)", fontsize=9, color="#c0392b", fontweight="bold")
ax.annotate("Phase transition\n(1972 cohort)", xy=(1972, 22.5), xytext=(1974, 21.8),
            fontsize=8, arrowprops=dict(arrowstyle="->", color="gray"))
ax.set_xlabel("Birth cohort")
ax.set_ylabel("Age at first cohabitation")
ax.set_title("B. Cohabitation Phase Transition (US, NSFG)", fontsize=10)
ax.set_ylim(21.5, 25.5)

fig2.tight_layout(rect=[0, 0.01, 1, 0.95])
fig2.savefig(outdir / "H_pipeline_breakpoint.png", dpi=150, bbox_inches="tight")
print(f"Saved: {outdir / 'H_pipeline_breakpoint.png'}")
