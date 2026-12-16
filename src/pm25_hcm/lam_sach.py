from datetime import datetime
from os import stat
import pandas as pd
from pandas.api.types import (
    is_numeric_dtype,
    is_integer_dtype,
    is_float_dtype,
    is_string_dtype,
    is_datetime64_any_dtype,
    is_bool_dtype,
)
from .lop_co_so import ThieuCotError, DuLieuRongError

class TapDuLieuSach:
    """ Dong goi dataframe sach"""
    def __init__(self, bang):
        self._bang = bang.copy()

    @property
    def bang(self):
        """ Tra ve ban sao cua _bang de tranh bi sua ngoai y muon"""
        return self._bang.copy()

    def __len__(self):
        """ Tra ve so dong cua dataframe"""
        return len(self._bang)
    
    def __getitem__(self, khoa):
        """ Tra ve cot neu khoa la str, lat cat dong neu khoa la int"""
        return self._bang[khoa] if isinstance(khoa, str) else self._bang.iloc[khoa]
    
    def __eq__(self, khac):
        """ So sanh 2 tap du lieu sach co giong nhau hoan toan khong"""
        if not isinstance(khac, TapDuLieuSach):
            return False
        return self._bang.equals(khac._bang)

    def __repr__(self):
        so_dong, so_cot = self._bang.shape
        return f"{type(self).__name__}(so_dong = {so_dong}, so_cot = {so_cot})"

