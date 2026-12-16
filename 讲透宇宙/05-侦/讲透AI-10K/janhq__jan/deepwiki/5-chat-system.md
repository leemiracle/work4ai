<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 5 Chat System · fetched 2026-11-19 -->

# Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web-app/src/containers/ChatInput.tsx](web-app/src/containers/ChatInput.tsx)
- [web-app/src/containers/MessageItem.tsx](web-app/src/containers/MessageItem.tsx)
- [web-app/src/containers/TokenSpeedIndicator.tsx](web-app/src/containers/TokenSpeedIndicator.tsx)
- [web-app/src/containers/__tests__/ChatInput.test.tsx](web-app/src/containers/__tests__/ChatInput.test.tsx)
- [web-app/src/containers/__tests__/MessageItem.test.tsx](web-app/src/containers/__tests__/MessageItem.test.tsx)
- [web-app/src/hooks/use-chat.ts](web-app/src/hooks/use-chat.ts)
- [web-app/src/hooks/useAppState.ts](web-app/src/hooks/useAppState.ts)
- [web-app/src/lib/__tests__/messages.test.ts](web-app/src/lib/__tests__/messages.test.ts)
- [web-app/src/lib/__tests__/stopped-tool-calls.test.ts](web-app/src/lib/__tests__/stopped-tool-calls.test.ts)
- [web-app/src/lib/completion.ts](web-app/src/lib/completion.ts)
- [web-app/src/lib/custom-chat-transport.ts](web-app/src/lib/custom-chat-transport.ts)
- [web-app/src/lib/messages.ts](web-app/src/lib/messages.ts)
- [web-app/src/lib/stopped-tool-calls.ts](web-app/src/lib/stopped-tool-calls.ts)
- [web-app/src/routes/threads/$threadId.tsx](web-app/src/routes/threads/$threadId.tsx)
- [web-app/src/routes/threads/__tests__/$threadId.test.tsx](web-app/src/routes/threads/__tests__/$threadId.test.tsx)
- [web-app/src/services/mcp/tauri.ts](web-app/src/services/mcp/tauri.ts)
- [web-app/src/services/mcp/types.ts](web-app/src/services/mcp/types.ts)

</details>





## Purpose and Scope

The Chat System implements Jan's conversational interface, handling all aspects of user-AI interaction from input capture through message processing to response rendering. This system manages the full lifecycle of conversations, including message creation, streaming responses, tool call execution, and attachment handling.

