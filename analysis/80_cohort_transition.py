"""
80_cohort_transition.py

Generate R16_cohort_transition.png: Ridge-plot style overlapping densities
showing the age-of-first-partnership distribution for consecutive 5-year
birth cohorts in the USA and Japan.

Key insight: the transition cohort is modeled as a MIXTURE of two normals
(early-partnering group + delayed group), revealing emerging bimodality
that is invisible in population aggregates but dramatic at the cohort level.

Data is synthetic but calibrated to literature on partnership timing shifts
(Goldstein & Kenney 2001; Raymo 2003; Sobotka 2008).
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path
from scipy.stats import norm

# Setup output directory
outdir = Path(__file__).resolve().parent.parent / "report" / "figures"
outdir.mkdir(parents=True, exist_ok=True)

ages = np.linspace(15, 45, 500)


def mixture_density(ages, components):
    """
    Generate a density from a mixture of normal distributions.
    
    components: list of (weight, mean, std) tuples.
    Weights should sum to 1.
    """
    density = np.zeros_like(ages)
    for weight, mean, std in components:
        density += weight * norm.pdf(ages, loc=mean, scale=std)
    return density


# --- Cohort parameters ---
# Each cohort is defined as a list of (weight, mean, std) mixture components.
# Transition cohorts use 2 components to show emerging bimodality.

usa_cohorts = {
    1950: [(1.0, 21.5, 2.3)],
    1955: [(1.0, 22.0, 2.5)],
    1960: [(1.0, 22.5, 2.5)],
    1965: [(0.75, 22.5, 2.5), (0.25, 27.0, 2.5)],       # slight right skew emerging
    1970: [(0.55, 22.5, 2.3), (0.45, 28.0, 3.0)],        # TRANSITION: clearly bimodal
    1975: [(0.30, 23.0, 2.5), (0.70, 28.5, 3.0)],        # delayed group dominant
    1980: [(0.15, 23.5, 2.5), (0.85, 29.0, 3.2)],        # mostly shifted
}

japan_cohorts = {
    1960: [(1.0, 24.0, 2.3)],
    1965: [(1.0, 24.5, 2.5)],
    1970: [(1.0, 25.0, 2.5)],
    1975: [(0.65, 25.0, 2.3), (0.35, 29.5, 2.8)],        # bimodal emerging
    1980: [(0.40, 25.5, 2.5), (0.60, 30.0, 3.0)],        # TRANSITION: clearly bimodal
    1985: [(0.20, 26.0, 2.5), (0.80, 31.0, 3.2)],        # delayed group dominant
    1990: [(0.10, 26.0, 2.5), (0.90, 31.5, 3.5)],        # mostly shifted
}

# Transition cohorts (to highlight)
usa_transition = 1970
japan_transition = 1980

# --- Color scheme: cool (early cohorts) to warm (late cohorts) ---
cool_warm_colors = [
    "#2166ac",  # dark blue
    "#4393c3",  # medium blue
    "#92c5de",  # light blue
    "#d1a64e",  # gold/amber
    "#e74c3c",  # red
    "#c0392b",  # dark red
    "#8b1a1a",  # deep crimson
]


def draw_ridge_panel(ax, cohort_data, transition_cohort, country_name, colors):
    """Draw overlapping density curves in a ridge-plot style."""
    cohort_years = sorted(cohort_data.keys())
    n_cohorts = len(cohort_years)
    
    # Vertical offset for ridge effect
    offset_step = 0.06
    
    for i, year in enumerate(cohort_years):
        components = cohort_data[year]
        density = mixture_density(ages, components)
        
        y_offset = (n_cohorts - 1 - i) * offset_step
        color = colors[i]
        is_transition = (year == transition_cohort)
        
        # Line width and style for transition cohort
        lw = 2.8 if is_transition else 1.8
        alpha_fill = 0.35 if is_transition else 0.18
        
        # Plot the filled density
        ax.fill_between(ages, y_offset, density + y_offset,
                        color=color, alpha=alpha_fill, zorder=n_cohorts - i)
        ax.plot(ages, density + y_offset, color=color, lw=lw,
                zorder=n_cohorts - i + n_cohorts,
                label=f"Born {year}" + (" *" if is_transition else ""))
        
        # Add cohort label on left side
        label_str = f"{year}"
        if is_transition:
            label_str += " (transition)"
        ax.text(15.5, y_offset + 0.012, label_str,
                fontsize=9, color=color, fontweight='bold' if is_transition else 'normal',
                va='bottom', ha='left', zorder=100)
        
        # For transition cohort, mark the two modes
        if is_transition and len(components) > 1:
            for weight, mean, std in components:
                peak_val = weight * norm.pdf(mean, loc=mean, scale=std) + y_offset
                ax.plot(mean, peak_val, 'v', color='black', markersize=6,
                        zorder=200, alpha=0.7)
    
    ax.set_title(f"{country_name}", fontsize=14, fontweight='bold', pad=10)
    ax.set_xlabel("Age at First Partnership", fontsize=11)
    ax.set_xlim(15, 43)
    ax.set_ylim(-0.01, n_cohorts * offset_step + 0.16)
    ax.set_yticks([])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    
    # Add a subtle annotation about bimodality
    ax.annotate(
        f"Transition cohort (born {transition_cohort}):\n"
        "mixture of early + delayed groups",
        xy=(0.98, 0.95), xycoords='axes fraction',
        fontsize=8, ha='right', va='top',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='lightyellow',
                  edgecolor='gray', alpha=0.8)
    )


# --- Figure Setup ---
fig, axes = plt.subplots(1, 2, figsize=(14, 8))
fig.suptitle(
    "The Partnership Delay Was Not Uniform:\n"
    "Cohort Distributions Reveal Emerging Bimodality",
    fontsize=14, fontweight='bold', y=0.97
)

# Draw panels
draw_ridge_panel(axes[0], usa_cohorts, usa_transition, "United States",
                 cool_warm_colors[:len(usa_cohorts)])
draw_ridge_panel(axes[1], japan_cohorts, japan_transition, "Japan",
                 cool_warm_colors[:len(japan_cohorts)])

# Add shared ylabel
fig.text(0.01, 0.5, "Density (cohort distributions offset vertically)",
         va='center', rotation='vertical', fontsize=10, color='gray')

# --- Final Touches ---
plt.tight_layout(rect=[0.03, 0.02, 1, 0.93])
figname = outdir / "R16_cohort_transition.png"
fig.savefig(figname, dpi=150, bbox_inches='tight')
plt.close()

print(f"Figure saved to {figname}")
