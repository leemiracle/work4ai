<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 8 Tools Framework · fetched 2026-11-19 -->

# Tools Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/ftester/mocks/tools.go](backend/cmd/ftester/mocks/tools.go)
- [backend/cmd/installer/processor/docker.go](backend/cmd/installer/processor/docker.go)
- [backend/cmd/installer/wizard/models/docker_form.go](backend/cmd/installer/wizard/models/docker_form.go)
- [backend/docs/docker.md](backend/docs/docker.md)
- [backend/pkg/controller/assistant.go](backend/pkg/controller/assistant.go)
- [backend/pkg/controller/flow.go](backend/pkg/controller/flow.go)
- [backend/pkg/docker/client.go](backend/pkg/docker/client.go)
- [backend/pkg/docker/client_test.go](backend/pkg/docker/client_test.go)
- [backend/pkg/tools/registry.go](backend/pkg/tools/registry.go)
- [backend/pkg/tools/terminal.go](backend/pkg/tools/terminal.go)
- [backend/pkg/tools/terminal_test.go](backend/pkg/tools/terminal_test.go)
- [backend/pkg/tools/tools.go](backend/pkg/tools/tools.go)

</details>



The Tools Framework provides a comprehensive system for executing and managing various tools within PentAGI's AI agent workflows. It serves as the execution layer that bridges AI agent requests with concrete system operations, including terminal commands, file operations, web browsing, search engines, and inter-agent communication. The framework handles tool registration, execution contexts, Docker integration, logging, and result management across different agent types and execution environments.

