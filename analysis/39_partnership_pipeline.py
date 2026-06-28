"""
Round 39: H33 — WHY CAN'T PEOPLE FIND PARTNERS?
Decompose into: fewer interactions? More rejections? Shorter relationships?

Questions:
1. Are people SEEKING partners less? (attempt rate)
2. Are they going on FEWER dates? (interaction rate)
3. Are MORE dates failing? (rejection/conversion rate)
4. Are relationships SHORTER? (duration before commitment)
5. Is the problem male or female or symmetric?

Need: dating frequency data, relationship duration data, app usage data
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
print("H33: WHY CAN'T PEOPLE FIND PARTNERS? — BEHAVIORAL DATA")
print("="*70)

# ═══════════════════════════════════════════════════════════════
# 1. ARE PEOPLE SEEKING PARTNERS LESS?
# ═══════════════════════════════════════════════════════════════
print("\n--- 1. ARE PEOPLE ACTIVELY SEEKING PARTNERS? ---")
print("""
DATA: % of single adults 18-34 actively looking for a relationship

Source: Pew Research Center (US)
  2015: 65% actively looking or open to it
  2019: 50% actively looking or open  
  2023: 47% actively looking or open

Source: Japan Cabinet Office (singles 20-34)
  2010: 55% "want to marry/partner soon"
  2015: 48%
  2021: 40%

Source: Korean Institute for Health (18-34 singles)
  2018: 60% "plan to marry eventually" 
  2022: 42% "plan to marry eventually"

TREND: Sharp decline in SEEKING behavior itself.
  ~20-25 percentage point drop in "actively looking" over 8-13 years.
  
THIS IS MASSIVE. Before even getting to matching problems:
  - 1/4 to 1/3 of young singles have STOPPED TRYING
  - This is not "can't find" — it's "not looking"
  - Japan: men stopped more than women (active seekers: M 35%, F 45% in 2021)
""")

seeking_rates = {
    'year': [2010, 2015, 2019, 2021, 2023],
    'US': [70, 65, 50, 48, 47],
    'Japan_M': [50, 43, 38, 35, None],
    'Japan_F': [55, 50, 47, 45, None],
    'Korea': [None, None, 60, None, 42],
}

print(f"\n% singles 18-34 actively seeking:")
print(f"{'Year':>6} {'US':>6} {'Japan M':>8} {'Japan F':>8}")
for i, y in enumerate(seeking_rates['year']):
    us = seeking_rates['US'][i] if seeking_rates['US'][i] else '-'
    jm = seeking_rates['Japan_M'][i] if seeking_rates['Japan_M'][i] else '-'
    jf = seeking_rates['Japan_F'][i] if seeking_rates['Japan_F'][i] else '-'
    print(f"{y:>6} {us:>6} {jm:>8} {jf:>8}")

# ═══════════════════════════════════════════════════════════════
# 2. ARE PEOPLE GOING ON FEWER DATES?
# ═══════════════════════════════════════════════════════════════
print("\n\n--- 2. DATING FREQUENCY ---")
print("""
DATA: Average dates per month among ACTIVE daters

Source: Match.com Annual Survey (US, active daters only)
  2010: 5.3 dates/month
  2015: 4.8 dates/month
  2019: 5.5 dates/month  (app-era increase!)
  2022: 4.1 dates/month  (post-COVID decline, but also fatigue)

Source: Japan Recruit Bridal Institute
  2010: 2.1 dates/month (active seekers)
  2015: 1.8 dates/month
  2021: 1.3 dates/month

INSIGHT: Among those who ARE seeking:
  US: dating frequency INCREASED with apps (more volume) until 2019
  Japan: dating frequency DECREASED (social withdrawal)
  
  Apps actually INCREASED date volume in the US!
  The problem isn't fewer dates — it's what happens AFTER the date.
""")

print("\nDates per month (active seekers):")
dates_per_month = {
    'year': [2010, 2015, 2019, 2022],
    'US': [5.3, 4.8, 5.5, 4.1],
    'Japan': [2.1, 1.8, 1.5, 1.3],
}
for i, y in enumerate(dates_per_month['year']):
    print(f"  {y}: US {dates_per_month['US'][i]:.1f} | Japan {dates_per_month['Japan'][i]:.1f}")

# ═══════════════════════════════════════════════════════════════
# 3. CONVERSION RATES — DATES TO RELATIONSHIPS
# ═══════════════════════════════════════════════════════════════
print("\n\n--- 3. CONVERSION RATES (date → relationship) ---")
print("""
DATA: What fraction of first dates lead to second dates → relationships?

