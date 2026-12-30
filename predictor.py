"""Nạp mô hình HistGB gốc ở bước 3 và phân loại một URL."""
from pathlib import Path
import joblib

from feature_extraction import extract_features, FEATURES

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models/main_model_phishvn.joblib"


def load_model():
    # Chỉ nạp file joblib đáng tin cậy đi kèm dự án; không nhận file từ người dùng.
    bundle = joblib.load(MODEL_PATH)
    if not set(bundle["features"]) <= set(FEATURES):
        raise ValueError("Danh sách đặc trưng của mô hình không khớp.")
    if set(bundle["model"].classes_) != {0, 1}:
        raise ValueError("Nhãn của mô hình không đúng quy ước PhishVN.")
    return bundle


def predict_url(url, bundle):
    x = extract_features(url)[bundle["features"]]
    idx = list(bundle["model"].classes_).index(1)
    score = float(bundle["model"].predict_proba(x)[0, idx])
    label = "phishing" if score >= bundle["threshold"] else "benign"
    return {"label": label, "score": score, "features": x,
            "model_name": bundle["model_name"], "threshold": bundle["threshold"]}
