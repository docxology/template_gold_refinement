"""Guard against divergent duplicate domain modules in the standalone checkout."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

import yaml

from figures import __version__

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_SRC = _PROJECT_ROOT / "src"
_PACKAGE = _SRC / "template_gold_refinement"


def test_catalog_versions_match_the_package() -> None:
    project = tomllib.loads((_PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = project["project"]["version"]
    assert __version__ == version
    citation = yaml.safe_load((_PROJECT_ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    assert citation["version"] == version
    for name in ("codemeta.json", ".zenodo.json"):
        assert json.loads((_PROJECT_ROOT / name).read_text(encoding="utf-8"))["version"] == version, name


def _package_module_names() -> set[str]:
    return {path.stem for path in _PACKAGE.glob("*.py")} - {"__init__"}


def test_no_top_level_duplicate_domain_modules() -> None:
    top_level_modules = {path.stem for path in _SRC.glob("*.py")} - {"__init__"}
    duplicates = top_level_modules & _package_module_names()
    assert not duplicates, f"Duplicate top-level src modules: {sorted(duplicates)}"


def test_analysis_pipeline_lives_in_canonical_package() -> None:
    assert (_PACKAGE / "analysis_pipeline.py").is_file()
    assert not (_SRC / "analysis_pipeline.py").exists()


def test_tests_import_canonical_package_only() -> None:
    bare_names = sorted(_package_module_names() | {"analysis_pipeline"})
    bare_import = re.compile(
        r"^\s*(?:from|import)\s+(" + "|".join(re.escape(name) for name in bare_names) + r")\b",
        re.MULTILINE,
    )
    offenders: list[str] = []
    for test_file in sorted((_PROJECT_ROOT / "tests").glob("*.py")):
        match = bare_import.search(test_file.read_text(encoding="utf-8"))
        if match:
            offenders.append(f"{test_file.name}: {match.group(0).strip()}")
    assert not offenders, "Tests must import template_gold_refinement.*: " + "; ".join(offenders)