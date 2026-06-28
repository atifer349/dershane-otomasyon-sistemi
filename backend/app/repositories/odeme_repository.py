def odemeleri_listele_repo(
    cur,
    rol: str,
    kullanici_id: int,
    arama=None,
    durum=None
):
    query = """
        SELECT
            od.odeme_id,
            od.ogrenci_id,
            od.veli_id,
            od.miktar,
            od.odeme_tarihi,
            od.son_odeme_tarihi AS son_tarih,
            od.durum,
            od.odeme_tipi,
            od.aciklama,

            o.ogrenci_no,
            o.ad AS ogrenci_ad,
            o.soyad AS ogrenci_soyad,

            v.ad AS veli_ad,
            v.soyad AS veli_soyad
        FROM finans.odeme od
        INNER JOIN kisi.ogrenci o
            ON od.ogrenci_id = o.ogrenci_id
        LEFT JOIN kisi.veli v
            ON od.veli_id = v.veli_id
        WHERE 1=1
    """

    params = []

    if rol == "Yönetici":
        pass

    elif rol == "Öğrenci":
        query += """
            AND od.ogrenci_id = (
                SELECT ogrenci_id
                FROM kisi.ogrenci
                WHERE kullanici_id = %s
            )
        """
        params.append(kullanici_id)

    elif rol == "Veli":
        query += """
            AND od.ogrenci_id IN (
                SELECT ov.ogrenci_id
                FROM akademik.ogrenci_veli ov
                INNER JOIN kisi.veli v
                    ON ov.veli_id = v.veli_id
                WHERE v.kullanici_id = %s
            )
        """
        params.append(kullanici_id)

    elif rol == "Öğretmen":
        query += " AND 1=0"

    if arama:
        query += """
            AND (
                o.ogrenci_no ILIKE %s OR
                o.ad ILIKE %s OR
                o.soyad ILIKE %s OR
                v.ad ILIKE %s OR
                v.soyad ILIKE %s OR
                od.odeme_tipi ILIKE %s OR
                od.durum ILIKE %s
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
        query += " AND od.durum = %s"
        params.append(durum)

    query += " ORDER BY od.odeme_id DESC;"

    cur.execute(query, params)
    return cur.fetchall()


def odeme_ekle_repo(cur, odeme):
    cur.execute("""
        INSERT INTO finans.odeme (
            ogrenci_id,
            veli_id,
            miktar,
            odeme_tarihi,
            son_odeme_tarihi,
            durum,
            odeme_tipi,
            aciklama
        )
        VALUES (
            %s,
            %s,
            %s,
            COALESCE(%s, CURRENT_DATE),
            %s,
            %s,
            %s,
            %s
        )
        RETURNING
            odeme_id,
            ogrenci_id,
            veli_id,
            miktar,
            odeme_tarihi,
            son_odeme_tarihi AS son_tarih,
            durum,
            odeme_tipi,
            aciklama;
    """, (
        odeme.ogrenci_id,
        odeme.veli_id,
        odeme.miktar,
        odeme.odeme_tarihi,
        odeme.son_tarih,
        odeme.durum,
        odeme.odeme_tipi,
        odeme.aciklama,
    ))

    return cur.fetchone()


def odeme_guncelle_repo(cur, odeme_id: int, odeme):
    cur.execute("""
        UPDATE finans.odeme
        SET
            ogrenci_id = %s,
            veli_id = %s,
            miktar = %s,
            odeme_tarihi = %s,
            son_odeme_tarihi = %s,
            durum = %s,
            odeme_tipi = %s,
            aciklama = %s
        WHERE odeme_id = %s
        RETURNING
            odeme_id,
            ogrenci_id,
            veli_id,
            miktar,
            odeme_tarihi,
            son_odeme_tarihi AS son_tarih,
            durum,
            odeme_tipi,
            aciklama;
    """, (
        odeme.ogrenci_id,
        odeme.veli_id,
        odeme.miktar,
        odeme.odeme_tarihi,
        odeme.son_tarih,
        odeme.durum,
        odeme.odeme_tipi,
        odeme.aciklama,
        odeme_id,
    ))

    return cur.fetchone()


def odeme_sil_repo(cur, odeme_id: int):
    cur.execute("""
        DELETE FROM finans.odeme
        WHERE odeme_id = %s
        RETURNING odeme_id;
    """, (odeme_id,))

    return cur.fetchone()