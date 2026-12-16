<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/logfire · page 8 Data Processing Pipeline · fetched 2026-11-25 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logfire-api/logfire_api/_internal/cli/run.pyi](logfire-api/logfire_api/_internal/cli/run.pyi)
- [logfire-api/logfire_api/_internal/formatter.pyi](logfire-api/logfire_api/_internal/formatter.pyi)
- [logfire-api/logfire_api/_internal/integrations/fastapi.pyi](logfire-api/logfire_api/_internal/integrations/fastapi.pyi)
- [logfire-api/logfire_api/_internal/integrations/starlette.pyi](logfire-api/logfire_api/_internal/integrations/starlette.pyi)
- [logfire-api/logfire_api/_internal/logs.pyi](logfire-api/logfire_api/_internal/logs.pyi)
- [logfire-api/logfire_api/_internal/scrubbing.pyi](logfire-api/logfire_api/_internal/scrubbing.pyi)
- [logfire-api/logfire_api/integrations/httpx.pyi](logfire-api/logfire_api/integrations/httpx.pyi)
- [tests/test_formatter.py](tests/test_formatter.py)

</details>



This document provides an overview of Logfire's data processing pipeline, which transforms user-provided attributes and messages into structured telemetry data ready for export. The pipeline consists of four main stages:

