"""
Round 5: What drives fertility BELOW replacement?
- Focus on countries already below 2.1
- What differentiates 1.8 countries from 1.0 countries?
- Housing, work culture, gender equality paradox
"""
import pandas as pd
import numpy as np
from scipy import stats
import statsmodels.api as sm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

DATA = "/home/salomounp/private/AI/science/birthrate/data/wb_panel.csv"
FIGS = "/home/salomounp/private/AI/science/birthrate/figures"
df = pd.read_csv(DATA)

cs = df[df['year']==2019].dropna(subset=['fertility_rate']).copy()

# Countries below replacement
below = cs[cs['fertility_rate'] < 2.1].copy()
print(f"Countries below replacement (2019): {len(below)}")

# Divide into "moderately below" (1.5-2.1) vs "ultra-low" (<1.5)
below['ultra_low'] = (below['fertility_rate'] < 1.5).astype(int)
print(f"  Moderately below (1.5-2.1): {(below['ultra_low']==0).sum()}")
print(f"  Ultra-low (<1.5): {(below['ultra_low']==1).sum()}")

# What differentiates ultra-low from moderately-low?
print("\n=== ULTRA-LOW vs MODERATELY-LOW FERTILITY ===")
for col in ['urban_pct','internet_pct','female_labor','gdp_pc_ppp','female_life_exp','youth_unemp']:
    g0 = below[below['ultra_low']==0][col].dropna()
    g1 = below[below['ultra_low']==1][col].dropna()
    if len(g0) > 5 and len(g1) > 5:
        t, p = stats.ttest_ind(g0, g1)
        sig = "***" if p<0.001 else "**" if p<0.01 else "*" if p<0.05 else ""
        print(f"  {col:20s}: moderate={g0.mean():.1f}, ultra={g1.mean():.1f} | t={t:.2f}, p={p:.3f} {sig}")

# === GENDER EQUALITY PARADOX ===
# Nordic countries have HIGH female labor + HIGH fertility (relative to other developed)
# East Asian countries have MODERATE female labor + ULTRA-LOW fertility
# Hypothesis: it's not female labor participation that matters, but whether 
# the society accommodates working mothers (Nordic model vs East Asian model)
print("\n=== GENDER EQUALITY PARADOX ===")
# Among rich countries (GDP > 25k), female labor vs fertility
rich = cs[cs['gdp_pc_ppp'] > 25000].copy()
r, p = stats.pearsonr(rich['female_labor'].dropna(), 
                       rich.loc[rich['female_labor'].notna(), 'fertility_rate'])
print(f"Among rich countries (n={len(rich)}): female_labor vs fertility: r={r:.3f}, p={p:.3f}")

# Nordic vs East Asian vs Southern European
nordic = cs[cs['country_code'].isin(['SWE','NOR','DNK','FIN','ISL'])]
east_asia = cs[cs['country_code'].isin(['KOR','JPN','SGP','HKG'])]
south_eu = cs[cs['country_code'].isin(['ESP','ITA','GRC','PRT'])]

print(f"\nNordic avg fertility: {nordic['fertility_rate'].mean():.3f}, female labor: {nordic['female_labor'].mean():.1f}%")
print(f"East Asia avg fertility: {east_asia['fertility_rate'].mean():.3f}, female labor: {east_asia['female_labor'].mean():.1f}%")
print(f"South EU avg fertility: {south_eu['fertility_rate'].mean():.3f}, female labor: {south_eu['female_labor'].mean():.1f}%")

# === TRAJECTORY ANALYSIS: convergence or divergence? ===
print("\n=== GLOBAL CONVERGENCE ANALYSIS ===")
# Standard deviation of fertility rates over time
years_std = []
for yr in range(1990, 2020):
    sub = df[(df['year']==yr) & (df['fertility_rate'].notna())]
    years_std.append({'year': yr, 'std': sub['fertility_rate'].std(), 
                     'mean': sub['fertility_rate'].mean(),
                     'cv': sub['fertility_rate'].std()/sub['fertility_rate'].mean()})
