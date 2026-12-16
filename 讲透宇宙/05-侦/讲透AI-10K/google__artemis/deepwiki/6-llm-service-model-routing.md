<!-- source: DeepWiki mcp.deepwiki.com · repo google/artemis · page 6 LLM Service & Model Routing · fetched 2026-11-19 -->

# LLM Service & Model Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.html)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.scss](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.scss)
- [apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts](apps/showcase_ui/src/app/components/agent-stream/agent-stream.component.ts)
- [apps/showcase_ui/src/app/services/agent.service.ts](apps/showcase_ui/src/app/services/agent.service.ts)
- [artemis/llm/__init__.py](artemis/llm/__init__.py)
- [artemis/llm/router.py](artemis/llm/router.py)
- [artemis/services/llm.py](artemis/services/llm.py)
- [artemis/utils/notes.py](artemis/utils/notes.py)
- [tests/fixtures/action_surfaces/adb_server_manifest.json](tests/fixtures/action_surfaces/adb_server_manifest.json)
- [tests/unit/mcp/test_action_specs.py](tests/unit/mcp/test_action_specs.py)
- [tests/unit/mcp/test_adb_server_contract.py](tests/unit/mcp/test_adb_server_contract.py)
- [tests/unit/test_llm_grounding.py](tests/unit/test_llm_grounding.py)

</details>



Artemis provides a unified interface for interacting with multiple Large Language Model (LLM) providers, including Google (Gemini), OpenAI (GPT), and Anthropic (Claude). This subsystem handles role-based model dispatching, robust error handling with exponential backoff, and a unique pause-resume mechanism for handling transient provider failures or quota exhaustion.

## Service Architecture

The LLM service is built around the `RobustChatModelWrapper` [artemis/services/llm.py:246-270](), which wraps standard LangChain `BaseChatModel` instances to provide Artemis-specific features like telemetry, thought stream recording, and standardized retry logic.

### Entity Relationship: LLM Service to Code
The following diagram illustrates how the logical concepts of model routing and robust execution map to specific classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Selection"]
        B["Error Recovery"]
        C["Execution Pause"]
    end

    subgraph "Code Entity Space"
        direction TB
        A1["ModelRouter"]
        A2["ModelProvider (Enum)"]
        B1["RobustChatModelWrapper"]
        B2["robust_retry_async (Decorator)"]
        C1["PAUSE_FILE"]
        C2["_handle_llm_pause_and_resume"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
```
**Sources:** [artemis/services/llm.py:17-49](), [artemis/llm/router.py:25-45]()

## Multi-Provider Model Router
Artemis uses a centralized `ModelRouter` to resolve which LLM should be used for a specific task or agent node. This selection is governed by the `artemis.jsonc` configuration, allowing for per-node overrides (e.g., using a "Flash" model for perception but a "Pro" model for planning).

*   **Role-Based Dispatch:** Different agents (Planner, Operator, etc.) can be assigned different model presets.
*   **Fallback Chains:** If a primary provider is unavailable, the router can fall back to a secondary provider.
*   **Provider Factories:** Dedicated factories like `ModelFactory.create_model` [tests/unit/test_llm_grounding.py:28]() handle the specific instantiation requirements of each SDK.

For details, see [Multi-Provider Model Router](#6.1).

**Sources:** [artemis/llm/router.py:228-250](), [artemis/config.py:37-46]()

## Robust Retry & Pause-Resume Mechanism
To handle the instability of cloud LLM APIs, Artemis implements a sophisticated retry and pause system. Unlike standard retries, Artemis provides deep visibility into the retry process via the Data Engine.

*   **Robust Wrapper:** The `RobustChatModelWrapper` intercepts `ainvoke` and `astream` calls to inject telemetry and error handling [artemis/services/llm.py:246-270]().
*   **Telemetry Interception:** The `_record_llm_retry` function [artemis/services/llm.py:124-197]() captures internal logs from provider SDKs (like Google's Gemini SDK) to display real-time retry status in the UI.
*   **Pause-Resume Lifecycle:** When a terminal (but recoverable) error occurs, such as a `503 Service Unavailable`, Artemis creates a `PAUSE_FILE` [artemis/config/__init__.py:100](). This halts the agent's execution loop and notifies the user, allowing the system to resume once the provider recovers without losing the current task state [artemis/services/llm.py:408-430]().

### LLM Invocation Flow
This diagram bridges the request lifecycle to the telemetry and retry components.

```mermaid
sequenceDiagram
    participant C as ArtemisContext
    participant W as RobustChatModelWrapper
    participant R as robust_retry_async
    participant T as _record_llm_retry
    participant D as DataEngine

    C->>W: ainvoke(messages)
    W->>R: call with backoff
    R->>T: Intercept SDK Logs
    T->>D: record_trace("llm_retry")
    alt Terminal Error
        R->>W: Raise Exception
        W->>D: record_trace("llm_pause")
        Note over W: Create PAUSE_FILE
    else Success
        R->>W: Return AIMessage
    end
    W->>C: Return Result
```
**Sources:** [artemis/services/llm.py:99-132](), [artemis/services/llm.py:246-280](), [artemis/services/llm.py:124-197]()

For details, see [Robust Retry & Pause-Resume Mechanism](#6.2).

## Telemetry & Visibility
Every LLM interaction is recorded by the `DataEngine`. This includes:
*   **Prompt/Response Logs:** The exact messages sent and received.
*   **Retry Aggregation:** The `StepRepository` and `tool-formatter.util.ts` aggregate multiple retry attempts into a single user-visible event to avoid UI clutter [apps/showcase_ui/src/app/utils/action-formatter.util.ts:179-193]().
*   **Wait Time Tracking:** Total time spent waiting for provider recovery is tracked in the `waited_seconds` payload [artemis/services/llm.py:427-428]().

**Sources:** [artemis/data_engine/trace.py:48-50](), [apps/showcase_ui/src/app/utils/action-formatter.util.ts:179-193]()

---

