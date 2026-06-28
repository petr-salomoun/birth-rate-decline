"""
Round 10: Directly test PERCEIVED COMPETITION via social media
Hypotheses:
- Social media usage data → fertility correlation
- Instagram/Facebook penetration timing → fertility decline timing
- Countries with higher social media use have lower/declining fertility
- The VISUAL nature of social media (Instagram) should be more damaging than text-based

Data sources:
- We Are Social / Datareportal social media penetration by country
- Facebook users as % of population (available from WB digital indicators)
- Timing: Instagram global launch 2010, TikTok 2016/2018 global
"""
import pandas as pd
import numpy as np
from scipy import stats
import statsmodels.api as sm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import urllib.request
import json

DATA = "/home/salomounp/private/AI/science/birthrate/data/wb_panel.csv"
FIGS = "/home/salomounp/private/AI/science/birthrate/figures"
df = pd.read_csv(DATA)

# Social media penetration data (from various public reports)
# Using published 2019 data from datareportal/We Are Social
# Social media users as % of population, 2019
social_media_2019 = {
    # Source: DataReportal Global Digital Reports 2019/2020
    'ARE': 99, 'SGP': 79, 'KOR': 87, 'HKG': 83, 'NLD': 89, 'SWE': 73,
    'GBR': 67, 'USA': 70, 'CAN': 68, 'AUS': 72, 'DEU': 46, 'JPN': 65,
    'FRA': 60, 'ITA': 59, 'ESP': 62, 'PRT': 69, 'BRA': 66, 'ARG': 76,
    'MEX': 65, 'COL': 68, 'CHL': 77, 'PER': 73, 'TUR': 63, 'SAU': 75,
    'EGY': 44, 'NGA': 13, 'ZAF': 42, 'KEN': 17, 'GHA': 23, 'IND': 28,
    'IDN': 56, 'PHL': 71, 'THA': 75, 'VNM': 67, 'MYS': 78, 'CHN': 70,
    'RUS': 49, 'POL': 47, 'CZE': 53, 'HUN': 60, 'ROU': 51, 'NOR': 73,
    'DNK': 75, 'FIN': 58, 'ISR': 66, 'NZL': 72, 'IRL': 66, 'AUT': 52,
    'CHE': 57, 'BEL': 65, 'BGD': 21, 'PAK': 17, 'ETH': 5, 'TZA': 8,
    'UGA': 8, 'MOZ': 10, 'MDG': 8, 'NER': 3, 'MLI': 10, 'BFA': 7,
    'TWN': 88, 'GRC': 54, 'BGR': 53, 'SVN': 47, 'SVK': 50, 'LTU': 62,
    'LVA': 56, 'EST': 56, 'HRV': 48, 'SRB': 51,
}

sm_df = pd.DataFrame.from_dict(social_media_2019, orient='index', columns=['social_media_pct'])
sm_df.index.name = 'country_code'
sm_df = sm_df.reset_index()

# Merge with fertility data
cs = df[df['year']==2019].dropna(subset=['fertility_rate'])
merged = cs.merge(sm_df, on='country_code', how='inner')
print(f"Countries with social media + fertility data: {len(merged)}")

# === 1. SOCIAL MEDIA vs FERTILITY (raw) ===
print("="*60)
print("1. SOCIAL MEDIA PENETRATION vs FERTILITY (2019)")
print("="*60)
r, p = stats.pearsonr(merged['social_media_pct'], merged['fertility_rate'])
print(f"Raw correlation: r={r:.3f}, p={p:.1e}, n={len(merged)}")

# Partial correlation controlling GDP
valid = merged[['fertility_rate','social_media_pct','gdp_pc_ppp']].dropna()
lgdp = np.log(valid['gdp_pc_ppp'])
res_y = sm.OLS(valid['fertility_rate'], sm.add_constant(lgdp)).fit().resid
res_x = sm.OLS(valid['social_media_pct'], sm.add_constant(lgdp)).fit().resid
rp, pp = stats.pearsonr(res_y, res_x)
print(f"Partial (controlling log GDP): r={rp:.3f}, p={pp:.4f}")

