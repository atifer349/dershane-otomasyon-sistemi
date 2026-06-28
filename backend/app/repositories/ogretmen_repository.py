def ogretmenleri_listele_repo(
    cur,
    rol: str,
    kullanici_id: int,
    arama=None,
    brans=None,
    durum=None
):
    query = """
        SELECT
            og.ogretmen_id,
            og.kullanici_id,
            og.ad,
            og.soyad,
            og.tc_no,
            og.telefon,
            og.email,
            og.brans,
            og.ise_baslama_tarihi,
            og.durum,

            COALESCE(
                (
                    SELECT ARRAY_AGG(d.ders_adi ORDER BY d.ders_adi)
                    FROM akademik.ders d
                    WHERE d.ogretmen_id = og.ogretmen_id
                      AND d.aktif_mi = TRUE
                ),
                '{}'
            ) AS verdigi_dersler

        FROM kisi.ogretmen og
        WHERE 1=1
    """

    params = []

    if rol == "Yönetici":
        pass

    elif rol == "Öğretmen":
        query += """
            AND og.kullanici_id = %s
            AND og.durum <> 'Ayrıldı'
        """
        params.append(kullanici_id)

    elif rol == "Öğrenci":
        query += """
            AND og.ogretmen_id IN (
                SELECT DISTINCT d.ogretmen_id
                FROM akademik.ders d
                INNER JOIN akademik.ogrenci_ders od
                    ON d.ders_id = od.ders_id
                INNER JOIN kisi.ogrenci o
                    ON od.ogrenci_id = o.ogrenci_id
                WHERE o.kullanici_id = %s
                  AND od.aktif_mi = TRUE
                  AND d.aktif_mi = TRUE
                  AND d.ogretmen_id IS NOT NULL
            )
            AND og.durum <> 'Ayrıldı'
        """
        params.append(kullanici_id)

    elif rol == "Veli":
        query += """
            AND og.ogretmen_id IN (
                SELECT DISTINCT d.ogretmen_id
                FROM akademik.ders d
                INNER JOIN akademik.ogrenci_ders od
                    ON d.ders_id = od.ders_id
                INNER JOIN akademik.ogrenci_veli ov
                    ON od.ogrenci_id = ov.ogrenci_id
                INNER JOIN kisi.veli v
                    ON ov.veli_id = v.veli_id
                WHERE v.kullanici_id = %s
                  AND od.aktif_mi = TRUE
                  AND d.aktif_mi = TRUE
                  AND d.ogretmen_id IS NOT NULL
            )
            AND og.durum <> 'Ayrıldı'
        """
        params.append(kullanici_id)

    else:
        query += " AND 1=0"

    if arama:
        query += """
            AND (
                og.ad ILIKE %s OR
                og.soyad ILIKE %s OR
                og.tc_no ILIKE %s OR
                og.telefon ILIKE %s OR
                og.email ILIKE %s OR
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

    if brans:
        query += " AND og.brans ILIKE %s"
        params.append(f"%{brans}%")

    if durum:
        query += " AND og.durum = %s"
        params.append(durum)

    query += " ORDER BY og.ogretmen_id DESC;"

    cur.execute(query, params)
    return cur.fetchall()


def ogretmen_getir_repo(cur, ogretmen_id: int):
    cur.execute("""
        SELECT
            ogretmen_id,
            kullanici_id,
            ad,
            soyad,
            tc_no,
            telefon,
            email,
            brans,
            ise_baslama_tarihi,
            durum
        FROM kisi.ogretmen
        WHERE ogretmen_id = %s
        LIMIT 1;
    """, (ogretmen_id,))

    return cur.fetchone()


def ogretmen_tc_var_mi_repo(cur, tc_no: str, haric_ogretmen_id=None):
    if not tc_no:
        return None

    query = """
        SELECT ogretmen_id
        FROM kisi.ogretmen
        WHERE tc_no = %s
          AND durum <> 'Ayrıldı'
    """

    params = [tc_no]

    if haric_ogretmen_id is not None:
        query += " AND ogretmen_id <> %s"
        params.append(haric_ogretmen_id)

    query += " LIMIT 1;"

    cur.execute(query, params)
    return cur.fetchone()


def ogretmen_email_var_mi_repo(cur, email: str, haric_ogretmen_id=None):
    if not email:
        return None

    query = """
        SELECT ogretmen_id
        FROM kisi.ogretmen
        WHERE email = %s
          AND durum <> 'Ayrıldı'
    """

    params = [email]

    if haric_ogretmen_id is not None:
        query += " AND ogretmen_id <> %s"
        params.append(haric_ogretmen_id)

    query += " LIMIT 1;"

    cur.execute(query, params)
    return cur.fetchone()


def sistem_kullanici_email_var_mi_repo(cur, email: str, haric_kullanici_id=None):
    if not email:
        return None

    query = """
        SELECT kullanici_id
        FROM sistem.kullanici
        WHERE email = %s
    """

    params = [email]

    if haric_kullanici_id is not None:
        query += " AND kullanici_id <> %s"
        params.append(haric_kullanici_id)

    query += " LIMIT 1;"

    cur.execute(query, params)
    return cur.fetchone()


def ogretmen_kullanici_email_guncelle_repo(cur, kullanici_id: int, email: str):
    if not kullanici_id or not email:
        return None

    cur.execute("""
        UPDATE sistem.kullanici
        SET email = %s
        WHERE kullanici_id = %s
        RETURNING kullanici_id, email;
    """, (
        email,
        kullanici_id,
    ))

    return cur.fetchone()


def ogretmen_kullanici_pasif_yap_repo(cur, kullanici_id: int):
    if not kullanici_id:
        return None

    cur.execute("""
        UPDATE sistem.kullanici
        SET aktif_mi = FALSE
        WHERE kullanici_id = %s
        RETURNING kullanici_id, email, aktif_mi;
    """, (kullanici_id,))

    return cur.fetchone()


def ogretmen_derslerini_pasif_yap_repo(cur, ogretmen_id: int):
    """
    Öğretmen ayrıldığında verdiği dersler aktiften çıkarılır.
    Geçmiş kayıtlar korunur.
    """

    cur.execute("""
        UPDATE akademik.ders
        SET aktif_mi = FALSE
        WHERE ogretmen_id = %s;
    """, (ogretmen_id,))


def ogretmen_ekle_repo(cur, ogretmen):
    cur.execute("""
        INSERT INTO kisi.ogretmen (
            ad,
            soyad,
            tc_no,
            telefon,
            email,
            brans,
            ise_baslama_tarihi,
            durum
        )
        VALUES (
            %s,
            %s,
            %s,
            %s,
            %s,
            %s,
            COALESCE(%s, CURRENT_DATE),
            %s
        )
        RETURNING
            ogretmen_id,
            kullanici_id,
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
        ogretmen.ise_baslama_tarihi,
        ogretmen.durum,
    ))

    return cur.fetchone()


