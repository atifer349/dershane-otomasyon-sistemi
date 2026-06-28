from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import ogrenci_router, dashboard_router
from app.routers import (
    auth_router,
    ogrenci_router,
    dashboard_router,
    ogretmen_router,
    ders_router,
    odeme_router,
    veli_router,
    devamsizlik_router,
    duyuru_router,
    profil_router
)

app = FastAPI(
    title="Dershane Öğrenci Otomasyon Sistemi API",
    description="PostgreSQL, FastAPI ve React tabanlı profesyonel dershane otomasyon sistemi.",
    version="1.0.0"
)


# React frontend ileride farklı porttan çalışacağı için CORS açıyoruz.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(ogrenci_router.router)
app.include_router(dashboard_router.router)
app.include_router(ogretmen_router.router)
app.include_router(ders_router.router)
app.include_router(odeme_router.router)
app.include_router(veli_router.router)
app.include_router(devamsizlik_router.router)
app.include_router(duyuru_router.router)
app.include_router(auth_router.router)
app.include_router(profil_router.router)
@app.get("/")
def ana_sayfa():
    return {
        "message": "Dershane Öğrenci Otomasyon Sistemi API çalışıyor.",
        "docs": "/docs"
    }