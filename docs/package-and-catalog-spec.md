# AuraCore Package & Catalog Specification

## 1. Canonical Package Format (`.apkg`)

AuraSprout distributes user-space Python and hybrid applications using `.apkg` archives (ZIP or gzip-compressed tar archives verified strictly for path-traversal safety before extraction) conforming to [`../schemas/app.manifest.schema.json`](../schemas/app.manifest.schema.json).

### Internal Layout
```
<appId>-<version>.apkg
├── app.manifest.json        # Canonical AuraCore manifest (app.manifest.schema.json)
├── wheels/                  # Optional offline wheelhouse (for sovereign/air-gapped installs)
│   └── *.whl
├── src/                     # Application payload / entrypoints / icons / scripts
└── hooks/                   # Optional install/uninstall lifecycle scripts
```

Integrity rules:
- Every archive member path MUST normalize inside the extraction target root (rejecting `..`, rooted paths, and unsafe symlinks).
- Every cataloged package entry includes a 64-character hexadecimal SHA-256 checksum (`bundleSha256`) and exact byte count (`bundleSizeBytes`), verified prior to unpacking.

---

## 2. Shared Cell & Local Storage Topology (`SproutPaths`)

On local machines and shared SMB/NFS roots, **AuraSprout** uses a deterministic directory layout:

```
<cell_root>/
└── .sprout/
    ├── events/
    │   └── events.sqlite        # SMB-safe SQLite store (PRAGMA journal_mode=TRUNCATE)
    ├── leases/
    │   └── <masId>.lease.json   # CellSingleton LeaseRecordDto + fencing token counter
    ├── locks/
    │   └── <name>.lock/         # SproutMutex atomic O_CREAT/mkdir lock dirs
    ├── claims/
    │   └── <masId>/<batchId>.claim.json  # WorkBatchClaimDto records
    ├── nodes/
    │   └── <nodeId>.json        # Node presence heartbeats (never written by LocalOnly)
    ├── config/
    │   └── cell_config.json     # Shared cell configuration key/value state
    ├── registry/
    │   └── services.json        # Discovered CellSingleton/Distributed service endpoints
    ├── conflicts/
    │   └── <conflictId>.json    # Pending LeaseConflictDto records
    └── staging/
        └── <masId>/<token>/     # Fenced write staging directories before atomic swap
```

User-local application installs reside strictly under user-writable directories (`$AURASPROUT_HOME`, `%LOCALAPPDATA%\AuraSprout` on Windows, `~/Library/Application Support/aurasprout` on macOS, or `$XDG_DATA_HOME/aurasprout` / `~/.local/share/aurasprout` on Linux) requiring zero OS administrator privileges.

---

## 3. Unified Application Catalog (`catalog.schema.json`)

The catalog unifies static web portals (`catalog.json` + generated static HTML), attached HTTP/REST AuraSprout catalogs (`catalogs.json`), shared-filesystem channel folders (`<channel>/<appId>.manifest.json`), and AuraGrid `CatalogChannelReconciler` entries under [`../schemas/catalog.schema.json`](../schemas/catalog.schema.json).

Supported release channels: `stable`, `preview`, `canary`, `nightly`.
Supported delta optimizations: `wheelhousePath` and `deltaFromVersion` for incremental offline upgrades.

### Immutable Snapshots, Branch Provenance & Tracks

Each key under `apps.<appId>.versions` represents an **immutable snapshot in time**:
- **Snapshot Key & Display Version:** `version` holds the code-level SemVer string; optional `releaseId` identifies the snapshot key when disambiguating multiple branches or rebuilt `.apkg` artifacts sharing the same `version` (e.g., `1.0.0+feat-hotfix-a1b2c3d` or `1.0.0+e3b0c442`).
- **Content Fingerprint:** Optional `sourceFingerprint` (`sha256:<64-hex>` for `.apkg`, `git:<7..64-hex>` for `git`), alongside optional `gitBranch`, `gitCommitSha`, and `provenance` (`snapshotProvenance`).
- **Mutable Track Pointers:** Optional `tracks` (`Record<string, string>`) maps channels (`stable`, `preview`, `canary`, `nightly`) and optional branch tracks (`branch:<name>`) to immutable keys inside `versions`.
- **Update Discovery & Governance Replication:**
  - `catalogUpdateNotification` captures read-only upstream drift (`kind: "release" | "sub-release-commit"`, emitted on `system.catalog.updates` and `/api/catalog/updates`).
  - `catalogSnapshotApprovedEvent` captures governance-approved promotions (replicated on `system.catalog.snapshot.approved`), including audited `expedited` + `expeditedReason` overrides, so each cell's `CellSingleton` materializer builds/caches `.apkg` bundles for DDIL-resilient local installation.

## Runtime & Distributor Extensions (`custom`) & N-Type Artifacts
- `CatalogManifest`, `catalogAppEntry`, `appVersionEntry`, `AppManifest`, and `distributionConfig` each allow an optional language-agnostic `custom` object (`additionalProperties: true`).
- Runtimes and distributors (such as AuraSprout's Python MVenv sidecar profile convention under `custom.mvenvs` and `mvenvs/<name>.yaml`) can store structured extension metadata and sidecar references without polluting core `auragrid-api` contracts with language-specific rules.
- Runtimes that do not recognize a `custom` key safely ignore it.
- Applications can declare `distribution.artifactTargets` (e.g. `["apkg", "zip", "exe", "msi"]`), and catalog releases can publish N typed `distributionArtifacts` entries (`kind`, `filename`, `url`, `sha256`, `sizeBytes`, `platform`, `arch`, `label`, `primary`) alongside or instead of a single `.apkg` bundle.

---

## 4. Explicit CLI Entrypoint Registration (`cliEntryPoints`)

Applications can declare optional top-level `cliEntryPoints` alongside `guiEntryPoints` in `app.manifest.json` so runtimes such as AuraSprout register clean command shims onto the user-space `bin` directory on `PATH` at install time (and remove them on uninstall) without relying on Python `project.scripts`:

```json
"cliEntryPoints": [
  {
    "name": "auracode",
    "context": "Python",
    "entryCommand": "-m auracode.cli",
    "description": "AuraCode AI coding assistant CLI"
  },
  {
    "name": "aurarouter",
    "context": "Python",
    "entryCommand": "aurarouter.cli:main",
    "description": "AuraRouter multi-model MCP routing CLI"
  }
]
```

Fields:
- `name` (required): Shim command name matching `^[a-zA-Z0-9][a-zA-Z0-9_.-]*$`.
- `context` (required): Execution runtime enum (`Python`, `Container`, `CSharp`, `PowerShell`, `Wasm`, `WrappedTask`).
- `entryCommand` (required): For `Python`, supports module mode (`-m pkg.cli`), callable mode (`pkg.cli:main`), or a relative script path (`scripts/tool.py`).
- `description` (optional): Human-readable summary.

---

## 5. Optional Contract Dependencies (`dependencies[].optional`)

In `app.manifest.json`, each entry in `dependencies` (`contractDependency`) may set `"optional": true` (default `false`):

```json
"dependencies": [
  {
    "contractId": "auracore.router",
    "version": ">=0.7.0",
    "preferredImplementationAppId": "aurarouter",
    "optional": true
  }
]
```

- When `optional` is `false` (or omitted), the contract dependency is required; unresolved contracts fail resolution.
- When `optional` is `true`, installers such as AuraSprout surface matching catalog apps as optional companion installs during pre-flight (or link already-installed compatible providers without re-installing via `pip`), and treat missing providers as non-blocking warnings.

