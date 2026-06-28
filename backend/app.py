from flask import Flask, render_template, request, redirect, url_for, flash
from db import get_connection


app = Flask(__name__)
app.secret_key = "dershane_otomasyon_secret_key"


@app.route("/")
def index():
    """
    Ana sayfa.
    """
    return render_template("index.html")


@app.route("/ogrenciler")
def ogrenciler():
    """
    Veritabanındaki tüm öğrencileri listeler.
    """
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                ogrenci_id,
                ogrenci_no,
                ad,
                soyad,
                tc_no,
                dogum_tarihi,
                telefon,
                kayit_tarihi,
                durum
            FROM ogrenci
            ORDER BY ogrenci_id;
        """)

        ogrenci_listesi = cur.fetchall()
        cur.close()

        return render_template(
            "ogrenciler.html",
            ogrenciler=ogrenci_listesi
        )

    except Exception as e:
        return f"Öğrenciler listelenirken hata oluştu: {e}"

    finally:
        if conn:
            conn.close()


@app.route("/ogrenci-ekle", methods=["GET", "POST"])
def ogrenci_ekle():
    """
    GET  → öğrenci ekleme formunu gösterir.
    POST → formdan gelen öğrenciyi veritabanına ekler.
    """
    if request.method == "POST":
        ogrenci_no = request.form.get("ogrenci_no")
        ad = request.form.get("ad")
        soyad = request.form.get("soyad")
        tc_no = request.form.get("tc_no")
        dogum_tarihi = request.form.get("dogum_tarihi")
        telefon = request.form.get("telefon")
        adres = request.form.get("adres")

        conn = None

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO ogrenci (
                    ogrenci_no,
                    ad,
                    soyad,
                    tc_no,
                    dogum_tarihi,
                    telefon,
                    adres
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s);
            """, (
                ogrenci_no,
                ad,
                soyad,
                tc_no if tc_no else None,
                dogum_tarihi if dogum_tarihi else None,
                telefon,
                adres
            ))

            conn.commit()
            cur.close()

            flash("Öğrenci başarıyla eklendi.", "success")
            return redirect(url_for("ogrenciler"))

        except Exception as e:
            if conn:
                conn.rollback()
            return f"Öğrenci eklenirken hata oluştu: {e}"

        finally:
            if conn:
                conn.close()

    return render_template("ogrenci_ekle.html")

