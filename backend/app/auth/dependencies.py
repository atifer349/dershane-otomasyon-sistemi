from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.auth.security import SECRET_KEY, ALGORITHM
from app.database import get_connection


security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Request header içindeki JWT token'ı okur.
    Token geçerliyse giriş yapan kullanıcıyı veritabanından getirir.
    """

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        kullanici_id = payload.get("kullanici_id")

        if kullanici_id is None:
            raise HTTPException(
                status_code=401,
                detail="Geçersiz token."
            )

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Token doğrulanamadı."
        )

    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                k.kullanici_id,
                k.email,
                k.aktif_mi,
                r.rol_id,
                r.rol_adi
            FROM sistem.kullanici k
            INNER JOIN sistem.rol r
                ON k.rol_id = r.rol_id
            WHERE k.kullanici_id = %s;
        """, (kullanici_id,))

        user = cur.fetchone()
        cur.close()

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Kullanıcı bulunamadı."
            )

        if not user["aktif_mi"]:
            raise HTTPException(
                status_code=403,
                detail="Kullanıcı pasif durumda."
            )

        return user

    finally:
        if conn:
            conn.close()


def require_roles(*allowed_roles):
    """
    Belirli rollere izin vermek için kullanılır.

    Örnek:
        Depends(require_roles("Yönetici"))
        Depends(require_roles("Yönetici", "Öğretmen"))
    """

    def role_checker(current_user=Depends(get_current_user)):
        if current_user["rol_adi"] not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Bu işlem için yetkiniz yok."
            )

        return current_user

    return role_checker