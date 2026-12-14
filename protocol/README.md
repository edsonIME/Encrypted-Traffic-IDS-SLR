# Review method 

Source: `sn-article.tex`, Sections 3 (Methodology), 2 (Background and Threat Model), and 4 (Analysis); `supplement.tex`.


## Identification
- Publication years 2021–2026. The literature searches
were conducted between 21 November and 10 December
2026. Preliminary searches S1 and S2 were conducted
on 25 November 2026 and were superseded by S3,
the search of record, on 10 December 2026.
The conceptual S3 search string is provided in S3.txt.
- IEEE Xplore: All Metadata, two queries splitting the second group; ScienceDirect: title, abstract, keywords, 18 subqueries of at most eight Boolean connectors, with `traffic` replacing traffic phrases; SpringerLink: full text for groups 1 and 3, title for group 2; OpenAlex: title, abstract, keywords; Scopus: TITLE-ABS-KEY for all groups, 2021–2026; ACM Digital Library was not searched. See table `tab:search` in `../data/reported_tables.tex`. Exact historical interface-level queries are not available in the supplied manuscript.
- Other methods (9 December): Crossref bibliographic title search (21 free-text queries, 150 rows each), backward citation searching from He 2023, Shen 2023, Vitorino 2023, Hendaoui 2024 and Alatawi 2026, forward citation searching from ten candidate studies, and six Google Scholar queries for venues without DOIs. Exact queries and the ten forward seeds are not supplied.
- OpenAlex sensitivity probes: keep S3 groups 1 and 2 and replace group 3 by robust, robustness, morphing, shaping, perturbation, perturbations, mimicry, mimic, mimicking, or (in a separate probe) forms of evade. Exclude records returned by S3. The exact forms of evade are not enumerated.
- Focal OpenAlex search: replace group 1 by traffic, "intrusion detection", "anomaly detection", classifier, fingerprinting; group 2 by "TLS 1.3", QUIC, "HTTP/3", HTTP3, "encrypted client hello", "DNS over QUIC"; retain group 3. See manuscript search section and table `tab:probe`.
- Deduplication: shared DOI or normalized title of at least 25 characters; see manuscript selection section for the reported grouping and screening procedure. Exact historical record-level input is not available.

## Eligibility and extraction
Use the original eligibility criteria, IC3 hierarchy, 25-field extraction form and appraisal rubric in `../data/reported_tables.tex` (labels `tab:criteria`, `tab:levels`, `tab:form`, `tab:rubric`). Edson Barbosa de Souza, the first author, conducted the review and personally performed all full-text readings, including the 96 retrieved reports assessed for eligibility. The other authors provided scientific supervision. There was no independent duplicate screening or extraction. The unit of synthesis is the study; the Fu 2021 conference paper supplies the study coding and its 2023 extension is a separate included report, not a second study. Publication year follows first online publication; Jiao's article is counted as 2026, as specified by the paper.

## Analysis
The synthesis is narrative and tabular, unweighted, with no pooled effect measure. D1 = encryption stated for all experimental traffic; D1p = for part; D2 = encrypted traffic declared as scope only; I = encryption not stated. Detection includes MD and MD+TC; classification includes TC and CC. Strict set: D1 (all experimental traffic stated to be encrypted) and detection; level A is model-directed manipulation, B subtypes are stand-ins. QA1–QA4 are summed (0, 0.5, 1); venue tier is separate. EV met=1, partial=0.5, inadequate/single setting/not reported=0; not applicable excluded. DVE is the per-study mean of applicable EV values; corpus mean is the unweighted mean of study DVE. Sensitivity scenarios omit NR, impute NR as met, or impute NR and partial as met; documented zeros are never imputed. Spearman uses average ranks for ties and excludes tier C for the reported full-corpus correlations. No original missing facts, record-level classifications or search queries have been synthesized.



## Availability of historical screening records

The replication package provides the reported search strategy, eligibility criteria, extraction form, appraisal rubric, consolidated study-level data, aggregate audit outcomes, and all 30 reported main-manuscript tables.

The complete historical list of additional terms used in the adapted screening criterion and the individual records of the venue audit are not included in the package.

These limitations prevent exact reconstruction of the corresponding intermediate screening procedures but do not prevent computational reproduction of the supported quantitative analyses.

The reported manuscript tables are preserved for reference and should not be interpreted as independently regenerated results. Computationally reproduced outputs are provided separately in the `results/` directory.
