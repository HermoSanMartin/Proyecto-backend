# Validacion de Seguridad y Manejo de Sesiones

Este documento detalla las reglas de validacion aplicadas sobre los flujos de autenticacion y las pruebas automatizadas que las respaldan en integracion continua.

## Matriz de respuestas en endpoints de autenticacion

| Endpoint | Condicion de entrada | Codigo HTTP | Codigo de error | Comportamiento esperado |
| :--- | :--- | :---: | :--- | :--- |
| POST /api/v1/auth/refresh | Sin cookie ni refresh_token en el cuerpo | 401 | UNAUTHORIZED | Rechaza la solicitud antes de procesar el hash del token. |
| POST /api/v1/auth/refresh | refresh_token inexistente, expirado o revocado | 401 | UNAUTHORIZED | Impide la rotacion de credenciales invalidas. |
| POST /api/v1/auth/logout | Sin cookie ni refresh_token en el cuerpo | 401 | UNAUTHORIZED | Exige credenciales de sesion activas para revocar. |
| POST /api/v1/auth/logout | refresh_token ya revocado o inexistente | 200 | N/A | Operacion idempotente; limpia la cookie de sesion en el cliente. |
| GET /api/v1/auth/me | Sin encabezado Authorization o JWT adulterado | 401 / 403 | UNAUTHORIZED | Bloquea el acceso al perfil y retorna esquema RespuestaError. |

## Cobertura de pruebas agregadas

* Pruebas unitarias (tests/unit/test_auth_router_validacion.py): Verifican directamente que refrescar_sesion y cerrar_sesion lancen NoAutenticado ante solicitudes sin credenciales y que GET /api/v1/salud responda estado ok.
* Pruebas E2E de flujos (tests/e2e/test_flujos_api.py): Valida por HTTP real que /refresh y /logout sin credenciales devuelvan 401 UNAUTHORIZED.
* Pruebas E2E de borde (tests/e2e/test_seguridad_auth.py): Verifica el rechazo de tokens JWT malformados en /me, el rechazo de refresh tokens inexistentes en /refresh y la idempotencia de /logout.
