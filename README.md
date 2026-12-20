# PM2.5 theo mùa và thời tiết tại TP.HCM (2024–2026)

Dự án ghép số đo PM2.5 từ OpenAQ với dữ liệu thời tiết theo giờ của Open-Meteo. Với hai tệp dữ liệu đi kèm, quy trình tạo **22.907 bản ghi sạch từ 14 trạm**, có thời điểm đo từ **01/01/2024 đến 30/11/2026** theo giờ TP.HCM.

## Cau hoi phan tich

- Trung vị PM2.5 và tỷ lệ bản ghi trên 15 µg/m³ khác nhau thế nào giữa mùa khô (tháng 12 đến tháng 4) và mùa mưa (tháng 5 đến tháng 11)?
- Trong các ngày có đủ 24 giờ đo tại một trạm, bao nhiêu phần trăm có PM2.5 trung bình ngày trên 15 µg/m³?
- PM2.5 trung bình khác nhau thế nào giữa giờ có mưa và giờ không mưa? Nồng độ quan sát tại cùng trạm sau giờ có mưa 1, 2 và 3 giờ là bao nhiêu?

Mức tham chiếu 15 µg/m³ của WHO áp dụng cho **trung bình 24 giờ**. Để tính chỉ số `who_24h`, dự án lấy trung bình các phép đo của mỗi cảm biến trong giờ, rồi lấy trung bình giữa các cảm biến cùng trạm. Mỗi giờ có trọng số bằng nhau khi tính trung bình ngày lịch địa phương. Tỷ lệ ngày–trạm vượt mức là thống kê mô tả trên những ngày đủ dữ liệu. [Hướng dẫn chất lượng không khí của WHO](https://www.who.int/teams/environment-climate-change-and-health/air-quality-and-health/health-impacts/types-of-pollutants)

## Nguon du lieu

| Nguồn | Tệp trong kho | Dữ liệu sử dụng |
| --- | --- | --- |
| OpenAQ v3 | `data/raw/hcmc_openaq_raw.csv` | Mã trạm, mã cảm biến, thời điểm đo, thông số, giá trị và đơn vị đo. |
| Open-Meteo Archive | `data/raw/weather_hcm.json` | Nhiệt độ, độ ẩm tương đối, lượng mưa và tốc độ gió theo giờ. |

Sensor.Community Archive bổ sung số đo PM2.5 tại TP.HCM trong nửa đầu năm 2024. [Hướng dẫn lấy dữ liệu](data/raw/CACH_LAY_DU_LIEU.md)

Bộ nạp quy đổi thời điểm về `Asia/Ho_Chi_Minh` (UTC+7) và ghép hai nguồn theo `thoi_diem_gio`. Nhiều bản ghi quan trắc trong cùng giờ có thể dùng chung một bản ghi thời tiết.

## Cach chay

**Dùng Python 3.10, 3.11, 3.12 hoặc 3.13.** Khi cài từ `requirements.txt`, pip tự chọn bộ phiên bản thư viện tương ứng. Tệp `.python-version` chọn Python 3.12.3 làm mặc định.

Mở thư mục dự án chứa cả `chay.py` và `requirements.txt`, rồi mở terminal ngay trong thư mục đó.

**Linux / WSL / macOS**

Ví dụ dưới đây dùng Python 3.12. Thay `python3.12` bằng lệnh cho phiên bản đã cài nếu cần.

```bash
python3.12 --version
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
python -m pytest -q
```

**Windows PowerShell**

Kiểm tra `python --version` trước khi tạo môi trường. Nếu Windows chỉ nhận lệnh `py`, dùng `py --version` rồi `py -m venv .venv`. Nếu máy có nhiều phiên bản, có thể chọn một bản đã cài, ví dụ `py -3.13 -m venv .venv`.

```powershell
python -m venv .venv
.venv/Scripts/activate
pip install -r requirements.txt
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
python -m pytest -q
```

Nếu PowerShell báo lỗi ở bước kích hoạt, dùng các lệnh dưới đây ngay sau khi tạo được `.venv`. Các lệnh này gọi trực tiếp Python của dự án.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
.\.venv\Scripts\python.exe -m pytest -q
```

Để chạy riêng một giai đoạn, thay `tat-ca` bằng `nap`, `lam-sach`, `phan-tich` hoặc `bieu-do`. Chạy `nap` trước `lam-sach` để tạo bảng hợp nhất. Hai giai đoạn cuối đều đọc bảng sạch do `lam-sach` tạo.

## Cau truc thu muc

```text
pm25_hcm/
├── data/
│   ├── raw/
│   │   ├── CACH_LAY_DU_LIEU.md
│   │   ├── hcmc_openaq_raw.csv
│   │   └── weather_hcm.json
│   ├── interim/
│   └── processed/
├── ket_qua/
│   ├── bang/
│   ├── hinh/
│   ├── nhat_ky.log
│   └── tom_tat.json
├── notebooks/
│   ├── 1.0-khao-sat-ban-dau.ipynb
│   └── test_cac_phuong_thuc_lam_sach.ipynb
├── scripts/
│   └── tai_du_lieu_api.py
├── src/
│   └── pm25_hcm/
│       ├── __init__.py
│       ├── cau_hinh.py
│       ├── lop_co_so.py
│       ├── nap.py
│       ├── lam_sach.py
│       ├── phan_tich.py
│       └── bieu_do.py
├── tai_lieu/
│   ├── BAO_CAO.pdf
│   ├── SLIDE.pdf
│   └── tu_dien_du_lieu.md
├── tests/
│   ├── du_lieu_mau/
│   ├── conftest.py
│   └── test_*.py
├── cau_hinh.yaml
├── chay.py
├── PHAN_CONG.md
├── README.md
├── requirements.txt
└── tai_du_lieu.py
```

| Đường dẫn | Nội dung |
| --- | --- |
| `chay.py`, `cau_hinh.yaml` | Lệnh chạy và cấu hình đường dẫn, ngưỡng lọc, ngưỡng mưa, mùa và đơn vị. |
| `tai_du_lieu.py` | Tải bộ dữ liệu thô. |
| `tai_lieu/` | Báo cáo, slide và từ điển dữ liệu. |
| `src/pm25_hcm/` | Các mô-đun cấu hình, nạp, làm sạch, phân tích và vẽ biểu đồ. |
| `data/raw/` | Hai tệp đầu vào dùng để tái tạo kết quả. |
| `data/interim/du_lieu_hop_nhat.csv` | Bảng quan trắc đã ghép với thời tiết. |
| `data/processed/du_lieu_sach.csv` | Dữ liệu sạch cho phân tích và biểu đồ. |
| `ket_qua/bang/tong_hop_theo_mua.csv` | Bảng thống kê theo mùa. |
| `ket_qua/tom_tat.json`, `ket_qua/nhat_ky.log` | Kết quả phân tích và nhật ký chạy. |
| `ket_qua/hinh/` | Bốn biểu đồ PNG 150 dpi. |
| `notebooks/`, `tests/` | Notebook khảo sát, bộ kiểm thử và dữ liệu mẫu. |
| [PHAN_CONG.md](PHAN_CONG.md) | Phân công nhiệm vụ của từng thành viên. |

Các thư mục `data/interim/`, `data/processed/` và `ket_qua/` được tạo khi chạy và đã được khai báo trong `.gitignore`.

## Danh sach lop

| Mô-đun trong `src/pm25_hcm/` | Lớp | Trách nhiệm |
| --- | --- | --- |
| `cau_hinh.py` | `CauHinh` | Đọc và kiểm tra cấu hình YAML. |
| `lop_co_so.py` | `BoNapDuLieu`, `LoiDuAnError` và các lớp ngoại lệ con | Định nghĩa giao diện bộ nạp và các lỗi của dự án. |
| `nap.py` | `BoNapOpenAQ`, `BoNapThoiTiet`, `BoHopNhatNguon` | Đọc từng nguồn, chuẩn hóa giờ và ghép bảng theo quan hệ nhiều–một. |
| `lam_sach.py` | `BoLamSachDuLieu`, `TapDuLieuSach` | Làm sạch, tạo cột dẫn xuất và đóng gói bảng kết quả. |
| `phan_tich.py` | `BoPhanTichPM25` | Tổng hợp theo nhóm, tính trung bình ngày–trạm, độ trễ và tương quan. |
| `bieu_do.py` | `BoVeBieuDo` | Vẽ và xuất các hình H1–H4. |

## Quyet dinh lam sach du lieu

| Trường hợp | Cách xử lý và lý do |
| --- | --- |
| Cột dư hoặc thiếu nhiều | Bỏ các cột trong `cot_bo_hoan_toan` trước khi xử lý giá trị thiếu để giữ các phép đo còn dùng được. |
| Thiếu giá trị | Với bảng trên 10.000 dòng, loại các dòng còn thiếu. Với bảng nhỏ hơn hoặc bằng ngưỡng này, loại dòng thiếu khóa hoặc giá trị đo chính. Ở cột phụ, điền trung bình cho số và giá trị phổ biến nhất cho chuỗi khi phù hợp. |
| Sai kiểu hoặc ngoài khoảng hợp lệ | Chuẩn hóa thời điểm, mã trạm, mã cảm biến và giá trị số. Chỉ giữ thông số PM2.5 trong khoảng 0–500 µg/m³ và các giá trị thời tiết trong giới hạn cấu hình. |
| Nhiều phép đo cùng giờ | Sau khi lọc, lấy trung bình PM2.5 theo bộ khóa `(location_id, sensor_id, parameter_name, thoi_diem_gio)` để giữ riêng từng trạm và cảm biến. |
| Tên trạm và đơn vị có nhiều cách viết | Ánh xạ theo cấu hình để cùng một trạm hoặc đơn vị được ghi nhất quán. |

Từ lượng mưa theo giờ, dự án phân nhóm **không mưa** (dưới 0,1 mm), **mưa nhẹ** (từ 0,1 đến dưới 2,5 mm) và **mưa vừa và to** (từ 2,5 mm).

## Ket qua chinh

Các số dưới đây được tái tạo bằng `--giai-doan tat-ca` với cấu hình mặc định. Tệp `ket_qua/tom_tat.json` chứa 13 khóa cấp ngoài cùng theo Mục 5.4. Các chỉ số phân tích nằm trong `ket_qua`. Trường `hinh` liệt kê các hình được tạo trong lần chạy. Bước làm sạch lưu số dòng đầu vào và thống kê cạnh bảng sạch trong tệp `.thong_ke.json`. Nếu chạy riêng `phan-tich` với CSV thiếu tệp thống kê đi kèm, hai trường tương ứng có giá trị `null`.

Trong `ket_qua`, các khóa `ty_le_vuot_who_pct`, `ty_le_vuot_who_mua_kho_pct` và `ty_le_vuot_who_mua_mua_pct` dùng từng bản ghi theo giờ làm mẫu số, tương ứng với cờ `vuot_who` trong bảng sạch. Các khóa tiền tố `who_24h_` dùng ngày–trạm đủ 24 giờ làm mẫu số.

| Phạm vi | Trung vị PM2.5 (µg/m³) | Tỷ lệ bản ghi theo giờ trên 15 µg/m³ |
| --- | ---: | ---: |
| Toàn bộ dữ liệu | 26,1 | 77,83% |
| Mùa khô | 26,7 | 71,64% |
| Mùa mưa | 25,7 | 82,51% |

- **Theo mùa.** Trung vị mùa khô bằng 1,04 lần trung vị mùa mưa.
- **Theo ngày–trạm.** Có 885 ngày–trạm đủ 24 giờ và 101 ngày–trạm thiếu giờ. Trong nhóm đủ giờ, 741 ngày–trạm có trung bình trên 15 µg/m³ (83,73%).
- **Theo lượng mưa.** PM2.5 trung bình là 28,16 µg/m³ khi không mưa và 28,12 µg/m³ khi có mưa. Mức chênh lệch là 0,15%, tính trước khi làm tròn.
- **Sau giờ có mưa.** Trung bình tại cùng trạm sau đúng 1, 2 và 3 giờ lần lượt là 28,19, 28,41 và 28,59 µg/m³. Mỗi mốc chỉ tính khi có số đo tại giờ đích, kể cả khi vẫn còn mưa.
- **Trung bình trượt.** Giá trị cao nhất là 97,35 µg/m³ với cửa sổ đủ 24 giờ liên tiếp tại cùng trạm. Cửa sổ có thể trải qua hai ngày lịch. Chỉ số thiếu dữ liệu được ghi là `null` trong JSON.

| Hình | Nội dung và cách đọc |
| --- | --- |
| H1 | Phân bố PM2.5 theo mùa. Biểu đồ hộp ẩn các điểm ngoại lai để dễ so sánh hai hộp. Giá trị lớn nhất trong dữ liệu sạch là 187,4 µg/m³. |
| H2 | Theo tháng, ba ô lần lượt thể hiện trung vị PM2.5, tỷ lệ ngày–trạm đủ 24 giờ vượt ngưỡng và lượng mưa trung bình theo giờ. Ô giữa chừa khoảng trống trên cột tháng 10 (100%). |
| H3 | PM2.5 trung bình theo ba mức mưa và sau giờ có mưa 1–3 giờ. |
| H4 | Chu kỳ PM2.5 trong ngày theo mùa và tương quan Pearson với nhiệt độ, độ ẩm, lượng mưa, tốc độ gió. |

## Moi truong

Quy trình và bộ kiểm thử đã chạy trên Linux với Python 3.12.3. Môi trường Windows được nhóm ghi nhận là Windows 11, PowerShell và Python 3.13.7. Các thư viện chính gồm pandas, NumPy, Matplotlib, PyYAML và pytest. Phiên bản phụ thuộc được khai báo trong [requirements.txt](requirements.txt).
