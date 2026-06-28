from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class DevamsizlikCreate(BaseModel):
    ogrenci_id: int
    ders_id: int
    ogretmen_id: Optional[int] = None
    tarih: date
    durum: str = Field(..., max_length=30)
    aciklama: Optional[str] = None


class DevamsizlikUpdate(BaseModel):
    ogrenci_id: int
    ders_id: int
    ogretmen_id: Optional[int] = None
    tarih: date
    durum: str = Field(..., max_length=30)
    aciklama: Optional[str] = None