# Tac dong cua mua mua va thoi tiet den nong do bui min PM2.5 tai TP.HCM (2024–2026)

## Cau hoi phan tich

Trong giai doan 2024–2026 tai TP.HCM, nong do bui min PM2.5 trung vi va ty le so gio vuot nguong an toan cua WHO ($15{,}0\,\mu\text{g/m}^3$) chenh lech nhau bao nhieu lan giua mua kho (thang 12–4) voi mua mua (thang 5–11), va luong mua theo gio lam giam muc PM2.5 trung binh bao nhieu phan tram?

## Nguon du lieu

- **Nguon 1 — OpenAQ v3 (`data/raw/hcmc_openaq_raw.csv`):** Du lieu quan trac chat luong khong khi theo gio tu cac tram tai TP.HCM (gom `location_id`, `location_name`, `sensor_id`, `parameter_name`, `parameter_units`, `value`, `datetime_from_local`, ...).
- **Nguon 2 — Open-Meteo Archive (`data/raw/weather_hcm.json`):** Du lieu khi tuong theo gio tai TP.HCM (gom `temperature_2m`, `relative_humidity_2m`, `precipitation`, `wind_speed_10m`), duoc quy doi tu mui gio UTC sang `Asia/Ho_Chi_Minh (+07:00)` va ghep theo khoa `thoi_diem_gio`.

## Cach chay

1. Dat cac tep du lieu tho (`hcmc_openaq_raw.csv` va `weather_hcm.json`) vao thu muc `data/raw/`.
2. Tao moi truong ao, cai dat thu vien va chay toan bo quy trinh:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Chay bo kiem thu don vi (offline):

```powershell
pytest -q
```

## Cau truc thu muc

```text
hcmc-pm25-weather-analysis/
├── cau_hinh.yaml          # Tham so cau hinh tap trung (duong dan, nguong loc, chuan hoa)
├── chay.py                # Diem vao CLI dieu phoi 4 giai doan (nap -> lam-sach -> phan-tich -> bieu-do)
├── requirements.txt       # Danh sach thu vien phu thuoc
├── data/
│   ├── raw/               # Du lieu tho OpenAQ & Open-Meteo
│   ├── interim/           # Du lieu sau hop nhat (du_lieu_hop_nhat.csv)
│   └── processed/         # Du lieu sach dung cho phan tich (du_lieu_sach.csv)
├── ket_qua/
│   ├── bang/              # Cac bang thong ke CSV
│   ├── hinh/              # 4 bieu do PNG (>= 150 dpi)
│   ├── tom_tat.json       # Ket qua tong hop tra loi cau hoi nghien cuu
│   └── nhat_ky.log        # Nhat ky chay quy trinh
├── notebooks/             # Notebook khao sat va kiem thu tung phuong thuc
├── src/pm25_hcm/          # Ma nguon chinh (cau_hinh, lop_co_so, nap, lam_sach, phan_tich, bieu_do)
└── tests/                 # Bo kiem thu pytest va du lieu mau nho (< 100 KB)
```

## Danh sach lop

