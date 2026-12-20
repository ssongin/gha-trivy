# Description and purpose

**gha-trivy** provides a reusable [Trivy](https://trivy.dev/) security scan
workflow for GitHub Actions. The [`security.yml`](https://github.com/ssongin/gha-trivy/blob/master/.github/workflows/security.yml)
workflow discovers projects from YAML and runs independent matrix jobs for
them.

## What it scans

For each project, the workflow can:

- scan a filesystem path with `trivy fs`;
- build configured Docker contexts and scan the resulting local images with
  `trivy image`;
- report vulnerabilities, misconfigurations, secrets, and license findings;
- generate CycloneDX SBOM JSON for the filesystem and built images on
  non-pull-request runs; and
- fail a project job when findings meet a configured severity threshold.

Images are built locally from Dockerfiles and are not pushed to a registry.
Private registry credentials are not required for this local-build flow, but
optional `TRIVY_USERNAME` and `TRIVY_PASSWORD` secrets are passed to Trivy.

## Generated outputs

Each project is uploaded as a separate artifact named
`trivy-<project-id>-<run-id>`. The project directory can contain:

- Markdown and normalized JSON reports;
- raw Trivy JSON and SARIF files;
- filesystem and image CycloneDX SBOM files; and
- findings used by the severity gate.

The workflow optionally attempts to upload SARIF files to GitHub Code
Scanning. On a same-repository pull request it also creates or updates one
marker-based PR comment per project. Pull request comments are explicitly
skipped for forked pull request source repositories; SARIF upload availability
for forks depends on GitHub permissions and repository settings.

## Current limitations

- The implementation builds and scans images from Dockerfiles; it does not
  scan prebuilt registry image references.
- SBOM generation is skipped for pull request events.
- Images are not pushed or signed and SBOMs are not attached to releases.
- The caller is responsible for permissions and repository Code Scanning
  availability.
- The reusable workflow follows the caller event and cannot itself choose a
  different branch or event.

See [Usage](usage.md) for configuration and [Local run](local-run.md) for
equivalent local validation and commands.
