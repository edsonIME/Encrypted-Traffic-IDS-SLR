# Data dictionary

The datasets document the available study-level and report-level
results of the systematic review. They do not constitute the
complete original extraction matrix or historical screening logs.

Source-line fields identify locations in the corresponding
LaTeX documents rather than page references in the primary-study
publications.

`studies.csv`: `study_id` is the supplement's study number; `citation_keys` links to the original BibTeX (semicolon-separated; Fu's two reports share one ID); `tier`, `encryption`, `task`, `QA1`–`QA4`, `QA_sum`, `EV1`–`EV6`, `DVE`, `source_type` are literal cells from the appraisal table. `appraisal_source_line` and `comparative_source_line` identify the corresponding source lines in supplement.tex. `authors_year_latex`, `venue_latex`, `ic3_evidence`, `datasets_latex`, `architectures_latex`, `attacks_defenses_latex`, `metrics_results_latex`, `limitations_latex` are literal comparative-table cells. The `_latex` fields retain original LaTeX notation and may contain multiple datasets, metrics or methods; they are not normalized quantitative codes. Source type P=publisher PDF, A=author arXiv copy, C=co-author website copy. EV tokens: 1 met; .5 partial; .5$^{v}$ validity/content tested; .5$^{c}$ preservation claimed; $\times$ inadequate; s single setting; nr not reported; -- not applicable. DVE is the reported numerator/denominator; the script recomputes the fraction from statuses. QA sums are checked, not used as the sole basis of the score.

`reports.csv`: `bib_key` refers to `references.bib`; `study_id` is blank when not included; `disposition` is included, excluded_full_text or not_retrieved; `disposition_code` is the supplement's exclusion code; `analysis_role` distinguishes primary and extension; `full_text_read_by` identifies the reviewer responsible for full-text assessment, as documented in the review methodology; `reason_latex` is the supplement's exclusion explanation; `source_line` is the corresponding supplement line. Title, author, year, DOI and URL are copied from BibTeX; an empty field means absent in the corresponding entry, not an invented value. `year_bibliographic` is the supplied BibTeX year; the supplied entry for Jiao is counted in 2026 in agreement with the manuscript. 

`reported_inputs.json`: only counts and citation sets explicitly documented in the manuscript (`sn-article.tex`, formerly `access.tex`). Reference-list matches are a reported positive-match list, not raw reference lists. `reported_tables.tex` is a collection of the originally reported manuscript tables retained for reference, not an independent data matrix.