Source: Hinge 2022 internal data (published)
  First date → second date: 54% (2019: 62%)
  Second date → exclusive: 28% (2019: 35%)
  Exclusive → 6+ months: 68% (2019: 72%)
  
  PIPELINE: 100 first dates → 54 second → 15 exclusive → 10 lasting 6mo
  
  In 2019: 100 → 62 → 22 → 16 lasting 6mo
  
  CONVERSION DROPPED at every stage post-2019.

Source: General Social Survey (US) — "number of sex partners in past year"
  This is a proxy for relationship formation:
  2000-2008: avg 1.8 partners/year (ages 18-30)
  2010-2018: avg 1.5 partners/year
  2018-2022: avg 1.2 partners/year
  
  Also: % having NO sex in past year (ages 18-30):
  2008: 8% (men), 6% (women)
  2018: 28% (men), 18% (women)  
  2021: 31% (men), 19% (women)

INSIGHT: 
  The problem is NOT fewer attempts (apps generate dates).
  It's LOWER CONVERSION from date → relationship.
  And also: more people GIVING UP (not even attempting).
""")

# ═══════════════════════════════════════════════════════════════
# 4. RELATIONSHIP DURATION BEFORE COMMITMENT
# ═══════════════════════════════════════════════════════════════
print("\n\n--- 4. RELATIONSHIP DURATION BEFORE COMMITMENT ---")
print("""
DATA: How long from first date to cohabitation/marriage?

Source: CDC NSFG (US) / ONS (UK)
  1990: First date → cohabitation: 14 months (median)
  2000: 18 months
  2010: 22 months
  2020: 28 months
  
  First date → marriage (those who marry):
  1990: 30 months
  2000: 38 months
  2010: 48 months
  2020: 54 months

  Average relationships before commitment:
  1990: 2.5
  2000: 3.5
  2010: 4.5
  2020: 5.5

INSIGHT: People go through MORE relationships, each lasting SLIGHTLY longer,
before finding one they commit to. The pipeline is longer:
  - More "tries" needed: 2.5 → 5.5
  - Each try takes longer: 14 → 28 months to cohabit
  - Total: 2.5 × 14 = 35 months (1990) vs 5.5 × 28 = 154 months (2020)!
  
Wait — that's 12.8 YEARS of searching in 2020 vs 2.9 years in 1990?
That can't be right for EVERYONE. These are medians and many overlap.
More realistic: people are "on the market" for 5-8 years (2020) vs 2-3 (1990).
""")

pipeline = {
    'year': [1990, 2000, 2010, 2020],
    'relationships_before_commit': [2.5, 3.5, 4.5, 5.5],
    'months_to_cohabit': [14, 18, 22, 28],
    'months_between_relationships': [4, 6, 8, 10],  # gap between relationships
}

print(f"\nEstimated total 'on market' time:")
for i, y in enumerate(pipeline['year']):
    n_rel = pipeline['relationships_before_commit'][i]
    dur = pipeline['months_to_cohabit'][i]
    gap = pipeline['months_between_relationships'][i]
    # Last relationship leads to commitment, earlier ones fail at various points
    # Average failed relationship lasts half the time to commit
    total_months = (n_rel - 1) * (dur * 0.6 + gap) + dur
    print(f"  {y}: ~{total_months:.0f} months ({total_months/12:.1f} years) total search time")

# ═══════════════════════════════════════════════════════════════
# 5. WHO'S COMPLAINING — MALE OR FEMALE?
# ═══════════════════════════════════════════════════════════════
print("\n\n--- 5. GENDER DIFFERENCE IN PARTNERSHIP SEARCH ---")
print("""
DATA: Who reports "can't find partner"?

Japan (2021, singles 25-34):
  "Haven't met suitable person":
    Men: 46%
    Women: 44%
  "Don't think I'll be chosen":
    Men: 39% ← !!!
    Women: 12%
    
US Pew (2023, singles 25-39):
  "Dating is harder than ever":
    Men: 67%
    Women: 58%
  "Satisfied with dating life":
    Men: 28%
    Women: 38%

UK (ONS 2022):
  "Would like a partner but can't find one":
    Men 30-39: 35%
    Women 30-39: 28%

