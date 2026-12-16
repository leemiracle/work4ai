<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 11 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [apps/harbor/CONTRACT.md](apps/harbor/CONTRACT.md)
- [apps/harbor/packages/protocol/src/api.ts](apps/harbor/packages/protocol/src/api.ts)
- [apps/harbor/packages/server/src/http.ts](apps/harbor/packages/server/src/http.ts)
- [apps/harbor/packages/server/src/memory-store.ts](apps/harbor/packages/server/src/memory-store.ts)
- [apps/harbor/packages/server/src/migrations.ts](apps/harbor/packages/server/src/migrations.ts)
- [apps/harbor/packages/server/src/pg-store.ts](apps/harbor/packages/server/src/pg-store.ts)
- [apps/harbor/packages/server/src/service.ts](apps/harbor/packages/server/src/service.ts)
- [apps/harbor/packages/server/src/store.ts](apps/harbor/packages/server/src/store.ts)
- [apps/harbor/packages/server/test/api.test.ts](apps/harbor/packages/server/test/api.test.ts)
- [apps/harbor/packages/server/test/pg-store.test.ts](apps/harbor/packages/server/test/pg-store.test.ts)
- [apps/x/apps/main/src/ipc.ts](apps/x/apps/main/src/ipc.ts)
- [apps/x/apps/main/src/main.ts](apps/x/apps/main/src/main.ts)
- [apps/x/apps/renderer/src/App.tsx](apps/x/apps/renderer/src/App.tsx)
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx](apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx)
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx](apps/x/apps/renderer/src/components/chat-sidebar.tsx)
- [apps/x/apps/renderer/src/components/settings-dialog.tsx](apps/x/apps/renderer/src/components/settings-dialog.tsx)
- [apps/x/demo.gif](apps/x/demo.gif)
- [apps/x/packages/core/docs/turn-runtime-design.md](apps/x/packages/core/docs/turn-runtime-design.md)
- [apps/x/packages/core/src/config/turn_limits.test.ts](apps/x/packages/core/src/config/turn_limits.test.ts)
- [apps/x/packages/core/src/config/turn_limits.ts](apps/x/packages/core/src/config/turn_limits.ts)
- [apps/x/packages/core/src/di/container.ts](apps/x/packages/core/src/di/container.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.test.ts)
- [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts](apps/x/packages/core/src/runtime/assembly/spawn-agent.ts)
- [apps/x/packages/core/src/runtime/turns/bridges/index.ts](apps/x/packages/core/src/runtime/turns/bridges/index.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.test.ts](apps/x/packages/core/src/runtime/turns/runtime.test.ts)
- [apps/x/packages/core/src/runtime/turns/runtime.ts](apps/x/packages/core/src/runtime/turns/runtime.ts)
- [apps/x/packages/core/src/spaces/client.ts](apps/x/packages/core/src/spaces/client.ts)
- [apps/x/packages/shared/src/index.ts](apps/x/packages/shared/src/index.ts)
- [apps/x/packages/shared/src/ipc.ts](apps/x/packages/shared/src/ipc.ts)
- [apps/x/packages/shared/src/turn-limits.ts](apps/x/packages/shared/src/turn-limits.ts)
- [apps/x/packages/shared/src/turns.test.ts](apps/x/packages/shared/src/turns.test.ts)
- [apps/x/packages/shared/src/turns.ts](apps/x/packages/shared/src/turns.ts)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used across the Rowboat ecosystem (Desktop, Web, and CLI).

## Core Concepts & Domain Terms

### Brain
The central knowledge graph of Rowboat, which indexes a user's work (email, meetings, Slack, assistant conversations) into a living, Obsidian-style backlinked knowledge graph [README.md:61-63](). This graph is stored as plain Markdown files on the user's machine [README.md:177-179]().

