<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · extra page UI Components · fetched 2026-11-19 -->

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/tests/chat-run-message-clock.test.ts](apps/daemon/tests/chat-run-message-clock.test.ts)
- [apps/daemon/tests/screenshot-export-file-handoff.test.ts](apps/daemon/tests/screenshot-export-file-handoff.test.ts)
- [apps/desktop/tests/main/window-chrome.test.ts](apps/desktop/tests/main/window-chrome.test.ts)
- [apps/web/src/artifacts/question-form.ts](apps/web/src/artifacts/question-form.ts)
- [apps/web/src/components/AssistantMessage.tsx](apps/web/src/components/AssistantMessage.tsx)
- [apps/web/src/components/ChatComposer.tsx](apps/web/src/components/ChatComposer.tsx)
- [apps/web/src/components/ChatPane.tsx](apps/web/src/components/ChatPane.tsx)
- [apps/web/src/components/DesignBrowserPanel.tsx](apps/web/src/components/DesignBrowserPanel.tsx)
- [apps/web/src/components/DesignFilesPanel.tsx](apps/web/src/components/DesignFilesPanel.tsx)
- [apps/web/src/components/FileOpsSummary.tsx](apps/web/src/components/FileOpsSummary.tsx)
- [apps/web/src/components/FileWorkspace.tsx](apps/web/src/components/FileWorkspace.tsx)
- [apps/web/src/components/HoverTouchpointOverlay.tsx](apps/web/src/components/HoverTouchpointOverlay.tsx)
- [apps/web/src/components/IframeKeepAlivePool.tsx](apps/web/src/components/IframeKeepAlivePool.tsx)
- [apps/web/src/components/PreviewDrawOverlay.tsx](apps/web/src/components/PreviewDrawOverlay.tsx)
- [apps/web/src/components/PreviewModal.tsx](apps/web/src/components/PreviewModal.tsx)
- [apps/web/src/components/ProductionCampaignBadge.tsx](apps/web/src/components/ProductionCampaignBadge.tsx)
- [apps/web/src/components/ProductionCampaignHover.tsx](apps/web/src/components/ProductionCampaignHover.tsx)
- [apps/web/src/components/ProjectView.tsx](apps/web/src/components/ProjectView.tsx)
- [apps/web/src/components/QuestionForm.tsx](apps/web/src/components/QuestionForm.tsx)
- [apps/web/src/components/SkillsSection.tsx](apps/web/src/components/SkillsSection.tsx)
- [apps/web/src/components/TestCampaignModal.tsx](apps/web/src/components/TestCampaignModal.tsx)
- [apps/web/src/components/ToolCard.tsx](apps/web/src/components/ToolCard.tsx)
- [apps/web/src/components/WorkspaceTabsBar.tsx](apps/web/src/components/WorkspaceTabsBar.tsx)
- [apps/web/src/components/chat/ChatRoot.module.css](apps/web/src/components/chat/ChatRoot.module.css)
- [apps/web/src/components/chat/QueuedSendStack.module.css](apps/web/src/components/chat/QueuedSendStack.module.css)
- [apps/web/src/components/chat/QueuedSendStack.tsx](apps/web/src/components/chat/QueuedSendStack.tsx)
- [apps/web/src/components/chat/primitives/FileButton.tsx](apps/web/src/components/chat/primitives/FileButton.tsx)
- [apps/web/src/components/chat/primitives/ToolRow.tsx](apps/web/src/components/chat/primitives/ToolRow.tsx)
- [apps/web/src/components/chat/primitives/contract.ts](apps/web/src/components/chat/primitives/contract.ts)
- [apps/web/src/components/composer/LexicalComposerInput.tsx](apps/web/src/components/composer/LexicalComposerInput.tsx)
- [apps/web/src/components/design-browser-storage.ts](apps/web/src/components/design-browser-storage.ts)
- [apps/web/src/components/design-browser-tools.ts](apps/web/src/components/design-browser-tools.ts)
- [apps/web/src/components/plugin-details/PluginDesignSystemDetail.tsx](apps/web/src/components/plugin-details/PluginDesignSystemDetail.tsx)
- [apps/web/src/components/plugin-details/PluginExampleDetail.tsx](apps/web/src/components/plugin-details/PluginExampleDetail.tsx)
- [apps/web/src/components/plugin-details/PluginMediaDetail.tsx](apps/web/src/components/plugin-details/PluginMediaDetail.tsx)
- [apps/web/src/components/plugin-details/PluginMetaSections.tsx](apps/web/src/components/plugin-details/PluginMetaSections.tsx)
- [apps/web/src/components/plugin-details/PluginScenarioDetail.tsx](apps/web/src/components/plugin-details/PluginScenarioDetail.tsx)
- [apps/web/src/components/production-touchpoint-loader.ts](apps/web/src/components/production-touchpoint-loader.ts)
- [apps/web/src/lib/scroll-moves-anchor.ts](apps/web/src/lib/scroll-moves-anchor.ts)
- [apps/web/src/runtime/chat/build-turn-blocks.ts](apps/web/src/runtime/chat/build-turn-blocks.ts)
- [apps/web/src/runtime/chat/contract.ts](apps/web/src/runtime/chat/contract.ts)
- [apps/web/src/runtime/design-delivery.ts](apps/web/src/runtime/design-delivery.ts)
- [apps/web/src/runtime/file-ops.ts](apps/web/src/runtime/file-ops.ts)
- [apps/web/src/runtime/markdown.tsx](apps/web/src/runtime/markdown.tsx)
- [apps/web/src/runtime/todos.ts](apps/web/src/runtime/todos.ts)
- [apps/web/src/runtime/tool-events.ts](apps/web/src/runtime/tool-events.ts)
- [apps/web/src/runtime/tool-renderers.ts](apps/web/src/runtime/tool-renderers.ts)
- [apps/web/src/state/load-conversation-transcript.ts](apps/web/src/state/load-conversation-transcript.ts)
- [apps/web/src/styles/chat.css](apps/web/src/styles/chat.css)
- [apps/web/src/styles/home/recent-projects.css](apps/web/src/styles/home/recent-projects.css)
- [apps/web/src/styles/viewer/code.css](apps/web/src/styles/viewer/code.css)
- [apps/web/src/styles/viewer/composio.css](apps/web/src/styles/viewer/composio.css)
- [apps/web/src/styles/viewer/core.css](apps/web/src/styles/viewer/core.css)
- [apps/web/src/styles/viewer/memory.css](apps/web/src/styles/viewer/memory.css)
- [apps/web/src/styles/viewer/tools.css](apps/web/src/styles/viewer/tools.css)
- [apps/web/src/styles/workspace/design-browser.css](apps/web/src/styles/workspace/design-browser.css)
- [apps/web/src/styles/workspace/drawer.css](apps/web/src/styles/workspace/drawer.css)
- [apps/web/src/utils/imeComposing.ts](apps/web/src/utils/imeComposing.ts)
- [apps/web/src/utils/inlineMentions.ts](apps/web/src/utils/inlineMentions.ts)
- [apps/web/tests/artifacts/question-form.test.ts](apps/web/tests/artifacts/question-form.test.ts)
- [apps/web/tests/components/App.previewKeepAlive.test.tsx](apps/web/tests/components/App.previewKeepAlive.test.tsx)
- [apps/web/tests/components/AssistantMessage.test.tsx](apps/web/tests/components/AssistantMessage.test.tsx)
- [apps/web/tests/components/ChatComposer.context-pickers.test.tsx](apps/web/tests/components/ChatComposer.context-pickers.test.tsx)
- [apps/web/tests/components/ChatComposer.infinite-render.test.tsx](apps/web/tests/components/ChatComposer.infinite-render.test.tsx)
- [apps/web/tests/components/ChatComposer.search.test.tsx](apps/web/tests/components/ChatComposer.search.test.tsx)
- [apps/web/tests/components/ChatPane.question-form-send-failed.test.tsx](apps/web/tests/components/ChatPane.question-form-send-failed.test.tsx)
- [apps/web/tests/components/ChatPane.streaming.test.tsx](apps/web/tests/components/ChatPane.streaming.test.tsx)
- [apps/web/tests/components/DesignBrowserPanel.test.tsx](apps/web/tests/components/DesignBrowserPanel.test.tsx)
- [apps/web/tests/components/DesignBrowserPanel.webview.test.tsx](apps/web/tests/components/DesignBrowserPanel.webview.test.tsx)
- [apps/web/tests/components/DesignFilesPanel.test.tsx](apps/web/tests/components/DesignFilesPanel.test.tsx)
- [apps/web/tests/components/DesignSystemsSection.test.tsx](apps/web/tests/components/DesignSystemsSection.test.tsx)
- [apps/web/tests/components/FileOpsSummary.test.tsx](apps/web/tests/components/FileOpsSummary.test.tsx)
- [apps/web/tests/components/FileWorkspace.test.tsx](apps/web/tests/components/FileWorkspace.test.tsx)
- [apps/web/tests/components/PluginDetailsModal.dispatch.test.tsx](apps/web/tests/components/PluginDetailsModal.dispatch.test.tsx)
- [apps/web/tests/components/PreviewDrawOverlay.test.tsx](apps/web/tests/components/PreviewDrawOverlay.test.tsx)
- [apps/web/tests/components/ProductionCampaignBadge.test.tsx](apps/web/tests/components/ProductionCampaignBadge.test.tsx)
- [apps/web/tests/components/ProductionCampaignHover.test.tsx](apps/web/tests/components/ProductionCampaignHover.test.tsx)
- [apps/web/tests/components/ProjectView.api-empty-response.test.tsx](apps/web/tests/components/ProjectView.api-empty-response.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-cover-late-arrival.test.tsx](apps/web/tests/components/ProjectView.artifact-cover-late-arrival.test.tsx)
- [apps/web/tests/components/ProjectView.deleteConversation.test.tsx](apps/web/tests/components/ProjectView.deleteConversation.test.tsx)
- [apps/web/tests/components/ProjectView.pendingPrompt.test.tsx](apps/web/tests/components/ProjectView.pendingPrompt.test.tsx)
- [apps/web/tests/components/ProjectView.run-cleanup.test.tsx](apps/web/tests/components/ProjectView.run-cleanup.test.tsx)
- [apps/web/tests/components/ProjectView.run-isolation.test.tsx](apps/web/tests/components/ProjectView.run-isolation.test.tsx)
- [apps/web/tests/components/ProjectView.sharedTitleRefresh.test.tsx](apps/web/tests/components/ProjectView.sharedTitleRefresh.test.tsx)
- [apps/web/tests/components/QuestionForm.content-locale.test.tsx](apps/web/tests/components/QuestionForm.content-locale.test.tsx)
- [apps/web/tests/components/QuestionForm.host-controls-locale.test.tsx](apps/web/tests/components/QuestionForm.host-controls-locale.test.tsx)
- [apps/web/tests/components/QuestionForm.test.tsx](apps/web/tests/components/QuestionForm.test.tsx)
- [apps/web/tests/components/QuestionForm.title-access.test.tsx](apps/web/tests/components/QuestionForm.title-access.test.tsx)
- [apps/web/tests/components/SkillsSection.test.tsx](apps/web/tests/components/SkillsSection.test.tsx)
- [apps/web/tests/components/TestCampaignHosts.test.tsx](apps/web/tests/components/TestCampaignHosts.test.tsx)
- [apps/web/tests/components/TestCampaignModal.test.tsx](apps/web/tests/components/TestCampaignModal.test.tsx)
- [apps/web/tests/components/WorkspaceTabsBar.test.tsx](apps/web/tests/components/WorkspaceTabsBar.test.tsx)
- [apps/web/tests/components/artifact-card-refresh.test.tsx](apps/web/tests/components/artifact-card-refresh.test.tsx)
- [apps/web/tests/components/assistant-message-tool-status.test.tsx](apps/web/tests/components/assistant-message-tool-status.test.tsx)
- [apps/web/tests/components/assistant-message-unfinished-todos.test.tsx](apps/web/tests/components/assistant-message-unfinished-todos.test.tsx)
- [apps/web/tests/components/chat-feedback.test.tsx](apps/web/tests/components/chat-feedback.test.tsx)
- [apps/web/tests/components/chat-scroll-preservation.test.tsx](apps/web/tests/components/chat-scroll-preservation.test.tsx)
- [apps/web/tests/components/chat/opend-2791-read-range-title.test.tsx](apps/web/tests/components/chat/opend-2791-read-range-title.test.tsx)
- [apps/web/tests/components/chat/question-form-before-explicit-done.test.tsx](apps/web/tests/components/chat/question-form-before-explicit-done.test.tsx)
- [apps/web/tests/components/chat/rebound-run-clock.test.tsx](apps/web/tests/components/chat/rebound-run-clock.test.tsx)
- [apps/web/tests/components/composer/LexicalComposerInput.test.tsx](apps/web/tests/components/composer/LexicalComposerInput.test.tsx)
- [apps/web/tests/components/conversation-timestamps.test.tsx](apps/web/tests/components/conversation-timestamps.test.tsx)
- [apps/web/tests/components/file-viewer-image-export.test.tsx](apps/web/tests/components/file-viewer-image-export.test.tsx)
- [apps/web/tests/components/preview-modal-unavailable-state.test.tsx](apps/web/tests/components/preview-modal-unavailable-state.test.tsx)
- [apps/web/tests/components/production-touchpoint-loader.test.ts](apps/web/tests/components/production-touchpoint-loader.test.ts)
- [apps/web/tests/components/touchpointVisibility.test.ts](apps/web/tests/components/touchpointVisibility.test.ts)
- [apps/web/tests/components/w80-artifact-card-blank-cover.test.tsx](apps/web/tests/components/w80-artifact-card-blank-cover.test.tsx)
- [apps/web/tests/runtime/chat/first-visible-done-marker.test.ts](apps/web/tests/runtime/chat/first-visible-done-marker.test.ts)
- [apps/web/tests/runtime/chat/implicit-done-validity.test.ts](apps/web/tests/runtime/chat/implicit-done-validity.test.ts)
- [apps/web/tests/runtime/chat/opend-2823-2824-folded-run-timing.test.ts](apps/web/tests/runtime/chat/opend-2823-2824-folded-run-timing.test.ts)
- [apps/web/tests/runtime/design-delivery.test.ts](apps/web/tests/runtime/design-delivery.test.ts)
- [apps/web/tests/runtime/file-ops.test.ts](apps/web/tests/runtime/file-ops.test.ts)
- [apps/web/tests/runtime/markdown.test.tsx](apps/web/tests/runtime/markdown.test.tsx)
- [apps/web/tests/runtime/todos.test.ts](apps/web/tests/runtime/todos.test.ts)
- [apps/web/tests/runtime/tool-renderers.test.tsx](apps/web/tests/runtime/tool-renderers.test.tsx)
- [apps/web/tests/state/load-conversation-transcript.test.ts](apps/web/tests/state/load-conversation-transcript.test.ts)
- [apps/web/tests/styles/design-browser-styles.test.ts](apps/web/tests/styles/design-browser-styles.test.ts)
- [apps/web/tests/styles/design-system-modal-layer.test.ts](apps/web/tests/styles/design-system-modal-layer.test.ts)
- [apps/web/tests/styles/markdown-links.test.ts](apps/web/tests/styles/markdown-links.test.ts)
- [apps/web/tests/styles/plugin-info-pane.test.ts](apps/web/tests/styles/plugin-info-pane.test.ts)
- [apps/web/tests/utils/inlineMentions.test.ts](apps/web/tests/utils/inlineMentions.test.ts)
- [specs/change/20260511-issue-145-unit-test-reproduction/spec.md](specs/change/20260511-issue-145-unit-test-reproduction/spec.md)

