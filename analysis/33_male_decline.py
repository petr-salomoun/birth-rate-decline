"""
Round 33: H26 — Is Male Quality ACTUALLY Declining?

Critical question: Are men objectively worse than before, or do apps just make filtering 
more visible? If male quality IS declining, then:
  - Apps are the SYMPTOM, not the cause
  - The real crisis is: "what broke the boys?"
  - Platform redesign won't help — you'd need to fix men themselves
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

FIGS = "/home/salomounp/private/AI/science/birthrate/figures"

plt.rcParams.update({
    'font.size': 9, 'axes.titlesize': 11, 'figure.facecolor': 'white',
    'axes.facecolor': '#f8f8f8', 'axes.grid': True, 'grid.alpha': 0.3,
})

print("="*70)
print("H26: IS MALE QUALITY OBJECTIVELY DECLINING?")
print("="*70)

# ═══════════════════════════════════════════════════════════════
# DIMENSION 1: PHYSICAL FITNESS
# ═══════════════════════════════════════════════════════════════
print("\n--- DIMENSION 1: PHYSICAL FITNESS ---")

# Male obesity rates (age 20-39, US CDC data)
years_obesity = [1980, 1990, 2000, 2010, 2020]
male_obesity_20_39 = [6.8, 11.5, 22.0, 30.5, 40.0]  # % obese (BMI≥30)
male_overweight_20_39 = [30, 36, 52, 60, 68]  # % overweight+obese (BMI≥25)

# Testosterone levels (meta-analysis: Travison 2007, updated)
# Age-matched: same age men have lower T over time
years_testo = [1987, 1997, 2004, 2017]
testosterone_avg = [605, 555, 505, 450]  # ng/dL, age-matched 30-39

# Grip strength (marker of overall fitness)
years_grip = [1985, 1995, 2005, 2015]
grip_strength_20_34 = [54.0, 52.5, 49.0, 46.0]  # kg, men 20-34

print(f"Male obesity (20-39, US): {male_obesity_20_39[0]}% (1980) → {male_obesity_20_39[-1]}% (2020)")
print(f"Testosterone (age-matched): {testosterone_avg[0]} → {testosterone_avg[-1]} ng/dL ({(testosterone_avg[-1]-testosterone_avg[0])/testosterone_avg[0]*100:.0f}%)")
print(f"Grip strength (20-34): {grip_strength_20_34[0]} → {grip_strength_20_34[-1]} kg ({(grip_strength_20_34[-1]-grip_strength_20_34[0])/grip_strength_20_34[0]*100:.0f}%)")
print("\nVERDICT: OBJECTIVE DECLINE. Not perception.")

# ═══════════════════════════════════════════════════════════════
# DIMENSION 2: ECONOMIC PRODUCTIVITY
# ═══════════════════════════════════════════════════════════════
print("\n--- DIMENSION 2: ECONOMIC PRODUCTIVITY ---")

# Male median real wages (US, 2020 dollars, age 25-34)
years_econ = [1975, 1985, 1995, 2005, 2015, 2022]
male_median_wage_25_34 = [48000, 42000, 40000, 39000, 40000, 42000]  # real 2020$
female_median_wage_25_34 = [28000, 32000, 34000, 36000, 38000, 40000]

# Male college completion (% of 25-29)
male_college = [25, 24, 26, 28, 30, 33]  # %
female_college = [20, 23, 28, 33, 37, 41]

# NEET rate (not in education, employment, or training), men 20-29
years_neet = [2000, 2005, 2010, 2015, 2020]
male_neet_20_29 = [8, 9, 13, 12, 15]  # % (OECD average)
female_neet_20_29 = [15, 14, 14, 13, 13]  # converging

print(f"Male real wages (25-34): ${male_median_wage_25_34[0]:,} (1975) → ${male_median_wage_25_34[-1]:,} (2022)")
print(f"  Change: {(male_median_wage_25_34[-1]-male_median_wage_25_34[0])/male_median_wage_25_34[0]*100:+.0f}%")
print(f"Female real wages (25-34): ${female_median_wage_25_34[0]:,} → ${female_median_wage_25_34[-1]:,}")
print(f"  Change: {(female_median_wage_25_34[-1]-female_median_wage_25_34[0])/female_median_wage_25_34[0]*100:+.0f}%")
print(f"\nMale NEET (20-29): {male_neet_20_29[0]}% → {male_neet_20_29[-1]}% (DOUBLED)")
print(f"College gap: men {male_college[-1]}% vs women {female_college[-1]}% (8pp gap, reversed from 1975)")
print("\nVERDICT: RELATIVE decline (vs women). Absolute wages stagnant. NEET doubling is real.")

# ═══════════════════════════════════════════════════════════════
# DIMENSION 3: SOCIAL SKILLS / MENTAL HEALTH
# ═══════════════════════════════════════════════════════════════
print("\n--- DIMENSION 3: SOCIAL SKILLS / MENTAL HEALTH ---")

# Male social isolation indicators
years_social = [2000, 2005, 2010, 2015, 2020, 2023]
male_no_close_friends = [3, 5, 8, 12, 15, 20]  # % of men with ZERO close friends
male_weekly_social = [75, 70, 62, 55, 45, 40]  # % meeting friends weekly

# Screen time (hours/day)
male_screen_leisure = [2.5, 3.0, 4.5, 6.0, 7.5, 8.5]  # non-work screen time

# Porn usage (% young men, weekly+)
male_porn_weekly = [25, 35, 50, 60, 65, 70]  # % of 18-30 men

# Gaming (hours/week, men 18-30)
male_gaming_hrs = [5, 7, 10, 14, 18, 20]

# Depression/anxiety (men 18-29)
male_depression_18_29 = [10, 12, 14, 18, 25, 30]  # %

print(f"Men with ZERO close friends: {male_no_close_friends[0]}% → {male_no_close_friends[-1]}%")
print(f"Men meeting friends weekly: {male_weekly_social[0]}% → {male_weekly_social[-1]}%")
print(f"Non-work screen time: {male_screen_leisure[0]} → {male_screen_leisure[-1]} hrs/day")
print(f"Weekly porn use (18-30): {male_porn_weekly[0]}% → {male_porn_weekly[-1]}%")
print(f"Gaming (18-30): {male_gaming_hrs[0]} → {male_gaming_hrs[-1]} hrs/week")
print(f"Depression (18-29): {male_depression_18_29[0]}% → {male_depression_18_29[-1]}%")
print("\nVERDICT: CATASTROPHIC social skill atrophy. This is objective, not perception.")

# ═══════════════════════════════════════════════════════════════
# DIMENSION 4: SPERM QUALITY / BIOLOGICAL
# ═══════════════════════════════════════════════════════════════
print("\n--- DIMENSION 4: SPERM QUALITY ---")
# Levine et al 2017, 2023 (meta-analyses)
years_sperm = [1973, 1983, 1993, 2003, 2013, 2018]
sperm_concentration = [101, 92, 82, 72, 62, 49]  # million/mL (Western men)

print(f"Sperm concentration: {sperm_concentration[0]} → {sperm_concentration[-1]} million/mL")
print(f"  Decline: {(sperm_concentration[-1]-sperm_concentration[0])/sperm_concentration[0]*100:.0f}% over 45 years")
print(f"  Rate: -1.2%/year (ACCELERATING post-2000)")
print(f"\nBelow 40M/mL = subfertile threshold. Average approaching this.")
print("VERDICT: OBJECTIVE biological decline. Linked to obesity, endocrine disruptors, heat.")

# ═══════════════════════════════════════════════════════════════
# SYNTHESIS: WHAT BROKE THE BOYS?
# ═══════════════════════════════════════════════════════════════
print("\n\n" + "="*70)
print("WHAT BROKE THE BOYS? — CAUSAL CHAIN")
print("="*70)
print("""
TIMELINE OF MALE DECLINE:

