<!-- source: DeepWiki mcp.deepwiki.com · repo cyberkaida/reverse-engineering-assistant · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPER.md](DEVELOPER.md)
- [ghidra-assistant/gext-build](ghidra-assistant/gext-build)
- [ghidra-assistant/src/main/java/reva/RevaPlugin.java](ghidra-assistant/src/main/java/reva/RevaPlugin.java)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py](reverse-engineering-assistant/reverse_engineering_assistant/assistant.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py](reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py)

</details>



This document provides a comprehensive overview of the Reverse Engineering Assistant (ReVa) system architecture, detailing the core components, their interactions, and the system's structural design. For information about installing and configuring ReVa, see [Installation and Setup](#1.1). For information about basic usage patterns, see [Basic Usage](#1.2).

## High-Level Architecture

ReVa uses a distributed architecture consisting of three main components that communicate via gRPC:

**Architecture Overview Diagram**
```mermaid
graph TD
    User(("User")) --> |"interacts with"| RC["reva-chat"]
    User --> |"interacts with"| GE["Ghidra UI"]
    
    subgraph "Ghidra Process"
      GE --> |"invokes"| RP["RevaPlugin"]
      RP --> |"launches"| RS["reva-server"]
      RP <--> |"gRPC bidirectional"| RS
    end
    
    RC <--> |"gRPC"| RS
    
    subgraph "reva-server"
      RS --> REA["ReverseEngineeringAssistant"]
      REA --> |"uses"| LLM["LLM Provider"]
      LLM --> OpenAI["OpenAI API"]
      LLM --> Ollama["Ollama Local LLM"]
      REA --> |"uses"| Tools["RE Tools"]
      Tools --> GhidraTools["Ghidra Integration Tools"]
      Tools --> UtilityTools["Utility Tools"]
      REA --> Memory["RevaMemory"]
    end
    
    GE --> |"displays"| ActionLog["ReVa Action Log"]
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:245-299](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:66-160](), [DEVELOPER.md:8-30]()

### Component Responsibilities

1. **Ghidra Extension (RevaPlugin)** - Integrates with Ghidra to provide:
   - User interface hooks for invoking ReVa
   - gRPC services that allow ReVa to control Ghidra
   - Management of ReVa actions requiring user confirmation
   - Lifecycle management of the reva-server process

2. **reva-server** - AI-powered assistant that:
   - Hosts the ReverseEngineeringAssistant core
   - Interfaces with LLM providers (OpenAI or Ollama)
   - Provides tools for analyzing and manipulating binary code
   - Maintains conversation context and memory

3. **reva-chat** - Command-line interface that:
   - Discovers and connects to running ReVa instances
   - Provides a chat interface for interacting with ReVa
   - Displays responses from the AI assistant

Sources: [DEVELOPER.md:8-30](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:3-6]()

## Component Architecture

### ReverseEngineeringAssistant Core

The ReverseEngineeringAssistant class is the heart of ReVa, managing AI interactions and tool execution:

**ReverseEngineeringAssistant Architecture**
```mermaid
graph TD
    REA["ReverseEngineeringAssistant"] --> |"creates"| LangGraph["MessageGraph (LangGraph)"]
    REA --> |"uses"| RM["RevaModel (LLM wrapper)"]
    REA --> |"manages"| Project["AssistantProject"]
    
    LangGraph --> |"contains"| AgentNode["Agent Node (LLM)"]
    LangGraph --> |"contains"| ToolNode["Tool Node (execute tools)"]
    
    AgentNode --> |"uses"| RM
    ToolNode --> |"executes"| Tools["RevaTool instances"]
    
    RM --> |"contains"| OAILLM["OpenAI LLM"]
    RM --> |"contains"| OllamaLLM["Ollama LLM"]
    
    Tools --> RD["RevaDecompilation"]
    Tools --> RSymbols["RevaGetSymbols/RevaSetSymbolName"]
    Tools --> RCursor["RevaGetCursor"]
    Tools --> RData["RevaData"]
    Tools --> RCref["RevaCrossReferenceTool"]
    Tools --> RComment["RevaSetComment"]
    Tools --> RBookmarks["RevaBookmarks"]
    
    Project --> |"manages"| Documents["AssistantDocument"]
    Documents --> DecompFn["DecompiledFunctionDocument"]
    Documents --> CrossRef["CrossReferenceDocument"] 
    Documents --> String["StringDocument"]
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:245-396](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py:1-17]()

