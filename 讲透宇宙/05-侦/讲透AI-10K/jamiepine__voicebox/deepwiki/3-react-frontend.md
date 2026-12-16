<!-- source: DeepWiki mcp.deepwiki.com · repo jamiepine/voicebox · page 3 React Frontend · fetched 2026-11-19 -->

# React Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/src/components/AppFrame/AppFrame.tsx](app/src/components/AppFrame/AppFrame.tsx)
- [app/src/components/AudioPlayer/AudioKeepAlive.tsx](app/src/components/AudioPlayer/AudioKeepAlive.tsx)
- [app/src/components/MainEditor/MainEditor.tsx](app/src/components/MainEditor/MainEditor.tsx)
- [app/src/lib/queryClient.ts](app/src/lib/queryClient.ts)
- [app/src/main.tsx](app/src/main.tsx)
- [app/src/stores/serverStore.ts](app/src/stores/serverStore.ts)
- [app/src/stores/uiStore.ts](app/src/stores/uiStore.ts)
- [web/src/platform/lifecycle.ts](web/src/platform/lifecycle.ts)

</details>



The Voicebox React frontend is a modern, single-page application built with **React**, **TypeScript**, and **Vite**. It serves as the primary user interface for both the Tauri desktop application and the web-based version. The architecture emphasizes real-time feedback, non-linear audio editing, and a modular state management system.

## Application Structure

The application is initialized in `main.tsx` [app/src/main.tsx:10-17]() and managed by `App.tsx`, which handles the server bootstrap lifecycle for the Tauri environment and defines the core view logic. Routing is handled by `TanStack Router` with a centralized route tree.

### Core Layout Components
*   **Sidebar**: Provides access to major feature tabs (Generate, Stories, Captures, Voices, Effects, Models, Settings).
*   **AppFrame**: Manages the global layout shell, including the `AudioKeepAlive` mechanism to prevent OS audio session dormancy by looping a silent WAV file [app/src/components/AppFrame/AppFrame.tsx:26-39](), [app/src/components/AudioPlayer/AudioKeepAlive.tsx:13-35]().
*   **AudioPlayer**: A persistent global component for visual waveform playback, displayed when the user is not in the multi-track story editor [app/src/components/AppFrame/AppFrame.tsx:35-35]().
*   **MainEditor**: The default view (`/`) combining `ProfileList`, `HistoryTable`, and the `FloatingGenerateBox` [app/src/components/MainEditor/MainEditor.tsx:81-125]().
*   **DictateWindow**: A specialized, transparent webview used for the floating dictation pill.

### Navigation and Code Mapping
The following diagram maps high-level UI concepts to their respective code entities and routes.

**UI to Code Mapping**
```mermaid
graph TD
    subgraph "Routing (router.tsx)"
        ROOT["RootLayout"] -- "/" --> GE["MainEditor (Generate)"]
        ROOT -- "/stories" --> ST["StoriesTab"]
        ROOT -- "/captures" --> CP["CapturesTab"]
        ROOT -- "/voices" --> VO["VoicesTab"]
        ROOT -- "/effects" --> EF["EffectsTab"]
        ROOT -- "/settings" --> SE["SettingsLayout"]
    end

    subgraph "Feature Components"
        GE --> HT["HistoryTable.tsx"]
        GE --> FGB["FloatingGenerateBox.tsx"]
        ST --> STE["StoryTrackEditor.tsx"]
        VO --> PL["ProfileList.tsx"]
    end

    subgraph "Global Shell"
        MAIN["main.tsx"] --> APP["App.tsx"]
        APP --> AFRAME["AppFrame.tsx"]
        AFRAME --> AKA["AudioKeepAlive.tsx"]
        AFRAME --> APL["AudioPlayer.tsx"]
        AFRAME --> STE2["StoryTrackEditor.tsx"]
    end
```
Sources: [app/src/main.tsx:10-17](), [app/src/components/AppFrame/AppFrame.tsx:15-39](), [app/src/components/MainEditor/MainEditor.tsx:81-125](), [app/src/components/AudioPlayer/AudioKeepAlive.tsx:37-85]()

## State Management and Data Flow

Voicebox uses **Zustand** for client-side state management and **TanStack Query** for server-state synchronization.

