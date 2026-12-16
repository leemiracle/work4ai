<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 14 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/pushing-commits-to-the-repo/SKILL.md](.agents/skills/pushing-commits-to-the-repo/SKILL.md)
- [.github/workflows/compat-test.yml](.github/workflows/compat-test.yml)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [agent_docs/capability-authoring.md](agent_docs/capability-authoring.md)
- [agent_docs/concurrency.md](agent_docs/concurrency.md)
- [agent_docs/index.md](agent_docs/index.md)
- [agent_docs/review-checklist.md](agent_docs/review-checklist.md)
- [docs/code-mode.md](docs/code-mode.md)
- [docs/compaction.md](docs/compaction.md)
- [docs/index.md](docs/index.md)
- [docs/spend.md](docs/spend.md)
- [integration_tests/redis/test_live_redis.py](integration_tests/redis/test_live_redis.py)
- [pydantic_ai_harness/__init__.py](pydantic_ai_harness/__init__.py)
- [pydantic_ai_harness/code_mode/README.md](pydantic_ai_harness/code_mode/README.md)
- [pydantic_ai_harness/code_mode/_capability.py](pydantic_ai_harness/code_mode/_capability.py)
- [pydantic_ai_harness/code_mode/_toolset.py](pydantic_ai_harness/code_mode/_toolset.py)
- [pydantic_ai_harness/compaction/README.md](pydantic_ai_harness/compaction/README.md)
- [pydantic_ai_harness/compaction/_shared.py](pydantic_ai_harness/compaction/_shared.py)
- [pydantic_ai_harness/compaction/_summarizing_compaction.py](pydantic_ai_harness/compaction/_summarizing_compaction.py)
- [pydantic_ai_harness/spend/README.md](pydantic_ai_harness/spend/README.md)
- [pydantic_ai_harness/spend/__init__.py](pydantic_ai_harness/spend/__init__.py)
- [pydantic_ai_harness/spend/_budget.py](pydantic_ai_harness/spend/_budget.py)
- [pydantic_ai_harness/spend/_capability.py](pydantic_ai_harness/spend/_capability.py)
- [pydantic_ai_harness/spend/_redis.py](pydantic_ai_harness/spend/_redis.py)
- [pydantic_ai_harness/spend/_snapshot.py](pydantic_ai_harness/spend/_snapshot.py)
- [pydantic_ai_harness/spend/_store.py](pydantic_ai_harness/spend/_store.py)
- [pyproject.toml](pyproject.toml)
- [tests/code_mode/test_code_mode.py](tests/code_mode/test_code_mode.py)
- [tests/compaction/test_compaction.py](tests/compaction/test_compaction.py)
- [tests/compaction/test_context_budget.py](tests/compaction/test_context_budget.py)
- [tests/compaction/test_durable_summarizing_compaction.py](tests/compaction/test_durable_summarizing_compaction.py)
- [tests/spend/test_spend.py](tests/spend/test_spend.py)
- [tests/test_doc_snippets.py](tests/test_doc_snippets.py)
- [tests/test_docs_parity.py](tests/test_docs_parity.py)
- [uv.lock](uv.lock)

</details>



This page defines the codebase-specific terms, abbreviations, and domain concepts used throughout the `pydantic-ai-harness` project. It serves as a reference for onboarding engineers to understand the relationship between conceptual terms and their concrete implementations.

## Core Concepts

### Capability
A reusable bundle of tools, lifecycle hooks, instructions, and model settings that extend an agent's functionality. In code, this is implemented as a subclass of `AbstractCapability` [AGENTS.md:21-21]().
*   **Implementation**: `AbstractCapability` [pydantic_ai_harness/code_mode/_capability.py:16-16]() (via `pydantic_ai.capabilities.AbstractCapability`).
*   **Role**: Acts as the primary unit of extensibility. Capabilities can wrap existing toolsets or inject new logic into the agent's execution loop.

### Harness
The `pydantic-ai-harness` package itself. It is a collection of pre-made capabilities designed to be "batteries-included" additions for `pydantic-ai` agents [README.md:8-14](), [AGENTS.md:23-23]().

### Toolset
A collection of tools that a capability can provide to the agent [AGENTS.md:22-22](). Capabilities often use a `WrapperToolset` to modify or encapsulate the behavior of tools before they reach the agent [pydantic_ai_harness/code_mode/_toolset.py:18-18]().

### Hook
A lifecycle method on a capability that intercepts agent graph execution. Common hooks include `before_model_request`, `wrap_run`, and `after_tool_execute` [AGENTS.md:20-20]().

---

## CodeMode Specific Terms

### Monty
The sandboxed Python runtime used by `CodeMode`. It supports a subset of Python and allows for "durable" execution by using snapshots [pydantic_ai_harness/code_mode/_toolset.py:49-51]().
*   **Source**: [pydantic_ai_harness/code_mode/_toolset.py:49-51]()

