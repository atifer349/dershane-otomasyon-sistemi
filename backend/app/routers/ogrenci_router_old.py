from fastapi import APIRouter, HTTPException, Query, Depends
from app.database import get_connection
from app.schemas.ogrenci_schema import OgrenciCreate, OgrenciUpdate
from app.auth.dependencies import get_current_user, require_roles


router = APIRouter(
    prefix="/api/ogrenciler",
    tags=["Öğrenciler"]
)


@router.get("/")
def ogrencileri_listele(
    arama: str | None = Query(default=None),
    durum: str | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    """
    Öğrencileri listeler.
    İsteğe bağlı olarak arama ve durum filtresi uygulanabilir.

    Örnek:
    /api/ogrenciler
    /api/ogrenciler?arama=Ali
    /api/ogrenciler?durum=Aktif
    /api/ogrenciler?arama=Ali&durum=Aktif
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        query = """
            SELECT
                ogrenci_id,
                ogrenci_no,
                ad,
                soyad,
                tc_no,
                dogum_tarihi,
                telefon,
                adres,
                kayit_tarihi,
                durum
            FROM kisi.ogrenci
            WHERE 1=1
        """

        params = []

        rol = current_user["rol_adi"]
        kullanici_id = current_user["kullanici_id"]

        if rol == "Öğrenci":
            query += """
                AND ogrenci_id = (
                    SELECT ogrenci_id
                    FROM kisi.ogrenci
                    WHERE kullanici_id = %s
                )
            """
            params.append(kullanici_id)

        elif rol == "Veli":
            query += """
                AND ogrenci_id IN (
                    SELECT ov.ogrenci_id
                    FROM akademik.ogrenci_veli ov
                    INNER JOIN kisi.veli v
                        ON ov.veli_id = v.veli_id
                    WHERE v.kullanici_id = %s
                )
            """
            params.append(kullanici_id)

        elif rol == "Öğretmen":
            query += """
                AND ogrenci_id IN (
                    SELECT DISTINCT od.ogrenci_id
                    FROM akademik.ogrenci_ders od
                    INNER JOIN akademik.ders d
                        ON od.ders_id = d.ders_id
                    INNER JOIN kisi.ogretmen og
                        ON d.ogretmen_id = og.ogretmen_id
                    WHERE og.kullanici_id = %s
                    AND od.aktif_mi = TRUE
                )
            """
            params.append(kullanici_id)

        elif rol == "Yönetici":
            pass

        else:
            raise HTTPException(
                status_code=403,
                detail="Geçersiz rol."
            )

        if arama:
            query += """
                AND (
                    ogrenci_no ILIKE %s OR
                    ad ILIKE %s OR
                    soyad ILIKE %s OR
                    tc_no ILIKE %s OR
                    telefon ILIKE %s
                )
            """
            arama_degeri = f"%{arama}%"
            params.extend([
                arama_degeri,
                arama_degeri,
                arama_degeri,
                arama_degeri,
                arama_degeri
            ])

        if durum:
            query += """
                AND durum = %s
            """
            params.append(durum)

        query += """
            ORDER BY ogrenci_id;
        """

        cur.execute(query, params)
        ogrenciler = cur.fetchall()

        cur.close()
        return ogrenciler

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Öğrenciler listelenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


@router.get("/{ogrenci_id}")
def ogrenci_detay(ogrenci_id: int, current_user=Depends(get_current_user)):
    """
    ID değerine göre tek bir öğrenciyi getirir.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                ogrenci_id,
                ogrenci_no,
                ad,
                soyad,
                tc_no,
                dogum_tarihi,
                telefon,
                adres,
                kayit_tarihi,
                durum
            FROM kisi.ogrenci
            WHERE ogrenci_id = %s;
        """, (ogrenci_id,))

        ogrenci = cur.fetchone()
        cur.close()

        if not ogrenci:
            raise HTTPException(
                status_code=404,
                detail="Öğrenci bulunamadı."
            )

        return ogrenci

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Öğrenci detayı alınırken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


@router.post("/")
def ogrenci_ekle(
    ogrenci: OgrenciCreate,
    current_user=Depends(require_roles("Yönetici"))
):
    """
    Yeni öğrenci ekler.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO kisi.ogrenci (
                ogrenci_no,
                ad,
                soyad,
                tc_no,
                dogum_tarihi,
                telefon,
                adres
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING
                ogrenci_id,
                ogrenci_no,
                ad,
                soyad,
                tc_no,
                dogum_tarihi,
                telefon,
                adres,
                kayit_tarihi,
                durum;
        """, (
            ogrenci.ogrenci_no,
            ogrenci.ad,
            ogrenci.soyad,
            ogrenci.tc_no,
            ogrenci.dogum_tarihi,
            ogrenci.telefon,
            ogrenci.adres
        ))

        yeni_ogrenci = cur.fetchone()
        conn.commit()
        cur.close()

        return {
            "message": "Öğrenci başarıyla eklendi.",
            "data": yeni_ogrenci
        }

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


@router.put("/{ogrenci_id}")
def ogrenci_guncelle(
    ogrenci_id: int,
    ogrenci: OgrenciUpdate,
    current_user=Depends(require_roles("Yönetici"))
):
    """
    Mevcut öğrenciyi günceller.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE kisi.ogrenci
            SET
                ogrenci_no = %s,
                ad = %s,
                soyad = %s,
                tc_no = %s,
                dogum_tarihi = %s,
                telefon = %s,
                adres = %s,
                durum = %s
            WHERE ogrenci_id = %s
            RETURNING
                ogrenci_id,
                ogrenci_no,
                ad,
                soyad,
                tc_no,
                dogum_tarihi,
                telefon,
                adres,
                kayit_tarihi,
                durum;
        """, (
            ogrenci.ogrenci_no,
            ogrenci.ad,
            ogrenci.soyad,
            ogrenci.tc_no,
            ogrenci.dogum_tarihi,
            ogrenci.telefon,
            ogrenci.adres,
            ogrenci.durum,
            ogrenci_id
        ))

        guncellenen_ogrenci = cur.fetchone()

        if not guncellenen_ogrenci:
            conn.rollback()
            cur.close()
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek öğrenci bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Öğrenci başarıyla güncellendi.",
            "data": guncellenen_ogrenci
        }

    except HTTPException:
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


@router.delete("/{ogrenci_id}")
def ogrenci_sil(
    ogrenci_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    """
    Öğrenciyi siler.
    İlişkili kayıtlar foreign key kurallarına göre temizlenir.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM kisi.ogrenci
            WHERE ogrenci_id = %s
            RETURNING ogrenci_id, ogrenci_no, ad, soyad;
        """, (ogrenci_id,))

        silinen_ogrenci = cur.fetchone()

        if not silinen_ogrenci:
            conn.rollback()
            cur.close()
            raise HTTPException(
                status_code=404,
                detail="Silinecek öğrenci bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Öğrenci başarıyla silindi.",
            "data": silinen_ogrenci
        }

    except HTTPException:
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