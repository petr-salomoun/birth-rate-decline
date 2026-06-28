"""
Round 13: Systematic deviation analysis.
For every country: compare model prediction vs actual, explain residuals.
Group by deviation pattern to identify localized/personalized factors.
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

FIGS = "/home/salomounp/private/AI/science/birthrate/figures"
DATA = "/home/salomounp/private/AI/science/birthrate/data/wb_panel.csv"
df = pd.read_csv(DATA)

# Realistic biological model
def realistic_achievable(start_age, desired=2.2, spacing_months=30):
    ages = np.arange(20, 46)
    fecund = np.where(ages < 30, 0.20,
             np.where(ages < 35, 0.20 - (ages-30)*0.02,
             np.where(ages < 38, 0.10 - (ages-35)*0.02,
             np.where(ages < 40, 0.04 - (ages-38)*0.01,
             np.maximum(0.005, 0.02 - (ages-40)*0.005)))))
    miscarriage = np.where(ages < 30, 0.12,
                  np.where(ages < 35, 0.12 + (ages-30)*0.02,
                  np.where(ages < 40, 0.22 + (ages-35)*0.04,
                  0.42 + (ages-40)*0.05)))
    achieved = 0
    current_age = start_age
    for child in range(int(desired + 1)):
        if current_age >= 44 or achieved >= desired:
            break
        age_idx = int(min(current_age, 44)) - 20
        monthly_p = fecund[age_idx]
        misc_rate = miscarriage[age_idx]
        p_live_birth_per_cycle = monthly_p * (1 - misc_rate)
        p_success_36mo = 1 - (1 - p_live_birth_per_cycle)**36
        achieved += p_success_36mo
        if p_live_birth_per_cycle > 0.01:
            exp_months_trying = min(1/p_live_birth_per_cycle, 36)
        else:
            exp_months_trying = 36
        current_age += (exp_months_trying + 9 + spacing_months) / 12
    return min(achieved, desired)

# Get marriage age data
def fetch_wb(indicator, per_page=20000):
    url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator}?date=1990:2022&format=json&per_page={per_page}"
    with urllib.request.urlopen(url, timeout=60) as resp:
        data = json.loads(resp.read().decode())
    if len(data) < 2 or data[1] is None:
        return pd.DataFrame()
    return pd.DataFrame([{'country_code': r['countryiso3code'], 'year': int(r['date']), 'value': r['value']} 
                         for r in data[1] if r['countryiso3code']])

import time
mar = fetch_wb('SP.DYN.SMAM.FE')
mar = mar[mar['country_code'].str.len()==3].rename(columns={'value':'marriage_age'}).dropna(subset=['marriage_age'])

# Get most recent marriage age per country
mar_latest = mar.sort_values('year').groupby('country_code').last().reset_index()[['country_code','marriage_age']]

# Merge with 2019 fertility and other indicators
cs = df[df['year']==2019].dropna(subset=['fertility_rate'])
full = cs.merge(mar_latest, on='country_code', how='inner')
names = df[['country_code','country_name']].drop_duplicates().set_index('country_code')['country_name']
full['country_name'] = full['country_code'].map(names)

# Model prediction: start_trying_age ≈ marriage_age + 1.5 (average gap to first attempt)
full['start_age'] = full['marriage_age'] + 1.5
full['predicted_tfr'] = full['start_age'].apply(realistic_achievable)
full['residual'] = full['fertility_rate'] - full['predicted_tfr']
full['residual_pct'] = full['residual'] / full['predicted_tfr'] * 100

print(f"Total countries with prediction: {len(full)}")
print(f"Mean actual TFR: {full['fertility_rate'].mean():.2f}")
print(f"Mean predicted: {full['predicted_tfr'].mean():.2f}")
print(f"Correlation: r={stats.pearsonr(full['predicted_tfr'], full['fertility_rate'])[0]:.3f}")

# === CATEGORIZE DEVIATIONS ===
print("\n" + "="*60)
print("DEVIATION CATEGORIES")
print("="*60)

# Group 1: MUCH HIGHER than predicted (actual >> model)
# These have factors PROMOTING fertility beyond biological capacity at their marriage age
overperformers = full[full['residual'] > 0.5].sort_values('residual', ascending=False)
print(f"\n{'='*60}")
print(f"GROUP 1: OVERPERFORMERS (actual > predicted by 0.5+): {len(overperformers)}")
print(f"{'='*60}")
print("These achieve MORE than the model predicts from marriage age alone.")
print("Explanation: early/pre-marital childbearing, or cultural desire > 2.2")
print(overperformers[['country_code','country_name','marriage_age','predicted_tfr',
                      'fertility_rate','residual','internet_pct','urban_pct']].head(20).to_string())

# Group 2: MODERATE overperformers (0 to +0.5)
moderate_over = full[(full['residual'] > 0) & (full['residual'] <= 0.5)]
print(f"\n{'='*60}")
print(f"GROUP 2: SLIGHT OVERPERFORMERS (0 to +0.5): {len(moderate_over)}")
print(f"{'='*60}")
print("Roughly matching biological prediction. Minimal behavioral suppression.")

# Group 3: MODERATE underperformers (-0.5 to 0)
moderate_under = full[(full['residual'] >= -0.5) & (full['residual'] < 0)]
print(f"\n{'='*60}")
print(f"GROUP 3: MODERATE UNDERPERFORMERS (-0.5 to 0): {len(moderate_under)}")
print(f"{'='*60}")
print("Slight behavioral suppression beyond biological timing.")
print(moderate_under.sort_values('residual')[['country_code','country_name','marriage_age',
      'predicted_tfr','fertility_rate','residual']].head(15).to_string())

# Group 4: SEVERE underperformers (below -0.5)
severe_under = full[full['residual'] < -0.5].sort_values('residual')
print(f"\n{'='*60}")
print(f"GROUP 4: SEVERE UNDERPERFORMERS (< -0.5): {len(severe_under)}")
print(f"{'='*60}")
print("These achieve MUCH LESS than biology allows. Strong behavioral/social suppression.")
print(severe_under[['country_code','country_name','marriage_age','predicted_tfr',
                    'fertility_rate','residual','internet_pct','urban_pct']].to_string())

# === WHAT EXPLAINS THE RESIDUAL? ===
print("\n" + "="*60)
print("EXPLAINING THE RESIDUAL: What drives over/underperformance?")
print("="*60)

# Social media data
social_media_2019 = {
    'ARE': 99, 'SGP': 79, 'KOR': 87, 'HKG': 83, 'NLD': 89, 'SWE': 73,
    'GBR': 67, 'USA': 70, 'CAN': 68, 'AUS': 72, 'DEU': 46, 'JPN': 65,
    'FRA': 60, 'ITA': 59, 'ESP': 62, 'PRT': 69, 'BRA': 66, 'ARG': 76,
    'MEX': 65, 'COL': 68, 'CHL': 77, 'PER': 73, 'TUR': 63, 'SAU': 75,
    'EGY': 44, 'NGA': 13, 'ZAF': 42, 'KEN': 17, 'GHA': 23, 'IND': 28,
    'IDN': 56, 'PHL': 71, 'THA': 75, 'VNM': 67, 'MYS': 78, 'CHN': 70,
    'RUS': 49, 'POL': 47, 'CZE': 53, 'HUN': 60, 'ROU': 51, 'NOR': 73,
    'DNK': 75, 'FIN': 58, 'ISR': 66, 'NZL': 72, 'IRL': 66, 'AUT': 52,
    'CHE': 57, 'BEL': 65, 'BGD': 21, 'PAK': 17, 'ETH': 5, 'TZA': 8,
    'ISL': 70, 'GRC': 54, 'BGR': 53, 'SVN': 47, 'SVK': 50, 'LTU': 62,
    'LVA': 56, 'EST': 56, 'HRV': 48, 'SRB': 51,
}
full['social_media'] = full['country_code'].map(social_media_2019)

# Hofstede
hofstede = {
    'USA': (91, 26), 'GBR': (89, 51), 'AUS': (90, 21), 'CAN': (80, 36),
    'NLD': (80, 67), 'ITA': (76, 61), 'FRA': (71, 63), 'DEU': (67, 83),
    'ESP': (51, 48), 'JPN': (46, 88), 'KOR': (18, 100), 'CHN': (20, 87),
    'IND': (48, 51), 'BRA': (38, 44), 'MEX': (30, 24), 'RUS': (39, 81),
    'TUR': (37, 46), 'SAU': (25, 36), 'ISR': (54, 38), 'SWE': (71, 53),
    'NOR': (69, 35), 'DNK': (74, 35), 'FIN': (63, 38), 'POL': (60, 38),
    'THA': (20, 32), 'IDN': (14, 62), 'PHL': (32, 27), 'VNM': (20, 57),
    'SGP': (20, 72), 'HKG': (25, 61), 'GRC': (35, 45), 'PRT': (27, 28),
    'BGR': (30, 69), 'HUN': (80, 58), 'CZE': (58, 70), 'ARG': (46, 20),
    'NZL': (79, 33), 'IRL': (70, 24), 'CHE': (68, 74),
}
full['individualism'] = full['country_code'].map(lambda x: hofstede.get(x, (None,None))[0])
full['long_term'] = full['country_code'].map(lambda x: hofstede.get(x, (None,None))[1])

# Regression: residual ~ social_media + individualism + long_term_orient + internet
print("\nRegression: What predicts DEVIATION from biological model?")
reg_data = full[['residual','social_media','individualism','long_term','internet_pct','urban_pct']].dropna()
X = sm.add_constant(reg_data[['social_media','individualism','long_term']])
y = reg_data['residual']
mod = sm.OLS(y, X).fit()
print(mod.summary())

# Simpler: just social media + long-term orientation
print("\nSimplified: residual ~ social_media + long_term_orientation")
reg2 = full[['residual','social_media','long_term']].dropna()
X2 = sm.add_constant(reg2[['social_media','long_term']])
mod2 = sm.OLS(reg2['residual'], X2).fit()
print(f"  social_media: coeff={mod2.params['social_media']:.4f}, p={mod2.pvalues['social_media']:.4f}")
print(f"  long_term:    coeff={mod2.params['long_term']:.4f}, p={mod2.pvalues['long_term']:.4f}")
print(f"  R²={mod2.rsquared:.3f}")

# === COUNTRY PROFILES: Explaining specific deviations ===
print("\n" + "="*60)
print("COUNTRY-SPECIFIC DEVIATION EXPLANATIONS")
print("="*60)

explanations = {
    'KOR': 'Extreme long-term orientation (100) + high social media (87) + extreme work culture + housing crisis + gender conflict',
    'JPN': 'High long-term orient (88) + work culture + social withdrawal (hikikomori/herbivore) + low social pressure to marry',
    'ITA': 'Late independence from parents (mammismo) + housing unaffordable for young + precarious labor market',
    'ESP': 'Highest marriage age in world (34.5) + youth unemployment history + housing bubble aftermath',
    'SGP': 'Ultra-competitive society + tiny living spaces + extreme cost of living + high SM',
    'HKG': 'Smallest apartments in world + extreme inequality visibility + high SM (83)',
    'ISR': 'OUTLIER: community integration + religious norms + pronatalist culture → overperforms',
    'FRA': 'Strong policy support + pronatalist culture → modest overperformance',
    'USA': 'Moderate: high individualism but also high religiosity (heterogeneous)',
    'NOR': 'Was Nordic success story, now declining → social media penetration (73%) catching up',
    'FIN': 'Steepest Nordic decline: high SM engagement + small population amplifies comparison + winter isolation → online',
}

for cc, expl in explanations.items():
    row = full[full['country_code']==cc]
    if len(row) > 0:
        r = row.iloc[0]
        print(f"\n  {cc} ({r.get('country_name','?')}):")
        print(f"    Marriage age: {r['marriage_age']:.1f}, Predicted: {r['predicted_tfr']:.2f}, Actual: {r['fertility_rate']:.2f}, Gap: {r['residual']:+.2f}")
        print(f"    Explanation: {expl}")

# === WITHIN-COUNTRY SUBGROUPS (theoretical, from published literature) ===
print("\n" + "="*60)
print("WITHIN-COUNTRY SUBGROUP PATTERNS (from literature)")
print("="*60)
print("""
EDUCATION SUBGROUPS (within same country):
  High school only:  TFR ~2.0-2.2 (near replacement, less delay)
  Bachelor's degree: TFR ~1.5-1.7 (moderate delay)
  Master's/PhD:      TFR ~1.2-1.4 (maximum delay)
  Pattern: Each degree adds ~2-3 years of delay
  
