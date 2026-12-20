# PHÂN CÔNG CÔNG VIỆC (3 THÀNH VIÊN)

## Bảng phân công tổng hợp

| MSSV | Họ tên | Mô-đun & lớp phụ trách | Số commit |
| :--- | :--- | :--- | :---: |
| 24280090 | Nguyễn Hoàng Minh Nhật | `cau_hinh.py` (`CauHinh`), `lop_co_so.py` (`BoNapDuLieu`, cây `LoiDuAnError`), `nap.py` (`BoNapOpenAQ`, `BoNapThoiTiet`, `BoHopNhatNguon`), `__init__.py`, `tai_du_lieu.py`, `scripts/tai_du_lieu_api.py`, `1.0-khao-sat-ban-dau.ipynb`, `tu_dien_du_lieu.md`, `test_cau_hinh.py`, `test_nap.py` | 14 |
| 24280010 | Lê Văn Đức | `lam_sach.py` (`TapDuLieuSach`, `BoLamSachDuLieu`), `chay.py`, `test_lam_sach.py`, `README.md`, `BAO_CAO.pdf`, `SLIDE.pdf` | 17 |
| 24280093 | Nguyễn Tiến Phát | `phan_tich.py` (`BoPhanTichPM25`), `bieu_do.py` (`BoVeBieuDo`), `test_phan_tich.py`, `test_bieu_do.py`, `test_chay.py`, đóng gói kho Git | 42 |

**Đề tài:** Tác động của mùa mưa và thời tiết đến nồng độ bụi mịn PM2.5 tại TP.HCM (2024–2026)
**Nguyên tắc phân công:** Cả 3 thành viên đều trực tiếp lập trình Python, đều thiết kế lớp hướng đối tượng (OOP), đều xử lý dữ liệu với `pandas` & `numpy` và đều tự viết kiểm thử `pytest` cho mô-đun của mình.

---

## Bảng tổng hợp kiến thức học phần mỗi người đều phải thực hành

