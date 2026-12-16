<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 7 Chat System · fetched 2026-11-16 -->

# Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/__tests__/models/workspace.test.js](server/__tests__/models/workspace.test.js)
- [server/__tests__/utils/chats/embed.test.js](server/__tests__/utils/chats/embed.test.js)
- [server/models/workspace.js](server/models/workspace.js)
- [server/models/workspaceChats.js](server/models/workspaceChats.js)
- [server/prisma/schema.prisma](server/prisma/schema.prisma)
- [server/utils/chats/embed.js](server/utils/chats/embed.js)
- [server/utils/chats/index.js](server/utils/chats/index.js)
- [server/utils/chats/openaiCompatible.js](server/utils/chats/openaiCompatible.js)
- [server/utils/chats/stream.js](server/utils/chats/stream.js)
- [server/utils/telegramBot/chat/stream.js](server/utils/telegramBot/chat/stream.js)

</details>



The Chat System is the core conversational interface in AnythingLLM, responsible for processing user messages, assembling contextual information through RAG (Retrieval-Augmented Generation), streaming responses from LLM providers, and persisting chat history. This system handles workspace chats, embedded chat widgets, and specialized integrations like Telegram.

For information about agent-based interactions, see [Agent System](#7.6). For configuration of LLM providers and models, see [LLM Provider System](#5). For vector database operations and similarity search, see [Vector Database System](#6).

## Chat Architecture Overview

The chat system operates on a streaming architecture where user messages flow through several processing stages before responses are generated and persisted. The system supports multiple conversation contexts including workspace-level chats, thread-scoped conversations, and embedded widget sessions.

### High-Level Chat Flow

```mermaid
graph TD
    UserMessage["User Message Input"]
    CommandCheck["grepCommand()<br/>Slash Command Processing"]
    AgentCheck["grepAgents()<br/>Agent Invocation Check"]
    LLMConnectorResolution["resolveLLMConnector()<br/>Model Routing"]
    ContextAssembly["Context Assembly Pipeline"]
    VectorSearch["performSimilaritySearch()<br/>Vector Database Query"]
    PinnedDocs["DocumentManager.pinnedDocs()<br/>Pinned Documents"]
    ParsedFiles["WorkspaceParsedFiles.getContextFiles()<br/>Parsed File Context"]
    ChatHistory["recentChatHistory()<br/>Conversation History"]
    CompressMessages["LLMConnector.compressMessages()<br/>Prompt Assembly"]
    StreamResponse["streamGetChatCompletion()<br/>LLM Response Stream"]
    PersistChat["WorkspaceChats.new()<br/>Database Persistence"]

    UserMessage --> CommandCheck
    CommandCheck --> AgentCheck
    AgentCheck -- No Agent --> LLMConnectorResolution
    LLMConnectorResolution --> ContextAssembly

    ContextAssembly --> PinnedDocs
    ContextAssembly --> VectorSearch
    ContextAssembly --> ParsedFiles
    ContextAssembly --> ChatHistory

    PinnedDocs --> CompressMessages
    VectorSearch --> CompressMessages
    ParsedFiles --> CompressMessages
    ChatHistory --> CompressMessages

    CompressMessages --> StreamResponse
    StreamResponse --> PersistChat
```

**Sources:** [server/utils/chats/stream.js:1-224]()

### Chat Modes

The system supports three distinct chat modes configured at the workspace level:

| Mode | Behavior | Refusal Handling | Use Case |
|------|----------|------------------|----------|
| `chat` | Conversational mode with RAG enhancement | Allows general knowledge responses | General Q&A, conversational AI |
| `query` | Strict retrieval-only mode | Refuses to answer without context | Document-specific queries |
| `automatic` | System-decided mode | Varies based on input | Agent-aware default |

In `query` mode, if no relevant context is found from vector search, pinned documents, or parsed files, the system returns a refusal response (`queryRefusalResponse`) instead of allowing the LLM to use general knowledge. [server/utils/chats/stream.js:111-115]()

**Sources:** [server/utils/chats/stream.js:22-22](), [server/utils/chats/stream.js:109-138](), [server/models/workspace.js:36-36](), [server/models/workspace.js:96-100]()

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

**Sources:** [server/prisma/schema.prisma:121-152](), [server/prisma/schema.prisma:154-168](), [server/prisma/schema.prisma:179-204]()

## Chat Streaming Engine

The primary entry point for workspace chats is the `streamChatWithWorkspace` function, which orchestrates the entire chat pipeline from message processing to response streaming. For details, see [Chat Streaming Engine](#7.2).

### Function Signature and Flow

```mermaid
sequenceDiagram
    participant API as "API Endpoint"
    participant Stream as "streamChatWithWorkspace()"
    participant Commands as "grepCommand()"
    participant Agents as "grepAgents()"
    participant LLMConnector as "resolveLLMConnector()"
    participant Context as "Context Assembly"
    participant LLM as "LLMConnector"
    participant DB as "WorkspaceChats"

    API->>Stream: POST /workspace/:slug/stream-chat
    Stream->>Commands: Check for slash commands
    Commands-->>Stream: Updated message
    Stream->>Agents: Check for @agent invocation

    alt Agent Invoked
        Agents-->>API: Stream agent thoughts
    else Regular Chat
        Stream->>LLMConnector: resolveLLMConnector()
        LLMConnector-->>Stream: LLMConnector instance, routingMetadata, prefetchedContext
        Stream->>Context: Assemble context sources
        Context-->>Stream: contextTexts, sources
        Stream->>LLM: compressMessages()
        LLM-->>Stream: messages array
        Stream->>LLM: streamGetChatCompletion()

        loop Streaming Response
            LLM-->>API: writeResponseChunk()
        end

        Stream->>DB: WorkspaceChats.new()
        DB-->>Stream: chat record
        Stream-->>API: finalizeResponseStream
    end
```

**Sources:** [server/utils/chats/stream.js:24-33]()

### Core Parameters

The `streamChatWithWorkspace` function accepts the following parameters:

- `response`: HTTP response object for streaming chunks
- `workspace`: Workspace object with configuration (chatProvider, chatModel, chatMode, etc.)
- `message`: User's input message string
- `chatMode`: Either `"chat"`, `"query"`, or `"automatic"`
- `user`: User object (null for API calls)
- `thread`: WorkspaceThread object (null for default workspace chat)
- `attachments`: Array of attachment objects for parsed files

**Sources:** [server/utils/chats/stream.js:24-31]()

### Slash Command Processing

Before any chat processing occurs, the system checks for slash commands using `grepCommand()`. This function:

1.  Checks for built-in commands like `/reset` or `/img` defined in `VALID_COMMANDS` [server/utils/chats/index.js:9-12]()
2.  Queries user-specific slash command presets from `SlashCommandPresets` [server/utils/chats/index.js:25-25]()
3.  Replaces command patterns with their corresponding prompt expansions [server/utils/chats/index.js:43-52]()
4.  Returns the updated message or command identifier

**Sources:** [server/utils/chats/index.js:25-55](), [server/utils/chats/stream.js:38-38]()

## Context Assembly and RAG

Context assembly gathers relevant information from multiple sources to provide the LLM with comprehensive context. For details, see [Context Assembly and RAG](#7.3).

### Source Processing Order

1.  **Pinned Documents**: Retrieved via `DocumentManager.pinnedDocs()`. Full content added to `contextTexts` array. [server/utils/chats/stream.js:159-174]()
2.  **Parsed Files**: Retrieved via `WorkspaceParsedFiles.getContextFiles(workspace, thread, user)`. [server/utils/chats/stream.js:177-192]()
3.  **Vector Similarity Search**: Executed only if namespace has embeddings. Supports optional reranking. [server/utils/chats/stream.js:194-204]()
4.  **Historical Context Backfill**: Uses `fillSourceWindow()` to backfill context from previous chat interactions to maintain conversational continuity. [server/utils/chats/stream.js:223-224]()

**Sources:** [server/utils/chats/stream.js:143-224]()

### Chat History Retrieval

The `recentChatHistory()` function retrieves conversation history from the `workspace_chats` table, filtered by workspace, user, and thread, and converts it into a prompt-ready format using `convertToPromptHistory`. [server/utils/chats/index.js:103-103]()

**Sources:** [server/utils/chats/index.js:83-104]()

## Frontend Chat Interface

The frontend provides a rich, event-driven interface for interacting with the LLM. For details, see [Frontend Chat Interface](#7.4).

### Prompt Input Handling
The `PromptInput` component manages user input, slash command suggestions, and file attachments. It uses a custom event `PROMPT_INPUT_EVENT` to update the text state without triggering excessive re-renders.

### Message Rendering
Messages are rendered through `ChatHistory`, which handles different message types including text, image generation, and thought chains. For details, see [Message Rendering](#7.5).

## Integration Architectures

### Developer API
The `chatSync` function provides synchronous chat capabilities for external integrations, including support for document attachments and agent invocations over REST. [server/utils/chats/openaiCompatible.js:12-19]()

### Embedded Chat Widgets
The `streamChatWithForEmbed` function handles public-facing chat widgets. It enforces strict session management and supports runtime configuration overrides. For details, see [Embedded Chat Widgets](#7.7).

### Text-to-Speech and Telegram Integration
The `streamResponse` function in `server/utils/telegramBot/chat/stream.js` handles chat interactions for Telegram bots, integrating the core chat pipeline with Telegram's messaging capabilities, including voice responses. It also checks for agentic conversations within the chat history to determine if an agent invocation is needed. For details, see [Text-to-Speech and Telegram Integration](#7.9).

**Sources:** [server/utils/telegramBot/chat/stream.js:56-64](), [server/utils/telegramBot/chat/stream.js:78-95]()

### Memory System
AnythingLLM features a long-term memory system that injects relevant memories into the system prompt via `promptWithMemories`. For details, see [Memory System](#7.10). [server/utils/chats/index.js:137-143]()

## Performance and Persistence

After successful response generation, the chat is persisted via `WorkspaceChats.new()`. This includes the prompt, the full text response, sources used for RAG, and performance metrics such as token usage and timing. [server/utils/chats/stream.js:291-303]()

**Sources:** [server/utils/chats/stream.js:291-303](), [server/models/workspaceChats.js:5-31]()

---

