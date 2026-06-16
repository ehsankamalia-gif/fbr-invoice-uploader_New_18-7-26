
import subprocess
import json
from pathlib import Path

venv_python = Path(__file__).resolve().parent / "venv" / "Scripts" / "python.exe"
skill_path = Path(__file__).resolve().parent / ".trae" / "skills" / "mysql-connector" / "query_db.py"

print("Testing list_tables...")
result = subprocess.run(
    [str(venv_python), str(skill_path), "list_tables"],
    capture_output=True,
    text=True,
    encoding="utf-8"
)

print("STDOUT:", repr(result.stdout))
print("STDERR:", repr(result.stderr))
print("Return code:", result.returncode)

if result.stdout:
    try:
        data = json.loads(result.stdout.strip())
        print("JSON Output:", json.dumps(data, indent=2))
    except Exception as e:
        print("Failed to parse JSON:", e)
