import { useState } from "react";
import { useOgretmenler } from "../hooks/useOgretmenler";
import { useAuth } from "../auth/AuthContext";

const bosForm = {
  ad: "",
  soyad: "",
  tc_no: "",
  telefon: "",
  email: "",
  brans: "",
  durum: "Aktif",
};

function Ogretmenler() {
  const { user } = useAuth();
  const yoneticiMi = user?.rol === "Yönetici";
  const {
    ogretmenler,
    arama,
    setArama,
    brans,
    setBrans,
    durum,
    setDurum,
    yukleniyor,
    hata,
    basariMesaji,
    filtrele,
    filtreleriTemizle,
    yeniOgretmenEkle,
    mevcutOgretmeniGuncelle,
    seciliOgretmeniSil,
  } = useOgretmenler();

  const [formAcikMi, setFormAcikMi] = useState(false);
  const [duzenlemeModu, setDuzenlemeModu] = useState(false);
  const [seciliOgretmenId, setSeciliOgretmenId] = useState(null);
  const [form, setForm] = useState(bosForm);

  function formDegistir(event) {
    const { name, value } = event.target;

    setForm((oncekiForm) => ({
      ...oncekiForm,
      [name]: value,
    }));
  }

  function yeniOgretmenFormuAc() {
    setForm(bosForm);
    setDuzenlemeModu(false);
    setSeciliOgretmenId(null);
    setFormAcikMi(true);
  }

  function guncellemeFormuAc(ogretmen) {
    setForm({
      ad: ogretmen.ad || "",
      soyad: ogretmen.soyad || "",
      tc_no: ogretmen.tc_no || "",
      telefon: ogretmen.telefon || "",
      email: ogretmen.email || "",
      brans: ogretmen.brans || "",
      durum: ogretmen.durum || "Aktif",
    });

    setSeciliOgretmenId(ogretmen.ogretmen_id);
    setDuzenlemeModu(true);
    setFormAcikMi(true);
  }

  function formuKapat() {
    setForm(bosForm);
    setDuzenlemeModu(false);
    setSeciliOgretmenId(null);
    setFormAcikMi(false);
  }

  async function formGonder(event) {
    event.preventDefault();

    const gonderilecekVeri = {
      ad: form.ad,
      soyad: form.soyad,
      tc_no: form.tc_no || null,
      telefon: form.telefon || null,
      email: form.email || null,
      brans: form.brans || null,
    };

    if (duzenlemeModu) {
      await mevcutOgretmeniGuncelle(seciliOgretmenId, {
        ...gonderilecekVeri,
        durum: form.durum,
      });
    } else {
      await yeniOgretmenEkle(gonderilecekVeri);
    }

    formuKapat();
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Öğretmen Yönetimi</h1>
          <p>
            Öğretmen bilgilerini listeleme, arama, ekleme, güncelleme ve silme
            ekranı.
          </p>
        </div>

        <div className="header-actions">
          <span className="badge">Toplam: {ogretmenler.length}</span>

          {yoneticiMi && (
            <button className="primary-button" onClick={yeniOgretmenFormuAc}>
              Yeni Öğretmen
            </button>
          )}
        </div>
      </div>

      {hata && <div className="error-box">{hata}</div>}
      {basariMesaji && <div className="success-box">{basariMesaji}</div>}

      <form className="filter-card" onSubmit={filtrele}>
        <input
          type="text"
          placeholder="Ad, soyad, TC, telefon veya email ara..."
          value={arama}
          onChange={(event) => setArama(event.target.value)}
        />

        <input
          type="text"
          placeholder="Branş ara..."
          value={brans}
          onChange={(event) => setBrans(event.target.value)}
        />

        <select
          value={durum}
          onChange={(event) => setDurum(event.target.value)}
        >
          <option value="">Tüm Durumlar</option>
          <option value="Aktif">Aktif</option>
          <option value="Pasif">Pasif</option>
          <option value="Ayrıldı">Ayrıldı</option>
        </select>

        <button type="submit">Ara / Filtrele</button>

        <button type="button" className="secondary" onClick={filtreleriTemizle}>
          Temizle
        </button>
      </form>

      {formAcikMi && (
        <form className="form-card" onSubmit={formGonder}>
          <div className="form-title-row">
            <h2>
              {duzenlemeModu ? "Öğretmen Güncelle" : "Yeni Öğretmen Ekle"}
            </h2>

            <button type="button" className="secondary" onClick={formuKapat}>
              İptal
            </button>
          </div>

          <div className="form-grid">
            <div>
              <label>Ad</label>
              <input
                name="ad"
                value={form.ad}
                onChange={formDegistir}
                placeholder="Örn: Ahmet"
                required
              />
            </div>

            <div>
              <label>Soyad</label>
              <input
                name="soyad"
                value={form.soyad}
                onChange={formDegistir}
                placeholder="Örn: Kaya"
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
                placeholder="05551234567"
              />
            </div>

            <div>
              <label>Email</label>
              <input
                name="email"
                value={form.email}
                onChange={formDegistir}
                placeholder="ornek@dershane.com"
              />
            </div>

            <div>
              <label>Branş</label>
              <input
                name="brans"
                value={form.brans}
                onChange={formDegistir}
                placeholder="Matematik"
              />
            </div>

            {duzenlemeModu && (
              <div>
                <label>Durum</label>
                <select name="durum" value={form.durum} onChange={formDegistir}>
                  <option value="Aktif">Aktif</option>
                  <option value="Pasif">Pasif</option>
                  <option value="Ayrıldı">Ayrıldı</option>
                </select>
              </div>
            )}
          </div>

          <button type="submit" className="primary-button">
            {duzenlemeModu ? "Bilgileri Güncelle" : "Öğretmeni Kaydet"}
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
              <th>Branş</th>
              <th>İşe Başlama</th>
              <th>Durum</th>
              {yoneticiMi && <th>İşlem</th>}
            </tr>
          </thead>

          <tbody>
            {ogretmenler.length > 0 ? (
              ogretmenler.map((ogretmen) => (
                <tr key={ogretmen.ogretmen_id}>
                  <td>{ogretmen.ogretmen_id}</td>
                  <td>
                    {ogretmen.ad} {ogretmen.soyad}
                  </td>
                  <td>{ogretmen.tc_no || "-"}</td>
                  <td>{ogretmen.telefon || "-"}</td>
                  <td>{ogretmen.email || "-"}</td>
                  <td>{ogretmen.brans || "-"}</td>
                  <td>{ogretmen.ise_baslama_tarihi || "-"}</td>
                  <td>
                    <span className="status">{ogretmen.durum}</span>
                  </td>
                  {yoneticiMi && (
                    <td>
                      <div className="table-actions">
                        <button
                          className="edit-button"
                          onClick={() => guncellemeFormuAc(ogretmen)}
                        >
                          Güncelle
                        </button>

                        <button
                          className="danger-button"
                          onClick={() =>
                            seciliOgretmeniSil(ogretmen.ogretmen_id)
                          }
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

export default Ogretmenler;
