# BƯỚC 4 — XÂY DỰNG CHƯƠNG TRÌNH PYTHON DỰ ĐOÁN URL GIẢ MẠO TẠI VIỆT NAM

Ứng dụng PhishVN Detection sử dụng **HistGradientBoosting (HistGB)** đã huấn luyện ở bước 3. Chạy notebook bước 3 trước để tạo mô hình.

## 1. Cấu trúc thư mục

```text
PhishVN_Buoc4/
├── 04_predict_phishvn.ipynb          # Notebook có sẵn kết quả thực thi
├── feature_extraction.py           # Trích xuất đặc trưng
├── predictor.py                    # Nạp mô hình, dự đoán
├── app.py                          # Giao diện Streamlit
├── validate.py                     # Đối chiếu đặc trưng và đánh giá tập test
├── test_app.py                     # Kiểm thử tự động
├── requirements.txt
├── run.bat                         # Cài môi trường và mở ứng dụng trên Windows
├── HUONG_DAN.md
├── data/
│   ├── vn_compphish.csv
│   ├── dataset_url.csv
│   └── phishvn_suffixes.txt         # Hậu tố tái tạo từ cột tld
├── models/
│   └── main_model_phishvn.joblib    # Mô hình gốc của bước 3
├── results/
│   ├── feature_consistency.csv
│   ├── validation_summary.json
│   ├── validation_log.txt
│   └── tests_log.txt
└── .streamlit/config.toml
```

## 2. Cách chạy trên Windows 11 (VS Code)

1. Giải nén ZIP. Cài Python 3.12 (nên chọn Add Python to PATH) và mở VS Code.
2. File > Open Folder > chọn thư mục PhishVN_Buoc4.
3. Mở Terminal và nhập lần lượt các lệnh sau. Lệnh cài đặt cần Internet.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

4. Mở http://localhost:8501. Nhập URL, bấm **Kiểm tra URL**. Để dừng, nhấn Ctrl+C trong Terminal.

**Cách nhanh:** nhấp đúp run.bat; script tự tạo môi trường, cài thư viện rồi chạy ứng dụng. Đợi cài hoàn tất lần đầu. Không cần cài XAMPP, MySQL hoặc Docker.

Nếu Windows chưa có lệnh py, dùng `python -m venv .venv` sau khi kiểm tra phiên bản Python bằng `python --version`.

## 3. Chạy Notebook

- Cài extension Python và Jupyter của VS Code.
- Mở 04_predict_phishvn.ipynb, chọn kernel Python trong thư mục .venv.
- Bấm Run All. Notebook có sẵn output đã chạy; thay URL ví dụ bằng URL bạn muốn phân tích.
- Notebook không bắt buộc chạy ứng dụng Streamlit.

## 4. Kiểm thử lại

```powershell
.\.venv\Scripts\python.exe validate.py
.\.venv\Scripts\python.exe -m unittest -v test_app.py
```

validate.py tạo lại các tệp kết quả trong results. Tập train / val / test được giữ nguyên của PhishVN. Không huấn luyện lại.

## 5. Kết quả kiểm tra (mô hình HistGB, 13 đặc trưng, học trên train gold + silver)

Môi trường kiểm tra: scikit-learn 1.9.1.

| Nội dung | Kết quả |
|---|---:|
| Giá trị 20 đặc trưng khớp với CSV (round_trip) | 1.062.320 / 1.062.320 |
| Test đầy đủ (8.941 URL): Accuracy / Precision / Recall / F1 | 87,32% / 89,88% / 87,62% / 88,73% |
| Test đầy đủ: ROC-AUC / PR-AUC | 95,45% / 96,35% |
| Test lõi (4.332 URL): Precision / Recall / PR-AUC | 42,05% / 74,95% / 62,60% |
| Kiểm thử AppTest | 5/5 đạt |

Ma trận nhầm lẫn trên test đầy đủ: TN=3.342, FP=503, FN=631, TP=4.465.

Đọc CSV mặc định làm 26/8.941 điểm thay đổi do sai số số thực (tối đa khoảng 0,071); không nhãn nào đổi.

## 6. Giải thích mô hình và phạm vi

- Chương trình trích xuất 20 đặc trưng, mô hình dùng 13: độ dài (3), đếm ký tự (6), tỷ lệ (3), entropy (1).
- Mô hình có thể báo nhầm tên miền quốc tế (ví dụ google.com bị dự đoán là phishing).
- Dùng mô hình huấn luyện ở bước 3, threshold=0,5. Nhãn 1=phishing, 0=benign.
- Chương trình không mở URL, không kiểm tra nội dung trang, DNS hay HTTPS thực tế.
- Điểm mô hình chưa hiệu chuẩn; URL benign không đồng nghĩa an toàn tuyệt đối. Kiểm tra nguồn chính thức trước khi nhập thông tin cá nhân.
- Hậu tố ưu tiên danh sách được tái tạo từ cột tld trong cả bảng PhishVN, không sử dụng nhãn. Nếu không tìm thấy hậu tố, dùng snapshot PSL ngoại tuyến của tldextract. Tên miền mới hoặc hậu tố chưa có trong dữ liệu có thể được xử lý khác tác giả. Đây là kiểm tra tái tạo trên dữ liệu hiện có, không phải chứng minh khả năng tổng quát trên URL mới.
- Phiên bản này hỗ trợ tên miền ASCII/Punycode, không hỗ trợ địa chỉ IP, URL chứa mật khẩu hoặc URL quá 8.192 ký tự. Không nhập URL chứa token bí mật.
- Chỉ nạp mô hình joblib đáng tin cậy đi kèm. Không nạp mô hình tải từ nguồn lạ.

## 7. Nguồn tài liệu

- Dữ liệu PhishVN: hai bảng CSV người dùng đã cung cấp.
- Mô hình: main_model_phishvn.joblib do người dùng lưu tại bước 3.
- Code mới bước 4: feature_extraction.py, predictor.py, app.py, validate.py, test_app.py và notebook.

