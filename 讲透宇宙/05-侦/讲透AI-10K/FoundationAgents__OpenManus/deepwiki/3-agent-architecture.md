<!-- source: DeepWiki mcp.deepwiki.com · repo FoundationAgents/OpenManus · page 3 Agent Architecture · fetched 2026-11-19 -->

# Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/base.py](app/agent/base.py)
- [app/agent/browser.py](app/agent/browser.py)
- [app/agent/manus.py](app/agent/manus.py)
- [app/agent/toolcall.py](app/agent/toolcall.py)
- [app/bedrock.py](app/bedrock.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/base.py](app/tool/base.py)
- [app/tool/terminate.py](app/tool/terminate.py)

</details>



This document provides a comprehensive overview of OpenManus's agent architecture, covering the hierarchical agent system, tool integration patterns, and execution orchestration. The architecture is built around a layered approach with specialized agent classes that inherit from common base classes, enabling both general-purpose and specialized AI agents.

For information about specific tool implementations, see [Tool Ecosystem](#3). For details about LLM provider configuration and integration, see [LLM Integration](#4). For multi-agent flow orchestration, see [Flow System](#2.5).

## Agent Class Hierarchy

OpenManus implements a sophisticated inheritance hierarchy that provides progressive specialization from abstract base functionality to concrete, task-specific agents.

```mermaid
classDiagram
    class BaseAgent {
        +name: str
        +description: str
        +memory: Memory
        +llm: LLM
        +state: AgentState
        +max_steps: int
        +current_step: int
        +run(request) str
        +step()* str
        +update_memory(role, content)
        +is_stuck() bool
    }
    
    class ToolCallAgent {
        +available_tools: ToolCollection
        +tool_choices: TOOL_CHOICE_TYPE
        +tool_calls: List[ToolCall]
        +think() bool
        +act() str
        +execute_tool(command) str
        +_handle_special_tool(name, result)
    }
    
    class Manus {
        +mcp_clients: MCPClients
        +browser_context_helper: BrowserContextHelper
        +connected_servers: Dict[str, str]
        +connect_mcp_server(url, server_id)
        +disconnect_mcp_server(server_id)
        +initialize_mcp_servers()
    }
    
    class BrowserAgent {
        +browser_context_helper: BrowserContextHelper
        +available_tools: ToolCollection
    }
    
    class Memory {
        +messages: List[Message]
        +max_messages: int
        +add_message(message)
        +get_recent_messages(n)
    }
    
    class LLM {
        +model: str
        +client: AsyncOpenAI|BedrockClient
        +ask(messages) str
        +ask_tool(messages, tools) ChatCompletionMessage
        +ask_with_images(messages, images) str
    }
    
    BaseAgent <|-- ToolCallAgent
    ToolCallAgent <|-- Manus
    ToolCallAgent <|-- BrowserAgent
    BaseAgent *-- Memory
    BaseAgent *-- LLM
    Manus *-- MCPClients
    Manus *-- BrowserContextHelper
    BrowserAgent *-- BrowserContextHelper
```

**Sources:** [app/agent/base.py:13-197](), [app/agent/toolcall.py:18-251](), [app/agent/manus.py:18-166](), [app/agent/browser.py:82-125](), [app/schema.py:159-188](), [app/llm.py:174-767]()

### BaseAgent Foundation

The `BaseAgent` class provides the foundational architecture for all agents in the system. It implements core functionality including:

- **State Management**: Uses `AgentState` enum to track execution phases (IDLE, RUNNING, FINISHED, ERROR)
- **Memory System**: Maintains conversation history through the `Memory` class
- **LLM Integration**: Provides standardized access to language models via the `LLM` class
- **Execution Control**: Implements step-based execution with configurable limits and stuck-state detection

The base agent defines an abstract `step()` method that subclasses must implement to define their specific behavior patterns.

**Sources:** [app/agent/base.py:13-57](), [app/agent/base.py:116-155](), [app/schema.py:32-39]()

### ToolCallAgent Enhancement

`ToolCallAgent` extends `BaseAgent` with sophisticated tool execution capabilities:

- **Tool Collection Management**: Maintains a `ToolCollection` of available tools
- **Function Calling**: Implements the think-act cycle with LLM tool selection
- **Result Processing**: Handles tool execution results and memory integration
- **Error Handling**: Provides robust error handling for tool execution failures

The agent uses a `tool_choices` parameter to control tool usage modes (AUTO, REQUIRED, NONE) and implements special tool handling for state transitions.

**Sources:** [app/agent/toolcall.py:18-32](), [app/agent/toolcall.py:39-130](), [app/agent/toolcall.py:131-164]()

## Agent Execution Flow

The execution flow follows a standardized pattern across all agent types, with customization points for specialized behavior.

```mermaid
sequenceDiagram
    participant User
    participant Agent as "BaseAgent"
    participant Memory
    participant LLM
    participant Tools as "ToolCollection"
    
    User->>Agent: run(request)
    Agent->>Memory: add_message(user_request)
    Agent->>Agent: state = RUNNING
    
    loop while current_step < max_steps
        Agent->>Agent: step()
        
        alt ToolCallAgent
            Agent->>Agent: think()
            Agent->>LLM: ask_tool(messages, tools)
            LLM->>Agent: tool_calls + content
            Agent->>Memory: add_message(assistant_msg)
            Agent->>Agent: act()
            Agent->>Tools: execute(tool_name, args)
            Tools->>Agent: ToolResult
            Agent->>Memory: add_message(tool_result)
        else BaseAgent subclass
            Agent->>Agent: custom step() implementation
        end
        
        Agent->>Agent: check is_stuck()
        alt if stuck
            Agent->>Agent: handle_stuck_state()
        end
        
        Agent->>Agent: current_step++
    end
    
    Agent->>Agent: state = FINISHED
    Agent->>User: execution_results
```

**Sources:** [app/agent/base.py:116-155](), [app/agent/toolcall.py:39-74](), [app/agent/toolcall.py:131-164]()

### Think-Act Cycle

The `ToolCallAgent` implements a sophisticated think-act cycle:

1. **Think Phase**: Processes current state and selects appropriate tools using LLM reasoning
2. **Act Phase**: Executes selected tools and processes results
3. **Memory Integration**: Adds tool results to conversation memory for context preservation

**Sources:** [app/agent/toolcall.py:39-130](), [app/agent/toolcall.py:166-209]()

## Specialized Agent Implementations

### Manus Agent

The `Manus` class represents OpenManus's primary general-purpose agent with comprehensive capabilities:

```mermaid
graph TB
    Manus["Manus Agent"] --> MCPClients["MCP Client Integration"]
    Manus --> BrowserContextHelper["Browser Context Management"]
    Manus --> ToolCollection["Default Tool Collection"]
    
    MCPClients --> StdioTransport["STDIO Transport"]
    MCPClients --> SSETransport["SSE Transport"]
    
    ToolCollection --> PythonExecute["Python Execution"]
    ToolCollection --> BrowserUseTool["Browser Automation"]
    ToolCollection --> StrReplaceEditor["File Editing"]
    ToolCollection --> AskHuman["Human Interaction"]
    ToolCollection --> Terminate["Task Termination"]
    
    BrowserContextHelper --> BrowserState["Browser State Tracking"]
    BrowserContextHelper --> ScreenshotHandling["Screenshot Integration"]
```

**Sources:** [app/agent/manus.py:18-166](), [app/agent/manus.py:30-42](), [app/agent/manus.py:67-90]()

Key features of the Manus agent:

- **MCP Integration**: Connects to external Model Context Protocol servers for extended tool capabilities
- **Dynamic Tool Loading**: Automatically discovers and integrates tools from connected MCP servers
- **Browser Context Awareness**: Maintains browser state for multi-step web automation tasks
- **Comprehensive Tool Suite**: Includes Python execution, file editing, web automation, and human interaction tools

### BrowserAgent

The `BrowserAgent` provides specialized browser automation capabilities with enhanced context management:

- **Screenshot Integration**: Automatically captures and integrates browser screenshots into conversation context
- **Browser State Tracking**: Monitors URL, tabs, and viewport information
- **Focused Tool Set**: Concentrates on browser-specific tools while maintaining general agent capabilities

**Sources:** [app/agent/browser.py:82-125](), [app/agent/browser.py:18-80]()

## Memory and State Management

The agent architecture implements sophisticated memory and state management systems:

### Memory System

The `Memory` class provides conversation persistence and context management:

- **Message History**: Maintains ordered list of conversation messages with role-based typing
- **Capacity Management**: Implements configurable message limits with automatic pruning
- **Multimodal Support**: Handles text, images, and tool results in unified message format

**Sources:** [app/schema.py:159-188](), [app/schema.py:54-157]()

### State Transitions

Agents use the `AgentState` enum to track execution phases:

- **IDLE**: Ready to accept new requests
- **RUNNING**: Currently executing a task
- **FINISHED**: Task completed successfully
- **ERROR**: Encountered an error during execution

The `state_context` context manager provides safe state transitions with automatic error handling and rollback capabilities.

**Sources:** [app/agent/base.py:58-83](), [app/schema.py:32-39]()

## Tool Integration Architecture

The agent system integrates with OpenManus's comprehensive tool ecosystem through a standardized interface:

```mermaid
graph LR
    Agent["ToolCallAgent"] --> ToolCollection["ToolCollection"]
    ToolCollection --> BaseTool1["PythonExecute"]
    ToolCollection --> BaseTool2["BrowserUseTool"]
    ToolCollection --> BaseTool3["StrReplaceEditor"]
    ToolCollection --> MCPTools["MCP Tools"]
    
    BaseTool1 --> ToolResult1["ToolResult"]
    BaseTool2 --> ToolResult2["ToolResult + Screenshot"]
    BaseTool3 --> ToolResult3["ToolResult"]
    MCPTools --> ToolResult4["ToolResult"]
    
    ToolResult1 --> Memory["Agent Memory"]
    ToolResult2 --> Memory
    ToolResult3 --> Memory
    ToolResult4 --> Memory
```

**Sources:** [app/agent/toolcall.py:27-32](), [app/tool/base.py:7-33](), [app/tool/base.py:35-74]()

### Tool Execution Pattern

Tools follow a standardized execution pattern:

1. **Parameter Validation**: JSON parsing and validation of tool arguments
2. **Execution**: Asynchronous tool execution with error handling
3. **Result Processing**: Conversion to `ToolResult` format with optional multimodal content
4. **Memory Integration**: Addition of tool results to agent memory for context preservation

**Sources:** [app/agent/toolcall.py:166-209](), [app/tool/base.py:15-32]()

## Agent Initialization and Cleanup

The agent system implements comprehensive resource management:

### Initialization Patterns

- **Factory Methods**: Agents like `Manus` use factory methods (`create()`) for proper async initialization
- **Dependency Injection**: LLM and memory instances are injected during construction
- **Validation**: Pydantic model validators ensure proper initialization of complex dependencies

### Cleanup Procedures

- **Resource Cleanup**: Agents implement cleanup methods for browser contexts, MCP connections, and tool resources
- **Graceful Shutdown**: Cleanup is automatically triggered in finally blocks to ensure resource release
- **Error Handling**: Cleanup procedures include error handling to prevent resource leaks

**Sources:** [app/agent/manus.py:59-66](), [app/agent/manus.py:131-139](), [app/agent/toolcall.py:229-244](), [main.py:28-32]()

---