### run_code
The meta-tool exposed to the LLM when `CodeMode` is active. Instead of calling multiple individual tools, the LLM writes a Python snippet that orchestrates those tools within the Monty sandbox [pydantic_ai_harness/code_mode/README.md:15-16]().

### REPL state
Refers to the persistent state of the Monty sandbox across multiple `run_code` invocations within a single agent run. This allows variables and function definitions to be maintained and reused. When a `max_duration_secs` limit is exhausted, the REPL state is discarded, and the model is advised to restart [pydantic_ai_harness/code_mode/_toolset.py:141-144]().

### Dynamic Catalog
A mechanism in `CodeMode` where the catalog of sandboxed tool signatures is moved into agent instructions as a dynamic `InstructionPart` instead of being part of the `run_code` tool's static description. This prevents prompt-cache invalidation when new tools are discovered via Tool Search [pydantic_ai_harness/code_mode/README.md:119-126]().

### Eager Execution
A feature in `CodeMode` where completed statements from a streamed `run_code` payload are executed before the full payload arrives. This reduces latency by starting tool calls earlier [docs/code-mode.md]().

---

## Context Management Terms

### Usage Anchor
In compaction, the `usage anchor` refers to the provider-reported token usage of the most recent model response. This anchor includes the tokens for instructions, tool definitions, and all prior messages up to that point. Subsequent token estimates only account for messages added since the anchor, making token counting more accurate for token-dense content [pydantic_ai_harness/compaction/README.md:38-42]().

### max_fraction
A compaction trigger that resolves against the model's real context window. Instead of specifying an absolute `max_tokens`, `max_fraction` allows a single configuration (e.g., `0.9`) to adapt to different model context sizes, compacting at 90% of a 1M model's capacity or 90% of a 128K model's capacity [docs/compaction.md:43-47](), [pydantic_ai_harness/compaction/README.md:52-56]().

### Compaction Receipt
A record generated by `SummarizingCompaction` that captures the summary of older messages. This receipt is used to re-inject the summary into the conversation history, ensuring that the compacted context is durable across agent steps [pydantic_ai_harness/compaction/_summarizing_compaction.py]().

### Pinning
The act of marking a message or part of the conversation history as "pinned" using `pin()`. Pinned items are preserved during compaction and are reinjected into the prompt, ensuring they are not lost. `is_pinned()` checks if an item is pinned [pydantic_ai_harness/compaction/_shared.py](), [tests/compaction/test_compaction.py:72-73]().

### Size Band
In `ToolOutputLimits`, a `size band` defines a range of output sizes and an associated action (e.g., `Passthrough`, `Truncate`, `Spill`, `Summarize`) to apply to tool results that fall within that band [docs/compaction.md]().

### Spill
An action taken by `ToolOutputLimits` when a tool output exceeds a certain size band. Instead of truncating, the output is "spilled" to an `OverflowStore`, and a reference to it is returned to the model, which can then use `read_tool_result` to access the full content [docs/compaction.md]().

### Overflow Store
A storage mechanism (e.g., `LocalFileStore`) used by `ToolOutputLimits` to store large tool outputs that have been "spilled." This prevents oversized outputs from consuming too much context window space [docs/compaction.md]().

---

## Spend Management Terms

### Budget Window/Scope
In `SpendLimits`, a `budget window` defines a time period (e.g., `run`, `conversation`, `day`, `month`, `total`) over which spending is tracked. A `budget scope` specifies what costs are included within that window [pydantic_ai_harness/spend/_budget.py]().

### Unpriced Policy
A policy within `SpendLimits` that dictates how to handle model requests for which pricing information is not available (e.g., local models, custom endpoints). Policies can include `deny` (block the request), `warn` (allow but log a warning), or `allow` (allow without warning) [pydantic_ai_harness/spend/_budget.py]().

---

## Planning and Cache Stability Terms

### Cache-Safe Tail Reminder
A mechanism used in the `Planning` capability to inject guidance into the prompt that is anchored with a `CachePoint`. This ensures that the reminder is re-injected reliably without invalidating the prompt cache, even if the conversation history changes [pydantic_ai_harness/planning/_capability.py]().

### CachePoint
A marker in the message history (`pydantic_ai.messages.CachePoint`) that indicates a stable point for prompt caching. Capabilities like `Planning` use `CachePoint` to ensure that certain parts of the prompt (e.g., system reminders, plan summaries) can be re-injected without breaking the cache [tests/compaction/test_compaction.py:19-19]().

---

## Documentation and Development Terms

### Docs Parity
A contract enforced by tests (e.g., `tests/test_docs_parity.py`) that ensures every capability has a `README.md` and is linked from the top-level `README.md` and `docs/index.md`. This prevents documentation from silently falling behind the code [tests/test_docs_parity.py:1-6]().

### AICA (AI Code Assistant)
The automated agent used by the Pydantic team to implement issues, review plans, and handle PR feedback within this repository [AGENTS.md:24-24]().

