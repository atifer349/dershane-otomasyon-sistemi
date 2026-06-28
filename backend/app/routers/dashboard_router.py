from fastapi import APIRouter, HTTPException, Depends
from app.database import get_connection
from app.auth.dependencies import get_current_user


router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


@router.get("/ozet")
def dashboard_ozet(current_user=Depends(get_current_user)):
    """
    Giriş yapan kullanıcının rolüne göre dashboard özet bilgilerini döndürür.

    Yönetici:
        Tüm sistem özetini görür.

    Öğretmen:
        Kendi dersleri ve kendi derslerine ait devamsızlık özetini görür.

    Öğrenci:
        Kendi ders, ödeme ve devamsızlık özetini görür.

    Veli:
        Kendi öğrencilerine ait ödeme ve devamsızlık özetini görür.
    """

    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        rol = current_user["rol_adi"]
        kullanici_id = current_user["kullanici_id"]

        if rol == "Yönetici":
            cur.execute("""
                SELECT
                    'Yönetici' AS rol,
                    (SELECT COUNT(*) FROM kisi.ogrenci) AS toplam_ogrenci,
                    (SELECT COUNT(*) FROM kisi.ogretmen) AS toplam_ogretmen,
                    (SELECT COUNT(*) FROM kisi.veli) AS toplam_veli,
                    (SELECT COUNT(*) FROM akademik.ders) AS toplam_ders,
                    (SELECT COUNT(*) FROM akademik.sube) AS toplam_sube,
                    (SELECT COUNT(*) FROM finans.odeme WHERE durum = 'Ödendi') AS odenen_odeme_sayisi,
                    (SELECT COUNT(*) FROM finans.odeme WHERE durum IN ('Bekliyor', 'Gecikti')) AS bekleyen_geciken_odeme_sayisi,
                    (SELECT COUNT(*) FROM akademik.devamsizlik WHERE durum = 'Gelmedi') AS gelmeyen_ogrenci_kaydi,
                    COALESCE((SELECT SUM(miktar) FROM finans.odeme WHERE durum = 'Ödendi'), 0) AS toplam_gelir,
                    COALESCE((SELECT SUM(miktar) FROM finans.odeme WHERE durum IN ('Bekliyor', 'Gecikti')), 0) AS bekleyen_tutar;
            """)

            ozet = cur.fetchone()
            cur.close()
            return ozet

        if rol == "Öğretmen":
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

            ogretmen_id = ogretmen["ogretmen_id"]

            cur.execute("""
                SELECT
                    'Öğretmen' AS rol,
                    (SELECT COUNT(*)
                     FROM akademik.ders
                     WHERE ogretmen_id = %s) AS toplam_ders,

                    (SELECT COUNT(DISTINCT od.ogrenci_id)
                     FROM akademik.ogrenci_ders od
                     INNER JOIN akademik.ders d
                        ON od.ders_id = d.ders_id
                     WHERE d.ogretmen_id = %s
                     AND od.aktif_mi = TRUE) AS toplam_ogrenci,

                    (SELECT COUNT(*)
                     FROM akademik.devamsizlik dv
                     INNER JOIN akademik.ders d
                        ON dv.ders_id = d.ders_id
                     WHERE d.ogretmen_id = %s) AS toplam_devamsizlik_kaydi,

                    (SELECT COUNT(*)
                     FROM akademik.devamsizlik dv
                     INNER JOIN akademik.ders d
                        ON dv.ders_id = d.ders_id
                     WHERE d.ogretmen_id = %s
                     AND dv.durum = 'Gelmedi') AS gelmeyen_ogrenci_kaydi,

                    (SELECT COUNT(*)
                     FROM akademik.devamsizlik dv
                     INNER JOIN akademik.ders d
                        ON dv.ders_id = d.ders_id
                     WHERE d.ogretmen_id = %s
                     AND dv.durum = 'Geç Geldi') AS gec_gelen_kaydi;
            """, (
                ogretmen_id,
                ogretmen_id,
                ogretmen_id,
                ogretmen_id,
                ogretmen_id
            ))

            ozet = cur.fetchone()
            cur.close()
            return ozet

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

            ogrenci_id = ogrenci["ogrenci_id"]

            cur.execute("""
                SELECT
                    'Öğrenci' AS rol,

                    (SELECT COUNT(*)
                     FROM akademik.ogrenci_ders
                     WHERE ogrenci_id = %s
                     AND aktif_mi = TRUE) AS toplam_ders,

                    (SELECT COUNT(*)
                     FROM akademik.devamsizlik
                     WHERE ogrenci_id = %s) AS toplam_devamsizlik_kaydi,

                    (SELECT COUNT(*)
                     FROM akademik.devamsizlik
                     WHERE ogrenci_id = %s
                     AND durum = 'Gelmedi') AS gelmeyen_ogrenci_kaydi,

                    (SELECT COUNT(*)
                     FROM finans.odeme
                     WHERE ogrenci_id = %s
                     AND durum = 'Ödendi') AS odenen_odeme_sayisi,

                    (SELECT COUNT(*)
                     FROM finans.odeme
                     WHERE ogrenci_id = %s
                     AND durum IN ('Bekliyor', 'Gecikti')) AS bekleyen_geciken_odeme_sayisi,

                    COALESCE((SELECT SUM(miktar)
                              FROM finans.odeme
                              WHERE ogrenci_id = %s
                              AND durum = 'Ödendi'), 0) AS toplam_odenen_tutar,

                    COALESCE((SELECT SUM(miktar)
                              FROM finans.odeme
                              WHERE ogrenci_id = %s
                              AND durum IN ('Bekliyor', 'Gecikti')), 0) AS bekleyen_tutar;
            """, (
                ogrenci_id,
                ogrenci_id,
                ogrenci_id,
                ogrenci_id,
                ogrenci_id,
                ogrenci_id,
                ogrenci_id
            ))

            ozet = cur.fetchone()
            cur.close()
            return ozet

        if rol == "Veli":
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

            veli_id = veli["veli_id"]

            cur.execute("""
                SELECT
                    'Veli' AS rol,

                    (SELECT COUNT(DISTINCT ogrenci_id)
                     FROM akademik.ogrenci_veli
                     WHERE veli_id = %s) AS toplam_ogrenci,

                    (SELECT COUNT(*)
                     FROM akademik.ogrenci_ders od
                     INNER JOIN akademik.ogrenci_veli ov
                        ON od.ogrenci_id = ov.ogrenci_id
                     WHERE ov.veli_id = %s
                     AND od.aktif_mi = TRUE) AS toplam_ders,

                    (SELECT COUNT(*)
                     FROM akademik.devamsizlik dv
                     INNER JOIN akademik.ogrenci_veli ov
                        ON dv.ogrenci_id = ov.ogrenci_id
                     WHERE ov.veli_id = %s) AS toplam_devamsizlik_kaydi,

                    (SELECT COUNT(*)
                     FROM akademik.devamsizlik dv
                     INNER JOIN akademik.ogrenci_veli ov
                        ON dv.ogrenci_id = ov.ogrenci_id
                     WHERE ov.veli_id = %s
                     AND dv.durum = 'Gelmedi') AS gelmeyen_ogrenci_kaydi,

                    (SELECT COUNT(*)
                     FROM finans.odeme od
                     INNER JOIN akademik.ogrenci_veli ov
                        ON od.ogrenci_id = ov.ogrenci_id
                     WHERE ov.veli_id = %s
                     AND od.durum = 'Ödendi') AS odenen_odeme_sayisi,

                    (SELECT COUNT(*)
                     FROM finans.odeme od
                     INNER JOIN akademik.ogrenci_veli ov
                        ON od.ogrenci_id = ov.ogrenci_id
                     WHERE ov.veli_id = %s
                     AND od.durum IN ('Bekliyor', 'Gecikti')) AS bekleyen_geciken_odeme_sayisi,

                    COALESCE((SELECT SUM(od.miktar)
                              FROM finans.odeme od
                              INNER JOIN akademik.ogrenci_veli ov
                                ON od.ogrenci_id = ov.ogrenci_id
                              WHERE ov.veli_id = %s
                              AND od.durum = 'Ödendi'), 0) AS toplam_odenen_tutar,

                    COALESCE((SELECT SUM(od.miktar)
                              FROM finans.odeme od
                              INNER JOIN akademik.ogrenci_veli ov
                                ON od.ogrenci_id = ov.ogrenci_id
                              WHERE ov.veli_id = %s
                              AND od.durum IN ('Bekliyor', 'Gecikti')), 0) AS bekleyen_tutar;
            """, (
                veli_id,
                veli_id,
                veli_id,
                veli_id,
                veli_id,
                veli_id,
                veli_id,
                veli_id
            ))

            ozet = cur.fetchone()
            cur.close()
            return ozet

        raise HTTPException(
            status_code=403,
            detail="Geçersiz rol."
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Dashboard özeti alınırken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()