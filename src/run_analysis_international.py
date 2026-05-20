"""
run_analysis_international.py — Run Araujo Model for US states and Colombian
regions, mirroring the Brazilian analysis but with international calibration.

Phases:
  US1.  Main result: all 12 US states with p(x3) k=2
  US2.  Constant vs state-dependent cost comparison
  CO1.  Main result: all 6 Colombian regions
  CO2.  Constant vs state-dependent cost comparison
  CROSS. Cross-country comparison: pick representative states from each country
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path

from config import COST_WEIGHTS_HYBRID, build_state_params
from config_international import (
    all_us_states, all_co_regions,
    build_us_state_params, build_co_region_params,
)
from fbsm import fbsm
from prison_capacity_usa import get_x3_cap_usa, get_occupancy_usa
from prison_capacity_colombia import get_x3_cap_co, get_occupancy_co
from prison_capacity import get_x3_cap, get_occupancy

W = COST_WEIGHTS_HYBRID.copy()
OUT = Path("/home/claude/seps_code/results")
OUT.mkdir(exist_ok=True)


# =============================================================================
# US PHASE 1
# =============================================================================
print("=" * 80)
print("US PHASE 1: All 12 US states, p(x3) k=2, baseline weights")
print("=" * 80)

rows = []
for state, sp in all_us_states().items():
    x3_cap = get_x3_cap_usa(state)
    cs = {"type": "power", "p0": W["p"], "x3_cap": x3_cap, "k": 2}
    
    r_nc = fbsm(sp, tf=5.0, scenario="no_control", weights=W, cost_spec=cs)
    r_all = fbsm(sp, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs)
    
    rows.append({
        "country": "USA",
        "unit": state,
        "occupancy_init": get_occupancy_usa(state) * 100,
        "x2_NC": r_nc.x2_final,
        "x2_optimal": r_all.x2_final,
        "reduction_pct": (r_all.x2_final - r_nc.x2_final) / r_nc.x2_final * 100,
        "u1_max": r_all.u1.max(),
        "u2_max": r_all.u2.max(),
        "u3_max": r_all.u3.max(),
        "p_initial": r_all.p_traj[0],
        "p_max": r_all.p_traj.max(),
    })

df_us = pd.DataFrame(rows)
print(df_us[["unit", "occupancy_init", "x2_NC", "x2_optimal", "reduction_pct",
             "u1_max", "u2_max", "u3_max"]].to_string(index=False))
df_us.to_csv(OUT / "us_phase1_main_result.csv", index=False)


# =============================================================================
# US PHASE 2: Constant vs state-dependent
# =============================================================================
print()
print("=" * 80)
print("US PHASE 2: Constant vs state-dependent cost (USA)")
print("=" * 80)

rows2 = []
for state, sp in all_us_states().items():
    x3_cap = get_x3_cap_usa(state)
    cs_const = {"type": "constant", "p0": W["p"]}
    cs_endo = {"type": "power", "p0": W["p"], "x3_cap": x3_cap, "k": 2}
    
    r_const = fbsm(sp, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs_const)
    r_endo = fbsm(sp, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs_endo)
    
    rows2.append({
        "country": "USA",
        "unit": state,
        "occupancy": get_occupancy_usa(state) * 100,
        "x2_const": r_const.x2_final,
        "x2_endo": r_endo.x2_final,
        "u2_const": r_const.u2.max(),
        "u2_endo": r_endo.u2.max(),
        "delta_u2_pct": (r_endo.u2.max() - r_const.u2.max())
                        / max(r_const.u2.max(), 1e-9) * 100,
    })

df_us2 = pd.DataFrame(rows2)
print(df_us2[["unit", "occupancy", "u2_const", "u2_endo",
              "delta_u2_pct"]].to_string(index=False))
df_us2.to_csv(OUT / "us_phase2_const_vs_endo.csv", index=False)


# =============================================================================
# COLOMBIA PHASE 1
# =============================================================================
print()
print("=" * 80)
print("CO PHASE 1: All 6 Colombian INPEC regions, p(x3) k=2")
print("=" * 80)

rows3 = []
for region, sp in all_co_regions().items():
    x3_cap = get_x3_cap_co(region)
    cs = {"type": "power", "p0": W["p"], "x3_cap": x3_cap, "k": 2}
    
    r_nc = fbsm(sp, tf=5.0, scenario="no_control", weights=W, cost_spec=cs)
    r_all = fbsm(sp, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs)
    
    rows3.append({
        "country": "Colombia",
        "unit": region,
        "occupancy_init": get_occupancy_co(region) * 100,
        "x2_NC": r_nc.x2_final,
        "x2_optimal": r_all.x2_final,
        "reduction_pct": (r_all.x2_final - r_nc.x2_final) / r_nc.x2_final * 100,
        "u1_max": r_all.u1.max(),
        "u2_max": r_all.u2.max(),
        "u3_max": r_all.u3.max(),
        "p_initial": r_all.p_traj[0],
        "p_max": r_all.p_traj.max(),
    })

df_co = pd.DataFrame(rows3)
print(df_co[["unit", "occupancy_init", "x2_NC", "x2_optimal", "reduction_pct",
             "u1_max", "u2_max", "u3_max"]].to_string(index=False))
df_co.to_csv(OUT / "co_phase1_main_result.csv", index=False)


# =============================================================================
# COLOMBIA PHASE 2
# =============================================================================
print()
print("=" * 80)
print("CO PHASE 2: Constant vs state-dependent cost (Colombia)")
print("=" * 80)

rows4 = []
for region, sp in all_co_regions().items():
    x3_cap = get_x3_cap_co(region)
    cs_const = {"type": "constant", "p0": W["p"]}
    cs_endo = {"type": "power", "p0": W["p"], "x3_cap": x3_cap, "k": 2}
    
    r_const = fbsm(sp, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs_const)
    r_endo = fbsm(sp, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs_endo)
    
    rows4.append({
        "country": "Colombia",
        "unit": region,
        "occupancy": get_occupancy_co(region) * 100,
        "x2_const": r_const.x2_final,
        "x2_endo": r_endo.x2_final,
        "u2_const": r_const.u2.max(),
        "u2_endo": r_endo.u2.max(),
        "delta_u2_pct": (r_endo.u2.max() - r_const.u2.max())
                        / max(r_const.u2.max(), 1e-9) * 100,
    })

df_co2 = pd.DataFrame(rows4)
print(df_co2[["unit", "occupancy", "u2_const", "u2_endo",
              "delta_u2_pct"]].to_string(index=False))
df_co2.to_csv(OUT / "co_phase2_const_vs_endo.csv", index=False)


# =============================================================================
# CROSS-COUNTRY COMPARISON
# =============================================================================
print()
print("=" * 80)
print("CROSS-COUNTRY: representative units from each country")
print("=" * 80)

representatives = [
    ("Brazil", "SP", build_state_params("SP"), get_x3_cap("SP"), get_occupancy("SP")),
    ("Brazil", "PE_PROXY_PB", build_state_params("PB"), get_x3_cap("PB"), get_occupancy("PB")),
    ("USA",    "TX", build_us_state_params("TX"), get_x3_cap_usa("TX"), get_occupancy_usa("TX")),
    ("USA",    "CA", build_us_state_params("CA"), get_x3_cap_usa("CA"), get_occupancy_usa("CA")),
    ("USA",    "NY", build_us_state_params("NY"), get_x3_cap_usa("NY"), get_occupancy_usa("NY")),
    ("Colombia", "CENTRAL", build_co_region_params("CENTRAL"), get_x3_cap_co("CENTRAL"), get_occupancy_co("CENTRAL")),
    ("Colombia", "OCCIDENTAL", build_co_region_params("OCCIDENTAL"), get_x3_cap_co("OCCIDENTAL"), get_occupancy_co("OCCIDENTAL")),
]

rows5 = []
for country, label, sp, x3_cap, occ in representatives:
    cs = {"type": "power", "p0": W["p"], "x3_cap": x3_cap, "k": 2}
    r_nc = fbsm(sp, tf=5.0, scenario="no_control", weights=W, cost_spec=cs)
    r_all = fbsm(sp, tf=5.0, scenario="u1_u2_u3", weights=W, cost_spec=cs)
    
    rows5.append({
        "country": country,
        "unit": label,
        "x1_0": sp.x1_0,
        "x2_0": sp.x2_0,
        "x3_0": sp.x3_0,
        "alpha": sp.alpha,
        "delta": sp.delta,
        "occupancy_pct": occ * 100,
        "x2_NC_tf": r_nc.x2_final,
        "x2_opt_tf": r_all.x2_final,
        "reduction_pct": (r_all.x2_final - r_nc.x2_final) / r_nc.x2_final * 100,
        "u1_max": r_all.u1.max(),
        "u2_max": r_all.u2.max(),
        "u3_max": r_all.u3.max(),
    })

df_cross = pd.DataFrame(rows5)
print(df_cross.to_string(index=False))
df_cross.to_csv(OUT / "cross_country_comparison.csv", index=False)

print()
print("=" * 80)
print("ALL INTERNATIONAL RESULTS SAVED to", OUT)
print("=" * 80)
