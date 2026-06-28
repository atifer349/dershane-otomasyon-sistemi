from fastapi import HTTPException

from app.database import get_connection
from app.services.kullanici_service import ogretmen_kullanici_hesabi_olustur
from app.repositories.ogretmen_repository import (
    ogretmenleri_listele_repo,
    ogretmen_tc_var_mi_repo,
    ogretmen_email_var_mi_repo,
    sistem_kullanici_email_var_mi_repo,
    ogretmen_kullanici_email_guncelle_repo,
    ogretmen_ekle_repo,
    ogretmen_guncelle_repo,
    ogretmen_soft_delete_repo,
)


def zorunlu_alan_kontrol_et(deger, mesaj):
    if deger is None or str(deger).strip() == "":
        raise HTTPException(
            status_code=422,
            detail=mesaj
        )


def tc_no_kontrol_et(tc_no):
    if not tc_no:
        return

    if not tc_no.isdigit() or len(tc_no) != 11:
        raise HTTPException(
            status_code=422,
            detail="TC kimlik numarası 11 haneli ve sadece rakamlardan oluşmalıdır."
        )


def telefon_kontrol_et(telefon, zorunlu=False):
    if not telefon:
        if zorunlu:
            raise HTTPException(
                status_code=422,
                detail="Telefon numarası zorunludur."
            )
        return

    temiz_telefon = telefon.replace(" ", "").replace("-", "")

    if not temiz_telefon.isdigit():
        raise HTTPException(
            status_code=422,
            detail="Telefon numarası sadece rakam, boşluk veya tire içerebilir."
        )


def email_kontrol_et(email, zorunlu=False):
    if not email:
        if zorunlu:
            raise HTTPException(
                status_code=422,
                detail="Email alanı zorunludur."
            )
        return

    if "@" not in email or "." not in email:
        raise HTTPException(
            status_code=422,
            detail="Geçerli bir email adresi giriniz."
        )


def ogretmen_bilgileri_kontrol_et(ogretmen):
    zorunlu_alan_kontrol_et(
        ogretmen.ad,
        "Öğretmen adı zorunludur."
    )

    zorunlu_alan_kontrol_et(
        ogretmen.soyad,
        "Öğretmen soyadı zorunludur."
    )

    telefon_kontrol_et(
        ogretmen.telefon,
        zorunlu=True
    )

    email_kontrol_et(
        ogretmen.email,
        zorunlu=True
    )

    zorunlu_alan_kontrol_et(
        ogretmen.brans,
        "Branş alanı zorunludur."
    )

    zorunlu_alan_kontrol_et(
        ogretmen.durum,
        "Durum alanı zorunludur."
    )

    tc_no_kontrol_et(ogretmen.tc_no)


def ogretmenleri_listele_service(
    current_user,
    arama=None,
    brans=None,
    durum=None
):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        ogretmenler = ogretmenleri_listele_repo(
            cur=cur,
            rol=current_user["rol_adi"],
            kullanici_id=current_user["kullanici_id"],
            arama=arama,
            brans=brans,
            durum=durum,
        )

        cur.close()
        return ogretmenler

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Öğretmenler listelenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def ogretmen_ekle_service(ogretmen):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        ogretmen_bilgileri_kontrol_et(ogretmen)

        ayni_tc = ogretmen_tc_var_mi_repo(
            cur=cur,
            tc_no=ogretmen.tc_no
        )

        if ayni_tc:
            raise HTTPException(
                status_code=409,
                detail="Bu TC kimlik numarası başka bir öğretmende kullanılıyor."
            )

        ayni_email = ogretmen_email_var_mi_repo(
            cur=cur,
            email=ogretmen.email
        )

        if ayni_email:
            raise HTTPException(
                status_code=409,
                detail="Bu email başka bir öğretmende kullanılıyor."
            )

        sistemde_email_var = sistem_kullanici_email_var_mi_repo(
            cur=cur,
            email=ogretmen.email
        )

        if sistemde_email_var:
            raise HTTPException(
                status_code=409,
                detail="Bu email sistem kullanıcısı olarak zaten kayıtlı."
            )

        yeni_ogretmen = ogretmen_ekle_repo(cur, ogretmen)

        ogretmen_hesap = ogretmen_kullanici_hesabi_olustur(
            cur=cur,
            ogretmen_id=yeni_ogretmen["ogretmen_id"],
            ogretmen=ogretmen
        )

        conn.commit()
        cur.close()

        return {
            "message": "Öğretmen başarıyla eklendi.",
            "data": yeni_ogretmen,
            "hesap": ogretmen_hesap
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
            detail=f"Öğretmen eklenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def ogretmen_guncelle_service(ogretmen_id: int, ogretmen):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        ogretmen_bilgileri_kontrol_et(ogretmen)

        ayni_tc = ogretmen_tc_var_mi_repo(
            cur=cur,
            tc_no=ogretmen.tc_no,
            haric_ogretmen_id=ogretmen_id
        )

        if ayni_tc:
            raise HTTPException(
                status_code=409,
                detail="Bu TC kimlik numarası başka bir öğretmende kullanılıyor."
            )

        ayni_email = ogretmen_email_var_mi_repo(
            cur=cur,
            email=ogretmen.email,
            haric_ogretmen_id=ogretmen_id
        )

        if ayni_email:
            raise HTTPException(
                status_code=409,
                detail="Bu email başka bir öğretmende kullanılıyor."
            )

        cur.execute("""
            SELECT kullanici_id
            FROM kisi.ogretmen
            WHERE ogretmen_id = %s
            LIMIT 1;
        """, (ogretmen_id,))

        mevcut_ogretmen = cur.fetchone()

        if not mevcut_ogretmen:
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek öğretmen bulunamadı."
            )

        ogretmen_kullanici_id = mevcut_ogretmen["kullanici_id"]

        sistemde_email_var = sistem_kullanici_email_var_mi_repo(
            cur=cur,
            email=ogretmen.email,
            haric_kullanici_id=ogretmen_kullanici_id
        )

        if sistemde_email_var:
            raise HTTPException(
                status_code=409,
                detail="Bu email başka bir sistem kullanıcısı tarafından kullanılıyor."
            )

        guncellenen_ogretmen = ogretmen_guncelle_repo(
            cur=cur,
            ogretmen_id=ogretmen_id,
            ogretmen=ogretmen
        )

        if not guncellenen_ogretmen:
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek öğretmen bulunamadı."
            )

        if guncellenen_ogretmen["kullanici_id"]:
            ogretmen_kullanici_email_guncelle_repo(
                cur=cur,
                kullanici_id=guncellenen_ogretmen["kullanici_id"],
                email=guncellenen_ogretmen["email"]
            )

        conn.commit()
        cur.close()

        return {
            "message": "Öğretmen başarıyla güncellendi.",
            "data": guncellenen_ogretmen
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
            detail=f"Öğretmen güncellenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def ogretmen_sil_service(ogretmen_id: int):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        silinen_ogretmen = ogretmen_soft_delete_repo(cur, ogretmen_id)

        if not silinen_ogretmen:
            raise HTTPException(
                status_code=404,
                detail="Silinecek öğretmen bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Öğretmen ayrıldı olarak işaretlendi. Hesabı pasifleştirildi ve aktif dersleri pasife alındı.",
            "data": silinen_ogretmen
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
            detail=f"Öğretmen silinirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()