import { useEffect, useState } from "react";
import { useOdemeler } from "../hooks/useOdemeler";
import { listele } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";
import { useAuth } from "../auth/AuthContext";

const bosForm = {
  ogrenci_id: "",
  veli_id: "",
  miktar: "",
  odeme_tarihi: "",
  son_odeme_tarihi: "",
  durum: "Bekliyor",
  odeme_tipi: "",
  aciklama: "",
};

function Odemeler() {
  const { user } = useAuth();
  const yoneticiMi = user?.rol === "Yönetici";
  const {
    odemeler,
    arama,
    setArama,
    durum,
    setDurum,
    yukleniyor,
    hata,
    basariMesaji,
    filtrele,
    filtreleriTemizle,
    yeniOdemeEkle,
    mevcutOdemeyiGuncelle,
    seciliOdemeyiSil,
  } = useOdemeler();

  const [ogrenciler, setOgrenciler] = useState([]);
  const [veliler, setVeliler] = useState([]);
  const [formAcikMi, setFormAcikMi] = useState(false);
  const [duzenlemeModu, setDuzenlemeModu] = useState(false);
  const [seciliOdemeId, setSeciliOdemeId] = useState(null);
  const [form, setForm] = useState(bosForm);

  async function ogrencileriYukle() {
    try {
      const data = await listele(ENDPOINTS.ogrenciler, { durum: "Aktif" });
      setOgrenciler(data);
    } catch (error) {
      console.error("Öğrenciler yüklenirken hata:", error);
    }
  }
  async function ogrenciVelileriniYukle(ogrenciId) {
    if (!ogrenciId) {
      setVeliler([]);
      setForm((oncekiForm) => ({
        ...oncekiForm,
        veli_id: "",
      }));
      return;
    }

    try {
      const data = await listele(ENDPOINTS.veliler, { ogrenci_id: ogrenciId });
      setVeliler(data);

      if (data.length === 1) {
        setForm((oncekiForm) => ({
          ...oncekiForm,
          veli_id: data[0].veli_id,
        }));
      }
    } catch (error) {
      console.error("Öğrenci velileri yüklenirken hata:", error);
      setVeliler([]);
    }
  }

  useEffect(() => {
    ogrencileriYukle();
  }, []);

  function formDegistir(event) {
    const { name, value } = event.target;

    setForm((oncekiForm) => ({
      ...oncekiForm,
      [name]: value,
    }));

    if (name === "ogrenci_id") {
      ogrenciVelileriniYukle(value);
    }
  }

  function yeniOdemeFormuAc() {
    setForm(bosForm);
    setVeliler([]);
    setDuzenlemeModu(false);
    setSeciliOdemeId(null);
    setFormAcikMi(true);
  }

  async function guncellemeFormuAc(odeme) {
    setForm({
      ogrenci_id: odeme.ogrenci_id || "",
      veli_id: odeme.veli_id || "",
      miktar: odeme.miktar || "",
      odeme_tarihi: odeme.odeme_tarihi || "",
      son_odeme_tarihi: odeme.son_odeme_tarihi || "",
      durum: odeme.durum || "Bekliyor",
      odeme_tipi: odeme.odeme_tipi || "",
      aciklama: odeme.aciklama || "",
    });

    setSeciliOdemeId(odeme.odeme_id);
    setDuzenlemeModu(true);
    setFormAcikMi(true);

    try {
      const data = await listele(ENDPOINTS.veliler, {
        ogrenci_id: odeme.ogrenci_id,
      });
      setVeliler(data);
    } catch (error) {
      console.error("Ödeme güncelleme için veliler yüklenirken hata:", error);
      setVeliler([]);
    }
  }

  function formuKapat() {
    setForm(bosForm);
    setVeliler([]);
    setDuzenlemeModu(false);
    setSeciliOdemeId(null);
    setFormAcikMi(false);
  }

  async function formGonder(event) {
    event.preventDefault();

    const gonderilecekVeri = {
      ogrenci_id: Number(form.ogrenci_id),
      veli_id: form.veli_id ? Number(form.veli_id) : null,
      miktar: Number(form.miktar),
      odeme_tarihi: form.odeme_tarihi || null,
      son_odeme_tarihi: form.son_odeme_tarihi || null,
      durum: form.durum,
      odeme_tipi: form.odeme_tipi || null,
      aciklama: form.aciklama || null,
    };

    if (duzenlemeModu) {
      await mevcutOdemeyiGuncelle(seciliOdemeId, gonderilecekVeri);
    } else {
      await yeniOdemeEkle(gonderilecekVeri);
    }

    formuKapat();
  }

  function paraFormatla(deger) {
    return Number(deger || 0).toLocaleString("tr-TR", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  }

  function durumClass(durumDegeri) {
    if (durumDegeri === "Ödendi") {
      return "status";
    }

    if (durumDegeri === "Gecikti") {
      return "status passive";
    }

    return "status warning";
  }

  const toplamTutar = odemeler.reduce(
    (toplam, odeme) => toplam + Number(odeme.miktar || 0),
    0,
  );

  function sayfaBasligiGetir() {
    if (user?.rol === "Öğrenci") {
      return "Ödemelerim";
    }

    if (user?.rol === "Veli") {
      return "Öğrencimin Ödemeleri";
    }

    return "Ödeme Yönetimi";
  }

  function sayfaAciklamasiGetir() {
    if (user?.rol === "Öğrenci") {
      return "Size ait ödeme kayıtlarını görüntüleyebilirsiniz.";
    }

    if (user?.rol === "Veli") {
      return "Öğrencinizin ödeme durumunu takip edebilirsiniz.";
    }

    return "Öğrenci ödeme kayıtlarını yönetin.";
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>{sayfaBasligiGetir()}</h1>
          <p>{sayfaAciklamasiGetir()}</p>
        </div>

        <div className="header-actions">
          <span className="badge">Kayıt: {odemeler.length}</span>
          <span className="badge">Toplam: {paraFormatla(toplamTutar)} TL</span>

          {yoneticiMi && (
            <button className="primary-button" onClick={yeniOdemeFormuAc}>
              Yeni Ödeme
            </button>
          )}
        </div>
      </div>

      {hata && <div className="error-box">{hata}</div>}
      {basariMesaji && <div className="success-box">{basariMesaji}</div>}

      <form className="filter-card" onSubmit={filtrele}>
        <input
          type="text"
          placeholder="Öğrenci no, ad, soyad, veli veya telefon ara..."
          value={arama}
          onChange={(event) => setArama(event.target.value)}
        />

        <select
          value={durum}
          onChange={(event) => setDurum(event.target.value)}
        >
          <option value="">Tüm Durumlar</option>
          <option value="Ödendi">Ödendi</option>
          <option value="Bekliyor">Bekliyor</option>
          <option value="Gecikti">Gecikti</option>
          <option value="İptal">İptal</option>
        </select>

        <button type="submit">Ara / Filtrele</button>

        <button type="button" className="secondary" onClick={filtreleriTemizle}>
          Temizle
        </button>
      </form>

      {formAcikMi && (
        <form className="form-card" onSubmit={formGonder}>
          <div className="form-title-row">
            <h2>{duzenlemeModu ? "Ödeme Güncelle" : "Yeni Ödeme Ekle"}</h2>

            <button type="button" className="secondary" onClick={formuKapat}>
              İptal
            </button>
          </div>

          <div className="form-grid">
            <div>
              <label>Öğrenci</label>
              <select
                name="ogrenci_id"
                value={form.ogrenci_id}
                onChange={formDegistir}
                required
              >
                <option value="">Öğrenci Seç</option>

                {ogrenciler.map((ogrenci) => (
                  <option key={ogrenci.ogrenci_id} value={ogrenci.ogrenci_id}>
                    {ogrenci.ogrenci_no} - {ogrenci.ad} {ogrenci.soyad}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label>Veli</label>
              <select
                name="veli_id"
                value={form.veli_id}
                onChange={formDegistir}
                disabled={!form.ogrenci_id}
              >
                <option value="">
                  {form.ogrenci_id ? "Veli Seç" : "Önce öğrenci seç"}
                </option>

                {veliler.map((veli) => (
                  <option key={veli.veli_id} value={veli.veli_id}>
                    {veli.ad} {veli.soyad}
                    {veli.yakinlik ? ` - ${veli.yakinlik}` : ""}
                    {veli.asil_veli_mi ? " / Asıl Veli" : ""}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label>Miktar</label>
              <input
                type="number"
                step="0.01"
                min="0"
                name="miktar"
                value={form.miktar}
                onChange={formDegistir}
                placeholder="Örn: 5000"
                required
              />
            </div>

            <div>
              <label>Ödeme Tarihi</label>
              <input
                type="date"
                name="odeme_tarihi"
                value={form.odeme_tarihi}
                onChange={formDegistir}
              />
            </div>

            <div>
              <label>Son Ödeme Tarihi</label>
              <input
                type="date"
                name="son_odeme_tarihi"
                value={form.son_odeme_tarihi}
                onChange={formDegistir}
              />
            </div>

            <div>
              <label>Durum</label>
              <select name="durum" value={form.durum} onChange={formDegistir}>
                <option value="Ödendi">Ödendi</option>
                <option value="Bekliyor">Bekliyor</option>
                <option value="Gecikti">Gecikti</option>
                <option value="İptal">İptal</option>
              </select>
            </div>

            <div>
              <label>Ödeme Tipi</label>
              <select
                name="odeme_tipi"
                value={form.odeme_tipi}
                onChange={formDegistir}
              >
                <option value="">Seçilmedi</option>
                <option value="Nakit">Nakit</option>
                <option value="Kredi Kartı">Kredi Kartı</option>
                <option value="Havale/EFT">Havale/EFT</option>
              </select>
            </div>
          </div>

          <div>
            <label>Açıklama</label>
            <textarea
              name="aciklama"
              value={form.aciklama}
              onChange={formDegistir}
              rows="3"
              placeholder="Ödeme açıklaması"
            />
          </div>

          <button type="submit" className="primary-button">
            {duzenlemeModu ? "Bilgileri Güncelle" : "Ödemeyi Kaydet"}
          </button>
        </form>
      )}

      {yukleniyor && <div className="info-box">İşlem yapılıyor...</div>}

      <div className="table-card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Öğrenci</th>
              <th>Veli</th>
              <th>Miktar</th>
              <th>Ödeme Tarihi</th>
              <th>Son Tarih</th>
              <th>Durum</th>
              <th>Ödeme Tipi</th>
              <th>Açıklama</th>
              {yoneticiMi && <th>İşlem</th>}
            </tr>
          </thead>

          <tbody>
            {odemeler.length > 0 ? (
              odemeler.map((odeme) => (
                <tr key={odeme.odeme_id}>
                  <td>{odeme.odeme_id}</td>
                  <td>
                    {odeme.ogrenci_no} - {odeme.ogrenci_ad}{" "}
                    {odeme.ogrenci_soyad}
                  </td>
                  <td>
                    {odeme.veli_ad
                      ? `${odeme.veli_ad} ${odeme.veli_soyad}`
                      : "-"}
                  </td>
                  <td>{paraFormatla(odeme.miktar)} TL</td>
                  <td>{odeme.odeme_tarihi || "-"}</td>
                  <td>{odeme.son_odeme_tarihi || "-"}</td>
                  <td>
                    <span className={durumClass(odeme.durum)}>
                      {odeme.durum}
                    </span>
                  </td>
                  <td>{odeme.odeme_tipi || "-"}</td>
                  <td>{odeme.aciklama || "-"}</td>
                  {yoneticiMi && (
                    <td>
                      <div className="table-actions">
                        <button
                          className="edit-button"
                          onClick={() => guncellemeFormuAc(odeme)}
                        >
                          Güncelle
                        </button>

                        <button
                          className="danger-button"
                          onClick={() => seciliOdemeyiSil(odeme.odeme_id)}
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
                <td colSpan={yoneticiMi ? "10" : "9"} className="empty">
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

export default Odemeler;
