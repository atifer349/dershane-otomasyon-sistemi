from fastapi import HTTPException

from app.database import get_connection
from app.repositories.duyuru_repository import (
    duyurulari_listele_repo,
    duyuru_detay_repo,
    duyuru_ekle_repo,
    duyuru_guncelle_repo,
    duyuru_sil_repo
)


def duyurulari_listele_service(
    current_user,
    arama=None,
    aktif_mi=None,
    hedef_rol_id=None
):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        rol = current_user["rol_adi"]
        rol_id = current_user["rol_id"]

        duyurular = duyurulari_listele_repo(
            cur=cur,
            rol=rol,
            rol_id=rol_id,
            arama=arama,
            aktif_mi=aktif_mi,
            hedef_rol_id=hedef_rol_id
        )

        cur.close()
        return duyurular

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Duyurular listelenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def duyuru_detay_service(duyuru_id: int, current_user):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        rol = current_user["rol_adi"]
        rol_id = current_user["rol_id"]

        duyuru = duyuru_detay_repo(
            cur=cur,
            duyuru_id=duyuru_id,
            rol=rol,
            rol_id=rol_id
        )

        cur.close()

        if not duyuru:
            raise HTTPException(
                status_code=404,
                detail="Duyuru bulunamadı veya bu duyuruya erişim yetkiniz yok."
            )

        return duyuru

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Duyuru detayı alınırken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def duyuru_ekle_service(duyuru):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        yeni_duyuru = duyuru_ekle_repo(cur, duyuru)

        conn.commit()
        cur.close()

        return {
            "message": "Duyuru başarıyla eklendi.",
            "data": yeni_duyuru
        }

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Duyuru eklenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def duyuru_guncelle_service(duyuru_id: int, duyuru):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        guncellenen_duyuru = duyuru_guncelle_repo(
            cur=cur,
            duyuru_id=duyuru_id,
            duyuru=duyuru
        )

        if not guncellenen_duyuru:
            conn.rollback()
            cur.close()
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek duyuru bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Duyuru başarıyla güncellendi.",
            "data": guncellenen_duyuru
        }

    except HTTPException:
        raise

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Duyuru güncellenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def duyuru_sil_service(duyuru_id: int):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        silinen_duyuru = duyuru_sil_repo(cur, duyuru_id)

        if not silinen_duyuru:
            conn.rollback()
            cur.close()
            raise HTTPException(
                status_code=404,
                detail="Silinecek duyuru bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Duyuru başarıyla silindi.",
            "data": silinen_duyuru
        }

    except HTTPException:
        raise

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Duyuru silinirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()