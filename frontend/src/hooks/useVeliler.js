import { useEffect, useState } from "react";
import { listele, ekle, guncelle, sil } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";

export function useVeliler() {
  const [veliler, setVeliler] = useState([]);
  const [arama, setArama] = useState("");
  const [yukleniyor, setYukleniyor] = useState(false);
  const [hata, setHata] = useState("");
  const [basariMesaji, setBasariMesaji] = useState("");

  async function velileriYukle(params = {}) {
    try {
      setYukleniyor(true);
      setHata("");

      const data = await listele(ENDPOINTS.veliler, params);
      setVeliler(Array.isArray(data) ? data : []);
    } catch (error) {
      setHata(error.message || "Veliler yüklenirken hata oluştu.");
      setVeliler([]);
    } finally {
      setYukleniyor(false);
    }
  }

  useEffect(() => {
    velileriYukle();
  }, []);

  async function filtrele(event) {
    if (event) {
      event.preventDefault();
    }

    await velileriYukle({
      arama: arama || undefined,
    });
  }

  async function filtreleriTemizle() {
    setArama("");
    await velileriYukle();
  }

  async function yeniVeliEkle(veri) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      const response = await ekle(ENDPOINTS.veliler, veri);

      setBasariMesaji(response?.message || "Veli başarıyla eklendi.");
      await velileriYukle();
    } catch (error) {
      setHata(error.message || "Veli eklenirken hata oluştu.");
    } finally {
      setYukleniyor(false);
    }
  }

  async function mevcutVeliyiGuncelle(veliId, veri) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      const response = await guncelle(ENDPOINTS.veliler, veliId, veri);

      setBasariMesaji(response?.message || "Veli başarıyla güncellendi.");
      await velileriYukle();
    } catch (error) {
      setHata(error.message || "Veli güncellenirken hata oluştu.");
    } finally {
      setYukleniyor(false);
    }
  }

  async function seciliVeliyiSil(veliId) {
    const onay = window.confirm(
      "Bu veliyi silmek istediğinize emin misiniz?"
    );

    if (!onay) {
      return;
    }

    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      const response = await sil(ENDPOINTS.veliler, veliId);

      setBasariMesaji(response?.message || "Veli başarıyla silindi.");
      await velileriYukle();
    } catch (error) {
      setHata(error.message || "Veli silinirken hata oluştu.");
    } finally {
      setYukleniyor(false);
    }
  }

  return {
    veliler,
    arama,
    setArama,
    yukleniyor,
    hata,
    basariMesaji,
    filtrele,
    filtreleriTemizle,
    yeniVeliEkle,
    mevcutVeliyiGuncelle,
    seciliVeliyiSil,
  };
}