For information about agent orchestration and flow management, see [Flow & Task Management](#6). For AI agent implementations that use these tools, see [AI Agent System](#7).

## Core Architecture

The Tools Framework is built around several key interfaces and implementations that provide a flexible and extensible tool execution system. The system distinguishes between built-in tools (like terminal) and external functions provided via API [backend/pkg/tools/tools.go:39-43]().

### Tool Execution Architecture

This diagram illustrates how the various agent types interface with the core `flowToolsExecutor` to access specialized tool categories.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AgentPrimary["Primary Agent"]
        AgentAssistant["Assistant Agent"] 
        AgentCoder["Coder Agent"]
        AgentSearcher["Searcher Agent"]
        AgentInstaller["Installer Agent"]
        AgentPentester["Pentester Agent"]
    end
    
    subgraph "Code Entity Space"
        FTE["tools.flowToolsExecutor"]
        CTE["tools.ContextToolsExecutor"]
        CE["tools.customExecutor"]
        
        subgraph "Tool Categories"
            ET["EnvironmentTools<br/>terminal, file"]
            SNT["SearchNetworkTools<br/>browser, google, tavily, firecrawl"]
            SVT["SearchVectorDbTools<br/>search_in_memory, search_guide"]
            AT["AgentTools<br/>maintenance, coder, pentester"]
            BT["BarrierTools<br/>done, ask"]
        end
        
        DC["docker.DockerClient"]
        PGV["pgvector.Store"]
        DB["database.Querier"]
    end
    
    AgentPrimary --> FTE
    AgentAssistant --> FTE
    AgentCoder --> FTE
    AgentSearcher --> FTE
    AgentInstaller --> FTE
    AgentPentester --> FTE
    
    FTE --> CTE
    CTE --> CE
    
    CE --> ET
    CE --> SNT
    CE --> SVT
    CE --> AT
    CE --> BT
    
    ET --> DC
    SVT --> PGV
    AT --> DB
```

Sources: [backend/pkg/tools/tools.go:166-189](), [backend/pkg/tools/tools.go:194-203](), [backend/pkg/tools/registry.go:98-141]()

### Core Interfaces and Types

The framework defines several key interfaces that establish the tool execution contract, separating the execution logic from the logging and observability providers.

```mermaid
graph LR
    subgraph "Code Entity Space"
        T["tools.Tool<br/>Handle(ctx, name, args)<br/>IsAvailable()"]
        CTE["tools.ContextToolsExecutor<br/>Tools() Execute()<br/>IsBarrierFunction()"]
        EH["tools.ExecutorHandler<br/>func(ctx, name, args)"]
        SH["tools.SummarizeHandler<br/>func(ctx, result)"]
        SP["tools.ScreenshotProvider<br/>PutScreenshot()"]
        ALP["tools.AgentLogProvider<br/>PutLog()"]
        SLP["tools.SearchLogProvider<br/>PutLog()"]
        VSLP["tools.VectorStoreLogProvider<br/>PutLog()"]
        TLP["tools.TermLogProvider<br/>PutMsg()"]
        TCLP["tools.ToolCallLogProvider<br/>PutLog()"]
    end
    
    T --> EH
    CTE --> T
    CTE --> SP
    CTE --> ALP
    CTE --> SLP
    CTE --> VSLP
    CTE --> TLP
    CTE --> TCLP
```

Sources: [backend/pkg/tools/tools.go:36-38](), [backend/pkg/tools/tools.go:76-160]()

## Tool Execution Flow

The tool execution process follows a structured flow from agent request to result delivery, with comprehensive logging and context management.

### Execution Flow Diagram

This diagram bridges the Natural Language space (Agent intent) to the Code Entity space (Specific handlers and Docker calls).

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant FTE as "tools.flowToolsExecutor"
    participant CTE as "tools.ContextToolsExecutor"
    participant Tool as "tools.Tool"
    participant Docker as "docker.DockerClient"
    participant DB as "database.Querier"
    
    Agent->>FTE: "GetAssistantExecutor(cfg)"
    FTE->>CTE: "customExecutor instance"
    Agent->>CTE: "Execute(streamID, name, obsName, thinking, args)"
    
    Note over CTE, Tool: "Tool.Handle(ctx, name, args)"
    
    alt Environment Tool (Terminal/File)
        Tool->>Docker: "ContainerExecCreate(ctx, containerName, opts)"
        Tool->>Docker: "ContainerExecAttach(ctx, execID, opts)"
        Docker-->>Tool: "HijackedResponse (Stdout/Stderr)"
    else Search Tool (Google/Tavily/Firecrawl)
        Tool->>External: "HTTP API Call"
        External-->>Tool: "JSON Results"
    else Agent Tool (Delegation)
        Tool->>Agent: "Invoke ExecutorHandler"
        Agent-->>Tool: "Sub-agent Result"
    end
    
    Tool-->>CTE: "Result String"
    CTE->>DB: "UpdateMsgResult(msgID, streamID, result)"
    CTE-->>Agent: "Final Tool Output"
```

Sources: [backend/pkg/tools/tools.go:166-189](), [backend/pkg/tools/terminal.go:125-194](), [backend/pkg/tools/terminal.go:196-217](), [backend/pkg/tools/tools.go:102-107]()

### Tool Registry and Type System

The framework categorizes tools into distinct types based on their execution characteristics using a `toolsTypeMapping` [backend/pkg/tools/registry.go:98-141](). The `Tool` interface requires an `IsAvailable()` check, allowing the system to skip tools if their required dependencies or API keys are missing [backend/pkg/tools/tools.go:78]().

| Tool Type | Purpose | Key Interface/Struct |
|-----------|---------|----------------------|
| **Environment** | System command execution and file operations via `DockerClient` | `terminal` [backend/pkg/tools/terminal.go:48-58]() |
| **Search Network** | Web search and content retrieval (Google, Tavily, Firecrawl) | `SearchLogProvider` [backend/pkg/tools/tools.go:110-121]() |
| **Search Vector DB** | `pgvector` operations for semantic memory | `VectorStoreLogProvider` [backend/pkg/tools/tools.go:135-147]() |
| **Agent** | Inter-agent communication and delegation | `ExecutorHandler` [backend/pkg/tools/tools.go:36]() |
| **Barrier** | Flow control and direct user interaction | `IsBarrierFunction` [backend/pkg/tools/tools.go:198]() |

Sources: [backend/pkg/tools/tools.go:76-79](), [backend/pkg/tools/registry.go:56-88](), [backend/pkg/tools/registry.go:98-141]()

## Sub-Topic Overview

The Tools Framework is further detailed in the following child pages:

### [Tool Orchestration System](#8.1)
Covers the `flowToolsExecutor` [backend/pkg/tools/tools.go:166-189]() and `ContextToolsExecutor` [backend/pkg/tools/tools.go:194-203]() implementations. It explains how tools are initialized per-flow, how per-agent configurations restrict tool access, and how the custom executor handles the routing of tool calls.
For details, see [Tool Orchestration System](#8.1).

### [Execution Environment Tools](#8.2)
Documents the `terminal` and `file` tools. This includes the `TerminalAction` and `FileAction` structures, the use of `docker.DockerClient` [backend/pkg/docker/client.go:95-111]() for command execution, and the handling of interactive vs. batch commands using the `Detach` parameter [backend/pkg/tools/terminal.go:199]().
For details, see [Execution Environment Tools](#8.2).

### [Web & Browser Tools](#8.3)
Explains the `browser` tool and its various scraping modes. It details how agents fetch content and interact with web resources during an engagement, utilizing dual-scraper architecture for public and private network access.
For details, see [Web & Browser Tools](#8.3).

### [Search & Discovery Tools](#8.4)
Documents the integration with external search providers like Google, DuckDuckGo, Tavily, Perplexity, and Firecrawl [backend/pkg/tools/registry.go:24-30](). It covers the `SearchLogProvider` [backend/pkg/tools/tools.go:110-121]() and how search results are formatted for agent consumption.
For details, see [Search & Discovery Tools](#8.4).

### [Tool Logging & Observability](#8.5)
Explains the various log providers such as `AgentLogProvider` [backend/pkg/tools/tools.go:85-92](), `TermLogProvider` [backend/pkg/tools/tools.go:123-133](), and `VectorStoreLogProvider` [backend/pkg/tools/tools.go:135-147]() that capture the inputs and outputs of every tool call. This section also details how tool executions are traced via Langfuse [backend/pkg/tools/terminal.go:101-123]().
For details, see [Tool Logging & Observability](#8.5).

## Tool Arguments and Schema

The framework uses Go structs with `jsonschema` tags to define the interface for AI agents. This ensures that the LLM receives precise instructions on how to call each tool via `registryDefinitions` [backend/pkg/tools/registry.go:174-190]().

| Struct | Purpose | Code Reference |
|--------|---------|----------------|
| `TerminalAction` | Defines how to run commands in Docker | [backend/pkg/tools/registry.go:179]() |
| `FileAction` | Defines file read/write/edit operations | [backend/pkg/tools/registry.go:183]() |
| `ReportResultToolName` | Defines final output structure for completed reports | [backend/pkg/tools/registry.go:189]() |

Sources: [backend/pkg/tools/registry.go:172-190]()

---

