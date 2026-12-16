<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Function Tools · fetched 2026-11-13 -->

# Function Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/004-python-function-calling-loop.md](docs/specs/004-python-function-calling-loop.md)
- [python/packages/anthropic/README.md](python/packages/anthropic/README.md)
- [python/packages/anthropic/agent_framework_anthropic/__init__.py](python/packages/anthropic/agent_framework_anthropic/__init__.py)
- [python/packages/anthropic/agent_framework_anthropic/_chat_client.py](python/packages/anthropic/agent_framework_anthropic/_chat_client.py)
- [python/packages/anthropic/tests/test_anthropic_client.py](python/packages/anthropic/tests/test_anthropic_client.py)
- [python/packages/core/agent_framework/_agents.py](python/packages/core/agent_framework/_agents.py)
- [python/packages/core/agent_framework/_clients.py](python/packages/core/agent_framework/_clients.py)
- [python/packages/core/agent_framework/_compaction.py](python/packages/core/agent_framework/_compaction.py)
- [python/packages/core/agent_framework/_serialization.py](python/packages/core/agent_framework/_serialization.py)
- [python/packages/core/agent_framework/_tools.py](python/packages/core/agent_framework/_tools.py)
- [python/packages/core/agent_framework/_types.py](python/packages/core/agent_framework/_types.py)
- [python/packages/core/agent_framework/observability.py](python/packages/core/agent_framework/observability.py)
- [python/packages/core/tests/core/test_agents.py](python/packages/core/tests/core/test_agents.py)
- [python/packages/core/tests/core/test_clients.py](python/packages/core/tests/core/test_clients.py)
- [python/packages/core/tests/core/test_compaction.py](python/packages/core/tests/core/test_compaction.py)
- [python/packages/core/tests/core/test_function_invocation_logic.py](python/packages/core/tests/core/test_function_invocation_logic.py)
- [python/packages/core/tests/core/test_observability.py](python/packages/core/tests/core/test_observability.py)
- [python/packages/core/tests/core/test_serializable_mixin.py](python/packages/core/tests/core/test_serializable_mixin.py)
- [python/packages/core/tests/core/test_tools.py](python/packages/core/tests/core/test_tools.py)
- [python/packages/core/tests/core/test_types.py](python/packages/core/tests/core/test_types.py)
- [python/samples/02-agents/compaction/README.md](python/samples/02-agents/compaction/README.md)

</details>



This page details how to define function tools using the `@tool` decorator (Python) or `AIFunction` (.NET), schema generation, parameter validation, and execution lifecycles. Function tools act as the bridge between an AI model's natural language requests and typed application code.

