"""
Round 4: Deeper mechanisms
- Aspiration gap theory: relative deprivation drives fertility decline
- Female education timing effects
- Demographic transition speed vs internet adoption speed
- Regional deep-dives: East Asia collapse, Sub-Saharan persistence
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

# === 1. ASPIRATION GAP: inequality as driver ===
# Hypothesis: It's not absolute income but the GAP between aspirations and reality
# Proxy: countries where GDP grew but inequality is high -> people FEEL poorer relative to visible rich
# Also: rapid urbanization exposes rural-to-urban migrants to consumption norms they can't afford

print("=== ASPIRATION GAP / RELATIVE DEPRIVATION ===")
# Countries that urbanized fast but didn't get proportionally richer
d00 = df[df['year']==2000].set_index('country_code')
d19 = df[df['year']==2019].set_index('country_code')
common = d00.index.intersection(d19.index)

ch = pd.DataFrame({
    'fert_change': d19.loc[common,'fertility_rate'] - d00.loc[common,'fertility_rate'],
    'urban_change': d19.loc[common,'urban_pct'] - d00.loc[common,'urban_pct'],
    'gdp_change_pct': (d19.loc[common,'gdp_pc_ppp'] - d00.loc[common,'gdp_pc_ppp'])/d00.loc[common,'gdp_pc_ppp']*100,
    'internet_change': d19.loc[common,'internet_pct'] - d00.loc[common,'internet_pct'],
    'initial_fert': d00.loc[common,'fertility_rate'],
    'initial_gdp': d00.loc[common,'gdp_pc_ppp'],
    'country_name': d19.loc[common,'country_name'],
}).dropna()

# Urbanization effect on fertility controlling for GDP growth
X = sm.add_constant(ch[['urban_change','gdp_change_pct','initial_fert']])
mod = sm.OLS(ch['fert_change'], X).fit()
print("Fertility change ~ urbanization + GDP growth + initial fertility:")
print(f"  urban_change:  coeff={mod.params['urban_change']:.4f}, p={mod.pvalues['urban_change']:.4f}")
print(f"  gdp_change:    coeff={mod.params['gdp_change_pct']:.4f}, p={mod.pvalues['gdp_change_pct']:.4f}")
print(f"  initial_fert:  coeff={mod.params['initial_fert']:.4f}, p={mod.pvalues['initial_fert']:.4f}")

# === 2. SPEED OF INTERNET ADOPTION vs SPEED OF FERTILITY DECLINE ===
print("\n=== TEMPO: Speed of change matters ===")
# Hypothesis: RAPID exposure to modern lifestyles (fast internet adoption) 
# causes faster fertility decline than gradual exposure

# Calculate speed of internet adoption (years to go from 10% to 60%)
speeds = {}
for cc in df['country_code'].unique():
    sub = df[df['country_code']==cc].sort_values('year')
    sub_net = sub[sub['internet_pct'].notna()]
    cross10 = sub_net[sub_net['internet_pct'] >= 10]
    cross60 = sub_net[sub_net['internet_pct'] >= 60]
    if len(cross10) > 0 and len(cross60) > 0:
        yr10 = cross10.iloc[0]['year']
        yr60 = cross60.iloc[0]['year']
        if yr60 > yr10:
            # fertility at yr10 and yr60
            f10 = sub[sub['year']==yr10]['fertility_rate'].values
            f60 = sub[sub['year']==yr60]['fertility_rate'].values
            if len(f10) and len(f60) and f10[0] and f60[0]:
                speeds[cc] = {
                    'internet_speed_yrs': yr60 - yr10,
                    'fert_at_10': f10[0], 'fert_at_60': f60[0],
                    'fert_decline': f60[0] - f10[0],
                    'fert_decline_rate': (f60[0] - f10[0]) / (yr60 - yr10),
                }

speed_df = pd.DataFrame.from_dict(speeds, orient='index')
print(f"Countries with internet 10%->60% transition: {len(speed_df)}")
r, p = stats.pearsonr(speed_df['internet_speed_yrs'], speed_df['fert_decline_rate'])
print(f"Internet adoption speed vs fertility decline rate: r={r:.3f}, p={p:.3f}")
print(f"Faster internet adopters (< median years):")
med = speed_df['internet_speed_yrs'].median()
fast = speed_df[speed_df['internet_speed_yrs'] <= med]
slow = speed_df[speed_df['internet_speed_yrs'] > med]
print(f"  Fast adopters ({len(fast)}): mean fert decline/yr = {fast['fert_decline_rate'].mean():.4f}")
print(f"  Slow adopters ({len(slow)}): mean fert decline/yr = {slow['fert_decline_rate'].mean():.4f}")
t, tp = stats.ttest_ind(fast['fert_decline_rate'], slow['fert_decline_rate'])
print(f"  t-test: t={t:.3f}, p={tp:.4f}")

# === 3. EAST ASIA DEEP DIVE ===
print("\n=== EAST ASIA: Ultra-low fertility analysis ===")
ea_codes = ['KOR','JPN','CHN','SGP','HKG','TWN','THA','VNM','MYS']
# TWN might not be in WB data
ea = df[df['country_code'].isin(ea_codes)].copy()
ea_19 = ea[ea['year']==2019]
print("East Asia 2019 fertility rates:")
print(ea_19[['country_code','country_name','fertility_rate','internet_pct','urban_pct','female_labor']].to_string())

# Time series for East Asia
print("\nEast Asia fertility time series:")
for cc in ['KOR','JPN','CHN','SGP','THA']:
    sub = df[(df['country_code']==cc) & (df['year'].isin([1990,2000,2010,2019]))]
    vals = sub.set_index('year')['fertility_rate'].to_dict()
    print(f"  {cc}: {vals}")

# === 4. SUB-SAHARAN AFRICA: What keeps fertility high? ===
print("\n=== SUB-SAHARAN AFRICA: High fertility persistence ===")
ssa_codes = ['NGA','ETH','COD','TZA','KEN','UGA','GHA','MOZ','MDG','NER','MLI','BFA']
ssa = df[df['country_code'].isin(ssa_codes)]
ssa_19 = ssa[ssa['year']==2019]
print("SSA 2019:")
print(ssa_19[['country_code','country_name','fertility_rate','internet_pct','urban_pct','female_labor']].to_string())

# Within SSA: what differentiates lower-fertility from higher-fertility countries?
ssa_all = df[df['year']==2019].copy()
# Rough SSA identification: fertility > 3 and GDP < 10000
ssa_like = ssa_all[(ssa_all['fertility_rate'] > 3.5) & (ssa_all['gdp_pc_ppp'] < 10000)].copy()
ssa_lower = ssa_all[(ssa_all['fertility_rate'].between(2, 3.5)) & (ssa_all['gdp_pc_ppp'] < 10000)].copy()
print(f"\nHigh-fert poor countries (n={len(ssa_like)}) vs moderate-fert poor (n={len(ssa_lower)}):")
for col in ['urban_pct','internet_pct','female_labor','female_life_exp']:
    m1 = ssa_like[col].mean()
    m2 = ssa_lower[col].mean()
    t, p = stats.ttest_ind(ssa_like[col].dropna(), ssa_lower[col].dropna())
    sig = "***" if p<0.001 else "**" if p<0.01 else "*" if p<0.05 else ""
    print(f"  {col:20s}: high_fert={m1:.1f}, mod_fert={m2:.1f}, diff={m2-m1:+.1f} {sig}")

# === 5. MULTIPLE REGRESSION: Full model with interactions ===
print("\n=== FULL MODEL WITH INTERACTION: internet * initial_fertility ===")
ch['internet_x_initfert'] = ch['internet_change'] * ch['initial_fert']
X = sm.add_constant(ch[['urban_change','internet_change','gdp_change_pct','initial_fert','internet_x_initfert']])
mod = sm.OLS(ch['fert_change'], X).fit()
print(mod.summary())

# === VISUALIZATIONS ===
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# East Asia time series
ax = axes[0,0]
for cc in ['KOR','JPN','CHN','SGP','THA']:
    sub = df[(df['country_code']==cc) & (df['year']>=1990)].sort_values('year')
    ax.plot(sub['year'], sub['fertility_rate'], '-o', markersize=3, label=cc)
ax.axhline(2.1, color='red', ls='--', alpha=0.5, label='Replacement')
ax.set_title('East Asia Fertility Collapse')
ax.set_xlabel('Year')
ax.set_ylabel('Fertility Rate')
ax.legend()

# Internet speed vs fertility decline
ax = axes[0,1]
ax.scatter(speed_df['internet_speed_yrs'], speed_df['fert_decline_rate'], alpha=0.5)
ax.set_title(f'Internet Adoption Speed vs Fertility Decline Rate\nr={r:.3f}')
ax.set_xlabel('Years from 10% to 60% internet')
ax.set_ylabel('Fertility decline per year')
ax.axhline(0, color='gray', ls='--')

# Urbanization vs fertility change (controlling regression to mean)
ax = axes[1,0]
ax.scatter(ch['urban_change'], ch['fert_change'], alpha=0.4, s=20)
ax.set_title('Urbanization vs Fertility Change (2000-2019)')
ax.set_xlabel('Urban % change')
ax.set_ylabel('Fertility change')
z = np.polyfit(ch['urban_change'], ch['fert_change'], 1)
xr = np.linspace(ch['urban_change'].min(), ch['urban_change'].max(), 100)
ax.plot(xr, np.polyval(z, xr), 'r-', lw=2)

# SSA vs East Asia comparison
ax = axes[1,1]
regions = {'East Asia': ea_codes[:5], 'Sub-Saharan': ssa_codes[:6]}
for label, codes in regions.items():
    for cc in codes:
        sub = df[(df['country_code']==cc) & (df['year']>=1990)].sort_values('year')
        ax.plot(sub['year'], sub['fertility_rate'], alpha=0.5, 
                color='blue' if label=='East Asia' else 'orange')
ax.set_title('East Asia (blue) vs Sub-Saharan Africa (orange)')
ax.set_xlabel('Year')
ax.set_ylabel('Fertility Rate')
ax.axhline(2.1, color='red', ls='--', alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '05_round4_mechanisms.png'), dpi=150)
print("\nSaved: 05_round4_mechanisms.png")
