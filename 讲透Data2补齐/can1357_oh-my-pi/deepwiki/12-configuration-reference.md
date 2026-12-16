<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 12 Configuration Reference · fetched 2026-11-22 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/settings.md](docs/settings.md)
- [packages/coding-agent/src/config/motion-presets.ts](packages/coding-agent/src/config/motion-presets.ts)
- [packages/coding-agent/src/config/settings.ts](packages/coding-agent/src/config/settings.ts)
- [packages/coding-agent/src/modes/settings.ts](packages/coding-agent/src/modes/settings.ts)
- [packages/coding-agent/src/prompts/spotlight/shape-rule.md](packages/coding-agent/src/prompts/spotlight/shape-rule.md)
- [packages/coding-agent/src/spotlight/shape/command.ts](packages/coding-agent/src/spotlight/shape/command.ts)
- [packages/coding-agent/src/spotlight/shape/docs.ts](packages/coding-agent/src/spotlight/shape/docs.ts)
- [packages/coding-agent/src/spotlight/shape/lines.ts](packages/coding-agent/src/spotlight/shape/lines.ts)
- [packages/coding-agent/src/spotlight/shape/outline.ts](packages/coding-agent/src/spotlight/shape/outline.ts)
- [packages/coding-agent/src/spotlight/shape/shape.ts](packages/coding-agent/src/spotlight/shape/shape.ts)
- [packages/coding-agent/src/spotlight/shape/state.ts](packages/coding-agent/src/spotlight/shape/state.ts)
- [packages/coding-agent/src/spotlight/shape/test-runs.ts](packages/coding-agent/src/spotlight/shape/test-runs.ts)
- [packages/coding-agent/src/spotlight/shape/view.ts](packages/coding-agent/src/spotlight/shape/view.ts)
- [packages/coding-agent/src/spotlight/shape/window.ts](packages/coding-agent/src/spotlight/shape/window.ts)
- [packages/coding-agent/test/agent-session-steer-idle-drain.test.ts](packages/coding-agent/test/agent-session-steer-idle-drain.test.ts)
- [packages/coding-agent/test/input-controller-orphan-submit.test.ts](packages/coding-agent/test/input-controller-orphan-submit.test.ts)
- [packages/coding-agent/test/input-controller-slash-history.test.ts](packages/coding-agent/test/input-controller-slash-history.test.ts)
- [packages/coding-agent/test/motion-settings.test.ts](packages/coding-agent/test/motion-settings.test.ts)
- [packages/coding-agent/test/settings-manager.test.ts](packages/coding-agent/test/settings-manager.test.ts)
- [packages/coding-agent/test/spotlight/shape.test.ts](packages/coding-agent/test/spotlight/shape.test.ts)

</details>



This page provides an overview of the configuration mechanisms in oh-my-pi, covering configuration formats, layering, discovery, and how global, project, model, and environment settings interact at a high level. It serves as a guide to understanding the main configuration components and their interrelations within the system.

