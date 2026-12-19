"""Mo-dun phu crawl truc tiep du lieu PM2.5 (OpenAQ v3 + Sensor.Community) va Open-Meteo."""

from __future__ import annotations

import csv
import gzip
import json
import os
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from pm25_hcm.cau_hinh import CauHinh
from pm25_hcm.lop_co_so import LoiTaiDuLieuError

# Múi giờ Việt Nam (UTC+7) dùng để đổi mốc thời gian từ UTC sang giờ địa phương
GIO_VN = timezone(timedelta(hours=7))

# Địa chỉ API, giới hạn bản ghi mỗi trang và khoảng thời gian lấy dữ liệu OpenAQ v3
URL_OPENAQ_GOC = "https://api.openaq.org/v3/sensors"
GIOI_HAN_TRANG = 1000
KHOANG_THOI_GIAN_GIO = ("2023-12-31T17:00:00Z", "2026-11-30T17:00:00Z")
KHOANG_THOI_GIAN_HABITATMAP = ("2026-08-01T00:00:00Z", "2026-10-01T00:00:00Z")

# Địa chỉ và tham số gọi Open-Meteo Archive API cho khu vực TP.HCM
URL_OPEN_METEO = "https://archive-api.open-meteo.com/v1/archive"
THAM_SO_OPEN_METEO = {
    "latitude": 10.790861,
    "longitude": 106.71088,
    "start_date": "2023-12-31",
    "end_date": "2026-11-30",
    "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
    "timezone": "GMT",
}

# Thứ tự 22 cột của tệp CSV đầu ra (dùng chung cho OpenAQ và Sensor.Community)
COT_OPENAQ = [
    "thoi_diem_gio",
    "location_id",
    "location_name",
    "sensor_id",
    "location_latitude",
    "location_longitude",
    "timezone",
    "provider_name",
    "instrument",
    "parameter_name",
    "parameter_units",
    "value",
    "period_label",
    "period_interval",
    "datetime_from_utc",
    "datetime_from_local",
    "source_endpoint",
    "site_history",
    "site_lat",
    "site_lon",
    "data_source",
    "source_url",
]

# Danh mục 14 trạm khảo sát từ OpenAQ (/v3/locations), không chứa số đo PM2.5;
# dùng để ghép thông tin trạm vào từng dòng đo theo sensor_id.
# Định dạng: sensor_id: (location_id, tên trạm, vĩ độ, kinh độ, nhà cung cấp, thiết bị)
DANH_MUC_TRAM: dict[str, tuple[str, str, str, str, str, str]] = {
    "21631": (
        "7440",
        "US Diplomatic Post: Ho Chi Minh City",
        "10.782773",
        "106.700035",
        "Ho Chi Minh City",
        "Government Monitor",
    ),
    "11357424": (
        "3276359",
        "CMT8",
        "10.78533",
        "106.67029",
        "AirGradient",
        "AirGradient Open Air (O-1PS)",
    ),
    "13332026": (
        "4743591",
        "Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM, Cơ sở Linh Trung.",
        "10.876939",
        "106.797617",
        "AirGradient",
        "Unknown AirGradient Sensor",
    ),
    "14325346": (
        "6068138",
        "Care Centre",
        "10.774491",
        "106.661026",
        "AirGradient",
        "AirGradient ONE Generation 9 (I-9PSL-DE)",
    ),
    "15694534": (
        "6273386",
        "VNUHCMUS CAMPUS 1",
        "10.761968",
        "106.682582",
        "AirGradient",
        "Unknown AirGradient Sensor",
    ),
    "17137235": (
        "6473874",
        "Ngoai phong",
        "10.844841172",
        "106.794992387",
        "HabitatMap",
        "HabitatMap Sensor",
    ),
    "17150189": (
        "6475641",
        "Lầu 2 VP ngoài nhà",
        "10.8437064",
        "106.7952085",
        "HabitatMap",
        "HabitatMap Sensor",
    ),
    "17167219": (
        "6477971",
        "Ngoai nha",
        "10.8437064",
        "106.7952085",
        "HabitatMap",
        "HabitatMap Sensor",
    ),
    "17167220": (
        "6477970",
        "Ngoai nha",
        "10.8437064",
        "106.7952085",
        "HabitatMap",
        "HabitatMap Sensor",
    ),
    "17313797": (
        "6497944",
        "Ngoai phong",
        "10.851956346",
        "106.772126891",
        "HabitatMap",
        "HabitatMap Sensor",
    ),
    "17545842": (
        "6529523",
        "Phong nuoc nn",
        "10.846920949",
        "106.794846542",
        "HabitatMap",
        "HabitatMap Sensor",
    ),
    "17545843": (
        "6529522",
        "2E5 nn",
        "10.847022698",
        "106.794313453",
        "HabitatMap",
        "HabitatMap Sensor",
    ),
    "17560414": (
        "6531525",
        "E5nn",
        "10.846996684",
        "106.794217564",
        "HabitatMap",
        "HabitatMap Sensor",
    ),
    "17769429": (
        "6552005",
        "Linh Trung (Vietnam)",
        "10.87691",
        "106.79757",
        "AirGradient",
        "AirGradient Open Air Generation 1 (O-1PST)",
    ),
}


