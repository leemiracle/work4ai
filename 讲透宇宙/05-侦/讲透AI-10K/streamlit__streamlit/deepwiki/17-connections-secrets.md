<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 17 Connections & Secrets · fetched 2026-11-19 -->

# Connections & Secrets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/custom_components/components-e2e-requirements.txt](e2e_playwright/custom_components/components-e2e-requirements.txt)
- [e2e_playwright/lazy_loaded_modules.py](e2e_playwright/lazy_loaded_modules.py)
- [e2e_playwright/lazy_loaded_modules_test.py](e2e_playwright/lazy_loaded_modules_test.py)
- [lib/streamlit/connections/__init__.py](lib/streamlit/connections/__init__.py)
- [lib/streamlit/connections/base_connection.py](lib/streamlit/connections/base_connection.py)
- [lib/streamlit/connections/snowflake_connection.py](lib/streamlit/connections/snowflake_connection.py)
- [lib/streamlit/connections/sql_connection.py](lib/streamlit/connections/sql_connection.py)
- [lib/streamlit/connections/util.py](lib/streamlit/connections/util.py)
- [lib/streamlit/elements/__init__.py](lib/streamlit/elements/__init__.py)
- [lib/streamlit/elements/lib/__init__.py](lib/streamlit/elements/lib/__init__.py)
- [lib/streamlit/runtime/connection_factory.py](lib/streamlit/runtime/connection_factory.py)
- [lib/streamlit/runtime/secrets.py](lib/streamlit/runtime/secrets.py)
- [lib/streamlit/watcher/__init__.py](lib/streamlit/watcher/__init__.py)
- [lib/streamlit/watcher/event_based_path_watcher.py](lib/streamlit/watcher/event_based_path_watcher.py)
- [lib/streamlit/watcher/local_sources_watcher.py](lib/streamlit/watcher/local_sources_watcher.py)
- [lib/streamlit/watcher/path_watcher.py](lib/streamlit/watcher/path_watcher.py)
- [lib/streamlit/watcher/polling_path_watcher.py](lib/streamlit/watcher/polling_path_watcher.py)
- [lib/streamlit/watcher/util.py](lib/streamlit/watcher/util.py)
- [lib/tests/__init__.py](lib/tests/__init__.py)
- [lib/tests/streamlit/connections/base_connection_test.py](lib/tests/streamlit/connections/base_connection_test.py)
- [lib/tests/streamlit/connections/snowflake_connection_test.py](lib/tests/streamlit/connections/snowflake_connection_test.py)
- [lib/tests/streamlit/connections/sql_connection_test.py](lib/tests/streamlit/connections/sql_connection_test.py)
- [lib/tests/streamlit/connections/util_test.py](lib/tests/streamlit/connections/util_test.py)
- [lib/tests/streamlit/runtime/connection_factory_test.py](lib/tests/streamlit/runtime/connection_factory_test.py)
- [lib/tests/streamlit/runtime/secrets_test.py](lib/tests/streamlit/runtime/secrets_test.py)
- [lib/tests/streamlit/watcher/event_based_path_watcher_test.py](lib/tests/streamlit/watcher/event_based_path_watcher_test.py)
- [lib/tests/streamlit/watcher/local_sources_watcher_test.py](lib/tests/streamlit/watcher/local_sources_watcher_test.py)
- [lib/tests/streamlit/watcher/path_watcher_test.py](lib/tests/streamlit/watcher/path_watcher_test.py)
- [lib/tests/streamlit/watcher/polling_path_watcher_test.py](lib/tests/streamlit/watcher/polling_path_watcher_test.py)
- [lib/tests/streamlit/watcher/test_data/__init__.py](lib/tests/streamlit/watcher/test_data/__init__.py)
- [lib/tests/streamlit/watcher/test_data/dummy_module1.py](lib/tests/streamlit/watcher/test_data/dummy_module1.py)
- [lib/tests/streamlit/watcher/test_data/dummy_module2.py](lib/tests/streamlit/watcher/test_data/dummy_module2.py)
- [lib/tests/streamlit/watcher/util_test.py](lib/tests/streamlit/watcher/util_test.py)

</details>



The Connections and Secrets system provides a standardized way for Streamlit applications to securely manage credentials and interact with external data sources. It consists of a high-level `st.connection` API for managing data lifecycles and a robust secrets management layer that integrates with local development and cloud deployments.

### System Overview

The architecture bridges user-defined configurations in `secrets.toml` to live connection objects managed by the Streamlit runtime.

**Data Source Integration Flow**

```mermaid
graph TD
    subgraph "Configuration Space"
        S[".streamlit/secrets.toml"]
        E["Environment Variables"]
    end

    subgraph "Streamlit Runtime"
        SF["connection_factory"]
        SM["Secrets Singleton"]
        CR["@st.cache_resource"]
    end

    subgraph "Connection Entities"
        BC["BaseConnection Implementation"]
        SQL["SQLConnection"]
        SFC["SnowflakeConnection"]
    end

    S --> SM
    E --> SM
    SM --> SF
    SF --> BC
    BC --> SQL
    BC --> SFC
    SF -- "uses" --> CR
```

**Sources:** [lib/streamlit/runtime/connection_factory.py:37-47](), [lib/streamlit/runtime/secrets.py:146-152]()

