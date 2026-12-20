"""Cong cu tai du lieu tho cho du an (mac dinh Kaggle -> fallback Google Drive)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import yaml

# Chen src/ vao sys.path de chay truc tiep "python tai_du_lieu.py" khong can PYTHONPATH.
# Cac dong import pm25_hcm phai dung sau buoc nay nen gan co E402 de bo qua canh bao.
GOC = Path(__file__).resolve().parent
if str(GOC / "src") not in sys.path:
    sys.path.insert(0, str(GOC / "src"))

from pm25_hcm.cau_hinh import CauHinh  # noqa: E402
from pm25_hcm.lop_co_so import LoiDuAnError, LoiTaiDuLieuError  # noqa: E402


def tep_da_san_sang(duong_dan: Path) -> bool:
    """Kiem tra tep da ton tai va khong rong tren o dia.

    Tham so:
        duong_dan: duong dan tep can kiem tra.

    Tra ve:
        True neu tep da ton tai va co kich thuoc lon hon 0 byte.

    Ngoai le:
        Khong phat ngoai le truc tiep.
    """
    # Chi xem la san sang khi dung la tep thuong va co dung luong > 0 byte (tranh tep rong)
    return duong_dan.is_file() and duong_dan.stat().st_size > 0


def tai_tu_kaggle(ma_dataset: str) -> Path:
    """Tai bo du lieu cong khai tu Kaggle bang kagglehub.

    Tham so:
        ma_dataset: ma dataset Kaggle dang 'nguoi_dung/ten_dataset'.

    Tra ve:
        Duong dan thu muc cache chua cac tep da tai tu Kaggle.

    Ngoai le:
        LoiTaiDuLieuError: khi chua dien ma dataset, thieu kagglehub hoac tai loi.
    """
    # 1. Kiem tra ma dataset khong bi bo trong trong cau_hinh.yaml
    if not ma_dataset:
        raise LoiTaiDuLieuError("Chua dien kaggle_dataset trong cau_hinh.yaml")
    # 2. Import dong kagglehub ben trong ham de may chua cai van fallback sang Google Drive
    try:
        import kagglehub
    except ImportError as loi:
        raise LoiTaiDuLieuError("Chua cai dat thu vien kagglehub") from loi

    # 3. Tai bo du lieu public ve thu muc cache cuc bo va xac nhan thu muc ton tai
    try:
        thu_muc = Path(kagglehub.dataset_download(ma_dataset))
    except Exception as loi:
        raise LoiTaiDuLieuError(f"Loi khi tai dataset Kaggle '{ma_dataset}': {loi}") from loi

    if not thu_muc.exists():
        raise LoiTaiDuLieuError(f"Thu muc Kaggle khong ton tai: {thu_muc}")
    return thu_muc


def tai_tu_drive(url: str, dich: Path) -> None:
    """Tai tep du phong tu Google Drive qua HTTP va luu xuong o dia

    Tham so:
        url: duong dan tai truc tiep tren Google Drive
        dich: duong dan tep dich can luu.

    Ngoai le:
        LoiTaiDuLieuError: khi URL trong, Drive tra ve HTML hoac tep rong.
    """
    # 1. Kiem tra URL va mo ket noi HTTP bang urllib.request
    if not url:
        raise LoiTaiDuLieuError(f"Thieu url_drive cho {dich.name} trong cau_hinh.yaml")
    try:
        with urlopen(url, timeout=60) as phan_hoi:
            # 2. Chan bay Google Drive: neu thieu quyen public, Drive tra HTTP 200 kem HTML
            loai_noi_dung = phan_hoi.headers.get("Content-Type", "").lower()
            if "text/html" in loai_noi_dung:
                raise LoiTaiDuLieuError(
                    f"Google Drive tra ve trang HTML cho {dich.name}. Kiem tra quyen cong khai."
                )
            noi_dung = phan_hoi.read()
    except (URLError, OSError) as loi:
        raise LoiTaiDuLieuError(f"Tai '{dich.name}' tu Google Drive that bai: {loi}") from loi
    if not noi_dung:
        raise LoiTaiDuLieuError(f"Noi dung tai tu Google Drive rong: {dich.name}")

    # 3. Tao san thu muc data/raw/ (neu chua co) va ghi toan bo byte xuong dia
    dich.parent.mkdir(parents=True, exist_ok=True)
    dich.write_bytes(noi_dung)


def tai_tu_kho_luu_tru(cau_hinh: CauHinh, tai_lai: bool = False) -> list[Path]:
    """Kiem tra du lieu co san va tai tu Kaggle, tu dong chuyen Google Drive neu loi.

    Tham so:
        cau_hinh: doi tuong CauHinh doc tu cau_hinh.yaml de lay duong dan va nguon tai.
        tai_lai: neu True se tai lai du tep da ton tai.

    Tra ve:
        Danh sach duong dan cac tep du lieu tho trong data/raw/.

    Ngoai le:
        LoiTaiDuLieuError: khi thieu cau hinh hoac ca Kaggle lan Google Drive deu that bai.
    """
    # 1. Doc phan cau hinh nguon tai (Kaggle + Google Drive) tu cau_hinh.yaml
    nguon = cau_hinh.nguon_tai_du_lieu
    if not nguon:
        raise LoiTaiDuLieuError("Thieu muc nguon_tai_du_lieu trong cau_hinh.yaml")

    ma_dataset = str(nguon.get("kaggle_dataset", "")).strip()

    ket_qua: list[Path] = []
    can_tai: list[tuple[str, str, str, Path]] = []

    # 2. Phan loai tep nao da [co-san] (bo qua cho nhanh) va tep nao can tai moi
    for ten_muc in ("openaq_tho", "thoi_tiet_tho"):
        thong_tin = nguon.get(ten_muc)
        if not isinstance(thong_tin, dict):
            raise LoiTaiDuLieuError(f"Thieu muc '{ten_muc}' trong nguon_tai_du_lieu")
        dich = cau_hinh.lay_duong_dan(thong_tin["khoa_duong_dan"])
        ten_tep_kaggle = str(thong_tin.get("ten_tep_kaggle", dich.name))
        url_drive = str(thong_tin.get("url_drive", "")).strip()
        if not tai_lai and tep_da_san_sang(dich):
            print(f"[co-san] {ten_muc}: {dich}")
            ket_qua.append(dich)
        else:
            can_tai.append((ten_muc, ten_tep_kaggle, url_drive, dich))

    # Neu tat ca tep deu da san sang tren dia, thoat som khong can goi mang
    if not can_tai:
        return ket_qua

    # 3. Uu tien tai ca goi du lieu 1 lan tu Kaggle; neu loi thi giu thong bao de fallback Drive
    thu_muc_kaggle: Path | None = None
    loi_kaggle: str | None = None
    try:
        thu_muc_kaggle = tai_tu_kaggle(ma_dataset)
    except LoiTaiDuLieuError as loi:
        loi_kaggle = str(loi)

    # 4. Duyet tung tep can tai: chep tu cache Kaggle truoc, khong co/loi thi tai tu Drive
    for ten_muc, ten_tep_kaggle, url_drive, dich in can_tai:
        da_tai_kaggle = False
        if thu_muc_kaggle is not None:
            # Tim tep o goc cache Kaggle; neu nam trong thu muc con thi quet bang rglob
            tep_nguon = thu_muc_kaggle / ten_tep_kaggle
            if not tep_nguon.is_file():
                tep_nguon = next(thu_muc_kaggle.rglob(ten_tep_kaggle), tep_nguon)
            # Tep hop le (> 0 byte) -> tao data/raw/ neu thieu, chep byte va bat co thanh cong
            if tep_nguon.is_file() and tep_nguon.stat().st_size > 0:
                dich.parent.mkdir(parents=True, exist_ok=True)
                dich.write_bytes(tep_nguon.read_bytes())
                print(f"[kaggle] {ten_muc}: {dich}")
                da_tai_kaggle = True
            # Co cache Kaggle nhung khong tim thay tep tuong ung -> canh bao chuyen Drive
            else:
                print(f"[canh-bao] Khong thay '{ten_tep_kaggle}' trong Kaggle, chuyen Drive.")
        # Buoc 3 tai Kaggle that bai tu dau -> in ly do va chuyen sang Drive
        elif loi_kaggle is not None:
            print(f"[canh-bao] Kaggle khong kha dung ({loi_kaggle}), chuyen Google Drive.")

        # du phong: goi Google Drive (neu Drive loi, LoiTaiDuLieuError noi len main)
        if not da_tai_kaggle:
            tai_tu_drive(url_drive, dich)
            print(f"[drive] {ten_muc}: {dich}")
        ket_qua.append(dich)

    return ket_qua


def xay_dung_bo_phan_tich_tham_so() -> argparse.ArgumentParser:
    """Khoi tao bo phan tich co CLI cho tai_du_lieu.py.

    Tham so:
        Khong co.

    Tra ve:
        Doi tuong argparse.ArgumentParser hoan chinh.

    Ngoai le:
        Khong phat ngoai le truc tiep.
    """
    bo_phan_tich = argparse.ArgumentParser(
        description="Tai du lieu tho cho du an (mac dinh Kaggle -> fallback Google Drive)."
    )
    # Co chon tep cau hinh va co che do tai tu kho luu tru
    bo_phan_tich.add_argument(
        "--cau-hinh",
        type=Path,
        default=Path("cau_hinh.yaml"),
        help="Duong dan toi tep cau_hinh.yaml (mac dinh: cau_hinh.yaml).",
    )
    bo_phan_tich.add_argument(
        "--tai-lai",
        action="store_true",
        help="Ep tai lai du lieu tu kho luu tru du tep da ton tai.",
    )
    # Cap co tuy chon danh rieng cho che do crawl truc tiep tu API
    bo_phan_tich.add_argument(
        "--tu-api",
        action="store_true",
        help="Bat che do crawl truc tiep tu OpenAQ v3, Sensor.Community va Open-Meteo.",
    )
    bo_phan_tich.add_argument(
        "--ghi-de",
        action="store_true",
        help="Cho phep --tu-api ghi de tep snapshot goc (mac dinh tao tep *_api.*).",
    )
    return bo_phan_tich


def main(argv: list[str] | None = None) -> int:
    """Diem vao dong lenh dieu phoi viec tai du lieu tho cho du an.

    Tham so:
        argv: danh sach doi so dong lenh tuy chon (mac dinh doc sys.argv).

    Tra ve:
        Ma thoat 0 neu thanh cong, 1 neu gap loi.

    Ngoai le:
        Khong de lot ngoai le ra ngoai (in thong bao gon ra stderr).
    """
    # 1. Doc tham so dong lenh va nap CauHinh (Fail-Fast ngay khi cau_hinh.yaml sai)
    tham_so = xay_dung_bo_phan_tich_tham_so().parse_args(argv)
    try:
        cau_hinh = CauHinh.tu_tep(tham_so.cau_hinh)
        # 2. Re nhanh: chi nap mo-dun API trong scripts/ khi nguoi dung bat co --tu-api
        if tham_so.tu_api:
            thu_muc_scripts = str(GOC / "scripts")
            if thu_muc_scripts not in sys.path:
                sys.path.insert(0, thu_muc_scripts)
            from tai_du_lieu_api import tai_tat_ca_tu_api

            tai_tat_ca_tu_api(cau_hinh, ghi_de=tham_so.ghi_de)
        else:
            tai_tu_kho_luu_tru(cau_hinh, tai_lai=tham_so.tai_lai)
        return 0
    # 3. Bat gon ngoai le da biet, in ra stderr thay vi de lo traceback
    except (
        LoiDuAnError,
        URLError,
        yaml.YAMLError,
        OSError,
        ValueError,
        KeyError,
    ) as loi:
        print(f"[loi] {loi}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
