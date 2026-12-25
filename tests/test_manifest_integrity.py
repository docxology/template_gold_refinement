"""Export and publication-tree manifests must match the current clean source tree."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from infrastructure.project._exemplar_export_policy import is_clean_source_path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_MANIFESTS = {".template-export.json", ".template-publication-tree.json"}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _tracked_clean_files() -> list[Path]:
    output = subprocess.run(
        [
            "git",
            "-C",
            str(_PROJECT_ROOT),
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    paths = [Path(line) for line in output.splitlines() if line]
    return [
        path
        for path in paths
        if path.as_posix() not in _MANIFESTS and is_clean_source_path(path)
    ]


def test_export_manifest_matches_clean_source_tree():
    payload = json.loads((_PROJECT_ROOT / ".template-export.json").read_text(encoding="utf-8"))
    expected = {path.as_posix(): _sha256(_PROJECT_ROOT / path) for path in _tracked_clean_files()}

    assert payload["files"] == expected, "refresh .template-export.json after changing tracked files"
    assert payload["source_commit"] == payload["source_commit"].lower()
    assert len(payload["source_commit"]) == 40


def test_publication_tree_manifest_matches_export_and_clean_source_tree():
    payload = json.loads((_PROJECT_ROOT / ".template-publication-tree.json").read_text(encoding="utf-8"))
    export = json.loads((_PROJECT_ROOT / ".template-export.json").read_text(encoding="utf-8"))
    expected = {path.as_posix(): _sha256(_PROJECT_ROOT / path) for path in _tracked_clean_files()}
    expected[".template-export.json"] = _sha256(_PROJECT_ROOT / ".template-export.json")

    assert set(export["files"]) == set(expected) - {".template-export.json"}
    assert {path: row["sha256"] for path, row in payload["files"].items()} == expected
