"""Mo-dun phan tich so lieu PM2.5 va thoi tiet tai TP.HCM."""

import logging

import pandas as pd

try:
    from .lop_co_so import DuLieuRongError, ThieuCotError
except ImportError:
    class LoiDuAnError(Exception):
        """Ngoai le goc cua du an."""

    class DuLieuRongError(LoiDuAnError):
        """Phat ra khi bang du lieu rong."""

    class ThieuCotError(LoiDuAnError):
        """Phat ra khi bang thieu cot bat buoc."""


nhat_ky = logging.getLogger(__name__)


class BoPhanTichPM25:
    """Bo phan tich thong ke PM2.5 theo mua va yeu to thoi tiet.

    Tham so:
        cau_hinh: doi tuong CauHinh chua tham so nguong WHO va seed.
    """

    NGUONG_WHO_MAC_DINH = 15.0
    SEED_MAC_DINH = 20262
    COT_PM25_MAC_DINH = "pm25"

    def __init__(self, cau_hinh: object = None) -> None:
        self._cau_hinh = cau_hinh
        self._ket_qua: dict[str, object] = {}

    @property
    def nguong_who(self) -> float:
        """Tra ve nguong PM2.5 cua WHO doc tu cau hinh."""
        if self._cau_hinh is None:
            return self.NGUONG_WHO_MAC_DINH
        return float(self._cau_hinh.nguong_who)

    @property
    def seed(self) -> int:
        """Tra ve hat giong ngau nhien co dinh doc tu cau hinh."""
        if self._cau_hinh is None:
            return self.SEED_MAC_DINH
        return int(self._cau_hinh.seed)

    @property
    def cot_pm25(self) -> str:
        """Tra ve ten cot PM2.5 doc tu cau hinh."""
        if self._cau_hinh is None:
            return self.COT_PM25_MAC_DINH
        return str(self._cau_hinh.cot_pm25)

    @property
    def ket_qua(self) -> dict[str, object]:
        """Tra ve ban sao tu dien cac chi so da tinh."""
        return dict(self._ket_qua)

    @staticmethod
    def kiem_tra_bang(
        df: pd.DataFrame, cot_can_co: list[str] | None = None
    ) -> None:
        """Kiem tra bang khong rong va co du cac cot bat buoc.

        Tham so:
            df: bang du lieu can kiem tra.
            cot_can_co: danh sach ten cot bat buoc phai co trong df.

        Ngoai le:
            DuLieuRongError: khi df khong co dong nao.
            ThieuCotError: khi thieu it nhat mot cot trong cot_can_co.
        """
        if df.empty:
            raise DuLieuRongError("Bang du lieu dau vao bi rong.")
        if cot_can_co is not None:
            thieu = [c for c in cot_can_co if c not in df.columns]
            if thieu:
                raise ThieuCotError(f"Thieu cot bat buoc: {thieu}")

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Nhom du lieu theo danh sach cot va tinh thong ke mo ta.

        Tham so:
            df: bang du lieu da lam sach.
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang phang moi, moi dong la mot nhom kem cac cot thong ke.

        Ngoai le:
            DuLieuRongError: khi df rong.
            ThieuCotError: khi theo rong hoac co cot khong nam trong df.
        """
        if not theo:
            raise ThieuCotError("Danh sach cot nhom 'theo' khong duoc rong.")
        self.kiem_tra_bang(df, theo)

        if self.cot_pm25 in df.columns and self.cot_pm25 not in theo:
            cot_so = self.cot_pm25
        else:
            cot_ung_vien = [
                c for c in df.select_dtypes("number").columns if c not in theo
            ]
            if not cot_ung_vien:
                raise ThieuCotError("Khong tim thay cot so de tong hop.")
            cot_so = cot_ung_vien[0]

        bang = df.groupby(theo, as_index=False, dropna=False).agg(
            so_dong=(cot_so, "size"),
            trung_binh=(cot_so, "mean"),
            trung_vi=(cot_so, "median"),
            do_lech_chuan=(cot_so, "std"),
            nho_nhat=(cot_so, "min"),
            lon_nhat=(cot_so, "max"),
        )
        nhat_ky.info(
            "Tong hop %d dong theo %s -> %d nhom.", len(df), theo, len(bang)
        )
        return bang

    def __getitem__(self, khoa: str) -> object:
        return self._ket_qua[khoa]

    def __repr__(self) -> str:
        return f"BoPhanTichPM25(nguong_who={self.nguong_who})"


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        DuLieuRongError: khi bang du lieu dau vao rong.
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
    """
    bo_phan_tich = BoPhanTichPM25()
    return bo_phan_tich.tong_hop(df, theo)
