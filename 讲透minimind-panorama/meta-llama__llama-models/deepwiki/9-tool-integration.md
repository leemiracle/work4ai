<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 9 Tool Integration · fetched 2026-11-26 -->

# Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [models/llama3/tests/api/test_tool_utils.py](models/llama3/tests/api/test_tool_utils.py)
- [models/llama4/tests/__init__.py](models/llama4/tests/__init__.py)
- [models/llama4/tests/api/__init__.py](models/llama4/tests/api/__init__.py)
- [models/llama4/tests/api/test_chat_format.py](models/llama4/tests/api/test_chat_format.py)

</details>



This document covers the tool calling capabilities in the llama-models repository, including function parsing, tool call extraction, and integration with external tools. The system supports both built-in tools (like web search and code execution) and custom user-defined functions.

For information about the core data types used in tool calls, see [Core Data Types and Interfaces](#2). For prompt formatting that includes tool calls, see [Prompt Formats](#8).

## Architecture Overview

The tool integration system operates through a multi-layer architecture that processes natural language requests, extracts structured function calls, and manages tool execution.

```mermaid
graph TB
    subgraph "Input Processing"
        NL["Natural Language<br/>Tool Request"]
        CONTENT["Assistant Message<br/>Content"]
    end
    
    subgraph "Tool Extraction Layer"
        TOOLUTILS["ToolUtils"]
        CUSTOM_EXTRACT["maybe_extract_custom_tool_call()"]
        BUILTIN_EXTRACT["maybe_extract_builtin_tool_call()"]
    end
    
    subgraph "Parsing & Validation"
        PYTHON_LIST["is_valid_python_list()"]
        PARSE_LIST["parse_python_list_for_function_calls()"]
        JSON_PARSE["JSON Parsing"]
    end
    
    subgraph "Tool Call Generation"
        TOOLCALL["ToolCall Object"]
        CALL_ID["call_id"]
        TOOL_NAME["tool_name"]
        ARGUMENTS["arguments"]
        ARGS_JSON["arguments_json"]
    end
    
    subgraph "Tool Types"
        BUILTIN["BuiltinTool<br/>brave_search<br/>code_interpreter<br/>wolfram_alpha"]
        CUSTOM["Custom Functions<br/>User-defined"]
    end
    
    NL --> CONTENT
    CONTENT --> TOOLUTILS
    TOOLUTILS --> CUSTOM_EXTRACT
    TOOLUTILS --> BUILTIN_EXTRACT
    
    CUSTOM_EXTRACT --> PYTHON_LIST
    PYTHON_LIST --> PARSE_LIST
    BUILTIN_EXTRACT --> JSON_PARSE
    
    PARSE_LIST --> TOOLCALL
    JSON_PARSE --> TOOLCALL
    
    TOOLCALL --> CALL_ID
    TOOLCALL --> TOOL_NAME
    TOOLCALL --> ARGUMENTS
    TOOLCALL --> ARGS_JSON
    
    CUSTOM_EXTRACT --> CUSTOM
    BUILTIN_EXTRACT --> BUILTIN
```

Sources: [models/llama4/tests/api/test_chat_format.py:1-192](), [models/llama3/tests/api/test_tool_utils.py:1-131]()

## Tool Types

The system supports two categories of tools, each with distinct parsing and invocation mechanisms.

### Built-in Tools

Built-in tools are predefined system capabilities implemented as `BuiltinTool` enum values:

| Tool | Purpose | Argument Structure |
|------|---------|-------------------|
| `brave_search` | Web search functionality | `{"query": "search_text"}` |
| `code_interpreter` | Python code execution | `{"query": "python_code"}` |
| `wolfram_alpha` | Mathematical computations | `{"query": "math_expression"}` |

Built-in tools are extracted using natural language processing and converted to structured arguments automatically.

Sources: [models/llama4/tests/api/test_chat_format.py:83-84](), [models/llama4/tests/api/test_chat_format.py:120-121]()

### Custom Tools

Custom tools are user-defined functions specified in Python list format with keyword arguments:

```
[function_name(param1="value1", param2=42, param3=True)]
```

Custom tools must follow strict formatting rules:
- Functions must be enclosed in square brackets
- Only keyword arguments are allowed (no positional arguments)
- Arguments support strings, numbers, booleans, lists, and dictionaries

Sources: [models/llama3/tests/api/test_tool_utils.py:26-75]()

## Tool Call Data Structure

The `ToolCall` object represents a structured function invocation with the following components:

```mermaid
graph LR
    subgraph "ToolCall Object"
        CALLID["call_id<br/>Unique identifier"]
        TOOLNAME["tool_name<br/>Function/builtin name"]
        ARGS["arguments<br/>Dict of parameters"]
        ARGSJSON["arguments_json<br/>JSON string representation"]
    end
    
    subgraph "Data Flow"
        EXTRACTION["Tool Extraction"]
        VALIDATION["Argument Validation"]
        JSON_CONVERSION["JSON Serialization"]
    end
    
    EXTRACTION --> CALLID
    EXTRACTION --> TOOLNAME
    VALIDATION --> ARGS
    JSON_CONVERSION --> ARGSJSON
    
    ARGS --> ARGSJSON
```

The `arguments_json` field provides a JSON string representation that matches the `arguments` dictionary, ensuring consistency between different serialization formats.

Sources: [models/llama4/tests/api/test_chat_format.py:42-55](), [models/llama4/tests/api/test_chat_format.py:131-164]()

## Function Parsing and Validation

The `ToolUtils` class provides the core parsing functionality through several key methods:

### Python List Validation

The `is_valid_python_list()` function validates that custom tool calls follow the required format:

```mermaid
graph TB
    subgraph "Validation Pipeline"
        INPUT["Input String"]
        SYNTAX_CHECK["Syntax Validation"]
        BRACKET_CHECK["Bracket Structure"]
        FUNCTION_CHECK["Function Call Format"]
        KEYWORD_CHECK["Keyword Arguments Only"]
        RESULT["Validation Result"]
    end
    
    INPUT --> SYNTAX_CHECK
    SYNTAX_CHECK --> BRACKET_CHECK
    BRACKET_CHECK --> FUNCTION_CHECK
    FUNCTION_CHECK --> KEYWORD_CHECK
    KEYWORD_CHECK --> RESULT
    
    subgraph "Valid Examples"
        VALID1["[func(a=\"value\")]"]
        VALID2["[func(num=42, bool=True)]"]
        VALID3["[func(data={\"key\": \"value\"})]"]
    end
    
    subgraph "Invalid Examples"
        INVALID1["func(a=\"value\")"]
        INVALID2["[func(\"positional\")]"]
        INVALID3["[]"]
    end
```

Sources: [models/llama3/tests/api/test_tool_utils.py:25-75]()

### Function Call Parsing

The `parse_python_list_for_function_calls()` function extracts structured function calls from validated Python list strings:

- Parses function names and keyword arguments
- Supports complex data types including nested dictionaries and lists
- Returns tuples of `(function_name, arguments_dict)`

Sources: [models/llama3/tests/api/test_tool_utils.py:77-131]()

## Chat Format Integration

The `ChatFormat` class integrates tool extraction with message processing through the `decode_assistant_message_from_content()` method:

```mermaid
graph TB
    subgraph "Message Processing"
        CONTENT["Assistant Content"]
        DECODE["decode_assistant_message_from_content()"]
        STOPREASON["StopReason"]
    end
    
    subgraph "Tool Extraction Flow"
        TRY_CUSTOM["Try Custom Extraction"]
        TRY_BUILTIN["Try Builtin Extraction"]
        CREATE_TOOLCALL["Create ToolCall Objects"]
    end
    
    subgraph "Output Generation"
        MESSAGE["Assistant Message"]
        TOOLCALLS["tool_calls[]"]
        CONTENT_OUT["content"]
    end
    
    CONTENT --> DECODE
    STOPREASON --> DECODE
    DECODE --> TRY_CUSTOM
    TRY_CUSTOM --> TRY_BUILTIN
    TRY_BUILTIN --> CREATE_TOOLCALL
    CREATE_TOOLCALL --> MESSAGE
    MESSAGE --> TOOLCALLS
    MESSAGE --> CONTENT_OUT
```

The extraction follows a priority order: custom tools are attempted first, followed by built-in tools. If no tools are detected, the content is returned as plain text.

Sources: [models/llama4/tests/api/test_chat_format.py:26-52](), [models/llama4/tests/api/test_chat_format.py:166-187]()

## Usage Examples

### Custom Tool Call

```
Input: [get_weather(location="San Francisco", units="metric")]
Output: ToolCall {
  call_id: "generated_id",
  tool_name: "get_weather",
  arguments: {"location": "San Francisco", "units": "metric"},
  arguments_json: "{\"location\": \"San Francisco\", \"units\": \"metric\"}"
}
```

### Built-in Tool Call

```
Input: "search for weather in San Francisco"
Output: ToolCall {
  call_id: "generated_id", 
  tool_name: BuiltinTool.brave_search,
  arguments: {"query": "weather in San Francisco"},
  arguments_json: "{\"query\": \"weather in San Francisco\"}"
}
```

### Complex Arguments

```
Input: [process_data(name="sample", values=[1,2,3], config={"enabled": true})]
Output: ToolCall {
  call_id: "generated_id",
  tool_name: "process_data", 
  arguments: {"name": "sample", "values": [1,2,3], "config": {"enabled": True}},
  arguments_json: "{\"name\": \"sample\", \"values\": [1, 2, 3], \"config\": {\"enabled\": true}}"
}
```

Sources: [models/llama4/tests/api/test_chat_format.py:26-165](), [models/llama3/tests/api/test_tool_utils.py:77-130]()

## Error Handling

The system gracefully handles various error conditions:

- **Invalid syntax**: Returns `None` from extraction methods
- **Positional arguments**: Rejected during validation
- **Empty lists**: Considered invalid
- **No tools detected**: Content returned as plain text without tool calls

This robust error handling ensures that malformed tool calls don't break the message processing pipeline.

Sources: [models/llama3/tests/api/test_tool_utils.py:36-58](), [models/llama4/tests/api/test_chat_format.py:166-187]()

---

