"""Kiểm tra cấu hình truyền qua dòng lệnh."""

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import yaml


def test_phan_tich_dung_cau_hinh_tuy_chinh(tmp_path: Path) -> None:
    """Bảng CSV và JSON cùng dùng cột và ngưỡng được chọn qua --cau-hinh."""
    goc = Path(__file__).resolve().parents[1]
    cfg = yaml.safe_load((goc / "cau_hinh.yaml").read_text(encoding="utf-8"))
    cfg["lam_sach"]["tham_so_muc_tieu"] = "bui_min"
    cfg["phan_tich"]["nguong_who_pm25"] = 25
    cfg["duong_dan"].update(
        tep_du_lieu_sach="mau.csv", thu_muc_bang="bang", tep_tom_tat="tom_tat.json"
    )
    (tmp_path / "rieng.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    df = pd.DataFrame({
        "thoi_diem_gio": pd.date_range("2025-01-01", periods=24, freq="h", tz="Asia/Ho_Chi_Minh"),
        "location_id": 1, "mua": "mua_kho", "bui_min": 20, "pm25": 40,
        "co_mua": False, "muc_mua": "khong_mua", "precipitation": 0,
        "temperature_2m": 30, "relative_humidity_2m": 70, "wind_speed_10m": 2,
    })
    df.to_csv(tmp_path / "mau.csv", index=False)
    subprocess.run(
        [sys.executable, str(goc / "chay.py"), "--giai-doan", "phan-tich",
         "--cau-hinh", "rieng.yaml"],
        cwd=tmp_path, check=True,
    )
    bang = pd.read_csv(tmp_path / "bang/tong_hop_theo_mua.csv")
    tom_tat = json.loads((tmp_path / "tom_tat.json").read_text(encoding="utf-8"))
    ket_qua = tom_tat["ket_qua"]
    assert bang.loc[0, "trung_binh"] == ket_qua["trung_vi_chung"] == 20
    assert ket_qua["who_24h"]["nguong_ug_m3"] == 25
    assert ket_qua["who_24h"]["ty_le_ngay_tram_tren_nguong_pct"] == 0
