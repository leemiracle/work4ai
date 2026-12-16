<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 3 Chat Interface · fetched 2026-11-16 -->

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/AppDelegate.swift](Packages/OsaurusCore/AppDelegate.swift)
- [Packages/OsaurusCore/Managers/Chat/ChatTabLayoutStore.swift](Packages/OsaurusCore/Managers/Chat/ChatTabLayoutStore.swift)
- [Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift](Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift)
- [Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift](Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift)
- [Packages/OsaurusCore/Resources/Localizable.xcstrings](Packages/OsaurusCore/Resources/Localizable.xcstrings)
- [Packages/OsaurusCore/Tests/Chat/ChatTabLayoutPersistenceTests.swift](Packages/OsaurusCore/Tests/Chat/ChatTabLayoutPersistenceTests.swift)
- [Packages/OsaurusCore/Tests/Chat/ChatWindowStateInspectorTests.swift](Packages/OsaurusCore/Tests/Chat/ChatWindowStateInspectorTests.swift)
- [Packages/OsaurusCore/Views/Chat/ChatEmptyState.swift](Packages/OsaurusCore/Views/Chat/ChatEmptyState.swift)
- [Packages/OsaurusCore/Views/Chat/ChatSessionSidebar.swift](Packages/OsaurusCore/Views/Chat/ChatSessionSidebar.swift)
- [Packages/OsaurusCore/Views/Chat/ChatTabStripView.swift](Packages/OsaurusCore/Views/Chat/ChatTabStripView.swift)
- [Packages/OsaurusCore/Views/Chat/ChatView.swift](Packages/OsaurusCore/Views/Chat/ChatView.swift)
- [Packages/OsaurusCore/Views/Chat/FloatingInputCard.swift](Packages/OsaurusCore/Views/Chat/FloatingInputCard.swift)
- [Packages/OsaurusCore/Views/Chat/ProjectNamePromptSheet.swift](Packages/OsaurusCore/Views/Chat/ProjectNamePromptSheet.swift)
- [Packages/OsaurusCore/Views/Common/SharedHeaderComponents.swift](Packages/OsaurusCore/Views/Common/SharedHeaderComponents.swift)
- [Packages/OsaurusCore/Views/Identity/OsaurusIDSection.swift](Packages/OsaurusCore/Views/Identity/OsaurusIDSection.swift)
- [Packages/OsaurusCore/Views/Workspaces/WorkspaceSheets.swift](Packages/OsaurusCore/Views/Workspaces/WorkspaceSheets.swift)

</details>



This page provides an architectural overview of the chat UI system in Osaurus, describing how per-window isolation (`ChatWindowState`), conversation management (`ChatSession`), user input (`FloatingInputCard`), history management (`ChatSessionSidebar`), and the message rendering pipeline fit together.

