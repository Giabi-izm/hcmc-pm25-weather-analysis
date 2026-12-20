import json
import sys
from pathlib import Path

import pandas as pd
import pytest

THU_MUC_SRC = Path(__file__).resolve().parents[1] / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from pm25_hcm.cau_hinh import CauHinh
from pm25_hcm.lop_co_so import DuLieuRongError, ThieuCotError
from pm25_hcm.phan_tich import BoPhanTichPM25, tong_hop, tra_loi_cau_hoi


def _tao_bang_mau() -> pd.DataFrame:
    """Tao bang du lieu mau sach 8 dong du 15 cot chuan de kiem thu."""
    return pd.DataFrame(
        {
            "thoi_diem_gio": [
                "2025-01-15 07:00:00+07:00",
                "2025-01-15 08:00:00+07:00",
                "2025-02-10 07:00:00+07:00",
                "2025-02-10 08:00:00+07:00",
                "2025-07-20 14:00:00+07:00",
                "2025-07-20 15:00:00+07:00",
                "2025-07-20 16:00:00+07:00",
                "2025-08-12 15:00:00+07:00",
            ],
            "location_id": [101, 101, 102, 102, 101, 101, 101, 102],
            "ten_tram_chuan": [
                "Tram Quan 1",
                "Tram Quan 1",
                "Tram Quan 3",
                "Tram Quan 3",
                "Tram Quan 1",
                "Tram Quan 1",
                "Tram Quan 1",
                "Tram Quan 3",
            ],
            "pm25": [30.0, 40.0, 20.0, 30.0, 20.0, 10.0, 12.0, 8.0],
            "temperature_2m": [32.0, 33.0, 31.0, 32.0, 29.0, 26.0, 27.0, 25.0],
            "relative_humidity_2m": [
                60.0,
                58.0,
                65.0,
                62.0,
                80.0,
                92.0,
                88.0,
                94.0,
            ],
            "precipitation": [0.0, 0.0, 0.0, 0.0, 0.0, 12.0, 0.0, 6.5],
            "wind_speed_10m": [2.0, 2.2, 2.5, 2.4, 3.0, 4.5, 3.8, 4.8],
            "nam": [2025] * 8,
            "thang": [1, 1, 2, 2, 7, 7, 7, 8],
            "gio": [7, 8, 7, 8, 14, 15, 16, 15],
            "mua": [
                "mua_kho",
                "mua_kho",
                "mua_kho",
                "mua_kho",
                "mua_mua",
                "mua_mua",
                "mua_mua",
                "mua_mua",
            ],
            "vuot_who": [True, True, True, True, True, False, False, False],
            "co_mua": [False, False, False, False, False, True, False, True],
            "muc_mua": [
                "khong_mua",
                "khong_mua",
                "khong_mua",
                "khong_mua",
                "khong_mua",
                "mua_to",
                "khong_mua",
                "mua_vua",
            ],
        }
    )


def test_tong_hop_theo_mua() -> None:
    """Kiem tra tong_hop nhom theo 1 cot khop tinh tay va khong sua df."""
    df = _tao_bang_mau()
    ban_goc = df.copy()

    kq = tong_hop(df, ["mua"])

    assert df.equals(ban_goc)
    assert int(kq["so_dong"].sum()) == len(df)
    dong_kho = kq[kq["mua"] == "mua_kho"].iloc[0]
    dong_mua = kq[kq["mua"] == "mua_mua"].iloc[0]
    assert dong_kho["so_dong"] == 4
    assert dong_kho["trung_binh"] == 30.0
    assert dong_kho["trung_vi"] == 30.0
    assert dong_mua["trung_binh"] == 12.5
    assert dong_mua["trung_vi"] == 11.0


def test_tong_hop_theo_nhieu_cot() -> None:
    """Kiem tra tong_hop nhom theo 2 cot tra ve bang phang du cot thong ke."""
    df = _tao_bang_mau()
    kq = tong_hop(df, ["mua", "ten_tram_chuan"])

    assert len(kq) == 4
    assert "trung_binh" in kq.columns
    assert "do_lech_chuan" in kq.columns
    assert int(kq["so_dong"].sum()) == len(df)


def test_tong_hop_bang_rong() -> None:
    """Kiem tra ca bien bang rong phat ngoai le DuLieuRongError."""
    df_rong = pd.DataFrame(columns=["mua", "pm25"])
    with pytest.raises(DuLieuRongError):
        tong_hop(df_rong, ["mua"])


