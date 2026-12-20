import json, os, subprocess
from pathlib import Path

repo, pr, pid = os.environ["GITHUB_REPOSITORY"], os.environ["PR_NUMBER"], os.environ["PROJECT_ID"]
marker = f"<!-- gha-trivy:{pid} -->"
report = Path(os.environ["REPORT_PATH"])
body = marker + "\n" + (report.read_text(encoding="utf-8") if report.exists()
                          else f"## Trivy: {pid}\n\nNo report was produced; inspect workflow logs.")
raw = subprocess.check_output(["gh", "api", f"repos/{repo}/issues/{pr}/comments"], text=True)
comments = json.loads(raw)
existing = next((c for c in comments if marker in c.get("body", "")), None)
if existing:
    subprocess.run(["gh", "api", "--method", "PATCH", f"repos/{repo}/issues/comments/{existing['id']}",
                    "-f", f"body={body}"], check=True)
else:
    subprocess.run(["gh", "api", "--method", "POST", f"repos/{repo}/issues/{pr}/comments",
                    "-f", f"body={body}"], check=True)