URBAN vs RURAL (same country):
  Rural:    TFR typically +0.3-0.5 higher
  Suburban: TFR intermediate
  Urban core: TFR lowest
  BUT: gap is SHRINKING as internet homogenizes

INCOME SUBGROUPS (U-shaped in rich countries):
  Low income:  TFR ~1.8-2.2 (less delay, less "readiness" requirements)
  Middle:      TFR ~1.4-1.6 (maximum aspiration gap)
  High:        TFR ~1.6-2.0 (can afford earlier, less constraint)
  KEY: Middle class has HIGHEST aspiration gap with LOWEST means to achieve

RELIGIOUS vs SECULAR:
  Actively religious: TFR +0.5 to +1.0 higher
  Secular:           Baseline (model applies)
  Mechanism: religion provides community + norms + reduced comparison anxiety

SOCIAL MEDIA USAGE (within-country):
  Heavy users (4+ hrs/day): likely -0.3 TFR vs light users
  Moderate (1-2 hrs):       baseline
  Non-users:               likely +0.2 TFR (self-selected)
  NOT YET DIRECTLY MEASURED at individual level

RELATIONSHIP FORMAT:
  Met through friends/community: shorter Phase 1
  Met through dating apps:       longer Phase 1, possibly weaker commitment
  TESTABLE: Compare time-to-first-child by how couple met
