<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · extra page Web Shell UI Architecture · fetched 2026-11-19 -->

# Web Shell UI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/2026-07-30-web-shell-ask-user-question-submit-retry.md](docs/design/2026-07-30-web-shell-ask-user-question-submit-retry.md)
- [docs/design/2026-08-10-web-shell-ask-user-question-keyboard.md](docs/design/2026-08-10-web-shell-ask-user-question-keyboard.md)
- [docs/design/composer-draft-attachments.md](docs/design/composer-draft-attachments.md)
- [docs/design/composer-draft-attachments.zh-CN.md](docs/design/composer-draft-attachments.zh-CN.md)
- [docs/design/markdown-chart-skill-integration.md](docs/design/markdown-chart-skill-integration.md)
- [docs/design/table-nonmodal-controls.md](docs/design/table-nonmodal-controls.md)
- [docs/design/table-nonmodal-controls.zh-CN.md](docs/design/table-nonmodal-controls.zh-CN.md)
- [docs/design/web-shell-docx-preview.md](docs/design/web-shell-docx-preview.md)
- [docs/design/web-shell-docx-preview.zh-CN.md](docs/design/web-shell-docx-preview.zh-CN.md)
- [docs/design/web-shell/mobile-composer-actions.md](docs/design/web-shell/mobile-composer-actions.md)
- [docs/design/web-shell/mobile-composer-actions.zh-CN.md](docs/design/web-shell/mobile-composer-actions.zh-CN.md)
- [docs/design/web-shell/web-shell-advanced-table-controls.md](docs/design/web-shell/web-shell-advanced-table-controls.md)
- [docs/design/web-shell/web-shell-advanced-table-controls.zh-CN.md](docs/design/web-shell/web-shell-advanced-table-controls.zh-CN.md)
- [docs/developers/daemon-ui/README.md](docs/developers/daemon-ui/README.md)
- [packages/sdk-typescript/src/daemon/ui/index.ts](packages/sdk-typescript/src/daemon/ui/index.ts)
- [packages/sdk-typescript/src/daemon/ui/normalizer.ts](packages/sdk-typescript/src/daemon/ui/normalizer.ts)
- [packages/sdk-typescript/src/daemon/ui/transcript.ts](packages/sdk-typescript/src/daemon/ui/transcript.ts)
- [packages/sdk-typescript/src/daemon/ui/types.ts](packages/sdk-typescript/src/daemon/ui/types.ts)
- [packages/sdk-typescript/test/unit/daemon-public-surface.test.ts](packages/sdk-typescript/test/unit/daemon-public-surface.test.ts)
- [packages/sdk-typescript/test/unit/daemonUi.test.ts](packages/sdk-typescript/test/unit/daemonUi.test.ts)
- [packages/web-shell/NOTICES.txt](packages/web-shell/NOTICES.txt)
- [packages/web-shell/README.md](packages/web-shell/README.md)
- [packages/web-shell/client/App.module.css](packages/web-shell/client/App.module.css)
- [packages/web-shell/client/App.test.tsx](packages/web-shell/client/App.test.tsx)
- [packages/web-shell/client/App.tsx](packages/web-shell/client/App.tsx)
- [packages/web-shell/client/adapters/messageTypes.ts](packages/web-shell/client/adapters/messageTypes.ts)
- [packages/web-shell/client/adapters/transcriptAdapter.test.ts](packages/web-shell/client/adapters/transcriptAdapter.test.ts)
- [packages/web-shell/client/adapters/transcriptAdapter.ts](packages/web-shell/client/adapters/transcriptAdapter.ts)
- [packages/web-shell/client/adapters/transcriptToMessages.test.ts](packages/web-shell/client/adapters/transcriptToMessages.test.ts)
- [packages/web-shell/client/adapters/transcriptToMessages.ts](packages/web-shell/client/adapters/transcriptToMessages.ts)
- [packages/web-shell/client/adapters/types.ts](packages/web-shell/client/adapters/types.ts)
- [packages/web-shell/client/components/ChatEditor.module.css](packages/web-shell/client/components/ChatEditor.module.css)
- [packages/web-shell/client/components/ChatEditor.test.tsx](packages/web-shell/client/components/ChatEditor.test.tsx)
- [packages/web-shell/client/components/ChatEditor.tsx](packages/web-shell/client/components/ChatEditor.tsx)
- [packages/web-shell/client/components/ChatPane.module.css](packages/web-shell/client/components/ChatPane.module.css)
- [packages/web-shell/client/components/ChatPane.test.tsx](packages/web-shell/client/components/ChatPane.test.tsx)
- [packages/web-shell/client/components/ChatPane.tsx](packages/web-shell/client/components/ChatPane.tsx)
- [packages/web-shell/client/components/GitBranchIndicator.tsx](packages/web-shell/client/components/GitBranchIndicator.tsx)
- [packages/web-shell/client/components/MessageItem.dom.test.tsx](packages/web-shell/client/components/MessageItem.dom.test.tsx)
- [packages/web-shell/client/components/MessageItem.tsx](packages/web-shell/client/components/MessageItem.tsx)
- [packages/web-shell/client/components/MessageList.dom.test.tsx](packages/web-shell/client/components/MessageList.dom.test.tsx)
- [packages/web-shell/client/components/MessageList.module.css](packages/web-shell/client/components/MessageList.module.css)
- [packages/web-shell/client/components/MessageList.test.ts](packages/web-shell/client/components/MessageList.test.ts)
- [packages/web-shell/client/components/MessageList.tsx](packages/web-shell/client/components/MessageList.tsx)
- [packages/web-shell/client/components/SessionOverviewPanel.module.css](packages/web-shell/client/components/SessionOverviewPanel.module.css)
- [packages/web-shell/client/components/SplitView.module.css](packages/web-shell/client/components/SplitView.module.css)
- [packages/web-shell/client/components/SplitView.test.tsx](packages/web-shell/client/components/SplitView.test.tsx)
- [packages/web-shell/client/components/SplitView.tsx](packages/web-shell/client/components/SplitView.tsx)
- [packages/web-shell/client/components/WorkspaceAccent.module.css](packages/web-shell/client/components/WorkspaceAccent.module.css)
- [packages/web-shell/client/components/WorkspaceIndicator.test.tsx](packages/web-shell/client/components/WorkspaceIndicator.test.tsx)
- [packages/web-shell/client/components/WorkspaceIndicator.tsx](packages/web-shell/client/components/WorkspaceIndicator.tsx)
- [packages/web-shell/client/components/artifacts/ArtifactPanel.module.css](packages/web-shell/client/components/artifacts/ArtifactPanel.module.css)
- [packages/web-shell/client/components/artifacts/ArtifactPanel.test.tsx](packages/web-shell/client/components/artifacts/ArtifactPanel.test.tsx)
- [packages/web-shell/client/components/artifacts/ArtifactPanel.tsx](packages/web-shell/client/components/artifacts/ArtifactPanel.tsx)
- [packages/web-shell/client/components/artifacts/CodeReviewArtifactDetail.module.css](packages/web-shell/client/components/artifacts/CodeReviewArtifactDetail.module.css)
- [packages/web-shell/client/components/artifacts/DocxPreview.test.tsx](packages/web-shell/client/components/artifacts/DocxPreview.test.tsx)
- [packages/web-shell/client/components/artifacts/DocxPreview.tsx](packages/web-shell/client/components/artifacts/DocxPreview.tsx)
- [packages/web-shell/client/components/artifacts/SourcePreview.test.tsx](packages/web-shell/client/components/artifacts/SourcePreview.test.tsx)
- [packages/web-shell/client/components/artifacts/TrajectoryExecutions.module.css](packages/web-shell/client/components/artifacts/TrajectoryExecutions.module.css)
- [packages/web-shell/client/components/artifacts/TrajectoryExecutions.test.tsx](packages/web-shell/client/components/artifacts/TrajectoryExecutions.test.tsx)
- [packages/web-shell/client/components/artifacts/TrajectoryExecutions.tsx](packages/web-shell/client/components/artifacts/TrajectoryExecutions.tsx)
- [packages/web-shell/client/components/artifacts/TrajectoryOverview.module.css](packages/web-shell/client/components/artifacts/TrajectoryOverview.module.css)
- [packages/web-shell/client/components/artifacts/TrajectoryOverview.test.tsx](packages/web-shell/client/components/artifacts/TrajectoryOverview.test.tsx)
- [packages/web-shell/client/components/artifacts/TrajectoryOverview.tsx](packages/web-shell/client/components/artifacts/TrajectoryOverview.tsx)
- [packages/web-shell/client/components/artifacts/TrajectoryPanel.module.css](packages/web-shell/client/components/artifacts/TrajectoryPanel.module.css)
- [packages/web-shell/client/components/artifacts/TrajectoryPanel.test.tsx](packages/web-shell/client/components/artifacts/TrajectoryPanel.test.tsx)
- [packages/web-shell/client/components/artifacts/TrajectoryPanel.tsx](packages/web-shell/client/components/artifacts/TrajectoryPanel.tsx)
- [packages/web-shell/client/components/artifacts/TurnOutputs.dom.test.tsx](packages/web-shell/client/components/artifacts/TurnOutputs.dom.test.tsx)
- [packages/web-shell/client/components/artifacts/TurnOutputs.module.css](packages/web-shell/client/components/artifacts/TurnOutputs.module.css)
- [packages/web-shell/client/components/artifacts/TurnOutputs.test.ts](packages/web-shell/client/components/artifacts/TurnOutputs.test.ts)
- [packages/web-shell/client/components/artifacts/TurnOutputs.tsx](packages/web-shell/client/components/artifacts/TurnOutputs.tsx)
- [packages/web-shell/client/components/artifacts/WorkspaceFileBrowser.tsx](packages/web-shell/client/components/artifacts/WorkspaceFileBrowser.tsx)
- [packages/web-shell/client/components/artifacts/artifactUtils.test.ts](packages/web-shell/client/components/artifacts/artifactUtils.test.ts)
- [packages/web-shell/client/components/artifacts/artifactUtils.ts](packages/web-shell/client/components/artifacts/artifactUtils.ts)
- [packages/web-shell/client/components/managed/managed-approval.test.ts](packages/web-shell/client/components/managed/managed-approval.test.ts)
- [packages/web-shell/client/components/managed/managed-approval.ts](packages/web-shell/client/components/managed/managed-approval.ts)
- [packages/web-shell/client/components/managed/managed-pending-storage.test.ts](packages/web-shell/client/components/managed/managed-pending-storage.test.ts)
- [packages/web-shell/client/components/managed/managed-pending-storage.ts](packages/web-shell/client/components/managed/managed-pending-storage.ts)
- [packages/web-shell/client/components/managed/use-managed-actions.test.tsx](packages/web-shell/client/components/managed/use-managed-actions.test.tsx)
- [packages/web-shell/client/components/managed/use-managed-actions.ts](packages/web-shell/client/components/managed/use-managed-actions.ts)
- [packages/web-shell/client/components/messages/AskUserQuestion.module.css](packages/web-shell/client/components/messages/AskUserQuestion.module.css)
- [packages/web-shell/client/components/messages/AskUserQuestion.test.tsx](packages/web-shell/client/components/messages/AskUserQuestion.test.tsx)
- [packages/web-shell/client/components/messages/AskUserQuestion.tsx](packages/web-shell/client/components/messages/AskUserQuestion.tsx)
- [packages/web-shell/client/components/messages/AssistantMessage.module.css](packages/web-shell/client/components/messages/AssistantMessage.module.css)
- [packages/web-shell/client/components/messages/AssistantMessage.test.tsx](packages/web-shell/client/components/messages/AssistantMessage.test.tsx)
- [packages/web-shell/client/components/messages/AssistantMessage.tsx](packages/web-shell/client/components/messages/AssistantMessage.tsx)
- [packages/web-shell/client/components/messages/EnhancedMarkdownTable.module.css](packages/web-shell/client/components/messages/EnhancedMarkdownTable.module.css)
- [packages/web-shell/client/components/messages/EnhancedMarkdownTable.test.tsx](packages/web-shell/client/components/messages/EnhancedMarkdownTable.test.tsx)
- [packages/web-shell/client/components/messages/EnhancedMarkdownTable.tsx](packages/web-shell/client/components/messages/EnhancedMarkdownTable.tsx)
- [packages/web-shell/client/components/messages/FootnoteCard.test.tsx](packages/web-shell/client/components/messages/FootnoteCard.test.tsx)
- [packages/web-shell/client/components/messages/Markdown.css.test.ts](packages/web-shell/client/components/messages/Markdown.css.test.ts)
- [packages/web-shell/client/components/messages/Markdown.mermaid.test.ts](packages/web-shell/client/components/messages/Markdown.mermaid.test.ts)
- [packages/web-shell/client/components/messages/Markdown.module.css](packages/web-shell/client/components/messages/Markdown.module.css)
- [packages/web-shell/client/components/messages/Markdown.test.ts](packages/web-shell/client/components/messages/Markdown.test.ts)
- [packages/web-shell/client/components/messages/Markdown.tsx](packages/web-shell/client/components/messages/Markdown.tsx)
- [packages/web-shell/client/components/messages/MarkdownChartRenderer.test.tsx](packages/web-shell/client/components/messages/MarkdownChartRenderer.test.tsx)
- [packages/web-shell/client/components/messages/ToolApproval.css.test.ts](packages/web-shell/client/components/messages/ToolApproval.css.test.ts)
- [packages/web-shell/client/components/messages/ToolApproval.module.css](packages/web-shell/client/components/messages/ToolApproval.module.css)
- [packages/web-shell/client/components/messages/ToolApproval.test.tsx](packages/web-shell/client/components/messages/ToolApproval.test.tsx)
- [packages/web-shell/client/components/messages/ToolApproval.tsx](packages/web-shell/client/components/messages/ToolApproval.tsx)
- [packages/web-shell/client/components/messages/ToolGroup.test.tsx](packages/web-shell/client/components/messages/ToolGroup.test.tsx)
- [packages/web-shell/client/components/messages/ToolGroup.tsx](packages/web-shell/client/components/messages/ToolGroup.tsx)
- [packages/web-shell/client/components/messages/UserMessage.module.css](packages/web-shell/client/components/messages/UserMessage.module.css)
- [packages/web-shell/client/components/messages/UserMessage.test.tsx](packages/web-shell/client/components/messages/UserMessage.test.tsx)
- [packages/web-shell/client/components/messages/UserMessage.tsx](packages/web-shell/client/components/messages/UserMessage.tsx)
- [packages/web-shell/client/components/messages/tools/ToolChrome.module.css](packages/web-shell/client/components/messages/tools/ToolChrome.module.css)
- [packages/web-shell/client/components/sidebar/WebShellSidebar.collapse-persist.test.tsx](packages/web-shell/client/components/sidebar/WebShellSidebar.collapse-persist.test.tsx)
- [packages/web-shell/client/components/sidebar/WebShellSidebar.module.css](packages/web-shell/client/components/sidebar/WebShellSidebar.module.css)
- [packages/web-shell/client/components/sidebar/WebShellSidebar.tsx](packages/web-shell/client/components/sidebar/WebShellSidebar.tsx)
- [packages/web-shell/client/components/sidebar/WebShellSidebar.workspace-removal.test.tsx](packages/web-shell/client/components/sidebar/WebShellSidebar.workspace-removal.test.tsx)
- [packages/web-shell/client/components/sidebar/WorkspaceSection.module.css](packages/web-shell/client/components/sidebar/WorkspaceSection.module.css)
- [packages/web-shell/client/components/sidebar/WorkspaceSection.test.tsx](packages/web-shell/client/components/sidebar/WorkspaceSection.test.tsx)
- [packages/web-shell/client/components/sidebar/WorkspaceSection.tsx](packages/web-shell/client/components/sidebar/WorkspaceSection.tsx)
- [packages/web-shell/client/components/ui/checkbox.tsx](packages/web-shell/client/components/ui/checkbox.tsx)
- [packages/web-shell/client/customization.tsx](packages/web-shell/client/customization.tsx)
- [packages/web-shell/client/e2e/web-shell.artifact-layout.spec.ts](packages/web-shell/client/e2e/web-shell.artifact-layout.spec.ts)
- [packages/web-shell/client/e2e/web-shell.composer.mobile.spec.ts](packages/web-shell/client/e2e/web-shell.composer.mobile.spec.ts)
- [packages/web-shell/client/e2e/web-shell.smoke.spec.ts](packages/web-shell/client/e2e/web-shell.smoke.spec.ts)
- [packages/web-shell/client/e2e/web-shell.table-fullscreen.spec.ts](packages/web-shell/client/e2e/web-shell.table-fullscreen.spec.ts)
- [packages/web-shell/client/e2e/web-shell.trajectory.spec.ts](packages/web-shell/client/e2e/web-shell.trajectory.spec.ts)
- [packages/web-shell/client/hooks/composer-draft-attachments.test.ts](packages/web-shell/client/hooks/composer-draft-attachments.test.ts)
- [packages/web-shell/client/hooks/composer-draft-attachments.ts](packages/web-shell/client/hooks/composer-draft-attachments.ts)
- [packages/web-shell/client/hooks/composer-draft-session.test.ts](packages/web-shell/client/hooks/composer-draft-session.test.ts)
- [packages/web-shell/client/hooks/composer-draft-session.ts](packages/web-shell/client/hooks/composer-draft-session.ts)
- [packages/web-shell/client/hooks/useComposerCore.dom.test.tsx](packages/web-shell/client/hooks/useComposerCore.dom.test.tsx)
- [packages/web-shell/client/hooks/useComposerCore.mobile.dom.test.tsx](packages/web-shell/client/hooks/useComposerCore.mobile.dom.test.tsx)
- [packages/web-shell/client/hooks/useComposerCore.test.ts](packages/web-shell/client/hooks/useComposerCore.test.ts)
- [packages/web-shell/client/hooks/useComposerCore.ts](packages/web-shell/client/hooks/useComposerCore.ts)
- [packages/web-shell/client/hooks/useMessages.test.ts](packages/web-shell/client/hooks/useMessages.test.ts)
- [packages/web-shell/client/hooks/useMessages.ts](packages/web-shell/client/hooks/useMessages.ts)
- [packages/web-shell/client/i18n.tsx](packages/web-shell/client/i18n.tsx)
- [packages/web-shell/client/index.tsx](packages/web-shell/client/index.tsx)
- [packages/web-shell/client/trajectory/buildTimeline.test.ts](packages/web-shell/client/trajectory/buildTimeline.test.ts)
- [packages/web-shell/client/trajectory/buildTimeline.ts](packages/web-shell/client/trajectory/buildTimeline.ts)
- [packages/web-shell/client/trajectory/execution-messages.transcript-stub.ts](packages/web-shell/client/trajectory/execution-messages.transcript-stub.ts)
- [packages/web-shell/client/trajectory/execution-messages.ts](packages/web-shell/client/trajectory/execution-messages.ts)
- [packages/web-shell/client/trajectory/project-trajectory-executions.test.ts](packages/web-shell/client/trajectory/project-trajectory-executions.test.ts)
- [packages/web-shell/client/trajectory/timelineRange.test.ts](packages/web-shell/client/trajectory/timelineRange.test.ts)
- [packages/web-shell/client/trajectory/timelineRange.ts](packages/web-shell/client/trajectory/timelineRange.ts)
- [packages/web-shell/client/trajectory/transcriptPageLoader.test.ts](packages/web-shell/client/trajectory/transcriptPageLoader.test.ts)
- [packages/web-shell/client/trajectory/transcriptPageLoader.ts](packages/web-shell/client/trajectory/transcriptPageLoader.ts)
- [packages/web-shell/client/trajectory/useTrajectoryWindow.test.tsx](packages/web-shell/client/trajectory/useTrajectoryWindow.test.tsx)
- [packages/web-shell/client/trajectory/useTrajectoryWindow.ts](packages/web-shell/client/trajectory/useTrajectoryWindow.ts)
- [packages/web-shell/client/utils/clipboard.test.ts](packages/web-shell/client/utils/clipboard.test.ts)
- [packages/web-shell/client/utils/clipboard.ts](packages/web-shell/client/utils/clipboard.ts)
- [packages/web-shell/client/utils/dom.test.ts](packages/web-shell/client/utils/dom.test.ts)
- [packages/web-shell/client/utils/dom.ts](packages/web-shell/client/utils/dom.ts)
- [packages/web-templates/src/export-html/src/document-mermaid-stub.ts](packages/web-templates/src/export-html/src/document-mermaid-stub.ts)

