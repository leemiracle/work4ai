<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · extra page Core Client and Configuration · fetched 2026-11-19 -->

# Core Client and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdks/python/src/opik/api_objects/connection_resources.py](sdks/python/src/opik/api_objects/connection_resources.py)
- [sdks/python/src/opik/config.py](sdks/python/src/opik/config.py)
- [sdks/python/src/opik/configurator/__init__.py](sdks/python/src/opik/configurator/__init__.py)
- [sdks/python/src/opik/configurator/configure.py](sdks/python/src/opik/configurator/configure.py)
- [sdks/python/src/opik/configurator/interactive_helpers.py](sdks/python/src/opik/configurator/interactive_helpers.py)
- [sdks/python/src/opik/configurator/opik_rest_helpers.py](sdks/python/src/opik/configurator/opik_rest_helpers.py)
- [sdks/python/src/opik/file_upload/upload_options.py](sdks/python/src/opik/file_upload/upload_options.py)
- [sdks/python/src/opik/logging_messages.py](sdks/python/src/opik/logging_messages.py)
- [sdks/python/src/opik/message_processing/data_loss.py](sdks/python/src/opik/message_processing/data_loss.py)
- [sdks/python/src/opik/message_processing/flush_reporter.py](sdks/python/src/opik/message_processing/flush_reporter.py)
- [sdks/python/src/opik/message_processing/payload_truncation.py](sdks/python/src/opik/message_processing/payload_truncation.py)
- [sdks/python/src/opik/message_processing/processors/attachments_extraction_processor.py](sdks/python/src/opik/message_processing/processors/attachments_extraction_processor.py)
- [sdks/python/src/opik/message_processing/processors/message_processors_chain.py](sdks/python/src/opik/message_processing/processors/message_processors_chain.py)
- [sdks/python/src/opik/message_processing/processors/online_message_processor.py](sdks/python/src/opik/message_processing/processors/online_message_processor.py)
- [sdks/python/src/opik/message_processing/queue_consumer.py](sdks/python/src/opik/message_processing/queue_consumer.py)
- [sdks/python/src/opik/message_processing/streamer.py](sdks/python/src/opik/message_processing/streamer.py)
- [sdks/python/src/opik/message_processing/streamer_constructors.py](sdks/python/src/opik/message_processing/streamer_constructors.py)
- [sdks/python/src/opik/rate_limit/rate_limit.py](sdks/python/src/opik/rate_limit/rate_limit.py)
- [sdks/python/src/opik/url_helpers.py](sdks/python/src/opik/url_helpers.py)
- [sdks/python/tests/unit/api_objects/test_connection_resource_manager.py](sdks/python/tests/unit/api_objects/test_connection_resource_manager.py)
- [sdks/python/tests/unit/configurator/__init__.py](sdks/python/tests/unit/configurator/__init__.py)
- [sdks/python/tests/unit/configurator/test_configure.py](sdks/python/tests/unit/configurator/test_configure.py)
- [sdks/python/tests/unit/configurator/test_interactive_helpers.py](sdks/python/tests/unit/configurator/test_interactive_helpers.py)
- [sdks/python/tests/unit/configurator/test_opik_rest_helpers.py](sdks/python/tests/unit/configurator/test_opik_rest_helpers.py)
- [sdks/python/tests/unit/evaluation/conftest.py](sdks/python/tests/unit/evaluation/conftest.py)
- [sdks/python/tests/unit/file_upload/test_file_uploader.py](sdks/python/tests/unit/file_upload/test_file_uploader.py)
- [sdks/python/tests/unit/file_upload/test_upload_manager.py](sdks/python/tests/unit/file_upload/test_upload_manager.py)
- [sdks/python/tests/unit/message_processing/processors/test_opik_message_processor_replay.py](sdks/python/tests/unit/message_processing/processors/test_opik_message_processor_replay.py)
- [sdks/python/tests/unit/message_processing/processors/test_opik_message_processor_unauthorized_message_type.py](sdks/python/tests/unit/message_processing/processors/test_opik_message_processor_unauthorized_message_type.py)
- [sdks/python/tests/unit/message_processing/test_dynamic_rate_limiting.py](sdks/python/tests/unit/message_processing/test_dynamic_rate_limiting.py)
- [sdks/python/tests/unit/message_processing/test_payload_truncation.py](sdks/python/tests/unit/message_processing/test_payload_truncation.py)
- [sdks/python/tests/unit/message_processing/test_replay_on_shutdown.py](sdks/python/tests/unit/message_processing/test_replay_on_shutdown.py)
- [sdks/python/tests/unit/message_processing/test_uploads_streaming.py](sdks/python/tests/unit/message_processing/test_uploads_streaming.py)
- [sdks/python/tests/unit/rate_limit/test_rate_limit.py](sdks/python/tests/unit/rate_limit/test_rate_limit.py)
- [sdks/python/tests/unit/test_config.py](sdks/python/tests/unit/test_config.py)
- [sdks/python/tests/unit/test_url_helpers.py](sdks/python/tests/unit/test_url_helpers.py)
- [sdks/typescript/src/opik/configure/src/utils/api-helpers.ts](sdks/typescript/src/opik/configure/src/utils/api-helpers.ts)

