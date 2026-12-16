<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 3 AI Agent (Smart Analysis) · fetched 2026-11-16 -->

# AI Agent (Smart Analysis)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/controller/AgentController.cpp](src/controller/AgentController.cpp)
- [src/controller/AgentController.h](src/controller/AgentController.h)
- [src/model/AgentMessageModel.cpp](src/model/AgentMessageModel.cpp)
- [src/model/AgentMessageModel.h](src/model/AgentMessageModel.h)

</details>



The ReArk Agent subsystem provides an LLM-powered orchestration layer that bridges natural language queries with technical reverse-engineering operations. By leveraging the `wuwe` agent framework, the subsystem can autonomously navigate HarmonyOS package structures, perform static analysis on ABC files, interact with physical devices via HDC, and execute custom Python scripts to solve complex reverse-engineering tasks.

### System Overview

The AI Agent acts as a central coordinator between the user and the various specialized backends of ReArk. It maintains a conversation state, manages a pipeline of specialized tools, and uses a Retrieval-Augmented Generation (RAG) system to ground its responses in local documentation or specific package context.

#### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level user intents are mapped to specific internal code controllers and tools through `AgentController`.

**Agent Orchestration Flow**
```mermaid
graph TD
    User["User (Natural Language)"] -- "ask(question)" --> AC["AgentController"]
    AC -- "registerTools()" --> RTP["ReArkToolProvider"]
    
    subgraph "CodeEntitySpace"
        DC["DecompilerController"]
        DRC["DeviceRuntimeController"]
        AKC["AgentKnowledgeController"]
        HDB["HdcDeviceBackend"]
        HPR["HarmonyPackageRewriter"]
    end

    AC -- "read_source / find_abc_xrefs" --> DC
    AC -- "install_current_hap / tap_ui" --> DRC
    AC -- "query_knowledge_base" --> AKC
    AC -- "read_hilog / read_device_file" --> HDB
    AC -- "rewrite_bundle_identity" --> HPR

    AC -- "Update UI" --> AMM["AgentMessageModel"]
    AMM -- "Notify" --> QML["SmartAnalysisPage.qml"]
```
Sources: [src/controller/AgentController.h:20-47](), [src/controller/AgentController.cpp:65-66]()

---

### Core Subsystems

#### AgentController: Orchestration and Tool Pipeline
The `AgentController` is the primary C++ entry point for the AI subsystem. It manages the lifecycle of an agent "run," including thread management, watchdog monitoring, and tool invocation. It registers a wide array of tools such as `read_abc_literal`, `find_abc_xrefs`, and `run_analysis_script` which allow the LLM to interact with the static analysis engine and the device runtime.

For details, see [AgentController: Orchestration and Tool Pipeline](#3.1).

#### AgentMessageModel and Conversation State
Conversation state is maintained in the `AgentMessageModel`, a `QAbstractListModel` that tracks message roles (user, assistant, system), reasoning text, and "activities" (tool calls). It handles the complexities of streaming responses from LLMs using a buffering mechanism (`assistantDeltaTimer`) to ensure UI responsiveness.

For details, see [AgentMessageModel and Conversation State](#3.2).

#### Agent Settings and LLM Provider Configuration
ReArk supports multiple LLM providers, including OpenAI, Anthropic, Gemini, and local providers like Ollama or DeepSeek. The `AgentSettingsStore` persists configuration such as API keys (stored securely via `ProtectedSettingsSecret`), model selection, and temperature.

For details, see [Agent Settings and LLM Provider Configuration](#3.3).

#### Knowledge Base (RAG) and AgentKnowledgeController
The `AgentKnowledgeController` manages the RAG (Retrieval-Augmented Generation) pipeline. It allows users to attach reference documents (PDF, MD, DOCX) that the agent can query to understand specific protocols, APIs, or project-specific documentation.

For details, see [Knowledge Base (RAG) and AgentKnowledgeController](#3.4).

---

### Data and Execution Flow

The agent operates in a loop where it perceives the environment (via tools), reasons about the next step, and acts. This bridge between the LLM's reasoning and the binary/device state is mediated by `AgentController`'s internal execution structures.

**Execution Logic Bridge**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Prompt["User Prompt"]
        Reasoning["LLM Reasoning (Thought Chain)"]
    end

    subgraph "ExecutionBridge"
        Router["AgentRequestRouter"]
        Tools["Tool Invocation Pipeline"]
    end

    subgraph "CodeEntitySpace"
        Python["PythonRuntimeResolver"]
        Hyle["HyleDecompiler::decompileSourceFile"]
        HDC["HdcDeviceBackend::executeCommand"]
    end

    Prompt --> Reasoning
    Reasoning --> Router
    Router -- "run_analysis_script" --> Python
    Router -- "read_source" --> Hyle
    Router -- "read_hilog" --> HDC
    Python -.-> |"Result"| Reasoning
    Hyle -.-> |"Code"| Reasoning
    HDC -.-> |"Logs"| Reasoning
```
Sources: [src/controller/AgentController.cpp:1-17](), [src/controller/PythonRuntimeResolver.h:1-10](), [src/core/HyleDecompiler.h:5-10]()

### Component Summary Table

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `AgentController` | [src/controller/AgentController.h]() | Orchestrates LLM runs and tool execution. |
| `AgentMessageModel` | [src/model/AgentMessageModel.h]() | Stores chat history and streaming states. |
| `AgentSettings` | [src/controller/AgentSettings.h]() | Manages LLM provider and model configurations. |
| `AgentKnowledgeController` | [src/controller/AgentKnowledgeController.h]() | Handles document indexing and RAG retrieval. |
| `PythonRuntimeResolver` | [src/controller/PythonRuntimeResolver.h]() | Locates and prepares the local Python environment for agent scripts. |

Sources: [src/CMakeLists.txt:55-82]()

---