</details>



This technical documentation covers section 7.6.1 of the `qwen-code` wiki, detailing the architecture, components, data flow, and customization hooks of the browser-based `@qwen-code/web-shell` interface.

---

## Purpose and Scope

The `@qwen-code/web-shell` package provides a browser-based React application and component library designed to interact with `qwen serve` daemon sessions (`packages/web-shell/README.md:1-4`). The web shell offers chat composition via CodeMirror, multi-session management, virtualized message lists with markdown/table rendering, tool approval workflows, artifact and trajectory visualization panels, and modular dialogs for settings, model selection, and channels.

---

## 1. WebShell and WebShellWithProviders Entry Points

The top-level entry point coordinates React context providers, routing, workspace initialization, and connection lifecycles. 

```
┌─────────────────────────────────────────────────────────────────┐
│                    WebShellWithProviders                        │
├─────────────────────────────────────────────────────────────────┤
│  - I18nProvider [packages/web-shell/client/i18n.tsx]            │
│  - WebShellCustomizationProvider                                │
│  - DaemonSessionProvider [packages/web-shell/client/App.tsx]    │
│  - WebShellNavigationBoundary                                   │
└────────────────────────────────┬────────────────────────────────┘
                                 │ mounts
         ┌───────────────────────┴───────────────────────┐
         ▼                                               ▼
┌──────────────────────────────┐        ┌──────────────────────────────┐
│       WebShell Sidebar       │        │        Main Workspace        │
│ [packages/web-shell/...      │        │  - SplitView / ChatPane      │
│  WebShellSidebar.tsx]        │        │  - ChatEditor Composer       │
│                              │        │  - MessageList & Virtualizer │
└──────────────────────────────┘        └──────────────────────────────┘
```

