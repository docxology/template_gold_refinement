"""Tests for shared parsing helpers."""

from __future__ import annotations
from pathlib import Path
import pytest
from template_gold_refinement.parsing import (
    build_timestamp,
    load_json_object,
    load_manuscript_config,
    load_yaml_dict,
    manuscript_directory,
)


def test_load_yaml_dict_reads_mapping(tmp_path: Path) -> None:
    path = tmp_path / "sample.yaml"
    path.write_text("key: value\n", encoding="utf-8")
    assert load_yaml_dict(path) == {"key": "value"}


def test_build_timestamp_honours_source_date_epoch(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "0")
    assert build_timestamp() == "1970-01-01T00:00:00Z"


def test_load_json_object_missing_returns_empty(tmp_path):
    assert load_json_object(tmp_path / "absent.json") == {}


def test_load_json_object_non_dict_returns_empty(tmp_path):
    path = tmp_path / "list.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    assert load_json_object(path) == {}


def test_load_json_object_reads_dict(tmp_path):
    path = tmp_path / "obj.json"
    path.write_text('{"a": 1}', encoding="utf-8")
    assert load_json_object(path) == {"a": 1}


def test_manuscript_directory_prefers_populated_canonical(tmp_path: Path) -> None:
    canonical = tmp_path / "manuscript"
    exported = tmp_path / "docs" / "manuscript"
    canonical.mkdir(parents=True)
    exported.mkdir(parents=True)
    (canonical / "00_abstract.md").write_text("# Abstract\n", encoding="utf-8")
    (exported / "00_abstract.md").write_text("# Exported\n", encoding="utf-8")
    assert manuscript_directory(tmp_path) == canonical


def test_manuscript_directory_uses_docs_layout_when_canonical_missing(tmp_path: Path) -> None:
    exported = tmp_path / "docs" / "manuscript"
    exported.mkdir(parents=True)
    (exported / "00_abstract.md").write_text("# Abstract\n", encoding="utf-8")
    assert manuscript_directory(tmp_path) == exported
    assert load_manuscript_config(tmp_path) == {}


def test_manuscript_directory_retains_config_only_canonical(tmp_path: Path) -> None:
    canonical = tmp_path / "manuscript"
    canonical.mkdir()
    (canonical / "config.yaml").write_text("paper:\n  title: Test\n", encoding="utf-8")
    assert manuscript_directory(tmp_path) == canonical
    assert load_manuscript_config(tmp_path) == {"paper": {"title": "Test"}}


def test_manuscript_directory_ignores_auxiliary_docs(tmp_path: Path) -> None:
    canonical = tmp_path / "manuscript"
    exported = tmp_path / "docs" / "manuscript"
    canonical.mkdir(parents=True)
    exported.mkdir(parents=True)
    (canonical / "README.md").write_text("# Readme\n", encoding="utf-8")
    (exported / "00_abstract.md").write_text("# Abstract\n", encoding="utf-8")
    assert manuscript_directory(tmp_path) == exported