| Ten lop | Tep chua | Trach nhiem |
| :--- | :--- | :--- |
| `CauHinh` | `src/pm25_hcm/cau_hinh.py` | Doc va xac thuc tham so cau hinh tu tep `cau_hinh.yaml`. |
| `LoiDuAnError` (va cac lop con) | `src/pm25_hcm/lop_co_so.py` | Dinh nghia he thong ngoai le chuan hoa cho toan du an. |
| `BoNapDuLieu` | `src/pm25_hcm/lop_co_so.py` | Lop truu tuong (`ABC`) dinh nghia khuon chung cho cac bo nap du lieu. |
| `BoNapOpenAQ` | `src/pm25_hcm/nap.py` | Nap du lieu quan trac khong khi OpenAQ va chuan hoa moc gio dia phuong. |
| `BoNapThoiTiet` | `src/pm25_hcm/nap.py` | Nap JSON Open-Meteo, quy doi mui gio sang `+07:00` va kiem tra duy nhat khoa. |
| `BoHopNhatNguon` | `src/pm25_hcm/nap.py` | Hop nhat nguon OpenAQ va Open-Meteo theo `thoi_diem_gio` (`many_to_one`). |
| `TapDuLieuSach` | `src/pm25_hcm/lam_sach.py` | Dong goi DataFrame sach, ho tro `__len__`, `__getitem__`, `__eq__`, `__repr__`. |
| `BoLamSachDuLieu` | `src/pm25_hcm/lam_sach.py` | Lam sach 4 nhom khuyet tat, chuan hoa danh muc va tao cac cot dan xuat. |
| `BoPhanTichPM25` | `src/pm25_hcm/phan_tich.py` | Tinh thong ke mo ta vector hoa bang NumPy/pandas va tra loi cau hoi nghien cuu. |
| `BoVeBieuDo` | `src/pm25_hcm/bieu_do.py` | Truc quan hoa va xuat 4 bieu do PNG do phan giai cao (`>= 150 dpi`). |

## Quyet dinh lam sach du lieu

| Khuyet tat gap phai | Cach xu ly | Ly do chon cach do |
| :--- | :--- | :--- |
| Cot trong 100% hoac thieu nhieu (`locality`, `meas_*`, `summary_*`) | Loai bo hoan toan cac cot theo danh sach `cot_bo_hoan_toan` | Khong mang thong tin phan tich, neu giu lai se lam `dropna()` xoa nham du lieu hop le. |
| Gia tri thieu o cac cot do dac | Voi bang lon (`> 10.000` dong) thi loai bo dong thieu; bang nho thi dien `mean`/`mode` cho cot phu | Bao toan tinh trung thuc cua bien muc tieu `pm25` khi du lieu lon va tranh mat mau khi test nho. |
| Ban ghi trung gio theo tram & cam bien | Gop trung theo bo khoa `(location_id, sensor_id, parameter_name, thoi_diem_gio)` | Giu dung moi tram va cam bien trong cung mot gio, khong gop nham cac tram khac nhau. |
| Sai kieu du lieu & gia tri ngoai nguong vat ly (`pm25 < 0` hoac `> 500`, khac `pm25`) | Ep kieu chuan (`datetime`, `float`, `int`) va loc bo cac dong ngoai nguong | Loai bo nhieu cam bien thay vi ep ve bien de khong lam sai lech trung vi va phan bo. |
| Ten tram va don vi viet khong dong nhat (`"ug/m3"`, `"c"`, dau cham thua) | Chuan hoa chuoi va anh xa theo bang trong `cau_hinh.yaml` | Dam bao `groupby` theo tram khong bi tach nhom do khac dau cham hay khoang trang. |

## Ket qua chinh

Cac con so duoi day khop voi `ket_qua/tom_tat.json`:

- **Trung vi PM2.5 chung:** `28.9` $\mu\text{g/m}^3$ · **Ty le gio vuot nguong WHO:** `88.06%`.
- **So sanh mua kho vs mua mua:**
  - Trung vi mua kho: `25.4` $\mu\text{g/m}^3$ (ty le vuot WHO: `92.26%`).
  - Trung vi mua mua: `30.53` $\mu\text{g/m}^3$ (ty le vuot WHO: `86.65%`).
  - Ty so trung vi mua kho / mua mua: `0.83` lan.
- **Tac dong cua mua theo gio:**
  - PM2.5 trung binh khi khong mua: `31.78` $\mu\text{g/m}^3$.
  - PM2.5 trung binh khi co mua: `28.97` $\mu\text{g/m}^3$ (**giam `8.84%`**).
  - Do tre sau mua: `28.97` (1h), `29.17` (2h), `29.47` (3h) $\mu\text{g/m}^3$.

## Moi truong

- **Python:** `3.13.7`
- **He dieu hanh:** Windows 11 (PowerShell)
