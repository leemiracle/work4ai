<!-- source: DeepWiki mcp.deepwiki.com · repo chatboxai/chatbox · page 6 Session and Message Management · fetched 2026-11-19 -->

# Session and Message Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/renderer/packages/model-calls/stream-text.ts](src/renderer/packages/model-calls/stream-text.ts)
- [src/renderer/packages/model-calls/toolsets/file.ts](src/renderer/packages/model-calls/toolsets/file.ts)
- [src/renderer/packages/model-calls/toolsets/knowledge-base.ts](src/renderer/packages/model-calls/toolsets/knowledge-base.ts)
- [src/renderer/stores/chatStore.ts](src/renderer/stores/chatStore.ts)
- [src/renderer/stores/session/generation.ts](src/renderer/stores/session/generation.ts)
- [src/renderer/stores/session/stream-chunk-processor.test.ts](src/renderer/stores/session/stream-chunk-processor.test.ts)
- [src/renderer/stores/session/stream-chunk-processor.ts](src/renderer/stores/session/stream-chunk-processor.ts)
- [src/renderer/stores/sessionActions.ts](src/renderer/stores/sessionActions.ts)
- [src/shared/models/abstract-ai-sdk.ts](src/shared/models/abstract-ai-sdk.ts)
- [src/shared/models/types.ts](src/shared/models/types.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



This document provides a high-level overview of how Chatbox manages conversations, messages, and threads. It describes the core data structures and the orchestration of session lifecycles, message processing, and context handling.

For deep technical details on specific subsystems, refer to the child pages linked in each section.

## 6.1 Session Lifecycle and Data Structure
A `Session` is the primary container for a conversation. It holds metadata, configuration, and the history of messages and threads. The system supports different session types, primarily `chat` and `picture` (image generation) [src/shared/types.ts:24-29]().

*   **Structure**: Sessions include unique IDs, specialized `SessionSettings`, and a collection of `SessionThread` objects for history [src/shared/types/session.ts:51-78]().
*   **Creation**: New sessions are initialized via `createSession` with platform-aware defaults and settings inherited from the last used model [src/renderer/stores/chatStore.ts:131-141]().
*   **Persistence**: Sessions are managed via `chatStore.ts` and persisted to local storage using `StorageKeyGenerator.session(id)` [src/renderer/stores/chatStore.ts:91-105]().

For details, see [Session Lifecycle and Data Structure](#6.1).

## 6.2 Message Processing and Content Handling
Messages are the building blocks of a session. Chatbox uses a sophisticated `ContentPart` architecture to handle multimodal data and tool interactions within a single message [src/shared/types.ts:31-38]().

*   **ContentParts**: Messages are composed of an array of parts, including `text`, `image`, `tool-call`, and `reasoning` [src/shared/types/session.ts:85-136]().
*   **Pipeline**: When a message is generated, it passes through `streamText`, which handles OCR for images [src/renderer/packages/model-calls/stream-text.ts:92-120](), system prompt injection [src/renderer/packages/model-calls/stream-text.ts:178-184](), and toolset instructions for Knowledge Base or Web Search [src/renderer/packages/model-calls/stream-text.ts:158-176]().
*   **Streaming**: The `processStreamChunk` function handles real-time updates for text and reasoning deltas, tool results, and file chunks [src/renderer/stores/session/stream-chunk-processor.ts:40-152]().

For details, see [Message Processing and Content Handling](#6.2).

## 6.3 Threading and Conversation Management
Chatbox supports complex conversation structures beyond a simple linear list.

*   **Threads**: A session can contain multiple `SessionThread` objects. Operations like `refreshContextAndCreateNewThread` move current messages into history to start fresh [src/renderer/stores/sessionActions.ts:44-54]().
*   **Branching (Forks)**: Users can create forks from any message in history via `createNewFork`, allowing exploration of different response paths [src/renderer/stores/session/forks.ts:37-50]().
*   **Management**: The `sessionActions.ts` module centralizes CRUD operations for switching, renaming, and reordering threads [src/renderer/stores/sessionActions.ts:1-54]().

For details, see [Threading and Conversation Management](#6.3).

## 6.4 Input Handling and Draft Management
The input area is responsible for managing the state of the "next" message and user interactions.

*   **Drafts**: Unsent messages are managed through the `InputBox` and draft state logic.
*   **Attachments**: The system handles file and image uploads, which are later processed into `MessageFile` or `MessageImagePart` structures [src/renderer/packages/model-calls/toolsets/file.ts:52-93]().
*   **Submission**: The `submitNewUserMessage` action triggers the transition from input to the generation pipeline [src/renderer/stores/sessionActions.ts:28-35]().

For details, see [Input Handling and Draft Management](#6.4).

## 6.5 Context Management
Context management ensures that the AI model receives relevant information while staying within token limits.

*   **Context Building**: `genMessageContext` and `buildContextForAI` assemble messages, including system prompts and historical context [src/renderer/stores/session/generation.ts:184-189]().
*   **Compaction**: Conversations can be "compacted" using `CompactionPoint` objects to summarize history [src/shared/types/session.ts:140-148]().
*   **Token Estimation**: `estimateTokensFromMessages` is used to track usage before and during generation [src/renderer/stores/session/generation.ts:29-30]().

For details, see [Context Management](#6.5).

### System Overview Diagram
The following diagram illustrates the relationship between Sessions, Threads, and Messages within the codebase.

```mermaid
graph TD
    subgraph "Session Management (chatStore.ts)"
        A["Session (Type)"] -- "contains" --> B["SessionThread[]"]
        A -- "contains" --> C["Message[] (Current Context)"]
        A -- "settings" --> D["SessionSettings"]
    end

    subgraph "Message Generation (generation.ts / stream-text.ts)"
        E["submitNewUserMessage"] --> F["generate()"]
        F --> G["streamText()"]
        G -- "updates via processStreamChunk" --> C
    end

    subgraph "Thread Operations (threads.ts)"
        H["refreshContextAndCreateNewThread"] -- "moves C to" --> B
        B -- "switchThread" -- "restores to" --> C
    end

    subgraph "Storage Layer (StoreStorage.ts)"
        A -- "persisted via setItemNow" --> I["StorageKeyGenerator.session"]
    end
```
**Sources:** [src/shared/types/session.ts:51-78](), [src/renderer/stores/chatStore.ts:131-158](), [src/renderer/stores/session/generation.ts:110-146](), [src/renderer/stores/session/stream-chunk-processor.ts:40-152]()

### Data Entity Mapping
Mapping between Natural Language concepts and Code Entities.

| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| Conversation | `Session` | [src/shared/types/session.ts:51-78]() |
| Message Branch | `ForkData` | [src/shared/types/session.ts:176-186]() |
| Message Part | `MessageContentPart` | [src/shared/types/session.ts:85-136]() |
| AI Settings | `SessionSettings` | [src/shared/types/session.ts:153-162]() |
| Summary Point | `CompactionPoint` | [src/shared/types/session.ts:140-148]() |
| Stream Processor | `processStreamChunk` | [src/renderer/stores/session/stream-chunk-processor.ts:40-44]() |

**Sources:** [src/shared/types.ts:1-232](), [src/shared/types/session.ts:1-200](), [src/renderer/stores/session/stream-chunk-processor.ts:1-152]()

---

