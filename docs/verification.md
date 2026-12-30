# Verification — compliance-template_gold_refinement

Run these checks from a clean checkout:

```bash
python -m pytest -q
```

| Surface | Verified by |
| --- | --- |
| Tests | `python -m pytest -q` |
| Manuscript sources | files listed in `docs/manuscript/config.yaml` exist, are non-empty, and contain no unresolved placeholders |
| Documentation | `docs/` pages and local links resolve |
| Versioning | version `2026.12.30` is consistent across metadata files |

## Expected results

Tests pass and the repository satisfies the required checks of
`docs/repository-standard.md`. Record exact command output when changing
results, figures, or manuscript claims.

## Rebuild the standalone edition

Use a clean copy under `projects/templates/template_gold_refinement` of
[Template at dce92b6a9d2b](https://github.com/docxology/template/tree/dce92b6a9d2b7d1d3c16c173d3da541d1e2ff437).
Use the locked Template environment and the pinned document converters.
Work in an isolated copy because analysis regenerates tracked output.
The standard repository check reads the complete resolved edition in
`docs/manuscript/`. The Template stages use the authored Markdown in
`manuscript/`. Run these commands at the Template root.

```sh
project=templates/template_gold_refinement
export SOURCE_DATE_EPOCH=1798588800
for stage in 02_analysis 03_render 04_validate 05_copy; do
  uv run --locked --no-sync python "scripts/pipeline/stage_${stage}.py" --project "$project" || exit 1
done
uv run --locked --no-sync python "projects/$project/scripts/standalone/edition.py" --check
```

The comparison covers the complete article and its bibliography. Only
the relative image paths change. The edition keeps the regenerated ladder
under `docs/manuscript/figures/` to preserve the earlier measurement. To refresh after a reviewed
change, run the edition command with `--write` and review the diff.
Check the metadata, reports and figures before publishing. Composition
uses the registry available before rendering. Read the validation report
for the fresh scan. Different SDK versions and font installations can
change image metrics, so retain the exact run when updating the edition.

## Export provenance

The inherited `source_commit` in `.template-export.json` identifies
[a standalone manifest refresh](https://github.com/docxology/template_gold_refinement/commit/22f26b83ad94ad72b62e232261c6474198ffea51).
The [earlier manifest](https://github.com/docxology/template_gold_refinement/blob/5640d6dfd2ce05bfa6cb60dfac236570f8fa2ad2/.template-export.json)
recorded `3dd13aa7c31f50c23f5b01c6db6ea01d03c2eb16`. The standalone
inventories cover the current source payloads. Use the Template revision
specified above to reproduce the render.