def chon_duong_dan_ra(dich_goc: Path, ghi_de: bool) -> Path:
    """Chon duong dan luu du lieu API de khong ghi de ban co san neu chua bat --ghi-de.

    Tham so:
        dich_goc: duong dan dich mac dinh doc tu cau_hinh.yaml.
        ghi_de: cho phep ghi de thang vao dich_goc neu True.

    Tra ve:
        Duong dan tep dich an toan de ghi du lieu API.

    Ngoai le:
        Khong phat ngoai le truc tiep.
    """
    # Nếu tệp đích đã có và chưa bật --ghi-de thì thêm hậu tố _api
    if ghi_de or not dich_goc.exists():
        return dich_goc
    return dich_goc.with_name(f"{dich_goc.stem}_api{dich_goc.suffix}")


def tai_noi_dung_http(yeu_cau: Request | str, so_lan: int = 5) -> bytes:
    """Gui yeu cau HTTP va tu thu lai khi ngat ket noi hoac may chu ban (429/5xx).

    Tham so:
        yeu_cau: chuoi URL hoac doi tuong urllib.request.Request.
        so_lan: so lan thu toi da cho moi yeu cau.

    Tra ve:
        Du lieu byte doc duoc tu phan hoi HTTP.

    Ngoai le:
        HTTPError: khi gap loi HTTP khong the thu lai hoac het so lan thu.
        LoiTaiDuLieuError: khi het so lan thu ma ket noi mang van loi.
    """
    for lan in range(1, so_lan + 1):
        try:
            with urlopen(yeu_cau, timeout=60) as phan_hoi:
                return phan_hoi.read()
        except HTTPError as loi:
            # Chỉ thử lại khi server báo quá tải (429) hoặc lỗi tạm thời (5xx)
            if loi.code not in (429, 500, 502, 503, 504) or lan == so_lan:
                raise
        except OSError as loi:
            # Bắt lỗi mạng và ngắt kết nối đột ngột (URLError, RemoteDisconnected, timeout)
            if lan == so_lan:
                raise LoiTaiDuLieuError(
                    f"Loi ket noi HTTP sau {so_lan} lan thu: {loi}"
                ) from loi
        # Chờ tăng dần (1s, 2s, 4s, 8s) trước khi gửi lại yêu cầu
        cho = 2 ** (lan - 1)
        print(f"[thu-lai] lan {lan}/{so_lan} sau {cho}s...")
        time.sleep(cho)
    raise LoiTaiDuLieuError("Khong the tai du lieu HTTP")


