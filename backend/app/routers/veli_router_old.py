from fastapi import APIRouter, Query, Depends

from app.auth.dependencies import get_current_user, require_roles
from app.schemas.veli_schema import VeliCreate, VeliUpdate
from app.services.veli_service import (
    velileri_listele_service,
    veli_ekle_service,
    veli_guncelle_service,
    veli_sil_service,
)


router = APIRouter(
    prefix="/api/veliler",
    tags=["Veliler"]
)


@router.get("/")
def velileri_listele(
    arama: str | None = Query(default=None),
    ogrenci_id: int | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    return velileri_listele_service(
        current_user=current_user,
        arama=arama,
        ogrenci_id=ogrenci_id
    )


@router.post("/")
def veli_ekle(
    veli: VeliCreate,
    current_user=Depends(require_roles("Yönetici"))
):
    return veli_ekle_service(veli)


@router.put("/{veli_id}")
def veli_guncelle(
    veli_id: int,
    veli: VeliUpdate,
    current_user=Depends(require_roles("Yönetici"))
):
    return veli_guncelle_service(
        veli_id=veli_id,
        veli=veli
    )


@router.delete("/{veli_id}")
def veli_sil(
    veli_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    return veli_sil_service(veli_id)