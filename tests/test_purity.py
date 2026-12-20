"""Tests for src.purity — karat grading and purity computation."""

from __future__ import annotations

import pytest


class TestPurityVector:
    def test_preserves_independent_dimensions(self, purity_api):
        vector = purity_api.PurityVector(1.0, 0.75, 1.0, 0.9)
        assert vector.weakest_dimension == ("claim_support", 0.75)
        assert not vector.all_complete
        assert vector.as_dict()["figure_quality"] == 0.9

    def test_all_complete(self, purity_api):
        assert purity_api.PurityVector(1.0, 1.0, 1.0, 1.0).all_complete

    def test_rejects_out_of_bounds_dimension(self, purity_api):
        with pytest.raises(ValueError, match=r"must be in \[0, 1\]"):
            purity_api.PurityVector(1.0, 1.1, 1.0, 1.0)

    def test_selects_configured_dimensions_without_aggregation(self, purity_api):
        vector = purity_api.PurityVector(1.0, 0.75, 1.0, 0.9)
        assert vector.select(("claim_support", "figure_quality")) == {
            "claim_support": 0.75,
            "figure_quality": 0.9,
        }
        assert not vector.selected_complete(("claim_support",))
        assert vector.selected_complete(purity_api.PURITY_VECTOR_DIMENSIONS[:1])

    def test_select_rejects_unknown_or_duplicate_dimension(self, purity_api):
        vector = purity_api.PurityVector(1.0, 1.0, 1.0, 1.0)
        with pytest.raises(ValueError, match="unknown purity-vector"):
            vector.select(("not_a_dimension",))
        with pytest.raises(ValueError, match="must be unique"):
            vector.select(("claim_support", "claim_support"))


class TestKaratForPurity:
    def test_below_9k(self, purity_api):
        grade = purity_api.karat_for_purity(0.10)
        assert grade.karat == 0
        assert "below 9K" in grade.label

    def test_9k(self, purity_api):
        grade = purity_api.karat_for_purity(0.375)
        assert grade.karat == 9

    def test_18k(self, purity_api):
        grade = purity_api.karat_for_purity(0.75)
        assert grade.karat == 18

    def test_22k(self, purity_api):
        grade = purity_api.karat_for_purity(0.9167)
        assert grade.karat == 22

    def test_24k(self, purity_api):
        grade = purity_api.karat_for_purity(0.999)
        assert grade.karat == 24

    def test_nine_nines(self, purity_api):
        grade = purity_api.karat_for_purity(purity_api.NINE_NINES_PURITY)
        assert grade.karat == 24
        assert "nine-nines" in grade.label

    def test_between_grades_rounds_down(self, purity_api):
        # 0.60 is above 14K (0.585) but below 18K (0.750)
        grade = purity_api.karat_for_purity(0.60)
        assert grade.karat == 14

    def test_invalid_purity_negative(self, purity_api):
        with pytest.raises(ValueError, match="purity must be in"):
            purity_api.karat_for_purity(-0.1)

    def test_invalid_purity_above_one(self, purity_api):
        with pytest.raises(ValueError, match="purity must be in"):
            purity_api.karat_for_purity(1.5)

    def test_zero_purity(self, purity_api):
        grade = purity_api.karat_for_purity(0.0)
        assert grade.karat == 0


class TestPurityToNines:
    def test_zero(self, purity_api):
        assert purity_api.purity_to_nines(0.0) == 0

    def test_one_nine(self, purity_api):
        assert purity_api.purity_to_nines(0.9) == 1

    def test_two_nines(self, purity_api):
        assert purity_api.purity_to_nines(0.99) == 2

    def test_three_nines(self, purity_api):
        assert purity_api.purity_to_nines(0.999) == 3

    def test_nine_nines(self, purity_api):
        assert purity_api.purity_to_nines(purity_api.NINE_NINES_PURITY) == 9


class TestFormatPurity:
    def test_low_purity(self, purity_api):
        result = purity_api.format_purity(0.375)
        assert "37.50%" in result

    def test_mid_purity(self, purity_api):
        result = purity_api.format_purity(0.75)
        assert "75.00%" in result

    def test_high_purity(self, purity_api):
        result = purity_api.format_purity(0.999)
        assert "99.900%" in result

    def test_nine_nines(self, purity_api):
        result = purity_api.format_purity(purity_api.NINE_NINES_PURITY)
        assert "nine-nines" in result


class TestAssertMonotoneIncrease:
    def test_strictly_increasing(self, purity_api):
        assert purity_api.assert_monotone_increase([0.1, 0.3, 0.5, 0.9]) is True

    def test_single_element(self, purity_api):
        assert purity_api.assert_monotone_increase([0.5]) is True

    def test_empty(self, purity_api):
        assert purity_api.assert_monotone_increase([]) is True

    def test_not_increasing(self, purity_api):
        with pytest.raises(ValueError, match="must increase monotonically"):
            purity_api.assert_monotone_increase([0.5, 0.3])

    def test_equal_not_allowed(self, purity_api):
        with pytest.raises(ValueError, match="must increase monotonically"):
            purity_api.assert_monotone_increase([0.5, 0.5])


class TestKaratGrade:
    def test_percentage_property(self, purity_api):
        grade = purity_api.KaratGrade(karat=18, purity=0.75, label="18K")
        assert grade.percentage == 75.0

    def test_nines_property(self, purity_api):
        grade = purity_api.KaratGrade(karat=24, purity=0.999, label="24K")
        assert grade.nines == 3

    def test_nines_property_nine_nines(self, purity_api):
        """KaratGrade.nines at nine-nines purity should count many 9s (loop exhausted without break)."""
        grade = purity_api.KaratGrade(karat=24, purity=purity_api.NINE_NINES_PURITY, label="24K (nine-nines certified)")
        # At 99.9999999% the leading digit pattern has many 9s
        assert grade.nines >= 9

    def test_nines_property_low_purity(self, purity_api):
        """KaratGrade.nines at low purity (e.g. 37.5%) is 0."""
        grade = purity_api.KaratGrade(karat=9, purity=0.375, label="9K")
        assert grade.nines == 0


class TestKaratGradesConstant:
    def test_all_standard_grades_present(self, purity_api):
        expected = {9, 10, 12, 14, 18, 20, 22, 23, 24}
        assert set(purity_api.KARAT_GRADES.keys()) == expected

    def test_24k_is_999(self, purity_api):
        assert purity_api.KARAT_GRADES[24] == 0.999

    def test_9k_is_375(self, purity_api):
        assert purity_api.KARAT_GRADES[9] == 0.375
