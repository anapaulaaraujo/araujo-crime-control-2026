# The state-dependent cost extension

This document explains the methodological contribution of the model in plain terms, complementing the formal derivation in Section 3 of the paper.

## What the prior literature does

Compartmental optimal-control models of crime, in the tradition opened by McMillon et al. (2014) and formalized by Santiago (2017), Opoku et al. (2021), and Álvarez et al. (2025), use a quadratic-in-controls cost functional with state-independent weights:

```
J = integral [ m x_2 + (n/2) u_1^2 + (p_0/2) u_2^2 + (d/2) u_3^2 ] dt
```

Here `p_0` is a constant. The planner pays the same marginal cost for repression u_2 regardless of how full the prison system is.

The review by Sooknanan & Seemungal (2023) in Applied Mathematics and Computation surveys this body of work and documents the pattern explicitly: compartmental crime models with optimal control uniformly use Pontryagin's maximum principle with a quadratic control on the objective function and state-independent weights.

## What this extension does

The cost weight on repression is generalized to depend on the incarcerated fraction:

```
p(x_3) = p_0 [1 + (x_3 / x_3_cap)^k]
```

Three immediate consequences:

1. **Constant-cost recovery as k -> 0**: when the exponent goes to zero, p(x_3) -> p_0, and the cost functional reduces to the prior literature. The extension is a strict generalization, not a different model.

2. **Hard capacity recovery as k -> infinity**: when the exponent grows large, p(x_3) blows up sharply at x_3 = x_3_cap, approximating the hard state constraint used by Avram et al. (2022) in the SIR-ICU literature. The extension bridges the prior quadratic-fixed-weight crime literature and the state-constrained SIR epidemic literature.

3. **Endogenous adjustment for intermediate k**: at moderate values (the paper uses k = 2 as baseline), the cost rises smoothly as x_3 approaches and exceeds x_3_cap. The optimal repression intensity, given by

   ```
   u_2*(t) = clip(gamma x_2 (lambda_2 - lambda_3) / p(x_3), 0, 1)
   ```

   automatically scales down as x_3 grows and p(x_3) rises. This is the central qualitative behavior the extension captures: in overcrowded prisons, repressive intensity is endogenously reduced, freeing the planner to invest in prevention and rehabilitation instead.

## Why this matters empirically

In Brazil, 22 of 27 federation units operate above prison capacity in December 2024 (SISDEPEN cycle 17). Pernambuco runs at 206%, Piauí at 193%. Under constant-cost specifications, the optimal-control output recommends scaling up repression toward its boundary u_2 = 1 across most states, which is the policy already being followed and is not reducing crime. Under the state-dependent specification, the optimal output recommends scaling down repression in overcrowded states (by 20% to 57% relative to the constant-cost baseline) and reallocating the saved policy effort toward prevention u_1 and rehabilitation u_3.

The qualitative result is robust across all 12 Brazilian federation units tested, across 12 large US states (occupancy 59% to 152%), and across 6 Colombian INPEC regions (occupancy 116% to 153%). The central empirical signature, a monotonic relationship between baseline prison occupancy and the magnitude of the state-dependent cost effect, holds across all 30 sub-national units, with the largest effects in the most overcrowded settings.

## Where Park & Kim (2019) sit

Park & Kim is the closest neighbor in the crime domain to the present work because they discuss prison capacity directly. The distinction is categorical:

- **Park & Kim**: prison capacity enters as a parameter (the contact rate beta between prisoners is interpreted as a function of overcrowding). They analyze equilibrium behavior, not time-varying optimal control. They do not formulate an objective functional or apply Pontryagin's maximum principle.
- **Present work**: prison capacity enters as part of the cost functional through the function p(x_3). The model is solved as a dynamic optimal-control problem, producing time-varying control trajectories.

The two approaches address different questions and are complementary rather than competing.
