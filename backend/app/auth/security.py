from datetime import datetime, timedelta
import os

from dotenv import load_dotenv
from jose import jwt
from passlib.context import CryptContext


# .env dosyasındaki ayarları yükler
load_dotenv()


# JWT güvenlik ayarları
# Bu değerleri backend/.env dosyasından alıyoruz.
SECRET_KEY = os.getenv("SECRET_KEY", "change_this_secret_key")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480")
)


# Şifre hashleme ayarı
# bcrypt gerçek projelerde yaygın kullanılan güvenli hash algoritmalarından biridir.
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password: str) -> str:
    """
    Düz metin şifreyi güvenli hash formatına çevirir.

    Örnek:
        admin123

    Veritabanına şu şekilde karışık bir hash olarak kaydedilir:
        $2b$12$...

    Profesyonel sistemlerde şifreler veritabanında düz metin tutulmaz.
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Kullanıcının girdiği şifre ile veritabanındaki hashlenmiş şifreyi karşılaştırır.

    Final profesyonel yapıda sadece hash kontrolü yapılır.
    Bu yüzden veritabanındaki tüm kullanıcı şifreleri hashlenmiş olmalıdır.
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    """
    Kullanıcı başarılı giriş yaptıktan sonra JWT access token üretir.

    Token içine genelde şu bilgiler koyulur:
        kullanici_id
        email
        rol

    Ayrıca token için son geçerlilik zamanı eklenir.
    """
    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({
        "exp": expire
    })

    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt