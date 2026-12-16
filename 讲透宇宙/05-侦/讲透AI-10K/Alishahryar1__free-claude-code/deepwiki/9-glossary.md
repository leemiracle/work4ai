<!-- source: DeepWiki mcp.deepwiki.com · repo Alishahryar1/free-claude-code · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [smoke/README.md](smoke/README.md)
- [smoke/capabilities.py](smoke/capabilities.py)
- [smoke/features.py](smoke/features.py)
- [smoke/lib/config.py](smoke/lib/config.py)
- [smoke/lib/http.py](smoke/lib/http.py)
- [smoke/prereq/test_provider_prereq_live.py](smoke/prereq/test_provider_prereq_live.py)
- [smoke/product/test_client_product_live.py](smoke/product/test_client_product_live.py)
- [smoke/product/test_provider_product_live.py](smoke/product/test_provider_product_live.py)
- [src/free_claude_code/config/admin/provider_manifest.py](src/free_claude_code/config/admin/provider_manifest.py)
- [src/free_claude_code/config/constants.py](src/free_claude_code/config/constants.py)
- [src/free_claude_code/config/provider_catalog.py](src/free_claude_code/config/provider_catalog.py)
- [src/free_claude_code/config/settings.py](src/free_claude_code/config/settings.py)
- [src/free_claude_code/providers/kilo/__init__.py](src/free_claude_code/providers/kilo/__init__.py)
- [src/free_claude_code/providers/kilo/models.py](src/free_claude_code/providers/kilo/models.py)
- [src/free_claude_code/providers/openai_chat/profiles.py](src/free_claude_code/providers/openai_chat/profiles.py)
- [tests/contracts/test_provider_catalog_order.py](tests/contracts/test_provider_catalog_order.py)
- [tests/contracts/test_smoke_config.py](tests/contracts/test_smoke_config.py)
- [tests/providers/test_provider_runtime.py](tests/providers/test_provider_runtime.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and domain-specific abbreviations used throughout the Free Claude Code (FCC) proxy. It serves as a technical reference for onboarding engineers to understand how high-level concepts map to specific code entities.

## Core System Concepts

### FCC (Free Claude Code)
The project name and root namespace for the codebase. It functions as a local proxy connecting coding agents to OpenAI-compatible AI providers while maintaining the Anthropic wire protocol [README.md:1-20]().

### ApplicationRuntime
The process composition root and lifecycle manager. It handles the startup and shutdown sequences of all major subsystems, including the FastAPI server, provider runtimes, and messaging bridges [pyproject.toml:46-60]().

### ProviderRuntimeManager & Generation Leases
The mechanism for hot-reloading configuration without dropping active streams.
*   **ProviderRuntimeGeneration**: A snapshot of provider instances for a specific configuration state [tests/providers/test_provider_runtime.py:70-76]().
*   **Generation Lease**: When a request starts, it "leases" the current generation. If the config changes, a new generation is created for new requests, but the old generation persists until all active leases (streaming responses) are released [tests/providers/test_provider_runtime.py:70-76]().

Sources: [pyproject.toml:46-60](), [tests/providers/test_provider_runtime.py:70-76]().

### ProviderExecutor & Attempt Loop
*   **ProviderExecutor**: The application-layer component that orchestrates execution across providers.
*   **Attempt Loop**: The retry and fallback mechanism managed during request execution, handling credential exhaustion, rate limits, and transient provider disconnects.

Sources: [tests/providers/test_provider_runtime.py:49-51]().

### ModelRouter & Model Tiers
Maps abstract Anthropic model tiers to specific provider model references.
*   **Model Tiers**: Fable, Opus, Sonnet, and Haiku [README.md:31-31]().
*   **Implementation**: Resolves model fallbacks and `provider_model_ref` entries configured via settings [src/free_claude_code/config/settings.py:60-128]().

Sources: [README.md:31-31](), [src/free_claude_code/config/settings.py:60-128]().

### ProviderAdmissionController
A concurrency and rate-limiting bulkhead. It manages attempt scopes and handles recovery episodes when a provider returns transient errors or rate-limit violations [tests/providers/test_provider_runtime.py:49-51]().

Sources: [tests/providers/test_provider_runtime.py:49-51]().

### OpenAIChatProfile
A declarative system for defining transport behavior for OpenAI-compatible backends. It includes reasoning encoders, quirk handling, and model listing specifications [src/free_claude_code/providers/openai_chat/profiles.py:115-132]().

Sources: [src/free_claude_code/providers/openai_chat/profiles.py:115-132]().

### ReasoningPolicy, ReasoningEffort, & ReasoningReplayMode
*   **ReasoningPolicy**: Defines how thinking blocks should be handled (extracted, passed through, or hidden) [src/free_claude_code/providers/openai_chat/profiles.py:10-13]().
*   **ReasoningEffort**: Granular preference levels controlling model reasoning depth [src/free_claude_code/providers/openai_chat/profiles.py:13-13]().
*   **ReasoningReplayMode**: Defines how reasoning history is serialized and replayed across multi-turn requests [src/free_claude_code/providers/openai_chat/profiles.py:10-10]().

Sources: [src/free_claude_code/providers/openai_chat/profiles.py:10-13]().

### Commit Barrier & Stream Failure Resolution
*   **Commit Barrier**: The point in the request lifecycle where the proxy begins streaming the response body to the client. Once crossed, HTTP status codes and headers are committed.
*   **Stream Failure Resolution**: Policies governing recovery and continuation when a stream terminates unexpectedly mid-way.

Sources: [src/free_claude_code/providers/openai_chat/profiles.py:115-132]().

---

## Messaging & Remote Agent Terms

### ManagedClaudeSession
A wrapper around a CLI subprocess (like `fcc-claude`). It manages the lifecycle, PID tracking, and event streaming for a single agent conversation [pyproject.toml:49-60]().

Sources: [pyproject.toml:49-60]().

### MessageTree, MessageNode, & TreeQueueManager
The data structures used by the messaging bridge to maintain conversation context across platforms like Discord and Telegram.
*   **MessageNode**: Represents a single message in a tree, tracking state.
*   **TreeQueueManager**: Manages concurrency and ordering of message processing within a conversation tree.

Sources: [pyproject.toml:24-25]().

---

## Infrastructure, Testing, & Configuration

### RTK (Runtime Toolkit) & Headroom
Optional token optimization layers that reduce terminal-output and prompt token usage by stripping unnecessary syntax or pattern noise [README.md:38-38]().

Sources: [README.md:38-38]().

### SmokeConfig, FeatureCoverage, & CapabilityContract
*   **SmokeConfig**: Configuration container for the smoke test suite, defining targets and the provider matrix [smoke/lib/config.py:175-188]().
*   **CapabilityContract**: Deterministic checks ensuring upstream providers satisfy required feature sets (streaming, tool calls, images) [smoke/README.md:14-16]().

Sources: [smoke/lib/config.py:175-188](), [smoke/README.md:14-16]().

### Managed Env & Locked Field
*   **Managed Env**: The configuration persistence layer managed via the Admin UI.
*   **Locked Field**: Settings fields overridden or locked by explicit environment variables present at startup [src/free_claude_code/config/settings.py:60-69]().

Sources: [src/free_claude_code/config/settings.py:60-69]().

### Provider Model Ref & Wire API
*   **Provider Model Ref**: The full string identifier for a model prefixed by provider type (e.g., `nvidia_nim/nvidia/nemotron-3-ultra-550b-a55b`) [src/free_claude_code/config/settings.py:47-58]().
*   **Wire API**: The Anthropic-compatible or OpenAI-compatible HTTP interfaces exposed by the proxy [README.md:32-32]().

Sources: [README.md:32-32](), [src/free_claude_code/config/settings.py:47-58]().

---

## Technical Mapping: Natural Language to Code Entity

### Request Lifecycle Mapping
This diagram maps high-level request handling concepts to code entities in the execution and routing layers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["Incoming API Request"]
        LEASE["Get Generation Lease"]
        ROUT["Route to Tier (Sonnet/Haiku)"]
        EXEC["Execute Attempt Loop"]
    end

    subgraph "Code Entity Space"
        M_REQ["MessagesRequest [src/free_claude_code/core/anthropic/models.py]"]
        P_GEN["ProviderRuntime [src/free_claude_code/providers/runtime/__init__.py]"]
        M_ROUTER["ModelRouter [src/free_claude_code/config/settings.py]"]
        P_EXEC["ProviderExecutor [src/free_claude_code/providers/admission.py]"]
    end

    REQ --> M_REQ
    M_REQ --> P_GEN
    P_GEN --> M_ROUTER
    M_ROUTER --> P_EXEC

    P_EXEC -.-> ROUT
    P_GEN -.-> LEASE
```
Sources: [src/free_claude_code/config/settings.py:60-128](), [src/free_claude_code/providers/openai_chat/profiles.py:115-132]().

### Configuration & Provider Mapping
This diagram maps provider configuration and runtime discovery concepts to implementation classes.

```mermaid
graph LR
    subgraph "Natural Language Space"
        DESC["Provider Catalog Descriptor"]
        PROF["OpenAI Chat Profile"]
        CONF["Validated Settings"]
    end

    subgraph "Code Entity Space"
        P_DESC["ProviderDescriptor [src/free_claude_code/config/provider_catalog.py]"]
        O_PROF["OpenAIChatProfile [src/free_claude_code/providers/openai_chat/profiles.py]"]
        S_CONF["Settings [src/free_claude_code/config/settings.py]"]
    end

    CONF --- S_CONF
    S_CONF --> P_DESC
    P_DESC --> O_PROF
```
Sources: [src/free_claude_code/config/provider_catalog.py:115-134](), [src/free_claude_code/config/settings.py:60-69](), [src/free_claude_code/providers/openai_chat/profiles.py:115-132]().

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Provider Model Ref** | The full string identifier for a model (e.g., `nvidia_nim/nvidia/nemotron-3-ultra-550b-a55b`). | [src/free_claude_code/config/settings.py:47-58]() |
| **Connected Account** | A provider authentication method using a user's existing login/session rather than a static API key. | [src/free_claude_code/config/provider_catalog.py:108-114]() |
| **Wire API** | The Anthropic-compatible or OpenAI-compatible HTTP interface exposed by the proxy. | [README.md:32-32]() |
| **Reasoning Encoder** | Logic that translates Anthropic `thinking` requests into provider-specific fields like `reasoning_effort`. | [src/free_claude_code/providers/openai_chat/profiles.py:115-132]() |
| **Managed Env** | The environment configuration schema managed by settings validation. | [src/free_claude_code/config/settings.py:60-69]() |
| **Capability Contract** | A suite of tests ensuring a provider supports required features like `tools` or `images`. | [smoke/lib/config.py:175-188]() |

Sources: [README.md:32-32](), [src/free_claude_code/config/settings.py:47-69](), [src/free_claude_code/config/provider_catalog.py:108-114](), [src/free_claude_code/providers/openai_chat/profiles.py:115-132](), [smoke/lib/config.py:175-188]().