### Workspace
The local directory (`~/.rowboat`) where all of Rowboat's data, including the knowledge graph, configurations, and session logs, are stored [apps/x/packages/shared/src/ipc.ts:158-162](). This adheres to the local-first philosophy.
Sources: [README.md:177-179](), [apps/x/packages/shared/src/ipc.ts:158-162]()

### Turn
A fundamental unit of agent execution, representing all work initiated by a single user input or steering message. A turn includes model requests, tool calls, permission checks, and ultimately, a final response or suspension [apps/x/packages/core/docs/turn-runtime-design.md:64-77]().
*   **Implementation:** The `TurnRuntime` class orchestrates the execution of a turn [apps/x/packages/core/src/runtime/turns/runtime.ts:86-126]().
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:64-77](), [apps/x/packages/core/src/runtime/turns/runtime.ts:86-126]()

### Session
A higher-level concept that groups related turns into a continuous conversation. Sessions manage turn ordering, queued user messages, context construction, and pruning [apps/x/packages/core/docs/turn-runtime-design.md:81-95](). A turn can optionally belong to a session via `sessionId` [apps/x/packages/core/src/runtime/turns/runtime.ts:165-165]().
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:81-95](), [apps/x/packages/core/src/runtime/turns/runtime.ts:165-165]()

### `reduceTurn`
A pure function that reconstructs the current state of a turn by replaying its append-only JSONL event log from the beginning [apps/x/packages/core/docs/turn-runtime-design.md:112-113](). This function is crucial for crash recovery and deterministic state reconstruction [apps/x/packages/core/docs/turn-runtime-design.md:29-30]().
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:29-30](), [apps/x/packages/core/docs/turn-runtime-design.md:112-113]()

### Durable Barrier
A principle in the turn runtime design where any event representing an intent to perform an external side effect is successfully appended to the turn's JSONL log *before* the side effect begins [apps/x/packages/core/docs/turn-runtime-design.md:144-146](). This ensures conservative recovery semantics after interruptions [apps/x/packages/core/docs/turn-runtime-design.md:156-157]().
Sources: [apps/x/packages/core/docs/turn-runtime-design.md:144-146](), [apps/x/packages/core/docs/turn-runtime-design.md:156-157]()

### Skipper / Quick Ask
A global, floating companion window that allows users to quickly interact with Rowboat from anywhere on their desktop [apps/x/apps/main/src/ipc.ts:35-49](). It can be summoned via a global keyboard shortcut (e.g., `⌥⇧Space`) [apps/x/packages/shared/src/quick-ask-shortcut.js:1-1]().
*   **Implementation:** The `quick-ask.ts` module in the main process manages its lifecycle, positioning, and state [apps/x/apps/main/src/ipc.ts:35-49](). The `QuickAskSubmitPayload` schema defines the data submitted from the Quick Ask bar [apps/x/packages/shared/src/ipc.ts:56-86]().
Sources: [apps/x/apps/main/src/ipc.ts:35-49](), [apps/x/packages/shared/src/quick-ask-shortcut.js:1-1](), [apps/x/packages/shared/src/ipc.ts:56-86]()

### Code Mode
A feature that allows users to delegate coding tasks to AI agents (e.g., Claude Code or Codex) within Rowboat. It provides a dedicated UI for code sessions, git integration, and terminals [README.md:107-109]().
*   **Implementation:** The `CodeView` component renders the UI [apps/x/apps/renderer/src/App.tsx:53-53](), and the `CodeSessionService` in `@x/core` manages the underlying sessions [apps/x/apps/main/src/ipc.ts:77-77]().
Sources: [README.md:107-109](), [apps/x/apps/renderer/src/App.tsx:53-53](), [apps/x/apps/main/src/ipc.ts:77-77]()

### ACP (Agent Client Protocol)
The protocol used for communication between Rowboat and coding agents in Code Mode. It defines how agents receive instructions, execute commands, and report their status [apps/x/packages/shared/src/code-mode.js:30-30]().
Sources: [apps/x/packages/shared/src/code-mode.js:30-30]()

