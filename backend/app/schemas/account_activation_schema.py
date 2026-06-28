from pydantic import BaseModel, EmailStr, Field, field_validator


class AccountActivationRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    password_confirm: str = Field(..., min_length=6)

    @field_validator("password_confirm")
    @classmethod
    def sifreler_eslesmeli(cls, value, info):
        password = info.data.get("password")

        if password and value != password:
            raise ValueError("Şifreler eşleşmiyor.")

        return value