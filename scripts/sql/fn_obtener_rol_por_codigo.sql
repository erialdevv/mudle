-- Rol por su código (UUID), para uso interno de los servicios (anulación, validaciones).
-- Devuelve el id interno (nunca se expone en la API) y la cantidad de usuarios activos
-- que lo tienen asignado. No filtra por anulado: el servicio decide qué hacer.

BEGIN;

DROP FUNCTION IF EXISTS public.fn_obtener_rol_por_codigo(uuid);
CREATE FUNCTION public.fn_obtener_rol_por_codigo(p_codigo uuid)
RETURNS TABLE(
    id bigint,
    code uuid,
    name character varying,
    version integer,
    permissions jsonb,
    voided boolean,
    active_users bigint
)
LANGUAGE sql STABLE AS $function$
    SELECT r.id, r.codigo AS code, r.nombre AS name, r.version,
           r.permissions::jsonb, r.anulado AS voided,
           (SELECT COUNT(*) FROM public.sis_usuarios u
             WHERE u.rol_id = r.id AND u.anulado = FALSE) AS active_users
    FROM public.sis_roles AS r
    WHERE r.codigo = p_codigo;
$function$;

COMMIT;
