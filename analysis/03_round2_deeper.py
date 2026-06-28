"""
Round 2: Deeper analysis
- Non-linear threshold effects
- Download additional data: religion, Hofstede cultural dimensions
- Within-country panel effects (fixed effects)
- Interaction effects
"""
import pandas as pd
import numpy as np
from scipy import stats
import statsmodels.api as sm

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
import urllib.request
import json

DATA = "/home/salomounp/private/AI/science/birthrate/data/wb_panel.csv"
FIGS = "/home/salomounp/private/AI/science/birthrate/figures"

df = pd.read_csv(DATA)

# === 1. NON-LINEAR / THRESHOLD EFFECTS ===
print("=== NON-LINEAR THRESHOLD ANALYSIS ===")
cs = df[df['year']==2019].dropna(subset=['fertility_rate']).copy()

# Does internet have a threshold effect?
cs['internet_bin'] = pd.cut(cs['internet_pct'], bins=[0,20,40,60,80,100], labels=['0-20','20-40','40-60','60-80','80-100'])
print("\nFertility by internet penetration bin:")
print(cs.groupby('internet_bin')['fertility_rate'].agg(['mean','std','count']))

# GDP threshold - does fertility drop happen at specific GDP levels?
cs['gdp_bin'] = pd.cut(cs['gdp_pc_ppp'], bins=[0,3000,10000,25000,50000,200000], 
                       labels=['<3k','3-10k','10-25k','25-50k','>50k'])
print("\nFertility by GDP per capita bin:")
print(cs.groupby('gdp_bin')['fertility_rate'].agg(['mean','std','count']))

# === 2. FIXED EFFECTS PANEL REGRESSION ===
print("\n=== FIXED EFFECTS PANEL REGRESSION ===")
panel = df[['country_code','year','fertility_rate','urban_pct','internet_pct',
            'female_labor','gdp_pc_ppp','female_life_exp']].dropna().copy()
panel['log_gdp'] = np.log(panel['gdp_pc_ppp'])
panel = panel.set_index(['country_code','year'])

# Entity (country) fixed effects - captures all time-invariant country characteristics
y = panel['fertility_rate']
X = panel[['urban_pct','internet_pct','female_labor','log_gdp','female_life_exp']]
X = sm.add_constant(X)

# Use statsmodels PanelOLS
from linearmodels.panel import PanelOLS as POLS
try:
    mod = POLS(y, X[['urban_pct','internet_pct','female_labor','log_gdp','female_life_exp']], 
               entity_effects=True, time_effects=True)
    res = mod.fit(cov_type='clustered', cluster_entity=True)
    print(res)
except ImportError:
    # Manual fixed effects via demeaning
    print("(linearmodels not available, using manual FE)")
    # Demean by country
    panel_dm = panel.copy()
    for col in ['fertility_rate','urban_pct','internet_pct','female_labor','log_gdp','female_life_exp']:
        panel_dm[col] = panel_dm[col] - panel_dm.groupby(level=0)[col].transform('mean')
    
    y_dm = panel_dm['fertility_rate']
    X_dm = sm.add_constant(panel_dm[['urban_pct','internet_pct','female_labor','log_gdp','female_life_exp']])
    fe_model = sm.OLS(y_dm, X_dm).fit(cov_type='cluster', cov_kwds={'groups': panel_dm.index.get_level_values(0)})
    print(fe_model.summary())

# === 3. INTERESTING CASES: Countries where GDP didn't grow much but fertility crashed ===
print("\n=== ANOMALOUS CASES: Large fertility decline with small GDP growth ===")
d00 = df[df['year']==2000].set_index('country_code')
d19 = df[df['year']==2019].set_index('country_code')
common = d00.index.intersection(d19.index)
ch = pd.DataFrame({
    'fert_change': d19.loc[common,'fertility_rate'] - d00.loc[common,'fertility_rate'],
    'gdp_change_pct': (d19.loc[common,'gdp_pc_ppp'] - d00.loc[common,'gdp_pc_ppp']) / d00.loc[common,'gdp_pc_ppp'] * 100,
    'internet_change': d19.loc[common,'internet_pct'] - d00.loc[common,'internet_pct'],
    'urban_change': d19.loc[common,'urban_pct'] - d00.loc[common,'urban_pct'],
    'fert_2000': d00.loc[common,'fertility_rate'],
    'fert_2019': d19.loc[common,'fertility_rate'],
    'country_name': d19.loc[common,'country_name'],
}).dropna()

