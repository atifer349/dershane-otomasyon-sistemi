from fastapi import APIRouter, Query, Depends

from app.auth.dependencies import get_current_user, require_roles
from app.schemas.ogretmen_schema import OgretmenCreate, OgretmenUpdate
from app.services.ogretmen_service import (
    ogretmenleri_listele_service,
    ogretmen_ekle_service,
    ogretmen_guncelle_service,
    ogretmen_sil_service,
)


router = APIRouter(
    prefix="/api/ogretmenler",
    tags=["Öğretmenler"]
)


@router.get("/")
def ogretmenleri_listele(
    arama: str | None = Query(default=None),
    brans: str | None = Query(default=None),
    durum: str | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    return ogretmenleri_listele_service(
        current_user=current_user,
        arama=arama,
        brans=brans,
        durum=durum
    )


@router.post("/")
def ogretmen_ekle(
    ogretmen: OgretmenCreate,
    current_user=Depends(require_roles("Yönetici"))
):
    return ogretmen_ekle_service(ogretmen)


@router.put("/{ogretmen_id}")
def ogretmen_guncelle(
    ogretmen_id: int,
    ogretmen: OgretmenUpdate,
    current_user=Depends(require_roles("Yönetici"))
):
    return ogretmen_guncelle_service(
        ogretmen_id=ogretmen_id,
        ogretmen=ogretmen
    )


@router.delete("/{ogretmen_id}")
def ogretmen_sil(
    ogretmen_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    return ogretmen_sil_service(ogretmen_id)