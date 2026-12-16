<!-- source: DeepWiki mcp.deepwiki.com · repo alfredxw/denova · page 2 Frontend Application Architecture · fetched 2026-11-12 -->

# Frontend Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/App.tsx
- web/src/components/Chat/AgentMessageItem.tsx
- web/src/components/workbench/ModeRouter.test.tsx
- web/src/components/workbench/ModeRouter.tsx
- web/src/components/workbench/WorkbenchShell.tsx
- web/src/components/workbench/WritingMainRoute.tsx
- web/src/i18n/locales/en-US/workbench.ts
- web/src/i18n/locales/zh-CN/workbench.ts

</details>



The Denova frontend is a React application built with Vite, designed as a multi-mode workbench for creative writing and interactive narrative design. It utilizes a centralized shell architecture that manages complex layouts, mode switching, and persistent UI states.

## Core Bootstrapping & Global State

The application entry point is `App.tsx`, which orchestrates the global state, settings initialization, and the primary layout shell. It manages high-level concerns such as theme application, font settings, and workspace switching [web/src/App.tsx:69-122]().

### Global Orchestration
*   **Workspace Management**: Handles switching between different book projects and local directories [web/src/App.tsx:8-11]().
*   **Settings Layering**: Fetches and applies global, user, and project-level settings [web/src/App.tsx:4-5]().
*   **Auto-save & Conflict Recovery**: Monitors file changes and manages the autosave lifecycle, including conflict resolution [web/src/App.tsx:50-53]().

### State Management
The frontend relies on `Zustand` for global UI state (via `useWorkspaceStore`) and specialized feature stores (like `useInteractiveStore` for game mode) [web/src/App.tsx:14-15]().

Sources: [web/src/App.tsx:1-122](), [web/src/stores/workspace-store.ts]()

## Workbench Shell & Layout System

The `WorkbenchShell` serves as the primary UI framework, providing a consistent container for all application modes. It implements a flexible, resizable panel system using `react-resizable-panels` [web/src/components/workbench/WorkbenchShell.tsx:8-9]().

*   **Activity Bar**: A vertical navigation strip (collapsible or expanded) that allows users to switch between major functional areas like Writing, Agent Chat, and Settings [web/src/components/workbench/WorkbenchShell.tsx:90-97]().
*   **Stable Portals**: Uses a custom `StablePortalSlot` system to ensure that heavy UI components (like the LLM chat or editor) remain mounted and preserve state during layout transitions [web/src/components/workbench/WorkbenchShell.tsx:13-16]().
*   **Responsive Design**: Automatically switches to a `WorkspaceMobileLayout` when a mobile viewport is detected [web/src/components/workbench/WorkbenchShell.tsx:148-150]().

For details, see [Workbench Shell & Layout System](#2.1).

Sources: [web/src/components/workbench/WorkbenchShell.tsx:1-162]()

## Mode Routing & Navigation

The `ModeRouter` is the functional heart of the UI, determining which "Mode" is currently active and how data flows between the sidebar, main stage, and right-hand panels [web/src/components/workbench/ModeRouter.tsx:52-163]().

### System Mode Mapping

| Mode | Component | Primary Purpose |
| :--- | :--- | :--- |
| `ide` | `WritingMainRoute` | Standard Markdown writing with chapter management. |
| `interactive` | `InteractiveLayout` | Turn-based story generation and game-like interaction. |
| `agentchat` | `AgentChatWorkbenchRoute` | Dedicated workspace for deep agent interaction. |

### Component Hierarchy
The following diagram illustrates how the frontend components map to logical application spaces.

**Frontend Component Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Interaction"]
        Mode["Application Mode"]
    end

    subgraph "Code Entity Space (React)"
        App["App.tsx"]
        Shell["WorkbenchShell.tsx"]
        Router["ModeRouter.tsx"]
        
        Writing["WritingMainRoute.tsx"]
        Game["InteractiveLayout.tsx"]
        Chat["AgentChatWorkbenchRoute.tsx"]
        
        Tabs["TabController.tsx"]
        Editor["MarkdownEditor.tsx"]
    end

    User --> App
    App --> Shell
    Shell --> Router
    Router -- "mode === 'ide'" --> Writing
    Router -- "mode === 'interactive'" --> Game
    Router -- "mode === 'agentchat'" --> Chat
    
    Writing --> Tabs
    Writing --> Editor
```
Sources: [web/src/components/workbench/ModeRouter.tsx:32-163](), [web/src/components/workbench/WritingMainRoute.tsx:132-167]()

## Major UI Subsystems

### Writing Mode (IDE)
The IDE mode is centered around the `WritingMainRoute`, which combines a `TabController` for file management and a `MarkdownEditor` (based on TipTap) for content creation [web/src/components/workbench/WritingMainRoute.tsx:142-171]().
For details, see [Writing Mode (IDE)](#2.2).

### Chat & Agent Panel
The `AgentPanel` is a persistent right-hand panel that facilitates communication with the writing assistant. It handles streaming messages, tool execution cards, and human-in-the-loop approvals [web/src/components/Chat/AgentMessageItem.tsx:32-84]().
For details, see [Chat & Agent Panel UI](#2.3).

### Agent Chat Workspace
The `AgentChatWorkbenchRoute` provides a full-screen view for managing multiple agent sessions, viewing project navigation, and accessing historical trajectories [web/src/components/workbench/AgentChatWorkbenchRoute.tsx]().
For details, see [Agent Chat Workspace](#2.4).

### Settings & Configuration
The settings system uses a layered approach, allowing users to override global defaults at the project level. The `SettingsView` manages model profiles, API keys, and typography [web/src/components/workbench/ModeRouter.tsx:178-185]().
For details, see [Settings & Configuration UI](#2.5).

### Home View & Book Management
The entry point for book selection and workspace management, including tools for importing character cards and managing the local book library [web/src/App.tsx:90-98]().
For details, see [Home View & Book Management](#2.6).

## Internationalization (i18n)
Denova supports a bilingual UI (English/Chinese). The workbench utilizes a modular i18n structure where keys are grouped by functional area (e.g., `workbench.activity.writing`) [web/src/i18n/locales/en-US/workbench.ts:17](), [web/src/i18n/locales/zh-CN/workbench.ts:17]().

Sources: [web/src/i18n/locales/en-US/workbench.ts:1-56](), [web/src/i18n/locales/zh-CN/workbench.ts:1-56]()

---

