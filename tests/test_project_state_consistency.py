import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]

state = json.loads((ROOT / "project-state/legal-methodology-state.json").read_text())
assert state["schema_version"] == "1.1.0"
assert state["repository_ref"] == "refs/heads/main"
assert re.fullmatch(r"[0-9a-f]{40}", state["last_verified_commit"])
subprocess.run(
    ["git", "merge-base", "--is-ancestor", state["last_verified_commit"], "HEAD"],
    cwd=ROOT,
    check=True,
)
assert state["corpus_downloaded"] is True
assert state["vector_index_built"] is False
assert state["current_phase"] == "TASK_2_VECTOR_AND_EVALUATION_PENDING"
assert not state["production_integration"]
assert not any(state["feature_flags"].values())
assert state["experts"]["brandeis"]["skill_status"] == "non_runnable"

downloads = json.loads(
    (ROOT / "data/legal-methodology/manifests/brandeis.downloads.json").read_text()
)
normalized = list((ROOT / "data/legal-methodology/normalized/brandeis").glob("*.txt"))
chunks = [
    json.loads(line)
    for line in (
        ROOT / "data/legal-methodology/chunks/brandeis/brandeis.chunks.jsonl"
    ).read_text().splitlines()
    if line.strip()
]
assert len(downloads) == 8
assert len(normalized) == 8
assert len(chunks) == 373
assert {row["source_id"] for row in downloads} == {row["source_id"] for row in chunks}

obsolete_runtime_paths = [
    "package.json",
    "src/contracts.js",
    "src/legal-methodology/validate.js",
    "scripts/controlled-fetch.mjs",
    "schemas/source-manifest.schema.json",
]
assert all(not (ROOT / path).exists() for path in obsolete_runtime_paths)
assert not (ROOT / "data/legal-methodology/derived/approved-methodologies/.gitkeep").exists()
