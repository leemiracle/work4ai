<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 8 Session and Usage Tracking · fetched 2026-11-13 -->

# Session and Usage Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/session_manager.rs](src-tauri/src/commands/session_manager.rs)
- [src-tauri/src/commands/session_manager_tests.rs](src-tauri/src/commands/session_manager_tests.rs)
- [src-tauri/src/commands/usage.rs](src-tauri/src/commands/usage.rs)
- [src-tauri/src/lightweight.rs](src-tauri/src/lightweight.rs)
- [src-tauri/src/services/exchange_rates.rs](src-tauri/src/services/exchange_rates.rs)
- [src-tauri/src/services/mod.rs](src-tauri/src/services/mod.rs)
- [src-tauri/src/session_manager/cache.rs](src-tauri/src/session_manager/cache.rs)
- [src-tauri/src/session_manager/model.rs](src-tauri/src/session_manager/model.rs)
- [src/components/usage/UsageDisplaySection.tsx](src/components/usage/UsageDisplaySection.tsx)
- [src/components/usage/UsagePage.tsx](src/components/usage/UsagePage.tsx)
- [src/components/usage/format.ts](src/components/usage/format.ts)
- [src/hooks/useAutoExchangeRates.ts](src/hooks/useAutoExchangeRates.ts)

</details>



This page provides a high-level overview of the observability and history features in CC Switch. These features enable users to browse previous AI chat sessions across multiple managed applications, monitor token usage, calculate costs with custom exchange rates and model pricing, track subscription quotas, and monitor endpoint health. 

As a parent page, this document outlines the architecture and components at a macro level. For deep technical details, refer to the linked child pages.

---

## 8.1. Session Manager

The Session Manager provides a unified interface for browsing conversation history across supported AI CLI tools (Claude Code, Codex, Gemini, OpenCode, OpenClaw, Hermes, Grok Build, and Pi). It handles JSONL and SQLite log parsing, caching via `TranscriptCache`, full-text search, and session deletion.

### Session Architecture and Code Mapping

```mermaid
graph TD
    subgraph "Frontend (Natural Language Space)"
        SMP["SessionManagerPage"]
        SMI["SessionMessageItem"]
        TOC["SessionToc"]
    end

    subgraph "Backend (Code Entity Space)"
        SM_CMD["list_sessions (session_manager.rs)"]
        LM_CMD["get_session_messages (session_manager.rs)"]
        CACHE["TranscriptCache (cache.rs)"]
        MODEL["SessionMessage (model.rs)"]
    end

    subgraph "Local Filesystems"
        CL["~/.claude/projects/*.jsonl"]
        CX["~/.codex/sessions/*.jsonl"]
    end

    SMP -- "list_sessions" --> SM_CMD
    SMP -- "get_session_messages" --> LM_CMD
    LM_CMD -- "load_transcript" --> CACHE
    CACHE -- "parse messages" --> MODEL
    MODEL --> SMI
    TOC -- "anchor navigation" --> SMI
    SM_CMD -- "scan files" --> CL
    SM_CMD -- "scan sessions" --> CX
```
Title: "Session Manager Architecture"
Sources: [src-tauri/src/commands/session_manager.rs:15-38](), [src-tauri/src/session_manager/model.rs:11-36](), [src-tauri/src/session_manager/cache.rs:205-206]()

The backend exposes Tauri commands like `list_sessions` and `stream_session_messages` to stream parsed conversation chunks efficiently to the frontend without blocking the main event loop [src-tauri/src/commands/session_manager.rs:16-87]().

For details, see [Session Manager](#8.1).

Sources: [src-tauri/src/commands/session_manager.rs:16-87](), [src-tauri/src/session_manager/model.rs:11-36](), [src-tauri/src/session_manager/cache.rs:205-206]()

---

## 8.2. Usage Query System

The Usage Query System tracks API consumption, calculates costs, manages exchange rates, and provides daily trends. It aggregates data from both live proxy request logs and per-app session importers.

### Usage Data Flow and Currency Conversion

```mermaid
graph LR
    subgraph "Data Sources"
        Proxy["ProxyService (Live Traffic)"]
        Importer["Per-App Session Importers"]
    end

    subgraph "Persistence and Logic"
        DB["Database Usage Queries (usage.rs)"]
        EX["Exchange Rate Service (exchange_rates.rs)"]
    end

    subgraph "Frontend UI"
        UP["UsagePage (UsagePage.tsx)"]
        UD["UsageDashboard"]
        FS["UsageDisplaySection (format.ts)"]
    end

    Proxy -- "log request" --> DB
    Importer -- "sync usage" --> DB
    DB -- "get_usage_summary" --> UD
    EX -- "fetch_usd_rates" --> FS
    FS -- "resolveMoneyDisplay" --> UD
```
Title: "Usage Data Flow and Conversion"
Sources: [src-tauri/src/commands/usage.rs:23-42](), [src-tauri/src/services/exchange_rates.rs:103-136](), [src/components/usage/UsagePage.tsx:15-54](), [src/components/usage/format.ts:187-200]()

Users can view breakdowns by date, model, and application type. Currency formatting utilities handle real-time conversion between USD (stored base currency) and local display currencies (CNY, EUR, JPY, TWD, TRY) using manual rates or auto-synced exchange APIs [src/components/usage/format.ts:25-45](), [src-tauri/src/services/exchange_rates.rs:103-136]().

For details, see [Usage Query System](#8.2).

Sources: [src-tauri/src/commands/usage.rs:23-97](), [src-tauri/src/services/exchange_rates.rs:103-136](), [src/components/usage/UsagePage.tsx:15-54](), [src/components/usage/format.ts:25-220]()

---

## 8.3. Model Pricing Configuration

Model pricing configuration governs how token consumption translates into estimated costs. The backend maintains pricing tables that map model IDs to input, output, cache read, and cache creation costs per million tokens [src-tauri/src/commands/usage.rs:184-237]().

The system integrates with remote metadata sources (such as `models.dev`) to auto-sync pricing defaults while allowing users to override values through the pricing edit modal and custom pricing storage.

For details, see [Model Pricing Configuration](#8.3).

Sources: [src-tauri/src/commands/usage.rs:184-237]()

---

## 8.4. Endpoint Speed Testing and Health Monitoring

Endpoint speed testing evaluates candidate provider URLs for latency and responsiveness. The background stream check service measures Time to First Token (TTFT) and overall round-trip duration.

Health monitoring detects degraded states, tracks error codes (such as rate limits or upstream timeouts), and surfaces health badges in the provider UI to empower automatic failover mechanisms.

For details, see [Endpoint Speed Testing and Health Monitoring](#8.4).

Sources: [src-tauri/src/services/mod.rs:57-63]()

---

## 8.5. Subscription and Quota Tracking

Subscription and quota tracking queries account limits directly from vendor APIs across supported platforms (Claude, Codex/ChatGPT, GitHub Copilot, Grok/xAI, Antigravity, Kimi, and coding plans). 

Quota footers and the account plan UI aggregate remaining limits, reset timers, and tier statuses, providing a comprehensive view of active subscriptions within CC Switch.

For details, see [Subscription and Quota Tracking](#8.5).

Sources: [src-tauri/src/services/mod.rs:39-41]()

---

