import { useState } from "react";
import { useDuyurular } from "../hooks/useDuyurular";
import { useAuth } from "../auth/AuthContext";

const bugun = new Date().toISOString().split("T")[0];

const bosForm = {
  baslik: "",
  icerik: "",
  hedef_rol_ids: [],
  yayin_tarihi: bugun,
  aktif_mi: true,
};

function Duyurular() {
  const { user } = useAuth();
  const yoneticiMi = user?.rol === "Yönetici";

  const {
    duyurular,
    arama,
    setArama,
    hedefRol,
    setHedefRol,
    aktifMi,
    setAktifMi,
    yukleniyor,
    hata,
    basariMesaji,
    filtrele,
    filtreleriTemizle,
    yeniDuyuruEkle,
    mevcutDuyuruyuGuncelle,
    seciliDuyuruyuSil,
  } = useDuyurular();

  const [formAcikMi, setFormAcikMi] = useState(false);
  const [duzenlemeModu, setDuzenlemeModu] = useState(false);
  const [seciliDuyuruId, setSeciliDuyuruId] = useState(null);
  const [form, setForm] = useState(bosForm);

  function hedefRolMetniGetir(duyuru) {
    const rolAdlari = {
      1: "Yönetici",
      2: "Öğretmen",
      3: "Öğrenci",
      4: "Veli",
    };

    const roller = Array.isArray(duyuru?.hedef_rol_ids)
      ? duyuru.hedef_rol_ids
      : [];

    if (roller.length === 0) {
      return "Tümü";
    }

    return roller.map((rolId) => rolAdlari[Number(rolId)] || rolId).join(", ");
  }

  function sayfaBasligiGetir() {
    if (yoneticiMi) {
      return "Duyuru Yönetimi";
    }

    return "Duyurular";
  }

  function sayfaAciklamasiGetir() {
    if (yoneticiMi) {
      return "Duyuruları ekleyin, güncelleyin ve hedef role göre yönetin.";
    }

    return "Rolünüze uygun aktif duyuruları görüntüleyebilirsiniz.";
  }

  function formDegistir(event) {
    const { name, value, type, checked } = event.target;

    setForm((oncekiForm) => ({
      ...oncekiForm,
      [name]: type === "checkbox" ? checked : value,
    }));
  }

  function yeniDuyuruFormuAc() {
    setForm(bosForm);
    setDuzenlemeModu(false);
    setSeciliDuyuruId(null);
    setFormAcikMi(true);
  }

  function guncellemeFormuAc(duyuru) {
    setForm({
      baslik: duyuru?.baslik || "",
      icerik: duyuru?.icerik || "",
      hedef_rol_ids: Array.isArray(duyuru?.hedef_rol_ids)
        ? duyuru.hedef_rol_ids.map((rolId) => Number(rolId))
        : [],
      yayin_tarihi: duyuru?.yayin_tarihi || bugun,
      aktif_mi: Boolean(duyuru?.aktif_mi),
    });

    setSeciliDuyuruId(duyuru.duyuru_id);
    setDuzenlemeModu(true);
    setFormAcikMi(true);
  }

  function formuKapat() {
    setForm(bosForm);
    setDuzenlemeModu(false);
    setSeciliDuyuruId(null);
    setFormAcikMi(false);
  }

  function rolSecimiDegistir(rolId) {
    setForm((oncekiForm) => {
      const mevcutRoller = Array.isArray(oncekiForm.hedef_rol_ids)
        ? oncekiForm.hedef_rol_ids
        : [];

      if (mevcutRoller.includes(rolId)) {
        return {
          ...oncekiForm,
          hedef_rol_ids: mevcutRoller.filter((id) => id !== rolId),
        };
      }

      return {
        ...oncekiForm,
        hedef_rol_ids: [...mevcutRoller, rolId],
      };
    });
  }

  async function formGonder(event) {
    event.preventDefault();

    const gonderilecekVeri = {
      baslik: form.baslik,
      icerik: form.icerik,
      hedef_rol_ids: Array.isArray(form.hedef_rol_ids)
        ? form.hedef_rol_ids
        : [],
      yayin_tarihi: form.yayin_tarihi,
      aktif_mi: form.aktif_mi,
    };

    if (duzenlemeModu) {
      await mevcutDuyuruyuGuncelle(seciliDuyuruId, gonderilecekVeri);
    } else {
      await yeniDuyuruEkle(gonderilecekVeri);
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
          <span className="badge">Duyuru: {duyurular.length}</span>

          {yoneticiMi && (
            <button className="primary-button" onClick={yeniDuyuruFormuAc}>
              Yeni Duyuru
            </button>
          )}
        </div>
      </div>

      {hata && <div className="error-box">{hata}</div>}
      {basariMesaji && <div className="success-box">{basariMesaji}</div>}

      <form className="filter-card" onSubmit={filtrele}>
        <input
          type="text"
          placeholder="Başlık, içerik veya hedef rol ara..."
          value={arama}
          onChange={(event) => setArama(event.target.value)}
        />

        {yoneticiMi && (
          <>
            <select
              value={hedefRol}
              onChange={(event) => setHedefRol(event.target.value)}
            >
              <option value="">Tüm Roller</option>
              <option value="1">Yönetici</option>
              <option value="2">Öğretmen</option>
              <option value="3">Öğrenci</option>
              <option value="4">Veli</option>
            </select>

            <select
              value={aktifMi}
              onChange={(event) => setAktifMi(event.target.value)}
            >
              <option value="">Tüm Durumlar</option>
              <option value="true">Aktif</option>
              <option value="false">Pasif</option>
            </select>
          </>
        )}

        <button type="submit">Ara / Filtrele</button>

        <button type="button" className="secondary" onClick={filtreleriTemizle}>
          Temizle
        </button>
      </form>

      {formAcikMi && yoneticiMi && (
        <form className="form-card" onSubmit={formGonder}>
          <div className="form-title-row">
            <h2>{duzenlemeModu ? "Duyuru Güncelle" : "Yeni Duyuru"}</h2>

            <button type="button" className="secondary" onClick={formuKapat}>
              İptal
            </button>
          </div>

          <div className="form-grid">
            <div>
              <label>Başlık</label>
              <input
                type="text"
                name="baslik"
                value={form.baslik}
                onChange={formDegistir}
                required
              />
            </div>

            <div>
              <label>Hedef Roller</label>

              <div className="role-checkbox-grid">
                <label>
                  <input
                    type="checkbox"
                    checked={form.hedef_rol_ids.length === 0}
                    onChange={() =>
                      setForm((oncekiForm) => ({
                        ...oncekiForm,
                        hedef_rol_ids: [],
                      }))
                    }
                  />
                  Tümü
                </label>

                <label>
                  <input
                    type="checkbox"
                    checked={form.hedef_rol_ids.includes(1)}
                    onChange={() => rolSecimiDegistir(1)}
                  />
                  Yönetici
                </label>

                <label>
                  <input
                    type="checkbox"
                    checked={form.hedef_rol_ids.includes(2)}
                    onChange={() => rolSecimiDegistir(2)}
                  />
                  Öğretmen
                </label>

                <label>
                  <input
                    type="checkbox"
                    checked={form.hedef_rol_ids.includes(3)}
                    onChange={() => rolSecimiDegistir(3)}
                  />
                  Öğrenci
                </label>

                <label>
                  <input
                    type="checkbox"
                    checked={form.hedef_rol_ids.includes(4)}
                    onChange={() => rolSecimiDegistir(4)}
                  />
                  Veli
                </label>
              </div>
            </div>

            <div>
              <label>Yayın Tarihi</label>
              <input
                type="date"
                name="yayin_tarihi"
                value={form.yayin_tarihi}
                onChange={formDegistir}
              />
            </div>

            <div className="checkbox-field">
              <label>
                <input
                  type="checkbox"
                  name="aktif_mi"
                  checked={form.aktif_mi}
                  onChange={formDegistir}
                />
                Aktif Duyuru
              </label>
            </div>
          </div>

          <div>
            <label>İçerik</label>
            <textarea
              name="icerik"
              value={form.icerik}
              onChange={formDegistir}
              rows="4"
              required
            />
          </div>

          <button type="submit" className="primary-button">
            {duzenlemeModu ? "Duyuruyu Güncelle" : "Duyuru Oluştur"}
          </button>
        </form>
      )}

      {yukleniyor && <div className="info-box">Duyurular yükleniyor...</div>}

      <div className="announcement-grid">
        {duyurular.length > 0 ? (
          duyurular.map((duyuru) => (
            <div className="announcement-card" key={duyuru.duyuru_id}>
              <div className="announcement-header">
                <div>
                  <span>{hedefRolMetniGetir(duyuru)}</span>
                  <h2>{duyuru.baslik}</h2>
                </div>

                <small>{duyuru.yayin_tarihi || "-"}</small>
              </div>

              <p>{duyuru.icerik}</p>

              <div className="announcement-footer">
                <span className={duyuru.aktif_mi ? "status" : "status passive"}>
                  {duyuru.aktif_mi ? "Aktif" : "Pasif"}
                </span>

                {yoneticiMi && (
                  <div className="table-actions">
                    <button
                      className="edit-button"
                      onClick={() => guncellemeFormuAc(duyuru)}
                    >
                      Güncelle
                    </button>

                    <button
                      className="danger-button"
                      onClick={() => seciliDuyuruyuSil(duyuru.duyuru_id)}
                    >
                      Sil
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))
        ) : (
          <div className="info-box">Duyuru bulunamadı.</div>
        )}
      </div>
    </div>
  );
}

export default Duyurular;
