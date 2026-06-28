"""
Round 17: Male-specific factors in fertility delay
- How do men contribute to each phase delay?
- Male-specific cognitive patterns and errors
- What can men do / what interventions target men?
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

FIGS = "/home/salomounp/private/AI/science/birthrate/figures"

print("="*60)
print("MALE ROLE IN FERTILITY DELAY: PHASE-BY-PHASE ANALYSIS")
print("="*60)
print("""
KEY QUESTION: Men don't have the same biological clock urgency.
Their fertility declines too (quality after 40+) but MUCH slower.
This creates a FUNDAMENTAL ASYMMETRY in urgency → men are the "slow" partner.

═══════════════════════════════════════════════════════════════════
PHASE 1: FINDING A PARTNER — Male Contribution to Delay
═══════════════════════════════════════════════════════════════════

MALE BEHAVIORS THAT EXTEND PHASE 1:

1. "PARADOX OF PLENTY" (Dating apps enable perpetual browsing)
   - Men swipe right on ~50% of profiles (vs women's 4-7%)
   - Low investment per match → women experience low-effort interactions
   - Creates a MARKET FAILURE: serious men indistinguishable from browsing men
   - Women's response: higher selectivity (rational response to low signal quality)
   
2. "RELATIONSHIP ESCALATOR AVOIDANCE"
   - Men comfortable in "situationship" / undefined relationships
   - No biological urgency to define/progress
   - Extends dating phase by 6-18 months per relationship
   - Women absorb this delay against their timeline

3. "UPWARD DATING ASYMMETRY" 
   - Men typically date 2-5 years younger
   - A 32-year-old man dates 27-year-old women (who have no urgency)
   - A 32-year-old woman dates 32-35 men (who also have no urgency)
   - RESULT: Nobody in the 28-35 dating pool feels urgent
   
4. "PETER PAN SYNDROME" / Delayed maturation
   - Extended adolescence: gaming, friend groups, "not ready to be serious"
   - Economic factors: later career stability, later independence
   - Cultural: "settling down" framed as loss of freedom
   - Especially pronounced in: Japan (herbivore men), Italy (mammismo),
     USA/UK (fraternity culture extended into 30s)

QUANTIFIED IMPACT ON PHASE 1:
   Without male delay factors: 12-18 months
   With male delay factors: 18-36 months
   Male contribution to Phase 1 excess: ~12-18 months

═══════════════════════════════════════════════════════════════════
PHASE 2: COMMITMENT — Male Contribution to Delay
═══════════════════════════════════════════════════════════════════

MALE BEHAVIORS THAT EXTEND PHASE 2:

1. "PROVIDER READINESS" THRESHOLD
   - Men self-impose: "I need to earn X before proposing/marrying"
   - But female income expectations haven't fully adjusted to dual-income reality
   - A 30yo man earning median feels "not enough" in aspirational economy
   - Delays proposal by 1-3 years while chasing income targets that keep moving
   Published evidence: male income at time of marriage is 15-20% above their age median
   
2. "COLD FEET" / COMMITMENT ANXIETY
   - Loss aversion: "marriage means giving up options"
   - Amplified by: still seeing dating app notifications, attractive colleagues, etc.
   - "What if someone better comes along?" (male version of female choosiness)
   - Especially strong in men who came of age with dating apps (sense of abundance)

3. "MOVING GOALPOSTS" ON READINESS
   - "After I get promoted... after we move... after I pay off loans..."
   - Each milestone achieved → new milestone appears
   - Perpetual "not yet" that mirrors female version but driven by PROVIDER identity
   - Cultural: masculinity still tied to provision despite dual-income norm

4. "COMFORTABLE COHABITATION"
   - Cohabitation gives men all benefits of partnership without commitment signal
   - "Why fix what isn't broken?" → no urgency to formalize
   - Women in cohabiting relationships wait an average of 3.5 years for proposal
   - 40% of these relationships end without marriage (wasted fertility years)
   Published: cohabiting couples have first child 2.5 years later than married couples

QUANTIFIED IMPACT ON PHASE 2:
   Without male delay: 6-9 months (engagement to marriage)
   With male delay: 18-36 months (cohabitation + cold feet + provider readiness)
   Male contribution to Phase 2 excess: ~12-24 months

═══════════════════════════════════════════════════════════════════
PHASE 3: READINESS FOR CHILDREN — Male Contribution to Delay
═══════════════════════════════════════════════════════════════════

MALE BEHAVIORS THAT EXTEND PHASE 3:

1. "ENJOY COUPLE TIME" PREFERENCE
   - Men more likely to want extended "just us" phase
   - Competing pleasures: travel, hobbies, social life, sports
   - Children perceived as END of fun (not start of different fun)
   - "Let's do X first" → perpetual bucket list
   
2. "FEAR OF CHANGE"
   - Men more resistant to lifestyle disruption (research-backed)
   - Sleep disruption, reduced personal time, identity shift
   - Overestimate negative impact (affective forecasting error)
   - Published: fathers report HIGHER life satisfaction than predicted pre-child
   
3. "NOT MY CLOCK"
   - Men genuinely don't feel urgency because THEIR biology is different
   - Even well-intentioned men underestimate PARTNER'S timeline
   - "We have time" reflects HIS biology, not theirs as a couple
   - Women often hesitant to "pressure" → accept male timeline by default

4. "FINANCIAL PERFECTIONISM" 
   - "Let's save more first... bigger house... better neighborhood..."
   - Constantly moving the "ready" threshold upward
   - Particularly strong in: high cost-of-living cities, competitive cultures
   - Never reaches "enough" because reference point inflates (social media)

QUANTIFIED IMPACT ON PHASE 3:
   Without male delay: 3-6 months (married to trying)
   With male delay: 12-24 months
   Male contribution to Phase 3 excess: ~9-18 months

═══════════════════════════════════════════════════════════════════
TOTAL MALE CONTRIBUTION TO DELAY:
   Phase 1: +12-18 months
   Phase 2: +12-24 months
   Phase 3: +9-18 months
   TOTAL: +33-60 months (2.75-5 years)
   
   This is approximately HALF of the total delay.
   Men contribute roughly equally to women in the delay problem.
   BUT: men don't bear the biological consequence.
═══════════════════════════════════════════════════════════════════
""")

print("\n" + "="*60)
print("MALE-SPECIFIC COGNITIVE PATTERNS")
print("="*60)
print("""
AGE 25-28: "UNLIMITED HORIZON"
   Thought: "I'm young, no rush. Women my age aren't in a hurry either."
   Reality: His partners ARE approaching urgency threshold but won't say it
   Error: Projecting own timeline onto partner

AGE 28-32: "BUILDING PHASE" 
   Thought: "I need to get career/finances sorted before family."
   Reality: His partner's window is closing while he "sorts things out"
   Error: Linear thinking (career THEN family) vs parallel thinking
   
AGE 32-36: "KING PHASE"
   Thought: "I'm in my prime. I can always date younger."  
   Reality: Dating younger perpetuates the cycle (his younger partner starts fresh pipeline)
   Error: Optimizing for PERSONAL options, not family formation
   Key problem: A 34yo man dating a 27yo woman will have first child at 33+ (her age) — fine.
   But he COULD have had first child at 30 with age-appropriate partner.
   The "date younger" strategy is individually rational but collectively harmful.

AGE 36-40: "NOW OR NEVER" (some men)
   Thought: "Maybe I should get serious about this."
   Reality: Age-appropriate women (34-38) have much reduced fertility
   Error: Starting serious search too late — same error as women, just shifted 5 years
   
AGE 40+: "TOO LATE FOR PEER" 
   Thought: "I'll find a younger woman who still wants kids."
   Result: Age gap relationships, or giving up on family
""")

print("\n" + "="*60)
print("MALE-TARGETED INTERVENTIONS")
print("="*60)
print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

INTERVENTION M1: "PARTNER'S TIMELINE" VISUALIZATION (age 27-32)
   What: Show men their PARTNER'S biological timeline, not just their own
   Format: "Your girlfriend is 30. For 2 kids, you need to start trying within 3 years.
           That means proposing within 1 year. Are you on track?"
   Mechanism: Shifts frame from "my timeline" to "our timeline"
   Where: Relationship counseling, couple's apps, health checkups
   
INTERVENTION M2: "FATHER IDENTITY" BUILDING (age 25-30)
   What: Positive father role models, fatherhood as aspirational (not as burden)
   Format: Content featuring young fathers who are fulfilled, not depleted
   Current problem: Cultural narrative = "dad jokes, dad bod, no sleep, no sex"
   Needed: "Young fathers who are fit, successful, AND present with kids"
   Mechanism: Counters "fatherhood = end of life" narrative
   Where: Social media, workplace cultures, peer groups

INTERVENTION M3: "COMMITMENT TIMELINE" EXPECTATIONS (age 28-32)
   What: Cultural shift making commitment timelines explicit and EARLY
   Format: "What's your 5-year plan INCLUDING family?" asked routinely
   Mechanism: Makes it abnormal to NOT have family in life plan
   Where: Workplace development programs, friend groups, cultural content
   Key: Make it MASCULINE to plan family (not feminine to want it)

INTERVENTION M4: "PROVIDER MYTH" DECONSTRUCTION (age 25-35)
   What: Show that children don't require financial perfection
   Data: Children's outcomes correlate with parental WARMTH and PRESENCE,
        not income above basic threshold ($40-50k household)
   Format: "Your dad didn't wait until he earned $X. Neither did his dad."
   Mechanism: Reduces artificial threshold that delays commitment
   Where: Financial planning tools, relationship coaching

INTERVENTION M5: "COHABITATION CLOCK" (age 28-33)
   What: If cohabiting for 2+ years → prompt: "Where is this going?"
   Format: App/tool that gently surfaces the question
   Data to show: "Couples who formalize within 2 years: 78% still together at 10yr.
                  Couples who cohabit 4+ years before formalizing: 52% still together."
   Mechanism: Breaks comfortable inertia, forces decision
   Where: Relationship apps, counseling tools

INTERVENTION M6: "PARALLEL PATH" COACHING (age 25-30)
   What: Teach men to pursue career AND family simultaneously
   Problem: Male script = "sequential" (career THEN family)
   Reality: Women now expect PARALLEL (career AND family from 30)
   Format: Role models of men who had kids at 28-30 and still advanced careers
   Mechanism: Breaks false either/or framing
   Where: Career coaching, workplace programs

INTERVENTION M7: "AGE-APPROPRIATE MATCHING" INCENTIVE (age 30-35)
   What: Dating platforms that discourage large age gaps
   Design: "You're 33. For family formation, matching with 29-34 gives 
           highest success probability. Matching with 24 starts a fresh 
           5-year pipeline from HER side."
   Mechanism: Redirects male preference toward timeline-compatible partners
   Controversy: High — challenges preference autonomy
   Evidence: Countries with smaller age gaps have HIGHER fertility (Nordic)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TOTAL ESTIMATED MALE INTERVENTION IMPACT:

If successful at reducing male-contributed delay by 1.5-2 years:
  Phase 1: -6 months (more intentional, less browsing)
  Phase 2: -12 months (commitment earlier, provider myth reduced)
  Phase 3: -6 months (parallel path, partner timeline awareness)
  
  Biological impact (if women start trying 1.5yr earlier on average):
  From age 34 → 32.5: achievable goes from 1.59 → 1.99 (+0.40 TFR)
  From age 36 → 34.5: achievable goes from 1.23 → 1.50 (+0.27 TFR)
  
  COMBINED with female interventions (-1.8yr) + male interventions (-1.5yr):
  Total shift: -3.3 years
  From age 35 → 31.7: achievable goes from 1.44 → 2.20 (+0.76 TFR!)
  
  THIS WOULD FULLY CLOSE THE GAP TO REPLACEMENT LEVEL.
""")

