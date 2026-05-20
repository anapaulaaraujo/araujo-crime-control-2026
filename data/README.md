# Data folder

Administrative data used to calibrate the Araujo Model in Brazil and to test methodological generalization in the United States and Colombia.

## Structure

```
data/
├── brazil/      Brazilian calibration (primary)
├── usa/         United States generalization test
└── colombia/    Colombian generalization test
```

Each country folder contains a `README.md` with detailed source documentation and the CSV files used by the code in `src/`.

## Vintages

| Country | Primary source | Vintage |
|---------|---------------|---------|
| Brazil | SISDEPEN cycle 17 | December 2024 |
| Brazil | FBSP Anuário | 2025 (covers 2024) |
| Brazil | DEPEN/Carrillo | 2022 (release cohort 2010-2016) |
| USA | BJS Prisoners 2023 | NCJ 309537, September 2025 |
| USA | Vera Institute | 2024 |
| Colombia | INPEC Boletín | August 2024 |

## License

All upstream sources are public-domain administrative data. Derivative CSV files in this repository retain the original licensing terms; users redistributing should cite the upstream sources as listed in each country's `README.md`.
