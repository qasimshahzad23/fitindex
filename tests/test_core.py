"""Unit tests for FitIndex core logic."""
import csv
import os
import tempfile
import unittest

from app.core import (
    compute_bmi,
    categorize,
    evaluate,
    healthy_range,
    ideal_weight,
    bmi_difference,
    cm_to_m,
    lb_to_kg,
    ft_in_to_m,
    parse_input,
    validate_weight,
    validate_height,
    format_bmi,
    format_weight,
    format_timestamp,
    save_entry,
    load_history,
    clear_history,
    export_result,
    export_history,
)


class TestBmiComputation(unittest.TestCase):
    """Core BMI formula and input validation."""

    def test_normal_bmi(self):
        bmi = compute_bmi(70, 1.75)
        self.assertAlmostEqual(bmi, 22.857, places=3)

    def test_round_value(self):
        bmi = compute_bmi(50, 1.60)
        self.assertAlmostEqual(bmi, 19.531, places=3)

    def test_zero_weight_raises(self):
        with self.assertRaises(ValueError):
            compute_bmi(0, 1.70)

    def test_negative_height_raises(self):
        with self.assertRaises(ValueError):
            compute_bmi(70, -1.70)

    def test_weight_too_low_raises(self):
        with self.assertRaises(ValueError):
            compute_bmi(5.0, 1.70)

    def test_weight_too_high_raises(self):
        with self.assertRaises(ValueError):
            compute_bmi(600.0, 1.70)

    def test_height_too_low_raises(self):
        with self.assertRaises(ValueError):
            compute_bmi(70, 0.3)

    def test_height_too_high_raises(self):
        with self.assertRaises(ValueError):
            compute_bmi(70, 4.0)

    def test_string_weight_raises_type_error(self):
        with self.assertRaises(TypeError):
            compute_bmi("70", 1.75)

    def test_string_height_raises_type_error(self):
        with self.assertRaises(TypeError):
            compute_bmi(70, "1.75")


class TestCategorize(unittest.TestCase):
    """WHO category boundaries."""

    def test_underweight(self):
        self.assertEqual(categorize(17.0), ("Underweight", "under"))

    def test_normal(self):
        self.assertEqual(categorize(22.0), ("Normal", "normal"))

    def test_overweight(self):
        self.assertEqual(categorize(27.0), ("Overweight", "over"))

    def test_obese(self):
        self.assertEqual(categorize(35.0), ("Obese", "obese"))

    def test_boundary_18_5(self):
        self.assertEqual(categorize(18.5), ("Normal", "normal"))

    def test_boundary_25(self):
        self.assertEqual(categorize(25.0), ("Overweight", "over"))

    def test_boundary_30(self):
        self.assertEqual(categorize(30.0), ("Obese", "obese"))

    def test_just_below_18_5(self):
        self.assertEqual(categorize(18.49), ("Underweight", "under"))

    def test_just_above_30(self):
        self.assertEqual(categorize(30.01), ("Obese", "obese"))


class TestEvaluate(unittest.TestCase):
    """End-to-end evaluate function."""

    def test_returns_bmi_result(self):
        r = evaluate(70, 1.75)
        self.assertAlmostEqual(r.bmi, 22.9, places=1)
        self.assertEqual(r.category, "Normal")
        self.assertEqual(r.key, "normal")

    def test_underweight_result(self):
        r = evaluate(45, 1.70)
        self.assertEqual(r.key, "under")

    def test_obese_result(self):
        r = evaluate(120, 1.70)
        self.assertEqual(r.key, "obese")


class TestHealthyRange(unittest.TestCase):
    """Healthy weight range for a given height."""

    def test_range_for_175m(self):
        lo, hi = healthy_range(1.75)
        self.assertAlmostEqual(lo, 56.656, places=2)
        self.assertAlmostEqual(hi, 76.562, places=2)

    def test_range_order(self):
        lo, hi = healthy_range(1.60)
        self.assertLess(lo, hi)


class TestIdealWeight(unittest.TestCase):
    """Ideal weight = midpoint of healthy range."""

    def test_midpoint(self):
        iw = ideal_weight(1.75)
        lo, hi = healthy_range(1.75)
        self.assertAlmostEqual(iw, (lo + hi) / 2.0)

    def test_ideal_for_175m(self):
        iw = ideal_weight(1.75)
        self.assertAlmostEqual(iw, 66.609, places=2)


class TestBmiDifference(unittest.TestCase):
    """Distance from normal range."""

    def test_below_normal(self):
        self.assertAlmostEqual(bmi_difference(17.0), -1.5)

    def test_above_normal(self):
        self.assertAlmostEqual(bmi_difference(27.0), 2.0)

    def test_inside_normal(self):
        self.assertAlmostEqual(bmi_difference(22.0), 0.0)

    def test_at_lower_boundary(self):
        self.assertAlmostEqual(bmi_difference(18.5), 0.0)

    def test_at_upper_boundary(self):
        self.assertAlmostEqual(bmi_difference(25.0), 0.0)


class TestConversions(unittest.TestCase):
    """Unit conversion functions."""

    def test_cm_to_m(self):
        self.assertAlmostEqual(cm_to_m(175), 1.75)

    def test_lb_to_kg(self):
        self.assertAlmostEqual(lb_to_kg(154), 69.853, places=2)

    def test_ft_in_to_m(self):
        self.assertAlmostEqual(ft_in_to_m(5, 9), 1.7526, places=4)

    def test_ft_only(self):
        self.assertAlmostEqual(ft_in_to_m(6), 1.8288, places=4)


