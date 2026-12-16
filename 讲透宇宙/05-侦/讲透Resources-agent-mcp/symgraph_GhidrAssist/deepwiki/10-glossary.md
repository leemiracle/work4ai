<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssist · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/main/java/ghidrassist/AnalysisDB.java](src/main/java/ghidrassist/AnalysisDB.java)
- [src/main/java/ghidrassist/GhidrAssistPlugin.java](src/main/java/ghidrassist/GhidrAssistPlugin.java)
- [src/main/java/ghidrassist/GhidrAssistProvider.java](src/main/java/ghidrassist/GhidrAssistProvider.java)
- [src/main/java/ghidrassist/LlmApi.java](src/main/java/ghidrassist/LlmApi.java)
- [src/main/java/ghidrassist/agent/react/ReActOrchestrator.java](src/main/java/ghidrassist/agent/react/ReActOrchestrator.java)
- [src/main/java/ghidrassist/apiprovider/LMStudioProvider.java](src/main/java/ghidrassist/apiprovider/LMStudioProvider.java)
- [src/main/java/ghidrassist/apiprovider/OllamaProvider.java](src/main/java/ghidrassist/apiprovider/OllamaProvider.java)
- [src/main/java/ghidrassist/apiprovider/OpenWebUiProvider.java](src/main/java/ghidrassist/apiprovider/OpenWebUiProvider.java)
- [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java](src/main/java/ghidrassist/apiprovider/ReasoningConfig.java)
- [src/main/java/ghidrassist/context/ContextWindowConfig.java](src/main/java/ghidrassist/context/ContextWindowConfig.java)
- [src/main/java/ghidrassist/context/ContextWindowManager.java](src/main/java/ghidrassist/context/ContextWindowManager.java)
- [src/main/java/ghidrassist/core/ActionParser.java](src/main/java/ghidrassist/core/ActionParser.java)
- [src/main/java/ghidrassist/core/ConversationalToolHandler.java](src/main/java/ghidrassist/core/ConversationalToolHandler.java)
- [src/main/java/ghidrassist/core/RAGDocumentInfo.java](src/main/java/ghidrassist/core/RAGDocumentInfo.java)
- [src/main/java/ghidrassist/core/RAGEngine.java](src/main/java/ghidrassist/core/RAGEngine.java)
- [src/main/java/ghidrassist/core/SearchResult.java](src/main/java/ghidrassist/core/SearchResult.java)
- [src/main/java/ghidrassist/core/SymGraphController.java](src/main/java/ghidrassist/core/SymGraphController.java)
- [src/main/java/ghidrassist/core/TabController.java](src/main/java/ghidrassist/core/TabController.java)
- [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java](src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java)
- [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java](src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java)
- [src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java](src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java)
- [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java](src/main/java/ghidrassist/graphrag/GraphRAGEngine.java)
- [src/main/java/ghidrassist/graphrag/GraphRAGService.java](src/main/java/ghidrassist/graphrag/GraphRAGService.java)
- [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java](src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java)
- [src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java](src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java)
- [src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java](src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java)
- [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java](src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java)
- [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java](src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java)
- [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java](src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java)
- [src/main/java/ghidrassist/services/QueryService.java](src/main/java/ghidrassist/services/QueryService.java)
- [src/main/java/ghidrassist/services/RAGManagementService.java](src/main/java/ghidrassist/services/RAGManagementService.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java](src/main/java/ghidrassist/services/symgraph/SymGraphModels.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphService.java](src/main/java/ghidrassist/services/symgraph/SymGraphService.java)
- [src/main/java/ghidrassist/tools/approval/ToolRiskTier.java](src/main/java/ghidrassist/tools/approval/ToolRiskTier.java)
- [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java](src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java)
- [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java](src/main/java/ghidrassist/ui/tabs/MCPServersTab.java)
- [src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java](src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java)
- [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java](src/main/java/ghidrassist/ui/tabs/SymGraphTab.java)
- [src/main/java/ghidrassist/workers/SemanticAnalysisWorker.java](src/main/java/ghidrassist/workers/SemanticAnalysisWorker.java)
- [src/main/java/ghidrassist/workers/SymGraphPullWorker.java](src/main/java/ghidrassist/workers/SymGraphPullWorker.java)

