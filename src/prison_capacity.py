"""
prison_capacity.py — Official prison capacities per UF (SISDEPEN, Dec/2024).

Source: SISDEPEN 17th cycle, Ministry of Justice and Public Security.
Values are official VACANCIES (vagas) in physical penal establishments,
divided by IBGE-2024 state population estimates.
"""

# (UF, prison_population, capacity_vagas, ibge_pop_2024)
PRISON_DATA = {
    "AC": (5401,   4132,   880631),
    "AL": (5240,   5020,   3120494),
    "AM": (5111,   4148,   4144597),
    "AP": (3257,   2501,   774268),
    "BA": (13721,  10801,  14850513),
    "CE": (22296,  17093,  9233656),
    "DF": (16128,  10612,  2982818),
    "ES": (24117,  15448,  3963506),
    "GO": (18489,  13723,  7206589),
    "MA": (11743,  12339,  7010960),
    "MG": (66282,  46529,  20732660),
    "MS": (16533,  8789,   2901895),
    "MT": (13735,  13454,  3836399),
    "PA": (15498,  13832,  8442032),
    "PB": (12410,  7550,   4145040),
    "PE": (28983,  14080,  9051113),
    "PI": (7198,   3733,   3375646),
    "PR": (40574,  30895,  11824665),
    "RJ": (46115,  32247,  16615526),
    "RN": (7420,   8846,   3446071),
    "RO": (7344,   7000,   1746227),
    "RR": (3258,   2214,   716793),
    "RS": (36157,  25983,  10882965),
    "SC": (27349,  21368,  7762154),
    "SE": (6034,   3719,   2210004),
    "SP": (205984, 154463, 45973194),
    "TO": (3888,   3860,   1577342),
}


def get_x3_cap(uf: str) -> float:
    """Returns x3_cap = vagas / population for a given UF."""
    _, vagas, pop = PRISON_DATA[uf]
    return vagas / pop


def get_occupancy(uf: str) -> float:
    """Returns occupancy rate (population / capacity)."""
    pop, vagas, _ = PRISON_DATA[uf]
    return pop / vagas


def get_x3_observed(uf: str) -> float:
    """Returns current x3 (prisoners / population)."""
    pop, _, ibge = PRISON_DATA[uf]
    return pop / ibge


if __name__ == "__main__":
    print(f"{'UF':<4} {'pop':>8} {'vagas':>8} {'pop_state':>12} "
          f"{'x3':>10} {'x3_cap':>10} {'occup':>7}")
    print("-" * 70)
    sorted_ufs = sorted(PRISON_DATA.keys(),
                        key=lambda u: -get_occupancy(u))
    for uf in sorted_ufs:
        pop, vagas, ibge = PRISON_DATA[uf]
        x3 = get_x3_observed(uf)
        x3c = get_x3_cap(uf)
        oc = get_occupancy(uf)
        print(f"{uf:<4} {pop:>8d} {vagas:>8d} {ibge:>12,d} "
              f"{x3:>10.5f} {x3c:>10.5f} {oc:>6.0%}")