def test_tong_hop_thieu_cot() -> None:
    """Kiem tra ca bien cot nhom khong ton tai hoac danh sach theo rong."""
    df = _tao_bang_mau()
    with pytest.raises(ThieuCotError):
        tong_hop(df, ["cot_khong_co"])
    with pytest.raises(ThieuCotError):
        tong_hop(df, [])


def test_bo_phan_tich_oop_va_phuong_thuc_dac_biet() -> None:
    """Kiem tra quan he chua CauHinh, @property ket_qua, __repr__, __getitem__."""
    df = _tao_bang_mau()
    bp = BoPhanTichPM25({"nguong_who": 25.0, "seed": 123})
    bp.tra_loi_cau_hoi(df)

    assert "25.0" in repr(bp)
    assert bp["trung_vi_mua_kho"] == 30.0

    ban_sao = bp.ket_qua
    ban_sao.clear()
    assert bp["trung_vi_mua_kho"] == 30.0


def test_bo_phan_tich_dung_cau_hinh_yaml_that(monkeypatch: pytest.MonkeyPatch) -> None:
    """Doc cau_hinh.yaml mac dinh va dung nguong WHO de phan tich bang mau."""
    monkeypatch.chdir(THU_MUC_SRC.parent)
    cau_hinh = CauHinh.tu_tep()
    bo_phan_tich = BoPhanTichPM25(cau_hinh)
    df = _tao_bang_mau()

    assert bo_phan_tich._cau_hinh is cau_hinh
    assert bo_phan_tich.seed == cau_hinh.seed
    assert bo_phan_tich.cot_pm25 == cau_hinh.cot_pm25
    assert bo_phan_tich.nguong_who == cau_hinh.nguong_who

    ket_qua = bo_phan_tich.tra_loi_cau_hoi(df)
    so_gio_vuot_nguong = (df[cau_hinh.cot_pm25] > cau_hinh.nguong_who).sum()
    assert ket_qua["ty_le_vuot_who_pct"] == round(100 * so_gio_vuot_nguong / len(df), 2)


def test_tra_loi_cau_hoi_so_lieu_tinh_tay() -> None:
    """Kiem tra cac chi so mua, mua, do tre 1h va xuat JSON tren bang mau."""
    df = _tao_bang_mau()
    ban_goc = df.copy()

    kq = tra_loi_cau_hoi(df)

    assert df.equals(ban_goc)
    assert len(kq) >= 3
    assert kq["trung_vi_mua_kho"] == 30.0
    assert kq["trung_vi_mua_mua"] == 11.0
    assert kq["ty_so_trung_vi_kho_tren_mua"] == 2.73
    assert kq["pm25_tb_co_mua"] == 9.0
    assert kq["pm25_tb_khong_mua"] == 25.33
    assert kq["pm25_tb_sau_mua_theo_gio"]["tre_1h"] == 12.0
    assert "precipitation" in kq["tuong_quan_thoi_tiet"]
    assert json.dumps(kq) != ""


def test_tra_loi_cau_hoi_tai_lap_seed() -> None:
    """Kiem tra goi 2 lan cho ket qua giong het nhau nho co dinh seed."""
    df = _tao_bang_mau()
    lan_1 = tra_loi_cau_hoi(df)
    lan_2 = tra_loi_cau_hoi(df)
    assert lan_1 == lan_2


def test_tre_dung_gio_qua_khoang_trong_va_tach_tram() -> None:
    """Trạm 1 có mưa lúc 08h và chỉ có số đo tiếp theo lúc 11h."""
    df = _tao_bang_mau().iloc[:3].copy()
    df["thoi_diem_gio"] = ["2025-01-01 11:00", "2025-01-01 08:00", "2025-01-01 09:00"]
    df["co_mua"] = [False, True, False]
    assert tra_loi_cau_hoi(df)["pm25_tb_sau_mua_theo_gio"] == {
        "tre_1h": None, "tre_2h": None, "tre_3h": 30.0,
    }


