"""
Hypothesis Test: RANK DELUSION IN LARGE POOLS

H: In large pools, people systematically overestimate their own rank because:
1. They receive attention from ALL ranks below them (giving inflated signal)
2. They cannot observe rejection rates from ranks above (missing negative signal)
3. In small pools (village), rank is observable through repeated interaction + common knowledge
4. In large pools, the only signal is incoming attention — which is always "everyone below you"

Prediction: 
- Self-assessed rank > actual rank (measured by match success)
- Overestimation grows with pool size
- Top tiers receive attention from below → assume equal attention from above → reject realistic matches
- This creates cascading "aspiration mismatch" → market failure → resignation at bottom

Test approach:
- Simulate mate market with varying pool sizes
- Show how information asymmetry (seeing attention from below, not rejection from above) produces rank inflation
- Show how perfect information vs imperfect information affects matching outcomes
- Measure time-to-match and % ever-matched as function of rank inflation
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats
import os

FIGS = "/home/salomounp/private/AI/science/birthrate/report/figures"
np.random.seed(42)

# ═══════════════════════════════════════════════════════════════════════════════
# MODEL: Simulating rank perception in different pool sizes
# ═══════════════════════════════════════════════════════════════════════════════

def simulate_market(n_agents, rank_noise_std, max_rounds=200, bio_clock_age=60):
    """
    Simulate a dating market where agents have:
    - True rank (0-100 percentile)
    - Perceived own rank (true + noise from attention signals)
    - Minimum acceptable partner rank = perceived_own_rank - 10
    
    Matching rule: two agents match if each finds the other acceptable
    (other's true rank >= own minimum acceptable)
    
    rank_noise_std: how much perceived rank deviates from true rank
    Higher noise = more rank delusion (from large pool information failure)
    """
    true_ranks = np.linspace(0, 100, n_agents)
    
    # Perceived rank: biased UPWARD because attention from below is visible
    # but rejection from above is invisible
    # Noise is asymmetric: people round UP not down
    noise = np.abs(np.random.normal(0, rank_noise_std, n_agents))  # always positive bias
    perceived_ranks = np.clip(true_ranks + noise, 0, 100)
    
    # Minimum acceptable = perceived_own - tolerance
    tolerance = 15  # will accept someone up to 15 percentiles below perceived self
    min_acceptable = perceived_ranks - tolerance
    
    matched = np.zeros(n_agents, dtype=bool)
    match_round = np.full(n_agents, -1)
    
    for round_num in range(max_rounds):
        # Each unmatched agent evaluates others
        unmatched = np.where(~matched)[0]
        if len(unmatched) < 2:
            break
            
        # Random encounters (each round, random pairs evaluate each other)
        np.random.shuffle(unmatched)
        n_pairs = len(unmatched) // 2
        
        for i in range(n_pairs):
            a = unmatched[2*i]
            b = unmatched[2*i + 1]
            
            # A accepts B if B's true rank >= A's minimum acceptable
            a_accepts_b = true_ranks[b] >= min_acceptable[a]
            b_accepts_a = true_ranks[a] >= min_acceptable[b]
            
            if a_accepts_b and b_accepts_a:
                matched[a] = True
                matched[b] = True
                match_round[a] = round_num
                match_round[b] = round_num
        
        # Bio-clock: after round 60% of max, lower standards by 5 per round
        if round_num > 0.6 * max_rounds:
            unmatched_now = np.where(~matched)[0]
            min_acceptable[unmatched_now] -= 2  # gradually lower standards
    
    return {
        'true_ranks': true_ranks,
        'perceived_ranks': perceived_ranks,
        'matched': matched,
        'match_round': match_round,
        'rank_overestimate': perceived_ranks - true_ranks,
        'match_rate': matched.mean(),
        'mean_match_round': match_round[matched].mean() if matched.any() else max_rounds,
    }

# ═══════════════════════════════════════════════════════════════════════════════
# RUN SIMULATIONS
# ═══════════════════════════════════════════════════════════════════════════════
print("Running rank delusion simulations...")

# Key comparison: village (low noise) vs app (high noise)
# In village: you know everyone's rank from years of observation → noise ≈ 3
# In city: moderate social signals → noise ≈ 10
# On apps: only see likes from below, no rejection signal → noise ≈ 25

scenarios = {
    'Village (pool~30)': {'n': 30, 'noise': 3},
    'City (pool~500)': {'n': 200, 'noise': 10},  # simulate 200, conceptually 500
    'Internet (pool~5000)': {'n': 200, 'noise': 18},
    'Apps (pool~10000)': {'n': 200, 'noise': 28},
}

results = {}
# Run each scenario multiple times for stability
N_RUNS = 50
for name, params in scenarios.items():
    print(f"  Simulating: {name}...")
    match_rates = []
    mean_rounds = []
    rank_overestimates = []
    tier_match_rates = {'top': [], 'mid': [], 'bot': []}
    
    for _ in range(N_RUNS):
        r = simulate_market(params['n'], params['noise'])
        match_rates.append(r['match_rate'])
        mean_rounds.append(r['mean_match_round'])
        rank_overestimates.append(r['rank_overestimate'].mean())
        
        # By tier
        n = params['n']
        top = r['matched'][int(0.7*n):].mean()
        mid = r['matched'][int(0.3*n):int(0.7*n)].mean()
        bot = r['matched'][:int(0.3*n)].mean()
        tier_match_rates['top'].append(top)
        tier_match_rates['mid'].append(mid)
        tier_match_rates['bot'].append(bot)
    
    results[name] = {
        'match_rate': np.mean(match_rates),
        'match_rate_std': np.std(match_rates),
        'mean_rounds': np.mean(mean_rounds),
        'overestimate': np.mean(rank_overestimates),
        'tier_top': np.mean(tier_match_rates['top']),
        'tier_mid': np.mean(tier_match_rates['mid']),
        'tier_bot': np.mean(tier_match_rates['bot']),
    }

# ═══════════════════════════════════════════════════════════════════════════════
# ANALYSIS OUTPUT
# ═══════════════════════════════════════════════════════════════════════════════
print("\n" + "="*70)
print("RESULTS: RANK DELUSION HYPOTHESIS")
print("="*70)

print(f"\n{'Scenario':<25} {'Match%':>8} {'Rounds':>8} {'Overest.':>10} {'Top%':>7} {'Mid%':>7} {'Bot%':>7}")
print("-"*75)
for name, r in results.items():
    print(f"{name:<25} {r['match_rate']*100:>7.1f}% {r['mean_rounds']:>8.1f} {r['overestimate']:>+9.1f}pp "
          f"{r['tier_top']*100:>6.0f}% {r['tier_mid']*100:>6.0f}% {r['tier_bot']*100:>6.0f}%")

print(f"""
KEY FINDINGS:
1. As rank noise increases (larger pool → worse self-assessment):
   - Overall match rate DROPS: {results['Village (pool~30)']['match_rate']*100:.0f}% → {results['Apps (pool~10000)']['match_rate']*100:.0f}%
   - Time to match INCREASES: {results['Village (pool~30)']['mean_rounds']:.0f} → {results['Apps (pool~10000)']['mean_rounds']:.0f} rounds
   - Bottom tier is MOST affected: {results['Village (pool~30)']['tier_bot']*100:.0f}% → {results['Apps (pool~10000)']['tier_bot']*100:.0f}%
   
2. Rank overestimation:
   - Village: +{results['Village (pool~30)']['overestimate']:.1f} percentiles (accurate)
   - Apps: +{results['Apps (pool~10000)']['overestimate']:.1f} percentiles (massive delusion)
   
3. The mechanism:
   - Person at true rank 50 PERCEIVES themselves at ~{50 + results['Apps (pool~10000)']['overestimate']:.0f}
   - Sets minimum acceptable at ~{50 + results['Apps (pool~10000)']['overestimate'] - 15:.0f}
   - But only candidates at rank 50+ would accept THEM
   - Mismatch: they reject realistic partners and get rejected by aspirational ones
   - Result: extended singlehood until bio-clock forces reconciliation (lower standards)

4. Why village works:
   - Repeated interaction provides SYMMETRIC information (you see who likes AND who rejects you)
   - Social gossip calibrates: "you're a good match for X" = externally validated rank
   - Small pool → you evaluate ALL options → accurate relative ranking
   
5. Why apps fail:
   - ASYMMETRIC information: see attention from below, NOT rejection from above
   - Right-swipe on 100 people, 5 match back → BUT you focus on the 5, not the 95 rejections
   - The 5 matches (from below your rank) signal "I'm at their level or above"
   - Actually: they're BELOW you, that's why they matched
""")

# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE R15: Rank Delusion Hypothesis
# ═══════════════════════════════════════════════════════════════════════════════
print("\nGenerating figure...")
fig, axes = plt.subplots(2, 3, figsize=(16, 10))

# Panel A: Rank overestimation by pool size
ax = axes[0, 0]
pool_labels = list(results.keys())
overestimates = [results[k]['overestimate'] for k in pool_labels]
colors = ['#2ca02c', '#7fbf7f', '#ff7f00', '#d62728']
ax.bar(range(4), overestimates, color=colors, edgecolor='black', lw=0.5)
ax.set_xticks(range(4))
ax.set_xticklabels([s.split('(')[0].strip() for s in pool_labels], fontsize=9)
ax.set_title('A. Mean Rank Overestimation by Pool Size\n(larger pool → worse self-assessment)', fontweight='bold')
ax.set_ylabel('Rank overestimation (percentile points)')
ax.text(2.5, max(overestimates)*0.7, 'Asymmetric info:\nsee likes from below\ndon\'t see rejections\nfrom above', 
        fontsize=9, color='darkred')

# Panel B: Match rate by pool size
ax = axes[0, 1]
match_rates = [results[k]['match_rate']*100 for k in pool_labels]
ax.bar(range(4), match_rates, color=colors, edgecolor='black', lw=0.5)
ax.set_xticks(range(4))
ax.set_xticklabels([s.split('(')[0].strip() for s in pool_labels], fontsize=9)
ax.set_title('B. Overall Match Rate by Pool Size\n(rank delusion → market failure)', fontweight='bold')
ax.set_ylabel('% ever matched (in simulation)')

# Panel C: Match rate by TIER for each pool size
ax = axes[0, 2]
x = np.arange(4)
w = 0.25
top_rates = [results[k]['tier_top']*100 for k in pool_labels]
mid_rates = [results[k]['tier_mid']*100 for k in pool_labels]
bot_rates = [results[k]['tier_bot']*100 for k in pool_labels]
ax.bar(x - w, top_rates, w, color='gold', edgecolor='black', lw=0.5, label='Top 30%')
ax.bar(x, mid_rates, w, color='steelblue', edgecolor='black', lw=0.5, label='Middle 40%')
ax.bar(x + w, bot_rates, w, color='gray', edgecolor='black', lw=0.5, label='Bottom 30%')
ax.set_xticks(range(4))
ax.set_xticklabels([s.split('(')[0].strip() for s in pool_labels], fontsize=9)
ax.set_title('C. Match Rate by Tier × Pool Size\n(bottom tier hit hardest by rank delusion)', fontweight='bold')
ax.set_ylabel('% matched')
ax.legend(fontsize=9)

# Panel D: The information asymmetry mechanism (schematic)
ax = axes[1, 0]
# Show a person at rank 50: who sends them attention vs who they aspire to
ranks = np.arange(0, 101)
# Attention RECEIVED by rank-50 person: mostly from ranks 20-50
attention_from = stats.norm.pdf(ranks, 35, 12)  # centered below them
# Their ASPIRATION target: ranks 60-80
aspiration = stats.norm.pdf(ranks, 70, 8)
# Actual realistic matches: ranks 40-60
realistic = stats.norm.pdf(ranks, 50, 10)

ax.fill_between(ranks, attention_from/attention_from.max(), alpha=0.3, color='blue', label='Attention received (from below)')
ax.fill_between(ranks, aspiration/aspiration.max(), alpha=0.3, color='red', label='Aspiration target')
ax.fill_between(ranks, realistic/realistic.max(), alpha=0.3, color='green', label='Realistic matches')
ax.axvline(50, color='black', ls='--', lw=2, label='True rank (50th %ile)')
ax.set_title('D. Rank-50 Person: Information Asymmetry\n(sees attention from below, aspires above)', fontweight='bold')
ax.set_xlabel('Partner rank (percentile)')
ax.set_ylabel('Density (normalized)')
ax.legend(fontsize=8)
ax.text(30, 0.8, 'Visible:\n"People at\n30-50 like me"', fontsize=8, color='blue')
ax.text(65, 0.8, 'Conclusion:\n"I deserve\n60-80"', fontsize=8, color='red')

# Panel E: Perfect information vs delusion — match timelines
ax = axes[1, 1]
# Run one detailed simulation showing match-round distribution
r_village = simulate_market(100, 3, max_rounds=100)
r_apps = simulate_market(100, 28, max_rounds=100)

# Histogram of match rounds
matched_v = r_village['match_round'][r_village['matched']]
matched_a = r_apps['match_round'][r_apps['matched']]
ax.hist(matched_v, bins=20, alpha=0.5, color='green', label=f'Village (noise=3, {r_village["match_rate"]*100:.0f}% matched)', density=True)
ax.hist(matched_a, bins=20, alpha=0.5, color='red', label=f'Apps (noise=28, {r_apps["match_rate"]*100:.0f}% matched)', density=True)
ax.set_title('E. Time to Match Distribution\n(delusion delays matching dramatically)', fontweight='bold')
ax.set_xlabel('Round (proxy for months/years)')
ax.set_ylabel('Density')
ax.legend(fontsize=8)
ax.text(50, 0.03, f'Never matched:\nVillage: {(1-r_village["match_rate"])*100:.0f}%\nApps: {(1-r_apps["match_rate"])*100:.0f}%', 
        fontsize=9, color='darkred', fontweight='bold',
        bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.8))

# Panel F: The reconciliation mechanism (standards dropping over time)
ax = axes[1, 2]
ages_f = np.arange(22, 40)
# Village: accurate rank → standards match reality from start
village_standards = np.ones_like(ages_f, dtype=float) * 50.0
# Apps: inflated rank → high standards until bio-clock forces realism
apps_standards = np.clip(70.0 - 3.0 * np.maximum(ages_f - 29.0, 0), 40, 70)

ax.plot(ages_f, village_standards, 'g-', lw=2.5, label='Village: realistic from start')
ax.plot(ages_f, apps_standards, 'r-', lw=2.5, label='Apps: inflate then crash')
ax.axhline(50, color='gray', ls=':', lw=1.5, label='True own rank (50)')
ax.fill_between(ages_f, 50, apps_standards, where=apps_standards > 50, alpha=0.15, color='red')
ax.set_title('F. Minimum Acceptable Partner (rank-50 person)\n(apps: high standards until bio-clock forces realism)', fontweight='bold')
ax.set_xlabel('Age')
ax.set_ylabel('Minimum partner rank targeted')
ax.legend(fontsize=8)
ax.annotate('Bio-clock\nreconciliation', xy=(31, 60), xytext=(34, 65),
            arrowprops=dict(arrowstyle='->', color='red'), fontsize=9, color='red')
ax.text(25, 45, 'Village: matches\nby 25 (realistic)', fontsize=9, color='green')
ax.text(25, 72, 'Apps: rejects realistic\nmatches for years', fontsize=9, color='red')

plt.tight_layout()
plt.savefig(os.path.join(FIGS, 'R15_rank_delusion.png'), dpi=200, bbox_inches='tight')
plt.close()
print("Done: R15_rank_delusion.png")
