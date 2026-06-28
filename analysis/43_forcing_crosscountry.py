"""
Round 44: BACK TO BASICS — What does the raw data actually say?

Stop theorizing. Look at the DATA.
- When exactly did TFR start declining in each country?
- What changed AT THAT SPECIFIC TIME in those countries?
- Is there ONE thing that ALL countries share at the inflection point?

Maybe we've been too focused on marriage AGE when the real question is:
WHAT CHANGED IN THE 5 YEARS BEFORE TFR STARTED FALLING in each country?
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats
import os

FIGS = "/home/salomounp/private/AI/science/birthrate/figures"
DATA = "/home/salomounp/private/AI/science/birthrate/data"

df = pd.read_csv(f"{DATA}/wb_panel.csv")

print("="*70)
print("BACK TO BASICS: WHAT WAS HAPPENING WHEN TFR STARTED FALLING?")
print("="*70)

# For each country, find the year TFR first dropped below 2.5 (onset of real decline)
# AND the year it dropped below 2.1 (sub-replacement)
# Then look at what variables were at AT THAT MOMENT

onset_data = []

for country in df['country_name'].unique():
    cdf = df[df['country_name'] == country].sort_values('year')
    tfr = cdf[['year', 'fertility_rate']].dropna()
    if len(tfr) < 10:
        continue
    
    # Find year TFR first went below 2.5
    below_25 = tfr[tfr['fertility_rate'] < 2.5]
    if len(below_25) == 0:
        continue
    onset_year = below_25['year'].min()
    
    # What were conditions at onset?
    onset_row = cdf[cdf['year'] == onset_year].iloc[0] if len(cdf[cdf['year'] == onset_year]) > 0 else None
    if onset_row is None:
        continue
    
    onset_data.append({
        'country': country,
        'onset_year': onset_year,
        'tfr_at_onset': onset_row['fertility_rate'],
        'female_labor': onset_row['female_labor'],
        'female_tertiary': onset_row['female_tertiary'],
        'internet_pct': onset_row['internet_pct'],
        'urban_pct': onset_row['urban_pct'],
        'gdp_pc': onset_row['gdp_pc_ppp'],
    })

odf = pd.DataFrame(onset_data)
print(f"\nCountries that crossed TFR < 2.5: {len(odf)}")
print(f"\nOnset year distribution:")
print(odf['onset_year'].describe())

print(f"\n\nCONDITIONS AT ONSET (when TFR first dropped below 2.5):")
print(f"\n{'Variable':<20} {'Mean':>8} {'Median':>8} {'Std':>8} {'Min':>8} {'Max':>8}")
for col in ['female_labor', 'female_tertiary', 'internet_pct', 'urban_pct', 'gdp_pc']:
    vals = odf[col].dropna()
    if len(vals) > 5:
        print(f"{col:<20} {vals.mean():>8.1f} {vals.median():>8.1f} {vals.std():>8.1f} {vals.min():>8.1f} {vals.max():>8.1f}")

# KEY QUESTION: Is there a UNIVERSAL threshold that ALL countries cross at onset?
print("\n\n--- IS THERE A UNIVERSAL THRESHOLD? ---")
print("What % of countries had crossed each threshold at TFR < 2.5 onset?")

thresholds_to_test = {
    'female_labor > 40%': odf['female_labor'] > 40,
    'female_labor > 50%': odf['female_labor'] > 50,
    'female_tertiary > 20%': odf['female_tertiary'] > 20,
    'female_tertiary > 30%': odf['female_tertiary'] > 30,
    'internet > 10%': odf['internet_pct'] > 10,
    'internet > 30%': odf['internet_pct'] > 30,
    'urban > 50%': odf['urban_pct'] > 50,
    'urban > 70%': odf['urban_pct'] > 70,
    'gdp_pc > $5000': odf['gdp_pc'] > 5000,
    'gdp_pc > $10000': odf['gdp_pc'] > 10000,
    'gdp_pc > $20000': odf['gdp_pc'] > 20000,
}

print(f"\n{'Condition':<25} {'% at onset':>12} {'N valid':>8}")
for label, mask in thresholds_to_test.items():
    valid = mask.dropna()
    if len(valid) > 10:
        pct = valid.mean() * 100
        print(f"{label:<25} {pct:>10.1f}% {len(valid):>8}")

# Now let's look at what's CHANGING most rapidly at onset
print("\n\n--- WHAT'S CHANGING FASTEST AT ONSET? ---")
print("Rate of change in the 5 years before TFR crossed 2.5:")

for country in odf['country'].head(30):
    row = odf[odf['country'] == country].iloc[0]
    onset_yr = int(row['onset_year'])
    cdf = df[df['country_name'] == country].sort_values('year')
    
    before = cdf[(cdf['year'] >= onset_yr - 7) & (cdf['year'] <= onset_yr)]
    if len(before) < 4:
        continue
    # Just collect for later

# Better approach: for ALL countries, compute rate of change of each variable
# in the 5 years leading up to TFR < 2.5
print("\nAverage annual change in each variable in 5 years BEFORE onset:")
changes = {col: [] for col in ['female_labor', 'female_tertiary', 'internet_pct', 'urban_pct']}

for _, row in odf.iterrows():
    country = row['country']
    onset_yr = int(row['onset_year'])
    cdf = df[df['country_name'] == country].sort_values('year')
    
    before = cdf[(cdf['year'] >= onset_yr - 7) & (cdf['year'] <= onset_yr)]
    if len(before) < 4:
        continue
    
    for col in changes.keys():
        vals = before[['year', col]].dropna()
        if len(vals) >= 3:
            slope = np.polyfit(vals['year'], vals[col], 1)[0]
            changes[col].append(slope)

print(f"\n{'Variable':<20} {'Avg change/year':>15} {'Std':>8} {'N':>5}")
for col, vals in changes.items():
    if vals:
        print(f"{col:<20} {np.mean(vals):>+15.2f} {np.std(vals):>8.2f} {len(vals):>5}")

# CRITICAL: Let's look at RECENT decliners (countries that went below 2.1 recently)
print("\n\n" + "="*70)
print("FOCUS: COUNTRIES THAT RECENTLY CROSSED BELOW 2.1 (sub-replacement)")
print("="*70)

recent_data = []
for country in df['country_name'].unique():
    cdf = df[df['country_name'] == country].sort_values('year')
    tfr = cdf[['year', 'fertility_rate']].dropna()
    if len(tfr) < 10:
        continue
    below_21 = tfr[tfr['fertility_rate'] < 2.1]
    if len(below_21) == 0:
        continue
    year_21 = below_21['year'].min()
    if year_21 >= 2000:  # Recent crossers
        onset_row = cdf[cdf['year'] == year_21]
        if len(onset_row) > 0:
            r = onset_row.iloc[0]
            recent_data.append({
                'country': country,
                'year_sub_repl': year_21,
                'internet_pct': r['internet_pct'],
                'female_tertiary': r['female_tertiary'],
                'female_labor': r['female_labor'],
                'urban_pct': r['urban_pct'],
                'gdp_pc': r['gdp_pc_ppp'],
            })

rdf2 = pd.DataFrame(recent_data)
print(f"\nCountries crossing TFR < 2.1 since 2000: {len(rdf2)}")
if len(rdf2) > 0:
    print(f"\nYear distribution:")
    print(rdf2['year_sub_repl'].value_counts().sort_index().head(20))
    
    print(f"\nConditions when they crossed sub-replacement:")
    for col in ['internet_pct', 'female_tertiary', 'female_labor', 'urban_pct', 'gdp_pc']:
        vals = rdf2[col].dropna()
        if len(vals) > 3:
            print(f"  {col:<20}: median={vals.median():.1f}, range=[{vals.min():.1f}, {vals.max():.1f}]")

    # Is there ONE variable that's consistent?
    print(f"\n\nBEST PREDICTOR: What's most CONSISTENT at onset of sub-replacement?")
    print("(lowest coefficient of variation = most universal threshold)")
    for col in ['internet_pct', 'female_tertiary', 'female_labor', 'urban_pct']:
        vals = rdf2[col].dropna()
        if len(vals) > 5 and vals.mean() > 0:
            cv = vals.std() / vals.mean()
            print(f"  {col:<20}: CV = {cv:.3f} (lower = more universal)")

# FIGURE
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

ax = axes[0, 0]
ax.hist(odf['onset_year'], bins=20, color='steelblue', alpha=0.7, edgecolor='black')
ax.set_title('A. When Did Countries Cross TFR < 2.5?', fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Number of countries')

ax = axes[0, 1]
for col, color, label in [('female_labor', 'blue', 'Female labor %'),
                           ('female_tertiary', 'red', 'Female tertiary %'),
                           ('internet_pct', 'green', 'Internet %')]:
    vals = odf[col].dropna()
    if len(vals) > 10:
        ax.hist(vals, bins=15, alpha=0.4, color=color, label=label)
ax.set_title('B. Variable Values at TFR < 2.5 Onset\n(What threshold is universal?)', fontweight='bold')
ax.set_xlabel('Value at onset')
ax.legend()

ax = axes[1, 0]
v = odf.dropna(subset=['female_tertiary', 'onset_year'])
ax.scatter(v['onset_year'], v['female_tertiary'], alpha=0.5, s=30)
ax.set_title('C. Female Tertiary % at Time of Onset', fontweight='bold')
ax.set_xlabel('Year TFR crossed 2.5')
ax.set_ylabel('Female tertiary enrollment %')

ax = axes[1, 1]
# Box plot: conditions at onset for different decades
decade_data = {}
for decade in [1990, 2000, 2010, 2020]:
    mask = (odf['onset_year'] >= decade) & (odf['onset_year'] < decade + 10)
    vals = odf.loc[mask, 'female_tertiary'].dropna()
    if len(vals) > 3:
        decade_data[f'{decade}s'] = vals.values

if decade_data:
    ax.boxplot(decade_data.values(), labels=decade_data.keys())
    ax.set_title('D. Female Tertiary at Onset by Decade\n(Is threshold consistent?)', fontweight='bold')
    ax.set_ylabel('Female tertiary %')

plt.suptitle('H36b: What Conditions Are UNIVERSAL at Fertility Decline Onset?', 
            fontsize=13, fontweight='bold', y=0.99)
plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig(os.path.join(FIGS, '41_onset_conditions.png'), dpi=200, bbox_inches='tight')
print(f"\nSaved 41_onset_conditions.png")
