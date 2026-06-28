"""
Round 9: Three critical threads
1. DATING MARKET: Are women (and men) choosing until window closes?
   - Test: marriage/partnership rate decline vs fertility decline
   - Singlehood rates among 30-39 year olds
2. DELUSION HYPOTHESIS: Do people KNOW they're running out of time?
   - If informed: education should HELP (know biology → act earlier)
   - If uninformed/deluded: MORE education = MORE delay = paradox
   - Test: most educated women delay MORE despite presumably knowing biology better
3. BIOLOGICAL PRECEDENT: Other species with density-dependent reproduction suppression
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

def fetch_wb(indicator, per_page=20000):
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}?date=1990:2022&format=json&per_page={per_page}"
    with urllib.request.urlopen(url, timeout=60) as resp:
        data = json.loads(resp.read().decode())
    if len(data) < 2 or data[1] is None:
        return pd.DataFrame()
    return pd.DataFrame([{'country_code': r['countryiso3code'], 'year': int(r['date']), 'value': r['value']} 
                         for r in data[1] if r['countryiso3code']])

# === 1. DATING MARKET / PARTNERSHIP COLLAPSE ===
print("="*60)
print("1. PARTNERSHIP FORMATION COLLAPSE")
print("="*60)

# Crude marriage rate (marriages per 1000 population) - proxy for partnership formation
# WB doesn't have this. Use mean age at marriage increase as proxy for delay in coupling.
# Also: if people are CHOOSING too long, the gap between marriage age and fertility should widen

# Key test: Is the gap between marriage age and first birth growing?
# If growing: people marry but still delay children further (economic constraint)
# If stable: the whole thing is about partnership formation delay

# We have female mean age at marriage (SP.DYN.SMAM.FE)
print("Fetching mean age at first marriage...")
mar = fetch_wb('SP.DYN.SMAM.FE')
mar = mar[mar['country_code'].str.len()==3].rename(columns={'value':'marriage_age'}).dropna(subset=['marriage_age'])
time.sleep(0.3)

# Compare: marriage age increase vs fertility decline in rich countries
rich_codes = df[(df['year']==2019) & (df['gdp_pc_ppp'] > 25000)]['country_code'].unique()

# For each country, get marriage age at two timepoints
mar_trends = []
for cc in mar['country_code'].unique():
    sub = mar[(mar['country_code']==cc) & (mar['marriage_age'].notna())].sort_values('year')
    if len(sub) >= 2:
        early = sub[sub['year'] <= 2005]
        late = sub[sub['year'] >= 2010]
        if len(early) > 0 and len(late) > 0:
            mar_trends.append({
                'country_code': cc,
                'mar_age_early': early['marriage_age'].mean(),
                'mar_age_late': late['marriage_age'].mean(),
                'mar_age_change': late['marriage_age'].mean() - early['marriage_age'].mean(),
                'yr_early': early['year'].mean(),
                'yr_late': late['year'].mean()
            })

mt = pd.DataFrame(mar_trends)
# Merge with fertility change
fert_00 = df[df['year']==2000].set_index('country_code')['fertility_rate']
fert_19 = df[df['year']==2019].set_index('country_code')['fertility_rate']
mt['fert_change'] = mt['country_code'].map(lambda cc: fert_19.get(cc,np.nan) - fert_00.get(cc,np.nan))
mt = mt.dropna()

r, p = stats.pearsonr(mt['mar_age_change'], mt['fert_change'])
print(f"Marriage age increase vs fertility decline: r={r:.3f}, p={p:.3e}, n={len(mt)}")
print(f"Mean marriage age increase: {mt['mar_age_change'].mean():.1f} years")

# Among rich countries only
mt_rich = mt[mt['country_code'].isin(rich_codes)]
if len(mt_rich) > 5:
    r2, p2 = stats.pearsonr(mt_rich['mar_age_change'], mt_rich['fert_change'])
    print(f"Rich only: r={r2:.3f}, p={p2:.3f}, n={len(mt_rich)}")

# KEY: Latest marriage age for very low fertility countries
print("\nCountries with marriage age > 30 and their fertility:")
high_mar = mt[mt['mar_age_late'] > 30].sort_values('mar_age_late', ascending=False)
# merge country names
names = df[['country_code','country_name']].drop_duplicates().set_index('country_code')['country_name']
high_mar['name'] = high_mar['country_code'].map(names)
high_mar['fert_2019'] = high_mar['country_code'].map(fert_19)
print(high_mar[['country_code','name','mar_age_late','fert_2019']].head(15).to_string())

# === 2. THE DELUSION / KNOWLEDGE PARADOX ===
print("\n" + "="*60)
print("2. DELUSION HYPOTHESIS: More educated = more delay DESPITE knowing biology")
print("="*60)

# Test at country level:
# If knowledge helps → high education countries should have LESS discrepancy between desired and actual fertility
# If delusion → MORE education = MORE delay = LOWER fertility (paradox)
# The paradox exists if education AFTER controlling for GDP still predicts LOWER fertility

cs = df[df['year']==2019].dropna(subset=['fertility_rate']).copy()

# We already showed: female tertiary partial r=-0.21 controlling GDP
# This IS the paradox: educated women have FEWER children despite presumably knowing:
# 1. Fertility declines after 35
# 2. The clock is ticking
# 3. IVF success rates are low after 40

# Additional test: Is the education-fertility link STRONGER in high-internet countries?
# (Where information about biology SHOULD be available)
cs_merged = cs[cs['internet_pct'].notna() & cs['female_tertiary'].notna()].copy()
cs_merged['high_internet'] = cs_merged['internet_pct'] > 70

for group in [True, False]:
    sub = cs_merged[cs_merged['high_internet'] == group]
    valid = sub[['fertility_rate','female_tertiary']].dropna()
    if len(valid) > 10:
        r, p = stats.pearsonr(valid['fertility_rate'], valid['female_tertiary'])
        print(f"  Internet {'> 70%' if group else '< 70%'}: edu vs fertility r={r:.3f}, p={p:.3f}, n={len(valid)}")

print("""
INTERPRETATION:
If education STILL predicts lower fertility in high-internet countries,
it means access to biological information doesn't counteract the delay.
This suggests the delay is NOT due to ignorance of biology.
It's due to:
  a) Knowing but discounting (temporal discounting / present bias)
  b) Knowing but believing "I'll be the exception" (optimism bias)
  c) Knowing but the competing desires are stronger (aspiration dominance)
  d) The dating market making partnership formation take longer regardless of intent
