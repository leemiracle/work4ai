<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 9 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cli/test_commands.py](tests/cli/test_commands.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_schemas.py](tests/helpers/test_schemas.py)

</details>



The Spectral test suite is designed to validate the end-to-end pipeline from traffic capture to LLM-driven analysis and MCP tool execution. It utilizes `pytest` along with specialized fixtures and mocking utilities to isolate storage, simulate network traffic, and provide deterministic responses from LLM providers.

## Test Suite Structure

The infrastructure is organized into unit and integration tests that mirror the core library structure. Tests are primarily located in the `tests/` directory, with subdirectories covering CLI commands, helper utilities, and specific subsystems like schema inference.

### Core Testing Components

| Component | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Fixtures** | Provides reusable data models (`Trace`, `CaptureBundle`) and environment isolation. | [tests/conftest.py:1-51]() |
| **LLM Mocking** | Uses `FunctionModel` to intercept agent prompts and return predefined JSON/text. | [cli/helpers/llm/providers/testing.py:1-20]() |
| **Storage Isolation** | Uses `monkeypatch` on `SPECTRAL_HOME` to ensure tests don't affect local data. | [tests/cli/test_commands.py:108-110]() |
| **CLI Runner** | Uses `click.testing.CliRunner` to execute commands in a controlled environment. | [tests/cli/test_commands.py:113-119]() |

Sources: [tests/conftest.py:1-51](), [tests/cli/test_commands.py:100-120](), [cli/helpers/llm/providers/testing.py:1-20]()

## Testing Patterns and Fixtures

Spectral relies on a set of factory functions in `conftest.py` to generate complex data structures with minimal boilerplate. These helpers allow tests to focus on specific fields while maintaining valid `Pydantic` models for the rest of the object.

*   **`make_trace`**: Constructs a `Trace` object including `TraceMeta`, request/response bodies, and headers [tests/conftest.py:72-115]().
*   **`make_context`**: Generates UI interaction metadata (`Context`) used for testing the correlator [tests/conftest.py:117-135]().
*   **`sample_bundle`**: A fixture that assembles traces and contexts into a complete `CaptureBundle` [tests/conftest.py:255-266]().

For details on factory usage and mocking LLM responses via `set_test_model`, see **[Test Fixtures and Patterns](#9.1)**.

Sources: [tests/conftest.py:72-135](), [tests/conftest.py:255-266]()

## LLM-in-the-Loop Testing

Since much of Spectral's logic is "LLM-first," the testing infrastructure provides a `FunctionModel` to simulate AI behavior. This allows developers to test analysis pipelines (like OpenAPI generation) by matching prompt substrings and returning the expected JSON schema or grouping logic.

### LLM Mocking Data Flow

This diagram illustrates how a test case replaces the real LLM provider with a `FunctionModel` to validate the `Analyze` pipeline.

```mermaid
graph TD
    subgraph "Test Space"
        A["test_analyze_basic"] -- "1. set_test_model()" --> B["FunctionModel (mock)"]
        A -- "2. runner.invoke()" --> C["cli.openapi.analyze"]
    end

    subgraph "Code Entity Space"
        C -- "3. ask_json()" --> D["cli.helpers.llm.Conversation"]
        D -- "4. call" --> B
        B -- "5. returns groups_response" --> D
        D -- "6. parse to Pydantic" --> C
    end
    
    B -- "matches 'Group these observed URLs'" --> E["groups_response"]
    B -- "matches 'single API endpoint'" --> F["enrich_response"]
```

Sources: [tests/cli/test_commands.py:38-98](), [tests/helpers/test_llm.py:56-62]()

## Key Test Modules

The test suite is divided into functional areas that validate specific logic:

1.  **CLI Commands**: Tests in `tests/cli/test_commands.py` verify the `capture`, `analyze`, and `show` commands using `CliRunner` [tests/cli/test_commands.py:1-216]().
2.  **Schema Inference**: `tests/helpers/test_schemas.py` validates the `infer_schema` logic, ensuring it correctly handles nested objects, arrays of scalars, and date-time format detection [tests/helpers/test_schemas.py:1-171]().
3.  **LLM Helpers**: `tests/helpers/test_llm.py` covers the `Conversation` class, debug logging, and cost tracking [tests/helpers/test_llm.py:42-143]().

### Schema Inference Logic Flow

This diagram maps the natural language concept of "Schema Inference" to the internal functions that process captured traces.

```mermaid
graph LR
    subgraph "Natural Language Space"
        T["Captured Traces"]
        S["JSON Schema"]
    end

    subgraph "Code Entity Space"
        T --> F1["infer_path_schema"]
        T --> F2["infer_query_schema"]
        T --> F3["infer_schema"]
        
        F1 --> RES["Schema Object"]
        F2 --> RES
        F3 --> RES
        RES --> S
    end
```

For a deep dive into specific test modules for the proxy and MCP server, see **[Key Test Modules](#9.2)**.

Sources: [tests/helpers/test_schemas.py:1-171](), [tests/cli/test_commands.py:100-151]()

---