### Ralph Loop
The state-machine-based workflow that drives AICA through different phases: `TRIAGE` -> `GOALS` -> `PLAN` -> `CODE` -> `VERIFY` -> `REVIEW` -> `PUBLISH` [AGENTS.md:25-25]().

### DDD+ Protocol
A classification system used for PR review comments to streamline communication between humans and AICAs. Categories include `do`, `dismiss`, `discuss`, `waiting`, and `done` [AGENTS.md:26-26]().

---

## FileSystem and Concurrency Terms

### Protected Patterns
Regular expressions or glob patterns used by the `FileSystem` capability to define paths that are protected from agent modification (e.g., `allow_patterns`, `deny_patterns`, `protected_patterns`). This prevents the agent from accidentally or maliciously altering critical files [docs/filesystem.md]().

### Optimistic Concurrency
A strategy used by `FileSystem` for file modifications. Changes are proposed with content hashes, and the system verifies that the file's content has not changed unexpectedly before applying the modification. This prevents race conditions when multiple agents or processes might be editing the same file [docs/filesystem.md]().

---

## Durable Execution Terms

### Step Persistence Fork/Continue
Mechanisms within `StepPersistence` for managing agent runs. `fork_run` creates a new run from a specific step of an existing run, allowing for experimentation or alternative paths. `continue_run` resumes an interrupted run from a saved step [docs/step-persistence.md]().

### durable_operation
A decorator or function in durable execution frameworks (like Temporal or DBOS) that marks a function as a durable operation. This means its execution can be paused, resumed, and replayed, ensuring fault tolerance and long-running workflows [docs/aws-lambda.md]().

---

## Integration Terms

### ACP (Agent Client Protocol)
An experimental adapter for the Agent Client Protocol, enabling interaction with editors like Zed. It manages sessions and allows client-provided toolsets [pyproject.toml:75-78](), [docs/acp.md]().

### gh-aw
Refers to the `gh-aw` agentic-workflow engine, which is pinned in the repository's policy. This engine likely orchestrates automated tasks and workflows within the GitHub environment [pyproject.toml](), [docs/gh-aw.md]().

---

## Architectural Mapping

### Natural Language to Code Entity Space: CodeMode Execution
The following diagram bridges the conceptual "Code Mode" flow to the specific classes and functions in the codebase.

**CodeMode Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Run this code'"]
        B["'Call the tool'"]
        C["'Return result'"]
        D["'REPL State'"]
    end

    subgraph "Code Entity Space"
        direction TB
        A --> CM["CodeMode (Capability)"]
        CM --> CMT["CodeModeToolset (WrapperToolset)"]
        CMT --> RCT["_RunCodeTool (ToolsetTool)"]
        RCT --> EL["_execution_loop (Function)"]
        EL --> MON["Monty (Sandbox Runtime)"]
        MON --> D
        B --> SN["FutureSnapshot / FunctionSnapshot"]
        SN --> DIS["_DispatchFn (Callback)"]
        DIS --> C
    end
```
**Sources**: [pydantic_ai_harness/code_mode/_capability.py:16-16](), [pydantic_ai_harness/code_mode/_toolset.py:18-18](), [pydantic_ai_harness/code_mode/_toolset.py:32-34](), [pydantic_ai_harness/code_mode/_toolset.py:49-51](), [pydantic_ai_harness/code_mode/_toolset.py:141-144]()

### Natural Language to Code Entity Space: Capability Lifecycle
The following diagram shows how the high-level concept of a "Capability" maps to the Pydantic AI framework hooks and the Harness implementation.

**Capability Lifecycle Mapping**
```mermaid
graph LR
    subgraph "Conceptual Concept"
        CAP["Capability"]
        HOOK["Lifecycle Hook"]
        TSET["Toolset"]
    end

    subgraph "Implementation (Code)"
        CAP --- AC["AbstractCapability"]
        HOOK --- BMR["before_model_request()"]
        HOOK --- WR["wrap_run()"]
        TSET --- GWT["get_wrapper_toolset()"]
        AC --- CMT2["CodeModeToolset"]
    end
```
**Sources**: [pydantic_ai_harness/code_mode/_capability.py:16-57](), [AGENTS.md:19-22]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol | Used for connecting agents to external tool providers [docs/index.md:113-113](). |
| **REPL** | Read-Eval-Print Loop | Describes the state-persistent nature of the `run_code` sandbox [pydantic_ai_harness/code_mode/_toolset.py:141-144](). |
| **OTel** | OpenTelemetry | Used for observability and tracing via Logfire [AGENTS.md:90-90](). |
| **AICA** | AI Code Assistant | The automated agent managing the repository [AGENTS.md:24-24](). |
| **ACP** | Agent Client Protocol | An experimental protocol for editor integration [pyproject.toml:75-78]().

**Sources**: [docs/index.md:113-113](), [pydantic_ai_harness/code_mode/_toolset.py:141-144](), [AGENTS.md:24-24](), [AGENTS.md:90-90](), [pyproject.toml:75-78]()