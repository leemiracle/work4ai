<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 7 Providers, Models and Configuration · fetched 2026-11-16 -->

# Providers, Models and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/provider.rs](crates/config/src/provider.rs)
- [crates/config/src/provider_defaults.rs](crates/config/src/provider_defaults.rs)
- [crates/config/src/provider_kind.rs](crates/config/src/provider_kind.rs)
- [crates/config/src/tests.rs](crates/config/src/tests.rs)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/config/models.rs](crates/tui/src/config/models.rs)
- [crates/tui/src/config/tests.rs](crates/tui/src/config/tests.rs)
- [crates/tui/src/config_persistence.rs](crates/tui/src/config_persistence.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/tui/model_picker.rs](crates/tui/src/tui/model_picker.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of configuration loading, provider management, model route resolution, LLM wire communication, and telemetry within Codewhale. Codewhale relies on an integrated subsystem to parse local `config.toml` profiles, manage credentials, resolve dynamic provider descriptors, and execute HTTP inference requests against OpenAI-compatible and native model endpoints (`[crates/tui/src/config.rs:1-48]()`, `[crates/config/src/lib.rs:1-58]()`).

For deeper technical implementation details, refer to the child pages linked throughout this document.

---

### Configuration System

Codewhale loads layered configuration from `config.toml`, `permissions.toml`, environment variables, and workspace-local `.env` files (`[docs/CONFIGURATION.md:1-16]()`). The configuration loading engine processes user-global settings, profiles, atomic mutations, and secure credential storage via system keyrings or environment fallbacks (`[crates/config/src/lib.rs:102-124]()`).

For details, see [Configuration System](#7.1).

Sources: `[docs/CONFIGURATION.md:1-48]`, `[crates/config/src/lib.rs:102-124]()`

---

### Provider Registry and Route Resolution

The provider registry catalogs available AI services via `ProviderKind` identifiers, static descriptor maps, and live `models.dev` bundles (`[docs/PROVIDERS.md:14-38]`, `[crates/tui/src/config.rs:71-143]()`). The route resolver evaluates capabilities, endpoint readiness, and model constraints to select the optimal execution path during interactive selections or headless runs (`[crates/tui/src/tui/provider_picker.rs:38-50]()`).

For details, see [Provider Registry and Route Resolution](#7.2).

Sources: `[docs/PROVIDERS.md:14-38]`, `[crates/tui/src/config.rs:71-143]`, `[crates/tui/src/tui/provider_picker.rs:38-50]()`

Title: Configuration and Provider Routing Pipeline
```mermaid
graph TD
    UserConfig["ConfigLoad"] -->|Reads| ConfigToml["ConfigToml"]
    ConfigToml -->|Resolves| ProviderIdentity["ProviderIdentity"]
    ProviderIdentity -->|Selects| ProviderKind["ProviderKind"]
    ProviderKind -->|Routes via| RouteResolver["RouteResolver"]
    RouteResolver -->|Dispatches| CodewhaleClient["CodewhaleClient"]
```
Sources: `[crates/tui/src/config.rs:71-143]`, `[crates/config/src/lib.rs:1-58]()`

---

### LLM Client and Wire Formats

Inference execution is handled by `CodewhaleClient`, which manages HTTP sessions, request formatting, streaming chunks, backpressure, and automatic retries (`[crates/tui/src/client.rs:1-41]()`). The client handles chat completions, native responses, and alternative wire protocols (such as Anthropic Messages or reasoning-specific payloads) (`[crates/tui/src/client/chat.rs:1-32]()`).

For details, see [LLM Client and Wire Formats](#7.3).

Sources: `[crates/tui/src/client.rs:1-41]`, `[crates/tui/src/client/chat.rs:1-32]()`

Title: Inference Dispatch and Wire Protocol Routing
```mermaid
graph TD
    ProviderPicker["provider_picker.rs"] -->|Configures| RouteRequest["RouteRequest"]
    RouteRequest -->|Invokes| CodewhaleClient["CodewhaleClient"]
    CodewhaleClient -->|Streams| ChatCompletions["crates/tui/src/client/chat.rs"]
    ChatCompletions -->|Parses SSE| StreamEventBox["StreamEventBox"]
```
Sources: `[crates/tui/src/client.rs:1-41]`, `[crates/tui/src/client/chat.rs:1-32]`, `[crates/tui/src/tui/provider_picker.rs:38-50]()`

---

### Pricing, Billing and Telemetry

Codewhale calculates route billing using internal pricing tables, provider coverage mappings, and scorecards (`[config.example.toml:1-97]()`). The telemetry subsystem (`codewhale_telemetry`) tracks aggregate usage, metrics, duration buckets, and structured exit classes for monitoring execution health (`[crates/cli/src/lib.rs:31-34]()`).

For details, see [Pricing, Billing and Telemetry](#7.4).

Sources: `[crates/cli/src/lib.rs:31-34]`, `[config.example.toml:1-97]()`

---

