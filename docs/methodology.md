# Methodology

This document complements Section 3 of the paper with additional technical detail useful for reproducing the numerical solution.

## 1. State equations

The population of each federation unit is partitioned into three mutually exclusive compartments, indexed as time-dependent fractions of the total population over a finite planning horizon t in [0, t_f]:

- x_1(t): non-criminal susceptibles
- x_2(t): active criminals at liberty
- x_3(t): incarcerated population

Mass conservation: x_1(t) + x_2(t) + x_3(t) = 1 for all t.

The state equations are:

```
dx_1/dt = -alpha (1 - u_1) x_1 x_2 + beta x_2 + epsilon u_3 x_3
dx_2/dt =  alpha (1 - u_1) x_1 x_2 - beta x_2 - gamma (1 + u_2) x_2 + delta (1 - u_3) x_3
dx_3/dt =  gamma (1 + u_2) x_2 - epsilon u_3 x_3 - delta (1 - u_3) x_3
```

with epsilon = 1 - delta (the fraction of prison exits that lead to rehabilitation rather than recidivism).

## 2. Objective functional and state-dependent cost

The planner minimizes

```
J(u_1, u_2, u_3) = integral_0^{t_f} [ m x_2(t)
                                    + n u_1(t)^2 / 2
                                    + p(x_3(t)) u_2(t)^2 / 2
                                    + d u_3(t)^2 / 2 ] dt
```

where

```
p(x_3) = p_0 [1 + (x_3 / x_3_cap)^k]
```

is the state-dependent repression cost weight. Setting k = 0 recovers the constant-cost case used in prior literature; letting k go to infinity approximates the hard capacity constraint formulation of Avram et al. (2022).

## 3. Pontryagin's maximum principle

The Hamiltonian is

```
H = m x_2 + (n/2) u_1^2 + (p(x_3)/2) u_2^2 + (d/2) u_3^2
    + lambda_1 [-alpha (1 - u_1) x_1 x_2 + beta x_2 + epsilon u_3 x_3]
    + lambda_2 [ alpha (1 - u_1) x_1 x_2 - beta x_2 - gamma (1 + u_2) x_2 + delta (1 - u_3) x_3]
    + lambda_3 [ gamma (1 + u_2) x_2 - epsilon u_3 x_3 - delta (1 - u_3) x_3]
```

The adjoint equations are d(lambda_i)/dt = -dH/dx_i, with the key modification appearing in lambda_3 due to the dependence of p on x_3:

```
dlambda_3/dt = -(1/2) (dp/dx_3) u_2^2 - epsilon u_3 (lambda_1 - lambda_3) - delta (1 - u_3) (lambda_2 - lambda_3)
```

where dp/dx_3 = (p_0 k / x_3_cap) (x_3 / x_3_cap)^(k - 1).

The transversality conditions are lambda_1(t_f) = lambda_2(t_f) = lambda_3(t_f) = 0.

The optimal controls follow from pointwise minimization of the Hamiltonian:

```
u_1* = clip(alpha x_1 x_2 (lambda_2 - lambda_1) / n, 0, 1)
u_2* = clip(gamma x_2 (lambda_2 - lambda_3) / p(x_3), 0, 1)
u_3* = clip([epsilon x_3 (lambda_1 - lambda_3) + delta x_3 (lambda_2 - lambda_3)] / d, 0, 1)
```

Equation for u_2* shows the endogenous adjustment: as x_3 grows and p(x_3) rises, the optimal repression intensity drops automatically.

## 4. Numerical solution: Forward-Backward Sweep Method

The optimality system forms a two-point boundary value problem with nonlinear coupling. The Forward-Backward Sweep Method (Lenhart & Workman 2007) iterates:

1. **Forward sweep**: integrate state equations from t = 0 with current controls
2. **Backward sweep**: integrate adjoint equations from t = t_f with current states and controls
3. **Control update**: apply pointwise optimality conditions
4. **Relaxation**: u_new <- 0.5 u_new + 0.5 u_old
5. **Convergence check**: stop when sup-norm change across all state, adjoint, and control variables is below tolerance

### Numerical parameters used in the paper

- Integration scheme: classical fourth-order Runge-Kutta (RK4)
- Time discretization: M = 999 subintervals over [0, t_f]
- Relaxation factor: omega = 0.5
- Convergence tolerance: epsilon_tol = 10^-3
- Typical convergence: 6 to 10 iterations

These choices match the conventions of Lenhart & Workman (2007) and are robust across all 30 sub-national units tested in the paper.

## 5. Calibration framework

The parameters are calibrated against Brazilian administrative microdata. See `data/brazil/README.md` for the full source list. The cost weights (`m`, `n`, `p_0`, `d`) are normalized to dimensionless units via the Costs of War social-accounting framework, with `m = 200`, `n = 20`, `p_0 = 100`, `d = 1`, and `k = 2` as baseline. The structural parameters (`alpha`, `beta`, `gamma`, `delta`) are state-specific and built from FBSP clearance rates and DEPEN/Carrillo recidivism numbers.

For the cross-country generalization test (Section 5.7 of the paper), the parameters are recalibrated using US data (BJS Prisoners 2023, Vera Institute 2024) and Colombian data (INPEC Boletín Estadístico August 2024) following the same protocol. The model and code are identical across all three countries; only the calibration inputs change.
