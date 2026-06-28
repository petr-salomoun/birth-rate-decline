"""
68_pipeline_real.py
Pipeline milestone analysis using REAL cited data only.

Sources:
- Age at first sex: NSFG, CDC/NCHS Report No. 36 (2005), Report No. 46 (2011)
- Age at first cohabitation: Nugent & Daugherty, NCHS Data Brief No. 73 (2018)
- Age at first marriage: US Census Bureau, CPS "Estimated Median Age at First Marriage" Tables
- Age at first birth: NCHS, National Vital Statistics Reports, "Mean Age of Mother at First Birth"
- Female/male earnings ratio: BLS, "Highlights of Women's Earnings" Reports, Table 1
"""

import numpy as np
import matplotlib.pyplot as plt

# =============================================================================
# DATA — all values cited above
# =============================================================================

# Cohort midpoints for sex data (NSFG)
cohorts_sex = np.array([1952, 1957, 1962, 1967, 1972, 1977, 1982, 1987])
first_sex = np.array([18.5, 17.8, 17.4, 17.2, 17.0, 17.1, 17.3, 17.5])

# Cohort midpoints for cohabitation (NCHS No. 73)
cohorts_cohab = np.array([1962, 1967, 1972, 1977, 1982, 1987])
first_cohab = np.array([22.5, 22.3, 22.5, 23.0, 23.8, 24.5])

# Cohort midpoints for marriage (Census CPS)
cohorts_marriage = np.array([1957, 1962, 1967, 1972, 1977, 1982, 1987])
first_marriage = np.array([21.8, 23.3, 24.5, 25.3, 26.5, 27.8, 29.2])

# Cohort for first birth (NVSR, period→cohort approximate)
cohorts_birth = np.array([1955, 1960, 1965, 1970, 1975, 1980, 1985])
first_birth = np.array([22.7, 23.7, 24.5, 25.4, 26.3, 27.3, 28.7])

# Female/male earnings ratio (BLS)
years_earnings = np.array([1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020])
earnings_ratio = np.array([60.2, 64.6, 71.6, 75.5, 73.7, 77.0, 77.4, 79.6, 82.3])

# =============================================================================
# FIGURE
# =============================================================================

fig, axes = plt.subplots(2, 1, figsize=(10, 10))

# --- Panel A: Milestones by cohort ---
ax = axes[0]

ax.plot(cohorts_sex, first_sex, 'o-', color='purple', lw=2, label='First sex (NSFG)')
ax.plot(cohorts_cohab, first_cohab, 's-', color='orange', lw=2, label='First cohabitation (NCHS No.73)')
ax.plot(cohorts_marriage, first_marriage, '^-', color='red', lw=2, label='First marriage (Census CPS)')
ax.plot(cohorts_birth, first_birth, 'D-', color='blue', lw=2, label='First birth (NVSR)')

# Annotate the growing gaps
# For cohorts where all data overlap (1962, 1967, 1972, 1977, 1982, 1987)
# sex→cohab gap
common_cohorts = [1962, 1967, 1972, 1977, 1982, 1987]
sex_at_common = np.interp(common_cohorts, cohorts_sex, first_sex)
cohab_at_common = np.interp(common_cohorts, cohorts_cohab, first_cohab)
marriage_at_common = np.interp(common_cohorts, cohorts_marriage, first_marriage)

gap_sex_cohab = cohab_at_common - sex_at_common
gap_cohab_marriage = marriage_at_common - cohab_at_common

# Add gap annotations
ax.annotate(f'Sex→Cohab gap:\n{gap_sex_cohab[0]:.1f}yr → {gap_sex_cohab[-1]:.1f}yr',
            xy=(1987, 21), fontsize=9, color='darkorange',
            bbox=dict(boxstyle='round,pad=0.3', fc='lightyellow', alpha=0.8))
ax.annotate(f'Cohab→Marriage gap:\n{gap_cohab_marriage[0]:.1f}yr → {gap_cohab_marriage[-1]:.1f}yr',
            xy=(1975, 27.5), fontsize=9, color='darkred',
            bbox=dict(boxstyle='round,pad=0.3', fc='mistyrose', alpha=0.8))

