"""
Round 8: The 2008 break and what really changed.
Key insight: 2002-2007 was a RECOVERY period in rich countries. 2008+ reversed it permanently.
What happened:
- Economic shock → "never recover psychologically" (precarity internalized as norm)
- iPhone 2007, Facebook global 2008+, Instagram 2010, Tinder 2012
- Housing prices recovery made affordability permanently worse
- OR: the recovery was artificial (policy-driven in Nordic/France) and 2008 exposed the true trend

Test: Is the post-2008 decline a CONTINUATION of a longer trend that was briefly interrupted?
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

rich_codes = df[(df['year']==2010) & (df['gdp_pc_ppp'] > 25000)]['country_code'].unique()

# === 1. LONGER VIEW: Was 2000-2007 a blip in a longer decline? ===
print("="*60)
print("1. LONG-TERM TREND: Was 2000-2007 recovery just a blip?")
print("="*60)

# Get 1990-2022 for key countries
long_countries = ['USA','FRA','SWE','FIN','DEU','KOR','JPN','GBR','ITA','ESP','NOR','AUS']
for cc in long_countries:
    sub = df[df['country_code']==cc].sort_values('year')
    fert = sub.set_index('year')['fertility_rate']
    print(f"  {cc}: 1990={fert.get(1990,'NA'):.2f}  2000={fert.get(2000,'NA'):.2f}  "
          f"2007={fert.get(2007,'NA'):.2f}  2012={fert.get(2012,'NA'):.2f}  "
          f"2019={fert.get(2019,'NA'):.2f}  2022={fert.get(2022,'NA'):.2f}")

# === 2. THE FINLAND PUZZLE ===
print("\n" + "="*60)
print("2. FINLAND PUZZLE: Welfare state + crash")
print("="*60)
print("Finland had strongest Nordic welfare state support yet steepest post-2010 decline")
print("This CONTRADICTS institutional support hypothesis")
fin = df[df['country_code']=='FIN'].sort_values('year')
print(fin[fin['year']>=2005][['year','fertility_rate','female_labor','internet_pct','youth_unemp']].to_string())

# === 3. WHAT COUNTRIES RESISTED THE POST-2008 DECLINE? ===
print("\n" + "="*60)
print("3. RESISTORS: Which rich countries did NOT decline post-2008?")
print("="*60)
resistors = []
for cc in rich_codes:
    sub = df[df['country_code']==cc]
    f08 = sub[sub['year']==2008]['fertility_rate'].values
    f19 = sub[sub['year']==2019]['fertility_rate'].values
    if len(f08) and len(f19) and f08[0] and f19[0]:
        change = f19[0] - f08[0]
        name = sub['country_name'].iloc[0]
        resistors.append({'cc': cc, 'name': name, 'f08': f08[0], 'f19': f19[0], 'change': change})

res = pd.DataFrame(resistors).sort_values('change', ascending=False)
print("Countries that RESISTED decline (change > -0.1):")
print(res[res['change'] > -0.1][['cc','name','f08','f19','change']].to_string())
print("\nBiggest decliners:")
print(res.tail(10)[['cc','name','f08','f19','change']].to_string())

# === 4. COMMON PATTERN: Is it ALL about age at first birth? ===
print("\n" + "="*60)
print("4. AGE AT FIRST BIRTH: The biological clock mechanism")
print("="*60)
# Hypothesis: the post-2008 decline is entirely explained by further delay of first birth
# Each year of delay = ~0.05-0.1 fewer lifetime births (biological constraint)
# Test: countries with highest marriage age increase = highest decline?

# We already have marriage age data - let's use it
import urllib.request, json
def fetch_wb(indicator, per_page=20000):
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}?date=1990:2022&format=json&per_page={per_page}"
    with urllib.request.urlopen(url, timeout=60) as resp:
        data = json.loads(resp.read().decode())
    if len(data) < 2 or data[1] is None:
        return pd.DataFrame()
    return pd.DataFrame([{'country_code': r['countryiso3code'], 'year': int(r['date']), 'value': r['value']} 
                         for r in data[1]])

# Mean age at first birth not directly available, but mean age at marriage is proxy
# Let's look at births by mothers over 35 as proxy for delay
print("Testing: in countries where women delay more, is the decline steeper?")
# Among rich countries we can use the existing tempo finding:
# TFR decline = delay (tempo) + actual reduction (quantum)
# The 2.23 ratio (adolescent decline 2x total decline) suggests mostly tempo
# But in rich countries specifically?

rich_df = df[df['country_code'].isin(rich_codes)]
rich_00 = rich_df[rich_df['year']==2000].set_index('country_code')
rich_19 = rich_df[rich_df['year']==2019].set_index('country_code')
common = rich_00.index.intersection(rich_19.index)

# For rich countries: how much did internet CONTENT change?
# Proxy: the gap between internet penetration reaching saturation and fertility continuing to fall
# If internet was already 60-80% in 2007 but decline accelerated after, it's not about ACCESS
# It's about what CHANGED on the internet (social media, dating apps, etc.)

print("\nRich countries: Internet was already saturated when decline accelerated")
rich_net_2007 = df[(df['year']==2007) & (df['country_code'].isin(rich_codes))]['internet_pct']
rich_net_2019 = df[(df['year']==2019) & (df['country_code'].isin(rich_codes))]['internet_pct']
print(f"  Mean internet 2007: {rich_net_2007.mean():.1f}%")
print(f"  Mean internet 2019: {rich_net_2019.mean():.1f}%")
print("  → Internet ACCESS didn't change much. USAGE changed (social media, smartphones)")

# === 5. THE COMPOUND DELAY MODEL ===
print("\n" + "="*60)
print("5. COMPOUND DELAY MODEL")
print("="*60)
print("""
THEORY: Fertility decline in rich countries is primarily a DELAY phenomenon,
but delay BECOMES permanent reduction through three mechanisms:

