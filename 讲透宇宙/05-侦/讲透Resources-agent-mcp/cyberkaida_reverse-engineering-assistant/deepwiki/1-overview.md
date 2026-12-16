<!-- source: DeepWiki mcp.deepwiki.com · repo cyberkaida/reverse-engineering-assistant · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPER.md](DEVELOPER.md)
- [README.md](README.md)
- [ghidra-assistant/README.md](ghidra-assistant/README.md)
- [ghidra-assistant/gext-build](ghidra-assistant/gext-build)
- [ghidra-assistant/lib/protoc-4.26.1.pom](ghidra-assistant/lib/protoc-4.26.1.pom)
- [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py](reverse-engineering-assistant/reverse_engineering_assistant/assistant.py)

</details>



The Reverse Engineering Assistant (ReVa) is an AI-powered tool designed to help reverse engineers analyze and understand binary code. ReVa integrates with reverse engineering tools (currently Ghidra) and leverages large language models (LLMs) to automate routine tasks, provide explanations, and suggest improvements to the codebase being analyzed.

This document provides a high-level overview of ReVa's architecture, key components, and capabilities. For installation instructions, see [Installation and Setup](#1.1), and for usage guidance, see [Basic Usage](#1.2).

## Purpose and Scope

ReVa is designed with a tool-driven approach, providing the LLM with specialized tools to perform specific reverse engineering tasks, similar to how reverse engineering environments provide tools to human analysts. It combines these tools with chain-of-reasoning techniques to enable the LLM to complete complex reverse engineering tasks.

Key capabilities include:
- Analyzing and explaining decompiled code
- Renaming variables and functions with descriptive names
- Setting informative comments
- Identifying program structure and relationships
- Answering general reverse engineering questions

Sources: [README.md:5-10](), [assistant.py:245-257]()

## System Architecture

ReVa consists of three main components that work together:

1. **RE Tool Extension** - Currently implemented for Ghidra, providing UI integration and API access
2. **reva-server** - Core assistant that integrates with LLMs and implements the tool system
3. **reva-chat** - Command-line interface for interacting with the assistant

```mermaid
flowchart TB
    subgraph "User Interaction Layer"
        User["User"]
        RevaChat["reva-chat CLI"]
        GhidraUI["Ghidra UI"]
    end

    subgraph "RE Tool Process"
        GhidraExt["RevaPlugin"]
        ActionLog["ReVa Action Log"]
    end

    subgraph "AI Assistant Layer"
        RevaServer["reva-server"]
        REA["ReverseEngineeringAssistant"]
        LLMProvider["LLM Provider"]
        Tools["RE Tools"]
        Memory["RevaMemory"]
    end

    User -- "Sends queries" --> RevaChat
    User -- "Interacts with" --> GhidraUI
    RevaChat -- "gRPC" --> RevaServer
    GhidraExt -- "Launches" --> RevaServer
    GhidraExt <--> |"gRPC"| RevaServer
    GhidraUI -- "Actions" --> GhidraExt
    GhidraExt -- "Displays" --> ActionLog
    User -- "Accepts/Rejects" --> ActionLog
    
    RevaServer --> REA
    REA --> LLMProvider
    REA --> Tools
    REA --> Memory
    
    LLMProvider --> OpenAI["OpenAI API"]
    LLMProvider --> Ollama["Ollama"]
```

Sources: [DEVELOPER.md:9-16](), [README.md:87-97]()

## Communication Flow

ReVa uses a bi-directional communication pattern where:

1. The Ghidra extension starts `reva-server` when it initializes
2. User sends a query through `reva-chat` or Ghidra UI
3. Query is processed by `ReverseEngineeringAssistant` and sent to the LLM
4. LLM generates a plan and calls appropriate tools
5. Tools execute operations (potentially asking for user confirmation)
6. Results are returned to the user

```mermaid
sequenceDiagram
    participant User
    participant RevaChat as "reva-chat"
    participant GhidraUI as "Ghidra UI"
    participant Plugin as "RevaPlugin"
    participant Server as "reva-server"
    participant LLM as "Language Model"
    
    User->>GhidraUI: Start Ghidra
    GhidraUI->>Plugin: Initialize plugin
    Plugin->>Server: Launch reva-server
    User->>RevaChat: Open chat session
    RevaChat->>Server: Connect to server
    
    User->>RevaChat: Send query
    RevaChat->>Server: Forward query
    Server->>LLM: Generate response/plan
    
    loop For each tool operation
        LLM->>Server: Request tool execution
        alt Tool requires Ghidra access
            Server->>Plugin: Send gRPC request
            Plugin->>GhidraUI: Access Ghidra API
            GhidraUI-->>Plugin: Return result
            Plugin-->>Server: Return result
        else Internal tool
            Server->>Server: Execute tool
        end
        Server-->>LLM: Return tool result
    end
    
    LLM->>Server: Final response
    Server->>RevaChat: Return response to user
    Server->>Plugin: Request UI actions
    
    alt Requires confirmation
        Plugin->>GhidraUI: Show in Action Log
        User->>GhidraUI: Accept/Reject actions
    end
    
    GhidraUI-->>User: Display updated UI
```

Sources: [DEVELOPER.md:46-62](), [assistant.py:385-396]()

## Core Components

### ReverseEngineeringAssistant

