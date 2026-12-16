<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · page 2 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/config/src/config_toml.rs](codex-rs/config/src/config_toml.rs)
- [codex-rs/config/src/profile_toml.rs](codex-rs/config/src/profile_toml.rs)
- [codex-rs/config/src/schema.rs](codex-rs/config/src/schema.rs)
- [codex-rs/config/src/types.rs](codex-rs/config/src/types.rs)
- [codex-rs/core-api/src/lib.rs](codex-rs/core-api/src/lib.rs)
- [codex-rs/core/config.schema.json](codex-rs/core/config.schema.json)
- [codex-rs/core/src/config/config_tests.rs](codex-rs/core/src/config/config_tests.rs)
- [codex-rs/core/src/config/mod.rs](codex-rs/core/src/config/mod.rs)
- [codex-rs/core/tests/suite/scenarios.rs](codex-rs/core/tests/suite/scenarios.rs)
- [codex-rs/features/src/feature_configs.rs](codex-rs/features/src/feature_configs.rs)
- [codex-rs/features/src/lib.rs](codex-rs/features/src/lib.rs)
- [codex-rs/features/src/tests.rs](codex-rs/features/src/tests.rs)
- [codex-rs/thread-manager-sample/src/main.rs](codex-rs/thread-manager-sample/src/main.rs)
- [codex-rs/tui/src/local_settings.rs](codex-rs/tui/src/local_settings.rs)
- [codex-rs/tui/src/local_settings_tests.rs](codex-rs/tui/src/local_settings_tests.rs)

</details>



This page documents the fundamental architectural patterns and systems that form the foundation of the Codex codebase. These core concepts are consistent across all execution modes (TUI, CLI, IDE integration, or MCP server) and provide essential abstractions for session management, configuration, security, and feature gating.

