"""Tests for the bounded analogy theorem and its negative control."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_live_domain_profile_satisfies_local_boundary_theorem(analogy_boundary_api, domain_adapter_api) -> None:
    profile = domain_adapter_api.load_domain_profile(PROJECT_ROOT)
    assert analogy_boundary_api.analogy_boundary_theorem(profile)
    receipt = analogy_boundary_api.validate_analogy_boundary(profile)
    assert receipt["status"] == "pass"
    assert receipt["scope"] == "local source-owned analogy boundary"


def test_boundary_without_non_claims_cannot_pass(analogy_boundary_api, domain_adapter_api) -> None:
    profile = domain_adapter_api.load_domain_profile(PROJECT_ROOT)
    broken = replace(profile, analogy_boundary_non_claims=())
    assert not analogy_boundary_api.analogy_boundary_theorem(broken)
    with pytest.raises(ValueError, match="analogy boundary requires"):
        analogy_boundary_api.validate_analogy_boundary(broken)
