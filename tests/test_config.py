"""Tests for src.config — mega-madlib config schema and validation."""

from __future__ import annotations

import pytest
import yaml
from pathlib import Path

from infrastructure.core.project_paths import resolve_source_manuscript_dir


class TestSlotSpec:
    def test_valid_slot(self, config_api):
        slot = config_api.SlotSpec(name="TEST", category="metallurgical_terms", count=2, section="methodology")
        assert slot.name == "TEST"
        assert slot.count == 2

    def test_empty_name_raises(self, config_api):
        with pytest.raises(ValueError, match="name must not be empty"):
            config_api.SlotSpec(name="", category="metallurgical_terms")

    def test_empty_category_raises(self, config_api):
        with pytest.raises(ValueError, match="category must not be empty"):
            config_api.SlotSpec(name="TEST", category="")

    def test_zero_count_raises(self, config_api):
        with pytest.raises(ValueError, match="count must be >= 1"):
            config_api.SlotSpec(name="TEST", category="metallurgical_terms", count=0)

    def test_invalid_section_raises(self, config_api):
        with pytest.raises(ValueError, match="section must be one of"):
            config_api.SlotSpec(name="TEST", category="metallurgical_terms", section="invalid")

    def test_default_section(self, config_api):
        slot = config_api.SlotSpec(name="TEST", category="metallurgical_terms")
        assert slot.section == "methodology"
        assert slot.count == 1


class TestLoadConfig:
    def test_load_from_project_config(self, config_api):
        project_root = Path(__file__).resolve().parent.parent
        cfg = config_api.load_gold_refinement_config(project_root)
        assert cfg.seed == 431
        assert cfg.composition_depth == "deep"
        assert "metallurgical_terms" in cfg.lexicon
        assert len(cfg.slots) > 0
        assert cfg.reverse_assay_target == pytest.approx(0.9167)
        assert cfg.reverse_assay_report_path == "output/reports/reverse_assay.json"
        assert "claim_support" in cfg.purity_vector_dimensions

    def test_project_configured_rows_survive_parsing(self, config_api):
        project_root = Path(__file__).resolve().parent.parent
        config_path = resolve_source_manuscript_dir(project_root) / "config.yaml"
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))["gold_refinement"]
        cfg = config_api.load_gold_refinement_config(project_root)
        for field in (
            "design_principles",
            "quality_probes",
            "failure_modes",
            "authoring_obligations",
            "contribution_claims",
            "pipeline_phases",
            "audit_rules",
            "security_assay",
        ):
            assert getattr(cfg, field) == raw[field]

    def test_infrastructure_loader_accepts_gold_refinement_extension(self, config_api, caplog):
        from infrastructure.core.config.loader import load_config
        from infrastructure.core.config.schema import register_project_schema_extension

        register_project_schema_extension("template_gold_refinement", config_api.PROJECT_SCHEMA_EXTENSION)
        project_root = Path(__file__).resolve().parent.parent
        config_path = resolve_source_manuscript_dir(project_root) / "config.yaml"
        with caplog.at_level("WARNING"):
            loaded = load_config(config_path, project_name="template_gold_refinement")
        assert loaded is not None
        assert not any("Unknown config key 'gold_refinement'" in record.message for record in caplog.records)

    def test_src_config_does_not_import_infrastructure(self, config_api):
        source = (Path(__file__).resolve().parent.parent / "src" / "template_gold_refinement" / "config.py").read_text(
            encoding="utf-8"
        )
        assert "from infrastructure." not in source
        assert "import infrastructure." not in source
        assert config_api.PROJECT_SCHEMA_EXTENSION == {"gold_refinement": dict}

    def test_load_from_missing_file_returns_defaults(self, config_api, tmp_path):
        cfg = config_api.load_gold_refinement_config(tmp_path)
        assert cfg.seed == 431
        assert cfg.composition_depth == "deep"
        assert len(cfg.lexicon) > 0
        assert len(cfg.slots) > 0

    def test_load_from_empty_yaml_returns_defaults(self, config_api, tmp_path):
        config_dir = tmp_path / "docs" / "manuscript"
        config_dir.mkdir(parents=True)
        (config_dir / "config.yaml").write_text("paper:\n  title: Test\n", encoding="utf-8")
        cfg = config_api.load_gold_refinement_config(tmp_path)
        assert cfg.seed == 431
        assert len(cfg.lexicon) > 0

    def test_load_with_custom_config(self, config_api, tmp_path):
        config_dir = tmp_path / "docs" / "manuscript"
        config_dir.mkdir(parents=True)
        (config_dir / "config.yaml").write_text(
            yaml.dump(
                {
                    "gold_refinement": {
                        "seed": 999,
                        "composition_depth": "standard",
                        "lexicon": {
                            "metallurgical_terms": ["a", "b", "c"],
                            "manuscript_terms": ["d", "e"],
                            "purity_adjectives": ["f", "g"],
                            "refinement_verbs": ["h", "i"],
                        },
                        "slots": [
                            {"name": "TEST_SLOT", "category": "metallurgical_terms", "count": 1, "section": "results"},
                        ],
                    }
                }
            ),
            encoding="utf-8",
        )
        cfg = config_api.load_gold_refinement_config(tmp_path)
        assert cfg.seed == 999
        assert cfg.composition_depth == "standard"
        assert len(cfg.slots) == 1
        assert cfg.slots[0].name == "TEST_SLOT"

    def test_invalid_composition_depth_raises(self, config_api, tmp_path):
        config_dir = tmp_path / "docs" / "manuscript"
        config_dir.mkdir(parents=True)
        (config_dir / "config.yaml").write_text(
            yaml.dump(
                {
                    "gold_refinement": {
                        "composition_depth": "invalid",
                        "lexicon": {
                            "metallurgical_terms": ["a"],
                            "manuscript_terms": ["b"],
                            "purity_adjectives": ["c"],
                            "refinement_verbs": ["d"],
                        },
                    }
                }
            ),
            encoding="utf-8",
        )
        with pytest.raises(config_api.GoldRefinementConfigError, match="composition_depth"):
            config_api.load_gold_refinement_config(tmp_path)

    def test_missing_required_lexicon_raises(self, config_api, tmp_path):
        config_dir = tmp_path / "docs" / "manuscript"
        config_dir.mkdir(parents=True)
        (config_dir / "config.yaml").write_text(
            yaml.dump(
                {
                    "gold_refinement": {
                        "lexicon": {
                            "metallurgical_terms": ["a"],
                            # missing required categories
                        },
                    }
                }
            ),
            encoding="utf-8",
        )
        with pytest.raises(config_api.GoldRefinementConfigError, match="manuscript_terms"):
            config_api.load_gold_refinement_config(tmp_path)

    def test_empty_lexicon_category_raises(self, config_api, tmp_path):
        config_dir = tmp_path / "docs" / "manuscript"
        config_dir.mkdir(parents=True)
        (config_dir / "config.yaml").write_text(
            yaml.dump(
                {
                    "gold_refinement": {
                        "lexicon": {
                            "metallurgical_terms": [],
                            "manuscript_terms": ["b"],
                            "purity_adjectives": ["c"],
                            "refinement_verbs": ["d"],
                        },
                    }
                }
            ),
            encoding="utf-8",
        )
        with pytest.raises(config_api.GoldRefinementConfigError, match="metallurgical_terms"):
            config_api.load_gold_refinement_config(tmp_path)

    def test_slot_category_not_in_lexicon_raises(self, config_api, tmp_path):
        config_dir = tmp_path / "docs" / "manuscript"
        config_dir.mkdir(parents=True)
        (config_dir / "config.yaml").write_text(
            yaml.dump(
                {
                    "gold_refinement": {
                        "lexicon": {
                            "metallurgical_terms": ["a"],
                            "manuscript_terms": ["b"],
                            "purity_adjectives": ["c"],
                            "refinement_verbs": ["d"],
                        },
                        "slots": [
                            {"name": "S", "category": "nonexistent", "count": 1},
                        ],
                    }
                }
            ),
            encoding="utf-8",
        )
        with pytest.raises(config_api.GoldRefinementConfigError, match="nonexistent"):
            config_api.load_gold_refinement_config(tmp_path)

    def test_optional_lexicon_category_allowed(self, config_api, tmp_path):
        config_dir = tmp_path / "docs" / "manuscript"
        config_dir.mkdir(parents=True)
        (config_dir / "config.yaml").write_text(
            yaml.dump(
                {
                    "gold_refinement": {
                        "lexicon": {
                            "metallurgical_terms": ["a"],
                            "manuscript_terms": ["b"],
                            "purity_adjectives": ["c"],
                            "refinement_verbs": ["d"],
                            "custom_category": ["e", "f"],
                        },
                    }
                }
            ),
            encoding="utf-8",
        )
        cfg = config_api.load_gold_refinement_config(tmp_path)
        assert "custom_category" in cfg.lexicon
        assert cfg.lexicon["custom_category"] == ("e", "f")


