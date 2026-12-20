import json, os, re, shlex, subprocess
from pathlib import Path

project = json.loads(os.environ["PROJECT_JSON"])
out = Path("trivy-output") / project["id"]
out.mkdir(parents=True, exist_ok=True)
severity = os.environ.get("SEVERITY", "CRITICAL,HIGH,MEDIUM,LOW")
findings, sarif_files = [], []

def run(cmd):
    print("+", shlex.join([str(x) for x in cmd]))
    result = subprocess.run(cmd, text=True)
    if result.returncode:
        raise SystemExit(result.returncode)

def scan(kind, target, stem):
    common = ["--scanners", "vuln,misconfig,secret,license", "--severity", severity]
    if project.get("ignore_file"):
        common += ["--ignorefile", project["ignore_file"]]
    json_file, sarif_file = out / f"{stem}.json", out / f"{stem}.sarif"
    run(["trivy", kind, *common, "--format", "json", "--output", str(json_file), target])
    run(["trivy", kind, *common, "--format", "sarif", "--output", str(sarif_file), target])
    sarif_files.append(str(sarif_file))
    data = json.loads(json_file.read_text(encoding="utf-8"))
    for result in data.get("Results") or []:
        for vuln in result.get("Vulnerabilities") or []:
            findings.append({"severity": vuln.get("Severity", "UNKNOWN"), "type": "vulnerability",
                             "target": result.get("Target", target), "id": vuln.get("VulnerabilityID", ""),
                             "package": vuln.get("PkgName", ""), "fixed": vuln.get("FixedVersion", "")})
        for item in result.get("Misconfigurations") or []:
            findings.append({"severity": item.get("Severity", "UNKNOWN"), "type": "misconfiguration",
                             "target": result.get("Target", target), "id": item.get("ID", ""),
                             "package": item.get("Type", ""), "fixed": ""})
        for item in result.get("Secrets") or []:
            findings.append({"severity": item.get("Severity", "UNKNOWN"), "type": "secret",
                             "target": result.get("Target", target), "id": item.get("RuleID", ""),
                             "package": item.get("Category", ""), "fixed": ""})

if project.get("scan_filesystem", True):
    scan("fs", project["path"], "filesystem")
    if project.get("generate_sbom", True) and os.environ.get("GITHUB_EVENT_NAME") != "pull_request":
        run(["trivy", "fs", "--format", "cyclonedx", "--output",
             str(out / "filesystem.cdx.json"), project["path"]])

for number, image in enumerate(project.get("images", []), 1):
    safe = re.sub(r"[^A-Za-z0-9._-]", "-", image["name"])
    tag = f"gha-trivy/{project['id']}-{safe}:{os.environ.get('GITHUB_SHA', 'local')[:12]}"
    build = ["docker", "build", "--file", image["dockerfile"], "--tag", tag]
    if image.get("target"):
        build += ["--target", image["target"]]
    for key, value in (image.get("build_args") or {}).items():
        build += ["--build-arg", f"{key}={value}"]
    run(build + [image["context"]])
    scan("image", tag, f"image-{number}-{safe}")
    if project.get("generate_sbom", True) and os.environ.get("GITHUB_EVENT_NAME") != "pull_request":
        run(["trivy", "image", "--format", "cyclonedx", "--output",
             str(out / f"{safe}.cdx.json"), tag])

(out / "findings.json").write_text(json.dumps(findings, indent=2), encoding="utf-8")
counts = {}
for item in findings:
    key = item["severity"].upper()
    counts[key] = counts.get(key, 0) + 1
lines = [f"# Trivy security report: {project['name']}", "",
         f"- Project: `{project['name']}` (`{project['id']}`)",
         f"- Commit: `{os.environ.get('GITHUB_SHA', 'local')}`",
         f"- Findings: **{len(findings)}**", "", "## Findings by severity", ""]
lines += [f"- **{k}:** {v}" for k, v in counts.items()] or ["- No findings."]
lines += ["", "## Finding details", "", "| Severity | Type | Target | ID | Package | Fixed version |",
          "|---|---|---|---|---|---|"]
for f in findings:
    lines.append("| " + " | ".join(str(f.get(k, "")).replace("|", "\\|") for k in
                ["severity", "type", "target", "id", "package", "fixed"]) + " |")
if not findings:
    lines.append("| — | — | — | — | — | — |")
lines += ["", "Raw JSON, SARIF and SBOM files are available in this project's workflow artifact."]
(out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
    f.write("sarif_files=" + " ".join(sarif_files) + "\n")
print(f"{project['name']}: {len(findings)} finding(s)")
