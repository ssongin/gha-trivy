import json, os
from pathlib import Path

threshold = os.environ.get("FAIL_ON", "").strip().upper()
if not threshold:
    raise SystemExit(0)
levels = ["UNKNOWN", "LOW", "MEDIUM", "HIGH", "CRITICAL"]
if threshold not in levels:
    raise SystemExit(f"Invalid FAIL_ON severity: {threshold}")
findings = json.loads(Path(os.environ["FINDINGS_FILE"]).read_text(encoding="utf-8"))
blocking = [f for f in findings if f.get("severity", "UNKNOWN").upper() in levels
            and levels.index(f.get("severity", "UNKNOWN").upper()) >= levels.index(threshold)]
if blocking:
    print(f"::error::{len(blocking)} finding(s) at or above {threshold}")
    raise SystemExit(1)
print(f"No findings at or above {threshold}.")
