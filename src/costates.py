"""
costates.py — Backward integration of the co-state equations.
ARAUJO MODEL (2026) — Extended with state-dependent repression cost p(x3).
"""

import numpy as np
from config import StateParams


def costate_rhs(x1, x2, x3, lam1, lam2, lam3,
                u1, u2, u3, sp: StateParams,
                m: float, dp_dx3: float = 0.0):
    """RHS of co-state ODEs. dp_dx3 is the extra term from state-dep cost."""
    a, b, g, d, e = sp.alpha, sp.beta, sp.gamma, sp.delta, sp.epsilon

    dlam1 = a * (1.0 - u1) * x2 * (lam1 - lam2)

    dlam2 = (-m
             - b * (lam1 - lam2)
             + a * (1.0 - u1) * x1 * (lam1 - lam2)
             + g * u2 * (lam2 - lam3))

    # Extra term from state-dependent cost: ∂H/∂x3 includes (1/2)(∂p/∂x3)u2²
    dlam3 = (-0.5 * dp_dx3 * u2 * u2
             - e * u3 * (lam1 - lam3)
             - d * (1.0 - u3) * (lam2 - lam3))

    return dlam1, dlam2, dlam3


def backward_sweep(sp: StateParams,
                   x1, x2, x3,
                   u1, u2, u3,
                   tf: float, M: int,
                   m: float,
                   cost_fn=None):
    """Backward integration of adjoint system using RK4."""
    h = tf / M

    lam1 = np.zeros(M + 1)
    lam2 = np.zeros(M + 1)
    lam3 = np.zeros(M + 1)

    if cost_fn is not None:
        _, dp_arr = cost_fn(x3)
    else:
        dp_arr = np.zeros(M + 1)

    for i in range(M, 0, -1):
        u1_i, u2_i, u3_i = u1[i], u2[i], u3[i]
        u1_im, u2_im, u3_im = u1[i - 1], u2[i - 1], u3[i - 1]
        u1_mid = 0.5 * (u1_i + u1_im)
        u2_mid = 0.5 * (u2_i + u2_im)
        u3_mid = 0.5 * (u3_i + u3_im)
        x1_mid = 0.5 * (x1[i] + x1[i - 1])
        x2_mid = 0.5 * (x2[i] + x2[i - 1])
        x3_mid = 0.5 * (x3[i] + x3[i - 1])
        dp_i = dp_arr[i]
        dp_im = dp_arr[i - 1]
        dp_mid = 0.5 * (dp_i + dp_im)

        k1_1, k1_2, k1_3 = costate_rhs(
            x1[i], x2[i], x3[i],
            lam1[i], lam2[i], lam3[i],
            u1_i, u2_i, u3_i, sp, m, dp_i)
        k2_1, k2_2, k2_3 = costate_rhs(
            x1_mid, x2_mid, x3_mid,
            lam1[i] - 0.5 * h * k1_1,
            lam2[i] - 0.5 * h * k1_2,
            lam3[i] - 0.5 * h * k1_3,
            u1_mid, u2_mid, u3_mid, sp, m, dp_mid)
        k3_1, k3_2, k3_3 = costate_rhs(
            x1_mid, x2_mid, x3_mid,
            lam1[i] - 0.5 * h * k2_1,
            lam2[i] - 0.5 * h * k2_2,
            lam3[i] - 0.5 * h * k2_3,
            u1_mid, u2_mid, u3_mid, sp, m, dp_mid)
        k4_1, k4_2, k4_3 = costate_rhs(
            x1[i - 1], x2[i - 1], x3[i - 1],
            lam1[i] - h * k3_1,
            lam2[i] - h * k3_2,
            lam3[i] - h * k3_3,
            u1_im, u2_im, u3_im, sp, m, dp_im)

        lam1[i - 1] = lam1[i] - (h / 6.0) * (k1_1 + 2*k2_1 + 2*k3_1 + k4_1)
        lam2[i - 1] = lam2[i] - (h / 6.0) * (k1_2 + 2*k2_2 + 2*k3_2 + k4_2)
        lam3[i - 1] = lam3[i] - (h / 6.0) * (k1_3 + 2*k2_3 + 2*k3_3 + k4_3)

    return lam1, lam2, lam3
