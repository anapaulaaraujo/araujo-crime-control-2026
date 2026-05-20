"""
config_international.py — Calibration of state parameters for US states and
Colombian INPEC regions, using the same StateParams structure as config.py.

This module mirrors the calibration logic for Brazilian states but applies it
to international data, so the same FBSM solver and analysis pipeline can be
reused without modification.

References:
  USA:
    - BJS Prisoners 2023 Statistical Tables (Sep 2025)
    - BJS 2018 Recidivism Update (Alper-Durose-Markman)
    - Vera Institute Incarceration Trends
    - FBI UCR 2024
    - US Census 2024
  Colombia:
    - INPEC Boletín Estadístico Aug 2024
    - DANE 2024 projections
    - Policía Nacional 2024
"""

from config import StateParams, BETA_DEFAULT
from prison_capacity_usa import (
    US_PRISON_DATA, get_x3_observed_usa, get_recidivism_usa,
    get_homicide_rate_usa,
)
from prison_capacity_colombia import (
    CO_PRISON_DATA, get_x3_observed_co, get_recidivism_co,
    get_homicide_rate_co,
)


# ──────────────────────────────────────────────────────────────────────────────
# x2_0 calibration
#
# For the US and Colombia we estimate x2(0) using the same proxy logic as for
# Brazilian states: the criminally active fraction is approximately the
# homicide rate (per 100,000) times a scaling factor that captures the ratio
# of total criminals to homicide offenders. The scaling factor is calibrated
# against the Brazilian baseline: SP has homicide rate ~6/100k and x2(0)=0.0096,
# so the scaling factor is approximately 1600.
#
# This proxy is rough; we discuss sensitivity in Section 5.4 of the paper.
# ──────────────────────────────────────────────────────────────────────────────

# Scaling: x2(0) ≈ homicide_rate * SCALE, calibrated so SP gives x2(0)≈0.01
HOMICIDE_TO_X2_SCALE = 1600.0 / 1_000_000.0  # i.e., per 100k → fraction


# ──────────────────────────────────────────────────────────────────────────────
# Gamma calibration
#
# Brazilian gamma values come from homicide clearance rates (Instituto Sou da
# Paz). For the US we use FBI UCR clearance rates (typically 50-60% for
# homicides). For Colombia we use Policía Nacional estimates (around 25-35%
# clearance for homicide). These values are documented in the data CSVs and
# the README files. The clearance rate enters the model as an upper bound on
# the rate at which active criminals get incarcerated per unit time.
# ──────────────────────────────────────────────────────────────────────────────

US_GAMMA = {
    "TX": 0.55,
    "CA": 0.50,
    "FL": 0.60,
    "GA": 0.45,
    "OH": 0.55,
    "PA": 0.55,
    "NY": 0.65,
    "IL": 0.40,
    "MI": 0.55,
    "NC": 0.50,
    "AZ": 0.50,
    "AL": 0.40,
}

CO_GAMMA = {
    "CENTRAL":      0.30,
    "OCCIDENTAL":   0.25,
    "NORTE":        0.30,
    "ORIENTE":      0.35,
    "NOROESTE":     0.25,
    "VIEJO_CALDAS": 0.40,
}


# ──────────────────────────────────────────────────────────────────────────────
# State full names and regions
# ──────────────────────────────────────────────────────────────────────────────

US_STATE_FULLNAME = {
    "TX": "Texas", "CA": "California", "FL": "Florida", "GA": "Georgia",
    "OH": "Ohio", "PA": "Pennsylvania", "NY": "New York", "IL": "Illinois",
    "MI": "Michigan", "NC": "North Carolina", "AZ": "Arizona", "AL": "Alabama",
}

US_REGION = {
    "TX": "South",    "CA": "West",     "FL": "South",   "GA": "South",
    "OH": "Midwest",  "PA": "Northeast","NY": "Northeast","IL": "Midwest",
    "MI": "Midwest",  "NC": "South",    "AZ": "West",    "AL": "South",
}

