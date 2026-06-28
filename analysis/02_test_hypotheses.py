"""
Statistical analysis of fertility rate drivers.
Round 1: Correlations, regressions, panel analysis.
"""
import pandas as pd
import numpy as np
from scipy import stats
import statsmodels.api as sm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os

DATA = "/home/salomounp/private/AI/science/birthrate/data/wb_panel.csv"
FIGS = "/home/salomounp/private/AI/science/birthrate/figures"
os.makedirs(FIGS, exist_ok=True)

df = pd.read_csv(DATA)
print(f"Panel: {df.shape}, countries: {df['country_code'].nunique()}")

# Focus on recent cross-section (2019) for cleaner analysis + panel for change
predictors = ['urban_pct','female_tertiary','internet_pct','mobile_per100',
              'female_labor','youth_unemp','gdp_pc_ppp','female_life_exp']

# --- CROSS-SECTIONAL 2019 ---
cs = df[df['year']==2019].dropna(subset=['fertility_rate'])
print(f"\n2019 cross-section: {len(cs)} countries")

print("\n=== CORRELATIONS WITH FERTILITY RATE (2019) ===")
cors = {}
for p in predictors:
    valid = cs[['fertility_rate', p]].dropna()
    if len(valid) > 20:
        r, pval = stats.pearsonr(valid['fertility_rate'], valid[p])
        cors[p] = (r, pval, len(valid))
        sig = "***" if pval<0.001 else "**" if pval<0.01 else "*" if pval<0.05 else ""
        print(f"  {p:25s}: r={r:+.3f} p={pval:.1e} n={len(valid)} {sig}")

# --- MULTIPLE REGRESSION (cross-section) ---
print("\n=== MULTIPLE REGRESSION (2019) ===")
reg_vars = ['urban_pct','female_tertiary','internet_pct','female_labor','gdp_pc_ppp','female_life_exp']
reg_data = cs[['fertility_rate'] + reg_vars].dropna()
print(f"  N={len(reg_data)}")
X = reg_data[reg_vars]
# Log GDP
X = X.copy()
X['log_gdp'] = np.log(X['gdp_pc_ppp'])
X = X.drop(columns='gdp_pc_ppp')
X = sm.add_constant(X)
y = reg_data['fertility_rate']
model = sm.OLS(y, X).fit()
print(model.summary())

# --- KEY FINDING: Partial effects after controlling for GDP ---
print("\n=== PARTIAL CORRELATIONS (controlling for log GDP) ===")
log_gdp = np.log(cs['gdp_pc_ppp'])
for p in ['urban_pct','female_tertiary','internet_pct','female_labor','youth_unemp']:
    valid = cs[['fertility_rate', p, 'gdp_pc_ppp']].dropna()
    if len(valid) > 30:
        lgdp = np.log(valid['gdp_pc_ppp'])
        # Residualize both fertility and predictor on log GDP
        res_y = sm.OLS(valid['fertility_rate'], sm.add_constant(lgdp)).fit().resid
        res_x = sm.OLS(valid[p], sm.add_constant(lgdp)).fit().resid
        r, pval = stats.pearsonr(res_y, res_x)
        sig = "***" if pval<0.001 else "**" if pval<0.01 else "*" if pval<0.05 else ""
        print(f"  {p:25s}: partial r={r:+.3f} p={pval:.1e} {sig}")

# --- CHANGE ANALYSIS: Which factors predict fertility DECLINE? ---
print("\n=== CHANGE ANALYSIS: 2005 vs 2019 ===")
d05 = df[df['year']==2005].set_index('country_code')
d19 = df[df['year']==2019].set_index('country_code')
common = d05.index.intersection(d19.index)

changes = pd.DataFrame(index=common)
for col in ['fertility_rate'] + predictors:
    changes[f'd_{col}'] = d19.loc[common, col] - d05.loc[common, col]

# What predicts fertility decline?
print("Correlations with fertility_rate CHANGE (2005->2019):")
for p in predictors:
    valid = changes[['d_fertility_rate', f'd_{p}']].dropna()
    if len(valid) > 20:
        r, pval = stats.pearsonr(valid['d_fertility_rate'], valid[f'd_{p}'])
        sig = "***" if pval<0.001 else "**" if pval<0.01 else "*" if pval<0.05 else ""
        print(f"  d_{p:23s}: r={r:+.3f} p={pval:.1e} n={len(valid)} {sig}")

# --- VISUALIZATIONS ---
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
axes = axes.flatten()
plot_vars = ['urban_pct','female_tertiary','internet_pct','female_labor','female_life_exp','youth_unemp']
for i, v in enumerate(plot_vars):
    valid = cs[['fertility_rate', v]].dropna()
    axes[i].scatter(valid[v], valid['fertility_rate'], alpha=0.5, s=20)
    # fit line
    z = np.polyfit(valid[v], valid['fertility_rate'], 1)
    xr = np.linspace(valid[v].min(), valid[v].max(), 100)
    axes[i].plot(xr, np.polyval(z, xr), 'r-', lw=2)
    r = cors.get(v, (0,1,0))[0] if v in cors else 0
    axes[i].set_title(f'{v}\nr={r:.3f}')
    axes[i].set_xlabel(v)
    axes[i].set_ylabel('Fertility Rate')
plt.tight_layout()
plt.savefig(os.path.join(FIGS, '01_cross_section_2019.png'), dpi=150)
print(f"\nSaved figure: 01_cross_section_2019.png")

# Heatmap
fig, ax = plt.subplots(figsize=(10, 8))
corr_data = cs[['fertility_rate'] + predictors].corr()
sns.heatmap(corr_data, annot=True, fmt='.2f', cmap='RdBu_r', center=0, ax=ax)
plt.tight_layout()
plt.savefig(os.path.join(FIGS, '02_correlation_heatmap.png'), dpi=150)
print("Saved figure: 02_correlation_heatmap.png")
