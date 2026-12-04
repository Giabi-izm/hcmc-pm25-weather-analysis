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
    """ Đóng gói dataframe sạch"""
    def __init__(self, bang):
        self._bang = bang.copy()

    @property
    def bang(self):
        """ Trả về bản sao của _bang để tránh bị sửa ngoài ý muốn"""
        return self._bang.copy()

    def __len__(self):
        """ Trả về số dòng của dataframe"""
        return len(self._bang)
    
    def __getitem__(self, khoa):
        """ Trả về cột nếu khoa là str, lát cắt dòng nếu khoa là int"""
        return self._bang[khoa] if isinstance(khoa, str) else self._bang.iloc[khoa]
    
    def __eq__(self, khac):
        """ So sánh 2 tập dữ liệu sạch có giống nhau hoàn toàn không"""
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
        """ Trả về bản sao của từ điển self._thong_ke"""
        return dict(self._thong_ke)
    
    @staticmethod
    def xac_dinh_mua(thang, thang_mua_kho):
        """ Phân loại mùa khô hay mưa dựa vào tháng"""
        return "mua_kho" if thang in thang_mua_kho else "mua_mua"
    
    @staticmethod
    def kiem_tra_cot_bat_buoc(df, cot_bat_buoc):
        """Kiểm tra bảng có đủ cột bắt buộc và không có cột nào toàn giá trị thiếu."""
        thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Thiếu các cột bắt buộc: {thieu}")
        for c in cot_bat_buoc:
            if df[c].isna().all():
                raise DuLieuRongError(f"Cột bắt buộc '{c}' toàn giá trị thiếu")

    @staticmethod
    def loai_bo_cot_thua(df, ds_cot_thua):
        """ Loại bỏ các cột thừa """
        df = df.copy()
        for cot in ds_cot_thua:
            if cot not in df.columns:
                continue
            df = df.drop(cot, axis=1)
        return df

    @staticmethod
    def dem_so_gia_tri_thieu(df):
        """ Đếm số giá trị thiếu trong dataframe"""
        return df.isna().sum().sum()

    @staticmethod
    def xu_ly_gia_tri_thieu(df):
        """ Xoá dòng có giá trị thiếu nếu len(df) > 10000, cột datatime bị thiếu, ngược lại điền giá trị mode nếu cột có kiểu chữ và mean nếu cột có kiểu số"""
        df = df.copy()
        if len(df) > 10000:
            return df.dropna()
        for cot in df.columns:
            if cot == "pm25":
                df.dropna(subset = [cot])
            elif is_numeric_dtype(df[cot]):
                df[cot] = df[cot].fillna(df[cot].mean())
            elif is_string_dtype(df[cot]) or is_bool_dtype(df[cot]):
                df[cot] = df[cot].fillna(df[cot].mode()[0])
            else:
                df = df.dropna(subset = [cot])
        return df
    
    @staticmethod
    def dem_so_ban_ghi_trung(df):
        """ Đếm số bản ghi trùng giờ"""
        df = df.copy()
        return df["thoi_diem_gio"].duplicated().sum()

    @staticmethod
    def gop_ban_ghi_trung(df, ds_khoa):
        """ Giữ lại bản ghi index thấp hơn trong số các bản ghi trùng"""
        df = df.copy()
        df = df.drop_duplicates(subset = [ten for ten in ds_khoa], keep = "first")
        return df
    
    @staticmethod
    def _dung_kieu(cot_series, kieu_mong_muon):
        """Kiểm tra một Series có đúng kiểu dữ liệu mong muốn hay không."""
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
        """Đếm số cột có kiểu dữ liệu sai so với tu_dien."""
        dem = 0
        for ten, kieu in tu_dien.items():
            if ten in df.columns and not BoLamSachDuLieu._dung_kieu(df[ten], kieu):
                dem += 1
        return dem

    @staticmethod
    def xu_ly_kieu_sai(df, tu_dien):
        """Chuyển đổi kiểu dữ liệu của các cột sai về kiểu đúng trong tu_dien."""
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
                raise TypeError(f"Không hỗ trợ kiểu dữ liệu: {kieu}")
        return df

    
    @staticmethod
    def dem_nguong_sai(df, tu_dien):
        """Đếm số cột có giá trị nằm ngoài ngưỡng hoặc danh mục hợp lệ trong tu_dien."""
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
                raise TypeError(f"Không xác định được kiểu dữ liệu của cột {ten}")
        return dem

    @staticmethod
    def xu_ly_nguong_sai(df, tu_dien):
        """Loại bỏ các dòng có giá trị nằm ngoài ngưỡng hoặc danh mục hợp lệ."""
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
                raise TypeError(f"Không xác định được kiểu dữ liệu của cột {ten}")
        return df
    
    @staticmethod
    def chuan_hoa_ten_tram(df, tu_dien):
        """Chuẩn hoá tên trạm theo từ điển ánh xạ và loại bỏ khoảng trắng thừa."""
        df = df.copy()
        if "location_name" not in df.columns:
            raise ThieuCotError("Dataframe không có cột location_name")
        cot_sach = df["location_name"].astype(str).str.split().str.join(" ")
        df["location_name"] = cot_sach.replace(tu_dien).str.rstrip(".")
        return df

    @staticmethod
    def chuan_hoa_don_vi_do(df, tu_dien):
        """Chuẩn hoá đơn vị đo theo từ điển ánh xạ."""
        df = df.copy()
        if "parameter_units" not in df.columns:
            raise ThieuCotError("Dataframe không có cột parameter_units")
        cot_sach = df["parameter_units"].astype(str).str.split().str.join(" ")
        df["parameter_units"] = cot_sach.replace(tu_dien)
        return df

    @staticmethod
    def dem_so_danh_muc_can_chuan_hoa(df, tu_dien_ten_tram, tu_dien_don_vi):
        """Đếm số dòng có danh mục cần chuẩn hoá."""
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
        """Chuẩn hoá danh mục tên trạm và đơn vị đo."""
        df = df.copy()
        df = BoLamSachDuLieu.chuan_hoa_ten_tram(df, tu_dien_ten_tram)
        df = BoLamSachDuLieu.chuan_hoa_don_vi_do(df, tu_dien_don_vi)
        return df
    
    @staticmethod
    def tao_cac_cot_thoi_gian(df, thang_mua_kho=(12, 1, 2, 3, 4)):
        """Tạo các cột thời gian nam, thang, gio và mua từ thoi_diem_gio."""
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
        """Tạo cột co_mua và muc_mua từ cột precipitation."""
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
        """Tạo các cột dẫn xuất nam, thang, gio, mua, vuot_who, co_mua, muc_mua."""
        for cot in ("thoi_diem_gio", "precipitation"):
            if cot not in df.columns:
                raise ThieuCotError(f"Dataframe không có cột {cot}")
        if "pm25" not in df.columns and "value" not in df.columns:
            raise ThieuCotError("Dataframe không có cột pm25 hoặc value")

        df = BoLamSachDuLieu.tao_cac_cot_thoi_gian(df, thang_mua_kho)
        df = BoLamSachDuLieu.tao_cot_muc_mua(df, nguong_co_mua, nguong_mua_vua_to)
        cot_pm25 = "pm25" if "pm25" in df.columns else "value"
        df["vuot_who"] = df[cot_pm25] > nguong_who
        return df
        
    @staticmethod
    def _lay_dict_cau_hinh(cau_hinh):
        """Trích xuất từ điển cấu hình từ đối tượng CauHinh hoặc dict."""
        return cau_hinh.du_lieu if hasattr(cau_hinh, "du_lieu") else (cau_hinh or {})

    @staticmethod
    def lay_tu_dien_kieu(cau_hinh):
        """Trả về từ điển kiểu dữ liệu chuẩn cho dem_kieu_sai và xu_ly_kieu_sai."""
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
        """Trả về từ điển ngưỡng hợp lệ chuẩn cho dem_nguong_sai và xu_ly_nguong_sai."""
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
        """Trả về cặp từ điển (ten_tram, don_vi) cho chuẩn hoá danh mục."""
        cfg_ls = BoLamSachDuLieu._lay_dict_cau_hinh(cau_hinh).get("lam_sach", {})
        return (
            cfg_ls.get("chuan_hoa_ten_tram", {}),
            cfg_ls.get("chuan_hoa_don_vi", {}),
        )

    def thuc_hien(self, df):
        """Thực hiện làm sạch dữ liệu: xử lý thiếu, gộp trùng giờ, lọc kiểu/ngưỡng sai, chuẩn hoá danh mục, tạo cột dẫn xuất."""
        # 1. Kiểm tra bảng rỗng và lấy cấu hình
        if df.empty:
            raise DuLieuRongError("Dataframe rỗng")
        cfg = self._lay_dict_cau_hinh(self._cau_hinh)
        cfg_ls = cfg.get("lam_sach", {})
        cfg_tg = cfg.get("thoi_gian", {})
        cfg_pt = cfg.get("phan_tich", {})

        # 2. Kiểm tra thiếu cột bắt buộc và cột toàn giá trị thiếu
        self.kiem_tra_cot_bat_buoc(df, cfg_ls.get("cot_bat_buoc_sau_hop_nhat", []))

        # 3. Loại bỏ các cột thừa theo cấu hình
        df_sach = self.loai_bo_cot_thua(df, cfg_ls.get("cot_bo_hoan_toan", []))

        # 4. Đếm và xử lý giá trị thiếu
        so_thieu = int(self.dem_so_gia_tri_thieu(df_sach))
        df_sach = self.xu_ly_gia_tri_thieu(df_sach)

        # 5. Đếm và xử lý bản ghi trùng giờ
        so_trung = int(self.dem_so_ban_ghi_trung(df_sach))
        ds_khoa = [k for k in ("location_id", "sensor_id", "parameter_name", "thoi_diem_gio") if k in df_sach.columns]
        df_sach = self.gop_ban_ghi_trung(df_sach, ds_khoa or ["thoi_diem_gio"])

        # 6. Đếm và xử lý kiểu dữ liệu sai
        tu_dien_kieu = self.lay_tu_dien_kieu(self._cau_hinh)
        so_kieu_sai = int(self.dem_kieu_sai(df_sach, tu_dien_kieu))
        df_sach = self.xu_ly_kieu_sai(df_sach, tu_dien_kieu)

        # 7. Đếm và loại bỏ các dòng có giá trị nằm ngoài ngưỡng hợp lệ
        tu_dien_nguong = self.lay_tu_dien_nguong(self._cau_hinh)
        so_nguong_sai = int(self.dem_nguong_sai(df_sach, tu_dien_nguong))
        df_sach = self.xu_ly_nguong_sai(df_sach, tu_dien_nguong)

        # 8. Đếm và chuẩn hoá danh mục (tên trạm, đơn vị đo)
        tu_dien_tram, tu_dien_don_vi = self.lay_tu_dien_danh_muc(self._cau_hinh)
        so_danh_muc = int(self.dem_so_danh_muc_can_chuan_hoa(df_sach, tu_dien_tram, tu_dien_don_vi))
        df_sach = self.chuan_hoa_danh_muc(df_sach, tu_dien_tram, tu_dien_don_vi)

        # 9. Tạo các cột dẫn xuất (nam, thang, gio, mua, vuot_who, co_mua, muc_mua)
        df_sach = self.tao_cot_dan_xuat(
            df_sach,
            nguong_who=cfg_pt.get("nguong_who", 15.0),
            nguong_co_mua=cfg_pt.get("nguong_co_mua", 0.1),
            nguong_mua_vua_to=cfg_pt.get("nguong_mua_vua_to", 2.5),
            thang_mua_kho=cfg_tg.get("thang_mua_kho", [12, 1, 2, 3, 4]),
        )

        # 10. Cập nhật thống kê 4 nhóm khuyết tật và trả về TapDuLieuSach
        self._thong_ke = {
            "gia_tri_thieu": so_thieu,
            "ban_ghi_trung": so_trung,
            "kieu_sai": so_kieu_sai + so_nguong_sai,
            "danh_muc_chuan_hoa": so_danh_muc,
        }
        return TapDuLieuSach(df_sach)

    def thong_ke_thuc_hien(self, df):
        """Thống kê số lượng 4 nhóm khuyết tật trên df và trả về từ điển self.thong_ke."""
        self.thuc_hien(df)
        return self.thong_ke

def _lay_cau_hinh_mac_dinh(cau_hinh=None):
    """Lấy đối tượng CauHinh mặc định nếu không được truyền vào."""
    if cau_hinh is not None:
        return cau_hinh
    try:
        from .cau_hinh import CauHinh

        return CauHinh.tu_tep()
    except Exception:
        return {}

def lam_sach(df, cau_hinh=None):
    """Làm sạch bảng dữ liệu mà không sửa df đầu vào hay ghi tệp."""
    bo_lam_sach = BoLamSachDuLieu(_lay_cau_hinh_mac_dinh(cau_hinh))
    return bo_lam_sach.thuc_hien(df).bang


def thong_ke_lam_sach(truoc, sau=None, cau_hinh=None):
    """Trả về từ điển thống kê 4 nhóm khuyết tật: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa."""
    bo_lam_sach = BoLamSachDuLieu(_lay_cau_hinh_mac_dinh(cau_hinh))
    return bo_lam_sach.thong_ke_thuc_hien(truoc)

