<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 14 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/proxy/forwarder.rs](src-tauri/src/proxy/forwarder.rs)
- [src-tauri/src/proxy/handlers.rs](src-tauri/src/proxy/handlers.rs)
- [src-tauri/src/proxy/providers/codex_chat_history.rs](src-tauri/src/proxy/providers/codex_chat_history.rs)
- [src-tauri/src/proxy/providers/transform_codex_responses_xai_sanitize.rs](src-tauri/src/proxy/providers/transform_codex_responses_xai_sanitize.rs)
- [src-tauri/src/proxy/providers/transform_gemini.rs](src-tauri/src/proxy/providers/transform_gemini.rs)
- [src-tauri/src/proxy/usage/logger.rs](src-tauri/src/proxy/usage/logger.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)

</details>



## Purpose and Scope

This page provides a comprehensive reference of codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the CC Switch application. It bridges natural language descriptions with precise code entities across all managed AI CLI applications (Claude Code, Claude Desktop, Codex, Gemini CLI, Grok Build, OpenCode, OpenClaw, Hermes Agent, Pi, MiniMax Code, Kimi Code, DeepSeek Harness, Oh My Pi) and core subsystems.

Sources: [package.json:2-5](), [src/types.ts:1-12]()

---

## Core Concepts

### Provider
A **Provider** is a logical grouping of credentials and configuration settings for a specific AI service. It acts as a configuration profile that can be switched into the "Live Configuration" of a supported AI CLI tool.
*   **Implementation**: Defined as a TypeScript interface `Provider` [src/types.ts:12-32]() and corresponding backend models in Rust.
*   **Data Flow**: Providers are stored in the SQLite database and, when activated, their configuration settings are written to the physical configuration files of the target application (e.g., `settings.json` for Claude Code or `config.toml` for Codex) via backend services [src-tauri/src/proxy/forwarder.rs:1-30]().
*   **Metadata**: Advanced settings like custom endpoints, proxy modes, and API formats are managed within the provider metadata structures (`ProviderMeta`) [src/types.ts:176-218]().

### Live Configuration (Live Config)
The actual configuration file used by the AI CLI tools on the local file system. CC Switch manages provider switching by atomically updating these files.
*   **Claude Code**: `~/.claude/settings.json` [src-tauri/Cargo.toml:39-40]()
*   **Codex**: `~/.codex/auth.json` and `~/.codex/config.toml` [src-tauri/src/proxy/handlers.rs:108-114]()
*   **OpenClaw / Hermes / DeepSeek Harness**: Managed via respective configuration files and workspace directories [CHANGELOG.md:22-22]()

### AppType / AppId
An enumeration identifying the supported AI applications managed by CC Switch.
*   **Values**: `claude`, `claude-desktop`, `codex`, `gemini`, `grokbuild`, `opencode`, `openclaw`, `hermes`, `pi`, `mcode`, `kimi`, `dsh`, `omp`.
*   **Implementation**: `AppType` enum in Rust [src-tauri/src/proxy/forwarder.rs:36-36]() and corresponding app identifiers in the frontend [src/types.ts:1-11]().

### Common Config Snippet
A reusable fragment of configuration that can be merged into any provider's settings, preventing the loss of tool-specific customizations during provider switching [src/types.ts:179-180]().

Sources: [src/types.ts:1-37](), [src-tauri/src/proxy/forwarder.rs:30-40](), [CHANGELOG.md:20-23]()

---

## Technical Terms & Jargon

### SSOT (Single Source of Truth)
Refers to the SQLite database managed by the backend storage layer. While AI tools read from local live configs, CC Switch treats the database as the master record for all providers, MCP servers, prompts, and skills [src-tauri/Cargo.toml:82-82]().

### Proxy Service (Local Router)
A local HTTP server implemented using Axum and Hyper that intercepts requests from AI CLI tools [src-tauri/Cargo.toml:55-60](). It enables features like protocol translation (converting Anthropic Messages API to OpenAI Chat Completions, Responses, or Gemini Native formats), body filtering, and failover routing [src-tauri/src/proxy/forwarder.rs:1-28](), [src-tauri/src/proxy/handlers.rs:30-37]().

