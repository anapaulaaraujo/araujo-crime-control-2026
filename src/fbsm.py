"""
fbsm.py — Forward-Backward Sweep Method.

ARAUJO MODEL (2026): supports state-dependent repression cost p(x3).
"""

import numpy as np
from dataclasses import dataclass

from config import (StateParams, COST_WEIGHTS_BASELINE,
                    FBSM_MAX_ITER, FBSM_TOL, FBSM_RELAX, M_GRID)
from states import forward_sweep
from costates import backward_sweep
from cost_functions import make_repression_cost


@dataclass
class FBSMResult:
    sp: StateParams
    tf: float
    scenario: str
    converged: bool
    iterations: int
    x1: np.ndarray
    x2: np.ndarray
    x3: np.ndarray
    u1: np.ndarray
    u2: np.ndarray
    u3: np.ndarray
    lam1: np.ndarray
    lam2: np.ndarray
    lam3: np.ndarray
    objective: float
    x2_final: float
    x3_max: float          # peak incarceration during trajectory
    p_traj: np.ndarray     # repression cost over time


SCENARIOS = {
    "no_control":  set(),
    "u1":          {"u1"},
    "u2":          {"u2"},
    "u3":          {"u3"},
    "u1_u2":       {"u1", "u2"},
    "u1_u3":       {"u1", "u3"},
    "u2_u3":       {"u2", "u3"},
    "u1_u2_u3":    {"u1", "u2", "u3"},
}


def update_controls(x1, x2, x3,
                    lam1, lam2, lam3,
                    sp: StateParams,
                    weights: dict,
                    active: set,
                    p_traj: np.ndarray):
    """Compute new control trajectories. p_traj is p(x3) point-wise."""
    a, g, d, e = sp.alpha, sp.gamma, sp.delta, sp.epsilon
    n, d_w = weights["n"], weights["d"]

    M = len(x1) - 1
    u1 = np.zeros(M + 1)
    u2 = np.zeros(M + 1)
    u3 = np.zeros(M + 1)

    if "u1" in active:
        u1 = np.clip(a * x1 * x2 * (lam2 - lam1) / n, 0.0, 1.0)

    if "u2" in active:
        # Now uses point-wise p(x3) instead of constant p
        u2 = np.clip(g * x2 * (lam2 - lam3) / p_traj, 0.0, 1.0)

    if "u3" in active:
        u3 = np.clip(
            (e * x3 * (lam1 - lam3) + d * x3 * (lam2 - lam3)) / d_w,
            0.0, 1.0)

    return u1, u2, u3


def compute_objective(x2, u1, u2, u3, p_traj, tf, M, weights):
    """J = ∫(m x2 + n/2 u1² + p(x3)/2 u2² + d/2 u3²) dt."""
    h = tf / M
    integrand = (weights["m"] * x2
                 + 0.5 * weights["n"] * u1 ** 2
                 + 0.5 * p_traj * u2 ** 2    # state-dep p
                 + 0.5 * weights["d"] * u3 ** 2)
    return float(np.trapezoid(integrand, dx=h))


