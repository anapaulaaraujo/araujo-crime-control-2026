"""
generate_figures.py — Generate publication-quality figures for the Araujo Model paper.
"""

import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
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


# ============================================================================
# FIG 1: SP — Optimal trajectories x_i(t), u_j(t), and p(x3)
# ============================================================================
print("Generating Figure 1: SP trajectories...")

with open(OUT / "sp_trajectory_data.json") as f:
    sp = json.load(f)

t = np.array(sp["t"])
fig, axes = plt.subplots(2, 2, figsize=(11, 7), dpi=120)

# (1,1) State trajectories
ax = axes[0, 0]
ax.plot(t, sp["x1"], "-", color="#2E7D32", linewidth=2, label=r"$x_1$ (susceptible)")
ax.plot(t, np.array(sp["x2_NC"]), "--", color="#888888", linewidth=1.5,
        label=r"$x_2$ no control")
ax.plot(t, sp["x2"], "-", color="#C0392B", linewidth=2, label=r"$x_2$ optimal")
ax.plot(t, sp["x3"], "-", color="#1565C0", linewidth=2, label=r"$x_3$ (incarcerated)")
ax.set_xlabel("time (years)")
ax.set_ylabel("population fraction")
ax.set_title("(a) State trajectories")
ax.legend(loc="center right", fontsize=9, frameon=False)
ax.grid(True, alpha=0.3)

# Inset zoom on x2 and x3
inset = ax.inset_axes([0.45, 0.15, 0.45, 0.35])
inset.plot(t, np.array(sp["x2_NC"]), "--", color="#888888", linewidth=1.2)
inset.plot(t, sp["x2"], "-", color="#C0392B", linewidth=1.8)
inset.plot(t, sp["x3"], "-", color="#1565C0", linewidth=1.5)
inset.set_ylim(0, 0.05)
inset.tick_params(labelsize=8)
inset.set_title("zoom", fontsize=8)

# (1,2) Controls
ax = axes[0, 1]
ax.plot(t, sp["u1"], "-", color="#27AE60", linewidth=2, label=r"$u_1$ (prevention)")
ax.plot(t, sp["u2"], "-", color="#8E44AD", linewidth=2, label=r"$u_2$ (repression)")
ax.plot(t, sp["u3"], "-", color="#E67E22", linewidth=2, label=r"$u_3$ (rehabilitation)")
ax.set_xlabel("time (years)")
ax.set_ylabel("control intensity")
ax.set_ylim(0, max(sp["u1"]) * 1.15)
ax.set_title("(b) Optimal controls")
ax.legend(loc="upper right", fontsize=9, frameon=False)
ax.grid(True, alpha=0.3)

# (2,1) Repression cost trajectory
ax = axes[1, 0]
ax.plot(t, sp["p"], "-", color="#D81B60", linewidth=2)
ax.axhline(100, color="gray", linestyle=":", linewidth=1)
ax.text(4.5, 105, r"$p_0 = 100$", fontsize=9, color="gray")
ax.set_xlabel("time (years)")
ax.set_ylabel(r"$p(x_3(t))$ — endogenous cost")
ax.set_title("(c) Repression cost over the optimal trajectory")
ax.grid(True, alpha=0.3)

# (2,2) x3 vs capacity over time
x3_arr = np.array(sp["x3"])
x3_cap_SP = 154463 / 45973194
occ_arr = x3_arr / x3_cap_SP * 100
ax = axes[1, 1]
ax.plot(t, occ_arr, "-", color="#1565C0", linewidth=2)
ax.axhline(100, color="black", linestyle="--", linewidth=1, label="capacity (100%)")
ax.fill_between(t, 100, occ_arr, where=(occ_arr >= 100), alpha=0.15, color="red",
                label="overcrowding")
ax.set_xlabel("time (years)")
ax.set_ylabel("prison occupancy (%)")
ax.set_title("(d) Prison occupancy under optimal strategy")
ax.legend(loc="upper right", fontsize=9, frameon=False)
ax.grid(True, alpha=0.3)

plt.suptitle("São Paulo — optimal trajectories under integrated strategy ($u_1, u_2, u_3$)",
             fontsize=12, y=1.00)
plt.tight_layout()
plt.savefig(FIG / "fig1_SP_trajectories.png", bbox_inches="tight", dpi=200, facecolor="white")
plt.savefig(FIG / "fig1_SP_trajectories.pdf", bbox_inches="tight", facecolor="white")
plt.close()
print("✓ fig1")


# ============================================================================
# FIG 2: Crime reduction by UF (heatmap-style horizontal bars)
# ============================================================================
print("Generating Figure 2: Reduction by UF...")

