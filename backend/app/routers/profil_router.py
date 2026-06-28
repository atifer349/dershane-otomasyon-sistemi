from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user
from app.services.profil_service import profil_getir_service


router = APIRouter(
    prefix="/api/profil",
    tags=["Profil"]
)


@router.get("/me")
def profilimi_getir(
    current_user=Depends(get_current_user)
):
    return profil_getir_service(current_user)
