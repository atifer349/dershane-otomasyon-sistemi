function YetkisizErisim() {
  return (
    <div className="page">
      <div className="unauthorized-card">
        <div className="unauthorized-icon">!</div>

        <h1>Yetkisiz Erişim</h1>

        <p>
          Bu sayfaya veya işleme erişim yetkiniz bulunmamaktadır. Lütfen kendi
          rolünüze uygun menüleri kullanın.
        </p>

        <div className="info-box">
          Sistem güvenliği için kullanıcılar sadece kendi rolleriyle ilişkili
          verilere erişebilir.
        </div>
      </div>
    </div>
  );
}

export default YetkisizErisim;