*   **Zustand Stores**: Manage transient UI state and persistent settings. Key stores include `useServerStore` for connection URLs and server modes [app/src/stores/serverStore.ts:64-92](), `useUIStore` for modal states and theme persistence [app/src/stores/uiStore.ts:66-109](), and stores for audio playback and effects. For details, see [State Management (Zustand Stores)](#3.1).
*   **API Client**: A centralized `apiClient` handles communication with the FastAPI backend. It is used alongside custom hooks for data fetching and mutations, with a shared `queryClient` managing cache invalidation when server URLs change [app/src/lib/queryClient.ts:10-19](), [app/src/stores/serverStore.ts:26-28](). For details, see [API Client and Type System](#3.2).

### Lifecycle and Platform Abstraction
The frontend interacts with the backend through a platform abstraction layer. In the web version, `webLifecycle` assumes the server is managed externally and defaults to a loopback address or environment variable [web/src/platform/lifecycle.ts:7-12](), [app/src/stores/serverStore.ts:30-47]().

**Startup Lifecycle**
```mermaid
graph LR
    subgraph "Frontend Bootstrap (App.tsx)"
        START["MainApp Mount"] --> CHECK["isTauri?"]
        CHECK -- "Yes" --> SIDE["platform.lifecycle.startServer"]
        CHECK -- "No" --> WEB["webLifecycle (External)"]
        SIDE --> READY["setServerReady(true)"]
        WEB --> READY
    end

    subgraph "Data Sync (serverStore.ts)"
        READY --> URL["useServerStore.setServerUrl"]
        URL --> INV["invalidateAllServerData"]
        INV --> QC["queryClient.invalidateQueries"]
    end
```
Sources: [web/src/platform/lifecycle.ts:4-39](), [app/src/stores/serverStore.ts:26-28](), [app/src/stores/serverStore.ts:68-74](), [app/src/lib/queryClient.ts:10-19]()

## Major Feature Areas

### Speech Generation and History
The generation interface is anchored by the `FloatingGenerateBox`. The `HistoryTable` provides management of previous generations, including infinite scroll and playback synchronization [app/src/components/MainEditor/MainEditor.tsx:121-124]().
For details, see [Speech Generation UI](#3.3) and [Generation History and Audio Player](#3.5).

### Voice Profiles and Samples
Users manage voice identities through the Voices tab and `ProfileList`. This includes importing profiles via `.voicebox.zip` files [app/src/components/MainEditor/MainEditor.tsx:39-53]() and managing draft state for new profiles [app/src/stores/uiStore.ts:18-29]().
For details, see [Voice Profiles UI](#3.4).

### Stories (Multi-Track Editor)
The Stories tab provides a non-linear editor. The `AppFrame` dynamically switches from the standard `AudioPlayer` to the `StoryTrackEditor` when a story is active [app/src/components/AppFrame/AppFrame.tsx:32-36]().
For details, see [Stories Editor (Multi-Track Timeline)](#3.6).

### Audio Effects
The effects system allows users to build post-processing chains. The UI is accessible via the `/effects` route.
For details, see [Effects Chain UI](#3.7).

### Captures and Dictation
The captures subsystem handles system-wide audio capture and transcription. It includes a dedicated `CapturesTab` and a specialized `DictateWindow` webview.
For details, see [Captures and Dictation](#3.9).

### Server Settings and Auto-Updater
The settings interface provides controls for GPU acceleration, model management, and server connectivity [app/src/stores/serverStore.ts:5-20](). It also manages the application theme (light/dark/system) [app/src/stores/uiStore.ts:92-97]().
For details, see [Server Settings and Auto-Updater](#3.8).

## Technical Child Pages
- [State Management (Zustand Stores)](#3.1)
- [API Client and Type System](#3.2)
- [Speech Generation UI](#3.3)
- [Voice Profiles UI](#3.4)
- [Generation History and Audio Player](#3.5)
- [Stories Editor (Multi-Track Timeline)](#3.6)
- [Effects Chain UI](#3.7)
- [Server Settings and Auto-Updater](#3.8)
- [Captures and Dictation](#3.9)

Sources: [app/src/main.tsx:1-17](), [app/src/components/AppFrame/AppFrame.tsx:1-39](), [app/src/components/MainEditor/MainEditor.tsx:1-158](), [app/src/stores/serverStore.ts:1-92](), [app/src/stores/uiStore.ts:1-109](), [web/src/platform/lifecycle.ts:1-41]()

---