Sources: `packages/web-shell/client/App.tsx`, `packages/web-shell/client/i18n.tsx`, `packages/web-shell/client/components/sidebar/WebShellSidebar.tsx`

---

## 2. App Shell, SplitView, and ChatPane Isolation

The application shell splits its layout between the collapsible sidebar (`WebShellSidebar`) and the workspace view.

- **`SplitView`**: Manages side-by-side session panes (`packages/web-shell/client/components/SplitView.tsx`), allowing users to compare or run multiple threads simultaneously.
- **`ChatPane`**: Encapsulates session context, rendering message histories, tool approval triggers, and the session-scoped composer (`packages/web-shell/client/components/ChatPane.tsx:149-158`).
- **Isolation**: Each pane maintains its own transcript snapshot hook (`packages/web-shell/client/hooks/useAnimationFrameTranscriptBlocks.ts`), active prompt bridge, and subagent/monitor details context providers.

```mermaid
graph TD
    A["App Shell Root"] --> B["WebShellSidebar"]
    A --> C["Workspace Region"]
    C --> D["SplitView Container"]
    D --> E["ChatPane (Left Session)"]
    D --> F["ChatPane (Right Session)"]
    E --> G["TranscriptViewport & MessageList"]
    E --> H["ChatEditor Composer"]
    F --> G
    F --> H
```