class BoLamSachDuLieu:
    def __init__(self, cau_hinh):
        self._cau_hinh = cau_hinh
        self._thong_ke = {
            "gia_tri_thieu" : 0,
            "ban_ghi_trung" : 0,
            "kieu_sai" : 0,
            "danh_muc_chuan_hoa" : 0
        }
    
    @property
    def thong_ke(self):
        """ Tra ve ban sao cua tu dien self._thong_ke"""
        return dict(self._thong_ke)
    
    @staticmethod
    def xac_dinh_mua(thang, thang_mua_kho):
        """ Phan loai mua kho hay mua dua vao thang"""
        return "mua_kho" if thang in thang_mua_kho else "mua_mua"
    
    @staticmethod
    def kiem_tra_cot_bat_buoc(df, cot_bat_buoc):
        """Kiem tra bang co du cot bat buoc va khong co cot nao toan gia tri thieu."""
        thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Thieu cac cot bat buoc: {thieu}")
        for c in cot_bat_buoc:
            if df[c].isna().all():
                raise DuLieuRongError(f"Cot bat buoc '{c}' toan gia tri thieu")

    @staticmethod
    def loai_bo_cot_thua(df, ds_cot_thua):
        """ Loai bo cac cot thua """
        df = df.copy()
        for cot in ds_cot_thua:
            if cot not in df.columns:
                continue
            df = df.drop(cot, axis=1)
        return df

    @staticmethod
    def dem_so_gia_tri_thieu(df):
        """ Dem so gia tri thieu trong dataframe"""
        return df.isna().sum().sum()

    @staticmethod
    def xu_ly_gia_tri_thieu(df):
        """Bảng nhỏ chỉ điền thiếu cho các cột phụ, bảng lớn loại dòng thiếu."""
        df = df.copy()
        if len(df) > 10000:
            return df.dropna()
        cot_chinh = BoLamSachDuLieu.KHOA_GOP_GIO + ["value", "pm25"]
        df = df.dropna(subset=[cot for cot in cot_chinh if cot in df.columns])
        for cot in df.columns:
            if cot in cot_chinh or not df[cot].isna().any():
                continue
            if is_numeric_dtype(df[cot]):
                df[cot] = df[cot].fillna(df[cot].mean())
            elif is_string_dtype(df[cot]) or is_bool_dtype(df[cot]):
                df[cot] = df[cot].fillna(df[cot].mode()[0])
            else:
                df = df.dropna(subset = [cot])
        return df
    
    @staticmethod
    def dem_so_ban_ghi_trung(df: pd.DataFrame) -> int:
        """Đếm số dòng dư theo đúng khóa dùng để gộp."""
        return int(df.duplicated(subset=BoLamSachDuLieu.KHOA_GOP_GIO).sum())

    KHOA_GOP_GIO = ["location_id", "sensor_id", "parameter_name", "thoi_diem_gio"]

    @staticmethod
    def gop_ban_ghi_trung(df: pd.DataFrame, ds_khoa: list[str]) -> pd.DataFrame:
        """Tính trung bình các phép đo hợp lệ và giữ thông tin phụ của dòng đầu."""
        df = df.copy()
        df["value"] = df.groupby(ds_khoa)["value"].transform("mean")
        return df.drop_duplicates(subset=ds_khoa, keep="first")
    
    @staticmethod
    def _dung_kieu(cot_series, kieu_mong_muon):
        """Kiem tra mot Series co dung kieu du lieu mong muon hay khong."""
        if kieu_mong_muon is int:
            return is_integer_dtype(cot_series)
        if kieu_mong_muon is float:
            return is_float_dtype(cot_series)
        if kieu_mong_muon is str:
            return is_string_dtype(cot_series)
        if kieu_mong_muon is bool:
            return is_bool_dtype(cot_series)
        if kieu_mong_muon is datetime:
            return is_datetime64_any_dtype(cot_series)
        return False

    @staticmethod
    def dem_kieu_sai(df, tu_dien):
        """Dem so cot co kieu du lieu sai so voi tu_dien."""
        dem = 0
        for ten, kieu in tu_dien.items():
            if ten in df.columns and not BoLamSachDuLieu._dung_kieu(df[ten], kieu):
                dem += 1
        return dem

    @staticmethod
    def xu_ly_kieu_sai(df, tu_dien):
        """Chuyen doi kieu du lieu cua cac cot sai ve kieu dung trong tu_dien."""
        df = df.copy()
        for ten, kieu in tu_dien.items():
            if ten not in df.columns or BoLamSachDuLieu._dung_kieu(df[ten], kieu):
                continue
            if kieu is float:
                df[ten] = pd.to_numeric(df[ten], errors="coerce").astype(float)
            elif kieu is int:
                so = pd.to_numeric(df[ten], errors="coerce")
                df[ten] = so.fillna(0).astype(int)
            elif kieu is str:
                df[ten] = df[ten].astype(str)
            elif kieu is bool:
                df[ten] = df[ten].astype(bool)
            elif kieu is datetime:
                df[ten] = pd.to_datetime(df[ten], errors="coerce")
            else:
                raise TypeError(f"Khong ho tro kieu du lieu: {kieu}")
        return df

    
    @staticmethod
    def dem_nguong_sai(df, tu_dien):
        """Dem so cot co gia tri nam ngoai nguong hoac danh muc hop le trong tu_dien."""
        if df.empty:
            return 0
        dem = 0
        for ten, nguong in tu_dien.items():
            if ten not in df.columns:
                continue
            if is_numeric_dtype(df[ten]):
                min_val, max_val = nguong
                thap_hon = min_val is not None and (df[ten] < min_val).any()
                cao_hon = max_val is not None and (df[ten] > max_val).any()
                if thap_hon or cao_hon:
                    dem += 1
            elif is_string_dtype(df[ten]):
                if not df[ten].dropna().isin(nguong).all():
                    dem += 1
            else:
                raise TypeError(f"Khong xac dinh duoc kieu du lieu cua cot {ten}")
        return dem

    @staticmethod
    def xu_ly_nguong_sai(df, tu_dien):
        """Loai bo cac dong co gia tri nam ngoai nguong hoac danh muc hop le."""
        df = df.copy()
        for ten, nguong in tu_dien.items():
            if ten not in df.columns:
                continue
            if is_numeric_dtype(df[ten]):
                min_val, max_val = nguong
                if min_val is not None:
                    df = df[df[ten] >= min_val]
                if max_val is not None:
                    df = df[df[ten] <= max_val]
            elif is_string_dtype(df[ten]):
                df = df[df[ten].isin(nguong)]
            else:
                raise TypeError(f"Khong xac dinh duoc kieu du lieu cua cot {ten}")
        return df
    
    @staticmethod
    def chuan_hoa_ten_tram(df, tu_dien):
        """Chuan hoa ten tram theo tu dien anh xa va loai bo khoang trang thua."""
        df = df.copy()
        if "location_name" not in df.columns:
            raise ThieuCotError("Dataframe khong co cot location_name")
        cot_sach = df["location_name"].astype(str).str.split().str.join(" ")
        df["location_name"] = cot_sach.replace(tu_dien).str.rstrip(".")
        return df

    @staticmethod
    def chuan_hoa_don_vi_do(df, tu_dien):
        """Chuan hoa don vi do theo tu dien anh xa."""
        df = df.copy()
        if "parameter_units" not in df.columns:
            raise ThieuCotError("Dataframe khong co cot parameter_units")
        cot_sach = df["parameter_units"].astype(str).str.split().str.join(" ")
        df["parameter_units"] = cot_sach.replace(tu_dien)
        return df

    @staticmethod
    def dem_so_danh_muc_can_chuan_hoa(df, tu_dien_ten_tram, tu_dien_don_vi):
        """Dem so dong co danh muc can chuan hoa."""
        if df.empty:
            return 0
        dem = 0
        if "location_name" in df.columns:
            cot_tram = df["location_name"].astype(str).str.split().str.join(" ")
            dem += int(cot_tram.isin(tu_dien_ten_tram).sum())
        if "parameter_units" in df.columns:
            cot_dv = df["parameter_units"].astype(str).str.split().str.join(" ")
            dem += int(cot_dv.isin(tu_dien_don_vi).sum())
        return dem

    @staticmethod
    def chuan_hoa_danh_muc(df, tu_dien_ten_tram, tu_dien_don_vi):
        """Chuan hoa danh muc ten tram va don vi do."""
        df = df.copy()
        df = BoLamSachDuLieu.chuan_hoa_ten_tram(df, tu_dien_ten_tram)
        df = BoLamSachDuLieu.chuan_hoa_don_vi_do(df, tu_dien_don_vi)
        return df
    
    @staticmethod
    def tao_cac_cot_thoi_gian(df, thang_mua_kho=(12, 1, 2, 3, 4)):
        """Tao cac cot thoi gian nam, thang, gio va mua tu thoi_diem_gio."""
        df = df.copy()
        thoi_gian = pd.to_datetime(df["thoi_diem_gio"], errors="coerce")
        df["nam"] = thoi_gian.dt.year
        df["thang"] = thoi_gian.dt.month
        df["gio"] = thoi_gian.dt.hour
        df["mua"] = df["thang"].apply(
            lambda t: BoLamSachDuLieu.xac_dinh_mua(t, thang_mua_kho)
        )
        return df

    @staticmethod
    def tao_cot_muc_mua(df, nguong_co_mua=0.1, nguong_mua_vua_to=2.5):
        """Tao cot co_mua va muc_mua tu cot precipitation."""
        df = df.copy()
        df["co_mua"] = df["precipitation"] >= nguong_co_mua
        df["muc_mua"] = pd.cut(
            df["precipitation"],
            bins=[-float("inf"), nguong_co_mua, nguong_mua_vua_to, float("inf")],
            labels=["khong_mua", "mua_nhe", "mua_vua_to"],
            right=False,
        ).astype(str)
        return df

    @staticmethod
    def tao_cot_dan_xuat(
        df,
        nguong_who=15.0,
        nguong_co_mua=0.1,
        nguong_mua_vua_to=2.5,
        thang_mua_kho=(12, 1, 2, 3, 4),
    ):
        """Tao cac cot dan xuat nam, thang, gio, mua, vuot_who, co_mua, muc_mua."""
        for cot in ("thoi_diem_gio", "precipitation"):
            if cot not in df.columns:
                raise ThieuCotError(f"Dataframe khong co cot {cot}")
        if "pm25" not in df.columns and "value" not in df.columns:
            raise ThieuCotError("Dataframe khong co cot pm25 hoac value")

        df = BoLamSachDuLieu.tao_cac_cot_thoi_gian(df, thang_mua_kho)
        df = BoLamSachDuLieu.tao_cot_muc_mua(df, nguong_co_mua, nguong_mua_vua_to)
        cot_pm25 = "pm25" if "pm25" in df.columns else "value"
        df["vuot_who"] = df[cot_pm25] > nguong_who
        return df
        
    @staticmethod
    def _lay_dict_cau_hinh(cau_hinh):
        """Trich xuat tu dien cau hinh tu doi tuong CauHinh hoac dict."""
        if hasattr(cau_hinh, "du_lieu"):
            return cau_hinh.du_lieu
        if hasattr(cau_hinh, "_du_lieu"):
            return cau_hinh._du_lieu
        return cau_hinh or {}

    @staticmethod
    def lay_tu_dien_kieu(cau_hinh):
        """Tra ve tu dien kieu du lieu chuan cho dem_kieu_sai va xu_ly_kieu_sai."""
        return {
            "thoi_diem_gio": datetime,
            "location_id": int,
            "sensor_id": int,
            "value": float,
            "temperature_2m": float,
            "relative_humidity_2m": float,
            "precipitation": float,
            "wind_speed_10m": float,
        }

    @staticmethod
    def lay_tu_dien_nguong(cau_hinh):
        """Tra ve tu dien nguong hop le chuan cho dem_nguong_sai va xu_ly_nguong_sai."""
        cfg = BoLamSachDuLieu._lay_dict_cau_hinh(cau_hinh)
        gioi_han = cfg.get("lam_sach", {}).get("gioi_han_gia_tri", {})
        return {
            "value": (gioi_han.get("pm25_min", 0.0), gioi_han.get("pm25_max", 500.0)),
            "relative_humidity_2m": (gioi_han.get("do_am_min", 0.0), gioi_han.get("do_am_max", 100.0)),
            "temperature_2m": (gioi_han.get("nhiet_do_min", 5.0), gioi_han.get("nhiet_do_max", 50.0)),
            "precipitation": (gioi_han.get("luong_mua_min", 0.0), None),
            "wind_speed_10m": (gioi_han.get("toc_do_gio_min", 0.0), None),
            "parameter_name": ("pm25",),
        }

    @staticmethod
    def lay_tu_dien_danh_muc(cau_hinh):
        """Tra ve cap tu dien (ten_tram, don_vi) cho chuan hoa danh muc."""
        cfg_ls = BoLamSachDuLieu._lay_dict_cau_hinh(cau_hinh).get("lam_sach", {})
        return (
            cfg_ls.get("chuan_hoa_ten_tram", {}),
            cfg_ls.get("chuan_hoa_don_vi", {}),
        )

    def thuc_hien(self, df):
        """Thuc hien quy trinh lam sach du lieu da nguon.

        Tham so:
            df: DataFrame du lieu tho hoac da hop nhat.

        Tra ve:
            Doi tuong TapDuLieuSach da chuan hoa va tao cot dan xuat.

        Ngoai le:
            DuLieuRongError: khi df rong hoac cot bat buoc toan gia tri thieu.
            ThieuCotError: khi df thieu mot hoac nhieu cot bat buoc.
        """
        # 1. Kiem tra bang rong va lay cau hinh
        if df.empty:
            raise DuLieuRongError("Dataframe rong")
        cfg = self._lay_dict_cau_hinh(self._cau_hinh)
        cfg_ls = cfg.get("lam_sach", {})
        cfg_tg = cfg.get("thoi_gian", {})
        cfg_pt = cfg.get("phan_tich", {})

        # 2. Kiem tra thieu cot bat buoc va cot toan gia tri thieu
        self.kiem_tra_cot_bat_buoc(df, cfg_ls.get("cot_bat_buoc_sau_hop_nhat", []))

        # 3. Loai bo cac cot thua theo cau hinh
        df_sach = self.loai_bo_cot_thua(df, cfg_ls.get("cot_bo_hoan_toan", []))

        # 4. Dem va xu ly gia tri thieu
        so_thieu = int(self.dem_so_gia_tri_thieu(df_sach))
        # Không điền PM2.5 hay khóa nhóm bị thiếu bằng giá trị của nhóm khác.
        self.kiem_tra_cot_bat_buoc(df_sach, self.KHOA_GOP_GIO + ["value"])
        df_sach = self.xu_ly_gia_tri_thieu(df_sach)

        # 5. Dem va xu ly kieu du lieu sai
        tu_dien_kieu = self.lay_tu_dien_kieu(self._cau_hinh)
        so_kieu_sai = int(self.dem_kieu_sai(df_sach, tu_dien_kieu))
        df_sach = self.xu_ly_kieu_sai(df_sach, tu_dien_kieu)

        # 6. Lọc từng phép đo trước khi tính trung bình để tránh che mất ngoại lai.
        tu_dien_nguong = self.lay_tu_dien_nguong(self._cau_hinh)
        so_nguong_sai = int(self.dem_nguong_sai(df_sach, tu_dien_nguong))
        df_sach = self.xu_ly_nguong_sai(df_sach, tu_dien_nguong)

        # 7. Mỗi trạm, cảm biến và thông số chỉ còn một giá trị cho mỗi giờ.
        df_sach = df_sach.dropna(subset=self.KHOA_GOP_GIO + ["value"])
        so_trung = self.dem_so_ban_ghi_trung(df_sach)
        df_sach = self.gop_ban_ghi_trung(df_sach, self.KHOA_GOP_GIO)

        # 8. Dem va chuan hoa danh muc (ten tram, don vi do)
        tu_dien_tram, tu_dien_don_vi = self.lay_tu_dien_danh_muc(self._cau_hinh)
        so_danh_muc = int(self.dem_so_danh_muc_can_chuan_hoa(df_sach, tu_dien_tram, tu_dien_don_vi))
        df_sach = self.chuan_hoa_danh_muc(df_sach, tu_dien_tram, tu_dien_don_vi)

        # 9. Doi ten cot value thanh pm25 (neu can) va tao cac cot dan xuat
        if "value" in df_sach.columns and "pm25" not in df_sach.columns:
            df_sach = df_sach.rename(columns={"value": "pm25"})
        df_sach = self.tao_cot_dan_xuat(
            df_sach,
            nguong_who=cfg_pt.get("nguong_who", 15.0),
            nguong_co_mua=cfg_pt.get("nguong_co_mua", 0.1),
            nguong_mua_vua_to=cfg_pt.get("nguong_mua_vua_to", 2.5),
            thang_mua_kho=cfg_tg.get("thang_mua_kho", [12, 1, 2, 3, 4]),
        )

        # 10. Cap nhat thong ke 4 nhom khuyet tat va tra ve TapDuLieuSach
        self._thong_ke = {
            "gia_tri_thieu": so_thieu,
            "ban_ghi_trung": so_trung,
            "kieu_sai": so_kieu_sai + so_nguong_sai,
            "danh_muc_chuan_hoa": so_danh_muc,
        }
        return TapDuLieuSach(df_sach)

    def thong_ke_thuc_hien(self, df):
        """Thong ke so luong 4 nhom khuyet tat tren df va tra ve tu dien self.thong_ke.

        Tham so:
            df: DataFrame can thong ke.

        Tra ve:
            Tu dien gom 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.
        """
        self.thuc_hien(df)
        return self.thong_ke

