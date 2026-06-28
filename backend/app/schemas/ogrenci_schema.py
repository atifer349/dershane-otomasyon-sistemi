from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, field_validator, ConfigDict


class OgrenciBase(BaseModel):
    """
    Öğrenci ekleme ve güncelleme işlemlerinde kullanılan ortak model.

    Bu model:
    - Öğrenci temel bilgilerini alır.
    - Öğrenci email bilgisini alır.
    - Veli bilgilerini alır.
    - Boş string gelen alanları None değerine çevirir.
    - Tarih alanlarında boş string gelirse hata oluşmasını engeller.
    """

    model_config = ConfigDict(extra="ignore")

    # Öğrenci temel bilgileri
    ogrenci_no: str = Field(..., max_length=30)
    ad: str = Field(..., max_length=50)
    soyad: str = Field(..., max_length=50)

    tc_no: Optional[str] = Field(default=None, max_length=11)
    dogum_tarihi: Optional[date] = None
    telefon: Optional[str] = Field(default=None, max_length=20)
    email: Optional[str] = Field(default=None, max_length=100)
    adres: Optional[str] = None
    kayit_tarihi: Optional[date] = None
    durum: str = Field(default="Aktif", max_length=20)

    # Veli bilgileri
    veli_ad: Optional[str] = Field(default=None, max_length=50)
    veli_soyad: Optional[str] = Field(default=None, max_length=50)
    veli_tc_no: Optional[str] = Field(default=None, max_length=11)
    veli_telefon: Optional[str] = Field(default=None, max_length=20)
    veli_email: Optional[str] = Field(default=None, max_length=100)
    veli_adres: Optional[str] = None
    yakinlik_derecesi: Optional[str] = Field(default=None, max_length=50)

    @field_validator(
        "tc_no",
        "telefon",
        "email",
        "adres",
        "veli_ad",
        "veli_soyad",
        "veli_tc_no",
        "veli_telefon",
        "veli_email",
        "veli_adres",
        "yakinlik_derecesi",
        mode="before"
    )
    @classmethod
    def bos_stringleri_none_yap(cls, value):
        """
        Frontend boş alanları bazen "" olarak gönderir.
        Backend tarafında bunları None'a çeviriyoruz.
        """

        if value == "":
            return None

        return value

    @field_validator(
        "dogum_tarihi",
        "kayit_tarihi",
        mode="before"
    )
    @classmethod
    def bos_tarihleri_none_yap(cls, value):
        """
        Tarih alanları boş string gelirse Pydantic date dönüşümünde hata verir.
        Bu yüzden boş tarihleri None yapıyoruz.
        """

        if value == "":
            return None

        return value


class OgrenciCreate(OgrenciBase):
    """
    Yeni öğrenci ekleme modeli.

    ders_ids:
    Öğrencinin alacağı derslerin ID listesidir.
    Örnek:
    [1, 2, 3]
    """

    ders_ids: list[int] = Field(default_factory=list)


class OgrenciUpdate(OgrenciBase):
    """
    Öğrenci güncelleme modeli.

    ders_ids:
    None gelirse mevcut ders atamaları korunabilir.
    Liste gelirse öğrencinin dersleri bu listeye göre güncellenir.
    """

    ders_ids: Optional[list[int]] = None