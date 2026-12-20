"""Phan tich so lieu PM2.5 theo mua, luong mua va yeu to thoi tiet."""

import logging

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuRongError, LoiDuAnError, ThieuCotError

nhat_ky = logging.getLogger(__name__)


def _lay_cau_hinh_mac_dinh(cau_hinh: object = None) -> object:
    """Lay doi tuong CauHinh mac dinh neu khong duoc truyen vao."""
    if cau_hinh is not None:
        return cau_hinh
    try:
        return CauHinh.tu_tep()
    except (OSError, LoiDuAnError):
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
        """Khoi tao bo phan tich va doc nguong WHO, seed tu cau hinh.

        Tham so:
            cau_hinh: doi tuong CauHinh hoac tu dien tham so tuy chon.
        """
        cau_hinh = _lay_cau_hinh_mac_dinh(cau_hinh)
        self._cau_hinh = cau_hinh
        self._ket_qua: dict[str, object] = {}

        # Cấu hình có thể là từ điển hoặc đối tượng đọc từ YAML.
        if isinstance(cau_hinh, dict):
            self.nguong_who = float(cau_hinh.get("nguong_who", self.NGUONG_WHO_MAC_DINH))
            self.seed = int(cau_hinh.get("seed", self.SEED_MAC_DINH))
            self.cot_pm25 = str(cau_hinh.get("cot_pm25", self.COT_PM25_MAC_DINH))
        else:
            self.nguong_who = float(getattr(cau_hinh, "nguong_who", self.NGUONG_WHO_MAC_DINH))
            self.seed = int(getattr(cau_hinh, "seed", self.SEED_MAC_DINH))
            self.cot_pm25 = str(getattr(cau_hinh, "cot_pm25", self.COT_PM25_MAC_DINH))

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
        if not cot_can_co:
            return

        thieu = [cot for cot in cot_can_co if cot not in df.columns]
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
        # Mỗi nhóm tạo một dòng, mỗi phép tính tạo một cột kết quả.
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
        """Tinh thong ke mo ta va ty le ban ghi theo gio vuot nguong WHO."""
        # Nhóm trống dùng giá trị 0 để giữ định dạng kết quả của dự án.
        if mang.size == 0:
            return {
                "trung_vi": 0.0,
                "trung_binh": 0.0,
                "do_lech_chuan": 0.0,
                "p90": 0.0,
                "ty_le_vuot_who_pct": 0.0,
            }

        so_vuot = int((mang > nguong_who).sum())
        return {
            "trung_vi": float(np.median(mang)),
            "trung_binh": float(np.mean(mang)),
            "do_lech_chuan": float(np.std(mang)),
            "p90": float(np.percentile(mang, 90)),
            "ty_le_vuot_who_pct": so_vuot / mang.size * 100,
        }

    def _phan_tich_theo_mua(self, df: pd.DataFrame) -> dict[str, object]:
        """So sánh trung vị và trung bình PM2.5 của hai mùa."""
        self.kiem_tra_bang(df, [self.cot_pm25, "mua"])
        pm25 = df[self.cot_pm25].to_numpy(dtype=float)
        mua = df["mua"].to_numpy()
        chung = self._thong_ke_mang(pm25, self.nguong_who)
        kho = self._thong_ke_mang(pm25[mua == "mua_kho"], self.nguong_who)
        mua_mua = self._thong_ke_mang(pm25[mua == "mua_mua"], self.nguong_who)

        ty_so = 0.0
        if mua_mua["trung_vi"] > 0:
            ty_so = kho["trung_vi"] / mua_mua["trung_vi"]

        return {
            "chung": chung,
            "mua_kho": kho,
            "mua_mua": mua_mua,
            "ty_so_trung_vi_kho_tren_mua": ty_so,
            "chenh_lech_trung_binh_kho_tru_mua": kho["trung_binh"] - mua_mua["trung_binh"],
        }

    @staticmethod
    def _tinh_tuong_quan(x: np.ndarray, y: np.ndarray) -> float:
        """Tính tương quan Pearson trên các cặp số đo có đủ dữ liệu."""
        cap = pd.DataFrame({"pm25": x, "thoi_tiet": y}).dropna()

        # Giữ quy ước trả 0 khi thiếu dữ liệu hoặc một biến không thay đổi.
        if cap["pm25"].nunique() < 2 or cap["thoi_tiet"].nunique() < 2:
            return 0.0

        r = cap["pm25"].corr(cap["thoi_tiet"])
        return round(float(r), 4)

    def trung_binh_ngay(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh trung binh PM2.5 theo ngay-tram tu 24 gio dia phuong hop le.

        Tham so:
            df: bang du lieu sach co cot location_id, thoi_diem_gio va PM2.5.

        Tra ve:
            Bang trung binh ngay-tram kem so_gio, pm25_tb_24h, du_24_gio va mua.

        Ngoai le:
            DuLieuRongError: khi df rong.
            ThieuCotError: khi df thieu location_id, thoi_diem_gio hoac cot PM2.5.
        """
        # 1. Chuẩn hóa giờ Việt Nam và bỏ các số đo không hợp lệ.
        cot = ["location_id", "thoi_diem_gio", self.cot_pm25]
        self.kiem_tra_bang(df, cot)
        bang = df[cot].copy()
        bang["sensor_id"] = df.get("sensor_id", "khong_xac_dinh")
        utc = pd.to_datetime(bang["thoi_diem_gio"], errors="coerce", utc=True)
        bang["thoi_gian"] = utc.dt.tz_convert("Asia/Ho_Chi_Minh").dt.floor("h")
        bang[self.cot_pm25] = pd.to_numeric(bang[self.cot_pm25], errors="coerce")
        bang = bang.dropna()

        # 2. Mỗi cảm biến đóng góp một giá trị trong mỗi giờ của trạm.
        khoa_gio = ["location_id", "thoi_gian"]
        khoa_cam_bien = khoa_gio + ["sensor_id"]
        theo_cam_bien = bang.groupby(khoa_cam_bien, as_index=False)[self.cot_pm25].mean()
        theo_gio = theo_cam_bien.groupby(khoa_gio, as_index=False)[self.cot_pm25].mean()

        # 3. Tính trung bình ngày cho mỗi trạm và đánh dấu ngày có đủ 24 giờ.
        theo_gio["ngay"] = theo_gio["thoi_gian"].dt.date
        ngay = theo_gio.groupby(["location_id", "ngay"], as_index=False).agg(
            so_gio=("thoi_gian", "nunique"), pm25_tb_24h=(self.cot_pm25, "mean")
        )
        ngay["du_24_gio"] = ngay["so_gio"] == 24
        ngay["thang"] = pd.to_datetime(ngay["ngay"]).dt.month
        ngay["mua"] = np.where(ngay["thang"].isin([12, 1, 2, 3, 4]), "mua_kho", "mua_mua")
        return ngay

    def _thong_ke_who_24h(self, df: pd.DataFrame) -> dict[str, object] | None:
        """Mỗi trạm trong một ngày đủ 24 giờ được tính một lần."""
        if "location_id" not in df or "thoi_diem_gio" not in df:
            return None

        ngay = self.trung_binh_ngay(df)
        du_gio = ngay[ngay["du_24_gio"]]
        vuot = du_gio["pm25_tb_24h"] > self.nguong_who
        so_vuot = int(vuot.sum())
        ty_le = None
        if len(du_gio) > 0:
            ty_le = round(so_vuot / len(du_gio) * 100, 2)

        # Trung bình của các giá trị True/False là tỷ lệ ngày–trạm vượt ngưỡng.
        ty_le_theo_mua = {"mua_kho": None, "mua_mua": None}
        for mua, nhom in vuot.groupby(du_gio["mua"]):
            ty_le_theo_mua[mua] = round(float(nhom.mean()) * 100, 2)

        return {
            "don_vi": "ngay-tram",
            "nguong_ug_m3": self.nguong_who,
            "so_ngay_tram_du_24_gio": len(du_gio),
            "so_ngay_tram_thieu_gio": len(ngay) - len(du_gio),
            "so_ngay_tram_tren_nguong": so_vuot,
            "ty_le_ngay_tram_tren_nguong_pct": ty_le,
            "ty_le_theo_mua_pct": ty_le_theo_mua,
        }

    @staticmethod
    def _trung_binh_sau_mua(theo_gio: pd.DataFrame, so_gio: int) -> float | None:
        """Tính PM2.5 trung bình sau mỗi giờ có mưa tại cùng trạm."""
        # Ví dụ: mưa lúc 08:00, trễ 2 giờ thì tìm số đo lúc 10:00.
        moc_mua = theo_gio.loc[theo_gio["co_mua"], ["location_id", "gio"]].copy()
        moc_mua["gio"] += pd.Timedelta(hours=so_gio)

        # Chỉ giữ các mốc có số đo đúng trạm và đúng giờ đích.
        khop = moc_mua.merge(theo_gio, on=["location_id", "gio"], how="inner")
        gia_tri = khop["pm25"].dropna()
        if gia_tri.empty:
            return None
        return round(float(gia_tri.mean()), 2)

    @staticmethod
    def _dinh_truot_24h(theo_gio: pd.DataFrame) -> float | None:
        """Tìm trung bình cao nhất của 24 giờ liên tiếp, có thể qua nửa đêm."""
        cac_dinh = []
        for _, tram in theo_gio.groupby("location_id"):
            pm25 = tram.set_index("gio")["pm25"].sort_index()
            trung_binh = pm25.rolling("24h", min_periods=24).mean()
            dinh = trung_binh.max()
            if pd.notna(dinh):
                cac_dinh.append(float(dinh))

        if not cac_dinh:
            return None
        return round(max(cac_dinh), 2)

    def _thong_ke_theo_gio(self, df: pd.DataFrame) -> dict[str, object]:
        """Gộp theo trạm và giờ để tính trung bình trượt và độ trễ."""
        if "location_id" not in df or "thoi_diem_gio" not in df:
            return {
                "pm25_truot_24h_cao_nhat": None,
                "pm25_tb_sau_mua_theo_gio": {"tre_1h": None, "tre_2h": None, "tre_3h": None},
            }

        bang = df[["location_id", "thoi_diem_gio", self.cot_pm25, "co_mua"]].copy()
        utc = pd.to_datetime(bang["thoi_diem_gio"], utc=True, errors="coerce")
        bang["gio"] = utc.dt.floor("h")
        theo_gio = bang.groupby(["location_id", "gio"], as_index=False).agg(
            pm25=(self.cot_pm25, "mean"),
            co_mua=("co_mua", "any"),
        )

        return {
            "pm25_truot_24h_cao_nhat": self._dinh_truot_24h(theo_gio),
            "pm25_tb_sau_mua_theo_gio": {
                "tre_1h": self._trung_binh_sau_mua(theo_gio, 1),
                "tre_2h": self._trung_binh_sau_mua(theo_gio, 2),
                "tre_3h": self._trung_binh_sau_mua(theo_gio, 3),
            },
        }

    def _so_sanh_gio_mua(self, df: pd.DataFrame) -> dict[str, object]:
        """So sánh giờ có mưa với giờ không mưa, lấy nhóm không mưa làm mốc."""
        pm25 = df[self.cot_pm25].to_numpy(dtype=float)
        co_mua = df["co_mua"].to_numpy(dtype=bool)
        khi_mua = pm25[co_mua]
        khong_mua = pm25[~co_mua]

        tb_mua = float(khi_mua.mean()) if khi_mua.size else 0.0
        tb_khong_mua = float(khong_mua.mean()) if khong_mua.size else 0.0
        phan_tram_giam = 0.0
        if tb_khong_mua > 0 and khi_mua.size > 0:
            phan_tram_giam = (tb_khong_mua - tb_mua) / tb_khong_mua * 100

        return {
            "pm25_tb_khong_mua": round(tb_khong_mua, 2),
            "pm25_tb_co_mua": round(tb_mua, 2),
            "phan_tram_giam_khi_mua": round(phan_tram_giam, 2),
        }

    def _phan_tich_mua_va_thoi_tiet(self, df: pd.DataFrame) -> dict[str, object]:
        """So sánh mức mưa và tính tương quan PM2.5 với từng yếu tố thời tiết."""
        cot_thoi_tiet = [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "wind_speed_10m",
        ]
        cot_can_co = [self.cot_pm25, "mua", "co_mua", "muc_mua"] + cot_thoi_tiet
        self.kiem_tra_bang(df, cot_can_co)

        # Mỗi ô là PM2.5 trung bình của một mức mưa trong một mùa.
        bang_cheo = df.pivot_table(
            index="muc_mua", columns="mua", values=self.cot_pm25,
            aggfunc="mean", observed=False,
        )
        bang_cheo = bang_cheo.fillna(0.0).round(2)

        pm25 = df[self.cot_pm25].to_numpy(dtype=float)
        tuong_quan = {}
        for cot in cot_thoi_tiet:
            thoi_tiet = df[cot].to_numpy(dtype=float)
            tuong_quan[cot] = self._tinh_tuong_quan(pm25, thoi_tiet)

        ket_qua = self._so_sanh_gio_mua(df)
        ket_qua["bang_cheo_muc_mua_theo_mua"] = bang_cheo.to_dict()
        ket_qua["tuong_quan_thoi_tiet"] = tuong_quan
        ket_qua.update(self._thong_ke_theo_gio(df))
        return ket_qua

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
        # 1. So sánh hai mùa. Các tỷ lệ ở bước này đếm bản ghi theo giờ.
        theo_mua = self._phan_tich_theo_mua(df)
        chung = theo_mua["chung"]
        kho = theo_mua["mua_kho"]
        mua = theo_mua["mua_mua"]
        ty_so = theo_mua["ty_so_trung_vi_kho_tren_mua"]
        dap_an: dict[str, object] = {
            "trung_vi_chung": round(chung["trung_vi"], 2),
            "ty_le_vuot_who_pct": round(chung["ty_le_vuot_who_pct"], 2),
            "trung_vi_mua_kho": round(kho["trung_vi"], 2),
            "trung_vi_mua_mua": round(mua["trung_vi"], 2),
            "ty_le_vuot_who_mua_kho_pct": round(kho["ty_le_vuot_who_pct"], 2),
            "ty_le_vuot_who_mua_mua_pct": round(mua["ty_le_vuot_who_pct"], 2),
            "ty_so_trung_vi_kho_tren_mua": round(ty_so, 2),
        }

        # 2. Bổ sung lượng mưa, tương quan thời tiết và độ trễ.
        dap_an.update(self._phan_tich_mua_va_thoi_tiet(df))

        # 3. Đối chiếu ngưỡng 24 giờ bằng ngày đủ dữ liệu tại từng trạm.
        dap_an["who_24h"] = self._thong_ke_who_24h(df)

        # Lưu cả thống kê chi tiết để có thể tra cứu bằng bo_phan_tich[khoa].
        self._ket_qua = theo_mua.copy()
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
    bo_phan_tich = BoPhanTichPM25(cau_hinh)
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
    bo_phan_tich = BoPhanTichPM25(cau_hinh)
    return bo_phan_tich.tra_loi_cau_hoi(df)