df_main = pd.read_csv(OUT / "phase1_main_result.csv")
df_main = df_main.sort_values("reduction_pct").reset_index(drop=True)

fig, axes = plt.subplots(1, 2, figsize=(12, 5.5), dpi=120,
                          gridspec_kw={"width_ratios": [3, 2]})

# Left: reduction bars colored by occupancy
ax = axes[0]
colors = plt.cm.RdYlGn_r((df_main["occupancy_init"] - 80) / (200 - 80))
bars = ax.barh(df_main["uf"], -df_main["reduction_pct"], color=colors,
               edgecolor="black", linewidth=0.5)
for i, (uf, red, occ) in enumerate(zip(df_main["uf"],
                                        df_main["reduction_pct"],
                                        df_main["occupancy_init"])):
    ax.text(-red + 1.5, i, f"{-red:.1f}%", va="center", fontsize=9)
ax.set_xlabel("Reduction in $x_2(t_f)$ vs. no-control baseline (%)")
ax.set_title("(a) Crime reduction under optimal integrated strategy")
ax.invert_xaxis()  # show as positive going right
ax.set_xlim(0, max(-df_main["reduction_pct"]) * 1.18)
# fix inversion
ax.invert_xaxis()
ax.grid(True, alpha=0.3, axis="x")

# Colorbar legend
import matplotlib.cm as cm
from matplotlib.colors import Normalize
sm = cm.ScalarMappable(norm=Normalize(80, 200), cmap=plt.cm.RdYlGn_r)
cbar = plt.colorbar(sm, ax=ax, pad=0.04)
cbar.set_label("Prison occupancy (%)", fontsize=9)

# Right: control mix
ax = axes[1]
ufs = df_main["uf"].values
u1m = df_main["u1_max"].values
u2m = df_main["u2_max"].values
u3m = df_main["u3_max"].values

ind = np.arange(len(ufs))
ax.barh(ind, u1m, color="#27AE60", label=r"$u_1$ max (prevention)",
        edgecolor="black", linewidth=0.4)
ax.barh(ind, u3m, left=u1m, color="#E67E22", label=r"$u_3$ max (rehabilitation)",
        edgecolor="black", linewidth=0.4)
ax.barh(ind, u2m, left=u1m+u3m, color="#8E44AD", label=r"$u_2$ max (repression)",
        edgecolor="black", linewidth=0.4)
ax.set_yticks(ind)
ax.set_yticklabels(ufs)
ax.set_xlabel("Maximum control intensity (stacked)")
ax.set_title("(b) Optimal control mix")
ax.legend(loc="lower right", fontsize=9, frameon=False)
ax.grid(True, alpha=0.3, axis="x")

plt.tight_layout()
plt.savefig(FIG / "fig2_reduction_by_uf.png", bbox_inches="tight", dpi=200, facecolor="white")
plt.savefig(FIG / "fig2_reduction_by_uf.pdf", bbox_inches="tight", facecolor="white")
plt.close()
print("✓ fig2")


# ============================================================================
# FIG 3: Constant vs state-dependent comparison
# ============================================================================
print("Generating Figure 3: Endogenous cost effect...")

df_comp = pd.read_csv(OUT / "phase2_const_vs_endo.csv")
df_comp = df_comp.sort_values("occupancy").reset_index(drop=True)

fig, axes = plt.subplots(1, 2, figsize=(12, 5), dpi=120)

# Left: u2 reduction vs occupancy
ax = axes[0]
ax.scatter(df_comp["occupancy"], df_comp["delta_u2_pct"],
           s=80, color="#C0392B", edgecolor="black", linewidth=0.6, zorder=3)
for _, row in df_comp.iterrows():
    ax.annotate(row["uf"], (row["occupancy"], row["delta_u2_pct"]),
                xytext=(5, 5), textcoords="offset points", fontsize=8)
ax.axhline(0, color="black", linewidth=0.8)
ax.set_xlabel("Prison occupancy (%)")
ax.set_ylabel(r"Change in $u_2^{max}$: endogenous vs. constant (%)")
ax.set_title("(a) Repression intensity reduction\nunder state-dependent cost")
ax.grid(True, alpha=0.3)

# Right: heatmap of u2 and u3 side by side
ax = axes[1]
labels = ["Constant\n$p$", "Endogenous\n$p(x_3)$"]
ind = np.arange(len(df_comp))
w = 0.4
ax.bar(ind - w/2, df_comp["u2_const"], w, color="#8E44AD", alpha=0.5,
       label=r"$u_2$ constant", edgecolor="black", linewidth=0.4)
