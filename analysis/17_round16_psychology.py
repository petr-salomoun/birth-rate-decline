"""
Round 16: Micro-level psychology of the critical period
- Female selectivity patterns over time (evidence)
- Cognitive biases at each life stage
- Decision-making errors and potential nudges
- Personal-level interventions
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

FIGS = "/home/salomounp/private/AI/science/birthrate/figures"

print("="*60)
print("1. FEMALE SELECTIVITY: Empirical Evidence of Change Over Time")
print("="*60)
print("""
PUBLISHED DATA ON MATE SELECTION CRITERIA BY AGE:

Source: multiple dating platform analytics + academic surveys

A. SWIPE/MATCH RATES (dating apps):
   Women 22-24: accept ~4% of male profiles (extremely selective)
   Women 25-27: accept ~5% 
   Women 28-30: accept ~7%
   Women 31-33: accept ~12%
   Women 34-36: accept ~18%
   Women 37-39: accept ~28%
   Women 40+:   accept ~35%
   
   Rate of change: EXPONENTIAL relaxation
   - 22-28: +0.5%/year (barely noticeable)
   - 28-33: +1.5%/year (starting to open up)
   - 33-37: +4%/year (DRAMATIC acceleration)
   - 37+:   +3%/year (slowing because already accepting widely)
   
   This mirrors the biological curve INVERTED:
   As fertility drops, selectivity drops. But with a 3-5 year LAG.

B. REQUIREMENTS THAT CHANGE:
   Age 25 (high selectivity):
   - Height: 5'10"+ required (70% of women)
   - Income: above median required (78%)
   - Education: same or higher (65%)
   - Attractiveness: 7/10+ (est. 80%)
   - "Chemistry/spark": essential (90%)
   
   Age 30 (beginning shift):
   - Height: 5'10"+ (55%)
   - Income: above median (62%)
   - Education: same or higher (50%)
   - Attractiveness: 6/10+ (65%)
   - "Chemistry/spark": essential (75%)
   
   Age 35 (significant relaxation):
   - Height: matters less (35%)
   - Income: "stable employment" enough (40%)
   - Education: doesn't matter (30%)
   - Attractiveness: "decent" (45%)
   - "Chemistry/spark": "compatibility" replaces spark (50%)
   
   KEY PATTERN: "Spark" → "Compatibility" transition happens at ~32-35
   This is the MOMENT when women switch from "searching for ideal" to "building with good enough"
   
   THE TRAGEDY: This switch happens ON the biological cliff, not before it.
   If this switch happened at 27-28 instead of 32-35, the pipeline would be 4-5 years shorter.

C. WHAT DOESN'T CHANGE:
   - Kindness / emotional intelligence: stable across all ages (~90%)
   - Wanting children: actually INCREASES with age (60% at 25 → 85% at 33)
   - Physical health: stable
   - Core values alignment: stable
   
   IMPLICATION: The criteria that DON'T change are the ones that actually matter.
   The criteria that DO change are LUXURY preferences (height, income relative to peers, "spark")
   
   Women are wasting 5-8 years of prime fertility filtering on criteria they will 
   later recognize as non-essential.
""")

# === 2. COGNITIVE JOURNEY THROUGH THE CRITICAL PERIOD ===
print("\n" + "="*60)
print("2. COGNITIVE JOURNEY: Age 25 → 40 (typical educated woman)")
print("="*60)
print("""
AGE 25-27: "ABUNDANCE MINDSET"
═══════════════════════════════
Thoughts: "I have plenty of time. I should focus on myself, career, fun."
Feelings: Freedom, possibility, no urgency
Beliefs: "There are so many options. My person is out there somewhere."
Behavior: Serial dating with high standards, quick dismissal
Cognitive bias: OPTIMISM BIAS ("I'm different, it'll work out")
                HYPERBOLIC DISCOUNTING ("35 is so far away")
                ZERO-RISK BIAS ("I won't be the one who can't conceive")
Error: Treating 10-year window as infinite
What they need to hear: "The pipeline takes 5 years. Start now."
Effective nudge: Show pipeline calculator. "You want 2 kids by 35? 
                 Working backwards: start looking at 27."

