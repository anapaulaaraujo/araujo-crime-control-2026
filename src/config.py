"""
config.py — Parameters and state-level calibration for the optimal control model
of crime dynamics in Brazilian states.

References:
- Carrillo et al. (2022) DEPEN — recidivism rates (delta) for 13 states
- FBSP (2025) Anuário 19 — MVI rates 2024 (informs gamma proxy)
- SISDEPEN 17º ciclo (Dec/2024) — prison population (x3(0))
- IBGE (2024) — state population

Author: Refactored from CompletoTeste.py (Turet, Santiago, Costa 2018)
Date: 2026-05-18
"""

from dataclasses import dataclass
from typing import Dict


# ──────────────────────────────────────────────────────────────────────────────
# Numerical and cost parameters (shared across all states)
# ──────────────────────────────────────────────────────────────────────────────

# Discretization
M_GRID = 999          # number of subintervals in [0, tf]
FBSM_MAX_ITER = 500   # max FBSM iterations
FBSM_TOL = 1e-3       # convergence tolerance on controls (sup norm)
FBSM_RELAX = 0.5      # relaxation parameter for control update (0=old, 1=new)

# ──────────────────────────────────────────────────────────────────────────────
# Cost weights — three scenarios for explicit sensitivity reporting
# 
# Each weight reflects the MARGINAL social cost per unit of control intensity,
# anchored on Brazilian budget evidence (IPEA Atlas da Violência 2025, SISDEPEN
# 2024, Centro Justa 2024, FBSP 2025).
#
# Methodological framing: following the "Costs of War" approach (Bilmes &
# Crawford, Brown University), we account for direct AND indirect costs:
#   - m (cost of crime): includes 11% of GDP loss (IPEA 2025), R$1M per murder
#     (direct + intangible), property crime, lost productivity.
#   - p (cost of repression): includes R$28k/year per prisoner (SISDEPEN), 
#     plus opportunity cost (prisoner removed from labor market, ~R$30k/year),
#     plus capital cost of prison facilities, plus family/community externalities.
#   - d (cost of rehabilitation): uses EXISTING prison infrastructure; marginal
#     cost is essentially educational/social personnel and materials.
#   - n (cost of prevention): focused programs (Fica Vivo, conditional transfers)
#     reach a much larger population than rehabilitation, raising total cost.
# ──────────────────────────────────────────────────────────────────────────────

# Scenario 1: HYBRID (proposed baseline) — reflects Brazilian budget reality
# without being driven by historical inefficiencies. Defensible academically.
COST_WEIGHTS_HYBRID = {
    "m": 200.0,   # social cost of crime
    "n":  20.0,   # prevention cost (20x rehabilitation)
    "p": 100.0,   # repression cost (100x rehabilitation)
    "d":   1.0,   # rehabilitation cost (reference unit)
}

# Scenario 2: CONSERVATIVE (original manuscript values) — for backward
# compatibility and to show the result under the literature's standard ratios.
COST_WEIGHTS_CONSERVATIVE = {
    "m": 200.0,
    "n": 100.0,
    "p":  50.0,
    "d":  25.0,
}

# Scenario 3: OBSERVED REALITY (extreme) — reflects raw 2024 spending ratios
# (police+prison : rehabilitation ≈ 5000:1). Includes existing inefficiencies.
COST_WEIGHTS_OBSERVED = {
    "m":   200.0,
    "n":   200.0,
    "p":  5000.0,
    "d":     1.0,
}

# Default for FBSM runs (set to hybrid as the new baseline)
COST_WEIGHTS_BASELINE = COST_WEIGHTS_HYBRID

# Planning horizons (years)
HORIZONS = [1, 2, 3, 5]

# Default beta (crime dropout rate) when not varied
BETA_DEFAULT = 0.5


