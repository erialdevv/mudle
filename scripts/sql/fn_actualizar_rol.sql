-- Actualización atómica de un rol por su código (UUID). Parámetros opcionales: solo se
-- modifica lo que se envíe (NULL = sin cambio).
-- Los permisos se FUSIONAN con los actuales (jsonb ||): se agregan o modifican los módulos
-- enviados y los demás se conservan. La fusión ocurre en la misma sentencia, así que dos
-- ediciones simultáneas no se pisan. (Con este diseño no se puede quitar un módulo del rol.)
-- Solo actúa si el rol existe, no está anulado y hay al menos un cambio real.
-- Si cambian los permisos, `version` sube +1: así los tokens emitidos con la versión
-- anterior se rechazan ("Los permisos de tu rol cambiaron; renueva la sesión.").
-- Devuelve el id interno (para invalidar la caché) o 0 filas si no se actualizó; en ese caso
-- el servicio consulta fn_obtener_rol_por_codigo para decidir 404 / 409 / 400 (sin cambios).
-- Un nombre duplicado lanza 23505, que la API ya traduce a 409.

BEGIN;

DROP FUNCTION IF EXISTS public.fn_actualizar_rol(uuid, uuid, character varying, jsonb);
CREATE FUNCTION public.fn_actualizar_rol(
    p_codigo uuid,
    p_editado_por uuid,
    p_nombre character varying DEFAULT NULL,
    p_permissions jsonb DEFAULT NULL
)
RETURNS TABLE(id bigint)
LANGUAGE sql AS $function$
    UPDATE public.sis_roles AS r
    SET nombre        = COALESCE(p_nombre, r.nombre),
        permissions   = (r.permissions::jsonb || COALESCE(p_permissions, '{}'::jsonb))::json,
        version       = CASE WHEN (r.permissions::jsonb || COALESCE(p_permissions, '{}'::jsonb))
                                  IS DISTINCT FROM r.permissions::jsonb
                             THEN r.version + 1 ELSE r.version END,
        editado_por   = p_editado_por,
        fecha_editado = NOW()
    WHERE r.codigo = p_codigo
      AND r.anulado = FALSE
      AND (   (p_nombre IS NOT NULL AND p_nombre IS DISTINCT FROM r.nombre)
           OR (r.permissions::jsonb || COALESCE(p_permissions, '{}'::jsonb))
                  IS DISTINCT FROM r.permissions::jsonb)
    RETURNING r.id;
$function$;

COMMIT;
