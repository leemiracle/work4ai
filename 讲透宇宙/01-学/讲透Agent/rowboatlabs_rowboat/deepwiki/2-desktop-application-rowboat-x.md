<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 2 Desktop Application (Rowboat X) · fetched 2026-11-13 -->

# Desktop Application (Rowboat X)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/apps/main/src/ipc.ts](apps/x/apps/main/src/ipc.ts)
- [apps/x/apps/main/src/main.ts](apps/x/apps/main/src/main.ts)
- [apps/x/apps/renderer/src/App.css](apps/x/apps/renderer/src/App.css)
- [apps/x/apps/renderer/src/App.tsx](apps/x/apps/renderer/src/App.tsx)
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx](apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx)
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx](apps/x/apps/renderer/src/components/chat-sidebar.tsx)
- [apps/x/apps/renderer/src/components/email-view.tsx](apps/x/apps/renderer/src/components/email-view.tsx)
- [apps/x/apps/renderer/src/components/meetings-view.tsx](apps/x/apps/renderer/src/components/meetings-view.tsx)
- [apps/x/apps/renderer/src/components/settings-dialog.tsx](apps/x/apps/renderer/src/components/settings-dialog.tsx)
- [apps/x/apps/renderer/src/components/sidebar-content.tsx](apps/x/apps/renderer/src/components/sidebar-content.tsx)
- [apps/x/packages/shared/src/ipc.ts](apps/x/packages/shared/src/ipc.ts)

</details>



Rowboat X is a local-first Electron application designed as a personal AI coworker with memory. It integrates deep knowledge management, real-time synchronization with external productivity tools, and an AI copilot capable of executing complex workflows using a local knowledge graph.

## System Architecture

The application follows a standard Electron multi-process architecture, separating system-level operations from the user interface. It utilizes a custom protocol `app://` to serve the renderer process and local workspace files in production [apps/x/apps/main/src/main.ts:123-133]().

### Process Model Diagram

```mermaid
graph TD
    subgraph "Main_Process_(Node.js)"
        Main["main.ts"]
        IpcHandlers["ipc.ts"]
        Core["@x/core"]
        SyncServices["Sync Services"]
        QuickAsk["quick-ask.ts"]
        Updater["updater.ts"]
        BrowserView["browser/view.ts"]
        
        Main --> IpcHandlers
        IpcHandlers --> Core
        Core --> SyncServices
        Main --> QuickAsk
        Main --> Updater
        Main --> BrowserView
    end

    subgraph "Renderer_Process_(React)"
        App["App.tsx"]
        Sidebar["sidebar-content.tsx"]
        Chat["chat-sidebar.tsx"]
        Editor["markdown-editor.tsx"]
        QuickAskBar["quick-ask-bar.tsx"]
        SettingsDialog["settings-dialog.tsx"]
        EmailView["email-view.tsx"]
        MeetingsView["meetings-view.tsx"]
        VideoCallView["video-call-view.tsx"]
        
        App --> Sidebar
        App --> Chat
        App --> Editor
        App --> SettingsDialog
        App --> EmailView
        App --> MeetingsView
        App --> VideoCallView
    end

    subgraph "Preload_Script"
        Preload["preload.js"]
    end

    IpcHandlers <--- "window.ipc" ---> Preload
    Preload <--- "window.ipc" ---> App
    Preload <--- "window.ipc" ---> QuickAskBar
    
    SyncServices --> ExternalAPI["External APIs"]
```

Sources:
- [apps/x/apps/main/src/main.ts:1-40]()
- [apps/x/apps/renderer/src/App.tsx:1-118]()
- [apps/x/apps/main/src/quick-ask.ts:1-49]()
- [apps/x/apps/main/src/updater.ts]()
- [apps/x/apps/main/src/browser/view.ts]()
- [apps/x/apps/renderer/src/components/sidebar-content.tsx:1-218]()
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx:1-143]()
- [apps/x/apps/renderer/src/components/settings-dialog.tsx:1-149]()
- [apps/x/apps/renderer/src/components/email-view.tsx:1-168]()
- [apps/x/apps/renderer/src/components/meetings-view.tsx:1-219]()
- [apps/x/apps/renderer/src/components/video-call-view.tsx]()

## Core Components

The Desktop application is organized into several functional areas that work together to provide a seamless AI-augmented workspace.

### Main Process and Windows
The Electron main process manages the application's lifecycle, including custom protocol handling (`app://`), system tray integration, application menus, and auto-updates. It also handles deep links and manages specialized windows like the Quick Ask companion and the isolated browser view. For details, see [Main Process and Windows](#2.1).

