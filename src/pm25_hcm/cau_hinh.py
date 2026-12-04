"""Lop CauHinh doc va xac thuc tham so tu tep cau_hinh.yaml"""
from __future__ import annotations

import copy
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from pm25_hcm.lop_co_so import LoiCauHinhError

# Chuan hoa kieu trong yaml 
ANH_XA_KIEU: dict[str, type[Any]] = {
    "int" : int,
    "float": float,
    "str": str,
    "bool": bool,
    "datetime": datetime,
}
# Dam bao cac muc bat buoc cho cau hinh tu yaml
MUC_BAT_BUOC: tuple[str,...] =(
    "du_an",
    "duong_dan",
    "nap_du_lieu",
    "lam_sach",
    "phan_tich",
)


class CauHinh:
    """Quan ly tham so cau hinh thong nhat cho du an"""
    def __init__(
        self,
        du_lieu: dict[str, Any],
        duong_dan: str | Path | None = None,
    
    )-> None:
        """Khoi tao va kiem tra tinh hop le cua du lieu cau hinh"""
        self._kiem_tra_du_lieu(du_lieu)
        self._du_lieu: dict[str, Any] = copy.deepcopy(du_lieu)
        self._duong_dan: Path | None = (
            Path(duong_dan) if duong_dan is not None else None
        )

    @staticmethod
    def _kiem_tra_du_lieu(du_lieu: Any) -> None:
        """Kiem tra du lieu bat buoc, kieu seed va duong dan"""
        if not isinstance(du_lieu,dict):
            raise LoiCauHinhError("Noi dung cau hinh khong phai mot tu dien (YAML)")
        
        for muc in MUC_BAT_BUOC:
            if muc not in du_lieu or not isinstance(du_lieu[muc],dict):
                raise LoiCauHinhError(f"Thieu hoac sai dinh dang muc bat buoc: {muc}")
        
        seed = du_lieu["du_an"].get("seed")
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise LoiCauHinhError("Muc du_an.seed phai la so nguyen")

        mui_gio = du_lieu["du_an"].get("mui_gio_dia_phuong")
        if not isinstance(mui_gio, str) or not mui_gio.strip():
            raise LoiCauHinhError("Muc du_an.mui_gio_dia_phuong khong duoc rong" )
        
        for k,v  in du_lieu['duong_dan'].items():
            if  not isinstance(v, str) or not v.strip():
                raise LoiCauHinhError(f"Duong dan {k} phai la chuoi khong rong")
            if Path(v).is_absolute():
                raise LoiCauHinhError(f"Duong dan {k} phai la duong dan tuong doi")

        kieu_cot = du_lieu["lam_sach"].get("kieu_du_lieu_cot", {})
        if not isinstance(kieu_cot, dict):
            raise LoiCauHinhError("lam_sach.kieu_du_lieu_cot phai la dict")
        for ten_cot, kieu in kieu_cot.items():
            if kieu not in ANH_XA_KIEU:
                raise LoiCauHinhError(f"Kieu '{kieu}' cua cot '{ten_cot}' khong hop le")
        

    @classmethod
    def tu_tep(cls, duong_dan: str| Path = Path("cau_hinh.yaml")) -> CauHinh:
        """Doc va tao CauHinh tu file YAML"""
        tep = Path(duong_dan)
        if not tep.exists() or not tep.is_file():
            raise LoiCauHinhError(f"Khong tim thay tep cau hinh: {tep}")
        try: 
            du_lieu = yaml.safe_load(tep.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as e:
            raise LoiCauHinhError(f"Loi khi doc file {tep}: {e}")
        return cls(du_lieu=du_lieu, duong_dan=tep)

    def lay_duong_dan(self, ten_tep:str) -> Path:
        """Lay duong dan dang Path theo ten trong muc duong dan"""

        ds = self._du_lieu["duong_dan"]
        if ten_tep not in ds:
            raise LoiCauHinhError(f" Khong co khoa {ten_tep} trong muc duong_dan")
        return Path(ds[ten_tep])

    @property
    def duong_dan_tep(self) -> Path | None:
        """Tra ve duong dan tep tu YAML"""
        return self._duong_dan_tep

    @property
    def seed(self) -> int:
        """Tra ve gia tri seed co dinh toan du an"""
        return int(self._du_lieu["du_an"]["seed"])

    @property
    def mui_gio_dia_phuong(self) -> str:
        """Tra ve mui gio dia phuong chuan """
        return str(self._du_lieu["du_an"]["mui_gio_dia_phuong"])

    @property
    def cot_khoa_ghep(self) -> str:
        """Tra ve ten cot khoa dung de ghep hai nguon du lieu."""
        return str(self._du_lieu["nap_du_lieu"]["cot_khoa_ghep"])

    @property
    def nap_du_lieu(self) -> dict[str, Any]:
        """Tra ve ban sao muc cau hinh nap_du_lieu."""
        return copy.deepcopy(self._du_lieu["nap_du_lieu"])

    @property
    def lam_sach(self) -> dict[str, Any]:
        """Tra ve ban sao muc cau hinh lam_sach."""
        return copy.deepcopy(self._du_lieu["lam_sach"])

    @property
    def phan_tich(self) -> dict[str, Any]:
        """Tra ve ban sao muc cau hinh phan_tich."""
        return copy.deepcopy(self._du_lieu["phan_tich"])

    @property
    def nguon_tai_du_lieu(self) -> dict[str, Any]:
        """Tra ve ban sao muc cau hinh nguon_tai_du_lieu."""
        return copy.deepcopy(self._du_lieu.get("nguon_tai_du_lieu", {}))



    @property
    def kieu_du_lieu_cot(self) -> dict[str, type[Any]]:
        """Tra ve anh xa ten cot sang kieu Python"""
        raw = self._du_lieu["lam_sach"].get("kieu_du_lieu_cot", {})
        return {cot: ANH_XA_KIEU[ten_kieu] for cot, ten_kieu in raw.items()}


    def __repr__(self) -> str:
        """Tra ve tom tat Cau Hinh"""
        ten = self._du_lieu['du_an'].get('ten', '')
        tep = str(self._duong_dan) if self._duong_dan is not None else None
        return f"{type(self).__name__}({ten!r}, seed = {self.seed}, tep = {tep!r})"

    def __eq__(self, khac: object) -> bool:
        """So sanh hai doi tuong CauHinh""" 
        if not isinstance(khac, CauHinh):
            return NotImplemented
        return self._du_lieu == khac._du_lieu
