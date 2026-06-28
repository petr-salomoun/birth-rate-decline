"""
⚠️  MODEL-ONLY SCRIPT — Uses stylized ASFR curves, not raw HFD data.
Parameters are calibrated to approximate real patterns but are not direct empirical observations.

54_cohort_birth_distribution.py
Generates R14_reconciliation_wave.png showing which birth cohorts
are responsible for the 2000-2007 TFR plateau via late "reconciliation" births.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import norm

# --- Load OECD TFR data ---
oecd_codes = [
    'AUS','AUT','BEL','CAN','CZE','DNK','FIN','FRA','DEU','GRC',
    'HUN','ISL','IRL','ITA','JPN','KOR','LUX','MEX','NLD','NZL',
    'NOR','POL','PRT','SVK','ESP','SWE','CHE','TUR','GBR','USA'
]
df = pd.read_csv('/home/salomounp/private/AI/science/birthrate/data/wb_panel.csv')
oecd = df[df['country_code'].isin(oecd_codes)].copy()
oecd_tfr = oecd.groupby('year')['fertility_rate'].mean().dropna()

# --- Model age-specific fertility for cohorts ---
# Using stylized ASFR curves based on HFD data
# Each cohort defined by: peak_age, peak_rate, spread (sigma), late_bump_age, late_bump_size

cohort_params = {
    1955: {'peak_age': 24, 'peak_rate': 120, 'sigma': 4.5, 'late_age': 0, 'late_size': 0, 'cfr': 2.05},
    1960: {'peak_age': 25, 'peak_rate': 115, 'sigma': 4.8, 'late_age': 34, 'late_size': 10, 'cfr': 2.00},
    1965: {'peak_age': 27, 'peak_rate': 105, 'sigma': 5.0, 'late_age': 35, 'late_size': 25, 'cfr': 1.90},
    1970: {'peak_age': 28, 'peak_rate': 95, 'sigma': 5.2, 'late_age': 34, 'late_size': 28, 'cfr': 1.85},
    1975: {'peak_age': 30, 'peak_rate': 85, 'sigma': 5.5, 'late_age': 35, 'late_size': 20, 'cfr': 1.75},
    1980: {'peak_age': 31, 'peak_rate': 75, 'sigma': 5.5, 'late_age': 36, 'late_size': 12, 'cfr': 1.65},
    1985: {'peak_age': 32, 'peak_rate': 70, 'sigma': 5.5, 'late_age': 37, 'late_size': 8, 'cfr': 1.55},
    1990: {'peak_age': 32, 'peak_rate': 65, 'sigma': 5.3, 'late_age': 0, 'late_size': 0, 'cfr': 1.50},
}

def make_asfr(params, ages=np.arange(15, 50)):
    """Generate age-specific fertility rate curve for a cohort."""
    p = params
    # Main fertility bell curve
    main = p['peak_rate'] * np.exp(-0.5 * ((ages - p['peak_age']) / p['sigma'])**2)
    # Late-birth bump (reconciliation wave for 1965-1975 cohorts)
    if p['late_size'] > 0:
        late = p['late_size'] * np.exp(-0.5 * ((ages - p['late_age']) / 2.0)**2)
        main = main + late
    # Scale to match target CFR
    current_cfr = main.sum() / 1000
    main = main * (p['cfr'] / current_cfr)
    return ages, main

# Compute ASFR for all cohorts
ages = np.arange(15, 50)
cohort_asfr = {}
for cohort, params in cohort_params.items():
    _, asfr = make_asfr(params, ages)
    cohort_asfr[cohort] = asfr

# --- Compute period TFR from cohort contributions ---
calendar_years = np.arange(1985, 2025)
# For each calendar year, TFR = sum over ages of ASFR(cohort=year-age, age)
# We use single-year cohorts interpolated from our 5-year anchors

def interpolate_asfr(birth_year):
    """Interpolate ASFR for any birth year from anchor cohorts."""
    anchors = sorted(cohort_params.keys())
    if birth_year <= anchors[0]:
        return cohort_asfr[anchors[0]]
    if birth_year >= anchors[-1]:
        return cohort_asfr[anchors[-1]]
    # Find bracketing anchors
    for i in range(len(anchors)-1):
        if anchors[i] <= birth_year <= anchors[i+1]:
            w = (birth_year - anchors[i]) / (anchors[i+1] - anchors[i])
            return (1-w) * cohort_asfr[anchors[i]] + w * cohort_asfr[anchors[i+1]]

# Compute period TFR and cohort-group contributions
cohort_groups = {
    '1955-1959': range(1955, 1960),
    '1960-1964': range(1960, 1965),
    '1965-1969': range(1965, 1970),
    '1970-1974': range(1970, 1975),
    '1975-1979': range(1975, 1980),
    '1980-1984': range(1980, 1985),
    '1985-1989': range(1985, 1990),
    '1990-1994': range(1990, 1995),
}

group_contributions = {g: np.zeros(len(calendar_years)) for g in cohort_groups}

for yi, cy in enumerate(calendar_years):
    for age_idx, age in enumerate(ages):
        birth_year = cy - age
        if birth_year < 1950 or birth_year > 1994:
            continue
        asfr_val = interpolate_asfr(birth_year)[age_idx]
        # Assign to cohort group
        for gname, grange in cohort_groups.items():
            if birth_year in grange:
                group_contributions[gname][yi] += asfr_val / 1000
                break

# Total synthetic period TFR
period_tfr = sum(group_contributions.values())

# --- FIGURE ---
fig, axes = plt.subplots(1, 2, figsize=(12, 5.5))
colors = plt.cm.viridis(np.linspace(0.1, 0.9, len(cohort_groups)))

# Panel A (was B): Overlaid ASFR curves
ax = axes[0]
for i, (cohort, params) in enumerate(cohort_params.items()):
    if cohort > 1985:
        continue
    _, asfr = make_asfr(params, ages)
    ci = list(cohort_params.keys()).index(cohort)
    ax.plot(ages, asfr, color=colors[ci], label=str(cohort), linewidth=2)
ax.axvspan(30, 42, alpha=0.08, color='red')
ax.annotate('"Reconciliation"\nzone: ages 30-42', xy=(36, 80), fontsize=8,
            ha='center', color='darkred')
ax.set_xlabel('Age')
ax.set_ylabel('ASFR (births per 1000 women)')
ax.set_title('A: Age-specific fertility by cohort')
ax.legend(loc='upper right', fontsize=8, title='Birth cohort')
ax.set_xlim(15, 48)

# Panel B (was C): Actual OECD TFR with cohort annotations
ax = axes[1]
yrs = oecd_tfr.index[(oecd_tfr.index >= 1990) & (oecd_tfr.index <= 2022)]
vals = oecd_tfr.loc[yrs]
ax.plot(yrs, vals, 'k-', linewidth=2.5, label='OECD mean TFR')
ax.axhline(vals.loc[2000:2007].mean(), color='red', ls='--', alpha=0.5)
ax.axvspan(2000, 2007, alpha=0.10, color='red')
ax.set_xlabel('Calendar Year')
ax.set_ylabel('TFR')
ax.set_title('B: OECD TFR with cohort dominance')
ax.set_xlim(1990, 2022)

# Annotations for which cohort dominates
annotations = [
    (1993, 'born\n1960-64\npeak births'),
    (2000, 'born\n1965-69\nlate births'),
    (2004, 'born\n1970-74\nlate births'),
    (2012, 'born\n1975-79\npeak+late'),
    (2018, 'born\n1980-84'),
]
for yr, txt in annotations:
    if yr in vals.index:
        ax.annotate(txt, xy=(yr, vals.loc[yr]), xytext=(yr, vals.loc[yr]+0.12),
                    fontsize=7, ha='center', va='bottom',
                    arrowprops=dict(arrowstyle='->', color='gray', lw=0.8))
ax.legend(loc='upper right', fontsize=9)

plt.tight_layout()
plt.savefig('/home/salomounp/private/AI/science/birthrate/report/figures/R14_reconciliation_wave.png',
            dpi=150, bbox_inches='tight')
plt.close()
print("Saved R14_reconciliation_wave.png")