</details>



The Open Design frontend is a React-based Single Page Application (SPA) that provides a high-fidelity interface for agentic design workflows. The component architecture is designed to handle streaming agent events, multi-modal artifact previews, and complex configuration state for the prompt composition pipeline.

## Component Hierarchy & Layout

The UI is structured around a primary split-view layout. The left pane manages the conversation and agent state, while the right pane serves as a workspace for artifact rendering and file management.

### EntryView and ProjectView
The application transitions between two primary top-level views:
*   **EntryShell / EntryView**: The centered-hero entry layout where the user selects a skill, design system, and provides the initial prompt [apps/web/src/components/EntryShell.tsx:1-9](). It features tabs for "Designs", "Templates", "Design Systems", and "Brands" [apps/web/src/components/EntryShell.tsx:95-98]().
*   **ProjectView**: The main workspace active during and after generation, containing the `ChatPane` and `FileWorkspace` [apps/web/src/components/ProjectView.tsx:234-245](). It orchestrates project updates, conversation switching, and artifact streaming [apps/web/src/components/ProjectView.tsx:31-32](). It also manages the persistence of open tabs to the daemon's SQLite store [apps/web/src/state/projects.ts:165-172]().

### ChatPane and ChatComposer
The `ChatPane` is the primary container for the assistant interaction loop. It manages the message list and the `ChatComposer` input area [apps/web/src/components/ChatPane.tsx:47-50]().
*   **Message Streaming**: It renders an interleaved flow of prose, collapsible thinking blocks, and grouped tool action cards via `AssistantMessage` [apps/web/src/components/ChatPane.tsx:127-127]().
*   **ChatComposer**: A specialized input handle built on Lexical that supports multi-line input, file attachments, and slash commands like `/pet` or `/hatch` [apps/web/src/components/ChatComposer.tsx:104-107](). It includes "Starter Prompts" for various media types (Image, Video, HyperFrames) to guide users [apps/web/src/components/ChatPane.tsx:79-80]().
*   **Context Mentions**: Supports @-mentions for skills, plugins, files, and connectors within the composer using `LexicalComposerInput` [apps/web/src/components/ChatComposer.tsx:104-107]().

