# Versioning and releases

Standalone development uses CalVer `YYYY.MM.DD[.N]`. The version
must agree in `pyproject.toml`, the package `__version__` when present,
`CITATION.cff`, and the newest released `CHANGELOG.md` heading.

The development version is `2026.12.30`. The [December metadata](../releases/2026-12-26/config.yaml)
records a pending 0.2.0 edition. The SDK compatibility pin stays at 5.3.0.

## Citations for version 0.1.0

- Cite the [journal article](https://doi.org/10.5281/zenodo.20938523)
  dated June 25, 2026 for the amended paper. The
  [concept DOI](https://doi.org/10.5281/zenodo.20931955) spans article editions.
- Cite the [GitHub software release](https://github.com/docxology/template_gold_refinement/releases/tag/v0.1.0)
  dated June 26, 2026 for the code. Its attached PDF matches the
  [earlier article deposit](https://doi.org/10.5281/zenodo.20931956).
  The amended paper has a different PDF. See the
  [publication ledger](../../output/data/publication_ledger.json) for both hashes.

The development config keeps article identifiers under `concept_doi`,
`last_published_version_doi` and `last_published_version_record`. The standalone
check requires unassigned release fields for an unreleased version. The
parent release checker expects deposited metadata and matching release
sidecars. Run that separate check against the release edition before tagging.

Before release: regenerate derived docs, run tests, add release notes under
`docs/releases/`, and tag only with maintainer authorization. Never move or
delete tags or minted DOIs.
