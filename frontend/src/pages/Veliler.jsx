import { useState } from "react";
import { useAuth } from "../auth/AuthContext";
import { useVeliler } from "../hooks/useVeliler";

const bosForm = {
  ad: "",
  soyad: "",
  tc_no: "",
  telefon: "",
  email: "",
  adres: "",
};

function Veliler() {
  const { user } = useAuth();
  const yoneticiMi = user?.rol === "Yönetici";

  const {
    veliler,
    arama,
    setArama,
    yukleniyor,
    hata,
    basariMesaji,
    filtrele,
    filtreleriTemizle,
    yeniVeliEkle,
    mevcutVeliyiGuncelle,
    seciliVeliyiSil,
  } = useVeliler();

  const [formAcikMi, setFormAcikMi] = useState(false);
  const [duzenlemeModu, setDuzenlemeModu] = useState(false);
  const [seciliVeliId, setSeciliVeliId] = useState(null);
  const [form, setForm] = useState(bosForm);

  function formDegistir(event) {
    const { name, value } = event.target;

    setForm((oncekiForm) => ({
      ...oncekiForm,
      [name]: value,
    }));
  }

  function yeniVeliFormuAc() {
    setForm(bosForm);
    setDuzenlemeModu(false);
    setSeciliVeliId(null);
    setFormAcikMi(true);
  }

  function guncellemeFormuAc(veli) {
    setForm({
      ad: veli?.ad || "",
      soyad: veli?.soyad || "",
      tc_no: veli?.tc_no || "",
      telefon: veli?.telefon || "",
      email: veli?.email || "",
      adres: veli?.adres || "",
    });

    setSeciliVeliId(veli.veli_id);
    setDuzenlemeModu(true);
    setFormAcikMi(true);
  }

  function formuKapat() {
    setForm(bosForm);
    setDuzenlemeModu(false);
    setSeciliVeliId(null);
    setFormAcikMi(false);
  }

  async function formGonder(event) {
    event.preventDefault();

    const gonderilecekVeri = {
      ad: form.ad,
      soyad: form.soyad,
      tc_no: form.tc_no,
      telefon: form.telefon,
      email: form.email,
      adres: form.adres,
    };

    if (duzenlemeModu) {
      await mevcutVeliyiGuncelle(seciliVeliId, gonderilecekVeri);
    } else {
      await yeniVeliEkle(gonderilecekVeri);
    }

    formuKapat();
  }

  function listeGoster(deger) {
    if (!Array.isArray(deger) || deger.length === 0) {
      return "-";
    }

    return deger.join(", ");
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Veli Yönetimi</h1>
          <p>
            Sisteme kayıtlı velileri görüntüleyin, iletişim bilgilerini
            güncelleyin ve öğrenci bağlantılarını takip edin.
          </p>
        </div>

        <div className="header-actions">
          <span className="badge">Toplam: {veliler.length}</span>

          {yoneticiMi && (
            <button className="primary-button" onClick={yeniVeliFormuAc}>
              Yeni Veli
            </button>
          )}
        </div>
      </div>

      {hata && <div className="error-box">{hata}</div>}
      {basariMesaji && <div className="success-box">{basariMesaji}</div>}

      <form className="filter-card" onSubmit={filtrele}>
        <input
          type="text"
          placeholder="Veli adı, soyadı, TC, telefon, email veya öğrenci ara..."
          value={arama}
          onChange={(event) => setArama(event.target.value)}
        />

        <button type="submit">Ara / Filtrele</button>

        <button type="button" className="secondary" onClick={filtreleriTemizle}>
          Temizle
        </button>
      </form>

      {formAcikMi && yoneticiMi && (
        <form className="form-card" onSubmit={formGonder}>
          <div className="form-title-row">
            <h2>{duzenlemeModu ? "Veli Güncelle" : "Yeni Veli Ekle"}</h2>

            <button type="button" className="secondary" onClick={formuKapat}>
              İptal
            </button>
          </div>

          <h3 className="section-title">Veli Bilgileri</h3>

          <div className="form-grid">
            <div>
              <label>Ad</label>
              <input
                name="ad"
                value={form.ad}
                onChange={formDegistir}
                placeholder="Örn: Hasan"
                required
              />
            </div>

            <div>
              <label>Soyad</label>
              <input
                name="soyad"
                value={form.soyad}
                onChange={formDegistir}
                placeholder="Örn: Yılmaz"
                required
              />
            </div>

            <div>
              <label>TC No</label>
              <input
                name="tc_no"
                value={form.tc_no}
                onChange={formDegistir}
                maxLength="11"
                placeholder="11 haneli TC"
              />
            </div>

            <div>
              <label>Telefon</label>
              <input
                name="telefon"
                value={form.telefon}
                onChange={formDegistir}
                placeholder="05550000000"
                required
              />
            </div>

            <div>
              <label>Email</label>
              <input
                type="email"
                name="email"
                value={form.email}
                onChange={formDegistir}
                placeholder="veli@email.com"
                required
              />
            </div>

            <div className="full-width-field">
              <label>Adres</label>
              <textarea
                name="adres"
                value={form.adres}
                onChange={formDegistir}
                rows="3"
                placeholder="Veli adresi"
              />
            </div>
          </div>

          <button type="submit" className="primary-button">
            {duzenlemeModu ? "Bilgileri Güncelle" : "Veliyi Kaydet"}
          </button>
        </form>
      )}

      {yukleniyor && <div className="info-box">İşlem yapılıyor...</div>}

      <div className="table-card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Ad Soyad</th>
              <th>TC No</th>
              <th>Telefon</th>
              <th>Email</th>
              <th>Bağlı Öğrenciler</th>
              <th>Yakınlık</th>
              <th>Adres</th>
              {yoneticiMi && <th>İşlem</th>}
            </tr>
          </thead>

          <tbody>
            {veliler.length > 0 ? (
              veliler.map((veli) => (
                <tr key={veli.veli_id}>
                  <td>{veli.veli_id}</td>
                  <td>
                    {veli.ad} {veli.soyad}
                  </td>
                  <td>{veli.tc_no || "-"}</td>
                  <td>{veli.telefon || "-"}</td>
                  <td>{veli.email || "-"}</td>
                  <td>{listeGoster(veli.ogrenci_adlari)}</td>
                  <td>{listeGoster(veli.yakinliklar)}</td>
                  <td>{veli.adres || "-"}</td>

                  {yoneticiMi && (
                    <td>
                      <div className="table-actions">
                        <button
                          className="edit-button"
                          onClick={() => guncellemeFormuAc(veli)}
                        >
                          Güncelle
                        </button>

                        <button
                          className="danger-button"
                          onClick={() => seciliVeliyiSil(veli.veli_id)}
                        >
                          Sil
                        </button>
                      </div>
                    </td>
                  )}
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={yoneticiMi ? 9 : 8} className="empty">
                  Kayıt bulunamadı.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default Veliler;