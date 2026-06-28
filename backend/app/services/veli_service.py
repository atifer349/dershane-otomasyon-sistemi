from fastapi import HTTPException

from app.database import get_connection
from app.repositories.veli_repository import (
    velileri_listele_repo,
    veli_tc_var_mi_repo,
    veli_email_var_mi_repo,
    sistem_kullanici_email_var_mi_repo,
    veli_ekle_repo,
    veli_guncelle_repo,
    veli_kullanici_email_guncelle_repo,
    veli_bagli_ogrenci_sayisi_repo,
    veli_odeme_sayisi_repo,
    veli_sil_repo,
)


def tc_no_kontrol_et(tc_no):
    if not tc_no:
        return

    if not tc_no.isdigit() or len(tc_no) != 11:
        raise HTTPException(
            status_code=422,
            detail="TC kimlik numarası 11 haneli ve sadece rakamlardan oluşmalıdır."
        )


def telefon_kontrol_et(telefon):
    if not telefon:
        raise HTTPException(
            status_code=422,
            detail="Telefon numarası zorunludur."
        )

    temiz_telefon = telefon.replace(" ", "").replace("-", "")

    if not temiz_telefon.isdigit():
        raise HTTPException(
            status_code=422,
            detail="Telefon numarası sadece rakam, boşluk veya tire içerebilir."
        )


def email_kontrol_et(email):
    if not email:
        raise HTTPException(
            status_code=422,
            detail="Email alanı zorunludur."
        )

    if "@" not in email or "." not in email:
        raise HTTPException(
            status_code=422,
            detail="Geçerli bir email adresi giriniz."
        )


def velileri_listele_service(
    current_user,
    arama=None,
    ogrenci_id=None
):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        veliler = velileri_listele_repo(
            cur=cur,
            rol=current_user["rol_adi"],
            kullanici_id=current_user["kullanici_id"],
            arama=arama,
            ogrenci_id=ogrenci_id,
        )

        cur.close()
        return veliler

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Veliler listelenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def veli_ekle_service(veli):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        tc_no_kontrol_et(veli.tc_no)
        telefon_kontrol_et(veli.telefon)
        email_kontrol_et(veli.email)

        ayni_tc = veli_tc_var_mi_repo(
            cur=cur,
            tc_no=veli.tc_no
        )

        if ayni_tc:
            raise HTTPException(
                status_code=409,
                detail="Bu TC kimlik numarası başka bir velide kullanılıyor."
            )

        ayni_email = veli_email_var_mi_repo(
            cur=cur,
            email=veli.email
        )

        if ayni_email:
            raise HTTPException(
                status_code=409,
                detail="Bu email başka bir velide kullanılıyor."
            )

        sistemde_email_var = sistem_kullanici_email_var_mi_repo(
            cur=cur,
            email=veli.email
        )

        if sistemde_email_var:
            raise HTTPException(
                status_code=409,
                detail="Bu email sistem kullanıcısı olarak zaten kayıtlı."
            )

        yeni_veli = veli_ekle_repo(cur, veli)

        conn.commit()
        cur.close()

        return {
            "message": "Veli başarıyla eklendi. Veli, giriş ekranından hesabını aktifleştirebilir.",
            "data": yeni_veli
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
            detail=f"Veli eklenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def veli_guncelle_service(veli_id: int, veli):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        tc_no_kontrol_et(veli.tc_no)
        telefon_kontrol_et(veli.telefon)
        email_kontrol_et(veli.email)

        ayni_tc = veli_tc_var_mi_repo(
            cur=cur,
            tc_no=veli.tc_no,
            haric_veli_id=veli_id
        )

        if ayni_tc:
            raise HTTPException(
                status_code=409,
                detail="Bu TC kimlik numarası başka bir velide kullanılıyor."
            )

        ayni_email = veli_email_var_mi_repo(
            cur=cur,
            email=veli.email,
            haric_veli_id=veli_id
        )

        if ayni_email:
            raise HTTPException(
                status_code=409,
                detail="Bu email başka bir velide kullanılıyor."
            )

        cur.execute("""
            SELECT kullanici_id
            FROM kisi.veli
            WHERE veli_id = %s
            LIMIT 1;
        """, (veli_id,))

        mevcut_veli = cur.fetchone()

        if not mevcut_veli:
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek veli bulunamadı."
            )

        kullanici_id = mevcut_veli["kullanici_id"]

        sistemde_email_var = sistem_kullanici_email_var_mi_repo(
            cur=cur,
            email=veli.email,
            haric_kullanici_id=kullanici_id
        )

        if sistemde_email_var:
            raise HTTPException(
                status_code=409,
                detail="Bu email başka bir sistem kullanıcısı tarafından kullanılıyor."
            )

        guncellenen_veli = veli_guncelle_repo(
            cur=cur,
            veli_id=veli_id,
            veli=veli
        )

        if not guncellenen_veli:
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek veli bulunamadı."
            )

        if guncellenen_veli["kullanici_id"]:
            veli_kullanici_email_guncelle_repo(
                cur=cur,
                kullanici_id=guncellenen_veli["kullanici_id"],
                email=guncellenen_veli["email"]
            )

        conn.commit()
        cur.close()

        return {
            "message": "Veli başarıyla güncellendi.",
            "data": guncellenen_veli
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
            detail=f"Veli güncellenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def veli_sil_service(veli_id: int):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        bagli_ogrenci_sayisi = veli_bagli_ogrenci_sayisi_repo(
            cur=cur,
            veli_id=veli_id
        )

        if bagli_ogrenci_sayisi and bagli_ogrenci_sayisi["sayi"] > 0:
            raise HTTPException(
                status_code=409,
                detail="Bu veli bir veya daha fazla öğrenciye bağlı olduğu için silinemez. Önce öğrenci bağlantısını kaldırın veya öğrenciyi güncelleyin."
            )

        odeme_sayisi = veli_odeme_sayisi_repo(
            cur=cur,
            veli_id=veli_id
        )

        if odeme_sayisi and odeme_sayisi["sayi"] > 0:
            raise HTTPException(
                status_code=409,
                detail="Bu veliye ait ödeme kaydı bulunduğu için silinemez."
            )

        silinen_veli = veli_sil_repo(cur, veli_id)

        if not silinen_veli:
            raise HTTPException(
                status_code=404,
                detail="Silinecek veli bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Veli başarıyla silindi.",
            "data": silinen_veli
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
            detail=f"Veli silinirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()