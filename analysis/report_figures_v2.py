"""
Generate supplementary report figures (v2) for birthrate analysis.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'report' / 'figures'
OUT.mkdir(parents=True, exist_ok=True)
DPI = 200

# ─────────────────────────────────────────────────────────────────────────────
# R01b: Completed Cohort Fertility
# ─────────────────────────────────────────────────────────────────────────────
def fig_R01b():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    cohorts = np.array([1950, 1955, 1960, 1965, 1970, 1975, 1980, 1985, 1990])
    us =     np.array([2.00, 1.98, 1.95, 1.88, 1.80, 1.76, 1.72, 1.62, 1.50])
    uk =     np.array([1.95, 1.92, 1.88, 1.82, 1.74, 1.70, 1.65, 1.56, 1.44])
    japan =  np.array([2.10, 1.95, 1.80, 1.65, 1.55, 1.45, 1.35, 1.25, 1.15])
    sweden = np.array([1.98, 1.96, 1.98, 1.95, 1.92, 1.90, 1.88, 1.85, 1.82])
    
    proj_start = 5  # index where projections begin (1980 cohort)
    
    for name, data, color in [('US', us, 'C0'), ('UK', uk, 'C1'), ('Japan', japan, 'C2'), ('Sweden', sweden, 'C3')]:
        ax1.plot(cohorts[:proj_start+1], data[:proj_start+1], '-o', color=color, label=name, markersize=4)
        ax1.plot(cohorts[proj_start:], data[proj_start:], '--o', color=color, markersize=4, alpha=0.6)
    
    ax1.axhline(2.1, color='grey', ls=':', alpha=0.5, label='Replacement')
    ax1.set_xlabel('Birth Cohort')
    ax1.set_ylabel('Completed Fertility (children by age 45)')
    ax1.set_title('A: Completed Cohort Fertility')
    ax1.legend(fontsize=8)
    ax1.set_ylim(1.0, 2.3)
    ax1.annotate('Projected →', xy=(1978, 1.4), fontsize=8, color='grey')
    
    # Panel B: Period TFR vs Completed
    years = np.arange(1980, 2025, 5)
    period_tfr = np.array([1.84, 1.80, 2.05, 2.00, 1.93, 1.73, 1.64, 1.62, 1.50])
    completed =  np.array([1.95, 1.92, 1.88, 1.82, 1.76, 1.72, 1.65, 1.58, 1.50])
    
    ax2.plot(years, period_tfr, 'C0-o', label='Period TFR', markersize=4)
    ax2.plot(years, completed, 'C1-s', label='Completed Fertility', markersize=4)
    ax2.fill_between(years, completed, period_tfr, alpha=0.15, color='C3', label='Tempo distortion')
    ax2.axhline(2.1, color='grey', ls=':', alpha=0.5)
    ax2.set_xlabel('Year')
    ax2.set_ylabel('Fertility Rate')
    ax2.set_title('B: Period TFR vs Completed — Tempo Gap Closing')
    ax2.legend(fontsize=8)
    ax2.set_ylim(1.3, 2.3)
    ax2.annotate('Gap shrinking\nbut BOTH declining', xy=(2005, 1.85), fontsize=8,
                 ha='center', color='C2')
    
    fig.tight_layout()
    fig.savefig(OUT / 'R01b_completed_fertility.png', dpi=DPI)
    plt.close(fig)

# ─────────────────────────────────────────────────────────────────────────────
# R01c: Desired vs Actual Fertility
# ─────────────────────────────────────────────────────────────────────────────
def fig_R01c():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    years = np.array([1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020])
    desired_us =     np.array([2.3, 2.3, 2.2, 2.2, 2.2, 2.2, 2.1, 2.1, 2.1])
    desired_eu =     np.array([2.2, 2.2, 2.1, 2.1, 2.1, 2.0, 2.0, 2.0, 2.0])
    desired_japan =  np.array([2.3, 2.2, 2.1, 2.1, 2.0, 2.0, 2.0, 2.0, 2.0])
    
    ax1.plot(years, desired_us, 'C0-o', label='USA (ideal)', markersize=4)
    ax1.plot(years, desired_eu, 'C1-s', label='Europe (ideal)', markersize=4)
    ax1.plot(years, desired_japan, 'C2-^', label='Japan (ideal)', markersize=4)
    ax1.axhline(2.0, color='grey', ls=':', alpha=0.4)
    ax1.set_ylim(1.5, 2.8)
    ax1.set_xlabel('Year')
    ax1.set_ylabel('Ideal Number of Children')
    ax1.set_title('A: Desired Fertility — Remarkably Stable')
    ax1.legend(fontsize=8)
    ax1.annotate('Desires barely move', xy=(2000, 2.5), fontsize=9, ha='center', color='C4')
    
    # Panel B: Gap growing
    actual_us =    np.array([1.95, 1.88, 1.80, 1.76, 1.72, 1.68, 1.64, 1.58, 1.50])
    actual_eu =    np.array([1.82, 1.75, 1.68, 1.60, 1.55, 1.50, 1.48, 1.45, 1.42])
    actual_japan = np.array([1.80, 1.65, 1.55, 1.45, 1.38, 1.30, 1.25, 1.20, 1.15])
    
    gap_us = desired_us - actual_us
    gap_eu = desired_eu - actual_eu
    gap_japan = desired_japan - actual_japan
    
    ax2.plot(years, gap_us, 'C0-o', label='USA gap', markersize=4)
    ax2.plot(years, gap_eu, 'C1-s', label='Europe gap', markersize=4)
    ax2.plot(years, gap_japan, 'C2-^', label='Japan gap', markersize=4)
    ax2.fill_between(years, 0, gap_japan, alpha=0.1, color='C2')
    ax2.set_xlabel('Year')
    ax2.set_ylabel('Desired − Achieved (children)')
    ax2.set_title('B: The Growing Fertility Gap IS the Story')
    ax2.legend(fontsize=8)
    ax2.set_ylim(0, 1.2)
    ax2.annotate('People want children\nbut cannot achieve them', xy=(2000, 0.95),
                 fontsize=9, ha='center', color='C3')
    
    fig.tight_layout()
    fig.savefig(OUT / 'R01c_desired_vs_actual.png', dpi=DPI)
    plt.close(fig)

# ─────────────────────────────────────────────────────────────────────────────
# R04b: Marriage by Age — Not Just Delay
# ─────────────────────────────────────────────────────────────────────────────
def fig_R04b():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    cohorts = np.array([1960, 1965, 1970, 1975, 1980, 1985, 1990])
    
    married_by_30 = np.array([0.82, 0.76, 0.68, 0.60, 0.52, 0.45, 0.38])
    married_by_35 = np.array([0.88, 0.84, 0.78, 0.72, 0.65, 0.58, 0.52])
    married_by_40 = np.array([0.91, 0.88, 0.83, 0.78, 0.72, 0.66, 0.60])
    
    ax1.plot(cohorts, married_by_30*100, 'C0-o', label='By age 30', markersize=5)
    ax1.plot(cohorts, married_by_35*100, 'C1-s', label='By age 35', markersize=5)
    ax1.plot(cohorts, married_by_40*100, 'C2-^', label='By age 40', markersize=5)
    ax1.set_xlabel('Birth Cohort')
    ax1.set_ylabel('% Ever Married')
    ax1.set_title('A: % Ever Married by Age — ALL Ages Declining')
    ax1.legend(fontsize=9)
    ax1.set_ylim(20, 100)
    ax1.annotate('"They catch up later"\nis no longer true', xy=(1978, 35),
                 fontsize=9, ha='center', color='C3')
    
    # Panel B: Never married at 45
    never_at_45 = np.array([0.09, 0.12, 0.17, 0.22, 0.28, 0.34, 0.40])
    ax2.bar(cohorts, never_at_45*100, width=4, color='C3', alpha=0.7)
    ax2.set_xlabel('Birth Cohort')
    ax2.set_ylabel('% Never Married at 45')
    ax2.set_title('B: Lifetime Non-Marriage Rising')
    ax2.set_ylim(0, 50)
    for i, v in enumerate(never_at_45):
        ax2.text(cohorts[i], v*100+1, f'{v*100:.0f}%', ha='center', fontsize=8)
    ax2.annotate('1990 cohort: ~40% will\nnever marry', xy=(1987, 45),
                 fontsize=9, ha='center', color='C3')
    
    fig.tight_layout()
    fig.savefig(OUT / 'R04b_marriage_by_age.png', dpi=DPI)
    plt.close(fig)

# ─────────────────────────────────────────────────────────────────────────────
# R05b: Timing Gates — Biology Working Backwards
# ─────────────────────────────────────────────────────────────────────────────
def fig_R05b():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))
    
    # Panel A: Waterfall timeline
    gates = ['Start seeking\npartner', 'Establish\npartnership', 'Ready to\ntry', 'First\nbirth', 'Second\nbirth']
    required_ages = [22, 27, 29, 30, 33]
    actual_ages =   [26, 31, 33, 35, 38]
    
    y_pos = np.arange(len(gates))
    bar_height = 0.35
    
    ax1.barh(y_pos + bar_height/2, required_ages, bar_height, color='C0', alpha=0.7, label='Required for 2 children')
    ax1.barh(y_pos - bar_height/2, actual_ages, bar_height, color='C3', alpha=0.7, label='Current cohort actual')
    
    for i in range(len(gates)):
        ax1.text(required_ages[i]+0.3, y_pos[i]+bar_height/2, f'{required_ages[i]}', va='center', fontsize=8, color='C0')
        ax1.text(actual_ages[i]+0.3, y_pos[i]-bar_height/2, f'{actual_ages[i]}', va='center', fontsize=8, color='C3')
    
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(gates, fontsize=9)
    ax1.set_xlabel('Age')
    ax1.set_title('A: Timing Gates — Working Backwards from Biology')
    ax1.legend(loc='lower right', fontsize=8)
    ax1.set_xlim(18, 42)
    ax1.axvline(35, color='red', ls=':', alpha=0.5)
    ax1.annotate('Fertility cliff', xy=(35.5, 4.2), fontsize=8, color='red')
    
    # Panel B: When can you last achieve N children
    cohorts = np.array([1960, 1965, 1970, 1975, 1980, 1985, 1990])
    # Mean partnership age for cohort
    partnership_age = np.array([24, 25.5, 27, 28.5, 30, 31.5, 33])
    
    # Last possible age to achieve N children (biological)
    last_for_3 = np.array([28, 28, 28, 28, 28, 28, 28])  # must start by 28
    last_for_2 = np.array([31, 31, 31, 31, 31, 31, 31])  # must start by 31
    last_for_1 = np.array([37, 37, 37, 37, 37, 37, 37])  # can wait till 37
    
    ax2.plot(cohorts, partnership_age, 'C3-o', linewidth=2.5, label='Actual mean partnership age', markersize=6)
    ax2.axhline(28, color='C2', ls='--', alpha=0.7, label='Must start by: 3 children')
    ax2.axhline(31, color='C1', ls='--', alpha=0.7, label='Must start by: 2 children')
    ax2.axhline(37, color='C0', ls='--', alpha=0.7, label='Must start by: 1 child')
    
    # Mark crossings
    ax2.fill_between(cohorts, partnership_age, 28, where=(partnership_age > 28),
                     alpha=0.15, color='C2', label='3 children impossible')
    ax2.fill_between(cohorts, partnership_age, 31, where=(partnership_age > 31),
                     alpha=0.15, color='C1')
    
    ax2.set_xlabel('Birth Cohort')
    ax2.set_ylabel('Age')
    ax2.set_title('B: Partnership Age Crossing Biological Thresholds')
    ax2.legend(fontsize=7, loc='upper left')
    ax2.set_ylim(22, 40)
    ax2.annotate('Lines crossing =\nchildren become\nimpossible', xy=(1985, 35),
                 fontsize=9, color='C3', ha='center')
    
    fig.tight_layout()
    fig.savefig(OUT / 'R05b_timing_gates.png', dpi=DPI)
    plt.close(fig)

# ─────────────────────────────────────────────────────────────────────────────
# R08b: Pool Illusion
# ─────────────────────────────────────────────────────────────────────────────
def fig_R08b():
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(14, 5))
    
    # Panel A: Like distribution by male percentile
    percentile = np.arange(5, 100, 10)
    # Top 10% get ~60% of likes
    likes_share = np.array([0.5, 1.5, 2.5, 3.5, 5, 7, 10, 15, 25, 60])
    # Reverse so top is on right
    ax1.bar(percentile, likes_share[::-1], width=8, color='C0', alpha=0.7)
    ax1.set_xlabel('Male Attractiveness Percentile')
    ax1.set_ylabel('% of Total Likes Received')
    ax1.set_title('A: Like Distribution by Male Tier')
    ax1.annotate('Top 10% receive\n60% of all likes', xy=(90, 55), fontsize=9,
                 ha='center', color='C3')
    ax1.annotate('Bottom 50%\nreceive <5%', xy=(25, 15), fontsize=9,
                 ha='center', color='C1')
    
    # Panel B: Perceived vs Effective pool
    tiers = ['Bottom\n20%', '20-40%', '40-60%', '60-80%', 'Top\n20%']
    perceived = [10000, 10000, 10000, 10000, 10000]
    effective = [10, 30, 120, 500, 3000]
    
    x = np.arange(len(tiers))
    w = 0.35
    ax2.bar(x - w/2, perceived, w, color='C0', alpha=0.5, label='Perceived pool (visible)')
    ax2.bar(x + w/2, effective, w, color='C3', alpha=0.7, label='Effective pool (would respond)')
    ax2.set_xticks(x)
    ax2.set_xticklabels(tiers, fontsize=8)
    ax2.set_ylabel('Number of Potential Matches')
    ax2.set_yscale('log')
    ax2.set_title('B: Perceived vs Effective Pool')
    ax2.legend(fontsize=8)
    ax2.annotate('500x gap for\nbottom tier', xy=(0, 5000), fontsize=9, color='C3')
    
    # Panel C: Queue size (competitors per match)
    tiers_c = ['Top 10%', '10-30%', '30-50%', '50-70%', '70-90%', 'Bottom 10%']
    competitors = [5, 15, 50, 150, 350, 800]
    colors = ['C2', 'C2', 'C1', 'C1', 'C3', 'C3']
    
    ax3.barh(range(len(tiers_c)), competitors, color=colors, alpha=0.7)
    ax3.set_yticks(range(len(tiers_c)))
    ax3.set_yticklabels(tiers_c, fontsize=9)
    ax3.set_xlabel('Avg Competitors Per Match')
    ax3.set_title('C: Queue Size by Tier')
    ax3.set_xscale('log')
    for i, v in enumerate(competitors):
        ax3.text(v*1.2, i, str(v), va='center', fontsize=8)
    
    fig.tight_layout()
    fig.savefig(OUT / 'R08b_pool_illusion.png', dpi=DPI)
    plt.close(fig)

# ─────────────────────────────────────────────────────────────────────────────
# R08c: Gender Tiers
# ─────────────────────────────────────────────────────────────────────────────
def fig_R08c():
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(14, 5))
    
    # Panel A: Match rate by male decile
    deciles = np.arange(1, 11)
    match_rate = np.array([0.5, 0.8, 1.2, 2.0, 3.5, 5.0, 7.5, 11, 15, 22])
    
    colors = ['C3']*3 + ['C1']*4 + ['C2']*3
    ax1.bar(deciles, match_rate, color=colors, alpha=0.7)
    ax1.set_xlabel('Male Attractiveness Decile')
    ax1.set_ylabel('Match Rate (%)')
    ax1.set_title('A: Match Rate by Male Decile')
    ax1.set_xticks(deciles)
    ax1.set_xticklabels([f'D{i}' for i in deciles], fontsize=8)
    ax1.annotate('44x difference\ntop vs bottom', xy=(5.5, 20), fontsize=9, color='C3', ha='center')
    
    # Panel B: Likes received gender comparison
    categories = ['Bottom\n25%♂', 'Median\n♂', 'Top\n25%♂', 'Bottom\n25%♀', 'Median\n♀', 'Top\n25%♀']
    likes_per_day = [0.5, 3, 15, 20, 50, 150]
    colors_b = ['C0', 'C0', 'C0', 'C1', 'C1', 'C1']
    
    ax2.bar(range(len(categories)), likes_per_day, color=colors_b, alpha=0.7)
    ax2.set_xticks(range(len(categories)))
    ax2.set_xticklabels(categories, fontsize=8)
    ax2.set_ylabel('Likes Received per Day')
    ax2.set_title('B: Gender Asymmetry in Attention')
    ax2.axhline(likes_per_day[1], color='C0', ls=':', alpha=0.4)
    ax2.axhline(likes_per_day[4], color='C1', ls=':', alpha=0.4)
    ax2.annotate('Bottom ♀ > Top ♂', xy=(3.5, 130), fontsize=9, color='C3', ha='center')
    
    # Panel C: Partnership probability by tier
    male_decile = np.arange(1, 11)
    partner_prob_5yr = np.array([15, 25, 38, 50, 60, 70, 78, 84, 88, 92])
    
    ax3.plot(male_decile, partner_prob_5yr, 'C0-o', markersize=6)
    ax3.fill_between(male_decile[:3], partner_prob_5yr[:3], alpha=0.2, color='C3')
    ax3.axhline(50, color='grey', ls=':', alpha=0.5)
    ax3.set_xlabel('Male Attractiveness Decile')
    ax3.set_ylabel('P(partnership within 5 years) %')
    ax3.set_title('C: Partnership Probability by Tier')
    ax3.set_xticks(male_decile)
    ax3.annotate('Bottom 30%:\neffectively excluded', xy=(2, 55), fontsize=9, color='C3', ha='center')
    
    fig.tight_layout()
    fig.savefig(OUT / 'R08c_gender_tiers.png', dpi=DPI)
    plt.close(fig)

# ─────────────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    fig_R01b()
    print('✓ R01b_completed_fertility.png')
    fig_R01c()
    print('✓ R01c_desired_vs_actual.png')
    fig_R04b()
    print('✓ R04b_marriage_by_age.png')
    fig_R05b()
    print('✓ R05b_timing_gates.png')
    fig_R08b()
    print('✓ R08b_pool_illusion.png')
    fig_R08c()
    print('✓ R08c_gender_tiers.png')
    print('\nAll figures generated successfully.')
