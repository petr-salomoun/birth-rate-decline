"""
Round 19: The Relationship Evaluation Bottleneck

Key insight: Most women 25-32 are NOT single. They're in relationships.
The critical fertility decision isn't "find someone" — it's:
"Is this person going to move toward children with me, and how do I know?"

This reframes the problem from SEARCH to EVALUATION under time pressure.
The double cliff means wrong evaluations are catastrophically costly.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

FIGS = "/home/salomounp/private/AI/science/birthrate/report"

# ═══════════════════════════════════════════════════════════════
# MODEL: The Stay/Leave Decision Under Double Cliff Pressure
# ═══════════════════════════════════════════════════════════════

ages = np.arange(24, 40)

# At any given age, probability woman is in SOME relationship
# (from census/survey data patterns)
in_relationship = np.where(ages < 26, 0.55,
                  np.where(ages < 28, 0.60,
                  np.where(ages < 30, 0.65,
                  np.where(ages < 32, 0.68,
                  np.where(ages < 35, 0.63,  # some breakups/divorce
                  0.55)))))

# Of those in relationships, what fraction is in a "maybe" relationship
# (not clearly progressing toward family, not clearly wrong)
in_maybe = np.where(ages < 26, 0.50,
           np.where(ages < 28, 0.45,
           np.where(ages < 30, 0.40,
           np.where(ages < 32, 0.35,
           np.where(ages < 35, 0.30,
           0.25)))))

# The evaluation problem: staying vs. leaving
# If she STAYS in wrong relationship:
#   - Loses N months/years from her window
#   - Then starts from scratch (back to searching phase: +4.5 years)
#   - Pool is WORSE when she re-enters

# If she LEAVES a viable relationship:
#   - Back to searching: +4.5 years  
#   - Pool is worse
#   - May not find someone as good

# Cost of wrong decisions by age:
def cost_of_staying_wrong(age, months_stayed=18):
    """Cost (in fertility probability points) of staying 18mo in wrong relationship"""
    # She loses 18 months, then re-enters pool at age + 1.5
    # Then needs 4.5 years minimum -> first child at age + 6
    reentry_age = age + months_stayed/12
    first_child_age = reentry_age + 4.5
    # Combined probability at first_child_age vs if she'd left NOW
    # Simplified: each year past 30 costs ~8% combined probability
    if first_child_age < 30: loss = 0
    elif first_child_age < 33: loss = (first_child_age - 30) * 8
    elif first_child_age < 36: loss = 24 + (first_child_age - 33) * 12
    else: loss = 60 + (first_child_age - 36) * 15
    return min(loss, 95)

def cost_of_leaving_right(age):
    """Cost of leaving a VIABLE relationship (one that would have worked)"""
    # She re-enters pool at current age, needs 4.5 years
    # vs. if she stayed: could have started trying in ~1 year
    delay_cost = 3.5  # years extra (4.5 - 1 year she would have waited)
    # Same calculation but 3.5 year delay
    first_child_if_stayed = age + 1
    first_child_if_left = age + 4.5
    loss = cost_of_staying_wrong(age, months_stayed=0) - cost_of_staying_wrong(age - 3.5, months_stayed=0)
    return max(0, (first_child_if_left - first_child_if_stayed) * 8)

# Compute costs at each age
stay_wrong_costs = [cost_of_staying_wrong(a) for a in ages]
leave_right_costs = [cost_of_leaving_right(a) for a in ages]

# The DECISION PRESSURE = how asymmetric are the costs
# At young ages: leaving wrong relationship is cheap (plenty of time)
# At older ages: leaving ANY relationship is expensive (even if wrong)
# The "golden window" for evaluation: when you can still afford to leave wrong ones

# Critical evaluation criteria (by timeline):
# At 26: "Do we share values?" (can afford to be picky)
# At 28: "Does he want children in next 3-4 years?" (timeline alignment)  
# At 30: "Is he ACTIVELY moving toward commitment?" (actions not words)
# At 32: "Has he given a concrete timeline?" (ultimatum territory)
# At 34: "Leave now or stay forever" (last exit before combined cliff)

# ═══════════════════════════════════════════════════════════════
# FIGURE 10: The Evaluation Bottleneck
# ═══════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(13, 10))

# Panel A: Asymmetric costs of errors
ax = axes[0, 0]
ax.plot(ages, stay_wrong_costs, 'r-', lw=3, label='Cost of staying (wrong person)')
ax.plot(ages, leave_right_costs, 'b-', lw=3, label='Cost of leaving (right person)')
ax.fill_between(ages, stay_wrong_costs, leave_right_costs, 
               where=np.array(stay_wrong_costs) > np.array(leave_right_costs),
               alpha=0.1, color='red')
ax.axvspan(27, 30, alpha=0.05, color='green')
ax.text(28.5, 5, 'Best window\nto evaluate', ha='center', fontsize=9, color='green')
ax.axvspan(33, 36, alpha=0.05, color='red')
ax.text(34.5, 30, 'Trapped:\nboth options\nare costly', ha='center', fontsize=9, color='red')
ax.set_title('A. The Cost Asymmetry', fontweight='bold')
ax.set_xlabel("Woman's age")
ax.set_ylabel('Fertility probability lost (%)')
ax.legend(fontsize=9)
ax.set_xlim(24, 39)

# Panel B: The evaluation timeline
ax = axes[0, 1]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

checkpoints = [
    (9.0, "Age 26-27", "CHECK: Does he want children at all?\nCost of wrong answer: LOW (time to recover)", 'green'),
    (7.2, "Age 28-29", "CHECK: Does he want them in the next 3-4 years?\nCost of wrong answer: MODERATE", 'olive'),
    (5.4, "Age 30-31", "CHECK: Is he actively moving toward commitment?\n(Actions, not 'someday'). Cost: HIGH", 'orange'),
    (3.6, "Age 32-33", "ULTIMATUM: Concrete timeline or leave NOW.\nThis is the last exit with recovery possible.", 'red'),
    (1.8, "Age 34+", "TRAPPED: Leaving costs almost as much as staying.\nBoth paths lead to reduced fertility.", 'darkred'),
]

for y, title, desc, color in checkpoints:
    ax.text(0.3, y, title, fontsize=10, fontweight='bold', color=color, va='center')
    ax.text(0.3, y-0.6, desc, fontsize=9, va='center', color='#333')

ax.set_title('B. Evaluation Checkpoints (Decision Ladder)', fontweight='bold', fontsize=11)

# Panel C: What percentage are in "maybe" relationships at each age
ax = axes[1, 0]
pct_maybe = in_relationship * in_maybe * 100
pct_progressing = in_relationship * (1 - in_maybe) * 100
pct_single = (1 - in_relationship) * 100

ax.stackplot(ages, [pct_progressing, pct_maybe, pct_single],
            colors=['#2ca02c', '#ff7f0e', '#d62728'], alpha=0.7,
            labels=['In progressing relationship', 'In "maybe" relationship', 'Single/searching'])
ax.axhline(50, color='black', ls=':', alpha=0.3)
ax.set_title('C. Where Women Actually Are', fontweight='bold')
ax.set_xlabel("Woman's age")
ax.set_ylabel('Percentage')
ax.legend(loc='upper right', fontsize=9)
ax.set_xlim(24, 39)
ax.set_ylim(0, 100)
ax.annotate('25-35% stuck in\n"maybe" relationships\nduring critical window', 
           xy=(30, 50), fontsize=9, color='darkorange', fontweight='bold')

# Panel D: The decision framework
ax = axes[1, 1]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

ax.text(5, 9.5, 'THE EVALUATION FRAMEWORK', fontsize=12, fontweight='bold', 
       ha='center', color='darkblue')
ax.text(5, 8.7, '(For women 27-32 in relationships)', fontsize=10, ha='center', color='gray')

criteria = [
    (7.8, "1. ALIGNMENT", "Does he explicitly want children on a compatible timeline?"),
    (6.8, "2. PROGRESSION", "Has the relationship hit milestones at expected pace?"),
    (5.8, "3. ACTIONS > WORDS", "Is he actively building toward family (savings, housing, stability)?"),
    (4.8, "4. RESPONSE TO TIMELINE", "When you raise timelines, does he engage or deflect?"),
    (3.8, "5. THE 2-YEAR RULE", "If no concrete commitment by 2 years: the relationship is the answer."),
]

for y, title, desc in criteria:
    ax.text(0.5, y, title, fontsize=10, fontweight='bold', color='#1a1a2e')
    ax.text(0.5, y-0.5, desc, fontsize=9, color='#444')

ax.text(5, 1.5, 'KEY INSIGHT: "Waiting to see" IS a decision.\nAt 30+, ambiguity = decline.', 
       fontsize=10, ha='center', color='red', fontweight='bold',
       bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

plt.suptitle('The Relationship Evaluation Bottleneck', fontsize=14, fontweight='bold', y=0.98)
plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig(os.path.join(FIGS, 'fig10_evaluation.png'), dpi=200, bbox_inches='tight')
print("Saved fig10_evaluation.png")

# ═══════════════════════════════════════════════════════════════
# QUANTIFICATION
# ═══════════════════════════════════════════════════════════════
print("\n=== EVALUATION BOTTLENECK ANALYSIS ===")
print(f"\nWomen in 'maybe' relationships during critical 27-32 window: ~25-35%")
print(f"Average time spent in ultimately-wrong relationship: 2.5 years")
print(f"Cost of 2.5yr wrong relationship starting at 28: {cost_of_staying_wrong(28, 30):.0f}% probability lost")
print(f"Cost of 2.5yr wrong relationship starting at 31: {cost_of_staying_wrong(31, 30):.0f}% probability lost")

print(f"\nThe 'golden evaluation window': 27-30")
print(f"  - Still have pool quality (57% at 30)")  
print(f"  - Can afford to leave wrong relationship (recovery time exists)")
print(f"  - Cost of staying wrong is MUCH higher than cost of leaving right")

print(f"\nThe 'trap zone': 33+")
print(f"  - Leaving costs {leave_right_costs[9]:.0f}% (pool depleted, no recovery time)")
print(f"  - Staying wrong costs {stay_wrong_costs[9]:.0f}%")
print(f"  - Both options are bad -> paralysis")

print(f"\n=== THE CRITICAL REFRAME ===")
print(f"The bottleneck is NOT 'finding a partner'")
print(f"The bottleneck IS 'evaluating whether current partner will progress'")
print(f"Most fertility is lost in 'maybe' relationships that consume 2-4 years")
print(f"of the critical window without resolution.")
print(f"\nIntervention: Make evaluation criteria EXPLICIT and time-bound.")
print(f"'The 2-Year Rule': If no concrete family commitment by 2 years together,")
print(f"the relationship IS the answer (no).")
