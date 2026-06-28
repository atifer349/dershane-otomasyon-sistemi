def kullanici_email_var_mi_repo(cur, email: str):
    cur.execute("""
        SELECT kullanici_id
        FROM sistem.kullanici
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
            aktif_mi,
            olusturma_tarihi;
    """, (
        rol_id,
        email,
        sifre_hash,
    ))

    return cur.fetchone()


def ogrenci_kullanici_id_guncelle_repo(cur, ogrenci_id: int, kullanici_id: int):
    cur.execute("""
        UPDATE kisi.ogrenci
        SET kullanici_id = %s
        WHERE ogrenci_id = %s
        RETURNING ogrenci_id, kullanici_id;
    """, (
        kullanici_id,
        ogrenci_id,
    ))

    return cur.fetchone()


def veli_kullanici_id_guncelle_repo(cur, veli_id: int, kullanici_id: int):
    cur.execute("""
        UPDATE kisi.veli
        SET kullanici_id = %s
        WHERE veli_id = %s
        RETURNING veli_id, kullanici_id;
    """, (
        kullanici_id,
        veli_id,
    ))

    return cur.fetchone()


def ogretmen_kullanici_id_guncelle_repo(cur, ogretmen_id: int, kullanici_id: int):
    cur.execute("""
        UPDATE kisi.ogretmen
        SET kullanici_id = %s
        WHERE ogretmen_id = %s
        RETURNING ogretmen_id, kullanici_id;
    """, (
        kullanici_id,
        ogretmen_id,
    ))

    return cur.fetchone()