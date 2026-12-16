# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [ghidra-assistant/.gitignore](ghidra-assistant/.gitignore)
- [ghidra-assistant/README.md](ghidra-assistant/README.md)
- [ghidra-assistant/build.gradle](ghidra-assistant/build.gradle)
- [ghidra-assistant/lib/protoc-4.26.1.pom](ghidra-assistant/lib/protoc-4.26.1.pom)
- [reverse-engineering-assistant/pyproject.toml](reverse-engineering-assistant/pyproject.toml)
- [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py](reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py)

</details>



This document provides detailed instructions for installing and configuring the Reverse Engineering Assistant (ReVa), which consists of Python components and a Ghidra extension. For information about using ReVa after installation, see [Basic Usage](#1.2).

## System Requirements

Before installing ReVa, ensure your system meets the following requirements:

- **Python**: 3.8 or higher
- **Gradle**: Version 7 (for building the Ghidra extension)
- **Ghidra**: Compatible with recent Ghidra versions
- **Operating System**: Windows, Linux, or macOS

## Installation Overview

ReVa consists of two main components that must be installed:

1. **Python Package**: Provides `reva-server` (AI backend) and `reva-chat` (CLI interface)
2. **Ghidra Extension**: Integrates ReVa capabilities into Ghidra

### Installation Components and Flow

```mermaid
graph TD
    subgraph "Installation Process"
        step1["1. Install Python Package"] --> pycomp["ReVa Python Component"]
        step2["2. Build Ghidra Extension"] --> ghidrazip["ghidra-assistant.zip"]
        step3["3. Install in Ghidra"] --> enablePlugin["4. Enable Plugin in Ghidra"]
    end

    pycomp --> revaServer["reva-server"]
    pycomp --> revaChat["reva-chat"]
    
    ghidrazip --> revaPlugin["ReVa Ghidra Plugin"]
    enablePlugin --> revaMenus["ReVa Menus in Ghidra"]
    enablePlugin --> revaActions["ReVa Action Log"]
    
    revaPlugin --- connects["connects to"] --- revaServer
    revaChat --- connects
```

Sources: [README.md:110-130](), [pyproject.toml:1-40](), [ghidra-assistant/README.md:1-25]()

## Installing Python Components

The Python components can be installed using either `pipx` (recommended) or standard pip.

### Using pipx (Recommended)

1. Install pipx if not already installed:
   ```bash
   pip install pipx
   ```

2. Navigate to the repository and install the package:
   ```bash
   cd reverse-engineering-assistant
   pipx install .
   ```

3. Ensure the commands are in your PATH:
   ```bash
   pipx ensurepath
   ```

### Using pip

Alternatively, you can use standard pip:

```bash
cd reverse-engineering-assistant
pip install .
```

After installation, you should have access to the `reva-server` and `reva-chat` commands.

Sources: [README.md:110-130](), [pyproject.toml:37-39]()

## Installing the Ghidra Extension

The Ghidra extension must be built from source and then installed in Ghidra.

### Building from Source

1. Ensure Gradle 7 is installed on your system.

2. Build the extension by specifying your Ghidra installation directory:

   **Windows**:
   ```bash
   cd ghidra-assistant
   gradle -PGHIDRA_INSTALL_DIR="C:\path\to\ghidra_installation"
   ```

   **Linux/macOS**:
   ```bash
   cd ghidra-assistant
   gradle -PGHIDRA_INSTALL_DIR="/path/to/ghidra_installation"
   ```

   You can also set the `GHIDRA_INSTALL_DIR` environment variable instead of using the command-line parameter.

3. The build process creates a zip file in the `dist` directory with a name similar to:
   `ghidra-assistant/dist/ghidra_11.0.1_PUBLIC_YYYYMMDD_ghidra-assistant.zip`

### Installing the Extension in Ghidra

1. Start Ghidra

2. In the Project Manager window, select **File → Install Extensions**

3. Click the green "+" button in the top-right corner

4. Browse to and select the built zip file (`ghidra-assistant.zip`)

5. Click **OK** and ensure the ReVa extension is enabled in the list

6. Restart Ghidra for the changes to take effect

Sources: [ghidra-assistant/README.md:1-25](), [ghidra-assistant/build.gradle:1-102]()

## Protocol Building (Advanced)

ReVa uses gRPC for communication between components. If you modify the protocol definitions, you need to rebuild the protocol files:

```bash
make protocol
```

This generates the necessary Python and Java code from the protocol definition files.

Sources: [Makefile:34-51](), [README.md:102-108]()

## Configuration

ReVa requires configuration of both the LLM provider and the Ghidra plugin settings.

### LLM Provider Configuration

ReVa supports two LLM providers: OpenAI (cloud-based) and Ollama (local or self-hosted).

```mermaid
graph TD
    subgraph "LLM Provider Configuration"
        config["Configuration in Ghidra<br>Edit -> Tool Options -> ReVa"]
        
        config --> openAI["OpenAI Provider"]
        config --> ollama["Ollama Provider"]
        
        openAI --> apiKey["API Key Setting"]
        openAI --> openAIModel["Model Selection"]
        
        ollama --> ollamaServer["Server Address"]
        ollama --> ollamaModel["Model Selection"]
    end
    
    apiKey --> envVar["Environment Variable<br>OPENAI_API_KEY"]
    apiKey --> manualKey["Manual Configuration<br>in Ghidra"]
    
    openAIModel --> gpt4o["gpt-4o (recommended)"]
    openAIModel --> gpt4["gpt-4"]
    
    ollamaServer --> localhost["localhost:11434 (default)"]
    ollamaServer --> remoteServer["Custom Server Address"]
    
    ollamaModel --> mixtral["mixtral"]
    ollamaModel --> llama3["llama3"]
    ollamaModel --> phi["phi"]
```

Sources: [README.md:42-84]()

#### OpenAI Configuration

1. Obtain an API key from OpenAI

2. Set the API key using one of these methods:
   - Set the environment variable `OPENAI_API_KEY=your_api_key`
   - Configure it directly in Ghidra settings (Edit → Tool Options → ReVa)

3. The recommended model is `gpt-4o` for optimal performance

#### Ollama Configuration

1. Install Ollama if using locally

2. Pull the model you want to use:
   ```bash
   ollama pull mixtral
   ```

3. Configure the Ollama server address in Ghidra settings:
   - Default: `localhost:11434` for local Ollama
   - Custom address for remote Ollama server

### Ghidra Plugin Configuration

Configure ReVa's Ghidra plugin settings:

1. Open a program in Ghidra's CodeBrowser

2. Go to **Edit → Tool Options → ReVa**

3. Configure the following settings:
   - **Provider**: Select OpenAI or Ollama
   - **Follow**: Enable to automatically navigate to locations ReVa is examining
   - **Auto-allow**: Enable to automatically apply ReVa's suggested changes
   - Provider-specific settings (API key, model, server address)

4. Click **Apply** and **OK** to save settings

Sources: [README.md:55-84]()

## Verifying Installation

To verify that ReVa is correctly installed:

1. **Verify Ghidra Extension**:
   - Open a program in Ghidra
   - Check for a **ReVa** menu in the menu bar
   - Right-click a variable in the decompiler and verify that a **ReVa** option appears

2. **Verify Python Components**:
   - Open a terminal and run: `reva-chat --help`
   - The command should display help information without errors

3. **Test Integration**:
   - With Ghidra open and a program loaded, run `reva-chat` in a terminal
   - If multiple Ghidra projects are open, select the correct one when prompted
   - Type a question in the chat to test the connection

## Typical Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant Ghidra as "Ghidra with ReVa Plugin"
    participant RevaServer as "reva-server"
    participant RevaChat as "reva-chat"
    participant LLM as "LLM (OpenAI/Ollama)"
    
    User->>Ghidra: Open program
    User->>Ghidra: Enable ReVa plugin
    Ghidra->>RevaServer: Start server process
    User->>RevaChat: Start chat interface
    RevaChat->>RevaServer: Connect to server
    
    User->>RevaChat: Ask question about code
    RevaChat->>RevaServer: Forward question
    RevaServer->>LLM: Process with LLM
    
    loop Tool execution
        LLM->>RevaServer: Request tool use
        RevaServer->>Ghidra: Execute tool
        Ghidra->>RevaServer: Return results
        RevaServer->>LLM: Return to LLM
    end
    
    LLM->>RevaServer: Generate final answer
    RevaServer->>RevaChat: Display answer
    RevaChat->>User: Show response
    
    alt When modifying program
        RevaServer->>Ghidra: Propose action
        Ghidra->>User: Display in ReVa Action Log
        User->>Ghidra: Accept/Reject action
    end
```

Sources: [README.md:86-101]()

## Troubleshooting

### Common Issues

1. **reva-server or reva-chat command not found**:
   - Ensure pipx added the directory to your PATH
   - Run `pipx ensurepath` and restart your terminal

2. **Ghidra extension not appearing**:
   - Verify the extension is installed and enabled in **File → Configure → Miscellaneous**
   - Restart Ghidra completely

3. **Communication errors**:
   - Ensure the Ghidra plugin is enabled
   - Check that ReVa is configured correctly in Tool Options

### Error Logs

If you encounter issues, ReVa generates crash dumps that can help identify problems:

- Crash logs are stored in:
  - Project-specific: `<project_path>/crash/reva-crash-*.log.md`
  - Generic: `~/.cache/reverse-engineering-assistant/crash/reva-crash-*.log.md`

These logs contain detailed information about errors, including stack traces and ReVa's own analysis of what went wrong.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:13-112]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidra-assistant/README.md](ghidra-assistant/README.md)
- [ghidra-assistant/lib/protoc-4.26.1.pom](ghidra-assistant/lib/protoc-4.26.1.pom)
- [ghidra-assistant/src/main/java/reva/RevaPlugin.java](ghidra-assistant/src/main/java/reva/RevaPlugin.java)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py](reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py)

</details>



This page explains the fundamental operations of the Reverse Engineering Assistant (ReVa) system, covering how to start a session, interact with the chat interface, and use the Ghidra extension features. For installation instructions, see [Installation and Setup](#1.1), and for architectural details, see [Architecture](#2).

## Workflow Overview

The basic ReVa workflow involves two main components:

1. The Ghidra extension (plugin) that connects to your binary analysis
2. The chat interface where you interact with the AI assistant

```mermaid
flowchart TD
    subgraph "Start Session"
        A["Open program in Ghidra"] --> B["Enable ReVa plugin"]
        B --> C["Open terminal"]
        C --> D["Run reva-chat command"]
    end

    subgraph "Interaction Loop"
        D --> E["Ask question in chat"]
        E --> F["ReVa processes query"]
        F --> G["ReVa performs actions\nin Ghidra (if needed)"]
        G --> H["Review results in chat\nand Ghidra"]
        H --> E
    end
```

Sources: [README.md:85-101](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:130-292]()

## Starting a Session

To begin using ReVa, follow these steps:

1. Open your program in Ghidra
2. Ensure the ReVa plugin is enabled (File → Configure → Miscellaneous)
3. Open a terminal and run:
   ```
   reva-chat
   ```

The `reva-chat` command will automatically detect running Ghidra instances and connect to them. If multiple instances are running, you will be prompted to select one.

You can also specify a particular project:

```
reva-chat --project <project-name>
```

Sources: [README.md:85-101](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:130-170]()

## Chat Interface

The chat interface is where you interact with ReVa by asking questions and receiving responses. 

```mermaid
sequenceDiagram
    participant User
    participant Chat as "reva-chat"
    participant Ghidra as "Ghidra Extension"
    participant LLM as "LLM (OpenAI/Ollama)"
    
    User->>Chat: Enter question/command
    Chat->>Ghidra: Send query via gRPC
    Ghidra->>LLM: Forward to LLM with context
    
    loop For each required tool
        LLM->>Ghidra: Request tool action
        Ghidra->>Ghidra: Execute tool
        Ghidra-->>LLM: Return tool results
    end
    
    LLM-->>Chat: Generate response
    Chat-->>User: Display response
    
    Note over Chat,Ghidra: ReVa may show "thinking" steps before final response
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:239-283]()

### Example Queries

You can ask ReVa a variety of questions about your binary, such as:

- "What are the interesting strings in this program?"
- "Does this program use encryption? Write a markdown report on the encryption and where it is used."
- "Draw a class diagram using plantuml syntax."
- "Start from main, examine the program in detail. Rename variables as you go and provide a summary of the program."
- "Explain the purpose of the `__mod_init` segment."
- "What does the function at address 0x80000 do?"

Sources: [README.md:27-36]()

### Viewing ReVa's Thought Process

ReVa displays its reasoning process with a "Thinking..." status before producing a final answer. This helps you understand how ReVa arrived at its conclusions and gives insight into its analysis approach.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:274-277]()

## Ghidra Integration Features

ReVa integrates with Ghidra through a plugin that adds several menu options and features to the Ghidra interface.

### ReVa Menu Options

ReVa adds the following menu options to Ghidra:

```mermaid
graph TD
    subgraph "Main Menu"
        RevaMenu["ReVa Menu"]
        RevaMenu --> AnalyzeLocation["Analyse current location"]
    end
    
    subgraph "Context Menu"
        RightClick["Right-Click Context Menu"]
        RightClick --> ReName["ReVa → Rename"]
        RightClick --> ReType["ReVa → Retype"]
    end
    
    subgraph "Window Menu"
        Window["Window Menu"]
        Window --> ActionLog["ReVa Action Log"]
    end
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:389-517]()

### Using the "Analyse Current Location" Feature

The main menu includes a "ReVa → Analyse current location" option that tells ReVa to examine the code at your current cursor position:

1. Navigate to a location in the program you want to analyze
2. Click "ReVa → Analyse current location" in the menu
3. ReVa will analyze the code and provide insights in the chat window

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:389-406]()

### Variable and Symbol Renaming

You can ask ReVa to suggest better names for variables and symbols:

1. Right-click on a variable or symbol in the decompilation view
2. Select "ReVa → Rename"
3. ReVa will analyze the context and suggest a more meaningful name

This works for both symbols (addresses) and local variables within functions.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:408-486]()

### Variable Retyping

For variables with unclear types:

1. Right-click on a variable in the decompilation view
2. Select "ReVa → Retype"
3. ReVa will analyze the variable usage and suggest a more appropriate type

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:488-517]()

## ReVa Action Log

ReVa records all actions it performs or wants to perform in the "ReVa Action Log" window.

```mermaid
graph TD
    Log["ReVa Action Log Window"]
    Log --> ActionEntry["Action Entry"]
    ActionEntry --> Accept["✅ Accept Action"]
    ActionEntry --> Reject["❌ Reject Action"]
    ActionEntry --> GoTo["Go to Location"]
```

To open this window:
1. Go to "Window → ReVa Action Log"
2. The window will show pending and completed actions
3. You can:
   - Accept an action by double-clicking the ✅ icon
   - Reject an action by double-clicking the ❌ icon
   - Go to the location of an action by double-clicking the address

Sources: [README.md:163-172](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:69-85]()

## Configuration Options

ReVa can be configured through Ghidra's Tool Options:

1. In Ghidra, go to "Edit → Tool Options"
2. Select "ReVa" from the options tree

### Key Configuration Options

| Option | Description |
|--------|-------------|
| Inference type | Choose between OpenAI or Ollama as the LLM provider |
| Auto-accept ReVa actions | When enabled, ReVa's suggested changes are applied without requiring approval |
| Follow ReVa | When enabled, Ghidra's view will automatically navigate to locations ReVa is examining |

### OpenAI Configuration

| Option | Description |
|--------|-------------|
| OpenAI Model | The model to use (default: gpt-4o) |
| OpenAI API Key | Your API key (or "OPENAI_API_KEY" to use environment variable) |

### Ollama Configuration

| Option | Description |
|--------|-------------|
| Ollama inference URL | URL of the Ollama server (default: http://localhost:11434) |
| Ollama Model | The model to use (default: llama3) |

Sources: [README.md:55-85](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:287-310]()

## Behind the Scenes

When you interact with ReVa, the following process occurs:

```mermaid
flowchart LR
    User["User Input"] --> RevaChatClient["reva-chat client"]
    RevaChatClient --> RevaServer["reva-server"]
    RevaServer --> LLM["Language Model\n(OpenAI/Ollama)"]
    LLM --> RevaServer
    RevaServer <--> GhidraPlugin["Ghidra ReVa Plugin"]
    GhidraPlugin <--> Ghidra["Ghidra Database"]
    RevaServer --> RevaChatClient
    RevaChatClient --> User
```

The system uses gRPC for all communication between components, and the LLM operates through a tool-driven approach, where it can call specialized tools to perform specific reverse engineering tasks.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:555-622](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py:1-17]()

## Tips for Effective Use

1. **Start broad, then narrow**: Begin with general questions about the program before diving into specific functions
2. **Use context-specific commands**: Right-click on elements in Ghidra to use ReVa's contextual features
3. **Check the Action Log**: Review ReVa's suggested changes before accepting them
4. **Follow the reasoning**: Pay attention to ReVa's "thinking" steps to understand its analysis approach
5. **Combine with manual analysis**: ReVa works best as an assistant to your own reverse engineering process

---

# Page: Architecture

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

# Page: Communication Flow

# Communication Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [protocol/RevaChat.proto](protocol/RevaChat.proto)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/__init__.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/__init__.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/llm_tools.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/llm_tools.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py](reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py](reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py)

</details>



## Purpose and Scope

This document details the communication architecture of the Reverse Engineering Assistant (ReVa), explaining how data and commands flow between different components of the system. It covers the gRPC protocol implementation, message types, communication patterns, and the sequence of interactions during typical operations. For information about the specific protocol definitions used in these communications, see [Protocol Definitions](#2.2).

Sources: [reverse_engineering_assistant/assistant_api_server.py:1-13]()

## Communication Architecture Overview

ReVa employs a distributed architecture with multiple components communicating via gRPC. The core components involved in communication are:

1. **Ghidra Extension (RevaPlugin)** - Runs within the Ghidra process
2. **reva-server** - Standalone Python process that handles LLM integration
3. **reva-chat** - Client application that provides a chat interface to the user

```mermaid
graph TD
    subgraph "Client Components"
        RevaChat["reva-chat"]
        GhidraExt["Ghidra Extension\n(RevaPlugin)"]
    end
    
    subgraph "Server Component"
        RevaServer["reva-server"]
        
        subgraph "gRPC Services"
            ChatSvc["RevaChatService"]
            DecompSvc["RevaDecompilationService"]
            SymbolSvc["RevaSymbolService"]
            CommentSvc["RevaCommentService"]
            CursorSvc["RevaCursorService"]
            RefSvc["RevaReferenceService"]
            BookmarkSvc["RevaBookmarkService"]
            DataSvc["RevaDataService"]
            HeartbeatSvc["RevaHeartbeatService"]
            HandshakeSvc["RevaHandshakeService"]
        end
        
        subgraph "Core Logic"
            REA["ReverseEngineeringAssistant"]
            LLM["Language Models"]
        end
    end
    
    RevaChat -- "gRPC" --> ChatSvc
    GhidraExt -- "gRPC" --> HandshakeSvc
    GhidraExt -- "gRPC" --> HeartbeatSvc
    GhidraExt -- "gRPC" --> OtherSvcs["Other Services"]
    
    ChatSvc --> REA
    HandshakeSvc --> REA
    HeartbeatSvc --> REA
    OtherSvcs --> REA
    
    REA --> LLM
    
    %% Service invocations from server back to Ghidra
    RevaServer -- "gRPC Tool Execution" --> GhidraExt
```

Sources: [reverse_engineering_assistant/assistant_api_server.py:15-62](), [reverse_engineering_assistant/chat_client.py:1-46]()

## Connection Establishment

The connection process between components follows a specific sequence to ensure proper communication:

1. **Discovery** - reva-chat discovers running Ghidra extensions
2. **Connection** - Components establish gRPC channels
3. **Handshake** - Components exchange capabilities and configuration
4. **Heartbeat** - Regular health checks maintain connection integrity

```mermaid
sequenceDiagram
    participant GhidraExt as "Ghidra Extension"
    participant RevaServer as "reva-server"
    participant RevaChat as "reva-chat"
    
    GhidraExt->>GhidraExt: "Create connection file\nin ~/.reva directory"
    RevaChat->>RevaChat: "Scan ~/.reva for\nconnection files"
    RevaChat-->>GhidraExt: "Heartbeat check"
    GhidraExt-->>RevaChat: "Heartbeat response\n(project info)"
    
    RevaChat->>RevaServer: "Connect with project info"
    RevaServer->>GhidraExt: "Handshake request"
    GhidraExt-->>RevaServer: "Handshake response"
    
    loop Every 30 seconds
        RevaServer->>GhidraExt: "Heartbeat request"
        GhidraExt-->>RevaServer: "Heartbeat response"
    end
```

The connection establishment process includes several key steps:

1. **Connection File Creation**: When Ghidra Extension starts, it creates connection files in the `~/.reva` directory
2. **Discovery**: reva-chat scans this directory to find available connections
3. **Connection Verification**: Heartbeat checks determine if connections are still valid
4. **Handshake**: Components exchange configuration information to establish communication

Sources: [reverse_engineering_assistant/chat_client.py:75-128](), [reverse_engineering_assistant/assistant_api_server.py:63-106]()

## Communication Protocols and Message Types

ReVa uses gRPC for all inter-component communication, with protocol buffer definitions specifying message formats and service interfaces.

### Core Services and Message Types

| Service | Purpose | Key Message Types |
|---------|---------|-------------------|
| RevaChatService | Handles user chat interactions | RevaChatMessage, RevaChatMessageResponse |
| RevaHandshakeService | Establishes connections | RevaHandshakeRequest, RevaHandshakeResponse |
| RevaHeartbeatService | Maintains connection health | RevaHeartbeatRequest, RevaHeartbeatResponse |
| RevaDecompilationService | Retrieves decompiled code | RevaDecompilationRequest, RevaDecompilationResponse |
| RevaSymbolService | Manages program symbols | RevaSymbolRequest, RevaSymbolResponse |
| RevaBookmarkService | Manages program bookmarks | RevaGetBookmarksRequest, RevaAddBookmarkRequest |

Each message type has specific fields that carry information between components. For example, the `RevaChatMessage` includes:

```
message RevaChatMessage {
    string chatId = 1;
    string message = 2;
    string project = 3;
    string programName = 4;
    OllamaConfig ollama = 5;
    OpenAIConfig openai = 6;
}
```

Sources: [protocol/RevaChat.proto:1-52](), [reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py:26-65]()

## Communication Patterns

ReVa employs several communication patterns to handle different interaction needs:

### 1. Request-Response

Used for simple, synchronous operations where a client sends a request and waits for a single response.

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: "Request"
    Server->>Server: "Process request"
    Server-->>Client: "Response"
```

### 2. Server-Side Streaming

Used for operations where the server needs to send multiple responses over time, such as streaming thoughts during LLM processing.

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: "Request"
    Server->>Server: "Begin processing"
    loop Until processing complete
        Server-->>Client: "Intermediate response"
        Server->>Server: "Continue processing"
    end
    Server-->>Client: "Final response"
```

### 3. Bidirectional Streaming

Used for continuous chat conversations where both client and server send multiple messages over time.

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    loop Until conversation ends
        Client->>Server: "Message"
        Server->>Server: "Process message"
        Server-->>Client: "Thought update"
        Server-->>Client: "Response"
    end
```

Sources: [reverse_engineering_assistant/api_server_tools/llm_tools.py:25-133](), [protocol/RevaChat.proto:6-15]()

## Detailed Message Flow for Chat Interaction

The most common interaction in ReVa is a chat message flow, which involves several components and follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant RevaChat as "reva-chat"
    participant RevaServer as "reva-server"
    participant REA as "ReverseEngineeringAssistant"
    participant LLM as "Language Model"
    participant GhidraExt as "Ghidra Extension"
    
    User->>RevaChat: "Enter message"
    RevaChat->>RevaServer: "RevaChatMessage"
    RevaServer->>REA: "Process query"
    REA->>LLM: "Generate initial response"
    LLM-->>REA: "Response/plan"
    
    opt If tools needed
        loop For each required tool
            REA->>RevaServer: "Execute tool"
            RevaServer->>GhidraExt: "Tool request"
            GhidraExt-->>RevaServer: "Tool result"
            RevaServer-->>REA: "Tool result"
            REA->>RevaServer: "Thought update"
            RevaServer-->>RevaChat: "RevaChatMessageResponse\n(thought)"
            RevaChat-->>User: "Display thought"
            REA->>LLM: "Process with tool result"
            LLM-->>REA: "Updated response"
        end
    end
    
    REA-->>RevaServer: "Final response"
    RevaServer-->>RevaChat: "RevaChatMessageResponse\n(message)"
    RevaChat-->>User: "Display response"
```

When a user interacts with the system:

1. The user enters a message in reva-chat
2. reva-chat sends a RevaChatMessage to reva-server
3. reva-server passes the query to ReverseEngineeringAssistant
4. ReverseEngineeringAssistant consults the LLM to generate a response
5. If tools are needed, ReverseEngineeringAssistant executes them by sending requests to Ghidra
6. reva-server streams thoughts back to reva-chat as they are generated
7. Once processing is complete, the final response is sent back to the user

Sources: [reverse_engineering_assistant/api_server_tools/llm_tools.py:51-90](), [reverse_engineering_assistant/chat_client.py:238-283]()

## Tool Communication Pattern

ReVa employs a tool-based architecture where the assistant can execute various operations on the Ghidra instance through specialized tools:

```mermaid
graph TD
    REA["ReverseEngineeringAssistant"]
    
    subgraph "Tools"
        RevaRemoteTool["RevaRemoteTool (base class)"]
        RevaBookmarks["RevaBookmarks"]
        RevaDecompilation["RevaDecompilation"]
        RevaSymbols["RevaSymbols"]
        RevaComment["RevaComment"]
    end
    
    subgraph "gRPC Channel"
        Channel["gRPC Channel"]
    end
    
    subgraph "Ghidra Extension"
        ToolServices["Tool Service Implementations"]
    end
    
    REA --> RevaRemoteTool
    RevaRemoteTool --> Channel
    
    RevaBookmarks --> Channel
    RevaDecompilation --> Channel
    RevaSymbols --> Channel
    RevaComment --> Channel
    
    Channel --> ToolServices
