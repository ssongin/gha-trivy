# Local run

The reusable workflow is designed for GitHub Actions, but parts of it can be
checked locally.

## Validate project configuration

The discovery script requires Python and PyYAML:

```bash
python -m pip install PyYAML==6.0.2
```

Set `CONFIG` and run the discovery script from the repository root:

**Linux/macOS:**

```bash
CONFIG=config/trivy.example.yaml GITHUB_OUTPUT=/tmp/discover-output \
  python .github/scripts/discover-projects.py
cat /tmp/discover-output
```

**Windows PowerShell:**

```powershell
$env:CONFIG = "config/trivy.example.yaml"
$env:GITHUB_OUTPUT = "$env:TEMP\discover-output"
python .github/scripts/discover-projects.py
Get-Content $env:GITHUB_OUTPUT
Remove-Item Env:CONFIG,Env:GITHUB_OUTPUT
```

The script prints discovered projects and writes `projects` and `has_projects`
values to `GITHUB_OUTPUT`.

## Run equivalent Trivy scans

Install Trivy and Docker, then run commands equivalent to the workflow for a
filesystem project:

```bash
trivy fs --scanners vuln,misconfig,secret,license \
  --severity CRITICAL,HIGH,MEDIUM,LOW \
  --format table .
```

To build and scan an image locally:

```bash
docker build --file services/api/Dockerfile --tag gha-trivy-local services/api
trivy image --scanners vuln,misconfig,secret,license \
  --severity CRITICAL,HIGH,MEDIUM,LOW \
  gha-trivy-local
```

CycloneDX examples:

```bash
trivy fs --format cyclonedx --output filesystem.cdx.json .
trivy image --format cyclonedx --output image.cdx.json gha-trivy-local
```

The workflow's full orchestration also builds project matrices, creates
Markdown/JSON/SARIF/SBOM artifacts, publishes PR comments, uploads SARIF, and
enforces the gate. Those steps require GitHub Actions context and tokens and
are most reliably validated in a workflow run.

## Syntax check repository scripts

From the repository root:

```bash
python -m compileall -q .github/scripts
```
