"""Đối chiếu 20 đặc trưng trên toàn bộ PhishVN và dự đoán lại tập test."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, average_precision_score, confusion_matrix
from feature_extraction import BASE_DIR, FEATURES, extract_feature_dict
from predictor import load_model, predict_url


def validate():
    df = pd.read_csv(BASE_DIR / "data/vn_compphish.csv", low_memory=False, float_precision="round_trip")
    raw = pd.read_csv(BASE_DIR / "data/dataset_url.csv", low_memory=False)
    assert len(df) == len(raw)
    assert (df.url == raw.url_norm).all(), "URL không khớp thứ tự"
    assert ((raw.label == "phishing").astype(int) == df.label).all(), "Nhãn lệch"
    assert (raw.split == df.split).all(), "Tập chia lệch"
    generated = pd.DataFrame([extract_feature_dict(u) for u in df.url], columns=FEATURES).astype(float)
    original = df[FEATURES].astype(float)
    matches = generated.to_numpy() == original.to_numpy()
    stats = pd.DataFrame({"feature": FEATURES, "matched": matches.sum(axis=0),
                          "total": len(df), "mismatch": (~matches).sum(axis=0)})
    stats["match_pct"] = stats.matched / stats.total * 100
    output = BASE_DIR / "results"
    output.mkdir(exist_ok=True)
    stats.to_csv(output / "feature_consistency.csv", index=False)
    print(stats.to_string(index=False))
    bundle = load_model()
    test = df.split == "test"
    y = df.loc[test, "label"]
    idx = list(bundle["model"].classes_).index(1)
    cot = list(bundle["features"])
    p1 = bundle["model"].predict_proba(original.loc[test, cot])[:, idx]
    p2 = bundle["model"].predict_proba(generated.loc[test, cot])[:, idx]
    pred = (p2 >= bundle["threshold"]).astype(int)
    # Đối chiếu thêm cách đọc CSV mặc định từng dùng ở bước 3.
    default = pd.read_csv(BASE_DIR / "data/vn_compphish.csv", low_memory=False)
    p_default = bundle["model"].predict_proba(default.loc[test, cot].astype(float))[:, idx]
    result = {
        "sklearn_version": sklearn.__version__,
        "model": bundle["model_name"],
        "rows": len(df),
        "rows_all_20_match": int(matches.all(axis=1).sum()),
        "total_features": len(FEATURES),
        "model_features": len(cot),
        "all_feature_values_match": int(matches.sum()),
        "total_feature_values": int(matches.size),
        "test_rows": len(y),
        "threshold": bundle["threshold"],
        "max_score_difference": float(np.max(np.abs(p1-p2))),
        "default_csv_score_different_rows": int(np.sum(p_default != p2)),
        "default_csv_max_score_difference": float(np.max(np.abs(p_default-p2))),
        "default_csv_labels_match": int(np.sum((p_default >= bundle["threshold"]) == pred)),
        "predictions_match": int(np.sum((p1 >= bundle["threshold"]) == pred)),
        "accuracy": float(accuracy_score(y, pred)),
        "precision": float(precision_score(y, pred, zero_division=0)),
        "recall": float(recall_score(y, pred, zero_division=0)),
        "f1": float(f1_score(y, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y, p2)),
        "average_precision": float(average_precision_score(y, p2)),
        "confusion_matrix_TN_FP_FN_TP": confusion_matrix(y, pred).ravel().tolist(),
    }
    (output / "validation_summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    assert matches.all(), "Có đặc trưng không khớp"
    assert np.allclose(p1, p2, atol=1e-12, rtol=0), "Điểm dự đoán khác nhau"
    return result


if __name__ == "__main__":
    validate()
