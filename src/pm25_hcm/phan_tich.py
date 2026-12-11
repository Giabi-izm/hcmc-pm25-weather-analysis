import logging

import numpy as np
import pandas as pd

try:
    from .lop_co_so import DuLieuRongError, LoiDuAnError, ThieuCotError
except ImportError:
    class LoiDuAnError(Exception):
        pass

    class DuLieuRongError(LoiDuAnError):
        pass

    class ThieuCotError(LoiDuAnError):
        pass


nhat_ky = logging.getLogger(__name__)


def _lay_cau_hinh_mac_dinh(cau_hinh: object = None) -> object:
    """Lay doi tuong CauHinh mac dinh neu khong duoc truyen vao."""
    if cau_hinh is not None:
        return cau_hinh
    try:
        from .cau_hinh import CauHinh

        return CauHinh.tu_tep()
    except (ImportError, OSError, LoiDuAnError):
        return {}


class BoPhanTichPM25:
    """Lop phan tich thong ke PM2.5 theo mua va yeu to thoi tiet.

    Tham so:
        cau_hinh: doi tuong CauHinh chua nguong WHO, seed va ten cot.
    """

    NGUONG_WHO_MAC_DINH = 15.0
    SEED_MAC_DINH = 20262
    COT_PM25_MAC_DINH = "pm25"

    def __init__(self, cau_hinh: object = None) -> None:
        """Khoi tao bo phan tich va doc nguong WHO, seed tu cau hinh."""
        self._cau_hinh = _lay_cau_hinh_mac_dinh(cau_hinh)
        self._ket_qua: dict[str, object] = {}
        self.nguong_who = self.NGUONG_WHO_MAC_DINH
        self.seed = self.SEED_MAC_DINH
        self.cot_pm25 = self.COT_PM25_MAC_DINH

        if isinstance(self._cau_hinh, dict):
            self.nguong_who = float(
                self._cau_hinh.get("nguong_who", self.NGUONG_WHO_MAC_DINH)
            )
            self.seed = int(self._cau_hinh.get("seed", self.SEED_MAC_DINH))
            self.cot_pm25 = str(
                self._cau_hinh.get("cot_pm25", self.COT_PM25_MAC_DINH)
            )
        elif self._cau_hinh is not None:
            try:
                self.nguong_who = float(self._cau_hinh.nguong_who)
                self.seed = int(self._cau_hinh.seed)
                self.cot_pm25 = str(self._cau_hinh.cot_pm25)
            except AttributeError:
                pass

    @property
    def ket_qua(self) -> dict[str, object]:
        """Lay ban sao tu dien cac chi so da tinh.

        Tra ve:
            Tu dien chua cac ket qua phan tich.
        """
        return dict(self._ket_qua)

    @staticmethod
    def kiem_tra_bang(
        df: pd.DataFrame, cot_can_co: list[str] | None = None
    ) -> None:
        """Kiem tra bang du lieu khong rong va co du cac cot bat buoc.

        Tham so:
            df: bang DataFrame can kiem tra xem co rong hay thieu cot khong.
            cot_can_co: danh sach ten cot bat buoc phai co trong df.

        Ngoai le:
            DuLieuRongError: khi df khong co dong nao.
            ThieuCotError: khi df thieu it nhat mot cot trong cot_can_co.
        """
        if df.empty:
            raise DuLieuRongError("Bang du lieu dau vao bi rong.")
        if cot_can_co is not None:
            thieu = [c for c in cot_can_co if c not in df.columns]
            if thieu:
                raise ThieuCotError(f"Thieu cot bat buoc: {thieu}")

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Gom nhom du lieu va tinh 6 chi so thong ke mo ta cho PM2.5.

        Tham so:
            df: bang du lieu sach chua cot PM2.5 va cac cot dung de nhom.
            theo: danh sach ten cot dung de chia nhom.

        Tra ve:
            Bang moi gom cac cot nhom va 6 cot thong ke PM2.5.

        Ngoai le:
            DuLieuRongError: khi df rong.
            ThieuCotError: khi theo rong hoac thieu cot trong df.
        """
        if not theo:
            raise ThieuCotError("Danh sach cot nhom 'theo' khong duoc rong.")
        self.kiem_tra_bang(df, list(theo) + [self.cot_pm25])
        cot_so = self.cot_pm25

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

    @staticmethod
    def _thong_ke_mang(
        mang: np.ndarray, nguong_who: float
    ) -> dict[str, float]:
        """Tinh trung vi, trung binh, do lech chuan, P90 va % vuot WHO."""
        if mang.size == 0:
            return {
                "trung_vi": 0.0,
                "trung_binh": 0.0,
                "do_lech_chuan": 0.0,
                "p90": 0.0,
                "ty_le_vuot_who_pct": 0.0,
            }
        so_vuot = (mang > nguong_who).sum()
        return {
            "trung_vi": float(np.median(mang)),
            "trung_binh": float(np.mean(mang)),
            "do_lech_chuan": float(np.std(mang)),
            "p90": float(np.percentile(mang, 90)),
            "ty_le_vuot_who_pct": float(so_vuot / mang.size * 100.0),
        }

    def _phan_tich_theo_mua(self, df: pd.DataFrame) -> dict[str, object]:
        """Nhan df sach (co PM2.5 va 'mua') de so sanh mua kho voi mua mua."""
        self.kiem_tra_bang(df, [self.cot_pm25, "mua"])
        pm25 = np.array(df[self.cot_pm25].values, dtype=float)
        mua = np.array(df["mua"].values)

        tk_chung = self._thong_ke_mang(pm25, self.nguong_who)
        tk_kho = self._thong_ke_mang(pm25[mua == "mua_kho"], self.nguong_who)
        tk_mua = self._thong_ke_mang(pm25[mua == "mua_mua"], self.nguong_who)

        if tk_mua["trung_vi"] > 0:
            ty_so = tk_kho["trung_vi"] / tk_mua["trung_vi"]
        else:
            ty_so = 0.0

        ket_qua_mua: dict[str, object] = {
            "chung": tk_chung,
            "mua_kho": tk_kho,
            "mua_mua": tk_mua,
            "ty_so_trung_vi_kho_tren_mua": float(ty_so),
            "chenh_lech_trung_binh_kho_tru_mua": float(
                tk_kho["trung_binh"] - tk_mua["trung_binh"]
            ),
        }
        self._ket_qua.update(ket_qua_mua)
        return ket_qua_mua

    @staticmethod
    def _tinh_tuong_quan(x: np.ndarray, y: np.ndarray) -> float:
        """Tinh he so tuong quan giua 2 mang so bang np.corrcoef."""
        hop_le = (~np.isnan(x)) & (~np.isnan(y))
        x_sach = x[hop_le]
        y_sach = y[hop_le]
        if x_sach.size < 2 or np.std(x_sach) == 0 or np.std(y_sach) == 0:
            return 0.0
        return round(float(np.corrcoef(x_sach, y_sach)[0, 1]), 4)

    def _phan_tich_mua_va_thoi_tiet(
        self, df: pd.DataFrame
    ) -> dict[str, object]:
        """Nhan df sach de tinh % giam khi mua, do tre 1-3h va tuong quan."""
        cot_thoi_tiet = [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "wind_speed_10m",
        ]
        self.kiem_tra_bang(
            df, [self.cot_pm25, "mua", "co_mua", "muc_mua"] + cot_thoi_tiet
        )

        cot_sap_xep = [
            c for c in ["location_id", "thoi_diem_gio"] if c in df.columns
        ]
        bang = df.sort_values(cot_sap_xep).copy() if cot_sap_xep else df.copy()
        bang["_co_mua_bool"] = bang["co_mua"].astype(bool)

        pm25 = np.array(bang[self.cot_pm25].values, dtype=float)
        co_mua = np.array(bang["_co_mua_bool"].values, dtype=bool)

        tb_khong_mua = (
            float(np.mean(pm25[~co_mua])) if (~co_mua).sum() > 0 else 0.0
        )
        tb_co_mua = float(np.mean(pm25[co_mua])) if co_mua.sum() > 0 else 0.0
        if tb_khong_mua > 0 and co_mua.sum() > 0:
            pct_giam = (tb_khong_mua - tb_co_mua) / tb_khong_mua * 100.0
        else:
            pct_giam = 0.0

        bang_cheo = (
            bang.pivot_table(
                index="muc_mua",
                columns="mua",
                values=self.cot_pm25,
                aggfunc="mean",
                observed=False,
            )
            .fillna(0.0)
            .round(2)
            .to_dict()
        )

        if "location_id" in bang.columns:
            tb_truot = (
                bang.groupby("location_id")[self.cot_pm25]
                .rolling(24, min_periods=1)
                .mean()
            )
            nhom_mua = bang.groupby("location_id")["_co_mua_bool"]
        else:
            tb_truot = bang[self.cot_pm25].rolling(24, min_periods=1).mean()
            nhom_mua = bang["_co_mua_bool"]

        tre_sau_mua: dict[str, float] = {}
        for gio_tre in (1, 2, 3):
            mat_na_tre = nhom_mua.shift(gio_tre, fill_value=False)
            dong_tre = bang.loc[mat_na_tre, self.cot_pm25]
            gia_tri = float(dong_tre.mean()) if len(dong_tre) > 0 else 0.0
            tre_sau_mua[f"tre_{gio_tre}h"] = round(gia_tri, 2)

        tuong_quan = {
            cot: self._tinh_tuong_quan(
                pm25, np.array(bang[cot].values, dtype=float)
            )
            for cot in cot_thoi_tiet
        }

        ket_qua_mua_tt: dict[str, object] = {
            "pm25_tb_khong_mua": round(tb_khong_mua, 2),
            "pm25_tb_co_mua": round(tb_co_mua, 2),
            "phan_tram_giam_khi_mua": round(float(pct_giam), 2),
            "pm25_truot_24h_cao_nhat": round(float(tb_truot.max()), 2),
            "pm25_tb_sau_mua_theo_gio": tre_sau_mua,
            "bang_cheo_muc_mua_theo_mua": bang_cheo,
            "tuong_quan_thoi_tiet": tuong_quan,
        }
        self._ket_qua.update(ket_qua_mua_tt)
        return ket_qua_mua_tt

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tong hop cac chi so tra loi du 3 ve cau hoi phan tich PM2.5.

        Tham so:
            df: bang du lieu sach ket hop quan trac PM2.5 va khi tuong.

        Tra ve:
            Tu dien chua cac con so chinh theo mua, mua va thoi tiet.

        Ngoai le:
            DuLieuRongError: khi df rong.
            ThieuCotError: khi df thieu cac cot phan tich bat buoc.
        """
        np.random.seed(self.seed)
        kq_mua = self._phan_tich_theo_mua(df)
        kq_thoi_tiet = self._phan_tich_mua_va_thoi_tiet(df)

        tk_chung = kq_mua["chung"]
        tk_kho = kq_mua["mua_kho"]
        tk_mua = kq_mua["mua_mua"]

        dap_an: dict[str, object] = {
            "trung_vi_chung": round(tk_chung["trung_vi"], 2),
            "ty_le_vuot_who_pct": round(tk_chung["ty_le_vuot_who_pct"], 2),
            "trung_vi_mua_kho": round(tk_kho["trung_vi"], 2),
            "trung_vi_mua_mua": round(tk_mua["trung_vi"], 2),
            "ty_le_vuot_who_mua_kho_pct": round(
                tk_kho["ty_le_vuot_who_pct"], 2
            ),
            "ty_le_vuot_who_mua_mua_pct": round(
                tk_mua["ty_le_vuot_who_pct"], 2
            ),
            "ty_so_trung_vi_kho_tren_mua": round(
                float(kq_mua["ty_so_trung_vi_kho_tren_mua"]), 2
            ),
        }
        dap_an.update(kq_thoi_tiet)
        self._ket_qua.update(dap_an)
        nhat_ky.info("Hoan tat tra_loi_cau_hoi tren %d dong.", len(df))
        return dap_an

    def __getitem__(self, khoa: str) -> object:
        """Lay nhanh mot chi so ket qua theo ten khoa."""
        return self._ket_qua[khoa]

    def __repr__(self) -> str:
        """Bieu dien ngan gon doi tuong BoPhanTichPM25 duoi dang chuoi."""
        return f"BoPhanTichPM25(nguong_who={self.nguong_who})"