</details>



This page provides definitions for the domain-specific terminology, architectural components, and abbreviations used throughout the GhidrAssist codebase.

## Core Architectural Terms

| Term | Definition | Primary Code Pointer |
|:---|:---|:---|
| **TabController** | The central orchestrator for UI events and background tasks. It delegates specialized logic to sub-controllers like `SymGraphController`. | [src/main/java/ghidrassist/core/TabController.java:65-119]() |
| **LlmApi** | The high-level interface for sending prompts to LLMs, managing the `LlmApiClient`, and coordinating conversational handlers. | [src/main/java/ghidrassist/LlmApi.java:27-41]() |
| **LlmApiClient** | Handles the low-level communication with various LLM providers (OpenAI, Anthropic, Ollama, etc.) and manages provider availability. | [src/main/java/ghidrassist/core/LlmApiClient.java:1-20]() |
| **QueryService** | Manages chat sessions, persistence, and the integration of RAG context into user queries. | [src/main/java/ghidrassist/services/QueryService.java:59-123]() |
| **AnalysisDB** | A SQLite database used for persisting chat history, Graph-RAG metadata, and RLHF feedback. | [src/main/java/ghidrassist/AnalysisDB.java:25-37]() |

**Sources:**
- [src/main/java/ghidrassist/core/TabController.java:65-119]()
- [src/main/java/ghidrassist/LlmApi.java:27-41]()
- [src/main/java/ghidrassist/services/QueryService.java:59-123]()
- [src/main/java/ghidrassist/AnalysisDB.java:25-37]()

---

## Agentic & Tool Concepts

### ReAct (Reason + Act)
An autonomous investigation loop where the LLM follows a structured cycle of "Thinking" (planning), "Acting" (executing tools), and "Observing" (analyzing results).

**Implementation Flow:**
The `ReActOrchestrator` manages the lifecycle of these iterations, using a `TodoListManager` to track progress and a `FindingsCache` to store discovered knowledge.

### Conversational Tool Handler
A specialized handler that manages multi-turn tool calling. It monitors the `finish_reason` from the LLM to decide whether to execute a tool or return the final response to the user.

**Sources:**
- [src/main/java/ghidrassist/agent/react/ReActOrchestrator.java:45-68]()
- [src/main/java/ghidrassist/core/ConversationalToolHandler.java:33-57]()
- [src/main/java/ghidrassist/LlmApi.java:98-122]()

### Tool Registry
A unified registry that aggregates tools from multiple providers, allowing the LLM to interact with Ghidra and external systems.

| Component | Role | Code Pointer |
|:---|:---|:---|
| **ToolRegistry** | The central container for all available tools. | [src/main/java/ghidrassist/tools/registry/ToolRegistry.java:1-20]() |
| **NativeToolManager** | Manages tools built directly into the plugin (e.g., `ga_get_function_code`). | [src/main/java/ghidrassist/tools/native_/NativeToolManager.java:1-20]() |
| **MCPToolManager** | Manages tools provided by external Model Context Protocol servers. | [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:1-20]() |
| **ToolApprovalService** | Intercepts tool calls to require user confirmation based on `ToolRiskTier`. | [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:1-20]() |

**Sources:**
- [src/main/java/ghidrassist/services/QueryService.java:90-123]()
- [src/main/java/ghidrassist/agent/react/ReActOrchestrator.java:122-147]()

---

## Graph-RAG System

The Graph-RAG system combines Knowledge Graphs with Retrieval-Augmented Generation to provide context-aware analysis.

