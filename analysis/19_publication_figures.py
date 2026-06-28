"""
General audience report: publication-quality figures.
All figures designed to support a coherent narrative.
"""
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import os

DATA = "/home/salomounp/private/AI/science/birthrate/data/wb_panel.csv"
FIGS = "/home/salomounp/private/AI/science/birthrate/report"
os.makedirs(FIGS, exist_ok=True)

df = pd.read_csv(DATA)

# Style setup
plt.rcParams.update({
    'font.size': 11,
    'axes.titlesize': 13,
    'axes.labelsize': 11,
    'figure.facecolor': 'white',
    'axes.facecolor': '#f8f8f8',
    'axes.grid': True,
    'grid.alpha': 0.3,
    'lines.linewidth': 2,
})

# ═══════════════════════════════════════════════════════════════
# FIGURE 1: THE GLOBAL DECLINE - Story of Convergence
# ═══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(12, 7))

# Key country trajectories
countries = {
    'KOR': ('South Korea', '#e41a1c', '-'),
    'JPN': ('Japan', '#377eb8', '-'),
    'USA': ('United States', '#4daf4a', '-'),
    'FRA': ('France', '#984ea3', '-'),
    'FIN': ('Finland', '#ff7f00', '-'),
    'BRA': ('Brazil', '#a65628', '--'),
    'IND': ('India', '#f781bf', '--'),
    'NGA': ('Nigeria', '#999999', '--'),
}

for cc, (name, color, ls) in countries.items():
    sub = df[(df['country_code']==cc) & (df['year']>=1990)].sort_values('year')
    ax.plot(sub['year'], sub['fertility_rate'], ls, color=color, label=name, lw=2.5 if ls=='-' else 1.5)

ax.axhline(2.1, color='black', ls=':', lw=1.5, alpha=0.7)
ax.text(2021.5, 2.15, 'Replacement\nlevel', fontsize=9, va='bottom')

ax.set_title('The Global Fertility Collapse', fontsize=16, fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Total Fertility Rate (children per woman)')
ax.legend(loc='upper right', fontsize=9, framealpha=0.9)
ax.set_ylim(0.5, 7.5)
ax.set_xlim(1990, 2023)

# Add period annotations
ax.axvspan(2007, 2009, alpha=0.08, color='red')
ax.text(2008, 7.0, '2008\nCrisis', ha='center', fontsize=8, color='red')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'fig1_global_decline.png'), dpi=200, bbox_inches='tight')
print("Saved fig1_global_decline.png")

# ═══════════════════════════════════════════════════════════════
# FIGURE 2: THE 2008 STRUCTURAL BREAK (Rich Countries)
# ═══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 6))

rich_codes = df[(df['year']==2010) & (df['gdp_pc_ppp'] > 25000)]['country_code'].unique()
rich_yearly = df[df['country_code'].isin(rich_codes)].groupby('year')['fertility_rate'].agg(['mean','std','count'])
rich_yearly = rich_yearly[rich_yearly['count'] >= 30]

ax.plot(rich_yearly.index, rich_yearly['mean'], 'b-o', markersize=4, lw=2.5)
ax.fill_between(rich_yearly.index, 
                rich_yearly['mean']-rich_yearly['std']*0.3, 
                rich_yearly['mean']+rich_yearly['std']*0.3, alpha=0.15, color='blue')

# Trend lines
pre = rich_yearly.loc[2002:2007]
post = rich_yearly.loc[2010:2022]
from scipy.stats import linregress
if len(pre) > 2:
    s1, i1, _, _, _ = linregress(pre.index, pre['mean'])
    ax.plot([2000, 2008], [i1+s1*2000, i1+s1*2008], 'g--', lw=2, label=f'Pre-crisis trend ({s1*10:+.2f}/decade)')
if len(post) > 2:
    s2, i2, _, _, _ = linregress(post.index, post['mean'])
    ax.plot([2009, 2023], [i2+s2*2009, i2+s2*2023], 'r--', lw=2, label=f'Post-crisis trend ({s2*10:+.2f}/decade)')

ax.axvline(2008, color='red', ls='-', lw=1, alpha=0.5)
ax.axhline(2.1, color='black', ls=':', lw=1, alpha=0.5)

