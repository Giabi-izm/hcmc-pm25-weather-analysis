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

    def __getitem__(self, khoa: str) -> object:
        return self._ket_qua[khoa]

    def __repr__(self) -> str:
        return f"BoPhanTichPM25(nguong_who={self.nguong_who})"
