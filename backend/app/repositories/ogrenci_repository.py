def ogrencileri_listele_repo(
    cur,
    rol: str,
    kullanici_id: int,
    arama=None,
    durum=None
):
    query = """
        SELECT
            o.ogrenci_id,
            o.kullanici_id,
            o.ogrenci_no,
            o.ad,
            o.soyad,
            o.tc_no,
            o.dogum_tarihi,
            o.telefon,
            o.email,
            o.adres,
            o.kayit_tarihi,
            o.durum,

            COALESCE(
                (
                    SELECT ARRAY_AGG(od.ders_id ORDER BY od.ders_id)
                    FROM akademik.ogrenci_ders od
                    WHERE od.ogrenci_id = o.ogrenci_id
                      AND od.aktif_mi = TRUE
                ),
                '{}'
            ) AS ders_ids,

            vbil.veli_id,
            vbil.veli_ad,
            vbil.veli_soyad,
            vbil.veli_tc_no,
            vbil.veli_telefon,
            vbil.veli_email,
            vbil.veli_adres,
            vbil.yakinlik_derecesi

        FROM kisi.ogrenci o

        LEFT JOIN LATERAL (
            SELECT
                v.veli_id,
                v.ad AS veli_ad,
                v.soyad AS veli_soyad,
                v.tc_no AS veli_tc_no,
                v.telefon AS veli_telefon,
                v.email AS veli_email,
                v.adres AS veli_adres,
                ov.yakinlik AS yakinlik_derecesi
            FROM akademik.ogrenci_veli ov
            INNER JOIN kisi.veli v
                ON ov.veli_id = v.veli_id
            WHERE ov.ogrenci_id = o.ogrenci_id
            ORDER BY v.veli_id
            LIMIT 1
        ) vbil ON TRUE

        WHERE 1=1
    """

    params = []

    if rol == "Yönetici":
        pass

    elif rol == "Öğrenci":
        query += """
            AND o.kullanici_id = %s
            AND o.durum <> 'Kaydı Silindi'
        """
        params.append(kullanici_id)

    elif rol == "Veli":
        query += """
            AND o.ogrenci_id IN (
                SELECT ov.ogrenci_id
                FROM akademik.ogrenci_veli ov
                INNER JOIN kisi.veli v
                    ON ov.veli_id = v.veli_id
                WHERE v.kullanici_id = %s
            )
            AND o.durum <> 'Kaydı Silindi'
        """
        params.append(kullanici_id)

    elif rol == "Öğretmen":
        query += """
            AND o.ogrenci_id IN (
                SELECT DISTINCT od.ogrenci_id
                FROM akademik.ogrenci_ders od
                INNER JOIN akademik.ders d
                    ON od.ders_id = d.ders_id
                INNER JOIN kisi.ogretmen og
                    ON d.ogretmen_id = og.ogretmen_id
                WHERE og.kullanici_id = %s
                  AND od.aktif_mi = TRUE
            )
            AND o.durum <> 'Kaydı Silindi'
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
                o.tc_no ILIKE %s OR
                o.telefon ILIKE %s OR
                o.email ILIKE %s OR
                o.adres ILIKE %s OR
                vbil.veli_ad ILIKE %s OR
                vbil.veli_soyad ILIKE %s OR
                vbil.veli_telefon ILIKE %s OR
                vbil.veli_email ILIKE %s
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
            arama_degeri,
        ])

    if durum:
        query += " AND o.durum = %s"
        params.append(durum)

    query += " ORDER BY o.ogrenci_id DESC;"

    cur.execute(query, params)
    return cur.fetchall()


def ogrenci_no_var_mi_repo(cur, ogrenci_no: str, haric_ogrenci_id=None):
    query = """
        SELECT ogrenci_id
        FROM kisi.ogrenci
        WHERE ogrenci_no = %s
          AND durum <> 'Kaydı Silindi'
    """

    params = [ogrenci_no]

    if haric_ogrenci_id is not None:
        query += " AND ogrenci_id <> %s"
        params.append(haric_ogrenci_id)

    query += " LIMIT 1;"

    cur.execute(query, params)
    return cur.fetchone()


def ogrenci_tc_var_mi_repo(cur, tc_no: str, haric_ogrenci_id=None):
    if not tc_no:
        return None

    query = """
        SELECT ogrenci_id
        FROM kisi.ogrenci
        WHERE tc_no = %s
          AND durum <> 'Kaydı Silindi'
    """

    params = [tc_no]

    if haric_ogrenci_id is not None:
        query += " AND ogrenci_id <> %s"
        params.append(haric_ogrenci_id)

    query += " LIMIT 1;"

    cur.execute(query, params)
    return cur.fetchone()


def ogrenci_email_var_mi_repo(cur, email: str, haric_ogrenci_id=None):
    if not email:
        return None

    query = """
        SELECT ogrenci_id
        FROM kisi.ogrenci
        WHERE email = %s
          AND durum <> 'Kaydı Silindi'
    """

    params = [email]

    if haric_ogrenci_id is not None:
        query += " AND ogrenci_id <> %s"
        params.append(haric_ogrenci_id)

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


def ders_idleri_gecerli_mi_repo(cur, ders_ids: list[int]):
    if not ders_ids:
        return True

    benzersiz_dersler = list(set(ders_ids))

    cur.execute("""
        SELECT COUNT(*) AS ders_sayisi
        FROM akademik.ders
        WHERE ders_id = ANY(%s)
          AND aktif_mi = TRUE;
    """, (benzersiz_dersler,))

    sonuc = cur.fetchone()

    return sonuc["ders_sayisi"] == len(benzersiz_dersler)


def ogrenci_derslerini_guncelle_repo(cur, ogrenci_id: int, ders_ids: list[int]):
    cur.execute("""
        DELETE FROM akademik.ogrenci_ders
        WHERE ogrenci_id = %s;
    """, (ogrenci_id,))

    benzersiz_dersler = list(dict.fromkeys(ders_ids))

    for ders_id in benzersiz_dersler:
        cur.execute("""
            INSERT INTO akademik.ogrenci_ders (
                ogrenci_id,
                ders_id,
                aktif_mi
            )
            VALUES (
                %s,
                %s,
                TRUE
            );
        """, (ogrenci_id, ders_id))


def ogrenci_derslerini_pasif_yap_repo(cur, ogrenci_id: int):
    cur.execute("""
        UPDATE akademik.ogrenci_ders
        SET aktif_mi = FALSE
        WHERE ogrenci_id = %s;
    """, (ogrenci_id,))


def ogrenci_kullanici_pasif_yap_repo(cur, kullanici_id: int):
    if not kullanici_id:
        return None

    cur.execute("""
        UPDATE sistem.kullanici
        SET aktif_mi = FALSE
        WHERE kullanici_id = %s
        RETURNING kullanici_id, email, aktif_mi;
    """, (kullanici_id,))

    return cur.fetchone()


def ogrenci_kullanici_email_guncelle_repo(cur, kullanici_id: int, email: str):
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


def veli_tc_veya_email_ile_bul_repo(cur, veli_tc_no=None, veli_email=None):
    if not veli_tc_no and not veli_email:
        return None

    query = """
        SELECT veli_id
        FROM kisi.veli
        WHERE 1=0
    """

    params = []

    if veli_tc_no:
        query += " OR tc_no = %s"
        params.append(veli_tc_no)

    if veli_email:
        query += " OR email = %s"
        params.append(veli_email)

    query += " LIMIT 1;"

    cur.execute(query, params)
    return cur.fetchone()


def veli_ekle_repo(cur, ogrenci):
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
        ogrenci.veli_ad,
        ogrenci.veli_soyad,
        ogrenci.veli_tc_no,
        ogrenci.veli_telefon,
        ogrenci.veli_email,
        ogrenci.veli_adres,
    ))

    return cur.fetchone()


def veli_guncelle_repo(cur, veli_id: int, ogrenci):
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
        ogrenci.veli_ad,
        ogrenci.veli_soyad,
        ogrenci.veli_tc_no,
        ogrenci.veli_telefon,
        ogrenci.veli_email,
        ogrenci.veli_adres,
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


def ogrenci_veli_bagla_repo(cur, ogrenci_id: int, veli_id: int, yakinlik_derecesi=None):
    yakinlik = yakinlik_derecesi or "Diğer"

    cur.execute("""
        DELETE FROM akademik.ogrenci_veli
        WHERE ogrenci_id = %s;
    """, (ogrenci_id,))

    cur.execute("""
        INSERT INTO akademik.ogrenci_veli (
            ogrenci_id,
            veli_id,
            yakinlik
        )
        VALUES (
            %s,
            %s,
            %s
        );
    """, (
        ogrenci_id,
        veli_id,
        yakinlik,
    ))


def ogrenci_getir_repo(cur, ogrenci_id: int):
    cur.execute("""
        SELECT
            ogrenci_id,
            kullanici_id,
            ogrenci_no,
            ad,
            soyad,
            tc_no,
            dogum_tarihi,
            telefon,
            email,
            adres,
            kayit_tarihi,
            durum
        FROM kisi.ogrenci
        WHERE ogrenci_id = %s
        LIMIT 1;
    """, (ogrenci_id,))

    return cur.fetchone()


def ogrenci_ekle_repo(cur, ogrenci):
    cur.execute("""
        INSERT INTO kisi.ogrenci (
            ogrenci_no,
            ad,
            soyad,
            tc_no,
            dogum_tarihi,
            telefon,
            email,
            adres,
            kayit_tarihi,
            durum
        )
        VALUES (
            %s,
            %s,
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
            ogrenci_id,
            kullanici_id,
            ogrenci_no,
            ad,
            soyad,
            tc_no,
            dogum_tarihi,
            telefon,
            email,
            adres,
            kayit_tarihi,
            durum;
    """, (
        ogrenci.ogrenci_no,
        ogrenci.ad,
        ogrenci.soyad,
        ogrenci.tc_no,
        ogrenci.dogum_tarihi,
        ogrenci.telefon,
        ogrenci.email,
        ogrenci.adres,
        ogrenci.kayit_tarihi,
        ogrenci.durum,
    ))

    return cur.fetchone()


def ogrenci_guncelle_repo(cur, ogrenci_id: int, ogrenci):
    cur.execute("""
        UPDATE kisi.ogrenci
        SET
            ogrenci_no = %s,
            ad = %s,
            soyad = %s,
            tc_no = %s,
            dogum_tarihi = %s,
            telefon = %s,
            email = %s,
            adres = %s,
            kayit_tarihi = COALESCE(%s, kayit_tarihi),
            durum = %s
        WHERE ogrenci_id = %s
        RETURNING
            ogrenci_id,
            kullanici_id,
            ogrenci_no,
            ad,
            soyad,
            tc_no,
            dogum_tarihi,
            telefon,
            email,
            adres,
            kayit_tarihi,
            durum;
    """, (
        ogrenci.ogrenci_no,
        ogrenci.ad,
        ogrenci.soyad,
        ogrenci.tc_no,
        ogrenci.dogum_tarihi,
        ogrenci.telefon,
        ogrenci.email,
        ogrenci.adres,
        ogrenci.kayit_tarihi,
        ogrenci.durum,
        ogrenci_id,
    ))

    return cur.fetchone()


def ogrenci_soft_delete_repo(cur, ogrenci_id: int):
    """
    Öğrenciyi fiziksel olarak silmez.
    Canlı sistem için profesyonel soft delete uygular.

    Yapılanlar:
    - kisi.ogrenci.durum = 'Kaydı Silindi'
    - öğrencinin ders bağlantıları pasif yapılır
    - öğrencinin sistem kullanıcısı pasif yapılır
    - ödeme/devamsızlık kayıtları korunur
    - veli kaydı korunur
    """

    ogrenci = ogrenci_getir_repo(cur, ogrenci_id)

    if not ogrenci:
        return None

    cur.execute("""
        UPDATE kisi.ogrenci
        SET durum = 'Kaydı Silindi'
        WHERE ogrenci_id = %s
        RETURNING
            ogrenci_id,
            kullanici_id,
            ogrenci_no,
            ad,
            soyad,
            durum;
    """, (ogrenci_id,))

    silinen_ogrenci = cur.fetchone()

    ogrenci_derslerini_pasif_yap_repo(cur, ogrenci_id)

    if ogrenci["kullanici_id"]:
        ogrenci_kullanici_pasif_yap_repo(
            cur=cur,
            kullanici_id=ogrenci["kullanici_id"]
        )

    return silinen_ogrenci


def ogrenci_sil_repo(cur, ogrenci_id: int):
    """
    Geriye uyumluluk için bırakıldı.
    Artık fiziksel silme yerine soft delete çalıştırır.
    """

    return ogrenci_soft_delete_repo(cur, ogrenci_id)