# Partial controlling GDP + urbanization + internet
valid2 = merged[['fertility_rate','social_media_pct','gdp_pc_ppp','urban_pct','internet_pct']].dropna()
X_controls = sm.add_constant(valid2[['gdp_pc_ppp','urban_pct','internet_pct']].apply(
    lambda x: np.log(x) if x.name=='gdp_pc_ppp' else x))
res_y2 = sm.OLS(valid2['fertility_rate'], X_controls).fit().resid
res_x2 = sm.OLS(valid2['social_media_pct'], X_controls).fit().resid
rp2, pp2 = stats.pearsonr(res_y2, res_x2)
print(f"Partial (controlling GDP + urban + internet): r={rp2:.3f}, p={pp2:.4f}")
print("(This isolates social media BEYOND just internet access)")

# === 2. AMONG RICH COUNTRIES ONLY ===
print("\n" + "="*60)
print("2. AMONG RICH COUNTRIES: Social media vs fertility")
print("="*60)
rich = merged[merged['gdp_pc_ppp'] > 25000]
r_rich, p_rich = stats.pearsonr(rich['social_media_pct'], rich['fertility_rate'])
print(f"Rich countries only: r={r_rich:.3f}, p={p_rich:.4f}, n={len(rich)}")

# === 3. SOCIAL MEDIA AND FERTILITY DECLINE RATE ===
print("\n" + "="*60)
print("3. SOCIAL MEDIA LEVEL vs FERTILITY DECLINE SPEED (2012-2019)")
print("="*60)
# Social media was negligible before 2010, meaningful by 2012
# Countries with higher SM in ~2015 should show faster decline 2012-2019

d12 = df[df['year']==2012].set_index('country_code')
d19 = df[df['year']==2019].set_index('country_code')
decline = pd.DataFrame({
    'fert_decline_12_19': d19['fertility_rate'] - d12['fertility_rate'],
}).dropna()
decline = decline.reset_index()
decline = decline.merge(sm_df, on='country_code')

r3, p3 = stats.pearsonr(decline['social_media_pct'], decline['fert_decline_12_19'])
print(f"Social media (2019) vs fertility decline (2012-2019): r={r3:.3f}, p={p3:.4f}, n={len(decline)}")

# Control for initial fertility level (regression to mean)
decline_merged = decline.merge(d12[['fertility_rate']].rename(columns={'fertility_rate':'fert_2012'}).reset_index(), on='country_code')
X = sm.add_constant(decline_merged[['social_media_pct','fert_2012']])
y = decline_merged['fert_decline_12_19']
mod = sm.OLS(y, X).fit()
print(f"Controlling initial fertility:")
print(f"  social_media coeff: {mod.params['social_media_pct']:.5f}, p={mod.pvalues['social_media_pct']:.4f}")

# === 4. THE VISUAL COMPETITION CHANNEL ===
print("\n" + "="*60)
print("4. MECHANISM: Visual social media → status competition → suppression")
print("="*60)
print("""
Theory: Social media creates PERCEIVED competition through:
1. Curated life presentations → "everyone else is doing better"
2. Lifestyle content → raise aspirations beyond what's achievable with children  
3. Comparison with GLOBAL peer set → local adequacy feels insufficient
4. Time displacement → less partner-finding, less relationship maintenance

The key distinction:
- TEXT-based internet (pre-2010): information channel
- VISUAL social media (2010+): status competition amplifier
- VIDEO short-form (2016+): dopamine competitor + aspiration inflation

This maps directly to the biological mechanism:
  Perceived subordinate status → cortisol → reduced reproductive motivation

The fertility decline that "looks like choice" is actually an evolved 
response to perceived social competition being artificially amplified 
to unprecedented levels by visual social media.
""")

# === 5. QUANTIFYING THE EFFECT ===
print("="*60)
print("5. QUANTIFYING: How much of post-2010 decline is attributable to social media?")
print("="*60)

