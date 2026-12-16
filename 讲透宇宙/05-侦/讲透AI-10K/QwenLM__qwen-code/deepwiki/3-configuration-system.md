<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · page 3 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/chat-compression-cache-sharing.md](docs/design/chat-compression-cache-sharing.md)
- [docs/users/configuration/settings.md](docs/users/configuration/settings.md)
- [packages/cli/src/acp-integration/acpAgent.worktree.test.ts](packages/cli/src/acp-integration/acpAgent.worktree.test.ts)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/core/__snapshots__/prompts.test.ts.snap](packages/core/src/core/__snapshots__/prompts.test.ts.snap)
- [packages/core/src/core/client.test.ts](packages/core/src/core/client.test.ts)
- [packages/core/src/core/client.ts](packages/core/src/core/client.ts)
- [packages/core/src/core/geminiChat.ts](packages/core/src/core/geminiChat.ts)
- [packages/core/src/core/openaiContentGenerator/prefix-caching.test.ts](packages/core/src/core/openaiContentGenerator/prefix-caching.test.ts)
- [packages/core/src/core/openaiContentGenerator/prefix-caching.ts](packages/core/src/core/openaiContentGenerator/prefix-caching.ts)
- [packages/core/src/core/prompts.test.ts](packages/core/src/core/prompts.test.ts)
- [packages/core/src/core/prompts.ts](packages/core/src/core/prompts.ts)
- [packages/core/src/core/turn.test.ts](packages/core/src/core/turn.test.ts)
- [packages/core/src/core/turn.ts](packages/core/src/core/turn.ts)
- [packages/core/src/services/chatCompressionService.test.ts](packages/core/src/services/chatCompressionService.test.ts)
- [packages/core/src/services/chatCompressionService.ts](packages/core/src/services/chatCompressionService.ts)
- [packages/vscode-ide-companion/schemas/settings.schema.json](packages/vscode-ide-companion/schemas/settings.schema.json)

</details>



The configuration system provides a multi-layered, hierarchical approach to managing application settings, runtime parameters, and model configurations. It resolves settings from multiple sources with well-defined priority rules, supports dynamic reconfiguration during runtime, and maintains backward compatibility through automatic schema migration.