---

## Connection API & Built-in Connectors

The `st.connection` API is the primary entry point for data access. It utilizes a `connection_factory` to instantiate and manage the lifecycle of connection objects. These objects are automatically cached using `st.cache_resource` logic to ensure that expensive connection setups (like creating a SQLAlchemy Engine) are not repeated on every script rerun.

### Key Components
- **`BaseConnection`**: An abstract base class [lib/streamlit/connections/base_connection.py:28-52]() that defines the interface for all connectors. It provides built-in support for secret lookup via `self._secrets` [lib/streamlit/connections/base_connection.py:112-128]() and automatic reset triggers when secrets change [lib/streamlit/connections/base_connection.py:97-110]().
- **Built-in Connectors**: Streamlit provides several first-party implementations:
    - `SQLConnection`: Manages SQLAlchemy engines for RDBMS access [lib/streamlit/connections/sql_connection.py:55-90]().
    - `SnowflakeConnection`: Provides high-performance access to Snowflake, including Snowpark support [lib/streamlit/connections/snowflake_connection.py:57-64]().
    - `SnowparkConnection`: (Deprecated in favor of `SnowflakeConnection`) A dedicated connector for Snowflake Snowpark [lib/streamlit/runtime/connection_factory.py:45-50]().
- **Connection Factory**: The `connection_factory` function [lib/streamlit/runtime/connection_factory.py:144-213]() handles the discovery of connection classes, either by shorthand names (e.g., `"sql"`) or full module paths.

For details, see [Connection API & Built-in Connectors](#17.1).

**Sources:** [lib/streamlit/connections/base_connection.py:28-110](), [lib/streamlit/runtime/connection_factory.py:42-50](), [lib/streamlit/connections/sql_connection.py:55-56](), [lib/streamlit/runtime/connection_factory.py:144-213]()

---

## Secrets Management

Streamlit's secrets management allows developers to store sensitive information like API keys and database passwords outside of the application code.

### Architecture and Behavior
- **`Secrets` Class**: A singleton [lib/streamlit/runtime/secrets.py:156-160]() that acts as a dictionary-like interface to configuration data. It supports both item access `st.secrets["db_password"]` and attribute access `st.secrets.db_password` [lib/streamlit/runtime/secrets.py:129-141]().
- **Loading Logic**: Secrets are loaded from `.streamlit/secrets.toml` or from environment variables [lib/streamlit/runtime/secrets.py:441-450]().
- **Security**: The `Secrets` object is designed to prevent accidental leakage in logs or tracebacks by providing a custom `__repr__` that hides values when the runtime is active [lib/streamlit/runtime/secrets.py:381-390]().
- **Hot Reloading**: The system uses a `path_watcher` (specifically `EventBasedPathWatcher` or `PollingPathWatcher`) to monitor changes to the `secrets.toml` file. When changes occur, it triggers a `file_change_listener` signal [lib/streamlit/runtime/secrets.py:172-173](), which causes associated connections to call `reset()` [lib/streamlit/connections/base_connection.py:97-110](). The `LocalSourcesWatcher` also plays a role in watching relevant files for changes [lib/streamlit/watcher/local_sources_watcher.py:51-59]().

**Secrets Loading Hierarchy**

```mermaid
graph TD
    subgraph "st.secrets Access"
        AttrDict["AttrDict (Nested Access)"]
    end

    subgraph "Sources"
        TOML[".streamlit/secrets.toml"]
        ENV["Environment Variables"]
        SIS["Snowflake in Streamlit (SiS) Tokens"]
    end

    subgraph "Logic (runtime/secrets.py)"
        Load["_load_secrets_file()"]
        Singleton["secrets_singleton"]
    end

    TOML --> Load
    ENV --> Singleton
    SIS --> Singleton
    Load --> Singleton
    Singleton --> AttrDict
```

For details, see [Secrets Management & File Watching](#17.2).

**Sources:** [lib/streamlit/runtime/secrets.py:129-141](), [lib/streamlit/runtime/secrets.py:156-173](), [lib/streamlit/runtime/secrets.py:441-450](), [lib/streamlit/connections/base_connection.py:97-110](), [lib/streamlit/watcher/local_sources_watcher.py:51-59]()

---

## Connection Factory & Caching

The `connection_factory` acts as the bridge between the user-facing `st.connection` and the internal caching mechanisms.

| Feature | Implementation Detail |
| :--- | :--- |
| **Caching** | Uses `cache_resource` internally to persist connection instances [lib/streamlit/runtime/connection_factory.py:111-117](). |
| **Scoping** | Supports `global` (default) or `session` scope for connection persistence [lib/streamlit/runtime/connection_factory.py:101-106](). |
| **Cleanup** | Automatically calls `connection.close()` when a connection is evicted from cache or the session ends [lib/streamlit/runtime/connection_factory.py:108-117](). |
| **Type Discovery** | Resolves strings like `"sql"` to `SQLConnection` or imports custom classes via string paths [lib/streamlit/runtime/connection_factory.py:127-131](). |

**Sources:** [lib/streamlit/runtime/connection_factory.py:66-120](), [lib/streamlit/runtime/connection_factory.py:127-131]()

---