class TestConfigProperties:
    def test_enabled_sections(self, config_api, tmp_path):
        cfg = config_api.load_gold_refinement_config(tmp_path)
        # All sections enabled by default
        assert "abstract" in cfg.enabled_sections
        assert len(cfg.enabled_sections) == len(config_api.SECTION_KEYS)

    def test_disabled_sections(self, config_api, tmp_path):
        config_dir = tmp_path / "docs" / "manuscript"
        config_dir.mkdir(parents=True)
        (config_dir / "config.yaml").write_text(
            yaml.dump(
                {
                    "gold_refinement": {
                        "section_conditions": {"abstract": False},
                        "lexicon": {
                            "metallurgical_terms": ["a"],
                            "manuscript_terms": ["b"],
                            "purity_adjectives": ["c"],
                            "refinement_verbs": ["d"],
                        },
                    }
                }
            ),
            encoding="utf-8",
        )
        cfg = config_api.load_gold_refinement_config(tmp_path)
        assert "abstract" in cfg.disabled_sections
        assert "abstract" not in cfg.enabled_sections

    def test_total_token_count(self, config_api, tmp_path):
        cfg = config_api.load_gold_refinement_config(tmp_path)
        expected = sum(s.count for s in cfg.slots)
        assert cfg.total_token_count == expected


class TestConstants:
    def test_required_lexicon_categories(self, config_api):
        assert "metallurgical_terms" in config_api.REQUIRED_LEXICON_CATEGORIES
        assert "manuscript_terms" in config_api.REQUIRED_LEXICON_CATEGORIES
        assert "purity_adjectives" in config_api.REQUIRED_LEXICON_CATEGORIES
        assert "refinement_verbs" in config_api.REQUIRED_LEXICON_CATEGORIES

    def test_section_keys(self, config_api):
        assert "abstract" in config_api.SECTION_KEYS
        assert "scope" in config_api.SECTION_KEYS

    def test_composition_depths(self, config_api):
        assert "deep" in config_api.COMPOSITION_DEPTHS
        assert "standard" in config_api.COMPOSITION_DEPTHS
        assert "compact" in config_api.COMPOSITION_DEPTHS

    def test_default_section_titles(self, config_api):
        assert config_api.DEFAULT_SECTION_TITLES["abstract"] == "Abstract"

    def test_schema_fields_include_security_assay(self, config_api):
        assert "security_assay" in config_api.GOLD_REFINEMENT_SCHEMA_FIELDS

    def test_project_lexicon_terms_are_unique(self, config_api):
        project_root = Path(__file__).resolve().parent.parent
        cfg = config_api.load_gold_refinement_config(project_root)
        for category, terms in cfg.lexicon.items():
            assert len(terms) == len(set(terms)), f"{category} contains duplicate terms: {terms}"


