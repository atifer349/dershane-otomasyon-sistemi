import { useState } from "react";
import { useAuth } from "../auth/AuthContext";
import { apiClient } from "../api/apiClient";
import { ENDPOINTS } from "../api/endpoints";

function Login() {
  const { login } = useAuth();

  const [email, setEmail] = useState("admin@dershane.com");
  const [sifre, setSifre] = useState("admin123");

  const [aktivasyonModu, setAktivasyonModu] = useState(false);
  const [aktivasyonEmail, setAktivasyonEmail] = useState("");
  const [aktivasyonSifre, setAktivasyonSifre] = useState("");
  const [aktivasyonSifreTekrar, setAktivasyonSifreTekrar] = useState("");
  const [aktivasyonMesaji, setAktivasyonMesaji] = useState("");

  const [hata, setHata] = useState("");
  const [yukleniyor, setYukleniyor] = useState(false);

  async function formGonder(event) {
    event.preventDefault();

    try {
      setYukleniyor(true);
      setHata("");
      setAktivasyonMesaji("");

      await login(email, sifre);
    } catch (error) {
      setHata(error.message || "Giriş yapılırken hata oluştu.");
    } finally {
      setYukleniyor(false);
    }
  }

  async function hesabiAktiflestir(event) {
    event.preventDefault();

    try {
      setYukleniyor(true);
      setHata("");
      setAktivasyonMesaji("");

      if (aktivasyonSifre !== aktivasyonSifreTekrar) {
        setHata("Şifreler eşleşmiyor.");
        return;
      }

      const response = await apiClient(ENDPOINTS.activateAccount, {
        method: "POST",
        body: JSON.stringify({
          email: aktivasyonEmail,
          password: aktivasyonSifre,
          password_confirm: aktivasyonSifreTekrar,
        }),
      });

      setAktivasyonMesaji(
        response?.message ||
          "Hesabınız başarıyla aktifleştirildi. Şimdi giriş yapabilirsiniz.",
      );

      setEmail(aktivasyonEmail);
      setSifre("");

      setAktivasyonEmail("");
      setAktivasyonSifre("");
      setAktivasyonSifreTekrar("");

      setTimeout(() => {
        setAktivasyonModu(false);
      }, 1500);
    } catch (error) {
      setHata(error.message || "Hesap aktifleştirilirken hata oluştu.");
    } finally {
      setYukleniyor(false);
    }
  }

  function aktivasyonModunaGec() {
    setHata("");
    setAktivasyonMesaji("");
    setAktivasyonModu(true);
  }

  function girisModunaDon() {
    setHata("");
    setAktivasyonMesaji("");
    setAktivasyonModu(false);
  }

  return (
    <div className="login-page">
      {!aktivasyonModu && (
        <form className="login-card" onSubmit={formGonder}>
          <div className="login-header">
            <h1>Dershane Otomasyonu</h1>
            <p>Rol bazlı giriş sistemi</p>
          </div>

          {hata && <div className="error-box">{hata}</div>}
          {aktivasyonMesaji && (
            <div className="success-box">{aktivasyonMesaji}</div>
          )}

          <div className="login-field">
            <label>Email</label>
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="Email adresi"
              required
            />
          </div>

          <div className="login-field">
            <label>Şifre</label>
            <input
              type="password"
              value={sifre}
              onChange={(event) => setSifre(event.target.value)}
              placeholder="Şifre"
              required
            />
          </div>

          <button
            className="primary-button login-button"
            type="submit"
            disabled={yukleniyor}
          >
            {yukleniyor ? "Giriş yapılıyor..." : "Giriş Yap"}
          </button>

          <button
            type="button"
            className="secondary login-button"
            onClick={aktivasyonModunaGec}
            disabled={yukleniyor}
          >
            İlk kez giriş yapıyorum / Hesabımı Aktifleştir
          </button>

          <div className="login-demo-box">
            <strong>Test Kullanıcıları</strong>

            <button
              type="button"
              onClick={() => {
                setEmail("admin@dershane.com");
                setSifre("admin123");
              }}
            >
              Yönetici
            </button>

            <button
              type="button"
              onClick={() => {
                setEmail("ahmet.kaya@dershane.com");
                setSifre("ogretmen123");
              }}
            >
              Öğretmen
            </button>

            <button
              type="button"
              onClick={() => {
                setEmail("ali.yilmaz@ogrenci.com");
                setSifre("ogrenci123");
              }}
            >
              Öğrenci
            </button>

            <button
              type="button"
              onClick={() => {
                setEmail("hasan.yilmaz@veli.com");
                setSifre("veli123");
              }}
            >
              Veli
            </button>
          </div>
        </form>
      )}

      {aktivasyonModu && (
        <form className="login-card" onSubmit={hesabiAktiflestir}>
          <div className="login-header">
            <h1>Hesabımı Aktifleştir</h1>
            <p>
              Sadece yönetici tarafından sisteme eklenmiş email adresleriyle
              hesap aktifleştirilebilir.
            </p>
          </div>

          {hata && <div className="error-box">{hata}</div>}
          {aktivasyonMesaji && (
            <div className="success-box">{aktivasyonMesaji}</div>
          )}

          <div className="login-field">
            <label>Email</label>
            <input
              type="email"
              value={aktivasyonEmail}
              onChange={(event) => setAktivasyonEmail(event.target.value)}
              placeholder="Sistemde kayıtlı email adresiniz"
              required
            />
          </div>

          <div className="login-field">
            <label>Yeni Şifre</label>
            <input
              type="password"
              value={aktivasyonSifre}
              onChange={(event) => setAktivasyonSifre(event.target.value)}
              placeholder="En az 6 karakter"
              required
            />
          </div>

          <div className="login-field">
            <label>Yeni Şifre Tekrar</label>
            <input
              type="password"
              value={aktivasyonSifreTekrar}
              onChange={(event) => setAktivasyonSifreTekrar(event.target.value)}
              placeholder="Yeni şifrenizi tekrar girin"
              required
            />
          </div>

          <button
            className="primary-button login-button"
            type="submit"
            disabled={yukleniyor}
          >
            {yukleniyor ? "Hesap aktifleştiriliyor..." : "Hesabımı Aktifleştir"}
          </button>

          <button
            type="button"
            className="secondary login-button"
            onClick={girisModunaDon}
            disabled={yukleniyor}
          >
            Giriş ekranına dön
          </button>
        </form>
      )}
    </div>
  );
}

export default Login;
