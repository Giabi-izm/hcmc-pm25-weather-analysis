from os import stat
import pandas as pd
from pandas.api.types import (
    is_numeric_dtype,
    is_string_dtype,
    is_datetime64_any_dtype,
    is_bool_dtype
)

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
            "Gia_tri_thieu" : 0,
            "Ban_ghi_trung" : 0,
            "Kieu_sai" : 0,
            "Danh_muc_chuan_hoa" : 0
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
    def dem_so_gia_tri_thieu(df):
        """ Đếm số giá trị thiếu trong dataframe"""
        return df.isna().sum().sum()

    @staticmethod
    def xu_ly_gia_tri_thieu(df):
        """ Xoá dòng có giá trị thiếu nếu len(df) > 10000, cột datatime bị thiếu, ngược lại điền giá trị mode nếu cột có kiểu chữ và mean nếu cột có kiểu số"""
        if len(df) > 10000:
            return df.dropna()
        for cot in df.columns:
            if is_numeric_dtype(df[cot]):
                df[cot] = df[cot].fillna(df[cot].mean())
            elif is_string_dtype(df[cot]) or is_bool_dtype(df[cot]):
                df[cot] = df[cot].fillna(df[cot.mode()[0]])
            else:
                df = df.dropna(subset = [cot])
        return df
    
    @staticmethod
    def dem_so_ban_ghi_trung(df):
        """ Đếm số bản ghi trùng giờ"""
        return df["thoi_diem_gio"].duplicated().sum()

    @staticmethod
    def gop_ban_ghi_trung(df):
        """ Giữ lại bản ghi index thấp hơn trong số các bản ghi trùng"""
        df = df.drop_duplicates(subset = ["thoi_diem_gio"], keep = "first")
        return df

    @staticmethod
    def dem_kieu_sai(df, tu_dien):
        """ Đếm số cột có kiểu dữ liệu sai"""
        pass

    @staticmethod
    def xu_ly_kieu_sai(df, tu_dien):
        """ Chuyển đổi kiểu dữ liệu của cột sai về đúng"""
        pass
    
    @staticmethod
    def dem_nguong_sai(df, tu_dien):
        """ Đếm số cột có ngưỡng số liệu sai"""
        pass

    @staticmethod
    def xu_ly_nguong_sai(df, tu_dien):
        """ Xử lý các cột có giá trị sai ngưỡng cho phép"""
        pass

    @staticmethod
    def dem_so_danh_muc_can_chuan_hoa(df, tu_dien):
        """ Đếm số danh mục cần chuẩn hoá"""
        pass

    @staticmethod
    def chuan_hoa_danh_muc(df, tu_dien):
        """ Chuẩn hoá danh mục"""
        pass

    def tao_cot_dan_xuat(self, df):
        """ Tạo các cột dẫn xuất nam, thang, gio, mua, vuot_who, co_mua, muc_mua"""
        pass

    def thuc_hien(self, df, tu_dien_kieu_du_lieu, tu_dien_nguong, tu_dien_danh_muc):
        """ Thực hiện làm sach dữ liệu: xử lý thiếu, gộp trùng giờ, lọc kiểu/ngưỡng sai, chuẩn hoá danh mục, tạo cột dẫn xuất"""
        pass
    def thong_ke_thuc_hien(self):
        """ Thống kê số liệu trong self._thong_ke"""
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
