<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 15 Evaluation Framework · fetched 2026-11-18 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/scripts/PrefEval/pref_mem0.py](evaluation/scripts/PrefEval/pref_mem0.py)
- [evaluation/scripts/PrefEval/pref_memobase.py](evaluation/scripts/PrefEval/pref_memobase.py)
- [evaluation/scripts/PrefEval/pref_memos.py](evaluation/scripts/PrefEval/pref_memos.py)
- [evaluation/scripts/PrefEval/pref_memu.py](evaluation/scripts/PrefEval/pref_memu.py)
- [evaluation/scripts/PrefEval/pref_supermemory.py](evaluation/scripts/PrefEval/pref_supermemory.py)
- [evaluation/scripts/PrefEval/pref_zep.py](evaluation/scripts/PrefEval/pref_zep.py)
- [evaluation/scripts/locomo/locomo_eval.py](evaluation/scripts/locomo/locomo_eval.py)
- [evaluation/scripts/locomo/locomo_ingestion.py](evaluation/scripts/locomo/locomo_ingestion.py)
- [evaluation/scripts/locomo/locomo_metric.py](evaluation/scripts/locomo/locomo_metric.py)
- [evaluation/scripts/locomo/locomo_responses.py](evaluation/scripts/locomo/locomo_responses.py)
- [evaluation/scripts/locomo/locomo_search.py](evaluation/scripts/locomo/locomo_search.py)
- [evaluation/scripts/locomo/prompts.py](evaluation/scripts/locomo/prompts.py)
- [evaluation/scripts/longmemeval/lme_eval.py](evaluation/scripts/longmemeval/lme_eval.py)
- [evaluation/scripts/longmemeval/lme_ingestion.py](evaluation/scripts/longmemeval/lme_ingestion.py)
- [evaluation/scripts/longmemeval/lme_metric.py](evaluation/scripts/longmemeval/lme_metric.py)
- [evaluation/scripts/longmemeval/lme_responses.py](evaluation/scripts/longmemeval/lme_responses.py)
- [evaluation/scripts/longmemeval/lme_search.py](evaluation/scripts/longmemeval/lme_search.py)
- [evaluation/scripts/personamem/pm_ingestion.py](evaluation/scripts/personamem/pm_ingestion.py)
- [evaluation/scripts/personamem/pm_metric.py](evaluation/scripts/personamem/pm_metric.py)
- [evaluation/scripts/personamem/pm_responses.py](evaluation/scripts/personamem/pm_responses.py)
- [evaluation/scripts/personamem/pm_search.py](evaluation/scripts/personamem/pm_search.py)
- [evaluation/scripts/run_prefeval_eval.sh](evaluation/scripts/run_prefeval_eval.sh)
- [evaluation/scripts/utils/client.py](evaluation/scripts/utils/client.py)
- [evaluation/scripts/utils/prompts.py](evaluation/scripts/utils/prompts.py)

</details>



The MemOS Evaluation Framework is a comprehensive benchmarking suite designed to assess the performance of Memory Operating Systems. It supports several industry-standard datasets and provides a unified interface to compare MemOS against other memory frameworks such as `mem0`, `zep`, `memobase`, `memu`, and `supermemory`.

The framework automates the entire evaluation lifecycle: ingesting historical conversation data, performing memory-augmented searches, generating LLM responses based on retrieved context, and scoring those responses using both traditional NLP metrics and LLM-as-a-Judge protocols.

## Evaluation Pipeline Architecture

The evaluation process is divided into four distinct stages, typically executed via Python modules or shell scripts that orchestrate the flow for each dataset.

### High-Level Evaluation Flow
The following diagram illustrates the transition from raw dataset entities to the code-level execution flow within the `evaluation/scripts` directory, mapping dataset types to specific processing scripts.

```mermaid
graph TD
    subgraph "Natural Language Space (Datasets)"
        D1["LoCoMo (locomo10.json)"]
        D2["LongMemEval (longmemeval_s.json)"]
        D3["PrefEval (pref_processed.jsonl)"]
        D4["PersonaMem (pm_data)"]
    end

    subgraph "Code Entity Space (Evaluation Pipeline)"
        INGEST["Ingestion Scripts<br/>(locomo_ingestion.py / lme_ingestion.py / pm_ingestion.py)"]
        SEARCH["Search Scripts<br/>(locomo_search.py / lme_search.py / pm_search.py)"]
        GEN["Response Generation<br/>(locomo_responses.py / lme_responses.py / pm_responses.py)"]
        EVAL["Metric Calculation<br/>(locomo_eval.py / lme_eval.py / pm_metric.py)"]
        
        CLIENT["MemosApiClient / MemosApiOnlineClient<br/>(utils/client.py)"]
    end

    D1 --> INGEST
    D2 --> INGEST
    D3 --> INGEST
    D4 --> INGEST
    INGEST --> CLIENT
    CLIENT -->|"POST /product/add"| MOS["MemOS Instance"]
    
    MOS -->|"POST /product/search"| SEARCH
    SEARCH --> GEN
    GEN --> EVAL
```
**Sources:** [evaluation/scripts/utils/client.py:145-172](), [evaluation/scripts/locomo/locomo_ingestion.py:22-88](), [evaluation/scripts/longmemeval/lme_search.py:80-168](), [evaluation/scripts/personamem/pm_ingestion.py:124-187]()