### FileWorkspace and DesignFilesPanel
The `FileWorkspace` manages the right-hand side of the screen, providing a tabbed interface for file viewing and live artifacts [apps/web/src/components/FileWorkspace.tsx:94-104]().
*   **DesignFilesPanel**: A sticky first tab that acts as a full-panel browser for the project folder. It splits files into categories like HTML, Stylesheets, Code, and Sketches [apps/web/src/components/DesignFilesPanel.tsx:144-158]().
*   **SketchEditor**: An integrated canvas for drawing wireframes or diagrams using a custom JSON-based sketch model [apps/web/src/components/FileWorkspace.tsx:161-171]().
*   **LiveArtifactBadges**: Displays real-time status and activity for data-backed live artifacts [apps/web/src/components/FileWorkspace.tsx:157-157]().

### UI Component Data Flow
The following diagram illustrates how user interactions in the UI components trigger the agent loop and result in rendered artifacts.

**UI to Agent Data Flow**
```mermaid
graph TD
    subgraph "Frontend_Space [apps/web/src/]"
        A["ChatComposer.tsx"] -- "onSend" --> B["ProjectView.tsx"]
        B -- "streamViaDaemon" --> C["Daemon_API"]
        D["SettingsDialog.tsx"] -- "AppConfig" --> B
        J["WorkspaceTabsBar.tsx"] -- "navigate" --> B
    end

    subgraph "Daemon_Space [apps/daemon/src/]"
        C -- "fetchChatRunStatus" --> E["daemon.ts"]
        C -- "streamViaDaemon" --> G["daemon.ts"]
        G -- "AgentEvents" --> H["anthropic.ts / daemon.ts"]
    end

    subgraph "Artifact_Rendering"
        H -- "AgentEvent" --> I["AssistantMessage.tsx"]
        H -- "File_Write" --> K["FileWorkspace.tsx"]
        K -- "buildSrcdoc" --> L["FileViewer.tsx_Iframe"]
    end
```
Sources: [apps/web/src/components/ProjectView.tsx:31-32](), [apps/web/src/components/ChatComposer.tsx:174-176](), [apps/web/src/components/FileWorkspace.tsx:66-67](), [apps/web/src/state/projects.ts:165-172](), [apps/web/src/providers/daemon.ts:37](), [apps/web/src/providers/daemon.ts:28]()

