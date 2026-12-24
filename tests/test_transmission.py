"""Tests for manuscript transmission bookends."""

from __future__ import annotations

from pathlib import Path

import pytest

from template_gold_refinement.parsing import manuscript_directory
from template_gold_refinement.transmission import validate_transmission_bookends

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_live_manuscript_is_bookended() -> None:
    manuscript = manuscript_directory(PROJECT_ROOT)
    receipt = validate_transmission_bookends(manuscript, project_root=PROJECT_ROOT)
    assert receipt["status"] == "pass"
    assert receipt["first_section"]["role"] == "transmission_begin"
    assert receipt["last_section"]["role"] == "transmission_end"
    for side in ("first_section", "last_section"):
        assert (PROJECT_ROOT / receipt[side]["path"]).parent == manuscript
        assert (PROJECT_ROOT / receipt[side]["path"]).is_file()


def test_documentation_status_note_is_not_a_section(tmp_path: Path) -> None:
    (tmp_path / "00_000_transmission_begin.md").write_text("<!-- transmission:begin -->\n", encoding="utf-8")
    (tmp_path / "99_999_transmission_end.md").write_text("<!-- transmission:end -->\n", encoding="utf-8")
    (tmp_path / "MANUSCRIPT_STATUS.md").write_text("# Status\n", encoding="utf-8")
    receipt = validate_transmission_bookends(tmp_path)
    assert receipt["status"] == "pass"
    assert receipt["first_section"]["path"] == "manuscript/00_000_transmission_begin.md"
    assert receipt["last_section"]["path"] == "manuscript/99_999_transmission_end.md"


def test_missing_begin_bookend_fails_closed(tmp_path: Path) -> None:
    (tmp_path / "01_section.md").write_text("# Section\n", encoding="utf-8")
    (tmp_path / "99_999_transmission_end.md").write_text("<!-- transmission:end -->\n", encoding="utf-8")
    with pytest.raises(ValueError, match="first manuscript section"):
        validate_transmission_bookends(tmp_path)


def test_missing_end_marker_fails_closed(tmp_path: Path) -> None:
    (tmp_path / "00_000_transmission_begin.md").write_text("<!-- transmission:begin -->\n", encoding="utf-8")
    (tmp_path / "99_999_transmission_end.md").write_text("# End\n", encoding="utf-8")
    with pytest.raises(ValueError, match="end bookend marker"):
        validate_transmission_bookends(tmp_path)
