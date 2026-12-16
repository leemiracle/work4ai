<!-- source: DeepWiki mcp.deepwiki.com · repo guidance-ai/guidance · page 6 Tools and Function Calling · fetched 2026-11-19 -->

# Tools and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/library/__init__.py](guidance/library/__init__.py)
- [guidance/library/_gen.py](guidance/library/_gen.py)

</details>



This document covers the tools and function calling capabilities in guidance, which enable language models to interact with external functions and APIs during generation. This system allows models to dynamically call Python functions based on structured patterns, enabling complex workflows that combine text generation with programmatic actions.

For information about general text generation functions, see [Core Functions](#4). For structured output without function calling, see [JSON and Structured Output](#5).

## Overview

The guidance library provides a sophisticated tool calling system that integrates seamlessly with the constrained generation engine. Tools are defined as callable functions that can be invoked by the language model during generation, with automatic parsing of function call syntax and execution of the corresponding Python code.

The tool calling system operates through two main components:
- **Tool Definition**: Functions wrapped in the `Tool` class that define callable operations
- **Tool Integration**: Integration with the `gen()` function that enables models to choose between continuing generation or calling tools

```mermaid
graph TB
    subgraph "Tool Calling Architecture"
        A["gen() with tools parameter"]
        B["Tool objects"]
        C["call_grammar"]
        D["tool_call() method"]
        E["Model generation"]
        F["Tool execution"]
        G["Result integration"]
    end
    
    A --> B
    B --> C
    B --> D
    E --> C
    C --> F
    D --> F
    F --> G
    G --> E
```

Sources: [guidance/library/_gen.py:10-88](), [guidance/library/__init__.py:2](), [guidance/library/__init__.py:24]()

## Tool Definition and Usage

Tools in guidance can be created from regular Python functions or explicitly defined using the `Tool` class. The system automatically converts Python functions to `Tool` objects when passed to the `gen()` function.

### Basic Tool Usage

```python
def my_function(param1, param2):
    """A tool that performs some operation."""
    return f"Result: {param1} + {param2}"

# Tools can be used with gen()
lm += gen("result", tools=[my_function], max_tokens=100)
```

### Tool Object Structure

Each `Tool` object contains several key components:

| Component | Purpose |
|-----------|---------|
| `call_grammar` | Grammar that defines how the model should format function calls |
| `tool_call()` | Method that executes the actual function |
| `name` | Identifier for the tool |
| `forced_prefix()` | Method to get unambiguous call prefix |

```mermaid
graph LR
    subgraph "Tool Object Components"
        A["Tool"]
        B["call_grammar"]
        C["tool_call()"]
        D["name"]
        E["forced_prefix()"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
```

Sources: [guidance/library/_gen.py:118](), [guidance/library/_gen.py:126](), [guidance/library/_gen.py:149]()

## Integration with gen() Function

The `gen()` function provides native support for tools through several parameters:

### Tool Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `tools` | `Tool` or `list` or `None` | List of Tool objects or Python functions |
| `hide_tool_call` | `bool` | Controls visibility of tool call text in model context |
| `max_tokens` | `int` | Required when using tools |

### Constraints and Requirements

When using tools with `gen()`, several constraints apply:

- `max_tokens` must be specified (required for tool usage)
- `regex` cannot be used simultaneously with `tools`
- Tool call prefixes must be at least 4 characters for disambiguation

```mermaid
graph TD
    subgraph "Tool Usage Constraints"
        A["gen() with tools"]
        B["max_tokens required"]
        C["regex forbidden"]
        D["prefix >= 4 chars"]
        E["Tool objects created"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
```

Sources: [guidance/library/_gen.py:89-92](), [guidance/library/_gen.py:127-130]()

## Tool Calling Execution Flow

The tool calling system implements a sophisticated execution loop that alternates between model generation and tool execution:

### Execution Algorithm

1. **Option Generation**: Creates selection options including regular generation and tool call prefixes
2. **Model Selection**: Model chooses between continuing generation or calling a tool
3. **Tool Detection**: System detects which tool (if any) was called
4. **Tool Execution**: Executes the called tool and integrates results
5. **Loop Continuation**: Process repeats until max_tokens reached or generation complete

```mermaid
flowchart TD
    A["Start gen() with tools"] --> B["Create selection options"]
    B --> C["Regular generation option"]
    B --> D["Tool call prefix options"]
    C --> E["Model selects option"]
    D --> E
    E --> F{"Tool called?"}
    F -->|Yes| G["Execute tool"]
    F -->|No| H["Continue generation"]
    G --> I["Integrate tool result"]
    I --> J{"Max tokens reached?"}
    H --> J
    J -->|No| E
    J -->|Yes| K["End generation"]
```

Sources: [guidance/library/_gen.py:119-159]()

### Tool Call Detection

The system uses a prefix-based detection mechanism to identify tool calls:

```python
# From the gen() function tool handling logic
for i, tool in enumerate(tools):
    tool_call_prefix = tool.call_grammar.forced_prefix()
    if len(tool_call_prefix) < 4:
        raise ValueError(f"Could not infer unambiguous tool call prefix for tool {tool.name}")
    options.append(
        grammar_gen(regex=regex, stop=tool_call_prefix, temperature=temperature, max_tokens=max_tokens, name=f"tool{i}")
    )
```

Sources: [guidance/library/_gen.py:125-133]()

## Advanced Features

### Hidden Tool Calls

The `hide_tool_call` parameter allows control over whether tool call text appears in the model's context:

```python
# Tool call text hidden from model context
lm += gen("result", tools=[my_tool], hide_tool_call=True, max_tokens=100)
```

When `hide_tool_call=True`, the system uses temporary model states to execute tools without permanently adding the call syntax to the model's context.

```mermaid
graph LR
    subgraph "Hidden Tool Call Flow"
        A["Model generates prefix"]
        B["Temporary model state"]
        C["Tool execution"]
        D["Result integration"]
        E["Original context preserved"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [guidance/library/_gen.py:146-150]()

### Direct Tool Calling

The `call_tool()` function provides direct tool invocation without the generation loop:

```python
@guidance
def call_tool(lm, tool):
    lm += tool.call_grammar
    lm += tool.tool_call()
    return lm
```

This function bypasses the selection mechanism and directly executes a specific tool.

Sources: [guidance/library/_gen.py:174-178]()

### Tool State Management

The system manages tool state through variable removal and context blocks:

- Tool detection variables (e.g., `tool0`, `tool1`) are removed after processing
- Tool calls can be wrapped in context blocks for organization
- Results are integrated back into the main generation flow

Sources: [guidance/library/_gen.py:144-153]()

---