---

## Specialized Selectors and Previews

### SettingsDialog
A central hub for application configuration, organized into sections like `execution`, `media`, `orbit`, and `routines` [apps/web/src/components/SettingsDialog.tsx:211-224]().
*   **Execution**: Manages API keys, model selection via `SearchableModelSelect`, and local agent CLI paths [apps/web/src/components/SettingsDialog.tsx:212-212]().
*   **Media Providers**: Configures external providers (OpenAI, Volcengine, xAI) for image and video generation [apps/web/src/components/SettingsDialog.tsx:137-142]().
*   **Pet Settings**: Configuration for pet types and animation parameters [apps/web/src/components/SettingsDialog.tsx:159-159]().
*   **BYOK Validation**: Provides real-time feedback for "Bring Your Own Key" configurations [apps/web/src/components/byok/preflight.ts:67]().

### TasksView (Automations Tab)
The `TasksView` provides a unified view for automations and background tasks. It displays saved automations, allows for the creation of new routines via `RoutinesSection`, and tracks routine evolution [apps/web/src/components/TasksView.tsx:1-10]().

### Component Association Map
This diagram bridges the UI labels to the underlying code entities.

**UI Labels to Code Entities**
```mermaid
classDiagram
    class "ChatPane" {
        +AssistantMessage
        +ChatComposer
        +QuoteBar
        +PlanPill
        +QueuedSendStack
        +ChatScrollEdge
        +Reconnect
        +UserStatusCard
    }
    class "FileWorkspace" {
        +DesignFilesPanel
        +DesignBrowserPanel
        +FileViewer
        +LiveArtifactViewer
        +TerminalViewer
        +SketchEditor
        +LibraryPicker
        +QuickSwitcher
        +MissingBrandFontsBanner
    }
    class "AssistantMessage" {
        +ToolCard
        +FileOpsSummary
        +QuestionForm
        +OdCardView
        +NextStepActions
        +AgentIcon
    }
    class "SettingsDialog" {
        +ConnectorsBrowser
        +RoutinesSection
        +MemorySection
        +McpClientSection
        +PetSettings
        +AmrBalanceDialog
        +AmrOwnerTopUpDialog
    }
    class "PreviewModal" {
        +PluginDetailsModal
    }

    "ChatPane" --|> "AssistantMessage" : "renders"
    "ChatPane" --|> "ChatComposer" : "contains"
    "AssistantMessage" --|> "ToolCard" : "visualizes tool_use"
    "AssistantMessage" --|> "QuestionForm" : "renders agent questions"
    "FileWorkspace" --|> "DesignFilesPanel" : "contains"
    "FileWorkspace" --|> "DesignBrowserPanel" : "contains"
    "FileWorkspace" --|> "FileViewer" : "renders files"
    "SettingsDialog" --|> "RoutinesSection" : "manages"
    "SettingsDialog" --|> "MemorySection" : "manages"
    "PreviewModal" --|> "PluginDetailsModal" : "shows plugin info"
```
Sources: [apps/web/src/components/ChatPane.tsx:127](), [apps/web/src/components/ChatPane.tsx:172](), [apps/web/src/components/AssistantMessage.tsx:70](), [apps/web/src/components/AssistantMessage.tsx:78](), [apps/web/src/components/FileWorkspace.tsx:123](), [apps/web/src/components/FileWorkspace.tsx:126](), [apps/web/src/components/FileWorkspace.tsx:134](), [apps/web/src/components/SettingsDialog.tsx:160-177](), [apps/web/src/components/PreviewModal.tsx:1-10]()