| Kiến thức bắt buộc trong học phần | Nguyễn Hoàng Minh Nhật | Lê Văn Đức | Nguyễn Tiến Phát |
| :--- | :--- | :--- | :--- |
| **Tệp Python phụ trách** | `tai_du_lieu.py`, `cau_hinh.py`, `lop_co_so.py`, `nap.py`, `__init__.py`, `1.0-khao-sat-ban-dau.ipynb`, `bieu_do.py` (hỗ trợ Phát kiểm tra H1, H2) | `lam_sach.py`, `chay.py` | `phan_tich.py`, `bieu_do.py` (H1–H4 và phần dùng chung) |
| **Hàm công khai (Mục 5.2)** | `nap_du_lieu` | `lam_sach`, `thong_ke_lam_sach` | `tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do` |
| **Thiết kế lớp OOP (Mục 5.1)** | `CauHinh`, `BoNapDuLieu(ABC)`, `BoNapOpenAQ`, `BoNapThoiTiet`, `BoHopNhatNguon`, `BoVeBieuDo` (hỗ trợ Phát kiểm tra H1, H2) | `TapDuLieuSach`, `BoLamSachDuLieu` | `BoPhanTichPM25`, `BoVeBieuDo` (H1–H4 và phần dùng chung) |
| **Quan hệ OOP & Decorator** | Kế thừa `abc.ABC`, `@abstractmethod`, Quan hệ chứa, `@classmethod`, `@property`, `@staticmethod` | Quan hệ chứa (nhận `CauHinh`), `@property`, `@staticmethod` | Quan hệ chứa (nhận `CauHinh`), `@property`, `@staticmethod` |
| **Phương thức đặc biệt (Dunder)** | `__repr__`, `__eq__` | `__len__`, `__getitem__`, `__eq__`, `__repr__` | `__repr__`, `__getitem__`, `__len__` |
| **Ngoại lệ tự định nghĩa** | Định nghĩa cây `LoiDuAnError(Exception)` & phát `LoiCauHinhError`, `LoiNapDuLieuError`, `LoiGhepBangError` | Phát `DuLieuRongError`, `ThieuCotError` & bắt ngoại lệ tại `chay.py` | Phát `ThieuCotError`, `DuLieuRongError` |
| **Thư viện `pandas` & `numpy`** | Đọc CSV/JSON, xử lý múi giờ, `merge` theo khoá, kiểm tra mảng khoá & khảo sát 4 khuyết tật bằng `numpy`/`pandas` | Làm sạch 4 khuyết tật, `regex`, `groupby` gộp trùng giờ, lọc ngưỡng vector hoá bằng `numpy` | Tính thống kê vector hoá bằng `numpy`, `groupby`, bảng chéo, cửa sổ trượt (`rolling`/`shift`), `matplotlib` |
| **Kiểm thử `pytest` (Mục 5.5)** | `tests/test_nap.py` ($\ge 5$ hàm test) | `tests/test_lam_sach.py` ($\ge 5$ hàm test gồm làm sạch & CLI `chay.py` + tạo `tests/du_lieu_mau/`) | `tests/test_phan_tich.py`, `tests/test_bieu_do.py` ($\ge 6$ hàm test) |
| **Tài liệu kỹ thuật & Đóng gói** | `data/raw/CACH_LAY_DU_LIEU.md`, `tai_lieu/tu_dien_du_lieu.md`; hỗ trợ Phát kiểm tra H1, H2 | Xuất `ket_qua/`; **viết hoàn chỉnh `README.md` (8 mục)** | Xuất H1–H4 dưới dạng `.png` (`ket_qua/hinh/`) & chỉ số phân tích; **chủ trì kiểm tra và đóng gói kho Git** |
| **Nhiệm vụ chủ trì** | — | Báo cáo và slide thuyết trình | Theo dõi và điều phối tiến độ dự án, kiểm tra và đóng gói kho Git |

---

## 1. Nguyễn Hoàng Minh Nhật — OOP Cấu hình, Nạp đa nguồn, Khảo sát dữ liệu thô và hỗ trợ Phát kiểm tra biểu đồ H1, H2

### Những việc cần làm
1. **Lưu trữ dữ liệu ngoài, viết mã tải dữ liệu tự động (`tai_du_lieu.py`) & quản lý tệp gốc:**
   - Đưa bộ dữ liệu thô đã có sẵn (`hcmc_openaq_raw.csv`, `weather_hcm.json`) lên kho lưu trữ công khai (**Google Drive** hoặc **Kaggle**).
   - Viết tệp `tai_du_lieu.py` (đọc đường dẫn/liên kết tải từ `cau_hinh.yaml`, không hardcode) để người chấm chỉ cần chạy lệnh tải dữ liệu tự động về đúng thư mục `data/raw/`, kiểm tra đầy đủ tệp và sẵn sàng chạy toàn bộ dự án (`python tai_du_lieu.py` $\rightarrow$ `python chay.py --giai-doan tat-ca`).
   - Viết hoàn chỉnh `data/raw/CACH_LAY_DU_LIEU.md` (nguồn gốc OpenAQ v3 & Open-Meteo, liên kết Google Drive/Kaggle, phạm vi thời gian/trạm đo và hướng dẫn chạy lệnh tải); quản lý `PHAN_CONG.md`, `DUONG_DAN_KHO.txt`.
