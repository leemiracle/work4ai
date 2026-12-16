<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 3 Provider Management · fetched 2026-11-13 -->

# Provider Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/live/project/claude.rs](src-tauri/src/live/project/claude.rs)
- [src-tauri/src/mode/contract.rs](src-tauri/src/mode/contract.rs)
- [src-tauri/src/mode/controller.rs](src-tauri/src/mode/controller.rs)
- [src-tauri/src/services/provider/claude_editor.rs](src-tauri/src/services/provider/claude_editor.rs)
- [src-tauri/src/services/provider/mod.rs](src-tauri/src/services/provider/mod.rs)
- [src/config/claudeDesktopProviderPresets.ts](src/config/claudeDesktopProviderPresets.ts)
- [src/config/claudeProviderPresets.ts](src/config/claudeProviderPresets.ts)
- [src/config/codexProviderPresets.ts](src/config/codexProviderPresets.ts)
- [src/config/grokBuildProviderPresets.ts](src/config/grokBuildProviderPresets.ts)
- [src/config/hermesProviderPresets.ts](src/config/hermesProviderPresets.ts)
- [src/config/openclawProviderPresets.ts](src/config/openclawProviderPresets.ts)
- [src/config/opencodeProviderPresets.ts](src/config/opencodeProviderPresets.ts)
- [src/config/piProviderPresets.ts](src/config/piProviderPresets.ts)

</details>



This page provides an architectural overview of CC Switch's provider system. A **provider** is a configuration profile representing an AI service endpoint—including API credentials, base URLs, model catalogs, and specialized capability mappings—that can be activated across supported AI CLI tools [src-tauri/src/provider.rs:10-44](). The provider system serves as the central bridge between user-managed configurations and the native configuration schemas of tools such as Claude Code, Claude Desktop, Codex, Gemini CLI, Grok Build, OpenCode, OpenClaw, Hermes, Pi, and others.

