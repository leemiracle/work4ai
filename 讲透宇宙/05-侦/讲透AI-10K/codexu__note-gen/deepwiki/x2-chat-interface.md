<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · extra page Chat Interface · fetched 2026-11-19 -->

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/chat/chat-input.tsx](src/app/core/main/chat/chat-input.tsx)
- [src/app/core/main/chat/chat-preview.tsx](src/app/core/main/chat/chat-preview.tsx)
- [src/app/core/main/chat/chat-send.tsx](src/app/core/main/chat/chat-send.tsx)
- [src/app/core/main/chat/quote-display.tsx](src/app/core/main/chat/quote-display.tsx)
- [src/app/core/main/chat/quote-preview.ts](src/app/core/main/chat/quote-preview.ts)
- [src/app/core/main/chat/streaming-smoother.ts](src/app/core/main/chat/streaming-smoother.ts)
- [src/app/core/main/editor/markdown/mobile-editor-context-bar.tsx](src/app/core/main/editor/markdown/mobile-editor-context-bar.tsx)
- [src/app/core/main/editor/markdown/mobile-editor-more-sheet.tsx](src/app/core/main/editor/markdown/mobile-editor-more-sheet.tsx)
- [src/app/core/main/editor/markdown/mobile-selection-context.ts](src/app/core/main/editor/markdown/mobile-selection-context.ts)
- [src/app/core/main/editor/markdown/quote-mark.ts](src/app/core/main/editor/markdown/quote-mark.ts)
- [src/db/chats.ts](src/db/chats.ts)
- [src/lib/agent/tool-confirmation-display.ts](src/lib/agent/tool-confirmation-display.ts)
- [src/lib/agent/tools/editor-tools.ts](src/lib/agent/tools/editor-tools.ts)
- [src/stores/chat.ts](src/stores/chat.ts)

</details>



The Chat Interface is the primary user interaction system within the Recording Module, providing conversational AI capabilities with support for standard chat, agent mode with tool calling, translation, and mark organization. It features streaming responses, context management through marks and file linking, RAG integration, image attachments, code quote references, and MCP (Model Context Protocol) server integration for extended tool capabilities.

## Database Schema

The chat system persists conversations in the `chats` table. Recent migrations have added support for RAG source details, agent history, and message condensation for long-context management.

| Field | Type | Purpose |
|-------|------|---------|
| `id` | integer | Primary key |
| `conversationId` | integer | Associated session ID [src/db/chats.ts:11]() |
| `content` | text | Message content (markdown) |
| `role` | Role | `'system'` or `'user'` [src/db/chats.ts:13]() |
| `type` | ChatType | `'chat'`, `'note'`, `'clipboard'`, `'clear'`, or `'condensed'` [src/db/chats.ts:14]() |
| `images` | text | JSON array of image URLs [src/db/chats.ts:16]() |
| `ragSourceDetails` | text | JSON containing file paths and text fragments [src/db/chats.ts:20]() |
| `agentHistory` | text | JSON object with agent execution steps [src/db/chats.ts:21]() |
| `thinking` | text | AI reasoning process for models like DeepSeek-R1 [src/db/chats.ts:22]() |
| `quoteData` | text | JSON object with code quote metadata [src/db/chats.ts:23]() |
| `condensedContent`| text | Summary of the message used for context compression [src/db/chats.ts:25]() |

**Sources:** [src/db/chats.ts:5-27](), [src/db/chats.ts:30-160]()

## System Architecture

The interface uses a specialized component hierarchy to separate input logic from display. The `useChatStore` manages global chat state, including the active conversation, agent status, and temporary MCP tool call records.

### Chat Interface Component Architecture

```mermaid
graph TB
    subgraph "Main Container"
        ChatContent["ChatContent [src/app/core/main/chat/chat-content.tsx]"]
        ChatInput["ChatInput [src/app/core/main/chat/chat-input.tsx]"]
    end
    
    subgraph "Input Layer"
        ChatSend["ChatSend [src/app/core/main/chat/chat-send.tsx]"]
        Textarea["Textarea [src/components/ui/textarea.tsx]"]
        QuoteDisplay["QuoteDisplay [src/app/core/main/chat/quote-display.tsx]"]
    end
    
    subgraph "AI Processing"
        AgentHandler["AgentHandler [src/lib/agent/agent-handler.ts]"]
        fetchAiStream["fetchAiStream [src/lib/ai/index.ts]"]
        RAG["getContextForQuery [src/lib/rag/index.ts]"]
    end
    
    subgraph "State Management"
        useChatStore["useChatStore [src/stores/chat.ts]"]
        useSettingStore["useSettingStore [src/stores/setting.ts]"]
    end
    
    ChatInput --> Textarea
    ChatInput --> ChatSend
    ChatSend --> AgentHandler
    ChatSend --> fetchAiStream
    ChatSend --> RAG
    ChatSend --> useChatStore
    ChatContent --> useChatStore
```

**Sources:** [src/app/core/main/chat/chat-input.tsx:104-130](), [src/app/core/main/chat/chat-send.tsx:40-55](), [src/stores/chat.ts:42-123]()

## Input System

### Context Assembly and RAG

The `ChatSend` component assembles context from multiple sources. It performs keyword extraction for RAG and filters out stop words to improve retrieval accuracy.

**Natural Language to Code Entity Space: RAG Pipeline**

```mermaid
graph LR
    UserQuery["'Tell me about the editor'"] -- "1. rank_keywords" --> TauriInvoke["invoke('rank_keywords') [src/app/core/main/chat/chat-send.tsx:720]"]
    TauriInvoke -- "2. filterRAGKeywords" --> StopWords["filterRAGKeywords [src/app/core/main/chat/chat-send.tsx:72]"]
    StopWords -- "3. getContextForQuery" --> VectorDB["getContextForQuery [src/lib/rag/index.ts]"]
    VectorDB -- "4. ragContext" --> ChatPrompt["Assemble request_content [src/app/core/main/chat/chat-send.tsx:840]"]
```

