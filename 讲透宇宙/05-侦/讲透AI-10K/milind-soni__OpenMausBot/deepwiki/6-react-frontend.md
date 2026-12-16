<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 6 React Frontend · fetched 2026-11-19 -->

# React Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/bridge-contract.json](electron/bridge-contract.json)
- [electron/main.mjs](electron/main.mjs)
- [electron/preload-contract.node-test.mjs](electron/preload-contract.node-test.mjs)
- [electron/preload.cjs](electron/preload.cjs)
- [electron/save-file.mjs](electron/save-file.mjs)
- [electron/save-file.node-test.mjs](electron/save-file.node-test.mjs)
- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/App.tsx](src/App.tsx)
- [src/components/AttachmentPreview.test.ts](src/components/AttachmentPreview.test.ts)
- [src/components/AttachmentPreview.tsx](src/components/AttachmentPreview.tsx)
- [src/components/ChatMarkdown.test.ts](src/components/ChatMarkdown.test.ts)
- [src/components/ChatMarkdown.tsx](src/components/ChatMarkdown.tsx)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/OpenInBrowserButton.test.ts](src/components/OpenInBrowserButton.test.ts)
- [src/components/RevealOriginalMenu.test.ts](src/components/RevealOriginalMenu.test.ts)
- [src/components/RevealOriginalMenu.tsx](src/components/RevealOriginalMenu.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/lib/code-block.test.ts](src/lib/code-block.test.ts)
- [src/lib/code-block.ts](src/lib/code-block.ts)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)
- [src/types/ogb.d.ts](src/types/ogb.d.ts)

</details>



The OpenMausBot frontend is a React Single Page Application (SPA) providing the primary user interface for bot interaction, computer-use monitoring, team orchestration, and system configuration. Built around a local-first architecture, it synchronizes state with the harness server via a persistent Server-Sent Events (SSE) connection [src/state/store.tsx:1-15]().

The application is structured around a central `StoreProvider` state wrapper, a root `Shell` layout coordinating visible panels, and modular UI areas for chat, computer execution, attachments, and settings [src/App.tsx:13-53]().

### Component Architecture & Shell Layout

The root `Shell` component coordinates the high-level layout, managing the visibility of the `Sidebar`, `ChatView` / `GroupView`, and overlay panels like `SettingsModal`, `ComputerPanel`, and `PluginsPanel` [src/App.tsx:13-53]().

Title: Frontend Layout and Component Tree Architecture
```mermaid
graph TD
    subgraph "State & Bootstrap [src/state/store.tsx]"
        StoreProvider["StoreProvider"] --> AppState["AppState / Reducer"]
    end

    subgraph "Layout Shell [src/App.tsx]"
        AppState --> Shell["Shell"]
        Shell --> Sidebar["Sidebar [src/components/Sidebar.tsx]"]
        Shell --> ContentArea["Content Area"]
        ContentArea --> ChatView["ChatView [src/components/ChatView.tsx]"]
        ContentArea --> GroupView["GroupView [src/components/GroupView.tsx]"]
    end

    subgraph "Overlays & Panels [src/components/]"
        Shell --> SettingsModal["SettingsModal [src/components/SettingsModal.tsx]"]
        Shell --> ComputerPanel["ComputerPanel"]
        ChatView --> Composer["Composer [src/components/Composer.tsx]"]
    end
```
Sources: [src/App.tsx:13-53](), [src/state/store.tsx:1-15](), [src/components/Sidebar.tsx:1-40](), [src/components/ChatView.tsx:1-80]()

---

### Core State Management

State management is centralized in `src/state/store.tsx`. A pure reducer handles local state mutations, while an async wrapper communicates with the harness server REST and SSE endpoints.

Title: State Synchronization and Event Loop
```mermaid
sequenceDiagram
    participant SPA as "React SPA [src/state/store.tsx]"
    participant Store as "StoreProvider [src/state/store.tsx]"
    participant SSE as "SSE Stream [/api/events]"
    participant Harness as "Harness Server [server/index.ts]"

    Note over SPA,Harness: Initialization & Sync
    SPA->>Store: bootstrap loadAll()
    Store->>Harness: GET /api/state
    Harness-->>Store: Initial AppState
    Store->>SSE: openLiveEvents()

    Note over SSE,Harness: Real-Time Updates
    Harness->>SSE: RuntimeEvent / WireFrame broadcast
    SSE->>Store: dispatch({ type: "FRAME", ... })
    Store->>SPA: React Re-render with new AppState
    
    Note over SPA,Harness: Optimistic Actions
    SPA->>Store: dispatch(optimisticMessageId)
    Store->>Harness: POST /api/chat/send
    Harness-->>SSE: Echo reconciled state
```
Sources: [src/state/store.tsx:1-35](), [server/index.ts:1-15]()