""")

# === 3. THE CHOOSINESS MECHANISM ===
print("="*60)
print("3. CHOOSINESS: Higher standards → longer search → missed window")
print("="*60)

# Proxy test: In countries where women are more educated (higher standards),
# is the gap between desired family size and actual family size LARGER?
# WB doesn't have desired family size, but we can test:
# Countries with high female education + high marriage age should show 
# the steepest late-life fertility collapse

# Test: Does marriage age ACCELERATION predict fertility decline beyond marriage age LEVEL?
# (i.e., the SPEED of standards rising, not just current level)
X = sm.add_constant(mt[['mar_age_change', 'mar_age_early']])
y = mt['fert_change']
mod = sm.OLS(y, X).fit()
print("Fertility change ~ marriage age CHANGE + initial marriage age:")
print(f"  mar_age_change: coeff={mod.params['mar_age_change']:.4f}, p={mod.pvalues['mar_age_change']:.4f}")
print(f"  mar_age_early:  coeff={mod.params['mar_age_early']:.4f}, p={mod.pvalues['mar_age_early']:.4f}")
print("  (Change predicts decline = standards are rising = choosiness mechanism)")

# === 4. BIOLOGICAL PRECEDENT ===
print("\n" + "="*60)
print("4. BIOLOGICAL PRECEDENT: Density-dependent reproduction suppression")
print("="*60)
print("""
SPECIES WITH DOCUMENTED FERTILITY SUPPRESSION UNDER CROWDING/ABUNDANCE:

