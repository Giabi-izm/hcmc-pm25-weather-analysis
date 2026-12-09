"""Kiem thu don vi cho  BoNapDuLieu va module nap du lieu"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from pm25_hcm.cau_hinh import CauHinh
from pm25_hcm.lop_co_so import (
    BoNapDuLieu, LoiNapDuLieuError,
    ThieuCotError, DuLieuRongError
)
from pm25_hcm.nap import BoNapOpenAQ


def test_tep_bao_loi_khong_hop_le(tmp_path: Path) -> None:
    """Kiem tra BoNapDuLieu.kiem_tra_tep """
    # Kiem tra tren cac loi sai
    # file khong ton tai
    with pytest.raises(LoiNapDuLieuError):
        BoNapDuLieu.kiem_tra_tep(tmp_path / "khong_ton_tai")  

    # file rong
    tep_rong = tmp_path / "rong.csv"
    tep_rong.write_text("", encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        BoNapDuLieu.kiem_tra_tep(tep_rong,duoi_tep_hop_le=(".csv",))

    # Sai duoi, dinh dang
    tep_sai = tmp_path / "sai.txt"
    tep_sai.write_text("testing", encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        BoNapDuLieu.kiem_tra_tep(tep_sai, duoi_tep_hop_le=(".csv",))


def test_kiem_tra_tep_tra_ve_path_hop_le(tmp_path: Path) -> None:
    """Kiem tra BoNapDuLieu.kiem_tra_tep tra ve dung Path khi tep hop le """
    # Kiem tra khi hop le thi ra ket qua dung chua
    tep_hop_le = tmp_path / "openaq.csv"
    tep_hop_le.write_text("a,b\n c,d\n", encoding="utf-8")

    ket_qua = BoNapDuLieu.kiem_tra_tep(tep_hop_le, duoi_tep_hop_le=(".csv",))
    assert ket_qua == tep_hop_le

# OPENAQ
# dữ liệu mẫu
def _cau_hinh_openaq(kieu_cot_doc: dict[str,str] | None = None)-> CauHinh:
    """Tao cau hinh mau de kiem thu"""
    du_lieu={
        "du_an": {
            "mui_gio_dia_phuong":"Asia/Ho_Chi_Minh",
            "seed": 20262
        },
        "duong_dan": {},
        "nap_du_lieu" :{
            "cot_khoa_ghep": "thoi_diem_gio",
            "kieu_cot_doc_openaq": kieu_cot_doc or {"locality": "string"},
            "ma_hoa_csv": "utf-8-sig",
            "cot_bat_buoc_openaq": ["location_id","sensor_id", "datetime_from_local"],
            "cot_thoi_gian_openaq": "datetime_from_local",
            "cot_thoi_gian_openaq_du_phong": "datetime_from_utc",
        },
        "lam_sach": {},
        "phan_tich": {}
    }
    return CauHinh(du_lieu)
# 


def _dong_openaq(**ghi_de: object) -> dict[str, object]:
    """Tao 1 dong OpenAQ mau"""
    dong: dict[str, object] = {
        "location_id": 1, # bat buoc, test dau file
        "sensor_id": 10, # bat buoc
        "datetime_from_local": "2026-09-24T23:15:30+07:00", # bat buoc
        "locality": None, # kieu cot doc
        "datetime_from_utc": "2026-09-24T16:15:30Z", # cot du phong
    }
    dong.update(ghi_de)
    return dong

def _ghi_openaq_csv(
    tep: Path,
    cac_dong: list[dict[str, object]] | None = None,
    bo_cot: str | None = None,
) -> Path:
    """ghi cac dong OpenAQ thanh csv"""
    if cac_dong is None:
        cac_dong = [_dong_openaq()]
    df = pd.DataFrame(cac_dong) if cac_dong else pd.DataFrame(columns=list(_dong_openaq()))
    
    if bo_cot and bo_cot in df.columns:
        df = df.drop(columns=[bo_cot])
    
    df.to_csv(tep, index=False, encoding="utf-8-sig")
    return tep

# df = pd.read_csv(tep, encoding=ma_hoa, dtype=kieu_cot_doc)

# if cot_tg_du_phong in df.columns:
#            chuoi_thoi_gian = chuoi_thoi_gian.fillna(df[cot_tg_du_phong]

#  thoi_gian = pd.to_datetime(chuoi_thoi_gian, utc=True, errors="coerce") 

# df[cot_khoa] = thoi_gian.dt.tz_convert(mui_gio).dt.floor("h") 


def test_bo_nap_openaq_hop_le(tmp_path: Path) -> None:
    """Kiem tra BoNapOpenAQ doc theo kieu cot doc, cot_tg_du_phong, coerce, lam tron h """
    tep = _ghi_openaq_csv(
        tmp_path/ "openaq.csv",
        [
            _dong_openaq(), #dong 0 (2026-09-24T23:15:30+07:00), tz_convert.floor(h)
            _dong_openaq(datetime_from_local=None, locality = "HCM"), # test du phong, kieu_cot_doc,
            _dong_openaq(datetime_from_local="sai", datetime_from_utc="sai"), # coerce dong loi->NaT
        ],
    )
    df = BoNapOpenAQ(tep, _cau_hinh_openaq()).nap()
    moc_23h = pd.Timestamp("2026-09-24T23:00:00+07:00")
    assert len(df)==3
    assert str(df["locality"].dtype) =="string"
    assert df["thoi_diem_gio"].iloc[0] == moc_23h
    assert df["thoi_diem_gio"].iloc[1] == moc_23h
    assert pd.isna(df["thoi_diem_gio"].iloc[2])


# kiem_tra_tep đã đảm bảo file tồn tại, byte >0, đuôi hợp lệ
def test_bo_nap_openaq_bao_loi(tmp_path:Path)->None:
    """Kiem tra cac nhanh ngoai le"""
    # Tạo file edge cho pd.read_csv(tep, encoding=ma_hoa, dtype=kieu_cot_doc)
    tep_trang = tmp_path / "trang.csv"
    tep_trang.write_text("\n \t \t", encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        BoNapOpenAQ(tep_trang, _cau_hinh_openaq()).nap()      

    tep_sai_cau_truc = tmp_path / "sai_cau_truc.csv"
    tep_sai_cau_truc.write_text("a,b\n m,n \n c,d,f,g", encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        BoNapOpenAQ(tep_sai_cau_truc, _cau_hinh_openaq()).nap()

    tep_sai_kieu_cot = tmp_path / "sai_kieu_cot.csv"
    tep_sai_kieu_cot = _ghi_openaq_csv(
        tep_sai_kieu_cot,
        [
            _dong_openaq(locality=2),
            _dong_openaq(locality="str"),
        ]
    )
    with pytest.raises(LoiNapDuLieuError):
        BoNapOpenAQ(tep_sai_kieu_cot, _cau_hinh_openaq(kieu_cot_doc={"locality":"int"})).nap()

    tep_rong = _ghi_openaq_csv(tmp_path / "rong.csv", cac_dong=[])
    with pytest.raises(DuLieuRongError):
        BoNapOpenAQ(tep_rong,_cau_hinh_openaq()).nap()
    
    # Từ hợp đồng dữ liệu
    tep_thieu_bat_buoc = _ghi_openaq_csv(
        tmp_path / "cot_bat_buoc.csv",
        [
            _dong_openaq(),
            _dong_openaq(location_id=2, sensor_id=2),
        ],
        bo_cot="sensor_id",
    )
    with pytest.raises(ThieuCotError):
        BoNapOpenAQ(tep_thieu_bat_buoc, _cau_hinh_openaq()).nap()
    
    # chuoi_thoi_gian = chuoi_thoi_gian.fillna(df[cot_tg_du_phong])
    # thoi_gian = pd.to_datetime(chuoi_thoi_gian, utc=True, errors="coerce") 
    tep_sai_tg_toan_bo = _ghi_openaq_csv(
        tmp_path / "sai_tg_all.csv",
        [
            _dong_openaq(datetime_from_local = "sai", datetime_from_utc = "sai"),
            _dong_openaq(datetime_from_local = None, datetime_from_utc = "sai"),
            _dong_openaq(datetime_from_local = None, datetime_from_utc = None),

        ],
    )
    with pytest.raises(LoiNapDuLieuError):
        BoNapOpenAQ(tep_sai_tg_toan_bo,_cau_hinh_openaq()).nap()

    
    