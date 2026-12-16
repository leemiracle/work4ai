<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 12 Web and Vis Frontends · fetched 2026-11-19 -->

# Web and Vis Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/ai-elements/context.tsx](web/src/components/ai-elements/context.tsx)
- [web/src/features/chat/chat-workspace-container.tsx](web/src/features/chat/chat-workspace-container.tsx)
- [web/src/features/chat/chat.tsx](web/src/features/chat/chat.tsx)
- [web/src/features/chat/components/activity-status-indicator.tsx](web/src/features/chat/components/activity-status-indicator.tsx)
- [web/src/features/chat/components/chat-conversation.tsx](web/src/features/chat/components/chat-conversation.tsx)
- [web/src/features/chat/components/chat-prompt-composer.tsx](web/src/features/chat/components/chat-prompt-composer.tsx)
- [web/src/features/chat/components/prompt-toolbar/index.tsx](web/src/features/chat/components/prompt-toolbar/index.tsx)
- [web/src/features/chat/components/prompt-toolbar/toolbar-changes.tsx](web/src/features/chat/components/prompt-toolbar/toolbar-changes.tsx)

</details>



This page provides a high-level technical overview of the browser-based frontends (`web/` and `vis/`) and their corresponding Python backends within the Kimi CLI codebase. These frontends offer rich graphical user interfaces for interacting directly with the Kimi agent, monitoring its execution, and inspecting session traces.

---

## Web UI Session Management

The Web UI's chat experience relies on real-time session management centered around the `useSessionStream` React hook. This hook establishes and maintains the WebSocket transport layer for the Wire Protocol, enabling bidirectional communication between the browser client and the FastAPI backend.

The hook handles the transformation of raw Wire events into `LiveMessage` structures [web/src/features/chat/chat.tsx:39](), updates application states like chat status, token usage, and context metrics [web/src/features/chat/chat.tsx:37-57](), and integrates with session lifecycle APIs via `ChatWorkspaceContainer` [web/src/features/chat/chat-workspace-container.tsx:104-129]().