conv = pd.DataFrame(years_std)
print(conv.to_string())

# === ACCELERATION: Is decline accelerating in recent years? ===
print("\n=== ACCELERATION OF DECLINE ===")
# Compare 2000-2010 decline vs 2010-2019 decline
d00 = df[df['year']==2000].set_index('country_code')['fertility_rate']
d10 = df[df['year']==2010].set_index('country_code')['fertility_rate']
d19 = df[df['year']==2019].set_index('country_code')['fertility_rate']
common = d00.index.intersection(d10.index).intersection(d19.index)
decline_0010 = (d10[common] - d00[common]) / 10  # per year
decline_1019 = (d19[common] - d10[common]) / 9
print(f"Mean fertility change per year (2000-2010): {decline_0010.mean():.4f}")
print(f"Mean fertility change per year (2010-2019): {decline_1019.mean():.4f}")
# Is 2010-2019 decline faster?
t, p = stats.ttest_rel(decline_0010[common], decline_1019[common])
print(f"Paired t-test (acceleration): t={t:.3f}, p={p:.4f}")

# Countries where decline accelerated
accel = pd.DataFrame({'d1': decline_0010[common], 'd2': decline_1019[common]})
accel['accelerated'] = accel['d2'] < accel['d1']  # more negative = faster decline
print(f"Countries where decline accelerated: {accel['accelerated'].sum()} / {len(accel)}")

# === VISUALIZATION ===
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Gender equality paradox
ax = axes[0,0]
ax.scatter(rich['female_labor'], rich['fertility_rate'], alpha=0.5, s=30)
for _, row in nordic.iterrows():
    ax.annotate(row['country_code'], (row['female_labor'], row['fertility_rate']), fontsize=7)
for _, row in east_asia.iterrows():
    ax.annotate(row['country_code'], (row['female_labor'], row['fertility_rate']), fontsize=7, color='red')
for _, row in south_eu.iterrows():
    ax.annotate(row['country_code'], (row['female_labor'], row['fertility_rate']), fontsize=7, color='orange')
ax.set_title(f'Gender Equality Paradox (rich countries)\nr={r:.3f}')
ax.set_xlabel('Female Labor Participation %')
ax.set_ylabel('Fertility Rate')
ax.axhline(2.1, color='gray', ls='--', alpha=0.5)

# Global convergence
ax = axes[0,1]
ax.plot(conv['year'], conv['std'], 'b-o', markersize=4)
ax.set_title('Global Fertility: Convergence Over Time')
ax.set_xlabel('Year')
ax.set_ylabel('Std Dev of Fertility Rates')
ax2 = ax.twinx()
ax2.plot(conv['year'], conv['mean'], 'r-s', markersize=4)
ax2.set_ylabel('Mean Fertility Rate', color='red')

# Ultra-low vs moderate comparison
ax = axes[1,0]
compare_cols = ['urban_pct','internet_pct','female_labor','youth_unemp']
mod_means = below[below['ultra_low']==0][compare_cols].mean()
ultra_means = below[below['ultra_low']==1][compare_cols].mean()
x = np.arange(len(compare_cols))
ax.bar(x-0.2, mod_means, 0.4, label='Moderate (1.5-2.1)', color='steelblue')
ax.bar(x+0.2, ultra_means, 0.4, label='Ultra-low (<1.5)', color='darkred')
ax.set_xticks(x)
ax.set_xticklabels(compare_cols, rotation=45)
ax.set_title('Ultra-low vs Moderate Below-replacement')
ax.legend()

# Acceleration map
ax = axes[1,1]
ax.scatter(decline_0010[common], decline_1019[common], alpha=0.4, s=20)
ax.plot([-0.2, 0.1], [-0.2, 0.1], 'r--', label='No change')
ax.set_title('Decline Rate: 2000-2010 vs 2010-2019')
ax.set_xlabel('Annual decline 2000-2010')
ax.set_ylabel('Annual decline 2010-2019')
ax.legend()

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '06_below_replacement.png'), dpi=150)
print("\nSaved: 06_below_replacement.png")
