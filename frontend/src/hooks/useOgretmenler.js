import { useEffect, useState } from "react";
import { listele, ekle, guncelle, sil } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";

export function useOgretmenler() {
  const [ogretmenler, setOgretmenler] = useState([]);
  const [arama, setArama] = useState("");
  const [brans, setBrans] = useState("");
  const [durum, setDurum] = useState("");
  const [yukleniyor, setYukleniyor] = useState(false);
  const [hata, setHata] = useState("");
  const [basariMesaji, setBasariMesaji] = useState("");

  async function ogretmenleriYukle(filtreler = { arama, brans, durum }) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      const data = await listele(ENDPOINTS.ogretmenler, filtreler);
      setOgretmenler(data);
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function yeniOgretmenEkle(formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await ekle(ENDPOINTS.ogretmenler, formVerisi);

      setBasariMesaji("Öğretmen başarıyla eklendi.");
      await ogretmenleriYukle({ arama: "", brans: "", durum: "" });
      setArama("");
      setBrans("");
      setDurum("");
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function mevcutOgretmeniGuncelle(ogretmenId, formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await guncelle(ENDPOINTS.ogretmenler, ogretmenId, formVerisi);

      setBasariMesaji("Öğretmen başarıyla güncellendi.");
      await ogretmenleriYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function seciliOgretmeniSil(ogretmenId) {
    const onay = window.confirm("Bu öğretmeni silmek istediğine emin misin?");

    if (!onay) {
      return;
    }

    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await sil(ENDPOINTS.ogretmenler, ogretmenId);

      setBasariMesaji("Öğretmen başarıyla silindi.");
      await ogretmenleriYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  function filtrele(event) {
    event.preventDefault();
    ogretmenleriYukle({ arama, brans, durum });
  }

  function filtreleriTemizle() {
    setArama("");
    setBrans("");
    setDurum("");
    ogretmenleriYukle({ arama: "", brans: "", durum: "" });
  }

  useEffect(() => {
    ogretmenleriYukle({ arama: "", brans: "", durum: "" });
  }, []);

  return {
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
  };
}