Sources: `packages/web-shell/client/components/SplitView.tsx`, `packages/web-shell/client/components/ChatPane.tsx`, `packages/web-shell/client/App.tsx`

---

## 3. Sidebar and Workspace Sections

The sidebar (`WebShellSidebar`) organizes session histories, workspaces, and navigation items.

- **Workspace Section (`WorkspaceSection.tsx`)**: Displays active project directories, git status, and workspace capabilities.
- **Session Catalog**: Handled by hooks in `packages/web-shell/client/session-catalog/session-catalog-hooks.ts`, polling and rendering grouped or flat session summaries.
- **Controls**: Includes update notifications (`UpdateControl`), local file controls (`LocalFilesControl`), and remote relay toggles.

Sources: `packages/web-shell/client/components/sidebar/WebShellSidebar.tsx`, `packages/web-shell/client/components/sidebar/WorkspaceSection.tsx`

---

## 4. ChatEditor Composer

The `ChatEditor` component (`packages/web-shell/client/components/ChatEditor.tsx`) serves as the prompt input interface, powered by CodeMirror under the hood via `useComposerCore` (`packages/web-shell/client/hooks/useComposerCore.ts`).

- **Features**:
  - `@`-mention completion (`useAtMentionMenu`, `useAtMentionSources`) for files, symbols, and MCP providers.
  - Slash command suggestions (`useComposerCore.ts:61-65`).
  - Image and file attachments with drag-and-drop ingestion (`ChatEditor.tsx:170-183`).
  - Toolbar actions (`approvalMode`, `plan`, `contextUsage`, `gitBranch`, `model`, `commands`, `files`, `widthMode`, `voice`, `workspace`).