def tao_dong_pm25(
    ma: str,
    tram: tuple[str, str, str, str, str, str],
    utc: str,
    gia_tri: float | str | None,
    nhan: str,
    khoang: str,
    loai: str,
    url: str,
) -> dict[str, Any]:
    """Chuan hoa mot ban ghi PM2.5 tu JSON hoac CSV.GZ ve chung luoc do 22 cot.

    Tham so:
        ma: ma cam bien (sensor_id).
        tram: tuple 6 thong tin (location_id, ten, vi_do, kinh_do, nguon, thiet_bi).
        utc: chuoi moc thoi gian UTC.
        gia_tri: nong do PM2.5 do duoc.
        nhan: nhan chu ky do (vi du 1hour, raw).
        khoang: do dai khoang thoi gian do.
        loai: ten endpoint nguon (hours, measurements hoac archive).
        url: duong dan API nguon cua ban ghi.

    Tra ve:
        Tu dien gom du 22 cot theo dung thu tu COT_OPENAQ.

    Ngoai le:
        ValueError: khi chuoi thoi gian utc khong dung dinh dang ISO.
    """
    ma_tram, ten, vi_do, kinh_do, nguon, thiet_bi = tram
    # Đổi mốc thời gian UTC sang giờ +07:00 và làm tròn xuống đầu giờ
    local = datetime.fromisoformat(utc.replace("Z", "+00:00")).astimezone(GIO_VN)
    gio = local.replace(minute=0, second=0, microsecond=0)
    dia_diem, lat, lon = ten, vi_do, kinh_do
    # Cập nhật vị trí cũ của cảm biến CMT8 (11357424) trước ngày 13/02/2025
    if ma == "11357424" and local.date() < date(2025, 2, 13):
        dia_diem, lat, lon = "One Verandah Ciel 13th floor", "10.77698", "106.751552"

    # Trả về bản ghi đủ 22 cột và gắn nhãn nguồn dữ liệu
    return {
        "thoi_diem_gio": gio.isoformat(" "),
        "location_id": ma_tram,
        "location_name": ten,
        "sensor_id": ma,
        "location_latitude": vi_do,
        "location_longitude": kinh_do,
        "timezone": "Asia/Ho_Chi_Minh",
        "provider_name": nguon,
        "instrument": thiet_bi,
        "parameter_name": "pm25",
        "parameter_units": "µg/m³",
        "value": gia_tri,
        "period_label": nhan,
        "period_interval": khoang,
        "datetime_from_utc": utc,
        "datetime_from_local": local.isoformat(),
        "source_endpoint": loai,
        "site_history": dia_diem,
        "site_lat": lat,
        "site_lon": lon,
        "data_source": "Sensor.Community" if loai == "archive" else "OpenAQ",
        "source_url": url,
    }


def tai_openaq_api(khoa_api: str) -> list[dict[str, Any]]:
    """Tai du lieu PM2.5 phan trang tu OpenAQ v3 cho 14 cam bien tai TP.HCM.

    Tham so:
        khoa_api: chuoi X-API-Key cho OpenAQ v3.

    Tra ve:
        Danh sach ban ghi dict tu OpenAQ v3 theo dung COT_OPENAQ.

    Ngoai le:
        LoiTaiDuLieuError: khi API tu choi khoa, loi HTTP hoac sai thong so/don vi.
    """
    cac_dong: list[dict[str, Any]] = []
    for ma, tram in DANH_MUC_TRAM.items():
        # Chọn endpoint và khung thời gian theo nhà cung cấp (HabitatMap dùng measurements)
        if tram[4] == "HabitatMap":
            loai = "measurements"
            tu, den = KHOANG_THOI_GIAN_HABITATMAP
        else:
            loai = "hours"
            tu, den = KHOANG_THOI_GIAN_GIO

        url = f"{URL_OPENAQ_GOC}/{ma}/{loai}"
        trang = 1
        while True:
            # Nối dict tham số thành chuỗi query (?datetime_from=...&page=...)
            print(f"[api-openaq] cam bien {ma}, trang {trang}")
            tham_so = urlencode(
                {
                    "datetime_from": tu,
                    "datetime_to": den,
                    "limit": GIOI_HAN_TRANG,
                    "page": trang,
                }
            )
            # Đóng gói URL kèm header X-API-Key để xác thực với OpenAQ v3
            yeu_cau = Request(f"{url}?{tham_so}", headers={"X-API-Key": khoa_api})
            # Gửi yêu cầu lấy JSON và bắt lỗi HTTP (401/403 là sai khóa API)
            try:
                du_lieu = json.loads(tai_noi_dung_http(yeu_cau).decode("utf-8"))
            except HTTPError as loi:
                if loi.code in (401, 403):
                    raise LoiTaiDuLieuError(
                        "OpenAQ tu choi truy cap. Kiem tra OPENAQ_API_KEY."
                    ) from loi
                raise LoiTaiDuLieuError(
                    f"OpenAQ tra ve HTTP {loi.code} o cam bien {ma}"
                ) from loi

            ket_qua = du_lieu.get("results") if isinstance(du_lieu, dict) else None
            if not isinstance(ket_qua, list):
                raise LoiTaiDuLieuError(f"OpenAQ tra du lieu sai dinh dang o cam bien {ma}")
            if not ket_qua and trang == 1:
                raise LoiTaiDuLieuError(f"Cam bien {ma} khong co du lieu trong khoang da chon")

            # Lọc các phép đo pm25 trong khoảng thời gian và chuyển về 22 cột
            for do in ket_qua:
                thong_so = do["parameter"]
                if thong_so["name"] != "pm25" or thong_so["units"] != "µg/m³":
                    raise LoiTaiDuLieuError(f"Sai thong so hoac don vi o cam bien {ma}")
                ky = do["period"]
                utc = str(ky["datetimeFrom"]["utc"])
                if tu <= utc < den:
                    cac_dong.append(
                        tao_dong_pm25(
                            ma, tram, utc, do["value"], ky["label"], ky["interval"], loai, url
                        )
                    )

            # Dừng phân trang khi số bản ghi trả về ít hơn giới hạn mỗi trang
            if len(ket_qua) < GIOI_HAN_TRANG:
                break
            trang += 1

    return cac_dong


