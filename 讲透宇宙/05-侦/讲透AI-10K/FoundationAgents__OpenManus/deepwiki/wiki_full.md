# Page: Introduction to OpenManus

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [app/config.py](app/config.py)
- [app/tool/chart_visualization/README_ja.md](app/tool/chart_visualization/README_ja.md)
- [app/tool/chart_visualization/README_ko.md](app/tool/chart_visualization/README_ko.md)
- [config/config.example-daytona.toml](config/config.example-daytona.toml)
- [config/config.example-model-jiekouai.toml](config/config.example-model-jiekouai.toml)
- [config/config.example.toml](config/config.example.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides a step-by-step guide for installing and configuring OpenManus, including environment setup and executing your first agent interaction. It covers the essential prerequisites, installation methods, configuration requirements, and initial verification steps needed to get OpenManus running on your system.

For information about the overall system architecture and agent relationships, see [System Overview](#1.2). For detailed configuration options beyond the basic setup, see [Core Configuration](#5.1).

## Prerequisites

OpenManus requires Python 3.12 and has optional dependencies for browser automation. The framework supports multiple LLM providers and includes over 70 Python dependencies for comprehensive AI agent functionality.

### System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.12+ | Core runtime environment |
| Node.js | 18+ (optional) | Chart visualization tools |
| Git | Any recent version | Repository cloning |
| Browser | Chrome/Chromium | Web automation (optional) |

Sources: [README.md:34-89](), [setup.py:43](), [requirements.txt:1-43]()

## Installation Methods

OpenManus supports two installation approaches: conda-based and uv-based environments. The uv method is recommended for faster dependency resolution and better package management.

### Installation Flow Overview

```mermaid
flowchart TD
    START["Start Installation"] --> CHOOSE{"Choose Method"}
    CHOOSE --> CONDA["Method 1: conda"]
    CHOOSE --> UV["Method 2: uv (Recommended)"]
    
    CONDA --> CONDA_ENV["conda create -n open_manus python=3.12"]
    CONDA_ENV --> CONDA_ACTIVATE["conda activate open_manus"]
    CONDA_ACTIVATE --> CLONE1["git clone repository"]
    CLONE1 --> PIP_INSTALL["pip install -r requirements.txt"]
    
    UV --> UV_INSTALL["curl -LsSf https://astral.sh/uv/install.sh | sh"]
    UV_INSTALL --> CLONE2["git clone repository"]
    CLONE2 --> UV_VENV["uv venv --python 3.12"]
    UV_VENV --> UV_ACTIVATE["source .venv/bin/activate"]
    UV_ACTIVATE --> UV_PIP["uv pip install -r requirements.txt"]
    
    PIP_INSTALL --> OPTIONAL["Optional: playwright install"]
    UV_PIP --> OPTIONAL
    OPTIONAL --> CONFIG["Configure config.toml"]
    CONFIG --> READY["Ready to Run"]
```

Sources: [README.md:34-89]()

### Method 1: Conda Environment

```bash
# Create and activate conda environment
conda create -n open_manus python=3.12
conda activate open_manus

# Clone repository
git clone https://github.com/FoundationAgents/OpenManus.git
cd OpenManus

# Install dependencies
pip install -r requirements.txt
```

### Method 2: UV Environment (Recommended)

```bash
# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone repository
git clone https://github.com/FoundationAgents/OpenManus.git
cd OpenManus

# Create and activate virtual environment
uv venv --python 3.12
source .venv/bin/activate  # Unix/macOS
# .venv\Scripts\activate   # Windows

# Install dependencies with uv
uv pip install -r requirements.txt
```

### Optional Browser Automation Setup

```bash
# Install Playwright browsers for web automation
playwright install
```

Sources: [README.md:56-89]()

## Configuration Setup

OpenManus uses a centralized TOML-based configuration system managed by the `Config` singleton class. The configuration file `config/config.toml` drives all system behavior including LLM providers, browser settings, search engines, and optional features like MCP servers and Daytona sandboxes.

### Configuration Loading Process

```mermaid
graph TB
    ConfigFile["config/config.toml"]
    ConfigClass["Config class<br/>(app/config.py)"]
    Singleton["Singleton Instance"]
    
    ConfigFile -->|"tomllib.load()"| ConfigClass
    ConfigClass -->|"Pydantic validation"| AppConfig["AppConfig model"]
    AppConfig --> Singleton
    
    subgraph ConfigSections["Configuration Sections"]
        LLMSettings["LLMSettings<br/>model, api_key, base_url"]
        BrowserSettings["BrowserSettings<br/>headless, proxy"]
        SearchSettings["SearchSettings<br/>engine, fallback_engines"]
        MCPSettings["MCPSettings<br/>server_reference, servers"]
        RunflowSettings["RunflowSettings<br/>use_data_analysis_agent"]
        DaytonaSettings["DaytonaSettings<br/>daytona_api_key"]
    end
    
    Singleton --> LLMSettings
    Singleton --> BrowserSettings
    Singleton --> SearchSettings
    Singleton --> MCPSettings
    Singleton --> RunflowSettings
    Singleton --> DaytonaSettings
```

Sources: [app/config.py:197-329](), [config/config.example.toml:1-114]()

### Configuration File Structure

The configuration system uses inheritance for LLM settings, where specialized configurations override the global defaults.

| Section | Purpose | Required |
|---------|---------|----------|
| `[llm]` | Global LLM settings (model, api_key, base_url) | Yes |
| `[llm.vision]` | Override for vision-capable models | No |
| `[browser]` | Playwright browser settings and proxy | No |
| `[search]` | Search engine selection and fallback order | No |
| `[mcp]` | MCP server reference module | No |
| `[runflow]` | Multi-agent orchestration flags | No |
| `[daytona]` | Daytona sandbox configuration | No |

Sources: [app/config.py:19-191](), [config/config.example.toml:1-114]()

### Basic Configuration Steps

1. **Copy Example Configuration**
```bash
cp config/config.example.toml config/config.toml
```

2. **Configure LLM Provider**

The `[llm]` section configures the primary LLM provider. OpenManus supports multiple provider types through the `api_type` field:

```toml
# OpenAI / Anthropic (default api_type)
[llm]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "YOUR_API_KEY"
max_tokens = 8192
temperature = 0.0
```

Alternative provider examples:

```toml
# Azure OpenAI
[llm]
api_type = "azure"
model = "YOUR_MODEL_NAME"
base_url = "{YOUR_AZURE_ENDPOINT}/openai/deployments/{AZURE_DEPLOYMENT_ID}"
api_key = "AZURE_API_KEY"
api_version = "2024-08-01-preview"
max_tokens = 8096
temperature = 0.0

# Ollama (local)
[llm]
api_type = "ollama"
model = "llama3.2"
base_url = "http://localhost:11434/v1"
api_key = "ollama"
max_tokens = 4096
temperature = 0.0

# AWS Bedrock
[llm]
api_type = "aws"
model = "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
base_url = "bedrock-runtime.us-west-2.amazonaws.com"
api_key = "bear"  # Required but not used
max_tokens = 8192
temperature = 1.0
```

Sources: [config/config.example.toml:1-41]()

3. **Configure Vision Model (Optional)**

The `[llm.vision]` section inherits from `[llm]` but can override settings for vision-capable models used by browser automation tools:

```toml
[llm.vision]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "YOUR_API_KEY"
```

Sources: [config/config.example.toml:43-56](), [app/config.py:236-249]()

4. **Configure Browser Settings (Optional)**

Browser automation tools use Playwright and can be customized:

```toml
[browser]
headless = false           # Show browser UI
disable_security = true    # Allow broader access
chrome_instance_path = ""  # Path to existing Chrome
wss_url = ""              # Connect via WebSocket
cdp_url = ""              # Connect via CDP

# Optional proxy configuration
[browser.proxy]
server = "http://proxy-server:port"
username = "proxy-username"
password = "proxy-password"
```

Sources: [config/config.example.toml:58-78](), [app/config.py:69-92]()

5. **Configure Search Engine (Optional)**

Web search tools support multiple engines with automatic fallback:

```toml
[search]
engine = "Google"                              # Primary engine
fallback_engines = ["DuckDuckGo", "Baidu", "Bing"]  # Fallback order
retry_delay = 60                               # Seconds between retry cycles
max_retries = 3                                # Maximum retry attempts
lang = "en"                                    # Language code
country = "us"                                 # Country code
```

Sources: [config/config.example.toml:80-93](), [app/config.py:39-61]()

6. **Configure Multi-Agent Flow (Optional)**

Enable the `DataAnalysis` agent for data visualization tasks:

```toml
[runflow]
use_data_analysis_agent = true  # Enable DataAnalysis agent
```

**Note**: The DataAnalysis agent requires Node.js 18+ and additional dependencies. See [Chart Visualization Installation](app/tool/chart_visualization/README.md) for setup instructions.

Sources: [README.md:142-149](), [config/config.example.toml:110-114](), [app/config.py:63-66]()

7. **Configure MCP Servers (Optional)**

MCP server connections are defined in `config/mcp.json` (not in config.toml). The toml file only specifies the server module reference:

```toml
[mcp]
server_reference = "app.mcp.server"
```

MCP server definitions go in `config/mcp.json`:

```json
{
  "mcpServers": {
    "local_server": {
      "type": "sse",
      "url": "http://127.0.0.1:8000/sse"
    },
    "stdio_server": {
      "type": "stdio",
      "command": "python",
      "args": ["app/mcp/server.py"]
    }
  }
}
```

Sources: [config/config.example.toml:107-109](), [app/config.py:138-172]()

8. **Configure Daytona Sandbox (Optional)**

For isolated execution environments with VNC access:

```toml
[daytona]
daytona_api_key = "YOUR_DAYTONA_API_KEY"
daytona_server_url = "https://app.daytona.io/api"
daytona_target = "us"                    # "eu" or "us"
sandbox_image_name = "whitezxj/sandbox:0.1.0"
sandbox_entrypoint = "/usr/bin/supervisord -n -c /etc/supervisor/conf.d/supervisord.conf"
VNC_password = "123456"
```

Sources: [config/config.example-daytona.toml:98-106](), [app/config.py:108-125]()

## First Run Verification

OpenManus provides three entry points that instantiate different agent configurations. Each entry point demonstrates specific capabilities and use cases.

### Entry Point Architecture

```mermaid
graph TB
    subgraph EntryPoints["Entry Point Scripts"]
        MainPy["main.py"]
        RunMCP["run_mcp.py"]
        RunFlow["run_flow.py"]
    end
    
    subgraph AgentClasses["Agent Classes"]
        ManusClass["Manus<br/>(app/agent/manus.py)"]
        MCPAgentClass["MCPAgent<br/>(app/agent/mcp.py)"]
        DataAnalysisClass["DataAnalysis<br/>(app/agent/data_analysis.py)"]
    end
    
    subgraph ToolSets["Tool Collections"]
        GeneralTools["Bash, Terminate,<br/>AskHuman, StrReplaceEditor"]
        WebTools["BrowserUseTool,<br/>WebSearch, Crawl4ai"]
        MCPTools["MCPClientTool<br/>(dynamic)"]
        DataTools["PythonExecute,<br/>DataVisualization"]
    end
    
    MainPy -->|"Manus.create()"| ManusClass
    RunMCP -->|"MCPAgent.initialize()"| MCPAgentClass
    RunFlow -->|"creates both"| ManusClass
    RunFlow -->|"if use_data_analysis_agent"| DataAnalysisClass
    
    ManusClass --> GeneralTools
    ManusClass --> WebTools
    ManusClass --> MCPTools
    
    MCPAgentClass --> MCPTools
    MCPAgentClass --> GeneralTools
    
    DataAnalysisClass --> DataTools
    DataAnalysisClass --> GeneralTools
```

Sources: [README.md:119-138]()

### Mode 1: General Purpose Agent (main.py)

```bash
python main.py
```

**What it does**: Launches a `Manus` agent instance with comprehensive tool capabilities including:
- Command execution via `Bash` tool
- Web automation via `BrowserUseTool` (browser-use library integration)
- Web search via `WebSearch` (multi-engine with fallback)
- File editing via `StrReplaceEditor`
- Human interaction via `AskHuman`
- Optional MCP tools if MCP servers are configured

**Agent initialization**: The script calls `Manus.create()` which:
1. Loads configuration from `Config` singleton
2. Initializes LLM with specified provider
3. Creates `ToolCollection` with general-purpose tools
4. Connects to configured MCP servers (if any)
5. Sets up browser context helper for screenshots

**Use case**: General-purpose task automation, research, web interaction, and file manipulation.

Sources: [README.md:122-125]()

### Mode 2: MCP Protocol Integration (run_mcp.py)

```bash
python run_mcp.py
```

**What it does**: Launches an `MCPAgent` instance focused on Model Context Protocol integration:
- Dynamically discovers tools from configured MCP servers
- Creates `MCPClientTool` proxies for remote tool invocation
- Refreshes tool list every 5 steps to detect server-side changes
- Includes basic `Terminate` tool for completion signaling

**Agent initialization**: The script calls `MCPAgent.initialize()` which:
1. Loads MCP server configurations from `config/mcp.json`
2. Connects to servers via SSE or stdio transport
3. Queries `list_tools()` from each server
4. Creates proxy tools with sanitized names (prefixed with `mcp_{server_id}_`)
5. Maintains `ClientSession` objects for RPC calls

**Use case**: Integrating with external tools and services through the MCP protocol, leveraging remote capabilities without local installation.

Sources: [README.md:129-132]()

### Mode 3: Multi-Agent Orchestration (run_flow.py)

```bash
python run_flow.py
```

**What it does**: Launches a multi-agent workflow system that can coordinate specialized agents:
- Always creates a `Manus` agent for general tasks
- Optionally creates a `DataAnalysis` agent if `use_data_analysis_agent = true` in config
- Routes tasks to appropriate agents based on capabilities
- Handles agent-to-agent communication and result aggregation

**Agent initialization**: The script:
1. Checks `Config().run_flow_config.use_data_analysis_agent` flag
2. Creates `Manus.create()` for general tasks
3. If enabled, creates `DataAnalysis` agent with:
   - `PythonExecute` for code execution
   - `VisualizationPrepare` for data preparation
   - `DataVisualization` for chart generation (requires Node.js)
4. Routes user requests to appropriate agent

**Use case**: Complex workflows requiring multiple specialized agents, particularly tasks involving both general automation and data visualization.

**Important**: Requires Node.js 18+ installation and npm dependencies if using `DataAnalysis` agent. See [Chart Visualization Setup](app/tool/chart_visualization/README.md).

Sources: [README.md:134-149]()

### Running Your First Agent

1. **Start with basic mode**:
```bash
python main.py
```

2. **Enter a simple request** when prompted:
```
Please help me search for "Python 3.12 new features" and summarize the results.
```

3. **Observe the agent's execution**:
   - The agent will use `think()` to determine which tools to call
   - LLM generates tool calls based on available tools
   - Tools execute via `ToolCollection.execute()`
   - Results are stored in conversational memory
   - Process repeats until task completion or `Terminate` tool is called

4. **Check the output**: The agent will display its reasoning, tool calls, and final results in the terminal.

Sources: [README.md:119-138]()

## Verification Checklist

After installation and configuration, verify your setup with these steps:

### 1. Python Environment
```bash
python --version  # Should show Python 3.12.x
```

### 2. Core Dependencies
```bash
# Test critical imports
python -c "import openai, anthropic, browser_use, playwright; print('Core dependencies OK')"
```

### 3. Configuration File
```bash
# Verify config.toml exists and is readable
ls -la config/config.toml

# Test configuration loading
python -c "from app.config import config; print(f'LLM model: {config.llm[\"default\"].model}')"
```

### 4. Optional: Browser Automation
```bash
# Check Playwright installation
playwright --version

# Verify browser binaries are installed
python -c "from playwright.sync_api import sync_playwright; sync_playwright().start().chromium.launch(); print('Browser OK')"
```

### 5. Optional: Node.js (for DataAnalysis agent)
```bash
# Check Node.js version
node --version  # Should show v18.x or higher

# Verify chart visualization dependencies
cd app/tool/chart_visualization && npm list
```

### 6. Test Agent Execution
```bash
# Run a simple test with main.py
python main.py
# When prompted, enter: "What is 2+2? Then terminate."
# Expected: Agent uses internal reasoning, potentially calls tools, and provides answer
```

### 7. Verify Configuration Loading

Expected output when configuration loads successfully:
- No errors about missing API keys
- Correct model name displayed during initialization
- No warnings about invalid configuration sections

If you see errors, check:
- API keys are correctly set in `config.toml`
- TOML syntax is valid (no missing quotes, brackets)
- Required fields are present (`model`, `base_url`, `api_key`)

Sources: [app/config.py:197-372]()

## Next Steps

Once OpenManus is successfully installed and configured:

- Review [System Overview](#1.2) to understand the agent architecture
- Explore [Execution Modes](#1.3) for detailed mode comparisons  
- Configure additional LLM providers in [LLM Configuration](#5.2)
- Learn about extending the system in [Extending OpenManus](#6.3)
- Set up data visualization tools following [Chart Visualization README](app/tool/chart_visualization/README.md)

For development environment setup including Node.js dependencies for chart visualization, see [Development Environment](#6.1).

Sources: [README.md:1-197](), [app/tool/chart_visualization/README_ja.md:1-115]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [app/agent/base.py](app/agent/base.py)
- [app/agent/browser.py](app/agent/browser.py)
- [app/agent/manus.py](app/agent/manus.py)
- [app/agent/toolcall.py](app/agent/toolcall.py)
- [app/bedrock.py](app/bedrock.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/__init__.py](app/tool/__init__.py)
- [app/tool/base.py](app/tool/base.py)
- [app/tool/chart_visualization/README_ja.md](app/tool/chart_visualization/README_ja.md)
- [app/tool/chart_visualization/README_ko.md](app/tool/chart_visualization/README_ko.md)
- [app/tool/crawl4ai.py](app/tool/crawl4ai.py)
- [app/tool/terminate.py](app/tool/terminate.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of OpenManus's system architecture, including the agent hierarchy, tool ecosystem, LLM integration, and execution model. It describes how the major components interact to enable AI agents to perform tasks using tools.

For specific configuration details, see [Configuration System](#2). For individual agent implementations, see [Agent Architecture](#3). For tool development, see [Tool Ecosystem](#5). For MCP protocol integration, see [MCP (Model Context Protocol)](#6).

---

## Core Architectural Patterns

OpenManus is built on four foundational design patterns:

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **Inheritance Hierarchy** | `BaseAgent` → `ReActAgent` → `ToolCallAgent` → specialized agents | Enables code reuse and specialization through layered abstraction |
| **Async Execution** | All agent and tool operations use `async`/`await` | Supports concurrent operations and non-blocking I/O |
| **Singleton Configuration** | `Config` class with lazy loading | Ensures consistent configuration across all components |
| **Plugin Architecture** | `BaseTool` interface with `ToolCollection` | Allows dynamic tool registration and execution |

**Sources:** [app/agent/base.py:13-197](), [app/agent/toolcall.py:18-251](), [app/tool/base.py:78-182]()

---

## Component Hierarchy

OpenManus organizes its components into a clear hierarchy that separates concerns and enables extensibility:

```mermaid
graph TB
    subgraph "Entry Points"
        MainPy["main.py"]
        RunMCP["run_mcp.py"]
        RunFlow["run_flow.py"]
    end
    
    subgraph "Agent Layer"
        BaseAgent["BaseAgent<br/>(abstract base)"]
        ReActAgent["ReActAgent<br/>(think-act cycle)"]
        ToolCallAgent["ToolCallAgent<br/>(tool execution)"]
        
        Manus["Manus<br/>(general purpose)"]
        MCPAgent["MCPAgent<br/>(MCP tools)"]
        BrowserAgent["BrowserAgent<br/>(web automation)"]
        DataAnalysis["DataAnalysis<br/>(data tasks)"]
        SandboxManus["SandboxManus<br/>(isolated execution)"]
    end
    
    subgraph "Support Systems"
        Memory["Memory<br/>(message storage)"]
        LLM["LLM<br/>(multi-provider)"]
        ToolCollection["ToolCollection<br/>(tool registry)"]
        Config["Config<br/>(singleton)"]
    end
    
    subgraph "Tool Layer"
        BaseTool["BaseTool<br/>(abstract)"]
        PythonExecute["PythonExecute"]
        BrowserUseTool["BrowserUseTool"]
        MCPClientTool["MCPClientTool"]
        WebSearch["WebSearch"]
    end
    
    MainPy --> Manus
    RunMCP --> MCPAgent
    RunFlow --> DataAnalysis
    
    BaseAgent -.inherits.- ReActAgent
    ReActAgent -.inherits.- ToolCallAgent
    ToolCallAgent -.inherits.- Manus
    ToolCallAgent -.inherits.- MCPAgent
    ToolCallAgent -.inherits.- BrowserAgent
    ToolCallAgent -.inherits.- DataAnalysis
    ToolCallAgent -.inherits.- SandboxManus
    
    BaseAgent --> Memory
    BaseAgent --> LLM
    ToolCallAgent --> ToolCollection
    
    BaseTool -.inherits.- PythonExecute
    BaseTool -.inherits.- BrowserUseTool
    BaseTool -.inherits.- MCPClientTool
    BaseTool -.inherits.- WebSearch
    
    ToolCollection --> BaseTool
    
    LLM --> Config
    Manus --> Config
```

**Class Hierarchy Overview:**

```mermaid
classDiagram
    BaseAgent <|-- ReActAgent
    ReActAgent <|-- ToolCallAgent
    ToolCallAgent <|-- Manus
    ToolCallAgent <|-- BrowserAgent
    ToolCallAgent <|-- DataAnalysis
    ToolCallAgent <|-- MCPAgent
    ToolCallAgent <|-- SandboxManus
    
    class BaseAgent {
        +str name
        +LLM llm
        +Memory memory
        +AgentState state
        +int max_steps
        +run(request) str
        +step()* str
    }
    
    class ReActAgent {
        +think() bool
        +act() str
    }
    
    class ToolCallAgent {
        +ToolCollection available_tools
        +List~ToolCall~ tool_calls
        +execute_tool(command) str
        +cleanup()
    }
    
    class Manus {
        +MCPClients mcp_clients
        +BrowserContextHelper browser_context_helper
        +connect_mcp_server()
    }
    
    class BrowserAgent {
        +BrowserContextHelper browser_context_helper
    }
```

**Sources:** [app/agent/base.py:13-197](), [app/agent/toolcall.py:18-251](), [app/agent/manus.py:18-166](), [app/agent/browser.py:87-130]()

---

## Execution Model

OpenManus agents follow a **think-act cycle** pattern implemented across the agent hierarchy:

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Agent.run()"
    participant Think as "think()"
    participant LLM as "LLM.ask_tool()"
    participant Act as "act()"
    participant Tools as "ToolCollection"
    participant Memory
    
    User->>Agent: Initial request
    Agent->>Memory: Add user message
    
    loop Step 1 to max_steps
        Agent->>Think: Process state
        Think->>Memory: Add next_step_prompt
        Think->>LLM: messages + available_tools
        LLM-->>Think: tool_calls + reasoning
        Think->>Memory: Add assistant message
        
        alt Tool calls exist
            Think-->>Agent: Continue (true)
            Agent->>Act: Execute tools
            loop For each tool_call
                Act->>Tools: execute(name, args)
                Tools-->>Act: ToolResult
                Act->>Memory: Add tool message
            end
        else No tool calls
            Think-->>Agent: Stop (false)
        end
        
        alt Terminate called
            Agent->>Agent: Set state=FINISHED
        end
    end
    
    Agent-->>User: Final result
```

### Key Methods

| Method | Location | Responsibility |
|--------|----------|---------------|
| `run()` | [app/agent/base.py:116-154]() | Main execution loop, manages state transitions |
| `step()` | [app/agent/react.py]() | Single iteration combining think + act |
| `think()` | [app/agent/toolcall.py:39-129]() | Query LLM with tools, get next actions |
| `act()` | [app/agent/toolcall.py:131-164]() | Execute tool calls and collect results |
| `execute_tool()` | [app/agent/toolcall.py:166-208]() | Single tool execution with error handling |

### State Management

Agents use the `AgentState` enum to track execution status:

```python
class AgentState(str, Enum):
    IDLE = "IDLE"          # Ready to start
    RUNNING = "RUNNING"    # Actively executing
    FINISHED = "FINISHED"  # Task completed
    ERROR = "ERROR"        # Encountered error
```

**Sources:** [app/agent/base.py:116-154](), [app/agent/toolcall.py:39-208](), [app/schema.py:32-38]()

---

## LLM Integration Layer

The `LLM` class provides a unified interface to multiple LLM providers with built-in token management and retry logic:

```mermaid
graph TB
    subgraph "LLM Interface"
        LLMClass["LLM<br/>(singleton per config)"]
        Methods["ask()<br/>ask_with_images()<br/>ask_tool()"]
        TokenCounter["TokenCounter<br/>(usage tracking)"]
    end
    
    subgraph "Provider Adapters"
        OpenAI["AsyncOpenAI<br/>(OpenAI/Azure)"]
        Bedrock["BedrockClient<br/>(AWS adapter)"]
    end
    
    subgraph "Message Processing"
        FormatMessages["format_messages()<br/>(OpenAI format)"]
        ImageSupport["Image support<br/>(multimodal models)"]
        ToolFormat["Tool calling<br/>(function format)"]
    end
    
    LLMClass --> TokenCounter
    LLMClass --> Methods
    Methods --> FormatMessages
    FormatMessages --> ImageSupport
    FormatMessages --> ToolFormat
    
    LLMClass --> OpenAI
    LLMClass --> Bedrock
    
    OpenAI -.-> API1["api.openai.com"]
    OpenAI -.-> API2["Azure OpenAI"]
    Bedrock -.-> API3["AWS Bedrock"]
```

### Provider Configuration

The system determines which provider to use based on the `api_type` field in configuration:

| `api_type` | Client Class | Models Supported |
|------------|--------------|------------------|
| `"default"` or `"openai"` | `AsyncOpenAI` | GPT-4, GPT-4o, GPT-3.5 |
| `"azure"` | `AsyncAzureOpenAI` | Azure-hosted OpenAI models |
| `"aws"` | `BedrockClient` | Claude, other Bedrock models |

### Token Management

The `TokenCounter` class ([app/llm.py:45-172]()) calculates token usage for:
- Text content using `tiktoken`
- Images based on dimensions and detail level
- Tool definitions
- Message metadata

Token limits are enforced via `max_input_tokens` to prevent exceeding context windows.

**Sources:** [app/llm.py:174-228](), [app/llm.py:45-172](), [app/bedrock.py:37-335]()

---

## Tool System Architecture

Tools follow a consistent interface pattern that enables dynamic discovery and execution:

```mermaid
graph TB
    subgraph "Tool Interface"
        BaseTool["BaseTool<br/>(abstract)"]
        Properties["name: str<br/>description: str<br/>parameters: dict"]
        Methods["execute(**kwargs)*<br/>to_param()<br/>__call__()"]
    end
    
    subgraph "Tool Management"
        ToolCollection["ToolCollection"]
        Registry["tool_map: Dict[str, BaseTool]"]
        Operations["add_tools()<br/>get_tool()<br/>execute()<br/>to_params()"]
    end
    
    subgraph "Result Handling"
        ToolResult["ToolResult"]
        Fields["output: Any<br/>error: str<br/>base64_image: str<br/>system: str"]
    end
    
    subgraph "Tool Categories"
        Execution["PythonExecute<br/>Bash<br/>SandboxShell"]
        Web["BrowserUseTool<br/>WebSearch<br/>Crawl4ai"]
        Integration["MCPClientTool<br/>AskHuman<br/>Terminate"]
        Data["VisualizationPrepare<br/>DataVisualization"]
    end
    
    BaseTool --> Properties
    BaseTool --> Methods
    BaseTool -.implements.- Execution
    BaseTool -.implements.- Web
    BaseTool -.implements.- Integration
    BaseTool -.implements.- Data
    
    ToolCollection --> Registry
    ToolCollection --> Operations
    Registry --> BaseTool
    
    Methods --> ToolResult
    ToolResult --> Fields
```

### Tool Parameter Format

All tools expose their interface using OpenAI function calling format:

```python
{
    "type": "function",
    "function": {
        "name": "python_execute",
        "description": "Execute Python code...",
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", ...}
            },
            "required": ["code"]
        }
    }
}
```

### ToolCollection Registry

The `ToolCollection` class ([app/tool/tool_collection.py]()) maintains a registry mapping tool names to instances:

```python
class ToolCollection:
    tools: List[BaseTool]
    tool_map: Dict[str, BaseTool]  # name -> instance
    
    def execute(self, name: str, tool_input: dict) -> ToolResult:
        tool = self.tool_map[name]
        return await tool.execute(**tool_input)
```

**Sources:** [app/tool/base.py:78-182](), [app/tool/base.py:38-76](), [app/tool/__init__.py:1-24]()

---

## MCP Integration Architecture

OpenManus supports the Model Context Protocol (MCP) as both a **client** (consuming remote tools) and a **server** (exposing local tools):

```mermaid
graph TB
    subgraph "OpenManus as MCP Client"
        Manus["Manus Agent"]
        MCPClients["MCPClients<br/>(connection manager)"]
        
        subgraph "Connection State"
            Sessions["sessions:<br/>Dict[server_id, ClientSession]"]
            ExitStacks["exit_stacks:<br/>Dict[server_id, AsyncExitStack]"]
        end
        
        subgraph "Transport Protocols"
            SSE["SSETransport<br/>(HTTP)"]
            STDIO["StdioTransport<br/>(process)"]
        end
        
        ToolMap["tools: List[MCPClientTool]"]
    end
    
    subgraph "External MCP Servers"
        Server1["MCP Server 1<br/>(STDIO)"]
        Server2["MCP Server 2<br/>(SSE)"]
    end
    
    subgraph "OpenManus as MCP Server"
        MCPServer["MCPServer<br/>(FastMCP)"]
        ExposedTools["Bash<br/>BrowserUseTool<br/>StrReplaceEditor<br/>Terminate"]
    end
    
    Manus --> MCPClients
    MCPClients --> Sessions
    MCPClients --> ExitStacks
    MCPClients --> ToolMap
    
    MCPClients --> SSE
    MCPClients --> STDIO
    
    SSE -.->|HTTP/SSE| Server2
    STDIO -.->|stdin/stdout| Server1
    
    ToolMap -.->|proxy calls| Server1
    ToolMap -.->|proxy calls| Server2
    
    MCPServer --> ExposedTools
    MCPServer -.->|exposes to| Server1
```

### MCPClientTool Proxy Pattern

Each remote tool is wrapped in an `MCPClientTool` instance that proxies calls to the MCP server:

```python
class MCPClientTool(BaseTool):
    name: str = "mcp_{server_id}_{original_name}"
    server_id: str
    tool_name: str
    session: ClientSession
    
    async def execute(self, **kwargs) -> ToolResult:
        # Forward to remote server via session
        result = await self.session.call_tool(
            name=self.tool_name,
            arguments=kwargs
        )
        return ToolResult(output=result.content)
```

### Connection Lifecycle

MCP connections are managed through the `MCPClients` class:

| Method | Purpose |
|--------|---------|
| `connect_sse(url, server_id)` | Establish HTTP/SSE connection |
| `connect_stdio(command, args, server_id)` | Launch subprocess connection |
| `disconnect(server_id)` | Close connections and cleanup |
| `refresh_tools()` | Update tool list from all servers |

**Sources:** [app/tool/mcp/mcp_clients.py](), [app/tool/mcp/mcp_client_tool.py](), [app/agent/manus.py:67-138]()

---

## Configuration System

Configuration follows a **singleton pattern** with lazy loading and Pydantic validation:

```mermaid
graph TB
    subgraph "Configuration Files"
        ConfigToml["config.toml"]
        ExampleToml["config.example.toml<br/>(fallback)"]
        MCPJson["mcp.json<br/>(server definitions)"]
    end
    
    subgraph "Config Singleton"
        ConfigClass["Config<br/>(singleton instance)"]
        
        subgraph "Settings Models"
            LLMSettings["LLMSettings<br/>(nested dict)"]
            BrowserSettings["BrowserSettings"]
            SandboxSettings["SandboxSettings"]
            DaytonaSettings["DaytonaSettings"]
            MCPSettings["MCPSettings"]
        end
    end
    
    subgraph "Runtime Access"
        Agents["Agents"]
        Tools["Tools"]
        LLMClass["LLM Class"]
    end
    
    ConfigToml -.->|loaded by| ConfigClass
    ExampleToml -.->|fallback| ConfigClass
    MCPJson -.->|loaded by| MCPSettings
    
    ConfigClass --> LLMSettings
    ConfigClass --> BrowserSettings
    ConfigClass --> SandboxSettings
    ConfigClass --> DaytonaSettings
    ConfigClass --> MCPSettings
    
    Agents -.->|import config| ConfigClass
    Tools -.->|import config| ConfigClass
    LLMClass -.->|import config| ConfigClass
```

### Config Access Pattern

The singleton is accessed via import:

```python
from app.config import config

# Access nested configuration
llm_config = config.llm["default"]
browser_config = config.browser
sandbox_config = config.sandbox

# Multi-provider LLM support
vision_config = config.llm.get("vision", config.llm["default"])
```

### Configuration Models

| Model Class | Location | Purpose |
|------------|----------|---------|
| `LLMSettings` | [app/config.py]() | API keys, models, provider settings |
| `BrowserSettings` | [app/config.py]() | Playwright configuration |
| `SandboxSettings` | [app/config.py]() | Docker/Daytona settings |
| `MCPSettings` | [app/config.py]() | MCP server connections |
| `RunflowSettings` | [app/config.py]() | Multi-agent orchestration |

**Sources:** [app/config.py](), [README.md:91-117]()

---

## Data Flow Overview

The following diagram illustrates how data flows through OpenManus from user input to final output:

```mermaid
flowchart TD
    UserInput["User Input"]
    
    subgraph "Agent Processing"
        Memory["Memory<br/>(Message history)"]
        Think["think()<br/>(LLM reasoning)"]
        ToolSelection["Tool Selection<br/>(ToolChoice logic)"]
        Act["act()<br/>(Tool execution)"]
    end
    
    subgraph "LLM Layer"
        LLMRequest["LLM.ask_tool()"]
        TokenCount["Token counting"]
        Provider["Provider API<br/>(OpenAI/Azure/Bedrock)"]
    end
    
    subgraph "Tool Execution"
        ToolCollection["ToolCollection.execute()"]
        ToolLogic["Tool.execute()"]
        ExternalSystems["External Systems<br/>(Browser/Sandbox/MCP)"]
    end
    
    subgraph "Result Processing"
        ToolResult["ToolResult"]
        MemoryUpdate["Update Memory"]
        StateCheck["Check State<br/>(FINISHED?)"]
    end
    
    UserInput --> Memory
    Memory --> Think
    Think --> LLMRequest
    LLMRequest --> TokenCount
    TokenCount --> Provider
    Provider --> ToolSelection
    
    ToolSelection -->|Has tool_calls| Act
    ToolSelection -->|No tool_calls| StateCheck
    
    Act --> ToolCollection
    ToolCollection --> ToolLogic
    ToolLogic -->|May call| ExternalSystems
    ExternalSystems --> ToolResult
    ToolLogic --> ToolResult
    
    ToolResult --> MemoryUpdate
    MemoryUpdate --> Memory
    MemoryUpdate --> StateCheck
    
    StateCheck -->|Continue| Think
    StateCheck -->|Done| FinalOutput["Final Output"]
```

### Message Format

Messages follow the OpenAI chat format with extensions for images and tool calls:

```python
class Message(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: Optional[str]
    tool_calls: Optional[List[ToolCall]]  # Assistant only
    tool_call_id: Optional[str]           # Tool only
    base64_image: Optional[str]           # Multimodal
```

### Memory Management

The `Memory` class ([app/schema.py:159-188]()) maintains conversation history with automatic truncation:

```python
class Memory(BaseModel):
    messages: List[Message]
    max_messages: int = 100  # Sliding window
    
    def add_message(self, message: Message):
        self.messages.append(message)
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
```

**Sources:** [app/schema.py:54-157](), [app/schema.py:159-188](), [app/agent/toolcall.py:131-208]()

---

## Extension Points

OpenManus provides several extension points for customization:

### 1. Custom Agents

Extend `ToolCallAgent` to create specialized agents:

```python
class MyAgent(ToolCallAgent):
    name: str = "my_agent"
    system_prompt: str = "Custom prompt..."
    available_tools: ToolCollection = ToolCollection(
        # Custom tool selection
    )
```

**Reference:** [app/agent/toolcall.py:18-251]()

### 2. Custom Tools

Implement `BaseTool` for new capabilities:

```python
class MyTool(BaseTool):
    name: str = "my_tool"
    description: str = "Tool description"
    parameters: dict = {...}
    
    async def execute(self, **kwargs) -> ToolResult:
        # Implementation
        return ToolResult(output=result)
```

**Reference:** [app/tool/base.py:78-182]()

### 3. Custom LLM Providers

Add support for new providers by implementing the client interface expected by the `LLM` class.

**Reference:** [app/llm.py:174-767]()

---

## Summary

OpenManus's architecture is built on these key principles:

1. **Hierarchical Design**: Clear separation between base functionality, reactive logic, and specialized implementations
2. **Async-First**: All I/O operations use async/await for efficient concurrent execution
3. **Plugin Architecture**: Tools and agents can be added dynamically without modifying core code
4. **Multi-Provider Support**: Abstraction layer enables switching between LLM providers
5. **Protocol Integration**: Native MCP support for interoperability with external tools

The system's modularity enables developers to extend functionality by implementing standard interfaces (`BaseTool`, `ToolCallAgent`) while relying on the framework's execution model, configuration management, and LLM integration.

**Sources:** All sections above

---

# Page: Execution Modes

# Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [app/agent/data_analysis.py](app/agent/data_analysis.py)
- [app/agent/mcp.py](app/agent/mcp.py)
- [app/mcp/__init__.py](app/mcp/__init__.py)
- [app/mcp/server.py](app/mcp/server.py)
- [app/prompt/planning.py](app/prompt/planning.py)
- [app/tool/chart_visualization/README_ja.md](app/tool/chart_visualization/README_ja.md)
- [app/tool/chart_visualization/README_ko.md](app/tool/chart_visualization/README_ko.md)
- [app/tool/chart_visualization/__init__.py](app/tool/chart_visualization/__init__.py)
- [app/tool/mcp.py](app/tool/mcp.py)
- [app/tool/tool_collection.py](app/tool/tool_collection.py)
- [config/mcp.example.json](config/mcp.example.json)
- [main.py](main.py)
- [run_flow.py](run_flow.py)
- [run_mcp.py](run_mcp.py)

</details>



OpenManus provides three distinct execution modes designed for different use cases and agent configurations. This document covers the entry points, configuration options, and architectural patterns for each execution mode.

For detailed information about specific agents, see [Agent Architecture](#2). For tool configuration and integration, see [Tool Ecosystem](#3).

## Overview

OpenManus supports three primary execution modes, each with distinct entry points and capabilities:

```mermaid
graph TB
    subgraph "Execution Modes"
        MAIN["main.py<br/>General Agent Mode"]
        MCP["run_mcp.py<br/>MCP Integration Mode"] 
        FLOW["run_flow.py<br/>Multi-Agent Flow Mode"]
    end
    
    subgraph "Agent Types"
        MANUS["Manus Agent<br/>General Purpose"]
        MCP_AGENT["MCPAgent<br/>Protocol Integration"]
        DATA_AGENT["DataAnalysis Agent<br/>Specialized Analysis"]
    end
    
    subgraph "Execution Patterns"
        SINGLE["Single Agent<br/>Direct Execution"]
        PROTOCOL["Protocol-Based<br/>Remote Tools"]
        MULTI["Multi-Agent<br/>Coordinated Flow"]
    end
    
    MAIN --> MANUS
    MCP --> MCP_AGENT
    FLOW --> MANUS
    FLOW --> DATA_AGENT
    
    MANUS --> SINGLE
    MCP_AGENT --> PROTOCOL
    DATA_AGENT --> MULTI
```

Sources: [README.md:120-138](), [run_mcp.py:1-116](), [run_flow.py:1-53]()

## General Agent Mode

The general agent mode provides direct access to the primary `Manus` agent through the `main.py` entry point. This mode offers the most straightforward interaction pattern for general-purpose tasks.

### Execution Pattern

```bash
python main.py
```

The general mode instantiates a single `Manus` agent with full access to the standard tool collection, including browser automation, web search, and system interaction capabilities.

### Architecture

```mermaid
graph TB
    subgraph "main.py Execution Flow"
        ENTRY["main.py"]
        MANUS_INST["Manus()<br/>Agent Instance"]
        TOOL_COLLECTION["ToolCollection<br/>Browser, Search, etc."]
        USER_INPUT["User Input<br/>Terminal Prompt"]
        LLM_INTEGRATION["LLM Integration<br/>Multi-Provider Support"]
    end
    
    ENTRY --> MANUS_INST
    MANUS_INST --> TOOL_COLLECTION
    MANUS_INST --> USER_INPUT
    MANUS_INST --> LLM_INTEGRATION
    
    TOOL_COLLECTION --> BROWSER_TOOL["BrowserUseTool"]
    TOOL_COLLECTION --> SEARCH_TOOL["WebSearch"]
    TOOL_COLLECTION --> BASH_TOOL["Bash"]
```

### Key Characteristics

| Aspect | Configuration |
|--------|---------------|
| **Agent Type** | `Manus` from `app.agent.manus` |
| **Tool Access** | Full standard tool collection |
| **Interaction** | Direct terminal input/output |
| **Concurrency** | Single agent execution |
| **Configuration** | Global `config.toml` settings |

Sources: [README.md:124-127](), [app/agent/manus.py]()

## MCP Integration Mode

The MCP (Model Context Protocol) integration mode enables connection to external MCP servers, providing access to remote tools and services through standardized protocol communication.

### Execution Pattern

```bash
python run_mcp.py [--connection stdio|sse] [--interactive] [--prompt "text"]
```

### Command Line Options

The `MCPRunner` class in `run_mcp.py` supports multiple execution patterns:

| Option | Description | Default |
|--------|-------------|---------|
| `--connection` | Transport type: `stdio` or `sse` | `stdio` |
| `--server-url` | URL for SSE connections | `http://127.0.0.1:8000/sse` |
| `--interactive` | Interactive mode with continuous input | Single prompt |
| `--prompt` | Execute single prompt and exit | Interactive input |

### Transport Mechanisms

```mermaid
graph TB
    subgraph "MCP Transport Layer"
        MCP_RUNNER["MCPRunner<br/>run_mcp.py"]
        MCP_AGENT["MCPAgent<br/>app/agent/mcp.py"]
        MCP_CLIENTS["MCPClients<br/>app/tool/mcp.py"]
    end
    
    subgraph "Transport Types"
        STDIO["stdio_client<br/>Process Communication"]
        SSE["sse_client<br/>Server-Sent Events"]
    end
    
    subgraph "MCP Servers"
        LOCAL_SERVER["Local MCP Server<br/>mcp.server"]
        REMOTE_SERVER["Remote MCP Server<br/>External Service"]
    end
    
    MCP_RUNNER --> MCP_AGENT
    MCP_AGENT --> MCP_CLIENTS
    MCP_CLIENTS --> STDIO
    MCP_CLIENTS --> SSE
    
    STDIO --> LOCAL_SERVER
    SSE --> REMOTE_SERVER
```

### Connection Initialization

The `MCPAgent.initialize()` method handles connection setup based on transport type:

**STDIO Connection:**
- Command: `sys.executable`
- Args: `["-m", server_reference]`
- Used for local MCP server processes

**SSE Connection:**
- URL-based connection to remote servers
- HTTP/SSE transport layer
- Used for distributed MCP services

### Tool Discovery and Management

The MCP mode implements dynamic tool discovery through the `MCPClients` class:

```mermaid
sequenceDiagram
    participant MCPAgent
    participant MCPClients
    participant MCPServer
    participant ToolCollection
    
    MCPAgent->>MCPClients: connect_stdio/connect_sse
    MCPClients->>MCPServer: initialize connection
    MCPServer-->>MCPClients: session established
    MCPClients->>MCPServer: list_tools()
    MCPServer-->>MCPClients: available tools
    MCPClients->>ToolCollection: create MCPClientTool instances
    MCPClients-->>MCPAgent: tools available
    MCPAgent->>MCPAgent: refresh_tools() every 5 steps
```

Sources: [run_mcp.py:11-116](), [app/agent/mcp.py:13-186](), [app/tool/mcp.py:37-195]()

## Multi-Agent Flow Mode

The multi-agent flow mode orchestrates multiple specialized agents through the `FlowFactory` system, enabling complex task decomposition and collaborative execution.

### Execution Pattern

```bash
python run_flow.py
```

### Agent Configuration

The flow mode supports configurable agent selection through `config.toml`:

```toml
[runflow]
use_data_analysis_agent = true  # Enable DataAnalysis agent
```

### Flow Architecture

```mermaid
graph TB
    subgraph "Flow Execution System"
        FLOW_ENTRY["run_flow.py"]
        FLOW_FACTORY["FlowFactory<br/>app/flow/flow_factory.py"]
        PLANNING_FLOW["PlanningFlow<br/>FlowType.PLANNING"]
    end
    
    subgraph "Agent Instances"
        MANUS_FLOW["Manus Agent<br/>General Purpose"]
        DATA_ANALYSIS["DataAnalysis Agent<br/>Optional, Config-Driven"]
    end
    
    subgraph "Specialized Tools"
        PYTHON_EXEC["NormalPythonExecute"]
        VIZ_PREPARE["VisualizationPrepare"]
        DATA_VIZ["DataVisualization"]
        TERMINATE["Terminate"]
    end
    
    FLOW_ENTRY --> FLOW_FACTORY
    FLOW_FACTORY --> PLANNING_FLOW
    PLANNING_FLOW --> MANUS_FLOW
    PLANNING_FLOW --> DATA_ANALYSIS
    
    DATA_ANALYSIS --> PYTHON_EXEC
    DATA_ANALYSIS --> VIZ_PREPARE
    DATA_ANALYSIS --> DATA_VIZ
    DATA_ANALYSIS --> TERMINATE
```

### Agent Instantiation Logic

The `run_flow()` function implements conditional agent loading:

1. **Default Agents**: `Manus` agent always included
2. **Conditional Agents**: `DataAnalysis` agent loaded when `config.run_flow_config.use_data_analysis_agent` is `true`
3. **Flow Creation**: `FlowFactory.create_flow()` with `FlowType.PLANNING`
4. **Execution**: Coordinated execution with 60-minute timeout

### DataAnalysis Agent Integration

When enabled, the `DataAnalysis` agent provides specialized capabilities:

| Tool | Purpose | Implementation |
|------|---------|----------------|
| `NormalPythonExecute` | Python code execution | `app.tool.chart_visualization.python_execute` |
| `VisualizationPrepare` | Chart preparation | `app.tool.chart_visualization.chart_prepare` |
| `DataVisualization` | Chart generation | `app.tool.chart_visualization.data_visualization` |
| `Terminate` | Flow termination | `app.tool.terminate` |

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant run_flow
    participant FlowFactory
    participant PlanningFlow
    participant Manus
    participant DataAnalysis
    
    User->>run_flow: Enter prompt
    run_flow->>FlowFactory: create_flow(PLANNING, agents)
    FlowFactory-->>run_flow: PlanningFlow instance
    run_flow->>PlanningFlow: execute(prompt)
    
    PlanningFlow->>Manus: delegate general tasks
    PlanningFlow->>DataAnalysis: delegate analysis tasks
    
    Manus-->>PlanningFlow: task results
    DataAnalysis-->>PlanningFlow: analysis results
    
    PlanningFlow-->>run_flow: combined results
    run_flow-->>User: final response
```

Sources: [run_flow.py:11-53](), [app/agent/data_analysis.py:12-37](), [README.md:142-149]()

## Configuration and Dependencies

### Environment Requirements

All execution modes share common environment dependencies:

- **Python**: Version 3.12 required
- **Package Management**: `uv` recommended over `conda`
- **Browser Automation**: `playwright install` for browser tools
- **Node.js**: Required for DataAnalysis agent visualization tools

### Configuration Files

| File | Purpose | Modes |
|------|---------|-------|
| `config/config.toml` | Primary configuration | All modes |
| `config/mcp.example.json` | MCP server configuration | MCP mode |
| `requirements.txt` | Python dependencies | All modes |

### Mode-Specific Configuration

**General Mode:**
- Uses global LLM configuration from `[llm]` section
- Standard tool collection without external dependencies

**MCP Mode:**
- Requires MCP server configuration in `[mcp]` section
- Transport-specific settings for stdio/SSE connections

**Flow Mode:**
- Supports `[runflow]` section for agent selection
- Additional dependencies for DataAnalysis agent when enabled

Sources: [README.md:91-149](), [config/mcp.example.json:1-9]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/config.py](app/config.py)
- [config/config.example-daytona.toml](config/config.example-daytona.toml)
- [config/config.example-model-jiekouai.toml](config/config.example-model-jiekouai.toml)
- [config/config.example.toml](config/config.example.toml)

</details>



The Configuration System in OpenManus manages all runtime parameters through a centralized `config.toml` file and a singleton `Config` class. This system handles LLM provider settings, browser configurations, search engine preferences, sandbox settings, MCP server connections, and multi-agent workflow options. All configuration values are validated using Pydantic models to ensure type safety and proper defaults.

For information about specific configuration subsections, see:
- Configuration architecture and loading patterns: Page 2.1
- LLM provider configuration details: Page 2.2
- Browser and search engine settings: Page 2.3
- Sandbox and MCP server configuration: Page 2.4

## Architecture Overview

The configuration system implements a thread-safe singleton pattern that loads settings from `config.toml` at initialization and exposes them through typed properties. The `Config` class serves as the single source of truth for all system parameters.

### Configuration System Structure

```mermaid
graph TB
    subgraph "Configuration Files"
        ConfigTOML["config.toml<br/>(Primary)"]
        ExampleTOML["config.example.toml<br/>(Fallback)"]
        MCPJSON["mcp.json<br/>(MCP Servers)"]
    end
    
    subgraph "Config Singleton (app/config.py)"
        ConfigClass["Config<br/>━━━━━━━━━━━━<br/>+ _instance<br/>+ _lock<br/>+ _initialized<br/>+ _config: AppConfig"]
        
        LoadMethods["Loading Methods<br/>━━━━━━━━━━━━<br/>+ _get_config_path()<br/>+ _load_config()<br/>+ _load_initial_config()"]
        
        Properties["Properties<br/>━━━━━━━━━━━━<br/>+ llm<br/>+ sandbox<br/>+ browser_config<br/>+ search_config<br/>+ mcp_config<br/>+ run_flow_config<br/>+ workspace_root<br/>+ root_path"]
    end
    
    subgraph "Pydantic Models (app/config.py)"
        AppConfig["AppConfig<br/>━━━━━━━━━━━━<br/>+ llm: Dict[str, LLMSettings]<br/>+ sandbox: SandboxSettings<br/>+ browser_config: BrowserSettings<br/>+ search_config: SearchSettings<br/>+ mcp_config: MCPSettings<br/>+ run_flow_config: RunflowSettings<br/>+ daytona_config: DaytonaSettings"]
        
        LLMSettings["LLMSettings<br/>━━━━━━━━━━━━<br/>+ model: str<br/>+ base_url: str<br/>+ api_key: str<br/>+ max_tokens: int<br/>+ temperature: float<br/>+ api_type: str<br/>+ api_version: str"]
        
        BrowserSettings["BrowserSettings<br/>━━━━━━━━━━━━<br/>+ headless: bool<br/>+ disable_security: bool<br/>+ extra_chromium_args: List[str]<br/>+ chrome_instance_path: str<br/>+ wss_url: str<br/>+ cdp_url: str<br/>+ proxy: ProxySettings"]
        
        OtherModels["Other Models:<br/>━━━━━━━━━━━━<br/>SearchSettings<br/>SandboxSettings<br/>DaytonaSettings<br/>MCPSettings<br/>RunflowSettings<br/>ProxySettings"]
    end
    
    subgraph "Consumers"
        Agents["Agent Classes<br/>━━━━━━━━━━━━<br/>Manus<br/>BrowserAgent<br/>MCPAgent<br/>SandboxManus<br/>DataAnalysis"]
        
        LLMClass["LLM Class<br/>━━━━━━━━━━━━<br/>__init__(config_name)"]
        
        Tools["Tool Classes<br/>━━━━━━━━━━━━<br/>BrowserUseTool<br/>WebSearch<br/>SandboxToolsBase"]
        
        EntryPoints["Entry Points<br/>━━━━━━━━━━━━<br/>main.py<br/>run_mcp.py<br/>run_flow.py"]
    end
    
    ConfigTOML -->|"1. Read TOML"| LoadMethods
    ExampleTOML -.->|"Fallback if config.toml missing"| LoadMethods
    MCPJSON -->|"MCPSettings.load_server_config()"| LoadMethods
    
    LoadMethods -->|"2. Parse & Validate"| AppConfig
    
    AppConfig --> LLMSettings
    AppConfig --> BrowserSettings
    AppConfig --> OtherModels
    
    LoadMethods -->|"3. Store"| ConfigClass
    ConfigClass -->|"4. Expose via properties"| Properties
    
    Properties -->|"config.llm"| LLMClass
    Properties -->|"config.browser_config"| Tools
    Properties -->|"config.search_config"| Tools
    Properties -->|"config.mcp_config"| Agents
    Properties -->|"config.run_flow_config"| EntryPoints
    Properties -->|"config.sandbox"| Tools
    Properties -->|"config.daytona"| Agents
    
    Agents -->|"Import: from app.config import config"| ConfigClass
    LLMClass -->|"Import: from app.config import config"| ConfigClass
    Tools -->|"Import: from app.config import config"| ConfigClass
    EntryPoints -->|"Import: from app.config import config"| ConfigClass
```

**Sources:** [app/config.py:197-372](), [config/config.example.toml:1-114]()

### Singleton Pattern Implementation

The `Config` class uses thread-safe lazy initialization with double-checked locking to ensure only one instance exists across the application:

```mermaid
sequenceDiagram
    participant Thread1
    participant Thread2
    participant ConfigClass as "Config Class"
    participant Lock as "_lock"
    participant Instance as "_instance"
    
    Thread1->>ConfigClass: config = Config()
    ConfigClass->>ConfigClass: Check _instance is None
    ConfigClass->>Lock: Acquire lock
    Lock-->>ConfigClass: Lock acquired
    ConfigClass->>ConfigClass: Double-check _instance
    ConfigClass->>Instance: Create new Config instance
    ConfigClass->>ConfigClass: _load_initial_config()
    ConfigClass->>ConfigClass: Set _initialized = True
    ConfigClass->>Lock: Release lock
    ConfigClass-->>Thread1: Return instance
    
    Thread2->>ConfigClass: config = Config()
    ConfigClass->>ConfigClass: Check _instance is None
    Note over ConfigClass: _instance already exists
    ConfigClass-->>Thread2: Return existing instance
```

**Sources:** [app/config.py:197-216]()

## Configuration File Structure

The primary configuration file is `config.toml`, located at `config/config.toml`. If this file does not exist, the system falls back to `config/config.example.toml`.

### TOML Sections and Hierarchy

| Section | Purpose | Pydantic Model | Details |
|---------|---------|----------------|---------|
| `[llm]` | Base LLM settings for all agents | `LLMSettings` | Page 2.2 |
| `[llm.vision]` | Override for vision-capable models | `LLMSettings` | Page 2.2 |
| `[llm.*]` | Custom named configurations | `LLMSettings` | Page 2.2 |
| `[browser]` | Browser automation settings | `BrowserSettings` | Page 2.3 |
| `[browser.proxy]` | Proxy configuration for browser | `ProxySettings` | Page 2.3 |
| `[search]` | Web search engine preferences | `SearchSettings` | Page 2.3 |
| `[sandbox]` | Local Docker sandbox settings | `SandboxSettings` | Page 2.4 |
| `[daytona]` | Daytona cloud sandbox settings | `DaytonaSettings` | Page 2.4 |
| `[mcp]` | MCP server reference | `MCPSettings` | Page 2.4 |
| `[runflow]` | Multi-agent workflow flags | `RunflowSettings` | Page 2.4 |

**Sources:** [config/config.example.toml:1-114](), [app/config.py:19-192]()

### File Resolution Logic

```mermaid
graph LR
    Start["Application Start"] --> GetPath["Config._get_config_path()"]
    GetPath --> CheckConfig{"config/config.toml<br/>exists?"}
    CheckConfig -->|Yes| UseConfig["Use config.toml"]
    CheckConfig -->|No| CheckExample{"config/config.example.toml<br/>exists?"}
    CheckExample -->|Yes| UseExample["Use config.example.toml"]
    CheckExample -->|No| Error["Raise FileNotFoundError"]
    
    UseConfig --> Load["Config._load_config()"]
    UseExample --> Load
    Load --> Parse["tomllib.load()"]
    Parse --> Return["Return dict"]
```

**Sources:** [app/config.py:218-231]()

## Pydantic Validation Models

All configuration sections are validated through Pydantic `BaseModel` subclasses, providing type checking, default values, and documentation.

### Core Model Relationships

```mermaid
classDiagram
    class BaseModel {
        <<pydantic>>
    }
    
    class AppConfig {
        +Dict[str, LLMSettings] llm
        +SandboxSettings sandbox
        +BrowserSettings browser_config
        +SearchSettings search_config
        +MCPSettings mcp_config
        +RunflowSettings run_flow_config
        +DaytonaSettings daytona_config
    }
    
    class LLMSettings {
        +str model
        +str base_url
        +str api_key
        +int max_tokens
        +int max_input_tokens
        +float temperature
        +str api_type
        +str api_version
    }
    
    class BrowserSettings {
        +bool headless
        +bool disable_security
        +List[str] extra_chromium_args
        +str chrome_instance_path
        +str wss_url
        +str cdp_url
        +ProxySettings proxy
        +int max_content_length
    }
    
    class SearchSettings {
        +str engine
        +List[str] fallback_engines
        +int retry_delay
        +int max_retries
        +str lang
        +str country
    }
    
    class MCPSettings {
        +str server_reference
        +Dict[str, MCPServerConfig] servers
        +load_server_config() Dict
    }
    
    class MCPServerConfig {
        +str type
        +str url
        +str command
        +List[str] args
    }
    
    class RunflowSettings {
        +bool use_data_analysis_agent
    }
    
    class SandboxSettings {
        +bool use_sandbox
        +str image
        +str work_dir
        +str memory_limit
        +float cpu_limit
        +int timeout
        +bool network_enabled
    }
    
    class DaytonaSettings {
        +str daytona_api_key
        +str daytona_server_url
        +str daytona_target
        +str sandbox_image_name
        +str sandbox_entrypoint
        +str VNC_password
    }
    
    class ProxySettings {
        +str server
        +str username
        +str password
    }
    
    BaseModel <|-- AppConfig
    BaseModel <|-- LLMSettings
    BaseModel <|-- BrowserSettings
    BaseModel <|-- SearchSettings
    BaseModel <|-- MCPSettings
    BaseModel <|-- MCPServerConfig
    BaseModel <|-- RunflowSettings
    BaseModel <|-- SandboxSettings
    BaseModel <|-- DaytonaSettings
    BaseModel <|-- ProxySettings
    
    AppConfig --> LLMSettings
    AppConfig --> BrowserSettings
    AppConfig --> SearchSettings
    AppConfig --> MCPSettings
    AppConfig --> RunflowSettings
    AppConfig --> SandboxSettings
    AppConfig --> DaytonaSettings
    BrowserSettings --> ProxySettings
    MCPSettings --> MCPServerConfig
```

**Sources:** [app/config.py:19-192]()

### Field Validation and Defaults

Each Pydantic model uses `Field()` descriptors to specify defaults and descriptions:

| Model | Key Fields with Defaults |
|-------|--------------------------|
| `LLMSettings` | `max_tokens=4096`, `temperature=1.0`, `max_input_tokens=None` |
| `BrowserSettings` | `headless=False`, `disable_security=True`, `max_content_length=2000` |
| `SearchSettings` | `engine="Google"`, `fallback_engines=["DuckDuckGo", "Baidu", "Bing"]`, `retry_delay=60`, `max_retries=3` |
| `SandboxSettings` | `use_sandbox=False`, `image="python:3.12-slim"`, `memory_limit="512m"`, `timeout=300` |
| `RunflowSettings` | `use_data_analysis_agent=False` |

**Sources:** [app/config.py:19-125]()

## Configuration Loading Lifecycle

The configuration loading process involves multiple stages: file resolution, TOML parsing, inheritance handling, and Pydantic validation.

### Loading Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Config as "Config Singleton"
    participant FS as "File System"
    participant TOML as "tomllib"
    participant Pydantic as "Pydantic Models"
    
    App->>Config: Import: from app.config import config
    Config->>Config: __new__() - Check _instance
    Config->>Config: __init__() - Check _initialized
    Config->>Config: _load_initial_config()
    
    Config->>Config: _get_config_path()
    Config->>FS: Check config/config.toml exists
    alt config.toml exists
        FS-->>Config: config.toml path
    else config.toml missing
        Config->>FS: Check config/config.example.toml exists
        FS-->>Config: config.example.toml path
    end
    
    Config->>Config: _load_config()
    Config->>FS: Open config file
    FS-->>Config: File handle
    Config->>TOML: tomllib.load(f)
    TOML-->>Config: raw_config dict
    
    Config->>Config: Extract base [llm] section
    Config->>Config: Extract [llm.*] overrides
    Config->>Config: Build default_settings
    
    loop For each [llm.*] override
        Config->>Config: Merge with default_settings
    end
    
    Config->>Config: Process [browser] section
    alt [browser.proxy] exists
        Config->>Pydantic: ProxySettings(**proxy_config)
        Pydantic-->>Config: ProxySettings instance
    end
    Config->>Pydantic: BrowserSettings(**browser_config)
    Pydantic-->>Config: BrowserSettings instance
    
    Config->>Config: Process [search] section
    Config->>Pydantic: SearchSettings(**search_config)
    Pydantic-->>Config: SearchSettings instance
    
    Config->>Config: Process [sandbox] section
    Config->>Pydantic: SandboxSettings(**sandbox_config)
    Pydantic-->>Config: SandboxSettings instance
    
    Config->>Config: Process [daytona] section
    Config->>Pydantic: DaytonaSettings(**daytona_config)
    Pydantic-->>Config: DaytonaSettings instance
    
    Config->>Config: Process [mcp] section
    Config->>MCPSettings: load_server_config()
    MCPSettings->>FS: Read config/mcp.json
    FS-->>MCPSettings: MCP servers dict
    MCPSettings-->>Config: Dict[str, MCPServerConfig]
    Config->>Pydantic: MCPSettings(servers=...)
    Pydantic-->>Config: MCPSettings instance
    
    Config->>Config: Process [runflow] section
    Config->>Pydantic: RunflowSettings(**runflow_config)
    Pydantic-->>Config: RunflowSettings instance
    
    Config->>Pydantic: AppConfig(**config_dict)
    Pydantic->>Pydantic: Validate all fields
    Pydantic-->>Config: AppConfig instance
    
    Config->>Config: Store in self._config
    Config->>Config: Set _initialized = True
    
    Config-->>App: Singleton ready
```

**Sources:** [app/config.py:233-329]()

## LLM Configuration with Inheritance

The LLM configuration system implements an inheritance model where a base `[llm]` section provides defaults, and subsections like `[llm.vision]` or `[llm.fast]` override specific parameters. For complete details on LLM configuration, multi-provider support, and usage patterns, see Page 2.2.

### Inheritance Model

```mermaid
graph TB
    subgraph "config.toml Structure"
        BaseLLM["[llm]<br/>━━━━━━━━━━━━<br/>model = 'claude-3-7-sonnet'<br/>base_url = 'https://api.anthropic.com/v1/'<br/>api_key = 'YOUR_API_KEY'<br/>max_tokens = 8192<br/>temperature = 0.0"]
        
        VisionLLM["[llm.vision]<br/>━━━━━━━━━━━━<br/>model = 'claude-3-7-sonnet'<br/>← Inherits other fields"]
        
        CustomLLM["[llm.custom_name]<br/>━━━━━━━━━━━━<br/>api_type = 'ollama'<br/>model = 'llama3.2'<br/>base_url = 'http://localhost:11434/v1'<br/>← Inherits api_key, max_tokens, temperature"]
    end
    
    subgraph "Python Processing (_load_initial_config)"
        ExtractBase["Extract base_llm<br/>━━━━━━━━━━━━<br/>{k:v for k,v if not isinstance(v, dict)}"]
        
        ExtractOverrides["Extract llm_overrides<br/>━━━━━━━━━━━━<br/>{k:v for k,v if isinstance(v, dict)}"]
        
        BuildDefaults["Build default_settings<br/>━━━━━━━━━━━━<br/>model: base_llm.get('model')<br/>base_url: base_llm.get('base_url')<br/>api_key: base_llm.get('api_key')<br/>max_tokens: base_llm.get('max_tokens', 4096)<br/>temperature: base_llm.get('temperature', 1.0)<br/>api_type: base_llm.get('api_type', '')<br/>api_version: base_llm.get('api_version', '')"]
        
        MergeLoop["For each override:<br/>━━━━━━━━━━━━<br/>{**default_settings, **override_config}"]
    end
    
    subgraph "AppConfig.llm Dictionary"
        DefaultKey["'default': LLMSettings<br/>━━━━━━━━━━━━<br/>From base [llm] section"]
        
        VisionKey["'vision': LLMSettings<br/>━━━━━━━━━━━━<br/>Merged with defaults"]
        
        CustomKey["'custom_name': LLMSettings<br/>━━━━━━━━━━━━<br/>Merged with defaults"]
    end
    
    BaseLLM --> ExtractBase
    BaseLLM --> ExtractOverrides
    VisionLLM --> ExtractOverrides
    CustomLLM --> ExtractOverrides
    
    ExtractBase --> BuildDefaults
    BuildDefaults --> MergeLoop
    ExtractOverrides --> MergeLoop
    
    BuildDefaults --> DefaultKey
    MergeLoop --> VisionKey
    MergeLoop --> CustomKey
```

**Sources:** [app/config.py:233-329](), [config/config.example.toml:2-56]()

### Usage in Code

Agents and tools access LLM configurations by name using `config.llm`:

```mermaid
graph LR
    ConfigLLM["config.llm<br/>Dict[str, LLMSettings]"] --> Default["'default'<br/>Used by most agents"]
    ConfigLLM --> Vision["'vision'<br/>Used for image analysis"]
    ConfigLLM --> Custom["'custom_name'<br/>Application-specific"]
    
    Default --> LLMInit["LLM('default')<br/>or<br/>LLM()"]
    Vision --> BrowserContext["BrowserContextHelper<br/>Uses vision model for<br/>screenshot analysis"]
    Custom --> AgentInit["Agent.__init__<br/>config_name='custom_name'"]
```

**Sources:** [app/config.py:332-333]()

### Multi-Provider Examples

The configuration system supports multiple LLM providers through the `api_type` field. See Page 2.2 for complete provider-specific configuration details.

| Provider | `api_type` | Key Configuration Fields |
|----------|------------|-------------------------|
| OpenAI | (default) | `model`, `base_url="https://api.openai.com/v1"`, `api_key` |
| Anthropic | (default) | `model`, `base_url="https://api.anthropic.com/v1/"`, `api_key` |
| Azure OpenAI | `"azure"` | `model`, `base_url` (includes deployment), `api_key`, `api_version` |
| AWS Bedrock | `"aws"` | `model` (Bedrock modelID), `api_key` (placeholder) |
| Ollama | `"ollama"` | `model`, `base_url="http://localhost:11434/v1"`, `api_key="ollama"` |
| Jiekou.AI | `"jiekou"` | `model`, `base_url="https://api.jiekou.ai/openai"`, `api_key` |

**Sources:** [config/config.example.toml:2-56](), [config/config.example-model-jiekouai.toml:1-18]()

## Browser Configuration

Browser settings control Playwright automation behavior, including headless mode, security features, and proxy settings. For complete browser configuration details and connection modes, see Page 2.3.

### BrowserSettings Structure

```mermaid
classDiagram
    class BrowserSettings {
        +bool headless
        +bool disable_security
        +List[str] extra_chromium_args
        +Optional[str] chrome_instance_path
        +Optional[str] wss_url
        +Optional[str] cdp_url
        +Optional[ProxySettings] proxy
        +int max_content_length
    }
    
    class ProxySettings {
        +str server
        +Optional[str] username
        +Optional[str] password
    }
    
    BrowserSettings --> ProxySettings
    
    note for BrowserSettings "Defaults:\nheadless=False\ndisable_security=True\nmax_content_length=2000"
    
    note for ProxySettings "Only created if\n[browser.proxy] section\nexists in config.toml"
```

**Sources:** [app/config.py:69-92]()

### Browser Configuration Loading

The browser configuration loading process includes special handling for nested proxy settings:

```mermaid
graph TB
    Start["Process [browser] section"] --> CheckExists{"browser_config<br/>exists?"}
    CheckExists -->|No| NoConfig["browser_settings = None"]
    CheckExists -->|Yes| ExtractProxy["Extract proxy_config<br/>from browser_config['proxy']"]
    
    ExtractProxy --> CheckProxy{"proxy_config exists<br/>and has 'server'?"}
    CheckProxy -->|Yes| CreateProxy["ProxySettings(<br/>server, username, password<br/>)"]
    CheckProxy -->|No| NoProxy["proxy_settings = None"]
    
    CreateProxy --> FilterParams["Filter valid browser params<br/>━━━━━━━━━━━━<br/>k in BrowserSettings.__annotations__"]
    NoProxy --> FilterParams
    
    FilterParams --> AddProxy{"proxy_settings<br/>exists?"}
    AddProxy -->|Yes| AddToParams["valid_browser_params['proxy']<br/>= proxy_settings"]
    AddProxy -->|No| CheckEmpty{"valid_browser_params<br/>is empty?"}
    AddToParams --> CreateBrowser["BrowserSettings(<br/>**valid_browser_params<br/>)"]
    
    CheckEmpty -->|Yes| NoConfig
    CheckEmpty -->|No| CreateBrowser
    
    CreateBrowser --> Store["browser_settings stored<br/>in AppConfig"]
    NoConfig --> Store
```

**Sources:** [app/config.py:251-282]()

### Connection Modes

The browser can connect in three ways:

| Mode | Configuration Field | Use Case |
|------|---------------------|----------|
| New Browser Instance | None | Default mode - launches new Chromium instance |
| Existing Chrome | `chrome_instance_path` | Connect to user's Chrome browser |
| WebSocket | `wss_url` | Connect to remote browser via WebSocket |
| CDP | `cdp_url` | Connect via Chrome DevTools Protocol |

**Sources:** [config/config.example.toml:58-72]()

## Search Configuration

Search settings define web search behavior, including engine selection, fallback order, and retry policies. For complete search configuration details and fallback mechanisms, see Page 2.3.

### SearchSettings Model

```mermaid
classDiagram
    class SearchSettings {
        +str engine
        +List[str] fallback_engines
        +int retry_delay
        +int max_retries
        +str lang
        +str country
    }
    
    note for SearchSettings "Defaults:\nengine='Google'\nfallback_engines=['DuckDuckGo', 'Baidu', 'Bing']\nretry_delay=60\nmax_retries=3\nlang='en'\ncountry='us'"
    
    class WebSearchTool {
        <<uses>>
        search(query)
    }
    
    SearchSettings --> WebSearchTool : "Accessed via\nconfig.search_config"
```

**Sources:** [app/config.py:39-61](), [config/config.example.toml:80-93]()

### Fallback Mechanism

The search system uses the configuration to implement a sophisticated fallback strategy:

```mermaid
graph TD
    Start["WebSearch.search(query)"] --> Primary["Try config.search_config.engine"]
    Primary -->|Success| Return["Return results"]
    Primary -->|Failure| Fallback["Try config.search_config.fallback_engines[0]"]
    Fallback -->|Success| Return
    Fallback -->|Failure| Next["Try next fallback engine"]
    Next -->|More engines| Fallback
    Next -->|All failed| Wait["Sleep config.search_config.retry_delay"]
    Wait --> CheckRetries{"retry_count <<br/>config.search_config.max_retries?"}
    CheckRetries -->|Yes| Primary
    CheckRetries -->|No| Error["Raise exception"]
```

**Sources:** [app/config.py:39-61]()

## Sandbox and Daytona Configuration

Two sandbox systems are supported: local Docker sandboxes and Daytona cloud sandboxes. For complete sandbox configuration details and usage patterns, see Page 2.4.

### SandboxSettings (Local Docker)

```mermaid
classDiagram
    class SandboxSettings {
        +bool use_sandbox
        +str image
        +str work_dir
        +str memory_limit
        +float cpu_limit
        +int timeout
        +bool network_enabled
    }
    
    note for SandboxSettings "Defaults:\nuse_sandbox=False\nimage='python:3.12-slim'\nwork_dir='/workspace'\nmemory_limit='512m'\ncpu_limit=1.0\ntimeout=300\nnetwork_enabled=False"
    
    class PythonExecute {
        <<uses>>
        execute(code)
    }
    
    SandboxSettings --> PythonExecute : "Controls execution<br/>environment"
```

**Sources:** [app/config.py:94-106](), [config/config.example.toml:96-104]()

### DaytonaSettings (Cloud Sandboxes)

```mermaid
classDiagram
    class DaytonaSettings {
        +str daytona_api_key
        +Optional[str] daytona_server_url
        +Optional[str] daytona_target
        +Optional[str] sandbox_image_name
        +Optional[str] sandbox_entrypoint
        +Optional[str] VNC_password
    }
    
    note for DaytonaSettings "Defaults:\nserver_url='https://app.daytona.io/api'\ntarget='us'\nimage='whitezxj/sandbox:0.1.0'\nVNC_password='123456'"
    
    class SandboxManus {
        <<uses>>
        initialize_sandbox_tools()
    }
    
    class SandboxToolsBase {
        <<uses>>
        _ensure_sandbox()
    }
    
    DaytonaSettings --> SandboxManus : "Accessed via\nconfig.daytona"
    DaytonaSettings --> SandboxToolsBase : "Accessed via\nconfig.daytona"
```

**Sources:** [app/config.py:108-125](), [config/config.example-daytona.toml:98-106]()

## MCP Configuration

MCP settings define the reference to the local MCP server module and load external server configurations from `mcp.json`. For complete MCP configuration details and server setup, see Page 2.4.

### MCPSettings and Loading

```mermaid
graph TB
    subgraph "config.toml"
        MCPSection["[mcp]<br/>━━━━━━━━━━━━<br/>server_reference = 'app.mcp.server'"]
    end
    
    subgraph "config/mcp.json"
        MCPJSON["&#123;<br/>  'mcpServers': &#123;<br/>    'server_id': &#123;<br/>      'type': 'sse',<br/>      'url': 'http://...'<br/>    &#125;<br/>  &#125;<br/>&#125;"]
    end
    
    subgraph "MCPSettings Class"
        ServerRef["server_reference: str"]
        Servers["servers: Dict[str, MCPServerConfig]"]
        LoadMethod["load_server_config()"]
    end
    
    subgraph "MCPServerConfig"
        Type["type: str<br/>(sse or stdio)"]
        URL["url: Optional[str]<br/>(for SSE)"]
        Command["command: Optional[str]<br/>(for stdio)"]
        Args["args: List[str]<br/>(for stdio)"]
    end
    
    MCPSection -->|"server_reference"| ServerRef
    MCPJSON -->|"Read JSON file"| LoadMethod
    LoadMethod -->|"Parse mcpServers"| Servers
    Servers --> Type
    Servers --> URL
    Servers --> Command
    Servers --> Args
```

**Sources:** [app/config.py:127-172](), [config/config.example.toml:106-109]()

### MCP JSON Loading Process

The `MCPSettings.load_server_config()` static method reads `config/mcp.json` and converts each server entry to an `MCPServerConfig` instance:

```mermaid
sequenceDiagram
    participant Init as "_load_initial_config()"
    participant MCP as "MCPSettings"
    participant FS as "File System"
    participant JSON as "json module"
    
    Init->>MCP: load_server_config()
    MCP->>FS: Check config/mcp.json exists
    alt mcp.json exists
        FS-->>MCP: File path
        MCP->>FS: Open file
        FS-->>MCP: File handle
        MCP->>JSON: json.load(f)
        JSON-->>MCP: data dict
        
        loop For each server in mcpServers
            MCP->>MCP: Create MCPServerConfig(<br/>type, url, command, args<br/>)
        end
        
        MCP-->>Init: Dict[server_id, MCPServerConfig]
    else mcp.json missing
        FS-->>MCP: None
        MCP-->>Init: Empty dict {}
    end
```

**Sources:** [app/config.py:148-171]()

### MCP Configuration Usage

Agents access MCP configuration to connect to servers:

| Consumer | Access Pattern | Purpose |
|----------|---------------|---------|
| `Manus` | `config.mcp_config.servers` | Auto-connect to configured MCP servers |
| `MCPAgent` | `config.mcp_config.servers` | Connect to all MCP servers at initialization |
| `SandboxManus` | `config.mcp_config.servers` | Connect to MCP servers in sandbox context |
| `run_mcp.py` | `config.mcp_config.server_reference` | Get module path for local MCP server |

**Sources:** [app/config.py:352-354]()

## Runflow Configuration

Runflow settings control multi-agent workflows, currently supporting the data analysis agent flag. For multi-agent workflow configuration details, see Page 2.4.

### RunflowSettings Model

```mermaid
classDiagram
    class RunflowSettings {
        +bool use_data_analysis_agent
    }
    
    note for RunflowSettings "Default:\nuse_data_analysis_agent=False"
    
    class RunFlowPy {
        <<entry point>>
        main()
    }
    
    class DataAnalysisAgent {
        <<agent>>
        Specialized for data tasks
    }
    
    RunflowSettings --> RunFlowPy : "Accessed in\nrun_flow.py"
    RunFlowPy -.->|"Conditionally creates"| DataAnalysisAgent
```

**Sources:** [app/config.py:63-67](), [config/config.example.toml:110-114]()

The `use_data_analysis_agent` flag determines whether the `DataAnalysis` agent is added to the multi-agent workflow in `run_flow.py`.

## Global Configuration Access

The configuration singleton is imported throughout the codebase using a consistent pattern:

```python
from app.config import config

# Access properties
llm_settings = config.llm["default"]
browser_cfg = config.browser_config
search_cfg = config.search_config
```

### Property Access Methods

| Property | Return Type | Purpose |
|----------|------------|---------|
| `config.llm` | `Dict[str, LLMSettings]` | All LLM configurations by name |
| `config.sandbox` | `SandboxSettings` | Local Docker sandbox settings |
| `config.daytona` | `DaytonaSettings` | Daytona cloud sandbox settings |
| `config.browser_config` | `Optional[BrowserSettings]` | Browser automation settings |
| `config.search_config` | `Optional[SearchSettings]` | Web search settings |
| `config.mcp_config` | `MCPSettings` | MCP server configuration |
| `config.run_flow_config` | `RunflowSettings` | Multi-agent workflow settings |
| `config.workspace_root` | `Path` | Workspace directory path |
| `config.root_path` | `Path` | Project root directory path |

**Sources:** [app/config.py:331-369]()

### Path Constants

The config module also provides path constants used throughout the application:

```python
PROJECT_ROOT = get_project_root()  # /path/to/OpenManus
WORKSPACE_ROOT = PROJECT_ROOT / "workspace"  # /path/to/OpenManus/workspace
```

**Sources:** [app/config.py:10-17]()

---

# Page: Configuration Architecture

# Configuration Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/config.py](app/config.py)
- [config/config.example-daytona.toml](config/config.example-daytona.toml)
- [config/config.example-model-jiekouai.toml](config/config.example-model-jiekouai.toml)
- [config/config.example.toml](config/config.example.toml)

</details>



## Purpose and Scope

This document explains the configuration architecture of OpenManus, including the singleton pattern implementation, TOML file loading mechanism, Pydantic-based validation, and how configuration cascades from files to runtime components. For specific configuration options related to LLMs, see [LLM Configuration](#2.2). For browser and search settings, see [Browser and Search Configuration](#2.3). For sandbox and MCP settings, see [Sandbox and MCP Configuration](#2.4).

---

## Configuration Singleton Pattern

OpenManus uses a thread-safe singleton pattern to ensure a single, globally accessible configuration instance throughout the application lifecycle.

### Config Class Structure

```mermaid
classDiagram
    class Config {
        -_instance: Config
        -_lock: threading.Lock
        -_initialized: bool
        -_config: AppConfig
        +__new__()
        +__init__()
        +_get_config_path() Path
        +_load_config() dict
        +_load_initial_config()
        +llm: Dict~str, LLMSettings~
        +sandbox: SandboxSettings
        +daytona: DaytonaSettings
        +browser_config: BrowserSettings
        +search_config: SearchSettings
        +mcp_config: MCPSettings
        +run_flow_config: RunflowSettings
        +workspace_root: Path
        +root_path: Path
    }
    
    class AppConfig {
        +llm: Dict~str, LLMSettings~
        +sandbox: SandboxSettings
        +browser_config: BrowserSettings
        +search_config: SearchSettings
        +mcp_config: MCPSettings
        +run_flow_config: RunflowSettings
        +daytona_config: DaytonaSettings
    }
    
    Config --> AppConfig
    Config ..> threading.Lock
```

**Sources:** [app/config.py:197-373]()

The `Config` class implements the singleton pattern with double-checked locking to ensure thread safety:

| Feature | Implementation | Location |
|---------|----------------|----------|
| Class-level instance | `_instance = None` | [app/config.py:198]() |
| Thread lock | `_lock = threading.Lock()` | [app/config.py:199]() |
| Initialization flag | `_initialized = False` | [app/config.py:200]() |
| Double-checked locking | In `__new__()` and `__init__()` | [app/config.py:202-215]() |

The singleton is instantiated as a module-level variable `config` at [app/config.py:372](), making it importable throughout the codebase.

**Sources:** [app/config.py:197-216](), [app/config.py:372]()

---

## Configuration File Loading

The configuration loading mechanism follows a fallback strategy and uses Python's `tomllib` for parsing TOML files.

### File Resolution Flow

```mermaid
flowchart TD
    Start["Config Initialization"]
    GetPath["_get_config_path()"]
    CheckConfig{"config.toml<br/>exists?"}
    UseConfig["Use config/config.toml"]
    CheckExample{"config.example.toml<br/>exists?"}
    UseExample["Use config/config.example.toml"]
    Error["Raise FileNotFoundError"]
    Load["_load_config()<br/>tomllib.load()"]
    Parse["_load_initial_config()"]
    
    Start --> GetPath
    GetPath --> CheckConfig
    CheckConfig -->|Yes| UseConfig
    CheckConfig -->|No| CheckExample
    CheckExample -->|Yes| UseExample
    CheckExample -->|No| Error
    UseConfig --> Load
    UseExample --> Load
    Load --> Parse
```

**Sources:** [app/config.py:217-232]()

### Path Resolution Logic

The `_get_config_path()` method implements the fallback strategy:

1. Check for `PROJECT_ROOT / "config" / "config.toml"` [app/config.py:220-222]()
2. Fallback to `PROJECT_ROOT / "config" / "config.example.toml"` [app/config.py:223-225]()
3. Raise `FileNotFoundError` if neither exists [app/config.py:226]()

The `PROJECT_ROOT` is determined by resolving the parent directory of the `config.py` file:

```python
PROJECT_ROOT = get_project_root()  # Returns Path(__file__).resolve().parent.parent
```

**Sources:** [app/config.py:10-16](), [app/config.py:217-226]()

---

## Pydantic Validation Models

OpenManus uses Pydantic `BaseModel` classes for configuration validation, type checking, and default value management. Each configuration domain has its own model.

### Configuration Model Hierarchy

```mermaid
classDiagram
    class BaseModel {
        <<pydantic>>
    }
    
    class LLMSettings {
        +model: str
        +base_url: str
        +api_key: str
        +max_tokens: int = 4096
        +max_input_tokens: Optional~int~
        +temperature: float = 1.0
        +api_type: str
        +api_version: str
    }
    
    class BrowserSettings {
        +headless: bool = False
        +disable_security: bool = True
        +extra_chromium_args: List~str~
        +chrome_instance_path: Optional~str~
        +wss_url: Optional~str~
        +cdp_url: Optional~str~
        +proxy: Optional~ProxySettings~
        +max_content_length: int = 2000
    }
    
    class ProxySettings {
        +server: str
        +username: Optional~str~
        +password: Optional~str~
    }
    
    class SearchSettings {
        +engine: str = "Google"
        +fallback_engines: List~str~
        +retry_delay: int = 60
        +max_retries: int = 3
        +lang: str = "en"
        +country: str = "us"
    }
    
    class SandboxSettings {
        +use_sandbox: bool = False
        +image: str = "python:3.12-slim"
        +work_dir: str = "/workspace"
        +memory_limit: str = "512m"
        +cpu_limit: float = 1.0
        +timeout: int = 300
        +network_enabled: bool = False
    }
    
    class DaytonaSettings {
        +daytona_api_key: str
        +daytona_server_url: str
        +daytona_target: str = "us"
        +sandbox_image_name: str
        +sandbox_entrypoint: str
        +VNC_password: str = "123456"
    }
    
    class MCPSettings {
        +server_reference: str
        +servers: Dict~str, MCPServerConfig~
        +load_server_config()
    }
    
    class MCPServerConfig {
        +type: str
        +url: Optional~str~
        +command: Optional~str~
        +args: List~str~
    }
    
    class RunflowSettings {
        +use_data_analysis_agent: bool = False
    }
    
    class AppConfig {
        +llm: Dict~str, LLMSettings~
        +sandbox: Optional~SandboxSettings~
        +browser_config: Optional~BrowserSettings~
        +search_config: Optional~SearchSettings~
        +mcp_config: Optional~MCPSettings~
        +run_flow_config: Optional~RunflowSettings~
        +daytona_config: Optional~DaytonaSettings~
    }
    
    BaseModel <|-- LLMSettings
    BaseModel <|-- BrowserSettings
    BaseModel <|-- ProxySettings
    BaseModel <|-- SearchSettings
    BaseModel <|-- SandboxSettings
    BaseModel <|-- DaytonaSettings
    BaseModel <|-- MCPSettings
    BaseModel <|-- MCPServerConfig
    BaseModel <|-- RunflowSettings
    BaseModel <|-- AppConfig
    
    BrowserSettings --> ProxySettings
    MCPSettings --> MCPServerConfig
    AppConfig --> LLMSettings
    AppConfig --> BrowserSettings
    AppConfig --> SearchSettings
    AppConfig --> SandboxSettings
    AppConfig --> DaytonaSettings
    AppConfig --> MCPSettings
    AppConfig --> RunflowSettings
```

**Sources:** [app/config.py:19-195]()

### Model Characteristics

Each Pydantic model provides:

| Feature | Description | Example |
|---------|-------------|---------|
| Type validation | Automatic type checking and conversion | `model: str` enforces string type |
| Default values | Field-level defaults | `headless: bool = False` |
| Optional fields | `Optional[T]` for nullable fields | `proxy: Optional[ProxySettings]` |
| Field descriptions | Documentation via `Field()` | `Field(False, description="...")` |
| Nested models | Models can contain other models | `BrowserSettings` contains `ProxySettings` |
| Factory defaults | Dynamic default generation | `default_factory=list` for lists |

**Sources:** [app/config.py:19-195]()

---

## LLM Configuration Hierarchy

The LLM configuration implements a default-override pattern where a base configuration can be specialized for different use cases (e.g., vision models).

### LLM Configuration Structure

```mermaid
flowchart TD
    TOML["[llm] section in TOML"]
    BaseConfig["Base LLM Configuration<br/>(model, api_key, base_url, etc.)"]
    OverrideDict["LLM Override Subsections<br/>(e.g., [llm.vision])"]
    DefaultSettings["default_settings dict"]
    VisionOverride["vision override dict"]
    OtherOverrides["Other overrides"]
    
    LLMDict["llm: Dict[str, LLMSettings]<br/>{'default': ..., 'vision': ...}"]
    DefaultLLMSettings["LLMSettings('default')"]
    VisionLLMSettings["LLMSettings('vision')<br/>with merged settings"]
    
    TOML --> BaseConfig
    TOML --> OverrideDict
    
    BaseConfig --> DefaultSettings
    OverrideDict --> VisionOverride
    OverrideDict --> OtherOverrides
    
    DefaultSettings --> DefaultLLMSettings
    DefaultSettings --> VisionLLMSettings
    VisionOverride --> VisionLLMSettings
    
    DefaultLLMSettings --> LLMDict
    VisionLLMSettings --> LLMDict
```

**Sources:** [app/config.py:233-329]()

### Configuration Merging Process

The `_load_initial_config()` method implements the merge logic:

1. **Extract base settings** from `[llm]` section [app/config.py:235-249]():
   ```python
   default_settings = {
       "model": base_llm.get("model"),
       "base_url": base_llm.get("base_url"),
       "api_key": base_llm.get("api_key"),
       "max_tokens": base_llm.get("max_tokens", 4096),
       # ... other fields
   }
   ```

2. **Identify override sections** by filtering dict-type values [app/config.py:236-238]():
   ```python
   llm_overrides = {
       k: v for k, v in raw_config.get("llm", {}).items() if isinstance(v, dict)
   }
   ```

3. **Merge overrides with defaults** [app/config.py:313-320]():
   ```python
   "llm": {
       "default": default_settings,
       **{
           name: {**default_settings, **override_config}
           for name, override_config in llm_overrides.items()
       },
   }
   ```

This creates a dictionary where `"default"` contains base settings, and each override key (e.g., `"vision"`) contains base settings merged with override-specific values.

**Sources:** [app/config.py:233-329]()

### TOML Configuration Examples

Example base configuration from [config/config.example.toml:2-7]():

```toml
[llm]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "YOUR_API_KEY"
max_tokens = 8192
temperature = 0.0
```

Example vision override from [config/config.example.toml:43-48]():

```toml
[llm.vision]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "YOUR_API_KEY"
max_tokens = 8192
temperature = 0.0
```

**Sources:** [config/config.example.toml:2-48]()

---

## Domain-Specific Configuration Loading

Each configuration domain follows a similar pattern: extract from raw TOML, validate with Pydantic, and set defaults if absent.

### Browser Configuration Processing

```mermaid
flowchart TD
    Raw["raw_config.get('browser', {})"]
    ProxyCheck{"Has proxy<br/>config?"}
    ProxySettings["Create ProxySettings"]
    FilterParams["Filter valid<br/>BrowserSettings params"]
    AddProxy["Add proxy to params"]
    CreateBrowser["Create BrowserSettings"]
    AssignNone["browser_settings = None"]
    
    Raw --> ProxyCheck
    ProxyCheck -->|Yes| ProxySettings
    ProxyCheck -->|No| FilterParams
    ProxySettings --> FilterParams
    FilterParams --> AddProxy
    AddProxy --> CreateBrowser
    
    ProxyCheck -->|No config| AssignNone
```

**Sources:** [app/config.py:251-282]()

The browser configuration loading at [app/config.py:251-282]() demonstrates:

1. **Proxy extraction**: Nested proxy configuration is extracted and validated separately [app/config.py:257-267]()
2. **Parameter filtering**: Only valid `BrowserSettings` fields are included [app/config.py:270-274]()
3. **Conditional creation**: `BrowserSettings` is only created if valid parameters exist [app/config.py:281-282]()

### MCP Configuration with External JSON

The `MCPSettings` model uniquely loads additional configuration from an external JSON file:

```mermaid
flowchart TD
    LoadMCP["_load_initial_config()"]
    GetMCP["raw_config.get('mcp', {})"]
    LoadJSON["MCPSettings.load_server_config()"]
    CheckJSON{"mcp.json<br/>exists?"}
    ParseJSON["Parse JSON mcpServers"]
    CreateConfigs["Create MCPServerConfig<br/>for each server"]
    ReturnDict["Return Dict[str, MCPServerConfig]"]
    EmptyDict["Return {}"]
    MergeConfig["Merge into mcp_config['servers']"]
    CreateMCP["MCPSettings(**mcp_config)"]
    
    LoadMCP --> GetMCP
    LoadMCP --> LoadJSON
    LoadJSON --> CheckJSON
    CheckJSON -->|Yes| ParseJSON
    CheckJSON -->|No| EmptyDict
    ParseJSON --> CreateConfigs
    CreateConfigs --> ReturnDict
    ReturnDict --> MergeConfig
    EmptyDict --> MergeConfig
    GetMCP --> MergeConfig
    MergeConfig --> CreateMCP
```

**Sources:** [app/config.py:148-172](), [app/config.py:299-306]()

The `load_server_config()` class method at [app/config.py:148-171]():

1. Checks for `config/mcp.json` at [app/config.py:151-156]()
2. Parses the `mcpServers` object from JSON [app/config.py:158-168]()
3. Creates `MCPServerConfig` instances for each server [app/config.py:163-168]()
4. Returns a dictionary mapping server IDs to configurations [app/config.py:169]()

**Sources:** [app/config.py:148-172](), [app/config.py:299-306]()

---

## Configuration Access Patterns

The `Config` class exposes configuration through property methods that return validated Pydantic models or primitive types.

### Property-Based Access

```mermaid
classDiagram
    class Config {
        -_config: AppConfig
    }
    
    class Agent {
        +__init__(llm_config_name)
    }
    
    class LLM {
        +__init__(llm_settings)
    }
    
    class BrowserUseTool {
        +__init__()
    }
    
    class WebSearch {
        +__init__()
    }
    
    class MCPClients {
        +__init__()
    }
    
    Config --> AppConfig : _config
    Agent --> Config : config.llm["default"]
    LLM --> LLMSettings : receives
    BrowserUseTool --> Config : config.browser_config
    WebSearch --> Config : config.search_config
    MCPClients --> Config : config.mcp_config
    Config --> LLMSettings : @property llm
    Config --> BrowserSettings : @property browser_config
    Config --> SearchSettings : @property search_config
    Config --> MCPSettings : @property mcp_config
```

**Sources:** [app/config.py:331-370]()

### Access Methods Table

| Property | Return Type | Purpose | Location |
|----------|-------------|---------|----------|
| `llm` | `Dict[str, LLMSettings]` | LLM configurations by name | [app/config.py:331-333]() |
| `sandbox` | `SandboxSettings` | Docker sandbox configuration | [app/config.py:335-337]() |
| `daytona` | `DaytonaSettings` | Daytona platform configuration | [app/config.py:339-341]() |
| `browser_config` | `Optional[BrowserSettings]` | Browser automation settings | [app/config.py:343-345]() |
| `search_config` | `Optional[SearchSettings]` | Web search settings | [app/config.py:347-349]() |
| `mcp_config` | `MCPSettings` | MCP server configurations | [app/config.py:351-354]() |
| `run_flow_config` | `RunflowSettings` | Multi-agent flow settings | [app/config.py:356-359]() |
| `workspace_root` | `Path` | Workspace directory path | [app/config.py:361-364]() |
| `root_path` | `Path` | Project root directory | [app/config.py:366-369]() |

**Sources:** [app/config.py:331-370]()

### Usage Pattern in Components

Components access configuration through the global `config` instance:

```python
from app.config import config

# LLM initialization
llm_settings = config.llm.get("default")  # or config.llm.get("vision")

# Browser tool initialization
browser_settings = config.browser_config

# Search tool initialization
search_settings = config.search_config

# MCP client initialization
mcp_config = config.mcp_config
```

The configuration is immutable after initialization, ensuring consistent behavior across all components during a single application run.

**Sources:** [app/config.py:1-373]()

---

## Configuration Initialization Flow

The complete initialization process from application startup to runtime configuration access.

```mermaid
sequenceDiagram
    participant App as "Application Startup"
    participant ConfigClass as "Config Class"
    participant FS as "File System"
    participant Parser as "tomllib"
    participant Pydantic as "Pydantic Models"
    participant Components as "Agents/Tools"
    
    App->>ConfigClass: Import config singleton
    ConfigClass->>ConfigClass: __new__() - check _instance
    ConfigClass->>ConfigClass: __init__() - check _initialized
    ConfigClass->>ConfigClass: _get_config_path()
    ConfigClass->>FS: Check config.toml
    alt config.toml exists
        FS-->>ConfigClass: Path to config.toml
    else config.example.toml exists
        FS-->>ConfigClass: Path to config.example.toml
    end
    
    ConfigClass->>FS: Open TOML file
    FS-->>Parser: TOML content
    Parser-->>ConfigClass: dict (raw_config)
    
    ConfigClass->>ConfigClass: _load_initial_config()
    ConfigClass->>ConfigClass: Extract base LLM settings
    ConfigClass->>ConfigClass: Extract LLM overrides
    ConfigClass->>ConfigClass: Process browser config
    ConfigClass->>ConfigClass: Process search config
    ConfigClass->>ConfigClass: Process sandbox config
    ConfigClass->>ConfigClass: Process daytona config
    ConfigClass->>ConfigClass: Load MCP config from JSON
    ConfigClass->>ConfigClass: Process runflow config
    
    ConfigClass->>Pydantic: Validate with AppConfig(**dict)
    Pydantic-->>ConfigClass: AppConfig instance
    ConfigClass->>ConfigClass: Store in _config
    
    Components->>ConfigClass: config.llm["default"]
    ConfigClass-->>Components: LLMSettings
    Components->>ConfigClass: config.browser_config
    ConfigClass-->>Components: BrowserSettings
    Components->>ConfigClass: config.mcp_config
    ConfigClass-->>Components: MCPSettings
```

**Sources:** [app/config.py:197-373]()

---

## Configuration File Structure Reference

### Supported Configuration Sections

| Section | Model | Required | Default Behavior |
|---------|-------|----------|------------------|
| `[llm]` | `LLMSettings` | Yes | No defaults, must be provided |
| `[llm.vision]` | `LLMSettings` | No | Inherits from base `[llm]` |
| `[browser]` | `BrowserSettings` | No | `None` if absent |
| `[browser.proxy]` | `ProxySettings` | No | `None` if absent |
| `[search]` | `SearchSettings` | No | Default engine: "Google" |
| `[sandbox]` | `SandboxSettings` | No | Default with `use_sandbox=False` |
| `[daytona]` | `DaytonaSettings` | No | Default settings |
| `[mcp]` | `MCPSettings` | No | Loads from `mcp.json` if exists |
| `[runflow]` | `RunflowSettings` | No | Default with `use_data_analysis_agent=False` |

**Sources:** [config/config.example.toml:1-114](), [app/config.py:233-329]()

### Path Constants

| Constant | Value | Usage | Location |
|----------|-------|-------|----------|
| `PROJECT_ROOT` | `Path(__file__).parent.parent` | Base path for all paths | [app/config.py:15]() |
| `WORKSPACE_ROOT` | `PROJECT_ROOT / "workspace"` | Agent workspace directory | [app/config.py:16]() |
| Config directory | `PROJECT_ROOT / "config"` | Configuration files location | [app/config.py:220, 223]() |
| MCP config | `PROJECT_ROOT / "config" / "mcp.json"` | MCP server definitions | [app/config.py:151]() |

**Sources:** [app/config.py:10-16](), [app/config.py:217-226](), [app/config.py:148-172]()

---

# Page: LLM Configuration

# LLM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/base.py](app/agent/base.py)
- [app/bedrock.py](app/bedrock.py)
- [app/config.py](app/config.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/base.py](app/tool/base.py)
- [config/config.example-daytona.toml](config/config.example-daytona.toml)
- [config/config.example-model-jiekouai.toml](config/config.example-model-jiekouai.toml)
- [config/config.example.toml](config/config.example.toml)

</details>



## Purpose and Scope

This document details the configuration of Large Language Models (LLMs) in OpenManus, including provider-specific settings, API credentials, token management, and vision model configuration. For information about the overall configuration system architecture, see [Configuration Architecture](#2.1). For configuring other system components, see [Browser and Search Configuration](#2.3) and [Sandbox and MCP Configuration](#2.4).

## Configuration File Structure

LLM configuration is defined in `config.toml` using TOML format. The primary configuration block is `[llm]`, with optional specialized configurations for vision models and alternative providers.

### Basic Configuration Format

```toml
[llm]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "YOUR_API_KEY"
max_tokens = 8192
temperature = 0.0
```

**Sources:** [config/config.example.toml:1-7]()

### Configuration to Code Mapping

```mermaid
graph TB
    subgraph "Configuration File"
        TOML["config.toml<br/>[llm] section"]
        VisionTOML["[llm.vision] section"]
    end
    
    subgraph "Config Module (app/config.py)"
        Config["Config Singleton<br/>_load_initial_config()"]
        RawConfig["raw_config dict<br/>from tomllib.load()"]
        LLMSettings["LLMSettings<br/>Pydantic Model"]
        AppConfig["AppConfig<br/>llm: Dict[str, LLMSettings]"]
    end
    
    subgraph "LLM Module (app/llm.py)"
        LLMClass["LLM Class<br/>__init__(config_name)"]
        DefaultLLM["LLM('default')"]
        VisionLLM["LLM('vision')"]
        Client["client: AsyncOpenAI<br/>or BedrockClient"]
    end
    
    TOML --> RawConfig
    VisionTOML --> RawConfig
    RawConfig --> Config
    Config --> LLMSettings
    LLMSettings --> AppConfig
    AppConfig --> LLMClass
    LLMClass --> DefaultLLM
    LLMClass --> VisionLLM
    DefaultLLM --> Client
    VisionLLM --> Client
    
    style TOML fill:#f9f9f9
    style Config fill:#f9f9f9
    style LLMClass fill:#f9f9f9
```

**Sources:** [app/config.py:228-249](), [app/llm.py:177-228]()

## LLMSettings Model

The `LLMSettings` Pydantic model defines the schema and validation for LLM configuration parameters.

### Model Definition

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `model` | str | Yes | - | Model identifier (e.g., "claude-3-7-sonnet-20250219") |
| `base_url` | str | Yes | - | API endpoint URL |
| `api_key` | str | Yes | - | Authentication key |
| `max_tokens` | int | No | 4096 | Maximum tokens per response |
| `max_input_tokens` | Optional[int] | No | None | Maximum cumulative input tokens (None = unlimited) |
| `temperature` | float | No | 1.0 | Sampling temperature (0.0-2.0) |
| `api_type` | str | Yes | - | Provider type identifier |
| `api_version` | str | Yes | - | API version (mainly for Azure) |

**Sources:** [app/config.py:19-31]()

### Default Settings Construction

The configuration loader creates a `default` settings object from the base `[llm]` section and merges it with any named subsections:

```python
default_settings = {
    "model": base_llm.get("model"),
    "base_url": base_llm.get("base_url"),
    "api_key": base_llm.get("api_key"),
    "max_tokens": base_llm.get("max_tokens", 4096),
    "max_input_tokens": base_llm.get("max_input_tokens"),
    "temperature": base_llm.get("temperature", 1.0),
    "api_type": base_llm.get("api_type", ""),
    "api_version": base_llm.get("api_version", ""),
}
```

**Sources:** [app/config.py:240-249]()

## Multi-Provider Support

OpenManus supports multiple LLM providers through a unified configuration interface. Each provider requires different `api_type` and connection parameters.

### Supported Providers

```mermaid
graph LR
    subgraph "LLM Initialization"
        Init["LLM.__init__()"]
        APIType{"api_type"}
    end
    
    subgraph "Client Implementations"
        AzureClient["AsyncAzureOpenAI<br/>api_version required"]
        AWSClient["BedrockClient<br/>boto3 runtime"]
        OpenAIClient["AsyncOpenAI<br/>standard OpenAI API"]
    end
    
    Init --> APIType
    APIType -->|"azure"| AzureClient
    APIType -->|"aws"| AWSClient
    APIType -->|"default/openai/ollama/jiekou"| OpenAIClient
    
    style Init fill:#f9f9f9
    style AzureClient fill:#f9f9f9
    style AWSClient fill:#f9f9f9
    style OpenAIClient fill:#f9f9f9
```

**Sources:** [app/llm.py:216-226]()

### OpenAI Configuration

Standard OpenAI API configuration:

```toml
[llm]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "YOUR_API_KEY"
max_tokens = 8192
temperature = 0.0
```

**Sources:** [config/config.example.toml:1-7]()

### Azure OpenAI Configuration

Azure requires `api_type = "azure"`, `api_version`, and Azure-specific endpoint format:

```toml
[llm]
api_type = "azure"
model = "YOUR_MODEL_NAME"
base_url = "{YOUR_AZURE_ENDPOINT}/openai/deployments/{AZURE_DEPLOYMENT_ID}"
api_key = "AZURE_API_KEY"
max_tokens = 8096
temperature = 0.0
api_version = "2024-08-01-preview"
```

The Azure client is initialized with these specific parameters:

```python
if self.api_type == "azure":
    self.client = AsyncAzureOpenAI(
        base_url=self.base_url,
        api_key=self.api_key,
        api_version=self.api_version,
    )
```

**Sources:** [config/config.example.toml:17-24](), [app/llm.py:216-221]()

### AWS Bedrock Configuration

AWS Bedrock uses `api_type = "aws"` and connects via boto3:

```toml
[llm]
api_type = "aws"
model = "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
base_url = "bedrock-runtime.us-west-2.amazonaws.com"
max_tokens = 8192
temperature = 1.0
api_key = "bear"  # Required but not used; AWS credentials from environment
```

The `BedrockClient` adapter translates OpenAI-format requests to Bedrock's Converse API:

**Sources:** [config/config.example.toml:9-15](), [app/llm.py:222-224](), [app/bedrock.py:37-46]()

### Ollama Configuration

Ollama uses local models with `api_type = "ollama"`:

```toml
[llm]
api_type = "ollama"
model = "llama3.2"
base_url = "http://localhost:11434/v1"
api_key = "ollama"
max_tokens = 4096
temperature = 0.0
```

**Sources:** [config/config.example.toml:26-32]()

### Jiekou.AI Configuration

Jiekou.AI provides Claude models through OpenAI-compatible API:

```toml
[llm]
api_type = "jiekou"
model = "claude-sonnet-4-5-20250929"
base_url = "https://api.jiekou.ai/openai"
api_key = "your_jiekou_api_key"
max_tokens = 64000
temperature = 0.0
```

**Sources:** [config/config.example.toml:34-40](), [config/config.example-model-jiekouai.toml:2-8]()

## Vision Model Configuration

Vision models are configured in the `[llm.vision]` subsection for handling image inputs. This creates a separate LLM instance accessible via `LLM('vision')`.

### Vision Configuration Structure

```toml
[llm.vision]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "YOUR_API_KEY"
max_tokens = 8192
temperature = 0.0
```

Vision models support the same parameters as standard models and can use any provider. The key difference is that these models are used when base64-encoded images are present in messages.

**Sources:** [config/config.example.toml:43-48]()

### Multimodal Model Detection

The `LLM` class maintains a list of models that support vision inputs:

```python
MULTIMODAL_MODELS = [
    "gpt-4-vision-preview",
    "gpt-4o",
    "gpt-4o-mini",
    "claude-3-opus-20240229",
    "claude-3-sonnet-20240229",
    "claude-3-haiku-20240307",
]
```

Image content is only included in API requests when the model supports multimodal inputs:

```python
supports_images = self.model in MULTIMODAL_MODELS
messages = self.format_messages(messages, supports_images)
```

**Sources:** [app/llm.py:35-42](), [app/llm.py:388-395]()

## Named Configuration System

OpenManus supports multiple named LLM configurations beyond `default` and `vision`. Each named configuration inherits from `default` and overrides specific parameters.

### Configuration Dictionary Structure

```mermaid
graph TB
    subgraph "Configuration Loading"
        BaseConfig["Base [llm] config"]
        VisionOverride["[llm.vision] override"]
        OtherOverrides["Other [llm.xxx] overrides"]
    end
    
    subgraph "Generated Structure"
        ConfigDict["config_dict['llm']"]
        Default["'default': base settings"]
        Vision["'vision': default + vision overrides"]
        Named["'custom_name': default + custom overrides"]
    end
    
    subgraph "LLM Instantiation"
        LLMInit["LLM(config_name)"]
        GetConfig["llm_config.get(config_name, default)"]
    end
    
    BaseConfig --> Default
    BaseConfig --> Vision
    BaseConfig --> Named
    VisionOverride --> Vision
    OtherOverrides --> Named
    
    Default --> ConfigDict
    Vision --> ConfigDict
    Named --> ConfigDict
    
    ConfigDict --> LLMInit
    LLMInit --> GetConfig
    
    style BaseConfig fill:#f9f9f9
    style ConfigDict fill:#f9f9f9
    style LLMInit fill:#f9f9f9
```

The configuration loader creates this structure by extracting nested configurations:

```python
llm_overrides = {
    k: v for k, v in raw_config.get("llm", {}).items() if isinstance(v, dict)
}

config_dict = {
    "llm": {
        "default": default_settings,
        **{
            name: {**default_settings, **override_config}
            for name, override_config in llm_overrides.items()
        },
    },
}
```

**Sources:** [app/config.py:236-320]()

### LLM Instance Retrieval

The `LLM` class implements a singleton pattern per configuration name:

```python
class LLM:
    _instances: Dict[str, "LLM"] = {}

    def __new__(cls, config_name: str = "default", llm_config: Optional[LLMSettings] = None):
        if config_name not in cls._instances:
            instance = super().__new__(cls)
            instance.__init__(config_name, llm_config)
            cls._instances[config_name] = instance
        return cls._instances[config_name]
```

When initializing an LLM instance:

```python
llm_config = llm_config or config.llm
llm_config = llm_config.get(config_name, llm_config["default"])
```

**Sources:** [app/llm.py:174-184](), [app/llm.py:186-199]()

## Token Management Configuration

Token management controls both per-request and cumulative token usage.

### Token Configuration Parameters

| Parameter | Type | Scope | Purpose |
|-----------|------|-------|---------|
| `max_tokens` | int | Per-request | Maximum tokens in a single LLM response |
| `max_input_tokens` | Optional[int] | Cumulative | Total input token budget across all requests |
| `temperature` | float | Per-request | Sampling randomness (0.0 = deterministic, 2.0 = creative) |

### Token Counting System

```mermaid
graph TB
    subgraph "Token Counter Initialization"
        LLMInit["LLM.__init__()"]
        Tokenizer["tiktoken.encoding_for_model()"]
        Fallback["tiktoken.get_encoding('cl100k_base')"]
        TokenCounter["TokenCounter(tokenizer)"]
    end
    
    subgraph "Token Counting Methods"
        CountText["count_text(text)"]
        CountImage["count_image(image_item)"]
        CountContent["count_content(content)"]
        CountToolCalls["count_tool_calls(tool_calls)"]
        CountMessages["count_message_tokens(messages)"]
    end
    
    subgraph "Token Tracking"
        CheckLimit["check_token_limit(input_tokens)"]
        UpdateCount["update_token_count(input, completion)"]
        TotalInput["total_input_tokens"]
        TotalCompletion["total_completion_tokens"]
    end
    
    LLMInit --> Tokenizer
    Tokenizer -->|KeyError| Fallback
    Tokenizer --> TokenCounter
    Fallback --> TokenCounter
    
    TokenCounter --> CountText
    TokenCounter --> CountImage
    TokenCounter --> CountContent
    TokenCounter --> CountToolCalls
    TokenCounter --> CountMessages
    
    CountMessages --> CheckLimit
    CheckLimit --> UpdateCount
    UpdateCount --> TotalInput
    UpdateCount --> TotalCompletion
    
    style LLMInit fill:#f9f9f9
    style TokenCounter fill:#f9f9f9
    style CheckLimit fill:#f9f9f9
```

The `TokenCounter` class implements OpenAI's token counting methodology:

**Sources:** [app/llm.py:45-172](), [app/llm.py:200-228]()

### Cumulative Token Limits

When `max_input_tokens` is set, the LLM class enforces a cumulative budget:

```python
self.max_input_tokens = (
    llm_config.max_input_tokens
    if hasattr(llm_config, "max_input_tokens")
    else None
)

def check_token_limit(self, input_tokens: int) -> bool:
    if self.max_input_tokens is not None:
        return (self.total_input_tokens + input_tokens) <= self.max_input_tokens
    return True
```

If the limit is exceeded, a `TokenLimitExceeded` exception is raised:

```python
if not self.check_token_limit(input_tokens):
    error_message = self.get_limit_error_message(input_tokens)
    raise TokenLimitExceeded(error_message)
```

**Sources:** [app/llm.py:203-207](), [app/llm.py:249-264](), [app/llm.py:400-404]()

### Image Token Calculation

For vision models, image tokens are calculated based on detail level:

```python
def count_image(self, image_item: dict) -> int:
    detail = image_item.get("detail", "medium")
    
    if detail == "low":
        return self.LOW_DETAIL_IMAGE_TOKENS  # 85 tokens
    
    if detail == "high" or detail == "medium":
        if "dimensions" in image_item:
            width, height = image_item["dimensions"]
            return self._calculate_high_detail_tokens(width, height)
```

High-detail calculation follows OpenAI's specification:
1. Scale to fit in 2048×2048 square
2. Scale shortest side to 768px
3. Count 512px tiles (170 tokens each)
4. Add 85 base tokens

**Sources:** [app/llm.py:64-116]()

## Configuration Access Patterns

### Accessing Configuration in Code

The singleton `Config` instance provides access to LLM settings:

```python
from app.config import config

# Access default LLM settings
default_llm_settings = config.llm["default"]

# Access vision LLM settings
vision_llm_settings = config.llm["vision"]

# Create LLM instance with specific config
llm = LLM(config_name="default")
vision_llm = LLM(config_name="vision")
```

### Agent LLM Initialization

Agents typically initialize their LLM based on their name:

```python
class BaseAgent(BaseModel, ABC):
    llm: LLM = Field(default_factory=LLM, description="Language model instance")
    
    @model_validator(mode="after")
    def initialize_agent(self) -> "BaseAgent":
        if self.llm is None or not isinstance(self.llm, LLM):
            self.llm = LLM(config_name=self.name.lower())
        return self
```

This allows per-agent LLM configuration by creating `[llm.agent_name]` sections in the config file.

**Sources:** [app/agent/base.py:33](), [app/agent/base.py:49-56]()

## Configuration Validation

The configuration system validates LLM settings at load time using Pydantic:

### Validation Flow

```mermaid
graph TB
    subgraph "Loading Phase"
        LoadTOML["tomllib.load(config.toml)"]
        RawDict["raw_config dict"]
    end
    
    subgraph "Extraction Phase"
        ExtractBase["Extract base [llm] values"]
        ExtractOverrides["Extract nested [llm.*] dicts"]
        MergeDefaults["Merge with defaults"]
    end
    
    subgraph "Validation Phase"
        CreateSettings["LLMSettings(**config_dict)"]
        PydanticValidation["Pydantic validation:<br/>- Required fields<br/>- Type checking<br/>- Default values"]
        ValidationError["ValidationError<br/>if invalid"]
    end
    
    subgraph "Final Configuration"
        AppConfigCreate["AppConfig(llm=settings_dict)"]
        ConfigInstance["Config._config<br/>AppConfig instance"]
    end
    
    LoadTOML --> RawDict
    RawDict --> ExtractBase
    RawDict --> ExtractOverrides
    ExtractBase --> MergeDefaults
    ExtractOverrides --> MergeDefaults
    MergeDefaults --> CreateSettings
    CreateSettings --> PydanticValidation
    PydanticValidation -->|Valid| AppConfigCreate
    PydanticValidation -->|Invalid| ValidationError
    AppConfigCreate --> ConfigInstance
    
    style LoadTOML fill:#f9f9f9
    style CreateSettings fill:#f9f9f9
    style PydanticValidation fill:#f9f9f9
```

**Sources:** [app/config.py:228-330]()

## Configuration Examples by Use Case

### Development with Local Models

```toml
[llm]
api_type = "ollama"
model = "llama3.2"
base_url = "http://localhost:11434/v1"
api_key = "ollama"
max_tokens = 4096
temperature = 0.0

[llm.vision]
api_type = "ollama"
model = "llama3.2-vision"
base_url = "http://localhost:11434/v1"
api_key = "ollama"
max_tokens = 4096
temperature = 0.0
```

**Sources:** [config/config.example.toml:26-32](), [config/config.example.toml:50-56]()

### Production with Claude

```toml
[llm]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "sk-ant-..."
max_tokens = 8192
max_input_tokens = 100000  # Budget control
temperature = 0.0

[llm.vision]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "sk-ant-..."
max_tokens = 8192
temperature = 0.0
```

**Sources:** [config/config.example.toml:1-7](), [config/config.example.toml:43-48]()

### Enterprise with Azure OpenAI

```toml
[llm]
api_type = "azure"
model = "gpt-4o-mini"
base_url = "https://your-resource.openai.azure.com/openai/deployments/gpt-4o-mini"
api_key = "your-azure-key"
max_tokens = 8096
temperature = 0.0
api_version = "2024-08-01-preview"

[llm.vision]
api_type = "azure"
model = "gpt-4o"
base_url = "https://your-resource.openai.azure.com/openai/deployments/gpt-4o"
api_key = "your-azure-key"
max_tokens = 8096
temperature = 0.0
api_version = "2024-08-01-preview"
```

**Sources:** [config/config.example.toml:17-24]()

### AWS Bedrock Deployment

```toml
[llm]
api_type = "aws"
model = "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
base_url = "bedrock-runtime.us-west-2.amazonaws.com"
max_tokens = 8192
temperature = 1.0
api_key = "bear"  # AWS credentials from environment
```

Note: AWS credentials must be configured via environment variables or AWS configuration files. The `api_key` field is required by the schema but not used for authentication.

**Sources:** [config/config.example.toml:9-15]()

---

**Complete Sources:** [config/config.example.toml](), [config/config.example-daytona.toml](), [config/config.example-model-jiekouai.toml](), [app/config.py:19-31](), [app/config.py:174-330](), [app/llm.py:45-228](), [app/llm.py:354-767](), [app/bedrock.py:37-335](), [app/agent/base.py:33](), [app/agent/base.py:49-56]()

---

# Page: Browser and Search Configuration

# Browser and Search Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/config.py](app/config.py)
- [app/tool/browser_use_tool.py](app/tool/browser_use_tool.py)
- [app/tool/python_execute.py](app/tool/python_execute.py)
- [app/tool/search/__init__.py](app/tool/search/__init__.py)
- [app/tool/search/baidu_search.py](app/tool/search/baidu_search.py)
- [app/tool/search/base.py](app/tool/search/base.py)
- [app/tool/search/bing_search.py](app/tool/search/bing_search.py)
- [app/tool/search/duckduckgo_search.py](app/tool/search/duckduckgo_search.py)
- [app/tool/search/google_search.py](app/tool/search/google_search.py)
- [app/tool/web_search.py](app/tool/web_search.py)
- [config/config.example-daytona.toml](config/config.example-daytona.toml)
- [config/config.example-model-jiekouai.toml](config/config.example-model-jiekouai.toml)
- [config/config.example.toml](config/config.example.toml)

</details>



This page documents the browser automation and web search configuration options in OpenManus. These settings control how agents interact with web content through the `BrowserUseTool` and perform web searches using the `WebSearch` tool.

For the overall configuration architecture, see page 2.1. For LLM configuration, see page 2.2. For sandbox and MCP configuration, see page 2.4.

## Overview

Browser and search configurations are defined in the `[browser]` and `[search]` sections of `config.toml`. These settings are loaded into Pydantic models (`BrowserSettings` and `SearchSettings`) that provide type validation and default values.

### Configuration Flow

**Browser and Search Configuration Architecture**

```mermaid
graph TB
    subgraph "Configuration File"
        TOML["config.toml"]
        BROWSER_SECTION["[browser] section"]
        PROXY_SECTION["[browser.proxy] section"]
        SEARCH_SECTION["[search] section"]
    end
    
    subgraph "Pydantic Models"
        CONFIG_CLASS["Config singleton"]
        BROWSER_SETTINGS["BrowserSettings"]
        PROXY_SETTINGS["ProxySettings"]
        SEARCH_SETTINGS["SearchSettings"]
    end
    
    subgraph "Tool Implementation"
        BROWSER_USE_TOOL["BrowserUseTool"]
        BROWSER_CONFIG["BrowserConfig"]
        BROWSER_CONTEXT["BrowserContext"]
        WEB_SEARCH["WebSearch"]
        SEARCH_ENGINES["Search Engine Implementations"]
    end
    
    TOML --> BROWSER_SECTION
    TOML --> PROXY_SECTION
    TOML --> SEARCH_SECTION
    
    BROWSER_SECTION --> CONFIG_CLASS
    PROXY_SECTION --> CONFIG_CLASS
    SEARCH_SECTION --> CONFIG_CLASS
    
    CONFIG_CLASS --> BROWSER_SETTINGS
    CONFIG_CLASS --> PROXY_SETTINGS
    CONFIG_CLASS --> SEARCH_SETTINGS
    
    BROWSER_SETTINGS --> BROWSER_USE_TOOL
    PROXY_SETTINGS --> BROWSER_SETTINGS
    BROWSER_USE_TOOL --> BROWSER_CONFIG
    BROWSER_CONFIG --> BROWSER_CONTEXT
    
    SEARCH_SETTINGS --> WEB_SEARCH
    WEB_SEARCH --> SEARCH_ENGINES
```

Sources: [app/config.py:69-92](), [app/config.py:33-37](), [app/config.py:39-61](), [app/tool/browser_use_tool.py:141-188](), [app/tool/web_search.py:156-199]()

## Browser Automation Configuration

The `[browser]` section in `config.toml` controls browser automation behavior for the `BrowserUseTool`. Configuration options include display mode, security settings, browser connection methods, proxy settings, and content extraction limits.

### BrowserSettings Model

The `BrowserSettings` class [app/config.py:69-92]() defines the following configuration fields:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `headless` | `bool` | `False` | Run browser without visible window |
| `disable_security` | `bool` | `True` | Disable CORS, CSP, and other security features |
| `extra_chromium_args` | `List[str]` | `[]` | Additional command-line arguments for Chromium |
| `chrome_instance_path` | `Optional[str]` | `None` | Path to existing Chrome/Chromium executable |
| `wss_url` | `Optional[str]` | `None` | WebSocket URL for remote browser connection |
| `cdp_url` | `Optional[str]` | `None` | Chrome DevTools Protocol endpoint URL |
| `proxy` | `Optional[ProxySettings]` | `None` | Proxy configuration (see below) |
| `max_content_length` | `int` | `2000` | Maximum character length for content extraction |

### ProxySettings Model

The `ProxySettings` class [app/config.py:33-37]() configures HTTP proxy:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `server` | `str` | Required | Proxy server address (e.g., `"http://proxy:8080"`) |
| `username` | `Optional[str]` | `None` | Proxy authentication username |
| `password` | `Optional[str]` | `None` | Proxy authentication password |

### Browser Connection Methods

**Browser Connection Architecture**

```mermaid
graph TB
    subgraph "Configuration Options"
        LOCAL["Local Browser<br/>default mode"]
        INSTANCE["Existing Instance<br/>chrome_instance_path"]
        WSS["Remote WebSocket<br/>wss_url"]
        CDP["CDP Endpoint<br/>cdp_url"]
    end
    
    subgraph "BrowserUseTool Initialization"
        ENSURE["_ensure_browser_initialized()"]
        BROWSER_CONFIG_KWARGS["browser_config_kwargs dict"]
        BROWSER_USE_BROWSER["BrowserUseBrowser"]
        BROWSER_CONFIG_CLASS["BrowserConfig"]
    end
    
    subgraph "Browser Context"
        NEW_CONTEXT["browser.new_context()"]
        BROWSER_CONTEXT["BrowserContext"]
        PAGE["Current Page"]
    end
    
    LOCAL --> ENSURE
    INSTANCE --> BROWSER_CONFIG_KWARGS
    WSS --> BROWSER_CONFIG_KWARGS
    CDP --> BROWSER_CONFIG_KWARGS
    
    ENSURE --> BROWSER_CONFIG_KWARGS
    BROWSER_CONFIG_KWARGS --> BROWSER_CONFIG_CLASS
    BROWSER_CONFIG_CLASS --> BROWSER_USE_BROWSER
    BROWSER_USE_BROWSER --> NEW_CONTEXT
    NEW_CONTEXT --> BROWSER_CONTEXT
    BROWSER_CONTEXT --> PAGE
```

Sources: [app/tool/browser_use_tool.py:141-188]()

The `BrowserUseTool` supports four connection methods:

1. **Local Browser** (default): Launches a new Chromium instance
2. **Existing Instance**: Connects to Chrome via executable path (`chrome_instance_path`)
3. **WebSocket**: Connects to remote browser via WebSocket URL (`wss_url`)
4. **CDP**: Connects via Chrome DevTools Protocol endpoint (`cdp_url`)

### Configuration Loading in BrowserUseTool

**Browser Configuration Loading Flow**

```mermaid
sequenceDiagram
    participant TOOL as "BrowserUseTool"
    participant CONFIG as "config singleton"
    participant SETTINGS as "BrowserSettings"
    participant BROWSER as "BrowserUseBrowser"
    
    TOOL->>CONFIG: "Access config.browser_config"
    CONFIG->>SETTINGS: "Return BrowserSettings instance"
    
    alt Browser Config Exists
        TOOL->>TOOL: "Create browser_config_kwargs"
        
        opt Proxy Configured
            TOOL->>SETTINGS: "Get proxy settings"
            SETTINGS->>TOOL: "ProxySettings(server, username, password)"
            TOOL->>TOOL: "Add ProxySettings to kwargs"
        end
        
        TOOL->>TOOL: "Copy browser attributes<br/>(headless, disable_security, etc.)"
        
        TOOL->>BROWSER: "BrowserUseBrowser(BrowserConfig(**kwargs))"
    else No Browser Config
        TOOL->>BROWSER: "BrowserUseBrowser(BrowserConfig(headless=False,<br/>disable_security=True))"
    end
```

Sources: [app/tool/browser_use_tool.py:141-172]()

The loading process in `_ensure_browser_initialized()` [app/tool/browser_use_tool.py:141-188]():

1. Checks if `config.browser_config` exists [app/tool/browser_use_tool.py:146]()
2. If proxy is configured, converts to `browser_use.ProxySettings` [app/tool/browser_use_tool.py:148-155]()
3. Filters valid browser attributes [app/tool/browser_use_tool.py:157-170]()
4. Creates `BrowserConfig` with merged settings [app/tool/browser_use_tool.py:172]()
5. Initializes `BrowserUseBrowser` instance [app/tool/browser_use_tool.py:172]()

### Configuration Example

```toml
[browser]
# Display and security settings
headless = false
disable_security = true

# Additional Chromium arguments
extra_chromium_args = ["--no-sandbox", "--disable-dev-shm-usage"]

# Connection to existing Chrome instance
chrome_instance_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Content extraction limit
max_content_length = 2000

# Proxy configuration
[browser.proxy]
server = "http://proxy.example.com:8080"
username = "proxy_user"
password = "proxy_pass"
```

### Default Behavior

If the `[browser]` section is omitted from `config.toml`, the `BrowserUseTool` uses these defaults [app/tool/browser_use_tool.py:144]():

- `headless = False` (visible browser window)
- `disable_security = True` (security features disabled for automation)

Sources: [config/config.example.toml:58-78](), [app/config.py:69-92](), [app/config.py:33-37](), [app/tool/browser_use_tool.py:141-188]()

## Search Engine Configuration

The `[search]` section in `config.toml` controls web search behavior for the `WebSearch` tool, including search engine selection, automatic fallback mechanisms, retry logic, and result localization.

### SearchSettings Model

The `SearchSettings` class [app/config.py:39-61]() defines these configuration fields:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `engine` | `str` | `"Google"` | Primary search engine to use first |
| `fallback_engines` | `List[str]` | `["DuckDuckGo", "Baidu", "Bing"]` | Engines to try if primary fails |
| `retry_delay` | `int` | `60` | Seconds to wait before retrying all engines after rate limits |
| `max_retries` | `int` | `3` | Maximum number of full retry cycles |
| `lang` | `str` | `"en"` | Language code for search results (ISO 639-1) |
| `country` | `str` | `"us"` | Country code for search results (ISO 3166-1) |

### Supported Search Engines

The `WebSearch` tool [app/tool/web_search.py:156-199]() supports four search engines through the `_search_engine` dictionary [app/tool/web_search.py:193-198]():

| Engine Name | Implementation Class | Module |
|-------------|---------------------|--------|
| `"google"` | `GoogleSearchEngine` | [app/tool/search/google_search.py:8-33]() |
| `"baidu"` | `BaiduSearchEngine` | [app/tool/search/baidu_search.py:8-54]() |
| `"duckduckgo"` | `DuckDuckGoSearchEngine` | [app/tool/search/duckduckgo_search.py:8-57]() |
| `"bing"` | `BingSearchEngine` | [app/tool/search/bing_search.py:38-144]() |

All engines implement the `WebSearchEngine` base class [app/tool/search/base.py:20-40]() with the `perform_search()` method.

### Search Engine Fallback Mechanism

**Search Fallback and Retry Flow**

```mermaid
sequenceDiagram
    participant CLIENT as "Agent/User"
    participant WEB_SEARCH as "WebSearch.execute()"
    participant TRY_ALL as "_try_all_engines()"
    participant ORDER as "_get_engine_order()"
    participant PERFORM as "_perform_search_with_engine()"
    participant ENGINES as "Search Engines"
    
    CLIENT->>WEB_SEARCH: "query, num_results"
    WEB_SEARCH->>WEB_SEARCH: "Get config: retry_delay, max_retries"
    
    loop retry_count in range(max_retries + 1)
        WEB_SEARCH->>TRY_ALL: "Try all engines"
        TRY_ALL->>ORDER: "Get engine order"
        ORDER->>TRY_ALL: "[primary, fallback1, fallback2, ...]"
        
        loop For each engine in order
            TRY_ALL->>PERFORM: "engine, query, num_results"
            PERFORM->>ENGINES: "perform_search()"
            
            alt Search Successful
                ENGINES->>PERFORM: "SearchItem list"
                PERFORM->>TRY_ALL: "SearchItem list"
                TRY_ALL->>WEB_SEARCH: "Results found"
                WEB_SEARCH->>CLIENT: "SearchResponse(success)"
            else Search Failed
                ENGINES->>PERFORM: "Exception / Empty results"
                PERFORM->>TRY_ALL: "Empty list"
                Note over TRY_ALL: "Try next engine"
            end
        end
        
        alt All engines failed
            TRY_ALL->>WEB_SEARCH: "Empty list"
            
            alt retry_count < max_retries
                WEB_SEARCH->>WEB_SEARCH: "Wait retry_delay seconds"
                Note over WEB_SEARCH: "Retry all engines"
            else Final retry failed
                WEB_SEARCH->>CLIENT: "SearchResponse(error)"
            end
        end
    end
```

Sources: [app/tool/web_search.py:201-288](), [app/tool/web_search.py:290-327](), [app/tool/web_search.py:360-385]()

### Search Execution Flow

The `WebSearch.execute()` method [app/tool/web_search.py:201-288]() implements this flow:

1. **Load Configuration**: Retrieves `retry_delay`, `max_retries`, `lang`, and `country` from `config.search_config` [app/tool/web_search.py:223-247]()

2. **Retry Loop**: Attempts search up to `max_retries + 1` times [app/tool/web_search.py:252]()

3. **Try All Engines**: `_try_all_engines()` [app/tool/web_search.py:290-327]() executes:
   - Calls `_get_engine_order()` to determine engine sequence [app/tool/web_search.py:294]()
   - Tries each engine via `_perform_search_with_engine()` [app/tool/web_search.py:300-302]()
   - Returns results on first successful engine [app/tool/web_search.py:313-323]()

4. **Fallback Wait**: If all engines fail, waits `retry_delay` seconds before next retry [app/tool/web_search.py:273-277]()

5. **Content Fetching**: Optionally fetches full page content using `WebContentFetcher` [app/tool/web_search.py:257-258]()

### Engine Order Determination

The `_get_engine_order()` method [app/tool/web_search.py:360-385]() constructs the engine priority:

```python
# Pseudocode representation
engine_order = []
if preferred_engine in available_engines:
    engine_order.append(preferred_engine)
    
for fallback in fallback_engines:
    if fallback in available_engines and fallback not in engine_order:
        engine_order.append(fallback)
        
for engine in available_engines:
    if engine not in engine_order:
        engine_order.append(engine)
```

Example: With `engine = "Google"` and `fallback_engines = ["DuckDuckGo", "Bing"]`, the order is:
1. `"google"`
2. `"duckduckgo"`
3. `"bing"`
4. `"baidu"` (remaining engine)

### Configuration Example

```toml
[search]
# Primary search engine
engine = "Google"

# Fallback engines in order
fallback_engines = ["DuckDuckGo", "Baidu", "Bing"]

# Retry configuration
retry_delay = 60
max_retries = 3

# Localization
lang = "en"
country = "us"
```

### Alternative Engine Configurations

**Chinese search prioritization:**
```toml
[search]
engine = "Baidu"
fallback_engines = ["Bing", "Google", "DuckDuckGo"]
lang = "zh"
country = "cn"
```

**Privacy-focused configuration:**
```toml
[search]
engine = "DuckDuckGo"
fallback_engines = ["Bing"]
lang = "en"
country = "us"
```

### Default Behavior

If the `[search]` section is omitted, the `WebSearch` tool uses these defaults [app/config.py:39-61]():

- `engine = "Google"`
- `fallback_engines = ["DuckDuckGo", "Baidu", "Bing"]`
- `retry_delay = 60`
- `max_retries = 3`
- `lang = "en"`
- `country = "us"`

Sources: [config/config.example.toml:80-93](), [app/config.py:39-61](), [app/tool/web_search.py:156-409](), [app/tool/search/base.py:20-40]()

## Integration with Tools

Both browser and search configurations are accessed through the `config` singleton and consumed by their respective tools during initialization and execution.

### BrowserUseTool Integration

**Browser Configuration Usage in BrowserUseTool**

```mermaid
graph TB
    subgraph "Configuration Access"
        CONFIG_SINGLETON["config singleton"]
        BROWSER_CONFIG_PROP["config.browser_config property"]
        BROWSER_SETTINGS_INSTANCE["BrowserSettings or None"]
    end
    
    subgraph "BrowserUseTool Initialization"
        TOOL_INSTANCE["BrowserUseTool instance"]
        ENSURE_INIT["_ensure_browser_initialized()"]
        CONFIG_KWARGS["browser_config_kwargs dict"]
    end
    
    subgraph "Browser-Use Library"
        BROWSER_CONFIG_OBJ["BrowserConfig object"]
        BROWSER_USE_BROWSER_OBJ["BrowserUseBrowser instance"]
        BROWSER_CONTEXT_OBJ["BrowserContext instance"]
    end
    
    TOOL_INSTANCE --> ENSURE_INIT
    ENSURE_INIT --> CONFIG_SINGLETON
    CONFIG_SINGLETON --> BROWSER_CONFIG_PROP
    BROWSER_CONFIG_PROP --> BROWSER_SETTINGS_INSTANCE
    
    BROWSER_SETTINGS_INSTANCE --> CONFIG_KWARGS
    CONFIG_KWARGS --> BROWSER_CONFIG_OBJ
    BROWSER_CONFIG_OBJ --> BROWSER_USE_BROWSER_OBJ
    BROWSER_USE_BROWSER_OBJ --> BROWSER_CONTEXT_OBJ
```

Sources: [app/tool/browser_use_tool.py:141-188]()

The `BrowserUseTool` accesses configuration through:

```python
# From BrowserUseTool._ensure_browser_initialized()
if config.browser_config:
    # Access BrowserSettings fields
    proxy_config = config.browser_config.proxy
    headless = config.browser_config.headless
    disable_security = config.browser_config.disable_security
    # ... etc
```

### WebSearch Integration

**Search Configuration Usage in WebSearch**

```mermaid
graph TB
    subgraph "Configuration Access"
        CONFIG_SINGLETON["config singleton"]
        SEARCH_CONFIG_PROP["config.search_config property"]
        SEARCH_SETTINGS_INSTANCE["SearchSettings or None"]
    end
    
    subgraph "WebSearch Methods"
        EXECUTE["execute() method"]
        GET_ENGINE_ORDER["_get_engine_order() method"]
        TRY_ALL_ENGINES["_try_all_engines() method"]
    end
    
    subgraph "Configuration Fields Used"
        ENGINE["engine field"]
        FALLBACKS["fallback_engines field"]
        RETRY["retry_delay field"]
        MAX_RETRIES["max_retries field"]
        LANG["lang field"]
        COUNTRY["country field"]
    end
    
    subgraph "Search Engines"
        GOOGLE["GoogleSearchEngine"]
        BAIDU["BaiduSearchEngine"]
        DDG["DuckDuckGoSearchEngine"]
        BING["BingSearchEngine"]
    end
    
    EXECUTE --> CONFIG_SINGLETON
    GET_ENGINE_ORDER --> CONFIG_SINGLETON
    CONFIG_SINGLETON --> SEARCH_CONFIG_PROP
    SEARCH_CONFIG_PROP --> SEARCH_SETTINGS_INSTANCE
    
    SEARCH_SETTINGS_INSTANCE --> ENGINE
    SEARCH_SETTINGS_INSTANCE --> FALLBACKS
    SEARCH_SETTINGS_INSTANCE --> RETRY
    SEARCH_SETTINGS_INSTANCE --> MAX_RETRIES
    SEARCH_SETTINGS_INSTANCE --> LANG
    SEARCH_SETTINGS_INSTANCE --> COUNTRY
    
    ENGINE --> GET_ENGINE_ORDER
    FALLBACKS --> GET_ENGINE_ORDER
    RETRY --> EXECUTE
    MAX_RETRIES --> EXECUTE
    LANG --> TRY_ALL_ENGINES
    COUNTRY --> TRY_ALL_ENGINES
    
    GET_ENGINE_ORDER --> GOOGLE
    GET_ENGINE_ORDER --> BAIDU
    GET_ENGINE_ORDER --> DDG
    GET_ENGINE_ORDER --> BING
```

Sources: [app/tool/web_search.py:201-288](), [app/tool/web_search.py:360-385]()

The `WebSearch` tool accesses configuration at multiple points:

```python
# From WebSearch.execute()
retry_delay = getattr(config.search_config, "retry_delay", 60) if config.search_config else 60
max_retries = getattr(config.search_config, "max_retries", 3) if config.search_config else 3
lang = getattr(config.search_config, "lang", "en") if config.search_config else "en"
country = getattr(config.search_config, "country", "us") if config.search_config else "us"

# From WebSearch._get_engine_order()
preferred = getattr(config.search_config, "engine", "google").lower() if config.search_config else "google"
fallbacks = [engine.lower() for engine in config.search_config.fallback_engines] if config.search_config and hasattr(config.search_config, "fallback_engines") else []
```

## Configuration Loading and Validation Process

The configuration system uses a singleton pattern with thread-safe initialization to ensure consistent configuration access across the application.

### Configuration Loading Flow

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant CONFIG as "Config Singleton"
    participant LOADER as "Configuration Loader"
    participant TOML as "TOML Parser"
    participant MODELS as "Pydantic Models"
    participant JSON as "JSON Loader"
    
    APP->>CONFIG: "Access config instance"
    
    alt First Access
        CONFIG->>CONFIG: "Acquire thread lock"
        CONFIG->>LOADER: "_load_initial_config()"
        LOADER->>TOML: "Load config.toml"
        TOML->>LOADER: "Raw configuration dict"
        
        LOADER->>MODELS: "Create BrowserSettings"
        LOADER->>MODELS: "Create SearchSettings" 
        LOADER->>MODELS: "Create SandboxSettings"
        
        LOADER->>JSON: "Load MCP server config"
        JSON->>MODELS: "Create MCPSettings"
        
        LOADER->>MODELS: "Create RunflowSettings"
        
        MODELS->>CONFIG: "Validated AppConfig"
        CONFIG->>CONFIG: "Set _initialized = True"
    end
    
    CONFIG->>APP: "Return configuration"
```

The `Config` class [app/config.py:175-338]() implements the singleton pattern and provides property access to all configuration sections. The loading process includes:

1. **File Resolution**: Looks for `config.toml`, falls back to `config.example.toml` [app/config.py:196-204]()
2. **TOML Parsing**: Uses `tomllib` to parse the configuration file [app/config.py:206-209]()
3. **Model Validation**: Creates Pydantic models with validation and defaults [app/config.py:211-301]()
4. **MCP Integration**: Loads MCP server definitions from separate JSON file [app/config.py:130-152]()

Sources: [app/config.py:175-338](), [app/config.py:196-209](), [app/config.py:130-152]()

---

# Page: Sandbox and MCP Configuration

# Sandbox and MCP Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/mcp.py](app/agent/mcp.py)
- [app/agent/sandbox_agent.py](app/agent/sandbox_agent.py)
- [app/config.py](app/config.py)
- [app/daytona/sandbox.py](app/daytona/sandbox.py)
- [app/mcp/__init__.py](app/mcp/__init__.py)
- [app/mcp/server.py](app/mcp/server.py)
- [app/tool/mcp.py](app/tool/mcp.py)
- [app/tool/tool_collection.py](app/tool/tool_collection.py)
- [config/config.example-daytona.toml](config/config.example-daytona.toml)
- [config/config.example-model-jiekouai.toml](config/config.example-model-jiekouai.toml)
- [config/config.example.toml](config/config.example.toml)
- [config/mcp.example.json](config/mcp.example.json)
- [main.py](main.py)
- [run_mcp.py](run_mcp.py)

</details>



This document details the configuration of sandbox execution environments and Model Context Protocol (MCP) server connections in OpenManus. Sandbox configuration controls isolated execution contexts for code and browser automation, while MCP configuration manages connections to external tool servers.

For general configuration architecture and loading mechanisms, see [Configuration Architecture](#2.1). For other configuration domains, see [LLM Configuration](#2.2) and [Browser and Search Configuration](#2.3).

## Overview

OpenManus provides two types of sandbox environments:
1. **Local Docker Sandbox** - Lightweight, local container-based execution
2. **Daytona Cloud Sandbox** - Full-featured cloud-based sandboxes with VNC and browser support

MCP (Model Context Protocol) configuration enables OpenManus to connect to external tool servers, expanding the agent's capabilities beyond built-in tools.

## Sandbox Configuration (Docker)

The `SandboxSettings` model defines configuration for local Docker-based sandbox execution. This provides a lightweight isolation layer for code execution.

### Configuration Structure

```mermaid
graph TB
    subgraph "TOML Configuration"
        TOML["[sandbox] section<br/>in config.toml"]
    end
    
    subgraph "Pydantic Model"
        SS["SandboxSettings<br/>app/config.py:94-106"]
        
        subgraph "Fields"
            use["use_sandbox: bool"]
            image["image: str"]
            work_dir["work_dir: str"]
            mem["memory_limit: str"]
            cpu["cpu_limit: float"]
            timeout["timeout: int"]
            net["network_enabled: bool"]
        end
    end
    
    subgraph "Runtime Usage"
        Tools["Sandbox-aware<br/>tools"]
    end
    
    TOML --> SS
    SS --> use
    SS --> image
    SS --> work_dir
    SS --> mem
    SS --> cpu
    SS --> timeout
    SS --> net
    
    SS --> Tools
```

**Sources:** [app/config.py:94-106](), [config/config.example.toml:96-105]()

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_sandbox` | `bool` | `false` | Enable Docker sandbox execution |
| `image` | `str` | `"python:3.12-slim"` | Base Docker image for sandbox |
| `work_dir` | `str` | `"/workspace"` | Working directory inside container |
| `memory_limit` | `str` | `"512m"` | Memory limit (e.g., "512m", "1g") |
| `cpu_limit` | `float` | `1.0` | CPU cores allocated |
| `timeout` | `int` | `300` | Default command timeout in seconds |
| `network_enabled` | `bool` | `false` | Allow network access from sandbox |

**Sources:** [app/config.py:94-106](), [config/config.example.toml:96-105]()

### Configuration Example

```toml
[sandbox]
use_sandbox = true
image = "python:3.12-slim"
work_dir = "/workspace"
memory_limit = "1g"
cpu_limit = 2.0
timeout = 300
network_enabled = true
```

**Sources:** [config/config.example.toml:96-105]()

### Model Definition

The `SandboxSettings` class uses Pydantic for validation:

```python
class SandboxSettings(BaseModel):
    """Configuration for the execution sandbox"""
    use_sandbox: bool = Field(False, description="Whether to use the sandbox")
    image: str = Field("python:3.12-slim", description="Base image")
    work_dir: str = Field("/workspace", description="Container working directory")
    memory_limit: str = Field("512m", description="Memory limit")
    cpu_limit: float = Field(1.0, description="CPU limit")
    timeout: int = Field(300, description="Default command timeout (seconds)")
    network_enabled: bool = Field(False, description="Whether network access is allowed")
```

**Sources:** [app/config.py:94-106]()

## Daytona Configuration (Cloud Sandboxes)

The `DaytonaSettings` model configures cloud-based sandboxes through the Daytona platform. These sandboxes provide full GUI support, VNC access, and persistent browser sessions.

### Configuration Structure

```mermaid
graph TB
    subgraph "TOML Configuration"
        TOML["[daytona] section<br/>in config.toml"]
    end
    
    subgraph "Pydantic Model"
        DS["DaytonaSettings<br/>app/config.py:108-125"]
        
        subgraph "Fields"
            api_key["daytona_api_key: str"]
            server["daytona_server_url: str"]
            target["daytona_target: str"]
            image["sandbox_image_name: str"]
            entry["sandbox_entrypoint: str"]
            vnc["VNC_password: str"]
        end
    end
    
    subgraph "Runtime Components"
        DaytonaClient["Daytona Client<br/>app/daytona/sandbox.py:20-42"]
        SandboxAgent["SandboxManus<br/>app/agent/sandbox_agent.py"]
        SandboxTools["Sandbox Tools<br/>SandboxToolsBase"]
    end
    
    TOML --> DS
    DS --> api_key
    DS --> server
    DS --> target
    DS --> image
    DS --> entry
    DS --> vnc
    
    DS --> DaytonaClient
    DaytonaClient --> SandboxAgent
    SandboxAgent --> SandboxTools
```

**Sources:** [app/config.py:108-125](), [app/daytona/sandbox.py:17-42](), [app/agent/sandbox_agent.py:1-224]()

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `daytona_api_key` | `str` | Required | API key for Daytona platform |
| `daytona_server_url` | `str` | `"https://app.daytona.io/api"` | Daytona API endpoint |
| `daytona_target` | `str` | `"us"` | Region: `"us"` or `"eu"` |
| `sandbox_image_name` | `str` | `"whitezxj/sandbox:0.1.0"` | Docker image with browser/VNC support |
| `sandbox_entrypoint` | `str` | `"/usr/bin/supervisord -n -c /etc/supervisor/conf.d/supervisord.conf"` | Container entrypoint command |
| `VNC_password` | `str` | `"123456"` | VNC server password |

**Sources:** [app/config.py:108-125](), [config/config.example-daytona.toml:98-105]()

### Configuration Example

```toml
[daytona]
daytona_api_key = "your_api_key_here"
daytona_server_url = "https://app.daytona.io/api"
daytona_target = "us"
sandbox_image_name = "whitezxj/sandbox:0.1.0"
sandbox_entrypoint = "/usr/bin/supervisord -n -c /etc/supervisor/conf.d/supervisord.conf"
VNC_password = "secure_password"
```

**Sources:** [config/config.example-daytona.toml:98-105]()

### Sandbox Lifecycle and Initialization

When a `SandboxManus` agent initializes, it creates and configures a Daytona sandbox:

```mermaid
sequenceDiagram
    participant Agent as "SandboxManus"
    participant Config as "DaytonaSettings"
    participant Client as "Daytona Client"
    participant Sandbox as "Cloud Sandbox"
    
    Agent->>Config: Read daytona_config
    Agent->>Client: create_sandbox(password)
    Client->>Sandbox: CreateSandboxFromImageParams
    Note over Sandbox: Configure with:<br/>- Image<br/>- Environment variables<br/>- Resources (CPU, memory)<br/>- Auto-stop/archive intervals
    Sandbox-->>Client: Return sandbox instance
    Client->>Sandbox: start_supervisord_session()
    Note over Sandbox: Start supervisord<br/>to manage services<br/>(Chrome, VNC, etc.)
    Sandbox-->>Client: Services running
    Client->>Sandbox: Get preview links
    Sandbox-->>Client: VNC URL (port 6080)<br/>Website URL (port 8080)
    Client-->>Agent: Sandbox ready with URLs
    Agent->>Agent: Initialize sandbox tools
```

**Sources:** [app/agent/sandbox_agent.py:72-111](), [app/daytona/sandbox.py:102-147]()

### Environment Variables

Daytona sandboxes are configured with environment variables for browser and VNC setup:

| Variable | Value | Purpose |
|----------|-------|---------|
| `CHROME_PERSISTENT_SESSION` | `"true"` | Enable persistent Chrome session |
| `RESOLUTION` | `"1024x768x24"` | VNC display resolution |
| `RESOLUTION_WIDTH` | `"1024"` | Display width |
| `RESOLUTION_HEIGHT` | `"768"` | Display height |
| `VNC_PASSWORD` | From config | VNC access password |
| `CHROME_DEBUGGING_PORT` | `"9222"` | Chrome DevTools Protocol port |
| `CHROME_DEBUGGING_HOST` | `"localhost"` | Chrome CDP host |
| `ANONYMIZED_TELEMETRY` | `"false"` | Disable telemetry |

**Sources:** [app/daytona/sandbox.py:117-129]()

### Resource Allocation

Daytona sandboxes are created with resource limits:

```python
resources=Resources(
    cpu=2,
    memory=4,  # GB
    disk=5,    # GB
)
```

**Sources:** [app/daytona/sandbox.py:130-134]()

### Access Points

Each sandbox provides two web-accessible URLs:

1. **VNC URL** (port 6080): Visual interface for monitoring and interacting with the sandbox
2. **Website URL** (port 8080): Preview endpoint for web applications running in the sandbox

**Sources:** [app/agent/sandbox_agent.py:83-99]()

## MCP Configuration

The MCP (Model Context Protocol) configuration system manages connections to external tool servers. OpenManus supports multiple concurrent MCP server connections with different transport protocols.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        TOML["config.toml<br/>[mcp] section"]
        JSON["config/mcp.json<br/>mcpServers object"]
    end
    
    subgraph "Configuration Models"
        MCPS["MCPSettings<br/>app/config.py:138-172"]
        MCPSC["MCPServerConfig<br/>app/config.py:127-136"]
        
        subgraph "MCPServerConfig Fields"
            type["type: str<br/>(sse or stdio)"]
            url["url: Optional[str]<br/>(for SSE)"]
            command["command: Optional[str]<br/>(for stdio)"]
            args["args: List[str]<br/>(for stdio)"]
        end
    end
    
    subgraph "Runtime Components"
        MCPClients["MCPClients<br/>app/tool/mcp.py:37-194"]
        Sessions["ClientSession Dict<br/>server_id → session"]
        Tools["MCPClientTool instances<br/>Proxy to remote tools"]
    end
    
    TOML --> MCPS
    JSON --> MCPS
    MCPS --> MCPSC
    MCPSC --> type
    MCPSC --> url
    MCPSC --> command
    MCPSC --> args
    
    MCPS --> MCPClients
    MCPClients --> Sessions
    Sessions --> Tools
```

**Sources:** [app/config.py:127-172](), [app/tool/mcp.py:37-194](), [config/config.example.toml:106-109](), [config/mcp.example.json:1-8]()

### TOML Configuration

The `[mcp]` section in `config.toml` contains basic MCP settings:

```toml
[mcp]
server_reference = "app.mcp.server"  # Module reference for OpenManus MCP server
```

**Sources:** [config/config.example.toml:106-109]()

### JSON Configuration (mcp.json)

MCP server definitions are stored in `config/mcp.json`:

```json
{
  "mcpServers": {
    "server1": {
      "type": "sse",
      "url": "http://localhost:8000/sse"
    },
    "server2": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "some.mcp.server"]
    }
  }
}
```

**Sources:** [config/mcp.example.json:1-8]()

### Server Types

MCP supports two transport protocols:

#### SSE (Server-Sent Events)

HTTP-based communication using Server-Sent Events:

```json
{
  "server_id": {
    "type": "sse",
    "url": "http://localhost:8000/sse"
  }
}
```

**Sources:** [config/mcp.example.json:3-6]()

#### STDIO

Process-based communication using standard input/output:

```json
{
  "server_id": {
    "type": "stdio",
    "command": "python",
    "args": ["-m", "app.mcp.server"]
  }
}
```

**Sources:** [app/tool/mcp.py:71-95]()

### Configuration Models

#### MCPSettings

The top-level MCP configuration model:

```python
class MCPSettings(BaseModel):
    """Configuration for MCP (Model Context Protocol)"""
    server_reference: str = Field(
        "app.mcp.server", 
        description="Module reference for the MCP server"
    )
    servers: Dict[str, MCPServerConfig] = Field(
        default_factory=dict, 
        description="MCP server configurations"
    )
```

**Sources:** [app/config.py:138-147]()

#### MCPServerConfig

Configuration for individual MCP servers:

```python
class MCPServerConfig(BaseModel):
    """Configuration for a single MCP server"""
    type: str = Field(..., description="Server connection type (sse or stdio)")
    url: Optional[str] = Field(None, description="Server URL for SSE connections")
    command: Optional[str] = Field(None, description="Command for stdio connections")
    args: List[str] = Field(
        default_factory=list, 
        description="Arguments for stdio command"
    )
```

**Sources:** [app/config.py:127-136]()

### Configuration Loading Process

MCP configuration loading combines TOML and JSON sources:

```mermaid
flowchart TD
    Start["Config initialization"]
    ReadTOML["Read [mcp] from config.toml"]
    CheckJSON{"mcp.json exists?"}
    LoadJSON["Load config/mcp.json"]
    ParseServers["Parse mcpServers object"]
    CreateConfig["Create MCPServerConfig<br/>for each server"]
    ValidateType{"Validate server type<br/>(sse or stdio)"}
    ValidateSSE["Validate: url required"]
    ValidateSTDIO["Validate: command required"]
    BuildSettings["Build MCPSettings<br/>with servers dict"]
    AttachToConfig["Attach to AppConfig"]
    
    Start --> ReadTOML
    ReadTOML --> CheckJSON
    CheckJSON -->|Yes| LoadJSON
    CheckJSON -->|No| BuildSettings
    LoadJSON --> ParseServers
    ParseServers --> CreateConfig
    CreateConfig --> ValidateType
    ValidateType -->|sse| ValidateSSE
    ValidateType -->|stdio| ValidateSTDIO
    ValidateSSE --> BuildSettings
    ValidateSTDIO --> BuildSettings
    BuildSettings --> AttachToConfig
```

**Sources:** [app/config.py:148-172](), [app/config.py:299-306]()

### Runtime Usage

Agents initialize MCP connections from configuration:

```mermaid
sequenceDiagram
    participant Agent as "Manus/MCPAgent"
    participant Config as "config.mcp_config"
    participant MCPClients as "MCPClients"
    participant Server as "MCP Server"
    
    Agent->>Config: Read mcp_config.servers
    loop For each server_id, server_config
        alt server_config.type == "sse"
            Agent->>MCPClients: connect_sse(url, server_id)
            MCPClients->>Server: SSE connection
        else server_config.type == "stdio"
            Agent->>MCPClients: connect_stdio(command, args, server_id)
            MCPClients->>Server: Spawn process with stdio
        end
        Server-->>MCPClients: ClientSession
        MCPClients->>Server: session.initialize()
        MCPClients->>Server: session.list_tools()
        Server-->>MCPClients: Tool definitions
        MCPClients->>MCPClients: Create MCPClientTool<br/>for each tool
        MCPClients-->>Agent: Tools available
    end
```

**Sources:** [app/agent/sandbox_agent.py:113-136](), [app/tool/mcp.py:50-95]()

### Tool Namespacing

MCP tools are prefixed with their server ID to prevent naming conflicts:

```python
tool_name = f"mcp_{server_id}_{original_name}"
tool_name = self._sanitize_tool_name(tool_name)
```

Examples:
- `mcp_server1_bash`
- `mcp_server1_read_file`
- `mcp_server2_search`

**Sources:** [app/tool/mcp.py:109-110](), [app/tool/mcp.py:128-145]()

## Configuration Loading and Validation

### Load Order

```mermaid
flowchart TD
    Init["Config.__init__()"]
    LoadTOML["Load config.toml or<br/>config.example.toml"]
    ParseTOML["Parse TOML with tomllib"]
    
    subgraph "Sandbox Configuration"
        ExtractSB["Extract [sandbox] section"]
        ValidateSB["Validate with SandboxSettings"]
        DefaultSB["Use defaults if missing"]
    end
    
    subgraph "Daytona Configuration"
        ExtractDT["Extract [daytona] section"]
        ValidateDT["Validate with DaytonaSettings"]
        DefaultDT["Use defaults if missing"]
    end
    
    subgraph "MCP Configuration"
        ExtractMCP["Extract [mcp] section"]
        LoadJSON["Load mcp.json"]
        ParseJSON["Parse server definitions"]
        CreateServerConfigs["Create MCPServerConfig<br/>instances"]
        ValidateMCP["Validate with MCPSettings"]
    end
    
    BuildAppConfig["Build AppConfig with<br/>all configuration models"]
    StoreSingleton["Store in Config singleton"]
    
    Init --> LoadTOML
    LoadTOML --> ParseTOML
    ParseTOML --> ExtractSB
    ParseTOML --> ExtractDT
    ParseTOML --> ExtractMCP
    
    ExtractSB --> ValidateSB
    ValidateSB --> DefaultSB
    
    ExtractDT --> ValidateDT
    ValidateDT --> DefaultDT
    
    ExtractMCP --> LoadJSON
    LoadJSON --> ParseJSON
    ParseJSON --> CreateServerConfigs
    CreateServerConfigs --> ValidateMCP
    
    DefaultSB --> BuildAppConfig
    DefaultDT --> BuildAppConfig
    ValidateMCP --> BuildAppConfig
    BuildAppConfig --> StoreSingleton
```

**Sources:** [app/config.py:209-330]()

### Accessing Configuration at Runtime

Configuration is accessed through the singleton `config` instance:

```python
from app.config import config

# Access sandbox settings
sandbox_settings = config.sandbox
if sandbox_settings.use_sandbox:
    # Use sandbox
    pass

# Access Daytona settings
daytona_settings = config.daytona
api_key = daytona_settings.daytona_api_key

# Access MCP settings
mcp_settings = config.mcp_config
for server_id, server_config in mcp_settings.servers.items():
    # Initialize MCP connection
    pass
```

**Sources:** [app/config.py:336-341](), [app/config.py:352-359](), [app/daytona/sandbox.py:18]()

## Practical Configuration Examples

### Example 1: Docker Sandbox Only

```toml
[llm]
model = "claude-3-7-sonnet-20250219"
api_key = "your_api_key"
# ... other LLM settings

[sandbox]
use_sandbox = true
image = "python:3.12-slim"
memory_limit = "1g"
cpu_limit = 2.0
network_enabled = true
```

**Sources:** [config/config.example.toml:96-105]()

### Example 2: Daytona Cloud Sandbox

```toml
[llm]
model = "claude-3-7-sonnet-20250219"
api_key = "your_api_key"
# ... other LLM settings

[daytona]
daytona_api_key = "daytona_api_key_here"
daytona_server_url = "https://app.daytona.io/api"
daytona_target = "us"
sandbox_image_name = "whitezxj/sandbox:0.1.0"
VNC_password = "secure_password"
```

**Sources:** [config/config.example-daytona.toml:98-105]()

### Example 3: MCP with Multiple Servers

**config.toml:**
```toml
[mcp]
server_reference = "app.mcp.server"
```

**config/mcp.json:**
```json
{
  "mcpServers": {
    "filesystem": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "filesystem_mcp_server"]
    },
    "web_api": {
      "type": "sse",
      "url": "http://localhost:8000/sse"
    },
    "database": {
      "type": "stdio",
      "command": "node",
      "args": ["database-mcp-server/index.js"]
    }
  }
}
```

**Sources:** [config/config.example.toml:106-109](), [config/mcp.example.json:1-8]()

### Example 4: Combined Daytona and MCP

```toml
[llm]
model = "claude-3-7-sonnet-20250219"
api_key = "your_api_key"

[daytona]
daytona_api_key = "daytona_key"
daytona_target = "us"
VNC_password = "password123"

[mcp]
server_reference = "app.mcp.server"
```

With corresponding `mcp.json`:
```json
{
  "mcpServers": {
    "tools": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "app.mcp.server"]
    }
  }
}
```

This configuration creates a `SandboxManus` agent with both Daytona sandbox capabilities and MCP tool access.

**Sources:** [config/config.example-daytona.toml:98-109](), [app/agent/sandbox_agent.py:64-70]()

---

# Page: Agent Architecture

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

# Page: BaseAgent and ToolCallAgent

# BaseAgent and ToolCallAgent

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



## Purpose and Scope

This document covers the foundational agent classes that form the backbone of OpenManus's agent architecture: `BaseAgent` and `ToolCallAgent`. These classes provide the core abstractions for agent state management, memory handling, and tool-based execution.

`BaseAgent` is the abstract base class that defines the agent lifecycle, state transitions, and step-based execution pattern. `ToolCallAgent` extends this foundation (via `ReActAgent`) to implement a think-act cycle with tool calling capabilities powered by LLM function calling.

For specific agent implementations (Manus, Browser, DataAnalysis), see [#3.2](#3.2), [#3.3](#3.3), and [#3.4](#3.4). For tool system architecture, see [#5](#5).

---

## Agent Class Hierarchy

The OpenManus agent system follows a three-tier inheritance structure:

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +str name
        +str description
        +str system_prompt
        +str next_step_prompt
        +LLM llm
        +Memory memory
        +AgentState state
        +int max_steps
        +int current_step
        +run(request: str) str
        +step()* str
        +update_memory(role, content)
        +is_stuck() bool
        +handle_stuck_state()
    }
    
    class ReActAgent {
        +think() bool
        +act() str
        +observe(result: str) bool
        +step() str
    }
    
    class ToolCallAgent {
        +ToolCollection available_tools
        +TOOL_CHOICE_TYPE tool_choices
        +List~str~ special_tool_names
        +List~ToolCall~ tool_calls
        +int max_observe
        +think() bool
        +act() str
        +execute_tool(command: ToolCall) str
        +cleanup()
    }
    
    class Manus {
        +MCPClients mcp_clients
        +BrowserContextHelper browser_context_helper
        +connect_mcp_server()
        +disconnect_mcp_server()
    }
    
    class BrowserAgent {
        +BrowserContextHelper browser_context_helper
    }
    
    class DataAnalysis {
        +str planning_prompt
    }
    
    BaseAgent <|-- ReActAgent
    ReActAgent <|-- ToolCallAgent
    ToolCallAgent <|-- Manus
    ToolCallAgent <|-- BrowserAgent
    ToolCallAgent <|-- DataAnalysis
```

**Sources:** [app/agent/base.py:13-197](), [app/agent/toolcall.py:18-251](), [app/agent/manus.py:18-166](), [app/agent/browser.py:87-130]()

---

## BaseAgent: Abstract Foundation

### Core Responsibilities

`BaseAgent` provides the foundational infrastructure for all agents in OpenManus:

| Component | Type | Purpose |
|-----------|------|---------|
| `name` | `str` | Unique identifier for the agent |
| `description` | `str` | Optional description of agent capabilities |
| `system_prompt` | `str` | System-level instructions for LLM |
| `next_step_prompt` | `str` | Prompt for next action determination |
| `llm` | `LLM` | Language model instance for generation |
| `memory` | `Memory` | Conversation history storage |
| `state` | `AgentState` | Current execution state (IDLE/RUNNING/FINISHED/ERROR) |
| `max_steps` | `int` | Maximum execution steps before termination |
| `current_step` | `int` | Current step counter |

**Sources:** [app/agent/base.py:13-57]()

### Agent State Machine

```mermaid
stateDiagram-v2
    [*] --> IDLE: "Agent created"
    IDLE --> RUNNING: "run() called"
    RUNNING --> RUNNING: "step() execution"
    RUNNING --> FINISHED: "Task complete"
    RUNNING --> ERROR: "Exception raised"
    RUNNING --> IDLE: "Max steps reached"
    ERROR --> [*]: "Cleanup"
    FINISHED --> [*]: "Cleanup"
    IDLE --> [*]: "Not started"
```

The `AgentState` enum defines four states:
- **IDLE**: Agent is initialized but not executing
- **RUNNING**: Agent is actively processing steps
- **FINISHED**: Agent has completed its task (via special tools like `Terminate`)
- **ERROR**: Agent encountered an unrecoverable error

**Sources:** [app/schema.py:32-38](), [app/agent/base.py:58-83]()

### Execution Loop

The `run()` method implements the core execution loop:

```mermaid
sequenceDiagram
    participant Client
    participant BaseAgent
    participant Memory
    participant Subclass as "step() implementation"
    participant SANDBOX_CLIENT
    
    Client->>BaseAgent: "run(request)"
    BaseAgent->>BaseAgent: "Check state == IDLE"
    BaseAgent->>Memory: "update_memory('user', request)"
    BaseAgent->>BaseAgent: "state_context(RUNNING)"
    
    loop "while current_step < max_steps and state != FINISHED"
        BaseAgent->>BaseAgent: "current_step += 1"
        BaseAgent->>Subclass: "step()"
        Subclass-->>BaseAgent: "step_result"
        BaseAgent->>BaseAgent: "is_stuck()"
        alt "Agent is stuck"
            BaseAgent->>BaseAgent: "handle_stuck_state()"
        end
    end
    
    alt "current_step >= max_steps"
        BaseAgent->>BaseAgent: "state = IDLE, current_step = 0"
    end
    
    BaseAgent->>SANDBOX_CLIENT: "cleanup()"
    BaseAgent-->>Client: "Execution results"
```

**Sources:** [app/agent/base.py:116-155]()

### Memory Management

The `Memory` class stores conversation history with automatic size management:

| Method | Purpose |
|--------|---------|
| `add_message(message: Message)` | Add single message to history |
| `add_messages(messages: List[Message])` | Add multiple messages |
| `get_recent_messages(n: int)` | Retrieve last n messages |
| `clear()` | Remove all messages |
| `to_dict_list()` | Convert to dictionary format |

The `max_messages` property (default: 100) automatically truncates history when exceeded.

**Sources:** [app/schema.py:159-188]()

### State Context Manager

The `state_context()` async context manager provides safe state transitions with automatic error handling:

```python
async with self.state_context(AgentState.RUNNING):
    # Execution logic
    # Automatically reverts state on exit
    # Sets ERROR state on exception
```

**Sources:** [app/agent/base.py:58-83]()

### Loop Detection

BaseAgent includes built-in loop detection to prevent agents from getting stuck:

- Monitors assistant messages for duplicate content
- Triggers when `duplicate_threshold` (default: 2) identical messages occur
- Automatically adds warning prompt to `next_step_prompt` via `handle_stuck_state()`

**Sources:** [app/agent/base.py:163-186]()

---

## ToolCallAgent: Tool Execution Framework

### Purpose and Architecture

`ToolCallAgent` extends `ReActAgent` (which extends `BaseAgent`) to implement the think-act cycle with LLM-powered tool calling. It bridges the gap between language model responses and concrete tool execution.

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `available_tools` | `ToolCollection` | Registry of executable tools |
| `tool_choices` | `TOOL_CHOICE_TYPE` | Tool selection mode (NONE/AUTO/REQUIRED) |
| `special_tool_names` | `List[str]` | Tools that trigger state changes (e.g., `Terminate`) |
| `tool_calls` | `List[ToolCall]` | Tool calls from last LLM response |
| `max_observe` | `Optional[Union[int, bool]]` | Maximum observation length (truncates tool outputs) |

**Sources:** [app/agent/toolcall.py:18-38]()

### Think-Act Cycle

```mermaid
sequenceDiagram
    participant Agent as "ToolCallAgent"
    participant LLM
    participant ToolCollection
    participant Memory
    participant Tool as "BaseTool instance"
    
    Note over Agent: "Think Phase"
    Agent->>Agent: "Add next_step_prompt as user message"
    Agent->>LLM: "ask_tool(messages, system_msgs, tools, tool_choice)"
    LLM-->>Agent: "ChatCompletionMessage (content, tool_calls)"
    
    alt "No tool calls and content exists"
        Agent->>Memory: "add_message(assistant_message)"
        Note over Agent: "Return True (continue)"
    end
    
    alt "Tool calls present"
        Agent->>Agent: "Store tool_calls"
        Agent->>Memory: "add_message(from_tool_calls(...))"
        Note over Agent: "Return True (proceed to Act)"
    end
    
    Note over Agent: "Act Phase"
    loop "For each tool_call in tool_calls"
        Agent->>Agent: "execute_tool(command)"
        Agent->>ToolCollection: "execute(name, tool_input)"
        ToolCollection->>Tool: "execute(**tool_input)"
        Tool-->>ToolCollection: "ToolResult"
        ToolCollection-->>Agent: "ToolResult"
        
        alt "Tool is special (e.g. Terminate)"
            Agent->>Agent: "state = FINISHED"
        end
        
        alt "Tool returns base64_image"
            Agent->>Agent: "Store _current_base64_image"
        end
        
        Agent->>Memory: "add_message(tool_message with result)"
    end
```

**Sources:** [app/agent/toolcall.py:39-165]()

### Think Phase Implementation

The `think()` method queries the LLM with available tools and processes the response:

```mermaid
graph TD
    A["think() called"] --> B["Add next_step_prompt to messages"]
    B --> C["llm.ask_tool(messages, tools)"]
    C --> D{"Token limit exceeded?"}
    D -->|Yes| E["Add error message to memory"]
    E --> F["Set state = FINISHED"]
    F --> G["Return False"]
    
    D -->|No| H["Parse response (tool_calls, content)"]
    H --> I{"tool_choices mode?"}
    
    I -->|"NONE"| J{"Tool calls present?"}
    J -->|Yes| K["Log warning"]
    J -->|No| L["Return bool(content)"]
    K --> L
    
    I -->|"REQUIRED"| M{"Tool calls present?"}
    M -->|No| N["Return True (handled in act)"]
    M -->|Yes| O["Create assistant message"]
    
    I -->|"AUTO"| P{"Tool calls present?"}
    P -->|Yes| O
    P -->|No| Q["Return bool(content)"]
    
    O --> R["Add message to memory"]
    R --> S["Return True"]
    N --> R
```

**Token Limit Handling:** When a `TokenLimitExceeded` exception occurs (wrapped in `RetryError`), the agent gracefully terminates by setting state to `FINISHED` and adding an explanatory message to memory.

**Sources:** [app/agent/toolcall.py:39-130]()

### Act Phase Implementation

The `act()` method executes tool calls and processes their results:

1. **Tool Call Validation**: Returns early if no tool calls and `tool_choices != REQUIRED`
2. **Sequential Execution**: Iterates through `self.tool_calls` in order
3. **Result Truncation**: Applies `max_observe` limit if set
4. **Memory Update**: Adds tool message with result and optional `base64_image`
5. **Result Aggregation**: Joins all results with `\n\n`

**Sources:** [app/agent/toolcall.py:131-165]()

### Tool Execution with Error Handling

```mermaid
graph TD
    A["execute_tool(command)"] --> B{"Valid command?"}
    B -->|No| C["Return 'Invalid command format'"]
    B -->|Yes| D{"Tool exists in tool_map?"}
    D -->|No| E["Return 'Unknown tool'"]
    D -->|Yes| F["Parse JSON arguments"]
    
    F --> G{"JSON valid?"}
    G -->|No| H["Log error, return parse error"]
    G -->|Yes| I["available_tools.execute(name, args)"]
    
    I --> J{"Execution success?"}
    J -->|No| K["Log exception, return error"]
    J -->|Yes| L["_handle_special_tool(name, result)"]
    
    L --> M{"Is special tool?"}
    M -->|Yes| N["Set state = FINISHED"]
    M -->|No| O["Check for base64_image"]
    
    O --> P{"Result has image?"}
    P -->|Yes| Q["Store _current_base64_image"]
    P -->|No| R["Format observation"]
    
    N --> R
    Q --> R
    R --> S["Return observation string"]
```

**Sources:** [app/agent/toolcall.py:166-209]()

### Special Tool Handling

Special tools (typically including `Terminate`) trigger agent state transitions:

- Defined via `special_tool_names` list
- Checked case-insensitively in `_is_special_tool(name)`
- When detected, `_handle_special_tool()` calls `_should_finish_execution()`
- Default implementation sets `state = AgentState.FINISHED`

This mechanism allows tools to signal task completion without modifying agent internals.

**Sources:** [app/agent/toolcall.py:210-228]()

### Resource Cleanup

The `cleanup()` method ensures proper resource disposal:

```python
async def cleanup(self):
    """Clean up resources used by the agent's tools."""
    for tool_name, tool_instance in self.available_tools.tool_map.items():
        if hasattr(tool_instance, "cleanup") and asyncio.iscoroutinefunction(
            tool_instance.cleanup
        ):
            await tool_instance.cleanup()
```

Cleanup is automatically called in the `run()` method's finally block.

**Sources:** [app/agent/toolcall.py:229-244]()

---

## Message and Memory System

### Message Types

The `Message` class supports four role types via factory methods:

| Factory Method | Role | Parameters | Purpose |
|----------------|------|------------|---------|
| `user_message()` | `USER` | `content`, `base64_image` | User input |
| `system_message()` | `SYSTEM` | `content` | System instructions |
| `assistant_message()` | `ASSISTANT` | `content`, `base64_image` | LLM responses |
| `tool_message()` | `TOOL` | `content`, `name`, `tool_call_id`, `base64_image` | Tool execution results |
| `from_tool_calls()` | `ASSISTANT` | `tool_calls`, `content`, `base64_image` | Assistant message with tool calls |

**Sources:** [app/schema.py:54-157]()

### Tool Calls Structure

```mermaid
classDiagram
    class Message {
        +ROLE_TYPE role
        +Optional~str~ content
        +Optional~List~ToolCall~~ tool_calls
        +Optional~str~ name
        +Optional~str~ tool_call_id
        +Optional~str~ base64_image
    }
    
    class ToolCall {
        +str id
        +str type
        +Function function
    }
    
    class Function {
        +str name
        +str arguments
    }
    
    Message "1" --> "*" ToolCall: "contains"
    ToolCall "1" --> "1" Function: "has"
```

**Sources:** [app/schema.py:41-52]()

### Memory Operations

The `Memory` class provides conversation history management with automatic truncation:

```python
memory = Memory(max_messages=100)
memory.add_message(Message.user_message("Hello"))
memory.add_message(Message.assistant_message("Hi there!"))

# Retrieve recent context
recent = memory.get_recent_messages(5)

# Convert for LLM API
messages_dict = memory.to_dict_list()
```

**Sources:** [app/schema.py:159-188]()

---

## LLM Integration

### Tool Calling Interface

`ToolCallAgent` uses the `LLM.ask_tool()` method for tool-augmented generation:

```python
response = await self.llm.ask_tool(
    messages=self.messages,
    system_msgs=[Message.system_message(self.system_prompt)],
    tools=self.available_tools.to_params(),
    tool_choice=self.tool_choices,
)
```

**Parameters:**
- `messages`: Conversation history as `List[Union[dict, Message]]`
- `system_msgs`: System instructions prepended to messages
- `tools`: Tool definitions in OpenAI function calling format
- `tool_choice`: One of `"none"`, `"auto"`, `"required"`
- `temperature`: Sampling temperature (optional)

**Returns:** `ChatCompletionMessage | None` with:
- `content`: String response from LLM
- `tool_calls`: List of tool invocations (if any)

**Sources:** [app/llm.py:637-767](), [app/agent/toolcall.py:46-56]()

### Tool Choice Modes

| Mode | Value | Behavior |
|------|-------|----------|
| NONE | `"none"` | LLM cannot call tools, only generates content |
| AUTO | `"auto"` | LLM chooses whether to call tools or respond with text |
| REQUIRED | `"required"` | LLM must call at least one tool |

`ToolCallAgent` defaults to `AUTO` mode. Subclasses can override:

```python
class BrowserAgent(ToolCallAgent):
    tool_choices: ToolChoice = ToolChoice.AUTO
```

**Sources:** [app/schema.py:20-29](), [app/agent/toolcall.py:30]()

### Token Management Integration

The `LLM` class tracks token usage and enforces limits:

```python
# Check before making request
if not self.check_token_limit(input_tokens):
    raise TokenLimitExceeded(self.get_limit_error_message(input_tokens))

# Update after response
self.update_token_count(input_tokens, completion_tokens)
```

When `TokenLimitExceeded` is raised during `think()`, `ToolCallAgent` catches it (wrapped in `RetryError`), adds an explanatory message, and sets `state = FINISHED`.

**Sources:** [app/llm.py:238-264](), [app/agent/toolcall.py:60-73]()

---

## Execution Flow Example

### Complete Think-Act-Observe Cycle

```mermaid
sequenceDiagram
    participant Client
    participant Agent as "ToolCallAgent"
    participant Memory
    participant LLM
    participant Tools as "ToolCollection"
    
    Client->>Agent: "run('Analyze data.csv')"
    Agent->>Memory: "add_message(user_message('Analyze data.csv'))"
    
    Note over Agent: "Step 1: Think"
    Agent->>Agent: "current_step = 1"
    Agent->>Agent: "think()"
    Agent->>Memory: "add_message(user_message(next_step_prompt))"
    Agent->>LLM: "ask_tool(messages, tools=['python_execute', 'terminate'])"
    LLM-->>Agent: "tool_calls=[python_execute(code='import pandas as pd...')]"
    Agent->>Memory: "add_message(assistant_message with tool_calls)"
    
    Note over Agent: "Step 1: Act"
    Agent->>Agent: "act()"
    loop "For each tool_call"
        Agent->>Tools: "execute('python_execute', {'code': '...'})"
        Tools-->>Agent: "ToolResult(output='DataFrame shape: (100, 5)')"
        Agent->>Memory: "add_message(tool_message(...))"
    end
    
    Note over Agent: "Step 2: Think"
    Agent->>Agent: "current_step = 2"
    Agent->>LLM: "ask_tool(messages with tool results)"
    LLM-->>Agent: "tool_calls=[terminate(status='success')]"
    Agent->>Memory: "add_message(assistant_message with tool_calls)"
    
    Note over Agent: "Step 2: Act"
    Agent->>Tools: "execute('terminate', {'status': 'success'})"
    Tools-->>Agent: "ToolResult(output='Interaction completed')"
    Agent->>Agent: "state = FINISHED (special tool detected)"
    Agent->>Memory: "add_message(tool_message(...))"
    
    Agent-->>Client: "Execution results"
```

**Sources:** [app/agent/base.py:116-155](), [app/agent/toolcall.py:39-165]()

---

## Configuration and Initialization

### Agent Initialization Pattern

```python
from app.agent.toolcall import ToolCallAgent
from app.tool import PythonExecute, Terminate, ToolCollection
from app.llm import LLM

agent = ToolCallAgent(
    name="custom_agent",
    description="A custom agent for specific tasks",
    system_prompt="You are a helpful assistant...",
    next_step_prompt="What should I do next?",
    llm=LLM(config_name="default"),
    max_steps=20,
    available_tools=ToolCollection(
        PythonExecute(),
        Terminate()
    ),
    special_tool_names=["terminate"]
)
```

**Sources:** [app/agent/base.py:49-57](), [app/agent/toolcall.py:18-38]()

### Model Validator Pattern

Subclasses often use Pydantic's `@model_validator` for post-initialization setup:

```python
from pydantic import model_validator

class Manus(ToolCallAgent):
    @model_validator(mode="after")
    def initialize_helper(self) -> "Manus":
        """Initialize components after model validation."""
        self.browser_context_helper = BrowserContextHelper(self)
        return self
```

This ensures proper initialization order while maintaining Pydantic validation.

**Sources:** [app/agent/manus.py:53-58](), [app/agent/browser.py:115-118]()

---

## Extension Patterns

### Custom Agent Implementation

To create a custom agent, extend `ToolCallAgent` and configure tools:

```python
class CustomAgent(ToolCallAgent):
    name: str = "custom"
    description: str = "Custom agent description"
    
    system_prompt: str = "Custom system instructions..."
    next_step_prompt: str = "Determine next action..."
    
    max_steps: int = 15
    max_observe: int = 5000
    
    available_tools: ToolCollection = Field(
        default_factory=lambda: ToolCollection(
            CustomTool1(),
            CustomTool2(),
            Terminate()
        )
    )
    
    special_tool_names: list[str] = Field(
        default_factory=lambda: ["terminate"]
    )
    
    async def cleanup(self):
        """Custom cleanup logic."""
        await super().cleanup()
        # Additional cleanup...
```

**Sources:** [app/agent/manus.py:18-45](), [app/agent/browser.py:87-111]()

### Overriding Think/Act Behavior

Subclasses can override `think()` or `act()` for custom behavior while preserving the base logic:

```python
class BrowserAgent(ToolCallAgent):
    async def think(self) -> bool:
        """Add browser state to prompt before thinking."""
        self.next_step_prompt = await self.browser_context_helper.format_next_step_prompt()
        return await super().think()
```

**Sources:** [app/agent/browser.py:120-126]()

### Special Tool Customization

Override `_should_finish_execution()` to customize when special tools terminate execution:

```python
@staticmethod
def _should_finish_execution(**kwargs) -> bool:
    """Custom logic for determining finish condition."""
    name = kwargs.get('name')
    result = kwargs.get('result')
    # Custom logic here
    return True
```

**Sources:** [app/agent/toolcall.py:220-223]()

---

## Key Design Patterns

### 1. Template Method Pattern

`BaseAgent` defines the execution template via `run()`, delegating specific behavior to abstract `step()`:

```python
# BaseAgent defines template
async def run(self, request: Optional[str] = None) -> str:
    # Common setup
    async with self.state_context(AgentState.RUNNING):
        while self.current_step < self.max_steps:
            step_result = await self.step()  # Delegate to subclass
    # Common cleanup
```

**Sources:** [app/agent/base.py:116-155]()

### 2. Strategy Pattern

Tool choice modes (`NONE`, `AUTO`, `REQUIRED`) allow different execution strategies without changing agent code:

```python
# Different strategies via configuration
agent.tool_choices = ToolChoice.REQUIRED  # Must use tools
agent.tool_choices = ToolChoice.AUTO      # Agent decides
agent.tool_choices = ToolChoice.NONE      # No tools available
```

**Sources:** [app/agent/toolcall.py:96-120]()

### 3. Observer Pattern

Memory system acts as observer, recording all agent actions:

```python
# Agent actions automatically recorded
self.memory.add_message(Message.user_message(request))
self.memory.add_message(Message.assistant_message(response))
self.memory.add_message(Message.tool_message(result, ...))
```

**Sources:** [app/schema.py:159-176]()

### 4. Factory Method Pattern

Message creation uses factory methods for type safety:

```python
Message.user_message(content, base64_image=None)
Message.system_message(content)
Message.assistant_message(content, base64_image=None)
Message.tool_message(content, name, tool_call_id, base64_image=None)
Message.from_tool_calls(tool_calls, content, base64_image=None)
```

**Sources:** [app/schema.py:99-157]()

---

## Common Integration Points

### Adding Custom Tools

Tools integrate via the `ToolCollection` system:

```python
from app.tool.base import BaseTool, ToolResult

class CustomTool(BaseTool):
    name: str = "custom_tool"
    description: str = "Description of custom tool"
    parameters: dict = {
        "type": "object",
        "properties": {
            "param1": {"type": "string", "description": "..."}
        },
        "required": ["param1"]
    }
    
    async def execute(self, param1: str) -> ToolResult:
        # Implementation
        return self.success_response({"result": "data"})
```

For details on tool implementation, see [#5.1](#5.1).

**Sources:** [app/tool/base.py:78-174]()

### LLM Configuration

Agents can use custom LLM configurations:

```python
from app.llm import LLM

# Use named configuration
agent = ToolCallAgent(
    llm=LLM(config_name="gpt4"),
    # ...
)

# Or use agent name as config key
agent = ToolCallAgent(
    name="custom_agent",  # Looks for config.llm.custom_agent
    # ...
)
```

**Sources:** [app/llm.py:174-228](), [app/agent/base.py:49-57]()

---

## Error Handling and Recovery

### Exception Handling in Think Phase

```python
try:
    response = await self.llm.ask_tool(...)
except ValueError:
    raise  # Re-raise validation errors
except Exception as e:
    # Check for wrapped TokenLimitExceeded
    if hasattr(e, "__cause__") and isinstance(e.__cause__, TokenLimitExceeded):
        self.memory.add_message(Message.assistant_message(
            f"Maximum token limit reached: {str(e.__cause__)}"
        ))
        self.state = AgentState.FINISHED
        return False
    raise  # Re-raise other exceptions
```

**Sources:** [app/agent/toolcall.py:57-73]()

### Tool Execution Error Handling

```python
try:
    args = json.loads(command.function.arguments or "{}")
    result = await self.available_tools.execute(name=name, tool_input=args)
except json.JSONDecodeError:
    return f"Error parsing arguments for {name}: Invalid JSON format"
except Exception as e:
    logger.exception(f"Tool '{name}' encountered a problem: {str(e)}")
    return f"Error: {str(e)}"
```

**Sources:** [app/agent/toolcall.py:166-209]()

### State Recovery

The `state_context()` manager ensures state recovery:

```python
async with self.state_context(AgentState.RUNNING):
    # On exception: state set to ERROR
    # On normal exit: state reverts to previous
    pass
```

**Sources:** [app/agent/base.py:58-83]()

---

# Page: Manus Agent

# Manus Agent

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

</details>



This document covers the Manus agent, OpenManus's primary general-purpose agent implementation. The Manus agent serves as a versatile AI assistant capable of executing complex tasks through tool orchestration, MCP (Model Context Protocol) server integration, and browser automation.

For information about the base agent architecture, see [BaseAgent and ToolCallAgent](#2.1). For MCP-specific agent details, see [MCP Agent](#2.4). For browser automation specifics, see [Browser Automation](#3.2).

## Architecture Overview

The `Manus` class extends `ToolCallAgent` to provide OpenManus's primary general-purpose agent. It serves as the main entry point for interactive AI assistance, combining tool orchestration, MCP server integration, and browser automation.

### Manus Class Structure and Dependencies

```mermaid
graph TB
    subgraph "Class_Hierarchy"
        ToolCallAgent["ToolCallAgent"]
        Manus["Manus"]
        ToolCallAgent --> Manus
    end
    
    subgraph "app_agent_manus_py" ["app/agent/manus.py"]
        Manus_class["class Manus(ToolCallAgent)"]
        mcp_clients_field["mcp_clients: MCPClients = Field(default_factory=MCPClients)"]
        available_tools_field["available_tools: ToolCollection = Field(default_factory=lambda: ...)"]
        browser_context_helper_field["browser_context_helper: Optional[BrowserContextHelper] = None"]
        connected_servers_field["connected_servers: Dict[str, str] = Field(default_factory=dict)"]
        
        create_classmethod["@classmethod async def create(cls, **kwargs) -> 'Manus'"]
        initialize_mcp_servers_method["async def initialize_mcp_servers(self) -> None"]
        connect_mcp_server_method["async def connect_mcp_server(self, server_url: str, ...)"]
        think_method["async def think(self) -> bool"]
        cleanup_method["async def cleanup(self)"]
        
        initialize_helper_validator["@model_validator(mode='after') def initialize_helper(self)"]
    end
    
    subgraph "Import_Dependencies"
        MCPClients_import["from app.tool.mcp import MCPClients, MCPClientTool"]
        BrowserContextHelper_import["from app.agent.browser import BrowserContextHelper"]
        ToolCollection_import["from app.tool import Terminate, ToolCollection"]
        tool_imports["from app.tool.python_execute import PythonExecute<br/>from app.tool.browser_use_tool import BrowserUseTool<br/>from app.tool.str_replace_editor import StrReplaceEditor<br/>from app.tool.ask_human import AskHuman"]
        config_import["from app.config import config"]
        prompts_import["from app.prompt.manus import NEXT_STEP_PROMPT, SYSTEM_PROMPT"]
    end
    
    subgraph "Default_Factory_Lambda"
        default_factory["ToolCollection(<br/>PythonExecute(),<br/>BrowserUseTool(),<br/>StrReplaceEditor(),<br/>AskHuman(),<br/>Terminate(),<br/>)"]
    end
    
    Manus --> Manus_class
    Manus_class --> mcp_clients_field
    Manus_class --> available_tools_field
    Manus_class --> browser_context_helper_field
    Manus_class --> connected_servers_field
    
    available_tools_field --> default_factory
    
    Manus_class --> MCPClients_import
    Manus_class --> BrowserContextHelper_import
    Manus_class --> ToolCollection_import
    Manus_class --> tool_imports
    Manus_class --> config_import
    Manus_class --> prompts_import
```

Sources: [app/agent/manus.py:1-16](), [app/agent/manus.py:18-44](), [app/agent/manus.py:53-66]()

## Primary Entry Point Usage

The `Manus` agent serves as OpenManus's main interactive interface through `main.py`:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant main as "main.py"
    participant Manus as "Manus.create()"
    participant Agent as "Manus Instance"
    
    CLI->>main: "python main.py [--prompt 'task']"
    main->>main: "argparse.ArgumentParser()"
    main->>Manus: "await Manus.create()"
    Manus->>Agent: "instance = cls(**kwargs)"
    Manus->>Agent: "await instance.initialize_mcp_servers()"
    Agent-->>main: "Initialized Manus agent"
    main->>Agent: "await agent.run(prompt)"
    Agent->>Agent: "Execute task with tools"
    Agent-->>main: "Task completion result"
    main->>Agent: "await agent.cleanup()"
```

The factory method `Manus.create()` ensures proper async initialization of MCP servers before the agent becomes operational.

Sources: [main.py:8-36](), [app/agent/manus.py:59-66]()

## Class Definition and Core Properties

The `Manus` class is defined as a subclass of `ToolCallAgent` with specific characteristics for general-purpose task execution:

| Property | Value | Description |
|----------|-------|-------------|
| `name` | `"Manus"` | Agent identifier used in logging and tool execution |
| `description` | `"A versatile agent that can solve various tasks using multiple tools including MCP-based tools"` | Agent purpose description for system prompts |
| `max_observe` | `10000` | Maximum characters to observe from tool outputs (inherited) |
| `max_steps` | `20` | Maximum execution steps per run cycle |
| `system_prompt` | `SYSTEM_PROMPT.format(directory=config.workspace_root)` | Primary system instructions from `app.prompt.manus.SYSTEM_PROMPT` |
| `next_step_prompt` | `NEXT_STEP_PROMPT` | Step planning prompt from `app.prompt.manus.NEXT_STEP_PROMPT` |
| `special_tool_names` | `[Terminate().name]` | Tools that trigger agent state changes to `FINISHED` |

Sources: [app/agent/manus.py:18-28](), [app/agent/manus.py:44]()

## Tool Ecosystem Integration

The `Manus` agent integrates with OpenManus's tool ecosystem through a default `ToolCollection` and dynamic MCP tool loading:

### Tool Collection Factory Implementation

```mermaid
graph TB
    subgraph "available_tools_Field_Definition"
        field_def["available_tools: ToolCollection = Field(default_factory=lambda: ToolCollection(...))"]
        lambda_factory["lambda: ToolCollection(<br/>    PythonExecute(),<br/>    BrowserUseTool(),<br/>    StrReplaceEditor(),<br/>    AskHuman(),<br/>    Terminate(),<br/>)"]
    end
    
    subgraph "Tool_Instances_Created"
        PythonExecute_instance["PythonExecute()"]
        BrowserUseTool_instance["BrowserUseTool()"]
        StrReplaceEditor_instance["StrReplaceEditor()"]
        AskHuman_instance["AskHuman()"]
        Terminate_instance["Terminate()"]
    end
    
    subgraph "Runtime_Tool_Addition"
        connect_mcp_server_method["async def connect_mcp_server(...)"]
        new_tools_filter["new_tools = [tool for tool in self.mcp_clients.tools if tool.server_id == server_id]"]
        add_tools_call["self.available_tools.add_tools(*new_tools)"]
        MCPClientTool_instances["MCPClientTool instances<br/>from mcp_clients.tools"]
    end
    
    subgraph "Tool_Management_Methods"
        add_tools_method["ToolCollection.add_tools(*tools)"]
        get_tool_method["ToolCollection.get_tool(name: str)"]
        tool_map_property["ToolCollection.tool_map: Dict[str, BaseTool]"]
    end
    
    field_def --> lambda_factory
    lambda_factory --> PythonExecute_instance
    lambda_factory --> BrowserUseTool_instance
    lambda_factory --> StrReplaceEditor_instance
    lambda_factory --> AskHuman_instance
    lambda_factory --> Terminate_instance
    
    connect_mcp_server_method --> new_tools_filter
    new_tools_filter --> add_tools_call
    add_tools_call --> MCPClientTool_instances
    
    add_tools_call --> add_tools_method
    add_tools_method --> tool_map_property
```

The `available_tools` field uses a `default_factory` lambda that instantiates five core tool objects. MCP tools are dynamically added through the `add_tools()` method during server connection.

Sources: [app/agent/manus.py:34-42](), [app/agent/manus.py:108-112]()

## MCP Server Integration

The Manus agent's key differentiator is its native MCP server integration, allowing connection to external tools and services:

### MCP Client Management

The `mcp_clients` field manages connections to external MCP servers:

| Component | Type | Purpose |
|-----------|------|---------|
| `mcp_clients` | `MCPClients` | Manages all MCP server connections |
| `connected_servers` | `Dict[str, str]` | Tracks server_id to URL/command mappings |
| `_initialized` | `bool` | Tracks initialization state |

### MCP Server Initialization and Connection Flow

```mermaid
sequenceDiagram
    participant initialize_mcp_servers["initialize_mcp_servers()"]
    participant config_mcp_config["config.mcp_config.servers"]
    participant connect_mcp_server["connect_mcp_server()"]
    participant mcp_clients["self.mcp_clients"]
    participant available_tools["self.available_tools"]
    participant MCPServer["External MCP Server"]
    
    initialize_mcp_servers->>config_mcp_config: "for server_id, server_config in config.mcp_config.servers.items()"
    
    loop "Each configured server"
        config_mcp_config->>initialize_mcp_servers: "server_id, server_config"
        
        alt "server_config.type == 'sse'"
            initialize_mcp_servers->>connect_mcp_server: "await self.connect_mcp_server(server_config.url, server_id)"
        else "server_config.type == 'stdio'"
            initialize_mcp_servers->>connect_mcp_server: "await self.connect_mcp_server(server_config.command, server_id, use_stdio=True, stdio_args=server_config.args)"
        end
        
        connect_mcp_server->>mcp_clients: "await self.mcp_clients.connect_sse(server_url, server_id)"
        mcp_clients->>MCPServer: "Establish connection protocol"
        MCPServer-->>mcp_clients: "Tool definitions response"
        
        connect_mcp_server->>connect_mcp_server: "new_tools = [tool for tool in self.mcp_clients.tools if tool.server_id == server_id]"
        connect_mcp_server->>available_tools: "self.available_tools.add_tools(*new_tools)"
        connect_mcp_server->>connect_mcp_server: "self.connected_servers[server_id] = server_url"
        
        connect_mcp_server-->>initialize_mcp_servers: "Connection complete"
    end
```

Sources: [app/agent/manus.py:67-90](), [app/agent/manus.py:91-113]()

### Dynamic Tool Addition

When connecting to MCP servers, tools are dynamically added to the agent's available tools:

```mermaid
graph LR
    subgraph "connect_mcp_server Method"
        ConnectSSE["mcp_clients.connect_sse()"]
        ConnectSTDIO["mcp_clients.connect_stdio()"]
        FilterTools["new_tools = [tool for tool in self.mcp_clients.tools if tool.server_id == server_id]"]
        AddTools["available_tools.add_tools(*new_tools)"]
        UpdateTracking["connected_servers[server_id] = server_url"]
    end
    
    ConnectSSE --> FilterTools
    ConnectSTDIO --> FilterTools
    FilterTools --> AddTools
    AddTools --> UpdateTracking
```

The filtering step ensures only tools from the newly connected server are added, preventing duplication when multiple servers are connected.

Sources: [app/agent/manus.py:91-113]()

## Browser Context Integration

The `Manus` agent includes browser automation capabilities through the `BrowserContextHelper` class:

### Browser Context Helper Architecture

```mermaid
graph TB
    subgraph "Browser_Integration"
        Manus["Manus"]
        browser_context_helper["browser_context_helper: BrowserContextHelper"]
        available_tools_browser["available_tools.get_tool('browser_use')"]
        
        subgraph "BrowserContextHelper_Methods"
            get_browser_state["get_browser_state()<br/>→ Optional[dict]"]
            format_next_step_prompt["format_next_step_prompt()<br/>→ str"] 
            cleanup_browser["cleanup_browser()<br/>→ None"]
        end
        
        subgraph "Browser_State_Data"
            url_info["url_info: URL + Title"]
            tabs_info["tabs_info: Tab count"]
            content_above_info["content_above_info: pixels_above"]
            content_below_info["content_below_info: pixels_below"]
            base64_image["_current_base64_image: str"]
        end
        
        subgraph "Browser_Tool_Integration"
            BrowserUseTool["BrowserUseTool"]
            get_current_state["get_current_state()"]
            result_output["result.output → JSON"]
            result_base64_image["result.base64_image"]
        end
    end
    
    Manus --> browser_context_helper
    browser_context_helper --> get_browser_state
    browser_context_helper --> format_next_step_prompt
    browser_context_helper --> cleanup_browser
    
    get_browser_state --> available_tools_browser
    available_tools_browser --> BrowserUseTool
    BrowserUseTool --> get_current_state
    get_current_state --> result_output
    get_current_state --> result_base64_image
    
    format_next_step_prompt --> url_info
    format_next_step_prompt --> tabs_info  
    format_next_step_prompt --> content_above_info
    format_next_step_prompt --> content_below_info
    format_next_step_prompt --> base64_image
```

The `BrowserContextHelper` enhances decision-making by extracting browser state from `BrowserUseTool.get_current_state()` and formatting contextual prompts with URL, tab information, viewport data, and screenshots.

Sources: [app/agent/manus.py:45](), [app/agent/browser.py:18-80]()

## Agent Lifecycle Management

### Initialization Process

The Manus agent uses a factory pattern for proper async initialization:

```mermaid
graph TD
    subgraph "Manus Initialization Flow"
        Create["Manus.create()"]
        Constructor["Manus.__init__()"]
        ModelValidator["initialize_helper()"]
        InitMCP["initialize_mcp_servers()"]
        Ready["Agent Ready"]
        
        Create --> Constructor
        Constructor --> ModelValidator
        ModelValidator --> InitMCP
        InitMCP --> Ready
        
        subgraph "initialize_helper()"
            CreateBrowserHelper["BrowserContextHelper(self)"]
        end
        
        subgraph "initialize_mcp_servers()"
            ReadConfig["Read config.mcp_config.servers"]
            ConnectServers["Connect to each server"]
            UpdateTools["Update available_tools"]
        end
        
        ModelValidator --> CreateBrowserHelper
        InitMCP --> ReadConfig
        ReadConfig --> ConnectServers
        ConnectServers --> UpdateTools
    end
```

Sources: [app/agent/manus.py:59-66](), [app/agent/manus.py:53-57](), [app/agent/manus.py:67-90]()

### Enhanced think() Method Implementation

The `Manus` agent overrides the `think()` method to provide browser-aware decision making:

```mermaid
graph TD
    subgraph "think_Method_Flow" ["async def think(self) -> bool"]
        think_start["Function entry"]
        
        subgraph "MCP_Initialization_Check"
            check_initialized["if not self._initialized:"]
            await_initialize_mcp["await self.initialize_mcp_servers()"]
            set_initialized["self._initialized = True"]
        end
        
        subgraph "Browser_Context_Detection"
            store_original_prompt["original_prompt = self.next_step_prompt"]
            get_recent_messages["recent_messages = self.memory.messages[-3:] if self.memory.messages else []"]
            check_browser_usage["browser_in_use = any(<br/>    tc.function.name == BrowserUseTool().name<br/>    for msg in recent_messages<br/>    if msg.tool_calls<br/>    for tc in msg.tool_calls<br/>)"]
        end
        
        subgraph "Conditional_Prompt_Enhancement"
            browser_condition["if browser_in_use:"]
            format_browser_prompt["self.next_step_prompt = await self.browser_context_helper.format_next_step_prompt()"]
        end
        
        subgraph "Parent_Think_Execution"
            call_super_think["result = await super().think()"]
            restore_original_prompt["self.next_step_prompt = original_prompt"]
            return_result["return result"]
        end
    end
    
    think_start --> check_initialized
    check_initialized -->|False| await_initialize_mcp
    check_initialized -->|True| store_original_prompt
    await_initialize_mcp --> set_initialized
    set_initialized --> store_original_prompt
    
    store_original_prompt --> get_recent_messages
    get_recent_messages --> check_browser_usage
    check_browser_usage --> browser_condition
    
    browser_condition -->|True| format_browser_prompt
    browser_condition -->|False| call_super_think
    format_browser_prompt --> call_super_think
    
    call_super_think --> restore_original_prompt
    restore_original_prompt --> return_result
```

The method analyzes `self.memory.messages[-3:]` using a nested comprehension to detect recent `BrowserUseTool` usage, then conditionally enhances the prompt with browser context before calling `super().think()`.

Sources: [app/agent/manus.py:140-165]()

### Cleanup Method Implementation

The cleanup process ensures proper resource management across all integrated systems:

```mermaid
graph TB
    subgraph "Manus_cleanup_Method" ["async def cleanup(self)"]
        cleanup_start["Method entry"]
        
        subgraph "Browser_Resource_Cleanup"
            browser_helper_check["if self.browser_context_helper:"]
            browser_cleanup_call["await self.browser_context_helper.cleanup_browser()"]
        end
        
        subgraph "MCP_Resource_Cleanup"
            initialized_check["if self._initialized:"]
            disconnect_mcp_call["await self.disconnect_mcp_server()"]
            reset_initialized_flag["self._initialized = False"]
        end
        
        subgraph "disconnect_mcp_server_Implementation"
            mcp_disconnect["await self.mcp_clients.disconnect(server_id)"]
            clear_connected_servers["self.connected_servers.clear()"]
            rebuild_base_tools["base_tools = [tool for tool in self.available_tools.tools if not isinstance(tool, MCPClientTool)]"]
            recreate_tool_collection["self.available_tools = ToolCollection(*base_tools)"]
            readd_remaining_mcp["self.available_tools.add_tools(*self.mcp_clients.tools)"]
        end
        
        subgraph "Inherited_Cleanup_from_ToolCallAgent"
            super_cleanup_note["Note: No explicit super().cleanup() call<br/>in Manus.cleanup() implementation"]
        end
    end
    
    cleanup_start --> browser_helper_check
    browser_helper_check -->|True| browser_cleanup_call
    browser_helper_check -->|False| initialized_check
    browser_cleanup_call --> initialized_check
    
    initialized_check -->|True| disconnect_mcp_call
    disconnect_mcp_call --> reset_initialized_flag
    
    disconnect_mcp_call --> mcp_disconnect
    disconnect_mcp_call --> clear_connected_servers
    disconnect_mcp_call --> rebuild_base_tools
    rebuild_base_tools --> recreate_tool_collection
    recreate_tool_collection --> readd_remaining_mcp
```

The `Manus.cleanup()` method handles browser and MCP cleanup but does not call `super().cleanup()`. The inherited `ToolCallAgent.cleanup()` method is available through `agent.run()` which calls cleanup after execution.

Sources: [app/agent/manus.py:131-139](), [app/agent/manus.py:114-130](), [app/agent/toolcall.py:245-251]()

## Configuration Integration

The Manus agent integrates with the OpenManus configuration system for:

- **System Prompt**: Uses workspace root from `config.workspace_root`
- **MCP Servers**: Reads server configurations from `config.mcp_config.servers`
- **Tool Settings**: Inherits tool-specific configurations from the global config

The agent automatically formats its system prompt with the configured workspace directory and initializes MCP connections based on the configuration file settings.

Sources: [app/agent/manus.py:24](), [app/agent/manus.py:69]()

---

# Page: Browser Agent

# Browser Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/browser.py](app/agent/browser.py)
- [app/agent/manus.py](app/agent/manus.py)
- [app/agent/toolcall.py](app/agent/toolcall.py)
- [app/tool/browser_use_tool.py](app/tool/browser_use_tool.py)
- [app/tool/python_execute.py](app/tool/python_execute.py)
- [app/tool/terminate.py](app/tool/terminate.py)

</details>



The `BrowserAgent` is a specialized agent optimized for web interaction tasks. It extends `ToolCallAgent` with browser-aware capabilities, automatically injecting browser state (including screenshots) into the reasoning loop to help the LLM make informed decisions about web navigation and interaction.

For general-purpose agent capabilities that include browser tools alongside other tools, see [Manus Agent](#2.2). For the underlying browser automation tool, see [Browser Automation](#3.2). For the base agent framework, see [BaseAgent and ToolCallAgent](#2.1).

---

## Purpose and Scope

The `BrowserAgent` provides:

- **Browser-Aware Reasoning**: Automatically captures browser state and screenshots during execution
- **Streamlined Toolset**: Focuses exclusively on browser automation (`BrowserUseTool`) and task completion (`Terminate`)
- **Visual Context**: Injects screenshots into the LLM context to enable vision-based web interaction
- **State Tracking**: Monitors browser state including URL, tabs, scroll position, and interactive elements

This agent is designed for tasks that primarily involve web browsing, such as form filling, data extraction, navigation workflows, and web-based research.

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Agent Layer"
        BrowserAgent["BrowserAgent<br/>━━━━━━━━━━━━<br/>specialized web agent"]
        BrowserContextHelper["BrowserContextHelper<br/>━━━━━━━━━━━━<br/>state manager"]
    end
    
    subgraph "Tool Layer"
        BrowserUseTool["BrowserUseTool<br/>━━━━━━━━━━━━<br/>browser automation"]
        Terminate["Terminate<br/>━━━━━━━━━━━━<br/>completion signal"]
        ToolCollection["ToolCollection<br/>━━━━━━━━━━━━<br/>tool registry"]
    end
    
    subgraph "Browser Layer"
        BrowserContext["BrowserContext<br/>━━━━━━━━━━━━<br/>browser-use library"]
        Playwright["Playwright<br/>━━━━━━━━━━━━<br/>browser control"]
    end
    
    subgraph "LLM Layer"
        LLM["LLM<br/>━━━━━━━━━━━━<br/>reasoning engine"]
    end
    
    BrowserAgent --> BrowserContextHelper
    BrowserAgent --> ToolCollection
    BrowserAgent --> LLM
    
    ToolCollection --> BrowserUseTool
    ToolCollection --> Terminate
    
    BrowserContextHelper --> BrowserUseTool
    
    BrowserUseTool --> BrowserContext
    BrowserContext --> Playwright
```

**Sources:** [app/agent/browser.py:1-130]()

---

## BrowserAgent Class

The `BrowserAgent` class is defined in [app/agent/browser.py:87-130]() and extends `ToolCallAgent`.

### Class Definition

```mermaid
classDiagram
    class ToolCallAgent {
        <<abstract>>
        +think() bool
        +act() str
        +execute_tool(command) str
        +cleanup()
    }
    
    class BrowserAgent {
        +name: str = "browser"
        +description: str
        +system_prompt: str
        +next_step_prompt: str
        +max_observe: int = 10000
        +max_steps: int = 20
        +available_tools: ToolCollection
        +tool_choices: ToolChoice.AUTO
        +special_tool_names: list[str]
        +browser_context_helper: BrowserContextHelper
        +initialize_helper() BrowserAgent
        +think() bool
        +cleanup()
    }
    
    class BrowserContextHelper {
        +agent: BaseAgent
        +_current_base64_image: str
        +get_browser_state() dict
        +format_next_step_prompt() str
        +cleanup_browser()
    }
    
    ToolCallAgent <|-- BrowserAgent
    BrowserAgent --> BrowserContextHelper
```

### Key Attributes

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `str` | `"browser"` | Agent identifier |
| `description` | `str` | - | Agent description for system prompts |
| `system_prompt` | `str` | `SYSTEM_PROMPT` | Base system prompt from [app/prompt/browser.py]() |
| `next_step_prompt` | `str` | `NEXT_STEP_PROMPT` | Dynamic prompt template with browser state |
| `max_observe` | `int` | `10000` | Maximum characters in tool result observation |
| `max_steps` | `int` | `20` | Maximum execution steps before timeout |
| `available_tools` | `ToolCollection` | `BrowserUseTool(), Terminate()` | Restricted tool set |
| `tool_choices` | `ToolChoice` | `AUTO` | Allows both tool use and free-form responses |
| `browser_context_helper` | `BrowserContextHelper` | - | Helper for browser state management |

**Sources:** [app/agent/browser.py:87-118]()

### Initialization

The agent uses Pydantic's `@model_validator` to initialize the `BrowserContextHelper` after instance creation:

```python
@model_validator(mode="after")
def initialize_helper(self) -> "BrowserAgent":
    self.browser_context_helper = BrowserContextHelper(self)
    return self
```

This ensures the helper has a reference to the agent for accessing `available_tools` and `memory`.

**Sources:** [app/agent/browser.py:115-118]()

---

## BrowserContextHelper

The `BrowserContextHelper` class [app/agent/browser.py:19-85]() manages browser state retrieval and prompt formatting. It serves as a bridge between the agent and the browser tool.

### Responsibilities

```mermaid
graph LR
    subgraph "BrowserContextHelper Responsibilities"
        A["get_browser_state()"]
        B["format_next_step_prompt()"]
        C["cleanup_browser()"]
    end
    
    A --> D["Calls BrowserUseTool.get_current_state()"]
    A --> E["Extracts screenshot as base64"]
    A --> F["Parses JSON state"]
    
    B --> G["Injects URL and title"]
    B --> H["Adds tab information"]
    B --> I["Includes scroll position"]
    B --> J["Adds screenshot to memory"]
    
    C --> K["Cleans up browser resources"]
```

### get_browser_state Method

The `get_browser_state()` method [app/agent/browser.py:24-45]() retrieves the current browser state:

```python
async def get_browser_state(self) -> Optional[dict]:
    browser_tool = self.agent.available_tools.get_tool(BrowserUseTool().name)
    if not browser_tool:
        browser_tool = self.agent.available_tools.get_tool(SandboxBrowserTool().name)
    if not browser_tool or not hasattr(browser_tool, "get_current_state"):
        return None
    
    result = await browser_tool.get_current_state()
    if result.error:
        return None
        
    if hasattr(result, "base64_image") and result.base64_image:
        self._current_base64_image = result.base64_image
    
    return json.loads(result.output)
```

**Key Features:**
- Supports both `BrowserUseTool` and `SandboxBrowserTool` for compatibility
- Extracts and stores screenshot as `_current_base64_image`
- Returns parsed JSON with browser state details
- Gracefully handles missing tools or errors

**Sources:** [app/agent/browser.py:24-45]()

### format_next_step_prompt Method

The `format_next_step_prompt()` method [app/agent/browser.py:47-79]() constructs a context-aware prompt:

```python
async def format_next_step_prompt(self) -> str:
    browser_state = await self.get_browser_state()
    url_info, tabs_info, content_above_info, content_below_info = "", "", "", ""
    
    if browser_state and not browser_state.get("error"):
        url_info = f"\n   URL: {browser_state.get('url', 'N/A')}\n   Title: {browser_state.get('title', 'N/A')}"
        tabs = browser_state.get("tabs", [])
        if tabs:
            tabs_info = f"\n   {len(tabs)} tab(s) available"
        pixels_above = browser_state.get("pixels_above", 0)
        pixels_below = browser_state.get("pixels_below", 0)
        if pixels_above > 0:
            content_above_info = f" ({pixels_above} pixels)"
        if pixels_below > 0:
            content_below_info = f" ({pixels_below} pixels)"
        
        if self._current_base64_image:
            image_message = Message.user_message(
                content="Current browser screenshot:",
                base64_image=self._current_base64_image,
            )
            self.agent.memory.add_message(image_message)
            self._current_base64_image = None
    
    return NEXT_STEP_PROMPT.format(
        url_placeholder=url_info,
        tabs_placeholder=tabs_info,
        content_above_placeholder=content_above_info,
        content_below_placeholder=content_below_info,
        results_placeholder=results_info,
    )
```

**Prompt Components:**
- **URL and Title**: Current page identification
- **Tab Information**: Number of open tabs
- **Scroll Context**: Pixels above/below viewport
- **Screenshot**: Injected as a separate message in agent memory

**Sources:** [app/agent/browser.py:47-79]()

---

## Browser State Integration

### State Structure

The browser state returned by `BrowserUseTool.get_current_state()` [app/tool/browser_use_tool.py:479-539]() includes:

| Field | Type | Description |
|-------|------|-------------|
| `url` | `str` | Current page URL |
| `title` | `str` | Page title |
| `tabs` | `list[dict]` | Open tabs with metadata |
| `help` | `str` | Usage instructions for element indices |
| `interactive_elements` | `str` | Clickable elements with indices |
| `scroll_info` | `dict` | `pixels_above`, `pixels_below`, `total_height` |
| `viewport_height` | `int` | Browser viewport height |

### Screenshot Capture

Screenshots are captured using Playwright [app/tool/browser_use_tool.py:507-511]():

```python
screenshot = await page.screenshot(
    full_page=True, 
    animations="disabled", 
    type="jpeg", 
    quality=100
)
screenshot = base64.b64encode(screenshot).decode("utf-8")
```

The screenshot is:
- Full-page (not just viewport)
- JPEG format for efficiency
- Base64-encoded for embedding in messages
- Included in `ToolResult.base64_image`

**Sources:** [app/tool/browser_use_tool.py:479-539]()

---

## Execution Flow

### Think-Act Cycle with Browser State

```mermaid
sequenceDiagram
    participant User
    participant BrowserAgent
    participant BrowserContextHelper
    participant BrowserUseTool
    participant LLM
    participant Memory
    
    User->>BrowserAgent: run(prompt)
    
    loop Until max_steps or FINISHED
        BrowserAgent->>BrowserAgent: think()
        BrowserAgent->>BrowserContextHelper: format_next_step_prompt()
        
        BrowserContextHelper->>BrowserUseTool: get_current_state()
        BrowserUseTool-->>BrowserContextHelper: ToolResult(output, base64_image)
        
        BrowserContextHelper->>BrowserContextHelper: Parse browser state JSON
        BrowserContextHelper->>BrowserContextHelper: Extract url, title, tabs, scroll
        
        opt Screenshot available
            BrowserContextHelper->>Memory: add_message(screenshot)
        end
        
        BrowserContextHelper-->>BrowserAgent: Formatted prompt with state
        
        BrowserAgent->>Memory: add_message(next_step_prompt)
        BrowserAgent->>LLM: ask_tool(messages, tools)
        LLM-->>BrowserAgent: Response with tool_calls
        
        BrowserAgent->>Memory: add_message(assistant message)
        
        BrowserAgent->>BrowserAgent: act()
        
        loop For each tool_call
            BrowserAgent->>BrowserUseTool: execute(action, params)
            BrowserUseTool-->>BrowserAgent: ToolResult
            BrowserAgent->>Memory: add_message(tool result)
        end
    end
    
    BrowserAgent->>BrowserAgent: cleanup()
    BrowserAgent->>BrowserContextHelper: cleanup_browser()
    BrowserContextHelper->>BrowserUseTool: cleanup()
    
    BrowserAgent-->>User: Final result
```

**Sources:** [app/agent/browser.py:120-130](), [app/agent/toolcall.py:39-164]()

### Think Method Override

The `BrowserAgent` overrides the `think()` method to inject browser state:

```python
async def think(self) -> bool:
    """Process current state and decide next actions using tools, with browser state info added"""
    self.next_step_prompt = await self.browser_context_helper.format_next_step_prompt()
    return await super().think()
```

**Flow:**
1. Call `format_next_step_prompt()` to get browser-aware prompt
2. Screenshot (if available) is added to memory as a separate message
3. Prompt includes URL, tabs, scroll position
4. Delegate to parent `ToolCallAgent.think()` for LLM interaction

**Sources:** [app/agent/browser.py:120-125]()

---

## Tool Integration

### Available Tools

The `BrowserAgent` restricts its toolset to two tools [app/agent/browser.py:105-111]():

```mermaid
graph LR
    BrowserAgent --> ToolCollection
    ToolCollection --> BrowserUseTool
    ToolCollection --> Terminate
    
    BrowserUseTool --> Navigate["go_to_url, go_back, web_search"]
    BrowserUseTool --> Interact["click_element, input_text, scroll"]
    BrowserUseTool --> Extract["extract_content LLM-powered"]
    BrowserUseTool --> Tabs["switch_tab, open_tab, close_tab"]
    
    Terminate --> Complete["Signal task completion"]
```

### Tool Execution

Tool execution follows the standard `ToolCallAgent` pattern [app/agent/toolcall.py:131-164]():

1. LLM returns tool calls with function name and arguments
2. `act()` method iterates through tool calls
3. Each tool is executed via `execute_tool()`
4. Results are added to memory as tool messages
5. Special tools (like `Terminate`) trigger state transitions

**Sources:** [app/agent/browser.py:105-111](), [app/agent/toolcall.py:131-164]()

---

## Lifecycle Management

### Initialization

```mermaid
graph TD
    A["BrowserAgent.__init__"] --> B["Pydantic model validation"]
    B --> C["initialize_helper() validator"]
    C --> D["Create BrowserContextHelper"]
    D --> E["BrowserContextHelper stores agent reference"]
    E --> F["Agent ready for execution"]
```

### Cleanup

The cleanup process [app/agent/browser.py:127-129]() ensures browser resources are released:

```python
async def cleanup(self):
    """Clean up browser agent resources by calling parent cleanup."""
    await self.browser_context_helper.cleanup_browser()
```

This delegates to `BrowserContextHelper.cleanup_browser()` [app/agent/browser.py:81-84](), which:
1. Retrieves `BrowserUseTool` from `available_tools`
2. Calls `BrowserUseTool.cleanup()` if available
3. Closes browser context and browser instance

The cleanup is automatically called by `ToolCallAgent.run()` in a `finally` block [app/agent/toolcall.py:245-250]().

**Sources:** [app/agent/browser.py:127-130](), [app/agent/browser.py:81-84](), [app/agent/toolcall.py:245-250]()

---

## Configuration

### System Prompts

The agent uses specialized prompts from `app/prompt/browser.py`:

- **`SYSTEM_PROMPT`**: Instructs the agent on browser capabilities and best practices
- **`NEXT_STEP_PROMPT`**: Template with placeholders for browser state injection

The `next_step_prompt` is dynamically formatted with:
- `{url_placeholder}`: Current URL and title
- `{tabs_placeholder}`: Tab count
- `{content_above_placeholder}`: Scrollable content above viewport
- `{content_below_placeholder}`: Scrollable content below viewport
- `{results_placeholder}`: Reserved for additional context

**Sources:** [app/agent/browser.py:98-99](), [app/agent/browser.py:73-79]()

### Browser Configuration

Browser behavior is controlled by `config.browser_config` (see [Tool and System Configuration](#5.3)):

- **Headless mode**: Enable/disable browser UI
- **Proxy settings**: HTTP/HTTPS proxy configuration
- **Security settings**: `disable_security` flag
- **Chromium arguments**: Extra command-line args
- **Connection modes**: Chrome instance path, WSS URL, or CDP URL
- **Context configuration**: Viewport size, user agent, etc.

The configuration is loaded in `BrowserUseTool._ensure_browser_initialized()` [app/tool/browser_use_tool.py:141-188]().

**Sources:** [app/tool/browser_use_tool.py:141-188]()

---

## Comparison with Manus Agent

While `BrowserAgent` is specialized for web tasks, the `Manus` agent also includes browser capabilities as part of a broader toolset:

| Feature | BrowserAgent | Manus |
|---------|-------------|-------|
| **Toolset** | `BrowserUseTool`, `Terminate` | `PythonExecute`, `BrowserUseTool`, `StrReplaceEditor`, `AskHuman`, `Terminate`, MCP tools |
| **Browser Context** | Always injected in `think()` | Conditionally injected if browser recently used |
| **Focus** | Web interaction only | General-purpose with optional web capabilities |
| **Prompt** | Browser-specific system prompt | General-purpose system prompt |

The `Manus` agent uses the same `BrowserContextHelper` [app/agent/manus.py:45]() but only activates browser context injection when recent messages contain browser tool calls [app/agent/manus.py:147-153]().

**Sources:** [app/agent/browser.py:87-130](), [app/agent/manus.py:18-166]()

---

## Usage Example

```python
from app.agent.browser import BrowserAgent

# Create agent instance
agent = BrowserAgent()

# Run with a web task
result = await agent.run(
    "Navigate to example.com and extract the main heading"
)

# Agent will:
# 1. Capture browser state + screenshot
# 2. Inject into LLM context
# 3. Use BrowserUseTool to navigate
# 4. Extract content using LLM-powered extraction
# 5. Return result
```

The agent automatically manages browser lifecycle and injects visual context into each reasoning step.

**Sources:** [app/agent/browser.py:87-130]()

---

# Page: Data Analysis Agent

# Data Analysis Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/data_analysis.py](app/agent/data_analysis.py)
- [app/prompt/planning.py](app/prompt/planning.py)
- [app/prompt/visualization.py](app/prompt/visualization.py)
- [app/tool/chart_visualization/__init__.py](app/tool/chart_visualization/__init__.py)
- [app/tool/chart_visualization/chart_prepare.py](app/tool/chart_visualization/chart_prepare.py)
- [app/tool/chart_visualization/data_visualization.py](app/tool/chart_visualization/data_visualization.py)
- [app/tool/chart_visualization/src/chartVisualize.ts](app/tool/chart_visualization/src/chartVisualize.ts)
- [run_flow.py](run_flow.py)

</details>



## Purpose and Scope

The Data Analysis Agent is a specialized agent within OpenManus designed to handle data analysis and visualization tasks. This agent orchestrates a multi-stage workflow that processes raw data through Python execution, prepares visualization metadata, and generates interactive charts using an AI-powered visualization library.

This document covers the `DataAnalysis` agent class, its tool collection, the visualization pipeline architecture, and integration with the VMind/VChart TypeScript libraries. For information about the base agent framework, see [BaseAgent and ToolCallAgent](#3.1). For details on individual visualization tools, see [Data Visualization Pipeline](#5.5). For multi-agent workflows that include this agent, see [Execution Modes](#1.3).

---

## Agent Class Definition

The `DataAnalysis` agent extends `ToolCallAgent` and is configured with a specialized set of tools and prompts optimized for data analysis tasks.

### Class Structure

```mermaid
classDiagram
    class ToolCallAgent {
        <<abstract>>
        +think_act_loop()
        +execute_tools()
    }
    
    class DataAnalysis {
        +name: "Data_Analysis"
        +description: str
        +system_prompt: str
        +next_step_prompt: str
        +max_observe: 15000
        +max_steps: 20
        +available_tools: ToolCollection
    }
    
    class ToolCollection {
        +NormalPythonExecute
        +VisualizationPrepare
        +DataVisualization
        +Terminate
    }
    
    class NormalPythonExecute {
        +execute(code: str)
        +name: "normal_python_execute"
    }
    
    class VisualizationPrepare {
        +execute(code: str, code_type: str)
        +name: "visualization_preparation"
    }
    
    class DataVisualization {
        +execute(json_path: str, output_type: str)
        +invoke_vmind()
        +data_visualization()
        +add_insighs()
    }
    
    ToolCallAgent <|-- DataAnalysis
    DataAnalysis --> ToolCollection
    ToolCollection --> NormalPythonExecute
    ToolCollection --> VisualizationPrepare
    ToolCollection --> DataVisualization
    NormalPythonExecute <|-- VisualizationPrepare
```

The `DataAnalysis` class is defined with the following key attributes:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `name` | `"Data_Analysis"` | Agent identifier |
| `max_observe` | `15000` | Maximum observation length in characters |
| `max_steps` | `20` | Maximum think-act iterations |
| `system_prompt` | From `SYSTEM_PROMPT` | Core behavioral instructions |
| `next_step_prompt` | From `NEXT_STEP_PROMPT` | Step-by-step planning guidance |

Sources: [app/agent/data_analysis.py:12-37]()

---

## Tool Collection

The agent is initialized with four tools that work together to accomplish data analysis and visualization tasks:

### Tool Workflow Diagram

```mermaid
graph TB
    User["User Task"]
    DA["DataAnalysis Agent"]
    NPE["NormalPythonExecute"]
    VP["VisualizationPrepare"]
    DV["DataVisualization"]
    Term["Terminate"]
    
    User -->|"task description"| DA
    DA -->|"Step 1: Process data"| NPE
    NPE -->|"executes Python code"| RawData["Raw Data Processing"]
    
    DA -->|"Step 2: Prepare metadata"| VP
    VP -->|"generates JSON + CSV"| Files["CSV Files + JSON Metadata"]
    
    DA -->|"Step 3: Generate charts"| DV
    Files -->|"reads files"| DV
    DV -->|"spawns Node.js process"| Charts["PNG/HTML Charts + Insights"]
    
    DA -->|"Step 4: Complete"| Term
    Term -->|"FINISHED state"| Result["Final Report"]
```

### Tool Details

**1. NormalPythonExecute**
- Executes arbitrary Python code for data loading, processing, and transformation
- Used for initial data analysis and manipulation
- Sources: [app/tool/chart_visualization/python_execute.py]()

**2. VisualizationPrepare**
- Extends `NormalPythonExecute` with specialized parameters
- Generates two types of metadata:
  - **visualization**: Creates CSV files and JSON with `{csvFilePath, chartTitle}` format
  - **insight**: Creates JSON with `{chartPath, insights_id}` format for adding insights to existing charts
- Sources: [app/tool/chart_visualization/chart_prepare.py:4-38]()

**3. DataVisualization**
- Orchestrates the TypeScript-based VMind visualization process
- Supports two modes: `visualization` (create charts) and `insight` (add insights to charts)
- Spawns Node.js subprocess to execute VMind chart generation
- Sources: [app/tool/chart_visualization/data_visualization.py:15-264]()

**4. Terminate**
- Standard tool to signal task completion
- Sets agent state to `FINISHED`

Sources: [app/agent/data_analysis.py:30-36]()

---

## Data Visualization Pipeline

The visualization pipeline is a three-stage process that bridges Python data processing with TypeScript chart rendering.

### Pipeline Architecture

```mermaid
sequenceDiagram
    participant Agent as DataAnalysis Agent
    participant VP as VisualizationPrepare
    participant FS as File System
    participant DV as DataVisualization
    participant Node as Node.js Process
    participant VMind as VMind Library
    participant VChart as VChart Renderer
    
    Agent->>VP: execute(code, code_type)
    VP->>VP: Run Python code
    VP->>FS: Write CSV files
    VP->>FS: Write JSON metadata
    VP-->>Agent: Success + file paths
    
    Agent->>DV: execute(json_path, output_type)
    DV->>FS: Read JSON metadata
    DV->>FS: Read CSV files
    DV->>DV: Convert CSV to JSON records
    
    DV->>Node: asyncio.create_subprocess_exec
    Note over DV,Node: Spawn: npx ts-node chartVisualize.ts
    DV->>Node: Send JSON via stdin
    
    Node->>VMind: new VMind(llm_config)
    Node->>VMind: generateChart(userPrompt, dataset)
    VMind->>VMind: LLM call for chart spec
    VMind-->>Node: spec + chartType
    
    Node->>VChart: Render chart from spec
    alt output_type == "png"
        Node->>Node: Launch Puppeteer
        Node->>Node: getBase64(spec)
        Node->>FS: Write PNG file
    else output_type == "html"
        Node->>FS: Write HTML file
    end
    
    Node->>VMind: getInsights(spec)
    VMind-->>Node: insights array
    Node->>FS: Write insights.md
    Node->>FS: Write spec.json
    
    Node-->>DV: JSON result via stdout
    DV-->>Agent: Chart paths + insights
```

### Stage 1: Data Preparation with VisualizationPrepare

The `VisualizationPrepare` tool executes Python code that:
1. Loads and processes raw data
2. Generates cleaned CSV files for visualization
3. Creates JSON metadata describing each chart

The JSON format for visualization mode:
```json
[
  {
    "csvFilePath": "path/to/data.csv",
    "chartTitle": "Product sales distribution"
  }
]
```

Sources: [app/tool/chart_visualization/chart_prepare.py:4-38]()

### Stage 2: Orchestration with DataVisualization

The `DataVisualization` tool acts as a Python-to-TypeScript bridge:

1. **File Reading**: Reads JSON metadata and CSV files from disk
2. **Data Transformation**: Converts CSV to JSON records using pandas
3. **Subprocess Management**: Spawns Node.js subprocess with `asyncio.create_subprocess_exec`
4. **Parameter Passing**: Sends visualization parameters via stdin as JSON
5. **Result Collection**: Captures stdout/stderr and parses results

Key method: `invoke_vmind()` at [app/tool/chart_visualization/data_visualization.py:217-263]()

```python
vmind_params = {
    "llm_config": {"base_url": ..., "model": ..., "api_key": ...},
    "user_prompt": chart_description,
    "dataset": dict_data,
    "file_name": file_name,
    "output_type": output_type,
    "task_type": task_type,
    "directory": workspace_root,
    "language": language
}
```

Sources: [app/tool/chart_visualization/data_visualization.py:94-263]()

### Stage 3: Chart Generation with VMind/VChart (TypeScript)

The TypeScript component (`chartVisualize.ts`) executes in a Node.js subprocess:

**VMind Integration**:
- Initializes `VMind` client with LLM configuration
- Calls `vmind.generateChart(userPrompt, undefined, dataset, options)` 
- VMind makes LLM calls to generate intelligent chart specifications
- Returns a VChart-compatible spec object

**Chart Rendering**:
- For PNG output: Uses Puppeteer to render chart and capture as base64
- For HTML output: Generates standalone HTML file with VChart library
- VChart renders the specification as an interactive chart

**Insights Generation**:
- Calls `vmind.getInsights(spec, options)` with various algorithms
- Supports 12 insight algorithms (trending, correlation, outliers, etc.)
- Generates markdown file with numbered insights

Sources: [app/tool/chart_visualization/src/chartVisualize.ts:172-286](), [app/tool/chart_visualization/src/chartVisualize.ts:324-372]()

### File Output Structure

```
workspace/
└── visualization/
    ├── filename.csv         # Source data
    ├── filename.json        # Chart specification
    ├── filename.png/html    # Rendered chart
    └── filename.md          # Insights (optional)
```

Sources: [app/tool/chart_visualization/src/chartVisualize.ts:100-116]()

---

## Planning Prompts System

The `DataAnalysis` agent uses a two-tier prompting system to guide its behavior:

### System Prompt

The `SYSTEM_PROMPT` establishes the agent's core identity and operational guidelines:

```
You are an AI agent designed to data analysis / visualization task.
You have various tools at your disposal that you can call upon to efficiently 
complete complex requests.

# Note:
1. The workspace directory is: {directory}; Read / write file in workspace
2. Generate analysis conclusion report in the end
```

This prompt is injected with the workspace directory path from `config.workspace_root` at initialization.

Sources: [app/prompt/visualization.py:1-4]()

### Next Step Prompt

The `NEXT_STEP_PROMPT` guides the agent's step-by-step decision-making:

```
Based on user needs, break down the problem and use different tools step by step 
to solve it.

# Note
1. Each step select the most appropriate tool proactively (ONLY ONE).
2. After using each tool, clearly explain the execution results and suggest the next steps.
3. When observation with Error, review and fix it.
```

This prompt encourages:
- Sequential tool selection (one tool per step)
- Explicit result explanation after each tool execution
- Error handling and correction

Sources: [app/prompt/visualization.py:6-10]()

---

## Execution Flow

### Agent Invocation via run_flow.py

The `DataAnalysis` agent is typically invoked through the multi-agent flow system:

```mermaid
graph LR
    RunFlow["run_flow.py"]
    Config["config.run_flow_config"]
    Factory["FlowFactory"]
    Flow["PlanningFlow"]
    Agents["Agent Dictionary"]
    DA["DataAnalysis()"]
    Manus["Manus()"]
    
    RunFlow -->|"checks config"| Config
    Config -->|"use_data_analysis_agent"| Agents
    Agents -->|"if enabled"| DA
    Agents -->|"always"| Manus
    RunFlow -->|"creates"| Factory
    Factory -->|"FlowType.PLANNING"| Flow
    Flow -->|"receives"| Agents
    Flow -->|"execute(prompt)"| Result["Task Result"]
```

The agent is conditionally included based on configuration:

```python
agents = {"manus": Manus()}
if config.run_flow_config.use_data_analysis_agent:
    agents["data_analysis"] = DataAnalysis()
```

Sources: [run_flow.py:11-27]()

### Think-Act Cycle

Once invoked, the agent follows the standard `ToolCallAgent` think-act cycle:

1. **LLM Query**: Agent queries LLM with available tools and conversation history
2. **Tool Selection**: LLM returns tool calls with parameters
3. **Tool Execution**: Agent executes selected tool(s)
4. **Memory Update**: Results are added to conversation memory
5. **Loop**: Repeat until `Terminate` tool is called or `max_steps` reached (20)

The `max_observe` parameter (15000 characters) limits the size of tool outputs added to memory, preventing context overflow.

Sources: [app/agent/data_analysis.py:26-27]()

---

## VMind Integration Details

The VMind integration enables AI-powered chart generation through a sophisticated TypeScript library.

### VMind Client Configuration

```mermaid
graph TB
    DV["DataVisualization.llm"]
    Config["LLM Configuration"]
    VMind["VMind Client"]
    OpenAI["OpenAI-compatible API"]
    
    DV -->|"extracts"| Config
    Config -->|"base_url, model, api_key"| VMind
    VMind -->|"HTTP requests"| OpenAI
    
    subgraph "VMind Parameters"
        URL["url: base_url/chat/completions"]
        Model["model: e.g., gpt-4"]
        Headers["headers: api-key, Authorization"]
    end
    
    Config --> URL
    Config --> Model
    Config --> Headers
```

The `DataVisualization` tool initializes its own `LLM` instance and passes configuration to VMind:

```python
llm_config = {
    "base_url": self.llm.base_url,
    "model": self.llm.model,
    "api_key": self.llm.api_key,
}
```

VMind is instantiated in TypeScript:
```typescript
const vmind = new VMind({
    url: `${baseUrl}/chat/completions`,
    model,
    headers: {
        "api-key": apiKey,
        "Authorization": `Bearer ${apiKey}`
    }
});
```

Sources: [app/tool/chart_visualization/data_visualization.py:227-231](), [app/tool/chart_visualization/src/chartVisualize.ts:342-349]()

### Chart Generation Options

VMind's `generateChart` method accepts several options:

| Option | Value | Purpose |
|--------|-------|---------|
| `enableDataQuery` | `false` | Disables data querying (data already provided) |
| `theme` | `"light"` | Chart color theme |

Sources: [app/tool/chart_visualization/src/chartVisualize.ts:204-212]()

### Insights Algorithms

The insights generation supports 12 algorithmic analysis types:

```typescript
enum AlgorithmType {
    OverallTrending = "overallTrend",
    AbnormalTrend = "abnormalTrend",
    PearsonCorrelation = "pearsonCorrelation",
    SpearmanCorrelation = "spearmanCorrelation",
    ExtremeValue = "extremeValue",
    MajorityValue = "majorityValue",
    StatisticsAbnormal = "statisticsAbnormal",
    StatisticsBase = "statisticsBase",
    DbscanOutlier = "dbscanOutlier",
    LOFOutlier = "lofOutlier",
    TurningPoint = "turningPoint",
    PageHinkley = "pageHinkley",
    DifferenceOutlier = "differenceOutlier",
    Volatility = "volatility"
}
```

Only specific chart types support insights (Bar, Line, Area, Scatter, DualAxis). The agent can optionally add selected insights to charts using the `insight` mode.

Sources: [app/tool/chart_visualization/src/chartVisualize.ts:7-22](), [app/tool/chart_visualization/src/chartVisualize.ts:238-266]()

---

## Configuration and Dependencies

### Required Configuration

The agent requires the following configuration elements:

1. **Workspace Directory**: Configured via `config.workspace_root`, used for file I/O operations
2. **LLM Configuration**: Inherited from base agent, used both for agent reasoning and VMind chart generation
3. **Node.js Environment**: Must have Node.js, npm, and TypeScript installed for VMind execution

Sources: [app/agent/data_analysis.py:23]()

### Tool Dependencies

| Tool | Primary Dependency |
|------|-------------------|
| `NormalPythonExecute` | Python interpreter (built-in) |
| `VisualizationPrepare` | Extends `NormalPythonExecute` |
| `DataVisualization` | pandas, asyncio, Node.js/TypeScript runtime |
| VMind (subprocess) | @visactor/vmind, @visactor/vchart, puppeteer |

### TypeScript Dependencies

The TypeScript visualization component requires:
- `@visactor/vmind`: AI-powered chart specification generation
- `@visactor/vchart`: Chart rendering library
- `puppeteer`: Headless browser for PNG generation
- Standard Node.js libraries (path, fs)

Sources: [app/tool/chart_visualization/src/chartVisualize.ts:1-5]()

---

## Error Handling

The agent implements multi-level error handling:

### Python-Level Errors

```python
try:
    # Tool execution
except Exception as e:
    return {
        "observation": f"Error: {e}",
        "success": False
    }
```

Sources: [app/tool/chart_visualization/data_visualization.py:211-215]()

### Subprocess Errors

The `DataVisualization` tool handles Node.js subprocess errors:

1. **Return Code Check**: Verifies `process.returncode == 0`
2. **stderr Capture**: Returns Node.js error messages
3. **Exception Handling**: Catches subprocess communication failures

Sources: [app/tool/chart_visualization/data_visualization.py:254-263]()

### Chart Generation Errors

Multiple charts can be generated in parallel using `asyncio.gather`. Errors are collected per-chart and reported separately from successful generations:

```python
error_list = []
success_list = []
for index, result in enumerate(results):
    if "error" in result and "chart_path" not in result:
        error_list.append(f"Error in {csv_path}: {result['error']}")
    else:
        success_list.append(...)
```

Sources: [app/tool/chart_visualization/data_visualization.py:127-146]()

---

# Page: MCP Agent

# MCP Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/mcp.py](app/agent/mcp.py)
- [app/mcp/__init__.py](app/mcp/__init__.py)
- [app/mcp/server.py](app/mcp/server.py)
- [app/tool/mcp.py](app/tool/mcp.py)
- [app/tool/tool_collection.py](app/tool/tool_collection.py)
- [config/mcp.example.json](config/mcp.example.json)
- [main.py](main.py)
- [run_mcp.py](run_mcp.py)

</details>



## Purpose and Scope

The MCP Agent is a specialized agent implementation focused on interacting with MCP (Model Context Protocol) servers and dynamically using their exposed tools. Unlike the general-purpose Manus agent which includes MCP tools alongside many other capabilities (see [Manus Agent](#2.2)), the MCP Agent is designed specifically for workflows where external MCP-provided tools are the primary interface.

This document covers the `MCPAgent` class architecture, connection management, tool refresh mechanisms, and lifecycle patterns. For information about the underlying MCP protocol and client infrastructure, see [MCP Client Architecture](#7.1). For details on running the MCP Agent, see [Execution Modes](#1.3).

**Sources:** [app/agent/mcp.py:1-186](), [run_mcp.py:1-117]()

---

## Architecture Overview

### Class Hierarchy

The `MCPAgent` extends `ToolCallAgent` and specializes it for MCP server interaction. It manages dynamic tool discovery, periodic tool refresh, and lifecycle management of MCP connections.

```mermaid
classDiagram
    ToolCallAgent <|-- MCPAgent
    
    class ToolCallAgent {
        +available_tools: ToolCollection
        +think() bool
        +act() str
        +execute_tool() str
    }
    
    class MCPAgent {
        +mcp_clients: MCPClients
        +connection_type: str
        +tool_schemas: Dict
        +_refresh_tools_interval: int
        +initialize() async
        +_refresh_tools() async
        +cleanup() async
    }
    
    MCPAgent --> MCPClients : "manages"
    MCPClients --> MCPClientTool : "creates"
    
    class MCPClients {
        +sessions: Dict~str,ClientSession~
        +exit_stacks: Dict~str,AsyncExitStack~
        +connect_sse() async
        +connect_stdio() async
        +list_tools() async
        +disconnect() async
    }
    
    class MCPClientTool {
        +session: ClientSession
        +server_id: str
        +original_name: str
        +execute() async
    }
```

**Sources:** [app/agent/mcp.py:13-186](), [app/tool/mcp.py:14-195]()

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `MCPAgent` | Agent Class | Orchestrates MCP tool usage with periodic refresh |
| `MCPClients` | ToolCollection | Manages connections to multiple MCP servers |
| `MCPClientTool` | BaseTool | Proxy for individual tools exposed by MCP servers |
| `connection_type` | str | Transport mechanism: `"stdio"` or `"sse"` |
| `tool_schemas` | Dict | Tracks tool signatures to detect server-side changes |
| `_refresh_tools_interval` | int | Steps between tool list refreshes (default: 5) |

**Sources:** [app/agent/mcp.py:13-38](), [app/tool/mcp.py:37-49]()

---

## Connection Types and Initialization

### Supported Transports

The MCP Agent supports two connection transports defined by the MCP protocol:

#### 1. Stdio Transport

Process-based communication via stdin/stdout pipes. The agent spawns the MCP server as a subprocess and communicates through standard streams.

```mermaid
sequenceDiagram
    participant Agent as "MCPAgent"
    participant Clients as "MCPClients"
    participant Process as "MCP Server Process"
    
    Agent->>Clients: "connect_stdio(command, args)"
    Clients->>Process: "spawn subprocess"
    Process-->>Clients: "stdin/stdout streams"
    Clients->>Process: "ClientSession.initialize()"
    Process-->>Clients: "handshake complete"
    Clients->>Process: "list_tools()"
    Process-->>Clients: "ListToolsResult"
    Clients->>Clients: "create MCPClientTool proxies"
    Clients-->>Agent: "tools ready"
```

**Sources:** [app/tool/mcp.py:71-95](), [app/agent/mcp.py:63-67]()

**Configuration Example:**
```python
await agent.initialize(
    connection_type="stdio",
    command=sys.executable,
    args=["-m", "app.mcp.server"]
)
```

**Sources:** [run_mcp.py:28-32]()

#### 2. SSE Transport

HTTP-based Server-Sent Events connection for network-based MCP servers. Connects to a running HTTP endpoint.

```python
await agent.initialize(
    connection_type="sse",
    server_url="http://127.0.0.1:8000/sse"
)
```

**Sources:** [app/tool/mcp.py:50-69](), [app/agent/mcp.py:59-62]()

### Initialization Flow

The `initialize()` method performs the following steps:

```mermaid
flowchart TD
    Start["initialize(connection_type, server_url?, command?, args?)"]
    CheckType{"connection_type?"}
    
    ConnectSSE["mcp_clients.connect_sse(server_url)"]
    ConnectStdio["mcp_clients.connect_stdio(command, args)"]
    
    CreateSession["Create ClientSession with AsyncExitStack"]
    Initialize["session.initialize() - protocol handshake"]
    ListTools["session.list_tools()"]
    
    CreateProxies["Create MCPClientTool for each tool<br/>with sanitized names: mcp_{server_id}_{tool_name}"]
    
    RefreshTools["_refresh_tools() - store initial schemas"]
    
    AddSystemMsg["Add system message with available tools list"]
    
    End["Initialization complete"]
    
    Start --> CheckType
    CheckType -->|"sse"| ConnectSSE
    CheckType -->|"stdio"| ConnectStdio
    
    ConnectSSE --> CreateSession
    ConnectStdio --> CreateSession
    
    CreateSession --> Initialize
    Initialize --> ListTools
    ListTools --> CreateProxies
    CreateProxies --> RefreshTools
    RefreshTools --> AddSystemMsg
    AddSystemMsg --> End
```

**Sources:** [app/agent/mcp.py:40-85](), [app/tool/mcp.py:97-126]()

**Key implementation details:**

1. **Server ID:** Each connection is tracked with a unique `server_id` (defaults to URL or command). This enables multi-server support in `MCPClients`.

2. **Tool Name Sanitization:** Tool names are prefixed with `mcp_{server_id}_` and sanitized to match requirements [app/tool/mcp.py:128-145]():
   - Replace invalid characters with underscores
   - Remove consecutive underscores
   - Truncate to 64 characters

3. **AsyncExitStack:** Used for proper cleanup of async resources (sessions and transports) [app/tool/mcp.py:61-66]().

**Sources:** [app/agent/mcp.py:40-85](), [app/tool/mcp.py:50-126]()

---

## Tool Refresh Mechanism

A key differentiator of `MCPAgent` is its periodic tool refresh capability. This allows the agent to detect when MCP servers add, remove, or modify tools during execution.

### Refresh Interval

The agent refreshes tools every N steps, controlled by `_refresh_tools_interval` (default: 5):

```python
async def think(self) -> bool:
    # Refresh tools periodically
    if self.current_step % self._refresh_tools_interval == 0:
        await self._refresh_tools()
```

**Sources:** [app/agent/mcp.py:143-144]()

### Change Detection

The `_refresh_tools()` method tracks three types of changes:

```mermaid
flowchart TD
    Start["_refresh_tools()"]
    
    CheckSessions{"sessions exist?"}
    ReturnEmpty["return ([], [])"]
    
    ListTools["response = await mcp_clients.list_tools()"]
    GetCurrent["current_tools = {tool.name: tool.inputSchema}"]
    
    Compare["Compare with stored tool_schemas"]
    
    CalcAdded["added_tools = current - previous"]
    CalcRemoved["removed_tools = previous - current"]
    CalcChanged["changed_tools = tools with different schemas"]
    
    UpdateSchemas["tool_schemas = current_tools"]
    
    LogAdded{"added_tools?"}
    NotifyAdded["Add system message:<br/>'New tools available: ...'"]
    
    LogRemoved{"removed_tools?"}
    NotifyRemoved["Add system message:<br/>'Tools no longer available: ...'"]
    
    LogChanged{"changed_tools?"}
    LogInfo["logger.info('Changed MCP tools: ...')"]
    
    Return["return (added_tools, removed_tools)"]
    
    Start --> CheckSessions
    CheckSessions -->|No| ReturnEmpty
    CheckSessions -->|Yes| ListTools
    
    ListTools --> GetCurrent
    GetCurrent --> Compare
    Compare --> CalcAdded
    Compare --> CalcRemoved
    Compare --> CalcChanged
    
    CalcAdded --> UpdateSchemas
    CalcRemoved --> UpdateSchemas
    CalcChanged --> UpdateSchemas
    
    UpdateSchemas --> LogAdded
    LogAdded -->|Yes| NotifyAdded
    LogAdded -->|No| LogRemoved
    NotifyAdded --> LogRemoved
    
    LogRemoved -->|Yes| NotifyRemoved
    LogRemoved -->|No| LogChanged
    NotifyRemoved --> LogChanged
    
    LogChanged -->|Yes| LogInfo
    LogChanged -->|No| Return
    LogInfo --> Return
```

**Sources:** [app/agent/mcp.py:87-132]()

### Change Notification

When tools change, the agent injects system messages into its memory to inform the LLM:

| Change Type | System Message | Purpose |
|-------------|----------------|---------|
| Added | `"New tools available: {tool_names}"` | Informs LLM of new capabilities |
| Removed | `"Tools no longer available: {tool_names}"` | Prevents attempts to use removed tools |
| Changed | (logged only) | Schema modifications tracked but not announced |

**Sources:** [app/agent/mcp.py:117-130]()

---

## Think-Act Cycle

The `MCPAgent.think()` method extends the parent `ToolCallAgent.think()` with MCP-specific logic:

```mermaid
flowchart TD
    Start["think()"]
    
    CheckSessions{"mcp_clients.sessions<br/>and tool_map exist?"}
    SessionLost["state = FINISHED<br/>return False"]
    
    CheckRefresh{"current_step %<br/>_refresh_tools_interval == 0?"}
    RefreshTools["await _refresh_tools()"]
    
    CheckToolMap{"tool_map empty<br/>after refresh?"}
    ServerShutdown["state = FINISHED<br/>return False"]
    
    ParentThink["await super().think()"]
    
    Return["return result"]
    
    Start --> CheckSessions
    CheckSessions -->|No| SessionLost
    CheckSessions -->|Yes| CheckRefresh
    
    CheckRefresh -->|Yes| RefreshTools
    CheckRefresh -->|No| ParentThink
    
    RefreshTools --> CheckToolMap
    CheckToolMap -->|Yes| ServerShutdown
    CheckToolMap -->|No| ParentThink
    
    ParentThink --> Return
```

**Sources:** [app/agent/mcp.py:134-152]()

### Session Monitoring

The agent monitors MCP session health and automatically terminates if:
1. **Sessions are lost:** `mcp_clients.sessions` becomes empty
2. **Tools disappear:** `mcp_clients.tool_map` becomes empty after refresh

This allows graceful shutdown when MCP servers disconnect or terminate.

**Sources:** [app/agent/mcp.py:137-149]()

### Tool Execution

Tool execution follows the standard `ToolCallAgent` pattern, but tools are routed to MCP servers via RPC:

```mermaid
sequenceDiagram
    participant Agent as "MCPAgent"
    participant ToolCol as "MCPClients"
    participant Proxy as "MCPClientTool"
    participant Session as "ClientSession"
    participant Server as "MCP Server"
    
    Agent->>ToolCol: "execute(name='mcp_server1_bash', args=...)"
    ToolCol->>ToolCol: "lookup in tool_map"
    ToolCol->>Proxy: "execute(**kwargs)"
    Proxy->>Session: "call_tool(original_name='bash', kwargs)"
    Session->>Server: "JSON-RPC call_tool message"
    Server-->>Session: "ToolResult with content"
    Session-->>Proxy: "result.content"
    Proxy->>Proxy: "Extract TextContent"
    Proxy-->>Agent: "ToolResult(output=...)"
```

**Sources:** [app/tool/mcp.py:21-34](), [app/agent/toolcall.py]() (implied from ToolCallAgent)

---

## Special Tool Handling

### Terminate Tool

The MCP Agent recognizes tools named `"terminate"` (case-insensitive) as special termination signals:

```python
def _should_finish_execution(self, name: str, **kwargs) -> bool:
    """Determine if tool execution should finish the agent"""
    return name.lower() == "terminate"
```

**Sources:** [app/agent/mcp.py:167-170]()

When the terminate tool is called, the agent sets `state = AgentState.FINISHED` and ends execution.

### Multimedia Response Handling

When tools return base64-encoded images, the agent injects a system message to guide the LLM's response:

```python
async def _handle_special_tool(self, name: str, result: Any, **kwargs) -> None:
    # First process with parent handler
    await super()._handle_special_tool(name, result, **kwargs)
    
    # Handle multimedia responses
    if isinstance(result, ToolResult) and result.base64_image:
        self.memory.add_message(
            Message.system_message(
                MULTIMEDIA_RESPONSE_PROMPT.format(tool_name=name)
            )
        )
```

**Sources:** [app/agent/mcp.py:154-165]()

---

## Lifecycle Management

### Cleanup Process

The `cleanup()` method ensures proper disconnection from all MCP servers:

```mermaid
flowchart TD
    Start["cleanup()"]
    
    CheckSessions{"mcp_clients.sessions<br/>exist?"}
    Skip["return"]
    
    Disconnect["await mcp_clients.disconnect()"]
    
    CloseStacks["For each server_id:<br/>await exit_stack.aclose()"]
    
    RemoveSessions["sessions.pop(server_id)"]
    RemoveStacks["exit_stacks.pop(server_id)"]
    
    RemoveTools["Remove tools from tool_map<br/>where tool.server_id == server_id"]
    
    UpdateTuple["tools = tuple(tool_map.values())"]
    
    Log["logger.info('MCP connection closed')"]
    
    End["return"]
    
    Start --> CheckSessions
    CheckSessions -->|No| Skip
    CheckSessions -->|Yes| Disconnect
    
    Disconnect --> CloseStacks
    CloseStacks --> RemoveSessions
    RemoveSessions --> RemoveStacks
    RemoveStacks --> RemoveTools
    RemoveTools --> UpdateTuple
    UpdateTuple --> Log
    Log --> End
```

**Sources:** [app/agent/mcp.py:172-176](), [app/tool/mcp.py:155-194]()

### Run Method with Guaranteed Cleanup

The `run()` method wraps the parent implementation to ensure cleanup occurs even on errors:

```python
async def run(self, request: Optional[str] = None) -> str:
    """Run the agent with cleanup when done."""
    try:
        result = await super().run(request)
        return result
    finally:
        # Ensure cleanup happens even if there's an error
        await self.cleanup()
```

**Sources:** [app/agent/mcp.py:178-185]()

This pattern ensures:
1. MCP sessions are always closed
2. AsyncExitStacks are properly cleaned up
3. No resource leaks occur, even on exceptions or KeyboardInterrupt

---

## Configuration

### MCP Configuration File

The agent can load server configurations from `config/mcp.example.json`:

```json
{
  "mcpServers": {
    "server1": {
      "type": "sse",
      "url": "http://localhost:8000/sse"
    }
  }
}
```

**Sources:** [config/mcp.example.json:1-8]()

### System Configuration

The `config.toml` includes MCP-specific settings:

```toml
[mcp_config]
server_reference = "app.mcp.server"
```

This `server_reference` is used by `run_mcp.py` to spawn the MCP server process in stdio mode [run_mcp.py:16-31]().

**Sources:** [run_mcp.py:14-36]()

---

## Usage Patterns

### Entry Point: run_mcp.py

The `MCPRunner` class provides three execution modes:

```mermaid
flowchart TD
    Start["python run_mcp.py"]
    
    ParseArgs["Parse command line arguments"]
    
    CreateRunner["runner = MCPRunner()"]
    
    Initialize["await runner.initialize(connection, server_url)"]
    
    CheckMode{"Execution mode?"}
    
    Prompt["args.prompt provided"]
    Interactive["args.interactive flag"]
    Default["No flags"]
    
    SinglePrompt["run_single_prompt(prompt)"]
    InteractiveLoop["run_interactive() - loop until 'exit'"]
    DefaultMode["run_default() - single prompt from stdin"]
    
    Cleanup["await runner.cleanup()"]
    
    End["Exit"]
    
    Start --> ParseArgs
    ParseArgs --> CreateRunner
    CreateRunner --> Initialize
    Initialize --> CheckMode
    
    CheckMode --> Prompt
    CheckMode --> Interactive
    CheckMode --> Default
    
    Prompt --> SinglePrompt
    Interactive --> InteractiveLoop
    Default --> DefaultMode
    
    SinglePrompt --> Cleanup
    InteractiveLoop --> Cleanup
    DefaultMode --> Cleanup
    
    Cleanup --> End
```

**Sources:** [run_mcp.py:91-112]()

### Usage Examples

#### Single Prompt Execution

```bash
python run_mcp.py --connection stdio --prompt "List all Python files in the current directory"
```

#### Interactive Mode

```bash
python run_mcp.py --interactive --connection sse --server-url http://localhost:8000/sse
```

#### Default Mode (Stdio)

```bash
python run_mcp.py
# Prompts: Enter your prompt: _
```

**Sources:** [run_mcp.py:69-88]()

---

## Comparison with Other Agents

| Feature | MCPAgent | Manus | BrowserAgent |
|---------|----------|-------|--------------|
| **Primary Focus** | MCP tool usage | General-purpose | Web interaction |
| **Tool Refresh** | ✓ Every 5 steps | ✗ | ✗ |
| **Dynamic Tools** | ✓ From MCP servers | ✓ Optional MCP | ✗ |
| **Built-in Tools** | Only Terminate | Bash, Browser, Search, etc. | BrowserUseTool, Search |
| **Entry Point** | `run_mcp.py` | `main.py` | Via Manus |
| **Max Steps** | 20 | 50 | 50 |
| **Browser Context** | ✗ | ✓ | ✓ |
| **Sandbox Support** | ✗ | ✓ | ✗ |

**Sources:** [app/agent/mcp.py:30](), [app/agent/manus.py]() (implied), [app/agent/browser.py]() (implied)

---

## Error Handling

### Connection Failures

The agent handles connection failures during initialization:

```python
if not command:
    raise ValueError("Command is required for stdio connection")
if not server_url:
    raise ValueError("Server URL is required for SSE connection")
```

**Sources:** [app/agent/mcp.py:60-68]()

### Session Loss During Execution

The `think()` method detects session loss and terminates gracefully:

```python
if not self.mcp_clients.sessions or not self.mcp_clients.tool_map:
    logger.info("MCP service is no longer available, ending interaction")
    self.state = AgentState.FINISHED
    return False
```

**Sources:** [app/agent/mcp.py:137-140]()

### Tool Execution Errors

`MCPClientTool` wraps remote calls with exception handling:

```python
try:
    result = await self.session.call_tool(self.original_name, kwargs)
    # ... extract content
    return ToolResult(output=content_str)
except Exception as e:
    return ToolResult(error=f"Error executing tool: {str(e)}")
```

**Sources:** [app/tool/mcp.py:26-34]()

---

## Implementation Details

### Key Class Attributes

| Attribute | Type | Default | Purpose |
|-----------|------|---------|---------|
| `name` | str | `"mcp_agent"` | Agent identifier |
| `system_prompt` | str | `SYSTEM_PROMPT` | Base instructions for the LLM |
| `next_step_prompt` | str | `NEXT_STEP_PROMPT` | Prompt template for next action |
| `mcp_clients` | MCPClients | Factory default | Manages MCP connections |
| `max_steps` | int | 20 | Maximum execution steps |
| `connection_type` | str | `"stdio"` | Transport type |
| `tool_schemas` | Dict | `{}` | Cached tool signatures |
| `_refresh_tools_interval` | int | 5 | Steps between refreshes |
| `special_tool_names` | List[str] | `["terminate"]` | Tools that trigger termination |

**Sources:** [app/agent/mcp.py:20-38]()

### Prompt Templates

The agent uses specialized prompts defined in [app/prompt/mcp.py]():

- **SYSTEM_PROMPT:** Base instructions for MCP tool usage
- **NEXT_STEP_PROMPT:** Template for next action selection
- **MULTIMEDIA_RESPONSE_PROMPT:** Guidance when tools return images

**Sources:** [app/agent/mcp.py:7](), [app/prompt/mcp.py]() (implied)

---

## Extension Points

### Custom MCP Servers

Developers can create custom MCP servers that the agent can connect to. The server must implement the MCP protocol (initialize, list_tools, call_tool).

Example server structure:
```python
from mcp.server.fastmcp import FastMCP

server = FastMCP("my_server")

@server.tool()
async def my_custom_tool(param1: str) -> str:
    """Tool description"""
    return result
```

**Sources:** [app/mcp/server.py:24-160]()

### Adjusting Refresh Interval

For servers with frequently changing tools, reduce the refresh interval:

```python
agent = MCPAgent()
agent._refresh_tools_interval = 3  # Refresh every 3 steps
```

**Sources:** [app/agent/mcp.py:35]()

### Adding Built-in Tools

While the MCP Agent is designed to use only MCP tools, developers can add built-in tools by modifying `initialize()`:

```python
from app.tool.bash import Bash

async def initialize(self, ...):
    # ... existing initialization
    self.available_tools.add_tool(Bash())
```

**Sources:** [app/agent/mcp.py:40-85]()

---

# Page: Sandbox Agents

# Sandbox Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/sandbox_agent.py](app/agent/sandbox_agent.py)
- [app/daytona/README.md](app/daytona/README.md)
- [app/daytona/sandbox.py](app/daytona/sandbox.py)
- [app/daytona/tool_base.py](app/daytona/tool_base.py)

</details>



This document describes the `SandboxManus` agent and its integration with Daytona sandboxes for isolated execution environments. SandboxManus extends the agent framework to execute tasks within containerized environments that provide VNC access, web services, and complete desktop automation capabilities.

For information about the base agent framework, see [BaseAgent and ToolCallAgent](#2.1). For information about the general-purpose Manus agent without sandbox isolation, see [Manus Agent](#2.2). For details on sandbox-specific tools, see [Sandbox Tools](#3.8).

## Overview

`SandboxManus` is a specialized agent that combines the capabilities of the Manus agent with Daytona sandbox infrastructure. It provides isolated execution environments with:

- **Desktop automation** via VNC-accessible environments
- **Persistent storage** in `/workspace` directory
- **Web service hosting** on configurable ports
- **Browser automation** within the sandbox
- **Shell command execution** in isolated containers
- **File operations** scoped to sandbox filesystem
- **MCP tool integration** for extensibility

The agent automatically provisions Daytona sandboxes on initialization and manages their lifecycle, including cleanup on termination.

**Sources:** [app/agent/sandbox_agent.py:21-224]()

## SandboxManus Agent Architecture

```mermaid
graph TB
    subgraph "Agent Hierarchy"
        BaseAgent["BaseAgent<br/>State & Memory"]
        ToolCallAgent["ToolCallAgent<br/>Tool Execution"]
        SandboxManus["SandboxManus<br/>Sandbox Integration"]
    end
    
    subgraph "Sandbox Infrastructure"
        DaytonaAPI["Daytona API<br/>daytona.io"]
        Sandbox["Sandbox Container<br/>whitezxj/sandbox:0.1.0"]
        Supervisord["Supervisord<br/>Process Manager"]
    end
    
    subgraph "Tools"
        SandboxTools["Sandbox Tools"]
        SBBrowser["SandboxBrowserTool<br/>Browser in Container"]
        SBFiles["SandboxFilesTool<br/>File Operations"]
        SBShell["SandboxShellTool<br/>Shell Commands"]
        SBVision["SandboxVisionTool<br/>Vision Capabilities"]
        MCPTools["MCP Tools<br/>Optional"]
    end
    
    subgraph "Access Points"
        VNC["VNC Access<br/>Port 6080"]
        WebService["Web Service<br/>Port 8080"]
        AutoAPI["Automation API<br/>Port 8000"]
    end
    
    BaseAgent --> ToolCallAgent
    ToolCallAgent --> SandboxManus
    
    SandboxManus -->|"create_sandbox()"| DaytonaAPI
    DaytonaAPI -->|"provisions"| Sandbox
    Sandbox -->|"runs"| Supervisord
    
    SandboxManus -->|"initializes"| SandboxTools
    SandboxTools --> SBBrowser
    SandboxTools --> SBFiles
    SandboxTools --> SBShell
    SandboxTools --> SBVision
    
    SandboxManus -->|"optional"| MCPTools
    
    Sandbox -->|"exposes"| VNC
    Sandbox -->|"exposes"| WebService
    Sandbox -->|"exposes"| AutoAPI
    
    SBBrowser -->|"uses"| AutoAPI
```

**Sources:** [app/agent/sandbox_agent.py:21-62](), [app/daytona/sandbox.py:102-148]()

## Class Definition and Properties

### SandboxManus Class

The `SandboxManus` class extends `ToolCallAgent` with sandbox management capabilities:

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Agent identifier: "SandboxManus" |
| `description` | `str` | Agent purpose description |
| `system_prompt` | `str` | System prompt from SYSTEM_PROMPT template |
| `next_step_prompt` | `str` | Next step prompt from NEXT_STEP_PROMPT template |
| `max_observe` | `int` | Maximum observation length: 10000 |
| `max_steps` | `int` | Maximum execution steps: 20 |
| `mcp_clients` | `MCPClients` | MCP client manager for remote tools |
| `available_tools` | `ToolCollection` | Tool registry with sandbox tools |
| `special_tool_names` | `list[str]` | Special tools like Terminate |
| `browser_context_helper` | `BrowserContextHelper` | Browser context manager |
| `connected_servers` | `Dict[str, str]` | Connected MCP servers by ID |
| `sandbox_link` | `Dict[str, Dict[str, str]]` | Sandbox URLs (VNC, website) |
| `_initialized` | `bool` | Initialization state flag |

**Sources:** [app/agent/sandbox_agent.py:21-62]()

## Initialization and Lifecycle

### Factory Method Pattern

`SandboxManus` uses the factory method pattern for proper asynchronous initialization:

```mermaid
sequenceDiagram
    participant Client
    participant SandboxManus
    participant DaytonaAPI
    participant Sandbox
    participant Tools
    
    Client->>SandboxManus: create(**kwargs)
    SandboxManus->>SandboxManus: __init__(kwargs)
    SandboxManus->>SandboxManus: initialize_mcp_servers()
    SandboxManus->>SandboxManus: initialize_sandbox_tools()
    
    SandboxManus->>DaytonaAPI: create_sandbox(password)
    DaytonaAPI->>Sandbox: provision container
    Sandbox->>Sandbox: start supervisord
    Sandbox-->>SandboxManus: sandbox instance
    
    SandboxManus->>Sandbox: get_preview_link(6080)
    Sandbox-->>SandboxManus: VNC URL
    SandboxManus->>Sandbox: get_preview_link(8080)
    Sandbox-->>SandboxManus: Website URL
    
    SandboxManus->>Tools: Create SandboxBrowserTool(sandbox)
    SandboxManus->>Tools: Create SandboxFilesTool(sandbox)
    SandboxManus->>Tools: Create SandboxShellTool(sandbox)
    SandboxManus->>Tools: Create SandboxVisionTool(sandbox)
    SandboxManus->>SandboxManus: available_tools.add_tools(*sb_tools)
    
    SandboxManus->>SandboxManus: _initialized = True
    SandboxManus-->>Client: initialized instance
```

**Sources:** [app/agent/sandbox_agent.py:63-111]()

### Initialization Methods

#### `create()` Class Method

The `create()` factory method orchestrates initialization:

```python
@classmethod
async def create(cls, **kwargs) -> "SandboxManus":
    """Factory method to create and properly initialize a Manus instance."""
    instance = cls(**kwargs)
    await instance.initialize_mcp_servers()
    await instance.initialize_sandbox_tools()
    instance._initialized = True
    return instance
```

**Sources:** [app/agent/sandbox_agent.py:63-70]()

#### `initialize_sandbox_tools()`

Creates Daytona sandbox and initializes sandbox tools:

1. **Provision Sandbox**: Calls `create_sandbox()` with VNC password
2. **Retrieve URLs**: Gets preview links for VNC (port 6080) and website (port 8080)
3. **Store Links**: Saves URLs in `sandbox_link` dictionary keyed by sandbox ID
4. **Create Tools**: Instantiates `SandboxBrowserTool`, `SandboxFilesTool`, `SandboxShellTool`, `SandboxVisionTool`
5. **Register Tools**: Adds tools to `available_tools` collection

**Sources:** [app/agent/sandbox_agent.py:72-111]()

#### `initialize_mcp_servers()`

Connects to configured MCP servers:

1. **Load Configuration**: Reads MCP servers from `config.mcp_config.servers`
2. **Connect SSE Servers**: Connects to HTTP-based MCP servers via `connect_mcp_server(url, server_id)`
3. **Connect Stdio Servers**: Connects to process-based MCP servers via `connect_mcp_server(command, server_id, use_stdio=True)`
4. **Error Handling**: Logs connection failures without blocking initialization

**Sources:** [app/agent/sandbox_agent.py:113-136]()

### Cleanup and Resource Management

The `cleanup()` method ensures proper resource deallocation:

```python
async def cleanup(self):
    """Clean up Manus agent resources."""
    if self.browser_context_helper:
        await self.browser_context_helper.cleanup_browser()
    # Disconnect from all MCP servers only if we were initialized
    if self._initialized:
        await self.disconnect_mcp_server()
        await self.delete_sandbox(self.sandbox.id if self.sandbox else "unknown")
        self._initialized = False
```

Cleanup sequence:
1. **Browser Cleanup**: Closes browser contexts via `BrowserContextHelper`
2. **MCP Disconnection**: Disconnects from all MCP servers
3. **Sandbox Deletion**: Deletes the Daytona sandbox container
4. **State Reset**: Sets `_initialized` to False

**Sources:** [app/agent/sandbox_agent.py:188-196]()

## Daytona Sandbox Infrastructure

### Sandbox Configuration

Daytona sandboxes are provisioned with specific configuration parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `image` | `whitezxj/sandbox:0.1.0` | Docker image with desktop environment |
| `public` | `true` | Enable public access to preview links |
| `env_vars.CHROME_PERSISTENT_SESSION` | `"true"` | Maintain browser session state |
| `env_vars.RESOLUTION` | `"1024x768x24"` | Desktop resolution |
| `env_vars.VNC_PASSWORD` | User-defined | VNC authentication password |
| `env_vars.CHROME_DEBUGGING_PORT` | `"9222"` | Chrome DevTools Protocol port |
| `resources.cpu` | `2` | CPU cores allocated |
| `resources.memory` | `4` | Memory in GB |
| `resources.disk` | `5` | Disk space in GB |
| `auto_stop_interval` | `15` | Auto-stop after 15 minutes idle |
| `auto_archive_interval` | `1440` | Auto-archive after 24 hours |

**Sources:** [app/daytona/sandbox.py:102-148]()

### Sandbox Creation Flow

```mermaid
flowchart TD
    Start["create_sandbox(password)"]
    Config["Build CreateSandboxFromImageParams<br/>- Image: whitezxj/sandbox:0.1.0<br/>- Resources: 2 CPU, 4GB RAM<br/>- Env vars: VNC, Chrome config"]
    Create["daytona.create(params)"]
    Wait["Sandbox provisioning<br/>Container startup"]
    Session["Create supervisord session"]
    Execute["Execute supervisord command<br/>var_async=True"]
    Sleep["time.sleep(25)<br/>Wait for supervisord"]
    Return["Return Sandbox instance"]
    
    Start --> Config
    Config --> Create
    Create --> Wait
    Wait --> Session
    Session --> Execute
    Execute --> Sleep
    Sleep --> Return
    
    style Start fill:#e8f4f8
    style Return fill:#e8f4f8
```

**Sources:** [app/daytona/sandbox.py:102-148]()

### Supervisord Integration

Sandboxes use Supervisord to manage background services:

1. **Session Creation**: Creates a session named "supervisord-session"
2. **Command Execution**: Runs `/usr/bin/supervisord -n -c /etc/supervisor/conf.d/supervisord.conf`
3. **Async Execution**: Uses `var_async=True` for non-blocking execution
4. **Startup Wait**: 25-second delay ensures services are ready

This enables:
- **VNC Server**: Desktop environment access
- **noVNC**: Web-based VNC client
- **Web Server**: Hosting on port 8080
- **Automation API**: Desktop automation on port 8000

**Sources:** [app/daytona/sandbox.py:80-100]()

## SandboxToolsBase Framework

### Base Class Architecture

`SandboxToolsBase` provides the foundation for all sandbox tools:

```mermaid
classDiagram
    class BaseTool {
        +name: str
        +description: str
        +parameters: dict
        +execute() ToolResult*
    }
    
    class SandboxToolsBase {
        -_sandbox: Sandbox
        -_sandbox_id: str
        -_sandbox_pass: str
        -_urls_printed: ClassVar[bool]
        +workspace_path: str
        +_ensure_sandbox() Sandbox
        +sandbox: Sandbox
        +sandbox_id: str
        +clean_path(path) str
    }
    
    class SandboxBrowserTool {
        +name: "sb_browser_use"
        +execute() ToolResult
    }
    
    class SandboxFilesTool {
        +name: "sb_files"
        +execute() ToolResult
    }
    
    class SandboxShellTool {
        +name: "sb_shell"
        +execute() ToolResult
    }
    
    class SandboxVisionTool {
        +name: "sb_vision"
        +execute() ToolResult
    }
    
    BaseTool <|-- SandboxToolsBase
    SandboxToolsBase <|-- SandboxBrowserTool
    SandboxToolsBase <|-- SandboxFilesTool
    SandboxToolsBase <|-- SandboxShellTool
    SandboxToolsBase <|-- SandboxVisionTool
```

**Sources:** [app/daytona/tool_base.py:50-139]()

### Key Methods

#### `_ensure_sandbox()`

Lazy initialization pattern for sandbox access:

1. **First Access**: Creates new sandbox via `create_sandbox()`
2. **URL Logging**: Prints VNC and website URLs once (class-level flag)
3. **State Check**: Verifies sandbox is not ARCHIVED or STOPPED
4. **Auto-Start**: Starts sandbox if in stopped state
5. **Session Restart**: Re-initializes supervisord after restart

**Sources:** [app/daytona/tool_base.py:71-116]()

#### `clean_path()`

Normalizes file paths to workspace-relative paths:

```python
def clean_path(self, path: str) -> str:
    """Clean and normalize a path to be relative to /workspace."""
    cleaned_path = clean_path(path, self.workspace_path)
    logger.debug(f"Cleaned path: {path} -> {cleaned_path}")
    return cleaned_path
```

Ensures all file operations are scoped to `/workspace` directory within the sandbox.

**Sources:** [app/daytona/tool_base.py:134-138]()

## Sandbox Tools Overview

SandboxManus provides four core sandbox tools:

| Tool | Purpose | Key Actions |
|------|---------|-------------|
| `SandboxBrowserTool` | Browser automation in sandbox | Navigate, click, type, extract content |
| `SandboxFilesTool` | File system operations | Read, write, list, edit files |
| `SandboxShellTool` | Shell command execution | Run bash commands, manage processes |
| `SandboxVisionTool` | Vision-based automation | Screenshot analysis, visual tasks |

For detailed documentation on each tool's capabilities, see [Sandbox Tools](#3.8).

**Sources:** [app/agent/sandbox_agent.py:101-107]()

## MCP Integration

`SandboxManus` inherits MCP capabilities from the base Manus agent design:

### Connection Management

```mermaid
flowchart LR
    Config["config.mcp_config.servers"]
    Init["initialize_mcp_servers()"]
    SSE["SSE Connection<br/>HTTP-based"]
    Stdio["Stdio Connection<br/>Process-based"]
    Tools["MCPClientTool proxies"]
    Registry["available_tools"]
    
    Config --> Init
    Init --> SSE
    Init --> Stdio
    SSE --> Tools
    Stdio --> Tools
    Tools --> Registry
```

### Dynamic Tool Discovery

1. **Server Configuration**: Reads MCP server definitions from config
2. **Transport Selection**: Chooses SSE or stdio based on server type
3. **Tool List**: Queries `list_tools()` from each server
4. **Proxy Creation**: Creates `MCPClientTool` instances for each remote tool
5. **Name Prefixing**: Prefixes tools with `mcp_{server_id}_` to avoid conflicts
6. **Registration**: Adds tools to `available_tools` collection

**Sources:** [app/agent/sandbox_agent.py:113-175]()

### Server Lifecycle Methods

#### `connect_mcp_server()`

Connects to an MCP server and adds its tools:

```python
async def connect_mcp_server(
    self,
    server_url: str,
    server_id: str = "",
    use_stdio: bool = False,
    stdio_args: List[str] = None,
) -> None
```

Parameters:
- `server_url`: URL for SSE or command for stdio
- `server_id`: Unique identifier for the server
- `use_stdio`: Flag for stdio transport vs SSE
- `stdio_args`: Command-line arguments for stdio servers

**Sources:** [app/agent/sandbox_agent.py:137-158]()

#### `disconnect_mcp_server()`

Disconnects from MCP server and removes its tools:

1. **Disconnect**: Calls `mcp_clients.disconnect(server_id)`
2. **Update State**: Removes server from `connected_servers` dict
3. **Filter Tools**: Rebuilds `available_tools` excluding disconnected server's tools
4. **Re-register**: Adds remaining MCP tools back to collection

**Sources:** [app/agent/sandbox_agent.py:160-175]()

## Browser Context Awareness

`SandboxManus` overrides the `think()` method to inject browser context when the sandbox browser tool is in use:

```python
async def think(self) -> bool:
    """Process current state and decide next actions with appropriate context."""
    if not self._initialized:
        await self.initialize_mcp_servers()
        self._initialized = True

    original_prompt = self.next_step_prompt
    recent_messages = self.memory.messages[-3:] if self.memory.messages else []
    browser_in_use = any(
        tc.function.name == SandboxBrowserTool().name
        for msg in recent_messages
        if msg.tool_calls
        for tc in msg.tool_calls
    )

    if browser_in_use:
        self.next_step_prompt = (
            await self.browser_context_helper.format_next_step_prompt()
        )

    result = await super().think()

    # Restore original prompt
    self.next_step_prompt = original_prompt

    return result
```

This mechanism:
1. **Detects Usage**: Checks last 3 messages for `SandboxBrowserTool` calls
2. **Injects Context**: Adds browser state and screenshot to prompt
3. **Temporary Modification**: Restores original prompt after thinking
4. **Enhanced Awareness**: Provides LLM with visual context for next action

**Sources:** [app/agent/sandbox_agent.py:198-223]()

## Computer Use Automation

### ComputerUseTool Integration

The `ComputerUseTool` provides comprehensive desktop automation capabilities within sandboxes:

```mermaid
graph TB
    subgraph "ComputerUseTool"
        Tool["ComputerUseTool<br/>Desktop Automation"]
        Actions["Actions<br/>- Mouse: move, click, drag<br/>- Keyboard: type, press, hotkey<br/>- Screen: screenshot<br/>- Wait: delay execution"]
    end
    
    subgraph "Sandbox Environment"
        AutoAPI["Automation API<br/>Port 8000"]
        Desktop["Desktop Environment<br/>Xvfb + VNC"]
        PyAutoGUI["PyAutoGUI Backend<br/>Python automation"]
    end
    
    subgraph "Endpoints"
        MouseMove["/api/automation/mouse/move"]
        MouseClick["/api/automation/mouse/click"]
        MouseScroll["/api/automation/mouse/scroll"]
        MouseDrag["/api/automation/mouse/drag"]
        KeyboardWrite["/api/automation/keyboard/write"]
        KeyboardPress["/api/automation/keyboard/press"]
        KeyboardHotkey["/api/automation/keyboard/hotkey"]
        Screenshot["/api/automation/screenshot"]
    end
    
    Tool --> Actions
    Actions -->|"HTTP POST"| AutoAPI
    
    AutoAPI --> MouseMove
    AutoAPI --> MouseClick
    AutoAPI --> MouseScroll
    AutoAPI --> MouseDrag
    AutoAPI --> KeyboardWrite
    AutoAPI --> KeyboardPress
    AutoAPI --> KeyboardHotkey
    AutoAPI --> Screenshot
    
    MouseMove --> PyAutoGUI
    MouseClick --> PyAutoGUI
    MouseScroll --> PyAutoGUI
    MouseDrag --> PyAutoGUI
    KeyboardWrite --> PyAutoGUI
    KeyboardPress --> PyAutoGUI
    KeyboardHotkey --> PyAutoGUI
    Screenshot --> PyAutoGUI
    
    PyAutoGUI --> Desktop
```

**Sources:** [app/tool/computer_use_tool.py:102-471]()

### Action Categories

The tool supports the following action types:

| Category | Actions | Description |
|----------|---------|-------------|
| **Mouse** | `move_to`, `click`, `mouse_down`, `mouse_up`, `drag_to` | Mouse positioning and button control |
| **Scrolling** | `scroll` | Scroll with configurable amount (-10 to +10) |
| **Keyboard** | `typing`, `press`, `hotkey` | Text input and key combinations |
| **Screen** | `screenshot` | Capture base64-encoded screenshots |
| **Timing** | `wait` | Pause execution (0-10 seconds) |

**Sources:** [app/tool/computer_use_tool.py:107-178]()

### Mouse Control

Precise mouse control with state tracking:

```python
# State tracking
mouse_x: int = Field(default=0, exclude=True)
mouse_y: int = Field(default=0, exclude=True)
```

Mouse actions update internal state to maintain cursor position between calls. Coordinates are automatically rounded to integers.

**Sources:** [app/tool/computer_use_tool.py:180-182]()

### API Communication

The tool communicates with the sandbox automation API via HTTP:

```python
async def _api_request(
    self, method: str, endpoint: str, data: Optional[Dict] = None
) -> Dict:
    """Send request to automation service API."""
    try:
        session = await self._get_session()
        url = f"{self.api_base_url}/api{endpoint}"
        if method.upper() == "GET":
            async with session.get(url) as response:
                result = await response.json()
        else:  # POST
            async with session.post(url, json=data) as response:
                result = await response.json()
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}
```

The `api_base_url` is obtained from the sandbox's preview link on port 8000.

**Sources:** [app/tool/computer_use_tool.py:205-223]()

## Configuration

### Required Configuration

Daytona sandbox configuration in `config.toml`:

```toml
[daytona]
daytona_api_key = "your-api-key"
daytona_server_url = "https://app.daytona.io/api"
daytona_target = "us"  # or "eu"
sandbox_image_name = "whitezxj/sandbox:0.1.0"
VNC_password = "your-vnc-password"
```

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `daytona_api_key` | Daytona API authentication key | Required |
| `daytona_server_url` | Daytona API endpoint | `https://app.daytona.io/api` |
| `daytona_target` | Region: "us" or "eu" | `us` |
| `sandbox_image_name` | Docker image for sandboxes | `whitezxj/sandbox:0.1.0` |
| `VNC_password` | VNC authentication password | `123456` |

**Sources:** [app/daytona/README.md:14-32](), [app/daytona/sandbox.py:17-24]()

## Access Methods

### VNC Access

Visual desktop access via VNC protocol:

- **Port**: 6080 (noVNC web client)
- **URL Format**: `https://6080-sandbox-{id}.{region}.daytona.work`
- **Purpose**: Visual observation of browser automation and desktop tasks
- **Authentication**: Requires VNC password from configuration

### Web Service Access

HTTP access to web services running in sandbox:

- **Port**: 8080 (default web server)
- **URL Format**: `https://8080-sandbox-{id}.{region}.daytona.work`
- **Purpose**: View web content created by agent (HTML, charts, etc.)
- **Use Case**: Result visualization, output inspection

### Automation API Access

Internal API for desktop automation:

- **Port**: 8000 (automation service)
- **URL Format**: `https://8000-sandbox-{id}.{region}.daytona.work`
- **Purpose**: `ComputerUseTool` communication
- **Access**: Internal to tools, not user-facing

**Sources:** [app/agent/sandbox_agent.py:83-99](), [app/daytona/tool_base.py:79-95]()

## Execution Flow

### Complete Agent Execution

```mermaid
sequenceDiagram
    participant User
    participant SandboxManus
    participant Daytona
    participant Sandbox
    participant Tools
    participant LLM
    
    User->>SandboxManus: create()
    SandboxManus->>Daytona: create_sandbox()
    Daytona->>Sandbox: Provision container
    Sandbox-->>SandboxManus: URLs (VNC, Web)
    SandboxManus->>Tools: Initialize sandbox tools
    SandboxManus-->>User: Agent ready
    
    User->>SandboxManus: run(task)
    
    loop Agent Loop
        SandboxManus->>SandboxManus: think()
        
        opt Browser in use
            SandboxManus->>Tools: Get browser screenshot
            Tools->>Sandbox: Capture screen
            Sandbox-->>Tools: Screenshot
            Tools-->>SandboxManus: Browser context
        end
        
        SandboxManus->>LLM: ask_tool(messages, tools)
        LLM-->>SandboxManus: tool_calls
        
        SandboxManus->>SandboxManus: act()
        
        loop For each tool_call
            SandboxManus->>Tools: execute(tool_name, args)
            
            alt Sandbox Tool
                Tools->>Sandbox: Perform action
                Sandbox-->>Tools: Result
            else MCP Tool
                Tools->>External: RPC call
                External-->>Tools: Result
            end
            
            Tools-->>SandboxManus: ToolResult
        end
        
        opt Terminate called
            SandboxManus->>SandboxManus: state = FINISHED
        end
    end
    
    SandboxManus->>SandboxManus: cleanup()
    SandboxManus->>Tools: Cleanup browser
    SandboxManus->>Daytona: delete_sandbox(id)
    Daytona->>Sandbox: Delete container
    SandboxManus-->>User: Results
```

**Sources:** [app/agent/sandbox_agent.py:63-223]()

## Use Cases

### Typical Scenarios

1. **Web Research with Persistence**
   - Agent browses websites in sandbox browser
   - Saves research results to sandbox filesystem
   - Generates HTML reports accessible via web URL

2. **Development Environment Testing**
   - Agent runs shell commands to install dependencies
   - Executes code in isolated environment
   - Tests web applications via sandbox browser

3. **Automated Form Filling**
   - Agent uses computer use tool for precise mouse/keyboard control
   - Visual feedback via VNC for monitoring
   - Screenshot capture for verification

4. **Data Processing Pipelines**
   - Agent downloads data via browser or curl
   - Processes files with Python in sandbox
   - Hosts results on web server for user access

**Sources:** [app/daytona/README.md:49-54]()

## Error Handling

### Sandbox State Management

The agent handles various sandbox states:

```python
if (
    self._sandbox.state == SandboxState.ARCHIVED
    or self._sandbox.state == SandboxState.STOPPED
):
    logger.info(f"Sandbox is in {self._sandbox.state} state. Starting...")
    try:
        daytona.start(sandbox)
        # Refresh sandbox state after starting
        start_supervisord_session(sandbox)
    except Exception as e:
        logger.error(f"Error starting sandbox: {e}")
        raise e
```

States handled:
- **RUNNING**: Normal operation
- **STOPPED**: Auto-restart with supervisord reinitialization
- **ARCHIVED**: Restore and start with full initialization
- **ERROR**: Logged and raised as exception

**Sources:** [app/daytona/tool_base.py:100-115](), [app/daytona/sandbox.py:54-70]()

### Connection Failures

MCP server connection failures are logged but don't block initialization:

```python
try:
    if server_config.type == "sse":
        if server_config.url:
            await self.connect_mcp_server(server_config.url, server_id)
            logger.info(f"Connected to MCP server {server_id} at {server_config.url}")
except Exception as e:
    logger.error(f"Failed to connect to MCP server {server_id}: {e}")
```

This allows the agent to function with partial MCP connectivity.

**Sources:** [app/agent/sandbox_agent.py:116-135]()

## Resource Management

### Auto-Stop and Auto-Archive

Sandboxes are configured with automatic resource management:

```python
auto_stop_interval=15,       # Stop after 15 minutes idle
auto_archive_interval=24 * 60,  # Archive after 24 hours
```

This prevents resource waste while maintaining long-term sandbox availability.

**Sources:** [app/daytona/sandbox.py:135-136]()

### Cleanup Sequence

Proper cleanup on agent termination:

1. **Browser Cleanup**: Close browser contexts and sessions
2. **MCP Disconnection**: Close all MCP server connections
3. **Sandbox Deletion**: Remove sandbox container via Daytona API
4. **State Reset**: Mark agent as uninitialized

The cleanup is guarded by `_initialized` flag to prevent double-cleanup.

**Sources:** [app/agent/sandbox_agent.py:188-196]()

## Comparison with Standard Manus

| Feature | Manus | SandboxManus |
|---------|-------|--------------|
| **Execution Environment** | Local system | Isolated container |
| **Browser Automation** | Local Playwright | Sandbox browser with VNC |
| **File Operations** | Local filesystem | Sandbox `/workspace` |
| **Shell Commands** | Local shell | Sandbox shell |
| **Visual Access** | Screenshot only | Full VNC desktop |
| **Resource Isolation** | None | Complete container isolation |
| **MCP Support** | Yes | Yes |
| **Use Case** | Trusted tasks | Untrusted/exploratory tasks |

**Sources:** [app/agent/sandbox_agent.py:21-25](), [app/agent/manus.py]() (referenced in diagrams)

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/base.py](app/agent/base.py)
- [app/bedrock.py](app/bedrock.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/base.py](app/tool/base.py)

</details>



This document covers the LLM integration layer that provides unified access to multiple AI providers with token management, multimodal support, and tool calling capabilities. For specific LLM provider configuration details, see [LLM Configuration](#5.2). For agent-level LLM usage patterns, see [Agent Architecture](#2).

## Architecture Overview

The LLM integration system provides a unified abstraction layer over multiple AI providers, handling message formatting, token counting, error handling, and retry logic automatically.

### LLM Integration Architecture

```mermaid
graph TB
    subgraph "Agent Layer"
        BaseAgent["BaseAgent"]
        ToolCallAgent["ToolCallAgent"]
        ManusAgent["Manus"]
    end
    
    subgraph "LLM Abstraction Layer"
        LLMClass["LLM Class<br/>(Singleton)"]
        TokenCounter["TokenCounter"]
        MessageFormatter["format_messages()"]
    end
    
    subgraph "Provider Clients"
        OpenAIClient["AsyncOpenAI"]
        AzureClient["AsyncAzureOpenAI"]
        BedrockClient["BedrockClient"]
    end
    
    subgraph "API Methods"
        AskMethod["ask()"]
        AskTool["ask_tool()"]
        AskImages["ask_with_images()"]
    end
    
    subgraph "External APIs"
        OpenAIAPI["OpenAI API"]
        AzureAPI["Azure OpenAI"]
        BedrockAPI["AWS Bedrock"]
    end
    
    BaseAgent --> LLMClass
    ToolCallAgent --> LLMClass
    ManusAgent --> LLMClass
    
    LLMClass --> TokenCounter
    LLMClass --> MessageFormatter
    LLMClass --> AskMethod
    LLMClass --> AskTool
    LLMClass --> AskImages
    
    AskMethod --> OpenAIClient
    AskTool --> OpenAIClient
    AskImages --> OpenAIClient
    
    AskMethod --> AzureClient
    AskTool --> AzureClient
    AskImages --> AzureClient
    
    AskMethod --> BedrockClient
    AskTool --> BedrockClient
    AskImages --> BedrockClient
    
    OpenAIClient --> OpenAIAPI
    AzureClient --> AzureAPI
    BedrockClient --> BedrockAPI
```

Sources: [app/llm.py:174-227](), [app/agent/base.py:32-33](), [app/bedrock.py:37-47]()

## Core LLM Class

The `LLM` class implements a singleton pattern to manage LLM instances and provides three main interaction methods: `ask()`, `ask_tool()`, and `ask_with_images()`.

### LLM Class Initialization

```mermaid
graph TB
    LLMNew["LLM.__new__()"]
    InstanceCheck["Check _instances cache"]
    CreateInstance["Create new instance"]
    LLMInit["LLM.__init__()"]
    ConfigLoad["Load LLMSettings"]
    ClientInit["Initialize Provider Client"]
    TokenizerInit["Initialize Tokenizer"] 
    CounterInit["Initialize TokenCounter"]
    
    LLMNew --> InstanceCheck
    InstanceCheck --> |"Not cached"| CreateInstance
    InstanceCheck --> |"Cached"| ReturnCached["Return cached instance"]
    CreateInstance --> LLMInit
    LLMInit --> ConfigLoad
    ConfigLoad --> ClientInit
    ClientInit --> TokenizerInit
    TokenizerInit --> CounterInit
    
    subgraph "Provider Selection"
        AzureCheck["api_type == 'azure'"]
        AWSCheck["api_type == 'aws'"]
        DefaultClient["AsyncOpenAI"]
    end
    
    ClientInit --> AzureCheck
    AzureCheck --> |"Yes"| AsyncAzureOpenAI
    AzureCheck --> |"No"| AWSCheck
    AWSCheck --> |"Yes"| BedrockClient
    AWSCheck --> |"No"| DefaultClient
```

Sources: [app/llm.py:177-227]()

The `LLM` class uses a singleton pattern where instances are cached by `config_name` in the `_instances` class variable, ensuring efficient resource usage across agents:

- **Singleton Implementation**: `__new__()` method checks cache before creating instances
- **Provider Support**: Automatically selects client based on `api_type` configuration  
- **Token Management**: Initializes tiktoken tokenizer with fallback to `cl100k_base`
- **Instance Caching**: Prevents duplicate initialization for the same configuration
- **Token Tracking**: Maintains `total_input_tokens` and `total_completion_tokens` counters

## Message Formatting System

The `format_messages()` method converts between OpenManus `Message` objects and provider-specific formats, handling multimodal content and base64 images.

### Message Processing Flow

```mermaid
graph TD
    InputMessages["List[Message | dict]"]
    FormatMessages["format_messages()"]
    MessageValidation["Validate Role"]
    ImageProcessing["Process base64_image"]
    ContentConversion["Convert Content Format"]
    OutputMessages["List[dict] (OpenAI Format)"]
    
    InputMessages --> FormatMessages
    FormatMessages --> MessageValidation
    MessageValidation --> ImageProcessing
    ImageProcessing --> ContentConversion
    ContentConversion --> OutputMessages
    
    subgraph "Image Handling"
        ImageSupport["supports_images?"]
        CreateMultimodal["Create Multimodal Content"]
        RemoveImage["Remove base64_image"]
    end
    
    ImageProcessing --> ImageSupport
    ImageSupport --> |"Yes"| CreateMultimodal
    ImageSupport --> |"No"| RemoveImage
```

Sources: [app/llm.py:266-352]()

The message formatter handles:
- **Role Validation**: Ensures roles match `ROLE_VALUES` from schema
- **Image Integration**: Converts base64 images to OpenAI multimodal format
- **Content Normalization**: Standardizes string and list content formats

## Token Management

The `TokenCounter` class provides accurate token counting for text and multimodal content, supporting OpenAI's token calculation methods.

### Token Counting Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `count_text()` | Text token counting | Uses tiktoken encoder |
| `count_image()` | Image token calculation | OpenAI vision model formulas |
| `count_message_tokens()` | Full message counting | Combines text + image + format tokens |
| `count_tool_calls()` | Tool call tokens | Function name + arguments |

### Image Token Calculation

```mermaid
graph TD
    ImageInput["Image Input"]
    DetailCheck["Check detail level"]
    LowDetail["detail == 'low'"]
    HighDetail["detail == 'high/medium'"]
    
    ImageInput --> DetailCheck
    DetailCheck --> LowDetail
    DetailCheck --> HighDetail
    
    LowDetail --> FixedTokens["85 tokens"]
    
    HighDetail --> ScaleToMax["Scale to 2048x2048"]
    ScaleToMax --> ScaleShort["Scale shortest side to 768px"]
    ScaleShort --> CountTiles["Count 512px tiles"]
    CountTiles --> CalcFinal["tiles * 170 + 85 tokens"]
```

Sources: [app/llm.py:45-171]()

Token limits are enforced through:
- **Input Tracking**: `total_input_tokens` accumulation
- **Limit Checking**: `check_token_limit()` validation
- **Exception Handling**: `TokenLimitExceeded` for limit violations

## Provider Integration

### Supported Providers

| Provider | Client Class | Configuration Key |
|----------|-------------|-------------------|
| OpenAI | `AsyncOpenAI` | `api_type: "openai"` |
| Azure OpenAI | `AsyncAzureOpenAI` | `api_type: "azure"` |
| AWS Bedrock | `BedrockClient` | `api_type: "aws"` |

### AWS Bedrock Integration

The `BedrockClient` provides OpenAI-compatible interface for AWS Bedrock models through format conversion.

```mermaid
graph LR
    OpenAIFormat["OpenAI Format"]
    BedrockConvert["Format Conversion"]
    BedrockAPI["Bedrock API"]
    ResponseConvert["Response Conversion"]
    OpenAIResponse["OpenAI Response"]
    
    OpenAIFormat --> BedrockConvert
    BedrockConvert --> BedrockAPI
    BedrockAPI --> ResponseConvert
    ResponseConvert --> OpenAIResponse
    
    subgraph "Conversion Methods"
        MsgConvert["_convert_openai_messages_to_bedrock_format()"]
        ToolConvert["_convert_openai_tools_to_bedrock_format()"]
        RespConvert["_convert_bedrock_response_to_openai_format()"]
    end
```

Sources: [app/bedrock.py:86-194]()

## Tool Calling Integration

The `ask_tool()` method enables function calling with automatic tool description formatting and response parsing.

### Tool Call Flow

```mermaid
sequenceDiagram
    participant Agent
    participant LLM as "LLM.ask_tool()"
    participant TokenCounter
    participant Provider as "Provider API"
    
    Agent->>LLM: "ask_tool(messages, tools, tool_choice)"
    LLM->>LLM: "format_messages(messages, supports_images)"
    LLM->>TokenCounter: "count_message_tokens() + tool tokens"
    LLM->>LLM: "check_token_limit()"
    LLM->>LLM: "Validate tool_choice in TOOL_CHOICE_VALUES"
    LLM->>LLM: "Set params based on REASONING_MODELS"
    LLM->>Provider: "chat.completions.create(tools=tools)"
    Provider->>LLM: "ChatCompletionMessage"
    LLM->>LLM: "update_token_count()"
    LLM->>Agent: "Return message with tool_calls"
```

Sources: [app/llm.py:644-766]()

Key features:
- **Tool Validation**: Ensures tools have required `type` field
- **Token Accounting**: Includes tool descriptions in token count  
- **Choice Validation**: Validates `tool_choice` against `TOOL_CHOICE_VALUES`
- **Reasoning Model Support**: Uses `max_completion_tokens` for models in `REASONING_MODELS` 
- **Image Support**: Handles multimodal content when `supports_images` is enabled
- **Non-streaming**: Always uses `stream=False` for tool requests

## Multimodal Support

Models supporting vision capabilities are defined in `MULTIMODAL_MODELS` constant and enable image processing through `ask_with_images()`.

### Model Constants

The LLM integration defines two important model categories:

```python
REASONING_MODELS = ["o1", "o3-mini"]
MULTIMODAL_MODELS = [
    "gpt-4-vision-preview",
    "gpt-4o", 
    "gpt-4o-mini",
    "claude-3-opus-20240229",
    "claude-3-sonnet-20240229", 
    "claude-3-haiku-20240307"
]
```

**Reasoning Models**: Use `max_completion_tokens` instead of `max_tokens` and don't support temperature settings due to their internal reasoning process.

**Multimodal Models**: Support vision capabilities through `ask_with_images()` method and automatic base64 image processing.

Sources: [app/llm.py:34-42]()

### Image Processing Pipeline

```mermaid
graph TD
    ImageInput["Image URLs/Data"]
    ModelCheck["Check MULTIMODAL_MODELS"]
    FormatContent["Format Multimodal Content"]
    AttachImages["Attach to User Message"]
    
    ImageInput --> ModelCheck
    ModelCheck --> FormatContent
    FormatContent --> AttachImages
    
    subgraph "Content Formats"
        TextOnly["Text string"]
        TextObject["{type: 'text', text: '...'}"]
        ImageObject["{type: 'image_url', image_url: {...}}"]
    end
    
    FormatContent --> TextObject
    FormatContent --> ImageObject
```

Sources: [app/llm.py:488-617]()

## Error Handling and Retry Logic

All LLM methods implement comprehensive error handling with exponential backoff retry strategies.

### Retry Configuration

```python
@retry(
    wait=wait_random_exponential(min=1, max=60),
    stop=stop_after_attempt(6), 
    retry=retry_if_exception_type((OpenAIError, Exception, ValueError))
)
```

### Exception Hierarchy

| Exception Type | Retry Behavior | Usage |
|---------------|----------------|--------|
| `TokenLimitExceeded` | No retry | Token limit violations |
| `AuthenticationError` | Retry | Invalid API keys |
| `RateLimitError` | Retry | Rate limiting |
| `APIError` | Retry | General API errors |
| `ValueError` | Retry | Request validation errors |

Sources: [app/llm.py:354-479](), [app/exceptions.py]()

The error handling ensures robust operation across different providers while providing clear feedback for unrecoverable errors like token limit violations.

---

# Page: LLM Abstraction Layer

# LLM Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/base.py](app/agent/base.py)
- [app/bedrock.py](app/bedrock.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/base.py](app/tool/base.py)

</details>



## Purpose and Scope

The LLM Abstraction Layer provides a unified interface for interacting with multiple Large Language Model providers (OpenAI, Azure OpenAI, AWS Bedrock, Ollama) within the OpenManus framework. This layer handles message formatting, token counting, retry logic, and multi-modal input support while presenting a consistent API to agents regardless of the underlying provider.

This document covers the `LLM` class, `TokenCounter` implementation, message formatting, and provider-specific adapters. For configuration of LLM providers, see [LLM Configuration](#5.2). For how agents use the LLM layer, see [BaseAgent and ToolCallAgent](#2.1).

**Sources:** [app/llm.py:1-767]()

---

## Architecture Overview

The LLM abstraction layer consists of three main components: the `LLM` class that provides the unified interface, the `TokenCounter` for token accounting, and provider-specific clients that handle protocol translation.

```mermaid
graph TB
    subgraph "Agent Layer"
        BaseAgent["BaseAgent<br/>[app/agent/base.py]"]
        ToolCallAgent["ToolCallAgent"]
    end
    
    subgraph "LLM Abstraction Layer [app/llm.py]"
        LLMClass["LLM class<br/>lines 174-767"]
        TokenCounter["TokenCounter class<br/>lines 45-172"]
        
        subgraph "Core Methods"
            AskMethod["ask()<br/>lines 361-479<br/>Basic text completion"]
            AskToolMethod["ask_tool()<br/>lines 644-766<br/>Tool/function calling"]
            AskImagesMethod["ask_with_images()<br/>lines 488-635<br/>Multi-modal input"]
        end
        
        FormatMessages["format_messages()<br/>lines 266-352<br/>Message normalization"]
        RetryDecorator["@retry decorator<br/>lines 354-359<br/>Exponential backoff"]
    end
    
    subgraph "Provider Clients"
        AsyncOpenAI["AsyncOpenAI<br/>lines 225"]
        AsyncAzureOpenAI["AsyncAzureOpenAI<br/>lines 217-221"]
        BedrockClient["BedrockClient<br/>[app/bedrock.py:38-46]"]
    end
    
    subgraph "External Providers"
        OpenAIAPI["OpenAI API"]
        AzureAPI["Azure OpenAI API"]
        BedrockAPI["AWS Bedrock"]
        OllamaAPI["Ollama"]
    end
    
    BaseAgent --> LLMClass
    ToolCallAgent --> LLMClass
    
    LLMClass --> TokenCounter
    LLMClass --> FormatMessages
    LLMClass --> AskMethod
    LLMClass --> AskToolMethod
    LLMClass --> AskImagesMethod
    
    AskMethod --> RetryDecorator
    AskToolMethod --> RetryDecorator
    AskImagesMethod --> RetryDecorator
    
    LLMClass --> AsyncOpenAI
    LLMClass --> AsyncAzureOpenAI
    LLMClass --> BedrockClient
    
    AsyncOpenAI --> OpenAIAPI
    AsyncOpenAI --> OllamaAPI
    AsyncAzureOpenAI --> AzureAPI
    BedrockClient --> BedrockAPI
```

**Sources:** [app/llm.py:174-227](), [app/bedrock.py:38-46]()

---

## LLM Class

### Singleton Pattern and Initialization

The `LLM` class implements a singleton pattern with per-configuration instances. Each configuration name (e.g., "default", "vision", "cheap") maintains its own instance with separate token counters.

```mermaid
classDiagram
    class LLM {
        +Dict~str,LLM~ _instances
        +str model
        +int max_tokens
        +float temperature
        +str api_type
        +int total_input_tokens
        +int total_completion_tokens
        +int max_input_tokens
        +tokenizer
        +client
        +TokenCounter token_counter
        
        +__new__(config_name, llm_config)
        +__init__(config_name, llm_config)
        +count_tokens(text) int
        +count_message_tokens(messages) int
        +update_token_count(input_tokens, completion_tokens)
        +check_token_limit(input_tokens) bool
        +format_messages(messages, supports_images) List
        +ask(messages, system_msgs, stream, temperature) str
        +ask_with_images(messages, images, system_msgs) str
        +ask_tool(messages, system_msgs, tools, tool_choice) ChatCompletionMessage
    }
    
    class TokenCounter {
        +tokenizer
        +count_text(text) int
        +count_image(image_item) int
        +count_content(content) int
        +count_tool_calls(tool_calls) int
        +count_message_tokens(messages) int
    }
    
    LLM --> TokenCounter
```

The `__new__` method at [app/llm.py:177-184]() ensures only one instance exists per configuration name, storing instances in the class-level `_instances` dictionary. The initialization at [app/llm.py:186-227]() loads configuration, initializes the appropriate client based on `api_type`, and sets up the tokenizer.

| Provider | `api_type` | Client Class | Lines |
|----------|------------|--------------|-------|
| OpenAI | "openai" (default) | `AsyncOpenAI` | 225 |
| Azure OpenAI | "azure" | `AsyncAzureOpenAI` | 217-221 |
| AWS Bedrock | "aws" | `BedrockClient` | 222-223 |
| Ollama | (uses base_url) | `AsyncOpenAI` | 225 |

**Sources:** [app/llm.py:174-227]()

---

## TokenCounter Class

The `TokenCounter` class provides accurate token counting for all content types, including text, images, and tool calls. It uses tiktoken for text tokenization and implements OpenAI's image token calculation algorithm.

### Token Calculation Methods

```mermaid
graph LR
    subgraph "TokenCounter Methods"
        CountText["count_text()<br/>lines 60-62<br/>Uses tiktoken encoding"]
        CountImage["count_image()<br/>lines 64-93<br/>Detail-aware calculation"]
        CountContent["count_content()<br/>lines 118-135<br/>Handles mixed content"]
        CountToolCalls["count_tool_calls()<br/>lines 137-145<br/>Function name + args"]
        CountMessages["count_message_tokens()<br/>lines 147-171<br/>Complete message list"]
    end
    
    CountMessages --> CountText
    CountMessages --> CountContent
    CountMessages --> CountToolCalls
    CountContent --> CountText
    CountContent --> CountImage
```

### Image Token Calculation

The image token calculation at [app/llm.py:64-116]() follows OpenAI's pricing model:

1. **Low detail** (`detail="low"`): Fixed 85 tokens
2. **High/Medium detail**: Multi-step calculation
   - Scale to fit 2048×2048 square
   - Scale shortest side to 768px
   - Count 512×512 tiles (170 tokens each)
   - Add base 85 tokens

```python
# Example: 1024x768 image with high detail
# Step 1: No scaling needed (fits in 2048x2048)
# Step 2: Shortest side = 768, already at target
# Step 3: tiles_x = ceil(1024/512) = 2, tiles_y = ceil(768/512) = 2
# Total tiles = 4
# Tokens = (4 * 170) + 85 = 765 tokens
```

**Constants:**

| Constant | Value | Purpose |
|----------|-------|---------|
| `BASE_MESSAGE_TOKENS` | 4 | Base tokens per message |
| `FORMAT_TOKENS` | 2 | Message list formatting overhead |
| `LOW_DETAIL_IMAGE_TOKENS` | 85 | Low detail image cost |
| `HIGH_DETAIL_TILE_TOKENS` | 170 | Per-tile cost for high detail |
| `MAX_SIZE` | 2048 | Maximum image dimension |
| `HIGH_DETAIL_TARGET_SHORT_SIDE` | 768 | Target short side for scaling |
| `TILE_SIZE` | 512 | Tile size for high detail |

**Sources:** [app/llm.py:45-172]()

---

## Message Formatting

The `format_messages()` static method at [app/llm.py:266-352]() normalizes messages from various formats into the OpenAI message format required by all providers.

### Format Conversion Pipeline

```mermaid
sequenceDiagram
    participant Input as "Input Messages"
    participant Formatter as "format_messages()"
    participant ImageHandler as "Image Handler"
    participant Validator as "Validator"
    participant Output as "OpenAI Format"
    
    Input->>Formatter: List[Union[dict, Message]]
    
    loop For each message
        Formatter->>Formatter: Convert Message to dict
        
        alt Has base64_image and supports_images=True
            Formatter->>ImageHandler: Process base64_image
            ImageHandler->>ImageHandler: Convert content to list
            ImageHandler->>ImageHandler: Add image_url item
            ImageHandler->>Formatter: Multimodal content
        else Has base64_image and supports_images=False
            Formatter->>Formatter: Remove base64_image field
        end
        
        Formatter->>Validator: Check role validity
        Validator->>Formatter: Validated message
    end
    
    Formatter->>Output: List[dict] in OpenAI format
```

### Supported Input Formats

The formatter handles three input types:

1. **`Message` objects** (from [app/schema.py:54-156]()): Converted via `to_dict()`
2. **Dictionary messages**: Validated for required `role` field
3. **Mixed lists**: Can contain both types

### Image Handling

When `supports_images=True` (checked against `MULTIMODAL_MODELS` list at [app/llm.py:35-42]()), the formatter converts `base64_image` fields into OpenAI's multimodal content format:

```python
# Input message with base64_image
{
    "role": "user",
    "content": "What's in this image?",
    "base64_image": "iVBORw0KG..."
}

# Formatted output
{
    "role": "user",
    "content": [
        {"type": "text", "text": "What's in this image?"},
        {
            "type": "image_url",
            "image_url": {"url": "data:image/jpeg;base64,iVBORw0KG..."}
        }
    ]
}
```

**Sources:** [app/llm.py:266-352](), [app/schema.py:54-156]()

---

## Core Methods

### ask() Method

The `ask()` method at [app/llm.py:361-479]() provides basic text completion with streaming support.

**Method Signature:**
```python
async def ask(
    self,
    messages: List[Union[dict, Message]],
    system_msgs: Optional[List[Union[dict, Message]]] = None,
    stream: bool = True,
    temperature: Optional[float] = None,
) -> str
```

**Execution Flow:**

```mermaid
flowchart TD
    Start["ask() invoked"]
    CheckImages["Check if model in MULTIMODAL_MODELS<br/>line 388"]
    FormatMsgs["format_messages()<br/>lines 390-395"]
    CountTokens["count_message_tokens()<br/>line 398"]
    CheckLimit["check_token_limit()<br/>line 401"]
    
    RaiseLimit["Raise TokenLimitExceeded<br/>line 404"]
    SetParams["Set API parameters<br/>lines 406-417"]
    
    StreamCheck{"stream?"}
    
    NonStream["Non-streaming request<br/>lines 421-433"]
    UpdateNonStream["Update token count<br/>lines 429-431"]
    
    PreStream["Update estimated tokens<br/>line 436"]
    StreamReq["Streaming request<br/>line 438"]
    CollectChunks["Collect and print chunks<br/>lines 440-448"]
    EstimateComp["Estimate completion tokens<br/>lines 454-458"]
    
    Return["Return response"]
    
    Start --> CheckImages
    CheckImages --> FormatMsgs
    FormatMsgs --> CountTokens
    CountTokens --> CheckLimit
    
    CheckLimit -->|Limit exceeded| RaiseLimit
    CheckLimit -->|OK| SetParams
    
    SetParams --> StreamCheck
    
    StreamCheck -->|False| NonStream
    NonStream --> UpdateNonStream
    UpdateNonStream --> Return
    
    StreamCheck -->|True| PreStream
    PreStream --> StreamReq
    StreamReq --> CollectChunks
    CollectChunks --> EstimateComp
    EstimateComp --> Return
```

**Key Features:**
- **Streaming**: Prints chunks in real-time, estimates completion tokens afterward
- **Token tracking**: Updates `total_input_tokens` and `total_completion_tokens`
- **Model-specific parameters**: Uses `max_completion_tokens` for reasoning models (`o1`, `o3-mini`) at lines 411-417
- **Retry logic**: Decorated with `@retry` at lines 354-359 for automatic retry on transient errors

**Sources:** [app/llm.py:354-479]()

---

### ask_tool() Method

The `ask_tool()` method at [app/llm.py:644-766]() enables function/tool calling capabilities.

**Method Signature:**
```python
async def ask_tool(
    self,
    messages: List[Union[dict, Message]],
    system_msgs: Optional[List[Union[dict, Message]]] = None,
    timeout: int = 300,
    tools: Optional[List[dict]] = None,
    tool_choice: TOOL_CHOICE_TYPE = ToolChoice.AUTO,
    temperature: Optional[float] = None,
    **kwargs,
) -> ChatCompletionMessage | None
```

**Tool Choice Options** (from [app/schema.py:20-29]()):

| Value | Behavior |
|-------|----------|
| `ToolChoice.AUTO` | LLM decides whether to call tools |
| `ToolChoice.REQUIRED` | LLM must call at least one tool |
| `ToolChoice.NONE` | LLM cannot call tools |

**Token Accounting:**
The method includes tool schema tokens in the input count at [app/llm.py:694-699]():

```python
tools_tokens = 0
if tools:
    for tool in tools:
        tools_tokens += self.count_tokens(str(tool))
input_tokens += tools_tokens
```

**Response Structure:**
Returns `ChatCompletionMessage` containing:
- `content`: Optional text response
- `tool_calls`: List of tool invocations with `id`, `function.name`, and `function.arguments`

**Sources:** [app/llm.py:644-766](), [app/schema.py:20-29]()

---

### ask_with_images() Method

The `ask_with_images()` method at [app/llm.py:488-635]() provides multi-modal input support for vision-capable models.

**Method Signature:**
```python
async def ask_with_images(
    self,
    messages: List[Union[dict, Message]],
    images: List[Union[str, dict]],
    system_msgs: Optional[List[Union[dict, Message]]] = None,
    stream: bool = False,
    temperature: Optional[float] = None,
) -> str
```

**Image Format Support:**

The method accepts images in three formats at [app/llm.py:546-556]():

1. **String URL**: `"https://example.com/image.jpg"`
2. **Dict with url**: `{"url": "https://example.com/image.jpg"}`
3. **Dict with image_url**: `{"image_url": {"url": "..."}}`

**Validation:**
- Checks model supports images at [app/llm.py:518-521]()
- Ensures last message is from user at [app/llm.py:527-530]()
- Raises `ValueError` for unsupported models or formats

**Image Attachment:**
Images are appended to the last user message's content at [app/llm.py:532-559]():

```python
# Original message
{"role": "user", "content": "Describe this image"}

# After image attachment
{
    "role": "user",
    "content": [
        {"type": "text", "text": "Describe this image"},
        {"type": "image_url", "image_url": {"url": "..."}}
    ]
}
```

**Sources:** [app/llm.py:488-635]()

---

## Token Management

The LLM class provides comprehensive token tracking and limit enforcement to prevent exceeding provider limits or budget constraints.

### Token Tracking

```mermaid
graph TB
    subgraph "Token Counters"
        TotalInput["total_input_tokens<br/>Cumulative input"]
        TotalCompletion["total_completion_tokens<br/>Cumulative output"]
        MaxInput["max_input_tokens<br/>Optional limit from config"]
    end
    
    subgraph "Tracking Methods"
        UpdateCount["update_token_count()<br/>lines 238-247<br/>Log and accumulate"]
        CheckLimit["check_token_limit()<br/>lines 249-254<br/>Validate against max"]
        GetError["get_limit_error_message()<br/>lines 256-264<br/>Format error"]
    end
    
    subgraph "Integration Points"
        Ask["ask() method"]
        AskTool["ask_tool() method"]
        AskImages["ask_with_images() method"]
    end
    
    Ask --> UpdateCount
    AskTool --> UpdateCount
    AskImages --> UpdateCount
    
    Ask --> CheckLimit
    AskTool --> CheckLimit
    AskImages --> CheckLimit
    
    CheckLimit --> MaxInput
    UpdateCount --> TotalInput
    UpdateCount --> TotalCompletion
    
    CheckLimit -->|Exceeded| GetError
```

### Token Limit Enforcement

The `check_token_limit()` method at [app/llm.py:249-254]() prevents requests that would exceed the configured `max_input_tokens`:

```python
def check_token_limit(self, input_tokens: int) -> bool:
    if self.max_input_tokens is not None:
        return (self.total_input_tokens + input_tokens) <= self.max_input_tokens
    return True
```

When limits are exceeded, a `TokenLimitExceeded` exception is raised at lines 404, 573, and 705 in the respective methods. This exception is **not retried** by the `@retry` decorator, ensuring immediate failure rather than wasting retry attempts.

### Token Logging

The `update_token_count()` method at [app/llm.py:238-247]() logs detailed token usage:

```
Token usage: Input=1234, Completion=567, 
Cumulative Input=5000, Cumulative Completion=2000, 
Total=1801, Cumulative Total=7000
```

**Sources:** [app/llm.py:238-264](), [app/exceptions.py]()

---

## Provider Implementations

### OpenAI and Azure OpenAI

Both OpenAI and Azure OpenAI use the same API format. The LLM class instantiates the appropriate client at [app/llm.py:216-225]():

```python
if self.api_type == "azure":
    self.client = AsyncAzureOpenAI(
        base_url=self.base_url,
        api_key=self.api_key,
        api_version=self.api_version,
    )
else:
    self.client = AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)
```

**Configuration differences:**
- **Azure**: Requires `api_version`, deployment-based `base_url`
- **OpenAI**: Only needs `api_key`, optional custom `base_url`
- **Ollama**: Uses `AsyncOpenAI` with local `base_url` (e.g., `http://localhost:11434/v1`)

**Sources:** [app/llm.py:216-225]()

---

### AWS Bedrock

The `BedrockClient` at [app/bedrock.py:38-334]() provides an adapter that converts between OpenAI format and AWS Bedrock's Converse API.

```mermaid
graph LR
    subgraph "LLM Layer"
        LLMClass["LLM class"]
    end
    
    subgraph "BedrockClient [app/bedrock.py]"
        BedrockClient["BedrockClient<br/>lines 38-46"]
        Chat["Chat<br/>lines 50-53"]
        ChatCompletions["ChatCompletions<br/>lines 56-334"]
        
        ConvertTools["_convert_openai_tools_to_bedrock_format()<br/>lines 60-84"]
        ConvertMessages["_convert_openai_messages_to_bedrock_format()<br/>lines 86-132"]
        ConvertResponse["_convert_bedrock_response_to_openai_format()<br/>lines 134-193"]
        
        InvokeBedrock["_invoke_bedrock()<br/>lines 195-218<br/>Non-streaming"]
        InvokeStream["_invoke_bedrock_stream()<br/>lines 220-298<br/>Streaming"]
    end
    
    subgraph "AWS"
        ConverseAPI["converse()<br/>Bedrock API"]
        ConverseStreamAPI["converse_stream()<br/>Bedrock API"]
    end
    
    LLMClass --> BedrockClient
    BedrockClient --> Chat
    Chat --> ChatCompletions
    
    ChatCompletions --> ConvertTools
    ChatCompletions --> ConvertMessages
    ChatCompletions --> InvokeBedrock
    ChatCompletions --> InvokeStream
    
    InvokeBedrock --> ConverseAPI
    InvokeStream --> ConverseStreamAPI
    
    ConverseAPI --> ConvertResponse
    ConverseStreamAPI --> ConvertResponse
    ConvertResponse --> LLMClass
```

### Format Conversion

**Tool Format:**
```python
# OpenAI format (input)
{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get weather info",
        "parameters": {
            "properties": {"location": {"type": "string"}},
            "required": ["location"]
        }
    }
}

# Bedrock format (output)
{
    "toolSpec": {
        "name": "get_weather",
        "description": "Get weather info",
        "inputSchema": {
            "json": {
                "type": "object",
                "properties": {"location": {"type": "string"}},
                "required": ["location"]
            }
        }
    }
}
```

**Message Role Mapping:**
- `system` → `system` (separate parameter)
- `user` → `user`
- `assistant` → `assistant`
- `tool` → `user` with `toolResult` content

**Tool Call ID Tracking:**
The module uses a global `CURRENT_TOOLUSE_ID` variable at [app/bedrock.py:13]() to correlate tool calls with tool results across message turns.

**Sources:** [app/bedrock.py:1-334]()

---

## Error Handling and Retry Logic

All three core methods (`ask`, `ask_tool`, `ask_with_images`) use the `@retry` decorator from the `tenacity` library at [app/llm.py:354-359]():

```python
@retry(
    wait=wait_random_exponential(min=1, max=60),
    stop=stop_after_attempt(6),
    retry=retry_if_exception_type(
        (OpenAIError, Exception, ValueError)
    ),
)
```

### Retry Strategy

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `wait` | Exponential (1-60s) | Randomized backoff to avoid thundering herd |
| `stop` | 6 attempts | Maximum retry count |
| `retry_if_exception_type` | OpenAIError, Exception, ValueError | Retry these exception types |

### Exception Types

The methods distinguish between retryable and non-retryable errors:

**Retryable** (logged and retried up to 6 times):
- `RateLimitError`: API rate limits exceeded
- `APIError`: Transient API errors
- `OpenAIError`: General API errors
- `ValueError`: Invalid responses (e.g., empty completions)

**Non-retryable** (raised immediately):
- `TokenLimitExceeded`: Budget/limit violations (custom exception)
- `AuthenticationError`: Invalid API keys (logged but re-raised)

### Error Logging

Each method includes comprehensive error logging at catch blocks:
- [app/llm.py:466-479]() for `ask()`
- [app/llm.py:621-635]() for `ask_with_images()`
- [app/llm.py:752-766]() for `ask_tool()`

Example log output:
```
ERROR: OpenAI API error
ERROR: Rate limit exceeded. Consider increasing retry attempts.
```

**Sources:** [app/llm.py:354-359](), [app/llm.py:462-479](), [app/llm.py:617-635](), [app/llm.py:748-766]()

---

## Integration with Agents

Agents interact with the LLM layer through the `BaseAgent` class at [app/agent/base.py:13-197]().

### Agent-LLM Connection

```mermaid
sequenceDiagram
    participant Agent as "BaseAgent"
    participant Memory as "Memory"
    participant LLM as "LLM"
    participant Provider as "Provider API"
    
    Note over Agent: Initialization
    Agent->>LLM: LLM(config_name=agent.name)
    LLM->>LLM: Create/retrieve singleton
    
    Note over Agent: During execution
    Agent->>Memory: add_message(user_msg)
    Agent->>Agent: step() - implemented by subclass
    
    Note over Agent: LLM call
    Agent->>Memory: Get messages
    Memory->>Agent: List[Message]
    Agent->>LLM: ask_tool(messages, tools)
    
    LLM->>LLM: format_messages()
    LLM->>LLM: count_message_tokens()
    LLM->>LLM: check_token_limit()
    LLM->>Provider: chat.completions.create()
    Provider->>LLM: ChatCompletionMessage
    
    LLM->>LLM: update_token_count()
    LLM->>Agent: ChatCompletionMessage
    
    Agent->>Memory: add_message(assistant_msg)
    Agent->>Memory: add_message(tool_result)
```

### Agent Initialization

The `BaseAgent` initializes its LLM instance at [app/agent/base.py:49-56]():

```python
@model_validator(mode="after")
def initialize_agent(self) -> "BaseAgent":
    if self.llm is None or not isinstance(self.llm, LLM):
        self.llm = LLM(config_name=self.name.lower())
    if not isinstance(self.memory, Memory):
        self.memory = Memory()
    return self
```

This creates a per-agent LLM instance with configuration matching the agent name (e.g., agent `"Manus"` uses `"manus"` config).

### Memory Integration

The `Memory` class from [app/schema.py:159-187]() stores conversation history as `Message` objects. Agents use `update_memory()` at [app/agent/base.py:84-114]() to add messages in the correct format:

```python
def update_memory(
    self,
    role: ROLE_TYPE,
    content: str,
    base64_image: Optional[str] = None,
    **kwargs,
) -> None:
    message_map = {
        "user": Message.user_message,
        "system": Message.system_message,
        "assistant": Message.assistant_message,
        "tool": lambda content, **kw: Message.tool_message(content, **kw),
    }
    # ...
    self.memory.add_message(message_map[role](content, **kwargs))
```

**Sources:** [app/agent/base.py:13-197](), [app/schema.py:54-187]()

---

## Special Model Handling

The LLM layer includes special handling for reasoning models and multimodal models.

### Reasoning Models

The `REASONING_MODELS` list at [app/llm.py:34]() identifies models with different parameter requirements:

```python
REASONING_MODELS = ["o1", "o3-mini"]
```

These models use `max_completion_tokens` instead of `max_tokens` at lines 412, 584, and 724:

```python
if self.model in REASONING_MODELS:
    params["max_completion_tokens"] = self.max_tokens
else:
    params["max_tokens"] = self.max_tokens
    params["temperature"] = temperature if temperature is not None else self.temperature
```

Reasoning models also **do not accept temperature parameters**.

### Multimodal Models

The `MULTIMODAL_MODELS` list at [app/llm.py:35-42]() defines models that support vision inputs:

```python
MULTIMODAL_MODELS = [
    "gpt-4-vision-preview",
    "gpt-4o",
    "gpt-4o-mini",
    "claude-3-opus-20240229",
    "claude-3-sonnet-20240229",
    "claude-3-haiku-20240307",
]
```

The `format_messages()` method checks model capabilities at line 388:

```python
supports_images = self.model in MULTIMODAL_MODELS
```

Messages with `base64_image` fields are only converted to multimodal format when `supports_images=True`. For non-vision models, the image field is silently dropped at lines 337-339.

**Sources:** [app/llm.py:34-42](), [app/llm.py:388](), [app/llm.py:305-339]()

---

## Summary

The LLM Abstraction Layer provides:

1. **Unified Interface**: Single API across OpenAI, Azure, Bedrock, and Ollama
2. **Token Management**: Accurate counting, tracking, and limit enforcement
3. **Message Formatting**: Automatic conversion between formats
4. **Multi-modal Support**: Vision models with base64 image handling
5. **Tool Calling**: Function/tool invocation with multiple choice strategies
6. **Error Resilience**: Exponential backoff retry with smart exception handling
7. **Streaming Support**: Real-time response streaming with token estimation
8. **Provider Adapters**: Format translation for Bedrock's different API

The abstraction enables agents to switch between providers by changing configuration without code modifications, while maintaining consistent behavior and comprehensive token accounting.

**Sources:** [app/llm.py:1-767](), [app/bedrock.py:1-334](), [app/schema.py:1-187](), [app/agent/base.py:1-197]()

---

# Page: Multi-Provider Support

# Multi-Provider Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/base.py](app/agent/base.py)
- [app/bedrock.py](app/bedrock.py)
- [app/config.py](app/config.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/base.py](app/tool/base.py)
- [config/config.example-daytona.toml](config/config.example-daytona.toml)
- [config/config.example-model-jiekouai.toml](config/config.example-model-jiekouai.toml)
- [config/config.example.toml](config/config.example.toml)

</details>



## Purpose and Scope

This document explains how OpenManus supports multiple LLM providers through a unified abstraction layer. It covers the configuration architecture, provider-specific adapters, client initialization, and format conversion mechanisms that enable seamless switching between OpenAI, Azure OpenAI, AWS Bedrock, Ollama, and other OpenAI-compatible providers.

For general LLM abstraction and message handling, see [LLM Abstraction Layer](#4.1). For token counting and management, see [Token Management](#4.3).

---

## Supported Providers

OpenManus supports the following LLM providers through a unified `LLM` class interface:

| Provider | API Type | Configuration Key | Client Implementation |
|----------|----------|-------------------|----------------------|
| OpenAI | `default` or omitted | `api_key`, `base_url` | `AsyncOpenAI` |
| Azure OpenAI | `azure` | `api_key`, `base_url`, `api_version` | `AsyncAzureOpenAI` |
| AWS Bedrock | `aws` | `api_key` (unused), uses AWS credentials | `BedrockClient` |
| Ollama | `ollama` | `api_key`, `base_url` | `AsyncOpenAI` (compatible) |
| Jiekou.AI | `jiekou` | `api_key`, `base_url` | `AsyncOpenAI` (compatible) |
| Other OpenAI-compatible | `default` or omitted | `api_key`, `base_url` | `AsyncOpenAI` |

The system distinguishes providers through the `api_type` configuration field, defaulting to OpenAI-compatible behavior when unspecified.

**Sources:** [app/llm.py:174-227](), [app/config.py:19-31](), [config/config.example.toml:1-40]()

---

## Configuration Architecture

### LLMSettings Model

The `LLMSettings` Pydantic model defines the configuration structure for all providers:

```python
class LLMSettings(BaseModel):
    model: str                        # Model identifier
    base_url: str                     # API endpoint
    api_key: str                      # Authentication key
    max_tokens: int = 4096            # Response token limit
    max_input_tokens: Optional[int]   # Cumulative input limit
    temperature: float = 1.0          # Sampling temperature
    api_type: str                     # Provider identifier
    api_version: str                  # Azure-specific version
```

**Sources:** [app/config.py:19-31]()

### Multi-Configuration Support

The configuration system supports multiple LLM configurations through a hierarchical structure. The `llm` configuration section contains a `default` configuration plus named overrides:

```mermaid
graph TD
    ConfigTOML["config.toml<br/>[llm] section"]
    
    BaseConfig["Base Configuration<br/>model, api_key, base_url, etc."]
    
    DefaultSettings["Default Settings<br/>llm['default']"]
    
    VisionOverride["Vision Override<br/>llm['vision']"]
    
    CustomOverride["Custom Override<br/>llm['custom_name']"]
    
    LLMInstance1["LLM('default')"]
    LLMInstance2["LLM('vision')"]
    LLMInstance3["LLM('custom_name')"]
    
    ConfigTOML --> BaseConfig
    BaseConfig --> DefaultSettings
    BaseConfig --> VisionOverride
    BaseConfig --> CustomOverride
    
    DefaultSettings --> LLMInstance1
    VisionOverride --> LLMInstance2
    CustomOverride --> LLMInstance3
    
    VisionOverride -.->|"inherits unset fields"| BaseConfig
    CustomOverride -.->|"inherits unset fields"| BaseConfig
```

Named configurations inherit from the base configuration, overriding only specified fields. This enables vision-specific models or alternative providers for specific agents.

**Sources:** [app/config.py:234-249](), [app/config.py:313-329]()

---

## Provider Selection and Client Initialization

### Client Initialization Flow

The `LLM` class implements a singleton pattern per configuration name, initializing the appropriate client based on `api_type`:

```mermaid
graph TD
    Start["LLM.__init__()"]
    
    LoadConfig["Load LLMSettings<br/>from config[config_name]"]
    
    CheckType{"api_type?"}
    
    InitAzure["Initialize AsyncAzureOpenAI<br/>api_key, base_url, api_version"]
    
    InitBedrock["Initialize BedrockClient<br/>uses boto3 AWS credentials"]
    
    InitOpenAI["Initialize AsyncOpenAI<br/>api_key, base_url"]
    
    SetClient["self.client = initialized_client"]
    
    InitTokenizer["Initialize tiktoken tokenizer<br/>for token counting"]
    
    End["LLM instance ready"]
    
    Start --> LoadConfig
    LoadConfig --> CheckType
    
    CheckType -->|"'azure'"| InitAzure
    CheckType -->|"'aws'"| InitBedrock
    CheckType -->|"default/other"| InitOpenAI
    
    InitAzure --> SetClient
    InitBedrock --> SetClient
    InitOpenAI --> SetClient
    
    SetClient --> InitTokenizer
    InitTokenizer --> End
```

The initialization logic resides in the `LLM.__init__` method:

- **Azure**: Creates `AsyncAzureOpenAI` with `base_url`, `api_key`, and `api_version`
- **AWS Bedrock**: Creates `BedrockClient` which uses boto3 for authentication
- **Default**: Creates `AsyncOpenAI` with `api_key` and `base_url` (works for OpenAI, Ollama, and other compatible APIs)

**Sources:** [app/llm.py:186-227]()

### Singleton Pattern

Each configuration name gets a single `LLM` instance, cached in `_instances`:

```python
def __new__(cls, config_name: str = "default", llm_config: Optional[LLMSettings] = None):
    if config_name not in cls._instances:
        instance = super().__new__(cls)
        instance.__init__(config_name, llm_config)
        cls._instances[config_name] = instance
    return cls._instances[config_name]
```

This ensures agents using the same configuration share token counters and client connections.

**Sources:** [app/llm.py:177-184]()

---

## Provider-Specific Adapters

### BedrockClient Adapter

AWS Bedrock requires a custom adapter because it uses a different API format than OpenAI. The `BedrockClient` class translates between OpenAI-style calls and Bedrock's Converse API.

```mermaid
graph TB
    subgraph "OpenManus LLM Layer"
        LLMAsk["LLM.ask_tool()<br/>OpenAI format"]
    end
    
    subgraph "BedrockClient Adapter"
        ChatCompletions["ChatCompletions.create()"]
        
        ConvertTools["_convert_openai_tools_to_bedrock_format()<br/>function → toolSpec"]
        
        ConvertMessages["_convert_openai_messages_to_bedrock_format()<br/>messages → system + messages"]
        
        InvokeBedrock["_invoke_bedrock() or<br/>_invoke_bedrock_stream()"]
        
        ConvertResponse["_convert_bedrock_response_to_openai_format()<br/>Bedrock → OpenAIResponse"]
    end
    
    subgraph "AWS Bedrock Service"
        BedrockAPI["boto3.client('bedrock-runtime')<br/>converse() or converse_stream()"]
    end
    
    LLMAsk --> ChatCompletions
    ChatCompletions --> ConvertTools
    ChatCompletions --> ConvertMessages
    ConvertTools --> InvokeBedrock
    ConvertMessages --> InvokeBedrock
    InvokeBedrock --> BedrockAPI
    BedrockAPI --> ConvertResponse
    ConvertResponse --> LLMAsk
```

**Key Conversion Methods:**

| Method | Purpose | Lines |
|--------|---------|-------|
| `_convert_openai_tools_to_bedrock_format` | Converts OpenAI function calling to Bedrock `toolSpec` | [app/bedrock.py:60-84]() |
| `_convert_openai_messages_to_bedrock_format` | Converts message format, extracts system prompt | [app/bedrock.py:86-132]() |
| `_convert_bedrock_response_to_openai_format` | Converts response to OpenAI `ChatCompletion` format | [app/bedrock.py:134-193]() |

**Sources:** [app/bedrock.py:37-335]()

---

## Message and Tool Format Conversion

### Tool Format Conversion

OpenAI uses a `function` format while Bedrock uses `toolSpec`. The adapter converts between them:

**OpenAI Format:**
```json
{
  "type": "function",
  "function": {
    "name": "bash",
    "description": "Execute bash command",
    "parameters": {
      "type": "object",
      "properties": {
        "command": {"type": "string"}
      },
      "required": ["command"]
    }
  }
}
```

**Bedrock Format:**
```json
{
  "toolSpec": {
    "name": "bash",
    "description": "Execute bash command",
    "inputSchema": {
      "json": {
        "type": "object",
        "properties": {
          "command": {"type": "string"}
        },
        "required": ["command"]
      }
    }
  }
}
```

**Sources:** [app/bedrock.py:60-84]()

### Message Format Conversion

Bedrock separates system prompts from conversation messages and uses different content structures:

```mermaid
graph LR
    subgraph "OpenAI Format"
        OAIMsg1["role: 'system'<br/>content: 'prompt'"]
        OAIMsg2["role: 'user'<br/>content: 'hello'"]
        OAIMsg3["role: 'assistant'<br/>content: 'hi'<br/>tool_calls: [...]"]
        OAIMsg4["role: 'tool'<br/>content: 'result'<br/>tool_call_id: 'id'"]
    end
    
    subgraph "Bedrock Format"
        System["system: [{text: 'prompt'}]"]
        
        BRMsg1["role: 'user'<br/>content: [{text: 'hello'}]"]
        
        BRMsg2["role: 'assistant'<br/>content: [{text: 'hi'}, {toolUse: {...}}]"]
        
        BRMsg3["role: 'user'<br/>content: [{toolResult: {...}}]"]
    end
    
    OAIMsg1 --> System
    OAIMsg2 --> BRMsg1
    OAIMsg3 --> BRMsg2
    OAIMsg4 --> BRMsg3
```

**Key Differences:**

1. **System prompts** are extracted to a separate `system` parameter
2. **Content** is always an array of structured objects (`text`, `toolUse`, `toolResult`)
3. **Tool results** are sent as `user` role messages with `toolResult` content
4. **Tool calls** are embedded in assistant messages as `toolUse` content blocks

**Sources:** [app/bedrock.py:86-132](), [app/bedrock.py:134-193]()

### Response Format Conversion

The adapter wraps Bedrock responses in an `OpenAIResponse` class that mimics OpenAI's structure:

```python
class OpenAIResponse:
    def __init__(self, data):
        # Recursively convert nested dicts to attributes
        for key, value in data.items():
            if isinstance(value, dict):
                value = OpenAIResponse(value)
            setattr(self, key, value)
```

This allows the rest of OpenManus to treat all providers uniformly through the same interface.

**Sources:** [app/bedrock.py:17-35]()

---

## Configuration Examples

### Anthropic Claude (Default)

```toml
[llm]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "YOUR_API_KEY"
max_tokens = 8192
temperature = 0.0
```

**Sources:** [config/config.example.toml:1-7]()

### AWS Bedrock

```toml
[llm]
api_type = "aws"
model = "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
base_url = "bedrock-runtime.us-west-2.amazonaws.com"  # Not currently used
max_tokens = 8192
temperature = 1.0
api_key = "bear"  # Required but not used; AWS credentials from environment
```

Bedrock authentication uses AWS SDK credential chain (environment variables, IAM roles, or AWS config files).

**Sources:** [config/config.example.toml:9-15]()

### Azure OpenAI

```toml
[llm]
api_type = "azure"
model = "YOUR_MODEL_NAME"
base_url = "{YOUR_AZURE_ENDPOINT}/openai/deployments/{DEPLOYMENT_ID}"
api_key = "AZURE_API_KEY"
max_tokens = 8096
temperature = 0.0
api_version = "2024-08-01-preview"
```

The `api_version` field is specific to Azure and determines which API features are available.

**Sources:** [config/config.example.toml:17-24]()

### Ollama (Local)

```toml
[llm]
api_type = "ollama"
model = "llama3.2"
base_url = "http://localhost:11434/v1"
api_key = "ollama"  # Any value works
max_tokens = 4096
temperature = 0.0
```

Ollama provides OpenAI-compatible endpoints, so it uses the standard `AsyncOpenAI` client.

**Sources:** [config/config.example.toml:26-32]()

### Jiekou.AI

```toml
[llm]
api_type = "jiekou"
model = "claude-sonnet-4-5-20250929"
base_url = "https://api.jiekou.ai/openai"
api_key = "your_jiekou_api_key"
max_tokens = 64000
temperature = 0.0
```

**Sources:** [config/config.example.toml:34-40](), [config/config.example-model-jiekouai.toml:1-17]()

### Vision Model Override

Vision-capable tasks can use a different model configuration:

```toml
[llm.vision]
model = "claude-3-7-sonnet-20250219"
base_url = "https://api.anthropic.com/v1/"
api_key = "YOUR_API_KEY"
max_tokens = 8192
temperature = 0.0
```

Agents using vision capabilities instantiate `LLM(config_name="vision")` to use this configuration.

**Sources:** [config/config.example.toml:43-48]()

---

## Usage in Agents

Agents select their LLM configuration during initialization:

```python
class BaseAgent(BaseModel, ABC):
    llm: LLM = Field(default_factory=LLM)
    
    @model_validator(mode="after")
    def initialize_agent(self) -> "BaseAgent":
        if self.llm is None or not isinstance(self.llm, LLM):
            self.llm = LLM(config_name=self.name.lower())
        return self
```

By default, agents use a configuration matching their lowercase name. For example, a `BrowserAgent` would look for `llm['browser']` configuration, falling back to `llm['default']` if not found.

Agents can explicitly specify their configuration:
```python
agent = Manus(llm=LLM(config_name="vision"))
```

**Sources:** [app/agent/base.py:33-56]()

---

## Summary

OpenManus achieves provider flexibility through:

1. **Unified Interface**: All providers accessible through the `LLM` class
2. **Configuration-Driven**: Provider selection via `api_type` in configuration
3. **Adapter Pattern**: `BedrockClient` translates AWS-specific formats
4. **Client Abstraction**: `AsyncOpenAI` and `AsyncAzureOpenAI` handle most providers
5. **Multi-Configuration**: Named configurations support different models/providers per agent
6. **Format Conversion**: Transparent translation between provider-specific formats

This architecture allows agents to switch providers by changing configuration without code modifications, while maintaining consistent interfaces throughout the system.

**Sources:** [app/llm.py:174-227](), [app/bedrock.py:37-335](), [app/config.py:19-31](), [app/config.py:313-329]()

---

# Page: Token Management

# Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/base.py](app/agent/base.py)
- [app/bedrock.py](app/bedrock.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/base.py](app/tool/base.py)

</details>



## Purpose and Scope

This document describes the token counting and management system in OpenManus. The system tracks input and completion tokens across LLM requests, enforces configurable token limits, and provides accurate token estimates for text, images, and tool calls. For information about LLM provider abstraction and API integration, see [Multi-Provider Support](#4.2). For details about the LLM abstraction layer itself, see [LLM Abstraction Layer](#4.1).

The token management system serves two primary purposes:
1. **Cost Control**: Track cumulative token usage to prevent runaway costs during agent execution
2. **API Compliance**: Ensure requests stay within model context windows and rate limits

---

## System Architecture

The token management system consists of two main classes: `TokenCounter` for calculating token counts and `LLM` for tracking cumulative usage.

```mermaid
classDiagram
    class TokenCounter {
        +tokenizer: tiktoken.Encoding
        +BASE_MESSAGE_TOKENS: int = 4
        +FORMAT_TOKENS: int = 2
        +LOW_DETAIL_IMAGE_TOKENS: int = 85
        +HIGH_DETAIL_TILE_TOKENS: int = 170
        +MAX_SIZE: int = 2048
        +HIGH_DETAIL_TARGET_SHORT_SIDE: int = 768
        +TILE_SIZE: int = 512
        +count_text(text: str) int
        +count_image(image_item: dict) int
        +count_content(content: Union[str, List]) int
        +count_tool_calls(tool_calls: List[dict]) int
        +count_message_tokens(messages: List[dict]) int
        -_calculate_high_detail_tokens(width: int, height: int) int
    }
    
    class LLM {
        +tokenizer: tiktoken.Encoding
        +token_counter: TokenCounter
        +total_input_tokens: int
        +total_completion_tokens: int
        +max_input_tokens: Optional[int]
        +count_tokens(text: str) int
        +count_message_tokens(messages: List[dict]) int
        +update_token_count(input_tokens: int, completion_tokens: int)
        +check_token_limit(input_tokens: int) bool
        +get_limit_error_message(input_tokens: int) str
    }
    
    class TokenLimitExceeded {
        <<Exception>>
    }
    
    LLM --> TokenCounter : uses
    LLM --> TokenLimitExceeded : raises
```

**Sources:** [app/llm.py:45-172](), [app/llm.py:174-265]()

---

## TokenCounter Class

The `TokenCounter` class implements OpenAI's token counting methodology, supporting both text and multimodal content (images). It uses `tiktoken` as the underlying tokenizer.

### Text Token Counting

Text tokens are calculated using the tiktoken encoding:

```mermaid
graph LR
    A["count_text(text)"] --> B{"text empty?"}
    B -->|yes| C["return 0"]
    B -->|no| D["tokenizer.encode(text)"]
    D --> E["return len(tokens)"]
```

**Sources:** [app/llm.py:60-62]()

### Image Token Calculation

Image token counting follows OpenAI's pricing model with two detail levels:

| Detail Level | Token Calculation |
|-------------|-------------------|
| `low` | Fixed 85 tokens |
| `high` | Variable based on dimensions: (tiles × 170) + 85 |
| `medium` | Same as `high` (default) |

The high-detail calculation algorithm:

```mermaid
graph TD
    A["count_image(image_item)"] --> B{"detail == 'low'?"}
    B -->|yes| C["return 85"]
    B -->|no| D{"detail == 'high' or 'medium'?"}
    D -->|yes| E{"dimensions provided?"}
    E -->|yes| F["_calculate_high_detail_tokens(w, h)"]
    E -->|no| G["return 1024 or default"]
    
    F --> H["Scale to fit 2048x2048"]
    H --> I["Scale shortest side to 768px"]
    I --> J["Count 512px tiles"]
    J --> K["tiles_x = ceil(width/512)"]
    K --> L["tiles_y = ceil(height/512)"]
    L --> M["total_tiles = tiles_x × tiles_y"]
    M --> N["return (total_tiles × 170) + 85"]
```

**Implementation Details:**

1. **Step 1: Constrain to 2048×2048** - Scale down if either dimension exceeds 2048px [app/llm.py:97-101]()
2. **Step 2: Scale shortest side to 768px** - Proportionally resize [app/llm.py:103-106]()
3. **Step 3: Tile counting** - Calculate 512px tiles needed [app/llm.py:108-111]()
4. **Step 4: Token calculation** - Each tile costs 170 tokens plus base 85 [app/llm.py:114-116]()

**Sources:** [app/llm.py:64-117]()

### Content Token Counting

The `count_content` method handles multimodal content structures:

```mermaid
graph TD
    A["count_content(content)"] --> B{"content type?"}
    B -->|string| C["count_text(content)"]
    B -->|list| D["iterate items"]
    D --> E{"item type?"}
    E -->|string| F["count_text(item)"]
    E -->|dict with 'text'| G["count_text(item['text'])"]
    E -->|dict with 'image_url'| H["count_image(item)"]
    F --> I["sum all tokens"]
    G --> I
    H --> I
    I --> J["return total"]
```

**Sources:** [app/llm.py:118-135]()

### Tool Call Token Counting

Tool calls are tokenized by encoding the function name and serialized arguments:

```python
# Pseudocode from app/llm.py:137-145
for tool_call in tool_calls:
    tokens += count_text(tool_call.function.name)
    tokens += count_text(tool_call.function.arguments)
```

**Sources:** [app/llm.py:137-145]()

### Message Token Counting

The `count_message_tokens` method calculates total tokens for a message list, accounting for protocol overhead:

```mermaid
graph TD
    A["count_message_tokens(messages)"] --> B["total = 2 (FORMAT_TOKENS)"]
    B --> C["for each message"]
    C --> D["tokens = 4 (BASE_MESSAGE_TOKENS)"]
    D --> E["+ count_text(role)"]
    E --> F["+ count_content(content)"]
    F --> G["+ count_tool_calls(tool_calls)"]
    G --> H["+ count_text(name)"]
    H --> I["+ count_text(tool_call_id)"]
    I --> J["total += tokens"]
    J --> K{"more messages?"}
    K -->|yes| C
    K -->|no| L["return total"]
```

**Token Overhead:**
- **Base Format**: 2 tokens per request [app/llm.py:149]()
- **Per Message**: 4 tokens [app/llm.py:152]()
- **Role**: Tokenized role string
- **Additional Fields**: name, tool_call_id if present

**Sources:** [app/llm.py:147-171]()

---

## LLM Token Tracking

The `LLM` class maintains cumulative token counts across all requests within an agent session.

### Initialization

Token tracking is initialized when an `LLM` instance is created:

```mermaid
graph TD
    A["LLM.__init__()"] --> B["Get llm_config from Config"]
    B --> C["Extract max_input_tokens"]
    C --> D["total_input_tokens = 0"]
    D --> E["total_completion_tokens = 0"]
    E --> F["Initialize tiktoken tokenizer"]
    F --> G["Create TokenCounter(tokenizer)"]
```

The tokenizer selection logic:
1. Try `tiktoken.encoding_for_model(model)` [app/llm.py:211]()
2. Fallback to `cl100k_base` if model not found [app/llm.py:214]()

**Sources:** [app/llm.py:186-227]()

### Token Accumulation

Tokens are accumulated via `update_token_count` after each LLM request:

| Request Type | Input Token Source | Completion Token Source |
|-------------|-------------------|------------------------|
| Non-streaming | `response.usage.prompt_tokens` | `response.usage.completion_tokens` |
| Streaming | Estimated via `count_message_tokens` | Estimated via `count_tokens` |

```mermaid
sequenceDiagram
    participant Agent
    participant LLM
    participant TokenCounter
    participant Logger
    
    Agent->>LLM: ask() or ask_tool()
    LLM->>TokenCounter: count_message_tokens(messages)
    TokenCounter-->>LLM: input_tokens
    LLM->>LLM: check_token_limit(input_tokens)
    alt Token limit exceeded
        LLM-->>Agent: raise TokenLimitExceeded
    else Within limits
        LLM->>LLM: Make API request
        LLM->>LLM: update_token_count(input, completion)
        LLM->>Logger: Log token usage
        LLM-->>Agent: response
    end
```

**Sources:** [app/llm.py:238-247](), [app/llm.py:398-404](), [app/llm.py:429-431](), [app/llm.py:436](), [app/llm.py:453-458]()

### Token Limit Enforcement

Token limits are enforced before each request via `check_token_limit`:

```python
# From app/llm.py:249-254
def check_token_limit(self, input_tokens: int) -> bool:
    if self.max_input_tokens is not None:
        return (self.total_input_tokens + input_tokens) <= self.max_input_tokens
    # If max_input_tokens not set, always return True
    return True
```

When limits are exceeded, a `TokenLimitExceeded` exception is raised:

```mermaid
graph TD
    A["Request initiated"] --> B["Calculate input_tokens"]
    B --> C{"max_input_tokens set?"}
    C -->|no| D["Proceed with request"]
    C -->|yes| E{"total + input <= max?"}
    E -->|yes| D
    E -->|no| F["Generate error message"]
    F --> G["raise TokenLimitExceeded"]
    G --> H["Abort request (no retry)"]
```

The error message format:
```
"Request may exceed input token limit (Current: X, Needed: Y, Max: Z)"
```

**Sources:** [app/llm.py:249-264](), [app/llm.py:400-404]()

### Logging and Monitoring

Token usage is logged after each `update_token_count` call:

```
Token usage: Input=X, Completion=Y, Cumulative Input=A, Cumulative Completion=B, Total=X+Y, Cumulative Total=A+B
```

**Sources:** [app/llm.py:243-247]()

---

## Token Calculation in LLM Methods

### ask() Method Token Flow

```mermaid
sequenceDiagram
    participant Caller
    participant LLM_ask
    participant TokenCounter
    participant API
    
    Caller->>LLM_ask: messages, system_msgs
    LLM_ask->>LLM_ask: format_messages()
    LLM_ask->>TokenCounter: count_message_tokens(messages)
    TokenCounter-->>LLM_ask: input_tokens
    LLM_ask->>LLM_ask: check_token_limit(input_tokens)
    
    alt stream=False
        LLM_ask->>API: Create completion
        API-->>LLM_ask: response with usage
        LLM_ask->>LLM_ask: update_token_count(prompt, completion)
    else stream=True
        LLM_ask->>LLM_ask: update_token_count(input_tokens, 0)
        LLM_ask->>API: Create streaming completion
        loop Streaming chunks
            API-->>LLM_ask: chunk
            LLM_ask->>LLM_ask: Accumulate text
        end
        LLM_ask->>TokenCounter: count_tokens(completion_text)
        TokenCounter-->>LLM_ask: completion_tokens
        LLM_ask->>LLM_ask: total_completion_tokens += completion_tokens
    end
    
    LLM_ask-->>Caller: response
```

**Key Differences:**
- **Non-streaming**: Actual token counts from API response [app/llm.py:429-431]()
- **Streaming**: Input tokens counted before request, completion tokens estimated after [app/llm.py:436](), [app/llm.py:453-458]()

**Sources:** [app/llm.py:361-479]()

### ask_with_images() Token Flow

Image requests include image token calculation:

```mermaid
graph TD
    A["ask_with_images()"] --> B["Format messages with images"]
    B --> C["Convert last message to multimodal"]
    C --> D["Append image_url items"]
    D --> E["count_message_tokens(all_messages)"]
    E --> F["check_token_limit(input_tokens)"]
    F --> G["Create completion"]
    G --> H["update_token_count()"]
```

Images must be attached to the last user message in the conversation. The `count_content` method automatically detects `image_url` items and calculates their token cost.

**Sources:** [app/llm.py:488-635]()

### ask_tool() Token Flow

Tool requests include tool definition token overhead:

```mermaid
graph TD
    A["ask_tool()"] --> B["Format messages"]
    B --> C["count_message_tokens(messages)"]
    C --> D{"tools provided?"}
    D -->|yes| E["for each tool"]
    E --> F["count_tokens(str(tool))"]
    F --> G["tools_tokens += tokens"]
    G --> H["input_tokens += tools_tokens"]
    D -->|no| H
    H --> I["check_token_limit(input_tokens)"]
    I --> J["Create completion with tools"]
    J --> K["update_token_count()"]
```

Tool definitions are serialized to strings and tokenized to account for the additional context window usage [app/llm.py:693-699]().

**Sources:** [app/llm.py:644-766]()

---

## Configuration

Token limits are configured via `LLMSettings` in `config.toml`:

```toml
[llm.default]
max_input_tokens = 100000  # Optional: cumulative input token limit
```

If `max_input_tokens` is not specified or set to `null`, no token limit enforcement occurs [app/llm.py:203-207]().

**Configuration Structure:**

```mermaid
graph LR
    A["config.toml"] --> B["Config Singleton"]
    B --> C["LLMSettings"]
    C --> D["max_input_tokens"]
    D --> E["LLM instance"]
    E --> F["Token tracking enabled if set"]
```

**Sources:** [app/llm.py:203-207]()

---

## Integration with Agents

Agents indirectly use token management through the `LLM` class:

```mermaid
graph TD
    A["BaseAgent"] --> B["llm: LLM"]
    B --> C["ToolCallAgent"]
    C --> D["Manus"]
    C --> E["MCPAgent"]
    C --> F["DataAnalysis"]
    C --> G["BrowserAgent"]
    
    D --> H["llm.ask_tool()"]
    E --> H
    F --> H
    G --> H
    
    H --> I["Token counting"]
    H --> J["Token limit checking"]
```

Each agent receives an `LLM` instance during initialization, either:
1. Explicitly passed in the constructor
2. Auto-created via `LLM(config_name=agent.name.lower())` [app/agent/base.py:53]()

**Token Limit Exceeded Handling:**

When `TokenLimitExceeded` is raised, it is **not retried** by the `@retry` decorator [app/llm.py:357-359](), [app/llm.py:483-486](), [app/llm.py:639-642](). This prevents infinite retry loops when token budgets are exhausted. The exception propagates to the agent, which should handle it gracefully.

**Sources:** [app/agent/base.py:33](), [app/agent/base.py:49-56]()

---

## Bedrock Token Handling

The `BedrockClient` adapter returns usage statistics in OpenAI format:

```python
# From app/bedrock.py:183-191
"usage": {
    "completion_tokens": bedrock_response["usage"]["outputTokens"],
    "prompt_tokens": bedrock_response["usage"]["inputTokens"],
    "total_tokens": bedrock_response["usage"]["totalTokens"]
}
```

This ensures consistent token tracking across providers (OpenAI, Azure, AWS Bedrock).

**Sources:** [app/bedrock.py:183-191]()

---

## Token Counting Constants

The system uses OpenAI's documented token overhead values:

| Constant | Value | Usage |
|---------|-------|-------|
| `BASE_MESSAGE_TOKENS` | 4 | Per-message overhead |
| `FORMAT_TOKENS` | 2 | Request format overhead |
| `LOW_DETAIL_IMAGE_TOKENS` | 85 | Low-detail image cost |
| `HIGH_DETAIL_TILE_TOKENS` | 170 | Per 512×512 tile cost |
| `MAX_SIZE` | 2048 | Max dimension before scaling |
| `HIGH_DETAIL_TARGET_SHORT_SIDE` | 768 | Target short side for high detail |
| `TILE_SIZE` | 512 | Tile dimension for high detail |

**Sources:** [app/llm.py:46-55]()

---

## Summary

The token management system provides:

1. **Accurate Counting**: Text, image, and tool call tokens via `TokenCounter`
2. **Cumulative Tracking**: Session-wide token accumulation in `LLM`
3. **Budget Enforcement**: Configurable `max_input_tokens` with pre-request validation
4. **Transparency**: Detailed logging of token usage
5. **Multi-Provider Support**: Consistent token handling across OpenAI, Azure, and Bedrock

Token management is transparent to agents - they simply call LLM methods and token tracking occurs automatically. When limits are exceeded, a non-retriable exception prevents runaway costs.

**Sources:** [app/llm.py:1-767]()

---

# Page: Tool Ecosystem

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

# Page: Tool Collection Framework

# Tool Collection Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [app/agent/base.py](app/agent/base.py)
- [app/agent/browser.py](app/agent/browser.py)
- [app/agent/manus.py](app/agent/manus.py)
- [app/agent/toolcall.py](app/agent/toolcall.py)
- [app/bedrock.py](app/bedrock.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/__init__.py](app/tool/__init__.py)
- [app/tool/base.py](app/tool/base.py)
- [app/tool/crawl4ai.py](app/tool/crawl4ai.py)
- [app/tool/terminate.py](app/tool/terminate.py)

</details>



## Purpose and Scope

The Tool Collection Framework provides the foundational infrastructure for defining, managing, and executing tools in OpenManus. This document covers the core abstractions (`BaseTool`, `ToolResult`), the `ToolCollection` management class, and the execution interface that enables agents to invoke tools with standardized parameter schemas and result handling.

For information about specific tool implementations (browser automation, web search, Python execution, etc.), see sections [5.2](#5.2) through [5.8]. For details on how agents utilize the tool collection, see [3.1 BaseAgent and ToolCallAgent](#3.1).

---

## Core Architecture

The tool framework is built on three primary components that work together to provide a polymorphic tool execution system:

```mermaid
graph TB
    BaseTool["BaseTool<br/>(Abstract Base Class)"]
    ToolResult["ToolResult<br/>(Result Container)"]
    ToolCollection["ToolCollection<br/>(Tool Manager)"]
    
    subgraph "Tool Implementations"
        PythonExecute["PythonExecute"]
        BrowserUseTool["BrowserUseTool"]
        WebSearch["WebSearch"]
        Terminate["Terminate"]
        MCPClientTool["MCPClientTool"]
        CustomTool["Custom Tools"]
    end
    
    subgraph "Agent Layer"
        ToolCallAgent["ToolCallAgent"]
        Manus["Manus Agent"]
    end
    
    subgraph "LLM Integration"
        LLM["LLM.ask_tool()"]
        FunctionCalling["OpenAI Function Calling"]
    end
    
    BaseTool --> ToolResult
    BaseTool <|-- PythonExecute
    BaseTool <|-- BrowserUseTool
    BaseTool <|-- WebSearch
    BaseTool <|-- Terminate
    BaseTool <|-- MCPClientTool
    BaseTool <|-- CustomTool
    
    ToolCollection --> BaseTool
    ToolCollection --> ToolResult
    
    ToolCallAgent --> ToolCollection
    Manus --> ToolCollection
    
    ToolCallAgent --> LLM
    LLM --> FunctionCalling
    FunctionCalling --> BaseTool
```

**Sources:** [app/tool/base.py:1-182](), [app/tool/__init__.py:1-25](), [app/agent/toolcall.py:1-251]()

---

## BaseTool Abstract Class

`BaseTool` is the abstract base class that all tools must inherit from. It combines Pydantic model validation with the tool execution interface, providing a standardized contract for tool development.

### Class Definition

The `BaseTool` class defines four required attributes that every tool must implement:

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Unique identifier for the tool (used in function calls) |
| `description` | `str` | Human-readable description of tool capabilities |
| `parameters` | `Optional[dict]` | JSON Schema defining tool input parameters |
| Abstract method `execute(**kwargs)` | - | Async method that implements tool logic |

**Sources:** [app/tool/base.py:78-182]()

### Tool Execution Interface

Tools implement the execution interface through two methods:

```mermaid
graph LR
    Call["__call__(**kwargs)"]
    Execute["execute(**kwargs)"]
    ToolResult["ToolResult"]
    
    Call -->|"delegates to"| Execute
    Execute -->|"returns"| ToolResult
```

The `__call__` method [app/tool/base.py:116-118]() provides a convenient invocation syntax that delegates to the abstract `execute` method [app/tool/base.py:120-122](), which subclasses must implement.

**Sources:** [app/tool/base.py:116-122]()

### OpenAI Function Calling Format

The `to_param()` method [app/tool/base.py:124-137]() converts the tool into the OpenAI function calling format, enabling integration with the LLM:

```mermaid
graph TB
    Tool["BaseTool Instance"]
    ToParam["to_param()"]
    LLMFormat["OpenAI Function Format"]
    
    subgraph "Function Format Structure"
        Type["type: 'function'"]
        Function["function object"]
        Name["name: str"]
        Desc["description: str"]
        Params["parameters: dict"]
    end
    
    Tool --> ToParam
    ToParam --> LLMFormat
    LLMFormat --> Type
    LLMFormat --> Function
    Function --> Name
    Function --> Desc
    Function --> Params
```

The format structure returned is:
```json
{
  "type": "function",
  "function": {
    "name": "<tool.name>",
    "description": "<tool.description>",
    "parameters": "<tool.parameters>"
  }
}
```

**Sources:** [app/tool/base.py:124-137](), [app/agent/toolcall.py:54-56]()

### Response Helper Methods

`BaseTool` provides two convenience methods for creating standardized tool results:

- `success_response(data)` [app/tool/base.py:147-161]() - Creates a successful `ToolResult` with formatted output
- `fail_response(msg)` [app/tool/base.py:163-173]() - Creates a failed `ToolResult` with error message

**Sources:** [app/tool/base.py:147-173]()

---

## ToolResult Class

`ToolResult` is the standardized container for tool execution results, supporting multiple output types and error handling.

### Result Schema

```mermaid
graph TB
    ToolResult["ToolResult"]
    
    subgraph "Fields (all optional)"
        Output["output: Any<br/>(primary result data)"]
        Error["error: Optional[str]<br/>(error message)"]
        Base64["base64_image: Optional[str]<br/>(image data)"]
        System["system: Optional[str]<br/>(system messages)"]
    end
    
    ToolResult --> Output
    ToolResult --> Error
    ToolResult --> Base64
    ToolResult --> System
```

| Field | Type | Purpose |
|-------|------|---------|
| `output` | `Any` | Primary result data (text, JSON, etc.) |
| `error` | `Optional[str]` | Error message if execution failed |
| `base64_image` | `Optional[str]` | Base64-encoded image (e.g., screenshots) |
| `system` | `Optional[str]` | System-level messages or metadata |

**Sources:** [app/tool/base.py:38-76]()

### Result Operations

`ToolResult` supports boolean evaluation and string conversion:

- **Boolean**: Returns `True` if any field is set [app/tool/base.py:49-50]()
- **String**: Returns error message if present, otherwise returns output [app/tool/base.py:69-70]()
- **Addition**: Combines two `ToolResult` instances by concatenating fields [app/tool/base.py:52-67]()

The addition operation enables chaining multiple tool results:

```python
result1 + result2  # Concatenates output and error fields
```

**Sources:** [app/tool/base.py:49-70]()

### Image Handling in Results

Tools can return images by setting the `base64_image` field. The agent framework automatically handles image attachment to messages:

```mermaid
sequenceDiagram
    participant Tool as "Tool.execute()"
    participant Result as "ToolResult"
    participant Agent as "ToolCallAgent"
    participant Memory as "Agent Memory"
    
    Tool->>Result: "return ToolResult(base64_image=...)"
    Agent->>Tool: "execute_tool()"
    Tool-->>Agent: "ToolResult with image"
    Agent->>Agent: "Store in _current_base64_image"
    Agent->>Memory: "Message.tool_message(..., base64_image=...)"
```

**Sources:** [app/tool/base.py:43](), [app/agent/toolcall.py:143-161](), [app/agent/toolcall.py:186-189]()

---

## Tool Parameter Schema

Tools define their input parameters using JSON Schema, which is used both for LLM function calling and parameter validation.

### Parameter Schema Structure

The `parameters` attribute follows the JSON Schema specification:

```json
{
  "type": "object",
  "properties": {
    "<param_name>": {
      "type": "<string|integer|boolean|array|object>",
      "description": "(required|optional) <description>",
      "enum": ["value1", "value2"],  // optional
      "default": "<default_value>",  // optional
      "minimum": <number>,            // optional for integers
      "maxItems": <number>            // optional for arrays
    }
  },
  "required": ["<param1>", "<param2>"]
}
```

### Example: Terminate Tool

The `Terminate` tool demonstrates a simple parameter schema:

```mermaid
graph TB
    Terminate["Terminate Tool"]
    Schema["Parameter Schema"]
    
    subgraph "Schema Definition"
        Type["type: 'object'"]
        Props["properties"]
        Status["status: string"]
        Enum["enum: ['success', 'failure']"]
        Required["required: ['status']"]
    end
    
    Terminate --> Schema
    Schema --> Type
    Schema --> Props
    Props --> Status
    Status --> Enum
    Schema --> Required
```

**Sources:** [app/tool/terminate.py:1-26]()

### Example: Crawl4ai Tool

The `Crawl4aiTool` demonstrates a complex parameter schema with multiple types:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `urls` | `array` of `string` | Yes | List of URLs to crawl |
| `timeout` | `integer` | No | Timeout per URL (default: 30) |
| `bypass_cache` | `boolean` | No | Whether to bypass cache (default: false) |
| `word_count_threshold` | `integer` | No | Minimum word count (default: 10) |

**Sources:** [app/tool/crawl4ai.py:34-63]()

---

## ToolCollection Class

`ToolCollection` manages the set of tools available to an agent, providing a unified interface for tool registration, lookup, and execution.

### Collection Management

```mermaid
graph TB
    ToolCollection["ToolCollection"]
    
    subgraph "Internal State"
        Tools["tools: List[BaseTool]"]
        ToolMap["tool_map: Dict[str, BaseTool]"]
    end
    
    subgraph "Operations"
        AddTools["add_tools(*tools)"]
        GetTool["get_tool(name)"]
        Execute["execute(name, tool_input)"]
        ToParams["to_params()"]
    end
    
    ToolCollection --> Tools
    ToolCollection --> ToolMap
    
    ToolCollection --> AddTools
    ToolCollection --> GetTool
    ToolCollection --> Execute
    ToolCollection --> ToParams
    
    AddTools -->|"updates"| Tools
    AddTools -->|"updates"| ToolMap
    GetTool -->|"queries"| ToolMap
    Execute -->|"uses"| ToolMap
    ToParams -->|"iterates"| Tools
```

**Note:** The actual `ToolCollection` implementation is not included in the provided files, but its interface is inferred from usage patterns.

### Tool Registration

Tools are registered with an agent's collection during initialization:

```mermaid
sequenceDiagram
    participant Agent as "Agent Class"
    participant TC as "ToolCollection"
    participant Tools as "Tool Instances"
    
    Agent->>TC: "ToolCollection(Tool1(), Tool2(), ...)"
    TC->>Tools: "Initialize tools"
    Tools-->>TC: "Tool instances"
    TC->>TC: "Build tool_map"
    TC-->>Agent: "Configured collection"
```

Example from `Manus` agent [app/agent/manus.py:34-42]():

```python
available_tools: ToolCollection = Field(
    default_factory=lambda: ToolCollection(
        PythonExecute(),
        BrowserUseTool(),
        StrReplaceEditor(),
        AskHuman(),
        Terminate(),
    )
)
```

**Sources:** [app/agent/manus.py:34-42](), [app/agent/toolcall.py:27-29]()

### Tool Lookup and Execution

The collection provides name-based tool lookup and execution:

```mermaid
graph LR
    Execute["execute(name, tool_input)"]
    Lookup["tool_map[name]"]
    Tool["BaseTool Instance"]
    Call["tool(**tool_input)"]
    Result["ToolResult"]
    
    Execute --> Lookup
    Lookup --> Tool
    Tool --> Call
    Call --> Result
```

The `ToolCallAgent` uses this interface to execute tools [app/agent/toolcall.py:166-208]():

1. Look up tool by name from `tool_map`
2. Parse JSON arguments
3. Execute tool with arguments
4. Handle special tools (e.g., `Terminate`)
5. Return formatted result

**Sources:** [app/agent/toolcall.py:166-208]()

### LLM Tool Parameters

The `to_params()` method generates the list of tool definitions for the LLM:

```mermaid
graph TB
    ToParams["to_params()"]
    ToolList["List of tool definitions"]
    
    subgraph "For Each Tool"
        Tool["BaseTool instance"]
        ToParam["tool.to_param()"]
        FunctionDef["Function definition dict"]
    end
    
    ToParams -->|"iterate tools"| Tool
    Tool --> ToParam
    ToParam --> FunctionDef
    FunctionDef -->|"append"| ToolList
```

This method is called when querying the LLM with available tools [app/agent/toolcall.py:54]():

```python
response = await self.llm.ask_tool(
    messages=self.messages,
    tools=self.available_tools.to_params(),
    tool_choice=self.tool_choices,
)
```

**Sources:** [app/agent/toolcall.py:39-56]()

---

## Tool Execution Flow

The complete flow from LLM tool call to result integration involves multiple components:

```mermaid
sequenceDiagram
    participant Agent as "ToolCallAgent"
    participant LLM as "LLM.ask_tool()"
    participant TC as "ToolCollection"
    participant Tool as "BaseTool"
    participant Memory as "Agent.memory"
    
    Agent->>LLM: "ask_tool(messages, tools, tool_choice)"
    LLM-->>Agent: "ChatCompletionMessage with tool_calls"
    
    Agent->>Agent: "Store tool_calls"
    
    loop For each tool_call
        Agent->>Agent: "Parse JSON arguments"
        Agent->>TC: "execute(name, tool_input)"
        TC->>Tool: "tool(**tool_input)"
        Tool-->>TC: "ToolResult"
        TC-->>Agent: "ToolResult"
        
        Agent->>Agent: "Extract base64_image if present"
        Agent->>Memory: "add_message(tool_message)"
    end
```

**Sources:** [app/agent/toolcall.py:39-165]()

### Step-by-Step Execution

1. **Think Phase** [app/agent/toolcall.py:39-129]():
   - Agent sends messages and available tools to LLM
   - LLM returns tool calls in response
   - Agent stores tool calls and adds assistant message to memory

2. **Act Phase** [app/agent/toolcall.py:131-165]():
   - For each tool call:
     - Parse JSON arguments [app/agent/toolcall.py:177]()
     - Execute tool via collection [app/agent/toolcall.py:181]()
     - Handle special tools (e.g., `Terminate`) [app/agent/toolcall.py:184]()
     - Extract base64_image if present [app/agent/toolcall.py:186-189]()
     - Create tool message with result [app/agent/toolcall.py:155-161]()
     - Add message to memory [app/agent/toolcall.py:161]()

3. **Special Tool Handling** [app/agent/toolcall.py:210-219]():
   - Check if tool is in `special_tool_names` list
   - For special tools (like `Terminate`), set agent state to `FINISHED`

**Sources:** [app/agent/toolcall.py:39-219]()

---

## Dynamic Tool Management

Agents can dynamically add and remove tools at runtime, enabling flexible tool composition.

### Adding MCP Tools

The `Manus` agent demonstrates dynamic tool addition when connecting to MCP servers:

```mermaid
sequenceDiagram
    participant Manus as "Manus Agent"
    participant MCP as "MCPClients"
    participant TC as "ToolCollection"
    
    Manus->>MCP: "connect_sse(url, server_id)"
    MCP->>MCP: "Discover remote tools"
    MCP-->>Manus: "New MCPClientTool instances"
    
    Manus->>TC: "add_tools(*new_tools)"
    TC->>TC: "Update tools list"
    TC->>TC: "Update tool_map"
```

**Sources:** [app/agent/manus.py:91-113]()

### Removing Tools

When disconnecting from MCP servers, tools are removed and the collection is rebuilt:

```mermaid
graph TB
    Disconnect["disconnect_mcp_server()"]
    Filter["Filter base tools"]
    Rebuild["Rebuild ToolCollection"]
    AddRemaining["Add remaining MCP tools"]
    
    Disconnect --> Filter
    Filter -->|"Exclude MCPClientTool<br/>from disconnected server"| Rebuild
    Rebuild --> AddRemaining
```

The process [app/agent/manus.py:114-129]():
1. Disconnect from MCP client
2. Filter out `MCPClientTool` instances
3. Create new `ToolCollection` with base tools
4. Add remaining MCP tools from other servers

**Sources:** [app/agent/manus.py:114-129]()

---

## Tool Cleanup and Resource Management

Tools can implement cleanup logic for resource management, invoked automatically by agents.

### Cleanup Interface

The `ToolCallAgent` iterates through all tools and calls their cleanup methods:

```mermaid
graph TB
    AgentCleanup["Agent.cleanup()"]
    Iterate["Iterate tool_map"]
    Check["Check hasattr(tool, 'cleanup')"]
    IsAsync["Check iscoroutinefunction"]
    Call["await tool.cleanup()"]
    
    AgentCleanup --> Iterate
    Iterate --> Check
    Check -->|"yes"| IsAsync
    IsAsync -->|"yes"| Call
    Check -->|"no"| Iterate
    IsAsync -->|"no"| Iterate
```

**Sources:** [app/agent/toolcall.py:229-243]()

### Cleanup Example

The `BrowserUseTool` demonstrates cleanup implementation:

```python
async def cleanup(self):
    """Clean up browser resources"""
    if self.browser:
        await self.browser.close()
```

The agent calls cleanup after completing execution [app/agent/toolcall.py:245-250]():

```python
async def run(self, request: Optional[str] = None) -> str:
    """Run the agent with cleanup when done."""
    try:
        return await super().run(request)
    finally:
        await self.cleanup()
```

**Sources:** [app/agent/toolcall.py:229-250](), [app/agent/browser.py:81-84]()

---

## Error Handling

The tool framework implements comprehensive error handling at multiple levels.

### Tool-Level Error Handling

Tools can return errors via `ToolResult.error`:

```mermaid
graph TB
    Execute["Tool.execute()"]
    Try["Try execution logic"]
    Success["Return ToolResult(output=...)"]
    Catch["Catch exception"]
    Fail["Return ToolResult(error=...)"]
    
    Execute --> Try
    Try -->|"success"| Success
    Try -->|"exception"| Catch
    Catch --> Fail
```

**Sources:** [app/tool/base.py:163-173](), [app/tool/crawl4ai.py:250-258]()

### Agent-Level Error Handling

The agent wraps tool execution with error handling [app/agent/toolcall.py:166-208]():

1. **JSON Parsing Errors** [app/agent/toolcall.py:199-204]():
   - Catch `JSONDecodeError` when parsing arguments
   - Return formatted error message
   - Log invalid JSON for debugging

2. **Execution Errors** [app/agent/toolcall.py:205-208]():
   - Catch all exceptions during tool execution
   - Return formatted error message
   - Log exception with stack trace

3. **Unknown Tool Errors** [app/agent/toolcall.py:172-173]():
   - Check if tool exists in `tool_map`
   - Return error if tool not found

**Sources:** [app/agent/toolcall.py:166-208]()

---

## Integration with LLM

The tool framework integrates with the LLM through the OpenAI function calling protocol.

### Tool Call Protocol

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant LLM as "LLM Class"
    participant API as "OpenAI API"
    
    Agent->>LLM: "ask_tool(messages, tools, tool_choice)"
    LLM->>LLM: "Format tools via to_params()"
    LLM->>API: "chat.completions.create(tools=[...])"
    API-->>LLM: "Response with tool_calls"
    LLM-->>Agent: "ChatCompletionMessage"
    
    Agent->>Agent: "Parse tool_calls"
    Agent->>Agent: "Execute tools"
    Agent->>Agent: "Add tool results to messages"
```

**Sources:** [app/llm.py:644-766](), [app/agent/toolcall.py:39-165]()

### Token Counting for Tools

The LLM calculates token usage for tool definitions:

```python
tools_tokens = 0
if tools:
    for tool in tools:
        tools_tokens += self.count_tokens(str(tool))
input_tokens += tools_tokens
```

This ensures tool schemas are included in token limit calculations [app/llm.py:694-699]().

**Sources:** [app/llm.py:690-705]()

### Tool Choice Modes

The framework supports three tool choice modes [app/schema.py:20-29]():

| Mode | Behavior |
|------|----------|
| `ToolChoice.NONE` | LLM cannot use tools, returns text only |
| `ToolChoice.AUTO` | LLM decides whether to use tools or return text |
| `ToolChoice.REQUIRED` | LLM must use at least one tool |

The agent enforces these modes during the think phase [app/agent/toolcall.py:96-119]().

**Sources:** [app/schema.py:20-29](), [app/agent/toolcall.py:96-119]()

---

## Tool Categories and Organization

Tools are organized into functional categories, each addressing specific capabilities:

```mermaid
graph TB
    ToolCollection["ToolCollection"]
    
    subgraph "Execution Tools"
        Python["PythonExecute"]
        Bash["Bash"]
        Shell["SandboxShell"]
    end
    
    subgraph "Web Tools"
        Browser["BrowserUseTool"]
        Search["WebSearch"]
        Crawl["Crawl4aiTool"]
    end
    
    subgraph "Data Tools"
        VizPrep["VisualizationPrepare"]
        DataViz["DataVisualization"]
    end
    
    subgraph "Integration Tools"
        MCP["MCPClientTool"]
        AskHuman["AskHuman"]
    end
    
    subgraph "Utility Tools"
        Editor["StrReplaceEditor"]
        Terminate["Terminate"]
    end
    
    ToolCollection --> Python
    ToolCollection --> Bash
    ToolCollection --> Shell
    ToolCollection --> Browser
    ToolCollection --> Search
    ToolCollection --> Crawl
    ToolCollection --> VizPrep
    ToolCollection --> DataViz
    ToolCollection --> MCP
    ToolCollection --> AskHuman
    ToolCollection --> Editor
    ToolCollection --> Terminate
```

Each category is documented in dedicated sections:
- [5.2 Browser Automation Tools](#5.2)
- [5.3 Web Search and Crawling](#5.3)
- [5.4 Python Execution Tools](#5.4)
- [5.5 Data Visualization Pipeline](#5.5)
- [5.6 File and Shell Tools](#5.6)
- [5.7 MCP Tools](#5.7)
- [5.8 Sandbox Tools](#5.8)

**Sources:** [app/tool/__init__.py:1-25](), [app/agent/manus.py:34-42]()

---

# Page: Browser Automation Tools

# 5.2 Browser Automation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/browser.py](app/agent/browser.py)
- [app/agent/manus.py](app/agent/manus.py)
- [app/agent/toolcall.py](app/agent/toolcall.py)
- [app/tool/browser_use_tool.py](app/tool/browser_use_tool.py)
- [app/tool/python_execute.py](app/tool/python_execute.py)
- [app/tool/terminate.py](app/tool/terminate.py)

</details>



This page details the `BrowserUseTool` class, which provides comprehensive browser automation capabilities for OpenManus agents. The tool enables agents to control a persistent browser session, navigate web pages, interact with elements, extract content, and manage tabs. For sandbox-based browser automation, see page 5.8 (Sandbox Tools). For web search capabilities, see page 5.3.

## BrowserUseTool Architecture

The `BrowserUseTool` class provides local browser automation by wrapping the browser-use library, which in turn uses Playwright for browser control. The tool maintains a persistent browser session across multiple action invocations.

**BrowserUseTool Component Architecture**

```mermaid
graph TB
    subgraph "BrowserUseTool Class"
        BrowserUseTool["BrowserUseTool[Context]<br/>Generic tool class"]
        execute["execute(action, ...)<br/>Main action dispatcher"]
        _ensure_browser_initialized["_ensure_browser_initialized()<br/>Lazy browser setup"]
        get_current_state["get_current_state(context)<br/>State capture"]
        cleanup["cleanup()<br/>Resource cleanup"]
        lock["lock: asyncio.Lock<br/>Concurrency control"]
    end
    
    subgraph "Browser-Use Library"
        BrowserUseBrowser["BrowserUseBrowser<br/>Browser instance"]
        BrowserContext["BrowserContext<br/>Session state"]
        BrowserConfig["BrowserConfig<br/>Browser settings"]
        BrowserContextConfig["BrowserContextConfig<br/>Context settings"]
        DomService["DomService<br/>DOM operations"]
    end
    
    subgraph "Dependencies"
        BaseTool["BaseTool<br/>Tool interface"]
        ToolResult["ToolResult<br/>Response object"]
        WebSearch["WebSearch<br/>Search integration"]
        LLM["LLM<br/>Content extraction"]
        config["config.browser_config<br/>Configuration"]
    end
    
    BrowserUseTool --> BaseTool
    BrowserUseTool --> execute
    BrowserUseTool --> _ensure_browser_initialized
    BrowserUseTool --> get_current_state
    BrowserUseTool --> cleanup
    BrowserUseTool --> lock
    
    _ensure_browser_initialized --> BrowserUseBrowser
    _ensure_browser_initialized --> BrowserContext
    _ensure_browser_initialized --> DomService
    BrowserUseBrowser --> BrowserConfig
    BrowserContext --> BrowserContextConfig
    
    BrowserUseTool --> WebSearch
    execute --> LLM
    _ensure_browser_initialized --> config
    
    execute --> ToolResult
    get_current_state --> ToolResult
```

Sources: [app/tool/browser_use_tool.py:39-568]()
</thinking>

## Class Structure and Initialization

The `BrowserUseTool` class is defined as a generic tool with optional context support [app/tool/browser_use_tool.py:39-139]():

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `str` | Tool identifier: `"browser_use"` |
| `description` | `str` | Describes browser automation capabilities |
| `parameters` | `dict` | JSON schema defining action parameters |
| `lock` | `asyncio.Lock` | Prevents concurrent browser operations |
| `browser` | `Optional[BrowserUseBrowser]` | Browser instance (lazy-initialized) |
| `context` | `Optional[BrowserContext]` | Browser session context |
| `dom_service` | `Optional[DomService]` | DOM element interaction service |
| `web_search_tool` | `WebSearch` | Integrated search capability |
| `llm` | `Optional[LLM]` | LLM for content extraction |
| `tool_context` | `Optional[Context]` | Generic context for specialized use |

Sources: [app/tool/browser_use_tool.py:39-139]()

## Browser Configuration

The `_ensure_browser_initialized` method [app/tool/browser_use_tool.py:141-188]() configures the browser based on `config.browser_config` settings:

**Browser Configuration Options**

| Configuration Key | Type | Purpose | Default |
|------------------|------|---------|---------|
| `headless` | `bool` | Run browser without GUI | `False` |
| `disable_security` | `bool` | Disable CORS and security | `True` |
| `proxy.server` | `str` | Proxy server URL | `None` |
| `proxy.username` | `str` | Proxy authentication | `None` |
| `proxy.password` | `str` | Proxy authentication | `None` |
| `extra_chromium_args` | `List[str]` | Additional Chrome flags | `None` |
| `chrome_instance_path` | `str` | Custom Chrome path | `None` |
| `wss_url` | `str` | WebSocket URL for remote browser | `None` |
| `cdp_url` | `str` | Chrome DevTools Protocol URL | `None` |
| `new_context_config` | `BrowserContextConfig` | Context-specific settings | Default config |

The initialization process:
1. Loads configuration from `config.browser_config`
2. Creates `BrowserConfig` with proxy settings if configured
3. Instantiates `BrowserUseBrowser` (once per tool instance)
4. Creates `BrowserContext` with context configuration
5. Initializes `DomService` for DOM interaction

Sources: [app/tool/browser_use_tool.py:141-188]()

## Action Execution

The `execute` method [app/tool/browser_use_tool.py:190-477]() is the main entry point for all browser actions. It accepts an `action` parameter and action-specific arguments.

**Supported Actions and Parameter Dependencies**

```mermaid
graph TB
    subgraph "Navigation Actions"
        go_to_url["go_to_url<br/>Parameters: url"]
        go_back["go_back<br/>Parameters: none"]
        web_search["web_search<br/>Parameters: query"]
    end
    
    subgraph "Element Interaction"
        click_element["click_element<br/>Parameters: index"]
        input_text["input_text<br/>Parameters: index, text"]
        send_keys["send_keys<br/>Parameters: keys"]
    end
    
    subgraph "Scrolling"
        scroll_down["scroll_down<br/>Parameters: scroll_amount"]
        scroll_up["scroll_up<br/>Parameters: scroll_amount"]
        scroll_to_text["scroll_to_text<br/>Parameters: text"]
    end
    
    subgraph "Dropdown Handling"
        get_dropdown_options["get_dropdown_options<br/>Parameters: index"]
        select_dropdown_option["select_dropdown_option<br/>Parameters: index, text"]
    end
    
    subgraph "Tab Management"
        switch_tab["switch_tab<br/>Parameters: tab_id"]
        open_tab["open_tab<br/>Parameters: url"]
        close_tab["close_tab<br/>Parameters: none"]
    end
    
    subgraph "Content Operations"
        extract_content["extract_content<br/>Parameters: goal"]
        wait["wait<br/>Parameters: seconds"]
    end
```

The parameter schema [app/tool/browser_use_tool.py:42-122]() defines:
- An `action` enum with all supported actions
- Optional parameters for each action type
- A `dependencies` object mapping actions to required parameters

Sources: [app/tool/browser_use_tool.py:42-122](), [app/tool/browser_use_tool.py:190-477]()

### Navigation Actions

**go_to_url** [app/tool/browser_use_tool.py:233-241]()
- Navigates to a specified URL
- Waits for page load state before returning
- Returns: `"Navigated to {url}"`

**go_back** [app/tool/browser_use_tool.py:243-245]()
- Navigates back in browser history
- Uses `context.go_back()`
- Returns: `"Navigated back"`

**web_search** [app/tool/browser_use_tool.py:251-268]()
- Executes web search via `web_search_tool`
- Navigates to first search result
- Returns: Search results with content
- Integration with `WebSearch` tool (see page 5.3)

Sources: [app/tool/browser_use_tool.py:233-268]()

### Element Interaction Actions

**click_element** [app/tool/browser_use_tool.py:271-283]()
- Retrieves element by index using `context.get_dom_element_by_index(index)`
- Clicks element via `context._click_element_node(element)`
- Handles download triggers, returning download path if applicable
- Returns: `"Clicked element at index {index}"` (+ download info if present)

**input_text** [app/tool/browser_use_tool.py:285-296]()
- Retrieves element by index
- Inputs text using `context._input_text_element_node(element, text)`
- Returns: `"Input '{text}' into element at index {index}"`

**send_keys** [app/tool/browser_use_tool.py:325-332]()
- Sends keyboard input to the current page
- Uses `page.keyboard.press(keys)`
- Supports special keys (Enter, Tab, etc.)
- Returns: `"Sent keys: {keys}"`

Sources: [app/tool/browser_use_tool.py:271-332]()

### Scrolling Actions

**scroll_down / scroll_up** [app/tool/browser_use_tool.py:298-310]()
- Scrolls by specified pixel amount (or viewport height if not specified)
- Uses JavaScript execution: `window.scrollBy(0, {direction * amount})`
- Direction: +1 for down, -1 for up
- Returns: `"Scrolled {direction} by {amount} pixels"`

**scroll_to_text** [app/tool/browser_use_tool.py:312-323]()
- Locates text on page using `page.get_by_text(text, exact=False)`
- Scrolls element into view with `locator.scroll_into_view_if_needed()`
- Returns: `"Scrolled to text: '{text}'"` or error if text not found

Sources: [app/tool/browser_use_tool.py:298-323]()

### Dropdown Interaction

**get_dropdown_options** [app/tool/browser_use_tool.py:334-358]()
- Retrieves dropdown element by index
- Evaluates JavaScript to extract all options
- Returns: JSON array of options with text, value, and index

**select_dropdown_option** [app/tool/browser_use_tool.py:360-372]()
- Retrieves dropdown element by index
- Selects option by label text using `page.select_option(element.xpath, label=text)`
- Returns: `"Selected option '{text}' from dropdown at index {index}"`

Sources: [app/tool/browser_use_tool.py:334-372]()

### Tab Management

**switch_tab** [app/tool/browser_use_tool.py:447-455]()
- Switches to tab by ID using `context.switch_to_tab(tab_id)`
- Waits for page load state
- Returns: `"Switched to tab {tab_id}"`

**open_tab** [app/tool/browser_use_tool.py:457-461]()
- Opens new tab with URL using `context.create_new_tab(url)`
- Returns: `"Opened new tab with {url}"`

**close_tab** [app/tool/browser_use_tool.py:463-465]()
- Closes current tab using `context.close_current_tab()`
- Returns: `"Closed current tab"`

Sources: [app/tool/browser_use_tool.py:447-465]()

## Content Extraction with LLM

The `extract_content` action [app/tool/browser_use_tool.py:375-444]() implements intelligent content extraction using LLM-based analysis.

**Content Extraction Workflow**

```mermaid
graph TB
    extract_content["extract_content action<br/>Parameters: goal"]
    page_content["page.content()<br/>Get HTML"]
    markdownify["markdownify.markdownify()<br/>HTML to Markdown"]
    truncate["content[:max_content_length]<br/>Limit to 2000 chars"]
    prompt["Construct extraction prompt<br/>with goal + content"]
    llm_ask_tool["llm.ask_tool()<br/>Function calling"]
    function_schema["extract_content function<br/>Schema definition"]
    parse_response["Parse tool_calls[0]<br/>Extract JSON arguments"]
    tool_result["ToolResult<br/>extracted_content"]
    
    extract_content --> page_content
    page_content --> markdownify
    markdownify --> truncate
    truncate --> prompt
    prompt --> llm_ask_tool
    function_schema --> llm_ask_tool
    llm_ask_tool --> parse_response
    parse_response --> tool_result
```

The extraction process [app/tool/browser_use_tool.py:375-444]():

1. **Content Conversion**: Converts page HTML to markdown using `markdownify` library
2. **Content Truncation**: Limits content to `max_content_length` from config (default 2000 characters) [app/tool/browser_use_tool.py:228-230]()
3. **Prompt Construction**: Creates extraction prompt with goal and page content [app/tool/browser_use_tool.py:386-392]()
4. **Function Schema**: Defines `extract_content` function with structured output schema [app/tool/browser_use_tool.py:396-428]()
5. **LLM Invocation**: Calls `llm.ask_tool()` with `tool_choice="required"` [app/tool/browser_use_tool.py:431-435]()
6. **Response Parsing**: Extracts `extracted_content` from function call arguments [app/tool/browser_use_tool.py:437-442]()

The function schema defines:
- `extracted_content.text`: Main extracted text content
- `extracted_content.metadata.source`: Source attribution information

Sources: [app/tool/browser_use_tool.py:375-444]()

## State Management

The `get_current_state` method [app/tool/browser_use_tool.py:479-539]() captures comprehensive browser state for context-aware agent decisions.

**State Capture Process**

```mermaid
graph TB
    get_current_state["get_current_state(context)<br/>State capture method"]
    context_state["context.get_state()<br/>Get browser state"]
    viewport_calc["Calculate viewport_height<br/>From state or config"]
    page_screenshot["page.screenshot()<br/>Full page JPEG"]
    base64_encode["base64.b64encode()<br/>Encode screenshot"]
    
    subgraph "State Dictionary"
        url_field["url: Current page URL"]
        title_field["title: Page title"]
        tabs_field["tabs: Tab metadata array"]
        help_field["help: Index usage instructions"]
        elements_field["interactive_elements:<br/>Clickable element tree"]
        scroll_field["scroll_info: pixels_above,<br/>pixels_below, total_height"]
        viewport_field["viewport_height: Window height"]
    end
    
    get_current_state --> context_state
    context_state --> viewport_calc
    get_current_state --> page_screenshot
    page_screenshot --> base64_encode
    
    context_state --> url_field
    context_state --> title_field
    context_state --> tabs_field
    context_state --> help_field
    context_state --> elements_field
    context_state --> scroll_field
    viewport_calc --> viewport_field
    
    url_field --> json_output["json.dumps(state_info)<br/>JSON string"]
    base64_encode --> tool_result["ToolResult(output, base64_image)<br/>Return object"]
    json_output --> tool_result
```

**State Information Structure** [app/tool/browser_use_tool.py:514-532]()

| Field | Type | Description |
|-------|------|-------------|
| `url` | `str` | Current page URL |
| `title` | `str` | Page title |
| `tabs` | `List[dict]` | Available tabs with metadata |
| `help` | `str` | Explanation of element indices |
| `interactive_elements` | `str` | Tree of clickable elements with indices |
| `scroll_info.pixels_above` | `int` | Pixels scrolled above viewport |
| `scroll_info.pixels_below` | `int` | Pixels remaining below viewport |
| `scroll_info.total_height` | `int` | Total page height |
| `viewport_height` | `int` | Browser window height |

The interactive elements tree [app/tool/browser_use_tool.py:520-522]() uses `state.element_tree.clickable_elements_to_string()` to generate a numbered list of clickable elements with their attributes (type, text, href, etc.). The help text [app/tool/browser_use_tool.py:518]() explains: `"[0], [1], [2], etc., represent clickable indices corresponding to the elements listed."`.

The screenshot [app/tool/browser_use_tool.py:507-511]() is captured as:
- Full page screenshot with `full_page=True`
- JPEG format with 100% quality for vision model consumption
- Base64-encoded for inclusion in `ToolResult.base64_image`

Sources: [app/tool/browser_use_tool.py:479-539]()

## BrowserContextHelper Integration

The `BrowserContextHelper` class [app/agent/browser.py:19-85]() provides browser state integration for agents, particularly the `BrowserAgent` and `Manus` agent.

**BrowserContextHelper Methods**

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_browser_state()` | Retrieves current browser state | `Optional[dict]` |
| `format_next_step_prompt()` | Formats prompt with browser context | `str` |
| `cleanup_browser()` | Cleans up browser resources | `None` |

The helper [app/agent/browser.py:24-45]():
1. Retrieves browser tool from agent's `available_tools`
2. Calls `browser_tool.get_current_state()`
3. Stores base64 screenshot in `_current_base64_image`
4. Parses JSON state output into dictionary

The `format_next_step_prompt` method [app/agent/browser.py:47-79]():
1. Gets browser state via `get_browser_state()`
2. Extracts URL, title, tabs, and scroll information
3. Adds screenshot as user message to agent memory if available
4. Formats browser-specific prompt with context placeholders

The `Manus` agent uses this helper [app/agent/manus.py:140-165]():
- Detects browser usage in recent messages
- Dynamically switches to browser-aware prompt
- Restores original prompt after thinking

Sources: [app/agent/browser.py:19-85](), [app/agent/manus.py:140-165]()

## Concurrency and Thread Safety

The `BrowserUseTool` uses an `asyncio.Lock` [app/tool/browser_use_tool.py:124]() to prevent concurrent browser operations. All actions in the `execute` method [app/tool/browser_use_tool.py:223]() acquire this lock:

```python
async with self.lock:
    # All browser operations
```

This ensures:
- Sequential action execution within a tool instance
- No race conditions when multiple tool calls occur
- Thread-safe browser state access

Sources: [app/tool/browser_use_tool.py:124](), [app/tool/browser_use_tool.py:223]()

## Resource Management and Cleanup

Both browser automation tools implement comprehensive resource management to prevent memory leaks and ensure proper cleanup of browser sessions.

### Cleanup Implementation

The `BrowserUseTool` cleanup process [app/tool/browser_use_tool.py:541-560]():
- Closes browser context and DOM service
- Terminates browser instance
- Implements `__del__` method for automatic cleanup
- Handles both sync and async cleanup scenarios

The `SandboxBrowserTool` relies on sandbox lifecycle management and doesn't require explicit browser cleanup since browser instances are managed within the sandbox environment.

Sources: [app/tool/browser_use_tool.py:541-560]()

---

# Page: Web Search and Crawling

# Web Search and Crawling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [app/tool/__init__.py](app/tool/__init__.py)
- [app/tool/crawl4ai.py](app/tool/crawl4ai.py)
- [app/tool/search/__init__.py](app/tool/search/__init__.py)
- [app/tool/search/baidu_search.py](app/tool/search/baidu_search.py)
- [app/tool/search/base.py](app/tool/search/base.py)
- [app/tool/search/bing_search.py](app/tool/search/bing_search.py)
- [app/tool/search/duckduckgo_search.py](app/tool/search/duckduckgo_search.py)
- [app/tool/search/google_search.py](app/tool/search/google_search.py)
- [app/tool/web_search.py](app/tool/web_search.py)

</details>



This document covers the web information retrieval capabilities provided by OpenManus through two complementary tools: `WebSearch` for multi-engine search with automatic fallback, and `Crawl4aiTool` for AI-optimized web content extraction. For broader tool integration patterns, see page 5.1. For browser-based web automation, see page 5.2.

## Overview

OpenManus provides two approaches to web information retrieval:

| Tool | Purpose | Best For | Output Format |
|------|---------|----------|---------------|
| `WebSearch` | Multi-engine search with fallback | Finding URLs and snippets | Structured SearchResponse |
| `Crawl4aiTool` | AI-optimized content extraction | Extracting full page content | Clean markdown |

Sources: [app/tool/web_search.py:156-199](), [app/tool/crawl4ai.py:16-63]()

## Purpose and Architecture

The `WebSearch` tool implements a robust web search system that can query multiple search engines with automatic fallback when engines fail. It provides structured search results with optional content extraction and retry mechanisms for reliability.

The system consists of four main components:

#### WebSearch Architecture
```mermaid
graph TB
    subgraph "Tool Layer"
        WebSearch["WebSearch<br/>(BaseTool)"]
        WebContentFetcher["WebContentFetcher"]
    end
    
    subgraph "Search Engine Registry"
        _search_engine["_search_engine dict"]
        GoogleSearchEngine["GoogleSearchEngine"]
        BingSearchEngine["BingSearchEngine"] 
        DuckDuckGoSearchEngine["DuckDuckGoSearchEngine"]
        BaiduSearchEngine["BaiduSearchEngine"]
    end
    
    subgraph "Response Models"
        SearchResult["SearchResult"]
        SearchResponse["SearchResponse<br/>(extends ToolResult)"]
        SearchMetadata["SearchMetadata"]
    end
    
    subgraph "External Services"
        GoogleAPI["Google Search API"]
        BingWeb["Bing Web Interface"]
        DuckDuckGoAPI["DuckDuckGo API"]
        BaiduWeb["Baidu Web Interface"]
    end
    
    WebSearch --> WebContentFetcher
    WebSearch --> _search_engine
    _search_engine --> GoogleSearchEngine
    _search_engine --> BingSearchEngine
    _search_engine --> DuckDuckGoSearchEngine
    _search_engine --> BaiduSearchEngine
    
    GoogleSearchEngine --> GoogleAPI
    BingSearchEngine --> BingWeb
    DuckDuckGoSearchEngine --> DuckDuckGoAPI
    BaiduSearchEngine --> BaiduWeb
    
    WebSearch --> SearchResponse
    SearchResponse --> SearchResult
    SearchResponse --> SearchMetadata
```

Sources: [app/tool/web_search.py:193-198](), [app/tool/web_search.py:22-104](), [app/tool/search/__init__.py:1-14]()

## Search Engine Implementations

The system supports four search engines, each implementing the `WebSearchEngine` base interface. The engines are tried in a configurable order with automatic fallback when one fails.

### Engine Selection and Fallback

The engine selection follows a priority-based approach:

#### Engine Selection Flow
```mermaid
flowchart TD
    Start["execute(query)"] --> GetOrder["_get_engine_order()"]
    GetOrder --> Primary["Try Primary Engine<br/>(config.search_config.engine)"]
    Primary --> Success1{"Success?"}
    Success1 -->|"Yes"| Return1["Return SearchResults"]
    Success1 -->|"No"| Fallback["Try Fallback Engines<br/>(config.search_config.fallback_engines)"]
    Fallback --> Success2{"Success?"}
    Success2 -->|"Yes"| Return2["Return SearchResults"]
    Success2 -->|"No"| Remaining["Try Remaining Engines<br/>(from _search_engine dict)"]
    Remaining --> Success3{"Success?"}
    Success3 -->|"Yes"| Return3["Return SearchResults"]
    Success3 -->|"No"| Retry["All Failed - Wait retry_delay<br/>(up to max_retries)"]
    Retry --> MoreRetries{"More retries?"}
    MoreRetries -->|"Yes"| Primary
    MoreRetries -->|"No"| Error["Return SearchResponse<br/>(with error)"]
```

Sources: [app/tool/web_search.py:360-385](), [app/tool/web_search.py:290-327](), [app/tool/web_search.py:252-288]()

### Engine Implementations

Each search engine implements the `perform_search` method:

| Engine | Implementation | API Type | Features |
|--------|---------------|----------|----------|
| `GoogleSearchEngine` | API-based | REST API | Rate limiting, quota management |
| `BingSearchEngine` | Web scraping | HTML parsing | User agent rotation, pagination |
| `DuckDuckGoSearchEngine` | API-based | JSON API | Privacy-focused, no tracking |
| `BaiduSearchEngine` | Web scraping | HTML parsing | Chinese language support |

The `BingSearchEngine` demonstrates the web scraping approach:

```mermaid
sequenceDiagram
    participant BS as BingSearchEngine
    participant Session as requests.Session
    participant Bing as Bing Website
    participant Parser as BeautifulSoup
    
    BS->>Session: GET search URL with headers
    Session->>Bing: HTTP request with User-Agent
    Bing->>Session: HTML response
    Session->>BS: Raw HTML
    BS->>Parser: Parse HTML content
    Parser->>BS: Structured DOM
    BS->>BS: Extract li.b_algo elements
    BS->>BS: Parse title, URL, description
    BS->>BS: Build SearchItem list
```

Sources: [app/tool/search/bing_search.py:77-134](), [app/tool/search/bing_search.py:136-144]()

## Data Models and Response Structure

The search system uses structured data models to ensure consistent responses:

### Core Models

The `SearchResult` model represents individual search results:

```python
# From app/tool/web_search.py:22-41
class SearchResult(BaseModel):
    position: int           # Position in search results
    url: str               # URL of the search result  
    title: str             # Title of the search result
    description: str       # Description or snippet
    source: str           # The search engine that provided this result
    raw_content: Optional[str]  # Raw content from the page if fetched
```

The `SearchResponse` extends `ToolResult` and includes validation:

```mermaid
classDiagram
    class ToolResult {
        +status: str
        +output: str
        +error: Optional[str]
    }
    
    class SearchResponse {
        +query: str
        +results: List[SearchResult]
        +metadata: Optional[SearchMetadata]
        +populate_output() SearchResponse
    }
    
    class SearchResult {
        +position: int
        +url: str
        +title: str
        +description: str
        +source: str
        +raw_content: Optional[str]
    }
    
    class SearchMetadata {
        +total_results: int
        +language: str
        +country: str
    }
    
    ToolResult <|-- SearchResponse
    SearchResponse --> SearchResult
    SearchResponse --> SearchMetadata
```

Sources: [app/tool/web_search.py:22-104](), [app/tool/web_search.py:43-51]()

## Content Fetching and Extraction

The `WebContentFetcher` class provides optional content extraction from search result pages:

### Content Fetching Process

```mermaid
sequenceDiagram
    participant WS as WebSearch
    participant WCF as WebContentFetcher
    participant Site as Target Website
    participant BS as BeautifulSoup
    
    WS->>WCF: fetch_content(url, timeout=10)
    WCF->>Site: GET request with User-Agent
    Site->>WCF: HTML response
    WCF->>BS: Parse HTML content
    BS->>WCF: Structured DOM
    WCF->>WCF: Remove script, style, header, footer, nav
    WCF->>WCF: Extract text content
    WCF->>WCF: Clean whitespace, limit to 10KB
    WCF->>WS: Extracted text content
```

The content fetcher implements several safety measures:

- **Timeout management**: 10-second default timeout for requests
- **Content filtering**: Removes scripts, styles, navigation elements  
- **Size limiting**: Truncates content to 10KB maximum
- **Error handling**: Returns `None` on failures with logging

Sources: [app/tool/web_search.py:106-154](), [app/tool/web_search.py:329-358]()

## Retry and Error Handling

The search system implements multiple layers of error handling:

### Retry Strategy

```mermaid
graph TB
    subgraph "Engine Level Retries"
        EngineRetry["@retry decorator<br/>stop_after_attempt(3)<br/>wait_exponential(1-10s)"]
    end
    
    subgraph "System Level Retries"
        SystemRetry["Configurable max_retries<br/>retry_delay from config<br/>All engines failed scenario"]
    end
    
    subgraph "Fallback Strategy"
        Primary["Primary Engine"] --> Fallback1["Fallback Engine 1"]
        Fallback1 --> Fallback2["Fallback Engine 2"]
        Fallback2 --> Remaining["Remaining Engines"]
    end
    
    EngineRetry --> Primary
    SystemRetry --> Primary
```

### Configuration Integration

The retry behavior is controlled by configuration settings:

```python
# Configuration values from config.search_config
retry_delay = config.search_config.retry_delay or 60    # Seconds between system retries
max_retries = config.search_config.max_retries or 3     # Maximum system retry attempts
engine = config.search_config.engine or "google"       # Preferred engine
fallback_engines = config.search_config.fallback_engines  # Fallback engine list
```

Sources: [app/tool/web_search.py:387-408](), [app/tool/web_search.py:252-288]()

## Tool Integration

The `WebSearch` class extends `BaseTool` and integrates with the broader tool ecosystem:

### Tool Definition

```python
# Tool parameters from app/tool/web_search.py:163-192
parameters = {
    "query": str,              # Required: search query
    "num_results": int,        # Optional: number of results (default: 5)
    "lang": str,              # Optional: language code (default: "en") 
    "country": str,           # Optional: country code (default: "us")
    "fetch_content": bool     # Optional: fetch page content (default: False)
}
```

### Execution Flow

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant TC as ToolCollection
    participant WS as WebSearch
    participant Engines as Search Engines
    participant WCF as WebContentFetcher
    
    Agent->>TC: Call web_search tool
    TC->>WS: execute(query, num_results, ...)
    WS->>WS: Get configuration settings
    WS->>Engines: Try engines in order
    Engines->>WS: Return SearchItems
    WS->>WS: Convert to SearchResults
    alt fetch_content=True
        WS->>WCF: Fetch content for each result
        WCF->>WS: Return content-enhanced results
    end
    WS->>TC: Return SearchResponse
    TC->>Agent: Return formatted results
```

The tool returns structured output that includes search results with metadata, making it easy for AI agents to process and understand the search results.

Sources: [app/tool/web_search.py:156-199](), [app/tool/web_search.py:201-288]()

---

# Page: Python Execution Tools

# 5.4 Python Execution Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/tool/browser_use_tool.py](app/tool/browser_use_tool.py)
- [app/tool/chart_visualization/python_execute.py](app/tool/chart_visualization/python_execute.py)
- [app/tool/python_execute.py](app/tool/python_execute.py)

</details>



The Python execution tools provide secure and controlled execution of Python code for data processing, analysis, and general computation tasks. The framework implements two tools: `PythonExecute` for general code execution and `NormalPythonExecute` for data analysis workflows.

For information about data visualization tools that work with Python execution, see page 5.5. For details about shell and command execution, see page 5.6.

## Overview

The Python execution system consists of two tools that inherit from `BaseTool`:

| Tool | Class | Location | Purpose |
|------|-------|----------|---------|
| `python_execute` | `PythonExecute` | [app/tool/python_execute.py]() | General Python code execution |
| `python_execute` | `NormalPythonExecute` | [app/tool/chart_visualization/python_execute.py]() | Data analysis and reporting |

Both tools provide:
- **Process isolation** via `multiprocessing.Process`
- **Timeout protection** with configurable timeouts
- **Output capture** using `StringIO` redirection
- **Restricted execution** through controlled `safe_globals`

**Sources:** [app/tool/python_execute.py:9-23](), [app/tool/chart_visualization/python_execute.py:5-33]()

## Tool Class Hierarchy

```mermaid
graph TB
    BaseTool["BaseTool"]
    PythonExecute["PythonExecute<br/>python_execute.py:9"]
    NormalPythonExecute["NormalPythonExecute<br/>chart_visualization/python_execute.py:5"]
    
    BaseTool -->|"inherits"| PythonExecute
    PythonExecute -->|"inherits"| NormalPythonExecute
    
    PythonExecute -->|"uses"| MultiProc["multiprocessing.Process:61-64"]
    PythonExecute -->|"uses"| SafeGlobals["safe_globals dict:57-60"]
    PythonExecute -->|"uses"| StringIO["StringIO:28-29"]
    
    NormalPythonExecute -->|"reads"| Config["config.workspace_root:28"]
```

**Sources:** [app/tool/python_execute.py:9-76](), [app/tool/chart_visualization/python_execute.py:1-37]()

## PythonExecute Base Tool

The `PythonExecute` class ([app/tool/python_execute.py:9]()) provides core Python code execution with safety mechanisms.

### Tool Schema

```python
name = "python_execute"
description = "Executes Python code string. Note: Only print outputs are visible..."
parameters = {
    "type": "object",
    "properties": {
        "code": {"type": "string", "description": "The Python code to execute."}
    },
    "required": ["code"]
}
```

### Implementation Details

| Component | Implementation | Location |
|-----------|----------------|----------|
| Tool class | `PythonExecute(BaseTool)` | [app/tool/python_execute.py:9]() |
| Execution method | `execute(code, timeout=5)` | [app/tool/python_execute.py:39-75]() |
| Code runner | `_run_code(code, result_dict, safe_globals)` | [app/tool/python_execute.py:25-37]() |
| Output capture | `sys.stdout = StringIO()` | [app/tool/python_execute.py:28-29]() |
| Process isolation | `multiprocessing.Process` | [app/tool/python_execute.py:61-64]() |
| Timeout handling | `proc.join(timeout)` + `proc.terminate()` | [app/tool/python_execute.py:65-70]() |

**Sources:** [app/tool/python_execute.py:9-76]()

### Execution Flow: PythonExecute.execute()

```mermaid
sequenceDiagram
    participant Agent
    participant PythonExecute
    participant Manager["multiprocessing.Manager:55"]
    participant Process["multiprocessing.Process:61-64"]
    participant RunCode["_run_code:25-37"]
    
    Agent->>PythonExecute: "execute(code, timeout=5)"
    PythonExecute->>Manager: "manager.dict()"
    Note over Manager: "Shared result_dict:56"
    
    PythonExecute->>PythonExecute: "Create safe_globals:57-60"
    PythonExecute->>Process: "Process(target=_run_code):61-63"
    PythonExecute->>Process: "start():64"
    
    Process->>RunCode: "_run_code(code, result_dict, safe_globals)"
    RunCode->>RunCode: "sys.stdout = StringIO():28-29"
    RunCode->>RunCode: "exec(code, safe_globals):30"
    RunCode->>Manager: "result_dict['observation']:31"
    RunCode->>Manager: "result_dict['success']:32"
    
    PythonExecute->>Process: "join(timeout):65"
    
    alt "Completes within timeout"
        Process-->>PythonExecute: "process exits"
        PythonExecute-->>Agent: "dict(result):75"
    else "Exceeds timeout"
        PythonExecute->>Process: "terminate():69"
        PythonExecute-->>Agent: "timeout error:71-74"
    end
```

**Sources:** [app/tool/python_execute.py:25-75]()

## NormalPythonExecute Data Analysis Tool

The `NormalPythonExecute` class ([app/tool/chart_visualization/python_execute.py:5]()) extends `PythonExecute` with data analysis-specific parameters and workspace integration.

### Tool Schema

```python
name = "python_execute"  # Same name as base, used in different contexts
description = "Execute Python code for in-depth data analysis / data report..."
parameters = {
    "type": "object",
    "properties": {
        "code_type": {
            "type": "string",
            "enum": ["process", "report", "others"],
            "default": "process"
        },
        "code": {
            "type": "string",
            "description": "Python code to execute. Note: ... save it in workspace directory: {config.workspace_root}"
        }
    },
    "required": ["code"]
}
```

### Enhanced Parameters

| Parameter | Type | Values | Purpose |
|-----------|------|--------|---------|
| `code_type` | enum | `"process"`, `"report"`, `"others"` | Categorizes analysis type |
| `code` | string | Python code | Code with workspace path injection |

### Workspace Integration

The tool integrates with the configuration system ([app/config.py]()) to provide file system access:

```python
# From app/tool/chart_visualization/python_execute.py:28
"description": "...Save any report / processed files in workspace directory: {directory}".format(
    directory=config.workspace_root
)
```

The `execute()` method ([app/tool/chart_visualization/python_execute.py:35-36]()) passes the `code_type` parameter but delegates to the parent `PythonExecute.execute()`.

**Sources:** [app/tool/chart_visualization/python_execute.py:5-37](), [app/config.py]()

### Data Analysis Guidelines

The tool provides structured guidance for data analysis tasks (embedded in parameter descriptions):

| Guideline | Requirement |
|-----------|-------------|
| Report structure | Dataset overview, column details, statistics, insights |
| Output visibility | Use `print()` for all outputs |
| File persistence | Save reports/files in `config.workspace_root` |
| Report content | Include analysis process and data visualizations |
| Workflow | Support step-by-step analysis from summary to in-depth |

**Sources:** [app/tool/chart_visualization/python_execute.py:21-29]()

## Safety and Security Mechanisms

### Process Isolation Implementation

```mermaid
graph TB
    Execute["PythonExecute.execute():39"]
    
    Execute -->|"1"| Manager["multiprocessing.Manager():55"]
    Execute -->|"2"| SafeGlobals["Create safe_globals:57-60"]
    Execute -->|"3"| CreateProc["multiprocessing.Process():61-63"]
    
    CreateProc -->|"target"| RunCode["_run_code():25"]
    CreateProc -->|"args"| Args["code, result_dict, safe_globals"]
    
    Execute -->|"4"| Start["proc.start():64"]
    Execute -->|"5"| Join["proc.join(timeout):65"]
    
    Join --> CheckAlive{"proc.is_alive():68"}
    CheckAlive -->|"True"| Terminate["proc.terminate():69"]
    CheckAlive -->|"False"| Return["dict(result):75"]
    
    Terminate --> TimeoutErr["return timeout error:71-74"]
```

### Security Layers

| Layer | Implementation | Location |
|-------|----------------|----------|
| Process isolation | `multiprocessing.Process` creates separate OS process | [app/tool/python_execute.py:61-64]() |
| Namespace restriction | `safe_globals` limits available builtins | [app/tool/python_execute.py:57-60]() |
| Timeout enforcement | `proc.join(timeout)` + `proc.terminate()` | [app/tool/python_execute.py:65-70]() |
| Exception capture | `try/except` in `_run_code()` | [app/tool/python_execute.py:27-35]() |
| Output isolation | `sys.stdout` redirection to `StringIO` | [app/tool/python_execute.py:28-29]() |

### Return Values

All execution paths return a dictionary:

```python
# Success case
{"observation": "captured output", "success": True}

# Exception case (from _run_code)
{"observation": "error message", "success": False}

# Timeout case (from execute)
{"observation": "Execution timeout after X seconds", "success": False}
```

**Sources:** [app/tool/python_execute.py:25-75]()

## Integration with Tool Ecosystem

The Python execution tools integrate with the broader OpenManus tool ecosystem through the `BaseTool` interface and are commonly used by:

- **Data Analysis Agent**: Uses `NormalPythonExecute` for data processing workflows
- **General Purpose Agents**: Use `PythonExecute` for computational tasks
- **Data Visualization Pipeline**: Python execution prepares data for visualization tools

### Common Usage Patterns

| Use Case | Tool | Typical Code Types |
|----------|------| ------------------|
| Data Processing | `NormalPythonExecute` | Pandas operations, data cleaning, statistics |
| Report Generation | `NormalPythonExecute` | Analysis summaries, insights, conclusions |
| General Computation | `PythonExecute` | Mathematical calculations, algorithms |
| Data Preparation | `NormalPythonExecute` | File processing, format conversion |

**Sources:** [app/tool/python_execute.py:9-23](), [app/tool/chart_visualization/python_execute.py:5-33]()

---

# Page: Data Visualization Pipeline

# Data Visualization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [app/agent/data_analysis.py](app/agent/data_analysis.py)
- [app/prompt/planning.py](app/prompt/planning.py)
- [app/prompt/visualization.py](app/prompt/visualization.py)
- [app/tool/chart_visualization/README_ja.md](app/tool/chart_visualization/README_ja.md)
- [app/tool/chart_visualization/README_ko.md](app/tool/chart_visualization/README_ko.md)
- [app/tool/chart_visualization/__init__.py](app/tool/chart_visualization/__init__.py)
- [app/tool/chart_visualization/chart_prepare.py](app/tool/chart_visualization/chart_prepare.py)
- [app/tool/chart_visualization/data_visualization.py](app/tool/chart_visualization/data_visualization.py)
- [app/tool/chart_visualization/src/chartVisualize.ts](app/tool/chart_visualization/src/chartVisualize.ts)
- [run_flow.py](run_flow.py)

</details>



## Purpose and Scope

This document details the three-stage data visualization pipeline in OpenManus, which transforms raw data into interactive charts with AI-generated insights. The pipeline bridges Python data processing with TypeScript-based chart generation using the VMind and VChart libraries.

For information about the DataAnalysis agent that orchestrates this pipeline, see [Data Analysis Agent](#3.4). For general Python execution tools, see [Python Execution Tools](#5.4).

## Pipeline Architecture

The data visualization pipeline consists of three sequential stages, each implemented as a separate tool:

```mermaid
graph TB
    subgraph "Stage 1: Data Processing"
        NPE["NormalPythonExecute<br/>Python Code Execution"]
        RawData["Raw Data<br/>(CSV, Excel, etc.)"]
        ProcessedData["Processed Data<br/>(intermediate files)"]
    end
    
    subgraph "Stage 2: Visualization Preparation"
        VP["VisualizationPrepare<br/>Extends NormalPythonExecute"]
        CSV["Clean CSV Files<br/>(visualization data)"]
        JSON["JSON Metadata<br/>{csvFilePath, chartTitle}"]
    end
    
    subgraph "Stage 3: Chart Generation"
        DV["DataVisualization<br/>Python Tool"]
        NodeProcess["Node.js Subprocess<br/>chartVisualize.ts"]
        VMind["VMind Library<br/>LLM-based chart specs"]
        VChart["VChart Library<br/>Chart rendering"]
        Puppeteer["Puppeteer<br/>PNG generation"]
    end
    
    subgraph "Output Artifacts"
        SpecJSON["spec.json<br/>Chart specification"]
        ChartPNG["chart.png<br/>or chart.html"]
        InsightsMD["insights.md<br/>Data insights"]
    end
    
    RawData --> NPE
    NPE --> ProcessedData
    ProcessedData --> VP
    VP --> CSV
    VP --> JSON
    JSON --> DV
    CSV --> DV
    DV -->|spawns| NodeProcess
    NodeProcess --> VMind
    VMind --> VChart
    VChart --> Puppeteer
    VChart --> ChartPNG
    NodeProcess --> SpecJSON
    NodeProcess --> InsightsMD
```

**Sources:** [app/agent/data_analysis.py:1-38](), [app/tool/chart_visualization/__init__.py:1-7]()

## Stage 1: Data Processing with NormalPythonExecute

The first stage uses `NormalPythonExecute` to process raw data files, perform transformations, and prepare data for visualization.

### NormalPythonExecute Tool

`NormalPythonExecute` extends the base `PythonExecute` tool and provides a sandboxed Python environment for data analysis tasks excluding visualization.

| Parameter | Type | Description |
|-----------|------|-------------|
| `code_type` | enum | `"process"` \| `"report"` \| `"others"` |
| `code` | string | Python code to execute |

**Typical usage in the pipeline:**
1. Load raw data files (CSV, Excel, JSON)
2. Clean and transform data
3. Generate statistical summaries
4. Save intermediate results to workspace

**Sources:** [app/tool/chart_visualization/python_execute.py](), [app/agent/data_analysis.py:32]()

## Stage 2: Visualization Preparation with VisualizationPrepare

The second stage prepares data specifically for visualization by creating clean CSV files and generating JSON metadata that describes what charts to create.

### VisualizationPrepare Tool

`VisualizationPrepare` extends `NormalPythonExecute` and has two operational modes:

#### Mode 1: Data to Chart Preparation

```mermaid
graph LR
    Input["Raw/Processed Data"] --> Code["Python Code<br/>in VisualizationPrepare"]
    Code --> CSV["Clean CSV<br/>(one per chart)"]
    Code --> Meta["JSON Metadata"]
    Meta --> Format["Format:<br/>{csvFilePath: str,<br/>chartTitle: str}[]"]
```

**JSON output format for visualization:**
```json
[
  {
    "csvFilePath": "workspace/sales_data.csv",
    "chartTitle": "Monthly Sales Trend"
  },
  {
    "csvFilePath": "workspace/product_distribution.csv",
    "chartTitle": "Product Category Distribution"
  }
]
```

#### Mode 2: Insight Annotation Preparation

This mode prepares to add AI-generated insights as annotations to existing charts:

```json
[
  {
    "chartPath": "chart_name.png",
    "insights_id": [1, 3, 5]
  }
]
```

### Tool Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `code_type` | enum | `"visualization"` \| `"insight"` |
| `code` | string | Python code that generates CSV files and JSON metadata |

**Required actions in the code:**
1. Generate one or more clean CSV files with visualization-ready data
2. Create descriptive chart titles for each dataset
3. Save metadata as JSON with UTF-8 encoding
4. Print the JSON file path for the agent to track

**Sources:** [app/tool/chart_visualization/chart_prepare.py:1-39]()

## Stage 3: Chart Generation with DataVisualization

The final stage takes the JSON metadata and generates actual chart visualizations by spawning a Node.js subprocess that uses the VMind and VChart libraries.

### DataVisualization Tool

```mermaid
graph TB
    DV["DataVisualization.execute()"]
    JSON["JSON Metadata File"]
    CSV["CSV Data Files"]
    
    subgraph "Python Process"
        Load["Load JSON config"]
        ReadCSV["Read CSV files"]
        Convert["Convert to dict format"]
        Spawn["asyncio.create_subprocess_exec"]
    end
    
    subgraph "Node.js Subprocess"
        TS["chartVisualize.ts"]
        ExecuteVM["executeVMind()"]
        GenChart["generateChart()"]
        VMindLib["VMind Library"]
        LLM["LLM API Call"]
        VChartLib["VChart Library"]
        Render["Puppeteer.launch()"]
    end
    
    subgraph "File System"
        Workspace["workspace/visualization/"]
        SpecFile["chart_name.json"]
        ChartFile["chart_name.png/html"]
        InsightFile["chart_name.md"]
    end
    
    JSON --> DV
    DV --> Load
    Load --> ReadCSV
    ReadCSV --> Convert
    CSV --> ReadCSV
    Convert --> Spawn
    Spawn -->|stdin: JSON params| TS
    TS --> ExecuteVM
    ExecuteVM --> GenChart
    GenChart --> VMindLib
    VMindLib --> LLM
    VMindLib --> VChartLib
    VChartLib --> Render
    Render --> ChartFile
    GenChart --> SpecFile
    GenChart --> InsightFile
    TS -->|stdout: JSON result| DV
    ChartFile --> Workspace
    SpecFile --> Workspace
    InsightFile --> Workspace
```

### Tool Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `json_path` | string | required | Path to JSON metadata file |
| `output_type` | enum | `"html"` | `"png"` \| `"html"` - output format |
| `tool_type` | enum | `"visualization"` | `"visualization"` \| `"insight"` |
| `language` | enum | `"en"` | `"en"` \| `"zh"` - insight language |

**Sources:** [app/tool/chart_visualization/data_visualization.py:15-51]()

### Visualization Mode Workflow

The visualization mode orchestrates multiple concurrent chart generations:

1. **Load JSON metadata** - Parse the JSON file from VisualizationPrepare
2. **Read CSV files** - Load each CSV file referenced in the metadata
3. **Convert to JSON** - Transform pandas DataFrames to JSON records format
4. **Spawn Node.js processes** - Create one subprocess per chart using `asyncio.gather()`
5. **Collect results** - Aggregate chart paths, errors, and insights

**Key implementation details:**

```python
# Multiple charts are processed concurrently
tasks = [
    self.invoke_vmind(
        dict_data=item["dict_data"],
        chart_description=item["chartTitle"],
        file_name=item["file_name"],
        output_type=output_type,
        task_type="visualization",
        language=language,
    )
    for item in data_list
]
results = await asyncio.gather(*tasks)
```

**Sources:** [app/tool/chart_visualization/data_visualization.py:94-146]()

### Insight Mode Workflow

The insight mode adds AI-generated data insights as annotations to existing charts:

1. **Load chart specifications** - Read existing `spec.json` files
2. **Filter insights** - Select specific insights by ID (1-indexed)
3. **Update charts** - Call VMind's `updateSpecByInsights()` to add annotations
4. **Re-render** - Generate updated chart files

**Sources:** [app/tool/chart_visualization/data_visualization.py:148-194]()

## Cross-Language Communication

The pipeline bridges Python and TypeScript through subprocess communication using JSON over stdin/stdout.

### Python to Node.js Interface

```mermaid
sequenceDiagram
    participant DV as DataVisualization
    participant Proc as asyncio.subprocess
    participant TS as chartVisualize.ts
    participant VMind as VMind Library
    
    DV->>Proc: create_subprocess_exec("npx", "ts-node", "src/chartVisualize.ts")
    DV->>Proc: stdin.write(JSON.dumps(vmind_params))
    Proc->>TS: JSON params via stdin
    TS->>TS: readStdin()
    TS->>TS: JSON.parse(input)
    TS->>VMind: generateChart(userPrompt, dataset, options)
    VMind-->>TS: {spec, chartType, error}
    TS->>TS: saveChartRes()
    TS->>TS: console.log(JSON.stringify(result))
    TS->>Proc: stdout: {"chart_path": "...", "insight_path": "..."}
    Proc-->>DV: stdout.decode("utf-8")
    DV->>DV: JSON.loads(stdout_str)
```

### VMind Parameters Structure

```typescript
interface VMindParams {
  llm_config: {
    base_url: string;    // LLM API endpoint
    model: string;       // Model name (e.g., "gpt-4o")
    api_key: string;     // API key
  };
  user_prompt: string;   // Chart description/title
  dataset: object[];     // Array of data records
  file_name: string;     // Base name for output files
  output_type: "png" | "html";
  task_type: "visualization" | "insight";
  directory: string;     // workspace_root path
  language: "en" | "zh"; // Insight language
  insights_id?: number[]; // For insight mode
}
```

**Sources:** [app/tool/chart_visualization/data_visualization.py:217-263](), [app/tool/chart_visualization/src/chartVisualize.ts:118-126]()

## VMind/VChart Integration

The TypeScript subprocess uses two key libraries from the VisActor ecosystem to generate intelligent charts.

### VMind Library

VMind is an AI-powered chart generation library that uses LLM calls to determine optimal chart types and configurations.

**Key functions in chartVisualize.ts:**

| Function | Purpose | Line Reference |
|----------|---------|----------------|
| `executeVMind()` | Main entry point, parses stdin and routes to chart generation | [324-372]() |
| `generateChart()` | Generates chart spec from data and prompt | [172-286]() |
| `updateChartWithInsight()` | Adds insights as annotations to existing charts | [288-322]() |

**Sources:** [app/tool/chart_visualization/src/chartVisualize.ts:1-373]()

### Chart Generation Process

```mermaid
graph TB
    VM["VMind Instance<br/>new VMind(llm_config)"]
    Dataset["JSON Dataset<br/>Array of records"]
    Prompt["User Prompt<br/>'Monthly sales trend'"]
    
    subgraph "VMind.generateChart()"
        Analyze["Analyze data structure"]
        LLMCall["LLM determines chart type"]
        SpecGen["Generate VChart spec"]
    end
    
    subgraph "Chart Insights"
        AlgoRun["Run insight algorithms:<br/>- OverallTrending<br/>- AbnormalTrend<br/>- PearsonCorrelation<br/>- ExtremeValue<br/>etc."]
        InsightLLM["LLM polishes insights"]
        SaveMD["Save to insights.md"]
    end
    
    subgraph "VChart Rendering"
        SpecJSON["spec.json<br/>Chart specification"]
        HTMLGen["getHtmlVChart()<br/>Generate HTML wrapper"]
        Puppet["puppeteer.launch()"]
        Canvas["Extract canvas"]
        PNG["chart.png"]
    end
    
    VM --> Analyze
    Dataset --> Analyze
    Prompt --> LLMCall
    Analyze --> LLMCall
    LLMCall --> SpecGen
    SpecGen --> SpecJSON
    SpecGen --> AlgoRun
    AlgoRun --> InsightLLM
    InsightLLM --> SaveMD
    
    SpecJSON --> HTMLGen
    HTMLGen --> Puppet
    Puppet --> Canvas
    Canvas --> PNG
```

**Chart type support:**
- Line charts
- Bar charts  
- Area charts
- Scatter plots
- Dual-axis charts
- Pie charts

**Insight algorithms (15 total):**

```typescript
enum AlgorithmType {
  OverallTrending = "overallTrend",
  AbnormalTrend = "abnormalTrend",
  PearsonCorrelation = "pearsonCorrelation",
  SpearmanCorrelation = "spearmanCorrelation",
  ExtremeValue = "extremeValue",
  MajorityValue = "majorityValue",
  StatisticsAbnormal = "statisticsAbnormal",
  StatisticsBase = "statisticsBase",
  DbscanOutlier = "dbscanOutlier",
  LOFOutlier = "lofOutlier",
  TurningPoint = "turningPoint",
  PageHinkley = "pageHinkley",
  DifferenceOutlier = "differenceOutlier",
  Volatility = "volatility",
}
```

**Sources:** [app/tool/chart_visualization/src/chartVisualize.ts:7-22](), [app/tool/chart_visualization/src/chartVisualize.ts:236-266]()

### VChart Rendering

VChart renders the chart specification to either PNG or HTML format.

**PNG Generation using Puppeteer:**

```typescript
const getBase64 = async (spec: any, width?: number, height?: number) => {
  spec.animation = false;
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  await page.setContent(getHtmlVChart(spec, width, height));
  
  const dataUrl = await page.evaluate(() => {
    const canvas = document.getElementById("chart-container")?.querySelector("canvas");
    return canvas?.toDataURL("image/png");
  });
  
  const base64Data = dataUrl.replace(/^data:image\/png;base64,/, "");
  await browser.close();
  return Buffer.from(base64Data, "base64");
};
```

**HTML Output:**
- Interactive charts with VChart's full feature set
- Embedded VChart library via CDN
- Self-contained single HTML file

**Sources:** [app/tool/chart_visualization/src/chartVisualize.ts:24-94]()

## Output Artifacts

Each chart generation produces three files in the `workspace/visualization/` directory:

### File Output Structure

```
workspace/
└── visualization/
    ├── chart_name.json          # VChart specification + insights
    ├── chart_name.png/.html     # Rendered chart
    └── chart_name.md            # Insight descriptions (optional)
```

### Specification File (spec.json)

Contains the complete VChart specification with embedded insights:

```json
{
  "type": "line",
  "data": [...],
  "title": { "text": "Monthly Sales Trend" },
  "xField": "month",
  "yField": "sales",
  "insights": [
    {
      "textContent": {
        "plainText": "Sales show an overall increasing trend..."
      },
      "algorithmType": "overallTrend",
      "score": 0.85
    }
  ]
}
```

### Insights File (insights.md)

Markdown-formatted data insights extracted from the chart:

```markdown
## Monthly Sales Trend Insights
1. Sales show an overall increasing trend with 23% growth
2. Abnormal spike detected in July (45% above average)
3. Strong positive correlation (r=0.91) with marketing spend
```

**Sources:** [app/tool/chart_visualization/src/chartVisualize.ts:127-145](), [app/tool/chart_visualization/src/chartVisualize.ts:147-170]()

## DataAnalysis Agent Integration

The `DataAnalysis` agent orchestrates the entire pipeline through its tool collection and specialized prompts.

### Agent Configuration

```python
class DataAnalysis(ToolCallAgent):
    name: str = "Data_Analysis"
    description: str = "An analytical agent that utilizes python and data visualization tools..."
    
    system_prompt: str = SYSTEM_PROMPT  # From app/prompt/visualization.py
    next_step_prompt: str = NEXT_STEP_PROMPT
    
    max_observe: int = 15000
    max_steps: int = 20
    
    available_tools: ToolCollection = Field(
        default_factory=lambda: ToolCollection(
            NormalPythonExecute(),
            VisualizationPrepare(),
            DataVisualization(),
            Terminate(),
        )
    )
```

### Agent Prompts

**System Prompt:**
```
You are an AI agent designed to data analysis / visualization task.
You have various tools at your disposal...
# Note:
1. The workspace directory is: {directory}; Read / write file in workspace
2. Generate analysis conclusion report in the end
```

**Next Step Prompt:**
```
Based on user needs, break down the problem and use different tools step by step...
# Note
1. Each step select the most appropriate tool proactively (ONLY ONE).
2. After using each tool, clearly explain the execution results and suggest next steps.
3. When observation with Error, review and fix it.
```

**Sources:** [app/agent/data_analysis.py:1-38](), [app/prompt/visualization.py:1-11]()

## Configuration and Dependencies

### Node.js Dependencies

The visualization pipeline requires Node.js 18+ and specific npm packages:

```json
{
  "dependencies": {
    "@visactor/vmind": "^x.x.x",
    "@visactor/vchart": "^x.x.x",
    "puppeteer": "^x.x.x"
  }
}
```

**Installation:**
```bash
cd app/tool/chart_visualization
npm install
```

### LLM Configuration

VMind uses the agent's LLM configuration by default. The `DataVisualization` tool initializes its own LLM instance:

```python
llm: LLM = Field(default_factory=LLM, description="Language model instance")

@model_validator(mode="after")
def initialize_llm(self):
    if self.llm is None or not isinstance(self.llm, LLM):
        self.llm = LLM(config_name=self.name.lower())
    return self
```

The LLM configuration is passed to VMind through the subprocess parameters:

```python
llm_config = {
    "base_url": self.llm.base_url,
    "model": self.llm.model,
    "api_key": self.llm.api_key,
}
```

**Sources:** [app/tool/chart_visualization/data_visualization.py:51-58](), [app/tool/chart_visualization/data_visualization.py:227-231]()

### Enabling in Multi-Agent Flow

The DataAnalysis agent is optional and must be enabled in configuration:

```toml
[runflow]
use_data_analysis_agent = true
```

**Sources:** [run_flow.py:11-16](), [README.md:142-149]()

## Error Handling

The pipeline includes comprehensive error handling at each stage:

| Stage | Error Type | Handling |
|-------|-----------|----------|
| Python execution | Code errors | Captured in stdout/stderr, returned to agent |
| CSV file access | File not found | Exception with clear path information |
| Node.js subprocess | Process failure | Capture stderr, return as error in result |
| VMind generation | LLM errors | Return `{error: "..."}` in JSON result |
| Chart rendering | Puppeteer errors | Caught and returned with error message |

**Error response format:**
```python
{
    "observation": "# Error chart generated\nError in file.csv: ...\n# Charts Generated Successfully\n...",
    "success": False
}
```

**Sources:** [app/tool/chart_visualization/data_visualization.py:127-146](), [app/tool/chart_visualization/data_visualization.py:254-263]()

---

# Page: File and Shell Tools

# File and Shell Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [app/agent/browser.py](app/agent/browser.py)
- [app/agent/manus.py](app/agent/manus.py)
- [app/agent/toolcall.py](app/agent/toolcall.py)
- [app/prompt/browser.py](app/prompt/browser.py)
- [app/prompt/manus.py](app/prompt/manus.py)
- [app/tool/__init__.py](app/tool/__init__.py)
- [app/tool/ask_human.py](app/tool/ask_human.py)
- [app/tool/crawl4ai.py](app/tool/crawl4ai.py)
- [app/tool/terminate.py](app/tool/terminate.py)

</details>



This page documents the utility tools in OpenManus that provide file manipulation, shell command execution, human interaction, and task control capabilities. These tools form the foundational layer of agent functionality alongside execution tools (see [Python Execution Tools](#5.4)) and web tools (see [Browser Automation Tools](#5.2), [Web Search and Crawling](#5.3)).

The tools covered here include:
- **StrReplaceEditor**: File editing via string replacement operations
- **Bash**: Shell command execution for system operations
- **AskHuman**: Interactive prompts for human input
- **Terminate**: Task completion signaling

For MCP-based remote tools, see [MCP Tools](#5.7). For sandbox-isolated versions of these tools, see [Sandbox Tools](#5.8).

---

## Tool Overview and Architecture

These utility tools extend `BaseTool` and are integrated into agents through `ToolCollection`. They provide essential capabilities for file system operations, command execution, and interaction control.

```mermaid
graph TB
    subgraph "Agent Integration"
        Manus["Manus Agent"]
        ToolCallAgent["ToolCallAgent"]
        TC["ToolCollection"]
    end
    
    subgraph "Utility Tools"
        BT["BaseTool<br/>(Abstract)"]
        SRE["StrReplaceEditor<br/>File editing"]
        Bash["Bash<br/>Shell commands"]
        AH["AskHuman<br/>User input"]
        Term["Terminate<br/>Task control"]
    end
    
    subgraph "Tool Parameters"
        SREParams["path: str<br/>old_str: str<br/>new_str: str<br/>insert_line: int"]
        BashParams["command: str<br/>working_dir: str"]
        AHParams["inquire: str"]
        TermParams["status: success|failure"]
    end
    
    ToolCallAgent --> Manus
    Manus --> TC
    TC --> SRE
    TC --> Bash
    TC --> AH
    TC --> Term
    
    BT <|-- SRE
    BT <|-- Bash
    BT <|-- AH
    BT <|-- Term
    
    SRE -.- SREParams
    Bash -.- BashParams
    AH -.- AHParams
    Term -.- TermParams
    
    Manus -.->|special_tool_names| Term
```

**Sources:** [app/agent/manus.py:1-166](), [app/tool/__init__.py:1-25]()

---

## StrReplaceEditor

The `StrReplaceEditor` tool provides file editing capabilities through string replacement and line insertion operations. This is the primary mechanism for code modification and file updates within OpenManus agents.

### Tool Definition

| Property | Value |
|----------|-------|
| **Name** | `str_replace_editor` |
| **Purpose** | Edit files via string replacement or line insertion |
| **Base Class** | `BaseTool` |
| **Location** | `app/tool/str_replace_editor.py` |

### Parameters

The tool accepts the following parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `path` | string | Yes | File path relative to workspace root |
| `old_str` | string | No | String to be replaced (for replacement mode) |
| `new_str` | string | No | Replacement string (for replacement mode) |
| `insert_line` | integer | No | Line number for insertion (for insertion mode) |

### Operation Modes

**Replacement Mode**: When `old_str` and `new_str` are provided, the tool searches for exact string matches and replaces them. This mode is used for precise code modifications.

**Insertion Mode**: When `insert_line` and `new_str` are provided, the tool inserts content at the specified line number. This is useful for adding new code blocks.

### Agent Integration

```mermaid
graph LR
    Agent["Manus Agent"] -->|tool_call| Execute["execute_tool()"]
    Execute --> SRE["StrReplaceEditor.execute()"]
    SRE --> FS["File System<br/>workspace/"]
    FS --> Result["ToolResult"]
    Result --> Memory["Agent Memory"]
```

The `StrReplaceEditor` is included in the `Manus` agent's default tool collection:

[app/agent/manus.py:34-42]()

**Sources:** [app/agent/manus.py:15-42](), [app/tool/__init__.py:7-24]()

---

## Bash

The `Bash` tool enables shell command execution for system operations, file management, and subprocess control. It provides a direct interface to the underlying operating system.

### Tool Definition

| Property | Value |
|----------|-------|
| **Name** | `bash` |
| **Purpose** | Execute shell commands and scripts |
| **Base Class** | `BaseTool` |
| **Location** | `app/tool/bash.py` |

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `command` | string | Yes | Shell command to execute |
| `working_dir` | string | No | Working directory for command execution |

### Security Considerations

The `Bash` tool executes commands with the permissions of the running process. It operates within the configured workspace directory to maintain isolation. For fully isolated execution, agents should use sandbox variants (see [Sandbox Tools](#5.8)).

### Common Use Cases

- **File Operations**: Creating directories, moving files, managing permissions
- **System Information**: Checking disk space, listing processes, reading system files
- **Build Operations**: Compiling code, running tests, package management
- **Process Control**: Starting/stopping services, monitoring processes

```mermaid
graph TD
    BashTool["Bash Tool"] --> Parse["Parse Parameters"]
    Parse --> Validate["Validate Command"]
    Validate --> SetWD["Set Working Directory"]
    SetWD --> Execute["subprocess.run()"]
    Execute --> Capture["Capture stdout/stderr"]
    Capture --> Format["Format Output"]
    Format --> Return["Return ToolResult"]
```

**Sources:** [app/tool/__init__.py:2-24]()

---

## AskHuman

The `AskHuman` tool provides a mechanism for agents to request input from human users when encountering situations requiring human judgment or information unavailable to the agent.

### Tool Definition

| Property | Value |
|----------|-------|
| **Name** | `ask_human` |
| **Purpose** | Request human input during task execution |
| **Base Class** | `BaseTool` |
| **Implementation** | `app/tool/ask_human.py` |

### Implementation

```python
class AskHuman(BaseTool):
    name: str = "ask_human"
    description: str = "Use this tool to ask human for help."
    
    async def execute(self, inquire: str) -> str:
        return input(f"""Bot: {inquire}\n\nYou: """).strip()
```

[app/tool/ask_human.py:4-22]()

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `inquire` | string | Yes | The question to ask the human user |

### Execution Flow

```mermaid
sequenceDiagram
    participant Agent
    participant AskHuman
    participant Terminal
    participant Human
    
    Agent->>AskHuman: execute(inquire="question")
    AskHuman->>Terminal: input("Bot: question\n\nYou: ")
    Terminal->>Human: Display prompt
    Human->>Terminal: Type response
    Terminal->>AskHuman: Return response string
    AskHuman->>Agent: Return response
    Agent->>Agent: Add to memory as ToolResult
```

### Agent Integration

The `AskHuman` tool is included in the `Manus` agent's default tool collection for general-purpose task handling:

[app/agent/manus.py:34-42]()

### Use Cases

- **Authentication**: Requesting credentials or API keys
- **Decision Points**: Asking for user preference between options
- **Clarification**: Seeking clarification on ambiguous task requirements
- **Approval**: Getting human approval before destructive operations
- **Information Gaps**: Obtaining information not accessible to the agent

**Sources:** [app/tool/ask_human.py:1-22](), [app/agent/manus.py:11-42]()

---

## Terminate

The `Terminate` tool signals task completion and controls agent execution lifecycle. It is classified as a "special tool" that triggers state transitions in the agent.

### Tool Definition

| Property | Value |
|----------|-------|
| **Name** | `terminate` |
| **Purpose** | Signal task completion and end agent execution |
| **Base Class** | `BaseTool` |
| **Implementation** | `app/tool/terminate.py` |
| **Special Tool** | Yes - triggers `AgentState.FINISHED` |

### Implementation

```python
class Terminate(BaseTool):
    name: str = "terminate"
    description: str = """Terminate the interaction when the request is met 
                          OR if the assistant cannot proceed further with the task.
                          When you have finished all the tasks, call this tool to end the work."""
    
    async def execute(self, status: str) -> str:
        return f"The interaction has been completed with status: {status}"
```

[app/tool/terminate.py:8-26]()

### Parameters

| Parameter | Type | Required | Values | Description |
|-----------|------|----------|--------|-------------|
| `status` | string | Yes | `success` \| `failure` | Final status of task execution |

### Special Tool Behavior

The `Terminate` tool is designated as a "special tool" in agent configurations. When executed, it triggers special handling in the `ToolCallAgent`:

```mermaid
graph TB
    Execute["execute_tool('terminate')"] --> Check["_is_special_tool()"]
    Check --> Handle["_handle_special_tool()"]
    Handle --> ShouldFinish["_should_finish_execution()"]
    ShouldFinish -->|returns True| SetState["state = AgentState.FINISHED"]
    SetState --> BreakLoop["Break think-act cycle"]
    BreakLoop --> Cleanup["cleanup()"]
    Cleanup --> Return["Return final result"]
```

[app/agent/toolcall.py:210-228]()

### Agent Configuration

Agents declare `Terminate` as a special tool:

```python
special_tool_names: list[str] = Field(default_factory=lambda: [Terminate().name])
```

[app/agent/manus.py:44]()

This configuration enables the agent to recognize when execution should terminate and transition to the `FINISHED` state.

### Termination Flow

```mermaid
sequenceDiagram
    participant LLM
    participant Agent
    participant ToolCallAgent
    participant Terminate
    
    LLM->>Agent: Return tool_calls=[Terminate]
    Agent->>ToolCallAgent: act()
    ToolCallAgent->>Terminate: execute(status="success")
    Terminate-->>ToolCallAgent: "Task completed"
    ToolCallAgent->>ToolCallAgent: _handle_special_tool()
    ToolCallAgent->>ToolCallAgent: state = FINISHED
    ToolCallAgent->>ToolCallAgent: cleanup()
    ToolCallAgent-->>Agent: Final result
```

**Sources:** [app/tool/terminate.py:1-26](), [app/agent/toolcall.py:210-228](), [app/agent/manus.py:44]()

---

## Tool Integration Patterns

### Default Tool Collection

The `Manus` agent initializes with a standard set of utility tools:

```python
available_tools: ToolCollection = Field(
    default_factory=lambda: ToolCollection(
        PythonExecute(),
        BrowserUseTool(),
        StrReplaceEditor(),
        AskHuman(),
        Terminate(),
    )
)
```

[app/agent/manus.py:34-42]()

### Tool Execution Pipeline

```mermaid
graph TB
    subgraph "Agent Think Phase"
        Think["think()"] --> LLM["llm.ask_tool()"]
        LLM --> ToolCalls["tool_calls: List[ToolCall]"]
    end
    
    subgraph "Agent Act Phase"
        Act["act()"] --> Loop["For each tool_call"]
        Loop --> ExecTool["execute_tool(command)"]
    end
    
    subgraph "Tool Execution"
        ExecTool --> Parse["Parse arguments"]
        Parse --> GetTool["ToolCollection.execute()"]
        GetTool --> RunTool["Tool.execute()"]
    end
    
    subgraph "Result Handling"
        RunTool --> Result["ToolResult"]
        Result --> CheckSpecial{"Is special tool?"}
        CheckSpecial -->|Yes| SetState["Set AgentState"]
        CheckSpecial -->|No| AddMemory["Add to memory"]
        SetState --> AddMemory
    end
    
    ToolCalls --> Act
    AddMemory --> Loop
```

### Tool Discovery and Validation

When the LLM selects a tool, the agent validates and executes it:

```python
async def execute_tool(self, command: ToolCall) -> str:
    name = command.function.name
    if name not in self.available_tools.tool_map:
        return f"Error: Unknown tool '{name}'"
    
    args = json.loads(command.function.arguments or "{}")
    result = await self.available_tools.execute(name=name, tool_input=args)
    
    await self._handle_special_tool(name=name, result=result)
    return observation
```

[app/agent/toolcall.py:166-208]()

**Sources:** [app/agent/manus.py:34-42](), [app/agent/toolcall.py:131-208]()

---

## Tool Execution Context

### Workspace Root

File and shell tools operate within the configured workspace directory:

```python
system_prompt: str = SYSTEM_PROMPT.format(directory=config.workspace_root)
```

[app/agent/manus.py:24]()

The system prompt informs the LLM about the initial directory, providing context for relative file paths and command execution.

### Memory Integration

Tool results are added to agent memory as `ToolResult` messages:

```python
tool_msg = Message.tool_message(
    content=result,
    tool_call_id=command.id,
    name=command.function.name,
    base64_image=self._current_base64_image,
)
self.memory.add_message(tool_msg)
```

[app/agent/toolcall.py:155-162]()

This enables the LLM to observe tool outputs and make informed decisions in subsequent steps.

### Output Truncation

The `max_observe` parameter limits the length of tool output added to memory:

```python
if self.max_observe:
    result = result[: self.max_observe]
```

[app/agent/toolcall.py:147-148]()

For `Manus`, this is set to 10,000 characters by default:

[app/agent/manus.py:27]()

**Sources:** [app/agent/manus.py:24-28](), [app/agent/toolcall.py:147-162]()

---

## Tool Availability Across Agents

Different agent types include different subsets of utility tools:

| Agent | StrReplaceEditor | Bash | AskHuman | Terminate | Notes |
|-------|------------------|------|----------|-----------|-------|
| **Manus** | ✓ | ✗ | ✓ | ✓ | General-purpose agent |
| **BrowserAgent** | ✗ | ✗ | ✗ | ✓ | Browser-focused, minimal tools |
| **MCPAgent** | Variable | Variable | Variable | ✓ | Tools from MCP servers |
| **SandboxManus** | Sandbox variants | Sandbox variants | ✓ | ✓ | Isolated execution |

```mermaid
graph TB
    subgraph "Manus Agent Tools"
        M1["PythonExecute"]
        M2["BrowserUseTool"]
        M3["StrReplaceEditor"]
        M4["AskHuman"]
        M5["Terminate"]
    end
    
    subgraph "BrowserAgent Tools"
        B1["BrowserUseTool"]
        B2["Terminate"]
    end
    
    subgraph "SandboxManus Tools"
        S1["SandboxPython"]
        S2["SandboxBrowser"]
        S3["SandboxFiles"]
        S4["SandboxShell"]
        S5["AskHuman"]
        S6["Terminate"]
    end
    
    BaseTool["BaseTool"] -.->|extends| M3
    BaseTool -.->|extends| M4
    BaseTool -.->|extends| M5
    BaseTool -.->|extends| B2
    BaseTool -.->|extends| S5
    BaseTool -.->|extends| S6
```

**Sources:** [app/agent/manus.py:34-42](), [app/agent/browser.py:105-111]()

---

## Error Handling

### Tool Execution Errors

The `execute_tool` method includes comprehensive error handling:

```python
try:
    args = json.loads(command.function.arguments or "{}")
    result = await self.available_tools.execute(name=name, tool_input=args)
    return observation
except json.JSONDecodeError:
    return f"Error parsing arguments for {name}: Invalid JSON format"
except Exception as e:
    return f"Error: Tool '{name}' encountered a problem: {str(e)}"
```

[app/agent/toolcall.py:176-208]()

### Unknown Tool Handling

If the LLM requests an unavailable tool:

```python
if name not in self.available_tools.tool_map:
    return f"Error: Unknown tool '{name}'"
```

[app/agent/toolcall.py:172-173]()

The error is returned as tool output, allowing the LLM to adjust its strategy.

**Sources:** [app/agent/toolcall.py:166-208]()

---

## Logging and Observability

Tool execution is extensively logged for debugging and monitoring:

```python
logger.info(f"🔧 Activating tool: '{name}'...")
# ... execution ...
logger.info(f"🎯 Tool '{command.function.name}' completed its mission! Result: {result}")
```

[app/agent/toolcall.py:180-152]()

Special tool execution triggers additional logging:

```python
logger.info(f"🏁 Special tool '{name}' has completed the task!")
```

[app/agent/toolcall.py:217]()

**Sources:** [app/agent/toolcall.py:150-217]()

---

# Page: MCP Tools

# MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/mcp.py](app/agent/mcp.py)
- [app/mcp/__init__.py](app/mcp/__init__.py)
- [app/mcp/server.py](app/mcp/server.py)
- [app/tool/mcp.py](app/tool/mcp.py)
- [app/tool/tool_collection.py](app/tool/tool_collection.py)
- [config/mcp.example.json](config/mcp.example.json)
- [main.py](main.py)
- [run_mcp.py](run_mcp.py)

</details>



## Purpose and Scope

MCP Tools enable OpenManus to consume remote tools from external MCP (Model Context Protocol) servers. This page documents the proxy pattern used by `MCPClientTool` to represent remote tools locally, the `MCPClients` connection manager that handles multiple concurrent server connections, dynamic tool discovery mechanisms, and remote tool execution. 

For information about OpenManus acting as an MCP server that exposes local tools to external clients, see [6.2](#6.2). For the MCPAgent that orchestrates MCP tool usage, see [3.5](#3.5). For the overall MCP architecture and protocol integration, see [6](#6).

---

## MCPClientTool - The Proxy Pattern

`MCPClientTool` implements a proxy pattern where each remote tool available on an MCP server is represented as a local `BaseTool` instance. This allows agents to interact with remote tools using the same interface as local tools.

### Class Structure

| Field | Type | Purpose |
|-------|------|---------|
| `session` | `Optional[ClientSession]` | MCP session used for remote calls |
| `server_id` | `str` | Identifier of the source MCP server |
| `original_name` | `str` | Tool's original name on the remote server |
| `name` | `str` | Sanitized, namespaced tool name |
| `description` | `str` | Tool description from remote server |
| `parameters` | `dict` | JSON Schema for tool parameters |

The `execute()` method performs the actual remote tool invocation by calling `session.call_tool()` with the original tool name and forwarding all kwargs.

**Sources:** [app/tool/mcp.py:14-34]()

---

## MCPClientTool Execution Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent<br/>(Manus/MCPAgent)"
    participant TC as "ToolCollection"
    participant MCPTool as "MCPClientTool<br/>mcp_server1_bash"
    participant Session as "ClientSession"
    participant Server as "Remote MCP Server"
    
    Agent->>TC: "execute(name='mcp_server1_bash', args={...})"
    TC->>MCPTool: "execute(**kwargs)"
    
    alt "Session exists"
        MCPTool->>Session: "call_tool(original_name='bash', args)"
        Session->>Server: "MCP tool call request"
        Server-->>Session: "MCP tool result"
        Session-->>MCPTool: "result.content"
        MCPTool->>MCPTool: "Extract TextContent items"
        MCPTool-->>Agent: "ToolResult(output=content_str)"
    else "No session"
        MCPTool-->>Agent: "ToolResult(error='Not connected')"
    end
```

**Sources:** [app/tool/mcp.py:21-34]()

---

## MCPClients - Connection Manager

`MCPClients` extends `ToolCollection` and manages connections to multiple MCP servers simultaneously. It maintains separate connection state for each server and dynamically populates its tool collection based on available remote tools.

### State Management

```mermaid
graph TB
    MCPClients["MCPClients<br/>(extends ToolCollection)"]
    
    subgraph "Connection State"
        Sessions["sessions: Dict[str, ClientSession]"]
        ExitStacks["exit_stacks: Dict[str, AsyncExitStack]"]
    end
    
    subgraph "Tool Registry"
        ToolMap["tool_map: Dict[str, MCPClientTool]"]
        ToolsTuple["tools: Tuple[BaseTool, ...]"]
    end
    
    subgraph "Methods"
        ConnectSSE["connect_sse(server_url, server_id)"]
        ConnectSTDIO["connect_stdio(command, args, server_id)"]
        InitTools["_initialize_and_list_tools(server_id)"]
        Sanitize["_sanitize_tool_name(name)"]
        Disconnect["disconnect(server_id)"]
    end
    
    MCPClients --> Sessions
    MCPClients --> ExitStacks
    MCPClients --> ToolMap
    MCPClients --> ToolsTuple
    
    ConnectSSE --> InitTools
    ConnectSTDIO --> InitTools
    InitTools --> Sanitize
    InitTools --> ToolMap
    Disconnect --> Sessions
    Disconnect --> ExitStacks
    Disconnect --> ToolMap
```

| Data Structure | Purpose |
|----------------|---------|
| `sessions` | Maps `server_id` to active `ClientSession` instances |
| `exit_stacks` | Maps `server_id` to `AsyncExitStack` for resource cleanup |
| `tool_map` | Maps sanitized tool names to `MCPClientTool` instances |
| `tools` | Tuple of all available tools (kept in sync with `tool_map`) |

**Sources:** [app/tool/mcp.py:37-49]()

---

## Tool Discovery and Registration

Tool discovery occurs during server connection initialization. The process dynamically creates `MCPClientTool` instances for each tool exposed by the remote server.

### Discovery Process

```mermaid
flowchart TD
    Start["connect_sse() or connect_stdio()"]
    CheckExisting{"Server already<br/>connected?"}
    Disconnect["Disconnect existing"]
    CreateStack["Create AsyncExitStack"]
    
    subgraph "Transport Setup"
        SSEPath["sse_client(url)"]
        STDIOPath["stdio_client(params)"]
    end
    
    CreateSession["Create ClientSession"]
    Initialize["session.initialize()"]
    ListTools["session.list_tools()"]
    
    LoopStart{"For each tool"}
    BuildName["Build: mcp_{server_id}_{original_name}"]
    Sanitize["_sanitize_tool_name()"]
    CreateProxy["Create MCPClientTool proxy"]
    AddToMap["Add to tool_map"]
    
    UpdateTuple["Update tools tuple"]
    LogComplete["Log connection complete"]
    
    Start --> CheckExisting
    CheckExisting -->|"Yes"| Disconnect
    CheckExisting -->|"No"| CreateStack
    Disconnect --> CreateStack
    CreateStack --> SSEPath
    CreateStack --> STDIOPath
    SSEPath --> CreateSession
    STDIOPath --> CreateSession
    CreateSession --> Initialize
    Initialize --> ListTools
    ListTools --> LoopStart
    LoopStart -->|"More tools"| BuildName
    BuildName --> Sanitize
    Sanitize --> CreateProxy
    CreateProxy --> AddToMap
    AddToMap --> LoopStart
    LoopStart -->|"Done"| UpdateTuple
    UpdateTuple --> LogComplete
```

The `_initialize_and_list_tools()` method performs the following steps:

1. Calls `session.initialize()` to establish MCP protocol handshake
2. Calls `session.list_tools()` to retrieve available tools
3. For each remote tool, constructs a namespaced name: `mcp_{server_id}_{original_name}`
4. Sanitizes the name using `_sanitize_tool_name()`
5. Creates an `MCPClientTool` instance with session reference, server_id, and original_name
6. Adds the proxy tool to `tool_map`
7. Updates the `tools` tuple with all current tools

**Sources:** [app/tool/mcp.py:97-126]()

---

## Connection Types

OpenManus supports two MCP transport protocols for connecting to remote servers.

### SSE (Server-Sent Events)

SSE transport connects to HTTP-based MCP servers using the SSE protocol.

```python
# Connection parameters
await mcp_clients.connect_sse(
    server_url="http://localhost:8000/sse",
    server_id="my_server"  # Optional, defaults to server_url
)
```

**Implementation details:**
- Uses `mcp.client.sse.sse_client()` context manager
- Suitable for remote servers or services
- Requires HTTP endpoint that supports SSE

**Sources:** [app/tool/mcp.py:50-69]()

### STDIO (Standard Input/Output)

STDIO transport spawns a local process and communicates via stdin/stdout pipes.

```python
# Connection parameters
await mcp_clients.connect_stdio(
    command="python",
    args=["-m", "app.mcp.server"],
    server_id="local_server"  # Optional, defaults to command
)
```

**Implementation details:**
- Uses `mcp.client.stdio.stdio_client()` with `StdioServerParameters`
- Spawns subprocess with specified command and arguments
- Suitable for local MCP servers or CLI tools
- Process lifecycle managed by AsyncExitStack

**Sources:** [app/tool/mcp.py:71-95]()

### Configuration Example

MCP server configurations are typically stored in `mcp.json`:

```json
{
    "mcpServers": {
      "server1": {
        "type": "sse",
        "url": "http://localhost:8000/sse"
      }
    }
}
```

**Sources:** [config/mcp.example.json:1-8]()

---

## Tool Name Sanitization and Namespacing

To prevent naming conflicts when connecting to multiple MCP servers, all remote tools are namespaced with their server identifier.

### Naming Convention

```
Original Tool Name: bash
Server ID: filesystem_server
Resulting Tool Name: mcp_filesystem_server_bash
```

### Sanitization Rules

The `_sanitize_tool_name()` method applies the following transformations:

| Rule | Example | Result |
|------|---------|--------|
| Replace non-alphanumeric chars with underscore | `read-file` | `read_file` |
| Collapse consecutive underscores | `mcp__server__tool` | `mcp_server_tool` |
| Strip leading/trailing underscores | `_tool_` | `tool` |
| Truncate to 64 characters | Very long names | First 64 chars |

**Regex pattern used:** `r"[^a-zA-Z0-9_-]"` replaced with `_`

**Sources:** [app/tool/mcp.py:128-145]()

### Namespace Mapping

```mermaid
graph LR
    subgraph "Server 1: filesystem"
        FS1["bash"]
        FS2["read_file"]
        FS3["write_file"]
    end
    
    subgraph "Server 2: web_tools"
        WT1["search"]
        WT2["crawl"]
    end
    
    subgraph "MCPClients.tool_map"
        T1["mcp_filesystem_bash"]
        T2["mcp_filesystem_read_file"]
        T3["mcp_filesystem_write_file"]
        T4["mcp_web_tools_search"]
        T5["mcp_web_tools_crawl"]
    end
    
    FS1 --> T1
    FS2 --> T2
    FS3 --> T3
    WT1 --> T4
    WT2 --> T5
```

**Sources:** [app/tool/mcp.py:106-120]()

---

## Session and Resource Management

Resource management ensures proper cleanup of MCP connections and prevents resource leaks.

### AsyncExitStack Pattern

Each server connection maintains its own `AsyncExitStack` which manages:
- Transport stream lifecycle (SSE or STDIO)
- ClientSession lifecycle
- Automatic cleanup on context exit

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> Connecting: "connect_sse()<br/>or connect_stdio()"
    Connecting --> Connected: "AsyncExitStack<br/>enter contexts"
    Connected --> Initialized: "session.initialize()"
    Initialized --> ToolsReady: "_initialize_and_list_tools()"
    
    ToolsReady --> ToolsReady: "Tool execution"
    ToolsReady --> Disconnecting: "disconnect(server_id)"
    
    Disconnecting --> CleaningUp: "exit_stack.aclose()"
    CleaningUp --> Disconnected: "Remove from sessions,<br/>exit_stacks, tool_map"
    
    Connected --> Disconnecting: "Error or explicit disconnect"
    Initialized --> Disconnecting: "Error"
```

### Disconnection Behavior

The `disconnect()` method supports two modes:

**Single server disconnection:**
```python
await mcp_clients.disconnect("server_id")
```
- Closes AsyncExitStack for specified server
- Removes session and exit_stack entries
- Filters out tools belonging to that server from `tool_map`
- Updates `tools` tuple

**All servers disconnection:**
```python
await mcp_clients.disconnect()  # Empty or no server_id
```
- Iterates through all connected servers in sorted order
- Calls single-server disconnect for each
- Clears all collections

**Error handling:**
- Catches and logs RuntimeError for cancel scope issues during shutdown
- Ensures cleanup continues even if errors occur

**Sources:** [app/tool/mcp.py:155-194]()

---

## Integration with Agents

### MCPAgent Usage

The `MCPAgent` class demonstrates integration of MCP tools:

```mermaid
graph TB
    MCPAgent["MCPAgent<br/>(extends ToolCallAgent)"]
    
    subgraph "Initialization"
        Init["initialize(connection_type, server_url, command, args)"]
        Connect["Connect to MCP server"]
        SetTools["Set available_tools = mcp_clients"]
        AddMsg["Add system message with tool list"]
    end
    
    subgraph "Think-Act Cycle"
        CheckSession{"Sessions and<br/>tools available?"}
        RefreshCheck{"current_step %<br/>refresh_interval == 0?"}
        RefreshTools["_refresh_tools()"]
        CallSuper["super().think()"]
    end
    
    subgraph "Tool Refresh"
        ListTools["mcp_clients.list_tools()"]
        Compare["Compare with tool_schemas"]
        NotifyChanges["Add system messages<br/>for added/removed tools"]
    end
    
    subgraph "Cleanup"
        Cleanup["cleanup()"]
        DisconnectAll["mcp_clients.disconnect()"]
    end
    
    MCPAgent --> Init
    Init --> Connect
    Connect --> SetTools
    SetTools --> AddMsg
    
    MCPAgent --> CheckSession
    CheckSession -->|"No"| FinishState["state = FINISHED"]
    CheckSession -->|"Yes"| RefreshCheck
    RefreshCheck -->|"Yes"| RefreshTools
    RefreshCheck -->|"No"| CallSuper
    RefreshTools --> ListTools
    ListTools --> Compare
    Compare --> NotifyChanges
    NotifyChanges --> CallSuper
    
    MCPAgent --> Cleanup
    Cleanup --> DisconnectAll
```

**Key features:**
- `mcp_clients` field of type `MCPClients`
- `_refresh_tools_interval` configurable (default: 5 steps)
- Monitors for tool additions, removals, and schema changes
- Automatically adds system messages to inform agent of tool changes
- Ensures cleanup via `finally` block in `run()` method

**Sources:** [app/agent/mcp.py:13-186]()

### Tool Refresh Mechanism

The `_refresh_tools()` method in `MCPAgent` implements dynamic tool monitoring:

1. Calls `list_tools()` on all connected MCP servers
2. Compares current tool schemas with stored `tool_schemas` dict
3. Detects added tools: `current_names - previous_names`
4. Detects removed tools: `previous_names - current_names`
5. Detects schema changes: Compare `inputSchema` for existing tools
6. Adds system messages informing the agent of changes
7. Updates stored `tool_schemas`

**Purpose:** Allows agents to react to dynamic MCP server changes without restart.

**Sources:** [app/agent/mcp.py:87-132]()

---

## Usage Example

### Running MCP Agent

The `run_mcp.py` entry point demonstrates typical usage:

```python
from app.agent.mcp import MCPAgent
from app.config import config

# Create agent
agent = MCPAgent()

# Initialize with STDIO connection
await agent.initialize(
    connection_type="stdio",
    command=sys.executable,
    args=["-m", config.mcp_config.server_reference]
)

# Run agent with prompt
await agent.run("List all available tools")

# Cleanup
await agent.cleanup()
```

**Command-line invocation:**
```bash
# STDIO connection (default)
python run_mcp.py --connection stdio --prompt "Your task"

# SSE connection
python run_mcp.py --connection sse --server-url http://localhost:8000/sse

# Interactive mode
python run_mcp.py --interactive
```

**Sources:** [run_mcp.py:1-117](), [app/agent/mcp.py:178-185]()

---

## Tool Execution Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant MCPAgent as "MCPAgent"
    participant ToolCollection as "MCPClients"
    participant MCPClientTool as "MCPClientTool"
    participant Session as "ClientSession"
    participant Server as "MCP Server"
    
    User->>MCPAgent: "run('Perform task X')"
    MCPAgent->>MCPAgent: "think() - Generate LLM response"
    
    Note over MCPAgent: "LLM returns tool call:<br/>name='mcp_server1_read_file'<br/>args={'path': '/data.txt'}"
    
    MCPAgent->>ToolCollection: "execute(name='mcp_server1_read_file', tool_input={...})"
    ToolCollection->>ToolCollection: "tool_map.get('mcp_server1_read_file')"
    ToolCollection->>MCPClientTool: "execute(**tool_input)"
    
    MCPClientTool->>MCPClientTool: "Check session exists"
    MCPClientTool->>Session: "call_tool('read_file', {'path': '/data.txt'})"
    Session->>Server: "MCP protocol: CallToolRequest"
    Server->>Server: "Execute local read_file tool"
    Server-->>Session: "MCP protocol: CallToolResult"
    Session-->>MCPClientTool: "result.content (TextContent[])"
    
    MCPClientTool->>MCPClientTool: "Extract text from TextContent items"
    MCPClientTool-->>ToolCollection: "ToolResult(output='file contents...')"
    ToolCollection-->>MCPAgent: "ToolResult"
    
    MCPAgent->>MCPAgent: "memory.add_message(tool result)"
    MCPAgent->>MCPAgent: "think() - Next iteration"
    MCPAgent-->>User: "Final response"
```

**Sources:** [app/tool/mcp.py:21-34](), [app/agent/mcp.py:134-152]()

---

## Error Handling

MCP tools implement several error handling strategies:

### Connection Errors

| Scenario | Handling |
|----------|----------|
| Server URL missing (SSE) | Raises `ValueError` during `connect_sse()` |
| Command missing (STDIO) | Raises `ValueError` during `connect_stdio()` |
| Session not initialized | Returns `ToolResult(error="Not connected to MCP server")` |
| Connection already exists | Automatically disconnects old connection before reconnecting |

### Tool Execution Errors

```python
# From MCPClientTool.execute()
try:
    result = await self.session.call_tool(self.original_name, kwargs)
    # Process result...
except Exception as e:
    return ToolResult(error=f"Error executing tool: {str(e)}")
```

**Sources:** [app/tool/mcp.py:21-34](), [app/tool/mcp.py:50-95]()

### Cleanup Errors

During disconnection, RuntimeError related to cancel scopes is caught and logged as a warning, allowing cleanup to continue:

```python
# From MCPClients.disconnect()
if "cancel scope" in str(e).lower():
    logger.warning(f"Cancel scope error during disconnect from {server_id}, continuing with cleanup: {e}")
else:
    raise
```

**Sources:** [app/tool/mcp.py:166-172]()

---

## Summary

MCP Tools enable OpenManus to integrate remote tool capabilities through a well-defined proxy pattern:

| Component | Role |
|-----------|------|
| `MCPClientTool` | Proxy that represents remote tools as local BaseTool instances |
| `MCPClients` | Connection manager handling multiple MCP servers and tool registration |
| Tool Discovery | Dynamic detection of available tools via `list_tools()` |
| Namespacing | Prefixing tools with `mcp_{server_id}_` to prevent conflicts |
| Transport Support | SSE for HTTP servers, STDIO for local processes |
| Resource Management | AsyncExitStack pattern ensures proper cleanup |
| Agent Integration | `MCPAgent` with periodic tool refresh and change detection |

This architecture allows OpenManus to seamlessly extend its capabilities by connecting to any MCP-compliant server, treating remote tools identically to local tools within the agent's tool execution framework.

**Sources:** [app/tool/mcp.py:1-194](), [app/agent/mcp.py:1-186]()

---

# Page: Sandbox Tools

# Sandbox Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/sandbox_agent.py](app/agent/sandbox_agent.py)
- [app/daytona/README.md](app/daytona/README.md)
- [app/daytona/sandbox.py](app/daytona/sandbox.py)
- [app/daytona/tool_base.py](app/daytona/tool_base.py)

</details>



This document describes the Daytona sandbox integration tools in OpenManus. Sandbox tools provide isolated execution environments for browser automation, file operations, shell commands, and desktop automation. They enable agents to perform tasks in a secure, containerized environment with VNC access for visual monitoring.

For information about the SandboxManus agent that uses these tools, see [Sandbox Agents](#2.6). For general tool architecture and the `BaseTool` interface, see [Tool Collection Framework](#3.1). For MCP integration in sandbox environments, see [MCP Tools](#3.7).

## Architecture Overview

The sandbox tools system is built on three layers: the Daytona SDK for sandbox provisioning, a base class (`SandboxToolsBase`) that manages sandbox lifecycle, and specialized tool implementations for different operations.

```mermaid
graph TB
    subgraph "Agent Layer"
        SandboxManus["SandboxManus Agent<br/>app/agent/sandbox_agent.py"]
    end
    
    subgraph "Tool Base Infrastructure"
        BaseTool["BaseTool<br/>app/tool/base.py"]
        SandboxToolsBase["SandboxToolsBase<br/>app/daytona/tool_base.py<br/>━━━━━━━━━━━━━━<br/>_sandbox: Sandbox<br/>_sandbox_id: str<br/>workspace_path: /workspace<br/>━━━━━━━━━━━━━━<br/>_ensure_sandbox()<br/>clean_path()<br/>sandbox property"]
    end
    
    subgraph "Sandbox Tool Implementations"
        SBBrowser["SandboxBrowserTool<br/>sb_browser_tool.py<br/>━━━━━━━━━━━━━━<br/>Browser automation<br/>in sandbox"]
        
        SBFiles["SandboxFilesTool<br/>sb_files_tool.py<br/>━━━━━━━━━━━━━━<br/>File operations<br/>in sandbox"]
        
        SBShell["SandboxShellTool<br/>sb_shell_tool.py<br/>━━━━━━━━━━━━━━<br/>Shell command<br/>execution"]
        
        SBVision["SandboxVisionTool<br/>sb_vision_tool.py<br/>━━━━━━━━━━━━━━<br/>Vision operations<br/>in sandbox"]
        
        ComputerUse["ComputerUseTool<br/>computer_use_tool.py<br/>━━━━━━━━━━━━━━<br/>Desktop automation<br/>mouse/keyboard"]
    end
    
    subgraph "Daytona SDK Layer"
        SandboxManager["Sandbox Lifecycle<br/>app/daytona/sandbox.py<br/>━━━━━━━━━━━━━━<br/>create_sandbox()<br/>get_or_start_sandbox()<br/>delete_sandbox()<br/>start_supervisord_session()"]
        
        DaytonaSDK["Daytona SDK<br/>daytona.Daytona<br/>━━━━━━━━━━━━━━<br/>create()<br/>get()<br/>start()<br/>delete()"]
    end
    
    subgraph "External Daytona Infrastructure"
        DaytonaSandbox["Daytona Sandbox Container<br/>━━━━━━━━━━━━━━<br/>Image: whitezxj/sandbox:0.1.0<br/>Ports: 6080 VNC, 8080 Web, 8000 API<br/>Supervisord: Chrome, VNC, automation service<br/>Chrome CDP: 9222"]
    end
    
    SandboxManus --> SBBrowser
    SandboxManus --> SBFiles
    SandboxManus --> SBShell
    SandboxManus --> SBVision
    SandboxManus --> ComputerUse
    
    BaseTool --> SandboxToolsBase
    SandboxToolsBase --> SBBrowser
    SandboxToolsBase --> SBFiles
    SandboxToolsBase --> SBShell
    SandboxToolsBase --> SBVision
    SandboxToolsBase --> ComputerUse
    
    SandboxToolsBase --> SandboxManager
    SandboxManager --> DaytonaSDK
    DaytonaSDK --> DaytonaSandbox
    
    ComputerUse -.->|"HTTP API"| DaytonaSandbox
```

**Sources:** [app/agent/sandbox_agent.py:1-224](), [app/daytona/tool_base.py:1-139](), [app/tool/computer_use_tool.py:1-488]()

## SandboxToolsBase

`SandboxToolsBase` is the abstract base class for all sandbox tools. It extends `BaseTool` and provides sandbox lifecycle management, ensuring tools have access to a running Daytona sandbox instance.

### Key Responsibilities

| Responsibility | Implementation | Details |
|---------------|----------------|---------|
| **Sandbox Initialization** | `_ensure_sandbox()` | Lazy initialization: creates or retrieves sandbox on first use |
| **Sandbox State Management** | State checking and auto-restart | Detects `ARCHIVED`/`STOPPED` states and restarts sandbox |
| **URL Tracking** | `_urls_printed` class variable | Prints VNC/web URLs once across all tool instances |
| **Path Normalization** | `clean_path()` | Normalizes paths to `/workspace` base directory |
| **Workspace Isolation** | `workspace_path = "/workspace"` | All file operations relative to workspace |

### Lifecycle Management Pattern

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: Tool created
    
    Uninitialized --> CheckingSandbox: First execute() call
    CheckingSandbox --> CreatingSandbox: _sandbox is None
    CheckingSandbox --> CheckingState: _sandbox exists
    
    CreatingSandbox --> PrintingURLs: Sandbox created
    PrintingURLs --> StartingSupervisord: URLs printed once
    StartingSupervisord --> Ready: supervisord running
    
    CheckingState --> StartingSandbox: State is ARCHIVED/STOPPED
    CheckingState --> Ready: State is RUNNING
    
    StartingSandbox --> StartingSupervisord: Sandbox started
    
    Ready --> Executing: Sandbox ready
    Executing --> Ready: Operation complete
    
    Ready --> [*]: cleanup() called
```

### Implementation Details

The `_ensure_sandbox()` method provides robust sandbox access with automatic recovery:

[app/daytona/tool_base.py:71-116]()

Key features:
- **Lazy initialization**: Sandbox created only when first needed
- **State validation**: Checks if sandbox is `ARCHIVED` or `STOPPED` and restarts if necessary
- **Supervisord management**: Starts supervisord session to run Chrome, VNC, and automation services
- **URL printing**: Logs VNC (port 6080) and website (port 8080) URLs once via class variable `_urls_printed`
- **Error handling**: Comprehensive exception handling with informative logging

The `clean_path()` helper ensures all file paths are normalized to the `/workspace` directory:

[app/daytona/tool_base.py:134-138]()

**Sources:** [app/daytona/tool_base.py:50-139]()

## Sandbox Lifecycle Management

The sandbox lifecycle is managed through functions in `app/daytona/sandbox.py`. These functions provide the foundation for sandbox tool operations.

### Sandbox Creation

The `create_sandbox()` function provisions a new Daytona sandbox with all required services:

[app/daytona/sandbox.py:102-147]()

Configuration details:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| **Image** | `whitezxj/sandbox:0.1.0` | Pre-configured with Chrome, VNC, automation API |
| **VNC Port** | 6080 | Remote desktop access for visual monitoring |
| **Web Port** | 8080 | Static file server for viewing HTML outputs |
| **API Port** | 8000 | Automation service for ComputerUseTool |
| **Chrome CDP** | 9222 | Chrome DevTools Protocol for browser control |
| **Resources** | 2 CPU, 4GB RAM, 5GB disk | Sufficient for browser automation |
| **Auto-stop** | 15 minutes | Stops sandbox after 15 minutes of inactivity |
| **Auto-archive** | 24 hours | Archives sandbox after 24 hours |

Environment variables configure the sandbox services:

```
CHROME_PERSISTENT_SESSION=true    # Maintain Chrome session across restarts
RESOLUTION=1024x768x24            # VNC display resolution
VNC_PASSWORD=<configured>         # VNC authentication
CHROME_DEBUGGING_PORT=9222        # CDP port
CHROME_DEBUGGING_HOST=localhost   # CDP host
```

### Supervisord Management

The sandbox uses supervisord to manage services. The `start_supervisord_session()` function creates a persistent session:

[app/daytona/sandbox.py:80-99]()

Supervisord manages:
- **Chrome browser** with persistent session and CDP enabled
- **VNC server** (x11vnc) for visual monitoring
- **Automation API service** (FastAPI on port 8000) for ComputerUseTool
- **Static file server** (port 8080) for viewing HTML/file outputs

The 25-second sleep ensures services are fully initialized before tool operations begin.

### Sandbox Deletion

Sandboxes are cleaned up using `delete_sandbox()`:

[app/daytona/sandbox.py:150-165]()

This is called automatically during `SandboxManus.cleanup()` to prevent resource leaks.

**Sources:** [app/daytona/sandbox.py:1-166](), [app/daytona/README.md:1-58]()

## Available Sandbox Tools

The OpenManus sandbox integration provides four specialized tools for different operations within the Daytona environment.

### Tool Overview Table

| Tool | Purpose | Key Capabilities | File Path |
|------|---------|-----------------|-----------|
| **SandboxBrowserTool** | Web automation | Navigate URLs, interact with pages, extract content | `app/tool/sandbox/sb_browser_tool.py` |
| **SandboxFilesTool** | File operations | Read, write, list files in `/workspace` | `app/tool/sandbox/sb_files_tool.py` |
| **SandboxShellTool** | Shell execution | Execute shell commands with timeout protection | `app/tool/sandbox/sb_shell_tool.py` |
| **SandboxVisionTool** | Vision operations | Capture and analyze visual state | `app/tool/sandbox/sb_vision_tool.py` |

### SandboxBrowserTool

Provides browser automation within the sandbox environment. Unlike `BrowserUseTool` which uses local Playwright, this tool controls the Chrome instance running inside the Daytona sandbox.

The browser is accessible via:
- **Chrome DevTools Protocol** at `localhost:9222` (internal to sandbox)
- **VNC** at port 6080 for visual monitoring of browser actions

This separation ensures browser operations are isolated from the agent's host environment.

### SandboxFilesTool

Manages file operations within the sandbox's `/workspace` directory. All file paths are normalized using `clean_path()` to ensure operations stay within the workspace boundary.

Typical operations:
- **Read files**: Retrieve file contents for agent analysis
- **Write files**: Save generated content (HTML, scripts, data)
- **List directory**: Explore workspace file structure
- **Create directories**: Organize outputs

Files written to `/workspace` are accessible via the port 8080 web server, allowing agents to create HTML reports viewable through the browser.

### SandboxShellTool

Executes shell commands within the sandbox environment with isolation and timeout protection. This enables agents to:
- Install packages via apt/pip
- Run build tools (npm, webpack, etc.)
- Execute scripts generated by the agent
- Perform system administration tasks

Commands execute in the sandbox context with the working directory set to `/workspace`.

### SandboxVisionTool

Captures and analyzes visual state within the sandbox, complementing the browser automation tools with vision capabilities.

**Sources:** [app/agent/sandbox_agent.py:15-18](), [app/agent/sandbox_agent.py:101-107]()

## ComputerUseTool

The `ComputerUseTool` provides comprehensive desktop automation within the Daytona sandbox, enabling agents to control mouse, keyboard, and capture screenshots. This is distinct from `SandboxBrowserTool` - while the browser tool operates at the browser automation level (DOM, navigation), `ComputerUseTool` operates at the desktop level (mouse clicks, keyboard input).

### Architecture

```mermaid
graph LR
    Agent["Agent<br/>calls ComputerUseTool"]
    
    Tool["ComputerUseTool<br/>app/tool/computer_use_tool.py<br/>━━━━━━━━━━<br/>action: move_to|click|typing|...<br/>x, y coordinates<br/>mouse_x, mouse_y state"]
    
    API["Automation Service<br/>FastAPI Server<br/>Port 8000 in Sandbox<br/>━━━━━━━━━━<br/>/api/automation/mouse/*<br/>/api/automation/keyboard/*<br/>/api/automation/screenshot"]
    
    PyAutoGUI["PyAutoGUI<br/>Desktop automation library<br/>━━━━━━━━━━<br/>moveTo(), click()<br/>write(), press()<br/>screenshot()"]
    
    Desktop["X11 Desktop<br/>in Daytona Sandbox<br/>━━━━━━━━━━<br/>Chrome browser<br/>File manager<br/>Terminal"]
    
    Agent --> Tool
    Tool -->|"HTTP POST with aiohttp"| API
    API -->|"Python calls"| PyAutoGUI
    PyAutoGUI -->|"X11 protocol"| Desktop
    
    VNC["VNC Server<br/>Port 6080<br/>━━━━━━━━━━<br/>Visual monitoring"]
    Desktop -->|"Screen streaming"| VNC
```

### Action Types

The tool supports 11 action types organized into three categories:

**Mouse Actions:**

| Action | Parameters | Description | Example |
|--------|------------|-------------|---------|
| `move_to` | `x`, `y` | Move cursor to coordinates | Move to element at (500, 300) |
| `click` | `x`, `y`, `button`, `num_clicks` | Click at position | Double-click at (100, 200) |
| `mouse_down` | `x`, `y`, `button` | Press mouse button | Start drag operation |
| `mouse_up` | `x`, `y`, `button` | Release mouse button | End drag operation |
| `drag_to` | `x`, `y` | Drag from current to target | Drag file to folder |
| `scroll` | `amount` | Scroll wheel | Scroll down 5 steps |

**Keyboard Actions:**

| Action | Parameters | Description | Example |
|--------|------------|-------------|---------|
| `typing` | `text` | Type text string | Type "hello world" |
| `press` | `key` | Press single key | Press Enter |
| `hotkey` | `keys` | Press key combination | Ctrl+C to copy |

**Utility Actions:**

| Action | Parameters | Description | Example |
|--------|------------|-------------|---------|
| `screenshot` | None | Capture screen | Take screenshot for analysis |
| `wait` | `duration` | Pause execution | Wait 2 seconds for loading |

### Implementation Details

The tool maintains state and communicates with the automation service via HTTP:

[app/tool/computer_use_tool.py:102-183]()

Key features:
- **State tracking**: Maintains `mouse_x`, `mouse_y` for relative positioning
- **API base URL**: Derived from sandbox's port 8000 preview link
- **Session management**: Uses `aiohttp.ClientSession` for efficient API calls
- **Coordinate normalization**: Converts float coordinates to integers

### API Communication Pattern

[app/tool/computer_use_tool.py:199-223]()

The `_api_request()` method handles all communication with the automation service:
- **GET requests**: Retrieve state information
- **POST requests**: Execute automation actions
- **Error handling**: Returns structured error responses
- **Logging**: Debug-level logging for request/response inspection

### Example Action Implementation

The `click` action demonstrates the coordination between agent intent and desktop automation:

[app/tool/computer_use_tool.py:285-310]()

Features:
- **Default positioning**: If `x`, `y` not provided, uses current `mouse_x`, `mouse_y`
- **Coordinate conversion**: Rounds floats to integers for pixel-perfect positioning
- **Multi-click support**: `num_clicks` parameter for double/triple clicks
- **Button selection**: Supports `left`, `right`, `middle` buttons
- **State update**: Updates internal position tracking on success

### Screenshot Management

Screenshots are captured and saved with timestamps:

[app/tool/computer_use_tool.py:442-467]()

The tool:
- Retrieves base64-encoded PNG from automation service
- Saves with timestamp: `screenshot_20240115_143022.png`
- Saves copy as `latest_screenshot.png` for quick access
- Returns base64 in `ToolResult` for agent analysis
- Creates `screenshots/` directory if not exists

### Supported Keys and Buttons

[app/tool/computer_use_tool.py:15-88]()

The tool supports:
- **Alphanumeric keys**: a-z, 0-9
- **Special keys**: Enter, Esc, Backspace, Tab, Space, Delete
- **Modifier keys**: Ctrl, Alt, Shift, Win
- **Arrow keys**: Up, Down, Left, Right
- **Function keys**: F1-F12
- **Common combos**: Ctrl+C, Ctrl+V, Ctrl+X, Ctrl+Z, Alt+Tab, etc.

**Sources:** [app/tool/computer_use_tool.py:1-488]()

## Integration with SandboxManus Agent

The `SandboxManus` agent orchestrates sandbox tools to provide a complete isolated execution environment with both local and MCP tool support.

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Factory as "SandboxManus.create()"
    participant Agent as "SandboxManus Instance"
    participant Sandbox as "Sandbox Lifecycle"
    participant Tools as "Tool Collection"
    participant MCP as "MCP Clients"
    
    User->>Factory: Create sandbox agent
    Factory->>Agent: Initialize instance
    
    Agent->>MCP: initialize_mcp_servers()
    MCP->>MCP: Connect to configured servers
    MCP-->>Agent: MCP tools added
    
    Agent->>Sandbox: initialize_sandbox_tools()
    Sandbox->>Sandbox: create_sandbox(password)
    Sandbox->>Sandbox: Get VNC link (port 6080)
    Sandbox->>Sandbox: Get web link (port 8080)
    Sandbox-->>Agent: sandbox + URLs
    
    Agent->>Tools: Add SandboxBrowserTool(sandbox)
    Agent->>Tools: Add SandboxFilesTool(sandbox)
    Agent->>Tools: Add SandboxShellTool(sandbox)
    Agent->>Tools: Add SandboxVisionTool(sandbox)
    
    Agent->>Agent: Store sandbox_link dict
    Agent->>Agent: Set _initialized = True
    
    Agent-->>User: Agent ready with sandbox tools
```

### Sandbox Tools Initialization

The `initialize_sandbox_tools()` method creates the sandbox and adds all tools:

[app/agent/sandbox_agent.py:72-111]()

Key steps:
1. **Create sandbox**: Calls `create_sandbox()` with VNC password from config
2. **Retrieve URLs**: Gets preview links for VNC (6080) and web server (8080)
3. **Store metadata**: Saves `sandbox_id`, `vnc`, `website` URLs in `sandbox_link` dict
4. **Log URLs**: Prints URLs to console for user access
5. **Set flag**: Sets `SandboxToolsBase._urls_printed = True` to prevent duplicate logging
6. **Create tools**: Instantiates all four sandbox tools with shared sandbox instance
7. **Add to collection**: Adds tools to `available_tools` via `add_tools()`

### Agent Tool Configuration

[app/agent/sandbox_agent.py:37-48]()

The agent starts with minimal base tools:
- `AskHuman`: For requesting user input when needed
- `Terminate`: For signaling task completion

Sandbox-specific tools are added during `initialize_sandbox_tools()`, and MCP tools are added during `initialize_mcp_servers()`, creating a complete toolkit.

### Browser Context Integration

The agent supports browser context awareness for sandbox browser operations:

[app/agent/sandbox_agent.py:198-223]()

The `think()` method:
1. **Detects browser usage**: Checks last 3 messages for `SandboxBrowserTool` calls
2. **Enhances prompt**: If browser is active, calls `browser_context_helper.format_next_step_prompt()` to include screenshot and page state
3. **Restores prompt**: After thinking, restores original `next_step_prompt`

This allows the agent to make informed decisions based on visual browser state within the sandbox.

### Cleanup Process

[app/agent/sandbox_agent.py:188-196]()

The `cleanup()` method ensures proper resource cleanup:
1. **Browser cleanup**: Closes any browser contexts via `browser_context_helper`
2. **MCP disconnection**: Disconnects all MCP servers if agent was initialized
3. **Sandbox deletion**: Deletes the Daytona sandbox using `delete_sandbox()`
4. **Reset flag**: Sets `_initialized = False`

This prevents resource leaks and orphaned sandboxes after agent execution completes.

### Sandbox Deletion

[app/agent/sandbox_agent.py:177-186]()

The `delete_sandbox()` method removes a sandbox by ID:
- Calls `delete_sandbox()` from lifecycle management layer
- Removes sandbox from `sandbox_link` tracking dict
- Logs success or errors

**Sources:** [app/agent/sandbox_agent.py:1-224]()

## Configuration

Sandbox tools are configured via the `[daytona]` section in `config.toml`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `daytona_api_key` | Required | API key from https://app.daytona.io/dashboard/keys |
| `daytona_server_url` | `https://app.daytona.io/api` | Daytona API endpoint |
| `daytona_target` | `us` | Region: `us` (United States) or `eu` (Europe) |
| `sandbox_image_name` | `whitezxj/sandbox:0.1.0` | Docker image with pre-configured services |
| `sandbox_entrypoint` | supervisord command | Entrypoint for starting sandbox services |
| `VNC_password` | `123456` | Password for VNC access (default if not set) |

### Configuration Example

```toml
[daytona]
daytona_api_key = "your-api-key-here"
daytona_server_url = "https://app.daytona.io/api"
daytona_target = "us"
sandbox_image_name = "whitezxj/sandbox:0.1.0"
VNC_password = "secure-password"
```

### Obtaining Daytona API Key

1. Navigate to https://app.daytona.io/dashboard/keys
2. Create a new API key
3. Copy the key to your `config.toml`

### Important Notes

- **Image dependency**: The default image `whitezxj/sandbox:0.1.0` includes Chrome, VNC, and automation services. Using a different image may require manual service configuration.
- **Entrypoint**: Do not modify `sandbox_entrypoint` unless you understand the supervisord configuration. Services may fail to start.
- **VNC password**: Use a strong password if exposing VNC externally. The default `123456` is only suitable for local development.
- **Resource limits**: Sandboxes are configured with 2 CPU, 4GB RAM, 5GB disk. Adjust via `Resources` parameter in `create_sandbox()` if needed for heavy workloads.
- **Auto-stop**: Sandboxes auto-stop after 15 minutes of inactivity to conserve resources. They will be restarted automatically on next tool use.

**Sources:** [app/daytona/README.md:1-58](), [app/daytona/sandbox.py:13-42](), [app/config/__init__.py (inferred)]()

---

# Page: MCP (Model Context Protocol)

# MCP (Model Context Protocol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/mcp.py](app/agent/mcp.py)
- [app/mcp/__init__.py](app/mcp/__init__.py)
- [app/mcp/server.py](app/mcp/server.py)
- [app/tool/mcp.py](app/tool/mcp.py)
- [app/tool/tool_collection.py](app/tool/tool_collection.py)
- [config/mcp.example.json](config/mcp.example.json)
- [main.py](main.py)
- [run_mcp.py](run_mcp.py)

</details>



The Model Context Protocol (MCP) is an open protocol that enables dynamic tool discovery and remote procedure calls between AI agents and tool-providing servers. OpenManus implements both sides of the MCP protocol: it acts as an MCP client to consume tools from external servers, and as an MCP server to expose its own tools to external clients.

This page provides an overview of MCP integration in OpenManus. For detailed implementation information, see:
- Page 6.1: MCP Client Architecture - Connection management, transport protocols, tool proxies
- Page 6.2: MCP Server Implementation - Tool exposition, FastMCP integration, server lifecycle
- Page 6.3: MCP Tool Integration - Tool name sanitization, session management, dynamic discovery

## Dual Role Architecture

OpenManus implements both client and server roles in the MCP ecosystem:

| Role | Purpose | Key Components | Use Case |
|------|---------|----------------|----------|
| **MCP Client** | Consume tools from external MCP servers | `MCPClients`, `MCPClientTool` | Extend agent capabilities with third-party tools |
| **MCP Server** | Expose local tools to external clients | `MCPServer`, FastMCP | Allow other systems to use OpenManus tools |

This bidirectional design enables OpenManus to participate in a distributed tool ecosystem where agents can both contribute and consume capabilities.

**Sources:** [app/tool/mcp.py:1-195](), [app/mcp/server.py:1-181]()
</thinking>

## High-Level System Architecture

The following diagram shows how MCP components integrate with the broader OpenManus system:

```mermaid
graph TB
    subgraph EntryPoints["Entry Points"]
        MainPy["main.py<br/>Manus Agent"]
        RunMcpPy["run_mcp.py<br/>MCP Agent"]
    end
    
    subgraph Agents["Agent Layer"]
        Manus["Manus<br/>app.agent.manus"]
        MCPAgent["MCPAgent<br/>app.agent.mcp"]
        SandboxManus["SandboxManus<br/>app.agent.sandbox"]
    end
    
    subgraph ClientSide["MCP Client Side"]
        MCPClients["MCPClients<br/>app.tool.mcp<br/>Connection Manager"]
        MCPClientTool["MCPClientTool<br/>Tool Proxy"]
        
        subgraph Transports["Transport Layer"]
            SSE["SSE Transport<br/>mcp.client.sse"]
            Stdio["Stdio Transport<br/>mcp.client.stdio"]
        end
    end
    
    subgraph ServerSide["MCP Server Side"]
        MCPServer["MCPServer<br/>app.mcp.server"]
        FastMCP["FastMCP<br/>mcp.server.fastmcp"]
        LocalTools["Local Tools<br/>Bash, Browser, Editor, Terminate"]
    end
    
    subgraph External["External Systems"]
        ExtServers["External MCP Servers<br/>Third-party tools"]
        ExtClients["External MCP Clients<br/>Other AI systems"]
    end
    
    MainPy --> Manus
    RunMcpPy --> MCPAgent
    
    Manus --> MCPClients
    MCPAgent --> MCPClients
    SandboxManus --> MCPClients
    
    MCPClients --> MCPClientTool
    MCPClients --> SSE
    MCPClients --> Stdio
    
    SSE -.->|HTTP/SSE| ExtServers
    Stdio -.->|subprocess| ExtServers
    
    MCPServer --> FastMCP
    MCPServer --> LocalTools
    FastMCP -.->|exposes| ExtClients
    
    style MCPClients fill:#e1f5ff
    style MCPServer fill:#fff4e1
```

**Sources:** [app/tool/mcp.py:37-195](), [app/mcp/server.py:24-181](), [app/agent/mcp.py:13-186](), [run_mcp.py:1-117]()
</old_str>
<new_str>
## Protocol Overview

MCP defines a JSON-RPC based protocol with three core methods that enable the entire tool lifecycle:

| Method | Purpose | Timing |
|--------|---------|--------|
| `initialize()` | Establish connection and negotiate capabilities | Once per connection |
| `list_tools()` | Discover available tools and their schemas | After initialization, optionally during operation |
| `call_tool()` | Execute a specific tool with arguments | During agent execution |

The protocol operates over two transport mechanisms:

**SSE (Server-Sent Events)**: HTTP-based transport for remote servers
- Connection: `http://server:port/sse`
- Use case: Network-accessible MCP servers, containerized services
- Implementation: [app/tool/mcp.py:50-69]()

**stdio**: Standard input/output transport for local processes
- Connection: Subprocess with command and arguments
- Use case: Local Python modules, development/testing
- Implementation: [app/tool/mcp.py:71-95]()

**Sources:** [app/tool/mcp.py:50-95](), [app/tool/mcp.py:97-127]()

## MCP Client Implementation

OpenManus agents connect to MCP servers through the `MCPClients` class, which manages multiple concurrent server connections. Each connection maintains:

- **ClientSession**: Active connection to a specific server
- **AsyncExitStack**: Resource lifecycle management
- **Tool Proxies**: `MCPClientTool` instances that delegate to remote servers

When an agent connects to an MCP server, `MCPClients` performs tool discovery and creates local proxy objects. These proxies appear as regular tools in the agent's `ToolCollection`, but their `execute()` method makes RPC calls to the remote server.

**Key components:**
- `MCPClients` at [app/tool/mcp.py:37-195]() - Connection manager
- `MCPClientTool` at [app/tool/mcp.py:14-35]() - Remote tool proxy
- See Page 6.1 for detailed client architecture

**Sources:** [app/tool/mcp.py:14-195]()

## MCP Server Implementation

OpenManus exposes its local tools as an MCP server through the `MCPServer` class, which wraps the FastMCP library. The server registers four standard tools:

| Tool | Purpose | Implementation |
|------|---------|----------------|
| `bash` | Execute shell commands | [app/tool/bash.py]() |
| `browser` | Web automation with Playwright | [app/tool/browser_use_tool.py]() |
| `editor` | File editing with string replacement | [app/tool/str_replace_editor.py]() |
| `terminate` | Signal task completion | [app/tool/terminate.py]() |

Each `BaseTool` is converted to an MCP-compatible tool through a registration process that:
1. Extracts tool metadata via `tool.to_param()`
2. Creates an async wrapper function
3. Generates documentation and parameter signatures
4. Registers with FastMCP for protocol handling

See Page 6.2 for detailed server implementation including tool registration, metadata generation, and lifecycle management.

**Sources:** [app/mcp/server.py:1-181]()

## Tool Integration Patterns

When tools are discovered from MCP servers, they undergo name sanitization to prevent conflicts across multiple servers:

**Naming convention**: `mcp_{server_id}_{original_name}`

For example, a `bash` tool from server `myserver` becomes `mcp_myserver_bash`. The sanitization process at [app/tool/mcp.py:128-145]() ensures names are valid identifiers by replacing invalid characters and limiting length.

The `MCPAgent` implements periodic tool refresh (every 5 steps) to detect server-side changes:

```python
if self.current_step % self._refresh_tools_interval == 0:
    await self._refresh_tools()
    # Detects added, removed, or changed tools
```

See Page 6.3 for detailed information on tool name sanitization, session management, and dynamic tool lifecycle.

**Sources:** [app/tool/mcp.py:109-145](), [app/agent/mcp.py:87-149]()

## Agent Integration

Three agent types integrate with MCP:

**MCPAgent** ([app/agent/mcp.py:13-186]()):
- Dedicated MCP-focused agent
- Periodic tool refresh to detect server changes
- Automatic cleanup on termination
- Entry point: `run_mcp.py`

**Manus Agent** ([app/agent/manus.py]()):
- General-purpose agent with optional MCP tool augmentation
- Treats MCP tools as static once connected
- Entry point: `main.py`

**SandboxManus** ([app/agent/sandbox.py]()):
- Isolated execution environment with MCP support
- Combines sandbox tools with MCP tools

The `run_mcp.py` entry point at [run_mcp.py:1-117]() provides command-line options for MCP connections:

```bash
# Connect via stdio
python run_mcp.py --connection stdio

# Connect via SSE
python run_mcp.py --connection sse --server-url http://localhost:8000/sse

# Interactive mode
python run_mcp.py --interactive

# Single prompt
python run_mcp.py --prompt "Execute this task"
```

**Sources:** [app/agent/mcp.py:1-186](), [run_mcp.py:1-117](), [main.py:1-37]()

## Configuration

MCP servers are configured in JSON files. Example configuration structure:

```json
{
    "mcpServers": {
      "server1": {
        "type": "sse",
        "url": "http://localhost:8000/sse"
      },
      "server2": {
        "type": "stdio",
        "command": "python",
        "args": ["-m", "my_mcp_server"]
      }
    }
}
```

Configuration is loaded via the Config singleton at [app/config.py]() and accessed through `config.mcp_config.servers`. See Page 2.4 (Sandbox and MCP Configuration) for detailed configuration options.

**Sources:** [config/mcp.example.json:1-8](), [run_mcp.py:16]()

## Error Handling

MCP integration includes robust error handling:

**Client-side**:
- `AsyncExitStack` ensures resource cleanup on disconnection
- Tool execution errors are caught and returned as `ToolResult` errors
- Cancel scope errors during disconnect are handled gracefully
- See [app/tool/mcp.py:160-187]()

**Server-side**:
- `atexit` handler ensures cleanup on process termination
- Browser context cleanup prevents resource leaks
- See [app/mcp/server.py:138-160]()

**Agent-level**:
- `MCPAgent.cleanup()` ensures MCP connections are closed
- Cleanup occurs even on exceptions via try/finally
- See [app/agent/mcp.py:172-185]()

**Sources:** [app/tool/mcp.py:21-34](), [app/tool/mcp.py:160-187](), [app/mcp/server.py:138-160](), [app/agent/mcp.py:172-185]()

## Protocol Flow Example

The following diagram illustrates a complete MCP interaction from connection to execution:

```mermaid
sequenceDiagram
    participant Agent as "Agent<br/>(Manus/MCPAgent)"
    participant MCPClients as "MCPClients"
    participant Session as "ClientSession"
    participant Server as "MCP Server"
    
    Note over Agent,Server: Connection Phase
    Agent->>MCPClients: connect_sse() or connect_stdio()
    MCPClients->>Session: Create ClientSession
    Session->>Server: initialize()
    Server-->>Session: Server capabilities
    
    Note over Agent,Server: Discovery Phase
    MCPClients->>Session: list_tools()
    Session->>Server: Request tool list
    Server-->>Session: Tool metadata<br/>(names, descriptions, schemas)
    MCPClients->>MCPClients: Create MCPClientTool proxies<br/>mcp_server_toolname
    
    Note over Agent,Server: Execution Phase
    Agent->>Agent: LLM decides to use tool
    Agent->>MCPClients: execute(name, args)
    MCPClients->>Session: call_tool(name, args)
    Session->>Server: Execute tool request
    Server->>Server: Run tool.execute()
    Server-->>Session: ToolResult
    Session-->>MCPClients: Result content
    MCPClients-->>Agent: ToolResult
    
    Note over Agent,Server: Cleanup Phase
    Agent->>MCPClients: disconnect()
    MCPClients->>Session: Close session
    Session->>Server: Close connection
```

**Sources:** [app/tool/mcp.py:50-127](), [app/agent/mcp.py:40-75]()

## Summary

MCP integration in OpenManus provides:

**Client Capabilities**:
- Connect to multiple MCP servers (SSE or stdio)
- Dynamic tool discovery and proxy creation
- Automatic name sanitization and conflict prevention
- Periodic tool refresh (MCPAgent)
- Robust resource management with AsyncExitStack

**Server Capabilities**:
- Expose local tools via MCP protocol
- Automatic metadata generation from BaseTool
- FastMCP integration for protocol handling
- Graceful cleanup with atexit handlers

**Integration Points**:
- MCPAgent for MCP-focused workflows
- Manus for general-purpose tasks with optional MCP
- SandboxManus for isolated execution with MCP tools
- Dedicated entry point via `run_mcp.py`

This architecture enables OpenManus to participate in a broader tool ecosystem, both consuming external capabilities and serving as a tool provider for other systems.

**Sources:** [app/tool/mcp.py:1-195](), [app/mcp/server.py:1-181](), [app/agent/mcp.py:1-186](), [run_mcp.py:1-117]()

## MCP Architecture Overview

The MCP system consists of three layers: transport, protocol, and application. The architecture supports multiple simultaneous server connections on the client side and exposes multiple tools on the server side.

### High-Level MCP System Architecture

```mermaid
graph TB
    subgraph ClientSide["Client Side (OpenManus Agents)"]
        ManusAgent["Manus Agent<br/>app.agent.manus.Manus"]
        MCPAgentClass["MCPAgent<br/>app.agent.mcp.MCPAgent"]
        SandboxManusAgent["SandboxManus Agent<br/>app.agent.sandbox.SandboxManus"]
        
        MCPClientsClass["MCPClients<br/>app.tool.mcp.MCPClients<br/>extends ToolCollection"]
        
        MCPClientToolProxy1["MCPClientTool<br/>name: mcp_server1_bash"]
        MCPClientToolProxy2["MCPClientTool<br/>name: mcp_server1_browser"]
        MCPClientToolProxyN["MCPClientTool<br/>name: mcp_serverN_tool"]
        
        SSEClientTransport["sse_client()<br/>mcp.client.sse"]
        StdioClientTransport["stdio_client()<br/>mcp.client.stdio"]
        
        ClientSessionClass["ClientSession<br/>mcp.ClientSession"]
    end
    
    subgraph ProtocolLayer["MCP Protocol Layer"]
        InitializeMsg["initialize()<br/>handshake"]
        ListToolsMsg["list_tools()<br/>tool discovery"]
        CallToolMsg["call_tool(name, args)<br/>RPC execution"]
    end
    
    subgraph ServerSide["Server Side"]
        MCPServerClass["MCPServer<br/>app.mcp.server.MCPServer"]
        FastMCPWrapper["FastMCP<br/>mcp.server.fastmcp"]
        
        BashTool["Bash()<br/>app.tool.bash"]
        BrowserTool["BrowserUseTool()<br/>app.tool.browser_use_tool"]
        EditorTool["StrReplaceEditor()<br/>app.tool.str_replace_editor"]
        TerminateTool["Terminate()<br/>app.tool.terminate"]
    end
    
    ManusAgent --> MCPClientsClass
    MCPAgentClass --> MCPClientsClass
    SandboxManusAgent --> MCPClientsClass
    
    MCPClientsClass --> MCPClientToolProxy1
    MCPClientsClass --> MCPClientToolProxy2
    MCPClientsClass --> MCPClientToolProxyN
    
    MCPClientToolProxy1 --> ClientSessionClass
    MCPClientToolProxy2 --> ClientSessionClass
    MCPClientToolProxyN --> ClientSessionClass
    
    ClientSessionClass --> SSEClientTransport
    ClientSessionClass --> StdioClientTransport
    
    SSEClientTransport --> ProtocolLayer
    StdioClientTransport --> ProtocolLayer
    
    ProtocolLayer --> FastMCPWrapper
    FastMCPWrapper --> MCPServerClass
    
    MCPServerClass --> BashTool
    MCPServerClass --> BrowserTool
    MCPServerClass --> EditorTool
    MCPServerClass --> TerminateTool
```

**Sources:** [app/tool/mcp.py:14-195](), [app/mcp/server.py:24-161](), [app/agent/mcp.py:13-186]()

## Client-Side Implementation

The client-side implementation consists of `MCPClients` (a tool collection manager) and `MCPClientTool` (individual tool proxies). This architecture allows agents to connect to multiple MCP servers simultaneously while maintaining a unified tool interface.

### MCPClients Class

The `MCPClients` class extends `ToolCollection` to manage connections to multiple MCP servers. It maintains separate `ClientSession` objects and `AsyncExitStack` instances for each connected server.

**Key attributes:**
- `sessions: Dict[str, ClientSession]` - Active client sessions keyed by `server_id`
- `exit_stacks: Dict[str, AsyncExitStack]` - Lifecycle management for async resources
- `tool_map: Dict[str, BaseTool]` - Registry of available tools from all connected servers

**Key methods:**
- `connect_sse(server_url, server_id)` - Connect via HTTP Server-Sent Events
- `connect_stdio(command, args, server_id)` - Connect via stdin/stdout pipes
- `disconnect(server_id)` - Close connection and remove associated tools
- `list_tools()` - Query all connected servers for available tools
- `_initialize_and_list_tools(server_id)` - Initialize session and populate tool_map

**Sources:** [app/tool/mcp.py:37-195]()

### MCPClients Connection Lifecycle

```mermaid
sequenceDiagram
    participant Agent as "Agent<br/>(Manus/MCPAgent)"
    participant MCPClients as "MCPClients<br/>app.tool.mcp"
    participant ExitStack as "AsyncExitStack"
    participant Transport as "Transport<br/>(SSE/stdio)"
    participant Session as "ClientSession<br/>mcp.ClientSession"
    participant Server as "MCP Server"
    
    Agent->>MCPClients: connect_sse(url, server_id)<br/>or connect_stdio(cmd, args, server_id)
    
    alt "If server_id already connected"
        MCPClients->>MCPClients: disconnect(server_id)
        MCPClients->>ExitStack: aclose()
        MCPClients->>MCPClients: remove tools from tool_map
    end
    
    MCPClients->>ExitStack: AsyncExitStack()
    MCPClients->>ExitStack: Store in exit_stacks[server_id]
    
    alt "SSE Transport"
        MCPClients->>Transport: sse_client(url)
    else "Stdio Transport"
        MCPClients->>Transport: stdio_client(command, args)
    end
    
    MCPClients->>ExitStack: enter_async_context(streams)
    MCPClients->>Session: ClientSession(*streams)
    MCPClients->>ExitStack: enter_async_context(session)
    MCPClients->>MCPClients: Store session in sessions[server_id]
    
    MCPClients->>Session: initialize()
    Session->>Server: initialize message
    Server-->>Session: server capabilities
    
    MCPClients->>Session: list_tools()
    Session->>Server: list_tools request
    Server-->>Session: ListToolsResult
    
    loop "For each tool in response.tools"
        MCPClients->>MCPClients: Create MCPClientTool<br/>name=mcp_{server_id}_{original_name}
        MCPClients->>MCPClients: tool_map[tool_name] = MCPClientTool
    end
    
    MCPClients->>MCPClients: Update self.tools tuple
    MCPClients-->>Agent: Connection complete
    
    Note over Agent,Server: Agent can now execute tools
    
    Agent->>MCPClients: execute(name="mcp_server1_bash", args)
    MCPClients->>MCPClients: Get tool from tool_map
    MCPClients->>Session: call_tool(original_name, args)
    Session->>Server: call_tool RPC
    Server-->>Session: ToolResult
    Session-->>MCPClients: ToolResult
    MCPClients-->>Agent: ToolResult
    
    Agent->>MCPClients: disconnect(server_id)
    MCPClients->>ExitStack: aclose()
    Note over ExitStack: Cleanup: close session,<br/>close transport streams
    MCPClients->>MCPClients: sessions.pop(server_id)
    MCPClients->>MCPClients: exit_stacks.pop(server_id)
    MCPClients->>MCPClients: Remove tools where v.server_id == server_id
    MCPClients-->>Agent: Disconnection complete
```

**Sources:** [app/tool/mcp.py:50-96](), [app/tool/mcp.py:97-127](), [app/tool/mcp.py:155-194]()

### MCPClientTool Class

`MCPClientTool` is a proxy class that implements the `BaseTool` interface while delegating execution to a remote MCP server via RPC.

**Key attributes:**
- `session: Optional[ClientSession]` - Reference to the client session for RPC calls
- `server_id: str` - Identifier of the server this tool belongs to
- `original_name: str` - Tool name on the remote server (before sanitization/prefixing)
- `name: str` - Local tool name (`mcp_{server_id}_{original_name}`)
- `description: str` - Tool description from server metadata
- `parameters: dict` - JSON Schema for tool parameters

**Key methods:**
- `execute(**kwargs)` - Make RPC call via `session.call_tool(original_name, kwargs)`

The `execute()` method at [app/tool/mcp.py:21-34]() handles the remote execution and converts the MCP response to a `ToolResult`:

```python
async def execute(self, **kwargs) -> ToolResult:
    if not self.session:
        return ToolResult(error="Not connected to MCP server")
    
    try:
        result = await self.session.call_tool(self.original_name, kwargs)
        content_str = ", ".join(
            item.text for item in result.content if isinstance(item, TextContent)
        )
        return ToolResult(output=content_str or "No output returned.")
    except Exception as e:
        return ToolResult(error=f"Error executing tool: {str(e)}")
```

**Sources:** [app/tool/mcp.py:14-35]()

### Transport Mechanisms

OpenManus supports two transport mechanisms for MCP connections:

| Transport | Use Case | Connection Parameters | Implementation |
|-----------|----------|----------------------|----------------|
| **SSE** (Server-Sent Events) | Network-based servers, remote services | `server_url` (e.g., `http://127.0.0.1:8000/sse`) | [app/tool/mcp.py:50-69]() |
| **stdio** | Local processes, subprocess-based servers | `command` (executable path), `args` (command arguments) | [app/tool/mcp.py:71-95]() |

**SSE Transport** uses HTTP-based Server-Sent Events:
- Client connects to HTTP endpoint
- Server streams events over long-lived connection
- Suitable for remote servers, containerized services
- Example: `await mcp_clients.connect_sse("http://localhost:8000/sse", "remote_server")`

**stdio Transport** uses process stdin/stdout:
- Client spawns subprocess with specified command
- Communication via standard input/output pipes
- Suitable for local tools, Python modules
- Example: `await mcp_clients.connect_stdio(sys.executable, ["-m", "app.mcp.server"], "local_server")`

**Sources:** [app/tool/mcp.py:50-95](), [run_mcp.py:28-34]()

### Tool Name Sanitization

When tools are discovered from an MCP server, their names are prefixed and sanitized to prevent conflicts when connecting to multiple servers:

1. **Prefix**: `mcp_{server_id}_{original_name}`
2. **Sanitize**: Replace invalid characters with underscores
3. **Deduplicate**: Remove consecutive underscores
4. **Trim**: Remove leading/trailing underscores
5. **Truncate**: Limit to 64 characters

The sanitization logic at [app/tool/mcp.py:128-145]() ensures tool names are valid Python identifiers:

```python
def _sanitize_tool_name(self, name: str) -> str:
    import re
    sanitized = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
    sanitized = re.sub(r"_+", "_", sanitized)
    sanitized = sanitized.strip("_")
    if len(sanitized) > 64:
        sanitized = sanitized[:64]
    return sanitized
```

**Sources:** [app/tool/mcp.py:109-145]()

## Server-Side Implementation

The server-side implementation exposes OpenManus tools via the MCP protocol, allowing external MCP clients to discover and execute local tools.

### MCPServer Class

The `MCPServer` class at [app/mcp/server.py:24-161]() wraps FastMCP to expose OpenManus tools as an MCP server.

**Key attributes:**
- `server: FastMCP` - FastMCP instance handling protocol details
- `tools: Dict[str, BaseTool]` - Registry of available tools

**Default tools registered:**
- `bash` - Execute shell commands ([app/tool/bash.py]())
- `browser` - Web automation ([app/tool/browser_use_tool.py]())
- `editor` - File editing with string replacement ([app/tool/str_replace_editor.py]())
- `terminate` - Signal completion ([app/tool/terminate.py]())

**Key methods:**
- `register_tool(tool, method_name)` - Register a single tool with the server
- `register_all_tools()` - Register all tools in the `tools` dictionary
- `run(transport)` - Start the MCP server
- `cleanup()` - Clean up resources (closes browser context)

**Sources:** [app/mcp/server.py:24-161]()

### Tool Registration Architecture

```mermaid
graph TB
    subgraph MCPServerInit["MCPServer Initialization"]
        ServerClass["MCPServer.__init__()<br/>app.mcp.server:27-35"]
        FastMCPInstance["FastMCP(name='openmanus')<br/>mcp.server.fastmcp"]
        ToolRegistry["self.tools: Dict[str, BaseTool]"]
        
        BashInstance["self.tools['bash'] = Bash()"]
        BrowserInstance["self.tools['browser'] = BrowserUseTool()"]
        EditorInstance["self.tools['editor'] = StrReplaceEditor()"]
        TerminateInstance["self.tools['terminate'] = Terminate()"]
    end
    
    subgraph RegistrationProcess["Tool Registration Process"]
        RegisterMethod["register_tool(tool, method_name)<br/>app.mcp.server:37-76"]
        
        GetToolParam["tool.to_param()<br/>Get function metadata"]
        
        CreateAsyncWrapper["async def tool_method(**kwargs)<br/>line 44"]
        ExecuteTool["result = await tool.execute(**kwargs)<br/>line 46"]
        FormatResult["json.dumps(result.model_dump())<br/>line 52"]
        
        BuildDocstring["_build_docstring(tool_function)<br/>line 78-98"]
        BuildSignature["_build_signature(tool_function)<br/>line 100-136"]
        
        SetMetadata["tool_method.__name__<br/>tool_method.__doc__<br/>tool_method.__signature__"]
        
        RegisterWithFastMCP["self.server.tool()(tool_method)<br/>line 75"]
    end
    
    subgraph RuntimeExecution["Runtime Execution"]
        MCPClient["External MCP Client"]
        FastMCPRouter["FastMCP Protocol Handler"]
        ToolMethodExec["tool_method(**kwargs)"]
        BaseToolExec["BaseTool.execute(**kwargs)"]
        ResultReturn["JSON-formatted ToolResult"]
    end
    
    ServerClass --> FastMCPInstance
    ServerClass --> ToolRegistry
    ServerClass --> BashInstance
    ServerClass --> BrowserInstance
    ServerClass --> EditorInstance
    ServerClass --> TerminateInstance
    
    RegisterMethod --> GetToolParam
    GetToolParam --> CreateAsyncWrapper
    CreateAsyncWrapper --> ExecuteTool
    ExecuteTool --> FormatResult
    
    RegisterMethod --> BuildDocstring
    RegisterMethod --> BuildSignature
    BuildDocstring --> SetMetadata
    BuildSignature --> SetMetadata
    
    SetMetadata --> RegisterWithFastMCP
    
    MCPClient --> FastMCPRouter
    FastMCPRouter --> ToolMethodExec
    ToolMethodExec --> BaseToolExec
    BaseToolExec --> ResultReturn
    ResultReturn --> MCPClient
```

**Sources:** [app/mcp/server.py:27-76](), [app/mcp/server.py:78-136]()

### Tool Registration Details

The `register_tool()` method at [app/mcp/server.py:37-76]() performs several steps to convert a `BaseTool` into an MCP-compatible tool:

1. **Extract Metadata**: Call `tool.to_param()` to get the tool's function schema
2. **Create Async Wrapper**: Define an async function that calls `tool.execute()`
3. **Build Documentation**: Generate docstring from tool description and parameters
4. **Build Signature**: Create Python function signature from JSON Schema parameters
5. **Set Metadata**: Attach `__name__`, `__doc__`, `__signature__` to the wrapper function
6. **Register with FastMCP**: Call `self.server.tool()` decorator to register the tool

The docstring builder at [app/mcp/server.py:78-98]() creates formatted documentation:

```
<description>

Parameters:
    <param_name> (<type>) (required|optional): <description>
    ...
```

The signature builder at [app/mcp/server.py:100-136]() maps JSON Schema types to Python types:

| JSON Schema Type | Python Annotation |
|-----------------|------------------|
| `string` | `str` |
| `integer` | `int` |
| `number` | `float` |
| `boolean` | `bool` |
| `object` | `dict` |
| `array` | `list` |
| (other) | `Any` |

**Sources:** [app/mcp/server.py:37-136]()

### Server Execution

The MCP server can be started in two ways:

1. **Direct execution**: `python -m app.mcp.server --transport stdio`
2. **Module import**: Used by `run_mcp.py` for stdio connections

The `run()` method at [app/mcp/server.py:150-160]() performs startup:

```python
def run(self, transport: str = "stdio") -> None:
    self.register_all_tools()
    atexit.register(lambda: asyncio.run(self.cleanup()))
    logger.info(f"Starting OpenManus server ({transport} mode)")
    self.server.run(transport=transport)
```

The server registers an `atexit` handler to ensure cleanup occurs even on abrupt termination.

**Sources:** [app/mcp/server.py:150-181]()

## MCP Protocol Specification

The MCP protocol defines three core RPC methods for tool interaction:

### Protocol Messages

| Method | Purpose | Request Parameters | Response |
|--------|---------|-------------------|----------|
| `initialize()` | Handshake between client and server | Client capabilities | Server capabilities, protocol version |
| `list_tools()` | Discover available tools | None | `ListToolsResult` with tool metadata |
| `call_tool()` | Execute a tool | `name: str`, `arguments: dict` | `CallToolResult` with content/error |

**Sources:** [app/tool/mcp.py:97-127]()

### initialize() - Connection Handshake

Called immediately after establishing transport connection. Exchanges capabilities between client and server.

```python
# Client side (app/tool/mcp.py:103)
session = ClientSession(read, write)
await session.initialize()
```

The initialization establishes protocol version compatibility and negotiates features supported by both sides.

**Sources:** [app/tool/mcp.py:103]()

### list_tools() - Tool Discovery

Returns metadata for all tools available on the server, including names, descriptions, and parameter schemas.

```python
# Client side (app/tool/mcp.py:104, 147-153)
response = await session.list_tools()
# response.tools is a list of Tool objects with:
# - name: str
# - description: str
# - inputSchema: dict (JSON Schema)
```

The `MCPClients` class calls `list_tools()` during connection to populate its `tool_map`:

```python
for tool in response.tools:
    original_name = tool.name
    tool_name = f"mcp_{server_id}_{original_name}"
    server_tool = MCPClientTool(
        name=tool_name,
        description=tool.description,
        parameters=tool.inputSchema,
        session=session,
        server_id=server_id,
        original_name=original_name,
    )
    self.tool_map[tool_name] = server_tool
```

**Sources:** [app/tool/mcp.py:104](), [app/tool/mcp.py:107-120](), [app/tool/mcp.py:147-153]()

### call_tool() - Remote Procedure Call

Executes a tool on the server with provided arguments and returns the result.

```python
# Client side (app/tool/mcp.py:28)
result = await self.session.call_tool(self.original_name, kwargs)
# result.content is a list of Content objects (TextContent, ImageContent, etc.)
```

The `MCPClientTool.execute()` method extracts text content from the response:

```python
content_str = ", ".join(
    item.text for item in result.content if isinstance(item, TextContent)
)
return ToolResult(output=content_str or "No output returned.")
```

**Sources:** [app/tool/mcp.py:28-32]()

### Protocol Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCPClients<br/>app.tool.mcp"
    participant Session as "ClientSession<br/>mcp.ClientSession"
    participant Transport as "Transport<br/>(SSE/stdio)"
    participant Server as "FastMCP Server<br/>mcp.server.fastmcp"
    participant Tool as "BaseTool<br/>(Bash/Browser/etc)"
    
    Note over Client,Server: Connection Phase
    
    Client->>Transport: Open connection<br/>(HTTP or subprocess)
    Transport-->>Client: read/write streams
    
    Client->>Session: ClientSession(read, write)
    
    Client->>Session: initialize()
    Session->>Transport: JSON-RPC: initialize
    Transport->>Server: initialize request
    Server-->>Transport: server capabilities
    Transport-->>Session: initialize response
    Session-->>Client: initialized
    
    Note over Client,Server: Discovery Phase
    
    Client->>Session: list_tools()
    Session->>Transport: JSON-RPC: tools/list
    Transport->>Server: list_tools request
    Server-->>Transport: ListToolsResult
    Note over Server: tools: [<br/>  {name, description, inputSchema},<br/>  ...<br/>]
    Transport-->>Session: tool list
    Session-->>Client: ListToolsResult
    
    Client->>Client: Create MCPClientTool proxies<br/>for each discovered tool
    
    Note over Client,Server: Execution Phase
    
    Client->>Session: call_tool(name, arguments)
    Session->>Transport: JSON-RPC: tools/call
    Note over Session: {<br/>  method: "tools/call",<br/>  params: {<br/>    name: "bash",<br/>    arguments: {command: "ls"}<br/>  }<br/>}
    Transport->>Server: call_tool request
    Server->>Tool: execute(**arguments)
    Tool-->>Server: ToolResult
    Server-->>Transport: CallToolResult
    Note over Server: {<br/>  content: [<br/>    {type: "text", text: "output"}<br/>  ]<br/>}
    Transport-->>Session: tool result
    Session-->>Client: CallToolResult
    Client->>Client: Extract text from content[]
    Client-->>Client: ToolResult(output=text)
    
    Note over Client,Server: Cleanup Phase
    
    Client->>Session: Close session
    Session->>Transport: Close streams
    Transport-->>Client: Closed
```

**Sources:** [app/tool/mcp.py:50-127]()

## Integration with Agents

Three agent types in OpenManus use MCP tools: `Manus`, `MCPAgent`, and `SandboxManus`.

### MCPAgent - MCP-Focused Agent

The `MCPAgent` at [app/agent/mcp.py:13-186]() is specifically designed for MCP workflows. It features:

**Periodic Tool Refresh**: Every 5 steps, the agent refreshes its tool list to detect server-side changes:

```python
# app/agent/mcp.py:142-149
if self.current_step % self._refresh_tools_interval == 0:
    await self._refresh_tools()
    if not self.mcp_clients.tool_map:
        logger.info("MCP service has shut down, ending interaction")
        self.state = AgentState.FINISHED
        return False
```

**Dynamic Tool Tracking**: Maintains `tool_schemas` dictionary to detect added, removed, or changed tools:

```python
# app/agent/mcp.py:87-132
async def _refresh_tools(self) -> Tuple[List[str], List[str]]:
    response = await self.mcp_clients.list_tools()
    current_tools = {tool.name: tool.inputSchema for tool in response.tools}
    
    current_names = set(current_tools.keys())
    previous_names = set(self.tool_schemas.keys())
    
    added_tools = list(current_names - previous_names)
    removed_tools = list(previous_names - current_names)
    
    if added_tools:
        self.memory.add_message(
            Message.system_message(f"New tools available: {', '.join(added_tools)}")
        )
```

**Automatic Cleanup**: Ensures MCP connections are closed even on errors:

```python
# app/agent/mcp.py:178-185
async def run(self, request: Optional[str] = None) -> str:
    try:
        result = await super().run(request)
        return result
    finally:
        await self.cleanup()
```

**Sources:** [app/agent/mcp.py:13-186]()

### Manus Agent with MCP

The `Manus` agent can optionally connect to MCP servers to augment its already-rich toolset. MCP tools are added alongside local tools:

```python
# app/agent/manus.py (referenced in diagrams)
async def create(cls, ...):
    # Initialize local tools
    tools.add_tools(Bash(), Terminate(), AskHuman(), ...)
    
    # Optionally connect to MCP servers
    if config.mcp_config.servers:
        await agent.connect_mcp_servers()
```

Unlike `MCPAgent`, `Manus` does not perform periodic tool refresh - it treats MCP tools as static once connected.

**Sources:** High-level diagrams, [app/agent/manus.py]()

### MCPAgent Entry Point

The `run_mcp.py` script at [run_mcp.py:1-117]() provides a dedicated entry point for MCP workflows:

```python
# run_mcp.py:91-112
async def run_mcp() -> None:
    args = parse_args()
    runner = MCPRunner()
    
    try:
        await runner.initialize(args.connection, args.server_url)
        
        if args.prompt:
            await runner.run_single_prompt(args.prompt)
        elif args.interactive:
            await runner.run_interactive()
        else:
            await runner.run_default()
    finally:
        await runner.cleanup()
```

**Command-line options:**
- `--connection {stdio,sse}` - Transport type
- `--server-url URL` - SSE endpoint (default: `http://127.0.0.1:8000/sse`)
- `--interactive` - Interactive mode with multiple prompts
- `--prompt TEXT` - Single-shot execution

**Sources:** [run_mcp.py:1-117]()

## Configuration

MCP servers are configured via JSON files. The example at [config/mcp.example.json:1-8]() shows the structure:

```json
{
    "mcpServers": {
      "server1": {
        "type": "sse",
        "url": "http://localhost:8000/sse"
      }
    }
}
```

**Configuration fields:**
- `mcpServers` - Dictionary of server configurations keyed by server ID
- `type` - Transport type: `"sse"` or `"stdio"`
- `url` - HTTP endpoint for SSE connections
- `command` - Executable path for stdio connections (not shown in example)
- `args` - Command arguments for stdio connections (not shown in example)

The configuration is loaded via `config.mcp_config.servers` and used by agents during initialization.

**Sources:** [config/mcp.example.json:1-8](), [run_mcp.py:16]()

## Error Handling and Lifecycle Management

### AsyncExitStack for Resource Cleanup

The `MCPClients` class uses `AsyncExitStack` to ensure proper cleanup of resources:

```python
# app/tool/mcp.py:61-67
exit_stack = AsyncExitStack()
self.exit_stacks[server_id] = exit_stack

streams_context = sse_client(url=server_url)
streams = await exit_stack.enter_async_context(streams_context)
session = await exit_stack.enter_async_context(ClientSession(*streams))
```

When disconnecting, the exit stack handles cleanup automatically:

```python
# app/tool/mcp.py:160-172
exit_stack = self.exit_stacks.get(server_id)
if exit_stack:
    try:
        await exit_stack.aclose()
    except RuntimeError as e:
        if "cancel scope" in str(e).lower():
            logger.warning(f"Cancel scope error during disconnect from {server_id}")
        else:
            raise
```

**Sources:** [app/tool/mcp.py:61-67](), [app/tool/mcp.py:160-172]()

### Tool Execution Error Handling

The `MCPClientTool.execute()` method catches exceptions and returns them as `ToolResult` errors:

```python
# app/tool/mcp.py:21-34
async def execute(self, **kwargs) -> ToolResult:
    if not self.session:
        return ToolResult(error="Not connected to MCP server")
    
    try:
        result = await self.session.call_tool(self.original_name, kwargs)
        # ... process result ...
    except Exception as e:
        return ToolResult(error=f"Error executing tool: {str(e)}")
```

This ensures that MCP tool failures are handled gracefully within the agent's execution loop.

**Sources:** [app/tool/mcp.py:21-34]()

### Server-Side Cleanup

The `MCPServer` registers an `atexit` handler to clean up resources when the server process terminates:

```python
# app/mcp/server.py:138-143, 156
async def cleanup(self) -> None:
    if "browser" in self.tools and hasattr(self.tools["browser"], "cleanup"):
        await self.tools["browser"].cleanup()

def run(self, transport: str = "stdio") -> None:
    atexit.register(lambda: asyncio.run(self.cleanup()))
```

Only the browser tool requires cleanup (to close Playwright browser contexts). Other tools are stateless.

**Sources:** [app/mcp/server.py:138-143](), [app/mcp/server.py:156]()

## Summary

The MCP implementation in OpenManus provides a complete bidirectional tool integration system:

**Client capabilities:**
- Connect to multiple MCP servers simultaneously via SSE or stdio
- Dynamic tool discovery with automatic proxy creation
- Tool name sanitization to prevent conflicts
- Lifecycle management via AsyncExitStack
- Periodic tool refresh (MCPAgent only)

**Server capabilities:**
- Expose local tools (Bash, BrowserUseTool, StrReplaceEditor, Terminate) via MCP
- Automatic metadata generation from BaseTool definitions
- JSON-RPC protocol handling via FastMCP
- Graceful cleanup with atexit handlers

**Protocol support:**
- Standard MCP methods: initialize, list_tools, call_tool
- Both SSE (network) and stdio (subprocess) transports
- JSON Schema parameter validation
- Text and multimodal content responses

This architecture enables OpenManus to both extend its capabilities by connecting to third-party MCP servers and to serve as an MCP tool provider for other clients.

**Sources:** [app/tool/mcp.py:1-195](), [app/mcp/server.py:1-181](), [app/agent/mcp.py:1-186]()

---

# Page: MCP Client Architecture

# MCP Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/mcp.py](app/agent/mcp.py)
- [app/mcp/__init__.py](app/mcp/__init__.py)
- [app/mcp/server.py](app/mcp/server.py)
- [app/tool/mcp.py](app/tool/mcp.py)
- [app/tool/tool_collection.py](app/tool/tool_collection.py)
- [config/mcp.example.json](config/mcp.example.json)
- [main.py](main.py)
- [run_mcp.py](run_mcp.py)

</details>



## Purpose and Scope

This document describes the MCP (Model Context Protocol) client architecture in OpenManus, focusing on the `MCPClients` connection manager and `MCPClientTool` proxy pattern that enable OpenManus agents to consume tools from external MCP servers. This covers connection establishment, session management, multi-server support, and dynamic tool discovery.

For information about OpenManus acting as an MCP server to expose its tools, see [MCP Server Implementation](#6.2). For details on how agents integrate MCP tools into their execution flow, see [MCP Tool Integration](#6.3).

---

## Architecture Overview

The MCP client architecture consists of three primary components:

| Component | File | Purpose |
|-----------|------|---------|
| `MCPClients` | [app/tool/mcp.py:37-194]() | Connection manager that maintains sessions to multiple MCP servers |
| `MCPClientTool` | [app/tool/mcp.py:14-35]() | Proxy tool that forwards execution requests to remote MCP servers |
| `MCPAgent` | [app/agent/mcp.py:13-186]() | Agent that uses MCP clients and handles tool lifecycle |

```mermaid
graph TB
    subgraph "OpenManus Agent Layer"
        MCPAgent["MCPAgent<br/>(app/agent/mcp.py)"]
        Manus["Manus Agent<br/>(app/agent/manus.py)"]
    end
    
    subgraph "MCP Client Layer"
        MCPClients["MCPClients<br/>(connection manager)"]
        
        subgraph "Connection State"
            Sessions["sessions: Dict[str, ClientSession]"]
            ExitStacks["exit_stacks: Dict[str, AsyncExitStack]"]
            ToolMap["tool_map: Dict[str, MCPClientTool]"]
        end
        
        subgraph "Transport Layer"
            SSE["sse_client()<br/>(SSE transport)"]
            STDIO["stdio_client()<br/>(STDIO transport)"]
        end
    end
    
    subgraph "Tool Proxy Layer"
        MCPClientTool1["MCPClientTool<br/>mcp_server1_tool_a"]
        MCPClientTool2["MCPClientTool<br/>mcp_server1_tool_b"]
        MCPClientTool3["MCPClientTool<br/>mcp_server2_tool_x"]
    end
    
    subgraph "External MCP Servers"
        Server1["MCP Server 1<br/>(STDIO process)"]
        Server2["MCP Server 2<br/>(HTTP/SSE endpoint)"]
    end
    
    MCPAgent --> MCPClients
    Manus --> MCPClients
    
    MCPClients --> Sessions
    MCPClients --> ExitStacks
    MCPClients --> ToolMap
    
    MCPClients -->|"connect_stdio()"| STDIO
    MCPClients -->|"connect_sse()"| SSE
    
    STDIO -.->|"spawns subprocess"| Server1
    SSE -.->|"HTTP connection"| Server2
    
    ToolMap --> MCPClientTool1
    ToolMap --> MCPClientTool2
    ToolMap --> MCPClientTool3
    
    MCPClientTool1 -.->|"session.call_tool()"| Server1
    MCPClientTool2 -.->|"session.call_tool()"| Server1
    MCPClientTool3 -.->|"session.call_tool()"| Server2
```

**Sources:** [app/tool/mcp.py:1-194](), [app/agent/mcp.py:1-186]()

---

## MCPClients Connection Manager

The `MCPClients` class extends `ToolCollection` and manages concurrent connections to multiple MCP servers. Each server connection maintains its own session, exit stack, and set of tools.

### Class Definition

```python
class MCPClients(ToolCollection):
    sessions: Dict[str, ClientSession] = {}
    exit_stacks: Dict[str, AsyncExitStack] = {}
    description: str = "MCP client tools for server interaction"
```

The class maintains three critical data structures:

| Structure | Type | Purpose |
|-----------|------|---------|
| `sessions` | `Dict[str, ClientSession]` | Maps server_id to active MCP client sessions |
| `exit_stacks` | `Dict[str, AsyncExitStack]` | Manages async resource cleanup per server |
| `tool_map` | `Dict[str, MCPClientTool]` | Maps sanitized tool names to tool proxies (inherited from `ToolCollection`) |

**Sources:** [app/tool/mcp.py:37-49](), [app/tool/tool_collection.py:9-18]()

### Session Management

Each MCP server connection creates a `ClientSession` object from the `mcp` library. Sessions are stored with a unique `server_id` identifier:

```mermaid
graph LR
    subgraph "Server Identification"
        ID1["server_id = 'server1'"]
        ID2["server_id = 'http://localhost:8000'"]
    end
    
    subgraph "Session Dictionary"
        Sessions["sessions: Dict[str, ClientSession]"]
    end
    
    subgraph "Active Sessions"
        S1["ClientSession<br/>(server1)"]
        S2["ClientSession<br/>(localhost:8000)"]
    end
    
    ID1 --> Sessions
    ID2 --> Sessions
    Sessions --> S1
    Sessions --> S2
```

The `server_id` defaults to the connection identifier (command for STDIO, URL for SSE) if not explicitly provided [app/tool/mcp.py:55](), [app/tool/mcp.py:78]().

**Sources:** [app/tool/mcp.py:50-96]()

### Exit Stack Management

`AsyncExitStack` objects manage the async context managers for each connection, ensuring proper cleanup of resources:

```python
exit_stack = AsyncExitStack()
self.exit_stacks[server_id] = exit_stack

# Resources are registered with the exit stack
streams_context = sse_client(url=server_url)
streams = await exit_stack.enter_async_context(streams_context)
session = await exit_stack.enter_async_context(ClientSession(*streams))
```

The exit stack pattern ensures that all resources (network connections, subprocess pipes, sessions) are properly closed when a server is disconnected [app/tool/mcp.py:162-173]().

**Sources:** [app/tool/mcp.py:61-66](), [app/tool/mcp.py:84-92](), [app/tool/mcp.py:155-194]()

---

## Connection Protocols

OpenManus supports two transport protocols for MCP connections:

### STDIO Transport

STDIO transport spawns a subprocess and communicates via standard input/output pipes:

```python
async def connect_stdio(
    self, command: str, args: List[str], server_id: str = ""
) -> None:
    """Connect to an MCP server using stdio transport."""
    server_params = StdioServerParameters(command=command, args=args)
    stdio_transport = await exit_stack.enter_async_context(
        stdio_client(server_params)
    )
    read, write = stdio_transport
    session = await exit_stack.enter_async_context(ClientSession(read, write))
```

**Usage Example:**
```python
await mcp_clients.connect_stdio(
    command=sys.executable,
    args=["-m", "app.mcp.server"],
    server_id="local_server"
)
```

**Sources:** [app/tool/mcp.py:71-95](), [run_mcp.py:28-32]()

### SSE Transport

SSE (Server-Sent Events) transport connects to an HTTP endpoint that implements the MCP protocol over SSE:

```python
async def connect_sse(self, server_url: str, server_id: str = "") -> None:
    """Connect to an MCP server using SSE transport."""
    streams_context = sse_client(url=server_url)
    streams = await exit_stack.enter_async_context(streams_context)
    session = await exit_stack.enter_async_context(ClientSession(*streams))
```

**Usage Example:**
```python
await mcp_clients.connect_sse(
    server_url="http://localhost:8000/sse",
    server_id="remote_server"
)
```

**Sources:** [app/tool/mcp.py:50-69](), [run_mcp.py:33-34]()

### Transport Selection

The choice of transport depends on the MCP server deployment:

| Transport | Use Case | Connection Method |
|-----------|----------|-------------------|
| STDIO | Local Python module or binary | Subprocess with pipe communication |
| SSE | Remote HTTP service | HTTP connection with Server-Sent Events |

**Sources:** [app/tool/mcp.py:4-6](), [run_mcp.py:69-88]()

---

## Tool Discovery and Registration

After establishing a connection, `MCPClients` automatically discovers and registers all available tools from the server.

### Discovery Flow

```mermaid
sequenceDiagram
    participant MC as "MCPClients"
    participant ES as "AsyncExitStack"
    participant S as "ClientSession"
    participant MCP as "MCP Server"
    
    Note over MC: connect_stdio() or connect_sse()
    MC->>ES: enter_async_context(transport)
    MC->>ES: enter_async_context(ClientSession)
    ES-->>MC: session
    
    MC->>MC: _initialize_and_list_tools(server_id)
    MC->>S: initialize()
    S->>MCP: Initialize handshake
    MCP-->>S: Capabilities
    
    MC->>S: list_tools()
    S->>MCP: List tools request
    MCP-->>S: ListToolsResult
    S-->>MC: response.tools
    
    loop For each tool
        MC->>MC: Create MCPClientTool
        MC->>MC: Sanitize tool name
        MC->>MC: Add to tool_map
    end
    
    MC->>MC: Update tools tuple
```

**Sources:** [app/tool/mcp.py:97-126]()

### Tool Name Sanitization

To ensure tool names are valid identifiers and prevent collisions, `MCPClients` applies a sanitization process:

```python
def _sanitize_tool_name(self, name: str) -> str:
    """Sanitize tool name to match MCPClientTool requirements."""
    import re
    
    # Replace invalid characters with underscores
    sanitized = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
    
    # Remove consecutive underscores
    sanitized = re.sub(r"_+", "_", sanitized)
    
    # Remove leading/trailing underscores
    sanitized = sanitized.strip("_")
    
    # Truncate to 64 characters if needed
    if len(sanitized) > 64:
        sanitized = sanitized[:64]
    
    return sanitized
```

**Sanitization Rules:**
1. Replace non-alphanumeric characters (except `_` and `-`) with underscores
2. Collapse consecutive underscores into single underscores
3. Strip leading and trailing underscores
4. Truncate to maximum 64 characters

**Sources:** [app/tool/mcp.py:128-145]()

### Tool Namespacing

To prevent name collisions when connecting to multiple servers, tools are namespaced with a prefix:

```python
original_name = tool.name
tool_name = f"mcp_{server_id}_{original_name}"
tool_name = self._sanitize_tool_name(tool_name)
```

**Example:**
- Server ID: `filesystem_server`
- Original tool name: `read-file`
- Final tool name: `mcp_filesystem_server_read_file`

This ensures unique tool names across all connected servers while preserving the original name for communication with the server [app/tool/mcp.py:109-110]().

**Sources:** [app/tool/mcp.py:106-120]()

---

## MCPClientTool Proxy Pattern

`MCPClientTool` acts as a proxy that forwards tool execution requests to the remote MCP server via the session.

### Tool Structure

```python
class MCPClientTool(BaseTool):
    """Represents a tool proxy that can be called on the MCP server from the client side."""
    
    session: Optional[ClientSession] = None
    server_id: str = ""
    original_name: str = ""
```

**Key Fields:**

| Field | Purpose |
|-------|---------|
| `session` | Reference to the `ClientSession` for making remote calls |
| `server_id` | Identifier of the server providing this tool |
| `original_name` | Unmodified tool name as known by the server |
| `name` | Sanitized and namespaced tool name (inherited from `BaseTool`) |
| `description` | Tool description (inherited from `BaseTool`) |
| `parameters` | JSON schema for tool parameters (inherited from `BaseTool`) |

**Sources:** [app/tool/mcp.py:14-20]()

### Execution Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant TC as "ToolCollection"
    participant MCT as "MCPClientTool"
    participant Session as "ClientSession"
    participant Server as "MCP Server"
    
    Agent->>TC: execute(name="mcp_server1_read_file", tool_input={...})
    TC->>MCT: execute(**kwargs)
    
    alt Session exists
        MCT->>Session: call_tool(original_name="read-file", kwargs)
        Session->>Server: Tool call request
        Server-->>Session: Tool result
        Session-->>MCT: result
        
        MCT->>MCT: Extract TextContent
        MCT-->>TC: ToolResult(output="...")
    else No session
        MCT-->>TC: ToolResult(error="Not connected")
    end
    
    TC-->>Agent: ToolResult
```

**Sources:** [app/tool/mcp.py:21-34](), [app/tool/tool_collection.py:25-35]()

### Remote Call Execution

The `execute` method forwards the call to the MCP server using the original tool name:

```python
async def execute(self, **kwargs) -> ToolResult:
    """Execute the tool by making a remote call to the MCP server."""
    if not self.session:
        return ToolResult(error="Not connected to MCP server")
    
    try:
        logger.info(f"Executing tool: {self.original_name}")
        result = await self.session.call_tool(self.original_name, kwargs)
        content_str = ", ".join(
            item.text for item in result.content if isinstance(item, TextContent)
        )
        return ToolResult(output=content_str or "No output returned.")
    except Exception as e:
        return ToolResult(error=f"Error executing tool: {str(e)}")
```

Note that `self.original_name` (e.g., `read-file`) is used for the server call, not `self.name` (e.g., `mcp_filesystem_server_read_file`) [app/tool/mcp.py:28]().

**Sources:** [app/tool/mcp.py:21-34]()

---

## Multi-Server Support

`MCPClients` supports concurrent connections to multiple MCP servers, with each server maintaining independent state.

### Concurrent Server Architecture

```mermaid
graph TB
    subgraph "MCPClients Instance"
        Sessions["sessions: Dict"]
        ExitStacks["exit_stacks: Dict"]
        ToolMap["tool_map: Dict"]
    end
    
    subgraph "Server 1 Resources"
        S1["server_id: 'filesystem'"]
        Sess1["ClientSession"]
        ES1["AsyncExitStack"]
        T1a["mcp_filesystem_read_file"]
        T1b["mcp_filesystem_write_file"]
    end
    
    subgraph "Server 2 Resources"
        S2["server_id: 'database'"]
        Sess2["ClientSession"]
        ES2["AsyncExitStack"]
        T2a["mcp_database_query"]
        T2b["mcp_database_insert"]
    end
    
    subgraph "Server 3 Resources"
        S3["server_id: 'api_server'"]
        Sess3["ClientSession"]
        ES3["AsyncExitStack"]
        T3a["mcp_api_server_get"]
    end
    
    Sessions --> Sess1
    Sessions --> Sess2
    Sessions --> Sess3
    
    ExitStacks --> ES1
    ExitStacks --> ES2
    ExitStacks --> ES3
    
    ToolMap --> T1a
    ToolMap --> T1b
    ToolMap --> T2a
    ToolMap --> T2b
    ToolMap --> T3a
```

**Sources:** [app/tool/mcp.py:37-49]()

### Server-Specific Disconnection

Individual servers can be disconnected without affecting other connections:

```python
async def disconnect(self, server_id: str = "") -> None:
    """Disconnect from a specific MCP server or all servers if no server_id provided."""
    if server_id:
        # Disconnect specific server
        if server_id in self.sessions:
            exit_stack = self.exit_stacks.get(server_id)
            if exit_stack:
                await exit_stack.aclose()
            
            # Clean up references
            self.sessions.pop(server_id, None)
            self.exit_stacks.pop(server_id, None)
            
            # Remove tools associated with this server
            self.tool_map = {
                k: v
                for k, v in self.tool_map.items()
                if v.server_id != server_id
            }
            self.tools = tuple(self.tool_map.values())
    else:
        # Disconnect from all servers
        for sid in sorted(list(self.sessions.keys())):
            await self.disconnect(sid)
```

Tools are filtered by `server_id` to ensure only the disconnected server's tools are removed [app/tool/mcp.py:179-183]().

**Sources:** [app/tool/mcp.py:155-194]()

---

## Connection Lifecycle

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as "main.py or run_mcp.py"
    participant Agent as "MCPAgent"
    participant MC as "MCPClients"
    participant Server as "MCP Server"
    
    Main->>Agent: Create MCPAgent instance
    Main->>Agent: initialize(connection_type, ...)
    
    Agent->>MC: connect_stdio() or connect_sse()
    MC->>Server: Establish connection
    MC->>Server: initialize()
    MC->>Server: list_tools()
    Server-->>MC: Tools list
    
    loop For each tool
        MC->>MC: Create MCPClientTool
        MC->>MC: Add to tool_map
    end
    
    MC-->>Agent: Connection established
    Agent->>Agent: Set available_tools = mcp_clients
    Agent->>Agent: Store tool schemas
    Agent->>Agent: Add system message with tool list
    Agent-->>Main: Ready
    
    Main->>Agent: run(prompt)
```

**Sources:** [run_mcp.py:19-37](), [app/agent/mcp.py:40-85](), [app/tool/mcp.py:50-126]()

### Reconnection Handling

Before establishing a new connection, `MCPClients` ensures clean disconnection of any existing connection with the same `server_id`:

```python
# Always ensure clean disconnection before new connection
if server_id in self.sessions:
    await self.disconnect(server_id)
```

This prevents resource leaks and session conflicts [app/tool/mcp.py:58-59](), [app/tool/mcp.py:81-82]().

**Sources:** [app/tool/mcp.py:50-82]()

### Cleanup and Termination

```mermaid
sequenceDiagram
    participant Agent as "MCPAgent"
    participant MC as "MCPClients"
    participant ES as "AsyncExitStack"
    participant Session as "ClientSession"
    
    Note over Agent: Task completed or error
    Agent->>Agent: cleanup()
    Agent->>MC: disconnect()
    
    loop For each server
        MC->>ES: aclose()
        ES->>Session: Close session
        ES->>ES: Close transport
        ES-->>MC: Cleaned up
        
        MC->>MC: Remove from sessions dict
        MC->>MC: Remove from exit_stacks dict
        MC->>MC: Remove tools from tool_map
    end
    
    MC->>MC: Clear tool_map
    MC->>MC: Clear tools tuple
    MC-->>Agent: All connections closed
```

The cleanup process leverages `AsyncExitStack.aclose()` to ensure proper resource disposal, with special handling for cancel scope errors that may occur during shutdown [app/tool/mcp.py:164-172]().

**Sources:** [app/tool/mcp.py:155-194](), [app/agent/mcp.py:172-185]()

---

## Integration with Agents

### MCPAgent Usage

The `MCPAgent` class provides a complete implementation of an agent that uses MCP tools:

```python
class MCPAgent(ToolCallAgent):
    # Initialize MCP tool collection
    mcp_clients: MCPClients = Field(default_factory=MCPClients)
    available_tools: MCPClients = None  # Set in initialize()
    
    async def initialize(
        self,
        connection_type: Optional[str] = None,
        server_url: Optional[str] = None,
        command: Optional[str] = None,
        args: Optional[List[str]] = None,
    ) -> None:
        # Connect to MCP server
        if self.connection_type == "sse":
            await self.mcp_clients.connect_sse(server_url=server_url)
        elif self.connection_type == "stdio":
            await self.mcp_clients.connect_stdio(command=command, args=args or [])
        
        # Set available_tools to our MCP instance
        self.available_tools = self.mcp_clients
```

**Sources:** [app/agent/mcp.py:13-85]()

### Dynamic Tool Refresh

`MCPAgent` periodically refreshes tool listings to detect changes:

```python
async def think(self) -> bool:
    """Process current state and decide next action."""
    # Check MCP session and tools availability
    if not self.mcp_clients.sessions or not self.mcp_clients.tool_map:
        self.state = AgentState.FINISHED
        return False
    
    # Refresh tools periodically
    if self.current_step % self._refresh_tools_interval == 0:
        await self._refresh_tools()
```

Tool refresh detects added, removed, and schema-changed tools, updating the agent's memory with system messages about the changes [app/agent/mcp.py:117-131]().

**Sources:** [app/agent/mcp.py:134-152](), [app/agent/mcp.py:87-132]()

### Configuration-Based Initialization

The `run_mcp.py` entry point demonstrates configuration-driven initialization:

```python
class MCPRunner:
    def __init__(self):
        self.server_reference = config.mcp_config.server_reference
        self.agent = MCPAgent()
    
    async def initialize(
        self,
        connection_type: str,
        server_url: str | None = None,
    ) -> None:
        if connection_type == "stdio":
            await self.agent.initialize(
                connection_type="stdio",
                command=sys.executable,
                args=["-m", self.server_reference],
            )
        else:  # sse
            await self.agent.initialize(connection_type="sse", server_url=server_url)
```

The `server_reference` configuration determines which Python module to run as an MCP server [run_mcp.py:16]().

**Sources:** [run_mcp.py:11-66](), [config/mcp.example.json:1-8]()

---

## Summary

The MCP client architecture provides a flexible, multi-server connection system:

| Feature | Implementation |
|---------|----------------|
| **Connection Management** | `MCPClients` with per-server sessions and exit stacks |
| **Tool Proxy** | `MCPClientTool` forwards calls to remote servers |
| **Transport Protocols** | STDIO (subprocess) and SSE (HTTP) |
| **Multi-Server** | Concurrent connections with namespaced tools |
| **Dynamic Discovery** | Automatic tool listing and registration |
| **Name Collision Prevention** | Server ID prefixing and sanitization |
| **Resource Cleanup** | AsyncExitStack for proper async resource disposal |

This architecture enables OpenManus agents to seamlessly integrate tools from multiple external MCP servers while maintaining clean separation of concerns and proper resource management.

**Sources:** [app/tool/mcp.py:1-194](), [app/agent/mcp.py:1-186](), [run_mcp.py:1-117]()

---

# Page: MCP Server Implementation

# MCP Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/mcp.py](app/agent/mcp.py)
- [app/mcp/__init__.py](app/mcp/__init__.py)
- [app/mcp/server.py](app/mcp/server.py)
- [app/tool/mcp.py](app/tool/mcp.py)
- [app/tool/tool_collection.py](app/tool/tool_collection.py)
- [config/mcp.example.json](config/mcp.example.json)
- [main.py](main.py)
- [run_mcp.py](run_mcp.py)

</details>



This page documents the server-side implementation of the Model Context Protocol (MCP) in OpenManus. The `MCPServer` class exposes OpenManus tools to external MCP clients, allowing other applications to access capabilities like browser automation, command execution, and file editing through the MCP protocol.

For information about the client-side implementation that connects to MCP servers, see [MCP Client Architecture](#7.1). For protocol-level details, see [MCP Protocol Specification](#7.3).

## Overview

OpenManus implements an MCP server that exposes four core tools to external clients. The server is built on top of FastMCP and handles:
- Tool registration with JSON Schema parameter conversion
- Dynamic signature and docstring generation
- Async tool execution with result serialization
- Resource cleanup on shutdown

The implementation is located in [app/mcp/server.py:1-181]() and can be run as a standalone server or imported for custom integrations.

**Sources:** [app/mcp/server.py:1-181]()

## Server Architecture

The following diagram shows the internal structure of the `MCPServer` class and its relationship with FastMCP and OpenManus tools:

```mermaid
graph TB
    subgraph "MCPServer Class"
        Server["MCPServer<br/>app/mcp/server.py"]
        FastMCPInstance["FastMCP instance<br/>self.server"]
        ToolsDict["tools: Dict[str, BaseTool]"]
        
        Server --> FastMCPInstance
        Server --> ToolsDict
    end
    
    subgraph "Registered Tools"
        BashTool["Bash()<br/>command execution"]
        BrowserTool["BrowserUseTool()<br/>web automation"]
        EditorTool["StrReplaceEditor()<br/>file editing"]
        TerminateTool["Terminate()<br/>signal completion"]
    end
    
    subgraph "Registration Methods"
        RegisterTool["register_tool(tool, method_name)<br/>line 37-76"]
        RegisterAll["register_all_tools()<br/>line 145-148"]
        BuildDocstring["_build_docstring(tool_function)<br/>line 78-98"]
        BuildSignature["_build_signature(tool_function)<br/>line 100-136"]
    end
    
    subgraph "Lifecycle Methods"
        InitMethod["__init__(name='openmanus')<br/>line 27-35"]
        RunMethod["run(transport='stdio')<br/>line 150-160"]
        CleanupMethod["cleanup()<br/>line 138-143"]
    end
    
    ToolsDict --> BashTool
    ToolsDict --> BrowserTool
    ToolsDict --> EditorTool
    ToolsDict --> TerminateTool
    
    RegisterAll --> RegisterTool
    RegisterTool --> BuildDocstring
    RegisterTool --> BuildSignature
    RegisterTool --> FastMCPInstance
    
    InitMethod --> ToolsDict
    RunMethod --> RegisterAll
    RunMethod --> FastMCPInstance
    CleanupMethod --> BrowserTool
```

The `MCPServer` class follows these design principles:
- **Tool Dictionary**: Stores `BaseTool` instances keyed by name (`bash`, `browser`, `editor`, `terminate`)
- **FastMCP Wrapper**: Delegates protocol handling to the FastMCP library
- **Registration Pipeline**: Converts `BaseTool` interface to FastMCP-compatible async methods
- **Selective Cleanup**: Only the `BrowserUseTool` requires cleanup (closing browser contexts)

**Sources:** [app/mcp/server.py:24-181]()

## Tool Registration Process

The tool registration process converts OpenManus `BaseTool` instances into FastMCP-compatible functions. The following diagram illustrates the transformation pipeline:

```mermaid
sequenceDiagram
    participant Server as MCPServer
    participant RegMethod as register_tool()
    participant ToolParam as tool.to_param()
    participant Builder as Signature/Docstring Builders
    participant FastMCP as FastMCP.tool()
    
    Server->>RegMethod: register_tool(tool, method_name)
    RegMethod->>ToolParam: Get tool metadata
    ToolParam-->>RegMethod: {"function": {name, description, parameters}}
    
    RegMethod->>RegMethod: Create async tool_method(**kwargs)
    Note over RegMethod: Wraps tool.execute(**kwargs)
    
    RegMethod->>Builder: _build_docstring(tool_function)
    Builder-->>RegMethod: Formatted docstring with params
    
    RegMethod->>Builder: _build_signature(tool_function)
    Builder-->>RegMethod: Signature with Parameter objects
    
    RegMethod->>RegMethod: Set __name__, __doc__, __signature__
    RegMethod->>RegMethod: Store _parameter_schema
    
    RegMethod->>FastMCP: @server.tool()(tool_method)
    FastMCP-->>Server: Tool registered in FastMCP
```

The registration process performs these transformations:

| Input (BaseTool) | Transformation | Output (FastMCP Function) |
|------------------|----------------|---------------------------|
| `tool.name` | → | `tool_method.__name__` |
| `tool.description` | → | `tool_method.__doc__` (formatted) |
| `tool.parameters` (JSON Schema) | → | `tool_method.__signature__` (Python Signature) |
| `tool.execute(**kwargs)` | → | `async def tool_method(**kwargs)` (wrapper) |

**Sources:** [app/mcp/server.py:37-76](), [app/mcp/server.py:78-98](), [app/mcp/server.py:100-136]()

## Tool Method Wrapper

Each registered tool is wrapped in an async function that handles execution and result serialization. The following shows the wrapper structure from [app/mcp/server.py:44-55]():

```python
async def tool_method(**kwargs):
    logger.info(f"Executing {tool_name}: {kwargs}")
    result = await tool.execute(**kwargs)
    logger.info(f"Result of {tool_name}: {result}")
    
    # Handle different result types
    if hasattr(result, "model_dump"):
        return json.dumps(result.model_dump())
    elif isinstance(result, dict):
        return json.dumps(result)
    return result
```

The wrapper provides:
- **Logging**: Records tool invocations and results
- **Async Execution**: Calls `tool.execute(**kwargs)` asynchronously
- **Result Serialization**: Converts Pydantic models and dicts to JSON strings
- **Error Propagation**: Exceptions from tool execution bubble up to FastMCP

**Sources:** [app/mcp/server.py:44-55]()

## Signature and Docstring Generation

The server dynamically generates Python signatures and docstrings from tool JSON Schema metadata. This enables proper IDE support and documentation for MCP clients.

### Docstring Generation

The `_build_docstring()` method at [app/mcp/server.py:78-98]() creates formatted documentation:

```
Description text

Parameters:
    param_name (type) (required/optional): description
    ...
```

Example output for `Bash` tool:
```
Run commands in a bash shell.

Parameters:
    command (string) (required): Command to execute
    restart (boolean) (optional): Restart the shell
```

### Signature Generation

The `_build_signature()` method at [app/mcp/server.py:100-136]() maps JSON Schema types to Python types:

| JSON Schema Type | Python Annotation |
|------------------|-------------------|
| `string` | `str` |
| `integer` | `int` |
| `number` | `float` |
| `boolean` | `bool` |
| `object` | `dict` |
| `array` | `list` |
| (other) | `Any` |

All parameters use `Parameter.KEYWORD_ONLY` kind. Required parameters have `Parameter.empty` default; optional parameters default to `None`.

**Sources:** [app/mcp/server.py:78-136]()

## Exposed Tools

The server initializes and exposes four tools in [app/mcp/server.py:31-35]():

```mermaid
graph LR
    subgraph "MCPServer.tools Dict"
        Bash["'bash': Bash()"]
        Browser["'browser': BrowserUseTool()"]
        Editor["'editor': StrReplaceEditor()"]
        Terminate["'terminate': Terminate()"]
    end
    
    subgraph "Tool Capabilities"
        BashCap["Command execution<br/>Shell management"]
        BrowserCap["Web navigation<br/>Element interaction<br/>Content extraction"]
        EditorCap["File reading<br/>String replacement<br/>Content insertion"]
        TerminateCap["Completion signal"]
    end
    
    Bash --> BashCap
    Browser --> BrowserCap
    Editor --> EditorCap
    Terminate --> TerminateCap
```

Tool selection rationale:
- **Bash**: Enables system-level operations and command execution
- **BrowserUseTool**: Provides web automation (most complex tool, requires cleanup)
- **StrReplaceEditor**: Allows file manipulation without shell access
- **Terminate**: Signals task completion to MCP clients

For detailed tool implementations, see [General Purpose Tools](#3.6) and [Browser Automation](#3.2).

**Sources:** [app/mcp/server.py:31-35]()

## Server Lifecycle

The following diagram shows the complete lifecycle from initialization to shutdown:

```mermaid
stateDiagram-v2
    [*] --> Init: MCPServer(name="openmanus")
    Init --> ToolsCreated: Initialize self.tools dict
    ToolsCreated --> ServerCreated: FastMCP(name)
    
    ServerCreated --> WaitingToRun: Idle
    
    WaitingToRun --> RegisteringTools: run(transport="stdio")
    RegisteringTools --> RegisterTool1: register_all_tools()
    RegisterTool1 --> RegisterTool2: register_tool(bash)
    RegisterTool2 --> RegisterTool3: register_tool(browser)
    RegisterTool3 --> RegisterTool4: register_tool(editor)
    RegisterTool4 --> RegisterToolN: register_tool(terminate)
    
    RegisterToolN --> CleanupRegistered: atexit.register(cleanup)
    CleanupRegistered --> Running: server.run(transport)
    
    Running --> Running: Handle MCP requests
    
    Running --> Cleanup: Process exit/SIGTERM
    Cleanup --> BrowserCleanup: tools["browser"].cleanup()
    BrowserCleanup --> [*]: Resources released
```

### Initialization

[app/mcp/server.py:27-35]() shows the `__init__` method:
- Creates `FastMCP` instance with server name
- Initializes empty `tools` dictionary
- Instantiates four default tools

### Running

[app/mcp/server.py:150-160]() shows the `run()` method:
- Calls `register_all_tools()` to register all tools
- Registers cleanup handler with `atexit`
- Starts FastMCP server with specified transport (only `stdio` currently supported)

### Cleanup

[app/mcp/server.py:138-143]() shows the `cleanup()` method:
- Only cleans up `BrowserUseTool` (closes browser contexts)
- Other tools are stateless and require no cleanup
- Registered with `atexit` to ensure cleanup on process termination

**Sources:** [app/mcp/server.py:27-35](), [app/mcp/server.py:138-160]()

## Usage and Configuration

### Running the Server

The server can be run as a standalone process:

```bash
# Using module invocation (recommended)
python -m app.mcp.server --transport stdio

# Direct script execution
python app/mcp/server.py --transport stdio
```

The entry point at [app/mcp/server.py:175-180]() parses arguments and starts the server.

### Client Connection Example

MCP clients connect to the server using stdio transport. Example from [run_mcp.py:28-32]():

```python
await agent.initialize(
    connection_type="stdio",
    command=sys.executable,
    args=["-m", "app.mcp.server"]
)
```

This spawns the server as a subprocess and establishes bidirectional communication via stdin/stdout pipes.

### Configuration Reference

The server configuration in [config/mcp.example.json:1-8]() shows the expected format for clients:

```json
{
    "mcpServers": {
      "server1": {
        "type": "sse",
        "url": "http://localhost:8000/sse"
      }
    }
}
```

Note: While the configuration shows SSE, the current implementation only supports `stdio` transport at [app/mcp/server.py:168]().

**Sources:** [app/mcp/server.py:163-180](), [run_mcp.py:28-32](), [config/mcp.example.json:1-8]()

## Integration with FastMCP

The server delegates protocol handling to FastMCP, a high-level MCP implementation. The integration points are:

```mermaid
graph TB
    subgraph "OpenManus MCPServer"
        ToolReg["Tool Registration<br/>register_tool()"]
        ToolExec["Tool Execution<br/>tool_method()"]
        Cleanup["Resource Cleanup<br/>cleanup()"]
    end
    
    subgraph "FastMCP Library"
        FastMCPCore["FastMCP(name)"]
        ToolDecorator["@server.tool()"]
        TransportRun["server.run(transport)"]
    end
    
    subgraph "MCP Protocol Layer"
        Initialize["initialize message"]
        ListTools["list_tools message"]
        CallTool["call_tool message"]
    end
    
    ToolReg --> ToolDecorator
    ToolDecorator --> FastMCPCore
    
    FastMCPCore --> TransportRun
    TransportRun --> Initialize
    TransportRun --> ListTools
    TransportRun --> CallTool
    
    CallTool --> ToolExec
    ToolExec --> CallTool
    
    Cleanup -.-> FastMCPCore
```

FastMCP responsibilities:
- **Protocol Implementation**: Handles MCP message parsing and serialization
- **Transport Management**: Manages stdio streams (stdin/stdout)
- **Tool Discovery**: Responds to `list_tools` requests with registered tool metadata
- **RPC Dispatch**: Routes `call_tool` requests to registered methods

OpenManus responsibilities:
- **Tool Conversion**: Adapts `BaseTool` interface to FastMCP expectations
- **Execution Logic**: Implements actual tool functionality
- **Resource Management**: Handles browser cleanup and other stateful resources

**Sources:** [app/mcp/server.py:14](), [app/mcp/server.py:28](), [app/mcp/server.py:75](), [app/mcp/server.py:160]()

## Error Handling

The server handles errors at multiple levels:

| Error Source | Handling Location | Behavior |
|--------------|-------------------|----------|
| Tool execution exception | [app/mcp/server.py:44-55]() | Propagates to FastMCP, returns error to client |
| Invalid tool name | Not explicitly handled | FastMCP returns "tool not found" |
| Parameter validation | FastMCP signature checking | Type mismatch raises TypeError |
| Cleanup failure | [app/mcp/server.py:138-143]() | Logs warning, continues shutdown |

The wrapper at [app/mcp/server.py:44-55]() does not catch exceptions from `tool.execute()`, allowing them to propagate to FastMCP's error handling layer. This ensures MCP clients receive proper error responses via the protocol.

**Sources:** [app/mcp/server.py:44-55](), [app/mcp/server.py:138-143]()

## Parameter Schema Storage

Registered tools store a `_parameter_schema` attribute at [app/mcp/server.py:65-72]() that tools can access programmatically:

```python
tool_method._parameter_schema = {
    param_name: {
        "description": param_details.get("description", ""),
        "type": param_details.get("type", "any"),
        "required": param_name in required_params,
    }
    for param_name, param_details in param_props.items()
}
```

This metadata enables tools to:
- Validate parameters beyond type checking
- Generate dynamic help messages
- Support parameter introspection

The schema is derived from the tool's JSON Schema parameters and stored directly on the function object.

**Sources:** [app/mcp/server.py:65-72]()

---

# Page: MCP Tool Integration

# MCP Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/mcp.py](app/agent/mcp.py)
- [app/mcp/__init__.py](app/mcp/__init__.py)
- [app/mcp/server.py](app/mcp/server.py)
- [app/tool/mcp.py](app/tool/mcp.py)
- [app/tool/tool_collection.py](app/tool/tool_collection.py)
- [config/mcp.example.json](config/mcp.example.json)
- [main.py](main.py)
- [run_mcp.py](run_mcp.py)

</details>



This document explains how MCP (Model Context Protocol) tools are integrated into OpenManus agents, focusing on three key mechanisms: tool name sanitization to prevent naming conflicts, session management to maintain server connections, and dynamic tool lifecycle management for discovering and updating available tools at runtime.

For information about the underlying MCP client connection management and transport protocols, see [MCP Client Architecture](#6.1). For details on exposing OpenManus tools as an MCP server, see [MCP Server Implementation](#6.2).

## Overview

MCP tool integration enables OpenManus agents to dynamically discover and execute tools from remote MCP servers. The integration layer acts as a bridge between the agent's tool execution framework and remote MCP servers, handling connection lifecycle, tool discovery, and execution proxying.

**Sources:** [app/tool/mcp.py:1-195](), [app/agent/mcp.py:1-186]()

## MCPClientTool Proxy Pattern

The `MCPClientTool` class implements a proxy pattern that represents remote MCP server tools as local `BaseTool` instances. Each proxy maintains a reference to its `ClientSession` and the original tool name on the server.

### Tool Proxy Architecture

```mermaid
graph TB
    subgraph AgentLayer["Agent Layer"]
        Agent["MCPAgent or Manus"]
        ToolCollection["available_tools: MCPClients"]
    end
    
    subgraph ProxyLayer["Tool Proxy Layer"]
        MCPClientTool1["MCPClientTool<br/>name: mcp_server1_bash<br/>original_name: bash<br/>server_id: server1"]
        MCPClientTool2["MCPClientTool<br/>name: mcp_server1_read_file<br/>original_name: read_file<br/>server_id: server1"]
        MCPClientTool3["MCPClientTool<br/>name: mcp_server2_search<br/>original_name: search<br/>server_id: server2"]
    end
    
    subgraph SessionLayer["Session Layer"]
        Session1["ClientSession<br/>server_id: server1"]
        Session2["ClientSession<br/>server_id: server2"]
    end
    
    subgraph ServerLayer["Remote MCP Servers"]
        Server1["MCP Server 1<br/>tools: bash, read_file"]
        Server2["MCP Server 2<br/>tools: search"]
    end
    
    Agent --> ToolCollection
    ToolCollection --> MCPClientTool1
    ToolCollection --> MCPClientTool2
    ToolCollection --> MCPClientTool3
    
    MCPClientTool1 -.->|"session reference"| Session1
    MCPClientTool2 -.->|"session reference"| Session1
    MCPClientTool3 -.->|"session reference"| Session2
    
    Session1 -.->|"call_tool(original_name)"| Server1
    Session2 -.->|"call_tool(original_name)"| Server2
```

**Sources:** [app/tool/mcp.py:14-35](), [app/tool/mcp.py:37-49]()

### Execution Flow

When an agent calls an MCP tool, the proxy performs the following steps:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant ToolMap as "MCPClients.tool_map"
    participant Proxy as "MCPClientTool"
    participant Session as "ClientSession"
    participant Server as "Remote MCP Server"
    
    Agent->>ToolMap: "execute(name='mcp_server1_bash')"
    ToolMap->>Proxy: "execute(**kwargs)"
    
    Proxy->>Proxy: "Check session availability"
    
    alt Session Available
        Proxy->>Session: "call_tool(original_name='bash', kwargs)"
        Session->>Server: "Tool execution request"
        Server-->>Session: "Tool result content"
        Session-->>Proxy: "CallToolResult"
        Proxy->>Proxy: "Extract TextContent items"
        Proxy-->>ToolMap: "ToolResult(output=content)"
    else No Session
        Proxy-->>ToolMap: "ToolResult(error='Not connected')"
    end
    
    ToolMap-->>Agent: "ToolResult"
```

The `execute` method extracts text content from the result and returns a `ToolResult`:

| Step | Code Reference | Purpose |
|------|----------------|---------|
| Session check | [app/tool/mcp.py:23-24]() | Validates connection before execution |
| Remote call | [app/tool/mcp.py:27-28]() | Invokes tool with `original_name` on server |
| Content extraction | [app/tool/mcp.py:29-31]() | Concatenates all `TextContent` items |
| Error handling | [app/tool/mcp.py:33-34]() | Returns error in `ToolResult` format |

**Sources:** [app/tool/mcp.py:21-34]()

## Tool Name Sanitization

To prevent naming conflicts when connecting to multiple MCP servers, tool names are sanitized and prefixed with a server identifier. The sanitization process ensures names are valid Python identifiers and conform to tool naming requirements.

### Sanitization Process

```mermaid
graph LR
    Original["Original Tool Name<br/>e.g., 'read-file@v2'"]
    Prefixed["Add Server Prefix<br/>'mcp_server1_read-file@v2'"]
    Replace["Replace Invalid Chars<br/>'mcp_server1_read_file_v2'"]
    Dedupe["Remove Consecutive _<br/>'mcp_server1_read_file_v2'"]
    Trim["Trim _ from Edges<br/>'mcp_server1_read_file_v2'"]
    Truncate["Truncate to 64 Chars<br/>'mcp_server1_read_file_v2'"]
    Final["Final Sanitized Name"]
    
    Original --> Prefixed
    Prefixed --> Replace
    Replace --> Dedupe
    Dedupe --> Trim
    Trim --> Truncate
    Truncate --> Final
```

The `_sanitize_tool_name` method implements this pipeline:

| Operation | Regex/Logic | Purpose |
|-----------|-------------|---------|
| Replace invalid chars | `re.sub(r"[^a-zA-Z0-9_-]", "_", name)` | Convert non-alphanumeric to underscore |
| Deduplicate underscores | `re.sub(r"_+", "_", sanitized)` | Remove consecutive underscores |
| Trim edges | `sanitized.strip("_")` | Remove leading/trailing underscores |
| Truncate | `sanitized[:64]` | Enforce 64 character limit |

**Sources:** [app/tool/mcp.py:128-145]()

### Namespace Collision Prevention

Tools from different servers are automatically namespaced:

```mermaid
graph TB
    subgraph Server1["Server: server1"]
        T1_bash["Tool: bash"]
        T1_read["Tool: read_file"]
    end
    
    subgraph Server2["Server: server2"]
        T2_bash["Tool: bash"]
        T2_search["Tool: search"]
    end
    
    subgraph ToolMap["MCPClients.tool_map"]
        Map1["mcp_server1_bash"]
        Map2["mcp_server1_read_file"]
        Map3["mcp_server2_bash"]
        Map4["mcp_server2_search"]
    end
    
    T1_bash -.->|"server_id prefix"| Map1
    T1_read -.->|"server_id prefix"| Map2
    T2_bash -.->|"server_id prefix"| Map3
    T2_search -.->|"server_id prefix"| Map4
```

The prefixing logic in `_initialize_and_list_tools`:

```
tool_name = f"mcp_{server_id}_{original_name}"
tool_name = self._sanitize_tool_name(tool_name)
```

This ensures that even if two servers provide a tool with the same name (e.g., `bash`), they become distinct tools in the collection (`mcp_server1_bash` vs `mcp_server2_bash`).

**Sources:** [app/tool/mcp.py:109-110]()

## Session Management

The `MCPClients` class manages multiple concurrent server connections using dictionaries to track sessions and their associated cleanup contexts.

### Session State Management

```mermaid
graph TB
    subgraph MCPClientsState["MCPClients Internal State"]
        sessions["sessions: Dict[str, ClientSession]"]
        exit_stacks["exit_stacks: Dict[str, AsyncExitStack]"]
        tool_map["tool_map: Dict[str, MCPClientTool]"]
    end
    
    subgraph Server1State["Server: server1"]
        session1["ClientSession<br/>server_id: server1"]
        stack1["AsyncExitStack<br/>manages cleanup"]
        tools1["Tools:<br/>mcp_server1_bash<br/>mcp_server1_read_file"]
    end
    
    subgraph Server2State["Server: server2"]
        session2["ClientSession<br/>server_id: server2"]
        stack2["AsyncExitStack<br/>manages cleanup"]
        tools2["Tools:<br/>mcp_server2_search"]
    end
    
    sessions -.->|"'server1'"| session1
    sessions -.->|"'server2'"| session2
    exit_stacks -.->|"'server1'"| stack1
    exit_stacks -.->|"'server2'"| stack2
    tool_map -.->|"server_id ref"| tools1
    tool_map -.->|"server_id ref"| tools2
```

### Connection Lifecycle

| Phase | Method | Operations |
|-------|--------|------------|
| **Connect** | `connect_sse` or `connect_stdio` | Create `AsyncExitStack`, establish transport, create session, initialize tools |
| **Initialize** | `_initialize_and_list_tools` | Call `session.initialize()`, list tools, create `MCPClientTool` instances |
| **Operate** | Tool execution | Tools use `session` reference to call remote server |
| **Disconnect** | `disconnect` | Close exit stack, remove session/tools, cleanup references |

**Sources:** [app/tool/mcp.py:42-43](), [app/tool/mcp.py:50-69](), [app/tool/mcp.py:71-95]()

### Connection Initialization

The connection process differs by transport type but follows the same pattern:

**SSE Connection:**
```mermaid
sequenceDiagram
    participant Client as "MCPClients"
    participant Stack as "AsyncExitStack"
    participant Transport as "sse_client"
    participant Session as "ClientSession"
    
    Client->>Client: "Check existing connection"
    alt Connection exists
        Client->>Client: "disconnect(server_id)"
    end
    
    Client->>Stack: "Create new AsyncExitStack"
    Client->>Transport: "sse_client(url)"
    Stack->>Transport: "enter_async_context(streams)"
    Transport-->>Stack: "read, write streams"
    Stack->>Session: "ClientSession(read, write)"
    Session-->>Client: "session instance"
    Client->>Client: "_initialize_and_list_tools"
```

**Sources:** [app/tool/mcp.py:50-69]()

**STDIO Connection:**
```mermaid
sequenceDiagram
    participant Client as "MCPClients"
    participant Stack as "AsyncExitStack"
    participant Transport as "stdio_client"
    participant Session as "ClientSession"
    
    Client->>Client: "Check existing connection"
    alt Connection exists
        Client->>Client: "disconnect(server_id)"
    end
    
    Client->>Stack: "Create new AsyncExitStack"
    Client->>Transport: "stdio_client(command, args)"
    Stack->>Transport: "enter_async_context(transport)"
    Transport-->>Stack: "read, write pipes"
    Stack->>Session: "ClientSession(read, write)"
    Session-->>Client: "session instance"
    Client->>Client: "_initialize_and_list_tools"
```

**Sources:** [app/tool/mcp.py:71-95]()

### Cleanup and Disconnection

The `disconnect` method handles graceful cleanup with error resilience:

```mermaid
graph TD
    Start["disconnect(server_id)"]
    CheckSession{"Session exists?"}
    CloseStack["await exit_stack.aclose()"]
    HandleError{"RuntimeError with<br/>cancel scope?"}
    LogWarning["Log warning,<br/>continue cleanup"]
    RaiseError["Raise error"]
    RemoveSession["Remove from sessions dict"]
    RemoveStack["Remove from exit_stacks dict"]
    FilterTools["Filter tool_map:<br/>exclude server_id tools"]
    UpdateTuple["Update tools tuple"]
    End["Cleanup complete"]
    
    Start --> CheckSession
    CheckSession -->|"Yes"| CloseStack
    CheckSession -->|"No"| End
    CloseStack --> HandleError
    HandleError -->|"Yes"| LogWarning
    HandleError -->|"No"| RaiseError
    LogWarning --> RemoveSession
    RaiseError --> RemoveSession
    RemoveSession --> RemoveStack
    RemoveStack --> FilterTools
    FilterTools --> UpdateTuple
    UpdateTuple --> End
```

The special handling for "cancel scope" errors allows graceful shutdown when the server has already closed the connection:

**Sources:** [app/tool/mcp.py:155-194]()

## Dynamic Tool Lifecycle

MCP tools can be discovered, updated, and removed at runtime as servers change their exposed tools. The `MCPAgent` implements periodic tool refresh to detect these changes.

### Initial Tool Discovery

When a connection is established, tools are discovered through the session's `list_tools` API:

```mermaid
sequenceDiagram
    participant MCPClients as "MCPClients"
    participant Session as "ClientSession"
    participant Server as "Remote MCP Server"
    participant ToolMap as "tool_map"
    
    MCPClients->>Session: "initialize()"
    Session->>Server: "Initialize protocol"
    MCPClients->>Session: "list_tools()"
    Session->>Server: "Request tool list"
    Server-->>Session: "ListToolsResult"
    
    loop For each tool
        Session-->>MCPClients: "tool metadata"
        MCPClients->>MCPClients: "Sanitize name with prefix"
        MCPClients->>MCPClients: "Create MCPClientTool"
        MCPClients->>ToolMap: "Add to tool_map"
    end
    
    MCPClients->>MCPClients: "Update tools tuple"
```

The `_initialize_and_list_tools` method creates `MCPClientTool` instances with all necessary metadata:

| Field | Source | Purpose |
|-------|--------|---------|
| `name` | Sanitized with server prefix | Unique identifier in tool collection |
| `description` | `tool.description` | LLM-visible documentation |
| `parameters` | `tool.inputSchema` | JSON Schema for arguments |
| `session` | Current `ClientSession` | Connection for remote execution |
| `server_id` | Connection identifier | For tool filtering on disconnect |
| `original_name` | `tool.name` | Server-side tool name for execution |

**Sources:** [app/tool/mcp.py:97-126]()

### Tool Refresh Mechanism

The `MCPAgent` periodically refreshes tools to detect server-side changes:

```mermaid
graph TB
    ThinkCycle["Agent think() cycle"]
    CheckInterval{"current_step %<br/>refresh_interval == 0?"}
    RefreshTools["_refresh_tools()"]
    ListTools["Query session.list_tools()"]
    CompareSets["Compare current vs previous"]
    DetectChanges{"Changes detected?"}
    NotifyAdded["Add system message:<br/>New tools available"]
    NotifyRemoved["Add system message:<br/>Tools no longer available"]
    CheckEmpty{"tool_map empty?"}
    SetFinished["Set state to FINISHED"]
    ContinueThink["Continue thinking"]
    
    ThinkCycle --> CheckInterval
    CheckInterval -->|"Yes"| RefreshTools
    CheckInterval -->|"No"| ContinueThink
    RefreshTools --> ListTools
    ListTools --> CompareSets
    CompareSets --> DetectChanges
    DetectChanges -->|"Added"| NotifyAdded
    DetectChanges -->|"Removed"| NotifyRemoved
    DetectChanges -->|"None"| CheckEmpty
    NotifyAdded --> CheckEmpty
    NotifyRemoved --> CheckEmpty
    CheckEmpty -->|"Yes"| SetFinished
    CheckEmpty -->|"No"| ContinueThink
```

The refresh logic tracks three types of changes:

```python
# From _refresh_tools method
added_tools = list(current_names - previous_names)
removed_tools = list(previous_names - current_names)
changed_tools = [name for name in intersection 
                 if current_tools[name] != self.tool_schemas.get(name)]
```

Changes are communicated to the agent via system messages, allowing the LLM to adapt its tool usage strategy.

**Sources:** [app/agent/mcp.py:87-132](), [app/agent/mcp.py:134-152]()

### Refresh Interval Configuration

The refresh mechanism uses a configurable interval:

| Parameter | Default | Location | Purpose |
|-----------|---------|----------|---------|
| `_refresh_tools_interval` | 5 steps | [app/agent/mcp.py:35]() | Frequency of tool list queries |
| Check condition | `current_step % interval == 0` | [app/agent/mcp.py:143]() | Triggers refresh logic |

This balance reduces overhead while maintaining reasonable responsiveness to tool changes.

**Sources:** [app/agent/mcp.py:35](), [app/agent/mcp.py:143-144]()

## Integration with Agents

MCP tools integrate into the agent system through the `ToolCollection` interface, allowing agents to use remote tools alongside local tools seamlessly.

### Manus Agent Integration

The general-purpose `Manus` agent can optionally connect to MCP servers at initialization:

```mermaid
graph TB
    Create["Manus.create()"]
    CheckMCP{"config.mcp_config<br/>.mcpServers?"}
    CreateClients["Create MCPClients instance"]
    LoopServers["Loop through configured servers"]
    ConnectSSE["connect_sse(url, server_id)"]
    ConnectStdio["connect_stdio(command, args, server_id)"]
    SetAvailableTools["Set available_tools = mcp_clients"]
    InitLocal["Initialize local tools"]
    MergeTools["Merge MCP + local tools"]
    
    Create --> CheckMCP
    CheckMCP -->|"Yes"| CreateClients
    CheckMCP -->|"No"| InitLocal
    CreateClients --> LoopServers
    LoopServers --> ConnectSSE
    LoopServers --> ConnectStdio
    ConnectSSE --> SetAvailableTools
    ConnectStdio --> SetAvailableTools
    SetAvailableTools --> InitLocal
    InitLocal --> MergeTools
```

MCP tools are added to the agent's tool collection, making them available for LLM tool calls.

**Sources:** [main.py:17](), [app/agent/manus.py]()

### MCPAgent Specialized Integration

The `MCPAgent` is designed specifically for MCP tool usage:

```mermaid
graph LR
    Initialize["initialize(connection_type,<br/>server_url/command)"]
    Connect["Connect to MCP server"]
    SetTools["available_tools = mcp_clients"]
    RefreshTools["_refresh_tools()"]
    AddSystemMsg["Add system message:<br/>Available MCP tools"]
    Ready["Agent ready"]
    
    Initialize --> Connect
    Connect --> SetTools
    SetTools --> RefreshTools
    RefreshTools --> AddSystemMsg
    AddSystemMsg --> Ready
```

Key differences from Manus:

| Aspect | Manus | MCPAgent |
|--------|-------|----------|
| Tool source | MCP + local tools | MCP tools only |
| Initialization | `Manus.create()` | `initialize(connection_type, ...)` |
| Tool refresh | No periodic refresh | Refreshes every N steps |
| System prompt | General purpose | MCP-focused |
| Termination | Multiple special tools | `terminate` tool only |

**Sources:** [app/agent/mcp.py:40-85](), [app/agent/mcp.py:167-170]()

### Multi-Server Tool Execution

When an agent is connected to multiple MCP servers, tools are executed through their associated sessions:

```mermaid
sequenceDiagram
    participant LLM as "LLM"
    participant Agent as "MCPAgent"
    participant ToolMap as "mcp_clients.tool_map"
    participant Tool1 as "mcp_server1_bash"
    participant Tool2 as "mcp_server2_search"
    participant Session1 as "ClientSession (server1)"
    participant Session2 as "ClientSession (server2)"
    
    LLM->>Agent: "Tool calls:<br/>mcp_server1_bash,<br/>mcp_server2_search"
    
    Agent->>ToolMap: "execute(name='mcp_server1_bash')"
    ToolMap->>Tool1: "execute(**kwargs)"
    Tool1->>Session1: "call_tool('bash', kwargs)"
    Session1-->>Tool1: "Result"
    Tool1-->>Agent: "ToolResult"
    
    Agent->>ToolMap: "execute(name='mcp_server2_search')"
    ToolMap->>Tool2: "execute(**kwargs)"
    Tool2->>Session2: "call_tool('search', kwargs)"
    Session2-->>Tool2: "Result"
    Tool2-->>Agent: "ToolResult"
    
    Agent->>Agent: "Add results to memory"
```

The `MCPClientTool` instances maintain references to their specific sessions, enabling transparent multi-server execution.

**Sources:** [app/tool/mcp.py:21-34](), [app/agent/mcp.py:178-185]()

### Tool Lifecycle in Agent Execution

The complete lifecycle of MCP tools within an agent execution:

| Phase | Agent Action | MCPClients Action | Effect |
|-------|--------------|-------------------|--------|
| **Startup** | Call `initialize()` | Call `connect_sse/stdio()` | Tools discovered and added to `tool_map` |
| **Step 0** | First `think()` cycle | Tools available in `available_tools` | LLM sees tools in function calling |
| **Steps 1-N** | Execute tool calls | `execute(name, args)` via session | Remote execution through `MCPClientTool` |
| **Every 5 steps** | `_refresh_tools()` called | Query `list_tools()` from sessions | Detect added/removed/changed tools |
| **Shutdown** | Call `cleanup()` | Call `disconnect()` | Close all sessions and exit stacks |

**Sources:** [app/agent/mcp.py:40-85](), [app/agent/mcp.py:87-132](), [app/agent/mcp.py:172-185]()

---

# Page: Sandbox System

# Sandbox System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/sandbox_agent.py](app/agent/sandbox_agent.py)
- [app/daytona/README.md](app/daytona/README.md)
- [app/daytona/sandbox.py](app/daytona/sandbox.py)
- [app/daytona/tool_base.py](app/daytona/tool_base.py)

</details>



## Purpose and Scope

The Sandbox System provides isolated, containerized execution environments for running potentially untrusted code and browser automation tasks. Built on the Daytona platform, it enables secure execution of shell commands, file operations, browser automation, and visual analysis within ephemeral cloud-based sandboxes.

This document covers the overall architecture and components of the sandbox system. For detailed information about specific subsystems, see:
- Daytona platform integration and sandbox creation: [7.1](#7.1)
- Sandbox lifecycle management and state transitions: [7.2](#7.2)
- SandboxManus agent implementation: [7.3](#7.3)

For information about individual sandbox tools (browser, files, shell, vision), see [5.8](#5.8).

## System Architecture

The following diagram illustrates the overall sandbox system architecture and how components interact:

```mermaid
graph TB
    subgraph "Agent Layer"
        SandboxManus["SandboxManus"]
        BrowserContextHelper["BrowserContextHelper"]
    end
    
    subgraph "Sandbox Tool Layer"
        SandboxToolsBase["SandboxToolsBase<br/>(abstract base)"]
        SandboxBrowserTool["SandboxBrowserTool"]
        SandboxFilesTool["SandboxFilesTool"]
        SandboxShellTool["SandboxShellTool"]
        SandboxVisionTool["SandboxVisionTool"]
    end
    
    subgraph "Daytona Client Layer"
        DaytonaClient["Daytona<br/>(client instance)"]
        DaytonaConfig["DaytonaConfig<br/>(api_key, server_url)"]
        SandboxFunctions["create_sandbox()<br/>delete_sandbox()<br/>start_supervisord_session()"]
    end
    
    subgraph "Daytona Platform"
        SandboxInstance["Sandbox<br/>(container instance)"]
        
        subgraph "Sandbox Services"
            Supervisord["supervisord<br/>(process manager)"]
            Chrome["Chrome Browser<br/>port 9222"]
            VNCServer["VNC Server<br/>port 6080"]
            WebPreview["Web Preview<br/>port 8080"]
            Workspace["/workspace<br/>(file system)"]
        end
    end
    
    subgraph "Configuration"
        ConfigToml["config.toml"]
        DaytonaSettings["config.daytona<br/>(settings model)"]
    end
    
    SandboxManus --> BrowserContextHelper
    SandboxManus --> SandboxBrowserTool
    SandboxManus --> SandboxFilesTool
    SandboxManus --> SandboxShellTool
    SandboxManus --> SandboxVisionTool
    
    SandboxBrowserTool --> SandboxToolsBase
    SandboxFilesTool --> SandboxToolsBase
    SandboxShellTool --> SandboxToolsBase
    SandboxVisionTool --> SandboxToolsBase
    
    SandboxToolsBase --> DaytonaClient
    SandboxFunctions --> DaytonaClient
    
    DaytonaClient --> DaytonaConfig
    DaytonaClient --> SandboxInstance
    
    SandboxInstance --> Supervisord
    SandboxInstance --> Chrome
    SandboxInstance --> VNCServer
    SandboxInstance --> WebPreview
    SandboxInstance --> Workspace
    
    ConfigToml --> DaytonaSettings
    DaytonaSettings --> DaytonaConfig
    
    Supervisord -.->|manages| Chrome
    Supervisord -.->|manages| VNCServer
    Supervisord -.->|manages| WebPreview
```

**Sources:** [app/agent/sandbox_agent.py:1-224](), [app/daytona/tool_base.py:1-139](), [app/daytona/sandbox.py:1-166]()

## Sandbox Environment Components

Each sandbox is a containerized environment provisioned from the Docker image `whitezxj/sandbox:0.1.0` (configurable) with pre-configured services and resources.

### Environment Configuration

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| **Image** | `sandbox_image_name` | Base Docker image with Chrome, VNC, supervisord |
| **Resources** | 2 CPU, 4GB RAM, 5GB disk | Allocated compute resources |
| **Supervisord** | `/etc/supervisor/conf.d/supervisord.conf` | Process manager for Chrome, VNC, web server |
| **Chrome** | Port 9222, debugging enabled | Browser automation target |
| **VNC** | Port 6080, password-protected | Visual access to desktop |
| **Web Preview** | Port 8080 | Preview generated HTML/content |
| **Workspace** | `/workspace` directory | Isolated file system for operations |

### Environment Variables

The sandbox is initialized with specific environment variables to configure services:

```
CHROME_PERSISTENT_SESSION=true
RESOLUTION=1024x768x24
VNC_PASSWORD=<configured_password>
CHROME_DEBUGGING_PORT=9222
CHROME_DEBUGGING_HOST=localhost
```

**Sources:** [app/daytona/sandbox.py:102-147](), [app/daytona/README.md:1-58]()

## Sandbox Tools Hierarchy

The following diagram shows the inheritance structure and capabilities of sandbox tools:

```mermaid
graph TB
    BaseTool["BaseTool<br/>(app/tool/base.py)"]
    SandboxToolsBase["SandboxToolsBase<br/>(app/daytona/tool_base.py)"]
    
    SandboxBrowserTool["SandboxBrowserTool<br/>Browser automation"]
    SandboxFilesTool["SandboxFilesTool<br/>File operations"]
    SandboxShellTool["SandboxShellTool<br/>Shell commands"]
    SandboxVisionTool["SandboxVisionTool<br/>Screenshot analysis"]
    
    Capabilities["Capabilities:<br/>• _ensure_sandbox()<br/>• sandbox property<br/>• clean_path()<br/>• state management"]
    
    BaseTool --> SandboxToolsBase
    SandboxToolsBase --> SandboxBrowserTool
    SandboxToolsBase --> SandboxFilesTool
    SandboxToolsBase --> SandboxShellTool
    SandboxToolsBase --> SandboxVisionTool
    
    SandboxToolsBase -.-> Capabilities
```

### SandboxToolsBase Responsibilities

The `SandboxToolsBase` class [app/daytona/tool_base.py:50-139]() provides common functionality for all sandbox tools:

| Method | Purpose |
|--------|---------|
| `_ensure_sandbox()` | Retrieves or creates sandbox instance, handles state transitions |
| `sandbox` (property) | Provides access to the `Sandbox` instance |
| `sandbox_id` (property) | Returns the current sandbox ID |
| `clean_path()` | Normalizes paths relative to `/workspace` |

The class maintains shared state including:
- `_sandbox`: The `Sandbox` instance reference
- `_urls_printed`: Class-level flag to print VNC/preview URLs once
- `workspace_path`: Default `/workspace` directory

**Sources:** [app/daytona/tool_base.py:50-139]()

## SandboxManus Agent

The `SandboxManus` agent [app/agent/sandbox_agent.py:21-224]() orchestrates sandbox-based task execution with integrated MCP tool support.

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Factory as "SandboxManus.create()"
    participant Agent as "SandboxManus instance"
    participant Daytona as "Daytona Platform"
    participant MCP as "MCP Servers"
    
    User->>Factory: create(**kwargs)
    Factory->>Agent: __init__(**kwargs)
    Factory->>Agent: initialize_mcp_servers()
    Agent->>MCP: connect to configured servers
    MCP-->>Agent: return remote tools
    
    Factory->>Agent: initialize_sandbox_tools()
    Agent->>Daytona: create_sandbox(password)
    Daytona-->>Agent: Sandbox instance
    Agent->>Daytona: start_supervisord_session()
    Agent->>Daytona: get_preview_link(6080)
    Agent->>Daytona: get_preview_link(8080)
    Daytona-->>Agent: VNC and website URLs
    
    Agent->>Agent: create sandbox tools<br/>(Browser, Files, Shell, Vision)
    Agent->>Agent: available_tools.add_tools()
    
    Factory-->>User: initialized SandboxManus
```

### Tool Collection

SandboxManus initializes with the following tools:

| Tool Type | Tools | Source |
|-----------|-------|--------|
| **Base Tools** | `AskHuman`, `Terminate` | [app/agent/sandbox_agent.py:37-45]() |
| **Sandbox Tools** | `SandboxBrowserTool`, `SandboxFilesTool`, `SandboxShellTool`, `SandboxVisionTool` | [app/agent/sandbox_agent.py:101-107]() |
| **MCP Tools** | Dynamic from configured servers | [app/agent/sandbox_agent.py:113-136]() |

**Sources:** [app/agent/sandbox_agent.py:21-224]()

## Access Methods

Sandboxes provide two HTTP-accessible interfaces for monitoring and interaction:

### VNC Access

The VNC interface provides real-time visual access to the sandbox desktop environment:

| Attribute | Value |
|-----------|-------|
| **Port** | 6080 |
| **Protocol** | noVNC (browser-based VNC client) |
| **Authentication** | Password from `config.daytona.VNC_password` |
| **URL Format** | `https://6080-sandbox-{id}.{region}.daytona.work` |
| **Use Case** | Monitor browser automation, debug visual issues |

### Web Preview

The web preview interface serves content from the sandbox's `/workspace` directory:

| Attribute | Value |
|-----------|-------|
| **Port** | 8080 |
| **Protocol** | HTTP |
| **Root Directory** | `/workspace` |
| **URL Format** | `https://8080-sandbox-{id}.{region}.daytona.work` |
| **Use Case** | View generated HTML, test web applications |

Both URLs are logged during sandbox initialization [app/daytona/tool_base.py:78-95]() and stored in `SandboxManus.sandbox_link` dictionary [app/agent/sandbox_agent.py:92-99]().

**Sources:** [app/agent/sandbox_agent.py:83-99](), [app/daytona/tool_base.py:78-95]()

## Sandbox Lifecycle Overview

The sandbox lifecycle consists of four primary phases:

```mermaid
stateDiagram-v2
    [*] --> Creating: create_sandbox()
    Creating --> Running: start_supervisord_session()
    Running --> Running: tool operations
    Running --> Stopped: auto_stop (15 min idle)
    Running --> Archived: auto_archive (24 hrs)
    Stopped --> Running: _ensure_sandbox()
    Archived --> Running: _ensure_sandbox()
    Running --> Deleted: cleanup()
    Deleted --> [*]
```

### State Transitions

| State | Description | Trigger |
|-------|-------------|---------|
| **Creating** | Sandbox is being provisioned | `create_sandbox()` called |
| **Running** | Sandbox is active and executing | supervisord started |
| **Stopped** | Sandbox paused to save resources | 15 minutes of inactivity |
| **Archived** | Sandbox hibernated | 24 hours since creation |
| **Deleted** | Sandbox permanently removed | `cleanup()` or manual deletion |

### Automatic State Management

`SandboxToolsBase._ensure_sandbox()` [app/daytona/tool_base.py:71-116]() automatically handles state transitions:

1. If `_sandbox` is `None`, creates new sandbox via `create_sandbox()`
2. If sandbox is `STOPPED` or `ARCHIVED`, calls `daytona.start()` and `start_supervisord_session()`
3. Returns ready-to-use `Sandbox` instance

This ensures tools can operate without manual state management.

**Sources:** [app/daytona/tool_base.py:71-116](), [app/daytona/sandbox.py:45-78]()

## Cleanup and Resource Management

The `SandboxManus.cleanup()` method [app/agent/sandbox_agent.py:188-196]() performs orderly shutdown:

```python
async def cleanup(self):
    """Clean up Manus agent resources."""
    if self.browser_context_helper:
        await self.browser_context_helper.cleanup_browser()
    if self._initialized:
        await self.disconnect_mcp_server()
        await self.delete_sandbox(self.sandbox.id if self.sandbox else "unknown")
        self._initialized = False
```

### Cleanup Sequence

1. **Browser Context**: Closes any active browser sessions
2. **MCP Servers**: Disconnects from all connected MCP servers
3. **Sandbox**: Deletes the sandbox instance via `delete_sandbox()` [app/daytona/sandbox.py:150-165]()
4. **State Reset**: Sets `_initialized` flag to `False`

This ensures no orphaned resources remain after agent termination.

**Sources:** [app/agent/sandbox_agent.py:188-196](), [app/daytona/sandbox.py:150-165]()

## Configuration

Sandbox behavior is controlled through the `[daytona]` section of `config.toml`:

| Setting | Default | Description |
|---------|---------|-------------|
| `daytona_api_key` | (required) | Authentication for Daytona platform |
| `daytona_server_url` | `https://app.daytona.io/api` | Daytona API endpoint |
| `daytona_target` | `us` | Region (us, eu) |
| `sandbox_image_name` | `whitezxj/sandbox:0.1.0` | Docker image with pre-configured services |
| `VNC_password` | `123456` | Password for VNC access |

Additional parameters set programmatically in `create_sandbox()` [app/daytona/sandbox.py:102-147]():

- `auto_stop_interval`: 15 minutes
- `auto_archive_interval`: 1440 minutes (24 hours)
- `resources`: 2 CPU, 4GB RAM, 5GB disk

**Sources:** [app/daytona/sandbox.py:102-147](), [app/daytona/README.md:14-32]()

## Integration with Other Systems

The Sandbox System integrates with multiple OpenManus components:

| Component | Integration Point | Purpose |
|-----------|-------------------|---------|
| **MCP Clients** | `SandboxManus.mcp_clients` | Exposes remote tools alongside sandbox tools |
| **Browser Context Helper** | `SandboxManus.browser_context_helper` | Tracks browser state for intelligent prompting |
| **Tool Collection** | `available_tools.add_tools()` | Dynamically adds sandbox and MCP tools |
| **LLM Integration** | Inherited from `ToolCallAgent` | Enables tool calling and reasoning |

The sandbox system is designed to be modular: sandbox tools can be used independently or combined with MCP tools for hybrid execution environments where some operations run locally and others in isolated sandboxes.

**Sources:** [app/agent/sandbox_agent.py:21-224]()

---

# Page: Daytona Integration

# Daytona Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/sandbox_agent.py](app/agent/sandbox_agent.py)
- [app/daytona/README.md](app/daytona/README.md)
- [app/daytona/sandbox.py](app/daytona/sandbox.py)
- [app/daytona/tool_base.py](app/daytona/tool_base.py)

</details>



## Purpose and Scope

This document details the integration between OpenManus and the Daytona platform for cloud-based sandbox execution environments. It covers sandbox creation, state management, configuration, and access mechanisms (VNC and web preview). 

For information about the sandbox-based tools that operate within Daytona sandboxes, see [Sandbox Tools](#5.8). For details on agents that utilize these sandboxes, see [Sandbox Agents](#3.6). For sandbox lifecycle patterns, see [Sandbox Lifecycle Management](#7.2).

---

## Daytona Platform Overview

Daytona provides cloud-based, containerized sandbox environments that OpenManus uses for isolated code execution, browser automation, and file operations. The integration enables:

- **Isolated Execution**: Sandboxes run in separate containers with controlled resources
- **Visual Access**: VNC interface on port 6080 for observing browser automation
- **Web Preview**: HTTP server on port 8080 for viewing generated content
- **State Persistence**: Sandboxes can be stopped, archived, and resumed
- **Process Management**: `supervisord` coordinates internal services

### Daytona Client Initialization

The Daytona client is initialized using configuration from `DaytonaSettings`:

```mermaid
graph LR
    subgraph "Configuration"
        DS["DaytonaSettings<br/>(config.toml)"]
    end
    
    subgraph "Daytona SDK"
        DC["DaytonaConfig"]
        D["Daytona Client"]
    end
    
    subgraph "Configuration Fields"
        AK["daytona_api_key"]
        SU["daytona_server_url"]
        TG["daytona_target"]
        IM["sandbox_image_name"]
        PW["VNC_password"]
    end
    
    DS --> AK
    DS --> SU
    DS --> TG
    DS --> IM
    DS --> PW
    
    AK --> DC
    SU --> DC
    TG --> DC
    
    DC --> D
    
    IM -.->|used in| CreateParams["CreateSandboxFromImageParams"]
    PW -.->|used in| CreateParams
```

**Sources:** [app/daytona/sandbox.py:13-42](), [app/daytona/tool_base.py:16-22]()

---

## Configuration

### DaytonaSettings Structure

| Field | Type | Purpose | Default |
|-------|------|---------|---------|
| `daytona_api_key` | `str` | Authentication token for Daytona API | Required |
| `daytona_server_url` | `str` | Daytona API endpoint | `"https://app.daytona.io/api"` |
| `daytona_target` | `str` | Geographic region (`us`, `eu`) | `"us"` |
| `sandbox_image_name` | `str` | Docker image for sandboxes | `"whitezxj/sandbox:0.1.0"` |
| `VNC_password` | `str` | Password for VNC access | `"123456"` |

### Example Configuration

```toml
[daytona]
daytona_api_key = "your-api-key-here"
daytona_server_url = "https://app.daytona.io/api"
daytona_target = "us"
sandbox_image_name = "whitezxj/sandbox:0.1.0"
VNC_password = "secure-password"
```

**Sources:** [app/daytona/README.md:14-32]()

---

## Sandbox Creation Process

### create_sandbox Function

The `create_sandbox()` function creates a new Daytona sandbox with all required services:

```mermaid
sequenceDiagram
    participant Caller
    participant create_sandbox
    participant DaytonaAPI as "Daytona API"
    participant Sandbox
    participant supervisord
    
    Caller->>create_sandbox: create_sandbox(password, project_id)
    
    create_sandbox->>create_sandbox: Build CreateSandboxFromImageParams
    Note over create_sandbox: - image: sandbox_image_name<br/>- env_vars: CHROME, VNC, etc.<br/>- resources: CPU, memory, disk<br/>- labels: project_id
    
    create_sandbox->>DaytonaAPI: daytona.create(params)
    DaytonaAPI-->>Sandbox: Sandbox instance
    
    create_sandbox->>supervisord: start_supervisord_session(sandbox)
    supervisord->>Sandbox: Create session "supervisord-session"
    supervisord->>Sandbox: Execute supervisord command
    Note over supervisord: /usr/bin/supervisord -n -c<br/>/etc/supervisor/conf.d/supervisord.conf
    supervisord->>supervisord: Sleep 25s (startup wait)
    
    create_sandbox-->>Caller: Return sandbox
```

### Sandbox Configuration Parameters

The sandbox is created with specific environment variables and resource allocation:

| Category | Parameter | Value | Purpose |
|----------|-----------|-------|---------|
| **Browser** | `CHROME_PERSISTENT_SESSION` | `"true"` | Maintain browser state |
| | `CHROME_DEBUGGING_PORT` | `"9222"` | Chrome DevTools Protocol |
| | `CHROME_DEBUGGING_HOST` | `"localhost"` | CDP binding |
| | `CHROME_PATH` | `""` | Use system Chrome |
| **Display** | `RESOLUTION` | `"1024x768x24"` | VNC display resolution |
| | `RESOLUTION_WIDTH` | `"1024"` | Width in pixels |
| | `RESOLUTION_HEIGHT` | `"768"` | Height in pixels |
| **Security** | `VNC_PASSWORD` | User-provided | VNC authentication |
| **Resources** | `cpu` | `2` | CPU cores |
| | `memory` | `4` | Memory in GB |
| | `disk` | `5` | Disk space in GB |
| **Lifecycle** | `auto_stop_interval` | `15` | Stop after 15 min idle |
| | `auto_archive_interval` | `1440` | Archive after 24 hours |

**Sources:** [app/daytona/sandbox.py:102-147]()

---

## Supervisord Integration

### Role of Supervisord

`supervisord` is started in every sandbox to manage internal processes, particularly the Chrome browser with debugging capabilities enabled. This ensures services remain running throughout the sandbox lifecycle.

```mermaid
graph TB
    subgraph "Sandbox Container"
        SV["supervisord<br/>(session: supervisord-session)"]
        
        subgraph "Managed Processes"
            CH["Chrome Browser<br/>(port 9222)"]
            VNC["VNC Server<br/>(port 6080)"]
            WEB["HTTP Server<br/>(port 8080)"]
        end
    end
    
    subgraph "External Access"
        VNCC["VNC Client"]
        WEBC["Web Browser"]
    end
    
    SV -->|manages| CH
    SV -->|manages| VNC
    SV -->|manages| WEB
    
    VNCC -.->|connects to| VNC
    WEBC -.->|connects to| WEB
    
    CH -.->|CDP protocol| Tools["Sandbox Tools"]
```

### start_supervisord_session Function

```mermaid
sequenceDiagram
    participant Caller
    participant SSS as "start_supervisord_session"
    participant SB as "sandbox.process"
    
    Caller->>SSS: start_supervisord_session(sandbox)
    SSS->>SSS: session_id = "supervisord-session"
    SSS->>SB: create_session(session_id)
    
    SSS->>SB: execute_session_command(session_id, request)
    Note over SSS,SB: command: /usr/bin/supervisord -n -c ...<br/>async: true
    
    SSS->>SSS: sleep(25)
    Note over SSS: Wait for supervisord startup
    
    SSS-->>Caller: Return (logs success)
```

**Sources:** [app/daytona/sandbox.py:80-99]()

---

## Sandbox State Management

### State Transitions

Daytona sandboxes have multiple states that affect availability:

```mermaid
stateDiagram-v2
    [*] --> RUNNING: create_sandbox()
    RUNNING --> STOPPED: Auto-stop (15 min idle)
    STOPPED --> RUNNING: daytona.start()
    STOPPED --> ARCHIVED: Auto-archive (24 hours)
    ARCHIVED --> RUNNING: daytona.start()
    RUNNING --> [*]: delete_sandbox()
    STOPPED --> [*]: delete_sandbox()
    ARCHIVED --> [*]: delete_sandbox()
    
    note right of RUNNING
        Sandbox is active
        Tools can execute
    end note
    
    note right of STOPPED
        Sandbox paused
        Can be resumed
    end note
    
    note right of ARCHIVED
        Sandbox dormant
        Requires restart
    end note
```

### State Checking and Recovery

The `_ensure_sandbox()` method in `SandboxToolsBase` handles state transitions automatically:

```mermaid
flowchart TD
    Start["_ensure_sandbox() called"]
    CheckNull{"self._sandbox<br/>is None?"}
    CheckState{"sandbox.state in<br/>[STOPPED, ARCHIVED]?"}
    Create["create_sandbox()"]
    Start_SB["daytona.start(sandbox)"]
    StartSup["start_supervisord_session(sandbox)"]
    Return["Return sandbox"]
    
    Start --> CheckNull
    CheckNull -->|Yes| Create
    CheckNull -->|No| CheckState
    
    Create --> Return
    
    CheckState -->|Yes| Start_SB
    CheckState -->|No| Return
    
    Start_SB --> StartSup
    StartSup --> Return
```

**Sources:** [app/daytona/tool_base.py:71-116](), [app/daytona/sandbox.py:45-77]()

---

## Access Points

### VNC Access (Port 6080)

VNC provides visual access to the sandbox desktop, essential for observing browser automation:

| Feature | Details |
|---------|---------|
| **Port** | `6080` |
| **Protocol** | VNC over WebSocket |
| **URL Format** | `https://6080-sandbox-{id}.{region}.daytona.work` |
| **Authentication** | Password-protected (from `VNC_password`) |
| **Use Case** | Visual monitoring of `SandboxBrowserTool` operations |

### Web Preview (Port 8080)

HTTP server for viewing generated content:

| Feature | Details |
|---------|---------|
| **Port** | `8080` |
| **Protocol** | HTTP |
| **URL Format** | `https://8080-sandbox-{id}.{region}.daytona.work` |
| **Root Directory** | `/workspace` |
| **Use Case** | Previewing HTML, images, and other web content |

### URL Retrieval and Display

```mermaid
sequenceDiagram
    participant Tool as "SandboxToolsBase"
    participant SB as "Sandbox"
    participant Log as "Logger"
    
    Tool->>SB: get_preview_link(6080)
    SB-->>Tool: vnc_link object
    
    Tool->>SB: get_preview_link(8080)
    SB-->>Tool: website_link object
    
    Tool->>Tool: Extract URL from link objects
    
    alt URLs not yet printed
        Tool->>Log: print VNC URL
        Tool->>Log: print Website URL
        Tool->>Tool: Set _urls_printed = True
    end
```

**Sources:** [app/daytona/tool_base.py:78-95](), [app/agent/sandbox_agent.py:83-99]()

---

## Integration with SandboxManus Agent

### Initialization Flow

The `SandboxManus` agent integrates Daytona sandboxes with OpenManus agents:

```mermaid
graph TD
    subgraph "SandboxManus.create()"
        Init["Initialize instance"]
        InitMCP["initialize_mcp_servers()"]
        InitSB["initialize_sandbox_tools()"]
        MarkInit["Set _initialized = True"]
    end
    
    subgraph "initialize_sandbox_tools()"
        CreateSB["create_sandbox(password)"]
        GetLinks["Get VNC and website links"]
        StoreLinks["Store in sandbox_link dict"]
        CreateTools["Create SandboxBrowserTool,<br/>SandboxFilesTool,<br/>SandboxShellTool,<br/>SandboxVisionTool"]
        AddTools["Add to available_tools"]
    end
    
    Init --> InitMCP
    InitMCP --> InitSB
    InitSB --> CreateSB
    CreateSB --> GetLinks
    GetLinks --> StoreLinks
    StoreLinks --> CreateTools
    CreateTools --> AddTools
    AddTools --> MarkInit
```

### Sandbox Link Tracking

The agent maintains a mapping of sandbox IDs to access URLs:

```python
sandbox_link: Dict[str, Dict[str, str]] = {
    "sandbox-id-1": {
        "vnc": "https://6080-sandbox-123.us.daytona.work",
        "website": "https://8080-sandbox-123.us.daytona.work"
    }
}
```

**Sources:** [app/agent/sandbox_agent.py:55-111]()

---

## SandboxToolsBase Class

### Architecture

`SandboxToolsBase` serves as the abstract base for all Daytona-integrated tools:

```mermaid
classDiagram
    class SandboxToolsBase {
        -_sandbox: Optional~Sandbox~
        -_sandbox_id: Optional~str~
        -_sandbox_pass: Optional~str~
        +workspace_path: str = "/workspace"
        -_sessions: dict~str, str~
        +_urls_printed: ClassVar~bool~ = False
        
        +_ensure_sandbox() Sandbox
        +sandbox: Sandbox
        +sandbox_id: str
        +clean_path(path) str
    }
    
    class BaseTool {
        <<abstract>>
    }
    
    class SandboxBrowserTool
    class SandboxFilesTool
    class SandboxShellTool
    class SandboxVisionTool
    
    BaseTool <|-- SandboxToolsBase
    SandboxToolsBase <|-- SandboxBrowserTool
    SandboxToolsBase <|-- SandboxFilesTool
    SandboxToolsBase <|-- SandboxShellTool
    SandboxToolsBase <|-- SandboxVisionTool
```

### Key Properties and Methods

| Member | Type | Purpose |
|--------|------|---------|
| `_sandbox` | `Optional[Sandbox]` | Cached sandbox instance |
| `_sandbox_id` | `Optional[str]` | Sandbox identifier |
| `workspace_path` | `str` | Base directory (`/workspace`) |
| `_urls_printed` | `ClassVar[bool]` | Class-level flag to print URLs once |
| `_ensure_sandbox()` | `async` method | Lazy initialization and state recovery |
| `sandbox` | `property` | Synchronous access to sandbox instance |
| `clean_path(path)` | method | Normalize paths relative to workspace |

**Sources:** [app/daytona/tool_base.py:50-138]()

---

## Sandbox Deletion

### delete_sandbox Function

Proper cleanup of sandbox resources:

```mermaid
sequenceDiagram
    participant Agent as "SandboxManus"
    participant DF as "delete_sandbox()"
    participant DC as "Daytona Client"
    
    Agent->>DF: delete_sandbox(sandbox_id)
    
    DF->>DC: daytona.get(sandbox_id)
    DC-->>DF: sandbox instance
    
    DF->>DC: daytona.delete(sandbox)
    DC-->>DF: Success
    
    DF-->>Agent: Return True
    
    Note over Agent: Remove from sandbox_link
```

### Integration with Agent Cleanup

```python
async def cleanup(self):
    # ... other cleanup
    if self._initialized:
        await self.disconnect_mcp_server()
        await self.delete_sandbox(self.sandbox.id)
        self._initialized = False
```

**Sources:** [app/daytona/sandbox.py:150-165](), [app/agent/sandbox_agent.py:188-196]()

---

## Error Handling and Logging

### Logging Strategy

The Daytona integration employs comprehensive logging at key points:

| Event | Log Level | Message |
|-------|-----------|---------|
| Configuration loaded | `INFO` | `"Daytona API key configured successfully"` |
| Sandbox creation started | `INFO` | `"Creating new Daytona sandbox environment"` |
| Sandbox created | `INFO` | `"Sandbox created with ID: {sandbox.id}"` |
| Supervisord started | `INFO` | `"Supervisord started in session {session_id}"` |
| Sandbox state issue | `INFO` | `"Sandbox is in {state} state. Starting..."` |
| Connection error | `ERROR` | `"Error retrieving or starting sandbox: {error}"` |
| Deletion error | `ERROR` | `"Error deleting sandbox {id}: {error}"` |

### Exception Propagation

All Daytona operations propagate exceptions to the caller for proper handling:

```python
try:
    sandbox = create_sandbox(password=password)
except Exception as e:
    logger.error(f"Error initializing sandbox tools: {e}")
    raise  # Propagate to caller
```

**Sources:** [app/daytona/sandbox.py:19-42](), [app/daytona/tool_base.py:96-98](), [app/agent/sandbox_agent.py:109-111]()

---

## Complete Lifecycle Example

```mermaid
sequenceDiagram
    participant User
    participant SM as "SandboxManus"
    participant CS as "create_sandbox()"
    participant DT as "Daytona API"
    participant SB as "Sandbox"
    participant Tools as "Sandbox Tools"
    
    User->>SM: SandboxManus.create()
    SM->>SM: initialize_mcp_servers()
    SM->>SM: initialize_sandbox_tools()
    
    SM->>CS: create_sandbox(password)
    CS->>DT: daytona.create(params)
    DT-->>SB: Create container
    CS->>SB: start_supervisord_session()
    SB-->>SM: Return sandbox + URLs
    
    SM->>SM: Create SandboxBrowserTool, etc.
    SM->>SM: Add tools to available_tools
    
    User->>SM: Execute task
    SM->>Tools: Execute tool operations
    Tools->>SB: Interact via Daytona API
    
    User->>SM: cleanup()
    SM->>DT: delete_sandbox(id)
    DT->>SB: Destroy container
```

**Sources:** [app/agent/sandbox_agent.py:64-111](), [app/daytona/sandbox.py:102-147]()

---

# Page: Sandbox Lifecycle Management

# Sandbox Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/sandbox_agent.py](app/agent/sandbox_agent.py)
- [app/daytona/README.md](app/daytona/README.md)
- [app/daytona/sandbox.py](app/daytona/sandbox.py)
- [app/daytona/tool_base.py](app/daytona/tool_base.py)

</details>



## Purpose and Scope

This document details the lifecycle management of Daytona sandboxes in OpenManus, covering sandbox creation, state transitions, supervisord initialization, access point generation, and cleanup procedures. For information about the Daytona platform integration and API configuration, see [Daytona Integration](#7.1). For information about sandbox-based agents that utilize these lifecycle mechanisms, see [Sandbox-Based Agents](#7.3).

## Overview

Sandbox lifecycle management ensures that isolated execution environments are properly created, maintained, and destroyed. The system handles state transitions automatically, initializes required services (supervisord, Chrome), and provides access points for monitoring and interaction.

**Lifecycle Stages:**

| Stage | Functions | State Transitions |
|-------|-----------|-------------------|
| Creation | `create_sandbox()` | None → RUNNING |
| State Check | `_ensure_sandbox()`, `get_or_start_sandbox()` | STOPPED/ARCHIVED → RUNNING |
| Initialization | `start_supervisord_session()` | Internal service startup |
| Access | `get_preview_link()` | N/A (URL generation) |
| Cleanup | `delete_sandbox()` | RUNNING → Deleted |

Sources: [app/daytona/sandbox.py:1-166](), [app/daytona/tool_base.py:71-116]()

## Sandbox State Model

```mermaid
stateDiagram-v2
    [*] --> Creating: create_sandbox()
    Creating --> RUNNING: Initialization complete
    RUNNING --> STOPPED: Auto-stop or manual
    RUNNING --> ARCHIVED: Auto-archive after timeout
    STOPPED --> RUNNING: daytona.start()
    ARCHIVED --> RUNNING: daytona.start()
    RUNNING --> [*]: delete_sandbox()
    STOPPED --> [*]: delete_sandbox()
    ARCHIVED --> [*]: delete_sandbox()
    
    note right of RUNNING
        Supervisord running
        Chrome available
        Services active
    end note
    
    note right of STOPPED
        Resources deallocated
        State preserved
        Fast restart
    end note
    
    note right of ARCHIVED
        Long-term storage
        Slower restart
        Requires re-init
    end note
```

The Daytona platform manages sandbox states through `SandboxState` enum. OpenManus monitors these states and automatically restarts sandboxes when needed. Auto-stop occurs after 15 minutes of inactivity, and auto-archive after 24 hours.

Sources: [app/daytona/sandbox.py:54-77](), [app/daytona/tool_base.py:100-116]()

## Sandbox Creation Flow

The `create_sandbox()` function creates a new sandbox with all required configuration and services.

```mermaid
sequenceDiagram
    participant Agent as "SandboxManus/SandboxToolsBase"
    participant CS as "create_sandbox()"
    participant Daytona as "Daytona Client"
    participant Sandbox as "Sandbox Instance"
    participant Session as "supervisord session"

    Agent->>CS: create_sandbox(password, project_id?)
    CS->>CS: Build CreateSandboxFromImageParams
    Note over CS: Image: whitezxj/sandbox:0.1.0<br/>Resources: 2 CPU, 4GB RAM, 5GB disk<br/>Env vars: VNC, Chrome config
    
    CS->>Daytona: daytona.create(params)
    Daytona->>Sandbox: Initialize container
    Sandbox-->>Daytona: sandbox.id
    Daytona-->>CS: Sandbox object
    
    CS->>CS: start_supervisord_session(sandbox)
    CS->>Sandbox: process.create_session("supervisord-session")
    Sandbox-->>CS: Session created
    
    CS->>Sandbox: execute_session_command(supervisord cmd)
    Note over Sandbox: /usr/bin/supervisord -n -c<br/>/etc/supervisor/conf.d/supervisord.conf
    Sandbox->>Session: Start supervisord
    Session->>Session: Initialize Chrome on :9222
    Session->>Session: Start VNC server on :6080
    Session->>Session: Start web server on :8080
    
    CS->>CS: sleep(25 seconds)
    Note over CS: Wait for services to stabilize
    
    CS-->>Agent: Sandbox ready
    Agent->>Sandbox: get_preview_link(6080)
    Sandbox-->>Agent: VNC URL
    Agent->>Sandbox: get_preview_link(8080)
    Sandbox-->>Agent: Website URL
```

Sources: [app/daytona/sandbox.py:102-147](), [app/daytona/sandbox.py:80-99]()

### Creation Parameters

The `CreateSandboxFromImageParams` specifies the sandbox configuration:

**Image Configuration:**
- **Image:** `whitezxj/sandbox:0.1.0` - Pre-configured with Chrome, supervisord, VNC
- **Public:** `true` - Allows external access to preview links
- **Labels:** Optional `project_id` for tracking

**Environment Variables:**

| Variable | Value | Purpose |
|----------|-------|---------|
| `CHROME_PERSISTENT_SESSION` | `"true"` | Maintains browser session across operations |
| `RESOLUTION` | `"1024x768x24"` | VNC display resolution |
| `VNC_PASSWORD` | From config | Secure VNC access |
| `CHROME_DEBUGGING_PORT` | `"9222"` | Chrome DevTools Protocol port |
| `CHROME_DEBUGGING_HOST` | `"localhost"` | CDP host binding |

**Resources:**
- **CPU:** 2 cores
- **Memory:** 4 GB
- **Disk:** 5 GB
- **Auto-stop:** 15 minutes of inactivity
- **Auto-archive:** 24 hours (1440 minutes)

Sources: [app/daytona/sandbox.py:113-137]()

## Supervisord Initialization

The `start_supervisord_session()` function is critical for sandbox functionality. Supervisord manages internal services including Chrome with debugging enabled.

```mermaid
flowchart TD
    Start["start_supervisord_session(sandbox)"]
    CreateSession["sandbox.process.create_session('supervisord-session')"]
    ExecuteCmd["execute_session_command()<br/>SessionExecuteRequest"]
    Command["Command: /usr/bin/supervisord -n -c<br/>/etc/supervisor/conf.d/supervisord.conf"]
    Async["var_async=True<br/>(non-blocking execution)"]
    Sleep["time.sleep(25)"]
    SupervStart["Supervisord starts"]
    ChromeStart["Chrome launches on port 9222"]
    VNCStart["VNC server starts on port 6080"]
    WebStart["Web server starts on port 8080"]
    Complete["Services ready"]
    
    Start --> CreateSession
    CreateSession --> ExecuteCmd
    ExecuteCmd --> Command
    ExecuteCmd --> Async
    Command --> Sleep
    Async --> Sleep
    Sleep --> SupervStart
    SupervStart --> ChromeStart
    SupervStart --> VNCStart
    SupervStart --> WebStart
    ChromeStart --> Complete
    VNCStart --> Complete
    WebStart --> Complete
```

**Why Supervisord is Required:**

Supervisord acts as a process manager within the sandbox, ensuring that:
1. **Chrome** runs with debugging port enabled (`:9222`) for `SandboxBrowserTool`
2. **VNC server** provides visual access for monitoring browser automation
3. **Web server** serves files from `/workspace` for preview
4. **Process persistence** - services restart if they crash
5. **Session management** - enables asynchronous, long-running processes

The 25-second sleep ensures services are fully initialized before tool operations begin.

Sources: [app/daytona/sandbox.py:80-99]()

## State Management and Recovery

The `_ensure_sandbox()` method in `SandboxToolsBase` implements automatic state recovery.

```mermaid
flowchart TD
    EnsureStart["_ensure_sandbox()"]
    CheckCache{"self._sandbox<br/>exists?"}
    GetSandbox["Get from Daytona API"]
    CheckState{"sandbox.state"}
    Running["RUNNING state"]
    NotRunning["STOPPED or ARCHIVED"]
    StartSandbox["daytona.start(sandbox)"]
    StartSupervisord["start_supervisord_session(sandbox)"]
    CreateNew["create_sandbox(password)"]
    GetURLs["get_preview_link(6080)<br/>get_preview_link(8080)"]
    PrintURLs["Print VNC & Website URLs<br/>(once per class)"]
    Return["Return sandbox"]
    
    EnsureStart --> CheckCache
    CheckCache -->|No| CreateNew
    CheckCache -->|Yes| CheckState
    CreateNew --> GetURLs
    GetURLs --> PrintURLs
    PrintURLs --> Return
    
    CheckState -->|RUNNING| Running
    CheckState -->|STOPPED/ARCHIVED| NotRunning
    NotRunning --> StartSandbox
    StartSandbox --> StartSupervisord
    StartSupervisord --> Running
    Running --> Return
```

**State Recovery Process:**

1. **First call:** `_ensure_sandbox()` creates a new sandbox via `create_sandbox()`
2. **Subsequent calls:** Checks cached `_sandbox` object state
3. **If STOPPED/ARCHIVED:** Calls `daytona.start()` to resume
4. **After restart:** Runs `start_supervisord_session()` to reinitialize services
5. **URL printing:** Uses class variable `_urls_printed` to print URLs only once

This pattern ensures sandbox tools always have a running environment, transparently handling platform-initiated stops or archives.

Sources: [app/daytona/tool_base.py:71-116](), [app/daytona/sandbox.py:45-77]()

## Access Point Generation

Sandboxes expose two HTTP endpoints for external access:

```mermaid
graph LR
    subgraph "Sandbox Container"
        VNC["VNC Server<br/>Port 6080"]
        Web["Web Server<br/>Port 8080"]
        FS["/workspace<br/>File System"]
    end
    
    subgraph "Daytona Platform"
        Proxy["HTTP Proxy"]
    end
    
    subgraph "External Access"
        VNCLink["VNC URL<br/>6080-sandbox-{id}.proxy.daytona.work"]
        WebLink["Website URL<br/>8080-sandbox-{id}.proxy.daytona.work"]
    end
    
    VNC --> Proxy
    Web --> Proxy
    Web --> FS
    Proxy --> VNCLink
    Proxy --> WebLink
```

**Access Methods:**

| Port | Service | URL Pattern | Purpose |
|------|---------|-------------|---------|
| 6080 | VNC | `https://6080-sandbox-{id}.{region}.proxy.daytona.work` | Visual browser monitoring |
| 8080 | HTTP | `https://8080-sandbox-{id}.{region}.proxy.daytona.work` | Preview generated files |

**URL Generation:**

```python
# In SandboxManus.initialize_sandbox_tools()
vnc_link = sandbox.get_preview_link(6080)
website_link = sandbox.get_preview_link(8080)
vnc_url = vnc_link.url if hasattr(vnc_link, 'url') else str(vnc_link)
website_url = website_link.url if hasattr(website_link, 'url') else str(website_link)
```

URLs are stored in `sandbox_link` dictionary for agent reference and logged for user access.

Sources: [app/agent/sandbox_agent.py:83-99](), [app/daytona/tool_base.py:79-95]()

## Agent Integration

`SandboxManus` integrates sandbox lifecycle with agent execution.

```mermaid
sequenceDiagram
    participant Main as "sandbox_main.py"
    participant Factory as "SandboxManus.create()"
    participant Agent as "SandboxManus Instance"
    participant Init as "initialize_sandbox_tools()"
    participant Sandbox as "Sandbox Instance"
    participant Tools as "Sandbox Tools"
    participant Cleanup as "cleanup()"
    
    Main->>Factory: await SandboxManus.create()
    Factory->>Agent: __init__()
    Factory->>Agent: initialize_mcp_servers()
    Factory->>Init: initialize_sandbox_tools()
    
    Init->>Sandbox: create_sandbox(password)
    Sandbox-->>Init: Sandbox object
    Init->>Sandbox: get_preview_link(6080)
    Init->>Sandbox: get_preview_link(8080)
    Init->>Init: Store in sandbox_link dict
    Init->>Init: Log URLs
    
    Init->>Tools: Create SandboxBrowserTool(sandbox)
    Init->>Tools: Create SandboxFilesTool(sandbox)
    Init->>Tools: Create SandboxShellTool(sandbox)
    Init->>Tools: Create SandboxVisionTool(sandbox)
    Init->>Agent: available_tools.add_tools(*sb_tools)
    
    Factory->>Agent: Set _initialized = True
    Factory-->>Main: SandboxManus ready
    
    Main->>Agent: run() - Execute tasks
    Note over Agent: Agent uses sandbox tools<br/>State managed by _ensure_sandbox()
    
    Main->>Cleanup: cleanup()
    Cleanup->>Agent: browser_context_helper.cleanup_browser()
    Cleanup->>Agent: disconnect_mcp_server()
    Cleanup->>Sandbox: delete_sandbox(sandbox.id)
    Cleanup->>Agent: Set _initialized = False
```

**Initialization Pattern:**

The `create()` class method ensures proper async initialization:

1. **Construct agent:** `instance = cls(**kwargs)`
2. **Initialize MCP servers:** `await initialize_mcp_servers()`
3. **Initialize sandbox:** `await initialize_sandbox_tools()`
4. **Set flag:** `_initialized = True`

This pattern prevents partial initialization and ensures sandbox is ready before agent execution.

Sources: [app/agent/sandbox_agent.py:64-111]()

## Cleanup and Deletion

```mermaid
flowchart TD
    CleanupStart["cleanup() called"]
    BrowserClean{"browser_context_helper<br/>exists?"}
    CloseBrowser["cleanup_browser()"]
    CheckInit{"_initialized<br/>flag?"}
    DisconnectMCP["disconnect_mcp_server()"]
    DeleteSB["delete_sandbox(sandbox.id)"]
    RemoveLink["Remove from sandbox_link dict"]
    DaytonaAPI["daytona.delete(sandbox)"]
    ResetFlag["Set _initialized = False"]
    Done["Cleanup complete"]
    
    CleanupStart --> BrowserClean
    BrowserClean -->|Yes| CloseBrowser
    BrowserClean -->|No| CheckInit
    CloseBrowser --> CheckInit
    CheckInit -->|True| DisconnectMCP
    CheckInit -->|False| Done
    DisconnectMCP --> DeleteSB
    DeleteSB --> RemoveLink
    DeleteSB --> DaytonaAPI
    RemoveLink --> ResetFlag
    DaytonaAPI --> ResetFlag
    ResetFlag --> Done
```

**Cleanup Sequence:**

The `cleanup()` method in `SandboxManus` performs orderly resource deallocation:

1. **Browser cleanup:** Close Playwright contexts if browser was used
2. **MCP disconnection:** Close all MCP server connections
3. **Sandbox deletion:** Remove sandbox from Daytona platform
4. **Link removal:** Delete entries from `sandbox_link` dictionary
5. **Flag reset:** Set `_initialized = False` to prevent double-cleanup

**Deletion Function:**

```python
# app/daytona/sandbox.py:150-165
async def delete_sandbox(sandbox_id: str):
    sandbox = daytona.get(sandbox_id)
    daytona.delete(sandbox)
```

The deletion is permanent and cannot be undone. All workspace files are lost unless explicitly saved elsewhere.

Sources: [app/agent/sandbox_agent.py:188-196](), [app/agent/sandbox_agent.py:177-186](), [app/daytona/sandbox.py:150-165]()

## Error Handling and Recovery

The lifecycle management includes error handling at each stage:

**Creation Errors:**
- Invalid API key → Raises exception, logged via logger
- Insufficient resources → Daytona API returns error
- Image not found → Daytona API returns error

**State Transition Errors:**
- Start failure on STOPPED sandbox → Logged and re-raised in `_ensure_sandbox()`
- Start failure on ARCHIVED sandbox → Logged and re-raised in `_ensure_sandbox()`

**Supervisord Errors:**
- Session creation failure → Logged and re-raised in `start_supervisord_session()`
- Command execution failure → Logged and re-raised

**Deletion Errors:**
- Sandbox not found → Logged and re-raised in `delete_sandbox()`
- Permission denied → Logged and re-raised

All errors are logged using the `logger` module and propagated to the caller for handling.

Sources: [app/daytona/sandbox.py:96-99](), [app/daytona/tool_base.py:96-98](), [app/agent/sandbox_agent.py:109-111]()

## Configuration Reference

Sandbox lifecycle behavior is configured via `config.toml`:

```toml
[daytona]
daytona_api_key = ""                    # Required for authentication
daytona_server_url = "https://app.daytona.io/api"
daytona_target = "us"                   # Region: us, eu
sandbox_image_name = "whitezxj/sandbox:0.1.0"
VNC_password = "123456"                 # Default if not specified
```

**Configuration Usage:**

- `daytona_api_key`: Used in `DaytonaConfig` for API authentication
- `daytona_server_url`: Daytona API endpoint
- `daytona_target`: Geographic region for sandbox deployment
- `sandbox_image_name`: Docker image in `CreateSandboxFromImageParams`
- `VNC_password`: Passed to `create_sandbox()` and set as environment variable

Sources: [app/daytona/sandbox.py:17-42](), [app/config/__init__.py]()

## Lifecycle Best Practices

1. **Always use the factory method:** `await SandboxManus.create()` ensures proper initialization
2. **Handle cleanup:** Call `cleanup()` in try-finally blocks or context managers
3. **Monitor state transitions:** Check logs for STOPPED/ARCHIVED events
4. **Use VNC URLs:** Debug browser automation visually via VNC links
5. **Set appropriate timeouts:** Adjust auto-stop (15min) and auto-archive (24h) based on workload
6. **Validate password:** Ensure `VNC_password` is set in config for secure access
7. **Check initialization flag:** Tools should verify `_initialized` before use

Sources: [app/agent/sandbox_agent.py:64-70](), [app/agent/sandbox_agent.py:188-196]()

---

# Page: Sandbox-Based Agents

# Sandbox-Based Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/sandbox_agent.py](app/agent/sandbox_agent.py)
- [app/daytona/sandbox.py](app/daytona/sandbox.py)

</details>



This document details the implementation and operation of sandbox-based agents in OpenManus, specifically the `SandboxManus` agent class. These agents execute tasks within isolated Daytona sandbox environments, providing secure execution of potentially untrusted code while integrating both sandbox-specific tools and remote MCP tools. This page focuses on the agent implementation itself; for details on the underlying Daytona integration, see [7.1](#7.1), and for sandbox lifecycle management, see [7.2](#7.2).

## SandboxManus Agent Overview

The `SandboxManus` class is a specialized agent that operates exclusively within Daytona sandbox environments. Unlike the standard `Manus` agent (see [3.2](#3.2)), `SandboxManus` uses sandbox-based tools for all operations including file manipulation, shell commands, browser automation, and visual analysis.

### Class Architecture

```mermaid
graph TB
    subgraph "Agent Hierarchy"
        BaseAgent["BaseAgent<br/>(Abstract)"]
        ToolCallAgent["ToolCallAgent<br/>(Think-Act Cycle)"]
        SandboxManus["SandboxManus<br/>(Sandbox Execution)"]
    end
    
    subgraph "Core Components"
        ToolCollection["ToolCollection<br/>(Tool Management)"]
        MCPClients["MCPClients<br/>(MCP Connection Manager)"]
        BrowserContextHelper["BrowserContextHelper<br/>(Browser State)"]
        Sandbox["Sandbox Object<br/>(Daytona Instance)"]
    end
    
    subgraph "Sandbox Tools"
        SBB["SandboxBrowserTool"]
        SBF["SandboxFilesTool"]
        SBS["SandboxShellTool"]
        SBV["SandboxVisionTool"]
    end
    
    subgraph "Utility Tools"
        AskHuman["AskHuman"]
        Terminate["Terminate"]
    end
    
    subgraph "Dynamic MCP Tools"
        MCPTool1["MCPClientTool<br/>(server1_tool_a)"]
        MCPTool2["MCPClientTool<br/>(server1_tool_b)"]
        MCPTool3["MCPClientTool<br/>(server2_tool_x)"]
    end
    
    BaseAgent <|-- ToolCallAgent
    ToolCallAgent <|-- SandboxManus
    
    SandboxManus --> ToolCollection
    SandboxManus --> MCPClients
    SandboxManus --> BrowserContextHelper
    SandboxManus --> Sandbox
    
    ToolCollection --> SBB
    ToolCollection --> SBF
    ToolCollection --> SBS
    ToolCollection --> SBV
    ToolCollection --> AskHuman
    ToolCollection --> Terminate
    ToolCollection --> MCPTool1
    ToolCollection --> MCPTool2
    ToolCollection --> MCPTool3
    
    MCPClients --> MCPTool1
    MCPClients --> MCPTool2
    MCPClients --> MCPTool3
    
    BrowserContextHelper --> SBB
```

**Sources:** [app/agent/sandbox_agent.py:1-224]()

The `SandboxManus` class inherits from `ToolCallAgent` and adds:
- Sandbox environment management via Daytona
- Sandbox-specific tool suite (browser, files, shell, vision)
- MCP server connectivity within sandbox context
- Browser context awareness for web automation tasks

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Agent identifier: "SandboxManus" |
| `system_prompt` | `str` | Uses standard `SYSTEM_PROMPT` from Manus |
| `next_step_prompt` | `str` | Uses standard `NEXT_STEP_PROMPT` |
| `max_steps` | `int` | Maximum thinking cycles: 20 |
| `sandbox` | `Sandbox` | Daytona sandbox instance |
| `sandbox_link` | `Dict[str, Dict[str, str]]` | VNC and website URLs per sandbox |
| `mcp_clients` | `MCPClients` | MCP connection manager |
| `connected_servers` | `Dict[str, str]` | Tracks active MCP servers |
| `browser_context_helper` | `BrowserContextHelper` | Manages browser state |

**Sources:** [app/agent/sandbox_agent.py:21-56]()

## Initialization Flow

`SandboxManus` uses an asynchronous factory pattern for initialization due to the need to create Daytona sandboxes and establish MCP connections before the agent can operate.

### Factory Method Pattern

```mermaid
sequenceDiagram
    participant Client
    participant Factory as "SandboxManus.create()"
    participant Instance as "SandboxManus Instance"
    participant InitMCP as "initialize_mcp_servers()"
    participant InitSandbox as "initialize_sandbox_tools()"
    participant Daytona as "Daytona Platform"
    
    Client->>Factory: await SandboxManus.create()
    Factory->>Instance: __init__(**kwargs)
    Instance-->>Factory: instance
    
    Factory->>InitMCP: await initialize_mcp_servers()
    loop For each MCP server in config
        InitMCP->>InitMCP: connect_mcp_server()
        InitMCP->>Instance: Add MCPClientTool to available_tools
    end
    InitMCP-->>Factory: MCP tools ready
    
    Factory->>InitSandbox: await initialize_sandbox_tools(password)
    InitSandbox->>Daytona: create_sandbox(password)
    Daytona-->>InitSandbox: Sandbox object
    InitSandbox->>InitSandbox: Get VNC URL (port 6080)
    InitSandbox->>InitSandbox: Get website URL (port 8080)
    InitSandbox->>InitSandbox: Store sandbox_link
    
    Note over InitSandbox: Create sandbox tools
    InitSandbox->>Instance: Add SandboxBrowserTool
    InitSandbox->>Instance: Add SandboxFilesTool
    InitSandbox->>Instance: Add SandboxShellTool
    InitSandbox->>Instance: Add SandboxVisionTool
    
    InitSandbox-->>Factory: Sandbox tools ready
    
    Factory->>Instance: Set _initialized = True
    Factory-->>Client: Fully initialized SandboxManus
```

**Sources:** [app/agent/sandbox_agent.py:63-111]()

### Initialization Process

The factory method `create()` performs the following steps:

1. **Synchronous Construction** [app/agent/sandbox_agent.py:66]()
   - Creates base instance with provided kwargs
   - `model_validator` initializes `BrowserContextHelper` [app/agent/sandbox_agent.py:57-61]()

2. **MCP Server Initialization** [app/agent/sandbox_agent.py:67]()
   - Reads MCP server configuration from `config.mcp_config.servers`
   - Connects to each configured server (SSE or STDIO)
   - Adds `MCPClientTool` instances to `available_tools`

3. **Sandbox Creation** [app/agent/sandbox_agent.py:68]()
   - Creates new Daytona sandbox with VNC password
   - Retrieves VNC URL (port 6080) for visual monitoring
   - Retrieves website URL (port 8080) for content preview
   - Stores URLs in `sandbox_link` dictionary

4. **Sandbox Tool Addition** [app/agent/sandbox_agent.py:101-107]()
   - Creates four sandbox tools passing the sandbox instance
   - Adds tools to agent's `ToolCollection`

**Sources:** [app/agent/sandbox_agent.py:63-111]()

## Sandbox Tool Integration

The `SandboxManus` agent integrates four specialized sandbox tools that operate within the isolated Daytona environment.

### Sandbox Tool Suite

```mermaid
graph LR
    subgraph "SandboxManus Agent"
        TC["ToolCollection"]
    end
    
    subgraph "Sandbox Tools (extends SandboxToolsBase)"
        SBT["SandboxBrowserTool<br/>Web automation in sandbox"]
        SFT["SandboxFilesTool<br/>File I/O operations"]
        SST["SandboxShellTool<br/>Command execution"]
        SVT["SandboxVisionTool<br/>Screenshot analysis"]
    end
    
    subgraph "Daytona Sandbox Instance"
        Chrome["Chrome Browser<br/>(debugging port 9222)"]
        FS["File System<br/>(/workspace)"]
        Shell["Shell Environment<br/>(bash/sh)"]
        VNC["VNC Server<br/>(port 6080)"]
    end
    
    TC --> SBT
    TC --> SFT
    TC --> SST
    TC --> SVT
    
    SBT --> Chrome
    SFT --> FS
    SST --> Shell
    SVT --> VNC
    SVT --> Chrome
```

**Sources:** [app/agent/sandbox_agent.py:101-107]()

### Tool Initialization Details

```python
# From initialize_sandbox_tools()
sb_tools = [
    SandboxBrowserTool(sandbox),    # Browser automation
    SandboxFilesTool(sandbox),      # File operations
    SandboxShellTool(sandbox),      # Shell commands
    SandboxVisionTool(sandbox),     # Visual analysis
]
self.available_tools.add_tools(*sb_tools)
```

Each tool receives the `Sandbox` object, which provides:
- Access to sandbox process execution API
- File system operations within `/workspace`
- Browser control via Chrome debugging protocol
- Screenshot capture for vision analysis

For detailed information on individual sandbox tools, see [5.8](#5.8).

**Sources:** [app/agent/sandbox_agent.py:101-107]()

### Access URLs

When a sandbox is created, two URLs are generated and logged:

| Port | Purpose | Usage |
|------|---------|-------|
| 6080 | VNC Server | Visual monitoring of browser automation and GUI applications |
| 8080 | Website Preview | Direct access to web content served from within sandbox |

These URLs are stored in `sandbox_link` dictionary [app/agent/sandbox_agent.py:92-97]():

```python
self.sandbox_link[actual_sandbox_id] = {
    "vnc": vnc_url,
    "website": website_url,
}
```

**Sources:** [app/agent/sandbox_agent.py:83-99]()

## MCP Integration in Sandboxes

`SandboxManus` supports dynamic MCP tool integration, allowing the agent to access both sandbox tools and remote MCP tools simultaneously.

### MCP Connection Architecture

```mermaid
graph TB
    subgraph "SandboxManus Agent"
        MCPClients["MCPClients<br/>(Connection Manager)"]
        ConnectedServers["connected_servers: Dict<br/>(server_id → url/command)"]
        AvailableTools["available_tools: ToolCollection"]
    end
    
    subgraph "Configuration"
        MCPConfig["config.mcp_config.servers<br/>(mcp.json)"]
        ServerConfig1["Server Config<br/>(id, type, url/command)"]
        ServerConfig2["Server Config<br/>(id, type, url/command)"]
    end
    
    subgraph "MCP Transport Layer"
        SSETransport["SSE Transport<br/>(HTTP/Server-Sent Events)"]
        STDIOTransport["STDIO Transport<br/>(Process pipes)"]
    end
    
    subgraph "Remote MCP Servers"
        MCPServer1["MCP Server 1<br/>(STDIO Process)"]
        MCPServer2["MCP Server 2<br/>(HTTP/SSE Endpoint)"]
    end
    
    subgraph "Dynamic Tools"
        MCPTool1["MCPClientTool<br/>(server1_tool_a)"]
        MCPTool2["MCPClientTool<br/>(server2_tool_b)"]
    end
    
    MCPConfig --> ServerConfig1
    MCPConfig --> ServerConfig2
    
    ServerConfig1 --> MCPClients
    ServerConfig2 --> MCPClients
    
    MCPClients --> SSETransport
    MCPClients --> STDIOTransport
    
    SSETransport --> MCPServer2
    STDIOTransport --> MCPServer1
    
    MCPClients --> MCPTool1
    MCPClients --> MCPTool2
    
    MCPTool1 --> AvailableTools
    MCPTool2 --> AvailableTools
    
    MCPClients --> ConnectedServers
```

**Sources:** [app/agent/sandbox_agent.py:113-136]()

### MCP Initialization Process

The `initialize_mcp_servers()` method iterates through configured MCP servers and establishes connections:

```python
# From initialize_mcp_servers()
for server_id, server_config in config.mcp_config.servers.items():
    if server_config.type == "sse":
        if server_config.url:
            await self.connect_mcp_server(server_config.url, server_id)
    elif server_config.type == "stdio":
        if server_config.command:
            await self.connect_mcp_server(
                server_config.command,
                server_id,
                use_stdio=True,
                stdio_args=server_config.args,
            )
```

**Sources:** [app/agent/sandbox_agent.py:113-136]()

### Dynamic Tool Addition

When connecting to an MCP server, only tools from that specific server are added to avoid duplicates:

```python
# From connect_mcp_server()
new_tools = [
    tool for tool in self.mcp_clients.tools 
    if tool.server_id == server_id
]
self.available_tools.add_tools(*new_tools)
```

This pattern allows:
- Multiple MCP servers to be connected simultaneously
- Tools from different servers to coexist (namespaced by `server_id`)
- Dynamic addition/removal of MCP tools at runtime

**Sources:** [app/agent/sandbox_agent.py:137-159]()

### MCP Server Disconnection

The agent can disconnect from MCP servers dynamically:

```python
# From disconnect_mcp_server()
async def disconnect_mcp_server(self, server_id: str = "") -> None:
    await self.mcp_clients.disconnect(server_id)
    if server_id:
        self.connected_servers.pop(server_id, None)
    else:
        self.connected_servers.clear()
    
    # Rebuild available tools without disconnected server's tools
    base_tools = [
        tool for tool in self.available_tools.tools
        if not isinstance(tool, MCPClientTool)
    ]
    self.available_tools = ToolCollection(*base_tools)
    self.available_tools.add_tools(*self.mcp_clients.tools)
```

This method:
- Disconnects the specified server (or all servers if `server_id` is empty)
- Removes server from `connected_servers` tracking
- Rebuilds `available_tools` by filtering out disconnected MCP tools
- Re-adds remaining MCP tools from still-connected servers

**Sources:** [app/agent/sandbox_agent.py:160-176]()

## Browser Context Awareness

`SandboxManus` includes browser context awareness similar to the standard `Manus` agent (see [3.2](#3.2)), but adapted for sandbox-based browser operations.

### Context-Aware Think Cycle

```mermaid
sequenceDiagram
    participant Agent as "SandboxManus Agent"
    participant Think as "think()"
    participant Helper as "BrowserContextHelper"
    participant Memory as "Agent Memory"
    participant LLM as "LLM"
    
    Agent->>Think: think()
    Think->>Memory: Get recent messages (last 3)
    Memory-->>Think: recent_messages
    
    Think->>Think: Check if SandboxBrowserTool used
    
    alt Browser in use
        Think->>Helper: format_next_step_prompt()
        Helper->>Helper: Analyze browser state
        Helper-->>Think: Modified prompt with context
        Think->>Think: Replace next_step_prompt
    end
    
    Think->>LLM: Generate response with prompt
    LLM-->>Think: Tool calls + reasoning
    
    Think->>Think: Restore original next_step_prompt
    Think-->>Agent: Continue execution
```

**Sources:** [app/agent/sandbox_agent.py:198-223]()

### Browser Detection Logic

The agent detects browser usage by examining recent tool calls:

```python
# From think()
recent_messages = self.memory.messages[-3:] if self.memory.messages else []
browser_in_use = any(
    tc.function.name == SandboxBrowserTool().name
    for msg in recent_messages
    if msg.tool_calls
    for tc in msg.tool_calls
)

if browser_in_use:
    self.next_step_prompt = (
        await self.browser_context_helper.format_next_step_prompt()
    )
```

When `SandboxBrowserTool` is detected in the last 3 messages, the agent enhances its next step prompt with browser-specific context (DOM structure, visible elements, current URL, etc.).

**Sources:** [app/agent/sandbox_agent.py:204-216]()

## Resource Management and Cleanup

Proper resource cleanup is critical for sandbox-based agents to prevent resource leaks and orphaned sandboxes.

### Cleanup Sequence

```mermaid
graph TD
    Start["cleanup() called"]
    CheckBrowser["Check browser_context_helper exists"]
    CleanupBrowser["cleanup_browser()"]
    CheckInit["Check _initialized flag"]
    DisconnectMCP["disconnect_mcp_server()<br/>(all servers)"]
    DeleteSandbox["delete_sandbox(sandbox_id)"]
    ResetFlag["Set _initialized = False"]
    End["Cleanup complete"]
    
    Start --> CheckBrowser
    CheckBrowser -->|exists| CleanupBrowser
    CheckBrowser -->|not exists| CheckInit
    CleanupBrowser --> CheckInit
    CheckInit -->|true| DisconnectMCP
    CheckInit -->|false| End
    DisconnectMCP --> DeleteSandbox
    DeleteSandbox --> ResetFlag
    ResetFlag --> End
```

**Sources:** [app/agent/sandbox_agent.py:188-197]()

### Cleanup Implementation

```python
# From cleanup()
async def cleanup(self):
    """Clean up Manus agent resources."""
    if self.browser_context_helper:
        await self.browser_context_helper.cleanup_browser()
    
    # Disconnect from all MCP servers only if we were initialized
    if self._initialized:
        await self.disconnect_mcp_server()
        await self.delete_sandbox(self.sandbox.id if self.sandbox else "unknown")
        self._initialized = False
```

The cleanup process:
1. **Browser Cleanup**: Closes any browser contexts managed by `BrowserContextHelper`
2. **MCP Disconnection**: Disconnects all MCP servers and removes their tools
3. **Sandbox Deletion**: Deletes the Daytona sandbox instance
4. **State Reset**: Sets `_initialized` flag to `False`

**Sources:** [app/agent/sandbox_agent.py:188-197]()

### Sandbox Deletion

The `delete_sandbox()` method removes both the sandbox and its tracking:

```python
# From delete_sandbox()
async def delete_sandbox(self, sandbox_id: str) -> None:
    try:
        await delete_sandbox(sandbox_id)
        logger.info(f"Sandbox {sandbox_id} deleted successfully")
        if sandbox_id in self.sandbox_link:
            del self.sandbox_link[sandbox_id]
    except Exception as e:
        logger.error(f"Error deleting sandbox {sandbox_id}: {e}")
        raise e
```

This method:
- Calls the Daytona API to delete the sandbox
- Removes the sandbox entry from `sandbox_link` dictionary
- Logs success or raises exceptions on failure

**Sources:** [app/agent/sandbox_agent.py:177-186]()

## Configuration Integration

`SandboxManus` reads configuration from multiple sources within the Config singleton.

### Configuration Dependencies

| Config Section | Usage | Code Reference |
|---------------|-------|----------------|
| `config.workspace_root` | Injected into `SYSTEM_PROMPT` | [app/agent/sandbox_agent.py:27]() |
| `config.daytona.VNC_password` | Sandbox VNC authentication | [app/agent/sandbox_agent.py:74]() |
| `config.mcp_config.servers` | MCP server definitions | [app/agent/sandbox_agent.py:115]() |
| `daytona_settings` (from config) | Sandbox creation parameters | [app/daytona/sandbox.py:18]() |

**Sources:** [app/agent/sandbox_agent.py:7](), [app/agent/sandbox_agent.py:27](), [app/agent/sandbox_agent.py:74](), [app/agent/sandbox_agent.py:115]()

## Usage Example

```python
# Creating and using a SandboxManus agent
sandbox_agent = await SandboxManus.create()

try:
    # Agent now has:
    # - Active Daytona sandbox
    # - Sandbox tools (browser, files, shell, vision)
    # - Connected MCP servers (if configured)
    
    result = await sandbox_agent.execute("Analyze data.csv and create visualization")
    
finally:
    # Always cleanup to prevent resource leaks
    await sandbox_agent.cleanup()
```

The factory pattern ensures all asynchronous initialization completes before the agent begins execution, while the cleanup method guarantees proper resource disposal regardless of execution success or failure.

**Sources:** [app/agent/sandbox_agent.py:63-70](), [app/agent/sandbox_agent.py:188-197]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [app/tool/chart_visualization/README_ja.md](app/tool/chart_visualization/README_ja.md)
- [app/tool/chart_visualization/README_ko.md](app/tool/chart_visualization/README_ko.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides an overview of OpenManus development concepts and workflows for developers who want to extend, customize, or contribute to the project. It covers the development environment setup, codebase structure, extension mechanisms, and contribution guidelines.

**Scope**: This page provides a high-level overview of development concepts. For detailed instructions on specific tasks, see:
- Development environment setup: [8.1](#8.1)
- Architecture patterns and design principles: [8.2](#8.2)
- Creating custom tools: [8.3](#8.3)
- Creating custom agents: [8.4](#8.4)
- Integration patterns: [8.5](#8.5)

For general system architecture and user-facing documentation, see [System Architecture Overview](#1.2) and [Getting Started](#1.1).

---

## Development Environment Overview

OpenManus requires Python 3.12 and supports two installation methods: conda and uv (recommended for faster dependency resolution). The project uses a configuration-based architecture where behavior is controlled through `config.toml` files.

### Quick Setup Summary

| Component | Requirement | Installation |
|-----------|-------------|--------------|
| Python | 3.12 | `conda create -n open_manus python=3.12` or `uv venv --python 3.12` |
| Dependencies | See requirements.txt | `pip install -r requirements.txt` or `uv pip install -r requirements.txt` |
| Browser Tools (Optional) | Playwright | `playwright install` |
| Data Visualization (Optional) | Node.js ≥18 | See chart_visualization README |
| Configuration | config.toml | Copy from `config/config.example.toml` |

For complete setup instructions including environment variables, development tools, and optional components, see [Development Setup](#8.1).

**Sources**: [README.md:30-90](), [requirements.txt:1-43]()

---

## Codebase Structure

The OpenManus repository is organized into functional modules that separate concerns between agents, tools, configuration, and utilities.

### Directory Organization

```mermaid
graph TB
    Root["OpenManus/"]
    
    subgraph "Entry Points"
        Main["main.py<br/>Manus agent entry"]
        RunMCP["run_mcp.py<br/>MCP agent entry"]
        RunFlow["run_flow.py<br/>Multi-agent flow"]
    end
    
    subgraph "Core Application"
        App["app/"]
        AppAgent["app/agent/<br/>Agent implementations"]
        AppTool["app/tool/<br/>Tool implementations"]
        AppMCP["app/mcp/<br/>MCP client/server"]
        AppSandbox["app/sandbox/<br/>Daytona integration"]
    end
    
    subgraph "Configuration"
        ConfigDir["config/"]
        ConfigToml["config.toml<br/>Runtime config"]
        ConfigExample["config.example.toml<br/>Template"]
        MCPJson["mcp.json<br/>MCP server definitions"]
    end
    
    subgraph "Infrastructure"
        LLMDir["app/llm/<br/>LLM abstraction"]
        ConfigPy["app/config.py<br/>Config singleton"]
        Utils["app/utils/<br/>Utilities"]
    end
    
    Root --> Main
    Root --> RunMCP
    Root --> RunFlow
    Root --> App
    Root --> ConfigDir
    
    App --> AppAgent
    App --> AppTool
    App --> AppMCP
    App --> AppSandbox
    App --> LLMDir
    App --> ConfigPy
    App --> Utils
    
    ConfigDir --> ConfigToml
    ConfigDir --> ConfigExample
    ConfigDir --> MCPJson
```

### Key Module Responsibilities

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `app/agent/` | Agent implementations inheriting from BaseAgent | `base_agent.py`, `tool_call_agent.py`, `manus.py`, `browser_agent.py` |
| `app/tool/` | Tool implementations inheriting from BaseTool | `browser/`, `web_search/`, `python_execute/`, `chart_visualization/` |
| `app/mcp/` | MCP protocol client and server | `mcp_client.py`, `mcp_server.py` |
| `app/sandbox/` | Daytona sandbox integration | `sandbox_tools_base.py`, `sandbox_browser.py`, `sandbox_shell.py` |
| `app/llm/` | Multi-provider LLM abstraction | `llm.py`, `token_counter.py`, `bedrock_adapter.py` |
| `app/config.py` | Configuration singleton and Pydantic models | Config class and settings models |
| `config/` | Configuration files | `config.toml`, `config.example.toml`, `mcp.json` |

**Sources**: Repository structure analysis, [README.md:30-150]()

---

## Development Workflow

The typical development workflow for extending OpenManus involves understanding the architecture, implementing extensions, testing, and submitting contributions.

### Development Lifecycle

```mermaid
graph LR
    Setup["1. Environment Setup<br/>(uv/conda + deps)"]
    Config["2. Configuration<br/>(config.toml)"]
    Study["3. Study Architecture<br/>(inheritance hierarchy)"]
    Implement["4. Implement Extension<br/>(tool or agent)"]
    Test["5. Local Testing<br/>(pytest + manual)"]
    PreCommit["6. Pre-commit Checks<br/>(pre-commit run --all-files)"]
    PR["7. Submit PR<br/>(GitHub)"]
    
    Setup --> Config
    Config --> Study
    Study --> Implement
    Implement --> Test
    Test --> PreCommit
    PreCommit --> PR
    
    Test -.->|Issues| Implement
    PreCommit -.->|Failures| Implement
```

### Development Iteration Pattern

When developing custom tools or agents, the typical iteration pattern follows:

1. **Identify Extension Point**: Determine whether to extend `BaseTool`, `ToolCallAgent`, or integrate via MCP
2. **Implement Interface**: Create class inheriting from base and implement required methods
3. **Register Component**: Add to `ToolCollection` or agent initialization
4. **Update Configuration**: Add settings to `config.toml` if needed
5. **Test Locally**: Run entry point scripts with test prompts
6. **Validate**: Run `pytest` for unit tests and `pre-commit` for code quality

**Sources**: [README.md:151-158]()

---

## Extension Points

OpenManus provides three primary extension mechanisms for developers to add functionality without modifying core code.

### Custom Tools Extension

Tools are the primary mechanism for adding capabilities to agents. All tools inherit from `BaseTool` and implement a standard interface.

```mermaid
graph TB
    Dev["Developer Creates"]
    
    subgraph "Tool Development"
        Inherit["Extend BaseTool<br/>in app/tool/"]
        DefineParams["Define Parameters<br/>(Pydantic model)"]
        ImplExecute["Implement execute()<br/>(async method)"]
        ReturnResult["Return ToolResult<br/>(output, is_error, base64_image)"]
    end
    
    subgraph "Registration"
        AddCollection["Add to ToolCollection<br/>(initialization)"]
        UpdateAgent["Update Agent<br/>(tool availability)"]
    end
    
    subgraph "Usage"
        LLMCall["LLM generates tool call"]
        Execute["Agent executes tool"]
        Memory["Result added to memory"]
    end
    
    Dev --> Inherit
    Inherit --> DefineParams
    DefineParams --> ImplExecute
    ImplExecute --> ReturnResult
    ReturnResult --> AddCollection
    AddCollection --> UpdateAgent
    UpdateAgent --> LLMCall
    LLMCall --> Execute
    Execute --> Memory
```

**Key Classes for Tool Development**:
- `BaseTool`: Abstract base class defining tool interface
- `ToolResult`: Standard return type containing output, error status, and optional image data
- `ToolCollection`: Registry managing available tools for agents

For detailed implementation guide, see [Creating Custom Tools](#8.3).

**Sources**: Architecture diagrams, tool ecosystem analysis

### Custom Agents Extension

Agents orchestrate tools to complete complex tasks. Custom agents extend `ToolCallAgent` or `BaseAgent` with specialized prompts and tool sets.

```mermaid
graph TB
    Dev["Developer Creates"]
    
    subgraph "Agent Development"
        Choose["Choose Base Class<br/>(ToolCallAgent or BaseAgent)"]
        SystemPrompt["Define System Prompt<br/>(_init_system_prompt)"]
        SelectTools["Select Tool Set<br/>(_init_tools)"]
        ImplHooks["Implement Hooks<br/>(optional overrides)"]
    end
    
    subgraph "Registration"
        AddEntry["Add Entry Point<br/>(e.g., run_custom.py)"]
        ConfigOpt["Add Config Options<br/>(config.toml)"]
    end
    
    subgraph "Execution"
        InitAgent["Initialize Agent<br/>(with LLM + tools)"]
        ThinkAct["Think-Act Cycle<br/>(agent loop)"]
        Cleanup["Cleanup Resources<br/>(async context)"]
    end
    
    Dev --> Choose
    Choose --> SystemPrompt
    SystemPrompt --> SelectTools
    SelectTools --> ImplHooks
    ImplHooks --> AddEntry
    AddEntry --> ConfigOpt
    ConfigOpt --> InitAgent
    InitAgent --> ThinkAct
    ThinkAct --> Cleanup
```

**Key Classes for Agent Development**:
- `BaseAgent`: Abstract base with message management and lifecycle
- `ToolCallAgent`: Extends BaseAgent with tool execution framework
- `Manus`, `MCPAgent`, `DataAnalysis`: Example specialized agents
- `Config`: Provides agent-specific configuration sections

For detailed implementation guide, see [Creating Custom Agents](#8.4).

**Sources**: Architecture diagrams, agent hierarchy analysis

### Integration Patterns

Beyond tools and agents, OpenManus supports integration through MCP protocol and sandbox environments.

| Integration Type | Use Case | Implementation |
|------------------|----------|----------------|
| **MCP Client** | Consume remote tools from external MCP servers | `MCPClients` class, `mcp.json` configuration |
| **MCP Server** | Expose OpenManus tools to external systems | `MCPServer` class, FastMCP wrapper |
| **Sandbox Tools** | Execute code in isolated Daytona environments | `SandboxToolsBase`, Daytona API integration |
| **External Services** | Call APIs or spawn subprocesses | Tool implementation with `httpx`, `subprocess` |

For detailed patterns and examples, see [Integration Patterns](#8.5).

**Sources**: MCP architecture diagram, sandbox architecture diagram

---

## Architecture Patterns

OpenManus employs several architectural patterns that developers should understand when extending the system.

### Key Patterns Overview

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Singleton** | `Config` class | Single source of configuration across application |
| **Inheritance Hierarchy** | `BaseAgent` → `ToolCallAgent` → specialized agents | Polymorphic agent behavior |
| **Polymorphism** | `BaseTool` interface | Uniform tool execution |
| **Async/Await** | All agent and tool methods | Non-blocking I/O operations |
| **Context Managers** | `async with` for resources | Automatic cleanup (browser, sandbox, MCP) |
| **Dependency Injection** | LLM and tools passed to agents | Testable, configurable components |

### Configuration Singleton Pattern

```mermaid
graph LR
    subgraph "Application Startup"
        Entry["main.py or run_*.py"]
        ImportConfig["Import config module"]
        Access["Access Config.instance()"]
    end
    
    subgraph "Config Singleton"
        First["First call:<br/>Load config.toml"]
        Parse["Parse TOML"]
        Validate["Pydantic validation"]
        Cache["Cache instance"]
        Subsequent["Subsequent calls:<br/>Return cached"]
    end
    
    subgraph "Configuration Models"
        LLMSettings["LLMSettings"]
        BrowserSettings["BrowserSettings"]
        SandboxSettings["SandboxSettings"]
        MCPSettings["MCPSettings"]
    end
    
    Entry --> ImportConfig
    ImportConfig --> Access
    Access --> First
    First --> Parse
    Parse --> Validate
    Validate --> Cache
    Cache --> Subsequent
    
    Validate --> LLMSettings
    Validate --> BrowserSettings
    Validate --> SandboxSettings
    Validate --> MCPSettings
```

The `Config` class implements lazy initialization, loading configuration only when first accessed. All configuration is validated using Pydantic models at load time.

For detailed architecture patterns including agent hierarchy, tool polymorphism, and async execution, see [Architecture Patterns](#8.2).

**Sources**: Configuration diagram from system architecture

---

## Contributing Guidelines

OpenManus welcomes contributions from the community. Follow these guidelines to ensure smooth integration of your contributions.

### Contribution Process

1. **Fork and Clone**: Fork the repository and clone your fork locally
2. **Create Branch**: Create a feature branch from `main`
3. **Install Pre-commit**: Run `pip install pre-commit && pre-commit install`
4. **Make Changes**: Implement your feature or fix
5. **Test Changes**: Run `pytest` and manual testing
6. **Pre-commit Check**: Run `pre-commit run --all-files` before committing
7. **Submit PR**: Create a pull request with clear description

### Code Quality Standards

OpenManus uses pre-commit hooks to enforce code quality:

```bash
# Install pre-commit hooks (one time)
pip install pre-commit
pre-commit install

# Run checks before committing
pre-commit run --all-files
```

Pre-commit hooks typically include:
- Code formatting (black, isort)
- Linting (flake8, mypy)
- YAML/TOML validation
- Trailing whitespace removal

### Testing Requirements

When contributing code, ensure:
- **Unit Tests**: Add tests for new tools or utility functions in `tests/`
- **Integration Tests**: Test agent workflows with new tools
- **Manual Testing**: Run entry points (`main.py`, `run_mcp.py`) with test scenarios
- **Documentation**: Update relevant wiki pages or docstrings

**Sources**: [README.md:151-158]()

---

## Testing Strategy

OpenManus uses pytest for automated testing and manual testing for agent workflows.

### Test Organization

```mermaid
graph TB
    subgraph "Automated Tests"
        UnitTests["Unit Tests<br/>(tests/)"]
        ToolTests["Tool Tests<br/>(test tool execution)"]
        ConfigTests["Config Tests<br/>(test validation)"]
        UtilTests["Utility Tests<br/>(test helpers)"]
    end
    
    subgraph "Integration Tests"
        AgentTests["Agent Tests<br/>(test agent loops)"]
        MCPTests["MCP Tests<br/>(test client/server)"]
        SandboxTests["Sandbox Tests<br/>(test Daytona integration)"]
    end
    
    subgraph "Manual Tests"
        EntryTests["Entry Point Tests<br/>(main.py scenarios)"]
        FlowTests["Multi-Agent Tests<br/>(run_flow.py scenarios)"]
        MCPManual["MCP Server Tests<br/>(run_mcp.py scenarios)"]
    end
    
    Pytest["pytest command"] --> UnitTests
    Pytest --> ToolTests
    Pytest --> ConfigTests
    Pytest --> UtilTests
    
    Pytest --> AgentTests
    Pytest --> MCPTests
    Pytest --> SandboxTests
    
    Manual["Developer Testing"] --> EntryTests
    Manual --> FlowTests
    Manual --> MCPManual
```

### Running Tests

| Test Type | Command | Purpose |
|-----------|---------|---------|
| All Tests | `pytest` | Run all automated tests |
| Specific Module | `pytest tests/test_module.py` | Test single module |
| With Coverage | `pytest --cov=app` | Generate coverage report |
| Async Tests | Requires `pytest-asyncio` | Test async agent/tool methods |

**Dependencies**: The project includes `pytest~=8.3.5` and `pytest-asyncio~=0.25.3` in requirements.

**Sources**: [requirements.txt:28-29]()

---

## Development Resources

### Repository Structure Reference

Key files for developers to review:

| File | Purpose |
|------|---------|
| `app/agent/base_agent.py` | Base agent implementation and lifecycle |
| `app/agent/tool_call_agent.py` | Tool execution framework |
| `app/tool/base_tool.py` | Tool interface definition |
| `app/llm/llm.py` | LLM abstraction layer |
| `app/config.py` | Configuration system |
| `config/config.example.toml` | Configuration template and documentation |

### Community and Support

- **GitHub Issues**: Bug reports and feature requests
- **Pull Requests**: Code contributions
- **Discord**: Community discussion at https://discord.gg/DYn29wFk9z
- **Email**: Contact maintainers at mannaandpoem@gmail.com

### Related Documentation

For specific development tasks, refer to these child pages:
- **[8.1] Development Setup**: Detailed environment setup, dependencies, and development tools
- **[8.2] Architecture Patterns**: Deep dive into design patterns and architectural decisions
- **[8.3] Creating Custom Tools**: Step-by-step guide for implementing tools
- **[8.4] Creating Custom Agents**: Tutorial for building specialized agents
- **[8.5] Integration Patterns**: MCP integration, sandbox usage, and external service patterns

**Sources**: [README.md:151-165]()

---

# Page: Development Setup

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_zh.md](README_zh.md)
- [app/config.py](app/config.py)
- [app/tool/chart_visualization/README_ja.md](app/tool/chart_visualization/README_ja.md)
- [app/tool/chart_visualization/README_ko.md](app/tool/chart_visualization/README_ko.md)
- [config/config.example-daytona.toml](config/config.example-daytona.toml)
- [config/config.example-model-jiekouai.toml](config/config.example-model-jiekouai.toml)
- [config/config.example.toml](config/config.example.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide to setting up and configuring a development environment for OpenManus. It covers the necessary prerequisites, installation steps, development tools, and configuration options required for effective development and contribution to the OpenManus codebase. For information about extending OpenManus with new agents and tools, see [Extending OpenManus](#6.2).

## Prerequisites

Before setting up the OpenManus development environment, ensure you have the following prerequisites installed:

- **Python 3.12 or higher**: OpenManus requires Python 3.12+, as specified in the setup.py file
- **Git**: For version control and retrieving the codebase
- **pip**: Python package manager (typically included with Python installation)
- **Visual Studio Code** (recommended): The project includes configuration files for VS Code

Sources: [setup.py:43-43]()

## Development Environment Setup

The setup process for the OpenManus development environment follows these steps:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Configure Local Settings"]
    C --> D["Install Development Tools"]
    D --> E["Verify Installation"]
    
    subgraph "Prerequisites"
        P1["Python 3.12+"]
        P2["Git"]
        P3["pip"]
        P4["Visual Studio Code (recommended)"]
    end
```

### 1. Clone the Repository

```bash
git clone https://github.com/FoundationAgents/OpenManus.git
cd OpenManus
```

### 2. Install Dependencies

OpenManus relies on multiple Python packages for its functionality. You can install them using either pip or by using the setup.py file.

#### Option 1: Using pip and requirements.txt

```bash
pip install -r requirements.txt
```

#### Option 2: Development Install

```bash
pip install -e .
```

The primary dependencies include:

| Category | Key Packages |
|-----------------------------|--------------------------|
| Core Dependencies | pydantic, openai, tenacity, pyyaml, loguru |
| Web & API | fastapi, uvicorn, httpx |
| Browser Automation | browser-use, playwright, browsergym |
| Data Processing | numpy, datasets |
| Search | googlesearch-python, baidusearch, duckduckgo_search |
| Testing | pytest, pytest-asyncio |
| MCP Protocol | mcp |
| Cloud Services | boto3 (AWS) |

Sources: [requirements.txt:1-42](), [setup.py:17-36]()

### 3. Configure Local Settings

Create a local configuration file in the `config` directory. The configuration files use TOML format for settings.

```bash
cp config/config.example.toml config/config.toml
# Edit config.toml with your preferred editor to set API keys and other settings
```

Note: Local configuration files are not committed to the repository, as specified in the gitignore file.

Sources: [config/.gitignore:1-3]()

## Development Tools

OpenManus development is optimized for Visual Studio Code with specific extensions and settings. The repository includes configuration files to standardize the development environment and uses pre-commit hooks for code quality.

### Pre-commit Hooks

OpenManus uses pre-commit hooks to ensure code quality and consistency. Install pre-commit after setting up your environment:

```bash
pip install pre-commit black==23.1.0 isort==5.12.0 autoflake==2.0.1
pre-commit install
```

The pre-commit configuration runs:
- **black**: Code formatting
- **isort**: Import organization  
- **autoflake**: Remove unused imports and variables

```mermaid
graph TD
    subgraph "Development Tools Ecosystem"
        PreCommit["pre-commit"]
        VSCode["Visual Studio Code"]
        
        PreCommit --> A["Formatting & Linting"]
        VSCode --> B["IDE Configuration"]
        VSCode --> C["Version Control"]
        
        A --> A1["black==23.1.0"]
        A --> A2["isort==5.12.0"] 
        A --> A3["autoflake==2.0.1"]
        
        B --> B1["TOML Configuration"]
        B1 --> B1a["Even Better TOML extension"]
    end
```

### Recommended VS Code Extensions

Visual Studio Code is the recommended IDE for OpenManus development. The following extensions are recommended:

1. **tamasfe.even-better-toml**: For editing TOML configuration files with schema validation
2. **ms-python.black-formatter**: For consistent Python code formatting
3. **ms-python.isort**: For organizing imports

### VS Code Settings

The repository includes pre-configured VS Code settings that enable:

- Automatic code formatting on save using Black
- Automatic import organization using isort
- TOML schema validation for configuration files
- Consistent file formatting (trailing newlines, whitespace trimming)

```json
{
    "editor.defaultFormatter": "ms-python.black-formatter",
    "editor.codeActionsOnSave": {
        "source.organizeImports": "always"
    },
    "editor.formatOnSave": true
}
```

Sources: [.github/workflows/pre-commit.yaml:22-25]()

## Development Workflow

The OpenManus development workflow integrates automated code quality checks and CI/CD pipelines to ensure code quality and consistency.

### Development Process

```mermaid
flowchart TD
    A["Create Branch"] --> B["Make Changes"]
    B --> C["pre-commit Hooks"]
    C --> D["Local Testing"]
    D --> E["Push Changes"]
    E --> F["GitHub Actions CI"]
    F --> G["Create Pull Request"]
    G --> H["Code Review"]
    H --> I["Merge to Main"]
    
    subgraph "Local Quality Checks"
        C1["black formatter"]
        C2["isort imports"]
        C3["autoflake cleanup"]
    end
    
    subgraph "CI Pipeline"
        F1["pre-commit validation"]
        F2["Python 3.12 setup"]
        F3["Dependency install"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    
    F --> F1
    F --> F2
    F --> F3
```

### Testing

OpenManus uses pytest for testing with async support:

```bash
# Run all tests
pytest

# Run tests with async support
pytest --asyncio-mode=auto

# Run specific test files
pytest tests/test_specific.py
```

Test configuration includes:
- **pytest**: Main testing framework
- **pytest-asyncio**: Async test support for agent testing

### CI/CD Pipeline

OpenManus uses GitHub Actions for continuous integration:

#### Pre-commit Validation (`.github/workflows/pre-commit.yaml`)

- Runs on all push and pull request events
- Sets up Python 3.12 environment
- Installs pre-commit tools (black, isort, autoflake)
- Validates code quality across all files

#### Package Building (`.github/workflows/build-package.yaml`)

- Triggers on releases and manual workflow dispatch
- Builds Python wheel and source distributions
- Publishes to PyPI using stored API tokens
- Automatically versions packages from Git tags

#### Issue Management (`.github/workflows/stale.yaml`)

- Automatically manages inactive issues
- Marks issues stale after 30 days of inactivity
- Closes issues after 45 days total inactivity

Sources: [requirements.txt:28-29](), [.github/workflows/pre-commit.yaml:1-26](), [.github/workflows/build-package.yaml:1-34](), [.github/workflows/stale.yaml:1-24]()

## Project Structure

The OpenManus project follows a modular structure with clear separation of concerns and multiple entry points for different execution modes:

### Repository Structure

```mermaid
graph TD
    subgraph "OpenManus Repository Structure"
        Root["Repository Root"]
        
        Root --> SetupPy["setup.py"]
        Root --> Requirements["requirements.txt"]
        Root --> Config["config/"]
        Root --> Src["openmanus/"]
        Root --> GitHubActions[".github/workflows/"]
        Root --> VSCode[".vscode/"]
        
        subgraph "Entry Points"
            Root --> MainPy["main.py"]
            Root --> RunMCP["run_mcp.py"]
            Root --> RunFlow["run_flow.py"]
        end
        
        subgraph "Core Package Structure"
            Src --> Agents["agents/"]
            Src --> Tools["tools/"]
            Src --> Core["core/"]
            Src --> LLM["llm/"]
        end
        
        subgraph "Configuration System"
            Config --> ConfigExamples["config.example*.toml"]
            Config --> LocalConfig["config.toml (local)"]
        end
        
        subgraph "CI/CD Workflows"
            GitHubActions --> PreCommitYaml["pre-commit.yaml"]
            GitHubActions --> BuildPackageYaml["build-package.yaml"]
            GitHubActions --> StaleYaml["stale.yaml"]
        end
        
        subgraph "Development Tools"
            VSCode --> ExtensionsJson["extensions.json"]
            VSCode --> SettingsJson["settings.json"]
        end
    end
```

### Entry Point Configuration

The `setup.py` defines console script entry points:

| Entry Point | Command | Target Function |
|-------------|---------|-----------------|
| `openmanus` | Console script | `main:main` |

This allows installation and execution via:
```bash
pip install -e .
openmanus  # Runs main.py:main()
```

Sources: [setup.py:44-48]()

## Configuration System

The OpenManus configuration system uses TOML files to manage settings for different components:

```mermaid
graph TD
    subgraph "Configuration System"
        CF["config/"]
        CF --> CE["config.example.toml"]
        CF --> CM1["config.example-model-anthropic.toml"]
        CF --> CM2["config.example-model-ollama.toml"]
        CF --> CM3["config.example-model-google.toml"]
        CF --> CM4["config.example-model-azure.toml"]
        CF --> LC["Local config.toml"]
        
        LC --> LLMConfig["LLM Settings"]
        LC --> ToolConfig["Tool Settings"]
        LC --> BrowserConfig["Browser Settings"]
        LC --> DevConfig["Development Settings"]
    end
    
    LC -. "Not committed" .-> Git[(Git Repository)]
```

Local configuration files (`config.toml`) are excluded from the Git repository to prevent accidental commitment of API keys and other sensitive information.

Sources: [config/.gitignore:1-3]()

## Package Requirements

OpenManus has multiple dependencies categorized by their purpose. The full list is available in requirements.txt, but the key dependencies include:

### Core Framework Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pydantic` | ~=2.10.6 | Data validation and settings management |
| `openai` | ~=1.66.3 | OpenAI API client for LLM integration |
| `tenacity` | ~=9.0.0 | Retry logic for API calls |
| `loguru` | ~=0.7.3 | Advanced logging system |
| `pyyaml` | ~=6.0.2 | YAML configuration parsing |

### Web Automation Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `browser-use` | ~=0.1.40 | High-level browser automation |
| `playwright` | ~=1.51.0 | Browser control and page interaction |
| `browsergym` | ~=0.13.3 | Browser environment for agents |
| `html2text` | ~=2024.2.26 | HTML to text conversion |

### Search Engine Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `googlesearch-python` | ~=1.3.0 | Google search API |
| `baidusearch` | ~=1.0.3 | Baidu search integration |
| `duckduckgo_search` | ~=7.5.3 | DuckDuckGo search API |

### API and Service Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `fastapi` | ~=0.115.11 | API server framework |
| `uvicorn` | ~=0.34.0 | ASGI server for FastAPI |
| `httpx` | >=0.27.0 | HTTP client library |
| `mcp` | ~=1.5.0 | Model Context Protocol |
| `boto3` | ~=1.37.18 | AWS SDK for cloud services |

### Development and Testing Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pytest` | ~=8.3.5 | Testing framework |
| `pytest-asyncio` | ~=0.25.3 | Async testing support |
| `docker` | ~=7.1.0 | Container management |

Sources: [requirements.txt:1-42](), [setup.py:17-36]()

## Python Version Requirements

OpenManus requires Python 3.12 or higher, as specified in the setup.py file:

```python
python_requires=">=3.12"
```

This requirement ensures compatibility with modern Python features used throughout the codebase.

Sources: [setup.py:43-43]()

## Development Best Practices

When developing for OpenManus, follow these established practices to maintain code quality and consistency:

### Code Quality Standards

1. **Pre-commit Hooks**: Always run pre-commit hooks before committing:
   - `black==23.1.0` for code formatting
   - `isort==5.12.0` for import organization
   - `autoflake==2.0.1` for unused code removal

2. **Testing Requirements**: Write tests using pytest framework:
   - Use `pytest-asyncio` for testing async agent functionality
   - Follow existing test patterns in the codebase
   - Ensure tests pass in Python 3.12+ environment

3. **Pull Request Process**: Follow the established PR template:
   - Describe features and bug fixes clearly
   - Include impact analysis for reviewers
   - Provide test results or screenshots
   - Link to related issues for bug fixes

### CI/CD Integration

4. **GitHub Actions Compliance**: Ensure your changes pass all CI checks:
   - Pre-commit validation runs on all pushes and PRs
   - Python 3.12 compatibility is required
   - Package building workflow must succeed for releases

5. **Configuration Management**: Use the existing TOML-based configuration system:
   - Add new settings to appropriate config sections
   - Provide example configurations for new features
   - Respect the `.gitignore` patterns for local configs

6. **LLM Provider Compatibility**: Maintain support across providers:
   - Test changes with multiple LLM providers when applicable
   - Follow the abstraction patterns in the `llm/` module
   - Update provider-specific configuration examples

### Package Management

7. **Dependency Management**: 
   - Add new dependencies to both `requirements.txt` and `setup.py`
   - Use version constraints (`~=`) to prevent breaking changes
   - Categorize dependencies appropriately (core, tools, testing)

8. **Entry Points**: When adding new entry points, update `setup.py`:
   - Follow the pattern `command_name=module:function`
   - Ensure console scripts work after `pip install -e .`

Sources: [.github/workflows/pre-commit.yaml:22-25](), [.github/PULL_REQUEST_TEMPLATE.md:1-18](), [setup.py:44-48]()

## Conclusion

This document provided a comprehensive guide to setting up and working with the OpenManus development environment. By following these guidelines, you'll be able to efficiently contribute to the OpenManus project while maintaining consistency with the existing codebase and practices.

For information about extending OpenManus with new agents and tools, see [Extending OpenManus](#6.2).

---

# Page: Architecture Patterns

# Architecture Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/base.py](app/agent/base.py)
- [app/agent/browser.py](app/agent/browser.py)
- [app/agent/manus.py](app/agent/manus.py)
- [app/agent/toolcall.py](app/agent/toolcall.py)
- [app/bedrock.py](app/bedrock.py)
- [app/config.py](app/config.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/base.py](app/tool/base.py)
- [app/tool/terminate.py](app/tool/terminate.py)
- [config/config.example-daytona.toml](config/config.example-daytona.toml)
- [config/config.example-model-jiekouai.toml](config/config.example-model-jiekouai.toml)
- [config/config.example.toml](config/config.example.toml)

</details>



This document explains the key design patterns used throughout OpenManus. Understanding these patterns is essential for extending the framework and maintaining consistency in new implementations.

Related pages:
- [System Architecture Overview](#1.2) - High-level component interactions
- [Agent Architecture](#3) - Agent system details
- [Tool Ecosystem](#5) - Tool implementation patterns
- [Creating Custom Agents](#8.4) - Practical application of these patterns

## Singleton Pattern

The singleton pattern ensures that only one instance of a class exists throughout the application lifecycle. OpenManus uses this pattern for configuration and LLM client management.

### Config Singleton

The `Config` class implements thread-safe lazy initialization using double-checked locking.

**Thread-Safe Singleton Implementation:**

```mermaid
sequenceDiagram
    participant T1 as "Thread 1"
    participant T2 as "Thread 2"
    participant Config as "Config Class"
    participant Lock as "_lock (threading.Lock)"
    
    T1->>Config: Config()
    Config->>Config: Check _instance == None
    Config->>Lock: Acquire lock
    Config->>Config: Check _instance == None again
    Config->>Config: Create instance
    Config->>Config: _load_initial_config()
    Config->>Config: Set _initialized = True
    Lock->>Config: Release lock
    Config-->>T1: Return instance
    
    T2->>Config: Config()
    Config->>Config: Check _instance != None
    Config-->>T2: Return existing instance
```

**Key Implementation Details:**

```python
# app/config.py
class Config:
    _instance = None
    _lock = threading.Lock()
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:  # Double-check
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            with self._lock:
                if not self._initialized:  # Double-check
                    self._config = None
                    self._load_initial_config()
                    self._initialized = True
```

The singleton pattern for configuration provides:
- Single source of truth for application settings
- Thread-safe initialization in async/concurrent contexts
- Lazy loading (configuration loaded only when first accessed)
- Immutable configuration after initialization

Sources: [app/config.py:197-216]()

### LLM Instance Cache

The `LLM` class maintains a dictionary of instances keyed by `config_name`, enabling multiple configurations while avoiding duplicate instances.

**LLM Singleton Per Configuration:**

```mermaid
graph TB
    subgraph "Agents"
        ManusAgent["Manus Agent"]
        BrowserAgent["BrowserAgent"]
        DataAgent["DataAnalysis Agent"]
    end
    
    subgraph "LLM._instances Cache"
        DefaultLLM["LLM('default')"]
        VisionLLM["LLM('vision')"]
    end
    
    ManusAgent -->|"LLM(config_name='default')"| DefaultLLM
    BrowserAgent -->|"LLM(config_name='default')"| DefaultLLM
    DataAgent -->|"LLM(config_name='vision')"| VisionLLM
    
    DefaultLLM -->|"Cumulative token tracking"| TokenCount["total_input_tokens<br/>total_completion_tokens"]
```

**Implementation:**

```python
# app/llm.py
class LLM:
    _instances: Dict[str, "LLM"] = {}

    def __new__(cls, config_name: str = "default", llm_config: Optional[LLMSettings] = None):
        if config_name not in cls._instances:
            instance = super().__new__(cls)
            instance.__init__(config_name, llm_config)
            cls._instances[config_name] = instance
        return cls._instances[config_name]
```

Benefits of this pattern:
- Multiple agents using the same configuration share one LLM client
- Cumulative token tracking across all agents using that configuration
- Reduced API client overhead (connection pooling, rate limiting)
- Different configurations (e.g., `default` vs `vision`) can coexist

Sources: [app/llm.py:174-184]()

## Agent Hierarchy Pattern

OpenManus uses a three-tier inheritance hierarchy that progressively adds functionality. Each tier adds specific capabilities while maintaining the contract of parent classes.

### Inheritance Structure

**Agent Class Hierarchy:**

```mermaid
graph TB
    BaseAgent["BaseAgent<br/>(app/agent/base.py)"]
    ReActAgent["ReActAgent<br/>(app/agent/react.py)"]
    ToolCallAgent["ToolCallAgent<br/>(app/agent/toolcall.py)"]
    
    Manus["Manus<br/>(app/agent/manus.py)"]
    BrowserAgent["BrowserAgent<br/>(app/agent/browser.py)"]
    MCPAgent["MCPAgent<br/>(app/agent/mcp.py)"]
    DataAnalysis["DataAnalysis<br/>(app/agent/data_analysis.py)"]
    SandboxManus["SandboxManus<br/>(app/agent/sandbox.py)"]
    
    BaseAgent -->|"extends"| ReActAgent
    ReActAgent -->|"extends"| ToolCallAgent
    ToolCallAgent -->|"extends"| Manus
    ToolCallAgent -->|"extends"| BrowserAgent
    ToolCallAgent -->|"extends"| MCPAgent
    ToolCallAgent -->|"extends"| DataAnalysis
    ToolCallAgent -->|"extends"| SandboxManus
```

### Tier 1: BaseAgent

**Responsibilities:**
- State machine management (`AgentState`: IDLE/RUNNING/FINISHED/ERROR)
- Memory management (`Memory` instance with message history)
- Execution loop (implements `run()` method)
- Abstract `step()` method for subclass implementation

**Key Attributes and Methods:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `state` | `AgentState` | Current execution state |
| `memory` | `Memory` | Conversation history |
| `llm` | `LLM` | Language model client |
| `max_steps` | `int` | Maximum execution steps |
| `run(request)` | async method | Main execution loop |
| `step()` | abstract method | Single execution step |
| `state_context()` | context manager | Safe state transitions |

**State Machine:**

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> RUNNING: run() called
    RUNNING --> FINISHED: Terminate tool or max_steps
    RUNNING --> ERROR: Exception during execution
    FINISHED --> IDLE: Reset after completion
    ERROR --> IDLE: Manual reset
    IDLE --> RUNNING: Subsequent run() call
```

Sources: [app/agent/base.py:13-197](), [app/schema.py:32-38]()

### Tier 2: ReActAgent

**Responsibilities:**
- Defines think-act cycle interface
- Leaves implementation abstract for flexibility

**Abstract Methods:**
- `think()`: Analyze current state and decide next actions
- `act()`: Execute the decided actions

This tier provides the conceptual framework without implementation, allowing subclasses to implement the cycle in different ways (tool calling, direct LLM response, etc.).

Sources: [app/agent/react.py]()

### Tier 3: ToolCallAgent

**Responsibilities:**
- Implements think-act cycle using LLM tool calling
- Manages tool collection and execution
- Handles tool results and memory updates

**Key Implementation:**

```python
# app/agent/toolcall.py
class ToolCallAgent(ReActAgent):
    available_tools: ToolCollection = ToolCollection(CreateChatCompletion(), Terminate())
    tool_choices: TOOL_CHOICE_TYPE = ToolChoice.AUTO
    special_tool_names: List[str] = Field(default_factory=lambda: [Terminate().name])
    
    async def think(self) -> bool:
        # Query LLM with available tools
        response = await self.llm.ask_tool(
            messages=self.messages,
            system_msgs=[Message.system_message(self.system_prompt)],
            tools=self.available_tools.to_params(),
            tool_choice=self.tool_choices,
        )
        # Store tool calls and return whether to proceed to act()
        self.tool_calls = response.tool_calls if response else []
        return bool(self.tool_calls)
    
    async def act(self) -> str:
        # Execute each tool call sequentially
        results = []
        for command in self.tool_calls:
            result = await self.execute_tool(command)
            self.memory.add_message(Message.tool_message(
                content=result,
                tool_call_id=command.id,
                name=command.function.name
            ))
            results.append(result)
        return "\n\n".join(results)
```

Sources: [app/agent/toolcall.py:18-251]()

### Tier 4: Specialized Agents

Specialized agents extend `ToolCallAgent` with domain-specific tools and context.

**Specialization Patterns:**

| Agent | Tool Strategy | Context Enhancement |
|-------|--------------|---------------------|
| `Manus` | General: Python, Browser, Editor, MCP | MCP server initialization, browser context |
| `BrowserAgent` | Web-focused: BrowserUseTool | Browser state injection in prompts |
| `MCPAgent` | MCP tools only | Dynamic tool refresh every N steps |
| `DataAnalysis` | Data: Python, VisualizationPrepare, DataVisualization | Planning prompts for data workflows |
| `SandboxManus` | Sandbox: SandboxBrowser, SandboxFiles, SandboxShell | Daytona sandbox lifecycle |

**Example: BrowserAgent Override:**

```python
# app/agent/browser.py
class BrowserAgent(ToolCallAgent):
    browser_context_helper: Optional[BrowserContextHelper] = None
    
    async def think(self) -> bool:
        # Inject current browser state into next_step_prompt
        self.next_step_prompt = await self.browser_context_helper.format_next_step_prompt()
        return await super().think()
```

Sources: [app/agent/manus.py:18-166](), [app/agent/browser.py:87-130]()

## Tool Polymorphism Pattern

Tools in OpenManus implement a polymorphic interface through the `BaseTool` abstract base class, enabling dynamic tool execution via the `ToolCollection` registry.

### BaseTool Abstract Interface

**Tool Interface Definition:**

```mermaid
graph TB
    BaseTool["BaseTool (abstract)<br/>(app/tool/base.py)"]
    
    subgraph "Core Attributes"
        name["name: str"]
        description["description: str"]
        parameters["parameters: dict"]
    end
    
    subgraph "Abstract Methods"
        execute["execute(**kwargs) → Any"]
    end
    
    subgraph "Concrete Methods"
        to_param["to_param() → dict"]
        success_response["success_response(data) → ToolResult"]
        fail_response["fail_response(msg) → ToolResult"]
    end
    
    BaseTool --> name
    BaseTool --> description
    BaseTool --> parameters
    BaseTool --> execute
    BaseTool --> to_param
    BaseTool --> success_response
    BaseTool --> fail_response
```

**Tool Result Structure:**

```python
# app/tool/base.py
class ToolResult(BaseModel):
    output: Any = Field(default=None)
    error: Optional[str] = Field(default=None)
    base64_image: Optional[str] = Field(default=None)
    system: Optional[str] = Field(default=None)
```

Sources: [app/tool/base.py:78-137, 38-76]()

### Tool Hierarchy

**Tool Inheritance Tree:**

```mermaid
graph TB
    BaseTool["BaseTool"]
    
    PythonExecute["PythonExecute"]
    NormalPythonExecute["NormalPythonExecute"]
    SandboxPython["SandboxPython"]
    
    BrowserUseTool["BrowserUseTool"]
    SandboxBrowserTool["SandboxBrowserTool"]
    
    SandboxToolsBase["SandboxToolsBase"]
    SandboxFiles["SandboxFiles"]
    SandboxShell["SandboxShell"]
    SandboxVision["SandboxVision"]
    
    WebSearch["WebSearch"]
    MCPClientTool["MCPClientTool"]
    StrReplaceEditor["StrReplaceEditor"]
    Terminate["Terminate"]
    
    BaseTool -->|"extends"| PythonExecute
    PythonExecute -->|"extends"| NormalPythonExecute
    PythonExecute -->|"extends"| SandboxPython
    
    BaseTool -->|"extends"| BrowserUseTool
    BrowserUseTool -->|"extends"| SandboxBrowserTool
    
    BaseTool -->|"extends"| SandboxToolsBase
    SandboxToolsBase -->|"extends"| SandboxFiles
    SandboxToolsBase -->|"extends"| SandboxShell
    SandboxToolsBase -->|"extends"| SandboxVision
    
    BaseTool -->|"extends"| WebSearch
    BaseTool -->|"extends"| MCPClientTool
    BaseTool -->|"extends"| StrReplaceEditor
    BaseTool -->|"extends"| Terminate
```

Sources: [app/tool/base.py:78-137](), [app/tool/python_execute.py](), [app/tool/browser_use_tool.py](), [app/tool/sandbox/sb_base.py](), [app/tool/web_search.py](), [app/tool/mcp.py](), [app/tool/str_replace_editor.py](), [app/tool/terminate.py]()

### ToolCollection Registry

The `ToolCollection` class manages tool instances and provides dynamic dispatch.

**ToolCollection Architecture:**

```mermaid
graph TB
    ToolCollection["ToolCollection<br/>(app/tool/__init__.py)"]
    
    subgraph "Internal Storage"
        tools["tools: List[BaseTool]"]
        tool_map["tool_map: Dict[str, BaseTool]"]
    end
    
    subgraph "Operations"
        add_tools["add_tools(*tools)"]
        get_tool["get_tool(name) → BaseTool"]
        execute["execute(name, tool_input) → ToolResult"]
        to_params["to_params() → List[dict]"]
    end
    
    ToolCollection --> tools
    ToolCollection --> tool_map
    ToolCollection --> add_tools
    ToolCollection --> get_tool
    ToolCollection --> execute
    ToolCollection --> to_params
    
    ToolCallAgent["ToolCallAgent<br/>(app/agent/toolcall.py)"]
    
    ToolCallAgent -->|"available_tools"| ToolCollection
    ToolCallAgent -->|"execute_tool()"| execute
```

**Dynamic Tool Execution Flow:**

```python
# app/agent/toolcall.py
async def execute_tool(self, command: ToolCall) -> str:
    name = command.function.name
    args = json.loads(command.function.arguments)
    
    # Dynamic dispatch via ToolCollection
    result = await self.available_tools.execute(name=name, tool_input=args)
    
    # Handle special tools (e.g., Terminate)
    await self._handle_special_tool(name=name, result=result)
    
    return f"Observed output of cmd `{name}` executed:\n{str(result)}"
```

Sources: [app/tool/__init__.py](), [app/agent/toolcall.py:166-208]()

### Tool Parameter Schema

Tools define their parameters using JSON Schema for LLM function calling:

**Example Tool Definition:**

```python
# app/tool/terminate.py
class Terminate(BaseTool):
    name: str = "terminate"
    description: str = "Terminate the interaction when the request is met..."
    parameters: dict = {
        "type": "object",
        "properties": {
            "status": {
                "type": "string",
                "description": "The finish status of the interaction.",
                "enum": ["success", "failure"],
            }
        },
        "required": ["status"],
    }
    
    async def execute(self, status: str) -> str:
        return f"The interaction has been completed with status: {status}"
```

The `to_param()` method converts this into OpenAI function calling format:

```json
{
  "type": "function",
  "function": {
    "name": "terminate",
    "description": "Terminate the interaction when...",
    "parameters": { /* JSON Schema */ }
  }
}
```

Sources: [app/tool/terminate.py:1-26](), [app/tool/base.py:124-137]()

## Async Execution Patterns

OpenManus extensively uses async/await patterns for non-blocking I/O operations. Understanding these patterns is crucial for implementing custom agents and tools.

### Async Context Managers

**State Management with Context Managers:**

The `state_context()` method in `BaseAgent` uses async context managers for safe state transitions:

```python
# app/agent/base.py
@asynccontextmanager
async def state_context(self, new_state: AgentState):
    previous_state = self.state
    self.state = new_state
    try:
        yield
    except Exception as e:
        self.state = AgentState.ERROR
        raise e
    finally:
        self.state = previous_state
```

**Usage Pattern:**

```python
async with self.state_context(AgentState.RUNNING):
    while self.current_step < self.max_steps:
        await self.step()
```

This ensures:
- Automatic state restoration on completion
- ERROR state transition on exceptions
- No state leakage between operations

Sources: [app/agent/base.py:58-83]()

### Async Factory Pattern

Agents requiring async initialization use the factory pattern to separate construction from setup.

**Factory Method Implementation:**

```mermaid
sequenceDiagram
    participant Client
    participant Factory as "Manus.create()"
    participant Constructor as "__init__()"
    participant Async as "initialize_mcp_servers()"
    participant MCPClients
    
    Client->>Factory: await Manus.create(**kwargs)
    Factory->>Constructor: cls(**kwargs)
    Constructor-->>Factory: instance (uninitialized)
    Factory->>Async: await initialize_mcp_servers()
    Async->>MCPClients: await connect_sse(url)
    Async->>MCPClients: await connect_stdio(cmd)
    MCPClients-->>Async: connections established
    Async-->>Factory: initialization complete
    Factory->>Factory: Set _initialized = True
    Factory-->>Client: fully initialized instance
```

**Code Example:**

```python
# app/agent/manus.py
@classmethod
async def create(cls, **kwargs) -> "Manus":
    """Factory method to create and properly initialize a Manus instance."""
    instance = cls(**kwargs)
    await instance.initialize_mcp_servers()  # Async initialization
    instance._initialized = True
    return instance

async def initialize_mcp_servers(self) -> None:
    """Initialize connections to configured MCP servers."""
    for server_id, server_config in config.mcp_config.servers.items():
        if server_config.type == "sse":
            await self.connect_mcp_server(server_config.url, server_id)
        elif server_config.type == "stdio":
            await self.connect_mcp_server(
                server_config.command, 
                server_id, 
                use_stdio=True,
                stdio_args=server_config.args
            )
```

Sources: [app/agent/manus.py:59-90]()

### Async Cleanup Pattern

Resources that require cleanup implement async `cleanup()` methods called via `finally` blocks or context managers.

**Resource Cleanup Flow:**

```python
# app/agent/toolcall.py
async def cleanup(self):
    """Clean up resources used by the agent's tools."""
    logger.info(f"Cleaning up resources for agent '{self.name}'...")
    for tool_name, tool_instance in self.available_tools.tool_map.items():
        if hasattr(tool_instance, "cleanup") and asyncio.iscoroutinefunction(
            tool_instance.cleanup
        ):
            try:
                await tool_instance.cleanup()
            except Exception as e:
                logger.error(f"Error cleaning up tool '{tool_name}': {e}")

async def run(self, request: Optional[str] = None) -> str:
    """Run the agent with cleanup when done."""
    try:
        return await super().run(request)
    finally:
        await self.cleanup()
```

Sources: [app/agent/toolcall.py:229-250]()

### Concurrent Execution Patterns

Multiple async operations can be executed concurrently using `asyncio.gather()` or `asyncio.create_task()`.

**Example: Parallel Tool Execution (not currently used but possible):**

```python
# Hypothetical concurrent tool execution
async def act_concurrent(self) -> str:
    tasks = [
        self.execute_tool(command)
        for command in self.tool_calls
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return "\n\n".join(str(r) for r in results)
```

Currently, OpenManus executes tools sequentially to maintain order and allow tools to depend on previous results.

Sources: [app/agent/toolcall.py:131-164]()

## Additional Core Patterns

### Template Method Pattern

`BaseAgent.run()` implements the template method pattern, defining the execution skeleton while delegating specific steps to subclasses.

**Execution Template Structure:**

```mermaid
sequenceDiagram
    participant Client
    participant BaseAgent.run
    participant Subclass.step
    participant Memory
    
    Client->>BaseAgent.run: run(request)
    BaseAgent.run->>BaseAgent.run: Validate state == IDLE
    BaseAgent.run->>Memory: add_message(user_message)
    BaseAgent.run->>BaseAgent.run: state_context(RUNNING)
    
    loop current_step < max_steps
        BaseAgent.run->>Subclass.step: step()
        Subclass.step-->>BaseAgent.run: step_result
        BaseAgent.run->>BaseAgent.run: is_stuck()?
        alt Stuck detected
            BaseAgent.run->>BaseAgent.run: handle_stuck_state()
        end
        BaseAgent.run->>BaseAgent.run: current_step++
    end
    
    BaseAgent.run->>BaseAgent.run: Cleanup and state transition
    BaseAgent.run-->>Client: results
```

The template method ensures:
- Consistent execution flow across all agents
- Stuck detection and recovery
- Memory management
- State transition safety

Sources: [app/agent/base.py:116-154]()

### Strategy Pattern

Different agents use different tool collections, implementing the strategy pattern for capability selection.

**Tool Strategy by Agent Type:**

| Agent Class | Tool Strategy | Tools Included |
|------------|---------------|----------------|
| `Manus` | General purpose | `PythonExecute`, `BrowserUseTool`, `StrReplaceEditor`, `AskHuman`, `Terminate`, MCP tools |
| `BrowserAgent` | Web automation | `BrowserUseTool`, `Terminate` |
| `MCPAgent` | MCP integration | Dynamic MCP tools, `Terminate` |
| `DataAnalysis` | Data processing | `PythonExecute`, `VisualizationPrepare`, `DataVisualization`, `Terminate` |
| `SandboxManus` | Sandbox execution | `SandboxBrowser`, `SandboxFiles`, `SandboxShell`, `SandboxVision`, MCP tools |

The strategy pattern allows:
- Runtime tool selection based on agent type
- Easy addition of new tool combinations
- Decoupling of agents from specific tool implementations

Sources: [app/agent/manus.py:34-42](), [app/agent/browser.py:105-107]()

### Adapter Pattern

The `LLM` class adapts multiple LLM provider APIs to a unified interface.

**Multi-Provider Adapter:**

```mermaid
graph TB
    UnifiedInterface["LLM Unified Interface<br/>(app/llm.py)"]
    
    subgraph "Provider Selection"
        Init["__init__(config_name, llm_config)"]
        CheckType["Check api_type"]
    end
    
    subgraph "Adapters"
        OpenAI["AsyncOpenAI<br/>(openai library)"]
        Azure["AsyncAzureOpenAI<br/>(openai library)"]
        Bedrock["BedrockClient<br/>(app/bedrock.py)"]
        Ollama["AsyncOpenAI<br/>(custom base_url)"]
    end
    
    subgraph "Unified Methods"
        ask["ask(messages)"]
        ask_tool["ask_tool(messages, tools)"]
        ask_with_images["ask_with_images(messages, images)"]
    end
    
    UnifiedInterface --> Init
    Init --> CheckType
    
    CheckType -->|"api_type='openai'"| OpenAI
    CheckType -->|"api_type='azure'"| Azure
    CheckType -->|"api_type='aws'"| Bedrock
    CheckType -->|"api_type='ollama'"| Ollama
    
    UnifiedInterface --> ask
    UnifiedInterface --> ask_tool
    UnifiedInterface --> ask_with_images
    
    OpenAI -.-> ask
    Azure -.-> ask
    Bedrock -.-> ask
    Ollama -.-> ask
```

**Provider-Specific Initialization:**

```python
# app/llm.py
def __init__(self, config_name: str = "default", llm_config: Optional[LLMSettings] = None):
    llm_config = llm_config or config.llm
    llm_config = llm_config.get(config_name, llm_config["default"])
    
    self.api_type = llm_config.api_type
    
    if self.api_type == "azure":
        self.client = AsyncAzureOpenAI(
            base_url=self.base_url,
            api_key=self.api_key,
            api_version=self.api_version,
        )
    elif self.api_type == "aws":
        self.client = BedrockClient()
    else:
        self.client = AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)
```

The adapter translates provider-specific responses to a common format, enabling:
- Seamless provider switching via configuration
- Unified error handling across providers
- Consistent token counting across providers

Sources: [app/llm.py:186-228](), [app/bedrock.py:37-335]()

### Observer Pattern (Memory)

The `Memory` class implements an observable store where agents publish message events.

**Memory as Observable Store:**

```python
# app/schema.py
class Memory(BaseModel):
    messages: List[Message] = Field(default_factory=list)
    max_messages: int = Field(default=100)
    
    def add_message(self, message: Message) -> None:
        """Add a message to memory"""
        self.messages.append(message)
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
```

**Message Publication Pattern:**

```python
# Agents publish messages as events occur
self.memory.add_message(Message.user_message(request))
self.memory.add_message(Message.assistant_message(content))
self.memory.add_message(Message.tool_message(result, tool_call_id, name))
```

The observer pattern provides:
- Chronological event history
- Automatic pruning of old messages
- Shared state across agent components

Sources: [app/schema.py:159-188]()

## Pattern Application Guidelines

When extending OpenManus, follow these pattern application guidelines:

### For Custom Agents

1. **Extend `ToolCallAgent`** for tool-based agents
2. **Override `think()`** to inject domain-specific context
3. **Configure `available_tools`** with appropriate tool collection
4. **Use factory pattern** if async initialization is required
5. **Implement `cleanup()`** for resource management

### For Custom Tools

1. **Extend `BaseTool`** abstract base class
2. **Define JSON Schema** in `parameters` attribute
3. **Implement `execute()`** with async/await
4. **Return `ToolResult`** using `success_response()` or `fail_response()`
5. **Implement `cleanup()`** if resources need disposal

### For Configuration

1. **Use `Config` singleton** for global settings
2. **Define Pydantic models** for validation
3. **Load from TOML** in `config.toml`
4. **Provide defaults** in code for optional settings

### For Async Operations

1. **Use `async def`** for I/O-bound operations
2. **Implement factory methods** for async initialization
3. **Use context managers** for resource safety
4. **Call `cleanup()`** in `finally` blocks

Sources: [app/agent/toolcall.py:18-31](), [app/tool/base.py:78-137](), [app/config.py:197-373]()

## Module Dependency Graph

The following diagram shows the dependency relationships between major modules in the codebase.

### Internal Module Dependencies

```mermaid
graph TB
    main["main.py"]
    run_mcp["run_mcp.py"]
    run_flow["run_flow.py"]
    
    config["app/config.py"]
    schema["app/schema.py"]
    llm["app/llm.py"]
    
    base_agent["app/agent/base.py"]
    react_agent["app/agent/react.py"]
    toolcall_agent["app/agent/toolcall.py"]
    manus["app/agent/manus.py"]
    browser_agent["app/agent/browser.py"]
    mcp_agent["app/agent/mcp.py"]
    
    base_tool["app/tool/base.py"]
    tool_init["app/tool/__init__.py"]
    browser_tool["app/tool/browser_use_tool.py"]
    python_tool["app/tool/python_execute.py"]
    mcp_tool["app/tool/mcp.py"]
    
    bedrock["app/bedrock.py"]
    sandbox_client["app/sandbox/client.py"]
    
    main --> config
    main --> manus
    run_mcp --> config
    run_mcp --> mcp_agent
    run_flow --> config
    run_flow --> manus
    
    manus --> toolcall_agent
    manus --> tool_init
    manus --> mcp_tool
    browser_agent --> toolcall_agent
    browser_agent --> browser_tool
    mcp_agent --> toolcall_agent
    mcp_agent --> mcp_tool
    
    toolcall_agent --> react_agent
    toolcall_agent --> tool_init
    react_agent --> base_agent
    
    base_agent --> schema
    base_agent --> llm
    base_agent --> sandbox_client
    
    llm --> config
    llm --> schema
    llm --> bedrock
    
    tool_init --> base_tool
    browser_tool --> base_tool
    python_tool --> base_tool
    mcp_tool --> base_tool
    mcp_tool --> tool_init
```

**Key Dependency Principles:**

1. **Downward Dependencies**: Lower layers never depend on upper layers (e.g., tools don't import agents)
2. **Shared Schemas**: `app/schema.py` provides common data structures used across layers
3. **Configuration Singleton**: `app/config.py` is imported by multiple modules but has no dependencies within `app/`
4. **Abstract Bases**: `base_agent.py` and `base_tool.py` define interfaces without depending on implementations
5. **Tool Independence**: Individual tools in `app/tool/` are independent of each other except through `ToolCollection`

Sources: [main.py](), [run_mcp.py](), [run_flow.py](), [app/config.py](), [app/schema.py:1-188](), [app/llm.py:1-767](), [app/agent/base.py:1-197](), [app/agent/toolcall.py:1-251](), [app/agent/manus.py:1-166](), [app/tool/base.py:1-182]()

## Data Flow Architecture

Understanding how data flows through the system is crucial for extending and debugging OpenManus.

### Message Flow in Agent Execution

```mermaid
sequenceDiagram
    participant User
    participant Agent as "BaseAgent.run()"
    participant Think as "ToolCallAgent.think()"
    participant LLM as "LLM.ask_tool()"
    participant Act as "ToolCallAgent.act()"
    participant Tool as "BaseTool.execute()"
    participant Memory as "Memory"
    
    User->>Agent: run(request)
    Agent->>Memory: add_message(user_message)
    
    loop Each step
        Agent->>Think: step() → think()
        Think->>Memory: Get messages
        Think->>LLM: ask_tool(messages, tools)
        LLM-->>Think: tool_calls
        Think->>Memory: add_message(assistant_message)
        
        Think->>Act: act()
        
        loop Each tool_call
            Act->>Tool: execute(tool_input)
            Tool-->>Act: ToolResult
            Act->>Memory: add_message(tool_message)
        end
        
        Act-->>Agent: combined_results
    end
    
    Agent-->>User: final_result
```

**Key Data Structures in Flow:**

1. **`Message`**: Represents a single message in conversation
   - Roles: `system`, `user`, `assistant`, `tool`
   - Contains: `content`, `tool_calls`, `tool_call_id`, `base64_image`

2. **`ToolCall`**: Represents an LLM's decision to use a tool
   - Contains: `id`, `function.name`, `function.arguments`

3. **`ToolResult`**: Represents the output of tool execution
   - Contains: `output`, `error`, `base64_image`, `system`

4. **`Memory`**: Stores chronological list of `Message` objects
   - Implements: `add_message()`, `get_recent_messages()`, message pruning

Sources: [app/schema.py:54-157](), [app/agent/base.py:116-154](), [app/agent/toolcall.py:39-164](), [app/tool/base.py:38-76]()

## Error Handling and Resilience Patterns

### Retry Mechanism with Exponential Backoff

The LLM layer implements retry logic using the `tenacity` library for resilience against transient failures.

**Retry Configuration:**

```python
# app/llm.py
@retry(
    wait=wait_random_exponential(min=1, max=60),
    stop=stop_after_attempt(6),
    retry=retry_if_exception_type((OpenAIError, Exception, ValueError))
)
async def ask_tool(self, messages, tools, ...):
    # API call logic
```

**Error Hierarchy:**

```mermaid
graph TB
    OpenAIError["OpenAIError"]
    AuthenticationError["AuthenticationError"]
    RateLimitError["RateLimitError"]
    APIError["APIError"]
    TokenLimitExceeded["TokenLimitExceeded (custom)"]
    
    OpenAIError --> AuthenticationError
    OpenAIError --> RateLimitError
    OpenAIError --> APIError
    
    Exception --> TokenLimitExceeded
```

**Retry Behavior:**

- `AuthenticationError`: No retry (credential issue)
- `RateLimitError`: Retry with exponential backoff
- `APIError`: Retry up to 6 times
- `TokenLimitExceeded`: No retry (propagated immediately)

Sources: [app/llm.py:354-479](), [app/exceptions.py]()

### State Recovery in Agents

Agents use the `state_context()` context manager to ensure proper state transitions even when exceptions occur.

**State Recovery Example:**

```python
# app/agent/base.py
async with self.state_context(AgentState.RUNNING):
    # If exception occurs here, state automatically transitions to ERROR
    while self.current_step < self.max_steps:
        await self.step()
```

This pattern prevents agents from getting stuck in invalid states.

Sources: [app/agent/base.py:58-83]()

## Extension Points

The architecture provides several extension points for adding new functionality:

### 1. Creating Custom Agents

Extend `ToolCallAgent` and override:
- `system_prompt`: Define agent behavior
- `next_step_prompt`: Guide decision-making
- `available_tools`: Configure tool collection
- `think()`: Add custom context (optional)

### 2. Implementing New Tools

Extend `BaseTool` and implement:
- `name`: Tool identifier
- `description`: What the tool does
- `parameters`: JSON Schema for arguments
- `execute(**kwargs)`: Tool logic

### 3. Adding LLM Providers

Extend the LLM initialization logic in `LLM.__init__()`:
- Add new `api_type` handling
- Create provider-specific client
- Implement response translation

### 4. Configuring Tool Collections

Use `ToolCollection` to compose tools:
```python
available_tools = ToolCollection(
    Tool1(),
    Tool2(),
    Tool3()
)
```

Sources: [app/agent/toolcall.py:18-31](), [app/tool/base.py:78-137](), [app/llm.py:186-228](), [app/tool/__init__.py]()

## Configuration and Architectural Patterns

### Dependency Injection Pattern

OpenManus uses a centralized configuration system that injects dependencies through the `Config` singleton and `AppConfig` data models. This pattern enables:

- Runtime configuration of LLM providers
- Dynamic tool collection assembly
- Environment-specific settings (sandbox vs local)
- Extensible integration points for new dependencies

### Plugin Architecture

The framework follows a plugin-style architecture where:

1. **Base Classes** (`BaseAgent`, `BaseTool`) define interfaces
2. **Concrete Implementations** extend these bases with specific functionality
3. **Factory Classes** (`FlowFactory`) manage instantiation
4. **Collection Classes** (`ToolCollection`) aggregate and manage plugins

Sources: [config/config.py](), [config/app_config.py](), [agents/base_agent.py](), [tools/base_tool.py](), [flows/flow_factory.py](), [tools/tool_collection.py]()

This architectural approach ensures that new dependencies can be integrated with minimal changes to the core framework, supporting the extensible design goals of OpenManus.

---

# Page: Creating Custom Tools

# Creating Custom Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [app/agent/base.py](app/agent/base.py)
- [app/bedrock.py](app/bedrock.py)
- [app/llm.py](app/llm.py)
- [app/schema.py](app/schema.py)
- [app/tool/__init__.py](app/tool/__init__.py)
- [app/tool/base.py](app/tool/base.py)
- [app/tool/crawl4ai.py](app/tool/crawl4ai.py)

</details>



This page provides a step-by-step tutorial for implementing custom tools in OpenManus. It covers the `BaseTool` interface, parameter schema definition, execution logic, error handling, and integration with the `ToolCollection` system.

For information about creating custom agents that use these tools, see page 8.4. For the broader tool ecosystem, see page 5. For development environment setup, see page 8.1.

## BaseTool Interface

All tools in OpenManus extend the `BaseTool` abstract base class, which provides standardized tool registration and execution interfaces. The base class enforces a consistent structure across all tools.

### Tool Class Hierarchy

```mermaid
classDiagram
    class BaseTool {
        <<abstract>>
        +name: str
        +description: str  
        +parameters: Optional[dict]
        +execute(**kwargs)* ToolResult
        +__call__(**kwargs) Any
        +to_param() Dict
        +success_response(data) ToolResult
        +fail_response(msg) ToolResult
    }
    
    class ToolResult {
        +output: Any
        +error: Optional[str]
        +base64_image: Optional[str]
        +system: Optional[str]
        +__bool__() bool
        +__add__(other) ToolResult
        +__str__() str
        +replace(**kwargs) ToolResult
    }
    
    class Bash {
        +name: "bash"
        +description: str
        +parameters: dict
        +execute(command, timeout) CLIResult
        -_session: _BashSession
        -_cleanup()
    }
    
    class Crawl4aiTool {
        +name: "crawl4ai"
        +description: str
        +parameters: dict
        +execute(urls, timeout, bypass_cache) ToolResult
        -_is_valid_url(url) bool
    }
    
    class WebSearch {
        +name: "web_search"
        +description: str
        +parameters: dict
        +execute(query, engine) ToolResult
    }
    
    BaseTool <|-- Bash
    BaseTool <|-- Crawl4aiTool
    BaseTool <|-- WebSearch
    
    BaseTool ..> ToolResult : returns
    Bash ..> ToolResult : returns
    Crawl4aiTool ..> ToolResult : returns
```

Sources: [app/tool/base.py:78-138](), [app/tool/base.py:38-76](), [app/tool/bash.py:116-131](), [app/tool/crawl4ai.py:16-33]()

### Required Tool Attributes

Every custom tool must define four core attributes:

| Attribute | Type | Purpose | Example |
|-----------|------|---------|---------|
| `name` | `str` | Unique tool identifier used in function calls | `"crawl4ai"` |
| `description` | `str` | Human-readable purpose for LLM tool selection | `"Web crawler that extracts clean, AI-ready content"` |
| `parameters` | `Optional[dict]` | JSON Schema defining input parameters | `{"type": "object", "properties": {...}}` |
| `execute()` | `async method` | Tool execution logic returning `ToolResult` | `async def execute(self, **kwargs)` |

Sources: [app/tool/base.py:78-96]()

### ToolResult Structure

The `ToolResult` class encapsulates tool execution outcomes. Tools return instances of this class to communicate results back to agents.

| Field | Type | Purpose |
|-------|------|---------|
| `output` | `Any` | Successful execution result (typically string) |
| `error` | `Optional[str]` | Error message if execution failed |
| `base64_image` | `Optional[str]` | Base64-encoded image data for visual results |
| `system` | `Optional[str]` | System-level messages for agent context |

Sources: [app/tool/base.py:38-76]()

## Step-by-Step Tool Implementation

This section walks through implementing a custom tool from scratch, using concrete examples from the codebase.

### Step 1: Define Tool Class and Metadata

Start by creating a class that extends `BaseTool` and defining the tool's identity:

```python
from app.tool.base import BaseTool, ToolResult

class Crawl4aiTool(BaseTool):
    name: str = "crawl4ai"
    description: str = """Web crawler that extracts clean, AI-ready content from web pages.

    Features:
    - Extracts clean markdown content optimized for LLMs
    - Handles JavaScript-heavy sites and dynamic content
    - Supports multiple URLs in a single request
    - Fast and reliable with built-in error handling

    Perfect for content analysis, research, and feeding web content to AI models."""
```

The `description` field is critical - it's used by the LLM to decide when to call this tool. Make it detailed enough to guide tool selection.

Sources: [app/tool/crawl4ai.py:16-32]()

### Step 2: Define Parameter Schema

Define input parameters using JSON Schema format. This schema is used for validation and is passed to the LLM for understanding how to call the tool:

```python
    parameters: dict = {
        "type": "object",
        "properties": {
            "urls": {
                "type": "array",
                "items": {"type": "string"},
                "description": "(required) List of URLs to crawl. Can be a single URL or multiple URLs.",
                "minItems": 1,
            },
            "timeout": {
                "type": "integer",
                "description": "(optional) Timeout in seconds for each URL. Default is 30.",
                "default": 30,
                "minimum": 5,
                "maximum": 120,
            },
            "bypass_cache": {
                "type": "boolean",
                "description": "(optional) Whether to bypass cache and fetch fresh content. Default is false.",
                "default": False,
            },
        },
        "required": ["urls"],
    }
```

#### Parameter Schema Best Practices

| Element | Purpose | Example |
|---------|---------|---------|
| `type` | Root object type (always "object") | `"object"` |
| `properties` | Dictionary of parameter definitions | `{"urls": {...}, "timeout": {...}}` |
| `required` | List of mandatory parameters | `["urls"]` |
| `default` | Default value for optional parameters | `30` for timeout |
| `minimum`/`maximum` | Numeric constraints | `5` to `120` for timeout |
| `description` | Parameter usage guidance for LLM | Include "(required)" or "(optional)" prefix |

Sources: [app/tool/crawl4ai.py:34-63]()

### Step 3: Implement Execute Method

The `execute` method contains the tool's core logic. It must be async and return a `ToolResult`:

```python
    async def execute(
        self,
        urls: Union[str, List[str]],
        timeout: int = 30,
        bypass_cache: bool = False,
        word_count_threshold: int = 10,
    ) -> ToolResult:
        """
        Execute web crawling for the specified URLs.

        Args:
            urls: Single URL string or list of URLs to crawl
            timeout: Timeout in seconds for each URL
            bypass_cache: Whether to bypass cache
            word_count_threshold: Minimum word count for content blocks

        Returns:
            ToolResult with crawl results
        """
        # Input normalization
        if isinstance(urls, str):
            url_list = [urls]
        else:
            url_list = urls

        # Input validation
        valid_urls = []
        for url in url_list:
            if self._is_valid_url(url):
                valid_urls.append(url)
            else:
                logger.warning(f"Invalid URL skipped: {url}")

        if not valid_urls:
            return ToolResult(error="No valid URLs provided")
```

Sources: [app/tool/crawl4ai.py:65-100]()

### Step 4: Handle External Operations

Implement the tool's core functionality, including error handling and external system interactions:

```python
        try:
            # Import dependencies (lazy import pattern)
            from crawl4ai import (
                AsyncWebCrawler,
                BrowserConfig,
                CacheMode,
                CrawlerRunConfig,
            )

            # Configure external system
            browser_config = BrowserConfig(
                headless=True,
                verbose=False,
                browser_type="chromium",
                ignore_https_errors=True,
                java_script_enabled=True,
            )

            # Execute operations with proper async context
            results = []
            async with AsyncWebCrawler(config=browser_config) as crawler:
                for url in valid_urls:
                    try:
                        result = await crawler.arun(url=url, config=run_config)
                        # Process result...
                    except Exception as e:
                        error_msg = f"Error crawling {url}: {str(e)}"
                        logger.error(error_msg)
                        results.append({"url": url, "success": False, "error_message": error_msg})

        except ImportError:
            return ToolResult(error="Crawl4AI is not installed. Please install it with: pip install crawl4ai")
        except Exception as e:
            return ToolResult(error=f"Crawl4AI execution failed: {str(e)}")
```

Sources: [app/tool/crawl4ai.py:101-258]()

### Step 5: Format and Return Results

Construct a `ToolResult` with formatted output. Use the helper methods `success_response()` and `fail_response()` from `BaseTool`, or create `ToolResult` directly:

```python
            # Format output for LLM consumption
            output_lines = [f"🕷️ Crawl4AI Results Summary:"]
            output_lines.append(f"📊 Total URLs: {len(valid_urls)}")
            output_lines.append(f"✅ Successful: {successful_count}")
            output_lines.append(f"❌ Failed: {failed_count}")
            output_lines.append("")

            for i, result in enumerate(results, 1):
                output_lines.append(f"{i}. {result['url']}")
                if result["success"]:
                    output_lines.append(f"   ✅ Status: Success")
                    output_lines.append(f"   📝 Content: {result['markdown'][:300]}...")
                else:
                    output_lines.append(f"   ❌ Status: Failed")
                    output_lines.append(f"   🚫 Error: {result['error_message']}")

            return ToolResult(output="\n".join(output_lines))
```

Use emojis and clear formatting to make results easily parseable by both LLMs and humans.

Sources: [app/tool/crawl4ai.py:210-249]()

### Step 6: Add Helper Methods

Implement private helper methods for validation and internal operations:

```python
    def _is_valid_url(self, url: str) -> bool:
        """Validate if a URL is properly formatted."""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc]) and result.scheme in [
                "http",
                "https",
            ]
        except Exception:
            return False
```

Use underscore prefix for private methods that shouldn't be exposed externally.

Sources: [app/tool/crawl4ai.py:260-270]()

## Tool Registration and Integration

After implementing a tool, it must be registered in the tool system and integrated into `ToolCollection` for agent use.

### Registration Process

#### Step 1: Add Import to Module

Add your tool import to [app/tool/__init__.py]():

```python
from app.tool.base import BaseTool
from app.tool.bash import Bash
from app.tool.browser_use_tool import BrowserUseTool
from app.tool.crawl4ai import Crawl4aiTool  # Add new tool import
from app.tool.your_custom_tool import YourCustomTool  # Your new tool
```

Sources: [app/tool/__init__.py:1-11]()

#### Step 2: Export in __all__ List

Include your tool in the module's public API:

```python
__all__ = [
    "BaseTool",
    "Bash",
    "BrowserUseTool",
    "Terminate",
    "StrReplaceEditor",
    "WebSearch",
    "ToolCollection",
    "CreateChatCompletion",
    "PlanningTool",
    "Crawl4aiTool",
    "YourCustomTool",  # Add to exports
]
```

Sources: [app/tool/__init__.py:13-24]()

### Integration with ToolCollection

Tools are added to agents through the `ToolCollection` class. The collection manages tool execution and result formatting.

#### Tool Collection Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Collection as "ToolCollection"
    participant Tool as "CustomTool"
    participant External as "External System"
    
    Agent->>Collection: execute("tool_name", {"param": "value"})
    Collection->>Collection: validate tool exists
    Collection->>Tool: await execute(**params)
    Tool->>Tool: validate parameters
    Tool->>External: perform operation
    External-->>Tool: result data
    Tool->>Tool: format ToolResult
    Tool-->>Collection: ToolResult(output="...")
    Collection->>Collection: format for agent context
    Collection-->>Agent: formatted result string
```

Sources: [app/tool/tool_collection.py]()

#### Adding Tools to Agents

Tools are instantiated and added to an agent's `ToolCollection`:

```python
from app.tool import ToolCollection, Bash, WebSearch, YourCustomTool

# Create tool collection with tools
tools = ToolCollection(
    Bash(),
    WebSearch(),
    YourCustomTool(),
)

# Use in agent initialization
agent = Manus(
    name="custom_agent",
    available_tools=tools,
)
```

The `ToolCollection` constructor accepts variable-length arguments of `BaseTool` instances.

Sources: [app/tool/tool_collection.py]()

### Tool Discovery by LLM

Once registered, tools are exposed to the LLM through the `to_param()` method, which converts tool metadata to OpenAI function calling format:

```python
def to_param(self) -> Dict:
    """Convert tool to function call format."""
    return {
        "type": "function",
        "function": {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        },
    }
```

This format is passed to the LLM in the `tools` parameter of chat completion requests at [app/llm.py:649-651]().

Sources: [app/tool/base.py:124-137](), [app/llm.py:644-766]()

## Advanced Tool Patterns

### Stateful Tools with Session Management

Some tools require persistent state across multiple executions. The `Bash` tool demonstrates this pattern with its `_BashSession` class.

#### Session Management Pattern

```mermaid
sequenceDiagram
    participant Agent
    participant Bash as "Bash Tool"
    participant Session as "_BashSession"
    
    Agent->>Bash: execute("ls -la")
    Bash->>Bash: check if _session exists
    alt Session not started
        Bash->>Session: start()
        Session->>Session: spawn subprocess
        Session-->>Bash: session ready
    end
    Bash->>Session: run("ls -la")
    Session->>Session: write to stdin
    Session->>Session: read from stdout/stderr
    Session-->>Bash: CLIResult(output, error)
    Bash-->>Agent: ToolResult
    
    Note over Agent,Session: Session persists for subsequent calls
    
    Agent->>Bash: execute("pwd")
    Bash->>Session: run("pwd")
    Session-->>Bash: CLIResult
    Bash-->>Agent: ToolResult
```

The `_BashSession` class at [app/tool/bash.py:27-54]() maintains a subprocess connection across multiple tool invocations, preserving working directory and environment state.

#### Resource Cleanup

Tools with persistent state must implement cleanup:

```python
async def _cleanup(self):
    """Cleanup bash session resources."""
    if self._session:
        self._session.stop()
        self._session = None
```

Sources: [app/tool/bash.py:27-54](), [app/tool/bash.py:47-50]()

### Tools with External Dependencies

Tools that rely on external libraries should handle imports gracefully and provide helpful error messages.

#### Lazy Import Pattern

```python
async def execute(self, **kwargs) -> ToolResult:
    try:
        # Import only when tool is used
        from crawl4ai import AsyncWebCrawler, BrowserConfig
        
        # Tool implementation...
        
    except ImportError:
        return ToolResult(
            error="Crawl4AI is not installed. Please install it with: pip install crawl4ai"
        )
    except Exception as e:
        return ToolResult(error=f"Execution failed: {str(e)}")
```

This pattern:
1. Defers imports until tool execution
2. Provides installation instructions on import failure
3. Catches and formats unexpected errors

Sources: [app/tool/crawl4ai.py:101-109](), [app/tool/crawl4ai.py:251-254]()

### Multi-Result Tools

Tools that perform multiple operations should aggregate results clearly:

```python
results = []
successful_count = 0
failed_count = 0

for item in items:
    try:
        result = await process_item(item)
        results.append({"item": item, "success": True, "data": result})
        successful_count += 1
    except Exception as e:
        results.append({"item": item, "success": False, "error": str(e)})
        failed_count += 1

# Format summary
output_lines = [
    f"Results Summary:",
    f"Total: {len(items)}",
    f"Successful: {successful_count}",
    f"Failed: {failed_count}",
    ""
]

for result in results:
    output_lines.append(format_result(result))

return ToolResult(output="\n".join(output_lines))
```

Sources: [app/tool/crawl4ai.py:131-248]()

### Tools with Image Output

Tools can return visual data using the `base64_image` field of `ToolResult`:

```python
import base64

# Generate or capture image
image_bytes = capture_screenshot()

# Encode to base64
base64_image = base64.b64encode(image_bytes).decode('utf-8')

return ToolResult(
    output="Screenshot captured successfully",
    base64_image=base64_image
)
```

The agent will automatically handle image display and can pass images to vision-enabled LLMs.

Sources: [app/tool/base.py:38-44]()

## Extension Best Practices

### Tool Development Guidelines

1. **Stateless Design**: Tools should be stateless or carefully manage internal state like `Bash._session` [app/tool/bash.py:132]()
2. **Error Handling**: Implement comprehensive error handling with `ToolError` exceptions and async timeout handling [app/tool/bash.py:64-98]()
3. **Parameter Validation**: Use JSON Schema for robust parameter validation as shown in `Crawl4aiTool.parameters` [app/tool/crawl4ai.py:34-63]()
4. **Async Support**: Implement async methods for I/O operations with proper timeout handling [app/tool/crawl4ai.py:65-84]()
5. **Resource Cleanup**: Properly clean up resources like browser sessions and subprocess connections [app/tool/bash.py:47-54]()

### Agent Development Guidelines

1. **Prompt Engineering**: Craft clear, specific system prompts that guide tool usage, imported from `app.prompt` modules [app/agent/swe.py:16]()
2. **Tool Selection**: Choose minimal, focused tool sets for agent specialization like `SWEAgent`'s three-tool approach [app/agent/swe.py:19-21]()
3. **Step Limits**: Set appropriate `max_steps` to prevent infinite loops, typically 20 for complex agents [app/agent/swe.py:24]()
4. **Special Tools**: Use `special_tool_names` for control flow tools like `Terminate` [app/agent/swe.py:22]()
5. **Inheritance**: Extend `ToolCallAgent` rather than `BaseAgent` for tool integration [app/agent/swe.py:10]()

### Performance Considerations

1. **Tool Caching**: Consider caching for expensive operations like web crawling with `bypass_cache` options [app/tool/crawl4ai.py:50-54]()
2. **Session Management**: Reuse connections and sessions like `Bash._session` persistence [app/tool/bash.py:27-46]()
3. **Resource Limits**: Implement timeouts and resource limits with configurable timeout parameters [app/tool/crawl4ai.py:44-49]()
4. **Memory Efficiency**: Clean up large objects and temporary files, clearing buffers after operations [app/tool/bash.py:109-111]()

Sources: [app/tool/bash.py:27-54](), [app/tool/crawl4ai.py:34-84](), [app/agent/swe.py:10-25]()

This extension framework provides the foundation for creating specialized agents and tools that integrate seamlessly with OpenManus's core architecture while maintaining consistency with existing patterns and practices.

---

# Page: Creating Custom Agents

# Creating Custom Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/browser.py](app/agent/browser.py)
- [app/agent/data_analysis.py](app/agent/data_analysis.py)
- [app/agent/manus.py](app/agent/manus.py)
- [app/agent/toolcall.py](app/agent/toolcall.py)
- [app/prompt/browser.py](app/prompt/browser.py)
- [app/prompt/manus.py](app/prompt/manus.py)
- [app/prompt/planning.py](app/prompt/planning.py)
- [app/tool/ask_human.py](app/tool/ask_human.py)
- [app/tool/chart_visualization/__init__.py](app/tool/chart_visualization/__init__.py)
- [app/tool/terminate.py](app/tool/terminate.py)
- [run_flow.py](run_flow.py)

</details>



This document provides guidance for implementing custom agent types in OpenManus by extending the agent hierarchy. Custom agents allow you to create specialized AI assistants tailored to specific domains or workflows by configuring tools, prompts, and execution behavior.

For general agent architecture concepts, see [Agent Architecture](#3). For implementing custom tools that agents can use, see [Creating Custom Tools](#8.3). For integration patterns with external systems, see [Integration Patterns](#8.5).

---

## Agent Inheritance Hierarchy

OpenManus agents follow a three-level inheritance pattern that provides progressive specialization:

```mermaid
graph TD
    BaseAgent["BaseAgent<br/>app/agent/base.py<br/>Memory, LLM, State Management"]
    ReActAgent["ReActAgent<br/>app/agent/react.py<br/>Think-Act Cycle"]
    ToolCallAgent["ToolCallAgent<br/>app/agent/toolcall.py<br/>Tool Execution Framework"]
    
    Manus["Manus<br/>app/agent/manus.py<br/>General Purpose + MCP"]
    BrowserAgent["BrowserAgent<br/>app/agent/browser.py<br/>Browser Automation"]
    DataAnalysis["DataAnalysis<br/>app/agent/data_analysis.py<br/>Data Analysis"]
    CustomAgent["YourCustomAgent<br/>your_module.py<br/>Domain-Specific Logic"]
    
    BaseAgent --> ReActAgent
    ReActAgent --> ToolCallAgent
    ToolCallAgent --> Manus
    ToolCallAgent --> BrowserAgent
    ToolCallAgent --> DataAnalysis
    ToolCallAgent --> CustomAgent
    
    classDef custom fill:#fff,stroke:#333,stroke-width:2px,stroke-dasharray: 5 5
    class CustomAgent custom
```

**Sources:** [app/agent/toolcall.py:18](), [app/agent/manus.py:18](), [app/agent/browser.py:87](), [app/agent/data_analysis.py:12]()

Most custom agents should extend `ToolCallAgent`, which provides:
- Tool discovery and execution via `ToolCollection`
- LLM tool calling interface
- Memory management with tool results
- Think-act cycle implementation
- Resource cleanup hooks

---

## Basic Custom Agent Pattern

### Minimal Implementation

The simplest custom agent requires only a class definition with configuration attributes:

```mermaid
classDiagram
    class ToolCallAgent {
        +name: str
        +description: str
        +system_prompt: str
        +next_step_prompt: str
        +available_tools: ToolCollection
        +max_steps: int
        +max_observe: int
        +special_tool_names: List[str]
        +think() bool
        +act() str
        +cleanup() None
    }
    
    class DataAnalysis {
        +name = "Data_Analysis"
        +system_prompt: str
        +next_step_prompt: str
        +available_tools: ToolCollection
        +max_steps = 20
        +max_observe = 15000
    }
    
    ToolCallAgent <|-- DataAnalysis
```

**Example:** The `DataAnalysis` agent demonstrates the minimal pattern:

| Attribute | Purpose | Example Value |
|-----------|---------|---------------|
| `name` | Agent identifier | `"Data_Analysis"` |
| `description` | Agent purpose | `"An analytical agent..."` |
| `system_prompt` | Initial context/role | Formatted template string |
| `next_step_prompt` | Recurring guidance | Step-by-step instructions |
| `available_tools` | Tool instances | `ToolCollection(...)` |
| `max_steps` | Maximum iterations | `20` |
| `max_observe` | Output truncation | `15000` characters |
| `special_tool_names` | Termination tools | `["terminate"]` |

**Sources:** [app/agent/data_analysis.py:12-37](), [app/agent/toolcall.py:18-51]()

---

## Tool Configuration

### Static Tool Configuration

Tools are configured via the `available_tools` field using `ToolCollection`:

```mermaid
graph LR
    Agent["CustomAgent"]
    TC["ToolCollection"]
    Tool1["Tool Instance 1"]
    Tool2["Tool Instance 2"]
    Tool3["Tool Instance 3"]
    
    Agent -->|"available_tools: ToolCollection"| TC
    TC -->|"PythonExecute()"| Tool1
    TC -->|"BrowserUseTool()"| Tool2
    TC -->|"Terminate()"| Tool3
```

**Implementation Pattern:**

```python
from pydantic import Field
from app.agent.toolcall import ToolCallAgent
from app.tool import ToolCollection, Terminate
from app.tool.python_execute import PythonExecute

class MyAgent(ToolCallAgent):
    name: str = "my_agent"
    description: str = "Custom agent description"
    
    available_tools: ToolCollection = Field(
        default_factory=lambda: ToolCollection(
            PythonExecute(),
            MyCustomTool(),
            Terminate(),
        )
    )
    
    special_tool_names: list[str] = Field(
        default_factory=lambda: [Terminate().name]
    )
```

**Sources:** [app/agent/data_analysis.py:30-37](), [app/agent/manus.py:34-42]()

### Dynamic Tool Management

For agents that need to add/remove tools at runtime (e.g., MCP integration):

```mermaid
sequenceDiagram
    participant Agent as "Custom Agent"
    participant TC as "ToolCollection"
    participant MCP as "MCPClients"
    
    Agent->>MCP: connect_to_server()
    MCP-->>Agent: new_tools[]
    Agent->>TC: add_tools(*new_tools)
    TC-->>Agent: tools registered
    
    Agent->>MCP: disconnect_server()
    Agent->>TC: rebuild without MCP tools
```

**Implementation Pattern:**

The `Manus` agent demonstrates dynamic tool management through MCP server connections:

- Initial tools defined in `available_tools` [app/agent/manus.py:34-42]()
- MCP connection adds tools via `connect_mcp_server()` [app/agent/manus.py:91-112]()
- Tool removal on disconnect via `disconnect_mcp_server()` [app/agent/manus.py:114-129]()

**Sources:** [app/agent/manus.py:91-129]()

---

## Prompt Engineering

### System Prompt Structure

The `system_prompt` establishes the agent's role, capabilities, and operating context:

```mermaid
graph TD
    SP["system_prompt"]
    Role["Agent Role<br/>'You are X'"]
    Capabilities["Tool Capabilities<br/>'You have tools for...'"]
    Context["Environment Context<br/>'Initial directory: {directory}'"]
    Rules["Behavioral Rules<br/>'Always/Never...'"]
    
    SP --> Role
    SP --> Capabilities
    SP --> Context
    SP --> Rules
```

**Examples:**

| Agent | System Prompt Pattern | Source |
|-------|----------------------|--------|
| `Manus` | General-purpose role + directory context | [app/prompt/manus.py:1-4]() |
| `BrowserAgent` | Browser automation role + interaction rules | [app/prompt/browser.py:1-71]() |
| `DataAnalysis` | Data analysis role + planning context | [app/prompt/visualization.py]() |

**Template Variables:**

System prompts commonly use format strings for dynamic content:
- `{directory}`: Current workspace path from `config.workspace_root`
- Custom variables: Inject runtime context as needed

**Sources:** [app/prompt/manus.py:1-4](), [app/agent/manus.py:24](), [app/agent/data_analysis.py:23]()

### Next Step Prompt

The `next_step_prompt` guides each iteration of the think-act cycle:

```python
NEXT_STEP_PROMPT = """
Based on user needs, proactively select the most appropriate tool or combination of tools.
For complex tasks, you can break down the problem and use different tools step by step.

If you want to stop the interaction at any point, use the `terminate` tool/function call.
"""
```

**Key Elements:**
- Action guidance: What to consider next
- Tool selection hints: When to use which tools
- Termination instructions: How to end execution

**Dynamic Prompts:**

Some agents modify `next_step_prompt` based on state. The `Manus` and `BrowserAgent` agents inject browser context:

1. Detect browser tool usage in recent messages [app/agent/manus.py:147-153]()
2. Generate contextual prompt with browser state [app/agent/manus.py:156-158]()
3. Restore original prompt after `think()` [app/agent/manus.py:163]()

**Sources:** [app/prompt/manus.py:6-10](), [app/agent/manus.py:140-165](), [app/agent/browser.py:120-125]()

---

## Advanced Implementation Patterns

### Asynchronous Initialization

Agents requiring async setup (e.g., network connections) use the factory pattern:

```mermaid
sequenceDiagram
    participant Client
    participant Agent as "Manus Agent"
    participant MCP as "MCPClients"
    
    Client->>Agent: Manus.create()
    Note over Agent: Synchronous __init__
    Agent->>Agent: model_validator (sync)
    Agent->>MCP: initialize_mcp_servers()
    MCP-->>Agent: connections established
    Agent->>Agent: _initialized = True
    Agent-->>Client: initialized instance
```

**Implementation:**

```python
class Manus(ToolCallAgent):
    mcp_clients: MCPClients = Field(default_factory=MCPClients)
    _initialized: bool = False
    
    @model_validator(mode="after")
    def initialize_helper(self) -> "Manus":
        """Synchronous initialization"""
        self.browser_context_helper = BrowserContextHelper(self)
        return self
    
    @classmethod
    async def create(cls, **kwargs) -> "Manus":
        """Async factory method"""
        instance = cls(**kwargs)
        await instance.initialize_mcp_servers()
        instance._initialized = True
        return instance
```

**Usage:**

```python
# Instead of: agent = Manus()
agent = await Manus.create()
```

**Sources:** [app/agent/manus.py:53-65](), [app/agent/manus.py:67-89]()

### Context Helper Pattern

Complex agents can delegate state management to helper classes:

```mermaid
graph TB
    Agent["Manus/BrowserAgent"]
    Helper["BrowserContextHelper"]
    BrowserTool["BrowserUseTool"]
    Memory["Agent Memory"]
    
    Agent -->|"browser_context_helper"| Helper
    Helper -->|"get_browser_state()"| BrowserTool
    BrowserTool -->|"current state + screenshot"| Helper
    Helper -->|"format_next_step_prompt()"| Agent
    Helper -->|"add screenshot message"| Memory
```

**Helper Responsibilities:**
- State retrieval from tools [app/agent/browser.py:24-45]()
- Prompt formatting with dynamic context [app/agent/browser.py:47-79]()
- Resource cleanup [app/agent/browser.py:81-84]()

**Integration:**

```python
class MyAgent(ToolCallAgent):
    context_helper: Optional[MyContextHelper] = None
    
    @model_validator(mode="after")
    def initialize_helper(self) -> "MyAgent":
        self.context_helper = MyContextHelper(self)
        return self
    
    async def think(self) -> bool:
        # Modify prompt based on context
        self.next_step_prompt = await self.context_helper.get_dynamic_prompt()
        return await super().think()
    
    async def cleanup(self):
        await self.context_helper.cleanup()
```

**Sources:** [app/agent/browser.py:19-85](), [app/agent/manus.py:45-57](), [app/agent/manus.py:140-165]()

### Override Think-Act Methods

Custom logic can be injected by overriding lifecycle methods:

```mermaid
graph LR
    think["think()"]
    act["act()"]
    cleanup["cleanup()"]
    
    think -->|"Pre-processing"| super_think["super().think()"]
    super_think -->|"Post-processing"| return_think["return result"]
    
    act -->|"Custom execution"| super_act["super().act()"]
    super_act --> return_act["return result"]
    
    cleanup -->|"Custom cleanup"| super_cleanup["super().cleanup()"]
```

**Example - Manus `think()` Override:**

```python
async def think(self) -> bool:
    # Ensure MCP initialization
    if not self._initialized:
        await self.initialize_mcp_servers()
        self._initialized = True
    
    # Preserve original prompt
    original_prompt = self.next_step_prompt
    
    # Inject browser context if needed
    recent_messages = self.memory.messages[-3:]
    browser_in_use = any(
        tc.function.name == BrowserUseTool().name
        for msg in recent_messages
        if msg.tool_calls
        for tc in msg.tool_calls
    )
    
    if browser_in_use:
        self.next_step_prompt = await self.browser_context_helper.format_next_step_prompt()
    
    # Execute parent think logic
    result = await super().think()
    
    # Restore prompt for next iteration
    self.next_step_prompt = original_prompt
    
    return result
```

**Sources:** [app/agent/manus.py:140-165](), [app/agent/browser.py:120-125]()

---

## Lifecycle Management

### Cleanup Pattern

Agents must implement `cleanup()` to release resources:

```mermaid
graph TD
    AgentCleanup["Agent.cleanup()"]
    ToolCleanup["Tool cleanup loop"]
    CustomCleanup["Custom resource cleanup"]
    SuperCleanup["super().cleanup()"]
    
    AgentCleanup --> CustomCleanup
    CustomCleanup --> SuperCleanup
    SuperCleanup --> ToolCleanup
```

**Base Implementation:**

The `ToolCallAgent.cleanup()` iterates over all tools and calls their cleanup methods:

```python
async def cleanup(self):
    """Clean up resources used by the agent's tools."""
    for tool_name, tool_instance in self.available_tools.tool_map.items():
        if hasattr(tool_instance, "cleanup") and asyncio.iscoroutinefunction(
            tool_instance.cleanup
        ):
            try:
                await tool_instance.cleanup()
            except Exception as e:
                logger.error(f"Error cleaning up tool '{tool_name}': {e}")
```

**Custom Cleanup:**

Agents with additional resources override `cleanup()`:

```python
async def cleanup(self):
    """Clean up agent-specific resources."""
    # Custom resource cleanup
    if self.browser_context_helper:
        await self.browser_context_helper.cleanup_browser()
    
    # MCP disconnection
    if self._initialized:
        await self.disconnect_mcp_server()
        self._initialized = False
    
    # Parent cleanup (tools)
    await super().cleanup()
```

**Sources:** [app/agent/toolcall.py:229-243](), [app/agent/manus.py:131-138](), [app/agent/browser.py:127-129]()

### Execution Wrapper

The `run()` method ensures cleanup occurs even if execution fails:

```python
async def run(self, request: Optional[str] = None) -> str:
    """Run the agent with cleanup when done."""
    try:
        return await super().run(request)
    finally:
        await self.cleanup()
```

**Sources:** [app/agent/toolcall.py:245-250]()

---

## Complete Implementation Example

### Domain-Specific Agent

Here's a complete custom agent structure combining all patterns:

```mermaid
classDiagram
    class ToolCallAgent {
        <<abstract>>
        +think() bool
        +act() str
        +cleanup() void
    }
    
    class WebResearchAgent {
        +name: str
        +description: str
        +system_prompt: str
        +next_step_prompt: str
        +available_tools: ToolCollection
        +max_steps: int
        +research_helper: ResearchHelper
        +_initialized: bool
        +create()$ WebResearchAgent
        +initialize_async() void
        +think() bool
        +cleanup() void
    }
    
    class ResearchHelper {
        +agent: WebResearchAgent
        +get_research_context() str
        +cleanup() void
    }
    
    ToolCallAgent <|-- WebResearchAgent
    WebResearchAgent --> ResearchHelper
```

**Code Structure:**

```python
from typing import Optional
from pydantic import Field, model_validator
from app.agent.toolcall import ToolCallAgent
from app.tool import ToolCollection, Terminate
from app.tool.browser_use_tool import BrowserUseTool
from app.tool.web_search import WebSearch

class WebResearchAgent(ToolCallAgent):
    """Agent specialized for web research tasks."""
    
    # Basic configuration
    name: str = "web_research"
    description: str = "An agent that performs structured web research"
    
    # Prompts
    system_prompt: str = """
    You are a web research specialist. Your goal is to gather comprehensive 
    information on topics by searching the web and analyzing multiple sources.
    Always cite sources and verify information across multiple pages.
    """
    
    next_step_prompt: str = """
    Based on your research so far, what's the next logical step?
    Consider: searching for missing information, verifying facts, or synthesizing findings.
    Use 'terminate' when you have sufficient information to answer the query.
    """
    
    # Tool configuration
    available_tools: ToolCollection = Field(
        default_factory=lambda: ToolCollection(
            WebSearch(),
            BrowserUseTool(),
            Terminate(),
        )
    )
    
    special_tool_names: list[str] = Field(
        default_factory=lambda: [Terminate().name]
    )
    
    # Execution limits
    max_steps: int = 15
    max_observe: int = 8000
    
    # Custom components
    research_helper: Optional['ResearchHelper'] = None
    _initialized: bool = False
    
    @model_validator(mode="after")
    def initialize_helper(self) -> "WebResearchAgent":
        """Initialize synchronous components."""
        self.research_helper = ResearchHelper(self)
        return self
    
    @classmethod
    async def create(cls, **kwargs) -> "WebResearchAgent":
        """Factory method for async initialization."""
        instance = cls(**kwargs)
        await instance.initialize_async()
        instance._initialized = True
        return instance
    
    async def initialize_async(self) -> None:
        """Perform async initialization tasks."""
        # Initialize any async resources
        pass
    
    async def think(self) -> bool:
        """Custom think logic with research context."""
        if not self._initialized:
            await self.initialize_async()
            self._initialized = True
        
        # Inject research context
        original_prompt = self.next_step_prompt
        research_context = await self.research_helper.get_research_context()
        
        if research_context:
            self.next_step_prompt = f"{original_prompt}\n\nResearch so far:\n{research_context}"
        
        result = await super().think()
        
        # Restore original
        self.next_step_prompt = original_prompt
        
        return result
    
    async def cleanup(self):
        """Clean up research agent resources."""
        if self.research_helper:
            await self.research_helper.cleanup()
        
        await super().cleanup()


class ResearchHelper:
    """Helper for managing research state."""
    
    def __init__(self, agent: WebResearchAgent):
        self.agent = agent
    
    async def get_research_context(self) -> str:
        """Extract research progress from memory."""
        # Analyze recent messages for research findings
        recent = self.agent.memory.messages[-5:]
        # ... custom logic ...
        return "Summary of findings..."
    
    async def cleanup(self):
        """Clean up helper resources."""
        pass
```

**Usage:**

```python
# Create agent instance
agent = await WebResearchAgent.create()

# Run research task
result = await agent.run("Research the latest developments in quantum computing")

# Agent automatically cleans up after run()
```

**Sources:** [app/agent/manus.py:18-166](), [app/agent/browser.py:87-130](), [app/agent/data_analysis.py:12-37]()

---

## Integration with Entry Points

### Standalone Execution

Custom agents can be executed via custom entry point scripts:

```python
import asyncio
from your_module import WebResearchAgent

async def main():
    agent = await WebResearchAgent.create()
    
    prompt = input("Enter your research query: ")
    result = await agent.run(prompt)
    
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```

**Sources:** [run_flow.py:11-52]()

### Multi-Agent Flows

Custom agents can be registered with flow orchestration:

```python
from app.flow.flow_factory import FlowFactory, FlowType
from your_module import WebResearchAgent

async def run_flow():
    agents = {
        "research": await WebResearchAgent.create(),
        "data_analysis": DataAnalysis(),
    }
    
    flow = FlowFactory.create_flow(
        flow_type=FlowType.PLANNING,
        agents=agents,
    )
    
    result = await flow.execute(prompt)
```

**Sources:** [run_flow.py:11-28]()

---

## Best Practices

### Tool Selection Guidelines

| Use Case | Recommended Tools |
|----------|------------------|
| Code execution | `PythonExecute`, `Bash` |
| Web interaction | `BrowserUseTool`, `WebSearch` |
| File operations | `StrReplaceEditor`, `SandboxFiles` |
| Data visualization | `VisualizationPrepare`, `DataVisualization` |
| User interaction | `AskHuman` |
| Always include | `Terminate` |

**Sources:** [app/agent/manus.py:34-42](), [app/agent/data_analysis.py:30-37]()

### Prompt Design Principles

1. **Clarity**: State role and capabilities explicitly
2. **Context**: Include environment information (workspace, state)
3. **Constraints**: Define limits and rules
4. **Termination**: Always explain how to finish
5. **Examples**: Consider few-shot examples for complex tasks

**Sources:** [app/prompt/manus.py:1-10](), [app/prompt/browser.py:1-94]()

### State Management

- Use `model_validator` for synchronous initialization [app/agent/manus.py:53-57]()
- Use `@classmethod async def create()` for async initialization [app/agent/manus.py:59-65]()
- Track initialization state with `_initialized` flag [app/agent/manus.py:51]()
- Always implement `cleanup()` for resource management [app/agent/manus.py:131-138]()

**Sources:** [app/agent/manus.py:51-138]()

---

# Page: Integration Patterns

# Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/agent/mcp.py](app/agent/mcp.py)
- [app/daytona/README.md](app/daytona/README.md)
- [app/daytona/tool_base.py](app/daytona/tool_base.py)
- [app/mcp/__init__.py](app/mcp/__init__.py)
- [app/mcp/server.py](app/mcp/server.py)
- [app/prompt/visualization.py](app/prompt/visualization.py)
- [app/tool/chart_visualization/chart_prepare.py](app/tool/chart_visualization/chart_prepare.py)
- [app/tool/chart_visualization/data_visualization.py](app/tool/chart_visualization/data_visualization.py)
- [app/tool/chart_visualization/src/chartVisualize.ts](app/tool/chart_visualization/src/chartVisualize.ts)
- [app/tool/mcp.py](app/tool/mcp.py)
- [app/tool/tool_collection.py](app/tool/tool_collection.py)
- [config/mcp.example.json](config/mcp.example.json)
- [main.py](main.py)
- [run_mcp.py](run_mcp.py)

</details>



This document describes the architectural patterns used in OpenManus for integrating with external systems and services. It covers MCP (Model Context Protocol) integration patterns, sandbox tool integration via Daytona, cross-language subprocess communication, and tool proxy patterns. These patterns enable OpenManus to connect to remote tool servers, expose its own tools to external clients, execute code in isolated environments, and bridge Python with other language ecosystems.

For information about creating custom tools, see [Creating Custom Tools](#8.3). For details on MCP protocol specifics, see [MCP (Model Context Protocol)](#6).

---

## MCP Client Integration Pattern

The MCP client integration pattern enables OpenManus agents to dynamically connect to remote MCP servers and use their tools as if they were local. This pattern implements a proxy-based architecture where each remote tool is represented by a local `MCPClientTool` instance.

### Architecture Overview

```mermaid
graph TB
    subgraph "OpenManus Agent Process"
        Agent["Agent<br/>(Manus/MCPAgent)"]
        MCPClients["MCPClients<br/>ToolCollection"]
        
        subgraph "Tool Proxy Layer"
            MCPTool1["MCPClientTool<br/>mcp_server1_bash"]
            MCPTool2["MCPClientTool<br/>mcp_server1_read_file"]
            MCPTool3["MCPClientTool<br/>mcp_server2_search"]
        end
        
        subgraph "Session Management"
            Sessions["sessions: Dict[str, ClientSession]"]
            ExitStacks["exit_stacks: Dict[str, AsyncExitStack]"]
            ToolMap["tool_map: Dict[str, MCPClientTool]"]
        end
    end
    
    subgraph "Transport Layer"
        SSETransport["SSE Transport<br/>sse_client()"]
        STDIOTransport["STDIO Transport<br/>stdio_client()"]
    end
    
    subgraph "Remote MCP Servers"
        Server1["MCP Server 1<br/>STDIO Process"]
        Server2["MCP Server 2<br/>HTTP/SSE Server"]
    end
    
    Agent --> MCPClients
    MCPClients --> MCPTool1
    MCPClients --> MCPTool2
    MCPClients --> MCPTool3
    
    MCPClients --> Sessions
    MCPClients --> ExitStacks
    MCPClients --> ToolMap
    
    MCPTool1 -.->|"session.call_tool()"| Sessions
    MCPTool2 -.->|"session.call_tool()"| Sessions
    MCPTool3 -.->|"session.call_tool()"| Sessions
    
    Sessions --> SSETransport
    Sessions --> STDIOTransport
    
    STDIOTransport -.->|"stdin/stdout pipes"| Server1
    SSETransport -.->|"HTTP requests"| Server2
```

**Sources:** [app/tool/mcp.py:1-195]()

### Connection Management

The `MCPClients` class manages connections to multiple MCP servers simultaneously. Each server is identified by a unique `server_id`, and connections can use either SSE (Server-Sent Events) or STDIO transport protocols.

| Transport | Use Case | Connection Method |
|-----------|----------|-------------------|
| **SSE** | Remote HTTP servers | `connect_sse(server_url, server_id)` |
| **STDIO** | Local process-based servers | `connect_stdio(command, args, server_id)` |

**SSE Connection Pattern:**

```mermaid
sequenceDiagram
    participant Agent
    participant MCPClients
    participant ExitStack as "AsyncExitStack"
    participant SSEClient as "sse_client()"
    participant RemoteServer as "HTTP MCP Server"
    
    Agent->>MCPClients: connect_sse(url, server_id)
    MCPClients->>MCPClients: Check existing connection
    alt Connection exists
        MCPClients->>MCPClients: disconnect(server_id)
    end
    MCPClients->>ExitStack: Create AsyncExitStack
    MCPClients->>SSEClient: sse_client(url)
    SSEClient->>RemoteServer: HTTP connection
    RemoteServer-->>SSEClient: SSE streams
    SSEClient-->>ExitStack: Enter context
    ExitStack->>ExitStack: ClientSession(*streams)
    ExitStack-->>MCPClients: session
    MCPClients->>MCPClients: session.initialize()
    MCPClients->>MCPClients: session.list_tools()
    MCPClients->>MCPClients: Create MCPClientTool instances
    MCPClients-->>Agent: Connection ready
```

**Sources:** [app/tool/mcp.py:50-70](), [app/tool/mcp.py:97-126]()

**STDIO Connection Pattern:**

The STDIO transport launches a subprocess and communicates via standard input/output pipes. This is particularly useful for local MCP servers or servers distributed as Python packages:

```python
# From run_mcp.py - typical STDIO connection setup
await self.agent.initialize(
    connection_type="stdio",
    command=sys.executable,  # Python interpreter
    args=["-m", "app.mcp.server"]  # Module path
)
```

**Sources:** [app/tool/mcp.py:71-96](), [run_mcp.py:19-36]()

### Tool Proxy Pattern

Each tool exposed by an MCP server is wrapped in an `MCPClientTool` proxy that implements the `BaseTool` interface. This allows remote tools to be used identically to local tools.

**Tool Name Sanitization:**

Remote tool names are namespaced and sanitized to prevent conflicts:

```
Original: "bash"
Server ID: "server1"
Sanitized: "mcp_server1_bash"
```

The sanitization process ([app/tool/mcp.py:128-145]()):
1. Prefix with `mcp_{server_id}_{original_name}`
2. Replace invalid characters with underscores using regex `[^a-zA-Z0-9_-]`
3. Remove consecutive underscores
4. Strip leading/trailing underscores
5. Truncate to 64 characters

**Tool Execution Flow:**

```mermaid
sequenceDiagram
    participant Agent
    participant MCPClientTool
    participant ClientSession
    participant MCPServer as "Remote MCP Server"
    
    Agent->>MCPClientTool: execute(**kwargs)
    MCPClientTool->>MCPClientTool: Validate session exists
    MCPClientTool->>ClientSession: call_tool(original_name, kwargs)
    ClientSession->>MCPServer: JSON-RPC call_tool request
    MCPServer->>MCPServer: Execute tool
    MCPServer-->>ClientSession: Tool result
    ClientSession-->>MCPClientTool: result.content
    MCPClientTool->>MCPClientTool: Extract TextContent
    MCPClientTool-->>Agent: ToolResult(output=content_str)
```

**Sources:** [app/tool/mcp.py:14-34]()

### Dynamic Tool Refresh

The `MCPAgent` implements periodic tool discovery to handle tools being added or removed from connected servers:

```python
# From MCPAgent._refresh_tools
if self.current_step % self._refresh_tools_interval == 0:
    await self._refresh_tools()
    if not self.mcp_clients.tool_map:
        # All tools removed - server shutdown
        self.state = AgentState.FINISHED
```

This pattern enables:
- Hot-reloading of server capabilities
- Automatic detection of server disconnection
- Dynamic tool schema updates

**Sources:** [app/agent/mcp.py:87-132](), [app/agent/mcp.py:134-152]()

---

## MCP Server Integration Pattern

OpenManus can act as an MCP server, exposing its local tools to external MCP clients. This pattern uses FastMCP to implement the server side of the protocol.

### Server Architecture

```mermaid
graph TB
    subgraph "External MCP Client"
        Client["MCP Client<br/>(e.g., Claude Desktop)"]
    end
    
    subgraph "OpenManus MCP Server Process"
        MCPServer["MCPServer<br/>FastMCP wrapper"]
        FastMCP["FastMCP<br/>MCP protocol handler"]
        
        subgraph "Registered Tools"
            Bash["Bash<br/>Shell execution"]
            Browser["BrowserUseTool<br/>Browser automation"]
            Editor["StrReplaceEditor<br/>File editing"]
            Terminate["Terminate<br/>Task completion"]
        end
    end
    
    Client -.->|"STDIO transport"| FastMCP
    FastMCP --> MCPServer
    MCPServer --> Bash
    MCPServer --> Browser
    MCPServer --> Editor
    MCPServer --> Terminate
```

**Sources:** [app/mcp/server.py:24-161]()

### Tool Registration Pattern

The server wraps each `BaseTool` instance with an async function that matches FastMCP's expectations:

```mermaid
sequenceDiagram
    participant MCPServer
    participant BaseTool
    participant FastMCP
    
    MCPServer->>BaseTool: tool.to_param()
    BaseTool-->>MCPServer: {"function": {...}, ...}
    MCPServer->>MCPServer: _build_docstring(function)
    MCPServer->>MCPServer: _build_signature(function)
    MCPServer->>MCPServer: Create async tool_method()
    MCPServer->>FastMCP: @server.tool()(tool_method)
    FastMCP->>FastMCP: Register tool
```

**Key Implementation Details:**

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `register_tool()` | Wraps BaseTool for FastMCP | [app/mcp/server.py:37-76]() |
| `_build_docstring()` | Generates MCP-compatible documentation | [app/mcp/server.py:78-98]() |
| `_build_signature()` | Creates Python signature from JSON schema | [app/mcp/server.py:100-136]() |
| `tool_method()` | Async wrapper that executes tool | [app/mcp/server.py:44-55]() |

**Type Mapping:**

The server maps JSON Schema types to Python annotations:

```python
# Type mapping from _build_signature
type_map = {
    "string": str,
    "integer": int,
    "number": float,
    "boolean": bool,
    "object": dict,
    "array": list
}
```

**Sources:** [app/mcp/server.py:100-136]()

### Lifecycle Management

The server implements proper cleanup using Python's `atexit` module:

```python
# From MCPServer.run()
atexit.register(lambda: asyncio.run(self.cleanup()))
```

Only browser resources require explicit cleanup, following a minimal cleanup pattern to avoid hanging on shutdown.

**Sources:** [app/mcp/server.py:138-161]()

---

## Sandbox Integration Pattern

The sandbox integration pattern enables isolated execution of potentially untrusted code using the Daytona platform. All sandbox tools extend `SandboxToolsBase`, which manages the sandbox lifecycle.

### Sandbox Architecture

```mermaid
graph TB
    subgraph "OpenManus Process"
        Agent["SandboxManus Agent"]
        SandboxToolsBase["SandboxToolsBase<br/>Lifecycle Manager"]
        
        subgraph "Sandbox Tools"
            SBBrowser["SandboxBrowser"]
            SBFiles["SandboxFiles"]
            SBShell["SandboxShell"]
            SBVision["SandboxVision"]
        end
    end
    
    subgraph "Daytona Platform"
        DaytonaClient["Daytona Client<br/>API SDK"]
        
        subgraph "Sandbox Container"
            Supervisord["supervisord<br/>Process Manager"]
            Chrome["Chrome Browser<br/>--remote-debugging-port=9222"]
            Filesystem["Filesystem<br/>/workspace"]
        end
        
        subgraph "Access Points"
            VNC["VNC Server<br/>Port 6080"]
            WebPreview["Web Preview<br/>Port 8080"]
        end
    end
    
    Agent --> SandboxToolsBase
    SBBrowser -.->|"extends"| SandboxToolsBase
    SBFiles -.->|"extends"| SandboxToolsBase
    SBShell -.->|"extends"| SandboxToolsBase
    SBVision -.->|"extends"| SandboxToolsBase
    
    SandboxToolsBase --> DaytonaClient
    DaytonaClient -.->|"HTTP API"| Supervisord
    DaytonaClient -.->|"HTTP API"| Chrome
    DaytonaClient -.->|"HTTP API"| Filesystem
    
    Supervisord --> Chrome
    Supervisord --> VNC
    Supervisord --> WebPreview
```

**Sources:** [app/daytona/tool_base.py:50-139]()

### Sandbox Lifecycle

The lifecycle is managed by the `SandboxToolsBase._ensure_sandbox()` method, which implements lazy initialization with state recovery:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: _sandbox = None
    Uninitialized --> Creating: First tool call
    Creating --> Running: create_sandbox()
    Running --> Stopped: Daytona stops sandbox
    Stopped --> Running: start() + start_supervisord_session()
    Running --> Archived: Daytona archives sandbox
    Archived --> Running: start() + start_supervisord_session()
    Running --> [*]: Agent cleanup
```

**State Recovery Pattern:**

```python
# From SandboxToolsBase._ensure_sandbox
if self._sandbox.state in [SandboxState.ARCHIVED, SandboxState.STOPPED]:
    logger.info(f"Sandbox is in {self._sandbox.state} state. Starting...")
    daytona.start(self._sandbox)
    start_supervisord_session(self._sandbox)
```

This ensures sandbox tools work reliably even if the Daytona platform stops or archives the sandbox between operations.

**Sources:** [app/daytona/tool_base.py:71-116]()

### Singleton Pattern for URLs

To avoid spam in console output, sandbox URLs are printed only once using a class variable:

```python
# Class variable shared across all instances
_urls_printed: ClassVar[bool] = False

# In _ensure_sandbox:
if not SandboxToolsBase._urls_printed:
    vnc_url = self._sandbox.get_preview_link(6080).url
    website_url = self._sandbox.get_preview_link(8080).url
    print(f"VNC URL: {vnc_url}")
    print(f"Website URL: {website_url}")
    SandboxToolsBase._urls_printed = True
```

**Sources:** [app/daytona/tool_base.py:54-95]()

### Daytona Configuration

The sandbox integration uses centralized configuration through the Config singleton:

```python
# From tool_base.py initialization
daytona_settings = config.daytona
daytona_config = DaytonaConfig(
    api_key=daytona_settings.daytona_api_key,
    server_url=daytona_settings.daytona_server_url,
    target=daytona_settings.daytona_target,
)
daytona = Daytona(daytona_config)
```

**Configuration Table:**

| Setting | Purpose | Default |
|---------|---------|---------|
| `daytona_api_key` | Authentication token | Required |
| `daytona_server_url` | API endpoint | `https://app.daytona.io/api` |
| `daytona_target` | Region (us/eu) | `us` |
| `sandbox_image_name` | Docker image | `whitezxj/sandbox:0.1.0` |
| `VNC_password` | VNC access password | `123456` |

**Sources:** [app/daytona/tool_base.py:15-22](), [app/daytona/README.md:14-32]()

---

## Cross-Language Integration Pattern

OpenManus implements cross-language integration to leverage specialized libraries in other ecosystems. The primary example is the data visualization pipeline that bridges Python and TypeScript/Node.js.

### Python-TypeScript Bridge Architecture

```mermaid
graph TB
    subgraph "Python Process"
        Agent["DataAnalysis Agent"]
        DataViz["DataVisualization Tool"]
        LLM["LLM<br/>(Python config)"]
    end
    
    subgraph "Subprocess Communication"
        Stdin["stdin pipe<br/>JSON params"]
        Stdout["stdout pipe<br/>JSON result"]
        Stderr["stderr pipe<br/>Error logging"]
    end
    
    subgraph "Node.js Process"
        TSNode["ts-node"]
        ChartVisualize["chartVisualize.ts"]
        VMind["VMind Library<br/>AI chart generation"]
        VChart["VChart Library<br/>Chart rendering"]
        Puppeteer["Puppeteer<br/>PNG generation"]
        LLM2["OpenAI API<br/>(TypeScript calls)"]
    end
    
    subgraph "File System"
        InputCSV["CSV data files"]
        InputJSON["JSON metadata"]
        OutputSpec["spec.json"]
        OutputPNG["chart.png/html"]
        OutputMD["insights.md"]
    end
    
    Agent --> DataViz
    DataViz --> LLM
    DataViz --> Stdin
    Stdin --> TSNode
    TSNode --> ChartVisualize
    ChartVisualize --> VMind
    VMind --> LLM2
    VMind --> VChart
    VChart --> Puppeteer
    ChartVisualize --> Stdout
    ChartVisualize --> Stderr
    Stdout --> DataViz
    
    ChartVisualize -.->|"reads"| InputCSV
    ChartVisualize -.->|"reads"| InputJSON
    ChartVisualize -.->|"writes"| OutputSpec
    ChartVisualize -.->|"writes"| OutputPNG
    ChartVisualize -.->|"writes"| OutputMD
```

**Sources:** [app/tool/chart_visualization/data_visualization.py:1-264](), [app/tool/chart_visualization/src/chartVisualize.ts:1-373]()

### Subprocess Communication Protocol

The Python side spawns a Node.js subprocess and communicates via JSON over stdin/stdout:

**Python Invocation:**

```python
# From DataVisualization.invoke_vmind
process = await asyncio.create_subprocess_exec(
    "npx", "ts-node", "src/chartVisualize.ts",
    stdin=asyncio.subprocess.PIPE,
    stdout=asyncio.subprocess.PIPE,
    stderr=asyncio.subprocess.PIPE,
    cwd=os.path.dirname(__file__),
)

input_json = json.dumps(vmind_params, ensure_ascii=False).encode("utf-8")
stdout, stderr = await process.communicate(input_json)
```

**TypeScript Reception:**

```typescript
// From chartVisualize.ts:executeVMind
const input = await readStdin();
const inputData = JSON.parse(input);
// Process and return JSON result
console.log(JSON.stringify(res));
```

**Sources:** [app/tool/chart_visualization/data_visualization.py:217-263](), [app/tool/chart_visualization/src/chartVisualize.ts:118-125](), [app/tool/chart_visualization/src/chartVisualize.ts:324-372]()

### Parameter Schema

The subprocess receives a comprehensive JSON object:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `llm_config` | Object | LLM credentials for VMind |
| `user_prompt` | String | Chart description |
| `dataset` | Array | CSV data as JSON records |
| `file_name` | String | Output filename |
| `output_type` | Enum | "png" or "html" |
| `task_type` | Enum | "visualization" or "insight" |
| `insights_id` | Array | Insight indices to apply |
| `directory` | String | Workspace path |
| `language` | Enum | "en" or "zh" |

**Sources:** [app/tool/chart_visualization/data_visualization.py:227-242](), [app/tool/chart_visualization/src/chartVisualize.ts:324-369]()

### Dual LLM Usage Pattern

This pattern uniquely uses two separate LLM instances:

1. **Python LLM:** Used by DataAnalysis agent for task planning and data processing
2. **TypeScript LLM:** Used by VMind library for intelligent chart generation

```python
# Python side - agent's LLM
self.llm = LLM(config_name=self.name.lower())

# Passed to TypeScript subprocess
llm_config = {
    "base_url": self.llm.base_url,
    "model": self.llm.model,
    "api_key": self.llm.api_key,
}
```

```typescript
// TypeScript side - VMind's LLM
const vmind = new VMind({
  url: `${baseUrl}/chat/completions`,
  model,
  headers: {
    "api-key": apiKey,
    Authorization: `Bearer ${apiKey}`,
  },
});
```

**Sources:** [app/tool/chart_visualization/data_visualization.py:51-58](), [app/tool/chart_visualization/data_visualization.py:227-231](), [app/tool/chart_visualization/src/chartVisualize.ts:342-349]()

### Multi-Stage Pipeline

The data visualization integration is organized as a three-stage pipeline:

```mermaid
graph LR
    Stage1["Stage 1:<br/>VisualizationPrepare<br/>(Python)"] --> Stage2["Stage 2:<br/>DataVisualization<br/>(Python → TypeScript)"]
    Stage2 --> Stage3["Stage 3:<br/>chartVisualize.ts<br/>(TypeScript)"]
    
    Stage1 -.->|"Outputs"| CSV["CSV files<br/>JSON metadata"]
    CSV -.->|"Input to"| Stage2
    Stage2 -.->|"Spawns"| Stage3
    Stage3 -.->|"Outputs"| Charts["PNG/HTML charts<br/>spec.json<br/>insights.md"]
```

**Stage Responsibilities:**

| Stage | Tool | Language | Purpose |
|-------|------|----------|---------|
| 1 | `VisualizationPrepare` | Python | Data loading, cleaning, CSV/JSON generation |
| 2 | `DataVisualization` | Python | Orchestration, subprocess management |
| 3 | `chartVisualize.ts` | TypeScript | VMind/VChart execution, rendering |

**Sources:** [app/tool/chart_visualization/chart_prepare.py:1-39](), [app/tool/chart_visualization/data_visualization.py:15-216](), [app/tool/chart_visualization/src/chartVisualize.ts:172-286]()

---

## Tool Proxy Pattern

The tool proxy pattern is a general abstraction used throughout OpenManus to make remote or external tools appear as local `BaseTool` instances. This pattern enables consistent tool execution regardless of the underlying implementation.

### Pattern Structure

```mermaid
classDiagram
    class BaseTool {
        <<abstract>>
        +name: str
        +description: str
        +parameters: dict
        +execute(**kwargs) ToolResult
        +to_param() dict
    }
    
    class MCPClientTool {
        +session: ClientSession
        +server_id: str
        +original_name: str
        +execute(**kwargs) ToolResult
    }
    
    class ToolCollection {
        +tools: tuple
        +tool_map: dict
        +execute(name, tool_input) ToolResult
        +add_tool(tool) self
    }
    
    class RemoteMCPServer {
        <<external>>
    }
    
    BaseTool <|-- MCPClientTool
    ToolCollection --> BaseTool
    MCPClientTool ..> RemoteMCPServer: delegates to
```

**Sources:** [app/tool/base.py]() (referenced in BaseTool), [app/tool/mcp.py:14-34](), [app/tool/tool_collection.py:9-72]()

### Delegation Pattern

The proxy pattern implements delegation rather than inheritance for external tools:

**Standard Tool Pattern:**
```python
class StandardTool(BaseTool):
    async def execute(self, **kwargs):
        # Direct implementation
        result = perform_local_operation(**kwargs)
        return ToolResult(output=result)
```

**Proxy Tool Pattern:**
```python
class MCPClientTool(BaseTool):
    session: ClientSession
    
    async def execute(self, **kwargs):
        # Delegate to remote server
        result = await self.session.call_tool(self.original_name, kwargs)
        return ToolResult(output=extract_content(result))
```

**Sources:** [app/tool/mcp.py:21-34]()

### Transparent Integration

From the agent's perspective, all tools look identical:

```python
# Agent code - no difference between local and remote tools
result = await self.available_tools.execute(
    name="mcp_server1_bash",  # Could be local or remote
    tool_input={"command": "ls -la"}
)
```

This transparency is achieved through:
1. **Uniform Interface:** All tools implement `BaseTool.execute()`
2. **Consistent Results:** All return `ToolResult` objects
3. **Collection Management:** `ToolCollection` treats all tools identically

**Sources:** [app/tool/tool_collection.py:25-35]()

---

## Integration Best Practices

### Error Handling

All integration patterns implement consistent error handling:

```python
# MCP Client pattern
try:
    result = await self.session.call_tool(self.original_name, kwargs)
    return ToolResult(output=content_str)
except Exception as e:
    return ToolResult(error=f"Error executing tool: {str(e)}")
```

```python
# Subprocess pattern
try:
    stdout, stderr = await process.communicate(input_json)
    if process.returncode == 0:
        return json.loads(stdout_str)
    else:
        return {"error": f"Node.js Error: {stderr_str}"}
except Exception as e:
    return {"error": f"Subprocess Error: {str(e)}"}
```

**Sources:** [app/tool/mcp.py:26-34](), [app/tool/chart_visualization/data_visualization.py:254-263]()

### Resource Cleanup

All integration patterns implement cleanup in entry points:

```python
# From main.py
async def main():
    agent = await Manus.create()
    try:
        await agent.run(prompt)
    finally:
        await agent.cleanup()
```

```python
# From MCPClients.disconnect
async def disconnect(self, server_id: str = "") -> None:
    if exit_stack:
        await exit_stack.aclose()
    self.sessions.pop(server_id, None)
    self.exit_stacks.pop(server_id, None)
```

**Sources:** [main.py:8-36](), [app/tool/mcp.py:155-194]()

### Configuration Patterns

All integrations use the centralized `config` singleton:

```python
# MCP configuration
from app.config import config
server_reference = config.mcp_config.server_reference

# Daytona configuration
daytona_settings = config.daytona
daytona_config = DaytonaConfig(
    api_key=daytona_settings.daytona_api_key,
    server_url=daytona_settings.daytona_server_url,
)

# Visualization configuration
directory = str(config.workspace_root)
```

**Sources:** [run_mcp.py:15-16](), [app/daytona/tool_base.py:16-22](), [app/tool/chart_visualization/data_visualization.py:240]()