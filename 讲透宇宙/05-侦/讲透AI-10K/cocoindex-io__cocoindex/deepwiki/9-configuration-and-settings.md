<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 9 Configuration and Settings · fetched 2026-11-19 -->

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/internal_storage.mdx](docs/src/content/docs/advanced_topics/internal_storage.mdx)
- [docs/src/content/docs/advanced_topics/multiple_environments.mdx](docs/src/content/docs/advanced_topics/multiple_environments.mdx)
- [docs/src/content/docs/cli_commands.mdx](docs/src/content/docs/cli_commands.mdx)
- [docs/src/content/docs/faq.mdx](docs/src/content/docs/faq.mdx)
- [docs/src/content/docs/ops/sentence_transformers.mdx](docs/src/content/docs/ops/sentence_transformers.mdx)
- [docs/src/content/docs/programming_guide/app.mdx](docs/src/content/docs/programming_guide/app.mdx)
- [docs/src/content/docs/programming_guide/processing_component.mdx](docs/src/content/docs/programming_guide/processing_component.mdx)
- [python/cocoindex/_internal/environment.py](python/cocoindex/_internal/environment.py)
- [python/cocoindex/_internal/runner.py](python/cocoindex/_internal/runner.py)
- [python/cocoindex/_internal/setting.py](python/cocoindex/_internal/setting.py)
- [python/tests/core/test_default_env.py](python/tests/core/test_default_env.py)
- [python/tests/core/test_environment_close.py](python/tests/core/test_environment_close.py)
- [python/tests/core/test_environment_loop.py](python/tests/core/test_environment_loop.py)
- [python/tests/core/test_target_sink_failure_isolation.py](python/tests/core/test_target_sink_failure_isolation.py)

</details>



This parent page provides a high-level overview of the CocoIndex settings and configuration architecture. CocoIndex uses a centralized configuration system bridging Python and Rust to manage database paths, internal LMDB storage parameters, environment variables, and execution options. For granular details, refer to the child pages covering authentication, multi-tenancy, and database tuning.

---

## Settings Architecture and Initialization

CocoIndex configuration is managed via the `Settings` class (`python/cocoindex/_internal/setting.py:58-62`) and its associated `LmdbSettings` (`python/cocoindex/_internal/setting.py:24-29`). Settings can be loaded automatically from environment variables using `Settings.from_env()` (`python/cocoindex/_internal/setting.py:122-142`) or instantiated programmatically via `EnvironmentBuilder` (`python/cocoindex/_internal/environment.py:113-143`).

```mermaid
graph TB
    subgraph "Python Layer"
        Settings["Settings(python/cocoindex/_internal/setting.py:58)"]
        LmdbSettings["LmdbSettings(python/cocoindex/_internal/setting.py:24)"]
        EnvironmentBuilder["EnvironmentBuilder(python/cocoindex/_internal/environment.py:113)"]
    end

    subgraph "Engine Wire Format"
        EngineDict["_to_engine_dict()(python/cocoindex/_internal/setting.py:111)"]
    end

    EnvironmentBuilder -->|inspects| Settings
    Settings -->|contains| LmdbSettings
    Settings --> EngineDict
```
Sources: [python/cocoindex/_internal/setting.py:24-29](), [python/cocoindex/_internal/setting.py:58-62](), [python/cocoindex/_internal/environment.py:113-143]()

---

## Internal Database Storage and LMDB Tuning

CocoIndex persists target states and memoization results in an LMDB-backed state store [docs/src/content/docs/advanced_topics/internal_storage.mdx:9-10](). The database path (`db_path`) can be configured via the `COCOINDEX_DB` environment variable (`python/cocoindex/_internal/setting.py:12-20`) or programmatically within a lifespan function (`docs/src/content/docs/advanced_topics/internal_storage.mdx:19-26`).

```mermaid
graph LR
    subgraph "Configuration Space"
        EnvVar["COCOINDEX_DB"]
        Lifespan["EnvironmentBuilder.settings(python/cocoindex/_internal/environment.py:126)"]
    end

    subgraph "Code Entities"
        GetDefaultDb["get_default_db_path()(python/cocoindex/_internal/setting.py:12)"]
        SettingsInst["Settings.from_env()(python/cocoindex/_internal/setting.py:122)"]
        LmdbStore["heed::Env / LMDB Store"]
    end

    EnvVar --> GetDefaultDb
    GetDefaultDb --> SettingsInst
    Lifespan --> SettingsInst
    SettingsInst --> LmdbStore
```
Sources: [python/cocoindex/_internal/setting.py:12-20](), [python/python/cocoindex/_internal/environment.py:126](), [python/cocoindex/_internal/setting.py:122-142](), [docs/src/content/docs/advanced_topics/internal_storage.mdx:9-26]()

---

## Configuration Child Pages

For specific configurations, refer to the following dedicated child pages:

- **[Authentication and Secrets Management](#9.1)** — Covers the auth registry, `add_auth_entry`, `ref_auth_entry`, `.env` loading, and connector credentials.
- **[Multiple Environments and Multi-tenancy](#9.2)** — Explains `app_namespace`, explicit `Environment` objects, isolated `db_path` settings, and CLI `@env_name` targeting.
- **[Database Connection and Execution Options](#9.3)** — Details LMDB tuning (`lmdb_map_size`, `lmdb_max_dbs`), `max_inflight_components`, `COCOINDEX_MAX_INFLIGHT_COMPONENTS`, and rate limiting controls.

Sources: [docs/src/content/docs/advanced_topics/multiple_environments.mdx:15-36](), [docs/src/content/docs/advanced_topics/internal_storage.mdx:36-54]()

---

