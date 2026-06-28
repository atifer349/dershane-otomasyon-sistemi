import { useDashboard } from "../hooks/useDashboard";
import { useAuth } from "../auth/AuthContext";

function Dashboard() {
  const { user } = useAuth();
  const { ozet, yukleniyor, hata, dashboardYukle } = useDashboard();

  if (yukleniyor) {
    return <div className="info-box">Dashboard verileri yükleniyor...</div>;
  }

  if (hata) {
    return (
      <div>
        <div className="error-box">{hata}</div>
        <button className="primary-button" onClick={dashboardYukle}>
          Tekrar Dene
        </button>
      </div>
    );
  }

  if (!ozet) {
    return <div className="info-box">Dashboard verisi bulunamadı.</div>;
  }

  function sayiFormatla(deger) {
    return Number(deger || 0).toLocaleString("tr-TR");
  }

  function paraFormatla(deger) {
    return Number(deger || 0).toLocaleString("tr-TR", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  }

  function yoneticiKartlari() {
    return [
      {
        baslik: "Toplam Öğrenci",
        deger: sayiFormatla(ozet.toplam_ogrenci),
        aciklama: "Sistemde kayıtlı öğrenci sayısı",
      },
      {
        baslik: "Toplam Öğretmen",
        deger: sayiFormatla(ozet.toplam_ogretmen),
        aciklama: "Sistemde kayıtlı öğretmen sayısı",
      },
      {
        baslik: "Toplam Veli",
        deger: sayiFormatla(ozet.toplam_veli),
        aciklama: "Sistemde kayıtlı veli sayısı",
      },
      {
        baslik: "Toplam Ders",
        deger: sayiFormatla(ozet.toplam_ders),
        aciklama: "Tanımlı ders sayısı",
      },
      {
        baslik: "Ödenen Ödeme",
        deger: sayiFormatla(ozet.odenen_odeme_sayisi),
        aciklama: "Durumu Ödendi olan kayıtlar",
      },
      {
        baslik: "Bekleyen/Geciken",
        deger: sayiFormatla(ozet.bekleyen_geciken_odeme_sayisi),
        aciklama: "Bekliyor veya gecikti durumundaki ödemeler",
      },
      {
        baslik: "Gelmedi Kayıtları",
        deger: sayiFormatla(ozet.gelmeyen_ogrenci_kaydi),
        aciklama: "Gelmedi olarak işaretlenen devamsızlıklar",
      },
      {
        baslik: "Toplam Şube",
        deger: sayiFormatla(ozet.toplam_sube),
        aciklama: "Tanımlı sınıf/şube sayısı",
      },
    ];
  }

  function ogretmenKartlari() {
    return [
      {
        baslik: "Derslerim",
        deger: sayiFormatla(ozet.toplam_ders),
        aciklama: "Sistemde size atanmış ders sayısı",
      },
      {
        baslik: "Öğrencilerim",
        deger: sayiFormatla(ozet.toplam_ogrenci),
        aciklama: "Derslerinize kayıtlı benzersiz öğrenci sayısı",
      },
      {
        baslik: "Yoklama Kayıtları",
        deger: sayiFormatla(ozet.toplam_devamsizlik_kaydi),
        aciklama: "Derslerinize ait toplam devamsızlık kaydı",
      },
      {
        baslik: "Gelmedi",
        deger: sayiFormatla(ozet.gelmeyen_ogrenci_kaydi),
        aciklama: "Derslerinizde gelmedi olarak işaretlenen kayıtlar",
      },
      {
        baslik: "Geç Gelen",
        deger: sayiFormatla(ozet.gec_gelen_kaydi),
        aciklama: "Derslerinizde geç gelen öğrenci kayıtları",
      },
    ];
  }

  function ogrenciKartlari() {
    return [
      {
        baslik: "Derslerim",
        deger: sayiFormatla(ozet.toplam_ders),
        aciklama: "Kayıtlı olduğunuz aktif ders sayısı",
      },
      {
        baslik: "Devamsızlık Kayıtlarım",
        deger: sayiFormatla(ozet.toplam_devamsizlik_kaydi),
        aciklama: "Size ait toplam yoklama/devamsızlık kaydı",
      },
      {
        baslik: "Gelmedi",
        deger: sayiFormatla(ozet.gelmeyen_ogrenci_kaydi),
        aciklama: "Gelmedi olarak işaretlenen kayıtlarınız",
      },
      {
        baslik: "Ödenen Ödeme",
        deger: sayiFormatla(ozet.odenen_odeme_sayisi),
        aciklama: "Ödenmiş ödeme kayıtlarınız",
      },
      {
        baslik: "Bekleyen/Geciken",
        deger: sayiFormatla(ozet.bekleyen_geciken_odeme_sayisi),
        aciklama: "Bekleyen veya geciken ödeme kayıtlarınız",
      },
    ];
  }

  function veliKartlari() {
    return [
      {
        baslik: "Öğrenci Sayısı",
        deger: sayiFormatla(ozet.toplam_ogrenci),
        aciklama: "Sistemde size bağlı öğrenci sayısı",
      },
      {
        baslik: "Ders Sayısı",
        deger: sayiFormatla(ozet.toplam_ders),
        aciklama: "Öğrencinizin aldığı aktif ders sayısı",
      },
      {
        baslik: "Devamsızlık Kayıtları",
        deger: sayiFormatla(ozet.toplam_devamsizlik_kaydi),
        aciklama: "Öğrencinize ait toplam devamsızlık kaydı",
      },
      {
        baslik: "Gelmedi",
        deger: sayiFormatla(ozet.gelmeyen_ogrenci_kaydi),
        aciklama: "Öğrencinizin gelmedi kayıtları",
      },
      {
        baslik: "Bekleyen/Geciken Ödeme",
        deger: sayiFormatla(ozet.bekleyen_geciken_odeme_sayisi),
        aciklama: "Bekleyen veya geciken ödeme kayıtları",
      },
    ];
  }

  function kartlariGetir() {
    if (user?.rol === "Yönetici") {
      return yoneticiKartlari();
    }

    if (user?.rol === "Öğretmen") {
      return ogretmenKartlari();
    }

    if (user?.rol === "Öğrenci") {
      return ogrenciKartlari();
    }

    if (user?.rol === "Veli") {
      return veliKartlari();
    }

    return [];
  }

  const kartlar = kartlariGetir();

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Dashboard</h1>
          <p>
            {user?.profil?.ad} {user?.profil?.soyad} için rol bazlı özet panel.
          </p>
        </div>

        <button className="primary-button" onClick={dashboardYukle}>
          Yenile
        </button>
      </div>

      <div className="dashboard-grid">
        {kartlar.map((kart) => (
          <div className="dashboard-card" key={kart.baslik}>
            <span>{kart.baslik}</span>
            <strong>{kart.deger}</strong>
            <p>{kart.aciklama}</p>
          </div>
        ))}
      </div>

      {user?.rol === "Yönetici" && (
        <div className="finance-row">
          <div className="finance-card">
            <span>Toplam Gelir</span>
            <strong>{paraFormatla(ozet.toplam_gelir)} TL</strong>
            <p>Ödenmiş tahsilatların toplamı</p>
          </div>

          <div className="finance-card warning">
            <span>Bekleyen Tutar</span>
            <strong>{paraFormatla(ozet.bekleyen_tutar)} TL</strong>
            <p>Bekleyen veya geciken ödeme toplamı</p>
          </div>
        </div>
      )}

      {(user?.rol === "Öğrenci" || user?.rol === "Veli") && (
        <div className="finance-row">
          <div className="finance-card">
            <span>Ödenen Tutar</span>
            <strong>{paraFormatla(ozet.toplam_odenen_tutar)} TL</strong>
            <p>Ödenmiş ödeme toplamı</p>
          </div>

          <div className="finance-card warning">
            <span>Bekleyen Tutar</span>
            <strong>{paraFormatla(ozet.bekleyen_tutar)} TL</strong>
            <p>Bekleyen veya geciken ödeme toplamı</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;