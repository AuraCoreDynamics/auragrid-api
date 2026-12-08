"""Schema contract tests for immutable snapshots, branch provenance, tracks, and notification/approval events."""

from __future__ import annotations

from typing import Any

import jsonschema
import pytest
from jsonschema import Draft7Validator, FormatChecker

import auragrid_api


def _validate_definition(root_schema: dict[str, Any], def_name: str, payload: Any) -> None:
    subschema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "$ref": f"#/definitions/{def_name}",
        "definitions": root_schema["definitions"],
    }
    Draft7Validator(subschema, format_checker=FormatChecker()).validate(payload)


def test_catalog_schema_supports_immutable_branch_snapshots_and_tracks() -> None:
    catalog_schema = auragrid_api.load_schema("catalog.schema.json")
    validator = Draft7Validator(catalog_schema, format_checker=FormatChecker())

    snapshot_catalog = {
        "catalogName": "AuraCore Snapshot Catalog",
        "version": "1.0.0",
        "updatedAt": "2026-12-06T12:00:00Z",
        "apps": {
            "aurarouter": {
                "appId": "aurarouter",
                "name": "aurarouter",
                "displayName": "AuraRouter",
                "latestVersion": "1.2.0+feat-hotfix-a1b2c3d",
                "channel": "canary",
                "tracks": {
                    "stable": "1.2.0",
                    "canary": "1.2.0+feat-hotfix-a1b2c3d",
                    "branch:feat/hotfix": "1.2.0+feat-hotfix-a1b2c3d",
                },
                "versions": {
                    "1.2.0": {
                        "version": "1.2.0",
                        "releaseId": "1.2.0",
                        "channel": "stable",
                        "releaseDate": "2026-12-01T10:00:00Z",
                        "sourceType": "git",
                        "sourceFingerprint": "git:0123456789abcdef0123456789abcdef01234567",
                        "gitUrl": "https://github.com/AuraCoreDynamics/aurarouter.git",
                        "gitRef": "main",
                        "gitBranch": "main",
                        "gitCommitSha": "0123456789abcdef0123456789abcdef01234567",
                    },
                    "1.2.0+feat-hotfix-a1b2c3d": {
                        "version": "1.2.0",
                        "releaseId": "1.2.0+feat-hotfix-a1b2c3d",
                        "channel": "canary",
                        "releaseDate": "2026-12-06T11:30:00Z",
                        "sourceType": "apkg",
                        "sourceFingerprint": "sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
                        "bundleFilename": "aurarouter-1.2.0+feat-hotfix-a1b2c3d.apkg",
                        "bundleSha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
                        "bundleSizeBytes": 8192,
                        "gitBranch": "feat/hotfix",
                        "provenance": {
                            "sourceType": "git",
                            "gitUrl": "https://github.com/AuraCoreDynamics/aurarouter.git",
                            "gitRef": "refs/heads/feat/hotfix",
                            "gitBranch": "feat/hotfix",
                            "gitCommitSha": "a1b2c3d",
                            "materializedAt": "2026-12-06T11:30:00Z",
                            "expedited": True,
                            "expeditedReason": "Emergency DDIL field patch",
                        },
                    },
                },
            }
        },
    }
    validator.validate(snapshot_catalog)


def test_update_notification_and_snapshot_approval_event_schemas() -> None:
    catalog_schema = auragrid_api.load_schema("catalog.schema.json")

    _validate_definition(
        catalog_schema,
        "catalogUpdateNotification",
        {
            "appId": "aurarouter",
            "kind": "sub-release-commit",
            "channel": "canary",
            "currentVersion": "1.2.0",
            "upstreamVersion": "1.2.0",
            "currentReleaseId": "1.2.0",
            "currentFingerprint": "git:0123456789abcdef0123456789abcdef01234567",
            "upstreamFingerprint": "git:fedcba9876543210fedcba9876543210fedcba98",
            "gitUrl": "https://github.com/AuraCoreDynamics/aurarouter.git",
            "gitBranch": "main",
            "commitsAhead": 2,
            "detectedAt": "2026-12-06T12:00:00Z",
            "autoPromotable": True,
        },
    )

    _validate_definition(
        catalog_schema,
        "catalogSnapshotApprovedEvent",
        {
            "appId": "aurarouter",
            "version": "1.2.0",
            "releaseId": "1.2.0+feat-hotfix-a1b2c3d",
            "channel": "canary",
            "track": "branch:feat/hotfix",
            "sourceType": "git",
            "sourceFingerprint": "git:a1b2c3d",
            "gitUrl": "https://github.com/AuraCoreDynamics/aurarouter.git",
            "gitRef": "feat/hotfix",
            "gitBranch": "feat/hotfix",
            "gitCommitSha": "a1b2c3d",
            "approvedBy": "admin@cell-1",
            "approvedAt": "2026-12-06T12:01:00Z",
            "expedited": True,
            "expeditedReason": "Emergency DDIL field patch",
        },
    )

    with pytest.raises(jsonschema.ValidationError):
        _validate_definition(
            catalog_schema,
            "catalogUpdateNotification",
            {
                "appId": "aurarouter",
                "kind": "invalid-kind",
                "detectedAt": "2026-12-06T12:00:00Z",
            },
        )

    bad_fingerprint = {
        "version": "1.0.0",
        "releaseDate": "2026-12-06T12:00:00Z",
        "sourceType": "git",
        "gitUrl": "https://github.com/AuraCoreDynamics/aurarouter.git",
        "sourceFingerprint": "md5:notvalid",
    }
    with pytest.raises(jsonschema.ValidationError):
        _validate_definition(catalog_schema, "appVersionEntry", bad_fingerprint)


