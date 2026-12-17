"""Export frozen WorldConsistMem data for Hugging Face without mutating sources."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SMOKE = "3aa67ed1b6a39be3d9e1805d14f7d5ce7cc05f4655bdce0bc4ff49900c14c7ab"
SCALED = "c7eda78d921c7e2aa4c74ac180605a2d8d348515f7750eeabc2c9212f5231cbe"

def rows(path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def compact(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def write(path, records):
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for record in records:
            f.write(compact(record) + "\n")

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def validate_sources():
    h = hashlib.sha256()
    for path in sorted((ROOT / "data/smoke").glob("*.jsonl")):
        h.update(path.name.encode()); h.update(b"\0"); h.update(path.read_bytes())
    if h.hexdigest() != SMOKE:
        raise ValueError("Frozen smoke checksum mismatch")
    h = hashlib.sha256()
    for path in sorted((ROOT / "data/scaled/worlds").glob("*.json")):
        h.update(path.read_bytes())
    for name in ("observations.jsonl", "bundles.jsonl"):
        h.update((ROOT / "data/scaled" / name).read_bytes())
    if h.hexdigest() != SCALED:
        raise ValueError("Frozen scaled checksum mismatch")

def export(out):
    validate_sources()
    out.mkdir(parents=True, exist_ok=False)
    counts = {}
    for split, bundle_file in (("smoke", "query_bundles.jsonl"), ("scaled", "bundles.jsonl")):
        src = ROOT / "data" / split
        observations, queries, references = [], [], []
        world_ids, keys = set(), set()
        for b in rows(src / bundle_file):
            wid = b["world_id"]
            world_ids.add(wid)
            for q in b["queries"]:
                key = (b["bundle_id"], q["query_id"])
                if key in keys or q["bundle_id"] != key[0]:
                    raise ValueError(f"Duplicated or inconsistent query: {key}")
                keys.add(key)
                ids = {"world_id": wid, "bundle_id": key[0], "query_id": key[1]}
                queries.append(dict(ids, family=q["family"], text=q["text"],
                                    target_time=q["target_time"], target_interval_json=compact(q["target_interval"]),
                                    answer_schema=q["answer_schema"]))
                references.append(dict(ids, gold_answer_json=compact(q["gold_answer"]),
                                       supporting_event_ids_json=compact(q["supporting_event_ids"]),
                                       supporting_provenance_ids_json=compact(q["supporting_provenance_ids"]),
                                       applicable_constraints_json=compact(q["applicable_constraints"])))
        for o in rows(src / "observations.jsonl"):
            wid = o.get("world_id") or o["observation_id"].split(":obs:")[0]
            if wid not in world_ids:
                raise ValueError(f"Unmatched observation world: {wid}")
            observations.append(dict(world_id=wid, observation_id=o["observation_id"], event_id=o["event_id"],
                                     t=o["t"], provenance_id=o["provenance_id"], text_canonical=o["text_canonical"],
                                     text_paraphrase=o["text_paraphrase"], is_distractor=o.get("is_distractor", False)))
        if {o["world_id"] for o in observations} != world_ids:
            raise ValueError("Missing world observations")
        counts[split] = dict(worlds=len(world_ids), queries=len(queries), references=len(references),
                             observations=len(observations))
        for name, records in (("queries", queries), ("observations", observations), ("references", references)):
            write(out / f"{split}_{name}.jsonl", records)
    if counts["scaled"]["worlds"] != 102 or counts["scaled"]["queries"] != 7140:
        raise ValueError("Unexpected scaled dataset counts")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    card = (ROOT / "docs/huggingface-dataset-card.md").read_text(encoding="utf-8").replace("SOURCE_REVISION", revision)
    (out / "README.md").write_text(card, encoding="utf-8")
    (out / "LICENSE-DATA.md").write_text((ROOT / "LICENSE-DATA.md").read_text(encoding="utf-8"), encoding="utf-8")
    manifest = dict(source_commit=revision, frozen_smoke_sha256=SMOKE, frozen_scaled_sha256=SCALED,
                    counts=counts, files={f.name: sha(f) for f in sorted(out.iterdir()) if f.is_file()})
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    validate_sources()
    return manifest

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True, help="New output directory")
    args = p.parse_args()
    print(json.dumps(export(args.out), indent=2))
