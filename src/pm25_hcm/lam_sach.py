import pandas as pd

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
