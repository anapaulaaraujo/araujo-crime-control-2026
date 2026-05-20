"""
Test: how do results change if delta/gamma are interpreted as rates per year
instead of 5-year cumulative probabilities?

We run two scenarios:
  A) "As-is": delta and gamma used directly as in the manuscript (interpreted
     as if they were instantaneous rates, even though the source values are
     cumulative probabilities).
  B) "Annualized": delta and gamma converted via λ = -ln(1-P)/T from cumulative
     probabilities (T=5 for delta, T=5 for gamma assuming 5y window).
  C) "Annualized γ as 1y": as B but assuming gamma's window is 1y (probably wrong
     but extreme bound).

Outputs a comparison table for all 12 states at tf=5y.
"""
import numpy as np
from dataclasses import replace

from config import build_state_params, BETA_DEFAULT
from fbsm import fbsm, SCENARIOS


def annualize(p_cum, window):
    """Convert cumulative probability over `window` years to annual rate."""
    return -np.log(max(1.0 - p_cum, 1e-9)) / window


def run_uf_all_scenarios(sp, tf=5.0):
    """Return {scenario: x2_final} dict."""
    return {scen: fbsm(sp, tf=tf, scenario=scen).x2_final for scen in SCENARIOS}


def rank_best(results):
    """Return the best (lowest x2_final) scenario, excluding no_control."""
    cand = {k: v for k, v in results.items() if k != "no_control"}
    return min(cand, key=cand.get)


# ──────────────────────────────────────────────────────────────────────────────
# Run for all 12 calibrated UFs under three interpretations
# ──────────────────────────────────────────────────────────────────────────────
UFS = ["AC","BA","CE","DF","MA","MS","MT","PB","PI","PR","RN","SP"]
tf = 5.0

print(f"FBSM under three parameter interpretations, tf={tf}y")
print(f"{'UF':<4}{'INTERP A':>32}{'INTERP B':>32}{'INTERP C':>32}")
print(f"{'':<4}{'(as-is)':>32}{'(δ,γ annualized, 5y)':>32}{'(δ 5y, γ 1y)':>32}")
print(f"{'':<4}{'best':>16}{'Δ vs NC':>16}"
      f"{'best':>16}{'Δ vs NC':>16}"
      f"{'best':>16}{'Δ vs NC':>16}")
print("-" * 100)

# Storage for summary statistics
patterns = {"A": {}, "B": {}, "C": {}}

for uf in UFS:
    # Interpretation A — as-is (current manuscript and our FBSM baseline)
    sp_A = build_state_params(uf)
    results_A = run_uf_all_scenarios(sp_A, tf)
    best_A = rank_best(results_A)
    delta_A = (results_A[best_A] - results_A["no_control"]) / results_A["no_control"] * 100
    
    # Interpretation B — annualize delta from 5y, gamma from 5y window
    sp_B = build_state_params(uf)
    delta_orig = sp_B.delta
    gamma_orig = sp_B.gamma
    sp_B = replace(sp_B,
                   delta=annualize(delta_orig, 5.0),
                   epsilon=1.0 - annualize(delta_orig, 5.0),
                   gamma=annualize(gamma_orig, 5.0))
    sp_B.__post_init__()  # recompute alpha with new delta, gamma
    results_B = run_uf_all_scenarios(sp_B, tf)
    best_B = rank_best(results_B)
    delta_B = (results_B[best_B] - results_B["no_control"]) / results_B["no_control"] * 100
    
    # Interpretation C — annualize delta from 5y, gamma from 1y window
    sp_C = build_state_params(uf)
    sp_C = replace(sp_C,
                   delta=annualize(delta_orig, 5.0),
                   epsilon=1.0 - annualize(delta_orig, 5.0),
                   gamma=annualize(gamma_orig, 1.0))
    sp_C.__post_init__()
    results_C = run_uf_all_scenarios(sp_C, tf)
    best_C = rank_best(results_C)
    delta_C = (results_C[best_C] - results_C["no_control"]) / results_C["no_control"] * 100
    
    print(f"{uf:<4}"
          f"{best_A:>16}{delta_A:>15.1f}%"
          f"{best_B:>16}{delta_B:>15.1f}%"
          f"{best_C:>16}{delta_C:>15.1f}%")
    
    patterns["A"][uf] = best_A
    patterns["B"][uf] = best_B
    patterns["C"][uf] = best_C

# Summary
print()
print("Summary: which scenario wins most often under each interpretation?")
for interp in ["A","B","C"]:
    counter = {}
    for uf, scen in patterns[interp].items():
        counter[scen] = counter.get(scen, 0) + 1
    print(f"  Interp {interp}: {counter}")
