# Dershane Öğrenci Otomasyon Sistemi

Özel dershaneler için geliştirilmiş, öğrenci, öğretmen, veli ve yönetici yönetimini kapsayan tam kapsamlı bir web uygulaması. Rol tabanlı erişim kontrolü, ödeme takibi, devamsızlık yönetimi ve duyuru sistemi içerir.

---

## İçindekiler

1. [Proje Genel Bakış](#1-proje-genel-bakış)
2. [Teknoloji Yığını](#2-teknoloji-yığını)
3. [Sistem Gereksinimleri](#3-sistem-gereksinimleri)
4. [Hızlı Başlangıç — Docker ile Çalıştırma](#4-hızlı-başlangıç--docker-ile-çalıştırma)
5. [Ortam Değişkenleri (.env)](#5-ortam-değişkenleri-env)
6. [Proje Dizin Yapısı](#6-proje-dizin-yapısı)
7. [Backend Mimarisi](#7-backend-mimarisi)
8. [Frontend Mimarisi](#8-frontend-mimarisi)
9. [Veritabanı Yapısı](#9-veritabanı-yapısı)
10. [Kimlik Doğrulama ve Yetkilendirme](#10-kimlik-doğrulama-ve-yetkilendirme)
11. [API Endpoint Referansı](#11-api-endpoint-referansı)
12. [Rol Tabanlı Yetki Matrisi](#12-rol-tabanlı-yetki-matrisi)
13. [Her Dosyanın Görevi](#13-her-dosyanın-görevi)
14. [Veri Akışı — Bir İstek Nasıl İşlenir?](#14-veri-akışı--bir-i̇stek-nasıl-i̇şlenir)
15. [Veritabanını Sıfırlama ve Seed Verisi](#15-veritabanını-sıfırlama-ve-seed-verisi)
16. [Test Kullanıcıları](#16-test-kullanıcıları)
17. [Geliştirme Ortamında Çalıştırma (Docker Olmadan)](#17-geliştirme-ortamında-çalıştırma-docker-olmadan)
18. [Sık Karşılaşılan Sorunlar](#18-sık-karşılaşılan-sorunlar)
19. [Dikkat Edilmesi Gereken Önemli Noktalar](#19-dikkat-edilmesi-gereken-önemli-noktalar)

---

## 1. Proje Genel Bakış

Bu sistem, bir dershane veya özel eğitim kurumunun günlük operasyonlarını dijital ortama taşımak için tasarlanmıştır. Temel işlevler:

- **Öğrenci Yönetimi:** Öğrenci kayıt, güncelleme, silme; ders atama; veli bağlantısı kurma; kullanıcı hesabı otomatik oluşturma
- **Öğretmen Yönetimi:** Öğretmen kaydı, branş bilgisi, ders ataması
- **Veli Yönetimi:** Velilerin öğrencileriyle ilişkilendirilmesi, sistem erişimi
- **Ders Yönetimi:** Ders oluşturma, öğretmen-ders eşleştirme, öğrenci kayıtları
- **Devamsızlık Takibi:** Ders bazlı yoklama (Geldi / Gelmedi / Geç Geldi / İzinli / Raporlu)
- **Ödeme Yönetimi:** Öğrenci ödeme kayıtları, durum takibi (Ödendi / Bekliyor / Gecikti / İptal)
- **Duyuru Sistemi:** Rol hedefli duyurular (tüm kullanıcılara veya belirli bir role)
- **Dashboard:** Her role özel istatistik ve özet ekran
- **Rol Tabanlı Erişim:** Yönetici / Öğretmen / Öğrenci / Veli rollerine göre farklı yetkiler

---

## 2. Teknoloji Yığını

| Katman | Teknoloji | Versiyon |
|--------|-----------|---------|
| Backend Framework | FastAPI (Python) | 0.115.0 |
| Backend Server | Uvicorn (ASGI) | 0.30.6 |
| Veritabanı Sürücüsü | psycopg2 (raw SQL, ORM yok) | 2.9.9 |
| Veri Doğrulama | Pydantic | 2.8.2 |
| JWT Kimlik Doğrulama | python-jose | 3.3.0 |
| Şifre Hashleme | passlib + bcrypt | 1.7.4 / 4.0.1 |
| Frontend Framework | React | 19.2.5 |
| Build Aracı | Vite | 8.0.10 |
| HTTP İstemcisi | Fetch API (yerleşik) | — |
| Veritabanı | PostgreSQL | 15 |
| Web Sunucusu (prod) | NGINX | alpine |
| Containerization | Docker + Docker Compose | — |

---

## 3. Sistem Gereksinimleri

Uygulamayı **Docker ile** çalıştırmak için:

- Docker Desktop (Windows/Mac) veya Docker Engine (Linux) kurulu olmalı
- Docker Compose (genellikle Docker Desktop ile gelir)
- En az 2 GB RAM, 3 GB boş disk alanı

Geliştirme ortamında **Docker olmadan** çalıştırmak için ek olarak:

- Python 3.11+
- Node.js 20+
- PostgreSQL 15

---

## 4. Hızlı Başlangıç — Docker ile Çalıştırma

Bu yöntem, tüm servisleri (veritabanı + backend + frontend) tek komutla ayağa kaldırır.

### Adım 1: Projeyi İndirin

```bash
git clone <repo-url>
cd "Dershane otomasyonu"
```

### Adım 2: .env Dosyasını Kontrol Edin

Proje kökünde `.env` dosyası zaten mevcuttur. İçeriği kontrol edin ve gerekirse düzenleyin:

```bash
cat .env
```

### Adım 3: Docker Image'larını Build Edin ve Başlatın

```bash
docker compose up --build
```

Bu komut sırayla şunları yapar:
1. PostgreSQL 15 container'ını başlatır
2. `initdb/01_dershane_backup.sql` dosyasını otomatik olarak çalıştırarak veritabanını kurar
3. Backend FastAPI uygulamasını build edip başlatır (backend'in sağlıklı olması için PostgreSQL'in hazır olmasını bekler)
4. Frontend React uygulamasını build edip NGINX üzerinden serve eder

### Adım 4: Uygulamaya Erişin

| Servis | Adres |
|--------|-------|
| Frontend (Uygulama) | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Dokümantasyonu (Swagger) | http://localhost:8000/docs |
| API Dokümantasyonu (ReDoc) | http://localhost:8000/redoc |

### Adım 5: Test Kullanıcısı ile Giriş Yapın

```
Email:    admin@dershane.com
Şifre:    admin123
```

> **Önemli Not:** Seed verisi (`05_seed.sql`) şifreleri düz metin olarak ekler. Sistemi canlıya almadan önce `hash_passwords.py` aracıyla tüm şifreleri hashleyin. Detaylar için [Bölüm 19](#19-dikkat-edilmesi-gereken-önemli-noktalar)'a bakın.

### Container'ları Durdurmak

```bash
docker compose down          # Sadece durdurur, veriler korunur
docker compose down -v       # Durdurur VE veritabanı verilerini siler (dikkatli kullanın)
```

---

## 5. Ortam Değişkenleri (.env)

Proje kökündeki `.env` dosyası tüm servisler tarafından okunur:

```env
# Veritabanı Ayarları
POSTGRES_DB=dershane_otomasyon_profesyonel
POSTGRES_USER=postgres
POSTGRES_PASSWORD=1234
POSTGRES_PORT=5432

# Servis Portları
BACKEND_PORT=8000
FRONTEND_PORT=5173

# JWT Token Ayarları
SECRET_KEY=dershane_otomasyonu_super_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
```

| Değişken | Açıklama |
|----------|----------|
| `POSTGRES_DB` | PostgreSQL veritabanı adı |
| `POSTGRES_USER` | Veritabanı kullanıcı adı |
| `POSTGRES_PASSWORD` | Veritabanı şifresi |
| `POSTGRES_PORT` | Host makinede açılan PostgreSQL portu |
| `BACKEND_PORT` | FastAPI'nin erişileceği port |
| `FRONTEND_PORT` | Frontend uygulamasının erişileceği port |
| `SECRET_KEY` | JWT token imzalama anahtarı — **canlıya alırken mutlaka değiştirin** |
| `ALGORITHM` | JWT algoritması (HS256) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token geçerlilik süresi dakika cinsinden (480 = 8 saat) |

---

## 6. Proje Dizin Yapısı

```
Dershane otomasyonu/
│
├── .env                          ← Ortam değişkenleri (tüm servisler için)
├── docker-compose.yml            ← 3 servisi (db, backend, frontend) tanımlar
│
├── backend/
│   ├── Dockerfile                ← Backend Docker image tarifi
│   ├── requirements.txt          ← Python bağımlılıkları
│   ├── hash_passwords.py         ← Şifre hashleme yardımcı scripti
│   ├── db.py                     ← Eski bağlantı dosyası (kullanılmıyor)
│   ├── app.py                    ← Eski Flask uygulaması (kullanılmıyor)
│   ├── .env                      ← Backend'e özgü ek env (isteğe bağlı)
│   ├── templates/                ← Eski Flask şablonları (kullanılmıyor)
│   │
│   └── app/                      ← Modern FastAPI uygulaması (asıl kod burası)
│       ├── __init__.py
│       ├── main.py               ← Uygulamanın giriş noktası
│       ├── database.py           ← Veritabanı bağlantı fonksiyonu
│       │
│       ├── auth/
│       │   ├── __init__.py
│       │   ├── security.py       ← Şifre hashleme + JWT oluşturma
│       │   └── dependencies.py   ← Token doğrulama + rol kontrolü
│       │
│       ├── schemas/              ← Gelen veriyi doğrulayan Pydantic modeller
│       │   ├── ogrenci_schema.py
│       │   ├── ogretmen_schema.py
│       │   ├── veli_schema.py
│       │   ├── ders_schema.py
│       │   ├── odeme_schema.py
│       │   ├── devamsizlik_schema.py
│       │   └── duyuru_schema.py
│       │
│       ├── repositories/         ← Veritabanı sorguları (SQL buraya yazılır)
│       │   ├── ogrenci_repository.py
│       │   ├── ogretmen_repository.py
│       │   ├── veli_repository.py
│       │   ├── ders_repository.py
│       │   ├── odeme_repository.py
│       │   ├── devamsizlik_repository.py
│       │   ├── duyuru_repository.py
│       │   └── kullanici_repository.py
│       │
│       ├── services/             ← İş mantığı (doğrulama, koordinasyon)
│       │   ├── ogrenci_service.py
│       │   ├── ogretmen_service.py
│       │   ├── veli_service.py
│       │   ├── ders_service.py
│       │   ├── odeme_service.py
│       │   ├── devamsizlik_service.py
│       │   ├── duyuru_service.py
│       │   └── kullanici_service.py
│       │
│       └── routers/              ← HTTP endpoint tanımları
│           ├── auth_router.py
│           ├── dashboard_router.py
│           ├── ogrenci_router.py
│           ├── ogretmen_router.py
│           ├── veli_router.py
│           ├── ders_router.py
│           ├── odeme_router.py
│           ├── devamsizlik_router.py
│           ├── duyuru_router.py
│           └── *_router_old.py   ← Eski router sürümleri (silinebilir)
│
├── frontend/
│   ├── Dockerfile                ← Frontend Docker image tarifi (Node build + NGINX)
│   ├── nginx.conf                ← NGINX yapılandırması (SPA routing + API proxy)
│   ├── vite.config.js            ← Vite build yapılandırması
│   ├── package.json              ← Node.js bağımlılıkları
│   ├── index.html                ← HTML giriş noktası
│   │
│   └── src/
│       ├── main.jsx              ← React uygulaması başlangıcı
│       ├── App.jsx               ← Ana bileşen: routing + sidebar + yetki kontrolü
│       ├── App.css               ← Genel uygulama stilleri
│       ├── index.css             ← Global stiller
│       │
│       ├── auth/
│       │   └── AuthContext.jsx   ← Oturum durumunu tüm bileşenlere dağıtır
│       │
│       ├── api/
│       │   ├── apiClient.js      ← HTTP isteklerini yapan merkezi fonksiyon
│       │   ├── authApi.js        ← Login ve /me endpoint çağrıları
│       │   ├── endpoints.js      ← Tüm API URL'leri tek dosyada
│       │   └── resourceApi.js    ← Genel CRUD işlemleri
│       │
│       ├── hooks/                ← Sayfa bileşenlerinin veri çektiği custom hook'lar
│       │   ├── useDashboard.js
│       │   ├── useDersler.js
│       │   ├── useDevamsizliklar.js
│       │   ├── useDuyurular.js
│       │   ├── useOdemeler.js
│       │   ├── useOgrenciler.js
│       │   └── useOgretmenler.js
│       │
│       └── pages/                ← Sayfa bileşenleri
│           ├── Login.jsx
│           ├── Dashboard.jsx
│           ├── Ogrenciler.jsx
│           ├── Ogretmenler.jsx
│           ├── Dersler.jsx
│           ├── Odemeler.jsx
│           ├── Devamsizliklar.jsx
│           ├── Duyurular.jsx
│           ├── Profil.jsx
│           └── YetkisizErisim.jsx
│
├── database/                     ← Veritabanı kurulum SQL dosyaları (geliştirme referansı)
│   ├── 01_create_schemas.sql     ← 5 schema oluşturur
│   ├── 02_create_tables.sql      ← 16 tablo oluşturur + rol seed verisi
│   ├── 03_create_indexes.sql     ← Performans indeksleri
│   ├── 04_partition_design.sql   ← Devamsızlık tablosu partition tasarımı
│   ├── 05_seed.sql               ← Örnek veriler (öğrenci, öğretmen, ödeme vb.)
│   └── 06_queries.sql            ← Örnek sorgular ve stored procedure'lar
│
└── initdb/
    └── 01_dershane_backup.sql    ← Docker başlangıcında otomatik çalışan tam backup
```

---

## 7. Backend Mimarisi

Backend **4 katmanlı** bir mimari kullanır. Her katmanın tek bir sorumluluğu vardır:

```
HTTP İsteği
    │
    ▼
┌─────────────┐
│   Router    │  ← HTTP verb ve URL tanımı, yetki kontrolü
│  (routers/) │
└──────┬──────┘
       │ çağırır
       ▼
┌─────────────┐
│   Service   │  ← İş mantığı: doğrulama, koordinasyon, transaction yönetimi
│ (services/) │
└──────┬──────┘
       │ çağırır
       ▼
┌─────────────┐
│ Repository  │  ← SQL sorguları, sadece veritabanı ile konuşur
│(repositories│
└──────┬──────┘
       │ kullanır
       ▼
┌─────────────┐
│  Database   │  ← psycopg2 ile PostgreSQL bağlantısı
│(database.py)│
└─────────────┘
```

### Neden ORM Kullanılmamış?

Proje SQLAlchemy veya benzeri bir ORM kullanmaz. Tüm sorgular `psycopg2` ile doğrudan SQL olarak yazılmıştır. Bu tercih:
- Karmaşık JOIN sorgularında tam kontrol sağlar
- Üretilen SQL'i şeffaf tutar
- PostgreSQL'e özgü özellikleri (partition, schema) kolayca kullanabilir

### Veritabanı Bağlantısı

Her API isteği için bağlantı açılır, istek sonunda kapatılır (connection pooling yoktur):

```python
# backend/app/database.py
def get_connection():
    return psycopg2.connect(
        host=DB_HOST, port=DB_PORT,
        dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD,
        cursor_factory=RealDictCursor  # Sonuçlar dict olarak gelir
    )
```

`RealDictCursor` sayesinde sorgu sonuçları `row["kolon_adi"]` şeklinde erişilebilir Python dict'leri olarak döner.

### Schema Doğrulama (Pydantic)

Gelen JSON verileri router'a ulaşmadan önce Pydantic şemaları tarafından doğrulanır:

```python
# Örnek: Öğrenci oluşturma için beklenen veri yapısı
class OgrenciCreate(OgrenciBase):
    ogrenci_no: str          # Zorunlu
    ad: str                  # Zorunlu
    soyad: str               # Zorunlu
    tc_no: Optional[str]     # İsteğe bağlı
    ders_ids: list[int]      # Atanacak ders ID listesi
    veli_ad: Optional[str]   # Veli bilgisi isteğe bağlı
    ...
```

Pydantic, boş string'leri otomatik olarak `None`'a çevirir (validator ile).

---

## 8. Frontend Mimarisi

Frontend bir **Single Page Application (SPA)**'dır. Sayfa yenilenmez; React bileşenleri arası geçişler `aktifSayfa` state değişkeni ile yönetilir.

### Uygulama Akışı

```
main.jsx
  └── App.jsx (AuthProvider ile sarılı)
        ├── Kullanıcı giriş yapmadıysa → Login.jsx gösterilir
        └── Kullanıcı giriş yaptıysa → Sidebar + aktif sayfa gösterilir
              ├── Dashboard.jsx
              ├── Ogrenciler.jsx
              ├── Ogretmenler.jsx
              ├── Dersler.jsx
              ├── Odemeler.jsx
              ├── Devamsizliklar.jsx
              ├── Duyurular.jsx
              └── Profil.jsx
```

### AuthContext — Oturum Yönetimi

`AuthContext.jsx`, kullanıcı oturumunu tüm bileşenlere sağlar. Sayfa yenilendiğinde:

1. `localStorage`'dan `access_token` okunur
2. `/api/auth/me` endpoint'i çağrılarak token doğrulanır
3. Geçerliyse kullanıcı state'e set edilir, geçersizse token silinir ve login sayfası gösterilir

### API İstekleri

Tüm HTTP istekleri `apiClient.js` üzerinden geçer:

- Her isteğe otomatik olarak `Authorization: Bearer <token>` header'ı eklenir
- 401 gelirse `localStorage` temizlenir (otomatik çıkış)
- 403 gelirse kullanıcıya hata mesajı gösterilir

```javascript
// Örnek kullanım
const response = await apiClient("/api/ogrenciler/", { method: "GET" });
```

### NGINX Proxy Yapılandırması

Production'da frontend NGINX üzerinden çalışır. NGINX iki görev üstlenir:

1. **Statik dosya sunumu:** React build çıktısını (`/dist`) serve eder
2. **API proxy:** `/api/` ile başlayan istekleri `http://backend:8000/api/`'ye iletir
3. **SPA routing:** Bilinmeyen tüm route'ları `index.html`'e yönlendirir (React Router uyumlu)

```nginx
location /api/ {
    proxy_pass http://backend:8000/api/;
}
location /auth/ {
    proxy_pass http://backend:8000/api/auth/;
}
location / {
    try_files $uri /index.html;
}
```

---

## 9. Veritabanı Yapısı

PostgreSQL veritabanı **5 schema**'ya bölünmüştür. Bu yapı, tabloları mantıksal gruplara ayırarak karmaşıklığı yönetir.

### Schema'lar

```
dershane_otomasyon_profesyonel (veritabanı)
├── sistem.*      ← Kullanıcı hesapları ve roller
├── kisi.*        ← Kişi profilleri (öğrenci, öğretmen, veli, yönetici)
├── akademik.*    ← Dersler, sınıflar, devamsızlık kayıtları
├── finans.*      ← Ödemeler ve maaş kayıtları
└── iletisim.*    ← Duyurular
```

### Tablolar ve Alanları

#### `sistem.rol`
| Alan | Tip | Açıklama |
|------|-----|----------|
| `rol_id` | SERIAL PK | Otomatik ID |
| `rol_adi` | VARCHAR(50) UNIQUE | Yönetici / Öğretmen / Öğrenci / Veli |
| `aciklama` | TEXT | Rol açıklaması |

#### `sistem.kullanici`
| Alan | Tip | Açıklama |
|------|-----|----------|
| `kullanici_id` | SERIAL PK | |
| `rol_id` | INT FK | sistem.rol'e bağlı |
| `email` | VARCHAR(100) UNIQUE | Giriş için kullanılan email |
| `sifre` | VARCHAR(255) | bcrypt hashlenmiş şifre |
| `aktif_mi` | BOOLEAN | FALSE yapılırsa kullanıcı sisteme giremez |
| `olusturma_tarihi` | TIMESTAMP | |

#### `kisi.ogrenci`
| Alan | Tip | Açıklama |
|------|-----|----------|
| `ogrenci_id` | SERIAL PK | |
| `kullanici_id` | INT FK UNIQUE | Giriş hesabı (NULL olabilir) |
| `ogrenci_no` | VARCHAR(20) UNIQUE | Örn: OGR-1001 |
| `ad`, `soyad` | VARCHAR(50) | |
| `tc_no` | VARCHAR(11) UNIQUE | 11 haneli, sadece rakam |
| `dogum_tarihi` | DATE | |
| `telefon` | VARCHAR(20) | |
| `adres` | TEXT | |
| `kayit_tarihi` | DATE | Sisteme kayıt tarihi |
| `durum` | VARCHAR(20) | Aktif / Pasif / Mezun / Kaydı Silindi |

#### `kisi.ogretmen`
| Alan | Tip | Açıklama |
|------|-----|----------|
| `ogretmen_id` | SERIAL PK | |
| `kullanici_id` | INT FK UNIQUE | |
| `ad`, `soyad` | VARCHAR(50) | |
| `tc_no` | VARCHAR(11) UNIQUE | |
| `telefon`, `email` | VARCHAR | |
| `brans` | VARCHAR(100) | Ders branşı |
| `ise_baslama_tarihi` | DATE | |
| `durum` | VARCHAR(20) | Aktif / Pasif / Ayrıldı |

#### `kisi.veli`
| Alan | Tip | Açıklama |
|------|-----|----------|
| `veli_id` | SERIAL PK | |
| `kullanici_id` | INT FK UNIQUE | |
| `ad`, `soyad` | VARCHAR(50) | |
| `tc_no` | VARCHAR(11) UNIQUE | |
| `telefon` | VARCHAR(20) NOT NULL | |
| `email`, `adres` | — | |

#### `kisi.yonetici`
| Alan | Tip | Açıklama |
|------|-----|----------|
| `yonetici_id` | SERIAL PK | |
| `kullanici_id` | INT FK UNIQUE | |
| `ad`, `soyad`, `tc_no`, `telefon`, `email` | — | |
| `gorev` | VARCHAR(100) | Örn: Kurum Müdürü |
| `durum` | VARCHAR(20) | Aktif / Pasif / Ayrıldı |

#### `akademik.ders`
| Alan | Tip | Açıklama |
|------|-----|----------|
| `ders_id` | SERIAL PK | |
| `ogretmen_id` | INT FK | kisi.ogretmen'e bağlı |
| `ders_adi` | VARCHAR(100) | |
| `ders_kodu` | VARCHAR(20) UNIQUE | Örn: MAT101 |
| `aciklama` | TEXT | |
| `aktif_mi` | BOOLEAN | |

#### `akademik.sinif` ve `akademik.sube`
Sınıf seviyeleri (8. Sınıf, 9. Sınıf vb.) ve her sınıfın şubeleri (8-A, 8-B vb.) ayrı tablolarda tutulur.

#### `akademik.ogrenci_veli` (ilişki tablosu)
Öğrenci-Veli çoktan-çoğa ilişkisi. `yakinlik` alanı: Anne / Baba / Kardeş / Akraba / Diğer. `asil_veli_mi` alanı birden fazla veli olduğunda ana veliye işaret eder.

#### `akademik.ogrenci_sinif` (ilişki tablosu)
Öğrencinin hangi şubede olduğunu ve geçmiş sınıf kayıtlarını tutar.

#### `akademik.ogrenci_ders` (ilişki tablosu)
Öğrenci hangi derslere kayıtlı? `UNIQUE(ogrenci_id, ders_id)` kısıtı aynı dersi iki kez eklemeyi engeller.

#### `akademik.devamsizlik`
| Alan | Tip | Açıklama |
|------|-----|----------|
| `devamsizlik_id` | SERIAL PK | |
| `ogrenci_id`, `ders_id`, `ogretmen_id` | INT FK | |
| `tarih` | DATE | Devamsızlık tarihi |
| `durum` | VARCHAR(20) | Geldi / Gelmedi / Geç Geldi / İzinli / Raporlu |
| `aciklama` | TEXT | |

`UNIQUE(ogrenci_id, ders_id, tarih)` — aynı öğrenci için aynı ders ve aynı günde yalnızca bir kayıt olabilir.

#### `finans.odeme`
| Alan | Tip | Açıklama |
|------|-----|----------|
| `odeme_id` | SERIAL PK | |
| `ogrenci_id` | INT FK | |
| `veli_id` | INT FK | Ödemeyi yapan veli |
| `miktar` | NUMERIC(10,2) | Pozitif olmalı |
| `odeme_tarihi` | DATE | Fiili ödeme tarihi |
| `son_odeme_tarihi` | DATE | Son ödeme tarihi |
| `durum` | VARCHAR(20) | Ödendi / Bekliyor / Gecikti / İptal |
| `odeme_tipi` | VARCHAR(30) | Nakit / Kredi Kartı / Havale-EFT |
| `aciklama` | TEXT | |

#### `finans.maas`
Öğretmen maaş ödeme kayıtları. `donem` alanı "2026-04" gibi yıl-ay formatında tutulur.

#### `iletisim.duyuru`
| Alan | Tip | Açıklama |
|------|-----|----------|
| `duyuru_id` | SERIAL PK | |
| `yonetici_id` | INT FK | Duyuruyu yayınlayan yönetici |
| `hedef_rol_id` | INT FK | NULL ise herkese, dolu ise o role |
| `baslik` | VARCHAR(150) | |
| `icerik` | TEXT | |
| `olusturma_tarihi` | TIMESTAMP | |
| `aktif_mi` | BOOLEAN | FALSE yapılırsa duyuru gizlenir |

---

## 10. Kimlik Doğrulama ve Yetkilendirme

### Giriş Akışı (Adım Adım)

```
1. Kullanıcı email + şifre girer → Login.jsx
2. POST /api/auth/login isteği gönderilir
3. Backend email ile kullanıcıyı veritabanında bulur
4. bcrypt ile şifre doğrulanır
5. Başarılıysa JWT token oluşturulur (kullanici_id + email + rol içerir)
6. Token + kullanıcı bilgisi frontend'e döner
7. Token localStorage'a kaydedilir
8. Sonraki her istekte Authorization: Bearer <token> header'ı eklenir
9. Backend her istekte token'ı doğrular ve kullanıcıyı veritabanından çeker
```

### JWT Token İçeriği

```json
{
  "kullanici_id": 1,
  "email": "admin@dershane.com",
  "rol": "Yönetici",
  "exp": 1748123456
}
```

Token süresi: **480 dakika (8 saat)**. Süre dolunca kullanıcı otomatik çıkış yapılır.

### Yetki Kontrolü (Backend)

İki tip kontrol mekanizması vardır:

**1. Sadece giriş kontrolü:**
```python
current_user = Depends(get_current_user)
# Token geçerliyse kullanıcı bilgisini döner, geçersizse 401 fırlatır
```

**2. Rol zorunluluğu:**
```python
current_user = Depends(require_roles("Yönetici"))
# Sadece Yönetici rolündekiler geçer, diğerleri 403 alır

current_user = Depends(require_roles("Yönetici", "Öğretmen"))
# Hem Yönetici hem de Öğretmen geçer
```

### Kullanıcı Pasif Yapma

`sistem.kullanici` tablosundaki `aktif_mi` alanı `FALSE` yapıldığında kullanıcı sisteme giremez. Token olsa bile backend her istekte bu alanı kontrol eder.

---

## 11. API Endpoint Referansı

Tüm endpoint'ler `http://localhost:8000` üzerinden erişilebilir. Swagger dokümantasyonu için `/docs` adresini ziyaret edin.

### Kimlik Doğrulama

| Method | URL | Açıklama | Yetki |
|--------|-----|----------|-------|
| POST | `/api/auth/login` | Giriş yap, token al | Herkese açık |
| GET | `/api/auth/me` | Mevcut kullanıcı bilgisi | Token gerekli |

**Login isteği örneği:**
```json
POST /api/auth/login
{
  "email": "admin@dershane.com",
  "sifre": "admin123"
}
```

**Login cevabı örneği:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "kullanici_id": 1,
    "email": "admin@dershane.com",
    "rol": "Yönetici",
    "profil": { "yonetici_id": 1, "ad": "Murat", "soyad": "Yönetici", "gorev": "Kurum Müdürü" }
  }
}
```

### Öğrenciler

| Method | URL | Açıklama | Yetki |
|--------|-----|----------|-------|
| GET | `/api/ogrenciler/` | Öğrenci listesi | Tüm roller (filtreli) |
| POST | `/api/ogrenciler/` | Yeni öğrenci ekle | Yönetici |
| PUT | `/api/ogrenciler/{id}` | Öğrenci güncelle | Yönetici |
| DELETE | `/api/ogrenciler/{id}` | Öğrenci sil | Yönetici |

GET isteğine opsiyonel query parametreleri eklenebilir:
- `?arama=Ali` — isim/numara ile arama
- `?durum=Aktif` — duruma göre filtrele

### Öğretmenler

| Method | URL | Açıklama | Yetki |
|--------|-----|----------|-------|
| GET | `/api/ogretmenler/` | Öğretmen listesi | Tüm roller |
| POST | `/api/ogretmenler/` | Yeni öğretmen ekle | Yönetici |
| PUT | `/api/ogretmenler/{id}` | Öğretmen güncelle | Yönetici |
| DELETE | `/api/ogretmenler/{id}` | Öğretmen sil | Yönetici |

### Veliler

| Method | URL | Açıklama | Yetki |
|--------|-----|----------|-------|
| GET | `/api/veliler/` | Veli listesi | Yönetici |
| POST | `/api/veliler/` | Yeni veli ekle | Yönetici |
| PUT | `/api/veliler/{id}` | Veli güncelle | Yönetici |
| DELETE | `/api/veliler/{id}` | Veli sil | Yönetici |

### Dersler

| Method | URL | Açıklama | Yetki |
|--------|-----|----------|-------|
| GET | `/api/dersler/` | Ders listesi | Tüm roller |
| POST | `/api/dersler/` | Yeni ders ekle | Yönetici |
| PUT | `/api/dersler/{id}` | Ders güncelle | Yönetici |
| DELETE | `/api/dersler/{id}` | Ders sil | Yönetici |

### Ödemeler

| Method | URL | Açıklama | Yetki |
|--------|-----|----------|-------|
| GET | `/api/odemeler/` | Ödeme listesi | Tüm roller (filtreli) |
| POST | `/api/odemeler/` | Yeni ödeme ekle | Yönetici |
| PUT | `/api/odemeler/{id}` | Ödeme güncelle | Yönetici |
| DELETE | `/api/odemeler/{id}` | Ödeme sil | Yönetici |

### Devamsızlık

| Method | URL | Açıklama | Yetki |
|--------|-----|----------|-------|
| GET | `/api/devamsizliklar/` | Devamsızlık kayıtları | Tüm roller (filtreli) |
| POST | `/api/devamsizliklar/` | Devamsızlık kaydı ekle | Yönetici, Öğretmen |
| PUT | `/api/devamsizliklar/{id}` | Kayıt güncelle | Yönetici, Öğretmen |
| DELETE | `/api/devamsizliklar/{id}` | Kayıt sil | Yönetici |

### Duyurular

| Method | URL | Açıklama | Yetki |
|--------|-----|----------|-------|
| GET | `/api/duyurular/` | Duyuru listesi | Tüm roller |
| POST | `/api/duyurular/` | Yeni duyuru ekle | Yönetici |
| PUT | `/api/duyurular/{id}` | Duyuru güncelle | Yönetici |
| DELETE | `/api/duyurular/{id}` | Duyuru sil | Yönetici |

### Dashboard

| Method | URL | Açıklama | Yetki |
|--------|-----|----------|-------|
| GET | `/api/dashboard/ozet` | Role göre istatistikler | Tüm roller |

---

## 12. Rol Tabanlı Yetki Matrisi

### Frontend Menü Erişimi

| Sayfa | Yönetici | Öğretmen | Öğrenci | Veli |
|-------|----------|----------|---------|------|
| Dashboard | ✅ | ✅ | ✅ | ✅ |
| Profil | ✅ | ✅ | ✅ | ✅ |
| Duyurular | ✅ | ✅ | ✅ | ✅ |
| Öğrenciler | ✅ | — | — | — |
| Öğretmenler | ✅ | — | — | — |
| Dersler | ✅ | ✅ | ✅ | — |
| Ödemeler | ✅ | — | ✅ | ✅ |
| Devamsızlık | ✅ | ✅ | ✅ | ✅ |

### Dashboard İçeriği Role Göre

| İstatistik | Yönetici | Öğretmen | Öğrenci | Veli |
|-----------|----------|----------|---------|------|
| Toplam öğrenci/öğretmen sayısı | ✅ | — | — | — |
| Kendi dersleri | — | ✅ | ✅ | — |
| Kendi öğrencileri | — | ✅ | — | ✅ |
| Gelir / bekleyen tutar | ✅ | — | ✅ (kendi) | ✅ (çocuğu) |

### Veri Filtreleme Kuralları

- **Yönetici:** Tüm verileri görür, düzenleyebilir
- **Öğretmen:** Sadece kendi derslerini ve o derslerdeki devamsızlıkları görür
- **Öğrenci:** Sadece kendi kayıtlarını görür (ders, ödeme, devamsızlık)
- **Veli:** Sadece bağlı olduğu öğrenci/öğrencilerin kayıtlarını görür

Bu filtreleme `service` katmanında `current_user["rol_adi"]` kontrolüyle yapılır.

---

## 13. Her Dosyanın Görevi

### Backend

| Dosya | Görevi |
|-------|--------|
| `backend/app/main.py` | FastAPI uygulamasını oluşturur, tüm router'ları ve CORS middleware'i ekler |
| `backend/app/database.py` | `get_connection()` fonksiyonunu sağlar, environment'tan bağlantı bilgilerini okur |
| `backend/app/auth/security.py` | `hash_password()`, `verify_password()`, `create_access_token()` fonksiyonlarını içerir |
| `backend/app/auth/dependencies.py` | `get_current_user` ve `require_roles()` dependency'lerini tanımlar; her korumalı endpoint bunları kullanır |
| `backend/app/schemas/*.py` | Gelen HTTP gövdesini doğrulayan Pydantic modeller; tip güvenliği sağlar |
| `backend/app/repositories/ogrenci_repository.py` | Öğrencilere ait tüm SQL sorgularını içerir (listeleme, ekleme, güncelleme, silme, veli bulma, ders güncelleme) |
| `backend/app/services/ogrenci_service.py` | Öğrenci ekleme/güncelleme için iş mantığı: TC kontrolü, öğrenci no tekrar kontrolü, veli işlemleri, kullanıcı hesabı oluşturma koordinasyonu ve transaction yönetimi |
| `backend/app/routers/ogrenci_router.py` | GET/POST/PUT/DELETE endpoint tanımları; hangi role ne izni var burada belirlenir |
| `backend/app/routers/auth_router.py` | Login ve /me endpoint'leri; JWT üretimi ve profil çekimi burada yapılır |
| `backend/app/routers/dashboard_router.py` | Role özel istatistik sorgularını çalıştırır (tek endpoint, 4 farklı SQL bloğu) |
| `backend/app/services/kullanici_service.py` | Öğrenci veya veli eklendiğinde otomatik `sistem.kullanici` kaydı oluşturur |
| `backend/hash_passwords.py` | Veritabanındaki düz metin şifreleri bcrypt hash'e çeviren tek kullanımlık script |

### Frontend

| Dosya | Görevi |
|-------|--------|
| `frontend/src/main.jsx` | React uygulamasını DOM'a render eder, `AuthProvider`'ı en üste sarar |
| `frontend/src/App.jsx` | Ana bileşen: giriş durumu kontrolü, sidebar render, aktif sayfayı gösterme, rol bazlı menü filtreleme |
| `frontend/src/auth/AuthContext.jsx` | `user`, `token`, `login()`, `logout()`, `girisYapildiMi` state'lerini tüm uygulamaya sağlar |
| `frontend/src/api/apiClient.js` | Tüm HTTP isteklerinin geçtiği merkezi fonksiyon; token ekleme, hata işleme burada yapılır |
| `frontend/src/api/endpoints.js` | Tüm API URL'leri tek bir yerde sabit olarak tanımlı; URL değiştiğinde tek bir yerden düzeltilir |
| `frontend/src/api/authApi.js` | Login ve /me API çağrıları için özel fonksiyonlar |
| `frontend/src/api/resourceApi.js` | CRUD operasyonları için genel yardımcı fonksiyonlar |
| `frontend/src/hooks/useOgrenciler.js` | Öğrenci verisi çekme, ekleme, güncelleme, silme mantığını Ogrenciler.jsx'ten soyutlar |
| `frontend/src/pages/Login.jsx` | Email + şifre formu, hata gösterimi, `login()` fonksiyonunu çağırır |
| `frontend/src/pages/Dashboard.jsx` | `/api/dashboard/ozet` endpoint'inden role özel istatistikleri çeker ve gösterir |
| `frontend/src/pages/Ogrenciler.jsx` | Öğrenci listesi, arama/filtreleme, ekleme/düzenleme formu |
| `frontend/src/pages/YetkisizErisim.jsx` | Yetkisiz sayfaya erişim denenmesinde gösterilen hata sayfası |

### Veritabanı

| Dosya | Görevi |
|-------|--------|
| `database/01_create_schemas.sql` | 5 schema oluşturur |
| `database/02_create_tables.sql` | Tüm tabloları oluşturur, foreign key kısıtlarını tanımlar, 4 rolü seed'ler |
| `database/03_create_indexes.sql` | Sık sorgulanan alanlara (email, tc_no, tarih vb.) index ekler |
| `database/04_partition_design.sql` | `akademik.devamsizlik_partitioned` tablosunu yıl bazlı partition'larla kurar |
| `database/05_seed.sql` | 1 yönetici, 5 öğretmen, 8 öğrenci, 8 veli, 6 ders ve örnek kayıtlar ekler |
| `database/06_queries.sql` | Sık kullanılan karmaşık sorgular ve stored procedure örnekleri |
| `initdb/01_dershane_backup.sql` | Docker başlangıcında otomatik çalışan tam veritabanı backup'ı |

---

## 14. Veri Akışı — Bir İstek Nasıl İşlenir?

Örnek: Yönetici yeni bir öğrenci ekliyor.

```
1. Kullanıcı formu doldurur → Ogrenciler.jsx
2. useOgrenciler hook'u apiClient ile POST /api/ogrenciler/ isteği gönderir
3. apiClient otomatik olarak Authorization: Bearer <token> header'ı ekler
4. FastAPI router (ogrenci_router.py) isteği alır
5. Pydantic OgrenciCreate şeması JSON'u doğrular (tip kontrolü, zorunlu alanlar)
6. require_roles("Yönetici") dependency token'ı decode eder, rolü kontrol eder
7. ogrenci_ekle_service() çağrılır (ogrenci_service.py)
8. Service katmanında:
   a. TC no formatı kontrol edilir
   b. Telefon formatı kontrol edilir
   c. Öğrenci numarasının tekrar etmediği kontrol edilir (ogrenci_repository.py)
   d. TC'nin başka öğrencide olmadığı kontrol edilir (ogrenci_repository.py)
   e. Seçilen ders ID'lerinin geçerli olduğu kontrol edilir (ogrenci_repository.py)
9. ogrenci_ekle_repo() öğrenciyi veritabanına yazar (ogrenci_repository.py)
10. kullanici_service.py otomatik login hesabı oluşturur (email + hash'li şifre)
11. Öğrenci-ders ilişkileri yazılır
12. Veli bilgisi varsa: veli oluşturulur/güncellenir, veli hesabı oluşturulur, bağlantı kurulur
13. conn.commit() ile tüm değişiklikler veritabanına işlenir
14. Başarı mesajı JSON olarak döner → Frontend başarı bildirimi gösterir
```

Hata durumunda `conn.rollback()` çağrılır; hiçbir kısmi veri kalmaz.

---

## 15. Veritabanını Sıfırlama ve Seed Verisi

### Docker ile Sıfırdan Kurulum

```bash
# Tüm container ve volume'ları sil
docker compose down -v

# Yeniden başlat (initdb klasörü otomatik çalışır)
docker compose up --build
```

### Manuel SQL Çalıştırma (Geliştirme)

```bash
# PostgreSQL container'ına bağlan
docker exec -it dershane_db psql -U postgres -d dershane_otomasyon_profesyonel

# Sırasıyla çalıştırın:
\i /sql/01_create_schemas.sql
\i /sql/02_create_tables.sql
\i /sql/03_create_indexes.sql
\i /sql/04_partition_design.sql
\i /sql/05_seed.sql
```

### Mevcut Veritabanını Backup Alma

```bash
docker exec dershane_db pg_dump -U postgres dershane_otomasyon_profesyonel > backup.sql
```

---

## 16. Test Kullanıcıları

Seed verisi (`database/05_seed.sql`) aşağıdaki test hesaplarını oluşturur:

> **Uyarı:** Seed verisi şifreleri düz metin olarak ekler. Docker'ın `initdb` ile çalıştırdığı `01_dershane_backup.sql` dosyasındaki şifreler hashlenmiş olabilir. Hangisinin aktif olduğunu `hash_passwords.py` scriptiyle düzenleyin.

### Yönetici
| Email | Şifre |
|-------|-------|
| admin@dershane.com | admin123 |

### Öğretmenler
| Email | Şifre | Branş |
|-------|-------|-------|
| ahmet.kaya@dershane.com | ogretmen123 | Matematik |
| zeynep.demir@dershane.com | ogretmen123 | Türkçe |
| mehmet.celik@dershane.com | ogretmen123 | Fen Bilimleri |
| selin.ozdemir@dershane.com | ogretmen123 | Fizik |
| mustafa.aydin@dershane.com | ogretmen123 | Kimya |

### Öğrenciler
| Email | Şifre | Öğrenci No |
|-------|-------|------------|
| ali.yilmaz@ogrenci.com | ogrenci123 | OGR-1001 |
| ayse.karaca@ogrenci.com | ogrenci123 | OGR-1002 |
| emir.sahin@ogrenci.com | ogrenci123 | OGR-1003 |
| elif.arslan@ogrenci.com | ogrenci123 | OGR-1004 |
| eren.yildiz@ogrenci.com | ogrenci123 | OGR-1005 |
| zehra.aydin@ogrenci.com | ogrenci123 | OGR-1006 |
| burak.demir@ogrenci.com | ogrenci123 | OGR-1007 |
| irem.koc@ogrenci.com | ogrenci123 | OGR-1008 |

### Veliler
| Email | Şifre | Öğrencisi |
|-------|-------|-----------|
| hasan.yilmaz@veli.com | veli123 | Ali Yılmaz |
| fatma.karaca@veli.com | veli123 | Ayşe Karaca |
| murat.sahin@veli.com | veli123 | Emir Şahin |
| sema.arslan@veli.com | veli123 | Elif Arslan |
| mehmet.yildiz@veli.com | veli123 | Eren Yıldız |

---

## 17. Geliştirme Ortamında Çalıştırma (Docker Olmadan)

### Adım 1: PostgreSQL Kurulumu

PostgreSQL 15 kurulu ve çalışıyor olmalı. `database/01_create_schemas.sql` ile `05_seed.sql` arasındaki dosyaları sırayla çalıştırın.

### Adım 2: Backend

```bash
cd backend

# Sanal ortam oluştur
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# Bağımlılıkları kur
pip install -r requirements.txt

# Ortam değişkenlerini ayarla (backend/.env veya sistem)
# DB_HOST=localhost
# DB_PORT=5432
# DB_NAME=dershane_otomasyon_profesyonel
# DB_USER=postgres
# DB_PASSWORD=1234
# SECRET_KEY=dershane_otomasyonu_super_secret_key
# ALGORITHM=HS256
# ACCESS_TOKEN_EXPIRE_MINUTES=480

# Başlat
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Adım 3: Frontend

```bash
cd frontend

# Bağımlılıkları kur
npm install

# Geliştirme sunucusunu başlat
npm run dev
```

Geliştirme modunda frontend `http://localhost:5173`, backend `http://localhost:8000` adresinde çalışır.

Frontend `vite.config.js` dosyasına proxy eklemek gerekebilir; yoksa CORS hatası alınabilir. Mevcut `main.py` `localhost:5173` için CORS açmıştır, bu yüzden doğrudan çalışmalıdır.

---

## 18. Sık Karşılaşılan Sorunlar

### Sorun: Docker başlatınca backend "connection refused" hatası veriyor

**Neden:** Backend, PostgreSQL hazır olmadan önce başlamaya çalışmış.

**Çözüm:** `docker-compose.yml` içinde `depends_on` ve `healthcheck` zaten yapılandırılmış. Yine de hata alırsanız:
```bash
docker compose down && docker compose up
```

### Sorun: Login olunca "Email veya şifre hatalı" diyor, doğru bilgiler giriliyor

**Neden:** Seed verisi şifreleri düz metin ekler ama sistem bcrypt hash bekler.

**Çözüm:**
```bash
# Backend container içinde
docker exec -it dershane_backend python hash_passwords.py
```
Bu script tüm kullanıcıların şifrelerini hashler.

### Sorun: API endpoint'i 401 döndürüyor

**Neden:** Token eksik, geçersiz veya süresi dolmuş.

**Çözüm:** Tarayıcı DevTools > Application > LocalStorage'da `access_token` var mı kontrol edin. Yoksa tekrar giriş yapın.

### Sorun: API endpoint'i 403 döndürüyor

**Neden:** Kullanıcının rolü bu işlem için yetersiz.

**Çözüm:** `require_roles()` bağımlılığını kontrol edin. Doğru rolle giriş yapıldığından emin olun.

### Sorun: Frontend açılıyor ama API istekleri 404 veriyor

**Neden:** NGINX proxy yapılandırması veya CORS ayarı eksik olabilir.

**Çözüm:** Docker ortamında `nginx.conf` kontrol edin. Geliştirme ortamında `main.py`'deki `allow_origins` listesine frontend portunu ekleyin.

### Sorun: Öğrenci eklerken "Bu TC kimlik numarası başka bir öğrencide kullanılıyor" hatası

**Neden:** `kisi.ogrenci.tc_no` alanı `UNIQUE` kısıtına sahip.

**Çözüm:** Farklı bir TC numarası kullanın veya mevcut öğrenciyi düzenleyin.

### Sorun: Veritabanında tablo bulunamadı hatası

**Neden:** SQL dosyaları henüz çalıştırılmamış veya yanlış sırayla çalıştırılmış.

**Çözüm:** `initdb/01_dershane_backup.sql` tam kurulumu içerir. Docker yeniden başlatıldığında otomatik çalışır.

---

## 19. Dikkat Edilmesi Gereken Önemli Noktalar

### Şifre Güvenliği — Canlıya Almadan Önce Zorunlu

`database/05_seed.sql` ve muhtemelen `initdb/01_dershane_backup.sql` şifreleri **düz metin** olarak veritabanına yazar. Sistem `bcrypt` hash bekler. Canlı ortama geçmeden:

```bash
# Backend container içinde çalıştırın
python hash_passwords.py
```

Bu script `sistem.kullanici` tablosundaki tüm şifreleri bcrypt hash'e dönüştürür.

### SECRET_KEY Değiştirme

`.env` dosyasındaki `SECRET_KEY` değeri canlı ortamda güçlü ve rastgele bir değer olmalıdır:

```python
import secrets
print(secrets.token_hex(32))  # Güçlü bir anahtar üretir
```

### Eski Dosyalar

Aşağıdaki dosyalar eski (Flask döneminden kalma) kod içerir ve aktif olarak kullanılmıyor. Temizlenebilir:
- `backend/app.py`
- `backend/db.py`
- `backend/templates/`
- `backend/app/routers/*_router_old.py`

### Bağlantı Havuzu (Connection Pooling)

Mevcut mimaride her API isteğinde yeni bir veritabanı bağlantısı açılıp kapanır. Yüksek trafikte performans sorunu yaratabilir. Canlı ortam için `psycopg2.pool` veya `asyncpg` ile bağlantı havuzu eklenmesi önerilir.

### HTTPS

Docker Compose yapılandırması HTTP üzerinden çalışır. Canlı ortamda NGINX'e SSL sertifikası eklenmeli (Let's Encrypt veya kurumsal sertifika).
#   D e r s h a n e - o t o m a s y o n u  
 