2. **Thiết kế lớp OOP cơ sở và cấu hình (`cau_hinh.yaml`, `cau_hinh.py`, `lop_co_so.py`):**
   - `cau_hinh.yaml`: Khai báo toàn bộ đường dẫn tương đối, liên kết tải dữ liệu từ Google Drive/Kaggle, tên cột, ngưỡng lọc, quy tắc chuẩn hoá trạm và `seed: 20262`.
   - Lớp `CauHinh` (`src/pm25_hcm/cau_hinh.py`): Đọc và kiểm tra tính hợp lệ của `cau_hinh.yaml`; cài đặt `@classmethod def tu_tep(...)`, các `@property` truy xuất tham số, và cài đè `__repr__`, `__eq__`.
   - Hệ thống ngoại lệ (`src/pm25_hcm/lop_co_so.py`): Định nghĩa lớp gốc `LoiDuAnError(Exception)` và các lớp con `LoiCauHinhError`, `LoiNapDuLieuError`, `ThieuCotError`, `DuLieuRongError`, `LoiGhepBangError`.
   - Lớp trừu tượng `BoNapDuLieu(ABC)` (`src/pm25_hcm/lop_co_so.py`): Có `@abstractmethod def nap(self) -> pd.DataFrame`, `@property`, `@staticmethod` kiểm tra tệp và `__repr__`.
3. **Lập trình OOP nạp và hợp nhất 2 nguồn (`src/pm25_hcm/nap.py` & `__init__.py`):**
   - Lớp con `BoNapOpenAQ(BoNapDuLieu)`: Cài đè `nap()`, dùng `pandas` đọc CSV/JSON (`encoding="utf-8-sig"` xử lý UTF-8 BOM), chuẩn hoá thời gian về đầu giờ địa phương `thoi_diem_gio` (`+07:00`).
   - Lớp con `BoNapThoiTiet(BoNapDuLieu)`: Cài đè `nap()`, làm phẳng JSON Open-Meteo, chuyển múi giờ từ `GMT/UTC` sang `Asia/Ho_Chi_Minh (+07:00)` tạo khoá `thoi_diem_gio`.
   - Lớp `BoHopNhatNguon`: Nhận `CauHinh`, `BoNapOpenAQ`, `BoNapThoiTiet` qua `__init__` (**quan hệ chứa — Composition**), dùng `numpy` & `pandas` kiểm tra tính duy nhất của khoá bên phải và thực hiện `merge(..., on="thoi_diem_gio", how="left", validate="many_to_one")`.
   - Viết hàm vỏ mỏng `nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame` và xuất 6 hàm công khai tại `src/pm25_hcm/__init__.py`.
4. **Khảo sát dữ liệu thô (`notebooks/1.0-khao-sat-ban-dau.ipynb`) & Từ điển dữ liệu:**
   - Dùng `pandas` và `numpy` khảo sát định lượng 4 nhóm khuyết tật trên dữ liệu thô trước khi bàn giao cho Lê Văn Đức làm sạch.
   - Viết `tai_lieu/tu_dien_du_lieu.md` mô tả đầy đủ ý nghĩa, kiểu, đơn vị, miền giá trị từng cột.
5. **Viết kiểm thử mô-đun nạp dữ liệu (`tests/test_nap.py`):**
   - Viết `tests/test_nap.py` ($\ge 5$ hàm test): Kiểm thử lớp `CauHinh`, `BoNapOpenAQ`, `BoNapThoiTiet`, `BoHopNhatNguon` và hàm `nap_du_lieu` (cả ca thường lẫn ca biên `pytest.raises`).
6. **Hỗ trợ Phát kiểm tra biểu đồ H1 và H2**
   - Nhật hỗ trợ Phát đối chiếu số liệu, rà soát nhãn trục, đơn vị và phần giải thích kết quả của hai biểu đồ.

