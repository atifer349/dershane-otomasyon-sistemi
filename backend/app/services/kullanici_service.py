import re
import unicodedata

from app.auth.security import hash_password
from app.repositories.kullanici_repository import (
    kullanici_email_var_mi_repo,
    kullanici_olustur_repo,
    ogrenci_kullanici_id_guncelle_repo,
    veli_kullanici_id_guncelle_repo,
    ogretmen_kullanici_id_guncelle_repo,
)


ROL_OGRETMEN = 2
ROL_OGRENCI = 3
ROL_VELI = 4


def metni_email_icin_duzenle(metin: str) -> str:
    """
    Türkçe karakterleri sadeleştirir ve email için güvenli hale getirir.

    Örnek:
    'Ali Yılmaz' -> 'ali.yilmaz'
    """

    if not metin:
        return "kullanici"

    metin = metin.strip().lower()

    ceviri_tablosu = str.maketrans({
        "ç": "c",
        "ğ": "g",
        "ı": "i",
        "ö": "o",
        "ş": "s",
        "ü": "u",
    })

    metin = metin.translate(ceviri_tablosu)
    metin = unicodedata.normalize("NFKD", metin)
    metin = metin.encode("ascii", "ignore").decode("ascii")

    metin = re.sub(r"[^a-z0-9]+", ".", metin)
    metin = re.sub(r"\.+", ".", metin)
    metin = metin.strip(".")

    return metin or "kullanici"


def benzersiz_email_uret(cur, temel_email: str) -> str:
    """
    Aynı email sistem.kullanici tablosunda varsa sonuna sayı ekleyerek
    benzersiz email üretir.

    Örnek:
    ali@example.com varsa ali2@example.com üretir.
    """

    temel_email = temel_email.strip().lower()

    if not kullanici_email_var_mi_repo(cur, temel_email):
        return temel_email

    local_part, domain = temel_email.split("@", 1)

    sayac = 2

    while True:
        yeni_email = f"{local_part}{sayac}@{domain}"

        if not kullanici_email_var_mi_repo(cur, yeni_email):
            return yeni_email

        sayac += 1


def ogrenci_email_uret(
    cur,
    ad: str,
    soyad: str,
    ogrenci_no: str,
    mevcut_email=None
) -> str:
    """
    Öğrenci için giriş emaili üretir.

    Öncelik:
    1. Yönetici öğrenci formunda email girdiyse onu kullanır.
    2. Eğer bu email sistem.kullanici tablosunda varsa benzersiz hale getirir.
    3. Email girilmediyse ad.soyad.ogrencino@ogrenci.com üretir.
    """

    if mevcut_email:
        mevcut_email = mevcut_email.strip().lower()
        return benzersiz_email_uret(cur, mevcut_email)

    ad_parca = metni_email_icin_duzenle(ad)
    soyad_parca = metni_email_icin_duzenle(soyad)
    no_parca = metni_email_icin_duzenle(ogrenci_no)

    temel_email = f"{ad_parca}.{soyad_parca}.{no_parca}@ogrenci.com"

    return benzersiz_email_uret(cur, temel_email)


def veli_email_uret(cur, ad: str, soyad: str, mevcut_email=None) -> str:
    """
    Veli için giriş emaili üretir.

    Öncelik:
    1. Yönetici veli emaili girdiyse onu kullanır.
    2. Email sistemde varsa benzersiz hale getirir.
    3. Email yoksa ad.soyad@veli.com üretir.
    """

    if mevcut_email:
        mevcut_email = mevcut_email.strip().lower()
        return benzersiz_email_uret(cur, mevcut_email)

    ad_parca = metni_email_icin_duzenle(ad)
    soyad_parca = metni_email_icin_duzenle(soyad)

    temel_email = f"{ad_parca}.{soyad_parca}@veli.com"

    return benzersiz_email_uret(cur, temel_email)


