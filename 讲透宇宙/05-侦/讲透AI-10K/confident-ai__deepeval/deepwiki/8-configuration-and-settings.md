<!-- source: DeepWiki mcp.deepwiki.com · repo confident-ai/deepeval · page 8 Configuration and Settings · fetched 2026-11-19 -->

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepeval/config/logging.py](deepeval/config/logging.py)
- [deepeval/config/settings.py](deepeval/config/settings.py)
- [deepeval/config/settings_manager.py](deepeval/config/settings_manager.py)
- [deepeval/constants.py](deepeval/constants.py)
- [deepeval/models/retry_policy.py](deepeval/models/retry_policy.py)
- [tests/test_core/conftest.py](tests/test_core/conftest.py)
- [tests/test_core/test_config/test_settings.py](tests/test_core/test_config/test_settings.py)
- [tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py](tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py)
- [tests/test_core/test_evaluation/test_printing.py](tests/test_core/test_evaluation/test_printing.py)
- [tests/test_core/test_models/test_azure_retry_config.py](tests/test_core/test_models/test_azure_retry_config.py)
- [tests/test_core/test_models/test_openai_retry_policy.py](tests/test_core/test_models/test_openai_retry_policy.py)
- [tests/test_core/test_retry_policy.py](tests/test_core/test_retry_policy.py)
- [tests/test_core/test_run/__init__.py](tests/test_core/test_run/__init__.py)
- [tests/test_core/test_run/test_turns_table.py](tests/test_core/test_run/test_turns_table.py)
- [tests/test_core/test_utils.py](tests/test_core/test_utils.py)

</details>



DeepEval's configuration system manages settings, API keys, model provider selection, and evaluation parameters through a unified Pydantic-based `Settings` model. Configuration values are loaded from multiple sources with well-defined precedence rules, and the system provides mechanisms to persist settings to dotenv files or a legacy JSON keystore.

This page documents the configuration architecture, environment variable loading, provider management, and persistence mechanisms.

---

## Configuration Architecture

DeepEval coordinates configuration across the CLI, the runtime environment, and persistent storage. The system bridges "Natural Language Space" (user commands) to "Code Entity Space" (the `Settings` singleton and provider classes).

### Configuration Flow and Persistence
The following diagram illustrates how configuration flows from various sources into the `Settings` model and how the CLI persists changes.

```mermaid
graph TB
    subgraph "Configuration Sources (Precedence: Low → High)"
        Defaults["Field Defaults<br/>(Settings model)"]
        JSON["Legacy JSON Keystore<br/>.deepeval/.deepeval"]
        EnvBase[".env file"]
        EnvAppEnv[".env.&lt;APP_ENV&gt; file"]
        EnvLocal[".env.local file"]
        ProcEnv["Process Environment<br/>(os.environ)"]
    end
    
    subgraph "Settings Model [deepeval.config.settings.Settings]"
        SettingsClass["Settings"]
        Validation["Field Validation<br/>& Coercion"]
        SecretHandling["SecretStr Fields<br/>(API keys)"]
    end
    
    subgraph "CLI Configuration Commands [deepeval.cli.main]"
        Login["deepeval login"]
        SetProvider["deepeval set-&lt;provider&gt;"]
        SettingsCmd["deepeval settings"]
        UnsetCmds["deepeval unset-*"]
    end
    
    subgraph "Persistence Layer"
        UpdatePersist["update_settings_and_persist<br/>(deepeval.config.settings_manager)"]
        DotenvWrite["DotenvHandler.upsert<br/>(deepeval.cli.dotenv_handler)"]
        JSONWrite["KEY_FILE_HANDLER.write_key<br/>(deepeval.key_handler)"]
        SecretFilter["Secret Detection<br/>(_is_secret_key)"]
    end
    
    subgraph "Runtime Access"
        GetSettings["get_settings()"]
        Singleton["Settings singleton instance"]
        RetryPolicy["retry_policy.py"]
    end
    
    Defaults --> SettingsClass
    JSON --> SettingsClass
    EnvBase --> SettingsClass
    EnvAppEnv --> SettingsClass
    EnvLocal --> SettingsClass
    ProcEnv --> SettingsClass
    
    SettingsClass --> Validation
    SettingsClass --> SecretHandling
    
    Login --> UpdatePersist
    SetProvider --> UpdatePersist
    SettingsCmd --> UpdatePersist
    UnsetCmds --> UpdatePersist
    
    UpdatePersist --> DotenvWrite
    UpdatePersist --> JSONWrite
    
    JSONWrite --> SecretFilter
    SecretFilter --> JSON
    DotenvWrite --> EnvLocal
    
    GetSettings --> Singleton
    Singleton --> SettingsClass
    Singleton --> RetryPolicy
```

**Sources:** [deepeval/config/settings.py:1-10](), [deepeval/config/settings_manager.py:63-78](), [deepeval/key_handler.py:186-215](), [deepeval/config/settings.py:106-178]()

---

## Settings Model and Environment Variables

DeepEval uses a Pydantic `BaseSettings` subclass to define all configuration fields [deepeval/config/settings.py:33](). Each field corresponds to an environment variable, with automatic type validation and coercion.

### Settings Singleton
The `get_settings()` function returns a cached singleton instance of the `Settings` class [deepeval/config/settings.py:532](). All environment variables are loaded and validated once at first access. If environment variables are mutated after initialization (e.g., via `monkeypatch` in tests), the singleton automatically refreshes to reflect the new state [tests/test_core/test_config/test_settings.py:61-71]().

### Key Setting Categories

