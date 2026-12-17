---
license: cc-by-4.0
language:
- en
tags:
- benchmark
- synthetic
- memory
- temporal-reasoning
- question-answering
configs:
- config_name: queries
  default: true
  data_files:
  - split: smoke
    path: smoke_queries.jsonl
  - split: scaled
    path: scaled_queries.jsonl
- config_name: observations
  data_files:
  - split: smoke
    path: smoke_observations.jsonl
  - split: scaled
    path: scaled_observations.jsonl
- config_name: references
  data_files:
  - split: smoke
    path: smoke_references.jsonl
  - split: scaled
    path: scaled_references.jsonl
---

# WorldConsistMem

WorldConsistMem is a controlled synthetic benchmark for cross-query consistency of memory systems over evolving worlds. The scaled frozen source comprises 102 worlds (34 per difficulty tier), 1,088 bundles and 7,140 queries. Smoke uses 25 generated worlds. Existing research results are pilot validation; this is not a hidden leaderboard or a final peer-reviewed study.

## Access and schema

```python
from datasets import load_dataset

queries = load_dataset("MonikaDvorackova/WorldConsistMem", "queries", split="scaled")
observations = load_dataset("MonikaDvorackova/WorldConsistMem", "observations", split="scaled")
# Evaluator only: never provide these to the system under test.
references = load_dataset("MonikaDvorackova/WorldConsistMem", "references", split="scaled")
```

Join observations by world ID; keep query bundles intact. Join references by world, bundle and query ID. The query projection contains family, text, target time, serialized target interval and answer schema. Observations contain chronological timestamp and canonical/paraphrased texts plus IDs and distractor flag. The reference projection contains the serialized gold answer, supporting events/provenance and applicable constraint families. JSON strings preserve heterogeneous value types without Arrow type coercion. Decode them with json.loads. This projection intentionally omits structured generator internals from model inputs; it is not a replacement for the complete reference evaluator.

## Evaluation

Use the [source repository](https://github.com/MonikaDvorackova/worldconsistmem-experiments/tree/SOURCE_REVISION) and its frozen evaluator. Reproduce symbolic smoke via:

```bash
git clone https://github.com/MonikaDvorackova/worldconsistmem-experiments
cd worldconsistmem-experiments
git checkout SOURCE_REVISION
uv sync --frozen
uv run --frozen python scripts/reproduce_public_smoke.py --out /tmp/wcm-reproduction.json
```

For smoke predictions, use scripts/evaluate_predictions.py with the original bundles and records containing bundle_id, query_id, predicted_answer, system_id, run_id, and predicted_provenance where applicable. For scaled evaluation use the specific scaled generator and evaluator in scripts/run_scaled_study.py; the smoke CLI's generator is not the scaled generator. Report exact-match accuracy, bundle consistency rate (all applicable constraints pass), partial CSR and consistency-adjusted accuracy. Preserve world-level grouping for uncertainty estimates; report budgets and missing predictions.

## Provenance and limitations

Synthetic event grammar and deterministic generators construct fictional entities, temporal updates and supporting observations; no human conversation or external model output is included in this export. The smoke and scaled sets are public and include publicly accessible gold labels. Neither is an uncontaminated hidden test. Do not select prompts on evaluation references; generate separate disjoint worlds for development and report any overlap. Results are limited to the synthetic grammar and do not establish real-world memory reliability.

The manifest records the pinned source commit, original frozen checksums, row counts and SHA-256 hashes of the exported files. The export projection has separate hashes and does not change frozen data.

## License and citation

Original exported synthetic data: CC BY 4.0. Project software remains MIT. Cite Monika Dvořáčková, WorldConsistMem Experiments, with the exact source commit SOURCE_REVISION and the Hub revision used. Cite external models separately. See [CITATION.cff](https://github.com/MonikaDvorackova/worldconsistmem-experiments/blob/SOURCE_REVISION/CITATION.cff).
