<!-- source: DeepWiki mcp.deepwiki.com · repo cyberkaida/reverse-engineering-assistant · page 4 Ghidra Integration · fetched 2026-11-16 -->

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-assistant/.gitignore](ghidra-assistant/.gitignore)
- [ghidra-assistant/build.gradle](ghidra-assistant/build.gradle)
- [ghidra-assistant/src/main/java/reva/RevaPlugin.java](ghidra-assistant/src/main/java/reva/RevaPlugin.java)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py)

</details>



This page provides a comprehensive overview of how the Reverse Engineering Assistant (ReVa) integrates with Ghidra, the NSA's software reverse engineering framework. It covers the architecture of the Ghidra plugin, communication mechanisms, available tools, and user interface elements. For information about the core ReVa assistant functionality, see [ReverseEngineeringAssistant Core](#3).

## Overview

The ReVa Ghidra integration enables direct communication between the AI assistant and Ghidra, allowing the assistant to access and manipulate program data while providing intelligent assistance to reverse engineers. The integration is built as a Ghidra plugin (`RevaPlugin`) that launches a separate reva-server process and communicates with it via gRPC.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:56-66](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:269-286]()

## Architecture

The Ghidra integration consists of several key components that work together to bridge Ghidra and the ReVa system:

```mermaid
graph TD
    subgraph "Ghidra Process"
        User["User"] --> |interacts with| GE["Ghidra UI"]
        GE --> |invokes| RP["RevaPlugin"]
        RP --> |launches| RS["reva-server"]
        RP <--> |gRPC| RS
    end
    
    subgraph "reva-server"
        RS --> REA["ReverseEngineeringAssistant"]
        REA --> |uses| LLM["LLM Provider"]
        LLM --> OpenAI["OpenAI"]
        LLM --> Ollama["Ollama"]
        REA --> |uses| Tools["RE Tools"]
    end
    
    RP --> |registers| GServices["gRPC Services"]
    GServices --> Decomp["RevaGetDecompilation"]
    GServices --> Syms["RevaSymbol"]
    GServices --> Comments["RevaComment"]
    GServices --> Cursor["RevaGetCursor"]
    GServices --> Data["RevaData"]
    GServices --> Refs["RevaReferences"]
    GServices --> Bookmarks["RevaBookmarks"]
```

**Diagram: ReVa Ghidra Integration Architecture**

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:276-285](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py:11-17]()

### RevaPlugin

The `RevaPlugin` class is the core component that integrates ReVa with Ghidra. It is a Ghidra ProgramPlugin that handles:

1. Communication with the reva-server via gRPC
2. Launching and managing the reva-server process
3. Exposing Ghidra functionality to the assistant
4. Adding UI extensions to Ghidra

The plugin also maintains configuration options for the system and tracks user actions via the RevaAction system.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:66-635]()

### Communication Flow

The following diagram illustrates the communication flow between Ghidra and the ReVa system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant GE as "Ghidra UI"
    participant RP as "RevaPlugin"
    participant RS as "reva-server"
    participant REA as "ReverseEngineeringAssistant"
    participant LLM as "LLM (OpenAI/Ollama)"
    
    User->>GE: Invoke ReVa action
    GE->>RP: Process action
    RP->>RS: Send gRPC request
    RS->>REA: Forward request
    
    REA->>LLM: Generate response/plan
    LLM-->>REA: Return response/plan
    
    loop For each tool needed
        REA->>RS: Execute tool
        RS->>RP: Request Ghidra operation
        RP-->>RS: Return result
        RS-->>REA: Return result
        REA->>LLM: Process result
        LLM-->>REA: Updated response
    end
    
    REA-->>RS: Final response
    RS-->>RP: Return response
    
    alt Requires user confirmation
        RP->>GE: Create RevaAction
        GE->>User: Request confirmation
        User-->>GE: Accept/Reject
        GE-->>RP: User decision
    end
    
    RP-->>GE: Update UI
    GE-->>User: Display result
```

**Diagram: ReVa Communication Flow**

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:555-622](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:78-84]()

## Server Setup and Management

### Inference Server Launch

When the RevaPlugin is initialized, it launches the reva-server process using a background task. The server acts as a bridge between Ghidra and the LLM providers (OpenAI or Ollama). Configuration options are passed to the server during launch.

```mermaid
graph TD
    RP["RevaPlugin"] --> |creates| GRPCServer["gRPC Server"]
    RP --> |launches| InferenceTask["Inference Task"]
    
    InferenceTask --> |starts| RS["reva-server Process"]
    
    GRPCServer --> |registers| Services["gRPC Services"]
    Services --> HandshakeService["RevaHandshake"]
    Services --> DecompService["RevaGetDecompilation"]
    Services --> SymbolService["RevaSymbol"]
    Services --> CommentService["RevaComment"]
    Services --> CursorService["RevaGetCursor"]
    Services --> HeartbeatService["RevaHeartbeat"]
    Services --> DataService["RevaData"]
    Services --> RefService["RevaReferences"]
    Services --> BookmarkService["RevaBookmarks"]
    
    RS <--> |communicates with| GRPCServer
    RS --> |connects to| LLM["LLM Provider"]
    LLM --> OpenAI["OpenAI"]
    LLM --> Ollama["Ollama"]
