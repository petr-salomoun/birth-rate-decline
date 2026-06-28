"""
Round 3: Cultural dimensions, religion, social security
- Hofstede individualism scores
- Religious composition (from external sources)  
- Social protection spending
- Key: what explains the RESIDUAL after controlling for development?
"""
import pandas as pd
import numpy as np
from scipy import stats
import statsmodels.api as sm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import json
import urllib.request

DATA = "/home/salomounp/private/AI/science/birthrate/data/wb_panel.csv"
FIGS = "/home/salomounp/private/AI/science/birthrate/figures"

df = pd.read_csv(DATA)
cs = df[df['year']==2019].dropna(subset=['fertility_rate']).copy()

# === HOFSTEDE CULTURAL DIMENSIONS ===
# Manually encode key countries (source: hofstede-insights.com published scores)
hofstede = {
    # country_code: (individualism, uncertainty_avoidance, long_term_orientation, indulgence)
    'USA': (91, 46, 26, 68), 'GBR': (89, 35, 51, 69), 'AUS': (90, 51, 21, 71),
    'CAN': (80, 48, 36, 68), 'NLD': (80, 53, 67, 68), 'ITA': (76, 75, 61, 30),
    'FRA': (71, 86, 63, 48), 'DEU': (67, 65, 83, 40), 'ESP': (51, 86, 48, 44),
    'JPN': (46, 92, 88, 42), 'KOR': (18, 85, 100, 29), 'CHN': (20, 30, 87, 24),
    'IND': (48, 40, 51, 26), 'BRA': (38, 76, 44, 59), 'MEX': (30, 82, 24, 97),
    'ARG': (46, 86, 20, 62), 'RUS': (39, 95, 81, 20), 'TUR': (37, 85, 46, 49),
    'SAU': (25, 80, 36, 52), 'EGY': (25, 80, 7, 4), 'NGA': (30, 55, 13, 84),
    'ZAF': (65, 49, 34, 63), 'ISR': (54, 81, 38, 0), 'SWE': (71, 29, 53, 78),
    'NOR': (69, 50, 35, 55), 'DNK': (74, 23, 35, 70), 'FIN': (63, 59, 38, 57),
    'POL': (60, 93, 38, 29), 'CZE': (58, 74, 70, 29), 'HUN': (80, 82, 58, 31),
    'THA': (20, 64, 32, 45), 'IDN': (14, 48, 62, 38), 'MYS': (26, 36, 41, 57),
    'PHL': (32, 44, 27, 42), 'VNM': (20, 30, 57, 35), 'COL': (13, 80, 13, 83),
    'CHL': (23, 86, 31, 68), 'PER': (16, 87, 25, 46), 'PRT': (27, 99, 28, 33),
    'GRC': (35, 100, 45, 50), 'ROU': (30, 90, 52, 20), 'BGR': (30, 85, 69, 16),
    'PAK': (14, 70, 50, 0), 'BGD': (20, 60, 47, 20), 'IRN': (41, 59, 14, 40),
    'ETH': (20, 55, 0, 46), 'KEN': (25, 50, 0, 0), 'GHA': (15, 65, 4, 72),
    'TZA': (25, 50, 34, 38), 'MAR': (46, 68, 14, 25), 'NZL': (79, 49, 33, 75),
    'SGP': (20, 8, 72, 46), 'HKG': (25, 29, 61, 17), 'TWN': (17, 69, 93, 49),
    'IRL': (70, 35, 24, 65),
}

hof_df = pd.DataFrame.from_dict(hofstede, orient='index', 
    columns=['individualism','uncertainty_avoid','long_term_orient','indulgence'])
hof_df.index.name = 'country_code'
hof_df = hof_df.reset_index()

# Merge with fertility
merged = cs.merge(hof_df, on='country_code', how='inner')
print(f"Countries with Hofstede + fertility data: {len(merged)}")

print("\n=== CULTURAL DIMENSIONS vs FERTILITY (2019) ===")
for dim in ['individualism','uncertainty_avoid','long_term_orient','indulgence']:
    valid = merged[['fertility_rate', dim, 'gdp_pc_ppp']].dropna()
    r, p = stats.pearsonr(valid['fertility_rate'], valid[dim])
    # Partial (controlling GDP)
    lgdp = np.log(valid['gdp_pc_ppp'])
    res_y = sm.OLS(valid['fertility_rate'], sm.add_constant(lgdp)).fit().resid
    res_x = sm.OLS(valid[dim], sm.add_constant(lgdp)).fit().resid
    rp, pp = stats.pearsonr(res_y, res_x)
    print(f"  {dim:22s}: r={r:+.3f} (p={p:.3f}) | partial r={rp:+.3f} (p={pp:.3f})")

