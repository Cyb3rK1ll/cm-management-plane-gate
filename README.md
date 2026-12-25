# Management Plane Exposure Gate

**Laboratorio defensivo reproducible** · CVE-2026-123903 / VMware vCenter · diciembre de 2026

Un plano de gestión de infraestructura no debería depender exclusivamente de que su software esté parcheado. Este laboratorio convierte tres controles independientes (alcance de red, estado de parche verificado y revisión de registros) en una política repetible, sin explotar vulnerabilidades ni conectarse a infraestructura.

Acompaña al artículo [Cuando el plano de gestión se convierte en el problema](https://www.claumagagnotti.com/articulos/vcenter-plano-de-gestion/).

## Ejecutar

Requiere Python 3.10+; no hay dependencias, cuentas cloud ni infraestructura. No hay llamadas de red, costos cloud ni teardown.

```bash
git clone https://github.com/Cyb3rK1ll/cm-management-plane-gate.git
cd cm-management-plane-gate
python3 -m unittest discover -s tests -v
python3 audit.py examples/inventory.json --output report.json
# Código de salida 10: 4 de 6 registros sintéticos bloqueados.
python3 audit.py examples/inventory-compliant.json
# Código de salida 0: todos conformes.
```

| Código | Significado |
| --- | --- |
| 0 | Todos los registros están conformes |
| 10 | Uno o más registros bloqueados |
| 3 | Entrada inválida, comando mal escrito o reporte que no se pudo escribir |
| Otro | El programa no llegó a evaluar. No tomarlo como resultado |

Los resultados de ejemplo no constituyen datos de campo ni una medición de prevalencia. La actualización efectiva debe contrastarse manualmente con la matriz del proveedor; el gate evalúa afirmaciones normalizadas, no detecta CVE, verifica una versión real, escanea redes ni demuestra ausencia de compromiso.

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

El gate offline consume únicamente un inventario autorizado y minimizado. La red de gestión se mantiene privada y separada de redes de usuario; el acceso administrativo viene por un canal controlado, y la revisión de registros es independiente. La segmentación no sustituye el parche. Hay que adaptarla a los flujos y requisitos del fabricante; no aplicar estas reglas genéricas en producción.

## Datos y configuración

- `examples/inventory.json`: seis activos inventados, cuatro bloqueados y dos conformes.
- `examples/inventory-compliant.json`: un activo sintético conforme.
- `audit.py`: evaluación de política con salida JSON y códigos utilizables en CI.
- `tests/`: pruebas offline. `.github/workflows/test.yml` corre las mismas pruebas en cada push y pull request.

No insertar IPs, hostnames reales, credenciales, logs privados ni identificadores de clientes en un repo público. Trabajar con inventario real exclusivamente en entornos autorizados. No usar este gate como certificación ni sustituto de proceso de respuesta a incidentes.

## Fuentes

- Broadcom, VMSA-2026-0011: https://support.broadcom.com/web/ecx/support-content-notification/-/external/content/SecurityAdvisories/0/39626
- Broadcom, VMSA-2026-0012 (17/12/2026), con versiones de vCenter posteriores: https://support.broadcom.com/web/ecx/support-content-notification/-/external/content/SecurityAdvisories/0/39937
- CISA, incorporación a KEV (15/12/2026): https://www.cisa.gov/news-events/alerts/2026/12/15/cisa-adds-two-known-exploited-vulnerabilities-catalog
- Cal-CSIC, CAL-CSIC-202612-A-015 (16/12/2026): https://www.caloes.ca.gov/wp-content/uploads/CSIC_Cyber_Advisory_Authentication-Bypass-Vulnerability-in-Broadcom-VMware-vCenter-Server.pdf

Licencia MIT: ver [LICENSE](LICENSE).
