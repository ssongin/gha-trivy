# Usage

## Call the reusable workflow

Create a caller workflow such as `.github/workflows/security.yml`:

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
      artifact_retention_days: 90
    secrets: inherit
```

Replace `YOUR_ORG/gha-trivy` with the repository that hosts this workflow.
For supply-chain-sensitive usage, pin reusable workflows to a reviewed release
tag or commit SHA rather than a branch.

The caller must grant all permissions used by called jobs. Reusable workflows
cannot elevate a caller's `permissions` block.

## Configure projects

Copy `config/trivy.example.yaml` to `.github/trivy.yaml`, then adapt it:

```yaml
projects:
  - name: api
    id: api
    path: services/api
    scan_filesystem: true
    generate_sbom: true
    images:
      - name: api
        context: services/api
        dockerfile: services/api/Dockerfile
        build_args:
          BUILD_CONFIGURATION: Release
        target: ""
```

Each project is validated and becomes an independent matrix job.

| Field | Required | Default | Meaning |
| --- | --- | --- | --- |
| `name` | Yes | — | Display name. |
| `id` | No | `name` | Stable matrix/artifact identifier; letters, numbers, `.`, `_`, and `-` only. |
| `path` | Yes | — | Filesystem scan root; must exist. |
| `scan_filesystem` | No | `true` | Scan the project path with Trivy filesystem mode. |
| `generate_sbom` | No | `true` | Generate CycloneDX SBOMs on non-pull-request runs. |
| `ignore_file` | No | Empty | Trivy ignore file passed to filesystem and image scans. |
| `images` | No | `[]` | Docker images to build and scan. |

Each image mapping requires `name`; `context` defaults to `.` and `dockerfile`
defaults to `Dockerfile`. Optional `build_args` is a mapping of Docker build
arguments, and `target` selects a Dockerfile stage.

All configured paths are repository-root-relative.

## Workflow inputs

| Input | Type | Default | Description |
| --- | --- | --- | --- |
| `config` | string | `.github/trivy.yaml` | Project YAML path. |
| `trivy_version` | string | `latest` | Trivy release/tag passed to the installer; `latest` resolves the latest GitHub release tag. |
| `severity` | string | `CRITICAL,HIGH,MEDIUM,LOW` | Severities passed to Trivy. |
| `fail_on` | string | `CRITICAL` | Minimum severity that fails the gate; empty disables the gate. |
| `upload_sarif` | boolean | `true` | Upload generated SARIF to GitHub Code Scanning. |
| `artifact_retention_days` | number | `90` | Per-project artifact retention period. |

Optional secrets:

| Secret | Description |
| --- | --- |
| `TRIVY_USERNAME` | Optional username passed to Trivy for registry access. |
| `TRIVY_PASSWORD` | Optional password passed to Trivy for registry access. |

Use `secrets: inherit` or pass these secrets explicitly.

## Outputs and behavior

Each project uploads `trivy-<project-id>-<run-id>` containing its report and
available raw scans, SARIF, findings, and SBOM files.

On pull requests from the same repository, the workflow creates or updates a
marker-based comment for each project. Comments are skipped for forks; workflow
permissions and GitHub security settings can also prevent SARIF uploads.

The severity gate compares normalized findings at or above `fail_on`. It is
disabled when `fail_on` is empty. Invalid threshold values fail the gate script.