For detailed information about specific subsystems built on these concepts, see:
- [Protocol Layer (Submission/Event System)](#2.1) — Document the `Op` submission queue and `Event` stream pattern that coordinates asynchronous communication between the core and frontends.
- [Configuration System](#2.2) — Explain the layered configuration system (CLI args → env vars → `config.toml` → defaults), `ConfigBuilder`, profiles, and cloud requirements.
- [Feature Flags](#2.3) — Document the feature flag system, lifecycle stages (`UnderDevelopment`/`Experimental`/`Stable`/`Deprecated`), and runtime toggles.
- [Sandbox and Approval Policies](#2.4) — Explain sandbox modes (`ReadOnly`/`WorkspaceWrite`/`DangerFullAccess`), approval policies, permission profiles, and the execpolicy engine.

---

## 2.1 The Submission/Event Protocol

Codex employs a **Submission Queue (SQ) / Event Queue (EQ)** asynchronous messaging architecture to decouple UI clients from core agent logic. This design supports:

- Long-running model calls and interactions.
- Interleaved calls to tools and subprocesses.
- Multiplexing multiple threads and frontends observing live state.

### Protocol Flow Overview

- **Frontend** submits user commands as **Operations (`Op`)** into a submission queue.
- **Core** asynchronously consumes these `Op`s, driving conversation turns, model calls, and tool executions.
- **Core** emits **Events (`EventMsg`)** streamed back to clients, reflecting turn progress, approvals, and results.

### Diagram: Submission Protocol Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserIntent["User's Request<br/>'List the files here'"]
    end

    subgraph "CodeEntitySpace"
        subgraph "codex-protocol"
            UserInput["UserInput struct<br/>(codex-rs/core-api/src/lib.rs:62)"]
            EventMsg["EventMsg enum<br/>(codex-rs/core-api/src/lib.rs:143)"]
        end

        subgraph "codex-core"
            ThreadManager["ThreadManager struct<br/>(codex-rs/core-api/src/lib.rs:58)"]
            CodexThread["CodexThread struct<br/>(codex-rs/core-api/src/lib.rs:36)"]
            StartSubmission["StartIfIdleSubmission struct<br/>(codex-rs/core-api/src/lib.rs:52)"]
        end
    end

    UserIntent --> UserInput
    UserInput --> StartSubmission
    StartSubmission --> ThreadManager
    ThreadManager --> CodexThread
    CodexThread --> EventMsg
```

In this flow, a user's natural language request is wrapped as a `UserInput` protocol message, converted into a submission (here `StartIfIdleSubmission`), managed by the `ThreadManager` which controls multiple `CodexThread` sessions, and finally processed to emit streaming `EventMsg`s consumed by the frontend.

For details, see [Protocol Layer (Submission/Event System)](#2.1).

Sources: [codex-rs/thread-manager-sample/src/main.rs:21-63](), [codex-rs/core-api/src/lib.rs:62-62](), [codex-rs/core-api/src/lib.rs:143-143](), [codex-rs/core-api/src/lib.rs:58-58](), [codex-rs/core-api/src/lib.rs:36-36](), [codex-rs/core-api/src/lib.rs:52-52]()

---

## 2.2 Configuration System

Codex features a **layered configuration system** that merges settings supplied via CLI arguments, environment variables, user and project config files, cloud bundles, and built-in defaults into a unified runtime configuration.

### Configuration Layer Hierarchy

Configuration layers are managed by the `ConfigLayerStack` abstraction and combined in priority order:

- **CLI arguments** (highest priority)
- **Environment variables**
- **User profile config files** (`~/.codex/config.toml`)
- **Project-local config** (`.codex/config.toml`)
- **Cloud-provided config bundles**
- **Hardcoded defaults** (lowest priority)

### Diagram: Configuration Layer Stack

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLIArgs["CLI Arguments"]
        EnvVars["Environment Variables"]
        UserConfig["User Config (~/.codex/config.toml)"]
        ProjectConfig["Project Config (.codex/config.toml)"]
        CloudBundle["CloudConfigBundleLoader<br/>(codex-rs/core/src/config/mod.rs:11)"]
        Defaults["Built-in Defaults"]
    end

    ConfigStack["ConfigLayerStack<br/>(codex-rs/core/src/config/mod.rs:13)"]
    FinalConfig["Config struct<br/>(codex-rs/core/src/config/mod.rs:154)"]

    CLIArgs --> ConfigStack
    EnvVars --> ConfigStack
    UserConfig --> ConfigStack
    ProjectConfig --> ConfigStack
    CloudBundle --> ConfigStack
    Defaults --> ConfigStack
    ConfigStack --> FinalConfig
```

### Key Configuration Structures

| Symbol | Location | Purpose |
|---|---|---|
| `ConfigToml` | [codex-rs/config/src/config_toml.rs:166-186]() | Defines schema for `config.toml` files used by users and projects. |
| `ConfigLayerStack` | [codex-rs/core/src/config/mod.rs:13-13]() | Manages multiple configuration sources and their priorities. |
| `ConfigEditsBuilder` | [codex-rs/core/src/config/mod.rs:2-2]() | Builder to apply programmatic edits to configurations. |
| `Config` | [codex-rs/core/src/config/mod.rs:154-154]() | The resolved runtime configuration used by core components. |

For details, see [Configuration System](#2.2).

Sources: [codex-rs/core/src/config/mod.rs:1-154](), [codex-rs/config/src/config_toml.rs:166-186](), [codex-rs/core/src/config/mod.rs:13-13](), [codex-rs/core/src/config/mod.rs:2-2]()

---

## 2.3 Feature Flag System

Codex governs feature accessibility using a centralized **feature flag system** that classifies features by lifecycle stage and enables runtime toggling.

### Feature Lifecycle Stages

Features have defined lifecycle stages modeled by the `Stage` enum:

- **UnderDevelopment**: Internal features not enabled externally.
- **Experimental**: Opt-in features visible in experimental menus with metadata like announcements.
- **Stable**: Fully supported features with standard enable/disable toggles.
- **Deprecated**: Features marked for removal but still present for compatibility.
- **Removed**: Flags kept only for backward compatibility with no effect.

These stages are declared in [codex-rs/features/src/lib.rs:50-67]().

### Diagram: Feature Flag Resolution

```mermaid
graph LR
    FeatureEnum["Feature enum<br/>(codex-rs/features/src/lib.rs:99-163)"]
    LifecycleStage["Stage enum<br/>(codex-rs/features/src/lib.rs:50-67)"]
    FeatureConfigs["Feature Config Toml structs<br/>(codex-rs/features/src/feature_configs.rs:15-155)"]
    RuntimeState["Features state instance<br/>(codex-rs/features/src/lib.rs:75-75)"]

    FeatureEnum --> LifecycleStage
    FeatureEnum --> FeatureConfigs
    FeatureConfigs --> RuntimeState
    LifecycleStage --> RuntimeState
```

For details, see [Feature Flags](#2.3).

Sources: [codex-rs/features/src/lib.rs:50-67](), [codex-rs/features/src/lib.rs:99-163](), [codex-rs/features/src/feature_configs.rs:38-61](), [codex-rs/features/src/feature_configs.rs:15-155](), [codex-rs/features/src/lib.rs:75-75]()

---

## 2.4 Sandbox and Approval Policies

Codex enforces security and execution isolation using **sandbox modes**, **approval policies**, and **permission profiles**, regulating filesystem and network access, tool execution rights, and user confirmations.

### Sandbox Modes

Sandbox modes are defined in the `SandboxMode` enum [codex-rs/core/src/config/mod.rs:116-116]() and constrain the allowed level of filesystem and environment access during tool and command execution:

- **ReadOnly**: Prohibits all writable filesystem and environment mutations.
- **WorkspaceWrite**: Allows writes only in designated workspace directories.
- **DangerFullAccess**: Grants unrestricted access to the filesystem and environment; use with caution.

### Diagram: Security Enforcement Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DangerousRequest["User Request<br/>'Delete all files in /etc'"]
    end

    subgraph "CodeEntitySpace"
        subgraph "codex-core Security"
            Reviewer["ApprovalsReviewer enum<br/>(codex-rs/core/src/config/mod.rs:45)"]
            AskApproval["AskForApproval struct<br/>(codex-rs/core/src/config/mod.rs:138)"]
        end

        subgraph "codex-protocol Models"
            AccessMode["FileSystemAccessMode enum<br/>(codex-rs/core/src/config/mod.rs:134)"]
            SandboxMode["SandboxMode enum<br/>(codex-rs/core/src/config/mod.rs:116)"]
        end
    end

    DangerousRequest --> Reviewer
    Reviewer --> AskApproval
    AskApproval --> AccessMode
    AccessMode --> SandboxMode
```

This flow shows how a user's potentially dangerous request triggers permission checks via configured approval reviewers, which lead to approval requests (`AskForApproval`). These requests enforce restrictions on filesystem access modes, all confined within the chosen sandbox mode.

For details, see [Sandbox and Approval Policies](#2.4).

Sources: [codex-rs/core/src/config/mod.rs:45-45](), [codex-rs/core/src/config/mod.rs:116-116](), [codex-rs/core/src/config/mod.rs:134-134](), [codex-rs/core/src/config/mod.rs:138-138]()

---

## Summary of Core Data Structures

| Symbol | Location | Role |
|---|---|---|
| `CodexThread` | [codex-rs/core-api/src/lib.rs:36-36]() | Manages a single agent thread handling conversation turns. |
| `ThreadManager` | [codex-rs/core-api/src/lib.rs:58-58]() | Coordinates multiple `CodexThread`s and session concurrency. |
| `Op` | [codex-rs/core-api/src/lib.rs:141-145]() | Represents commands or requests submitted into the core. |
| `EventMsg` | [codex-rs/core-api/src/lib.rs:143-143]() | Streamed events emitted by core to frontends, reflecting turn state. |
| `ConfigLayerStack` | [codex-rs/core/src/config/mod.rs:13-13]() | Merges layered configuration sources into a unified runtime config. |
| `ConfigToml` | [codex-rs/config/src/config_toml.rs:166-186]() | Defines configuration schema for user and project TOML files. |
| `Feature` | [codex-rs/features/src/lib.rs:99-163]() | Enumeration of feature flags with lifecycle metadata. |
| `ApprovalsReviewer` | [codex-rs/core/src/config/mod.rs:45-45]() | Enum determining who reviews approval prompts. |
| `PermissionProfile` | [codex-rs/core/src/config/mod.rs:126-126]() | Policy struct defining filesystem, network, and sandbox permissions. |

Sources: [codex-rs/core-api/src/lib.rs:36-36](), [codex-rs/core-api/src/lib.rs:58-58](), [codex-rs/core-api/src/lib.rs:141-145](), [codex-rs/core-api/src/lib.rs:143-143](), [codex-rs/core/src/config/mod.rs:13-13](), [codex-rs/config/src/config_toml.rs:166-186](), [codex-rs/features/src/lib.rs:99-163](), [codex-rs/core/src/config/mod.rs:45-45](), [codex-rs/core/src/config/mod.rs:126-126]()

---

