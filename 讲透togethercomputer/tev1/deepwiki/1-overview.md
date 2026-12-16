<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/tev1 · page 1 Overview · fetched 2026-12-02 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



The `tev1-4B-experimental` repository provides an end-to-end open recipe for fine-tuning `Qwen/Qwen3.5-4B` on Together AI to perform constrained multiple-choice decisions [README.md:1-26](). Given a contextual passage, a question, and 2 to 24 options, the model is trained to return a single definitive answer letter [README.md:3-4](). This wiki page serves as the high-level parent guide to the repository structure, pipeline, and child topics.

For details on setting up the environment, dependencies, and configuration keys, see [Getting Started & Environment](#1.1). For information on contribution rules, frozen artifacts, and holdout policies, see [Contributing Workflow](#1.2).

## Repository Layout & End-to-End Pipeline

The codebase is organized around a staged data-building pipeline, training scripts, and evaluation harness [README.md:44-93](). The training workflow utilizes standard LoRA supervised fine-tuning (SFT) on top of the Qwen3.5-4B language model architecture [README.md:25-26](). 

The data pipeline progresses from source acquisition to staged intermediate transformations—spanning v1, v2, v2.1, and culminating in the `new-v1` dataset recipe comprising 37,840 training samples and 4,568 validation samples [README.md:22-25, README.md:50-52]().

### Pipeline Architecture

```mermaid
graph TD
    A["fetch_sources.py"] -->| "Downloads raw data" | B["build_all.py"]
    B -->| "Executes intermediate stages" | C["build_dataset.py"]
    B -->| "Builds v2 structures" | D["build_v2.py"]
    B -->| "Adds synthetic rows" | E["build_v21.py"]
    B -->| "Generates final dataset" | F["build_new_v1.py"]
    F -->| "Produces instruction JSONL" | G["examples/train_together.py"]
    G -->| "Uploads & launches job" | H["Together AI Endpoint"]
    H -->| "Inference & Evaluation" | I["examples/decide.py"]
```
Sources: [README.md:44-68](), [CONTRIBUTING.md:7-11]()

### Execution and Decision Flow

```mermaid
graph TD
    J["examples/decide.py"] -->| "Loads model config" | K["TOGETHER_MODEL or JEV_MODEL"]
    J -->| "Constrains generation" | L["Option Letters A-Z"]
    J -->| "Extracts probabilities" | M["Token Logprobs"]
    N["scripts/evaluate.py"] -->| "Runs test harness" | O["data/v2.1/records/test.jsonl"]
    O -->| "Computes scores" | P["outputs/my-evaluation"]
```
Sources: [README.md:70-93]()

## Child Pages

- [Getting Started & Environment](#1.1) — Covers Python 3.12+ requirements, `uv sync --locked`, environment variables (`TOGETHER_API_KEY`, `TOGETHER_MODEL`, `JEV_MODEL`), and dependency pinning [README.md:39-45, README.md:75-80, pyproject.toml:7-8]().
- [Contributing Workflow](#1.2) — Covers contribution rules, preservation of frozen run artifacts in `runs/new-v1`, holdout policies, and data provenance requirements [CONTRIBUTING.md:1-16]().

Sources: [README.md:39-104](), [CONTRIBUTING.md:1-16](), [pyproject.toml:1-8]()

---

