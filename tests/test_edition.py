"""Test the standalone projection using real source, figures and receipts."""

from pathlib import Path

import pytest
import yaml

from template_gold_refinement.edition import check_inventory, documentation_text, validated_sections

ROOT = Path(__file__).resolve().parents[1]


def test_file_inventory_and_bibliography_agree():
    source = ROOT / "manuscript"
    public = ROOT / "docs" / "manuscript"
    for name in ("config.yaml", "preamble.md", "references.bib"):
        assert (public / name).read_bytes() == (source / name).read_bytes()
    expected = sorted(f.name for f in source.glob("[0-9]*.md"))
    assert expected
    assert sorted(f.name for f in public.glob("[0-9]*.md")) == expected
    assert yaml.safe_load((source / "config.yaml").read_bytes())["files"] == [*expected, "preamble.md"]
    for name in expected:
        body = (public / name).read_text(encoding="utf-8")
        assert documentation_text(body) == body
        assert body.strip()


def test_projection_changes_only_local_png_targets():
    line = "![one](../figures/one.png) [web](https://example.org/figures/a.png) ../figures/"
    assert documentation_text(line) == line.replace("](../figures/", "](../../output/figures/")
    with pytest.raises(ValueError, match="fully resolved"):
        documentation_text("{{TITLE_REPRODUCIBILITY}}")


def test_historical_receipt_cannot_certify_the_new_edition(tmp_path):
    from shutil import copyfile

    reports = tmp_path / "output" / "reports"
    reports.mkdir(parents=True)
    for name in ("validation_report.json", "rendered_provenance.json"):
        copyfile(ROOT / "output" / "reports" / name, reports / name)
    with pytest.raises(ValueError):
        validated_sections(tmp_path)

def test_surplus_public_section_is_rejected_and_preserved(tmp_path):
    from shutil import copyfile

    section = tmp_path / "10_supplement.md"
    original = ROOT / "docs" / "manuscript" / "01_introduction.md"
    copyfile(original, section)
    with pytest.raises(ValueError, match="10_supplement.md"):
        check_inventory(tmp_path, {original.name: original.read_bytes()})
    assert section.read_bytes() == original.read_bytes()
