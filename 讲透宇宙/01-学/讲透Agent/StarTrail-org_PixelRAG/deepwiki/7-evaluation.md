<!-- source: DeepWiki mcp.deepwiki.com · repo StarTrail-org/PixelRAG · page 7 Evaluation · fetched 2026-11-13 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)
- [eval/lib/model_config.py](eval/lib/model_config.py)
- [eval/reproduce.sh](eval/reproduce.sh)
- [eval/run_bench.py](eval/run_bench.py)
- [tests/test_cheaperinference_client.py](tests/test_cheaperinference_client.py)
- [tests/test_eval_model_config.py](tests/test_eval_model_config.py)
- [tests/test_minimax_client.py](tests/test_minimax_client.py)

</details>



This page provides a high-level overview of PixelRAG's evaluation harness, which measures retrieval and question-answering performance across multimodal benchmarks, reproduces paper results, and routes requests across various model providers [eval/run_bench.py:1-20](). 

The evaluation framework is structured into three main areas covered by the following child pages:
- [Benchmark Reproduction](#7.1) — Step-by-step instructions for reproducing Table 1 from the PixelRAG paper, including environment setup (`uv sync`), serve topologies, and `reproduce.sh` execution [eval/README.md:1-121]().
- [Evaluation Benchmarks and Grader](#7.2) — Details of the harness loops (`run_bench.py`), dataset loaders (`benchmarks.py`), LLM judges (`grader.py`), and retrievers [eval/run_bench.py:43-73]().
- [Model Clients and Provider Routing](#7.3) — Model configuration and routing across MiniMax, Atlas Cloud, Cheaper Inference, OrcaRouter, OpenRouter, and Gemini via `eval/lib/llm.py` and `eval/lib/model_config.py` [eval/run_bench.py:74-80]().

---

## Evaluation Harness Overview

The evaluation harness orchestrates benchmark datasets, retrieval APIs, reader language models, and grading judges to evaluate end-to-end RAG pipelines [eval/run_bench.py:187-200](). 

### Diagram: Evaluation Pipeline Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["User Question"]
        A["Generated Answer"]
        G["Evaluation Grade"]
    end

    subgraph "Code Entity Space"
        Q --> RB["run_bench.py"]
        RB --> RET["lib/retrieval.py"]
        RET --> SERVE["pixelrag serve / FAISS"]
        SERVE --> HIT["SearchResponse (Hits)"]
        HIT --> LLM["LLMClient (eval/lib/llm.py)"]
        LLM --> A
        A --> GR["lib/grader.py"]
        GR --> GPT["GPT-4.1 LLM Judge"]
        GPT --> G
    end
```
Sources:
- [eval/run_bench.py:1-20]()
- [eval/README.md:3-5]()

---

## Summary of Sub-Topics

### 1. Benchmark Reproduction
Reproducing Table 1 from the PixelRAG paper requires configuring an H100 GPU reader running `Qwen/Qwen3.5-4B` via vLLM, launching FAISS search servers (`pixelrag serve`) loaded with normed indices, and executing reproduction scripts [eval/README.md:1-35](). For complete instructions, see [Benchmark Reproduction](#7.1).

### 2. Evaluation Benchmarks and Grader
The evaluation harness supports a diverse suite of benchmarks—including SimpleQA, Natural Questions (NQ), NQ-Tables, EVQA, MMSearch, and LiveVQA [eval/run_bench.py:3-73](). It uses async concurrency via `tqdm_asyncio` [eval/run_bench.py:30]() and grades responses using semantic string matching or LLM judges (`grader.py`). For details, see [Evaluation Benchmarks and Grader](#7.2).

### 3. Model Clients and Provider Routing
Model selection, parameter mapping, and gateway authentication are centralized in `eval/lib/model_config.py` [eval/lib/model_config.py:1-4]() and `eval/lib/llm.py`. The framework supports regional routing for MiniMax models [eval/lib/model_config.py:70-78](), Atlas Cloud [eval/lib/model_config.py:81-93](), Cheaper Inference [eval/lib/model_config.py:96-110](), and OrcaRouter [eval/lib/model_config.py:64-68](). For details, see [Model Clients and Provider Routing](#7.3).

### Diagram: Provider Routing and Config Resolution

```mermaid
graph LR
    subgraph "Natural Language Space"
        REQ["Model Name Request (e.g., MiniMax-M3)"]
        CFG["Resolved Client Parameters"]
    end

    subgraph "Code Entity Space"
        REQ --> GMC["get_model_config() in model_config.py"]
        GMC --> MIN["MINIMAX_MODELS / REGIONS"]
        GMC --> ORC["OrcaRouter Gateway"]
        GMC --> ATL["get_atlascloud_config()"]
        MIN --> CFG
        ORC --> CFG
        ATL --> CFG
        CFG --> LLMCLIENT["LLMClient in eval/lib/llm.py"]
    end
```
Sources:
- [eval/lib/model_config.py:9-111]()
- [tests/test_eval_model_config.py:24-40]()

---

## Evaluation Components Reference

| Module / Script | Role / Responsibility | Key Functions & Classes |
| :--- | :--- | :--- |
| `eval/run_bench.py` | Main evaluation driver for single-turn and ReAct benchmarks [eval/run_bench.py:1-20]() | `process_example()`, `_build_run_metadata()` |
| `eval/lib/model_config.py` | Model endpoints, regional API bases, and pricing catalogs [eval/lib/model_config.py:1-78]() | `get_model_config()`, `get_atlascloud_config()` |
| `eval/lib/grader.py` | LLM-as-a-judge grading logic and exact match scoring | `grade_answer()`, semantic matchers |
| `eval/reproduce.sh` | Shell script wrapper for preflight checks and paper cell execution [eval/reproduce.sh:1-122]() | `reproduce.sh` |

Sources:
- [eval/run_bench.py:1-136]()
- [eval/lib/model_config.py:1-111]()
- [eval/reproduce.sh:1-122]()

---

