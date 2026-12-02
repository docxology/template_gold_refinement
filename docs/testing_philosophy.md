# Testing Philosophy

## Zero-Mock Policy

All tests use real data, real computation, and real files. No `MagicMock`,
`mocker.patch`, or `unittest.mock` is permitted.

## Test categories

| Category | Tests |
| --- | --- |
| Purity and karat grading | [test_purity.py](../tests/test_purity.py) |
| Refinery pipeline | [test_refinery.py](../tests/test_refinery.py) |
| Config schema | [test_config.py](../tests/test_config.py) |
| Token composition | [test_composition.py](../tests/test_composition.py) |
| Assay validation | [test_assay.py](../tests/test_assay.py) |
| Manuscript variables | [test_manuscript_variables.py](../tests/test_manuscript_variables.py) |

## Key invariants tested

1. **Monotone purity**: purity strictly increases across all refinery stages
2. **Deterministic tokens**: same seed + lexicon = same token plan
3. **Token coverage**: every `{{TOKEN}}` in manuscript source is generated
4. **Config validation**: invalid config raises `GoldRefinementConfigError`
5. **Karat grading**: purity maps to correct standard karat grade

## Commands

Use the [locked setup and coverage command](quickstart.md#standalone-analysis-and-tests)
to measure coverage for your checkout. The gate includes statement and branch
coverage.
