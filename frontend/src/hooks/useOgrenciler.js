import { useEffect, useState } from "react";
import { listele, ekle, guncelle, sil } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";

export function useOgrenciler() {
  const [ogrenciler, setOgrenciler] = useState([]);
  const [arama, setArama] = useState("");
  const [durum, setDurum] = useState("");
  const [yukleniyor, setYukleniyor] = useState(false);
  const [hata, setHata] = useState("");
  const [basariMesaji, setBasariMesaji] = useState("");

  async function ogrencileriYukle(filtreler = { arama, durum }) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      const data = await listele(ENDPOINTS.ogrenciler, filtreler);
      setOgrenciler(data);
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function yeniOgrenciEkle(formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await ekle(ENDPOINTS.ogrenciler, formVerisi);

      setBasariMesaji("Öğrenci başarıyla eklendi.");
      await ogrencileriYukle({ arama: "", durum: "" });
      setArama("");
      setDurum("");
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function mevcutOgrenciyiGuncelle(ogrenciId, formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await guncelle(ENDPOINTS.ogrenciler, ogrenciId, formVerisi);

      setBasariMesaji("Öğrenci başarıyla güncellendi.");
      await ogrencileriYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function seciliOgrenciyiSil(ogrenciId) {
    const onay = window.confirm("Bu öğrenciyi silmek istediğine emin misin?");

    if (!onay) {
      return;
    }

    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await sil(ENDPOINTS.ogrenciler, ogrenciId);

      setBasariMesaji("Öğrenci başarıyla silindi.");
      await ogrencileriYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  function filtrele(event) {
    event.preventDefault();
    ogrencileriYukle({ arama, durum });
  }

  function filtreleriTemizle() {
    setArama("");
    setDurum("");
    ogrencileriYukle({ arama: "", durum: "" });
  }

  useEffect(() => {
    ogrencileriYukle({ arama: "", durum: "" });
  }, []);

  return {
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
  };
}