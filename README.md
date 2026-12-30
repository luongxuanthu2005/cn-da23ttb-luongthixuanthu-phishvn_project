# Phân tích bộ dữ liệu PhishVN và xây dựng chương trình Python dự đoán URL giả mạo tại Việt Nam

Đồ án chuyên ngành Công nghệ thông tin – Trường Đại học Trà Vinh, năm 2026.

![Python](https://img.shields.io/badge/Python-3.12-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-red) ![Machine Learning](https://img.shields.io/badge/Machine%20Learning-HistGB-green)

## 1. Thông tin sinh viên

| Thông tin | Nội dung |
| --- | --- |
| Sinh viên | Lương Thị Xuân Thu |
| MSSV | 110123236 |
| Lớp | DA23TTB |
| Giảng viên hướng dẫn | ThS. Phạm Thị Trúc Mai |
| Đơn vị | Khoa Công nghệ thông tin – Trường Kỹ thuật và Công nghệ |

## 2. Giới thiệu và mục tiêu

Phishing là hình thức giả mạo nhằm đánh lừa người dùng cung cấp thông tin cá nhân hoặc thông tin tài khoản. Đồ án khai thác bộ dữ liệu PhishVN để khảo sát đặc điểm URL giả mạo tại Việt Nam, xây dựng và đánh giá các mô hình học máy có giám sát, sau đó triển khai chương trình Python hỗ trợ nhận diện URL đáng ngờ.

- Khảo sát cấu trúc, chất lượng, phân bố nhãn, nguồn và tầng tin cậy của dữ liệu.
- Phân tích, lựa chọn đặc trưng URL và hạn chế ảnh hưởng của sai lệch dữ liệu.
- Huấn luyện, so sánh Logistic Regression, Decision Tree, Random Forest và Histogram-based Gradient Boosting (HistGB).
- Lưu mô hình và xây dựng ứng dụng Streamlit dự đoán URL nhập từ người dùng.

## 3. Bộ dữ liệu

Nguồn: [PhishVN – Mendeley Data, phiên bản 4](https://data.mendeley.com/datasets/b97hxbxtpd/4), DOI: [10.17632/b97hxbxtpd.4](https://doi.org/10.17632/b97hxbxtpd.4).

Bộ dữ liệu gồm 53.116 URL, trong đó 16.410 URL lành tính (benign, nhãn 0) và 36.706 URL giả mạo (phishing, nhãn 1). Thực nghiệm chính sử dụng 18.997 URL thuộc hai tầng Gold và Silver, giữ nguyên cách chia tập của bộ dữ liệu.

| Tập dữ liệu lõi | Benign | Phishing | Tổng |
| --- | ---: | ---: | ---: |
| Train | 11.004 | 2.076 | 13.080 |
| Validation | 1.561 | 24 | 1.585 |
| Test | 3.845 | 487 | 4.332 |
| Tổng | 16.410 | 2.587 | 18.997 |

Tầng Bronze không được sử dụng trong huấn luyện chính. Không so sánh trực tiếp chỉ số trên tập test lõi với chỉ số trên tập test đầy đủ vì phân bố nhãn khác nhau.

## 4. Phương pháp thực hiện

1. Khảo sát dữ liệu, kiểm tra giá trị thiếu, URL trùng lặp và nhãn mâu thuẫn.
2. Phân tích khám phá dữ liệu (EDA), phân bố theo nguồn, thời gian, hậu tố tên miền và tầng tin cậy.
3. Loại `is_https` do sai lệch cách lưu URL nguồn. Từ 21 đặc trưng ứng viên, loại 8 đặc trưng có một giá trị chiếm trên 99% tập train, giữ lại 13 đặc trưng.
4. Huấn luyện bốn mô hình, sử dụng kiểm định chéo StratifiedGroupKFold 5 phần trên tập train theo nhóm tên miền, seed 0.
5. Đánh giá trên tập test lõi, chọn HistGB dựa trên Average Precision và ROC-AUC; lưu mô hình với ngưỡng 0,50.
6. Trích xuất đặc trưng từ URL nhập vào và triển khai ứng dụng Streamlit.

### 13 đặc trưng được sử dụng

| Nhóm | Đặc trưng |
| --- | --- |
| Độ dài | `url_len`, `dom_len`, `tld_len` |
| Số lượng | `subdom_cnt`, `letter_cnt`, `digit_cnt`, `special_cnt`, `dot_cnt`, `dash_cnt` |
| Tỷ lệ | `letter_ratio`, `digit_ratio`, `spec_ratio` |
| Entropy | `entropy` |

## 5. Kết quả thực nghiệm chính

Kết quả trên 4.332 URL test Gold + Silver, ngưỡng phân loại 0,50. Các giá trị dưới đây được biểu diễn theo thang 0–1.

| Mô hình | Accuracy | Precision | Recall | F1 | AP (PR-AUC) | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Logistic Regression | 0,8414 | 0,4037 | **0,8604** | **0,5495** | 0,5777 | 0,9148 |
| Decision Tree | 0,8564 | 0,4092 | 0,6242 | 0,4943 | 0,5099 | 0,8145 |
| Random Forest | **0,8578** | 0,4185 | 0,6797 | 0,5180 | 0,5897 | 0,9166 |
| HistGB | 0,8557 | **0,4205** | 0,7495 | 0,5387 | **0,6262** | **0,9227** |

HistGB đạt AP và ROC-AUC cao nhất trong bốn mô hình, phù hợp với mục tiêu đánh giá khả năng phân biệt URL trên dữ liệu mất cân bằng. Logistic Regression đạt Recall và F1 cao nhất tại ngưỡng 0,50. HistGB không vượt trội ở mọi chỉ số.

Ma trận nhầm lẫn của HistGB: TN = 3.342, FP = 503, FN = 122, TP = 365. Mô hình phát hiện đúng 365/487 URL phishing nhưng vẫn còn báo nhầm và bỏ sót.

> Trong đồ án, PR-AUC được báo cáo bằng Average Precision (AP) của scikit-learn.

## 6. Công nghệ sử dụng

Python 3.12, Pandas, NumPy, scikit-learn, Matplotlib, Joblib, tldextract, Jupyter Notebook, Google Colab, Visual Studio Code và Streamlit.

## 7. Cấu trúc dự án

```text
cn-da23ttb-luongthixuanthu-phishvn_project/
├── 01_explore_phishvn.ipynb       # Khảo sát dữ liệu
├── 02_eda_phishvn.ipynb           # Phân tích khám phá dữ liệu
├── 03_model_phishvn_v2.ipynb      # Chọn đặc trưng, huấn luyện và đánh giá
├── 04_predict_phishvn.ipynb       # Kiểm tra trích xuất và dự đoán
├── app.py                        # Giao diện Streamlit
├── feature_extraction.py         # Trích xuất đặc trưng URL
├── predictor.py                  # Nạp mô hình và dự đoán
├── validate.py                   # Đối chiếu đặc trưng và đánh giá
├── test_app.py                   # Kiểm thử tự động
├── requirements.txt              # Thư viện cần thiết
├── run.bat                       # Chạy ứng dụng trên Windows
├── HUONG_DAN.md                   # Hướng dẫn chi tiết
├── README.md
├── .gitignore
├── .streamlit/                   # Cấu hình giao diện
├── figures/                      # Biểu đồ thực nghiệm
├── results/                      # Kết quả kiểm tra
├── data/                         # Dữ liệu tải riêng
│   ├── phishvn/                  # Các CSV gốc của PhishVN
│   └── phishvn_suffixes.txt      # Tạo bởi notebook 04
└── models/                       # Mô hình tạo sau huấn luyện
    └── main_model_phishvn.joblib
```

## 8. Cài đặt và tái hiện đồ án

### 8.1. Tải mã nguồn

Mở PowerShell hoặc Terminal trong VS Code:

```powershell
git clone https://github.com/luongxuanthu2005/cn-da23ttb-luongthixuanthu-phishvn_project.git
cd cn-da23ttb-luongthixuanthu-phishvn_project
```

### 8.2. Cài đặt môi trường

Cài Python 3.12, VS Code và hai extension Python, Jupyter. Tại thư mục gốc dự án:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install matplotlib
```

### 8.3. Chuẩn bị dữ liệu

Tải bộ dữ liệu từ liên kết Mendeley ở mục 3, giải nén các CSV gốc vào `data/phishvn/`, bao gồm `dataset_url.csv`, `vn_compphish.csv` và các tập `url_train.csv`, `url_val.csv`, `url_test.csv` nếu có trong gói tải. Giữ nguyên tên và cấu trúc dữ liệu gốc.

**Lưu ý:** `.gitignore` của dự án loại trừ dữ liệu CSV và mô hình Joblib. Vì vậy, sau khi clone, người dùng cần tải dữ liệu riêng và chạy huấn luyện để tạo mô hình, không mặc định rằng GitHub đã chứa chúng.

### 8.4. Chạy notebook

Mở lần lượt bốn notebook theo thứ tự 01 → 02 → 03 → 04, chọn kernel Python trong `.venv` và chạy các cell từ trên xuống dưới (Run All). Notebook 03 tạo `models/main_model_phishvn.joblib`; notebook 04 tạo danh sách hậu tố `data/phishvn_suffixes.txt` nếu chưa có và kiểm tra dự đoán.

Nếu notebook 03 không tìm thấy dữ liệu, điền đường dẫn CSV vào biến `DUONG_DAN`. Các kết quả có thể chênh lệch khi thay đổi dữ liệu hoặc phiên bản thư viện.

### 8.5. Chạy ứng dụng

Sau khi đã tạo mô hình:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Mở [http://localhost:8501](http://localhost:8501), nhập URL (ví dụ `https://example.com`), nhấn **Kiểm tra URL** và xem nhãn dự đoán cùng điểm phishing. Nhấn `Ctrl+C` trong Terminal để dừng ứng dụng.

Có thể dùng `run.bat` trên Windows sau khi đã chuẩn bị dữ liệu và mô hình. Không cần XAMPP hay MySQL.

### 8.6. Kiểm thử

```powershell
.\.venv\Scripts\python.exe validate.py
.\.venv\Scripts\python.exe -m unittest -v test_app.py
```

Xem thêm [HUONG_DAN.md](HUONG_DAN.md) để biết cách kiểm tra đặc trưng và các kết quả đánh giá bổ sung.

## 9. Ưu điểm, hạn chế và hướng phát triển

**Ưu điểm:** Sử dụng dữ liệu phù hợp bối cảnh Việt Nam; giảm số đặc trưng từ 21 xuống 13; đánh giá nhiều mô hình bằng nhiều chỉ số; xây dựng chương trình dự đoán từ chuỗi URL mà không truy cập trang web đích.

**Hạn chế:** Mô hình còn báo nhầm, bỏ sót và phụ thuộc vào phân bố dữ liệu huấn luyện. Chương trình không kiểm tra nội dung website, DNS hoặc trạng thái HTTPS thực tế. Điểm dự đoán chưa được hiệu chuẩn thành xác suất đáng tin cậy. Không hỗ trợ mọi dạng URL; không nhập URL chứa mật khẩu hoặc token bí mật.

**Hướng phát triển:** Cập nhật dữ liệu mới, đánh giá trên nguồn độc lập, cải thiện đặc trưng và ngưỡng phân loại, nghiên cứu hiệu chuẩn điểm dự đoán và mở rộng ứng dụng.

Ứng dụng phục vụ học tập và nghiên cứu, không bảo đảm một URL được dự đoán là benign sẽ an toàn tuyệt đối. Chỉ nạp mô hình Joblib từ nguồn đáng tin cậy.

## 10. Tiến độ thực hiện

- [x] Khảo sát và phân tích bộ dữ liệu PhishVN.
- [x] Lựa chọn đặc trưng và huấn luyện bốn mô hình.
- [x] Đánh giá kết quả và lựa chọn HistGB.
- [x] Xây dựng chương trình dự đoán URL bằng Streamlit.
- [x] Xây dựng mã kiểm thử và tài liệu hướng dẫn.
- [ ] Kiểm tra khả năng tái hiện từ bản clone GitHub trên môi trường mới.

Cập nhật nội dung và tiến độ README khi có thay đổi về mã nguồn, dữ liệu, kết quả hoặc hướng dẫn chạy.

## 11. Tài liệu tham khảo

- [PhishVN – Mendeley Data](https://data.mendeley.com/datasets/b97hxbxtpd/4).
- [Scikit-learn documentation](https://scikit-learn.org/stable/).
- [HistGradientBoostingClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingClassifier.html).
- [Streamlit documentation](https://docs.streamlit.io/).
- [Python documentation](https://docs.python.org/3/).

## Tài liệu báo cáo đồ án

- [Báo cáo chuyên ngành (Word)](docs/BaoCaoChuyenNganh.docx)
- [Báo cáo chuyên ngành (PDF)](docs/BaoCaoChuyenNganh.pdf)
- [Poster đồ án](docs/Poster_PhishVN.png)

### Poster đồ án chuyên ngành

![Poster PhishVN](docs/Poster_PhishVN.png)