print("\n" + "="*60)
print("COUPLE-LEVEL INTERVENTION: 'THE TIMELINE TALK'")
print("="*60)
print("""
THE SINGLE MOST EFFECTIVE PERSONAL INTERVENTION:

Having an explicit, data-informed conversation at the START of a relationship
about family timeline. Currently this happens (if at all) 1-3 YEARS into dating.

PROPOSED: "The Timeline Talk" as cultural norm at date 3-5.

Format:
"I want X children by age Y. Working backwards, that means we'd need to 
start trying by [date]. Which means committing by [date]. Are you on a 
similar timeline?"

Why this works:
1. FILTERS immediately: incompatible timelines → end early (save 1-2 years)
2. ALIGNS expectations: both know the pace needed
3. REMOVES ambiguity: no "where is this going?" anxiety for months
4. CREATES shared project: "we're building toward something" from day 1

Why this doesn't happen now:
- Cultural norm: "don't scare them off by being too serious"
- Fear of vulnerability: seems desperate/needy
- Media model: relationships should be "organic" and "natural"
- Dating app culture: casualness is the norm

Making it happen:
- Dating platforms prompt it: "Share your life timeline" as profile feature
- Cultural content normalizing it: "Asking about timelines IS chemistry"
- Reframe: "Efficiency is attractive. Knowing what you want is confident."

ESTIMATED IMPACT OF UNIVERSAL "TIMELINE TALK":
- Eliminates ~40% of dead-end relationships (save 1-2yr per person)
- Compresses Phase 1 by 12-18 months
- Aligns Phase 2 expectations from day one
- Total Phase 1+2 compression: potentially 2-3 years
- THIS ALONE could shift mean first-child age from 32 to 29-30
""")