```mermaid
sequenceDiagram
    participant User
    participant ChatEditor
    participant useComposerCore
    participant CodeMirrorView
    
    User->>ChatEditor: Type text / @file / /command
    ChatEditor->>useComposerCore: Dispatch state transaction
    useComposerCore->>CodeMirrorView: Update EditorState / Autocompletion
    CodeMirrorView-->>ChatEditor: Render autocompletion tooltip
    User->>ChatEditor: Press Enter / Click Send
    ChatEditor->>useComposerCore: onSubmit(text, images, files, metadata)
    useComposerCore-->>ChatEditor: Clear buffer & persist draft
```

Sources: `packages/web-shell/client/components/ChatEditor.tsx`, `packages/web-shell/client/hooks/useComposerCore.ts`

---

## 5. Message List and Markdown/Table Rendering

The transcript renderer handles streaming conversation flows, assistant thoughts, tool calls, and user prompts.

- **Virtualization**: Uses `@tanstack/react-virtual` (`packages/web-shell/client/components/MessageList.tsx:21`) for high-performance rendering of extensive session transcripts.
- **Renderers**:
  - **Markdown (`Markdown.tsx`)**: Renders assistant responses with code highlighting and safe image sanitization.
  - **Tables (`EnhancedMarkdownTable.tsx`)**: Provides structured tabular data rendering with responsive overflow controls.
  - **Artifacts (`TurnOutputs.tsx`)**: Summarizes file changes, scheduled tasks, and generated assets per turn.