### Yêu cầu cần đạt được
- **Đạt chuẩn OOP (Mục 5.1):** Có lớp trừu tượng `abc.ABC` + `@abstractmethod` với 2 lớp con cài đè; có quan hệ chứa trong `BoHopNhatNguon`; có `@classmethod`, `@staticmethod`, `@property`; cài đè `__repr__` và `__eq__` có sử dụng thực tế; phát đúng ngoại lệ kế thừa từ `Exception`.
- **Đạt điều kiện ghép 2 nguồn & quy mô dữ liệu (Phụ lục & Mục 3.11):** Ghép thêm cột bằng `merge` trên khoá có tên `thoi_diem_gio`, ghi log `len(trai), len(phai), len(ket_qua)`, đảm bảo **`len(ket_qua) == len(trai)`** (không nhân bản dòng), tổng số dòng sau làm sạch đạt **$\ge 20.000$ dòng**.
- **Đạt hợp đồng hàm `nap_du_lieu` (Mục 5.2):** Đúng chữ ký, không hardcode đường dẫn/tham số, **không ghi tệp** trong hàm `nap_du_lieu`.
- **Đạt chuẩn Kiểm thử, PEP 8 & Git (Mục 5.5, 5.6, 5.8):** `pytest -q` chạy qua toàn bộ test trong `test_nap.py` không cần mạng và không cần thư mục `data/`; mã tuân thủ PEP 8 ($\le 100$ ký tự/dòng), đủ type hints và docstring theo khuôn; cá nhân có **$\ge 10$ commit** rõ nghĩa.

---

## 2. Lê Văn Đức — OOP Làm sạch, Chuẩn hoá dữ liệu, Điều phối CLI (`chay.py`) & `README.md`

### Những việc cần làm
1. **Thiết kế lớp OOP và lập trình làm sạch dữ liệu (`src/pm25_hcm/lam_sach.py`):**
   - Lớp `TapDuLieuSach`: Đóng gói `DataFrame` sạch cùng siêu dữ liệu; cài đè có mục đích 4 phương thức đặc biệt **`__len__`** (trả về số dòng), **`__getitem__`** (trích xuất cột/lát cắt dữ liệu), **`__eq__`** (so sánh hai tập dữ liệu sạch để kiểm chứng tính bất biến), **`__repr__`** (hiển thị tóm tắt đối tượng) và gọi thực tế các phương thức này trong mã/test.
   - Lớp `BoLamSachDuLieu`: Nhận đối tượng `CauHinh` qua `__init__` (**quan hệ chứa — Composition**), cài đặt các **`@property`** (như `bang_thong_ke`, `danh_sach_cot_bat_buoc`) và **`@staticmethod`** (chuẩn hoá chuỗi bằng biểu thức chính quy `re`, kiểm tra miền giá trị bằng `numpy`), thực hiện:
     1. **Xử lý giá trị thiếu:** Loại bỏ bản ghi thiếu giá trị mục tiêu `pm25` (như 6.000 dòng trống của trạm `US Diplomatic Post`), bỏ các cột trống 100%, nội suy các khoảng khuyết ngắn của biến khí tượng theo cấu hình.
     2. **Xử lý bản ghi trùng:** Dùng `groupby` gộp 2.983 bản ghi đo theo giây/phút (`period_interval == "00:00:01"`) về trung bình theo giờ trên mỗi `(location_id, sensor_id, parameter_name, thoi_diem_gio)` và xoá dòng trùng lặp.
     3. **Xử lý kiểu dữ liệu sai & ngoại lai:** Ép kiểu số, lọc đúng `parameter_name == "pm25"`, dùng mặt nạ vector hoá `numpy` loại bỏ giá trị phi vật lý theo ngưỡng trong `cau_hinh.yaml` ($0 \le PM_{2.5} \le 500\,\mu\text{g/m}^3$, độ ẩm $[0, 100]\%$, lượng mưa $\ge 0$).
     4. **Chuẩn hoá danh mục:** Dùng biểu thức chính quy và bảng ánh xạ trong `cau_hinh.yaml` chuẩn hoá `location_name` (xử lý dấu chấm thừa, phân biệt các trạm trùng tên `Ngoai phong` theo `location_id`) và `parameter_units` (`"c"` $\rightarrow$ `"°C"`).
     5. **Tạo cột dẫn xuất bằng vector hoá NumPy/pandas:** `nam`, `thang`, `gio`, `mua` (`"mua_kho"` tháng 12–4, `"mua_mua"` tháng 5–11), `vuot_who`, `co_mua`, `muc_mua`.
   - Viết 2 hàm công khai vỏ mỏng khởi tạo đối tượng lớp và gọi phương thức:
     - `lam_sach(df: pd.DataFrame) -> pd.DataFrame`
     - `thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]`
