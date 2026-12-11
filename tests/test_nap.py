"""Kiem thu don vi cho  BoNapDuLieu va module nap du lieu"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from pm25_hcm import nap_du_lieu
from pm25_hcm.cau_hinh import CauHinh
from pm25_hcm.lop_co_so import (
    BoNapDuLieu,
    DuLieuRongError,
    LoiGhepBangError,
    LoiNapDuLieuError,
    ThieuCotError,
)
from pm25_hcm.nap import BoHopNhatNguon, BoNapOpenAQ, BoNapThoiTiet


def test_tep_bao_loi_khong_hop_le(tmp_path: Path) -> None:
    """Kiem tra BoNapDuLieu.kiem_tra_tep """
    # Kiem tra tren cac loi sai
    # file khong ton tai
    with pytest.raises(LoiNapDuLieuError):
        BoNapDuLieu.kiem_tra_tep(tmp_path / "khong_ton_tai")  

    # file rong
    tep_rong = tmp_path / "rong.csv"
    tep_rong.write_text("", encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        BoNapDuLieu.kiem_tra_tep(tep_rong,duoi_tep_hop_le=(".csv",))

    # Sai duoi, dinh dang
    tep_sai = tmp_path / "sai.txt"
    tep_sai.write_text("testing", encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        BoNapDuLieu.kiem_tra_tep(tep_sai, duoi_tep_hop_le=(".csv",))


def test_kiem_tra_tep_tra_ve_path_hop_le(tmp_path: Path) -> None:
    """Kiem tra BoNapDuLieu.kiem_tra_tep tra ve dung Path khi tep hop le """
    # Kiem tra khi hop le thi ra ket qua dung chua
    tep_hop_le = tmp_path / "openaq.csv"
    tep_hop_le.write_text("a,b\n c,d\n", encoding="utf-8")

    ket_qua = BoNapDuLieu.kiem_tra_tep(tep_hop_le, duoi_tep_hop_le=(".csv",))
    assert ket_qua == tep_hop_le

# OPENAQ
# dữ liệu mẫu
def _cau_hinh_nap(kieu_cot_doc: dict[str,str] | None = None)-> CauHinh:
    """Tao cau hinh mau de kiem thu"""
    du_lieu={
        "du_an": {
            "mui_gio_dia_phuong":"Asia/Ho_Chi_Minh",
            "seed": 20262
        },
        "duong_dan": {},
        "nap_du_lieu" :{
            "cot_khoa_ghep": "thoi_diem_gio",
            "kieu_cot_doc_openaq": kieu_cot_doc or {"locality": "string"},
            "ma_hoa_csv": "utf-8-sig",
            "cot_bat_buoc_openaq": [
                "location_id",
                "sensor_id",
                "datetime_from_local"
            ],
            "cot_thoi_gian_openaq": "datetime_from_local",
            "cot_thoi_gian_openaq_du_phong": "datetime_from_utc",

            "cot_bat_buoc_thoi_tiet": [
                "time",
                "temperature_2m",
                "relative_humidity_2m",
                "precipitation",
                "wind_speed_10m"
            ]
        },
        "lam_sach": {},
        "phan_tich": {}
    }
    return CauHinh(du_lieu)



def _dong_openaq(**ghi_de: object) -> dict[str, object]:
    """Tao 1 dong OpenAQ mau"""
    dong: dict[str, object] = {
        "location_id": 1, # bat buoc, test dau file
        "sensor_id": 10, # bat buoc
        "datetime_from_local": "2026-09-24T23:15:30+07:00", # bat buoc
        "locality": None, # kieu cot doc
        "datetime_from_utc": "2026-09-24T16:15:30Z", # cot du phong
    }
    dong.update(ghi_de)
    return dong

def _ghi_openaq_csv(
    tep: Path,
    cac_dong: list[dict[str, object]] | None = None,
    bo_cot: str | None = None,
) -> Path:
    """ghi cac dong OpenAQ thanh csv"""
    if cac_dong is None:
        cac_dong = [_dong_openaq()]
    df = pd.DataFrame(cac_dong) if cac_dong else pd.DataFrame(columns=list(_dong_openaq()))
    
    if bo_cot and bo_cot in df.columns:
        df = df.drop(columns=[bo_cot])
    
    df.to_csv(tep, index=False, encoding="utf-8-sig")
    return tep

# df = pd.read_csv(tep, encoding=ma_hoa, dtype=kieu_cot_doc)

# if cot_tg_du_phong in df.columns:
#            chuoi_thoi_gian = chuoi_thoi_gian.fillna(df[cot_tg_du_phong]

#  thoi_gian = pd.to_datetime(chuoi_thoi_gian, utc=True, errors="coerce") 

# df[cot_khoa] = thoi_gian.dt.tz_convert(mui_gio).dt.floor("h") 


def test_bo_nap_openaq_hop_le(tmp_path: Path) -> None:
    """Kiem tra BoNapOpenAQ doc theo kieu cot doc, cot_tg_du_phong, coerce, lam tron h """
    tep = _ghi_openaq_csv(
        tmp_path/ "openaq.csv",
        [
            _dong_openaq(), #dong 0 (2026-09-24T23:15:30+07:00), tz_convert.floor(h)
            _dong_openaq(datetime_from_local=None, locality = "HCM"), # test du phong, kieu_cot_doc,
            _dong_openaq(datetime_from_local="sai", datetime_from_utc="sai"), # coerce dong loi->NaT
        ],
    )
    df = BoNapOpenAQ(tep, _cau_hinh_nap()).nap()
    moc_23h = pd.Timestamp("2026-09-24T23:00:00+07:00")
    assert len(df)==3
    assert str(df["locality"].dtype) =="string"
    assert df["thoi_diem_gio"].iloc[0] == moc_23h
    assert df["thoi_diem_gio"].iloc[1] == moc_23h
    assert pd.isna(df["thoi_diem_gio"].iloc[2])


# kiem_tra_tep đã đảm bảo file tồn tại, byte >0, đuôi hợp lệ
def test_bo_nap_openaq_bao_loi(tmp_path:Path)->None:
    """Kiem tra cac nhanh ngoai le"""
    ch = _cau_hinh_nap()
    # Tạo file edge cho pd.read_csv(tep, encoding=ma_hoa, dtype=kieu_cot_doc)
    tep_trang = tmp_path / "trang.csv"
    tep_trang.write_text("\n \t \t", encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        BoNapOpenAQ(tep_trang, ch).nap()      

    tep_sai_cau_truc = tmp_path / "sai_cau_truc.csv"
    tep_sai_cau_truc.write_text("a,b\n m,n \n c,d,f,g", encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        BoNapOpenAQ(tep_sai_cau_truc, ch).nap()

    tep_sai_kieu_cot = tmp_path / "sai_kieu_cot.csv"
    tep_sai_kieu_cot = _ghi_openaq_csv(
        tep_sai_kieu_cot,
        [
            _dong_openaq(locality=2),
            _dong_openaq(locality="str"),
        ]
    )
    with pytest.raises(LoiNapDuLieuError):
        BoNapOpenAQ(tep_sai_kieu_cot, _cau_hinh_nap(kieu_cot_doc={"locality":"int"})).nap()

    tep_rong = _ghi_openaq_csv(tmp_path / "rong.csv", cac_dong=[])
    with pytest.raises(DuLieuRongError):
        BoNapOpenAQ(tep_rong, ch).nap()
    
    # Từ hợp đồng dữ liệu
    tep_thieu_bat_buoc = _ghi_openaq_csv(
        tmp_path / "cot_bat_buoc.csv",
        [
            _dong_openaq(),
            _dong_openaq(location_id=2, sensor_id=2),
        ],
        bo_cot="sensor_id",
    )
    with pytest.raises(ThieuCotError):
        BoNapOpenAQ(tep_thieu_bat_buoc,ch).nap()
    
    # chuoi_thoi_gian = chuoi_thoi_gian.fillna(df[cot_tg_du_phong])
    # thoi_gian = pd.to_datetime(chuoi_thoi_gian, utc=True, errors="coerce") 
    tep_sai_tg_toan_bo = _ghi_openaq_csv(
        tmp_path / "sai_tg_all.csv",
        [
            _dong_openaq(datetime_from_local = "sai", datetime_from_utc = "sai"),
            _dong_openaq(datetime_from_local = None, datetime_from_utc = "sai"),
            _dong_openaq(datetime_from_local = None, datetime_from_utc = None),

        ],
    )
    with pytest.raises(LoiNapDuLieuError):
        BoNapOpenAQ(tep_sai_tg_toan_bo,ch).nap()

# OPEN METEO - WEATHER
# du lieu mau
def _ghi_thoi_tiet_json(
    tep=Path,
    bo_cot: str | None = None,
    rong: bool = False,
    **ghi_de: list[object],
)-> Path:
    """ghi tep json open meteo"""
    hourly: dict[str,list[object]] ={
        "time": ["2026-09-24T16:00", "2026-09-24T17:00"],
        "temperature_2m": [28.5, 27.8],
        "relative_humidity_2m": [82.0, 86.0],
        "precipitation": [0.0, 3.2],
        "wind_speed_10m": [7.5, 9.0],
    }
    if rong:
        hourly = {h:[] for h in hourly}
    hourly.update(ghi_de)
    if bo_cot:
        hourly.pop(bo_cot, None)
    tep.write_text(json.dumps({"timezone":"GMT", "hourly":hourly}),encoding="utf-8")
    return tep


# tep = self.kiem_tra_tep(self.duong_dan, duoi_tep_hop_le=(".json",))
# du_lieu = json.loads(tep.read_text(encoding='utf-8'))
# df = pd.DataFrame(du_lieu['hourly'])
# thoi_gian = pd.to_datetime(df["time"], utc=True, errors="coerce") 

# df[cot_khoa] = thoi_gian.dt.tz_convert(mui_gio).dt.floor("h")
# df = df.drop(columns=["time"])

def test_bo_nap_thoi_tiet_hop_le(tmp_path: Path)->None:
    """Kiem tra BoNapThoiTiet doc theo lam phang hourly, doi GMT-> mui_gio, bo cot time"""
    tep = _ghi_thoi_tiet_json(tmp_path/"weather.json")
    df = BoNapThoiTiet(tep, _cau_hinh_nap()).nap()

    assert len(df) == 2
    assert isinstance(df, pd.DataFrame)
    assert {
        "thoi_diem_gio",
        "temperature_2m",
        "relative_humidity_2m",
        "precipitation",
        "wind_speed_10m",
    }.issubset(df.columns)
    # 2026-09-24T16:00
    assert df["thoi_diem_gio"].iloc[0] == pd.Timestamp("2026-09-24 23:00:00",tz="Asia/Ho_Chi_Minh") 
    assert "time" not in df.columns

def test_bo_nap_thoi_tiet_bao_loi(tmp_path:Path, caplog: pytest.LogCaptureFixture)->None:
    """kiem tra nhanh ngoai le cua BoNapThoiTiet.nap()"""
    ch = _cau_hinh_nap()

    # thiết cột theo hợp đồng cột bắt buộc
    tep_thieu_bat_buoc = _ghi_thoi_tiet_json(tmp_path/"thieu_bat_buoc.json",bo_cot="temperature_2m")
    with pytest.raises(ThieuCotError):
        BoNapThoiTiet(tep_thieu_bat_buoc,ch).nap()

    # du_lieu = json.loads(tep.read_text(encoding='utf-8'))
    # sai cu phap json
    tep_sai_cau_truc = tmp_path /"sai_cau_truc.json"
    tep_sai_cau_truc.write_text("{sai_json",encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        BoNapThoiTiet(tep_sai_cau_truc,ch).nap()
    

    # df = pd.DataFrame(du_lieu['hourly'])
    # Kiem tra kha nang chuyen thanh df
    # thiếu khối hourly
    tep_thieu_hourly = tmp_path / "thieu_hourly.json"
    tep_thieu_hourly.write_text(json.dumps({"time_zone": "GMT"}),encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        BoNapThoiTiet(tep_thieu_hourly,ch).nap()
    
    # các cột có độ dài không bằng nhau
    tep_lech =_ghi_thoi_tiet_json(tmp_path/"lech.json",temperature_2m=[2.0])
    with pytest.raises(LoiNapDuLieuError):
        BoNapThoiTiet(tep_lech,ch).nap()

    # Giá trị trong hourly là giá trị đơn chứ không phải list
    tep_gia_tri_don = tmp_path / "gia_tri_don.json"
    tep_gia_tri_don.write_text(
        json.dumps({"timezone":"GMT","hourly":{"time": "2026-09-24T16:00", "temperature_2m":28.5}}),
        encoding="utf-8",
    )
    with pytest.raises(LoiNapDuLieuError):
        BoNapThoiTiet(tep_gia_tri_don,ch).nap()
    
    # du lieu trong hourly rong
    tep_hourly_rong =_ghi_thoi_tiet_json(tmp_path / "hourly_rong.json",rong=True)
    with pytest.raises(DuLieuRongError):
        BoNapThoiTiet(tep_hourly_rong,ch).nap()

    # Đảm bảo tệp thời tiết không bị gián đoạn giờ, thiếu giữa 
    tep_gian_doan = _ghi_thoi_tiet_json(
        tmp_path / "gian_doan.json", time=["2026-09-24T16:00", "2026-09-24T19:00"]
    ) 
    # Chỉ cần báo thôi vì còn phải xét độ khớp với openaq thiếu tới đâu mới cần bù đấy
    with caplog.at_level("WARNING"):
        BoNapThoiTiet(tep_gian_doan, ch).nap()
    assert "gian doan" in caplog.text


# HOP NHAT & NAP DU LIEU
# kiem_tra_khoa_duy_nhat(df_tt[cot], cot) 
# df_openaq.merge(df_tt, on=cot, how="left", validate="many_to_one", indicator=True)
# so_khop / so_khong_khop -> drop("_merge")
# _thong_so_ghep
# logger.warning neu khong khop
def test_bo_hop_nhat_nguon_hop_le(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """Kiem tra ghep many-to-one giu nguyen so dong trai, thong_so_ghep va canh bao."""
    ch = _cau_hinh_nap()
    tep_aq = _ghi_openaq_csv(
        tmp_path / "openaq.csv",
        [
            _dong_openaq(location_id=1),  # Cung gio weather -> khop (many-to-one)
            _dong_openaq(location_id=2),  # Dong thu 2 cung gio -> test many-to-one
            _dong_openaq(
                location_id=3,  # Ngay khac weather -> khong khop (sinh NaN + warning)
                datetime_from_local="2026-09-26T10:00:00+07:00",
                datetime_from_utc="2026-09-26T03:00:00Z",
            ),
        ],
    )
    tep_tt = _ghi_thoi_tiet_json(tmp_path / "weather.json")

    bo_ghep = BoHopNhatNguon(ch, BoNapOpenAQ(tep_aq, ch), BoNapThoiTiet(tep_tt, ch))
    with caplog.at_level("WARNING"):  # Bat log tu buoc 4 (if so_khong_khop > 0)
        df = bo_ghep.hop_nhat()

    assert len(df) == 3  
    assert "_merge" not in df.columns  
    assert bo_ghep.thong_so_ghep["so_dong_khop"] == 2 
    assert bo_ghep.thong_so_ghep["so_dong_khong_khop"] == 1  #1 dong 'left_only'
    assert pd.isna(df["temperature_2m"].iloc[2])  # Dong khong khop mang NaN
    assert "khong khop" in caplog.text  # Buoc 4: logger.warning khi so_khong_khop > 0


def test_bo_hop_nhat_nguon_bao_loi(tmp_path: Path) -> None:
    """Kiem tra BoHopNhatNguon chan trung khoa ben phai bang LoiGhepBangError."""
    ch = _cau_hinh_nap()
    tep_aq = _ghi_openaq_csv(tmp_path / "openaq.csv")
    # Tao 2 dong trung gio trong weather.json 
    tep_trung = _ghi_thoi_tiet_json(
        tmp_path / "trung.json", time=["2026-09-24T16:00", "2026-09-24T16:00"]
    )
    bo_ghep = BoHopNhatNguon(ch, BoNapOpenAQ(tep_aq, ch), BoNapThoiTiet(tep_trung, ch))
    with pytest.raises(LoiGhepBangError):
        bo_ghep.hop_nhat()


# not duong_dan.exists()
# is_file()  in(.yaml/.yml) -> CauHinh.tu_tep(duong_dan) + lay_duong_dan(...)
# is_dir() -> CauHinh.tu_tep() + duong_dan / lay_duong_dan(...).name
# else (file khac .yaml/.yml) -> LoiNapDuLieuError

# Chỉ đọc & trả df, không ghi thêm tệp mới

def test_nap_du_lieu_hop_le(tmp_path: Path, monkeypatch: pytest.MonkeyPatch)-> None:
    """Kiem tra nap_du_lieu doc duoc ca thu muc lan YAML va khong ghi tep."""
    raw = tmp_path / "raw"
    raw.mkdir()
    _ghi_openaq_csv(raw / "openaq.csv", [_dong_openaq(), _dong_openaq(location_id=2)])
    _ghi_thoi_tiet_json(raw / "weather.json")

    # Ghi cau_hinh.yaml tro duong dan tuong doi toi raw/
    du_lieu_yaml = _cau_hinh_nap().du_lieu
    du_lieu_yaml["duong_dan"] = {
        "tep_openaq_tho": "raw/openaq.csv",
        "tep_thoi_tiet_tho": "raw/weather.json",
    }
    tep_yaml = tmp_path / "cau_hinh.yaml"
    tep_yaml.write_text(yaml.safe_dump(du_lieu_yaml, sort_keys=False), encoding="utf-8")

    # Doi CWD tam vao tmp_path de YAML tim thay "raw/..." ma khong anh huong test khac
    monkeypatch.chdir(tmp_path)

    tep_truoc = sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*"))

    df_dir = nap_du_lieu(raw)  
    df_yaml = nap_du_lieu(tep_yaml)

    tep_sau = sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*"))
    assert tep_sau == tep_truoc  # khong ghi tệp mới
    assert df_dir.equals(df_yaml)  # Hai nhánh cho cùng DataFrame
    assert len(df_dir) == 2
    assert "temperature_2m" in df_dir.columns


def test_nap_du_lieu_bao_loi(tmp_path: Path) -> None:
    """Kiem tra nap_du_lieu bao LoiNapDuLieuError khi duong dan sai"""
    with pytest.raises(LoiNapDuLieuError):  
        nap_du_lieu(tmp_path / "khong_ton_tai")

    tep_sai = tmp_path / "sai.txt"  
    tep_sai.write_text("abc", encoding="utf-8")
    with pytest.raises(LoiNapDuLieuError):
        nap_du_lieu(tep_sai)
