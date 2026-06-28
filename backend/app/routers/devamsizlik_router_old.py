from datetime import date

from fastapi import APIRouter, Query, Depends

from app.auth.dependencies import get_current_user, require_roles
from app.schemas.devamsizlik_schema import DevamsizlikCreate, DevamsizlikUpdate
from app.services.devamsizlik_service import (
    devamsizliklari_listele_service,
    devamsizlik_ekle_service,
    devamsizlik_guncelle_service,
    devamsizlik_sil_service,
)


router = APIRouter(
    prefix="/api/devamsizliklar",
    tags=["Devamsızlıklar"]
)


@router.get("/")
def devamsizliklari_listele(
    arama: str | None = Query(default=None),
    durum: str | None = Query(default=None),
    tarih: date | None = Query(default=None),
    current_user=Depends(get_current_user)
):
    return devamsizliklari_listele_service(
        current_user=current_user,
        arama=arama,
        durum=durum,
        tarih=tarih
    )


@router.post("/")
def devamsizlik_ekle(
    devamsizlik: DevamsizlikCreate,
    current_user=Depends(require_roles("Yönetici", "Öğretmen"))
):
    return devamsizlik_ekle_service(
        devamsizlik=devamsizlik,
        current_user=current_user
    )


@router.put("/{devamsizlik_id}")
def devamsizlik_guncelle(
    devamsizlik_id: int,
    devamsizlik: DevamsizlikUpdate,
    current_user=Depends(require_roles("Yönetici", "Öğretmen"))
):
    return devamsizlik_guncelle_service(
        devamsizlik_id=devamsizlik_id,
        devamsizlik=devamsizlik,
        current_user=current_user
    )


@router.delete("/{devamsizlik_id}")
def devamsizlik_sil(
    devamsizlik_id: int,
    current_user=Depends(require_roles("Yönetici"))
):
    return devamsizlik_sil_service(devamsizlik_id)