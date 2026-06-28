from fastapi import APIRouter, Query, Depends

from app.auth.dependencies import get_current_user, require_roles
from app.schemas.odeme_schema import OdemeCreate, OdemeUpdate
from app.services.odeme_service import (
    odemeleri_listele_service,
    odeme_ekle_service,
    odeme_guncelle_service,
    odeme_sil_service,
)


router = APIRouter(
    prefix="/api/odemeler",
    tags=["Ödemeler"]
)


@router.get("/")
def odemeleri_listele(
    arama: str | None = Query(default=None),
    durum: str | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    return odemeleri_listele_service(
        current_user=current_user,
        arama=arama,
        durum=durum,
    )


@router.post("/")
def odeme_ekle(
    odeme: OdemeCreate,
    current_user=Depends(require_roles("Yönetici"))
):
    return odeme_ekle_service(odeme)


@router.put("/{odeme_id}")
def odeme_guncelle(
    odeme_id: int,
    odeme: OdemeUpdate,
    current_user=Depends(require_roles("Yönetici"))
):
    return odeme_guncelle_service(
        odeme_id=odeme_id,
        odeme=odeme
    )


@router.delete("/{odeme_id}")
def odeme_sil(
    odeme_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    return odeme_sil_service(odeme_id)