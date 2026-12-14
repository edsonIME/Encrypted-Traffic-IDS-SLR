# Encrypted Traffic IDS — Systematic Review

Computational reproduction materials for **Adversarial Robustness of Learning-Based Intrusion Detection and Security-Oriented Traffic Classification: A Systematic Review of Encrypted-Traffic Evidence and Experimental Validity (2021–2026)**.

Edson Barbosa de Souza · Paulo César Pellanda · Ronaldo Moreira Salles

## Review corpus

The first author, Edson Barbosa de Souza, conducted the systematic literature review and personally performed all full-text readings, including the 96 retrieved reports assessed for eligibility. The second and third authors provided scientific supervision. The synthesis comprises 78 primary studies reported in 79 included publications. One journal extension is linked to its conference study rather than counted as a separate study. No independent duplicate screening or extraction was performed.

## Reproduce the calculations

Python 3.10 or later is sufficient. No external packages, API credentials, primary-study PDFs or internet connection are required for the computations in this repository.

```text
python run_all.py
```

The command reads the supplied data, recalculates the supported analyses, checks them against the reported reference values, and exports CSV, JSON, Markdown and SVG files. It exits with a nonzero status if a numerical comparison fails. The expected values are comparison targets, not inputs to the calculations.

## Repository contents

| Path | Purpose |
| --- | --- |
| [`data/studies.csv`](data/studies.csv) | Documented study-level characteristics and appraisal results: bibliographic keys, encryption, task, IC3, QA1–QA4, EV1–EV6, and comparative study descriptions. |
| [`data/reports.csv`](data/reports.csv) | Report-level bibliography and final dispositions for the 107 reports sought. |
| [`data/references.bib`](data/references.bib) | Bibliography from the manuscript. |
| [`data/reported_inputs.json`](data/reported_inputs.json) | Manuscript-reported aggregate inputs and explicitly identified study memberships. |
| [`data/reported_tables.tex`](data/reported_tables.tex) | Original reported tables, retained for reference rather than presented as new calculations. |
| [`data/DATA_DICTIONARY.md`](data/DATA_DICTIONARY.md) | Field definitions, encodings and missing-data conventions. |
| [`protocol/`](protocol/) | Reported review method, search strategy and pointers to eligibility and assessment rules. |
| [`scripts/compute_results.py`](scripts/compute_results.py) | Corpus statistics, QA/DVE scores, sensitivity analyses, correlations, and numerical comparisons. |
| [`scripts/export_results.py`](scripts/export_results.py) | Descriptive SVG figures, readable tables and the derived primary-study catalog. |
| [`results/`](results/) | Recalculated outputs and comparison results. |

## Selected reproduced results

| Quantity | Recalculated value |
| --- | ---: |
| Primary studies | 78 |
| Level A / level B | 60 / 18 |
| Strict encrypted-traffic detection subset | 26 |
| Applicable EV criterion entries | 466 |
| Mean reporting-quality score | 2.76 |
| Mean documented validity evidence (DVE) | 34.1% |

The comparison results are available in [`results/checks.json`](results/checks.json). The generated [`results/tables.md`](results/tables.md) and [`results/primary_studies.csv`](results/primary_studies.csv) provide a readable synthesis and a primary-study catalog.

![DVE sensitivity scenarios](results/figures/dve_scenarios.svg)

Additional figures: [publication-year distribution](results/figures/publication_years.svg) and [EV status distribution](results/figures/ev_status_distribution.svg). These are descriptive visualizations of the recalculated results, not replacements for all original manuscript figures.

## Scope of reproduction

The package reproduces the available study-level QA and EV calculations, DVE scenarios, corpus counts, annual totals, the reported Spearman associations, and the recoverable columns of the sensitivity and stratification analyses. PRISMA arithmetic, finite-population intervals and reference-list overlap totals are calculated from reported aggregate inputs or explicit citation memberships.

The computational synthesis uses the available study-level data
and reported aggregate inputs. Additional attack, defense,
protocol and validation classifications are preserved in the
reported manuscript tables.

Data provenance and historical record availability are documented
in the following section, with further methodological details in
[`protocol/README.md`](protocol/README.md) and
[`data/DATA_DICTIONARY.md`](data/DATA_DICTIONARY.md).

## Data provenance and computational reproducibility

The replication package provides structured study-level data,
bibliographic records, report dispositions, methodological
appraisals, and aggregate analytical inputs derived from the
results documented in the manuscript and supplementary material.

Data are organized into CSV and JSON files, with field definitions,
coding conventions, and source locations specified in
`data/DATA_DICTIONARY.md`.

The accompanying Python scripts reproduce the supported
quantitative analyses and verify their numerical consistency.
Reported manuscript tables and computationally regenerated
outputs are provided separately.

The scope of reproduction is the quantitative synthesis supported
by the released data. The original 96-by-88 extraction matrix,
historical database exports, complete screening logs, and certain
intermediate audit records are unavailable.


## PRISMA 2020 reporting documentation

Two complementary reporting checklists are available in the
`supplementary/` directory:

- `PRISMA_2020_checklist.pdf`: completed official reporting checklist.
- `PRISMA_2020_expanded_checklist.pdf`: detailed reporting assessment
  adapted from the official expanded checklist.



Both documents identify the locations of the reported information
and explicitly document partially addressed items and methodological
procedures that were not performed.

These checklists support reporting transparency and should not be
interpreted as independent certification of methodological quality
or full compliance with all PRISMA 2020 recommendations.

## Citation

Please cite the associated manuscript; author and title information is provided in [`CITATION.cff`](CITATION.cff). 