For a detailed explanation of the `useSessionStream` hook architecture, WebSocket transport, `LiveMessage` transformation, and state management, see [Web UI Session Management](#12.1).

Title: "WebSessionStreamArchitecture"
```mermaid
graph TD
    UI["ChatWorkspaceContainer [web/src/features/chat/chat-workspace-container.tsx]"]
    Hook["useSessionStream [web/src/hooks/useSessionStream.ts]"]
    WS["WebSocket Transport"]
    Backend["FastAPI Backend Worker"]

    UI -->|"Calls"| Hook
    Hook -->|"Opens"| WS
    WS -->|"Wire Events"| Backend
    Backend -->|"Stream Messages"| WS
    WS -->|"Transforms to LiveMessage"| Hook
```
Sources: [web/src/features/chat/chat.tsx:37-57](), [web/src/features/chat/chat-workspace-container.tsx:104-129]()

---

## Web UI Component Architecture

The Web UI is structured around a hierarchy of modular React components. The root chat view is orchestrated by `ChatWorkspace` [web/src/features/chat/chat.tsx:99-127](), which is wrapped by `ChatWorkspaceContainer` to isolate high-frequency state updates [web/src/features/chat/chat-workspace-container.tsx:1-12]() and prevent unnecessary re-renders of the sidebar.

Key component modules include:
- **`ChatWorkspace`**: Coordinates main chat layout, dialog overlays, and header statuses [web/src/features/chat/chat.tsx:99-127]().
- **`ChatConversation`**: Renders virtualized message lists and handles scroll behavior [web/src/features/chat/components/chat-conversation.tsx:43-56]().
- **`ChatPromptComposer`**: Manages prompt input, media attachments, file mentions, and slash commands [web/src/features/chat/components/chat-prompt-composer.tsx:74-95]().
- **`PromptToolbar`**: Displays real-time activity indicators [web/src/features/chat/components/activity-status-indicator.tsx:46-53](), Git diff stats [web/src/features/chat/components/prompt-toolbar/toolbar-changes.tsx:21-24](), queue status, and context utilization [web/src/components/ai-elements/context.tsx:58-91]().
- **Dialogs**: Manages interactive tool approvals (`ApprovalDialog`) and user queries (`QuestionDialog`) [web/src/features/chat/chat.tsx:24-25]().

For a detailed breakdown of the component hierarchy, see [Web UI Component Architecture](#12.2).

Title: "WebUIComponentHierarchy"
```mermaid
graph TD
    Container["ChatWorkspaceContainer [web/src/features/chat/chat-workspace-container.tsx]"]
    Workspace["ChatWorkspace [web/src/features/chat/chat.tsx]"]
    Conversation["ChatConversation [web/src/features/chat/components/chat-conversation.tsx]"]
    Composer["ChatPromptComposer [web/src/features/chat/components/chat-prompt-composer.tsx]"]
    Toolbar["PromptToolbar [web/src/features/chat/components/prompt-toolbar/index.tsx]"]

    Container -->|"Renders"| Workspace
    Workspace -->|"Contains"| Conversation
    Workspace -->|"Contains"| Composer
    Composer -->|"Contains"| Toolbar
```
Sources: [web/src/features/chat/chat.tsx:24-25](), [web/src/features/chat/chat.tsx:99-127](), [web/src/features/chat/chat-workspace-container.tsx:1-12](), [web/src/features/chat/components/chat-conversation.tsx:43-56](), [web/src/features/chat/components/chat-prompt-composer.tsx:74-95](), [web/src/features/chat/components/prompt-toolbar/index.tsx:38-48](), [web/src/features/chat/components/activity-status-indicator.tsx:46-53]()

---

## Web Backend and Worker Processes

The Web UI is powered by a FastAPI backend application that serves REST endpoints, handles static assets, and coordinates execution worker processes spawned via the `kimi web` CLI command.

Key architectural aspects include:
- **FastAPI Web App**: Exposes REST and WebSocket endpoints for session management, file uploads, and configuration [src/kimi_cli/web/app.py]().
- **Configuration & Open-In APIs**: Manages dynamic preferences and external editor integrations [src/kimi_cli/web/api/config.py](), [src/kimi_cli/web/api/open_in.py]().
- **Session Runner Workers**: Asynchronously runs agent loop instances using the `kimi __web-worker` internal command to keep the server responsive.

For an in-depth look at the backend routes and worker models, see [Web Backend and Worker Processes](#12.3).

Sources: [src/kimi_cli/web/app.py](), [src/kimi_cli/web/api/config.py](), [src/kimi_cli/web/api/open_in.py]()

---

## Vis - Agent Tracing Visualizer

The `vis/` frontend provides a dedicated Agent Tracing Visualizer dashboard for inspecting historical session traces and debugging agent decision-making. Launched via `kimi vis`, it communicates with a FastAPI backend located under `src/kimi_cli/vis`.

Key features include:
- **Wire Event Timeline**: Chronological browsing of protocol messages and tool executions [docs/en/reference/kimi-vis.md:49-51]().
- **Context Viewer**: Inspection of active session context stacks and prompt parameters [docs/en/reference/kimi-vis.md:53-54]().
- **Session Explorer**: Directory scanning and trace navigation [docs/en/reference/kimi-vis.md:56-62]().
- **Export/Import Utilities**: Packaging and restoring session state archives [docs/en/reference/kimi-vis.md:65-75]().

Title: "VisFrontendBackendInteraction"
```mermaid
graph TD
    User["User (Browser)"]
    VisFrontend["vis/ Frontend [vis/src/App.tsx]"]
    VisBackend["src/kimi_cli/vis/app.py"]
    SessionsAPI["src/kimi_cli/vis/api/sessions.py"]
    KimiShareDir["~/.kimi/ (Session Data)"]

    User -- "Accesses" --> VisFrontend
    VisFrontend -- "HTTP Requests" --> VisBackend
    VisBackend -- "Includes" --> SessionsAPI
    SessionsAPI -- "Calls _scan_session_dir()" --> KimiShareDir
    SessionsAPI -- "Parses wire via parse_wire_file_line()" --> KimiShareDir
```
Sources: [docs/en/reference/kimi-vis.md:1-79](), [src/kimi_cli/vis/api/sessions.py:1-687](), [src/kimi_cli/vis/app.py](), [vis/src/App.tsx]()

For a comprehensive guide, see [Vis - Agent Tracing Visualizer](#12.4).

---

