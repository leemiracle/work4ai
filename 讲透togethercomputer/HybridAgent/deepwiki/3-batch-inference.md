<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/HybridAgent · page 3 Batch Inference · fetched 2026-12-02 -->

# Batch Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hybrid_inference/README.md](hybrid_inference/README.md)
- [hybrid_inference/__init__.py](hybrid_inference/__init__.py)

</details>



The `hybrid_inference` package provides utilities for running HybridAgent over large question sets stored in JSONL format, supporting both single-GPU execution and multi-GPU round-robin sharding with resume capabilities `[hybrid_inference/README.md:1-21]()`.

```mermaid
graph TD
    A["Question Dataset" / "examples/questions.jsonl"] --> B["Batch Runner" / "hybrid_inference.run_batch"]
    B --> C["Multi-GPU Sharder" / "scripts/run_batch_inference.sh"]
    C --> D["Inference Output" / "outputs/results.jsonl"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
Sources: `hybrid_inference/README.md:3-21`

---

## 3.1 run_batch CLI and Options

The `run_batch` module acts as the command-line interface for executing batch inference. It processes input records containing a `question` field (along with any carried-through metadata such as `id`), sharing a single prefill of the working memory for multiple samples of the same question `[hybrid_inference/README.md:3-13]()`. 

The CLI exposes extensive configuration flags governing token generation budgets, tool-call caps, latent-step bounds, sampling parameters, and resume logic. For full details on flags, input record schemas, and sampling options, see [run_batch CLI and Options](#3.1).

Sources: `hybrid_inference/README.md:3-34`

---

## 3.2 Multi-GPU Sharding and Output Records

To scale inference across multiple accelerators, `scripts/run_batch_inference.sh` spawns parallel worker processes that partition the input dataset using a round-robin sharding scheme and subsequently merge the resulting shard outputs [hybrid_inference/README.md:15-19](). 

Each generated record captures comprehensive metadata including the raw trajectory, rendered text with latent pseudo-text readouts, token counts, execution metrics, and termination reasons (`end_reason`).

```mermaid
graph TD
    Sub["Multi-GPU Shell Script" / "scripts/run_batch_inference.sh"] --> W1["GPU 0 Worker" / "hybrid_inference.run_batch"]
    Sub --> W2["GPU N Worker" / "hybrid_inference.run_batch"]
    W1 --> M["Shard Merger"]
    W2 --> M
    M --> Out["Output Results" / "outputs/results.jsonl"]

    style Sub fill:none,stroke:#000,stroke-width:2px
    style W1 fill:none,stroke:#000,stroke-width:2px
    style W2 fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style Out fill:none,stroke:#000,stroke-width:2px
```
Sources: `hybrid_inference/README.md:15-49`, `hybrid_inference/__init__.py:1-2`

For complete details on multi-GPU sharding scripts, output JSONL schema fields, and `end_reason` semantics, see [Multi-GPU Sharding and Output Records](#3.2).

---