As a parent page, this document outlines high-level responsibilities and subsystem relationships. For deep technical details, consult the child pages: [ChatSession and Conversation State](#3.1), [Message Rendering Pipeline](#3.2), [User Input and FloatingInputCard](#3.3), [Chat History Sidebar](#3.4), and [Attachments and Document Parsing](#3.5).

---

## System Overview

Osaurus's chat interface is designed for isolation, performance, and modularity. Each chat window is an independent unit managed by `ChatWindowManager`, which orchestrates native `NSWindow` instances and attaches each to a distinct `ChatWindowState` and `ChatSession`. This separation enables multiple concurrent conversations with per-window state and custom agent bindings [Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift:9-172]().

Streaming token updates from the AI model are high-frequency events. To avoid excessive UI re-renders, these updates are handled within a dedicated `VisibleBlocksStore`, ensuring only the message display subtree updates during generation, keeping the entirety of the chat UI smooth and responsive [Packages/OsaurusCore/Views/Chat/ChatView.swift:21-25]().

**Chat Interface: Core Component Relationships**

```mermaid
graph TD
  CWM["ChatWindowManager"] --> CWS["ChatWindowState\n(per-window isolation)"]
  CWS --> CS["ChatSession\n(conversation state)"]
  CWS --> theme["ThemeProtocol\n(agent-specific)"]
  CWS --> FSess["filteredSessions: [ChatSessionData] (session lookup)"]

  CS --> turns["turns: [ChatTurn] (message history)"]
  CS --> vbs["VisibleBlocksStore\n(derived UI blocks)"]
  CS --> csm["ChatSessionsManager.shared\n(persistence)"]

  CV["ChatView.swift"] --> CWS
  CV --> FIC["FloatingInputCard\n(user input UI)"]
  CV --> MTR["MessageTableRepresentable\n(NSTableView adapter)"]

  MTR --> NMV["NativeMessageCellView"]
  NMV --> NMBV["NativeBlockViews (markdown, tools, charts, thinking)"]
```

Sources: `[Packages/OsaurusCore/Views/Chat/ChatView.swift:21-25]()`, `[Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift:1-152]()`, `[Packages/OsaurusCore/Managers/Chat/ChatWindowManager.swift:1-172]()`


---

## ChatWindowState: Per-Window Isolation

Each chat window maintains an independent `ChatWindowState` instance, which isolates it from global singletons and shared state. This class acts as a container for the currently active conversation (`ChatSession`), the window's assigned local or remote agent ID, UI presentation states, cached theme configurations, remote-agent connection phases, and peer metadata [Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift:1-152]().

### Key Responsibilities and Properties

| Property | Description | Code Reference |
|----------|-------------|----------------|
| `windowId` | Unique stable identifier for this window, used by `ChatWindowManager` for lifecycle | `[ChatWindowState.swift:14-24]()` |
| `session` | The current `ChatSession` instance driving the conversation shown in this window | `[ChatWindowState.swift:141-152]()` |
| `agentId` | UUID of the assigned local agent for managing contextual bindings | `[ChatWindowState.swift:80-97]()` |
| `theme` | The visual theme protocol instance scoped to the active agent | `[ChatWindowState.swift:140-149]()` |
| `remoteAgentConnectionPhase` | Tracks Mode 2 (Remote Agent) connection lifecycle phases: idle, connecting, connected, failed | `[ChatWindowState.swift:16-32]()` |
| `pinnedRemoteAgentAvatar` | Resolved mascot ID for the connected remote agent, used in UI branding | `[ChatWindowState.swift:93-110]()` |

`ChatWindowState` also manages window-level UI state such as sidebar widths, inspectors, tab management, and composer lock states for remote contexts.

Sources: `[Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift:1-152]()`, `[Packages/OsaurusCore/Views/Chat/ChatView.swift:55-85]()`

---

## 3.1 ChatSession and Conversation State

The `ChatSession` class is the core conversation manager. It owns the live conversation history, sending lifecycle, prompt composition, model selection, context budgeting, and conversation compaction. It publishes observable properties consumed by UI components and manages the prompt queue and capability toggling [Packages/OsaurusCore/Views/Chat/ChatView.swift:141-181]().

The session integrates with collective systems like `ChatSessionsManager` (persistence), and it supports an empty-state experience driven by `ChatEmptyState`, which animates greeting and model discovery workflows [Packages/OsaurusCore/Views/Chat/ChatEmptyState.swift:40-160]().

For full details about published properties, lifecycle methods (`send`, `stop`, `reset`), capability handling, prompt compaction, and persistence, see the dedicated child page [ChatSession and Conversation State](#3.1).

Sources: `[Packages/OsaurusCore/Views/Chat/ChatView.swift:141-181]()`, `[Packages/OsaurusCore/Views/Chat/ChatEmptyState.swift:45-153]()`

---

## 3.2 Message Rendering Pipeline

The pipeline for rendering chat messages transforms `ChatTurn` model events and streaming token updates into an array of `ContentBlock` structures. These blocks are then rendered inside an `NSTableView` wrapped by `MessageTableRepresentable`. This approach balances efficiency and composability on macOS [Packages/OsaurusCore/Views/Chat/ChatView.swift:21-25]().

Specialized SwiftUI/NSView subclasses handle various content types:

- `NativeMessageCellView`: cell-level rendering coordinating subviews
- `NativeMarkdownView`: renders markdown formatted text
- `NativeToolCallGroupView`: manages inline tool call outputs
- `NativeThinkingView`: displays generation state animations
- `NativeChartView`: renders embedded charts
- `BlockMemoizer`: memoizes content blocks for rendering performance
- Streaming token deltas are incrementally processed to update visible content without full reloads

For implementation details on this layered rendering approach and streaming handling, see [Message Rendering Pipeline](#3.2).

Sources: `[Packages/OsaurusCore/Views/Chat/ChatView.swift:21-25]()`

---

## 3.3 User Input and FloatingInputCard

User input is handled by `FloatingInputCard`, a rich SwiftUI view with a polished glass-morphism design. It supports text editing, multi-attachment drag/drop, slash commands, model selection popovers, capability toggling, token count display, and voice input controls [Packages/OsaurusCore/Views/Chat/FloatingInputCard.swift:14-124]().

The card also handles:

- Queued user messages during AI streaming (`QueuedSend`)
- Integration of one-off skill attachments
- Model continuity warnings upon mid-chat model switches
- Contextual UI state like privacy review sheets and session spend attribution
- Callbacks for send, stop, cancel queued sends, screen capture, and AI title generation

For full details on the card's bindings, input flow, and voice integration, see [User Input and FloatingInputCard](#3.3).

Sources: `[Packages/OsaurusCore/Views/Chat/FloatingInputCard.swift:1-127]()`

---

## 3.4 Chat History Sidebar

The chat history sidebar, implemented in `ChatSessionSidebar`, shows a list of past chat sessions filtered by agent or project lenses. It manages session selection, source filtering, full-text searches, renaming, deletion, and importing/exporting features [Packages/OsaurusCore/Views/Chat/ChatSessionSidebar.swift]().

It uses several shared observable stores for activity detection, roster presence, remote agents, and workspace state, providing a unified sidebar UI across chat windows. The sidebar interacts closely with session lifecycle controls such as stop commands and new tab creation.

For detailed sidebar operations including database interactions and export formats, see [Chat History Sidebar](#3.4).

Sources: `[Packages/OsaurusCore/Views/Chat/ChatSessionSidebar.swift:1-126]()`

---

## 3.5 Attachments and Document Parsing

Attachments in chats support document ingestion, format parsing, and spillover store management. The model `Attachment` is complemented by UI elements like `DocumentChip` and `PastedContentSheet`. Parsing adapters handle PPTX, XLSX, CSV, PDF, and rich text formats, registered via `DocumentFormatRegistry` [Packages/OsaurusCore/Views/Chat/FloatingInputCard.swift:17]().

The subsystem converts attachments into prompt context blocks for conversation grounding, efficiently managing attachment blob storage beyond immediate memory pressure.

For a complete breakdown of attachment models, parsing flows, and UI integration, see [Attachments and Document Parsing](#3.5).

Sources: `[Packages/OsaurusCore/Views/Chat/FloatingInputCard.swift:17]()`

---

## Peer Discovery and Remote Agents

Osaurus supports local network peer discovery and remote agent interactions via Bonjour (mDNS) and persistent relay tunnels, enabling multi-peer collaboration and agent sharing.

```mermaid
graph LR
  BA["BonjourAdvertiser"] -- "publishes _osaurus._tcp" --> MDNS["mDNS Service"]
  MDNS -- "discovered by" --> BB["BonjourBrowser"]
  BB -- "updates" --> CWS["ChatWindowState (Mode 2)"]
  CWS -- "connects via" --> RP["RemoteProviderService"]
```

- `BonjourBrowser` discovers LAN peers and integrates live discoveries into the UI.
- `PairedRelayAgent` represents connected remote agents reachable via relay tunnels.
- Cryptographic validation prevents peer spoofing, preserving secure agent channels.

Sources: `[Packages/OsaurusCore/Networking/BonjourBrowser.swift:17-149]()`, `[Packages/OsaurusCore/Managers/Chat/ChatWindowState.swift:89-93]()`

---

This overview describes the major components powering Osaurus's AI chat interface. For comprehensive technical detail and usage patterns, please consult the linked child pages.

---