For authentication flow details, see [Authentication Setup](#2.2). For model selection mechanics, see [Model Selection and Providers](#3.4).

---

## Configuration Sources and Priority

The configuration system resolves parameters from multiple sources, evaluated in strict priority order. The resolution logic primarily resides in `loadCliConfig` [packages/cli/src/config/config.ts:42-44]() and `loadSettings` [packages/cli/src/config/settings.ts:890-1039]().

### Priority Resolution Flow

```mermaid
graph TB
    Start["Application Start"]
    ParseCLI["parseArguments()<br/>packages/cli/src/config/config.ts:186-645"]
    LoadSettings["loadSettings()<br/>packages/cli/src/config/settings.ts:890-1039"]
    LoadEnv["loadEnvironment()<br/>packages/cli/src/config/environment.ts"]
    MergeSettings["mergeSettings()<br/>packages/cli/src/config/settings.ts:690-713"]
    ResolveConfig["loadCliConfig()<br/>packages/cli/src/config/config.ts:42-44"]
    ConfigInit["Config.initialize()<br/>packages/core/src/config/config.ts:681-728"]
    
    Start --> ParseCLI
    ParseCLI --> LoadSettings
    LoadSettings --> LoadEnv
    LoadEnv --> MergeSettings
    MergeSettings --> ResolveConfig
    ResolveConfig --> ConfigInit
    
    CLI["CLI Args<br/>--model, --yolo, etc."]
    SysEnv["System Environment<br/>QWEN_API_KEY, etc."]
    DotEnv[".env Files<br/>.qwen/.env"]
    SettingsJSON["settings.json<br/>Hierarchical"]

    ParseCLI --> |"Priority 1 (Highest)"| CLI
    LoadEnv --> |"Priority 2"| SysEnv
    LoadEnv --> |"Priority 3"| DotEnv
    LoadSettings --> |"Priority 4"| SettingsJSON
    
    CLI --> ResolveConfig
    SysEnv --> ResolveConfig
    DotEnv --> ResolveConfig
    SettingsJSON --> ResolveConfig
```
Sources: [packages/cli/src/config/config.ts:186-645](), [packages/cli/src/config/settings.ts:890-1039](), [packages/core/src/config/config.ts:681-728]()

### CLI Argument Resolution

The `parseArguments()` function [packages/cli/src/config/config.ts:186-645]() uses `yargs` to define and parse command-line flags. These flags directly populate the `CliArgs` interface [packages/cli/src/config/config.ts:150-240]().

| Argument | Type | Purpose | Reference |
| :--- | :--- | :--- | :--- |
| `--model` | string | Override model selection | [packages/cli/src/config/config.ts:175]() |
| `--yolo` | boolean | Enable YOLO (no-confirmation) mode | [packages/cli/src/config/config.ts:190]() |
| `--sandbox` | boolean \| string | Enable sandbox execution environment | [packages/cli/src/config/config.ts:178]() |
| `--prompt` | string | Run in non-interactive mode with a specific prompt | [packages/cli/src/config/config.ts:181]() |

Sources: [packages/cli/src/config/config.ts:173-195]()

---

## Settings Hierarchy

Settings are organized in a hierarchy where workspace-level settings take precedence over user-level settings. The system also supports a "System Settings" layer for administrative overrides.

```mermaid
graph TB
    SystemDefaults["System Defaults<br/>system-defaults.json"]
    UserSettings["User Settings<br/>~/.qwen/settings.json"]
    WorkspaceSettings["Workspace Settings<br/>.qwen/settings.json"]
    SystemSettings["System Settings<br/>/etc/qwen-code/settings.json"]
    
    FinalSettings["Merged Settings<br/>LoadedSettings.merged"]
    
    SystemDefaults -->|"Priority 1 (Lowest)"| FinalSettings
    UserSettings -->|"Priority 2"| FinalSettings
    WorkspaceSettings -->|"Priority 3"| FinalSettings
    SystemSettings -->|"Priority 4 (Highest Override)"| FinalSettings
```
Sources: [docs/users/configuration/settings.md:16-30](), [packages/cli/src/config/settings.ts:890-1039]()

### Settings File Locations

The resolution of these paths is handled in `packages/cli/src/config/settings.ts`:

*   **System Defaults**: `getSystemDefaultsPath()` [packages/cli/src/config/settings.ts:70]()
*   **System Settings**: `getSystemSettingsPath()` [packages/cli/src/config/settings.ts:71]()
*   **User Settings**: `getUserSettingsPath()` [packages/cli/src/config/settings.ts:116-118]()
*   **Workspace Settings**: Resolved relative to the current working directory as `.qwen/settings.json` [docs/users/configuration/settings.md:38]()

Sources: [packages/cli/src/config/settings.ts:70-71](), [packages/cli/src/config/settings.ts:116-118](), [docs/users/configuration/settings.md:38]()

### Merge Strategies

The `customDeepMerge` utility [packages/cli/src/utils/deepMerge.ts]() applies specific strategies defined in the `MergeStrategy` enum [packages/cli/src/config/settingsSchema.ts:40]() :

| Strategy | Behavior | Example Use Case |
| :--- | :--- | :--- |
| `REPLACE` | Override with new value (Default) | `general.preferredEditor` |
| `CONCAT` | Concatenate arrays | Legacy tool lists |
| `UNION` | Merge arrays, ensuring unique values | `permissions.allow` |
| `SHALLOW_MERGE` | Shallow merge objects | `mcpServers` |

Sources: [packages/cli/src/config/settingsSchema.ts:40-43]()

---

## Config Object Lifecycle

The `Config` class [packages/core/src/config/config.ts:71-180]() is the central runtime configuration object. It is instantiated in the CLI layer and passed into the core engine.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as gemini.tsx:startInteractiveUI
    participant Load as loadCliConfig()
    participant Config as Config constructor
    participant Init as Config.initialize()
    participant Tools as ToolRegistry
    participant Client as LlmClient
    
    Main->>Load: loadCliConfig(settings, argv)
    Load->>Config: new Config(params)
    Config-->>Load: config instance
    Load-->>Main: config
    Main->>Init: config.initialize()
    Init->>Tools: createToolRegistry()
    Tools-->>Init: ToolRegistry
    Init->>Client: llmClient.initialize()
    Client-->>Init: Client ready
    Init-->>Main: Initialized
```
Sources: [packages/core/src/config/config.ts:71-75](), [packages/core/src/config/config.ts:681-728]()

### Config Constructor and initialize()

The `Config` constructor accepts `ConfigParameters` including model providers and security settings. The `initialize()` method sets up the service graph:
1.  Initializes `FileDiscoveryService` [packages/core/src/config/config.ts:103]().
2.  Sets up `ExtensionManager`.
3.  Initializes `SkillManager` and `SubagentManager` [packages/core/src/config/config.ts:158-176]().
4.  Creates the `ToolRegistry` which aggregates tools from built-ins and extensions [packages/core/src/config/config.ts:134]().
5.  Initializes the `LlmClient` for LLM communication [packages/core/src/config/config.ts:72]().

Sources: [packages/core/src/config/config.ts:71-180](), [packages/core/src/config/config.ts:681-728]()

---

## Settings Reference

The settings schema is defined in `packages/cli/src/config/settingsSchema.ts`.

### Key Categories

| Category | Description | Reference |
| :--- | :--- | :--- |
| **mcpServers** | Configuration for Model Context Protocol servers. | [packages/vscode-ide-companion/schemas/settings.schema.json:6-10]() |
| **general** | Editor preferences, language, theme, and auto-update settings. | [packages/vscode-ide-companion/schemas/settings.schema.json:76-131]() |
| **modelProviders** | Provider configuration and model selection. | [packages/vscode-ide-companion/schemas/settings.schema.json:53-57]() |
| **env** | Environment variables to set as fallback defaults. | [packages/vscode-ide-companion/schemas/settings.schema.json:67-71]() |

Sources: [packages/cli/src/config/settingsSchema.ts:1-197](), [packages/vscode-ide-companion/schemas/settings.schema.json:1-180]()

---

## Settings Migration

The system maintains backward compatibility through automatic schema migration, currently at version 4 [packages/cli/src/config/settings.ts:124]().

### Migration Logic

The `runMigrations()` function handles the evolution of the schema:
*   **Legacy Permissions**: `migrateLegacyPermissions` [packages/cli/src/config/settings.ts:150-185]() converts legacy permission mappings.
*   **Version Tracking**: The `$version` key [packages/cli/src/config/settings.ts:125]() is used to determine if a settings file requires migration.
*   **Renaming Policy**: Settings are renamed from negative (`disable*`) to positive (`enable*`) naming during migration [docs/users/configuration/settings.md:52-60]().

Sources: [packages/cli/src/config/settings.ts:123-185](), [docs/users/configuration/settings.md:52-60]()

---

## Child Pages

For more detailed information, see the following sub-pages:

*   [Configuration Hierarchy](#3.1) — Details on file precedence, deep merging, and disk storage.
*   [Settings Reference](#3.2) — Complete dictionary of all `settings.json` keys, types, and the `.qwenignore` format.
*   [Config Object Lifecycle](#3.3) — Technical deep-dive into the `Config` class, service ownership, and initialization.
*   [Model Selection and Providers](#3.4) — How models are resolved from providers and switched at runtime via `ModelRegistry`.

---

