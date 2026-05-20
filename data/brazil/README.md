# Brazilian calibration data

This folder contains the Brazilian administrative data used to calibrate the compartmental optimal-control model presented in Araujo & Cabral Seixas Costa (2026).

## Files

### `brazil_prison_data_by_uf.csv`

Prison population, official capacity (`vagas`), state population, and derived variables for all 27 federation units.

**Source:** Sistema de Informações do Departamento Penitenciário Nacional (SISDEPEN), 17th cycle, December 2024. Ministry of Justice and Public Security.

**Variables:**
- `prison_population` — total individuals in physical cells
- `prison_capacity_vagas` — official capacity (vacancies)
- `ibge_pop_2024` — state population estimate (IBGE, July 2024)
- `x3_observed` — observed incarcerated fraction (`prison_population / ibge_pop_2024`)
- `x3_cap` — capacity fraction (`prison_capacity_vagas / ibge_pop_2024`)
- `occupancy` — occupancy rate (`prison_population / prison_capacity_vagas`)

Notable values:
- Pernambuco operates at 206% capacity (most overcrowded large state)
- Maranhão and Rio Grande do Norte run below capacity (rare in Brazil)
- São Paulo holds 31% of the national prison population

### `brazil_recidivism_depen_carrillo.csv`

Five-year recidivism rates by UF (Definition 2 of Carrillo et al. report).

**Source:** Carrillo et al. (2022), DEPEN linked-records study. Tracks 175,386 individuals released between 2010 and 2016 via probabilistic CPF linkage across prison registries and police occurrence records.

**Coverage:** 13 federation units. The present study uses 12 of these (Maranhão excluded due to lower linkage quality in 2024 SISDEPEN vintage).

Notable values:
- Lowest: Maranhão 14.0%, Acre 17.5%
- Highest: Paraná 52.0%, São Paulo 40.0%
- Used to calibrate the parameter δ (recidivism rate) in the state equations.

### `brazil_crime_statistics_fbsp.csv`

Violent deaths, homicide rates, and police clearance rates by UF for 2024.

**Source:** 19th Brazilian Annual Report on Public Safety (Fórum Brasileiro de Segurança Pública), 2025.

**Variables:**
- `violent_deaths_2024` — homicides + lethal events
- `homicide_rate_per_100k` — annualized rate per 100,000 inhabitants
- `clearance_rate_pct` — fraction of homicides with identified perpetrator (proxy for γ in the model)

### `recidivism_methodology_note.txt`

Methodological note on the recidivism data.

## Cost calibration sources

The cost weights in the objective functional are calibrated from:

1. **Centro Justa (2024)** — *O funil de investimentos da segurança pública e do sistema prisional*. Covers 24 of 27 UFs. Documents the asymmetry: R$ 87.5 billion to policing, R$ 21.9 billion to prisons, R$ 18 million to post-incarceration policies in 2024.

2. **IPEA Atlas of Violence (2025)** — Estimates violence cost at ~11% of Brazilian GDP, or R$ 1.1 trillion in 2024. Used as anchor for the social cost weight `m` in the objective functional.

3. **Costs of War (Brown University)** — Social-accounting framework applied to disaggregate the social cost into direct (criminal-justice expenditure), indirect (economic productivity loss, healthcare), and intangible (quality of life, fear) components.

These cost weights are documented in `src/config.py` of this repository as `m=200`, `n=20`, `p_0=100`, `d=1`, `k=2` in dimensionless units after normalization.

## Vintages

All Brazilian data correspond to fiscal year 2024 / calendar year 2024 / mid-2024 population estimates. The recidivism data correspond to the 2010-2016 release cohort tracked through 2021 (latest vintage available at submission time).
