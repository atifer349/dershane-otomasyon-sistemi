from datetime import date
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel, Field

from fastapi import Depends
from app.auth.dependencies import get_current_user, require_roles

from app.database import get_connection


router = APIRouter(
    prefix="/api/devamsizliklar",
    tags=["Devamsızlık"]
)


class DevamsizlikCreate(BaseModel):
    ogrenci_id: int
    ders_id: int
    ogretmen_id: Optional[int] = None
    tarih: date
    durum: str = Field(..., max_length=20)
    aciklama: Optional[str] = None


class DevamsizlikUpdate(BaseModel):
    ogrenci_id: int
    ders_id: int
    ogretmen_id: Optional[int] = None
    tarih: date
    durum: str = Field(..., max_length=20)
    aciklama: Optional[str] = None


@router.get("/")
def devamsizliklari_listele(
    arama: str | None = Query(default=None),
    durum: str | None = Query(default=None),
    tarih: date | None = Query(default=None),
    ogrenci_id: int | None = Query(default=None),
    ders_id: int | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    """
    Devamsızlık kayıtlarını listeler.

    Rol bazlı erişim:
    - Yönetici: tüm devamsızlık kayıtlarını görür.
    - Öğrenci: sadece kendi devamsızlıklarını görür.
    - Veli: sadece bağlı olduğu öğrencilerin devamsızlıklarını görür.
    - Öğretmen: sadece kendi derslerine ait devamsızlıkları görür.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        query = """
            SELECT
                dv.devamsizlik_id,
                dv.ogrenci_id,
                dv.ders_id,
                dv.ogretmen_id,
                dv.tarih,
                dv.durum,
                dv.aciklama,

                o.ogrenci_no,
                o.ad AS ogrenci_ad,
                o.soyad AS ogrenci_soyad,

                d.ders_adi,
                d.ders_kodu,

                og.ad AS ogretmen_ad,
                og.soyad AS ogretmen_soyad
            FROM akademik.devamsizlik dv
            INNER JOIN kisi.ogrenci o
                ON dv.ogrenci_id = o.ogrenci_id
            INNER JOIN akademik.ders d
                ON dv.ders_id = d.ders_id
            LEFT JOIN kisi.ogretmen og
                ON dv.ogretmen_id = og.ogretmen_id
            WHERE 1=1
        """

        params = []

        rol = current_user["rol_adi"]
        kullanici_id = current_user["kullanici_id"]

        if rol == "Öğrenci":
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

            query += " AND dv.ogrenci_id = %s"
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
                AND dv.ogrenci_id IN (
                    SELECT ogrenci_id
                    FROM akademik.ogrenci_veli
                    WHERE veli_id = %s
                )
            """
            params.append(veli["veli_id"])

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

            query += """
                AND dv.ders_id IN (
                    SELECT ders_id
                    FROM akademik.ders
                    WHERE ogretmen_id = %s
                )
            """
            params.append(ogretmen["ogretmen_id"])

        elif rol == "Yönetici":
            if ogrenci_id:
                query += " AND dv.ogrenci_id = %s"
                params.append(ogrenci_id)

            if ders_id:
                query += " AND dv.ders_id = %s"
                params.append(ders_id)

        else:
            raise HTTPException(
                status_code=403,
                detail="Geçersiz rol."
            )

        if arama:
            query += """
                AND (
                    o.ogrenci_no ILIKE %s OR
                    o.ad ILIKE %s OR
                    o.soyad ILIKE %s OR
                    d.ders_adi ILIKE %s OR
                    d.ders_kodu ILIKE %s OR
                    og.ad ILIKE %s OR
                    og.soyad ILIKE %s
                )
            """
            arama_degeri = f"%{arama}%"
            params.extend([
                arama_degeri,
                arama_degeri,
                arama_degeri,
                arama_degeri,
                arama_degeri,
                arama_degeri,
                arama_degeri,
            ])

        if durum:
            query += " AND dv.durum = %s"
            params.append(durum)

        if tarih:
            query += " AND dv.tarih = %s"
            params.append(tarih)

        query += " ORDER BY dv.tarih DESC, dv.devamsizlik_id DESC;"

        cur.execute(query, params)
        devamsizliklar = cur.fetchall()
        cur.close()

        return devamsizliklar

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Devamsızlık kayıtları listelenirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()

@router.get("/{devamsizlik_id}")
def devamsizlik_detay(devamsizlik_id: int):
    """
    ID değerine göre tek devamsızlık kaydı getirir.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                dv.devamsizlik_id,
                dv.ogrenci_id,
                dv.ders_id,
                dv.ogretmen_id,
                dv.tarih,
                dv.durum,
                dv.aciklama,

                o.ogrenci_no,
                o.ad AS ogrenci_ad,
                o.soyad AS ogrenci_soyad,

                d.ders_adi,
                d.ders_kodu,

                og.ad AS ogretmen_ad,
                og.soyad AS ogretmen_soyad
            FROM akademik.devamsizlik dv
            INNER JOIN kisi.ogrenci o
                ON dv.ogrenci_id = o.ogrenci_id
            INNER JOIN akademik.ders d
                ON dv.ders_id = d.ders_id
            LEFT JOIN kisi.ogretmen og
                ON dv.ogretmen_id = og.ogretmen_id
            WHERE dv.devamsizlik_id = %s;
        """, (devamsizlik_id,))

        devamsizlik = cur.fetchone()
        cur.close()

        if not devamsizlik:
            raise HTTPException(
                status_code=404,
                detail="Devamsızlık kaydı bulunamadı."
            )

        return devamsizlik

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Devamsızlık detayı alınırken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()


