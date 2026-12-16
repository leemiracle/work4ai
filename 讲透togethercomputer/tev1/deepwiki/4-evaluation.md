<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/tev1 · page 4 Evaluation · fetched 2026-12-02 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/new-v1-4b/README.md](evaluation/new-v1-4b/README.md)
- [examples/decide.py](examples/decide.py)
- [scripts/evaluate.py](scripts/evaluate.py)

</details>



The evaluation section of the `tev1` codebase provides a robust testing and benchmarking harness to measure the performance of fine-tuned models on constrained multiple-choice decisions, policy transfer tasks, and public third-party benchmarks. This parent page outlines the evaluation harness, decision results, research papers benchmark, public third-party benchmarks, and frozen run evidence. 

For deep technical details, refer to the child pages:
- [Evaluation Harness (scripts/evaluate.py)](#4.1)
- [new-v1-4b Decision Results](#4.2)
- [Research Papers Benchmark](#4.3)
- [Public Third-Party Benchmarks](#4.4)
- [Frozen Run Evidence (runs/new-v1)](#4.5)

---

## 4.1 Evaluation Harness (`scripts/evaluate.py`)

The evaluation harness uses a provider abstraction layer to execute batch requests against deployed endpoints like Together AI. It leverages request parameters such as a temperature of `0`, restricted maximum tokens, enabled logprobs (`top_logprobs=5`), structured regex response formatting, and controlled thread pool concurrency (`1` to `16`) [scripts/evaluate.py:27-93]().

Readiness probes and assertion checks ensure that input records are well-formed and that gold labels match option mappings before submitting payloads [scripts/evaluate.py:44-52](). Results and summaries are written iteratively to disk as `results.jsonl` and aggregated into a `report.json` artifact [scripts/evaluate.py:80-98]().

For details, see [Evaluation Harness (scripts/evaluate.py)](#4.1).

```mermaid
graph TD
    A["CLIArguments"] --> B["scripts/evaluate.py:main"]
    B --> C["examples/decide.py:payload"]
    C --> D["TogetherAPIEndpoint"]
    D --> E["examples/decide.py:select"]
    E --> F["results.jsonl"]
    E --> G["report.json"]

    sub5["Code Entity Mapping"]
    style sub5 fill:none,stroke:none
```
*Sources: `scripts/evaluate.py:25-105`, `examples/decide.py:14-51`*

---

## 4.2 new-v1-4b Decision Results

The `new-v1-4b` evaluation records the main decision tasks, policy-transfer capabilities, and comparison metrics against previous model versions such as `v2.1` [evaluation/new-v1-4b/README.md:1-11](). The new model achieves gains in main decisions (88.0%) and policy transfer (100.0%) while diagnosing fixes and regressions across task slices [evaluation/new-v1-4b/README.md:7-14]().

All scored requests run under controlled protocols—utilizing regex constraints per option list, zero temperature, and specific logprob parameters—and produce verified report artifacts [evaluation/new-v1-4b/README.md:29-33]().

For details, see [new-v1-4b Decision Results](#4.2).

```mermaid
graph TD
    A["EvaluationInputRecords"] --> B["evaluation/new-v1-4b/README.md"]
    B --> C["MainDecisionsScore"]
    B --> D["PolicyTransferScore"]
    B --> E["TaskBreakdownMetrics"]

    sub6["Code Entity Mapping"]
    style sub6 fill:none,stroke:none
```
*Sources: `evaluation/new-v1-4b/README.md:1-34`*

---

## 4.3 Research Papers Benchmark

The research papers benchmark evaluates model alignment using judge-consensus metrics over a frozen dataset state [evaluation/new-v1-4b/README.md:29-33](). Scripts execute evaluation runs with adjusted parameters (such as disabling regex or logprobs to match historical baselines) and record consensus agreements against reference models [evaluation/new-v1-4b/README.md:29-33]().

While the benchmark tracks net improvements (e.g., net +6 on specific paper subsets), it measures agreement with model judges rather than absolute human ground truth [evaluation/new-v1-4b/README.md:14,33]().

For details, see [Research Papers Benchmark](#4.3).

Sources: `evaluation/new-v1-4b/README.md:10-33`

---

## 4.4 Public Third-Party Benchmarks

Public third-party benchmarks test the generalized capabilities of the model across standard classification and reasoning tasks, including `ag_news`, `banking77`, `boolq`, `mnli`, and `sst5` [evaluation/new-v1-4b/README.md:20-25](). These evaluations process input manifests using analysis scripts to compare `jev` versus `qwen` baseline outcomes [evaluation/new-v1-4b/README.md:5-10]().

Task-specific breakdowns track regressions and fixes across thousands of evaluation prompts [evaluation/new-v1-4b/README.md:12-25]().

For details, see [Public Third-Party Benchmarks](#4.4).

Sources: `evaluation/new-v1-4b/README.md:5-26`

---

## 4.5 Frozen Run Evidence (`runs/new-v1`)

Frozen run artifacts provide an immutable audit trail for model evaluations. Stored under the `runs/new-v1` directory, these assets include `run.json`, `evaluation.json`, `results.jsonl`, `comparison.json`, dataset manifests, validation logs, and reproduction scripts [evaluation/new-v1-4b/README.md:12-33]().

This immutability policy guarantees that input hashes, gold labels, option mappings, and output scores can be independently verified without modification [evaluation/new-v1-4b/README.md:12]().

For details, see [Frozen Run Evidence (runs/new-v1)](#4.5).

```mermaid
graph TD
    A["FrozenRunDirectory"] --> B["run.json"]
    A --> C["evaluation.json"]
    A --> D["results.jsonl"]
    A --> E["comparison.json"]
    A --> F["reproduction.json"]

    sub7["Code Entity Mapping"]
    style sub7 fill:none,stroke:none
```
*Sources: `evaluation/new-v1-4b/README.md:12-34`, `scripts/evaluate.py:80-98`*

---

