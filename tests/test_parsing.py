"""Tests for shared parsing helpers."""

from __future__ import annotations
from pathlib import Path
import pytest


def test_load_yaml_dict_reads_mapping(parsing_api, tmp_path: Path) -> None:
    path = tmp_path / "sample.yaml"
    path.write_text("key: value\n", encoding="utf-8")
    assert parsing_api.load_yaml_dict(path) == {"key": "value"}


def test_build_timestamp_honours_source_date_epoch(parsing_api, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "0")
    assert parsing_api.build_timestamp() == "1970-01-01T00:00:00Z"


def test_load_json_object_missing_returns_empty(parsing_api, tmp_path):
    assert parsing_api.load_json_object(tmp_path / "absent.json") == {}


def test_load_json_object_non_dict_returns_empty(parsing_api, tmp_path):
    path = tmp_path / "list.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    assert parsing_api.load_json_object(path) == {}


def test_load_json_object_reads_dict(parsing_api, tmp_path):
    path = tmp_path / "obj.json"
    path.write_text('{"a": 1}', encoding="utf-8")
    assert parsing_api.load_json_object(path) == {"a": 1}


def test_manuscript_config_follows_populated_source_in_mixed_layout(tmp_path: Path) -> None:
    from template_gold_refinement.parsing import load_manuscript_config, manuscript_directory

    conventional = tmp_path / "manuscript"
    exported = tmp_path / "docs" / "manuscript"
    conventional.mkdir()
    exported.mkdir(parents=True)
    (conventional / "config.yaml").write_text("layout: conventional\n", encoding="utf-8")
    (conventional / "README.md").write_text("# Authoring guide\n", encoding="utf-8")
    (exported / "config.yaml").write_text("layout: exported\n", encoding="utf-8")
    (exported / "01_introduction.md").write_text("# Introduction\n", encoding="utf-8")

    assert manuscript_directory(tmp_path) == exported
    assert load_manuscript_config(tmp_path) == {"layout": "exported"}

    (conventional / "01_introduction.tex").write_text("\\section{Introduction}\n", encoding="utf-8")
    assert manuscript_directory(tmp_path) == conventional
    assert load_manuscript_config(tmp_path) == {"layout": "conventional"}
