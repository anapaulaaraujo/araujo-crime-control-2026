# US data sources for the Araujo Model (2026)

This directory contains the data used to calibrate and apply the Araujo Model to the United States.

## Files

- `us_prison_data_by_state.csv` — prison population, capacity, state population, homicide rate, recidivism, and DOC budget for 12 large states plus federal aggregate

## Sources

### 1. Bureau of Justice Statistics (BJS) — Prisoners in 2023 Statistical Tables

- **Citation**: U.S. Department of Justice, Office of Justice Programs, Bureau of Justice Statistics. *Prisoners in 2023 – Statistical Tables*. NCJ 309537, September 2025.
- **URL**: https://bjs.ojp.gov/library/publications/prisoners-2023-statistical-tables
- **PDF**: https://bjs.ojp.gov/document/p23st.pdf
- **Access**: September 2025
- **Variables used**: prison population by state at year-end 2023 (Table 1)
- **Coverage**: 50 states plus federal system, full coverage
- **License**: public domain (US federal government work)

### 2. BJS — Recidivism Update 2018 (9-year follow-up)

- **Citation**: Alper M, Durose MR, Markman J. *2018 Update on Prisoner Recidivism: A 9-Year Follow-up Period (2005-2014)*. Bureau of Justice Statistics, 2018.
- **URL**: https://bjs.ojp.gov/library/publications/2018-update-prisoner-recidivism-9-year-follow-period-2005-2014
- **PDF**: https://bjs.ojp.gov/content/pub/pdf/18upr9yfup0514.pdf
- **Sample**: 67,966 prisoners from 30 states released in 2005, weighted to represent 401,288 prisoners
- **Access**: March 2026
- **Variables used**: state-level 5-year arrest recidivism rate (Appendix Table 3)
- **License**: public domain

### 3. Vera Institute — Incarceration Trends

- **Citation**: Vera Institute of Justice. Incarceration Trends Dataset.
- **URL**: https://github.com/vera-institute/incarceration-trends
- **Files used**: `incarceration_trends_state.csv` (state-level prison data 2021-2024); `People-in-Jail-and-Prison-in-2024-Data.xlsx`
- **Access**: March 2026
- **Variables used**: design capacity (where reported); operational capacity (cross-validated against state DOC reports)
- **License**: Custom Vera license (research and educational use; attribution required)

### 4. US Census Bureau — State Population Estimates

- **Citation**: US Census Bureau. *Annual Estimates of the Resident Population for the United States, Regions, States, District of Columbia, and Puerto Rico: April 1, 2020 to July 1, 2024*. December 2024.
- **URL**: https://www.census.gov/data/tables/time-series/demo/popest/2020s-state-total.html
- **Access**: March 2026
- **Variables used**: state population estimate, July 1, 2024
- **License**: public domain

### 5. FBI — Uniform Crime Reporting (UCR) Crime Data Explorer

- **Citation**: Federal Bureau of Investigation. *Crime Data Explorer*. 2024 data.
- **URL**: https://cde.ucr.cjis.gov
- **Access**: March 2026
- **Variables used**: homicide rate per 100,000 by state, 2024 (preliminary)
- **License**: public domain

### 6. NASBO — National Association of State Budget Officers

- **Citation**: National Association of State Budget Officers. *State Expenditure Report 2024*.
- **URL**: https://www.nasbo.org/reports-data/state-expenditure-report
- **Access**: March 2026
- **Variables used**: state Department of Corrections budget, FY 2024 (aggregate, where available)
- **Cross-validated against**: Vera Institute State Fact Sheets, state government budget documents
- **License**: NASBO open data

## Notes on capacity definitions

The United States does not have a single, unified definition of prison capacity comparable to the Brazilian "vagas" (vacancies) reported by SISDEPEN. State Departments of Correction report two distinct measures:

- **Design capacity**: the number of inmates a facility was designed to hold (sometimes also called "rated capacity")
- **Operational capacity**: the number of inmates the facility can hold while maintaining adequate staffing and services (typically higher than design capacity by 15-30%)

For our analysis we use design capacity as the analogue to Brazilian "vagas". The occupancy ratio computed from design capacity overestimates crowding relative to operational capacity but matches the legal-jurisprudence definition used in Brown v. Plata (2011).

State systems classified as "unified" combine prison and jail facilities; these are Alaska, Connecticut, Delaware, Hawaii, Rhode Island, and Vermont. We exclude unified-system states from our state-level analysis and present them only in the federal/national aggregate.

## Notes on recidivism

The BJS 2018 Update tracks recidivism over a 9-year period. We use the 5-year arrest rate (rather than 9-year or return-to-prison) to align with the Carrillo et al. (2022) Brazilian definition. The conceptual differences are:

- BJS measures arrest (any new arrest, in any state)
- Carrillo measures new criminal record (within the federation unit of release)
- BJS 5-year arrest rates run higher than Carrillo equivalents (75% vs. 30-50%) because of (i) broader definition (any arrest, not just new conviction) and (ii) data quality (CPF-linked records in Brazil capture less of the population than US records)

We document this difference explicitly in the paper and present the BJS rate as a conservative upper bound.
