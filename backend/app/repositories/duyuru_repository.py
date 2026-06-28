def duyurulari_listele_repo(
    cur,
    rol: str,
    rol_id: int,
    arama=None,
    aktif_mi=None,
    hedef_rol_id=None
):
    query = """
        SELECT
            d.duyuru_id,
            d.baslik,
            d.icerik,
            d.yayin_tarihi,
            d.aktif_mi,

            COALESCE(
                ARRAY_AGG(dr.rol_id) FILTER (WHERE dr.rol_id IS NOT NULL),
                '{}'
            ) AS hedef_rol_ids,

            CASE
                WHEN COUNT(dr.rol_id) = 0 THEN 'Tümü'
                ELSE STRING_AGG(r.rol_adi, ', ')
            END AS hedef_rol
        FROM iletisim.duyuru d
        LEFT JOIN iletisim.duyuru_rol dr
            ON d.duyuru_id = dr.duyuru_id
        LEFT JOIN sistem.rol r
            ON dr.rol_id = r.rol_id
        WHERE 1=1
    """

    params = []

    if rol == "Yönetici":
        if aktif_mi is not None:
            query += " AND d.aktif_mi = %s"
            params.append(aktif_mi)

        if hedef_rol_id is not None:
            query += """
                AND EXISTS (
                    SELECT 1
                    FROM iletisim.duyuru_rol dr_filtre
                    WHERE dr_filtre.duyuru_id = d.duyuru_id
                    AND dr_filtre.rol_id = %s
                )
            """
            params.append(hedef_rol_id)

    else:
        query += """
            AND d.aktif_mi = TRUE
            AND (
                NOT EXISTS (
                    SELECT 1
                    FROM iletisim.duyuru_rol dr_kontrol
                    WHERE dr_kontrol.duyuru_id = d.duyuru_id
                )
                OR EXISTS (
                    SELECT 1
                    FROM iletisim.duyuru_rol dr_kontrol
                    WHERE dr_kontrol.duyuru_id = d.duyuru_id
                    AND dr_kontrol.rol_id = %s
                )
            )
        """
        params.append(rol_id)

    if arama:
        query += """
            AND (
                d.baslik ILIKE %s OR
                d.icerik ILIKE %s OR
                r.rol_adi ILIKE %s
            )
        """
        arama_degeri = f"%{arama}%"
        params.extend([
            arama_degeri,
            arama_degeri,
            arama_degeri
        ])

    query += """
        GROUP BY
            d.duyuru_id,
            d.baslik,
            d.icerik,
            d.yayin_tarihi,
            d.aktif_mi
        ORDER BY d.yayin_tarihi DESC NULLS LAST, d.duyuru_id DESC;
    """

    cur.execute(query, params)
    return cur.fetchall()

def duyuru_detay_repo(cur, duyuru_id: int, rol: str, rol_id: int):
    query = """
        SELECT
            d.duyuru_id,
            d.baslik,
            d.icerik,
            d.yayin_tarihi,
            d.aktif_mi,

            COALESCE(
                ARRAY_AGG(dr.rol_id) FILTER (WHERE dr.rol_id IS NOT NULL),
                '{}'
            ) AS hedef_rol_ids,

            CASE
                WHEN COUNT(dr.rol_id) = 0 THEN 'Tümü'
                ELSE STRING_AGG(r.rol_adi, ', ')
            END AS hedef_rol
        FROM iletisim.duyuru d
        LEFT JOIN iletisim.duyuru_rol dr
            ON d.duyuru_id = dr.duyuru_id
        LEFT JOIN sistem.rol r
            ON dr.rol_id = r.rol_id
        WHERE d.duyuru_id = %s
    """

    params = [duyuru_id]

    if rol != "Yönetici":
        query += """
            AND d.aktif_mi = TRUE
            AND (
                NOT EXISTS (
                    SELECT 1
                    FROM iletisim.duyuru_rol dr_kontrol
                    WHERE dr_kontrol.duyuru_id = d.duyuru_id
                )
                OR EXISTS (
                    SELECT 1
                    FROM iletisim.duyuru_rol dr_kontrol
                    WHERE dr_kontrol.duyuru_id = d.duyuru_id
                    AND dr_kontrol.rol_id = %s
                )
            )
        """
        params.append(rol_id)

    query += """
        GROUP BY
            d.duyuru_id,
            d.baslik,
            d.icerik,
            d.yayin_tarihi,
            d.aktif_mi;
    """

    cur.execute(query, params)
    return cur.fetchone()

def duyuru_ekle_repo(cur, duyuru):
    cur.execute("""
        INSERT INTO iletisim.duyuru (
            baslik,
            icerik,
            yayin_tarihi,
            aktif_mi
        )
        VALUES (
            %s,
            %s,
            COALESCE(%s, CURRENT_DATE),
            %s
        )
        RETURNING
            duyuru_id,
            baslik,
            icerik,
            yayin_tarihi,
            aktif_mi;
    """, (
        duyuru.baslik,
        duyuru.icerik,
        duyuru.yayin_tarihi,
        duyuru.aktif_mi
    ))

    yeni_duyuru = cur.fetchone()
    duyuru_id = yeni_duyuru["duyuru_id"]

    for rol_id in duyuru.hedef_rol_ids:
        cur.execute("""
            INSERT INTO iletisim.duyuru_rol (
                duyuru_id,
                rol_id
            )
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING;
        """, (duyuru_id, rol_id))

    return yeni_duyuru

def duyuru_guncelle_repo(cur, duyuru_id: int, duyuru):
    cur.execute("""
        UPDATE iletisim.duyuru
        SET
            baslik = %s,
            icerik = %s,
            yayin_tarihi = COALESCE(%s, yayin_tarihi),
            aktif_mi = %s
        WHERE duyuru_id = %s
        RETURNING
            duyuru_id,
            baslik,
            icerik,
            yayin_tarihi,
            aktif_mi;
    """, (
        duyuru.baslik,
        duyuru.icerik,
        duyuru.yayin_tarihi,
        duyuru.aktif_mi,
        duyuru_id
    ))

    guncellenen_duyuru = cur.fetchone()

    if not guncellenen_duyuru:
        return None

    cur.execute("""
        DELETE FROM iletisim.duyuru_rol
        WHERE duyuru_id = %s;
    """, (duyuru_id,))

    for rol_id in duyuru.hedef_rol_ids:
        cur.execute("""
            INSERT INTO iletisim.duyuru_rol (
                duyuru_id,
                rol_id
            )
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING;
        """, (duyuru_id, rol_id))

    return guncellenen_duyuru

def duyuru_sil_repo(cur, duyuru_id: int):
    cur.execute("""
        DELETE FROM iletisim.duyuru
        WHERE duyuru_id = %s
        RETURNING duyuru_id, baslik;
    """, (duyuru_id,))

    return cur.fetchone()