"""Kiem thu don vi cho  BoNapDuLieu va module nap du lieu"""

from __future__ import annotations

from pathlib import Path

import pytest

from pm25_hcm.lop_co_so import BoNapDuLieu, LoiNapDuLieuError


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