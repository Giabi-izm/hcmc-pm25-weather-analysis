# Phân tích tác động của mùa mưa và thời tiết đến PM2.5 tại TP.HCM (2024–2026)

Kho mã nguồn làm việc nhóm cho đề tài phân tích nồng độ bụi mịn PM2.5 và dữ liệu thời tiết tại TP.HCM.

Trước khi bắt đầu, vui lòng đọc qua:
- [Phân công chi tiết](phan_cong/PHAN_CONG_CHI_TIET.md)
- [Quy tắc làm việc chung](phan_cong/QUY_TAC_LAM_VIEC.md)

---

## 1. Yêu cầu môi trường

- **Git**
- **Python 3.10+** (khuyến nghị Python 3.12)

---

## 2. Clone dự án và cài đặt

### Bước 1: Clone kho mã về máy

```bash
git clone https://github.com/Giabi-izm/hcmc-pm25-weather-analysis.git
cd hcmc-pm25-weather-analysis
```

### Bước 2: Tạo và kích hoạt môi trường ảo (`.venv`)

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```
*(Nếu dùng CMD: `.venv\Scripts\activate.bat`)*

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Bước 3: Cài đặt thư viện

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 3. Quy trình cộng tác với Git

> **Lưu ý:** Không code và push trực tiếp lên nhánh `main`.

1. **Cập nhật nhánh `main` mới nhất và tạo nhánh riêng theo phần việc** (ví dụ `tv1-nap`, `tv2-lam-sach`, `tv3-phan-tich`):
   ```bash
   git checkout main
   git pull origin main
   git checkout -b tv2-lam-sach
   ```

2. **Commit đều theo tiến độ** (tối thiểu 10 commit/người, thông điệp tiếng Việt không dấu, mô tả rõ việc đã làm):
   ```bash
   git status
   git add <cac-tep-da-sua>
   git commit -m "Them lop BoLamSachDuLieu va xu ly gia tri thieu"
   ```

3. **Kiểm tra trước khi đẩy code và tạo Pull Request (PR):**
   ```bash
   pytest -q
   git push -u origin <ten-nhanh-cua-ban>
   ```
   Sau đó vào GitHub tạo **Pull Request** từ nhánh của bạn sang `main` để nhóm cùng kiểm tra và gộp (merge).

4. **Đồng bộ khi `main` có cập nhật mới từ thành viên khác:**
   ```bash
   git checkout main
   git pull origin main
   git checkout <ten-nhanh-cua-ban>
   git merge main
   ```

---

## 4. Lưu ý nhanh

- **Thư mục `data/raw/` chỉ đọc:** Không chỉnh sửa hoặc ghi đè dữ liệu thô (đặc biệt không mở CSV bằng Excel rồi lưu lại).
- **Không đưa tệp rác lên Git:** Các thư mục `.venv/`, `data/interim/`, `data/processed/`, `ket_qua/` đã được loại trừ sẵn trong `.gitignore`.
- **Quy ước viết code:** Đặt tên định danh tiếng Việt không dấu, chuẩn PEP 8 (≤ 100 ký tự/dòng), có type hints và docstring theo [QUY_TAC_LAM_VIEC.md](phan_cong/QUY_TAC_LAM_VIEC.md).