| Category | Example Fields | Purpose |
|----------|---------------|---------|
| **Authentication** | `CONFIDENT_API_KEY`, `OPENAI_API_KEY` | API credentials for various services. |
| **Provider Flags** | `USE_OPENAI_MODEL`, `USE_AZURE_OPENAI` | Toggles for active LLM/embedding providers. |
| **Timeout Control** | `DEEPEVAL_PER_TASK_TIMEOUT_SECONDS_OVERRIDE` | Enforces execution budgets [tests/test_core/test_evaluation/test_execute/test_execute_timeouts.py:18-26](). |
| **Retry Behavior** | `DEEPEVAL_RETRY_MAX_ATTEMPTS`, `DEEPEVAL_RETRY_JITTER` | Configures Tenacity backoff [deepeval/models/retry_policy.py:19-24](). |
| **Tracing** | `CONFIDENT_TRACE_SAMPLE_RATE`, `CONFIDENT_TRACING_ENABLED` | Controls observability and telemetry [deepeval/constants.py:14-18](). |

**Sources:** [deepeval/config/settings.py:22-43](), [deepeval/constants.py:14-39](), [deepeval/models/retry_policy.py:19-32]()

---

## Configuration Sources and Precedence

DeepEval loads configuration from multiple sources with the following precedence (lowest to highest priority):

1.  **Field Defaults**: Defined in the `Settings` class [deepeval/config/settings.py:22-33]().
2.  **Legacy JSON Keystore**: Values from `.deepeval/.deepeval` (deprecated for secrets) [deepeval/config/settings.py:106-178]().
3.  **`.env` file**: Base environment file [deepeval/config/settings.py:212]().
4.  **`.env.<APP_ENV>` file**: Environment-specific file (e.g., `.env.production`) [deepeval/config/settings.py:224]().
5.  **`.env.local` file**: Local overrides [deepeval/config/settings.py:229]().
6.  **Process Environment**: Runtime environment variables (`os.environ`).

### Secret Handling
Secrets (fields typed as `SecretStr`) are protected. The `_is_secret_key` helper identifies these fields to prevent plaintext persistence in non-secure stores [deepeval/config/settings.py:93-104](). If a secret is read from the legacy JSON keyfile, a warning is logged to encourage migration to `.env` files [deepeval/config/settings.py:162-175]().

**Sources:** [deepeval/config/settings.py:106-178](), [deepeval/config/settings.py:191-230](), [tests/test_core/test_config/test_settings.py:15-25]()

---

## Provider Configuration Management

DeepEval supports multiple LLM and embedding providers through a unified interface. Configuration uses `USE_*` flags to select the active provider.

### Provider Selection and Retries
The `switch_model_provider` method in the `Settings.edit()` context allows flipping provider flags while ensuring only one is active [tests/test_core/test_config/test_settings.py:144-154]().

```mermaid
graph LR
    subgraph "Model Integration [deepeval.models]"
        Init["initialize_model()"]
        GetSet["get_settings()"]
        
        subgraph "Retry Logic [retry_policy.py]"
            Tenacity["Tenacity Decorator"]
            ErrorPolicy["ErrorPolicy (transient vs permanent)"]
            Timeout["resolve_effective_attempt_timeout()"]
        end
    end
    
    Init --> GetSet
    GetSet --> Tenacity
    Tenacity --> ErrorPolicy
    Tenacity --> Timeout
    ErrorPolicy -->|Retryable| Tenacity
```

### Retry and Timeout Policies
DeepEval implements a robust retry system using `tenacity`. Each provider has an `ErrorPolicy` defining transient failures (like rate limits) vs. permanent failures (like authentication errors) [deepeval/models/retry_policy.py:153-175](). Execution budgets are managed via `DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS` and an outer deadline tracked in a `ContextVar` [deepeval/models/retry_policy.py:70-93]().

**Sources:** [deepeval/models/retry_policy.py:1-32](), [tests/test_core/test_retry_policy.py:69-78](), [deepeval/config/settings.py:62-66]()

---

## CLI and Persistence

The `update_settings_and_persist` function is the primary entrypoint for applying CLI-driven updates to the live `Settings` singleton and optionally persisting them [deepeval/config/settings_manager.py:63-69]().

### Persistence Logic
- **`DotenvHandler`**: Provides idempotent updates to `.env` files [deepeval/config/settings_manager.py:131-136]().
- **`Settings.edit()`**: A context manager that diffs changes, updates `os.environ`, and triggers persistence [deepeval/config/settings.py:7-10]().
- **JSON Fallback**: Non-secret keys may be synced to the legacy `.deepeval` JSON store for backwards compatibility [deepeval/config/settings.py:106-116]().

**Sources:** [deepeval/config/settings_manager.py:1-5](), [deepeval/config/settings.py:532-550](), [tests/test_core/test_config/test_settings.py:98-110]()

---

## Version and Telemetry

### Version Management
DeepEval versioning is managed through package metadata. The system tracks version strings to ensure compatibility across different environments.

### Telemetry
Telemetry captures usage events to improve the framework. Users can opt-out by setting the `DEEPEVAL_TELEMETRY_OPT_OUT` environment variable to `1` [tests/test_core/conftest.py:48-52]().

**Sources:** [tests/test_core/conftest.py:48-52](), [deepeval/constants.py:1-11]()

---

## Detailed Configuration Topics

- [Project Configuration](#8.1) — Document `pyproject.toml`, dependencies, and project metadata.
- [Settings and Environment Variables](#8.2) — Detailed explanation of the `Settings` object, `.env` loading, and precedence.
- [Provider Configuration Management](#8.3) — API key management, provider switching, and retry policies.
- [Version Management and Telemetry](#8.4) — Telemetry opt-out and version tracking details.

---

