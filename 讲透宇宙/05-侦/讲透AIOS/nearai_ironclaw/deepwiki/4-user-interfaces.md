<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 4 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.githooks/pre-commit](.githooks/pre-commit)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/product/ironclaw_assistant/AGENTS.md](crates/product/ironclaw_assistant/AGENTS.md)
- [crates/product/ironclaw_assistant/src/reborn_services.rs](crates/product/ironclaw_assistant/src/reborn_services.rs)
- [crates/product/ironclaw_assistant/src/reborn_services/run_artifact.rs](crates/product/ironclaw_assistant/src/reborn_services/run_artifact.rs)
- [crates/product/ironclaw_assistant/src/reborn_services/run_artifact/timings.rs](crates/product/ironclaw_assistant/src/reborn_services/run_artifact/timings.rs)
- [crates/product/ironclaw_assistant/src/reborn_services/thread_artifact.rs](crates/product/ironclaw_assistant/src/reborn_services/thread_artifact.rs)
- [crates/product/ironclaw_assistant/src/reborn_services/timings_source.rs](crates/product/ironclaw_assistant/src/reborn_services/timings_source.rs)
- [crates/product/ironclaw_assistant/tests/reborn_services_contract.rs](crates/product/ironclaw_assistant/tests/reborn_services_contract.rs)
- [crates/product/ironclaw_webui/CONTRACT.md](crates/product/ironclaw_webui/CONTRACT.md)
- [crates/product/ironclaw_webui/tests/webui_v2_handlers_contract.rs](crates/product/ironclaw_webui/tests/webui_v2_handlers_contract.rs)
- [scripts/ci/check-regression-promotions.py](scripts/ci/check-regression-promotions.py)
- [scripts/ci/test-check-regression-promotions.py](scripts/ci/test-check-regression-promotions.py)
- [tests/fixtures/llm_traces/reborn_qa/README.md](tests/fixtures/llm_traces/reborn_qa/README.md)
- [tests/fixtures/llm_traces/reborn_qa/live_canary/case-manifest.json](tests/fixtures/llm_traces/reborn_qa/live_canary/case-manifest.json)

</details>



This page provides an overview of how IronClaw exposes itself to users and external systems. It covers the primary user-facing interfaces: the terminal-based REPL, the next-generation WebChat v2 browser interface, messaging platforms via WASM isolation, and programmatic HTTP webhooks.

In the **Reborn architecture**, user interfaces interact with the system primarily through the `ProductSurface` trait implemented by `DefaultProductSurface`, which abstracts the underlying `TurnCoordinator`, `HostRuntime`, and database persistence [crates/product/ironclaw_assistant/AGENTS.md:30-34]().

