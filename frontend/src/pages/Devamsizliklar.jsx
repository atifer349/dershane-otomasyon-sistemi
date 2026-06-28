import { useEffect, useState } from "react";
import { useDevamsizliklar } from "../hooks/useDevamsizliklar";
import { listele } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";
import { useAuth } from "../auth/AuthContext";

const bugun = new Date().toISOString().split("T")[0];

const bosForm = {
  ogrenci_id: "",
  ders_id: "",
  ogretmen_id: "",
  tarih: bugun,
  durum: "Geldi",
  aciklama: "",
};

function Devamsizliklar() {
  const { user } = useAuth();

  const yoneticiMi = user?.rol === "Yönetici";
  const ogretmenMi = user?.rol === "Öğretmen";
  const devamsizlikYazabilirMi = yoneticiMi || ogretmenMi;

  function sayfaBasligiGetir() {
    if (user?.rol === "Öğrenci") {
      return "Devamsızlığım";
    }

    if (user?.rol === "Veli") {
      return "Öğrencimin Devamsızlığı";
    }

    if (user?.rol === "Öğretmen") {
      return "Yoklama Yönetimi";
    }

    return "Devamsızlık Yönetimi";
  }

  function sayfaAciklamasiGetir() {
    if (user?.rol === "Öğrenci") {
      return "Size ait devamsızlık kayıtlarını görüntüleyebilirsiniz.";
    }

    if (user?.rol === "Veli") {
      return "Öğrencinizin devamsızlık kayıtlarını görüntüleyebilirsiniz.";
    }

    if (user?.rol === "Öğretmen") {
      return "Kendi dersleriniz için yoklama ve devamsızlık kaydı oluşturabilirsiniz.";
    }

    return "Öğrencilerin ders bazlı yoklama ve devamsızlık kayıtlarını yönetin.";
  }

  const {
    devamsizliklar,
    arama,
    setArama,
    durum,
    setDurum,
    tarih,
    setTarih,
    yukleniyor,
    hata,
    basariMesaji,
    filtrele,
    filtreleriTemizle,
    yeniDevamsizlikEkle,
    mevcutDevamsizligiGuncelle,
    seciliDevamsizligiSil,
  } = useDevamsizliklar();

  const [ogrenciler, setOgrenciler] = useState([]);
  const [dersler, setDersler] = useState([]);
  const [ogretmenler, setOgretmenler] = useState([]);

  const [formAcikMi, setFormAcikMi] = useState(false);
  const [duzenlemeModu, setDuzenlemeModu] = useState(false);
  const [seciliDevamsizlikId, setSeciliDevamsizlikId] = useState(null);
  const [form, setForm] = useState(bosForm);

  async function secimVerileriniYukle() {
    if (!devamsizlikYazabilirMi) {
      return;
    }

    try {
      const [ogrenciData, dersData, ogretmenData] = await Promise.all([
        listele(ENDPOINTS.ogrenciler, { durum: "Aktif" }),
        listele(ENDPOINTS.dersler, { aktif_mi: "true" }),
        listele(ENDPOINTS.ogretmenler, { durum: "Aktif" }),
      ]);

      setOgrenciler(ogrenciData);
      setDersler(dersData);
      setOgretmenler(ogretmenData);

      if (user?.rol === "Öğretmen" && ogretmenData.length === 1) {
        setForm((oncekiForm) => ({
          ...oncekiForm,
          ogretmen_id: ogretmenData[0].ogretmen_id,
        }));
      }
    } catch (error) {
      console.error("Form seçim verileri yüklenirken hata:", error);
    }
  }

  useEffect(() => {
    if (user && devamsizlikYazabilirMi) {
      secimVerileriniYukle();
    }
  }, [user, devamsizlikYazabilirMi]);

  function formDegistir(event) {
    const { name, value } = event.target;

    if (name === "ders_id") {
      const seciliDers = dersler.find(
        (ders) => String(ders.ders_id) === String(value),
      );

      setForm((oncekiForm) => ({
        ...oncekiForm,
        ders_id: value,
        ogretmen_id: seciliDers?.ogretmen_id || oncekiForm.ogretmen_id,
      }));

      return;
    }

    setForm((oncekiForm) => ({
      ...oncekiForm,
      [name]: value,
    }));
  }

  function yeniDevamsizlikFormuAc() {
    setForm(bosForm);
    setDuzenlemeModu(false);
    setSeciliDevamsizlikId(null);
    setFormAcikMi(true);
  }

  function guncellemeFormuAc(devamsizlik) {
    setForm({
      ogrenci_id: devamsizlik.ogrenci_id || "",
      ders_id: devamsizlik.ders_id || "",
      ogretmen_id: devamsizlik.ogretmen_id || "",
      tarih: devamsizlik.tarih || bugun,
      durum: devamsizlik.durum || "Geldi",
      aciklama: devamsizlik.aciklama || "",
    });

    setSeciliDevamsizlikId(devamsizlik.devamsizlik_id);
    setDuzenlemeModu(true);
    setFormAcikMi(true);
  }

  function formuKapat() {
    setForm(bosForm);
    setDuzenlemeModu(false);
    setSeciliDevamsizlikId(null);
    setFormAcikMi(false);
  }

  async function formGonder(event) {
    event.preventDefault();

    const gonderilecekVeri = {
      ogrenci_id: Number(form.ogrenci_id),
      ders_id: Number(form.ders_id),
      ogretmen_id: form.ogretmen_id ? Number(form.ogretmen_id) : null,
      tarih: form.tarih,
      durum: form.durum,
      aciklama: form.aciklama || null,
    };

    if (duzenlemeModu) {
      await mevcutDevamsizligiGuncelle(seciliDevamsizlikId, gonderilecekVeri);
    } else {
      await yeniDevamsizlikEkle(gonderilecekVeri);
    }

    formuKapat();
  }

  function durumClass(durumDegeri) {
    if (durumDegeri === "Geldi") {
      return "status";
    }

    if (durumDegeri === "Gelmedi") {
      return "status passive";
    }

    return "status warning";
  }

  const gelmeyenSayisi = devamsizliklar.filter(
    (kayit) => kayit.durum === "Gelmedi",
  ).length;

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>{sayfaBasligiGetir()}</h1>
          <p>{sayfaAciklamasiGetir()}</p>
        </div>

        <div className="header-actions">
          <span className="badge">Kayıt: {devamsizliklar.length}</span>
          <span className="badge">Gelmedi: {gelmeyenSayisi}</span>

          {devamsizlikYazabilirMi && (
            <button className="primary-button" onClick={yeniDevamsizlikFormuAc}>
              Yeni Kayıt
            </button>
          )}
        </div>
      </div>

      {hata && <div className="error-box">{hata}</div>}
      {basariMesaji && <div className="success-box">{basariMesaji}</div>}

      <form className="filter-card" onSubmit={filtrele}>
        <input
          type="text"
          placeholder="Öğrenci no, ad, soyad, ders veya öğretmen ara..."
          value={arama}
          onChange={(event) => setArama(event.target.value)}
        />

        <select
          value={durum}
          onChange={(event) => setDurum(event.target.value)}
        >
          <option value="">Tüm Durumlar</option>
          <option value="Geldi">Geldi</option>
          <option value="Gelmedi">Gelmedi</option>
          <option value="Geç Geldi">Geç Geldi</option>
          <option value="İzinli">İzinli</option>
          <option value="Raporlu">Raporlu</option>
        </select>

        <input
          type="date"
          value={tarih}
          onChange={(event) => setTarih(event.target.value)}
        />

        <button type="submit">Ara / Filtrele</button>

        <button type="button" className="secondary" onClick={filtreleriTemizle}>
          Temizle
        </button>
      </form>

      {formAcikMi && (
        <form className="form-card" onSubmit={formGonder}>
          <div className="form-title-row">
            <h2>
              {duzenlemeModu
                ? "Devamsızlık Kaydı Güncelle"
                : "Yeni Devamsızlık Kaydı"}
            </h2>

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
              <label>Ders</label>
              <select
                name="ders_id"
                value={form.ders_id}
                onChange={formDegistir}
                required
              >
                <option value="">Ders Seç</option>

                {dersler.map((ders) => (
                  <option key={ders.ders_id} value={ders.ders_id}>
                    {ders.ders_kodu ? `${ders.ders_kodu} - ` : ""}
                    {ders.ders_adi}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label>Öğretmen</label>
              <select
                name="ogretmen_id"
                value={form.ogretmen_id}
                onChange={formDegistir}
                disabled={ogretmenMi}
              >
                <option value="">Öğretmen Seçilmedi</option>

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

            <div>
              <label>Tarih</label>
              <input
                type="date"
                name="tarih"
                value={form.tarih}
                onChange={formDegistir}
                required
              />
            </div>

            <div>
              <label>Durum</label>
              <select name="durum" value={form.durum} onChange={formDegistir}>
                <option value="Geldi">Geldi</option>
                <option value="Gelmedi">Gelmedi</option>
                <option value="Geç Geldi">Geç Geldi</option>
                <option value="İzinli">İzinli</option>
                <option value="Raporlu">Raporlu</option>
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
              placeholder="Devamsızlık açıklaması"
            />
          </div>

          <button type="submit" className="primary-button">
            {duzenlemeModu ? "Bilgileri Güncelle" : "Kaydı Oluştur"}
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
              <th>Ders</th>
              <th>Öğretmen</th>
              <th>Tarih</th>
              <th>Durum</th>
              <th>Açıklama</th>
              {devamsizlikYazabilirMi && <th>İşlem</th>}
            </tr>
          </thead>

          <tbody>
            {devamsizliklar.length > 0 ? (
              devamsizliklar.map((kayit) => (
                <tr key={kayit.devamsizlik_id}>
                  <td>{kayit.devamsizlik_id}</td>
                  <td>
                    {kayit.ogrenci_no} - {kayit.ogrenci_ad}{" "}
                    {kayit.ogrenci_soyad}
                  </td>
                  <td>
                    {kayit.ders_kodu ? `${kayit.ders_kodu} - ` : ""}
                    {kayit.ders_adi}
                  </td>
                  <td>
                    {kayit.ogretmen_ad
                      ? `${kayit.ogretmen_ad} ${kayit.ogretmen_soyad}`
                      : "-"}
                  </td>
                  <td>{kayit.tarih}</td>
                  <td>
                    <span className={durumClass(kayit.durum)}>
                      {kayit.durum}
                    </span>
                  </td>
                  <td>{kayit.aciklama || "-"}</td>
                  {devamsizlikYazabilirMi && (
                    <td>
                      <div className="table-actions">
                        <button
                          className="edit-button"
                          onClick={() => guncellemeFormuAc(kayit)}
                        >
                          Güncelle
                        </button>

                        {yoneticiMi && (
                          <button
                            className="danger-button"
                            onClick={() =>
                              seciliDevamsizligiSil(kayit.devamsizlik_id)
                            }
                          >
                            Sil
                          </button>
                        )}
                      </div>
                    </td>
                  )}
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={devamsizlikYazabilirMi ? 8 : 7} className="empty">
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

export default Devamsizliklar;