def test_truot_can_du_24_gio_lien_tuc() -> None:
    """Một giờ bị lặp không bù cho giờ thiếu, cửa sổ có thể qua nửa đêm."""
    gio = pd.date_range("2025-01-01 08:00", periods=26, freq="h", tz="Asia/Ho_Chi_Minh")
    df = _tao_bang_mau().iloc[[0] * 26].reset_index(drop=True)
    df["thoi_diem_gio"] = [gio[0], gio[0], *gio[2:]]
    df["pm25"] = [200, 200] + [10] * 24
    assert tra_loi_cau_hoi(df.iloc[:-1])["pm25_truot_24h_cao_nhat"] is None
    assert tra_loi_cau_hoi(df)["pm25_truot_24h_cao_nhat"] == 10


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Kiem tra ca bien bang rong phat ngoai le DuLieuRongError."""
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(pd.DataFrame())


def test_tra_loi_cau_hoi_thieu_cot_thoi_tiet() -> None:
    """Kiem tra thieu cot Nguon 2 (precipitation) phat ThieuCotError."""
    df_thieu = _tao_bang_mau().drop(columns="precipitation")
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(df_thieu)


def test_trung_binh_ngay_du_24_gio_va_nhieu_cam_bien() -> None:
    """Moi gio co trong so nhu nhau, ca khi mot cam bien co nhieu ban ghi."""
    gio = pd.date_range("2025-01-01", periods=24, freq="h", tz="Asia/Ho_Chi_Minh")
    df = pd.DataFrame({"location_id": 1, "sensor_id": 1, "thoi_diem_gio": gio, "pm25": 10.0})
    them = pd.DataFrame({"location_id": [1, 1], "sensor_id": [2, 2],
                         "thoi_diem_gio": [gio[0], gio[0]], "pm25": [30.0, 30.0]})
    df = pd.concat([df, them], ignore_index=True)
    ngay = BoPhanTichPM25().trung_binh_ngay(df).iloc[0]
    assert ngay["so_gio"] == 24
    assert ngay["du_24_gio"]
    assert ngay["pm25_tb_24h"] == pytest.approx((20 + 23 * 10) / 24)


def test_trung_binh_ngay_thieu_gio_va_tach_tram() -> None:
    gio = pd.date_range("2025-07-01", periods=24, freq="h", tz="Asia/Ho_Chi_Minh")
    df = pd.DataFrame({"location_id": [1] * 24 + [2] * 23,
                       "thoi_diem_gio": list(gio) + list(gio[:23]),
                       "pm25": [20.0] * 24 + [5.0] * 23})
    ngay = BoPhanTichPM25().trung_binh_ngay(df).set_index("location_id")
    assert bool(ngay.loc[1, "du_24_gio"])
    assert not bool(ngay.loc[2, "du_24_gio"])
    assert ngay.loc[1, "pm25_tb_24h"] == 20
    assert ngay.loc[2, "so_gio"] == 23
    assert ngay.loc[1, "mua"] == "mua_mua"


def test_ket_qua_who_24h_dem_ngay_du_va_thieu() -> None:
    gio = pd.date_range("2025-01-01", periods=47, freq="h", tz="Asia/Ho_Chi_Minh")
    df = pd.concat([_tao_bang_mau().iloc[[0]]] * 47, ignore_index=True)
    df["thoi_diem_gio"] = gio
    df["location_id"] = 1
    df["pm25"] = 20.0
    ket_qua = tra_loi_cau_hoi(df)["who_24h"]
    assert ket_qua["so_ngay_tram_du_24_gio"] == 1
    assert ket_qua["so_ngay_tram_thieu_gio"] == 1
    assert ket_qua["so_ngay_tram_tren_nguong"] == 1
    assert ket_qua["ty_le_ngay_tram_tren_nguong_pct"] == 100.0
    assert ket_qua["ty_le_theo_mua_pct"] == {"mua_kho": 100.0, "mua_mua": None}


def test_who_24h_theo_mua() -> None:
    """Hai ngày mùa khô, một ngày mùa mưa và một ngày thiếu giờ."""
    gio = pd.date_range("2025-04-29", periods=95, freq="h", tz="Asia/Ho_Chi_Minh")
    df = pd.concat([_tao_bang_mau().iloc[[0]]] * len(gio), ignore_index=True)
    df["thoi_diem_gio"] = gio
    df["mua"] = ["mua_kho"] * 48 + ["mua_mua"] * 47
    df["pm25"] = [20.0] * 24 + [15.0] * 24 + [10.0] * 24 + [30.0] * 23

    kq = tra_loi_cau_hoi(df, {"nguong_who": 15})["who_24h"]
    assert kq["ty_le_theo_mua_pct"] == {"mua_kho": 50.0, "mua_mua": 0.0}
    assert kq["ty_le_ngay_tram_tren_nguong_pct"] == 33.33
