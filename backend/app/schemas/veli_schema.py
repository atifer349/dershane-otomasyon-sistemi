from typing import Optional

from pydantic import BaseModel, Field, field_validator, ConfigDict


class VeliBase(BaseModel):
    model_config = ConfigDict(extra="ignore")

    ad: str = Field(..., max_length=50)
    soyad: str = Field(..., max_length=50)
    tc_no: Optional[str] = Field(default=None, max_length=11)
    telefon: str = Field(..., max_length=20)
    email: str = Field(..., max_length=100)
    adres: Optional[str] = None

    @field_validator(
        "tc_no",
        "telefon",
        "email",
        "adres",
        mode="before"
    )
    @classmethod
    def bos_stringleri_none_yap(cls, value):
        if value == "":
            return None

        return value


class VeliCreate(VeliBase):
    pass


class VeliUpdate(VeliBase):
    pass