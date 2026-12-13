import sys
from pathlib import Path

import pandas as pd
import pytest

THU_MUC_SRC = Path(__file__).resolve().parents[1] / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from pm25_hcm.bieu_do import BoVeBieuDo, ve_bieu_do
from pm25_hcm.lop_co_so import DuLieuRongError, ThieuCotError


def _tao_bang_mau() -> pd.DataFrame:
    """Tao bang du lieu mau sach 6 dong du cot de ve 4 bieu do."""
    return pd.DataFrame(
        {
            "thoi_diem_gio": [
                "2025-01-15 07:00:00+07:00",
                "2025-01-15 08:00:00+07:00",
                "2025-02-10 09:00:00+07:00",
                "2025-07-20 14:00:00+07:00",
                "2025-07-20 15:00:00+07:00",
                "2025-07-20 16:00:00+07:00",
            ],
            "location_id": [101, 101, 102, 101, 101, 101],
            "pm25": [30.0, 40.0, 20.0, 18.0, 10.0, 12.0],
            "temperature_2m": [32.0, 33.0, 31.0, 29.0, 26.0, 27.0],
            "relative_humidity_2m": [60.0, 58.0, 65.0, 80.0, 92.0, 88.0],
            "precipitation": [0.0, 0.0, 0.0, 0.0, 12.0, 0.0],
            "wind_speed_10m": [2.0, 2.2, 2.5, 3.0, 4.5, 3.8],
            "thang": [1, 1, 2, 7, 7, 7],
            "gio": [7, 8, 9, 14, 15, 16],
            "mua": ["mua_kho", "mua_kho", "mua_kho", "mua_mua", "mua_mua", "mua_mua"],
            "co_mua": [False, False, False, False, True, False],
            "muc_mua": [
                "khong_mua",
                "khong_mua",
                "khong_mua",
                "khong_mua",
                "mua_to",
                "khong_mua",
            ],
        }
    )


def test_ve_bieu_do_tao_du_bon_tep_png(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do tao du 4 tep PNG hop le va khong sua df."""
    df = _tao_bang_mau()
    ban_goc = df.copy()

    ds_tep = ve_bieu_do(df, tmp_path)

    assert df.equals(ban_goc)
    assert len(ds_tep) == 4
    ten_mong_doi = [
        "h1_phan_bo_pm25_theo_mua.png",
        "h2_dien_bien_thang_va_vuot_who.png",
        "h3_pm25_theo_cuong_do_mua_va_tre.png",
        "h4_tuong_quan_thoi_tiet_va_chu_ky_gio.png",
    ]
    assert [p.name for p in ds_tep] == ten_mong_doi
    for tep in ds_tep:
        assert tep.parent == tmp_path
        assert tep.exists()
        assert tep.stat().st_size > 0
        assert tep.read_bytes().startswith(b"\x89PNG")


def test_bo_ve_bieu_do_oop_va_phuong_thuc_dac_biet(tmp_path: Path) -> None:
    """Kiem tra quan he chua, dpi >= 150, @property, __len__ va __repr__."""
    df = _tao_bang_mau()
    bo_ve = BoVeBieuDo({"nguong_who": 20.0})
    bo_ve.ve_tat_ca(df, tmp_path)

    assert bo_ve.dpi >= 150
    assert len(bo_ve) == 4
    assert "so_hinh=4" in repr(bo_ve)

    ban_sao = bo_ve.danh_sach_tep
    ban_sao.clear()
    assert len(bo_ve) == 4
    assert len(bo_ve.danh_sach_tep) == 4


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Kiem tra ca bien bang rong phat ngoai le DuLieuRongError."""
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(pd.DataFrame(), tmp_path)


def test_ve_bieu_do_thieu_cot(tmp_path: Path) -> None:
    """Kiem tra ca bien thieu cot thoi tiet phat ngoai le ThieuCotError."""
    df_thieu = _tao_bang_mau().drop(columns="precipitation")
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path)