For detailed, in-depth documentation of specific configuration areas, please see the linked child pages:
- [Settings Schema](#12.1) — Complete reference for all settings in `settings.json` / `config.yml`, including UI metadata and controls on compaction, TTSR, LSP, edit modes, and tool enablement.
- [Model Configuration](#12.2) — Explanation of `models.yml` format, JSON schema bundle, provider and model overrides, custom models, command-backed config values, and discovery configuration.
- [Authentication Configuration](#12.3) — Documentation of authentication mechanisms including API keys, OAuth flows for providers, credential storage, the auth broker, and token refresh management.
- [Environment Variables and Approval Modes](#12.4) — Full reference of environment variables configuring providers, feature flags, runtime behavior, plus approval modes (`always-ask`, `write`, `yolo`), and bash pattern policies.

---

## Configuration System Architecture

oh-my-pi employs a layered configuration system combining multiple sources with clear precedence rules, enabling flexible and context-sensitive configuration. The core configuration interface is managed by the `Settings` class [packages/coding-agent/src/config/settings.ts:1-60](), which is initialized during session and tool startup and coordinates global files, project-local files, CLI overlays, and runtime overrides [docs/settings.md:3-23]().

The settings loader supports the following configuration scopes:

- **Global scope:** Per-user persistent configuration stored primarily in `~/.omp/agent/config.yml`, with legacy support for `settings.json` stored in `~/.omp/agent/settings.json` [docs/settings.md:17-22]().
- **Project scope:** Repository-specific configuration held in the `.omp/config.yml` file inside the working directory [docs/settings.md:19-20]().
- **CLI overlays:** Ephemeral overrides supplied as `--config <file>` overlays or command-line flags, active only during the current process [docs/settings.md:21-22]().
- **Runtime overrides:** In-memory dynamic changes that affect the current execution context but are never persisted [docs/settings.md:21-22]().

### Natural Language Space to Code Entity Space: Settings Initialization

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserConfigFile["User edits ~/.omp/agent/config.yml"]
        ProjectConfigFile["Project sets .omp/config.yml"]
        EnvironmentFlags["Environment variables OMP_*"]
    end
    
    subgraph "Code_Entity_Space"
        SettingsClass["Settings (packages/coding-agent/src/config/settings.ts)"]
        RegistryModule["Registry Handles (packages/coding-agent/src/config/registry.ts)"]
        ModelRegistryClass["ModelRegistry (packages/coding-agent/src/config/model-registry.ts)"]
    end
    
    UserConfigFile -->|parsed by| SettingsClass
    ProjectConfigFile -->|merged by| SettingsClass
    EnvironmentFlags -->|overrides| SettingsClass
    SettingsClass -->|supplies values to| RegistryModule
    SettingsClass -->|configures| ModelRegistryClass

    style SettingsClass fill:none
    style RegistryModule fill:none
    style ModelRegistryClass fill:none
```

Sources:  
[packages/coding-agent/src/config/settings.ts:1-60](),  
[docs/settings.md:17-22]()

---

## Configuration Hierarchy and Precedence

Settings are resolved through an ordered precedence chain combining defaults, global user config, project-specific overrides, CLI overlays, and runtime flags [packages/coding-agent/src/config/settings.ts:2-4](). This layering enables distinct projects to maintain different configurations without affecting the user's overall machine-wide environment [docs/settings.md:3]().

### Configuration Resolution Sequence

```mermaid
sequenceDiagram
    participant CLI as "CLI / Runtime"
    participant SettingsLoader as "Settings.init (packages/coding-agent/src/config/settings.ts)"
    participant FileSystem as "File System (config.yml / settings.json)"
    
    CLI->>SettingsLoader: "Initialize with cwd & agentDir"
    SettingsLoader->>FileSystem: "Read global config (~/.omp/agent/config.yml)"
    SettingsLoader->>FileSystem: "Read project config (.omp/config.yml)"
    SettingsLoader->>SettingsLoader: "Merge with CLI overlays & runtime defaults"
    SettingsLoader-->>CLI: "Return resolved Settings singleton"
```

Sources:  
[packages/coding-agent/src/config/settings.ts:155-183](),  
[docs/settings.md:3-23]()

---

## Core Configuration Domains

oh-my-pi’s configuration divides into four major domains, each with specific formats, storage locations, and subsystems:

| Domain | Files / Artifacts | Description / Role | More Info |
|---|---|---|---|
| **Settings & Operational Preferences** | `~/.omp/agent/config.yml`, `.omp/config.yml`, legacy `settings.json`, `keybindings.json` | Controls UI themes, compaction policies, TTSR, LSP integration, edit modes, tool enablement, and keybindings | For details, see [Settings Schema](#12.1) |
| **AI Models and Providers** | `models.yml`, JSON Schema bundle | Defines model registry, provider API endpoints, provider and model overrides, custom models, and discovery | For details, see [Model Configuration](#12.2) |
| **Authentication & Credentials** | `agent.db` (SQLite), Auth Broker server | Manages API keys, OAuth tokens, credential storage, token refresh, and auth broker flows | For details, see [Authentication Configuration](#12.3) |
| **Environment & Approval Policies** | Environment variables (e.g. `OMP_*`), approval mode flags | Controls runtime feature flags, approval modes (`always-ask`, `write`, `yolo`), bash pattern consent policies | For details, see [Environment Variables and Approval Modes](#12.4) |

Sources:  
[packages/coding-agent/src/config/settings.ts:1-55](),  
[docs/settings.md:13-23]()

---

## Natural Language Space to Code Entity Space: Configuration Domain Wiring

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserYAML["User settings.json / config.yml"]
        ModelYAML["models.yml definitions"]
        EnvConfig["Environment Variables OMP_*"]
    end

    subgraph "Code_Entity_Space"
        SettingsStore["Settings (packages/coding-agent/src/config/settings.ts)"]
        ModelReg["ModelRegistry (packages/coding-agent/src/config/model-registry.ts)"]
        AuthStor["AuthStorage (packages/coding-agent/src/session/auth-storage.ts)"]
        ToolRegistry["Tool Execution Layer"]
    end

    UserYAML -->|loaded into| SettingsStore
    ModelYAML -->|registered in| ModelReg
    EnvConfig -->|injected into| SettingsStore
    SettingsStore -->|configures| ToolRegistry
    AuthStor -->|supplies keys to| ModelReg

    style SettingsStore fill:none
    style ModelReg fill:none
    style AuthStor fill:none
    style ToolRegistry fill:none
```

Sources:  
[packages/coding-agent/src/config/settings.ts:1-60]()

---

## Summary and Next Steps

Configuration in oh-my-pi is organized into clear domains and layered resolution scopes. For detailed references, consult the dedicated child pages:

- [Settings Schema](#12.1)
- [Model Configuration](#12.2)
- [Authentication Configuration](#12.3)
- [Environment Variables and Approval Modes](#12.4)

---

