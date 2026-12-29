# Changelog

## 4.5.0
- Added `optionalSecrets`, `requiredSecrets`, `/cell/secrets`, `pythonConfig.serviceClass`, and registry register/unregister contracts.
- Added `/cell/storage/app-base-path` and `/cell/apps` IPC bridge endpoints.
- Added `exclusions`, `compatibleMvenvs`, `mvenvVersion`, `distributionArtifacts`, `artifactTargets`, `custom` extension object, and `managedVenvName` to `app.manifest.schema.json`.
- Added immutable snapshot, provenance, tracks, update notification, approval event, and git source distribution contracts.
- Added conda recipe metadata and build workflow.

## 4.4.0
- Aligned schema/vector validation, packaging, and CI verification gates across `auragrid-api`, `aurasprout`, `auraseed`, and `auracode`.
- Bumped `ipc-bridge.openapi.json` and `ipc_bridge_vectors.json` contract versions in lockstep with package metadata (`pyproject.toml` and `auragrid_api.__version__`).

## 4.3.0
- Extracted canonical AuraCore wire contracts, JSON Schemas, OpenAPI 3.1 specification (`ipc-bridge.openapi.json`), protocol documentation, and golden wire vectors into `auragrid-api`.
- Removed `aurasprout-management.openapi.json` and `management_vectors.json` from `auragrid-api` (moved into `aurasprout` as `src/aurasprout/openapi.json`).
- Standardized `MasMode` (`services[].mode`) around `LocalOnly`, `CellSingleton`, and `Distributed`, and aligned C# / Python MAS manifest definitions (`cSharpConfig`/`csharpConfig`, `managedVenvName`, `WrappedTask`, `ExecutableDefinition`).
- Added DevSecOps runtime telemetry (`ops-telemetry.schema.json`: `ops.logs.error`, `ops.lifecycle.crash`, `ops.perf.anomaly`, `ops.audit.security`) and `observability` SLO contracts in `app.manifest.schema.json`.
- Unified catalog contracts (`CatalogManifest`, `CatalogAppEntry`, `AppVersionEntry`, `.apkg`, `websiteUrl`, `repositoryUrl`, SHA-256 verification), `distribution.skills`, `/cell/chaos/*` endpoints, and collaboration contracts (`LeaseRecordDto`, `WorkBatchClaimDto`, `LeaseConflictDto`, `WalMarker`).