As a parent page, this document outlines the high-level architecture, core data models, and component lifecycles. For comprehensive implementation details, refer to the dedicated child pages below:
- [Provider Presets and Categories](#3.1) — Preset system configurations, categories (`official`, `aggregator`, `third_party`, `cloud`, `cn_official`), search aliases, and icon mapping.
- [Provider UI Components](#3.2) — React components including `ProviderList`, `ProviderCard`, `ProviderActions`, and the Universal Provider Panel.
- [Provider Forms and Dialogs](#3.3) — Application-specific forms and native config editors for adding/editing providers.
- [Provider Backend Services](#3.4) — Rust `ProviderService` handling CRUD, switching logic, live synchronization, and stack/OMO variants [src-tauri/src/services/provider/mod.rs:1-48]().
- [Provider Configuration Formats](#3.5) — JSON, TOML, and YAML format handling, conversion utilities, and app-specific config structures.
- [Provider Metadata and Advanced Settings](#3.6) — Advanced options including test configs, proxy settings, pricing models, custom endpoints, and usage scripts.
- [Auth Center and Managed Accounts](#3.7) — OAuth flows (Claude, ChatGPT/Codex, GitHub Copilot, xAI, Kimi, AGY, DeepSeek), credential storage, token refresh, and quota tracking.

---

## Core Architecture and Data Structures

The provider system manages state across both the SQLite database (Single Source of Truth) and application-specific live configuration files. The backend orchestrates these mutations using a dual-mode strategy depending on whether an application operates in **exclusive mode** (one active provider at a time) or **additive mode** (multiple coexisting providers) [src-tauri/src/mode/controller.rs:48-56]().

```mermaid
classDiagram
    class Provider {
        +String id
        +String name
        +Value settings_config
        +Option~String~ website_url
        +Option~String~ category
        +Option~ProviderMeta~ meta
        +Option~String~ icon
        +Option~String~ icon_color
    }
    
    class ProviderMeta {
        +Option~String~ provider_type
        +Option~UsageScript~ usage_script
        +Option~bool~ common_config_enabled
    }
    
    Provider --> ProviderMeta
```
*Figure 1: Core Rust `Provider` entity structure.*

Sources: [src-tauri/src/provider.rs:10-44](), [src-tauri/src/services/provider/mod.rs:1-48]()

---

## 3.1. Provider Presets and Categories

CC Switch bundles extensive preset collections for each managed application (e.g., Claude, Codex, Pi, OpenClaw, Hermes, Grok Build) [src/config/claudeProviderPresets.ts:77-100](), [src/config/piProviderPresets.ts:102-110](), [src/config/openclawProviderPresets.ts:104-110](), [src/config/hermesProviderPresets.ts:144-150](), [src/config/grokBuildProviderPresets.ts:52-61](). Presets provide pre-configured base URLs, default model selections, and recommended thinking profiles. 

They are categorized into logical groupings (`official`, `cn_official`, `aggregator`, `third_party`, `cloud`) to streamline discovery, and incorporate search aliases and theme attributes for consistent UI presentation.

For details, see [Provider Presets and Categories](#3.1).

Sources: [src/config/claudeProviderPresets.ts:77-100](), [src/config/piProviderPresets.ts:102-110](), [src/config/openclawProviderPresets.ts:104-110](), [src/config/hermesProviderPresets.ts:144-150](), [src/config/grokBuildProviderPresets.ts:52-61]()

---

## 3.2. Provider UI Components

The frontend provider interface is constructed using modular React components. The `ProviderList` manages collection filtering, search, and sorting, while individual entries are rendered via `ProviderCard`. Action handlers (`ProviderActions`) execute operations such as enabling, editing, testing, or removing providers.

For details, see [Provider UI Components](#3.2).

Sources: [src-tauri/src/services/provider/mod.rs:1-48]()

---

## 3.3. Provider Forms and Dialogs

Adding or modifying custom endpoints requires app-specific input validation and schema structuring. The UI provides specialized forms and native configuration editors tailored to the target tool's requirements—such as custom model routing for Codex, TOML syntax for Grok Build, or environment variable injections for Claude Code.

For details, see [Provider Forms and Dialogs](#3.3).

Sources: [src-tauri/src/services/provider/mod.rs:1-48]()

---

## 3.4. Provider Backend Services

The Rust backend coordinates provider persistence and live state synchronization through `ProviderService` [src-tauri/src/services/provider/mod.rs:151-152](). It manages CRUD transactions in SQLite, computes differential patches when switching active providers, handles local proxy takeover routing, and processes stack or OMO (Oh My Pi) variant structures.

```mermaid
graph TB
    subgraph "Backend Service Layer"
        UI_Cmd["Tauri Commands"] --> PS["ProviderService"]
        PS --> DB[("SQLite SSOT")]
        PS --> LiveSync["Live Config Engine"]
        LiveSync --> TargetFiles["App Config Files"]
    end
```
*Figure 2: Backend ProviderService integration pipeline.*

For details, see [Provider Backend Services](#3.4).

Sources: [src-tauri/src/services/provider/mod.rs:1-152]()

---

## 3.5. Provider Configuration Formats

Managed applications consume configurations across varied serialization formats including JSON (`settings.json`), TOML (`config.toml`), and YAML (`config.yaml`). The backend includes parsing, validation, and format conversion utilities to translate between database representations and target file requirements (e.g., `codex_config`, `grok_config`, `dsh_config`, and `claude_desktop_config`) [src-tauri/src/mode/controller.rs:24-40]().

For details, see [Provider Configuration Formats](#3.5).

Sources: [src-tauri/src/mode/controller.rs:24-40]()

---

## 3.6. Provider Metadata and Advanced Settings

Beyond basic API credentials, providers support advanced configurations stored in `ProviderMeta` [src-tauri/src/provider.rs:32-44](). These include endpoint speed-test candidate URLs, global outbound proxy settings, custom pricing configurations, usage tracking scripts, thinking effort profiles, and dynamic remote model fetching capabilities.

For details, see [Provider Metadata and Advanced Settings](#3.6).

Sources: [src-tauri/src/provider.rs:32-44]()

---

## 3.7. Auth Center and Managed Accounts

The Auth Center unifies authentication for OAuth-backed services—including Claude, ChatGPT/Codex, GitHub Copilot, xAI, Kimi, Antigravity (AGY), and DeepSeek. It manages secure credential storage, automated token refresh cycles, quota footers, and managed account layouts.

For details, see [Auth Center and Managed Accounts](#3.7).

Sources: [src-tauri/src/services/provider/mod.rs:1-48]()

---