For details, see [State Management (store.tsx)](#6.1).

---

### Chat View & Message Rendering

The messaging interface is driven by `ChatView.tsx` and `GroupView.tsx`, which render conversation histories, assistant reasoning, tool execution outputs, and interactive cards [src/components/ChatView.tsx:1-108](), [src/components/GroupView.tsx:1-67]().

*   **ChatMarkdown**: Renders formatted markdown, syntax-highlighted code blocks, and embedded attachments [src/components/ChatView.tsx:62]().
*   **ToolActivity & Verify Cards**: Displays live tool execution states, inspectors, and confirmation prompts [src/components/ChatView.tsx:70-76]().

For details, see [Chat View & Message Rendering](#6.2).

Sources: [src/components/ChatView.tsx:1-108](), [src/components/GroupView.tsx:1-67]()

---

### Composer, Attachments & Voice Input

The `Composer` component handles user text input, file/image attachments via `composer-attachments.ts`, queued message management, and native dictation through the `window.ogb` desktop bridge [src/components/Composer.tsx:1-147]().

*   **Attachments**: Manages clipboard image pasting, drag-and-drop file intakes, and client-side validation [src/lib/composer-attachments.ts]() [src/components/Composer.tsx:37]().
*   **Voice & Calls**: Integrates `CallView` and `GroupCallView` for live voice interactions [src/components/Composer.tsx:69-70]().

For details, see [Composer, Attachments & Voice Input](#6.3).

Sources: [src/components/Composer.tsx:1-147](), [src/types/ogb.d.ts]()

---

### Sidebar, Threads & Navigation

The `Sidebar` component coordinates thread navigation, pinning, unread indicators, bot statuses, and task picking [src/components/Sidebar.tsx:1-109]().

*   **SidebarThreadRow & TaskPicker**: Manages thread list ordering, active workspace context menus, and navigation actions [src/components/Sidebar.tsx:43-50]().
*   **Attention Panel**: Highlights threads requiring immediate user intervention or approval [src/components/Sidebar.tsx:96]().

For details, see [Sidebar, Threads & Navigation](#6.4).

Sources: [src/components/Sidebar.tsx:1-109]()

---

### Settings, Computer & Plugins Panels

Global configuration and hardware integrations are managed through modal and panel components:
*   **SettingsModal**: Houses sections for general preferences, API keys, AI instances, appearance, and backups [src/components/SettingsModal.tsx:1-93]().
*   **ComputerPanel**: Controls the bot execution environment phase machine (local VM, cloud Box, built-in browser) [src/components/ComputerPanel.tsx]() [src/components/SettingsModal.tsx:21-33]().
*   **PluginsPanel**: Marketplace interface for toolkit and MCP server integrations.

For details, see [Settings, Computer & Plugins Panels](#6.5).

Sources: [src/components/SettingsModal.tsx:1-93]()

---

### Voice & TTS System

Text-to-speech functionality supports multiple providers (ElevenLabs, chatterbox, system) configured in settings and executed via `SpeakButton` and the `useSpeech` hook [src/lib/tts/useSpeech.ts]() [src/components/ChatView.tsx:101]().

For details, see [Voice & TTS System](#6.6).

Sources: [src/components/ChatView.tsx:101]()

---

### Theming, Styles & Notifications

The styling architecture is anchored by CSS design tokens in `src/styles.css`, supporting customizable visual skins via `SkinPicker`, automated contrast verification, provider brand marks, and notification dispatching [src/styles.css:1-152]().

For details, see [Theming, Styles & Notifications](#6.7).

Sources: [src/styles.css:1-152]()

---

### Localization (i18n)

Runtime localization is managed by `src/lib/i18n.ts`, backed by JSON translation dictionaries in `src/locales/` (such as `en.json`) with automated source-hash parity checking and build tooling [src/lib/i18n.ts]().

For details, see [Localization (i18n)](#6.8).

Sources: [src/lib/i18n.ts]()

---

### Navigation to Child Pages

*   [State Management (store.tsx)](#6.1)
*   [Chat View & Message Rendering](#6.2)
*   [Composer, Attachments & Voice Input](#6.3)
*   [Sidebar, Threads & Navigation](#6.4)
*   [Settings, Computer & Plugins Panels](#6.5)
*   [Voice & TTS System](#6.6)
*   [Theming, Styles & Notifications](#6.7)
*   [Localization (i18n)](#6.8)

---