### Semantic Hierarchy
The knowledge graph represents the binary at five levels of abstraction:
1. **Statement**: Individual instructions.
2. **Block**: Basic blocks of code.
3. **Function**: Subroutines and methods.
4. **Module**: Logical groups of functions (discovered via `CommunityDetector`).
5. **Binary**: The entire executable.

### Community Detection
The process of grouping related functions into logical "modules" using the **Leiden Algorithm**. This allows the system to summarize high-level behavior without analyzing every function individually.

**Knowledge Graph Data Flow:**
The following diagram bridges the natural language request for "semantic search" to the underlying code entities.

**Diagram: Semantic Search Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'What does the networking module do?'"]
    end

    subgraph "Code Entity Space"
        ST["SemanticQueryTools"]
        GRE["GraphRAGEngine"]
        FTS["AnalysisDB (node_fts table)"]
        BKG["BinaryKnowledgeGraph"]
    end

    UserQuery --> ST
    ST -- "calls ga_get_module_summary" --> GRE
    GRE -- "queries FTS5" --> FTS
    FTS -- "returns node_id" --> BKG
    BKG -- "retrieves llm_summary" --> GRE
    GRE --> UserQuery
```

**Sources:**
- [README.md:19-28]()
- [src/main/java/ghidrassist/AnalysisDB.java:118-124]()
- [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java:1-20]()

---

## SymGraph Collaboration

SymGraph is the cloud-based synchronization layer for sharing analysis metadata between different users or instances.

| Term | Definition |
|:---|:---|
| **PushScope** | Determines if a push operation targets the `FULL_BINARY` or just the `CURRENT_FUNCTION`. |
| **ConflictAction** | Used during a pull operation to determine if a symbol is `NEW`, `CONFLICT`, or the `SAME`. |
| **BinaryRevision** | A versioned snapshot of metadata (symbols, comments, graph nodes) stored in the SymGraph service. |

**Diagram: SymGraph Sync Pipeline**
```mermaid
graph LR
    subgraph "Ghidra Client"
        SGC["SymGraphController"]
        SAPW["SymGraphApplyWorker"]
        ADB["AnalysisDB"]
    end

    subgraph "SymGraph Cloud"
        SGS["SymGraphService"]
        API["SymGraph REST API"]
    end

    SGC -- "handleQuery()" --> SGS
    SGS -- "GET /api/v1/binaries/{sha256}" --> API
    API -- "QueryResult" --> SGC
    SGC -- "start pull" --> SAPW
    SAPW -- "update symbols" --> ADB
```

**Sources:**
- [src/main/java/ghidrassist/core/SymGraphController.java:41-74]()
- [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:31-57]()
- [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:15-47]()

---

## Miscellaneous Domain Terms

*   **FTS5**: SQLite's Full-Text Search extension, used in `AnalysisDB` to index `llm_summary` and `security_flags` for fast retrieval. [src/main/java/ghidrassist/AnalysisDB.java:118-124]()
*   **Reasoning Effort**: A configuration for models (like OpenAI o1 or Claude) that support "extended thinking," allowing users to choose between `Low`, `Medium`, or `High` effort. [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java:1-20]()
*   **MCP (Model Context Protocol)**: An open protocol that enables LLMs to use tools provided by external servers. [README.md:53-56]()
*   **RLHF (Reinforcement Learning from Human Feedback)**: The system for collecting user "thumbs-up/down" feedback on LLM responses to improve future models. [README.md:69-70]()
*   **Context Window**: The maximum number of tokens an LLM can process in one turn. Managed by `ContextWindowManager`. [src/main/java/ghidrassist/context/ContextWindowManager.java:1-20]()

**Sources:**
- [src/main/java/ghidrassist/AnalysisDB.java:118-124]()
- [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java:1-20]()
- [README.md:53-70]()
- [src/main/java/ghidrassist/context/ContextWindowManager.java:1-20]()