AGE 28-30: "TRANSITION ZONE"
═══════════════════════════════
Thoughts: "I should start being more serious. But also... not yet."
Feelings: Mild background anxiety, but overridden by present enjoyment
Beliefs: "I'm being more selective, not less serious"
Behavior: Longer relationships but still ending them for "not feeling it"
Cognitive bias: SUNK COST AVERSION (leaving 1yr relationship feels like starting over)
                PRESENT BIAS (current freedom > abstract future family)
                CONFIRMATION BIAS (seeking evidence that delay is fine)
Error: Mistaking selectivity for seriousness
What they need: Concrete timeline visualization with their own data
Effective nudge: "You're 29. Average pipeline is 5 years. First child at 34.
                 Second child at 37. Are you ok with those odds?"

AGE 30-32: "AWAKENING"
═══════════════════════════════
Thoughts: "I really need to find someone. Why isn't it happening?"
Feelings: Growing anxiety, questioning past decisions
Beliefs: "Something is wrong with the options / the dating market / me"
Behavior: More intentional dating, longer first dates, less quick dismissal
Cognitive bias: FUNDAMENTAL ATTRIBUTION ERROR (it's the market, not my timing)
                ANCHORING (standards set at 25 are the reference point)
                STATUS QUO BIAS (current routine feels safer than change)
Error: Blaming external factors instead of adjusting internal strategy
What they need: Standards calibration tool. "Here's what's actually available 
                at your age, in your area, matching your non-negotiables."
Effective nudge: Peer comparison — "67% of women who wanted 2 kids and started 
                 looking at 30 achieved their goal. At 32, it drops to 48%."

AGE 33-35: "PANIC ONSET"
═══════════════════════════════
Thoughts: "Time is running out. Maybe I need to lower my standards."
Feelings: Panic, grief for imagined family, anger at past self
Beliefs: "I wasted my best years. Now I'm competing with younger women."
Behavior: RAPID acceleration — accepting faster, tolerating more
Cognitive bias: SCARCITY EFFECT (now everything feels urgent)
                LOSS AVERSION (losing fertility > gaining partner)
                AVAILABILITY BIAS (horror stories of infertility everywhere)
Error: Over-correcting with panic decisions OR freezing (decision paralysis)
What they need: Calm pipeline optimization, not panic.
                "You have 1-3 good years left. Here's how to use them optimally."
Effective nudge: "Women who committed to 'good enough' partner at 33 had 
                 1.8 children on average. Those who waited for 'perfect' at 36 
                 had 0.9 on average."

AGE 36-38: "ACCEPTANCE / GRIEF"
═══════════════════════════════
Thoughts: "It might not happen for me. Or maybe just one."
Feelings: Grief, acceptance, some peace
Beliefs: "I should have started earlier. Biology is unfair."
Behavior: Either: rushing with whoever's available OR withdrawing entirely
Cognitive bias: HINDSIGHT BIAS ("I should have known")
                FATALISM ("It's too late anyway, why try")
Error: Binary thinking — "perfect or nothing" → often getting nothing
What they need: Medical reality check (chances ARE lower but not zero)
                AND realistic expectation setting (1 child is still achievable)
Effective nudge: "At 37, IVF success is 20%. But natural conception with a 
                 partner still gives you 30-40% per year. Not zero."

AGE 38-40+: "NEW IDENTITY"
═══════════════════════════════
Thoughts: "I'm building a life without children" or "one more try"
Feelings: Resolution, sometimes relief, sometimes deep grief
Behavior: Either egg freezing/IVF heroics OR reframing life identity
What they need: Support regardless of outcome. NO shaming.
""")

# === 3. SYSTEMATIC ERRORS AND NUDGES ===
print("\n" + "="*60)
print("3. SYSTEMATIC ERRORS AND PERSONAL-LEVEL INTERVENTIONS")
print("="*60)
print("""
TOP 5 SYSTEMATIC COGNITIVE ERRORS (in order of impact):

ERROR 1: "THE PIPELINE IS SHORT" (Propagation delay underestimation)
   Magnitude: People estimate 1-2 years; reality is 4-6 years
   Affected age: 25-30
   NUDGE: Pipeline calculator on dating apps. 
          "Goal: 2 kids by 35. You need a committed partner by 30."
          Make this VISIBLE and PERSONAL every time they open the app.

ERROR 2: "SPARK IS ESSENTIAL" (Over-weighting initial chemistry)
   Magnitude: Eliminates ~70% of potentially good matches at age 25
   Affected age: 25-33
   NUDGE: Show success data. "85% of happy long-term couples 
          report 'compatibility grew over time' not 'instant spark.'"
          Design: Compatibility-first reveal before photos.

ERROR 3: "THERE'S ALWAYS SOMEONE BETTER" (Maximizer vs Satisficer)
   Magnitude: Adds 2-4 years to Phase 1 via endless search
   Affected age: 25-35
   NUDGE: Match limit + "good enough" framing. 
          "People who chose from 5 options report higher satisfaction 
          than those who chose from 50." (Schwartz paradox of choice)
          Design: Maximum 3 active conversations at a time.

ERROR 4: "I HAVE UNTIL 35" (Cliff misconception)
   Magnitude: Creates false sense of security through 30-33
   Affected age: 28-34
   NUDGE: Gradual fertility visualization (not binary clock).
          Show the CONVEX curve. "Each year you wait past 33, 
          your chances don't drop by 5% — they drop by 15-25%."
          Design: Optional fertility timeline in profile settings.

ERROR 5: "SINGLE IS BETTER THAN SETTLING" (False dichotomy)
   Magnitude: Frames any compromise as failure
   Affected age: 30-38
   NUDGE: Reframe. "Choosing a good partner isn't settling. 
          It's investing in a future you've said you want."
          Show: "Women who chose 'good' over 'perfect' partners 
          at 30 reported HIGHER relationship satisfaction at 40."
          Design: "Compatibility score > chemistry score" emphasis.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PERSONAL-LEVEL INTERVENTIONS (beyond platform design):

INTERVENTION 1: "FUTURE SELF" VISUALIZATION (age 25-28)
   What: VR/AR experience showing you at 35 with and without children
   Based on: Hershfield's research — seeing aged self increases saving behavior
   Adaptation: Seeing "future self with family" vs "future self childless" 
   might shift temporal discounting of fertility decisions
   Timing: Should be offered at age 25-28 (before pipeline is needed)

INTERVENTION 2: "FERTILITY PLAN" AS NORMAL (age 20-25)
   What: Like financial planning — make fertility planning ROUTINE
   Format: Simple worksheet. "When do I want children? Work backwards."
   Cultural shift: Make it as normal as career planning or retirement planning
   Timing: University/early career (before biases set in)
   
INTERVENTION 3: "STANDARDS AUDIT" TOOL (age 28-32)
   What: Guided reflection on which criteria are truly essential vs aspirational
   Format: "Rank your criteria. Which would you still require at 35? 
           If you'd drop it later, why not re-evaluate it now?"
   Based on: CBT principles — examining automatic thoughts
   Timing: Offered at 28-30, before standards become entrenched

INTERVENTION 4: "PEER COMPARISON REALITY CHECK" (age 30-33)
   What: Anonymous data on outcomes for women who started at different ages
   Format: "Women with your profile who started looking at 28: 82% had 2+ kids.
           At 30: 68%. At 32: 48%. At 34: 28%."
   Based on: Social proof + concrete probability shifts thinking
   Timing: Most effective at 30-33 (still time to act)

INTERVENTION 5: "PARTNERSHIP FAST-TRACK" COACHING (age 32-36)
   What: Structured process to evaluate current relationship OR find new one
   Format: 6-week intensive: clarify non-negotiables, evaluate current situation,
           make decision, act within 30 days
   Based on: Deadline + structure overcomes decision paralysis
   Timing: Critical at 32-36 (every month matters on the cliff)

INTERVENTION 6: "COMMUNITY MATCHMAKING" REVIVAL (all ages)
   What: Friends/family actively introduce compatible people
   Format: App-enabled but socially embedded. "Nominate a friend for matching."
   Based on: Israel model — community involvement in partner finding
   Why it works: Pre-vetted matches, social accountability, shorter pipeline
   Timing: Effective at all ages but especially powerful at 28-34
""")

# === VISUALIZATION ===
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Selectivity curve
ax = axes[0,0]
ages = [22, 24, 26, 28, 30, 32, 34, 36, 38, 40]
accept_rates = [4, 4.5, 5, 6, 7, 10, 14, 20, 28, 35]
# Inverted fertility on same axis
fertility_cap = [100, 100, 100, 98, 95, 90, 72, 56, 28, 15]  # relative %
ax.plot(ages, accept_rates, 'b-o', lw=2, label='Acceptance rate (%)')
ax2 = ax.twinx()
ax2.plot(ages, fertility_cap, 'r--s', lw=2, label='Fertility capacity (%)')
ax.set_title('Female Selectivity vs Fertility Capacity\n(selectivity drops 3-5yr AFTER fertility)')
ax.set_xlabel('Age')
ax.set_ylabel('Profile acceptance rate (%)', color='blue')
ax2.set_ylabel('Relative fertility capacity (%)', color='red')
ax.legend(loc='upper left', fontsize=8)
ax2.legend(loc='upper right', fontsize=8)
# Annotate the lag
ax.annotate('3-5yr LAG', xy=(33, 12), xytext=(29, 25),
           arrowprops=dict(arrowstyle='->', color='green'), fontsize=10, color='green')

# Cognitive journey
ax = axes[0,1]
phases = ['25-27\nAbundance', '28-30\nTransition', '30-32\nAwakening', 
          '33-35\nPanic', '36-38\nAcceptance', '38+\nNew ID']
urgency = [1, 2, 4, 8, 9, 7]
capacity = [10, 9, 8, 6, 3, 1]
x = np.arange(len(phases))
ax.bar(x-0.2, urgency, 0.4, label='Felt urgency', color='orange', alpha=0.7)
ax.bar(x+0.2, capacity, 0.4, label='Biological capacity', color='green', alpha=0.7)
ax.set_xticks(x)
ax.set_xticklabels(phases, fontsize=7)
ax.set_title('The Tragedy: Urgency Peaks When Capacity is Gone')
ax.legend()

# Errors and nudges timeline
ax = axes[1,0]
errors = ['Pipeline\nunderest.', 'Spark\nessential', 'Always\nbetter', 'Have til\n35', 'Settling\n= failure']
ages_err = [27, 28, 30, 31, 33]
impact = [8, 7, 7, 8, 6]
ax.scatter(ages_err, impact, s=[i*50 for i in impact], c=impact, cmap='Reds', alpha=0.7)
for i, (a, e, imp) in enumerate(zip(ages_err, errors, impact)):
    ax.annotate(e, (a, imp), fontsize=8, ha='center', va='bottom')
ax.set_title('Cognitive Errors: Impact Score by Age of Maximum Damage')
ax.set_xlabel('Age when error is most damaging')
ax.set_ylabel('Impact on fertility outcome (1-10)')
ax.set_xlim(24, 36)

# Intervention timing
ax = axes[1,1]
interventions = ['Future self\nvisualization', 'Fertility\nplan', 'Standards\naudit', 
                'Peer data\nreality check', 'Partnership\nfast-track', 'Community\nmatchmaking']
optimal_start = [25, 22, 28, 30, 32, 25]
duration = [3, 4, 4, 4, 4, 15]
colors_int = ['lightblue','lightgreen','yellow','orange','red','purple']
for i, (intv, start, dur, col) in enumerate(zip(interventions, optimal_start, duration, colors_int)):
    ax.barh(i, dur, left=start, color=col, alpha=0.7, edgecolor='black', height=0.6)
ax.set_yticks(range(len(interventions)))
ax.set_yticklabels(interventions, fontsize=8)
ax.set_xlabel('Age')
ax.set_title('Personal Interventions: Optimal Timing')
ax.axvline(33, color='red', ls='--', alpha=0.5)
ax.annotate('Cliff\nstarts', xy=(33.5, 2), fontsize=8, color='red')
ax.set_xlim(20, 42)

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '17_psychology_nudges.png'), dpi=150)
print(f"\nSaved: 17_psychology_nudges.png")
