<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 7 Chat System · fetched 2026-11-19 -->

# Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/__tests__/models/workspace.test.js](server/__tests__/models/workspace.test.js)
- [server/__tests__/utils/chats/embed.test.js](server/__tests__/utils/chats/embed.test.js)
- [server/models/workspace.js](server/models/workspace.js)
- [server/prisma/schema.prisma](server/prisma/schema.prisma)
- [server/utils/chats/embed.js](server/utils/chats/embed.js)
- [server/utils/chats/index.js](server/utils/chats/index.js)
- [server/utils/chats/stream.js](server/utils/chats/stream.js)

</details>



The Chat System is the core conversational interface in AnythingLLM, responsible for processing user messages, assembling contextual information through RAG (Retrieval-Augmented Generation), streaming responses from LLM providers, and persisting chat history. This system handles workspace chats, embedded chat widgets, and specialized integrations like Telegram.

For information about agent-based interactions, see [Agent System](#7.6). For configuration of LLM providers and models, see [LLM Provider System](#5). For vector database operations and similarity search, see [Vector Database System](#6).

## Chat Architecture Overview

The chat system operates on a streaming architecture where user messages flow through several processing stages before responses are generated and persisted. The system supports multiple conversation contexts including workspace-level chats, thread-scoped conversations, and embedded widget sessions. For details, see [Chat Architecture Overview](#7.1).

### Code Entity to System Flow Mapping

```mermaid
graph TD
    UserMessage["User Message Input"] --> GrepCmd["grepCommand()<br/>server/utils/chats/index.js"]
    GrepCmd --> GrepAgents["grepAgents()<br/>server/utils/chats/agents.js"]
    GrepAgents -- "Regular Chat" --> ResolveLLM["resolveLLMConnector()<br/>server/utils/helpers"]
    ResolveLLM --> ContextAssembly["Context Assembly Pipeline<br/>server/utils/chats/stream.js"]
    ContextAssembly --> VectorSearch["performSimilaritySearch()<br/>VectorDb Class"]
    ContextAssembly --> PinnedDocs["DocumentManager.pinnedDocs()<br/>server/utils/DocumentManager.js"]
    ContextAssembly --> ChatHistory["recentChatHistory()<br/>server/utils/chats/index.js"]
    VectorSearch --> StreamCompletion["streamGetChatCompletion()<br/>LLMConnector"]
    PinnedDocs --> StreamCompletion
    ChatHistory --> StreamCompletion
    StreamCompletion --> Persist["WorkspaceChats.new()<br/>server/models/workspaceChats.js"]
```
Sources: [server/utils/chats/stream.js:1-224](), [server/utils/chats/index.js:25-42](), [server/models/workspaceChats.js:5-31]()

### Chat Modes

The system supports three distinct chat modes configured at the workspace level:

| Mode | Behavior | Refusal Handling | Use Case |
|------|----------|------------------|----------|
| `chat` | Conversational mode with RAG enhancement | Allows general knowledge responses | General Q&A, conversational AI |
| `query` | Strict retrieval-only mode | Refuses to answer without context | Document-specific queries |
| `automatic` | System-decided mode | Varies based on input | Agent-aware default |

In `query` mode, if no relevant context is found from vector search, pinned documents, or parsed files, the system returns a refusal response (`queryRefusalResponse`) instead of allowing the LLM to use general knowledge [server/utils/chats/stream.js:111-115]().

Sources: [server/utils/chats/stream.js:22-22](), [server/utils/chats/stream.js:109-138](), [server/models/workspace.js:36-36](), [server/models/workspace.js:96-100]()

### Database Schema

```mermaid
erDiagram
    workspaces ||--o{ workspace_chats : "has"
    workspaces ||--o{ workspace_threads : "has"
    users ||--o{ workspace_chats : "creates"

    workspace_chats {
        int id PK
        int workspaceId FK
        string prompt
        string response
        boolean include
        int user_id FK
        int thread_id FK
        string api_session_id
        datetime createdAt
        boolean feedbackScore
    }

    workspaces {
        int id PK
        string slug UK
        string chatMode
        string chatProvider
        string chatModel
        float openAiTemp
        int openAiHistory
        string openAiPrompt
        float similarityThreshold
        int topN
        string queryRefusalResponse
        string vectorSearchMode
    }

    workspace_threads {
        int id PK
        string slug UK
        int workspace_id FK
        int user_id FK
    }
```
Sources: [server/prisma/schema.prisma:121-152](), [server/prisma/schema.prisma:154-168](), [server/prisma/schema.prisma:179-204]()

---

## Chat Streaming Engine

The primary entry point for workspace chats is the `streamChatWithWorkspace` function defined in `server/utils/chats/stream.js`, which orchestrates the entire chat pipeline from message processing to response streaming. For details, see [Chat Streaming Engine](#7.2).

### Execution Flow and Routing

```mermaid
sequenceDiagram
    participant API as "API / Route"
    participant Stream as "streamChatWithWorkspace()<br/>server/utils/chats/stream.js"
    participant Commands as "grepCommand()<br/>server/utils/chats/index.js"
    participant Agents as "grepAgents()<br/>server/utils/chats/agents.js"
    participant LLMConnector as "resolveLLMConnector()"
    participant LLM as "LLMConnector"
    participant DB as "WorkspaceChats"

    API->>Stream: streamChatWithWorkspace(response, workspace, message, ...)
    Stream->>Commands: grepCommand(message, user)
    Commands-->>Stream: updatedMessage
    Stream->>Agents: grepAgents(...)

    alt Agent Invoked
        Agents-->>API: Stream agent execution thoughts
    else Standard Chat
        Stream->>LLMConnector: resolveLLMConnector(...)
        LLMConnector-->>Stream: LLMConnector, routingMetadata, prefetchedContext
        Stream->>LLM: streamGetChatCompletion()
        loop Streaming Response
            LLM-->>API: writeResponseChunk(response, chunk)
        end
        Stream->>DB: WorkspaceChats.new(...)
        DB-->>Stream: Persisted record
    end
```
Sources: [server/utils/chats/stream.js:24-65]()

---

## Context Assembly and RAG

Context assembly gathers relevant information from multiple sources to provide the LLM with comprehensive context. For details, see [Context Assembly and RAG](#7.3).

- **Pinned Documents**: Retrieved via `DocumentManager.pinnedDocs()`, adding full content to `contextTexts` [server/utils/chats/stream.js:159-174]().
- **Parsed Files**: Retrieved via `WorkspaceParsedFiles.getContextFiles()` [server/utils/chats/stream.js:177-192]().
- **Vector Similarity Search**: Executed via `VectorDb.performSimilaritySearch()` when embeddings exist [server/utils/chats/stream.js:194-204]().
- **Historical Context Backfill**: Managed using `fillSourceWindow()` to backfill context from prior chat turns [server/utils/chats/stream.js:223-224]().

Sources: [server/utils/chats/stream.js:143-224](), [server/utils/chats/index.js:90-111]()

---

## Frontend Chat Interface

The frontend provides a rich, event-driven interface for interacting with the LLM, managing prompt composition, tools menus, attachments, and speech-to-text input. For details, see [Frontend Chat Interface](#7.4).

Sources: Frontend component architecture.

---

## Message Rendering

Messages are rendered via dedicated components like `ChatHistory`, `HistoricalMessage`, and `PromptReply`, supporting markdown, KaTeX, charts, thought chains, and citations. For details, see [Message Rendering](#7.5).

Sources: Frontend component rendering tree.

---

## Agent System

The Agent System manages autonomous multi-step reasoning, tool execution, and framework orchestration via `AgentHandler` and AIbitat. For details, see [Agent System](#7.6).
- **Built-in Agent Skills**: See [Built-in Agent Skills](#7.6.1).
- **MCP Servers and Imported Skills**: See [MCP Servers and Imported Skills](#7.6.2).

Sources: [server/utils/chats/stream.js:55-64]()

---

## Embedded Chat Widgets

Embedded chat widgets are managed via `streamChatWithForEmbed` in `server/utils/chats/embed.js`, enforcing strict session management, message limits, and configuration overrides. For details, see [Embedded Chat Widgets](#7.7).

```mermaid
graph TD
    EmbedRequest["Embed Chat Request"] --> EmbedFunction["streamChatWithForEmbed()<br/>server/utils/chats/embed.js"]
    EmbedFunction --> EmbedResolvers["resolveLLMConnectorForEmbed()"]
    EmbedFunction --> EmbedVector["VectorDb.performSimilaritySearch()"]
    EmbedFunction --> EmbedFill["fillSourceWindow()"]
    EmbedFunction --> EmbedPersist["EmbedChats.new()<br/>server/models/embedChats.js"]
```
Sources: [server/utils/chats/embed.js:13-185](), [server/__tests__/utils/chats/embed.test.js:27-144]()

---

## Agent Builder and Flows

The visual agent flow builder allows composing workflows with API calls, LLM instructions, and web scraping through the `AgentFlows` execution system. For details, see [Agent Builder and Flows](#7.8).

Sources: AgentFlows architecture.

---

## Text-to-Speech and Telegram Integration

This subsystem handles multi-channel response streaming, STT/transcription, TTS providers (OpenAI, ElevenLabs, Piper), and Telegram bot integrations. For details, see [Text-to-Speech and Telegram Integration](#7.9).

Sources: Telegram bot chat stream implementations.

---

## Memory System

The long-term memory subsystem manages persistent agent and user memories, injecting them into prompts via `promptWithMemories` and maintaining background extraction tasks. For details, see [Memory System](#7.10).

Sources: [server/utils/chats/index.js:129-151]()

---

