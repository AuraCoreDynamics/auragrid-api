# `auragrid-api`

Canonical JSON Schema (Draft-07) contracts, OpenAPI 3.1 specifications, wire protocol documentation, and golden test vectors shared across the AuraCore ecosystem:
- **AuraGrid** (.NET 10) — Production federated grid runtime executing MAS, managing runtimes, cell health, SWIM membership, volunteering, leases, and governance.
- **auragrid-py** (`auragrid`) — Python SDK for MAS-to-cell IPC (`GridContext`) and external AuraGrid telemetry/service inspection (`ManagementClient`).
- **AuraSprout** (`aurasprout`) — `.apkg` packager, catalog/app-as-source distributor (used standalone and within AuraGrid), and off-grid single-machine `auragrid-api` runtime for single-user execution and rapid local development.

## Package API
```python
from auragrid_api import get_schema_path, get_openapi_path, load_schema, load_openapi

manifest_schema = load_schema("app.manifest.schema.json")
ops_telemetry_schema = load_schema("ops-telemetry.schema.json")
ipc_spec = load_openapi("ipc-bridge.openapi.json")
```

## Layout
- `schemas/` — 5 canonical JSON Schema (Draft-07) contracts, mirrored in `src/auragrid_api/schemas/` for wheel distribution:
  - `app.manifest.schema.json`
  - `service-descriptor.schema.json`
  - `catalog.schema.json`
  - `lease-collaboration.schema.json`
  - `ops-telemetry.schema.json`
- `openapi/` — Canonical OpenAPI 3.1 specification (`ipc-bridge.openapi.json`), mirrored in `src/auragrid_api/openapi/`
- `docs/` — `ipc-protocol.md`, `package-and-catalog-spec.md`, `collaborative-shared-processing.md`
- `fixtures/wire_vectors/` — 6 golden JSON payload files (`app_manifest.json`, `service_descriptor.json`, `catalog_manifest.json`, `lease_collaboration_vectors.json`, `ipc_bridge_vectors.json`, `ops_telemetry_vectors.json`) verified by `tests/test_schemas_and_vectors.py`
