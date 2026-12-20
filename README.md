# gha-trivy

Reusable GitHub Actions workflow for Trivy filesystem and container-image scanning, CycloneDX SBOM generation, and per-project security reporting. Supports single-project repositories and monorepos.

## Quick start

Copy `config/trivy.example.yaml` to `.github/trivy.yaml` in the consumer repository and adapt its project paths and Dockerfiles.

```yaml
name: Security
on:
  pull_request:
  push:
    branches: [master]

permissions:
  contents: read
  pull-requests: write
  security-events: write

jobs:
  trivy:
    uses: YOUR_ORG/gha-trivy/.github/workflows/security.yml@v1
    with:
      config: .github/trivy.yaml
      trivy_version: latest
      severity: CRITICAL,HIGH,MEDIUM,LOW
      fail_on: CRITICAL
      upload_sarif: true
    secrets: inherit
```

The called workflow follows the caller event:
- Pull request: scan each project and create/update one PR comment per project.
- Push to `master`: scan each project, generate SBOMs, upload per-project artifacts, and upload SARIF to GitHub Code Scanning.

Use a protected release tag or full commit SHA instead of a movable branch/tag where supply-chain pinning matters.

## Configuration

Each item in `projects` creates an independent matrix job and report.

| Field | Required | Meaning |
|---|---:|---|
| `name` | yes | Display name |
| `id` | no | Stable identifier; defaults to name |
| `path` | yes | Filesystem scan root |
| `scan_filesystem` | no | Defaults to true |
| `generate_sbom` | no | Defaults to true |
| `ignore_file` | no | Trivy ignore file |
| `images` | no | List of Docker images to build and scan |

Each image requires `name`, `context`, and `dockerfile`. Optional `build_args` and `target` support build arguments and multi-stage Dockerfiles. All paths are relative to the repository root. Images are built locally and are not pushed to a registry.

## Artifacts

Every project gets its own artifact: `trivy-<project-id>-<run-id>`. It contains the Markdown report, normalized findings JSON, raw Trivy JSON/SARIF, and CycloneDX SBOMs for its configured images.

## Inputs

| Input | Default | Description |
|---|---|---|
| `config` | `.github/trivy.yaml` | Config file path |
| `trivy_version` | `latest` | Trivy CLI version |
| `severity` | `CRITICAL,HIGH,MEDIUM,LOW` | Included severities |
| `fail_on` | `CRITICAL` | Minimum severity that fails; empty disables gate |
| `upload_sarif` | `true` | Upload to GitHub Code Scanning |
| `artifact_retention_days` | `90` | Artifact retention |

Optional `TRIVY_USERNAME` and `TRIVY_PASSWORD` secrets can be passed for private registry access.

## Permissions and caveats

The caller must grant permissions; reusable workflows cannot elevate them:
- `contents: read`
- `pull-requests: write` for PR comments
- `security-events: write` for SARIF uploads

PR comments are skipped for fork-originated PRs because the default token is read-only. GitHub Code Scanning availability depends on repository plan and settings.

This initial version builds images from Dockerfiles. Scanning prebuilt/published image references, pushing images, signing SBOMs, and release attachment publishing are not implemented yet.