2. **Lập trình điểm vào CLI (`chay.py`):**
   - Dùng `argparse` nhận `--giai-doan` (`nap`, `lam-sach`, `phan-tich`, `bieu-do`, `tat-ca`) và `--cau-hinh`.
   - Kết nối các lớp của cả 3 thành viên theo luồng dữ liệu một chiều (`data/raw/` $\rightarrow$ `data/interim/` $\rightarrow$ `data/processed/` $\rightarrow$ `ket_qua/`).
   - Thiết lập `logging` ghi vào `ket_qua/nhat_ky.log`, xuất bảng tổng hợp ra `ket_qua/bang/*.csv` và xuất tệp tổng hợp kết quả `ket_qua/tom_tat.json` theo đúng khuôn Mục 5.4.
3. **Tạo dữ liệu mẫu và viết kiểm thử (`tests/du_lieu_mau/`, `tests/test_lam_sach.py`):**
   - Tạo các tệp dữ liệu mẫu nhỏ (**$< 100\text{ KB}$**) trong `tests/du_lieu_mau/`, trong đó có tệp mẫu đã tính tay chính xác số lượng 4 loại khuyết tật.
   - Viết `tests/test_lam_sach.py`: Kiểm thử các phương thức của `TapDuLieuSach`, `BoLamSachDuLieu`, hàm `lam_sach`, `thong_ke_lam_sach` và kiểm thử CLI `chay.py`.
4. **Hoàn thiện `README.md`:**
   - **Phụ trách viết hoàn chỉnh toàn bộ tệp `README.md`** (đủ 8 mục bắt buộc, đối chiếu số liệu trực tiếp từ `ket_qua/tom_tat.json`).
5. **Chủ trì báo cáo và slide thuyết trình.** Tổng hợp kết quả của nhóm, biên soạn báo cáo và hoàn thiện bộ slide.

### Yêu cầu cần đạt được
- **Đạt chuẩn OOP (Mục 5.1):** Hai lớp `TapDuLieuSach` và `BoLamSachDuLieu` có trách nhiệm đơn nhất; có quan hệ chứa với `CauHinh`; dùng thực tế 4 phương thức đặc biệt (`__len__`, `__getitem__`, `__eq__`, `__repr__`), `@property` và `@staticmethod`; chủ động phát ngoại lệ tự định nghĩa (`DuLieuRongError`, `ThieuCotError`) và bắt ngoại lệ sạch tại `chay.py`.
- **Đạt hợp đồng hàm `lam_sach` & `thong_ke_lam_sach` (Mục 5.2):**
  - `lam_sach(df)` **không ghi tệp**, **không sửa `df` truyền vào**, gọi 2 lần trên cùng một `df` cho 2 kết quả bằng nhau hoàn toàn.
  - `thong_ke_lam_sach(truoc, sau)` trả về từ điển có **đúng 4 khoá**: `"gia_tri_thieu"`, `"ban_ghi_trung"`, `"kieu_sai"`, `"danh_muc_chuan_hoa"` với giá trị là `int`.
- **Đạt chuẩn CLI `chay.py` & `tom_tat.json` (Mục 5.3, 5.4):**
  - Mỗi giai đoạn xong in đúng 1 dòng `[xong] <giai-doan>`, ghi chi tiết số dòng vào/ra/loại vào `ket_qua/nhat_ky.log`.
  - Chạy thành công thoát mã `0`; có lỗi hoặc sai `--giai-doan` thì in rõ tệp/cột lỗi và thoát mã khác `0` (**không để lộ traceback**).
  - Chạy `--giai-doan tat-ca` offline hoàn toàn dưới **5 phút**, sinh ra `ket_qua/tom_tat.json` khớp 100% số liệu với `README.md`.
