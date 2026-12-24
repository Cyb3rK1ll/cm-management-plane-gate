# Management Plane Exposure Gate

**Laboratorio defensivo reproducible** · CVE-2026-123903 / VMware vCenter · diciembre de 2026

Un plano de gestión de infraestructura no debería depender exclusivamente de que su software esté parcheado. Este laboratorio convierte tres controles independientes (alcance de red, estado de parche verificado y revisión de registros) en una política repetible, sin explotar vulnerabilidades ni conectarse a infraestructura.

## Ejecutar

Requiere Python 3.10+; no hay dependencias, cuentas cloud ni infraestructura. No hay llamadas de red, costos cloud ni teardown.

```bash
python -m unittest discover -s tests -v
python audit.py examples/inventory.json --output report.json
# Exit 2: esperado, 4 de 6 registros sintéticos bloqueados.
python audit.py examples/inventory-compliant.json
# Exit 0: fixture conforme.
```

Códigos de salida: 0 conforme; 2 uno o más registros bloqueados; 3 entrada inválida. Los resultados de ejemplo no constituyen datos de campo ni una medición de prevalencia. La actualización efectiva debe contrastarse manualmente con la matriz del proveedor; el gate evalúa afirmaciones normalizadas, no detecta CVE, verifica una versión real, escanea redes ni demuestra ausencia de compromiso.

## Arquitectura

[Diagrama editable](docs/architecture.mmd) y [plantilla de controles](docs/controls.md).

```mermaid
flowchart LR
  U[Operador autorizado] --> A[Acceso de gestión con identidad y MFA]
  A --> F[Política de segmentación]
  F --> M[vCenter / plano de gestión privado]
  M --> H[Hosts y cargas gestionados]
  M --> L[Registro centralizado]
  I[Internet / red de usuarios] -. sin acceso directo .-> F
  E[Inventario normalizado offline] --> P[Gate de evidencia]
  P --> R[Reporte / pipeline]
```

 El gate offline consume únicamente un inventario autorizado y minimizado. La red de gestión se mantiene privada y separada de redes de usuario; el acceso administrativo viene por un canal controlado, y la revisión de registros es independiente. La segmentación no sustituye el parche. Adaptar mandatoriamente a flujos y requisitos del fabricante; no aplicar reglas genéricas a producción.

## Datos y configuración

- `examples/inventory.json`: seis activos inventados, cuatro bloqueados y dos conformes.
- `examples/inventory-compliant.json`: un activo sintético conforme.
- `audit.py`: evaluación de política con salida JSON y códigos utilizables en CI.
- `tests/`: pruebas offline. `.github/workflows/test.yml` es CI opcional al publicar el repo.

No insertar IPs, hostnames reales, credenciales, logs privados ni identificadores de clientes en un repo público. Trabajar con inventario real exclusivamente en entornos autorizados. No usar este gate como certificación ni sustituto de proceso de respuesta a incidentes.

## Fuentes

- Broadcom, VMSA-2026-0011: https://support.broadcom.com/web/ecx/support-content-notification/-/external/content/SecurityAdvisories/0/39626
- NHS England Digital, CC-4921 (16/12/2026): https://digital.nhs.uk/cyber-alerts/2026/cc-4921

Material original de acompañamiento de Cuaderno de campo, publicado con licencia MIT. El artículo web está todavía en revisión editorial; su enlace se incorporará cuando esté publicado. Consultar [LICENSE](LICENSE).
