<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 7 Configuration Management · fetched 2026-11-13 -->

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/misc.rs](src-tauri/src/commands/misc.rs)
- [src-tauri/src/dsh_config.rs](src-tauri/src/dsh_config.rs)
- [src-tauri/src/settings.rs](src-tauri/src/settings.rs)
- [src-tauri/tests/dsh_commands.rs](src-tauri/tests/dsh_commands.rs)
- [src/components/settings/DirectorySettings.tsx](src/components/settings/DirectorySettings.tsx)
- [src/components/settings/sections/AppConfigSection.tsx](src/components/settings/sections/AppConfigSection.tsx)
- [src/hooks/useDirectorySettings.ts](src/hooks/useDirectorySettings.ts)
- [src/hooks/useSettings.ts](src/hooks/useSettings.ts)
- [src/i18n/locales/en.json](src/i18n/locales/en.json)
- [src/i18n/locales/ja.json](src/i18n/locales/ja.json)
- [src/i18n/locales/zh-TW.json](src/i18n/locales/zh-TW.json)
- [src/i18n/locales/zh.json](src/i18n/locales/zh.json)
- [src/types.ts](src/types.ts)

</details>



Purpose: Overview of the configuration system: device settings vs. syncable data, settings structure, and management utilities. Links to child pages.

This page provides an overview of CC Switch's configuration management system, separating device-level preferences from syncable user data, managing path overrides, and orchestrating synchronization across local files and cloud storage.

