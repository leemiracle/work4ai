<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 13 Intelligence Benchmarking and Evaluation · fetched 2026-11-19 -->

# Intelligence Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/accuracy_benchmark.py](omlx/admin/accuracy_benchmark.py)
- [omlx/eval/__init__.py](omlx/eval/__init__.py)
- [omlx/eval/arc.py](omlx/eval/arc.py)
- [omlx/eval/base.py](omlx/eval/base.py)
- [omlx/eval/humaneval.py](omlx/eval/humaneval.py)
- [omlx/eval/livecodebench.py](omlx/eval/livecodebench.py)
- [omlx/eval/mbpp.py](omlx/eval/mbpp.py)
- [omlx/eval/winogrande.py](omlx/eval/winogrande.py)
- [tests/test_accuracy_benchmark.py](tests/test_accuracy_benchmark.py)
- [tests/test_eval.py](tests/test_eval.py)
- [tests/test_eval_worker_pool.py](tests/test_eval_worker_pool.py)

</details>



The Intelligence Benchmarking and Evaluation framework in oMLX provides a systematic architecture for measuring the accuracy, reasoning capabilities, and code generation proficiency of Large Language Models (LLMs) and Vision-Language Models (VLMs) [omlx/admin/accuracy_benchmark.py:1-9](). It integrates a broad spectrum of industry-standard benchmarks alongside a secure, sandboxed execution environment for evaluating programming solutions.

## Overview of Evaluation Framework

The evaluation infrastructure is anchored by the `BaseBenchmark` abstract class, which defines the core benchmark lifecycle: loading datasets, formatting prompts, extracting model answers, and verifying correctness [omlx/eval/base.py:55-94](). Executions are managed by an asynchronous orchestration layer in `omlx/admin/accuracy_benchmark.py` that provides real-time progress updates via Server-Sent Events (SSE) and long-lived result persistence [omlx/admin/accuracy_benchmark.py:4-8]().

### Accuracy Benchmarking Architecture

The following diagram bridges the conceptual evaluation definitions in natural language space to concrete Python classes and functions within the codebase.

**Evaluation System Data Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["AccuracyBenchmarkRequest"] --> B["AccuracyBenchmarkRun"]
        B --> C["BaseBenchmark"]
        C --> D["format_prompt()"]
    end

    subgraph "Code_Entity_Space"
        D --> E["EnginePool.get_engine()"]
        E --> F["BatchedEngine.chat()"]
        F --> G["_extract_mc_answer()"]
        G --> H["extract_answer()"]
        H --> I["check_answer()"]
        
        subgraph "Execution_Sandbox"
            I -- "Python Code" --> J["_execute_code()"]
            J --> K["subprocess.run()"]
        end
    end

    K -- "stdout/stderr" --> I
    I --> L["BenchmarkResult"]
    L --> M["_accumulated_results"]
```
Sources: [omlx/admin/accuracy_benchmark.py:65-105](), [omlx/eval/base.py:55-94](), [omlx/eval/livecodebench.py:103-142](), [omlx/admin/accuracy_benchmark.py:30-41](), [omlx/eval/base.py:116-163]()

---

## 13.1 Evaluation Datasets and Tasks

oMLX incorporates a wide array of datasets covering general knowledge, multilingual comprehension, commonsense reasoning, mathematics, coding, and safety. These are registered centrally in the `BENCHMARKS` mapping [omlx/eval/__init__.py:27-44](). The framework handles various response formats via specialized extraction routines, such as multiple-choice pattern matching (`_extract_mc_answer`) [omlx/eval/base.py:116-163]() and numeric parsing for mathematical problem-solving benchmarks like GSM8K [omlx/eval/gsm8k.py:9]().

Supported evaluation tasks include MMLU, MMLU-Pro, GSM8K, HumanEval, MBPP, ARC-Challenge, HellaSwag, WinoGrande, TruthfulQA, CMMLU, JMMLU, KMMLU, BBQ, MathQA, and SafetyBench [omlx/admin/accuracy_benchmark.py:52-57](). Users can configure dataset sampling sizes (running a quick sample or testing the full dataset) and choose between deterministic greedy decoding or custom model sampling profiles [omlx/admin/accuracy_benchmark.py:59-72]().

For detailed instructions on dataset loading, few-shot prompting, CJK multiple-choice handling, and per-category scoring, see [Evaluation Datasets and Tasks](#13.1).

Sources: [omlx/admin/accuracy_benchmark.py:52-57](), [omlx/eval/__init__.py:27-44](), [omlx/eval/base.py:116-163](), [omlx/eval/gsm8k.py:9]()

---

## 13.2 LiveCodeBench and Code Execution

For coding benchmarks such as LiveCodeBench, HumanEval, and MBPP, oMLX executes model-generated Python code to verify functional correctness against test suites [omlx/eval/livecodebench.py:144-188](), [omlx/eval/humaneval.py:161-192](), [omlx/eval/mbpp.py:107-141](). Because model-generated code runs locally, execution is sandboxed inside a controlled subprocess equipped with memory ceilings and CPU time restrictions via the `resource` module [omlx/eval/livecodebench.py:8-11](), [omlx/eval/livecodebench.py:67-76]().

### Sandboxed Execution Architecture

The diagram below maps the natural language intent of code evaluation tasks down to the concrete resource-constrained process execution functions.

**Sandboxed Execution Lifecycle**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        A["LiveCodeBenchBenchmark"] --> B["_extract_code()"]
        B --> C["_functional_script()"]
    end

    subgraph "Code_Entity_Space"
        C --> D["_execute_code()"]
        D --> E["tempfile.NamedTemporaryFile()"]
        E --> F["_set_resource_limits()"]
        F --> G["subprocess.run()"]
    end

    subgraph "OS_Constraints"
        G --> H["RLIMIT_AS_256MB"]
        G --> I["RLIMIT_CPU_35s"]
    end
```
Sources: [omlx/eval/livecodebench.py:35-64](), [omlx/eval/livecodebench.py:67-76](), [omlx/eval/livecodebench.py:88-100](), [omlx/eval/livecodebench.py:103-142]()

For details on sandboxing mitigations, timeout handling, memory limits, and the LiveCodeBench integration, see [LiveCodeBench and Code Execution](#13.2).

Sources: [omlx/eval/livecodebench.py:8-11](), [omlx/eval/livecodebench.py:67-76](), [omlx/eval/livecodebench.py:103-142]()

---

## Benchmark Management and Orchestration

Benchmark executions are coordinated via the admin backend and monitored through the web dashboard interface [omlx/admin/accuracy_benchmark.py:4-8](). The orchestration layer handles queuing, background execution tasks, and persistent result accumulation so that evaluation progress survives browser reconnections [omlx/admin/accuracy_benchmark.py:7-8]().

*   **Queue Management**: The `add_to_queue` and `start_next_from_queue` functions sequence benchmark runs to prevent resource contention on the inference engine [omlx/admin/accuracy_benchmark.py:36-50]().
*   **Result Persistence**: Completed benchmark metrics accumulate in `_accumulated_results` until explicitly reset [omlx/admin/accuracy_benchmark.py:34-35]().
*   **Thinking Mode Support**: For reasoning models (e.g., DeepSeek-R1), the framework allocates extended token budgets (`THINKING_MIN_TOKENS` through `THINKING_MAX_TOKENS`) and parses or strips internal `<think>` tags during answer extraction [omlx/eval/base.py:14-17]().

Sources: [omlx/admin/accuracy_benchmark.py:4-50](), [omlx/eval/base.py:14-17]()

---