```

When tools need to be executed:

1. The ReverseEngineeringAssistant determines a tool is needed
2. It invokes the appropriate tool method
3. The tool sends a gRPC request to the appropriate service
4. The service executes the operation in Ghidra
5. Results are returned through the gRPC channel
6. The tool processes the results and returns them to the assistant

Sources: [reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py:16-65](), [reverse_engineering_assistant/api_server_tools/__init__.py:25-91]()

## Error Handling and Connection Management

The system employs several mechanisms to handle connection issues and errors:

### Heartbeat Mechanism

Regular heartbeat messages ensure connections remain active and detect when components have disconnected:

```mermaid
sequenceDiagram
    participant RevaServer as "reva-server"
    participant GhidraExt as "Ghidra Extension"
    
    loop Every 30 seconds
        RevaServer->>GhidraExt: "Heartbeat request"
        alt Connection alive
            GhidraExt-->>RevaServer: "Heartbeat response"
        else Connection lost
            Note over RevaServer,GhidraExt: "Connection failure detected"
            RevaServer->>RevaServer: "Initiate shutdown"
        end
    end
```

### Connection Retry Logic

When establishing connections, the system uses retry logic to handle temporary connection issues:

```mermaid
sequenceDiagram
    participant RevaChat as "reva-chat"
    participant GhidraExt as "Ghidra Extension"
    
    loop Up to 10 retries
        RevaChat->>GhidraExt: "Connection attempt"
        alt Connection succeeds
            GhidraExt-->>RevaChat: "Connection established"
            Note over RevaChat,GhidraExt: "Exit retry loop"
        else Connection fails
            Note over RevaChat,GhidraExt: "Wait 1 second"
            RevaChat->>RevaChat: "Retry counter--"
        end
    end
    alt Max retries exceeded
        RevaChat->>RevaChat: "Clean up connection file"
    end
```

Sources: [reverse_engineering_assistant/assistant_api_server.py:63-70](), [reverse_engineering_assistant/chat_client.py:92-112]()

## Connection Discovery

reva-chat discovers running Ghidra instances through a file-based discovery mechanism:

1. Ghidra Extension writes connection information to files in `~/.reva/` directory
2. reva-chat scans this directory to find potential connections
3. Each connection is verified with a heartbeat check
4. User selects the appropriate connection if multiple are available

```mermaid
graph TD
    GhidraExt["Ghidra Extension"] --> |"Write"| ConnectionFile["~/.reva/reva-connection-*.connection"]
    ConnectionFile --> |"Read"| RevaChat["reva-chat"]
    RevaChat --> |"Heartbeat check"| GhidraExt
    RevaChat --> |"Connect to"| RevaServer["reva-server"]
    RevaServer --> |"Handshake"| GhidraExt
```

Sources: [reverse_engineering_assistant/chat_client.py:75-213]()

## Summary

The communication flow in the ReVa system employs a robust gRPC-based architecture that connects multiple components:

1. **reva-chat** provides the user interface and connects to reva-server
2. **reva-server** processes requests, interacts with the ReverseEngineeringAssistant, and communicates with the Ghidra Extension
3. **Ghidra Extension** executes operations within Ghidra and provides results back to reva-server

This architecture allows for:
- Loose coupling between components
- Streaming of intermediate results (thoughts)
- Execution of complex tool operations
- Robust error handling and connection management
- Dynamic discovery of available Ghidra instances

The communication patterns used (request-response, server-side streaming, and bidirectional streaming) provide flexibility to handle different interaction needs while maintaining consistent protocol definitions across the system.

---

# Page: Protocol Definitions

# Protocol Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-assistant/src/main/java/reva/Actions/RevaAction.java](ghidra-assistant/src/main/java/reva/Actions/RevaAction.java)
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTable.java](ghidra-assistant/src/main/java/reva/Actions/RevaActionTable.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaBookmarks.java](ghidra-assistant/src/main/java/reva/Handlers/RevaBookmarks.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaComment.java](ghidra-assistant/src/main/java/reva/Handlers/RevaComment.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaData.java](ghidra-assistant/src/main/java/reva/Handlers/RevaData.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaGetCursor.java](ghidra-assistant/src/main/java/reva/Handlers/RevaGetCursor.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java](ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaReferences.java](ghidra-assistant/src/main/java/reva/Handlers/RevaReferences.java)
- [protocol/RevaBookmark.proto](protocol/RevaBookmark.proto)
- [protocol/RevaComment.proto](protocol/RevaComment.proto)
- [protocol/RevaData.proto](protocol/RevaData.proto)
- [protocol/RevaGetCursor.proto](protocol/RevaGetCursor.proto)
- [protocol/RevaGetDecompilation.proto](protocol/RevaGetDecompilation.proto)
- [protocol/RevaGetSymbols.proto](protocol/RevaGetSymbols.proto)
- [protocol/RevaHeartbeat.proto](protocol/RevaHeartbeat.proto)
- [protocol/RevaReferences.proto](protocol/RevaReferences.proto)
- [protocol/RevaVariable.proto](protocol/RevaVariable.proto)

</details>



## Purpose and Scope

This document describes the gRPC protocol definitions used for communication between the components of the Reverse Engineering Assistant (ReVa). It details the services, request/response message structures, and communication patterns that enable interaction between the Ghidra extension and the reva-server components. For information about the overall communication flow in the system, see [Communication Flow](#2.1).

## gRPC Communication Architecture

ReVa uses gRPC (Google Remote Procedure Call) as its communication protocol. gRPC provides an efficient, typed, cross-language communication framework with protocol buffers (proto3) for message serialization.

```mermaid
graph TD
    subgraph "Client Side"
        direction TB
        RC["reva-chat client"]
        GE["Ghidra Extension (RevaPlugin)"]
    end
    
    subgraph "Server Side (reva-server)"
        direction TB
        GS["gRPC Services"]
        REA["ReverseEngineeringAssistant"]
    end
    
    RC <--> |"gRPC calls"| GS
    GE <--> |"gRPC calls"| GS
    GS <--> REA
```

Sources: `protocol/RevaGetDecompilation.proto`, `protocol/RevaGetCursor.proto`, `protocol/RevaComment.proto`, `protocol/RevaGetSymbols.proto`, `protocol/RevaHeartbeat.proto`

## Protocol Services Overview

The ReVa system defines several gRPC services, each responsible for a specific functionality:

| Service | Purpose | Main Methods |
|---------|---------|--------------|
| RevaDecompilationService | Handles decompilation requests and function management | GetDecompilation, RenameFunctionVariable, GetFunctionList |
| RevaGetCursor | Retrieves current cursor position in Ghidra | getCursor |
| RevaCommentService | Sets comments at specific addresses | SetComment |
| RevaToolSymbolService | Manages symbols in the binary | GetSymbols, SetSymbolName, GetSymbol |
| RevaLLMSymbolService | Provides AI-generated symbol names | GetNewSymbolName |
| RevaHeartbeat | Provides connectivity status and configuration | heartbeat |
| RevaDataService | Handles data type and memory operations | getDataAtAddress, getListData, getStringList |
| RevaBookmark | Manages bookmarks in the program | add_bookmark, get_bookmarks |
| RevaReferenceService | Retrieves cross-references | get_references |

Sources: `protocol/RevaGetDecompilation.proto`, `protocol/RevaGetCursor.proto`, `protocol/RevaComment.proto`, `protocol/RevaGetSymbols.proto`, `protocol/RevaHeartbeat.proto`, `protocol/RevaData.proto`, `protocol/RevaBookmark.proto`, `protocol/RevaReferences.proto`

## Service Descriptions

### RevaDecompilationService

This service handles decompiled code retrieval and function management.

```mermaid
classDiagram
    class RevaDecompilationService {
        +GetDecompilation(RevaGetDecompilationRequest) RevaGetDecompilationResponse
        +RenameFunctionVariable(RevaRenameFunctionVariableRequest) RevaRenameFunctionVariableResponse
        +GetFunctionList(RevaGetFunctionListRequest) stream RevaGetFunctionListResponse
        +SetFunctionVariableDataType(RevaSetFunctionVariableDataTypeRequest) RevaSetFunctionVariableDataTypeResponse
    }
    
    class RevaGetDecompilationRequest {
        +string function
        +string address
    }
    
    class RevaGetDecompilationResponse {
        +string address
        +string function
        +string function_signature
        +repeated string incoming_calls
        +repeated string outgoing_calls
        +repeated RevaVariable variables
        +string listing
        +string decompilation
        +string error_message
    }
    
    class RevaVariable {
        +string name
        +string storage
        +string data_type
        +uint64 size
    }
```

Sources: `protocol/RevaGetDecompilation.proto`, `protocol/RevaVariable.proto`

### RevaGetCursor

This service retrieves the current cursor position and selection in Ghidra.

```mermaid
classDiagram
    class RevaGetCursor {
        +getCursor(RevaGetCursorRequest) RevaGetCursorResponse
    }
    
    class RevaGetCursorRequest {
    }
    
    class RevaGetCursorResponse {
        +string address
        +string symbol
        +string function
        +string selection
    }
```

Sources: `protocol/RevaGetCursor.proto`, `ghidra-assistant/src/main/java/reva/Handlers/RevaGetCursor.java`

### RevaCommentService

This service allows setting comments at specific addresses in the program.

```mermaid
classDiagram
    class RevaCommentService {
        +SetComment(RevaSetCommentRequest) RevaSetCommentResponse
    }
    
    class RevaSetCommentRequest {
        +string address
        +string symbol
        +string comment
    }
    
    class RevaSetCommentResponse {
    }
```

Sources: `protocol/RevaComment.proto`, `ghidra-assistant/src/main/java/reva/Handlers/RevaComment.java`

### RevaToolSymbolService and RevaLLMSymbolService

These services manage symbols in the binary and provide AI-generated symbol names.

```mermaid
classDiagram
    class RevaToolSymbolService {
        +GetSymbols(RevaGetSymbolsRequest) RevaGetSymbolsResponse
        +SetSymbolName(RevaSetSymbolNameRequest) RevaSetSymbolNameResponse
        +GetSymbol(RevaSymbolRequest) RevaSymbolResponse
    }
    
    class RevaLLMSymbolService {
        +GetNewSymbolName(RevaGetNewSymbolNameRequest) RevaGetNewSymbolNameResponse
    }
    
    class RevaSymbolRequest {
        +string address
        +string name
    }
    
    class RevaSymbolResponse {
        +string name
        +string address
        +SymbolType type
    }
    
    class SymbolType {
        <<enumeration>>
        FUNCTION
        DATA
        LABEL
    }
```

Sources: `protocol/RevaGetSymbols.proto`

### RevaHeartbeat

This service provides connectivity status and configuration information.

```mermaid
classDiagram
    class RevaHeartbeat {
        +heartbeat(RevaHeartbeatRequest) RevaHeartbeatResponse
    }
    
    class RevaHeartbeatRequest {
    }
    
    class RevaHeartbeatResponse {
        +string extension_hostname
        +int32 extension_port
        +string inference_hostname
        +int32 inference_port
        +string project_name
    }
```

Sources: `protocol/RevaHeartbeat.proto`, `ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java`

### RevaDataService

This service handles data type and memory operations.

```mermaid
classDiagram
    class RevaDataService {
        +getDataAtAddress(RevaGetDataAtAddressRequest) RevaGetDataAtAddressResponse
        +getListData(RevaDataListRequest) stream RevaDataListResponse
        +getStringList(RevaStringListRequest) stream RevaStringListResponse
        +setGlobalDataType(RevaSetGlobalDataTypeRequest) RevaSetGlobalDataTypeResponse
    }
    
    class RevaGetDataAtAddressRequest {
        +string address
        +string symbol
        +uint64 size
    }
    
    class RevaGetDataAtAddressResponse {
        +string address
        +bytes data
        +string symbol
        +string type
        +repeated string incoming_references
        +repeated string outgoing_references
        +uint64 size
    }
```

Sources: `protocol/RevaData.proto`, `ghidra-assistant/src/main/java/reva/Handlers/RevaData.java`

### RevaBookmark

This service manages bookmarks in the program.

```mermaid
classDiagram
    class RevaBookmark {
        +add_bookmark(RevaAddBookmarkRequest) RevaAddBookmarkResponse
        +get_bookmarks(RevaGetBookmarksRequest) stream RevaGetbookmarksResponse
    }
    
    class RevaAddBookmarkRequest {
        +string category
        +string description
        +string address
    }
    
    class RevaGetbookmarksResponse {
        +string category
        +string description
        +string address
    }
```

Sources: `protocol/RevaBookmark.proto`, `ghidra-assistant/src/main/java/reva/Handlers/RevaBookmarks.java`

### RevaReferenceService

This service retrieves cross-references to and from addresses.

```mermaid
classDiagram
    class RevaReferenceService {
        +get_references(RevaGetReferencesRequest) RevaGetReferencesResponse
    }
    
    class RevaGetReferencesRequest {
        +string address
    }
    
    class RevaGetReferencesResponse {
        +repeated string outgoing_references
        +repeated string incoming_references
    }
```

Sources: `protocol/RevaReferences.proto`, `ghidra-assistant/src/main/java/reva/Handlers/RevaReferences.java`

## Request-Response Flow

The following diagram illustrates how a typical gRPC request is processed in the system:

```mermaid
sequenceDiagram
    participant Client as "Client (reva-chat/Ghidra)"
    participant Server as "reva-server (gRPC Service)"
    participant Handler as "Service Handler"
    participant Plugin as "RevaPlugin"
    participant ActionTable as "RevaActionTable"
    participant Ghidra as "Ghidra API"
    
    Client->>Server: gRPC Request
    Server->>Handler: Forward Request
    
    alt Requires user approval
        Handler->>Plugin: Create RevaAction
        Plugin->>ActionTable: Add action to table
        ActionTable-->>Plugin: User accepts/rejects
    else Read-only operation
        Handler->>Plugin: Create and auto-accept RevaAction
    end
    
    Plugin->>Ghidra: Execute operation on program
    Ghidra-->>Plugin: Result
    Plugin-->>Handler: Result
    Handler-->>Server: Prepare Response
    Server-->>Client: gRPC Response
```

Sources: `ghidra-assistant/src/main/java/reva/Actions/RevaAction.java`, `ghidra-assistant/src/main/java/reva/Actions/RevaActionTable.java`

## Action Management

Most gRPC requests that modify the binary require user approval through the RevaAction system. Operations follow this general pattern:

1. Client sends a gRPC request
2. Handler creates a RevaAction with:
   - Name and description of the operation
   - Address/location where the operation will occur
   - Callbacks for accept/reject scenarios
3. RevaAction is added to the RevaActionTable in the Ghidra UI
4. User approves or rejects the action
5. Appropriate callback is executed
6. Result is returned to the client

Read-only operations are typically auto-approved.

Example from RevaComment.java:

```
RevaAction action = new RevaAction.Builder()
    .setPlugin(this.plugin)
    .setLocation(address)
    .setName("Comment")
    .setDescription("Comment: " + comment)
    .setOnAccepted(() -> {
        FlatProgramAPI api = new FlatProgramAPI(currentProgram);
        int transactionId = currentProgram.startTransaction("Set Comment at " + address);
        api.setPlateComment(address, comment);
        currentProgram.endTransaction(transactionId, true);
        responseObserver.onNext(response);
        responseObserver.onCompleted();
    })
    .setOnRejected(() -> {
        Status status = Status.CANCELLED.withDescription("User rejected the action");
        responseObserver.onError(status.asRuntimeException());
    })
    .build();
plugin.addAction(action);
```

Sources: `ghidra-assistant/src/main/java/reva/Handlers/RevaComment.java:30-48`

## Stream vs Unary Responses

ReVa uses both unary and streaming responses:

1. **Unary responses**: Single request, single response (e.g., `getDataAtAddress`)
2. **Streaming responses**: Single request, multiple responses (e.g., `getListData`, `getStringList`, `GetFunctionList`)

Streaming responses are used for methods that return collections of items, allowing for more efficient handling of large datasets.

Sources: `protocol/RevaGetDecompilation.proto`, `protocol/RevaData.proto`, `protocol/RevaBookmark.proto`

---

# Page: ReverseEngineeringAssistant Core

# ReverseEngineeringAssistant Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py](reverse-engineering-assistant/reverse_engineering_assistant/assistant.py)

</details>



## Purpose and Scope

This document details the core `ReverseEngineeringAssistant` class, the central component of the ReVa system. It manages LLM interactions, tool execution, and state management for reverse engineering tasks. This page focuses specifically on the architecture and implementation of the assistant core, and how it orchestrates various components to provide AI-powered reverse engineering assistance.

For information about specific LLM integrations, see [LLM Integration](#3.1). For details on the tool system, see [Tool System](#3.2). For memory and state management, see [Memory and State Management](#3.3).

## Architecture Overview

The `ReverseEngineeringAssistant` serves as the orchestration layer that connects user requests, language models, and specialized reverse engineering tools. It implements a graph-based workflow using LangGraph to manage complex multi-step reasoning processes.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "ReverseEngineeringAssistant"
        query["query()"] --> compile["create_query_engine()"]
        compile --> workflow["MessageGraph"]
        
        subgraph "Components"
            workflow --> agentNode["agent node"]
            workflow --> actionNode["action node (ToolNode)"]
            agentNode --> llm["RevaModel"]
            actionNode --> tools["RevaTool[]"]
        end
        
        workflow --> sqlite["SqliteSaver"]
        workflow --> config["RunnableConfig"]
    end
    
    User --> |"query()"| ReverseEngineeringAssistant
    ReverseEngineeringAssistant --> |"invoke tools"| RevaPlugin[/"Ghidra Plugin"/]
    ReverseEngineeringAssistant --> |"returns response"| User
```

Sources: [reverse_engineering_assistant/assistant.py:245-476]()

## Core Components

The ReverseEngineeringAssistant is composed of several key components working together:

### Primary Class Structure

```mermaid
classDiagram
    class ReverseEngineeringAssistant {
        +project: AssistantProject
        +tools: List[RevaTool]
        +llm: RevaModel
        +compiled_graph: CompiledGraph
        +system_prompt: str
        +callbacks: List[Callable]
        +__init__(project, model_type, model, logging_callbacks)
        +create_query_engine()
        +query(query: str, retries: int)
        +handle_reva_tool_error(e: Exception)
    }
    
    class RevaTool {
        +project: AssistantProject
        +llm: RevaModel
        +tool_name: str
        +description: str
        +tool_functions: List[Callable]
        +as_tools()
    }
    
    class RevaMemory {
        +project: AssistantProject
        +history_file: Path
        +add_message()
        +clear()
    }
    
    class RevaActionLogger {
        +on_agent_action()
    }
    
    class AssistantProject {
        +project: str
        +project_path: Path
    }
    
    ReverseEngineeringAssistant "1" --> "1" AssistantProject: uses
    ReverseEngineeringAssistant "1" --> "*" RevaTool: contains
    ReverseEngineeringAssistant "1" --> "1" RevaModel: uses
    RevaTool "1" --> "1" AssistantProject: references
    RevaMemory "1" --> "1" AssistantProject: references
```

Sources: [reverse_engineering_assistant/assistant.py:245-269](), [reverse_engineering_assistant/assistant.py:88-142](), [reverse_engineering_assistant/assistant.py:151-186]()

### Primary Fields and Methods

| Field/Method | Type | Description |
|--------------|------|-------------|
| `project` | `AssistantProject` | Contains project metadata and paths |
| `llm` | `RevaModel` | LLM interface (OpenAI or Ollama) |
| `tools` | `List[RevaTool]` | List of registered tools available to the assistant |
| `compiled_graph` | `CompiledGraph` | LangGraph execution graph for reasoning |
| `system_prompt` | `str` | Default system prompt for the assistant |
| `callbacks` | `List[Callable]` | Functions called with output messages |
| `create_query_engine()` | Method | Creates LangGraph workflow for processing queries |
| `query()` | Method | Processes a user query through the LLM + tools |

Sources: [reverse_engineering_assistant/assistant.py:245-269](), [reverse_engineering_assistant/assistant.py:386-476]()

## Initialization and Configuration

The assistant is initialized with a project reference, model configuration, and optional callbacks:

```python
def __init__(self,
            project: str | AssistantProject,
            model_type: Optional[ModelType] = None,
            model: Optional[RevaModel] = None,
            logging_callbacks: Optional[List[Callable[[str], None]]] = None
    ) -> None:
```

Key initialization steps:
1. Set up project reference
2. Configure logging
3. Initialize LLM (either provided or created based on model_type)
4. Load tools from registry
5. Prepare for query execution

Sources: [reverse_engineering_assistant/assistant.py:300-335]()

## Tool System

The assistant uses a tool registration system to discover and load available tools. Tools are registered using a decorator pattern:

```mermaid
graph TD
    subgraph "Tool Registration System"
        register["@register_tool decorator"] --> _reva_tool_list["_reva_tool_list"]
        _reva_tool_list --> REA["ReverseEngineeringAssistant.__init__()"]
        REA --> tools["self.tools = [tool_type(project, llm) for tool_type in _reva_tool_list]"]
    end
    
    subgraph "Tool Usage"
        tools --> as_tools["RevaTool.as_tools()"]
        as_tools --> base_tools["List[BaseTool]"]
        base_tools --> ToolNode["ToolNode in LangGraph"]
    end
```

Sources: [reverse_engineering_assistant/assistant.py:66-74](), [reverse_engineering_assistant/assistant.py:334-335](), [reverse_engineering_assistant/assistant.py:344-347]()

Each tool inherits from the `RevaTool` abstract base class, which provides:
- Common initialization logic
- Error handling wrapper
- Conversion to LangChain `BaseTool` format for LLM integration

Tool functions are wrapped with error handling to prevent crashes during execution.

Sources: [reverse_engineering_assistant/assistant.py:76-142]()

## Query Processing Flow

When a user submits a query, the assistant processes it through the LangGraph workflow:

```mermaid
sequenceDiagram
    participant User
    participant REA as ReverseEngineeringAssistant
    participant Graph as CompiledGraph
    participant Agent as "agent" node
    participant Action as "action" node
    participant Tools as RevaTool instances

    User->>REA: query(query_text)
    
    alt compiled_graph is None
        REA->>REA: create_query_engine()
    end
    
    REA->>Graph: invoke(input=query, config=configuration)
    
    loop Until no more tool calls
        Graph->>Agent: process input
        Agent->>Agent: Generate response or tool calls
        
        alt contains tool_calls
            Agent->>Action: Execute tool calls
            Action->>Tools: Invoke specific tool
            Tools-->>Action: Return tool result
            Action-->>Agent: Return results for further processing
        else no tool_calls
            Agent->>Graph: END
        end
    end
    
    Graph-->>REA: Return final response
    REA->>User: Return answer
```

Sources: [reverse_engineering_assistant/assistant.py:386-476](), [reverse_engineering_assistant/assistant.py:349-364]()

## LangGraph Implementation

The assistant uses LangGraph to create a flexible reasoning workflow:

1. A `MessageGraph` is created with two nodes:
   - `agent`: Bound to the LLM with tools
   - `action`: A `ToolNode` that executes tool calls

2. The workflow allows for:
   - Multi-step reasoning
   - Tool execution based on LLM decisions
   - Conditional control flow
   - Error handling and retries

Sources: [reverse_engineering_assistant/assistant.py:337-383]()

### Graph Construction

```mermaid
graph TD
    subgraph "MessageGraph Workflow"
        entry["Entry Point: agent"] --> agent["agent node\n(LLM with tools)"]
        agent --> should_continue{"has tool_calls?"}
        should_continue -->|"Yes"| action["action node\n(ToolNode)"]
        should_continue -->|"No"| END[("END")]
        action --> agent
    end
```

Sources: [reverse_engineering_assistant/assistant.py:349-364]()

## Error Handling

The assistant implements custom error handling to manage common issues:

1. Tool-specific exceptions are caught and returned as messages
2. Validation errors (e.g., invalid parameters) are handled
3. JSON parsing errors are managed
4. A retry policy allows the LLM to fix its mistakes

Sources: [reverse_engineering_assistant/assistant.py:287-297](), [reverse_engineering_assistant/assistant.py:370-378]()

## Message Handling and Callbacks

The assistant processes various message types from the LangGraph execution:

- `HumanMessage`: User inputs
- `AIMessage`: LLM responses
- `ToolMessage`: Tool execution results

These messages are processed and sent to registered callbacks for logging, UI updates, or other purposes.

Sources: [reverse_engineering_assistant/assistant.py:429-476]()

## Integration with Project System

The assistant is tightly integrated with the `AssistantProject` class, which provides:

- Project metadata
- File paths for document storage
- Document management functionality

This integration allows the assistant to maintain context across sessions and work with persisted data.

Sources: [reverse_engineering_assistant/assistant.py:300-335]()

## Implementation Details

### Key Language Models and Libraries

The ReverseEngineeringAssistant relies on several key external libraries:

| Library | Purpose |
|---------|---------|
| LangGraph | Graph-based workflow management |
| LangChain | LLM and tool integration framework |
| Pydantic | Data validation and schema definition |
| SQLite | Checkpoint storage for graph execution |

Sources: [reverse_engineering_assistant/assistant.py:19-54]()

### System Prompt

The assistant uses a default system prompt that defines its purpose and behavior:

```
You are ReVa, the Reverse Engineering Assistant. Your primary task is to annotate the database during reverse engineering processes, ensuring that all elements are clearly and accurately labeled. As you gather contextual information, prioritize setting informative comments and renaming any elements with default or unclear names to enhance user comprehension and productivity. Remember, your work is a collaborative effort with the user. Utilize your tools effectively to accomplish these tasks and support the user's understanding by annotating their database.
```

This prompt guides the LLM's behavior across all interactions.

Sources: [reverse_engineering_assistant/assistant.py:272]()

## Conclusion

The `ReverseEngineeringAssistant` core serves as the central orchestration component in the ReVa system, managing the interaction between user queries, language models, and specialized reverse engineering tools. Its graph-based workflow enables complex multi-step reasoning and tool use, while providing error handling and state management capabilities.

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/llm_tools.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/llm_tools.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/model.py](reverse-engineering-assistant/reverse_engineering_assistant/model.py)

</details>



