# Araujo Model (2026): Optimal Control of Criminal Dynamics under Prison Capacity Constraints

[![DOI](https://zenodo.org/badge/DOI/PLACEHOLDER.svg)](https://doi.org/PLACEHOLDER)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

Replication package for **Araujo, A. P. de B. & Cabral Seixas Costa, A. P. (2026).** *Optimal control of criminal dynamics under prison capacity constraints: a state-dependent cost approach calibrated to Brazilian administrative microdata, with methodological generalization to the United States and Colombia.* Submitted to *Socio-Economic Planning Sciences*.

## What this code implements

A compartmental optimal-control model of crime in which the cost of repression depends endogenously on the incarcerated fraction, via the smooth power-law specification

```
p(x₃) = p₀ · [1 + (x₃ / x₃_cap)^k]
```

Across the literature reviewed (see Section 2 of the paper for the systematic search documented across six databases), this combination of state-dependent cost in a compartmental optimal-control crime model does not appear in prior work. The closest neighbor in the crime domain is Park & Kim (2019), which discusses prison capacity through the contact-rate parameter rather than the objective functional.

The model is solved via the Forward-Backward Sweep Method (FBSM) with explicit handling of the modified adjoint equation that arises from the state-dependent cost. The framework is calibrated against Brazilian administrative microdata covering twelve federation units and is tested for methodological generalization in the United States (twelve large states) and Colombia (six INPEC regions), totaling thirty sub-national units.

## Repository structure

```
araujo-crime-control-2026/
├── README.md                            this file
├── LICENSE                              MIT
├── CITATION.cff                         how to cite this work
├── requirements.txt                     Python dependencies
├── run_all.sh                           one-line reproduction script
│
├── src/                                 source code (about 1,400 lines)
│   ├── config.py                        Brazilian parameters and weights
│   ├── config_international.py          US and Colombia parameter sets
│   ├── states.py                        forward integration of state equations
│   ├── costates.py                      backward integration with p(x3) term
│   ├── cost_functions.py                state-dependent cost specifications
│   ├── fbsm.py                          main solver (Forward-Backward Sweep)
│   ├── prison_capacity.py               Brazilian capacity by UF
│   ├── prison_capacity_usa.py           US state capacity (Vera Institute)
│   ├── prison_capacity_colombia.py      Colombian INPEC regional capacity
│   ├── run_analysis.py                  Brazilian seven-phase analysis
│   ├── run_analysis_international.py    cross-country generalization test
│   ├── generate_figures.py              figures 1 to 6 (Brazil)
│   ├── generate_figures_international.py figures 7 to 9 (cross-country)
│   └── test_scale_interpretation.py     dimensional analysis tests
│
├── data/
│   ├── README.md                        data sources and vintages
│   ├── brazil/
│   │   ├── README.md
│   │   ├── brazil_prison_data_by_uf.csv          SISDEPEN 2024
│   │   ├── brazil_recidivism_depen_carrillo.csv  DEPEN/Carrillo 2022
│   │   ├── brazil_crime_statistics_fbsp.csv      FBSP Anuário 2025
│   │   └── recidivism_methodology_note.txt
│   ├── usa/
│   │   ├── README.md
│   │   ├── us_prison_data_by_state.csv           BJS Prisoners 2023
│   │   └── vera_incarceration_state.csv          Vera Institute 2024
│   └── colombia/
│       ├── README.md
│       └── colombia_prison_data_by_region.csv    INPEC Aug 2024
│
├── results/                             generated CSV outputs
│   ├── phase1_main_result.csv           Brazilian main result, 12 UFs
│   ├── phase2_const_vs_endo.csv         endogeneity effect quantification
│   ├── phase3_sensitivity_k.csv         sensitivity to escalation exponent
│   ├── phase4_sensitivity_tf.csv        sensitivity to time horizon
│   ├── phase5_sensitivity_weights.csv   sensitivity to cost weights
│   ├── phase6_sensitivity_structural.csv sensitivity to alpha, beta, etc.
│   ├── phase7_scenarios.csv             alternative policy scenarios
│   ├── sp_trajectory_data.json          full trajectories for SP
│   ├── us_phase1_main_result.csv        US generalization, 12 states
│   ├── us_phase2_const_vs_endo.csv      US endogeneity effect
│   ├── co_phase1_main_result.csv        Colombia generalization, 6 regions
│   ├── co_phase2_const_vs_endo.csv      Colombia endogeneity effect
│   └── cross_country_comparison.csv     30 sub-national units, BR+US+CO
│
└── figures/                             generated figures (PNG + PDF)
    ├── fig1_SP_trajectories.*           São Paulo state and adjoint trajectories
    ├── fig2_reduction_by_uf.*           crime reduction across 12 Brazilian UFs
    ├── fig3_endogeneity_effect.*        constant vs state-dependent cost
    ├── fig4_sensitivity.*               sensitivity analysis summary
    ├── fig5_scenarios.*                 policy mix scenarios
    ├── fig6_cost_curve.*                p(x3) for different k values
    ├── fig7_cross_country_reduction.*   crime reduction, BR+US+CO
    ├── fig8_cross_country_endogeneity.* endogeneity effect across 30 units
    └── fig9_cross_country_control_mix.* optimal control mix by occupancy
```

## Quick start

### Requirements

- Python 3.10 or higher
- See `requirements.txt` for library versions (NumPy, SciPy, pandas, matplotlib)

### Installation

```bash
git clone https://github.com/anaparaujo-cdsid/araujo-crime-control-2026.git
cd araujo-crime-control-2026
pip install -r requirements.txt
```

### Reproduce all results

```bash
bash run_all.sh
```

This script runs the full Brazilian seven-phase analysis followed by the cross-country generalization test. Expected runtime: about 5 to 8 minutes on a standard laptop. All CSV files in `results/` and all PNG/PDF figures in `figures/` are regenerated from scratch.

### Run a single state

```python
from src.fbsm import fbsm
from src.config import build_state_params, COST_WEIGHTS_HYBRID
from src.prison_capacity import get_x3_cap

sp = build_state_params("SP")
x3_cap_SP = get_x3_cap("SP")

cost_spec = {"type": "power", "p0": 100.0, "x3_cap": x3_cap_SP, "k": 2}
weights = COST_WEIGHTS_HYBRID

result = fbsm(sp, tf=5.0, scenario="u1_u2_u3",
              weights=weights, cost_spec=cost_spec)

print(f"x2(t_f) = {result.x2_final:.5f}")
print(f"max u1 = {result.u1.max():.4f}")
print(f"max u2 = {result.u2.max():.4f}")
print(f"max u3 = {result.u3.max():.4f}")
```

## How to cite

If you use this code or its outputs, please cite both the paper and the software archive:

```bibtex
@article{araujo2026crime,
  author  = {Araujo, Ana Paula de Barros and Cabral Seixas Costa, Ana Paula},
  title   = {Optimal control of criminal dynamics under prison capacity constraints:
             a state-dependent cost approach calibrated to Brazilian administrative microdata,
             with methodological generalization to the United States and Colombia},
  journal = {Socio-Economic Planning Sciences},
  year    = {2026},
  note    = {Submitted}
}

@software{araujo2026code,
  author    = {Araujo, Ana Paula de Barros and Cabral Seixas Costa, Ana Paula},
  title     = {araujo-crime-control-2026: Replication package},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.PLACEHOLDER}
}
```

See `CITATION.cff` for the canonical citation format.

## Data sources

| Source | Coverage | Vintage | URL |
|--------|----------|---------|-----|
| SISDEPEN (Brazilian prison data) | 27 federation units | December 2024 (17th cycle) | https://www.gov.br/depen/pt-br |
| FBSP Anuário (Brazilian crime) | 27 federation units | 2025 (19th edition) | https://forumseguranca.org.br/ |
| IBGE (Brazilian population) | 27 federation units | July 2024 estimates | https://www.ibge.gov.br/ |
| Centro Justa (Brazilian budget) | 24 federation units | March 2024 | https://centrojusta.org.br/ |
| DEPEN/Carrillo (Brazilian recidivism) | 13 federation units | 2010-2016 cohort, tracked to 2021 | https://www.gov.br/depen/pt-br |
| IPEA Atlas (cost of violence) | National | 2025 | https://www.ipea.gov.br/atlasviolencia |
| BJS Prisoners 2023 (US) | 50 states | NCJ 309537, September 2025 | https://bjs.ojp.gov/ |
| Vera Institute (US capacity) | 50 states | 2024 | https://www.vera.org/ |
| INPEC Boletín Estadístico (Colombia) | 6 regions | August 2024 | https://www.inpec.gov.co/ |

## License

Code: MIT License (see `LICENSE`).
Data: subject to the licensing terms of each upstream source. The CSV files in `data/` are derivative datasets compiled from public-domain administrative sources, retaining the original licensing terms.

## Contact

Ana Paula de Barros Araujo · ana.paula@ufpe.br · CDSID, Universidade Federal de Pernambuco

## Acknowledgments

This work uses public-domain administrative data from the Brazilian Department of Penitentiary Affairs (DEPEN), the Brazilian Forum on Public Safety (FBSP), the Brazilian Institute of Geography and Statistics (IBGE), the Institute of Applied Economic Research (IPEA), the Centro Justa research institute, the U.S. Bureau of Justice Statistics, the Vera Institute of Justice, and the Colombian Instituto Nacional Penitenciario y Carcelario (INPEC). The authors thank the staff of these institutions for maintaining the data infrastructure that makes this research possible.
