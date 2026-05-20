"""
states.py — Forward integration of the state equations.

The state system (Santiago 2017, equations 1-3):
    dx1/dt = β x2 - α (1 - u1) x1 x2 + ε u3 x3
    dx2/dt = -β x2 + α (1 - u1) x1 x2 - γ u2 x2 + δ (1 - u3) x3
    dx3/dt = γ u2 x2 - δ (1 - u3) x3 - ε u3 x3

This module implements forward integration with the classical fourth-order
Runge–Kutta (RK4) scheme.

Reference: Lenhart & Workman (2007), Optimal Control Applied to Biological Models,
chapter 4 (Forward–Backward Sweep Method).
"""

import numpy as np
from config import StateParams


def state_rhs(x1: float, x2: float, x3: float,
              u1: float, u2: float, u3: float,
              sp: StateParams) -> tuple[float, float, float]:
    """
    Right-hand side of the state ODE system at a single point in time.
    
    Returns (dx1/dt, dx2/dt, dx3/dt).
    """
    a, b, g, d, e = sp.alpha, sp.beta, sp.gamma, sp.delta, sp.epsilon
    
    contagion = a * (1.0 - u1) * x1 * x2
    incarceration = g * u2 * x2
    recidivism = d * (1.0 - u3) * x3
    rehabilitation = e * u3 * x3
    dropout = b * x2
    
    dx1 = dropout - contagion + rehabilitation
    dx2 = -dropout + contagion - incarceration + recidivism
    dx3 = incarceration - recidivism - rehabilitation
    
    return dx1, dx2, dx3


def forward_sweep(sp: StateParams,
                  u1: np.ndarray,
                  u2: np.ndarray,
                  u3: np.ndarray,
                  tf: float,
                  M: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Forward integration of the state system over [0, tf] using RK4.
    
    Parameters
    ----------
    sp : StateParams
        Calibrated parameters for the state.
    u1, u2, u3 : np.ndarray of shape (M+1,)
        Control trajectories at the M+1 grid points.
    tf : float
        Final time (years).
    M : int
        Number of subintervals.
    
    Returns
    -------
    x1, x2, x3 : np.ndarray of shape (M+1,)
        State trajectories.
    """
    h = tf / M
    
    x1 = np.zeros(M + 1)
    x2 = np.zeros(M + 1)
    x3 = np.zeros(M + 1)
    x1[0], x2[0], x3[0] = sp.x1_0, sp.x2_0, sp.x3_0
    
    for i in range(M):
        # RK4 with control midpoint averaging (standard for Lenhart-Workman FBSM)
        u1_i, u2_i, u3_i = u1[i], u2[i], u3[i]
        u1_ip, u2_ip, u3_ip = u1[i + 1], u2[i + 1], u3[i + 1]
        u1_m = 0.5 * (u1_i + u1_ip)
        u2_m = 0.5 * (u2_i + u2_ip)
        u3_m = 0.5 * (u3_i + u3_ip)
        
        # k1: at (t_i, x_i, u_i)
        k1_1, k1_2, k1_3 = state_rhs(x1[i], x2[i], x3[i],
                                      u1_i, u2_i, u3_i, sp)
        
        # k2: at (t_i + h/2, x_i + h/2 * k1, u_midpoint)
        k2_1, k2_2, k2_3 = state_rhs(x1[i] + 0.5 * h * k1_1,
                                      x2[i] + 0.5 * h * k1_2,
                                      x3[i] + 0.5 * h * k1_3,
                                      u1_m, u2_m, u3_m, sp)
        
        # k3: at (t_i + h/2, x_i + h/2 * k2, u_midpoint)
        k3_1, k3_2, k3_3 = state_rhs(x1[i] + 0.5 * h * k2_1,
                                      x2[i] + 0.5 * h * k2_2,
                                      x3[i] + 0.5 * h * k2_3,
                                      u1_m, u2_m, u3_m, sp)
        
        # k4: at (t_i + h, x_i + h * k3, u_{i+1})
        k4_1, k4_2, k4_3 = state_rhs(x1[i] + h * k3_1,
                                      x2[i] + h * k3_2,
                                      x3[i] + h * k3_3,
                                      u1_ip, u2_ip, u3_ip, sp)
        
        x1[i + 1] = x1[i] + (h / 6.0) * (k1_1 + 2 * k2_1 + 2 * k3_1 + k4_1)
        x2[i + 1] = x2[i] + (h / 6.0) * (k1_2 + 2 * k2_2 + 2 * k3_2 + k4_2)
        x3[i + 1] = x3[i] + (h / 6.0) * (k1_3 + 2 * k2_3 + 2 * k3_3 + k4_3)
    
    return x1, x2, x3


if __name__ == "__main__":
    # Sanity check: run forward sweep for SP with zero controls, tf=5
    from config import build_state_params, M_GRID
    
    sp = build_state_params("SP")
    M = M_GRID
    tf = 5.0
    
    u1 = np.zeros(M + 1)
    u2 = np.zeros(M + 1)
    u3 = np.zeros(M + 1)
    
    x1, x2, x3 = forward_sweep(sp, u1, u2, u3, tf, M)
    
    print(f"São Paulo, tf=5y, NO CONTROL:")
    print(f"  x1(0) = {x1[0]:.6f}  →  x1(tf) = {x1[-1]:.6f}")
    print(f"  x2(0) = {x2[0]:.6f}  →  x2(tf) = {x2[-1]:.6f}")
    print(f"  x3(0) = {x3[0]:.6f}  →  x3(tf) = {x3[-1]:.6f}")
    print(f"  sum   = {x1[-1] + x2[-1] + x3[-1]:.6f}  (should be ≈ 1.0)")
    print()
    print(f"Conservation check (max |sum - 1.0| over trajectory):")
    print(f"  {np.max(np.abs(x1 + x2 + x3 - 1.0)):.2e}")
