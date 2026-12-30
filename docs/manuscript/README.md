# Manuscript

Source manuscript files for `template_gold_refinement`.

## Files

| File | Role |
|------|------|
| `00_abstract.md` | Abstract with purity summary |
| `01_introduction.md` | Introduction: ore to nine-nines |
| `02_methodology.md` | Methodology: the refinery pipeline |
| `03_results.md` | Results: purity progression and karat grading |
| `04_discussion.md` | Discussion: load-bearing vs rhetorical |
| `05_conclusion.md` | Conclusion: certification and forking |
| `06_reproducibility.md` | Reproducibility: seeded regeneration |
| `07_scope.md` | Scope: related work and limitations |
| `08_evaluation.md` | Evaluation: QA probes, audit rules, and integrity gates |
| `09_authoring_contract.md` | Authoring contract: human review and responsible forks |
| `config.yaml` | Paper metadata and gold_refinement block |
| `config.yaml.example` | Fork template |
| `preamble.md` | LaTeX preamble |
| `references.bib` | BibTeX bibliography |
| `layer_contract.yaml` | Layer boundary contract |

## Regenerating this edition

The [authored sections](../../manuscript/AGENTS.md) use source-owned variables.
This directory is the public, resolved edition from the same build. The
[render guide](../verification.md) describes the checks for section, image and
bibliography parity.

## Generated-variable discipline

Manuscript source files should contain prose, cross-reference labels, and
`{{TOKEN}}` placeholders. Generated numbers, figure blocks, formalism rows,
claim-support summaries, evidence-tier summaries, and figure-quality summaries
come from `src/template_gold_refinement/manuscript_variables.py` and `output/data/manuscript_variables.json`.

Do not hard-code figure numbers, equation numbers, table numbers, generated
counts, support rates, evidence fact counts, or figure-quality totals in
manuscript prose. Use `[@fig:...]`, `[@eq:...]`, `[@tbl:...]`, and generated
variables so prerender, registry, evidence, and citation gates can detect drift.

## Figure paths

The development edition preserves its newly measured evidence tier ladder
under [figures](figures/README.md). All other figures are byte-identical
to the archived PNGs. The links use paths that resolve both from this
directory and from `output/manuscript/`. The SDK regenerates every figure
for its own render under `output/figures/`.