For advanced execution and approval mechanisms, see [Function Invocation and Approval (page://3.3.2)]. For hosted tools like code interpreters, see [Hosted Tools (page://3.3.3)]. For integration with external tool servers, refer to [Model Context Protocol (MCP) (page://3.3.4)].

---

## Overview

Function tools enable AI models to invoke typed code routines securely. Key features provided by the framework include:

- **Automatic generation of JSON schemas** from function signatures and type annotations `[python/packages/core/agent_framework/_tools.py:1100-1216]`.
- **Pydantic-powered argument validation** ensuring inputs conform to expected schemas prior to function execution `[python/packages/core/agent_framework/_tools.py:448-463]`.
- **Result parsing** to serialize function return values into strings or structured content consumable by models `[python/packages/core/agent_framework/_tools.py:580-602]`.
- **Approval modes** for secure control over sensitive tools via explicit user or automated consent `[python/packages/core/agent_framework/_tools.py:238]`.
- **Invocation limits** and error thresholds to avoid runaway executions and infinite loops `[python/packages/core/agent_framework/_tools.py:394-407]`.
- **OpenTelemetry observability** with tracing spans and invocation duration histograms for monitoring tool usage `[python/packages/core/agent_framework/observability.py:39-68]`, `[python/packages/core/agent_framework/_tools.py:220]`.

Sources: `[python/packages/core/agent_framework/_tools.py:208-1216]()`, `[python/packages/core/agent_framework/observability.py:39-68]()`

---

## Architecture and Data Flow

### Mapping Natural Language to Code (Python)

This diagram illustrates how docstrings, type hints, and annotated metadata in natural language source code are parsed and transformed into code entities (`FunctionTool` and corresponding Pydantic input models).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DOC["FunctionDocstring"]
        HINTS["TypeHints"]
        ANNOT["AnnotatedMetadata"]
    end

    subgraph "CodeEntitySpace"
        DECORATOR["toolDecorator"]
        TOOL_CLASS["FunctionTool"]
        INPUT_MODEL["PydanticInputModel"]
        PARSE_FUNC["_parse_annotation"]
        INFER_FUNC["_create_input_model_from_func"]
    end

    DOC -->|"Extracts description"| TOOL_CLASS
    HINTS -->|"Parsed"| INFER_FUNC
    ANNOT -->|"Processed"| PARSE_FUNC
    INFER_FUNC -->|"Generates"| INPUT_MODEL
    DECORATOR -->|"Wraps function"| TOOL_CLASS
    TOOL_CLASS -->|"Holds"| INPUT_MODEL
```
Sources: `[python/packages/core/agent_framework/_tools.py:208-1218]()`

### FunctionTool Invocation Lifecycle

The invocation lifecycle bridges the model’s function call request to the actual execution of the function tool, validating inputs, executing the code, and returning the response.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MODEL_CALL["ModelFunctionCall"]
        MODEL_RESULT["ModelReceivesResult"]
    end

    subgraph "CodeEntitySpace"
        INVOKE["FunctionTool.invoke"]
        VALIDATE["ArgumentValidation"]
        EXECUTE["FunctionTool.__call__"]
        OTEL["get_function_span"]
        HISTOGRAM["InvocationDurationHistogram"]
    end

    MODEL_CALL -->|"Passes args"| INVOKE
    INVOKE -->|"Validate args"| VALIDATE
    VALIDATE -->|"Valid data"| EXECUTE
    INVOKE -.->|"Collects metrics"| OTEL
    EXECUTE -.->|"Measures duration"| HISTOGRAM
    EXECUTE -->|"Return serialized string"| MODEL_RESULT
```

Sources: `[python/packages/core/agent_framework/_tools.py:208-246]()`, `[python/packages/core/agent_framework/_tools.py:391-417]()`, `[python/packages/core/agent_framework/observability.py:39-68]()`, `[python/packages/core/agent_framework/_tools.py:220]()`, `[docs/specs/004-python-function-calling-loop.md:66-123]()`

---

## Python Implementation: `@tool` Decorator and `FunctionTool`

### The `@tool` Decorator

The `@tool` decorator is the recommended entry point for creating function tools in Python. It can be applied directly to a function or configured with custom parameters such as name, description, schema overrides, approval mode, and invocation limits.

| Parameter          | Type                     | Description                                                           |
|--------------------|--------------------------|-----------------------------------------------------------------------|
| `name`             | `str`                    | Optional tool name; by default, the Python function's name is used.   |
| `description`      | `str`                    | Optional description, defaults to function docstring if omitted.      |
| `schema`           | `BaseModel` or `dict`    | Optional override for the JSON Schema model inferred from the function.|
| `approval_mode`    | `str`                    | Control user approval flows for secure tool execution.                |
| `max_invocations`  | `int`                    | Maximum number of allowed invocations during a single agent run.      |

Sources: `[python/packages/core/agent_framework/_tools.py:208-300]()`

### Schema Generation

The framework inspects function signatures and type annotations to build corresponding Pydantic input models:

- **Literal types**: Converted to JSON Schema enum constraints via `_parse_annotation()` `[python/packages/core/agent_framework/_tools.py:1232-1234]()`.
- **Annotated types**: Metadata strings in `Annotated[T, "description"]` are extracted as parameter descriptions `[python/packages/core/agent_framework/_tools.py:1248-1250]()`.
- **Pydantic Field instances**: Constraints such as `ge`, `le`, or defaults declared via `Field()` are preserved for validation and schema generation `[python/packages/core/agent_framework/_tools.py:1255-1260]()`.

Sources: `[python/packages/core/agent_framework/_tools.py:1100-1260]()`

### Result Parsing

The `FunctionTool` class includes result parsing logic that converts Python return values into serializable strings or structured content suitable for AI consumption:

- Pydantic models use `.model_dump()` for serialization.
- Content objects use `.to_dict()` `[python/packages/core/agent_framework/_types.py:1506-1517]()`.
- Special marker `SKIP_PARSING` allows returning raw Python objects instead of stringified content `[python/packages/core/agent_framework/_tools.py:132-133]()`.

Sources: `[python/packages/core/agent_framework/_tools.py:580-602]`, `[python/packages/core/agent_framework/_types.py:1506-1517]()`

---

## .NET Implementation: `AIFunction` and `ChatClientAgent`

In the .NET ecosystem, the primary function tool abstraction is `AIFunction` from `Microsoft.Extensions.AI`, with integration managed by `ChatClientAgent`.

### ChatClientAgent Integration

`ChatClientAgent` consumes an `IChatClient` to manage chat and tool execution. Tools including functions (`AIFunction`) are injected via `ChatClientAgentOptions` or directly passed in the constructor.

Key points:
- Tools are passed into the agent as a list of `AITool` objects, where `AIFunction` represents code functions `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:82-98]()`.
- The agent treats LLM-generated arguments as untrusted input requiring careful handling `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:22-34]()`.
- Reflection and JSON schema generation are utilized to build parameter schemas and invoke methods safely.

Sources: `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:18-120]`, `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:1-50]`

---

## Parameter Validation and Error Handling

### Validation Logic

- **Python**: Arguments passed to the function tool invocation are validated against a Pydantic-generated `input_model` created from the function signature `[python/packages/core/agent_framework/_tools.py:448-463]()`. Validation failures raise `ValidationError`, which is captured and reported back to the model for correction.
- **.NET**: Method parameters are validated according to `AIFunction` and reflected metadata during method execution.

### Invocation Limits

To prevent infinite or runaway tool execution:
- `max_invocations`: Caps total calls to a single tool within one run `[python/packages/core/agent_framework/_tools.py:254]()`.
- `max_consecutive_errors_per_request`: Halts invocation attempts with a `ToolException` if a tool fails consecutively past the threshold (default 3) `[python/packages/core/agent_framework/_tools.py:96-103]`, `[python/packages/core/agent_framework/_tools.py:399-407]()`.

Sources: `[python/packages/core/agent_framework/_tools.py:96-103]`, `[python/packages/core/agent_framework/_tools.py:254-407]`, `[python/packages/core/agent_framework/_tools.py:448-463]()`

---

## Comparison: Python vs .NET

| Feature                  | Python Implementation                          | .NET Implementation                                       |
|--------------------------|-----------------------------------------------|-----------------------------------------------------------|
| **Core Abstraction**     | `FunctionTool` class `[python/packages/core/agent_framework/_tools.py:208]()` | `AIFunction` class (Microsoft.Extensions.AI)               |
| **Creation Method**      | `@tool` decorator                              | `AIFunctionFactory.Create`                                 |
| **Schema Engine**        | Pydantic models and JSON Schema generation    | System.Reflection and JSON Schema                         |
| **Argument Validation**  | Pydantic `model_validate()`                    | Type-safe method invocation with reflected metadata       |
| **Telemetry/Observability** | OpenTelemetry spans with `get_function_span()` `[python/packages/core/agent_framework/observability.py:39]()` | Standard .NET diagnostics (`ActivitySource`)             |
| **Tool Approval**        | Configurable approval modes                     | Approval via custom agent/user logic                       |

Sources: `[python/packages/core/agent_framework/_tools.py:208]`, `[python/packages/core/agent_framework/observability.py:39]()`

---

## Summary

Function tools in the Microsoft Agent Framework allow AI models to call typed code routines with semantic schema validation, execution controls, and observability. The Python `@tool` decorator and `FunctionTool` class offer Pydantic-powered schema generation and validation, while .NET provides `AIFunction` integrated through `ChatClientAgent`. Together, they establish a robust framework for secure tool-augmented agent interactions.

Sources:  
- `[python/packages/core/agent_framework/_tools.py:208-246,391-417,448-463,580-602,894-966,1100-1218,96-103,254-407]()`  
- `[python/packages/core/agent_framework/_types.py:1506-1517]()`  
- `[python/packages/core/tests/core/test_tools.py:25-109]()`  
- `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgent.cs:18-120]()`  
- `[dotnet/src/Microsoft.Agents.AI/ChatClient/ChatClientAgentOptions.cs:1-50]()`  
- `[python/packages/core/agent_framework/observability.py:39-68]()`  
- `[docs/specs/004-python-function-calling-loop.md:66-123]()`

---

