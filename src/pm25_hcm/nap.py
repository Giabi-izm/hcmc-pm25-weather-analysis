"""Bo nap du lieu tho tu nguon OpenAQ."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from pm25_hcm.cau_hinh import CauHinh
from pm25_hcm.lop_co_so import (
    BoNapDuLieu,
    DuLieuRongError,
    LoiGhepBangError,
    LoiNapDuLieuError,
    ThieuCotError,
)

# Đặt làm biến toàn cục và lưu tên để khi xem log biết được log phát từ file nào
logger = logging.getLogger(__name__)

class BoNapOpenAQ(BoNapDuLieu):
    """Bo nap du lieu chat luong khong khi tho tu tep CSV OpenAQ
    
    Tham so:
        duong_dan: duong dan toi tep CSV OpenAQ dau vao
        cau_hinh: doi tuong CauHinh chua quy tac doc CSV, cot bat buoc va mui gio
    """
    def __init__(self, duong_dan: str | Path, cau_hinh: CauHinh) -> None:
        """Khoi tao bo nap OpenAQ gan voi tep csv nguon va cau hinh du an.

        Tham so:
            duong_dan: duong dan tuong doi toi tep csv OpenAQ
            cau_hinh: doi tuong CauHinh da duoc xac thuc
        """
        super().__init__(duong_dan=duong_dan, ten_nguon="openaq")
        self._cau_hinh = cau_hinh    # để lấy cấu hình nap du lieu OpenAQ
    


    def nap(self) -> pd.DataFrame:
        """Doc csv OpenAQ va bo sung cot khoa cot_thoi_gian_openaq du phong

        Tra ve:
            Bang DataFrame giu nguyen so dong tho, co them cot khoa ghep

        Ngoai le:
            LoiNapDuLieuError: khi tep khong hop le, loi doc csv hoac thoi gian loi
            DuLieuRongError: khi tep csv chi co tieu de, khong co ban ghi
            ThieuCotError: khi bang thieu cot trong cot_bat_buoc_openaq
        """
        tep = self.kiem_tra_tep(self.duong_dan, duoi_tep_hop_le=(".csv",))
        cau_hinh_nap = self._cau_hinh.nap_du_lieu
        ma_hoa = str(cau_hinh_nap.get("ma_hoa_csv", "utf-8-sig"))
        kieu_cot_doc = cau_hinh_nap.get("kieu_cot_doc_openaq") or None

        try:
            df = pd.read_csv(tep, encoding=ma_hoa, dtype=kieu_cot_doc)
        except (
            OSError,                    # Bị khóa, bị xóa đang lúc đọc
            pd.errors.EmptyDataError,   # Tệp toàn chuỗi trắng (/t /n)
            pd.errors.ParserError,      # Cấu trúc csv hỏng
            TypeError,                  # Kiểu dữ liệu kieu_cot_doc bị sai
            ValueError,                 # Không thể ép theo kieu_cot_doc
        ) as e:
            raise LoiNapDuLieuError(f"Khong the doc tep CSV OpenAQ '{tep}': {e}") from e

        # Kiểm tra tệp rỗng
        if df.empty:
            raise DuLieuRongError(f"Bang OpenAQ tai '{tep}' rong")

        # Đảm bảo đủ các cột bắt buộc
        cot_bat_buoc = list(cau_hinh_nap.get("cot_bat_buoc_openaq", []))
        cot_thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"bang OpenAq tai '{tep}' thieu cot bat buoc: {','.join(cot_thieu)}"
            )
        
        # Vì có 2 cột cùng ý nghĩa (datetime from local, datetime from utc có giá trị giống nhau)
        # Dùng cột datetime from utc làm bản dự phòng
        cot_thoi_gian = str(cau_hinh_nap.get("cot_thoi_gian_openaq", "datetime_from_local"))
        cot_tg_du_phong = str(cau_hinh_nap.get("cot_thoi_gian_openaq_du_phong","datetime_from_utc"))
        chuoi_thoi_gian = df[cot_thoi_gian].copy()
        if cot_tg_du_phong in df.columns:
            chuoi_thoi_gian = chuoi_thoi_gian.fillna(df[cot_tg_du_phong])

        # Ép kiểu thời gian về chuẩn utc để ghép với Open-Meteo
        thoi_gian = pd.to_datetime(chuoi_thoi_gian,format="ISO8601", utc=True, errors="coerce") 
        # 'coerce' để ô lỗi thành NaT thay vì crash
        
        # neu 100% cot thoi gian bi NaT thi se khong ghep dc nen can bao loi (tam an)
        if thoi_gian.isna().all():
            raise LoiNapDuLieuError(f"Toan bo cot '{cot_thoi_gian}' tai '{tep}' khong hop le")
        
        cot_khoa = self._cau_hinh.cot_khoa_ghep
        mui_gio = self._cau_hinh.mui_gio_dia_phuong

        df[cot_khoa] = thoi_gian.dt.tz_convert(mui_gio).dt.floor("h") 
        # quy ve mui_gio va lam tron theo gio

        # ghi lai ket qua nap qua log
        logger.info("Da nap OpenAQ: %d dong, %d cot tu tep '%s'",df.shape[0],df.shape[1],tep)

        return df



class BoNapThoiTiet(BoNapDuLieu):
    """Bo nap va lam phang du lieu khi tuong theo gio tu tep Json Open-Meteo.

    Tham so:
        duong_dan: duong dan toi tep json
        cau_hinh: doi tuong CauHinh (cot_bat_buoc, cot_khoa, mui_gio)
    """

    def __init__(self,duong_dan: str|Path, cau_hinh: CauHinh)-> None:
        """Khoi tao bo nap thoi tiet gan voi tep json, va cau hinh du an
        
        Tham so:
            duong_dan: duong dan tuong doi toi tep json
            cau_hinh: doi tuong CauHinh da duoc xac thuc
        
        """
        super().__init__(duong_dan=duong_dan,ten_nguon="thoi_tiet")
        self._cau_hinh = cau_hinh

    def nap(self) -> pd.DataFrame:
        """Doc json tu Open-Meteo, lam phang 'hourly' va quy doi thoi gian theo cau hinh
        
        Tra ve:
            Bang DataFram cac cot khi tuong theo gio, da bo cot 'time'
            va thay bang mui_gio tu cau hinh
        
        Ngoai le:
            LoiNapDuLieuError: khi tep khong hop le, loi cu phap Json,
                                thieu khoi 'hourly', lech do dai 2 khoi nap,
                                cot 'time' chua gia tri khong hop le
            DuLieuRongError: khi khoi 'hourly' khong chua ban ghi
            ThieuCotError: khi thieu cot trong cot bat_buoc_thoi_tiet
        """
        tep = self.kiem_tra_tep(self.duong_dan, duoi_tep_hop_le=(".json",))

        try:
            du_lieu = json.loads(tep.read_text(encoding='utf-8'))
        except (
            OSError,
            UnicodeDecodeError,
            json.JSONDecodeError,
        ) as e:
            raise LoiNapDuLieuError( f" Khong the doc tep JSON thoi tiet '{tep}': {e} ") from e

        # kiem tra du lieu tho co cot hourly dung dinh dang khong
        if not isinstance(du_lieu, dict) or not isinstance(du_lieu.get('hourly'),dict):
            raise LoiNapDuLieuError(f"Tep JSON '{tep}' thieu khoi 'hourly' hop le")
        
        # kiem tra chuyen sang dang pd dataframe co thanh cong khong
        try:
            df = pd.DataFrame(du_lieu['hourly'])
        except ValueError as e:
            raise LoiNapDuLieuError(
                f" Cac mang trong 'hourly' tai '{tep}' khong khop do dai: {e}"
            ) from e

        if df.empty:
            raise DuLieuRongError(f"Bang thoi tiet tai '{tep}' rong")


        # dam bao du cot bat buoc
        cot_bat_buoc = list(self._cau_hinh.nap_du_lieu.get("cot_bat_buoc_thoi_tiet",[]))
        cot_thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"bang thoi tiet tai '{tep}' thieu cot bat buoc: {','.join(cot_thieu)}"
        )

        # ep kieu thoi gian quy ve cung mot moc la dau gio (khi bi le gio) de khop voi Open-Meteo
        thoi_gian = pd.to_datetime(df["time"], format="ISO8601", utc=True, errors="coerce") 
        # de giu NaT de dem gia_tri_thieu
        
        cot_khoa = self._cau_hinh.cot_khoa_ghep
        mui_gio = self._cau_hinh.mui_gio_dia_phuong
        df[cot_khoa] = thoi_gian.dt.tz_convert(mui_gio).dt.floor("h")
        # drop cot 'time' de khop voi OpenAQ chi can gop ben phai 4 cot khi tuong
        df = df.drop(columns=["time"])
        
        # kiểm tra và báo số gián đoạn để đảm bảo mượt và khi cần crawl thêm
        buoc_nhay = df[cot_khoa].sort_values().diff().dropna()
        so_gian_doan = int((buoc_nhay > pd.Timedelta(hours=1)).sum())
        if so_gian_doan > 0:
            logger.warning(
                "Du lieu thoi tiet tai '%s' co %d khoang gian doan (> 1 gio).",
                tep,
                so_gian_doan,
            )

        logger.info(
            "Da nap thoi tiet OpenMeteo: %d dong, %d cot tu tep '%s'",
            df.shape[0],df.shape[1],tep
        )

        return df

class BoHopNhatNguon:
    """Hop nhat hai nguon du lieu OpenAQ va OpenMeteo theo khoa gio
    Tham so:
        cau_hinh: doi tuong cau hinh chua ten cot khoa
        bo_nap_openaq: bo nap du lieu OpenAQ (bang trai)
        bo_nap_thoi_tiet: bo nap du lieu thoi tiet - OpenMeteo (bang phai)
    """
    def __init__(
        self,
        cau_hinh: CauHinh,
        bo_nap_openaq: BoNapOpenAQ,
        bo_nap_thoi_tiet: BoNapThoiTiet,
    )->None:
        """Khoi tao bo hop nhat nguon gom cau hinh va hai bo nap
        Tham so:
            cau_hinh: doi tuong cau hinh chua ten cot khoa
            bo_nap_openaq: bo nap du lieu OpenAQ (bang trai)
            bo_nap_thoi_tiet: bo nap du lieu thoi tiet - OpenMeteo (bang phai)
        """
        self._cau_hinh = cau_hinh
        self._bo_nap_openaq = bo_nap_openaq
        self._bo_nap_thoi_tiet = bo_nap_thoi_tiet
        self._thong_so_ghep: dict[str, int | float] = {}

    @property
    def thong_so_ghep(self)->dict[str, int | float]:
        """Thong so ket qua hop nhat, gom:
            so_dong_trai, so dong phai, ket qua ghep theo ty le cua lan ghep gan nhat
        
        Tra ve: Danh sach cac thong so ghep tu luot truoc
        """
        return dict(self._thong_so_ghep)

    @staticmethod
    def kiem_tra_khoa_duy_nhat(cot_khoa: pd.Series, ten_khoa: str)->None:
        """Kiem tra duy nhat khoa ben phai de dam bao moi hop nhat many_to_one 
        
        Ngoai le:
            LoiGhepBangError: khi khoa ben phai khong duy nhat  
        """
        khoa = cot_khoa.to_numpy(copy=True)
        so_duy_nhat = np.unique(khoa).size
        so_tong = len(khoa)
        if so_duy_nhat < so_tong:
            raise LoiGhepBangError(
                f"Cot '{ten_khoa}' khong duy nhat, co {so_tong-so_duy_nhat} khoa trung"
            )

    def hop_nhat(self)-> pd.DataFrame:
        """Nap du lieu tu 2 nguon OpenAQ va OpenMeteo, hop nhat theo khoa thoi gian
        Tra ve:
            Bang du lieu thoi gian da hop nhat, da loc cot 'time' va thay bang mui_gio
        Ngoai le:
            LoiGhepBangError: khi ket qua ghep khong giu nguyen openAQ
        """
        df_openaq = self._bo_nap_openaq.nap()
        df_thoi_tiet = self._bo_nap_thoi_tiet.nap()
        cot_khoa_ghep = self._cau_hinh.cot_khoa_ghep

        # Kiem tra cột khóa ghép ở cả 2 bảng có tồn tại không
        if cot_khoa_ghep not in df_openaq.columns:
            raise ThieuCotError(f"Cot '{cot_khoa_ghep}' khong ton tai trong df_openaq")
        if cot_khoa_ghep not in df_thoi_tiet.columns:
            raise ThieuCotError(f"Cot '{cot_khoa_ghep}' khong ton tai trong df_thoi_tiet")

        # Chỉ cần kiểm tra bảng thời tiết vì nó nằm ở phía mối one trong many_to_one
        self.kiem_tra_khoa_duy_nhat(df_thoi_tiet[cot_khoa_ghep], cot_khoa_ghep)

        # Ghep hai bang theo khoa thoi gian
        df_ghep = df_openaq.merge(df_thoi_tiet,
            on=cot_khoa_ghep,
            how="left",
            validate="many_to_one",
            indicator=True
        )
        so_khop = int((df_ghep['_merge']=='both').sum())
        so_khong_khop = len(df_ghep) - so_khop
        
        if len(df_ghep) != len(df_openaq):
            raise LoiGhepBangError("Ket qua ghep khong giu nguyen OpenAQ")

        df_ghep = df_ghep.drop(columns=['_merge'])
        ty_le_khop = so_khop/ len(df_openaq)
        self._thong_so_ghep = {
            "so_dong_trai": len(df_openaq),
            "so_dong_phai": len(df_thoi_tiet),
            "so_dong_ghep": len(df_ghep),
            "so_dong_khop": so_khop,
            "so_dong_khong_khop": so_khong_khop,
            "ty_le_khop": ty_le_khop
        }

        logger.info(
            f"OpenAQ ({len(df_openaq)}) va Open Meteo ({len(df_thoi_tiet)})"\
            f"hop nhat THANH CONG voi {so_khop} dong khop ({ty_le_khop:1.2%})"
        )
        if so_khong_khop > 0:
            logger.warning(
                f"Du lieu thoi tiet tai {self._bo_nap_thoi_tiet.duong_dan}" \
                f" co {so_khong_khop} khoang thoi gian khong khop voi OpenAQ."
            )
        return df_ghep
    
    def __repr__(self) -> str:
        """Tra ve chuoi mo ta ngan ve BoHopNhatNguon"""
        return f"{type(self).__name__}("\
            f"trai={self._bo_nap_openaq!r},"\
            f"phai={self._bo_nap_thoi_tiet!r}"\
            f",thong_so_ghep={self._thong_so_ghep})"

def nap_du_lieu(duong_dan: str|Path)->pd.DataFrame:
    """Nap du lieu theo duong dan tu file yaml chua OpenAQ va OpenMeteo
    Tham so:
        duong_dan: duong dan toi file yaml 
                hoac thu muc chua 2 tep du lieu tho
    Ngoai le:
        LoiNapDuLieuError: Sai duong dan, khong la thu muc, khong la tep yaml
    """
    duong_dan = Path(duong_dan)
    if not duong_dan.exists():
        raise LoiNapDuLieuError(f"Duong dan {duong_dan} khong ton tai")
    if duong_dan.is_file() and duong_dan.suffix.lower() in ('.yaml','.yml'):
        cau_hinh = CauHinh.tu_tep(duong_dan)
        duong_dan_openaq = cau_hinh.lay_duong_dan("tep_openaq_tho")
        duong_dan_thoi_tiet = cau_hinh.lay_duong_dan("tep_thoi_tiet_tho")
    elif duong_dan.is_dir():
        cau_hinh = CauHinh.tu_tep()
        duong_dan_openaq = duong_dan / cau_hinh.lay_duong_dan("tep_openaq_tho").name
        duong_dan_thoi_tiet = duong_dan / cau_hinh.lay_duong_dan("tep_thoi_tiet_tho").name
    else:
        raise LoiNapDuLieuError("Duong dan phai la thu muc hoac tep YAML")

    bo_nap_oaq = BoNapOpenAQ(duong_dan_openaq,cau_hinh)
    bo_nap_tt = BoNapThoiTiet(duong_dan_thoi_tiet,cau_hinh)
    bo_hop_nhat = BoHopNhatNguon(cau_hinh,bo_nap_oaq,bo_nap_tt)
    df_ghep = bo_hop_nhat.hop_nhat()
    return df_ghep



# if __name__ == "__main__":
#         cau_hinh = CauHinh.tu_tep()
# #     # bo_nap = BoNapOpenAQ(cau_hinh.lay_duong_dan("tep_openaq_tho"), cau_hinh)
# #     # df_openaq = bo_nap.nap()
# #     # print(df_openaq.shape)
# #     # print(df_openaq[["location_id", "parameter_name", "value", "thoi_diem_gio"]].head())
# #     bo_nap_tt = BoNapThoiTiet(cau_hinh.lay_duong_dan("tep_thoi_tiet_tho"), cau_hinh)
# #     df_thoi_tiet = bo_nap_tt.nap()
# #     print(df_thoi_tiet.shape)
# #     print(df_thoi_tiet.head())
#         bo_nap_oaq = BoNapOpenAQ(cau_hinh.lay_duong_dan("tep_openaq_tho"),cau_hinh)
#         bo_nap_tt = BoNapThoiTiet(cau_hinh.lay_duong_dan("tep_thoi_tiet_tho"),cau_hinh)
#         bo_hop_nhat = BoHopNhatNguon(cau_hinh,bo_nap_oaq,bo_nap_tt)
#         df_ghep = bo_hop_nhat.hop_nhat()
#         print(df_ghep.shape)
#         print(df_ghep.tail())
    