# ──────────────────────────────────────────────────────────────────────────────
# State-level calibration
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class StateParams:
    """Calibrated parameters for one Brazilian state."""
    name: str
    uf: str
    region: str
    # Recidivism rate (5-year, from DEPEN 2022 Definition 2)
    delta: float
    # Rehabilitation rate (complement of delta, following Santiago 2017)
    epsilon: float
    # Incarceration rate proxy (from homicide clearance, Sou da Paz / FBSP)
    gamma: float
    # Crime dropout (median value of the grid; varied in sensitivity)
    beta: float
    # Initial state populations (fractions)
    x1_0: float
    x2_0: float
    x3_0: float
    # Total population (for reference, not used in dynamics)
    population: int
    # Contagion rate alpha: inferred from steady state — computed in __post_init__
    alpha: float = 0.0

    def __post_init__(self):
        """
        Infer alpha from steady-state condition: dx2/dt = 0 at t=0, u=0.
        
        State equation 2 (no control):
            dx2/dt = -β x2 + α x1 x2 - γ x2 + δ x3
        
        Setting dx2/dt = 0 and solving for α:
            α = (β x2 + γ x2 - δ x3) / (x1 x2)
        
        This calibration choice follows the manuscript and Lenhart & Workman (2007).
        """
        if self.alpha == 0.0:  # only compute if not provided externally
            numerator = self.beta * self.x2_0 + self.gamma * self.x2_0 - self.delta * self.x3_0
            denominator = self.x1_0 * self.x2_0
            self.alpha = numerator / denominator if denominator > 0 else 0.0


# ──────────────────────────────────────────────────────────────────────────────
# DEPEN 2022 — Recidivism rates (delta) for 13 states
# Source: Carrillo et al. (2022), Table 4, Definition 2, 5-year rate
# NOTE: This is the ONLY official source with microdata-based recidivism per UF.
# ──────────────────────────────────────────────────────────────────────────────

DEPEN_2022_DELTA = {
    "AC": 0.185,
    "BA": 0.203,
    "CE": 0.338,
    "DF": 0.436,
    "MA": 0.140,
    "MS": 0.431,
    "MT": 0.251,
    "PB": 0.265,
    "PI": 0.350,
    "PR": 0.520,
    "RN": 0.262,
    "SP": 0.400,
    "TO": None,   # TODO: VERIFY in Carrillo et al. 2022 PDF
                  # SENAPPEN press release says TO was included in the study (13 UFs).
                  # Original paper used 12 UFs. Pending check.
}

# ──────────────────────────────────────────────────────────────────────────────
# Initial conditions from SISDEPEN 17º ciclo (Dec/2024) + IBGE 2024
# Source: MESTRE_27UF_calibracao_base.csv extracted in Sprint 1
# Note: x3_0 = prison_pop / population (cela física only, excludes domiciliar)
# ──────────────────────────────────────────────────────────────────────────────

INITIAL_CONDITIONS_2024 = {
    "AC": {"x3_0": 0.006133, "population":   880631},
    "BA": {"x3_0": 0.000924, "population": 14850513},
    "CE": {"x3_0": 0.002415, "population":  9233656},
    "DF": {"x3_0": 0.005407, "population":  2982818},
    "MA": {"x3_0": 0.001675, "population":  7010960},
    "MS": {"x3_0": 0.005697, "population":  2901895},
    "MT": {"x3_0": 0.003580, "population":  3836399},
    "PB": {"x3_0": 0.002994, "population":  4145040},
    "PI": {"x3_0": 0.002132, "population":  3375646},
    "PR": {"x3_0": 0.003431, "population": 11824665},
    "RN": {"x3_0": 0.002153, "population":  3446071},
    "SP": {"x3_0": 0.004481, "population": 45973194},
    "TO": {"x3_0": 0.002465, "population":  1577342},
}

# ──────────────────────────────────────────────────────────────────────────────
# Gamma (incarceration rate proxy) from manuscript Table 2
# Source: Sou da Paz Institute (2023) — homicide clearance rate per UF
# TODO: Replace with updated FBSP 2025 / Atlas da Violência 2025 in next sprint
# ──────────────────────────────────────────────────────────────────────────────

GAMMA_MANUSCRIPT = {
    "AC": 0.322,
    "BA": 0.186,
    "CE": 0.267,
    "DF": 0.747,
    "MA": 0.350,
    "MS": 0.350,
    "MT": 0.431,
    "PB": 0.311,
    "PI": 0.250,
    "PR": 0.477,
    "RN": 0.085,
    "SP": 0.459,
    "TO": 0.300,   # TODO: confirm from Sou da Paz / FBSP
}

# ──────────────────────────────────────────────────────────────────────────────
# x2_0 calibration: inferred from manuscript values for now
# (these are from manuscript Table 2; will be replaced by FBSP 2025-based
# computation in Sprint 2 — see x2_calibration.md for the formula)
# ──────────────────────────────────────────────────────────────────────────────

