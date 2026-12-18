# Từ điển dữ liệu

Bộ dữ liệu gồm các phép đo bụi mịn PM2.5 từ OpenAQ v3 (kèm dữ liệu bổ sung nửa đầu năm 2024 từ Sensor.Community) và dữ liệu khí tượng theo giờ từ Open-Meteo tại TP.HCM giai đoạn 2024-2026.

## 1. Dữ liệu quan trắc PM2.5 (hcmc_openaq_raw.csv)

**Thời gian và chu kỳ đo**

- **thoi_diem_gio (giờ +07:00):** Mốc thời gian đầu giờ theo giờ địa phương, dùng làm khóa ghép hai bảng - **Miền:** 2024-01-01 đến 2026-11-30.
- **datetime_from_utc (UTC):** Mốc thời gian bắt đầu kỳ đo theo giờ quốc tế - **Miền:** chuỗi ISO-8601 đuôi Z.
- **datetime_from_local (giờ +07:00):** Mốc thời gian bắt đầu kỳ đo theo giờ địa phương - **Miền:** chuỗi ISO-8601 đuôi +07:00.
- **timezone:** Múi giờ chuẩn của trạm - **Miền:** Asia/Ho_Chi_Minh.
- **period_label:** Nhãn chu kỳ lấy mẫu - **Miền:** 1hour, raw.
- **period_interval (HH:MM:SS):** Độ dài khoảng thời gian đo - **Miền:** 01:00:00, 00:00:01, not_reported.

**Định danh trạm, vị trí và thiết bị**

- **location_id:** Mã định danh trạm quan trắc - **Miền:** số nguyên dương.
- **location_name:** Tên trạm quan trắc (được chuẩn hóa ở bước làm sạch) - **Miền:** chuỗi ký tự tên trạm.
- **sensor_id:** Mã định danh cảm biến đo đặt tại trạm - **Miền:** số nguyên dương.
- **location_latitude (°N):** Vĩ độ địa lý của trạm - **Miền:** 10.76 đến 10.88 (khu vực TP.HCM).
- **location_longitude (°E):** Kinh độ địa lý của trạm - **Miền:** 106.64 đến 106.80 (khu vực TP.HCM).
- **provider_name:** Tên đơn vị cung cấp dữ liệu - **Miền:** Sensor.Community, Ho Chi Minh City, AirGradient, HabitatMap.
- **instrument:** Tên dòng thiết bị hoặc cảm biến đo bụi mịn - **Miền:** chuỗi ký tự (SDS011, Government Monitor, HabitatMap Sensor, AirGradient).
- **site_history:** Tên vị trí đặt cảm biến theo lịch sử từng thời kỳ - **Miền:** chuỗi ký tự tên điểm đặt.
- **site_lat (°N):** Vĩ độ theo lịch sử vị trí đặt cảm biến - **Miền:** 10.76 đến 10.88.
- **site_lon (°E):** Kinh độ theo lịch sử vị trí đặt cảm biến - **Miền:** 106.64 đến 106.80.

**Thông số và giá trị đo**

- **parameter_name:** Tên thông số đo - **Miền:** pm25.
- **parameter_units:** Đơn vị đo nồng độ - **Miền:** µg/m³.
- **value (µg/m³):** Giá trị nồng độ PM2.5 đo được từ nguồn gốc - **Miền:** 0-500.

**Nguồn gốc bản ghi**

- **data_source:** Nguồn thu thập dữ liệu - **Miền:** OpenAQ, Sensor.Community.
- **source_endpoint:** Tên điểm cuối API thu thập dữ liệu - **Miền:** hours, measurements, archive.
- **source_url:** Đường dẫn API hoặc tệp lưu trữ gốc của bản ghi - **Miền:** chuỗi URL hợp lệ.

## 2. Dữ liệu thời tiết theo giờ (weather_hcm.json)

- **time (giờ GMT):** Mốc thời gian theo giờ gốc từ Open-Meteo, đổi sang thoi_diem_gio +07:00 khi nạp - **Miền:** 2023-12-31 đến 2026-11-30.
- **temperature_2m (°C):** Nhiệt độ không khí ở độ cao 2 m - **Miền:** 5-50.
- **relative_humidity_2m (%):** Độ ẩm tương đối ở độ cao 2 m - **Miền:** 0-100.
- **precipitation (mm):** Tổng lượng mưa trong giờ - **Miền:** >= 0.
- **wind_speed_10m (km/h):** Tốc độ gió ở độ cao 10 m - **Miền:** >= 0.

## 3. Cột đổi tên và cột tạo thêm trong dữ liệu sạch (du_lieu_sach.csv)

Tệp dữ liệu sạch gồm 33 cột: 22 cột từ bảng PM2.5 (cột value đổi tên thành pm25), 4 cột khí tượng từ Open-Meteo (giữ nguyên tên và đơn vị, bỏ cột time) và 7 cột tạo thêm dưới đây.

- **pm25 (µg/m³):** Nồng độ bụi mịn PM2.5 theo giờ đã lọc ngưỡng và gộp trùng - **Miền:** 0-500.
- **nam:** Năm theo giờ địa phương - **Miền:** 2024-2026.
- **thang:** Tháng trong năm theo giờ địa phương - **Miền:** 1-12.
- **gio:** Giờ trong ngày theo giờ địa phương - **Miền:** 0-23.
- **mua:** Mùa khí hậu tại TP.HCM - **Miền:** mua_kho (tháng 12-4), mua_mua (tháng 5-11).
- **co_mua:** Chỉ báo giờ có mưa (precipitation >= 0.1 mm) hay không - **Miền:** True, False.
- **muc_mua:** Phân loại cường độ mưa theo giờ - **Miền:** khong_mua (< 0.1 mm), mua_nhe (0.1-2.5 mm), mua_vua_to (>= 2.5 mm).
- **vuot_who:** Chỉ báo vượt ngưỡng khuyến cáo 24 giờ của WHO (pm25 > 15.0 µg/m³) - **Miền:** True, False.

