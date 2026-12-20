"""Diem vao CLI dieu phoi quy trinh xu ly, phan tich va truc quan hoa du lieu PM2.5."""

from __future__ import annotations

import argparse
import json
import logging
import platform
import sys
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import pandas as pd

from pm25_hcm.bieu_do import BoVeBieuDo
from pm25_hcm.cau_hinh import CauHinh
from pm25_hcm.lam_sach import BoLamSachDuLieu
from pm25_hcm.lop_co_so import LoiDuAnError
from pm25_hcm.nap import BoHopNhatNguon, BoNapOpenAQ, BoNapThoiTiet
from pm25_hcm.phan_tich import BoPhanTichPM25


CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")


def _lam_phang_ket_qua(
    du_lieu: dict[str, object], tien_to: str = ""
) -> dict[str, object]:
    """Ghép tên các khóa lồng nhau khi xuất kết quả phân tích ra JSON."""
    phang: dict[str, object] = {}
    for khoa, gia_tri in du_lieu.items():
        ten = f"{tien_to}_{khoa}" if tien_to else khoa
        if isinstance(gia_tri, dict):
            phang.update(_lam_phang_ket_qua(gia_tri, ten))
        else:
            phang[ten] = gia_tri
    return phang


def thiet_lap_logger(duong_dan_log: Path) -> logging.Logger:
    """Thiet lap logger ghi nhat ky vao tep ket_qua/nhat_ky.log.

    Tham so:
        duong_dan_log: duong dan toi tep log dau ra.

    Tra ve:
        Doi tuong logging.Logger da duoc cau hinh.
    """
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("pm25_hcm")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    dinh_dang = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    bo_ghi_tep = logging.FileHandler(duong_dan_log, encoding="utf-8")
    bo_ghi_tep.setFormatter(dinh_dang)
    logger.addHandler(bo_ghi_tep)
    return logger


def _lay_dict_cau_hinh(cau_hinh: CauHinh) -> dict:
    """Lay tu dien cau hinh tu doi tuong CauHinh.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.

    Tra ve:
        Tu dien chua toan bo tham so cau hinh.
    """
    if hasattr(cau_hinh, "du_lieu"):
        return cau_hinh.du_lieu
    return cau_hinh._du_lieu


def chay_nap(cau_hinh: CauHinh, duong_dan_ra: Path, logger: logging.Logger) -> pd.DataFrame:
    """Chay giai doan nap va hop nhat du lieu tho OpenAQ + Open-Meteo.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        duong_dan_ra: duong dan luu tep du_lieu_hop_nhat.csv.
        logger: doi tuong ghi nhat ky.

    Tra ve:
        DataFrame da hop nhat hai nguon du lieu.
    """
    cfg = _lay_dict_cau_hinh(cau_hinh)
    duong_dan = cfg.get("duong_dan", {})
    openaq_path = Path(duong_dan.get("tep_openaq_tho", "data/raw/hcmc_openaq_raw.csv"))
    thoi_tiet_path = Path(duong_dan.get("tep_thoi_tiet_tho", "data/raw/weather_hcm.json"))

    bo_openaq = BoNapOpenAQ(openaq_path, cau_hinh)
    bo_thoi_tiet = BoNapThoiTiet(thoi_tiet_path, cau_hinh)
    bo_hop_nhat = BoHopNhatNguon(cau_hinh, bo_openaq, bo_thoi_tiet)

    df_hop_nhat = bo_hop_nhat.hop_nhat()
    duong_dan_ra.parent.mkdir(parents=True, exist_ok=True)
    df_hop_nhat.to_csv(duong_dan_ra, index=False, encoding="utf-8-sig")

    logger.info("Giai doan nap: xuat %d dong ra %s", len(df_hop_nhat), duong_dan_ra)
    print("[xong] nap")
    return df_hop_nhat