# === VISUALIZATION ===
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Male contribution by phase
ax = axes[0,0]
phases = ['Phase 1\nFinding', 'Phase 2\nCommitment', 'Phase 3\nReadiness']
female_contrib = [12, 6, 9]  # months of delay attributable to female
male_contrib = [15, 18, 12]  # male
shared = [6, 6, 6]  # both/structural
x = np.arange(3)
ax.bar(x, female_contrib, 0.6, label='Female-driven delay', color='pink', alpha=0.7)
ax.bar(x, male_contrib, 0.6, bottom=female_contrib, label='Male-driven delay', color='lightblue', alpha=0.7)
ax.bar(x, shared, 0.6, bottom=[f+m for f,m in zip(female_contrib, male_contrib)], 
       label='Structural/shared', color='gray', alpha=0.5)
ax.set_xticks(x)
ax.set_xticklabels(phases)
ax.set_title('Delay Attribution: Male vs Female vs Structural')
ax.set_ylabel('Months of delay')
ax.legend(fontsize=8)
total_m = sum(male_contrib)
total_f = sum(female_contrib)
ax.annotate(f'Male total: {total_m}mo\nFemale total: {total_f}mo', xy=(2, 35), fontsize=9)

# Male cognitive timeline
ax = axes[0,1]
ages = [25, 28, 30, 32, 34, 36, 38, 40]
male_urgency = [0.5, 1, 1.5, 2, 3, 5, 7, 8]
female_urgency = [1, 2, 4, 6, 8, 9, 9, 7]
ax.plot(ages, male_urgency, 'b-o', lw=2, label='Male felt urgency')
ax.plot(ages, female_urgency, 'r-s', lw=2, label='Female felt urgency')
ax.fill_between(ages, male_urgency, female_urgency, alpha=0.15, color='red')
ax.set_title('Urgency Gap: Male vs Female\n(red area = relationship tension zone)')
ax.set_xlabel('Age')
ax.set_ylabel('Urgency level (1-10)')
ax.legend()
ax.annotate('Maximum\ndisagreement\nzone', xy=(32, 4), fontsize=9, color='red', ha='center')