### Ghidra Integration (RevaPlugin)

The RevaPlugin class manages Ghidra integration and provides the bidirectional communication channel:

**RevaPlugin Architecture**
```mermaid
graph TD
    RP["RevaPlugin"] --> |"starts"| ServerHandle["gRPC Server"]
    RP --> |"launches"| InferenceTask["reva-server Process"]
    RP --> |"manages"| ActionTable["RevaActionTableComponentProvider"]
    RP --> |"registers"| Handlers["gRPC Service Handlers"]
    
    Handlers --> H1["RevaHandshake"]
    Handlers --> H2["RevaDecompilation"]
    Handlers --> H3["RevaSymbol"]
    Handlers --> H4["RevaComment"]
    Handlers --> H5["RevaGetCursor"]
    Handlers --> H6["RevaHeartbeat"]
    Handlers --> H7["RevaData"]
    Handlers --> H8["RevaReferences"]
    Handlers --> H9["RevaBookmarks"]
    
    RP --> |"provides"| Actions["UI Actions"]
    Actions --> A1["Examine Here"]
    Actions --> A2["Rename Symbol"]
    Actions --> A3["Rename Variable"]
    Actions --> A4["Retype Variable"]
    
    RP --> |"creates"| ConnectionInfo["Connection Info File"]
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:66-635]()

## Communication Architecture

ReVa uses gRPC for efficient, typed communication between components. The protocol definitions establish a set of services that enable bidirectional interaction:

**gRPC Services Architecture**
```mermaid
graph LR
    subgraph "Client Components"
        RC["reva-chat"]
        GhidraExt["Ghidra Extension (RevaPlugin)"]
    end
    
    subgraph "Server Components"
        RevaServer["reva-server"]
        
        subgraph "gRPC Services"
            RCS["RevaChatService"]
            RDS["RevaDecompilationService"]
            RSS["RevaSymbolService"]
            RCMS["RevaCommentService"]
            RCUS["RevaCursorService"]
            RRS["RevaReferenceService"]
            RBS["RevaBookmarkService"]
            RDAS["RevaDataService"]
            RHS["RevaHeartbeatService"]
            RHAS["RevaHandshakeService"]
        end
        
        subgraph "Core Components"
            REA["ReverseEngineeringAssistant"]
            LG["LangGraph Execution Engine"]
            LLM["Language Models (OpenAI/Ollama)"]
        end
    end
    
    RC -- "Uses RevaChatService" --> RevaServer
    GhidraExt -- "Provides tool services" --> RevaServer
    RevaServer -- "Calls tool services" --> GhidraExt
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:276-285](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:73-107]()

## Tool System Architecture

The tool system is central to ReVa's ability to interact with and manipulate binary code:

**Tool System Architecture**
```mermaid
graph TD
    subgraph "Tool Registration"
        TD["@register_tool Decorator"]
        TL["_reva_tool_list"]
        TC["Tool Classes"]
    end
    
    subgraph "Tool Initialization"
        REA["ReverseEngineeringAssistant"]
        TI["Tool Instances"]
        BT["BaseTool Instances"]
    end
    
    subgraph "Tool Execution"
        LLM["LLM"]
        AG["Agent"]
        TN["ToolNode"]
    end
    
    TC -->|"decorated with"| TD
    TD -->|"adds to"| TL
    TL -->|"used to create"| TI
    REA -->|"instantiates"| TI
    TI -->|"provides"| BT
    BT -->|"registered with"| AG
    AG -->|"invokes"| TN
    TN -->|"executes"| BT
    LLM -->|"controls"| AG
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:66-142](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py:1-17]()

## Execution Flow

The following sequence diagram illustrates how ReVa processes a typical query:

**Query Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant Ghidra as "Ghidra UI"
    participant Plugin as "RevaPlugin"
    participant Server as "reva-server"
    participant Assistant as "ReverseEngineeringAssistant"
    participant LLM as "Language Model"
    
    User->>Ghidra: Invoke ReVa action
    Ghidra->>Plugin: Process action
    Plugin->>Server: Send gRPC request (revaChat)
    Server->>Assistant: Forward request (query)
    
    Assistant->>LLM: Generate response/plan
    LLM-->>Assistant: Return response with tool calls
    
    loop For each tool needed
        Assistant->>Server: Execute tool via gRPC
        Server->>Plugin: Request tool execution
        Plugin-->>Server: Return tool result
        Server-->>Assistant: Return result to assistant
        Assistant->>LLM: Process tool result
        LLM-->>Assistant: Updated response/plan
    end
    
    Assistant-->>Server: Final response
    Server-->>Plugin: Return response
    
    alt Requires user confirmation
        Plugin->>Ghidra: Create RevaAction
        Ghidra->>User: Request confirmation
        User-->>Ghidra: Accept/Reject
        Ghidra-->>Plugin: User decision
    end
    
    Plugin-->>Ghidra: Update UI
    Ghidra-->>User: Display result
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:555-622](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:386-476]()

## Initialization Process

When Ghidra loads, the following sequence initializes the ReVa system:

**Initialization Sequence**
```mermaid
sequenceDiagram
    participant Ghidra
    participant Plugin as "RevaPlugin"
    participant Server as "reva-server"
    
    Ghidra->>Plugin: Load plugin
    
    Plugin->>Plugin: Find available port
    Plugin->>Plugin: Create gRPC server
    Plugin->>Plugin: Register service handlers
    Plugin->>Plugin: Start gRPC server
    
    Plugin->>Plugin: Save connection info to ~/.reva/
    
    Plugin->>Server: Launch reva-server process
    Note over Server: Process starts
    Server->>Server: Initialize gRPC server
    Server->>Plugin: Handshake request
    Plugin->>Server: Register inference server
    
    Note over Plugin,Server: System fully initialized and connected
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:269-320](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:114-159]()

