<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 15 Shared Libraries · fetched 2026-11-19 -->

# Shared Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [airflow-core/newsfragments/68917.bugfix.rst](airflow-core/newsfragments/68917.bugfix.rst)
- [airflow-core/newsfragments/71968.bugfix.rst](airflow-core/newsfragments/71968.bugfix.rst)
- [airflow-core/src/airflow/api_fastapi/main.py](airflow-core/src/airflow/api_fastapi/main.py)
- [airflow-core/src/airflow/configuration.py](airflow-core/src/airflow/configuration.py)
- [airflow-core/src/airflow/providers_manager.py](airflow-core/src/airflow/providers_manager.py)
- [airflow-core/src/airflow/secrets/__init__.py](airflow-core/src/airflow/secrets/__init__.py)
- [airflow-core/src/airflow/secrets/base_secrets.py](airflow-core/src/airflow/secrets/base_secrets.py)
- [airflow-core/tests/unit/always/test_providers_manager.py](airflow-core/tests/unit/always/test_providers_manager.py)
- [airflow-core/tests/unit/always/test_secrets.py](airflow-core/tests/unit/always/test_secrets.py)
- [airflow-core/tests/unit/always/test_secrets_backends.py](airflow-core/tests/unit/always/test_secrets_backends.py)
- [airflow-core/tests/unit/core/test_configuration.py](airflow-core/tests/unit/core/test_configuration.py)
- [airflow-core/tests/unit/serialization/definitions/test_deadline.py](airflow-core/tests/unit/serialization/definitions/test_deadline.py)
- [devel-common/src/tests_common/test_utils/fake_secrets_backend.py](devel-common/src/tests_common/test_utils/fake_secrets_backend.py)
- [providers/amazon/tests/unit/amazon/aws/transfers/test_s3_to_sql.py](providers/amazon/tests/unit/amazon/aws/transfers/test_s3_to_sql.py)
- [scripts/ci/prek/check_secrets_search_path_sync.py](scripts/ci/prek/check_secrets_search_path_sync.py)
- [scripts/ci/prek/check_shared_distributions_usage.py](scripts/ci/prek/check_shared_distributions_usage.py)
- [scripts/in_container/run_check_default_configuration.py](scripts/in_container/run_check_default_configuration.py)
- [shared/configuration/src/airflow_shared/configuration/parser.py](shared/configuration/src/airflow_shared/configuration/parser.py)
- [shared/configuration/tests/configuration/test_parser.py](shared/configuration/tests/configuration/test_parser.py)
- [shared/providers_discovery/src/airflow_shared/providers_discovery/providers_discovery.py](shared/providers_discovery/src/airflow_shared/providers_discovery/providers_discovery.py)
- [shared/providers_discovery/tests/providers_discovery/test_providers_discovery.py](shared/providers_discovery/tests/providers_discovery/test_providers_discovery.py)
- [shared/secrets_backend/src/airflow_shared/secrets_backend/base.py](shared/secrets_backend/src/airflow_shared/secrets_backend/base.py)
- [shared/secrets_backend/tests/secrets_backend/test_base.py](shared/secrets_backend/tests/secrets_backend/test_base.py)
- [task-sdk/src/airflow/sdk/bases/secrets_backend.py](task-sdk/src/airflow/sdk/bases/secrets_backend.py)
- [task-sdk/src/airflow/sdk/configuration.py](task-sdk/src/airflow/sdk/configuration.py)
- [task-sdk/src/airflow/sdk/execution_time/secrets/__init__.py](task-sdk/src/airflow/sdk/execution_time/secrets/__init__.py)
- [task-sdk/src/airflow/sdk/providers_manager_runtime.py](task-sdk/src/airflow/sdk/providers_manager_runtime.py)
- [task-sdk/tests/task_sdk/test_configuration.py](task-sdk/tests/task_sdk/test_configuration.py)
- [task-sdk/tests/task_sdk/test_providers_manager_runtime.py](task-sdk/tests/task_sdk/test_providers_manager_runtime.py)

</details>



The `shared/` directory within the Apache Airflow monorepo acts as a centralized repository of common source code that is used jointly by both `airflow-core` and `task-sdk` components [task-sdk/pyproject.toml:141-154](). This design facilitates code reuse and consistency for critical utility modules required across runtime orchestration and the Task SDK without duplicating logic or relying on separate external packages.

