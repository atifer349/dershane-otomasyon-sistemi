import { useEffect, useState } from "react";
import { useDersler } from "../hooks/useDersler";
import { listele } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";
import { useAuth } from "../auth/AuthContext";

const bosForm = {
  ders_kodu: "",
  ders_adi: "",
  ogretmen_id: "",
  aciklama: "",
  aktif_mi: true,
};

function Dersler() {
  const { user } = useAuth();
  const yoneticiMi = user?.rol === "Yönetici";

  const {
    dersler,
    arama,
    setArama,
    aktifMi,
    setAktifMi,
    yukleniyor,
    hata,
    basariMesaji,
    filtrele,
    filtreleriTemizle,
    yeniDersEkle,
    mevcutDersiGuncelle,
    seciliDersiSil,
  } = useDersler();

  const [ogretmenler, setOgretmenler] = useState([]);
  const [formAcikMi, setFormAcikMi] = useState(false);
  const [duzenlemeModu, setDuzenlemeModu] = useState(false);
  const [seciliDersId, setSeciliDersId] = useState(null);
  const [form, setForm] = useState(bosForm);

  function sayfaBasligiGetir() {
    if (user?.rol === "Öğrenci") {
      return "Derslerim";
    }

    if (user?.rol === "Öğretmen") {
      return "Derslerim";
    }

    if (user?.rol === "Veli") {
      return "Öğrencimin Dersleri";
    }

    return "Ders Yönetimi";
  }

  function sayfaAciklamasiGetir() {
    if (user?.rol === "Öğrenci") {
      return "Kayıtlı olduğunuz dersleri görüntüleyebilirsiniz.";
    }

    if (user?.rol === "Öğretmen") {
      return "Size atanmış dersleri görüntüleyebilirsiniz.";
    }

    if (user?.rol === "Veli") {
      return "Öğrencinizin kayıtlı olduğu dersleri görüntüleyebilirsiniz.";
    }

    return "Dersleri listeleme, öğretmen atama, ekleme, güncelleme ve silme ekranı.";
  }

  async function ogretmenleriYukle() {
    try {
      const data = await listele(ENDPOINTS.ogretmenler, {
        durum: "Aktif",
      });

      setOgretmenler(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error("Öğretmenler yüklenirken hata:", error);
      setOgretmenler([]);
    }
  }

  useEffect(() => {
    if (yoneticiMi) {
      ogretmenleriYukle();
    }
  }, [yoneticiMi]);

  function formDegistir(event) {
    const { name, value, type, checked } = event.target;

    setForm((oncekiForm) => ({
      ...oncekiForm,
      [name]: type === "checkbox" ? checked : value,
    }));
  }

  function yeniDersFormuAc() {
    setForm({
      ...bosForm,
      aktif_mi: true,
    });

    setDuzenlemeModu(false);
    setSeciliDersId(null);
    setFormAcikMi(true);
  }

  function guncellemeFormuAc(ders) {
    setForm({
      ders_kodu: ders?.ders_kodu || "",
      ders_adi: ders?.ders_adi || "",
      ogretmen_id: ders?.ogretmen_id ? String(ders.ogretmen_id) : "",
      aciklama: ders?.aciklama || "",
      aktif_mi: Boolean(ders?.aktif_mi),
    });

    setSeciliDersId(ders.ders_id);
    setDuzenlemeModu(true);
    setFormAcikMi(true);
  }

  function formuKapat() {
    setForm(bosForm);
    setDuzenlemeModu(false);
    setSeciliDersId(null);
    setFormAcikMi(false);
  }

  async function formGonder(event) {
    event.preventDefault();

    const gonderilecekVeri = {
      ders_kodu: form.ders_kodu,
      ders_adi: form.ders_adi,
      ogretmen_id: form.ogretmen_id === "" ? null : Number(form.ogretmen_id),
      aciklama: form.aciklama,
      aktif_mi: Boolean(form.aktif_mi),
    };

    if (duzenlemeModu) {
      await mevcutDersiGuncelle(seciliDersId, gonderilecekVeri);
    } else {
      await yeniDersEkle(gonderilecekVeri);
    }

    formuKapat();
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>{sayfaBasligiGetir()}</h1>
          <p>{sayfaAciklamasiGetir()}</p>
        </div>

        <div className="header-actions">
          <span className="badge">Toplam: {dersler.length}</span>

          {yoneticiMi && (
            <button className="primary-button" onClick={yeniDersFormuAc}>
              Yeni Ders
            </button>
          )}
        </div>
      </div>

      {hata && <div className="error-box">{hata}</div>}
      {basariMesaji && <div className="success-box">{basariMesaji}</div>}

      <form className="filter-card" onSubmit={filtrele}>
        <input
          type="text"
          placeholder="Ders adı, ders kodu, öğretmen veya branş ara..."
          value={arama}
          onChange={(event) => setArama(event.target.value)}
        />

        <select
          value={aktifMi}
          onChange={(event) => setAktifMi(event.target.value)}
        >
          <option value="">Tüm Dersler</option>
          <option value="true">Aktif Dersler</option>
          <option value="false">Pasif Dersler</option>
        </select>

        <button type="submit">Ara / Filtrele</button>

        <button type="button" className="secondary" onClick={filtreleriTemizle}>
          Temizle
        </button>
      </form>

      {formAcikMi && yoneticiMi && (
        <form className="form-card" onSubmit={formGonder}>
          <div className="form-title-row">
            <h2>{duzenlemeModu ? "Ders Güncelle" : "Yeni Ders Ekle"}</h2>

            <button type="button" className="secondary" onClick={formuKapat}>
              İptal
            </button>
          </div>

          <div className="form-grid">
            <div>
              <label>Ders Adı</label>
              <input
                name="ders_adi"
                value={form.ders_adi}
                onChange={formDegistir}
                placeholder="Örn: Matematik"
                required
              />
            </div>

            <div>
              <label>Ders Kodu</label>
              <input
                name="ders_kodu"
                value={form.ders_kodu}
                onChange={formDegistir}
                placeholder="Örn: MAT101"
                required
              />
            </div>

            <div>
              <label>Öğretmen</label>
              <select
                name="ogretmen_id"
                value={form.ogretmen_id}
                onChange={formDegistir}
              >
                <option value="">Öğretmen seçiniz</option>

                {ogretmenler.map((ogretmen) => (
                  <option
                    key={ogretmen.ogretmen_id}
                    value={ogretmen.ogretmen_id}
                  >
                    {ogretmen.ad} {ogretmen.soyad}
                    {ogretmen.brans ? ` - ${ogretmen.brans}` : ""}
                  </option>
                ))}
              </select>
            </div>

            <div className="checkbox-field">
              <label>
                <input
                  type="checkbox"
                  name="aktif_mi"
                  checked={form.aktif_mi}
                  onChange={formDegistir}
                />
                Aktif Ders
              </label>
            </div>
          </div>

          <div>
            <label>Açıklama</label>
            <textarea
              name="aciklama"
              value={form.aciklama}
              onChange={formDegistir}
              rows="3"
              placeholder="Ders açıklaması"
            />
          </div>

          <button type="submit" className="primary-button">
            {duzenlemeModu ? "Bilgileri Güncelle" : "Dersi Kaydet"}
          </button>
        </form>
      )}

      {yukleniyor && <div className="info-box">İşlem yapılıyor...</div>}

      <div className="table-card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Ders Adı</th>
              <th>Ders Kodu</th>
              <th>Öğretmen</th>
              <th>Branş</th>
              <th>Durum</th>
              <th>Açıklama</th>
              {yoneticiMi && <th>İşlem</th>}
            </tr>
          </thead>

          <tbody>
            {dersler.length > 0 ? (
              dersler.map((ders) => (
                <tr key={ders.ders_id}>
                  <td>{ders.ders_id}</td>
                  <td>{ders.ders_adi}</td>
                  <td>{ders.ders_kodu || "-"}</td>
                  <td>
                    {ders.ogretmen_ad
                      ? `${ders.ogretmen_ad} ${ders.ogretmen_soyad || ""}`
                      : "Öğretmen atanmadı"}
                  </td>
                  <td>{ders.ogretmen_brans || "-"}</td>
                  <td>
                    <span
                      className={ders.aktif_mi ? "status" : "status passive"}
                    >
                      {ders.aktif_mi ? "Aktif" : "Pasif"}
                    </span>
                  </td>
                  <td>{ders.aciklama || "-"}</td>

                  {yoneticiMi && (
                    <td>
                      <div className="table-actions">
                        <button
                          className="edit-button"
                          onClick={() => guncellemeFormuAc(ders)}
                        >
                          Güncelle
                        </button>

                        <button
                          className="danger-button"
                          onClick={() => seciliDersiSil(ders.ders_id)}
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
                <td colSpan={yoneticiMi ? 8 : 7} className="empty">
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

export default Dersler;