Sources: `packages/web-shell/client/components/MessageList.tsx`, `packages/web-shell/client/components/messages/Markdown.tsx`, `packages/web-shell/client/components/messages/EnhancedMarkdownTable.tsx`, `packages/web-shell/client/components/artifacts/TurnOutputs.tsx`

---

## 6. Tool Approval UI

When the agent triggers sensitive file edits, shell commands, or MCP actions requiring user authorization, the web shell surfaces approval controls.

- **`ToolApproval.tsx`**: Renders explicit allow/deny permission prompts associated with pending `PermissionRequest` structures (`packages/web-shell/client/adapters/types.ts`).
- **`AskUserQuestion.tsx`**: Intercepts tool calls that require user clarification before execution.

```mermaid
graph LR
    A["Daemon Tool Execution"] --> B{"ApprovalMode Check"}
    B -->|Requires Permission| C["Pending Permission Request"]
    C --> B2["ToolApproval Component"]
    B2 -->|User Approves| D["Execute Tool Call"]
    B2 -->|User Denies| E["Reject / Abort Turn"]
    B -->|Auto / YOLO Mode| D
```

Sources: `packages/web-shell/client/components/messages/ToolApproval.tsx`, `packages/web-shell/client/components/messages/AskUserQuestion.tsx`, `packages/web-shell/client/adapters/transcriptAdapter.ts`

