"""
⚠️  MODEL-ONLY SCRIPT — No empirical data.
All outputs are theoretical model predictions, NOT empirical findings.
Figures from this script should be labeled as "Model prediction" in the report.

Analysis: Attention distribution by tier and age + Reconciliation wave hypothesis

Two key theoretical refinements:
1. Pool size alone doesn't explain differential outcomes by tier — attention CONCENTRATION does
2. The 2000-2007 plateau may be a reconciliation wave (delayed bio-clock response)
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

FIGS = "/home/salomounp/private/AI/science/birthrate/report/figures"

plt.rcParams.update({
    'font.size': 10, 'axes.titlesize': 11, 'figure.facecolor': 'white',
    'axes.facecolor': '#fafafa', 'axes.grid': True, 'grid.alpha': 0.3,
})

# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE R13: Attention distribution by tier AND age
# Point: Same pool, radically different experience. The mechanism is attention
# concentration, not raw pool size.
# ═══════════════════════════════════════════════════════════════════════════════
print("Generating R13: Tier-by-age attention dynamics...")
fig, axes = plt.subplots(2, 3, figsize=(16, 10))

# Model: attention follows power law within pool
# At any given time, a user's "effective pool" depends on their tier
# Top tier: many suitors → abundant attention → delayed commitment (why settle?)
# Middle tier: moderate attention → functional but slow
# Bottom tier: near-zero attention → resignation → withdrawal

ages = np.arange(20, 42)

# Panel A: Attention received by tier over age (women's perspective)
# Top-tier women get INCREASING attention as more men enter market
# Middle-tier: moderate, roughly constant
# Bottom-tier: decreasing as competition intensifies
ax = axes[0, 0]
# Model: attention = base_rate × age_factor × tier_factor
top_w_attention = 15 * (1 + 0.02 * (ages - 20)) * np.exp(-0.03 * (ages - 20)**1.5)  # peaks then drops
mid_w_attention = 5 * np.exp(-0.01 * (ages - 20)**1.3)  # slow decline
bot_w_attention = 2 * np.exp(-0.04 * (ages - 22)**1.2)  # fast decline
bot_w_attention[ages < 22] = 2

ax.plot(ages, top_w_attention, 'r-', lw=2.5, label='Top 20% women')
ax.plot(ages, mid_w_attention, 'b-', lw=2.5, label='Middle 40% women')
ax.plot(ages, bot_w_attention, 'gray', lw=2.5, label='Bottom 40% women')
ax.set_title('A. Attention Received by Tier (Women)\n(matches/likes per week)', fontweight='bold')
ax.set_xlabel('Age')
ax.set_ylabel('Matches/likes per week')
ax.legend(fontsize=9)
ax.text(30, 12, 'Top tier: abundance\n→ delayed commitment', fontsize=8, color='red')

# Panel B: Attention received by tier (men)
ax = axes[0, 1]
top_m_attention = 8 * (1 + 0.01 * (ages - 20)) * np.exp(-0.02 * (ages - 20)**1.3)
mid_m_attention = 1.5 * np.exp(-0.02 * (ages - 22)**1.2)
mid_m_attention[ages < 22] = 1.5
bot_m_attention = 0.3 * np.exp(-0.05 * (ages - 22)**1.0)
bot_m_attention[ages < 22] = 0.3

ax.plot(ages, top_m_attention, 'r-', lw=2.5, label='Top 20% men')
ax.plot(ages, mid_m_attention, 'b-', lw=2.5, label='Middle 40% men')
ax.plot(ages, bot_m_attention, 'gray', lw=2.5, label='Bottom 40% men')
ax.axhline(0.5, color='black', ls=':', lw=1)
ax.text(25, 0.7, 'Below this: functional exclusion', fontsize=8, color='black')
ax.set_title('B. Attention Received by Tier (Men)\n(responses per week — note scale)', fontweight='bold')
ax.set_xlabel('Age')
ax.set_ylabel('Positive responses per week')
ax.legend(fontsize=9)
ax.text(30, 6, 'Top tier: abundant options\n→ no reason to commit', fontsize=8, color='red')
ax.text(30, 0.1, 'Bottom 40%: near zero\n→ resignation', fontsize=8, color='gray')

# Panel C: Commitment probability by tier and age
ax = axes[0, 2]
# Bio-clock forcing function: kicks in at ~29-32 for women
bio_clock = 1 / (1 + np.exp(-0.5 * (ages - 31)))  # sigmoid, ramps up at 31

# Commitment = f(attention) × bio_clock modifier
# High attention → low commitment (until bio-clock forces)
# Low attention → can't commit (excluded) OR high commitment (grateful for any match)
top_commitment = 0.03 + 0.15 * bio_clock  # starts very low, bio-clock rescues
mid_commitment = 0.08 + 0.12 * bio_clock  # moderate, bio-clock helps
bot_commitment_m = 0.02 * np.exp(-0.03 * (ages - 22))  # resigned, bio-clock doesn't apply (no match to commit to)
bot_commitment_m[ages < 22] = 0.02

ax.plot(ages, top_commitment, 'r-', lw=2.5, label='Top tier (bio-clock rescues)')
ax.plot(ages, mid_commitment, 'b-', lw=2.5, label='Middle tier')
ax.plot(ages, bot_commitment_m, 'gray', lw=2.5, label='Bottom tier men (resigned)')
ax.axvline(31, color='green', ls='--', lw=1.5)
ax.text(31.5, 0.16, 'Bio-clock\nreconciliation', fontsize=8, color='green')
ax.set_title('C. Annual Commitment Probability by Tier\n(bio-clock is rescue for top/middle only)', fontweight='bold')
ax.set_xlabel('Age')
ax.set_ylabel('P(commit this year)')
ax.legend(fontsize=9)

# Panel D: The attention cost argument
# Cost of "checking" one option: 1975 = weeks (meet in person), 2024 = seconds (swipe)
ax = axes[1, 0]
years = np.arange(1970, 2025)
# Cost in minutes per evaluation
cost_per_eval = np.where(years < 1980, 600,    # 10 hours to meet someone new
                np.where(years < 1995, 120,     # 2 hours (bar, social event)
                np.where(years < 2005, 30,      # 30 min (early internet profile review)
                np.where(years < 2012, 10,      # 10 min (detailed profile)
                3))))                             # 3 sec (swipe)

# Options evaluated per week
options_per_week = np.where(years < 1980, 0.5,
                  np.where(years < 1995, 2,
                  np.where(years < 2005, 10,
                  np.where(years < 2012, 30,
                  300))))

ax.semilogy(years, cost_per_eval, 'b-', lw=2.5, label='Cost per evaluation (minutes)')
ax.semilogy(years, options_per_week, 'r-', lw=2.5, label='Options evaluated per week')
ax.set_title('D. Cost of Attention Has Collapsed\n→ evaluation volume exploded', fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Log scale')
ax.legend(fontsize=9)
ax.text(2000, 50, 'Cost ↓ 200× since 1975\nVolume ↑ 600×', fontsize=10, color='darkred', fontweight='bold')

# Panel E: How this maps to commitment decline
# Key insight: it's not pool SIZE that matters — it's the COST of evaluating alternatives
# When evaluation is cheap, even a "good enough" match triggers continued search
ax = axes[1, 1]
# Satisfaction threshold vs evaluation cost
eval_costs = np.logspace(-1, 3, 50)  # minutes per option
# At high cost (10hrs), you commit to anyone above 60% acceptable
# At low cost (3sec), threshold rises to 95% because "why not check more?"
satisfaction_threshold = 60 + 30 * (1 - eval_costs / (eval_costs + 10))

ax.semilogx(eval_costs, satisfaction_threshold, 'purple', lw=3)
ax.set_title('E. Lower Evaluation Cost → Higher Standards\n(why "good enough" no longer suffices)', fontweight='bold')
ax.set_xlabel('Cost per evaluation (minutes, log scale)')
ax.set_ylabel('Minimum acceptable match (%ile)')
ax.axvline(3/60, color='red', ls='--', lw=1.5, label='Swipe (3 sec)')
ax.axvline(600/60, color='green', ls='--', lw=1.5, label='In-person (10 hrs)')
ax.legend(fontsize=9)
ax.text(1, 75, 'When checking is free,\nstandards rise to unrealistic\nlevels for most people', 
        fontsize=9, color='purple')

# Panel F: Revised mechanism diagram (text)
ax = axes[1, 2]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.text(5, 9.5, 'REVISED MECHANISM', fontsize=12, fontweight='bold', ha='center', color='darkblue')
ax.text(5, 8.5, 'Not just POOL SIZE — it\'s:', fontsize=10, ha='center')

elements = [
    (7.5, "1. ATTENTION CONCENTRATION", "darkred"),
    (6.8, "   Top 20% receive 80% of attention → no urgency", "black"),
    (6.1, "   Bottom 50% receive <5% → resignation/exit", "black"),
    (5.1, "2. COLLAPSED EVALUATION COST", "darkred"),
    (4.4, "   Seconds to evaluate → endless comparison", "black"),
    (3.7, "   Standards inflate beyond realistic level", "black"),
    (2.7, "3. ASYMMETRIC FORCING FUNCTIONS", "darkred"),
    (2.0, "   Bio-clock rescues top/middle women at 31", "black"),
    (1.3, "   But nothing rescues excluded bottom-tier men", "black"),
    (0.3, "→ Pool SIZE is proxy for attention cost collapse", "darkblue"),
]
for y, text, color in elements:
    bold = 'bold' if text[0].isdigit() or text.startswith('→') else 'normal'
    ax.text(0.3, y, text, fontsize=9.5, fontweight=bold, color=color)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'R13_attention_tiers.png'), dpi=200, bbox_inches='tight')
plt.close()
print("  Done.")

# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE R14: Reconciliation wave hypothesis (explaining 2000-2007 plateau)
# Point: Technology shocks don't immediately reduce fertility — they're
# DELAYED until the affected cohort hits bio-clock reconciliation.
# The 2000-2007 "plateau" is the pre-internet cohort's reconciliation wave.
# ═══════════════════════════════════════════════════════════════════════════════
print("Generating R14: Reconciliation wave...")
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(16, 5))

# Panel A: Timeline — pool expansion events vs fertility response
# Urbanization wave: 1970-1990 → affects cohorts born 1950-1970 → reconciliation at 28-30 → fertility effect 1978-2000
# Internet wave: 1995-2010 → affects cohorts born 1970-1985 → reconciliation at 30-32 → fertility effect 2000-2017
# App wave: 2012-2020 → affects cohorts born 1985-2000 → reconciliation at 32-34 → fertility effect 2017-2034

ax = ax1
# Schematic: pool expansion impulse vs delayed fertility response
years_t = np.arange(1970, 2035)

# Pool expansion rate (impulse)
pool_impulse = np.zeros_like(years_t, dtype=float)
pool_impulse[(years_t >= 1970) & (years_t <= 1990)] = 0.3  # urbanization
pool_impulse[(years_t >= 1995) & (years_t <= 2010)] = 0.6  # internet
pool_impulse[(years_t >= 2012) & (years_t <= 2022)] = 1.0  # apps

# Fertility response (delayed by reconciliation lag ~10 years)
from scipy.ndimage import uniform_filter1d
delay = 10  # years from exposure to fertility effect
fert_response = np.zeros_like(years_t, dtype=float)
for i, y in enumerate(years_t):
    if y - delay >= 1970 and y - delay <= 2034:
        idx = np.searchsorted(years_t, y - delay)
        if idx < len(pool_impulse):
            fert_response[i] = pool_impulse[idx]

# Smooth
fert_response = uniform_filter1d(fert_response.astype(float), size=5)

ax.fill_between(years_t, pool_impulse, alpha=0.3, color='blue', label='Pool expansion rate')
ax.plot(years_t, fert_response * 1.5, 'r-', lw=2.5, label='Fertility response (delayed ~10yr)')
ax.axvspan(2000, 2007, alpha=0.1, color='green')
ax.text(2003, 0.9, 'PLATEAU\n(gap between\nwaves)', fontsize=9, color='green', ha='center', fontweight='bold')
ax.set_title('A. Pool Expansion vs Delayed Fertility Response\n(reconciliation lag creates waves)', fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Intensity')
ax.legend(fontsize=9)

# Panel B: Cohort-specific explanation of the plateau
ax = ax2
# The 2000-2007 plateau: 
# - Pre-internet cohort (born ~1965-1972) reconciling at age 30-35 → births 1995-2007
# - These women grew up in moderate-pool environment (city, ~500)
# - Their reconciliation wave SUSTAINED births through 2000-2007
# - Internet cohort (born ~1975-1982) hadn't yet hit reconciliation → no births yet
# - When they finally reconcile (2007-2015), they're older → fewer children → decline resumes

cohort_labels = ['Born 1960-67\n(urbanization)', 'Born 1968-75\n(late urban)', 
                 'Born 1976-83\n(internet)', 'Born 1984-91\n(early app)', 'Born 1992-99\n(full app)']
reconciliation_ages = [27, 29, 31, 33, 34]  # progressively later
achievable_from_age = [2.1, 1.9, 1.6, 1.3, 1.2]  # from biology model
peak_birth_years = [1989, 1999, 2009, 2019, 2028]  # approximate

ax.barh(range(5), achievable_from_age, color=['#2ca02c','#7fbf7f','#ff7f00','#ff4444','#8b0000'],
        edgecolor='black', lw=0.5, height=0.6)
ax.set_yticks(range(5))
ax.set_yticklabels(cohort_labels, fontsize=9)
ax.axvline(2.1, color='gray', ls='--', lw=1)
ax.set_title('B. Expected TFR by Cohort\n(each reconciles later → fewer children)', fontweight='bold')
ax.set_xlabel('Expected completed TFR')

# Add reconciliation age
for i, (age, yr) in enumerate(zip(reconciliation_ages, peak_birth_years)):
    ax.text(achievable_from_age[i] + 0.05, i, f'recon at {age}, peak births ~{yr}', fontsize=8, va='center')

# Panel C: Actual OECD TFR with wave overlay
ax = ax3
import pandas as pd
df_wb = pd.read_csv("/home/salomounp/private/AI/science/birthrate/data/wb_panel.csv")
oecd_codes = ['USA','GBR','DEU','FRA','JPN','KOR','SWE','AUS','CAN','NLD','ESP','ITA',
              'NOR','DNK','FIN','BEL','AUT','CHE','NZL','IRL','PRT','GRC']
oecd_ts = df_wb[df_wb['country_code'].isin(oecd_codes)].groupby('year')['fertility_rate'].mean()

ax.plot(oecd_ts.index, oecd_ts.values, 'k-', lw=2.5)
# Annotate waves
ax.axvspan(1993, 2000, alpha=0.1, color='blue', label='Urban cohort reconciliation')
ax.axvspan(2000, 2008, alpha=0.1, color='green', label='Plateau (between waves)')
ax.axvspan(2008, 2020, alpha=0.1, color='red', label='Internet cohort effect')

ax.set_title('C. OECD TFR with Reconciliation Waves\n(plateau = gap between cohort waves)', fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Mean TFR')
ax.legend(fontsize=8, loc='upper right')
ax.annotate('Urban cohort\nreconciling\n(born 65-72)', xy=(1996, 1.62), fontsize=8, color='blue')
ax.annotate('Internet cohort\nhits wall\n(born 76-83)', xy=(2013, 1.52), fontsize=8, color='red')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'R14_reconciliation_wave.png'), dpi=200, bbox_inches='tight')
plt.close()
print("  Done.")

print("\n=== R13 + R14 GENERATED ===")
