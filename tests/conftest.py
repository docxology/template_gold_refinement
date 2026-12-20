"""Pytest configuration for template_gold_refinement tests."""

from importlib import import_module
import os
import shutil
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

# Force headless backend for matplotlib in tests
os.environ.setdefault("MPLBACKEND", "Agg")

# Add src/ AND the repo root to path so the documented per-project pytest command
# works from a clean environment.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.join(ROOT, "src")
REPO_ROOT = os.path.abspath(os.path.join(ROOT, "..", "..", ".."))
for _path in (REPO_ROOT, SRC):
    if _path not in sys.path:
        sys.path.insert(0, _path)



@pytest.fixture(scope="session", params=("template_gold_refinement.", ""), ids=("package", "flat"))
def refinement_namespace(request):
    """Exercise the installed package APIs and the retained flat imports."""
    return request.param


@pytest.fixture(scope="session")
def analogy_boundary_api(refinement_namespace):
    return import_module(refinement_namespace + "analogy_boundary")


@pytest.fixture(scope="session")
def assay_api(refinement_namespace):
    return import_module(refinement_namespace + "assay")


@pytest.fixture(scope="session")
def coercion_api(refinement_namespace):
    return import_module(refinement_namespace + "coercion")


@pytest.fixture(scope="session")
def composition_api(refinement_namespace):
    return import_module(refinement_namespace + "composition")


@pytest.fixture(scope="session")
def config_api(refinement_namespace):
    return import_module(refinement_namespace + "config")


@pytest.fixture(scope="session")
def cover_visualization_api(refinement_namespace):
    return import_module(refinement_namespace + "cover_visualization")


@pytest.fixture(scope="session")
def dashboard_api(refinement_namespace):
    return import_module(refinement_namespace + "dashboard")


@pytest.fixture(scope="session")
def domain_adapter_api(refinement_namespace):
    return import_module(refinement_namespace + "domain_adapter")


@pytest.fixture(scope="session")
def evidence_api(refinement_namespace):
    return import_module(refinement_namespace + "evidence")


@pytest.fixture(scope="session")
def formalisms_api(refinement_namespace):
    return import_module(refinement_namespace + "formalisms")


@pytest.fixture(scope="session")
def integrity_api(refinement_namespace):
    return import_module(refinement_namespace + "integrity")


@pytest.fixture(scope="session")
def manuscript_variables_api(refinement_namespace):
    return import_module(refinement_namespace + "manuscript_variables")


@pytest.fixture(scope="session")
def parsing_api(refinement_namespace):
    return import_module(refinement_namespace + "parsing")


@pytest.fixture(scope="session")
def pipeline_policy_api(refinement_namespace):
    return import_module(refinement_namespace + "pipeline_policy")


@pytest.fixture(scope="session")
def purity_api(refinement_namespace):
    return import_module(refinement_namespace + "purity")


@pytest.fixture(scope="session")
def refinery_api(refinement_namespace):
    return import_module(refinement_namespace + "refinery")


@pytest.fixture(scope="session")
def security_assay_api(refinement_namespace):
    return import_module(refinement_namespace + "security_assay")


@pytest.fixture(scope="session")
def transmission_api(refinement_namespace):
    return import_module(refinement_namespace + "transmission")


@pytest.fixture(scope="session", autouse=True)
def _preserve_project_output(
    tmp_path_factory: pytest.TempPathFactory,
) -> Iterator[None]:
    """Restore real generated output after scripts exercise it in place."""
    output = Path(ROOT) / "output"
    snapshot = tmp_path_factory.mktemp("gold-refinement-output") / "output"
    existed = output.is_dir()
    if existed:
        shutil.copytree(output, snapshot, symlinks=True)

    yield

    if output.exists():
        shutil.rmtree(output)
    if existed:
        shutil.copytree(snapshot, output, symlinks=True)


@pytest.fixture(scope="session", autouse=True)
def _ensure_analysis_outputs_exist(_preserve_project_output: None) -> None:
    """Run the analysis script once before the suite so registry/dashboard
    outputs exist regardless of test-file collection order.

    ``test_registry_integrity.py`` (and ``test_dashboard.py``'s integrity
    checks) read generated artifacts under ``output/`` — ``figure_registry.json``,
    ``figure_quality_report.json``, ``dashboard.html`` — that are only produced
    by ``scripts/refinement_analysis.py``. Pytest's default alphabetical
    collection order runs ``test_registry_integrity.py`` *before*
    ``test_scripts_smoke.py`` (which is what actually invokes that script), so
    on a clean checkout — or right after the pipeline's "Clean Output
    Directories" stage wipes ``output/`` — those tests fail even though the
    underlying code is correct. Running the script once, session-scoped,
    before any test removes that ordering dependency.
    """
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "refinement_analysis.py")],
        capture_output=True,
        text=True,
        timeout=240,
        cwd=ROOT,
        env={**os.environ, "SOURCE_DATE_EPOCH": "1782345600"},
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout
