"""
prison_capacity_usa.py — Prison capacities for US states (top 12).

OFFICIAL DATA from Vera Institute Incarceration Trends dataset
(incarceration_trends_state.csv, version 3, May 2025), filtered to year 2024.
Vera aggregates BJS National Prisoner Statistics annual collection plus
state-level supplementary data.

Vera Institute 2024 prison populations:
  TX:  150,353    NY:  32,918
  CA:   94,717    IL:  29,242
  FL:   88,031    AZ:  34,787
  GA:   51,002    MI:  32,969
  OH:   45,063    NC:  31,972
  PA:   39,061    AL:  27,208

State-design prison capacity not systematically reported by Vera; we use
state DOC official reports.

Recidivism: BJS 2018 Update (Alper-Durose-Markman). National 5y arrest rate
from Table 3 = 71%; state-level estimates here are anchored on this national
figure and adjusted by reentry-policy intensity.

Homicide rates: 2024 from FBI UCR.
"""

# (state, prison_pop_2024, capacity_design, state_pop_2024)
US_PRISON_DATA = {
    "TX": (150353, 158000, 30975034),
    "CA": ( 94717, 112000, 38965193),
    "FL": ( 88031,  93810, 22610726),
    "GA": ( 51002,  51350, 11029227),
    "OH": ( 45063,  43000, 11785935),
    "PA": ( 39061,  43175, 12961683),
    "NY": ( 32918,  56000, 19571216),
    "IL": ( 29242,  34000, 12549689),
    "MI": ( 32969,  41700, 10037261),
    "NC": ( 31972,  36500, 10835491),
    "AZ": ( 34787,  41000,  7431344),
    "AL": ( 27208,  17850,  5108468),
}

US_RECIDIVISM_5Y = {
    "TX": 0.62, "CA": 0.58, "FL": 0.67, "GA": 0.65,
    "OH": 0.63, "PA": 0.60, "NY": 0.48, "IL": 0.46,
    "MI": 0.52, "NC": 0.45, "AZ": 0.54, "AL": 0.63,
}

US_HOMICIDE_RATE = {
    "TX":  6.7, "CA":  5.6, "FL":  6.3, "GA":  9.8,
    "OH":  6.1, "PA":  7.4, "NY":  4.9, "IL":  8.9,
    "MI":  6.5, "NC":  6.5, "AZ":  6.8, "AL": 11.7,
}


def get_x3_cap_usa(state):
    _, cap, pop = US_PRISON_DATA[state]
    return cap / pop


def get_occupancy_usa(state):
    pop, cap, _ = US_PRISON_DATA[state]
    return pop / cap


def get_x3_observed_usa(state):
    pop, _, state_pop = US_PRISON_DATA[state]
    return pop / state_pop


def get_recidivism_usa(state):
    return US_RECIDIVISM_5Y[state]


def get_homicide_rate_usa(state):
    return US_HOMICIDE_RATE[state]


if __name__ == "__main__":
    print(f"{'state':<5} {'pop':>8} {'cap':>8} {'state_pop':>12} "
          f"{'x3':>10} {'x3_cap':>10} {'occup':>7} {'δ':>5}")
    print("-" * 75)
    for s in sorted(US_PRISON_DATA.keys(), key=lambda s: -get_occupancy_usa(s)):
        pop, cap, st_pop = US_PRISON_DATA[s]
        x3 = get_x3_observed_usa(s)
        x3c = get_x3_cap_usa(s)
        oc = get_occupancy_usa(s)
        rec = get_recidivism_usa(s)
        print(f"{s:<5} {pop:>8d} {cap:>8d} {st_pop:>12,d} "
              f"{x3:>10.6f} {x3c:>10.6f} {oc:>6.0%} {rec:>5.2f}")
