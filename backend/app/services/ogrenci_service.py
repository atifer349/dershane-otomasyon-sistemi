from fastapi import HTTPException

from app.database import get_connection
from app.repositories.ogrenci_repository import (
    ogrencileri_listele_repo,
    ogrenci_no_var_mi_repo,
    ogrenci_tc_var_mi_repo,
    ogrenci_email_var_mi_repo,
    sistem_kullanici_email_var_mi_repo,
    ders_idleri_gecerli_mi_repo,
    ogrenci_derslerini_guncelle_repo,
    veli_tc_veya_email_ile_bul_repo,
    veli_ekle_repo,
    veli_guncelle_repo,
    veli_kullanici_email_guncelle_repo,
    ogrenci_kullanici_email_guncelle_repo,
    ogrenci_veli_bagla_repo,
    ogrenci_ekle_repo,
    ogrenci_guncelle_repo,
    ogrenci_soft_delete_repo,
)

from app.services.kullanici_service import (
    ogrenci_kullanici_hesabi_olustur,
    veli_kullanici_hesabi_olustur,
)


def zorunlu_alan_kontrol_et(deger, mesaj):
    if deger is None or str(deger).strip() == "":
        raise HTTPException(
            status_code=422,
            detail=mesaj
        )


def tc_no_kontrol_et(tc_no, alan_adi="TC kimlik numarası"):
    if not tc_no:
        return

    if not tc_no.isdigit() or len(tc_no) != 11:
        raise HTTPException(
            status_code=422,
            detail=f"{alan_adi} 11 haneli ve sadece rakamlardan oluşmalıdır."
        )


def telefon_kontrol_et(telefon, alan_adi="Telefon numarası", zorunlu=False):
    if not telefon:
        if zorunlu:
            raise HTTPException(
                status_code=422,
                detail=f"{alan_adi} zorunludur."
            )
        return

    temiz_telefon = telefon.replace(" ", "").replace("-", "")

    if not temiz_telefon.isdigit():
        raise HTTPException(
            status_code=422,
            detail=f"{alan_adi} sadece rakam, boşluk veya tire içerebilir."
        )


def email_kontrol_et(email, alan_adi="Email", zorunlu=False):
    if not email:
        if zorunlu:
            raise HTTPException(
                status_code=422,
                detail=f"{alan_adi} zorunludur."
            )
        return

    if "@" not in email or "." not in email:
        raise HTTPException(
            status_code=422,
            detail=f"Geçerli bir {alan_adi.lower()} adresi giriniz."
        )


def ogrenci_temel_bilgileri_kontrol_et(ogrenci):
    zorunlu_alan_kontrol_et(
        ogrenci.ogrenci_no,
        "Öğrenci numarası zorunludur."
    )

    zorunlu_alan_kontrol_et(
        ogrenci.ad,
        "Öğrenci adı zorunludur."
    )

    zorunlu_alan_kontrol_et(
        ogrenci.soyad,
        "Öğrenci soyadı zorunludur."
    )

    telefon_kontrol_et(
        ogrenci.telefon,
        alan_adi="Öğrenci telefon numarası",
        zorunlu=True
    )

    email_kontrol_et(
        ogrenci.email,
        alan_adi="Öğrenci email",
        zorunlu=True
    )

    tc_no_kontrol_et(
        ogrenci.tc_no,
        alan_adi="Öğrenci TC kimlik numarası"
    )


def veli_bilgisi_var_mi(ogrenci):
    return any([
        ogrenci.veli_ad,
        ogrenci.veli_soyad,
        ogrenci.veli_tc_no,
        ogrenci.veli_telefon,
        ogrenci.veli_email,
        ogrenci.veli_adres,
        ogrenci.yakinlik_derecesi,
    ])


def veli_bilgilerini_kontrol_et(ogrenci):
    if not veli_bilgisi_var_mi(ogrenci):
        raise HTTPException(
            status_code=422,
            detail="Öğrenci eklemek için veli bilgileri zorunludur."
        )

    zorunlu_alan_kontrol_et(
        ogrenci.veli_ad,
        "Veli adı zorunludur."
    )

    zorunlu_alan_kontrol_et(
        ogrenci.veli_soyad,
        "Veli soyadı zorunludur."
    )

    telefon_kontrol_et(
        ogrenci.veli_telefon,
        alan_adi="Veli telefon numarası",
        zorunlu=True
    )

    email_kontrol_et(
        ogrenci.veli_email,
        alan_adi="Veli email",
        zorunlu=True
    )

    zorunlu_alan_kontrol_et(
        ogrenci.yakinlik_derecesi,
        "Yakınlık derecesi zorunludur."
    )

    tc_no_kontrol_et(
        ogrenci.veli_tc_no,
        alan_adi="Veli TC kimlik numarası"
    )

    return True


