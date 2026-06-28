from typing import Optional

from pydantic import BaseModel, Field


class DersCreate(BaseModel):
    ders_kodu: str = Field(..., max_length=30)
    ders_adi: str = Field(..., max_length=100)
    ogretmen_id: Optional[int] = None
    aciklama: Optional[str] = None
    aktif_mi: bool = True


class DersUpdate(BaseModel):
    ders_kodu: str = Field(..., max_length=30)
    ders_adi: str = Field(..., max_length=100)
    ogretmen_id: Optional[int] = None
    aciklama: Optional[str] = None
    aktif_mi: bool = True