ax.bar(ind + w/2, df_comp["u2_endo"], w, color="#8E44AD",
       label=r"$u_2$ endogenous", edgecolor="black", linewidth=0.4)
ax.set_xticks(ind)
ax.set_xticklabels(df_comp["uf"], rotation=0, fontsize=9)
ax.set_ylabel(r"$u_2^{max}$")
ax.set_title("(b) $u_2$ maximum intensity: constant vs. state-dependent")
ax.legend(loc="upper right", fontsize=9, frameon=False)
ax.grid(True, alpha=0.3, axis="y")

plt.tight_layout()
plt.savefig(FIG / "fig3_endogeneity_effect.png", bbox_inches="tight", dpi=200, facecolor="white")
plt.savefig(FIG / "fig3_endogeneity_effect.pdf", bbox_inches="tight", facecolor="white")
plt.close()
print("✓ fig3")


# ============================================================================
# FIG 4: Sensitivity analysis — multi-panel
# ============================================================================
print("Generating Figure 4: Sensitivity panels...")

df_tf = pd.read_csv(OUT / "phase4_sensitivity_tf.csv")
df_w = pd.read_csv(OUT / "phase5_sensitivity_weights.csv")
df_struct = pd.read_csv(OUT / "phase6_sensitivity_structural.csv")

fig, axes = plt.subplots(1, 3, figsize=(15, 5), dpi=120)

# (a) Horizon sensitivity
ax = axes[0]
for uf in df_tf["uf"].unique():
    sub = df_tf[df_tf["uf"] == uf]
    ax.plot(sub["tf"], -sub["reduction_pct"], "o-", linewidth=2,
            markersize=7, label=uf)
ax.set_xlabel("Horizon $t_f$ (years)")
ax.set_ylabel("Crime reduction (%)")
ax.set_title("(a) Sensitivity to planning horizon")
ax.legend(loc="lower right", fontsize=9, frameon=False, ncol=2)
ax.grid(True, alpha=0.3)
ax.set_xticks([1, 2, 3, 5])

# (b) Cost weight sensitivity — tornado-style
ax = axes[1]
baseline_x2 = df_w.iloc[0]["x2_final"]
params = []
deltas_neg = []
deltas_pos = []
for param in ["m", "n", "p", "d"]:
    sub = df_w[df_w["param"] == param]
    if len(sub) == 2:
        params.append(param)
        x2_lo = sub.iloc[0]["x2_final"]
        x2_hi = sub.iloc[1]["x2_final"]
        deltas_neg.append((x2_lo - baseline_x2) / baseline_x2 * 100)
        deltas_pos.append((x2_hi - baseline_x2) / baseline_x2 * 100)

y = np.arange(len(params))
ax.barh(y, deltas_neg, color="#3498DB", label="−50%", edgecolor="black", linewidth=0.4)
ax.barh(y, deltas_pos, color="#E74C3C", label="+50%", edgecolor="black", linewidth=0.4)
ax.set_yticks(y); ax.set_yticklabels(params)
ax.axvline(0, color="black", linewidth=0.8)
ax.set_xlabel(r"Change in $x_2(t_f)$ vs. baseline (%)")
ax.set_title("(b) Sensitivity to cost weights (SP, $t_f=5$y)")
ax.legend(loc="upper right", fontsize=9, frameon=False)
ax.grid(True, alpha=0.3, axis="x")

# (c) Structural parameter sensitivity — tornado
ax = axes[2]
base_struct = df_struct.iloc[0]["x2_final"]
params2 = []
deltas_neg2 = []
deltas_pos2 = []
for param in ["alpha", "beta", "gamma"]:
    sub = df_struct[df_struct["param"] == param]
    if len(sub) == 2:
        params2.append(param)
        deltas_neg2.append((sub.iloc[0]["x2_final"] - base_struct) / base_struct * 100)
        deltas_pos2.append((sub.iloc[1]["x2_final"] - base_struct) / base_struct * 100)

y = np.arange(len(params2))
ax.barh(y, deltas_neg2, color="#3498DB", label="−50%", edgecolor="black", linewidth=0.4)
ax.barh(y, deltas_pos2, color="#E74C3C", label="+50%", edgecolor="black", linewidth=0.4)
ax.set_yticks(y)
ax.set_yticklabels([r"$\alpha$", r"$\beta$", r"$\gamma$"])
ax.axvline(0, color="black", linewidth=0.8)
ax.set_xlabel(r"Change in $x_2(t_f)$ vs. baseline (%)")
ax.set_title("(c) Sensitivity to structural parameters")
ax.legend(loc="upper right", fontsize=9, frameon=False)
ax.grid(True, alpha=0.3, axis="x")

