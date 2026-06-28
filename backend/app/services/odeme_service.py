from fastapi import HTTPException

from app.database import get_connection
from app.repositories.odeme_repository import (
    odemeleri_listele_repo,
    odeme_ekle_repo,
    odeme_guncelle_repo,
    odeme_sil_repo,
)


def odemeleri_listele_service(current_user, arama=None, durum=None):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        rol = current_user["rol_adi"]
        kullanici_id = current_user["kullanici_id"]

        odemeler = odemeleri_listele_repo(
            cur=cur,
            rol=rol,
            kullanici_id=kullanici_id,
            arama=arama,
            durum=durum,
        )

        cur.close()
        return odemeler

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ödemeler listelenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def odeme_ekle_service(odeme):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        yeni_odeme = odeme_ekle_repo(cur, odeme)

        conn.commit()
        cur.close()

        return {
            "message": "Ödeme başarıyla eklendi.",
            "data": yeni_odeme
        }

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Ödeme eklenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def odeme_guncelle_service(odeme_id: int, odeme):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        guncellenen_odeme = odeme_guncelle_repo(
            cur=cur,
            odeme_id=odeme_id,
            odeme=odeme
        )

        if not guncellenen_odeme:
            conn.rollback()
            cur.close()

            raise HTTPException(
                status_code=404,
                detail="Güncellenecek ödeme bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Ödeme başarıyla güncellendi.",
            "data": guncellenen_odeme
        }

    except HTTPException:
        raise

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Ödeme güncellenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def odeme_sil_service(odeme_id: int):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        silinen_odeme = odeme_sil_repo(cur, odeme_id)

        if not silinen_odeme:
            conn.rollback()
            cur.close()

            raise HTTPException(
                status_code=404,
                detail="Silinecek ödeme bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Ödeme başarıyla silindi.",
            "data": silinen_odeme
        }

    except HTTPException:
        raise

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Ödeme silinirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()
            