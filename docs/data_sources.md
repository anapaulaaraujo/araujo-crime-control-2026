# Data sources

Detailed documentation of the administrative data used for calibration. For licensing, see the individual source pages (all are public-domain administrative data).

## Brazil

### SISDEPEN (Sistema de Informações do Departamento Penitenciário Nacional)

- Maintained by the Ministry of Justice and Public Security (Ministério da Justiça e Segurança Pública)
- Cycle 17 (December 2024) used in this study
- URL: https://www.gov.br/depen/pt-br
- Variables used: prison population, official capacity (vagas), operating budget per UF

### FBSP Anuário Brasileiro de Segurança Pública

- Published annually by the Brazilian Forum on Public Safety
- 19th edition (2025), referring to 2024 statistics
- URL: https://forumseguranca.org.br/
- Variables used: violent deaths, homicide rates, clearance rates per UF

### IBGE Estimativas da População

- Brazilian Institute of Geography and Statistics
- July 2024 estimates for state population
- URL: https://www.ibge.gov.br/
- Used as denominator for incarcerated fraction x_3 and capacity fraction x_3_cap

### Centro Justa: O funil de investimentos da segurança pública e do sistema prisional

- Centro Justa research institute, 2024
- Covers 24 of 27 federation units
- URL: https://centrojusta.org.br/
- Used for cost calibration: documents R$ 87.5 billion to policing, R$ 21.9 billion to prisons, R$ 18 million to post-incarceration in 2024

### DEPEN/Carrillo: Reincidência criminal no Brasil

- Carrillo et al. (2022), DEPEN linked-records study
- 175,386 individuals released between 2010 and 2016
- Probabilistic linkage of CPF identifiers across prison and police records
- Covers 13 federation units with sufficient linkage quality
- URL: https://www.gov.br/depen/pt-br
- Variables used: five-year recidivism rates (Definition 2) for parameter delta

### IPEA Atlas of Violence

- Institute of Applied Economic Research
- 2025 edition
- URL: https://www.ipea.gov.br/atlasviolencia
- Estimates violence cost at approximately 11% of Brazilian GDP, used as macro anchor for social cost weight m

## United States (cross-country generalization)

### BJS Prisoners 2023

- Bureau of Justice Statistics, U.S. Department of Justice
- NCJ 309537, published September 2025
- URL: https://bjs.ojp.gov/
- Variables used: prison population per state, sentence length, recidivism cohort tracking

### Vera Institute Incarceration Trends

- Vera Institute of Justice, 2024
- URL: https://www.vera.org/
- Variables used: design capacity per state, occupancy rates, demographic breakdowns

Twelve large states selected to span the occupancy range from 59% (Vermont area) to 152% (California, Texas-equivalent overcrowded states).

## Colombia (cross-country generalization)

### INPEC Boletín Estadístico

- Instituto Nacional Penitenciario y Carcelario
- Boletín for August 2024
- URL: https://www.inpec.gov.co/
- Variables used: prison population, capacity, occupancy per regional directorate

Six INPEC regions cover the country, with occupancy ranging from 116% to 153%.

## Notes on data licensing

All sources used in this study are public-domain administrative data. The derivative CSV files included in this repository (`data/brazil/*.csv`, `data/usa/*.csv`, `data/colombia/*.csv`) are compiled subsets of the upstream data. Users redistributing these files should attribute the original sources as listed above.
