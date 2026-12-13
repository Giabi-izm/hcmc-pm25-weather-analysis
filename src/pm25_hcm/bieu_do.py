import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from .lop_co_so import DuLieuRongError, ThieuCotError
from .phan_tich import BoPhanTichPM25, _lay_cau_hinh_mac_dinh

nhat_ky = logging.getLogger(__name__)


class BoVeBieuDo:
    """Ve va xuat 4 bieu do PNG phan tich PM2.5 theo mua va thoi tiet.

    Tham so:
        cau_hinh: doi tuong CauHinh chua nguong WHO va ten cot.
    """

    COT_BAT_BUOC = (
        "mua",
        "thang",
        "gio",
        "co_mua",
        "muc_mua",
        "temperature_2m",
        "relative_humidity_2m",
        "precipitation",
        "wind_speed_10m",
    )

    def __init__(self, cau_hinh: object = None) -> None:
        """Khoi tao bo ve bieu do va bo phan tich dung chung cau hinh."""
        self._cau_hinh = _lay_cau_hinh_mac_dinh(cau_hinh)
        self._bo_phan_tich = BoPhanTichPM25(self._cau_hinh)
        self._danh_sach_tep: list[Path] = []
        self.nguong_who = self._bo_phan_tich.nguong_who
        self.cot_pm25 = self._bo_phan_tich.cot_pm25
        self.dpi = 150

    @property
    def danh_sach_tep(self) -> list[Path]:
        """Lay ban sao danh sach duong dan cac tep hinh da xuat.

        Tra ve:
            Danh sach cac doi tuong Path toi tep PNG.
        """
        return list(self._danh_sach_tep)

    @staticmethod
    def kiem_tra_bang(df: pd.DataFrame, cot_can_co: list[str]) -> None:
        """Kiem tra bang df khong rong va du cot truoc khi ve bieu do.

        Tham so:
            df: bang du lieu sach dung de ve bieu do.
            cot_can_co: danh sach ten cot bat buoc phai co.

        Ngoai le:
            DuLieuRongError: khi df rong.
            ThieuCotError: khi thieu cot trong cot_can_co.
        """
        if df.empty:
            raise DuLieuRongError("Bang du lieu dau vao bi rong.")
        thieu = [c for c in cot_can_co if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Thieu cot bat buoc de ve bieu do: {thieu}")

    def _luu_hinh(self, fig: plt.Figure, duong_dan: Path) -> Path:
        """Luu hinh PNG voi dpi >= 150 va dong figure."""
        fig.tight_layout()
        fig.savefig(duong_dan, dpi=self.dpi)
        plt.close(fig)
        return duong_dan

    def _ve_h1_phan_bo_theo_mua(self, df: pd.DataFrame, thu_muc: Path) -> Path:
        """Ve h1 so sanh phan bo PM2.5 giua mua kho va mua mua."""
        fig, ax = plt.subplots(figsize=(8, 5))
        nhan_mua = {"mua_kho": "Mua kho (T12-T4)", "mua_mua": "Mua mua (T5-T11)"}
        du_lieu, nhan = [], []
        for ma in ("mua_kho", "mua_mua"):
            vals = df.loc[df["mua"] == ma, self.cot_pm25].dropna().values
            if len(vals) > 0:
                du_lieu.append(vals)
                nhan.append(nhan_mua[ma])

        ax.boxplot(du_lieu, showfliers=False)
        ax.set_xticks(range(1, len(nhan) + 1))
        ax.set_xticklabels(nhan)
        ax.axhline(
            self.nguong_who,
            color="red",
            linestyle="--",
            label=f"Nguong WHO ({self.nguong_who} ug/m3)",
        )
        ax.set_ylim(bottom=0)
        ax.set_title("Phan bo PM2.5 giua mua kho va mua mua")
        ax.set_xlabel("Mua trong nam")
        ax.set_ylabel("Nong do PM2.5 (ug/m3)")
        ax.legend()
        return self._luu_hinh(fig, thu_muc / "h1_phan_bo_pm25_theo_mua.png")

    def _ve_h2_dien_bien_thang(self, df: pd.DataFrame, thu_muc: Path) -> Path:
        """Ve h2 dien bien thang cua PM2.5 trung vi, % vuot WHO va luong mua."""
        bang = df.copy()
        bang["_vuot"] = bang[self.cot_pm25] > self.nguong_who
        thang_df = (
            bang.groupby("thang", as_index=False)
            .agg(
                pm25_tv=(self.cot_pm25, "median"),
                vuot_pct=("_vuot", "mean"),
                mua_tb=("precipitation", "mean"),
            )
            .sort_values("thang")
        )
        thang_df["vuot_pct"] = thang_df["vuot_pct"] * 100.0

        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
        ax1.plot(thang_df["thang"], thang_df["pm25_tv"], marker="o", label="PM2.5 trung vi")
        ax1.axhline(self.nguong_who, color="red", linestyle="--", label="Nguong WHO")
        ax1.set_ylim(bottom=0)
        ax1.set_ylabel("PM2.5 (ug/m3)")
        ax1.set_title("Dien bien PM2.5, ty le vuot WHO va luong mua theo thang")
        ax1.legend()

        ax2.bar(thang_df["thang"], thang_df["vuot_pct"], color="tab:red", label="Vuot WHO (%)")
        ax2.set_ylim(0, 100)
        ax2.set_ylabel("Vuot WHO (%)")
        ax2.legend()

        ax3.bar(thang_df["thang"], thang_df["mua_tb"], color="tab:blue", label="Luong mua TB")
        ax3.set_ylim(bottom=0)
        ax3.set_xlabel("Thang")
        ax3.set_ylabel("Luong mua (mm/gio)")
        ax3.set_xticks(thang_df["thang"])
        ax3.legend()
        return self._luu_hinh(fig, thu_muc / "h2_dien_bien_thang_va_vuot_who.png")

    def _ve_h3_cuong_do_mua_va_tre(
        self, df: pd.DataFrame, thu_muc: Path, kq: dict[str, object]
    ) -> Path:
        """Ve h3 PM2.5 trung binh theo muc mua va do tre 1-3 gio sau mua."""
        tb_muc = df.groupby("muc_mua")[self.cot_pm25].mean()
        nhan_muc = [m for m in ("khong_mua", "mua_nho", "mua_vua", "mua_to") if m in tb_muc.index]
        nhan_muc = nhan_muc + [m for m in tb_muc.index if m not in nhan_muc]
        gia_tri_muc = [float(tb_muc[m]) for m in nhan_muc]

        tre = kq["pm25_tb_sau_mua_theo_gio"]
        nhan_tre = ["Trong mua (0h)", "Sau 1h", "Sau 2h", "Sau 3h"]
        gia_tri_tre = [float(kq["pm25_tb_co_mua"]), tre["tre_1h"], tre["tre_2h"], tre["tre_3h"]]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
        ax1.bar(nhan_muc, gia_tri_muc, color="tab:cyan", label="PM2.5 TB")
        ax1.axhline(self.nguong_who, color="red", linestyle="--", label="Nguong WHO")
        ax1.set_ylim(bottom=0)
        ax1.set_title("PM2.5 theo cuong do mua")
        ax1.set_xlabel("Muc mua")
        ax1.set_ylabel("PM2.5 TB (ug/m3)")
        ax1.legend()

        ax2.plot(nhan_tre, gia_tri_tre, marker="o", color="tab:green", label="PM2.5 TB")
        ax2.axhline(self.nguong_who, color="red", linestyle="--", label="Nguong WHO")
        ax2.set_ylim(bottom=0)
        ax2.set_title("PM2.5 sau mua 1-3 gio")
        ax2.set_xlabel("Thoi diem")
        ax2.set_ylabel("PM2.5 TB (ug/m3)")
        ax2.legend()
        return self._luu_hinh(fig, thu_muc / "h3_pm25_theo_cuong_do_mua_va_tre.png")

    def _ve_h4_chu_ky_gio_va_tuong_quan(
        self, df: pd.DataFrame, thu_muc: Path, kq: dict[str, object]
    ) -> Path:
        """Ve h4 chu ky 24 gio theo mua va he so tuong quan voi thoi tiet."""
        theo_gio = df.groupby(["mua", "gio"], as_index=False)[self.cot_pm25].mean()

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
        for ma, ten in (("mua_kho", "Mua kho"), ("mua_mua", "Mua mua")):
            nhanh = theo_gio[theo_gio["mua"] == ma].sort_values("gio")
            if not nhanh.empty:
                ax1.plot(nhanh["gio"], nhanh[self.cot_pm25], marker=".", label=ten)
        ax1.axhline(self.nguong_who, color="red", linestyle="--", label="Nguong WHO")
        ax1.set_ylim(bottom=0)
        ax1.set_title("Chu ky PM2.5 theo 24 gio")
        ax1.set_xlabel("Gio trong ngay")
        ax1.set_ylabel("PM2.5 TB (ug/m3)")
        ax1.legend()

        tuong_quan = kq["tuong_quan_thoi_tiet"]
        nhan_bien = ["Nhiet do", "Do am", "Luong mua", "Toc do gio"]
        cot_bien = ["temperature_2m", "relative_humidity_2m", "precipitation", "wind_speed_10m"]
        he_so = [float(tuong_quan[c]) for c in cot_bien]

        ax2.barh(nhan_bien, he_so, color="tab:purple", label="Tuong quan r")
        ax2.axvline(0.0, color="black", linewidth=0.8)
        ax2.set_xlim(-1.0, 1.0)
        ax2.set_title("Tuong quan PM2.5 va thoi tiet")
        ax2.set_xlabel("He so tuong quan (r)")
        ax2.legend()
        return self._luu_hinh(fig, thu_muc / "h4_tuong_quan_thoi_tiet_va_chu_ky_gio.png")

    def ve_tat_ca(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Ve va luu du 4 bieu do PNG vao thu_muc_ra.

        Tham so:
            df: bang du lieu da lam sach dung de truc quan hoa.
            thu_muc_ra: thu muc luu cac tep PNG.

        Tra ve:
            Danh sach duong dan 4 tep PNG da tao.

        Ngoai le:
            DuLieuRongError: khi df rong.
            ThieuCotError: khi df thieu cot bat buoc.
        """
        plt.switch_backend("Agg")
        self.kiem_tra_bang(df, [self.cot_pm25] + list(self.COT_BAT_BUOC))
        kq = self._bo_phan_tich.tra_loi_cau_hoi(df)

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        self._danh_sach_tep = [
            self._ve_h1_phan_bo_theo_mua(df, thu_muc),
            self._ve_h2_dien_bien_thang(df, thu_muc),
            self._ve_h3_cuong_do_mua_va_tre(df, thu_muc, kq),
            self._ve_h4_chu_ky_gio_va_tuong_quan(df, thu_muc, kq),
        ]
        nhat_ky.info("Da xuat %d bieu do vao %s.", len(self), thu_muc)
        return list(self._danh_sach_tep)

    def __len__(self) -> int:
        """Tra ve so luong bieu do da ket xuat."""
        return len(self._danh_sach_tep)

    def __repr__(self) -> str:
        """Bieu dien ngan gon doi tuong BoVeBieuDo duoi dang chuoi."""
        return f"BoVeBieuDo(dpi={self.dpi}, so_hinh={len(self)})"


def ve_bieu_do(
    df: pd.DataFrame, thu_muc_ra: str | Path, cau_hinh: object = None
) -> list[Path]:
    """Ve va luu cac bieu do phan tich PM2.5 vao thu muc chi dinh.

    Tham so:
        df: bang du lieu da lam sach dung de ve 4 bieu do.
        thu_muc_ra: thu muc dau ra cho cac tep PNG.
        cau_hinh: doi tuong CauHinh tuy chon.

    Tra ve:
        Danh sach duong dan cac tep PNG da luu.

    Ngoai le:
        DuLieuRongError: khi df rong.
        ThieuCotError: khi df thieu cot bat buoc.
    """
    bo_ve = BoVeBieuDo(_lay_cau_hinh_mac_dinh(cau_hinh))
    return bo_ve.ve_tat_ca(df, thu_muc_ra)