## LLM Integration

ReVa supports multiple language model providers, which are configured through the Ghidra extension:

| Provider | Configuration Options | Description |
|----------|----------------------|-------------|
| OpenAI   | - Model name (e.g., gpt-4o)<br>- API key | Cloud-based LLMs with high capability but requiring an API key |
| Ollama   | - Model name (e.g., llama3)<br>- Server URL | Locally-hosted open-source LLMs that run on the user's machine |

The LLM configuration is passed from the Ghidra extension to the reva-server during initialization, and can be overridden during chat requests to dynamically change models without restarting.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:107-120](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:568-582](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:120-151]()

## LangGraph Execution Engine

ReVa uses LangGraph to manage complex reasoning chains with the language model:

**LangGraph Architecture**
```mermaid
graph TD
    QE["query_engine (CompiledGraph)"] --> WF["workflow (MessageGraph)"]
    WF --> AN["agent node (LLM with tools)"]
    WF --> TN["action node (ToolNode)"]
    
    AN -->|"if tool call needed"| TN
    TN -->|"after tool execution"| AN
    AN -->|"if no tool call needed"| END["END (final response)"]
    
    subgraph "Retry Logic"
        RP["retry_policy"]
        RP -->|"handles"| VE["ValidationError"]
        RP -->|"handles"| JE["JSONDecodeError"]
        RP -->|"handles"| RTE["RevaToolException"]
    end
    
    QE -->|"uses"| RP
```

The LangGraph execution engine enables ReVa to:
1. Maintain state across multiple reasoning steps
2. Execute tools as needed based on LLM decisions
3. Retry operations when tools encounter errors
4. Stream intermediate thought processes to the user

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:337-381]()

## Project and Memory Management

ReVa organizes its work around projects and maintains memory of interactions:

**Memory Architecture**
```mermaid
graph TD
    REA["ReverseEngineeringAssistant"] -->|"uses"| AP["AssistantProject"]
    REA -->|"uses"| RM["RevaMemory"]
    
    AP -->|"stores at"| PP["project_path"]
    PP -->|"contains"| DF["Documents (decompiled functions, etc.)"]
    
    RM -->|"saves to"| HF["history_file (JSON)"]
    HF -->|"contains"| MS["Messages"]
    
    MS -->|"includes"| HM["HumanMessage"]
    MS -->|"includes"| AM["AIMessage"]
    MS -->|"includes"| TM["ToolMessage"]
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:151-186]()

## Summary

ReVa's architecture follows a distributed, tool-driven approach:
1. The Ghidra extension provides the RE tool integration and UI hooks
2. The reva-server hosts the AI assistant and LLM integration
3. The tool system enables the AI to perform concrete actions in Ghidra
4. gRPC enables efficient communication between components
5. LangGraph manages complex reasoning chains with the LLM

This architecture enables ReVa to provide intelligent assistance for reverse engineering tasks by combining the power of modern language models with direct integration into reverse engineering tools.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java](), [DEVELOPER.md]()

---

