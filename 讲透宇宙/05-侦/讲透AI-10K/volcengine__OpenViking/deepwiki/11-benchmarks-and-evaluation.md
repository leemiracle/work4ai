<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 11 Benchmarks and Evaluation · fetched 2026-11-19 -->

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/locomo/openclaw/eval.py](benchmark/locomo/openclaw/eval.py)
- [benchmark/locomo/openclaw/run_full_eval.sh](benchmark/locomo/openclaw/run_full_eval.sh)
- [benchmark/locomo/openclaw/stat_judge_result.py](benchmark/locomo/openclaw/stat_judge_result.py)
- [benchmark/locomo/vikingbot/import_to_ov.py](benchmark/locomo/vikingbot/import_to_ov.py)
- [benchmark/locomo/vikingbot/judge.py](benchmark/locomo/vikingbot/judge.py)
- [benchmark/locomo/vikingbot/preflight_eval_config.py](benchmark/locomo/vikingbot/preflight_eval_config.py)
- [benchmark/locomo/vikingbot/preflight_eval_runtime.py](benchmark/locomo/vikingbot/preflight_eval_runtime.py)
- [benchmark/locomo/vikingbot/run_eval.py](benchmark/locomo/vikingbot/run_eval.py)
- [benchmark/locomo/vikingbot/run_full_eval.sh](benchmark/locomo/vikingbot/run_full_eval.sh)
- [benchmark/locomo/vikingbot/stat_judge_result.py](benchmark/locomo/vikingbot/stat_judge_result.py)
- [benchmark/skillsbench/skill_bench_eval.py](benchmark/skillsbench/skill_bench_eval.py)
- [bot/vikingbot/providers/base.py](bot/vikingbot/providers/base.py)
- [bot/vikingbot/providers/vlm_adapter.py](bot/vikingbot/providers/vlm_adapter.py)
- [bot/vikingbot/utils/image_format.py](bot/vikingbot/utils/image_format.py)
- [tests/unit/test_vikingbot_vlm_adapter_retry.py](tests/unit/test_vikingbot_vlm_adapter_retry.py)
- [tests/unit/test_vlm_response_formats.py](tests/unit/test_vlm_response_formats.py)

</details>





OpenViking includes a comprehensive benchmark suite designed to evaluate the quality of long-term memory extraction, the accuracy of semantic retrieval, and the overall performance of agent-native context management. These tools allow developers to quantify system performance against established datasets and compare OpenViking with other memory solutions like `mem0`, `Supermemory`, and `Hermes`.

### Benchmark Ecosystem Overview

The evaluation framework bridges the gap between raw conversational data and structured code entities used for memory management. It provides automated pipelines for data ingestion, question-answering (QA) execution, and LLM-based scoring. The suite is organized into specific directories for different agent frameworks and baselines, primarily located in the `benchmark/locomo/` directory [benchmark/locomo/README.md:1-30]().

**Memory Benchmarking Flow**
The following diagram illustrates how the evaluation scripts interact with OpenViking's core services to transform "Natural Language Space" (LoCoMo conversations) into "Code Entity Space" (Viking URI-mapped memories).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LoCoMo Dataset (JSON/CSV)"] --> B["import_to_ov.py"]
        B --> C["Conversational Messages"]
    end

    subgraph "OpenViking Service Layer"
        C --> D["ResourceService.ingest_file()"]
        D --> E["SessionService.commit()"]
        E --> F["VikingFS (Memory Storage)"]
    end

    subgraph "Evaluation Logic"
        G["run_eval.py"] --> H["SearchService.retrieve()"]
        H --> I["LLM Response Generation"]
        I --> J["judge.py (LLM Judge)"]
        J --> K["stat_judge_result.py"]
    end

    F -.->|"Recall"| H
