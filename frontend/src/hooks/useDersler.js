import { useEffect, useState } from "react";
import { listele, ekle, guncelle, sil } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";

export function useDersler() {
  const [dersler, setDersler] = useState([]);
  const [arama, setArama] = useState("");
  const [aktifMi, setAktifMi] = useState("");
  const [yukleniyor, setYukleniyor] = useState(false);
  const [hata, setHata] = useState("");
  const [basariMesaji, setBasariMesaji] = useState("");

  async function dersleriYukle(filtreler = { arama, aktif_mi: aktifMi }) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      const data = await listele(ENDPOINTS.dersler, filtreler);
      setDersler(data);
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function yeniDersEkle(formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await ekle(ENDPOINTS.dersler, formVerisi);

      setBasariMesaji("Ders başarıyla eklendi.");
      await dersleriYukle({ arama: "", aktif_mi: "" });
      setArama("");
      setAktifMi("");
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function mevcutDersiGuncelle(dersId, formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await guncelle(ENDPOINTS.dersler, dersId, formVerisi);

      setBasariMesaji("Ders başarıyla güncellendi.");
      await dersleriYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function seciliDersiSil(dersId) {
    const onay = window.confirm("Bu dersi silmek istediğine emin misin?");

    if (!onay) {
      return;
    }

    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await sil(ENDPOINTS.dersler, dersId);

      setBasariMesaji("Ders başarıyla silindi.");
      await dersleriYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  function filtrele(event) {
    event.preventDefault();
    dersleriYukle({ arama, aktif_mi: aktifMi });
  }

  function filtreleriTemizle() {
    setArama("");
    setAktifMi("");
    dersleriYukle({ arama: "", aktif_mi: "" });
  }

  useEffect(() => {
    dersleriYukle({ arama: "", aktif_mi: "" });
  }, []);

  return {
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
  };
}