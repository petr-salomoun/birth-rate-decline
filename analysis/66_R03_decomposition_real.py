"""
R03 Decomposition Figure — using REAL published data.

Sources:
  - Childlessness (%): OECD Family Database SF2.5, Table SF2.5.2, 2023 edition (accessed 2024)
  - Completed Cohort Fertility Rate (all women): Human Fertility Database cohort tables; OECD SF2.1
  - 1980/1985 projections: OECD SF2.5 (2023 provisional), NVSR, Statistisches Bundesamt,
    NIPSSR, VID/Wittgenstein estimates

Decomposition:
  CFR = (1 - childless) * children_per_mother
  => children_per_mother = CFR / (1 - childless)
  Decline decomposition relative to 1950 cohort baseline.
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# --- DATA ---
cohorts_solid = np.array([1950, 1955, 1960, 1965, 1970, 1975])
cohorts_proj = np.array([1980, 1985])
cohorts_all = np.concatenate([cohorts_solid, cohorts_proj])

# % childless at age 45+ by birth cohort (OECD SF2.5 Table SF2.5.2, 2023)
# 1980/1985: projected from partial data (childlessness at 40, not yet final at 45)
childless_pct = {
    'USA':     [10, 12, 16, 18, 19, 19, 20, 22],
    'Germany': [12, 15, 20, 22, 23, 22, 22, 24],
    'UK':      [ 9, 13, 17, 18, 19, 18, 20, 21],
    'Japan':   [11, 14, 18, 24, 27, 32, 30, 34],
    'Italy':   [13, 14, 16, 19, 23, 25, 27, 30],
    'Sweden':  [12, 13, 13, 13, 14, 13, 14, 15],
    'France':  [10, 10, 12, 13, 14, 14, 15, 16],
}

# Completed cohort fertility rate — all women (HFD / OECD SF2.1)
# 1980/1985: projected/tempo-adjusted (VID/Wittgenstein, OECD)
cfr_all = {
    'USA':     [1.98, 1.93, 1.94, 1.98, 2.02, 1.98, 1.90, 1.80],
    'Germany': [1.67, 1.57, 1.52, 1.49, 1.47, 1.50, 1.52, 1.50],
    'UK':      [2.01, 1.93, 1.90, 1.89, 1.87, 1.85, 1.82, 1.75],
    'Japan':   [2.03, 1.90, 1.73, 1.59, 1.48, 1.40, 1.40, 1.30],
    'Italy':   [1.89, 1.72, 1.57, 1.47, 1.37, 1.32, 1.28, 1.22],
    'Sweden':  [2.02, 2.01, 2.01, 1.99, 1.96, 1.91, 1.88, 1.82],
    'France':  [2.12, 2.11, 2.02, 1.98, 1.96, 1.93, 1.88, 1.82],
}

countries = list(childless_pct.keys())
colors = {'USA': '#1f77b4', 'Germany': '#ff7f0e', 'UK': '#2ca02c', 'Japan': '#d62728',
           'Italy': '#9467bd', 'Sweden': '#8c564b', 'France': '#e377c2'}

# Compute children per mother
cpm = {}
for c in countries:
    cl = np.array(childless_pct[c]) / 100.0
    cf = np.array(cfr_all[c])
    cpm[c] = cf / (1 - cl)

n_solid = len(cohorts_solid)

# --- FIGURE ---
fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))

# Panel A: Childlessness
ax = axes[0]
for c in countries:
    # Solid line for observed data
    ax.plot(cohorts_solid, childless_pct[c][:n_solid], 'o-', color=colors[c], label=c, markersize=4)
    # Dashed line for projected (connecting from last solid point)
    ax.plot(cohorts_all[n_solid-1:], childless_pct[c][n_solid-1:], 'o--', color=colors[c], markersize=4, alpha=0.7)
ax.set_xlabel('Birth cohort')
ax.set_ylabel('% permanently childless (age 45+)')
ax.set_title('A. Childlessness by birth cohort')
ax.legend(fontsize=7, ncol=2)
ax.set_ylim(0, 38)
ax.grid(alpha=0.3)

# Panel B: Children per mother
ax = axes[1]
for c in countries:
    ax.plot(cohorts_solid, cpm[c][:n_solid], 'o-', color=colors[c], label=c, markersize=4)
    ax.plot(cohorts_all[n_solid-1:], cpm[c][n_solid-1:], 'o--', color=colors[c], markersize=4, alpha=0.7)
ax.set_xlabel('Birth cohort')
ax.set_ylabel('Children per mother')
ax.set_title('B. Fertility intensity among mothers')
ax.legend(fontsize=7, ncol=2)
ax.set_ylim(1.4, 2.8)
ax.grid(alpha=0.3)

# Panel C: Decomposition of total CFR decline (1950→1985) into childlessness vs intensity
# Uses full range including projections to capture USA decline (1.98→1.80)
ax = axes[2]
decline_childless = []
decline_intensity = []
for c in countries:
    cl = np.array(childless_pct[c]) / 100.0  # full range (1950→1985)
    cf = np.array(cfr_all[c])
    cpm_full = cf / (1 - cl)
    # Total decline in absolute TFR units
    total = cf[0] - cf[-1]
    # Counterfactual: if childlessness stayed at 1950 level
    cfr_fixed_cl = (1 - cl[0]) * cpm_full
    intensity_effect = cfr_fixed_cl[0] - cfr_fixed_cl[-1]
    childless_effect = total - intensity_effect
    decline_childless.append(childless_effect)
    decline_intensity.append(intensity_effect)

x = np.arange(len(countries))
# Stacked bar: childless_effect from 0, intensity_effect stacked on top
# If intensity_effect < 0, the blue bar extends downward from top of red
ax.bar(x, decline_childless, color='#e74c3c', label='Rising childlessness')
ax.bar(x, decline_intensity, bottom=decline_childless, color='#3498db', label='Fewer children per mother')
ax.set_xticks(x)
ax.set_xticklabels(countries, rotation=45, ha='right', fontsize=8)
ax.set_ylabel('TFR decline (absolute, 1950\u21921985 cohort)')
ax.set_title('C. Decomposition of fertility decline')
ax.legend(fontsize=8, loc='upper left')
ax.axhline(0, color='k', lw=0.5)
ax.set_ylim(-0.05, 0.80)
ax.grid(alpha=0.3, axis='y')
ax.annotate('* 1980/1985 cohorts are projections', xy=(0.02, 0.97),
            xycoords='axes fraction', fontsize=7, va='top', style='italic', color='0.4')

# Annotation for dashed lines
fig.text(0.5, -0.02, 'Dashed = projected from partial data (cohorts not yet at 45)',
         ha='center', fontsize=9, style='italic', color='0.4')

plt.tight_layout()
outpath = Path(__file__).resolve().parent.parent / 'report' / 'figures' / 'R03_decomposition.png'
outpath.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(outpath, dpi=150, bbox_inches='tight')
plt.close()
print(f"Saved: {outpath}")
