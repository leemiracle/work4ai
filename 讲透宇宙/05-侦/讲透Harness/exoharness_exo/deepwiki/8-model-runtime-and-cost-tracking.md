<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 8 Model Runtime and Cost Tracking · fetched 2026-11-13 -->

# Model Runtime and Cost Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cost/Cargo.toml](crates/cost/Cargo.toml)
- [crates/cost/src/lib.rs](crates/cost/src/lib.rs)
- [crates/cost/src/loader.rs](crates/cost/src/loader.rs)
- [crates/cost/src/table.rs](crates/cost/src/table.rs)
- [crates/executor/src/basic_tests.rs](crates/executor/src/basic_tests.rs)
- [crates/executor/src/braintrust_tests.rs](crates/executor/src/braintrust_tests.rs)
- [crates/executor/src/executor_types.rs](crates/executor/src/executor_types.rs)
- [crates/executor/src/harness_basic_tests.rs](crates/executor/src/harness_basic_tests.rs)
- [crates/executor/src/rlm_tests.rs](crates/executor/src/rlm_tests.rs)

</details>



The model runtime layer provides a unified interface for interacting with various Large Language Model (LLM) providers while maintaining strict observability and cost controls. It translates internal system events into provider-specific payloads and tracks the financial impact of every model invocation.

## Model Runtime Interface

The system abstracts LLM interactions through the `ModelClient` trait [crates/executor/src/executor_types.rs:154-157](). This abstraction allows the executor to remain agnostic of the underlying provider (OpenAI, Anthropic, etc.) while supporting advanced features like streaming and tool calling via `ModelResponseStream` [crates/executor/src/executor_types.rs:160-163]().

### Responses API and Chat Completions
The runtime supports multiple interaction patterns:
*   **OpenAI Responses API**: Used for modern OpenAI models that require specific endpoint handling.
*   **Chat Completions API**: The standard interface for legacy OpenAI models and compatible providers like OpenRouter.
*   **Anthropic SDK**: Native integration for Claude models, supporting specific features like prompt caching [crates/cost/src/table.rs:96-104]().

### Lingua Message Format
To maintain provider-agnosticism, the codebase uses the **Lingua** message format (`lingua::Message`). This allows the system to represent complex message structures—including tool requests and results—in a universal format that is then translated to the specific wire format required by the provider [crates/executor/src/executor_types.rs:189-196]().

### Braintrust Tracing
The runtime integrates with **Braintrust** for detailed execution tracing. Metrics such as `prompt_tokens`, `completion_tokens`, and `time_to_first_token` are mapped to Braintrust-compatible names for observability [crates/executor/src/braintrust_tests.rs:9-29]().

### Entity Mapping: Runtime Logic
The following diagram bridges the high-level runtime concepts to the specific code entities implementing them.

**Runtime Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        R["Model Runtime"]
        T["Tracing"]
        M["Message Format"]
    end

    subgraph "Code Entity Space"
        MC["ModelClient"]
        BE["BasicExecutor"]
        RLM["RlmHarness"]
        BT["BraintrustTracingConfig"]
        LM["lingua::Message"]
    end

    R --- MC
    R --- BE
    R --- RLM
    T --- BT
    M --- LM

    BE -->|"Uses"| MC
    RLM -->|"Uses"| MC
    MC -->|"Processes"| LM
```
Sources: [crates/executor/src/executor_types.rs:154-157](), [crates/executor/src/harness_basic_tests.rs:33-37](), [crates/executor/src/rlm_tests.rs:66-67](), [crates/executor/src/executor_types.rs:33-33]().

## Cost Tracking System

Exo includes a comprehensive cost tracking system that calculates the USD cost of every LLM interaction based on token usage and model-specific pricing.

### LiteLLM Price Table
The system uses a `PricingTable` derived from LiteLLM's `model_prices_and_context_window.json` [crates/cost/src/table.rs:31-33](). This table maps model identifiers to their respective input, output, and cache token costs [crates/cost/src/table.rs:9-20](). The `load` function manages fetching this data from GitHub or a local cache with a 24-hour TTL [crates/cost/src/loader.rs:10-13]().

### Usage and Cost Records
When a model response is received, the system extracts usage statistics and calculates the cost:
*   **`TokenCounts`**: A structure that captures `prompt`, `completion`, `prompt_cached`, and `prompt_cache_creation` tokens [crates/cost/src/table.rs:23-28]().
*   **`compute_cost_usd`**: A function that applies the `PricingTable` rates to `TokenCounts`. It handles provider-specific billing logic, such as whether cached tokens are additive or subtractive [crates/cost/src/table.rs:84-105]().
*   **`provider_cost_usd`**: A field in the `ModelResponse` (and subsequently persisted in events) that stores the calculated financial impact [crates/executor/src/harness_basic_tests.rs:112-121]().

### Entity Mapping: Cost Infrastructure
The following diagram shows how token counts are transformed into financial records within the codebase.

**Cost Tracking Data Flow**
```mermaid
graph LR
    subgraph "Code Entities"
        MR["ModelResponse"]
        TC["TokenCounts"]
        PT["PricingTable"]
        CC["compute_cost_usd"]
    end

    MR -->|"Extracts"| TC
    TC --> CC
    PT --> CC
    CC -->|"Produces"| COST["cost_usd"]

    subgraph "Persistence"
        EV["EventData::UsageRecord"]
    end

    COST --> EV
```
Sources: [crates/cost/src/table.rs:84-105](), [crates/executor/src/harness_basic_tests.rs:182-190](), [crates/executor/src/executor_types.rs:199-203]().

## Supported Model Providers

Exo supports a wide range of providers through its unified runtime. Configuration is managed via `Binding` records, which store the model name and required credentials. The system uses a prefix-matching strategy to resolve specific model versions (e.g., `claude-sonnet-4-6-20251022`) to their base pricing entries [crates/cost/src/table.rs:66-81]().

For details on configuring specific providers like OpenRouter or local LLM endpoints, see **[Supported Model Providers](#8.1)**.

Sources: [crates/cost/src/table.rs:66-81](), [crates/executor/src/harness_basic_tests.rs:38-57]().

---

**Sources:**
*   `crates/executor/src/executor_types.rs`
*   `crates/executor/src/harness_basic_tests.rs`
*   `crates/executor/src/rlm_tests.rs`
*   `crates/executor/src/braintrust_tests.rs`
*   `crates/cost/src/table.rs`
*   `crates/cost/src/loader.rs`
*   `crates/cost/src/lib.rs`

---