def tong_hop(
    df: pd.DataFrame, theo: list[str], cau_hinh: object = None
) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach dung de gom nhom va tinh thong ke.
        theo: danh sach ten cot dung de nhom.
        cau_hinh: doi tuong CauHinh tuy chon.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        DuLieuRongError: khi bang du lieu dau vao rong.
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
    """
    bo_phan_tich = BoPhanTichPM25(_lay_cau_hinh_mac_dinh(cau_hinh))
    return bo_phan_tich.tong_hop(df, theo)


def tra_loi_cau_hoi(
    df: pd.DataFrame, cau_hinh: object = None
) -> dict[str, object]:
    """Tinh cac chi so chinh tra loi cau hoi nghien cuu tren bang df.

    Tham so:
        df: bang du lieu da lam sach dung de tinh toan cac chi so ket luan.
        cau_hinh: doi tuong CauHinh tuy chon.

    Tra ve:
        Tu dien gom tu 3 khoa tro len tra loi cau hoi phan tich.

    Ngoai le:
        DuLieuRongError: khi bang du lieu dau vao rong.
        ThieuCotError: khi bang thieu cot bat buoc.
    """
    bo_phan_tich = BoPhanTichPM25(_lay_cau_hinh_mac_dinh(cau_hinh))
    return bo_phan_tich.tra_loi_cau_hoi(df)