# Countries with below-median GDP growth but above-median fertility decline
med_gdp_ch = ch['gdp_change_pct'].median()
med_fert_ch = ch['fert_change'].median()
anomalies = ch[(ch['gdp_change_pct'] < med_gdp_ch) & (ch['fert_change'] < med_fert_ch)]
anomalies = anomalies.sort_values('fert_change')
print(f"Countries with below-median GDP growth but large fertility decline (n={len(anomalies)}):")
print(anomalies[['country_name','fert_change','gdp_change_pct','internet_change','fert_2000','fert_2019']].head(20).to_string())

# === 4. INTERNET AS KEY DRIVER - temporal lag analysis ===
print("\n=== INTERNET PENETRATION TIMING vs FERTILITY DECLINE ===")
# For each country, find year internet crossed 50% and correlate with fertility trajectory
thresholds = {}
for cc in df['country_code'].unique():
    sub = df[(df['country_code']==cc) & (df['internet_pct'].notna())].sort_values('year')
    cross = sub[sub['internet_pct'] >= 50]
    if len(cross) > 0:
        thresholds[cc] = cross.iloc[0]['year']

thresh_df = pd.DataFrame.from_dict(thresholds, orient='index', columns=['internet_50_year'])
# Get fertility at that year and 5 years later
results = []
for cc, yr in thresholds.items():
    fert_at = df[(df['country_code']==cc) & (df['year']==yr)]['fertility_rate'].values
    fert_after = df[(df['country_code']==cc) & (df['year']==yr+5)]['fertility_rate'].values
    fert_before = df[(df['country_code']==cc) & (df['year']==yr-5)]['fertility_rate'].values
    if len(fert_at) and len(fert_before) and fert_at[0] and fert_before[0]:
        results.append({'cc': cc, 'yr': yr, 
                       'fert_at': fert_at[0],
                       'fert_before': fert_before[0] if len(fert_before) else None,
                       'fert_after': fert_after[0] if len(fert_after) else None})

res_df = pd.DataFrame(results).dropna()
print(f"Countries crossing 50% internet: {len(res_df)}")
print(f"Avg fertility when crossing 50% internet: {res_df['fert_at'].mean():.2f}")
print(f"Avg fertility 5yr before: {res_df['fert_before'].mean():.2f}")
print(f"Avg fertility 5yr after: {res_df['fert_after'].mean():.2f}")
print(f"Avg decline before->at: {(res_df['fert_at']-res_df['fert_before']).mean():.3f}")
print(f"Avg decline at->after: {(res_df['fert_after']-res_df['fert_at']).mean():.3f}")

# === 5. VISUALIZATIONS ===
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

# Internet threshold
ax = axes[0,0]
bins_data = cs.groupby('internet_bin')['fertility_rate'].mean()
bins_data.plot(kind='bar', ax=ax, color='steelblue')
ax.set_title('Fertility by Internet Penetration Level')
ax.set_ylabel('Mean Fertility Rate')
ax.set_xlabel('Internet Users (%)')

# GDP vs fertility (log scale)
ax = axes[0,1]
valid = cs[['gdp_pc_ppp','fertility_rate']].dropna()
ax.scatter(valid['gdp_pc_ppp'], valid['fertility_rate'], alpha=0.5, s=20)
ax.set_xscale('log')
ax.set_title('GDP per capita vs Fertility (2019)')
ax.set_xlabel('GDP per capita PPP (log)')
ax.set_ylabel('Fertility Rate')

# Change scatter: internet gain vs fertility change
ax = axes[1,0]
ax.scatter(ch['internet_change'], ch['fert_change'], alpha=0.5, s=20)
ax.axhline(0, color='gray', ls='--')
ax.set_title('Internet Gain vs Fertility Change (2000-2019)')
ax.set_xlabel('Internet penetration change (pp)')
ax.set_ylabel('Fertility rate change')
r, p = stats.pearsonr(ch['internet_change'], ch['fert_change'])
ax.annotate(f'r={r:.3f}, p={p:.1e}', xy=(0.05,0.95), xycoords='axes fraction')

# Anomalies
ax = axes[1,1]
ax.scatter(ch['gdp_change_pct'], ch['fert_change'], alpha=0.4, s=20, label='All')
ax.scatter(anomalies['gdp_change_pct'], anomalies['fert_change'], 
           color='red', s=30, alpha=0.7, label='Anomalies')
ax.set_title('GDP Growth vs Fertility Change\n(Red=low GDP growth, high fert decline)')
ax.set_xlabel('GDP change (%)')
ax.set_ylabel('Fertility change')
ax.legend()

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '03_round2_analysis.png'), dpi=150)
print("\nSaved: 03_round2_analysis.png")
