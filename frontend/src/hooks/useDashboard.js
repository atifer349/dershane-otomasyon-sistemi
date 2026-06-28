import { useEffect, useState } from "react";
import { ozelGetir } from "../api/resourceApi";
import { ENDPOINTS } from "../api/endpoints";

export function useDashboard() {
  const [ozet, setOzet] = useState(null);
  const [yukleniyor, setYukleniyor] = useState(false);
  const [hata, setHata] = useState("");

  async function dashboardYukle() {
    try {
      setYukleniyor(true);
      setHata("");

      const data = await ozelGetir(ENDPOINTS.dashboardOzet);
      setOzet(data);
    } catch (error) {
      setHata(error.message);
    } finally {
      setYukleniyor(false);
    }
  }

  useEffect(() => {
    dashboardYukle();
  }, []);

  return {
    ozet,
    yukleniyor,
    hata,
    dashboardYukle,
  };
}