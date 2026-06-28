"""
Round 7: The 2010s mystery in rich countries.
What's driving continued decline among already-developed nations?
Hypotheses:
- Smartphone/social media → time displacement, dopamine competition
- Housing affordability crisis (post-2008)
- Gig economy / precarity → perceived instability
- Social norm cascade → childlessness becoming normal/aspirational
- Dating market disruption → fewer partnerships forming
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
FIGS = "/home/salomounp/private/AI/science/birthrate/report/figures"
df = pd.read_csv(DATA)

# Rich country panel (GDP>25k consistently)
rich_codes = df[(df['year']==2010) & (df['gdp_pc_ppp'] > 25000)]['country_code'].unique()
rich = df[df['country_code'].isin(rich_codes)].copy()
print(f"Rich country panel: {len(rich_codes)} countries")

# === 1. THE 2007-2008 BREAK POINT ===
print("="*60)
print("1. WAS 2007-2008 FINANCIAL CRISIS A STRUCTURAL BREAK?")
print("="*60)

# Even intervals: 2000-2010 vs 2010-2020
pre = rich[(rich['year']>=2000) & (rich['year']<=2010)].groupby('year')['fertility_rate'].mean()
post = rich[(rich['year']>=2010) & (rich['year']<=2020)].groupby('year')['fertility_rate'].mean()

if len(pre) > 2 and len(post) > 2:
    slope_pre, _, r_pre, p_pre, _ = stats.linregress(pre.index, pre.values)
    slope_post, _, r_post, p_post, _ = stats.linregress(post.index, post.values)
    print(f"Pre-crisis trend (2002-2007): slope={slope_pre:.4f}/yr, p={p_pre:.4f}")
    print(f"Post-crisis trend (2010-2019): slope={slope_post:.4f}/yr, p={p_post:.4f}")
    print(f"Pre: {'rising' if slope_pre>0 else 'falling'}, Post: {'rising' if slope_post>0 else 'falling'}")

# === 2. COUNTRY-LEVEL PATTERNS IN RICH WORLD ===
print("\n" + "="*60)
print("2. RICH COUNTRY INDIVIDUAL TRAJECTORIES")
print("="*60)

# For each rich country: fertility in 2007 (peak?) vs 2019
rich_compare = []
for cc in rich_codes:
    sub = df[df['country_code']==cc]
    f10 = sub[sub['year']==2010]['fertility_rate'].values
    f20 = sub[sub['year']==2020]['fertility_rate'].values
    f00 = sub[sub['year']==2000]['fertility_rate'].values
    name = sub['country_name'].iloc[0]
    if len(f10) and len(f20) and len(f00) and f10[0] and f20[0]:
        rich_compare.append({
            'cc': cc, 'name': name,
            'fert_2000': f00[0], 'fert_2010': f10[0], 'fert_2020': f20[0],
            'change_00_10': f10[0] - f00[0],
            'change_10_20': f20[0] - f10[0],
        })

rc = pd.DataFrame(rich_compare)
print("Rich countries: 2000 → 2010 → 2020")
rc_sorted = rc.sort_values('change_10_20')
print(rc_sorted[['cc','name','fert_2000','fert_2010','fert_2020','change_00_10','change_10_20']].head(20).to_string())

print(f"\n2000-2010: mean change = {rc['change_00_10'].mean():.4f}")
print(f"2010-2020: mean change = {rc['change_10_20'].mean():.4f}")
print(f"Countries rising 2000-2010: {(rc['change_00_10']>0).sum()}/{len(rc)}")
print(f"Countries declining 2010-2020: {(rc['change_10_20']<0).sum()}/{len(rc)}")

# === 3. SMARTPHONE ERA: mobile internet as proxy ===
print("\n" + "="*60)
print("3. MOBILE/SMARTPHONE PENETRATION CORRELATION")
print("="*60)

# Mobile subscriptions went from ~100/100 in 2010 to 120+/100 by 2019 (saturation)
# Better proxy: internet growth in the smartphone era
# For rich countries, internet was already high by 2010. So the NATURE of internet use changed (mobile, social media)
# We can test: countries that had LESS internet in 2010 (late adopters among rich) show different pattern

rich_panel = rich[rich['year'].between(2010,2019)].copy()
# Within-rich-country variation: does higher mobile correlate with lower fertility year-to-year?
for cc in ['USA','GBR','JPN','KOR','DEU','FRA','SWE']:
    sub = rich_panel[rich_panel['country_code']==cc][['year','fertility_rate','mobile_per100']].dropna()
    if len(sub) > 5:
        r, p = stats.pearsonr(sub['mobile_per100'], sub['fertility_rate'])
        print(f"  {cc}: mobile vs fertility (2010-2019) r={r:.3f}, p={p:.3f}")

# === 4. THE NORM CASCADE HYPOTHESIS ===
print("\n" + "="*60)
print("4. NORM CASCADE: Does reaching a threshold trigger faster decline?")
print("="*60)

# Hypothesis: once a country crosses ~1.5, it signals "childlessness is OK" 
# and decline accelerates further (social proof)
# Test: rate of decline before vs after crossing 1.5

cross_15 = []
for cc in rich_codes:
    sub = df[(df['country_code']==cc)].sort_values('year')
    fert = sub.set_index('year')['fertility_rate'].dropna()
    below = fert[fert < 1.5]
    if len(below) > 0:
        yr_cross = below.index[0]
        # Rate before crossing (5 years)
        before = fert[(fert.index >= yr_cross-5) & (fert.index < yr_cross)]
        after = fert[(fert.index > yr_cross) & (fert.index <= yr_cross+5)]
        if len(before) > 2 and len(after) > 2:
            rate_before = (before.iloc[-1] - before.iloc[0]) / (before.index[-1] - before.index[0])
            rate_after = (after.iloc[-1] - after.iloc[0]) / (after.index[-1] - after.index[0])
            cross_15.append({'cc': cc, 'yr_cross': yr_cross, 
                           'rate_before': rate_before, 'rate_after': rate_after})

c15 = pd.DataFrame(cross_15)
if len(c15) > 5:
    print(f"Countries that crossed 1.5: {len(c15)}")
    print(f"Mean decline rate BEFORE crossing 1.5: {c15['rate_before'].mean():.4f}/yr")
    print(f"Mean decline rate AFTER crossing 1.5: {c15['rate_after'].mean():.4f}/yr")
    t, p = stats.ttest_rel(c15['rate_before'], c15['rate_after'])
    print(f"Paired t-test: t={t:.3f}, p={p:.4f}")
    print("(More negative after = cascade effect confirmed)")

# === 5. YOUTH UNEMPLOYMENT + PRECARITY ===
print("\n" + "="*60)
print("5. ECONOMIC PRECARITY IN RICH COUNTRIES")  
print("="*60)

# Youth unemployment in rich countries vs their fertility
rich_19 = df[(df['year']==2019) & (df['country_code'].isin(rich_codes))].copy()
valid = rich_19[['fertility_rate','youth_unemp']].dropna()
r, p = stats.pearsonr(valid['fertility_rate'], valid['youth_unemp'])
print(f"Youth unemployment vs fertility (rich, 2019): r={r:.3f}, p={p:.3f}, n={len(valid)}")

# Change in youth unemployment vs change in fertility (rich)
yu_change = []
for cc in rich_codes:
    sub = df[df['country_code']==cc]
    y10 = sub[(sub['year']==2010) & (sub['youth_unemp'].notna())]
    y19 = sub[(sub['year']==2019) & (sub['youth_unemp'].notna())]
    f10 = sub[(sub['year']==2010) & (sub['fertility_rate'].notna())]
    f19 = sub[(sub['year']==2019) & (sub['fertility_rate'].notna())]
    if len(y10) and len(y19) and len(f10) and len(f19):
        yu_change.append({
            'cc': cc,
            'yu_change': y19.iloc[0]['youth_unemp'] - y10.iloc[0]['youth_unemp'],
            'fert_change': f19.iloc[0]['fertility_rate'] - f10.iloc[0]['fertility_rate'],
        })
yuc = pd.DataFrame(yu_change)
if len(yuc) > 10:
    r, p = stats.pearsonr(yuc['yu_change'], yuc['fert_change'])
    print(f"Youth unemp CHANGE vs fertility CHANGE (rich, 2010-2019): r={r:.3f}, p={p:.3f}")

# === VISUALIZATION ===
fig, axes = plt.subplots(2, 3, figsize=(16, 10))

# Pre vs post crisis
ax = axes[0,0]
rich_yearly = rich.groupby('year')['fertility_rate'].mean()
ax.plot(rich_yearly.index, rich_yearly.values, 'b-o', markersize=4)
ax.axvline(2007, color='red', ls='--', label='2007-08 crisis')
ax.axhline(2.1, color='gray', ls='--', alpha=0.3)
ax.set_title('Rich Countries: Pre & Post Crisis Fertility')
ax.set_ylabel('Mean TFR')
ax.legend()
# Add trend lines
if len(pre) > 2 and len(post) > 2:
    ax.plot(pre.index, slope_pre * pre.index + (pre.values[0] - slope_pre*pre.index[0]), 'g-', lw=2, label='Pre trend')
    ax.plot(post.index, slope_post * post.index + (post.values[0] - slope_post*post.index[0]), 'r-', lw=2, label='Post trend')
    ax.legend(fontsize=8)

# Individual country trajectories
ax = axes[0,1]
highlight = ['USA','KOR','FRA','DEU','JPN','SWE','ESP','ITA']
for cc in highlight:
    sub = df[(df['country_code']==cc) & (df['year']>=2000)].sort_values('year')
    ax.plot(sub['year'], sub['fertility_rate'], '-', label=cc, linewidth=1.5)
ax.axhline(2.1, color='gray', ls='--', alpha=0.3)
ax.set_title('Rich Country Trajectories (2000-2022)')
ax.legend(fontsize=7, ncol=2)
ax.set_ylabel('TFR')

# Norm cascade
ax = axes[0,2]
if len(c15) > 5:
    ax.scatter(c15['rate_before'], c15['rate_after'], alpha=0.6, s=40)
    ax.plot([-0.1, 0.05], [-0.1, 0.05], 'r--', label='No change')
    ax.set_title('Decline Rate Before vs After Crossing 1.5\n(below line = cascade)')
    ax.set_xlabel('Rate before crossing 1.5')
    ax.set_ylabel('Rate after crossing 1.5')
    ax.legend()

# 2000-2010 vs 2010-2020 change
ax = axes[1,0]
ax.scatter(rc['change_00_10'], rc['change_10_20'], alpha=0.5, s=30)
ax.axhline(0, color='gray', ls='--')
ax.axvline(0, color='gray', ls='--')
ax.set_title('Rich Countries: 2000-2010 vs 2010-2020 Change')
ax.set_xlabel('Change 2000-2010')
ax.set_ylabel('Change 2010-2020')
# Label quadrants
ax.annotate('Recovery then decline', xy=(0.05, -0.2), fontsize=8, color='red')

# Youth unemployment
ax = axes[1,1]
if len(yuc) > 10:
    ax.scatter(yuc['yu_change'], yuc['fert_change'], alpha=0.5, s=30)
    ax.set_title(f'Youth Unemp Change vs Fertility Change (rich)\nr={r:.3f}')
    ax.set_xlabel('Youth unemployment change 2010-2019')
    ax.set_ylabel('Fertility change 2010-2019')
    ax.axhline(0, color='gray', ls='--')
    ax.axvline(0, color='gray', ls='--')

# Summary: fertility levels comparison
ax = axes[1,2]
groups = {
    'Nordic': ['SWE','NOR','DNK','FIN','ISL'],
    'Anglo': ['USA','GBR','AUS','CAN','NZL'],
    'East Asia': ['KOR','JPN','SGP','HKG'],
    'South EU': ['ESP','ITA','GRC','PRT'],
    'Central EU': ['DEU','AUT','CHE','POL','CZE'],
}
positions = []
labels = []
for i, (group, codes) in enumerate(groups.items()):
    vals = df[(df['year']==2019) & (df['country_code'].isin(codes))]['fertility_rate'].dropna()
    bp = ax.boxplot(vals, positions=[i], widths=0.6)
    labels.append(group)
ax.set_xticks(range(len(labels)))
ax.set_xticklabels(labels, rotation=45, fontsize=8)
ax.set_title('2019 Fertility by Cultural Group')
ax.set_ylabel('TFR')
ax.axhline(2.1, color='red', ls='--', alpha=0.3)
ax.axhline(1.5, color='orange', ls='--', alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '08_rich_country_2010s.png'), dpi=150)
print("\nSaved: 08_rich_country_2010s.png")
