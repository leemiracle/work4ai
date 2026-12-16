<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 9 LLM Integration · fetched 2026-11-16 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/domains/ironclaw_llm/CONTRACT.md](crates/domains/ironclaw_llm/CONTRACT.md)
- [crates/domains/ironclaw_llm/src/config.rs](crates/domains/ironclaw_llm/src/config.rs)
- [crates/domains/ironclaw_llm/src/failover.rs](crates/domains/ironclaw_llm/src/failover.rs)
- [crates/domains/ironclaw_llm/src/lib.rs](crates/domains/ironclaw_llm/src/lib.rs)
- [crates/domains/ironclaw_llm/src/nearai_chat.rs](crates/domains/ironclaw_llm/src/nearai_chat.rs)
- [crates/domains/ironclaw_llm/src/provider.rs](crates/domains/ironclaw_llm/src/provider.rs)
- [crates/domains/ironclaw_llm/src/retry.rs](crates/domains/ironclaw_llm/src/retry.rs)
- [crates/domains/ironclaw_llm/src/rig_adapter.rs](crates/domains/ironclaw_llm/src/rig_adapter.rs)
- [crates/domains/ironclaw_llm/src/token_refreshing.rs](crates/domains/ironclaw_llm/src/token_refreshing.rs)
- [crates/loop/ironclaw_loop_host/src/lib.rs](crates/loop/ironclaw_loop_host/src/lib.rs)
- [crates/loop/ironclaw_loop_host/src/model_gateway.rs](crates/loop/ironclaw_loop_host/src/model_gateway.rs)
- [crates/loop/ironclaw_loop_host/src/system_inference.rs](crates/loop/ironclaw_loop_host/src/system_inference.rs)
- [crates/loop/ironclaw_loop_host/src/system_inference/tests.rs](crates/loop/ironclaw_loop_host/src/system_inference/tests.rs)
- [crates/loop/ironclaw_loop_host/tests/llm_gateway.rs](crates/loop/ironclaw_loop_host/tests/llm_gateway.rs)
- [tests/support/trace_llm.rs](tests/support/trace_llm.rs)

</details>