@app.route("/ogrenci-detay/<int:ogrenci_id>")
def ogrenci_detay(ogrenci_id):
    """
    Seçilen öğrencinin detay bilgilerini gösterir.
    Öğrenci bilgileriyle birlikte veli, sınıf, ders, ödeme ve devamsızlık özetini getirir.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        # Öğrenci temel bilgileri
        cur.execute("""
            SELECT
                ogrenci_id,
                ogrenci_no,
                ad,
                soyad,
                tc_no,
                dogum_tarihi,
                telefon,
                adres,
                kayit_tarihi,
                durum
            FROM ogrenci
            WHERE ogrenci_id = %s;
        """, (ogrenci_id,))

        ogrenci = cur.fetchone()

        if not ogrenci:
            cur.close()
            return "Öğrenci bulunamadı."

        # Veli bilgileri
        cur.execute("""
            SELECT
                v.ad,
                v.soyad,
                v.telefon,
                v.email,
                ov.yakinlik,
                ov.asil_veli_mi
            FROM ogrenci_veli ov
            INNER JOIN veli v
                ON ov.veli_id = v.veli_id
            WHERE ov.ogrenci_id = %s;
        """, (ogrenci_id,))

        veliler = cur.fetchall()

        # Sınıf / şube bilgisi
        cur.execute("""
            SELECT
                s.sinif_adi,
                sb.sube_adi,
                os.kayit_tarihi,
                os.aktif_mi
            FROM ogrenci_sinif os
            INNER JOIN sube sb
                ON os.sube_id = sb.sube_id
            INNER JOIN sinif s
                ON sb.sinif_id = s.sinif_id
            WHERE os.ogrenci_id = %s
            ORDER BY os.kayit_tarihi DESC;
        """, (ogrenci_id,))

        siniflar = cur.fetchall()

        # Ders bilgileri
        cur.execute("""
            SELECT
                d.ders_adi,
                d.ders_kodu,
                og.ad AS ogretmen_ad,
                og.soyad AS ogretmen_soyad,
                od.kayit_tarihi,
                od.aktif_mi
            FROM ogrenci_ders od
            INNER JOIN ders d
                ON od.ders_id = d.ders_id
            LEFT JOIN ogretmen og
                ON d.ogretmen_id = og.ogretmen_id
            WHERE od.ogrenci_id = %s
            ORDER BY d.ders_adi;
        """, (ogrenci_id,))

        dersler = cur.fetchall()

        # Ödeme bilgileri
        cur.execute("""
            SELECT
                miktar,
                odeme_tarihi,
                son_odeme_tarihi,
                durum,
                odeme_tipi,
                aciklama
            FROM odeme
            WHERE ogrenci_id = %s
            ORDER BY son_odeme_tarihi DESC;
        """, (ogrenci_id,))

        odemeler = cur.fetchall()

        # Devamsızlık bilgileri
        cur.execute("""
            SELECT
                d.ders_adi,
                dv.tarih,
                dv.durum,
                dv.aciklama
            FROM devamsizlik dv
            INNER JOIN ders d
                ON dv.ders_id = d.ders_id
            WHERE dv.ogrenci_id = %s
            ORDER BY dv.tarih DESC;
        """, (ogrenci_id,))

        devamsizliklar = cur.fetchall()

        cur.close()

        return render_template(
            "ogrenci_detay.html",
            ogrenci=ogrenci,
            veliler=veliler,
            siniflar=siniflar,
            dersler=dersler,
            odemeler=odemeler,
            devamsizliklar=devamsizliklar
        )

    except Exception as e:
        return f"Öğrenci detayı alınırken hata oluştu: {e}"

    finally:
        if conn:
            conn.close()


@app.route("/ogrenci-guncelle/<int:ogrenci_id>", methods=["GET", "POST"])
def ogrenci_guncelle(ogrenci_id):
    """
    GET  → mevcut öğrenci bilgilerini formda gösterir.
    POST → formdan gelen bilgilerle öğrenciyi günceller.
    """
    conn = None

    if request.method == "POST":
        ogrenci_no = request.form.get("ogrenci_no")
        ad = request.form.get("ad")
        soyad = request.form.get("soyad")
        tc_no = request.form.get("tc_no")
        dogum_tarihi = request.form.get("dogum_tarihi")
        telefon = request.form.get("telefon")
        adres = request.form.get("adres")
        durum = request.form.get("durum")

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE ogrenci
                SET
                    ogrenci_no = %s,
                    ad = %s,
                    soyad = %s,
                    tc_no = %s,
                    dogum_tarihi = %s,
                    telefon = %s,
                    adres = %s,
                    durum = %s
                WHERE ogrenci_id = %s;
            """, (
                ogrenci_no,
                ad,
                soyad,
                tc_no if tc_no else None,
                dogum_tarihi if dogum_tarihi else None,
                telefon,
                adres,
                durum,
                ogrenci_id
            ))

            conn.commit()
            cur.close()

            flash("Öğrenci bilgileri başarıyla güncellendi.", "success")
            return redirect(url_for("ogrenciler"))

        except Exception as e:
            if conn:
                conn.rollback()
            return f"Öğrenci güncellenirken hata oluştu: {e}"

        finally:
            if conn:
                conn.close()

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                ogrenci_id,
                ogrenci_no,
                ad,
                soyad,
                tc_no,
                dogum_tarihi,
                telefon,
                adres,
                durum
            FROM ogrenci
            WHERE ogrenci_id = %s;
        """, (ogrenci_id,))

        ogrenci = cur.fetchone()
        cur.close()

        if not ogrenci:
            return "Öğrenci bulunamadı."

        return render_template("ogrenci_guncelle.html", ogrenci=ogrenci)

    except Exception as e:
        return f"Öğrenci bilgileri alınırken hata oluştu: {e}"

    finally:
        if conn:
            conn.close()


@app.route("/ogrenci-sil/<int:ogrenci_id>", methods=["POST"])
def ogrenci_sil(ogrenci_id):
    """
    Seçilen öğrenciyi siler.
    İlişkili kayıtlar schema.sql içindeki ON DELETE CASCADE kurallarına göre temizlenir.
    """
    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM ogrenci
            WHERE ogrenci_id = %s;
        """, (ogrenci_id,))

        conn.commit()
        cur.close()

        flash("Öğrenci başarıyla silindi.", "success")
        return redirect(url_for("ogrenciler"))

    except Exception as e:
        if conn:
            conn.rollback()
        return f"Öğrenci silinirken hata oluştu: {e}"

    finally:
        if conn:
            conn.close()
            
if __name__ == "__main__":
    app.run(debug=True)