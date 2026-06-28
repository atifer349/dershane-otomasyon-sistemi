import re
import unicodedata

from app.database import get_connection
from app.auth.security import hash_password


ROL_OGRETMEN = 2
ROL_OGRENCI = 3
ROL_VELI = 4


OGRETMEN_VARSAYILAN_SIFRE = "Ogretmen123!"
OGRENCI_VARSAYILAN_SIFRE = "Ogrenci123!"
VELI_VARSAYILAN_SIFRE = "Veli123!"


def email_icin_duzenle(metin: str) -> str:
    if not metin:
        return ""

    metin = metin.strip().lower()

    ceviri_tablosu = str.maketrans({
        "ç": "c",
        "ğ": "g",
        "ı": "i",
        "ö": "o",
        "ş": "s",
        "ü": "u",
    })

    metin = metin.translate(ceviri_tablosu)
    metin = unicodedata.normalize("NFKD", metin)
    metin = metin.encode("ascii", "ignore").decode("ascii")
    metin = re.sub(r"[^a-z0-9]+", ".", metin)
    metin = re.sub(r"\.+", ".", metin)
    metin = metin.strip(".")

    return metin or "kullanici"


def kullanici_email_var_mi(cur, email: str):
    cur.execute("""
        SELECT kullanici_id
        FROM sistem.kullanici
        WHERE email = %s
        LIMIT 1;
    """, (email,))

    return cur.fetchone()


def benzersiz_email_uret(cur, temel_email: str) -> str:
    if not kullanici_email_var_mi(cur, temel_email):
        return temel_email

    local_part, domain = temel_email.split("@", 1)
    sayac = 2

    while True:
        yeni_email = f"{local_part}{sayac}@{domain}"

        if not kullanici_email_var_mi(cur, yeni_email):
            return yeni_email

        sayac += 1


def kullanici_olustur(cur, rol_id: int, email: str, sifre: str):
    sifre_hash = hash_password(sifre)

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
        RETURNING kullanici_id, email;
    """, (
        rol_id,
        email,
        sifre_hash,
    ))

    return cur.fetchone()


def eksik_ogretmen_hesaplarini_olustur(cur):
    cur.execute("""
        SELECT
            ogretmen_id,
            ad,
            soyad,
            email
        FROM kisi.ogretmen
        WHERE kullanici_id IS NULL
        ORDER BY ogretmen_id;
    """)

    ogretmenler = cur.fetchall()

    for ogretmen in ogretmenler:
        ogretmen_id = ogretmen["ogretmen_id"]
        ad = ogretmen["ad"]
        soyad = ogretmen["soyad"]
        mevcut_email = ogretmen["email"]

        if mevcut_email:
            temel_email = mevcut_email.strip().lower()
        else:
            temel_email = (
                f"{email_icin_duzenle(ad)}."
                f"{email_icin_duzenle(soyad)}@dershane.com"
            )

        email = benzersiz_email_uret(cur, temel_email)

        kullanici = kullanici_olustur(
            cur=cur,
            rol_id=ROL_OGRETMEN,
            email=email,
            sifre=OGRETMEN_VARSAYILAN_SIFRE,
        )

        cur.execute("""
            UPDATE kisi.ogretmen
            SET kullanici_id = %s
            WHERE ogretmen_id = %s;
        """, (
            kullanici["kullanici_id"],
            ogretmen_id,
        ))

        print(
            f"Öğretmen hesabı oluşturuldu: "
            f"{ad} {soyad} -> {email} / {OGRETMEN_VARSAYILAN_SIFRE}"
        )


def eksik_ogrenci_hesaplarini_olustur(cur):
    cur.execute("""
        SELECT
            ogrenci_id,
            ogrenci_no,
            ad,
            soyad
        FROM kisi.ogrenci
        WHERE kullanici_id IS NULL
        ORDER BY ogrenci_id;
    """)

    ogrenciler = cur.fetchall()

    for ogrenci in ogrenciler:
        ogrenci_id = ogrenci["ogrenci_id"]
        ogrenci_no = ogrenci["ogrenci_no"]
        ad = ogrenci["ad"]
        soyad = ogrenci["soyad"]

        temel_email = (
            f"{email_icin_duzenle(ad)}."
            f"{email_icin_duzenle(soyad)}."
            f"{email_icin_duzenle(ogrenci_no)}@ogrenci.com"
        )

        email = benzersiz_email_uret(cur, temel_email)

        kullanici = kullanici_olustur(
            cur=cur,
            rol_id=ROL_OGRENCI,
            email=email,
            sifre=OGRENCI_VARSAYILAN_SIFRE,
        )

        cur.execute("""
            UPDATE kisi.ogrenci
            SET kullanici_id = %s
            WHERE ogrenci_id = %s;
        """, (
            kullanici["kullanici_id"],
            ogrenci_id,
        ))

        print(
            f"Öğrenci hesabı oluşturuldu: "
            f"{ad} {soyad} -> {email} / {OGRENCI_VARSAYILAN_SIFRE}"
        )


def eksik_veli_hesaplarini_olustur(cur):
    cur.execute("""
        SELECT
            veli_id,
            ad,
            soyad,
            email
        FROM kisi.veli
        WHERE kullanici_id IS NULL
        ORDER BY veli_id;
    """)

    veliler = cur.fetchall()

    for veli in veliler:
        veli_id = veli["veli_id"]
        ad = veli["ad"]
        soyad = veli["soyad"]
        mevcut_email = veli["email"]

        if mevcut_email:
            temel_email = mevcut_email.strip().lower()
        else:
            temel_email = (
                f"{email_icin_duzenle(ad)}."
                f"{email_icin_duzenle(soyad)}@veli.com"
            )

        email = benzersiz_email_uret(cur, temel_email)

        kullanici = kullanici_olustur(
            cur=cur,
            rol_id=ROL_VELI,
            email=email,
            sifre=VELI_VARSAYILAN_SIFRE,
        )

        cur.execute("""
            UPDATE kisi.veli
            SET kullanici_id = %s
            WHERE veli_id = %s;
        """, (
            kullanici["kullanici_id"],
            veli_id,
        ))

        print(
            f"Veli hesabı oluşturuldu: "
            f"{ad} {soyad} -> {email} / {VELI_VARSAYILAN_SIFRE}"
        )


def main():
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        print("Eksik öğretmen hesapları oluşturuluyor...")
        eksik_ogretmen_hesaplarini_olustur(cur)

        print("\nEksik öğrenci hesapları oluşturuluyor...")
        eksik_ogrenci_hesaplarini_olustur(cur)

        print("\nEksik veli hesapları oluşturuluyor...")
        eksik_veli_hesaplarini_olustur(cur)

        conn.commit()
        cur.close()

        print("\nTüm eksik kullanıcı hesapları başarıyla oluşturuldu.")

    except Exception as e:
        if conn:
            conn.rollback()

        print(f"Hata oluştu: {str(e)}")

    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    main()