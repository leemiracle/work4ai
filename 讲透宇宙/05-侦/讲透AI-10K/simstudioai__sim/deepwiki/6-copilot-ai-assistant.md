<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 6 Copilot AI Assistant · fetched 2026-11-19 -->

# Copilot AI Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/search/lucid.mdx](apps/docs/content/docs/search/lucid.mdx)
- [apps/docs/content/docs/search/notion.mdx](apps/docs/content/docs/search/notion.mdx)
- [apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/agent-group/agent-group.tsx](apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/agent-group/agent-group.tsx)
- [apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/chat-content/chat-content.tsx](apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/chat-content/chat-content.tsx)
- [apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/chat-content/highlighted-lines.tsx](apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/chat-content/highlighted-lines.tsx)
- [apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/chat-content/remark-plain-text.test.ts](apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/chat-content/remark-plain-text.test.ts)
- [apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/chat-content/remark-plain-text.ts](apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/chat-content/remark-plain-text.ts)
- [apps/sim/app/workspace/[workspaceId]/home/components/message-content/message-content.tsx](apps/sim/app/workspace/[workspaceId]/home/components/message-content/message-content.tsx)
- [apps/sim/app/workspace/[workspaceId]/home/components/message-content/utils.ts](apps/sim/app/workspace/[workspaceId]/home/components/message-content/utils.ts)
- [apps/sim/app/workspace/[workspaceId]/home/components/mothership-chat/chat-find-text.ts](apps/sim/app/workspace/[workspaceId]/home/components/mothership-chat/chat-find-text.ts)
- [apps/sim/app/workspace/[workspaceId]/home/components/mothership-chat/mothership-chat.tsx](apps/sim/app/workspace/[workspaceId]/home/components/mothership-chat/mothership-chat.tsx)
- [apps/sim/app/workspace/[workspaceId]/home/components/mothership-chat/use-chat-find.test.tsx](apps/sim/app/workspace/[workspaceId]/home/components/mothership-chat/use-chat-find.test.tsx)
- [apps/sim/app/workspace/[workspaceId]/home/components/mothership-chat/use-chat-find.ts](apps/sim/app/workspace/[workspaceId]/home/components/mothership-chat/use-chat-find.ts)
- [apps/sim/app/workspace/[workspaceId]/home/components/user-input/user-input.tsx](apps/sim/app/workspace/[workspaceId]/home/components/user-input/user-input.tsx)
- [apps/sim/app/workspace/[workspaceId]/home/components/user-message-content/utils.test.ts](apps/sim/app/workspace/[workspaceId]/home/components/user-message-content/utils.test.ts)
- [apps/sim/app/workspace/[workspaceId]/home/components/user-message-content/utils.ts](apps/sim/app/workspace/[workspaceId]/home/components/user-message-content/utils.ts)
- [apps/sim/app/workspace/[workspaceId]/home/home.tsx](apps/sim/app/workspace/[workspaceId]/home/home.tsx)
- [apps/sim/app/workspace/[workspaceId]/home/hooks/use-chat.ts](apps/sim/app/workspace/[workspaceId]/home/hooks/use-chat.ts)
- [apps/sim/app/workspace/[workspaceId]/home/types.ts](apps/sim/app/workspace/[workspaceId]/home/types.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/panel.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/panel.tsx)
- [apps/sim/hooks/use-auto-scroll.ts](apps/sim/hooks/use-auto-scroll.ts)
- [apps/sim/hooks/use-smooth-text.ts](apps/sim/hooks/use-smooth-text.ts)
- [apps/sim/lib/api/contracts/mothership-assistant-tools.test.ts](apps/sim/lib/api/contracts/mothership-assistant-tools.test.ts)
- [apps/sim/lib/api/contracts/mothership-assistant-tools.ts](apps/sim/lib/api/contracts/mothership-assistant-tools.ts)
- [apps/sim/lib/core/utils/browser-storage.test.ts](apps/sim/lib/core/utils/browser-storage.test.ts)
- [apps/sim/lib/core/utils/browser-storage.ts](apps/sim/lib/core/utils/browser-storage.ts)
- [apps/sim/lib/core/utils/smooth-bottom-chase.ts](apps/sim/lib/core/utils/smooth-bottom-chase.ts)
- [apps/sim/lib/mothership/events.ts](apps/sim/lib/mothership/events.ts)
- [apps/sim/lib/mothership/generated/sim-assistant-tools.generated.ts](apps/sim/lib/mothership/generated/sim-assistant-tools.generated.ts)
- [apps/sim/lib/mothership/generated/tool-catalog-v1.ts](apps/sim/lib/mothership/generated/tool-catalog-v1.ts)
- [apps/sim/lib/mothership/generated/tool-schemas-v1.ts](apps/sim/lib/mothership/generated/tool-schemas-v1.ts)
- [apps/sim/lib/mothership/tools/server/knowledge/workspace-search.test.ts](apps/sim/lib/mothership/tools/server/knowledge/workspace-search.test.ts)
- [apps/sim/lib/mothership/tools/server/knowledge/workspace-search.ts](apps/sim/lib/mothership/tools/server/knowledge/workspace-search.ts)
- [apps/sim/lib/posthog/events.ts](apps/sim/lib/posthog/events.ts)
- [apps/sim/lib/sim-search/live/README.md](apps/sim/lib/sim-search/live/README.md)
- [apps/sim/lib/sim-search/live/account-session.ts](apps/sim/lib/sim-search/live/account-session.ts)
- [apps/sim/lib/sim-search/live/application.test.ts](apps/sim/lib/sim-search/live/application.test.ts)
- [apps/sim/lib/sim-search/live/application.ts](apps/sim/lib/sim-search/live/application.ts)
- [apps/sim/lib/sim-search/live/coda-mcp.ts](apps/sim/lib/sim-search/live/coda-mcp.ts)
- [apps/sim/lib/sim-search/live/github.ts](apps/sim/lib/sim-search/live/github.ts)
- [apps/sim/lib/sim-search/live/lucid-mcp.ts](apps/sim/lib/sim-search/live/lucid-mcp.ts)
- [apps/sim/lib/sim-search/live/managed-mcp-config.ts](apps/sim/lib/sim-search/live/managed-mcp-config.ts)
- [apps/sim/lib/sim-search/live/managed-mcp.integration.ts](apps/sim/lib/sim-search/live/managed-mcp.integration.ts)
- [apps/sim/lib/sim-search/live/managed-mcp.test.ts](apps/sim/lib/sim-search/live/managed-mcp.test.ts)
- [apps/sim/lib/sim-search/live/managed-mcp.ts](apps/sim/lib/sim-search/live/managed-mcp.ts)
- [apps/sim/lib/sim-search/live/notion-mcp.ts](apps/sim/lib/sim-search/live/notion-mcp.ts)
- [apps/sim/lib/sim-search/live/providers.test.ts](apps/sim/lib/sim-search/live/providers.test.ts)
- [apps/sim/lib/sim-search/live/providers.ts](apps/sim/lib/sim-search/live/providers.ts)
- [apps/sim/scripts/test-search-hubspot-live.ts](apps/sim/scripts/test-search-hubspot-live.ts)
- [apps/sim/stores/mothership-queue/store.ts](apps/sim/stores/mothership-queue/store.ts)
- [apps/sim/stores/mothership-queue/types.ts](apps/sim/stores/mothership-queue/types.ts)
- [packages/testing/src/mocks/integration-matcher.mock.ts](packages/testing/src/mocks/integration-matcher.mock.ts)

