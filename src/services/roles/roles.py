from models.roles.role import Role
import re
import json
import uuid
from core.general.errors import BadRequestError, ConflictError, FieldValidationError, NotFoundError
from core.general.pagination import build_page
from repositories.roles.roles import (
    repo_insert_roles, 
    repo_get_roles_me, 
    repo_get_all_roles, 
    repo_get_roles,
    repo_get_role_by_code,
    repo_canceled_roles,
    repo_update_roles,
    repo_get_permissions_by_code
)
from db.redis_client import redis_client
from core.permissions.permission_cache import invalidate_role

_FIELD_MAP = {
    "NAME": "p_nombre",
    "VERSION": "p_version",
}


def _build_role(**kwargs) -> Role:
    """Construye el modelo de dominio. Sus ValueError se traducen a errores de la app:
    `[EMAIL]: ...` -> 422 con el campo; cualquier otro ValueError -> 400."""
    try:
        return Role(**kwargs)
    except ValueError as val_error:
        message = str(val_error)
        match = re.match(r"^\[(\w+)\]:\s*(.*)$", message)
        if match and match.group(1) in _FIELD_MAP:
            raise FieldValidationError(match.group(2), field=_FIELD_MAP[match.group(1)]) from val_error
        raise BadRequestError(message) from val_error

async def service_save_roles(
    conn,
    **data
):
    domain_role=_build_role(
        created_by=data.get("created_by"),
        pcid=data.get("pcid"),
        name=data["p_nombre"],
        version=data["p_version"],
        permissions=data["p_permissions"]
    )
    
    sp_parameters:dict={
        "p_nombre":domain_role.name,
        "p_version":domain_role.version,
        "p_permissions":domain_role.permissions,
        "p_created_by":domain_role.created_by,
        "p_pcid":domain_role.pcid
    }
    
    return await repo_insert_roles(conn,**sp_parameters)
    
async def service_get_roles_me(conn,role_id:int):
    
    sp_parameters:dict={
        "p_rol_id":role_id
    }
    
    result:dict=await repo_get_roles_me(conn, **sp_parameters)
    data:dict|None=result["data"]

    if data is None:
        raise NotFoundError(f"El rol del usuario no existe.")
    
    return{
        "msg":result["msg"],
        "detail":data
    }
        
async def service_get_all_roles(conn, page: int, limit: int, search: str | None, only_active: bool):
    sp_parameters: dict = {
        "p_limit": limit,
        "p_offset": (page - 1) * limit,
        "p_search": search,
        "p_only_active": only_active,
    }

    result: dict = await repo_get_all_roles(conn, **sp_parameters)
    items, pagination = build_page(result["data"], page, limit)

    return {"msg": result["msg"], "detail": items, "pagination": pagination}

async def service_get_roles(conn, user_code:uuid.UUID):
    
    sp_parameters:dict={
        "user_code":user_code
    }
    
    result:dict=await repo_get_roles(conn,**sp_parameters)
    data:dict|None=result["data"]

    if data is None:
        raise NotFoundError(f"El rol del usuario no existe.")
    
    return{
        "msg":result["msg"],
        "detail":data
    }

async def service_canceled_roles(conn, role_code: uuid.UUID, edited_by: str):
    
    sp_parameters:dict={
        "p_codigo":role_code,
        "p_editado_por":edited_by
    }

    result: dict = await repo_canceled_roles(conn,**sp_parameters)

    if result["data"] is None:
        role: dict | None = (await repo_get_role_by_code(conn, p_codigo=role_code))["data"]

        if role is None:
            raise NotFoundError("El rol solicitado no existe.")
        if role["voided"]:
            raise ConflictError("El rol ya se encuentra anulado.")
        raise ConflictError("No se puede anular el rol porque tiene usuarios activos asignados.")

    await invalidate_role(redis_client, result["data"]["id"])

    return {"msg": result["msg"]}

async def service_update_roles(conn, **data):

    role = _build_role(
        code=data.get("p_codigo"),
        pcid=data.get("pcid"),
        edited_by=data.get("p_editado_por"),
        name=data.get("p_nombre"),
        permissions=data.get("p_permissions")
    )

    role_masks_db: dict | None = (await repo_get_permissions_by_code(conn,role_code=role.code))["mask_bits"]
    if role_masks_db is None:
        raise NotFoundError("El rol no tiene permisos una mascara de permisos asignada.")
    
    new_role_mask:dict=role_masks_db|role.permissions
    
    sp_parameters: dict = {
        "p_codigo": role.code,
        "p_editado_por": role.edited_by,
        "p_nombre": role.name,
        "p_permissions":new_role_mask
    }
    
    result: dict = await repo_update_roles(conn, **sp_parameters)

    if result["data"] is None:

        role_db: dict | None = (await repo_get_role_by_code(conn, p_codigo=role.code))["data"]

        if role_db is None:
            raise NotFoundError("El rol solicitado no existe.")
        if role_db["voided"]:
            raise ConflictError("El rol se encuentra anulado y no puede modificarse.")
        raise BadRequestError("No se realizaron cambios porque los datos enviados son iguales a los actuales.")


    await invalidate_role(redis_client, result["data"]["id"])

    return {"msg": result["msg"]}

