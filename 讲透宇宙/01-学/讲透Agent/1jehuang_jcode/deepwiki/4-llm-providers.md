<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 4 LLM Providers · fetched 2026-11-13 -->

# LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/agent/provider.rs](crates/jcode-app-core/src/agent/provider.rs)
- [crates/jcode-app-core/src/server/provider_control.rs](crates/jcode-app-core/src/server/provider_control.rs)
- [crates/jcode-app-core/src/server/provider_control_tests.rs](crates/jcode-app-core/src/server/provider_control_tests.rs)
- [crates/jcode-app-core/src/server/turn_failover.rs](crates/jcode-app-core/src/server/turn_failover.rs)
- [crates/jcode-app-core/src/tool/inflight.rs](crates/jcode-app-core/src/tool/inflight.rs)
- [crates/jcode-base/src/auth/lifecycle.rs](crates/jcode-base/src/auth/lifecycle.rs)
- [crates/jcode-base/src/auth/test_sandbox.rs](crates/jcode-base/src/auth/test_sandbox.rs)
- [crates/jcode-base/src/provider/activation.rs](crates/jcode-base/src/provider/activation.rs)
- [crates/jcode-base/src/provider/anthropic.rs](crates/jcode-base/src/provider/anthropic.rs)
- [crates/jcode-base/src/provider/failover.rs](crates/jcode-base/src/provider/failover.rs)
- [crates/jcode-base/src/provider/mod.rs](crates/jcode-base/src/provider/mod.rs)
- [crates/jcode-base/src/provider/model_catalog_service.rs](crates/jcode-base/src/provider/model_catalog_service.rs)
- [crates/jcode-base/src/provider/models.rs](crates/jcode-base/src/provider/models.rs)
- [crates/jcode-base/src/provider/models_catalog.rs](crates/jcode-base/src/provider/models_catalog.rs)
- [crates/jcode-base/src/provider/openai.rs](crates/jcode-base/src/provider/openai.rs)
- [crates/jcode-base/src/provider/selection.rs](crates/jcode-base/src/provider/selection.rs)
- [crates/jcode-base/src/provider/startup.rs](crates/jcode-base/src/provider/startup.rs)
- [crates/jcode-base/src/provider/tests.rs](crates/jcode-base/src/provider/tests.rs)
- [crates/jcode-base/src/provider/tests/auth_refresh.rs](crates/jcode-base/src/provider/tests/auth_refresh.rs)
- [crates/jcode-base/src/provider/tests/fallback_failover.rs](crates/jcode-base/src/provider/tests/fallback_failover.rs)
- [crates/jcode-base/src/provider/tests/model_resolution.rs](crates/jcode-base/src/provider/tests/model_resolution.rs)
- [crates/jcode-provider-anthropic-runtime/src/anthropic_tests.rs](crates/jcode-provider-anthropic-runtime/src/anthropic_tests.rs)
- [crates/jcode-provider-anthropic-runtime/src/anthropic_tests/reasoning_tests.rs](crates/jcode-provider-anthropic-runtime/src/anthropic_tests/reasoning_tests.rs)
- [crates/jcode-provider-anthropic-runtime/src/lib.rs](crates/jcode-provider-anthropic-runtime/src/lib.rs)
- [crates/jcode-provider-anthropic-runtime/src/reasoning_request.rs](crates/jcode-provider-anthropic-runtime/src/reasoning_request.rs)
- [crates/jcode-provider-anthropic/src/duplicate_tool_result_tests.rs](crates/jcode-provider-anthropic/src/duplicate_tool_result_tests.rs)
- [crates/jcode-provider-anthropic/src/lib.rs](crates/jcode-provider-anthropic/src/lib.rs)
- [crates/jcode-provider-anthropic/src/oauth_tool_schema_tests.rs](crates/jcode-provider-anthropic/src/oauth_tool_schema_tests.rs)
- [crates/jcode-provider-anthropic/src/trailing_assistant_repair_tests.rs](crates/jcode-provider-anthropic/src/trailing_assistant_repair_tests.rs)
- [crates/jcode-provider-anthropic/src/wedge_fixture_check.rs](crates/jcode-provider-anthropic/src/wedge_fixture_check.rs)
- [crates/jcode-provider-core/src/anthropic.rs](crates/jcode-provider-core/src/anthropic.rs)
- [crates/jcode-provider-core/src/lib.rs](crates/jcode-provider-core/src/lib.rs)
- [crates/jcode-provider-core/src/models.rs](crates/jcode-provider-core/src/models.rs)
- [crates/jcode-provider-core/src/pricing.rs](crates/jcode-provider-core/src/pricing.rs)
- [crates/jcode-provider-core/src/selection.rs](crates/jcode-provider-core/src/selection.rs)
- [crates/jcode-provider-openai-runtime/src/openai_tests/responses_input.rs](crates/jcode-provider-openai-runtime/src/openai_tests/responses_input.rs)
- [crates/jcode-tui/src/tui/app/auth.rs](crates/jcode-tui/src/tui/app/auth.rs)
- [src/cli/acp/session_configuration.rs](src/cli/acp/session_configuration.rs)

