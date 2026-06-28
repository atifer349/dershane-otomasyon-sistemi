from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel, Field
from typing import Optional

from fastapi import Depends
from app.auth.dependencies import get_current_user, require_roles

from app.database import get_connection


router = APIRouter(
    prefix="/api/dersler",
    tags=["Dersler"]
)


class DersCreate(BaseModel):
    ogretmen_id: Optional[int] = None
    ders_adi: str = Field(..., min_length=2, max_length=100)
    ders_kodu: Optional[str] = Field(None, max_length=20)
    aciklama: Optional[str] = None


class DersUpdate(BaseModel):
    ogretmen_id: Optional[int] = None
    ders_adi: str = Field(..., min_length=2, max_length=100)
    ders_kodu: Optional[str] = Field(None, max_length=20)
    aciklama: Optional[str] = None
    aktif_mi: bool = True


@router.get("/")
def dersleri_listele(
    arama: str | None = Query(default=None),
    aktif_mi: bool | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        query = """
            SELECT
                d.ders_id,
                d.ogretmen_id,
                d.ders_adi,
                d.ders_kodu,
                d.aciklama,
                d.aktif_mi,
                og.ad AS ogretmen_ad,
                og.soyad AS ogretmen_soyad,
                og.brans AS ogretmen_brans
            FROM akademik.ders d
            LEFT JOIN kisi.ogretmen og
                ON d.ogretmen_id = og.ogretmen_id
            WHERE 1=1
        """

        params = []

        rol = current_user["rol_adi"]
        kullanici_id = current_user["kullanici_id"]

        if rol == "Yönetici":
            pass

        elif rol == "Öğretmen":
            cur.execute("""
                SELECT ogretmen_id
                FROM kisi.ogretmen
                WHERE kullanici_id = %s;
            """, (kullanici_id,))

            ogretmen = cur.fetchone()

            if not ogretmen:
                raise HTTPException(
                    status_code=403,
                    detail="Öğretmen profiliniz bulunamadı."
                )

            query += " AND d.ogretmen_id = %s"
            params.append(ogretmen["ogretmen_id"])

        elif rol == "Öğrenci":
            cur.execute("""
                SELECT ogrenci_id
                FROM kisi.ogrenci
                WHERE kullanici_id = %s;
            """, (kullanici_id,))

            ogrenci = cur.fetchone()

            if not ogrenci:
                raise HTTPException(
                    status_code=403,
                    detail="Öğrenci profiliniz bulunamadı."
                )

            query += """
                AND d.ders_id IN (
                    SELECT od.ders_id
                    FROM akademik.ogrenci_ders od
                    WHERE od.ogrenci_id = %s
                    AND od.aktif_mi = TRUE
                )
            """
            params.append(ogrenci["ogrenci_id"])

        elif rol == "Veli":
            cur.execute("""
                SELECT veli_id
                FROM kisi.veli
                WHERE kullanici_id = %s;
            """, (kullanici_id,))

            veli = cur.fetchone()

            if not veli:
                raise HTTPException(
                    status_code=403,
                    detail="Veli profiliniz bulunamadı."
                )

            query += """
                AND d.ders_id IN (
                    SELECT od.ders_id
                    FROM akademik.ogrenci_ders od
                    INNER JOIN akademik.ogrenci_veli ov
                        ON od.ogrenci_id = ov.ogrenci_id
                    WHERE ov.veli_id = %s
                    AND od.aktif_mi = TRUE
                )
            """
            params.append(veli["veli_id"])

        else:
            raise HTTPException(
                status_code=403,
                detail="Geçersiz rol."
            )

        if arama:
            query += """
                AND (
                    d.ders_adi ILIKE %s OR
                    d.ders_kodu ILIKE %s OR
                    og.ad ILIKE %s OR
                    og.soyad ILIKE %s OR
                    og.brans ILIKE %s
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

        if aktif_mi is not None:
            query += " AND d.aktif_mi = %s"
            params.append(aktif_mi)

        query += " ORDER BY d.ders_id;"

        cur.execute(query, params)
        dersler = cur.fetchall()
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

@router.get("/{ders_id}")
def ders_detay(ders_id: int):
    """
    ID değerine göre tek ders getirir.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                d.ders_id,
                d.ogretmen_id,
                d.ders_adi,
                d.ders_kodu,
                d.aciklama,
                d.aktif_mi,
                og.ad AS ogretmen_ad,
                og.soyad AS ogretmen_soyad,
                og.brans AS ogretmen_brans
            FROM akademik.ders d
            LEFT JOIN kisi.ogretmen og
                ON d.ogretmen_id = og.ogretmen_id
            WHERE d.ders_id = %s;
        """, (ders_id,))

        ders = cur.fetchone()
        cur.close()

        if not ders:
            raise HTTPException(
                status_code=404,
                detail="Ders bulunamadı."
            )

        return ders

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ders detayı alınırken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


@router.post("/")
def ders_ekle(
    ders: DersCreate,
    current_user=Depends(require_roles("Yönetici"))
):
    """
    Yeni ders ekler.
    Ders ister öğretmensiz ister öğretmen atanmış şekilde oluşturulabilir.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO akademik.ders (
                ogretmen_id,
                ders_adi,
                ders_kodu,
                aciklama
            )
            VALUES (%s, %s, %s, %s)
            RETURNING
                ders_id,
                ogretmen_id,
                ders_adi,
                ders_kodu,
                aciklama,
                aktif_mi;
        """, (
            ders.ogretmen_id,
            ders.ders_adi,
            ders.ders_kodu,
            ders.aciklama
        ))

        yeni_ders = cur.fetchone()
        conn.commit()
        cur.close()

        return {
            "message": "Ders başarıyla eklendi.",
            "data": yeni_ders
        }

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


@router.put("/{ders_id}")
def ders_guncelle(
    ders_id: int,
    ders: DersUpdate,
    current_user=Depends(require_roles("Yönetici"))
):
    """
    Var olan dersi günceller.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE akademik.ders
            SET
                ogretmen_id = %s,
                ders_adi = %s,
                ders_kodu = %s,
                aciklama = %s,
                aktif_mi = %s
            WHERE ders_id = %s
            RETURNING
                ders_id,
                ogretmen_id,
                ders_adi,
                ders_kodu,
                aciklama,
                aktif_mi;
        """, (
            ders.ogretmen_id,
            ders.ders_adi,
            ders.ders_kodu,
            ders.aciklama,
            ders.aktif_mi,
            ders_id
        ))

        guncellenen_ders = cur.fetchone()

        if not guncellenen_ders:
            conn.rollback()
            cur.close()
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


@router.delete("/{ders_id}")
def ders_sil(
    ders_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    """
    Dersi siler.
    Eğer bu derse bağlı öğrenci_ders veya devamsızlık kayıtları varsa
    foreign key cascade kurallarına göre ilişkili kayıtlar da etkilenebilir.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM akademik.ders
            WHERE ders_id = %s
            RETURNING ders_id, ders_adi, ders_kodu;
        """, (ders_id,))

        silinen_ders = cur.fetchone()

        if not silinen_ders:
            conn.rollback()
            cur.close()
            raise HTTPException(
                status_code=404,
                detail="Silinecek ders bulunamadı."
            )

        conn.commit()
        cur.close()

        return {
            "message": "Ders başarıyla silindi.",
            "data": silinen_ders
        }

    except HTTPException:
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