---

## Interactive Elements and Extensions

### ToolCard and AssistantMessage
`AssistantMessage` renders agent `tool_use` events. It uses `FileOpsSummary` to show a high-level view of filesystem changes [apps/web/src/components/AssistantMessage.tsx:9](). `ToolCard` and `TodoCard` handle the individual visualization of tool inputs and outputs, such as `todo_write` [apps/web/src/components/ToolCard.tsx:1-10]().

### Critique Theater (Design Jury)
The "Design Jury" UI components provide a visual representation of the multi-panelist critique process.
*   **CritiqueTheaterMount**: Injected into the UI to host the theater stage [apps/web/src/components/SettingsDialog.tsx:195-197]().
*   **TheaterStage / PanelistLane**: Displays live critique rounds, scores, and the final "Ship" decision [apps/web/src/components/SettingsDialog.tsx:195-197]().

### Pet Companion System
The "Pet" system provides an interactive overlay.
*   **PetOverlay / PetRail**: Manages the visual presence and animation of the pet companion [apps/web/src/components/SettingsDialog.tsx:159-159]().
*   **PetSettings**: Configuration accessible via `SettingsDialog` to hatch or tuck pets [apps/web/src/components/pet/PetSettings.tsx:1-10]().

### QuestionForm
When an agent emits a `<question-form>` block, the UI renders a structured input surface via `QuestionFormView`. This is used for "Turn-1 discovery" to lock in design parameters [apps/web/src/components/AssistantMessage.tsx:78-82](). The `QuestionFormSubmitHandler` type defines how these forms submit their answers [apps/web/src/components/AssistantMessage.tsx:128-134]().