def tai_sensor_community_api() -> list[dict[str, Any]]:
    """Tai cac tep ngay cua cam bien 48397 tu kho luu tru Sensor.Community (khong can API key).

    Tham so:
        Khong co.

    Tra ve:
        Danh sach ban ghi dict tu Sensor.Community da chuan hoa theo COT_OPENAQ.

    Ngoai le:
        LoiTaiDuLieuError: khi loi HTTP, sai ma cam bien hoac tep ngay khong co phep do.
    """
    cac_dong: list[dict[str, Any]] = []
    # Bổ sung PM2.5 nửa đầu 2024 vì OpenAQ không có số đo hợp lệ trước 19/11/2024
    # (trạm LSQ Mỹ bị thiếu toàn bộ value); cảm biến 48397 chỉ lưu dữ liệu đến 05/07/2024
    ngay = date(2023, 12, 31)
    while ngay <= date(2024, 7, 5):
        ngay_tep = ngay
        ngay += timedelta(days=1)
        # Bỏ qua 11 ngày không có tệp trên Sensor.Community
        if ngay_tep == date(2024, 5, 11) or date(2024, 6, 15) <= ngay_tep <= date(2024, 6, 24):
            continue

        url = (
            f"https://archive.sensor.community/{ngay_tep.year}/{ngay_tep}/"
            f"{ngay_tep}_sds011_sensor_48397.csv.gz"
        )
        print(f"[api-sensor] {ngay_tep}")
        # Tải tệp nén .csv.gz của ngày hiện tại
        try:
            du_lieu_nen = tai_noi_dung_http(url)
        except HTTPError as loi:
            raise LoiTaiDuLieuError(
                f"Sensor.Community tra ve HTTP {loi.code} tai {url}"
            ) from loi

        # Giải nén tệp .gz trong RAM, tách dòng và đọc CSV ngăn cách bằng dấu ';'
        noi_dung = gzip.decompress(du_lieu_nen).decode("utf-8-sig")
        so_dong_cu = len(cac_dong)
        for do in csv.DictReader(noi_dung.splitlines(), delimiter=";"):
            if do["sensor_id"] != "48397" or do["sensor_type"] != "SDS011":
                raise LoiTaiDuLieuError(f"Sai cam bien tai {url}")
            utc = f"{do['timestamp']}Z"
            # Bỏ các phép đo trước 00:00 ngày 01/01/2024 giờ VN (= 17:00 UTC ngày 31/12/2023)
            if utc < "2023-12-31T17:00:00Z":
                continue
            # Gom 6 trường siêu dữ liệu trạm theo đúng thứ tự của DANH_MUC_TRAM
            tram = (
                do["location"],  # Mã trạm (location_id) trong tệp CSV
                "Sensor.Community 48397",  # Tên trạm đặt theo mã cảm biến (CSV không có tên)
                do["lat"],  # Vĩ độ của cảm biến
                do["lon"],  # Kinh độ của cảm biến
                "Sensor.Community",  # Tên nhà cung cấp dữ liệu
                "SDS011",  # Tên thiết bị đo bụi mịn laser (Nova Fitness SDS011)
            )
            # Cột P2 là nồng độ PM2.5 của cảm biến SDS011 (P1 là PM10); phép đo thô (raw)
            cac_dong.append(
                tao_dong_pm25("48397", tram, utc, do["P2"], "raw", "not_reported", "archive", url)
            )
        if len(cac_dong) == so_dong_cu:
            raise LoiTaiDuLieuError(f"Khong co phep do trong tep {url}")

    return cac_dong