def fbsm(sp: StateParams,
         tf: float,
         scenario: str,
         weights: dict = None,
         cost_spec: dict = None,
         M: int = M_GRID,
         max_iter: int = FBSM_MAX_ITER,
         tol: float = FBSM_TOL,
         relax: float = FBSM_RELAX,
         verbose: bool = False) -> FBSMResult:
    """
    Run FBSM until convergence.

    cost_spec : dict — repression cost specification, e.g.
        {"type": "constant", "p0": 100.0}            # default
        {"type": "power", "p0": 100.0, "x3_cap": ..., "k": 2}
    """
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")

    if weights is None:
        weights = COST_WEIGHTS_BASELINE

    if cost_spec is None:
        cost_spec = {"type": "constant", "p0": weights["p"]}

    cost_fn = make_repression_cost(cost_spec)

    active = SCENARIOS[scenario]

    u1 = np.zeros(M + 1)
    u2 = np.zeros(M + 1)
    u3 = np.zeros(M + 1)

    converged = False
    iterations = 0

    for it in range(1, max_iter + 1):
        x1, x2, x3 = forward_sweep(sp, u1, u2, u3, tf, M)

        # Compute repression cost trajectory from current x3
        p_traj, _ = cost_fn(x3)

        lam1, lam2, lam3 = backward_sweep(sp, x1, x2, x3, u1, u2, u3, tf, M,
                                          m=weights["m"], cost_fn=cost_fn)

        u1_new, u2_new, u3_new = update_controls(
            x1, x2, x3, lam1, lam2, lam3, sp, weights, active, p_traj
        )

        u1_next = relax * u1_new + (1.0 - relax) * u1
        u2_next = relax * u2_new + (1.0 - relax) * u2
        u3_next = relax * u3_new + (1.0 - relax) * u3

        delta = max(
            np.max(np.abs(u1_next - u1)) if "u1" in active else 0.0,
            np.max(np.abs(u2_next - u2)) if "u2" in active else 0.0,
            np.max(np.abs(u3_next - u3)) if "u3" in active else 0.0,
        )

        u1, u2, u3 = u1_next, u2_next, u3_next
        iterations = it

        if verbose and (it == 1 or it % 20 == 0):
            print(f"  iter {it:3}: max|Δu| = {delta:.6e}")

        if delta < tol or len(active) == 0:
            converged = True
            break

    # Final pass
    x1, x2, x3 = forward_sweep(sp, u1, u2, u3, tf, M)
    p_traj, _ = cost_fn(x3)
    lam1, lam2, lam3 = backward_sweep(sp, x1, x2, x3, u1, u2, u3, tf, M,
                                       m=weights["m"], cost_fn=cost_fn)
    obj = compute_objective(x2, u1, u2, u3, p_traj, tf, M, weights)

    return FBSMResult(
        sp=sp, tf=tf, scenario=scenario,
        converged=converged, iterations=iterations,
        x1=x1, x2=x2, x3=x3,
        u1=u1, u2=u2, u3=u3,
        lam1=lam1, lam2=lam2, lam3=lam3,
        objective=obj, x2_final=float(x2[-1]),
        x3_max=float(x3.max()),
        p_traj=p_traj,
    )


if __name__ == "__main__":
    from config import build_state_params

    sp = build_state_params("SP")
    tf = 5.0
    
    # Capacidade prisional SP
    x3_cap_SP = 154463 / 45973194
    
    print("=" * 80)
    print("TEST: São Paulo, tf=5y, comparison fixed vs state-dependent p")
    print("=" * 80)
    print(f"Calibration: δ={sp.delta:.3f}, γ={sp.gamma:.3f}, α={sp.alpha:.4f}")
    print(f"             x3(0)={sp.x3_0:.5f} (occupancy={sp.x3_0/x3_cap_SP*100:.0f}%)")
    print()

    # Constant cost baseline
    cost_const = {"type": "constant", "p0": 100.0}
    # State-dependent k=2
    cost_endo = {"type": "power", "p0": 100.0, "x3_cap": x3_cap_SP, "k": 2}

    weights = {"m": 200, "n": 20, "p": 100, "d": 1}

    print(f"{'scenario':<14}{'p type':<12}{'x2(tf)':>10}{'u1max':>9}{'u2max':>9}{'u3max':>9}{'x3max':>10}")
    print("-" * 75)
    for scen in ["no_control", "u1_u2_u3"]:
        for label, cs in [("constant", cost_const), ("p(x3) k=2", cost_endo)]:
            r = fbsm(sp, tf=tf, scenario=scen, weights=weights, cost_spec=cs)
            print(f"{scen:<14}{label:<12}{r.x2_final:>10.5f}"
                  f"{r.u1.max():>9.4f}{r.u2.max():>9.4f}{r.u3.max():>9.4f}"
                  f"{r.x3_max:>10.5f}")
