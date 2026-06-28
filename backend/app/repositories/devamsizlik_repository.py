def devamsizliklari_listele_repo(
    cur,
    rol: str,
    kullanici_id: int,
    arama=None,
    durum=None,
    tarih=None
):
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

            d.ders_kodu,
            d.ders_adi,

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

    if rol == "Yönetici":
        pass

    elif rol == "Öğretmen":
        query += """
            AND dv.ders_id IN (
                SELECT d2.ders_id
                FROM akademik.ders d2
                INNER JOIN kisi.ogretmen og2
                    ON d2.ogretmen_id = og2.ogretmen_id
                WHERE og2.kullanici_id = %s
            )
        """
        params.append(kullanici_id)

    elif rol == "Öğrenci":
        query += """
            AND dv.ogrenci_id = (
                SELECT ogrenci_id
                FROM kisi.ogrenci
                WHERE kullanici_id = %s
            )
        """
        params.append(kullanici_id)

    elif rol == "Veli":
        query += """
            AND dv.ogrenci_id IN (
                SELECT ov.ogrenci_id
                FROM akademik.ogrenci_veli ov
                INNER JOIN kisi.veli v
                    ON ov.veli_id = v.veli_id
                WHERE v.kullanici_id = %s
            )
        """
        params.append(kullanici_id)

    else:
        query += " AND 1=0"

    if arama:
        query += """
            AND (
                o.ogrenci_no ILIKE %s OR
                o.ad ILIKE %s OR
                o.soyad ILIKE %s OR
                d.ders_kodu ILIKE %s OR
                d.ders_adi ILIKE %s OR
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
    return cur.fetchall()


def ogretmen_id_getir_repo(cur, kullanici_id: int):
    cur.execute("""
        SELECT ogretmen_id
        FROM kisi.ogretmen
        WHERE kullanici_id = %s;
    """, (kullanici_id,))

    return cur.fetchone()


def ogretmen_ders_yetkisi_var_mi_repo(cur, ogretmen_id: int, ders_id: int):
    cur.execute("""
        SELECT ders_id
        FROM akademik.ders
        WHERE ders_id = %s
          AND ogretmen_id = %s;
    """, (ders_id, ogretmen_id))

    return cur.fetchone()


def ayni_devamsizlik_var_mi_repo(
    cur,
    ogrenci_id: int,
    ders_id: int,
    tarih,
    haric_devamsizlik_id=None
):
    query = """
        SELECT devamsizlik_id
        FROM akademik.devamsizlik
        WHERE ogrenci_id = %s
          AND ders_id = %s
          AND tarih = %s
    """

    params = [ogrenci_id, ders_id, tarih]

    if haric_devamsizlik_id is not None:
        query += " AND devamsizlik_id <> %s"
        params.append(haric_devamsizlik_id)

    query += " LIMIT 1;"

    cur.execute(query, params)
    return cur.fetchone()


def devamsizlik_ekle_repo(cur, devamsizlik):
    cur.execute("""
        INSERT INTO akademik.devamsizlik (
            ogrenci_id,
            ders_id,
            ogretmen_id,
            tarih,
            durum,
            aciklama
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
    ))

    return cur.fetchone()


def devamsizlik_guncelle_repo(cur, devamsizlik_id: int, devamsizlik):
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
        devamsizlik_id,
    ))

    return cur.fetchone()


def devamsizlik_sil_repo(cur, devamsizlik_id: int):
    cur.execute("""
        DELETE FROM akademik.devamsizlik
        WHERE devamsizlik_id = %s
        RETURNING devamsizlik_id;
    """, (devamsizlik_id,))

    return cur.fetchone()