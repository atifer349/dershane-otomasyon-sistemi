from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date

from app.auth.dependencies import get_current_user, require_roles

from app.database import get_connection


router = APIRouter(
    prefix="/api/ogretmenler",
    tags=["Öğretmenler"]
)


class OgretmenCreate(BaseModel):
    ad: str = Field(..., min_length=2, max_length=50)
    soyad: str = Field(..., min_length=2, max_length=50)
    tc_no: Optional[str] = Field(None, min_length=11, max_length=11)
    telefon: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, max_length=100)
    brans: Optional[str] = Field(None, max_length=100)


class OgretmenUpdate(BaseModel):
    ad: str = Field(..., min_length=2, max_length=50)
    soyad: str = Field(..., min_length=2, max_length=50)
    tc_no: Optional[str] = Field(None, min_length=11, max_length=11)
    telefon: Optional[str] = Field(None, max_length=20)
    email: Optional[str] = Field(None, max_length=100)
    brans: Optional[str] = Field(None, max_length=100)
    durum: str = Field(..., max_length=20)


@router.get("/")
def ogretmenleri_listele(
    arama: str | None = Query(default=None),
    brans: str | None = Query(default=None),
    durum: str | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    """
    Öğretmenleri listeler.
    Arama, branş ve durum filtresi uygulanabilir.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        query = """
            SELECT
                ogretmen_id,
                ad,
                soyad,
                tc_no,
                telefon,
                email,
                brans,
                ise_baslama_tarihi,
                durum
            FROM kisi.ogretmen
            WHERE 1=1
        """

        params = []

        rol = current_user["rol_adi"]
        kullanici_id = current_user["kullanici_id"]

        if rol == "Öğretmen":
            query += " AND ogretmen_id = (SELECT ogretmen_id FROM kisi.ogretmen WHERE kullanici_id = %s)"
            params.append(kullanici_id)

        elif rol == "Yönetici":
            pass

        elif rol in ("Öğrenci", "Veli"):
            query += """
                AND ogretmen_id IN (
                    SELECT DISTINCT d.ogretmen_id
                    FROM akademik.ders d
                    INNER JOIN akademik.ogrenci_ders od
                        ON d.ders_id = od.ders_id
                    WHERE od.aktif_mi = TRUE
                )
            """

        else:
            raise HTTPException(
                status_code=403,
                detail="Geçersiz rol."
            )

        if arama:
            query += """
                AND (
                    ad ILIKE %s OR
                    soyad ILIKE %s OR
                    tc_no ILIKE %s OR
                    telefon ILIKE %s OR
                    email ILIKE %s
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

        if brans:
            query += " AND brans ILIKE %s"
            params.append(f"%{brans}%")

        if durum:
            query += " AND durum = %s"
            params.append(durum)

        query += " ORDER BY ogretmen_id;"

        cur.execute(query, params)
        ogretmenler = cur.fetchall()
        cur.close()

        return ogretmenler

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Öğretmenler listelenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


@router.get("/{ogretmen_id}")
def ogretmen_detay(ogretmen_id: int, current_user=Depends(get_current_user)):
    """
    ID değerine göre tek öğretmen getirir.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                ogretmen_id,
                ad,
                soyad,
                tc_no,
                telefon,
                email,
                brans,
                ise_baslama_tarihi,
                durum
            FROM kisi.ogretmen
            WHERE ogretmen_id = %s;
        """, (ogretmen_id,))

        ogretmen = cur.fetchone()
        cur.close()

        if not ogretmen:
            raise HTTPException(
                status_code=404,
                detail="Öğretmen bulunamadı."
            )

        return ogretmen

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Öğretmen detayı alınırken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


@router.post("/")
def ogretmen_ekle(
    ogretmen: OgretmenCreate,
    current_user=Depends(require_roles("Yönetici"))
):
    """
    Yeni öğretmen ekler.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO kisi.ogretmen (
                ad,
                soyad,
                tc_no,
                telefon,
                email,
                brans
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING
                ogretmen_id,
                ad,
                soyad,
                tc_no,
                telefon,
                email,
                brans,
                ise_baslama_tarihi,
                durum;
        """, (
            ogretmen.ad,
            ogretmen.soyad,
            ogretmen.tc_no,
            ogretmen.telefon,
            ogretmen.email,
            ogretmen.brans
        ))

        yeni_ogretmen = cur.fetchone()
        conn.commit()
        cur.close()

        return {
            "message": "Öğretmen başarıyla eklendi.",
            "data": yeni_ogretmen
        }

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


@router.put("/{ogretmen_id}")
def ogretmen_guncelle(
    ogretmen_id: int,
    ogretmen: OgretmenUpdate,
    current_user=Depends(require_roles("Yönetici"))
):
    """
    Var olan öğretmeni günceller.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE kisi.ogretmen
            SET
                ad = %s,
                soyad = %s,
                tc_no = %s,
                telefon = %s,
                email = %s,
                brans = %s,
                durum = %s
            WHERE ogretmen_id = %s
            RETURNING
                ogretmen_id,
                ad,
                soyad,
                tc_no,
                telefon,
                email,
                brans,
                ise_baslama_tarihi,
                durum;
        """, (
            ogretmen.ad,
            ogretmen.soyad,
            ogretmen.tc_no,
            ogretmen.telefon,
            ogretmen.email,
            ogretmen.brans,
            ogretmen.durum,
            ogretmen_id
        ))

        guncellenen_ogretmen = cur.fetchone()

        if not guncellenen_ogretmen:
            conn.rollback()
            cur.close()
            raise HTTPException(
                status_code=404,
                detail="Güncellenecek öğretmen bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Öğretmen başarıyla güncellendi.",
            "data": guncellenen_ogretmen
        }

    except HTTPException:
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


@router.delete("/{ogretmen_id}")
def ogretmen_sil(
    ogretmen_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    """
    Öğretmeni siler.
    Eğer öğretmene bağlı ders varsa foreign key davranışına göre derslerdeki ogretmen_id NULL olur.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM kisi.ogretmen
            WHERE ogretmen_id = %s
            RETURNING ogretmen_id, ad, soyad;
        """, (ogretmen_id,))

        silinen_ogretmen = cur.fetchone()

        if not silinen_ogretmen:
            conn.rollback()
            cur.close()
            raise HTTPException(
                status_code=404,
                detail="Silinecek öğretmen bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Öğretmen başarıyla silindi.",
            "data": silinen_ogretmen
        }

    except HTTPException:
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