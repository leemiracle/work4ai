<!-- source: DeepWiki mcp.deepwiki.com · repo FoundationAgents/OpenManus · page 1 Introduction to OpenManus · fetched 2026-11-19 -->

# Introduction to OpenManus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [app/agent/browser.py](app/agent/browser.py)
- [app/agent/manus.py](app/agent/manus.py)
- [app/agent/toolcall.py](app/agent/toolcall.py)
- [app/tool/chart_visualization/README_ja.md](app/tool/chart_visualization/README_ja.md)
- [app/tool/chart_visualization/README_ko.md](app/tool/chart_visualization/README_ko.md)
- [app/tool/terminate.py](app/tool/terminate.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

OpenManus is an open-source framework for building general-purpose AI agents that can autonomously solve complex tasks through iterative reasoning and tool execution. This document provides a high-level overview of the framework's architecture, execution model, and core capabilities.

For detailed configuration setup, see [Configuration System](#2). For specific agent implementations, see [Agent Architecture](#3). For information about extending the framework with custom tools or agents, see [Developer Guide](#8).

## What is OpenManus?

OpenManus is a Python-based framework that enables Large Language Models (LLMs) to interact with external systems through a think-act execution cycle. The framework provides:

- **Multi-agent architecture** supporting specialized agents for different task domains
- **Tool-based execution** allowing agents to perform actions beyond text generation
- **Multi-provider LLM support** including OpenAI, Azure OpenAI, and AWS Bedrock
- **MCP (Model Context Protocol) integration** for connecting to remote tool servers
- **Sandbox execution environments** for isolated code and browser automation
- **Flexible entry points** for different execution modes

The framework was developed by core contributors from the MetaGPT community and launched as a rapid prototype that has evolved into a production-ready agent system.

Sources: [README.md:1-196](), [setup.py:1-50]()

## Core Execution Model

OpenManus agents operate through a think-act cycle that alternates between reasoning and action:

```mermaid
graph TB
    Start["Agent Start"] --> Init["Initialize<br/>(system prompt, tools, LLM)"]
    Init --> Think["Think Phase<br/>(LLM generates tool calls)"]
    Think --> HasTools{"Has tool<br/>calls?"}
    
    HasTools -->|Yes| Act["Act Phase<br/>(execute tools)"]
    Act --> Memory["Update Memory<br/>(add tool results)"]
    Memory --> CheckFinish{"Finished?"}
    
    HasTools -->|No| CheckContent{"Has<br/>content?"}
    CheckContent -->|Yes| Memory
    CheckContent -->|No| CheckFinish
    
    CheckFinish -->|No| CheckSteps{"Max steps<br/>reached?"}
    CheckSteps -->|No| Think
    CheckSteps -->|Yes| End["Agent End"]
    CheckFinish -->|Yes| End
```

**Execution Flow Details**

| Phase | Component | Code Entity | Description |
|-------|-----------|-------------|-------------|
| Initialize | `BaseAgent` | [app/agent/base.py]() | Load system prompt, configure tools, setup LLM client |
| Think | `ToolCallAgent.think()` | [app/agent/toolcall.py:39-129]() | Query LLM with available tools, receive tool calls or text response |
| Act | `ToolCallAgent.act()` | [app/agent/toolcall.py:131-164]() | Execute each tool call, collect results |
| Memory | `Memory.add_message()` | [app/schema/memory.py]() | Append tool results to conversation history |
| Finish | `AgentState.FINISHED` | [app/schema/agent.py]() | Set when `Terminate` tool is called or max steps reached |

Sources: [app/agent/toolcall.py:1-251](), [app/agent/base.py]()

## Entry Points and Execution Modes

OpenManus provides three primary entry points, each optimized for different use cases:

```mermaid
graph LR
    subgraph "Entry Points"
        MainPy["main.py<br/>General Purpose"]
        RunMCP["run_mcp.py<br/>MCP Tools"]
        RunFlow["run_flow.py<br/>Multi-Agent"]
    end
    
    subgraph "Agent Initialization"
        ManusAgent["Manus<br/>(ToolCallAgent)"]
        MCPAgent["MCPAgent<br/>(ToolCallAgent)"]
        FlowAgents["DataAnalysis +<br/>Manus"]
    end
    
    subgraph "Tool Collections"
        ManusTools["PythonExecute<br/>BrowserUseTool<br/>StrReplaceEditor<br/>AskHuman<br/>Terminate"]
        MCPTools["MCP Server Tools<br/>(dynamically loaded)"]
        FlowTools["NormalPythonExecute<br/>VisualizationPrepare<br/>DataVisualization"]
    end
    
    MainPy --> ManusAgent
    RunMCP --> MCPAgent
    RunFlow --> FlowAgents
    
    ManusAgent --> ManusTools
    MCPAgent --> MCPTools
    FlowAgents --> FlowTools
```

### Entry Point Comparison

| Entry Point | Primary Agent | Use Case | Key Tools |
|-------------|---------------|----------|-----------|
| `main.py` | `Manus` | General-purpose task automation | Python execution, browser control, file editing |
| `run_mcp.py` | `MCPAgent` | Leveraging external MCP servers | Dynamically loaded from MCP servers |
| `run_flow.py` | `DataAnalysis` + `Manus` | Data analysis and visualization | Data processing, chart generation, multi-agent collaboration |

Sources: [main.py](), [run_mcp.py](), [run_flow.py](), [app/agent/manus.py:1-166]()

## System Components Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command Line Interface"]
        Input["User Task Input"]
    end
    
    subgraph "Agent Layer"
        BaseAgent["BaseAgent<br/>Abstract base class"]
        ToolCallAgent["ToolCallAgent<br/>Tool execution framework"]
        Manus["Manus<br/>General agent"]
        BrowserAgent["BrowserAgent<br/>Web automation"]
        DataAnalysis["DataAnalysis<br/>Data tasks"]
        MCPAgent["MCPAgent<br/>MCP integration"]
    end
    
    subgraph "LLM Integration"
        LLMClass["LLM<br/>Multi-provider client"]
        OpenAIClient["OpenAI API"]
        BedrockAdapter["AWS Bedrock"]
        TokenCounter["TokenCounter<br/>Usage tracking"]
    end
    
    subgraph "Tool Ecosystem"
        ToolCollection["ToolCollection<br/>Tool registry"]
        BaseTool["BaseTool<br/>Abstract interface"]
        ExecutionTools["PythonExecute<br/>Bash<br/>SandboxShell"]
        WebTools["BrowserUseTool<br/>WebSearch<br/>Crawl4ai"]
        DataTools["VisualizationPrepare<br/>DataVisualization"]
        MCPClientTool["MCPClientTool<br/>Remote tool proxy"]
    end
    
    subgraph "Configuration"
        ConfigSingleton["Config<br/>Singleton instance"]
        ConfigToml["config.toml<br/>Settings file"]
    end
    
    subgraph "External Systems"
        MCPServers["MCP Servers<br/>(SSE/STDIO)"]
        DaytonaPlatform["Daytona<br/>Sandbox platform"]
        VMindNode["VMind/VChart<br/>Node.js visualization"]
    end
    
    CLI --> Input
    Input --> Manus
    Input --> BrowserAgent
    Input --> DataAnalysis
    Input --> MCPAgent
    
    BaseAgent --> ToolCallAgent
    ToolCallAgent --> Manus
    ToolCallAgent --> BrowserAgent
    ToolCallAgent --> DataAnalysis
    ToolCallAgent --> MCPAgent
    
    Manus --> LLMClass
    BrowserAgent --> LLMClass
    DataAnalysis --> LLMClass
    MCPAgent --> LLMClass
    
    LLMClass --> OpenAIClient
    LLMClass --> BedrockAdapter
    LLMClass --> TokenCounter
    
    Manus --> ToolCollection
    BrowserAgent --> ToolCollection
    DataAnalysis --> ToolCollection
    
    ToolCollection --> BaseTool
    BaseTool --> ExecutionTools
    BaseTool --> WebTools
    BaseTool --> DataTools
    BaseTool --> MCPClientTool
    
    ConfigToml --> ConfigSingleton
    ConfigSingleton --> LLMClass
    ConfigSingleton --> ToolCollection
    
    MCPClientTool -.-> MCPServers
    ExecutionTools -.-> DaytonaPlatform
    DataTools -.-> VMindNode
```

**Component Responsibilities**

| Layer | Component | File Path | Responsibility |
|-------|-----------|-----------|----------------|
| **Agent** | `BaseAgent` | [app/agent/base.py]() | Memory management, state tracking, run loop |
| | `ToolCallAgent` | [app/agent/toolcall.py:18-251]() | Tool execution framework, think-act cycle |
| | `Manus` | [app/agent/manus.py:18-166]() | General-purpose agent with MCP support |
| **LLM** | `LLM` | [app/llm/llm.py]() | Multi-provider abstraction, message formatting |
| | `TokenCounter` | [app/llm/token_counter.py]() | Token limit enforcement, usage tracking |
| **Tools** | `ToolCollection` | [app/tool/base.py]() | Tool registry, parameter validation, execution |
| | `BaseTool` | [app/tool/base.py]() | Abstract tool interface defining `execute()` |
| **Config** | `Config` | [app/config/config.py]() | Singleton configuration manager |

Sources: [app/agent/base.py](), [app/agent/toolcall.py:1-251](), [app/agent/manus.py:1-166](), [app/llm/llm.py](), [app/tool/base.py](), [app/config/config.py]()

## Key Capabilities

### 1. Python Code Execution

Agents can generate and execute Python code for data processing, file manipulation, and general computation:

```mermaid
graph LR
    Agent["Agent generates<br/>Python code"] --> PythonExecute["PythonExecute tool"]
    PythonExecute --> LocalExec["Local execution"]
    PythonExecute --> SandboxExec["SandboxPython<br/>(isolated environment)"]
    LocalExec --> Result["Execution result<br/>+ stdout/stderr"]
    SandboxExec --> Result
```

Sources: [app/tool/python_execute.py](), [app/tool/sandbox/sb_python.py]()

### 2. Browser Automation

Agents can control browsers through Playwright for web navigation, form filling, and content extraction:

```mermaid
graph LR
    Agent["Agent issues<br/>browser command"] --> BrowserUseTool["BrowserUseTool"]
    BrowserUseTool --> BrowserLib["browser-use library"]
    BrowserLib --> Playwright["Playwright<br/>(browser control)"]
    Playwright --> Screenshot["Screenshot +<br/>page state"]
    Screenshot --> Vision["Vision LLM<br/>processes image"]
    Vision --> Agent
```

Sources: [app/tool/browser_use_tool.py](), [app/agent/browser.py:1-130]()

### 3. MCP Integration

Agents can dynamically connect to Model Context Protocol servers to access remote tools:

```mermaid
graph TB
    Manus["Manus agent"] --> MCPClients["MCPClients<br/>connection manager"]
    MCPClients --> SSE["SSE Transport<br/>(HTTP streaming)"]
    MCPClients --> STDIO["STDIO Transport<br/>(process pipes)"]
    
    SSE --> Server1["MCP Server 1<br/>(HTTP endpoint)"]
    STDIO --> Server2["MCP Server 2<br/>(local process)"]
    
    MCPClients --> ToolMap["Tool map<br/>(server_tool_name → MCPClientTool)"]
    ToolMap --> MCPClientTool["MCPClientTool instances<br/>(proxy to remote tools)"]
```

Sources: [app/tool/mcp/mcp_clients.py](), [app/tool/mcp/mcp_client_tool.py](), [app/agent/manus.py:67-90]()

### 4. Data Visualization Pipeline

Specialized pipeline for data analysis and chart generation using Python → Node.js bridge:

```mermaid
graph LR
    CSV["CSV data"] --> VP["VisualizationPrepare<br/>(Python tool)"]
    VP --> JSON["JSON config<br/>(csvFilePath + description)"]
    JSON --> DV["DataVisualization<br/>(Python spawns Node.js)"]
    DV --> TS["chartVisualize.ts<br/>(TypeScript)"]
    TS --> VMind["VMind library<br/>(AI chart generation)"]
    VMind --> VChart["VChart<br/>(rendering)"]
    VChart --> PNG["PNG/HTML output"]
```

Sources: [app/tool/chart_visualization/visualization_prepare.py](), [app/tool/chart_visualization/data_visualization.py](), [app/tool/chart_visualization/chartVisualize.ts]()

### 5. Sandbox Execution

Isolated execution environments via Daytona platform for untrusted code and browser automation:

```mermaid
graph TB
    SandboxManus["SandboxManus agent"] --> STB["SandboxToolsBase<br/>lifecycle manager"]
    STB --> DaytonaAPI["Daytona API<br/>sandbox creation"]
    
    DaytonaAPI --> Container["Docker container<br/>(isolated environment)"]
    Container --> Supervisord["supervisord<br/>process manager"]
    
    Supervisord --> Chrome["Chrome<br/>(debugging port)"]
    Supervisord --> Workspace["/workspace<br/>(file system)"]
    
    Container --> VNC["VNC access<br/>(port 6080)"]
    Container --> Web["Web preview<br/>(port 8080)"]
```

Sources: [app/tool/sandbox/sandbox_tools_base.py](), [app/agent/sandbox_manus.py](), [app/config/daytona_settings.py]()

## Framework Architecture Principles

### Agent Hierarchy

OpenManus uses inheritance to share functionality across agent types:

```
BaseAgent (abstract)
  ├─ ReActAgent (thought generation)
  │   └─ ToolCallAgent (tool execution framework)
  │       ├─ Manus (general-purpose)
  │       ├─ MCPAgent (MCP-focused)
  │       ├─ BrowserAgent (web automation)
  │       ├─ DataAnalysis (data tasks)
  │       └─ SandboxManus (isolated execution)
```

Sources: [app/agent/base.py](), [app/agent/react.py](), [app/agent/toolcall.py:18-251]()

### Tool Polymorphism

All tools implement the `BaseTool` interface, enabling uniform execution:

```python
# Conceptual interface (actual implementation uses Pydantic)
class BaseTool:
    name: str
    description: str
    parameters: dict
    
    async def execute(**kwargs) -> str | ToolResult
```

The `ToolCollection` class manages tool registration, parameter validation, and execution routing.

Sources: [app/tool/base.py]()

### Configuration Management

The `Config` class implements the singleton pattern with lazy loading from `config/config.toml`:

```mermaid
graph LR
    FirstAccess["First config access"] --> Load["Load config.toml"]
    Load --> Parse["Parse TOML"]
    Parse --> Validate["Pydantic validation"]
    Validate --> Cache["Cache singleton instance"]
    SubsequentAccess["Subsequent accesses"] --> Cache
```

Configuration is organized into domain-specific models: `LLMSettings`, `BrowserSettings`, `SandboxSettings`, `MCPSettings`, etc.

Sources: [app/config/config.py](), [config/config.example.toml]()

## Dependencies and Requirements

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pydantic` | ~2.10.6 | Data validation, settings management |
| `openai` | ~1.66.3 | OpenAI API client |
| `tenacity` | ~9.0.0 | Retry logic for API calls |
| `tiktoken` | ~0.9.0 | Token counting for GPT models |
| `browser-use` | ~0.1.40 | Browser automation library |
| `playwright` | ~1.51.0 | Browser control |
| `mcp` | ~1.5.0 | Model Context Protocol client |
| `boto3` | ~1.37.18 | AWS Bedrock adapter |
| `crawl4ai` | ~0.6.3 | AI-powered web crawling |

### Python Version

OpenManus requires **Python 3.12 or higher** due to modern type hint syntax and async features.

Sources: [requirements.txt:1-43](), [setup.py:43-43]()

## Installation Methods

OpenManus supports two installation approaches:

### Method 1: Conda

```bash
conda create -n open_manus python=3.12
conda activate open_manus
pip install -r requirements.txt
```

### Method 2: UV (Recommended)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
```

The UV method provides faster dependency resolution and installation.

Sources: [README.md:30-89]()

## Quick Start Example

After installation and configuration, run the general-purpose agent:

```bash
python main.py
```

The agent will:
1. Initialize the `Manus` agent with configured tools
2. Connect to any configured MCP servers
3. Prompt for user input
4. Execute the think-act cycle until task completion
5. Clean up resources and exit

For MCP-focused workflows:
```bash
python run_mcp.py
```

For multi-agent data analysis:
```bash
python run_flow.py
```

Sources: [README.md:119-138](), [main.py]()

## Message Flow in Agent Execution

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Agent<br/>(Manus)"
    participant LLM as "LLM<br/>(multi-provider)"
    participant Tool as "Tool<br/>(PythonExecute, etc)"
    participant Memory as "Memory<br/>(conversation history)"
    
    User->>Agent: "Task description"
    Agent->>Memory: Add user message
    
    loop Think-Act Cycle
        Agent->>LLM: Request with messages + tools
        LLM-->>Agent: Response with tool_calls
        Agent->>Memory: Add assistant message
        
        loop For each tool call
            Agent->>Tool: Execute with args
            Tool-->>Agent: ToolResult
            Agent->>Memory: Add tool message
        end
        
        alt Terminate called
            Agent->>Agent: Set state = FINISHED
        end
    end
    
    Agent-->>User: Final result
```

**Message Types in Memory**

| Message Type | Creator | Content |
|--------------|---------|---------|
| `system` | Agent initialization | System prompt defining agent behavior |
| `user` | User input or `next_step_prompt` | Task request or continuation prompt |
| `assistant` | LLM response | Thoughts and tool_calls array |
| `tool` | Tool execution | Tool results, optional base64_image |

Sources: [app/schema/message.py](), [app/agent/toolcall.py:39-129]()

## Special Tools

Certain tools have special handling in the agent lifecycle:

### Terminate Tool

The `Terminate` tool signals task completion and sets `AgentState.FINISHED`:

```python
# app/tool/terminate.py
class Terminate(BaseTool):
    name: str = "terminate"
    # Called when task is complete or cannot proceed
```

When executed, the agent's `_handle_special_tool()` method detects this and ends the think-act cycle.

Sources: [app/tool/terminate.py:1-26](), [app/agent/toolcall.py:210-228]()

### AskHuman Tool

The `AskHuman` tool allows agents to request user input during execution:

```python
# app/tool/ask_human.py
class AskHuman(BaseTool):
    name: str = "ask_human"
    # Prompts user for additional information
```

This enables interactive workflows where the agent needs clarification or approval.

Sources: [app/tool/ask_human.py]()

## Vision Support

OpenManus supports vision-capable LLMs for processing images (e.g., screenshots from browser automation):

```mermaid
graph LR
    BrowserTool["BrowserUseTool<br/>captures screenshot"] --> Base64["Base64 image data"]
    Base64 --> ToolResult["ToolResult with<br/>base64_image field"]
    ToolResult --> Message["Tool message<br/>(added to memory)"]
    Message --> LLM["Vision LLM<br/>(gpt-4o, etc)"]
    LLM --> Analysis["Image analysis<br/>in response"]
```

The vision model is configured separately in `config.toml` under `[llm.vision]`.

Sources: [app/tool/browser_use_tool.py](), [app/schema/message.py](), [config/config.example.toml]()

## Next Steps

This introduction provides a foundation for understanding OpenManus. Continue to:

- [Getting Started](#1.1) for installation and first-time setup
- [System Architecture Overview](#1.2) for detailed component interactions
- [Execution Modes](#1.3) for choosing the right entry point
- [Configuration System](#2) for customizing LLM providers, tools, and behaviors
- [Agent Architecture](#3) for understanding agent types and customization
- [Tool Ecosystem](#5) for available tools and creating custom tools

Sources: All sections above

---

