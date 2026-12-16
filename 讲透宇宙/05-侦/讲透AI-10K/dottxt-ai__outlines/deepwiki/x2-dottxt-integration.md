<!-- source: DeepWiki mcp.deepwiki.com · repo dottxt-ai/outlines · extra page Dottxt Integration · fetched 2026-11-19 -->

# Dottxt Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outlines/models/dottxt.py](outlines/models/dottxt.py)
- [tests/models/test_dottxt.py](tests/models/test_dottxt.py)
- [tests/models/test_dottxt_type_adapter.py](tests/models/test_dottxt_type_adapter.py)
- [tests/models/test_openai_type_adapter.py](tests/models/test_openai_type_adapter.py)

</details>



## Purpose and Scope

This page documents the Dottxt service integration in Outlines, which provides structured JSON generation through an external API service. The integration is implemented in [outlines/models/dottxt.py]() and follows the standard Model Integration pattern using the `Model` and `AsyncModel` base classes.

For information about other API-based model integrations, see:
- OpenAI Integration [2.1.1]()
- Gemini Integration [2.1.2]()
- Anthropic Integration [2.1.3]()
- Mistral Integration [2.1.4]()

---

## Overview

The Dottxt integration provides access to Dottxt's API for constrained JSON generation. Unlike other API-based integrations, Dottxt **requires** an output type to be specified—it does not support unconstrained text generation. The integration is designed exclusively for structured output use cases.

### Key Characteristics

| Feature | Support | Notes |
|---------|---------|-------|
| Input Types | `str` only | No Chat, Images, or lists [outlines/models/dottxt.py:19-38]() |
| Output Types | JSON Schema only | No Regex or CFG support [outlines/models/dottxt.py:54-71]() |
| Streaming | ❌ No | `NotImplementedError` [outlines/models/dottxt.py:159-168]() |
| Batch Generation | ❌ No | `NotImplementedError` [outlines/models/dottxt.py:149-157]() |
| Vision Support | ❌ No | Text-only [outlines/models/dottxt.py:33-38]() |
| Async | ✅ Yes | Supported via `AsyncDottxt` [outlines/models/dottxt.py:171-246]() |

Sources: [outlines/models/dottxt.py:1-246]()

---

## Architecture Overview

The Dottxt integration consists of a type adapter (`DottxtTypeAdapter`) and two model wrappers (`Dottxt` and `AsyncDottxt`).

### Integration Architecture

```mermaid
graph TB
    subgraph "User Layer"
        User["User Code"]
        Generator["outlines.Generator"]
    end
    
    subgraph "Outlines Integration Layer"
        Dottxt["Dottxt / AsyncDottxt<br/>(Model / AsyncModel)"]
        DottxtTypeAdapter["DottxtTypeAdapter<br/>(ModelTypeAdapter)"]
    end
    
    subgraph "External Service"
        DottxtClient["dottxt.DotTxt / AsyncDotTxt<br/>(External Client)"]
        DottxtAPI["Dottxt API<br/>(Remote Service)"]
    end
    
    subgraph "Type System"
        JsonSchema["JsonSchema<br/>(outlines.types)"]
        PydanticModel["Pydantic BaseModel"]
        TypedDict["TypedDict"]
        Dataclass["dataclass"]
    end
    
    User -->|"from_dottxt(client)"| Dottxt
    Generator -->|"instantiated with"| Dottxt
    
    Dottxt -->|"uses"| DottxtTypeAdapter
    Dottxt -->|"wraps"| DottxtClient
    
    DottxtTypeAdapter -->|"format_input(str)"| DottxtTypeAdapter
    DottxtTypeAdapter -->|"format_output_type"| JsonSchema
    
    JsonSchema -->|"converts"| PydanticModel
    JsonSchema -->|"converts"| TypedDict
    JsonSchema -->|"converts"| Dataclass
    
    Dottxt -->|"client.generate()"| DottxtClient
    DottxtClient -->|"API Call"| DottxtAPI
    
    DottxtAPI -->|"JSON response"| DottxtClient
    DottxtClient -->|"dict result"| Dottxt
    Dottxt -->|"json.dumps(result)"| Generator
```

Sources: [outlines/models/dottxt.py:16-103](), [outlines/models/base.py]()

---

## Setup and Initialization

### Creating a Dottxt Client

The Dottxt integration requires an external `dottxt.DotTxt` or `dottxt.AsyncDotTxt` client instance.

```python
from dottxt import DotTxt as DottxtClient
import outlines

# Create Dottxt client
client = DottxtClient(api_key="your-api-key")

# Create Outlines model wrapper
model = outlines.from_dottxt(client, model="dottxt/dottxt-v1-alpha")
```

### Constructor Parameters

The `Dottxt` and `AsyncDottxt` classes [outlines/models/dottxt.py:87-103](), [outlines/models/dottxt.py:180-196]() accept:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `client` | `DottxtClient` / `AsyncDottxtClient` | Yes | External Dottxt client instance |
| `model` | `str` | No | Model identifier (e.g. `"dottxt/dottxt-v1-alpha"`) |

If `model` is not provided during initialization, it must be passed as a keyword argument to `generate()` calls [outlines/models/dottxt.py:136-140]().

Sources: [outlines/models/dottxt.py:87-103](), [outlines/models/dottxt.py:180-196](), [tests/models/test_dottxt.py:69-81]()

---

## Component Structure

