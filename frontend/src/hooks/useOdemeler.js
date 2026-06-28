import { useEffect, useState } from "react";
import { listele, ekle, guncelle, sil } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";

export function useOdemeler() {
  const [odemeler, setOdemeler] = useState([]);
  const [arama, setArama] = useState("");
  const [durum, setDurum] = useState("");
  const [yukleniyor, setYukleniyor] = useState(false);
  const [hata, setHata] = useState("");
  const [basariMesaji, setBasariMesaji] = useState("");

  async function odemeleriYukle(filtreler = { arama, durum }) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      const data = await listele(ENDPOINTS.odemeler, filtreler);
      setOdemeler(data);
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function yeniOdemeEkle(formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await ekle(ENDPOINTS.odemeler, formVerisi);

      setBasariMesaji("Ödeme başarıyla eklendi.");
      await odemeleriYukle({ arama: "", durum: "" });
      setArama("");
      setDurum("");
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function mevcutOdemeyiGuncelle(odemeId, formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await guncelle(ENDPOINTS.odemeler, odemeId, formVerisi);

      setBasariMesaji("Ödeme başarıyla güncellendi.");
      await odemeleriYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function seciliOdemeyiSil(odemeId) {
    const onay = window.confirm("Bu ödeme kaydını silmek istediğine emin misin?");

    if (!onay) {
      return;
    }

    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await sil(ENDPOINTS.odemeler, odemeId);

      setBasariMesaji("Ödeme başarıyla silindi.");
      await odemeleriYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  function filtrele(event) {
    event.preventDefault();
    odemeleriYukle({ arama, durum });
  }

  function filtreleriTemizle() {
    setArama("");
    setDurum("");
    odemeleriYukle({ arama: "", durum: "" });
  }

  useEffect(() => {
    odemeleriYukle({ arama: "", durum: "" });
  }, []);

  return {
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
  };
}