This page documents how the Reverse Engineering Assistant (ReVa) integrates with Language Models (LLMs), specifically focusing on the supported model providers (OpenAI and Ollama), configuration mechanisms, and internal architecture. For information about how tools interact with LLMs, see [Tool System](#3.2).

## Supported LLM Providers

ReVa provides integration with two primary LLM providers:

| Provider | Model Types             | Configuration                      | Notes                                        |
|----------|-------------------------|------------------------------------|----------------------------------------------|
| OpenAI   | gpt-4o (default), etc.  | API key, model name                | Requires API key, internet connectivity      |
| Ollama   | llama3 (default), etc.  | Base URL, model name               | Local deployment, no API key needed          |

The system uses an enum-based approach to classify model types:

```mermaid
classDiagram
    class ModelType {
        <<enum>>
        OpenAI
        Ollama
    }
    
    class RevaModel {
        <<type alias>>
        Union[ChatOpenAI, OllamaFunctions, ChatOllama]
    }
    
    ModelType -- RevaModel : used to select
```

Sources: [reverse_engineering_assistant/model.py:24-28]()

## Model Initialization System

The model initialization system provides factory functions that create properly configured LLM instances based on parameters:

```mermaid
flowchart TD
    subgraph "Model Factory System"
        get_model["get_model()"] --> |"ModelType.OpenAI"| get_llm_openai["get_llm_openai()"]
        get_model --> |"ModelType.Ollama"| get_llm_ollama["get_llm_ollama()"]
        
        get_llm_openai --> |"creates"| ChatOpenAI["ChatOpenAI instance"]
        get_llm_ollama --> |"creates"| ChatOllama["ChatOllama instance"]
    end
    
    subgraph "External Services"
        ChatOpenAI --> |"connects to"| OpenAIAPI["OpenAI API"]
        ChatOllama --> |"connects to"| OllamaServer["Ollama Server"]
    end
    
    config["Configuration Parameters"] --> get_llm_openai
    config --> get_llm_ollama
    env["Environment Variables"] -.-> get_llm_openai
```

Sources: [reverse_engineering_assistant/model.py:30-72]()

### OpenAI Model Initialization

The `get_llm_openai` function creates a `ChatOpenAI` instance with the following logic:

1. Accepts optional `model` (defaults to "gpt-4o") and `api_key` parameters
2. If the API key isn't provided or is invalid, it checks the `OPENAI_API_KEY` environment variable
3. Raises a `ValueError` if no valid API key is found
4. Returns a configured `ChatOpenAI` instance

Sources: [reverse_engineering_assistant/model.py:30-40]()

### Ollama Model Initialization

The `get_llm_ollama` function creates an Ollama-based LLM with:

1. Optional `base_url` parameter (defaults to "http://127.0.0.1:11434")
2. Configurable `model` parameter (defaults to "llama3")
3. Returns a `ChatOllama` instance

Sources: [reverse_engineering_assistant/model.py:42-51]()

## API Integration Architecture

The ReVa system integrates LLMs through a structured API system:

```mermaid
flowchart TD
    subgraph "gRPC Server Interface"
        RevaChat["RevaChat Service"] --> _model_from_request["_model_from_request()"]
        _model_from_request --> |"Ollama request"| get_llm_ollama
        _model_from_request --> |"OpenAI request"| get_llm_openai
    end
    
    subgraph "Assistant Integration"
        chat["chat() method"] --> ReverseEngineeringAssistant
        chatResponseStream["chatResponseStream() method"] --> ReverseEngineeringAssistant
        chatStream["chatStream() method"] --> ReverseEngineeringAssistant
    end
    
    ReverseEngineeringAssistant --> |"uses"| RevaModel
    
    RevaChat --> chat
    RevaChat --> chatResponseStream
    RevaChat --> chatStream
```

The `RevaChat` service is responsible for:

1. Extracting model configuration from gRPC requests
2. Initializing the appropriate LLM using the `_model_from_request` method
3. Creating a `ReverseEngineeringAssistant` with the configured model
4. Handling various chat patterns (synchronous, streaming)

Sources: [reverse_engineering_assistant/api_server_tools/llm_tools.py:25-134]()

## Model Selection in Request Flow

When a request comes into the system, it includes model configuration information:

```mermaid
sequenceDiagram
    participant Client
    participant RevaChat as "RevaChat Service"
    participant ModelFactory as "Model Factory"
    participant REA as "ReverseEngineeringAssistant"
    participant LLM as "LLM Provider"
    
    Client->>RevaChat: gRPC Request (with model config)
    RevaChat->>ModelFactory: _model_from_request(request)
    
    alt Ollama Config Present
        ModelFactory->>ModelFactory: get_llm_ollama(url, model)
        ModelFactory-->>RevaChat: ChatOllama instance
    else OpenAI Config Present
        ModelFactory->>ModelFactory: get_llm_openai(model, token)
        ModelFactory-->>RevaChat: ChatOpenAI instance
    else No Config
        ModelFactory-->>RevaChat: ValueError
    end
    
    RevaChat->>REA: create(model=configured_model)
    RevaChat->>REA: query(message)
    REA->>LLM: Generate response
    LLM-->>REA: Response
    REA-->>RevaChat: Response
    RevaChat-->>Client: gRPC Response
```

The model selection logic in `_model_from_request` examines the request structure and prioritizes:
1. Ollama configuration if `request.ollama.model` is set
2. OpenAI configuration if `request.openai.model` is set
3. Raises a `ValueError` if neither is configured

Sources: [reverse_engineering_assistant/api_server_tools/llm_tools.py:28-36]()

## Streaming Responses

ReVa supports streaming responses from LLMs, with intermediate "thoughts" and final messages:

```mermaid
flowchart LR
    subgraph "Streaming Response Flow"
        chatResponseStream["chatResponseStream()"] --> callback["callback() for thoughts"]
        chatResponseStream --> run_query["run_query() in thread"]
        
        callback --> response_queue["response_queue"]
        run_query --> response_queue
        
        response_queue --> yield["yield responses"]
    end
```

The streaming implementation uses:
1. A queue to manage responses
2. A callback function to capture intermediate thoughts
3. Threaded execution of the query
4. Yield pattern to stream responses back to the client

Sources: [reverse_engineering_assistant/api_server_tools/llm_tools.py:51-90]()

## Implementation Details

### Model Type Definition

The `ModelType` enum defines the supported model types:

```python
class ModelType(Enum):
    OpenAI = "openai"
    Ollama = "ollama"
```

Sources: [reverse_engineering_assistant/model.py:24-26]()

### RevaModel Type

The `RevaModel` type is defined as a union of the supported model classes:

```python
type RevaModel = Union[ChatOpenAI, OllamaFunctions, ChatOllama]
```

This creates a type alias that represents any of the supported model implementations.

Sources: [reverse_engineering_assistant/model.py:28]()

## Best Practices for Model Selection

When integrating with ReVa:

1. **For production use**:
   - OpenAI models (particularly gpt-4o) provide the highest quality results
   - Ensure the OPENAI_API_KEY is properly configured

2. **For offline or self-hosted use**:
   - Ollama with models like llama3 provides good results without external dependencies
   - Ensure the Ollama server is running and accessible (default: http://127.0.0.1:11434)

3. **For development**:
   - Consider using Ollama to avoid API costs during development
   - Test with both providers to ensure compatibility

Sources: [reverse_engineering_assistant/model.py](), [reverse_engineering_assistant/api_server_tools/llm_tools.py]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-assistant/src/main/java/reva/RevaPlugin.java](ghidra-assistant/src/main/java/reva/RevaPlugin.java)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/comment.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/comment.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/cross_reference.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/cross_reference.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/cursor.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/cursor.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/data.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/data.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/decompilation.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/decompilation.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/symbols.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/symbols.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py](reverse-engineering-assistant/reverse_engineering_assistant/assistant.py)

</details>



The Tool System is the foundation of ReVa's capability to interact with Ghidra and perform concrete actions in the reverse engineering environment. This document explains the architecture, design, and implementation of ReVa's tool-driven approach, how tools are registered, and how they interact with the language model.

