"""
run_analysis.py — Run full analysis for the Araujo Model (2026) paper.

Generates all results, tables, and figures for the SEPS submission.

Phases:
  1. Main result: all 13 UFs with p(x3) k=2, baseline weights
  2. Comparison: constant cost vs state-dependent
  3. Sensitivity to k (1, 2, 4)
  4. Sensitivity to horizon tf (1, 2, 3, 5 years)
  5. Sensitivity to cost weights (±50%)
  6. Sensitivity to alpha, beta, gamma (±50%)
  7. Comparison of policy scenarios (no_control, single, pair, all)
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path

from config import build_state_params, COST_WEIGHTS_HYBRID
from fbsm import fbsm, SCENARIOS
from prison_capacity import get_x3_cap, get_occupancy


# 12 UFs from DEPEN 2022 (Carrillo et al.) — TO needs verification
UFS_DEPEN = ["AC", "BA", "CE", "DF", "MA", "MS", "MT",
             "PB", "PI", "PR", "RN", "SP"]

# Baseline weights (Hybrid)
W = COST_WEIGHTS_HYBRID.copy()

# Output dir
OUT = Path("/home/claude/seps_code/results")
OUT.mkdir(exist_ok=True)


def cost_spec_for_uf(uf: str, k: int = 2):
    """State-dependent cost spec for a given UF."""
    return {"type": "power", "p0": W["p"], "x3_cap": get_x3_cap(uf), "k": k}


# =============================================================================
# PHASE 1: Main result — all 13 UFs with p(x3) k=2
# =============================================================================
print("=" * 78)
print("PHASE 1: Main result — all 13 UFs, p(x3) k=2, baseline weights")
print("=" * 78)

rows = []
for uf in UFS_DEPEN:
    sp = build_state_params(uf)
    cs = cost_spec_for_uf(uf, k=2)
    
    # No control baseline
    r_nc = fbsm(sp, tf=5.0, scenario="no_control",
                weights=W, cost_spec=cs)
    # Full integrated strategy
    r_all = fbsm(sp, tf=5.0, scenario="u1_u2_u3",
                 weights=W, cost_spec=cs)
    
    delta = (r_all.x2_final - r_nc.x2_final) / r_nc.x2_final * 100
    
    rows.append({
        "uf": uf,
        "occupancy_init": get_occupancy(uf) * 100,
        "x2_NC": r_nc.x2_final,
        "x2_optimal": r_all.x2_final,
        "reduction_pct": delta,
        "u1_max": r_all.u1.max(),
        "u2_max": r_all.u2.max(),
        "u3_max": r_all.u3.max(),
        "u1_avg": r_all.u1.mean(),
        "u2_avg": r_all.u2.mean(),
        "u3_avg": r_all.u3.mean(),
        "iters": r_all.iterations,
        "p_initial": r_all.p_traj[0],
        "p_max": r_all.p_traj.max(),
    })

df_main = pd.DataFrame(rows)
df_main.to_csv(OUT / "phase1_main_result.csv", index=False)
print(df_main[["uf", "occupancy_init", "x2_NC", "x2_optimal",
               "reduction_pct", "u1_max", "u2_max", "u3_max", "p_max"]].to_string(index=False))

# =============================================================================
# PHASE 2: Comparison — constant cost vs state-dependent
# =============================================================================
print()
print("=" * 78)
print("PHASE 2: Constant vs state-dependent cost — does endogeneity matter?")
print("=" * 78)

rows2 = []
for uf in UFS_DEPEN:
    sp = build_state_params(uf)
    
    cs_const = {"type": "constant", "p0": W["p"]}
    cs_endo = cost_spec_for_uf(uf, k=2)
    
    r_const = fbsm(sp, tf=5.0, scenario="u1_u2_u3",
                    weights=W, cost_spec=cs_const)
    r_endo = fbsm(sp, tf=5.0, scenario="u1_u2_u3",
                   weights=W, cost_spec=cs_endo)
    
    rows2.append({
        "uf": uf,
        "occupancy": get_occupancy(uf) * 100,
        "x2_const": r_const.x2_final,
        "x2_endo": r_endo.x2_final,
        "u2_const": r_const.u2.max(),
        "u2_endo": r_endo.u2.max(),
        "u3_const": r_const.u3.max(),
        "u3_endo": r_endo.u3.max(),
        "delta_u2_pct": (r_endo.u2.max() - r_const.u2.max()) / max(r_const.u2.max(), 1e-9) * 100,
        "delta_u3_pct": (r_endo.u3.max() - r_const.u3.max()) / max(r_const.u3.max(), 1e-9) * 100,
    })

df_comp = pd.DataFrame(rows2)
df_comp.to_csv(OUT / "phase2_const_vs_endo.csv", index=False)
print(df_comp[["uf", "occupancy", "u2_const", "u2_endo", "delta_u2_pct",
                "u3_const", "u3_endo", "delta_u3_pct"]].to_string(index=False))

# =============================================================================
# PHASE 3: Sensitivity to k
# =============================================================================
print()
print("=" * 78)
print("PHASE 3: Sensitivity to k (cost escalation exponent)")
print("=" * 78)

rows3 = []
for uf in ["SP", "MS", "PB", "PI"]:  # 4 representative UFs
    sp = build_state_params(uf)
    x3_cap = get_x3_cap(uf)
    
    for k in [1, 2, 4]:
        cs = {"type": "power", "p0": W["p"], "x3_cap": x3_cap, "k": k}
        r = fbsm(sp, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs)
        rows3.append({
            "uf": uf,
            "occupancy": get_occupancy(uf) * 100,
            "k": k,
            "x2_final": r.x2_final,
            "u1_max": r.u1.max(),
            "u2_max": r.u2.max(),
            "u3_max": r.u3.max(),
        })

df_k = pd.DataFrame(rows3)
df_k.to_csv(OUT / "phase3_sensitivity_k.csv", index=False)
print(df_k.to_string(index=False))

# =============================================================================
# PHASE 4: Sensitivity to horizon tf
# =============================================================================
print()
print("=" * 78)
print("PHASE 4: Sensitivity to horizon tf")
print("=" * 78)

rows4 = []
for uf in ["SP", "MS", "PR", "MA"]:  # 4 UFs varying in occupancy
    sp = build_state_params(uf)
    cs = cost_spec_for_uf(uf, k=2)
    
    for tf in [1.0, 2.0, 3.0, 5.0]:
        r_nc = fbsm(sp, tf=tf, scenario="no_control", weights=W, cost_spec=cs)
        r = fbsm(sp, tf=tf, scenario="u1_u2_u3", weights=W, cost_spec=cs)
        rows4.append({
            "uf": uf,
            "tf": tf,
            "x2_NC": r_nc.x2_final,
            "x2_opt": r.x2_final,
            "reduction_pct": (r.x2_final - r_nc.x2_final) / r_nc.x2_final * 100,
            "u1_max": r.u1.max(),
            "u2_max": r.u2.max(),
            "u3_max": r.u3.max(),
        })

df_tf = pd.DataFrame(rows4)
df_tf.to_csv(OUT / "phase4_sensitivity_tf.csv", index=False)
print(df_tf.to_string(index=False))

# =============================================================================
# PHASE 5: Sensitivity to cost weights (±50%)
# =============================================================================
print()
print("=" * 78)
print("PHASE 5: Sensitivity to cost weights (one at a time, ±50%)")
print("=" * 78)
print("Reference UF: São Paulo, tf=5y")

sp = build_state_params("SP")
cs = cost_spec_for_uf("SP", k=2)

rows5 = []
# Baseline
r_base = fbsm(sp, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs)
rows5.append({
    "param": "baseline",
    "value": "—",
    "x2_final": r_base.x2_final,
    "u1_max": r_base.u1.max(),
    "u2_max": r_base.u2.max(),
    "u3_max": r_base.u3.max(),
})

for param in ["m", "n", "p", "d"]:
    base_val = W[param]
    for factor, lbl in [(0.5, "−50%"), (1.5, "+50%")]:
        Wmod = W.copy()
        Wmod[param] = base_val * factor
        # also update p0 in cost_spec if we touch p
        cs_mod = cs.copy()
        if param == "p":
            cs_mod["p0"] = base_val * factor
        r = fbsm(sp, tf=5.0, scenario="u1_u2_u3", weights=Wmod, cost_spec=cs_mod)
        rows5.append({
            "param": param,
            "value": f"{base_val*factor:.1f} ({lbl})",
            "x2_final": r.x2_final,
            "u1_max": r.u1.max(),
            "u2_max": r.u2.max(),
            "u3_max": r.u3.max(),
        })

df_w = pd.DataFrame(rows5)
df_w.to_csv(OUT / "phase5_sensitivity_weights.csv", index=False)
print(df_w.to_string(index=False))

# =============================================================================
# PHASE 6: Sensitivity to alpha, beta, gamma
# =============================================================================
print()
print("=" * 78)
print("PHASE 6: Sensitivity to structural parameters α, β, γ")
print("=" * 78)
print("Reference UF: São Paulo, tf=5y")

sp_base = build_state_params("SP")
cs = cost_spec_for_uf("SP", k=2)

rows6 = []
r_base = fbsm(sp_base, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs)
rows6.append({
    "param": "baseline",
    "value": "—",
    "x2_final": r_base.x2_final,
    "u1_max": r_base.u1.max(),
    "u2_max": r_base.u2.max(),
    "u3_max": r_base.u3.max(),
})

for param in ["alpha", "beta", "gamma"]:
    base_val = getattr(sp_base, param)
    for factor, lbl in [(0.5, "−50%"), (1.5, "+50%")]:
        # Build modified state params
        sp_mod = build_state_params("SP")
        setattr(sp_mod, param, base_val * factor)
        r = fbsm(sp_mod, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs)
        rows6.append({
            "param": param,
            "value": f"{base_val*factor:.4f} ({lbl})",
            "x2_final": r.x2_final,
            "u1_max": r.u1.max(),
            "u2_max": r.u2.max(),
            "u3_max": r.u3.max(),
        })

df_struct = pd.DataFrame(rows6)
df_struct.to_csv(OUT / "phase6_sensitivity_structural.csv", index=False)
print(df_struct.to_string(index=False))

# =============================================================================
# PHASE 7: Comparison of policy scenarios (single vs pair vs all)
# =============================================================================
print()
print("=" * 78)
print("PHASE 7: Comparison of policy scenarios for SP")
print("=" * 78)

sp = build_state_params("SP")
cs = cost_spec_for_uf("SP", k=2)

rows7 = []
results_all = {}
for scen in SCENARIOS:
    r = fbsm(sp, tf=5.0, scenario=scen, weights=W, cost_spec=cs)
    results_all[scen] = r
    rows7.append({
        "scenario": scen,
        "x2_final": r.x2_final,
        "x2_reduction_pct": (r.x2_final - results_all.get("no_control", r).x2_final) /
                            results_all.get("no_control", r).x2_final * 100,
        "objective": r.objective,
        "u1_max": r.u1.max(),
        "u2_max": r.u2.max(),
        "u3_max": r.u3.max(),
    })

df_scen = pd.DataFrame(rows7)
df_scen = df_scen.sort_values("x2_final").reset_index(drop=True)
df_scen.to_csv(OUT / "phase7_scenarios.csv", index=False)
print(df_scen.to_string(index=False))

# Save trajectory data for SP "u1_u2_u3" for figures
sp_data = {
    "tf": 5.0,
    "t": np.linspace(0, 5.0, len(results_all["u1_u2_u3"].x1)).tolist(),
    "x1": results_all["u1_u2_u3"].x1.tolist(),
    "x2": results_all["u1_u2_u3"].x2.tolist(),
    "x3": results_all["u1_u2_u3"].x3.tolist(),
    "u1": results_all["u1_u2_u3"].u1.tolist(),
    "u2": results_all["u1_u2_u3"].u2.tolist(),
    "u3": results_all["u1_u2_u3"].u3.tolist(),
    "p":  results_all["u1_u2_u3"].p_traj.tolist(),
    "x2_NC": results_all["no_control"].x2.tolist(),
}
with open(OUT / "sp_trajectory_data.json", "w") as f:
    json.dump(sp_data, f)

print()
print("=" * 78)
print("ALL RESULTS SAVED TO:", OUT)
print("=" * 78)