### Engine Manifest
A configuration file that describes the available coding engines (e.g., Claude Code, Codex) and how to provision them. Engines are provisioned into `~/.rowboat/engines` [apps/x/apps/main/src/ipc.ts:74-74]().
Sources: [apps/x/apps/main/src/ipc.ts:74-74]()

### Spaces
A collaborative feature within Rowboat, backed by the Harbor server, enabling shared workspaces and real-time interaction [apps/x/apps/renderer/src/App.tsx:42-42]().
*   **UI:** The `SpacesView` component renders the Spaces interface [apps/x/apps/renderer/src/App.tsx:42-42]().
*   **Client:** The `@x/core` spaces client handles communication with the Harbor server [apps/x/packages/core/src/spaces/client.ts:1-1]().
Sources: [apps/x/apps/renderer/src/App.tsx:42-42](), [apps/x/packages/core/src/spaces/client.ts:1-1]()

### Harbor
The backend server that powers the collaborative Spaces feature. It implements the Spaces Protocol, handling real-time updates, data storage (Postgres), and merge conflicts [apps/harbor/CONTRACT.md:1-3]().
*   **Architecture:** Features a single core service with HTTP, WebSocket, and MCP interfaces [apps/harbor/CONTRACT.md:15-18]().
*   **Storage:** Uses a Postgres-only driver for persistence [apps/harbor/CONTRACT.md:80-81]().
Sources: [apps/harbor/CONTRACT.md:1-81]()

### Change Set
In the context of Harbor, a change set represents a collection of modifications to a Space's content. These are processed by the merge engine to resolve conflicts [apps/harbor/CONTRACT.md:81-82]().
Sources: [apps/harbor/CONTRACT.md:81-82]()

### Merge Engine
A line-level three-way merge engine implemented in Harbor (`merge.ts`) that resolves conflicts in collaborative Spaces. This exact engine is designed to ship in the real Harbor server [apps/harbor/CONTRACT.md:20-22]().
Sources: [apps/harbor/CONTRACT.md:20-22]()

### Mini App
Customizable work surfaces built within Rowboat that can access tools and integrations. Users can build, share, and publish their own Mini Apps [README.md:115-118]().
*   **Implementation:** Managed by the apps server and host API in `@x/core` [apps/x/apps/main/src/ipc.ts:117-118]().
Sources: [README.md:115-118](), [apps/x/apps/main/src/ipc.ts:117-118]()

### Skill
A predefined capability or set of instructions that an agent can perform. Skills are part of the agent assembly process and can include things like code-with-agents, spaces interaction, or app navigation [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts:1-1]().
Sources: [apps/x/packages/core/src/runtime/assembly/spawn-agent.ts:1-1]()

### Tool Domain
A categorization of tools based on their functionality (e.g., `files`, `memory`, `mcp`, `composio`, `browser`, `code`). This helps in managing permissions and tool discovery [apps/x/packages/shared/src/ipc.ts:5-5]().
Sources: [apps/x/packages/shared/src/ipc.ts:5-5]()

### Permission Classifier
A component responsible for classifying tool usage requests and determining if human approval is required or if a request can be auto-approved based on configured policies [apps/x/packages/core/src/runtime/turns/runtime.ts:78-78]().
Sources: [apps/x/packages/core/src/runtime/turns/runtime.ts:78-78]()

### Wiki Link
A Markdown-based internal link format used within Rowboat's knowledge graph to connect notes and other resources. These links are rewritten and managed by the workspace [apps/x/apps/renderer/src/lib/wiki-links.ts:57]().
Sources: [apps/x/apps/renderer/src/lib/wiki-links.ts:57]()

