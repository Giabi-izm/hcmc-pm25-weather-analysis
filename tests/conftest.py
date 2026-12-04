"""Them thu muc src/ vao sys.path de chay truc tiep pytest -q."""

  
from __future__ import annotations

import sys
from pathlib import Path

THU_MUC_SRC = Path(__file__).resolve().parent.parent / "src"

if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0,str(THU_MUC_SRC))
    