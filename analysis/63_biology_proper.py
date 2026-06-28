"""
63_biology_proper.py — Proper biological timing gates with DISTRIBUTION thinking.

Monte Carlo simulation of achievable children given:
- Fecundability curve (Dunson 2004)
- Realistic spacing (2.5yr inter-birth interval)
- Population distribution of starting ages (not just means)

Key insight: the RIGHT TAIL of the starting-age distribution gets hammered by biology,
pulling down the population average even when the mean starting age seems "fine."
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
from scipy.optimize import brentq
import os

np.random.seed(42)

# Output directory
OUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'report', 'figures')
os.makedirs(OUT_DIR, exist_ok=True)

# =============================================================================
# 1. FECUNDABILITY CURVE (Dunson et al. 2004, adapted)
# Monthly probability of conception given intercourse at optimal timing
# =============================================================================

def fecundability_raw(age):
    """Monthly conception probability (Dunson 2004, optimal-timing intercourse)."""
    age = np.asarray(age, dtype=float)
    p = np.where(age < 20, 0.20,
        np.where(age < 25, 0.25,
        np.where(age < 30, 0.25 - 0.005 * (age - 25),  # 0.25 → 0.225
        np.where(age < 35, 0.225 - 0.015 * (age - 30),  # 0.225 → 0.15
        np.where(age < 40, 0.15 - 0.020 * (age - 35),   # 0.15 → 0.05
        np.where(age < 43, 0.05 - 0.015 * (age - 40),   # 0.05 → 0.005
        0.005))))))
    return np.clip(p, 0.005, 0.30)

def miscarriage_rate(age):
    """Miscarriage probability by age (clinical data: Magnus 2019)."""
    age = np.asarray(age, dtype=float)
    return np.where(age < 25, 0.10,
        np.where(age < 30, 0.12,
        np.where(age < 35, 0.18,
        np.where(age < 38, 0.25,
        np.where(age < 40, 0.35,
        np.where(age < 42, 0.45,
        0.55))))))

def fecundability(age):
    """Effective monthly LIVE-BIRTH probability: conception * (1-miscarriage) * timing factor.
    
    Real-world adjustments from Dunson optimal-timing data:
    - Not all cycles are well-timed: ~0.7 factor  
    - Miscarriage (age-dependent)
    - ~10% underlying subfecundity in population
    Combined: effective rate is roughly 40-50% of Dunson at young ages, dropping further with age.
    """
    raw = fecundability_raw(age)
    mc = miscarriage_rate(age)
    # Timing/effort factor: not all cycles well-timed, ~15% population subfertility
    timing_factor = 0.50
    # Effective per-cycle live birth probability
    return raw * timing_factor * (1 - mc)


# Dunson 2004 approximate data points for plotting
dunson_ages = np.array([20, 22, 25, 27, 30, 32, 35, 37, 40, 42])
dunson_probs = np.array([0.24, 0.25, 0.25, 0.23, 0.22, 0.19, 0.15, 0.11, 0.05, 0.02])

# =============================================================================
# 2. MONTE CARLO: Simulate one woman's reproductive outcome
# =============================================================================

SPACING_MONTHS = 30  # 2.5 years between births (median inter-birth interval)
PREGNANCY_MONTHS = 9
MAX_AGE = 43.0  # Hard biological cutoff
DESIRED_DEFAULT = 3  # Simulate women trying for up to 3 (shows constraint binding)

def simulate_woman(start_age, desired_children=DESIRED_DEFAULT, max_age=MAX_AGE):
    """
    Simulate one woman trying to have children from start_age.
    Uses effective live-birth-per-cycle rate (already accounts for miscarriage probability).
    Miscarriages that DO occur cost ~4 months before retrying (included in effective rate calc
    by reducing the per-cycle success probability rather than modeling each one explicitly).
    Returns number of children actually achieved.
    """
    current_age = start_age
    children = 0
    
    for child_num in range(desired_children):
        # Try to conceive — each "success" = live birth
        conceived = False
        while current_age < max_age:
            p = float(fecundability(current_age))
            if np.random.random() < p:
                conceived = True
                break
            current_age += 1/12  # advance one month
        
        if not conceived:
            break
        
        # Pregnancy
        current_age += PREGNANCY_MONTHS / 12
        children += 1
        
        if children >= desired_children:
            break
        
        # Spacing before next attempt
        current_age += SPACING_MONTHS / 12
        
        if current_age >= max_age:
            break
    
    return children


def simulate_population(mean_start, sd_start, n=10000, desired=DESIRED_DEFAULT):
    """
    Simulate a population of women with starting ages ~ N(mean_start, sd_start).
    Returns array of children achieved.
    """
    starting_ages = np.random.normal(mean_start, sd_start, n)
    starting_ages = np.clip(starting_ages, 18, 42)  # reasonable bounds
    
    results = np.array([simulate_woman(age, desired_children=desired) for age in starting_ages])
    return results, starting_ages


# =============================================================================
# 3. COMPUTE KEY CURVES (cache results for plotting)
# =============================================================================

print("Running Monte Carlo simulations...")

# 3a. Individual curve: achievable children vs starting age (single woman, trying for max)
individual_ages = np.arange(20, 42, 1.0)
individual_mean = np.zeros_like(individual_ages)
N_SIM_INDIVIDUAL = 500

for i, age in enumerate(individual_ages):
    results = np.array([simulate_woman(age, desired_children=DESIRED_DEFAULT) for _ in range(N_SIM_INDIVIDUAL)])
    individual_mean[i] = results.mean()

print("  Individual curve done.")

# 3b. Population curves: mean achievable vs population mean starting age
pop_means = np.arange(24, 38, 1.0)
pop_results_sd2 = np.zeros_like(pop_means)
pop_results_sd3 = np.zeros_like(pop_means)
N_POP = 2000

for i, mu in enumerate(pop_means):
    r2, _ = simulate_population(mu, 2.0, n=N_POP, desired=DESIRED_DEFAULT)
    r3, _ = simulate_population(mu, 3.0, n=N_POP, desired=DESIRED_DEFAULT)
    pop_results_sd2[i] = r2.mean()
    pop_results_sd3[i] = r3.mean()

print("  Population curves done.")

# 3c. Find threshold: at what mean starting age does population achieve 2.0?
def pop_mean_children(mu, sd, n=3000):
    r, _ = simulate_population(mu, sd, n=n, desired=DESIRED_DEFAULT)
    return r.mean()

# Use interpolation from computed curves
from scipy.interpolate import interp1d

interp_sd25 = interp1d(pop_means, (pop_results_sd2 + pop_results_sd3) / 2, 
                         fill_value='extrapolate')  # approx SD=2.5

# Find where population achieves exactly 2.0
pop_results_sd25 = np.zeros_like(pop_means)
for i, mu in enumerate(pop_means):
    r, _ = simulate_population(mu, 2.5, n=N_POP, desired=DESIRED_DEFAULT)
    pop_results_sd25[i] = r.mean()

interp_sd25 = interp1d(pop_means, pop_results_sd25, fill_value='extrapolate')

# Find threshold for 2.0 children
try:
    threshold_2 = brentq(lambda x: interp_sd25(x) - 2.0, 24, 37)
except:
    threshold_2 = 29.5  # fallback

try:
    threshold_1 = brentq(lambda x: interp_sd25(x) - 1.0, 30, 40)
except:
    threshold_1 = 36.0

print(f"  2-child threshold (SD=2.5): mean start ≤ {threshold_2:.1f}")
print(f"  1-child threshold (SD=2.5): mean start ≤ {threshold_1:.1f}")

# 3d. Current reality simulation (mean=31.5, SD=2.5)
current_results, current_starts = simulate_population(31.5, 2.5, n=5000, desired=DESIRED_DEFAULT)
pct_2plus = (current_results >= 2).mean() * 100
pct_1 = (current_results == 1).mean() * 100
pct_0 = (current_results == 0).mean() * 100
current_mean = current_results.mean()

print(f"\n  Current timing (mean=31.5, SD=2.5):")
print(f"    Mean children achieved: {current_mean:.2f}")
print(f"    ≥2 children: {pct_2plus:.0f}%")
print(f"    Exactly 1: {pct_1:.0f}%")
print(f"    Zero: {pct_0:.0f}%")

# =============================================================================
# 4. FIGURE R05: Biology Constraint
# =============================================================================

fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))

# Panel A: Fecundability curve
ax = axes[0]
ages_smooth = np.linspace(18, 45, 200)
ax.plot(ages_smooth, fecundability_raw(ages_smooth) * 100, 'b--', lw=1.5, alpha=0.5, 
        label='Raw conception (Dunson)')
ax.plot(ages_smooth, fecundability(ages_smooth) * 100, 'b-', lw=2.5, 
        label='Effective live-birth/cycle')
ax.scatter(dunson_ages, dunson_probs * 100, c='red', zorder=5, s=40, label='Dunson 2004 data')
ax.set_xlabel('Age')
ax.set_ylabel('Monthly probability (%)')
ax.set_title('A: Effective fecundability by age')
ax.set_xlim(18, 45)
ax.set_ylim(0, 30)
ax.legend(fontsize=7, loc='upper right')
ax.axhline(5, color='gray', ls='--', alpha=0.5)
ax.text(36, 5.8, 'Clinical subfertility', fontsize=7, color='gray')
ax.grid(True, alpha=0.3)

# Panel B: Population-average achievable children vs mean starting age
ax = axes[1]
ax.plot(pop_means, pop_results_sd2, 'b-', lw=2, label='SD = 2.0')
ax.plot(pop_means, pop_results_sd25, 'k-', lw=2.5, label='SD = 2.5 (typical)')
ax.plot(pop_means, pop_results_sd3, 'r-', lw=2, label='SD = 3.0')
ax.axhline(2.0, color='green', ls='--', alpha=0.7)
ax.text(24.5, 2.05, '2-child threshold', fontsize=8, color='green')
ax.axhline(1.0, color='orange', ls='--', alpha=0.7)
ax.text(24.5, 1.05, '1-child threshold', fontsize=8, color='orange')
ax.axvline(threshold_2, color='green', ls=':', alpha=0.5)
ax.set_xlabel('Mean starting age of population')
ax.set_ylabel('Population-average children achieved')
ax.set_title('B: Achievable children (population)')
ax.set_xlim(24, 38)
ax.set_ylim(0, 4.0)
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)
ax.annotate(f'μ={threshold_2:.1f}', xy=(threshold_2, 2.0), 
            xytext=(threshold_2+1, 2.5), fontsize=8,
            arrowprops=dict(arrowstyle='->', color='green'), color='green')

# Panel C: Validation — the curve shows MAXIMUM; reality is below due to desire constraints
ax = axes[2]
# Plot the biological maximum curve (SD=2.5)
ax.plot(pop_means, pop_results_sd25, 'k-', lw=2.5, label='Biological maximum\n(all women try maximally)')

# Real country data (approximate: mean AFB vs TFR for selected countries)
# Sources: OECD, World Bank ~2020
countries = {
    'KOR': (32.3, 0.84), 'JPN': (30.7, 1.30), 'ITA': (31.4, 1.24),
    'ESP': (31.2, 1.19), 'DEU': (30.2, 1.53), 'GBR': (29.1, 1.56),
    'FRA': (28.8, 1.83), 'USA': (27.3, 1.64), 'SWE': (29.7, 1.67),
    'CZE': (28.5, 1.71), 'POL': (28.2, 1.38), 'HUN': (28.4, 1.56),
    'NOR': (29.8, 1.48), 'FIN': (29.6, 1.37), 'AUS': (29.4, 1.58),
}

for code, (afb, tfr) in countries.items():
    ax.scatter(afb, tfr, c='steelblue', s=30, zorder=5)
    ax.annotate(code, (afb, tfr), fontsize=6, xytext=(2, 2), 
                textcoords='offset points')

ax.axhline(2.1, color='gray', ls='--', alpha=0.5)
ax.text(35, 2.15, 'Replacement', fontsize=7, color='gray')
ax.set_xlabel('Mean age at first birth')
ax.set_ylabel('TFR (actual)')
ax.set_title('C: Biology ceiling vs reality')
ax.set_xlim(24, 38)
ax.set_ylim(0, 4.0)
ax.legend(fontsize=8, loc='upper right')
ax.grid(True, alpha=0.3)

# Add annotation about the gap
ax.annotate('Gap = desire/effort\nconstraint, not biology', 
            xy=(30, 1.5), xytext=(33, 3.0), fontsize=8,
            arrowprops=dict(arrowstyle='->', color='purple'), color='purple')

plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'R05_biology_constraint.png'), dpi=150, bbox_inches='tight')
plt.close()
print("\nSaved R05_biology_constraint.png")

# =============================================================================
# 5. FIGURE R05b: Timing Gates
# =============================================================================

fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Panel A: Backward calculation timeline
ax = axes[0]

# Timeline bars
timeline_y = [3, 2, 1, 0]
labels = [
    f'Active dating market\n(must start by ~23)',
    f'Partnership forms\n(must happen by ~{threshold_2 - 2.5:.0f})',
    f'Start trying for children\n(must start by ~{threshold_2:.0f})',
    f'Achieve 2.0 children\n(population average)'
]

# "Required" windows (green)
required_starts = [23, threshold_2 - 2.5, threshold_2, threshold_2 + 3]
required_ends = [threshold_2 - 2.5, threshold_2, threshold_2 + 6, threshold_2 + 10]

# Current reality (red)
current_starts_timeline = [26, 31.5 - 2.5, 31.5, 31.5 + 3]

for i, (y, lab) in enumerate(zip(timeline_y, labels)):
    # Green feasibility window
    ax.barh(y, required_ends[i] - required_starts[i], left=required_starts[i], 
            height=0.4, color='green', alpha=0.3, edgecolor='green')
    # Red current marker
    ax.plot(current_starts_timeline[i], y, 'rv', markersize=12)
    ax.text(19, y, lab, va='center', fontsize=8)

ax.axvline(31.5, color='red', ls='--', alpha=0.7, label=f'Current mean start: 31.5')
ax.axvline(threshold_2, color='green', ls='--', alpha=0.7, label=f'Required mean start: {threshold_2:.1f}')

ax.set_xlim(18, 42)
ax.set_ylim(-1, 4.5)
ax.set_xlabel('Age')
ax.set_title('A: Timing gates — backward from 2-child goal')
ax.set_yticks([])
ax.legend(fontsize=8, loc='lower right')
ax.grid(True, axis='x', alpha=0.3)

# Annotation
gap = 31.5 - threshold_2
ax.text(31, 4, f'Gap: {gap:.1f} years too late', fontsize=10, color='red', 
        fontweight='bold', ha='center')

# Panel B: Distribution view for current timing
ax = axes[1]

# Histogram of starting ages
bins = np.arange(22, 42, 0.5)
ax.hist(current_starts, bins=bins, density=True, alpha=0.3, color='gray', 
        edgecolor='gray', label='Starting age distribution')

# Color-code by outcome
green_mask = current_results >= 2
yellow_mask = current_results == 1  
red_mask = current_results == 0

ax.hist(current_starts[green_mask], bins=bins, density=False, alpha=0.5, 
        color='green', edgecolor='none', label=f'Achieve ≥2: {pct_2plus:.0f}%',
        weights=np.ones(green_mask.sum()) / len(current_results) * 2)
ax.hist(current_starts[yellow_mask], bins=bins, density=False, alpha=0.5, 
        color='orange', edgecolor='none', label=f'Achieve 1: {pct_1:.0f}%',
        weights=np.ones(yellow_mask.sum()) / len(current_results) * 2)
ax.hist(current_starts[red_mask], bins=bins, density=False, alpha=0.5, 
        color='red', edgecolor='none', label=f'Achieve 0: {pct_0:.0f}%',
        weights=np.ones(red_mask.sum()) / len(current_results) * 2)

ax.axvline(31.5, color='black', ls='--', lw=1.5)
ax.text(31.7, ax.get_ylim()[1] * 0.9 if ax.get_ylim()[1] > 0 else 0.3, 
        'Mean=31.5', fontsize=8)

ax.set_xlabel('Age at first attempt')
ax.set_ylabel('Density')
ax.set_title(f'B: Distribution view — who achieves what?\n'
             f'Population mean children: {current_mean:.2f}')
ax.legend(fontsize=9, loc='upper right')
ax.set_xlim(22, 42)
ax.grid(True, alpha=0.3)

# Add text box with key stats
textstr = (f'With current timing (μ=31.5, σ=2.5):\n'
           f'  {pct_2plus:.0f}% achieve ≥2 children\n'
           f'  {pct_1:.0f}% achieve exactly 1\n'
           f'  {pct_0:.0f}% achieve 0\n'
           f'  Population average: {current_mean:.2f}')
props = dict(boxstyle='round', facecolor='lightyellow', alpha=0.8)
ax.text(0.02, 0.55, textstr, transform=ax.transAxes, fontsize=8,
        verticalalignment='top', bbox=props)

plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'R05b_timing_gates.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved R05b_timing_gates.png")

# =============================================================================
# 6. PRINT KEY NUMBERS
# =============================================================================

print("\n" + "="*60)
print("KEY RESULTS — BIOLOGICAL TIMING GATES (DISTRIBUTION MODEL)")
print("="*60)
print(f"\nEffective live-birth/cycle at 25: {fecundability(25)*100:.1f}%/month")
print(f"Effective live-birth/cycle at 30: {fecundability(30)*100:.1f}%/month")
print(f"Effective live-birth/cycle at 35: {fecundability(35)*100:.1f}%/month")
print(f"Effective live-birth/cycle at 40: {fecundability(40)*100:.1f}%/month")
print(f"\n2-child population threshold (SD=2.5): mean start ≤ {threshold_2:.1f}")
print(f"1-child population threshold (SD=2.5): mean start ≤ {threshold_1:.1f}")
print(f"\nBackward calculation for 2-child goal:")
print(f"  Must start trying by:      ~{threshold_2:.0f}")
print(f"  Must partner by:           ~{threshold_2 - 2.5:.0f} (2.5yr relationship)")
print(f"  Must be dating actively by: ~{threshold_2 - 5:.0f}")
print(f"\nCurrent reality (mean partnership ~29, first attempt ~31.5):")
print(f"  Gap from required: {31.5 - threshold_2:.1f} years too late")
print(f"  Population average achieved: {current_mean:.2f} children")
print(f"  Fraction achieving ≥2: {pct_2plus:.0f}%")
print(f"  Fraction achieving 0:  {pct_0:.0f}%")
print(f"\nThe SPREAD effect (SD matters):")
print(f"  Mean start=30, SD=2: {pop_results_sd2[np.argmin(np.abs(pop_means-30))]:.2f} children")
print(f"  Mean start=30, SD=3: {pop_results_sd3[np.argmin(np.abs(pop_means-30))]:.2f} children")
print(f"  → Higher variance costs ~{pop_results_sd2[np.argmin(np.abs(pop_means-30))] - pop_results_sd3[np.argmin(np.abs(pop_means-30))]:.2f} children")