# === REGRESSION: Fertility ~ development + culture ===
print("\n=== REGRESSION: Development + Culture ===")
reg = merged[['fertility_rate','gdp_pc_ppp','urban_pct','internet_pct',
              'individualism','long_term_orient','indulgence']].dropna()
reg['log_gdp'] = np.log(reg['gdp_pc_ppp'])
X = sm.add_constant(reg[['log_gdp','urban_pct','individualism','long_term_orient','indulgence']])
y = reg['fertility_rate']
model = sm.OLS(y, X).fit()
print(model.summary())

# === SOCIAL PROTECTION: Does pension/social security reduce need for children? ===
# Use WB indicator: social protection spending
print("\n=== SOCIAL PROTECTION HYPOTHESIS ===")
# Proxy: old-age dependency ratio already in data
# Additional: government health spending correlation with fertility residual
# Let's test: in countries where life expectancy jumped (proxy for social safety), 
# did fertility drop more?
d00 = df[df['year']==2000].set_index('country_code')
d19 = df[df['year']==2019].set_index('country_code')
common = d00.index.intersection(d19.index)
ch = pd.DataFrame({
    'fert_change': d19.loc[common,'fertility_rate'] - d00.loc[common,'fertility_rate'],
    'life_exp_change': d19.loc[common,'female_life_exp'] - d00.loc[common,'female_life_exp'],
    'initial_fert': d00.loc[common,'fertility_rate'],
}).dropna()
r, p = stats.pearsonr(ch['fert_change'], ch['life_exp_change'])
print(f"Life expectancy gain vs fertility decline: r={r:.3f}, p={p:.1e}")
# Control for initial fertility (regression to mean)
X = sm.add_constant(ch[['life_exp_change','initial_fert']])
mod = sm.OLS(ch['fert_change'], X).fit()
print(f"After controlling initial fertility:")
print(f"  life_exp_change coeff: {mod.params['life_exp_change']:.4f} (p={mod.pvalues['life_exp_change']:.4f})")

# === VISUALIZATION ===
fig, axes = plt.subplots(2, 2, figsize=(12, 10))

ax = axes[0,0]
ax.scatter(merged['individualism'], merged['fertility_rate'], alpha=0.6, s=30)
z = np.polyfit(merged['individualism'], merged['fertility_rate'], 1)
xr = np.linspace(0, 100, 100)
ax.plot(xr, np.polyval(z, xr), 'r-', lw=2)
r = stats.pearsonr(merged['individualism'], merged['fertility_rate'])[0]
ax.set_title(f'Individualism vs Fertility (r={r:.3f})')
ax.set_xlabel('Hofstede Individualism Score')
ax.set_ylabel('Fertility Rate 2019')

ax = axes[0,1]
ax.scatter(merged['long_term_orient'], merged['fertility_rate'], alpha=0.6, s=30)
r = stats.pearsonr(merged['long_term_orient'].dropna(), 
                    merged.loc[merged['long_term_orient'].notna(),'fertility_rate'])[0]
ax.set_title(f'Long-term Orientation vs Fertility (r={r:.3f})')
ax.set_xlabel('Long-term Orientation Score')
ax.set_ylabel('Fertility Rate 2019')

ax = axes[1,0]
ax.scatter(merged['indulgence'], merged['fertility_rate'], alpha=0.6, s=30)
r = stats.pearsonr(merged['indulgence'], merged['fertility_rate'])[0]
ax.set_title(f'Indulgence vs Fertility (r={r:.3f})')
ax.set_xlabel('Indulgence Score')
ax.set_ylabel('Fertility Rate 2019')

ax = axes[1,1]
ax.scatter(ch['life_exp_change'], ch['fert_change'], alpha=0.4, s=20)
ax.set_title(f'Life Exp Gain vs Fertility Change (r={r:.3f})')
ax.set_xlabel('Female Life Expectancy Change (years)')
ax.set_ylabel('Fertility Rate Change')
ax.axhline(0, color='gray', ls='--')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '04_cultural_dimensions.png'), dpi=150)
print("\nSaved: 04_cultural_dimensions.png")
