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
from .lop_co_so import ThieuCotError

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
    def loai_bo_cot_thua(df, ds_cot_thua):
        """ Loại bỏ các cột thừa """
        pass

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
        
    def tao_cot_dan_xuat(self, df):
        """ Tạo các cột dẫn xuất nam, thang, gio, mua, vuot_who, co_mua, muc_mua"""
        pass

    def thuc_hien(self, df):
        """ Thực hiện làm sach dữ liệu: xử lý thiếu, gộp trùng giờ, lọc kiểu/ngưỡng sai, chuẩn hoá danh mục, tạo cột dẫn xuất"""
        # raise DuLieuRongError
        # ThieuCotError
        pass

    def thong_ke_thuc_hien(self, df):
        """ Thống kê số liệu trong self._thong_ke"""
        pass

def lam_sach(df):
    pass

def thong_ke_lam_sach(df):
    pass

data = {
    "Tên": ["An", "Bình", "Chi"],
    "Tuổi": [20, 25, 22],
    "Điểm": [8.5, 7.0, 9.0],
    "Temp": [1, 2, 3]
}
df = pd.DataFrame(data)
tap_du_lieu_sach_cua_duc = TapDuLieuSach(df)
print(tap_du_lieu_sach_cua_duc)
print(tap_du_lieu_sach_cua_duc.bang)
print(len(tap_du_lieu_sach_cua_duc))
print(tap_du_lieu_sach_cua_duc["Tên"])
print(tap_du_lieu_sach_cua_duc[1])
print(tap_du_lieu_sach_cua_duc == tap_du_lieu_sach_cua_duc)

new_row = {
    "Tên": ["Dũng"],
    "Tuổi": [24],
    "Điểm": [9.5],
    "Temp": [4]
}
new_df = pd.DataFrame(new_row)
df_concated = pd.concat([df, new_df], ignore_index = True)
tap_du_lieu_sach_cua_duc_moi = TapDuLieuSach(df_concated)
print(tap_du_lieu_sach_cua_duc == tap_du_lieu_sach_cua_duc_moi)
