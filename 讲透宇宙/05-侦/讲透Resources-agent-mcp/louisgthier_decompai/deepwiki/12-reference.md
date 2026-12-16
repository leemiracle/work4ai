<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 12 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/state.py](src/state.py)
- [src/tools/tools.py](src/tools/tools.py)

</details>



This page provides comprehensive technical reference material for DecompAI's core data structures, tool system, and code entities. It serves as a quick-lookup guide for developers working with or extending the codebase.

For detailed documentation of individual state fields, see [State Schema Reference](#12.1). For complete tool parameter specifications, see [Tool API Reference](#12.2). For environment variables and settings, see [Configuration Reference](#12.3).

## State Type Hierarchy

The DecompAI agent uses a hierarchical TypedDict structure to maintain state throughout analysis sessions. The following diagram shows the inheritance chain and all fields at each level:

```mermaid
graph TD
    TypedDict["TypedDict<br/>(Python builtin)"]
    
    MessagesState["MessagesState<br/>src/state.py:5-6"]
    MessagesStateFields["<b>Fields:</b><br/>• messages: list[AnyMessage]"]
    
    AgentState["AgentState<br/>src/state.py:8-10"]
    AgentStateFields["<b>Inherited:</b> messages<br/><b>Added:</b><br/>• is_last_step: IsLastStep<br/>• remaining_steps: RemainingSteps"]
    
    State["State<br/>src/state.py:12-19"]
    StateFields["<b>Inherited:</b> messages, is_last_step, remaining_steps<br/><b>Added:</b><br/>• binary_path: str<br/>• disassembled_path: str | None<br/>• session_path: str | None<br/>• model_name: str | None<br/>• model_context_length: int | None<br/>• r2_stateful_shell_history: Optional[list[str]]<br/>• r2_stateful_shell_output_line_count: int | None"]
    
    TypedDict --> MessagesState
    MessagesState --> MessagesStateFields
    MessagesState --> AgentState
    AgentState --> AgentStateFields
    AgentState --> State
    State --> StateFields
    
    style MessagesState fill:#f9f9f9
    style AgentState fill:#f9f9f9
    style State fill:#f9f9f9
```

**Sources:** [src/state.py:1-19]()

### State Fields Summary

| Field | Type | Source | Purpose |
|-------|------|--------|---------|
| `messages` | `list[AnyMessage]` | `MessagesState` | Conversation history with `add_messages` reducer |
| `is_last_step` | `IsLastStep` | `AgentState` | LangGraph managed value indicating final step |
| `remaining_steps` | `RemainingSteps` | `AgentState` | LangGraph managed value for step count |
| `binary_path` | `str` | `State` | Absolute path to binary being analyzed |
| `disassembled_path` | `str \| None` | `State` | Path to disassembled output file |
| `session_path` | `str \| None` | `State` | Root directory for analysis session |
| `model_name` | `str \| None` | `State` | LLM model identifier |
| `model_context_length` | `int \| None` | `State` | Token limit for selected model |
| `r2_stateful_shell_history` | `Optional[list[str]]` | `State` | Command history for radare2 stateful tool |
| `r2_stateful_shell_output_line_count` | `int \| None` | `State` | Line count tracker for r2 output filtering |

**Sources:** [src/state.py:5-19]()

## Tool System Architecture

DecompAI provides multiple categories of tools accessible to the LLM agent. The following diagram maps natural language tool names to their code implementations:

```mermaid
graph TB
    subgraph "Tool Decorator System"
        ToolDecorator["@tool decorator<br/>langchain_core.tools"]
        InjectedState["InjectedState<br/>langgraph.prebuilt"]
        InjectedToolCallId["InjectedToolCallId<br/>langchain_core.tools"]
    end
    
    subgraph "Binary Analysis Tools"
        DisasmBinary["disassemble_binary<br/>src/tools/tools.py:100-110"]
        DisasmSection["disassemble_section<br/>src/tools/tools.py:114-126"]
        DisasmFunction["disassemble_function<br/>src/tools/tools.py:130-142"]
        SummarizeAsm["summarize_assembly<br/>src/tools/tools.py:90-96"]
    end
    
    subgraph "Memory Tools"
        DumpMemory["dump_memory<br/>src/tools/tools.py:146-161"]
        GetString["get_string_at_address<br/>src/tools/tools.py:165-176"]
    end
    
    subgraph "Ghidra Tools"
        DecompFunc["decompile_function_with_ghidra<br/>src/tools/tools.py:234-250"]
        RunGhidraScript["run_ghidra_post_script<br/>src/tools/tools.py:206-228"]
    end
    
    subgraph "Radare2 Tools"
        R2Stateless["r2_stateless_shell<br/>src/tools/tools.py:253-267"]
        R2Stateful["r2_stateful_shell<br/>src/tools/tools.py:270-306"]
    end
    
    subgraph "Execution Tools"
        KaliShell["kali_stateful_shell<br/>src/tools/tools.py:231<br/>CustomSandboxedShellTool:187-203"]
        RunPython["run_python_script<br/>src/tools/tools.py:309-350"]
    end
    
    subgraph "File Tools"
        GetWorkspace["get_agent_workspace_directory_tree<br/>src/tools/tools.py:76-86"]
    end
    
    subgraph "Supporting Classes"
        CustomSandboxed["CustomSandboxedShellTool<br/>src/tools/tools.py:187-203"]
        SandboxedShell["SandboxedShellTool<br/>src/tools/sandboxed_shell"]
    end
    
    ToolDecorator -.->|"decorates"| DisasmBinary
    ToolDecorator -.->|"decorates"| DisasmSection
    ToolDecorator -.->|"decorates"| DisasmFunction
    ToolDecorator -.->|"decorates"| SummarizeAsm
    ToolDecorator -.->|"decorates"| DumpMemory
    ToolDecorator -.->|"decorates"| GetString
    ToolDecorator -.->|"decorates"| DecompFunc
    ToolDecorator -.->|"decorates"| RunGhidraScript
    ToolDecorator -.->|"decorates"| R2Stateless
    ToolDecorator -.->|"decorates"| R2Stateful
    ToolDecorator -.->|"decorates"| RunPython
    ToolDecorator -.->|"decorates"| GetWorkspace
    
    InjectedState -.->|"injected into all tools"| DisasmBinary
    InjectedToolCallId -.->|"injected where needed"| DisasmBinary
    
    CustomSandboxed ---|"extends"| SandboxedShell
    CustomSandboxed -->|"instantiated as"| KaliShell
    
    R2Stateless -->|"invokes"| KaliShell
    R2Stateful -->|"invokes"| KaliShell
    RunPython -->|"invokes"| KaliShell
    
    style DisasmBinary fill:#f9f9f9
    style DisasmSection fill:#f9f9f9
    style DisasmFunction fill:#f9f9f9
    style SummarizeAsm fill:#f9f9f9
    style DumpMemory fill:#f9f9f9
    style GetString fill:#f9f9f9
    style DecompFunc fill:#f9f9f9
    style RunGhidraScript fill:#f9f9f9
    style R2Stateless fill:#f9f9f9
    style R2Stateful fill:#f9f9f9
    style RunPython fill:#f9f9f9
    style KaliShell fill:#f9f9f9
    style GetWorkspace fill:#f9f9f9
```

**Sources:** [src/tools/tools.py:1-351]()

## Tool Function Signatures

The following table provides a quick reference for all tool functions, mapping their names to parameters and return types:

| Tool Name | Parameters | Return Type | Line Reference |
|-----------|-----------|-------------|----------------|
| `get_agent_workspace_directory_tree` | `state`, `tool_call_id` | `str` (JSON tree) | [src/tools/tools.py:76-86]() |
| `summarize_assembly` | `state`, `tool_call_id` | `str` | [src/tools/tools.py:90-96]() |
| `disassemble_binary` | `state`, `tool_call_id` | `str` | [src/tools/tools.py:100-110]() |
| `disassemble_section` | `section_name: str`, `state`, `tool_call_id` | `str` | [src/tools/tools.py:114-126]() |
| `disassemble_function` | `function_name: str`, `state`, `tool_call_id` | `str` | [src/tools/tools.py:130-142]() |
| `dump_memory` | `address: str`, `length: int`, `state`, `tool_call_id` | `str` (hex) | [src/tools/tools.py:146-161]() |
| `get_string_at_address` | `address: str`, `state`, `tool_call_id` | `str` | [src/tools/tools.py:165-176]() |
| `run_ghidra_post_script` | `script_path: str`, `state`, `tool_call_id`, `script_args: str = ""` | `str` | [src/tools/tools.py:206-228]() |
| `decompile_function_with_ghidra` | `function_name: str`, `state`, `tool_call_id` | `str` | [src/tools/tools.py:234-250]() |
| `r2_stateless_shell` | `commands: Union[str, List[str]]`, `state` | `str` | [src/tools/tools.py:253-267]() |
| `r2_stateful_shell` | `commands: Union[str, List[str]]`, `state` | `str` | [src/tools/tools.py:270-306]() |
| `run_python_script` | `script_content: str`, `state`, `tool_call_id`, `script_name: Optional[str] = None` | `str` | [src/tools/tools.py:309-350]() |
| `kali_stateful_shell` | `commands: Union[str, List[str]]`, `state`, `process_id`, `mounted_dirs`, `workdir` | `Optional[str]` | [src/tools/tools.py:187-203]() |

**Sources:** [src/tools/tools.py:76-350]()

## State Injection Pattern

DecompAI uses LangGraph's state injection pattern to provide tools with access to the agent state. The following diagram illustrates how state flows from the agent into tool invocations:

```mermaid
graph LR
    AgentNode["Agent Node<br/>call_model()"]
    StateDict["State: TypedDict<br/>contains all state fields"]
    
    subgraph "LangGraph Infrastructure"
        InjectedState["InjectedState annotation<br/>langgraph.prebuilt"]
        ToolNode["ToolNode<br/>Executes tool calls"]
    end
    
    subgraph "Tool Definition"
        ToolDecorator["@tool decorator"]
        StateParam["state: Annotated[State, InjectedState]"]
        ToolImplementation["Tool function body<br/>accesses state fields"]
    end
    
    AgentNode -->|"generates tool_calls"| ToolNode
    StateDict -->|"passed to"| ToolNode
    ToolNode -->|"injects via annotation"| InjectedState
    InjectedState -->|"provides to"| StateParam
    StateParam -->|"used by"| ToolImplementation
    
    ToolDecorator -.->|"marks parameter"| StateParam
    
    style StateDict fill:#f9f9f9
    style ToolImplementation fill:#f9f9f9
```

**Key Code Patterns:**

All tools in [src/tools/tools.py]() follow this injection pattern:

```python
@tool
def example_tool(
    state: Annotated[State, InjectedState],
    tool_call_id: Annotated[str, InjectedToolCallId]
) -> str:
    # Access state fields directly
    binary_path = state["binary_path"]
    session_path = state["session_path"]
```

The `InjectedState` annotation tells LangGraph to automatically inject the current state dictionary when the tool is invoked, without requiring it in the LLM's tool call parameters.

**Sources:** [src/tools/tools.py:75-350](), [src/state.py:1-19]()

## Tool Return Value Pattern

All tools in DecompAI return `ToolMessage` objects to ensure proper message flow through the LangGraph agent. The following shows the relationship between tool calls and tool messages:

```mermaid
graph TB
    AIMessage["AIMessage<br/>from LLM<br/>contains: tool_calls"]
    ToolCall["ToolCall object<br/>fields: name, args, id"]
    
    ToolExecution["Tool function execution"]
    ToolMessage["ToolMessage<br/>fields: content, tool_call_id"]
    
    ToolNode["ToolNode<br/>handles execution"]
    MessageHistory["messages list in State"]
    
    AIMessage -->|"contains one or more"| ToolCall
    ToolCall -->|"extracted by"| ToolNode
    ToolNode -->|"invokes"| ToolExecution
    ToolExecution -->|"returns"| ToolMessage
    ToolMessage -->|"appended to"| MessageHistory
    
    ToolCall -.->|"id must match"| ToolMessage
    
    style AIMessage fill:#f9f9f9
    style ToolMessage fill:#f9f9f9
```

**Code Pattern:**

Most tools in [src/tools/tools.py:75-350]() follow this return pattern:

```python
return ToolMessage(content=result_string, tool_call_id=tool_call_id)
```

The `tool_call_id` parameter is automatically injected via `InjectedToolCallId` and must be included in the `ToolMessage` to maintain message integrity.

**Sources:** [src/tools/tools.py:75-350]()

## Helper Functions Map

The following table maps helper functions used by tools to their locations:

| Function Name | Purpose | Location | Used By |
|---------------|---------|----------|---------|
| `get_agent_workspace_path()` | Ensures workspace exists and returns path | [src/tools/tools.py:27-35]() | Multiple tools |
| `create_tool_function()` | Factory for creating tools from classes | [src/tools/tools.py:38-72]() | File management tools |
| `extend_args_schema()` | Adds `state` field to tool schemas | [src/tools/tools.py:179-184]() | `CustomSandboxedShellTool` |

**Sources:** [src/tools/tools.py:27-184]()

## Stateful Tool Pattern: Radare2

The `r2_stateful_shell` tool demonstrates a pattern for maintaining command history across multiple tool invocations within a session. The following diagram shows how this pattern works:

```mermaid
graph TD
    FirstCall["First r2_stateful_shell call<br/>commands: ['aaa']"]
    SecondCall["Second r2_stateful_shell call<br/>commands: ['pdf @ main']"]
    ThirdCall["Third r2_stateful_shell call<br/>commands: ['izz']"]
    
    subgraph "State Management"
        History["r2_stateful_shell_history<br/>list[str] in State"]
        LineCount["r2_stateful_shell_output_line_count<br/>int in State"]
    end
    
    subgraph "Execution Flow"
        BuildCommand["Build full command:<br/>r2 -qc 'cmd1; cmd2; cmd3'"]
        Execute["Execute via kali_stateful_shell"]
        FilterOutput["Filter output:<br/>Return only new lines"]
    end
    
    FirstCall -->|"append to"| History
    History -->|"current: ['aaa']"| BuildCommand
    BuildCommand --> Execute
    Execute --> FilterOutput
    FilterOutput -->|"update"| LineCount
    
    SecondCall -->|"append to"| History
    History -->|"current: ['aaa', 'pdf @ main']"| BuildCommand
    
    ThirdCall -->|"append to"| History
    History -->|"current: ['aaa', 'pdf @ main', 'izz']"| BuildCommand
    
    style History fill:#f9f9f9
    style LineCount fill:#f9f9f9
```

**Implementation Details:**

The stateful pattern is implemented in [src/tools/tools.py:270-306]():

1. **History Tracking** (lines 282-286): Commands are appended to `state['r2_stateful_shell_history']`
2. **Command Replay** (lines 288-289): All historical commands are joined and replayed
3. **Output Filtering** (lines 292-303): New output is filtered using `r2_stateful_shell_output_line_count`

This ensures each r2 invocation sees all previous analysis context while returning only new output to the agent.

**Sources:** [src/tools/tools.py:270-306](), [src/state.py:18-19]()

## Custom Tool Class Pattern

The `CustomSandboxedShellTool` demonstrates how to create custom tool classes that integrate with the state system:

```mermaid
graph TB
    SandboxedShellTool["SandboxedShellTool<br/>base class<br/>src/tools/sandboxed_shell"]
    
    CustomClass["CustomSandboxedShellTool<br/>src/tools/tools.py:187-203"]
    
    ExtendedSchema["Extended args_schema<br/>adds InjectedState field"]
    RunMethod["_run() method override<br/>extracts state values"]
    
    SuperRun["super()._run()<br/>calls parent implementation"]
    
    AsToolMethod[".as_tool() method<br/>converts to @tool function"]
    KaliShellInstance["kali_stateful_shell<br/>tool instance"]
    
    SandboxedShellTool -->|"extended by"| CustomClass
    CustomClass -->|"defines"| ExtendedSchema
    CustomClass -->|"implements"| RunMethod
    RunMethod -->|"calls"| SuperRun
    CustomClass -->|"invokes"| AsToolMethod
    AsToolMethod -->|"produces"| KaliShellInstance
    
    style CustomClass fill:#f9f9f9
    style KaliShellInstance fill:#f9f9f9
```

**Key Components:**

1. **Schema Extension** ([src/tools/tools.py:188]()): Uses `extend_args_schema()` to add state injection
2. **State Extraction** ([src/tools/tools.py:191-203]()): `_run()` method extracts workspace path and session info from state
3. **Tool Instantiation** ([src/tools/tools.py:231]()): `.as_tool()` converts the class to a callable tool

**Sources:** [src/tools/tools.py:187-231](), [src/tools/sandboxed_shell]()

## State Field Access Patterns

The following table shows common patterns for accessing state fields within tools:

| Pattern | Example | Files |
|---------|---------|-------|
| Direct dictionary access | `state["binary_path"]` | Most tools |
| `.get()` with default | `state.get("session_path")` | [src/tools/tools.py:29]() |
| Conditional initialization | `if history_key not in state: state[history_key] = []` | [src/tools/tools.py:283-284]() |
| Path construction | `os.path.join(session_path, settings.AGENT_WORKSPACE_NAME)` | [src/tools/tools.py:32-33]() |
| State mutation | `state[history_key].extend(commands)` | [src/tools/tools.py:286]() |

**Sources:** [src/tools/tools.py:27-350]()

## Tool Dependencies on Utils

Many tools delegate to utility functions in `src/utils/`. The following diagram shows these relationships:

```mermaid
graph LR
    subgraph "Tools"
        DisasmTools["disassemble_binary<br/>disassemble_section<br/>disassemble_function"]
        SummarizeAsm["summarize_assembly"]
        MemTools["dump_memory<br/>get_string_at_address"]
        GhidraTools["decompile_function_with_ghidra<br/>run_ghidra_post_script"]
    end
    
    subgraph "Utils Functions"
        UtilsDisasm["utils.disassemble_binary()<br/>utils.disassemble_section()<br/>utils.disassemble_function()"]
        UtilsSummarize["utils.summarize_assembly()"]
        UtilsMem["utils.dump_memory()<br/>utils.get_string_at_address()"]
        UtilsGhidra["utils.decompile_function_with_ghidra()<br/>utils.run_ghidra_post_script()"]
        UtilsPath["utils.get_binary_path_in_workspace()"]
        UtilsTokens["utils.count_tokens()"]
    end
    
    DisasmTools -->|"delegates to"| UtilsDisasm
    SummarizeAsm -->|"delegates to"| UtilsSummarize
    MemTools -->|"delegates to"| UtilsMem
    GhidraTools -->|"delegates to"| UtilsGhidra
    
    GhidraTools -->|"uses"| UtilsPath
    DisasmTools -->|"validates with"| UtilsTokens
    
    style DisasmTools fill:#f9f9f9
    style SummarizeAsm fill:#f9f9f9
    style MemTools fill:#f9f9f9
    style GhidraTools fill:#f9f9f9
```

**Separation of Concerns:**

- **Tools** ([src/tools/tools.py]()): Handle state injection, parameter validation, return `ToolMessage` objects
- **Utils** ([src/utils/]()): Implement core binary analysis logic, Docker execution, return raw results

**Sources:** [src/tools/tools.py:90-250](), [src/utils/]()

## Type Annotations Reference

The following type imports are used throughout the tool system:

| Import | Purpose | Usage |
|--------|---------|-------|
| `Annotated` | Adds metadata to type hints | State injection pattern |
| `InjectedState` | Marks parameters for state injection | All tool functions |
| `InjectedToolCallId` | Marks parameters for tool call ID injection | Tools returning `ToolMessage` |
| `Optional` | Nullable types | Optional parameters, state fields |
| `Union[str, List[str]]` | Multiple types | Command parameters |
| `Type[BaseModel]` | Pydantic model types | Schema definitions |
| `CallbackManagerForToolRun` | LangChain callback system | Shell tools |

**Sources:** [src/tools/tools.py:1-18](), [src/state.py:1-3]()

---

