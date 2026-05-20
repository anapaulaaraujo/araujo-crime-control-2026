"""
cost_functions.py — State-dependent cost specifications for the Araujo Model (2026).

Implements:
  • Constant cost (k=0):    p(x3) = p0
  • Linear (k=1):           p(x3) = p0 * [1 + (x3/x3cap)]
  • Quadratic (k=2):        p(x3) = p0 * [1 + (x3/x3cap)^2]
  • Power-law general:      p(x3) = p0 * [1 + (x3/x3cap)^k]

Each function returns (p_value, dp_dx3) — both needed for FBSM:
  - p_value enters the optimal control formula for u2*
  - dp_dx3 enters the adjoint equation for λ3 as -(1/2) (∂p/∂x3) u2²
"""

import numpy as np


def repression_cost_constant(x3, p0):
    """Constant cost: ignores x3."""
    if isinstance(x3, np.ndarray):
        return np.full_like(x3, p0), np.zeros_like(x3)
    return p0, 0.0


def repression_cost_power(x3, p0, x3_cap, k):
    """
    Power-law state-dependent cost:
        p(x3)     = p0 * [1 + (x3/x3cap)^k]
        dp/dx3    = p0 * k * (x3/x3cap)^(k-1) / x3cap
    
    Handles arrays and scalars.
    """
    ratio = x3 / x3_cap
    
    if k == 1:
        p_val = p0 * (1.0 + ratio)
        dp = np.full_like(ratio, p0 / x3_cap) if isinstance(ratio, np.ndarray) else (p0 / x3_cap)
    elif k == 2:
        p_val = p0 * (1.0 + ratio * ratio)
        dp = 2.0 * p0 * ratio / x3_cap
    else:
        # Generic power: avoid 0^(k-1) issues when k > 1
        p_val = p0 * (1.0 + np.power(ratio, k))
        # For dp, the (k-1) exponent of x3 could be tricky if k<1 and x3=0
        # but we only use k >= 1 in practice
        dp = p0 * k * np.power(ratio, k - 1.0) / x3_cap
    
    return p_val, dp


def make_repression_cost(spec):
    """
    Factory that returns a closure (x3) -> (p, dp/dx3) given a spec dict.
    
    Spec examples:
        {"type": "constant", "p0": 100.0}
        {"type": "power", "p0": 100.0, "x3_cap": 0.00336, "k": 2}
    """
    if spec["type"] == "constant":
        p0 = spec["p0"]
        return lambda x3: repression_cost_constant(x3, p0)
    
    elif spec["type"] == "power":
        p0 = spec["p0"]
        x3_cap = spec["x3_cap"]
        k = spec["k"]
        return lambda x3: repression_cost_power(x3, p0, x3_cap, k)
    
    else:
        raise ValueError(f"Unknown cost type: {spec['type']}")


if __name__ == "__main__":
    # Quick sanity tests
    print("Constant cost:")
    p, dp = repression_cost_constant(0.005, 100.0)
    print(f"  p({0.005}) = {p}, dp/dx3 = {dp}  (expect: 100, 0)")
    
    print("\nPower-law k=2, p0=100, x3_cap=0.00336 (SP):")
    for x3 in [0.001, 0.00336, 0.005, 0.01]:
        p, dp = repression_cost_power(x3, 100.0, 0.00336, 2)
        print(f"  x3={x3:.5f} (ocup={x3/0.00336:.1%}):  p={p:.1f}, dp/dx3={dp:.0f}")
    
    print("\nArray test:")
    x3_arr = np.array([0.001, 0.00336, 0.005, 0.01])
    p, dp = repression_cost_power(x3_arr, 100.0, 0.00336, 2)
    print(f"  x3: {x3_arr}")
    print(f"  p:  {p}")
    print(f"  dp: {dp}")