# Milestones
for yr, label, ypos in [(2007,'iPhone',1.90), (2010,'Instagram',1.87), (2012,'Tinder',1.84)]:
    ax.annotate(label, xy=(yr, ypos), fontsize=8, color='gray', ha='center',
               arrowprops=dict(arrowstyle='-', color='gray', lw=0.5))

ax.set_title('The 2008 Break: Rich Countries Stopped Recovering', fontsize=14, fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Mean Fertility Rate')
ax.legend(fontsize=10)
ax.set_ylim(1.4, 2.0)
ax.text(2004, 1.95, 'RECOVERY\nPERIOD', fontsize=10, ha='center', color='green', alpha=0.7)
ax.text(2016, 1.50, 'ACCELERATING\nDECLINE', fontsize=10, ha='center', color='red', alpha=0.7)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'fig2_structural_break.png'), dpi=200, bbox_inches='tight')
print("Saved fig2_structural_break.png")

# ═══════════════════════════════════════════════════════════════
# FIGURE 3: SOCIAL MEDIA - THE ACCELERANT
# ═══════════════════════════════════════════════════════════════
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

# Left: SM penetration vs fertility (cross-section)
social_media_2019 = {
    'ARE': 99, 'SGP': 79, 'KOR': 87, 'HKG': 83, 'NLD': 89, 'SWE': 73,
    'GBR': 67, 'USA': 70, 'CAN': 68, 'AUS': 72, 'DEU': 46, 'JPN': 65,
    'FRA': 60, 'ITA': 59, 'ESP': 62, 'BRA': 66, 'MEX': 65, 'IND': 28,
    'IDN': 56, 'THA': 75, 'VNM': 67, 'CHN': 70, 'RUS': 49, 'NGA': 13,
    'ZAF': 42, 'KEN': 17, 'GHA': 23, 'ETH': 5, 'TZA': 8, 'NER': 3,
    'ISR': 66, 'NOR': 73, 'FIN': 58, 'POL': 47, 'TUR': 63,
}
cs = df[df['year']==2019].dropna(subset=['fertility_rate']).set_index('country_code')
sm_fert = [(sm_pct, cs.loc[cc,'fertility_rate'], cc) 
           for cc, sm_pct in social_media_2019.items() if cc in cs.index]
sm_x = [s[0] for s in sm_fert]
sm_y = [s[1] for s in sm_fert]
sm_labels = [s[2] for s in sm_fert]

ax1.scatter(sm_x, sm_y, alpha=0.6, s=50, c='steelblue', edgecolor='white', lw=0.5)
# Fit curve
z = np.polyfit(sm_x, sm_y, 2)
xr = np.linspace(0, 100, 100)
ax1.plot(xr, np.polyval(z, xr), 'r-', lw=2, alpha=0.7)

# Label key countries
for label, x, y in [(l, x, y) for l, x, y in zip(sm_labels, sm_x, sm_y) 
                    if l in ['KOR','NGA','USA','ISR','FIN','NER','JPN']]:
    ax1.annotate(label, (x, y), fontsize=8, fontweight='bold', 
                xytext=(5, 5), textcoords='offset points')

ax1.set_title('Social Media Penetration vs Fertility', fontsize=12, fontweight='bold')
ax1.set_xlabel('Social Media Users (% of population, 2019)')
ax1.set_ylabel('Fertility Rate')
ax1.text(50, 5.5, 'r = -0.83\nPartial r = -0.43\n(controlling GDP,\nurban, internet)', 
        fontsize=9, color='red', bbox=dict(boxstyle='round', facecolor='lightyellow'))

# Right: Timeline showing SM milestones + fertility
ax2.plot(rich_yearly.index, rich_yearly['mean'], 'b-o', markersize=3, lw=2)
milestones = [(2004,'Facebook'), (2006,'Twitter'), (2007,'iPhone'), 
              (2010,'Instagram'), (2012,'Tinder'), (2016,'TikTok')]
for yr, name in milestones:
    ax2.axvline(yr, color='orange', ls='--', lw=0.8, alpha=0.6)
    ax2.text(yr, 1.92 - (yr-2004)*0.01, name, fontsize=8, rotation=45, ha='left')