def tai_open_meteo_api() -> dict[str, Any]:
    """Tai du lieu thoi tiet theo gio tu Open-Meteo Archive API.

    Tham so:
        Khong co.

    Tra ve:
        Tu dien JSON tu Open-Meteo co khoa 'hourly'.

    Ngoai le:
        LoiTaiDuLieuError: khi JSON tra ve thieu 'hourly' hoac 'time' rong.
    """
    # Gửi yêu cầu lấy dữ liệu thời tiết dạng JSON từ Open-Meteo
    print(f"[api-meteo] {THAM_SO_OPEN_METEO['start_date']} -> {THAM_SO_OPEN_METEO['end_date']}")
    url_day_du = f"{URL_OPEN_METEO}?{urlencode(THAM_SO_OPEN_METEO)}"
    du_lieu = json.loads(tai_noi_dung_http(url_day_du).decode("utf-8"))
    # Kiểm tra dữ liệu trả về có đủ khóa 'hourly' và danh sách 'time'
    if (
        not isinstance(du_lieu, dict)
        or not isinstance(du_lieu.get("hourly"), dict)
        or not du_lieu["hourly"].get("time")
    ):
        raise LoiTaiDuLieuError("Open-Meteo tra ve JSON thieu 'hourly' hoac 'time' rong")
    return du_lieu


def tai_tat_ca_tu_api(cau_hinh: CauHinh, ghi_de: bool = False) -> list[Path]:
    """Crawl OpenAQ v3, Sensor.Community va Open-Meteo Archive API roi luu ra CSV/JSON.

    Tham so:
        cau_hinh: doi tuong CauHinh doc tu cau_hinh.yaml de lay duong dan dich.
        ghi_de: cho phep ghi de tep snapshot trong data/raw/ neu True.

    Tra ve:
        Danh sach duong dan 2 tep da luu.

    Ngoai le:
        LoiTaiDuLieuError: khi thieu OPENAQ_API_KEY, trung ban ghi hoac API tra loi.
    """
    # Đọc OPENAQ_API_KEY từ biến môi trường, nếu chưa có thì yêu cầu nhập
    khoa_api = os.getenv("OPENAQ_API_KEY", "").strip()
    if not khoa_api:
        khoa_api = input("Nhap OPENAQ_API_KEY: ").strip()
    if not khoa_api:
        raise LoiTaiDuLieuError("OPENAQ_API_KEY khong duoc de trong khi dung --tu-api")

    # Xác định đường dẫn lưu 2 tệp đầu ra
    dich_aq = chon_duong_dan_ra(cau_hinh.lay_duong_dan("tep_openaq_tho"), ghi_de)
    dich_tt = chon_duong_dan_ra(cau_hinh.lay_duong_dan("tep_thoi_tiet_tho"), ghi_de)

    # Tải dữ liệu từ OpenAQ v3, Sensor.Community và Open-Meteo rồi gộp các dòng PM2.5
    dong_aq = tai_openaq_api(khoa_api)
    dong_sc = tai_sensor_community_api()
    cac_dong = dong_aq + dong_sc
    du_lieu_tt = tai_open_meteo_api()

    # Kiểm tra trùng phép đo theo nguồn, cảm biến, thời gian UTC rồi sắp xếp
    khoa_duy_nhat: set[tuple[str, str, str]] = set()
    for r in cac_dong:
        ma = (r["data_source"], r["sensor_id"], r["datetime_from_utc"])
        if ma in khoa_duy_nhat:
            raise LoiTaiDuLieuError(f"Trung phep do {ma}. Kiem tra lai nguon.")
        khoa_duy_nhat.add(ma)
    cac_dong.sort(key=lambda dong: (dong["datetime_from_local"], dong["sensor_id"]))

    # Ghi danh sách PM2.5 ra tệp CSV (utf-8-sig) và thời tiết ra tệp JSON
    dich_aq.parent.mkdir(parents=True, exist_ok=True)
    with dich_aq.open("w", encoding="utf-8-sig", newline="") as f:
        bo_ghi = csv.DictWriter(f, fieldnames=COT_OPENAQ)
        bo_ghi.writeheader()
        bo_ghi.writerows(cac_dong)

    dich_tt.parent.mkdir(parents=True, exist_ok=True)
    with dich_tt.open("w", encoding="utf-8") as f:
        json.dump(du_lieu_tt, f, ensure_ascii=False, indent=2)

    print(
        f"[api-xong] OpenAQ ({len(dong_aq):,}) + Sensor.Community ({len(dong_sc):,}) "
        f"= {len(cac_dong):,} dong -> {dich_aq}"
    )
    print(f"[api-xong] Open-Meteo -> {dich_tt}")
    return [dich_aq, dich_tt]
