<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [src/main.py](src/main.py)

</details>



This document provides a comprehensive overview of DecompAI's core architectural components and their interactions. It covers the LangGraph agent system, state management principles, session handling, and message flow patterns that form the foundation of the application.

For detailed information about specific subsystems, refer to:
- LangGraph agent workflow and graph structure: [LangGraph Agent System](#3.1)
- State schema and persistence: [State Management](#3.2)
- Binary session creation and workspace isolation: [Session Management](#3.3)
- Message streaming and real-time updates: [Message Processing and Streaming](#3.4)
- Tool implementation details: [Tool System Overview](#4.1)
- Docker execution architecture: [Docker-in-Docker Pattern](#5.1)

## High-Level System Overview

DecompAI is built on a multi-layer architecture where a web interface communicates with an LLM-powered agent that orchestrates binary analysis operations through containerized execution environments.

### Component Layer Diagram

```mermaid
graph TB
    subgraph "Presentation Layer"
        GradioBlocks["gr.Blocks<br/>(Gradio Web UI)"]
        ChatInterface["gr.ChatInterface"]
        FileInput["gr.File<br/>(Binary Upload)"]
    end
    
    subgraph "Application Layer - src/main.py"
        ProcessRequest["process_request()<br/>async generator"]
        StartSession["start_session()"]
        CallModel["call_model()<br/>LLM invocation"]
        ShouldContinue["should_continue_or_feedback()"]
        SaveState["save_state()"]
        LoadState["load_state()"]
    end
    
    subgraph "Agent Layer - LangGraph"
        StateGraph["StateGraph(State)"]
        AgentNode["agent node<br/>calls call_model()"]
        ToolsNode["tools node<br/>ToolNode(all_tools)"]
        FeedbackNode["feedback node<br/>request_feedback()"]
        MemorySaver["MemorySaver<br/>(checkpointer)"]
    end
    
    subgraph "State Layer - src/state.py"
        StateDict["State: TypedDict<br/>messages, binary_path,<br/>session_path, model_config"]
    end
    
    subgraph "Tool Layer - src/tools/"
        CustomTools["custom_tools<br/>disassemble_binary,<br/>r2_stateful_shell, etc."]
        FileTools["file_management_tools<br/>ReadFileTool, WriteFileTool"]
        AllTools["all_tools = custom_tools +<br/>file_management_tools"]
    end
    
    subgraph "LLM Layer"
        ModelBinding["model.bind_tools(all_tools)"]
        ChatOpenAI["ChatOpenAI"]
        ChatGemini["ChatGoogleGenerativeAI"]
    end
    
    subgraph "Execution Layer"
        RunCommandDocker["run_command_in_docker()<br/>src/utils/utils.py"]
        SandboxedShell["SandboxedShellTool<br/>DockerizedBashProcess"]
        DockerDaemon["Docker Daemon<br/>/var/run/docker.sock"]
    end
    
    GradioBlocks --> ChatInterface
    GradioBlocks --> FileInput
    FileInput --> StartSession
    ChatInterface --> ProcessRequest
    
    ProcessRequest --> StateGraph
    StartSession --> LoadState
    StartSession --> SaveState
    
    StateGraph --> AgentNode
    StateGraph --> ToolsNode
    StateGraph --> FeedbackNode
    StateGraph --> MemorySaver
    
    AgentNode --> CallModel
    AgentNode --> ShouldContinue
    CallModel --> ModelBinding
    ModelBinding --> ChatOpenAI
    ModelBinding --> ChatGemini
    
    ToolsNode --> AllTools
    AllTools --> CustomTools
    AllTools --> FileTools
    
    CustomTools --> RunCommandDocker
    CustomTools --> SandboxedShell
    RunCommandDocker --> DockerDaemon
    SandboxedShell --> DockerDaemon
    
    StateDict -.->|"flows through"| StateGraph
    StateDict -.->|"persisted by"| MemorySaver
    ProcessRequest -.->|"updates"| StateDict
```

**Sources:** [src/main.py:1-587](), [Dockerfile:1-35]()

## Core Components

### Application Container (`decompai`)

The main application runs in a Docker container defined by [Dockerfile:1-35](). This container includes:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| Python 3.11 runtime | Application execution environment | [Dockerfile:2]() |
| Docker CLI | Enables Docker-in-Docker execution | [Dockerfile:15-23]() |
| Gradio web server | Provides HTTP interface on port 7860 | [src/main.py:584-587]() |
| LangGraph agent | Orchestrates analysis workflow | [src/main.py:199-220]() |

The container mounts the host's Docker socket at `/var/run/docker.sock`, enabling it to spawn sibling containers for sandboxed execution.

**Sources:** [Dockerfile:1-35]()

### LangGraph Workflow Graph

The core agent is implemented as a `StateGraph` that defines nodes and edges for the analysis workflow:

```mermaid
graph LR
    START(["START"])
    AgentNode["agent node<br/>call_model()"]
    ToolsNode["tools node<br/>ToolNode"]
    FeedbackNode["feedback node<br/>request_feedback()"]
    END(["END"])
    
    START --> AgentNode
    AgentNode -->|"tool_calls exist"| ToolsNode
    AgentNode -->|"critical_step detected"| FeedbackNode
    AgentNode -->|"no tool_calls"| END
    ToolsNode --> AgentNode
    FeedbackNode --> AgentNode
```

The workflow is created in [src/main.py:199-220]():

```python
workflow = StateGraph(State)
workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)
workflow.add_node("feedback", request_feedback)

workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", should_continue_or_feedback)
workflow.add_edge("tools", "agent")
workflow.add_edge("feedback", "agent")

checkpointer = MemorySaver()
graph = create_react_agent(model, all_tools, state_schema=State, 
                          checkpointer=checkpointer, prompt=prepare_messages)
```

The actual implementation uses `create_react_agent()` from LangGraph's prebuilt functions [src/main.py:220](), which wraps this pattern with additional ReAct-style reasoning.

**Sources:** [src/main.py:199-220]()

### State Object Structure

The `State` TypedDict is the central data structure that flows through the entire system. While the full schema is documented in [State Management](#3.2), key fields include:

| Field | Type | Purpose |
|-------|------|---------|
| `messages` | `List[BaseMessage]` | Conversation history |
| `binary_path` | `str` | Path to binary being analyzed |
| `session_path` | `str` | Session workspace directory |
| `model_name` | `str` | Selected LLM model |
| `model_context_length` | `int` | Token limit for model |
| `r2_stateful_shell_history` | `List` | Radare2 command history |
| `is_last_step` | `IsLastStep` | LangGraph step tracking |
| `remaining_steps` | `RemainingSteps` | Recursion limit tracking |

The state is initialized in [src/main.py:318-329]() and persisted via [src/main.py:151-160]().

**Sources:** [src/main.py:318-329](), [src/main.py:151-160]()

### Tool Binding and Execution

Tools are collected and bound to the LLM in [src/main.py:43-104]():

```python
# Collect all tools
custom_tools = [tools.disassemble_binary, tools.summarize_assembly, 
                tools.disassemble_section, tools.disassemble_function,
                tools.dump_memory, tools.get_string_at_address, 
                tools.kali_stateful_shell, tools.run_ghidra_post_script, 
                tools.decompile_function_with_ghidra, tools.r2_stateless_shell, 
                tools.r2_stateful_shell, tools.run_python_script]

file_management_tools = [tools.create_tool_function(t) 
                        for t in file_management_toolkit._FILE_TOOLS 
                        if t not in excluded_tools]

all_tools = custom_tools + file_management_tools

# Bind tools to LLM
model = model.bind_tools(all_tools)
```

When the agent node invokes `call_model()`, the LLM can generate `tool_calls` in its response. The `should_continue_or_feedback()` function [src/main.py:141-149]() routes to the `tools` node when tool calls are present, where the `ToolNode` executes them and returns `ToolMessage` results.

**Sources:** [src/main.py:43-104](), [src/main.py:141-149]()

## Request Execution Flow

### Session Initialization Flow

When a user uploads a binary, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant FileInput as "gr.File"
    participant StartSession as "start_session()"
    participant Utils as "utils module"
    participant LoadState as "load_state()"
    participant ToolNode as "ToolNode"
    participant SaveState as "save_state()"
    participant Chatbot as "ChatInterface"
    
    User->>FileInput: Upload binary
    FileInput->>StartSession: file path
    StartSession->>Utils: create_session_for_binary(file)
    Utils-->>StartSession: session_path (SHA-256 based)
    StartSession->>LoadState: load_state(session_path)
    
    alt State exists
        LoadState-->>StartSession: existing State dict
    else No previous state
        LoadState-->>StartSession: None
        StartSession->>Utils: disassemble_binary(binary_path)
        Utils-->>StartSession: disassembled_code
        StartSession->>StartSession: Initialize State with SystemMessage
        
        alt Binary fits in context
            StartSession->>ToolNode: invoke disassemble_binary tool
            ToolNode-->>StartSession: ToolMessage with full disassembly
        else Binary too large
            StartSession->>ToolNode: invoke summarize_assembly tool
            ToolNode-->>StartSession: ToolMessage with summary
        end
        
        StartSession->>SaveState: save_state(state)
    end
    
    StartSession->>Chatbot: Populate chat history from messages
    StartSession-->>User: Display chat interface
```

This flow is implemented in [src/main.py:275-402](). The session is keyed by the binary's SHA-256 hash, enabling automatic restoration when the same binary is uploaded again.

**Sources:** [src/main.py:275-402]()

### Message Processing Flow

When a user submits a message, the `process_request()` async generator [src/main.py:415-532]() streams the agent's response:

```mermaid
sequenceDiagram
    participant User
    participant ProcessRequest as "process_request()"
    participant Graph as "graph.astream()"
    participant CallModel as "call_model()"
    participant LLM as "ChatOpenAI/ChatGemini"
    participant ToolNode as "ToolNode"
    participant SaveState as "save_state()"
    participant Chatbot as "ChatInterface"
    
    User->>ProcessRequest: Submit message
    ProcessRequest->>ProcessRequest: Append HumanMessage to state
    ProcessRequest->>Graph: astream(state, config)
    
    loop Agent Loop
        Graph->>CallModel: Invoke agent node
        CallModel->>LLM: ainvoke(messages, config)
        LLM-->>CallModel: AIMessage with content/tool_calls
        
        alt Has tool_calls
            CallModel-->>Graph: AIMessage with tool_calls
            Graph->>ProcessRequest: Stream AIMessageChunk
            ProcessRequest->>Chatbot: Yield chat update
            Graph->>ToolNode: Invoke tools node
            ToolNode->>ToolNode: Execute each tool
            ToolNode-->>Graph: ToolMessage results
            Graph->>ProcessRequest: Stream ToolMessageChunk
            ProcessRequest->>Chatbot: Yield tool result
        else No tool_calls
            CallModel-->>Graph: AIMessage (final)
            Graph->>ProcessRequest: Stream AIMessageChunk
            ProcessRequest->>Chatbot: Yield final response
        end
    end
    
    ProcessRequest->>SaveState: save_state(state)
    ProcessRequest-->>User: Complete streaming
```

The streaming mechanism uses `stream_mode=["messages", "values", "custom"]` [src/main.py:450]() to receive incremental updates as the LLM generates tokens and tools execute.

**Sources:** [src/main.py:415-532]()

## Data Flow Architecture

### State Persistence and Restoration

The state object flows through the system and is persisted at key points:

```mermaid
graph TB
    subgraph "In-Memory State Flow"
        GradioState["gradio_state<br/>gr.State(None)"]
        ProcessRequest["process_request()<br/>receives state param"]
        GraphAstream["graph.astream()<br/>state flows through nodes"]
        StateUpdate["state = data<br/>(from values stream)"]
    end
    
    subgraph "Persistence Layer"
        SessionPath["session_path/<br/>SHA-256 directory"]
        StateJSON["state.json<br/>serialized State"]
        SaveStateFunc["save_state()<br/>dumps(state)"]
        LoadStateFunc["load_state()<br/>loads(json)"]
    end
    
    subgraph "LangGraph Checkpointing"
        MemorySaverCheckpoint["MemorySaver<br/>checkpointer"]
        ThreadID["config['configurable']<br/>['thread_id']"]
    end
    
    GradioState --> ProcessRequest
    ProcessRequest --> GraphAstream
    GraphAstream --> StateUpdate
    StateUpdate --> ProcessRequest
    ProcessRequest --> GradioState
    
    ProcessRequest --> SaveStateFunc
    SaveStateFunc --> StateJSON
    StateJSON --> SessionPath
    
    SessionPath --> LoadStateFunc
    LoadStateFunc --> GradioState
    
    GraphAstream -.->|"automatic checkpointing"| MemorySaverCheckpoint
    ThreadID -.->|"identifies checkpoint"| MemorySaverCheckpoint
```

The state is serialized to JSON using LangChain's `dumps()` function [src/main.py:159]() and deserialized with `loads()` [src/main.py:169](). This enables:

1. **Session restoration**: Uploading the same binary loads previous state
2. **Conversation history**: All messages persist across sessions
3. **Tool state tracking**: Radare2 command history is preserved

**Sources:** [src/main.py:151-173]()

### Message Type Flow

LangChain uses strongly-typed message classes that flow through the system:

| Message Type | Created By | Contains | Flows To |
|--------------|------------|----------|----------|
| `SystemMessage` | Session initialization | System prompt | LLM context |
| `HumanMessage` | User input | User query | LLM input |
| `AIMessage` | LLM response | Response text + `tool_calls` | Next agent step |
| `ToolMessage` | Tool execution | Tool output + `tool_call_id` | LLM feedback |

During streaming, chunk variants are yielded:
- `AIMessageChunk` - Incremental LLM tokens [src/main.py:468-500]()
- `ToolMessageChunk` - Incremental tool output [src/main.py:515-522]()

The message validation system ensures tool call integrity through `validate_messages_history()` before each LLM invocation.

**Sources:** [src/main.py:7](), [src/main.py:432](), [src/main.py:468-527]()

## LLM Configuration and Selection

The system supports multiple LLM providers through environment-driven configuration:

```mermaid
graph TB
    EnvVars["Environment Variables<br/>LLM_MODEL, OPENAI_API_KEY,<br/>GEMINI_API_KEY"]
    ModelSelection["model_name = os.getenv('LLM_MODEL',<br/>'gpt-4o-mini')"]
    
    subgraph "Model Instantiation"
        IsGemini{"'gemini'<br/>in model_name?"}
        ChatOpenAIInst["ChatOpenAI(<br/>model=model_name,<br/>streaming=True,<br/>rate_limiter=rate_limiter)"]
        ChatGeminiInst["ChatGoogleGenerativeAI(<br/>model=model_name,<br/>streaming=True,<br/>rate_limiter=rate_limiter)"]
        Gemini25OpenAI["ChatOpenAI(<br/>model=model_name,<br/>base_url=gemini_endpoint,<br/>streaming=True)"]
    end
    
    ModelBinding["model.bind_tools(all_tools)"]
    CallModelFunc["call_model(state, config)"]
    
    EnvVars --> ModelSelection
    ModelSelection --> IsGemini
    IsGemini -->|"Yes, and '2.5' in name"| Gemini25OpenAI
    IsGemini -->|"Yes, older version"| ChatGeminiInst
    IsGemini -->|"No"| ChatOpenAIInst
    
    ChatOpenAIInst --> ModelBinding
    ChatGeminiInst --> ModelBinding
    Gemini25OpenAI --> ModelBinding
    
    ModelBinding --> CallModelFunc
```

The model instantiation occurs in [src/main.py:55-104](), with conditional logic for:
- **OpenAI models**: Standard `ChatOpenAI` initialization
- **Gemini 2.5+**: Uses `ChatOpenAI` with Gemini's OpenAI-compatible endpoint
- **Older Gemini**: Uses `ChatGoogleGenerativeAI` native integration

Rate limiting is applied via `InMemoryRateLimiter` [src/main.py:61-65]() to prevent API quota exhaustion.

**Sources:** [src/main.py:55-104]()

## Configuration Management

System configuration is centralized in the `settings` object from `src/config.py`:

```python
from src.config import settings

# Example usage throughout src/main.py:
settings.ANALYSIS_SESSIONS_ROOT  # Session directory base path
settings.AGENT_WORKSPACE_NAME    # Workspace subdirectory name
settings.DECOMPAI_RUNNER_IMAGE   # Docker image for runners
```

The `pydantic-settings` library provides type-safe configuration with environment variable support. Configuration values cascade from:

1. Environment variables (highest priority)
2. `.env` file values
3. Default values in settings class

This enables deployment-specific configuration without code changes. The full configuration schema is documented in [Configuration Reference](#12.3).

**Sources:** [src/main.py:32]()

## Error Handling and Resilience

### LLM Call Retry Logic

The `call_model()` function implements retry logic for rate limit errors [src/main.py:107-127]():

```python
async def call_model(state: State, config: RunnableConfig):
    messages = state['messages']
    retries = 0
    while retries < 3:
        try:
            response = await model.ainvoke(messages, config)
            # ... process response
            return state
        except openai.RateLimitError as e:
            retries += 1
            print(f"RateLimitError encountered: {e}. "
                  f"Waiting for 30s before retrying (Attempt {retries}/3)")
            await asyncio.sleep(30)
    
    raise Exception("Model call failed after 3 retries due to rate limit errors.")
```

This provides automatic recovery from temporary API issues while preventing infinite loops.

**Sources:** [src/main.py:107-127]()

### Session Path Validation

The `erase_session()` function includes path validation to prevent directory traversal attacks [src/main.py:175-196]():

```python
def erase_session(session_path: str):
    if os.path.exists(session_path):
        # Ensure the path starts with the analysis sessions root
        if not session_path.startswith(f"{settings.ANALYSIS_SESSIONS_ROOT}/"):
            raise ValueError(f"Invalid session path: {session_path}")
        # ... safe to delete
```

This ensures only session directories can be erased, protecting the host filesystem.

**Sources:** [src/main.py:175-196]()

## Integration Points

### Gradio Interface Integration

The Gradio interface is constructed in [src/main.py:234-586]() using the `gr.Blocks` and `gr.ChatInterface` APIs:

```python
with gr.Blocks(css=CSS, title="Binary Analysis Agent") as demo:
    demo_block()
demo.launch()
```

Key integration points:
- **File upload**: `gr.File` triggers `start_session()` [src/main.py:547-551]()
- **Chat interaction**: `gr.ChatInterface` calls `process_request()` [src/main.py:534-541]()
- **Session erasure**: `gr.Button` triggers `erase_gradio_session()` [src/main.py:559-571]()

The `gr.State` component maintains the State dictionary between interactions, while `user_id` provides per-user checkpointing.

**Sources:** [src/main.py:234-586]()

### Docker Integration

The application container communicates with Docker through the mounted socket. Key integration points:

| Function | Location | Purpose |
|----------|----------|---------|
| `run_command_in_docker()` | `src/utils/utils.py` | Execute one-off commands in runner containers |
| `DockerizedBashProcess` | `src/tools/sandboxed_shell.py` | Manage persistent shell sessions |
| Container spawning | Docker-in-Docker pattern | Create isolated execution environments |

The `DECOMPAI_RUNNER_IMAGE` environment variable [Dockerfile:32]() specifies which container image to use for tool execution.

**Sources:** [Dockerfile:15-23](), [Dockerfile:32]()

### Tool System Integration

Tools integrate with the agent through the `@tool` decorator and state injection:

```python
@tool
def example_tool(param: str, state: Annotated[dict, InjectedState]) -> str:
    """Tool description for LLM."""
    binary_path = state.get("binary_path")
    # ... use state values
    return result
```

The `InjectedState` annotation enables tools to access the current state without explicit parameter passing. The `ToolNode` automatically extracts state and passes it to tools during execution.

For complete tool documentation, see [Tool System Overview](#4.1).

**Sources:** [src/main.py:44-46]()

---