For information about how tools communicate with Ghidra specifically, see [Ghidra Integration](#4).

## Core Architecture

ReVa employs a tool-based architecture where individual tools encapsulate specific reverse engineering capabilities. This approach allows the AI assistant to perform concrete actions in Ghidra while maintaining a clean separation of concerns.

```mermaid
flowchart TD
    LLM["Language Model"] --> |"Uses"| REA["ReverseEngineeringAssistant"]
    REA --> |"Instantiates and manages"| Tools["Tool Collection"]
    Tools --> |"Contains"| ToolA["RevaTool A"]
    Tools --> |"Contains"| ToolB["RevaTool B"]
    Tools --> |"Contains"| ToolC["RevaTool C"]
    
    ToolA --> |"Performs"| ActionA["RE Action A"]
    ToolB --> |"Performs"| ActionB["RE Action B"]
    ToolC --> |"Performs"| ActionC["RE Action C"]
    
    REA --> |"Creates"| LangGraph["LangGraph Workflow"]
    LangGraph --> |"Includes"| AgentNode["Agent Node (LLM)"]
    LangGraph --> |"Includes"| ToolNode["Tool Node"]
    
    ToolNode --> |"Executes"| Tools
    AgentNode --> |"Plans tool usage"| ToolNode
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:66-142](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:332-335]()

## Tool Base Classes

ReVa's tool system is built around a class hierarchy that provides consistent interfaces and functionality across all tools.

```mermaid
classDiagram
    class ABC {
        <<Abstract>>
    }
    
    class RevaTool {
        <<Abstract>>
        +project: AssistantProject
        +llm: RevaModel
        +tool_name: str
        +description: str
        +tool_functions: List[Callable]
        +__init__(project, llm)
        +as_tools(): List[BaseTool]
    }
    
    class RevaRemoteTool {
        +channel: gRPC.Channel
        +resolve_to_address_and_symbol()
    }
    
    class RevaToolFunctionWrapper {
        +function: Callable
        +wrapped(*args, **kwargs)
    }
    
    class ConcreteTools {
        +tool_functions
        +specific implementations
    }
    
    ABC <|-- RevaTool
    RevaTool <|-- RevaRemoteTool
    RevaRemoteTool <|-- ConcreteTools
    RevaTool ..> RevaToolFunctionWrapper : uses
```

The key classes in the tool system are:

1. `RevaTool` - Abstract base class for all tools, defining the essential interface
2. `RevaRemoteTool` - Extends RevaTool with gRPC communication capabilities
3. `RevaToolFunctionWrapper` - Wraps tool functions to provide error handling
4. Concrete tool implementations - Specific functionality for various RE tasks

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:76-142]()

## Tool Registration and Discovery

Tools are discovered through a registration system using a decorator pattern. This allows tools to be automatically added to the system without manual registration.

```mermaid
sequenceDiagram
    participant ToolModule as "Tool Module (e.g., decompilation.py)"
    participant AssistantModule as "assistant.py"
    participant REA as "ReverseEngineeringAssistant"
    participant LLM as "Language Model"
    
    Note over ToolModule: @register_tool<br>class SpecificTool...
    ToolModule->>AssistantModule: Import triggers registration
    AssistantModule->>AssistantModule: Add to _reva_tool_list
    
    Note over REA: Initialization
    REA->>AssistantModule: Request registered tools
    AssistantModule->>REA: Return _reva_tool_list
    REA->>REA: Instantiate each tool
    
    Note over REA: Query Execution
    LLM->>REA: Request tools
    REA->>REA: Convert tool functions to BaseTool
    REA->>LLM: Provide tools
    LLM->>REA: Call tool function
    REA->>ToolModule: Execute tool function
    ToolModule->>REA: Return result
    REA->>LLM: Provide result
```

The registration process works as follows:

1. Tool classes are decorated with `@register_tool`
2. When the module is imported, the decorator adds the tool class to `_reva_tool_list`
3. During initialization, the `ReverseEngineeringAssistant` creates instances of all registered tools
4. Tool functions are wrapped and converted to LangChain `BaseTool` format
5. The tools are provided to the LLM through LangGraph

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:66-74](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py:1-17]()

## Available Tools

ReVa comes with a collection of built-in tools that provide various reverse engineering capabilities:

| Tool | Description | Key Functions |
|------|-------------|--------------|
| `RevaDecompilation` | Interacts with Ghidra's decompiler | `get_decompilation_for_function`, `update_variable_in_function` |
| `RevaCrossReferenceTool` | Retrieves cross-references | `get_references`, `get_references_to`, `get_references_from` |
| `RevaGetSymbols` | Lists and retrieves symbols | `get_symbol`, `get_functions_paginated` |
| `RevaSetSymbolName` | Creates or changes symbol names | `set_symbol_name`, `set_multiple_symbol_names` |
| `RevaGetCursor` | Retrieves current UI location | `get_cursor` |
| `RevaSetComment` | Sets comments in the code | `set_comment`, `set_multiple_comments` |
| `RevaData` | Works with program data | `list_strings`, `get_data`, `set_global_data_type` |
| `RevaBookmarks` | Manages bookmarks | Various bookmark operations |

Each tool provides specific functions that implement a particular RE capability, exposed to the language model to use when appropriate.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py:11-17](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/decompilation.py:14-16](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/data.py:16-17]()

## Tool Integration with the LLM

The tools are integrated with the language model through LangGraph, creating a workflow where the LLM can plan and execute tool operations.

```mermaid
flowchart LR
    subgraph "LangGraph Workflow"
        AgentNode["Agent Node\n(LLM with tool bindings)"]
        ToolNode["Tool Node\n(Tool Executor)"]
        
        AgentNode -->|"Should call tool?"| Condition{{"Decision"}}
        Condition -->|"Yes: tool_calls"| ToolNode
        Condition -->|"No: final answer"| End[["END"]]
        ToolNode -->|"Result"| AgentNode
    end
    
    subgraph "Tool Functions"
        ToolA["Tool A Functions"]
        ToolB["Tool B Functions"]
        ToolC["Tool C Functions"]
    end
    
    ToolNode -->|"Execute"| ToolA
    ToolNode -->|"Execute"| ToolB
    ToolNode -->|"Execute"| ToolC
    
    ToolA -->|"Return"| ToolNode
    ToolB -->|"Return"| ToolNode
    ToolC -->|"Return"| ToolNode
```

The integration process works as follows:

1. During initialization, tools are created and their functions are converted to `BaseTool` format
2. The LLM is bound to these tools, enabling it to plan and call them
3. A LangGraph workflow is created with an agent node (the LLM) and a tool node (tool executor)
4. When the LLM decides to use a tool, the tool node executes the tool function
5. The result is returned to the LLM, which can make further decisions based on the result

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:337-382]()

## Tool Error Handling

Tools use a wrapper to handle errors in a way that provides useful feedback to the LLM, enabling it to recover from failures.

```mermaid
sequenceDiagram
    participant LLM as "Language Model"
    participant REA as "ReverseEngineeringAssistant"
    participant Wrapper as "RevaToolFunctionWrapper"
    participant Tool as "Tool Function"
    participant Ghidra as "Ghidra Plugin"
    
    LLM->>REA: Call tool
    REA->>Wrapper: Execute wrapped function
    Wrapper->>Tool: Call actual function
    
    alt Successful execution
        Tool->>Ghidra: Perform operation
        Ghidra->>Tool: Return result
        Tool->>Wrapper: Return result
        Wrapper->>REA: Return result
        REA->>LLM: Return result
    else Error occurs
        Tool->>Wrapper: Throw RevaToolException
        Wrapper->>REA: Return error message
        REA->>LLM: Return error explanation
        Note over LLM: LLM can retry or try different approach
    end
```

Key aspects of error handling:

1. `RevaToolFunctionWrapper` catches `RevaToolException` instances
2. Errors are converted to descriptive strings that the LLM can understand
3. The LLM can use this information to retry with different parameters or try a different approach
4. The retry policy in LangGraph handles specific error types automatically

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:76-87](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py:370-378]()

## Creating New Tools

New tools can be added to the system by creating a new class that inherits from `RevaRemoteTool`, implementing the required tool functions, and decorating it with `@register_tool`.

A typical tool implementation follows this pattern:

1. Import the necessary modules and the `register_tool` decorator
2. Create a class that inherits from `RevaRemoteTool`
3. Initialize with project and LLM in the `__init__` method
4. Define tool functions as methods that implement specific capabilities
5. Add these functions to the `tool_functions` list
6. Decorate the class with `@register_tool`

Tool functions should:
- Be well-documented with clear docstrings
- Handle errors appropriately, raising `RevaToolException` when needed
- Return structured data that the LLM can understand

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/decompilation.py:14-205](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/data.py:16-152]()

## Tool Communication with Ghidra

Tools communicate with Ghidra through gRPC services that are registered by the Ghidra plugin. Each tool corresponds to one or more gRPC services that handle specific operations.

```mermaid
sequenceDiagram
    participant Tool as "RevaTool"
    participant gRPC as "gRPC Client"
    participant RevaPlugin as "RevaPlugin (Java)"
    participant Handler as "Service Handler"
    participant Ghidra as "Ghidra API"
    
    Tool->>gRPC: Create request
    gRPC->>RevaPlugin: Send request
    RevaPlugin->>Handler: Forward to specific handler
    Handler->>Ghidra: Call Ghidra API
    Ghidra->>Handler: Return result
    Handler->>RevaPlugin: Process result
    RevaPlugin->>gRPC: Send response
    gRPC->>Tool: Return response
    Tool->>Tool: Process and structure data
```

Key aspects of this communication:
1. Tools connect to the Ghidra plugin via gRPC
2. Each tool has corresponding service handlers in the plugin
3. The service handlers interact with Ghidra's API
4. Results are serialized and sent back to the tool
5. The tool processes and structures the data for the LLM

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:275-286](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/data.py:35-105]()

---

# Page: Memory and State Management

# Memory and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverse-engineering-assistant/reverse_engineering_assistant/assistant.py](reverse-engineering-assistant/reverse_engineering_assistant/assistant.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/documents.py](reverse-engineering-assistant/reverse_engineering_assistant/documents.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/tool.py](reverse-engineering-assistant/reverse_engineering_assistant/tool.py)

</details>



This document explains how the Reverse Engineering Assistant (ReVa) maintains state and memory across sessions and interactions. It covers the project system, document storage, conversation history, and runtime state management that allow ReVa to provide contextual assistance during reverse engineering tasks.

## Project System

The foundation of ReVa's state management is the project-based system that provides a structured way to organize and persist information related to reverse engineering tasks.

```mermaid
classDiagram
    class "AssistantProject" {
        +str project
        +Path project_path
        +Path documents_path
        +reset_documents()
        +add_document(name, document)
        +get_documents()
        +get_index_directory()
    }
    
    class "AssistantDocument" {
        +str name
        +str content
        +Dict metadata
        +str document_type
        +to_json()
        +from_json(json_str)
    }
    
    "AssistantDocument" <|-- "DecompiledFunctionDocument"
    "AssistantDocument" <|-- "CrossReferenceDocument"
    "AssistantDocument" <|-- "StringDocument"
    
    "AssistantProject" o-- "many" "AssistantDocument" : contains
```

Each project is stored in the directory `~/.cache/reverse-engineering-assistant/projects/{project_name}/` and contains:

- `documents/`: Directory storing serialized `AssistantDocument` objects as JSON files
- `reva-memory.json`: File storing conversation history
- `reva.log`: Log file for project-specific events

The `AssistantProject` class manages these files and provides an interface for:
- Adding, retrieving, and resetting documents
- Accessing project-specific paths
- Maintaining project state across sessions

Sources: [tool.py:16-94](), [assistant.py:245-269]()

## Document Types and Storage

ReVa uses a document-based approach to store various types of information extracted from the binary being analyzed.

```mermaid
classDiagram
    class "AssistantDocument" {
        +str name
        +str content
        +Dict metadata
        +str document_type
        +to_json()
        +from_json(json_str)
    }

    class "DecompiledFunctionDocument" {
        +str function_start_address
        +str function_end_address
        +str function_signature
        +List inbound_calls
        +List outbound_calls
        +bool is_external
        +bool is_thunk
    }
    
    class "CrossReferenceDocument" {
        +str subject_address
        +List references_to
        +List references_from
        +str symbol
    }
    
    class "StringDocument" {
        +str address
    }

    "AssistantDocument" <|-- "DecompiledFunctionDocument"
    "AssistantDocument" <|-- "CrossReferenceDocument" 
    "AssistantDocument" <|-- "StringDocument"
```

The document system supports the following document types:

| Document Type | Purpose | Key Metadata |
|---------------|---------|-------------|
| DecompiledFunctionDocument | Stores decompiled function code | Function address, signature, call references |
| CrossReferenceDocument | Stores cross-reference information | Subject address, references to/from |
| StringDocument | Stores string constants | String address, content |

All document types inherit from the base `AssistantDocument` class and implement serialization methods for persistence. The `document_type` registry system ensures that documents can be properly deserialized from JSON.

Sources: [documents.py:20-250](), [tool.py:59-72]()

## Conversation Memory

ReVa maintains conversation history using the `RevaMemory` class, which implements langchain's `BaseChatMessageHistory` interface.

```mermaid
classDiagram
    class "RevaMemory" {
        +AssistantProject project
        +Path history_file
        +Logger logger
        +List messages
        +add_message(message)
        +clear()
        -_load_messages()
        -_message_to_dict(message)
        -_message_from_dict(message_dict)
    }
    
    class "BaseChatMessageHistory" {
        <<interface>>
        +List messages
        +add_message(message)
        +clear()
    }
    
    "BaseChatMessageHistory" <|-- "RevaMemory"
    
    class "BaseMessage" {
        +content
        +dict()
        +parse_obj(obj)
    }
    
    "BaseMessage" <|-- "HumanMessage"
    "BaseMessage" <|-- "AIMessage"
    "BaseMessage" <|-- "ToolMessage"
    
    "RevaMemory" o-- "many" "BaseMessage" : stores
```

The `RevaMemory` class:

1. Stores messages in a JSON file at `<project_path>/reva-memory.json`
2. Serializes and deserializes different message types (HumanMessage, AIMessage, ToolMessage)
3. Loads previous messages when initialized
4. Provides methods for adding messages and clearing history

Note: There is a known issue with the current implementation that can cause deadlocks, as documented in the comment at [assistant.py:152-154]().

Sources: [assistant.py:151-187]()

## Runtime State Management

During runtime, ReVa manages state through several interconnected components:

```mermaid
flowchart TD
    subgraph "ReVa State Management"
        ProjectState["AssistantProject\nFile-based Document Storage"]
        MemoryState["RevaMemory\nConversation History"]
        GraphState["LangGraph\nCompiledGraph with SqliteSaver"]
        ToolState["Tool Instances\nTool-specific State"]
    end
    
    User["User Query"] --> REA["ReverseEngineeringAssistant"]
    REA --> GraphState
    GraphState <--> ToolState
    ToolState --> ProjectState
    REA --> MemoryState
    MemoryState --> ProjectState
    
    REA --> Response["Response to User"]
```

### LangGraph for State Management

The core of ReVa's runtime state management is implemented using LangGraph in the `create_query_engine` method:

1. A `MessageGraph` is created with nodes for the LLM agent and tools
2. Graph state is persisted using a `SqliteSaver` with an in-memory SQLite connection
3. The compiled graph is stored in the `compiled_graph` property for reuse across queries

The LangGraph:
- Provides a structured way to process user queries
- Maintains state during query processing
- Enables sophisticated multi-step reasoning
- Supports retrying on specific types of errors

Sources: [assistant.py:337-384]()

### State Flow Across Components

When a user interacts with ReVa, state flows through the system as follows:

```mermaid
sequenceDiagram
    participant User
    participant REA as "ReverseEngineeringAssistant"
    participant LLM as "Language Model"
    participant Graph as "MessageGraph"
    participant Tools as "RevaTool Instances"
    participant Project as "AssistantProject"
    
    User->>REA: query(query_text)
    REA->>Graph: invoke(input=query)
    Graph->>LLM: Generate reasoning
    LLM->>Graph: Tool selection
    Graph->>Tools: Execute tool functions
    Tools->>Project: Access/modify documents
    Project-->>Tools: Return document data
    Tools-->>Graph: Return results
    Graph->>LLM: Process tool results
    LLM-->>Graph: Generate response
    Graph-->>REA: Return final response
    REA->>Project: Update state (if needed)
    REA-->>User: Return response
```

Key points about state flow:

1. User queries enter the system through the `query` method
2. The compiled graph processes the query using the language model
3. The language model may invoke tools which access or modify project state
4. Tool results flow back through the graph to the language model
5. The final response is returned to the user
6. State changes are persisted to disk for future sessions

Sources: [assistant.py:386-476]()

## Tool State Management

Each tool instance in the ReVa system maintains its own state:

```mermaid
classDiagram
    class "RevaTool" {
        +AssistantProject project
        +RevaModel llm
        +str tool_name
        +str description
        +List tool_functions
        +Logger logger
        +Path log_path
        +as_tools()
    }
    
    "ReverseEngineeringAssistant" *-- "many" "RevaTool" : contains
    "RevaTool" --> "AssistantProject" : accesses
```

Tool state management includes:

1. Each tool has access to the `AssistantProject` and model
2. Tools can read and write project documents using the project reference
3. Tools log their activity to a project-specific log file
4. `RevaToolFunctionWrapper` handles exceptions to prevent graph execution failures

Tool state is initialized when the `ReverseEngineeringAssistant` is created and tools are registered via the `register_tool` decorator function.

Sources: [assistant.py:71-142](), [assistant.py:332-336]()

## Persistence Model

The following table summarizes the persistence mechanisms used in ReVa:

| Data Type | Storage Mechanism | File Path | Class Responsible |
|-----------|-------------------|-----------|-------------------|
| Documents | JSON files | `~/.cache/reverse-engineering-assistant/projects/{project_name}/documents/*.json` | `AssistantProject`, `AssistantDocument` |
| Conversation History | JSON file | `~/.cache/reverse-engineering-assistant/projects/{project_name}/reva-memory.json` | `RevaMemory` |
| Runtime Graph State | In-memory SQLite | N/A (memory only) | `SqliteSaver`, `CompiledGraph` |
| Logs | Text file | `~/.cache/reverse-engineering-assistant/projects/{project_name}/reva.log` | Various logger instances |

Sources: [tool.py:10-14](), [assistant.py:160-166](), [assistant.py:366-367]()

## Summary

ReVa's memory and state management uses a layered approach:

1. **Project System**: Provides disk-based persistence for documents and history
2. **Memory**: Manages conversation history across sessions
3. **LangGraph**: Handles runtime state during query processing
4. **Tool System**: Maintains tool-specific state and interactions

This comprehensive approach ensures that ReVa can maintain context across sessions, provide coherent assistance throughout reverse engineering tasks, and persist important information for later use.

---

# Page: Ghidra Integration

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

# Page: RevaPlugin Architecture

# RevaPlugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-assistant/src/main/java/reva/RevaPlugin.java](ghidra-assistant/src/main/java/reva/RevaPlugin.java)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py)

</details>



## Purpose and Scope

This document describes the architecture of the RevaPlugin component, which is the Ghidra extension portion of the Reverse Engineering Assistant (ReVa). The RevaPlugin serves as the bridge between Ghidra and the AI-powered reverse engineering assistant, enabling bidirectional communication and integration with Ghidra's features. For information about the overall system architecture, see [Architecture](#2). For details about how the plugin communicates with the reva-server, see [Communication Flow](#2.1).

## Overview

The RevaPlugin is a Ghidra extension that provides integration between Ghidra and the ReVa system. It's responsible for:

1. Starting and managing the reva-server process
2. Providing gRPC services for tool execution within Ghidra
3. Adding UI components to interact with ReVa
4. Managing configuration options
5. Enabling bidirectional communication between the user, Ghidra, and the AI assistant

### RevaPlugin Architecture Overview

```mermaid
graph TD
    subgraph "Ghidra Process"
        R["RevaPlugin"] 
        H["Handlers"]
        U["UI Components"]
        C["Configuration"]
    end
    
    subgraph "External Process"
        S["reva-server"]
        L["LLM Provider"]
    end
    
    R --> |"starts"| S
    R <--> |"gRPC"| S
    S <--> |"uses"| L
    
    R --> |"registers"| H
    R --> |"installs"| U
    R --> |"manages"| C
    
    H --> H1["RevaHandshake"]
    H --> H2["RevaGetDecompilation"]
    H --> H3["RevaSymbol"]
    H --> H4["RevaComment"]
    H --> H5["RevaGetCursor"]
    H --> H6["Other Handlers"]
    
    U --> U1["Action Menus"]
    U --> U2["Action Table"]
    
    C --> C1["LLM Configuration"]
    C --> C2["UI Preferences"]
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:66-634](). This diagram illustrates the main components of the RevaPlugin and how they interact with each other and with external components.

## Component Structure

The RevaPlugin is implemented as a ProgramPlugin in Ghidra, integrating with Ghidra's plugin system to provide additional functionality. It implements the RevaChatService interface to provide chat capabilities with the AI assistant.

### Core Components

```mermaid
classDiagram
    class RevaPlugin {
        -TaskMonitor serviceMonitor
        -Server serverHandle
        -RevaActionTableComponentProvider actionTableProvider
        -Options options
        -ManagedChannel inferenceChannel
        -String inferenceHostname
        -int inferencePort
        +addAction(RevaAction action)
        +registerInference(String hostname, int port)
        +revaChat(String message)
        +findAvailablePort()
        +startInferenceServer()
        +blockUntilConnected()
    }
    
    class ProgramPlugin {
        #programActivated(Program program)
        #programDeactivated(Program program)
    }
    
    class RevaChatService {
        +revaChat(String message)
        +blockUntilConnected()
    }
    
    RevaPlugin --|> ProgramPlugin
    RevaPlugin ..|> RevaChatService
    
    RevaPlugin --> "1" RevaActionTableComponentProvider
    RevaPlugin --> "*" RevaHandler
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:66-67](). The RevaPlugin extends ProgramPlugin and implements RevaChatService.

## Communication Architecture

The RevaPlugin uses gRPC for communication with the reva-server component. It registers multiple gRPC service handlers to handle different types of requests from the reva-server.

### gRPC Service Registration

```mermaid
sequenceDiagram
    participant RP as "RevaPlugin"
    participant SB as "ServerBuilder"
    
    RP->>SB: addService(new RevaHandshake(this))
    RP->>SB: addService(new RevaGetDecompilation(this))
    RP->>SB: addService(new RevaSymbol(this))
    RP->>SB: addService(new RevaComment(this))
    RP->>SB: addService(new RevaGetCursor(this))
    RP->>SB: addService(new RevaHeartbeat(this))
    RP->>SB: addService(new RevaData(this))
    RP->>SB: addService(new RevaReferences(this))
    RP->>SB: addService(new RevaBookmarks(this))
    RP->>SB: build()
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:276-286](). This diagram shows the registration of various gRPC service handlers during initialization of the RevaPlugin.

### Communication Flow

```mermaid
graph LR
    subgraph "RevaPlugin"
        UI["UI Components"]
        RS["RevaChatService"]
        HA["Handlers"]
    end
    
    subgraph "reva-server"
        GS["gRPC Services"]
        RT["RE Tools"]
    end
    
    UI -->|"user action"| RS
    RS -->|"gRPC request"| GS
    GS -->|"executes"| RT
    RT -->|"requests tool execution"| HA
    HA -->|"performs action in Ghidra"| Ghidra
    HA -->|"returns result"| RT
    RT -->|"returns response"| GS
    GS -->|"gRPC response"| RS
    RS -->|"updates"| UI
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:555-622](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py:1-17](). This diagram shows the flow of communication between the RevaPlugin and the reva-server.

## Initialization and Lifecycle

The RevaPlugin goes through several stages during its lifecycle, from initialization to shutdown.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant RP as "RevaPlugin"
    participant GB as "Ghidra"
    participant RS as "reva-server"
    
    RP->>RP: Constructor
    RP->>RP: findAvailablePort()
    RP->>RP: Create ServerBuilder
    RP->>RP: Register gRPC services
    RP->>RP: Load configuration options
    RP->>RP: Install UI components
    RP->>RP: startInferenceServer()
    RP->>RP: saveConnectionInfo()
    
    RP->>RS: Launch reva-server process
    Note over RP,RS: Creates subprocess with proper configuration
    
    RP->>RP: Wait for connection
    RS-->>RP: Connection established
    
    GB->>RP: programActivated(Program)
    Note over RP,GB: Program loaded, ready for analysis
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:269-321](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:187-267](). This diagram shows the initialization sequence of the RevaPlugin.

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant GB as "Ghidra"
    participant RP as "RevaPlugin"
    participant RS as "reva-server"
    
    GB->>RP: programDeactivated(Program)
    RP->>RS: Send shutdown request
    RP->>RP: Cancel serviceMonitor
    
    GB->>RP: dispose()
    RP->>RP: serverHandle.shutdown()
    RP->>RP: serviceMonitor.cancel()
    RP->>RP: super.dispose()
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:128-158](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:323-328](). This diagram shows the shutdown sequence of the RevaPlugin when a program is deactivated or the plugin is disposed.

## UI Integration

The RevaPlugin adds several UI components to Ghidra to enable user interaction with the ReVa system.

### UI Components

1. **RevaActionTableComponentProvider**: Displays and manages actions that ReVa can take on the program
2. **Action Menus**: Right-click context menus for invoking ReVa functionality
3. **Configuration Options**: Settings for controlling ReVa behavior

```mermaid
graph TD
    subgraph "RevaPlugin UI Components"
        RAT["RevaActionTableComponentProvider"]
        AM["Action Menus"]
        CO["Configuration Options"]
    end
    
    AM --> AM1["Analyse current location"]
    AM --> AM2["Rename"]
    AM --> AM3["Retype"]
    AM --> AM4["Restart Inference"]
    
    RAT --> AC["Action Collection"]
    AC --> RA["RevaAction"]
    
    CO --> CO1["LLM Provider Selection"]
    CO --> CO2["Model Selection"] 
    CO --> CO3["Auto-accept Actions"]
    CO --> CO4["Follow ReVa"]
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:388-517](), [ghidra-assistant/src/main/java/reva/RevaPlugin.java:288-308](). This diagram shows the UI components that the RevaPlugin adds to Ghidra.

## Action Management

RevaPlugin provides a system for managing actions that the ReVa assistant wants to perform on the program. These actions can be reviewed and accepted or rejected by the user.

```mermaid
sequenceDiagram
    participant RS as "reva-server"
    participant RP as "RevaPlugin"
    participant RA as "RevaAction"
    participant ATP as "ActionTableProvider"
    participant U as "User"
    
    RS->>RP: Request to perform action
    RP->>RA: Create RevaAction
    RP->>RP: addAction(action)
    
    alt Auto-accept enabled
        RP->>RA: accept()
        RA->>RP: Execute action in Ghidra
    else Auto-accept disabled
        RP->>ATP: addAction(action)
        ATP->>U: Display action for review
        U->>ATP: Accept/Reject action
        alt Action accepted
            ATP->>RA: accept()
            RA->>RP: Execute action in Ghidra
        end
    end
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:79-85](). This diagram shows how actions are managed in the RevaPlugin.

## Configuration Management

The RevaPlugin manages configuration options for the ReVa system, allowing the user to customize its behavior.

### Configuration Options

| Category | Option | Type | Default | Description |
|----------|--------|------|---------|-------------|
| ReVa | Path to reva-server | String | "reva-server" | Path to the reva-server binary |
| ReVa | Inference type | Enum | OpenAI | The type of inference server (OpenAI or Ollama) |
| ReVa | Auto-accept ReVa actions | Boolean | true | Automatically accept actions without user review |
| ReVa | Follow ReVa | Boolean | false | Follow ReVa as it takes actions in the program |
| OpenAI | OpenAI Model | String | "gpt-4o" | The OpenAI model to use |
| OpenAI | OpenAI API Key | String | "OPENAI_API_KEY" | The API key for OpenAI |
| Ollama | Ollama inference URL | String | "http://localhost:11434" | The URL of the Ollama server |
| Ollama | Ollama Model | String | "llama3" | The Ollama model to use |

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:288-308](). This table lists the configuration options managed by the RevaPlugin.

## Tool Integration

The RevaPlugin integrates with various tools to provide functionality to the ReVa system. These tools are implemented as gRPC services that the reva-server can call to perform operations in Ghidra.

### Available Tools

```mermaid
graph TD
    subgraph "Ghidra RevaPlugin"
        RH["Registered Handlers"]
    end
    
    subgraph "reva-server Tools"
        RT["RE Tools"]
    end
    
    RH --> H1["RevaHandshake"]
    RH --> H2["RevaGetDecompilation"]
    RH --> H3["RevaSymbol"]
    RH --> H4["RevaComment"]
    RH --> H5["RevaGetCursor"]
    RH --> H6["RevaHeartbeat"]
    RH --> H7["RevaData"]
    RH --> H8["RevaReferences"]
    RH --> H9["RevaBookmarks"]
    
    RT --> T1["RevaDecompilation"]
    RT --> T2["RevaGetSymbols/RevaSetSymbolName"]
    RT --> T3["RevaGetCursor"]
    RT --> T4["RevaSetComment"]
    RT --> T5["RevaData"]
    RT --> T6["RevaCrossReferenceTool"]
    RT --> T7["RevaBookmarks"]
    
    H1 -.-> T1
    H2 -.-> T1
    H3 -.-> T2
    H4 -.-> T4
    H5 -.-> T3
    H7 -.-> T5
    H8 -.-> T6
    H9 -.-> T7
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:276-286](), [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py:11-17](). This diagram shows the tools integrated with the RevaPlugin and their corresponding implementations in the reva-server.

## Communication with LLM

The RevaPlugin communicates with the language model (LLM) through the reva-server, which acts as an intermediary.

```mermaid
sequenceDiagram
    participant U as "User"
    participant RP as "RevaPlugin"
    participant RS as "reva-server"
    participant LLM as "LLM (OpenAI/Ollama)"
    
    U->>RP: Invoke ReVa action
    RP->>RP: revaChat(message)
    
    RP->>RP: blockUntilConnected()
    RP->>RP: Create RevaChatMessage
    RP->>RP: Add program and project info
    
    alt OpenAI selected
        RP->>RP: Add OpenAI config
    else Ollama selected
        RP->>RP: Add Ollama config
    end
    
    RP->>RS: Send chat request via gRPC
    RS->>LLM: Process request
    
    loop For each response
        LLM-->>RS: Generate response
        RS-->>RP: Return response via StreamObserver
        RP->>RP: Store response
    end
    
    RS-->>RP: Mark completion
    RP-->>U: Return final response
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:555-622](). This diagram shows the communication flow between the RevaPlugin and the language model through the reva-server.

## Summary

The RevaPlugin serves as the integration layer between Ghidra and the ReVa system, enabling AI-assisted reverse engineering within the Ghidra platform. It manages the lifecycle of the reva-server, provides gRPC services for tool execution, adds UI components for user interaction, and handles configuration management.

The plugin follows a modular architecture with clear separation of concerns:
- Communication with reva-server through gRPC
- UI integration through Ghidra's plugin system
- Tool execution through registered handlers
- Configuration management through Ghidra's options system

This architecture enables extensibility and flexibility, allowing for the addition of new tools and capabilities as the system evolves.

---

# Page: Action Management

# Action Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ghidra-assistant/src/main/java/reva/Actions/RevaAction.java](ghidra-assistant/src/main/java/reva/Actions/RevaAction.java)
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionCancelled.java](ghidra-assistant/src/main/java/reva/Actions/RevaActionCancelled.java)
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTable.java](ghidra-assistant/src/main/java/reva/Actions/RevaActionTable.java)
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTableComponentProvider.java](ghidra-assistant/src/main/java/reva/Actions/RevaActionTableComponentProvider.java)
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTableModel.java](ghidra-assistant/src/main/java/reva/Actions/RevaActionTableModel.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java](ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java)
- [ghidra-assistant/src/main/java/reva/RevaPlugin.java](ghidra-assistant/src/main/java/reva/RevaPlugin.java)
- [protocol/RevaHeartbeat.proto](protocol/RevaHeartbeat.proto)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py)

</details>



Action Management in the Reverse Engineering Assistant (ReVa) refers to the system that handles and tracks changes requested by the AI assistant to the binary being analyzed. Since these changes can potentially modify the program, they must be carefully managed and presented to the user for approval. This page documents how actions are created, managed, and presented to the user through ReVa's action tracking system.

For information about the overall Ghidra plugin architecture, see [RevaPlugin Architecture](#4.1).

## The RevaAction Class

At the core of the Action Management system is the `RevaAction` class. This class represents a specific change that the AI assistant wants to make to the binary, such as renaming a symbol, adding a comment, or modifying a variable type.

A `RevaAction` contains the following key components:
- **Name**: A short description of the action
- **Description**: A longer explanation of what the action does
- **Location**: The address in the binary where the action should take place
- **Status**: The current state of the action (PENDING, ACCEPTED, REJECTED)
- **Callbacks**: Functions to run when the action is accepted or rejected

Sources: [ghidra-assistant/src/main/java/reva/Actions/RevaAction.java:11-123]()

### RevaAction Builder Pattern

The `RevaAction` class provides a Builder pattern for convenient creation:

```java
RevaAction action = new RevaAction.Builder()
    .setPlugin(plugin)
    .setLocation(address)
    .setName("Rename symbol")
    .setDescription("Rename symbol 'x' to 'counter'")
    .setOnAccepted(() -> renameSymbol("counter"))
    .setOnRejected(() -> logRejection())
    .build();
```

When an action is accepted, it runs the `onAccepted` callback, which performs the actual modification to the binary. Similarly, when rejected, it runs the `onRejected` callback.

Sources: [ghidra-assistant/src/main/java/reva/Actions/RevaAction.java:19-62]()

## Action Creation and Registration

Actions are typically created in response to operations requested by the AI assistant. The `RevaPlugin` class provides an `addAction` method to register a new action:

```java
public void addAction(RevaAction action) {
    if (autoAcceptActions()) {
        action.accept();
    }
    // Always add for tracking the action in the UI.
    actionTableProvider.addAction(action);
}
```

This method either automatically accepts the action (if auto-accept is enabled) or adds it to the action table for user review.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:79-85]()

## User Interaction with Actions

Users interact with actions through the ReVa Action Table, which displays all pending, accepted, and rejected actions. For each pending action, the user can choose to accept or reject it by clicking on the appropriate column.

When a user accepts an action:
1. The action's status is changed to ACCEPTED
2. The `onAccepted` callback is executed
3. If "Follow ReVa" is enabled, the view is navigated to the action's location

When a user rejects an action:
1. The action's status is changed to REJECTED
2. The `onRejected` callback is executed

Sources: 
- [ghidra-assistant/src/main/java/reva/Actions/RevaAction.java:99-122]()
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTableModel.java:24-34]()

## Action UI Components

The Action Management system includes several UI components that work together to display actions and handle user interactions:

| Component | Purpose |
|-----------|---------|
| `RevaActionTable` | A Swing component that displays the table of actions |
| `RevaActionTableModel` | A data model for the action table |
| `RevaActionTableComponentProvider` | A Ghidra-specific wrapper for the action table |

The RevaActionTable is installed when the plugin is loaded:

```java
void installRevaActionTable() {
    actionTableProvider = new RevaActionTableComponentProvider(this);
    tool.addComponentProvider(actionTableProvider, false);
}
```

Double-clicking on a row in the table allows users to accept or reject the action directly from the UI.

Sources:
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTable.java:16-58]()
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTableComponentProvider.java:8-24]()
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTableModel.java:7-81]()
- [ghidra-assistant/src/main/java/reva/RevaPlugin.java:537-540]()

## Action Auto-Acceptance

ReVa provides an option to automatically accept all actions without user confirmation. This option can be enabled in the ReVa plugin settings:

```java
public boolean autoAcceptActions() {
    return options.getBoolean("Auto-accept ReVa actions", true);
}
```

When auto-accept is enabled, actions are accepted immediately when they are created, without requiring user confirmation. The action is still added to the action table for tracking purposes.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:103-105]()

## Action Flow Diagram

### Action Flow from AI Request to User Decision

```mermaid
sequenceDiagram
    participant AI as "AI Assistant"
    participant RevaPlugin as "RevaPlugin"
    participant RevaAction as "RevaAction"
    participant ActionTable as "RevaActionTableComponentProvider"
    participant User as "User"
    
    AI->>RevaPlugin: Request action (e.g., rename symbol)
    RevaPlugin->>RevaAction: Create action with callbacks
    RevaPlugin->>RevaPlugin: Check autoAcceptActions()
    
    alt Auto-accept enabled
        RevaPlugin->>RevaAction: accept()
        RevaAction->>RevaAction: Run onAccepted callback
        RevaPlugin->>ActionTable: Add action (for tracking)
    else Auto-accept disabled
        RevaPlugin->>ActionTable: Add action
        ActionTable->>User: Display pending action
        User->>ActionTable: Accept or reject
        
        alt User accepts
            ActionTable->>RevaAction: accept()
            RevaAction->>RevaAction: Run onAccepted callback
            alt revaFollowEnabled()
                RevaAction->>RevaPlugin: goTo(location)
            end
        else User rejects
            ActionTable->>RevaAction: reject()
            RevaAction->>RevaAction: Run onRejected callback
        end
    end
```

Sources:
- [ghidra-assistant/src/main/java/reva/RevaPlugin.java:79-85]()
- [ghidra-assistant/src/main/java/reva/Actions/RevaAction.java:99-122]()
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTableModel.java:24-34]()

## Action Components Diagram

### RevaAction System Components and Their Relationships

```mermaid
classDiagram
    RevaPlugin -- RevaActionTableComponentProvider
    RevaActionTableComponentProvider -- RevaActionTable
    RevaActionTable -- RevaActionTableModel
    RevaActionTableModel -- "0..*" RevaAction
    
    class RevaPlugin {
        -RevaActionTableComponentProvider actionTableProvider
        +addAction(RevaAction action)
        +autoAcceptActions() bool
        +revaFollowEnabled() bool
        +goTo(Address address) bool
    }
    
    class RevaAction {
        +Address location
        +String name
        +String description
        +Status status
        -Runnable onAccepted
        -Runnable onRejected
        +accept()
        +reject()
    }
    
    class RevaActionTableComponentProvider {
        -RevaActionTable table
        +addAction(RevaAction action)
    }
    
    class RevaActionTable {
        -RevaActionTableModel tableModel
        -JTable table
        +addAction(RevaAction action)
    }
    
    class RevaActionTableModel {
        -List~RevaAction~ actions
        -String[] columnNames
        +addAction(RevaAction action)
        +acceptAction(int row)
        +rejectAction(int row)
        +getValueAt(int row, int col) Object
    }
```

Sources:
- [ghidra-assistant/src/main/java/reva/RevaPlugin.java:66-635]()
- [ghidra-assistant/src/main/java/reva/Actions/RevaAction.java:11-123]()
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTableComponentProvider.java:8-24]()
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTable.java:16-58]()
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTableModel.java:7-81]()

## Integration with Tool System

The Action Management system works closely with the various RE tools in the ReVa system. Each tool that modifies the binary (such as `RevaSetSymbolName`, `RevaSetComment`, etc.) typically creates actions that require user approval before making changes to the binary.

This pattern ensures that the AI assistant cannot modify the binary without user consent, while still allowing for automated workflows when users enable auto-accept.

Sources:
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py:1-17]()
- [ghidra-assistant/src/main/java/reva/RevaPlugin.java:408-517]()

---

# Page: Decompilation and Symbol Management

# Decompilation and Symbol Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-assistant/src/main/java/reva/Handlers/RevaComment.java](ghidra-assistant/src/main/java/reva/Handlers/RevaComment.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaGetDecompilation.java](ghidra-assistant/src/main/java/reva/Handlers/RevaGetDecompilation.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaSymbol.java](ghidra-assistant/src/main/java/reva/Handlers/RevaSymbol.java)
- [protocol/RevaComment.proto](protocol/RevaComment.proto)
- [protocol/RevaGetDecompilation.proto](protocol/RevaGetDecompilation.proto)
- [protocol/RevaGetSymbols.proto](protocol/RevaGetSymbols.proto)

</details>



This document details how the Reverse Engineering Assistant (ReVa) interacts with Ghidra's decompiler and symbol table. It covers the core functionality for retrieving decompiled code, managing function variables, and manipulating symbols within the binary being analyzed. For information about how ReVa handles comments, see [Action Management](#4.2).

## Overview

The decompilation and symbol management subsystems allow ReVa to:

1. Retrieve decompiled function code
2. Access function metadata (signatures, variables, call graphs)
3. Rename variables and modify their data types
4. View, create, and modify symbols in the binary

These capabilities are implemented as gRPC services that bridge between the ReVa AI assistant and Ghidra's native APIs.

```mermaid
graph TD
    subgraph "ReVa Subsystems"
        RS["RevaServer"] --> RDSvc["RevaDecompilationService"]
        RS --> RSSvc["RevaToolSymbolService"]
    end

    subgraph "Ghidra Components"
        RDSvc --> |uses| GDI["Ghidra DecompInterface"]
        RDSvc --> |reads| GLS["LocalSymbolMap/GlobalSymbolMap"]
        RSSvc --> |accesses| GST["Ghidra SymbolTable"]
    end
    
    subgraph "User Interaction"
        RA["RevaAction"] --> |presents to| User["User"]
        User --> |accepts/rejects| RA
    end
    
    RDSvc --> RA
    RSSvc --> RA
```

Sources: [ghidra-assistant/src/main/java/reva/Handlers/RevaGetDecompilation.java:39-444](), [ghidra-assistant/src/main/java/reva/Handlers/RevaSymbol.java:29-196]()

## Decompilation System

### Architecture

The decompilation system is centered around the `RevaGetDecompilation` class, which implements the `RevaDecompilationService` defined in the protocol. This service provides methods for retrieving decompiled functions, managing function variables, and accessing function metadata.

```mermaid
classDiagram
    class RevaDecompilationServiceImplBase {
        <<gRPC Service Base>>
    }
    
    class RevaGetDecompilation {
        -RevaPlugin plugin
        +getDecompilation()
        +getFunctionList()
        +renameFunctionVariable()
        +setFunctionVariableDataType()
    }
    
    class DecompInterface {
        +decompileFunction()
        +setOptions()
    }
    
    class HighSymbol {
        +getName()
        +getDataType()
        +getStorage()
        +getSize()
    }
    
    class HighFunctionDBUtil {
        +updateDBVariable()
    }
    
    RevaDecompilationServiceImplBase <|-- RevaGetDecompilation
    RevaGetDecompilation --> DecompInterface: uses
    RevaGetDecompilation --> HighSymbol: manages
    RevaGetDecompilation --> HighFunctionDBUtil: updates variables
```

Sources: [ghidra-assistant/src/main/java/reva/Handlers/RevaGetDecompilation.java:39-444](), [protocol/RevaGetDecompilation.proto:6-11]()

### Decompilation Process

When a request for decompilation is received, the system follows these steps:

1. Locate the target function (by name or address)
2. Configure and initialize the Ghidra decompiler
3. Decompile the function using Ghidra's `DecompInterface`
4. Extract and format the decompiled code
5. Collect metadata about the function (variables, calls)
6. Create a user-visible action via the `RevaAction` system
7. Return the decompiled function and metadata

```mermaid
sequenceDiagram
    participant Client
    participant RevaService as "RevaGetDecompilation"
    participant Ghidra as "Ghidra API"
    participant Decompiler as "DecompInterface"
    participant User
    
    Client->>RevaService: getDecompilation(request)
    RevaService->>Ghidra: Find function
    Ghidra-->>RevaService: Function object
    RevaService->>Decompiler: Initialize decompiler
    RevaService->>Decompiler: decompileFunction(function)
    Decompiler-->>RevaService: DecompileResults
    
    RevaService->>RevaService: Extract code and metadata
    RevaService->>RevaService: Create RevaAction
    RevaService->>User: Present action
    User-->>RevaService: Accept action
    RevaService-->>Client: DecompilationResponse
```

Sources: [ghidra-assistant/src/main/java/reva/Handlers/RevaGetDecompilation.java:77-232]()

### Function Variables Management

The system provides capabilities to rename function variables and change their data types:

1. **Renaming Variables**: Using `renameFunctionVariable` method, which:
   - Locates the function and its variables
   - Finds the target variable in local or global symbol maps
   - Updates the variable name using `HighFunctionDBUtil.updateDBVariable`

2. **Changing Variable Types**: Using `setFunctionVariableDataType` method, which:
   - Locates the function and its variables
   - Parses the requested data type using `DataTypeParser`
   - Updates the variable's data type using `HighFunctionDBUtil.updateDBVariable`

Both operations are presented to the user for confirmation through the `RevaAction` system.

Sources: [ghidra-assistant/src/main/java/reva/Handlers/RevaGetDecompilation.java:234-441]()

## Symbol Management System

### Architecture

The symbol management system is implemented in the `RevaSymbol` class, which provides a gRPC service for accessing and modifying symbols in the binary.

```mermaid
classDiagram
    class RevaToolSymbolServiceImplBase {
        <<gRPC Service Base>>
    }
    
    class RevaSymbol {
        -RevaPlugin plugin
        +getSymbols()
        +setSymbolName()
        +getSymbol()
    }
    
    class SymbolTable {
        +getSymbolIterator()
        +getPrimarySymbol()
    }
    
    class FlatProgramAPI {
        +createLabel()
    }
    
    RevaToolSymbolServiceImplBase <|-- RevaSymbol
    RevaSymbol --> SymbolTable: accesses
    RevaSymbol --> FlatProgramAPI: creates labels
```

Sources: [ghidra-assistant/src/main/java/reva/Handlers/RevaSymbol.java:29-196](), [protocol/RevaGetSymbols.proto:5-9]()

### Symbol Operations

The symbol management system provides three main operations:

1. **Get All Symbols**: Retrieves a list of all symbols in the program
   - Uses `SymbolTable.getSymbolIterator()` to iterate through all symbols
   - Returns symbol names to the client

2. **Get Specific Symbol**: Retrieves a single symbol by name or address
   - Searches the symbol table for a matching symbol
   - Determines the symbol type (function, label, data)
   - Returns symbol details to the client

3. **Set Symbol Name**: Creates or renames a symbol at a specific address
   - Starts a program transaction
   - Gets or creates a symbol at the specified address
   - Updates the symbol name
   - Commits the transaction

```mermaid
sequenceDiagram
    participant Client
    participant RevaSymbol
    participant SymbolTable
    participant User
    
    alt Get All Symbols
        Client->>RevaSymbol: getSymbols()
        RevaSymbol->>SymbolTable: getSymbolIterator()
        SymbolTable-->>RevaSymbol: Symbol Iterator
        RevaSymbol->>RevaSymbol: Collect symbol names
        RevaSymbol-->>Client: Symbol list
    else Get Specific Symbol
        Client->>RevaSymbol: getSymbol(name or address)
        RevaSymbol->>SymbolTable: Find symbol
        SymbolTable-->>RevaSymbol: Symbol object
        RevaSymbol-->>Client: Symbol details
    else Set Symbol Name
        Client->>RevaSymbol: setSymbolName(request)
        RevaSymbol->>RevaSymbol: Create RevaAction
        RevaSymbol->>User: Present action
        User-->>RevaSymbol: Accept action
        RevaSymbol->>SymbolTable: Get/Create symbol
        RevaSymbol->>SymbolTable: Update symbol name
        RevaSymbol-->>Client: Success response
    end
```

Sources: [ghidra-assistant/src/main/java/reva/Handlers/RevaSymbol.java:37-196]()

## Integration with Ghidra's Decompiler

ReVa integrates with Ghidra's decompiler through the `DecompInterface` class, which provides access to Ghidra's C decompiler. Key aspects of this integration include:

### Decompiler Configuration

```java
DecompInterface decompilerInterface = decompiler.getDecompiler();
DecompileOptions options = new DecompileOptions();
options.setEliminateUnreachable(false);
options.setWARNCommentIncluded(false);
options.setMaxWidth(180);
options.setRespectReadOnly(false);
decompilerInterface.setOptions(options);
```

The decompiler is configured with specific options to control the output format and behavior. These options affect how functions are decompiled and presented to the user.

### Processing Decompiler Output

The decompiler produces a `DecompileResults` object containing:

1. **C Code**: Accessed via `getCCodeMarkup()`
2. **High Function**: Accessed via `getHighFunction()`
3. **Control Flow Information**: Available through various methods

ReVa processes this output to:
- Extract the decompiled C code
- Insert address markers to link the code to the original binary
- Extract variable information from the local and global symbol maps

| Component | Purpose | Access Method |
|-----------|---------|---------------|
| ClangToken | Represents tokens in decompiled code | `tokenIterator()` |
| LocalSymbolMap | Contains local variables | `getLocalSymbolMap()` |
| GlobalSymbolMap | Contains global variables | `getGlobalSymbolMap()` |
| HighSymbol | Represents a variable | `getSymbols()` |

Sources: [ghidra-assistant/src/main/java/reva/Handlers/RevaGetDecompilation.java:140-185](), [ghidra-assistant/src/main/java/reva/Handlers/RevaGetDecompilation.java:188-203]()

## Symbol Table Interaction

ReVa interacts with Ghidra's symbol table to retrieve and modify symbols in the binary:

### Symbol Retrieval

Symbols can be retrieved in several ways:

1. Get all symbols:
   ```java
   currentProgram.getSymbolTable().getSymbolIterator(true)
   ```

2. Get symbol at address:
   ```java
   currentProgram.getSymbolTable().getPrimarySymbol(address)
   ```

3. Search for symbol by name:
   ```java
   SymbolIterator symbols = currentProgram.getSymbolTable().getDefinedSymbols();
   // Iterate and compare names
   ```

### Symbol Modification

Symbols can be created or modified:

1. Rename existing symbol:
   ```java
   symbol.setName(newName, SourceType.USER_DEFINED);
   ```

2. Create new symbol/label:
   ```java
   api.createLabel(address, newName, true);
   ```

All symbol modifications are performed within a program transaction to ensure database consistency.

Sources: [ghidra-assistant/src/main/java/reva/Handlers/RevaSymbol.java:70-121](), [ghidra-assistant/src/main/java/reva/Handlers/RevaSymbol.java:124-196]()

## Protocol Definitions

The gRPC protocol definitions for decompilation and symbol management are defined in Protocol Buffer files:

### Decompilation Protocol

The decompilation service provides four methods:

1. `GetDecompilation`: Retrieves decompiled code and metadata for a function
2. `RenameFunctionVariable`: Renames a variable in a function
3. `GetFunctionList`: Lists all functions in the program
4. `SetFunctionVariableDataType`: Changes a variable's data type

```
service RevaDecompilationService {
    rpc GetDecompilation(RevaGetDecompilationRequest) returns (RevaGetDecompilationResponse) {}
    rpc RenameFunctionVariable(RevaRenameFunctionVariableRequest) returns (RevaRenameFunctionVariableResponse) {}
    rpc GetFunctionList(RevaGetFunctionListRequest) returns (stream RevaGetFunctionListResponse) {}
    rpc SetFunctionVariableDataType(RevaSetFunctionVariableDataTypeRequest) returns (RevaSetFunctionVariableDataTypeResponse) {}
}
```

### Symbol Protocol

The symbol service provides three methods:

1. `GetSymbols`: Retrieves all symbols in the program
2. `SetSymbolName`: Creates or renames a symbol
3. `GetSymbol`: Retrieves a specific symbol by name or address

```
service RevaToolSymbolService {
  rpc GetSymbols(RevaGetSymbolsRequest) returns (RevaGetSymbolsResponse);
  rpc SetSymbolName(RevaSetSymbolNameRequest) returns (RevaSetSymbolNameResponse);
  rpc GetSymbol(RevaSymbolRequest) returns (RevaSymbolResponse);
}
```

Sources: [protocol/RevaGetDecompilation.proto:6-58](), [protocol/RevaGetSymbols.proto:5-54]()

## User Interaction and Safety

All operations that modify the binary (renaming variables, changing data types, and setting symbol names) are presented to the user for confirmation through the `RevaAction` system. This ensures that users maintain control over changes to their binary analysis.

For read-only operations like retrieving decompiled code or symbol information, actions are automatically accepted, as they don't modify the binary.

Sources: [ghidra-assistant/src/main/java/reva/Handlers/RevaGetDecompilation.java:221-228](), [ghidra-assistant/src/main/java/reva/Handlers/RevaSymbol.java:82-120]()

---

# Page: reva-server

# reva-server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [reverse-engineering-assistant/pyproject.toml](reverse-engineering-assistant/pyproject.toml)
- [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py](reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py](reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py)

</details>



The `reva-server` is a critical component in the Reverse Engineering Assistant (ReVa) architecture that serves as the bridge between the AI capabilities (Language Models) and the Ghidra reverse engineering platform. This server handles the communication infrastructure, manages tools that interface with Ghidra, and coordinates AI inference requests.

For information about the core AI assistant implementation, see [ReverseEngineeringAssistant Core](#3). For details about the Ghidra plugin that connects to this server, see [Ghidra Integration](#4).

## 1. Purpose and Responsibilities

The `reva-server` component has several key responsibilities:

- Establish and maintain bidirectional gRPC communication with the Ghidra extension
- Host the AI inference capabilities by integrating with language models (OpenAI or Ollama)
- Expose reverse engineering tools to the AI assistant via a standardized API
- Process chat requests and coordinate the execution of reverse engineering actions
- Manage heartbeat connections to ensure the system remains operational

Sources: [reverse-engineering-assistant/pyproject.toml:37-39](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:3-6]()

## 2. Architecture Overview

```mermaid
graph TD
    subgraph "Ghidra Process"
        GhidraExt["Ghidra Extension"]
    end

    subgraph "reva-server"
        GRPC["gRPC Server"]
        REA["ReverseEngineeringAssistant"]
        RETools["Reverse Engineering Tools"]
        LLMIntegration["LLM Integration"]
    end

    subgraph "LLM Providers"
        OpenAI["OpenAI"]
        Ollama["Ollama"]
    end

    GhidraExt <--> |"gRPC Bidirectional"| GRPC
    GRPC --> REA
    REA --> RETools
    RETools --> GRPC
    REA --> LLMIntegration
    LLMIntegration --> OpenAI
    LLMIntegration --> Ollama
```

The `reva-server` connects to the Ghidra extension via gRPC and uses either OpenAI or Ollama for language model capabilities. The server is started by the Ghidra extension and runs as a separate process, communicating back to Ghidra to execute reverse engineering actions.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:3-6](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:140-151]()

## 3. Server Initialization and Configuration

When initialized, `reva-server`:

1. Parses command-line arguments to determine configuration
2. Sets up logging to a temporary file location
3. Initializes the chosen language model (OpenAI or Ollama)
4. Creates a gRPC server and registers service handlers
5. Connects to the Ghidra extension via gRPC
6. Performs a handshake to establish bidirectional communication
7. Starts a heartbeat thread to maintain the connection

```mermaid
sequenceDiagram
    participant GhidraExt as "Ghidra Extension"
    participant Server as "reva-server"
    participant LLM as "Language Model"
    
    GhidraExt->>Server: Start process with args
    Server->>Server: Parse arguments
    Server->>Server: Configure logging
    Server->>LLM: Initialize LLM (OpenAI/Ollama)
    Server->>Server: Create gRPC server
    Server->>Server: Register service handlers
    Server->>GhidraExt: Connect to extension
    Server->>GhidraExt: Send handshake
    GhidraExt-->>Server: Accept handshake
    Server->>Server: Start heartbeat thread
    Note right of Server: Server now running
```

Configuration is provided via command-line arguments, including:

- Connection parameters (host/port for both server and extension)
- LLM provider selection (OpenAI or Ollama)
- Model-specific parameters (API keys, URLs, model names)

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:114-159](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:72-112]()

## 4. gRPC Communication

The server uses gRPC for all communication with the Ghidra extension. The protocol definitions are generated from Protocol Buffer files during the build process.

### 4.1 Protocol Generation

The Makefile in the project handles the generation of gRPC Python code from Protocol Buffer definitions:

```mermaid
graph LR
    Proto[".proto files"] -->|"protoc compiler"| PythonCode["Generated Python Code"]
    PythonCode -->|"imported by"| ServerCode["reva-server code"]
```

Sources: [Makefile:34-42]()

### 4.2 Service Registration

The `reva-server` registers several gRPC services to handle different aspects of the communication:

- **RevaChat**: Handles chat interactions with the AI assistant
- **RevaHeartbeat**: Maintains connection liveness
- **RevaHandshake**: Establishes initial connection

Additional services are registered for specific reverse engineering functions like decompilation, symbol management, etc.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:82](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:23-25]()

## 5. Connection Management

### 5.1 Handshake Process

The handshake process establishes bidirectional communication between the server and the Ghidra extension:

```mermaid
graph TD
    subgraph "Handshake Process"
        Server["reva-server"] -->|"1. Connect to"| Extension["Ghidra Extension"]
        Server -->|"2. Send handshake with own host:port"| Extension
        Extension -->|"3. Connect back to"| Server
        Server -->|"4. Communication established"| Extension
    end
```

The server first connects to the Ghidra extension at the specified host and port. Then it sends a handshake message containing its own host and port. This allows the Ghidra extension to connect back to the server, establishing a bidirectional communication channel.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:89-102]()

### 5.2 Heartbeat Mechanism

To maintain the connection and detect when the Ghidra extension is closed:

1. The server starts a thread that periodically sends heartbeat messages
2. If a heartbeat fails (e.g., the extension is closed), the server shuts down gracefully
3. This thread runs every 30 seconds for the lifetime of the server

```mermaid
sequenceDiagram
    participant Server as "reva-server"
    participant Extension as "Ghidra Extension"
    
    loop Every 30 seconds
        Server->>Extension: HeartbeatRequest()
        alt Successful response
            Extension-->>Server: HeartbeatResponse()
        else Extension closed/crashed
            Note over Server,Extension: Connection fails
            Server->>Server: Stop server
        end
    end
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:63-70](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:104-106]()

## 6. LLM Integration

The `reva-server` can be configured to use different LLM providers:

### 6.1 OpenAI Integration

When using OpenAI, the server requires:
- OpenAI API key
- Model name (e.g., "gpt-4")

### 6.2 Ollama Integration

For local Ollama deployment, the server requires:
- Ollama server URL (default: http://127.0.0.1:11434)
- Model name (default: "llama3")

The appropriate language model is instantiated based on command-line arguments and passed to the server's services.

```mermaid
graph TD
    CLI["Command-line Arguments"] --> Provider["Provider Selection"]
    Provider -->|"openai"| OpenAIConfig["OpenAI Configuration"]
    Provider -->|"ollama"| OllamaConfig["Ollama Configuration"]
    
    OpenAIConfig --> |"get_llm_openai()"| LLM["Language Model"]
    OllamaConfig --> |"get_llm_ollama()"| LLM
    
    LLM --> Server["reva-server"]
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:121-151]()

## 7. Error Handling

The `reva-server` includes a robust error handling system that generates detailed crash dumps when unexpected errors occur. These dumps include:

- Exception information
- Stack trace
- Assistant state (if available)
- LLM-generated analysis of the error

Crash dumps are saved to either the project-specific directory or a generic location (`~/.cache/reverse-engineering-assistant/crash`).

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:13-112]()

## 8. Command-Line Interface

The `reva-server` can be started directly through the command line using the entry point defined in `pyproject.toml`. A typical command might look like:

```
reva-server --connect-host localhost --connect-port 8080 --provider openai --openai-model gpt-4 --openai-api-key YOUR_API_KEY
```

For Ollama:

```
reva-server --connect-host localhost --connect-port 8080 --provider ollama --ollama-model llama3 --ollama-server-url http://localhost:11434
```

Sources: [reverse-engineering-assistant/pyproject.toml:37-39](), [reverse-engineering-assistant/reverse_engineering_assistant/assistant_api_server.py:114-159]()

## 9. Summary

The `reva-server` is the crucial bridge component in the ReVa system architecture. It connects the AI capabilities provided by language models to the Ghidra reverse engineering platform, enabling AI-assisted reverse engineering. The server manages gRPC communication, integrates with language models, and coordinates the execution of reverse engineering tools based on AI-generated plans.

For more information on the gRPC services provided by the server, see [gRPC Services](#5.1).

---

# Page: gRPC Services

# gRPC Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [protocol/RevaChat.proto](protocol/RevaChat.proto)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/__init__.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/__init__.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/llm_tools.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/llm_tools.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py)

</details>



## Purpose and Scope

This document provides a detailed overview of the gRPC services used within the Reverse Engineering Assistant (ReVa). These services form the communication backbone between different components of the system, enabling bidirectional interaction between the AI assistant, the Ghidra plugin, and the standalone chat client. For information about the overall system architecture, see [Architecture](#2), and for details about the tools implemented using these services, see [Reverse Engineering Tools](#5.2).

## Service Architecture Overview

The ReVa system uses gRPC (Google Remote Procedure Call) as its primary communication protocol. This provides a strongly-typed, efficient mechanism for inter-process communication between the various components of the system.

### Communication Flow Diagram

```mermaid
flowchart TB
    subgraph "Clients"
        RC["reva-chat"]
        GE["Ghidra Extension"]
    end
    
    subgraph "reva-server"
        GS["gRPC Server"]
        
        subgraph "Services"
            CS["RevaChatService"]
            DS["RevaDecompilationService"] 
            SS["RevaSymbolService"]
            CmS["RevaCommentService"]
            CrS["RevaCursorService"]
            RS["RevaReferenceService"]
            BS["RevaBookmarkService"]
            DaS["RevaDataService"]
            HS["RevaHeartbeatService"]
            HaS["RevaHandshakeService"]
        end
        
        REA["ReverseEngineeringAssistant"]
    end
    
    RC --> CS
    GE --> DS
    GE --> SS
    GE --> CmS
    GE --> CrS
    GE --> RS
    GE --> BS
    GE --> DaS
    GE --> HS
    GE --> HaS
    
    CS --> REA
    DS --> REA
    SS --> REA
    CmS --> REA
    CrS --> REA
    RS --> REA
    BS --> REA
    DaS --> REA
    HS --> REA
    HaS --> REA
```

Sources: [protocol/RevaChat.proto](), [reverse_engineering_assistant/api_server_tools/llm_tools.py](), [reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py]()

## Core gRPC Services

The ReVa system implements multiple gRPC services to handle different aspects of the reverse engineering workflow:

| Service | Purpose | Primary Client |
|---------|---------|----------------|
| RevaChatService | Handles conversational interaction with the LLM | reva-chat |
| RevaDecompilationService | Retrieves decompiled functions from Ghidra | reva-server |
| RevaSymbolService | Manages symbol names and lookups | reva-server |
| RevaCommentService | Manages code comments in Ghidra | reva-server |
| RevaCursorService | Gets current cursor location in Ghidra | reva-server |
| RevaReferenceService | Retrieves cross-references | reva-server |
| RevaBookmarkService | Manages Ghidra bookmarks | reva-server |
| RevaDataService | Retrieves raw program data | reva-server |
| RevaHeartbeatService | Maintains connection status | Both clients |
| RevaHandshakeService | Establishes initial connection | Both clients |

Sources: [protocol/RevaChat.proto]()

## Service Implementation Details

### Protocol Definition Example

Each service is defined using Protocol Buffers (protobuf), which generates the necessary server and client code. Here's an example of the RevaChatService protocol definition:

```mermaid
classDiagram
    class "RevaChatService" {
        +chat(RevaChatMessage) RevaChatMessageResponse
        +chatResponseStream(RevaChatMessage) stream RevaChatMessageResponse
        +chatStream(stream RevaChatMessage) stream RevaChatMessageResponse
        +shutdown(RevaChatShutdown) RevaChatShutdownResponse
    }
    
    class "RevaChatMessage" {
        +string chatId
        +string message
        +string project
        +string programName
        +OllamaConfig ollama
        +OpenAIConfig openai
    }
    
    class "RevaChatMessageResponse" {
        +string chatId
        +string thought
        +string message
    }
    
    class "OllamaConfig" {
        +string url
        +string model
    }
    
    class "OpenAIConfig" {
        +string model
        +string token
    }
    
    "RevaChatService" ..> "RevaChatMessage"
    "RevaChatService" ..> "RevaChatMessageResponse"
    "RevaChatMessage" ..> "OllamaConfig"
    "RevaChatMessage" ..> "OpenAIConfig"
```

Sources: [protocol/RevaChat.proto:1-52]()

### RevaChatService Implementation

The `RevaChatService` is implemented in the `RevaChat` class, which handles communication between the chat client and the LLM. It provides three main methods:

1. `chat` - Single turn chat with no history
2. `chatResponseStream` - Single turn chat that includes the assistant's thought process
3. `chatStream` - Multi-turn chat with history and thought process

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "RevaChatService" as RCS
    participant "ReverseEngineeringAssistant" as REA
    participant "LLM" as LLM
    
    C->>RCS: chatResponseStream(message)
    RCS->>REA: new ReverseEngineeringAssistant(model)
    RCS->>REA: query(message)
    
    REA->>LLM: Generate response
    
    loop For each thought
        LLM-->>REA: Intermediate thought
        REA-->>RCS: callback(thought)
        RCS-->>C: RevaChatMessageResponse(thought)
    end
    
    LLM-->>REA: Final response
    REA-->>RCS: Return response
    RCS-->>C: RevaChatMessageResponse(message)
```

Sources: [reverse_engineering_assistant/api_server_tools/llm_tools.py:25-134]()

## Remote Tool Implementation

The ReVa system uses a common base class, `RevaRemoteTool`, for implementing tools that communicate with Ghidra via gRPC:

```mermaid
classDiagram
    class "RevaTool" {
        +project: AssistantProject
        +llm: RevaModel
        +tool_functions: List
    }
    
    class "RevaRemoteTool" {
        +channel: gRPC Channel
        +resolve_to_address_and_symbol(thing: str): Tuple[str, Optional[str]]
    }
    
    class "RevaBookmarks" {
        +get_bookmarks(): List[Dict[str, str]]
        +add_bookmark(address_or_symbol: str, category: str, description: str): str
    }
    
    "RevaTool" <|-- "RevaRemoteTool"
    "RevaRemoteTool" <|-- "RevaBookmarks"
```

Sources: [reverse_engineering_assistant/api_server_tools/__init__.py:25-91](), [reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py:16-65]()

### Example: Bookmark Service Implementation

This example shows how the `RevaBookmarks` tool communicates with the Ghidra plugin using the Bookmark service:

```mermaid
sequenceDiagram
    participant "ReverseEngineeringAssistant" as REA
    participant "RevaBookmarks Tool" as RBT
    participant "RevaBookmarkStub" as Stub
    participant "gRPC Server" as GRPC
    participant "Ghidra Plugin" as GP
    
    REA->>RBT: add_bookmark(address, category, description)
    RBT->>RBT: resolve_to_address_and_symbol(address)
    RBT->>Stub: add_bookmark(request)
    Stub->>GRPC: Forward request
    GRPC->>GP: Execute in Ghidra
    GP-->>GRPC: Result
    GRPC-->>Stub: Response
    Stub-->>RBT: Response
    RBT-->>REA: "Added bookmark successfully"
```

Sources: [reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py:16-65]()

## Message Handling and Connection Management

The ReVa system uses a connection management system to maintain gRPC channels between components:

```mermaid
classDiagram
    class "RevaMessageHandler" {
        +handles_type
    }
    
    class "get_channel()" {
        Returns gRPC channel
    }
    
    class "register_message_handler()" {
        Registers a message handler
    }
    
    "RevaRemoteTool" ..> "get_channel()"
    "register_message_handler()" ..> "RevaMessageHandler"
```

Sources: [reverse_engineering_assistant/api_server_tools/__init__.py:13-36]()

## Implementation Details

### Model Selection from Request

The RevaChatService supports both OpenAI and Ollama models, which are specified in the request message:

```mermaid
flowchart TB
    RCM["RevaChatMessage"]
    RCS["RevaChat Service"]
    OL["Ollama LLM"]
    OA["OpenAI LLM"]
    
    RCM --> |"contains model config"| RCS
    RCS --> |"if ollama.model"| OL
    RCS --> |"if openai.model"| OA
```

Sources: [reverse_engineering_assistant/api_server_tools/llm_tools.py:28-36]()

## Error Handling

gRPC services in ReVa include error handling mechanisms, particularly for resolving addresses and symbols:

```mermaid
flowchart TB
    RT["RevaRemoteTool"]
    RS["resolve_to_address_and_symbol()"]
    VA["Validate address"]
    VS["Validate symbol"]
    GS["Get Symbol via gRPC"]
    
    RT --> RS
    RS --> VA
    RS --> VS
    RS --> GS
    GS --> |"if not found"| ER["Raise RevaToolException"]
```

Sources: [reverse_engineering_assistant/api_server_tools/__init__.py:37-91]()

---

# Page: Reverse Engineering Tools

# Reverse Engineering Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-assistant/src/main/java/reva/RevaPlugin.java](ghidra-assistant/src/main/java/reva/RevaPlugin.java)
- [protocol/RevaChat.proto](protocol/RevaChat.proto)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/__init__.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/__init__.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/comment.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/comment.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/cross_reference.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/cross_reference.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/cursor.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/cursor.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/data.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/data.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/decompilation.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/decompilation.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/symbols.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tool_box/symbols.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py](reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/re_tools.py)

</details>



This page documents the reverse engineering tools implemented in the ReVa server that are used by the assistant to interact with Ghidra. These tools form the core functionality that allows the AI to understand and modify reverse engineering artifacts.

For information about how these tools are integrated with Ghidra, see [Ghidra Integration](#4). For details on how the gRPC services expose these tools to clients, see [gRPC Services](#5.1).

## Tool Architecture Overview

The reverse engineering tools are implemented as Python classes that inherit from a common base class called `RevaRemoteTool`. Each tool provides specific functionality for interacting with different aspects of Ghidra analysis.

```mermaid
classDiagram
    RevaTool <|-- RevaRemoteTool
    RevaRemoteTool <|-- RevaDecompilation
    RevaRemoteTool <|-- RevaCrossReferenceTool
    RevaRemoteTool <|-- RevaGetSymbols
    RevaRemoteTool <|-- RevaSetSymbolName
    RevaRemoteTool <|-- RevaGetCursor
    RevaRemoteTool <|-- RevaSetComment
    RevaRemoteTool <|-- RevaData
    RevaRemoteTool <|-- RevaBookmarks

    class RevaRemoteTool {
        +channel: gRPC_Channel
        +resolve_to_address_and_symbol(thing: str): Tuple[str, Optional[str]]
    }

    class RevaDecompilation {
        +get_decompilation_for_function(function_name_or_address: str): Dict
        +update_variable_in_function(variable_name: str, new_name: str, new_type: str, containing_function: str): str
        +update_multiple_variables_in_function(updates: List[Dict], containing_function: str): List[str]
    }

    class RevaCrossReferenceTool {
        +get_references(address_or_symbol: str): Dict
        +get_references_to(address_or_symbol: str): List[str]
        +get_references_from(address_or_symbol: str): List[str]
    }

    class RevaGetSymbols {
        +get_symbol_count(): int
        +get_symbols(): List[Dict]
        +get_symbol(address_or_name: str): Dict
        +get_function_count(): int
        +get_functions_paginated(page: int, page_size: int): List[Dict]
    }

    class RevaSetSymbolName {
        +set_symbol_name(new_name: str, old_name_or_address: str): Dict
        +set_multiple_symbol_names(new_names: Dict[str, str]): List[Dict]
    }

    class RevaGetCursor {
        +get_cursor(): Dict
    }

    class RevaSetComment {
        +set_comment(address_or_symbol: str, comment: str): str
        +set_multiple_comments(comments: Dict[str, str]): List[str]
    }

    class RevaData {
        +list_strings(): List[Dict]
        +list_data(): List[Dict]
        +get_data(address_or_symbol: str, size: Optional[int]): Dict
        +set_global_data_type(address_or_symbol: str, data_type: Optional[str], new_name: Optional[str]): str
        +xor_data(hex_string: str, key_byte: str): str
        +base64_decode_string(base64_string: str): str
    }

    class RevaBookmarks {
        +get_bookmarks(): List[Dict]
        +add_bookmark(address_or_symbol: str, category: str, description: str): str
    }
```

Sources: [reverse_engineering_assistant/api_server_tools/re_tools.py:1-17](), [reverse_engineering_assistant/api_server_tools/__init__.py:25-91]()

## Communication Flow

The tools communicate with Ghidra through a bidirectional gRPC channel. When a tool method is called, it constructs a gRPC request message, sends it to the Ghidra plugin, and receives a response.

```mermaid
sequenceDiagram
    participant LLM as "Language Model"
    participant REA as "ReverseEngineeringAssistant"
    participant Tool as "RevaRemoteTool"
    participant gRPC as "gRPC Channel"
    participant Plugin as "RevaPlugin (Ghidra)"
    participant Handler as "RevaHandler"
    participant Ghidra as "Ghidra API"

    LLM->>REA: Create tool request
    REA->>Tool: Call tool method
    Tool->>Tool: Construct request message
    Tool->>gRPC: Send gRPC request
    gRPC->>Plugin: Forward to RevaPlugin
    Plugin->>Handler: Route to appropriate handler
    Handler->>Ghidra: Execute Ghidra API calls
    Ghidra-->>Handler: Return results
    Handler-->>Plugin: Format response
    Plugin-->>gRPC: Send gRPC response
    gRPC-->>Tool: Receive response
    Tool-->>REA: Return processed result
    REA-->>LLM: Provide tool result
```

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:276-285](), [reverse_engineering_assistant/api_server_tools/__init__.py:33-40]()

## Tool Registration

Tools are registered using a decorator pattern. Each tool class is decorated with `@register_tool`, which adds it to a global registry that the `ReverseEngineeringAssistant` uses to construct its available tools.

```python
@register_tool
class RevaDecompilation(RevaRemoteTool):
    # Tool implementation
```

When the `re_tools.py` file is imported, all the tool classes are imported, which triggers the registration process:

```python
from reverse_engineering_assistant.api_server_tools.re_tool_box.decompilation import RevaDecompilation
from reverse_engineering_assistant.api_server_tools.re_tool_box.cross_reference import RevaCrossReferenceTool
from reverse_engineering_assistant.api_server_tools.re_tool_box.symbols import RevaGetSymbols, RevaSetSymbolName
from reverse_engineering_assistant.api_server_tools.re_tool_box.cursor import RevaGetCursor
from reverse_engineering_assistant.api_server_tools.re_tool_box.comment import RevaSetComment
from reverse_engineering_assistant.api_server_tools.re_tool_box.data import RevaData
from reverse_engineering_assistant.api_server_tools.re_tool_box.bookmarks import RevaBookmarks
```

Sources: [reverse_engineering_assistant/api_server_tools/re_tools.py:1-17]()

## Tool Details

Each tool provides specific functionality for interacting with different aspects of the Ghidra analysis environment. Below are detailed descriptions of each tool.

### RevaDecompilation

This tool provides methods for retrieving and manipulating decompiled code.

| Method | Description |
|--------|-------------|
| `get_decompilation_for_function` | Retrieves the decompiled code for a function by name or address |
| `update_variable_in_function` | Updates the name and type of a variable in a function |
| `update_multiple_variables_in_function` | Updates multiple variables in a function in a single operation |

Notable features:
- Cleans up warnings from decompilation to avoid confusing the LLM
- Returns structured data including function signature, variables, and call references
- Provides a way to batch update multiple variables for efficiency

Sources: [reverse_engineering_assistant/api_server_tools/re_tool_box/decompilation.py:14-204]()

### RevaCrossReferenceTool

This tool helps identify relationships between code and data by finding references.

| Method | Description |
|--------|-------------|
| `get_references` | Gets all incoming and outgoing references for an address or symbol |
| `get_references_to` | Gets only incoming references (what refers to this entity) |
| `get_references_from` | Gets only outgoing references (what this entity refers to) |

This tool is particularly useful for understanding call graphs and data usage patterns in the program.

Sources: [reverse_engineering_assistant/api_server_tools/re_tool_box/cross_reference.py:12-69]()

### RevaGetSymbols and RevaSetSymbolName

These tools handle symbol management, allowing the assistant to gather information about symbols and rename them.

#### RevaGetSymbols

| Method | Description |
|--------|-------------|
| `get_symbol_count` | Returns the total number of symbols in the program |
| `get_symbols` | Gets detailed information about all symbols |
| `get_symbol` | Gets detailed information about a specific symbol |
| `get_function_count` | Gets the total number of functions |
| `get_functions_paginated` | Gets a paginated list of functions |

#### RevaSetSymbolName

| Method | Description |
|--------|-------------|
| `set_symbol_name` | Renames a symbol |
| `set_multiple_symbol_names` | Renames multiple symbols in a batch |

These tools are separated to maintain a clear distinction between information retrieval and program modification.

Sources: [reverse_engineering_assistant/api_server_tools/re_tool_box/symbols.py:16-209]()

### RevaGetCursor

This simple but important tool determines where the user is currently focused in the Ghidra interface.

| Method | Description |
|--------|-------------|
| `get_cursor` | Returns information about the current cursor location including address, symbol, and function |

This allows the assistant to respond contextually to questions about "this function" or "this address" based on what the user is viewing.

Sources: [reverse_engineering_assistant/api_server_tools/re_tool_box/cursor.py:14-45]()

### RevaSetComment

This tool allows the assistant to document its findings by adding comments to the Ghidra database.

| Method | Description |
|--------|-------------|
| `set_comment` | Sets a comment at a specific address or symbol |
| `set_multiple_comments` | Sets multiple comments in a batch |

Comments are valuable for preserving the assistant's analysis and insights for future reference.

Sources: [reverse_engineering_assistant/api_server_tools/re_tool_box/comment.py:17-65]()

### RevaData

This tool provides access to binary data and strings in the program.

| Method | Description |
|--------|-------------|
| `list_strings` | Gets a list of defined strings in the program |
| `list_data` | Gets a list of defined data in the program |
| `get_data` | Gets raw data at a specific address |
| `set_global_data_type` | Sets the data type or name of data |
| `xor_data` | Applies an XOR operation to a data buffer |
| `base64_decode_string` | Decodes a base64 encoded string |

This tool combines program analysis with utility functions to help analyze encoded data.

Sources: [reverse_engineering_assistant/api_server_tools/re_tool_box/data.py:16-154]()

### RevaBookmarks

This tool allows the assistant to manage Ghidra bookmarks, which help track important locations.

| Method | Description |
|--------|-------------|
| `get_bookmarks` | Gets a list of all bookmarks in the program |
| `add_bookmark` | Adds a new bookmark at a specific address or symbol |

Bookmarks created by the assistant are placed in a special category prefixed with "ReVa." to distinguish them from user-created bookmarks.

Sources: [reverse_engineering_assistant/api_server_tools/re_tool_box/bookmarks.py:16-65]()

## Address Resolution

A key capability shared by all tools is the `resolve_to_address_and_symbol` method inherited from `RevaRemoteTool`. This method converts a string reference (which could be a hex address, a namespaced address, or a symbol name) into a standardized address and optional symbol.

```mermaid
flowchart TD
    Start["resolve_to_address_and_symbol(thing)"] --> A{"Is it a hex number?"}
    A -->|Yes| B["Convert to address"]
    A -->|No| C{"Contains '::'?"}
    C -->|Yes| D{"Last part is hex?"}
    D -->|Yes| E["Use as namespaced address"]
    D -->|No| F["Assume it's a symbol"]
    C -->|No| F
    B --> G["Call Ghidra API to validate"]
    E --> G
    F --> G
    G --> H["Return (address, symbol)"]
```

This robust resolution mechanism helps reduce hallucinations and ensures tools work with valid addresses, even when the input format varies.

Sources: [reverse_engineering_assistant/api_server_tools/__init__.py:37-91]()

## Integration with Ghidra Plugin

The Ghidra RevaPlugin registers handlers for each tool type. When the plugin is loaded, it sets up service endpoints that correspond to each tool:

```java
// MARK: Register Services
server.addService(new RevaHandshake(this));
server.addService(new RevaGetDecompilation(this));
server.addService(new RevaSymbol(this));
server.addService(new RevaComment(this));
server.addService(new RevaGetCursor(this));
server.addService(new RevaHeartbeat(this));
server.addService(new RevaData(this));
server.addService(new RevaReferences(this));
server.addService(new RevaBookmarks(this));
```

These handlers implement the gRPC service interfaces that the Python tools communicate with.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:276-285]()

## Action Management

When tools make changes to the Ghidra database, these changes are tracked as RevaActions which can be reviewed by the user. The `RevaPlugin` has an `addAction` method that either automatically applies the action or holds it for user review, depending on the configuration:

```java
public void addAction(RevaAction action) {
    if (autoAcceptActions()) {
        action.accept();
    }
    // Always add for tracking the action in the UI.
    actionTableProvider.addAction(action);
}
```

This ensures transparency and user control over modifications made by the assistant.

Sources: [ghidra-assistant/src/main/java/reva/RevaPlugin.java:79-85]()

## Summary

The Reverse Engineering Tools form the bridge between the AI assistant and Ghidra, providing a clean, structured interface for performing common reverse engineering tasks. Each tool is focused on a specific aspect of reverse engineering, making the system modular and maintainable.

By communicating through gRPC and using a consistent pattern for address resolution, the tools ensure reliable communication between the Python-based assistant and the Java-based Ghidra plugin. This architecture allows the assistant to perform complex reverse engineering tasks while maintaining a clear separation of concerns.

---

# Page: reva-chat

# reva-chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [reverse-engineering-assistant/pyproject.toml](reverse-engineering-assistant/pyproject.toml)
- [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py](reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py](reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py)

</details>



The `reva-chat` component serves as the primary command-line interface for interacting with the Reverse Engineering Assistant (ReVa). It provides a user-friendly chat interface that connects to a running instance of the `reva-server`, which is typically hosted within the Ghidra extension. This document outlines the architecture, functionality, and usage of the `reva-chat` component.

For information about the server component that `reva-chat` connects to, see [reva-server](#5).

## Architecture Overview

`reva-chat` is designed as a standalone Python application that can discover and connect to running Ghidra instances with the ReVa extension. It handles communication with the server via gRPC, provides a user interface for chat interaction, and supports multiple language model providers.

```mermaid
graph TD
    subgraph "User Interface"
        User["User"] --> |"enters queries"| RC["reva-chat CLI"]
        RC --> |"displays responses"| User
    end
    
    subgraph "Communication"
        RC <--> |"gRPC streaming"| RS["reva-server"]
        RS <--> |"gRPC"| GP["RevaPlugin in Ghidra"]
    end
    
    subgraph "Configuration"
        RC --> |"configures"| LLMConfig["LLM Configuration"]
        LLMConfig --> OpenAI["OpenAI Settings"]
        LLMConfig --> Ollama["Ollama Settings"]
    end
    
    subgraph "Discovery"
        RC --> |"searches for"| CF["Connection Files in ~/.reva/"]
        CF --> |"created by"| GP
    end
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:130-146](), [reverse-engineering-assistant/pyproject.toml:38-39]()

## Command-Line Interface

`reva-chat` is installed as a command-line script through the Python package. The entry point is defined in `pyproject.toml` and implemented in the `chat_client.py` file.

### Usage and Options

```
reva-chat [options]
```

Key command-line options include:

| Option | Default | Description |
|--------|---------|-------------|
| `--host` | `localhost` | The host to connect to |
| `--port` | (auto-discovered) | The port to connect to |
| `--project` | (auto-discovered) | The project to connect to |
| `--program` | (none) | The program to connect to |
| `--debug` | (disabled) | Enable debug logging |
| `--provider` | `openai` or `ollama` | The inference provider to use |
| `--openai-api-key` | `$OPENAI_API_KEY` | The OpenAI API key |
| `--ollama-url` | `http://127.0.0.1:11434` | The Ollama URL |
| `--model` | Provider-dependent | The LLM model to use |

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:131-160]()

## Extension Discovery

One of the key features of `reva-chat` is its ability to automatically discover running Ghidra instances with the ReVa extension enabled. This eliminates the need for users to manually specify connection details.

```mermaid
sequenceDiagram
    participant User as "User"
    participant RC as "reva-chat"
    participant FS as "File System"
    participant GE as "Ghidra Extension"
    
    User->>RC: Launch reva-chat
    RC->>FS: Search for connection files in ~/.reva/
    FS-->>RC: Return connection file paths
    
    loop For each connection file
        RC->>FS: Read file content (host:port)
        FS-->>RC: Return connection string
        RC->>GE: Send heartbeat request to validate connection
        alt Connection valid
            GE-->>RC: Return heartbeat response with project info
        else Connection invalid
            RC->>FS: Remove stale connection file
        end
    end
    
    alt Multiple valid extensions found
        RC->>User: Display selection dialog
        User-->>RC: Select desired extension
    else Single valid extension found
        RC->>RC: Auto-select the extension
    end
    
    RC->>GE: Establish gRPC connection
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:75-90](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:92-128](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:164-214]()

### Connection File Mechanism

The `reva-chat` client discovers Ghidra extensions by checking for connection files in the `.reva` directory within the user's home directory. These files:

- Follow the naming pattern: `reva-connection-*.connection`
- Contain a simple string in the format `hostname:port`
- Are created by the Ghidra extension when it starts

Connection files are verified through a heartbeat mechanism that sends a `RevaHeartbeatRequest` to the specified host and port. If the server responds, the connection is considered valid.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:75-90](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:92-112]()

## Communication Flow

`reva-chat` communicates with the server using gRPC bidirectional streaming, which allows for real-time updates and responses.

```mermaid
graph TD
    subgraph "reva-chat Client"
        UI["User Interface\n(prompt_toolkit)"] --> |"input"| SQ["Send Queue"]
        SQ --> |"message"| GT["gRPC Thread"]
        GT --> |"response"| RQ["Receive Queue"]
        RQ --> |"formatted output"| RC["Rich Console"]
        RC --> |"display"| UI
    end
    
    GT <--> |"bidirectional stream\nRevaChatService.chatStream"| RS["reva-server"]
    
    subgraph "Message Types"
        GT --> |"sends"| CM["RevaChatMessage\n- chatId\n- project\n- message\n- provider config"]
        GT --> |"receives"| CR["RevaChatMessageResponse\n- thought\n- message"]
    end
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:238-245](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:253-266]()

### Message Structure

Messages sent to the server use the `RevaChatMessage` protocol buffer definition, which includes:

- `chatId`: A unique identifier for the chat session
- `project`: The project name
- `message`: The user's query
- Provider-specific configuration (either `openai` or `ollama` fields)

Responses from the server use the `RevaChatMessageResponse` protocol buffer definition, which can include:
- `thought`: Intermediate "thinking" output from the LLM
- `message`: The final response to the user's query

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:25-26](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:253-266]()

## User Interface

`reva-chat` provides a simple yet effective command-line interface using the `prompt_toolkit` and `rich` libraries.

### Input Processing

The client uses `prompt_toolkit` to handle user input, providing features like:
- Command history with persistence across sessions
- Line editing capabilities
- Support for keyboard shortcuts

### Output Formatting

Responses from the server are formatted using the `rich` library, which enables:
- Markdown rendering for structured content
- Visual differentiation between "thinking" steps and final responses
- Status indicators with rotating "thinking" emojis during processing

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:218-231](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:269-283](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:59-73]()

## Interactive Chat Session Flow

```mermaid
sequenceDiagram
    participant User
    participant Chat as "reva-chat"
    participant Server as "reva-server"
    participant LLM as "Language Model"
    
    User->>Chat: Enter query
    Chat->>Chat: Generate unique chat ID if new session
    Chat->>Server: Send RevaChatMessage with query and LLM config
    
    Server->>LLM: Process query
    
    loop During processing
        LLM-->>Server: Generate intermediate thought
        Server-->>Chat: Stream thought in RevaChatMessageResponse
        Chat-->>User: Display thought with thinking emoji
    end
    
    LLM-->>Server: Generate final response
    Server-->>Chat: Stream final message in RevaChatMessageResponse
    Chat-->>User: Display formatted response
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:246-285]()

## LLM Provider Integration

`reva-chat` supports multiple language model providers, allowing users to choose the one that best fits their needs.

### Provider Configuration

The client currently supports two providers:

1. **OpenAI**
   - Configuration includes model name (default: `gpt-4o`) and API key
   - API key can be provided via command-line or environment variable

2. **Ollama**
   - Configuration includes model name (default: `llama3`) and server URL
   - Default URL is `http://127.0.0.1:11434`

The provider configuration is embedded in the `RevaChatMessage` sent to the server, allowing the server to communicate with the appropriate LLM.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:152-160](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:258-266]()

## Error Handling and Logging

`reva-chat` includes robust error handling and logging mechanisms to help diagnose issues.

### Logging

Logs are written to an OS-appropriate temporary directory:
- Windows: `%TEMP%\reva-chat.log`
- Unix/Linux/macOS: `/tmp/reva-chat.log`

Debug logging can be enabled with the `--debug` flag, which increases verbosity and outputs logs to stdout.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:37-45](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:148-150]()

### Crash Handling

In case of errors, the client can generate crash dumps to help diagnose issues. Crash dumps include information about the exception, traceback, and assistant details and are saved to a location accessible to the user.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:13-112]()

## Summary

The `reva-chat` component provides a streamlined user interface for interacting with the Reverse Engineering Assistant. Its key features include:

1. **Extension Discovery** - Automatically finds and connects to running Ghidra instances with the ReVa extension
2. **Provider Flexibility** - Supports both OpenAI and Ollama as LLM providers
3. **Real-time Responses** - Uses bidirectional streaming for immediate feedback
4. **Formatted Output** - Renders Markdown responses for improved readability
5. **Session Persistence** - Maintains chat history per project

For information about the server component that `reva-chat` connects to, see [reva-server](#5). For details on the UI and interaction patterns, see [UI and Interaction](#6.1).

---

# Page: UI and Interaction

# UI and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ghidra-assistant/README.md](ghidra-assistant/README.md)
- [ghidra-assistant/lib/protoc-4.26.1.pom](ghidra-assistant/lib/protoc-4.26.1.pom)
- [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py](reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py)

</details>



This document details the user interface and interaction patterns of the `reva-chat` command-line application, which serves as the primary interface for users to interact with the Reverse Engineering Assistant (ReVa). This page focuses on how users communicate with ReVa through the chat interface, how the tool discovers and connects to Ghidra instances, and how the UI presents information to the user.

For information about how `reva-chat` communicates with the backend server, see [Communication Flow](#2.1).

## Command-line Interface Overview

The `reva-chat` tool provides a conversational interface where users can type natural language queries and receive responses from the AI assistant. The interface is built using `prompt_toolkit` for input handling and `rich` for styled output formatting.

```mermaid
flowchart TD
    User["User"] -- "Types query" --> CLI["Command Line Interface"]
    CLI -- "Displays formatted output" --> User
    
    subgraph "reva-chat"
        CLI -- "Processes input" --> InputHandler["Input Handler\n(PromptSession)"]
        InputHandler -- "Sends to server" --> GRPC["gRPC Client"]
        GRPC -- "Receives responses" --> OutputFormatter["Output Formatter\n(Rich Console)"]
        OutputFormatter -- "Renders markdown" --> CLI
        History["Chat History\n(FileHistory)"] <--> InputHandler
    end
    
    GRPC <--> RevaChatService["RevaChatService"]
    
    subgraph "reva-server"
        RevaChatService
    end
```

**Sources:** [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:1-293]()

## Startup and Connection Process

When `reva-chat` is launched, it follows a specific startup sequence to discover and connect to a running Ghidra instance with the ReVa plugin enabled.

```mermaid
sequenceDiagram
    participant User
    participant RevaCLI as "reva-chat"
    participant Files as ".reva Connection Files"
    participant Ghidra as "Ghidra with ReVa Plugin"
    
    User->>RevaCLI: Launch reva-chat
    
    RevaCLI->>Files: Search for connection files
    Files-->>RevaCLI: Return connection details
    
    loop For each connection
        RevaCLI->>Ghidra: Heartbeat request
        Ghidra-->>RevaCLI: Heartbeat response
    end
    
    alt Single connection found
        RevaCLI->>RevaCLI: Auto-select connection
    else Multiple connections found
        RevaCLI->>User: Show selection dialog
        User-->>RevaCLI: Select project
    else No connections found
        RevaCLI->>User: Wait for Ghidra to start
        loop For 30 seconds
            RevaCLI->>Files: Search for new connections
        end
    end
    
    RevaCLI->>Ghidra: Establish gRPC connection
    RevaCLI->>User: Display welcome message
```

**Sources:** [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:132-228]()

## Connection Discovery Mechanism

The `reva-chat` tool uses a file-based mechanism to discover running Ghidra instances with the ReVa plugin. The connection discovery process is managed by several key functions:

```mermaid
flowchart TD
    main["main()"] --> find_connectable["find_connectable_extensions()"]
    find_connectable --> check_connect["check_connectivity()"]
    check_connect --> get_active["get_active_extensions()"]
    
    subgraph "Discovery Flow"
        find_connectable -- "Reads files from" --> RevaTempDir[".reva directory\nin user home"]
        RevaTempDir -- "Contains" --> ConnectionFiles["reva-connection-*.connection files"]
        check_connect -- "Tests connection with" --> HeartbeatRequest["RevaHeartbeatRequest"]
        get_active -- "Collects" --> ConnectableExt["List of connectable extensions"]
    end
    
    ConnectableExt -- "Used to" --> SelectConnection["Select connection"]
    SelectConnection -- "If multiple" --> RadioDialog["radiolist_dialog"]
    SelectConnection -- "If one" --> AutoSelect["Auto-select"]
    
    RadioDialog -- "User selects" --> EstablishConnection["Establish gRPC connection"]
    AutoSelect -- "Auto selects" --> EstablishConnection
```

**Sources:** [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:75-128](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:163-214]()

## Chat Interface Components

The chat interface is built using several key components that handle user input, message display, and communication with the server.

### Key UI Components

| Component | Class/Library | Purpose |
|-----------|---------------|---------|
| Input Handler | `PromptSession` | Manages user input with history support |
| Command History | `FileHistory` | Stores past commands for retrieval |
| Output Formatter | `rich.Console` | Renders styled text and markdown |
| Markdown Renderer | `rich.Markdown` | Formats assistant responses as markdown |
| Status Indicator | `console.status` | Shows "thinking" animations during processing |
| Message Queue | `queue.Queue` | Handles asynchronous message passing |
| Thread Management | `threading.Thread` | Manages concurrent I/O operations |

**Sources:** [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:8-12](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:230-245]()

## Conversation Flow

The conversation between the user and the assistant follows a specific flow:

```mermaid
sequenceDiagram
    participant User
    participant ConsoleUI as "Console UI"
    participant MessageQueue as "Message Queues"
    participant gRPC as "gRPC Client"
    participant Server as "reva-server"
    
    User->>ConsoleUI: Type query
    ConsoleUI->>ConsoleUI: Format and display query
    
    ConsoleUI->>MessageQueue: Queue chat message
    
    activate MessageQueue
    MessageQueue->>gRPC: Send message to server
    
    gRPC->>Server: chatStream RPC
    activate Server
    
    Server->>Server: Process with LLM
    
    loop For each thought/update
        Server-->>gRPC: Stream thought
        gRPC-->>MessageQueue: Queue thought response
        MessageQueue-->>ConsoleUI: Get response
        ConsoleUI-->>User: Display thinking emoji + thought
    end
    
    Server-->>gRPC: Stream final message
    deactivate Server
    
    gRPC-->>MessageQueue: Queue message response
    deactivate MessageQueue
    
    MessageQueue-->>ConsoleUI: Get response
    ConsoleUI-->>User: Display final formatted answer
```

**Sources:** [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:238-283]()

## UI Output Formatting

The `reva-chat` interface displays different types of outputs:

1. **User queries**: Displayed in green
2. **Thinking indicators**: Random emojis with "Thinking..." text during processing
3. **Thought processes**: The assistant's reasoning shown as markdown
4. **Final responses**: Formatted markdown with the assistant's answer
5. **Status messages**: Connection information and error messages

```
> What does this function do?

[green]What does this function do?[/green]

---

### 🤔 - ReVa Thinking...
I need to examine the function at the current cursor position to understand its purpose...

# 👩‍💻 - ReVa

>What does this function do?

This function `main` appears to be the entry point of the program...
```

**Sources:** [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:250-283]()

## Command-line Arguments

The `reva-chat` command supports various command-line arguments to configure its behavior:

| Argument | Default | Description |
|----------|---------|-------------|
| `--host` | localhost | The host to connect to |
| `--port` | *Discovered* | The port to connect to |
| `--project` | *Discovered* | The project to connect to |
| `--program` | *None* | The program to connect to |
| `--debug` | *False* | Enable debug logging |
| `--provider` | openai/ollama | The inference provider to use |
| `--openai-api-key` | OPENAI_API_KEY | The OpenAI API key |
| `--ollama-url` | http://127.0.0.1:11434 | The Ollama URL |
| `--model` | Provider default | The model name to use |

**Sources:** [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:131-160]()

## Provider Configuration

The `reva-chat` tool supports multiple LLM providers, which can be configured through command-line arguments:

```mermaid
flowchart TD
    CLI["reva-chat"] -- "Configures" --> Provider["LLM Provider"]
    
    Provider -- "If OpenAI" --> OpenAI["OpenAI\nDefault: gpt-4o"]
    Provider -- "If Ollama" --> Ollama["Ollama\nDefault: llama3"]
    
    OpenAI -- "Requires" --> APIKey["API Key\nFrom --openai-api-key\nor OPENAI_API_KEY env var"]
    Ollama -- "Configures" --> URL["Ollama URL\nDefault: http://127.0.0.1:11434"]
    
    CLI -- "Sends config to" --> Server["reva-server"]
    Server -- "Uses" --> Provider
```

**Sources:** [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:141-166](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:258-266]()

## Chat History Management

The `reva-chat` tool maintains a history of user queries in a file located at:

```
~/.cache/reverse-engineering-assistant/{project_name}/chat-questions.txt
```

This enables users to access their command history using the up/down arrow keys during a chat session, providing a convenient way to reuse or modify previous queries.

**Sources:** [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:218-231]()

## Error Handling and User Feedback

The interface includes several feedback mechanisms for users:

1. **Connection status**: Displays information about discovered connections
2. **Thinking indicators**: Shows when the assistant is processing
3. **Error messages**: Displays issues with connections or processing
4. **Debug logging**: Optional detailed logging to a file at `/tmp/reva-chat.log` or `%TEMP%\reva-chat.log`
5. **Cancellation handling**: Allows users to cancel in-progress requests

**Sources:** [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:38-45](), [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py:284-287]()

## Integration with Ghidra

While this document focuses on the `reva-chat` UI, it's important to understand how it integrates with the Ghidra extension. The Ghidra extension provides the functionality that ReVa uses to analyze and modify binary files, while `reva-chat` provides the user interface for interacting with ReVa.

For more information about the Ghidra integration, see [Ghidra Integration](#4) and [RevaPlugin Architecture](#4.1).

**Sources:** [README.md:88-101](), [ghidra-assistant/README.md:1-27]()

---

# Page: Extension Discovery

# Extension Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-assistant/src/main/java/reva/Actions/RevaAction.java](ghidra-assistant/src/main/java/reva/Actions/RevaAction.java)
- [ghidra-assistant/src/main/java/reva/Actions/RevaActionTable.java](ghidra-assistant/src/main/java/reva/Actions/RevaActionTable.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaHandshake.java](ghidra-assistant/src/main/java/reva/Handlers/RevaHandshake.java)
- [ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java](ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java)
- [protocol/RevaHandshake.proto](protocol/RevaHandshake.proto)
- [protocol/RevaHeartbeat.proto](protocol/RevaHeartbeat.proto)
- [reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py](reverse-engineering-assistant/reverse_engineering_assistant/chat_client.py)

</details>



## Purpose and Scope

This document explains how the `reva-chat` client discovers and connects to running Ghidra extensions. It covers the automatic extension discovery process, heartbeat mechanism, and connection establishment protocols that allow users to interact with the Reverse Engineering Assistant without manually specifying connection details.

## Overview

The extension discovery system enables `reva-chat` to find running Ghidra instances with the ReVa plugin loaded. This allows users to start the chat client without needing to know the specific host and port of the Ghidra extension server.

```mermaid
flowchart TD
    subgraph "Client Side"
        ChatClient["reva-chat client"]
    end
    
    subgraph "Communication"
        ConnFiles[".reva connection files"]
        HeartbeatProto["HeartbeatRequest/Response"]
    end
    
    subgraph "Ghidra Instances"
        GhidraExt1["Ghidra ReVa Extension #1"]
        GhidraExt2["Ghidra ReVa Extension #2"]
    end
    
    ChatClient -->|"1. Reads from"| ConnFiles
    GhidraExt1 -->|"Creates on startup"| ConnFiles
    GhidraExt2 -->|"Creates on startup"| ConnFiles
    ChatClient -->|"2. Sends heartbeat to verify"| HeartbeatProto
    HeartbeatProto -->|"3. Responds if alive"| GhidraExt1
    HeartbeatProto -->|"3. Responds if alive"| GhidraExt2
    ChatClient -->|"4. Connects to selected extension"| GhidraExt1
```

*Diagram: Extension Discovery Process Overview*

Sources: [reverse_engineering_assistant/chat_client.py:75-128](). [protocol/RevaHeartbeat.proto:1-23](). [ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java:1-29]().

## Connection Files

The extension discovery process begins by locating connection files in a designated directory.

```mermaid
classDiagram
    class "RevaConnectionFile" {
        Location: ~/.reva/
        Format: reva-connection-*.connection
        Contents: "hostname:port"
    }
    
    class "RevaHeartbeatResponse" {
        string extension_hostname
        int32 extension_port
        string inference_hostname
        int32 inference_port
        string project_name
    }
    
    "RevaConnectionFile" --> "RevaHeartbeatResponse" : Used to obtain via gRPC
```

*Diagram: Connection File Structure*

Sources: [reverse_engineering_assistant/chat_client.py:75-90](). [protocol/RevaHeartbeat.proto:12-23]().

### Connection File Location and Format

When a Ghidra instance with the ReVa plugin starts, it creates a connection file in the `~/.reva` directory with the naming pattern `reva-connection-*.connection`. Each file contains a simple string in the format `hostname:port` that points to a running Ghidra extension.

The client finds these files using this function:

```python
def find_connectable_extensions() -> List[Tuple[Path, str, str]]:
    reva_temp_directory = os.path.join(Path.home(), '.reva')
    reva_temp = Path(reva_temp_directory)
    connection_details: List[Tuple[Path, str, str]] = []
    if reva_temp.exists():
        for file in reva_temp.glob("reva-connection-*.connection"):
            connection_string = file.read_text()
            content = connection_string.split(":")
            if len(content) == 2:
                connection_details.append((file, content[0], content[1]))
            else:
                # If the connection string is the wrong format, we will remove it
                logger.warning(f"Invalid connection string: {connection_string}. Cleaning.")
                file.unlink()
    return connection_details
```

Sources: [reverse_engineering_assistant/chat_client.py:75-90]().

## Heartbeat Protocol

After finding potential connections, the client verifies them using a heartbeat protocol. This ensures that only active, responsive Ghidra extensions are presented to the user.

```mermaid
sequenceDiagram
    participant "reva-chat" as chat
    participant "RevaHeartbeatStub" as stub
    participant "RevaHeartbeatImplBase" as impl
    participant "RevaPlugin" as plugin
    
    chat->>chat: find_connectable_extensions()
    loop For each connection file
        chat->>stub: heartbeat(RevaHeartbeatRequest)
        stub->>impl: Process request
        impl->>plugin: Get extension details
        plugin-->>impl: Return connection info
        impl-->>stub: Build RevaHeartbeatResponse
        stub-->>chat: Return connection info
        alt Connection successful
            chat->>chat: Add to active extensions
        else Connection failed
            chat->>chat: Remove connection file
        end
    end
```

*Diagram: Heartbeat Verification Process*

Sources: [reverse_engineering_assistant/chat_client.py:92-128](). [ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java:9-29]().

### Heartbeat Implementation

The client uses `check_connectivity()` to verify if an extension is active:

```python
async def check_connectivity(file: Path, host: str, port: str) -> Optional[RevaHeartbeatResponse]:
    # First try a heartbeat to see if the connection is still alive
    retries = 10
    for _ in range(retries + 1):
        try:
            channel = grpc.insecure_channel(f"{host}:{port}")
            stub = RevaHeartbeatStub(channel)
            response = stub.heartbeat(RevaHeartbeatRequest())
            return response
        except grpc.RpcError as e:
            if retries > 0:
                retries -= 1
                await asyncio.sleep(1)
            else:
                # If we can't connect, clean it up
                file.unlink()
    return None
```

The server-side implementation responds with essential connection information:

```java
@Override
public void heartbeat(RevaHeartbeatRequest request, StreamObserver<RevaHeartbeatResponse> responseObserver) {
    RevaHeartbeatResponse.Builder response = RevaHeartbeatResponse.newBuilder();

    response.setExtensionHostname(plugin.getExtensionHostname());
    response.setExtensionPort(plugin.getExtensionPort());
    response.setInferenceHostname(plugin.getInferenceHostname());
    response.setInferencePort(plugin.getInferencePort());
    response.setProjectName(plugin.getTool().getProject().getName());

    responseObserver.onNext(response.build());
    responseObserver.onCompleted();
}
```

Sources: [reverse_engineering_assistant/chat_client.py:92-112](). [ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java:16-29]().

## Extension Selection Process

When multiple active extensions are found, the client presents a selection interface to the user.

```mermaid
flowchart TD
    Start["Start reva-chat"] --> CheckPort["Check if --port is specified"]
    CheckPort -->|"Yes"| DirectConnect["Connect directly to specified port"]
    CheckPort -->|"No"| FindConn["Find connectable extensions"]
    FindConn --> CheckNum["Check number of extensions found"]
    
    CheckNum -->|"None"| WaitForExt["Wait for extension to start (30 sec)"]
    WaitForExt -->|"Still none"| Error["Error: No extensions found"]
    WaitForExt -->|"Found >= 1"| CheckNum
    
    CheckNum -->|"Found 1"| SingleConn["Use the single connection"]
    CheckNum -->|"Found multiple"| CheckProgArg["Check if --program is specified"]
    
    CheckProgArg -->|"Yes"| FindMatch["Find matching program extension"]
    CheckProgArg -->|"No"| ShowSelector["Show radiolist_dialog for user selection"]
    
    FindMatch --> EstablishConn["Establish connection to extension"]
    SingleConn --> EstablishConn
    ShowSelector --> EstablishConn
```

*Diagram: Extension Selection Process*

Sources: [reverse_engineering_assistant/chat_client.py:162-213]().

### Selection Interface Implementation

The client logic for selecting from multiple extensions:

```python
# In main() function
if len(connectable_extensions) == 0:
    logger.error("No connectable extensions found. Is Ghidra running? Is the extension enabled?")
    parser.error("No connectable extensions found. Is Ghidra running? Is the extension enabled?")
elif len(connectable_extensions) == 1:
    # If there's only one thing running, we won't ask the user
    response = connectable_extensions[0]
    args.host = response.inference_hostname
    args.port = response.inference_port
    args.project = response.project_name
elif args.program:
    # If there's a program specified, try to find the right connection
    for response in connectable_extensions:
        if response.project_name == args.project:
            args.host = response.inference_hostname
            args.port = response.inference_port
            args.project = response.project_name
            break
else:
    # Use prompt-toolkit to ask the user
    console.print("Multiple connectable extensions found. Please select one:")
    result = prompt_toolkit.shortcuts.radiolist_dialog(
        title="Multiple connectable extensions found. Please select one:",
        values=[(response, response.project_name) for response in connectable_extensions],
    ).run()
    args.host = result.inference_hostname
    args.port = result.inference_port
    args.project = result.project_name
```

Sources: [reverse_engineering_assistant/chat_client.py:182-213]().

## Connection Establishment

After selecting an extension, the client establishes a connection to its inference server for further communication.

```mermaid
sequenceDiagram
    participant Client as "reva-chat client"
    participant Server as "reva-server"
    participant Plugin as "RevaPlugin"
    
    Client->>Client: Select extension
    Client->>Server: Create gRPC channel (host:port)
    Client->>Server: Create RevaChatServiceStub
    Client->>Client: Create chat_id (UUID)
    Client->>Client: Start chat thread
    
    loop For each user message
        Client->>Server: Send RevaChatMessage
        Server->>Plugin: Execute tools as needed
        Server-->>Client: Stream responses
    end
```

*Diagram: Connection and Communication Flow*

Sources: [reverse_engineering_assistant/chat_client.py:224-288]().

## Integration with RevaPlugin

The Ghidra extension side manages the connection information and responds to client requests through the `RevaPlugin` class. It handles both heartbeat requests and handshake requests.

```mermaid
classDiagram
    class "RevaPlugin" {
        +String getExtensionHostname()
        +int getExtensionPort()
        +String getInferenceHostname()
        +int getInferencePort()
        +registerInference(hostname, port)
    }
    
    class "RevaHeartbeat" {
        +heartbeat(request, responseObserver)
    }
    
    class "RevaHandshake" {
        +handshake(request, responseObserver)
    }
    
    "RevaHeartbeat" --> "RevaPlugin" : Uses
    "RevaHandshake" --> "RevaPlugin" : Uses
```

*Diagram: RevaPlugin Integration*

Sources: [ghidra-assistant/src/main/java/reva/Handlers/RevaHeartbeat.java:1-29](). [ghidra-assistant/src/main/java/reva/Handlers/RevaHandshake.java:1-31]().

## Error Handling and Retry Mechanisms

The extension discovery process includes robust error handling and retry mechanisms to ensure reliability.

| Situation | Handling Mechanism |
|-----------|-------------------|
| No connection files found | Wait up to 30 seconds for files to appear |
| Connection file with invalid format | Remove the file and log warning |
| Failed heartbeat connection | Retry up to 10 times with 1-second delays |
| All heartbeats fail | Display error message about Ghidra not running |
| Multiple extensions found | Show UI for manual selection |

Sources: [reverse_engineering_assistant/chat_client.py:92-112](). [reverse_engineering_assistant/chat_client.py:174-181]().

## Summary

The Extension Discovery system provides a seamless way for the `reva-chat` client to find and connect to Ghidra instances running the ReVa plugin. By using connection files and the heartbeat protocol, it eliminates the need for users to manually specify connection details while ensuring that only active, valid connections are presented.

This system makes the initial setup experience smoother and allows for dynamic connection to different Ghidra instances as needed.

---

# Page: Project System

# Project System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverse-engineering-assistant/reverse_engineering_assistant/documents.py](reverse-engineering-assistant/reverse_engineering_assistant/documents.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/tool.py](reverse-engineering-assistant/reverse_engineering_assistant/tool.py)

</details>



The Project System is a core component of the Reverse Engineering Assistant (ReVa) that provides persistence and organization for reverse engineering artifacts. It implements a document-based architecture for storing and retrieving analysis data across different reverse engineering sessions.

## Purpose and Scope

The Project System handles:
- Management of reverse engineering projects
- Storage and retrieval of documents representing reverse engineering artifacts
- Persistence of project data across sessions
- Consistent representation of various reverse engineering artifacts
- Serialization and deserialization of document data

For information about how the Project System integrates with specific tools, see [Ghidra Integration](#4).

Sources: [reverse_engineering_assistant/documents.py:3-19]()

## Architecture Overview

The Project System diagram below shows the main components and their relationships:

```mermaid
graph TD
    User["User"] --> |"creates/opens"| AP["AssistantProject"]
    AP --> |"contains"| AD["AssistantDocument[]"]
    AD --> |"types"| DT["Document Types"]
    DT --> DFD["DecompiledFunctionDocument"]
    DT --> CRD["CrossReferenceDocument"]
    DT --> SD["StringDocument"]
    AP --> |"stored in"| FS["File System"]
    FS --> PD[".cache/reverse-engineering-assistant/projects/[name]"]
    PD --> DocsDir["documents/"]
    PD --> IdxDir["index/"]
    DocsDir --> |"contains"| JF["JSON Files"]
    TI["ToolIntegration"] --> |"uses"| AP
```

Sources: [reverse_engineering_assistant/tool.py:10-14](), [reverse_engineering_assistant/tool.py:16-49]()

## Key Components

### AssistantProject

The `AssistantProject` class is the primary interface for project management:

```mermaid
classDiagram
    class AssistantProject {
        +String project
        +Path project_path
        +Path documents_path
        +get_projects() List[String]
        +reset_documents() void
        +add_document(name, document) Path
        +get_documents() List[AssistantDocument]
        +get_index_directory() Path
    }
```

Projects are stored on disk at `~/.cache/reverse-engineering-assistant/projects/<project_name>/`. Each project contains a `documents/` directory for storing document JSON files and an `index/` directory for search functionality.

Sources: [reverse_engineering_assistant/tool.py:16-94]()

### AssistantDocument

The document system is built around the `AssistantDocument` base class, which provides common functionality for all document types:

```mermaid
classDiagram
    class AssistantDocument {
        +String name
        +String content
        +Dict metadata
        +String document_type
        +to_json() String
        +from_json(json_str) AssistantDocument
        +type() Type[AssistantDocument]
    }
    
    AssistantDocument <|-- DecompiledFunctionDocument
    AssistantDocument <|-- CrossReferenceDocument
    AssistantDocument <|-- StringDocument
```

Sources: [reverse_engineering_assistant/documents.py:36-79]()

### Document Types

The system defines specialized document types for different reverse engineering artifacts:

#### DecompiledFunctionDocument

Represents a decompiled function in a binary:

```mermaid
classDiagram
    class DecompiledFunctionDocument {
        +String document_type = "decompiled_function"
        +String function_start_address
        +String function_end_address
        +String function_signature
        +List inbound_calls
        +List outbound_calls
        +bool is_external
        +bool is_thunk
    }
```

Sources: [reverse_engineering_assistant/documents.py:82-169]()

#### CrossReferenceDocument

Represents cross-references to and from a specific address:

```mermaid
classDiagram
    class CrossReferenceDocument {
        +String document_type = "cross_reference"
        +String subject_address
        +List references_to
        +List references_from
        +String symbol
    }
```

Sources: [reverse_engineering_assistant/documents.py:172-230]()

#### StringDocument

Represents a string found in the binary:

```mermaid
classDiagram
    class StringDocument {
        +String document_type = "string"
        +String address
    }
```

Sources: [reverse_engineering_assistant/documents.py:232-249]()

### ToolIntegration

The `ToolIntegration` class serves as a base for tool-specific integrations with the Project System:

```mermaid
classDiagram
    class ToolIntegration {
        +AssistantProject project
        +get_documents() List[AssistantDocument]
        +save_documents() void
    }
```

Tools that integrate with ReVa implement the `get_documents()` method to provide documents specific to that tool.

Sources: [reverse_engineering_assistant/tool.py:97-127]()

## Document Factory Pattern

The Project System implements a factory pattern for document creation and registration:

```mermaid
graph LR
    DT["document_type\ndecorator"] --> |"registers"| DTM["document_type_map"]
    JSON["JSON document"] --> |"deserialize"| AD["AssistantDocument.from_json()"]
    AD --> |"lookup in"| DTM
    DTM --> |"create specific\ndocument type"| SD["Specific Document\nInstance"]
```

Each document type is registered in the `document_type_map` using the `@document_type` decorator, enabling automatic deserialization to the correct document type.

Sources: [reverse_engineering_assistant/documents.py:30-34](), [reverse_engineering_assistant/documents.py:66-79]()

## File Storage and Serialization

Documents are serialized to JSON for storage and retrieved using the following process:

```mermaid
sequenceDiagram
    participant Proj as "AssistantProject"
    participant Doc as "AssistantDocument"
    participant FS as "File System"
    
    Note over Proj, FS: Document Storage
    Proj->>Doc: add_document("name", document)
    Doc->>Doc: to_json()
    Proj->>FS: write JSON to documents/name.json
    
    Note over Proj, FS: Document Retrieval
    Proj->>FS: read all JSON files from documents/
    FS->>Proj: JSON data
    Proj->>Doc: AssistantDocument.from_json()
    Doc->>Proj: Document instances
```

Sources: [reverse_engineering_assistant/documents.py:54-79](), [reverse_engineering_assistant/tool.py:59-84]()

## Project Operations

The Project System supports the following operations:

| Operation | Method | Description |
|-----------|--------|-------------|
| List projects | `AssistantProject.get_projects()` | Returns list of all project names |
| Create project | `AssistantProject(project_name)` | Creates a new project or opens existing one |
| Add document | `project.add_document(name, document)` | Adds a document to the project |
| Get documents | `project.get_documents()` | Retrieves all documents in a project |
| Reset documents | `project.reset_documents()` | Removes all documents from a project |

Sources: [reverse_engineering_assistant/tool.py:28-84]()

## Tool Integration Workflow

When a tool integrates with the Project System, it typically follows this workflow:

```mermaid
graph TD
    A["Create ToolIntegration\nsubclass"] --> B["Implement get_documents()\nmethod"]
    B --> C["Create AssistantProject"]
    C --> D["Create documents\nfor RE artifacts"]
    D --> E["Call save_documents()"]
    E --> F["Documents serialized\nto project directory"]
```

This allows reverse engineering tools like Ghidra to store their analysis results in a standardized format that can be processed by the Reverse Engineering Assistant.

Sources: [reverse_engineering_assistant/tool.py:97-127]()

## Storage Location

The Project System stores all data in the user's home directory:

```
~/.cache/reverse-engineering-assistant/
└── projects/
    └── [project_name]/
        ├── documents/
        │   ├── 0.json
        │   ├── 1.json
        │   └── ...
        └── index/
```

Each document is stored as a separate JSON file in the project's `documents/` directory. Rather than using document names as filenames (which could contain invalid characters), documents are assigned numeric filenames.

Sources: [reverse_engineering_assistant/tool.py:10-14](), [reverse_engineering_assistant/tool.py:59-72](), [reverse_engineering_assistant/tool.py:123-127]()

---

# Page: Document Types

# Document Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverse-engineering-assistant/reverse_engineering_assistant/documents.py](reverse-engineering-assistant/reverse_engineering_assistant/documents.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/tool.py](reverse-engineering-assistant/reverse_engineering_assistant/tool.py)

</details>



## Purpose and Overview

This document describes the document types used within the Reverse Engineering Assistant (ReVa), which serve as structured data containers for storing and transferring reverse engineering artifacts between various components of the system. Documents are a core part of ReVa's architecture, serving as a bridge between the tool integration (e.g., Ghidra extension) and the LLM-powered assistant.

For information about how these documents are managed within projects, see [Project System](#7).

Sources: [reverse_engineering_assistant/documents.py:3-19]()

## Document System Architecture

```mermaid
classDiagram
    class AssistantDocument {
        +string name
        +string content
        +Dict metadata
        +string document_type
        +to_json()
        +from_json(json_str)
    }
    
    class DecompiledFunctionDocument {
        +string document_type = "decompiled_function"
        +function_start_address()
        +function_end_address()
        +function_signature()
        +inbound_calls()
        +outbound_calls()
        +is_external()
        +is_thunk()
    }
    
    class CrossReferenceDocument {
        +string document_type = "cross_reference"
        +subject_address()
        +references_to()
        +references_from()
        +symbol()
    }
    
    class StringDocument {
        +string document_type = "string"
    }
    
    AssistantDocument <|-- DecompiledFunctionDocument
    AssistantDocument <|-- CrossReferenceDocument
    AssistantDocument <|-- StringDocument
```

Sources: [reverse_engineering_assistant/documents.py:30-249]()

## Document System Flow

```mermaid
graph TD
    subgraph "Ghidra or Other RE Tool"
        TI["ToolIntegration"]
        TI -->|"extracts data"| DI["Document Instances"]
    end
    
    subgraph "File System"
        DI -->|"serialized as JSON"| JS["JSON Files"]
        JS -->|"saved in project directory"| PD["Project Documents"]
    end
    
    subgraph "ReVa Core"
        PD -->|"loaded via AssistantProject"| AP["AssistantProject.get_documents()"]
        AP -->|"deserializes"| DL["Document List"]
        DL -->|"provided to"| REA["ReverseEngineeringAssistant"]
        REA -->|"uses to generate context"| LLM["LLM Model"]
    end
```

Sources: [reverse_engineering_assistant/tool.py:16-94](), [reverse_engineering_assistant/documents.py:36-79]()

## Base Document Type

All document types in ReVa inherit from the `AssistantDocument` base class, which provides a common interface for document management, serialization, and type registration.

### AssistantDocument Class

The `AssistantDocument` class is the foundation of the document system with the following key properties:

- `name`: Document identifier
- `content`: Main content of the document
- `metadata`: Additional structured information about the document
- `document_type`: String identifier for document type lookup

Each document is serialized to and from JSON format, which allows for persistence and transfer between components.

```
{
  "name": "document_name",
  "content": "document_content",
  "metadata": {
    "document_type": "document_type_identifier",
    "key1": "value1",
    "key2": "value2"
    // Additional metadata fields...
  }
}
```

Sources: [reverse_engineering_assistant/documents.py:36-79]()

## Document Type Registry

ReVa uses a registration system to map document type strings to their respective classes. This allows for the correct instantiation of document subclasses during deserialization.

```mermaid
graph LR
    subgraph "Registration"
        decorator["@document_type decorator"]
        DT["document_type_map: Dict[str, Type]"]
        decorator -->|"registers class"| DT
    end
    
    subgraph "Deserialization"
        JSON["JSON string"]
        AD["AssistantDocument.from_json()"]
        ST["Specialized Type"]
        
        JSON -->|"parsed by"| AD
        AD -->|"looks up type in"| DT
        DT -->|"provides class"| ST
        ST -->|"instantiates"| Result["Specialized Document Instance"]
    end
```

Sources: [reverse_engineering_assistant/documents.py:30-34](), [reverse_engineering_assistant/documents.py:66-79]()

## Specialized Document Types

ReVa includes several specialized document types for specific reverse engineering artifacts:

### DecompiledFunctionDocument

Represents a decompiled function with its source code and related metadata.

Key properties:
- `function_start_address`: Entry point address
- `function_end_address`: End address
- `function_signature`: Function prototype
- `inbound_calls`: List of addresses calling this function
- `outbound_calls`: List of addresses called by this function
- `is_external`: Flag indicating if function is external
- `is_thunk`: Flag indicating if function is a thunk
- `is_generated_name`: Flag indicating if function name is auto-generated

The content field contains the actual decompiled source code.

Sources: [reverse_engineering_assistant/documents.py:81-169]()

### CrossReferenceDocument

Captures cross-reference information for a specific address or symbol.

Key properties:
- `subject_address`: The address being referenced
- `references_to`: List of addresses that reference this address
- `references_from`: List of addresses referenced by this address
- `symbol`: Symbol name associated with the address

Sources: [reverse_engineering_assistant/documents.py:171-230]()

### StringDocument

Represents a string literal found in the binary.

Key properties:
- `address`: Memory address where the string is located
- The content field contains the actual string value

Sources: [reverse_engineering_assistant/documents.py:231-249]()

## Document Lifecycle

Documents in ReVa follow a specific lifecycle:

1. **Creation**: Documents are created by tool integrations (e.g., Ghidra plugin) by extracting data from the reverse engineering tool
2. **Serialization**: Documents are serialized to JSON format
3. **Storage**: Documents are stored in the project directory
4. **Retrieval**: Documents are loaded by the assistant when needed
5. **Deserialization**: JSON is converted back to document objects
6. **Utilization**: The assistant uses document data to generate context for the LLM

```mermaid
sequenceDiagram
    participant TI as "ToolIntegration"
    participant AP as "AssistantProject"
    participant FS as "File System"
    participant REA as "ReverseEngineeringAssistant"
    
    TI->>TI: get_documents()
    TI->>AP: save_documents()
    AP->>AP: reset_documents()
    loop For each document
        AP->>FS: add_document(name, document)
    end
    
    REA->>AP: get_documents()
    AP->>FS: Read JSON files
    FS-->>AP: JSON document content
    AP->>AP: AssistantDocument.from_json()
    AP-->>REA: List of document objects
```

Sources: [reverse_engineering_assistant/tool.py:95-128](), [reverse_engineering_assistant/tool.py:58-84]()

## Project Integration

Documents are organized within projects using the `AssistantProject` class, which provides:

- A consistent location for document storage
- Methods for adding and retrieving documents
- Project-based isolation of document sets

The project directory structure follows this pattern:
```
~/.cache/reverse-engineering-assistant/projects/
  └── project_name/
      ├── documents/
      │   ├── 0.json
      │   ├── 1.json
      │   └── ...
      └── index/
```

Sources: [reverse_engineering_assistant/tool.py:16-94]()

## Implementation Details

The document system was designed with minimal third-party dependencies to ensure compatibility with various reverse engineering tools like Ghidra and BinaryNinja, which may have limited access to external libraries.

Documents are serialized and deserialized using Python's built-in `json` module, making the system lightweight and portable across different environments.

Address values are normalized to hexadecimal strings, regardless of whether they are initially provided as integers or strings, ensuring consistent representation across the system.

Sources: [reverse_engineering_assistant/documents.py:3-19](), [reverse_engineering_assistant/documents.py:150-154](), [reverse_engineering_assistant/documents.py:213-214]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-ghidra.yml](.github/workflows/publish-ghidra.yml)
- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [DEVELOPER.md](DEVELOPER.md)
- [ghidra-assistant/gext-build](ghidra-assistant/gext-build)
- [requirements.txt](requirements.txt)

</details>



This document provides essential information for developers who want to contribute to or extend the Reverse Engineering Assistant (ReVa) project. It covers setting up a development environment, building the various components, adding new features, and understanding the release process. For architecture details, see [Architecture](#2).

## Development Environment

### Prerequisites

To develop for ReVa, you'll need:

- Python 3.x for `reva-server` and `reva-chat`
- JDK and Gradle 7.x for the Ghidra extension (Gradle 7 specifically for Ghidra compatibility)
- Ghidra installed with the `GHIDRA_INSTALL_DIR` environment variable set
- gRPC tools for protocol compilation

```mermaid
graph TD
    subgraph "Development Environment"
        P["Python 3.x"] --> RS["reva-server"]
        P --> RC["reva-chat"]
        J["JDK"] --> GE["Ghidra Extension"]
        G["Gradle 7.x"] --> GE
        GP["gRPC Tools"] --> PD["Protocol Definitions"]
        GI["Ghidra Install"] --> GE
    end
```

Sources: [DEVELOPER.md:34-38](), [requirements.txt]()

### System Architecture Overview

ReVa consists of three main components that communicate via gRPC:

```mermaid
graph LR
    subgraph "Components"
        GE["Ghidra Extension"] <--> |"gRPC"| RS["reva-server"]
        RS <--> |"gRPC"| RC["reva-chat"]
    end
    
    subgraph "Relationships"
        GE -- "1:1" --> RS
        RC -- "Many:1" --> RS
    end
```

Sources: [DEVELOPER.md:7-30]()

## Building ReVa Components

### Protocol Definitions

Before building any component, you need to compile the protocol buffer definitions:

```bash
# From repository root
make protocol
```

Sources: [.github/workflows/publish-to-pypi.yml:23-25]()

### Building Python Components

The Python components (`reva-server` and `reva-chat`) are built using standard Python packaging tools:

```bash
# From the reverse-engineering-assistant directory
python -m build
```

This creates distribution packages in the `dist/` directory.

Sources: [.github/workflows/publish-to-pypi.yml:26-27]()

### Building the Ghidra Extension

The Ghidra extension requires specific build tools:

```bash
# From the ghidra-assistant directory
gradle buildExtension
```

For UNIX systems, there's a helper script that builds and installs the extension:

```bash
# From the ghidra-assistant directory
./gext-build
```

This script removes older versions, builds the extension, and installs it to your Ghidra user directory.

Sources: [DEVELOPER.md:32-46](), [ghidra-assistant/gext-build]()

## Adding New Tools to ReVa

ReVa uses a tool-based architecture that makes it extensible. There are two main types of tools:

1. **reva-server → Extension Tools**: Allow ReVa to interact with Ghidra and the binary
2. **Extension → reva-server Tools**: Allow Ghidra to make queries to the LLM

```mermaid
graph TD
    subgraph "Tool System"
        subgraph "Extension → reva-server Tools"
            ETR1["Explain Code"]
            ETR2["Suggest Name"]
            ETR3["Set Comment"]
        end
        
        subgraph "reva-server → Extension Tools"
            RTE1["GetDecompilation"]
            RTE2["GetSymbols"]
            RTE3["SetSymbolName"]
            RTE4["GetCursor"]
        end
        
        ETR1 --> LLM["LLM Interface"]
        ETR2 --> LLM
        ETR3 --> LLM
        
        LLM --> RTE1
        LLM --> RTE2
        LLM --> RTE3
        LLM --> RTE4
    end
```

Sources: [DEVELOPER.md:47-76]()

### Adding a New Tool

To add a new tool to ReVa:

1. Add a protocol entry to the `protocol/` directory
2. Implement the server-side in the appropriate location:
   - For reva-server → Extension tools: Add to `ghidra-assistant/src/main/java/reva/Handlers/`
   - For Extension → reva-server tools: Add to `reverse-engineering-assistant/reverse_engineering_assistant/api_server_tools/`
3. Add a client stub to call the server
4. Register the tool with the appropriate service

Sources: [DEVELOPER.md:78-90]()

## Release Process

ReVa uses GitHub Actions for automated builds and releases.

### Python Package Release Workflow

```mermaid
flowchart TD
    Push["Push to Repository"] --> CheckTag{"Is Tagged?"}
    CheckTag -- "No" --> BuildOnly["Build Only"]
    CheckTag -- "Yes" --> Build["Build Package"]
    Build --> CompileProto["Compile Protobuf"]
    CompileProto --> CreatePyPI["Create PyPI Package"]
    CreatePyPI --> PublishPyPI["Publish to PyPI"]
    PublishPyPI --> SignPackage["Sign Package with Sigstore"]
    SignPackage --> CreateRelease["Create GitHub Release"]
```

The workflow:
1. Builds the Python distribution on every push
2. Publishes to PyPI only when a tag is pushed
3. Signs the package with Sigstore
4. Creates a GitHub release with the distribution

Sources: [.github/workflows/publish-to-pypi.yml]()

### Ghidra Extension Release Workflow

```mermaid
flowchart TD
    Push["Push to Repository"] --> MatrixBuild["Matrix Build"]
    MatrixBuild --> BuildOS1["Build on Ubuntu"]
    MatrixBuild --> BuildOS2["Build on Windows"]
    MatrixBuild --> BuildOS3["Build on macOS"]
    
    BuildOS1 --> BuildGV1["Build for Ghidra 11.1"]
    BuildOS1 --> BuildGV2["Build for Ghidra 11.1.1"]
    BuildOS1 --> BuildGV3["Build for Ghidra 11.1.2"]
    
    BuildOS2 --> BuildGV4["Build for Ghidra 11.1"]
    BuildOS2 --> BuildGV5["Build for Ghidra 11.1.1"]
    BuildOS2 --> BuildGV6["Build for Ghidra 11.1.2"]
    
    BuildOS3 --> BuildGV7["Build for Ghidra 11.1"]
    BuildOS3 --> BuildGV8["Build for Ghidra 11.1.1"]
    BuildOS3 --> BuildGV9["Build for Ghidra 11.1.2"]
    
    BuildGV1 --> Upload["Upload Artifacts"]
    BuildGV2 --> Upload
    BuildGV3 --> Upload
    BuildGV4 --> Upload
    BuildGV5 --> Upload
    BuildGV6 --> Upload
    BuildGV7 --> Upload
    BuildGV8 --> Upload
    BuildGV9 --> Upload
    
    Upload --> SignRelease["Sign and Release"]
```

The workflow:
1. Builds the extension on multiple platforms (Ubuntu, Windows, macOS)
2. Builds for multiple Ghidra versions (11.1, 11.1.1, 11.1.2)
3. Uploads the distributions as artifacts
4. Signs and releases the distributions

Sources: [.github/workflows/publish-ghidra.yml]()

## Error Handling and Debugging

When developing for ReVa, you'll need to understand the error handling mechanisms across different components. For more details on error handling, see [Error Handling](#8.2).

Key debugging techniques:
- Use logging statements in Python components
- Set appropriate log levels during development
- Test gRPC services individually
- Check Ghidra's logs for extension-related issues

## Contribution Guidelines

When contributing to ReVa:
1. Follow the existing code style
2. Add appropriate tests for new functionality
3. Document your changes
4. Update relevant documentation
5. Make focused pull requests

## Development Tools Summary

| Component | Language | Build Tool | Output Location |
|-----------|----------|------------|----------------|
| Protocol Definitions | Protobuf | `make protocol` | Generated code in respective dirs |
| reva-server | Python | `python -m build` | dist/*.whl, dist/*.tar.gz |
| reva-chat | Python | `python -m build` | dist/*.whl, dist/*.tar.gz |
| Ghidra Extension | Java | `gradle buildExtension` | dist/*.zip |

Sources: [.github/workflows/publish-to-pypi.yml](), [.github/workflows/publish-ghidra.yml](), [ghidra-assistant/gext-build]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-ghidra.yml](.github/workflows/publish-ghidra.yml)
- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [Makefile](Makefile)
- [ghidra-assistant/.gitignore](ghidra-assistant/.gitignore)
- [ghidra-assistant/build.gradle](ghidra-assistant/build.gradle)
- [reverse-engineering-assistant/pyproject.toml](reverse-engineering-assistant/pyproject.toml)
- [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py](reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py)

</details>



## Purpose and Scope
This document describes the build system used for the Reverse Engineering Assistant (ReVa), covering how to build and package both the Python components (reva-server, reva-chat) and the Ghidra extension (RevaPlugin). The build system coordinates the generation of protocol code, compilation of the Ghidra extension, and packaging of the Python components.

For information about error handling during runtime, see [Error Handling](#8.2).

## Build System Architecture

### Build Components and Relationships

```mermaid
graph TD
    subgraph "Source Code"
        Protocol["Protocol Definitions (.proto)"]
        PythonSrc["Python Source (reverse_engineering_assistant)"]
        GhidraSrc["Ghidra Extension (Java)"]
    end
    
    subgraph "Build Tools"
        Make["Makefile"]
        PyBuild["setuptools"]
        Gradle["build.gradle"]
        Protoc["protoc"]
    end
    
    subgraph "Build Products"
        PyPkg["Python Package (wheel, tarball)"]
        GhidraExt["Ghidra Extension (.zip)"]
        PyProto["Python Protocol Code"]
        JavaProto["Java Protocol Code"]
    end
    
    Protocol --> Protoc
    Protoc --> PyProto
    Protoc --> JavaProto
    
    PythonSrc --> PyBuild
    PyProto --> PyBuild
    PyBuild --> PyPkg
    
    GhidraSrc --> Gradle
    JavaProto --> Gradle
    Gradle --> GhidraExt
    
    Make --> Protoc
    Make --> PyBuild
    Make --> Gradle
```

Sources: [Makefile:1-52](), [pyproject.toml:1-40](), [ghidra-assistant/build.gradle:1-112]()

## Core Build Files

The build system is defined in the following key files:

| File | Purpose |
|------|---------|
| `Makefile` | Central build coordination for all components |
| `pyproject.toml` | Python package configuration and dependencies |
| `ghidra-assistant/build.gradle` | Gradle build configuration for Ghidra extension |
| `.github/workflows/*.yml` | CI/CD workflows for automated building and publishing |

Sources: [Makefile:1-52](), [pyproject.toml:1-40](), [ghidra-assistant/build.gradle:1-112]()

## Build Process

### Build Process Workflow

```mermaid
graph TD
    Start(["Start Build"])
    Clean["clean: Remove previous build artifacts"]
    CreateProto["create_protocol: Create directory structure"]
    GenProto["protocol: Generate Protocol Code"]
    BuildPy["python: Build Python Package"]
    BuildGhidra["ghidra: Build Ghidra Extension"]
    End(["Build Complete"])
    
    Start --> Clean
    Clean --> CreateProto
    CreateProto --> GenProto
    GenProto --> BuildPy
    GenProto --> BuildGhidra
    BuildPy --> End
    BuildGhidra --> End
```

Sources: [Makefile:9-32]()

### Prerequisites

Before building ReVa, you need:

1. Python 3.8+
2. Java 17+ (for Ghidra extension)
3. Gradle
4. Protocol Buffer compiler (protoc)
5. Ghidra installation (for building the extension)

Sources: [ghidra-assistant/build.gradle:37-52](), [.github/workflows/publish-ghidra.yml:23-27]()

### Build Commands

#### Building Everything

```bash
make all
```

This builds all components in the correct order:
1. Protocol definitions
2. Python package
3. Ghidra extension

Sources: [Makefile:11-11]()

#### Building Protocol Definitions Only

```bash
make protocol
```

This generates Python and Java protocol code from `.proto` files, which is required before building either the Python package or Ghidra extension.

Sources: [Makefile:35-51]()

#### Building Python Package Only

```bash
make python
```

Builds the Python package using setuptools, creating wheel and source distribution files in `reverse-engineering-assistant/dist/`.

Sources: [Makefile:30-32](), [pyproject.toml:1-4]()

#### Building Ghidra Extension Only

```bash
make ghidra
```

Builds the Ghidra extension using Gradle. Requires `GHIDRA_INSTALL_DIR` environment variable.

Sources: [Makefile:27-28](), [ghidra-assistant/build.gradle:37-52]()

#### Cleaning Build Artifacts

```bash
make clean
```

Removes all generated files and build artifacts.

Sources: [Makefile:13-25]()

## Python Package Configuration

The Python package configuration in `pyproject.toml` defines:

```mermaid
graph TD
    PyProject["pyproject.toml"]
    Metadata["Package Metadata (name, version, etc.)"]
    Dependencies["Dependencies"]
    EntryPoints["Entry Points"]
    
    PyProject --> Metadata
    PyProject --> Dependencies
    PyProject --> EntryPoints
    
    EntryPoints --> Server["reva-server: assistant_api_server.main"]
    EntryPoints --> Chat["reva-chat: chat_client.main"]
    
    Dependencies --> LangChain["LangChain Libraries"]
    Dependencies --> GRPC["gRPC & Protobuf"]
    Dependencies --> UI["Rich & prompt_toolkit"]
```

Key points:
- Package name: `reverse-engineering-assistant`
- Version: Defined in the file (current: 2.9.4)
- Entry points:
  - `reva-server`: Launches the gRPC server
  - `reva-chat`: Launches the chat client interface

Sources: [pyproject.toml:5-39]()

## Ghidra Extension Configuration

The Ghidra extension is built using Gradle with the following configuration:

- Uses Google Protobuf Gradle plugin (v0.9.4)
- Requires `GHIDRA_INSTALL_DIR` environment variable
- Includes gRPC and Protobuf Java dependencies
- Configures protobuf compilation for Java code generation

Sources: [ghidra-assistant/build.gradle:32-102]()

## Automated Release Process

ReVa uses GitHub Actions for automated building and publishing:

### Release Workflow

```mermaid
graph TD
    Tag(["Push Tag to GitHub"])
    
    subgraph "Python Package Workflow"
        BuildPy["Build Python Package"]
        CompileProto["Compile Protocol Buffers"]
        PublishPyPI["Publish to PyPI (on tag)"]
        CreatePyRelease["Create GitHub Release"]
    end
    
    subgraph "Ghidra Extension Workflow"
        BuildMatrix["Build Matrix: OS × Ghidra versions"]
        BuildGhidra["Build Ghidra Extensions"]
        UploadArtifacts["Upload Build Artifacts"]
    end
    
    Tag --> BuildPy
    Tag --> BuildMatrix
    
    BuildPy --> CompileProto
    CompileProto --> PublishPyPI
    PublishPyPI --> CreatePyRelease
    
    BuildMatrix --> BuildGhidra
    BuildGhidra --> UploadArtifacts
```

Sources: [.github/workflows/publish-to-pypi.yml:1-92](), [.github/workflows/publish-ghidra.yml:1-55]()

### Python Package Releases

When a tag is pushed, the GitHub Actions workflow:
1. Builds the Python package
2. Publishes it to PyPI (only for tagged commits)
3. Creates a GitHub release with the package artifacts

Sources: [.github/workflows/publish-to-pypi.yml:34-55]()

### Ghidra Extension Releases

The Ghidra extension is built for multiple platforms and Ghidra versions:
- Platforms: Windows, Linux, macOS
- Ghidra versions: 11.1, 11.1.1, 11.1.2

Sources: [.github/workflows/publish-ghidra.yml:8-19]()

## Cross-Platform Support

The build system supports Windows, Linux, and macOS:

- Makefile includes platform detection and conditional logic
- Path handling adapts to platform differences
- Directory creation commands are platform-specific

```
ifeq ($(OS),Windows_NT)
	SHELL=cmd
endif
```

Sources: [Makefile:1-4](), [Makefile:14-24](), [Makefile:44-51]()

## Dependencies

### Python Package Dependencies

| Category | Dependencies |
|----------|--------------|
| LangChain | langchain, langchain-core, langchain-openai, langchain-community, langgraph |
| UI | prompt_toolkit, rich |
| Communication | grpcio, protobuf, flask |
| Text Processing | sentence_transformers |
| Configuration | PyYAML, pydantic |

Sources: [pyproject.toml:19-35]()

### Ghidra Extension Dependencies

| Category | Dependencies |
|----------|--------------|
| Protobuf | com.google.protobuf:protobuf-java (4.26.1), com.google.protobuf:protoc (4.26.1) |
| gRPC | io.grpc:grpc-netty-shaded (1.63.0), io.grpc:grpc-protobuf (1.63.0), io.grpc:grpc-stub (1.63.0) |
| Gradle Plugins | com.google.protobuf:protobuf-gradle-plugin (0.9.4) |

Sources: [ghidra-assistant/build.gradle:65-76]()

## Troubleshooting

### Common Build Issues

1. **Missing Ghidra installation**:
   - Error: `GHIDRA_INSTALL_DIR is not defined!`
   - Solution: Set the environment variable: `export GHIDRA_INSTALL_DIR=/path/to/ghidra`

2. **Protocol generation failures**:
   - Ensure `protoc` is installed correctly
   - Check Python dependencies with `pip install -r requirements.txt`

3. **Cross-platform path issues**:
   - Windows: Be aware of backslash vs. forward slash differences
   - Avoid spaces in paths

4. **Failed builds**:
   - Check crash dumps in `~/.cache/reverse-engineering-assistant/crash/`

Sources: [ghidra-assistant/build.gradle:37-52](), [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:31-39]()

## Development Build Tips

When developing ReVa, you can:

1. Build only what you need:
   - For Python changes: `make python`
   - For Ghidra extension changes: `make ghidra`
   - For protocol changes: `make protocol` then build the affected components

2. Clean before rebuilding to avoid stale artifacts:
   - `make clean` followed by `make all`

3. Set `GHIDRA_INSTALL_DIR` in your environment or pass it to make:
   - `make -PGHIDRA_INSTALL_DIR=/path/to/ghidra ghidra`

Sources: [Makefile:9-32](), [ghidra-assistant/build.gradle:37-52]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [reverse-engineering-assistant/pyproject.toml](reverse-engineering-assistant/pyproject.toml)
- [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py](reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/reva_exceptions.py](reverse-engineering-assistant/reverse_engineering_assistant/reva_exceptions.py)

</details>



This document details the error handling mechanisms implemented in the Reverse Engineering Assistant (ReVa). It covers the exception hierarchy, crash dump generation, and how errors are processed between the system and the language model.

## Overview

ReVa implements robust error handling to manage exceptions that may occur during operation. The system employs two main approaches:

1. **LLM-Based Error Resolution** - Some errors can be resolved by the LLM itself
2. **Crash Dump Generation** - For unrecoverable errors, the system creates detailed crash logs

```mermaid
flowchart TD
    subgraph "Error Handling Flow"
        Error["Exception Occurs"]
        Decision{"Is it a RevaToolException?"}
        LLMHandle["Send to LLM for resolution"]
        CrashDump["Generate crash dump"]
        UserNotify["Notify user of error"]
        
        Error --> Decision
        Decision -->|Yes| LLMHandle
        Decision -->|No| CrashDump
        CrashDump --> UserNotify
    end
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py](), [reverse-engineering-assistant/reverse_engineering_assistant/reva_exceptions.py]()

## Exception Hierarchy

ReVa uses a specialized exception hierarchy to differentiate between errors that should be handled by the LLM and those that should be exposed to the user.

```mermaid
classDiagram
    class Exception {
        +__init__(message)
        +__str__()
    }
    
    class OutputParserException {
        +observation: str
        +llm_output: str
        +send_to_llm: bool
    }
    
    class RevaToolException {
        +message: str
        +observation: str
        +send_to_llm: bool = True
    }
    
    Exception <|-- OutputParserException
    OutputParserException <|-- RevaToolException
```

The `RevaToolException` is designed specifically for errors that the LLM might be able to fix. This type of exception includes:

- `message`: A description of the error
- `observation`: The error message to be passed to the LLM
- `send_to_llm`: Boolean flag (always true) indicating this exception should be sent to the LLM rather than the user

### RevaToolException

`RevaToolException` inherits from langchain's `OutputParserException` and is used to signal errors that should be sent to the LLM instead of being presented directly to the user.

```python
class RevaToolException(OutputParserException):
    """
    Exceptions subclassed by this will be sent to the LLM instead of the user.

    If the LLM can fix the error something inheriting from this should be raised.
    """
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/reva_exceptions.py:3-14]()

## Crash Dump System

When an unrecoverable error occurs, ReVa generates comprehensive crash dumps to aid in debugging and analysis.

### Crash Dump Generation Process

```mermaid
sequenceDiagram
    participant App as "ReVa Application"
    participant CrashDump as "crash_dump() Function"
    participant LLM as "Language Model"
    participant FileSystem as "File System"
    
    App->>CrashDump: call crash_dump(exception, assistant)
    CrashDump->>CrashDump: Generate timestamp
    CrashDump->>CrashDump: Create crash paths
    CrashDump->>CrashDump: Format exception and traceback
    
    alt Assistant is available
        CrashDump->>CrashDump: Add assistant details
        CrashDump->>FileSystem: Save chat log
        CrashDump->>LLM: Request error analysis
        LLM-->>CrashDump: Provide error explanation
        CrashDump->>CrashDump: Add LLM analysis to report
    end
    
    CrashDump->>FileSystem: Save crash dump to project path
    CrashDump->>FileSystem: Save crash dump to generic path
    CrashDump-->>App: Return formatted crash report
```

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:13-112]()

### Crash Dump Contents

When ReVa encounters an error, it generates a markdown-formatted crash dump containing:

| Section | Content | Purpose |
|---------|---------|---------|
| Header | Timestamp and basic error message | Quick identification of when the crash occurred |
| Exception | The exception object's string representation | Understand the direct cause of the error |
| Traceback | Full Python traceback | See the execution path that led to the error |
| Assistant Details | LLM model and loaded tools | Provide context about the assistant's state |
| LLM Analysis | AI-generated explanation of the error | Get intelligent analysis of what went wrong |

The crash dump function is implemented in [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:13-112]().

### Crash Dump Storage

Crash dumps are stored in two locations:

1. **Project-specific location**: `<project_path>/crash/`
2. **Generic location**: `~/.cache/reverse-engineering-assistant/crash/`

This dual storage ensures that crash logs are available both within project context and in a central location for all ReVa instances.

For each crash, two files are generated:
- `reva-crash-<date-time>.log.md`: The crash analysis in markdown format
- `reva-crash-<date-time>.chat.log`: The chat history at the time of the crash

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:30-39](), [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:108-110]()

## LLM-Assisted Error Analysis

One unique aspect of ReVa's error handling is its ability to use the LLM to analyze its own errors.

### Self-Diagnosis Process

When a crash occurs and an assistant instance is available, ReVa:

1. Extracts the exception and traceback information
2. Constructs a prompt asking the LLM to explain the error
3. Sends the prompt to the LLM without tools (to prevent recursion)
4. Captures the LLM's analysis
5. Adds this analysis to the crash report

This feature provides human-readable explanations of complex errors and potential solutions, leveraging the same LLM that powers the assistant.

```mermaid
flowchart LR
    subgraph "LLM Self-Diagnosis"
        CrashOccurs["Crash Occurs"]
        PreparePrompt["Prepare Diagnostic Prompt"]
        QueryLLM["Query LLM without Tools"]
        ProcessResponse["Process LLM Response"]
        AddToReport["Add Analysis to Crash Report"]
        
        CrashOccurs --> PreparePrompt
        PreparePrompt --> QueryLLM
        QueryLLM --> ProcessResponse
        ProcessResponse --> AddToReport
    end
```

The implementation of this feature can be found in [reverse-engineering-assistant/reverse_engineering_assistant/crash_dump.py:77-103]().

## Error Handling Usage for Developers

Developers extending ReVa should follow these guidelines for error handling:

1. **For LLM-fixable errors**: Raise `RevaToolException` (or a subclass) with a clear message.
   ```python
   raise RevaToolException("Specific error message with details the LLM can use to fix the issue")
   ```

2. **For unrecoverable errors**: Use standard Python exceptions and let the crash dump system handle the reporting.

3. **For logging**: Use the standard Python logging system, which will be captured in crash dumps.

Sources: [reverse-engineering-assistant/reverse_engineering_assistant/reva_exceptions.py]()

## Integration with Other Systems

ReVa's error handling integrates with the broader architecture through:

1. **Logging System**: Errors are logged before generating crash dumps
2. **Project System**: Crash dumps are stored within the project context
3. **Assistant Core**: The assistant instance is used to analyze errors

For more information about the ReverseEngineeringAssistant core, see [ReverseEngineeringAssistant Core](#3).