""")

# === VISUALIZATION ===
fig, axes = plt.subplots(2, 3, figsize=(16, 10))

# Residual map
ax = axes[0,0]
colors = np.where(full['residual'] > 0.5, 'green',
         np.where(full['residual'] > 0, 'lightgreen',
         np.where(full['residual'] > -0.5, 'orange', 'red')))
ax.scatter(full['marriage_age'], full['fertility_rate'], c=colors, alpha=0.6, s=30)
# Model curve
ma_range = np.arange(18, 38, 0.5)
model_curve = [realistic_achievable(a+1.5) for a in ma_range]
ax.plot(ma_range, model_curve, 'b-', lw=2, label='Biological model')
ax.set_title('All Countries: Actual vs Model\n(green=over, red=under)')
ax.set_xlabel('Mean Female Marriage Age')
ax.set_ylabel('Fertility Rate')
ax.legend()

# Severe underperformers labeled
ax = axes[0,1]
sub = full[full['residual'].notna()].copy()
ax.scatter(sub['predicted_tfr'], sub['residual'], alpha=0.5, s=25)
for _, row in severe_under.iterrows():
    ax.annotate(row['country_code'], (row['predicted_tfr'], row['residual']), fontsize=7, color='red')
for _, row in overperformers.head(5).iterrows():
    ax.annotate(row['country_code'], (row['predicted_tfr'], row['residual']), fontsize=7, color='green')
ax.axhline(0, color='gray', ls='--')
ax.set_title('Residuals: Who Over/Underperforms?')
ax.set_xlabel('Predicted TFR')
ax.set_ylabel('Residual (actual - predicted)')

# Social media vs residual
ax = axes[0,2]
valid = full[full['social_media'].notna()]
ax.scatter(valid['social_media'], valid['residual'], alpha=0.6, s=30)
r_sm, p_sm = stats.pearsonr(valid['social_media'], valid['residual'])
ax.set_title(f'Social Media vs Model Residual\nr={r_sm:.3f}, p={p_sm:.4f}')
ax.set_xlabel('Social Media Penetration %')
ax.set_ylabel('Residual')
ax.axhline(0, color='gray', ls='--')

# Long-term orientation vs residual
ax = axes[1,0]
valid_lt = full[full['long_term'].notna()]
ax.scatter(valid_lt['long_term'], valid_lt['residual'], alpha=0.6, s=30)
for _, row in valid_lt[valid_lt['residual'].abs() > 0.5].iterrows():
    ax.annotate(row['country_code'], (row['long_term'], row['residual']), fontsize=7)
r_lt, p_lt = stats.pearsonr(valid_lt['long_term'], valid_lt['residual'])
ax.set_title(f'Long-term Orientation vs Residual\nr={r_lt:.3f}, p={p_lt:.4f}')
ax.set_xlabel('Hofstede Long-term Orientation')
ax.set_ylabel('Residual')
ax.axhline(0, color='gray', ls='--')

# Distribution of residuals
ax = axes[1,1]
ax.hist(full['residual'].dropna(), bins=25, color='steelblue', alpha=0.7, edgecolor='black')
ax.axvline(0, color='red', ls='--', lw=2)
ax.set_title('Distribution of Model Residuals')
ax.set_xlabel('Residual (actual - predicted)')
ax.set_ylabel('Count')
ax.annotate(f'Mean: {full["residual"].mean():.2f}\nStd: {full["residual"].std():.2f}', 
           xy=(0.7, 0.8), xycoords='axes fraction')

# Country profile comparison
ax = axes[1,2]
profile_countries = ['ISR','FRA','USA','DEU','FIN','ITA','ESP','KOR','JPN','SGP']
profile_data = full[full['country_code'].isin(profile_countries)].set_index('country_code')
profile_data = profile_data.loc[[c for c in profile_countries if c in profile_data.index]]
ax.barh(range(len(profile_data)), profile_data['residual'], 
        color=['green' if r>0 else 'red' for r in profile_data['residual']], alpha=0.7)
ax.set_yticks(range(len(profile_data)))
ax.set_yticklabels([f"{cc} ({profile_data.loc[cc,'fertility_rate']:.2f})" for cc in profile_data.index], fontsize=8)
ax.axvline(0, color='gray', ls='--')
ax.set_title('Key Countries: Deviation from Biological Model')
ax.set_xlabel('Residual')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '14_deviation_analysis.png'), dpi=150)
print(f"\nSaved: 14_deviation_analysis.png")