- **Đạt chuẩn Kiểm thử ca biên & bất biến (Mục 5.5):**
  - Đủ **3 kiểm thử ca biên bắt buộc** dùng `pytest.raises`: **bảng rỗng**, **bảng thiếu một cột bắt buộc**, **cột toàn giá trị thiếu**.
  - Đủ **1 kiểm thử bất biến**: so sánh kết quả `thong_ke_lam_sach` với đáp số tính tay trên tệp mẫu nhỏ.
  - Mỗi hàm công khai (`lam_sach`, `thong_ke_lam_sach`) có $\ge 2$ hàm kiểm thử cùng kiểm thử CLI `chay.py` chạy qua với `pytest -q`.
- **Đạt chuẩn PEP 8 & Git (Mục 5.6, 5.8):** Mã tuân thủ PEP 8 ($\le 100$ ký tự/dòng), đủ type hints và docstring theo khuôn; cá nhân có **$\ge 10$ commit** rõ nghĩa.

---

## 3. Nguyễn Tiến Phát — OOP Phân tích Vector hoá NumPy & Trực quan hoá dữ liệu (H1–H4)

### Những việc cần làm
1. **Thiết kế lớp OOP và lập trình phân tích số liệu (`src/pm25_hcm/phan_tich.py`):**
   - Lớp `BoPhanTichPM25`: Nhận đối tượng `CauHinh` qua `__init__` (**quan hệ chứa — Composition**), cài đặt **`@property`**, **`@staticmethod`** và cài đè phương thức đặc biệt **`__repr__`**, **`__getitem__`** (truy xuất nhanh chỉ số kết quả theo tên khoá):
     - Dùng **tính toán vector hoá bằng `numpy`** (`np.median`, `np.mean`, `np.std`, `np.percentile`, `np.corrcoef`, mảng mặt nạ boolean) để tính trung vị $PM_{2.5}$, tỷ lệ giờ vượt ngưỡng WHO ($15{,}0\,\mu\text{g/m}^3$), tỷ số chênh lệch giữa mùa khô (tháng 12–4) và mùa mưa (tháng 5–11), và phần trăm giảm $PM_{2.5}$ trung bình khi có mưa.
     - Dùng **`pandas` biến đổi và tổng hợp bảng**: `groupby` theo mùa/tháng/trạm/giờ, bảng chéo (`pivot_table`) giữa mức mưa và mùa, cửa sổ trượt (`rolling` 24 giờ) và độ trễ rửa trôi bụi sau mưa (`shift` 1–3 giờ).
     - Kiểm tra hợp lệ đầu vào và phát ngoại lệ `ThieuCotError`, `DuLieuRongError` từ `lop_co_so.py`.
   - Viết 2 hàm công khai vỏ mỏng khởi tạo `BoPhanTichPM25` và gọi phương thức:
     - `tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame`
     - `tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]`
