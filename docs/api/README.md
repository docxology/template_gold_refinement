# Local composition and refinement interfaces

The [gold-refinement package](../../src/README.md)
models manuscript composition as an analogy. See the
[standalone setup](../../README.md#standalone-repository-project-root) for the
project interpreter and SDK.

| Function | Contract |
| --- | --- |
| [`run_refinery(stages=None)`](../../src/template_gold_refinement/refinery.py) | Evaluates the supplied stage sequence or the canonical stages. It requires at least one stage, monotone purity, sequential order and continuity. Its result includes the evaluated stages, final grade and total modeled purity gain. |
| [`stages_to_target(target_purity, stages=None)`](../../src/template_gold_refinement/refinery.py) | Finds the shortest ordered prefix whose output reaches the requested target. A target at or below the initial purity returns an empty prefix. |
| [`load_gold_refinement_config(project_root=None)`](../../src/template_gold_refinement/config.py) | Loads and validates the `gold_refinement` block from the root-relative manuscript configuration. It supplies defaults when that file or block is absent. |
| [`generate_token_plan(config)`](../../src/template_gold_refinement/composition.py) | Returns the deterministic token selections for the configured slots and lexicon. Entries retain the variable name, selected value and source key. |
| [`figure_registry_payload()`](../../src/figures/registry.py) | Returns the source-owned figure records. Use the analysis command to regenerate matching figure files and the on-disk registry together. |

## Commands and staged outputs

[`scripts/refinement_analysis.py`](../../scripts/refinement_analysis.py) is the
local analysis entry point. A successful run stages the modeled refinery
result, token plan and figure assets.
[`scripts/z_generate_manuscript_variables.py`](../../scripts/z_generate_manuscript_variables.py)
uses the installed SDK to write the variable map and hydrated manuscript.
See the [output guide](../output_conventions.md) for generated paths and
the [quickstart](../quickstart.md) for the run order.

The standalone manuscript lives under [`docs/manuscript/`](../manuscript/README.md).
The canonical Template checkout uses a root-level `manuscript/` directory.
The analysis resolves the source layout before validating the transmission
bookends. Check the command's exit status before using staged artifacts.
