import sys
import unittest
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from main import load_config, validate_dataframe, prepare_data, run_analysis

class TestLibraryStatistics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_config()

    def sample(self):
        return pd.DataFrame({
            "book_category": ["Fiction", "Fiction", "History", "History", "Technology", "Technology"],
            "loan_days": [7, 9, 8, 10, 12, 14],
            "fine_amount": [0, 0, 1, 2, 3, 4],
            "books_borrowed": [1, 2, 1, 2, 3, 4]
        })

    def test_empty_dataframe_rejected(self):
        with self.assertRaises(ValueError):
            validate_dataframe(pd.DataFrame(), self.config)

    def test_wrong_type_rejected(self):
        with self.assertRaises(TypeError):
            validate_dataframe(["not", "dataframe"], self.config)

    def test_missing_column_rejected(self):
        with self.assertRaises(ValueError):
            prepare_data(self.sample().drop(columns=["fine_amount"]), self.config)

    def test_large_input_within_limit(self):
        one = self.sample()
        large = pd.concat([one] * 1000, ignore_index=True)
        prepared = prepare_data(large, self.config)
        self.assertEqual(len(prepared), 6000)

    def test_missing_values_are_handled(self):
        dirty = self.sample()
        dirty.loc[0, "loan_days"] = None
        prepared = prepare_data(dirty, self.config)
        self.assertFalse(prepared["loan_days"].isna().any())

    def test_analysis_creates_outputs(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            result = run_analysis(self.sample(), self.config, tmp)
            self.assertEqual(result["rows"], 6)
            self.assertTrue((Path(tmp) / "scatter_trend.png").exists())
            self.assertTrue((Path(tmp) / "loan_days_boxplot.png").exists())
            self.assertTrue((Path(tmp) / "analysis_report.txt").exists())

if __name__ == "__main__":
    unittest.main(verbosity=2)