class TestParseInput(unittest.TestCase):
    """String-to-float parsing with error handling."""

    def test_valid_string(self):
        self.assertAlmostEqual(parse_input("70.5", "weight"), 70.5)

    def test_valid_int_string(self):
        self.assertAlmostEqual(parse_input("70", "weight"), 70.0)

    def test_valid_with_spaces(self):
        self.assertAlmostEqual(parse_input("  1.75  ", "height"), 1.75)

    def test_empty_string(self):
        with self.assertRaises(ValueError) as ctx:
            parse_input("", "weight")
        self.assertIn("weight is required", str(ctx.exception))

    def test_whitespace_only(self):
        with self.assertRaises(ValueError):
            parse_input("   ", "height")

    def test_non_numeric(self):
        with self.assertRaises(ValueError) as ctx:
            parse_input("abc", "weight")
        self.assertIn("weight must be a number", str(ctx.exception))

    def test_none_value(self):
        with self.assertRaises(ValueError):
            parse_input(None, "weight")


class TestValidation(unittest.TestCase):
    """Direct validation functions."""

    def test_valid_weight(self):
        self.assertEqual(validate_weight(70), 70.0)

    def test_valid_height(self):
        self.assertEqual(validate_height(1.75), 1.75)

    def test_invalid_weight_type(self):
        with self.assertRaises(TypeError):
            validate_weight("70")

    def test_invalid_height_type(self):
        with self.assertRaises(TypeError):
            validate_height([1.75])


class TestFormatting(unittest.TestCase):
    """Display formatting helpers."""

    def test_format_bmi(self):
        self.assertEqual(format_bmi(22.857), "22.9")

    def test_format_bmi_round_down(self):
        self.assertEqual(format_bmi(22.84), "22.8")

    def test_format_weight(self):
        self.assertEqual(format_weight(70.0), "70.0 kg")


class TestHistory(unittest.TestCase):
    """History persistence with temp files."""

    def setUp(self):
        self._tmp = tempfile.NamedTemporaryFile(
            suffix=".json", delete=False
        )
        self._tmp.close()
        self.path = self._tmp.name

    def tearDown(self):
        if os.path.exists(self.path):
            os.remove(self.path)

    def test_save_and_load(self):
        save_entry(70, 1.75, path=self.path)
        save_entry(85, 1.80, path=self.path)
        entries = load_history(path=self.path)
        self.assertEqual(len(entries), 2)
        self.assertAlmostEqual(entries[0].bmi, 22.9, places=1)
        self.assertAlmostEqual(entries[1].bmi, 26.2, places=1)

    def test_clear(self):
        save_entry(70, 1.75, path=self.path)
        clear_history(path=self.path)
        self.assertEqual(load_history(path=self.path), [])

    def test_load_empty(self):
        self.assertEqual(load_history(path=self.path), [])

    def test_multiple_entries_order(self):
        for w in [60, 65, 70, 75]:
            save_entry(w, 1.70, path=self.path)
        entries = load_history(path=self.path)
        self.assertEqual(len(entries), 4)
        self.assertLess(entries[0].timestamp, entries[3].timestamp)

    def test_entry_has_timestamp(self):
        entry = save_entry(70, 1.75, path=self.path)
        self.assertGreater(entry.timestamp, 0)

    def test_entry_has_category(self):
        entry = save_entry(70, 1.75, path=self.path)
        self.assertEqual(entry.category, "Normal")
        self.assertEqual(entry.key, "normal")


class TestFormatTimestamp(unittest.TestCase):
    """Timestamp formatting."""

    def test_format_known_timestamp(self):
        ts = 1705300000.0
        result = format_timestamp(ts)
        self.assertEqual(len(result), 16)
        self.assertIn("-", result)
        self.assertIn(":", result)

    def test_format_returns_string(self):
        self.assertIsInstance(format_timestamp(1705300000.0), str)


class TestExportResult(unittest.TestCase):
    """CSV export of a single result."""

    def setUp(self):
        self._tmp = tempfile.mkdtemp()
        self.result = evaluate(70, 1.75)

    def tearDown(self):
        import shutil
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_creates_csv_file(self):
        path = export_result(70, 1.75, self.result, self._tmp)
        self.assertTrue(os.path.exists(path))

    def test_csv_has_header_and_data(self):
        path = export_result(70, 1.75, self.result, self._tmp)
        with open(path, "r", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], ["Weight (kg)", "Height (m)", "BMI", "Category"])
        self.assertEqual(rows[1][3], "Normal")

    def test_csv_weight_value(self):
        path = export_result(70, 1.75, self.result, self._tmp)
        with open(path, "r", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        self.assertAlmostEqual(float(rows[1][0]), 70.0)


class TestExportHistory(unittest.TestCase):
    """CSV export of history."""

    def setUp(self):
        self._tmp = tempfile.mkdtemp()
        self._hist = tempfile.NamedTemporaryFile(
            suffix=".json", delete=False
        )
        self._hist.close()
        self.hist_path = self._hist.name

    def tearDown(self):
        import shutil
        shutil.rmtree(self._tmp, ignore_errors=True)
        if os.path.exists(self.hist_path):
            os.remove(self.hist_path)

    def test_export_empty_history(self):
        path = export_history(self._tmp, path=self.hist_path)
        self.assertTrue(os.path.exists(path))
        with open(path, "r", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        self.assertEqual(len(rows), 1)

    def test_export_with_entries(self):
        save_entry(70, 1.75, path=self.hist_path)
        save_entry(85, 1.80, path=self.hist_path)
        path = export_history(self._tmp, path=self.hist_path)
        with open(path, "r", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0], ["Date", "Weight (kg)", "Height (m)", "BMI", "Category"])

    def test_export_creates_dir(self):
        nested = os.path.join(self._tmp, "nested", "dir")
        path = export_history(nested, path=self.hist_path)
        self.assertTrue(os.path.exists(path))


if __name__ == '__main__':
    unittest.main()
