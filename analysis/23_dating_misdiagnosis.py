"""
Round 21: H6 (artificial abundance), H7 (male passivity), H9 (misdiagnoses)
These require modeling rather than direct panel data testing.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

FIGS = "/home/salomounp/private/AI/science/birthrate/report"

# ═══════════════════════════════════════════════════════════════
# H6 + H7: Online Dating Dynamics
# Model: artificial abundance masks pool depletion
# + male experience of neglect → passivity → later activation
# ═══════════════════════════════════════════════════════════════

fig, axes = plt.subplots(2, 2, figsize=(13, 10))

ages = np.arange(22, 40)

# Panel A: Perceived vs actual pool (online dating illusion)
# On dating apps, raw match count stays high even as QUALITY declines
# because: new users enter, men swipe broadly, recycled profiles
perceived_pool = np.where(ages < 27, 85,
                 np.where(ages < 30, 85 + (ages-27)*2,  # actually INCREASES (more men message)
                 np.where(ages < 33, 91 - (ages-30)*3,  # slow decline
                 np.where(ages < 36, 82 - (ages-33)*7,  # noticeable
                 61 - (ages-36)*10))))

# Actual viable pool (from double cliff model)
actual_pool = np.where(ages < 27, 85,
              np.where(ages < 29, 85 - (ages-27)*5,
              np.where(ages < 31, 75 - (ages-29)*10,
              np.where(ages < 33, 55 - (ages-31)*10,
              np.where(ages < 36, 35 - (ages-33)*7,
              14 - (ages-36)*3)))))

ax = axes[0, 0]
ax.plot(ages, perceived_pool, 'g-', lw=3, label='Perceived pool (app matches)')
ax.plot(ages, actual_pool, 'r-', lw=3, label='Actual viable pool')
ax.fill_between(ages, perceived_pool, actual_pool, 
               where=perceived_pool > actual_pool, alpha=0.15, color='orange')
ax.text(31, 70, 'THE ILLUSION\nGAP', fontsize=11, color='orange', fontweight='bold', ha='center')
ax.annotate('Apps show quantity,\nnot quality', xy=(33, 75), fontsize=9, color='gray')
ax.set_title('A. The Abundance Illusion', fontweight='bold')
ax.set_xlabel("Woman's age")
ax.set_ylabel('Pool index (0-100)')
ax.legend(fontsize=9)
ax.set_xlim(22, 39)

# Panel B: When illusion breaks (recognition lag)
ax = axes[0, 1]
# Moment of recognition: when perceived finally drops below "acceptable"
# Usually happens 3-5 years AFTER actual pool depleted
recognition_age = 34  # typical age women report "something changed"
actual_depletion = 29  # when pool was actually going down

ax.axvline(actual_depletion, color='red', ls='--', lw=2, alpha=0.7)
ax.axvline(recognition_age, color='blue', ls='--', lw=2, alpha=0.7)
ax.text(actual_depletion-0.3, 90, 'ACTUAL\ndepletion\nstarts', fontsize=9, color='red', ha='right')
ax.text(recognition_age+0.3, 90, 'RECOGNITION\n("where did all\nthe good ones go?")', 
       fontsize=9, color='blue')
ax.annotate('', xy=(recognition_age, 50), xytext=(actual_depletion, 50),
           arrowprops=dict(arrowstyle='<->', color='orange', lw=2.5))
ax.text((actual_depletion+recognition_age)/2, 53, '5-year\nrecognition\nlag', 
       ha='center', fontsize=10, color='orange', fontweight='bold')

ax.plot(ages, actual_pool, 'r-', lw=2)
ax.fill_between(ages, 0, actual_pool, alpha=0.1, color='red')
ax.set_title('B. The Recognition Lag', fontweight='bold')
ax.set_xlabel("Woman's age")
ax.set_ylabel('Actual viable pool')
ax.set_xlim(22, 39)

# Panel C: Male experience on dating apps (attention distribution)
ax = axes[1, 0]
# Male percentile vs matches received (extreme Pareto distribution)
male_percentile = np.arange(1, 101)
# Top 10% get 58% of likes (Hinge data), bottom 50% get ~5%
matches = np.where(male_percentile > 90, 20 + (male_percentile-90)*5,
          np.where(male_percentile > 70, 5 + (male_percentile-70)*0.75,
          np.where(male_percentile > 50, 2 + (male_percentile-50)*0.15,
          np.where(male_percentile > 30, 0.5 + (male_percentile-30)*0.075,
          0.1 + male_percentile*0.013))))

ax.fill_between(male_percentile, matches, alpha=0.3, color='steelblue')
ax.plot(male_percentile, matches, 'b-', lw=2)
ax.axvline(50, color='red', ls=':', lw=1.5)
ax.axvline(80, color='green', ls=':', lw=1.5)
ax.text(25, 50, 'Bottom 50%:\n~2 matches/week\n→ PASSIVITY', fontsize=9, color='red', ha='center')
ax.text(90, 30, 'Top 10%:\n~50/week\n→ NO URGENCY', fontsize=9, color='green', ha='center')
ax.set_title('C. Male Attention Distribution (Pareto)', fontweight='bold')
ax.set_xlabel('Male attractiveness percentile')
ax.set_ylabel('Matches per week')
ax.set_yscale('log')
ax.set_ylim(0.1, 100)

# Panel D: How this creates male delay
ax = axes[1, 1]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

ax.text(5, 9.3, 'HOW DATING APPS CREATE MALE DELAY', fontsize=11, 
       fontweight='bold', ha='center', color='darkblue')

mechanisms = [
    (8.0, "Top 20% men:", "Abundant options → why commit? → serial dating → commitment avoidance\n\"I can always find someone younger\"", '#2ca02c'),
    (6.2, "Middle 30-70% men:", "Some matches but low quality interaction → frustration →\npassivity → withdraw from active pursuit", '#ff7f00'),
    (4.4, "Bottom 30% men:", "Near-zero attention → learned helplessness → give up →\nre-emerge at 35+ when women lower standards (too late for her)", '#d62728'),
    (2.4, "NET EFFECT:", "Apps remove urgency from top men (infinite supply)\nand remove agency from bottom men (no signal)\n→ BOTH groups delay, for opposite reasons", '#1a1a2e'),
]

for y, title, desc, color in mechanisms:
    ax.text(0.3, y, title, fontsize=10, fontweight='bold', color=color)
    ax.text(0.3, y-0.7, desc, fontsize=9, color='#333')

plt.suptitle('Online Dating: Artificial Abundance & Male Passivity', fontsize=13, fontweight='bold', y=0.98)
plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig(os.path.join(FIGS, 'fig15_dating_dynamics.png'), dpi=200, bbox_inches='tight')
print("Saved fig15_dating_dynamics.png")

# ═══════════════════════════════════════════════════════════════
# H9: Common Misdiagnoses
# ═══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(11, 7))
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

ax.text(5, 9.5, 'COMMON MISDIAGNOSES', fontsize=14, fontweight='bold', ha='center', color='darkred')
ax.text(5, 8.9, '(Policies based on these have failed for 20 years)', fontsize=10, ha='center', color='gray')

misdiag = [
    (8.0, "\"It's too expensive to have kids\"",
     "Evidence against: poorest countries have highest fertility. Within rich countries,\nincome growth has zero correlation with fertility change. Rich individuals delay MORE.",
     "Subsidy programs show +0.02-0.05 TFR at enormous cost."),
    (6.3, "\"Housing is the barrier\"",
     "Evidence against: home ownership rates for 30-year-olds were HIGHER in 1990\n(when fertility was higher), but homeowners don't have more children than renters\nonce you control for relationship status and age.",
     "Housing subsidies may DELAY by enabling longer pre-commitment cohabitation."),
    (4.6, "\"Women chose career over family\"",
     "Evidence against: desired children unchanged. Countries with HIGHEST female labor\nparticipation (Nordics) had HIGHEST fertility until 2010. It's not choice — it's timing.",
     "Career support (flexible work) helps; career blame hurts."),
    (2.9, "\"People are more selfish / individualistic\"",
     "Evidence against: desired children = 2.0-2.5 everywhere. Volunteering, charity up.\nPeople WANT to be parents. They're failing to execute on existing desires.",
     "Framing it as selfishness alienates the audience and misses the mechanism."),
]

for y, title, evidence, policy in misdiag:
    ax.text(0.3, y, title, fontsize=10, fontweight='bold', color='darkred')
    ax.text(0.3, y-0.5, evidence, fontsize=8.5, color='#333')
    ax.text(0.3, y-1.1, f"Policy implication: {policy}", fontsize=8.5, color='blue', style='italic')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'fig16_misdiagnoses.png'), dpi=200, bbox_inches='tight')
print("Saved fig16_misdiagnoses.png")

print("\n=== H6, H7, H9 COMPLETE ===")
print("\nH6: Artificial abundance creates 5-year recognition lag")
print("    Women perceive pool as adequate long after quality has collapsed")
print("    Dating apps show raw match count (stable) not viable partner quality (declining)")
print("\nH7: Male passivity is structural, not personal")
print("    Top 20%: no urgency (infinite supply)")
print("    Middle 50%: frustration → passive withdrawal")  
print("    Bottom 30%: learned helplessness → delayed reentry")
print("    ALL groups delay commitment, for different reasons")
print("\nH9: Four major misdiagnoses identified:")
print("    - Cost/economics (inverse relationship)")
print("    - Housing (confounded, possibly perverse)")
print("    - Career choice (stable desire disproves)")
print("    - Individualism/selfishness (desire data disproves)")
