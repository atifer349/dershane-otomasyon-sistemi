import { useEffect, useState } from "react";
import { useAuth } from "../auth/AuthContext";
import { apiClient } from "../api/apiClient";
import { ENDPOINTS } from "../api/endpoints";

function Profil() {
  const { user } = useAuth();

  const [profil, setProfil] = useState(user?.profil || {});
  const [yukleniyor, setYukleniyor] = useState(false);
  const [hata, setHata] = useState("");

  async function profilYukle() {
    try {
      setYukleniyor(true);
      setHata("");

      const data = await apiClient(ENDPOINTS.profilMe);
      setProfil(data || {});
    } catch (error) {
      setHata(error.message || "Profil bilgileri yüklenirken hata oluştu.");
      setProfil(user?.profil || {});
    } finally {
      setYukleniyor(false);
    }
  }

  useEffect(() => {
    profilYukle();
  }, []);

  function bosMu(deger) {
    return (
      deger === null ||
      deger === undefined ||
      deger === "" ||
      (Array.isArray(deger) && deger.length === 0)
    );
  }

  function degerGoster(deger) {
    if (bosMu(deger)) {
      return "Bilgi girilmemiş";
    }

    if (Array.isArray(deger)) {
      return deger.join(", ");
    }

    return deger;
  }

  function tarihGoster(deger) {
    if (bosMu(deger)) {
      return "Bilgi girilmemiş";
    }

    return deger;
  }

  function bilgiSatiri(baslik, deger) {
    return (
      <div className="profile-row">
        <span>{baslik}</span>
        <strong>{degerGoster(deger)}</strong>
      </div>
    );
  }

  const rol = profil?.rol_adi || user?.rol;
  const ad = profil?.ad || "";
  const soyad = profil?.soyad || "";
  const email = profil?.email || profil?.giris_email || user?.email || "";
  const avatarHarf = ad?.[0] || email?.[0] || "K";

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Profilim</h1>
          <p>
            Giriş yapan kullanıcının sistemde kayıtlı güncel profil bilgileri.
          </p>
        </div>
      </div>

      {yukleniyor && <div className="info-box">Profil bilgileri yükleniyor...</div>}
      {hata && <div className="error-box">{hata}</div>}

      <div className="profile-card">
        <div className="profile-header">
          <div className="profile-avatar">
            {avatarHarf.toUpperCase()}
          </div>

          <div>
            <h2>
              {ad || soyad
                ? `${ad} ${soyad}`.trim()
                : "Kullanıcı"}
            </h2>

            <p>{rol || "Rol bilgisi yok"}</p>
            <small>{email || "Email bilgisi yok"}</small>
          </div>
        </div>

        <h3 className="section-title">Hesap Bilgileri</h3>

        <div className="profile-grid">
          {bilgiSatiri("Kullanıcı ID", profil?.kullanici_id || user?.kullanici_id)}
          {bilgiSatiri("Rol", rol)}
          {bilgiSatiri("Email", email)}
          {bilgiSatiri("Hesap Durumu", profil?.aktif_mi ? "Aktif" : "Pasif")}
        </div>

        {rol === "Öğrenci" && (
          <>
            <h3 className="section-title">Öğrenci Bilgileri</h3>

            <div className="profile-grid">
              {bilgiSatiri("Öğrenci ID", profil.ogrenci_id)}
              {bilgiSatiri("Öğrenci No", profil.ogrenci_no)}
              {bilgiSatiri("Ad", profil.ad)}
              {bilgiSatiri("Soyad", profil.soyad)}
              {bilgiSatiri("TC No", profil.tc_no)}
              {bilgiSatiri("Doğum Tarihi", tarihGoster(profil.dogum_tarihi))}
              {bilgiSatiri("Telefon", profil.telefon)}
              {bilgiSatiri("Adres", profil.adres)}
              {bilgiSatiri("Kayıt Tarihi", tarihGoster(profil.kayit_tarihi))}
              {bilgiSatiri("Durum", profil.durum)}
            </div>

            <h3 className="section-title">Ders ve Veli Bilgileri</h3>

            <div className="profile-grid">
              {bilgiSatiri("Aldığı Dersler", profil.dersler)}
              {bilgiSatiri(
                "Veli",
                profil.veli_ad || profil.veli_soyad
                  ? `${profil.veli_ad || ""} ${profil.veli_soyad || ""}`.trim()
                  : ""
              )}
              {bilgiSatiri("Veli Telefon", profil.veli_telefon)}
              {bilgiSatiri("Veli Email", profil.veli_email)}
              {bilgiSatiri("Yakınlık", profil.yakinlik_derecesi)}
            </div>
          </>
        )}

        {rol === "Öğretmen" && (
          <>
            <h3 className="section-title">Öğretmen Bilgileri</h3>

            <div className="profile-grid">
              {bilgiSatiri("Öğretmen ID", profil.ogretmen_id)}
              {bilgiSatiri("Ad", profil.ad)}
              {bilgiSatiri("Soyad", profil.soyad)}
              {bilgiSatiri("TC No", profil.tc_no)}
              {bilgiSatiri("Telefon", profil.telefon)}
              {bilgiSatiri("Branş", profil.brans)}
              {bilgiSatiri("İşe Başlama Tarihi", tarihGoster(profil.ise_baslama_tarihi))}
              {bilgiSatiri("Durum", profil.durum)}
              {bilgiSatiri("Verdiği Dersler", profil.verdigi_dersler)}
            </div>
          </>
        )}

        {rol === "Veli" && (
          <>
            <h3 className="section-title">Veli Bilgileri</h3>

            <div className="profile-grid">
              {bilgiSatiri("Veli ID", profil.veli_id)}
              {bilgiSatiri("Ad", profil.ad)}
              {bilgiSatiri("Soyad", profil.soyad)}
              {bilgiSatiri("TC No", profil.tc_no)}
              {bilgiSatiri("Telefon", profil.telefon)}
              {bilgiSatiri("Adres", profil.adres)}
              {bilgiSatiri("Bağlı Öğrenciler", profil.bagli_ogrenciler)}
            </div>
          </>
        )}

        {rol === "Yönetici" && (
          <>
            <h3 className="section-title">Yönetici Bilgileri</h3>

            <div className="profile-grid">
              {bilgiSatiri("Yönetici ID", profil.yonetici_id)}
              {bilgiSatiri("Ad", profil.ad)}
              {bilgiSatiri("Soyad", profil.soyad)}
              {bilgiSatiri("TC No", profil.tc_no)}
              {bilgiSatiri("Telefon", profil.telefon)}
              {bilgiSatiri("Görev", profil.gorev)}
              {bilgiSatiri("Durum", profil.durum)}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default Profil;