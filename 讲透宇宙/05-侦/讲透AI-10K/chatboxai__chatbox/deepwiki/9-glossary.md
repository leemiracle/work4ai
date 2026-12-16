<!-- source: DeepWiki mcp.deepwiki.com · repo chatboxai/chatbox · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/renderer/components/icons/ProviderIcon.tsx](src/renderer/components/icons/ProviderIcon.tsx)
- [src/renderer/i18n/locales/de/translation.json](src/renderer/i18n/locales/de/translation.json)
- [src/renderer/i18n/locales/en/translation.json](src/renderer/i18n/locales/en/translation.json)
- [src/renderer/i18n/locales/fr/translation.json](src/renderer/i18n/locales/fr/translation.json)
- [src/renderer/i18n/locales/ja/translation.json](src/renderer/i18n/locales/ja/translation.json)
- [src/renderer/i18n/locales/ko/translation.json](src/renderer/i18n/locales/ko/translation.json)
- [src/renderer/i18n/locales/ru/translation.json](src/renderer/i18n/locales/ru/translation.json)
- [src/renderer/i18n/locales/zh-Hans/translation.json](src/renderer/i18n/locales/zh-Hans/translation.json)
- [src/renderer/i18n/locales/zh-Hant/translation.json](src/renderer/i18n/locales/zh-Hant/translation.json)
- [src/renderer/packages/context-management/compaction.ts](src/renderer/packages/context-management/compaction.ts)
- [src/renderer/packages/context-management/context-builder.ts](src/renderer/packages/context-management/context-builder.ts)
- [src/renderer/packages/context-management/index.ts](src/renderer/packages/context-management/index.ts)
- [src/renderer/packages/mcp/controller.ts](src/renderer/packages/mcp/controller.ts)
- [src/renderer/packages/model-calls/stream-text.ts](src/renderer/packages/model-calls/stream-text.ts)
- [src/renderer/packages/model-calls/toolsets/file.ts](src/renderer/packages/model-calls/toolsets/file.ts)
- [src/renderer/packages/model-calls/toolsets/knowledge-base.ts](src/renderer/packages/model-calls/toolsets/knowledge-base.ts)
- [src/renderer/packages/token.test.ts](src/renderer/packages/token.test.ts)
- [src/renderer/packages/token.tsx](src/renderer/packages/token.tsx)
- [src/renderer/stores/chatStore.ts](src/renderer/stores/chatStore.ts)
- [src/renderer/stores/session/generation.ts](src/renderer/stores/session/generation.ts)
- [src/renderer/stores/session/stream-chunk-processor.test.ts](src/renderer/stores/session/stream-chunk-processor.test.ts)
- [src/renderer/stores/session/stream-chunk-processor.ts](src/renderer/stores/session/stream-chunk-processor.ts)
- [src/renderer/stores/sessionActions.ts](src/renderer/stores/sessionActions.ts)
- [src/shared/models/abstract-ai-sdk.ts](src/shared/models/abstract-ai-sdk.ts)
- [src/shared/models/index.ts](src/shared/models/index.ts)
- [src/shared/models/types.ts](src/shared/models/types.ts)
- [src/shared/providers/index.ts](src/shared/providers/index.ts)
- [src/shared/types.ts](src/shared/types.ts)
- [src/shared/types/provider.ts](src/shared/types/provider.ts)
- [team-sharing/README-CN.md](team-sharing/README-CN.md)
- [team-sharing/README.md](team-sharing/README.md)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the Chatbox application. It serves as a reference for onboarding engineers to understand the internal nomenclature and how these concepts map to specific code entities.

## Core Domain Concepts

### Session
A **Session** is the top-level container for a conversation or a specific task (like image generation). It holds configuration settings (model, provider) and a collection of message threads.
*   **Implementation**: Sessions are categorized by types such as `chat` or `picture` [src/shared/types.ts:24-29]().
*   **Data Structure**: Defined in the session types, including metadata like `id`, `name`, and `settings` [src/shared/types/session.ts:1-50]().
*   **Code Pointers**: 
    *   `src/renderer/stores/session/crud.ts` (CRUD operations) [src/renderer/stores/sessionActions.ts:2-12]()
    *   `src/renderer/stores/sessionActions.ts` (Public API for sessions) [src/renderer/stores/sessionActions.ts:1-55]()

### Thread
A **Thread** represents a single linear branch of conversation within a Session. Chatbox supports "forking" conversations, where a single session can contain multiple threads branching from different points in the history.
*   **Implementation**: Threads contain a list of `messages` and `compactionPoints` [src/shared/types.ts:146-177]().
*   **Code Pointers**:
    *   `src/renderer/stores/session/threads.ts` [src/renderer/stores/sessionActions.ts:43-54]()
    *   `src/renderer/stores/session/forks.ts` [src/renderer/stores/sessionActions.ts:15-16]()

### Provider
A **Provider** is an external AI service (e.g., OpenAI, Anthropic, Ollama) or the internal "Chatbox AI" service. Each provider has a unique implementation for handling API requests and streaming.
*   **Implementation**: Abstracted via `AbstractAISDKModel` which uses the Vercel AI SDK patterns [src/shared/models/abstract-ai-sdk.ts:1-50]().
*   **Code Pointers**:
    *   `src/shared/providers/index.ts` (Provider registry)
    *   `src/renderer/packages/model-calls/` (Provider-specific logic)

