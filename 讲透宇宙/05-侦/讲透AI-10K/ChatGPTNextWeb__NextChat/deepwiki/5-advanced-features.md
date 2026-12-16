<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTNextWeb/NextChat · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/upstash/[action]/[...key]/route.ts](app/api/upstash/[action]/[...key]/route.ts)
- [app/api/webdav/[...path]/route.ts](app/api/webdav/[...path]/route.ts)
- [app/components/mask.module.scss](app/components/mask.module.scss)
- [app/components/mask.tsx](app/components/mask.tsx)
- [app/components/mcp-market.module.scss](app/components/mcp-market.module.scss)
- [app/components/mcp-market.tsx](app/components/mcp-market.tsx)
- [app/components/new-chat.module.scss](app/components/new-chat.module.scss)
- [app/components/new-chat.tsx](app/components/new-chat.tsx)
- [app/mcp/actions.ts](app/mcp/actions.ts)
- [app/mcp/client.ts](app/mcp/client.ts)
- [app/mcp/types.ts](app/mcp/types.ts)
- [app/store/mask.ts](app/store/mask.ts)
- [app/store/sync.ts](app/store/sync.ts)
- [app/utils/cloud/upstash.ts](app/utils/cloud/upstash.ts)
- [app/utils/cloud/webdav.ts](app/utils/cloud/webdav.ts)

</details>



## Purpose and Scope

This document describes NextChat's advanced capabilities that extend beyond basic chat functionality. These features enable sophisticated conversation patterns, external tool integration via the Model Context Protocol (MCP), memory management, multimodal interactions, and data synchronization.

**Coverage:**
- **Mask System**: Reusable chat role templates with pre-configured prompts and model settings.
- **MCP & Plugin Integration**: External tool calling and action execution during conversations.
- **Memory & Summarization**: Automatic conversation compression and long-term memory management.
- **Multimodal Features**: Vision model support, text-to-speech, image generation, and real-time audio.
- **Cloud Synchronization**: Cross-device data sync via WebDAV and UpStash Redis.

