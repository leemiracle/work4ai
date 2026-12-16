<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssist · page 3 Core Request Pipeline · fetched 2026-11-16 -->

# Core Request Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/main/java/ghidrassist/GhidrAssistPlugin.java](src/main/java/ghidrassist/GhidrAssistPlugin.java)
- [src/main/java/ghidrassist/GhidrAssistProvider.java](src/main/java/ghidrassist/GhidrAssistProvider.java)
- [src/main/java/ghidrassist/LlmApi.java](src/main/java/ghidrassist/LlmApi.java)
- [src/main/java/ghidrassist/core/LlmApiClient.java](src/main/java/ghidrassist/core/LlmApiClient.java)
- [src/main/java/ghidrassist/core/TabController.java](src/main/java/ghidrassist/core/TabController.java)
- [src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java](src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java)
- [src/main/java/ghidrassist/services/QueryService.java](src/main/java/ghidrassist/services/QueryService.java)

</details>



The **Core Request Pipeline** governs the lifecycle of a user query as it moves from the Ghidra UI, through orchestration services, into the LLM provider layer, and back to the user as a rendered response. This pipeline is designed to handle multiple interaction modes, including standard chat, retrieval-augmented generation (RAG), and autonomous agentic investigation.

## Pipeline Architecture Overview

The pipeline follows a delegated architecture where the `TabController` acts as the primary UI event coordinator, while specialized services handle the logic of prompt construction, tool execution, and state persistence.

### High-Level Request Flow
The following diagram illustrates the path of a request through the system's core components:

**Diagram: Request Flow from UI to LLM**
```mermaid
graph TD
    subgraph "UI Space (Swing)"
        A["QueryTab / ExplainTab"] -- "User Input / Action" --> B["TabController"]
    end

    subgraph "Orchestration Space"
        B -- "Submit Query" --> C["QueryService"]
        C -- "Context / Macros / RAG" --> D["LlmApi"]
        D -- "Task Management" --> E["LlmTaskExecutor"]
    end

    subgraph "LLM Client Space"
        E -- "Execute" --> F["LlmApiClient"]
        F -- "Provider Logic" --> G["APIProvider (OpenAI/Anthropic/etc)"]
    end

    G -- "Streaming Delta" --> H["StreamingMarkdownRenderer"]
    H -- "HTML Update" --> A
```
**Sources:** [src/main/java/ghidrassist/core/TabController.java:54-65](), [src/main/java/ghidrassist/LlmApi.java:27-41](), [src/main/java/ghidrassist/services/QueryService.java:49-58]()

---

## Core Components

### TabController: The Orchestrator
The `TabController` is the central hub for all UI-driven requests. It manages the lifecycle of background tasks and ensures that the UI remains responsive during long-running LLM operations. It delegates specific domain logic to sub-controllers like `SymGraphController` and `SemanticGraphController`.
*   **Safety Scheduling:** Uses a `ScheduledExecutorService` named `safetyScheduler` to manage timeouts and prevent orphaned tasks [src/main/java/ghidrassist/core/TabController.java:110-111]().
*   **State Management:** Tracks active queries via `isQueryRunning` and `isCancelling` flags to prevent race conditions [src/main/java/ghidrassist/core/TabController.java:95-98]().
*   **Details:** For more information on UI event coordination, see [TabController & QueryService Orchestration](#3.1).

### QueryService: Business Logic & Context
The `QueryService` is responsible for preparing the data that will be sent to the LLM. It handles:
*   **Macro Processing:** Expanding Ghidra-specific macros (e.g., current function code) into the prompt [src/main/java/ghidrassist/services/QueryService.java:138-139]().
*   **RAG Injection:** Querying the Lucene index or Knowledge Graph to append relevant context [src/main/java/ghidrassist/services/QueryService.java:140-146]().
*   **Persistence:** Saving conversations to `AnalysisDB` via `ChatHistoryDAO` [src/main/java/ghidrassist/services/QueryService.java:105-113]().

### LlmApi & LlmApiClient: The Communication Layer
`LlmApi` provides a high-level interface for sending requests, while `LlmApiClient` handles the low-level provider configurations.
*   **LlmTaskExecutor:** Manages the threading for asynchronous streaming requests [src/main/java/ghidrassist/LlmApi.java:39-40]().
*   **ResponseProcessor:** Handles text filtering and sanitization of the LLM output [src/main/java/ghidrassist/LlmApi.java:38-38]().
*   **APIProvider:** The concrete implementation (e.g., OpenAI, Anthropic) that performs the actual network I/O [src/main/java/ghidrassist/core/LlmApiClient.java:22-22]().

---

## Request Execution Modes

GhidrAssist supports three primary modes of operation, each utilizing the pipeline differently:

| Mode | Pipeline Path | Description |
| :--- | :--- | :--- |
| **Standard Chat** | `TabController` → `QueryService` → `LlmApi` | Direct multi-turn conversation with the LLM. |
| **Agentic (ReAct)** | `TabController` → `ReActOrchestrator` → `ConversationalToolHandler` | Autonomous loop of "Think-Act-Observe" using tools to investigate the binary. |
| **Tool-Enabled** | `LlmApi` → `ConversationalToolHandler` → `ToolRegistry` | The LLM can call Ghidra-native or MCP tools to gather data before responding. |

**Diagram: Tool-Enhanced Request Pipeline**
This diagram shows how the pipeline bridges the "Natural Language Space" of the LLM with the "Code Entity Space" of the Ghidra database.

```mermaid
graph LR
    subgraph "Natural Language Space"
        LLM["LLM Model"]
        CTH["ConversationalToolHandler"]
    end

    subgraph "Code Entity Space (Ghidra)"
        TR["ToolRegistry"]
        NTM["NativeToolManager"]
        MCM["MCPToolManager"]
        ADB["AnalysisDB"]
    end

    LLM -- "Function Call (JSON)" --> CTH
    CTH -- "Dispatch" --> TR
    TR -- "Execute" --> NTM
    TR -- "Execute" --> MCM
    NTM -- "Read/Write" --> ADB
    ADB -- "Result" --> NTM
    NTM -- "Observation" --> CTH
    CTH -- "Context Update" --> LLM
```
**Sources:** [src/main/java/ghidrassist/LlmApi.java:128-132](), [src/main/java/ghidrassist/services/QueryService.java:96-103](), [src/main/java/ghidrassist/core/LlmApiClient.java:44-47]()

---

## Child Pages

For deep dives into the specific subsystems mentioned above, refer to the following pages:

*   **[TabController & QueryService Orchestration](#3.1)**: Detailed look at background threading, safety schedulers, and context injection.
*   **[Agentic ReAct Mode](#3.2)**: Explains the autonomous `ReActOrchestrator` loop and iteration history.
*   **[Tool Registry & Native Tools](#3.3)**: Documentation on `ToolRegistry`, Ghidra transactions, and the `ToolApprovalService`.
*   **[Context Window Management](#3.4)**: How the system monitors token usage and performs LLM-based compaction/summarization.

**Sources:** [README.md:72-97](), [src/main/java/ghidrassist/core/TabController.java:54-65]()

---