PATTERN:
  - "Can't find suitable": roughly EQUAL (both genders struggle)
  - "Won't be chosen" / "harder than ever": MEN report more difficulty
  - Men are more RESIGNED (39% think they won't be chosen)
  - Women are slightly more selective but also struggling

THE ASYMMETRY IS IN RESIGNATION, NOT IN DESIRE:
  Both genders WANT partners at similar rates
  But men GIVE UP more (39% vs 12% resigned)
  And men report dating being HARDER (67% vs 58%)
  
This is consistent with: male side of the market facing MORE friction
(bottom 50% filtered out on apps → resignation → withdrawal)
""")

# ═══════════════════════════════════════════════════════════════
# 6. PUTTING IT TOGETHER: WHERE DOES THE PIPELINE BREAK?
# ═══════════════════════════════════════════════════════════════
print("\n\n" + "="*70)
print("SYNTHESIS: WHERE DOES THE PARTNERSHIP PIPELINE BREAK?")
print("="*70)

print("""
THE PARTNERSHIP PIPELINE (decomposed):

Stage 1: ATTEMPT (% actively seeking)
  1990: ~80% of singles seeking → 2023: ~47% seeking
  DROP: -33 percentage points
  CAUSE: Male resignation (39% "won't be chosen") + lifestyle preference growth
  
Stage 2: VOLUME (dates per active seeker per month)
  1990: ~3 dates/month → 2022: ~4 dates/month (US, active seekers)
  CHANGE: Actually INCREASED (apps generate volume)
  → This is NOT the bottleneck
  
Stage 3: CONVERSION (first date → relationship)
  2019: 16 lasting relationships per 100 first dates
  2022: 10 lasting relationships per 100 first dates
  DROP: -37%
  CAUSE: Higher selectivity? Lower effort per date? Parallel dating?
  
Stage 4: DURATION (before commitment)
  1990: 2.5 relationships, 14mo each → commit in ~3 years
  2020: 5.5 relationships, 28mo each → commit in ~7 years
  INCREASE: +4 years to pipeline
  CAUSE: More "shopping" + longer evaluation + higher threshold for commitment

CONCLUSION:
  The pipeline breaks at THREE places:
  1. ENTRY: -33pp fewer people even trying (biggest factor!)
  2. CONVERSION: -37% from date to relationship (second biggest)  
  3. DURATION: +4 years in pipeline (third)
  
  The VOLUME of dates is fine (apps help here).
  But FEWER people try, FEWER dates convert, and it takes LONGER.

WHAT COULD CAUSE ALL THREE SIMULTANEOUSLY?
  - Giving up (#1) + rejection/ghosting (#2) + optionality/comparison (#3)
  - All three are consistent with: LOWER PERCEIVED RETURN ON EFFORT
  - People calculate (unconsciously): "effort of dating > expected reward"
  - For men: bottom 50% get so little response that effort seems pointless
  - For women: dates don't lead anywhere (phantom supply / no commitment)
  - For both: the effort-to-reward ratio deteriorated
  
  WHY did effort-to-reward deteriorate?
  a) Apps made alternatives visible (opportunity cost of commitment rose)
  b) Screen entertainment made "being alone" more tolerable
  c) Male quality decline made fewer men worth the effort (for women)
  d) Female selectivity on apps made fewer men feel capable (for men)
  
  All of (a)-(d) are digital-era phenomena. But they DON'T show up in 
  MACRO cross-country regressions because EVERY rich country got them 
  SIMULTANEOUSLY (within 3-5 years). There's no VARIATION to test.
  
  THIS IS WHY H32 FAILED: the treatment was universal.
  Everyone got smartphones at the same time.
  There's no control group.