This document covers the core chat infrastructure and message flow. For details on specific subsystems:
- Message rendering and UI components: see [Chat Interface](#5.1)
- Message processing and formatting: see [Message Processing](#5.2)
- Thread and project organization: see [Thread and Project Management](#5.3)
- Assistant configuration and migration: see [Assistant System](#5.4)
- Tool call execution (MCP and RAG): see [Tool System](#5.5)

**Sources:**
- [web-app/src/containers/ChatInput.tsx:131-184]()
- [web-app/src/routes/threads/$threadId.tsx:117-154]()
- [web-app/src/lib/completion.ts:20-117]()

## System Architecture

The chat system integrates the Vercel AI SDK with Jan's custom transport layer (`CustomChatTransport`), following a unidirectional data flow. The `ThreadDetail` route serves as the primary orchestrator, managing the lifecycle of the `useChat` hook and message persistence.

### Natural Language to Code Entity Mapping

This diagram maps user-facing chat concepts to their corresponding technical implementations and file locations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg[""User Message""]
        AIResp[""AI Response""]
        Attach[""File Attachment""]
        ToolCall[""Tool Execution""]
    end

    subgraph "Code Entity Space"
        TM["ThreadMessage<br/>(@janhq/core)"]
        UI["UIMessage<br/>(@ai-sdk/react)"]
        CI["ChatInput.tsx"]
        TD["$threadId.tsx"]
        MH["useMessages Store"]
    end

    UserMsg -->|"Captured by"| CI
    CI -->|"Processes via"| TM
    TM -->|"Stored in"| MH
    AIResp -->|"Rendered by"| TD
    TD -->|"Converts to"| UI
    Attach -->|"Handled by"| TM
    ToolCall -->|"Tracked in"| UI
```

**Sources:**
- [web-app/src/lib/messages.ts:17-36]()
- [web-app/src/lib/completion.ts:20-25]()
- [web-app/src/routes/threads/$threadId.tsx:32-41]()

### Messaging Flow Diagram

The following diagram illustrates the flow of data from the UI to the inference engine and back to the user interface.

```mermaid
graph TB
    subgraph "Input Layer"
        ChatInput["ChatInput.tsx"]
        newUserThreadContent["newUserThreadContent()"]
    end
    
    subgraph "State & SDK Layer"
        useChat["useChat hook"]
        useChatSessions["chat-session-store.ts"]
        useMessages["useMessages.ts"]
    end
    
    subgraph "Transport Layer"
        CustomChatTransport["custom-chat-transport.ts"]
        ServiceHub["ServiceHub"]
    end
    
    subgraph "Display Layer"
        MessageItem["MessageItem.tsx"]
        RenderMarkdown["RenderMarkdown.tsx"]
    end
    
    ChatInput -->|"text + files"| newUserThreadContent
    newUserThreadContent -->|"ThreadMessage"| useMessages
    useMessages -->|"sync"| useChat
    useChat -->|"request"| CustomChatTransport
    CustomChatTransport -->|"inference"| ServiceHub
    ServiceHub -->|"stream"| CustomChatTransport
    CustomChatTransport -->|"UIMessage parts"| useChat
    useChat -->|"render"| MessageItem
    MessageItem --> RenderMarkdown
```

**Sources:**
- [web-app/src/routes/threads/$threadId.tsx:1-50]()
- [web-app/src/lib/completion.ts:20-117]()
- [web-app/src/lib/messages.ts:17-133]()

## Thread and Message Structure

### Thread Model

Threads are the top-level organizational unit for conversations. The `useThreads` store manages their state and persistence.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier (ULID) |
| `title` | `string` | Thread display name |
| `model` | `ThreadModel` | Associated model (id + provider) [web-app/src/routes/threads/$threadId.tsx:32-34]() |
| `metadata` | `object` | Project associations, favorites, and assistant overrides |

The `TEMPORARY_CHAT_ID` constant identifies threads that bypass storage persistence, such as those on temporary screens [web-app/src/containers/ChatInput.tsx:64-68]().

**Sources:**
- [web-app/src/routes/threads/$threadId.tsx:26-37]()
- [web-app/src/containers/ChatInput.tsx:64-68]()

### Message Structure

Messages follow the `ThreadMessage` format from `@janhq/core` for storage and the AI SDK's `UIMessage` format for the UI layer [web-app/src/lib/completion.ts:97-116](), [web-app/src/lib/messages.ts:17-20]()].

**ThreadMessage (Storage)** [web-app/src/lib/completion.ts:97-116]():
*   **Role**: `ChatCompletionRole` (User, Assistant, System).
*   **Content**: Array of content parts (Text, Image, InputAudio, InputVideo).
*   **Metadata**: Stores `tool_calls` and `inline_file_contents`.

**UIMessage (UI)** [web-app/src/lib/messages.ts:17-33]():
*   **Parts**: Array of specialized parts including `text`, `reasoning`, `file`, and tool calls/results.
*   **Status**: Managed by the AI SDK (streaming, ready).

**Sources:**
- [web-app/src/lib/completion.ts:97-116]()
- [web-app/src/lib/messages.ts:17-133]()

## Message Processing Pipeline

### Message Conversion

The system utilizes utility functions to bridge the gap between persistent storage and the active UI state.

- **UIMessage to ThreadMessage**: `convertUIMessageToThreadMessage` extracts text, reasoning (wrapped in `<think>` tags), and tool calls from the SDK's ephemeral state for storage [web-app/src/lib/messages.ts:17-133]().
- **ThreadMessage to UIMessage**: `convertThreadMessagesToUIMessages` performs the inverse, mapping stored content parts back to the `parts` array used by the AI SDK for rendering [web-app/src/routes/threads/$threadId.tsx:36-41]().

**Sources:**
- [web-app/src/lib/messages.ts:17-133]()
- [web-app/src/routes/threads/$threadId.tsx:36-41]()

### Reasoning and Thinking Budget

Jan supports specialized reasoning or thinking modes for compatible models.

- **Thinking Budget**: `THINKING_BUDGET_LEVELS` defines symbolic levels that map to specific token constraints [web-app/src/containers/ChatInput.tsx:50-55]().
- **Parsing**: The `parseReasoning` utility splits raw model output into `reasoningSegment` (content within `<think>` tags) and `textSegment` [web-app/src/lib/messages.ts:170-191]().

**Sources:**
- [web-app/src/containers/ChatInput.tsx:50-55]()
- [web-app/src/lib/messages.ts:170-191]()

## Input and Display

### ChatInput Component

The `ChatInput` component ([web-app/src/containers/ChatInput.tsx:1-184]()) is the primary entry point for user interaction.

- **Multimodal Support**: Handles image, audio, and video attachments via specialized helper factories (`createImageAttachment`, `createAudioAttachment`, etc.) [web-app/src/containers/ChatInput.tsx:100-105]().
- **Queue Management**: Integrates with `useMessageQueue` for message queuing during active turns [web-app/src/containers/ChatInput.tsx:42-43]().

**Sources:**
- [web-app/src/containers/ChatInput.tsx:42-105]()
- [web-app/src/lib/completion.ts:20-95]()

### Message Rendering

Messages are rendered via the `MessageItem` component, which handles complex content types and tool workflows.

- **Token Speed Indicators**: `TokenSpeedIndicator` displays generation throughput and timing statistics [web-app/src/containers/MessageItem.tsx:34](), [web-app/src/containers/TokenSpeedIndicator.tsx:29-68]().
- **Version Branching**: `MessageItem` supports switching between sibling message versions when conversations branch [web-app/src/containers/MessageItem.tsx:65-66]().

**Sources:**
- [web-app/src/containers/MessageItem.tsx:47-94]()
- [web-app/src/containers/TokenSpeedIndicator.tsx:29-106]()

## Project and Thread Management

Jan organizes conversations into threads and project containers.

- **ThreadDetail Route**: Manages active conversations, tool approval promises, and context overflow error handling [web-app/src/routes/threads/$threadId.tsx:1-116]().
- **Chat Shell & Sessions**: The `useChat` hook wraps `useChatSDK` and coordinates state with `chat-session-store.ts` [web-app/src/hooks/use-chat.ts:30-51]().

**Sources:**
- [web-app/src/routes/threads/$threadId.tsx:1-116]()
- [web-app/src/hooks/use-chat.ts:30-51]()

---

