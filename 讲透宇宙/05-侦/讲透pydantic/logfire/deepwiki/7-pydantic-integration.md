<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 7 Pydantic Integration · fetched 2026-11-25 -->

# Pydantic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/pydantic.md](docs/integrations/pydantic.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_configure.py](tests/test_configure.py)
- [tests/test_console_exporter.py](tests/test_console_exporter.py)
- [tests/test_json_args.py](tests/test_json_args.py)
- [tests/test_logfire.py](tests/test_logfire.py)
- [tests/test_pydantic_plugin.py](tests/test_pydantic_plugin.py)

</details>



This document describes the Pydantic plugin system that automatically instruments Pydantic model validation to emit spans, logs, and metrics. For general information about Logfire integrations, see [Framework and Library Integrations](#5). For configuration details, see [Configuration and Usage of the Pydantic Plugin](#7.2).

## Overview

The Pydantic integration uses Pydantic's plugin system to automatically instrument model validation without requiring code changes. When a Pydantic model is validated, the plugin creates spans with validation metadata, logs validation failures, and records metrics about validation success/failure rates.

The integration consists of:
- `LogfirePydanticPlugin`: Main plugin class registered via Pydantic's entry point system [logfire/integrations/pydantic.py:31-33]()
- `_ValidateWrapper`: Decorator factory that wraps validation methods [logfire/integrations/pydantic.py:70-71]()
- `get_schema_name()`: Extracts meaningful names from Pydantic core schemas [logfire/integrations/pydantic.py:256-257]()
- Metric instrumentation: Records validation events to OpenTelemetry counters [logfire/integrations/pydantic.py:27-28]()

Sources: [logfire/integrations/pydantic.py:1-510](), [docs/integrations/pydantic.md:1-107]()

## Plugin Registration and Lifecycle

The plugin is discovered by Pydantic through Python's entry point system. When Pydantic creates a schema validator, it calls the plugin's `new_schema_validator()` method, which returns decorator factories for each validation method (`validate_python`, `validate_json`, `validate_strings`).

```mermaid
graph TB
    subgraph "Plugin Discovery"
        EP["Entry Point<br/>pydantic → logfire"]
        LOAD["Pydantic Plugin Loader<br/>_loader.get_plugins()"]
        PLUGIN["LogfirePydanticPlugin<br/>instance"]
    end
    
    subgraph "Model Definition"
        MODEL["BaseModel Definition<br/>class MyModel(BaseModel)"]
        SCHEMA["Core Schema Creation<br/>pydantic_core.CoreSchema"]
        NSV["new_schema_validator()<br/>called by Pydantic"]
    end
    
    subgraph "Validation Method Wrapping"
        CHECK_CONFIG["Check Configuration<br/>record setting"]
        CHECK_INCLUDE["Check Include/Exclude<br/>_include_model()"]
        CREATE_WRAPPERS["Create _ValidateWrapper<br/>for each method"]
        PATCH["Patch Pydantic Internals<br/>_patch_build_wrapper()"]
    end
    
    subgraph "Runtime Validation"
        CALL["Model Validation<br/>MyModel(x=1)"]
        WRAPPED["Wrapped Validator<br/>wrapped_validator()"]
        SPAN["Create Span/Log<br/>Record Metrics"]
    end
    
    EP --> LOAD
    LOAD --> PLUGIN
    MODEL --> SCHEMA
    SCHEMA --> NSV
    NSV --> CHECK_CONFIG
    CHECK_CONFIG --> CHECK_INCLUDE
    CHECK_INCLUDE --> CREATE_WRAPPERS
    CREATE_WRAPPERS --> PATCH
    PATCH --> WRAPPED
    CALL --> WRAPPED
    WRAPPED --> SPAN
```

**Plugin Discovery and Initialization Flow**

Sources: [logfire/integrations/pydantic.py:290-357](), [tests/test_pydantic_plugin.py:53-68]()

### LogfirePydanticPlugin Class

The `LogfirePydanticPlugin` class implements Pydantic's plugin protocol. Its primary method is `new_schema_validator()`, which is invoked whenever Pydantic creates a new schema validator:

| Parameter | Type | Description |
|-----------|------|-------------|
| `schema` | `CoreSchema` | The validation schema from pydantic-core |
| `schema_type` | `Any` | The original type (e.g., model class) |
| `schema_type_path` | `SchemaTypePath` | Module and name where schema was defined |
| `schema_kind` | `SchemaKind` | Type of schema (model, dataclass, etc.) |
| `config` | `CoreConfig \| None` | Validation configuration |
| `plugin_settings` | `dict[str, Any]` | Settings from model's `plugin_settings` |

The method returns a tuple of three `_ValidateWrapper` instances (one for each validation method) or `(None, None, None)` if recording is disabled.

Sources: [logfire/integrations/pydantic.py:311-356]()

### Version Compatibility

For Pydantic versions < 2.5.0, the plugin returns a no-op implementation. The version check is performed at class definition time:

```python
if get_version(pydantic.__version__) < get_version('2.5.0') or \
   os.environ.get('LOGFIRE_PYDANTIC_RECORD') == 'off':
    def new_schema_validator(self, *_: Any, **__: Any) -> tuple[None, ...]:
        return None, None, None
```

Sources: [logfire/integrations/pydantic.py:300-309](), [tests/test_pydantic_plugin.py:38-41]()

## Validation Instrumentation

The `_ValidateWrapper` class implements the actual instrumentation logic. It's instantiated once per validation method when a schema validator is created, then its `__call__` method decorates the validation function.

```mermaid
graph TB
    subgraph "Wrapper Creation"
        INIT["_ValidateWrapper.__init__()<br/>Store schema_name, record mode"]
        EXTRACT["get_schema_name(schema)<br/>Extract meaningful name"]
        TAGS["Process plugin_settings<br/>Extract tags"]
        LOGFIRE_INST["Get logfire instance<br/>with_tags() if needed"]
    end
    
    subgraph "Validation Wrapping"
        CALL["_ValidateWrapper.__call__()<br/>Decorate validator"]
        BRANCH{"record<br/>mode?"}
        WRAP_ALL["Create wrapper<br/>for 'all' mode"]
        WRAP_FAILURE["Create wrapper<br/>for 'failure' mode"]
        WRAP_METRICS["Create wrapper<br/>for 'metrics' mode"]
    end
    
    subgraph "All Mode Execution"
        ENTER["_on_enter()<br/>Create span"]
        VALIDATE["Execute validator"]
        CHECK_RESULT{"Validation<br/>result?"}
        SUCCESS["_on_success()<br/>Record result"]
        ERROR["_on_error_span()<br/>Record error"]
        EXCEPTION["_on_exception_span()<br/>Record exception"]
        COUNT["_count_validation()<br/>Increment counter"]
    end
    
    INIT --> EXTRACT
    EXTRACT --> TAGS
    TAGS --> LOGFIRE_INST
    LOGFIRE_INST --> CALL
    CALL --> BRANCH
    BRANCH -->|all| WRAP_ALL
    BRANCH -->|failure| WRAP_FAILURE
    BRANCH -->|metrics| WRAP_METRICS
    
    WRAP_ALL --> ENTER
    ENTER --> VALIDATE
    VALIDATE --> CHECK_RESULT
    CHECK_RESULT -->|Success| SUCCESS
    CHECK_RESULT -->|ValidationError| ERROR
    CHECK_RESULT -->|Exception| EXCEPTION
    SUCCESS --> COUNT
    ERROR --> COUNT
    EXCEPTION --> COUNT
```

**Validation Wrapper Execution Flow**

Sources: [logfire/integrations/pydantic.py:70-254]()

### Recording Modes

The wrapper behavior varies based on the `record` setting:

| Mode | Spans | Logs | Metrics | Description |
|------|-------|------|---------|-------------|
| `all` | ✓ | - | ✓ | Creates spans for all validations with full metadata |
| `failure` | - | ✓ | ✓ | Only logs validation failures and exceptions |
| `metrics` | - | - | ✓ | Only records validation counts |
| `off` | - | - | - | Completely disables instrumentation |

The implementation uses different wrapper functions optimized for each mode:

**All Mode** (`record='all'`):
- Opens a span on entry with `_on_enter()` [logfire/integrations/pydantic.py:185-186]()
- Records success with `_on_success()` including validation result [logfire/integrations/pydantic.py:200-201]()
- Records validation errors with `_on_error_span()` at warn level [logfire/integrations/pydantic.py:203-204]()
- Records exceptions with `_on_exception_span()` at error level [logfire/integrations/pydantic.py:206-207]()
- Always increments the validation counter [logfire/integrations/pydantic.py:250-253]()

**Failure Mode** (`record='failure'`):
- Does not create spans for successful validations
- Logs validation errors with `_on_error_log()` [logfire/integrations/pydantic.py:150-151]()
- Logs exceptions with `_on_exception_log()` [logfire/integrations/pydantic.py:153-154]()
- Still increments the validation counter [logfire/integrations/pydantic.py:250-253]()

**Metrics Mode** (`record='metrics'`):
- Only calls `_count_validation()` based on success/failure [logfire/integrations/pydantic.py:112-113]()
- No spans or logs created

Sources: [logfire/integrations/pydantic.py:112-182](), [tests/test_pydantic_plugin.py:173-244]()

### Span Attributes

When `record='all'`, validation spans include these attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `schema_name` | `str` | Model or schema name |
| `validation_method` | `str` | `validate_python`, `validate_json`, or `validate_strings` |
| `input_data` | `Any` | Input data being validated (JSON serialized) |
| `success` | `bool` | Whether validation succeeded |
| `result` | `Any` | Validation result (on success) |
| `error_count` | `int` | Number of validation errors (on failure) |
| `errors` | `list` | Detailed error information (on failure) |

The span name follows the pattern `pydantic.{validation_method}` and the message template is `"Pydantic {schema_name} {validation_method} {status}"` where status is "succeeded", "failed", or "raised {exception_type}".

Sources: [logfire/integrations/pydantic.py:185-253](), [tests/test_pydantic_plugin.py:301-332]()

## Schema Name Extraction

The `get_schema_name()` function extracts a meaningful name from Pydantic's `CoreSchema` object. This is used as the `schema_name` attribute in spans and metrics.

```mermaid
graph TB
    START["get_schema_name(schema)"]
    CHECK_TYPE{"schema['type']"}
    
    MODEL["Model/Dataclass<br/>Return schema['cls'].__name__"]
    VALIDATOR["Function Validator<br/>function-after/before/wrap"]
    DEFINITIONS["Definitions Schema<br/>type='definitions'"]
    DEFAULT["Other Type<br/>Return schema['type']"]
    
    RECURSE_VALIDATOR["Recurse on<br/>schema['schema']"]
    CHECK_INNER{"inner['type']<br/>== 'definition-ref'?"}
    
    RESOLVE_REF["Resolve schema_ref<br/>Find in definitions[]"]
    RECURSE_INNER["Recurse on<br/>inner schema"]
    RECURSE_DEF["Recurse on<br/>resolved definition"]
    
    START --> CHECK_TYPE
    CHECK_TYPE -->|model, dataclass| MODEL
    CHECK_TYPE -->|function-*| VALIDATOR
    CHECK_TYPE -->|definitions| DEFINITIONS
    CHECK_TYPE -->|other| DEFAULT
    
    VALIDATOR --> RECURSE_VALIDATOR
    RECURSE_VALIDATOR --> START
    
    DEFINITIONS --> CHECK_INNER
    CHECK_INNER -->|Yes| RESOLVE_REF
    CHECK_INNER -->|No| RECURSE_INNER
    RESOLVE_REF --> RECURSE_DEF
    RECURSE_INNER --> START
    RECURSE_DEF --> START
```

**Schema Name Resolution Logic**

The function handles several schema types:

1. **Model/Dataclass Schemas**: Returns the class name directly from `schema['cls'].__name__` [logfire/integrations/pydantic.py:260-261]()
2. **Validator Wrappers**: Recursively processes the inner schema for function-after, function-before, and function-wrap validators [logfire/integrations/pydantic.py:262-265]()
3. **Definition Schemas**: Resolves definition references and recursively processes the referenced schema [logfire/integrations/pydantic.py:266-280]()
4. **Other Types**: Returns the schema's type string (e.g., "int", "str", "list") [logfire/integrations/pydantic.py:281-282]()

This ensures that validation spans show meaningful names like "MyModel" rather than generic types like "model" or "definitions".

Sources: [logfire/integrations/pydantic.py:256-288](), [tests/test_pydantic_plugin.py:160-170]()

## Configuration System

The plugin supports three configuration levels with the following precedence (highest to lowest):

1. **Model-level**: `plugin_settings` parameter on individual models [logfire/integrations/pydantic.py:31-68]()
2. **Global programmatic**: `logfire.instrument_pydantic()` call [logfire/integrations/pydantic.py:368-370]()
3. **Global declarative**: Environment variables or `pyproject.toml` [logfire/integrations/pydantic.py:371-379]()

```mermaid
graph LR
    subgraph "Configuration Sources"
        ENV["LOGFIRE_PYDANTIC_PLUGIN_RECORD<br/>LOGFIRE_PYDANTIC_PLUGIN_INCLUDE<br/>LOGFIRE_PYDANTIC_PLUGIN_EXCLUDE"]
        TOML["[tool.logfire]<br/>pydantic_plugin_record<br/>pydantic_plugin_include<br/>pydantic_plugin_exclude"]
        INSTRUMENT["logfire.instrument_pydantic()<br/>record, include, exclude"]
        MODEL_SETTINGS["plugin_settings={<br/>'logfire': {...}<br/>}"]
    end
    
    subgraph "Resolution"
        PARAM["ParamManager<br/>pydantic_plugin"]
        GLOBAL_CONFIG["_pydantic_plugin_config_value<br/>get_pydantic_plugin_config()"]
        PLUGIN_SETTINGS_CHECK["Plugin settings<br/>in new_schema_validator()"]
    end
    
    subgraph "Decision"
        INCLUDE_MODEL["_include_model()<br/>Check patterns"]
        RECORD_MODE["Determine record mode<br/>all/failure/metrics/off"]
        CREATE_OR_SKIP["Create _ValidateWrapper<br/>or return None"]
    end
    
    ENV --> PARAM
    TOML --> PARAM
    INSTRUMENT --> GLOBAL_CONFIG
    PARAM --> INCLUDE_MODEL
    GLOBAL_CONFIG --> INCLUDE_MODEL
    MODEL_SETTINGS --> PLUGIN_SETTINGS_CHECK
    PLUGIN_SETTINGS_CHECK --> RECORD_MODE
    INCLUDE_MODEL --> CREATE_OR_SKIP
    RECORD_MODE --> CREATE_OR_SKIP
```

**Configuration Resolution Flow**

For details on configuring the Pydantic plugin, see [Configuration and Usage of the Pydantic Plugin](#7.2).

Sources: [logfire/integrations/pydantic.py:368-401](), [docs/integrations/pydantic.md:11-35]()

### Model-Level Settings

Models can override global settings using the `plugin_settings` parameter:

```python
from pydantic import BaseModel

class MyModel(BaseModel, plugin_settings={'logfire': {'record': 'failure'}}):
    x: int
```

The `LogfireSettings` typed dict defines available options:

| Setting | Type | Description |
|---------|------|-------------|
| `record` | `Literal['all', 'failure', 'metrics', 'off']` | What to record |
| `tags` | `list[str]` | Tags to add to spans |
| `trace_sample_rate` | `float` | Sampling rate (currently not implemented) |

Sources: [logfire/integrations/pydantic.py:31-68](), [tests/test_pydantic_plugin.py:95-112]()

### Include/Exclude Patterns

The `_include_model()` function filters which models are instrumented based on regex patterns:

1. **Ignored modules**: Built-in exclusions for `fastapi`, `logfire_backend`, `fastui` [logfire/integrations/pydantic.py:382-384]()
2. **Exclude patterns**: User-specified patterns to skip instrumentation [logfire/integrations/pydantic.py:390-391]()
3. **Include patterns**: If specified, only models matching these patterns are instrumented [logfire/integrations/pydantic.py:392-393]()
4. **Default**: All models (except ignored) are instrumented if no include patterns specified [logfire/integrations/pydantic.py:394-401]()

Patterns are matched against `"{module}::{schema_name}"` format. For example:
- `"MyModel"` matches any model with "MyModel" in its name
- `"test_module::MyModel"` matches only in specific module
- `".*test_module.*::MyModel[1,2]"` uses regex for flexible matching

Sources: [logfire/integrations/pydantic.py:382-401](), [tests/test_pydantic_plugin.py:115-157]()

## Metrics Collection

The plugin records validation metrics using OpenTelemetry's metrics API. A global counter `validation_counter` is created from the meter provider:

```python
METER = GLOBAL_CONFIG._meter_provider.get_meter('logfire.pydantic')
validation_counter = METER.create_counter('pydantic.validations')
```

Each validation (successful or failed) increments the counter with these attributes:

| Attribute | Description |
|-----------|-------------|
| `success` | `True` or `False` |
| `schema_name` | Name of the validated schema |
| `validation_method` | `validate_python`, `validate_json`, or `validate_strings` |

The counter is incremented regardless of recording mode (all/failure/metrics), ensuring metrics are always collected unless `record='off'`.

Sources: [logfire/integrations/pydantic.py:27-28](), [logfire/integrations/pydantic.py:250-253](), [tests/test_pydantic_plugin.py:247-298]()

## Backward Compatibility and Patching

The plugin implements several patches to support both old and new Pydantic plugin APIs and fix bugs in Pydantic itself.

### API Compatibility Patching

Pydantic's plugin system originally used an event-based API (with `on_enter`, `on_success`, `on_error`, `on_exception` methods). The Logfire plugin uses a simpler decorator-based API. The `_patch_build_wrapper()` function patches Pydantic's `build_wrapper` function to support both APIs:

```mermaid
graph TB
    subgraph "Build Wrapper Patching"
        PATCH_CALL["_patch_build_wrapper()<br/>@lru_cache - run once"]
        IMPORT["Import pydantic.plugin<br/>_schema_validator"]
        REPLACE["Replace build_wrapper<br/>with _build_wrapper()"]
    end
    
    subgraph "Handler Processing"
        HANDLER_LIST["event_handlers list<br/>from multiple plugins"]
        CHECK_OLD["_wrap_with_old_handler()<br/>Check for on_enter etc."]
        CHECK_CALLABLE["Check if callable<br/>(new API)"]
    end
    
    subgraph "Old API Support"
        GET_METHODS["_get_handler_method()<br/>for each event type"]
        WRAP_FUNC["Create functools.wraps<br/>wrapper function"]
        CALL_EVENTS["Call on_enter,<br/>on_success/error/exception"]
    end
    
    subgraph "New API Support"
        CALL_HANDLER["handler(func)<br/>Decorator pattern"]
        RETURN_WRAPPED["Return wrapped<br/>function"]
    end
    
    PATCH_CALL --> IMPORT
    IMPORT --> REPLACE
    REPLACE --> HANDLER_LIST
    HANDLER_LIST --> CHECK_OLD
    CHECK_OLD -->|Has old methods| WRAP_FUNC
    CHECK_OLD -->|No old methods| CHECK_CALLABLE
    CHECK_CALLABLE --> CALL_HANDLER
    
    WRAP_FUNC --> GET_METHODS
    GET_METHODS --> CALL_EVENTS
    CALL_HANDLER --> RETURN_WRAPPED
```

**Handler Wrapper Patching Logic**

The `_build_wrapper()` function processes each handler in the event handlers list:

1. Checks if the handler has old-style methods (`on_enter`, `on_success`, `on_error`, `on_exception`) [logfire/integrations/pydantic.py:449-450]()
2. If found, wraps the validator function with those event handlers [logfire/integrations/pydantic.py:451-452]()
3. If not found, treats the handler as callable and invokes it with the validator function (new API) [logfire/integrations/pydantic.py:454-455]()
4. This allows multiple plugins with different API styles to coexist

Sources: [logfire/integrations/pydantic.py:403-465](), [tests/test_pydantic_plugin.py:949-1084]()

### PluggableSchemaValidator Bug Fix

The `_patch_PluggableSchemaValidator()` function patches a bug where accessing attributes before initialization causes infinite recursion:

```python
def __getattr__(self: Any, name: str) -> Any:
    if name == '_schema_validator':
        raise AttributeError(name)
    return getattr(self._schema_validator, name)
```

This patch is applied even when the plugin is disabled to fix the issue for all users.

Sources: [logfire/integrations/pydantic.py:418-446](), [tests/test_pydantic_plugin.py:1260-1265]()

### Lazy Initialization

The plugin wrappers check `GLOBAL_CONFIG._initialized` before recording to ensure spans aren't created before `logfire.configure()` is called:

```python
if not GLOBAL_CONFIG._initialized:
    return validator(input_data, *args, **kwargs)
```

This allows models to be defined when the plugin is activated by environment variables, but actual recording only starts after configuration.

Sources: [logfire/integrations/pydantic.py:116-122](), [tests/test_pydantic_plugin.py:1126-1169]()

## Nested Validation and Context Propagation

When models contain nested models, the plugin automatically creates parent-child span relationships. The validation spans use the standard OpenTelemetry context propagation, so nested validations appear as child spans:

```
pydantic.validate_python (Model2)
├── pydantic.validate_python (Model1)
```

Additionally, metrics from nested validations are aggregated into the parent span's `logfire.metrics` attribute, providing a summary of all validations that occurred during the parent validation.

Sources: [tests/test_pydantic_plugin.py:736-846]()

## Integration with Other Logfire Features

The Pydantic plugin integrates with several Logfire features:

### Sampling
While the `trace_sample_rate` setting exists in `LogfireSettings`, it's currently not fully implemented due to nesting logic issues. Sampling should be configured globally through Logfire's sampling options.

Sources: [logfire/integrations/pydantic.py:97-99](), [tests/test_pydantic_plugin.py:676-694]()

### Tags
Tags specified in `plugin_settings` are applied using the `with_tags()` method on the Logfire instance, ensuring they propagate to all spans and metrics created by that validator.

Sources: [logfire/integrations/pydantic.py:101-105](), [tests/test_pydantic_plugin.py:697-706]()

### JSON Schema
Validation results and errors are JSON-encoded using Logfire's JSON serialization system, which includes schema generation for structured data display in the Logfire UI.

Sources: [tests/test_pydantic_plugin.py:182-205]()

### SQLModel Support
The plugin works with SQLModel models (which subclass Pydantic's BaseModel) without any special configuration.

Sources: [tests/test_pydantic_plugin.py:1268-1303]()

---