1.  **Message Formatting** - Processes f-strings and message templates (see [Message Formatting and F-String Magic](#8.1))
2.  **JSON Serialization** - Converts Python objects to JSON-serializable values (see [JSON Serialization and Schema Generation](#8.2))
3.  **Schema Generation** - Creates JSON schemas with type metadata (see [JSON Serialization and Schema Generation](#8.2))
4.  **Data Scrubbing** - Redacts sensitive information (see [Data Scrubbing and Security](#8.3))

Additionally, **Sampling** (see [Sampling](#8.4)) determines which spans are exported to reduce telemetry volume.

Each stage is covered in detail in its respective child page. This overview focuses on how these components fit together.

## Pipeline Architecture

The complete data processing pipeline transforms user code into structured telemetry data through the following stages:

```mermaid
flowchart LR
    subgraph "User Code"
        A["logfire.info('msg', **attrs)"]
    end
    
    subgraph "Message Formatting"
        B["logfire_format_with_magic()"]
        B1["inspect_arguments()"]
        B --> B1
    end
    
    subgraph "Serialization & Schema"
        C["to_json_value()"]
        D["create_json_schema()"]
        E["attributes_json_schema_properties()"]
    end
    
    subgraph "Data Scrubbing"
        F["Scrubber.scrub()"]
        F1["Pattern matching"]
        F --> F1
    end
    
    subgraph "Span Creation"
        G["_LogfireWrappedSpan"]
        H["ReadableSpan"]
    end
    
    A --> B
    B --> C
    B --> D
    D --> E
    C --> F
    F --> G
    G --> H
```

**Complete Data Processing Pipeline**

The pipeline processes attributes in the following order:
1.  F-strings are parsed to extract variable names and values
2.  Python objects are converted to JSON-serializable values
3.  JSON schemas are generated to preserve type information
4.  Sensitive data is redacted based on scrubbing patterns
5.  Processed attributes are attached to spans/logs

Sources: [logfire-api/logfire_api/_internal/formatter.pyi:31-31](), [logfire-api/logfire_api/_internal/scrubbing.pyi:51-51]()

## Message Formatting Overview

The first stage processes message templates, particularly f-strings with the "magic" inspection feature. When `inspect_arguments=True`, the system:

-   Parses f-string expressions using AST inspection
-   Extracts variable names and their values
-   Adds them to span attributes automatically

Example:
```python
x = 42
logfire.info(f'Value is {x}')  # Automatically captures 'x' as attribute
```

This feature is implemented in `logfire_format_with_magic()` [logfire-api/logfire_api/_internal/formatter.pyi:31-31]() and is covered in detail in [Message Formatting and F-String Magic](#8.1). The `chunks_formatter` [logfire-api/logfire_api/_internal/formatter.pyi:28-28]() is responsible for breaking down the format string into literal and argument chunks, which are then processed.

Sources: [logfire-api/logfire_api/_internal/formatter.pyi:26-28](), [logfire-api/logfire_api/_internal/formatter.pyi:31-31]()

## JSON Serialization Overview

The `to_json_value()` function converts Python objects to JSON-serializable values while preserving semantic information:

| Type Category | Examples | Encoding Strategy |
|---------------|----------|-------------------|
| **Primitives** | `int`, `str`, `bool`, `float` | Pass through unchanged |
| **Collections** | `list`, `dict`, `tuple`, `set` | Recursive encoding |
| **Dataclasses** | Standard and Pydantic | Extract field values |
| **Temporal** | `datetime`, `date`, `time` | ISO format strings |
| **Data Science** | `numpy.ndarray`, `pandas.DataFrame` | Nested arrays with truncation |
| **SQLAlchemy** | ORM models | Extract mapped attributes |
| **Other** | `bytes`, `Enum`, `UUID`, etc. | Type-specific conversions |

Circular references are detected and replaced with `'<circular reference>'` to prevent infinite recursion.

See [JSON Serialization and Schema Generation](#8.2) for detailed type handling and encoding logic.

Sources: [logfire-api/logfire_api/_internal/formatter.pyi:31-31]()

## Schema Generation Overview

Parallel to JSON encoding, the `create_json_schema()` function generates JSON schemas that describe the structure and types of attributes. These schemas enable:

-   Accurate type reconstruction in the frontend
-   Formatted display with appropriate Python syntax
-   Metadata preservation (e.g., DataFrame dimensions, NumPy shapes)

The schema system uses custom `x-` prefixed keywords to store Python-specific metadata:

```mermaid
flowchart TD
    A["Python Object"] --> B["create_json_schema()"]
    B --> C{"Type Category"}
    C -->|"Dataclass"| D["_dataclass_schema()"]
    C -->|"Pydantic"| E["_pydantic_model_schema()"]
    C -->|"DataFrame"| F["_pandas_schema()"]
    C -->|"ndarray"| G["_numpy_schema()"]
    C -->|"Enum"| H["_enum_schema()"]
    C -->|"Other"| I["type_to_schema lookup"]
    
    D --> J["Schema with x-python-datatype"]
    E --> J
    F --> K["Schema with x-columns, x-row-count"]
    G --> L["Schema with x-shape, x-dtype"]
    H --> M["Schema with enum values"]
    I --> J
    
    J --> N["attributes_json_schema()"]
    K --> N
    L --> N
    M --> N
```

**JSON Schema Generation Pipeline**

Custom schema keywords include:

| Keyword | Purpose | Example Value |
|---------|---------|---------------|
| `x-python-datatype` | Python type identifier | `"dataclass"`, `"PydanticModel"` |
| `x-columns` | DataFrame column names | `["col1", "col2"]` |
| `x-shape` | NumPy array dimensions | `[10, 20, 3]` |
| `x-dtype` | NumPy data type | `"float64"` |

The `attributes_json_schema_properties()` function processes all attributes and combines their schemas into a single schema object stored in span attributes.

See [JSON Serialization and Schema Generation](#8.2) for detailed schema generation logic.

Sources: [logfire-api/logfire_api/_internal/scrubbing.pyi:3-3]()

## Data Scrubbing Overview

After attributes are serialized and schemas are generated, the `Scrubber` [logfire-api/logfire_api/_internal/scrubbing.pyi:51-51]() applies pattern-based redaction to prevent sensitive information from being exported. The scrubbing system:

-   Matches attribute names and values against regex patterns
-   Redacts matches by replacing them with `'[Scrubbed due to ...]'`
-   Tracks which attributes were scrubbed in the `logfire.scrubbed` attribute
-   Supports custom callback functions for advanced scrubbing logic via `ScrubbingOptions.callback` [logfire-api/logfire_api/_internal/scrubbing.pyi:32-32]().

```mermaid
flowchart LR
    A["Span Attributes"] --> B["Scrubber.scrub()"]
    B --> C["Check default patterns"]
    C --> D["Check custom patterns"]
    D --> E{"Match found?"}
    E -->|Yes| F["Redact value"]
    E -->|No| G["Keep original value"]
    F --> H["Add to scrubbed list"]
    G --> I["Final attributes"]
    H --> I
```

**Data Scrubbing Pipeline**

Default patterns [logfire-api/logfire_api/_internal/scrubbing.pyi:14-14]() include common sensitive fields like:
-   `password`, `passwd`, `pwd`
-   `secret`, `api_key`, `auth`
-   `token`, `access_token`
-   Credit card patterns, social security numbers

The scrubbing system is configured via `ScrubbingOptions` [logfire-api/logfire_api/_internal/scrubbing.pyi:30-33]() at configuration time. The `MessageValueCleaner` [logfire-api/logfire_api/_internal/scrubbing.pyi:77-77]() is used to scrub and truncate formatted field values within the message attribute. See [Data Scrubbing and Security](#8.3) for detailed pattern matching and configuration.

Sources: [logfire-api/logfire_api/_internal/scrubbing.pyi:14-14](), [logfire-api/logfire_api/_internal/scrubbing.pyi:30-33](), [logfire-api/logfire_api/_internal/scrubbing.pyi:51-51](), [logfire-api/logfire_api/_internal/scrubbing.pyi:77-77]()

## Sampling Overview

While not strictly part of attribute processing, sampling decisions affect which spans are exported after they've been processed. Logfire supports two sampling strategies:

1.  **Head Sampling** - Probabilistic sampling at span creation time
2.  **Tail Sampling** - Deferred sampling after span completion based on span properties

```mermaid
flowchart TD
    A["Span Created"] --> B["Head Sampling Decision"]
    B -->|Sampled| C["Process normally"]
    B -->|Not Sampled| D["Skip export"]
    C --> E["Span Completed"]
    E --> F["Tail Sampling Decision"]
    F -->|Include| G["Export"]
    F -->|Drop| H["Discard"]
```

**Sampling Decision Points**

Sampling is configured via `SamplingOptions`:
-   `head`: Probability (0.0-1.0) for head sampling
-   `tail`: Rules for tail sampling based on span attributes

The `TailSamplingProcessor` evaluates spans after completion and can make more intelligent decisions based on:
-   Span duration
-   Error status
-   Custom attribute values
-   Trace sampling rate override via `with_trace_sample_rate()`

See [Sampling](#8.4) for detailed sampling configuration and strategies.

Sources: []()

## Type System Integration

The data processing system integrates with Logfire's broader type system through several key interfaces:

```mermaid
graph TB
    subgraph "Core Processing"
        A["to_json_value()"]
        B["create_json_schema()"]
        C["JsonArgsValueFormatter"]
    end
    
    subgraph "Type Detection"
        D["is_sqlalchemy()"]
        E["is_attrs()"]
        F["dataclasses.is_dataclass()"]
    end
    
    subgraph "External Libraries"
        G["pydantic"]
        H["pandas"]
        I["numpy"]
        J["sqlalchemy"]
        K["attrs"]
    end
    
    A --> D
    A --> E
    A --> F
    B --> D
    B --> E
    B --> F
    
    D --> J
    E --> K
    A --> G
    A --> H
    A --> I
    B --> G
    B --> H
    B --> I
    C --> G
    C --> H
    C --> I
```

**Type System Integration**

The system handles optional dependencies gracefully through `contextlib.suppress(ModuleNotFoundError)` blocks, ensuring that Logfire works even when optional libraries aren't installed.

Sources: []()

---

