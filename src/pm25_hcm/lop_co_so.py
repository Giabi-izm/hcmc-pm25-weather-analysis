"""Cac lop ngoai le tu dinh nghia va lop truu tuong cho viec nap du lieu"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


# Cac lop loi co so
class LoiDuAnError(Exception):
    """Lop ngoai le goc cho toan bo du an phan tich PM2.5 TP.HCM."""

class LoiCauHinhError(LoiDuAnError):
    """Ngoai le phat sinh khi doc hoac kiem tra cau hinh khong hop le."""


class LoiNapDuLieuError(LoiDuAnError):
    """Ngoai le phat sinh khi tep hoac dinh dang du lieu tho khong hop le."""


class LoiTaiDuLieuError(LoiDuAnError):
    """Ngoai le phat sinh khi tai du lieu tho tu Kaggle, Google Drive hoac API."""


class ThieuCotError(LoiDuAnError):
    """Ngoai le phat sinh khi bang du lieu thieu cot bat buoc."""


class DuLieuRongError(LoiDuAnError):
    """Ngoai le phat sinh khi bang du lieu rong khong co ban ghi."""


class LoiGhepBangError(LoiDuAnError):
    """Ngoai le phat sinh khi hop nhat nguon bi trung khoa hoac sai so dong."""


# Cac lop su dung co so
class BoNapDuLieu(ABC):
    """Lop tru tuong quy dinh giao dien chung cho cac bo nap du lieu tho.
    
    Tham so:
        duong_dan: duong dan tuong doi toi tep du lieu dau vao
        ten_nguon: ten dinh danh cua nguon du lieu
    """
    def __init__(self, duong_dan: str | Path, ten_nguon: str = "du_lieu") -> None:
        """Khoi tao bo nap du lieu voi duong dan tep va ten nguon
        
        Tham so:
            duong_dan: duong dan tuong doi toi tep du lieu dau vao
            ten_nguon: ten dinh danh cua nguon du lieu
        """
        self._duong_dan = Path(duong_dan)
        self._ten_nguon = str(ten_nguon)

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan tep du lieu nguon

        Tra ve: duong dan tep du lieu nguon
        """
        return self._duong_dan

    @property
    def ten_nguon(self) -> str:
        """Tra ve ten dinh danh cua nguon du lieu
        
        Tra ve: 
            Ten cua tep du lieu nguon
        """
        return self._ten_nguon

    @staticmethod
    def kiem_tra_tep(
        duong_dan: str|Path,
        duoi_tep_hop_le: tuple[str,...] | None = None,
    )-> Path:
        """Kiem tra tep ton tai, khong rong va dung duoi mo rong cho phep
        
        Tham so: 
            duong_dan: duong dan toi tep can kiem tra
            duoi_tep_hop_le: tuple cac duoi tep hop le
        
        Tra ve: 
            Doi tuong Path da duoc kiem tra hop le
        
        Ngoai le: 
            LoiNapDuLieuError: khi tep khong ton tai, rong, sai dinh dang
        
        """
        tep = Path(duong_dan)

        if not tep.exists() or not tep.is_file():
            raise LoiNapDuLieuError(f"Khong tim thay tep du lieu: {tep}")
        if tep.stat().st_size == 0:
            raise LoiNapDuLieuError(f"Tep du lieu rong (0 byte): {tep}")
        if duoi_tep_hop_le is not None:
            duoi_tep_hop_le = tuple(d.lower() for d in duoi_tep_hop_le)
            if tep.suffix.lower() not in duoi_tep_hop_le:
                raise LoiNapDuLieuError(
                    f"Dinh dang khong hop le ({tep.suffix}) tai {tep}"
                )
        return tep

    # Dam bao moi lop BoNapDuLieu ke thua de phai co method 'nap'
    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Doc va chuan hoa du lieu tu nguon thanh dataframe
        
        Tra ve: 
            Bang du lieu Pandas da co cot khoa thoi gian theo gio dia phuong
        """

    def __repr__(self) ->str:
        """Tra ve chuoi mo ta ngan gon cua bo nap du lieu
        
        Tra ve:
            Chuoi bieu dien ten lop, ten nguon và duong dan tep
        """
        return (
            f"{type(self).__name__}({self._ten_nguon!r}, {str(self._duong_dan)!r})"
        )