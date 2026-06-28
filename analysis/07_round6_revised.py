"""
Round 6: Revised hypotheses based on critique.
Key questions:
1. RATCHET: Does fertility EVER bounce back? If not → norm shift not cost pressure
2. TEMPO vs QUANTUM: Is it delay or actual preference for fewer?
3. ACCELERATION in 2010s: What changed? Smartphones/social media timing
4. CONVERGENCE: Universal mechanism → what is the human nature component?
5. DATING MARKET: Marriage age trends, partnership formation collapse
6. INSTITUTIONAL: Direct test of childcare/parental leave effects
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
import time

DATA = "/home/salomounp/private/AI/science/birthrate/data/wb_panel.csv"
FIGS = "/home/salomounp/private/AI/science/birthrate/figures"
df = pd.read_csv(DATA)

# === 1. RATCHET EFFECT: Does fertility ever recover? ===
print("="*60)
print("1. RATCHET TEST: Has ANY country sustained fertility recovery?")
print("="*60)

# For each country, find if fertility ever increased for 5+ consecutive years
recoveries = []
for cc in df['country_code'].unique():
    sub = df[df['country_code']==cc].sort_values('year')
    fert = sub['fertility_rate'].dropna()
    if len(fert) < 10:
        continue
    # Find longest consecutive increase
    diffs = fert.diff()
    max_streak = 0
    current_streak = 0
    for d in diffs:
        if d > 0:
            current_streak += 1
            max_streak = max(max_streak, current_streak)
        else:
            current_streak = 0
    if max_streak >= 5:
        # What was the magnitude?
        name = sub['country_name'].iloc[0]
        fert_vals = fert.values
        recoveries.append({
            'country': cc, 'name': name, 
            'max_streak': max_streak,
            'min_fert': fert.min(), 'max_fert': fert.max(),
            'fert_2019': sub[sub['year']==2019]['fertility_rate'].values[0] if len(sub[sub['year']==2019]) else None
        })

rec_df = pd.DataFrame(recoveries)
print(f"Countries with 5+ years of consecutive fertility INCREASE: {len(rec_df)}")
if len(rec_df) > 0:
    print(rec_df.sort_values('max_streak', ascending=False).head(15).to_string())

# More relevant: countries that recovered AFTER being below replacement
print("\nCountries that went below 2.1 then recovered above 2.0:")
for cc in df['country_code'].unique():
    sub = df[df['country_code']==cc].sort_values('year')
    fert = sub.set_index('year')['fertility_rate'].dropna()
    if len(fert) < 15:
        continue
    below = fert[fert < 2.1]
    if len(below) > 0:
        first_below_year = below.index[0]
        after = fert[fert.index > first_below_year]
        recovered = after[after > 2.0]
        if len(recovered) > 3:  # sustained
            name = sub['country_name'].iloc[0]
            print(f"  {cc} ({name}): below 2.1 in {first_below_year}, "
                  f"recovered to {recovered.max():.2f} in {recovered.idxmax()}, "
                  f"2019: {fert.get(2019, 'NA'):.2f}" if 2019 in fert.index else "")

# === 2. TEMPO vs QUANTUM ===
print("\n" + "="*60)
print("2. TEMPO vs QUANTUM: Is it delay or fewer children?")
print("="*60)
# Use adolescent fertility (births to 15-19) as tempo indicator
# If it's just delay: adolescent fertility drops but total completed fertility stays
# Download adolescent fertility rate
def fetch_wb(indicator, per_page=20000):
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}?date=1990:2022&format=json&per_page={per_page}"
    with urllib.request.urlopen(url, timeout=60) as resp:
        data = json.loads(resp.read().decode())
    if len(data) < 2 or data[1] is None:
        return pd.DataFrame()
    records = [{'country_code': r['countryiso3code'], 'year': int(r['date']), 'value': r['value']} 
               for r in data[1]]
    return pd.DataFrame(records)

print("Fetching adolescent fertility rate...")
adol = fetch_wb('SP.ADO.TFRT')
adol = adol[adol['country_code'].str.len()==3].rename(columns={'value': 'adol_fert'})
df2 = df.merge(adol[['country_code','year','adol_fert']], on=['country_code','year'], how='left')

# If total fertility drops proportionally with adolescent fertility → mostly tempo
# If total drops MORE than adolescent → it's also quantum (fewer total)
d00 = df2[df2['year']==2000].set_index('country_code')
d19 = df2[df2['year']==2019].set_index('country_code')
common = d00.index.intersection(d19.index)
tempo_q = pd.DataFrame({
    'tfr_change_pct': (d19.loc[common,'fertility_rate'] - d00.loc[common,'fertility_rate']) / d00.loc[common,'fertility_rate'] * 100,
    'adol_change_pct': (d19.loc[common,'adol_fert'] - d00.loc[common,'adol_fert']) / d00.loc[common,'adol_fert'] * 100,
}).dropna()
# Remove infinities
tempo_q = tempo_q[~tempo_q.isin([np.inf, -np.inf]).any(axis=1)]

print(f"\nTempo vs Quantum (n={len(tempo_q)}):")
print(f"  Mean TFR change: {tempo_q['tfr_change_pct'].mean():.1f}%")
print(f"  Mean adolescent fertility change: {tempo_q['adol_change_pct'].mean():.1f}%")
r, p = stats.pearsonr(tempo_q['tfr_change_pct'], tempo_q['adol_change_pct'])
print(f"  Correlation: r={r:.3f}, p={p:.1e}")
print(f"  If pure tempo effect, ratio should be ~1:")
print(f"  Ratio (adol_decline / total_decline): {tempo_q['adol_change_pct'].mean() / tempo_q['tfr_change_pct'].mean():.2f}")
print("  (>1 means adolescent dropped MORE → delay component)")
print("  (<1 means total dropped MORE than just delay → quantum reduction too)")

# === 3. MARRIAGE/PARTNERSHIP COLLAPSE ===
print("\n" + "="*60)
print("3. PARTNERSHIP FORMATION: Marriage age & rate trends")
print("="*60)
# Mean age at first marriage for females
print("Fetching marriage age data...")
marriage = fetch_wb('SP.DYN.SMAM.FE')
marriage = marriage[marriage['country_code'].str.len()==3].rename(columns={'value': 'marriage_age'})
time.sleep(0.5)

# Crude marriage rate
crude_mar = fetch_wb('SP.DYN.CBRT.IN')  # Actually let's use what we have
# Use mean age at first marriage change as proxy for partnership delay
mar_data = marriage.dropna(subset=['marriage_age'])
print(f"Marriage age data: {len(mar_data)} obs")

# For countries with data at multiple timepoints
mar_change = []
for cc in mar_data['country_code'].unique():
    sub = mar_data[mar_data['country_code']==cc].sort_values('year')
    if len(sub) >= 2:
        first = sub.iloc[0]
        last = sub.iloc[-1]
        if last['year'] - first['year'] >= 5:
            mar_change.append({
                'country_code': cc,
                'marriage_age_change': last['marriage_age'] - first['marriage_age'],
                'years': last['year'] - first['year'],
                'latest_marriage_age': last['marriage_age']
            })

mar_ch = pd.DataFrame(mar_change)
if len(mar_ch) > 0:
    # Merge with fertility change
    fert_ch = pd.DataFrame({
        'country_code': common,
        'fert_change': d19.loc[common,'fertility_rate'] - d00.loc[common,'fertility_rate']
    }).reset_index(drop=True)
    mar_fert = mar_ch.merge(fert_ch, on='country_code')
    r, p = stats.pearsonr(mar_fert['marriage_age_change'], mar_fert['fert_change'])
    print(f"Marriage age change vs fertility change: r={r:.3f}, p={p:.3f}, n={len(mar_fert)}")
    print(f"Mean marriage age increase: {mar_ch['marriage_age_change'].mean():.1f} years")

# === 4. WHAT CHANGED IN 2010s? (Acceleration investigation) ===
print("\n" + "="*60)
print("4. WHY ACCELERATION POST-2010?")
print("="*60)

# Compare what changed between periods
# Internet went from ~30% global average in 2010 to ~54% in 2019
# But also: smartphones (2007+), social media (2010+), dating apps (2012+)
# These are not separately measurable in WB data but we can look at:
# - The SHAPE of decline: linear vs exponential
# - Whether acceleration correlates with reaching certain internet thresholds

# For each country: rate of decline 2000-2010 vs 2010-2019
d10 = df[df['year']==2010].set_index('country_code')
accel_data = pd.DataFrame({
    'decline_0010': (d10.loc[common,'fertility_rate'] - d00.loc[common,'fertility_rate']) / 10,
    'decline_1019': (d19.loc[common,'fertility_rate'] - d10.loc[common,'fertility_rate']) / 9,
    'internet_2010': d10.loc[common,'internet_pct'],
    'internet_growth_1019': d19.loc[common,'internet_pct'] - d10.loc[common,'internet_pct'],
    'fert_2010': d10.loc[common,'fertility_rate'],
}).dropna()

accel_data['acceleration'] = accel_data['decline_1019'] - accel_data['decline_0010']  # negative = accelerated
print(f"N = {len(accel_data)}")
print(f"Mean acceleration (neg=faster decline): {accel_data['acceleration'].mean():.4f}")

# Does internet level in 2010 predict acceleration?
r, p = stats.pearsonr(accel_data['internet_2010'], accel_data['acceleration'])
print(f"Internet level 2010 vs acceleration: r={r:.3f}, p={p:.3f}")

# Does internet GROWTH 2010-2019 predict acceleration?
r2, p2 = stats.pearsonr(accel_data['internet_growth_1019'], accel_data['acceleration'])
print(f"Internet growth 2010-2019 vs acceleration: r={r2:.3f}, p={p2:.3f}")

# Key test: countries that were at 30-60% internet in 2010 (social media transition zone)
low_net = accel_data[accel_data['internet_2010'] < 30]
mid_net = accel_data[accel_data['internet_2010'].between(30, 60)]
high_net = accel_data[accel_data['internet_2010'] > 60]
print(f"\nAcceleration by 2010 internet level:")
print(f"  Low (<30%):  mean accel = {low_net['acceleration'].mean():.4f} (n={len(low_net)})")
print(f"  Mid (30-60%): mean accel = {mid_net['acceleration'].mean():.4f} (n={len(mid_net)})")
print(f"  High (>60%): mean accel = {high_net['acceleration'].mean():.4f} (n={len(high_net)})")

# Was it already-low-fertility countries accelerating, or high-fertility?
r3, p3 = stats.pearsonr(accel_data['fert_2010'], accel_data['acceleration'])
print(f"\n2010 fertility level vs acceleration: r={r3:.3f}, p={p3:.3f}")
print("(positive r = high-fertility countries accelerated MORE)")

# === 5. UNIVERSAL MECHANISM: preference shift evidence ===
print("\n" + "="*60)
print("5. CONVERGENCE → UNIVERSAL PREFERENCE SHIFT?")
print("="*60)

# Test: do ALL income groups show decline, or just middle?
# If universal mechanism → even richest countries continue declining
rich_countries = df[df['gdp_pc_ppp'] > 40000]['country_code'].unique()
print(f"Rich countries (GDP>40k at any point): {len(rich_countries)}")

rich_ts = df[df['country_code'].isin(rich_countries)].groupby('year')['fertility_rate'].agg(['mean','std','count'])
rich_ts = rich_ts[rich_ts['count'] >= 5]
print("\nRich countries fertility trend:")
print(rich_ts.loc[range(2000,2020,2)].to_string())

# Even among rich: is there continued decline post-2010?
rich_post = rich_ts.loc[2010:2019]
if len(rich_post) > 3:
    slope, intercept, r, p, se = stats.linregress(rich_post.index, rich_post['mean'])
    print(f"\nRich countries 2010-2019 trend: slope={slope:.4f}/year, p={p:.4f}")
    print("(negative slope = still declining even among richest)")

# Among POOR countries - is decline universal too?
poor_countries = df[(df['year']==2019) & (df['gdp_pc_ppp'] < 5000)]['country_code'].unique()
poor_ts = df[df['country_code'].isin(poor_countries)].groupby('year')['fertility_rate'].agg(['mean','count'])
poor_ts = poor_ts[poor_ts['count'] >= 10]
print(f"\nPoor countries (GDP<5k) fertility trend:")
print(poor_ts.loc[range(2000,2020,5)].to_string())

# === 6. INSTITUTIONAL SUPPORT TEST ===
print("\n" + "="*60)
print("6. INSTITUTIONAL SUPPORT: Gov spending & fertility among rich")
print("="*60)

# Fetch government expenditure on education
print("Fetching gov education spending...")
edu_spend = fetch_wb('SE.XPD.TOTL.GD.ZS')  # Govt expenditure on education % GDP
edu_spend = edu_spend[edu_spend['country_code'].str.len()==3].rename(columns={'value': 'edu_spend_gdp'})
time.sleep(0.3)

# Social protection
print("Fetching social protection...")
soc_prot = fetch_wb('GC.XPN.COMP.ZS')  # Compensation of employees % expense (proxy)
soc_prot = soc_prot[soc_prot['country_code'].str.len()==3].rename(columns={'value': 'soc_spending'})

# Merge with fertility for rich countries only
cs_rich = df[(df['year']==2019) & (df['gdp_pc_ppp'] > 25000)].copy()
edu_19 = edu_spend[edu_spend['year']==2019][['country_code','edu_spend_gdp']]
cs_rich = cs_rich.merge(edu_19, on='country_code', how='left')

valid = cs_rich[['fertility_rate','edu_spend_gdp']].dropna()
if len(valid) > 10:
    r, p = stats.pearsonr(valid['fertility_rate'], valid['edu_spend_gdp'])
    print(f"Among rich countries: edu spending % GDP vs fertility: r={r:.3f}, p={p:.3f}, n={len(valid)}")

# === VISUALIZATIONS ===
fig, axes = plt.subplots(2, 3, figsize=(16, 10))

# 1. Ratchet: time series of countries that had brief recoveries
ax = axes[0,0]
# Show a few countries' full trajectory
for cc in ['KOR','DEU','FRA','RUS','BRA','USA']:
    sub = df[(df['country_code']==cc)].sort_values('year')
    ax.plot(sub['year'], sub['fertility_rate'], '-', label=cc, linewidth=1.5)
ax.axhline(2.1, color='red', ls='--', alpha=0.3)
ax.set_title('Fertility Trajectories: Is there ever recovery?')
ax.legend(fontsize=8)
ax.set_ylabel('TFR')

# 2. Tempo vs quantum
ax = axes[0,1]
ax.scatter(tempo_q['adol_change_pct'], tempo_q['tfr_change_pct'], alpha=0.4, s=20)
ax.plot([-100, 0], [-100, 0], 'r--', label='Pure tempo')
ax.set_title('Adolescent Fertility Change vs Total Fertility Change\n(above red line = quantum reduction too)')
ax.set_xlabel('Adolescent fertility change %')
ax.set_ylabel('Total fertility change %')
ax.legend()

# 3. Acceleration by internet level
ax = axes[0,2]
categories = ['<30%', '30-60%', '>60%']
means = [low_net['acceleration'].mean(), mid_net['acceleration'].mean(), high_net['acceleration'].mean()]
ax.bar(categories, means, color=['green','orange','red'])
ax.set_title('Fertility Acceleration by 2010 Internet Level')
ax.set_ylabel('Acceleration (neg = faster decline in 2010s)')
ax.axhline(0, color='gray', ls='--')

# 4. Rich country continued decline
ax = axes[1,0]
ax.plot(rich_ts.index, rich_ts['mean'], 'b-o', markersize=3)
ax.fill_between(rich_ts.index, rich_ts['mean']-rich_ts['std'], rich_ts['mean']+rich_ts['std'], alpha=0.2)
ax.set_title('Rich Countries (GDP>40k): Fertility Still Declining')
ax.set_ylabel('Mean TFR')
ax.axhline(2.1, color='red', ls='--', alpha=0.3)

# 5. Poor country decline
ax = axes[1,1]
ax.plot(poor_ts.index, poor_ts['mean'], 'g-o', markersize=3)
ax.set_title('Poor Countries (GDP<5k): Also Declining')
ax.set_ylabel('Mean TFR')

# 6. Convergence: std over time
ax = axes[1,2]
global_ts = df.groupby('year')['fertility_rate'].agg(['mean','std','median'])
ax.plot(global_ts.index, global_ts['mean'], 'b-', label='Mean')
ax.plot(global_ts.index, global_ts['median'], 'g-', label='Median')
ax.fill_between(global_ts.index, global_ts['mean']-global_ts['std'], 
                global_ts['mean']+global_ts['std'], alpha=0.15)
ax.set_title('Global Fertility: Universal Decline & Convergence')
ax.set_ylabel('TFR')
ax.legend()
ax.axhline(2.1, color='red', ls='--', alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '07_round6_revised.png'), dpi=150)
print("\nSaved: 07_round6_revised.png")