The `ReverseEngineeringAssistant` class is the central component that:
- Manages LLM integration
- Registers and executes tools
- Processes user queries
- Handles state and memory

```mermaid
classDiagram
    class ReverseEngineeringAssistant {
        +project: AssistantProject
        +tools: List[RevaTool]
        +llm: RevaModel
        +compiled_graph: CompiledGraph
        +create_query_engine()
        +query()
    }
    
    class RevaTool {
        +project: AssistantProject
        +llm: RevaModel
        +tool_name: str
        +description: str
        +tool_functions: List[Callable]
        +as_tools()
    }
    
    class RevaModel {
        +model_type: ModelType
        +bind_tools()
    }
    
    class AssistantProject {
        +project: str
        +project_path: Path
    }
    
    class LangGraph {
        +agent_node
        +tool_node
    }
    
    ReverseEngineeringAssistant --> "1" AssistantProject: uses
    ReverseEngineeringAssistant --> "1..*" RevaTool: manages
    ReverseEngineeringAssistant --> "1" RevaModel: uses
    ReverseEngineeringAssistant --> "1" LangGraph: creates
    RevaModel --> OpenAI: may use
    RevaModel --> Ollama: may use
    RevaTool --> "1" AssistantProject: uses
    RevaTool --> "1" RevaModel: uses
```

Sources: [assistant.py:245-280](), [assistant.py:335-350]()

### Tool System

ReVa uses a tool-driven approach where specialized tools are provided to the LLM. These tools are implemented as `RevaTool` instances and are registered with the assistant. 

The tool system allows ReVa to:
- Get decompilation for functions
- Rename variables and functions
- Set comments
- Explore cross-references
- Fetch and analyze strings and data
- Manage bookmarks

Tools are divided into two categories:
1. **reva-server → Extension tools**: Allow the LLM to query and modify the RE tool's database
2. **Extension → reva-server tools**: Allow the RE tool UI to request analysis from the LLM

Sources: [assistant.py:88-142](), [DEVELOPER.md:47-77]()

### LLM Integration

ReVa supports multiple LLM providers:

1. **OpenAI**: For cloud-based inference using models like GPT-4o
2. **Ollama**: For local/self-hosted inference using open models

```mermaid
flowchart LR
    REA["ReverseEngineeringAssistant"]
    RevaModel["RevaModel"]
    OpenAI["OpenAI API"]
    Ollama["Ollama Server"]
    
    REA --> RevaModel
    RevaModel --> OpenAI
    RevaModel --> Ollama
    
    subgraph "Configuration Options"
        OpenAIConfig["API Key\nModel selection"]
        OllamaConfig["Server URL\nModel selection"]
    end
    
    OpenAI --- OpenAIConfig
    Ollama --- OllamaConfig
```

Sources: [README.md:42-54](), [assistant.py:322-330]()

### Communication Protocol

ReVa uses gRPC for communication between its components. The protocol defines services for:

| Service Type | Purpose | Direction |
|--------------|---------|-----------|
| RevaChatService | Handle chat messages | reva-chat → reva-server |
| RevaDecompilationService | Get function decompilation | reva-server → Extension |
| RevaSymbolService | Manage symbols and names | reva-server → Extension |
| RevaCommentService | Set and get comments | reva-server → Extension |
| RevaCursorService | Get current cursor position | reva-server → Extension |
| RevaReferenceService | Get code cross-references | reva-server → Extension |
| RevaBookmarkService | Manage bookmarks | reva-server → Extension |
| RevaDataService | Extract data from binary | reva-server → Extension |
| RevaHeartbeatService | Check connection status | Bidirectional |
| RevaHandshakeService | Establish connections | Bidirectional |

Sources: [DEVELOPER.md:15-30]()

## Workflow and User Experience

When using ReVa, the typical workflow is:

1. Open your reverse engineering tool (Ghidra) and load a program
2. The ReVa plugin automatically starts the reva-server
3. Open reva-chat in a terminal window to interact with the assistant
4. Ask questions or request actions through the chat
5. ReVa executes a chain of reasoning:
   - Uses the LLM to understand your request and plan actions
   - Executes tools to gather information or make changes
   - Shows its reasoning process with "thinking" indicators
   - Presents a final response or suggests actions
6. For actions that modify the binary, ReVa logs them in the "ReVa Action Log" window for user approval

This collaborative approach between the human analyst and AI assistant allows for effective and controlled reverse engineering assistance.

Sources: [README.md:86-101](), [README.md:158-178]()

## Key Features

ReVa provides several key features that differentiate it from other reverse engineering assistants:

1. **Tool-Driven Approach**: Rather than a single monolithic "answer", ReVa provides the LLM with specialized tools similar to those available to human analysts.

2. **Transparent Reasoning**: ReVa shows its thought process as it works, helping users understand why it's taking certain actions.

3. **User Control**: All modifications to the database require user approval, ensuring analysts maintain control over their work.

4. **Error Tolerance**: Tools are designed to handle a variety of inputs and guide the LLM when it makes recoverable errors.

5. **Contextual Exploration**: Tools provide additional context to encourage exploration similar to how a human would navigate a binary.

6. **Multiple LLM Support**: Works with both cloud-based and local/self-hosted LLMs.

Sources: [README.md:8-25](), [README.md:37-40]()

---

