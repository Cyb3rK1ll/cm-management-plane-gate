# Control de diseño (plantilla, no una configuración desplegable de VMware)

| Control | Política de referencia | Evidencia para revisión |
| --- | --- | --- |
| Segmentación | Sin rutas directas desde Internet ni red de usuarios hacia el plano de gestión; allowlist por identidad y flujos necesarios | Revisión de reglas y rutas; prueba de que se llega desde los segmentos autorizados y no desde los demás |
| Identidad | Acceso administrativo mediante canal dedicado y MFA cuando esté soportado | Política y revisión de grupos de administración |
| Parche | Estado contrastado contra el último aviso de Broadcom, no solo contra VMSA-2026-0011; producto y build exactos | Registro de cambio, versión efectiva y fuente |
| Registros | Revisión del período de exposición; centralización y retención según política | Registro de revisión y derivación a IR si corresponde |
| Recuperación | Backups y recuperación validados, control de credenciales y dependencias | Evidencia de restauración aprobada |

Este laboratorio no configura firewalls, no realiza peticiones y no escanea redes. Se usa una configuración de inventario JSON explícita como entrada del gate; el operador debe contrastar los estados con su entorno. No basta con escribir "verified_fixed" para demostrar que un activo es seguro.
