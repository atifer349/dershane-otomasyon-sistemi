def kullanici_email_ile_bul_repo(cur, email: str):
    cur.execute("""
        SELECT
            kullanici_id,
            rol_id,
            email,
            aktif_mi
        FROM sistem.kullanici
        WHERE email = %s
        LIMIT 1;
    """, (email,))

    return cur.fetchone()


def kullanici_sifre_guncelle_repo(cur, kullanici_id: int, sifre_hash: str):
    cur.execute("""
        UPDATE sistem.kullanici
        SET
            sifre = %s,
            aktif_mi = TRUE
        WHERE kullanici_id = %s
        RETURNING
            kullanici_id,
            rol_id,
            email,
            aktif_mi;
    """, (
        sifre_hash,
        kullanici_id,
    ))

    return cur.fetchone()


def ogretmen_email_ile_bul_repo(cur, email: str):
    cur.execute("""
        SELECT
            ogretmen_id,
            kullanici_id,
            ad,
            soyad,
            email
        FROM kisi.ogretmen
        WHERE email = %s
        LIMIT 1;
    """, (email,))

    return cur.fetchone()


def ogrenci_email_ile_bul_repo(cur, email: str):
    cur.execute("""
        SELECT
            ogrenci_id,
            kullanici_id,
            ad,
            soyad,
            email
        FROM kisi.ogrenci
        WHERE email = %s
        LIMIT 1;
    """, (email,))

    return cur.fetchone()


def veli_email_ile_bul_repo(cur, email: str):
    cur.execute("""
        SELECT
            veli_id,
            kullanici_id,
            ad,
            soyad,
            email
        FROM kisi.veli
        WHERE email = %s
        LIMIT 1;
    """, (email,))

    return cur.fetchone()


def kullanici_olustur_repo(cur, rol_id: int, email: str, sifre_hash: str):
    cur.execute("""
        INSERT INTO sistem.kullanici (
            rol_id,
            email,
            sifre,
            aktif_mi,
            olusturma_tarihi
        )
        VALUES (
            %s,
            %s,
            %s,
            TRUE,
            CURRENT_TIMESTAMP
        )
        RETURNING
            kullanici_id,
            rol_id,
            email,
            aktif_mi;
    """, (
        rol_id,
        email,
        sifre_hash,
    ))

    return cur.fetchone()


def ogretmen_kullanici_bagla_repo(cur, ogretmen_id: int, kullanici_id: int):
    cur.execute("""
        UPDATE kisi.ogretmen
        SET kullanici_id = %s
        WHERE ogretmen_id = %s;
    """, (
        kullanici_id,
        ogretmen_id,
    ))


def ogrenci_kullanici_bagla_repo(cur, ogrenci_id: int, kullanici_id: int):
    cur.execute("""
        UPDATE kisi.ogrenci
        SET kullanici_id = %s
        WHERE ogrenci_id = %s;
    """, (
        kullanici_id,
        ogrenci_id,
    ))


def veli_kullanici_bagla_repo(cur, veli_id: int, kullanici_id: int):
    cur.execute("""
        UPDATE kisi.veli
        SET kullanici_id = %s
        WHERE veli_id = %s;
    """, (
        kullanici_id,
        veli_id,
    ))