---

## 7. Artifact and Trajectory Panels

- **Artifact Panel (`ArtifactPanel.tsx`)**: Manages downloadable and viewable session outputs, such as rendered HTML pages, code snippets, and exported files.
- **Trajectory Panel (`TrajectoryPanel.tsx`)**: Inspects agent thought processes, tool invocation timelines, and execution telemetry (`packages/web-shell/client/components/artifacts/TrajectoryPanel.tsx`).

Sources: `packages/web-shell/client/components/artifacts/ArtifactPanel.tsx`, `packages/web-shell/client/components/artifacts/TrajectoryPanel.tsx`

---

## 8. Settings and Channel Dialogs

Modal dialogs managed through `DialogManager` configurations provide controls for:
- Authentication & OAuth flows (`AuthDialog`).
- Model Provider configuration (`ModelDialog`).
- Workspace settings, MCP management, and channel adapters (`packages/web-shell/client/components/workspace-agents/messages.ts`).

Sources: `packages/web-shell/client/components/dialogs/DialogShell.tsx`, `packages/web-shell/client/settings/messages.ts`

---

## 9. Internationalization and Customization Hooks

- **i18n (`packages/web-shell/client/i18n.tsx`)**: Supports pluralization (`plural.ts`), English (`EN`), and Simplified Chinese (`zh-CN`) translations across all UI components (`packages/web-shell/client/i18n.tsx:69-77`).
- **Customization (`packages/web-shell/client/customization.tsx`)**: Exposes providers enabling hosts to override assistant turn footers, header actions, and custom icon maps.

Sources: `packages/web-shell/client/i18n.tsx`, `packages/web-shell/client/customization.tsx`

---

