from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class DuyuruCreate(BaseModel):
    baslik: str = Field(..., max_length=150)
    icerik: str
    hedef_rol_ids: list[int] = []
    yayin_tarihi: Optional[date] = None
    aktif_mi: bool = True


class DuyuruUpdate(BaseModel):
    baslik: str = Field(..., max_length=150)
    icerik: str
    hedef_rol_ids: list[int] = []
    yayin_tarihi: Optional[date] = None
    aktif_mi: bool = True