### Workspace Management
The workspace management system implements a Figma-style tab system where files, artifacts, and tools can be opened as individual tabs [apps/web/src/components/FileWorkspace.tsx:94-104](). It uses `IframeKeepAlivePool` to maintain state in preview iframes during tab switching [apps/web/src/components/FileWorkspace.tsx:135-135](). The `WorkspaceTabsBar` component manages the display and interaction with these tabs [apps/web/src/components/WorkspaceTabsBar.tsx:110-113]().

### MessageCenter
The `MessageCenter` component is responsible for displaying system-wide notifications and messages, often related to collaboration or background processes. It provides a centralized location for user feedback and status updates.

### Campaign Badges
Campaign badges are UI elements used to highlight specific features, promotions, or new functionalities within the application. These are typically rendered in prominent locations to draw user attention, such as next to menu items or within feature cards. An example of their usage can be seen in `TestCampaignModal` [apps/web/src/components/TestCampaignModal.tsx:1-10]().

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `AssistantMessage` | `apps/web/src/components/AssistantMessage.tsx` | Renders prose, tool calls, and question forms. |
| `ChatComposer` | `apps/web/src/components/ChatComposer.tsx` | Lexical-based input with context picking and slash commands. |
| `FileWorkspace` | `apps/web/src/components/FileWorkspace.tsx` | Tabbed container for files, live artifacts, and terminals. |
| `DesignFilesPanel` | `apps/web/src/components/DesignFilesPanel.tsx` | Grouped file browser for the project directory with category filtering. |
| `DesignBrowserPanel` | `apps/web/src/components/DesignBrowserPanel.tsx` | Provides a web browser interface within the workspace for capturing content. |
| `MemorySection` | `apps/web/src/components/MemorySection.tsx` | Manages and displays agent memory. |
| `RoutinesSection` | `apps/web/src/components/RoutinesSection.tsx` | Manages and displays automated routines. |
| `TasksView` | `apps/web/src/components/TasksView.tsx` | Automation dashboard for routines and proposals. |
| `PreviewModal` | `apps/web/src/components/PreviewModal.tsx` | Generic modal for displaying previews, including plugin details. |
| `PluginDetailsModal` | `apps/web/src/components/PluginDetailsModal.tsx` | Displays detailed information about a specific plugin. |
| `SettingsDialog` | `apps/web/src/components/SettingsDialog.tsx` | Global configuration for agents, models, media providers, and pets. |
| `ToolCard` | `apps/web/src/components/ToolCard.tsx` | Visualizes individual tool uses and their outputs. |
| `QuestionForm` | `apps/web/src/components/QuestionForm.tsx` | Renders interactive forms for agent-posed questions. |
| `MessageCenter` | `apps/web/src/components/MessageCenter.tsx` | Displays system notifications and messages. |
| `TestCampaignModal` | `apps/web/src/components/TestCampaignModal.tsx` | Example of a component that might use campaign badges. |

Sources: [apps/web/src/components/AssistantMessage.tsx:1-5](), [apps/web/src/components/ChatComposer.tsx:103-106](), [apps/web/src/components/FileWorkspace.tsx:1-15](), [apps/web/src/components/DesignFilesPanel.tsx:144-158](), [apps/web/src/components/DesignBrowserPanel.tsx:1-10](), [apps/web/src/components/MemorySection.tsx:1-10](), [apps/web/src/components/RoutinesSection.tsx:1-10](), [apps/web/src/components/TasksView.tsx:1-10](), [apps/web/src/components/PreviewModal.tsx:1-10](), [apps/web/src/components/PluginDetailsModal.tsx:1-10](), [apps/web/src/components/SettingsDialog.tsx:211-224](), [apps/web/src/components/ToolCard.tsx:1-10](), [apps/web/src/components/QuestionForm.tsx:1-10](), [apps/web/src/components/MessageCenter.tsx:1-10](), [apps/web/src/components/TestCampaignModal.tsx:1-10]()

---

