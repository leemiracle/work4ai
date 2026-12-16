<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 4 Configuration System · fetched 2026-11-25 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [logfire-api/logfire_api/_internal/config.pyi](logfire-api/logfire_api/_internal/config.pyi)
- [logfire-api/logfire_api/_internal/config_params.pyi](logfire-api/logfire_api/_internal/config_params.pyi)
- [logfire-api/logfire_api/_internal/constants.pyi](logfire-api/logfire_api/_internal/constants.pyi)
- [logfire-api/logfire_api/_internal/integrations/httpx.pyi](logfire-api/logfire_api/_internal/integrations/httpx.pyi)
- [logfire-api/logfire_api/_internal/main.pyi](logfire-api/logfire_api/_internal/main.pyi)
- [logfire-api/logfire_api/_internal/metrics.pyi](logfire-api/logfire_api/_internal/metrics.pyi)
- [logfire-api/logfire_api/_internal/tracer.pyi](logfire-api/logfire_api/_internal/tracer.pyi)
- [logfire-api/pyproject.toml](logfire-api/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_configure.py](tests/test_configure.py)
- [tests/test_console_exporter.py](tests/test_console_exporter.py)
- [tests/test_json_args.py](tests/test_json_args.py)
- [tests/test_logfire.py](tests/test_logfire.py)
- [tests/test_pydantic_plugin.py](tests/test_pydantic_plugin.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

The Configuration System manages all settings for Logfire instances, from authentication credentials to export behavior. It implements a four-tier priority hierarchy (runtime arguments > environment variables > config file > defaults) to provide flexible configuration while maintaining predictability.

This page covers the core configuration architecture, parameter resolution, and the `LogfireConfig` class. For specific topics:
- Authentication and credential management: see [Authentication and Credentials](#4.3)
- Detailed configuration options: see [Advanced Configuration Options](#4.4)
- Configuration sources and priority: see [Configuration Sources and Priority](#4.1)

**Sources**: [logfire-api/logfire_api/_internal/config.pyi:20-21]()

---

## Configuration Architecture Overview

```mermaid
graph TB
    subgraph "Entry Points"
        A1["configure()"]
        A2["Logfire.config"]
        A3["GLOBAL_CONFIG"]
    end
    
    subgraph "Parameter Resolution"
        B1["ParamManager"]
        B2["load_param()"]
        B3["CONFIG_PARAMS dict"]
    end
    
    subgraph "Configuration Sources"
        C1["Runtime Arguments"]
        C2["Environment Variables"]
        C3["pyproject.toml"]
        C4["Default Values"]
    end
    
    subgraph "Configuration Objects"
        D1["LogfireConfig"]
        D2["_LogfireConfigData"]
        D3["ConsoleOptions"]
        D4["AdvancedOptions"]
        D5["MetricsOptions"]
        D6["SamplingOptions"]
        D7["ScrubbingOptions"]
    end
    
    subgraph "Output"
        E1["ProxyTracerProvider"]
        E2["ProxyMeterProvider"]
        E3["ProxyLoggerProvider"]
        E4["Scrubber"]
        E5["Resource"]
    end
    
    A1 --> LogfireConfig
    A2 --> LogfireConfig
    A3 --> LogfireConfig
    LogfireConfig --> B1
    B1 --> B2
    B2 --> B3
    
    B2 --> C1
    B2 --> C2
    B2 --> C3
    B2 --> C4
    
    B1 --> D2
    D2 --> D1
    D1 --> D3
    D1 --> D4
    D1 --> D5
    D1 --> D6
    D1 --> D7
    
    D1 --> E1
    D1 --> E2
    D1 --> E3
    D1 --> E4
    D1 --> E5
```

The configuration system follows a layered design where:
1. **`configure()`** is the main user-facing entry point
2. **`ParamManager`** resolves parameters from multiple sources
3. **`LogfireConfig`** assembles the final configuration
4. **Provider objects** are initialized with the configuration

**Sources**: [logfire-api/logfire_api/_internal/main.pyi:73](), [logfire-api/logfire_api/_internal/config.pyi:20-21](), [logfire-api/logfire_api/_internal/config_params.pyi:7]()

---

## Configuration Hierarchy and Priority

```mermaid
graph TD
    A["Parameter Request: load_param('token')"]
    B{"Runtime argument provided?"}
    C{"Environment variable set?"}
    D{"Config file value exists?"}
    E["Return default value"]
    F["Return runtime value"]
    G["Return env var value"]
    H["Return file value"]
    
    A --> B
    B -->|Yes| F
    B -->|No| C
    C -->|Yes| G
    C -->|No| D
    D -->|Yes| H
    D -->|No| E
```

The `ParamManager` implements a strict priority order:

1. **Runtime arguments** (highest priority)
2. **Environment variables** 
3. **pyproject.toml file**
4. **Default values** (lowest priority)

This is implemented in the `load_param()` method.

| Priority | Source | Example | Code Reference |
|----------|--------|---------|----------------|
| 1 | Runtime | `logfire.configure(token='abc')` | [logfire-api/logfire_api/_internal/config_params.pyi:7]() |
| 2 | Environment | `LOGFIRE_TOKEN=abc` | [logfire-api/logfire_api/_internal/config_params.pyi:7]() |
| 3 | Config File | `[tool.logfire]` in pyproject.toml | [logfire-api/logfire_api/_internal/config_params.pyi:7]() |
| 4 | Default | Defined in `ConfigParam` | [logfire-api/logfire_api/_internal/config_params.pyi:7]() |

**Sources**: [logfire-api/logfire_api/_internal/config_params.pyi:7](), [tests/test_configure.py:506-537]()

---

## ParamManager and Configuration Parameters

```mermaid
classDiagram
    class ParamManager {
        +config_from_file: dict
        +create(config_dir) ParamManager
        +load_param(name, runtime) Any
        +pydantic_plugin: PydanticPlugin
        -_cast(value, name, tp) T
    }
    
    class ConfigParam {
        +env_vars: list[str]
        +allow_file_config: bool
        +default: Any
        +tp: type
    }
    
    class CONFIG_PARAMS {
        <<dict>>
        +"token": ConfigParam
        +"service_name": ConfigParam
        +"console": ConfigParam
        +"send_to_logfire": ConfigParam
    }
    
    ParamManager --> CONFIG_PARAMS : uses
    CONFIG_PARAMS --> ConfigParam : contains
```

The `ParamManager` is responsible for loading and casting configuration parameters. Key implementation details:

### ConfigParam Definition

Each parameter is defined with:
- **`env_vars`**: List of environment variable names to check (in order)
- **`allow_file_config`**: Whether the parameter can be set in pyproject.toml
- **`default`**: Default value or `_DefaultCallback` for runtime-computed defaults
- **`tp`**: Type for validation and casting

Example from code:

```python
TOKEN = ConfigParam(env_vars=['LOGFIRE_TOKEN'])
SERVICE_NAME = ConfigParam(
    env_vars=['LOGFIRE_SERVICE_NAME', OTEL_SERVICE_NAME], 
    allow_file_config=True, 
    default=''
)
```

### Type Casting

The `_cast()` method handles type conversion:
- `bool`: Handles string values like "true", "1", "false", "0"
- `Literal`: Validates against allowed values
- `Union`: Tries each type in order
- `set[str]`: Splits comma-separated strings

**Sources**: [logfire-api/logfire_api/_internal/config_params.pyi:7]()

---

## LogfireConfig Class Structure

```mermaid
classDiagram
    class _LogfireConfigData {
        <<dataclass>>
        +send_to_logfire: bool | 'if-token-present'
        +token: str | None
        +service_name: str
        +service_version: str | None
        +environment: str | None
        +console: ConsoleOptions | False | None
        +data_dir: Path
        +additional_span_processors: Sequence[SpanProcessor] | None
        +scrubbing: ScrubbingOptions | False
        +inspect_arguments: bool
        +sampling: SamplingOptions
        +min_level: int
        +add_baggage_to_attributes: bool
        +code_source: CodeSource | None
        +distributed_tracing: bool | None
        +advanced: AdvancedOptions
        +_load_configuration()
    }
    
    class LogfireConfig {
        +param_manager: ParamManager
        +scrubber: BaseScrubber
        +metrics: MetricsOptions | False
        +_tracer_provider: ProxyTracerProvider
        +_meter_provider: ProxyMeterProvider
        +_logger_provider: ProxyLoggerProvider
        +_initialized: bool
        +configure()
        +_initialize_credentials()
        +_initialize_with_credentials()
        +_get_otel_resource()
    }
    
    _LogfireConfigData <|-- LogfireConfig : inherits
```

### _LogfireConfigData

The `_LogfireConfigData` dataclass contains pure configuration data that can be pickled/copied. This separation allows serialization for multiprocessing scenarios.

Key fields:

| Field | Type | Purpose |
|-------|------|---------|
| `send_to_logfire` | `bool \| 'if-token-present'` | Whether to send data to backend |
| `token` | `str \| None` | API authentication token |
| `console` | `ConsoleOptions \| False` | Console output settings |
| `sampling` | `SamplingOptions` | Head/tail sampling configuration |
| `scrubbing` | `ScrubbingOptions \| False` | Sensitive data redaction |
| `advanced` | `AdvancedOptions` | ID generator, timestamps, etc. |

**Sources**: [logfire-api/logfire_api/_internal/config.pyi:57-68](), [logfire-api/logfire_api/_internal/config.pyi:70-79](), [logfire-api/logfire_api/_internal/config.pyi:87-95](), [logfire-api/logfire_api/_internal/config.pyi:98-101]()

### LogfireConfig

The `LogfireConfig` class extends `_LogfireConfigData` with runtime state and methods:

- **`param_manager`**: `ParamManager` instance for parameter resolution
- **`scrubber`**: `BaseScrubber` instance (either `Scrubber` or `NOOP_SCRUBBER`)
- **`_tracer_provider`**: `ProxyTracerProvider` for tracing
- **`_meter_provider`**: `ProxyMeterProvider` for metrics
- **`_logger_provider`**: `ProxyLoggerProvider` for logging
- **`_initialized`**: Flag to prevent multiple initialization

**Sources**: [logfire-api/logfire_api/_internal/config.pyi:20-21](), [logfire-api/logfire_api/_internal/main.pyi:20]()

---

## Configuration Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant configure
    participant LogfireConfig
    participant ParamManager
    participant Providers
    participant Credentials
    
    User->>configure: logfire.configure(...)
    configure->>LogfireConfig: _load_configuration()
    LogfireConfig->>ParamManager: create(config_dir)
    ParamManager-->>LogfireConfig: param_manager
    
    loop For each parameter
        LogfireConfig->>ParamManager: load_param(name, runtime_value)
        ParamManager-->>LogfireConfig: resolved value
    end
    
    configure->>LogfireConfig: configure()
    
    alt send_to_logfire is True or 'if-token-present'
        LogfireConfig->>Credentials: _initialize_credentials()
        Credentials-->>LogfireConfig: LogfireCredentials
    end
    
    LogfireConfig->>LogfireConfig: _initialize()
    LogfireConfig->>Providers: Initialize Proxy Providers
    Providers-->>LogfireConfig: ProxyTracerProvider, etc.
    
    LogfireConfig->>LogfireConfig: _initialize_with_credentials()
    LogfireConfig->>Providers: Set real providers
    
    configure-->>User: Logfire instance
```

### Step-by-Step Process

1. **Parameter Loading**:
   - `_load_configuration()` creates `ParamManager`
   - Each parameter is loaded via `load_param()`
   - Types are cast and validated

2. **Console Options Resolution**:
   ```
   if console is not None:
       self.console = console
   elif param_manager.load_param('console') is False:
       self.console = False
   else:
       self.console = ConsoleOptions(...)
   ```

3. **Scrubber Creation**:
   - If `scrubbing=False`, use `NOOP_SCRUBBER`
   - Otherwise, create `Scrubber` with patterns and callback

4. **Provider Initialization**:
   - Creates `ProxyTracerProvider`, `ProxyMeterProvider`, `ProxyLoggerProvider`
   - Initially wraps no-op providers
   - Allows early instrumentation before full configuration

5. **Credential Loading**:
   - Checks for token in parameters or environment
   - If needed, loads from `LogfireCredentials` file
   - If missing, may trigger interactive authentication

6. **Final Initialization**:
   - Creates OpenTelemetry `Resource`
   - Initializes real span/log/metric processors
   - Sets up exporters (console, OTLP)
   - Configures providers with processors

**Sources**: [logfire-api/logfire_api/_internal/config.pyi:20-21](), [tests/test_configure.py:506-683]()

---

## Configuration Serialization

The configuration system supports serialization for multiprocessing scenarios:

```mermaid
graph LR
    A["LogfireConfig instance"] --> B["serialize_config()"]
    B --> C["dataclasses.asdict()"]
    C --> D["JSON-serializable dict"]
    D --> E["Send to subprocess"]
    E --> F["deserialize_config()"]
    F --> G["LogfireConfig instance"]
```

Key points:
- Only `_LogfireConfigData` fields are serialized
- Dataclass fields (ConsoleOptions, etc.) are converted to dicts
- `IdGenerator` instances are handled specially
- `deserialize_config()` reconstructs dataclass instances

**Example** ([tests/test_configure.py:821-875]()):
```python
serialize_config()  # Returns dict with dataclass fields as dicts
deserialize_config(serialized)  # Reconstructs LogfireConfig
```

**Sources**: [logfire-api/logfire_api/_internal/integrations/executors.pyi](), [tests/test_configure.py:821-893]()

---

## Environment Variable Reference

All environment variables follow the `LOGFIRE_*` or `OTEL_*` pattern:

| Environment Variable | Config Parameter | Type | Default |
|---------------------|------------------|------|---------|
| `LOGFIRE_TOKEN` | token | str | None |
| `LOGFIRE_SEND_TO_LOGFIRE` | send_to_logfire | bool \| 'if-token-present' | True (not in pytest) |
| `LOGFIRE_SERVICE_NAME` | service_name | str | '' |
| `LOGFIRE_SERVICE_VERSION` | service_version | str | git hash |
| `LOGFIRE_ENVIRONMENT` | environment | str | None |
| `LOGFIRE_CONSOLE` | console | bool | True |
| `LOGFIRE_CONSOLE_COLORS` | console_colors | 'auto' \| 'always' \| 'never' | 'auto' |
| `LOGFIRE_MIN_LEVEL` | min_level | LevelName | None |
| `LOGFIRE_INSPECT_ARGUMENTS` | inspect_arguments | bool | True (Python 3.11+) |
| `LOGFIRE_TRACE_SAMPLE_RATE` | sampling.head | float | 1.0 |
| `OTEL_SERVICE_NAME` | service_name | str | (fallback) |
| `OTEL_RESOURCE_ATTRIBUTES` | multiple | key=value pairs | (merged) |

The complete list is defined in `CONFIG_PARAMS`.

**Sources**: [logfire-api/logfire_api/_internal/config_params.pyi:7](), [tests/test_configure.py:473-504]()

---

## pyproject.toml Configuration

Configuration can be specified in `pyproject.toml` under `[tool.logfire]`:

```toml
[tool.logfire]
base_url = "https://api.logfire.io"
send_to_logfire = false
project_name = "test"
console_colors = "never"
console_include_timestamp = false
data_dir = "/path/to/data"
pydantic_plugin_record = "metrics"
trace_sample_rate = "0.123"
```

Loading process:
1. Look for `{config_dir}/pyproject.toml`
2. Parse TOML file
3. Extract `tool.logfire` section
4. Validate against `ConfigParam` definitions

**Sources**: [pyproject.toml:1-178](), [logfire-api/pyproject.toml:1-34](), [tests/test_configure.py:506-537]()

---

## Global Configuration Instance

```mermaid
graph TD
    A["GLOBAL_CONFIG = LogfireConfig()"]
    B["DEFAULT_LOGFIRE_INSTANCE"]
    C["logfire.configure()"]
    D["User code: logfire.info()"]
    
    A -->|"Used by"| B
    C -->|"Modifies"| A
    B -->|"Uses"| A
    D -->|"Uses"| B
```

The global configuration pattern:
- **`GLOBAL_CONFIG`**: Singleton `LogfireConfig` instance [logfire-api/logfire_api/_internal/main.pyi:20]()
- Created at import time with no-op providers
- Modified by calling `configure()`
- Used by `DEFAULT_LOGFIRE_INSTANCE`

Local configuration:
- Pass `local=True` to `configure()`
- Creates isolated `LogfireConfig` instance
- Returns separate `Logfire` instance
- Useful for multi-project scenarios

**Sources**: [logfire-api/logfire_api/_internal/main.pyi:20](), [tests/test_logfire.py:33]()

---

## Configuration Validation

```mermaid
graph TD
    A["load_param() called"]
    B["_cast() called"]
    C{"Type is bool?"}
    D{"Type is Literal?"}
    E{"Type is Union?"}
    F["Check value in allowed literals"]
    G["Try each Union type"]
    H["LogfireConfigError raised"]
    I["Return casted value"]
    
    A --> B
    B --> C
    C -->|Yes| I
    C -->|No| D
    D -->|Yes| F
    D -->|No| E
    E -->|Yes| G
    F -->|Invalid| H
    G -->|All fail| H
    F -->|Valid| I
    G -->|Success| I
```

The `_cast()` method provides type validation:

**Boolean Validation**:
- String "true", "t", "1" → `True`
- String "false", "f", "0" → `False`
- Invalid values raise `LogfireConfigError`

**Literal Validation**:
```python
# Example: console_colors must be 'auto', 'always', or 'never'
CONSOLE_COLORS = ConfigParam(
    ..., 
    tp=Literal['auto', 'always', 'never']
)
```

**Union Validation**:
- Tries each type in order
- Uses first successful cast
- Raises error if all fail

**Sources**: [logfire-api/logfire_api/_internal/config_params.pyi:7](), [tests/test_configure.py:548-574]()

---

## Resource Attributes and Service Metadata

The configuration system generates OpenTelemetry Resource attributes:

```mermaid
graph TD
    A["_get_otel_resource()"]
    B["Resource.create()"]
    C["Base Attributes"]
    D["Service Attributes"]
    E["Code Source Attributes"]
    F["Environment Attributes"]
    G["Resource Instance"]
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    C --> G
    D --> G
    E --> G
    F --> G
```

### Attribute Categories

**Base Attributes** (always included):
- `telemetry.sdk.name` = "opentelemetry"
- `telemetry.sdk.language` = "python"
- `telemetry.sdk.version` = OpenTelemetry version
- `process.pid` = Process ID
- `process.runtime.name` = "cpython"
- `process.runtime.version` = Python version

**Service Attributes**:
- `service.name` = From configuration
- `service.version` = From configuration or git hash
- `service.instance.id` = Generated UUID

**Code Source Attributes** (if `code_source` is set):
- `vcs.repository.url` = Repository URL
- `vcs.repository.ref.revision` = Git revision/branch
- `code.root` = Root path in repository

**Environment Attributes** (if `environment` is set):
- `deployment.environment.name` = Environment name (e.g., "prod")

**Sources**: [logfire-api/logfire_api/_internal/config.pyi:8](), [tests/test_configure.py:655-818]()

---