For specific configuration management features and deep technical details, see the child pages below:
- [Settings System](#7.1) — Detail the `SettingsPage` UI, auto-save vs. manual save behavior, window/theme settings, and restart requirements.
- [Configuration Directory Overrides](#7.2) — Explain directory override functionality for Claude, Codex, Gemini, Grok Build, Pi, and app config directories.
- [Import and Export](#7.3) — Document data export to JSON/SQL, import from live configs, and provider/MCP/skill import workflows.
- [Data Migration](#7.4) — Explain migration from `config.json` to SQLite database, schema versioning, and legacy format handling.
- [Live Configuration Synchronization](#7.5) — Detail the dual-way sync between database and live config files, atomic writes, and backfill during provider switching.
- [Cloud Synchronization](#7.6) — Document WebDAV and S3-compatible auto-sync, protocol versioning, conflict resolution, and manifest-based sync.
- [Project Profiles](#7.7) — Document the project profile system for snapshotting configurations per scope.

---

## Configuration Architecture Overview

CC Switch maintains a clear separation between device-specific settings and syncable operational data to support cross-device cloud synchronization without overwriting local machine configurations.

| Category | Storage Entity | Syncable | Examples |
|----------|                |----------|----------|
| **Syncable Data** | SQLite Database (`cc-switch.db`) | Yes | Providers (`providers`), MCP servers (`mcp_servers`), prompts, skills (`installed_skills`) |
| **Device Settings** | JSON File (`settings.json`) | No | Language, window behavior, directory overrides (`claudeConfigDir`), WebDAV credentials |

The SQLite database acts as the Single Source of Truth (SSOT) for operational records, while `settings.json` stores local Tauri environment preferences managed via `src-tauri/src/settings.rs` and frontend hooks like `useSettings()` [src/hooks/useSettings.ts:81-124]().

### Storage Hierarchy & Code Entity Mapping

```mermaid
graph TB
    subgraph "Code Entity Space: Backend & Frontend Store"
        SettingsRs["src-tauri/src/settings.rs<br/>(AppSettings struct)"]
        Database["cc-switch.db<br/>(SQLite SSOT)"]
        UseSettings["src/hooks/useSettings.ts<br/>(useSettings hook)"]
        UseDir["src/hooks/useDirectorySettings.ts<br/>(useDirectorySettings)"]
    end

    subgraph "Natural Language Space: File System Storage"
        HomeDir["User Home Directory (~/)"]
        SettingsFile["~/.cc-switch/settings.json"]
        AppConfigDir["~/.cc-switch/ (appConfigDir)"]
        ToolConfigs["Tool Configs (~/.claude, ~/.codex, etc.)"]
    end

    HomeDir --> SettingsFile
    HomeDir --> AppConfigDir
    HomeDir --> ToolConfigs
    
    SettingsRs -->|Persists| SettingsFile
    Database -->|SSOT for| ToolConfigs
    UseSettings -->|Orchestrates| SettingsRs
    UseDir -->|Resolves Paths| ToolConfigs
```
**Diagram: Configuration Architecture and Code Association**

Sources: [src-tauri/src/settings.rs:1-10](), [src/hooks/useSettings.ts:81-124](), [src/hooks/useDirectorySettings.ts:140-186]()

---

## Child Page Overviews

### 7.1 Settings System
The settings interface is driven by `SettingsPage` components and hooks such as `useSettingsForm()` [src/hooks/useSettings.ts:87-96]() and `useSettingsMetadata()` [src/hooks/useSettings.ts:117-124](). It supports auto-saving for general preferences and manual confirmation for actions requiring app restarts or directory relocations.
- For details, see [Settings System](#7.1).

Sources: [src/hooks/useSettings.ts:87-124]()

### 7.2 Configuration Directory Overrides
CC Switch allows overriding default paths for managed AI CLI tools (`claudeConfigDir`, `codexConfigDir`, `geminiConfigDir`, etc.). Path resolution is managed by `useDirectorySettings()` [src/hooks/useDirectorySettings.ts:140-186]() and Tauri backend helpers in `src-tauri/src/settings.rs` [src-tauri/src/settings.rs:1-10]().
- For details, see [Configuration Directory Overrides](#7.2).

Sources: [src/hooks/useDirectorySettings.ts:140-186](), [src-tauri/src/settings.rs:1-10]()

### 7.3 Import and Export
Users can export core configuration data to JSON or SQL archives, import live configurations from external tool paths, and bulk-load provider presets, MCP servers, or custom skills.
- For details, see [Import and Export](#7.3).

Sources: [src/hooks/useSettings.ts:81-124]()

### 7.4 Data Migration
CC Switch includes robust schema migration utilities that upgrade legacy JSON configurations (e.g., legacy `config.json`) into the SQLite SSOT structure with backward-compatibility handling.
- For details, see [Data Migration](#7.4).

Sources: [src-tauri/src/settings.rs:1-10]()

### 7.5 Live Configuration Synchronization
Bidirectional synchronization ensures changes in the SQLite database are accurately written out to live configuration files (JSON, TOML, `.env`, dotenv) using atomic writes, patch engines, and backfill protections.
- For details, see [Live Configuration Synchronization](#7.5).

Sources: [src-tauri/src/settings.rs:1-10]()

### 7.6 Cloud Synchronization
Automatic synchronization supports WebDAV and S3-compatible remote storage. It handles conflict resolution, protocol versioning, and manifest-based sync states to keep multi-device environments consistent.
- For details, see [Cloud Synchronization](#7.6).

Sources: [src-tauri/src/settings.rs:1-10]()

### 7.7 Project Profiles
Project profiles permit snapshotting provider, MCP server, skill, and prompt configurations per project directory scope. The `ProfileSwitcher` UI allows switching scopes with dedicated apply semantics.
- For details, see [Project Profiles](#7.7).

Sources: [src/hooks/useSettings.ts:81-124]()

---

## Configuration Write Pipeline

```mermaid
graph LR
    subgraph "Frontend Code Space"
        UseSettings["useSettings()<br/>src/hooks/useSettings.ts"]
        AutoSave["autoSaveSettings()<br/>src/hooks/useSettings.ts"]
    end

    subgraph "IPC Bridge Code Space"
        SaveCmd["save_settings<br/>src-tauri/src/commands/settings.rs"]
    end

    subgraph "Backend Persistence Code Space"
        SettingsStore["settings::save_settings()<br/>src-tauri/src/settings.rs"]
        SettingsJson["settings.json"]
    end

    UseSettings -->|Calls| AutoSave
    AutoSave -->|Invokes IPC| SaveCmd
    SaveCmd -->|Writes| SettingsStore
    SettingsStore -->|Persists| SettingsJson
```
**Diagram: Configuration Write Pipeline and Code Entities**

Sources: [src/hooks/useSettings.ts:205-216](), [src-tauri/src/settings.rs:1-10]()

---

## Summary Table of Configuration Modules

| Module / Hook | Primary Code Entity | Role & Responsibility |
|---------------|---------------------|------------------------|
| **Settings Hook** | `useSettings()` [src/hooks/useSettings.ts:81-124]() | Combines form state, directory overrides, and metadata management. |
| **Directory Hook** | `useDirectorySettings()` [src/hooks/useDirectorySettings.ts:140-186]() | Resolves paths, handles directory browsing dialogs, and defaults. |
| **Backend Store** | `src-tauri/src/settings.rs` [src-tauri/src/settings.rs:1-10]() | Manages app settings structures, defaults, and local file I/O. |

Sources: [src/hooks/useSettings.ts:81-124](), [src/hooks/useDirectorySettings.ts:140-186](), [src-tauri/src/settings.rs:1-10]()

---

