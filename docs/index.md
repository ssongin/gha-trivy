# gha-trivy

`gha-trivy` is a reusable GitHub Actions workflow for scanning source filesystems
and container images with Trivy. It can also generate CycloneDX SBOMs, publish
SARIF findings to GitHub Code Scanning, upload per-project reports, comment on
same-repository pull requests, and enforce a severity gate.

Projects are defined in a YAML file, so a single call can scan one project or
multiple projects in a monorepo.

## Start here

- [Description](description.md): capabilities, generated outputs, and limits.
- [Usage](usage.md): configure projects and call the reusable workflow.
- [Local run](local-run.md): validate configuration and run equivalent Trivy
  commands locally.
- [Versioning](versioning.md): pin reusable workflows safely and consume
  releases.

## Quick example

```yaml
permissions:
  contents: read
  pull-requests: write
  security-events: write

jobs:
  trivy:
    uses: YOUR_ORG/gha-trivy/.github/workflows/security.yml@v1
    with:
      config: .github/trivy.yaml
      fail_on: CRITICAL
      upload_sarif: true
    secrets: inherit
```

Copy `config/trivy.example.yaml` to `.github/trivy.yaml` and adapt the project
paths and Dockerfiles before using the workflow.