class TestConfigBranchEdgeCases:
    """Cover remaining branch misses in _parse_config."""

    def _make_cfg_yaml(self, tmp_path: Path, extra: dict) -> Path:
        config_dir = tmp_path / "docs" / "manuscript"
        config_dir.mkdir(parents=True, exist_ok=True)
        base = {
            "gold_refinement": {
                "lexicon": {
                    "metallurgical_terms": ["a"],
                    "manuscript_terms": ["b"],
                    "purity_adjectives": ["c"],
                    "refinement_verbs": ["d"],
                },
            }
        }
        base["gold_refinement"].update(extra)
        import yaml

        (config_dir / "config.yaml").write_text(yaml.dump(base), encoding="utf-8")
        return tmp_path

    def test_optional_lexicon_empty_list_ignored(self, config_api, tmp_path):
        """Optional lexicon category with empty list is silently ignored (branch 279→276)."""
        cfg_dir = tmp_path / "docs" / "manuscript"
        cfg_dir.mkdir(parents=True)
        import yaml

        (cfg_dir / "config.yaml").write_text(
            yaml.dump(
                {
                    "gold_refinement": {
                        "lexicon": {
                            "metallurgical_terms": ["a"],
                            "manuscript_terms": ["b"],
                            "purity_adjectives": ["c"],
                            "refinement_verbs": ["d"],
                            "empty_optional": [],
                        }
                    }
                }
            ),
            encoding="utf-8",
        )
        cfg = config_api.load_gold_refinement_config(tmp_path)
        # empty optional category should not be in lexicon
        assert "empty_optional" not in cfg.lexicon

    def test_slot_not_a_dict_raises(self, config_api, tmp_path):
        """Slot entry that is not a dict raises GoldRefinementConfigError (line 286)."""
        root = self._make_cfg_yaml(tmp_path, {"slots": ["not_a_dict"]})
        with pytest.raises(config_api.GoldRefinementConfigError, match="slot must be a mapping"):
            config_api.load_gold_refinement_config(root)

    def test_section_conditions_non_dict_ignored(self, config_api, tmp_path):
        """section_conditions as a non-dict is silently ignored (branch 304→309)."""
        root = self._make_cfg_yaml(tmp_path, {"section_conditions": "not_a_dict"})
        cfg = config_api.load_gold_refinement_config(root)
        # All sections remain enabled (default)
        assert len(cfg.enabled_sections) == len(config_api.SECTION_KEYS)

    def test_section_titles_non_dict_ignored(self, config_api, tmp_path):
        """section_titles as a non-dict is silently ignored (branch 311→316)."""
        root = self._make_cfg_yaml(tmp_path, {"section_titles": "not_a_dict"})
        cfg = config_api.load_gold_refinement_config(root)
        assert cfg.section_titles["abstract"] == "Abstract"

    def test_narrative_moves_non_dict_ignored(self, config_api, tmp_path):
        """narrative_moves as a non-dict is silently ignored (branch 318→323)."""
        root = self._make_cfg_yaml(tmp_path, {"narrative_moves": "not_a_dict"})
        cfg = config_api.load_gold_refinement_config(root)
        # Should fall back to defaults
        assert "abstract" in cfg.narrative_moves

    def test_section_conditions_unknown_key_ignored(self, config_api, tmp_path):
        """Unknown key in section_conditions is ignored (branch 306→305)."""
        root = self._make_cfg_yaml(tmp_path, {"section_conditions": {"unknown_section": False}})
        cfg = config_api.load_gold_refinement_config(root)
        # All known sections remain enabled
        assert len(cfg.enabled_sections) == len(config_api.SECTION_KEYS)

    def test_narrative_moves_non_list_value_ignored(self, config_api, tmp_path):
        """narrative_moves with non-list value is ignored (branch 320→319)."""
        root = self._make_cfg_yaml(tmp_path, {"narrative_moves": {"abstract": "not_a_list"}})
        cfg = config_api.load_gold_refinement_config(root)
        # Default moves retained for abstract
        assert len(cfg.narrative_moves["abstract"]) > 0

    def test_section_titles_unknown_key_ignored(self, config_api, tmp_path):
        """Unknown key in section_titles is ignored (branch 313→312)."""
        root = self._make_cfg_yaml(tmp_path, {"section_titles": {"unknown_section": "Title"}})
        cfg = config_api.load_gold_refinement_config(root)
        assert "abstract" in cfg.section_titles

    def test_incomplete_security_assay_row_raises(self, config_api, tmp_path):
        root = self._make_cfg_yaml(
            tmp_path,
            {
                "security_assay": [
                    {
                        "threat": "implicit trust",
                        "standard": "NIST SP 800-207",
                        "evidence_surface": "output/reports/evidence_registry.json",
                        "validator": "evidence gate",
                    }
                ]
            },
        )
        with pytest.raises(config_api.GoldRefinementConfigError, match="security_assay\\[1\\].*claim_boundary"):
            config_api.load_gold_refinement_config(root)

    def test_incomplete_existing_config_row_raises(self, config_api, tmp_path):
        root = self._make_cfg_yaml(
            tmp_path,
            {
                "quality_probes": [
                    {
                        "name": "probe",
                        "question": "question",
                        "passing_signal": "signal",
                    }
                ]
            },
        )
        with pytest.raises(config_api.GoldRefinementConfigError, match="quality_probes\\[1\\].*artifact"):
            config_api.load_gold_refinement_config(root)

    def test_config_row_must_be_mapping(self, config_api, tmp_path):
        root = self._make_cfg_yaml(tmp_path, {"audit_rules": ["not_a_mapping"]})
        with pytest.raises(config_api.GoldRefinementConfigError, match="audit_rules\\[1\\] must be a mapping"):
            config_api.load_gold_refinement_config(root)

    def test_reverse_assay_path_traversal_is_rejected(self, config_api, tmp_path):
        root = self._make_cfg_yaml(
            tmp_path,
            {"reverse_assay": {"target_purity": 0.9, "report_path": "../escape.json"}},
        )
        with pytest.raises(config_api.GoldRefinementConfigError, match="relative .json path"):
            config_api.load_gold_refinement_config(root)

    def test_unknown_purity_vector_dimension_is_rejected(self, config_api, tmp_path):
        root = self._make_cfg_yaml(
            tmp_path,
            {"purity_vector": {"dimensions": ["claim_support", "invented_dimension"]}},
        )
        with pytest.raises(config_api.GoldRefinementConfigError, match="unknown purity-vector"):
            config_api.load_gold_refinement_config(root)


def test_packaged_config_supports_root_manuscript_layout(tmp_path):
    """Keep the monorepo layout covered independently of the flat compatibility imports."""
    from template_gold_refinement.config import load_gold_refinement_config

    manuscript = tmp_path / "manuscript"
    manuscript.mkdir()
    source = resolve_source_manuscript_dir(Path(__file__).resolve().parents[1]) / "config.yaml"
    valid = yaml.safe_load(source.read_text(encoding="utf-8"))
    valid["gold_refinement"]["seed"] = 654
    (manuscript / "config.yaml").write_text(yaml.safe_dump(valid), encoding="utf-8")
    assert load_gold_refinement_config(tmp_path).seed == 654
