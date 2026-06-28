from fastapi import APIRouter, Query, Depends

from app.auth.dependencies import get_current_user, require_roles
from app.schemas.ders_schema import DersCreate, DersUpdate
from app.services.ders_service import (
    dersleri_listele_service,
    ders_ekle_service,
    ders_guncelle_service,
    ders_sil_service,
)


router = APIRouter(
    prefix="/api/dersler",
    tags=["Dersler"]
)


@router.get("/")
def dersleri_listele(
    arama: str | None = Query(default=None),
    aktif_mi: bool | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    return dersleri_listele_service(
        current_user=current_user,
        arama=arama,
        aktif_mi=aktif_mi
    )


@router.post("/")
def ders_ekle(
    ders: DersCreate,
    current_user=Depends(require_roles("Yönetici"))
):
    return ders_ekle_service(ders)


@router.put("/{ders_id}")
def ders_guncelle(
    ders_id: int,
    ders: DersUpdate,
    current_user=Depends(require_roles("Yönetici"))
):
    return ders_guncelle_service(
        ders_id=ders_id,
        ders=ders
    )


@router.delete("/{ders_id}")
def ders_sil(
    ders_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    return ders_sil_service(ders_id)