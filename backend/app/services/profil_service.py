from fastapi import HTTPException

from app.database import get_connection
from app.repositories.profil_repository import (
    ogrenci_profili_getir_repo,
    ogretmen_profili_getir_repo,
    veli_profili_getir_repo,
    yonetici_profili_getir_repo,
)


def profil_getir_service(current_user):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        kullanici_id = current_user["kullanici_id"]
        rol_adi = current_user["rol_adi"]

        if rol_adi == "Öğrenci":
            profil = ogrenci_profili_getir_repo(cur, kullanici_id)

        elif rol_adi == "Öğretmen":
            profil = ogretmen_profili_getir_repo(cur, kullanici_id)

        elif rol_adi == "Veli":
            profil = veli_profili_getir_repo(cur, kullanici_id)

        elif rol_adi == "Yönetici":
            profil = yonetici_profili_getir_repo(cur, kullanici_id)

        else:
            raise HTTPException(
                status_code=403,
                detail="Geçersiz kullanıcı rolü."
            )

        cur.close()

        if not profil:
            raise HTTPException(
                status_code=404,
                detail="Profil bilgisi bulunamadı."
            )

        return profil

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Profil bilgileri getirilirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()