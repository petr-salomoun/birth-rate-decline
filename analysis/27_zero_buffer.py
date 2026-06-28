"""
Round 25: Variance and the Backward Model

Key insight: The AVERAGE timeline (first child at 31.75) technically works for 2 children.
But it has ZERO BUFFER. Any deviation from the sunny-day plan = failure.

H19: Model the variance - what are the common disruptions and their probabilities?
H20: Backward model - work from "2 children achieved" back to required start.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats as scipy_stats
import os

FIGS = "/home/salomounp/private/AI/science/birthrate/figures"

plt.rcParams.update({
    'font.size': 10, 'axes.titlesize': 12, 'figure.facecolor': 'white',
    'axes.facecolor': '#f8f8f8', 'axes.grid': True, 'grid.alpha': 0.3,
})

# ═══════════════════════════════════════════════════════════════
# H20: BACKWARD MODEL FOR 2-CHILD PLAN
# Work backward from biology to required start
# ═══════════════════════════════════════════════════════════════

# Biology constraints for 2nd child:
# - Fertility declines with age (fecundity, miscarriage)
# - IVF success drops off cliff after 38
# - Realistic "last safe" 2nd child conception: ~37 (birth at 38)
#   Even this is optimistic - many would say 35.

# Working backward from 2nd child birth at different ages:
# 2nd child born at age X requires:
#   - Conception: X - 0.75 (9 months pregnancy)
#   - Trying for 2nd: depends on age (6-18 months)
#   - Spacing after 1st: minimum 18-24 months (recovery, breastfeeding, practical)
#   - 1st child born: X - 0.75 - trying - spacing
#   - Therefore 1st child born at: X - 3 to X - 4 years (depending on age-related trying time)

def time_to_conceive(age):
    """Average months to conceive at given age (natural, no IVF)"""
    if age < 30: return 6
    elif age < 33: return 6 + (age-30)*2  # 6-12
    elif age < 35: return 12 + (age-33)*3  # 12-18
    elif age < 37: return 18 + (age-35)*6  # 18-30
    elif age < 39: return 30 + (age-37)*9  # 30-48
    else: return 48 + (age-39)*12  # likely IVF territory

def miscarriage_rate(age):
    """Probability of miscarriage"""
    if age < 30: return 0.12
    elif age < 35: return 0.12 + (age-30)*0.02  # 12-22%
    elif age < 38: return 0.22 + (age-35)*0.05  # 22-37%
    elif age < 40: return 0.37 + (age-38)*0.07  # 37-51%
    else: return 0.51 + (age-40)*0.05

# Backward calculation for different 2nd-child-birth ages
second_birth_ages = np.arange(33, 42, 0.5)
required_start_looking = []

for sb_age in second_birth_ages:
    # 2nd child conception
    conception_2_age = sb_age - 0.75
    # Time trying for 2nd (with miscarriage risk)
    ttc_2 = time_to_conceive(conception_2_age)
    mc_2 = miscarriage_rate(conception_2_age)
    # Expected time including failed attempts: ttc / (1 - mc_rate) approximately
    effective_ttc_2 = ttc_2 / (1 - mc_2)
    
    # Minimum spacing: 24 months (realistic with toddler)
    spacing = 24
    
    # 1st child born at:
    first_birth_age = conception_2_age - effective_ttc_2/12 - spacing/12
    
    # First child conception:
    conception_1_age = first_birth_age - 0.75
    ttc_1 = time_to_conceive(conception_1_age)
    mc_1 = miscarriage_rate(conception_1_age)
    effective_ttc_1 = ttc_1 / (1 - mc_1)
    
    # Start trying age:
    start_trying = conception_1_age - effective_ttc_1/12
    
    # Pipeline before trying (relationship → commitment → wedding → settling):
    # Minimum if ALREADY in committed relationship: 12-18 months
    # If starting from scratch: +4.5 years
    # Assume already in relationship: need 12 months to "be ready"
    pipeline_if_partnered = 12  # months
    pipeline_if_single = 56  # months (post-app pipeline)
    
    required_start_if_partnered = start_trying - pipeline_if_partnered/12
    required_start_if_single = start_trying - pipeline_if_single/12
    
    required_start_looking.append({
        'second_birth': sb_age,
        'first_birth': first_birth_age,
        'start_trying': start_trying,
        'required_if_partnered': required_start_if_partnered,
        'required_if_single': required_start_if_single,
    })

# ═══════════════════════════════════════════════════════════════
# H19: VARIANCE AND DISRUPTIONS
# ═══════════════════════════════════════════════════════════════

# Common disruptions and their probabilities + delay
disruptions = {
    'Relationship breakup': {'prob': 0.35, 'delay_months': 30, 'peak_age': 28},  # 30% have major breakup 25-32
    'Extended job search': {'prob': 0.25, 'delay_months': 12, 'peak_age': 26},
    'Recession/layoff': {'prob': 0.20, 'delay_months': 18, 'peak_age': 30},
    'Health issue': {'prob': 0.10, 'delay_months': 12, 'peak_age': 32},
    'Wrong relationship (2yr)': {'prob': 0.30, 'delay_months': 24, 'peak_age': 29},
    'Miscarriage(s)': {'prob': 0.20, 'delay_months': 12, 'peak_age': 34},
    'Partner not ready': {'prob': 0.25, 'delay_months': 18, 'peak_age': 31},
    'Fertility issues': {'prob': 0.15, 'delay_months': 24, 'peak_age': 34},
}

# Monte Carlo simulation: what's the DISTRIBUTION of outcomes?
np.random.seed(42)
n_sim = 10000

# Common disruptions - MUTUALLY EXCLUSIVE categories to avoid double-counting
# A person experiences ONE major disruption pathway (or none)
disruption_paths = {
    'Smooth path (no major issues)': {'prob': 0.25, 'delay_months': 0},
    'Minor setback (job change, short health)': {'prob': 0.25, 'delay_months': 6},
    'Wrong relationship + restart': {'prob': 0.20, 'delay_months': 24},
    'Extended search (hard to find partner)': {'prob': 0.12, 'delay_months': 18},
    'Partner delay (not ready / breakup)': {'prob': 0.10, 'delay_months': 15},
    'Fertility issues (medical)': {'prob': 0.08, 'delay_months': 18},
}

# Simplified pipeline: 
# Base pipeline (app era): mean 36 months (3 years) from looking to committed+trying
# This is SHORTER than previous 56mo because disruptions are modeled SEPARATELY now
base_pipeline_mean = 36  # months from "looking" to "trying to conceive"
base_pipeline_std = 10

# Start looking at different ages, simulate disruptions
results_by_start = {}
for start_age in [24, 25, 26, 27, 28, 29, 30, 31]:
    first_child_ages = []
    for _ in range(n_sim):
        current_age = float(start_age)
        
        # Base pipeline (with variance)
        pipeline = max(12, np.random.normal(base_pipeline_mean, base_pipeline_std)) / 12
        current_age += pipeline
        
        # Apply ONE disruption pathway (categorical)
        r = np.random.random()
        cum_prob = 0
        for name, info in disruption_paths.items():
            cum_prob += info['prob']
            if r < cum_prob:
                current_age += info['delay_months'] / 12
                break
        
        # Time to conceive (with age-dependent variance)
        base_ttc = time_to_conceive(current_age)
        actual_ttc = base_ttc * max(0.3, np.random.lognormal(0, 0.5))
        current_age += actual_ttc / 12
        
        # Miscarriage check
        if np.random.random() < miscarriage_rate(current_age):
            current_age += 4/12  # recovery
            ttc2 = time_to_conceive(current_age) * max(0.3, np.random.lognormal(0, 0.5))
            current_age += ttc2 / 12
        
        current_age += 9/12  # pregnancy
        first_child_ages.append(current_age)
    
    results_by_start[start_age] = np.array(first_child_ages)

# ═══════════════════════════════════════════════════════════════
# FIGURE: THE ZERO-BUFFER PROBLEM
# ═══════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(14, 11))

# Panel A: Backward model - required start for 2 children
ax = axes[0, 0]
sb_ages = [r['second_birth'] for r in required_start_looking]
first_births = [r['first_birth'] for r in required_start_looking]
starts_partnered = [r['required_if_partnered'] for r in required_start_looking]
starts_single = [r['required_if_single'] for r in required_start_looking]

ax.plot(sb_ages, first_births, 'b-', lw=2.5, label='Required 1st birth')
ax.plot(sb_ages, starts_partnered, 'g-', lw=2.5, label='Must start trying (if partnered)')
ax.plot(sb_ages, starts_single, 'r-', lw=2.5, label='Must start looking (if single)')
ax.axhline(27, color='gray', ls=':', lw=1.5)
ax.text(33.5, 27.3, 'Current avg "start looking" age', fontsize=8, color='gray')

# Highlight realistic zone
ax.axvspan(35, 37, alpha=0.05, color='green')
ax.axvspan(37, 39, alpha=0.05, color='orange')
ax.axvspan(39, 42, alpha=0.1, color='red')
ax.text(36, 36, 'Safe\n2nd', fontsize=8, color='green', ha='center')
ax.text(38, 36, 'Risky', fontsize=8, color='orange', ha='center')
ax.text(40, 36, 'Very\nrisky', fontsize=8, color='red', ha='center')

ax.set_title('A. Backward Model: 2-Child Plan\n"When must I have started?"', fontweight='bold')
ax.set_xlabel('Target age for 2nd child birth')
ax.set_ylabel('Required start age')
ax.legend(fontsize=9)
ax.set_xlim(33, 41)

# Panel B: Distribution of first-child age by start-looking age
ax = axes[0, 1]
colors_dist = {24: 'green', 26: 'blue', 28: 'orange', 30: 'red'}
for start_age in [24, 26, 28, 30]:
    if start_age in results_by_start:
        results = results_by_start[start_age]
        results_clipped = results[results < 45]
        ax.hist(results_clipped, bins=30, alpha=0.4, color=colors_dist[start_age], 
               label=f'Start at {start_age} (med={np.median(results_clipped):.1f})', density=True)
        ax.axvline(np.median(results_clipped), color=colors_dist[start_age], ls='--', lw=1.5)

ax.axvline(35, color='red', ls='-', lw=2, alpha=0.5)
ax.text(35.2, 0.25, 'Double\ncliff', fontsize=9, color='red')
ax.set_title('B. Distribution of First-Child Age\n(10,000 simulations with disruptions)', fontweight='bold')
ax.set_xlabel('Age at first child')
ax.set_ylabel('Density')
ax.legend(fontsize=8)
ax.set_xlim(27, 44)

# Panel C: Probability of achieving 2 children by start age
ax = axes[1, 0]
start_ages_range = list(results_by_start.keys())
start_ages_range.sort()
prob_2_children = []

for sa in start_ages_range:
    first_ages = results_by_start[sa]
    # Can achieve 2 children if first child before ~34 (need 3-4 years for 2nd)
    prob = np.mean(first_ages < 34)
    prob_2_children.append(prob)

ax.plot(start_ages_range, prob_2_children, 'b-o', lw=3, markersize=6)
ax.axhline(0.5, color='red', ls=':', lw=1.5)
ax.axhline(0.8, color='green', ls=':', lw=1.5)
ax.text(24.2, 0.82, '80% confidence', fontsize=9, color='green')
ax.text(24.2, 0.52, '50% (coin flip)', fontsize=9, color='red')

# Find critical ages
prob_arr = np.array(prob_2_children)
sa_arr = np.array(start_ages_range)
idx_80 = np.argmin(np.abs(prob_arr - 0.8))
idx_50 = np.argmin(np.abs(prob_arr - 0.5))
age_80 = sa_arr[idx_80]
age_50 = sa_arr[idx_50]

ax.axvline(age_80, color='green', ls='--', lw=1.5, alpha=0.5)
ax.axvline(age_50, color='red', ls='--', lw=1.5, alpha=0.5)
ax.text(age_80+0.2, 0.3, f'Start by {age_80}\nfor 80%', fontsize=10, color='green', fontweight='bold')
ax.text(age_50+0.2, 0.15, f'Start by {age_50}\nfor 50%', fontsize=10, color='red', fontweight='bold')

ax.set_title('C. Probability of Achieving 2 Children\n(accounting for real-world disruptions)', fontweight='bold')
ax.set_xlabel('Age when starting to look for partner')
ax.set_ylabel('Probability of having 2 children')
ax.set_xlim(23.5, 31.5)
ax.set_ylim(0, 1)

# Panel D: The disruption table
ax = axes[1, 1]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

ax.text(5, 9.5, 'DISRUPTION PATHWAYS', fontsize=12, fontweight='bold', ha='center', color='darkred')
ax.text(5, 8.9, 'Most people face at least one. "On time" = no margin for reality.', 
       fontsize=9, ha='center', color='gray')

y = 8.2
ax.text(0.3, y, 'Pathway', fontsize=9, fontweight='bold')
ax.text(5.5, y, 'Probability', fontsize=9, fontweight='bold')
ax.text(7.5, y, 'Delay', fontsize=9, fontweight='bold')

for name, info in disruption_paths.items():
    y -= 0.9
    ax.text(0.3, y, name, fontsize=9)
    ax.text(5.5, y, f"{info['prob']*100:.0f}%", fontsize=9)
    ax.text(7.5, y, f"+{info['delay_months']}mo", fontsize=9,
           color='red' if info['delay_months'] > 12 else 'orange' if info['delay_months'] > 0 else 'green')

# Summary
prob_smooth = disruption_paths['Smooth path (no major issues)']['prob']
y -= 1.2
ax.text(0.3, y, f'Probability of smooth path: {prob_smooth*100:.0f}%', 
       fontsize=10, fontweight='bold', color='green')
ax.text(0.3, y-0.6, f'→ {(1-prob_smooth)*100:.0f}% face some delay beyond the base timeline', 
       fontsize=10, color='red')
ax.text(0.3, y-1.2, 'A plan that works ONLY on the smooth path\nfails for 3 out of 4 people.', 
       fontsize=10, fontweight='bold', color='black')

plt.suptitle('The Zero-Buffer Problem: "On Time" Is Already Too Late', fontsize=14, fontweight='bold', y=0.99)
plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig(os.path.join(FIGS, '25_zero_buffer.png'), dpi=200, bbox_inches='tight')
print("Saved 25_zero_buffer.png")

# ═══════════════════════════════════════════════════════════════
# QUANTITATIVE SUMMARY
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("H19-H20 RESULTS: THE ZERO-BUFFER PROBLEM")
print("="*60)

print(f"\n--- H20: BACKWARD MODEL ---")
# Find the entry where second_birth ~37
target = [r for r in required_start_looking if abs(r['second_birth'] - 37) < 0.3][0]
print(f"For 2nd child by 37 (safe biology):")
print(f"  Required 1st birth: {target['first_birth']:.1f}")
print(f"  Must start trying: {target['start_trying']:.1f}")
print(f"  Must be partnered by: {target['required_if_partnered']:.1f}")
print(f"  Must start looking by: {target['required_if_single']:.1f}")

target35 = [r for r in required_start_looking if abs(r['second_birth'] - 35) < 0.3][0]
print(f"\nFor 2nd child by 35 (comfortable biology):")
print(f"  Required 1st birth: {target35['first_birth']:.1f}")
print(f"  Must start trying: {target35['start_trying']:.1f}")
print(f"  Must be partnered by: {target35['required_if_partnered']:.1f}")
print(f"  Must start looking by: {target35['required_if_single']:.1f}")

print(f"\n--- H19: VARIANCE/DISRUPTIONS ---")
prob_smooth = disruption_paths['Smooth path (no major issues)']['prob']
print(f"Probability of smooth path: {prob_smooth*100:.0f}%")
print(f"→ {(1-prob_smooth)*100:.0f}% will face some disruption beyond base timeline")
print(f"\nWith disruptions included (Monte Carlo, n=10,000):")
for sa in [25, 27, 29, 31]:
    if sa in results_by_start:
        r = results_by_start[sa]
        print(f"  Start at {sa}: median first child = {np.median(r):.1f}, "
              f"P(first<34) = {np.mean(r<34)*100:.0f}%, "
              f"P(first<37) = {np.mean(r<37)*100:.0f}%")

print(f"\nFor 80% probability of 2 children: must start looking by age {age_80}")
print(f"For 50% probability of 2 children: must start looking by age {age_50}")
print(f"\nCurrent average 'start looking seriously': ~27")
if 27 in results_by_start:
    r27 = results_by_start[27]
    p2_at_27 = np.mean(r27 < 34) * 100
    print(f"→ At 27, probability of first child before 34 = {p2_at_27:.0f}%")
    print(f"   (need first <34 for realistic 2-child plan)")

print(f"\n--- THE KEY REFRAME ---")
print(f"OLD framing: 'First child by 31.75 is fine, 2nd by 35, done.'")
print(f"NEW framing: 'That's the MEDIAN outcome if NOTHING goes wrong.'")
print(f"             '75% of people will face a disruption that adds 6-24 months.'")
print(f"             'Without buffer, any disruption = one less child than desired.'")
print(f"\nThe correct target: not 'just in time' but 'with buffer for life's realities'.")