def ogrenci_ders_bilgileri_kontrol_et(ogrenci):
    if not isinstance(ogrenci.ders_ids, list) or len(ogrenci.ders_ids) == 0:
        raise HTTPException(
            status_code=422,
            detail="Öğrenci için en az bir ders seçilmelidir."
        )


def ogrencileri_listele_service(
    current_user,
    arama=None,
    durum=None
):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        ogrenciler = ogrencileri_listele_repo(
            cur=cur,
            rol=current_user["rol_adi"],
            kullanici_id=current_user["kullanici_id"],
            arama=arama,
            durum=durum,
        )

        cur.close()
        return ogrenciler

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Öğrenciler listelenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def ogrenci_ekle_service(ogrenci):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        ogrenci_hesap = None
        veli_hesap = None
        mevcut_veli = None
        veli_id = None

        ogrenci_temel_bilgileri_kontrol_et(ogrenci)
        veli_bilgilerini_kontrol_et(ogrenci)
        ogrenci_ders_bilgileri_kontrol_et(ogrenci)

        ayni_no = ogrenci_no_var_mi_repo(
            cur=cur,
            ogrenci_no=ogrenci.ogrenci_no
        )

        if ayni_no:
            raise HTTPException(
                status_code=409,
                detail="Bu öğrenci numarası zaten kullanılıyor."
            )

        ayni_tc = ogrenci_tc_var_mi_repo(
            cur=cur,
            tc_no=ogrenci.tc_no
        )

        if ayni_tc:
            raise HTTPException(
                status_code=409,
                detail="Bu TC kimlik numarası başka bir öğrencide kullanılıyor."
            )

        ayni_email = ogrenci_email_var_mi_repo(
            cur=cur,
            email=ogrenci.email
        )

        if ayni_email:
            raise HTTPException(
                status_code=409,
                detail="Bu öğrenci email adresi başka bir öğrencide kullanılıyor."
            )

        sistemde_email_var = sistem_kullanici_email_var_mi_repo(
            cur=cur,
            email=ogrenci.email
        )

        if sistemde_email_var:
            raise HTTPException(
                status_code=409,
                detail="Bu öğrenci email adresi sistem kullanıcısı olarak zaten kayıtlı."
            )

        if not ders_idleri_gecerli_mi_repo(cur, ogrenci.ders_ids):
            raise HTTPException(
                status_code=422,
                detail="Seçilen derslerden biri bulunamadı veya aktif değil."
            )

        yeni_ogrenci = ogrenci_ekle_repo(cur, ogrenci)

        ogrenci_hesap = ogrenci_kullanici_hesabi_olustur(
            cur=cur,
            ogrenci_id=yeni_ogrenci["ogrenci_id"],
            ogrenci=ogrenci
        )

        ogrenci_derslerini_guncelle_repo(
            cur=cur,
            ogrenci_id=yeni_ogrenci["ogrenci_id"],
            ders_ids=ogrenci.ders_ids
        )

        mevcut_veli = veli_tc_veya_email_ile_bul_repo(
            cur=cur,
            veli_tc_no=ogrenci.veli_tc_no,
            veli_email=ogrenci.veli_email
        )

        if mevcut_veli:
            veli_id = mevcut_veli["veli_id"]

            guncellenen_veli = veli_guncelle_repo(
                cur=cur,
                veli_id=veli_id,
                ogrenci=ogrenci
            )

            if guncellenen_veli and guncellenen_veli["kullanici_id"]:
                veli_kullanici_email_guncelle_repo(
                    cur=cur,
                    kullanici_id=guncellenen_veli["kullanici_id"],
                    email=guncellenen_veli["email"]
                )
        else:
            yeni_veli = veli_ekle_repo(cur, ogrenci)
            veli_id = yeni_veli["veli_id"]

            veli_hesap = veli_kullanici_hesabi_olustur(
                cur=cur,
                veli_id=veli_id,
                ogrenci=ogrenci
            )

        ogrenci_veli_bagla_repo(
            cur=cur,
            ogrenci_id=yeni_ogrenci["ogrenci_id"],
            veli_id=veli_id,
            yakinlik_derecesi=ogrenci.yakinlik_derecesi
        )

        conn.commit()
        cur.close()

        return {
            "message": "Öğrenci, veli, ders ve kullanıcı hesapları başarıyla kaydedildi.",
            "data": yeni_ogrenci,
            "hesaplar": {
                "ogrenci": ogrenci_hesap,
                "veli": veli_hesap
            }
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
            detail=f"Öğrenci eklenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def ogrenci_guncelle_service(ogrenci_id: int, ogrenci):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        veli_id = None

        ogrenci_temel_bilgileri_kontrol_et(ogrenci)
        veli_bilgilerini_kontrol_et(ogrenci)

        if ogrenci.ders_ids is not None:
            ogrenci_ders_bilgileri_kontrol_et(ogrenci)

        ayni_no = ogrenci_no_var_mi_repo(
            cur=cur,
            ogrenci_no=ogrenci.ogrenci_no,
            haric_ogrenci_id=ogrenci_id
        )

        if ayni_no:
            raise HTTPException(
                status_code=409,
                detail="Bu öğrenci numarası başka bir öğrencide kullanılıyor."
            )

        ayni_tc = ogrenci_tc_var_mi_repo(
            cur=cur,
            tc_no=ogrenci.tc_no,
            haric_ogrenci_id=ogrenci_id
        )

        if ayni_tc:
            raise HTTPException(
                status_code=409,
                detail="Bu TC kimlik numarası başka bir öğrencide kullanılıyor."
            )

        ayni_email = ogrenci_email_var_mi_repo(
            cur=cur,
            email=ogrenci.email,
            haric_ogrenci_id=ogrenci_id
        )

        if ayni_email:
            raise HTTPException(
                status_code=409,
                detail="Bu öğrenci email adresi başka bir öğrencide kullanılıyor."
            )

        cur.execute("""
            SELECT kullanici_id
            FROM kisi.ogrenci
            WHERE ogrenci_id = %s
            LIMIT 1;
        """, (ogrenci_id,))

        mevcut_ogrenci = cur.fetchone()

        if not mevcut_ogrenci:
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek öğrenci bulunamadı."
            )

        ogrenci_kullanici_id = mevcut_ogrenci["kullanici_id"]

        sistemde_email_var = sistem_kullanici_email_var_mi_repo(
            cur=cur,
            email=ogrenci.email,
            haric_kullanici_id=ogrenci_kullanici_id
        )

        if sistemde_email_var:
            raise HTTPException(
                status_code=409,
                detail="Bu öğrenci email adresi başka bir sistem kullanıcısı tarafından kullanılıyor."
            )

        if ogrenci.ders_ids is not None:
            if not ders_idleri_gecerli_mi_repo(cur, ogrenci.ders_ids):
                raise HTTPException(
                    status_code=422,
                    detail="Seçilen derslerden biri bulunamadı veya aktif değil."
                )

        guncellenen_ogrenci = ogrenci_guncelle_repo(
            cur=cur,
            ogrenci_id=ogrenci_id,
            ogrenci=ogrenci
        )

        if not guncellenen_ogrenci:
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek öğrenci bulunamadı."
            )

        if guncellenen_ogrenci["kullanici_id"]:
            ogrenci_kullanici_email_guncelle_repo(
                cur=cur,
                kullanici_id=guncellenen_ogrenci["kullanici_id"],
                email=guncellenen_ogrenci["email"]
            )

        if ogrenci.ders_ids is not None:
            ogrenci_derslerini_guncelle_repo(
                cur=cur,
                ogrenci_id=ogrenci_id,
                ders_ids=ogrenci.ders_ids
            )

        mevcut_veli = veli_tc_veya_email_ile_bul_repo(
            cur=cur,
            veli_tc_no=ogrenci.veli_tc_no,
            veli_email=ogrenci.veli_email
        )

        if mevcut_veli:
            veli_id = mevcut_veli["veli_id"]

            guncellenen_veli = veli_guncelle_repo(
                cur=cur,
                veli_id=veli_id,
                ogrenci=ogrenci
            )

            if guncellenen_veli and guncellenen_veli["kullanici_id"]:
                veli_kullanici_email_guncelle_repo(
                    cur=cur,
                    kullanici_id=guncellenen_veli["kullanici_id"],
                    email=guncellenen_veli["email"]
                )
        else:
            yeni_veli = veli_ekle_repo(cur, ogrenci)
            veli_id = yeni_veli["veli_id"]

            veli_kullanici_hesabi_olustur(
                cur=cur,
                veli_id=veli_id,
                ogrenci=ogrenci
            )

        ogrenci_veli_bagla_repo(
            cur=cur,
            ogrenci_id=ogrenci_id,
            veli_id=veli_id,
            yakinlik_derecesi=ogrenci.yakinlik_derecesi
        )

        conn.commit()
        cur.close()

        return {
            "message": "Öğrenci, veli ve ders bilgileri başarıyla güncellendi.",
            "data": guncellenen_ogrenci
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
            detail=f"Öğrenci güncellenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


def ogrenci_sil_service(ogrenci_id: int):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        silinen_ogrenci = ogrenci_soft_delete_repo(cur, ogrenci_id)

        if not silinen_ogrenci:
            raise HTTPException(
                status_code=404,
                detail="Silinecek öğrenci bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Öğrenci kaydı silindi olarak işaretlendi. Geçmiş ödeme ve devamsızlık kayıtları korunmuştur.",
            "data": silinen_ogrenci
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
            detail=f"Öğrenci silinirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()