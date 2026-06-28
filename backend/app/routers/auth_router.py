from pydantic import BaseModel, EmailStr
from fastapi import APIRouter, HTTPException
from app.auth.dependencies import get_current_user
from fastapi import Depends
from app.database import get_connection
from app.auth.security import verify_password, create_access_token
from app.schemas.account_activation_schema import AccountActivationRequest
from app.services.account_activation_service import hesabi_aktiflestir_service


router = APIRouter(
    prefix="/api/auth",
    tags=["Auth"]
)


class LoginRequest(BaseModel):
    email: EmailStr
    sifre: str


@router.post("/login")
def login(login_data: LoginRequest):
    """
    Kullanıcı email ve şifre ile giriş yapar.
    Başarılı olursa JWT token ve kullanıcı bilgisi döner.
    """

    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                k.kullanici_id,
                k.email,
                k.sifre,
                k.aktif_mi,
                r.rol_id,
                r.rol_adi
            FROM sistem.kullanici k
            INNER JOIN sistem.rol r
                ON k.rol_id = r.rol_id
            WHERE k.email = %s;
        """, (login_data.email,))

        kullanici = cur.fetchone()

        if not kullanici:
            cur.close()
            raise HTTPException(
                status_code=401,
                detail="Email veya şifre hatalı."
            )

        if not kullanici["aktif_mi"]:
            cur.close()
            raise HTTPException(
                status_code=403,
                detail="Bu kullanıcı pasif durumda."
            )

        sifre_dogru_mu = verify_password(
            login_data.sifre,
            kullanici["sifre"]
        )

        if not sifre_dogru_mu:
            cur.close()
            raise HTTPException(
                status_code=401,
                detail="Email veya şifre hatalı."
            )

        profil = None

        if kullanici["rol_adi"] == "Öğrenci":
            cur.execute("""
                SELECT
                    ogrenci_id,
                    ogrenci_no,
                    ad,
                    soyad
                FROM kisi.ogrenci
                WHERE kullanici_id = %s;
            """, (kullanici["kullanici_id"],))

            profil = cur.fetchone()

        elif kullanici["rol_adi"] == "Öğretmen":
            cur.execute("""
                SELECT
                    ogretmen_id,
                    ad,
                    soyad,
                    brans
                FROM kisi.ogretmen
                WHERE kullanici_id = %s;
            """, (kullanici["kullanici_id"],))

            profil = cur.fetchone()

        elif kullanici["rol_adi"] == "Veli":
            cur.execute("""
                SELECT
                    veli_id,
                    ad,
                    soyad,
                    telefon
                FROM kisi.veli
                WHERE kullanici_id = %s;
            """, (kullanici["kullanici_id"],))

            profil = cur.fetchone()

        elif kullanici["rol_adi"] == "Yönetici":
            cur.execute("""
                SELECT
                    yonetici_id,
                    ad,
                    soyad,
                    gorev
                FROM kisi.yonetici
                WHERE kullanici_id = %s;
            """, (kullanici["kullanici_id"],))

            profil = cur.fetchone()

        cur.close()

        token_data = {
            "kullanici_id": kullanici["kullanici_id"],
            "email": kullanici["email"],
            "rol": kullanici["rol_adi"]
        }

        access_token = create_access_token(token_data)

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "kullanici_id": kullanici["kullanici_id"],
                "email": kullanici["email"],
                "rol": kullanici["rol_adi"],
                "profil": profil
            }
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Giriş yapılırken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()

@router.get("/me")
def get_me(current_user=Depends(get_current_user)):
    """
    Token'a göre giriş yapan kullanıcının güncel bilgilerini döndürür.
    Frontend sayfa yenilendiğinde kullanıcı bilgisini güvenli şekilde tekrar alır.
    """

    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        kullanici_id = current_user["kullanici_id"]
        rol = current_user["rol_adi"]

        profil = None

        if rol == "Öğrenci":
            cur.execute("""
                SELECT
                    ogrenci_id,
                    ogrenci_no,
                    ad,
                    soyad,
                    tc_no,
                    telefon,
                    email,
                    kayit_tarihi,
                    durum
                FROM kisi.ogrenci
                WHERE kullanici_id = %s;
            """, (kullanici_id,))

            profil = cur.fetchone()

        elif rol == "Öğretmen":
            cur.execute("""
                SELECT
                    ogretmen_id,
                    ad,
                    soyad,
                    tc_no,
                    telefon,
                    email,
                    brans,
                    ise_baslama_tarihi,
                    durum
                FROM kisi.ogretmen
                WHERE kullanici_id = %s;
            """, (kullanici_id,))

            profil = cur.fetchone()

        elif rol == "Veli":
            cur.execute("""
                SELECT
                    veli_id,
                    ad,
                    soyad,
                    tc_no,
                    telefon,
                    email,
                    adres
                FROM kisi.veli
                WHERE kullanici_id = %s;
            """, (kullanici_id,))

            profil = cur.fetchone()

        elif rol == "Yönetici":
            cur.execute("""
                SELECT
                    yonetici_id,
                    ad,
                    soyad,
                    gorev
                FROM kisi.yonetici
                WHERE kullanici_id = %s;
            """, (kullanici_id,))

            profil = cur.fetchone()

        cur.close()

        return {
            "kullanici_id": current_user["kullanici_id"],
            "email": current_user["email"],
            "rol": current_user["rol_adi"],
            "profil": profil
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Kullanıcı bilgisi alınırken hata oluştu: {str(e)}"
        )

    finally:
        if conn:
            conn.close()

@router.post("/activate-account")
def hesabi_aktiflestir(payload: AccountActivationRequest):
    return hesabi_aktiflestir_service(payload)