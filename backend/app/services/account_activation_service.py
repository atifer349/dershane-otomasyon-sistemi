from fastapi import HTTPException

from app.database import get_connection
from app.auth.security import hash_password
from app.repositories.account_activation_repository import (
    kullanici_email_ile_bul_repo,
    kullanici_sifre_guncelle_repo,
    ogretmen_email_ile_bul_repo,
    ogrenci_email_ile_bul_repo,
    veli_email_ile_bul_repo,
    kullanici_olustur_repo,
    ogretmen_kullanici_bagla_repo,
    ogrenci_kullanici_bagla_repo,
    veli_kullanici_bagla_repo,
)


ROL_OGRETMEN = 2
ROL_OGRENCI = 3
ROL_VELI = 4


def hesabi_aktiflestir_service(payload):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        email = payload.email.strip().lower()
        sifre_hash = hash_password(payload.password)

        mevcut_kullanici = kullanici_email_ile_bul_repo(
            cur=cur,
            email=email
        )

        if mevcut_kullanici:
            guncellenen_kullanici = kullanici_sifre_guncelle_repo(
                cur=cur,
                kullanici_id=mevcut_kullanici["kullanici_id"],
                sifre_hash=sifre_hash
            )

            conn.commit()
            cur.close()

            return {
                "message": "Hesabınız başarıyla aktifleştirildi. Yeni şifrenizle giriş yapabilirsiniz.",
                "data": {
                    "email": guncellenen_kullanici["email"],
                    "aktif_mi": guncellenen_kullanici["aktif_mi"]
                }
            }

        ogretmen = ogretmen_email_ile_bul_repo(cur, email)

        if ogretmen:
            kullanici = kullanici_olustur_repo(
                cur=cur,
                rol_id=ROL_OGRETMEN,
                email=email,
                sifre_hash=sifre_hash
            )

            ogretmen_kullanici_bagla_repo(
                cur=cur,
                ogretmen_id=ogretmen["ogretmen_id"],
                kullanici_id=kullanici["kullanici_id"]
            )

            conn.commit()
            cur.close()

            return {
                "message": "Öğretmen hesabınız başarıyla aktifleştirildi. Giriş yapabilirsiniz.",
                "data": {
                    "email": email,
                    "rol": "Öğretmen"
                }
            }

        ogrenci = ogrenci_email_ile_bul_repo(cur, email)

        if ogrenci:
            kullanici = kullanici_olustur_repo(
                cur=cur,
                rol_id=ROL_OGRENCI,
                email=email,
                sifre_hash=sifre_hash
            )

            ogrenci_kullanici_bagla_repo(
                cur=cur,
                ogrenci_id=ogrenci["ogrenci_id"],
                kullanici_id=kullanici["kullanici_id"]
            )

            conn.commit()
            cur.close()

            return {
                "message": "Öğrenci hesabınız başarıyla aktifleştirildi. Giriş yapabilirsiniz.",
                "data": {
                    "email": email,
                    "rol": "Öğrenci"
                }
            }

        veli = veli_email_ile_bul_repo(cur, email)

        if veli:
            kullanici = kullanici_olustur_repo(
                cur=cur,
                rol_id=ROL_VELI,
                email=email,
                sifre_hash=sifre_hash
            )

            veli_kullanici_bagla_repo(
                cur=cur,
                veli_id=veli["veli_id"],
                kullanici_id=kullanici["kullanici_id"]
            )

            conn.commit()
            cur.close()

            return {
                "message": "Veli hesabınız başarıyla aktifleştirildi. Giriş yapabilirsiniz.",
                "data": {
                    "email": email,
                    "rol": "Veli"
                }
            }

        raise HTTPException(
            status_code=404,
            detail="Bu email sistemde kayıtlı değil. Lütfen yönetici ile iletişime geçin."
        )

    except HTTPException:
        if conn:
            conn.rollback()
        raise

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Hesap aktifleştirilirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()