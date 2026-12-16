<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 6 Tool Calling · fetched 2026-11-19 -->

# Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/mcp/__init__.py](aisuite/mcp/__init__.py)
- [aisuite/mcp/tool_wrapper.py](aisuite/mcp/tool_wrapper.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [aisuite/utils/tools.py](aisuite/utils/tools.py)
- [tests/utils/test_mcp_memory_integration.py](tests/utils/test_mcp_memory_integration.py)
- [tests/utils/test_tools_mcp_schema.py](tests/utils/test_tools_mcp_schema.py)

</details>



This page documents aisuite's tool calling system, which enables LLMs to invoke Python functions and external MCP tools during conversations. The system provides two modes of operation: manual tool handling where developers control execution flow, and automatic multi-turn execution where the library manages tool calls iteratively until completion or a maximum turn limit is reached.

For MCP-specific integration details including stdio/HTTP transports and server configuration, see [MCP Integration](#7). For provider-specific tool calling capabilities, see [Providers](#9).

---

## Overview

Tool calling enables LLMs to request execution of functions during a conversation. The system converts Python functions into OpenAI-compatible tool specifications through automatic introspection of function signatures, type annotations, and docstrings. The `Tools` class manages tool registration, schema generation, validation, and execution.

**Key Components:**

| Component | Purpose | File Path |
|-----------|---------|-----------|
| `Tools` | Registry and executor for all tools | [aisuite/utils/tools.py:39]() |
| `MCPToolWrapper` | Wraps MCP tools as Python callables | [aisuite/mcp/tool_wrapper.py:19]() |
| `chat.completions.create()` | Entry point accepting `tools` and `max_turns` parameters | [aisuite/client.py:105]() |

**Sources:** [aisuite/utils/tools.py:39-109](), [aisuite/client.py:105-116]()

---

## Tool Calling Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Intent<br/>'Read README.md'"]
        LLMResponse["LLM Response<br/>tool_calls: [{name: 'read_file', ...}]"]
    end

    subgraph "Code Entity Space (aisuite)"
        subgraph "Registration"
            PythonFunc["Python Function<br/>def my_tool(...)"]
            MCPConfig["MCP Config Dict<br/>{'type': 'mcp', ...}"]
            ToolsClass["aisuite.utils.tools.Tools"]
            AddTool["Tools._add_tool()"]
        end
        
        subgraph "Processing"
            Infer["Tools.__infer_from_signature()"]
            PydanticGen["pydantic.create_model()"]
            SchemaConv["Tools._convert_to_tool_spec()"]
        end
        
        subgraph "Execution"
            Execute["Tools.execute_tool()"]
            Validate["Pydantic Validation"]
            Invoke["Function Invocation"]
        end
    end
    
    UserIntent --> LLMResponse
    PythonFunc --> AddTool
    MCPConfig --> AddTool
    AddTool --> Infer
    Infer --> PydanticGen
    PydanticGen --> SchemaConv
    
    LLMResponse --> Execute
    Execute --> Validate
    Validate --> Invoke
```

**Diagram: Tool Registration and Execution Flow**

The `Tools` class accepts Python functions, MCP configuration dicts, or OpenAI JSON schemas. Python functions are introspected to generate Pydantic models and OpenAI-compatible schemas. All tools are stored in a unified registry accessible via the `tools()` method [aisuite/utils/tools.py:111-115]().

**Sources:** [aisuite/utils/tools.py:39-115](), [aisuite/utils/tools.py:191-238]()

---

## Manual vs Automatic Tool Calling Modes

The system supports two distinct modes controlled by the presence of the `max_turns` parameter:

### Manual Mode (Default)

When `max_turns` is **not specified**, the library returns tool call requests in the response without executing them. Developers handle tool execution and result formatting. The `Message` object in the response will contain `tool_calls` if the model requested them [aisuite/framework/message.py:26-35]().

**Use cases:**
- Custom validation logic before execution
- Selective tool execution based on business rules
- Integration with existing tool execution pipelines

**Sources:** [aisuite/framework/message.py:26-35](), [aisuite/client.py:144-180]()

### Automatic Mode

When `max_turns` is **specified**, the library automatically executes tool calls in a loop. The `Completions` class handles the conversion of MCP configurations into callable tools via `_process_mcp_configs` [aisuite/client.py:144-171]() and manages the execution loop.

The loop continues until:
1. The LLM stops requesting tools (conversation complete)
2. `max_turns` limit is reached
3. An error occurs

**Sources:** [aisuite/client.py:144-171](), [aisuite/utils/tools.py:316-370]()

---

## The Tools Class

The `Tools` class at [aisuite/utils/tools.py:39]() serves as the central registry and executor for all tools.

### Core Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `_add_tool(func, param_model)` | Register a tool with optional Pydantic model | None |
| `tools(format="openai")` | Get tool specifications in specified format | List of tool specs |
| `execute_tool(tool_calls)` | Execute tool calls with validation | Tuple of (results, messages) |
| `_convert_to_tool_spec(func, model)`| Converts function/model to JSON schema | Dict[str, Any] |

### Internal Data Structure

Tools are stored in the `_tools` dictionary [aisuite/utils/tools.py:41]():

```python
self._tools[func.__name__] = {
    "function": func,           # Callable
    "param_model": param_model, # Pydantic model for validation
    "spec": tool_spec           # OpenAI-compatible schema
}
```

**Sources:** [aisuite/utils/tools.py:39-47](), [aisuite/utils/tools.py:84-109]()

---

## Python Function Introspection

When a Python function is added without an explicit Pydantic model, the `Tools` class performs automatic introspection using `inspect.signature` and `docstring_parser` [aisuite/utils/tools.py:3-5]().

```mermaid
graph LR
    subgraph "Input Code"
        Func["Python def my_func(...)"]
    end

    subgraph "Introspection Engine"
        Sig["inspect.signature()"]
        Doc["docstring_parser.parse()"]
        Types["Type Annotations"]
    end

    subgraph "Output Schema"
        Model["Pydantic Model"]
        JSON["OpenAI JSON Schema"]
    end

    Func --> Sig
    Func --> Doc
    Sig --> Types
    Types --> Model
    Doc --> JSON
    Model --> JSON
```

**Diagram: Function to Tool Schema Conversion**

### Required Function Attributes

1. **Type Annotations**: All parameters must have type annotations [aisuite/utils/tools.py:210-214]().
2. **Docstring**: Function docstring becomes tool description [aisuite/utils/tools.py:216-217]().
3. **Parameter Descriptions**: Extracted from docstring Args section [aisuite/utils/tools.py:219-224]().

**Sources:** [aisuite/utils/tools.py:191-238](), [aisuite/utils/tools.py:116-132]()

---

## Tool Execution and Validation

### Argument Validation

The `execute_tool()` method performs validation using the registered Pydantic model. If arguments are provided as a JSON string, they are parsed before validation [aisuite/utils/tools.py:334-340]().

1. **Parse Arguments**: Converts string JSON to dict.
2. **Validate**: Passes arguments through the generated `param_model` [aisuite/utils/tools.py:344]().
3. **Execute**: Calls the function with validated arguments [aisuite/utils/tools.py:346]().
4. **Format Results**: Creates tool result messages with `tool_call_id` [aisuite/utils/tools.py:356-361]().

**Sources:** [aisuite/utils/tools.py:316-370]()

---

## MCP Tool Integration

MCP tools are wrapped by `MCPToolWrapper` to appear as standard Python callables [aisuite/mcp/tool_wrapper.py:19](). The wrapper preserves the original MCP JSON Schema in the `__mcp_input_schema__` attribute to prevent information loss during schema conversion [aisuite/mcp/tool_wrapper.py:75]().

### MCP Tool Detection

The `Tools` class detects MCP tools via the `__mcp_input_schema__` attribute [aisuite/utils/tools.py:89]():

```python
if hasattr(func, "__mcp_input_schema__") and func.__mcp_input_schema__:
    # Use original MCP schema directly to preserve all JSON Schema details
    tool_spec = self._convert_mcp_schema_to_tool_spec(func)
    # Create Pydantic model from MCP schema for validation
    param_model = self._create_pydantic_model_from_mcp_schema(func)
```

This handling preserves complex JSON Schema features like arrays of objects and nested structures that are common in MCP servers like the memory server [tests/utils/test_mcp_memory_integration.py:20-49]().

**Sources:** [aisuite/utils/tools.py:88-93](), [aisuite/mcp/tool_wrapper.py:19-76](), [tests/utils/test_mcp_memory_integration.py:20-49]()

---

## Type Mapping

The `_convert_to_tool_spec()` method maps Python types to JSON Schema types [aisuite/utils/tools.py:141]():

| Python Type | JSON Schema Type | Notes |
|-------------|------------------|-------|
| `str` | `"string"` | Basic string type |
| `int` | `"integer"` | Integer numbers |
| `float` | `"number"` | Floating point |
| `bool` | `"boolean"` | True/False |
| `Optional[T]` | Type `T` | Unwrapped via `_unwrap_optional` |
| `Enum` | `"string"` | Enum values extracted to `"enum"` field |

**Sources:** [aisuite/utils/tools.py:117-134](), [aisuite/utils/tools.py:141-168]()

---

## Sub-pages

For detailed guides on specific aspects of tool calling, refer to the following:

- **[Tool Calling Overview](#6.1)**: Conceptual guide to manual vs automatic modes and the `max_turns` execution loop.
- **[Python Functions as Tools](#6.2)**: Detailed requirements for docstrings, type annotations, and Pydantic integration.
- **[Automatic Multi-Turn Execution](#6.3)**: Deep dive into the tool runner loop and `intermediate_messages` management.
- **[Manual Tool Handling](#6.4)**: Guide for developers implementing custom tool execution logic.

---