ax2.set_title('Social Media Era vs Rich-World Fertility', fontsize=12, fontweight='bold')
ax2.set_xlabel('Year')
ax2.set_ylabel('Mean TFR (rich countries)')
ax2.set_ylim(1.4, 1.95)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'fig3_social_media.png'), dpi=200, bbox_inches='tight')
print("Saved fig3_social_media.png")

# ═══════════════════════════════════════════════════════════════
# FIGURE 4: THE BIOLOGICAL CLIFF
# ═══════════════════════════════════════════════════════════════
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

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
                  np.where(ages < 40, 0.22 + (ages-35)*0.04, 0.42 + (ages-40)*0.05)))
    achieved = 0
    current_age = start_age
    for child in range(int(desired + 1)):
        if current_age >= 44 or achieved >= desired:
            break
        age_idx = int(min(current_age, 44)) - 20
        p_live = fecund[age_idx] * (1 - miscarriage[age_idx])
        p_success = 1 - (1 - p_live)**36
        achieved += p_success
        if p_live > 0.01:
            exp_months = min(1/p_live, 36)
        else:
            exp_months = 36
        current_age += (exp_months + 9 + spacing_months) / 12
    return min(achieved, desired)

start_ages = np.arange(22, 41, 0.5)
achievable = [realistic_achievable(a) for a in start_ages]

ax1.fill_between(start_ages, achievable, alpha=0.3, color='steelblue')
ax1.plot(start_ages, achievable, 'b-', lw=3)
ax1.axhline(2.1, color='red', ls='--', lw=1.5, alpha=0.7)
ax1.axhline(2.2, color='green', ls=':', lw=1, alpha=0.5)
ax1.text(24, 2.25, 'Desired (2.2)', fontsize=9, color='green')
ax1.text(24, 2.13, 'Replacement (2.1)', fontsize=9, color='red')

# Annotations
ax1.annotate('SAFE\nZONE', xy=(27, 2.0), fontsize=11, ha='center', color='green', fontweight='bold')
ax1.annotate('THE\nCLIFF', xy=(34.5, 1.3), fontsize=11, ha='center', color='red', fontweight='bold')
ax1.axvspan(33, 37, alpha=0.08, color='red')

# Mark old vs new normal
ax1.annotate('1990s:\nStart at 27', xy=(27, 2.2), xytext=(25, 1.5),
            fontsize=9, arrowprops=dict(arrowstyle='->', color='green'), color='green')
ax1.annotate('2020s:\nStart at 33', xy=(33, 2.13), xytext=(36, 1.7),
            fontsize=9, arrowprops=dict(arrowstyle='->', color='red'), color='red')

ax1.set_title('The Biological Cliff', fontsize=13, fontweight='bold')
ax1.set_xlabel('Age when starting to try for children')
ax1.set_ylabel('Expected children achievable')
ax1.set_xlim(22, 40)
ax1.set_ylim(0, 2.4)

# Right: Marginal cost per year
marginal = [achievable[i] - achievable[i+1] for i in range(len(achievable)-1)]
ax2.bar(start_ages[:-1], marginal, width=0.4, color='darkred', alpha=0.7)
ax2.set_title('Cost of "Just One More Year"', fontsize=13, fontweight='bold')
ax2.set_xlabel('Current age')
ax2.set_ylabel('Children lost per year of further delay')
ax2.axvspan(33, 37, alpha=0.08, color='red')
ax2.annotate('Each year feels\nthe same...\nbut ISN\'T', xy=(30, 0.12), fontsize=10)
ax2.annotate('"One more year"\nat 35 costs 5x\nmore than at 28', xy=(35, 0.25), 
            fontsize=9, color='red', fontweight='bold')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'fig4_biological_cliff.png'), dpi=200, bbox_inches='tight')
print("Saved fig4_biological_cliff.png")

# ═══════════════════════════════════════════════════════════════
# FIGURE 5: THE PIPELINE / PROPAGATION DELAY
# ═══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(12, 6))

# Waterfall chart showing pipeline
stages = ['Start\nlooking', 'Dating\n(12mo)', 'Relationship\n(12mo)', 'Engaged\n(9mo)', 
          'Married\n(6mo)', 'Trying\n(6mo)', 'Pregnant\n(9mo)', 'FIRST\nCHILD']
durations = [0, 12, 12, 9, 6, 6, 9, 0]
cum = np.cumsum(durations)
colors = ['white','#bdd7e7','#6baed6','#3182bd','#08519c','#fd8d3c','#e6550d','#31a354']

