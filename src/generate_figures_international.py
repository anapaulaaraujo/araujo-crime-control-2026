"""
generate_figures_international.py — Generate cross-country comparison figures.
"""

import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

plt.rcParams['mathtext.fontset'] = 'cm'
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False

OUT = Path("/home/claude/seps_code/results")
FIG = Path("/home/claude/seps_code/figures")
FIG.mkdir(exist_ok=True)


# Load datasets
df_br = pd.read_csv(OUT / "phase1_main_result.csv")
df_us = pd.read_csv(OUT / "us_phase1_main_result.csv")
df_co = pd.read_csv(OUT / "co_phase1_main_result.csv")

df_br_endo = pd.read_csv(OUT / "phase2_const_vs_endo.csv")
df_us_endo = pd.read_csv(OUT / "us_phase2_const_vs_endo.csv")
df_co_endo = pd.read_csv(OUT / "co_phase2_const_vs_endo.csv")

df_cross = pd.read_csv(OUT / "cross_country_comparison.csv")


# Add country column to BR datasets
df_br = df_br.rename(columns={"uf": "unit"})
df_br["country"] = "Brazil"
df_br_endo = df_br_endo.rename(columns={"uf": "unit"})
df_br_endo["country"] = "Brazil"


# Combined dataframe for plots
combined = pd.concat([df_br[["country","unit","occupancy_init",
                              "reduction_pct","u1_max","u2_max","u3_max"]],
                       df_us[["country","unit","occupancy_init",
                              "reduction_pct","u1_max","u2_max","u3_max"]],
                       df_co[["country","unit","occupancy_init",
                              "reduction_pct","u1_max","u2_max","u3_max"]]],
                      ignore_index=True)

combined_endo = pd.concat([df_br_endo[["country","unit","occupancy","delta_u2_pct"]],
                            df_us_endo[["country","unit","occupancy","delta_u2_pct"]],
                            df_co_endo[["country","unit","occupancy","delta_u2_pct"]]],
                           ignore_index=True)


# ============================================================================
# FIG 7: Cross-country comparison — reduction by country
# ============================================================================
print("Generating Figure 7: Cross-country reduction comparison...")

country_colors = {"Brazil": "#1B5E20", "USA": "#1565C0", "Colombia": "#C62828"}

fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.5), dpi=120)

ax = axes[0]
for country in ["Brazil", "USA", "Colombia"]:
    sub = combined[combined["country"] == country]
    ax.scatter(sub["occupancy_init"], -sub["reduction_pct"],
               s=80, alpha=0.7, color=country_colors[country],
               edgecolor="black", linewidth=0.5,
               label=f"{country} (n={len(sub)})")
ax.set_xlabel("Initial prison occupancy (%)")
ax.set_ylabel("Crime reduction at $t_f = 5$ years (%)")
ax.set_title("(a) Crime reduction vs. prison occupancy across countries")
ax.legend(loc="lower right", fontsize=10, frameon=False)
ax.grid(True, alpha=0.3)
ax.axvline(100, color="gray", linestyle=":", linewidth=1)
ax.text(101, 30, "official\ncapacity", fontsize=9, color="gray")

ax = axes[1]
data_by_country = []
labels = []
for country in ["Brazil", "USA", "Colombia"]:
    sub = combined[combined["country"] == country]
    data_by_country.append(-sub["reduction_pct"].values)
    labels.append(country)

bp = ax.boxplot(data_by_country, tick_labels=labels, patch_artist=True,
                medianprops=dict(color="black", linewidth=1.5),
                widths=0.5)
for patch, country in zip(bp["boxes"], labels):
    patch.set_facecolor(country_colors[country])
    patch.set_alpha(0.6)
ax.set_ylabel("Crime reduction at $t_f = 5$ years (%)")
ax.set_title("(b) Distribution of optimal crime reduction by country")
ax.grid(True, alpha=0.3, axis="y")

plt.tight_layout()
plt.savefig(FIG / "fig7_cross_country_reduction.png", bbox_inches="tight",
            dpi=200, facecolor="white")
plt.savefig(FIG / "fig7_cross_country_reduction.pdf", bbox_inches="tight",
            facecolor="white")
plt.close()
print("✓ fig7")


# ============================================================================
# FIG 8: Effect of endogenous cost — cross-country
# ============================================================================
print("Generating Figure 8: Endogenous cost effect across countries...")

fig, axes = plt.subplots(1, 2, figsize=(13.5, 5), dpi=120)

ax = axes[0]
for country in ["Brazil", "USA", "Colombia"]:
    sub = combined_endo[combined_endo["country"] == country]
    ax.scatter(sub["occupancy"], sub["delta_u2_pct"],
               s=80, alpha=0.7, color=country_colors[country],
               edgecolor="black", linewidth=0.5, label=country)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_xlabel("Initial prison occupancy (%)")
