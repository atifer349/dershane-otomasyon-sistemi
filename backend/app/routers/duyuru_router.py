from fastapi import APIRouter, Query, Depends

from app.auth.dependencies import get_current_user, require_roles
from app.schemas.duyuru_schema import DuyuruCreate, DuyuruUpdate
from app.services.duyuru_service import (
    duyurulari_listele_service,
    duyuru_detay_service,
    duyuru_ekle_service,
    duyuru_guncelle_service,
    duyuru_sil_service
)


router = APIRouter(
    prefix="/api/duyurular",
    tags=["Duyurular"]
)


@router.get("/")
def duyurulari_listele(
    arama: str | None = Query(default=None),
    aktif_mi: bool | None = Query(default=None),
    hedef_rol_id: int | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    return duyurulari_listele_service(
        current_user=current_user,
        arama=arama,
        aktif_mi=aktif_mi,
        hedef_rol_id=hedef_rol_id
    )


@router.get("/{duyuru_id}")
def duyuru_detay(
    duyuru_id: int,
    current_user=Depends(get_current_user)
):
    return duyuru_detay_service(
        duyuru_id=duyuru_id,
        current_user=current_user
    )


@router.post("/")
def duyuru_ekle(
    duyuru: DuyuruCreate,
    current_user=Depends(require_roles("Yönetici"))
):
    return duyuru_ekle_service(duyuru)


@router.put("/{duyuru_id}")
def duyuru_guncelle(
    duyuru_id: int,
    duyuru: DuyuruUpdate,
    current_user=Depends(require_roles("Yönetici"))
):
    return duyuru_guncelle_service(
        duyuru_id=duyuru_id,
        duyuru=duyuru
    )


@router.delete("/{duyuru_id}")
def duyuru_sil(
    duyuru_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    return duyuru_sil_service(duyuru_id)