</details>



This document details the Python SDK's core client architecture, configuration management subsystem, CLI configuration wizard, URL helpers, and connection healthcheck mechanisms. It explains how `OpikConfig` resolves parameters across multiple priority sources, how `OpikConfigurator` bootstraps environment connections, and how URL formatting utilities construct endpoints and dashboard redirect paths.

---

## Configuration System

The Python SDK uses Pydantic's `BaseSettings` (`OpikConfig`) to load, merge, and validate configuration settings from multiple precedence tiers [sdks/python/src/opik/config.py:50-111]().

### Configuration Sources and Priority

Configuration values flow through five discrete precedence tiers, where higher priority tiers override lower ones:

**Diagram: Configuration Priority Resolution Flow**
```mermaid
graph TB
    Defaults["Field Defaults<br/>(OpikConfig defaults like OPIK_URL_CLOUD)"]
    ConfigFile["Config File<br/>(~/.opik.config via IniConfigSettingsSource)"]
    EnvVars["Environment Variables<br/>(OPIK_* prefix via BaseSettings)"]
    SessionCache["Session Cache Dict<br/>(_SESSION_CACHE_DICT via update_session_config)"]
    UserInputs["Constructor Parameters<br/>(Explicit arguments passed to OpikConfig)"]
    
    MergedConfig["Merged OpikConfig Settings"]
    ValidatedConfig["Validated OpikConfig Instance"]
    
    Defaults -->|"Priority 5 (Lowest)"| MergedConfig
    ConfigFile -->|"Priority 4"| MergedConfig
    EnvVars -->|"Priority 3"| MergedConfig
    SessionCache -->|"Priority 2"| MergedConfig
    UserInputs -->|"Priority 1 (Highest)"| MergedConfig
    
    MergedConfig --> ValidatedConfig
```
*Sources: [sdks/python/src/opik/config.py:50-111]()*

The custom source resolution order is defined via `settings_customise_sources()` in `OpikConfig`:

| Priority | Source Tier | Implementation Class / Mechanism |
|----------|-------------|----------------------------------|
| 1 (Highest) | User Inputs | `InitSettingsSource` with explicit runtime values [sdks/python/src/opik/config.py:105]() |
| 2 | Session Cache | `_SESSION_CACHE_DICT` via `InitSettingsSource` [sdks/python/src/opik/config.py:106-108]() |
| 3 | Environment Variables | Pydantic environment settings matching `opik_*` [sdks/python/src/opik/config.py:93-109]() |
| 4 | Config File | `IniConfigSettingsSource` reading `~/.opik.config` [sdks/python/src/opik/config.py:50-80]() |
| 5 (Lowest) | Field Defaults | Pydantic field definitions [sdks/python/src/opik/config.py:115-204]() |

*Sources: [sdks/python/src/opik/config.py:82-111]()*

### OpikConfig Class

The `OpikConfig` class defines all configurable properties of the SDK, such as backend URLs, workspace context, default LLMs, and worker thread pools [sdks/python/src/opik/config.py:82-204]().

Key configuration properties include:
- `url_override`: The Opik backend base URL, defaulting to cloud `https://www.comet.com/opik/api/` [sdks/python/src/opik/config.py:29-115]().
- `project_name`: The default project assigned to traces and spans, defaulting to `"Default Project"` [sdks/python/src/opik/config.py:32-118]().
- `workspace`: The active workspace name, defaulting to `"default"` [sdks/python/src/opik/config.py:33-121]().
- `api_key`: Optional API key for authenticated cloud or on-premise deployments [sdks/python/src/opik/config.py:127-129]().
- `background_workers`: Number of background threads submitting telemetry data [sdks/python/src/opik/config.py:142-145]().
- `track_disable`: Master switch to globally disable `@track` logging without stopping other SDK APIs [sdks/python/src/opik/config.py:181-196]().