As a parent page, this document provides a high-level overview of the static-linking approach, relative import requirements, and the purpose of each shared library. For deep technical details, refer to the child pages:
- [Secrets Masker and Security Utilities](#15.1)
- [Shared Timezones, State, and Serialization](#15.2)

Sources:
- `task-sdk/pyproject.toml:141-154`

---

## Purpose and Static-Linking Approach

Airflow employs a **static linking via symbolic links** strategy for sharing code between `airflow-core` and `task-sdk` [task-sdk/pyproject.toml:141-154](). The source code in `shared/` is vendored into each component by creating symlinks inside their source trees. This ensures:

- Both components have local import paths for shared libraries with their respective namespace prefixes (`airflow._shared` in core, `airflow.sdk._shared` in task-sdk) [airflow-core/src/airflow/logging_config.py:24-25]() [task-sdk/src/airflow/sdk/log.py:109]().
- Shared utility modules can be imported consistently without needing to publish or distribute a separate shared Python package [task-sdk/pyproject.toml:141-154]().
- Reliable relative imports within shared libraries, independent of the final vendored location.
- Avoidance of runtime packaging and dependency ambiguities commonly found in multi-package monorepos.

Since shared libraries rely on **relative imports internally**, the symlinks ensure that import resolution works transparently in both components despite different namespace roots [airflow-core/src/airflow/logging_config.py:24-25]() [task-sdk/src/airflow/sdk/log.py:109]().

Sources:
- `airflow-core/src/airflow/logging_config.py:24-25`
- `task-sdk/src/airflow/sdk/log.py:109`
- `task-sdk/pyproject.toml:141-154`

---

## Shared Library Structure and Symlinking

The `shared/` directory contains multiple sub-libraries that provide distinct, widely used capabilities needed by both core and SDK components [task-sdk/pyproject.toml:141-154](). Each subfolder under `shared/` holds one such vendored library.

These libraries are symlinked into corresponding `_shared` folders inside both `airflow-core` and `task-sdk` source roots following this pattern [task-sdk/pyproject.toml:141-154]():

Diagram: Shared Libraries Symlink Architecture
```mermaid
graph TD
    subgraph "Apache Airflow Monorepo"
        direction LR
        A["shared/"] --> B["shared/secrets_masker/"]
        A --> C["shared/timezones/"]
        A --> D["shared/logging/"]
        A --> E["shared/module_loading/"]
        A --> F["shared/serialization/"]

        B -- "Symlink" --> J["airflow-core/src/airflow/_shared/secrets_masker/"]
        C -- "Symlink" --> K["airflow-core/src/airflow/_shared/timezones/"]
        D -- "Symlink" --> L["airflow-core/src/airflow/_shared/logging/"]
        E -- "Symlink" --> M["airflow-core/src/airflow/_shared/module_loading/"]
        F -- "Symlink" --> N["airflow-core/src/airflow/_shared/serialization/"]

        B -- "Symlink" --> R["task-sdk/src/airflow/sdk/_shared/secrets_masker/"]
        C -- "Symlink" --> S["task-sdk/src/airflow/sdk/_shared/timezones/"]
        D -- "Symlink" --> T["task-sdk/src/airflow/sdk/_shared/logging/"]
        E -- "Symlink" --> U["task-sdk/src/airflow/sdk/_shared/module_loading/"]
        F -- "Symlink" --> V["task-sdk/src/airflow/sdk/_shared/serialization/"]
    end
```

Sources:
- `task-sdk/pyproject.toml:141-154`

---

## Major Shared Libraries Overview

### Secrets Masker and Security Utilities

Airflow ships with a **Secrets Masker** utility designed to protect sensitive information from leaking in logs or outputs:

- The central `SecretsMasker` class acts as a `logging.Filter` that scrubs logged events for secret values matching configurable patterns such as passwords, tokens, keys, and connection strings [shared/secrets_masker/src/airflow_shared/secrets_masker/secrets_masker.py:189-201]().
- It comes with a default set of sensitive field names like `password`, `api_key`, `secret`, etc. [shared/secrets_masker/src/airflow_shared/secrets_masker/secrets_masker.py:51-76]().
- Programmatic APIs `mask_secret` and `redact` allow explicit marking and redaction of secret values in arbitrary text or structured data [shared/secrets_masker/src/airflow_shared/secrets_masker/secrets_masker.py:92-116]().
- The masker is integrated seamlessly into Airflow’s logging pipelines, enabling automatic secret redaction from all logs emitted by the scheduler, task runner, and SDK [task-sdk/src/airflow/sdk/log.py:57-59]().

For deep technical details on the Secrets Masker implementation, security models, and usage patterns, see the child page [Secrets Masker and Security Utilities](#15.1).

Sources:
- `shared/secrets_masker/src/airflow_shared/secrets_masker/secrets_masker.py:51-76`
- `shared/secrets_masker/src/airflow_shared/secrets_masker/secrets_masker.py:92-116`
- `shared/secrets_masker/src/airflow_shared/secrets_masker/secrets_masker.py:189-201`
- `task-sdk/src/airflow/sdk/log.py:57-59`

---

### Shared Logging and Observability

A dedicated shared logging library implements consistent, structured logging tailored for Airflow's distributed nature:

- Contains setup functions like `configure_logging()` to initialize both `structlog` and Python stdlib logging with unified configuration [shared/logging/src/airflow_shared/logging/structlog.py:53-56]() [shared/logging/src/airflow_shared/logging/structlog.py:101-164]().
- Provides custom processors such as `PercentFormatRender` to support familiar percent-format string syntax within `structlog` message rendering [shared/logging/src/airflow_shared/logging/percent_formatter.py:102-105]().
- Manages terminal colored output with awareness of environment variables like `NO_COLOR` and `FORCE_COLOR` to enable or disable coloring [shared/logging/src/airflow_shared/logging/structlog.py:228-251]().
- Integrates with the Secrets Masker to ensure all sensitive data is masked before logs are output [task-sdk/src/airflow/sdk/log.py:57-59]().

For additional details on logger configuration, consult [Secrets Masker and Security Utilities](#15.1).

Sources:
- `shared/logging/src/airflow_shared/logging/structlog.py:53-56`
- `shared/logging/src/airflow_shared/logging/structlog.py:101-164`
- `shared/logging/src/airflow_shared/logging/percent_formatter.py:102-105`
- `shared/logging/src/airflow_shared/logging/structlog.py:228-251`
- `task-sdk/src/airflow/sdk/log.py:57-59`

---

### Shared Timezones, State, and Serialization

This cluster of shared libraries provides fundamental runtime support and domain modeling utilities:

- **Timezones**: Several modules manage timezone-aware datetime handling, conversions, and persistence, ensuring consistent scheduling and execution across distributed workers and database layers [shared/timezones/src/airflow_shared/timezones/timezone.py:1-330]().

- **State and Constants**: Includes shared state definitions and sentinel values used throughout Airflow's lifecycle code.

- **Serialization Utilities**: Implements helpers for JSON-safe serialization and deserialization of complex Airflow objects, including mechanisms to handle unhashable types and safely truncate template field representations [airflow-core/src/airflow/serialization/helpers.py:18-117]().

- **Module Loading**: Utility code for dynamic module import and introspection reused by both the scheduler/core and task SDK [airflow-core/src/airflow/logging_config.py:24-25]().

The child page [Shared Timezones, State, and Serialization](#15.2) covers these libraries in detail, including their symlink-based vendoring mechanism and usage scenarios.

Sources:
- `shared/timezones/src/airflow_shared/timezones/timezone.py:1-331`
- `airflow-core/src/airflow/serialization/helpers.py:18-117`
- `airflow-core/src/airflow/logging_config.py:24-25`

---

## Bridging the Concepts: Natural Language to Code Entities

Diagram: Mapping Shared Library Concepts to Code Entities
```mermaid
graph TD
    subgraph "Code Entity Space"
        SM_Class["SecretsMasker"]
        SM_Fn["mask_secret"]
        Redact_Fn["redact"]
        Config_Log["configure_logging"]
        StructProcs["structlog_processors"]
        PctRender["PercentFormatRender"]
        NotSet_Obj["NOTSET"]
    end

    subgraph "Natural Language Space"
        NL_Mask["Secret Redaction and Masking"]
        NL_Log["Structured Logging"]
        NL_Ser["Serialization Sentinels"]
    end

    NL_Mask --> SM_Class
    NL_Mask --> SM_Fn
    NL_Mask --> Redact_Fn

    NL_Log --> Config_Log
    NL_Log --> StructProcs
    NL_Log --> PctRender

    NL_Ser --> NotSet_Obj

    SM_Class --> airflow_local_settings["airflow_local_settings.py"]
    Redact_Fn --> task_sdk_log["airflow.sdk.log.py"]
    Config_Log --> core_log_config["airflow.logging_config.py"]
```

Sources:
- `shared/secrets_masker/src/airflow_shared/secrets_masker/secrets_masker.py:92-123`
- `shared/logging/src/airflow_shared/logging/structlog.py:53-56`
- `airflow-core/src/airflow/serialization/definitions/notset.py:1-30`

---

## Summary

- The `shared/` directory contains vendored, reusable libraries shared by both `airflow-core` and `task-sdk` [task-sdk/pyproject.toml:141-154]().
- Static-linking with symlinks ensures consistent relative imports and single-source maintenance [task-sdk/pyproject.toml:141-154]().
- Shared libraries include secrets masking utilities, structured logging setup and processors, timezone/time handling, serialization helpers, and dynamic module loading [task-sdk/pyproject.toml:141-154]().
- For detailed information, see the child pages: [Secrets Masker and Security Utilities](#15.1) and [Shared Timezones, State, and Serialization](#15.2).

Sources:
- `task-sdk/pyproject.toml:141-154`
- `shared/secrets_masker/src/airflow_shared/secrets_masker/secrets_masker.py:1-195`

---

# References and Sources

- `shared/secrets_masker/src/airflow_shared/secrets_masker/secrets_masker.py:51-76,92-116,189-201`
- `shared/logging/src/airflow_shared/logging/structlog.py:53-56,101-164,228-251`
- `shared/logging/src/airflow_shared/logging/percent_formatter.py:102-105`
- `task-sdk/src/airflow/sdk/log.py:39,57-59,109`
- `airflow-core/src/airflow/logging_config.py:24-25,123-124`
- `airflow-core/src/airflow/config_templates/airflow_local_settings.py:67-69,103`
- `airflow-core/src/airflow/serialization/helpers.py:18-117`
- `task-sdk/pyproject.toml:141-154`

---

