from fastapi import HTTPException

from app.database import get_connection
from app.repositories.devamsizlik_repository import (
    devamsizliklari_listele_repo,
    ogretmen_id_getir_repo,
    ogretmen_ders_yetkisi_var_mi_repo,
    ayni_devamsizlik_var_mi_repo,
    devamsizlik_ekle_repo,
    devamsizlik_guncelle_repo,
    devamsizlik_sil_repo,
)


def ogretmen_yetkisini_kontrol_et(cur, current_user, devamsizlik):
    """
    Yönetici için ders yetki kontrolü gerekmez.
    Öğretmen için sadece kendi derslerine devamsızlık yazma/güncelleme izni vardır.
    """

    rol = current_user["rol_adi"]
    kullanici_id = current_user["kullanici_id"]

    if rol == "Yönetici":
        return devamsizlik

    if rol != "Öğretmen":
        raise HTTPException(
            status_code=403,
            detail="Bu işlem için yetkiniz yok."
        )

    ogretmen = ogretmen_id_getir_repo(cur, kullanici_id)

    if not ogretmen:
        raise HTTPException(
            status_code=403,
            detail="Öğretmen profiliniz bulunamadı."
        )

    ogretmen_id = ogretmen["ogretmen_id"]

    ders_yetkisi = ogretmen_ders_yetkisi_var_mi_repo(
        cur=cur,
        ogretmen_id=ogretmen_id,
        ders_id=devamsizlik.ders_id
    )

    if not ders_yetkisi:
        raise HTTPException(
            status_code=403,
            detail="Sadece kendi dersleriniz için devamsızlık işlemi yapabilirsiniz."
        )

    devamsizlik.ogretmen_id = ogretmen_id
    return devamsizlik


def devamsizliklari_listele_service(
    current_user,
    arama=None,
    durum=None,
    tarih=None
):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        devamsizliklar = devamsizliklari_listele_repo(
            cur=cur,
            rol=current_user["rol_adi"],
            kullanici_id=current_user["kullanici_id"],
            arama=arama,
            durum=durum,
            tarih=tarih
        )

        cur.close()
        return devamsizliklar

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Devamsızlıklar listelenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def devamsizlik_ekle_service(devamsizlik, current_user):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        devamsizlik = ogretmen_yetkisini_kontrol_et(
            cur=cur,
            current_user=current_user,
            devamsizlik=devamsizlik
        )

        ayni_kayit = ayni_devamsizlik_var_mi_repo(
            cur=cur,
            ogrenci_id=devamsizlik.ogrenci_id,
            ders_id=devamsizlik.ders_id,
            tarih=devamsizlik.tarih
        )

        if ayni_kayit:
            raise HTTPException(
                status_code=409,
                detail="Bu öğrenci için aynı ders ve tarihte zaten devamsızlık kaydı var."
            )

        yeni_devamsizlik = devamsizlik_ekle_repo(cur, devamsizlik)

        conn.commit()
        cur.close()

        return {
            "message": "Devamsızlık kaydı başarıyla eklendi.",
            "data": yeni_devamsizlik
        }

    except HTTPException:
        if conn:
            conn.rollback()
        raise

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Devamsızlık eklenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def devamsizlik_guncelle_service(devamsizlik_id: int, devamsizlik, current_user):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        devamsizlik = ogretmen_yetkisini_kontrol_et(
            cur=cur,
            current_user=current_user,
            devamsizlik=devamsizlik
        )

        ayni_kayit = ayni_devamsizlik_var_mi_repo(
            cur=cur,
            ogrenci_id=devamsizlik.ogrenci_id,
            ders_id=devamsizlik.ders_id,
            tarih=devamsizlik.tarih,
            haric_devamsizlik_id=devamsizlik_id
        )

        if ayni_kayit:
            raise HTTPException(
                status_code=409,
                detail="Bu öğrenci için aynı ders ve tarihte zaten devamsızlık kaydı var."
            )

        guncellenen_devamsizlik = devamsizlik_guncelle_repo(
            cur=cur,
            devamsizlik_id=devamsizlik_id,
            devamsizlik=devamsizlik
        )

        if not guncellenen_devamsizlik:
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek devamsızlık kaydı bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Devamsızlık kaydı başarıyla güncellendi.",
            "data": guncellenen_devamsizlik
        }

    except HTTPException:
        if conn:
            conn.rollback()
        raise

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Devamsızlık güncellenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def devamsizlik_sil_service(devamsizlik_id: int):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        silinen_devamsizlik = devamsizlik_sil_repo(cur, devamsizlik_id)

        if not silinen_devamsizlik:
            raise HTTPException(
                status_code=404,
                detail="Silinecek devamsızlık kaydı bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Devamsızlık kaydı başarıyla silindi.",
            "data": silinen_devamsizlik
        }

    except HTTPException:
        if conn:
            conn.rollback()
        raise

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Devamsızlık silinirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()