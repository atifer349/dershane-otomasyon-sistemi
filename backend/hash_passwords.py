from app.database import get_connection
from app.auth.security import hash_password


TEST_KULLANICILARI = {
    "admin@dershane.com": "admin123",
    "ahmet.kaya@dershane.com": "ogretmen123",
    "ali.yilmaz@ogrenci.com": "ogrenci123",
    "hasan.yilmaz@veli.com": "veli123",
}


def main():
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        for email, duz_sifre in TEST_KULLANICILARI.items():
            yeni_hash = hash_password(duz_sifre)

            cur.execute("""
                UPDATE sistem.kullanici
                SET sifre = %s
                WHERE email = %s
                RETURNING kullanici_id, email;
            """, (yeni_hash, email))

            kullanici = cur.fetchone()

            if kullanici:
                print(f"{kullanici['kullanici_id']} - {kullanici['email']}: şifre hashli hale getirildi.")
            else:
                print(f"{email}: kullanıcı bulunamadı, geçildi.")

        conn.commit()
        cur.close()

        print("\nTest kullanıcılarının şifreleri başarıyla hashli hale getirildi.")

    except Exception as e:
        if conn:
            conn.rollback()

        print("Hata oluştu:", e)

    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    main()