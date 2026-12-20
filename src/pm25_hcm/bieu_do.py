"""Ve va xuat 4 bieu do PNG phan tich PM2.5 theo mua va thoi tiet."""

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
        "location_id",
        "thoi_diem_gio",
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
        """Khoi tao bo ve bieu do va bo phan tich dung chung cau hinh.

        Tham so:
            cau_hinh: doi tuong CauHinh hoac tu dien tham so tuy chon.
        """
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
        nhan_mua = {"mua_kho": "Mùa khô (T12–T4)", "mua_mua": "Mùa mưa (T5–T11)"}
        du_lieu, nhan = [], []
        for ma in ("mua_kho", "mua_mua"):
            vals = df.loc[df["mua"] == ma, self.cot_pm25].dropna().values
            if len(vals) > 0:
                du_lieu.append(vals)
                nhan.append(nhan_mua[ma])

        ax.boxplot(du_lieu, showfliers=False)
        ax.set_xticks(range(1, len(nhan) + 1))
        ax.set_xticklabels(nhan)
        ax.set_ylim(bottom=0)
        ax.set_title("Phân bố PM2.5 giữa mùa khô và mùa mưa (ẩn điểm ngoại lai)")
        ax.set_xlabel("Mùa trong năm")
        ax.set_ylabel("Nồng độ PM2.5 (µg/m³)")
        return self._luu_hinh(fig, thu_muc / "h1_phan_bo_pm25_theo_mua.png")

    def _ve_h2_dien_bien_thang(self, df: pd.DataFrame, thu_muc: Path) -> Path:
        """Ve trung vi theo gio, ty le ngay-tram 24h va luong mua theo thang."""
        bang = df.copy()
        thang_df = (
            bang.groupby("thang", as_index=False)
            .agg(
                pm25_tv=(self.cot_pm25, "median"),
                mua_tb=("precipitation", "mean"),
            )
            .sort_values("thang")
        )
        ngay = self._bo_phan_tich.trung_binh_ngay(df)
        ngay = ngay[ngay["du_24_gio"]].copy()
        ngay["vuot"] = ngay["pm25_tb_24h"] > self.nguong_who
        theo_ngay = ngay.groupby("thang", as_index=False)["vuot"].mean()
        theo_ngay["vuot_pct"] = theo_ngay["vuot"] * 100

        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
        ax1.plot(thang_df["thang"], thang_df["pm25_tv"], marker="o", label="PM2.5 trung vị")
        ax1.set_ylim(bottom=0)
        ax1.set_ylabel("PM2.5 (µg/m³)")
        ax1.set_title("PM2.5, tỷ lệ ngày–trạm vượt ngưỡng WHO và lượng mưa theo tháng")
        ax1.legend()

        ax2.bar(theo_ngay["thang"], theo_ngay["vuot_pct"], color="tab:red",
                label=f"PM2.5 trung bình 24 giờ > {self.nguong_who:g} µg/m³")
        ax2.set_ylim(0, 108)
        ax2.set_ylabel("Ngày–trạm vượt ngưỡng (%)")
        ax2.legend()

        ax3.bar(thang_df["thang"], thang_df["mua_tb"], color="tab:blue", label="Lượng mưa trung bình")
        ax3.set_ylim(bottom=0)
        ax3.set_xlabel("Tháng")
        ax3.set_ylabel("Lượng mưa (mm/giờ)")
        ax3.set_xticks(thang_df["thang"])
        ax3.legend()
        return self._luu_hinh(fig, thu_muc / "h2_dien_bien_thang_va_vuot_who.png")

    def _ve_h3_cuong_do_mua_va_tre(
        self, df: pd.DataFrame, thu_muc: Path, kq: dict[str, object]
    ) -> Path:
        """Ve h3 PM2.5 trung binh theo muc mua va do tre 1-3 gio sau mua."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)

        # Bên trái: mỗi cột là trung bình PM2.5 của một mức mưa.
        theo_muc = df.groupby("muc_mua")[self.cot_pm25].mean()
        theo_muc = theo_muc.rename({
            "khong_mua": "Không mưa",
            "mua_nhe": "Mưa nhẹ",
            "mua_vua_to": "Mưa vừa và to",
        })
        ax1.bar(theo_muc.index, theo_muc, color="tab:cyan")
        ax1.set_title("PM2.5 theo cường độ mưa")
        ax1.set_ylabel("PM2.5 trung bình (µg/m³)")
        ax1.set_ylim(bottom=0)

        # Bên phải: mốc 0 là giờ có mưa, kể cả khi mưa còn tiếp diễn.
        tre = kq["pm25_tb_sau_mua_theo_gio"]
        pm25 = [kq["pm25_tb_co_mua"], tre["tre_1h"], tre["tre_2h"], tre["tre_3h"]]
        ax2.plot(["Giờ có mưa", "+1 giờ", "+2 giờ", "+3 giờ"], pm25, "o-", color="tab:green")
        ax2.set_title("PM2.5 trong và sau giờ có mưa")
        return self._luu_hinh(fig, thu_muc / "h3_pm25_theo_cuong_do_mua_va_tre.png")

    def _ve_h4_chu_ky_gio_va_tuong_quan(
        self, df: pd.DataFrame, thu_muc: Path, kq: dict[str, object]
    ) -> Path:
        """Ve PM2.5 theo gio cua tung mua va tuong quan voi thoi tiet."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))

        # Bên trái: mỗi mùa có một đường trung bình theo giờ trong ngày.
        ten_mua = {"mua_kho": "Mùa khô", "mua_mua": "Mùa mưa"}
        for mua, nhom in df.groupby("mua"):
            theo_gio = nhom.groupby("gio")[self.cot_pm25].mean()
            ax1.plot(theo_gio.index, theo_gio, marker=".", label=ten_mua.get(mua, mua))
        ax1.set_title("PM2.5 theo giờ trong ngày")
        ax1.set_xlabel("Giờ")
        ax1.set_ylabel("PM2.5 trung bình (µg/m³)")
        ax1.set_ylim(bottom=0)
        ax1.legend()

        # Bên phải: ghép tên từng yếu tố với hệ số đã tính trong phan_tich.py.
        r = kq["tuong_quan_thoi_tiet"]
        he_so = {
            "Nhiệt độ": r["temperature_2m"],
            "Độ ẩm": r["relative_humidity_2m"],
            "Lượng mưa": r["precipitation"],
            "Tốc độ gió": r["wind_speed_10m"],
        }
        ax2.barh(he_so.keys(), he_so.values(), color="tab:purple")
        ax2.axvline(0, color="black", linewidth=0.8)
        ax2.set_xlim(-1, 1)
        ax2.set_title("Tương quan giữa PM2.5 và thời tiết")
        ax2.set_xlabel("Hệ số tương quan Pearson (r)")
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
