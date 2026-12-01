-- Anulación atómica de un rol por su código (UUID). Reemplaza a sp_anular_rol.
-- Una sola sentencia: solo anula si el rol existe, no está anulado y no tiene usuarios activos.
-- Devuelve el id interno del rol anulado (para invalidar la caché) o 0 filas si no se anuló;
-- en ese caso el servicio consulta fn_obtener_rol_por_codigo para decidir 404 o 409.

BEGIN;

DROP PROCEDURE IF EXISTS public.sp_anular_rol(bigint, uuid);

DROP FUNCTION IF EXISTS public.fn_anular_rol(uuid, uuid);
CREATE FUNCTION public.fn_anular_rol(p_codigo uuid, p_editado_por uuid)
RETURNS TABLE(id bigint)
LANGUAGE sql AS $function$
    UPDATE public.sis_roles AS r
    SET anulado = TRUE,
        editado_por = p_editado_por,
        fecha_editado = NOW()
    WHERE r.codigo = p_codigo
      AND r.anulado = FALSE
      AND NOT EXISTS (
          SELECT 1 FROM public.sis_usuarios u
          WHERE u.rol_id = r.id AND u.anulado = FALSE
      )
    RETURNING r.id;
$function$;

COMMIT;
