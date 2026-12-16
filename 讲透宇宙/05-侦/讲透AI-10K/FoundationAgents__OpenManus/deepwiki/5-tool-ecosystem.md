<!-- source: DeepWiki mcp.deepwiki.com · repo FoundationAgents/OpenManus · page 5 Tool Ecosystem · fetched 2026-11-19 -->

# Tool Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [app/agent/browser.py](app/agent/browser.py)
- [app/agent/manus.py](app/agent/manus.py)
- [app/agent/toolcall.py](app/agent/toolcall.py)
- [app/tool/__init__.py](app/tool/__init__.py)
- [app/tool/crawl4ai.py](app/tool/crawl4ai.py)
- [app/tool/terminate.py](app/tool/terminate.py)

</details>



The OpenManus tool ecosystem provides the functional capabilities that enable agents to interact with external systems, execute code, manipulate files, browse the web, and perform specialized tasks. Tools are the primary mechanism through which agents act upon the environment and accomplish user objectives.

This page provides an introduction to the tool system architecture and organization. For detailed information about specific tool categories and implementations, see the subsections:

- [Tool Collection Framework](#5.1) - Core abstractions: `BaseTool`, `ToolResult`, `ToolCollection`
- [Browser Automation Tools](#5.2) - `BrowserUseTool`, `SandboxBrowserTool`
- [Web Search and Crawling](#5.3) - `WebSearch`, `Crawl4aiTool`
- [Python Execution Tools](#5.4) - `PythonExecute`, `NormalPythonExecute`
- [Data Visualization Pipeline](#5.5) - `VisualizationPrepare`, `DataVisualization`, VMind integration
- [File and Shell Tools](#5.6) - `Bash`, `StrReplaceEditor`, utility tools
- [MCP Tools](#5.7) - `MCPClientTool`, dynamic remote tool integration
- [Sandbox Tools](#5.8) - `SandboxToolsBase`, isolated execution environment tools

For information about how agents use tools, see [Agent Architecture](#3). For tool configuration, see [Configuration System](#2).

## Architecture Overview

The tool system follows a layered architecture with clear separation between tool definition, collection management, and execution:

### Layer 1: Tool Definition and Results

**Diagram: Tool Definition Layer**

```mermaid
graph TB
    subgraph "Base Abstractions"
        BaseTool["BaseTool<br/>app/tool/base.py"]
        ToolResult["ToolResult<br/>Execution output wrapper"]
    end
    
    subgraph "Tool Implementations"
        PythonExecute["PythonExecute"]
        BrowserUseTool["BrowserUseTool"]
        WebSearch["WebSearch"]
        Terminate["Terminate"]
        StrReplaceEditor["StrReplaceEditor"]
        Bash["Bash"]
        Crawl4aiTool["Crawl4aiTool"]
        AskHuman["AskHuman"]
    end
    
    subgraph "Tool Properties"
        Name["name: str"]
        Description["description: str"]
        Parameters["parameters: dict"]
        Execute["execute(**kwargs)"]
    end
    
    BaseTool --> Name
    BaseTool --> Description
    BaseTool --> Parameters
    BaseTool --> Execute
    
    BaseTool --> PythonExecute
    BaseTool --> BrowserUseTool
    BaseTool --> WebSearch
    BaseTool --> Terminate
    BaseTool --> StrReplaceEditor
    BaseTool --> Bash
    BaseTool --> Crawl4aiTool
    BaseTool --> AskHuman
    
    Execute --> ToolResult
```

All tools inherit from `BaseTool` and implement an `execute()` method that returns a `ToolResult`. The `parameters` dict defines the JSON schema for tool arguments, which is exposed to the LLM.

**Sources:** [app/tool/__init__.py:1-24](), [app/tool/terminate.py:8-26](), [app/tool/crawl4ai.py:16-64]()

### Layer 2: Tool Collection Management

**Diagram: ToolCollection Architecture**

```mermaid
graph LR
    subgraph "ToolCollection"
        ToolMap["tool_map<br/>Dict[str, BaseTool]"]
        Tools["tools<br/>List[BaseTool]"]
        AddTools["add_tools()"]
        Execute["execute()"]
        ToParams["to_params()"]
    end
    
    subgraph "Agent Usage"
        ManusInit["Manus.__init__()<br/>available_tools"]
        BrowserInit["BrowserAgent.__init__()<br/>available_tools"]
        ToolCallAgent["ToolCallAgent.act()"]
    end
    
    subgraph "Tool Registration"
        StaticTools["Static tools<br/>at initialization"]
        DynamicTools["Dynamic tools<br/>MCP servers"]
    end
    
    ManusInit --> ToolMap
    BrowserInit --> ToolMap
    ToolCallAgent --> Execute
    
    AddTools --> StaticTools
    AddTools --> DynamicTools
    
    ToParams --> ToolCallAgent
```

The `ToolCollection` class maintains a registry of available tools and provides methods for tool execution and LLM parameter generation. Each agent initializes its `available_tools` field with a `ToolCollection` containing its specific tool set.

**Sources:** [app/agent/manus.py:34-42](), [app/agent/browser.py:105-107](), [app/agent/toolcall.py:27-29]()

### Layer 3: Agent Tool Execution

**Diagram: Tool Execution Flow in ToolCallAgent**

```mermaid
sequenceDiagram
    participant LLM
    participant ToolCallAgent
    participant ToolCollection
    participant BaseTool
    participant Memory
    
    ToolCallAgent->>LLM: "ask_tool(messages, tools)"
    LLM-->>ToolCallAgent: "tool_calls: List[ToolCall]"
    ToolCallAgent->>ToolCallAgent: "act() - process tool_calls"
    
    loop "For each ToolCall"
        ToolCallAgent->>ToolCallAgent: "execute_tool(command)"
        ToolCallAgent->>ToolCollection: "execute(name, tool_input)"
        ToolCollection->>BaseTool: "execute(**args)"
        BaseTool-->>ToolCollection: "ToolResult"
        ToolCollection-->>ToolCallAgent: "result string"
        ToolCallAgent->>Memory: "add_message(tool_message)"
    end
```

The `ToolCallAgent.think()` method requests tool calls from the LLM, then `act()` executes each tool sequentially, adding results to memory as tool messages.

**Sources:** [app/agent/toolcall.py:39-73](), [app/agent/toolcall.py:131-164](), [app/agent/toolcall.py:166-208]()

## Tool Categories and Organization

The tool ecosystem is organized into eight functional categories, each detailed in its own subsection:

### Category Overview

**Diagram: Tool Categories and Primary Implementations**

```mermaid
graph TB
    subgraph "Browser & Web"
        BrowserUseTool["BrowserUseTool"]
        SandboxBrowserTool["SandboxBrowserTool"]
        WebSearch["WebSearch"]
        Crawl4aiTool["Crawl4aiTool"]
    end
    
    subgraph "Code Execution"
        PythonExecute["PythonExecute"]
        NormalPythonExecute["NormalPythonExecute"]
        Bash["Bash"]
        SandboxShellTool["SandboxShellTool"]
    end
    
    subgraph "Data & Visualization"
        VisualizationPrepare["VisualizationPrepare"]
        DataVisualization["DataVisualization"]
    end
    
    subgraph "File Operations"
        StrReplaceEditor["StrReplaceEditor"]
        SandboxFilesTool["SandboxFilesTool"]
    end
    
    subgraph "Remote & Dynamic"
        MCPClientTool["MCPClientTool"]
        MCPClients["MCPClients"]
    end
    
    subgraph "Sandbox Lifecycle"
        SandboxToolsBase["SandboxToolsBase"]
        SandboxVisionTool["SandboxVisionTool"]
    end
    
    subgraph "Utility & Control"
        Terminate["Terminate"]
        AskHuman["AskHuman"]
        CreateChatCompletion["CreateChatCompletion"]
        PlanningTool["PlanningTool"]
    end
```

**Sources:** [app/tool/__init__.py:1-24](), [app/agent/manus.py:34-42]()

### Tool Distribution by Agent

Different agents are configured with different tool subsets:

| Agent | Core Tools | Purpose |
|-------|------------|---------|
| `Manus` | `PythonExecute`, `BrowserUseTool`, `StrReplaceEditor`, `AskHuman`, `Terminate` | General-purpose agent with broad capabilities |
| `BrowserAgent` | `BrowserUseTool`, `Terminate` | Specialized browser automation |
| `DataAnalysis` | `NormalPythonExecute`, `VisualizationPrepare`, `DataVisualization` | Data processing and charting |
| `SandboxManus` | `SandboxShellTool`, `SandboxBrowserTool`, `SandboxFilesTool` | Isolated execution in Daytona |
| `MCPAgent` | Dynamically loaded from MCP servers | MCP server tool integration |

**Sources:** [app/agent/manus.py:34-42](), [app/agent/browser.py:105-107]()

### Tool Registration Patterns

**Diagram: Static vs Dynamic Tool Registration**

```mermaid
graph TB
    subgraph "Static Registration"
        AgentInit["Agent __init__()"]
        DefaultTools["available_tools = ToolCollection(...)"]
        StaticList["Predefined tool list"]
    end
    
    subgraph "Dynamic Registration"
        MCPInit["initialize_mcp_servers()"]
        ConnectServer["connect_mcp_server()"]
        AddMCPTools["available_tools.add_tools()"]
        UpdateToolMap["tool_map updated"]
    end
    
    subgraph "Hybrid Approach in Manus"
        ManusInit["Manus initialization"]
        StaticTools["Static: Python, Browser, Editor, etc."]
        DynamicMCP["Dynamic: MCP server tools"]
    end
    
    AgentInit --> DefaultTools
    DefaultTools --> StaticList
    
    MCPInit --> ConnectServer
    ConnectServer --> AddMCPTools
    AddMCPTools --> UpdateToolMap
    
    ManusInit --> StaticTools
    ManusInit --> DynamicMCP
```

Static tools are registered at agent initialization time, while MCP tools are dynamically added during the `initialize_mcp_servers()` process.

**Sources:** [app/agent/manus.py:34-42](), [app/agent/manus.py:67-90](), [app/agent/manus.py:108-112]()

## Tool Execution Lifecycle

### Execution Flow from LLM to Tool Result

**Diagram: Complete Tool Execution Lifecycle**

```mermaid
sequenceDiagram
    participant LLM
    participant Think["ToolCallAgent.think()"]
    participant Act["ToolCallAgent.act()"]
    participant ExecTool["execute_tool()"]
    participant Collection["ToolCollection"]
    participant Tool["BaseTool.execute()"]
    participant Memory
    
    Think->>LLM: "ask_tool(messages, tools=to_params())"
    LLM-->>Think: "Response with tool_calls"
    Think->>Think: "self.tool_calls = response.tool_calls"
    Think->>Memory: "add_message(assistant_msg)"
    
    Act->>Act: "for command in self.tool_calls"
    Act->>ExecTool: "execute_tool(command)"
    ExecTool->>ExecTool: "Parse JSON arguments"
    ExecTool->>Collection: "execute(name, tool_input)"
    Collection->>Tool: "tool.execute(**args)"
    Tool-->>Collection: "ToolResult"
    Collection-->>ExecTool: "result string"
    ExecTool->>ExecTool: "Handle special tools"
    ExecTool->>Memory: "add_message(tool_message)"
    ExecTool-->>Act: "observation string"
```

**Sources:** [app/agent/toolcall.py:39-73](), [app/agent/toolcall.py:131-164](), [app/agent/toolcall.py:166-208]()

### Error Handling

Tool execution implements multiple layers of error handling:

| Error Type | Handling Location | Response |
|------------|------------------|----------|
| JSON decode errors | `execute_tool()` | Return error message to agent |
| Tool execution exceptions | `execute_tool()` | Log and return error string |
| Unknown tool names | `execute_tool()` | Return "Unknown tool" message |
| Token limit exceeded | `think()` | Set `AgentState.FINISHED` |

**Sources:** [app/agent/toolcall.py:166-208](), [app/agent/toolcall.py:60-73]()

### Special Tool Handling

Certain tools trigger agent state changes when executed:

```python
# From ToolCallAgent
special_tool_names: List[str] = [Terminate().name]

async def _handle_special_tool(self, name: str, result: Any):
    if self._is_special_tool(name):
        if self._should_finish_execution(name=name, result=result):
            self.state = AgentState.FINISHED
```

When `Terminate` is called, the agent's state is set to `FINISHED`, causing the think-act loop to exit.

**Sources:** [app/agent/toolcall.py:210-227](), [app/agent/manus.py:44](), [app/tool/terminate.py:8-26]()

## MCP (Model Context Protocol) Integration

The MCP system enables integration with external tool servers through a standardized protocol:

### MCP Tool Architecture

```mermaid
graph TB
    subgraph "MCP Client System"
        MCPClients["MCPClients<br/>app/tool/mcp/__init__.py"]
        MCPClientTool["MCPClientTool<br/>Remote tool proxy"]
        MCPConfig["MCPConfig<br/>Server configuration"]
    end
    
    subgraph "Connection Types"
        SSE["SSE Connection<br/>HTTP-based servers"]
        STDIO["STDIO Connection<br/>Command-line servers"]
    end
    
    subgraph "MCP Servers"
        ExternalServers["External MCP Servers<br/>Third-party tools"]
        CustomServers["Custom Servers<br/>Organization-specific tools"]
    end
    
    subgraph "Tool Integration"
        Manus["Manus Agent"]
        ToolCollection["ToolCollection"]
        DynamicTools["Dynamic tool addition"]
    end
    
    MCPClients --> SSE
    MCPClients --> STDIO
    SSE --> ExternalServers
    STDIO --> CustomServers
    
    MCPClients --> MCPClientTool
    Manus --> MCPClients
    MCPClientTool --> ToolCollection
    ToolCollection --> DynamicTools
```

**Sources:** [app/agent/manus.py:67-90](), [app/agent/manus.py:91-130]()

### MCP Server Connection Flow

The Manus agent automatically connects to configured MCP servers during initialization:

```mermaid
sequenceDiagram
    participant Manus as "Manus Agent"
    participant MCPClients as "MCPClients"
    participant Server as "MCP Server"
    participant Collection as "ToolCollection"
    
    Manus->>Manus: "initialize_mcp_servers()"
    Manus->>MCPClients: "connect_sse/stdio(server_url)"
    MCPClients->>Server: "Establish connection"
    Server-->>MCPClients: "Available tools list"
    MCPClients-->>Manus: "New tools available"
    Manus->>Collection: "add_tools(*new_tools)"
    Collection-->>Manus: "Tools registered"
```

**Sources:** [app/agent/manus.py:67-90](), [app/agent/manus.py:108-112]()

## Sandbox Tool Integration

Sandbox tools operate within isolated Daytona environments, providing secure execution contexts:

### Sandbox Tool Types

| Tool | Purpose | Integration |
|------|---------|-------------|
| `SandboxBrowserTool` | Browser automation in sandbox | VNC-based GUI automation |
| `SandboxShellTool` | Command execution in sandbox | SSH/API-based shell access |
| `SandboxFilesTool` | File operations in sandbox | Remote file system access |
| `SandboxVisionTool` | Image processing in sandbox | Screenshot and vision analysis |

**Sources:** Based on diagram analysis and sandbox integration patterns

## Tool Execution Patterns

### Error Handling and Result Processing

The tool execution system implements comprehensive error handling and result formatting:

```mermaid
graph TB
    subgraph "Tool Execution Flow"
        ValidateInput["Validate input parameters"]
        ExecuteTool["Execute tool logic"]
        HandleErrors["Handle exceptions"]
        FormatResult["Format ToolResult"]
        AddToMemory["Add to agent memory"]
    end
    
    subgraph "Error Types"
        JSONError["JSON decode errors"]
        ToolError["Tool-specific errors"]
        TimeoutError["Execution timeouts"]
        ValidationError["Parameter validation"]
    end
    
    subgraph "Result Types"
        SuccessResult["Successful execution"]
        ErrorResult["Error with message"]
        ImageResult["Result with base64_image"]
        LimitedResult["Truncated by max_observe"]
    end
    
    ValidateInput --> ExecuteTool
    ExecuteTool --> HandleErrors
    HandleErrors --> FormatResult
    FormatResult --> AddToMemory
    
    HandleErrors --> JSONError
    HandleErrors --> ToolError
    HandleErrors --> TimeoutError
    HandleErrors --> ValidationError
    
    FormatResult --> SuccessResult
    FormatResult --> ErrorResult
    FormatResult --> ImageResult
    FormatResult --> LimitedResult
```

**Sources:** [app/agent/toolcall.py:166-208](), [app/agent/toolcall.py:140-164]()

### Special Tool Handling

Certain tools receive special treatment in the execution pipeline:

```python
# Special tools that trigger agent state changes
special_tool_names: List[str] = [Terminate().name]

# Special tool execution triggers state changes
async def _handle_special_tool(self, name: str, result: Any):
    if self._is_special_tool(name):
        if self._should_finish_execution(name=name, result=result):
            self.state = AgentState.FINISHED
```

**Sources:** [app/agent/toolcall.py:210-227](), [app/agent/manus.py:44]()

---