| Context Source | Logic | Code Pointer |
| :--- | :--- | :--- |
| **Code Quotes** | Injects specific file lines into the prompt | [src/app/core/main/chat/chat-send.tsx:798-806]() |
| **Linked Files** | Reads entire content of the associated file | [src/app/core/main/chat/chat-send.tsx:816-830]() |
| **RAG** | Vector search across the workspace | [src/app/core/main/chat/chat-send.tsx:720-745]() |
| **Images** | Base64 encoded attachments for VLM | [src/app/core/main/chat/chat-send.tsx:772-780]() |

**Sources:** [src/app/core/main/chat/chat-send.tsx:70-94](), [src/app/core/main/chat/chat-send.tsx:715-850]()

### Toolbar Customization

The toolbar supports drag-and-drop reordering via `@dnd-kit`. The configuration is persisted in `useSettingStore`.

**Toolbar Reordering Logic**
1. `ChatInput` renders items based on `chatToolbarConfigPc` [src/app/core/main/chat/chat-input.tsx:505-515]().
2. `SortableToolbarItem` wraps individual tools like `ModelSelect` and `RagSwitch` [src/app/core/main/chat/chat-input.tsx:55-101]().
3. On `DragEnd`, `arrayMove` updates the store [src/app/core/main/chat/chat-input.tsx:415-425]().

**Sources:** [src/app/core/main/chat/chat-input.tsx:55-101](), [src/app/core/main/chat/chat-input.tsx:411-428]()

## Message Display and Streaming

### Markdown Rendering with Smoothing

`ChatPreview` uses `markdown-it` with KaTeX and Highlight.js. To prevent UI flickering during fast AI output, it employs a `streaming-smoother`.

**Streaming Smoothing Mechanism**
- **Adaptive Speed**: `getAdaptiveCharsPerSecond` increases character output rate if the backlog (received vs. displayed) grows [src/app/core/main/chat/streaming-smoother.ts:15-20]().
- **Frame Updates**: `advanceStreamingSmoother` calculates how many characters to add in the current animation frame based on `elapsedMs` [src/app/core/main/chat/streaming-smoother.ts:22-54]().

**Sources:** [src/app/core/main/chat/chat-preview.tsx:119-150](), [src/app/core/main/chat/streaming-smoother.ts:1-55]()

## Agent Mode and Tool Calling

The Chat Interface serves as the host for the `AgentHandler`. It supports "ReAct" (Reasoning + Acting) patterns and integrates with the MCP (Model Context Protocol).

**Natural Language Space to Code Entity Space: Agent Execution**

```mermaid
graph TB
    subgraph "Natural Language Goal"
        Goal["'Refactor this function'"]
    end

    subgraph "Agent Logic [src/lib/agent/]"
        Handler["AgentHandler.execute()"]
        Tools["getToolByName() [src/lib/agent/tools/index.ts]"]
    end

    subgraph "Editor Actions [src/lib/agent/tools/editor-tools.ts]"
        GetContent["get_editor_content"]
        ReplaceContent["replace_editor_content"]
    end

    subgraph "UI Interaction"
        Confirm["requestConfirmation [src/app/core/main/chat/chat-send.tsx:160]"]
        Display["ToolConfirmationDisplay [src/lib/agent/tool-confirmation-display.ts]"]
    end

    Goal --> Handler
    Handler --> Tools
    Tools --> GetContent
    GetContent --> Confirm
    Confirm --> Display
    Display --> ReplaceContent
```

### Tool Confirmation Flow
For sensitive operations (e.g., `replace_editor_content`, `delete_markdown_file`), the agent must pause for user approval.
- `requestConfirmation` sets `pendingConfirmation` in `useChatStore` [src/app/core/main/chat/chat-send.tsx:190-200]().
- The UI renders a preview using `formatConfirmationPreview` [src/lib/agent/tool-confirmation-display.ts:96-121]().
- The execution promise in `ChatSend` polls the store until the user clicks "Confirm" or "Cancel" [src/app/core/main/chat/chat-send.tsx:203-215]().

**Sources:** [src/app/core/main/chat/chat-send.tsx:160-220](), [src/lib/agent/tools/editor-tools.ts:149-223](), [src/lib/agent/tool-confirmation-display.ts:22-90]()

## Context Condensation

To handle long conversations, NoteGen implements an automatic condensation system. When a conversation exceeds a specific threshold, `maybeCondense` is triggered.

1. **Check**: `shouldCondense` determines if the token count or message count is too high [src/stores/chat.ts:163]().
2. **Summarize**: `condenseChats` generates summaries for previous messages [src/stores/chat.ts:177]().
3. **Persist**: `updateChatCondensedContent` saves the summary to the database, allowing the system to send summaries instead of full history in subsequent requests [src/stores/chat.ts:187]().

**Sources:** [src/stores/chat.ts:135-206](), [src/db/chats.ts:25-27]()

## Mobile Adaptations

The mobile chat interface utilizes specialized components for limited screen real estate:
- **ChatToolsDrawer**: A bottom drawer for tool selection instead of a fixed toolbar [src/app/core/main/chat/chat-input.tsx:22]().
- **MobileEditorMoreSheet**: Provides AI actions (polish, expand) via a drawer [src/app/core/main/editor/markdown/mobile-editor-more-sheet.tsx:34-107]().

**Sources:** [src/app/core/main/chat/chat-input.tsx:22-27](), [src/app/core/main/editor/markdown/mobile-editor-more-sheet.tsx:34-107]()

---