```
Sources: [benchmark/locomo/README.md:1-30](), [benchmark/locomo/vikingbot/import_to_ov.py:1-25](), [benchmark/locomo/vikingbot/run_eval.py:1-44]()

---

### LoCoMo Long-Term Memory Benchmark
The primary evaluation tool is the **LoCoMo (Long-Term Conversation Memory)** benchmark. It is used to test an agent's ability to remember and reason over extended multi-session conversations.

*   **Dataset Support**: Includes scripts to parse LoCoMo JSON data containing multi-session dialogues. Each sample is isolated through peer memory to prevent cross-contamination during evaluation [benchmark/locomo/vikingbot/import_to_ov.py:175-194](), [benchmark/locomo/openclaw/eval.py:178-195]().
*   **Evaluation Modes**: Supports multiple integration paths including `vikingbot` (standard agent mode), `openclaw` (plugin-based mode), and `hermes` (agent suite) [benchmark/locomo/README.md:34-182](), [benchmark/locomo/vikingbot/run_full_eval.sh:1-16]().
*   **Metric Collection**: Automatically calculates Accuracy, Average Time Cost, and detailed Token Usage including VLM, Embedding, and LLM reasoning tokens [benchmark/locomo/vikingbot/stat_judge_result.py:134-167](), [benchmark/locomo/openclaw/stat_judge_result.py:136-157]().
*   **Baselines**: Provides comparison scripts and run configurations for other memory systems including `mem0`, `Supermemory`, and `Hermes` [benchmark/locomo/README.md:26-29]().

For implementation details on data importing and scoring, see [LoCoMo Long-Term Memory Benchmark](#11.1).

---

### TAU2, RAG, and Other Benchmarks
Beyond conversational memory, OpenViking is evaluated on agent trajectory and retrieval-augmented generation (RAG) tasks.

*   **TAU2 Benchmark**: Evaluates agent trajectories and decision-making context within complex environments.
*   **RAG Evaluation**: Focuses on retrieval quality using datasets like SyllabusQA, Qasper, and FinanceBench. It tests the system's ability to navigate hierarchical structures using L0 (Abstract), L1 (Overview), and L2 (Full Content) levels.
*   **Skills Bench**: Specifically evaluates the system's ability to manage and retrieve tool/skill definitions for agents, ensuring proper tool selection from the memory store [benchmark/skillsbench/skill_bench_eval.py:1-10]().

For configuration and execution guides, see [TAU2, RAG, and Other Benchmarks](#11.2).

---

### Evaluation Infrastructure
The benchmark suite relies on several utility scripts to ensure consistent results:

| Script | Purpose |
| :--- | :--- |
| `import_to_ov.py` | Maps LoCoMo samples to OpenViking memory spaces, handling memory isolation by directing sample-specific data to peer memory instead of global user memory [benchmark/locomo/vikingbot/import_to_ov.py:175-194](). |
| `run_eval.py` | Executes QA pairs by extracting evidence from session history and generating agent responses [benchmark/locomo/vikingbot/run_eval.py:191-212](). |
| `judge.py` | Uses a "Judge LLM" (defaulting to `doubao-seed-2-0-pro-260215`) to score agent responses against ground truth using a JSON-based grading prompt [benchmark/locomo/vikingbot/judge.py:24-79](). |
| `stat_judge_result.py` | Generates summary tables of accuracy, latency, and token efficiency for both QA and Import phases [benchmark/locomo/vikingbot/stat_judge_result.py:134-167](), [benchmark/locomo/openclaw/stat_judge_result.py:160-192](). |

**Component Interaction Diagram**
This diagram maps the evaluation script logic to the internal OpenViking client and session components.

```mermaid
graph LR
    subgraph "Benchmark Scripts"
        Eval["run_eval.py"]
        Judge["judge.py"]
        Importer["import_to_ov.py"]
    end

    subgraph "OpenViking Client SDK"
        Client["AsyncOpenViking / SyncOpenViking"]
    end

    subgraph "Core Service Entities"
        Session["SessionService"]
        Resource["ResourceService"]
        Search["SearchService"]
        VLMAdapter[("VLMProviderAdapter")]
    end

    subgraph "Data Storage"
        VDB["VikingVectorIndexBackend"]
        FS["VikingFS"]
    end

    Importer --> Client
    Eval --> Client
    Client --> Session
    Client --> Resource
    Client --> Search
    Session --> VDB
    Resource --> FS
    Search --> VDB
    Eval --> VLMAdapter
    Judge --> VLMAdapter
```
Sources: [benchmark/locomo/vikingbot/import_to_ov.py:34-34](), [benchmark/locomo/vikingbot/run_eval.py:7-13](), [benchmark/locomo/vikingbot/judge.py:11-17](), [bot/vikingbot/providers/vlm_adapter.py:31-32]()

---

### Sub-pages
*   **[LoCoMo Long-Term Memory Benchmark](#11.1)**: Dataset format, import pipeline, QA evaluation, LLM judge scoring, result statistics, and comparison against mem0/Supermemory/Hermes baselines.
*   **[TAU2, RAG, and Other Benchmarks](#11.2)**: TAU2 agent trajectory benchmark, RAG retrieval quality benchmarks (LoCoMo, SyllabusQA, Qasper, FinanceBench adapters), LongMemEval, and skills bench: configuration, evaluation scripts, metrics, and how to run evaluations against OpenViking.

---

