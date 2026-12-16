<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/BinAssist · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)
- [requirements.txt](requirements.txt)
- [src/controllers/query_controller.py](src/controllers/query_controller.py)
- [src/controllers/semantic_graph_controller.py](src/controllers/semantic_graph_controller.py)
- [src/services/analysis_db_service.py](src/services/analysis_db_service.py)
- [src/services/graphrag/graph_store.py](src/services/graphrag/graph_store.py)
- [src/services/graphrag/taint_analyzer.py](src/services/graphrag/taint_analyzer.py)
- [src/services/llm_providers/base_provider.py](src/services/llm_providers/base_provider.py)
- [src/services/llm_providers/gemini_oauth_provider.py](src/services/llm_providers/gemini_oauth_provider.py)
- [src/services/llm_providers/openai_oauth_provider.py](src/services/llm_providers/openai_oauth_provider.py)
- [src/services/mcp_client.py](src/services/mcp_client.py)
- [src/services/mcp_client_service.py](src/services/mcp_client_service.py)
- [src/services/models/mcp_models.py](src/services/models/mcp_models.py)
- [src/services/react/react_orchestrator.py](src/services/react/react_orchestrator.py)
- [src/services/settings_service.py](src/services/settings_service.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/views/semantic_graph_tab_view.py](src/views/semantic_graph_tab_view.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used within the BinAssist codebase. It serves as a reference for onboarding engineers to understand the mapping between high-level reverse engineering concepts and their concrete implementations in the code.

## Core System Terms

### ReAct (Reasoning + Acting)
An autonomous agent framework that enables the LLM to perform multi-step analysis by interleaving reasoning traces ("Thoughts") with tool executions ("Actions").
*   **Implementation**: Managed by the `ReActOrchestrator` [src/services/react/react_orchestrator.py:40-46]().
*   **Data Flow**: The orchestrator runs a loop of `Planning` -> `Investigation` -> `Synthesis` [src/services/react/react_orchestrator.py:158-210]().
*   **Key Classes**: `ReActOrchestratorThread` [src/controllers/query_controller.py:33]() and `TodoListManager` [src/services/react/react_orchestrator.py:68]().

### MCP (Model Context Protocol)
An open standard that allows BinAssist to connect to external tool servers (like [BinAssistMCP](https://github.com/jtang613/BinAssistMCP)) to provide the LLM with capabilities like reading memory, patching bytes, or searching the symbol table.
*   **Implementation**: Handled by `MCPClientService` [src/services/mcp_client_service.py:15]() and `MCPToolOrchestrator` [src/services/mcp_tool_orchestrator.py:18]().
*   **Transports**: Supports `stdio`, `SSE`, and `StreamableHTTP` [src/services/settings_service.py:132]().

### GraphRAG
A Retrieval-Augmented Generation pattern that uses a knowledge graph instead of a flat vector database. It represents functions as nodes and calls/data-flow as edges to provide structural context to the LLM.
*   **Implementation**: `GraphRAGService` [src/controllers/semantic_graph_controller.py:41]() and `GraphStore` [src/services/graphrag/graph_store.py:30]().
*   **Storage**: Backed by the `graph_nodes` and `graph_edges` tables in `analysis.db` [src/services/analysis_db_service.py:157-190]().

---

## Technical Concept Mapping

The following diagram bridges natural language analysis concepts to the specific classes and services in the BinAssist codebase.

**Concept to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Explain this function'"]
        B["'Find a path from recv to strcpy'"]
        C["'Rename all sub_ functions'"]
        D["'What does this binary do?'"]
    end

    subgraph "Code Entity Space"
        A --> E["ExplainController"]
        B --> F["TaintAnalyzer"]
        C --> G["ActionsService"]
        D --> H["GraphRAGQueryEngine"]
    end

    subgraph "Data Persistence"
        E & F & G & H --> I["AnalysisDBService (analysis.db)"]
        J["SettingsService (settings.db)"]
    end

    E -.-> K["LLMProviderFactory"]
    H -.-> L["GraphStore"]
```
**Sources**: [src/controllers/query_controller.py:10-18](), [src/services/analysis_db_service.py:29-33](), [src/services/graphrag/graph_store.py:30-34](), [src/controllers/semantic_graph_controller.py:35-50]()

---

## Database & Persistence Terms

| Term | Definition | File Pointer |
| :--- | :--- | :--- |
| **Analysis DB** | SQLite database (`analysis.db`) storing binary-specific data like summaries, chat history, and graph nodes. | [src/services/analysis_db_service.py:29]() |
| **Settings DB** | SQLite database (`settings.db`) storing global config, LLM provider credentials, and MCP server paths. | [src/services/settings_service.py:27]() |
| **FTS5** | SQLite Full-Text Search extension used for semantic searching of function summaries. | [src/services/analysis_db_service.py:144]() |
| **Binary Hash** | SHA256 of the binary used as a primary key to separate analysis data between different files. | [src/services/analysis_db_service.py:32]() |

---

## Analysis & Graph Terms

### Taint Analysis
The process of tracking data flow from a "source" (e.g., network input) to a "sink" (e.g., a dangerous function like `memcpy`).
*   **Implementation**: `TaintAnalyzer` [src/services/graphrag/taint_analyzer.py:15]().
*   **Edges**: Generates `TAINT_FLOWS_TO` and `VULNERABLE_VIA` edge types [README.md:58-61]().

### Community Detection
Clustering functions into groups based on their call relationships to infer high-level modules (e.g., "Crypto Module", "Network Stack").
*   **Implementation**: `CommunityDetector` using the Label Propagation algorithm [src/services/graphrag/community_detector.py:18]().
*   **Storage**: Results stored in the `graph_communities` table [src/services/analysis_db_service.py:204]().

### SymGraph
The collaborative layer of BinAssist that allows multiple researchers to push and pull symbols and graph data to a central server.
*   **Implementation**: `SymGraphService` [src/services/symgraph_service.py:103]().
*   **Merge Policies**: `upsert`, `prefer_local`, and `replace` [src/views/symgraph_tab_view.py:59-61]().

---

## UI & Streaming Terms

### Streaming Renderer
A pipeline that takes incremental tokens from an LLM and renders them as Markdown in real-time while filtering out internal "reasoning" tags.
*   **Implementation**: `StreamingMarkdownRenderer` [src/controllers/query_controller.py:25]() and `ReasoningFilter` [src/controllers/query_controller.py:27]().

### Transcript
An HTML-based event log that displays the "thought process" of the ReAct agent, including tool cards and status updates.
*   **Implementation**: `TranscriptService` [src/services/transcript_service.py:30]() and `TranscriptRenderer` [src/services/transcript_renderer.py:31]().

---

## Data Flow: LLM Request Pipeline

The following diagram illustrates how a user query travels through the system to an LLM and back to the UI.

**LLM Query Data Flow**
```mermaid
sequenceDiagram
    participant UI as QueryTabView
    participant CTRL as QueryController
    participant THREAD as LLMQueryThread
    participant FACT as LLMProviderFactory
    participant PROV as BaseLLMProvider
    participant API as LLM API (OpenAI/Anthropic)

    UI->>CTRL: submit_query(text)
    CTRL->>CTRL: _prepare_messages(context)
    CTRL->>THREAD: start(messages, config)
    THREAD->>FACT: create_provider(config)
    FACT-> PROV: Instantiate (e.g. OpenAIProvider)
    THREAD->>PROV: chat_completion_stream(request)
    PROV->>API: HTTP POST /v1/chat/completions
    API-->>PROV: Token Stream
    PROV-->>THREAD: Yield Tokens
    THREAD-->>CTRL: response_chunk(token)
    CTRL-->>UI: Update Markdown View
```
**Sources**: [src/controllers/query_controller.py:52-77](), [src/services/llm_providers/provider_factory.py:19](), [src/services/llm_providers/base_provider.py:9]()

---

## Abbreviations

*   **HLIL / MLIL / LLIL**: High, Medium, and Low Level Intermediate Languages in Binary Ninja [README.md:19]().
*   **RLHF**: Reinforcement Learning from Human Feedback; used in the `RLHFService` to collect upvotes/downvotes on LLM responses [src/services/rlhf_service.py:22]().
*   **SOA**: Service Oriented Architecture; the design pattern used to separate logic into standalone services [src/services/symgraph_service.py:6]().
*   **WAL**: Write-Ahead Logging; the SQLite journal mode used for thread-safe database access [src/services/analysis_db_service.py:87]().

**Sources**: [README.md:1-100](), [src/services/analysis_db_service.py:1-100](), [src/services/settings_service.py:1-100](), [src/services/symgraph_service.py:1-100](), [src/controllers/query_controller.py:1-100](), [src/controllers/semantic_graph_controller.py:1-100]()