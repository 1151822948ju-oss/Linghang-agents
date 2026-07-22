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
assert state["vector_index_built"] is True
assert state["current_phase"] in {
    "ROUND_2_BRANDEIS_SEMANTIC_CHUNKING_REPAIR_COMPLETE",
    "ROUND_3_AGENT_SKELETONS_COMPLETE",
    "ROUND_4_ROUTER_REGISTRY_COMPLETE",
    "ROUND_5_FIVE_AGENT_SOURCE_QUEUE_PARTIAL_DOWNLOAD_COMPLETE",
    "ROUND_6_MARSHALL_SEMANTIC_CORPUS_COMPLETE",
    "ROUND_7_ISOLATED_AGENT_PARITY_AND_INTAKE_COMPLETE",
    "ROUND_8_BORN_SEMANTIC_CORPUS_COMPLETE",
    "ROUND_9_BRANDEIS_SOURCE_DENSITY_AND_BORN_BRIDGE_COMPLETE",
    "ROUND_10_LIPTON_OFFICIAL_CORPORATE_GOVERNANCE_COMPLETE",
    "ROUND_11_TAKANO_CRIMINAL_EVIDENCE_CORPUS_COMPLETE",
        "ROUND_12_ZHANG_SIZHI_RIGHTS_PROCEDURE_CORPUS_COMPLETE",
        "ROUND_13_UNIFIED_AGENT_CONTRACT_V2_COMPLETE",
        "ROUND_16_REALISTIC_EFFECTIVENESS_AUTHORIZED_INTAKE_COMPLETE",
}
assert not state["production_integration"]
assert not any(state["feature_flags"].values())
assert state["experts"]["brandeis"]["skill_status"] == "isolated_runnable"
assert state["experts"]["brandeis"]["agent_card_status"] in {
    "brandeis_agent_card_v0.2_complete",
    "brandeis_agent_card_v0.3_explicit_selection_complete",
}
assert state["experts"]["brandeis"]["methodology_schema_status"] in {
    "v0.2_isolated_contract_complete",
    "v0.3_explicit_selection_contract_complete",
    "v0.4_unified_contract_v2_complete",
}
assert state["experts"]["brandeis"]["evaluation_status"] in {
    "recorded_real_retrieval_outputs_v0.2",
    "recorded_real_retrieval_outputs_v0.3",
    "round16_realistic_eval_green",
}
assert state["experts"]["brandeis"]["production_enabled"] is False
assert state["blockers"] == []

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
authorized_sources = []
authorized_manifest = ROOT / "data/legal-methodology/manifests/round16.authorized-source-intake.jsonl"
if authorized_manifest.exists():
    authorized_sources = [
        json.loads(line)
        for line in authorized_manifest.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
authorized_brandeis_ids = {
    row["source_id"]
    for row in authorized_sources
    if row["expert_id"] == "brandeis" and row["download_authorization"] == "approved_for_download"
}

assert len(downloads) == 30
assert len(normalized) >= 30
assert len(chunks) >= 500
assert {row["source_id"] for row in downloads}.issubset({row["source_id"] for row in chunks})
assert {row["source_id"] for row in chunks}.issubset({row["source_id"] for row in downloads} | authorized_brandeis_ids)
assert all(row["section_type"] == "semantic_section" for row in chunks)
assert all(row.get("section_title") for row in chunks)
assert all(row.get("chunk_type") for row in chunks)
assert min(row["token_count"] for row in chunks) >= 25
assert max(row["token_count"] for row in chunks) <= 500
assert any(row["chunk_type"] == "semantic_sentence_window" for row in chunks)
assert any(row["chunk_type"] == "semantic_merged_short_unit" for row in chunks)
assert sum(row.get("access_classification") == "full_text_usable" for row in downloads) >= 13
assert sum(row.get("note_only") is True for row in downloads) <= 17

dense_manifest = json.loads(
    (ROOT / "data/legal-methodology/indexes/brandeis/dense-vector-build.json").read_text()
)
assert dense_manifest["provider"] == "local_lsa_svd"
assert dense_manifest["model_type"] == "latent_semantic_analysis"
assert dense_manifest["chunk_count"] == len(chunks)
assert "bm25" in dense_manifest["not_satisfied_by"]
assert "char_ngram" in dense_manifest["not_satisfied_by"]

obsolete_runtime_paths = [
    "package.json",
    "src/contracts.js",
    "src/legal-methodology/validate.js",
    "scripts/controlled-fetch.mjs",
    "schemas/source-manifest.schema.json",
]
assert all(not (ROOT / path).exists() for path in obsolete_runtime_paths)
assert not (ROOT / "data/legal-methodology/derived/approved-methodologies/.gitkeep").exists()