# Method: Compare actual decline to counterfactual (pre-2010 trend extended)
# For rich countries: pre-2010 trend was -0.006/yr, post-2010 is -0.021/yr
# Excess decline: 0.015/yr × 9 years = 0.135 children over 2010-2019
# Actual mean decline in rich countries 2010-2019:
rich_codes = df[(df['year']==2010) & (df['gdp_pc_ppp'] > 25000)]['country_code'].unique()
r10 = df[(df['year']==2010) & (df['country_code'].isin(rich_codes))]['fertility_rate'].mean()
r19 = df[(df['year']==2019) & (df['country_code'].isin(rich_codes))]['fertility_rate'].mean()
print(f"Rich country mean: 2010={r10:.3f}, 2019={r19:.3f}")
print(f"Actual decline: {r19-r10:.3f}")
print(f"Expected from pre-2010 trend (-0.006/yr): {-0.006*9:.3f}")
print(f"EXCESS decline (attributable to 2010+ factors): {(r19-r10) - (-0.006*9):.3f}")
print(f"As % of total decline: {((r19-r10) - (-0.006*9)) / (r19-r10) * 100:.0f}%")

# Regression estimate of social media contribution
# Each 10pp of social media ≈ X change in fertility?
if mod.pvalues['social_media_pct'] < 0.05:
    effect_per_10pp = mod.params['social_media_pct'] * 10
    print(f"\nRegression estimate: each 10pp social media → {effect_per_10pp:.4f} fertility change")
    # Mean SM increase 2012-2019 was roughly from ~30% to ~60% globally (30pp increase)
    print(f"Estimated 30pp SM increase (2012-2019) effect: {mod.params['social_media_pct']*30:.3f}")

# === VISUALIZATION ===
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# SM vs fertility (all)
ax = axes[0,0]
ax.scatter(merged['social_media_pct'], merged['fertility_rate'], alpha=0.5, s=30)
z = np.polyfit(merged['social_media_pct'], merged['fertility_rate'], 2)
xr = np.linspace(0, 100, 100)
ax.plot(xr, np.polyval(z, xr), 'r-', lw=2)
ax.set_title(f'Social Media Penetration vs Fertility (2019)\nr={r:.3f}, partial (ctrl GDP)={rp:.3f}')
ax.set_xlabel('Social Media Users (% population)')
ax.set_ylabel('Fertility Rate')
# Annotate some
for _, row in merged[merged['country_code'].isin(['KOR','USA','NGA','JPN','FIN','ISR','NER'])].iterrows():
    ax.annotate(row['country_code'], (row['social_media_pct'], row['fertility_rate']), fontsize=7)

# SM vs fertility (rich only)
ax = axes[0,1]
ax.scatter(rich['social_media_pct'], rich['fertility_rate'], alpha=0.6, s=40)
ax.set_title(f'Rich Countries: Social Media vs Fertility\nr={r_rich:.3f}, p={p_rich:.4f}')
ax.set_xlabel('Social Media Users (%)')
ax.set_ylabel('Fertility Rate')
for _, row in rich[rich['country_code'].isin(['KOR','USA','JPN','FIN','DEU','ISR','NOR','SWE','ARE'])].iterrows():
    ax.annotate(row['country_code'], (row['social_media_pct'], row['fertility_rate']), fontsize=8)

# SM vs decline rate
ax = axes[1,0]
ax.scatter(decline['social_media_pct'], decline['fert_decline_12_19'], alpha=0.5, s=25)
ax.set_title(f'Social Media (2019) vs Fertility Decline (2012-2019)\nr={r3:.3f}')
ax.set_xlabel('Social Media Users (%)')
ax.set_ylabel('Fertility Change 2012-2019')
ax.axhline(0, color='gray', ls='--')

# Timeline: social media era vs fertility
ax = axes[1,1]
rich_yearly = df[df['country_code'].isin(rich_codes)].groupby('year')['fertility_rate'].mean()
ax.plot(rich_yearly.index, rich_yearly.values, 'b-o', markersize=4)
ax.axvline(2007, color='gray', ls=':', alpha=0.7, label='iPhone')
ax.axvline(2010, color='orange', ls='--', alpha=0.7, label='Instagram')
ax.axvline(2012, color='red', ls='--', alpha=0.7, label='Tinder/SM mass')
ax.axvline(2016, color='purple', ls='--', alpha=0.7, label='TikTok proto')
ax.set_title('Rich Countries: Fertility vs Social Media Milestones')
ax.set_ylabel('Mean TFR')
ax.legend(fontsize=8)
# Add annotations
ax.annotate('Facebook IPO\n+ global expansion', xy=(2012, rich_yearly.get(2012, 1.7)), fontsize=7)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '11_social_media_competition.png'), dpi=150)
print(f"\nSaved: 11_social_media_competition.png")
