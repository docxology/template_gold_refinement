"""Project a validated SDK manuscript into the standalone documentation tree."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import yaml

_REQUIRED = {
    "Artifact manifest",
    "Enabled render outputs",
    "Evidence registry",
    "Figure registry",
    "Markdown validation",
    "Output structure",
    "PDF validation",
    "Project design overlays",
    "Transmission bookends",
}
_FIGURE = re.compile(r"(?<=\]\()\.\./figures/([\w.-]+\.png)(?=\))")
_LOCAL_FIGURES = frozenset({"evidence_tier_ladder.png"})


def _figure_path(name: str) -> str:
    # The archived ladder was measured from a different registry. Retain it
    # in output and give the current edition its own generated asset.
    folder = "docs/manuscript/figures" if name in _LOCAL_FIGURES else "output/figures"
    return f"../../{folder}/{name}"



def _checked_bytes(path: Path, expected: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Source or output changed after validation: {path.name}")
    return data


def documentation_text(text: str) -> str:
    """Rebase figure links from output/manuscript to docs/manuscript."""
    if re.search(r"\{\{[^{}]+\}\}|<<[A-Z][A-Z0-9_]+>>", text):
        raise ValueError("The standalone manuscript must be fully resolved")
    return _FIGURE.sub(lambda match: _figure_path(match[1]), text)


def validated_sections(root: Path) -> dict[str, bytes]:
    """Bind the complete publication view to a successful Stage 04 report."""
    reports = root / "output" / "reports"
    report = json.loads((reports / "validation_report.json").read_bytes())
    checks = report["checks"]
    if not _REQUIRED.issubset(checks) or any(v is not True for v in checks.values()):
        raise ValueError("All Template validation checks must pass")
    inputs = report["validated_inputs"]
    rows = inputs["consumed_manuscript"]
    provenance = json.loads((reports / "rendered_provenance.json").read_bytes())
    if rows != provenance["consumed_manuscript"]:
        raise ValueError("Render and validation receipts disagree")
    source = root / "manuscript"
    rendered = root / "output" / "manuscript"
    expected = sorted(p.name for p in source.glob("[0-9]*.md"))
    if not expected or [r["source_path"] for r in rows] != [f"manuscript/{n}" for n in expected]:
        raise ValueError("Validation must cover every authored section in order")
    edition = {}
    for name, row in zip(expected, rows, strict=True):
        if row["rendered_path"] != f"output/manuscript/{name}":
            raise ValueError(f"Unexpected render path for {name}")
        _checked_bytes(source / name, row["source_sha256"])
        raw = _checked_bytes(rendered / name, row["rendered_sha256"])
        edition[name] = documentation_text(raw.decode("utf-8")).encode("utf-8")
    for name in ("config.yaml", "preamble.md", "references.bib"):
        edition[name] = (source / name).read_bytes()
        if edition[name] != (rendered / name).read_bytes():
            raise ValueError(f"Stale render input: {name}")
    if yaml.safe_load(edition["config.yaml"])["files"] != [*expected, "preamble.md"]:
        raise ValueError("The standalone file order must match the SDK render")
    return edition


def check_inventory(docs: Path, edition: dict[str, bytes]) -> None:
    """Never silently retain or remove an obsolete section."""
    extra = sorted(path.name for path in docs.glob("[0-9]*.md") if path.name not in edition)
    if extra:
        raise ValueError("Unexpected numbered sections: " + ", ".join(extra))


def publish_edition(root: Path, *, write: bool = False) -> list[str]:
    """Check or explicitly refresh resolved source files. Preserve unrelated guides."""
    edition = validated_sections(root)
    docs = root / "docs" / "manuscript"
    if docs.resolve() != docs or not docs.is_dir():
        raise ValueError("The documentation path must be a physical directory")
    check_inventory(docs, edition)
    figures = docs / "figures"
    if figures.resolve() != figures or not figures.is_dir():
        raise ValueError("The figure directory must be a physical directory")
    for name in _LOCAL_FIGURES:
        edition[f"figures/{name}"] = (root / "output" / "figures" / name).read_bytes()
    changed = []
    for name, body in edition.items():
        path = docs / name
        if path.is_symlink():
            raise ValueError(f"Refusing a symbolic link at {name}")
        if not path.exists() or path.read_bytes() != body:
            changed.append(name)
    if write:
        for name in changed:
            (docs / name).write_bytes(edition[name])
    return changed