def ogretmen_email_uret(cur, ad: str, soyad: str, mevcut_email=None) -> str:
    """
    Öğretmen için giriş emaili üretir.

    Öncelik:
    1. Yönetici öğretmen emaili girdiyse onu kullanır.
    2. Email sistemde varsa benzersiz hale getirir.
    3. Email yoksa ad.soyad@dershane.com üretir.
    """

    if mevcut_email:
        mevcut_email = mevcut_email.strip().lower()
        return benzersiz_email_uret(cur, mevcut_email)

    ad_parca = metni_email_icin_duzenle(ad)
    soyad_parca = metni_email_icin_duzenle(soyad)

    temel_email = f"{ad_parca}.{soyad_parca}@dershane.com"

    return benzersiz_email_uret(cur, temel_email)


def ogrenci_kullanici_hesabi_olustur(cur, ogrenci_id: int, ogrenci):
    """
    Yeni öğrenci için sistem.kullanici kaydı oluşturur
    ve kisi.ogrenci.kullanici_id alanını günceller.

    Not:
    Öğrenci formunda email girilmişse giriş hesabı o email ile oluşturulur.
    Email girilmemişse otomatik email üretilir.
    """

    email = ogrenci_email_uret(
        cur=cur,
        ad=ogrenci.ad,
        soyad=ogrenci.soyad,
        ogrenci_no=ogrenci.ogrenci_no,
        mevcut_email=getattr(ogrenci, "email", None),
    )

    varsayilan_sifre = "Ogrenci123!"
    sifre_hash = hash_password(varsayilan_sifre)

    kullanici = kullanici_olustur_repo(
        cur=cur,
        rol_id=ROL_OGRENCI,
        email=email,
        sifre_hash=sifre_hash,
    )

    ogrenci_kullanici_id_guncelle_repo(
        cur=cur,
        ogrenci_id=ogrenci_id,
        kullanici_id=kullanici["kullanici_id"],
    )

    return {
        "kullanici_id": kullanici["kullanici_id"],
        "email": email,
        "varsayilan_sifre": varsayilan_sifre,
    }


def veli_kullanici_hesabi_olustur(cur, veli_id: int, ogrenci):
    """
    Yeni veli için sistem.kullanici kaydı oluşturur
    ve kisi.veli.kullanici_id alanını günceller.

    Not:
    Veli emaili girilmişse giriş hesabı o email ile oluşturulur.
    Email girilmemişse otomatik email üretilir.
    """

    email = veli_email_uret(
        cur=cur,
        ad=ogrenci.veli_ad,
        soyad=ogrenci.veli_soyad,
        mevcut_email=ogrenci.veli_email,
    )

    varsayilan_sifre = "Veli123!"
    sifre_hash = hash_password(varsayilan_sifre)

    kullanici = kullanici_olustur_repo(
        cur=cur,
        rol_id=ROL_VELI,
        email=email,
        sifre_hash=sifre_hash,
    )

    veli_kullanici_id_guncelle_repo(
        cur=cur,
        veli_id=veli_id,
        kullanici_id=kullanici["kullanici_id"],
    )

    return {
        "kullanici_id": kullanici["kullanici_id"],
        "email": email,
        "varsayilan_sifre": varsayilan_sifre,
    }


def ogretmen_kullanici_hesabi_olustur(cur, ogretmen_id: int, ogretmen):
    """
    Yeni öğretmen için sistem.kullanici kaydı oluşturur
    ve kisi.ogretmen.kullanici_id alanını günceller.

    Not:
    Öğretmen emaili girilmişse giriş hesabı o email ile oluşturulur.
    Email girilmemişse otomatik email üretilir.
    """

    email = ogretmen_email_uret(
        cur=cur,
        ad=ogretmen.ad,
        soyad=ogretmen.soyad,
        mevcut_email=ogretmen.email,
    )

    varsayilan_sifre = "Ogretmen123!"
    sifre_hash = hash_password(varsayilan_sifre)

    kullanici = kullanici_olustur_repo(
        cur=cur,
        rol_id=ROL_OGRETMEN,
        email=email,
        sifre_hash=sifre_hash,
    )

    ogretmen_kullanici_id_guncelle_repo(
        cur=cur,
        ogretmen_id=ogretmen_id,
        kullanici_id=kullanici["kullanici_id"],
    )

    return {
        "kullanici_id": kullanici["kullanici_id"],
        "email": email,
        "varsayilan_sifre": varsayilan_sifre,
    }