### Copilot
A **Copilot** is a pre-configured AI persona with a specific system prompt, model settings, and avatar. Users can "Add to My Copilots" to quickly start specialized conversations.
*   **Implementation**: Managed via the `CopilotDetail` interface [src/shared/types.ts:84-100]().
*   **Code Pointers**:
    *   `src/shared/types.ts` (CopilotDetail definition)
    *   `src/renderer/i18n/locales/en/translation.json` (UI strings for Copilots) [src/renderer/i18n/locales/en/translation.json:45-45]()

---

## Technical Terms & Jargon

### Artifacts
**Artifacts** are special UI components rendered within the chat interface for non-textual AI outputs, such as code snippets, Mermaid diagrams, or LaTeX equations.
*   **Code Pointers**:
    *   `src/renderer/i18n/locales/zh-Hans/translation.json` (References to artifacts rendering) [src/renderer/i18n/locales/zh-Hans/translation.json:100-110]()

### MCP (Model Context Protocol)
The **Model Context Protocol** is an open standard that allows AI models to interact with local or remote tools and data sources. Chatbox acts as an MCP Host.
*   **Code Pointers**:
    *   `src/renderer/packages/mcp/controller.ts` (MCP logic)
    *   `package.json:77-77` (`@ai-sdk/mcp` dependency)

### Context Compaction
A process where the conversation history is summarized or truncated to fit within the model's token limits while preserving essential information.
*   **Implementation**: Uses `compactionPoints` within a thread to track where history was summarized [src/shared/types.ts:154-177]().
*   **Code Pointers**:
    *   `src/renderer/packages/context-management/compaction.ts`
    *   `src/renderer/stores/session/threads.ts` (`compressAndCreateThread`) [src/renderer/stores/sessionActions.ts:45-45]()

### Knowledge Base (RAG)
The **Knowledge Base** system implements Retrieval-Augmented Generation. It allows users to upload documents which are then parsed, embedded, and searched to provide context to the AI.
*   **Implementation**: Involves `KnowledgeBase`, `KnowledgeBaseFile`, and `KnowledgeBaseSearchResult` types [src/shared/types.ts:185-220]().
*   **Code Pointers**:
    *   `src/renderer/packages/model-calls/toolsets/knowledge-base.ts`
    *   `src/shared/types.ts` (RAG type definitions)

---

## Mapping: Natural Language to Code Entity

### Diagram: Conversation Data Hierarchy
This diagram bridges the user's concept of a "Chat" to the underlying code entities.

```mermaid
graph TD
    subgraph "User Concept Space"
        UserChat["A Chat Session"]
        UserBranch["A Branch/Fork"]
        UserMsg["A Message"]
    end

    subgraph "Code Entity Space (src/shared/types.ts)"
        Session["Session Object"]
        Thread["SessionThread"]
        Message["Message Object"]
        ContentPart["ContentPart"]
    end

    UserChat -.-> Session
    Session --> Thread
    UserBranch -.-> Thread
    Thread --> Message
    UserMsg -.-> Message
    Message --> ContentPart
```
**Sources:** [src/shared/types.ts:1-10](), [src/shared/types.ts:142-180](), [src/renderer/stores/sessionActions.ts:1-55]()

### Diagram: AI Interaction Flow
This diagram maps the process of "Sending a Message" to the internal classes and functions responsible for the execution.

```mermaid
graph LR
    subgraph "UI Space"
        Input["InputBox Component"]
        Submit["submitNewUserMessage"]
    end

    subgraph "Logic Space"
        Gen["generate (session/generation.ts)"]
        Stream["streamText (model-calls/stream-text.ts)"]
        SDK["AbstractAISDKModel"]
    end

    subgraph "External"
        API["AI Provider API"]
    end

    Input -- "User Clicks Send" --> Submit
    Submit -- "Triggers (session/messages.ts)" --> Gen
    Gen -- "Calls (session/generation.ts)" --> Stream
    Stream -- "Uses (model-calls/stream-text.ts)" --> SDK
    SDK -- "HTTP Request (abstract-ai-sdk.ts)" --> API
```
**Sources:** [src/renderer/stores/sessionActions.ts:17-35](), [src/renderer/packages/model-calls/stream-text.ts:1-10](), [src/shared/models/abstract-ai-sdk.ts:1-30]()

---

## Configuration & Settings Glossary

| Term | Code Key / Type | Description |
| :--- | :--- | :--- |
| **API Provider** | `ModelProviderEnum` | Enum representing supported AI backends (OpenAI, Claude, etc.) [src/shared/types/provider.ts:1-20](). |
| **Message Role** | `MessageRoleEnum` | Defines if a message is from `user`, `assistant`, or `system` [src/shared/types.ts:31-38](). |
| **Token Count** | `TokenCountMap` | A mapping of model IDs to their respective token usage in a message [src/shared/types.ts:9-16](). |
| **Knowledge Provider** | `KnowledgeBaseProviderMode` | Toggle between `chatbox-ai` (cloud) and `custom` (local/own) RAG backends [src/shared/types.ts:183-191](). |
| **Export Format** | `ExportChatFormat` | Supported export types: `Markdown`, `TXT`, `HTML` [src/shared/types.ts:22-23](). |

**Sources:** [src/shared/types.ts:1-232](), [src/shared/types/session.ts:1-50]()