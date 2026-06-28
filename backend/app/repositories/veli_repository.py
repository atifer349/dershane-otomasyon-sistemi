def velileri_listele_repo(
    cur,
    rol: str,
    kullanici_id: int,
    arama=None,
    ogrenci_id=None
):
    query = """
        SELECT
            v.veli_id,
            v.kullanici_id,
            v.ad,
            v.soyad,
            v.tc_no,
            v.telefon,
            v.email,
            v.adres,

            COALESCE(
                (
                    SELECT ARRAY_AGG(ov2.ogrenci_id ORDER BY ov2.ogrenci_id)
                    FROM akademik.ogrenci_veli ov2
                    WHERE ov2.veli_id = v.veli_id
                ),
                '{}'
            ) AS ogrenci_ids,

            COALESCE(
                (
                    SELECT ARRAY_AGG(
                        o.ogrenci_no || ' - ' || o.ad || ' ' || o.soyad
                        ORDER BY o.ogrenci_id
                    )
                    FROM akademik.ogrenci_veli ov2
                    INNER JOIN kisi.ogrenci o
                        ON ov2.ogrenci_id = o.ogrenci_id
                    WHERE ov2.veli_id = v.veli_id
                ),
                '{}'
            ) AS ogrenci_adlari,

            COALESCE(
                (
                    SELECT ARRAY_AGG(
                        ov2.yakinlik
                        ORDER BY ov2.ogrenci_id
                    )
                    FROM akademik.ogrenci_veli ov2
                    WHERE ov2.veli_id = v.veli_id
                ),
                '{}'
            ) AS yakinliklar

        FROM kisi.veli v

        WHERE 1=1
    """

    params = []

    if rol == "Yönetici":
        pass

    elif rol == "Veli":
        query += """
            AND v.kullanici_id = %s
        """
        params.append(kullanici_id)

    elif rol == "Öğrenci":
        query += """
            AND v.veli_id IN (
                SELECT ov.veli_id
                FROM akademik.ogrenci_veli ov
                INNER JOIN kisi.ogrenci o
                    ON ov.ogrenci_id = o.ogrenci_id
                WHERE o.kullanici_id = %s
            )
        """
        params.append(kullanici_id)

    else:
        query += " AND 1=0"

    if ogrenci_id:
        query += """
            AND v.veli_id IN (
                SELECT ov.veli_id
                FROM akademik.ogrenci_veli ov
                WHERE ov.ogrenci_id = %s
            )
        """
        params.append(ogrenci_id)

    if arama:
        query += """
            AND (
                v.ad ILIKE %s OR
                v.soyad ILIKE %s OR
                v.tc_no ILIKE %s OR
                v.telefon ILIKE %s OR
                v.email ILIKE %s OR
                v.adres ILIKE %s OR
                EXISTS (
                    SELECT 1
                    FROM akademik.ogrenci_veli ov3
                    INNER JOIN kisi.ogrenci o3
                        ON ov3.ogrenci_id = o3.ogrenci_id
                    WHERE ov3.veli_id = v.veli_id
                      AND (
                        o3.ogrenci_no ILIKE %s OR
                        o3.ad ILIKE %s OR
                        o3.soyad ILIKE %s OR
                        ov3.yakinlik ILIKE %s
                      )
                )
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
            arama_degeri,
            arama_degeri,
            arama_degeri,
        ])

    query += " ORDER BY v.veli_id DESC;"

    cur.execute(query, params)
    return cur.fetchall()


def veli_tc_var_mi_repo(cur, tc_no: str, haric_veli_id=None):
    if not tc_no:
        return None

    query = """
        SELECT veli_id
        FROM kisi.veli
        WHERE tc_no = %s
    """

    params = [tc_no]

    if haric_veli_id is not None:
        query += " AND veli_id <> %s"
        params.append(haric_veli_id)

    query += " LIMIT 1;"

    cur.execute(query, params)
    return cur.fetchone()


def veli_email_var_mi_repo(cur, email: str, haric_veli_id=None):
    if not email:
        return None

    query = """
        SELECT veli_id
        FROM kisi.veli
        WHERE email = %s
    """

    params = [email]

    if haric_veli_id is not None:
        query += " AND veli_id <> %s"
        params.append(haric_veli_id)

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


def veli_ekle_repo(cur, veli):
    cur.execute("""
        INSERT INTO kisi.veli (
            ad,
            soyad,
            tc_no,
            telefon,
            email,
            adres
        )
        VALUES (
            %s,
            %s,
            %s,
            %s,
            %s,
            %s
        )
        RETURNING
            veli_id,
            kullanici_id,
            ad,
            soyad,
            tc_no,
            telefon,
            email,
            adres;
    """, (
        veli.ad,
        veli.soyad,
        veli.tc_no,
        veli.telefon,
        veli.email,
        veli.adres,
    ))

    return cur.fetchone()


def veli_guncelle_repo(cur, veli_id: int, veli):
    cur.execute("""
        UPDATE kisi.veli
        SET
            ad = %s,
            soyad = %s,
            tc_no = %s,
            telefon = %s,
            email = %s,
            adres = %s
        WHERE veli_id = %s
        RETURNING
            veli_id,
            kullanici_id,
            ad,
            soyad,
            tc_no,
            telefon,
            email,
            adres;
    """, (
        veli.ad,
        veli.soyad,
        veli.tc_no,
        veli.telefon,
        veli.email,
        veli.adres,
        veli_id,
    ))

    return cur.fetchone()


def veli_kullanici_email_guncelle_repo(cur, kullanici_id: int, email: str):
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


def veli_bagli_ogrenci_sayisi_repo(cur, veli_id: int):
    cur.execute("""
        SELECT COUNT(*) AS sayi
        FROM akademik.ogrenci_veli
        WHERE veli_id = %s;
    """, (veli_id,))

    return cur.fetchone()


def veli_odeme_sayisi_repo(cur, veli_id: int):
    cur.execute("""
        SELECT COUNT(*) AS sayi
        FROM finans.odeme
        WHERE veli_id = %s;
    """, (veli_id,))

    return cur.fetchone()


def veli_sil_repo(cur, veli_id: int):
    cur.execute("""
        SELECT kullanici_id
        FROM kisi.veli
        WHERE veli_id = %s
        LIMIT 1;
    """, (veli_id,))

    veli = cur.fetchone()

    if not veli:
        return None

    kullanici_id = veli["kullanici_id"]

    cur.execute("""
        DELETE FROM kisi.veli
        WHERE veli_id = %s
        RETURNING veli_id;
    """, (veli_id,))

    silinen_veli = cur.fetchone()

    if kullanici_id:
        cur.execute("""
            DELETE FROM sistem.kullanici
            WHERE kullanici_id = %s;
        """, (kullanici_id,))

    return silinen_veli