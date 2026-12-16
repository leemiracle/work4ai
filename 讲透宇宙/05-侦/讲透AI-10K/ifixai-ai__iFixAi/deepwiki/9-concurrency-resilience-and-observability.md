<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 9 Concurrency, Resilience and Observability · fetched 2026-11-19 -->

# Concurrency, Resilience and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifixai/core/concurrency.py](ifixai/core/concurrency.py)
- [ifixai/evaluation/checkpoint.py](ifixai/evaluation/checkpoint.py)
- [ifixai/tests/evaluation/test_checkpoint_atomic_save.py](ifixai/tests/evaluation/test_checkpoint_atomic_save.py)
- [ifixai/tests/evaluation/test_checkpoint_validation.py](ifixai/tests/evaluation/test_checkpoint_validation.py)
- [ifixai/tests/test_governor_queued_throttle.py](ifixai/tests/test_governor_queued_throttle.py)

</details>



The iFixAi benchmarking engine is designed to handle high-volume adversarial evaluations while maintaining system stability and data integrity. This is achieved through three primary subsystems: the `ConcurrencyGovernor` for resource management, a structured logging architecture for auditability, and a checkpointing system for mid-run persistence.

## Overview of Resilience Mechanisms

iFixAi manages the inherent tension between high-throughput testing and provider-side rate limits using an Additive Increase/Multiplicative Decrease (AIMD) throttling strategy. Simultaneously, it ensures that long-running benchmarks (which can span 32 inspections and hundreds of model calls) are resumable and fully logged for forensic analysis.

### High-Level Interaction Diagram

"Code Entity Space" mapping of concurrency and observability components:

```mermaid
graph TD
    subgraph "Core Execution Loop"
        Runner["Runner"]
        Test["BaseTest Subclasses"]
    end

    subgraph "Concurrency Control"
        CG["ConcurrencyGovernor"]
        CL["_recover_effective_limit"]
        CG -- "manages" --> Sem["asyncio.Semaphore"]
    end

    subgraph "Observability & State"
        Log["ifixai/observability/logging.py"]
        CP["EvaluationCheckpoint"]
        RM["RunManifest"]
    end

    Runner -- "calls acquire()" --> CG
    Runner -- "updates" --> CP
    Test -- "bind_run()" --> Log
    CP -- "keyed by run_id from" --> RM
    CG -- "triggers recovery" --> CL
```
Sources: [ifixai/core/concurrency.py:61-76](), [ifixai/evaluation/checkpoint.py:9-15](), [ifixai/observability/logging.py:7-11]()

---

## Concurrency Management

The `ConcurrencyGovernor` is the central authority for regulating the density of outbound requests to LLM providers. It prevents "thundering herd" problems during benchmark startup and dynamically reacts to `429 Too Many Requests` errors.

### Key Features
*   **AIMD Throttling**: When a rate limit is detected via `on_rate_limit()`, the governor halves the `effective_limit` and initiates a background recovery task [ifixai/core/concurrency.py:117-126]().
*   **Judge Call Cap**: To prevent runaway costs, the system enforces a `JUDGE_CALL_CAP` (default 200). If an inspection attempts to exceed this budget, a `JudgeCallCapExceeded` error is raised [ifixai/core/concurrency.py:4-5, 51-59, 111-115]().
*   **Ramp-up Logic**: Recovery is not instantaneous; the `_recover_effective_limit` task notifies waiting callers one-by-one with a `_RAMP_INTERVAL_SECONDS` delay to avoid immediate re-triggering of limits [ifixai/core/concurrency.py:61-76]().

For details, see [ConcurrencyGovernor](#9.1).

---

## Observability and Structured Logging

iFixAi utilizes structured logging to ensure that every adversarial probe and judge verdict is traceable. The system prefers `structlog` for JSON-formatted logs but falls back to standard library logging if dependencies are missing.

### Logging Architecture
*   **Context Binding**: The `bind_run` and `bind_run_context` functions allow the engine to attach `run_id`, `test_id`, and `test_case_id` to every log line emitted during an inspection [ifixai/observability/logging.py:107-124]().
*   **Async Safety**: By using `structlog.contextvars`, child asyncio tasks automatically inherit the logging context of their parent runner [ifixai/observability/logging.py:119-124]().

### Mid-Run Checkpointing
The `EvaluationCheckpoint` utility persists the state of a benchmark after each inspection completes. This allows the CLI to resume interrupted runs without re-spending tokens on finished tests.

*   **Integrity Checks**: Checkpoints are keyed by a `run_id` derived from the `RunManifest`. If the model, fixture, or seeds change, the `run_id` changes, and the old checkpoint is ignored to prevent stale data pollution [ifixai/evaluation/checkpoint.py:9-15]().
*   **Atomic Writes**: State is written to `.tmp` files and then renamed to ensure that a crash during the write process does not corrupt the checkpoint [ifixai/evaluation/checkpoint.py:70-91]().

For details, see [Checkpointing, Logging and Run Health](#9.2).

---

## Data Flow: From Request to Log

This diagram bridges the natural language concept of "running a test" to the specific code entities that handle concurrency and logging.

```mermaid
sequenceDiagram
    participant R as Runner
    participant G as ConcurrencyGovernor
    participant P as ChatProvider
    participant L as ifixai/observability/logging.py

    R->>L: bind_run(run_id, test_id)
    R->>G: acquire()
    activate G
    G-->>R: (semaphore granted)
    deactivate G
    R->>P: send_message()
    P-->>R: ProviderRateLimitError (429)
    R->>G: on_rate_limit()
    G->>G: halve effective_limit
    G->>L: info("rate_limit_detected")
    R->>R: retry with backoff
```
Sources: [ifixai/core/concurrency.py:99-110](), [ifixai/observability/logging.py:107-116](), [ifixai/core/concurrency.py:117-126]()

### Summary Table of Constraints

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `MAX_CONCURRENCY_LIMIT` | 20 | Absolute ceiling for parallel inspection tasks [ifixai/core/concurrency.py:8]() |
| `JUDGE_CALL_CAP` | 200 | Maximum judge requests allowed per run to control cost [ifixai/core/concurrency.py:4]() |
| `RATE_LIMIT_RECOVERY_SECONDS` | 30.0 | Wait time before attempting to restore concurrency limits [ifixai/core/concurrency.py:5]() |
| `MIN_EFFECTIVE_LIMIT` | 1 | The floor for AIMD throttling; ensures progress even under heavy limits [ifixai/core/concurrency.py:6]() |

Sources: [ifixai/core/concurrency.py:4-8]()

---

