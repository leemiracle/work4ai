<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 9 LLM Proxy Daemon (rtk-proxy) · fetched 2026-11-19 -->

# LLM Proxy Daemon (rtk-proxy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/guide/proxy/overview.md](docs/guide/proxy/overview.md)
- [src/hooks/init/claude.rs](src/hooks/init/claude.rs)
- [src/hooks/init/codex.rs](src/hooks/init/codex.rs)
- [src/hooks/init/cursor.rs](src/hooks/init/cursor.rs)
- [src/hooks/init/droid.rs](src/hooks/init/droid.rs)
- [src/hooks/init/gemini.rs](src/hooks/init/gemini.rs)
- [src/hooks/init/hermes.rs](src/hooks/init/hermes.rs)
- [src/hooks/init/mod.rs](src/hooks/init/mod.rs)
- [src/hooks/init/pi.rs](src/hooks/init/pi.rs)
- [src/hooks/init/trae.rs](src/hooks/init/trae.rs)
- [src/hooks/init/vibe.rs](src/hooks/init/vibe.rs)
- [src/hooks/session_start.rs](src/hooks/session_start.rs)
- [src/llm_proxy.rs](src/llm_proxy.rs)

</details>



The LLM proxy daemon (`rtk-proxy`, housed in the independent `proxy/` workspace) intercepts provider API traffic to compress request payloads, optimize images, and align prompt caches before requests reach upstream LLM endpoints [docs/guide/proxy/overview.md:10](). While RTK command filters operate locally on shell output [README.md:51](), the proxy operates one layer higher on model provider HTTP streams [docs/guide/proxy/overview.md:10]().

This page provides a high-level overview of the LLM proxy architecture and its compression pipeline. For granular technical specifications, see the child pages:
- [Proxy Architecture and Request Forwarding](#9.1)
- [Proxy Compression Pipeline](#9.2)

```mermaid
Title: "Proxy Lifecycle and CLI Integration Mapping"
graph TD
    subgraph "Natural Language Space"
        Agent["Coding Agent Session"] -->|"Configures ANTHROPIC_BASE_URL"| HTTPTraffic["HTTP Request Stream"]
        SessionHook["SessionStart Keep-Alive Hook"] -->|"Probes Loopback & Spawns"| DaemonManager["Background Daemon Launcher"]
    end

    subgraph "Code Entity Space"
        HTTPTraffic -.->|"Managed via Subcommands"| ProxyCLI["src/llm_proxy.rs::run()"]
        SessionHook -.->|"Evaluated in"| SessionStartMod["src/hooks/session_start.rs::run()"]
        ProxyCLI -->|"Spawns Executable"| ServerMain["proxy/src/server.rs"]
        SessionStartMod -->|"Invokes Process"| ServerMain
    end

    classDef plain stroke:#8c959f,stroke-width:1px,fill:none;
    class Agent,HTTPTraffic,SessionHook,DaemonManager,ProxyCLI,SessionStartMod,ServerMain plain;
```

Sources: `src/llm_proxy.rs`, `src/hooks/session_start.rs`, `docs/guide/proxy/overview.md`

---

## 9.1. Proxy Architecture and Request Forwarding

The `rtk-proxy` service runs as a decoupled background HTTP daemon managed through the `src/llm_proxy.rs` CLI module [src/llm_proxy.rs:1-161](). Because `rtk` is engineered as a synchronous CLI with a strict startup budget (<10ms) and differing licensing terms (Apache-2.0 for the CLI vs. BUSL-1.1 for the proxy daemon), the `proxy/` directory exists as a separate Cargo workspace rather than a linked library dependency [CLAUDE.md:105-129]().

Request routing, upstream provider forwarding (`forward.rs`), context compression relaying (`ccr_forward.rs`), authenticated request relay (`relayed_auth.rs`), pricing/tokenization models, and background service control (`service/`) are structured within `proxy/` [docs/guide/proxy/overview.md:10]().

```mermaid
Title: "Request Interception and Forwarding Flow"
graph LR
    subgraph "Natural Language Space"
        Client["AI Agent Provider Client"] --> Ingress["Proxy Ingress Listener"]
        Ingress --> Upstream["Upstream API Endpoint"]
    end

    subgraph "Code Entity Space"
        Client --> Server["proxy/src/server.rs"]
        Server --> Forward["proxy/src/forward.rs"]
        Forward --> Ccr["proxy/src/ccr_forward.rs"]
        Ccr --> Auth["proxy/src/relayed_auth.rs"]
        Auth --> Upstream
    end

    classDef plain stroke:#8c959f,stroke-width:1px,fill:none;
    class Client,Ingress,Upstream,Server,Forward,Ccr,Auth plain;
```

For complete implementation details on server setup, connection handlers, and SQLite state storage (`store.rs`), see [Proxy Architecture and Request Forwarding](#9.1).

Sources: `src/llm_proxy.rs`, `docs/guide/proxy/overview.md`, `CLAUDE.md`

---

## 9.2. Proxy Compression Pipeline

Incoming API requests pass through a sequence of processing filters designed to reduce input token overhead and preserve provider prompt caching [docs/guide/proxy/overview.md:10-18](). Implemented within `proxy/src/pipeline/`, these stages include ingest filtering, text normalization, data redaction, cache alignment, model routing, and image optimization (`pixel_compress`) [src/llm_proxy.rs:146-153]().

Context analysis modules inspect incoming payloads to categorize token usage (such as tool results, tool executions, duplicate text, and images) and record metrics into the proxy SQLite database for summary reporting via `rtk gain` [src/llm_proxy.rs:136-151]().

For deep technical documentation on engine methods, filter levels, and safety rules, see [Proxy Compression Pipeline](#9.2).

Sources: `src/llm_proxy.rs`, `docs/guide/proxy/overview.md`

---