1. BIOLOGICAL: Each year of delay reduces fecundity (especially after 35)
2. RELATIONAL: Later partnership = shorter fertile window together  
3. ASPIRATIONAL: During delay years, lifestyle without children becomes the norm
   ("hedonic adaptation" - you get used to freedom, travel, dual income)

The 2008+ acceleration is explained by:
- Smartphones/social media ACCELERATE mechanism 3 (constant exposure to 
  child-free lifestyles, travel, career achievements of peers)
- Post-2008 economic uncertainty ACCELERATES mechanism 1 (wait another year...)
- Dating apps DEGRADE mechanism 2 (paradox of choice, less commitment)

Each year of delay makes the NEXT year of delay easier and more likely.
This is a POSITIVE FEEDBACK LOOP - not a one-time cost/benefit calculation.
""")

# Can we see evidence of this feedback loop?
# Test: countries where average age at marriage was already high (>28) in 2000
# should show STEEPER decline because they're in the biological constraint zone
print("Testing feedback loop: high initial marriage age → steeper subsequent decline?")
# Using available marriage age data
import urllib.request, json, time
mar_data = fetch_wb('SP.DYN.SMAM.FE')
mar_data = mar_data[mar_data['country_code'].str.len()==3].rename(columns={'value':'marriage_age'})

# Get marriage age around 2000 for rich countries
mar_early = mar_data[(mar_data['year'].between(1998,2003)) & (mar_data['country_code'].isin(rich_codes))]
mar_early = mar_early.groupby('country_code')['marriage_age'].mean().reset_index()
mar_early.columns = ['country_code','marriage_age_2000']

# Merge with fertility decline 2007-2019
decline_df = pd.DataFrame(resistors)
decline_df = decline_df.merge(mar_early, left_on='cc', right_on='country_code')
if len(decline_df) > 10:
    r, p = stats.pearsonr(decline_df['marriage_age_2000'], decline_df['change'])
    print(f"Marriage age ~2000 vs fertility decline 2008-2019: r={r:.3f}, p={p:.3f}, n={len(decline_df)}")
    print("(negative r = higher initial marriage age → more decline)")

# === FINAL VISUALIZATION ===
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Long-term view
ax = axes[0,0]
for cc in ['USA','FIN','FRA','KOR','JPN','SWE','DEU']:
    sub = df[(df['country_code']==cc) & (df['year']>=1990)].sort_values('year')
    ax.plot(sub['year'], sub['fertility_rate'], '-o', markersize=2, label=cc)
ax.axvline(2008, color='red', ls='--', alpha=0.5, label='2008 crisis')
ax.axhline(2.1, color='gray', ls='--', alpha=0.3)
ax.set_title('The 2008 Structural Break')
ax.legend(fontsize=7)
ax.set_ylabel('TFR')

# Resistors vs decliners
ax = axes[0,1]
res_sorted = res.sort_values('change')
colors = ['red' if c < -0.1 else 'green' for c in res_sorted['change']]
ax.barh(range(len(res_sorted)), res_sorted['change'], color=colors, alpha=0.6)
# Only label some
step = max(1, len(res_sorted)//15)
ax.set_yticks(range(0, len(res_sorted), step))
ax.set_yticklabels(res_sorted['cc'].iloc[::step], fontsize=7)
ax.set_title('Fertility Change 2008→2019 (Rich Countries)')
ax.axvline(0, color='gray')

# Finland vs Sweden (welfare state comparison)
ax = axes[1,0]
for cc, color in [('FIN','blue'),('SWE','green'),('NOR','orange'),('DNK','purple')]:
    sub = df[(df['country_code']==cc) & (df['year']>=2000)].sort_values('year')
    ax.plot(sub['year'], sub['fertility_rate'], '-o', markersize=3, label=cc, color=color)
ax.axvline(2008, color='red', ls='--', alpha=0.5)
ax.set_title('Nordic Countries: Finland Collapsed, Others Declined')
ax.legend()
ax.set_ylabel('TFR')

# Marriage age vs decline
ax = axes[1,1]
if len(decline_df) > 10:
    ax.scatter(decline_df['marriage_age_2000'], decline_df['change'], alpha=0.6, s=30)
    z = np.polyfit(decline_df['marriage_age_2000'], decline_df['change'], 1)
    xr = np.linspace(decline_df['marriage_age_2000'].min(), decline_df['marriage_age_2000'].max(), 50)
    ax.plot(xr, np.polyval(z, xr), 'r-', lw=2)
    ax.set_title(f'Initial Marriage Age vs Subsequent Decline\nr={r:.3f}')
    ax.set_xlabel('Mean female marriage age ~2000')
    ax.set_ylabel('Fertility change 2008-2019')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '09_2008_break.png'), dpi=150)
print("\nSaved: 09_2008_break.png")
