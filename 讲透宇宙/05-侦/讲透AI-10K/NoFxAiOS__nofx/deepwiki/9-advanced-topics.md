<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 9 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hook/README.md](hook/README.md)
- [hook/hooks.go](hook/hooks.go)
- [hook/http_client_hook.go](hook/http_client_hook.go)
- [hook/ip_hook.go](hook/ip_hook.go)
- [hook/trader_hook.go](hook/trader_hook.go)
- [market/api_client.go](market/api_client.go)

</details>



This section covers advanced usage scenarios and system customization for experienced users who want to extend or optimize the NOFX trading system. Topics include custom strategy development, adding new exchange integrations, custom and self-hosted AI models, and multi-account and performance tuning.

For basic system setup and configuration, see [Getting Started](#2). For detailed component documentation, see [Backend Components](#4) and [Frontend Components](#5). For trading system internals, see [Trading System Deep Dive](#6).

---

## 9.1 Custom Strategy Development

Strategies define coin selection, indicators, risk controls, and AI prompt customization. The `StrategyConfig` structure supports both AI trading and grid trading modes. This section covers authoring custom strategies and prompts, understanding the `StrategyConfig` schema, and parameter optimization.

For details, see [Custom Strategy Development](#9.1).

---

## 9.2 Adding New Exchange Integrations & Hooks

NOFX uses the `Trader` interface to abstract exchange-specific implementations. Adding a new exchange requires implementing this interface to handle balance, positions, and order execution. Additionally, the system provides a flexible hook mechanism for injecting custom logic, such as proxy/IP routing or modifying HTTP clients.

### The Hook System

The `hook` package provides a generic extension point mechanism, allowing custom logic to be injected without modifying core code [hook/hooks.go:1-3]() . It supports type-safe generic APIs and automatically falls back if a hook is not registered [hook/README.md:7-9]().

```mermaid
graph TD
    subgraph "Core NOFX Logic"
        A[("Core Function A")] --> B{{"hook.HookExec[T](key, args...)"}}
        C[("Core Function C")] --> D{{"hook.HookExec[T](key, args...)"}}
    end

    subgraph "Extension Module"
        E[("hook.RegisterHook(key, HookFunc)")]
        F[("Custom Logic (HookFunc)")]
    end

    B --> F
    D --> F

    style B fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** [hook/hooks.go:1-3](), [hook/README.md:7-9]()

### Available Hooks

The `hook` package defines several constants for specific extension points:
- `GETIP`: Used to retrieve a user-specific IP address, potentially for proxy routing [hook/hooks.go:36]().
- `NEW_BINANCE_TRADER`: Allows modification of the Binance `futures.Client` instance before it's used [hook/hooks.go:37]().
- `NEW_ASTER_TRADER`: Provides a way to modify the `http.Client` used for Aster exchange interactions [hook/hooks.go:38]().
- `SET_HTTP_CLIENT`: A general hook to set or modify an `http.Client` instance, for example, in the market data API client [hook/hooks.go:39](), [market/api_client.go:27-31]().

Each hook returns a specific result type (e.g., `IpResult`, `NewBinanceTraderResult`, `SetHttpClientResult`) which includes an `Err` field and a `GetResult()` method to safely retrieve the modified object [hook/ip_hook.go:5-8](), [hook/trader_hook.go:10-13](), [hook/http_client_hook.go:8-11]().

For details, see [Adding New Exchange Integrations & Hooks](#9.2).

---

## 9.3 Custom & Self-Hosted AI Models

NOFX supports multiple AI models through the `mcp.AIClient` abstraction. This section covers registering custom providers, configuring custom base URLs and model names, and understanding streaming behavior and retries.

For details, see [Custom & Self-Hosted AI Models](#9.3).

---

## 9.4 Multi-Account & Performance Tuning

NOFX supports running multiple traders simultaneously, each with its own exchange account, AI model, and strategy configuration. This enables A/B testing, risk diversification, and competition scenarios. This section also covers performance tuning aspects like scan interval optimization, caching, concurrency, and database tuning for multi-trader deployments.

For details, see [Multi-Account & Performance Tuning](#9.4).

---