X2_MANUSCRIPT = {
    "AC": 0.0302, "BA": 0.0050, "CE": 0.0089, "DF": 0.0079,
    "MA": 0.0055, "MS": 0.0215, "MT": 0.0120, "PB": 0.0110,
    "PI": 0.0083, "PR": 0.0169, "RN": 0.0438, "SP": 0.0096,
    "TO": 0.0100,  # TODO: confirm
}


# ──────────────────────────────────────────────────────────────────────────────
# Region mapping (IBGE)
# ──────────────────────────────────────────────────────────────────────────────

REGION = {
    "AC": "Norte",  "AP": "Norte",  "AM": "Norte",  "PA": "Norte",
    "RO": "Norte",  "RR": "Norte",  "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste",
    "PB": "Nordeste", "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste",
    "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MS": "Centro-Oeste",
    "MT": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}

STATE_FULLNAME = {
    "AC": "Acre", "AL": "Alagoas", "AM": "Amazonas", "AP": "Amapa",
    "BA": "Bahia", "CE": "Ceara", "DF": "Distrito Federal",
    "ES": "Espirito Santo", "GO": "Goias", "MA": "Maranhao",
    "MG": "Minas Gerais", "MS": "Mato Grosso do Sul", "MT": "Mato Grosso",
    "PA": "Para", "PB": "Paraiba", "PE": "Pernambuco", "PI": "Piaui",
    "PR": "Parana", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte",
    "RO": "Rondonia", "RR": "Roraima", "RS": "Rio Grande do Sul",
    "SC": "Santa Catarina", "SE": "Sergipe", "SP": "Sao Paulo",
    "TO": "Tocantins",
}


# ──────────────────────────────────────────────────────────────────────────────
# Builder: construct StateParams for a UF from the calibration sources
# ──────────────────────────────────────────────────────────────────────────────

def build_state_params(uf: str, beta: float = BETA_DEFAULT) -> StateParams:
    """
    Construct the calibrated StateParams for a UF.
    
    Currently uses:
      - delta:   DEPEN 2022
      - epsilon: 1 - delta
      - gamma:   Sou da Paz 2023 (manuscript Table 2) — to be updated
      - x2_0:    Manuscript Table 2 — to be updated
      - x3_0:    SISDEPEN Dec/2024 + IBGE 2024 (UPDATED in this sprint)
      - alpha:   Inferred from steady-state condition in __post_init__
    """
    if uf not in DEPEN_2022_DELTA or DEPEN_2022_DELTA[uf] is None:
        raise ValueError(f"State {uf} not calibrated (delta missing).")
    
    delta = DEPEN_2022_DELTA[uf]
    x3_0 = INITIAL_CONDITIONS_2024[uf]["x3_0"]
    x2_0 = X2_MANUSCRIPT[uf]
    x1_0 = 1.0 - x2_0 - x3_0
    
    return StateParams(
        name=STATE_FULLNAME[uf],
        uf=uf,
        region=REGION[uf],
        delta=delta,
        epsilon=1.0 - delta,
        gamma=GAMMA_MANUSCRIPT[uf],
        beta=beta,
        x1_0=x1_0,
        x2_0=x2_0,
        x3_0=x3_0,
        population=INITIAL_CONDITIONS_2024[uf]["population"],
    )


def all_calibrated_states(beta: float = BETA_DEFAULT) -> Dict[str, StateParams]:
    """Return StateParams for all UFs we currently have calibrations for."""
    return {
        uf: build_state_params(uf, beta=beta)
        for uf in DEPEN_2022_DELTA
        if DEPEN_2022_DELTA[uf] is not None
    }


if __name__ == "__main__":
    # Sanity check: print all calibrated states
    print(f"{'UF':3} {'region':12} {'delta':>6} {'gamma':>6} {'alpha':>8} "
          f"{'x1(0)':>8} {'x2(0)':>8} {'x3(0)':>8}")
    print("-" * 75)
    for uf, sp in all_calibrated_states().items():
        print(f"{sp.uf:3} {sp.region:12} {sp.delta:6.3f} {sp.gamma:6.3f} "
              f"{sp.alpha:8.4f} {sp.x1_0:8.5f} {sp.x2_0:8.5f} {sp.x3_0:8.5f}")
