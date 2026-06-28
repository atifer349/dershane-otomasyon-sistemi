import { useEffect, useState } from "react";
import { listele, ekle, guncelle, sil } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";

export function useDevamsizliklar() {
  const [devamsizliklar, setDevamsizliklar] = useState([]);
  const [arama, setArama] = useState("");
  const [durum, setDurum] = useState("");
  const [tarih, setTarih] = useState("");
  const [yukleniyor, setYukleniyor] = useState(false);
  const [hata, setHata] = useState("");
  const [basariMesaji, setBasariMesaji] = useState("");

  async function devamsizliklariYukle(filtreler = { arama, durum, tarih }) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      const data = await listele(ENDPOINTS.devamsizliklar, filtreler);
      setDevamsizliklar(data);
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function yeniDevamsizlikEkle(formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await ekle(ENDPOINTS.devamsizliklar, formVerisi);

      setBasariMesaji("Devamsızlık kaydı başarıyla eklendi.");
      await devamsizliklariYukle({ arama: "", durum: "", tarih: "" });
      setArama("");
      setDurum("");
      setTarih("");
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function mevcutDevamsizligiGuncelle(devamsizlikId, formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await guncelle(ENDPOINTS.devamsizliklar, devamsizlikId, formVerisi);

      setBasariMesaji("Devamsızlık kaydı başarıyla güncellendi.");
      await devamsizliklariYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function seciliDevamsizligiSil(devamsizlikId) {
    const onay = window.confirm(
      "Bu devamsızlık kaydını silmek istediğine emin misin?"
    );

    if (!onay) {
      return;
    }

    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await sil(ENDPOINTS.devamsizliklar, devamsizlikId);

      setBasariMesaji("Devamsızlık kaydı başarıyla silindi.");
      await devamsizliklariYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  function filtrele(event) {
    event.preventDefault();
    devamsizliklariYukle({ arama, durum, tarih });
  }

  function filtreleriTemizle() {
    setArama("");
    setDurum("");
    setTarih("");
    devamsizliklariYukle({ arama: "", durum: "", tarih: "" });
  }

  useEffect(() => {
    devamsizliklariYukle({ arama: "", durum: "", tarih: "" });
  }, []);

  return {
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
  };
}