from fastapi import HTTPException

from app.database import get_connection
from app.repositories.ders_repository import (
    dersleri_listele_repo,
    ders_getir_repo,
    ders_kodu_var_mi_repo,
    ogretmen_var_mi_repo,
    ders_ekle_repo,
    ders_guncelle_repo,
    ders_soft_delete_repo,
)


def zorunlu_alan_kontrol_et(deger, mesaj):
    if deger is None or str(deger).strip() == "":
        raise HTTPException(
            status_code=422,
            detail=mesaj
        )


def bool_deger_kontrol_et(deger, mesaj):
    if deger is None:
        raise HTTPException(
            status_code=422,
            detail=mesaj
        )


def ogretmen_kontrol_et(cur, ogretmen_id):
    if ogretmen_id is None:
        raise HTTPException(
            status_code=422,
            detail="Derse öğretmen seçilmesi zorunludur."
        )

    ogretmen = ogretmen_var_mi_repo(cur, ogretmen_id)

    if not ogretmen:
        raise HTTPException(
            status_code=404,
            detail="Seçilen öğretmen bulunamadı veya öğretmen ayrılmış durumda."
        )


def ders_bilgileri_kontrol_et(ders):
    zorunlu_alan_kontrol_et(
        ders.ders_kodu,
        "Ders kodu zorunludur."
    )

    zorunlu_alan_kontrol_et(
        ders.ders_adi,
        "Ders adı zorunludur."
    )

    zorunlu_alan_kontrol_et(
        ders.ogretmen_id,
        "Derse öğretmen seçilmesi zorunludur."
    )

    bool_deger_kontrol_et(
        ders.aktif_mi,
        "Ders aktiflik bilgisi zorunludur."
    )


def dersleri_listele_service(
    current_user,
    arama=None,
    aktif_mi=None
):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        dersler = dersleri_listele_repo(
            cur=cur,
            rol=current_user["rol_adi"],
            kullanici_id=current_user["kullanici_id"],
            arama=arama,
            aktif_mi=aktif_mi,
        )

        cur.close()
        return dersler

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Dersler listelenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def ders_ekle_service(ders):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        ders_bilgileri_kontrol_et(ders)
        ogretmen_kontrol_et(cur, ders.ogretmen_id)

        ayni_kod = ders_kodu_var_mi_repo(
            cur=cur,
            ders_kodu=ders.ders_kodu
        )

        if ayni_kod:
            raise HTTPException(
                status_code=409,
                detail="Bu ders kodu aktif başka bir derste kullanılıyor."
            )

        yeni_ders = ders_ekle_repo(cur, ders)

        conn.commit()
        cur.close()

        return {
            "message": "Ders başarıyla eklendi.",
            "data": yeni_ders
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
            detail=f"Ders eklenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def ders_guncelle_service(ders_id: int, ders):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        mevcut_ders = ders_getir_repo(
            cur=cur,
            ders_id=ders_id
        )

        if not mevcut_ders:
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek ders bulunamadı."
            )

        ders_bilgileri_kontrol_et(ders)
        ogretmen_kontrol_et(cur, ders.ogretmen_id)

        ayni_kod = ders_kodu_var_mi_repo(
            cur=cur,
            ders_kodu=ders.ders_kodu,
            haric_ders_id=ders_id
        )

        if ayni_kod:
            raise HTTPException(
                status_code=409,
                detail="Bu ders kodu aktif başka bir derste kullanılıyor."
            )

        guncellenen_ders = ders_guncelle_repo(
            cur=cur,
            ders_id=ders_id,
            ders=ders
        )

        if not guncellenen_ders:
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek ders bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Ders başarıyla güncellendi.",
            "data": guncellenen_ders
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
            detail=f"Ders güncellenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def ders_sil_service(ders_id: int):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        silinen_ders = ders_soft_delete_repo(cur, ders_id)

        if not silinen_ders:
            raise HTTPException(
                status_code=404,
                detail="Silinecek ders bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Ders pasife alındı. Öğrenci-ders bağlantıları pasifleştirildi ve geçmiş kayıtlar korunmuştur.",
            "data": silinen_ders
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
            detail=f"Ders silinirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()