def chay_lam_sach(
    cau_hinh: CauHinh,
    duong_dan_vao: Path,
    duong_dan_ra: Path,
    logger: logging.Logger,
    df_vao: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Chay giai doan lam sach du lieu va luu tep du_lieu_sach.csv.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        duong_dan_vao: duong dan tep du_lieu_hop_nhat.csv.
        duong_dan_ra: duong dan luu tep du_lieu_sach.csv.
        logger: doi tuong ghi nhat ky.
        df_vao: DataFrame dau vao tuy chon (neu da co san tu buoc nap).

    Tra ve:
        DataFrame da duoc lam sach va tao cot dan xuat.

    Ngoai le:
        FileNotFoundError: khi khong tim thay tep dau vao.
    """
    if df_vao is None:
        if not duong_dan_vao.exists():
            raise FileNotFoundError(f"Khong tim thay tep dau vao: {duong_dan_vao}")
        df_vao = pd.read_csv(duong_dan_vao, encoding="utf-8-sig")

    so_dong_vao = len(df_vao)
    bo_lam_sach = BoLamSachDuLieu(cau_hinh)
    tap_sach = bo_lam_sach.thuc_hien(df_vao)
    df_sach = tap_sach.bang

    duong_dan_ra.parent.mkdir(parents=True, exist_ok=True)
    df_sach.to_csv(duong_dan_ra, index=False, encoding="utf-8-sig")

    # Lưu cùng bảng sạch để bước phan-tich có thể chạy ở lần gọi CLI khác.
    duong_dan_ra.with_suffix(".thong_ke.json").write_text(
        json.dumps({"so_dong_tho": so_dong_vao, "thong_ke_lam_sach": bo_lam_sach.thong_ke}),
        encoding="utf-8",
    )
    so_dong_ra = len(df_sach)
    logger.info(
        "Giai doan lam-sach: vao=%d, ra=%d, loai=%d, thong_ke=%s",
        so_dong_vao,
        so_dong_ra,
        so_dong_vao - so_dong_ra,
        bo_lam_sach.thong_ke,
    )
    print("[xong] lam-sach")
    return df_sach


def chay_phan_tich(
    cau_hinh: CauHinh,
    thu_muc_bang: Path,
    df_sach: pd.DataFrame,
) -> dict[str, object]:
    """Xuất bảng tổng hợp theo mùa và trả về các chỉ số phân tích."""
    thu_muc_bang.mkdir(parents=True, exist_ok=True)

    bo_phan_tich = BoPhanTichPM25(cau_hinh)
    ket_qua_tong_hop = bo_phan_tich.tong_hop(df_sach, ["mua"])
    ket_qua_tong_hop.to_csv(thu_muc_bang / "tong_hop_theo_mua.csv", index=False, encoding="utf-8-sig")

    ket_qua = bo_phan_tich.tra_loi_cau_hoi(df_sach)
    print("[xong] phan-tich")
    return ket_qua


def chay_bieu_do(
    cau_hinh: CauHinh,
    duong_dan_vao: Path,
    thu_muc_hinh: Path,
    logger: logging.Logger,
    df_sach: pd.DataFrame | None = None,
) -> list[Path]:
    """Chay giai doan ve va luu 4 bieu do PNG vao ket_qua/hinh/.

    Tham so:
        cau_hinh: doi tuong CauHinh cua du an.
        duong_dan_vao: duong dan tep du_lieu_sach.csv.
        thu_muc_hinh: thu muc luu cac tep bieu do PNG.
        logger: doi tuong ghi nhat ky.
        df_sach: DataFrame sach tuy chon (neu da co san tu buoc lam sach).

    Tra ve:
        Danh sach duong dan toi cac tep PNG da luu.

    Ngoai le:
        FileNotFoundError: khi khong tim thay tep du lieu sach.
    """
    if df_sach is None:
        if not duong_dan_vao.exists():
            raise FileNotFoundError(f"Khong tim thay tep du lieu sach: {duong_dan_vao}")
        df_sach = pd.read_csv(duong_dan_vao, encoding="utf-8-sig")

    thu_muc_hinh.mkdir(parents=True, exist_ok=True)
    bo_ve = BoVeBieuDo(cau_hinh)
    ds_hinh = bo_ve.ve_tat_ca(df_sach, thu_muc_hinh)

    logger.info("Giai doan bieu-do: da luu %d bieu do vao %s", len(ds_hinh), thu_muc_hinh)
    print("[xong] bieu-do")
    return ds_hinh


def tao_parser() -> argparse.ArgumentParser:
    """Tao bo phan tich tham so dong lenh cho chay.py.

    Tra ve:
        Doi tuong ArgumentParser da khai bao --giai-doan va --cau-hinh.
    """
    parser = argparse.ArgumentParser(
        description="Dieu phoi quy trinh phan tich PM2.5 va thoi tiet TP.HCM."
    )
    parser.add_argument(
        "--giai-doan",
        choices=CAC_GIAI_DOAN,
        default="tat-ca",
        help="Giai doan can chay (mac dinh: tat-ca).",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Ham dieu phoi chinh cua CLI.

    Tham so:
        argv: danh sach doi so dong lenh tuy chon.

    Tra ve:
        Ma thoat 0 neu thanh cong, 1 neu co loi.
    """
    bat_dau = perf_counter()
    parser = tao_parser()
    args = parser.parse_args(argv)
    logger = thiet_lap_logger(Path("ket_qua/nhat_ky.log"))

    try:
        cau_hinh = CauHinh.tu_tep(args.cau_hinh)
        cfg = _lay_dict_cau_hinh(cau_hinh)
        duong_dan = cfg["duong_dan"]
        tep_hop_nhat = Path(duong_dan.get("du_lieu_hop_nhat", "data/interim/du_lieu_hop_nhat.csv"))
        tep_sach = Path(duong_dan.get("tep_du_lieu_sach", "data/processed/du_lieu_sach.csv"))
        thu_muc_bang = Path(duong_dan.get("thu_muc_bang", "ket_qua/bang"))
        thu_muc_hinh = Path(duong_dan.get("thu_muc_hinh", "ket_qua/hinh"))
        tep_tom_tat = Path(duong_dan.get("tep_tom_tat", "ket_qua/tom_tat.json"))

        df_hop_nhat = None
        df_sach = None

        if args.giai_doan in ("nap", "tat-ca"):
            df_hop_nhat = chay_nap(cau_hinh, tep_hop_nhat, logger)

        if args.giai_doan in ("lam-sach", "tat-ca"):
            df_sach = chay_lam_sach(cau_hinh, tep_hop_nhat, tep_sach, logger, df_vao=df_hop_nhat)

        ket_qua = None
        hinh = []
        if args.giai_doan in ("phan-tich", "tat-ca"):
            if df_sach is None:
                df_sach = pd.read_csv(tep_sach, encoding="utf-8-sig")
            ket_qua = chay_phan_tich(cau_hinh, thu_muc_bang, df_sach)

        if args.giai_doan in ("bieu-do", "tat-ca"):
            hinh = chay_bieu_do(cau_hinh, tep_sach, thu_muc_hinh, logger, df_sach=df_sach)

        if ket_qua is not None:
            tep_thong_ke = tep_sach.with_suffix(".thong_ke.json")
            thong_ke = {}
            if tep_thong_ke.exists():
                thong_ke = json.loads(tep_thong_ke.read_text(encoding="utf-8"))
            du_an = cfg["du_an"]
            tom_tat = {
                "nhom": du_an.get("nhom", du_an.get("ten")),
                "thanh_vien": du_an.get("thanh_vien", []),
                "cau_hoi": du_an.get("cau_hoi"),
                "nguon_du_lieu": [
                    {"ten": "OpenAQ v3", "loai": "CSV",
                     "duong_dan": duong_dan.get("tep_openaq_tho", "data/raw/hcmc_openaq_raw.csv")},
                    {"ten": "Open-Meteo Archive", "loai": "JSON",
                     "duong_dan": duong_dan.get("tep_thoi_tiet_tho", "data/raw/weather_hcm.json")},
                ],
                "so_dong_tho": thong_ke.get("so_dong_tho"),
                "so_dong_sach": len(df_sach),
                "thong_ke_lam_sach": thong_ke.get("thong_ke_lam_sach"),
                "ket_qua": _lam_phang_ket_qua(ket_qua),
                "hinh": [str(tep) for tep in hinh],
                "bang": [str(thu_muc_bang / "tong_hop_theo_mua.csv")],
                "seed": du_an["seed"],
                "phien_ban_python": platform.python_version(),
                "thoi_gian_chay_giay": round(perf_counter() - bat_dau, 3),
            }
            tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)
            tep_tom_tat.write_text(
                json.dumps(tom_tat, ensure_ascii=False, indent=2, allow_nan=False),
                encoding="utf-8",
            )
            logger.info("Đã xuất báo cáo %s", tep_tom_tat)

        return 0
    except (LoiDuAnError, FileNotFoundError, ValueError, KeyError) as loi:
        logger.error("Loi thuc thi: %s", loi)
        print(f"[loi] {loi}", file=sys.stderr)
        return 1
    except Exception as loi:
        logger.error("Loi khong mong doi: %s", loi)
        print(f"[loi] Da xay ra loi: {loi}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
