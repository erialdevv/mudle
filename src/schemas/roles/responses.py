from core.permissions.bitmask_engine import SystemModules
from schemas.general.responses import BaseResponse,DataResponse,PaginatedResponse
import uuid
from typing import Annotated
from pydantic import BaseModel, EmailStr, StringConstraints, Field,field_validator

NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]

def _validate_permissions(perm: dict[SystemModules, int]) -> dict[SystemModules, int]:
    for module, bitmask in perm.items():
        if module not in SystemModules or bitmask < 0:
            raise ValueError(
                f"Módulo o bitmask inválido ('{module}': {bitmask}). Módulos permitidos: {', '.join(SystemModules)} (valores >= 0)."
            )
    return perm


class RoleRequest(BaseModel):
    p_nombre: str
    p_version: int = 1
    p_permissions: dict[SystemModules, int] = Field(
        ...,
        description="Diccionario cuya clave representa el modulo y el valor la mascara de bits",
        examples=[
            {
                "auth": 1,
                "users": 15,
            }
        ],
    )

    @field_validator("p_permissions")
    @classmethod
    def validate(cls, perm: dict[SystemModules, int]) -> dict[SystemModules, int]:
        return _validate_permissions(perm)

class RoleReadDetail(BaseModel):
    code:uuid.UUID=Field(...,description="Codigo del rol consultado", examples=["550e8400-e29b-41d4-a716-446655440000"])
    name:str=Field(..., description="Nombre del rol consultado", examples=["rol ejemplo"])
    version:int=Field(..., description="Version del rol", examples=["1"])
    permissions: dict[SystemModules, int] = Field(
            ...,
            description="Diccionario cuya clave representa el modulo y el valor la mascara de bits",
            examples=[
                {
                    "auth": 1,
                    "users": 15,
                }
            ],
    )
    voided:bool
    
class RoleReadResponse(DataResponse[RoleReadDetail]):
    """Respuesta de lectura de un rol."""


class RoleListResponse(PaginatedResponse[RoleReadDetail]):
    """Respuesta de listado paginado de roles."""
    
class RoleUpdateRequest(BaseModel):
    p_nombre: NonEmptyStr | None = Field(
        default=None,
        description="Nuevo nombre del rol"
    )
    p_permissions: dict[SystemModules, int] | None = Field(
        default=None,
        description="Diccionario cuya clave representa el modulo y el valor la mascara de bits",
        examples=[
            {
                "auth": 1,
                "users": 15,
            }
        ],
    )

    @field_validator("p_permissions")
    @classmethod
    def validate(cls, perm: dict[SystemModules, int] | None) -> dict[SystemModules, int] | None:
        return None if perm is None else _validate_permissions(perm)


class RoleUpdateResponse(BaseResponse):
    msg: str = Field(..., examples=["Rol actualizado exitosamente"])