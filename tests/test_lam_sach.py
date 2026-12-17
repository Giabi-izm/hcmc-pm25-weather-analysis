"""Kiem thu don vi va ca bien cho mo-dun lam_sach."""

from pathlib import Path
import sys

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(THU_MUC_GOC / "src"))

from pm25_hcm.lam_sach import (  # noqa: E402
    BoLamSachDuLieu,
    TapDuLieuSach,
    lam_sach,
    thong_ke_lam_sach,
)
from pm25_hcm.lop_co_so import DuLieuRongError, ThieuCotError  # noqa: E402


CAU_HINH_MAU = {
    "thoi_gian": {"thang_mua_kho": [12, 1, 2, 3, 4]},
    "lam_sach": {
        "cot_bat_buoc_sau_hop_nhat": [
            "thoi_diem_gio",
            "location_id",
            "location_name",
            "sensor_id",
            "parameter_name",
            "parameter_units",
            "value",
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "wind_speed_10m",
        ],
        "cot_bo_hoan_toan": ["locality"],
        "gioi_han_gia_tri": {
            "pm25_min": 0.0,
            "pm25_max": 500.0,
            "do_am_min": 0.0,
            "do_am_max": 100.0,
            "nhiet_do_min": 5.0,
            "nhiet_do_max": 50.0,
            "luong_mua_min": 0.0,
            "toc_do_gio_min": 0.0,
        },
        "chuan_hoa_don_vi": {"c": "°C", "ug/m3": "µg/m³"},
        "chuan_hoa_ten_tram": {
            "VNUHCMUS CAMPUS 1": "VNUHCMUS Co so 1",
            "US Diplomatic Post: Ho Chi Minh City": "LSQ My TP.HCM",
        },
    },
    "phan_tich": {
        "nguong_who": 15.0,
        "nguong_co_mua": 0.1,
        "nguong_mua_vua_to": 2.5,
    },
}


@pytest.fixture
def df_mau() -> pd.DataFrame:
    """Doc tep du lieu mau nho trong tests/du_lieu_mau/.

    Tra ve:
        DataFrame du lieu mau gom 10 dong co gai san khuyet tat.
    """
    duong_dan = Path(__file__).resolve().parent / "du_lieu_mau" / "du_lieu_hop_nhat_mau.csv"
    return pd.read_csv(duong_dan, encoding="utf-8-sig")


def test_tap_du_lieu_sach_dunder() -> None:
    """Kiem thu cac phuong thuc dac biet va tinh bao ve ban sao cua TapDuLieuSach."""
    df1 = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    tap1 = TapDuLieuSach(df1)
    tap2 = TapDuLieuSach(df1.copy())

    assert len(tap1) == 2
    assert list(tap1["a"]) == [1, 2]
    assert tap1[0]["b"] == "x"
    assert tap1 == tap2
    assert "so_dong = 2" in repr(tap1)

    # Sua ban sao khong lam doi tap goc
    ban_sao = tap1.bang
    ban_sao.loc[0, "a"] = 999
    assert tap1["a"].iloc[0] == 1


def test_lam_sach_bat_bien_va_khong_sua_dau_vao(df_mau: pd.DataFrame) -> None:
    """Goi lam_sach 2 lan cho ket qua giong nhau va khong lam bien doi df dau vao.

    Tham so:
        df_mau: DataFrame du lieu mau tu fixture.
    """
    ban_goc = df_mau.copy(deep=True)

    kq1 = lam_sach(df_mau, cau_hinh=CAU_HINH_MAU)
    kq2 = lam_sach(df_mau, cau_hinh=CAU_HINH_MAU)

    assert df_mau.equals(ban_goc)
    assert kq1.equals(kq2)
    assert "locality" not in kq1.columns
    for cot in ("nam", "thang", "gio", "mua", "vuot_who", "co_mua", "muc_mua"):
        assert cot in kq1.columns
    # Loại 1 dòng thiếu, 2 sai ngưỡng, 1 khác PM2.5 và gộp 1 cặp cùng giờ.
    assert len(kq1) == 5
    assert kq1.iloc[0]["pm25"] == 13.0


def test_gop_gio_tach_tram_cam_bien_va_loc_truoc_khi_tinh(df_mau: pd.DataFrame) -> None:
    """Giá trị lỗi không kéo lệch trung bình hay làm mất phép đo hợp lệ."""
    df = df_mau.iloc[[0] * 8].reset_index(drop=True)
    df["value"] = ["650", "10", "30", None, "loi", "-1", "50", "70"]
    df.loc[6, "sensor_id"] = 2
    df.loc[7, "location_id"] = 102
    bo = BoLamSachDuLieu(CAU_HINH_MAU)
    kq = bo.thuc_hien(df).bang
    assert kq.set_index(["location_id", "sensor_id"])["pm25"].to_dict() == {
        (101, 1): 20, (101, 2): 50, (102, 1): 70,
    }
    assert kq["vuot_who"].all()
    assert bo.thong_ke["ban_ghi_trung"] == 1


def test_thong_ke_lam_sach_khop_tinh_tay(df_mau: pd.DataFrame) -> None:
    """Kiem thu bat bien: thong_ke_lam_sach tra ve dung 4 khoa va khop dap so tinh tay.

    Tham so:
        df_mau: DataFrame du lieu mau tu fixture.
    """
    kq = thong_ke_lam_sach(df_mau, cau_hinh=CAU_HINH_MAU)

    assert set(kq.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(isinstance(v, int) for v in kq.values())
    assert kq["gia_tri_thieu"] == 1
    assert kq["ban_ghi_trung"] == 1
    assert kq["danh_muc_chuan_hoa"] >= 2


def test_ca_bien_bang_rong() -> None:
    """Ca bien 1: bang rong phai phat DuLieuRongError."""
    bo_lam_sach = BoLamSachDuLieu(CAU_HINH_MAU)
    with pytest.raises(DuLieuRongError):
        bo_lam_sach.thuc_hien(pd.DataFrame())


def test_ca_bien_thieu_cot_bat_buoc(df_mau: pd.DataFrame) -> None:
    """Ca bien 2: thieu mot cot bat buoc phai phat ThieuCotError.

    Tham so:
        df_mau: DataFrame du lieu mau tu fixture.
    """
    bo_lam_sach = BoLamSachDuLieu(CAU_HINH_MAU)
    df_thieu = df_mau.drop(columns=["precipitation"])
    with pytest.raises(ThieuCotError):
        bo_lam_sach.thuc_hien(df_thieu)


def test_ca_bien_cot_toan_gia_tri_thieu(df_mau: pd.DataFrame) -> None:
    """Ca bien 3: mot cot bat buoc toan gia tri thieu (NaN) phai phat DuLieuRongError.

    Tham so:
        df_mau: DataFrame du lieu mau tu fixture.
    """
    bo_lam_sach = BoLamSachDuLieu(CAU_HINH_MAU)
    df_nan = df_mau.copy()
    df_nan["value"] = None
    with pytest.raises(DuLieuRongError):
        bo_lam_sach.thuc_hien(df_nan)
