from fastapi import APIRouter, Query, Depends

from app.auth.dependencies import get_current_user, require_roles
from app.schemas.ogrenci_schema import OgrenciCreate, OgrenciUpdate
from app.services.ogrenci_service import (
    ogrencileri_listele_service,
    ogrenci_ekle_service,
    ogrenci_guncelle_service,
    ogrenci_sil_service,
)


router = APIRouter(
    prefix="/api/ogrenciler",
    tags=["Öğrenciler"]
)


@router.get("/")
def ogrencileri_listele(
    arama: str | None = Query(default=None),
    durum: str | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    return ogrencileri_listele_service(
        current_user=current_user,
        arama=arama,
        durum=durum
    )


@router.post("/")
def ogrenci_ekle(
    ogrenci: OgrenciCreate,
    current_user=Depends(require_roles("Yönetici"))
):
    return ogrenci_ekle_service(ogrenci)


@router.put("/{ogrenci_id}")
def ogrenci_guncelle(
    ogrenci_id: int,
    ogrenci: OgrenciUpdate,
    current_user=Depends(require_roles("Yönetici"))
):
    return ogrenci_guncelle_service(
        ogrenci_id=ogrenci_id,
        ogrenci=ogrenci
    )


@router.delete("/{ogrenci_id}")
def ogrenci_sil(
    ogrenci_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    return ogrenci_sil_service(ogrenci_id)