def _lay_cau_hinh_mac_dinh(cau_hinh=None):
    """Lay doi tuong CauHinh mac dinh neu khong duoc truyen vao."""
    if cau_hinh is not None:
        return cau_hinh
    try:
        from .cau_hinh import CauHinh

        return CauHinh.tu_tep()
    except Exception:
        return {}

def lam_sach(df, cau_hinh=None):
    """Lam sach bang du lieu ma khong sua df dau vao hay ghi tep.

    Tham so:
        df: DataFrame tho hoac da hop nhat hai nguon.
        cau_hinh: doi tuong CauHinh hoac dict tuy chon.

    Tra ve:
        DataFrame moi da duoc lam sach.

    Ngoai le:
        DuLieuRongError: khi bang rong hoac cot bat buoc toan gia tri thieu.
        ThieuCotError: khi thieu cot bat buoc.
    """
    bo_lam_sach = BoLamSachDuLieu(_lay_cau_hinh_mac_dinh(cau_hinh))
    return bo_lam_sach.thuc_hien(df).bang


def thong_ke_lam_sach(truoc, sau=None, cau_hinh=None):
    """Tinh thong ke 4 nhom khuyet tat: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Tham so:
        truoc: DataFrame truoc khi lam sach.
        sau: DataFrame sau khi lam sach (tuy chon).
        cau_hinh: doi tuong CauHinh hoac dict tuy chon.

    Tra ve:
        Tu dien co dung 4 khoa voi gia tri kieu int.
    """
    bo_lam_sach = BoLamSachDuLieu(_lay_cau_hinh_mac_dinh(cau_hinh))
    return bo_lam_sach.thong_ke_thuc_hien(truoc)

