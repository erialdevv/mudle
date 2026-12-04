from repositories.general.util import execute_sp, execute_function, execute_query
import uuid

async def repo_insert_roles(conn,**data):
    return await execute_sp(
        "sp_insertar_rol",
        "Rol creado exitosamente",
        conn,
        **data
    )

async def repo_get_roles_me(conn,**data):
    return await execute_function(
        "fn_obtener_rol_por_id",
        "Rol encontrado correctamente",
        conn,
        **data
    )

async def repo_get_all_roles(conn,**data):
    return await execute_function(
        "fn_obtener_roles",
        "Roles cargados correctamente",
        conn,
        all_rows=True,
        **data
    )

async def repo_get_roles_user(conn,**data):
    return await execute_function(
        "fn_obtener_rol_por_codigo_usuario",
        "Rol encontrado correctamente",
        conn,
        **data
    )

async def repo_get_role_by_code(conn,**data):
    return await execute_function(
        "fn_obtener_rol_por_codigo",
        "Rol encontrado correctamente",
        conn,
        **data
    )

async def repo_canceled_roles(conn,**data):
    return await execute_function(
        "fn_anular_rol",
        "Rol anulado correctamente",
        conn,
        **data
    )
    
async def repo_update_roles(conn,**data):
    return await execute_function(
        "fn_actualizar_rol",
        "Rol actualizado correctamente",
        conn,
        **data
    )
    
async def repo_get_permissions_by_code(conn, role_code: uuid.UUID) -> dict | None:
    return await execute_query(
        """
        SELECT
            r.permissions::jsonb AS mask_bits,
            r.anulado AS voided
        FROM sis_roles AS r
        WHERE r.codigo = :role_code
          AND r.anulado = FALSE
        """,
        conn,
        role_code=role_code,
    )
