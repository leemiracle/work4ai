<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 6 Caveman Proxy & Gateway · fetched 2026-11-19 -->

# Caveman Proxy & Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/configuration.md](docs/technical/configuration.md)
- [proxy/AGENTS.md](proxy/AGENTS.md)
- [proxy/CLAUDE.md](proxy/CLAUDE.md)
- [proxy/cmd/caveman-proxy/main.go](proxy/cmd/caveman-proxy/main.go)
- [proxy/internal/cloudlink/e2e_test.go](proxy/internal/cloudlink/e2e_test.go)
- [proxy/internal/cloudlink/events.go](proxy/internal/cloudlink/events.go)
- [proxy/internal/cloudlink/link.go](proxy/internal/cloudlink/link.go)
- [proxy/internal/cloudlink/link_test.go](proxy/internal/cloudlink/link_test.go)
- [proxy/internal/cloudlink/pool_test.go](proxy/internal/cloudlink/pool_test.go)
- [proxy/internal/config/config.go](proxy/internal/config/config.go)
- [proxy/internal/config/config_test.go](proxy/internal/config/config_test.go)
- [proxy/internal/gateway/proxy.go](proxy/internal/gateway/proxy.go)
- [proxy/internal/gateway/route.go](proxy/internal/gateway/route.go)
- [proxy/internal/gateway/route_cache.go](proxy/internal/gateway/route_cache.go)
- [proxy/internal/gateway/route_cache_test.go](proxy/internal/gateway/route_cache_test.go)
- [proxy/internal/gateway/route_effort_responses_test.go](proxy/internal/gateway/route_effort_responses_test.go)
- [proxy/internal/gateway/route_effort_test.go](proxy/internal/gateway/route_effort_test.go)
- [proxy/internal/gateway/route_pool.go](proxy/internal/gateway/route_pool.go)
- [proxy/internal/gateway/route_pool_test.go](proxy/internal/gateway/route_pool_test.go)
- [proxy/internal/gateway/route_test.go](proxy/internal/gateway/route_test.go)
- [proxy/internal/standalone/standalone.go](proxy/internal/standalone/standalone.go)
- [proxy/internal/standalone/standalone_test.go](proxy/internal/standalone/standalone_test.go)
- [proxy/providers/openaicompat/openaicompat.go](proxy/providers/openaicompat/openaicompat.go)
- [proxy/providers/openaicompat/openaicompat_test.go](proxy/providers/openaicompat/openaicompat_test.go)
- [proxy/providers/openaicompat/wire_dialect_test.go](proxy/providers/openaicompat/wire_dialect_test.go)
- [proxy/providers/openaicompat/wire_dialect_zones_test.go](proxy/providers/openaicompat/wire_dialect_zones_test.go)

</details>



The **Caveman Proxy** (`caveman-proxy`) is a high-performance reverse proxy and gateway layer designed to intercept traffic between AI agents and LLM providers. While the Caveman Skill reduces **output** tokens through linguistic constraints, the Proxy and its underlying **Engine** focus on reducing **input** tokens by applying structural compression to tool schemas, file contents, logs, and conversation history before they reach the provider [proxy/cmd/caveman-proxy/main.go:1-4]().

It serves as the coordination point for byte-safe provider adapters, credential management (BYOK), and the advanced rewriter/caching subsystems that optimize context windows in real-time.

### System Architecture: Request Flow

The proxy presents provider-compatible HTTP routes on loopback, applies configured transforms, and records local usage [docs/technical/proxy-and-providers.md:3-6](). It is a single-operator developer tool with zero cloud dependencies [proxy/CLAUDE.md:1-4]().

**Gateway Pipeline Overview**
```mermaid
sequenceDiagram
    participant A as "AgentSDKClaudeCodeCodex"
    participant P as "cavemanProxyGateway"
    participant E as "EngineInternalGateway"
    participant U as "UpstreamProviderAnthropicOpenAI"
    
    A->>P: "PostV1MessagesProviderCompatible"
    P->>E: "gatewayProxyInspectTransform"
    E-->>P: "CompactRequestDataOriginalBytesFailOpen"
    P->>U: "ForwardWithProviderCredentialBYOK"
    U-->>P: "ProviderResponseUsageMetadata"
    P-->>A: "ProviderCompatibleResponse"
```
**Sources:** [docs/technical/proxy-and-providers.md:18-30](), [proxy/CLAUDE.md:3-6](), [proxy/internal/gateway/proxy.go]()