## Supported Benchmarks

MemOS includes specialized scripts for several memory-intensive benchmarks. For detailed documentation on each, see [Evaluation Benchmarks](#15.1).

| Benchmark | Focus | Primary Metrics |
| :--- | :--- | :--- |
| **LoCoMo** | Long-term conversation memory (35+ sessions) | LLM-as-a-Judge (Correct/Wrong), ROUGE, BLEU |
| **LongMemEval** | Long-context retrieval over sessions | F1, METEOR, BERTScore, Semantic Similarity |
| **PrefEval** | User preference extraction | Accuracy of preference-based reasoning |
| **PersonaMem** | Personal attribute recall | Multiple-choice accuracy (a, b, c, d) |

### Multi-Framework Comparison
The framework includes a `ZepClient`, `Mem0Client`, `MemobaseClient`, `MemuClient`, and `SupermemoryClient` in `evaluation/scripts/utils/client.py` to allow side-by-side performance comparisons using the same datasets.

**Sources:** [evaluation/scripts/utils/client.py:19-144](), [evaluation/scripts/locomo/locomo_eval.py:123-175](), [evaluation/scripts/longmemeval/lme_search.py:113-146]()

## Core Components

### 1. Unified Client Interface
The `MemosApiClient` and `MemosApiOnlineClient` classes wrap the MemOS REST API, providing standardized `add` and `search` methods. These methods handle JSON payload construction for endpoints like `/product/add` and `/product/search`.

```python
# [evaluation/scripts/utils/client.py:145-172]
class MemosApiClient:
    def add(self, messages, user_id, conv_id, batch_size): 
        # Calls /product/add with user_id and mem_cube_id
        ...
    def search(self, query, user_id, top_k):
        # Calls /product/search with mode and preference flags
        ...
```
**Sources:** [evaluation/scripts/utils/client.py:145-197]()

### 2. Search & Retrieval Integration
Each benchmark implements a search module (e.g., `locomo_search.py`, `lme_search.py`, `pm_search.py`) that maps dataset queries to MemOS search parameters. It supports various search modes and incorporates `reference_time` to handle temporal reasoning queries.

**Sources:** [evaluation/scripts/locomo/locomo_search.py:99-125](), [evaluation/scripts/longmemeval/lme_search.py:44-55](), [evaluation/scripts/personamem/pm_search.py:82-92]()

### 3. Automated Scoring (LLM-as-a-Judge)
The framework uses `gpt-4o-mini` as a default judge to evaluate if generated answers match "Gold" answers. The `locomo_grader` and `lme_grader` functions use specific prompt templates to ensure the judge is "generous" with semantic matches while remaining strict on factual accuracy, especially for dates.

```mermaid
sequenceDiagram
    participant S as Evaluation Script (locomo_eval.py)
    participant L as LLM Judge (gpt-4o-mini)
    participant U as Utility (extract_label_json)
    S->>L: Question + Gold Answer + Generated Answer
    Note over L: Apply accuracy_prompt
    L-->>S: Raw String Response
    S->>U: extract_label_json(text)
    U-->>S: {"label": "CORRECT/WRONG"}
    S->>S: Update category_scores
```
**Sources:** [evaluation/scripts/locomo/locomo_eval.py:51-117](), [evaluation/scripts/longmemeval/lme_responses.py:18-33]()

## Running Evaluations

Evaluations are typically triggered via shell scripts or Python entry points. For example, `run_prefeval_eval.sh` orchestrates a 3-step process: `add` (ingestion), `search` (retrieval), and `response` (generation), followed by `pref_eval.py` for scoring. Results are saved in the `results/` directory as JSON and success logs.

For instructions on setting up your environment and executing these scripts, see [Running Evaluations](#15.2).

**Sources:** [evaluation/scripts/run_prefeval_eval.sh:84-142](), [evaluation/scripts/PrefEval/pref_memos.py:177-212]()

---

### Child Pages
- **[Evaluation Benchmarks](#15.1)**: Deep dive into the datasets (LoCoMo, LongMemEval, PrefEval, PersonaMem, LongBench-v2) and their evaluation scripts.
- **[Running Evaluations](#15.2)**: Guide for configuring and running evaluation scripts against local or cloud MemOS instances.

---

