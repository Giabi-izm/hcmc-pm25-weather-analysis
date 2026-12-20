# Cách lấy dữ liệu thô (`data/raw/`)

Dữ liệu thô đã được đặt sẵn trong thư mục `data/raw/` trên Git theo yêu cầu nộp bài. Nếu cần tải lại bản gốc hoặc thu thập mới từ API, hãy thực hiện theo một trong các cách sau.

## 1. Tải tự động bằng lệnh (Khuyên dùng)

Chạy lần lượt hai lệnh dưới đây tại thư mục gốc dự án (không cần API key):

```powershell
python tai_du_lieu.py
python chay.py --giai-doan tat-ca
```

- Lệnh mặc định tự động tải từ Kaggle, nếu lỗi sẽ chuyển sang Google Drive theo cấu hình trong `cau_hinh.yaml`.
- Thêm `--tai-lai` để ép tải lại dù tệp đã có sẵn.
- Thêm `--tu-api` để chạy mô-đun phụ `scripts/tai_du_lieu_api.py` thu thập mới qua API.

## 2. Tải thủ công

- Kaggle Dataset (CC BY 4.0): [tải tại đây](https://www.kaggle.com/datasets/nhathoang42/hcmc-pm2-5-weather-analysis-2024-2026)
- Thư mục Google Drive: [tải tại đây](https://drive.google.com/drive/folders/1menUWb5Hfef4E8PZc9GuSQ7l9Rkd_Gqc?usp=sharing)
- Tệp `hcmc_openaq_raw.csv`: [tải tại đây](https://drive.usercontent.google.com/download?id=1Q5qymfZywjuS_IbzJDojGhPiWL-B1NDN&export=download&confirm=t)
- Tệp `weather_hcm.json`: [tải tại đây](https://drive.usercontent.google.com/download?id=1D0-H-rc5RJLUeGARoZ2MPXRqhdnehCjs&export=download&confirm=t)

## 3. Nguồn gốc dữ liệu (API gốc)

- OpenAQ API v3 (https://api.openaq.org/v3): Nguồn dữ liệu bụi mịn PM2.5 theo giờ (cần OPENAQ_API_KEY đặt qua biến môi trường hoặc nhập lúc chạy:
    `$env:OPENAQ_API_KEY = "khoa_openaq"; python tai_du_lieu.py --tu-api`)
- Sensor.Community Archive (https://archive.sensor.community/): Nguồn bổ sung dữ liệu PM2.5 nửa đầu năm 2024 tại TP.HCM (mở công khai, không cần API key).
- Open-Meteo Historical Weather API (CC BY 4.0, không cần API key): [tải trực tiếp tại đây](https://archive-api.open-meteo.com/v1/archive?latitude=10.790861&longitude=106.71088&start_date=2023-12-31&end_date=2026-11-30&hourly=temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m&timezone=GMT)


**Lưu ý:** Dữ liệu tải trực tiếp từ API gốc có thể cập nhật nhẹ theo nhà cung cấp; để tái lập đúng 100% số liệu báo cáo, hãy dùng bản chụp cố định ở Mục 1 (`python tai_du_lieu.py`) hoặc Mục 2.
