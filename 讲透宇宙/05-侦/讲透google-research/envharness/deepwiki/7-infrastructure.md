<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 7 Infrastructure · fetched 2026-11-24 -->

# Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envharness/infra/__init__.py](envharness/infra/__init__.py)
- [envharness/infra/endpoint_pool.py](envharness/infra/endpoint_pool.py)
- [envharness/infra/llm.py](envharness/infra/llm.py)
- [envharness/infra/model.py](envharness/infra/model.py)
- [envharness/infra/utils.py](envharness/infra/utils.py)

</details>



The infrastructure layer provides the shared foundation for LLM interaction, resource management, and state persistence across the EnvHarness ecosystem. It abstracts away provider-specific complexities, ensures thread-safe access to inference endpoints, and manages the serialization of complex environment stacks.

### System Architecture Overview

The following diagram illustrates how infrastructure components bridge the gap between high-level orchestration logic and external LLM services.

**Infrastructure Component Relationships**
```mermaid
graph TD
    subgraph "Natural Language Space (Orchestration)"
        [Orchestrator] --> [EndpointPool]
        [Orchestrator] --> [LLMClient]
    end

    subgraph "Code Entity Space (envharness/infra/)"
        [EndpointPool] -- "leases" --> ep["api_base (str)"]
        [LLMClient] -- "wraps" --> [LiteLLMClient]
        [LiteLLMClient] -- "calls" --> [litellm.completion]
        [model.py] -- "reconciles" --> [LiteLLMClient]
    end

    subgraph "External Services"
        [litellm.completion] --> OpenAI["OpenAI / Vertex / Gemini"]
    end

    style [Orchestrator] stroke-dasharray: 5 5
```
Sources: [envharness/infra/endpoint_pool.py:29-60](), [envharness/infra/llm.py:128-143](), [envharness/infra/model.py:29-54]()

---

## LLM Clients and Provider Abstraction

The `LLMClient` ABC [envharness/infra/llm.py:111-121]() provides a uniform interface for chat completion. The primary implementation, `LiteLLMClient` [envharness/infra/llm.py:128-143](), enables EnvHarness to support multiple providers (OpenAI, Anthropic, Vertex AI, Gemini, Ollama) without changing core logic.

Key features include:
*   **Transient Error Handling**: Automatic exponential backoff for 429 (Rate Limit) and 5xx errors via `completion_with_retry` [envharness/infra/llm.py:76-105]().
*   **Parameter Reconciliation**: Resolving provider-specific flags (e.g., `reasoning_effort` vs `thinking_budget`) so that a single config can run across different model families [envharness/infra/model.py:42-54]().
*   **Logging and Debugging**: The `LoggingLLMClient` decorator captures all inputs and outputs to JSONL files for offline analysis [envharness/infra/llm.py:30-33]().

For implementation details, retry logic, and scripted testing clients, see **[LLM Clients](#7.1)**.

Sources: [envharness/infra/llm.py:29-42](), [envharness/infra/model.py:59-77]()

---

## Endpoint Pooling and Dispatch

To maximize throughput across multiple inference instances (e.g., a cluster of vLLM workers), the `EndpointPool` [envharness/infra/endpoint_pool.py:69-83]() manages thread-safe work-stealing.

**Endpoint Leasing Workflow**
```mermaid
sequenceDiagram
    participant O as [Orchestrator]
    participant P as [EndpointPool]
    participant R as [EpisodeRunner]

    O->>P: lease()
    activate P
    P-->>O: Yields api_base (e.g. :8001)
    O->>O: pin_endpoint(spec, ep)
    O->>R: run(pinned_spec)
    R->>O: Episode Result
    O->>P: __exit__ (Release)
    deactivate P
```

The `pin_endpoint` utility [envharness/infra/endpoint_pool.py:139-165]() ensures that specific worker processes are assigned to specific API bases, preventing race conditions on shared configuration dictionaries.

Sources: [envharness/infra/endpoint_pool.py:29-42](), [envharness/infra/endpoint_pool.py:139-153]()

---

## Model and Parameter Management

The `envharness/infra/model.py` module acts as the single source of truth for model identity and capability reconciliation.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Provider Inference** | Resolves bare names like `gpt-4o` to `openai/gpt-4o`. | `split_model` [envharness/infra/model.py:114-131]() |
| **Auth Management** | Maps providers to specific environment variables (e.g., `GEMINI_API_KEY`). | `api_key_for` [envharness/infra/model.py:140-147]() |
| **Embedding Logic** | Pairs policy models with compatible embedding models for the Reasoning Bank. | `embedding_model` [envharness/infra/model.py:150-162]() |
| **Token Safety** | Reconciles `max_tokens` to ensure requests do not exceed model ceilings. | `max_output_tokens` [envharness/infra/model.py:176-180]() |

Sources: [envharness/infra/model.py:29-54](), [envharness/infra/model.py:61-72](), [envharness/infra/model.py:99-103]()

---

## Persistence and Checkpointing

EnvHarness maintains a robust serialization lifecycle to support long-running search experiments that may be interrupted. The system uses a `Checkpoint` data structure to store the state of the harness stack, including the `Rules`, `Setup`, and `Link` layers.

Key mechanisms include:
*   **Stack Serialization**: `dump_stack` and `build_stack` convert live environment objects into JSON-serializable formats.
*   **State Recovery**: `load_checkpoint` allows the `Orchestrator` to resume from the last successful mutation or evaluation phase.
*   **Validation**: Schema versioning and round-trip validation ensure that loaded states are consistent with the current codebase.

For details on the serialization lifecycle and schema versions, see **[Persistence and Checkpointing](#7.2)**.

Sources: [envharness/infra/llm.py:29-33](), [envharness/infra/utils.py:35-44]()

---

