from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class OdemeCreate(BaseModel):
    ogrenci_id: int
    veli_id: Optional[int] = None
    miktar: Decimal = Field(..., gt=0)
    odeme_tarihi: Optional[date] = None
    son_tarih: Optional[date] = None
    durum: str = Field(default="Bekliyor", max_length=30)
    odeme_tipi: str = Field(default="Nakit", max_length=50)
    aciklama: Optional[str] = None


class OdemeUpdate(BaseModel):
    ogrenci_id: int
    veli_id: Optional[int] = None
    miktar: Decimal = Field(..., gt=0)
    odeme_tarihi: Optional[date] = None
    son_tarih: Optional[date] = None
    durum: str = Field(default="Bekliyor", max_length=30)
    odeme_tipi: str = Field(default="Nakit", max_length=50)
    aciklama: Optional[str] = None