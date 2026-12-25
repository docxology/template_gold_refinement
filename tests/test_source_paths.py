"""Generated provenance paths must resolve in the standalone checkout."""

from __future__ import annotations

import json
import re
from pathlib import Path

from template_gold_refinement.parsing import manuscript_directory

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_PATH_LIKE = re.compile(r"(?<![A-Za-z0-9_.-])((?:docs/manuscript|src|tests|data|output)/[A-Za-z0-9_./-]+)")


def _resolve(source: str) -> str:
    return source.split("::", 1)[0].split("#", 1)[0]


def test_token_plan_sources_resolve():
    payload = json.loads((_PROJECT_ROOT / "output" / "reports" / "token_plan.json").read_text(encoding="utf-8"))
    manuscript_prefix = manuscript_directory(_PROJECT_ROOT).relative_to(_PROJECT_ROOT).as_posix()
    for choice in payload["choices"]:
        path = _resolve(choice["source_key"])
        assert path == f"{manuscript_prefix}/config.yaml", choice["source_key"]
        assert (_PROJECT_ROOT / path).is_file(), choice["source_key"]


def test_figure_data_sources_resolve():
    payload = json.loads((_PROJECT_ROOT / "output" / "figures" / "figure_registry.json").read_text(encoding="utf-8"))
    for figure in payload["figures"]:
        for source in figure["data_sources"]:
            path = _resolve(source)
            if "*" in path:
                continue
            assert (_PROJECT_ROOT / path).exists(), f"{figure['name']}: {source}"


def test_generated_variable_paths_resolve():
    variables = json.loads(
        (_PROJECT_ROOT / "output" / "data" / "manuscript_variables.json").read_text(encoding="utf-8")
    )
    missing = []
    for key, value in variables.items():
        for match in _PATH_LIKE.findall(value):
            path = match.rstrip(".,);:`")
            if "*" in path:
                continue
            if not (_PROJECT_ROOT / path).exists():
                missing.append((key, path))
    assert not missing, f"missing generated provenance paths: {missing}"


def test_standalone_manuscript_sources_use_docs_layout():
    for path in sorted(manuscript_directory(_PROJECT_ROOT).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for match in re.finditer(r"(?<!output/)(?<!docs/)manuscript/", text):
            raise AssertionError(f"{path.name} references nonexistent manuscript/ layout at offset {match.start()}")