### Class Hierarchy

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +generate()
    }
    class AsyncModel {
        <<abstract>>
        +generate()
    }
    class ModelTypeAdapter {
        <<abstract>>
        +format_input()
        +format_output_type()
    }
    
    class Dottxt {
        -client: DottxtClient
        -model: Optional[str]
        -type_adapter: DottxtTypeAdapter
        +generate(model_input, output_type, **kwargs) str
    }
    
    class AsyncDottxt {
        -client: AsyncDottxtClient
        -model: Optional[str]
        -type_adapter: DottxtTypeAdapter
        +generate(model_input, output_type, **kwargs) str
    }
    
    class DottxtTypeAdapter {
        +format_input(model_input: str) str
        +format_output_type(output_type: Any) str
    }
    
    Model <|-- Dottxt
    AsyncModel <|-- AsyncDottxt
    ModelTypeAdapter <|-- DottxtTypeAdapter
    Dottxt --> DottxtTypeAdapter : uses
    AsyncDottxt --> DottxtTypeAdapter : uses
```

Sources: [outlines/models/dottxt.py:16-171](), [outlines/models/base.py]()

---

## Input and Output Handling

### Input Validation

The `DottxtTypeAdapter.format_input()` method [outlines/models/dottxt.py:19-38]() strictly validates that the prompt is a string.

```mermaid
graph LR
    Input["model_input"]
    Check{{"isinstance(str)?"}}
    Return["return model_input"]
    Error["raise TypeError"]
    
    Input --> Check
    Check -->|Yes| Return
    Check -->|No| Error
```

### Output Type Support

Dottxt **requires** an output type and only supports JSON Schema-compatible types. The `format_output_type()` method [outlines/models/dottxt.py:40-77]() performs conversion via `JsonSchema.convert_to`.

| Type Category | Support | Conversion Target |
|---------------|---------|-------------------|
| `None` | ❌ No | Raises `TypeError` [outlines/models/dottxt.py:54-58]() |
| Pydantic `BaseModel` | ✅ Yes | JSON Schema string [outlines/models/dottxt.py:69-70]() |
| `dataclass` / `TypedDict` | ✅ Yes | JSON Schema string [outlines/models/dottxt.py:69-70]() |
| `Regex` / `CFG` | ❌ No | Raises `TypeError` [outlines/models/dottxt.py:59-68]() |

Sources: [outlines/models/dottxt.py:19-77](), [tests/models/test_dottxt_type_adapter.py:66-110]()

---

## Generation Flow

The `generate()` method coordinates type adaptation and client interaction.

```mermaid
sequenceDiagram
    participant User
    participant Dottxt
    participant Adapter as DottxtTypeAdapter
    participant Client as DottxtClient
    
    User->>Dottxt: generate(prompt, output_type)
    Dottxt->>Adapter: format_input(prompt)
    Adapter-->>Dottxt: prompt_str
    Dottxt->>Adapter: format_output_type(output_type)
    Adapter-->>Dottxt: json_schema_str
    
    Dottxt->>Client: client.generate(input=prompt_str, response_format=json_schema_str)
    Client-->>Dottxt: dict_result
    Dottxt-->>User: json.dumps(dict_result)
```

### Implementation Details

The `generate()` method [outlines/models/dottxt.py:105-147]() (and its async counterpart [outlines/models/dottxt.py:198-239]()) performs the following:

1. **Type Adaptation**: Invokes `type_adapter.format_input` and `format_output_type` [outlines/models/dottxt.py:130-131]().
2. **Model Selection**: Ensures a `model` identifier is present [outlines/models/dottxt.py:133-140]().
3. **API Execution**: Calls `self.client.generate` with `response_format` [outlines/models/dottxt.py:142-146]().
4. **Serialization**: Converts the resulting dictionary back to a JSON string via `json.dumps()` [outlines/models/dottxt.py:147]().

Sources: [outlines/models/dottxt.py:105-147](), [outlines/models/dottxt.py:198-239]()

---

## Limitations and Constraints

### Unsupported Features

| Feature | Implementation Status |
|---------|-----------------------|
| **Streaming** | Raises `NotImplementedError` [outlines/models/dottxt.py:159-168]() |
| **Batching** | Raises `NotImplementedError` [outlines/models/dottxt.py:149-157]() |
| **Regex/CFG** | Explicitly blocked in `format_output_type` [outlines/models/dottxt.py:59-68]() |
| **Multimodal** | Rejects non-string inputs in `format_input` [outlines/models/dottxt.py:33-38]() |

### Explicit Error Messages

The implementation provides clear error messages for unsupported features:
- **No output type**: `"You must provide an output type. Dottxt only supports constrained generation."` [outlines/models/dottxt.py:55-58]()
- **Regex/CFG**: `"Regex-based structured outputs will soon be available with Dottxt."` [outlines/models/dottxt.py:61-63]()
- **Non-string input**: `"The input type {model_input} is not available with Dottxt."` [outlines/models/dottxt.py:35-37]()

Sources: [outlines/models/dottxt.py:33-168](), [tests/models/test_dottxt.py:83-97]()

---

## Factory Function

The `from_dottxt()` function [outlines/models/dottxt.py:249-276]() automatically selects between `Dottxt` and `AsyncDottxt` based on the provided client type.

```python
import outlines
from dottxt import DotTxt

client = DotTxt(api_key="...")
model = outlines.from_dottxt(client, model="dottxt/dottxt-v1-alpha")
```

Sources: [outlines/models/dottxt.py:249-276](), [tests/models/test_dottxt.py:69-81]()

---

