"""Kiểm thử đơn vị và giao diện bằng Streamlit AppTest; không truy cập URL."""
import unittest
from pathlib import Path
import pandas as pd
from streamlit.testing.v1 import AppTest

from predictor import load_model, predict_url
from feature_extraction import extract_features, FEATURES


class TestPrediction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load_model()
        cls.df = pd.read_csv(Path(__file__).parent / "data/vn_compphish.csv")

    def test_feature_order(self):
        x = extract_features("https://www.example.com/a/?q=12")
        self.assertEqual(list(x.columns), FEATURES)
        self.assertEqual(x.iloc[0].path_len, 1)
        self.assertEqual(x.iloc[0].query_len, 4)

    def test_scheme_equivalence(self):
        pd.testing.assert_frame_equal(extract_features("example.com"), extract_features("https://example.com"))

    def test_invalid_input(self):
        for invalid in ["", "   ", "bad url", "ftp://example.com", "https://", "127.0.0.1"]:
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    extract_features(invalid)

    def test_model_prob_and_class(self):
        for url in self.df.loc[self.df.split=="test", "url"].head(10):
            r = predict_url(url, self.bundle)
            self.assertTrue(0 <= r["score"] <= 1)
            self.assertEqual(r["label"], "phishing" if r["score"] >= r["threshold"] else "benign")

    def test_streamlit(self):
        at = AppTest.from_file(str(Path(__file__).parent / "app.py"), default_timeout=30).run()
        self.assertFalse(at.exception)
        at.button[0].click().run()
        self.assertTrue(at.warning)
        at.text_input[0].set_value("https://example.com")
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertTrue(at.success or at.error)
        n = len(self.bundle["features"])
        self.assertTrue(any(d.value.shape[0] == n and "URL này" in d.value.columns for d in at.dataframe))
        at.text_input[0].set_value("not a url")
        at.button[0].click().run()
        self.assertTrue(at.warning)
        self.assertFalse(any("URL này" in d.value.columns for d in at.dataframe))


if __name__ == "__main__":
    unittest.main(verbosity=2)
