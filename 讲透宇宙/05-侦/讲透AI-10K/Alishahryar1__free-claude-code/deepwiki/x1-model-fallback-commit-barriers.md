<!-- source: DeepWiki mcp.deepwiki.com · repo Alishahryar1/free-claude-code · extra page Model Fallback & Commit Barriers · fetched 2026-11-19 -->

# Model Fallback & Commit Barriers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/application/model_fallback/__init__.py](src/free_claude_code/application/model_fallback/__init__.py)
- [src/free_claude_code/application/model_fallback/decision.py](src/free_claude_code/application/model_fallback/decision.py)
- [src/free_claude_code/application/model_fallback/runner.py](src/free_claude_code/application/model_fallback/runner.py)
- [src/free_claude_code/application/model_fallback/traces.py](src/free_claude_code/application/model_fallback/traces.py)
- [src/free_claude_code/application/model_fallback/types.py](src/free_claude_code/application/model_fallback/types.py)
- [src/free_claude_code/providers/recovery_policy/__init__.py](src/free_claude_code/providers/recovery_policy/__init__.py)
- [src/free_claude_code/providers/recovery_policy/decision.py](src/free_claude_code/providers/recovery_policy/decision.py)
- [src/free_claude_code/providers/recovery_policy/timing.py](src/free_claude_code/providers/recovery_policy/timing.py)
- [tests/api/test_hidden_stream_retries.py](tests/api/test_hidden_stream_retries.py)
- [tests/api/test_midstream_model_fallback.py](tests/api/test_midstream_model_fallback.py)
- [tests/application/test_model_candidate_execution.py](tests/application/test_model_candidate_execution.py)
- [tests/application/test_model_fallback_decision.py](tests/application/test_model_fallback_decision.py)
- [tests/application/test_model_fallback_decisions.py](tests/application/test_model_fallback_decisions.py)
- [tests/providers/test_lmstudio_prepared_guard.py](tests/providers/test_lmstudio_prepared_guard.py)
- [tests/providers/test_recovery_failure_transitions.py](tests/providers/test_recovery_failure_transitions.py)
- [tests/providers/test_recovery_policy.py](tests/providers/test_recovery_policy.py)

</details>



## Purpose & Scope
This page details the implementation of the `model_fallback` package (`src/free_claude_code/application/model_fallback/`), which manages model resilience through ordered candidate execution, pure fallback decision logic, commit-barrier semantics, hidden stream retries, and midstream fallback continuation behavior.

---

## 1. Fallback Package Architecture & Data Flow
The fallback system orchestrates sequential attempts across a prioritized tuple of `ProviderModelCandidate` targets. When an active model candidate fails mid-stream or during opening, the runner evaluates whether content has been released to the client (the commit barrier), computes a recovery seed, and transitions to the next available provider model.

Diagram 1 bridges the natural language concept of model switching to code entities:

```mermaid
graph TD
    A["IncomingRequest"] --> B["stream_model_candidates"]
    B --> C["open_candidate"]
    C --> D["ProviderStream"]
    D --> E{"Chunk Yielded or Error?"}
    E -->|"Chunk & No Commit"| F["release_content / commit_barrier"]
    E -->|"ExecutionFailure"| G["next_step"]
    G --> H["FallbackStep: Fail / Handoff / Fallback"]
    H -->|"Fallback"| I["ContinuationSeed"]
    I --> B
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/free_claude_code/application/model_fallback/runner.py:20-129](), [src/free_claude_code/application/model_fallback/decision.py:49-85]()*

---

## 2. Decision Logic & State Machine
The core routing and recovery decision engine resides in `decision.py`. The pure function `next_step` evaluates a candidate failure against the delivery state, checking whether content has been released and whether a continuation seed exists.

```mermaid
stateDiagram-v2
    [*] --> EvaluateFailure
    EvaluateFailure --> CheckContext: "CandidateFailure has stream_context"
    CheckContext --> AssessRecovery: "assess_recovery()"
    AssessRecovery --> Fail: "Action is STOP"
    AssessRecovery --> Handoff: "Action is HANDOFF"
    AssessRecovery --> Fallback: "Action is CONTINUE or RESTART"
    EvaluateFailure --> CheckOutput: "No stream_context"
    CheckOutput --> Fail: "Content released & candidate produced output"
    CheckOutput --> Fallback: "Silent continuation / no output"