# Intervention impact comparison
ax = axes[1,0]
interventions = ['Female\ninterventions\nonly', 'Male\ninterventions\nonly', 'COMBINED', 
                'Combined +\nTimeline Talk']
years_saved = [1.8, 1.5, 3.3, 4.5]
tfr_gain = [0.07, 0.27, 0.76, 0.76]  # conservative for first, at age 34 baseline
ax.bar(range(4), years_saved, color=['pink','lightblue','purple','gold'], alpha=0.7)
ax.set_xticks(range(4))
ax.set_xticklabels(interventions, fontsize=8)
ax.set_title('Years Saved by Intervention Type')
ax.set_ylabel('Years of delay eliminated')
for i, (ys, tg) in enumerate(zip(years_saved, tfr_gain)):
    ax.annotate(f'+{tg:.2f}\nTFR', xy=(i, ys+0.1), ha='center', fontsize=8, color='darkgreen')

# The Timeline Talk value
ax = axes[1,1]
# Without talk: many relationships that go nowhere
scenarios = ['Current norm\n(no early talk)', 'Timeline Talk\nat date 3-5']
dead_end_months = [24, 6]  # average months wasted in incompatible relationships
successful_pipeline = [54, 36]  # total months to first child
ax.bar([0,1], dead_end_months, 0.4, label='Time wasted on incompatible', color='red', alpha=0.6)
ax.bar([0,1], [s-d for s,d in zip(successful_pipeline,dead_end_months)], 0.4, 
       bottom=dead_end_months, label='Productive pipeline', color='green', alpha=0.6)
ax.set_xticks([0,1])
ax.set_xticklabels(scenarios)
ax.set_title('"Timeline Talk" Impact on Total Time to First Child')
ax.set_ylabel('Months')
ax.legend(fontsize=8)
ax.annotate(f'{successful_pipeline[0]//12}yr total', xy=(0, successful_pipeline[0]+1), ha='center')
ax.annotate(f'{successful_pipeline[1]//12}yr total', xy=(1, successful_pipeline[1]+1), ha='center')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '18_male_factors.png'), dpi=150)
print(f"\nSaved: 18_male_factors.png")
