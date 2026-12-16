<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/IDAssist · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [src/services/graphrag/function_signature_generator.py](src/services/graphrag/function_signature_generator.py)
- [src/services/graphrag/models.py](src/services/graphrag/models.py)
- [src/services/graphrag/query_engine.py](src/services/graphrag/query_engine.py)
- [src/services/graphrag/structure_extractor.py](src/services/graphrag/structure_extractor.py)
- [src/services/internal_tools.py](src/services/internal_tools.py)
- [src/services/llm_providers/base_provider.py](src/services/llm_providers/base_provider.py)
- [src/services/llm_providers/gemini_oauth_provider.py](src/services/llm_providers/gemini_oauth_provider.py)
- [src/services/llm_providers/openai_oauth_provider.py](src/services/llm_providers/openai_oauth_provider.py)
- [src/services/models/symgraph_models.py](src/services/models/symgraph_models.py)
- [src/views/query_tab_view.py](src/views/query_tab_view.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



This page provides definitions for key terms and concepts specific to the IDAssist plugin, including their purpose, implementation details, and relevant code pointers.

## IDAssist
IDAssist is an AI-powered reverse engineering plugin for IDA Pro 9.x. It integrates large language models (LLMs) with IDA Pro to provide features like LLM chat, semantic knowledge graphs (GraphRAG), RAG search, and collaboration capabilities via SymGraph. It aims to enhance the reverse engineering workflow by leveraging AI for analysis and understanding of binary code.

Sources: [ida-plugin.json:4-7]()

## SymGraph
SymGraph is a remote platform designed for collaboration on binary analysis. IDAssist integrates with SymGraph to allow users to synchronize symbols, documents, and semantic graphs. This enables sharing analysis results and collaborating with other reverse engineers. The `SymGraphService` handles HTTP communication with the platform, managing authentication, data transfer, and conflict resolution.

Sources: [ida-plugin.json:10-10](), [src/services/models/symgraph_models.py:1-656](), [src/views/symgraph_tab_view.py:1-1422]()

## GraphRAG
GraphRAG refers to the semantic knowledge graph and Retrieval Augmented Generation (RAG) subsystem within IDAssist. It involves extracting structural and semantic information from the binary, storing it in a graph database, and using this graph to augment LLM queries. This allows the LLM to reason over the binary's structure and semantics, providing more accurate and context-aware responses. Key components include `GraphStore` for persistence, `StructureExtractor` for initial graph population, and `GraphRAGQueryEngine` for querying the graph.

Sources: [src/services/graphrag/models.py:1-276](), [src/services/graphrag/query_engine.py:1-374](), [src/services/graphrag/structure_extractor.py:1-533]()

## MCP
MCP stands for "Multi-tool Co-processor." It's a framework that allows LLMs to interact with external tools and services. In IDAssist, MCP is used to enable the LLM to execute IDA-specific actions (like decompiling functions, renaming variables) and potentially interact with other external analysis tools. The `mcp` package is listed as a Python dependency.

Sources: [ida-plugin.json:29-29]()

## ReAct
ReAct (Reasoning and Acting) is an agentic loop used by IDAssist's LLM. It's a paradigm where the LLM interleaves reasoning steps (e.g., "I need to find X, so I will use tool Y") with action steps (executing tool Y). This allows the LLM to perform complex tasks by breaking them down into smaller, executable steps, dynamically choosing tools, and adapting its plan based on tool outputs. The "ReAct Agent" checkbox in the Query tab enables this mode.

Sources: [src/views/query_tab_view.py:172-172]()

## RLHF
RLHF stands for Reinforcement Learning from Human Feedback. In IDAssist, it refers to the mechanism for collecting user feedback on LLM responses. The `rlhf_feedback_requested` signal in `QueryTabView` indicates that users can provide upvote/downvote feedback, which can be used to improve the LLM's performance over time.

Sources: [src/views/query_tab_view.py:89-89]()

## ConflictAction
`ConflictAction` is an `Enum` defined in `symgraph_models.py` that specifies how conflicts are handled during synchronization operations with SymGraph. When pulling data from SymGraph, if a local item conflicts with a remote item, a `ConflictAction` determines the resolution strategy (e.g., `NEW`, `CONFLICT`, `SAME`, `LOCAL_ONLY`).

Sources: [src/services/models/symgraph_models.py:13-19]()

## PushScope
`PushScope` is an `Enum` in `symgraph_models.py` that defines the granularity of data to be pushed to SymGraph. It can be either `FULL_BINARY` (the entire binary's analysis) or `CURRENT_FUNCTION` (only the analysis related to the currently selected function).

Sources: [src/services/models/symgraph_models.py:21-24]()

## Merge Policy
The Merge Policy defines how changes are applied when synchronizing data with SymGraph, particularly during pull operations. In `SymGraphTabView`, policies like `MERGE_POLICY_UPSERT`, `MERGE_POLICY_PREFER_LOCAL`, and `MERGE_POLICY_REPLACE` are available. These policies dictate whether local changes are overwritten, preserved, or merged with remote changes.

Sources: [src/views/symgraph_tab_view.py:60-62]()

## Binary Revision
A `BinaryRevision` represents a specific version of a binary's analysis data stored on the SymGraph platform. It includes metadata such as the version number, creation timestamp, visibility, and whether it's the latest revision. This allows users to track changes and revert to previous states of analysis.

Sources: [src/services/models/symgraph_models.py:139-155]()

## Fingerprint
While not explicitly defined as a class or enum in the provided snippets, "fingerprint" in the context of SymGraph synchronization typically refers to a unique identifier or hash of the binary's content or its analysis state. This is used to detect changes and identify which binary revision is being referred to. The `BinaryUploadResult` contains a `sha256` field, which serves as a fingerprint for the raw binary.

Sources: [src/services/models/symgraph_models.py:116-135]()

## execute_on_main_thread
`execute_on_main_thread` is a utility function in `src/ida_compat.py` that ensures a given callable is executed on IDA Pro's main thread. This is crucial for thread-safety when interacting with IDA's API, as most IDA functions are not thread-safe and must be called from the main thread. It's used extensively by internal tools and graph extraction processes.

Sources: [src/services/internal_tools.py:12-12](), [src/services/graphrag/function_signature_generator.py:7-7](), [src/services/graphrag/structure_extractor.py:22-22]()

## ViewLevel
`ViewLevel` is an enum (likely defined in `binary_context_service.py`) that represents the current level of detail or scope the user is viewing in IDA Pro. For example, it could indicate whether the user is viewing a function, a basic block, or the entire binary. This context is used by IDAssist to tailor its responses and tool suggestions.

Sources: [src/services/graphrag/structure_extractor.py:20-20]()

## Context Macros
Context Macros are placeholders or variables that can be used in LLM queries within the Query tab. They allow users to dynamically insert information about the current IDA Pro context (e.g., current function name, address, selected text) into their prompts, making queries more relevant to the ongoing analysis.

Sources: [src/views/query_tab_view.py:1-901]() (Implied by the Query tab's functionality, though not explicitly defined in the provided snippet)

## Reasoning Effort
Reasoning Effort refers to the computational resources and time the LLM dedicates to generating a response. It can be influenced by factors like the complexity of the query, the number of tool calls, and the depth of the ReAct agent's planning. Users might have settings to control the "reasoning effort" to balance response quality with latency and cost.

## Responses API
The Responses API is an OpenAI endpoint used by the `OpenAICodexProvider` for ChatGPT Pro/Plus subscriptions. It's a specific API that requires particular headers and instructions to function correctly, mimicking the official Codex CLI. It enables IDAssist to leverage OpenAI's advanced models through a subscription model rather than direct API keys.

Sources: [src/services/llm_providers/openai_oauth_provider.py:5-23]()

## Code Assist proxy
The Code Assist proxy (`cloudcode-pa.googleapis.com`) is an endpoint used by the `GeminiOAuthProvider` to access Google Gemini models. This proxy is part of Google's infrastructure for tools like Code Assist and requires OAuth authentication rather than API keys. IDAssist routes Gemini requests through this proxy.

Sources: [src/services/llm_providers/gemini_oauth_provider.py:7-9](), [src/services/llm_providers/gemini_oauth_provider.py:52-52]()

## PKCE
PKCE (Proof Key for Code Exchange) is an OAuth 2.0 extension designed to prevent authorization code interception attacks. It's used by OAuth-based LLM providers like `OpenAICodexProvider` and `GeminiOAuthProvider` to securely authenticate users and obtain access tokens without exposing client secrets.

Sources: [src/services/llm_providers/openai_oauth_provider.py:19-19]() (Implied by "OAuth PKCE authentication")

## DaemonWorker
`DaemonWorker` is a base class for background worker threads in IDAssist. It's part of the `qt_compat` module, providing a mechanism for performing long-running tasks (like LLM queries, graph extraction, or SymGraph synchronization) in the background without blocking the IDA Pro UI.

## ProviderType
`ProviderType` is an `Enum` that categorizes different types of LLM providers (e.g., `openai_platform`, `aws_bedrock`, `gemini_oauth`). This allows IDAssist to dynamically load and manage various LLM integrations, each with its specific API and authentication requirements.

Sources: [src/services/llm_providers/base_provider.py:16-16](), [src/services/llm_providers/openai_oauth_provider.py:42-42](), [src/services/llm_providers/gemini_oauth_provider.py:43-43]()

## Document Chat
A Document Chat is a feature that allows the LLM to generate a new, standalone chat document with custom markdown content. This is useful for creating analysis reports, summaries, or findings that are separate from the main conversation flow. The `ga_add_document` internal tool is used to create these.

Sources: [src/services/internal_tools.py:36-37](), [src/services/internal_tools.py:144-154]()

## Approval Tier
Approval Tiers are part of the MCP (Multi-tool Co-processor) framework, defining different levels of user approval required before the LLM can execute certain tools or actions. This mechanism ensures that potentially sensitive or destructive actions are reviewed by the user, enhancing safety and control. The `approval_policy` in the `CODEX_INSTRUCTIONS` for the OpenAI provider hints at this concept.

Sources: [src/services/llm_providers/openai_oauth_provider.py:102-107]()

## Taint Analysis
Taint Analysis is a security analysis technique used by GraphRAG to track the flow of "tainted" data (e.g., user input, network data) through a program to identify potential vulnerabilities. The `TAINT_FLOWS_TO` edge type in `graphrag_models.py` indicates a path of taint propagation in the semantic graph.

Sources: [src/services/graphrag/models.py:125-125]()

## Community Detection
Community Detection is an algorithm used in GraphRAG to identify clusters of related functions or modules within the binary's call graph. The Leiden algorithm is mentioned as a method for this. The `MODULE` and `COMMUNITY` node types, and `BELONGS_TO_COMMUNITY` and `SIBLING` edge types, represent the results of this analysis in the semantic graph.

Sources: [src/services/graphrag/models.py:29-30](), [src/services/graphrag/models.py:34-35](), [src/services/graphrag/models.py:141-147]()

## Transcript
A Transcript refers to the complete history of a chat conversation with the LLM, including user queries, LLM responses, and any tool calls or intermediate steps. The `transcript_service` and `transcript_renderer` are responsible for managing and displaying this history, often in a streaming markdown browser.

Sources: [src/views/query_tab_view.py:1-901]() (Implied by chat history and streaming markdown browser)

### Natural Language Space to Code Entity Space Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        IDAssistNL["IDAssist (Plugin)"]
        SymGraphNL["SymGraph (Platform)"]
        GraphRAGNL["GraphRAG (Semantic Graph)"]
        MCPNL["MCP (Tool Orchestration)"]
        ReActNL["ReAct (Agent Loop)"]
        RLHFNL["RLHF (Feedback)"]
        ConflictActionNL["ConflictAction (SymGraph)"]
        PushScopeNL["PushScope (SymGraph)"]
        MergePolicyNL["Merge Policy (SymGraph)"]
        BinaryRevisionNL["Binary Revision (SymGraph)"]
        FingerprintNL["Fingerprint (Binary ID)"]
        ExecuteOnMainThreadNL["execute_on_main_thread (IDA Safety)"]
        ViewLevelNL["ViewLevel (IDA Context)"]
        ContextMacrosNL["Context Macros (Query Input)"]
        ResponsesAPINL["Responses API (OpenAI)"]
        CodeAssistProxyNL["Code Assist Proxy (Gemini)"]
        PKCENL["PKCE (OAuth Security)"]
        DaemonWorkerNL["DaemonWorker (Background Task)"]
        ProviderTypeNL["ProviderType (LLM Abstraction)"]
        DocumentChatNL["Document Chat (Tool Output)"]
        ApprovalTierNL["Approval Tier (MCP Safety)"]
        TaintAnalysisNL["Taint Analysis (Security)"]
        CommunityDetectionNL["Community Detection (Graph Analysis)"]
        TranscriptNL["Transcript (Chat History)"]
    end

    subgraph "Code Entity Space"
        IDAssistCode["ida-plugin.json::plugin.name"]
        SymGraphModels["src/services/models/symgraph_models.py"]
        SymGraphTabView["src/views/symgraph_tab_view.py"]
        GraphRAGModels["src/services/graphrag/models.py"]
        GraphRAGQueryEngine["src/services/graphrag/query_engine.py"]
        StructureExtractor["src/services/graphrag/structure_extractor.py"]
        MCPDependency["ida-plugin.json::pythonDependencies.mcp"]
        QueryTabViewReAct["src/views/query_tab_view.py::agentic_checkbox"]
        QueryTabViewRLHF["src/views/query_tab_view.py::rlhf_feedback_requested"]
        ConflictActionEnum["src/services/models/symgraph_models.py::ConflictAction"]
        PushScopeEnum["src/services/models/symgraph_models.py::PushScope"]
        MergePolicyConsts["src/views/symgraph_tab_view.py::MERGE_POLICY_UPSERT"]
        BinaryRevisionClass["src/services/models/symgraph_models.py::BinaryRevision"]
        BinaryUploadResultSHA256["src/services/models/symgraph_models.py::BinaryUploadResult.sha256"]
        ExecuteOnMainThreadFunc["src/ida_compat.py::execute_on_main_thread"]
        ViewLevelImport["src/services/graphrag/structure_extractor.py::ViewLevel"]
        QueryTabViewInput["src/views/query_tab_view.py::QTextEdit"]
        OpenAICodexProvider["src/services/llm_providers/openai_oauth_provider.py"]
        GeminiOAuthProvider["src/services/llm_providers/gemini_oauth_provider.py"]
        OAuthCodexUtils["src/services/llm_providers/oauth_codex_utils.py"]
        DaemonWorkerClass["src/qt_compat.py::DaemonWorker"]
        ProviderTypeEnum["src/services/llm_providers/base_provider.py::ProviderType"]
        DocumentChatTool["src/services/internal_tools.py::DOCUMENT_CHAT_TOOL_NAME"]
        CodexInstructionsApproval["src/services/llm_providers/openai_oauth_provider.py::CODEX_INSTRUCTIONS"]
        TaintFlowsToEdge["src/services/graphrag/models.py::EdgeType.TAINT_FLOWS_TO"]
        CommunityNodeTypes["src/services/graphrag/models.py::NodeType.COMMUNITY"]
        TranscriptService["src/services/streaming/transcript_service.py"]
    end

    IDAssistNL --> IDAssistCode
    SymGraphNL --> SymGraphModels
    SymGraphNL --> SymGraphTabView
    GraphRAGNL --> GraphRAGModels
    GraphRAGNL --> GraphRAGQueryEngine
    GraphRAGNL --> StructureExtractor
    MCPNL --> MCPDependency
    ReActNL --> QueryTabViewReAct
    RLHFNL --> QueryTabViewRLHF
    ConflictActionNL --> ConflictActionEnum
    PushScopeNL --> PushScopeEnum
    MergePolicyNL --> MergePolicyConsts
    BinaryRevisionNL --> BinaryRevisionClass
    FingerprintNL --> BinaryUploadResultSHA256
    ExecuteOnMainThreadNL --> ExecuteOnMainThreadFunc
    ViewLevelNL --> ViewLevelImport
    ContextMacrosNL --> QueryTabViewInput
    ResponsesAPINL --> OpenAICodexProvider
    CodeAssistProxyNL --> GeminiOAuthProvider
    PKCENL --> OAuthCodexUtils
    DaemonWorkerNL --> DaemonWorkerClass
    ProviderTypeNL --> ProviderTypeEnum
    DocumentChatNL --> DocumentChatTool
    ApprovalTierNL --> CodexInstructionsApproval
    TaintAnalysisNL --> TaintFlowsToEdge
    CommunityDetectionNL --> CommunityNodeTypes
    TranscriptNL --> TranscriptService
```
**Diagram 1: Natural Language to Code Entity Mapping**
Sources: [ida-plugin.json:4-7](), [src/services/models/symgraph_models.py:13-19](), [src/services/models/symgraph_models.py:21-24](), [src/views/symgraph_tab_view.py:60-62](), [src/services/models/symgraph_models.py:139-155](), [src/services/models/symgraph_models.py:116-135](), [src/ida_compat.py](), [src/services/graphrag/structure_extractor.py:20-20](), [src/views/query_tab_view.py:1-901](), [src/services/llm_providers/openai_oauth_provider.py:5-23](), [src/services/llm_providers/gemini_oauth_provider.py:7-9](), [src/services/llm_providers/gemini_oauth_provider.py:52-52](), [src/services/llm_providers/openai_oauth_provider.py:19-19](), [src/services/llm_providers/base_provider.py:16-16](), [src/services/internal_tools.py:36-37](), [src/services/internal_tools.py:144-154](), [src/services/llm_providers/openai_oauth_provider.py:102-107](), [src/services/graphrag/models.py:125-125](), [src/services/graphrag/models.py:29-30](), [src/services/graphrag/models.py:34-35](), [src/services/graphrag/models.py:141-147]()

```mermaid
graph TD
    subgraph "IDAssist Core"
        IDA["IDA Pro (Main Thread)"]
        IDAssistPlugin["IDAssistPlugin (Entry Point)"]
        IDAssistForm["IDAssistForm (Dockable Panel)"]
        QueryTabView["QueryTabView (UI)"]
        QueryController["QueryController (Logic)"]
        SettingsService["SettingsService (Config DB)"]
        BinaryContextService["BinaryContextService (IDA Context)"]
        ServiceRegistry["ServiceRegistry"]
    end

    subgraph "LLM Provider Layer"
        BaseLLMProvider["BaseLLMProvider (Abstract)"]
        OpenAICodexProvider["OpenAICodexProvider (OpenAI Responses API)"]
        GeminiOAuthProvider["GeminiOAuthProvider (Gemini Code Assist)"]
        ProviderTypeEnum["ProviderType (Enum)"]
        OAuthWorker["OAuthWorker (Token Refresh)"]
    end

    subgraph "Tooling & Agents"
        InternalTools["Internal IDA Tools (decompile, rename, etc.)"]
        MCPClient["MCP Client (External Tools)"]
        ReActOrchestrator["ReAct Orchestrator (Agent Loop)"]
        ToolApprovalService["Tool Approval Service"]
        StreamingMarkdownBrowser["StreamingMarkdownBrowser (UI)"]
        TranscriptService["TranscriptService (Chat History)"]
    end

    subgraph "GraphRAG Semantic Graph"
        GraphStore["GraphStore (SQLite DB)"]
        StructureExtractor["StructureExtractor (IDA -> Graph)"]
        SemanticExtractor["SemanticExtractor (LLM -> Graph)"]
        GraphRAGQueryEngine["GraphRAGQueryEngine (Graph Query)"]
        TaintAnalyzer["TaintAnalyzer"]
        CommunityDetector["CommunityDetector"]
    end

    subgraph "SymGraph Collaboration"
        SymGraphService["SymGraphService (HTTP Client)"]
        SymGraphController["SymGraphController (Sync Workers)"]
        SymGraphTabView["SymGraphTabView (UI)"]
        ConflictActionEnum["ConflictAction (Enum)"]
        PushScopeEnum["PushScope (Enum)"]
        BinaryRevisionClass["BinaryRevision (Model)"]
    end

    IDA -- "Hooks, UI Integration" --> IDAssistPlugin
    IDAssistPlugin -- "Creates" --> IDAssistForm
    IDAssistForm -- "Contains" --> QueryTabView
    QueryTabView -- "Signals" --> QueryController
    QueryController -- "Uses" --> ServiceRegistry
    ServiceRegistry -- "Provides" --> SettingsService
    ServiceRegistry -- "Provides" --> BinaryContextService

    QueryController -- "Uses" --> BaseLLMProvider
    BaseLLMProvider <|-- OpenAICodexProvider
    BaseLLMProvider <|-- GeminiOAuthProvider
    BaseLLMProvider -- "Uses" --> ProviderTypeEnum
    OpenAICodexProvider -- "Uses" --> OAuthWorker
    GeminiOAuthProvider -- "Uses" --> OAuthWorker

    QueryController -- "Invokes" --> ReActOrchestrator
    ReActOrchestrator -- "Calls" --> InternalTools
    ReActOrchestrator -- "Calls" --> MCPClient
    ReActOrchestrator -- "Checks" --> ToolApprovalService
    QueryTabView -- "Displays" --> StreamingMarkdownBrowser
    StreamingMarkdownBrowser -- "Gets data from" --> TranscriptService

    QueryController -- "Queries" --> GraphRAGQueryEngine
    GraphRAGQueryEngine -- "Accesses" --> GraphStore
    StructureExtractor -- "Populates" --> GraphStore
    SemanticExtractor -- "Enriches" --> GraphStore
    StructureExtractor -- "Uses" --> TaintAnalyzer
    StructureExtractor -- "Uses" --> CommunityDetector

    SymGraphTabView -- "Signals" --> SymGraphController
    SymGraphController -- "Uses" --> SymGraphService
    SymGraphService -- "Handles" --> ConflictActionEnum
    SymGraphService -- "Handles" --> PushScopeEnum
    SymGraphService -- "Returns" --> BinaryRevisionClass
```
**Diagram 2: IDAssist System Overview**
Sources: [ida-plugin.json:4-7](), [src/views/symgraph_tab_view.py:1-1422](), [src/services/models/symgraph_models.py:1-656](), [src/services/graphrag/models.py:1-276](), [src/services/graphrag/query_engine.py:1-374](), [src/services/graphrag/structure_extractor.py:1-533](), [ida-plugin.json:29-29](), [src/views/query_tab_view.py:172-172](), [src/views/query_tab_view.py:89-89](), [src/services/models/symgraph_models.py:13-19](), [src/services/models/symgraph_models.py:21-24](), [src/views/symgraph_tab_view.py:60-62](), [src/services/models/symgraph_models.py:139-155](), [src/services/models/symgraph_models.py:116-135](), [src/ida_compat.py](), [src/services/graphrag/structure_extractor.py:20-20](), [src/views/query_tab_view.py:1-901](), [src/services/llm_providers/openai_oauth_provider.py:5-23](), [src/services/llm_providers/gemini_oauth_provider.py:7-9](), [src/services/llm_providers/gemini_oauth_provider.py:52-52](), [src/services/llm_providers/openai_oauth_provider.py:19-19](), [src/services/llm_providers/base_provider.py:16-16](), [src/services/internal_tools.py:36-37](), [src/services/internal_tools.py:144-154](), [src/services/llm_providers/openai_oauth_provider.py:102-107](), [src/services/graphrag/models.py:125-125](), [src/services/graphrag/models.py:29-30](), [src/services/graphrag/models.py:34-35](), [src/services/graphrag/models.py:141-147]()