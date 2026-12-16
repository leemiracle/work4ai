<!-- source: DeepWiki mcp.deepwiki.com · repo coleam00/Archon · page 8 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [packages/core/src/config/config-loader.test.ts](packages/core/src/config/config-loader.test.ts)
- [packages/core/src/config/config-loader.ts](packages/core/src/config/config-loader.ts)
- [packages/core/src/config/config-types.ts](packages/core/src/config/config-types.ts)
- [packages/docs-web/src/content/docs/reference/configuration.md](packages/docs-web/src/content/docs/reference/configuration.md)
- [packages/docs-web/src/content/docs/reference/security.md](packages/docs-web/src/content/docs/reference/security.md)
- [packages/paths/src/telemetry.test.ts](packages/paths/src/telemetry.test.ts)
- [packages/paths/src/telemetry.ts](packages/paths/src/telemetry.ts)
- [packages/server/src/index.ts](packages/server/src/index.ts)

</details>



The Configuration page serves as an overview of Archon's layered configuration system, which balances global user preferences, project-specific requirements, run-scoped overrides, and environment variables. This system ensures that AI agents operate with the correct context, model tiers, credentials, and constraints across various execution environments.

For detailed information on specific configuration subsystems, see the child pages:
- [Project and Run Configuration](#8.1) — Document the config schema, `RepoConfigLoader`, run-config sparse layers, and inheritance into worktrees [packages/docs-web/src/content/docs/reference/configuration.md:1-127]().
- [Codebase Registration and Environment Variables](#8.2) — Document codebase registration, codebases table, env management endpoints, `allow_env_keys`, and per-user AI prefs [packages/docs-web/src/content/docs/reference/configuration.md:1-127]().

## Configuration Hierarchy and Priority

Settings are evaluated through a strict priority cascade where later layers override earlier ones. The core merge logic is managed by configuration loading utilities [packages/core/src/config/config-loader.ts:1-18]().

1. **Built-in Defaults**: Sensible built-in defaults [packages/docs-web/src/content/docs/reference/configuration.md:45-56]().
2. **Global Config**: User-wide preferences stored at `~/.archon/config.yaml` [packages/docs-web/src/content/docs/reference/configuration.md:16-31]().
3. **Repo Config**: Project-specific settings defined in `.archon/config.yaml` [packages/docs-web/src/content/docs/reference/configuration.md:35-43]().
4. **Environment Variables**: Process-level overrides [packages/docs-web/src/content/docs/reference/configuration.md:45-56]().
5. **Per-user AI Preferences**: Personal assistant selections, tiers, and custom aliases for the acting user [packages/docs-web/src/content/docs/reference/configuration.md:45-56]().
6. **Run-scoped Config**: Sparse configuration layers supplied via `--config` files for a single invocation [packages/docs-web/src/content/docs/reference/configuration.md:45-56]().
7. **Explicit Model Bindings**: Direct CLI flags or API parameters like `--model` [packages/docs-web/src/content/docs/reference/configuration.md:45-56]().

**Diagram: Configuration Resolution and Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        DEFAULTS["Built-in Defaults"]
        GLOBAL["Global YAML ~/.archon/config.yaml"]
        REPO["Repo YAML .archon/config.yaml"]
        ENV_VARS["Environment Variables"]
        USER_AI_PREFS["Per-user AI preferences"]
        RUN_CONFIG["Run config --config"]
        EXPLICIT_MODEL["Explicit run model bindings --model"]
    end

    subgraph "Code Entity Space"
        LOADER["packages/core/src/config/config-loader.ts: loadConfig()"]
        TYPES["packages/core/src/config/config-types.ts: MergedConfig"]
        VALIDATOR["packages/workflows/src/model-validation.ts: buildAiProfile()"]
    end

    DEFAULTS --> LOADER
    GLOBAL --> LOADER
    REPO --> LOADER
    ENV_VARS --> LOADER
    USER_AI_PREFS --> LOADER
    RUN_CONFIG --> LOADER
    EXPLICIT_MODEL --> LOADER
    LOADER --> TYPES
    TYPES --> VALIDATOR
```

Sources: [packages/core/src/config/config-loader.ts:1-18](), [packages/docs-web/src/content/docs/reference/configuration.md:45-56]()

## Configuration Layers and Layouts

Archon divides persistent configuration between user-level home directories and repository roots.

### User-Level Configuration (~/.archon/)
The user home directory contains global defaults, active workspaces, workflow definitions, logs, and SQLite state when PostgreSQL is not configured. Global settings such as `defaultAssistant`, streaming modes for chat adapters, and default concurrency limits reside in `~/.archon/config.yaml` [packages/core/src/config/config-types.ts:143-199](). Credentials and environment variables are also managed here via `~/.archon/.env` [.env.example:1-40]().

### Repository-Level Configuration (.archon/)
Repositories self-document their operational boundaries via `.archon/config.yaml`, specifying worktree parameters, documentation paths, and project-specific execution rules [packages/docs-web/src/content/docs/reference/configuration.md:35-43]().

### Run-Scoped Configuration
For individual workflow executions, temporary or sparse config layers can be injected without altering persistent files. Using flags like `--config <path>` or explicit model options merges runtime options directly into the execution context [packages/docs-web/src/content/docs/reference/configuration.md:45-57]().

Sources: [packages/core/src/config/config-types.ts:143-199](), [packages/docs-web/src/content/docs/reference/configuration.md:35-57](), [.env.example:1-40]()

## Model Aliases, Tiers, and User Preferences

Workflows decouple model strings by referencing abstract tiers (`small`, `medium`, `large`) or custom aliases (`@mini`, `@reasoning`) [packages/core/src/config/config-types.ts:162-174](). These configurations are validated and normalized into runtime profiles by model validation layers [packages/core/src/config/config-loader.ts:18](), specifically via `buildAiProfile()` [packages/core/src/config/config-loader.ts:18]().

User-specific preferences override static files by storing personalized tiers and aliases within database models. The `tiers:` block in `~/.archon/config.yaml` can be configured globally or per user [packages/core/src/config/config-types.ts:162-174]().

**Diagram: Model Tier Resolution Architecture**

```mermaid
graph LR
    subgraph "Natural Language Space"
        WFLOW_REF["Workflow model ref: 'large' or '@mini'"]
        USER_AI_SETTINGS["User AI Settings Panel / CLI"]
        GLOBAL_CONFIG_YAML["~/.archon/config.yaml"]
        REPO_CONFIG_YAML[".archon/config.yaml"]
        RUN_CONFIG_FILE["Run-scoped --config file"]
        CLI_MODEL_FLAG["CLI --model flag"]
    end

    subgraph "Code Entity Space"
        LOADER["packages/core/src/config/config-loader.ts: loadConfig()"]
        MODEL_VALIDATION["packages/workflows/src/model-validation.ts: buildAiProfile()"]
        PROVIDER_REGISTRY["packages/core/src/providers/register-host-providers.ts: registerHostProviders()"]
    end

    GLOBAL_CONFIG_YAML --> LOADER
    REPO_CONFIG_YAML --> LOADER
    USER_AI_SETTINGS --> LOADER
    RUN_CONFIG_FILE --> LOADER
    CLI_MODEL_FLAG --> LOADER
    LOADER --> MODEL_VALIDATION
    WFLOW_REF --> MODEL_VALIDATION
    MODEL_VALIDATION --> PROVIDer_REGISTRY["packages/core/src/providers/register-host-providers.ts"]
```

Sources: [packages/core/src/config/config-loader.ts:18](), [packages/core/src/config/config-types.ts:162-174]()

## Related Child Pages

- For detailed configuration schemas, validation rules, and worktree inheritance, see [Project and Run Configuration](#8.1).
- For database tables, environment variable allowlists (`allow_env_keys`), and codebase registration flows, see [Codebase Registration and Environment Variables](#8.2).

Sources: [packages/docs-web/src/content/docs/reference/configuration.md:1-127]()

---

