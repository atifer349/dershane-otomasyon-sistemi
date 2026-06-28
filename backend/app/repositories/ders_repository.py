def dersleri_listele_repo(
    cur,
    rol: str,
    kullanici_id: int,
    arama=None,
    aktif_mi=None
):
    query = """
        SELECT
            d.ders_id,
            d.ders_kodu,
            d.ders_adi,
            d.ogretmen_id,
            d.aciklama,
            d.aktif_mi,

            og.ad AS ogretmen_ad,
            og.soyad AS ogretmen_soyad,
            og.brans AS ogretmen_brans,

            COALESCE(
                (
                    SELECT COUNT(*)
                    FROM akademik.ogrenci_ders od
                    WHERE od.ders_id = d.ders_id
                      AND od.aktif_mi = TRUE
                ),
                0
            ) AS aktif_ogrenci_sayisi

        FROM akademik.ders d

        LEFT JOIN kisi.ogretmen og
            ON d.ogretmen_id = og.ogretmen_id

        WHERE 1=1
    """

    params = []

    if rol == "Yönetici":
        pass

    elif rol == "Öğretmen":
        query += """
            AND d.ogretmen_id = (
                SELECT ogretmen_id
                FROM kisi.ogretmen
                WHERE kullanici_id = %s
                  AND durum <> 'Ayrıldı'
                LIMIT 1
            )
        """
        params.append(kullanici_id)

    elif rol == "Öğrenci":
        query += """
            AND d.ders_id IN (
                SELECT od.ders_id
                FROM akademik.ogrenci_ders od
                INNER JOIN kisi.ogrenci o
                    ON od.ogrenci_id = o.ogrenci_id
                WHERE o.kullanici_id = %s
                  AND od.aktif_mi = TRUE
                  AND o.durum <> 'Kaydı Silindi'
            )
            AND d.aktif_mi = TRUE
        """
        params.append(kullanici_id)

    elif rol == "Veli":
        query += """
            AND d.ders_id IN (
                SELECT od.ders_id
                FROM akademik.ogrenci_ders od
                INNER JOIN akademik.ogrenci_veli ov
                    ON od.ogrenci_id = ov.ogrenci_id
                INNER JOIN kisi.veli v
                    ON ov.veli_id = v.veli_id
                INNER JOIN kisi.ogrenci o
                    ON od.ogrenci_id = o.ogrenci_id
                WHERE v.kullanici_id = %s
                  AND od.aktif_mi = TRUE
                  AND o.durum <> 'Kaydı Silindi'
            )
            AND d.aktif_mi = TRUE
        """
        params.append(kullanici_id)

    else:
        query += " AND 1=0"

    if arama:
        query += """
            AND (
                d.ders_kodu ILIKE %s OR
                d.ders_adi ILIKE %s OR
                d.aciklama ILIKE %s OR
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
            arama_degeri,
            arama_degeri,
        ])

    if aktif_mi is not None:
        query += " AND d.aktif_mi = %s"
        params.append(aktif_mi)

    query += " ORDER BY d.ders_id DESC;"

    cur.execute(query, params)
    return cur.fetchall()


def ders_getir_repo(cur, ders_id: int):
    cur.execute("""
        SELECT
            ders_id,
            ders_kodu,
            ders_adi,
            ogretmen_id,
            aciklama,
            aktif_mi
        FROM akademik.ders
        WHERE ders_id = %s
        LIMIT 1;
    """, (ders_id,))

    return cur.fetchone()


def ders_kodu_var_mi_repo(cur, ders_kodu: str, haric_ders_id=None):
    query = """
        SELECT ders_id
        FROM akademik.ders
        WHERE ders_kodu = %s
          AND aktif_mi = TRUE
    """

    params = [ders_kodu]

    if haric_ders_id is not None:
        query += " AND ders_id <> %s"
        params.append(haric_ders_id)

    query += " LIMIT 1;"

    cur.execute(query, params)
    return cur.fetchone()


def ogretmen_var_mi_repo(cur, ogretmen_id: int):
    if ogretmen_id is None:
        return None

    cur.execute("""
        SELECT ogretmen_id
        FROM kisi.ogretmen
        WHERE ogretmen_id = %s
          AND durum <> 'Ayrıldı'
        LIMIT 1;
    """, (ogretmen_id,))

    return cur.fetchone()


def ders_ekle_repo(cur, ders):
    cur.execute("""
        INSERT INTO akademik.ders (
            ders_kodu,
            ders_adi,
            ogretmen_id,
            aciklama,
            aktif_mi
        )
        VALUES (
            %s,
            %s,
            %s,
            %s,
            %s
        )
        RETURNING
            ders_id,
            ders_kodu,
            ders_adi,
            ogretmen_id,
            aciklama,
            aktif_mi;
    """, (
        ders.ders_kodu,
        ders.ders_adi,
        ders.ogretmen_id,
        ders.aciklama,
        ders.aktif_mi,
    ))

    return cur.fetchone()


def ders_guncelle_repo(cur, ders_id: int, ders):
    cur.execute("""
        UPDATE akademik.ders
        SET
            ders_kodu = %s,
            ders_adi = %s,
            ogretmen_id = %s,
            aciklama = %s,
            aktif_mi = %s
        WHERE ders_id = %s
        RETURNING
            ders_id,
            ders_kodu,
            ders_adi,
            ogretmen_id,
            aciklama,
            aktif_mi;
    """, (
        ders.ders_kodu,
        ders.ders_adi,
        ders.ogretmen_id,
        ders.aciklama,
        ders.aktif_mi,
        ders_id,
    ))

    return cur.fetchone()


def ders_ogrenci_baglanti_sayisi_repo(cur, ders_id: int):
    cur.execute("""
        SELECT COUNT(*) AS sayi
        FROM akademik.ogrenci_ders
        WHERE ders_id = %s
          AND aktif_mi = TRUE;
    """, (ders_id,))

    return cur.fetchone()


def ders_ogrenci_baglantilarini_pasif_yap_repo(cur, ders_id: int):
    cur.execute("""
        UPDATE akademik.ogrenci_ders
        SET aktif_mi = FALSE
        WHERE ders_id = %s;
    """, (ders_id,))


def ders_soft_delete_repo(cur, ders_id: int):
    """
    Dersi fiziksel olarak silmez.
    Canlı sistem için soft delete uygular.

    Yapılanlar:
    - akademik.ders.aktif_mi = FALSE
    - dersin öğrenci bağlantıları aktif_mi = FALSE yapılır
    - geçmiş kayıtlar korunur
    """

    ders = ders_getir_repo(cur, ders_id)

    if not ders:
        return None

    cur.execute("""
        UPDATE akademik.ders
        SET aktif_mi = FALSE
        WHERE ders_id = %s
        RETURNING
            ders_id,
            ders_kodu,
            ders_adi,
            ogretmen_id,
            aciklama,
            aktif_mi;
    """, (ders_id,))

    pasife_alinan_ders = cur.fetchone()

    ders_ogrenci_baglantilarini_pasif_yap_repo(
        cur=cur,
        ders_id=ders_id
    )

    return pasife_alinan_ders


def ders_sil_repo(cur, ders_id: int):
    """
    Geriye uyumluluk için bırakıldı.
    Artık fiziksel DELETE yerine soft delete çalıştırır.
    """

    return ders_soft_delete_repo(cur, ders_id)