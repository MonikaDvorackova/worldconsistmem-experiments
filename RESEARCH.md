# Researcher's guide: cross-query consistency

**Question:** Does individual query accuracy overstate the consistency of memory systems answering multiple related questions about an evolving world?

## Reproduce without a GPU or API key

Pin the [public reference revision](https://github.com/MonikaDvorackova/worldconsistmem-experiments/tree/b8628793783ae57a170d65f278650626e665d34d). Install uv and use Python 3.10 or 3.12.

```bash
git clone https://github.com/MonikaDvorackova/worldconsistmem-experiments.git
cd worldconsistmem-experiments
git checkout --detach b8628793783ae57a170d65f278650626e665d34d
uv sync --frozen
uv run --frozen pytest tests/ -q
uv run --frozen python scripts/reproduce_public_smoke.py --out /tmp/worldconsistmem-reproduction.json
```

Expect the public tests to pass, with private-artifact-dependent tests skipped, and two regenerated smoke runs to match in data and metric hashes. The check verifies the frozen smoke dataset before and after the run. Attach the reproduction JSON and actual test summary; this does not reproduce the optional LLM pilot.

## Extend with a new reader

The existing full symbolic pilot has 102 worlds, 1,088 bundles and 7,140 queries; the optional Qwen pilot uses 18 worlds, 192 bundles and 1,260 queries. These are pilot scales, not final results. Read [handoff](EXPERIMENT_HANDOFF.md), [metric freeze](configs/METRIC_FREEZE.md) and [experiment status](results/scaled/FINAL_EXPERIMENT_STATUS.md).

- Before evaluation, fix the reader, model revision, context/retrieval budget, seeds, evaluation split and missing-output policy.
- Keep frozen benchmark files intact; do not train, select prompts, or choose thresholds on final evaluation answers. Use an independently generated split for method development, document generator seeds and check separation.
- Compare recency and BM25 retrieval and the structured reference with matched budgets where applicable. Record the prediction format expected by the existing evaluator.
- Report per-query accuracy, BCR (bundle consistency rate), CSR (partial consistency), ConsAcc/PConsAcc and constraint-family results using the frozen definitions. Include denominators, missing outputs, failure cases and paired uncertainty at world level, not independent query-level uncertainty.
- Report accuracy/consistency tradeoffs, including methods that perform worse. No requirement to match the pilot.

Share raw predictions only when model/data permissions permit. Submit a replication issue with exact revision, model/environment, commands, metrics, and limitations; see [CONTRIBUTING](CONTRIBUTING.md) and [CITATION.cff](CITATION.cff). Cite the exact software revision and upstream model/data separately. MIT covers the project's own software code, not automatically third-party models, benchmark data, or other artifacts.
