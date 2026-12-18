"""Kiem thu don vi cho lop cau hinh"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest
import yaml

from pm25_hcm.cau_hinh import CauHinh
from pm25_hcm.lop_co_so import LoiCauHinhError


def _tao_tep_cau_hinh_mau(tmp_path: Path, ghi_de: dict | None = None) -> Path:
    """Tao tep cau_hinh.yaml tam trong tmp_path de test"""
    # Ham phu tro chi de tao cau hinh mau giup test nhanh khong sua doi du_lieu goc
    du_lieu = {
        "du_an": {
            "ten": "test-pm25",
            "mui_gio_dia_phuong": "Asia/Ho_Chi_Minh",
            "seed": 20262,
        },
        "duong_dan": {
            "tep_openaq_tho": "data/raw/openaq.csv",
            "tep_thoi_tiet_tho": "data/raw/weather.json",
        },
        "nap_du_lieu": {
            "cot_khoa_ghep": "thoi_diem_gio",
            "ma_hoa_csv": "utf-8-sig",
        },
        "lam_sach": {
            "kieu_du_lieu_cot": {
                "thoi_diem_gio": "datetime",
                "location_id": "int",
                "value": "float",
            },
        },
        "phan_tich": {"nguong_who_pm25": 15.0},
    }
    if ghi_de:
        du_lieu.update(ghi_de)
    tep = tmp_path / "cau_hinh_mau.yaml"
    tep.write_text(yaml.safe_dump(du_lieu,sort_keys=False), encoding="utf-8")
    return tep

def test_cau_hinh_doc_va_so_sanh_hop_le(tmp_path: Path) -> None:
    """Kiem tra nap cau hinh tu tep,
        so sanh __eq__, __repr__,
        va lay duong dan
    """
    # Ca thuong khi ham hop le thi ket qua dung chuan
    tep = _tao_tep_cau_hinh_mau(tmp_path)
    ch1 = CauHinh.tu_tep(tep)
    ch2 = CauHinh.tu_tep(tep)

    assert ch1==ch2

    assert ch1.seed==20262

    assert ch1.cot_khoa_ghep == "thoi_diem_gio"
    assert ch1.lay_duong_dan("tep_openaq_tho") == Path("data/raw/openaq.csv")
    assert ch1.kieu_du_lieu_cot['thoi_diem_gio'] is datetime
    assert ch1.kieu_du_lieu_cot['location_id'] is int

    assert "CauHinh(" in repr(ch1)
    assert ch1.duong_dan_tep == tep
    assert ch1.nguong_who == 15.0
    assert ch1.cot_pm25 == "pm25"
    assert ch1.du_lieu["du_an"]["seed"] == 20262


def test_cau_hinh_khi_khong_hop_le(tmp_path: Path) -> None:
    """Kiem tra CauHinh hien loi LoiCauHinhError voi cac ca bien"""
    # khi gap cac loi thuong gap thi phat hien dung
    # Loi khong ton tai
    with pytest.raises(LoiCauHinhError):
        CauHinh.tu_tep(tmp_path/"khongtontai.yaml")

    # Loi tep tuyet doi
    tep_tuyet_doi = _tao_tep_cau_hinh_mau(
        tmp_path,
        ghi_de={"duong_dan":{"tep_openaq_tho": str(tmp_path/"openaq.csv")}}
    )
    with pytest.raises(LoiCauHinhError):
        CauHinh.tu_tep(tep_tuyet_doi)

    # Loi lay duong dan khong ton
    ch = CauHinh.tu_tep(_tao_tep_cau_hinh_mau(tmp_path))
    with pytest.raises(LoiCauHinhError):
        ch.lay_duong_dan("khong_ton_tai")

    # Loi du lieu cot khong hop le
    tep_kieu_sai = _tao_tep_cau_hinh_mau(
        tmp_path,
        ghi_de={"lam_sach": {"kieu_du_lieu_cot": {"value": "kieu_khong_ton_tai"}}},
    )
    with pytest.raises(LoiCauHinhError):
        CauHinh.tu_tep(tep_kieu_sai)


def test_cau_hinh_bat_bien_va_so_sanh_khac_nhau(tmp_path: Path) -> None:
    """Kiem tra deepcopy khong bi sua nguoc va __eq__ voi doi tuong khac."""
    # Kiem tra de khong lam hong du lieu do thieu deepcopy 
    tep1 = _tao_tep_cau_hinh_mau(tmp_path)
    ch1 = CauHinh.tu_tep(tep1)

    ban_sao = ch1.lam_sach
    ban_sao["tham_so_la"] = "bi_sua"
    assert "tham_so_la" not in ch1.lam_sach

    du_lieu_khac = {
        "du_an": {
            "ten": "test-pm25",
            "mui_gio_dia_phuong": "Asia/Ho_Chi_Minh",
            "seed": 99999,
        }
    }
    tep2 = tmp_path / "cau_hinh_khac.yaml"
    tep2.write_text(
        yaml.safe_dump({**ch1._du_lieu, **du_lieu_khac}, sort_keys=False),
        encoding="utf-8",
    )
    ch2 = CauHinh.tu_tep(tep2)

    assert ch1 != ch2
    assert (ch1 == "khong_phai_cau_hinh") is False


def test_cau_hinh_chan_seed_sai_thieu_muc_va_yaml_loi(tmp_path: Path) -> None:
    """Kiem tra seed la bool, thieu muc bat buoc va cu phap YAML hong."""
    # Loi bien, ngam do 
    tep_seed_bool = _tao_tep_cau_hinh_mau(
        tmp_path,
        ghi_de={"du_an": {"mui_gio_dia_phuong": "Asia/Ho_Chi_Minh", "seed": True}},
    )
    with pytest.raises(LoiCauHinhError):
        CauHinh.tu_tep(tep_seed_bool)

    tep_thieu_muc = tmp_path / "thieu_muc.yaml"
    tep_thieu_muc.write_text("du_an:\n  seed: 20262\n", encoding="utf-8")
    with pytest.raises(LoiCauHinhError):
        CauHinh.tu_tep(tep_thieu_muc)

    tep_yaml_hong = tmp_path / "yaml_hong.yaml"
    tep_yaml_hong.write_text("du_an: [khong_dong_ngoac\n", encoding="utf-8")
    with pytest.raises(LoiCauHinhError):
        CauHinh.tu_tep(tep_yaml_hong)


def test_cau_hinh_yaml_du_an()-> None:
    """Kiem tra tep cau_hinh.yaml that co hop le"""
    # Smoke test chay thu tren tep deepcopy tu cau_hinh.yaml, va bao khi sua nham
    tep_goc = Path(__file__).resolve().parent.parent / "cau_hinh.yaml"
    ch = CauHinh.tu_tep(tep_goc)

    # 1. Kiem tra gia tri chinh
    assert ch.seed == 20262
    assert ch.cot_khoa_ghep == "thoi_diem_gio"
    assert ch.mui_gio_dia_phuong == "Asia/Ho_Chi_Minh"
    assert "locality" in ch.lam_sach["cot_bo_hoan_toan"]
    assert ch.phan_tich["nguong_co_mua"] == 0.1
    
    # 2. Kiem tra phan nap_du_lieu xem du cac cot bat buoc va cot doc dau vao
    assert "kieu_cot_doc_openaq" in ch.nap_du_lieu
    assert "cot_bat_buoc_openaq" in ch.nap_du_lieu
    assert "cot_bat_buoc_thoi_tiet" in ch.nap_du_lieu

    # 3. Kiem tra trung lap khoa
    da_thay = set()
    for muc, noi_dung in ch.du_lieu.items():
        if isinstance(noi_dung, dict):
            for khoa in noi_dung:
                assert khoa not in da_thay, f"Khoa '{khoa}' bi trung o muc '{muc}'"
                da_thay.add(khoa)