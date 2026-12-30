import re
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
from sklearn.metrics import (average_precision_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)

from feature_extraction import extract_features

GOC = Path(__file__).resolve().parent
FILE_MO_HINH = GOC / "models" / "main_model_phishvn.joblib"
F13 = ["url_len", "dom_len", "tld_len", "subdom_cnt", "letter_cnt", "digit_cnt", "special_cnt",
       "dot_cnt", "dash_cnt", "letter_ratio", "digit_ratio", "spec_ratio", "entropy"]

st.set_page_config(page_title="PhishVN | Kiểm tra URL", page_icon="🛡️", layout="centered")


@st.cache_resource
def nap_mo_hinh(thoi_diem_sua):          # file mô hình đổi thì tự nạp lại
    return joblib.load(FILE_MO_HINH)


@st.cache_data
def danh_gia(thoi_diem_sua):
    """Chấm mô hình đang dùng trên tập test gold + silver."""
    bundle = nap_mo_hinh(thoi_diem_sua)
    file = next(iter(sorted((GOC / "data").rglob("vn_compphish.csv"))), None)
    if file is None:
        return None
    df = pd.read_csv(file, low_memory=False)
    test = df[(df.split == "test") & df.tier.isin(["gold", "silver"])]
    y = test.label.astype(int)
    p = bundle["model"].predict_proba(test[bundle["features"]])[:, 1]
    du_doan = (p >= bundle["threshold"]).astype(int)
    return {"so_url": len(test), "so_phishing": int(y.sum()),
            "Accuracy": float((du_doan == y).mean()),
            "Precision": precision_score(y, du_doan, zero_division=0),
            "Recall": recall_score(y, du_doan, zero_division=0),
            "F1": f1_score(y, du_doan, zero_division=0),
            "PR-AUC": average_precision_score(y, p),
            "ROC-AUC": roc_auc_score(y, p),
            "cm": confusion_matrix(y, du_doan, labels=[0, 1])}


def du_doan_url(url, bundle):
    url = url.strip()
    chuoi = re.sub(r"^https?://", "", url, flags=re.IGNORECASE)
    if not chuoi or any(c.isspace() for c in url) or "." not in chuoi.split("/")[0]:
        raise ValueError("URL chưa hợp lệ. Ví dụ đúng: https://example.com")
    tat_ca = extract_features(url)
    thieu = [f for f in bundle["features"] if f not in tat_ca.columns]
    if thieu:
        raise ValueError(f"feature_extraction.py chưa tính các đặc trưng: {thieu}")
    X = tat_ca[bundle["features"]]
    diem = float(bundle["model"].predict_proba(X)[0, 1])
    return {"url": url, "chuoi": chuoi, "X": X, "diem": diem,
            "phishing": diem >= bundle["threshold"]}


st.title("🛡️ PhishVN Detection")
st.caption("Dự đoán URL giả mạo tại Việt Nam bằng Machine Learning")

try:
    moc = FILE_MO_HINH.stat().st_mtime
    bundle = nap_mo_hinh(moc)
except Exception as exc:
    st.error(f"Không thể nạp mô hình: {exc}")
    st.stop()

with st.form("check_url"):
    url = st.text_input("Địa chỉ URL cần kiểm tra", placeholder="https://example.com")
    bam = st.form_submit_button("Kiểm tra URL", type="primary")

if bam:
    try:
        r = du_doan_url(url, bundle)
    except Exception as exc:
        st.warning(str(exc))
        st.stop()

    ten, nguong, so_dt = bundle["model_name"], bundle["threshold"], len(bundle["features"])
    with st.container(border=True):
        st.subheader("Kết quả phân tích")
        st.code(r["url"], language=None)
        if r["phishing"]:
            st.error("⚠️ DỰ ĐOÁN: PHISHING (giả mạo). Không nhập mật khẩu, OTP hay thông tin ngân hàng.")
        else:
            st.success("✅ DỰ ĐOÁN: BENIGN (lành tính). Vẫn nên kiểm tra nguồn gốc trước khi dùng.")
        a, b, c = st.columns(3)
        a.metric("Điểm phishing", f'{r["diem"]:.2%}')
        b.metric("Điểm benign", f'{1 - r["diem"]:.2%}')
        c.metric("Ngưỡng", f"{nguong:.0%}")
        st.progress(min(max(r["diem"], 0.0), 1.0))

        st.markdown("#### 1. Mô hình được dùng")
        if ten == "HistGB" and set(bundle["features"]) == set(F13):
            tap = "train gold + silver (13.080 URL)"
        else:
            tap = bundle.get("trained_on", "không được ghi trong file mô hình")
        st.markdown(f"- **Thuật toán:** {ten}\n- **Tập huấn luyện:** {tap}\n- **Số đặc trưng:** {so_dt}")

        st.markdown("#### 2. Cách xử lý URL này")
        st.markdown(
            f"1. Bỏ `http://` hoặc `https://`, được chuỗi `{r['chuoi']}`.\n"
            f"2. Tính {so_dt} đặc trưng từ chuỗi URL (bảng bên dưới).\n"
            f"3. Đưa vào mô hình {ten}, được điểm phishing **{r['diem']:.2%}**.\n"
            f"4. Điểm {'≥' if r['phishing'] else '<'} ngưỡng {nguong:.0%}, nên kết luận "
            f"**{'phishing' if r['phishing'] else 'benign'}**.")
        bang = r["X"].iloc[0]
        st.dataframe(pd.DataFrame({"Đặc trưng": bang.index, "Giá trị": bang.values.astype(float).round(4)}),
                     hide_index=True, height=35 * (len(bang) + 1) + 3)

        st.markdown("#### 3. Chỉ số của mô hình")
        m = danh_gia(moc)
        if m is None:
            st.info("Không tìm thấy vn_compphish.csv trong thư mục data nên chưa tính được chỉ số.")
        else:
            st.caption(f"Đo trên tập test gold + silver: {m['so_url']:,} URL, {m['so_phishing']} phishing. "
                       "Đây là chất lượng chung của mô hình, không phải độ chắc chắn cho riêng URL này.")
            cot = st.columns(3)
            for i, k in enumerate(["Accuracy", "Precision", "Recall", "F1", "PR-AUC", "ROC-AUC"]):
                cot[i % 3].metric(k, f"{m[k]:.3f}")
            st.markdown("**Ma trận nhầm lẫn**")
            st.table(pd.DataFrame(m["cm"], index=["Thật: benign", "Thật: phishing"],
                                  columns=["Đoán: benign", "Đoán: phishing"]))