### MCP (Model Context Protocol)
A standardized protocol allowing AI models to interact with external tools and data sources. CC Switch provides a unified interface to manage MCP servers across multiple target applications [src-tauri/Cargo.toml:50-50]().

### Thinking Optimizer / Reasoner
A mechanism to handle "thinking" or "reasoning" tokens in model responses (e.g., for DeepSeek R1, OpenAI Codex reasoning models, or Gemini thinking budgets) [src/types.ts:129-166]().

Sources: [src-tauri/Cargo.toml:50-82](), [src-tauri/src/proxy/forwarder.rs:1-28](), [src/types.ts:129-166]()

---

## System Mapping Diagrams

### Entity Relationship: Natural Language to Code
This diagram maps common user-facing concepts to their internal code representations.

Title: Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""A Provider""]
        B[""The Local Proxy Router""]
        C[""Codex Configuration""]
        D[""Unified MCP Service""]
        E[""Hermes Agent Custom Provider""]
        F[""Thinking / Reasoning Optimizer""]
    end

    subgraph "Code Entity Space"
        A1[""interface Provider (TS)""]
        A2[""ProviderMeta (TS)""]
        B1[""forwarder.rs""]
        B2[""handlers.rs""]
        C1[""handle_models (Rust)""]
        C2[""codex_chat_history.rs""]
        D1[""rmcp (Rust crate)""]
        D2[""axum Server State""]
        E1[""settings.rs""]
        E2[""AppType (Rust)""]
        F1[""CodexChatReasoning (TS)""]
        F2[""thinking_budget_rectifier.rs""]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2
    E --- E1
    E --- E2
    F --- F1
    F --- F2
```
Sources: [src/types.ts:12-32](), [src-tauri/src/proxy/forwarder.rs:1-30](), [src-tauri/src/proxy/handlers.rs:87-135](), [src/types.ts:158-166]()

### Data Synchronization Pipeline
This diagram illustrates how data flows from configuration presets through the Tauri bridge and persistence layer into local live files.

Title: Data Synchronization Pipeline
```mermaid
sequenceDiagram
    participant UI as "React Preset / Form UI"
    participant IPC as "Tauri IPC Bridge"
    participant RS as "ProxyState / Handlers"
    participant DB as "SQLite Database (SSOT)"
    participant FS as "Local File System (Live Config)"

    UI->>IPC: "invoke('save_provider', { provider })"
    IPC->>RS: "Axum / Tauri Command Handler"
    RS->>DB: "rusqlite Database Transaction"
    DB-->>RS: "Persisted"
    RS->>FS: "Atomic File Write (JSON/TOML/YAML)"
    RS-->>IPC: "Ok(())"
    IPC-->>UI: "Success Response"
```
Sources: [src-tauri/Cargo.toml:82-82](), [src-tauri/src/proxy/handlers.rs:80-85]()

---

## Domain Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **BYOK** | Bring Your Own Key | Using personal API keys instead of managed or relay accounts. | [src/types.ts:62-62]() |
| **IPC** | Inter-Process Communication | Communication bridge between the React frontend and Rust backend via Tauri. | [package.json:23-23]() |
| **OMO** | Oh My OpenCode | Specialized category/preset configuration for OpenCode. | [src/types.ts:9-10]() |
| **JSONL** | JSON Lines | File format used for session history logs in AI CLI tools. | [CHANGELOG.md:10-10]() |
| **MCP** | Model Context Protocol | Standard protocol for connecting AI models to external tools. | [src-tauri/Cargo.toml:50-50]() |
| **WSL** | Windows Subsystem for Linux | Supported environment for cross-platform terminal integration and DSH. | [CHANGELOG.md:22-22]() |
| **SSOT** | Single Source of Truth | Centralized SQLite database storage for data consistency. | [src-tauri/Cargo.toml:82-82]() |
| **TOML** | Tom's Obvious Minimal Language | Configuration format used by Codex `config.toml`. | [package.json:89-89]() |
| **SSE** | Server-Sent Events | Streaming protocol used for token generation outputs. | [src-tauri/src/proxy/handlers.rs:21-25]() |

Sources: [package.json:23-89](), [src/types.ts:9-62](), [src-tauri/Cargo.toml:50-82](), [CHANGELOG.md:10-22]()