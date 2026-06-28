import { useEffect, useState } from "react";
import { useOgrenciler } from "../hooks/useOgrenciler";
import { useAuth } from "../auth/AuthContext";
import { listele } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";

const bosForm = {
  ogrenci_no: "",
  ad: "",
  soyad: "",
  tc_no: "",
  dogum_tarihi: "",
  telefon: "",
  email: "",
  adres: "",
  kayit_tarihi: "",
  durum: "Aktif",

  veli_ad: "",
  veli_soyad: "",
  veli_tc_no: "",
  veli_telefon: "",
  veli_email: "",
  veli_adres: "",
  yakinlik_derecesi: "",

  ders_ids: [],
};

function Ogrenciler() {
  const { user } = useAuth();
  const yoneticiMi = user?.rol === "Yönetici";

  const {
    ogrenciler,
    arama,
    setArama,
    durum,
    setDurum,
    yukleniyor,
    hata,
    basariMesaji,
    filtrele,
    filtreleriTemizle,
    yeniOgrenciEkle,
    mevcutOgrenciyiGuncelle,
    seciliOgrenciyiSil,
  } = useOgrenciler();

  const [dersler, setDersler] = useState([]);
  const [formAcikMi, setFormAcikMi] = useState(false);
  const [duzenlemeModu, setDuzenlemeModu] = useState(false);
  const [seciliOgrenciId, setSeciliOgrenciId] = useState(null);
  const [form, setForm] = useState(bosForm);

  async function dersleriYukle() {
    try {
      const data = await listele(ENDPOINTS.dersler, {
        aktif_mi: "true",
      });

      setDersler(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error("Dersler yüklenirken hata:", error);
      setDersler([]);
    }
  }

  useEffect(() => {
    if (yoneticiMi) {
      dersleriYukle();
    }
  }, [yoneticiMi]);

  function dersSecimiDegistir(dersId) {
    setForm((oncekiForm) => {
      const mevcutDersler = Array.isArray(oncekiForm.ders_ids)
        ? oncekiForm.ders_ids
        : [];

      if (mevcutDersler.includes(dersId)) {
        return {
          ...oncekiForm,
          ders_ids: mevcutDersler.filter((id) => id !== dersId),
        };
      }

      return {
        ...oncekiForm,
        ders_ids: [...mevcutDersler, dersId],
      };
    });
  }

  function formDegistir(event) {
    const { name, value } = event.target;

    setForm((oncekiForm) => ({
      ...oncekiForm,
      [name]: value,
    }));
  }

  function yeniOgrenciFormuAc() {
    setForm({
      ...bosForm,
      ders_ids: [],
    });

    setDuzenlemeModu(false);
    setSeciliOgrenciId(null);
    setFormAcikMi(true);
  }

  function guncellemeFormuAc(ogrenci) {
    setForm({
      ogrenci_no: ogrenci?.ogrenci_no || "",
      ad: ogrenci?.ad || "",
      soyad: ogrenci?.soyad || "",
      tc_no: ogrenci?.tc_no || "",
      dogum_tarihi: ogrenci?.dogum_tarihi || "",
      telefon: ogrenci?.telefon || "",
      email: ogrenci?.email || "",
      adres: ogrenci?.adres || "",
      kayit_tarihi: ogrenci?.kayit_tarihi || "",
      durum: ogrenci?.durum || "Aktif",

      veli_ad: ogrenci?.veli_ad || "",
      veli_soyad: ogrenci?.veli_soyad || "",
      veli_tc_no: ogrenci?.veli_tc_no || "",
      veli_telefon: ogrenci?.veli_telefon || "",
      veli_email: ogrenci?.veli_email || "",
      veli_adres: ogrenci?.veli_adres || "",
      yakinlik_derecesi: ogrenci?.yakinlik_derecesi || "",

      ders_ids: Array.isArray(ogrenci?.ders_ids)
        ? ogrenci.ders_ids.map((dersId) => Number(dersId))
        : [],
    });

    setSeciliOgrenciId(ogrenci.ogrenci_id);
    setDuzenlemeModu(true);
    setFormAcikMi(true);
  }

  function formuKapat() {
    setForm(bosForm);
    setDuzenlemeModu(false);
    setSeciliOgrenciId(null);
    setFormAcikMi(false);
  }

  async function formGonder(event) {
    event.preventDefault();

    const gonderilecekVeri = {
      ogrenci_no: form.ogrenci_no,
      ad: form.ad,
      soyad: form.soyad,
      tc_no: form.tc_no,
      dogum_tarihi: form.dogum_tarihi,
      telefon: form.telefon,
      email: form.email,
      adres: form.adres,
      kayit_tarihi: form.kayit_tarihi,
      durum: form.durum,

      veli_ad: form.veli_ad,
      veli_soyad: form.veli_soyad,
      veli_tc_no: form.veli_tc_no,
      veli_telefon: form.veli_telefon,
      veli_email: form.veli_email,
      veli_adres: form.veli_adres,
      yakinlik_derecesi: form.yakinlik_derecesi,

      ders_ids: Array.isArray(form.ders_ids) ? form.ders_ids : [],
    };

    if (duzenlemeModu) {
      await mevcutOgrenciyiGuncelle(seciliOgrenciId, gonderilecekVeri);
    } else {
      await yeniOgrenciEkle(gonderilecekVeri);
    }

    formuKapat();
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Öğrenci Yönetimi</h1>
          <p>
            Öğrenci, veli ve ders kayıtlarını tek ekrandan profesyonel şekilde
            yönetin.
          </p>
        </div>

        <div className="header-actions">
          <span className="badge">Toplam: {ogrenciler.length}</span>

          {yoneticiMi && (
            <button className="primary-button" onClick={yeniOgrenciFormuAc}>
              Yeni Öğrenci
            </button>
          )}
        </div>
      </div>

      {hata && <div className="error-box">{hata}</div>}
      {basariMesaji && <div className="success-box">{basariMesaji}</div>}

      <form className="filter-card" onSubmit={filtrele}>
        <input
          type="text"
          placeholder="Öğrenci no, ad, soyad, TC, telefon, email veya veli ara..."
          value={arama}
          onChange={(event) => setArama(event.target.value)}
        />

        <select
          value={durum}
          onChange={(event) => setDurum(event.target.value)}
        >
          <option value="">Tüm Durumlar</option>
          <option value="Aktif">Aktif</option>
          <option value="Pasif">Pasif</option>
          <option value="Mezun">Mezun</option>
          <option value="Kaydı Silindi">Kaydı Silindi</option>
        </select>

        <button type="submit">Ara / Filtrele</button>

        <button type="button" className="secondary" onClick={filtreleriTemizle}>
          Temizle
        </button>
      </form>

      {formAcikMi && yoneticiMi && (
        <form className="form-card" onSubmit={formGonder}>
          <div className="form-title-row">
            <h2>{duzenlemeModu ? "Öğrenci Güncelle" : "Yeni Öğrenci Ekle"}</h2>

            <button type="button" className="secondary" onClick={formuKapat}>
              İptal
            </button>
          </div>

          <h3 className="section-title">Öğrenci Bilgileri</h3>

          <div className="form-grid">
            <div>
              <label>Öğrenci No</label>
              <input
                name="ogrenci_no"
                value={form.ogrenci_no}
                onChange={formDegistir}
                placeholder="Örn: OGR-1025"
                required
              />
            </div>

            <div>
              <label>Ad</label>
              <input
                name="ad"
                value={form.ad}
                onChange={formDegistir}
                placeholder="Örn: Atıf"
                required
              />
            </div>

            <div>
              <label>Soyad</label>
              <input
                name="soyad"
                value={form.soyad}
                onChange={formDegistir}
                placeholder="Örn: Er"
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
              <label>Doğum Tarihi</label>
              <input
                type="date"
                name="dogum_tarihi"
                value={form.dogum_tarihi}
                onChange={formDegistir}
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
              <label>Öğrenci Email</label>
              <input
                type="email"
                name="email"
                value={form.email}
                onChange={formDegistir}
                placeholder="ogrenci@email.com"
              />
            </div>

            <div>
              <label>Kayıt Tarihi</label>
              <input
                type="date"
                name="kayit_tarihi"
                value={form.kayit_tarihi}
                onChange={formDegistir}
              />
            </div>

            <div>
              <label>Durum</label>
              <select name="durum" value={form.durum} onChange={formDegistir}>
                <option value="Aktif">Aktif</option>
                <option value="Pasif">Pasif</option>
                <option value="Mezun">Mezun</option>
                <option value="Kaydı Silindi">Kaydı Silindi</option>
              </select>
            </div>

            <div className="full-width-field">
              <label>Öğrenci Adresi</label>
              <textarea
                name="adres"
                value={form.adres}
                onChange={formDegistir}
                rows="3"
                placeholder="Öğrenci adresi"
              />
            </div>
          </div>

          <h3 className="section-title">Veli Bilgileri</h3>

          <div className="form-grid">
            <div>
              <label>Veli Adı</label>
              <input
                name="veli_ad"
                value={form.veli_ad}
                onChange={formDegistir}
                placeholder="Örn: Hasan"
              />
            </div>

            <div>
              <label>Veli Soyadı</label>
              <input
                name="veli_soyad"
                value={form.veli_soyad}
                onChange={formDegistir}
                placeholder="Örn: Yılmaz"
              />
            </div>

            <div>
              <label>Veli TC No</label>
              <input
                name="veli_tc_no"
                value={form.veli_tc_no}
                onChange={formDegistir}
                maxLength="11"
                placeholder="11 haneli TC"
              />
            </div>

            <div>
              <label>Veli Telefon</label>
              <input
                name="veli_telefon"
                value={form.veli_telefon}
                onChange={formDegistir}
                placeholder="05550000000"
              />
            </div>

            <div>
              <label>Veli Email</label>
              <input
                type="email"
                name="veli_email"
                value={form.veli_email}
                onChange={formDegistir}
                placeholder="veli@email.com"
              />
            </div>

            <div>
              <label>Yakınlık Derecesi</label>
              <select
                name="yakinlik_derecesi"
                value={form.yakinlik_derecesi}
                onChange={formDegistir}
              >
                <option value="">Seçiniz</option>
                <option value="Anne">Anne</option>
                <option value="Baba">Baba</option>
                <option value="Kardeş">Kardeş</option>
                <option value="Akraba">Akraba</option>
                <option value="Diğer">Diğer</option>
              </select>
            </div>

            <div className="full-width-field">
              <label>Veli Adresi</label>
              <textarea
                name="veli_adres"
                value={form.veli_adres}
                onChange={formDegistir}
                rows="3"
                placeholder="Veli adresi"
              />
            </div>
          </div>

          <h3 className="section-title">Alacağı Dersler</h3>

          <div className="full-width-field">
            {dersler.length > 0 ? (
              <div className="lesson-checkbox-grid">
                {dersler.map((ders) => (
                  <label key={ders.ders_id}>
                    <input
                      type="checkbox"
                      checked={
                        Array.isArray(form.ders_ids) &&
                        form.ders_ids.includes(Number(ders.ders_id))
                      }
                      onChange={() =>
                        dersSecimiDegistir(Number(ders.ders_id))
                      }
                    />

                    <span>
                      {ders.ders_kodu ? `${ders.ders_kodu} - ` : ""}
                      {ders.ders_adi}
                      {ders.ogretmen_ad && ders.ogretmen_soyad
                        ? ` / ${ders.ogretmen_ad} ${ders.ogretmen_soyad}`
                        : ""}
                    </span>
                  </label>
                ))}
              </div>
            ) : (
              <div className="info-box">
                Aktif ders bulunamadı. Önce Dersler ekranından aktif ders
                ekleyin.
              </div>
            )}
          </div>

          <button type="submit" className="primary-button">
            {duzenlemeModu ? "Bilgileri Güncelle" : "Öğrenciyi Kaydet"}
          </button>
        </form>
      )}

      {yukleniyor && <div className="info-box">İşlem yapılıyor...</div>}

      <div className="table-card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Öğrenci No</th>
              <th>Ad Soyad</th>
              <th>Email</th>
              <th>Veli</th>
              <th>Telefon</th>
              <th>Kayıt Tarihi</th>
              <th>Durum</th>
              {yoneticiMi && <th>İşlem</th>}
            </tr>
          </thead>

          <tbody>
            {ogrenciler.length > 0 ? (
              ogrenciler.map((ogrenci) => (
                <tr key={ogrenci.ogrenci_id}>
                  <td>{ogrenci.ogrenci_id}</td>
                  <td>{ogrenci.ogrenci_no}</td>
                  <td>
                    {ogrenci.ad} {ogrenci.soyad}
                  </td>
                  <td>{ogrenci.email || "-"}</td>
                  <td>
                    {ogrenci.veli_ad
                      ? `${ogrenci.veli_ad} ${ogrenci.veli_soyad || ""}`
                      : "-"}
                  </td>
                  <td>{ogrenci.telefon || "-"}</td>
                  <td>{ogrenci.kayit_tarihi || "-"}</td>
                  <td>
                    <span className="status">{ogrenci.durum}</span>
                  </td>

                  {yoneticiMi && (
                    <td>
                      <div className="table-actions">
                        <button
                          className="edit-button"
                          onClick={() => guncellemeFormuAc(ogrenci)}
                        >
                          Güncelle
                        </button>

                        <button
                          className="danger-button"
                          onClick={() => seciliOgrenciyiSil(ogrenci.ogrenci_id)}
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

export default Ogrenciler;