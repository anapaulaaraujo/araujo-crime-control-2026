"""
prison_capacity_colombia.py — Prison capacities for Colombian INPEC regions.

OFFICIAL DATA from INPEC Boletín Estadístico Agosto 2024 (Tabla 8 + Tabla 18),
DANE 2024 projections, Policía Nacional 2025 crime data (Información de
Delitos a Nivel de Registro Año 2025).

INPEC Tabla 8 (Agosto 2024):
  Regional       Capacidad  Población  Hacinamiento  ERON
  Central        31,015     37,203     20.0%         39
  Occidental     15,491     19,588     26.4%         22
  Norte           7,489      9,975     33.2%         13
  Oriente         8,416     10,943     30.0%         14
  Noroeste        8,558     13,063     52.6%         19
  Viejo Caldas   10,954     12,758     16.5%         19
  Total nacional 81,923    103,530     26.4%        126

INPEC Tabla 18 — reincidencia intramural condenados:
  Central:      6,879 / 29,589 = 23.2%
  Occidental:   3,918 / 15,768 = 24.8%
  Norte:        1,578 /  5,991 = 26.3%
  Oriente:      1,955 /  8,164 = 23.9%
  Noroeste:     2,645 / 10,941 = 24.2%
  Viejo Caldas: 2,622 / 10,379 = 25.3%
  National:    19,597 / 80,832 = 24.2%

Homicide rates (Policía Nacional 2025, aggregated to INPEC regions):
  13,869 homicides nationally; rate 26.9/100k.
"""

# (region_code, prison_pop, capacity, regional_pop)
CO_PRISON_DATA = {
    "CENTRAL":      (37203, 31015, 16043873),
    "OCCIDENTAL":   (19588, 15491,  8132000),
    "NORTE":        ( 9975,  7489, 12065000),
    "ORIENTE":      (10943,  8416,  5470000),
    "NOROESTE":     (13063,  8558,  7260000),
    "VIEJO_CALDAS": (12758, 10954,  2555000),
}

# INPEC Tabla 18 — reincidencia intramural condenados
CO_RECIDIVISM = {
    "CENTRAL":      0.232,
    "OCCIDENTAL":   0.248,
    "NORTE":        0.263,
    "ORIENTE":      0.239,
    "NOROESTE":     0.242,
    "VIEJO_CALDAS": 0.253,
}

# Policía Nacional 2025 (delitos por departamento → INPEC region) per 100,000
CO_HOMICIDE_RATE = {
    "CENTRAL":      18.6,
    "OCCIDENTAL":   44.3,
    "NORTE":        26.3,
    "ORIENTE":      26.7,
    "NOROESTE":     26.6,
    "VIEJO_CALDAS": 28.5,
}


def get_x3_cap_co(region: str) -> float:
    _, cap, pop = CO_PRISON_DATA[region]
    return cap / pop


def get_occupancy_co(region: str) -> float:
    pop, cap, _ = CO_PRISON_DATA[region]
    return pop / cap


def get_x3_observed_co(region: str) -> float:
    pop, _, reg_pop = CO_PRISON_DATA[region]
    return pop / reg_pop


def get_recidivism_co(region: str) -> float:
    return CO_RECIDIVISM[region]


def get_homicide_rate_co(region: str) -> float:
    return CO_HOMICIDE_RATE[region]


if __name__ == "__main__":
    print(f"{'region':<14} {'pop':>7} {'cap':>7} {'reg_pop':>12} "
          f"{'x3':>10} {'x3_cap':>10} {'occup':>7} {'δ':>6} {'h/100k':>7}")
    print("-" * 88)
    for r in sorted(CO_PRISON_DATA.keys(),
                    key=lambda r: -get_occupancy_co(r)):
        pop, cap, reg_pop = CO_PRISON_DATA[r]
        x3 = get_x3_observed_co(r)
        x3c = get_x3_cap_co(r)
        oc = get_occupancy_co(r)
        rec = get_recidivism_co(r)
        h = get_homicide_rate_co(r)
        print(f"{r:<14} {pop:>7d} {cap:>7d} {reg_pop:>12,d} "
              f"{x3:>10.6f} {x3c:>10.6f} {oc:>6.0%} {rec:>6.3f} {h:>6.1f}")