</details>



The `jcode` system utilizes a polymorphic provider architecture to interface with various Large Language Model (LLM) backends. This design allows the agent to switch between models, handle API-specific optimizations (like prompt caching and reasoning tokens), and implement robust failover logic across different service tiers and vendors.

### The Provider Trait

At the core of the provider system is the `Provider` trait [crates/jcode-provider-core/src/lib.rs:80-82](). It defines a standard asynchronous interface for sending messages and receiving streaming responses.

| Method | Description |
| :--- | :--- |
| `complete` | Sends messages and tools to the LLM for a streaming response [crates/jcode-provider-core/src/lib.rs:96-102](). |
| `complete_split` | An optimized version that separates static and dynamic system prompts for better caching [crates/jcode-provider-core/src/lib.rs:105-116](). |
| `name` | Returns the stable, machine-facing identifier (e.g., `"openrouter"`, `"claude"`) [crates/jcode-provider-core/src/lib.rs:125-125](). |
| `display_name` | Returns the human-facing label for the current runtime selection [crates/jcode-provider-core/src/lib.rs:134-136](). |

For details on trait implementation, activation, and failover orchestration, see [Provider Trait, Selection and Failover](#4.1).

**Sources:** [crates/jcode-provider-core/src/lib.rs:80-136]()

### Provider Orchestration and Multi-Provider Selection

The system manages multiple accounts and backends through the `MultiProvider` struct [crates/jcode-base/src/provider/mod.rs:23-23](). This layer handles:

*   **Failover Logic**: Automatically switching to a secondary provider or route if the primary encounters rate limits or transient errors [crates/jcode-provider-core/src/failover.rs:36-39]().
*   **Account Rotation**: Cycling through multiple credentials for the same service to maximize effective rate limits via `account_usage_probe` and failover hooks [crates/jcode-base/src/provider/mod.rs:39-42]().
*   **Failover Classification**: The `FailoverDecision` enum and helper utilities identify retryable vs. fatal categories [crates/jcode-provider-core/src/lib.rs:36-39]().
*   **Active Provider Handle**: A process-wide `ACTIVE_PROVIDER` handle enables background subsystems like the memory sidecar to execute cheap model calls [crates/jcode-base/src/provider/mod.rs:98-98]().

**Sources:** [crates/jcode-base/src/provider/mod.rs:23-42](), [crates/jcode-base/src/provider/mod.rs:98-141](), [crates/jcode-provider-core/src/failover.rs:36-39]()

### Supported Backends

The codebase delegates concrete runtimes to dedicated crates while maintaining a unified interface via external registration [crates/jcode-base/src/provider/mod.rs:4-26]():

*   **Anthropic and Claude**: Direct integration via `jcode-provider-anthropic-runtime` supporting the Messages API, OAuth subscription attribution, tool schema remapping, and prompt caching [crates/jcode-provider-anthropic-runtime/src/lib.rs:1-6]().
*   **OpenAI, Copilot, and OpenRouter**: OpenAI runtime features streaming, persistent WebSocket prewarming, and native compaction; Copilot and OpenRouter provide broad multi-model routing and catalog merging [crates/jcode-base/src/provider/mod.rs:13-26]().
*   **Gemini, Cursor, Antigravity, Grok, Bedrock, and Azure**: Additional specialized provider runtimes handling vendor-specific auth, transport quirks, and schema dialects [crates/jcode-base/src/provider/mod.rs:6-19]().

**Sources:** [crates/jcode-base/src/provider/mod.rs:4-26](), [crates/jcode-provider-anthropic-runtime/src/lib.rs:1-6]()

### Model Catalog, Pricing, and Usage Tracking

The provider subsystem manages model metadata, pricing tables, and consumption monitoring across backends:

*   **Model Catalogs**: Unified metadata registries defining context windows, pricing sources, and capability modes [crates/jcode-provider-core/src/models.rs:130-133]().
*   **Pricing & Usage**: Real-time utilization fetching, quota exhaustion detection, reset hints, and pricing calculations via provider modules [crates/jcode-provider-core/src/pricing.rs:12-15]().
*   **Provider Doctor**: End-to-end provider live probes and auth tests provided by diagnostics modules [crates/jcode-base/src/provider/mod.rs:12-12]().

For detailed breakdowns, consult the child pages covering individual backends, pricing catalogs, and provider diagnostics.

**Sources:** [crates/jcode-provider-core/src/models.rs:130-133](), [crates/jcode-provider-core/src/pricing.rs:12-15]()

### Architecture Overview

The following diagrams illustrate how the system interacts with diverse LLM backends and manages metadata.

**LLM Provider Interaction Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["MultiProvider"] --> B["Provider::complete_split"]
        B --> C["AnthropicProvider"]
        B --> D["OpenAIProvider"]
        B --> E["OpenRouterProvider"]
    end

    subgraph "Natural Language Space"
        C --> F["Anthropic Messages API"]
        D --> G["OpenAI Platform API"]
        H["200+ Catalog Models"] <--> E
    end

    style A stroke-dasharray: 5 5
```
**Sources:** [crates/jcode-provider-core/src/lib.rs:96-116](), [crates/jcode-base/src/provider/mod.rs:23-26]()

**Provider Data and Metadata Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        P["Provider Trait"] -- "yields" --> M["ModelRoute"]
        MP["MultiProvider"] -- "manages" --> AS["account_usage_probe"]
        MP -- "refreshes" --> MC["ModelCatalogRefreshSummary"]
    end

    subgraph "Natural Language Space"
        AS -- "displays" --> TUI["Usage Bar TUI Header"]
        M -- "populates" --> PICKER["Model Picker UI"]
    end
```
**Sources:** [crates/jcode-provider-core/src/lib.rs:80-136](), [crates/jcode-provider-core/src/catalog_refresh.rs:1-10]()

---

## Child Pages

*   **[Provider Trait, Selection and Failover](#4.1)**
    Covers the `Provider` trait and `jcode-provider-core`, provider startup/activation, model resolution, failover decisions, account rotation, and external provider runtime registration.
*   **[Anthropic and Claude Providers](#4.2)**
    Details `jcode-provider-anthropic(-runtime)`, direct API usage, the Claude Code OAuth contract, tool schema remapping, prompt caching strategy, reasoning requests, and pricing.
*   **[OpenAI, Copilot and OpenRouter Providers](#4.3)**
    Explains the OpenAI runtime (streaming, persistent WebSocket prewarm, ChatGPT web, native compaction), the Copilot runtime, OpenRouter routing/catalog merge, and Ollama context handling.
*   **[Gemini, Cursor, Antigravity, Grok, Bedrock and Azure](#4.4)**
    Covers remaining provider runtimes: Gemini/Code Assist, Antigravity, Cursor agent transport, Grok build, AWS Bedrock, Azure Entra auth, and schema-dialect quirk handling.
*   **[Model Catalog, Pricing and Usage Tracking](#4.5)**
    Overview of `provider_catalog`, `subscription_catalog`, and `jcode-provider-metadata`, catalog routes and scheduler, pricing tables, usage fetching and caching, quota exhaustion, and reset hints.
*   **[Provider Doctor and Live Probes](#4.6)**
    Covers `jcode-provider-doctor`: end-to-end provider probes, live tests, auth-test CLI coverage, context window matrix, and the provider doctor CLI report.

**Sources:** [crates/jcode-base/src/provider/mod.rs:1-36](), [crates/jcode-provider-core/src/lib.rs:1-20]()

---

