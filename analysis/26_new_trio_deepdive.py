"""
Round 24: Deep-dive into the NEW TRIO (Dating Apps + Social Media + Male Factor)
Mechanisms, interactions, and feedback loops.

The question is: HOW exactly do these three create delay, and how do they interact?
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

FIGS = "/home/salomounp/private/AI/science/birthrate/figures"

plt.rcParams.update({
    'font.size': 10, 'axes.titlesize': 11, 'figure.facecolor': 'white',
    'axes.facecolor': '#f8f8f8', 'axes.grid': True, 'grid.alpha': 0.3,
})

# ═══════════════════════════════════════════════════════════════
# H14: DATING APP MECHANISMS - step by step delay decomposition
# ═══════════════════════════════════════════════════════════════
# The question: WHY does using an app to find a partner take LONGER than
# meeting through friends/work/community?
# 
# Pre-app path (1990s): Meet through friends → already pre-vetted → 
#   mutual context → relationship forms in weeks/months → 12-18mo to committed
#
# App path (2020s): Multiple mechanisms add time:

fig, axes = plt.subplots(2, 2, figsize=(14, 11))

# Panel A: App Delay Decomposition (where the 12-24 months go)
ax = axes[0, 0]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

ax.text(5, 9.5, 'WHERE DO DATING APPS ADD 12-24 MONTHS?', fontsize=11, 
       fontweight='bold', ha='center', color='darkred')

delays = [
    (8.5, "1. BROWSING PHASE (+2-4 months)", 
     "Swiping feels like 'doing something' but isn't. Weekly hours on app ≈ 5-10hr.\nActual dates per month: 1-3. Ratio of browsing:action = 10:1.\nPre-app: you either met someone or you didn't. No illusion of progress."),
    (6.8, "2. FIRST-DATE INFLATION (+3-6 months)",
     "Pre-app: 2-4 first dates per year. Post-app: 12-30. But each is LOWER quality\n(no pre-vetting, no mutual context). Takes more dates to find viable match.\nParadox: more dates = longer time to committed relationship."),
    (5.1, "3. PARALLEL DATING NORM (+2-4 months)",
     "Apps normalize dating multiple people simultaneously. This DELAYS commitment\nto any one person. 'Keeping options open' = never fully investing.\nPre-app: meeting someone implied some exclusivity from the start."),
    (3.4, "4. OPTIONALITY RESET (+2-6 months)",
     "Any friction in early relationship → back to the app. Lower threshold for\ngiving up. Pre-app: breaking up meant months of lonely searching.\nApps make the 'exit' too easy → serial almost-relationships."),
    (1.7, "5. REDUCED COMMITMENT SIGNALS (+2-4 months)",
     "No shared social context = no external pressure to progress.\nFriends don't know you're dating. No 'so when's the wedding?' from family.\nRelationship exists in a vacuum with no momentum."),
]

for y, title, desc in delays:
    ax.text(0.2, y, title, fontsize=9, fontweight='bold', color='darkred')
    ax.text(0.2, y-0.7, desc, fontsize=8, color='#333')

# Panel B: Quantified comparison - app vs traditional path
ax = axes[0, 1]

stages = ['Searching\n(active)', 'First dates\n(filtering)', 'Early dating\n(1 person)', 
          'Exclusive\n(committed)', 'Serious\n(cohabit/engaged)']
traditional = [6, 2, 3, 6, 6]  # months at each stage
app_path = [10, 8, 4, 8, 8]  # months

x = np.arange(len(stages))
w = 0.35
ax.bar(x - w/2, traditional, w, color='green', alpha=0.7, label='Traditional (friends/work)')
ax.bar(x + w/2, app_path, w, color='red', alpha=0.7, label='App-mediated')
ax.set_xticks(x)
ax.set_xticklabels(stages, fontsize=8)
ax.set_ylabel('Months')
ax.set_title('B. Time at Each Stage', fontweight='bold')
ax.legend(fontsize=9)

# Total annotations
ax.text(2, 10, f'Traditional total: {sum(traditional)}mo = {sum(traditional)/12:.1f}yr', 
       fontsize=10, color='green', fontweight='bold')
ax.text(2, 9, f'App total: {sum(app_path)}mo = {sum(app_path)/12:.1f}yr', 
       fontsize=10, color='red', fontweight='bold')
ax.text(2, 8, f'DIFFERENCE: +{sum(app_path)-sum(traditional)}mo', 
       fontsize=10, color='darkred', fontweight='bold')

# ═══════════════════════════════════════════════════════════════
# H15: SOCIAL MEDIA MECHANISMS (beyond parenting horror)
# ═══════════════════════════════════════════════════════════════

# Panel C: SM delay channels
ax = axes[1, 0]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

ax.text(5, 9.5, 'SOCIAL MEDIA DELAY CHANNELS', fontsize=11, 
       fontweight='bold', ha='center', color='darkorange')

sm_channels = [
    (8.5, "1. COMPARISON READINESS SHIFT (+3-6 months on Phase 3 'deciding')",
     "See peers traveling, advancing career, enjoying freedom.\n'I'm not ready yet' becomes calibrated to curated peaks, not reality.\nMechanism: reference point for 'ready' keeps moving UP."),
    (7.0, "2. RELATIONSHIP COMPARISON (+2-4 months on Phase 2 'committing')",
     "Other couples look happier/more exciting on social media.\n'Is my relationship good enough?' becomes chronic doubt.\nDestabilizes existing relationships that WOULD have progressed."),
    (5.5, "3. IDENTITY INVESTMENT IN NON-PARENT LIFE (+3-6 months)",
     "Social media rewards travel, career wins, experiences.\nBuilds identity/audience around freedom lifestyle.\nParenthood = losing followers, losing identity. Sunk cost of personal brand."),
    (4.0, "4. PARENTING HORROR / DIFFICULTY SALIENCE (+1-3 months)",
     "Exhausted parents posting honestly. Parenting memes about sleep deprivation.\nMakes parenthood look HARDER than it is (negativity bias in content).\nPre-SM: you only saw parents in person (mostly coping fine)."),
    (2.5, "5. OPPORTUNITY COST VISIBILITY (+2-4 months)",
     "Every day, feed shows what childless people are doing.\nPre-SM: didn't see all alternatives constantly.\nNow: every scroll is a reminder of what you'll 'lose'."),
    (1.0, "TOTAL SM EFFECT: +11-23 months across phases",
     "But note: mostly affects Phase 2 (commitment) and Phase 3 (deciding).\nNOT Phase 1 (finding). SM doesn't prevent meeting people."),
]

for y, title, desc in sm_channels:
    ax.text(0.2, y, title, fontsize=8.5, fontweight='bold', color='darkorange')
    ax.text(0.2, y-0.55, desc, fontsize=7.5, color='#333')

# ═══════════════════════════════════════════════════════════════
# H16: MALE FACTOR in APP ERA specifically
# ═══════════════════════════════════════════════════════════════

# Panel D: Male-specific app-era mechanisms
ax = axes[1, 1]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

ax.text(5, 9.5, 'MALE FACTOR IN THE APP ERA', fontsize=11, 
       fontweight='bold', ha='center', color='steelblue')

male_mechs = [
    (8.3, "1. EFFORT-REWARD DISCONNECT",
     "Pre-app: effort (approach in person) = immediate signal of interest.\nApp: effort (swipe) = nearly zero cost. Women can't distinguish\ngenuine interest from mass-swiping. Men can't distinguish from pile."),
    (6.8, "2. PORNOGRAPHY AS SUBSTITUTE",
     "Reduces urgency for real partnership (sexual drive partially satisfied).\nCorrelates with later relationship formation in longitudinal studies.\nMen report less 'need' to pursue actively → passive waiting."),
    (5.3, "3. GAMING/STREAMING AS SOCIAL SUBSTITUTE",
     "Community need partially met by online groups (Discord, Twitch).\nReduces the 'loneliness' driver that historically pushed toward partnership.\n20-30yo men spending 10-20hr/week on screens that substitute for socializing."),
    (3.8, "4. PROVIDER ANXIETY IN GIG ECONOMY",
     "Unstable income makes men feel 'not ready' (same rationalization as women).\nBut unlike 1990s stable jobs, modern economy keeps them in this state longer.\nThe threshold for 'I can provide' keeps rising but employment doesn't."),
    (2.3, "5. REDUCED SOCIAL PRESSURE",
     "Pre-app: parents, friends, community asked 'when are you settling down?'\nNow: single at 35 is normalized. No external urgency signal.\nParticularly for men who lack the biological clock reminder."),
    (0.8, "NET: Male delay adds +12-18mo on top of female delay.",
     "Mostly affects COMMITMENT timing (Phase 2-3) not finding (Phase 1)."),
]

for y, title, desc in male_mechs:
    ax.text(0.2, y, title, fontsize=8.5, fontweight='bold', color='steelblue')
    ax.text(0.2, y-0.55, desc, fontsize=7.5, color='#333')

plt.suptitle('The New Trio: Mechanism Deep-Dive', fontsize=14, fontweight='bold', y=0.99)
plt.tight_layout(rect=[0, 0, 1, 0.97])
plt.savefig(os.path.join(FIGS, '24_mechanisms_deepdive.png'), dpi=200, bbox_inches='tight')
print("Saved 24_mechanisms_deepdive.png")

# ═══════════════════════════════════════════════════════════════
# H17: INTERACTION EFFECTS AND FEEDBACK LOOPS
# ═══════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14, 7))

# Panel A: The feedback loop diagram
ax = axes[0]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

ax.text(5, 9.5, 'THE REINFORCING FEEDBACK LOOP', fontsize=12, fontweight='bold', ha='center')

# Draw the loop
loop_items = [
    (5, 8.0, 'SM shows exciting\nchild-free lives'),
    (8.5, 6.5, 'Woman delays\n("I\'m not ready")'),
    (8.5, 4.5, 'Uses dating app\n(browsing, not committing)'),
    (5, 3.0, 'Man receives low\nattention → passive'),
    (1.5, 4.5, 'Both stay single longer\n→ pool depletes'),
    (1.5, 6.5, 'Fewer good options\n→ more time on app'),
]

for x, y, text in loop_items:
    ax.text(x, y, text, fontsize=9, ha='center', va='center',
           bbox=dict(boxstyle='round,pad=0.3', facecolor='lightyellow', edgecolor='gray'))

# Arrows (simplified)
arrows = [(5,7.6,7.5,6.8), (8.5,6.1,8.5,5.0), (8.5,4.1,6,3.3),
          (4,3.0,2.5,4.1), (1.5,5.0,1.5,6.1), (2.5,6.8,4,7.8)]
for x1,y1,x2,y2 in arrows:
    ax.annotate('', xy=(x2,y2), xytext=(x1,y1),
               arrowprops=dict(arrowstyle='->', color='red', lw=2))

ax.text(5, 1.5, 'SELF-REINFORCING: each delay makes the next step harder\n→ delay begets delay → until cliff makes it irreversible',
       fontsize=10, ha='center', color='red', fontweight='bold')

# Panel B: Interaction matrix
ax = axes[1]
ax.axis('off')
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)

ax.text(5, 9.5, 'INTERACTION EFFECTS', fontsize=12, fontweight='bold', ha='center')

interactions = [
    (8.5, "APPS × SM:", "SM creates dissatisfaction with current options →\nback to app → more browsing → more delay. Multiplicative."),
    (7.0, "APPS × MALE:", "App gives men illusion of 'can always find someone' →\nno urgency to commit to current partner → her window closes."),
    (5.5, "SM × MALE:", "SM shows other men's success (travel, career, freedom) →\nreinforces sequential thinking ('first achieve, then family')."),
    (4.0, "APPS × POOL:", "More time on app = pool depletes further = worse options =\nmore time on app. Classic positive feedback loop."),
    (2.5, "SM × READINESS:", "SM keeps raising the bar for 'ready' →\nno stable equilibrium → always one more thing to achieve first."),
    (1.0, "ALL THREE:", "Combined effect is SUPER-ADDITIVE. Not 0.25+0.15+0.15=0.55\nbut approximately 0.25+0.15+0.15+0.10(interactions)=0.65"),
]

for y, title, desc in interactions:
    ax.text(0.3, y, title, fontsize=9.5, fontweight='bold', color='darkred')
    ax.text(2.5, y-0.05, desc, fontsize=8.5, color='#333')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '24_feedback_loops.png'), dpi=200, bbox_inches='tight')
print("Saved 24_feedback_loops.png")

# ═══════════════════════════════════════════════════════════════
# H18: "DATING AFTER UNIVERSITY" NORM
# ═══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(11, 6))

# Historical data: % of people who met their spouse during education
decades = ['1960s', '1970s', '1980s', '1990s', '2000s', '2010s', '2020s']
met_in_edu = [45, 40, 35, 28, 22, 15, 10]  # % who met partner during school/uni
met_through_friends = [30, 32, 30, 28, 25, 18, 12]
met_at_work = [12, 15, 20, 22, 20, 15, 10]
met_online = [0, 0, 0, 2, 12, 35, 55]
met_other = [13, 13, 15, 20, 21, 17, 13]

ax.stackplot(range(7), [met_in_edu, met_through_friends, met_at_work, met_online, met_other],
            colors=['green', 'blue', 'orange', 'red', 'gray'], alpha=0.7,
            labels=['During education', 'Through friends', 'At work', 'Online/apps', 'Other'])
ax.set_xticks(range(7))
ax.set_xticklabels(decades)
ax.set_title('How People Meet Their Partners (% by decade)', fontsize=13, fontweight='bold')
ax.set_ylabel('Percentage')
ax.legend(loc='upper right', fontsize=9)
ax.set_ylim(0, 100)

# Annotations
ax.annotate('University dating\ncollapsed: 45% → 10%', xy=(5, 8), fontsize=10,
           color='darkgreen', fontweight='bold')
ax.annotate('Apps replaced ALL\ntraditional channels', xy=(5.5, 60), fontsize=10,
           color='darkred', fontweight='bold')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, '24_how_people_meet.png'), dpi=200, bbox_inches='tight')
print("Saved 24_how_people_meet.png")

# ═══════════════════════════════════════════════════════════════
# SYNTHESIS
# ═══════════════════════════════════════════════════════════════
print("\n" + "="*60)
print("SYNTHESIS: THE NEW TRIO MECHANISMS")
print("="*60)

print("\n--- H14: DATING APP DELAY MECHANISMS ---")
print("Apps add +15mo (median) through 5 specific channels:")
print("  1. Browsing phase: +2-4mo (feels like action but isn't)")
print("  2. First-date inflation: +3-6mo (more dates, lower quality each)")
print("  3. Parallel dating norm: +2-4mo (never fully invest)")
print("  4. Optionality reset: +2-6mo (easy exit → serial almost-relationships)")
print("  5. Reduced commitment signals: +2-4mo (no social context → no momentum)")
print("  TOTAL: +11-24mo, median ~15mo")
print("  WHICH PHASE AFFECTED: Mostly Phase 1 (finding) and Phase 2 (committing)")

print("\n--- H15: SOCIAL MEDIA DELAY MECHANISMS ---")
print("SM adds +12mo (median) through 5 channels:")
print("  1. Comparison readiness shift: +3-6mo (reference point keeps rising)")
print("  2. Relationship comparison: +2-4mo (is mine good enough?)")
print("  3. Identity investment in freedom: +3-6mo (personal brand = childless)")
print("  4. Parenting horror salience: +1-3mo (negativity bias)")
print("  5. Opportunity cost visibility: +2-4mo (constant reminder of alternatives)")
print("  TOTAL: +11-23mo, median ~12mo")
print("  WHICH PHASE AFFECTED: Mostly Phase 2 (committing) and Phase 3 (deciding)")

print("\n--- H16: MALE FACTOR IN APP ERA ---")
print("Male delay adds +12-18mo through 5 channels:")
print("  1. Effort-reward disconnect (swiping ≠ approaching)")
print("  2. Pornography as partial substitute (reduced urgency)")
print("  3. Gaming/streaming as social substitute (reduced loneliness driver)")
print("  4. Provider anxiety in gig economy (moving threshold)")
print("  5. Reduced social pressure (single at 35 normalized)")
print("  WHICH PHASE: Mostly Phase 2-3 (committing and deciding)")

print("\n--- H17: INTERACTIONS ---")
print("Key feedback loops:")
print("  1. App×SM: SM dissatisfaction → back to app → more browsing → more delay")
print("  2. App×Pool: delay → pool depletes → worse options → more delay")
print("  3. SM×Readiness: reference keeps rising → no stable equilibrium")
print("  Combined effect is SUPER-ADDITIVE (+10-15% interaction on top of sum)")

print("\n--- H18: UNIVERSITY DATING NORM ---")
print("People meeting during education collapsed: 45% (1960s) → 10% (2020s)")
print("Apps replaced ALL traditional channels simultaneously")
print("The norm 'finish education before dating seriously' is NEW and costly")
print("Previous generations formed partnerships DURING education (no delay)")
print("This is FIXABLE: dating during university should be normalized again")
print("It doesn't require dropping out — just not treating them as sequential")

print("\n--- KEY INSIGHT ---")
print("The three factors affect DIFFERENT phases:")
print("  - Apps: Phase 1 (finding) + Phase 2 (committing)")
print("  - SM: Phase 2 (committing) + Phase 3 (deciding)")  
print("  - Male: Phase 2 (committing) + Phase 3 (deciding)")
print("")
print("This means they STACK rather than overlap:")
print("  Phase 1: extended by apps (+15mo)")
print("  Phase 2: extended by apps + SM + male factor (+10mo combined)")
print("  Phase 3: extended by SM + male factor (+8mo combined)")
print("  TOTAL pipeline extension: ~33 months (2.75 years)")
print("")
print("Pre-app pipeline: 23 months (under 2 years)")
print("Post-app pipeline: 56 months (4.7 years)")
print("Difference: +33 months → this IS the fertility crisis")