plt.tight_layout()
plt.savefig(FIG / "fig4_sensitivity.png", bbox_inches="tight", dpi=200, facecolor="white")
plt.savefig(FIG / "fig4_sensitivity.pdf", bbox_inches="tight", facecolor="white")
plt.close()
print("✓ fig4")


# ============================================================================
# FIG 5: Scenario comparison (which controls matter)
# ============================================================================
print("Generating Figure 5: Scenario comparison...")

df_scen = pd.read_csv(OUT / "phase7_scenarios.csv")
# Sort by x2_final descending so worst (no_control) is at top
df_scen_sorted = df_scen.sort_values("x2_final", ascending=False).reset_index(drop=True)

fig, ax = plt.subplots(figsize=(8.5, 5), dpi=120)
labels_pretty = {
    "no_control": "no control",
    "u1": "$u_1$ only", "u2": "$u_2$ only", "u3": "$u_3$ only",
    "u1_u2": "$u_1+u_2$", "u1_u3": "$u_1+u_3$", "u2_u3": "$u_2+u_3$",
    "u1_u2_u3": "$u_1+u_2+u_3$",
}
labels = [labels_pretty[s] for s in df_scen_sorted["scenario"]]
colors_bar = ["#888888"] + ["#A4D2A3"] * (len(df_scen_sorted) - 2) + ["#C0392B"]
# better: highlight integrated
colors_bar = []
for s in df_scen_sorted["scenario"]:
    if s == "no_control":
        colors_bar.append("#888888")
    elif s == "u1_u2_u3":
        colors_bar.append("#C0392B")
    elif "u1" in s:
        colors_bar.append("#27AE60")
    else:
        colors_bar.append("#B0BEC5")

ax.barh(labels, df_scen_sorted["x2_final"] * 1000,
        color=colors_bar, edgecolor="black", linewidth=0.5)
for i, x2 in enumerate(df_scen_sorted["x2_final"]):
    ax.text(x2 * 1000 + 0.3, i, f"{x2*1000:.1f}", va="center", fontsize=9)
ax.set_xlabel(r"$x_2(t_f)$ ($\times 10^{-3}$)")
ax.set_title("Policy scenarios ranked by criminal population at $t_f$\nSão Paulo, $t_f=5$ years, state-dependent cost")
ax.grid(True, alpha=0.3, axis="x")

plt.tight_layout()
plt.savefig(FIG / "fig5_scenarios.png", bbox_inches="tight", dpi=200, facecolor="white")
plt.savefig(FIG / "fig5_scenarios.pdf", bbox_inches="tight", facecolor="white")
plt.close()
print("✓ fig5")


# ============================================================================
# FIG 6: State-dependent cost curve (theoretical illustration)
# ============================================================================
print("Generating Figure 6: p(x3) curve...")

fig, ax = plt.subplots(figsize=(9, 4.5), dpi=120)
x3_cap_SP = 154463 / 45973194
p0 = 100
x3_range = np.linspace(0, 0.012, 200)
for k, color, label in [(1, "#4CAF50", "$k=1$ (linear)"),
                         (2, "#2196F3", "$k=2$ (baseline)"),
                         (4, "#FF9800", "$k=4$ (steep)")]:
    p = p0 * (1 + (x3_range / x3_cap_SP) ** k)
    ax.plot(x3_range * 1000, p, color=color, linewidth=2.2, label=label)

ax.axvline(x3_cap_SP * 1000, color="gray", linestyle="--", linewidth=1.2)
ax.text(x3_cap_SP * 1000 + 0.05, 920, "capacity (100%)", fontsize=9, color="gray")
ax.axvline(0.00448 * 1000, color="red", linestyle=":", linewidth=1)
ax.text(0.00448 * 1000 + 0.05, 700, "SP\ncurrent\n(133%)", fontsize=9, color="#B71C1C")

ax.set_xlabel(r"$x_3$ (incarcerated fraction, $\times 10^{-3}$)")
ax.set_ylabel(r"$p(x_3)$")
ax.set_title(r"State-dependent repression cost: $p(x_3) = p_0\,[1 + (x_3 / x_3^{\rm cap})^k]$")
ax.legend(loc="upper left", fontsize=10)
ax.grid(True, alpha=0.3)
ax.set_ylim(0, 1000); ax.set_xlim(0, 12)

plt.tight_layout()
plt.savefig(FIG / "fig6_cost_curve.png", bbox_inches="tight", dpi=200, facecolor="white")
plt.savefig(FIG / "fig6_cost_curve.pdf", bbox_inches="tight", facecolor="white")
plt.close()
print("✓ fig6")


print("\nAll figures generated in:", FIG)