ax.set_ylabel(r"Change in $u_2^{max}$: endogenous vs. constant (%)")
ax.set_title("(a) Repression intensity reduction under state-dependent cost")
ax.legend(loc="upper right", fontsize=10, frameon=False)
ax.grid(True, alpha=0.3)

ax = axes[1]
data_by_country = []
labels = []
for country in ["Brazil", "USA", "Colombia"]:
    sub = combined_endo[combined_endo["country"] == country]
    data_by_country.append(sub["delta_u2_pct"].values)
    labels.append(country)

bp = ax.boxplot(data_by_country, tick_labels=labels, patch_artist=True,
                medianprops=dict(color="black", linewidth=1.5), widths=0.5)
for patch, country in zip(bp["boxes"], labels):
    patch.set_facecolor(country_colors[country])
    patch.set_alpha(0.6)
ax.set_ylabel(r"$\Delta u_2^{max}$ endogenous vs. constant (%)")
ax.set_title("(b) Distribution of u_2 reduction by country")
ax.axhline(0, color="black", linewidth=0.5)
ax.grid(True, alpha=0.3, axis="y")

plt.tight_layout()
plt.savefig(FIG / "fig8_cross_country_endogeneity.png", bbox_inches="tight",
            dpi=200, facecolor="white")
plt.savefig(FIG / "fig8_cross_country_endogeneity.pdf", bbox_inches="tight",
            facecolor="white")
plt.close()
print("✓ fig8")


# ============================================================================
# FIG 9: Control mix by country — stacked bar of u1/u2/u3
# ============================================================================
print("Generating Figure 9: Control mix by country...")

fig, ax = plt.subplots(figsize=(12, 5), dpi=120)

# sort within-country by occupancy
plot_data = []
for country in ["Brazil", "USA", "Colombia"]:
    sub = combined[combined["country"] == country].copy()
    sub = sub.sort_values("occupancy_init")
    plot_data.append(sub)

# concatenate with separators
all_units = []
u1s, u2s, u3s = [], [], []
country_labels = []
for sub in plot_data:
    for _, row in sub.iterrows():
        all_units.append(f"{row['unit']}")
        u1s.append(row["u1_max"])
        u2s.append(row["u2_max"])
        u3s.append(row["u3_max"])
        country_labels.append(row["country"])

ind = np.arange(len(all_units))
ax.bar(ind, u1s, color="#27AE60", label=r"$u_1$ max (prevention)",
       edgecolor="black", linewidth=0.4)
ax.bar(ind, u3s, bottom=u1s, color="#E67E22",
       label=r"$u_3$ max (rehabilitation)", edgecolor="black", linewidth=0.4)
ax.bar(ind, u2s, bottom=[a+b for a, b in zip(u1s, u3s)],
       color="#8E44AD", label=r"$u_2$ max (repression)",
       edgecolor="black", linewidth=0.4)

ax.set_xticks(ind)
ax.set_xticklabels(all_units, rotation=45, ha="right", fontsize=9)
ax.set_ylabel("Maximum control intensity (stacked)")
ax.set_title("Optimal control mix across Brazil, USA, and Colombia")

# country group highlights
n_br = len(plot_data[0])
n_us = len(plot_data[1])
n_co = len(plot_data[2])
ax.axvspan(-0.5, n_br - 0.5, alpha=0.04, color="#1B5E20")
ax.axvspan(n_br - 0.5, n_br + n_us - 0.5, alpha=0.04, color="#1565C0")
ax.axvspan(n_br + n_us - 0.5, len(all_units) - 0.5, alpha=0.04, color="#C62828")

# Country labels above
mid_br = (n_br - 1) / 2
mid_us = n_br + (n_us - 1) / 2
mid_co = n_br + n_us + (n_co - 1) / 2
y_top = max([a+b+c for a, b, c in zip(u1s, u2s, u3s)]) * 1.05
ax.text(mid_br, y_top, "BRAZIL", ha="center", fontsize=11, fontweight="bold",
        color="#1B5E20")
ax.text(mid_us, y_top, "USA", ha="center", fontsize=11, fontweight="bold",
        color="#1565C0")
ax.text(mid_co, y_top, "COLOMBIA", ha="center", fontsize=11, fontweight="bold",
        color="#C62828")

ax.legend(loc="upper left", fontsize=9, frameon=False)
ax.grid(True, alpha=0.3, axis="y")

plt.tight_layout()
plt.savefig(FIG / "fig9_cross_country_control_mix.png", bbox_inches="tight",
            dpi=200, facecolor="white")
plt.savefig(FIG / "fig9_cross_country_control_mix.pdf", bbox_inches="tight",
            facecolor="white")
plt.close()
print("✓ fig9")


print("\nAll cross-country figures generated in:", FIG)