### Frontmatter
Metadata embedded at the beginning of Markdown files, typically in YAML format, used to define properties like tags, titles, or other structured data for notes [apps/x/apps/renderer/src/lib/frontmatter.ts:83-83]().
Sources: [apps/x/apps/renderer/src/lib/frontmatter.ts:83-83]()

### Base / View
A structured data view within Rowboat, similar to a database table or spreadsheet, built on top of Markdown files. `BasesView` is the component that renders these views [apps/x/apps/renderer/src/App.tsx:21-21]().
Sources: [apps/x/apps/renderer/src/App.tsx:21-21]()

### Live Note
A note that automatically updates its content based on real-time events, such as meeting transcriptions or ongoing conversations [apps/x/apps/renderer/src/App.tsx:39-39]().
*   **Implementation:** The `LiveNotesView` component displays live notes [apps/x/apps/renderer/src/App.tsx:39-39]().
Sources: [apps/x/apps/renderer/src/App.tsx:39-39]()

### Meeting Prep
An agent-driven feature that automatically prepares users for upcoming meetings by summarizing relevant context from their knowledge graph [README.md:98-99]().
Sources: [README.md:98-99]()

### MCP (Model Context Protocol)
An open protocol used by Rowboat to connect AI agents to external tools and services [README.md:188-190]().
*   **MCP Server:** A process that exposes tools to the Rowboat runtime [apps/x/apps/main/src/ipc.ts:13-13]().
*   **Tool Discovery:** Handled via the `mcp:listTools` IPC channel which returns a `ListToolsResponse` [apps/x/packages/shared/src/ipc.ts:5-5]().
Sources: [README.md:188-190](), [apps/x/apps/main/src/ipc.ts:13-13](), [apps/x/packages/shared/src/ipc.ts:5-5]()

### Composio
An integration platform that provides a catalog of pre-built tools for AI agents to interact with various third-party services (e.g., Slack, GitHub) [apps/x/apps/main/src/ipc.ts:114-114]().
*   **Integration:** Handled by `composioHandler` in the main process [apps/x/apps/main/src/ipc.ts:114-114]().
Sources: [apps/x/apps/main/src/ipc.ts:114-114]()

### PTT (Push-To-Talk)
A feature allowing users to activate voice input by holding down a specific key (e.g., `Right ⌘` on macOS or `Right Ctrl` on Windows) [apps/x/packages/shared/src/ptt-key.js:1-1]().
*   **Implementation:** The `initPtt` function in the main process sets up the global keyboard hook [apps/x/apps/main/src/ipc.ts:28-28]().
Sources: [apps/x/packages/shared/src/ptt-key.js:1-1](), [apps/x/apps/main/src/ipc.ts:28-28]()

### Service Logger
A mechanism for logging events and activities from various Rowboat services, often used for debugging and auditing. These logs can be stored as JSONL event logs [apps/x/packages/shared/src/service-events.js:1-1]().
Sources: [apps/x/packages/shared/src/service-events.js:1-1]()

### Credit Exhaustion
An event that occurs when a user's allocated credits for using hosted AI models or services run out. Rowboat handles this by displaying billing error dialogs and dispatching specific events [apps/x/apps/renderer/src/App.tsx:78-81]().
Sources: [apps/x/apps/renderer/src/App.tsx:78-81]()

---

## Natural Language to Code Entity Space

