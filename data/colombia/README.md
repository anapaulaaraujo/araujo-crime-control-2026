# Colombia data sources for the Araujo Model (2026)

This directory contains the data used to calibrate and apply the Araujo Model to Colombia.

## Files

- `colombia_prison_data_by_region.csv` — prison population, capacity, regional population, recidivism, and overcrowding by INPEC region plus national aggregate

## Sources

### 1. INPEC — Boletín Estadístico (monthly)

- **Citation**: Instituto Nacional Penitenciario y Carcelario (INPEC). *Boletín Estadístico — Agosto de 2024*. Bogotá: INPEC; 2024.
- **URL**: https://www.inpec.gov.co/documents/d/guest/boletin-estadistico-agosto-2024
- **Access**: March 2026
- **Variables used**: intramural prison population, official capacity (cupos), prison recidivism, overcrowding index by region and by establishment
- **Coverage**: 128 establecimientos penitenciarios y carcelarios across 6 regions
- **License**: Colombian government work, public domain
- **Note**: INPEC publishes monthly bulletins; we use the August 2024 issue for consistency with other 2024-vintage data sources

### 2. INPEC — Tableros Estadísticos (interactive)

- **Citation**: Instituto Nacional Penitenciario y Carcelario. *Tableros Estadísticos*.
- **URL**: https://inpec.gov.co/en/atencion-y-servicio-a-la-ciudadania/estadisticas/tableros-estadisticos
- **Access**: March 2026
- **Variables used**: cross-validation of population, capacity, hacinamiento; recidivism by gender and type of crime
- **License**: public domain

### 3. Ministerio de Justicia — Indicadores INPEC

- **Citation**: Ministerio de Justicia y del Derecho. *Indicadores INPEC*.
- **URL**: https://www.minjusticia.gov.co/transparencia/Paginas/SEJ-Politica-Criminal-y-Penitenciaria-Indicadores-INPEC.aspx
- **Access**: March 2026
- **Variables used**: historical series 2014-2024 of national overcrowding, syndicate proportion, recidivism trends
- **License**: public domain

### 4. DANE — Departamento Administrativo Nacional de Estadística

- **Citation**: DANE. *Proyecciones de población 2024*.
- **URL**: https://www.dane.gov.co/index.php/estadisticas-por-tema/demografia-y-poblacion/proyecciones-de-poblacion
- **Access**: March 2026
- **Variables used**: departmental population projections, July 2024
- **License**: public domain

### 5. Policía Nacional — Homicide statistics

- **Citation**: Policía Nacional de Colombia, Dirección de Investigación Criminal e INTERPOL (DIJIN). *Estadística delictiva*.
- **URL**: https://www.policia.gov.co/estadistica-delictiva
- **Access**: March 2026
- **Variables used**: homicide counts and clearance rates by department (for parameter γ)
- **License**: public domain

### 6. CEJ — Corporación Excelencia en la Justicia

- **Citation**: Corporación Excelencia en la Justicia. *Informe Sistema Penal Oral Acusatorio en Colombia 2024*. Bogotá; December 2024.
- **URL**: https://cej.org.co/publicaciones/informe-sistema-penal-oral-acusatorio-en-colombia-2024/
- **Access**: March 2026
- **Variables used**: cross-validation of recidivism rates; analysis of audiencias penales
- **License**: open access non-governmental

### 7. El Nuevo Siglo — Bogotá-specific data

- **Citation**: El Nuevo Siglo. "En Bogotá, uno de cada cuatro presos es reincidente." 26 April 2024.
- **URL**: https://www.elnuevosiglo.com.co/nacion/uno-de-cada-cuatro-presos-es-reincidente
- **Access**: March 2026
- **Variables used**: Bogotá-specific recidivism (24.5%); breakdown by establishment (La Picota 56.3%, La Modelo 29.5%, El Buen Pastor 14.1%)
- **License**: news article, used for cross-reference only

## Notes on capacity definition

The INPEC reports "cupos" (slots) as the official capacity of each establecimiento. This is the operational capacity used in all INPEC reports and corresponds conceptually to the Brazilian "vagas" reported by SISDEPEN. The hacinamiento index is computed as (PPL - cupos) / cupos and represents the percentage by which population exceeds capacity. Critical hacinamiento is defined by INPEC as values above 20%.

## Notes on the recidivism definition

INPEC defines "reincidencia penitenciaria" as the number of individuals with a current conviction who have entered the system more than once. This is conceptually equivalent to the Carrillo et al. (2022) Brazilian definition (Definition 1: same individual returning to the prison system). It is narrower than the US BJS definition (which uses any new arrest), so Colombia recidivism rates run lower than US rates and broadly comparable to Brazilian rates.

National recidivism rate has been remarkably stable around 11-12% in the 2012-2017 period (Cárcel Distrital Rodrigo de Bastidas study) and rose to approximately 18% in 2024 according to current INPEC indicators. Bogotá DC has 24.5% recidivism as of April 2024.

## Notes on the structure

Colombia's penitentiary system is more centralized than Brazil's: INPEC administers all 128 establishments directly, with policy set at the federal level rather than by departments. This makes the regional analysis less politically salient than in Brazil but still useful as a tool for understanding capacity differentials. We map INPEC's 6 regions to the analysis instead of departments because the 32 departments do not all have INPEC establishments and the regional groupings are how INPEC publishes data.

## Comparison with Álvarez et al. (2025)

Álvarez et al. (2025, arXiv:2509.21406) calibrate their crime-SIR model to Cali (the largest city in the OCCIDENTAL region). Our analysis uses the entire OCCIDENTAL region for coherence with our state-level treatment of Brazil and US, but Cali alone can be extracted from the INPEC city-level data. Our results for OCCIDENTAL are directly comparable to theirs at the methodology level. We discuss this comparison in Section 5.7 of the main paper.