CO_REGION_FULLNAME = {
    "CENTRAL":      "Central (Bogotá DC)",
    "OCCIDENTAL":   "Occidental (Valle del Cauca)",
    "NORTE":        "Norte (Caribbean coast)",
    "ORIENTE":      "Oriente (Santander)",
    "NOROESTE":     "Noroeste (Antioquia)",
    "VIEJO_CALDAS": "Viejo Caldas",
}


# ──────────────────────────────────────────────────────────────────────────────
# Builders
# ──────────────────────────────────────────────────────────────────────────────

def build_us_state_params(state: str, beta: float = BETA_DEFAULT) -> StateParams:
    """Construct StateParams for a US state."""
    if state not in US_PRISON_DATA:
        raise ValueError(f"US state {state} not calibrated.")
    
    delta = get_recidivism_usa(state)
    hr = get_homicide_rate_usa(state)
    x3_0 = get_x3_observed_usa(state)
    x2_0 = hr * HOMICIDE_TO_X2_SCALE
    x1_0 = 1.0 - x2_0 - x3_0
    
    _, _, state_pop = US_PRISON_DATA[state]
    
    return StateParams(
        name=US_STATE_FULLNAME[state],
        uf=state,
        region=US_REGION[state],
        delta=delta,
        epsilon=1.0 - delta,
        gamma=US_GAMMA[state],
        beta=beta,
        x1_0=x1_0,
        x2_0=x2_0,
        x3_0=x3_0,
        population=state_pop,
    )


def build_co_region_params(region: str, beta: float = BETA_DEFAULT) -> StateParams:
    """Construct StateParams for a Colombian INPEC region."""
    if region not in CO_PRISON_DATA:
        raise ValueError(f"Colombian region {region} not calibrated.")
    
    delta = get_recidivism_co(region)
    hr = get_homicide_rate_co(region)
    x3_0 = get_x3_observed_co(region)
    x2_0 = hr * HOMICIDE_TO_X2_SCALE
    x1_0 = 1.0 - x2_0 - x3_0
    
    _, _, reg_pop = CO_PRISON_DATA[region]
    
    return StateParams(
        name=CO_REGION_FULLNAME[region],
        uf=region,
        region="Colombia",
        delta=delta,
        epsilon=1.0 - delta,
        gamma=CO_GAMMA[region],
        beta=beta,
        x1_0=x1_0,
        x2_0=x2_0,
        x3_0=x3_0,
        population=reg_pop,
    )


def all_us_states():
    return {s: build_us_state_params(s) for s in US_PRISON_DATA}


def all_co_regions():
    return {r: build_co_region_params(r) for r in CO_PRISON_DATA}


if __name__ == "__main__":
    print("=" * 80)
    print("US STATES CALIBRATION")
    print("=" * 80)
    print(f"{'state':<5} {'region':<12} {'δ':>6} {'γ':>6} {'α':>8} "
          f"{'x1(0)':>8} {'x2(0)':>10} {'x3(0)':>10}")
    print("-" * 78)
    for s, sp in all_us_states().items():
        print(f"{sp.uf:<5} {sp.region:<12} {sp.delta:6.3f} {sp.gamma:6.3f} "
              f"{sp.alpha:8.4f} {sp.x1_0:8.5f} {sp.x2_0:10.6f} {sp.x3_0:10.6f}")
    
    print()
    print("=" * 80)
    print("COLOMBIA REGIONS CALIBRATION")
    print("=" * 80)
    print(f"{'region':<14} {'δ':>6} {'γ':>6} {'α':>8} "
          f"{'x1(0)':>8} {'x2(0)':>10} {'x3(0)':>10}")
    print("-" * 78)
    for r, sp in all_co_regions().items():
        print(f"{sp.uf:<14} {sp.delta:6.3f} {sp.gamma:6.3f} "
              f"{sp.alpha:8.4f} {sp.x1_0:8.5f} {sp.x2_0:10.6f} {sp.x3_0:10.6f}")