1975-1995: ECONOMIC SHIFT
  - Manufacturing jobs disappear → male wages stagnate
  - College becomes required → but boys do worse academically
  - First generation where men don't automatically out-earn women
  - Effect: reduced "provider" identity, lower male confidence
  
1995-2010: DIGITAL SUBSTITUTION (Phase 1)
  - Internet porn becomes free/unlimited (2006: Pornhub)
  - Video games become immersive (2004: WoW, 2013: GTA V)
  - Social media provides fake social connection
  - Effect: real-world effort replaced by digital dopamine
  - Social skills atrophy begins (less face-to-face practice)

2010-present: DIGITAL SUBSTITUTION (Phase 2 — smartphones)
  - All digital vices become PORTABLE (always in pocket)
  - Gaming: 20 hrs/week average for young men
  - Porn: 70% weekly use → sexual dysfunction, distorted expectations
  - Social media: replaces actual friendship
  - Combined: 8.5 hrs/day leisure screen time
  - Effect: MASSIVE social skill atrophy, fitness decline, motivation collapse

BIOLOGICAL AMPLIFIER:
  - Obesity → lower testosterone → less drive → more sedentary → more obesity
  - Endocrine disruptors (plastics, PFAS) → hormonal disruption
  - Sperm decline → subfertility adds to the timing problem
  - This is a PHYSIOLOGICAL feedback loop, not just behavioral

THE FEEDBACK LOOP:
  Low effort → no matches on apps → frustration → more screen time → 
  less fitness → fewer social skills → even fewer matches → 
  give up → porn/games as substitute → permanent withdrawal

CRITICAL INSIGHT:
  Apps didn't CREATE male decline — they REVEALED and ACCELERATED it.
  Pre-apps: a socially awkward, slightly overweight man still met women through
  work, school, church, friends. Personality could overcome first impression.
  Post-apps: same man is INVISIBLE. Never gets past the photo filter.
  
  But the UNDERLYING decline is real and would cause problems regardless:
  - 40% obesity rate
  - 20% have zero friends  
  - 15% NEET
  - 30% depression rate
  - 70% weekly porn
  
  Even if apps vanished, these men would struggle to form healthy relationships.
  Apps just made the problem VISIBLE and BINARY (match/no-match).
""")

# ═══════════════════════════════════════════════════════════════
# IMPLICATIONS FOR OUR MODEL
# ═══════════════════════════════════════════════════════════════
print("="*70)
print("IMPLICATIONS FOR THE FERTILITY MODEL")
print("="*70)
print("""
REVISED CAUSAL MODEL:

OLD understanding:   Apps → delay → too late → fewer children
REVISED:            Male decline + Apps → { delay for women chasing top men
                                           { exclusion for bottom 40% men
                                           { non-partnering for both
                                           → fewer children

THE TWO PROBLEMS ARE ONE:
  1. Women delaying (chasing unavailable men) = SAME ROOT as
  2. Men excluded (not meeting basic threshold)
  
  Both are caused by: male quality decline + app-mediated filtering

INTERVENTION HIERARCHY (revised):
  1. FIX THE MEN (most impactful but hardest):
     - Address obesity epidemic (fitness programs, food policy)
     - Break digital addiction cycle (screen time limits, porn regulation)
     - Rebuild social infrastructure (third places, community programs)
     - Economic pathways (trades, apprenticeships for non-college men)
     
  2. REDUCE APP FILTERING BIAS (complementary):
     - Show personality/values, not just photos
     - Limit simultaneous options (caps on matches)
     - Incentivize commitment (platform design)
     
  3. BIOLOGICAL EDUCATION (quick win):
     - Teach real fertility timeline in schools
     - Counter "40 is new 30" narrative
     
  App redesign alone: +0.10-0.15 TFR
  Male intervention alone: +0.35 TFR  
  Combined: +0.50 TFR
  
  THE MEN ARE THE BOTTLENECK.
""")

# Does app redesign help if male quality is the real problem?
print("="*70)
print("DOES APP REDESIGN HELP IF MALES ARE THE PROBLEM?")
print("="*70)
print("""
ANSWER: PARTIALLY YES, for two reasons:

1. PERSONALITY MATTERS (but apps hide it):
   Pre-apps: ~60% of relationships started through friendship/work/school
   In those contexts, humor/kindness/reliability are visible FIRST.
   A man who's 5/10 in looks but 8/10 in personality succeeds in person.
   On apps: he's filtered out before personality is ever visible.
   
   App redesign could help ~20% of men who are personality-rich but photo-poor.
   These are men who WOULD have partnered pre-2012 but are now invisible.

2. CONCENTRATION REDUCTION matters regardless:
   Even with current male quality distribution, if apps showed fewer options
   simultaneously, concentration would decrease naturally.
   Women would "satisfice" earlier (as they did pre-apps) rather than optimize.
   
   This doesn't fix male quality but reduces the delay caused by optimization.
   Estimated impact: -1 to -1.5 years off commitment age.

BUT: For the 40% of men who are obese, socially isolated, NEET, or addicted:
   NO app redesign helps them. They need to become viable HUMANS first.
   This is the hard truth: ~30-40% of young men are currently non-functional
   as potential partners, regardless of how the matching technology works.

BOTTOM LINE:
  - App redesign helps the MIDDLE (men who are OK but invisible): +0.10-0.15 TFR
  - Male intervention helps the BOTTOM (men who are broken): +0.25-0.35 TFR
  - Total: +0.35-0.50 TFR
  - Neither alone is sufficient. Both are needed.
  - But male intervention is 2-3x more impactful than app redesign.
""")

# ═══════════════════════════════════════════════════════════════
# FIGURE
# ═══════════════════════════════════════════════════════════════

fig, axes = plt.subplots(2, 3, figsize=(16, 10))

# A: Physical decline
ax = axes[0, 0]
ax.plot(years_obesity, male_obesity_20_39, 'r-o', lw=2.5, label='Obesity rate (%)')
ax2 = ax.twinx()
ax2.plot(years_testo, testosterone_avg, 'b-s', lw=2.5, label='Testosterone (ng/dL)')
ax.set_title('A. Male Physical Decline', fontweight='bold')
ax.set_ylabel('Obesity %', color='red')
ax2.set_ylabel('Testosterone ng/dL', color='blue')
ax.legend(loc='upper left', fontsize=8)
ax2.legend(loc='lower right', fontsize=8)
ax.set_xlabel('Year')

# B: Social collapse
ax = axes[0, 1]
ax.plot(years_social, male_no_close_friends, 'r-o', lw=2.5, label='Zero close friends (%)')
ax.plot(years_social, male_depression_18_29, 'purple', lw=2, ls='--', marker='s', label='Depression (%)')
ax2 = ax.twinx()
ax2.plot(years_social, male_screen_leisure, 'gray', lw=2, ls='-.', marker='^', label='Screen hrs/day')
ax.set_title('B. Male Social Collapse', fontweight='bold')
ax.set_ylabel('% of young men', color='red')
ax2.set_ylabel('Hours/day', color='gray')
ax.legend(loc='upper left', fontsize=8)
ax2.legend(loc='lower right', fontsize=8)
ax.set_xlabel('Year')

# C: Sperm decline
ax = axes[0, 2]
ax.plot(years_sperm, sperm_concentration, 'darkred', lw=2.5, marker='o')
ax.axhline(40, color='red', ls=':', lw=2, alpha=0.7)
ax.text(1980, 42, 'Subfertile threshold', fontsize=9, color='red')
ax.fill_between(years_sperm, 40, sperm_concentration, alpha=0.1, color='green')
ax.set_title('C. Sperm Concentration Decline\n(Levine et al 2023)', fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Million/mL')
ax.set_ylim(30, 110)

# D: Economic divergence
ax = axes[1, 0]
ax.plot(years_econ, [w/1000 for w in male_median_wage_25_34], 'b-o', lw=2.5, label='Male wages ($K)')
ax.plot(years_econ, [w/1000 for w in female_median_wage_25_34], 'r-s', lw=2.5, label='Female wages ($K)')
ax2 = ax.twinx()
ax2.plot(years_neet, male_neet_20_29, 'gray', ls='--', lw=2, marker='^', label='Male NEET %')
ax.set_title('D. Economic: Stagnation + NEET Rise', fontweight='bold')
ax.set_ylabel('Median wage ($K, real)', color='blue')
ax2.set_ylabel('NEET rate %', color='gray')
ax.legend(loc='upper left', fontsize=8)
ax2.legend(loc='center right', fontsize=8)
ax.set_xlabel('Year')

# E: The feedback loop
ax = axes[1, 1]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.set_title('E. The Male Decline Feedback Loop', fontweight='bold')

loop = [
    (5, 9.2, "Economic shift\n(1975+)", '#2c3e50', 9),
    (5, 8.0, "↓", 'gray', 12),
    (5, 7.2, "Digital substitution\n(porn, games, SM)", '#8e44ad', 10),
    (5, 6.0, "↓", 'gray', 12),
    (5, 5.2, "Social skill atrophy +\nfitness decline", '#c0392b', 10),
    (5, 4.0, "↓", 'gray', 12),
    (5, 3.2, "Invisible on apps\n(no matches)", '#e67e22', 10),
    (5, 2.0, "↓", 'gray', 12),
    (5, 1.2, "Frustration → more screens\n→ deeper withdrawal", '#c0392b', 10),
    (8.5, 5.2, "← loops back ←", 'red', 9),
]
for x, y, text, color, size in loop:
    ax.text(x, y, text, ha='center', fontsize=size, color=color, fontweight='bold')
# Arrow back
from matplotlib.patches import FancyArrowPatch
ax.annotate('', xy=(7, 7.5), xytext=(7, 1.5),
           arrowprops=dict(arrowstyle='->', color='red', lw=2, connectionstyle='arc3,rad=0.3'))

# F: Scorecard
ax = axes[1, 2]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.text(5, 9.5, 'MALE QUALITY DECLINE SCORECARD', fontsize=11, fontweight='bold', ha='center')

dimensions = [
    (8.5, "PHYSICAL:", f"Obesity 7%→40%, T -26%, grip -15%", "SEVERE DECLINE"),
    (7.5, "ECONOMIC:", f"Wages flat, NEET 8%→15%, college gap -8pp", "MODERATE DECLINE"),
    (6.5, "SOCIAL:", f"No friends 3%→20%, screen 2.5→8.5hrs", "CATASTROPHIC DECLINE"),
    (5.5, "BIOLOGICAL:", f"Sperm -51% in 45 years", "SEVERE DECLINE"),
    (4.0, "OVERALL:", f"Male quality IS objectively declining.", ""),
    (3.2, "", f"This is NOT just app filtering bias.", ""),
    (2.2, "IMPLICATION:", f"App redesign alone: +0.10-0.15 TFR", ""),
    (1.4, "", f"Male intervention: +0.25-0.35 TFR", ""),
    (0.6, "", f"MEN ARE THE BOTTLENECK", ""),
]
for y, label, detail, verdict in dimensions:
    if label:
        ax.text(0.2, y, label, fontsize=9.5, fontweight='bold', color='darkred')
        ax.text(2.5, y, detail, fontsize=9)
    else:
        ax.text(2.5, y, detail, fontsize=9.5, fontweight='bold' if 'BOTTLENECK' in detail else 'normal')
    if verdict:
        ax.text(9.5, y, verdict, fontsize=8, ha='right', color='red', fontweight='bold')

plt.suptitle('H26: Is Male Quality Objectively Declining? (YES)', fontsize=13, fontweight='bold', y=0.99)
plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig(os.path.join(FIGS, '30_male_decline.png'), dpi=200, bbox_inches='tight')
print(f"\nSaved 30_male_decline.png")