*Sources: [sdks/python/src/opik/config.py:82-204]()*

---

## Configuration CLI and Wizard (`OpikConfigurator`)

The interactive setup wizard is implemented by `OpikConfigurator` in `sdks/python/src/opik/configurator/configure.py`, invoked via the `opik configure` CLI command [sdks/python/src/opik/configurator/configure.py:60-127]().

**Diagram: CLI Configurator Execution Flow**
```mermaid
graph TD
    CLI["opik configure CLI entrypoint"]
    Configurator["OpikConfigurator.__init__()"]
    RunConfigure["OpikConfigurator.configure()"]
    
    CheckLocal{"use_local is True?"}
    ConfigureCloud["_configure_cloud()<br/>Validates API key & workspace"]
    ConfigureLocal["_configure_local()<br/>Checks local backend ping"]
    
    ActiveCheck["opik_rest_helpers.is_instance_active()"]
    UpdateConfig["_update_config(save_to_file=True)<br/>Writes ~/.opik.config"]
    SetupAssistants["_setup_assistants()<br/>Registers MCP & AI skills"]
    
    CLI --> Configurator
    Configurator --> RunConfigure
    RunConfigure --> CheckLocal
    
    CheckLocal -->|No| ConfigureCloud
    CheckLocal -->|Yes| ConfigureLocal
    
    ConfigureCloud --> UpdateConfig
    ConfigureLocal --> ActiveCheck
    ActiveCheck -->|Healthy| UpdateConfig
    
    UpdateConfig --> SetupAssistants
```
*Sources: [sdks/python/src/opik/configurator/configure.py:60-170](), [sdks/python/src/opik/configurator/opik_rest_helpers.py:32-61]()*

The configurator verifies instance health via `is_instance_active()` and validates authentication and workspace parameters using REST endpoints [sdks/python/src/opik/configurator/opik_rest_helpers.py:32-120]().

*Sources: [sdks/python/src/opik/configurator/configure.py:60-170](), [sdks/python/src/opik/configurator/opik_rest_helpers.py:32-120]()*

---

## URL Helpers and Routing

URL construction and routing helpers are centralized in `sdks/python/src/opik/url_helpers.py`. These functions build correct API endpoints, healthcheck pings, and web UI redirect links.

Key utility functions in `sdks/python/src/opik/url_helpers.py`:
- `ensure_ending_slash(url)`: Normalizes URLs to terminate with a single trailing slash [sdks/python/src/opik/url_helpers.py:20-21]().
- `get_ui_url()`: Strips the `/api` suffix from `url_override` to locate the frontend root [sdks/python/src/opik/url_helpers.py:24-29]().
- `get_is_alive_ping_url(base_url)`: Appends `is-alive/ping` to check backend liveness [sdks/python/src/opik/url_helpers.py:16-105]().
- `get_experiment_url_by_id(...)`, `get_dataset_url_by_id(...)`, `get_project_url_by_id(...)`: Construct deep links to experiments, datasets, and projects within the workspace UI [sdks/python/src/opik/url_helpers.py:31-87]().

*Sources: [sdks/python/src/opik/url_helpers.py:1-117](), [sdks/python/tests/unit/test_url_helpers.py:1-169]()*

---

## Connection Management and Streamer Lifecycle

The Python client manages background data delivery through the `Streamer` and `OpikMessageProcessor` classes, ensuring robust message batching, retry handling, and fallback replay [sdks/python/src/opik/message_processing/streamer.py:20-159](), [sdks/python/src/opik/message_processing/processors/online_message_processor.py:33-149]().

- **Streamer (`Streamer`)**: Coordinates queue consumption, file upload processing, batch pre-processing, and fallback replay managers [sdks/python/src/opik/message_processing/streamer.py:20-47]().
- **Online Processor (`OpikMessageProcessor`)**: Interacts directly with the generated OpenAPI client (`rest_api_client.OpikApi`) to persist traces, spans, feedback scores, and experiment items, while respecting rate limits and payload size limits [sdks/python/src/opik/message_processing/processors/online_message_processor.py:33-149]().

*Sources: [sdks/python/src/opik/message_processing/streamer.py:20-159](), [sdks/python/src/opik/message_processing/processors/online_message_processor.py:33-149]()*

---

