import { useEffect, useState } from "react";
import { listele, ekle, guncelle, sil } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";

export function useDuyurular() {
  const [duyurular, setDuyurular] = useState([]);
  const [arama, setArama] = useState("");
  const [hedefRol, setHedefRol] = useState("");
  const [aktifMi, setAktifMi] = useState("");
  const [yukleniyor, setYukleniyor] = useState(false);
  const [hata, setHata] = useState("");
  const [basariMesaji, setBasariMesaji] = useState("");

  async function duyurulariYukle(
    filtreler = { arama, hedef_rol_id: hedefRol, aktif_mi: aktifMi },
  ) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      const data = await listele(ENDPOINTS.duyurular, filtreler);
      setDuyurular(data);
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function yeniDuyuruEkle(formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await ekle(ENDPOINTS.duyurular, formVerisi);

      setBasariMesaji("Duyuru başarıyla eklendi.");
      await duyurulariYukle({ arama: "", hedef_rol_id: "", aktif_mi: "" });

      setArama("");
      setHedefRol("");
      setAktifMi("");
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function mevcutDuyuruyuGuncelle(duyuruId, formVerisi) {
    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await guncelle(ENDPOINTS.duyurular, duyuruId, formVerisi);

      setBasariMesaji("Duyuru başarıyla güncellendi.");
      await duyurulariYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  async function seciliDuyuruyuSil(duyuruId) {
    const onay = window.confirm("Bu duyuruyu silmek istediğine emin misin?");

    if (!onay) {
      return;
    }

    try {
      setYukleniyor(true);
      setHata("");
      setBasariMesaji("");

      await sil(ENDPOINTS.duyurular, duyuruId);

      setBasariMesaji("Duyuru başarıyla silindi.");
      await duyurulariYukle();
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  function filtrele(event) {
    event.preventDefault();
    duyurulariYukle({
      arama,
      hedef_rol_id: hedefRol,
      aktif_mi: aktifMi,
    });
  }

  function filtreleriTemizle() {
    setArama("");
    setHedefRol("");
    setAktifMi("");

    duyurulariYukle({
      arama: "",
      hedef_rol_id: "",
      aktif_mi: "",
    });
  }

  useEffect(() => {
    duyurulariYukle({
      arama: "",
      hedef_rol_id: "",
      aktif_mi: "",
    });
  }, []);

  return {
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
  };
}
