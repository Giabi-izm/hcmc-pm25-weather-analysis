# QUY TẮC & QUY ƯỚC LÀM VIỆC CHUNG (3 THÀNH VIÊN)

---

## 1. Số lượng commit và quy tắc Git bắt buộc của mỗi người (Mục 5.8)

- **Số lần commit tối thiểu:** Mỗi thành viên bắt buộc có **từ 10 commit trở lên** ($\ge 10$ commit/người), rải đều theo tiến độ công việc.
  - *Cấm:* Gộp toàn bộ bài làm vào 1–2 commit hoặc để một người commit thay cho cả nhóm (sẽ bị trừ điểm nặng ở tiêu chí tái lập & bàn giao).
- **Thông điệp commit:** Phải mô tả rõ công việc đã làm (viết tiếng Việt không dấu, thống nhất cả nhóm).
  - *Đạt:* `Them lop BoNapOpenAQ va kiem thu cot thoi_diem_gio`, `Xu ly 4 khuyet tat trong lam_sach va them ca bien`
  - *Không đạt:* `update`, `fix`, `commit lan 3`, `sua loi`, `done`
- **Quy trình nhánh:** Không code trực tiếp trên nhánh `main`. Mỗi người làm việc trên nhánh riêng (ví dụ `tv1-nap`, `tv2-lam-sach`, `tv3-phan-tich`), chạy `pytest -q` qua hết rồi mới gộp (merge/PR) về `main`.
- **Đóng băng kho mã:** Sau hạn nộp bài tuyệt đối không commit thêm (mọi commit có dấu thời gian sau hạn nộp đều không được tính).
- **Khớp bảng phân công:** Tổng số commit của từng người trong lịch sử Git phải khớp chính xác với cột `Số commit` trong file `PHAN_CONG.md` ở thư mục gốc.

---

## 2. Quy ước viết mã nguồn chung cho cả 3 người (Mục 5.1, 5.2, 5.6, 5.7)

1. **Đặt tên định danh:** Thống nhất dùng **tiếng Việt không dấu** trong toàn bộ dự án:
   - Tên lớp và ngoại lệ: `CamelCase` (ví dụ `BoNapOpenAQ`, `BoLamSachDuLieu`, `ThieuCotError`).
   - Tên hàm, phương thức, biến, tên cột: `chu_thuong_gach_duoi` (ví dụ `nap_du_lieu`, `thoi_diem_gio`).
2. **Định dạng PEP 8:**
   - Thụt lề **4 khoảng trắng**, mỗi dòng **không quá 100 ký tự**.
   - Mọi hàm và phương thức công khai bắt buộc có **chú thích kiểu (type hints)** cho cả tham số và giá trị trả về.
3. **Khuôn docstring bắt buộc** cho mọi lớp, phương thức công khai và 6 hàm ở `__init__.py`:
   ```python
   def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
       """Tong hop so lieu theo cac cot duoc chi dinh.

       Tham so:
           df: bang du lieu da lam sach.
           theo: danh sach ten cot dung de nhom.

       Tra ve:
           Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

       Ngoai le:
           ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
       """
   ```
4. **Không viết cứng (hardcode) và không dùng đường dẫn tuyệt đối:**
   - Mọi đường dẫn, tên cột, ngưỡng lọc, quy tắc chuẩn hoá và `seed: 20262` phải đọc từ `cau_hinh.yaml`.
   - Chỉ dùng đường dẫn tương đối tính từ thư mục gốc dự án (cấm dùng `D:\...`, `C:\...`, `/home/...`).
5. **Ngoại lệ và nhật ký:**
   - Mọi lỗi do chương trình chủ động phát ra phải dùng lớp ngoại lệ tự định nghĩa kế thừa từ `Exception` trong `lop_co_so.py` (không `raise ValueError` trần).
   - Ghi nhật ký bằng `logging` vào `ket_qua/nhat_ky.log`, không dùng `print()` để dò lỗi.
6. **Không để mã rác và tác dụng phụ:**
   - Không có mã thực thi ở mức mô-đun bên ngoài `if __name__ == "__main__":`.
   - Xoá hết hàm không gọi, biến không dùng, khối `except` rỗng, và không gọi `plt.show()`.

---

## 3. Quy tắc dữ liệu và khớp nối giữa 3 người (Mục 4.1 & Phụ lục)

1. **4 quy tắc dữ liệu bất khả xâm phạm:**
   - `data/raw/` **chỉ đọc** (cấm mở bằng Excel rồi lưu lại hay dùng mã ghi vào `data/raw/`).
   - Dữ liệu chảy một chiều: `data/raw/` (+ `external/`) $\rightarrow$ `data/interim/` $\rightarrow$ `data/processed/` $\rightarrow$ `ket_qua/`.
   - Xoá sạch `interim/`, `processed/`, `ket_qua/` rồi chạy `python chay.py --giai-doan tat-ca` phải tạo lại được toàn bộ kết quả y hệt.
   - Không đẩy `data/`, `.venv/`, `__pycache__/`, `ket_qua/` lên GitHub (đã chặn trong `.gitignore`, giữ kho GitHub $< 50\text{ MB}$).
2. **Hợp đồng khớp nối dữ liệu giữa 3 người:**
   - **Khoá ghép duy nhất giữa 2 nguồn:** Cột `thoi_diem_gio` đã chuẩn hoá về đầu giờ địa phương `+07:00` (`YYYY-MM-DD HH:00:00+07:00`).
   - **Cột sạch chuẩn hoá chung** (TV2 xuất ra để TV3 dùng): `thoi_diem_gio`, `location_id`, `ten_tram_chuan`, `pm25`, `temperature_2m`, `relative_humidity_2m`, `precipitation`, `wind_speed_10m`, `nam`, `thang`, `gio`, `mua` (`"mua_kho"` / `"mua_mua"`), `vuot_who`, `co_mua`, `muc_mua`.
   - **Đồng bộ con số báo cáo:** Mọi số liệu viết trong `README.md`, `tai_lieu/BAO_CAO.pdf` và `tai_lieu/SLIDE.pdf` phải lấy trực tiếp từ `ket_qua/tom_tat.json` của lần chạy cuối cùng.

---

## 4. Yêu cầu kiểm thử, phạm vi cấm và bảo vệ cá nhân (Mục 2.2, 5.5, 8.6)

- **Kiểm thử (`pytest`):** Mỗi người tự viết kiểm thử cho mô-đun của mình (tối thiểu 2 hàm test/hàm công khai, đặt tên `test_<ten_ham>_<tinh_huong>`), dùng dữ liệu mẫu `< 100 KB` trong `tests/du_lieu_mau/`. Lệnh `pytest -q` chạy từ thư mục gốc phải qua 100% mà không cần mạng và không cần thư mục `data/`.
- **Nội dung CẤM đưa vào bài (0 điểm, Mục 2.2):** Không huấn luyện mô hình học máy (`fit` dự báo, phân loại, gom cụm), không kiểm định giả thuyết thống kê (`p-value`, `t-test`, khoảng tin cậy, bootstrap), không làm giao diện web/dashboard.
- **Trách nhiệm vấn đáp cá nhân (Quyền phủ quyết — Mục 6.2 & 8.6):** Mỗi thành viên phải hiểu và giải thích được từng dòng mã mình đứng tên, đồng thời tự sửa được một yêu cầu nhỏ ngay tại chỗ khi bảo vệ (nếu không giải thích được phần mã đứng tên thì phần đóng góp đó không được tính điểm).
