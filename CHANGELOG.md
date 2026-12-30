# Changelog

All notable changes to `compliance-template_gold_refinement` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Calendar Versioning](https://calver.org/).

## [Unreleased]

## [2026.12.30] (planned)

### Changed

- Use calendar dates for standalone development. Preserve the published
  0.1.0 identifiers and pending 0.2.0 record.
- Restore authored manuscript variables and regenerate the complete
  standalone edition from the SDK render. Document the distinction
  between composition inputs and post-render validation.

### Fixed

- Resolve manuscript figure links to the registered PNGs from both the
  standalone source and the rendering directory.
- Require whole identifiers in text evidence sources and preserve literal
  punctuation in symbol names.
- Align CodeMeta and Zenodo versions with the package.

## [0.2.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
