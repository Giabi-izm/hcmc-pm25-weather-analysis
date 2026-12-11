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
    """Quan ly tham so cau hinh thong nhat cho du an
    
    Tham so:
        du_lieu: tu dien cau hinh duoc doc tu YAML
        duong_dan_tep: duong dan toi tep cau hinh nguon (neu co)
    
    Ngoai le:
        LoiCauHinhError: khi cau hinh thieu muc bat buoc hoac gia tri sai

    """
    def __init__(
        self,
        du_lieu: dict[str, Any],
        duong_dan_tep: str | Path | None = None,
    )-> None:
        """Khoi tao va kiem tra tinh hop le cua du lieu cau hinh

        Tham so:
            du_lieu: tu dien cau hinh duoc doc tu YAML
            duong_dan_tep: duong dan toi tep cau hinh nguon (neu co)
    
        Ngoai le:
            LoCauHinhError: khi cau hinh thieu muc bat buoc hoac gia tri sai

        """
        self._kiem_tra_du_lieu(du_lieu)
        self._du_lieu: dict[str, Any] = copy.deepcopy(du_lieu)
        self._duong_dan_tep: Path | None = (
            Path(duong_dan_tep) if duong_dan_tep is not None else None
        )

    @staticmethod
    def _kiem_tra_du_lieu(du_lieu: Any) -> None:
        """Kiem tra du lieu bat buoc, kieu seed va duong dan truoc khi tao CauHinh
        
        Kiem tra:
        1. tep YAML rong, sai dinh dang dict
        2. dam bao day du muc MUC_BAT_BUOC
        3. sai kieu seed: 'int' va TH 'bool' lot qua
        4. mui_gio rong
        5. duong dan trong yaml phai la duong dan tuong doi
        6. sai ten kieu giong trong ANH_XA_KIEU 
        """

        # 1 tep YAML rong, sai dinh dang dict
        if not isinstance(du_lieu,dict) or not du_lieu:
            raise LoiCauHinhError("Noi dung cau hinh khong phai mot tu dien (YAML)")
        
        # 2. dam bao day du muc MUC_BAT_BUOC da quy dinh de khong thieu thong tin
        for muc in MUC_BAT_BUOC:
            if muc not in du_lieu or not isinstance(du_lieu[muc],dict):
                raise LoiCauHinhError(f"Thieu hoac sai dinh dang muc bat buoc: {muc}")
        # 3. sai kieu seed: 'int' va TH 'bool' lot qua
        seed = du_lieu["du_an"].get("seed")
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise LoiCauHinhError("Muc du_an.seed phai la so nguyen")

        # 4 dam bao mui gio khong duoc rong
        mui_gio = du_lieu["du_an"].get("mui_gio_dia_phuong")
        if not isinstance(mui_gio, str) or not mui_gio.strip():
            raise LoiCauHinhError("Muc du_an.mui_gio_dia_phuong khong duoc rong" )

        # 5. duong dan trong yaml phai la duong dan tuong doi
        for k,v  in du_lieu['duong_dan'].items():
            if  not isinstance(v, str) or not v.strip():
                raise LoiCauHinhError(f"Duong dan {k} phai la chuoi khong rong")
            if Path(v).is_absolute():
                raise LoiCauHinhError(f"Duong dan {k} phai la duong dan tuong doi")
        
        # 6 Kiem tra kieu cot trong phai dung chuan da quy uoc trong ANH_XA_KIEU
        # de cac kieu duoc goi bang cung mot str(ten) 
        kieu_cot = du_lieu["lam_sach"].get("kieu_du_lieu_cot", {})
        if not isinstance(kieu_cot, dict):
            raise LoiCauHinhError("lam_sach.kieu_du_lieu_cot phai la dict")
        for ten_cot, kieu in kieu_cot.items():
            if kieu not in ANH_XA_KIEU:
                raise LoiCauHinhError(f"Kieu '{kieu}' cua cot '{ten_cot}' khong hop le")
        

    @classmethod
    def tu_tep(cls, duong_dan: str| Path = Path("cau_hinh.yaml")) -> CauHinh:
        """Doc YAML tu o dia, va khoi tao CauHinh da xac thuc
        
        Tham so:
            duong_dan: duong dan toi tep cau hinh YAML (default: cau_hinh.yaml)
        
        Tra ve:
            Doi tuong CauHinh hop le va duong_dan_tep

        Ngoai le:
            LoiCauHinhError: khi tep khong ton tai, la thu muc, loi doc tep, loi cu phap YAML 
        """
        # De khong phai tu xu ly trich xuat yaml
        tep = Path(duong_dan)
        if not tep.exists() or not tep.is_file():
            raise LoiCauHinhError(f"Khong tim thay tep cau hinh: {tep}")
        try: 
            du_lieu = yaml.safe_load(tep.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as e:
            raise LoiCauHinhError(f"Loi khi doc file {tep}: {e}")
        return cls(du_lieu=du_lieu, duong_dan_tep=tep)

    def lay_duong_dan(self, ten_tep:str) -> Path:
        """Lay duong dan tuong doi theo ten khoa trong muc duong_dan (tu cau_hinh)

        Tham so: 
            ten_tep: ten khoa cau hinh duoc ghi trong duong_dan
        Tra ve:
            doi tuong Path tuong ung voi khoa duoc chi dinh
        
        Ngoai le:
            LoiCauHinhError: khi ten tep khong ton tai trong muc duong dan
        
        """
        # lay duong dan nhanh va chuan qua dung 1 kenh, khong bi lan lon va di sau vao _du_lieu 

        ds = self._du_lieu["duong_dan"]
        if ten_tep not in ds:
            raise LoiCauHinhError(f" Khong co khoa {ten_tep} trong muc duong_dan")
        return Path(ds[ten_tep])

    # Tao cac interface read-only de tranh sua truc tiep _du_lieu  va _duong_dan_tep

    @property
    def duong_dan_tep(self) -> Path | None:
        """Tra ve duong dan tep tu YAML
        
        Tra ve: Doi tuong Path toi tep YAML, hoac None neu khoi tao truc tiep tu dict
        """
        return self._duong_dan_tep

    @property
    def seed(self) -> int:
        """Tra ve gia tri seed co dinh toan du an
        
        Tra ve: 
            So nguyen duong doc tu du_an.seed trong yaml
        
        """
        return int(self._du_lieu["du_an"]["seed"])

    @property
    def mui_gio_dia_phuong(self) -> str:
        """Tra ve mui gio dia phuong chuan 
        
        Tra ve: 
            Chuoi ten mui gio (theo chuan IANA)
        """
        return str(self._du_lieu["du_an"]["mui_gio_dia_phuong"])

    @property
    def cot_khoa_ghep(self) -> str:
        """Tra ve ten cot khoa dung de ghep hai nguon du lieu.
        
        Tra ve: 
            Chuoi ten cot khoa da khai bao trong nap du lieu (vd 'thoi_diem_gio')
        """
        return str(self._du_lieu["nap_du_lieu"]["cot_khoa_ghep"])

    @property
    def nap_du_lieu(self) -> dict[str, Any]:
        """Tra ve ban sao muc cau hinh nap_du_lieu.
        
        Tra ve:
            Ban sao sau (deepcopy) cua muc nap_du_lieu de tranh sua nguoc cau hinh goc

        """
        return copy.deepcopy(self._du_lieu["nap_du_lieu"])

    @property
    def lam_sach(self) -> dict[str, Any]:
        """Tra ve ban sao muc cau hinh lam_sach.
        
        Tra ve: 
            Ban sao sau (deepcopy) cua muc lam_sach de tranh sua nguoc cau hinh goc
        
        """
        return copy.deepcopy(self._du_lieu["lam_sach"])

    @property
    def phan_tich(self) -> dict[str, Any]:
        """Tra ve ban sao muc cau hinh phan_tich.
        
        Tra ve:
            Ban sao sau (deepcopy) cua muc phan_tich de tranh sua nguoc cau hinh goc

        """
        return copy.deepcopy(self._du_lieu["phan_tich"])

    @property
    def nguon_tai_du_lieu(self) -> dict[str, Any]:
        """Tra ve ban sao muc cau hinh nguon_tai_du_lieu.
        
        Tra ve: 
            Ban sao sau (deepcopy) cua nguon_tai_du_lieu de tranh sua nguoc cau hinh goc

        """
        return copy.deepcopy(self._du_lieu.get("nguon_tai_du_lieu", {}))



    @property
    def kieu_du_lieu_cot(self) -> dict[str, type[Any]]:
        """Tra ve bang anh xa ten cot trong YAML sang kieu Python
        
        Tra ve:
            Tu dien anh xa ten cot (dang str) sang doi tuong kieu (int, float,...)
        
        """
        raw = self._du_lieu["lam_sach"].get("kieu_du_lieu_cot", {})
        return {cot: ANH_XA_KIEU[ten_kieu] for cot, ten_kieu in raw.items()}

    @property
    def du_lieu(self) -> dict[str,Any]:
        """ Tra ve ban sao cua toan bo du lieu tu dien cau hinh

        Tra ve: 
            Tu dien dict sao chep doc lap tu cau hinh.yaml
        """
        return copy.deepcopy(self._du_lieu)

    @property
    def nguong_who(self) -> float:
        """Tra ve nguong khuyen nghi cua WHO cho PM2.5 theo ngay (dv: ug/m3)
        
        Tra ve: 
            Gia tri so thuc nguong PM2.5 cua WHO (default: 15.0)
        """
        return float(self._du_lieu["phan_tich"].get("nguong_who_pm25", 15.0))

    @property
    def cot_pm25(self) -> str:
        """Tra ve ten cho chi so muc tieu - pm25 sau khi lam sach 
        
        Tra ve: 
            Chuoi ten cot muc tieu (default: pm25)
        """
        return str(self.du_lieu['lam_sach'].get("tham_so_muc_tieu","pm25"))



    # Ham tien dung, in va so sanh chuan

    def __repr__(self) -> str:
        """Tra ve chuoi tom tat Cau Hinh
        
        Tra ve:
            Chuoi gom ten lop, ten du an, gia tri seed, duong dan tep YAML nguon
        """
        ten = self._du_lieu['du_an'].get('ten', '')
        tep = str(self._duong_dan_tep) if self._duong_dan_tep is not None else None
        return f"{type(self).__name__}({ten!r}, seed = {self.seed}, tep = {tep!r})"

    def __eq__(self, khac: object) -> bool:
        """So sanh hai doi tuong CauHinh theo noi dung tham so
        
        Tham so:
            khac: doi tuong bat ki can so sanh voi CauHinh hien tai 
        
        Tra ve:
            True: cung noi dung cau hinh
            False: khac noi dung cau hinh
            NotImplementd: khac khong phai class CauHinh

        """ 
        if not isinstance(khac, CauHinh):
            return NotImplemented
        return self._du_lieu == khac._du_lieu