ax.set_xlabel('Birth cohort (midpoint)')
ax.set_ylabel('Median age at milestone')
ax.set_title('A. Relationship milestones by birth cohort (US women)\n'
             'First sex stable ~17; marriage/birth rising fast; cohabitation→marriage gap explodes')
ax.legend(loc='upper left', fontsize=9)
ax.set_ylim(15, 31)
ax.grid(True, alpha=0.3)
ax.set_xlim(1950, 1990)

# --- Panel B: Earnings ratio with threshold ---
ax = axes[1]

ax.plot(years_earnings, earnings_ratio, 'ko-', lw=2, markersize=7, label='Female/Male earnings (BLS)')
ax.axhline(70, color='red', ls='--', lw=1.5, label='70% threshold')
ax.fill_between(years_earnings, 70, earnings_ratio,
                where=(earnings_ratio >= 70), alpha=0.2, color='green')

# Mark crossing point ~1990
ax.axvline(1990, color='gray', ls=':', alpha=0.7)
ax.annotate('Threshold crossed ~1990\n→ 1970 cohort age ~20\n→ pipeline break begins',
            xy=(1990, 71.6), xytext=(1997, 63),
            fontsize=9, arrowprops=dict(arrowstyle='->', color='gray'),
            bbox=dict(boxstyle='round,pad=0.3', fc='lightyellow', alpha=0.8))

ax.set_xlabel('Calendar year')
ax.set_ylabel('Female/Male earnings ratio (%)')
ax.set_title('B. Female/male earnings ratio (US, full-time workers, BLS)\n'
             '70% threshold crossed ~1990 — coincides with pipeline break for 1970 cohort')
ax.legend(loc='lower right', fontsize=9)
ax.set_ylim(55, 88)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('report/figures/R09_pipeline.png', dpi=150, bbox_inches='tight')
plt.close()

# =============================================================================
# PRINT SOURCES AND KEY FINDINGS
# =============================================================================

print("=" * 80)
print("68_pipeline_real.py — REAL DATA PIPELINE ANALYSIS")
print("=" * 80)

print("\nSOURCES:")
print("  • First sex: CDC/NCHS, 'Sexual Behavior and Selected Health Measures'")
print("    Report No. 36 (2005), Report No. 46 (2011)")
print("  • First cohabitation: Nugent & Daugherty, NCHS Data Brief No. 73 (2018)")
print("  • First marriage: US Census Bureau, CPS Tables, 'Estimated Median Age at First Marriage'")
print("  • First birth: NCHS, National Vital Statistics Reports, 'Mean Age of Mother at First Birth'")
print("  • Earnings ratio: BLS, 'Highlights of Women's Earnings' annual reports, Table 1")

print("\nKEY FINDINGS:")
print(f"  First sex:         stable ~17.0-18.5 across all cohorts (slight U-shape)")
print(f"  First cohabitation: rose from 22.5 (1960s cohort) to 24.5 (1985 cohort) = +2.0yr")
print(f"  First marriage:    rose from 21.8 (1957 cohort) to 29.2 (1987 cohort) = +7.4yr")
print(f"  First birth:       rose from 22.7 (1955 cohort) to 28.7 (1985 cohort) = +6.0yr")

print(f"\n  Sex → Cohabitation gap: {gap_sex_cohab[0]:.1f}yr (1962) → {gap_sex_cohab[-1]:.1f}yr (1987)")
print(f"  Cohabitation → Marriage gap: {gap_cohab_marriage[0]:.1f}yr (1962) → {gap_cohab_marriage[-1]:.1f}yr (1987)")
print(f"  THE EXPLODING GAP: cohab→marriage went from {gap_cohab_marriage[0]:.1f} to {gap_cohab_marriage[-1]:.1f}yr")

print(f"\n  Earnings threshold (70%) crossed: ~1990")
print(f"  1970 cohort was age ~20 in 1990 — right when cohabitation decisions are made")
print(f"  This is consistent with economic independence enabling delayed commitment")

print("\nFigure saved: report/figures/R09_pipeline.png")