@router.post("/")
def devamsizlik_ekle(
    devamsizlik: DevamsizlikCreate,
    current_user=Depends(require_roles("Yönetici", "Öğretmen"))
):
    """
    Yeni devamsızlık kaydı ekler.
    Aynı öğrenci, aynı ders ve aynı tarih için ikinci kayıt eklenemez.
    Çünkü veritabanında UNIQUE (ogrenci_id, ders_id, tarih) constraint vardır.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        if current_user["rol_adi"] == "Öğretmen":
            cur.execute("""
                SELECT ogretmen_id
                FROM kisi.ogretmen
                WHERE kullanici_id = %s;
            """, (current_user["kullanici_id"],))

            ogretmen = cur.fetchone()

            if not ogretmen:
                raise HTTPException(
                    status_code=403,
                    detail="Öğretmen profiliniz bulunamadı."
                )

            cur.execute("""
                SELECT ders_id
                FROM akademik.ders
                WHERE ders_id = %s
                AND ogretmen_id = %s;
            """, (devamsizlik.ders_id, ogretmen["ogretmen_id"]))

            ders_yetkisi = cur.fetchone()

            if not ders_yetkisi:
                raise HTTPException(
                    status_code=403,
                    detail="Sadece kendi dersleriniz için devamsızlık kaydı girebilirsiniz."
                )

            devamsizlik.ogretmen_id = ogretmen["ogretmen_id"]

        cur.execute("""
            INSERT INTO akademik.devamsizlik (
                ogrenci_id,
                ders_id,
                ogretmen_id,
                tarih,
                durum,
                aciklama
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING
                devamsizlik_id,
                ogrenci_id,
                ders_id,
                ogretmen_id,
                tarih,
                durum,
                aciklama;
        """, (
            devamsizlik.ogrenci_id,
            devamsizlik.ders_id,
            devamsizlik.ogretmen_id,
            devamsizlik.tarih,
            devamsizlik.durum,
            devamsizlik.aciklama
        ))

        yeni_devamsizlik = cur.fetchone()
        conn.commit()
        cur.close()

        return {
            "message": "Devamsızlık kaydı başarıyla eklendi.",
            "data": yeni_devamsizlik
        }

    except Exception as e:
        if conn:
            conn.rollback()

        hata_mesaji = str(e)

        if "uq_devamsizlik_kaydi" in hata_mesaji:
            raise HTTPException(
                status_code=400,
                detail="Bu öğrenci için aynı ders ve tarihte zaten devamsızlık kaydı var."
            )

        raise HTTPException(
            status_code=500,
            detail=f"Devamsızlık kaydı eklenirken hata oluştu: {hata_mesaji}"
        )

    finally:
        if conn:
            conn.close()


@router.put("/{devamsizlik_id}")
def devamsizlik_guncelle(
    devamsizlik_id: int,
    devamsizlik: DevamsizlikUpdate,
    current_user=Depends(require_roles("Yönetici", "Öğretmen"))
):
    """
    Var olan devamsızlık kaydını günceller.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        if current_user["rol_adi"] == "Öğretmen":
            cur.execute("""
                SELECT ogretmen_id
                FROM kisi.ogretmen
                WHERE kullanici_id = %s;
            """, (current_user["kullanici_id"],))

            ogretmen = cur.fetchone()

            if not ogretmen:
                raise HTTPException(
                    status_code=403,
                    detail="Öğretmen profiliniz bulunamadı."
                )

            cur.execute("""
                SELECT ders_id
                FROM akademik.ders
                WHERE ders_id = %s
                AND ogretmen_id = %s;
            """, (devamsizlik.ders_id, ogretmen["ogretmen_id"]))

            ders_yetkisi = cur.fetchone()

            if not ders_yetkisi:
                raise HTTPException(
                    status_code=403,
                    detail="Sadece kendi dersleriniz için devamsızlık kaydı güncelleyebilirsiniz."
                )

            devamsizlik.ogretmen_id = ogretmen["ogretmen_id"]        

        cur.execute("""
            UPDATE akademik.devamsizlik
            SET
                ogrenci_id = %s,
                ders_id = %s,
                ogretmen_id = %s,
                tarih = %s,
                durum = %s,
                aciklama = %s
            WHERE devamsizlik_id = %s
            RETURNING
                devamsizlik_id,
                ogrenci_id,
                ders_id,
                ogretmen_id,
                tarih,
                durum,
                aciklama;
        """, (
            devamsizlik.ogrenci_id,
            devamsizlik.ders_id,
            devamsizlik.ogretmen_id,
            devamsizlik.tarih,
            devamsizlik.durum,
            devamsizlik.aciklama,
            devamsizlik_id
        ))

        guncellenen_devamsizlik = cur.fetchone()

        if not guncellenen_devamsizlik:
            conn.rollback()
            cur.close()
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
        raise

    except Exception as e:
        if conn:
            conn.rollback()

        hata_mesaji = str(e)

        if "uq_devamsizlik_kaydi" in hata_mesaji:
            raise HTTPException(
                status_code=400,
                detail="Bu öğrenci için aynı ders ve tarihte zaten devamsızlık kaydı var."
            )

        raise HTTPException(
            status_code=500,
            detail=f"Devamsızlık kaydı güncellenirken hata oluştu: {hata_mesaji}"
        )

    finally:
        if conn:
            conn.close()


@router.delete("/{devamsizlik_id}")
def devamsizlik_sil(
    devamsizlik_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    """
    Devamsızlık kaydını siler.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM akademik.devamsizlik
            WHERE devamsizlik_id = %s
            RETURNING devamsizlik_id, ogrenci_id, ders_id, tarih, durum;
        """, (devamsizlik_id,))

        silinen_devamsizlik = cur.fetchone()

        if not silinen_devamsizlik:
            conn.rollback()
            cur.close()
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
        raise

    except Exception as e:
        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Devamsızlık kaydı silinirken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()