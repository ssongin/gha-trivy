import json, os, re
from pathlib import Path
import yaml

def fail(message):
    print(f"::error::{message}")
    raise SystemExit(1)

config_path = Path(os.environ.get("CONFIG", ".github/trivy.yaml"))
if not config_path.is_file():
    fail(f"Configuration file not found: {config_path}")
try:
    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
except yaml.YAMLError as exc:
    fail(f"Invalid YAML: {exc}")

projects = config.get("projects")
if not isinstance(projects, list):
    fail("'projects' must be a YAML list")

seen, matrix = set(), []
for project in projects:
    if not isinstance(project, dict):
        fail("Each project must be a mapping")
    name = str(project.get("name", "")).strip()
    pid = str(project.get("id", name)).strip()
    if not name or not re.fullmatch(r"[A-Za-z0-9._-]+", pid):
        fail("Each project needs a name and a valid id (letters, numbers, '.', '_' or '-')")
    if pid in seen:
        fail(f"Duplicate project id: {pid}")
    seen.add(pid)
    path = str(project.get("path", "."))
    if not Path(path).exists():
        fail(f"Project path does not exist: {path}")
    images = project.get("images", [])
    if not isinstance(images, list):
        fail(f"{name}: images must be a list")
    normalized = []
    for image in images:
        if not isinstance(image, dict) or not image.get("name"):
            fail(f"{name}: every image needs a name")
        context, dockerfile = str(image.get("context", ".")), str(image.get("dockerfile", "Dockerfile"))
        if not Path(context).exists() or not Path(dockerfile).is_file():
            fail(f"{name}/{image['name']}: invalid context or Dockerfile")
        normalized.append({"name": str(image["name"]), "context": context, "dockerfile": dockerfile,
                           "build_args": image.get("build_args", {}), "target": image.get("target", "")})
    matrix.append({"id": pid, "name": name, "path": path, "images": normalized,
                   "scan_filesystem": bool(project.get("scan_filesystem", True)),
                   "generate_sbom": bool(project.get("generate_sbom", True)),
                   "ignore_file": str(project.get("ignore_file", ""))})

with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
    f.write("projects=" + json.dumps(matrix, separators=(",", ":")) + "\n")
    f.write("has_projects=" + ("true" if matrix else "false") + "\n")
print(f"Discovered {len(matrix)} project(s)")
