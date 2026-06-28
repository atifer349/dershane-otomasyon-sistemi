def ogrenci_profili_getir_repo(cur, kullanici_id: int):
    cur.execute("""
        SELECT
            k.kullanici_id,
            k.email AS giris_email,
            k.aktif_mi,
            r.rol_adi,

            o.ogrenci_id,
            o.ogrenci_no,
            o.ad,
            o.soyad,
            o.tc_no,
            o.dogum_tarihi,
            o.telefon,
            COALESCE(o.email, k.email) AS email,
            o.adres,
            o.kayit_tarihi,
            o.durum,

            COALESCE(
                (
                    SELECT ARRAY_AGG(
                        d.ders_adi
                        ORDER BY d.ders_adi
                    )
                    FROM akademik.ogrenci_ders od
                    INNER JOIN akademik.ders d
                        ON od.ders_id = d.ders_id
                    WHERE od.ogrenci_id = o.ogrenci_id
                      AND od.aktif_mi = TRUE
                ),
                '{}'
            ) AS dersler,

            vbil.veli_ad,
            vbil.veli_soyad,
            vbil.veli_telefon,
            vbil.veli_email,
            vbil.yakinlik_derecesi

        FROM sistem.kullanici k
        INNER JOIN sistem.rol r
            ON k.rol_id = r.rol_id
        INNER JOIN kisi.ogrenci o
            ON k.kullanici_id = o.kullanici_id

        LEFT JOIN LATERAL (
            SELECT
                v.ad AS veli_ad,
                v.soyad AS veli_soyad,
                v.telefon AS veli_telefon,
                v.email AS veli_email,
                ov.yakinlik AS yakinlik_derecesi
            FROM akademik.ogrenci_veli ov
            INNER JOIN kisi.veli v
                ON ov.veli_id = v.veli_id
            WHERE ov.ogrenci_id = o.ogrenci_id
            ORDER BY ov.ogrenci_veli_id
            LIMIT 1
        ) vbil ON TRUE

        WHERE k.kullanici_id = %s
        LIMIT 1;
    """, (kullanici_id,))

    return cur.fetchone()


def ogretmen_profili_getir_repo(cur, kullanici_id: int):
    cur.execute("""
        SELECT
            k.kullanici_id,
            k.email AS giris_email,
            k.aktif_mi,
            r.rol_adi,

            og.ogretmen_id,
            og.ad,
            og.soyad,
            og.tc_no,
            og.telefon,
            COALESCE(og.email, k.email) AS email,
            og.brans,
            og.ise_baslama_tarihi,
            og.durum,

            COALESCE(
                (
                    SELECT ARRAY_AGG(
                        d.ders_adi
                        ORDER BY d.ders_adi
                    )
                    FROM akademik.ders d
                    WHERE d.ogretmen_id = og.ogretmen_id
                      AND d.aktif_mi = TRUE
                ),
                '{}'
            ) AS verdigi_dersler

        FROM sistem.kullanici k
        INNER JOIN sistem.rol r
            ON k.rol_id = r.rol_id
        INNER JOIN kisi.ogretmen og
            ON k.kullanici_id = og.kullanici_id
        WHERE k.kullanici_id = %s
        LIMIT 1;
    """, (kullanici_id,))

    return cur.fetchone()


def veli_profili_getir_repo(cur, kullanici_id: int):
    cur.execute("""
        SELECT
            k.kullanici_id,
            k.email AS giris_email,
            k.aktif_mi,
            r.rol_adi,

            v.veli_id,
            v.ad,
            v.soyad,
            v.tc_no,
            v.telefon,
            COALESCE(v.email, k.email) AS email,
            v.adres,

            COALESCE(
                (
                    SELECT ARRAY_AGG(
                        o.ogrenci_no || ' - ' || o.ad || ' ' || o.soyad
                        ORDER BY o.ogrenci_id
                    )
                    FROM akademik.ogrenci_veli ov
                    INNER JOIN kisi.ogrenci o
                        ON ov.ogrenci_id = o.ogrenci_id
                    WHERE ov.veli_id = v.veli_id
                ),
                '{}'
            ) AS bagli_ogrenciler

        FROM sistem.kullanici k
        INNER JOIN sistem.rol r
            ON k.rol_id = r.rol_id
        INNER JOIN kisi.veli v
            ON k.kullanici_id = v.kullanici_id
        WHERE k.kullanici_id = %s
        LIMIT 1;
    """, (kullanici_id,))

    return cur.fetchone()


def yonetici_profili_getir_repo(cur, kullanici_id: int):
    cur.execute("""
        SELECT
            k.kullanici_id,
            k.email AS giris_email,
            k.aktif_mi,
            r.rol_adi,

            y.yonetici_id,
            y.ad,
            y.soyad,
            y.tc_no,
            y.telefon,
            COALESCE(y.email, k.email) AS email,
            y.gorev,
            y.durum

        FROM sistem.kullanici k
        INNER JOIN sistem.rol r
            ON k.rol_id = r.rol_id
        INNER JOIN kisi.yonetici y
            ON k.kullanici_id = y.kullanici_id
        WHERE k.kullanici_id = %s
        LIMIT 1;
    """, (kullanici_id,))

    return cur.fetchone()