---

### Core Components & Child Pages

As a parent page, this document provides a high-level overview of the proxy and gateway subsystems. For deep technical details, implementations, and protocol specifics, please consult the child pages:

- **[Request Pipeline & Routing](#6.1)** — Covers `gateway/proxy.go` lifecycle: authentication prior to route matching, body limits, payload transforms, `doUpstream` safe retries, `route.go`/`route_pool.go` model routing, the `caveman-auto` virtual model, and Cloudlink `Ask`/`Observe` fail-open behavior.
- **[Provider Adapters](#6.2)** — Details `proxy/providers/`: the adapter contract, Anthropic, OpenAI, openaicompat, Bedrock (SigV4, cache points), Gemini, Vertex, Azure OpenAI, content compression, `jsonsplice`, usage accounting, and ChatGPT subscription routes.
- **[Wire Protocol Translation](#6.3)** — Explores `proxy/internal/translate`: cross-grammar translation between Anthropic Messages, OpenAI Chat, and Responses APIs, including streaming re-encoders, effort mapping, and `jsonfast`/`msgbuild` internals.
- **[Prefix Cache & Cache Warming](#6.4)** — Outlines cache prefix invariants, `prefix_monitor`, `store/prefix_cache`, raw pins, provider cache breakpoint planning, cache warm policy/tables, and live-zone compression guards.
- **[Proxy Runtime, Config & Standalone Mode](#6.5)** — Discusses `cmd/caveman-proxy` main entrypoints, `internal/standalone`, `config.go` environment variables, `runstate`, `securehome`, `nativehook`/`nativeruntime` hook budgets and session markers, identity/middleware hardening, and `repointel` indexing.
- **[Stats, Store & Learn Detectors](#6.6)** — Reviews `proxy/internal/store`: SQLite stats/accounting, session sources, learn detectors (cache hygiene, memory health, subagent spend, config trend, procedures), digests, experiments, attribution, pricing, trends, and reports.

---

### Code Entity Map: Proxy to Engine Integration

This diagram bridges the high-level proxy operations with the specific code entities that handle data transformation, routing, and security boundaries.

**Entity Relationship Diagram**
```mermaid
classDiagram
    class cavemanproxyMain {
        +runServe()
        +runNativeHookBridge()
    }
    class gatewayServer {
        +Handler()
        +applyUpstreamAuthFallback()
    }
    class providersAdapter {
        <<interface>>
        +MatchRoute()
        +ResolveUpstreamURL()
        +ExtractCompressible()
    }
    class storeSpendStore {
        +Open(dbPath)
        +AgentEvidenceForBuild()
    }
    class ccrStore {
        +Open(ccrPath)
        +PutOriginals()
    }

    cavemanproxyMain --> gatewayServer : "initializes"
    gatewayServer --> providersAdapter : "dispatches by route"
    gatewayServer --> storeSpendStore : "records telemetry"
    gatewayServer --> ccrStore : "persists recovery bytes"
```
**Sources:** [proxy/cmd/caveman-proxy/main.go:51-82](), [proxy/internal/gateway/auth_fallback.go:14-18](), [proxy/CLAUDE.md:8-17](), [proxy/internal/standalone/standalone_test.go:55-76]()

### Key Files & Locations

| Component | Directory Path | Purpose |
| :--- | :--- | :--- |
| **Binary Entrypoint** | `proxy/cmd/caveman-proxy/` | CLI subcommands for `serve`, `stats`, and `learn` [proxy/cmd/caveman-proxy/main.go:1-17]() |
| **Provider Adapters** | `proxy/providers/` | Byte-safe logic for Anthropic, OpenAI, Bedrock, etc. [proxy/CLAUDE.md:9]() |
| **Gateway Logic** | `proxy/internal/gateway/` | Request lifecycle, fail-open transforms, and auth fallbacks [proxy/CLAUDE.md:10]() |
| **Spend Store** | `proxy/internal/store/` | SQLite-based telemetry for tracking "inferred" savings [proxy/CLAUDE.md:13]() |
| **Configuration** | `proxy/internal/config/` | `caveman.yaml` loader and mode resolution [proxy/CLAUDE.md:12]() |

**Sources:** [proxy/cmd/caveman-proxy/main.go:1-82](), [proxy/CLAUDE.md:1-27](), [docs/technical/proxy-and-providers.md:1-187]()

---