Purpose and Scope: This section documents how IronClaw communicates with language models: the provider abstraction layer, supported backends, resilience wrappers, authentication, request/response types, and configuration. It covers the core integration logic in `ironclaw_llm` [crates/domains/ironclaw_llm/CONTRACT.md:1-48]() and related configuration resolution in the composition and gateway layers. For agent reasoning and planning details, see [Agent Internals](#5). For workspace embedding generation, see [Data and Memory](#7).

As a parent page, this document provides a high-level architectural overview of the LLM integration system and links to specialized child pages for deep technical dives.

---

## Module Layout and Code Entity Mapping

The LLM subsystem is structured around the `LlmProvider` trait abstraction [crates/domains/ironclaw_llm/src/provider.rs:1-12](), backend implementations (native and registry-based), and a series of decorator-pattern resilience wrappers defined within the `ironclaw_llm` crate [crates/domains/ironclaw_llm/CONTRACT.md:1-48]().

The following diagram bridges natural language provider concepts to their corresponding code symbols and entities in the codebase:

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Provider Trait Abstraction"]
    B["NEAR AI Native Chat Client"]
    C["Rig-Core Adapter Bridge"]
    D["Model Gateway in Loop Host"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    E["LlmProvider trait\n[crates/domains/ironclaw_llm/src/provider.rs:1-12]"]
    F["NearAiChatProvider\n[crates/domains/ironclaw_llm/src/nearai_chat.rs:1-12]"]
    G["RigAdapter~M~\n[crates/domains/ironclaw_llm/src/rig_adapter.rs:44-46]"]
    H["HostManagedModelGateway\n[crates/loop/ironclaw_loop_host/src/model_gateway.rs:4-5]"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [crates/domains/ironclaw_llm/src/provider.rs:1-12](), [crates/domains/ironclaw_llm/src/nearai_chat.rs:1-12](), [crates/domains/ironclaw_llm/src/rig_adapter.rs:44-46](), [crates/loop/ironclaw_loop_host/src/model_gateway.rs:1-15]()

---

## Supported Backends and Provider Chain

IronClaw supports a wide array of LLM backends. While `nearai` is the default, most other providers are managed through a declarative registry resolved via `ProviderRegistry` [crates/domains/ironclaw_llm/src/registry.rs:1-21](). Factory function `create_llm_provider` handles instantiation [crates/domains/ironclaw_llm/src/lib.rs:127-173]().

The system assembles a stack of decorators around the base provider to ensure resilience and efficiency. Every request passes through this decorator chain before reaching the raw backend.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Raw Provider Client"]
    B["Exponential Backoff Retry"]
    C["Task Complexity Smart Routing"]
    D["Fallback Model & Cooldowns"]
    E["Circuit Breaker Protection"]
    F["Response Cache Layer"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    G["LlmProvider\n[crates/domains/ironclaw_llm/src/provider.rs:1-12]"]
    H["RetryProvider\n[crates/domains/ironclaw_llm/src/retry.rs:6-6]"]
    I["SmartRoutingProvider\n[crates/domains/ironclaw_llm/src/smart_routing.rs:110-110]"]
    J["FailoverProvider\n[crates/domains/ironclaw_llm/src/failover.rs:114-114]"]
    K["CircuitBreakerProvider\n[crates/domains/ironclaw_llm/src/circuit_breaker.rs:66-66]"]
    L["CachedProvider\n[crates/domains/ironclaw_llm/src/response_cache.rs:105-105]"]
    end

    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
```
Sources: [crates/domains/ironclaw_llm/src/provider.rs:1-12](), [crates/domains/ironclaw_llm/src/retry.rs:6-6](), [crates/domains/ironclaw_llm/src/smart_routing.rs:110-110](), [crates/domains/ironclaw_llm/src/failover.rs:114-114](), [crates/domains/ironclaw_llm/src/circuit_breaker.rs:66-66](), [crates/domains/ironclaw_llm/src/response_cache.rs:105-105]()

For detailed architectural design of the provider chain and adapters, see [LLM Provider Architecture](#9.1). For specifics on retry policies, circuit breakers, and smart routing, see [Failover, Resilience, and Smart Routing](#9.2).

---

## Authentication, Configuration, and Request Handling

Authentication and session lifecycle management are handled via `SessionManager` [crates/domains/ironclaw_llm/src/session.rs:1-110]() and the `ironclaw_auth` subsystem, supporting both session tokens and API keys for NEAR AI as well as OAuth flows for providers like Anthropic, Gemini, and OpenAI Codex [crates/domains/ironclaw_llm/CONTRACT.md:32-36]().

Model selection policies, vision/image model detection, and operator administrative configurations are managed via configuration rules and policy stores [crates/domains/ironclaw_llm/src/config.rs:1-120](). Prompt envelopes, tool definitions, and structured parsing handle request and response translation across boundaries [crates/domains/ironclaw_llm/src/provider.rs:1-90]().

Sources: [crates/domains/ironclaw_llm/src/session.rs:1-110](), [crates/domains/ironclaw_llm/src/config.rs:1-120](), [crates/domains/ironclaw_llm/src/provider.rs:1-90](), [crates/domains/ironclaw_llm/CONTRACT.md:32-36]()

---

## Child Pages

| Page | Topic |
|---|---|
| [LLM Provider Architecture](#9.1) | `ironclaw_llm` crate: provider trait, rig adapter, decorator chain, model gateway in loop host. |
| [Failover, Resilience, and Smart Routing](#9.2) | `RetryProvider`, `FailoverProvider` cooldowns, `CircuitBreakerProvider`, `SmartRoutingProvider`, response cache, idle watchdog. |
| [NEAR AI Provider Implementation](#9.3) | NEAR AI specifics: session token auth, API key auth, token renewal, message preprocessing, `SessionManager`, nearai bench workflows. |
| [Authentication and OAuth for LLM and Services](#9.4) | `ironclaw_auth` engine: admission, product auth OAuth gate, provider OAuth, MCP OAuth 2.1/DCR, callback infrastructure, E2E auth matrices. |
| [Model Selection and Configuration](#9.5) | Model configuration: operator `llm_admin` services, model selection policy store, provider UI, vision/image model detection, runtime switching. |
| [Request and Response Handling](#9.6) | Prompt construction (system prompt assets, instruction bundles, prompt envelope), tool definitions, golden payload snapshots, response parsing. |

Sources: [crates/domains/ironclaw_llm/CONTRACT.md:1-48]()

---