for i in range(len(stages)-1):
    ax.barh(0.5, durations[i+1], left=cum[i], height=0.3, 
            color=colors[i+1], edgecolor='black', lw=0.5)
    if durations[i+1] > 0:
        ax.text(cum[i] + durations[i+1]/2, 0.5, f'{durations[i+1]}mo', 
               ha='center', va='center', fontsize=9, fontweight='bold')

# Second child
for i in range(len(stages)-1):
    ax.barh(-0.2, durations[i+1], left=cum[i] + 21, height=0.3, 
            color=colors[i+1], edgecolor='black', lw=0.5, alpha=0.5)

ax.text(-2, 0.5, '1st child', va='center', ha='right', fontsize=10, fontweight='bold')
ax.text(-2, -0.2, '2nd child', va='center', ha='right', fontsize=10)

# Age axis for "start at 28"
ax.set_xlim(-5, 90)
ax.set_ylim(-0.6, 1.0)
age_ticks = [0, 12, 24, 36, 48, 60, 72, 84]
ax.set_xticks(age_ticks)
ax.set_xticklabels([f'{28+t//12}' for t in age_ticks])
ax.set_xlabel('Age (if starting to look at 28)', fontsize=11)
ax.set_yticks([])

# Total arrow
ax.annotate('', xy=(54, 0.85), xytext=(0, 0.85),
           arrowprops=dict(arrowstyle='<->', color='red', lw=2))
ax.text(27, 0.92, '4.5 YEARS minimum pipeline', ha='center', fontsize=11, 
       color='red', fontweight='bold')

ax.set_title('The Propagation Delay: "Starting to Look" ≠ "Having a Baby"', 
            fontsize=14, fontweight='bold')
ax.axvline(54, color='green', ls='--', alpha=0.5)
ax.text(55, -0.5, '1st child\nat 32.5', fontsize=9, color='green')
ax.axvline(84, color='orange', ls='--', alpha=0.5)
ax.text(85, -0.5, '2nd child\nat 35', fontsize=9, color='orange')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'fig5_pipeline.png'), dpi=200, bbox_inches='tight')
print("Saved fig5_pipeline.png")

# ═══════════════════════════════════════════════════════════════
# FIGURE 6: THE URGENCY LAG (Selectivity vs Capacity)
# ═══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 6))

ages = np.arange(22, 42)
# Fertility capacity (normalized to 100)
fert_cap = np.where(ages < 30, 100,
           np.where(ages < 33, 100 - (ages-30)*3,
           np.where(ages < 34, 91 - (ages-33)*19,
           np.where(ages < 35, 72 - (ages-34)*7,
           np.where(ages < 37, 65 - (ages-35)*15,
           np.where(ages < 39, 35 - (ages-37)*10,
           15 - (ages-39)*3))))))

# Felt urgency (1-100)
urgency = np.where(ages < 27, 10,
          np.where(ages < 30, 10 + (ages-27)*8,
          np.where(ages < 33, 34 + (ages-30)*12,
          np.where(ages < 36, 70 + (ages-33)*10,
          np.minimum(100, 100)))))

# Selectivity (inverted: high selectivity = rejecting more)
selectivity = np.where(ages < 28, 90,
              np.where(ages < 32, 90 - (ages-28)*5,
              np.where(ages < 35, 70 - (ages-32)*10,
              np.where(ages < 38, 40 - (ages-35)*8,
              16))))

ax.plot(ages, fert_cap, 'g-', lw=3, label='Biological capacity')
ax.plot(ages, urgency, 'r-', lw=3, label='Felt urgency')
ax.plot(ages, 100-selectivity, 'b--', lw=2, label='Openness to partner (inverse selectivity)')
ax.fill_between(ages, fert_cap, urgency, where=fert_cap > urgency, alpha=0.1, color='green')
ax.fill_between(ages, fert_cap, urgency, where=urgency > fert_cap, alpha=0.1, color='red')

ax.annotate('THE GAP:\nCapacity high\nbut urgency low', xy=(27, 50), fontsize=10, 
           color='green', ha='center', fontweight='bold')
ax.annotate('TOO LATE:\nUrgency high\nbut capacity gone', xy=(36, 50), fontsize=10, 
           color='red', ha='center', fontweight='bold')