For basic chat functionality and message handling, see [Chat Interface](#3.3). For configuration of these features, see [Settings UI](#8.3).

---

## Advanced Features Architecture Overview

The following diagram illustrates how advanced features integrate with the core chat system and message assembly process.

```mermaid
graph TB
    subgraph "Chat Lifecycle [app/store/chat.ts]"
        newSession["newSession()<br/>:307-328"]
        onUserInput["onUserInput()<br/>:407-528"]
        getMessagesWithMemory["getMessagesWithMemory()<br/>:542-640"]
        onNewMessage["onNewMessage()<br/>:394-405"]
    end
    
    subgraph "Advanced Features"
        MaskStore["useMaskStore<br/>app/store/mask.ts:49"]
        MCPSystem["MCP Actions<br/>app/mcp/actions.ts"]
        MemorySystem["summarizeSession()<br/>app/store/chat.ts:661"]
        SyncSystem["useSyncStore<br/>app/store/sync.ts:46"]
    end
    
    subgraph "Context Assembly"
        SystemPrompts["DEFAULT_SYSTEM_TEMPLATE"]
        MCPPrompts["getMcpSystemPrompt()<br/>app/store/chat.ts:205"]
        MemoryPrompt["session.memoryPrompt"]
        ContextPrompts["mask.context"]
    end
    
    newSession --> MaskStore
    onUserInput --> getMessagesWithMemory
    
    getMessagesWithMemory --> SystemPrompts
    getMessagesWithMemory --> MCPPrompts
    getMessagesWithMemory --> MemoryPrompt
    getMessagesWithMemory --> ContextPrompts
    
    MCPSystem --> MCPPrompts
    MemorySystem --> MemoryPrompt
    MaskStore --> ContextPrompts
    
    onNewMessage --> MemorySystem
    onNewMessage --> MCPSystem
    
    SyncSystem --> MaskStore
```

**Sources:** [app/store/chat.ts:1-932](), [app/store/mask.ts:1-139](), [app/mcp/actions.ts:1-262](), [app/store/sync.ts:1-150]()

---

## 5.1 Mask System (Role Templates)

The Mask system provides reusable chat personas with pre-configured context prompts, model settings, and visual identities. For details, see [Mask System (Role Templates)](#5.1).

### Mask Data Structure
The `Mask` type [app/store/mask.ts:9-23]() defines the schema for these templates, including `avatar`, `name`, `context` (an array of `ChatMessage`), and `modelConfig`.

### Mask Management
Masks are managed via `useMaskStore` [app/store/mask.ts:49](), which handles CRUD operations and persistence. Built-in masks are sourced from `BUILTIN_MASKS` [app/store/mask.ts:94]().

**Sources:** [app/store/mask.ts:9-138](), [app/components/mask.tsx:16-141]()

---

## 5.2 MCP & Plugin Integration

MCP enables LLMs to invoke external tools during conversations. The system detects tool invocation requests, executes them server-side, and feeds results back into the chat context. For details, see [MCP & Plugin Integration](#5.2).

### MCP System Architecture
The integration relies on a client-server architecture where the frontend communicates with MCP servers via server actions.

```mermaid
graph LR
    subgraph "Frontend [app/components/mcp-market.tsx]"
        UI["McpMarketPage"]
        Actions["mcp/actions.ts"]
    end
    
    subgraph "Backend [app/mcp/]"
        Client["mcp/client.ts<br/>StdioClientTransport"]
        Config["mcp_config.json"]
        Process["External MCP Server<br/>(Node/Python/etc)"]
    end
    
    UI --> Actions
    Actions --> Client
    Client --> Process
    Actions -.-> Config
```

**Key Entities:**
- `createClient`: Initializes a connection using `StdioClientTransport` [app/mcp/client.ts:9-39]().
- `initializeMcpSystem`: Loads configurations from `mcp_config.json` and starts active clients [app/mcp/actions.ts:142-161]().
- `McpMarketPage`: Provides the UI for managing server status and configuration [app/components/mcp-market.tsx:43]().

**Sources:** [app/mcp/actions.ts:1-262](), [app/mcp/client.ts:1-56](), [app/components/mcp-market.tsx:1-180]()

---

## 5.3 Memory & Summarization

NextChat manages long-term context through an automatic summarization system. When a conversation exceeds the `compressMessageLengthThreshold`, the system generates a `memoryPrompt`. For details, see [Memory & Summarization](#5.3).

### Summarization Logic
- **Trigger**: `summarizeSession()` [app/store/chat.ts:661]() checks if the estimated token count [app/store/chat.ts:154]() exceeds the limit.
- **Model Selection**: `getSummarizeModel()` [app/store/chat.ts:122]() selects an efficient model (e.g., `gpt-4o-mini`) for the task.
- **Injection**: The resulting summary is injected into the request context via `getMessagesWithMemory()` [app/store/chat.ts:542]().

**Sources:** [app/store/chat.ts:122-154](), [app/store/chat.ts:661-797]()

---

## 5.4 Multimodal Features (Vision, Voice, Images)

NextChat supports image uploads for vision models, text-to-speech (TTS), and real-time audio. For details, see [Multimodal Features (Vision, Voice, Images)](#5.4).

- **Vision**: Detected via `isVisionModel` [app/constant.ts:331](). Images are attached as `MultimodalContent` [app/store/chat.ts:420]().
- **TTS**: Supports OpenAI and Edge engines [app/store/config.ts:86-93]().
- **Real-time**: Configured via `realtimeConfig` [app/store/config.ts:95-106]() for low-latency voice interaction.

**Sources:** [app/store/config.ts:86-106](), [app/store/chat.ts:420-428]()

---

## 5.5 Cloud Synchronization

Users can synchronize their sessions, masks, and settings across devices using WebDAV or UpStash Redis. For details, see [Cloud Synchronization](#5.5).

### Sync Clients
The `useSyncStore` [app/store/sync.ts:46]() utilizes specialized clients for different providers:
- **WebDAV**: `createWebDavClient` [app/utils/cloud/webdav.ts:7]() handles file-based sync via the `/api/webdav/` proxy [app/api/webdav/[...path]/route.ts:20]().
- **UpStash**: `createUpstashClient` [app/utils/cloud/upstash.ts:8]() manages data as Redis chunks to bypass request size limits [app/utils/cloud/upstash.ts:67-76]().

```mermaid
graph TD
    subgraph "Sync Store [app/store/sync.ts]"
        Sync["sync() :91"]
        GetClient["getClient() :85"]
    end
    
    subgraph "Providers [app/utils/cloud/]"
        WD["webdav.ts"]
        US["upstash.ts"]
    end
    
    subgraph "Server Proxy"
        WDP["api/webdav/route.ts"]
        USP["api/upstash/route.ts"]
    end
    
    Sync --> GetClient
    GetClient --> WD
    GetClient --> US
    WD --> WDP
    US --> USP
```

**Sources:** [app/store/sync.ts:46-150](), [app/utils/cloud/webdav.ts:1-97](), [app/utils/cloud/upstash.ts:1-110](), [app/api/webdav/[...path]/route.ts:1-168]()

---