def test_custom_extension_section_supported_on_catalog_and_app_manifest() -> None:
    catalog_schema = auragrid_api.load_schema("catalog.schema.json")
    manifest_schema = auragrid_api.load_schema("app.manifest.schema.json")

    jsonschema.Draft7Validator(catalog_schema).validate(
        {
            "catalogName": "AuraCore Catalog",
            "version": "1.0.0",
            "updatedAt": "2026-12-07T12:00:00Z",
            "custom": {
                "mvenvs": {
                    "auracore-py312": {
                        "specUri": "mvenvs/auracore-py312.yaml",
                        "sha256": "a" * 64,
                    }
                }
            },
            "apps": {
                "benchwarmer": {
                    "appId": "benchwarmer",
                    "name": "BenchWarmer",
                    "displayName": "BenchWarmer",
                    "latestVersion": "0.1.1",
                    "custom": {"mvenv": "auracore-py312"},
                    "versions": {
                        "0.1.1": {
                            "version": "0.1.1",
                            "releaseDate": "2026-12-07T12:00:00Z",
                            "sourceType": "git",
                            "gitUrl": "https://github.com/AuraCoreDynamics/BenchWarmer.git",
                            "custom": {"mvenv": "auracore-py312"},
                        }
                    },
                }
            },
        }
    )

    jsonschema.Draft7Validator(manifest_schema).validate(
        {
            "appId": "benchwarmer",
            "name": "BenchWarmer",
            "version": "0.1.1",
            "services": [],
            "custom": {"pythonSidecar": True},
            "distribution": {
                "managedVenvName": "auracore-py312",
                "artifactTargets": ["apkg", "zip", "exe", "msi"],
                "custom": {"mvenv": "auracore-py312"},
            },
        }
    )

    jsonschema.Draft7Validator(catalog_schema).validate(
        {
            "catalogName": "Multi-Artifact Catalog",
            "version": "1.0.0",
            "updatedAt": "2026-12-07T12:00:00Z",
            "apps": {
                "aurasprout": {
                    "appId": "aurasprout",
                    "name": "AuraSprout",
                    "displayName": "AuraSprout",
                    "latestVersion": "0.2.4",
                    "versions": {
                        "0.2.4": {
                            "version": "0.2.4",
                            "releaseDate": "2026-12-07T12:00:00Z",
                            "distributionArtifacts": [
                                {
                                    "kind": "apkg",
                                    "filename": "apps/aurasprout/aurasprout-0.2.4.apkg",
                                    "sha256": "b" * 64,
                                    "sizeBytes": 1024,
                                    "primary": True,
                                },
                                {
                                    "kind": "exe",
                                    "filename": "installers/aurasprout-0.2.4-installer.exe",
                                    "url": "installers/aurasprout-0.2.4-installer.exe",
                                    "sha256": "c" * 64,
                                    "sizeBytes": 2048,
                                    "platform": "windows",
                                    "arch": "x64",
                                    "label": "Windows Installer (.exe)",
                                },
                                {
                                    "kind": "msi",
                                    "filename": "installers/aurasprout-0.2.4-installer.msi",
                                    "url": "installers/aurasprout-0.2.4-installer.msi",
                                    "sha256": "d" * 64,
                                    "sizeBytes": 4096,
                                    "platform": "windows",
                                    "label": "Windows MSI (.msi)",
                                },
                            ],
                        }
                    },
                }
            },
        }
    )
