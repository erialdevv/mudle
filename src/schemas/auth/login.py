from pydantic import BaseModel, EmailStr, Field, TypeAdapter, ValidationError, field_validator
from schemas.general.responses import DataResponse, BaseResponse

import re
from core.security.password import validate_pattern

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    
    @field_validator("email", mode="before")
    @classmethod
    def validate_email(cls,v: object) -> object:
        if isinstance(v, str):
            if not v or not v.strip():
                raise ValueError("No se ingresó el correo electrónico")
            
            return v.strip().lower()
        else:
            raise ValueError("El formato del correo electrónico no es válido")
            

    @field_validator("password")
    @classmethod
    def validate_password(v: str) -> str:
        if not v or not v.strip():
            raise ValueError("No se ingresó la contraseña")
            
        return v

class LoginDetail(BaseModel):
    access_token: str = Field(..., description="JWT de acceso")
    token_type: str = Field(default="bearer", examples=["bearer"])

class LoginResponse(DataResponse[LoginDetail]):
    """Respuesta del login. El refresh token viaja en la cookie HttpOnly `refresh_token`."""

class RefreshDetail(BaseModel):
    access_token: str = Field(..., description="Nuevo JWT de acceso")
    token_type: str = Field(default="bearer", examples=["bearer"])

class RefreshResponse(DataResponse[RefreshDetail]):
    """Respuesta de renovación del access token."""

class ForgotPasswordRequest(BaseModel):
    email: EmailStr
    @field_validator("email")
    @classmethod
    def validate_email(v: str) -> str:
            if not v or not v.strip():
                raise ValueError("No se ingresó el correo electrónico")
            try:
                return email_adapter.validate_python(v.strip())
            except ValidationError:
                raise ValueError("El formato del correo electrónico no es válido")
    
class ForgotPasswordResponse(BaseResponse):
    """Respuesta de peticion para recuperacion de contrasena"""
    
class ResetPasswordRequest(BaseModel):
    token_cryp: str = Field(..., description="Token cryptografico para recuperacion de contrasena")
    new_password:str
    
    @field_validator("password")
    @classmethod
    def validate_password(v: str) -> str:
        if not v or not v.strip():
            raise ValueError("No se ingresó la contraseña")
        
        if not validate_pattern(v):
            raise ValueError(
                "La contraseña debe tener entre 8 y 128 caracteres e incluir al menos una letra mayúscula, "
                "una minúscula, un número y un carácter especial (!@#$%^&*()-_=+[]{}|;:,.<>?)."
            )
            
        return v