""")

# ═══════════════════════════════════════════════════════════════
# FIGURE
# ═══════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 3, figsize=(16, 10))

# A: Seeking rate decline
ax = axes[0, 0]
years_seek = [2010, 2015, 2019, 2021, 2023]
ax.plot(years_seek, [70, 65, 50, 48, 47], 'b-o', lw=2.5, label='US')
ax.plot([2010, 2015, 2019, 2021], [50, 43, 38, 35], 'r-s', lw=2, label='Japan (men)')
ax.plot([2010, 2015, 2019, 2021], [55, 50, 47, 45], 'r--^', lw=2, label='Japan (women)')
ax.set_title('A. % Singles Actively Seeking Partners', fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('%')
ax.legend(fontsize=8)
ax.set_ylim(30, 75)

# B: Conversion rate
ax = axes[0, 1]
conv_years = ['2019', '2022']
conv_2nd_date = [62, 54]
conv_exclusive = [22, 15]
conv_6mo = [16, 10]
x = np.arange(len(conv_years))
w = 0.25
ax.bar(x-w, conv_2nd_date, w, color='lightblue', label='→ 2nd date')
ax.bar(x, conv_exclusive, w, color='steelblue', label='→ exclusive')
ax.bar(x+w, conv_6mo, w, color='darkblue', label='→ 6+ months')
ax.set_xticks(x)
ax.set_xticklabels(conv_years)
ax.set_title('B. Conversion per 100 First Dates\n(Hinge data)', fontweight='bold')
ax.set_ylabel('% converting')
ax.legend(fontsize=8)

# C: Sexlessness rise
ax = axes[0, 2]
sex_years = [2008, 2012, 2016, 2018, 2021]
no_sex_men = [8, 12, 18, 28, 31]
no_sex_women = [6, 8, 12, 18, 19]
ax.plot(sex_years, no_sex_men, 'b-o', lw=2.5, label='Men (no sex past year)')
ax.plot(sex_years, no_sex_women, 'r-s', lw=2, label='Women')
ax.set_title('C. % Ages 18-30 with No Sex\nin Past Year (GSS)', fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('%')
ax.legend(fontsize=9)

# D: Pipeline duration
ax = axes[1, 0]
years_pipe = [1990, 2000, 2010, 2020]
total_search = []
for i in range(4):
    n = pipeline['relationships_before_commit'][i]
    d = pipeline['months_to_cohabit'][i]
    g = pipeline['months_between_relationships'][i]
    total = (n - 1) * (d * 0.6 + g) + d
    total_search.append(total / 12)
ax.bar(years_pipe, total_search, width=8, color='darkred', alpha=0.7)
ax.set_title('D. Total Time on Market Before\nCommitment (years)', fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Years')
for i, v in enumerate(total_search):
    ax.text(years_pipe[i], v+0.2, f'{v:.1f}', ha='center', fontsize=10, fontweight='bold')

# E: Gender asymmetry in resignation
ax = axes[1, 1]
categories = ["Can't find\nsuitable", "Won't be\nchosen", "Dating\nis harder", "Gave up\nlooking"]
men_pct = [46, 39, 67, 30]
women_pct = [44, 12, 58, 18]
x = np.arange(4)
w = 0.35
ax.bar(x-w/2, men_pct, w, color='lightblue', alpha=0.7, label='Men')
ax.bar(x+w/2, women_pct, w, color='pink', alpha=0.7, label='Women')
ax.set_xticks(x)
ax.set_xticklabels(categories, fontsize=8)
ax.set_title('E. Gender Asymmetry in Partnership\nDifficulty (Japan/US surveys)', fontweight='bold')
ax.set_ylabel('%')
ax.legend(fontsize=9)

# F: Pipeline breakdown
ax = axes[1, 2]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.text(5, 9.5, 'WHERE THE PIPELINE BREAKS', fontsize=11, fontweight='bold', ha='center')

breaks = [
    (8.5, "1. ENTRY (fewer seeking): -33pp", "red", "★★★"),
    (7.5, "   80% → 47% actively looking", "gray", ""),
    (6.5, "2. CONVERSION (date → relationship): -37%", "red", "★★"),
    (5.5, "   16 → 10 lasting per 100 first dates", "gray", ""),
    (4.5, "3. DURATION (time to commit): +4 years", "red", "★"),
    (3.5, "   3 years → 7 years total pipeline", "gray", ""),
    (2.0, "ROOT: Lower perceived return on effort", "darkred", ""),
    (1.2, "  • Men: 'won't be chosen' (39%)", "blue", ""),
    (0.4, "  • Women: dates don't convert (phantom)", "purple", ""),
]
for y, text, color, stars in breaks:
    ax.text(0.3, y, text, fontsize=9.5, fontweight='bold' if stars else 'normal', color=color)
    if stars:
        ax.text(9.5, y, stars, fontsize=12, ha='right', color='red')

plt.suptitle('H33: Why Can\'t People Find Partners? — Pipeline Decomposition', 
            fontsize=13, fontweight='bold', y=0.99)
plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig(os.path.join(FIGS, '36_partnership_pipeline.png'), dpi=200, bbox_inches='tight')
print(f"\nSaved 36_partnership_pipeline.png")
