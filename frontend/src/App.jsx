import { useState } from "react";
import { useAuth } from "./auth/AuthContext";

import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Ogrenciler from "./pages/Ogrenciler";
import Ogretmenler from "./pages/Ogretmenler";
import Veliler from "./pages/Veliler";
import Dersler from "./pages/Dersler";
import Odemeler from "./pages/Odemeler";
import Devamsizliklar from "./pages/Devamsizliklar";
import Profil from "./pages/Profil";
import YetkisizErisim from "./pages/YetkisizErisim";
import Duyurular from "./pages/Duyurular";

import "./App.css";

function App() {
  const { user, girisYapildiMi, yukleniyor, logout } = useAuth();
  const [aktifSayfa, setAktifSayfa] = useState("dashboard");

  if (yukleniyor) {
    return <div className="app-loading">Uygulama yükleniyor...</div>;
  }

  if (!girisYapildiMi) {
    return <Login />;
  }

  const rol = user?.rol;

  const menuYetkileri = {
    Yönetici: [
      "dashboard",
      "profil",
      "duyurular",
      "ogrenciler",
      "ogretmenler",
      "veliler",
      "dersler",
      "odemeler",
      "devamsizlik",
    ],
    Öğretmen: ["dashboard", "profil", "duyurular", "dersler", "devamsizlik"],
    Öğrenci: [
      "dashboard",
      "profil",
      "duyurular",
      "dersler",
      "odemeler",
      "devamsizlik",
    ],
    Veli: ["dashboard", "profil", "duyurular", "odemeler", "devamsizlik"],
  };

  const izinliSayfalar = menuYetkileri[rol] || ["dashboard"];

  function sayfaAc(sayfa) {
    if (!izinliSayfalar.includes(sayfa)) {
      setAktifSayfa("dashboard");
      return;
    }

    setAktifSayfa(sayfa);
  }

  function sayfaGoster() {
    if (!izinliSayfalar.includes(aktifSayfa)) {
      return <YetkisizErisim />;
    }

    if (aktifSayfa === "duyurular") {
      return <Duyurular />;
    }

    if (aktifSayfa === "ogrenciler") {
      return <Ogrenciler />;
    }

    if (aktifSayfa === "ogretmenler") {
      return <Ogretmenler />;
    }

    if (aktifSayfa === "veliler") {
      return <Veliler />;
    }

    if (aktifSayfa === "dersler") {
      return <Dersler />;
    }

    if (aktifSayfa === "odemeler") {
      return <Odemeler />;
    }

    if (aktifSayfa === "devamsizlik") {
      return <Devamsizliklar />;
    }

    if (aktifSayfa === "profil") {
      return <Profil />;
    }

    return <Dashboard />;
  }

  function menuButonu(sayfaKodu) {
    if (!izinliSayfalar.includes(sayfaKodu)) {
      return null;
    }

    return (
      <button
        className={aktifSayfa === sayfaKodu ? "active" : ""}
        onClick={() => sayfaAc(sayfaKodu)}
      >
        {menuBasligiGetir(sayfaKodu)}
      </button>
    );
  }

  function menuBasligiGetir(sayfaKodu) {
    if (user?.rol === "Öğrenci") {
      const ogrenciBasliklari = {
        dashboard: "Dashboard",
        profil: "Profilim",
        duyurular: "Duyurular",
        dersler: "Derslerim",
        odemeler: "Ödemelerim",
        devamsizlik: "Devamsızlığım",
      };

      return ogrenciBasliklari[sayfaKodu] || sayfaKodu;
    }

    if (user?.rol === "Öğretmen") {
      const ogretmenBasliklari = {
        dashboard: "Dashboard",
        profil: "Profilim",
        duyurular: "Duyurular",
        dersler: "Derslerim",
        devamsizlik: "Yoklama Yönetimi",
      };

      return ogretmenBasliklari[sayfaKodu] || sayfaKodu;
    }

    if (user?.rol === "Veli") {
      const veliBasliklari = {
        dashboard: "Dashboard",
        profil: "Profilim",
        duyurular: "Duyurular",
        odemeler: "Öğrencimin Ödemeleri",
        devamsizlik: "Öğrencimin Devamsızlığı",
      };

      return veliBasliklari[sayfaKodu] || sayfaKodu;
    }

    const yoneticiBasliklari = {
      dashboard: "Dashboard",
      profil: "Profil",
      duyurular: "Duyurular",
      ogrenciler: "Öğrenciler",
      ogretmenler: "Öğretmenler",
      veliler: "Veliler",
      dersler: "Dersler",
      odemeler: "Ödemeler",
      devamsizlik: "Devamsızlık",
    };

    return yoneticiBasliklari[sayfaKodu] || sayfaKodu;
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>Dershane</h2>
        <p>Öğrenci Otomasyon Sistemi</p>

        <div className="user-card">
          <strong>
            {user?.profil?.ad} {user?.profil?.soyad}
          </strong>
          <span>{user?.rol}</span>
          <small>{user?.email}</small>
        </div>

        <nav>
          {menuButonu("dashboard")}
          {menuButonu("profil")}
          {menuButonu("duyurular")}
          {menuButonu("ogrenciler")}
          {menuButonu("ogretmenler")}
          {menuButonu("veliler")}
          {menuButonu("dersler")}
          {menuButonu("odemeler")}
          {menuButonu("devamsizlik")}
        </nav>

        <button className="logout-button" onClick={logout}>
          Çıkış Yap
        </button>
      </aside>

      <main className="content">{sayfaGoster()}</main>
    </div>
  );
}

export default App;