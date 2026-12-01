import os
import subprocess
import sys
from pathlib import Path


def test_demo_runs_all_crud_actions_without_touching_local_database(tmp_path):
	project_root = Path(__file__).resolve().parents[1]
	local_database = tmp_path / "netpulse.db"
	local_database.write_bytes(b"untouched")
	env = os.environ.copy()
	env["PYTHONPATH"] = str(project_root)
	result = subprocess.run(
		[sys.executable, "-m", "examples.sqlite_crud_demo"],
		cwd=tmp_path,
		env=env,
		capture_output=True,
		text=True,
		check=True,
	)
	assert [line.split(":")[0] for line in result.stdout.splitlines()] == [
		"Create", "Read", "Update", "Delete",
	]
	assert local_database.read_bytes() == b"untouched"
