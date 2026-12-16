<!-- source: DeepWiki mcp.deepwiki.com · repo buzzer-re/Rikugan · page 6 Tool System · fetched 2026-11-16 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.python-version](.python-version)
- [AGENTS.md](AGENTS.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [ci-local.sh](ci-local.sh)
- [pyproject.toml](pyproject.toml)
- [rikugan/core/logging.py](rikugan/core/logging.py)
- [rikugan/core/thread_safety.py](rikugan/core/thread_safety.py)
- [rikugan/tools/registry.py](rikugan/tools/registry.py)

</details>



The tool system provides the LLM agent with 60+ functions to interact with binaries in IDA Pro and Binary Ninja. This page covers the `@tool` decorator, `ToolRegistry` architecture, execution mechanics, caching, and how tools are organized across hosts.

For information about the agent loop that orchestrates tool execution, see [Agent Loop](#3.1). For MCP external tool server integration, see [MCP Integration](#6.4). For creating custom tools, see [Creating Custom Tools](#6.5).

---

## Architecture Overview

The tool system uses a decorator-based registration pattern with centralized dispatch through `ToolRegistry`. Tools are defined with the `@tool` decorator, automatically registered into host-specific registries, and executed with timeout and caching support.

### Tool Execution Pipeline

```mermaid
graph TB
    Agent["AgentLoop"]
    LLM["LLMProvider<br/>(streaming)"]
    Registry["ToolRegistry"]
    Cache["ToolResultCache"]
    Executor["ThreadPoolExecutor<br/>(timeout wrapper)"]
    
    subgraph "Tool Definition"
        Decorator["@tool decorator"]
        Handler["Handler function"]
        ToolDef["ToolDefinition<br/>(schema + metadata)"]
    end
    
    subgraph "Execution Path"
        Coerce["_coerce_arguments<br/>(type casting)"]
        CacheCheck["Cache lookup<br/>(read-only tools)"]
        Timeout["future.result(timeout)"]
        Wrapper["dispatch_wrapper<br/>(@idasync for IDA)"]
        Result["Result string"]
    end
    
    Decorator -->|generates| ToolDef
    Handler -->|attached to| ToolDef
    ToolDef -->|register()| Registry
    
    Agent -->|stream| LLM
    LLM -->|tool_call chunk| Agent
    Agent -->|execute(name, args)| Registry
    Registry -->|get cached?| Cache
    Cache -->|miss| Coerce
    Coerce -->|validated args| Executor
    Executor -->|spawn with timeout| Wrapper
    Wrapper -->|calls| Handler
    Handler -->|returns| Result
    Result -->|store if read-only| Cache
    Result -->|return| Agent
```

Sources: [rikugan/tools/base.py:1-100](), [rikugan/tools/registry.py:24-199](), [AGENTS.md:229-273]()

---

## Tool Definition with @tool Decorator

Tools are defined using the `@tool` decorator from `rikugan.tools.base`. The decorator generates a `ToolDefinition` object with JSON schema automatically derived from the function signature.

### ToolDefinition Structure

```mermaid
classDiagram
    class ToolDefinition {
        +str name
        +str description
        +list~ToolParameter~ parameters
        +Callable handler
        +str category
        +bool mutating
        +list~str~ requires
        +float timeout
        +to_provider_format() dict
    }
    
    class ToolParameter {
        +str name
        +str type
        +str description
        +bool required
        +Any default
    }
    
    ToolDefinition "1" --> "*" ToolParameter
```

The `@tool` decorator:
- Extracts parameter types from function annotations using `typing.Annotated`
- Generates JSON schema compatible with LLM function calling APIs
- Wraps the handler with `@idasync` for IDA Pro tools (main-thread marshalling)
- Attaches the definition as `func._tool_definition` for registration

### Decorator Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `category` | `str` | Logical grouping (e.g. `"navigation"`, `"decompiler"`, `"il"`) |
| `mutating` | `bool` | Marks tools that modify the database (triggers undo tracking) |
| `requires_decompiler` | `bool` | Marks tools needing Hex-Rays/decompiler availability |
| `timeout` | `float` | Per-tool execution timeout in seconds (overrides default 30s) |

### Example Tool Definition

```python
from typing import Annotated
from rikugan.tools.base import tool

@tool(category="navigation", mutating=False)
def jump_to(
    address: Annotated[str, "Target address (hex string, e.g. '0x401000')"],
) -> str:
    """Navigate to a specific address in the disassembly view."""
    ea = parse_addr(address)
    navigate_callback(ea)
    return f"Jumped to 0x{ea:x}"
```

This generates a `ToolDefinition` with:
- `name`: `"jump_to"`
- `description`: `"Navigate to a specific address..."`
- `parameters`: `[ToolParameter(name="address", type="string", description="Target address...")]`
- `category`: `"navigation"`
- `mutating`: `False`

Sources: [rikugan/tools/base.py:1-150](), [AGENTS.md:229-273]()

---

## ToolRegistry

`ToolRegistry` is the central dispatch system that stores all available tools, generates LLM-compatible schemas, and executes tool calls with timeout and caching.

### Registry Responsibilities

```mermaid
graph LR
    subgraph "Registration Phase"
        Module["Tool modules"]
        RegisterMod["register_module()"]
        RegisterFunc["register_function()"]
        Schema["JSON schema cache"]
    end
    
    subgraph "Execution Phase"
        Execute["execute(name, args)"]
        Coerce["_coerce_arguments()"]
        Available["_available() check"]
        CacheLookup["Cache get()"]
        Handler["Handler dispatch"]
        Timeout["Timeout wrapper"]
        CacheStore["Cache put()"]
    end
    
    Module -->|scan @tool funcs| RegisterMod
    RegisterMod -->|extract _tool_definition| RegisterFunc
    RegisterFunc -->|store in _tools dict| Schema
    
    Execute --> Available
    Available -->|check requires| Coerce
    Coerce -->|type casting| CacheLookup
    CacheLookup -->|miss| Handler
    Handler -->|ThreadPoolExecutor| Timeout
    Timeout -->|result string| CacheStore
```

### Registration

Tools are registered in three ways:

1. **Module registration** — `register_module(module)` scans for all `@tool`-decorated functions
2. **Function registration** — `register_function(func)` registers a single function
3. **Direct registration** — `register(ToolDefinition)` adds a pre-built definition

Host-specific registries use `create_default_registry()` factories that import and register all tool modules:

```python
# IDA registry: rikugan/ida/tools/registry.py
from rikugan.tools import navigation, functions, decompiler, ...

_TOOL_MODULES = (navigation, functions, decompiler, ...)

def create_default_registry():
    registry = ToolRegistry(dispatch_wrapper=idasync)
    for mod in _TOOL_MODULES:
        registry.register_module(mod)
    return registry
```

Sources: [rikugan/tools/registry.py:83-109](), [rikugan/ida/tools/registry.py:1-50](), [AGENTS.md:259-273]()

### JSON Schema Generation

The registry generates LLM-compatible tool schemas via `to_provider_format()`. This method:
- Iterates all registered tools
- Filters out tools whose requirements are not met (via `_available()`)
- Converts each `ToolDefinition` to provider format (Anthropic/OpenAI function calling schema)
- Caches the result until new tools are registered or capabilities change

Schema cache invalidation occurs on:
- `register()` — new tool added
- `unregister_by_prefix()` — tools removed
- `set_capabilities()` — host capabilities updated (e.g. Hex-Rays detected)

Sources: [rikugan/tools/registry.py:111-135]()

### Execution with Timeout

Tool execution follows this pipeline:

```mermaid
sequenceDiagram
    participant Agent as AgentLoop
    participant Registry as ToolRegistry
    participant Coerce as _coerce_arguments
    participant Cache as ToolResultCache
    participant Executor as ThreadPoolExecutor
    participant Wrapper as dispatch_wrapper
    participant Handler as Tool Handler
    
    Agent->>Registry: execute(name, args)
    Registry->>Registry: get(name)
    alt Tool not found
        Registry-->>Agent: ToolNotFoundError
    end
    
    Registry->>Registry: _available(defn)
    alt Requirements not met
        Registry-->>Agent: ToolError (missing capabilities)
    end
    
    Registry->>Coerce: _coerce_arguments(defn, args)
    Coerce-->>Registry: Coerced args
    
    Registry->>Cache: get(name, args)
    alt Cache hit
        Cache-->>Registry: Cached result
        Registry-->>Agent: Result string
    end
    
    Registry->>Executor: submit(handler, **args)
    Executor->>Wrapper: Apply dispatch_wrapper
    Wrapper->>Handler: Execute on correct thread
    
    alt Timeout exceeded
        Executor-->>Registry: FuturesTimeoutError
        Registry-->>Agent: ToolError (timeout)
    end
    
    Handler-->>Executor: Raw result
    Executor-->>Registry: Result value
    Registry->>Registry: _format_result()
    Registry->>Cache: put(name, args, result)
    Registry-->>Agent: Result string
```

**Timeout Handling**: [rikugan/tools/registry.py:157-171]()
- Default timeout: 30 seconds (`_DEFAULT_TOOL_TIMEOUT`)
- Per-tool override: `ToolDefinition.timeout`
- Execution uses `ThreadPoolExecutor.submit()` with `future.result(timeout=...)`
- Timeout raises `ToolError` and cancels the future

**Dispatch Wrapper**: [rikugan/tools/registry.py:159-161]()
- IDA registry passes `dispatch_wrapper=idasync`
- Binary Ninja registry passes `None` (thread-safe API)
- Standalone/test registries pass `None`

Sources: [rikugan/tools/registry.py:137-188]()

### Result Caching

`ToolResultCache` (in `rikugan/tools/cache.py`) caches results for read-only tools based on `(tool_name, arguments)` tuple.

**Caching Rules**:
- **Read-only tools** (mutating=False): results cached on first execution
- **Mutating tools** (mutating=True): never cached; execution invalidates entire cache
- Cache key: `(tool_name, frozenset(arguments.items()))`

**Cache Invalidation**:
- Any mutating tool execution calls `cache.invalidate()`
- This prevents stale results after database modifications

Example: `get_function_at(0x401000)` is cached; `rename_function(0x401000, "main")` invalidates all cached results.

Sources: [rikugan/tools/registry.py:152-188](), [rikugan/tools/cache.py:1-50]()

### Argument Coercion

LLMs sometimes send mistyped arguments (e.g. `"30"` instead of `30` for an integer parameter). `_coerce_arguments()` walks the parameter schema and casts values to declared types:

| Declared Type | Coercion Examples |
|---------------|-------------------|
| `integer` | `"30"` → `30`, `"30.0"` → `30`, `"0x1e"` → `30`, `True` → `1` |
| `number` | `"3.14"` → `3.14`, `"30"` → `30.0` |
| `boolean` | `1` → `True`, `"true"` → `True`, `"yes"` → `True` |
| `string` | `123` → `"123"` |

Coercion failures are logged but do not raise errors — the handler's type validation will catch invalid inputs and return error messages for the LLM to self-correct.

Sources: [rikugan/tools/registry.py:42-81]()

---

## Tool Categories and Modules

Tools are organized into logical categories based on functionality. Each category corresponds to one or more Python modules.

### IDA Pro Tool Modules

| Module | Category | Tools | Description |
|--------|----------|-------|-------------|
| `rikugan/tools/navigation.py` | `navigation` | `jump_to`, `get_current_address`, `set_current_address` | Navigate the disassembly view |
| `rikugan/tools/functions.py` | `functions` | `list_functions`, `get_function_at`, `search_functions`, `get_function_info` | Function enumeration and search |
| `rikugan/tools/strings.py` | `strings` | `list_strings`, `search_strings`, `get_string_at` | String extraction and search |
| `rikugan/tools/database.py` | `database` | `get_binary_info`, `list_segments`, `list_imports`, `list_exports`, `get_bytes` | Binary metadata and memory access |
| `rikugan/tools/disassembly.py` | `disassembly` | `disassemble_range`, `disassemble_function` | Disassembly generation |
| `rikugan/tools/decompiler.py` | `decompiler` | `decompile_function`, `get_local_variables`, `get_function_type` | Hex-Rays decompiler access |
| `rikugan/tools/xrefs.py` | `xrefs` | `get_code_refs_to`, `get_code_refs_from`, `get_data_refs_to`, `get_data_refs_from` | Cross-reference analysis |
| `rikugan/tools/annotations.py` | `annotations` | `rename_function`, `set_function_comment`, `set_type`, `rename_local_variable` | Database annotations |
| `rikugan/tools/types_tools.py` | `types` | `create_struct`, `add_struct_member`, `create_enum`, `add_enum_member`, `parse_type` | Type system manipulation |
| `rikugan/tools/microcode.py` | `microcode` | `get_microcode`, `optimize_microcode`, `list_microcode_blocks` | Hex-Rays microcode analysis |
| `rikugan/tools/scripting.py` | `scripting` | `execute_python` | Execute arbitrary Python code |

Sources: [AGENTS.md:64-79](), [rikugan/tools/*]()

### Binary Ninja Tool Modules

| Module | Category | Tools | Description |
|--------|----------|-------|-------------|
| `rikugan/binja/tools/navigation.py` | `navigation` | `jump_to`, `get_current_address`, `navigate_to_function` | Navigate the UI |
| `rikugan/binja/tools/functions.py` | `functions` | `list_functions`, `get_function_at`, `search_functions`, `get_function_info` | Function enumeration |
| `rikugan/binja/tools/strings.py` | `strings` | `list_strings`, `search_strings`, `get_string_at` | String analysis |
| `rikugan/binja/tools/database.py` | `database` | `get_binary_info`, `list_segments`, `list_imports`, `list_symbols`, `read_bytes` | Binary metadata |
| `rikugan/binja/tools/disassembly.py` | `disassembly` | `disassemble_range`, `get_disassembly_text` | Disassembly generation |
| `rikugan/binja/tools/decompiler.py` | `decompiler` | `decompile_function`, `get_hlil`, `get_mlil`, `get_llil` | HLIL/MLIL/LLIL access |
| `rikugan/binja/tools/xrefs.py` | `xrefs` | `get_code_refs`, `get_data_refs`, `get_callers`, `get_callees` | Cross-references |
| `rikugan/binja/tools/annotations.py` | `annotations` | `rename_function`, `set_comment`, `set_function_type`, `rename_variable` | Annotations |
| `rikugan/binja/tools/types_tools.py` | `types` | `create_structure`, `add_structure_member`, `create_enum`, `parse_type_string` | Type definitions |
| `rikugan/binja/tools/il.py` | `il` | `get_il`, `get_il_block`, `nop_instructions`, `redecompile_function` | IL core operations |
| `rikugan/binja/tools/il_analysis.py` | `il_analysis` | `get_cfg`, `track_variable_ssa`, `get_dominance_tree` | IL analysis |
| `rikugan/binja/tools/il_transform.py` | `il_transform` | `il_replace_expr`, `il_set_condition`, `il_nop_expr`, `patch_branch` | IL transformations |
| `rikugan/binja/tools/scripting.py` | `scripting` | `execute_python` | Code execution |

Sources: [AGENTS.md:42-62](), [rikugan/binja/tools/*]()

### Common Tool Patterns

**Navigation Tools**: Return navigation success/failure as strings
```
"Jumped to 0x401000"
"Error: Address 0xdeadbeef is not in any segment"
```

**Getter Tools**: Return structured data (dicts/lists) for complex results, formatted strings for simple results
- Used by `capture_pre_state` — must return raw data for undo
- `get_function_info(0x401000)` returns dict with name, start, end, size
- `get_function_at(0x401000)` returns string function name or "No function at 0x401000"

**Mutating Tools**: Return operation result as string, trigger mutation tracking
```
"Renamed function at 0x401000 to 'main'"
"Set type of variable 'v1' to 'int'"
```

Sources: [AGENTS.md:431-437]()

---

## Host-Specific Tool Registration

Each host (IDA Pro, Binary Ninja) has its own registry factory that imports the appropriate tool modules.

### Multi-Host Tool Architecture

```mermaid
graph TB
    subgraph "Shared Infrastructure"
        ToolBase["@tool decorator<br/>(rikugan/tools/base.py)"]
        RegistryBase["ToolRegistry<br/>(rikugan/tools/registry.py)"]
        CacheBase["ToolResultCache<br/>(rikugan/tools/cache.py)"]
    end
    
    subgraph "IDA Pro Host"
        IDARegistry["create_default_registry()<br/>(ida/tools/registry.py)"]
        IDATools["IDA Tool Modules<br/>(rikugan/tools/*)"]
        IDASync["dispatch_wrapper=idasync"]
    end
    
    subgraph "Binary Ninja Host"
        BNRegistry["create_default_registry()<br/>(binja/tools/registry.py)"]
        BNTools["BN Tool Modules<br/>(rikugan/binja/tools/*)"]
        BNDirect["dispatch_wrapper=None"]
    end
    
    subgraph "MCP Integration"
        MCPBridge["register_mcp_tools()<br/>(mcp/bridge.py)"]
        MCPClient["MCPClient<br/>(mcp/client.py)"]
        MCPTools["External MCP Servers<br/>(stdio protocol)"]
    end
    
    ToolBase --> IDATools
    ToolBase --> BNTools
    
    IDATools -->|register_module()| IDARegistry
    BNTools -->|register_module()| BNRegistry
    
    IDARegistry -->|inherits| RegistryBase
    BNRegistry -->|inherits| RegistryBase
    
    IDARegistry --> IDASync
    BNRegistry --> BNDirect
    
    MCPClient --> MCPTools
    MCPBridge -->|register() into| IDARegistry
    MCPBridge -->|register() into| BNRegistry
    
    RegistryBase --> CacheBase
```

### IDA Registry Creation

[rikugan/ida/tools/registry.py:1-50]()
```python
from rikugan.tools.registry import ToolRegistry
from rikugan.core.thread_safety import idasync
from rikugan.tools import (
    navigation, functions, strings, database,
    disassembly, decompiler, xrefs, annotations,
    types_tools, microcode, scripting
)

_TOOL_MODULES = (
    navigation, functions, strings, database,
    disassembly, decompiler, xrefs, annotations,
    types_tools, microcode, scripting
)

def create_default_registry():
    registry = ToolRegistry(dispatch_wrapper=idasync)
    for module in _TOOL_MODULES:
        registry.register_module(module)
    return registry
```

**Key Points**:
- `dispatch_wrapper=idasync` ensures all tool handlers run on IDA's main thread
- Tools in `rikugan/tools/` are shared with standalone mode
- Registry factory pattern allows conditional imports

### Binary Ninja Registry Creation

[rikugan/binja/tools/registry.py:1-50]()
```python
from rikugan.tools.registry import ToolRegistry
from rikugan.binja.tools import (
    navigation, functions, strings, database,
    disassembly, decompiler, xrefs, annotations,
    types_tools, il, il_analysis, il_transform, scripting
)

_TOOL_MODULES = (
    navigation, functions, strings, database,
    disassembly, decompiler, xrefs, annotations,
    types_tools, il, il_analysis, il_transform, scripting
)

def create_default_registry():
    registry = ToolRegistry(dispatch_wrapper=None)
    for module in _TOOL_MODULES:
        registry.register_module(module)
    return registry
```

**Key Points**:
- `dispatch_wrapper=None` — Binary Ninja API is thread-safe
- Tools in `rikugan/binja/tools/` are BN-specific
- IL transformation tools unique to Binary Ninja

Sources: [rikugan/ida/tools/registry.py:1-50](), [rikugan/binja/tools/registry.py:1-50](), [AGENTS.md:259-273]()

---

## Capability-Based Tool Filtering

The registry filters tools based on host capabilities. Tools can declare requirements via `requires` parameter:

```python
@tool(category="decompiler", requires_decompiler=True)
def get_microcode(address: str) -> str:
    """Get Hex-Rays microcode for a function."""
    ...
```

This sets `ToolDefinition.requires = ["decompiler"]`.

The registry tracks capabilities via `set_capabilities(dict)`:
```python
registry.set_capabilities({
    "decompiler": hexrays_available,
    "microcode": microcode_available,
})
```

During schema generation, `_available(defn)` checks that all required capabilities are present. Tools with unmet requirements are excluded from the LLM's tool list.

If a tool is called despite being unavailable, `execute()` raises `ToolError` with a message listing missing capabilities.

Sources: [rikugan/tools/registry.py:111-148]()

---

## Thread Safety and Dispatch Wrappers

IDA Pro requires all API calls on the main thread. The registry's `dispatch_wrapper` parameter applies a wrapper to every tool handler at execution time.

### IDA Dispatch Flow

```mermaid
sequenceDiagram
    participant BG as Background Thread<br/>(AgentLoop)
    participant Registry as ToolRegistry
    participant IDASync as @idasync wrapper
    participant Queue as IDA execute_sync
    participant Main as Main Thread<br/>(Qt event loop)
    participant Handler as Tool Handler<br/>(ida_* API calls)
    
    BG->>Registry: execute("decompile_function", {...})
    Registry->>Registry: Apply dispatch_wrapper<br/>(idasync)
    Registry->>IDASync: Call wrapped handler
    IDASync->>IDASync: Check current thread
    
    alt Already on main thread
        IDASync->>Handler: Direct call
        Handler-->>IDASync: Result
    else Background thread
        IDASync->>Queue: ida_kernwin.execute_sync(_thunk, MFF_WRITE)
        Queue->>Main: Schedule _thunk
        Main->>Handler: Execute on main thread
        Handler-->>Main: Result
        Main-->>Queue: Return from _thunk
        Queue-->>IDASync: Result
    end
    
    IDASync-->>Registry: Result
    Registry-->>BG: Formatted result string
```

**Thread Detection**: [rikugan/core/thread_safety.py:50-87]()
- `threading.current_thread() is threading.main_thread()` detects main thread
- Main thread calls execute directly (no marshalling overhead)
- Background thread calls use `ida_kernwin.execute_sync()` with `MFF_WRITE` flag

**Binary Ninja**: No dispatch wrapper needed — API is thread-safe, tools execute directly.

Sources: [rikugan/tools/registry.py:35-40,159-161](), [rikugan/core/thread_safety.py:50-122]()

---

## Tool Execution Flow Summary

Complete flow from LLM tool call to result:

```mermaid
flowchart TD
    Start["LLM emits tool_call chunk"]
    Parse["Agent parses tool name + args"]
    Execute["Registry.execute(name, args)"]
    
    Lookup["Look up ToolDefinition"]
    NotFound{"Tool exists?"}
    Available{"Requirements met?"}
    
    Coerce["Coerce argument types"]
    CacheLookup["Check ToolResultCache"]
    CacheHit{"Cache hit?"}
    
    Submit["ThreadPoolExecutor.submit()"]
    Wrapper["Apply dispatch_wrapper"]
    Timeout["future.result(timeout)"]
    TimedOut{"Timeout?"}
    
    Handler["Execute tool handler"]
    Error{"Exception?"}
    
    Format["Format result to string"]
    Truncate["Truncate if > 50K chars"]
    Store["Cache if read-only"]
    Invalidate["Invalidate cache if mutating"]
    
    Result["Return result string"]
    ToolError["Raise ToolError"]
    
    Start --> Parse
    Parse --> Execute
    Execute --> Lookup
    Lookup --> NotFound
    NotFound -->|No| ToolError
    NotFound -->|Yes| Available
    Available -->|No| ToolError
    Available -->|Yes| Coerce
    
    Coerce --> CacheLookup
    CacheLookup --> CacheHit
    CacheHit -->|Yes| Result
    CacheHit -->|No| Submit
    
    Submit --> Wrapper
    Wrapper --> Timeout
    Timeout --> TimedOut
    TimedOut -->|Yes| ToolError
    TimedOut -->|No| Handler
    
    Handler --> Error
    Error -->|Yes| ToolError
    Error -->|No| Format
    
    Format --> Truncate
    Truncate --> Store
    Store --> Invalidate
    Invalidate --> Result
```

Sources: [rikugan/tools/registry.py:137-188](), [rikugan/agent/loop.py:400-500]()

---

## Result Formatting and Truncation

Tool handlers return various types: `str`, `dict`, `list`, `None`, or primitive types. `_format_result()` normalizes these to strings:

| Return Type | Formatting |
|-------------|------------|
| `None` | `"OK"` |
| `str` | Pass through unchanged |
| `dict`, `list` | `json.dumps(result, indent=2, default=str)` |
| Other | `str(result)` |

Results longer than `TOOL_RESULT_TRUNCATE_LEN` (50,000 characters) are truncated with `"... (truncated)"` appended.

This prevents token exhaustion from large tool outputs (e.g. `list_functions()` in a binary with 10K functions).

Sources: [rikugan/tools/registry.py:179-182,190-198](), [rikugan/constants.py:1-50]()

---

## Integration with Agent Loop

The agent loop (`AgentLoop.run()`) consumes tool execution via the registry:

1. LLM stream yields `TOOL_CALL_START` event with tool name and arguments
2. Agent calls `registry.execute(name, arguments)`
3. Result or exception is captured
4. Result wrapped in a `ToolResult` message and appended to conversation
5. LLM receives tool result in next turn and continues reasoning

**Pseudo-Tools**: Some "tools" like `save_memory`, `spawn_subagent`, `phase_transition` are handled inline by the agent loop and never reach the registry. These are filtered out before `execute()` is called.

**Mutation Tracking**: Mutating tools trigger `capture_pre_state()` before execution and `build_reverse_record()` after, creating a `MutationRecord` for undo support.

Sources: [rikugan/agent/loop.py:400-500](), [AGENTS.md:140-177]()

---

## Error Handling

Tool execution raises specific exception types from `rikugan.core.errors`:

| Exception | Raised When | Handled By |
|-----------|-------------|------------|
| `ToolNotFoundError` | Tool name not in registry | Agent loop (error message to LLM) |
| `ToolValidationError` | Invalid arguments (TypeError from handler) | Agent loop (error message to LLM) |
| `ToolError` | Handler raised exception, timeout, or missing capabilities | Agent loop (error message to LLM) |
| `CancellationError` | User cancelled during tool execution | Agent loop (stop turn) |

Errors are converted to user-facing messages and sent to the LLM, allowing it to self-correct. After 5 consecutive tool errors, tools are temporarily disabled to prevent infinite error loops.

Sources: [rikugan/tools/registry.py:137-177](), [rikugan/core/errors.py:1-50](), [rikugan/agent/loop.py:450-500]()

---