Detailed documentation for each interface lives in the child pages:
- [CLI Interface (REPL)](#4.1) — Command-line REPL: `ironclaw repl/run` commands, interactive input/output, and terminal rendering.
- [WebChat v2 (Web Gateway)](#4.2) — Browser-based UI: React SPA, authentication, SSE event streaming, activity cards, and the `ironclaw_webui` crate [crates/product/ironclaw_webui/CONTRACT.md:1-27]().
- [HTTP Webhooks and OpenAI-Compatible API](#4.3) — HTTP channel, webhook server, HMAC secret validation, and the `ironclaw_openai_compat` crate.
- [WASM Channels](#4.4) — WASM channel system: runtime isolation for Telegram, Discord, Slack, Feishu, and WhatsApp.

---

## Interface Overview

| Interface | Primary Command | Transport / Tech | Role |
|---|---|---|---|
| **CLI / REPL** | `ironclaw repl` | `rustyline` / Stdin | Local development and system management [README.md:169-173](). |
| **WebChat v2** | `ironclaw serve` | React / SSE / Axum | Primary browser-based personal assistant UI [crates/product/ironclaw_webui/CONTRACT.md:8-11](). |
| **OpenAI API** | `/v1/chat/completions` | Axum / JSON | Programmatic access for external clients [crates/product/ironclaw_webui/CONTRACT.md:12-16](). |
| **Messaging** | WASM Adapters | Wasmtime / WIT | Secure bridges to Telegram, Slack, and Discord [README.md:85-94](). |

Sources: [README.md:85-96](), [README.md:169-173](), [crates/product/ironclaw_webui/CONTRACT.md:8-16]()

---

## The Reborn Product Surface

User interfaces in the Reborn runtime do not access internal orchestration logic directly. Instead, they use a stable, redacted view of the system state provided by `ProductSurface` and `RebornServices` [crates/product/ironclaw_assistant/src/reborn_services.rs:1-6](). This boundary ensures that UI handlers only see authorized data and cannot bypass security gates like capability authorization.

### UI Architecture Diagram
**Interface to Kernel Mapping**

```mermaid
graph TD
  subgraph UserLand ["User Interfaces"]
    SPA["ReactSPA (ironclaw_webui)"]
    CLI["CliReplCommand (ironclaw_cli)"]
    API["OpenAIClient (ironclaw_openai_compat)"]
  end

  subgraph Gateway ["Host Gateway (ironclaw_webui)"]
    Auth["WebuiAuthenticator"]
    Router["AxumRouter (webui_serve.rs)"]
    SSE["SseManager"]
  end

  subgraph Kernel ["Reborn Kernel"]
    Surface["DefaultProductSurface"]
    Coord["TurnCoordinator (ironclaw_turns)"]
    Journal["ProcessJournalStore (ironclaw_processes)"]
  end

  SPA -->|"SSE / HTTP"| Router
  CLI --> Surface
  API --> Router
  Router --> Auth
  Auth --> Surface
  Router --> SSE
  Surface --> Coord
  Coord --> Journal
```

Sources: [crates/product/ironclaw_webui/CONTRACT.md:8-27](), [crates/product/ironclaw_assistant/AGENTS.md:30-48]()

---

## WebChat v2 (Web Gateway) — Summary

The **WebChat v2** interface is the flagship browser experience served by `serve_webui_v2` [crates/product/ironclaw_webui/CONTRACT.md:17-21](). It provides a rich dashboard for managing tasks, missions, projects, and extensions.

- **Real-time Timeline**: Uses **Server-Sent Events (SSE)** via `RebornStreamEventsRequest` to stream reasoning tokens, tool activity, and status updates [crates/product/ironclaw_assistant/tests/reborn_services_contract.rs:96]().
- **Authentication**: Supports bearer tokens via `EnvBearerAuthenticator`, `SessionAuthenticator`, and `OidcAuthenticator` [crates/product/ironclaw_webui/CONTRACT.md:99-100]().
- **Admin Surface**: Includes user management and thread scraping via protected admin routes [crates/product/ironclaw_webui/CONTRACT.md:78-83]().

For details, see [WebChat v2 (Web Gateway)](#4.2).

Sources: [crates/product/ironclaw_webui/CONTRACT.md:73-102]()

---

## CLI and REPL Interfaces — Summary

The CLI remains the primary tool for system administrators and developers.
- **REPL & Run**: Interactive sessions and single-shot execution using `ironclaw run` or `ironclaw repl` [README.md:169-173]().
- **Onboarding**: The guided `ironclaw onboard` setup wizard configures initial credentials, database connections, and secret encryption [README.md:52-62]().

For details, see [CLI Interface (REPL)](#4.1).

Sources: [README.md:52-62](), [README.md:169-173]()

---

## Real-Time Event Flow

**Natural Language to Code Entity Space: Event Propagation**

```mermaid
sequenceDiagram
  participant LLM as "LlmProvider"
  participant Loop as "AgentLoopExecutor"
  participant Journal as "ProcessJournalStore"
  participant SSE as "SseManager"
  participant SPA as "ReactSPA"

  LLM->>Loop: "ReasoningContent"
  Loop->>Journal: "UpdateProcessState"
  Journal->>SSE: "BroadcastEvent"
  SSE->>SPA: "RenderChatMessages"
  
  LLM->>Loop: "ToolCall: builtin.shell"
  Loop->>SSE: "BroadcastApprovalCard"
  SPA->>SSE: "ClickApproveButton"
  SSE->>Loop: "ResumeTurn"
```

Sources: [crates/product/ironclaw_assistant/AGENTS.md:30-49](), [tests/fixtures/llm_traces/reborn_qa/README.md:1-10]()

---

## HTTP Webhooks and OpenAI-Compatible API — Summary

IronClaw exposes an OpenAI-compatible API (`/v1/chat/completions`) and webhook ingestion endpoints via the `ironclaw_openai_compat` crate and gateway mounts [crates/product/ironclaw_webui/CONTRACT.md:12-16](). These allow external applications and clients to interact with IronClaw using standard HTTP mechanisms.

For details, see [HTTP Webhooks and OpenAI-Compatible API](#4.3).

Sources: [crates/product/ironclaw_webui/CONTRACT.md:12-16]()

---

## WASM Channels — Summary

WASM channels provide a secure way to extend IronClaw to messaging platforms such as Telegram, Slack, Discord, Feishu, and WhatsApp. Running in isolated Wasmtime component model runtimes, they enforce capability restrictions and credential injection [README.md:85-88]().

For details, see [WASM Channels](#4.4).

Sources: [README.md:85-88]()

---

