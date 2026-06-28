from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, field_validator, ConfigDict


class OgretmenBase(BaseModel):
    model_config = ConfigDict(extra="ignore")

    ad: str = Field(..., max_length=50)
    soyad: str = Field(..., max_length=50)
    tc_no: Optional[str] = Field(default=None, max_length=11)
    telefon: Optional[str] = Field(default=None, max_length=20)
    email: Optional[str] = Field(default=None, max_length=100)
    brans: Optional[str] = Field(default=None, max_length=100)
    ise_baslama_tarihi: Optional[date] = None
    durum: str = Field(default="Aktif", max_length=20)

    @field_validator(
        "tc_no",
        "telefon",
        "email",
        "brans",
        mode="before"
    )
    @classmethod
    def bos_stringleri_none_yap(cls, value):
        if value == "":
            return None

        return value

    @field_validator("ise_baslama_tarihi", mode="before")
    @classmethod
    def bos_tarihleri_none_yap(cls, value):
        if value == "":
            return None

        return value


class OgretmenCreate(OgretmenBase):
    pass


class OgretmenUpdate(OgretmenBase):
    pass