This diagram illustrates how high-level concepts in Rowboat map to specific code entities and their interactions.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_Brain["Brain (Knowledge Graph)"]
        NL_Workspace["Workspace (~/.rowboat)"]
        NL_Turn["Turn (Agent Interaction)"]
        NL_Session["Session (Conversation Context)"]
        NL_QuickAsk["Skipper / Quick Ask"]
        NL_CodeMode["Code Mode"]
        NL_Spaces["Spaces (Collaboration)"]
        NL_Harbor["Harbor (Spaces Server)"]
        NL_MiniApp["Mini App"]
        NL_Skill["Skill"]
        NL_ToolDomain["Tool Domain"]
        NL_PermissionClassifier["Permission Classifier"]
        NL_WikiLink["Wiki Link"]
        NL_Frontmatter["Frontmatter"]
        NL_BaseView["Base / View"]
        NL_LiveNote["Live Note"]
        NL_MeetingPrep["Meeting Prep"]
        NL_MCP["MCP (Model Context Protocol)"]
        NL_Composio["Composio"]
        NL_PTT["PTT (Push-To-Talk)"]
        NL_ServiceLogger["Service Logger"]
        NL_CreditExhaustion["Credit Exhaustion"]
    end

    subgraph "Code Entities & Files"
        CE_WorkspaceRoot["workspace:getRoot (ipc.ts)"]
        CE_TurnRuntime["TurnRuntime (runtime.ts)"]
        CE_ReduceTurn["reduceTurn (turns.ts)"]
        CE_SessionBusEvent["SessionBusEvent (sessions.ts)"]
        CE_QuickAskSubmitPayload["QuickAskSubmitPayload (ipc.ts)"]
        CE_CodeView["CodeView (App.tsx)"]
        CE_CodeSessionService["CodeSessionService (ipc.ts)"]
        CE_EngineProvisioner["ensureEngine (ipc.ts)"]
        CE_SpacesView["SpacesView (App.tsx)"]
        CE_SpacesClient["@x/core/spaces/client.ts"]
        CE_HarborContract["CONTRACT.md"]
        CE_HarborService["service.ts (Harbor)"]
        CE_MergeEngine["merge.ts (Harbor)"]
        CE_AppsServer["appsServer (ipc.ts)"]
        CE_AgentResolver["IAgentResolver (runtime.ts)"]
        CE_ToolRegistry["IToolRegistry (runtime.ts)"]
        CE_PermissionClassifier["IPermissionClassifier (runtime.ts)"]
        CE_WikiLinksLib["lib/wiki-links.ts"]
        CE_FrontmatterLib["lib/frontmatter.ts"]
        CE_BasesView["BasesView (App.tsx)"]
        CE_LiveNotesView["LiveNotesView (App.tsx)"]
        CE_MeetingDetector["meetings/detector.js"]
        CE_MCPListTools["mcp:listTools (ipc.ts)"]
        CE_ComposioHandler["composioHandler (ipc.ts)"]
        CE_InitPTT["initPtt (ipc.ts)"]
        CE_ServiceEvents["service-events.js"]
        CE_BillingErrorDialog["BillingErrorDialog (App.tsx)"]
        CE_DispatchCreditExhausted["dispatchCreditExhausted (App.tsx)"]
    end

    NL_Brain --> CE_WorkspaceRoot
    NL_Workspace --> CE_WorkspaceRoot
    NL_Turn --> CE_TurnRuntime
    NL_Turn --> CE_ReduceTurn
    NL_Session --> CE_SessionBusEvent
    NL_QuickAsk --> CE_QuickAskSubmitPayload
    NL_CodeMode --> CE_CodeView
    NL_CodeMode --> CE_CodeSessionService
    NL_CodeMode --> CE_EngineProvisioner
    NL_Spaces --> CE_SpacesView
    NL_Spaces --> CE_SpacesClient
    NL_Harbor --> CE_HarborContract
    NL_Harbor --> CE_HarborService
    NL_Harbor --> CE_MergeEngine
    NL_MiniApp --> CE_AppsServer
    NL_Skill --> CE_AgentResolver
    NL_ToolDomain --> CE_ToolRegistry
    NL_PermissionClassifier --> CE_PermissionClassifier
    NL_WikiLink --> CE_WikiLinksLib
    NL_Frontmatter --> CE_FrontmatterLib
    NL_BaseView --> CE_BasesView
    NL_LiveNote --> CE_LiveNotesView
    NL_MeetingPrep --> CE_MeetingDetector
    NL_MCP --> CE_MCPListTools
    NL_Composio --> CE_ComposioHandler
    NL_PTT --> CE_InitPTT
    NL_ServiceLogger --> CE_ServiceEvents
    NL_CreditExhaustion --> CE_BillingErrorDialog
    NL_CreditExhaustion --> CE_DispatchCreditExhausted
