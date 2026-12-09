<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 18 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/benchmarks/deep_swe.md](docs/en/benchmarks/deep_swe.md)
- [docs/en/benchmarks/gdpval.md](docs/en/benchmarks/gdpval.md)
- [docs/en/benchmarks/locomo.md](docs/en/benchmarks/locomo.md)
- [docs/en/benchmarks/longmemeval.md](docs/en/benchmarks/longmemeval.md)
- [docs/en/benchmarks/mcp_atlas.md](docs/en/benchmarks/mcp_atlas.md)
- [docs/en/benchmarks/swe_bench_multilingual_agentic.md](docs/en/benchmarks/swe_bench_multilingual_agentic.md)
- [docs/en/get_started/basic_usage.md](docs/en/get_started/basic_usage.md)
- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/en/get_started/supported_dataset/agent.md](docs/en/get_started/supported_dataset/agent.md)
- [docs/en/third_party/swe_bench.md](docs/en/third_party/swe_bench.md)
- [docs/en/user_guides/stress_test/examples.md](docs/en/user_guides/stress_test/examples.md)
- [docs/en/user_guides/stress_test/parameters.md](docs/en/user_guides/stress_test/parameters.md)
- [docs/en/user_guides/stress_test/quick_start.md](docs/en/user_guides/stress_test/quick_start.md)
- [docs/zh/benchmarks/browsecomp.md](docs/zh/benchmarks/browsecomp.md)
- [docs/zh/benchmarks/deep_swe.md](docs/zh/benchmarks/deep_swe.md)
- [docs/zh/benchmarks/gdpval.md](docs/zh/benchmarks/gdpval.md)
- [docs/zh/benchmarks/mcp_atlas.md](docs/zh/benchmarks/mcp_atlas.md)
- [docs/zh/benchmarks/swe_bench_multilingual_agentic.md](docs/zh/benchmarks/swe_bench_multilingual_agentic.md)
- [docs/zh/get_started/basic_usage.md](docs/zh/get_started/basic_usage.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [docs/zh/get_started/supported_dataset/agent.md](docs/zh/get_started/supported_dataset/agent.md)
- [docs/zh/third_party/swe_bench.md](docs/zh/third_party/swe_bench.md)
- [docs/zh/user_guides/stress_test/examples.md](docs/zh/user_guides/stress_test/examples.md)
- [docs/zh/user_guides/stress_test/parameters.md](docs/zh/user_guides/stress_test/parameters.md)
- [docs/zh/user_guides/stress_test/quick_start.md](docs/zh/user_guides/stress_test/quick_start.md)
- [evalscope/agent/strategies/swe_bench/_observation.py](evalscope/agent/strategies/swe_bench/_observation.py)
- [evalscope/api/mixin/llm_judge_mixin.py](evalscope/api/mixin/llm_judge_mixin.py)
- [evalscope/api/model/generate_config.py](evalscope/api/model/generate_config.py)
- [evalscope/api/model/model.py](evalscope/api/model/model.py)
- [evalscope/api/model/model_output.py](evalscope/api/model/model_output.py)
- [evalscope/arguments.py](evalscope/arguments.py)
- [evalscope/benchmarks/_meta/deep_swe.json](evalscope/benchmarks/_meta/deep_swe.json)
- [evalscope/benchmarks/_meta/gdpval.json](evalscope/benchmarks/_meta/gdpval.json)
- [evalscope/benchmarks/_meta/mcp_atlas.json](evalscope/benchmarks/_meta/mcp_atlas.json)
- [evalscope/benchmarks/_meta/swe_bench_multilingual_agentic.json](evalscope/benchmarks/_meta/swe_bench_multilingual_agentic.json)
- [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py](evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py)
- [evalscope/benchmarks/claw_eval/claw_eval_adapter.py](evalscope/benchmarks/claw_eval/claw_eval_adapter.py)
- [evalscope/benchmarks/deep_swe/__init__.py](evalscope/benchmarks/deep_swe/__init__.py)
- [evalscope/benchmarks/deep_swe/deep_swe_adapter.py](evalscope/benchmarks/deep_swe/deep_swe_adapter.py)
- [evalscope/benchmarks/deep_swe/requirements.txt](evalscope/benchmarks/deep_swe/requirements.txt)
- [evalscope/benchmarks/deep_swe/utils.py](evalscope/benchmarks/deep_swe/utils.py)
- [evalscope/benchmarks/gdpval/gdpval_adapter.py](evalscope/benchmarks/gdpval/gdpval_adapter.py)
- [evalscope/benchmarks/mcp_atlas/metadata.py](evalscope/benchmarks/mcp_atlas/metadata.py)
- [evalscope/benchmarks/toolathlon/toolathlon_adapter.py](evalscope/benchmarks/toolathlon/toolathlon_adapter.py)
- [evalscope/config.py](evalscope/config.py)
- [evalscope/constants.py](evalscope/constants.py)
- [evalscope/evaluator/evaluator.py](evalscope/evaluator/evaluator.py)
- [evalscope/models/openai_compatible.py](evalscope/models/openai_compatible.py)
- [evalscope/models/utils/openai.py](evalscope/models/utils/openai.py)
- [evalscope/models/utils/openai_responses.py](evalscope/models/utils/openai_responses.py)
- [evalscope/perf/arguments.py](evalscope/perf/arguments.py)
- [evalscope/perf/benchmark.py](evalscope/perf/benchmark.py)
- [evalscope/perf/core/http_client.py](evalscope/perf/core/http_client.py)
- [evalscope/perf/main.py](evalscope/perf/main.py)
- [evalscope/perf/plugin/api/openai_api.py](evalscope/perf/plugin/api/openai_api.py)
- [evalscope/perf/plugin/datasets/__init__.py](evalscope/perf/plugin/datasets/__init__.py)
- [evalscope/perf/utils/benchmark_util.py](evalscope/perf/utils/benchmark_util.py)
- [evalscope/perf/utils/db_util.py](evalscope/perf/utils/db_util.py)
- [evalscope/perf/utils/local_server.py](evalscope/perf/utils/local_server.py)
- [evalscope/perf/utils/rich_display.py](evalscope/perf/utils/rich_display.py)
- [evalscope/report/report.py](evalscope/report/report.py)
- [evalscope/utils/argument_utils.py](evalscope/utils/argument_utils.py)
- [evalscope/utils/function_utils.py](evalscope/utils/function_utils.py)
- [pyproject.toml](pyproject.toml)
- [tests/api/test_gdpval_benchmark.py](tests/api/test_gdpval_benchmark.py)
- [tests/benchmark/test_agent.py](tests/benchmark/test_agent.py)
- [tests/benchmark/test_deep_swe.py](tests/benchmark/test_deep_swe.py)
- [tests/models/test_openai_stream_retry.py](tests/models/test_openai_stream_retry.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout EvalScope. It serves as a technical reference for engineers to understand the implementation and data flow of the system.

## Core Evaluation Concepts

### TaskConfig
The central configuration object for an evaluation task. It encapsulates model details, dataset selections, generation parameters, and execution environment settings. It is implemented as a Pydantic-based dataclass for validation.
*   **Implementation**: `TaskConfig` in [evalscope/config.py:114-224]().
*   **Key Fields**: `model`, `datasets`, `eval_type`, `eval_backend`, `generation_config`.
*   **Initialization**: Handles legacy field migration for sandboxes and default generation settings [evalscope/config.py:55-112]().

### DefaultEvaluator
The primary orchestrator for the evaluation lifecycle. It handles dataset loading, model invocation (inference), and the subsequent review/scoring phases.
*   **Implementation**: `DefaultEvaluator` in [evalscope/evaluator/evaluator.py:89-146]().
*   **Unified Pool**: Subsets are merged into a single work pool to prevent slow subsets from blocking others [evalscope/evaluator/evaluator.py:151-155]().
*   **Lifecycle**: Orchestrates `_collect_work_items`, `_run_pool`, and `_aggregate_scores` [evalscope/evaluator/evaluator.py:147-186]().

### DataAdapter
An abstraction layer that translates raw benchmark data into a standardized `Sample` format for the model and maps model outputs back to scores.
*   **Implementation**: Base class `DataAdapter` and `DefaultDataAdapter` in `evalscope/api/benchmark/`.
*   **Key Methods**: `record_to_sample` (converts raw data to model input) and `match_score` (calculates score for a prediction).
*   **Specialized Adapters**: `AudioLanguageAdapter` for multimodal audio tasks and `FunctionCallAdapter` for tool-use benchmarks [README.md:78-82]().

### LLM-as-a-Judge
A pattern where a secondary LLM (the "Judge") is used to evaluate the quality or correctness of the primary model's output, especially for open-ended or complex reasoning tasks.
*   **Configuration**: Controlled via `judge_strategy` and `judge_model_args` in `TaskConfig` [evalscope/config.py:192-195]().
*   **Strategies**: `AUTO`, `LLM`, `RULE`, `LLM_RECALL` [evalscope/constants.py:10]().

### Sandbox
An isolated execution environment used to run code generated by the model for benchmarks like HumanEval or SWE-bench.
*   **Implementation**: `SandboxTaskConfig` in [evalscope/config.py:81-112]().
*   **Engines**: Supports `docker` and `volcengine` (aliased via `resolve_engine`) [evalscope/config.py:96-98]().

**Sources**: [evalscope/config.py:55-224](), [evalscope/evaluator/evaluator.py:89-181](), [evalscope/constants.py:10](), [README.md:78-86]()

---

## Agent and Multi-Turn Concepts

### AgentLoop
A controlled multi-turn execution environment where an agent model interacts with tools and a sandbox to solve complex tasks.
*   **Native Mode**: Driven by `NativeAgentConfig` with pluggable strategies like `function_calling` or `react` [README.md:40](), [evalscope/config.py:11]().
*   **AgentTrace**: A detailed recording of every step (thought, tool call, observation) taken by the agent, visualizable in the dashboard [README.md:84-86]().

### External Agent Bridge
A protocol translation layer that allows EvalScope to evaluate off-the-shelf agent CLIs (e.g., Claude Code, Codex) by intercepting and forwarding their LLM traffic.
*   **Configuration**: `ExternalAgentConfig` defines the bridge mode and runner registration [evalscope/config.py:10](), [evalscope/config.py:30]().
*   **Functionality**: Transparently records interactions as `agent_trace` while the CLI runs in its native environment [README.md:84]().

### MCP (Model Context Protocol)
A standard protocol for connecting LLMs to external tools. EvalScope supports any `NativeAgentConfig`-driven benchmark plugging into MCP servers (stdio/HTTP/SSE).
*   **Usage**: Enables tools like web search or GitHub access without per-benchmark wiring [README.md:83]().

### Pier API
Internal infrastructure for managing tool calls and environment interactions within the agent loop, often associated with the `EnclaveAgentEnvironment` [evalscope/config.py:82-91]().

**Sources**: [README.md:40-86](), [evalscope/config.py:10-32]()

---

## Performance Testing (Perf) Concepts

### Closed-Loop Mode
The default stress testing mode where the system maintains a fixed number of concurrent requests. A new request is only dispatched after a previous one completes (backpressure).
*   **Control**: Managed by the `--parallel` parameter [evalscope/perf/arguments.py:91]().
*   **Strategy**: Implemented via `ClosedLoopStrategy` [evalscope/perf/benchmark.py:150]().

### Open-Loop Mode
A stress testing mode where requests are dispatched according to a scheduled arrival rate (Poisson process), regardless of whether previous requests have finished.
*   **Control**: Enabled via `--open-loop` and configured with `--rate` [evalscope/perf/arguments.py:129-140]().
*   **Strategy**: Implemented via `OpenLoopStrategy` [evalscope/perf/benchmark.py:148]().

### TTFT (Time to First Token)
The duration between sending a request and receiving the first generated token. This is a critical metric for user experience in streaming applications.
*   **Requirement**: Requires `--stream` to be enabled [evalscope/perf/arguments.py:36]().

### SLA Auto-Tuning
A feature that automatically searches for the maximum concurrency (`parallel`) or throughput (`rate`) that a model service can handle while still meeting specific Service Level Agreement (SLA) constraints.
*   **Implementation**: Logic in `evalscope perf` [evalscope/perf/arguments.py:163-191]().
*   **Parameters**: `sla_variable`, `sla_params`, `sla_upper_bound`.

**Sources**: [evalscope/perf/arguments.py:88-191](), [evalscope/perf/benchmark.py:135-152](), [docs/en/user_guides/stress_test/parameters.md:43-51]()

---

## Benchmark Specific Terms

| Term | Benchmark Category | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **DeepSWE** | Agent / Coding | A multi-turn software engineering benchmark focusing on deep issue resolution. | [docs/en/get_started/supported_dataset/agent.md:11]() |
| **WideSearch** | Agent / Retrieval | Benchmark for evaluating long-horizon information retrieval and synthesis. | [docs/en/get_started/supported_dataset/agent.md:33]() |
| **ResearchRubrics**| Agent / Reasoning | Evaluates the model's ability to follow complex rubrics in research-oriented tasks. | [docs/en/get_started/supported_dataset/agent.md:20]() |
| **SkillsBench** | Agent / Multi-turn | A benchmark designed to test specific agentic skills across multiple turns. | [docs/en/get_started/supported_dataset/agent.md:21]() |
| **TIR-Bench** | Multimodal | Thinking-with-Images Reasoning Benchmark for VLMs. | [README.md:94]() |
| **KINA** | Knowledge / VLM | Knowledge-Intensive Multimodal QA benchmark. | [README.md:77]() |
| **ArXivRollBench** | Specialized LLM | Long-context benchmark based on ArXiv paper rolling windows. | [README.md:79]() |
| **TAU-bench** | Agent / FC | A series of benchmarks (`tau`, `tau2`, `tau3`) for tool-use in domains like banking and retail. | [docs/en/get_started/supported_dataset/agent.md:27-29]() |

**Sources**: [docs/en/get_started/supported_dataset/agent.md](), [README.md:77-94]()

---

## System Architecture Mapping

### Evaluation Data Flow Diagram
"Evaluation Data Flow: From TaskConfig to Report"
```mermaid
graph TD
    subgraph "Input Layer"
        A["TaskConfig [evalscope/config.py]"] --> B["DefaultEvaluator [evalscope/evaluator/evaluator.py]"]
    end

    subgraph "Core Processing"
        B --> C["DataLoader [evalscope/api/dataset/loader.py]"]
        B --> D["DataAdapter [evalscope/api/benchmark/adapters/default_data_adapter.py]"]
        B --> E["LazyModel [evalscope/api/model/lazy_model.py]"]
    end

    subgraph "Execution Environment"
        E --> F{"eval_type?"}
        F -- "llm_ckpt" --> G["Transformers Inference"]
        F -- "openai_api" --> H["OpenAI ModelAPI [evalscope/api/model/model.py]"]
        F -- "agent" --> I["NativeAgentConfig [evalscope/api/agent.py]"]
    end

    subgraph "Output Layer"
        G & H & I --> J["CacheManager [evalscope/api/evaluator/cache.py]"]
        J --> K["BatchReviewer [evalscope/evaluator/batch_reviewer.py]"]
        K --> L["Report [evalscope/report/report.py]"]
    end
```
**Sources**: [evalscope/config.py:114-224](), [evalscope/evaluator/evaluator.py:147-186](), [evalscope/api/model/model.py](), [evalscope/report/report.py]()

### Performance Testing Architecture
"Performance Testing: Request Dispatch and Metrics Collection"
```mermaid
graph LR
    subgraph "Configuration"
        Arg["Arguments [evalscope/perf/arguments.py]"]
    end

    subgraph "Dispatch Logic"
        Arg --> Mode{"open_loop?"}
        Mode -- "True" --> Poisson["OpenLoopStrategy [evalscope/perf/core/strategies.py]"]
        Mode -- "False" --> Semaphore["ClosedLoopStrategy [evalscope/perf/core/strategies.py]"]
    end

    subgraph "Execution"
        Poisson & Semaphore --> Client["AioHttpClient [evalscope/perf/core/http_client.py]"]
        Client --> API["OpenaiPlugin [evalscope/perf/plugin/api/openai_api.py]"]
    end

    subgraph "Metrics Pipeline"
        API --> Collector["statistic_benchmark_metric [evalscope/perf/core/metrics_consumer.py]"]
        Collector --> DB["SQLite [evalscope/perf/utils/db_util.py]"]
    end
```
**Sources**: [evalscope/perf/arguments.py:42-191](), [evalscope/perf/benchmark.py:115-165](), [evalscope/perf/plugin/api/openai_api.py]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **VLM** | Vision Language Model | Models that process both text and images. | [evalscope/constants.py:20]() |
| **MCQ** | Multiple Choice Question | Task format where the model selects from options. | [evalscope/constants.py:20]() |
| **RPS** | Requests Per Second | A throughput metric for model services. | [evalscope/perf/arguments.py:59]() |
| **TPS** | Tokens Per Second | A throughput metric measuring generation speed. | [evalscope/perf/arguments.py:59]() |
| **SSE** | Server-Sent Events | Protocol for streaming LLM responses. | [evalscope/perf/arguments.py:36]() |
| **MCP** | Model Context Protocol | Protocol for connecting LLMs to external tools. | [README.md:83]() |
| **TTFT** | Time to First Token | Latency until the first token is generated. | [evalscope/perf/arguments.py:36]() |
| **TPOT** | Time Per Output Token | Average latency per token after the first. | [docs/en/user_guides/stress_test/parameters.md:59]() |

**Sources**: [evalscope/perf/arguments.py](), [evalscope/constants.py](), [README.md](), [docs/en/user_guides/stress_test/parameters.md]()