Sources:
- [apps/x/apps/main/src/main.ts:1-147]()
- [apps/x/packages/shared/src/ipc.ts:128-138]()

### IPC Communication
Inter-process communication (IPC) between the main and renderer processes is type-safe, defined by `ipcSchemas` in `@x/shared` [apps/x/packages/shared/src/ipc.ts:140-141](). The main process registers handlers for these IPC calls [apps/x/apps/main/src/ipc.ts:1-2](), while the renderer process accesses them via `window.ipc`. This system also supports event broadcasting and a workspace watcher. For details, see [IPC Communication](#2.2).

Sources:
- [apps/x/packages/shared/src/ipc.ts:1-170]()
- [apps/x/apps/main/src/ipc.ts:1-118]()

### Renderer Shell and Navigation
The `App.tsx` component [apps/x/apps/renderer/src/App.tsx:1]() is the root of the renderer application, managing view routing, navigation, and overall UI state. It includes components for sidebar navigation (`SidebarContentPanel`) [apps/x/apps/renderer/src/components/sidebar-content.tsx:46-56](), tab bars, and theming. Persistent viewer caches are used to maintain state across views. For details, see [Renderer Shell and Navigation](#2.3).

Sources:
- [apps/x/apps/renderer/src/App.tsx:1-118]()
- [apps/x/apps/renderer/src/components/sidebar-content.tsx:1-218]()

### Chat and Copilot UI
The primary AI interaction occurs through the `ChatSidebar` [apps/x/apps/renderer/src/components/chat-sidebar.tsx:145]() and `ChatSessionComposer` [apps/x/apps/renderer/src/App.tsx:16]() components. This includes managing chat sessions, a rich composer with mentions and attachments, rendering conversation turns, and handling tool cards and permission requests. For details, see [Chat and Copilot UI](#2.4).

Sources:
- [apps/x/apps/renderer/src/App.tsx:13-19]()
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx:1-143]()
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx:1-209]()

### Editors and Viewers
Rowboat X provides various editors and viewers for different content types. The `MarkdownEditor` [apps/x/apps/renderer/src/App.tsx:11]() is a Tiptap-based editor supporting wiki links and interactive blocks (e.g., email, calendar, tasks). Specialized viewers exist for PPTX, spreadsheets, DOCX, HTML, and images. For details, see [Editors and Viewers](#2.5).

Sources:
- [apps/x/apps/renderer/src/App.tsx:11-29]()

### Email and Meetings Surfaces
The application includes built-in clients for email and meetings. The `EmailView` [apps/x/apps/renderer/src/App.tsx:45]() provides a Gmail client with features like thread management, composing, drafts, and smart reply heuristics. The `MeetingsView` [apps/x/apps/renderer/src/App.tsx:52]() displays calendar events, facilitates meeting preparation, and supports live notes. For details, see [Email and Meetings Surfaces](#2.6).

Sources:
- [apps/x/apps/renderer/src/App.tsx:45-52]()
- [apps/x/apps/renderer/src/components/email-view.tsx:1-168]()
- [apps/x/apps/renderer/src/components/meetings-view.tsx:1-219]()
- [apps/x/apps/renderer/src/App.css:88-275]()

### Quick Ask Companion, Voice and Video
The "Skipper" hover companion window provides quick access to AI. This includes global shortcuts, push-to-talk functionality, voice mode integration with Deepgram/ElevenLabs, meeting transcription, and video call capabilities via `VideoCallView` [apps/x/apps/renderer/src/App.tsx:117](). For details, see [Quick Ask Companion, Voice and Video](#2.7).

Sources:
- [apps/x/apps/main/src/quick-ask.ts:1-49]()
- [apps/x/apps/renderer/src/App.tsx:114-117]()
- [apps/x/apps/renderer/src/components/chat-input-with-mentions.tsx:206-209]()

### Tasks, Todos and Knowledge Views
The application offers various views for managing information. This includes `BgTasksView` [apps/x/apps/renderer/src/App.tsx:40]() for background tasks, `TodoView` [apps/x/apps/renderer/src/App.tsx:51]() for personal todos, and `KnowledgeView` [apps/x/apps/renderer/src/App.tsx:47]() for browsing the knowledge graph. A search dialog and dock sidebar further enhance navigation. For details, see [Tasks, Todos and Knowledge Views](#2.8).

Sources:
- [apps/x/apps/renderer/src/App.tsx:39-51]()
- [apps/x/apps/renderer/src/components/sidebar-content.tsx:187-218]()

## Interface Layout

The renderer UI is built with React and Tailwind CSS, utilizing a dual-pane system for chat and knowledge management.

| Component | Responsibility | File Path |
|-----------|----------------|-----------|
| `App` | Root state orchestration, tab management, and IPC event routing | [apps/x/apps/renderer/src/App.tsx]() |
| `ChatSidebar` | Main chat interface, conversation rendering, and composer | [apps/x/apps/renderer/src/components/chat-sidebar.tsx]() |
| `SidebarContentPanel` | Navigation for Knowledge tree, Chat history, and Background tasks | [apps/x/apps/renderer/src/components/sidebar-content.tsx]() |
| `SettingsDialog` | Centralized management for account, models, MCP, and security | [apps/x/apps/renderer/src/components/settings-dialog.tsx]() |
| `EmailView` | Built-in Gmail client for threads, compose, and labels | [apps/x/apps/renderer/src/components/email-view.tsx]() |
| `MeetingsView` | Calendar events, meeting prep, and live notes | [apps/x/apps/renderer/src/components/meetings-view.tsx]() |
| `VideoCallView` | Video call interface and talking head | [apps/x/apps/renderer/src/components/video-call-view.tsx]() |

Sources:
- [apps/x/apps/renderer/src/App.tsx:1-118]()
- [apps/x/apps/renderer/src/components/chat-sidebar.tsx:1-143]()
- [apps/x/apps/renderer/src/components/sidebar-content.tsx:1-218]()
- [apps/x/apps/renderer/src/components/settings-dialog.tsx:1-149]()
- [apps/x/apps/renderer/src/components/email-view.tsx:1-168]()
- [apps/x/apps/renderer/src/components/meetings-view.tsx:1-219]()
- [apps/x/apps/renderer/src/components/video-call-view.tsx]()

## Data Flow: Sync to Knowledge

This diagram illustrates how the system bridges external data into the local knowledge space using specific core modules.

```mermaid
graph LR
    subgraph "External_Data_Sources"
        Gmail["Google Gmail API"]
        Cal["Google Calendar API"]
        Fireflies["Fireflies GraphQL"]
        Granola["Granola API"]
    end

    subgraph "Core_Sync_Modules_(@x/core)"
        initGmailSync["sync_gmail.ts"]
        initCalendarSync["sync_calendar.ts"]
        initFirefliesSync["sync_fireflies.ts"]
        initGranolaSync["granola/sync.ts"]
    end

    subgraph "Knowledge_Processing"
        initGraphBuilder["build_graph.ts"]
        initNoteTagging["tag_notes.ts"]
    end

    Gmail --> initGmailSync
    Cal --> initCalendarSync
    Fireflies --> initFirefliesSync
    Granola --> initGranolaSync

    initGmailSync --> Workspace["Local Markdown (.md)"]
    initCalendarSync --> Workspace
    initFirefliesSync --> Workspace
    initGranolaSync --> Workspace

    Workspace --> initNoteTagging
    initNoteTagging --> initGraphBuilder
    initGraphBuilder --> KG["Knowledge Graph Index"]
```

Sources:
- [apps/x/apps/main/src/main.ts:23-31]()
- [apps/x/apps/main/src/ipc.ts:81-88]()

## Build and Distribution

The application uses **Electron Forge** for packaging and distribution, including platform-specific installers and auto-update support.

- **Auto-Updates**: The `updater.ts` module manages the lifecycle of the client auto-updater, checking for new releases and staging downloads [apps/x/packages/shared/src/ipc.ts:128-138](). The `UpdateSettings` component in the renderer provides UI for this [apps/x/apps/renderer/src/components/settings-dialog.tsx:170-200]().
- **Deep Link Handling**: The app registers the `rowboat://` deep link scheme to handle external triggers and protocol activation [apps/x/apps/main/src/main.ts:123-133]().
- **Multi-Window Management**: Beyond the main window, the app manages specialized windows for meeting detection popups and screen-pointer overlays [apps/x/apps/main/src/meeting-popup.ts]() and the Quick Ask companion window [apps/x/apps/main/src/quick-ask.ts]().

Sources:
- [apps/x/apps/main/src/main.ts:1-147]()
- [apps/x/packages/shared/src/ipc.ts:128-138]()
- [apps/x/apps/renderer/src/components/settings-dialog.tsx:170-200]()
- [apps/x/apps/main/src/meeting-popup.ts]()
- [apps/x/apps/main/src/quick-ask.ts]()

---