```

**Diagram: Server Initialization Architecture**

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:187-267](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:276-285]()

### Configuration Options

The RevaPlugin provides configuration options through Ghidra's Options system:

| Category | Option | Description | Default |
|----------|--------|-------------|---------|
| General | Path to reva-server | Path to the reva-server binary | "reva-server" |
| General | Inference type | Type of LLM provider (OpenAI or Ollama) | OpenAI |
| General | Auto-accept ReVa actions | Automatically apply actions without confirmation | true |
| General | Follow ReVa | Follow ReVa's cursor as it navigates | false |
| OpenAI | OpenAI Model | The OpenAI model to use | "gpt-4o" |
| OpenAI | OpenAI API Key | API key or environment variable name | "OPENAI_API_KEY" |
| Ollama | Ollama inference URL | URL of the Ollama server | "http://localhost:11434" |
| Ollama | Ollama Model | The Ollama model to use | "llama3" |

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:288-310]()

## Ghidra Tool Integration

### Available Tools

The RevaPlugin provides several gRPC services that expose Ghidra functionality to the ReVa system:

| Service | Functionality |
|---------|--------------|
| RevaGetDecompilation | Access to decompiled code |
| RevaSymbol | Symbol table manipulation |
| RevaComment | Add/edit comments in the program |
| RevaGetCursor | Get current cursor position |
| RevaData | Access to binary data and structures |
| RevaReferences | Cross-reference management |
| RevaBookmarks | Bookmark management |
| RevaHandshake | Connection establishment |
| RevaHeartbeat | Connection monitoring |

These services map to the Python tools in the reva-server component:

```mermaid
graph LR
    subgraph "Ghidra gRPC Services"
        GS1["RevaGetDecompilation"]
        GS2["RevaSymbol"]
        GS3["RevaComment"]
        GS4["RevaGetCursor"]
        GS5["RevaData"]
        GS6["RevaReferences"]
        GS7["RevaBookmarks"]
    end
    
    subgraph "ReVa Python Tools"
        PT1["RevaDecompilation"]
        PT2["RevaGetSymbols/RevaSetSymbolName"]
        PT3["RevaSetComment"]
        PT4["RevaGetCursor"]
        PT5["RevaData"]
        PT6["RevaCrossReferenceTool"]
        PT7["RevaBookmarks"]
    end
    
    GS1 --> PT1
    GS2 --> PT2
    GS3 --> PT3
    GS4 --> PT4
    GS5 --> PT5
    GS6 --> PT6
    GS7 --> PT7
```

**Diagram: Mapping between Ghidra gRPC Services and ReVa Python Tools**

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:276-285](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py:11-17]()

## User Interface Integration

### Context Menus and Actions

The RevaPlugin adds several context menu actions to Ghidra's UI:

1. **ReVa Analyse Current Location** - Examine the program at the current cursor position
2. **ReVa Rename** - Rename a symbol or variable using ReVa's suggestions
3. **ReVa Retype** - Retype a variable using ReVa's analysis

These actions are context-sensitive, appearing in different areas of the Ghidra UI depending on what the user is doing.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:388-517]()

### Action Management

The RevaPlugin includes an action management system that allows the assistant to propose changes to the program, which can then be reviewed and applied by the user. The `RevaActionTableComponentProvider` displays these proposed actions in a table in the Ghidra UI.

If the "Auto-accept ReVa actions" option is enabled, actions are automatically applied without user confirmation.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:78-84](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:537-540]()

## Implementation Details

### Plugin Registration

The RevaPlugin is registered with Ghidra's plugin system using the `@PluginInfo` annotation, which provides metadata about the plugin:

```
@PluginInfo(status = PluginStatus.STABLE,
    packageName = "ReVa",
    category = PluginCategoryNames.ANALYSIS,
    shortDescription = "Reverse Engineering Assistant",
    description = "An AI companion for your Ghidra project",
    servicesRequired = {},
    servicesProvided = {
        RevaChatService.class,
    }
)
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:56-65]()

### Build System

The Ghidra extension is built using Gradle with the protobuf plugin. The build script sets up the necessary dependencies for gRPC communication:

- Google Protocol Buffers
- gRPC libraries
- Protobuf compiler

It also configures the source sets to include the protocol definitions from a shared location.

Sources: [ghidra-assistant/build.gradle:32-102]()

## Conclusion

The Ghidra integration is a core component of the ReVa system, providing the bridge between Ghidra's powerful reverse engineering capabilities and the AI assistant. Through gRPC communication, the integration allows the assistant to access and manipulate program data, while providing a seamless user experience through Ghidra's UI.

For more details on the specific components:
- To understand the RevaPlugin architecture in detail, see [RevaPlugin Architecture](#4.1)
- For information about the action management system, see [Action Management](#4.2)
- To learn about decompilation and symbol management, see [Decompilation and Symbol Management](#4.3)

---