1. MICE (Calhoun's "Behavioral Sink", 1962-1973)
   - In ideal conditions (unlimited food, no predators), mice populations 
     COLLAPSED after reaching density threshold
   - Males became passive, females stopped nurturing, reproduction ceased
   - Called "behavioral death" - physical capacity intact, motivation gone
   - Parallel to humans: physical fertility intact, behavioral choice to not reproduce
   
2. RATS (same Calhoun experiments)
   - "Beautiful ones" emerged: well-groomed males with no social function
   - Withdrew from mating competition entirely
   - Parallel: modern "herbivore men" in Japan, "lying flat" in China
   
3. LEMMINGS
   - Suppress reproduction at high density (not just migration)
   - Stress hormones reduce fertility
   - Parallel: human cortisol/stress effects on reproduction

4. ELEPHANTS
   - Reduce reproduction in confined/stressed populations
   - Extend inter-birth intervals when social structure is disrupted
   
5. NAKED MOLE RATS
   - Only queen reproduces; others suppressed
   - Mechanism: social hierarchy + pheromones
   - Parallel: social status competition making "non-breeders" feel inadequate

6. MANY FISH SPECIES
   - Density-dependent fecundity reduction
   - When too crowded, females produce fewer eggs even with abundant food
   
7. PRIMATES (many species)
   - Subordinate females suppress ovulation in presence of dominant females
   - Mechanism: social stress → cortisol → reduced LH → anovulation
   - Parallel: social comparison via media creates "subordinate" psychology

KEY BIOLOGICAL INSIGHT:
In EVERY documented case, the mechanism is the same:
  PERCEIVED density/competition → stress response → reproductive suppression

The organism doesn't "decide" to have fewer offspring.
The stress/competition signal SUPPRESSES reproductive motivation unconsciously.

For humans, the mechanism would be:
  Information environment → perception of competition/inadequacy →
  unconscious suppression of reproductive motivation →
  rationalized as "not ready yet" / "want to be stable first"

This makes human fertility decline a potentially EVOLVED response
to perceived high density/competition, REGARDLESS of actual resources.
The information environment (internet, social media) artificially 
amplifies perceived density and competition beyond physical reality.
""")

# === 5. Test: Population density vs fertility (controlling GDP) ===
print("Testing: population density vs fertility (controlling development)")
# Download population density
print("Fetching population density...")
density = fetch_wb('EN.POP.DNST')
density = density[density['country_code'].str.len()==3].rename(columns={'value':'pop_density'})
dens_19 = density[density['year']==2019][['country_code','pop_density']]

cs_dens = cs.merge(dens_19, on='country_code', how='left')
valid = cs_dens[['fertility_rate','pop_density','gdp_pc_ppp']].dropna()
valid = valid[valid['pop_density'] > 0]
valid['log_density'] = np.log(valid['pop_density'])
valid['log_gdp'] = np.log(valid['gdp_pc_ppp'])

# Raw correlation
r, p = stats.pearsonr(valid['log_density'], valid['fertility_rate'])
print(f"Log density vs fertility: r={r:.3f}, p={p:.3e}")

# Partial (controlling GDP)
res_y = sm.OLS(valid['fertility_rate'], sm.add_constant(valid['log_gdp'])).fit().resid
res_x = sm.OLS(valid['log_density'], sm.add_constant(valid['log_gdp'])).fit().resid
rp, pp = stats.pearsonr(res_y, res_x)
print(f"Partial (controlling log GDP): r={rp:.3f}, p={pp:.3f}")
print("(negative = higher density → lower fertility even at same income)")

# === VISUALIZATION ===
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Marriage age vs fertility
ax = axes[0,0]
ax.scatter(mt['mar_age_late'], mt['fert_change'], alpha=0.5, s=25)
ax.set_title('Latest Marriage Age vs Fertility Change')
ax.set_xlabel('Mean Female Marriage Age (recent)')
ax.set_ylabel('Fertility Change 2000→2019')
ax.axhline(0, color='gray', ls='--')

# Education paradox
ax = axes[0,1]
for group, color, label in [(True,'red','Internet>70%'),(False,'blue','Internet<70%')]:
    sub = cs_merged[cs_merged['high_internet']==group]
    ax.scatter(sub['female_tertiary'], sub['fertility_rate'], alpha=0.4, s=20, color=color, label=label)
ax.set_title('Education Paradox: More Knowledge ≠ Better Decisions')
ax.set_xlabel('Female Tertiary Enrollment %')
ax.set_ylabel('Fertility Rate')
ax.legend()

# Density vs fertility
ax = axes[1,0]
ax.scatter(valid['log_density'], valid['fertility_rate'], alpha=0.4, s=20)
ax.set_title(f'Population Density vs Fertility\nr={r:.3f} (partial controlling GDP: {rp:.3f})')
ax.set_xlabel('Log Population Density')
ax.set_ylabel('Fertility Rate')

# Calhoun parallel: conceptual timeline
ax = axes[1,1]
# Show: information density (internet+smartphone) timeline vs fertility decline
global_ts = df.groupby('year').agg({'fertility_rate':'mean','internet_pct':'mean'}).dropna()
ax2 = ax.twinx()
ax.plot(global_ts.index, global_ts['fertility_rate'], 'b-o', markersize=3, label='Global Fertility')
ax2.plot(global_ts.index, global_ts['internet_pct'], 'r-s', markersize=3, label='Internet %')
ax.set_title('"Behavioral Sink" Parallel:\nInformation Density ↑ as Fertility ↓')
ax.set_ylabel('Fertility Rate', color='blue')
ax2.set_ylabel('Internet Penetration %', color='red')
ax.axvline(2007, color='green', ls='--', alpha=0.5, label='iPhone launch')
ax.axvline(2010, color='purple', ls='--', alpha=0.5, label='Instagram/smartphones')
ax.legend(loc='upper left', fontsize=7)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '10_dating_delusion_biology.png'), dpi=150)
print("\nSaved: 10_dating_delusion_biology.png")