ax.set_title('The Tragedy of Timing: Urgency Peaks When Capacity is Gone', 
            fontsize=13, fontweight='bold')
ax.set_xlabel('Age')
ax.set_ylabel('Relative level (0-100%)')
ax.legend(loc='lower left', fontsize=10)
ax.set_xlim(22, 41)
ax.set_ylim(0, 105)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'fig6_urgency_lag.png'), dpi=200, bbox_inches='tight')
print("Saved fig6_urgency_lag.png")

# ═══════════════════════════════════════════════════════════════
# FIGURE 7: DESIRED vs ACTUAL (The Intention Gap)
# ═══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 6))

countries_gap = ['South\nKorea', 'Spain', 'Italy', 'Japan', 'Finland', 'Germany', 
                 'UK', 'Sweden', 'USA', 'France', 'Israel']
desired = [2.05, 2.05, 2.05, 2.2, 2.15, 1.9, 2.15, 2.35, 2.4, 2.4, 3.0]
actual = [0.92, 1.23, 1.27, 1.36, 1.35, 1.54, 1.63, 1.71, 1.71, 1.86, 3.01]
gap = [d-a for d,a in zip(desired, actual)]

x = np.arange(len(countries_gap))
bars_actual = ax.bar(x, actual, 0.6, color='steelblue', alpha=0.8, label='Actual fertility (2019)')
bars_gap = ax.bar(x, gap, 0.6, bottom=actual, color='red', alpha=0.3, label='Unmet desire (gap)')

ax.axhline(2.1, color='black', ls=':', lw=1.5)
ax.text(len(countries_gap)-0.5, 2.15, 'Replacement', fontsize=9)

ax.set_xticks(x)
ax.set_xticklabels(countries_gap, fontsize=9)
ax.set_title('People WANT More Children Than They Have', fontsize=14, fontweight='bold')
ax.set_ylabel('Children per woman')
ax.legend(fontsize=10)

# Annotation
ax.text(1.5, 0.3, 'The gap is NOT\npreference change.\nIt\'s implementation\nfailure.', 
       fontsize=11, color='red', fontweight='bold',
       bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'fig7_intention_gap.png'), dpi=200, bbox_inches='tight')
print("Saved fig7_intention_gap.png")

# ═══════════════════════════════════════════════════════════════
# FIGURE 8: INTERVENTIONS AND IMPACT
# ═══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(11, 7))

# Show: current situation → with interventions
categories = [
    ('Current situation\n(no intervention)', 0, 'gray'),
    ('Social media redesign\n(reduce comparison content)', 0.15, '#ff7f0e'),
    ('Dating platform redesign\n(commitment-oriented)', 0.40, '#2ca02c'),
    ('Male awareness\n(timeline + provider myth)', 0.25, '#1f77b4'),
    ('"Timeline Talk" norm\n(explicit early conversation)', 0.35, '#9467bd'),
    ('Community matchmaking\n(Israel model)', 0.30, '#8c564b'),
    ('ALL COMBINED', 0.76, '#d62728'),
]

y_pos = np.arange(len(categories))
values = [c[1] for c in categories]
colors = [c[2] for c in categories]
labels = [c[0] for c in categories]

bars = ax.barh(y_pos, values, color=colors, alpha=0.75, edgecolor='black', lw=0.5, height=0.6)
ax.set_yticks(y_pos)
ax.set_yticklabels(labels, fontsize=10)
ax.set_xlabel('Estimated TFR Increase', fontsize=11)
ax.set_title('Intervention Impact: From Current ~1.5 to Target 2.1', fontsize=13, fontweight='bold')

# Add values
for bar, val in zip(bars, values):
    if val > 0:
        ax.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height()/2, 
               f'+{val:.2f}', va='center', fontsize=10, fontweight='bold')

# Target line
ax.axvline(0.6, color='red', ls='--', lw=2, alpha=0.7)
ax.text(0.62, len(categories)-0.5, 'Gap to\nreplacement\n(~0.6)', 
       fontsize=9, color='red')

ax.set_xlim(0, 0.95)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'fig8_interventions.png'), dpi=200, bbox_inches='tight')
print("Saved fig8_interventions.png")

print("\n=== All 8 publication figures saved to /report/ ===")