</details>



## Purpose and Scope

The Copilot AI Assistant system constitutes the intelligent conversational and autonomous agent layer integrated within Sim Studio. Its function is to bridge user natural language queries and commands with the underlying code workflows, actions, tools, and vector resource engines. This system operates chiefly through two main interfaces within a workspace: the **Mothership** chat interface (a comprehensive workspace-wide conversational hub) and the embedded **Workflow Panel** assistant, which allows interactive guidance inside workflow editing contexts.

This page serves as a parent overview to contextualize the Copilot AI Assistant components, their interactions, and roles within Sim Studio. Detailed technical descriptions, implementation specifics, and API contracts are located in the linked child pages below:
- [Copilot Architecture](#6.1)
- [Copilot Context System](#6.2)
- [Copilot Tools](#6.3)
- [Copilot Modes & Commands](#6.4)
- [Message Management & Checkpoints](#6.5)
- [Stream Resumption & Recovery](#6.6)
- [Home & Mothership View](#6.7)

---

## Architecture & Message Flow

At its core, the Copilot system orchestrates the transformation of user inputs in **Natural Language Space** into executable operations and workflows in **Code Entity Space**. Users compose messages optionally enriched with mentions to resources or context triggers. These messages are managed client-side through the `useChat` hook, which controls UI state, message queues, and streaming response handling.

On the backend, incoming HTTP POST requests to chat endpoints (`/api/copilot/chat` and `/api/mothership/chat`) are validated against API contracts (`copilotChatAbortContract`, `addMothershipChatResourceContract`, among others). The unified handler (`handleUnifiedChatPost`) then executes the chat lifecycle (`runCopilotLifecycle`) which in turn leverages streaming loops and tool routers to process AI messages, dispatch tools, and invoke workflows.

### Diagram: Natural Language to Code Entity Orchestration

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserMsg["User Message + @mentions"]
        ChatInput["useChat Hook (use-chat.ts)"]
    end

    subgraph "OrchestrationLayer"
        CopilotChatRoute["POST /api/copilot/chat (route.ts)"]
        MothershipChatRoute["POST /api/mothership/chat (route.ts)"]
        Handler["handleUnifiedChatPost (post.ts)"]
        Lifecycle["runCopilotLifecycle (run.ts)"]
    end

    subgraph "CodeEntitySpace"
        StreamLoop["runStreamLoop (stream.ts)"]
        ToolRouter["ServerToolRouter (router.ts)"]
        ToolCatalog["TOOL_CATALOG (tool-catalog-v1.ts)"]
    end

    UserMsg --> ChatInput
    ChatInput -- "HTTP POST (sendMessage)" --> CopilotChatRoute
    ChatInput -- "HTTP POST (sendMessage)" --> MothershipChatRoute
    CopilotChatRoute --> Handler
    MothershipChatRoute --> Handler
    Handler --> Lifecycle
    Lifecycle --> StreamLoop
    Lifecycle --> ToolRouter
    ToolRouter --> ToolCatalog
```

Sources:
- [apps/sim/app/workspace/[workspaceId]/home/hooks/use-chat.ts:144]()
- [apps/sim/app/workspace/[workspaceId]/home/hooks/use-chat.ts:22-28]()
- [apps/sim/app/api/copilot/chat/route.ts:1-15]()
- [apps/sim/app/api/mothership/chats/[chatId]/route.ts:1-41]()
- [apps/sim/executor/handlers/mothership/mothership-handler.ts:1-10]()

For in-depth explanation of backend API routing, streaming infrastructure, and request lifecycle, see [Copilot Architecture](#6.1).

---

## Context System & Resource Registry

A fundamental strength of Copilot arises from its context injection system, which provides large language models with extensive workspace context and content. Users can `@mention` distinct resources—such as workflows, tables, files, and prior chats—to enrich prompt context. On the server side, context sources concatenate relevant file contents, database schema info, integration endpoints, and other metadata into the system prompt before invocation.

The function `buildResourceAttachments` prepares these augmented contexts into attachments consumable by the AI backend. This resource registry ensures context freshness and relevance for accurate responses.

### Diagram: Context Flow from Mentions to Server-side Context Injection

```mermaid
graph LR
    UserInput["User input with @mention triggers"]
    MentionEngine["@mention Engine"]
    ResourceRegistry["Mothership Resource Registry"]
    ContextPrep["Server-Side Context Processor (mothership-context-event.ts)"]
    Attachments["buildResourceAttachments (use-chat.ts)"]
    SystemPrompt["Constructed System Prompt"]
    AIModel["LLM Inference"]

    UserInput --> MentionEngine
    MentionEngine --> ResourceRegistry
    ResourceRegistry --> ContextPrep
    ContextPrep --> Attachments
    Attachments --> SystemPrompt
    SystemPrompt --> AIModel
```

Sources:
- [apps/sim/app/workspace/[workspaceId]/home/components/user-input/mothership-context-event.ts:156-162]()
- [apps/sim/app/workspace/[workspaceId]/home/hooks/use-chat.ts:31]()

For comprehensive treatment of the mention engine, context source registration, and server-side content processing, see [Copilot Context System](#6.2).

---

## Tool Catalog and Server Execution

Copilot provides a rich catalog of executable tools that the AI assistant can invoke autonomously or under user command. This includes capabilities like:
- Editing files (`PrepareFileEdit`) [apps/sim/lib/mothership/generated/tool-catalog-v1.ts:106]()
- Querying tables and vector stores (`SearchWorkspace`) [apps/sim/lib/mothership/generated/tool-catalog-v1.ts:132]()
- Running nested workflows (`CallIntegrationTool`) [apps/sim/lib/mothership/generated/tool-catalog-v1.ts:51]()
- Executing shell commands or scripts (`terminal`) [apps/sim/lib/mothership/generated/tool-catalog-v1.ts:147]()

Tools are centrally registered in the `TOOL_CATALOG` and have well-defined runtime schemas for invocation. The `ServerToolRouter` dispatches tool execution requests based on parsed chat messages or special commands.

In the UI, components such as `ToolCallItem` render tool execution status, logs, errors, and output details, facilitating transparent agent interactions.

### Diagram: Tool Catalog and Execution Routing

```mermaid
graph TD
    subgraph "ToolDefinitionSpace"
        Catalog["TOOL_CATALOG (tool-catalog-v1.ts)"]
        Schemas["TOOL_RUNTIME_SCHEMAS (tool-schemas-v1.ts)"]
    end

    subgraph "ExecutionRouter"
        Router["ServerToolRouter (router.ts)"]
        Executor["executeTool (executor.ts)"]
    end

    subgraph "PresentationLayer"
        Display["getToolDisplayTitle (tool-display.ts)"]
        ToolCallItem["ToolCallItem (agent-group.tsx)"]
    end

    Catalog --> Router
    Schemas --> Router
    Router --> Executor
    Catalog --> Display
    Executor --> ToolCallItem
```

Sources:
- [apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/agent-group/agent-group.tsx:1-10]()
- [apps/sim/lib/mothership/generated/tool-catalog-v1.ts:5-144]()
- [apps/sim/lib/mothership/generated/tool-schemas-v1.ts:12-44]()
- [apps/sim/lib/mothership/tools/server/router.ts:80-86]()
- [apps/sim/lib/mothership/tools/tool-display.ts:18-22]()

See [Copilot Tools](#6.3) for detailed documentation on the catalog, tool handlers, permission enforcement, and client-server interactions.

---

## Interaction Modes, Commands, & Workflows

The assistant supports multiple conversational modes:
- Autonomous agent execution mode (`agent`) [apps/sim/app/workspace/[workspaceId]/home/home.tsx:78]()
- Conversational Q&A mode
- Workflow planning mode (`plan`) [apps/sim/app/workspace/[workspaceId]/home/home.tsx:78]()

Users can influence interaction behaviors through slash commands (`/run`, `/edit`, etc.) and special inline tags parsed within message content. The `UserInput` component captures the `requestMode` and handles tooltips, mode switching, and input focus management.

Special tags parsed in the message content (e.g., OAuth tokens, workspace credentials, browser takeover notices) enable interactive UI components and workflow triggers embedded within the chat.

Sources emphasize the chat input handling system, command parsing, and tag rendering subsystems that enable tailored assistant workflows.

Sources:
- [apps/sim/app/workspace/[workspaceId]/home/components/user-input/user-input.tsx:55-56]()
- [apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/special-tags/special-tags.tsx:62-67]()

For complete behavioral definitions and parsing logic, see [Copilot Modes & Commands](#6.4).

---

## Message Management, Checkpoints, & Recovery

To maintain robust, resumable conversational sessions, Copilot persists message history and pairs chat sessions with workflow snapshots and checkpoints. This design facilitates:
- Forking chat conversations safely without data loss
- Reverting workflows to prior consistent states based on checkpoints
- Capturing message snapshots for undo/redo and replay

The UI component `MessageActions` provides user-facing controls for these checkpoints, including chat forking and version revert. Stream resumption mechanisms buffer active SSE streams, track event IDs, and replay buffered events on reconnection, improving user experience during network interruptions.

See the next section for the streaming recovery infrastructure.

Sources:
- [apps/sim/app/workspace/[workspaceId]/components/message-actions/message-actions.tsx:131-149]()

For detailed snapshot management, lifecycle flows, and replay strategies, consult:
- [Message Management & Checkpoints](#6.5)
- [Stream Resumption & Recovery](#6.6)

---

## Stream Resumption & Event Replay

Active chat streams, especially those carrying AI-generated content, are persisted with unique active stream IDs and tracked via the last emitted event ID. The system buffers SSE events and maintains replay logs (`sessionBuffers`) locally to enable:
- Seamless reconnection and resume of partial message streams
- Elimination of duplicate or skipped chunks after network glitches
- Event replaying to client chat views ensuring consistent state

This infrastructure is critical for long-running chat sessions involving streaming responses, workflow tool calls, or terminal interactions.

For comprehensive explanation on stream persistence, lastEventId tracking, session buffers, and replay mechanisms, see [Stream Resumption & Recovery](#6.6).

---

## Home & Mothership Interface

The Copilot frontend is anchored by the workspace home page featuring the integrated Mothership chat interface (`MothershipChat` component). This environment supports complex chat UI rendering, including:
- Hierarchical nested agent groups (`AgentGroup` component) [apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/agent-group/agent-group.tsx:1-10]()
- Streaming responses with auto-scroll support (`useAutoScroll`) [apps/sim/hooks/use-auto-scroll.ts:1-164]()
- Interactive resource tabs showing workflow, file, and table references
- User input box with advanced features like file attachments, voice input, and slash command support (`UserInput`) [apps/sim/app/workspace/[workspaceId]/home/components/user-input/user-input.tsx:88]()

The `useChat` hook centrally manages chat state, sending, receiving, and interaction logic within this interface. Together with UI components such as `UserInput` and `MessageContent`, it forms the full conversational experience for users interacting with Copilot.

Sources:
- [apps/sim/app/workspace/[workspaceId]/home/home.tsx:60]()
- [apps/sim/app/workspace/[workspaceId]/home/components/mothership-chat/mothership-chat.tsx:66]()
- [apps/sim/app/workspace/[workspaceId]/home/hooks/use-chat.ts:144]()
- [apps/sim/app/workspace/[workspaceId]/home/components/message-content/components/agent-group/agent-group.tsx:1-10]()
- [apps/sim/hooks/use-auto-scroll.ts:1-164]()

For full UI composition details and behavior, see [Home & Mothership View](#6.7).

---

# Summary

The Copilot AI Assistant system is a multi-faceted architecture that seamlessly marries user natural language input with a diverse suite of tools, workflows, and workspace resources. Its design philosophy emphasizes rich context management, persistence and recovery of messaging state, flexible tool execution, and dynamic interaction modes through conversational UI components.

For deep dives on all aspects—backend APIs, context injection, tool handlers, modes, message lifecycle, streaming infrastructure, and frontend integrations—please consult the corresponding child pages linked throughout this overview.

---

# References

| Topic | Child Page Anchor |
|---|---|
| Backend API & Lifecycle | [Copilot Architecture](#6.1) |
| Context System & Mentions | [Copilot Context System](#6.2) |
| Tool Catalog & Execution | [Copilot Tools](#6.3) |
| Interaction Modes & Commands | [Copilot Modes & Commands](#6.4) |
| Message Checkpoints & Management| [Message Management & Checkpoints](#6.5) |
| Stream Resumption & Recovery | [Stream Resumption & Recovery](#6.6) |
| Home & Mothership UI | [Home & Mothership View](#6.7) |

---

# Copilot AI Assistant: Natural Language to Code Entity Mapping

```mermaid
graph TD
    UserInput["User Text + @mentions"]
    UseChatHook["useChat() (use-chat.ts:130-180)"]
    RequestPayload["Validated via copilotChatAbortContract (contracts/copilot.ts)"]
    ApiRoute["POST /api/copilot/chat (app/api/copilot/chat/route.ts)"]
    UnifiedHandler["handleUnifiedChatPost (post.ts)"]
    Lifecycle["runCopilotLifecycle (run.ts)"]
    StreamLoop["runStreamLoop (stream.ts)"]
    ToolRouter["ServerToolRouter (router.ts)"]
    ToolActions["TOOL_CATALOG tool definitions (tool-catalog-v1.ts)"]

    UserInput --> UseChatHook
    UseChatHook --> ApiRoute
    ApiRoute --> UnifiedHandler
    UnifiedHandler --> Lifecycle
    Lifecycle --> StreamLoop
    Lifecycle --> ToolRouter
    ToolRouter --> ToolActions
```

Sources:
- [apps/sim/app/workspace/[workspaceId]/home/hooks/use-chat.ts:130-180]()
- [apps/sim/lib/api/contracts/mothership-assistant-tools.ts:1-10]()
- [apps/sim/app/api/copilot/chat/route.ts:1-15]()
- [apps/sim/executor/handlers/mothership/post.ts:1-10]()
- [apps/sim/executor/handlers/mothership/run.ts:1-10]()
- [apps/sim/executor/handlers/mothership/stream.ts:1-10]()
- [apps/sim/executor/handlers/mothership/router.ts:1-10]()
- [apps/sim/lib/mothership/generated/tool-catalog-v1.ts:1-197]()

---

# Copilot AI Assistant: Context and Resource Association

```mermaid
graph LR
    UserMentions["User @mentions in message"]
    MentionEngine["@mention Engine (context system)"]
    ResourceRegistry["Mothership Resource Registry"]
    ServerContextPrep["Server-side Context Preprocessing"]
    SystemPrompt["System Prompt Construction"]
    LLM["LLM Model Invocation"]

    UserMentions --> MentionEngine
    MentionEngine --> ResourceRegistry
    ResourceRegistry --> ServerContextPrep
    ServerContextPrep --> SystemPrompt
    SystemPrompt --> LLM
```

Sources:
- [apps/sim/app/workspace/[workspaceId]/home/hooks/use-chat.ts:31]()
- [apps/sim/app/workspace/[workspaceId]/home/components/user-input/mothership-context-event.ts:1-10]()

---

This completes the high-level overview of the Copilot AI Assistant system and its core subsystems within Sim Studio. For implementation specifics, please navigate to the detailed child pages.

---