```
Sources: [apps/x/packages/shared/src/ipc.ts:56-86](), [apps/x/packages/shared/src/ipc.ts:5-5](), [apps/x/packages/shared/src/ipc.ts:158-162](), [apps/x/packages/shared/src/turns.ts:32-32](), [apps/x/packages/shared/src/sessions.js:22-22](), [apps/x/packages/shared/src/service-events.js:1-1](), [apps/x/packages/shared/src/ptt-key.js:1-1](), [apps/x/apps/renderer/src/App.tsx:21-21](), [apps/x/apps/renderer/src/App.tsx:39-39](), [apps/x/apps/renderer/src/App.tsx:42-42](), [apps/x/apps/renderer/src/App.tsx:53-53](), [apps/x/apps/renderer/src/App.tsx:78-81](), [apps/x/apps/renderer/src/lib/wiki-links.ts:57](), [apps/x/apps/renderer/src/lib/frontmatter.ts:83-83](), [apps/x/apps/main/src/ipc.ts:13-13](), [apps/x/apps/main/src/ipc.ts:28-28](), [apps/x/apps/main/src/ipc.ts:74-74](), [apps/x/apps/main/src/ipc.ts:77-77](), [apps/x/apps/main/src/ipc.ts:114-114](), [apps/x/apps/main/src/ipc.ts:117-118](), [apps/x/packages/core/docs/turn-runtime-design.md:29-30](), [apps/x/packages/core/src/runtime/turns/runtime.ts:78-78](), [apps/x/packages/core/src/runtime/turns/runtime.ts:86-126](), [apps/x/packages/core/src/runtime/turns/runtime.ts:73-73](), [apps/x/packages/core/src/runtime/turns/runtime.ts:75-75](), [apps/x/packages/core/src/spaces/client.ts:1-1](), [apps/x/packages/core/src/meetings/detector.js:1-1](), [apps/harbor/CONTRACT.md:1-3](), [apps/harbor/CONTRACT.md:15-18](), [apps/harbor/CONTRACT.md:20-22]()

---

## Configuration & Infrastructure

| Term | Description | File Pointer |
| :--- | :--- | :--- |
| `ModelRef` | A unique identifier for an LLM (e.g., `openai:gpt-4o`). | [apps/x/packages/shared/src/ipc.ts:7-7]() |
| `mcp.json` | Configuration file for Model Context Protocol servers. | [apps/x/apps/renderer/src/components/settings-dialog.tsx:88-92]() |
| `Composio` | Integration platform for 3rd party services like Slack/GitHub tools. | [apps/x/apps/main/src/ipc.ts:114-114]() |
| `WorkDir` | The directory where local data is stored, defined in core config. | [apps/x/apps/main/src/ipc.ts:11-11]() |
| `RelPath` | A string type representing a path relative to the workspace root. | [apps/x/packages/shared/src/ipc.ts:4-4]()

### RAG (Retrieval-Augmented Generation)
A technique where the agent retrieves relevant documents before generating a response.
*   **Data Sources:** Configurations that point to external data like `gmail`, `slack`, or `github` [apps/x/packages/shared/src/ipc.ts:113-122]().
Sources: [apps/x/packages/shared/src/ipc.ts:113-122]()

### Live Notes
Notes that stay updated automatically by tracking topics or events across synced services [README.md:98-99]().
*   **Implementation:** The `LiveNoteSchema` defines the structure of live notes [apps/x/packages/shared/src/ipc.ts:11-11]().
Sources: [README.md:98-99](), [apps/x/packages/shared/src/ipc.ts:11-11]()