def ogretmen_guncelle_repo(cur, ogretmen_id: int, ogretmen):
    cur.execute("""
        UPDATE kisi.ogretmen
        SET
            ad = %s,
            soyad = %s,
            tc_no = %s,
            telefon = %s,
            email = %s,
            brans = %s,
            ise_baslama_tarihi = COALESCE(%s, ise_baslama_tarihi),
            durum = %s
        WHERE ogretmen_id = %s
        RETURNING
            ogretmen_id,
            kullanici_id,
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
        ogretmen.ise_baslama_tarihi,
        ogretmen.durum,
        ogretmen_id,
    ))

    return cur.fetchone()


def ogretmen_soft_delete_repo(cur, ogretmen_id: int):
    """
    Öğretmeni fiziksel olarak silmez.
    Canlı sistem için soft delete uygular.

    Yapılanlar:
    - kisi.ogretmen.durum = 'Ayrıldı'
    - öğretmenin sistem kullanıcısı aktif_mi = FALSE
    - öğretmenin aktif dersleri pasif yapılır
    - geçmiş ders/ödeme/devamsızlık kayıtları korunur
    """

    ogretmen = ogretmen_getir_repo(cur, ogretmen_id)

    if not ogretmen:
        return None

    cur.execute("""
        UPDATE kisi.ogretmen
        SET durum = 'Ayrıldı'
        WHERE ogretmen_id = %s
        RETURNING
            ogretmen_id,
            kullanici_id,
            ad,
            soyad,
            email,
            brans,
            durum;
    """, (ogretmen_id,))

    ayrilan_ogretmen = cur.fetchone()

    if ogretmen["kullanici_id"]:
        ogretmen_kullanici_pasif_yap_repo(
            cur=cur,
            kullanici_id=ogretmen["kullanici_id"]
        )

    ogretmen_derslerini_pasif_yap_repo(
        cur=cur,
        ogretmen_id=ogretmen_id
    )

    return ayrilan_ogretmen


def ogretmen_sil_repo(cur, ogretmen_id: int):
    """
    Geriye uyumluluk için bırakıldı.
    Artık fiziksel silme yerine soft delete çalıştırır.
    """

    return ogretmen_soft_delete_repo(cur, ogretmen_id)