```
*Sources: [src/free_claude_code/application/model_fallback/decision.py:49-85](), [tests/application/test_model_fallback_decision.py:154-164]()*

The `next_step` function returns one of three discrete step types defined in `decision.py`:
* `Fail()`: Raises the underlying `ExecutionFailure` to the client [src/free_claude_code/application/model_fallback/decision.py:28-29]().
* `Handoff()`: Terminates the response gracefully so the client can act on already-released tool calls [src/free_claude_code/application/model_fallback/decision.py:33-35]().
* `Fallback(seed, action, reason)`: Proceeds to the next candidate model using the provided `ContinuationSeed` and `RecoveryAction` [src/free_claude_code/application/model_fallback/decision.py:38-44]().

*Sources: [src/free_claude_code/application/model_fallback/decision.py:27-46]()*

---

## 3. Midstream Fallback & Continuation Semantics
When a model fails *after* streaming partial text or reasoning blocks, the application must avoid repeating already delivered tokens to the user while maintaining conversational integrity. 

1. **Prefix Capture**: `StreamDeliveryState` tracks the accumulated text and tool state delivered to the client via a bound prefix callback [tests/application/test_model_fallback_decisions.py:90-108]().
2. **Continuation Seeding**: Upon failure, a `ContinuationSeed` is generated containing the delivered message prefix [src/free_claude_code/core/stream_recovery/__init__.py]().
3. **Candidate Handoff**: The subsequent model is opened with the continuation seed injected into its request history, allowing it to seamlessly resume generation where the failed model stopped [tests/api/test_midstream_model_fallback.py:33-61]().

*Sources: [tests/api/test_midstream_model_fallback.py:33-62](), [src/free_claude_code/application/model_fallback/runner.py:111-128]()`

---

## 4. Commit-Barrier & Hidden Stream Retries
To prevent duplicate side-effects (such as executing partial tool calls twice), the package enforces a **commit barrier**. 

* **Pre-Commit Retries**: Before any chunk is successfully yielded to the client (`candidate_committed = False`), an upstream stream failure triggers a transparent, hidden retry of the identical generation or switches candidates without leaking partial output [src/free_claude_code/application/model_fallback/runner.py:45-77]().
* **Post-Commit Lockout**: Once content or a tool call is yielded past the commit barrier, hidden physical retries within the same provider instance are restricted if they violate safety constraints, relying instead on explicit midstream model fallback [tests/api/test_hidden_stream_retries.py:52-68]().

Diagram 2 illustrates the Commit Barrier interaction:

```mermaid
graph TD
    A["Candidate Stream Open"] --> B{"First Chunk Yielded?"}
    B -->|"No"| C["Commit Barrier: Uncommitted (Hidden Retries Allowed)"]
    B -->|"Yes"| D["Commit Barrier: Committed (Public Delivery Active)"]
    C --> E["Failure -> Transparent Physical Retry"]
    D --> F["Failure -> Midstream Fallback / Handoff via next_step"]
    
    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/free_claude_code/application/model_fallback/runner.py:45-77](), [tests/api/test_hidden_stream_retries.py:52-68]()*

---

## 5. Tracing & Observability
The fallback runner emits structured trace events via `loguru` to monitor provider resilience and routing decisions.

* `free_claude_code.model_fallback.started`: Emitted when a candidate fails and a fallback transition is initiated, capturing the failed target, selected target, recovery action, and reason [src/free_claude_code/application/model_fallback/runner.py:118-129]().
* `free_claude_code.model_fallback.selected`: Emitted when a fallback candidate successfully passes the commit barrier and begins yielding chunks [src/free_claude_code/application/model_fallback/runner.py:68-76]().

*Sources: [src/free_claude_code/application/model_fallback/runner.py:68-76](), [src/free_claude_code/application/model_fallback/runner.py:118-129](), [src/free_claude_code/application/model_fallback/traces.py]()`

---