2. **Thiết kế lớp OOP và lập trình trực quan hoá (`src/pm25_hcm/bieu_do.py`):**
   - Lớp `BoVeBieuDo`: Nhận đối tượng `CauHinh` qua `__init__` (**quan hệ chứa — Composition**), có **`@property`**, **`@staticmethod`**, và cài đè **`__repr__`**, **`__len__`** (số biểu đồ đã kết xuất); Phát duy trì phần dùng chung, trực tiếp thực hiện và xuất cả 4 biểu đồ `.png` ($\ge 150\text{ dpi}$) vào `thu_muc_ra` (`ket_qua/hinh/`):
     - **H1 — Phân bố PM2.5 theo mùa**. Phụ trách `_ve_h1_phan_bo_theo_mua`, so sánh phân bố và trung vị PM2.5 giữa mùa khô và mùa mưa. Tệp xuất là `h1_phan_bo_pm25_theo_mua.png`.
     - **H2 — Diễn biến theo tháng**. Phụ trách `_ve_h2_dien_bien_thang`, trình bày trung vị PM2.5, lượng mưa và tỷ lệ ngày–trạm có trung bình 24 giờ vượt ngưỡng WHO. Chỉ tính ngày–trạm đủ 24 giờ. Tệp xuất là `h2_dien_bien_thang_va_vuot_who.png`.
     - `h3_pm25_theo_cuong_do_mua_va_tre.png`: Nồng độ $PM_{2.5}$ trung bình theo cường độ mưa và độ trễ 1–3 giờ sau mưa.
     - `h4_tuong_quan_thoi_tiet_va_chu_ky_gio.png`: Chu kỳ $PM_{2.5}$ theo 24 giờ trong ngày giữa hai mùa và tương quan với nhiệt độ, độ ẩm, lượng mưa, tốc độ gió.
   - Viết hàm công khai vỏ mỏng: `ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]`.
3. **Viết kiểm thử (`tests/test_phan_tich.py`, `tests/test_bieu_do.py`):**
   - Viết `tests/test_phan_tich.py` và `tests/test_bieu_do.py` ($\ge 6$ hàm test: kiểm thử thường và ca biên `pytest.raises` cho `tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do`).
4. **Chủ trì theo dõi và điều phối tiến độ dự án.** Thống nhất các mốc hoàn thành với nhóm, theo dõi từng đầu việc và phối hợp xử lý khi có nguy cơ trễ hạn.
5. **Chủ trì kiểm tra và đóng gói kho Git.** Kiểm tra cấu trúc thư mục, `.gitignore` và `requirements.txt`, sau đó đóng gói kho để nộp.

### Yêu cầu cần đạt được
- **Đạt chuẩn OOP (Mục 5.1):** Hai lớp `BoPhanTichPM25` và `BoVeBieuDo` có trách nhiệm đơn nhất; có quan hệ chứa với `CauHinh`; có `@property`, `@staticmethod`, cài đè `__repr__`, `__getitem__`/`__len__` có mục đích; phát đúng ngoại lệ `ThieuCotError` khi tên cột trong `theo` không có trong `df` và `DuLieuRongError` khi bảng rỗng.
- **Đạt hợp đồng 3 hàm công khai & biểu đồ (Mục 5.2, 5.7, 8.4):**
  - `tong_hop(df, theo)` nhóm dữ liệu chính xác theo danh sách cột `theo`, không hardcode tên cột và phát `ThieuCotError` nếu thiếu cột.
  - `tra_loi_cau_hoi(df)` trả về `dict[str, object]` có từ 3 khoá trở lên, trả lời đủ 3 vế câu hỏi; cố định `seed` để chạy 2 lần ra kết quả giống hệt nhau.
  - `ve_bieu_do(df, thu_muc_ra)` chỉ ghi vào `thu_muc_ra`, trả về `list[Path]` gồm các tệp `.png` **$\ge 150\text{ dpi}$**, không gọi `plt.show()`, có dùng cột từ Nguồn 2, đủ nhãn trục + đơn vị + chú giải và không cắt trục gây hiểu nhầm.
  - Không đưa nội dung ngoài phạm vi (Mục 2.2: mô hình dự báo ML, kiểm định giả thuyết `p-value`, `t-test`, bootstrap) vào mã nguồn và kết quả.
- **Đạt chuẩn Kiểm thử, PEP 8 & Git (Mục 5.5, 5.6, 5.8):** Mỗi hàm trong 3 hàm (`tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do`) có $\ge 2$ hàm kiểm thử chạy qua với `pytest -q`; mã tuân thủ PEP 8 ($\le 100$ ký tự/dòng), đủ type hints và docstring theo khuôn; cá nhân có **$\ge 10$ commit** rõ nghĩa.
