"""Tests for src.refinery — refinery pipeline stages."""

from __future__ import annotations

import pytest


class TestCanonicalStages:
    def test_five_stages(self, refinery_api):
        assert len(refinery_api.CANONICAL_STAGES) == 5

    def test_stage_names(self, refinery_api):
        names = [s.name for s in refinery_api.CANONICAL_STAGES]
        assert names == ["ore", "smelting", "assaying", "cupellation", "certification"]

    def test_adjacent_stages_are_continuous(self, refinery_api):
        for previous, current in zip(refinery_api.CANONICAL_STAGES[:-1], refinery_api.CANONICAL_STAGES[1:], strict=True):
            assert current.input_purity == previous.output_purity


class TestReverseAssay:
    def test_target_returns_shortest_ordered_prefix(self, refinery_api):
        selected = refinery_api.stages_to_target(0.90)
        assert [stage.name for stage in selected] == ["ore", "smelting", "assaying"]

    def test_target_at_initial_state_requires_no_stage(self, refinery_api):
        assert refinery_api.stages_to_target(0.10) == ()

    def test_target_above_maximum_is_rejected(self, refinery_api):
        with pytest.raises(ValueError, match="exceeds refinery maximum"):
            refinery_api.stages_to_target(1.0)

    def test_invalid_target_is_rejected(self, refinery_api):
        with pytest.raises(ValueError, match=r"must be in \[0, 1\]"):
            refinery_api.stages_to_target(-0.1)

    def test_discontinuous_pipeline_is_rejected(self, refinery_api):
        broken = list(refinery_api.CANONICAL_STAGES)
        broken[1] = refinery_api.RefinementStage(
            name=broken[1].name,
            metallurgical_operation=broken[1].metallurgical_operation,
            manuscript_operation=broken[1].manuscript_operation,
            input_purity=0.40,
            output_purity=broken[1].output_purity,
            order=broken[1].order,
        )
        with pytest.raises(ValueError, match="Stage continuity mismatch"):
            refinery_api.run_refinery(broken)

    def test_stage_orders(self, refinery_api):
        for i, stage in enumerate(refinery_api.CANONICAL_STAGES):
            assert stage.order == i + 1

    def test_monotone_purity(self, refinery_api):
        purities = [refinery_api.CANONICAL_STAGES[0].input_purity] + [s.output_purity for s in refinery_api.CANONICAL_STAGES]
        for i in range(1, len(purities)):
            assert purities[i] > purities[i - 1]

    def test_final_stage_is_nine_nines(self, purity_api, refinery_api):
        assert refinery_api.CANONICAL_STAGES[-1].output_purity == purity_api.NINE_NINES_PURITY

    def test_first_stage_input_is_low(self, refinery_api):
        assert refinery_api.CANONICAL_STAGES[0].input_purity == 0.10

    def test_stage_input_matches_previous_output(self, refinery_api):
        for i in range(1, len(refinery_api.CANONICAL_STAGES)):
            assert refinery_api.CANONICAL_STAGES[i].input_purity == refinery_api.CANONICAL_STAGES[i - 1].output_purity


class TestRunRefinery:
    def test_result_has_correct_stages(self, refinery_api):
        result = refinery_api.run_refinery()
        assert result.stage_count == 5
        assert len(result.stages) == 5

    def test_final_purity(self, purity_api, refinery_api):
        result = refinery_api.run_refinery()
        assert result.final_purity == purity_api.NINE_NINES_PURITY

    def test_final_karat(self, refinery_api):
        result = refinery_api.run_refinery()
        assert result.final_karat.karat == 24
        assert "nine-nines" in result.final_karat.label

    def test_total_purity_gain(self, purity_api, refinery_api):
        result = refinery_api.run_refinery()
        assert pytest.approx(result.total_purity_gain, abs=1e-10) == purity_api.NINE_NINES_PURITY - 0.10

    def test_is_nine_nines_certified(self, refinery_api):
        result = refinery_api.run_refinery()
        assert result.is_nine_nines_certified is True

    def test_stage_labels(self, refinery_api):
        result = refinery_api.run_refinery()
        labels = result.stage_labels
        assert len(labels) == 5
        assert "ore" in labels[0]
        assert "certification" in labels[4]

    def test_purity_sequence(self, purity_api, refinery_api):
        result = refinery_api.run_refinery()
        seq = result.purity_sequence
        assert len(seq) == 6  # input to first + output of each
        assert seq[0] == 0.10
        assert seq[-1] == purity_api.NINE_NINES_PURITY

    def test_purity_sequence_empty_stages(self, purity_api, refinery_api):
        """RefineryResult with empty stages tuple returns empty purity_sequence."""

        result = refinery_api.RefineryResult(
            stages=(),
            final_purity=0.999999999,
            final_karat=purity_api.karat_for_purity(0.999999999),
            total_purity_gain=0.9,
        )
        assert result.purity_sequence == ()

    def test_empty_pipeline_raises(self, refinery_api):
        with pytest.raises(ValueError, match="at least one stage"):
            refinery_api.run_refinery(stages=())

    def test_non_monotone_pipeline_raises(self, refinery_api):
        bad_stages = (
            refinery_api.RefinementStage(
                name="a",
                metallurgical_operation="op",
                manuscript_operation="mop",
                input_purity=0.5,
                output_purity=0.3,
                order=1,
            ),
            refinery_api.RefinementStage(
                name="b",
                metallurgical_operation="op",
                manuscript_operation="mop",
                input_purity=0.3,
                output_purity=0.9,
                order=2,
            ),
        )
        with pytest.raises(ValueError, match="must increase monotonically"):
            refinery_api.run_refinery(stages=bad_stages)

    def test_wrong_order_raises(self, refinery_api):
        bad_stages = (
            refinery_api.RefinementStage(
                name="a",
                metallurgical_operation="op",
                manuscript_operation="mop",
                input_purity=0.1,
                output_purity=0.5,
                order=2,
            ),
        )
        with pytest.raises(ValueError, match="Stage order mismatch"):
            refinery_api.run_refinery(stages=bad_stages)


class TestRefinementStage:
    def test_karat_grade(self, refinery_api):
        stage = refinery_api.CANONICAL_STAGES[0]
        assert stage.karat_grade.karat == 9

    def test_purity_gain(self, refinery_api):
        stage = refinery_api.CANONICAL_STAGES[0]
        assert pytest.approx(stage.purity_gain, abs=1e-6) == 0.375 - 0.10

    def test_label_format(self, refinery_api):
        stage = refinery_api.CANONICAL_STAGES[0]
        assert stage.label.startswith("1. ore")


class TestStageLookup:
    def test_by_name_ore(self, refinery_api):
        stage = refinery_api.stage_by_name("ore")
        assert stage.order == 1

    def test_by_name_case_insensitive(self, refinery_api):
        stage = refinery_api.stage_by_name("Cupellation")
        assert stage.order == 4

    def test_by_name_not_found(self, refinery_api):
        with pytest.raises(KeyError, match="No refinement stage named"):
            refinery_api.stage_by_name("nonexistent")

    def test_by_order_1(self, refinery_api):
        stage = refinery_api.stage_by_order(1)
        assert stage.name == "ore"

    def test_by_order_5(self, refinery_api):
        stage = refinery_api.stage_by_order(5)
        assert stage.name == "certification"

    def test_by_order_not_found(self, refinery_api):
        with pytest.raises(KeyError, match="No refinement stage with order"):
            refinery_api.stage_by_order(99)
