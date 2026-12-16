# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [electron/lib/tools.ts](electron/lib/tools.ts)
- [images/ScreenShot.png](images/ScreenShot.png)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the AI Short Video Factory application, an Electron-based desktop tool for automated video content generation. It introduces the application's purpose, core capabilities, technology stack, and high-level architecture. 

For detailed information about specific subsystems, see:
- Application architecture and process communication: [Application Architecture](#2)
- Video generation workflow and pipeline stages: [Video Generation Pipeline](#3)
- Core infrastructure modules (FFmpeg, TTS, Database): [Core Infrastructure](#4)
- User interface components and layouts: [User Interface Components](#5)
- Build system and distribution: [Build and Distribution System](#6)

**Sources:** [package.json:1-84](), [README.md:1-195](), [CHANGELOG.md:1-75]()

---

## What is AI Short Video Factory

AI Short Video Factory (`short-video-factory`) is an open-source desktop application that automates short-form video production through AI-powered content generation and intelligent video editing. The application transforms simple text prompts and raw video assets into polished marketing or entertainment videos with synthesized voiceovers, automated editing, and synchronized subtitles.

The application runs entirely locally, ensuring user data privacy and security. It eliminates manual video editing tasks by orchestrating multiple AI services and video processing tools into a streamlined four-stage pipeline: text generation, speech synthesis, asset selection, and video rendering.

**Target Use Cases:**
- Product marketing videos with AI-generated scripts
- Social media content with automated voice narration
- Educational content with synchronized subtitles
- Entertainment/lifestyle videos with mood-matched editing

**Sources:** [package.json:2-3](), [README.md:44-62]()

---

## Core Capabilities

The application provides the following key features:

| Capability | Description | Implementation |
|------------|-------------|----------------|
| **AI Text Generation** | Generates video scripts from user prompts using OpenAI-compatible LLM APIs | `TextGenerate` component with configurable API endpoints |
| **Speech Synthesis** | Converts text scripts to natural speech with multiple voice options | Edge TTS integration via `electron/tts/index.ts` |
| **Automated Video Editing** | Intelligently segments and combines video clips to match audio duration | `VideoManage` component with randomized segment selection |
| **Subtitle Rendering** | Automatically generates and overlays synchronized captions | FFmpeg filter complex with subtitle file input |
| **Background Music** | Randomly selects and mixes background music with voiceover | Music metadata extraction and audio mixing |
| **Batch Processing** | Continuously generates videos in sequence based on presets | Auto-batch mode in Home view orchestrator |
| **Multi-Language Support** | Provides UI and TTS in multiple languages (Chinese, English) | i18next with `locales/zh-CN/` and `locales/en/` |
| **Cross-Platform** | Runs on Windows, macOS (Intel/Apple Silicon), and Linux | Electron framework with platform-specific builds |

**Sources:** [README.md:48-61](), [CHANGELOG.md:59-67]()

---

## Technology Stack and Dependencies

The following diagram shows the core technologies and npm packages that power the application:

### Technology Stack Architecture

```mermaid
graph TB
    subgraph "Runtime Framework"
        Electron["electron<br/>^22.3.27<br/>Desktop Framework"]
        NodeJS["Node.js >=22.17.0<br/>Main Process Runtime"]
        Chromium["Chromium<br/>Renderer Process"]
    end
    
    subgraph "Frontend Layer"
        Vue["vue<br/>^3.5.17<br/>UI Framework"]
        Vuetify["vuetify<br/>^3.11.5<br/>Material Design"]
        VueRouter["vue-router<br/>^4.5.1<br/>Navigation"]
        Pinia["pinia<br/>^3.0.3<br/>State Management"]
        PiniaPlugin["pinia-plugin-persistedstate<br/>^4.4.1"]
    end
    
    subgraph "Build System"
        Vite["vite<br/>^7.0.3<br/>Build Tool"]
        VitePluginElectron["vite-plugin-electron<br/>^0.29.0"]
        TypeScript["typescript<br/>5.6.2"]
        ElectronBuilder["electron-builder<br/>^24.13.3"]
    end
    
    subgraph "Video Processing"
        FFmpegStatic["ffmpeg-static<br/>^5.2.0<br/>Video Encoder"]
        MusicMetadata["music-metadata<br/>^11.7.3<br/>Audio Analysis"]
        Subtitle["subtitle<br/>4.2.2-alpha.0<br/>Caption Parser"]
    end
    
    subgraph "AI & External Services"
        AISDKOpenAI["@ai-sdk/openai<br/>^1.3.23"]
        AI["ai<br/>^4.3.19<br/>LLM SDK"]
        EdgeTTSImpl["Edge TTS<br/>WebSocket Protocol"]
    end
    
    subgraph "Data Layer"
        BetterSQLite3["better-sqlite3<br/>9.6.0<br/>Local Database"]
        FS["Node.js fs<br/>File System Access"]
    end
    
    subgraph "Internationalization"
        I18next["i18next<br/>^25.4.0"]
        I18nextFS["i18next-fs-backend<br/>^2.3.2<br/>Main Process"]
        I18nextHTTP["i18next-http-backend<br/>^3.0.2<br/>Renderer Process"]
        I18nextVue["i18next-vue<br/>^5.3.0"]
    end
    
    subgraph "Utilities"
        Axios["axios<br/>^1.11.0<br/>HTTP Client"]
        WebSocket["ws<br/>^8.18.3<br/>WebSocket Client"]
        Mitt["mitt<br/>^3.0.1<br/>Event Bus"]
        VueUse["@vueuse/core<br/>^13.5.0"]
    end
    
    Electron --> NodeJS
    Electron --> Chromium
    
    Vue --> Chromium
    Vuetify --> Vue
    VueRouter --> Vue
    Pinia --> Vue
    PiniaPlugin --> Pinia
    
    Vite --> VitePluginElectron
    VitePluginElectron --> Electron
    TypeScript --> Vite
    ElectronBuilder --> Electron
    
    FFmpegStatic --> NodeJS
    MusicMetadata --> NodeJS
    
    AISDKOpenAI --> AI
    AI --> Axios
    EdgeTTSImpl --> WebSocket
    
    BetterSQLite3 --> NodeJS
    FS --> NodeJS
    
    I18next --> I18nextFS
    I18next --> I18nextHTTP
    I18nextVue --> I18next
    I18nextVue --> Vue
```

**Package Manager:** The project uses `pnpm` (>=10.12.4) for dependency management with workspace configuration and selective build optimizations.

**Sources:** [package.json:22-83]()

---

## Application Structure

The application follows Electron's dual-process architecture with clear separation between system-level operations and user interface concerns. The following diagram maps the logical architecture to actual code entities:

### Electron Process Architecture with Code Entities

```mermaid
graph TB
    subgraph "Main Process (Node.js)"
        MainEntry["electron/main.ts<br/>Application Entry Point"]
        IPCHandler["electron/ipc.ts<br/>IPC Handler Registration"]
        
        subgraph "System Modules"
            FFmpegModule["electron/ffmpeg/index.ts<br/>renderVideo()"]
            TTSModule["electron/tts/index.ts<br/>edgeTtsSynthesizeToFile()"]
            DBModule["electron/lib/db.ts<br/>SQLite Operations"]
            ToolsModule["electron/lib/tools.ts<br/>generateUniqueFileName()"]
        end
        
        subgraph "I18n Backend"
            MainI18n["electron/i18n/index.ts<br/>i18next Configuration"]
        end
        
        LocalFS[("File System<br/>app.getPath('temp')<br/>Video Assets")]
        SQLiteDB[("SQLite Database<br/>better-sqlite3")]
        
        MainEntry --> IPCHandler
        IPCHandler --> FFmpegModule
        IPCHandler --> TTSModule
        IPCHandler --> DBModule
        FFmpegModule --> LocalFS
        TTSModule --> LocalFS
        DBModule --> SQLiteDB
        MainEntry --> MainI18n
    end
    
    subgraph "Renderer Process (Vue + Vuetify)"
        VueEntry["src/main.ts<br/>createApp()"]
        Router["src/router/index.ts<br/>vue-router"]
        
        subgraph "Layout"
            DefaultLayout["src/layout/default.vue<br/>Window Controls + Navigation"]
        end
        
        subgraph "Home View"
            HomeView["src/views/HomeView.vue<br/>Pipeline Orchestrator"]
        end
        
        subgraph "Core Components"
            TextGenerate["src/components/TextGenerate.vue<br/>LLM Interface"]
            VideoManage["src/components/VideoManage.vue<br/>Asset Selection"]
            TtsControl["src/components/TtsControl.vue<br/>Speech Synthesis"]
            ActionToast["src/components/ActionToastEmbed.vue<br/>Error Handling"]
        end
        
        subgraph "State Management"
            AppStore["src/stores/app.ts<br/>useAppStore()"]
            RenderStatus["src/types/setting.global.ts<br/>RenderStatus Enum"]
        end
        
        subgraph "I18n Frontend"
            RendererI18n["src/i18n.ts<br/>i18next-vue"]
            LocaleZH["locales/zh-CN/common.json"]
            LocaleEN["locales/en/common.json"]
        end
        
        VueEntry --> Router
        Router --> DefaultLayout
        DefaultLayout --> HomeView
        HomeView --> TextGenerate
        HomeView --> VideoManage
        HomeView --> TtsControl
        HomeView --> ActionToast
        
        TextGenerate --> AppStore
        VideoManage --> AppStore
        TtsControl --> AppStore
        AppStore --> RenderStatus
        AppStore --> SQLiteDB
        
        VueEntry --> RendererI18n
        RendererI18n --> LocaleZH
        RendererI18n --> LocaleEN
    end
    
    subgraph "IPC Bridge"
        IPCChannels["IPC Channels:<br/>renderVideo<br/>edgeTtsSynthesizeToFile<br/>listFilesFromFolder<br/>i18n-changeLanguage"]
    end
    
    TextGenerate -.->|"invoke()"| IPCChannels
    VideoManage -.->|"invoke()"| IPCChannels
    TtsControl -.->|"invoke()"| IPCChannels
    DefaultLayout -.->|"invoke()"| IPCChannels
    
    IPCChannels -.->|"handle()"| IPCHandler
    
    subgraph "External Services"
        OpenAIAPI["OpenAI-Compatible API<br/>Configurable Endpoint"]
        EdgeTTSService["Edge TTS Service<br/>WebSocket Protocol"]
    end
    
    TextGenerate -.->|"axios.post()"| OpenAIAPI
    TTSModule -.->|"ws connection"| EdgeTTSService
```

**Key Architectural Patterns:**

1. **Process Isolation:** All file system operations, FFmpeg execution, and native module usage occur in the main process. The renderer process has no direct system access.

2. **IPC Communication:** Components in the renderer invoke IPC channels registered in [electron/ipc.ts](), which delegate to specialized modules.

3. **State Centralization:** The `useAppStore()` Pinia store manages configuration, pipeline status, and reactive state. It persists critical settings to SQLite via the main process.

4. **Component Orchestration:** The `HomeView.vue` component coordinates the four-stage pipeline by managing inter-component communication and status transitions.

**Sources:** [package.json:12](), [electron/lib/tools.ts:1-28]()

---

## Video Generation Workflow

The application implements a four-stage pipeline that transforms text prompts into finished videos. Each stage is implemented as a distinct component with clear boundaries:

### Four-Stage Pipeline with Code Entities

```mermaid
graph LR
    subgraph "Stage 1: Text Generation"
        UserPrompt["User Input<br/>Text Prompt Field"]
        TextGenComp["TextGenerate.vue<br/>generateText()"]
        LLMService["OpenAI API<br/>axios.post(apiUrl)"]
        GeneratedScript["Script Output<br/>Editable Textarea"]
        
        UserPrompt --> TextGenComp
        TextGenComp -.->|"HTTP Request"| LLMService
        LLMService -.->|"Streaming Response"| TextGenComp
        TextGenComp --> GeneratedScript
    end
    
    subgraph "Stage 2: Speech Synthesis"
        TtsComp["TtsControl.vue<br/>synthesizeSpeech()"]
        TTSBackend["electron/tts/index.ts<br/>edgeTtsSynthesizeToFile()"]
        AudioFile["Audio File<br/>app.getPath('temp')/audio.mp3"]
        SRTFile["Subtitle File<br/>app.getPath('temp')/captions.srt"]
        
        GeneratedScript --> TtsComp
        TtsComp -->|"ipcRenderer.invoke()"| TTSBackend
        TTSBackend --> AudioFile
        TTSBackend --> SRTFile
    end
    
    subgraph "Stage 3: Asset Selection"
        VideoMgmtComp["VideoManage.vue<br/>getRandomVideoSegments()"]
        AssetFolder["Video Assets Folder<br/>User-configured Path"]
        BGMFolder["BGM Folder<br/>music-metadata"]
        SegmentList["Segment Array<br/>{videoFiles, timeRanges}"]
        
        AudioFile -->|"duration"| VideoMgmtComp
        VideoMgmtComp -->|"ipcRenderer.invoke('listFilesFromFolder')"| AssetFolder
        VideoMgmtComp -->|"Random Selection"| BGMFolder
        VideoMgmtComp --> SegmentList
    end
    
    subgraph "Stage 4: Video Rendering"
        RenderLogic["HomeView.vue<br/>handleRender()"]
        FFmpegBackend["electron/ffmpeg/index.ts<br/>renderVideo()"]
        FFmpegBinary["ffmpeg-static<br/>Native Binary"]
        OutputFile["Output Video<br/>User-configured Path"]
        
        SegmentList --> RenderLogic
        AudioFile --> RenderLogic
        SRTFile --> RenderLogic
        RenderLogic -->|"ipcRenderer.invoke('renderVideo')"| FFmpegBackend
        FFmpegBackend -->|"spawn()"| FFmpegBinary
        FFmpegBinary --> OutputFile
    end
    
    subgraph "State Tracking"
        AppStoreState["app.ts<br/>renderStatus: RenderStatus"]
        StatusEnum["RenderStatus Enum:<br/>Idle | GenerateText |<br/>SynthesizedSpeech | SegmentVideo |<br/>Rendering | Completed | Failed"]
        
        TextGenComp -.->|"updateStatus()"| AppStoreState
        TtsComp -.->|"updateStatus()"| AppStoreState
        VideoMgmtComp -.->|"updateStatus()"| AppStoreState
        RenderLogic -.->|"updateStatus()"| AppStoreState
        AppStoreState --> StatusEnum
    end
    
    AutoBatch["Auto Batch Mode<br/>Continuous Loop"]
    OutputFile -.->|"if enabled"| AutoBatch
    AutoBatch -.->|"restart"| UserPrompt
```

**Pipeline Flow:**

1. **Text Generation:** User enters a prompt in `TextGenerate.vue`, which calls an OpenAI-compatible API endpoint. The response is displayed in an editable textarea.

2. **Speech Synthesis:** The script text is passed to `TtsControl.vue`, which invokes `edgeTtsSynthesizeToFile()` via IPC. The backend generates both an audio file and an SRT subtitle file in the temporary directory.

3. **Asset Selection:** `VideoManage.vue` receives the audio duration and randomly selects video segments from the user's asset folder. It also picks a random BGM file and extracts its metadata.

4. **Video Rendering:** `HomeView.vue` collects all inputs (video segments, audio, subtitles, BGM) and invokes `renderVideo()`. The FFmpeg module constructs a complex filter chain and executes the native FFmpeg binary to produce the final video.

**Status Tracking:** The `RenderStatus` enum in [src/types/setting.global.ts]() defines seven states: `Idle`, `GenerateText`, `SynthesizedSpeech`, `SegmentVideo`, `Rendering`, `Completed`, and `Failed`. The UI reacts to status changes to show progress indicators and enable/disable controls.

**Sources:** [README.md:79-82](), [CHANGELOG.md:62-66]()

---

## Key Design Principles

### Security Through Process Isolation

The application enforces strict security boundaries by leveraging Electron's process model:

- **No Direct File Access:** The renderer process cannot directly read or write files. All file operations go through IPC handlers in the main process.
- **Validated IPC Calls:** The [electron/ipc.ts]() module validates all IPC requests and sanitizes file paths.
- **Temporary File Management:** Generated assets are stored in `app.getPath('temp')/short-video-factory/` as returned by `getAppTempPath()` in [electron/lib/tools.ts:25-27]().

### Local-First Architecture

All processing occurs locally to ensure user privacy:

- **No Cloud Storage:** Videos, audio, and scripts are stored only on the user's machine.
- **External API Calls:** Only text generation (LLM API) and TTS synthesis (Edge TTS service) require internet connectivity. These are opt-in features with user-provided credentials.
- **Offline Rendering:** FFmpeg operations run entirely offline using the bundled `ffmpeg-static` binary.

### Extensibility Points

The application is designed for future enhancements:

- **LLM API Abstraction:** `TextGenerate.vue` accepts any OpenAI-compatible endpoint, supporting custom models and providers.
- **TTS Modularity:** The [electron/tts/index.ts]() module can be extended to support additional TTS backends beyond Edge TTS.
- **Filter Customization:** FFmpeg filter chains are generated programmatically in [electron/ffmpeg/index.ts](), enabling future subtitle effects and video filters.

**Sources:** [README.md:59](), [electron/lib/tools.ts:25-27]()

---

## Development and Deployment

The application uses a modern development workflow:

| Aspect | Implementation |
|--------|----------------|
| **Package Manager** | `pnpm` (>=10.12.4) with workspace configuration [package.json:79]() |
| **Development Server** | `npm run dev` launches Vite with hot-reload [package.json:14]() |
| **Build Pipeline** | `npm run build` compiles TypeScript, bundles with Vite, and packages with `electron-builder` [package.json:15]() |
| **Post-Install Hook** | `scripts/post-install.js` configures FFmpeg binaries after dependency installation [package.json:19]() |
| **Cross-Platform Builds** | GitHub Actions workflow (`.github/workflows/build.yml`) generates macOS .dmg, Windows .exe, and Linux .AppImage |
| **Universal Binary** | `scripts/lipo-ffmpeg.js` creates universal macOS binaries supporting both Intel and Apple Silicon [package.json:20]() |
| **Version Management** | Current version: v1.1.10, documented in [CHANGELOG.md:6-28]() |

**CI/CD:** The project uses GitHub Actions to automatically build and release installers when a version tag is pushed. See [Build and Distribution System](#6) for detailed workflow information.

**Sources:** [package.json:13-21](), [package.json:79-83](), [CHANGELOG.md:6]()

---

## Next Steps

To understand specific subsystems in depth, proceed to:

- **Architecture Deep Dive:** [Application Architecture](#2) for Electron process details and IPC patterns
- **Pipeline Implementation:** [Video Generation Pipeline](#3) for component-level workflow documentation  
- **Module Documentation:** [Core Infrastructure](#4) for FFmpeg, TTS, and database implementations
- **UI Components:** [User Interface Components](#5) for Vue component hierarchy and interactions
- **Build System:** [Build and Distribution System](#6) for packaging and release automation

**Sources:** All sections

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/main.ts](electron/main.ts)
- [index.html](index.html)
- [package.json](package.json)
- [src/App.vue](src/App.vue)
- [src/assets/base.scss](src/assets/base.scss)
- [src/layout/default.vue](src/layout/default.vue)
- [src/main.ts](src/main.ts)

</details>



This document describes the overall technical architecture of the AI Short Video Factory application, focusing on the Electron framework structure, process separation model, and core technology stack integration. This page provides a high-level architectural overview that establishes the foundation for understanding the application's design patterns and component relationships.

For detailed information about specific architectural components, see [Electron Framework Setup](#2.1), [Inter-Process Communication](#2.2), and [Frontend Architecture](#2.3). For information about the AI processing systems, see [Core Systems](#3).

## Architecture Overview

The AI Short Video Factory is built as an Electron desktop application that deploys web technologies across Windows, macOS, and Linux. The architecture follows Electron's dual-process model with strict isolation between the main process (Node.js environment) and renderer process (browser environment).

### Dual-Process Architecture

```mermaid
graph TB
    subgraph MainProcess["Main Process (Node.js Context)"]
        mainTS["electron/main.ts<br/>createWindow()<br/>buildMenu()"]
        ipcTS["electron/ipc.ts<br/>initIPC()"]
        sqliteInit["electron/sqlite/index.ts<br/>initSqlite()"]
        i18nMain["electron/i18n/index.ts<br/>initI18n()"]
        ffmpegModule["electron/ffmpeg/index.ts"]
        ttsModule["electron/tts/index.ts"]
    end
    
    subgraph SecurityBoundary["Context Bridge"]
        preloadJS["electron/preload.js<br/>contextBridge.exposeInMainWorld()"]
    end
    
    subgraph RendererProcess["Renderer Process (Browser Context)"]
        indexHTML["index.html<br/>#app mount point"]
        mainTS2["src/main.ts<br/>createApp(App)"]
        appVue["src/App.vue<br/><RouterView />"]
        layoutVue["src/layout/default.vue<br/>Window controls + nav"]
        storeIndex["src/store/index.ts<br/>useAppStore()"]
        routerIndex["src/router/index.ts"]
        i18nTS["src/lib/i18n.ts<br/>i18nInitialized()"]
    end
    
    subgraph ExposedAPIs["window.* APIs"]
        windowElectron["window.electron.*<br/>Window controls"]
        windowIpcRenderer["window.ipcRenderer.*<br/>IPC invoke/on"]
        windowSqlite["window.sqlite.*<br/>DB operations"]
        windowI18n["window.i18n.*<br/>Language switching"]
    end
    
    mainTS --> ipcTS
    mainTS --> sqliteInit
    mainTS --> i18nMain
    ipcTS --> ffmpegModule
    ipcTS --> ttsModule
    
    mainTS --> preloadJS
    preloadJS --> windowElectron
    preloadJS --> windowIpcRenderer
    preloadJS --> windowSqlite
    preloadJS --> windowI18n
    
    indexHTML --> mainTS2
    mainTS2 --> appVue
    appVue --> layoutVue
    mainTS2 --> storeIndex
    mainTS2 --> routerIndex
    mainTS2 --> i18nTS
    
    layoutVue --> windowElectron
    layoutVue --> windowI18n
    storeIndex --> windowSqlite
```

**Key Architectural Components:**

| Component | Location | Responsibility |
|-----------|----------|----------------|
| **createWindow()** | electron/main.ts:39-71 | Creates BrowserWindow with frameless UI, initializes webPreferences |
| **initIPC()** | electron/ipc.ts | Registers all IPC handlers for cross-process communication |
| **initSqlite()** | electron/sqlite | Initializes better-sqlite3 database connection |
| **preload.js** | electron/preload.js | Exposes secure APIs from main process to renderer via contextBridge |
| **createApp(App)** | src/main.ts:35-61 | Initializes Vue application with plugins (Vuetify, Router, Pinia, i18n) |
| **useAppStore()** | src/store/index.ts | Pinia store managing global state with SQLite persistence |

Sources: [electron/main.ts:39-71](), [src/main.ts:35-61](), [src/layout/default.vue:1-148](), [package.json:1-84]()

## Technology Stack

The application leverages a modern web development stack within the Electron framework, combining frontend and backend technologies to create a cohesive desktop experience.

| Layer | Technology | Purpose | Key Dependencies |
|-------|------------|---------|------------------|
| **Desktop Framework** | Electron 22.3.27 | Cross-platform desktop app wrapper | `electron`, `electron-builder` |
| **Frontend Framework** | Vue.js 3.5.17 | Reactive user interface | `vue`, `vue-router`, `@vitejs/plugin-vue` |
| **UI Components** | Vuetify 3.9.0 | Material Design component library | `vuetify`, `@mdi/font` |
| **State Management** | Pinia 3.0.3 | Application state store | `pinia`, `pinia-plugin-persistedstate` |
| **Build System** | Vite 7.0.3 | Development server and bundler | `vite`, `vite-plugin-electron` |
| **Database** | SQLite (better-sqlite3) | Local data persistence | `better-sqlite3` |
| **Video Processing** | FFmpeg | Video encoding and manipulation | `ffmpeg-static` |
| **AI Integration** | OpenAI SDK | LLM text generation | `@ai-sdk/openai`, `ai` |
| **Development** | TypeScript 5.6.2 | Type safety and tooling | `typescript`, `vue-tsc` |
| **Package Manager** | pnpm 10.12.4 | Dependency management | Configured in `engines` |

Sources: [package.json:21-59](), [package.json:60-64]()

## Application Initialization Sequence

The application follows a specific initialization order to ensure all subsystems are ready before the window becomes visible to the user.

### Startup Flow

```mermaid
sequenceDiagram
    participant AppReady as app.whenReady()
    participant MainTS as electron/main.ts
    participant SQLite as initSqlite()
    participant I18n as initI18n()
    participant IPC as initIPC()
    participant Window as createWindow()
    participant Browser as BrowserWindow
    participant Preload as preload.js
    participant HTML as index.html
    participant VueMain as src/main.ts
    participant VueApp as Vue Application
    
    AppReady->>MainTS: Application ready event
    MainTS->>SQLite: Initialize database
    SQLite-->>MainTS: Database ready
    MainTS->>I18n: Initialize i18next backend
    I18n-->>MainTS: i18n ready
    MainTS->>IPC: Register IPC handlers
    IPC-->>MainTS: IPC channels registered
    MainTS->>Window: Call createWindow()
    Window->>Browser: new BrowserWindow({...})
    Note over Browser: width: 80% screen<br/>height: 80% screen<br/>frame: false<br/>show: false
    Browser->>Preload: Load preload script
    Preload->>Preload: contextBridge.exposeInMainWorld()
    Note over Preload: Expose: electron, ipcRenderer,<br/>sqlite, i18n APIs
    Browser->>HTML: Load index.html
    HTML->>VueMain: Execute src/main.ts
    VueMain->>VueMain: Initialize plugins
    Note over VueMain: Vuetify, Toast,<br/>Router, Pinia
    VueMain->>I18n: i18nInitialized()
    I18n-->>VueMain: Frontend i18n ready
    VueMain->>VueApp: app.mount('#app')
    VueApp-->>Browser: Mounted
    Browser->>Window: 'ready-to-show' event
    Window->>Browser: win.show()
    Note over Browser: Window visible to user
```

**Initialization Steps:**

1. **app.whenReady()** ([electron/main.ts:182]()) - Electron app lifecycle hook
2. **initSqlite()** ([electron/main.ts:183]()) - Initializes better-sqlite3 connection
3. **initI18n()** ([electron/main.ts:184]()) - Configures i18next with fs-backend
4. **initIPC()** ([electron/main.ts:185]()) - Registers all IPC message handlers
5. **createWindow()** ([electron/main.ts:186]()) - Creates hidden BrowserWindow instance
6. **buildMenu()** ([electron/main.ts:189]()) - Rebuilds native menu on language change
7. **win.show()** ([electron/main.ts:58]()) - Shows window after 'ready-to-show' event

Sources: [electron/main.ts:39-71](), [electron/main.ts:182-198](), [src/main.ts:35-61]()

## Process Isolation and Security

The architecture enforces process isolation through Electron's security model while allowing necessary system access for video processing workflows.

### Security Configuration

| Setting | Value | Location | Purpose |
|---------|-------|----------|---------|
| **frame** | `false` | electron/main.ts:49 | Enables custom window controls in layout |
| **webSecurity** | `false` | electron/main.ts:51 | Allows local file access for video assets |
| **preload** | electron/preload.js | electron/main.ts:52 | Injects secure API bridge |
| **nodeIntegration** | implicit `false` | Default | Prevents direct Node.js access in renderer |
| **contextIsolation** | implicit `true` | Default | Isolates preload context from page context |

**Additional Security Bypasses:**

- `app.commandLine.appendSwitch('disable-features', 'OutOfBlinkCors')` ([electron/main.ts:195]()) - Disables CORS for external API access
- `app.commandLine.appendSwitch('disable-features', 'BlockInsecurePrivateNetworkRequests')` ([electron/main.ts:197]()) - Allows local network requests for development
- `useCookieAllowCrossSite()` ([electron/main.ts:193]()) - Enables cross-site cookie handling for AI APIs

These security modifications are required for the video processing pipeline to access local file systems, communicate with external AI services, and manage media assets across different storage locations.

Sources: [electron/main.ts:49-53](), [electron/main.ts:193-197]()

## Core System Integration

The application architecture supports a complex AI-driven video generation pipeline through modular system design. Each major functional area operates as a semi-independent service within the Electron framework.

### Key Architectural Principles

1. **Process Isolation**: The main process handles system operations, file I/O, and native module interactions, while the renderer process manages the user interface and application state.

2. **Security Model**: Web security is disabled ([electron/main.ts:50]()) and CORS is bypassed ([electron/main.ts:101-103]()) to enable local file access and external API communication required for AI processing workflows.

3. **Native Module Integration**: Critical native dependencies like `better-sqlite3` and `ffmpeg-static` are managed through the workspace configuration ([pnpm-workspace.yaml:1-12]()) to ensure proper compilation across target platforms.

4. **Cross-Platform Compatibility**: The build system targets Node.js 22.17.0+ and pnpm 10.12.4+ ([package.json:61-64]()) to maintain consistent behavior across Windows, macOS, and Linux environments.

5. **Development Optimization**: The application uses Vite for fast development iteration with hot module replacement, while maintaining production build compatibility through `electron-builder`.

The architecture enables seamless integration between web-based UI components and computationally intensive backend operations like video processing and AI inference, while maintaining the responsiveness expected from modern desktop applications.

Sources: [electron/main.ts:49-53](), [electron/main.ts:101-104](), [pnpm-workspace.yaml:1-12](), [package.json:61-64](), [electron/lib/cookie-allow-cross-site.ts:1-18]()

---

# Page: Electron Framework Setup

# Electron Framework Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/main.ts](electron/main.ts)
- [package.json](package.json)
- [src/assets/base.scss](src/assets/base.scss)
- [src/layout/default.vue](src/layout/default.vue)

</details>



## Purpose and Scope

This document details the Electron framework initialization in the main process, covering entry point configuration, window creation, native menu construction, and application lifecycle management. The main process runs in a Node.js environment and has full system access, serving as the foundation for all system-level operations.

For information about the main process's IPC handlers and system operations, see [Main Process Architecture](#2.2). For details about the renderer process Vue.js setup, see [Renderer Process and Vue Application](#2.3).

---

## Entry Point Configuration

The Electron application entry point is defined in [package.json:12]() as `"main": "dist-electron/main.js"`. This compiled JavaScript file is generated from the TypeScript source at [electron/main.ts]().

### Build-Time Environment Resolution

The main process distinguishes between development and production environments through directory path resolution:

| Environment Variable | Development Value | Production Value |
|---------------------|-------------------|------------------|
| `APP_ROOT` | Parent of `__dirname` | Parent of `__dirname` |
| `MAIN_DIST` | `{APP_ROOT}/dist-electron` | `{APP_ROOT}/dist-electron` |
| `RENDERER_DIST` | `{APP_ROOT}/dist` | `{APP_ROOT}/dist` |
| `VITE_PUBLIC` | `{APP_ROOT}/public` | `{RENDERER_DIST}` |

The `VITE_DEV_SERVER_URL` environment variable [electron/main.ts:31]() controls whether the renderer loads from a Vite development server (`http://localhost:5173`) or from compiled HTML files [electron/main.ts:66-70]().

**Sources:** [package.json:12](), [electron/main.ts:17-35]()

---

## Main Process Initialization Sequence

The following diagram illustrates the complete initialization sequence triggered by the `app.whenReady()` event:

### Initialization Flow Diagram

```mermaid
sequenceDiagram
    participant AppEntry as "app.whenReady()"
    participant initSqlite as "initSqlite()"
    participant initI18n as "initI18n()"
    participant initIPC as "initIPC()"
    participant createWindow as "createWindow()"
    participant buildMenu as "buildMenu()"
    participant win as "BrowserWindow"
    participant renderer as "Renderer Process"
    
    AppEntry->>initSqlite: "Initialize database"
    initSqlite-->>AppEntry: "SQLite ready"
    
    AppEntry->>initI18n: "Setup i18next backend"
    initI18n-->>AppEntry: "i18n ready"
    
    AppEntry->>initIPC: "Register IPC handlers"
    initIPC-->>AppEntry: "IPC ready"
    
    AppEntry->>createWindow: "Spawn window"
    createWindow->>win: "new BrowserWindow()"
    win-->>createWindow: "Window instance"
    
    createWindow->>win: "loadURL() or loadFile()"
    win->>renderer: "Load HTML"
    renderer-->>win: "did-finish-load"
    win-->>renderer: "main-process-message"
    
    win->>win: "ready-to-show"
    win->>renderer: "show()"
    
    AppEntry->>AppEntry: "Register i18next.on('languageChanged')"
    AppEntry->>buildMenu: "Initial menu build"
    buildMenu-->>AppEntry: "Menu set"
    
    AppEntry->>AppEntry: "useCookieAllowCrossSite()"
    AppEntry->>AppEntry: "Disable CORS & network restrictions"
```

The initialization sequence is strictly ordered [electron/main.ts:182-198]():

1. **Database Initialization** - `initSqlite()` sets up the SQLite database for persistent storage
2. **i18n Initialization** - `initI18n()` configures internationalization with filesystem backend
3. **IPC Registration** - `initIPC()` registers all inter-process communication handlers
4. **Window Creation** - `createWindow()` spawns the main browser window
5. **Menu Binding** - `buildMenu()` is invoked whenever language changes via the `languageChanged` event listener
6. **Security Configuration** - Cookie cross-site settings and CORS policies are applied

**Sources:** [electron/main.ts:182-198]()

---

## Window Creation and Configuration

### Window Factory Function

The `createWindow()` function [electron/main.ts:39-71]() constructs the main application window with the following specifications:

```mermaid
graph TB
    createWindow["createWindow()"]
    screenAPI["screen.getPrimaryDisplay()"]
    browserWindow["new BrowserWindow()"]
    windowConfig["Window Configuration"]
    preload["preload.js"]
    loadContent["Load Content"]
    
    createWindow-->screenAPI
    screenAPI-->|"Calculate 80% of workAreaSize"|browserWindow
    
    browserWindow-->windowConfig
    windowConfig-->|"width: Math.ceil(width * 0.8)"|browserWindow
    windowConfig-->|"height: Math.ceil(height * 0.8)"|browserWindow
    windowConfig-->|"minWidth: 800px"|browserWindow
    windowConfig-->|"minHeight: 650px"|browserWindow
    windowConfig-->|"frame: false"|browserWindow
    windowConfig-->|"show: false"|browserWindow
    windowConfig-->|"backgroundColor: #F3F3F3"|browserWindow
    
    browserWindow-->preload
    preload-->|"webPreferences.preload"|browserWindow
    preload-->|"webSecurity: false"|browserWindow
    
    browserWindow-->loadContent
    loadContent-->|"VITE_DEV_SERVER_URL exists?"|devServer["win.loadURL(VITE_DEV_SERVER_URL)"]
    loadContent-->|"Production mode"|prodFile["win.loadFile('dist/index.html')"]
    
    browserWindow-->readyToShow["win.once('ready-to-show')"]
    readyToShow-->|"Optimize entry experience"|showWindow["win.show()"]
```

### Window Configuration Object

The `BrowserWindow` constructor [electron/main.ts:41-54]() receives the following configuration:

| Property | Value | Purpose |
|----------|-------|---------|
| `icon` | `{VITE_PUBLIC}/icon.png` | Application icon for taskbar/dock |
| `width` | `80%` of primary display width | Initial window width |
| `height` | `80%` of primary display height | Initial window height |
| `minWidth` | `800` pixels | Minimum resizable width |
| `minHeight` | `650` pixels | Minimum resizable height |
| `backgroundColor` | `#F3F3F3` | Background before content loads |
| `show` | `false` | Hidden until `ready-to-show` event |
| `frame` | `false` | Frameless window (custom title bar) |
| `webPreferences.preload` | Path to `preload.js` | Bridge script for IPC |
| `webPreferences.webSecurity` | `false` | Allows cross-origin requests |

The window remains hidden during initialization [electron/main.ts:48]() and only becomes visible when the `ready-to-show` event fires [electron/main.ts:57-59](). This prevents users from seeing a white flash or incomplete rendering.

**Sources:** [electron/main.ts:39-71]()

---

## Application Menu Construction

### Menu Template Structure

The `buildMenu()` function [electron/main.ts:73-159]() constructs a native application menu using i18next for localization. The menu structure adapts based on the operating system platform:

```mermaid
graph TB
    buildMenu["buildMenu()"]
    template["MenuItemConstructorOptions[]"]
    i18next["i18next.t()"]
    
    buildMenu-->template
    template-->platformCheck{"process.platform === 'darwin'"}
    
    platformCheck-->|"macOS"|macAppMenu["App Menu"]
    platformCheck-->|"Other"|skipAppMenu["Skip App Menu"]
    
    template-->languageMenu["Language Menu"]
    template-->editMenu["Edit Menu"]
    template-->viewMenu["View Menu"]
    template-->windowMenu["Window Menu"]
    template-->helpMenu["Help Menu"]
    
    macAppMenu-->|"i18next.t('app.name')"|appName["App Name"]
    macAppMenu-->about["About"]
    macAppMenu-->services["Services"]
    macAppMenu-->hide["Hide/Unhide"]
    macAppMenu-->quit["Quit"]
    
    languageMenu-->i18nLanguages["i18nLanguages.map()"]
    i18nLanguages-->radioItems["Radio Items"]
    radioItems-->|"checked: i18next.language === lng.code"|checkedLang["Current Language"]
    radioItems-->|"click: changeAppLanguage()"|changeLang["Switch Language"]
    
    editMenu-->undo["Undo/Redo"]
    editMenu-->cutCopyPaste["Cut/Copy/Paste"]
    editMenu-->selectAll["Select All"]
    
    viewMenu-->devTools["Toggle DevTools (hidden)"]
    viewMenu-->zoom["Zoom Controls"]
    viewMenu-->fullscreen["Toggle Fullscreen"]
    
    windowMenu-->minimize["Minimize"]
    windowMenu-->close["Close"]
    
    helpMenu-->learnMore["Learn More"]
    helpMenu-->|"shell.openExternal()"|github["GitHub Repository"]
    
    template-->menuBuild["Menu.buildFromTemplate()"]
    menuBuild-->setMenu["Menu.setApplicationMenu()"]
```

### Dynamic Language Menu Generation

The language submenu [electron/main.ts:101-110]() is dynamically generated from the `i18nLanguages` array imported from `electron/i18n/common-options`:

```
Language Menu
├── 简体中文 (radio, checked if current)
├── English (radio, checked if current)
└── [More languages as configured]
```

Each language menu item:
- Has `type: 'radio'` to indicate mutual exclusivity
- Shows `checked: true` if `i18next.language === lng.code`
- Invokes `changeAppLanguage(lng.code)` on click

### Menu Synchronization

The menu rebuilds automatically when the language changes through an event listener [electron/main.ts:188-190]():

```typescript
i18next.on('languageChanged', () => {
  buildMenu()
})
```

This ensures menu labels update immediately when users change the language from either:
1. The native application menu (main process)
2. The in-app language selector (renderer process via IPC)

**Sources:** [electron/main.ts:73-159](), [electron/main.ts:188-190]()

---

## Application Lifecycle Management

### Lifecycle Event Handlers

The Electron app instance registers three critical lifecycle handlers:

#### 1. Window Close Behavior

```mermaid
stateDiagram-v2
    [*] --> AllWindowsClosed: "window-all-closed event"
    AllWindowsClosed --> CheckPlatform: "Event handler"
    CheckPlatform --> QuitApp: "process.platform !== 'darwin'"
    CheckPlatform --> KeepRunning: "process.platform === 'darwin'"
    QuitApp --> [*]: "app.quit()"
    KeepRunning --> [*]: "App stays in dock"
```

The `window-all-closed` handler [electron/main.ts:164-169]() implements platform-specific behavior:
- **macOS**: Application remains running in the dock even when all windows close
- **Windows/Linux**: Application terminates when all windows close

#### 2. Dock Icon Activation (macOS)

The `activate` handler [electron/main.ts:171-177]() recreates the window when users click the dock icon on macOS after all windows have been closed:

```typescript
if (BrowserWindow.getAllWindows().length === 0) {
  createWindow()
}
```

#### 3. Application Ready Sequence

The `app.whenReady()` handler [electron/main.ts:182-198]() executes the initialization sequence documented earlier, plus additional security configurations:

| Configuration | Command Line Switch | Purpose |
|--------------|---------------------|---------|
| Allow cross-site cookies | N/A (custom function) | Enables cookie sharing across origins |
| Disable CORS | `disable-features: OutOfBlinkCors` | Permits cross-origin API requests |
| Allow local network | `disable-features: BlockInsecurePrivateNetworkRequests` | Enables LAN access for local LLM APIs |

These security relaxations [electron/main.ts:193-197]() are necessary because the application makes requests to:
- OpenAI-compatible API endpoints (potentially localhost)
- Edge TTS external service
- Local video/audio file system paths

**Sources:** [electron/main.ts:164-198]()

---

## Frameless Window Implementation

### Custom Title Bar Architecture

The application uses a frameless window (`frame: false` in [electron/main.ts:49]()) with a custom title bar implemented in the renderer process. This design provides cross-platform consistency and integrates seamlessly with the Vue.js UI.

```mermaid
graph LR
    subgraph "Main Process"
        BrowserWindow["BrowserWindow<br/>{frame: false}"]
        IPCHandlers["IPC Handlers"]
    end
    
    subgraph "Renderer Process (default.vue)"
        TitleBar["Title Bar Container"]
        Logo["App Logo + Name"]
        Controls["Window Controls"]
        
        TitleBar-->Logo
        TitleBar-->Controls
        
        Controls-->Translate["Language Selector<br/>(window-no-drag)"]
        Controls-->MinBtn["Minimize Button"]
        Controls-->MaxBtn["Maximize/Restore Button"]
        Controls-->CloseBtn["Close Button"]
    end
    
    BrowserWindow-.->|"Renders"|TitleBar
    
    MinBtn-->|"window.electron.winMin()"|IPCHandlers
    MaxBtn-->|"window.electron.winMax()"|IPCHandlers
    CloseBtn-->|"window.electron.winClose()"|IPCHandlers
    Translate-->|"window.i18n.changeLanguage()"|IPCHandlers
    
    IPCHandlers-->|"win.minimize()"|BrowserWindow
    IPCHandlers-->|"win.maximize()/unmaximize()"|BrowserWindow
    IPCHandlers-->|"win.close()"|BrowserWindow
```

### Title Bar Components

The layout component [src/layout/default.vue:2-46]() defines the frameless window structure:

**Left Side - App Branding** [src/layout/default.vue:3-6]()
- Icon: `/icon.png` (20×20 pixels)
- App name: Translated via `t('app.name')`
- Draggable region: `-webkit-app-region: drag` [src/layout/default.vue:107]()

**Right Side - Window Controls** [src/layout/default.vue:7-43]()
- **Language Selector** [src/layout/default.vue:9-32](): Non-draggable region with dropdown menu
- **Minimize Button** [src/layout/default.vue:34-36](): Icon `mdi-window-minimize`
- **Maximize/Restore Button** [src/layout/default.vue:37-40](): Dynamic icon based on `windowIsMaxed` state
- **Close Button** [src/layout/default.vue:41-43](): Icon `mdi-window-close` with red hover state

### Window State Synchronization

The maximize/restore button dynamically updates its icon by listening to window resize events [src/layout/default.vue:71-73]():

```typescript
window.addEventListener('resize', async () => {
  windowIsMaxed.value = await window.electron.isWinMaxed()
})
```

This queries the main process via IPC to determine if the window is currently maximized, ensuring the UI accurately reflects the window state.

### Styling Specifications

The title bar maintains a consistent height of `40px` defined as a CSS custom property [src/layout/default.vue:93](). Control buttons are `42px` wide [src/layout/default.vue:131]() with hover states:
- Default hover: Gray background (`bg-gray-200`)
- Close button hover: Red background with white text (`text-white bg-red-600`)

**Sources:** [electron/main.ts:49](), [src/layout/default.vue:1-147](), [src/assets/base.scss:1-39]()

---

## Module Import and Path Resolution

The main process uses ES modules with explicit file path resolution via `fileURLToPath` [electron/main.ts:17]():

```typescript
const __dirname = path.dirname(fileURLToPath(import.meta.url))
```

This provides compatibility with ES module scope, which does not have a built-in `__dirname` variable unlike CommonJS.

### Initialization Module Dependencies

The main process imports and invokes four initialization functions in sequence:

| Function | Import Source | Purpose |
|----------|--------------|---------|
| `initSqlite()` | `./sqlite` | Initialize better-sqlite3 database connection |
| `initI18n()` | `./i18n` | Configure i18next with fs-backend for main process |
| `initIPC()` | `./ipc` | Register all IPC channel handlers |
| `useCookieAllowCrossSite()` | `./lib/cookie-allow-cross-site` | Configure session cookie policies |

The `changeAppLanguage()` function imported from `./i18n` [electron/main.ts:9]() is invoked by menu items to synchronize language changes across both processes.

**Sources:** [electron/main.ts:1-11](), [electron/main.ts:182-198]()

---

# Page: Main Process Architecture

# Main Process Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/ipc.ts](electron/ipc.ts)
- [electron/main.ts](electron/main.ts)
- [src/assets/base.scss](src/assets/base.scss)
- [src/layout/default.vue](src/layout/default.vue)

</details>



## Purpose and Scope

This document describes the architecture of the Electron main process, which serves as the Node.js backend for the Short Video Factory application. The main process is responsible for system-level operations, including file system access, database management, native menu construction, and coordination of external services (FFmpeg, Edge TTS). 

For information about the renderer process (Vue.js frontend), see [Renderer Process and Vue Application](#2.3). For details on the communication protocol between processes, see [Inter-Process Communication](#2.4). For specific module implementations like FFmpeg and TTS, see [Core Infrastructure](#4).

The main process follows a strict security model: all system operations are isolated in the main process and exposed to the renderer through IPC channels registered in [`electron/ipc.ts`](electron/ipc.ts:1-122)(). This ensures the renderer process cannot directly access system resources.

**Sources:** [electron/main.ts:1-199](), [electron/ipc.ts:1-122]()

---

## Application Lifecycle and Initialization

### Initialization Sequence

The main process initialization follows a specific order to ensure all subsystems are ready before the window is created:

**Diagram: Main Process Initialization Flow**

```mermaid
graph TD
    AppReady["app.whenReady()"]
    InitSQLite["initSqlite()<br/>Initialize Database"]
    InitI18n["initI18n()<br/>Load Translations"]
    InitIPC["initIPC()<br/>Register Handlers"]
    CreateWindow["createWindow()<br/>Spawn BrowserWindow"]
    BuildMenu["buildMenu()<br/>Construct Native Menu"]
    ConfigSecurity["Configure Security<br/>CORS, Cookies"]
    ShowWindow["Window Ready to Show"]
    
    AppReady --> InitSQLite
    InitSQLite --> InitI18n
    InitI18n --> InitIPC
    InitIPC --> CreateWindow
    CreateWindow --> BuildMenu
    BuildMenu --> ConfigSecurity
    ConfigSecurity --> ShowWindow
    
    I18nListener["i18next.on('languageChanged')"]
    I18nListener -.->|"Triggers"| BuildMenu
```

The initialization sequence in [`electron/main.ts:182-198`](electron/main.ts:182-198)() executes in this exact order:

1. **SQLite Database**: `initSqlite()` creates or opens the local database for configuration persistence
2. **i18n System**: `initI18n()` loads translation files and sets the default language
3. **IPC Handlers**: `initIPC()` registers all IPC channels for renderer communication
4. **Window Creation**: `createWindow()` spawns the BrowserWindow with security settings
5. **Menu Building**: Native application menu is built with localized strings
6. **Security Configuration**: CORS is disabled, cookie policies are configured

**Sources:** [electron/main.ts:182-198]()

### Window Configuration

The `createWindow()` function at [electron/main.ts:39-71](electron/main.ts:39-71)() creates a frameless BrowserWindow with specific settings:

| Property | Value | Purpose |
|----------|-------|---------|
| `frame` | `false` | Custom title bar with window controls |
| `show` | `false` | Hidden until `ready-to-show` event (prevents flashing) |
| `webSecurity` | `false` | Allows loading local video files |
| `preload` | `preload.js` | Context bridge for secure IPC |
| `width/height` | 80% of screen | Responsive to display size |
| `minWidth/minHeight` | 800×650 | Minimum usable dimensions |

The window remains hidden until the `ready-to-show` event fires [electron/main.ts:57-59](electron/main.ts:57-59)(), optimizing the perceived startup time.

**Sources:** [electron/main.ts:39-71]()

### Platform-Specific Lifecycle

**Diagram: Platform Lifecycle Handlers**

```mermaid
graph LR
    subgraph "macOS Behavior"
        WindowClosed["All Windows Closed"]
        AppActive["App Remains Active"]
        DockClick["Dock Icon Clicked"]
        WindowRecreate["Recreate Window"]
        
        WindowClosed --> AppActive
        DockClick --> WindowRecreate
    end
    
    subgraph "Windows/Linux Behavior"
        WindowClosedOther["All Windows Closed"]
        AppQuit["app.quit()"]
        ProcessExit["Process Terminates"]
        
        WindowClosedOther --> AppQuit
        AppQuit --> ProcessExit
    end
```

The event handlers at [electron/main.ts:164-177](electron/main.ts:164-177)() implement platform conventions:

- **macOS**: Application stays in dock after window close; `activate` event recreates window
- **Windows/Linux**: Application quits when all windows close

**Sources:** [electron/main.ts:164-177]()

---

## IPC Handler Registry

### Handler Registration System

The `initIPC()` function in [electron/ipc.ts:23-121](electron/ipc.ts:23-121)() registers all IPC channels using two patterns:

1. **`ipcMain.handle()`**: For request-response operations (renderer awaits result)
2. **`ipcMain.on()`**: For fire-and-forget commands (no return value expected)

**Diagram: IPC Channel Registry**

```mermaid
graph TB
    subgraph "Database Operations<br/>(ipcMain.handle)"
        SQLiteQuery["sqlite-query<br/>sqQuery()"]
        SQLiteInsert["sqlite-insert<br/>sqInsert()"]
        SQLiteUpdate["sqlite-update<br/>sqUpdate()"]
        SQLiteDelete["sqlite-delete<br/>sqDelete()"]
        SQLiteBulk["sqlite-bulk-insert-or-update<br/>sqBulkInsertOrUpdate()"]
    end
    
    subgraph "Window Control<br/>(ipcMain.on/handle)"
        IsMaxed["is-win-maxed<br/>BrowserWindow.isMaximized()"]
        WinMin["win-min<br/>BrowserWindow.minimize()"]
        WinMax["win-max<br/>BrowserWindow.maximize/restore()"]
        WinClose["win-close<br/>BrowserWindow.close()"]
    end
    
    subgraph "File System<br/>(ipcMain.handle)"
        SelectFolder["select-folder<br/>dialog.showOpenDialog()"]
        ListFiles["list-files-from-folder<br/>fs.promises.readdir()"]
        OpenExternal["open-external<br/>shell.openExternal()"]
    end
    
    subgraph "TTS Operations<br/>(ipcMain.handle)"
        GetVoices["edge-tts-get-voice-list<br/>edgeTtsGetVoiceList()"]
        SynthBase64["edge-tts-synthesize-to-base64<br/>edgeTtsSynthesizeToBase64()"]
        SynthFile["edge-tts-synthesize-to-file<br/>edgeTtsSynthesizeToFile()"]
    end
    
    subgraph "Video Rendering<br/>(ipcMain.handle + events)"
        RenderVideo["render-video<br/>renderVideo()"]
        RenderProgress["render-video-progress<br/>Progress Updates"]
        CancelRender["cancel-render-video<br/>AbortController.abort()"]
        
        RenderVideo -.->|"Emits"| RenderProgress
        CancelRender -.->|"Triggers"| RenderVideo
    end
```

**Sources:** [electron/ipc.ts:23-121]()

### Handler Categories

#### Database Handlers

Lines [electron/ipc.ts:24-33](electron/ipc.ts:24-33)() register five SQLite operations:

```
sqlite-query → sqQuery(params)
sqlite-insert → sqInsert(params)
sqlite-update → sqUpdate(params)
sqlite-delete → sqDelete(params)
sqlite-bulk-insert-or-update → sqBulkInsertOrUpdate(params)
```

These handlers delegate to the SQLite module, which manages connection pooling and query execution.

**Sources:** [electron/ipc.ts:24-33]()

#### Window Control Handlers

Lines [electron/ipc.ts:35-58](electron/ipc.ts:35-58)() implement custom window controls for the frameless window:

- `is-win-maxed`: Returns current maximization state (used by UI to show correct icon)
- `win-min`: Minimizes window via `BrowserWindow.minimize()`
- `win-max`: Toggles between maximized and restored states
- `win-close`: Closes the window, triggering platform-specific quit behavior

The handlers use `BrowserWindow.fromWebContents(event.sender)` to identify which window sent the request.

**Sources:** [electron/ipc.ts:35-58]()

#### File System Handlers

Lines [electron/ipc.ts:61-92](electron/ipc.ts:61-92)() provide secure file system access:

**`select-folder`** [electron/ipc.ts:66-81](electron/ipc.ts:66-81)():
- Opens native directory picker dialog
- Default path: `app.getPath('downloads')`
- Returns absolute path or `null` if cancelled
- Used by video/BGM asset folder selection

**`list-files-from-folder`** [electron/ipc.ts:84-92](electron/ipc.ts:84-92)():
- Reads directory contents via `fs.promises.readdir()`
- Filters for files only (excludes directories)
- Returns array of `{name, path}` objects with normalized paths
- Used by VideoManage component to scan asset folders

**`open-external`** [electron/ipc.ts:61-63](electron/ipc.ts:61-63)():
- Opens URLs in system default browser
- Delegates to `shell.openExternal()`

**Sources:** [electron/ipc.ts:61-92]()

#### TTS Service Handlers

Lines [electron/ipc.ts:94-103](electron/ipc.ts:94-103)() expose Edge TTS functionality:

```
edge-tts-get-voice-list → Returns available voices
edge-tts-synthesize-to-base64 → Returns audio as Base64 string (for preview)
edge-tts-synthesize-to-file → Saves audio + SRT to disk (for rendering)
```

These delegate to the TTS module at `electron/tts/index.ts`. See [Edge TTS Integration](#4.2) for implementation details.

**Sources:** [electron/ipc.ts:94-103]()

#### Video Rendering Handler

The `render-video` handler at [electron/ipc.ts:106-120](electron/ipc.ts:106-120)() implements a sophisticated pattern for long-running operations:

**Diagram: Render Video Handler Pattern**

```mermaid
sequenceDiagram
    participant Renderer
    participant IPC as "IPC Handler"
    participant FFmpeg as "FFmpeg Module"
    participant AbortCtrl as "AbortController"
    
    Renderer->>IPC: invoke('render-video', params)
    IPC->>AbortCtrl: new AbortController()
    IPC->>IPC: Listen for 'cancel-render-video'
    IPC->>FFmpeg: renderVideo({params, onProgress, abortSignal})
    
    loop During Rendering
        FFmpeg->>IPC: onProgress(percentage)
        IPC->>Renderer: send('render-video-progress', percentage)
    end
    
    alt User Cancels
        Renderer->>IPC: send('cancel-render-video')
        IPC->>AbortCtrl: controller.abort()
        AbortCtrl->>FFmpeg: Signal propagates
        FFmpeg->>FFmpeg: Terminate ffmpeg process
        FFmpeg-->>IPC: Reject with AbortError
        IPC-->>Renderer: Rejection propagates
    else Completes Successfully
        FFmpeg-->>IPC: Resolve with output path
        IPC-->>Renderer: Return result
    end
```

Key features:
- **Progress callbacks**: `onProgress` function sends updates via `event.sender.send()` [electron/ipc.ts:108-110](electron/ipc.ts:108-110)()
- **Cancellation support**: `AbortController` enables graceful termination [electron/ipc.ts:112-117](electron/ipc.ts:112-117)()
- **Cleanup**: `ipcMain.once()` ensures cancel listener is removed after use

**Sources:** [electron/ipc.ts:106-120]()

---

## Native Menu System

### Menu Construction

The `buildMenu()` function at [electron/main.ts:73-159](electron/main.ts:73-159)() constructs a platform-aware native menu using i18next translations:

**Diagram: Menu Structure**

```mermaid
graph TB
    subgraph "macOS Only"
        AppMenu["App Menu<br/>app.name"]
        AppAbout["About<br/>Opens GitHub"]
        AppServices["Services"]
        AppHide["Hide/Unhide"]
        AppQuit["Quit"]
        
        AppMenu --> AppAbout
        AppMenu --> AppServices
        AppMenu --> AppHide
        AppMenu --> AppQuit
    end
    
    subgraph "Cross-Platform Menus"
        LangMenu["Language Menu<br/>menu.language"]
        LangOptions["Radio Items<br/>per i18nLanguages"]
        
        EditMenu["Edit Menu<br/>menu.edit.root"]
        EditUndo["Undo/Redo"]
        EditCopy["Cut/Copy/Paste"]
        
        ViewMenu["View Menu<br/>menu.view.root"]
        ViewZoom["Zoom Controls"]
        ViewFullscreen["Fullscreen"]
        
        WindowMenu["Window Menu<br/>menu.window.root"]
        WindowMinimize["Minimize"]
        WindowClose["Close"]
        
        HelpMenu["Help Menu<br/>menu.help.root"]
        HelpLearn["Learn More<br/>Opens GitHub"]
        
        LangMenu --> LangOptions
        EditMenu --> EditUndo
        EditMenu --> EditCopy
        ViewMenu --> ViewZoom
        ViewMenu --> ViewFullscreen
        WindowMenu --> WindowMinimize
        WindowMenu --> WindowClose
        HelpMenu --> HelpLearn
    end
```

**Sources:** [electron/main.ts:73-159]()

### Dynamic Language Menu

The Language menu at [electron/main.ts:100-110](electron/main.ts:100-110)() is dynamically generated from `i18nLanguages`:

```typescript
submenu: i18nLanguages.map((lng) => ({
  label: lng.name,
  type: 'radio',
  checked: i18next.language === lng.code,
  click: () => changeAppLanguage(lng.code)
}))
```

Each language option:
- Displays as a radio button
- Shows checkmark for current language
- Calls `changeAppLanguage()` on selection, which triggers menu rebuild

The menu is rebuilt whenever language changes [electron/main.ts:188-190](electron/main.ts:188-190)():

```typescript
i18next.on('languageChanged', () => {
  buildMenu()
})
```

This ensures all menu labels update immediately when language changes.

**Sources:** [electron/main.ts:100-110](), [electron/main.ts:188-190]()

### Platform-Specific Menu Items

The macOS app menu is conditionally included using array spread [electron/main.ts:76-99](electron/main.ts:76-99)():

```typescript
...(process.platform === 'darwin' ? [{ /* macOS menu structure */ }] : [])
```

This follows macOS convention where the first menu is the application name menu. On Windows/Linux, this menu is omitted.

**Sources:** [electron/main.ts:76-99]()

---

## Environment and Path Management

### Directory Structure

The main process establishes the application root and distribution paths:

**Diagram: Path Resolution**

```mermaid
graph TB
    __dirname["__dirname<br/>Resolved via fileURLToPath"]
    APP_ROOT["process.env.APP_ROOT<br/>Parent of dist-electron"]
    
    MAIN_DIST["MAIN_DIST<br/>dist-electron/"]
    RENDERER_DIST["RENDERER_DIST<br/>dist/"]
    VITE_PUBLIC["process.env.VITE_PUBLIC"]
    
    DevMode{"isDev?"}
    PublicFolder["public/<br/>(development)"]
    DistFolder["dist/<br/>(production)"]
    
    __dirname --> APP_ROOT
    APP_ROOT --> MAIN_DIST
    APP_ROOT --> RENDERER_DIST
    APP_ROOT --> DevMode
    
    DevMode -->|"Yes"| PublicFolder
    DevMode -->|"No"| DistFolder
    
    PublicFolder --> VITE_PUBLIC
    DistFolder --> VITE_PUBLIC
```

From [electron/ipc.ts:10-21](electron/ipc.ts:10-21)() and [electron/main.ts:17-35](electron/main.ts:17-35)():

| Constant | Value | Usage |
|----------|-------|-------|
| `APP_ROOT` | `path.join(__dirname, '..')` | Root directory of application |
| `MAIN_DIST` | `path.join(APP_ROOT, 'dist-electron')` | Compiled main process code |
| `RENDERER_DIST` | `path.join(APP_ROOT, 'dist')` | Built renderer HTML/assets |
| `VITE_PUBLIC` | `public/` (dev) or `RENDERER_DIST` (prod) | Static assets location |
| `VITE_DEV_SERVER_URL` | Set by Vite in development | Dev server URL |

These paths are exported from both `electron/main.ts` and `electron/ipc.ts`, making them available throughout the main process.

**Sources:** [electron/ipc.ts:10-21](), [electron/main.ts:17-35]()

### Development vs Production Loading

Window content loading differs by environment [electron/main.ts:66-70](electron/main.ts:66-70)():

```typescript
if (VITE_DEV_SERVER_URL) {
  win.loadURL(VITE_DEV_SERVER_URL)  // Development: http://localhost:5173
} else {
  win.loadFile(path.join(RENDERER_DIST, 'index.html'))  // Production: file://
}
```

In development, the window connects to the Vite dev server for hot module replacement. In production, it loads the static HTML file.

**Sources:** [electron/main.ts:66-70]()

---

## Security Configuration

### CORS and Network Policies

The main process disables several browser security features to enable video generation workflows [electron/main.ts:192-197](electron/main.ts:192-197)():

| Configuration | Command Line Switch | Purpose |
|---------------|-------------------|---------|
| Cookie Cross-Site | `useCookieAllowCrossSite()` | Allows cookies in embedded video players |
| CORS | `--disable-features=OutOfBlinkCors` | Permits LLM API calls to any domain |
| Local Network | `--disable-features=BlockInsecurePrivateNetworkRequests` | Allows connections to local LLM servers |

These settings are necessary because:
- Video assets are loaded via `file://` protocol
- LLM APIs may be hosted locally (e.g., Ollama)
- Edge TTS service requires unrestricted network access

**Sources:** [electron/main.ts:192-197]()

### WebPreferences Security Model

The BrowserWindow configuration at [electron/main.ts:50-53](electron/main.ts:50-53)() balances security and functionality:

```typescript
webPreferences: {
  webSecurity: false,  // Allows loading local video files
  preload: path.join(__dirname, 'preload.js'),  // Context bridge
}
```

- `webSecurity: false`: Required to load video assets from arbitrary file paths without CORS errors
- `preload`: Establishes secure IPC bridge via context isolation (see [Inter-Process Communication](#2.4))

**Sources:** [electron/main.ts:50-53]()

---

## Module Organization

### Main Process Module Structure

The main process is organized into functional modules:

**Diagram: Main Process Module Dependencies**

```mermaid
graph TB
    MainTS["electron/main.ts<br/>Application Entry"]
    IPCTS["electron/ipc.ts<br/>Handler Registry"]
    
    SQLite["electron/sqlite/index.ts<br/>Database Operations"]
    FFmpeg["electron/ffmpeg/index.ts<br/>Video Rendering"]
    TTS["electron/tts/index.ts<br/>Speech Synthesis"]
    I18n["electron/i18n/index.ts<br/>Translations"]
    
    LibIsDev["electron/lib/is-dev.ts<br/>Environment Detection"]
    LibCookie["electron/lib/cookie-allow-cross-site.ts<br/>Cookie Policy"]
    
    MainTS --> IPCTS
    MainTS --> SQLite
    MainTS --> I18n
    MainTS --> LibIsDev
    MainTS --> LibCookie
    
    IPCTS --> SQLite
    IPCTS --> FFmpeg
    IPCTS --> TTS
    
    I18n --> MainTS
```

**Module Responsibilities:**

| Module | Exports | Responsibility |
|--------|---------|----------------|
| `electron/main.ts` | `createWindow()`, `buildMenu()` | App lifecycle, window creation, menu construction |
| `electron/ipc.ts` | `initIPC()` | Central IPC handler registration |
| `electron/sqlite/` | `sqQuery()`, `sqInsert()`, etc. | Database CRUD operations |
| `electron/ffmpeg/` | `renderVideo()` | Video composition and encoding |
| `electron/tts/` | `edgeTtsGetVoiceList()`, etc. | Speech synthesis integration |
| `electron/i18n/` | `initI18n()`, `changeAppLanguage()` | Translation management |

**Sources:** [electron/main.ts:1-199](), [electron/ipc.ts:1-122]()

### Import Pattern

All modules follow ES module syntax with Node.js imports:

```typescript
import { app, BrowserWindow } from 'electron'
import fs from 'node:fs'
import path from 'node:path'
```

The `node:` prefix explicitly identifies Node.js built-in modules, distinguishing them from npm packages.

**Sources:** [electron/ipc.ts:1-8](), [electron/main.ts:1-11]()

---

## Error Handling and Debugging

### Window Event Logging

The main process logs key window lifecycle events [electron/main.ts:62-64](electron/main.ts:62-64)():

```typescript
win.webContents.on('did-finish-load', () => {
  win?.webContents.send('main-process-message', new Date().toLocaleString())
})
```

This sends a timestamp to the renderer when the page finishes loading, useful for debugging startup issues.

**Sources:** [electron/main.ts:62-64]()

### IPC Error Propagation

IPC handlers propagate errors to the renderer automatically. If a handler throws an exception, Electron:
1. Catches the error in the main process
2. Serializes it to JSON
3. Rejects the corresponding `ipcRenderer.invoke()` promise in the renderer

This allows centralized error handling in Vue components.

**Sources:** [electron/ipc.ts:23-121]()

### Null Safety Patterns

Window operations use optional chaining and null checks [electron/ipc.ts:36-58](electron/ipc.ts:36-58)():

```typescript
const win = BrowserWindow.fromWebContents(event.sender)
if (!win) {
  throw new Error('无法获取窗口')
}
win?.minimize()  // Optional chaining for additional safety
```

This prevents crashes if a window is destroyed mid-operation.

**Sources:** [electron/ipc.ts:36-58]()

---

# Page: Renderer Process and Vue Application

# Renderer Process and Vue Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/main.ts](electron/main.ts)
- [index.html](index.html)
- [src/App.vue](src/App.vue)
- [src/assets/base.scss](src/assets/base.scss)
- [src/layout/default.vue](src/layout/default.vue)
- [src/main.ts](src/main.ts)

</details>



## Purpose and Scope

This document describes the Vue.js application that runs in Electron's renderer process. It covers the application bootstrap sequence in [src/main.ts](), plugin initialization (Vuetify, Vue Router, Pinia, vue-toastification, i18next-vue), and the root component hierarchy. 

For information about the main process that spawns this renderer, see [2.2](#2.2). For details on how the renderer communicates with the main process, see [2.4](#2.4). For the Pinia store architecture, see [2.5](#2.5). For individual UI components, see [5](#5).

---

## Application Bootstrap Sequence

The renderer process initializes through a sequential plugin registration process managed by [src/main.ts](). The bootstrap follows this order:

```mermaid
sequenceDiagram
    participant HTML as index.html
    participant MainTS as src/main.ts
    participant I18n as lib/i18n.ts
    participant Vue as Vue App Instance
    participant Plugins as Vue Plugins
    participant DOM as #app Element
    
    HTML->>MainTS: Load module script
    MainTS->>MainTS: Import CSS/SCSS
    MainTS->>MainTS: createVuetify()
    MainTS->>MainTS: createApp(App)
    MainTS->>Vue: Vue instance created
    MainTS->>Plugins: app.use(vuetify)
    MainTS->>Plugins: app.use(Toast)
    MainTS->>Plugins: app.use(router)
    MainTS->>Plugins: app.use(store)
    
    MainTS->>I18n: i18nInitialized()
    I18n-->>MainTS: Promise resolves
    MainTS->>Plugins: app.use(I18NextVue)
    MainTS->>DOM: app.mount('#app')
    
    DOM->>Vue: $nextTick()
    Vue->>Vue: Register IPC listeners
    Note over Vue: main-process-message
    Note over Vue: i18n-changeLanguage
```

**Sources:** [src/main.ts:1-62](), [index.html:10-12]()

---

## Plugin Architecture

The application integrates five key Vue plugins during initialization, each serving a distinct purpose:

| Plugin | Purpose | Configuration Location | Initialization Line |
|--------|---------|----------------------|---------------------|
| **Vuetify** | Material Design UI framework | [src/main.ts:23-33]() | [src/main.ts:37]() |
| **vue-toastification** | Toast notification system | [src/main.ts:38-42]() | [src/main.ts:38]() |
| **Vue Router** | Client-side routing | [src/router/index.ts]() | [src/main.ts:43]() |
| **Pinia** | State management store | [src/store/index.ts]() | [src/main.ts:44]() |
| **I18NextVue** | Internationalization | [src/lib/i18n.ts]() | [src/main.ts:48]() |

### Vuetify Configuration

The Vuetify instance is created with the following setup at [src/main.ts:23-33]():

```mermaid
graph TB
    CreateVuetify["createVuetify()"]
    Components["vuetify/components<br/>(All UI components)"]
    Directives["vuetify/directives<br/>(All directives)"]
    Icons["Icon Configuration"]
    MDI["@mdi/font<br/>Material Design Icons"]
    
    CreateVuetify --> Components
    CreateVuetify --> Directives
    CreateVuetify --> Icons
    Icons --> MDI
    
    style CreateVuetify fill:#fff
    style MDI fill:#fff
```

The configuration imports all Vuetify components and directives, using the Material Design Icons (mdi) set as the default iconography system. The CSS is loaded via [src/main.ts:1]() (`vuetify/styles/main.sass`) and [src/main.ts:2]() (`@mdi/font/css/materialdesignicons.css`).

**Sources:** [src/main.ts:1-6](), [src/main.ts:23-33](), [src/main.ts:37]()

### Vue Toastification

Toast notifications are configured with specific positioning and behavior at [src/main.ts:38-42]():

- **Position:** `bottom-left` - Notifications appear in the bottom-left corner
- **pauseOnFocusLoss:** `false` - Timers continue when window loses focus
- **closeOnClick:** `false` - Clicking toast doesn't dismiss it

This configuration ensures notifications remain visible and don't interfere with video rendering workflows.

**Sources:** [src/main.ts:8-9](), [src/main.ts:38-42]()

### Router Integration

The router instance is imported from [src/router/index.ts]() and registered at [src/main.ts:43](). The routing structure is rendered through the root `App.vue` component, which contains a single `<RouterView />` element at [src/App.vue:2]().

**Sources:** [src/main.ts:15](), [src/main.ts:43](), [src/App.vue:1-7]()

### Pinia Store

The Pinia store is imported from [src/store/index.ts]() and registered at [src/main.ts:44](). It provides reactive state management across all components. The store is also used immediately after mounting to handle language changes at [src/main.ts:58]() through `useAppStore().updateLocale(lng)`.

**Sources:** [src/main.ts:16](), [src/main.ts:44](), [src/main.ts:58]()

### i18next-vue Integration

The internationalization system has a unique initialization pattern due to asynchronous resource loading:

```mermaid
graph LR
    MainTS["src/main.ts"]
    I18nLib["lib/i18n.ts<br/>i18nInitialized()"]
    I18next["i18next instance"]
    Plugin["I18NextVue plugin"]
    Components["Vue Components<br/>(t() function available)"]
    
    MainTS -->|"await"| I18nLib
    I18nLib -->|"Promise&lt;void&gt;"| MainTS
    I18next -.->|"passed to"| Plugin
    MainTS -->|"app.use()"| Plugin
    Plugin -->|"provides"| Components
    
    style I18nLib fill:#fff
    style I18next fill:#fff
```

The initialization at [src/main.ts:47-61]() follows this sequence:

1. Call `i18nInitialized()` which returns a Promise
2. Wait for i18n resources to load
3. Register `I18NextVue` plugin with the existing `i18next` instance
4. Mount the application to DOM
5. Register IPC listeners in `$nextTick()` callback

**Sources:** [src/main.ts:19-21](), [src/main.ts:47-61]()

---

## CSS and Style Loading

The application loads styles in a specific order at [src/main.ts:1-12]():

```mermaid
graph TD
    Load1["1. vuetify/styles/main.sass<br/>Vuetify framework styles"]
    Load2["2. @mdi/font/css/materialdesignicons.css<br/>Icon fonts"]
    Load3["3. virtual:uno.css<br/>UnoCSS utility classes"]
    Load4["4. assets/base.scss<br/>Application base styles"]
    
    Load1 --> Load2
    Load2 --> Load3
    Load3 --> Load4
    
    style Load1 fill:#fff
    style Load2 fill:#fff
    style Load3 fill:#fff
    style Load4 fill:#fff
```

The base styles at [src/assets/base.scss:1-38]() define:
- **Global Reset:** Zero margin/padding on html and body
- **Font Stack:** System fonts including Source Han Sans, PingFang SC, Microsoft YaHei
- **Overflow Control:** Hidden overflow on both axes to prevent scrollbars
- **Background:** Linear gradient from `#f3f3f3` to `#ffffff`
- **Scrollbar Styling:** Custom webkit scrollbar with 10px width, rounded corners, and gray theme

**Sources:** [src/main.ts:1-12](), [src/assets/base.scss:1-38]()

---

## Root Component Hierarchy

The component tree structure from the entry point:

```mermaid
graph TB
    HTML["index.html<br/>#app div"]
    App["App.vue<br/>Root Component"]
    RouterView1["RouterView<br/>(from App.vue)"]
    Layout["layout/default.vue<br/>Main Layout"]
    Logo["Logo Section<br/>(icon + app name)"]
    WindowControls["Window Control Bar<br/>(language, min, max, close)"]
    RouterView2["RouterView<br/>(from layout)"]
    HomeView["Home View<br/>(Orchestrator)"]
    
    HTML -->|"mount('#app')"| App
    App --> RouterView1
    RouterView1 -->|"renders"| Layout
    Layout --> Logo
    Layout --> WindowControls
    Layout --> RouterView2
    RouterView2 -->|"renders"| HomeView
    
    style HTML fill:#fff
    style App fill:#fff
    style Layout fill:#fff
    style HomeView fill:#fff
```

### App.vue

The root component at [src/App.vue:1-11]() is minimal, containing only a `<RouterView />` component. It serves as a pure routing container with no additional logic or UI elements.

### layout/default.vue

The default layout at [src/layout/default.vue:1-147]() provides the application chrome:

**Key Features:**
- **Logo Display:** Shown at [src/layout/default.vue:3-6]() unless route has `meta.hideAppIcon`
- **Window Controls:** Custom titlebar buttons at [src/layout/default.vue:7-44]()
- **Language Selector:** Dropdown menu at [src/layout/default.vue:9-32]()
- **Nested RouterView:** Renders child routes at [src/layout/default.vue:45]()

**Window Control Functions:**

| Function | IPC Call | Line Reference |
|----------|----------|----------------|
| `handleMin()` | `window.electron.winMin()` | [src/layout/default.vue:75-77]() |
| `handleMax()` | `window.electron.winMax()` | [src/layout/default.vue:78-80]() |
| `handleClose()` | `window.electron.winClose()` | [src/layout/default.vue:81-83]() |
| `windowIsMaxed` (reactive) | `window.electron.isWinMaxed()` | [src/layout/default.vue:71-73]() |

The layout uses the `-webkit-app-region: drag` CSS property at [src/layout/default.vue:107]() to enable window dragging from the logo area, while control buttons are explicitly marked as `window-no-drag` at [src/layout/default.vue:8]().

**Sources:** [src/layout/default.vue:1-147]()

---

## IPC Communication Setup

After the application mounts to the DOM, IPC listeners are registered in the `$nextTick()` callback at [src/main.ts:49-60]():

```mermaid
graph LR
    Mount["app.mount('#app')"]
    NextTick["$nextTick() callback"]
    Listener1["main-process-message<br/>Test message handler"]
    Listener2["i18n-changeLanguage<br/>Language sync handler"]
    Store["useAppStore()<br/>.updateLocale()"]
    I18next["i18next<br/>.changeLanguage()"]
    
    Mount --> NextTick
    NextTick --> Listener1
    NextTick --> Listener2
    Listener2 --> I18next
    Listener2 --> Store
    
    style Mount fill:#fff
    style Store fill:#fff
```

### main-process-message Listener

Registered at [src/main.ts:51-53](), this listener logs messages from the main process. It receives a test timestamp when the window finishes loading, sent from [electron/main.ts:62-64]().

### i18n-changeLanguage Listener

Registered at [src/main.ts:56-59](), this critical listener synchronizes language changes initiated from the native menu:

1. **Receive Event:** Main process sends new language code
2. **Update i18next:** Call `i18next.changeLanguage(lng)` to update translations
3. **Update Store:** Call `useAppStore().updateLocale(lng)` to persist preference

This enables bidirectional language synchronization: changes from either the native menu or the in-app selector are propagated across both processes.

**Sources:** [src/main.ts:49-60](), [electron/main.ts:62-64]()

---

## Language Change Flow

The complete language switching mechanism involves both renderer-initiated and main-process-initiated flows:

```mermaid
sequenceDiagram
    participant User
    participant LayoutVue as layout/default.vue
    participant WindowI18n as window.i18n
    participant IPC as IPC Bridge
    participant MainProcess as electron/main.ts
    participant RendererI18next as i18next (renderer)
    participant Store as useAppStore()
    
    rect rgb(240, 240, 240)
        Note over User,Store: Renderer-Initiated Flow
        User->>LayoutVue: Click language in dropdown
        LayoutVue->>WindowI18n: changeLanguage(code)
        WindowI18n->>IPC: i18n-changeLanguage
        IPC->>MainProcess: Language change event
        MainProcess->>MainProcess: Rebuild menu
    end
    
    rect rgb(245, 245, 245)
        Note over User,Store: Main-Process-Initiated Flow
        User->>MainProcess: Select language from native menu
        MainProcess->>MainProcess: changeAppLanguage(code)
        MainProcess->>IPC: Send i18n-changeLanguage
        IPC->>RendererI18next: changeLanguage(lng)
        IPC->>Store: updateLocale(lng)
        Store->>Store: Persist to SQLite
    end
```

The `handleChangeLanguage` function at [src/layout/default.vue:64-69]() extracts the language code from Vuetify's list selection format and calls `window.i18n.changeLanguage()`, which is exposed by the preload script. The available languages come from `i18nLanguages` imported at [src/layout/default.vue:53]().

**Sources:** [src/layout/default.vue:9-32](), [src/layout/default.vue:49-69](), [src/main.ts:56-59]()

---

## Frameless Window Implementation

The application runs in a frameless window (configured at [electron/main.ts:49]()) with custom window controls implemented in the renderer process:

```mermaid
graph TB
    subgraph "layout/default.vue"
        Logo["Logo Section<br/>-webkit-app-region: drag"]
        ControlBar["Window Control Bar<br/>position: absolute"]
        TranslateBtn["Language Button<br/>.window-no-drag"]
        MinBtn["Minimize Button"]
        MaxBtn["Maximize/Restore Button"]
        CloseBtn["Close Button"]
    end
    
    subgraph "Electron APIs (via preload)"
        WinMin["window.electron.winMin()"]
        WinMax["window.electron.winMax()"]
        WinClose["window.electron.winClose()"]
        IsMaxed["window.electron.isWinMaxed()"]
    end
    
    Logo -.->|"enables drag"| WindowFrame["Window Movement"]
    MinBtn --> WinMin
    MaxBtn --> WinMax
    CloseBtn --> WinClose
    MaxBtn --> IsMaxed
    TranslateBtn -.->|"prevents drag"| ClickThrough["Click-through to button"]
    
    style Logo fill:#fff
    style ControlBar fill:#fff
```

**CSS Structure:**
- **Container:** `.layout-container` at full viewport dimensions [src/layout/default.vue:87-91]()
- **Logo:** Positioned top-left with `position: absolute` and draggable region [src/layout/default.vue:95-113]()
- **Control Bar:** Positioned top-right with `position: absolute` [src/layout/default.vue:115-145]()
- **Titlebar Height:** CSS variable `--title-bar-height: 40px` [src/layout/default.vue:93]()

The layout uses UnoCSS utility classes (e.g., `@apply bg-gray-200`) for hover states, configured through the imported `virtual:uno.css` at [src/main.ts:11]().

**Sources:** [src/layout/default.vue:1-147](), [electron/main.ts:49]()

---

## Entry HTML Structure

The [index.html:1-19]() file provides the minimal HTML container:

```mermaid
graph LR
    HTML["&lt;html lang='zh-CN'&gt;"]
    Head["&lt;head&gt;<br/>Meta + Links"]
    Body["&lt;body&gt;"]
    AppDiv["&lt;div id='app'&gt;&lt;/div&gt;"]
    Script["&lt;script type='module'&gt;<br/>src='/src/main.ts'"]
    Analytics["&lt;img&gt; (analytics pixel)"]
    
    HTML --> Head
    HTML --> Body
    Body --> AppDiv
    Body --> Script
    Body --> Analytics
    
    style HTML fill:#fff
    style AppDiv fill:#fff
```

**Key Elements:**
- **Mount Point:** `<div id="app"></div>` at [index.html:11]() - Vue mounts here
- **Module Script:** Type `module` enables ES6 imports at [index.html:12]()
- **Analytics Pixel:** Hidden 0x0 image for telemetry at [index.html:13-17]()
- **Default Lang:** Set to `zh-CN` at [index.html:2](), overridden by i18n after mount

The title is left empty at [index.html:7]() because it's set dynamically by [src/layout/default.vue:59]() using `document.title = t('app.name')`.

**Sources:** [index.html:1-19](), [src/layout/default.vue:59]()

---

## Development and Production Modes

The renderer process loading strategy differs between environments:

| Environment | Entry Point | Configured In |
|-------------|-------------|---------------|
| **Development** | `VITE_DEV_SERVER_URL` (typically `http://localhost:5173`) | [electron/main.ts:66-67]() |
| **Production** | `dist/index.html` (bundled file) | [electron/main.ts:68-70]() |

In development mode, Vite provides hot module replacement (HMR) for rapid iteration. The main process checks the `VITE_DEV_SERVER_URL` environment variable to determine which loading path to use.

**Sources:** [electron/main.ts:31](), [electron/main.ts:66-70]()

---

## Summary

The renderer process implements a layered architecture:

1. **Bootstrap Layer:** [src/main.ts]() orchestrates sequential plugin initialization
2. **Plugin Layer:** Five integrated plugins (Vuetify, Router, Pinia, Toastification, i18next-vue)
3. **Component Layer:** Root App → Layout → RouterView hierarchy
4. **Communication Layer:** IPC listeners for main process synchronization
5. **Style Layer:** Cascading CSS imports from frameworks to application styles

The architecture enforces separation of concerns: the renderer handles UI and user interaction, while system operations are delegated to the main process via IPC. The i18n system maintains bidirectional synchronization, and the frameless window implementation provides native-like chrome with custom controls.

**Sources:** [src/main.ts:1-62](), [src/App.vue:1-11](), [src/layout/default.vue:1-147](), [index.html:1-19]()

---

# Page: Inter-Process Communication

# Inter-Process Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/ipc.ts](electron/ipc.ts)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

This document explains the Inter-Process Communication (IPC) system that enables secure communication between the Electron main process (Node.js backend) and renderer process (Vue.js frontend) in the AI Short Video Factory application. The IPC system provides a controlled interface for the frontend to access system resources, file operations, AI services, and native desktop functionality while maintaining security boundaries.

For information about the overall Electron framework setup, see [Electron Framework Setup](#2.1). For details about the frontend architecture that consumes these IPC APIs, see [Frontend Architecture](#2.3).

## IPC Architecture Overview

The IPC system follows Electron's security best practices using a three-layer architecture: main process handlers, preload script with context bridge, and renderer process APIs.

```mermaid
graph LR
    subgraph "Renderer Process (Vue.js)"
        RI["window.ipcRenderer"]
        WE["window.electron"]
        WS["window.sqlite"]
        UI["Vue Components"]
    end
    
    subgraph "Preload Script"
        CB["contextBridge.exposeInMainWorld()"]
        IPCProxy["ipcRenderer proxy methods"]
    end
    
    subgraph "Main Process (Node.js)"
        IH["ipcMain.handle()"]
        IO["ipcMain.on()"]
        
        subgraph "Service Layer"
            SQLite["sqlite/ module"]
            TTS["tts/ module"] 
            FFmpeg["ffmpeg/ module"]
            FS["File System APIs"]
        end
    end
    
    UI --> WE
    UI --> WS
    UI --> RI
    
    WE --> CB
    WS --> CB
    RI --> IPCProxy
    
    CB --> IH
    IPCProxy --> IH
    IPCProxy --> IO
    
    IH --> SQLite
    IH --> TTS
    IH --> FFmpeg
    IH --> FS
```

**Sources:** [electron/ipc.ts:1-112](), [electron/preload.ts:1-63](), [electron/electron-env.d.ts:25-56]()

## Security Boundary Implementation

The application implements Electron's recommended security model using `contextBridge` to create a controlled interface between processes, preventing direct access to Node.js APIs from the renderer.

### Context Bridge Configuration

The preload script creates three distinct API namespaces on the `window` object:

| Namespace | Purpose | Security Level |
|-----------|---------|----------------|
| `window.ipcRenderer` | Direct IPC communication | Controlled proxy methods only |
| `window.electron` | Desktop integration APIs | High-level wrapper functions |
| `window.sqlite` | Database operations | Type-safe database interface |

The context bridge implementation uses selective method exposure:

```mermaid
graph TD
    subgraph "contextBridge.exposeInMainWorld"
        IPC["'ipcRenderer'<br/>Proxy Methods"]
        ELEC["'electron'<br/>Desktop APIs"]
        SQL["'sqlite'<br/>Database APIs"]
    end
    
    subgraph "Exposed Methods"
        IPCM["on(), once(), off()<br/>send(), invoke()"]
        ELECM["winMin(), winMax(), winClose()<br/>selectFolder(), openExternal()<br/>edgeTtsGetVoiceList()"]
        SQLM["query(), insert(), update()<br/>delete(), bulkInsertOrUpdate()"]
    end
    
    IPC --> IPCM
    ELEC --> ELECM
    SQL --> SQLM
```

**Sources:** [electron/preload.ts:15-62](), [electron/electron-env.d.ts:25-55]()

## IPC Channel Categories

The IPC system organizes functionality into logical categories, each with specific channel names and parameter types.

### Database Operations

SQLite operations use a consistent pattern with typed parameters:

| Channel | Handler Function | Purpose |
|---------|------------------|---------|
| `sqlite-query` | `sqQuery()` | Execute SELECT queries |
| `sqlite-insert` | `sqInsert()` | Insert single records |
| `sqlite-update` | `sqUpdate()` | Update existing records |
| `sqlite-delete` | `sqDelete()` | Delete records |
| `sqlite-bulk-insert-or-update` | `sqBulkInsertOrUpdate()` | Batch operations |

**Sources:** [electron/ipc.ts:25-33](), [electron/preload.ts:55-62]()

### Window Management

Desktop window control operations using synchronous and asynchronous patterns:

| Channel | Type | Purpose |
|---------|------|---------|
| `is-win-maxed` | `handle` | Check window maximization state |
| `win-min` | `on` | Minimize window |
| `win-max` | `on` | Toggle maximize/restore window |
| `win-close` | `on` | Close application window |

**Sources:** [electron/ipc.ts:36-54](), [electron/preload.ts:39-42]()

### File System Integration

File and folder operations with native dialog integration:

```mermaid
graph LR
    subgraph "File System Channels"
        SF["select-folder"]
        LF["list-files-from-folder"]
        OE["open-external"]
    end
    
    subgraph "Native APIs"
        DIALOG["dialog.showOpenDialog()"]
        READDIR["fs.promises.readdir()"]
        SHELL["shell.openExternal()"]
    end
    
    SF --> DIALOG
    LF --> READDIR
    OE --> SHELL
```

**Sources:** [electron/ipc.ts:57-83](), [electron/preload.ts:43-46]()

### AI Service Integration

EdgeTTS and video rendering operations with progress tracking:

| Channel | Service Module | Capabilities |
|---------|----------------|--------------|
| `edge-tts-get-voice-list` | `edgeTtsGetVoiceList()` | Retrieve available voices |
| `edge-tts-synthesize-to-base64` | `edgeTtsSynthesizeToBase64()` | Generate audio data |
| `edge-tts-synthesize-to-file` | `edgeTtsSynthesizeToFile()` | Save audio files |
| `render-video` | `renderVideo()` | FFmpeg video processing |

**Sources:** [electron/ipc.ts:86-111](), [electron/preload.ts:47-52]()

## Bi-directional Communication Patterns

The IPC system supports both request-response and event-driven communication patterns for different use cases.

### Request-Response Pattern

Most operations use `ipcMain.handle()` and `ipcRenderer.invoke()` for asynchronous request-response communication:

```mermaid
sequenceDiagram
    participant R as "Renderer Process"
    participant P as "Preload Script"
    participant M as "Main Process"
    participant S as "Service Layer"
    
    R->>P: window.sqlite.query(params)
    P->>M: ipcRenderer.invoke('sqlite-query', params)
    M->>S: sqQuery(params)
    S-->>M: result
    M-->>P: result
    P-->>R: Promise<result>
```

**Sources:** [electron/ipc.ts:25](), [electron/preload.ts:56]()

### Event-Driven Pattern

Window management uses `ipcMain.on()` and `ipcRenderer.send()` for fire-and-forget events:

```mermaid
sequenceDiagram
    participant R as "Renderer Process"
    participant P as "Preload Script"
    participant M as "Main Process"
    participant W as "BrowserWindow"
    
    R->>P: window.electron.winMin()
    P->>M: ipcRenderer.send('win-min')
    M->>W: win.minimize()
    Note over M,W: No response expected
```

**Sources:** [electron/ipc.ts:40-42](), [electron/preload.ts:40]()

### Progress Callback Pattern

Video rendering implements a specialized pattern for progress updates using bidirectional events:

```mermaid
sequenceDiagram
    participant R as "Renderer Process"
    participant M as "Main Process"
    participant F as "FFmpeg Service"
    
    R->>M: invoke('render-video', params)
    M->>F: renderVideo(params, onProgress)
    
    loop During Processing
        F->>M: onProgress(progressValue)
        M->>R: send('render-video-progress', progressValue)
    end
    
    Note over R,M: Cancellation Support
    R->>M: send('cancel-render-video')
    M->>F: abortSignal.abort()
    
    F-->>M: final result
    M-->>R: Promise<result>
```

**Sources:** [electron/ipc.ts:97-111]()

## Type Safety and API Contracts

The IPC system maintains type safety through TypeScript interfaces that define the contracts between processes.

### Window API Type Definitions

The `Window` interface extension ensures type safety for all exposed APIs:

```typescript
interface Window {
  ipcRenderer: Pick<IpcRenderer, 'on' | 'once' | 'off' | 'send' | 'invoke'>
  electron: {
    isWinMaxed: () => Promise<boolean>
    selectFolder: (params: SelectFolderParams) => Promise<string>
    renderVideo: (params: RenderVideoParams) => Promise<ExecuteFFmpegResult>
    // ... other methods
  }
  sqlite: {
    query: (param: QueryParams) => Promise<any>
    insert: (param: InsertParams) => Promise<number>
    // ... other methods
  }
}
```

This type system ensures compile-time verification of IPC calls and prevents runtime errors from incorrect parameter types or missing methods.

**Sources:** [electron/electron-env.d.ts:25-55]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/store/app.ts](src/store/app.ts)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



This document describes the Pinia-based state management architecture used throughout the application. It covers the `useAppStore` store definition, the `RenderStatus` enumeration for pipeline coordination, state categories, persistence mechanisms, and integration patterns with the video generation pipeline.

For information about IPC-based data fetching and system-level operations, see [2.4 Inter-Process Communication](#2.4). For the orchestration logic that consumes this state, see [3.1 Pipeline Overview and Orchestration](#3.1).

---

## Store Architecture Overview

The application uses a single centralized Pinia store defined in [src/store/app.ts:15-113]() as `useAppStore`. This store serves as the single source of truth for all application configuration, user preferences, and pipeline state tracking. The store is accessed throughout the renderer process using Pinia's composition API pattern.

**Store Definition Structure:**

```mermaid
graph TB
    defineStore["defineStore('app', setup, options)"]
    
    subgraph "State Categories"
        locale["Locale State<br/>locale: ref<string>"]
        llm["LLM Configuration<br/>prompt, llmConfig"]
        video["Video Asset Paths<br/>videoAssetsFolder, videoExportFolder"]
        tts["TTS Configuration<br/>voice, speed, language, gender"]
        render["Render Configuration<br/>renderConfig, autoBatch, renderStatus"]
    end
    
    subgraph "Computed Properties"
        languageList["languageList<br/>computed from originalVoicesList"]
    end
    
    subgraph "Update Methods"
        updateLocale["updateLocale(newLocale)"]
        updateLLM["updateLLMConfig(newConfig)"]
        updateRenderConfig["updateRenderConfig(newConfig)"]
        updateRenderStatus["updateRenderStatus(newStatus)"]
    end
    
    subgraph "Persistence Plugin"
        persist["pinia-plugin-persistedstate<br/>omit: genderList, speedList,<br/>autoBatch, renderStatus"]
    end
    
    defineStore --> locale
    defineStore --> llm
    defineStore --> video
    defineStore --> tts
    defineStore --> render
    
    tts --> languageList
    
    locale --> updateLocale
    llm --> updateLLM
    render --> updateRenderConfig
    render --> updateRenderStatus
    
    defineStore --> persist
```

Sources: [src/store/app.ts:15-113]()

---

## RenderStatus Enumeration

The `RenderStatus` enum [src/store/app.ts:5-13]() is the core mechanism for coordinating the video generation pipeline. It represents discrete stages in the rendering workflow and enables components to react to pipeline state changes.

**RenderStatus State Machine:**

```mermaid
stateDiagram-v2
    [*] --> None: "Initial State"
    None --> GenerateText: "handleRenderVideo() called"
    GenerateText --> SynthesizedSpeech: "Text generation complete"
    GenerateText --> None: "handleCancelRender() / Error"
    
    SynthesizedSpeech --> SegmentVideo: "TTS synthesis complete"
    SynthesizedSpeech --> None: "handleCancelRender() / Error"
    
    SegmentVideo --> Rendering: "Video segments prepared"
    SegmentVideo --> None: "handleCancelRender() / Error"
    
    Rendering --> Completed: "FFmpeg rendering complete"
    Rendering --> None: "handleCancelRender()"
    Rendering --> Failed: "Rendering error"
    
    Completed --> None: "Manual reset"
    Completed --> GenerateText: "autoBatch enabled"
    
    Failed --> None: "Manual reset"
```

**Enumeration Values:**

| Value | Numeric Code | Description |
|-------|--------------|-------------|
| `None` | 0 | No active rendering operation |
| `GenerateText` | 1 | Generating script text via LLM API |
| `SynthesizedSpeech` | 2 | Synthesizing audio from text via Edge TTS |
| `SegmentVideo` | 3 | Selecting and segmenting video assets |
| `Rendering` | 4 | Executing FFmpeg rendering command |
| `Completed` | 5 | Rendering successfully completed |
| `Failed` | 6 | Rendering failed with error |

The enum is used in two primary contexts:
1. **Component Disabling**: Components check `appStore.renderStatus` to disable their UI during relevant pipeline stages [src/views/Home/index.vue:11,17,23]()
2. **Pipeline Progression**: The orchestrator updates status at each stage transition [src/views/Home/index.vue:106,116,133,144,163,194]()

Sources: [src/store/app.ts:5-13](), [src/views/Home/index.vue:38,106,116,133,144,163,194]()

---

## State Categories

The store organizes state into five logical categories, each serving a distinct functional domain.

### Internationalization State

```typescript
locale: ref<string>('')
updateLocale: (newLocale: string) => void
```

Stores the current UI language code (e.g., `'zh-CN'`, `'en'`). This value synchronizes with the i18n system and persists across application restarts. See [4.4 Internationalization System](#4.4) for language switching mechanics.

Sources: [src/store/app.ts:18-22]()

### LLM Configuration State

```typescript
prompt: ref<string>('')
llmConfig: ref<{
  modelName: string
  apiUrl: string
  apiKey: string
}>
updateLLMConfig: (newConfig) => void
```

Stores configuration for OpenAI-compatible LLM services:
- `prompt`: User's text generation prompt template
- `llmConfig.modelName`: Model identifier (e.g., `'gpt-4'`, `'claude-3-opus'`)
- `llmConfig.apiUrl`: API endpoint base URL
- `llmConfig.apiKey`: Authentication key

This configuration is consumed by the TextGenerate component during Stage 1 of the pipeline. See [3.2 LLM Text Generation](#3.2).

Sources: [src/store/app.ts:24-33]()

### Video Asset State

```typescript
videoAssetsFolder: ref<string>('')
videoExportFolder: ref<string>('')
```

Stores file system paths:
- `videoAssetsFolder`: Directory containing source `.mp4` video files for segmentation
- `videoExportFolder`: Output directory for rendered videos (deprecated, superseded by `renderConfig.outputPath`)

The VideoManage component reads `videoAssetsFolder` to load and segment video assets. See [3.4 Video Asset Management](#3.4).

Sources: [src/store/app.ts:35-37]()

### TTS Configuration State

```typescript
originalVoicesList: ref<EdgeTTSVoice[]>([])
languageList: computed(() => string[])
genderList: ref<Array<{label: string, value: string}>>
speedList: ref<Array<{label: number, value: number}>>
language: ref<string | undefined>
gender: ref<string | undefined>
voice: ref<EdgeTTSVoice | null>(null)
speed: ref<number>(0)
tryListeningText: ref<string>('Hello，欢迎使用短视频工厂！')
```

Manages Edge TTS synthesis configuration:
- `originalVoicesList`: Full list of available voices fetched from Edge TTS API
- `languageList`: Computed property extracting unique languages from voice names
- `genderList`: Static list of gender filter options (`'Male'`, `'Female'`)
- `speedList`: Static speed presets (`-30`, `0`, `30`)
- `language`, `gender`, `voice`: Current user selections for voice filtering
- `speed`: Playback speed adjustment in percentage
- `tryListeningText`: Text used for voice preview functionality

The TtsControl component binds these values to UI controls and uses them during Stage 2. See [3.3 Speech Synthesis Integration](#3.3).

Sources: [src/store/app.ts:39-61]()

### Render Configuration State

```typescript
renderConfig: ref<{
  bgmPath: string
  outputSize: { width: number, height: number }
  outputPath: string
  outputFileName: string
  outputFileExt: string
}>
autoBatch: ref<boolean>(false)
renderStatus: ref<RenderStatus>(RenderStatus.None)
updateRenderConfig: (newConfig) => void
updateRenderStatus: (newStatus: RenderStatus) => void
```

Final stage configuration:
- `bgmPath`: Directory containing `.mp3` background music files
- `outputSize`: Target video dimensions (default: `1080x1920` for vertical video)
- `outputPath`: Output directory path
- `outputFileName`: Base filename without extension
- `outputFileExt`: File extension (default: `'.mp4'`)
- `autoBatch`: When enabled, automatically restarts pipeline after completion
- `renderStatus`: Current pipeline stage (see RenderStatus section above)

The orchestrator validates this configuration before initiating rendering [src/views/Home/index.vue:54-65]() and passes it to the FFmpeg module during Stage 4.

Sources: [src/store/app.ts:63-78]()

---

## State Persistence Architecture

The store uses `pinia-plugin-persistedstate` to automatically persist state to browser storage (IndexedDB/LocalStorage). Persistence is configured with selective field omission [src/store/app.ts:109-111]().

**Persistence Configuration Diagram:**

```mermaid
graph LR
    subgraph "Persisted State"
        locale_p["locale"]
        prompt_p["prompt"]
        llmConfig_p["llmConfig"]
        videoAssets_p["videoAssetsFolder"]
        videoExport_p["videoExportFolder"]
        originalVoices_p["originalVoicesList"]
        language_p["language"]
        gender_p["gender"]
        voice_p["voice"]
        speed_p["speed"]
        tryText_p["tryListeningText"]
        renderConf_p["renderConfig"]
    end
    
    subgraph "Omitted State (Runtime Only)"
        genderList_o["genderList<br/>(static data)"]
        speedList_o["speedList<br/>(static data)"]
        autoBatch_o["autoBatch<br/>(session state)"]
        renderStatus_o["renderStatus<br/>(session state)"]
    end
    
    locale_p --> Storage[("Browser Storage<br/>IndexedDB/LocalStorage")]
    prompt_p --> Storage
    llmConfig_p --> Storage
    videoAssets_p --> Storage
    videoExport_p --> Storage
    originalVoices_p --> Storage
    language_p --> Storage
    gender_p --> Storage
    voice_p --> Storage
    speed_p --> Storage
    tryText_p --> Storage
    renderConf_p --> Storage
    
    genderList_o -.->|"Not persisted"| Runtime["Runtime Memory"]
    speedList_o -.-> Runtime
    autoBatch_o -.-> Runtime
    renderStatus_o -.-> Runtime
```

**Rationale for Omitted Fields:**

| Field | Reason for Omission |
|-------|---------------------|
| `genderList` | Static dropdown data, rebuilt on initialization |
| `speedList` | Static dropdown data, rebuilt on initialization |
| `autoBatch` | Session-specific toggle, should not persist across restarts |
| `renderStatus` | Pipeline state resets to `None` on application restart |

When the application starts, the persistence plugin automatically rehydrates persisted values from storage. Fields marked as omitted initialize to their default values defined in the store setup function.

Sources: [src/store/app.ts:109-111]()

---

## Pipeline Integration Pattern

The Home view orchestrator [src/views/Home/index.vue]() demonstrates the canonical pattern for store integration during the video generation pipeline.

**Store Update Flow:**

```mermaid
sequenceDiagram
    participant User
    participant HomeView as "Home View<br/>Orchestrator"
    participant Store as "useAppStore()"
    participant Component as "Pipeline Component"
    participant IPC as "IPC Channel"
    
    User->>HomeView: "Click Render"
    HomeView->>Store: "Get renderConfig"
    Store-->>HomeView: "Configuration object"
    
    HomeView->>HomeView: "Validate config"
    
    rect rgb(240, 240, 240)
    Note over HomeView,Store: Stage 1: Text Generation
    HomeView->>Store: "updateRenderStatus(GenerateText)"
    Store->>Component: "Reactive update triggers disabled state"
    HomeView->>Component: "handleGenerate()"
    Component-->>HomeView: "Generated text"
    end
    
    rect rgb(240, 240, 240)
    Note over HomeView,Store: Stage 2: Speech Synthesis
    HomeView->>Store: "updateRenderStatus(SynthesizedSpeech)"
    Store->>Component: "Reactive update triggers disabled state"
    HomeView->>Store: "Get TTS config"
    HomeView->>Component: "synthesizedSpeechToFile()"
    Component->>IPC: "edgeTtsSynthesizeToFile"
    IPC-->>Component: "Audio file path + duration"
    Component-->>HomeView: "TTS result"
    end
    
    rect rgb(240, 240, 240)
    Note over HomeView,Store: Stage 3: Asset Selection
    HomeView->>Store: "updateRenderStatus(SegmentVideo)"
    HomeView->>Store: "Get videoAssetsFolder"
    HomeView->>Component: "getVideoSegments(duration)"
    Component-->>HomeView: "Video segments array"
    end
    
    rect rgb(240, 240, 240)
    Note over HomeView,Store: Stage 4: Rendering
    HomeView->>Store: "updateRenderStatus(Rendering)"
    HomeView->>Store: "Get renderConfig"
    HomeView->>IPC: "renderVideo(params)"
    IPC-->>HomeView: "Render complete"
    HomeView->>Store: "updateRenderStatus(Completed)"
    end
    
    alt autoBatch enabled
        HomeView->>Store: "Check autoBatch flag"
        Store-->>HomeView: "true"
        HomeView->>HomeView: "Restart pipeline"
    end
```

**Key Integration Patterns:**

1. **Status-Based Component Disabling**: Components receive the `disabled` prop bound to specific `renderStatus` values [src/views/Home/index.vue:11,17,23](). This prevents user interaction during active pipeline stages.

2. **Configuration Validation**: The orchestrator validates render configuration before starting the pipeline [src/views/Home/index.vue:54-65](), checking for required fields like `outputFileName`, `outputPath`, and `outputSize`.

3. **Progressive Status Updates**: Each pipeline stage begins with a status update [src/views/Home/index.vue:106,116,133,144](), ensuring the UI reflects current operation and preventing race conditions.

4. **Error Recovery**: On error, the orchestrator sets status to `Failed` [src/views/Home/index.vue:194](), allowing the user to retry. On cancellation, status returns to `None` [src/views/Home/index.vue:217]().

5. **Auto-Batch Loop**: When `autoBatch` is enabled and rendering completes successfully, the orchestrator automatically restarts the pipeline [src/views/Home/index.vue:165-169](), enabling unattended batch generation.

Sources: [src/views/Home/index.vue:11,17,23,54-65,106,116,133,144,163,165-169,194,217]()

---

## Store Access Patterns

**Typical Component Usage:**

```typescript
// Import the store composable and enum
import { useAppStore, RenderStatus } from '@/store'

// In component setup
const appStore = useAppStore()

// Read state reactively
const isGenerating = computed(() => 
  appStore.renderStatus === RenderStatus.GenerateText
)

// Update configuration
appStore.updateLLMConfig({
  modelName: 'gpt-4',
  apiUrl: 'https://api.openai.com/v1',
  apiKey: 'sk-...'
})

// Update render status
appStore.updateRenderStatus(RenderStatus.Rendering)
```

Components access the store using the `useAppStore()` composable. All state is reactive, automatically triggering Vue component re-renders when values change. Update methods encapsulate state mutations, maintaining consistency with Pinia's recommended practices.

Sources: [src/views/Home/index.vue:38,46](), [src/store/app.ts:15-113]()

---

# Page: Video Generation Pipeline

# Video Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [electron/lib/tools.ts](electron/lib/tools.ts)
- [images/ScreenShot.png](images/ScreenShot.png)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

The Video Generation Pipeline is the core workflow that transforms a text prompt into a complete rendered video through four sequential stages: text generation, speech synthesis, asset selection, and video rendering. This document provides a comprehensive overview of how these stages are orchestrated, how status transitions are managed, and how errors are handled throughout the pipeline.

For details on specific stages, see:
- Pipeline orchestration and coordination: [Pipeline Overview and Orchestration](#3.1)
- Text generation stage: [LLM Text Generation](#3.2)
- Speech synthesis stage: [Speech Synthesis Integration](#3.3)
- Asset selection stage: [Video Asset Management](#3.4)
- Final rendering stage: [Video Rendering Process](#3.5)

For information on the underlying FFmpeg and TTS infrastructure, see [Core Infrastructure](#4).

---

## Pipeline Architecture

The video generation pipeline is implemented as a coordinated sequence of operations managed by the `Home` view component. Each stage is handled by a specialized component that can be invoked independently or as part of the automated pipeline flow.

### Pipeline Stages and Components

| Stage | Component | Primary Function | IPC Channels Used |
|-------|-----------|------------------|-------------------|
| **Stage 1: Text Generation** | `TextGenerate` | Generate script from user prompt via LLM API | None (direct API call from renderer) |
| **Stage 2: Speech Synthesis** | `TtsControl` | Convert script to audio and subtitle files | `edge-tts-synthesize-to-file` |
| **Stage 3: Asset Selection** | `VideoManage` | Select and segment video clips to match audio duration | `list-files-from-folder` |
| **Stage 4: Video Rendering** | `VideoRender` | Combine all assets into final video output | `render-video`, `cancel-render-video` |

**Pipeline Orchestration Flow**

```mermaid
graph TB
    User["User Action<br/>(handleRenderVideo)"]
    
    subgraph "Home View Orchestrator"
        Validation["Validate Configuration<br/>outputFileName, outputPath, outputSize"]
        BgmSelect["Random BGM Selection<br/>listFilesFromFolder"]
        
        Stage1["Stage 1: GenerateText<br/>TextGenerateInstance.handleGenerate()"]
        Stage2["Stage 2: SynthesizedSpeech<br/>TtsControlInstance.synthesizedSpeechToFile()"]
        Stage3["Stage 3: SegmentVideo<br/>VideoManageInstance.getVideoSegments()"]
        Stage4["Stage 4: Rendering<br/>window.electron.renderVideo()"]
        
        Complete["Status: Completed<br/>toast.success()"]
        Failed["Status: Failed<br/>toast.error()"]
        
        AutoBatch{"autoBatch<br/>enabled?"}
        ClearText["clearOutputText()"]
    end
    
    User --> Validation
    Validation --> BgmSelect
    BgmSelect --> Stage1
    
    Stage1 -->|"text: string"| Stage2
    Stage2 -->|"ttsResult: {duration, path}"| Stage3
    Stage3 -->|"videoSegments: {videoFiles, timeRanges}"| Stage4
    
    Stage4 --> Complete
    Stage1 -.->|"error"| Failed
    Stage2 -.->|"error"| Failed
    Stage3 -.->|"error"| Failed
    Stage4 -.->|"error"| Failed
    
    Complete --> AutoBatch
    AutoBatch -->|"Yes"| ClearText
    ClearText --> Stage1
    AutoBatch -->|"No"| User
    Failed --> User
```

Sources: [src/views/Home/index.vue:53-196]()

---

## Status Management with RenderStatus

The pipeline tracks its execution state using the `RenderStatus` enumeration, which enables UI updates, component disabling, and cancellation handling. The status flows linearly through the pipeline stages unless an error occurs or the user cancels the operation.

### RenderStatus Enumeration

| Status Value | Description | Active Component | Cancelable Via |
|--------------|-------------|------------------|----------------|
| `None` | Idle state, no operation in progress | - | - |
| `GenerateText` | Calling LLM API to generate script | `TextGenerate` | `handleStopGenerate()` |
| `SynthesizedSpeech` | Converting text to audio/subtitles | `TtsControl` | Not cancelable |
| `SegmentVideo` | Selecting and segmenting video clips | `VideoManage` | Not cancelable |
| `Rendering` | FFmpeg processing final video | FFmpeg Module | `cancel-render-video` IPC |
| `Completed` | Pipeline finished successfully | - | - |
| `Failed` | Pipeline encountered an error | - | - |

**Status Transition Diagram**

```mermaid
stateDiagram-v2
    [*] --> None
    
    None --> GenerateText: handleRenderVideo()
    GenerateText --> SynthesizedSpeech: text generated
    SynthesizedSpeech --> SegmentVideo: audio created
    SegmentVideo --> Rendering: segments selected
    Rendering --> Completed: video rendered
    
    GenerateText --> None: cancel/error
    SynthesizedSpeech --> Failed: error
    SegmentVideo --> Failed: error
    Rendering --> None: cancel
    Rendering --> Failed: error
    
    Completed --> None: reset
    Completed --> GenerateText: autoBatch
    Failed --> None: reset
```

The status is managed through `appStore.updateRenderStatus()` and is used to:
- Disable UI components during their active stage (via `disabled` prop)
- Display current operation to the user
- Enable proper cleanup during cancellation
- Trigger auto-batch loops

Sources: [src/views/Home/index.vue:106-194](), [@/store]()

---

## Sequential Execution Flow

The `handleRenderVideo()` method in the Home view implements the sequential pipeline execution. Each stage must complete successfully before the next stage begins, with status checks preventing race conditions if the user cancels mid-pipeline.

### Stage 1: Text Generation

```mermaid
graph LR
    Start["appStore.updateRenderStatus<br/>(RenderStatus.GenerateText)"]
    GetText["TextGenerateInstance.getCurrentOutputText()"]
    Generate["TextGenerateInstance.handleGenerate()"]
    CheckCancel{"renderStatus ==<br/>GenerateText?"}
    
    Start --> GetText
    GetText -->|"has text"| CheckCancel
    GetText -->|"no text"| Generate
    Generate --> CheckCancel
    CheckCancel -->|"Yes"| NextStage["Continue to Stage 2"]
    CheckCancel -->|"No"| Abort["Return early<br/>(user canceled)"]
```

The text generation stage attempts to reuse existing text in the output field. If no text exists, it triggers a new LLM API call. The generated script is passed to the next stage.

Sources: [src/views/Home/index.vue:105-109]()

### Stage 2: Speech Synthesis

```mermaid
graph LR
    CheckStatus{"renderStatus ==<br/>GenerateText?"}
    UpdateStatus["appStore.updateRenderStatus<br/>(RenderStatus.SynthesizedSpeech)"]
    Synthesize["TtsControlInstance.synthesizedSpeechToFile<br/>({text, withCaption: true})"]
    Validate["Validate ttsResult.duration"]
    
    CheckStatus -->|"No (canceled)"| Abort["Return early"]
    CheckStatus -->|"Yes"| UpdateStatus
    UpdateStatus --> Synthesize
    Synthesize --> Validate
    Validate -->|"undefined/0"| Error["Throw Error"]
    Validate -->|"valid"| NextStage["Continue to Stage 3"]
```

This stage checks that the previous stage wasn't canceled, then invokes TTS synthesis with caption generation enabled. The resulting `ttsResult` contains `{duration, path}` information needed for video segmentation.

Sources: [src/views/Home/index.vue:113-126]()

### Stage 3: Asset Selection

```mermaid
graph LR
    CheckStatus{"renderStatus ==<br/>SynthesizedSpeech?"}
    UpdateStatus["appStore.updateRenderStatus<br/>(RenderStatus.SegmentVideo)"]
    GetSegments["VideoManageInstance.getVideoSegments<br/>({duration: ttsResult.duration})"]
    Delay["Random delay<br/>1000-3000ms"]
    
    CheckStatus -->|"No (canceled)"| Abort["Return early"]
    CheckStatus -->|"Yes"| UpdateStatus
    UpdateStatus --> GetSegments
    GetSegments --> Delay
    Delay --> NextStage["Continue to Stage 4"]
```

The video segmentation stage uses the audio duration to determine how much video content is needed. The component returns `{videoFiles: string[], timeRanges: string[]}` describing which clips to use and their time ranges.

Sources: [src/views/Home/index.vue:129-137]()

### Stage 4: Video Rendering

```mermaid
graph LR
    CheckStatus{"renderStatus ==<br/>SegmentVideo?"}
    UpdateStatus["appStore.updateRenderStatus<br/>(RenderStatus.Rendering)"]
    Render["window.electron.renderVideo<br/>({videoSegments, audioFiles, outputSize, ...})"]
    Success["toast.success<br/>appStore.updateRenderStatus(Completed)"]
    
    CheckStatus -->|"No (canceled)"| Abort["Return early"]
    CheckStatus -->|"Yes"| UpdateStatus
    UpdateStatus --> Render
    Render --> Success
    Success --> CheckBatch{"appStore.autoBatch?"}
    CheckBatch -->|"Yes"| Clear["clearOutputText()<br/>restart pipeline"]
    CheckBatch -->|"No"| End["Pipeline complete"]
```

The final stage invokes the FFmpeg module via IPC to combine video segments, audio, BGM, and subtitles into the output file. On success, it checks the `autoBatch` flag to determine whether to restart the pipeline automatically.

Sources: [src/views/Home/index.vue:139-169]()

---

## Error Handling and Recovery

The pipeline implements comprehensive error handling with detailed error messages and recovery options. All errors are caught in a single try-catch block that wraps the entire pipeline execution.

### Error Display Pattern

```mermaid
graph TB
    CatchError["catch (error)"]
    CheckStatus{"renderStatus ==<br/>None?"}
    ExtractMessage["Extract error message:<br/>error?.error?.message ||<br/>error?.message || error"]
    
    CreateToast["toast.error({<br/>component: ActionToastEmbed<br/>})"]
    
    subgraph "ActionToastEmbed Component"
        Message["Display: t('features.render.errors.failed')"]
        Detail["Detail: errorMessage"]
        CopyButton["Copy Error Detail button"]
    end
    
    UpdateFailed["appStore.updateRenderStatus<br/>(RenderStatus.Failed)"]
    
    CatchError --> CheckStatus
    CheckStatus -->|"Yes (already canceled)"| Return["Return without toast"]
    CheckStatus -->|"No"| ExtractMessage
    ExtractMessage --> CreateToast
    CreateToast --> Message
    CreateToast --> Detail
    CreateToast --> CopyButton
    CreateToast --> UpdateFailed
```

The error handling pattern extracts error messages from multiple possible locations (`error.error.message`, `error.message`, or the error itself as a string) and displays them in a custom `ActionToastEmbed` component that allows users to copy error details for troubleshooting.

Sources: [src/views/Home/index.vue:170-195]()

### BGM Selection Error Handling

BGM selection has separate error handling that doesn't abort the pipeline:

```mermaid
graph LR
    GetBgmPath["appStore.renderConfig.bgmPath"]
    ListFiles["window.electron.listFilesFromFolder"]
    FilterMp3["filter .mp3 files"]
    RandomChoice["random.choice(bgmList)"]
    
    GetBgmPath -->|"path exists"| ListFiles
    GetBgmPath -->|"no path"| Continue["Continue with<br/>randomBgm = undefined"]
    ListFiles -->|"success"| FilterMp3
    ListFiles -->|"error"| ShowError["toast.error<br/>(bgmListFailed)"]
    FilterMp3 --> RandomChoice
    RandomChoice --> Continue
    ShowError --> Continue
```

If BGM selection fails, the error is logged and displayed, but the pipeline continues without background music rather than aborting entirely.

Sources: [src/views/Home/index.vue:67-102]()

---

## Cancellation Handling

The pipeline supports cancellation at different stages through the `handleCancelRender()` method, which dispatches to stage-specific cancellation handlers based on the current `renderStatus`.

### Cancellation Dispatch Logic

| Current Status | Cancellation Action | Implementation |
|----------------|---------------------|----------------|
| `GenerateText` | Stop LLM API request | `TextGenerateInstance.handleStopGenerate()` |
| `SynthesizedSpeech` | No action (non-cancelable) | No operation |
| `SegmentVideo` | No action (synchronous) | No operation |
| `Rendering` | Stop FFmpeg process | `window.ipcRenderer.send('cancel-render-video')` |
| Other | No action | No operation |

After dispatching the cancellation, the status is reset to `RenderStatus.None` and a cancellation notification is displayed via `toast.info()`.

Sources: [src/views/Home/index.vue:197-219]()

---

## Configuration Validation

Before starting the pipeline, the orchestrator validates critical configuration parameters to ensure all required inputs are present:

**Validation Checks**

```mermaid
graph TD
    Start["handleRenderVideo()"]
    
    CheckFileName{"outputFileName<br/>exists?"}
    CheckPath{"outputPath<br/>exists?"}
    CheckWidth{"outputSize.width<br/>exists?"}
    CheckHeight{"outputSize.height<br/>exists?"}
    
    Start --> CheckFileName
    CheckFileName -->|"No"| ErrFileName["toast.warning<br/>(outputFileNameRequired)<br/>return"]
    CheckFileName -->|"Yes"| CheckPath
    CheckPath -->|"No"| ErrPath["toast.warning<br/>(outputPathRequired)<br/>return"]
    CheckPath -->|"Yes"| CheckWidth
    CheckWidth -->|"No"| ErrSize["toast.warning<br/>(outputSizeRequired)<br/>return"]
    CheckWidth -->|"Yes"| CheckHeight
    CheckHeight -->|"No"| ErrSize
    CheckHeight -->|"Yes"| Continue["Continue pipeline"]
```

These validations prevent the pipeline from starting if essential parameters are missing, providing immediate feedback to the user rather than failing mid-execution.

Sources: [src/views/Home/index.vue:54-65]()

---

## Auto-Batch Processing

The auto-batch feature enables continuous video generation by automatically restarting the pipeline after each successful completion. This is controlled by the `appStore.autoBatch` boolean flag.

**Auto-Batch Flow**

```mermaid
sequenceDiagram
    participant User
    participant Home as "Home View"
    participant TextGen as "TextGenerate"
    participant Pipeline as "Pipeline Stages 2-4"
    participant Store as "appStore"
    
    User->>Store: Enable autoBatch
    User->>Home: Start pipeline
    
    loop Continuous Generation
        Home->>TextGen: Generate new text
        TextGen-->>Home: Return script
        Home->>Pipeline: Execute stages 2-4
        Pipeline-->>Home: Complete
        Home->>Store: Check autoBatch flag
        
        alt autoBatch enabled
            Home->>Home: toast.info("batchNext")
            Home->>TextGen: clearOutputText()
            Note over Home,TextGen: Start next iteration
        else autoBatch disabled
            Home->>User: Stop and show success
        end
    end
```

Each iteration generates fresh text content by clearing the previous output with `clearOutputText()`, ensuring variability in batch production. The loop continues indefinitely until:
- User disables `autoBatch` flag
- User cancels the operation
- An error occurs

Sources: [src/views/Home/index.vue:165-169]()

---

## Component References and Communication

The Home view maintains template refs to all component instances, enabling direct method invocation for pipeline coordination:

| Template Ref | Type | Methods Used |
|--------------|------|--------------|
| `TextGenerateInstance` | `TextGenerate` | `getCurrentOutputText()`, `handleGenerate()`, `handleStopGenerate()`, `clearOutputText()` |
| `VideoManageInstance` | `VideoManage` | `getVideoSegments({duration})` |
| `TtsControlInstance` | `TtsControl` | `synthesizedSpeechToFile({text, withCaption})` |

The `VideoRender` component doesn't require a ref because it emits events (`@render-video`, `@cancel-render`) that are handled directly by the orchestrator.

Sources: [src/views/Home/index.vue:50-52](), [src/views/Home/index.vue:9-26]()

---

# Page: Pipeline Overview and Orchestration

# Pipeline Overview and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/store/app.ts](src/store/app.ts)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

This document describes how the Home view component orchestrates the complete video generation pipeline in the Short Video Factory application. The orchestrator coordinates four specialized components (TextGenerate, TtsControl, VideoManage, VideoRender) through a sequential workflow, manages state transitions via the `RenderStatus` enumeration, and provides centralized error handling and user feedback mechanisms.

For detailed information about individual pipeline stages, see:
- Text Generation: [LLM Text Generation](#3.2)
- Speech Synthesis: [Speech Synthesis Integration](#3.3)
- Asset Management: [Video Asset Management](#3.4)
- Final Rendering: [Video Rendering Process](#3.5)

## Orchestration Architecture

The Home view ([src/views/Home/index.vue]()) serves as the central orchestrator for the video generation pipeline. It coordinates four specialized child components through a sequential workflow, where each stage must complete successfully before proceeding to the next.

### Orchestrator Component Hierarchy

```mermaid
graph TB
    HomeView["Home View<br/>src/views/Home/index.vue"]
    
    TextGen["TextGenerate<br/>TextGenerateInstance ref"]
    VideoMgr["VideoManage<br/>VideoManageInstance ref"]
    TtsCtrl["TtsControl<br/>TtsControlInstance ref"]
    VideoRend["VideoRender<br/>Component"]
    
    AppStore["useAppStore<br/>Pinia Store"]
    RenderStat["RenderStatus Enum<br/>State Machine"]
    
    HomeView -->|"ref line 50"| TextGen
    HomeView -->|"ref line 51"| VideoMgr
    HomeView -->|"ref line 52"| TtsCtrl
    HomeView -->|"renders line 25"| VideoRend
    
    HomeView -->|"reads/writes"| AppStore
    AppStore -->|"tracks via"| RenderStat
    
    TextGen -.->|"disabled when"| RenderStat
    VideoMgr -.->|"disabled when"| RenderStat
    TtsCtrl -.->|"disabled when"| RenderStat
    
    VideoRend -->|"@render-video line 25"| HandleRender["handleRenderVideo()"]
    VideoRend -->|"@cancel-render line 25"| HandleCancel["handleCancelRender()"]
    
    HandleRender -->|"orchestrates"| Pipeline["4-Stage Pipeline"]
    HandleCancel -->|"aborts"| Pipeline
```

**Sources:** [src/views/Home/index.vue:1-220](), [src/store/app.ts:5-13]()

### Component Reference Management

The orchestrator maintains template refs to each child component, enabling programmatic control over the pipeline stages:

| Ref Name | Type | Purpose | Declaration |
|----------|------|---------|-------------|
| `TextGenerateInstance` | `InstanceType<typeof TextGenerate>` | Controls text generation stage | [src/views/Home/index.vue:50]() |
| `VideoManageInstance` | `InstanceType<typeof VideoManage>` | Controls video segmentation stage | [src/views/Home/index.vue:51]() |
| `TtsControlInstance` | `InstanceType<typeof TtsControl>` | Controls speech synthesis stage | [src/views/Home/index.vue:52]() |

Each component is disabled when its corresponding `RenderStatus` is active, preventing user interaction during processing ([src/views/Home/index.vue:11-23]()).

**Sources:** [src/views/Home/index.vue:50-52](), [src/views/Home/index.vue:8-26]()

## RenderStatus State Machine

The pipeline state is tracked through the `RenderStatus` enumeration defined in the Pinia store. This state machine ensures sequential execution and provides visibility into the current pipeline stage.

### RenderStatus Enumeration

```mermaid
stateDiagram-v2
    [*] --> None
    
    None --> GenerateText: "handleRenderVideo() called"
    GenerateText --> SynthesizedSpeech: "Text generation complete"
    SynthesizedSpeech --> SegmentVideo: "TTS synthesis complete"
    SegmentVideo --> Rendering: "Video segments ready"
    Rendering --> Completed: "FFmpeg render success"
    Rendering --> Failed: "Render error"
    
    GenerateText --> None: "handleCancelRender()"
    SynthesizedSpeech --> None: "handleCancelRender()"
    SegmentVideo --> None: "handleCancelRender()"
    Rendering --> None: "handleCancelRender()"
    
    Failed --> None: "User acknowledges error"
    Completed --> GenerateText: "Auto-batch enabled"
    Completed --> None: "Auto-batch disabled"
```

| State | Value | Description | Code Location |
|-------|-------|-------------|---------------|
| `None` | 0 | Idle state, ready for new render | [src/store/app.ts:6]() |
| `GenerateText` | 1 | Generating script via LLM | [src/store/app.ts:7]() |
| `SynthesizedSpeech` | 2 | Synthesizing speech via TTS | [src/store/app.ts:8]() |
| `SegmentVideo` | 3 | Selecting and segmenting video assets | [src/store/app.ts:9]() |
| `Rendering` | 4 | Compositing final video via FFmpeg | [src/store/app.ts:10]() |
| `Completed` | 5 | Render finished successfully | [src/store/app.ts:11]() |
| `Failed` | 6 | Error occurred during pipeline | [src/store/app.ts:12]() |

The state is updated using `appStore.updateRenderStatus()` ([src/store/app.ts:76-78]()) and can be read from `appStore.renderStatus` ([src/store/app.ts:72]()).

**Sources:** [src/store/app.ts:5-13](), [src/store/app.ts:72-78]()

## Pipeline Execution Flow

The `handleRenderVideo()` function ([src/views/Home/index.vue:53-196]()) implements the complete orchestration logic. It executes four sequential stages, with validation gates between each stage to ensure proper flow control.

### Sequential Pipeline Stages

```mermaid
sequenceDiagram
    participant User
    participant handleRenderVideo
    participant appStore
    participant TextGenerateInstance
    participant TtsControlInstance
    participant VideoManageInstance
    participant IPC
    participant FFmpeg
    
    User->>handleRenderVideo: "Click Render Button"
    
    rect rgb(245, 245, 245)
    Note over handleRenderVideo,appStore: "Validation Phase"
    handleRenderVideo->>handleRenderVideo: "Validate outputFileName"
    handleRenderVideo->>handleRenderVideo: "Validate outputPath"
    handleRenderVideo->>handleRenderVideo: "Validate outputSize"
    handleRenderVideo->>handleRenderVideo: "Load random BGM from bgmPath"
    end
    
    rect rgb(245, 245, 245)
    Note over handleRenderVideo,TextGenerateInstance: "Stage 1: GenerateText"
    handleRenderVideo->>appStore: "updateRenderStatus(GenerateText)"
    handleRenderVideo->>TextGenerateInstance: "getCurrentOutputText() or handleGenerate()"
    TextGenerateInstance-->>handleRenderVideo: "Generated text"
    handleRenderVideo->>handleRenderVideo: "Check if status still GenerateText"
    end
    
    rect rgb(245, 245, 245)
    Note over handleRenderVideo,TtsControlInstance: "Stage 2: SynthesizedSpeech"
    handleRenderVideo->>appStore: "updateRenderStatus(SynthesizedSpeech)"
    handleRenderVideo->>TtsControlInstance: "synthesizedSpeechToFile({text, withCaption})"
    TtsControlInstance-->>handleRenderVideo: "{duration, path}"
    handleRenderVideo->>handleRenderVideo: "Validate duration > 0"
    handleRenderVideo->>handleRenderVideo: "Check if status still SynthesizedSpeech"
    end
    
    rect rgb(245, 245, 245)
    Note over handleRenderVideo,VideoManageInstance: "Stage 3: SegmentVideo"
    handleRenderVideo->>appStore: "updateRenderStatus(SegmentVideo)"
    handleRenderVideo->>VideoManageInstance: "getVideoSegments({duration})"
    VideoManageInstance-->>handleRenderVideo: "videoSegments"
    handleRenderVideo->>handleRenderVideo: "Wait 1-3s (random delay)"
    handleRenderVideo->>handleRenderVideo: "Check if status still SegmentVideo"
    end
    
    rect rgb(245, 245, 245)
    Note over handleRenderVideo,FFmpeg: "Stage 4: Rendering"
    handleRenderVideo->>appStore: "updateRenderStatus(Rendering)"
    handleRenderVideo->>IPC: "renderVideo({videoSegments, audioFiles, outputSize, outputPath})"
    IPC->>FFmpeg: "Execute FFmpeg command"
    FFmpeg-->>IPC: "Progress callbacks"
    IPC-->>handleRenderVideo: "Completion"
    handleRenderVideo->>appStore: "updateRenderStatus(Completed)"
    end
    
    alt "Auto-batch enabled"
        handleRenderVideo->>TextGenerateInstance: "clearOutputText()"
        handleRenderVideo->>handleRenderVideo: "Recursive call"
    end
```

**Sources:** [src/views/Home/index.vue:53-196]()

### Stage Gating and Flow Control

Each stage transition includes a status check to ensure the pipeline hasn't been cancelled:

| Gate Location | Check Logic | Purpose |
|---------------|-------------|---------|
| After GenerateText | `if (appStore.renderStatus !== RenderStatus.GenerateText) return` | [src/views/Home/index.vue:113-115]() |
| After SynthesizedSpeech | `if (appStore.renderStatus !== RenderStatus.SynthesizedSpeech) return` | [src/views/Home/index.vue:130-132]() |
| After SegmentVideo | `if (appStore.renderStatus !== RenderStatus.SegmentVideo) return` | [src/views/Home/index.vue:141-143]() |

These gates prevent race conditions when users cancel mid-pipeline, ensuring the workflow stops cleanly without executing subsequent stages.

**Sources:** [src/views/Home/index.vue:104-144]()

### Pre-Render Validation

Before initiating the pipeline, the orchestrator validates critical render configuration:

```mermaid
flowchart TD
    Start["handleRenderVideo() called"] --> CheckFileName{"outputFileName set?"}
    CheckFileName -->|No| ToastWarn1["Toast warning: outputFileNameRequired"]
    CheckFileName -->|Yes| CheckPath{"outputPath set?"}
    CheckPath -->|No| ToastWarn2["Toast warning: outputPathRequired"]
    CheckPath -->|Yes| CheckSize{"outputSize.width && height?"}
    CheckSize -->|No| ToastWarn3["Toast warning: outputSizeRequired"]
    CheckSize -->|Yes| LoadBGM["Load random BGM from bgmPath"]
    LoadBGM --> BeginPipeline["Begin Stage 1: GenerateText"]
    
    ToastWarn1 --> Abort["Return early"]
    ToastWarn2 --> Abort
    ToastWarn3 --> Abort
```

The BGM loading step ([src/views/Home/index.vue:67-102]()) queries the configured background music folder, filters for `.mp3` files, and randomly selects one using `random.choice()`. If the folder is empty or inaccessible, the pipeline continues without background music.

**Sources:** [src/views/Home/index.vue:53-102]()

## Cancellation Mechanism

The `handleCancelRender()` function ([src/views/Home/index.vue:197-219]()) provides immediate pipeline termination capability. It examines the current `renderStatus` and invokes the appropriate cancellation handler for each stage.

### Cancellation Dispatch Logic

```mermaid
flowchart TD
    CancelClick["User clicks Cancel Button"] --> HandleCancel["handleCancelRender()"]
    HandleCancel --> Switch{"Switch on appStore.renderStatus"}
    
    Switch -->|GenerateText| StopText["TextGenerateInstance.handleStopGenerate()"]
    Switch -->|SynthesizedSpeech| NoOp1["No action (TTS completes quickly)"]
    Switch -->|SegmentVideo| NoOp2["No action (sync operation)"]
    Switch -->|Rendering| CancelFFmpeg["window.ipcRenderer.send('cancel-render-video')"]
    Switch -->|Other| Default["No action"]
    
    StopText --> UpdateStatus["appStore.updateRenderStatus(None)"]
    NoOp1 --> UpdateStatus
    NoOp2 --> UpdateStatus
    CancelFFmpeg --> UpdateStatus
    Default --> UpdateStatus
    
    UpdateStatus --> ToastInfo["toast.info('canceled')"]
```

**Sources:** [src/views/Home/index.vue:197-219]()

### Stage-Specific Cancellation

| Stage | Cancellation Method | Implementation |
|-------|---------------------|----------------|
| `GenerateText` | Abort LLM stream | Calls `TextGenerateInstance.handleStopGenerate()` ([src/views/Home/index.vue:201]()) |
| `SynthesizedSpeech` | No-op | TTS synthesis typically completes quickly ([src/views/Home/index.vue:204-205]()) |
| `SegmentVideo` | No-op | Synchronous operation, no cancellation needed ([src/views/Home/index.vue:207-208]()) |
| `Rendering` | Abort FFmpeg | Sends IPC message `cancel-render-video` ([src/views/Home/index.vue:211]()) |

After invoking the stage-specific cancellation, the status is reset to `RenderStatus.None` ([src/views/Home/index.vue:217]()) and a toast notification is displayed ([src/views/Home/index.vue:218]()).

**Sources:** [src/views/Home/index.vue:197-219]()

## Error Handling and User Feedback

The orchestrator implements comprehensive error handling with detailed user notifications. All errors are caught in the try-catch block wrapping the pipeline execution ([src/views/Home/index.vue:170-195]()).

### Error Handling Strategy

```mermaid
flowchart TD
    PipelineError["Exception thrown in pipeline"] --> CatchBlock["catch (error: any) block"]
    CatchBlock --> CheckStatus{"renderStatus === None?"}
    CheckStatus -->|Yes| Return["Early return (already cancelled)"]
    CheckStatus -->|No| ExtractMsg["Extract error message from error object"]
    
    ExtractMsg --> CreateToast["Create ActionToastEmbed component"]
    CreateToast --> ToastDisplay["toast.error() with custom component"]
    ToastDisplay --> UpdateFailed["appStore.updateRenderStatus(Failed)"]
    
    ToastDisplay --> UserAction{"User clicks 'Copy Error'"}
    UserAction --> CopyClipboard["navigator.clipboard.writeText()"]
    CopyClipboard --> SuccessToast["toast.success('copySuccess')"]
```

**Sources:** [src/views/Home/index.vue:170-195]()

### Error Message Extraction

The error handler attempts to extract meaningful error messages from multiple possible error structures:

```
errorMessage = error?.error?.message || error?.message || error
```

This pattern handles errors from:
- IPC responses (nested `error.error.message`)
- Standard Error objects (`error.message`)
- Direct string errors

The extracted message is displayed in the `ActionToastEmbed` component ([src/views/Home/index.vue:178-191]()), which provides a "Copy Error Detail" button for debugging.

**Sources:** [src/views/Home/index.vue:173](), [src/views/Home/index.vue:80-100]() (BGM error), [src/views/Home/index.vue:178-191]() (render error)

### Toast Notification Categories

| Notification Type | Usage | Example Message Key |
|-------------------|-------|---------------------|
| `toast.warning()` | Validation failures | `features.render.errors.outputFileNameRequired` |
| `toast.error()` | Pipeline errors | `features.render.errors.failed` |
| `toast.success()` | Successful completion | `features.render.success.succeeded` |
| `toast.info()` | Informational messages | `features.render.info.batchNext` |

All toast messages use i18n translation keys via the `t()` function from `useTranslation()` ([src/views/Home/index.vue:47]()).

**Sources:** [src/views/Home/index.vue:39-47](), [src/views/Home/index.vue:55-65](), [src/views/Home/index.vue:162-218]()

## Component Exposure and External Interface

The `TextGenerate` component exposes four key methods through `defineExpose()` for integration with parent components:

- `handleGenerate()`: Initiates text generation
- `handleStopGenerate()`: Cancels ongoing generation  
- `getCurrentOutputText()`: Returns current generated text
- `clearOutputText()`: Resets the output text field

This interface allows the parent `Home` component to control the text generation pipeline programmatically as part of the larger video creation workflow.

**Sources:** [src/views/Home/components/text-generate.vue:221](), [src/views/Home/index.vue:47-49]()

---

# Page: LLM Text Generation

# LLM Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/views/Home/components/TextGenerate.vue](src/views/Home/components/TextGenerate.vue)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

This document describes the LLM text generation subsystem, which implements the first stage of the video generation pipeline. The system provides an interface to OpenAI-compatible API endpoints for generating video scripts from user prompts. It handles configuration management, streaming text generation, connection testing, and error recovery.

For information about how this component integrates into the overall pipeline orchestration, see [Pipeline Overview and Orchestration](#3.1). For subsequent pipeline stages, refer to [Speech Synthesis Integration](#3.3).

---

## Component Architecture

The LLM text generation system is implemented primarily in the `TextGenerate` component, which serves as both a UI interface and an API client. The component manages its own output state while reading prompt and configuration data from the Pinia store.

```mermaid
graph TB
    subgraph "Renderer Process"
        HomeView["Home View<br/>(index.vue)"]
        TextGenerateComp["TextGenerate Component<br/>(TextGenerate.vue)"]
        AppStore["useAppStore<br/>(Pinia)"]
        
        subgraph "TextGenerate Internal State"
            OutputText["outputText<br/>(ref)"]
            IsGenerating["isGenerating<br/>(ref)"]
            AbortController["abortController<br/>(ref)"]
            ConfigDialog["config<br/>(ref)"]
        end
        
        subgraph "TextGenerate UI Elements"
            PromptTextarea["Prompt Textarea<br/>(v-textarea)"]
            OutputTextarea["Output Textarea<br/>(v-textarea)"]
            GenerateBtn["Generate/Stop Button"]
            ConfigBtn["Config Button"]
            ConfigDialogUI["Config Dialog<br/>(v-dialog)"]
        end
        
        HomeView -->|"ref: TextGenerateInstance"| TextGenerateComp
        TextGenerateComp -->|"reads prompt"| AppStore
        TextGenerateComp -->|"reads llmConfig"| AppStore
        
        TextGenerateComp --> PromptTextarea
        TextGenerateComp --> OutputTextarea
        TextGenerateComp --> GenerateBtn
        TextGenerateComp --> ConfigBtn
        
        ConfigBtn --> ConfigDialogUI
        ConfigDialogUI --> ConfigDialog
        ConfigDialog -->|"updateLLMConfig()"| AppStore
        
        GenerateBtn -->|"handleGenerate()"| OutputText
        GenerateBtn -->|"handleStopGenerate()"| AbortController
        
        HomeView -->|"getCurrentOutputText()"| OutputText
        HomeView -->|"clearOutputText()"| OutputText
    end
    
    subgraph "External Dependencies"
        OpenAISDK["@ai-sdk/openai<br/>createOpenAI()"]
        AISDK["ai<br/>streamText(), generateText()"]
        LLMAPI["OpenAI-Compatible API<br/>(External Service)"]
        
        TextGenerateComp -->|"creates client"| OpenAISDK
        TextGenerateComp -->|"streams/generates"| AISDK
        AISDK -.->|"HTTP requests"| LLMAPI
        LLMAPI -.->|"streamed tokens"| AISDK
    end
    
    style TextGenerateComp fill:#e3f2fd
    style HomeView fill:#fff9c4
    style AppStore fill:#f3e5f5
```

**Sources:** [src/views/Home/components/TextGenerate.vue:1-274](), [src/views/Home/index.vue:9-12,50-52,106-109]()

---

## Configuration Management

The LLM configuration is stored in the Pinia store and persisted to SQLite. The `TextGenerate` component provides a dialog interface for modifying these settings.

### Configuration Structure

The `appStore.llmConfig` object contains three required fields:

| Field | Type | Purpose |
|-------|------|---------|
| `modelName` | string | Model identifier (e.g., "gpt-3.5-turbo", "claude-3-opus") |
| `apiUrl` | string | Base URL for the OpenAI-compatible endpoint |
| `apiKey` | string | Authentication key for API access |

### Configuration Dialog Flow

```mermaid
sequenceDiagram
    participant User
    participant ConfigBtn as "Config Button"
    participant Dialog as "v-dialog"
    participant LocalConfig as "config (ref)"
    participant AppStore as "useAppStore"
    participant SQLite as "SQLite DB"
    
    User->>ConfigBtn: Click
    ConfigBtn->>Dialog: Open (configDialogShow=true)
    Note over LocalConfig: Clone from appStore.llmConfig
    
    User->>Dialog: Edit fields
    Dialog->>LocalConfig: Update values
    
    alt User clicks Test
        User->>Dialog: Click Test
        Dialog->>LocalConfig: Read config
        LocalConfig->>OpenAI: generateText("Hello")
        OpenAI-->>Dialog: Response
        Dialog-->>User: Show success/error toast
    end
    
    alt User clicks Save
        User->>Dialog: Click Save
        Dialog->>AppStore: updateLLMConfig(config.value)
        AppStore->>SQLite: Persist via IPC
        Dialog->>Dialog: Close (configDialogShow=false)
    end
    
    alt User clicks Close
        User->>Dialog: Click Close
        Dialog->>Dialog: Close without saving
        Dialog->>LocalConfig: Reset to appStore.llmConfig
    end
```

**Sources:** [src/views/Home/components/TextGenerate.vue:35-93,199-212]()

---

## Text Generation Process

### Streaming Generation

The component uses the `streamText` function from the `ai` package to implement real-time text streaming. This provides incremental output as the LLM generates tokens.

```mermaid
graph LR
    subgraph "Initialization"
        Start["handleGenerate() called"]
        ValidatePrompt["Validate prompt exists"]
        CreateClient["createOpenAI(baseURL, apiKey)"]
        CreateAbort["new AbortController()"]
        ClearOutput["outputText.value = ''"]
        SetFlag["isGenerating.value = true"]
    end
    
    subgraph "Streaming Loop"
        CallStreamText["streamText(model, prompt, abortSignal)"]
        IterateStream["for await textPart in textStream"]
        AppendToken["outputText.value += textPart"]
    end
    
    subgraph "Completion"
        ReturnOutput["return outputText.value"]
        ResetFlag["isGenerating.value = false"]
        NullAbort["abortController.value = null"]
    end
    
    subgraph "Error Handling"
        CheckAbort["error.name === 'AbortError'?"]
        ShowToast["Display ActionToastEmbed"]
        ThrowError["throw error"]
    end
    
    Start --> ValidatePrompt
    ValidatePrompt -->|"no prompt"| ThrowError
    ValidatePrompt -->|"valid"| CreateClient
    CreateClient --> CreateAbort
    CreateAbort --> ClearOutput
    ClearOutput --> SetFlag
    SetFlag --> CallStreamText
    
    CallStreamText --> IterateStream
    IterateStream --> AppendToken
    AppendToken --> IterateStream
    IterateStream -->|"complete"| ReturnOutput
    
    CallStreamText -->|"error"| CheckAbort
    CheckAbort -->|"abort"| ResetFlag
    CheckAbort -->|"real error"| ShowToast
    ShowToast --> ThrowError
    
    ReturnOutput --> ResetFlag
    ResetFlag --> NullAbort
```

**Sources:** [src/views/Home/components/TextGenerate.vue:131-192]()

### Implementation Details

The `handleGenerate` method at [src/views/Home/components/TextGenerate.vue:131-192]() implements the following key behaviors:

1. **Prompt Validation**: Checks `appStore.prompt` is non-empty
2. **Client Initialization**: Creates OpenAI client with stored configuration
3. **Abort Control**: Instantiates `AbortController` for cancellation support
4. **State Reset**: Clears previous output and sets `isGenerating` flag
5. **Streaming**: Iterates over `result.textStream` asynchronously
6. **Token Accumulation**: Appends each `textPart` to `outputText.value`
7. **Error Handling**: Distinguishes `AbortError` from API errors
8. **Cleanup**: Resets flags and abort controller in finally block

### Cancellation Mechanism

User-initiated cancellation is handled through the abort signal pattern:

```mermaid
sequenceDiagram
    participant User
    participant GenerateBtn as "Generate Button"
    participant StopBtn as "Stop Button"
    participant Component as "TextGenerate"
    participant AbortCtrl as "AbortController"
    participant StreamAPI as "streamText()"
    
    User->>GenerateBtn: Click Generate
    GenerateBtn->>Component: handleGenerate()
    Component->>AbortCtrl: new AbortController()
    Component->>StreamAPI: streamText({abortSignal})
    Note over Component,GenerateBtn: isGenerating = true<br/>Button switches to Stop
    
    StreamAPI-->>Component: textPart 1
    StreamAPI-->>Component: textPart 2
    
    User->>StopBtn: Click Stop
    StopBtn->>Component: handleStopGenerate()
    Component->>AbortCtrl: abort()
    AbortCtrl->>StreamAPI: Signal abort
    StreamAPI-->>Component: throw AbortError
    Component->>Component: Catch in error handler
    Note over Component: Check error.name === 'AbortError'<br/>Skip toast notification
```

**Sources:** [src/views/Home/components/TextGenerate.vue:193-197,141-142,153,162]()

---

## Connection Testing

The component provides a test function to verify API connectivity before attempting full text generation. This uses the non-streaming `generateText` function for a simple request.

### Test Flow

The `handleTestConfig` method at [src/views/Home/components/TextGenerate.vue:221-257]() performs the following:

1. Sets `testStatus.value = TestStatusEnum.LOADING`
2. Creates temporary OpenAI client with dialog config values
3. Calls `generateText({ model, prompt: "Hello" })`
4. On success: Sets status to `SUCCESS`, shows success toast
5. On error: Sets status to `ERROR`, displays error toast with detail

```mermaid
graph TB
    TestBtn["Test Button Clicked"]
    SetLoading["testStatus = LOADING"]
    CreateClient["createOpenAI(config.value)"]
    CallAPI["generateText(model, 'Hello')"]
    
    CheckResult{"API Response"}
    SetSuccess["testStatus = SUCCESS"]
    ShowSuccessToast["toast.success(connectionSucceeded)"]
    
    SetError["testStatus = ERROR"]
    ShowErrorToast["ActionToastEmbed with error detail"]
    
    TestBtn --> SetLoading
    SetLoading --> CreateClient
    CreateClient --> CallAPI
    CallAPI --> CheckResult
    
    CheckResult -->|"success"| SetSuccess
    SetSuccess --> ShowSuccessToast
    
    CheckResult -->|"error"| SetError
    SetError --> ShowErrorToast
```

**Sources:** [src/views/Home/components/TextGenerate.vue:221-257]()

---

## Pipeline Integration

The `TextGenerate` component is orchestrated by the Home view during the video generation pipeline. The orchestrator interacts with the component through exposed methods.

### Exposed API

The component exposes four methods via `defineExpose` at [src/views/Home/components/TextGenerate.vue:268]():

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `handleGenerate(options?)` | `Promise<string>` | Generates text from prompt, returns result |
| `handleStopGenerate()` | `void` | Aborts ongoing generation |
| `getCurrentOutputText()` | `string` | Returns current output without regenerating |
| `clearOutputText()` | `void` | Clears output text for next batch |

### Orchestration Pattern

```mermaid
sequenceDiagram
    participant HomeView as "Home View<br/>(Orchestrator)"
    participant TextGen as "TextGenerateInstance"
    participant AppStore as "useAppStore"
    
    Note over HomeView: User clicks Render Video
    HomeView->>AppStore: updateRenderStatus(GenerateText)
    
    alt Output text already exists
        HomeView->>TextGen: getCurrentOutputText()
        TextGen-->>HomeView: return outputText.value
    else Need to generate
        HomeView->>TextGen: handleGenerate()
        TextGen->>TextGen: streamText() loop
        TextGen-->>HomeView: return outputText.value
    end
    
    HomeView->>HomeView: Continue to TTS stage
    
    Note over HomeView: After video completion<br/>in auto-batch mode
    HomeView->>TextGen: clearOutputText()
    TextGen->>TextGen: outputText.value = ''
    HomeView->>HomeView: Restart pipeline
```

**Sources:** [src/views/Home/index.vue:106-109,167-168]()

The Home view logic at [src/views/Home/index.vue:106-109]() uses a short-circuit pattern:

```typescript
const text = 
  TextGenerateInstance.value?.getCurrentOutputText() ||
  (await TextGenerateInstance.value?.handleGenerate())!
```

This optimizes the pipeline by reusing existing output text if available, only calling the API when necessary.

---

## Error Handling

The component implements comprehensive error handling with user-friendly feedback through the `ActionToastEmbed` component.

### Error Types

| Error Scenario | Handling |
|----------------|----------|
| Empty prompt | Throws error with localized message, shows warning toast |
| API connection failure | Catches error, displays detailed toast with copy button |
| Streaming error | Checks for AbortError, only shows toast for real errors |
| AbortError | Silently caught, no user notification |

### Error Display Pattern

Both generation and testing errors use a consistent pattern at [src/views/Home/components/TextGenerate.vue:164-185,236-255]():

```typescript
toast.error({
  component: {
    render: () =>
      h(ActionToastEmbed, {
        message: t('features.llm.errors.generateFailed'),
        detail: String(errorMessage),
        actionText: t('common.buttons.copyErrorDetail'),
        onActionTirgger: () => {
          navigator.clipboard.writeText(
            JSON.stringify({
              message: t('features.llm.errors.generateFailed'),
              detail: String(errorMessage),
            }),
          )
          toast.success(t('common.messages.success.copySuccess'))
        },
      }),
  },
})
```

This provides:
- Localized error message
- Detailed error information
- Copy-to-clipboard functionality for debugging
- Confirmation toast after copy action

**Sources:** [src/views/Home/components/TextGenerate.vue:159-187,232-256]()

---

## State Management

### Component State

The component maintains several reactive refs for local state:

| Ref | Type | Purpose |
|-----|------|---------|
| `outputText` | `Ref<string>` | Current generated text output |
| `isGenerating` | `Ref<boolean>` | Flag indicating active generation |
| `abortController` | `Ref<AbortController \| null>` | Control object for cancellation |
| `config` | `Ref<LLMConfig>` | Local copy of config for dialog editing |
| `configDialogShow` | `Ref<boolean>` | Dialog visibility state |
| `testStatus` | `Ref<TestStatusEnum \| undefined>` | Connection test status |

### Store Integration

The component reads from and writes to the Pinia store:

**Read Operations:**
- `appStore.prompt` - User's text prompt [src/views/Home/components/TextGenerate.vue:7,149]()
- `appStore.llmConfig` - API configuration [src/views/Home/components/TextGenerate.vue:138-139,146,200]()

**Write Operations:**
- `appStore.updateLLMConfig(config.value)` - Persists config changes [src/views/Home/components/TextGenerate.vue:210]()

The store handles persistence to SQLite automatically through its actions.

**Sources:** [src/views/Home/components/TextGenerate.vue:111,128-130,200-201]()

---

## UI Component Structure

The component uses Vuetify's form components with a two-section layout:

### Layout Structure

```mermaid
graph TB
    Root["div.w-full.h-full"]
    Form["v-form (disabled prop)"]
    
    subgraph "Top Section - Input"
        InputSheet["v-sheet.h-200px"]
        PromptArea["v-textarea (appStore.prompt)"]
        ButtonCol["div.flex-col"]
        GenerateStopBtn["v-btn (conditional)"]
        ConfigBtn["v-btn (Config)"]
        ConfigDialog["v-dialog (persistent)"]
    end
    
    subgraph "Bottom Section - Output"
        OutputSheet["v-sheet.flex-1"]
        OutputArea["v-textarea (outputText)"]
    end
    
    Root --> Form
    Form --> InputSheet
    Form --> OutputSheet
    
    InputSheet --> PromptArea
    InputSheet --> ButtonCol
    ButtonCol --> GenerateStopBtn
    ButtonCol --> ConfigBtn
    ConfigBtn --> ConfigDialog
    
    OutputSheet --> OutputArea
```

**Sources:** [src/views/Home/components/TextGenerate.vue:2-107]()

### Disabled State Propagation

The component accepts a `disabled` prop that cascades to all interactive elements:
- Entire `v-form` disabled state [src/views/Home/components/TextGenerate.vue:3]()
- Generate/Stop button disabled state [src/views/Home/components/TextGenerate.vue:19,29]()
- Config button disabled state [src/views/Home/components/TextGenerate.vue:37]()

The Home view sets this prop based on render status: `disabled={appStore.renderStatus === RenderStatus.GenerateText}` [src/views/Home/index.vue:11]()

---

## Dependencies

The LLM text generation system relies on the following external packages:

| Package | Version | Purpose |
|---------|---------|---------|
| `@ai-sdk/openai` | - | OpenAI client factory |
| `ai` | - | Streaming text generation utilities |
| `vue-toastification` | - | Toast notification system |
| `i18next-vue` | - | Internationalization |

**Sources:** [src/views/Home/components/TextGenerate.vue:113-117]()

---

# Page: Speech Synthesis Integration

# Speech Synthesis Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/tts/index.ts](electron/tts/index.ts)
- [src/views/Home/components/TtsControl.vue](src/views/Home/components/TtsControl.vue)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

This document covers the speech synthesis integration system that converts generated text scripts into spoken audio using Microsoft's EdgeTTS service. The system handles voice selection, audio synthesis, caption file generation, and temporary file management. This module represents Stage 2 of the video generation pipeline. For pipeline orchestration details, see page 3.1. For the rendering stage that consumes TTS output, see page 3.5. For the Vue.js renderer process architecture, see page 2.3.

## Architecture Overview

The speech synthesis system follows Electron's IPC architecture with clear separation between renderer and main processes. The `TtsControl.vue` component provides the UI, the `electron/tts/index.ts` module handles synthesis operations in the main process, and the `EdgeTTS` class interfaces with Microsoft's service.

**Speech Synthesis Architecture**
```mermaid
graph TB
    subgraph "Renderer Process"
        TtsControlVue["TtsControl.vue<br/>Component"]
        HomeView["Home/index.vue<br/>Orchestrator"]
        useAppStore["useAppStore<br/>Pinia Store"]
    end
    
    subgraph "IPC Bridge"
        IPCChannel1["edgeTtsGetVoiceList"]
        IPCChannel2["edgeTtsSynthesizeToBase64"]
        IPCChannel3["edgeTtsSynthesizeToFile"]
    end
    
    subgraph "Main Process"
        TtsIndexTs["electron/tts/index.ts<br/>Service Module"]
        EdgeTTSClass["EdgeTTS Class<br/>../lib/edge-tts"]
    end
    
    subgraph "External"
        EdgeTTSService["Microsoft EdgeTTS<br/>WebSocket/REST API"]
    end
    
    subgraph "File System"
        TempMp3["temp-tts-voice-{timestamp}.mp3"]
        TempSrt["temp-tts-voice-{timestamp}.srt"]
    end
    
    TtsControlVue --> useAppStore
    TtsControlVue --> IPCChannel1
    TtsControlVue --> IPCChannel2
    HomeView --> TtsControlVue
    HomeView --> IPCChannel3
    
    IPCChannel1 --> TtsIndexTs
    IPCChannel2 --> TtsIndexTs
    IPCChannel3 --> TtsIndexTs
    
    TtsIndexTs --> EdgeTTSClass
    EdgeTTSClass --> EdgeTTSService
    TtsIndexTs --> TempMp3
    TtsIndexTs --> TempSrt
    
    useAppStore -.->|"persists config"| SQLiteDB[("SQLite Database")]
```

Sources: [electron/tts/index.ts:1-74](), [src/views/Home/components/TtsControl.vue:1-217](), [src/views/Home/index.vue:21-24,111-126]()

## TTS Service Module

The `electron/tts/index.ts` module serves as the main process service layer, providing IPC-accessible functions for speech synthesis operations. It manages the `EdgeTTS` instance, handles temporary file operations, and provides simplified interfaces for the renderer process.

### Service Functions

| Function | Parameters | Return Type | Purpose |
|----------|------------|-------------|---------|
| `edgeTtsGetVoiceList()` | None | `EdgeTTSVoice[]` | Retrieves available voices from EdgeTTS |
| `edgeTtsSynthesizeToBase64()` | `EdgeTtsSynthesizeCommonParams` | `string` | Generates base64-encoded audio for preview |
| `edgeTtsSynthesizeToFile()` | `EdgeTtsSynthesizeToFileParams` | `EdgeTtsSynthesizeToFileResult` | Generates MP3 file with optional SRT captions |
| `getTempTtsVoiceFilePath()` | None | `string` | Returns temporary file path for current session |
| `clearCurrentTtsFiles()` | None | `void` | Removes temporary audio and caption files |

Sources: [electron/tts/index.ts:16-73]()

### EdgeTTS Instance

The module maintains a singleton `EdgeTTS` instance initialized at startup:

```typescript
const edgeTts = new EdgeTTS()
const setupTime = new Date().getTime()
```

The `setupTime` timestamp ensures unique temporary file names across application sessions, preventing conflicts if multiple instances run concurrently.

Sources: [electron/tts/index.ts:13-14]()

### Voice List Retrieval

The `edgeTtsGetVoiceList()` function provides access to available TTS voices:

```mermaid
sequenceDiagram
    participant TtsControl as "TtsControl.vue"
    participant IPC as "IPC Bridge"
    participant TtsService as "electron/tts/index.ts"
    participant EdgeTTS as "EdgeTTS Instance"
    participant API as "EdgeTTS API"
    
    TtsControl->>IPC: edgeTtsGetVoiceList()
    IPC->>TtsService: edgeTtsGetVoiceList()
    TtsService->>EdgeTTS: getVoices()
    EdgeTTS->>API: GET /voices/list
    API-->>EdgeTTS: Voice metadata array
    EdgeTTS-->>TtsService: EdgeTTSVoice[]
    TtsService-->>IPC: Voice list
    IPC-->>TtsControl: appStore.originalVoicesList
```

The voice list contains metadata including `Name`, `ShortName`, `FriendlyName`, `Gender`, and language information. The `TtsControl` component filters this list based on user-selected language and gender preferences.

Sources: [electron/tts/index.ts:35-37](), [src/views/Home/components/TtsControl.vue:157-184]()

### Synthesis Operations

The module provides two synthesis modes: base64 encoding for preview and file output for production.

#### Base64 Synthesis

The `edgeTtsSynthesizeToBase64()` function generates in-memory audio for the "Try Listen" feature:

```typescript
export async function edgeTtsSynthesizeToBase64(params: EdgeTtsSynthesizeCommonParams) {
  const { text, voice, options } = params
  const result = await edgeTts.synthesize(text, voice, options)
  return result.toBase64()
}
```

This returns a base64-encoded MP3 string that can be played directly in the browser using an HTML5 `Audio` element without touching the file system.

Sources: [electron/tts/index.ts:39-43]()

#### File Synthesis

The `edgeTtsSynthesizeToFile()` function generates MP3 files and optional SRT caption files:

**File Synthesis Pipeline**
```mermaid
graph TB
    Input["edgeTtsSynthesizeToFile(params)"]
    Synthesize["edgeTts.synthesize(text, voice, options)"]
    CheckOutput{"outputPath<br/>specified?"}
    UseTemp["getTempTtsVoiceFilePath()"]
    UseCustom["params.outputPath"]
    WriteAudio["result.toFile(outputPath)"]
    CheckCaption{"withCaption<br/>= true?"}
    GenSrt["result.getCaptionSrtString()"]
    WriteSrt["fs.writeFileSync(srtPath, srtString)"]
    GetMetadata["parseBuffer(result.getBuffer())"]
    Return["Return {duration}"]
    
    Input --> Synthesize
    Synthesize --> CheckOutput
    CheckOutput -->|No| UseTemp
    CheckOutput -->|Yes| UseCustom
    UseTemp --> WriteAudio
    UseCustom --> WriteAudio
    WriteAudio --> CheckCaption
    CheckCaption -->|Yes| GenSrt
    CheckCaption -->|No| GetMetadata
    GenSrt --> WriteSrt
    WriteSrt --> GetMetadata
    GetMetadata --> Return
```

The function returns an `EdgeTtsSynthesizeToFileResult` object containing the `duration` field (in seconds), extracted from MP3 metadata using the `music-metadata` library.

Sources: [electron/tts/index.ts:45-73]()

### Temporary File Management

The module manages temporary files with automatic cleanup to prevent disk space accumulation.

**Temporary File Lifecycle**
```mermaid
graph TB
    AppStart["Application Startup"]
    CreateTimestamp["setupTime = Date.now()"]
    GenerateFile["edgeTtsSynthesizeToFile()"]
    TempPath["getTempTtsVoiceFilePath()"]
    Mp3File["temp-tts-voice-{setupTime}.mp3"]
    SrtFile["temp-tts-voice-{setupTime}.srt"]
    BeforeQuit["app.on('before-quit')"]
    ClearFiles["clearCurrentTtsFiles()"]
    UnlinkMp3["fs.unlinkSync(mp3)"]
    UnlinkSrt["fs.unlinkSync(srt)"]
    
    AppStart --> CreateTimestamp
    GenerateFile --> TempPath
    TempPath --> Mp3File
    TempPath --> SrtFile
    BeforeQuit --> ClearFiles
    ClearFiles --> UnlinkMp3
    ClearFiles --> UnlinkSrt
```

The `setupTime` timestamp ensures unique filenames across sessions. Temporary files are stored in the system temp directory via `getAppTempPath()` and are deleted when the application quits.

Sources: [electron/tts/index.ts:14-33]()

## TtsControl Component

The `TtsControl.vue` component provides the user interface for configuring speech synthesis parameters and testing voice output. The component is disabled during synthesis operations via the `disabled` prop bound to `RenderStatus.SynthesizedSpeech`.

### Component Configuration Fields

| UI Element | Store Binding | Data Type | Purpose |
|------------|---------------|-----------|---------|
| Language Combobox | `appStore.language` | `string` | Selects synthesis language (e.g., "Chinese", "English") |
| Gender Select | `appStore.gender` | `"Male" \| "Female"` | Filters voices by gender |
| Voice Select | `appStore.voice` | `EdgeTTSVoice` | Selects specific voice model |
| Speed Select | `appStore.speed` | `-30 \| 0 \| 30` | Controls speech rate (slow/medium/fast) |
| Try Text Field | `appStore.tryListeningText` | `string` | Text input for preview synthesis |

All configuration values are persisted in the Pinia store and synchronized to SQLite for cross-session persistence.

Sources: [src/views/Home/components/TtsControl.vue:5-43]()

### Voice Filtering Logic

The component implements a cascading filter system where language and gender selections constrain available voice options:

**Voice Selection Flow**
```mermaid
graph TD
    Mount["onMounted()"]
    FetchVoices["fetchVoices()"]
    StoreVoices["appStore.originalVoicesList"]
    
    LanguageChange["Language Changed"]
    GenderChange["Gender Changed"]
    ClearVoice["clearVoice()"]
    
    Compute["filteredVoicesList computed"]
    Filter["Filter by language & gender"]
    VoiceDropdown["v-select options"]
    
    Mount --> FetchVoices
    FetchVoices --> StoreVoices
    
    LanguageChange --> ClearVoice
    GenderChange --> ClearVoice
    ClearVoice -.->|triggers| Compute
    
    StoreVoices --> Compute
    Compute --> Filter
    Filter --> VoiceDropdown
```

The `filteredVoicesList` computed property filters the master voice list:

```typescript
const filteredVoicesList = computed(() => {
  if (!appStore.language || !appStore.gender) return []
  return appStore.originalVoicesList.filter(
    (voice) => voice.FriendlyName.includes(appStore.language!) && voice.Gender === appStore.gender,
  )
})
```

Changing language or gender resets the selected voice via `clearVoice()` to prevent invalid state.

Sources: [src/views/Home/components/TtsControl.vue:131-140](), [src/views/Home/components/TtsControl.vue:11-20]()

### Try Listen Feature

The "Try Listen" button provides immediate audio preview using base64 synthesis:

**Try Listen Execution Flow**
```mermaid
sequenceDiagram
    participant User as "User"
    participant TtsControl as "TtsControl.vue"
    participant Validate as "configValid()"
    participant IPC as "window.electron"
    participant Audio as "HTML5 Audio"
    
    User->>TtsControl: Click Try Listen
    TtsControl->>Validate: Check configuration
    alt Config Invalid
        Validate-->>User: toast.warning()
    else Config Valid
        TtsControl->>IPC: edgeTtsSynthesizeToBase64({text, voice, options})
        IPC-->>TtsControl: base64String
        TtsControl->>Audio: new Audio(data:audio/mp3;base64,...)
        Audio->>Audio: play()
        TtsControl-->>User: toast.info("Playing preview")
    end
```

The `handleTryListening()` function performs validation, synthesis, and playback:

1. **Validation**: Checks that `appStore.voice` and `appStore.tryListeningText` are set
2. **Synthesis**: Calls `window.electron.edgeTtsSynthesizeToBase64()` with current configuration
3. **Playback**: Creates an `Audio` element with data URI and invokes `play()`

Sources: [src/views/Home/components/TtsControl.vue:88-129](), [src/views/Home/components/TtsControl.vue:74-86]()

### Exposed Interface

The component exposes the `synthesizedSpeechToFile()` method via `defineExpose` for use by the parent `Home` orchestrator:

```typescript
const synthesizedSpeechToFile = async (option: { text: string; withCaption?: boolean }) => {
  if (!configValid()) throw new Error(t('features.tts.errors.configInvalid'))
  
  try {
    const result = await window.electron.edgeTtsSynthesizeToFile({
      text: option.text,
      voice: appStore.voice!.ShortName,
      options: { rate: appStore.speed },
      withCaption: option?.withCaption,
    })
    return result
  } catch (error) {
    throw new Error(t('features.tts.errors.synthesisFailed'))
  }
}
```

This method is called during the video generation pipeline to produce the final audio track with synchronized captions.

Sources: [src/views/Home/components/TtsControl.vue:193-212]()

## Audio Processing Pipeline

The synthesis process transforms text input through multiple stages to produce audio files and subtitles.

**Audio Synthesis Pipeline**
```mermaid
graph TB
    TextInput["Input Text"] --> SSML["getSSML()<br/>Generate SSML"]
    VoiceConfig["Voice + Options"] --> SSML
    SSML --> WSConnection["WebSocket Connection<br/>to EdgeTTS"]
    WSConnection --> ConfigMsg["buildTTSConfigMessage()"]
    WSConnection --> SpeechMsg["buildSpeechMessage()"]
    ConfigMsg --> AudioStream["Audio Data Chunks"]
    SpeechMsg --> WordBoundaries["Word Boundary Metadata"]
    AudioStream --> AudioBuffer["Concatenated Audio Buffer"]
    WordBoundaries --> SrtGeneration["getCaptionSrtString()"]
    AudioBuffer --> Mp3File["MP3 Audio File"]
    SrtGeneration --> SrtFile["SRT Subtitle File"]
```

### SSML Generation

Text is converted to Speech Synthesis Markup Language (SSML) with prosody controls:

- **Pitch**: -100 to 100 Hz adjustment
- **Rate**: -100 to 100% speed modification  
- **Volume**: -100 to 100% volume control

The SSML template: [electron/lib/edge-tts.ts:412-418]()

Sources: [electron/lib/edge-tts.ts:407-419](), [electron/lib/edge-tts.ts:334-353]()

### Audio Data Processing

The WebSocket connection receives interleaved audio chunks and metadata:

1. **Audio Chunks**: Identified by `Path:audio\r\n` header [electron/lib/edge-tts.ts:471-481]()
2. **Word Boundaries**: Identified by `Path:audio.metadata\r\n` header [electron/lib/edge-tts.ts:454-467]()
3. **End Signal**: `Path:turn.end` triggers connection close [electron/lib/edge-tts.ts:483-485]()

Sources: [electron/lib/edge-tts.ts:454-486]()

## Subtitle Generation

The system generates SRT subtitle files from word boundary metadata received during synthesis.

### Word Boundary Processing

Each word boundary contains timing and text information:

| Field | Type | Purpose |
|-------|------|---------|
| `Offset` | `number` | Start time in 100-nanosecond units |
| `Duration` | `number` | Word duration in 100-nanosecond units |
| `text.Text` | `string` | The actual word text |
| `text.Length` | `number` | Character length of word |

Sources: [electron/lib/edge-tts.ts:89-97]()

### SRT Generation Algorithm

The subtitle generation logic groups words into caption segments:

**Caption Segmentation Logic**
```mermaid
graph TD
    WordBoundary["Word Boundary Data"] --> CheckLength{"Text Length > 24?"}
    CheckLength -->|Yes| PushSegment["pushSrtNode()"]
    CheckLength -->|No| CheckGap{"Voice Gap > 1s?"}
    CheckGap -->|Yes| PushSegment
    CheckGap -->|No| AddToSegment["Add to Current Segment"]
    PushSegment --> NewSegment["Start New Segment"]
    AddToSegment --> NextWord["Process Next Word"]
    NewSegment --> NextWord
```

The algorithm creates natural subtitle breaks based on:
- **Text Length**: Maximum 24 characters per subtitle
- **Voice Gaps**: Pauses longer than 1 second trigger new subtitles

Sources: [electron/lib/edge-tts.ts:262-302]()

### Time Conversion

Timing values are converted from EdgeTTS format to SRT format:
- **Input**: 100-nanosecond units (Windows FILETIME)
- **Output**: Milliseconds for SRT format
- **Conversion**: `Offset / 10000` [electron/lib/edge-tts.ts:272-273]()

Sources: [electron/lib/edge-tts.ts:272-276]()

---

# Page: Video Asset Management

# Video Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/views/Home/components/VideoManage.vue](src/views/Home/components/VideoManage.vue)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

This page documents the video asset management system responsible for Stage 3 of the video generation pipeline. The system selects, segments, and prepares video clips from a local asset library to match the duration of synthesized speech. It also handles background music (BGM) randomization.

For information about how these assets are rendered into the final video, see [Video Rendering Process](#3.5). For the overall pipeline orchestration, see [Pipeline Overview and Orchestration](#3.1).

---

## System Overview

The asset management system is implemented primarily in the `VideoManage` component, which provides a user interface for folder selection and asset preview, and exposes a `getVideoSegments` method used by the pipeline orchestrator. The system operates on local `.mp4` video files and `.mp3` audio files.

**Key Responsibilities:**
- Asset folder selection and file system scanning
- Video file filtering and metadata extraction
- Random video segment generation with duration matching
- BGM file randomization
- Asset preview and refresh functionality

### Component Architecture

```mermaid
graph TB
    subgraph "Renderer Process"
        HomeView["Home View<br/>(index.vue)"]
        VideoManage["VideoManage Component<br/>(VideoManage.vue)"]
        VideoPreview["VideoAutoPreview Component"]
        AppStore["useAppStore<br/>(Pinia)"]
    end
    
    subgraph "Main Process"
        IPC["IPC Handlers<br/>(electron/ipc.ts)"]
        FileSystem["File System APIs"]
    end
    
    subgraph "Local Storage"
        AssetsFolder["Video Assets Folder<br/>(.mp4 files)"]
        BGMFolder["BGM Folder<br/>(.mp3 files)"]
    end
    
    HomeView -->|"calls getVideoSegments()"| VideoManage
    HomeView -->|"randomizes BGM"| BGMFolder
    VideoManage -->|"stores folder path"| AppStore
    VideoManage -->|"IPC: selectFolder()"| IPC
    VideoManage -->|"IPC: listFilesFromFolder()"| IPC
    VideoManage -->|"renders previews"| VideoPreview
    VideoPreview -->|"extracts metadata"| VideoManage
    IPC --> FileSystem
    FileSystem --> AssetsFolder
    FileSystem --> BGMFolder
```

**Sources:** [src/views/Home/index.vue:1-225](), [src/views/Home/components/VideoManage.vue:1-252]()

---

## Asset Folder Management

### Folder Selection

The system allows users to select a folder containing video assets through a native system dialog. The selected folder path is persisted in the Pinia store under `appStore.videoAssetsFolder`.

| Operation | IPC Channel | Description |
|-----------|-------------|-------------|
| Select Folder | `selectFolder` | Opens native folder picker dialog |
| List Files | `listFilesFromFolder` | Retrieves file list with metadata |

The folder selection logic is implemented in `handleSelectFolder` [src/views/Home/components/VideoManage.vue:87-97]():

```
User clicks "Select" button
  ↓
window.electron.selectFolder() called with current folder as default
  ↓
If folder selected:
  - Update appStore.videoAssetsFolder
  - Call refreshAssets() to scan folder
```

### File Listing and Filtering

After folder selection, the `refreshAssets` function [src/views/Home/components/VideoManage.vue:102-148]() retrieves and filters files:

1. Calls `window.electron.listFilesFromFolder()` with folder path
2. Filters results to only include files ending with `.mp4`
3. Stores filtered list in `videoAssets` reactive array
4. Displays warnings if no `.mp4` files found

**Data Structure:** The system uses `ListFilesFromFolderRecord[]` type, where each record contains:
- `name`: Filename
- `path`: Absolute file path

**Sources:** [src/views/Home/components/VideoManage.vue:100-148]()

---

## Video Preview System

The component displays a grid of video previews using the `VideoAutoPreview` component [src/views/Home/components/VideoManage.vue:29-42](). Each preview automatically extracts video metadata through the `@loaded` event callback.

```mermaid
graph LR
    VideoManage["VideoManage Component"]
    VideoAutoPreview["VideoAutoPreview Component"]
    VideoInfo["videoInfoList: VideoInfo[]"]
    
    VideoManage -->|"renders grid"| VideoAutoPreview
    VideoAutoPreview -->|"@loaded event"| VideoInfo
    VideoInfo -->|"stores duration"| VideoManage
```

The `videoInfoList` array [src/views/Home/components/VideoManage.vue:154]() maintains metadata for each asset:

```typescript
const videoInfoList = ref<VideoInfo[]>([])
```

Each `VideoInfo` object includes the video duration, which is critical for the segmentation algorithm. The preview grid uses a 3-column layout with auto-scrolling [src/views/Home/components/VideoManage.vue:24-43]().

**Sources:** [src/views/Home/components/VideoManage.vue:24-43](), [src/views/Home/components/VideoManage.vue:154]()

---

## Video Segmentation Algorithm

### Algorithm Overview

The `getVideoSegments` method [src/views/Home/components/VideoManage.vue:155-244]() implements a random segment selection algorithm that generates video clips matching a target duration. This method is exposed to the parent component and called during the pipeline execution [src/views/Home/index.vue:134-136]().

```mermaid
flowchart TD
    Start["getVideoSegments(duration)"]
    CheckTotal["Calculate total<br/>assets duration"]
    ValidateMin{"Total duration<br/>> 1 second?"}
    InitLoop["Initialize:<br/>currentTotalDuration = 0<br/>segments = empty"]
    
    CheckComplete{"currentTotalDuration<br/>< target?"}
    CheckAssets{"tempVideoAssets<br/>empty?"}
    ResetAssets["Reset tempVideoAssets<br/>from original list"]
    
    SelectRandom["Select random asset<br/>from tempVideoAssets"]
    GetInfo["Get asset metadata<br/>from videoInfoList"]
    RemoveFromTemp["Remove asset from<br/>tempVideoAssets"]
    
    CheckDuration{"Asset duration<br/>< minSegmentDuration?"}
    AddFull["Add full asset:<br/>timeRange = [0, duration]"]
    
    CalcSegment["Calculate random segment:<br/>2-15 seconds range"]
    HandleOverflow["Adjust if exceeds<br/>target duration"]
    HandleFinal{"Final segment<br/>< 2 seconds?"}
    AdjustFinal["Extend previous segment"]
    
    AddSegment["Add segment:<br/>push videoFile + timeRange"]
    UpdateTotal["Update currentTotalDuration"]
    
    ReturnSegments["Return:<br/>{videoFiles, timeRanges}"]
    ThrowError["Throw: durationInsufficient"]
    
    Start --> CheckTotal
    CheckTotal --> ValidateMin
    ValidateMin -->|No| ThrowError
    ValidateMin -->|Yes| InitLoop
    InitLoop --> CheckComplete
    
    CheckComplete -->|No| ReturnSegments
    CheckComplete -->|Yes| CheckAssets
    CheckAssets -->|Yes| ResetAssets
    ResetAssets --> CheckComplete
    CheckAssets -->|No| SelectRandom
    
    SelectRandom --> GetInfo
    GetInfo --> RemoveFromTemp
    RemoveFromTemp --> CheckDuration
    
    CheckDuration -->|Yes| AddFull
    CheckDuration -->|No| CalcSegment
    CalcSegment --> HandleOverflow
    HandleOverflow --> HandleFinal
    HandleFinal -->|Yes| AdjustFinal
    HandleFinal -->|No| AddSegment
    AdjustFinal --> AddSegment
    AddFull --> UpdateTotal
    AddSegment --> UpdateTotal
    UpdateTotal --> CheckComplete
```

**Sources:** [src/views/Home/components/VideoManage.vue:155-244]()

### Algorithm Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `minSegmentDuration` | 2 seconds | Minimum clip length |
| `maxSegmentDuration` | 15 seconds | Maximum clip length |
| `options.duration` | TTS audio duration | Target total duration |

The algorithm uses `trunc3` helper function [src/views/Home/components/VideoManage.vue:179]() to truncate floating-point durations to 3 decimal places:

```typescript
const trunc3 = (n: number) => ((n * 1e3) << 0) / 1e3
```

**Sources:** [src/views/Home/components/VideoManage.vue:174-179]()

### Random Selection Process

The algorithm maintains two arrays:

1. **`tempVideoAssets`**: Clone of `videoAssets` that gets depleted during selection
2. **`videoAssets`**: Original immutable list for resetting

Selection logic [src/views/Home/components/VideoManage.vue:180-238]():

```
WHILE currentTotalDuration < targetDuration:
  IF tempVideoAssets is empty:
    Reset tempVideoAssets from videoAssets (allows reuse)
    CONTINUE
  
  randomAsset = random.choice(tempVideoAssets)
  randomAssetInfo = videoInfoList[indexOf(randomAsset)]
  
  Remove randomAsset from tempVideoAssets
  
  IF randomAssetInfo.duration < minSegmentDuration:
    Add entire asset: [0, duration]
  ELSE:
    Calculate random segment duration (2-15s range)
    
    IF would exceed target:
      Truncate segment to fit exactly
    
    IF remaining duration < minSegmentDuration:
      Extend this segment to fill remaining time
    
    Calculate random start position
    Add segment: [start, start + duration]
  
  Update currentTotalDuration
```

The algorithm uses the `random` library for randomization [src/views/Home/components/VideoManage.vue:76]():
- `random.choice()` for asset selection [src/views/Home/components/VideoManage.vue:188]()
- `random.float()` for segment duration and start position [src/views/Home/components/VideoManage.vue:204-207](), [src/views/Home/components/VideoManage.vue:221]()

**Sources:** [src/views/Home/components/VideoManage.vue:180-238]()

### Output Data Structure

The method returns an object conforming to `Pick<RenderVideoParams, 'videoFiles' | 'timeRanges'>` [src/views/Home/components/VideoManage.vue:170-173]():

```typescript
{
  videoFiles: string[],      // Array of absolute file paths
  timeRanges: string[][]     // Array of [start, end] timestamp pairs
}
```

**Example Output:**
```typescript
{
  videoFiles: [
    "/path/to/assets/video1.mp4",
    "/path/to/assets/video2.mp4",
    "/path/to/assets/video1.mp4"  // Same asset can be reused
  ],
  timeRanges: [
    ["0", "5.234"],      // video1: 0s to 5.234s
    ["12.5", "20.123"],  // video2: 12.5s to 20.123s
    ["3.0", "6.543"]     // video1: 3s to 6.543s (different segment)
  ]
}
```

**Sources:** [src/views/Home/components/VideoManage.vue:170-173](), [src/views/Home/components/VideoManage.vue:240-242]()

---

## BGM Randomization

Background music randomization occurs in the Home View orchestrator, not in the VideoManage component. The logic [src/views/Home/index.vue:67-102]() runs before the pipeline starts:

```mermaid
graph TD
    CheckPath{"appStore.renderConfig.bgmPath<br/>exists?"}
    ListFiles["IPC: listFilesFromFolder()<br/>with bgmPath"]
    FilterMP3["Filter to .mp3 files only"]
    CheckEmpty{"bgmList.length > 0?"}
    RandomSelect["randomBgm = random.choice(bgmList)"]
    PassToRender["Pass randomBgm.path<br/>to renderVideo()"]
    NoBGM["randomBgm = undefined"]
    
    CheckPath -->|No| NoBGM
    CheckPath -->|Yes| ListFiles
    ListFiles --> FilterMP3
    FilterMP3 --> CheckEmpty
    CheckEmpty -->|No| NoBGM
    CheckEmpty -->|Yes| RandomSelect
    RandomSelect --> PassToRender
    NoBGM --> PassToRender
```

The selected BGM file path is passed to the FFmpeg renderer as `audioFiles.bgm` [src/views/Home/index.vue:145-149]():

```typescript
await window.electron.renderVideo({
  ...videoSegments,
  audioFiles: {
    bgm: randomBgm?.path,  // May be undefined if no BGM folder set
  },
  // ... other parameters
})
```

**Error Handling:** If BGM folder listing fails, an `ActionToastEmbed` error toast is displayed with the error detail and copy-to-clipboard functionality [src/views/Home/index.vue:81-100]().

**Sources:** [src/views/Home/index.vue:67-102](), [src/views/Home/index.vue:145-149]()

---

## Integration with Pipeline

### Pipeline Stage Execution

The asset management system is invoked during `RenderStatus.SegmentVideo` stage [src/views/Home/index.vue:128-137]():

```typescript
// Stage 3: Get video segments
if (appStore.renderStatus !== RenderStatus.SynthesizedSpeech) {
  return
}
appStore.updateRenderStatus(RenderStatus.SegmentVideo)
const videoSegments = VideoManageInstance.value?.getVideoSegments({
  duration: ttsResult.duration,
})!
await new Promise((resolve) => setTimeout(resolve, random.integer(1000, 3000)))
```

The artificial delay [src/views/Home/index.vue:137]() simulates processing time for UI feedback purposes.

### Component Reference

The Home View maintains a template ref to the VideoManage component [src/views/Home/index.vue:51]():

```typescript
const VideoManageInstance = ref<InstanceType<typeof VideoManage> | null>()
```

This ref is used to call the exposed `getVideoSegments` method [src/views/Home/components/VideoManage.vue:246]():

```typescript
defineExpose({ getVideoSegments })
```

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant HV as Home View<br/>(Orchestrator)
    participant VM as VideoManage<br/>Component
    participant AS as appStore
    participant IPC as IPC Bridge
    participant FS as File System
    participant FFmpeg as FFmpeg Module
    
    Note over HV,VM: Stage 3: SegmentVideo
    
    HV->>AS: updateRenderStatus(SegmentVideo)
    HV->>VM: getVideoSegments({duration})
    
    VM->>VM: Calculate videeAssetsTotalDuration
    VM->>VM: Validate duration >= 1 second
    
    loop Until duration matched
        VM->>VM: Select random asset
        VM->>VM: Calculate segment duration/start
        VM->>VM: Add to segments array
    end
    
    VM-->>HV: Return {videoFiles, timeRanges}
    
    Note over HV,IPC: BGM Randomization
    
    HV->>AS: Get renderConfig.bgmPath
    HV->>IPC: listFilesFromFolder(bgmPath)
    IPC->>FS: Read directory
    FS-->>IPC: File list
    IPC-->>HV: BGM files array
    HV->>HV: random.choice(bgmList)
    
    Note over HV,FFmpeg: Stage 4: Rendering
    
    HV->>AS: updateRenderStatus(Rendering)
    HV->>IPC: renderVideo({videoSegments, bgm})
    IPC->>FFmpeg: Execute FFmpeg command
```

**Sources:** [src/views/Home/index.vue:128-160]()

---

## Error Handling

### Validation Errors

The segmentation algorithm validates asset availability before processing [src/views/Home/components/VideoManage.vue:156-162]():

| Condition | Error Message Key | Description |
|-----------|-------------------|-------------|
| Total duration < 1s | `features.assets.errors.durationInsufficient` | No valid video assets loaded |

Commented-out validation [src/views/Home/components/VideoManage.vue:164-167]() shows previous logic that checked if total assets duration was sufficient for the target duration. This was removed to allow asset reuse.

### Asset Loading Errors

The `refreshAssets` function [src/views/Home/components/VideoManage.vue:122-144]() handles errors during folder scanning:

```typescript
try {
  const assets = await window.electron.listFilesFromFolder({
    folderPath: appStore.videoAssetsFolder,
  })
  // Filter and process assets...
} catch (error: any) {
  // Display ActionToastEmbed with error detail
  // Provides copy-to-clipboard functionality
}
```

**Warning Cases:**
- No `.mp4` files in folder: `features.assets.errors.noMp4InFolder`
- Empty folder: `emptyStates.assetsFolderEmpty`

### BGM Loading Errors

BGM folder errors are caught separately in the Home View [src/views/Home/index.vue:78-100]() and do not halt pipeline execution. If BGM loading fails, `randomBgm` remains `undefined` and the video renders without background music.

**Sources:** [src/views/Home/components/VideoManage.vue:156-167](), [src/views/Home/components/VideoManage.vue:122-144](), [src/views/Home/index.vue:78-100]()

---

## Component Exposure API

The VideoManage component exposes a single method to the parent component through `defineExpose` [src/views/Home/components/VideoManage.vue:246]():

### `getVideoSegments(options)`

**Parameters:**
```typescript
{
  duration: number  // Target total duration in seconds
}
```

**Returns:**
```typescript
{
  videoFiles: string[],    // Array of absolute video file paths
  timeRanges: string[][]   // Array of [start, end] timestamp pairs (strings)
}
```

**Throws:**
- Error with translation key `features.assets.errors.durationInsufficient` if total assets duration < 1 second

**Usage Example:**
```typescript
const videoSegments = VideoManageInstance.value?.getVideoSegments({
  duration: ttsResult.duration,
})
```

**Sources:** [src/views/Home/components/VideoManage.vue:155-246]()

---

# Page: Video Rendering Process

# Video Rendering Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/ffmpeg/index.ts](electron/ffmpeg/index.ts)
- [electron/ffmpeg/types.ts](electron/ffmpeg/types.ts)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



This document covers Stage 4 of the video generation pipeline: the final rendering process that combines video segments, audio tracks, and subtitles using FFmpeg. The rendering is orchestrated by the Home view and executed in the main process through the FFmpeg module.

For information about video asset selection and segmentation (Stage 3), see page 3.4. For text-to-speech synthesis (Stage 2), see page 3.3. For pipeline orchestration details, see page 3.1.

## Rendering Stage Overview

The video rendering process is the final stage of the pipeline, triggered after text generation, speech synthesis, and video segment selection are complete. The Home view orchestrates the rendering by collecting outputs from previous stages and invoking the FFmpeg module through IPC.

**Video Rendering Architecture**
```mermaid
graph TB
    subgraph "Home View Orchestration"
        handleRenderVideo["handleRenderVideo()<br/>src/views/Home/index.vue:53"]
        StatusUpdate["appStore.updateRenderStatus()<br/>RenderStatus.Rendering"]
        CollectInputs["Collect Pipeline Outputs<br/>text, ttsResult, videoSegments"]
    end
    
    subgraph "IPC Layer"
        IPCCall["window.electron.renderVideo()<br/>IPC Bridge"]
    end
    
    subgraph "FFmpeg Module (Main Process)"
        renderVideoFunc["renderVideo()<br/>electron/ffmpeg/index.ts:26"]
        executeFFmpegFunc["executeFFmpeg()<br/>electron/ffmpeg/index.ts:160"]
        ffmpegBinary["ffmpeg-static<br/>Native Binary"]
    end
    
    subgraph "Input Files"
        VideoSegments["videoFiles[]<br/>Selected Segments"]
        VoiceAudio["getTempTtsVoiceFilePath()<br/>TTS Audio"]
        SubtitleFile["*.srt<br/>Caption File"]
        BGMAudio["randomBgm?.path<br/>Background Music"]
    end
    
    subgraph "Output"
        FinalVideo["outputPath + fileName + ext<br/>Rendered Video"]
        CleanupTemp["Cleanup Temporary Files<br/>voice.mp3, captions.srt"]
    end
    
    handleRenderVideo --> CollectInputs
    CollectInputs --> StatusUpdate
    StatusUpdate --> IPCCall
    IPCCall --> renderVideoFunc
    
    VideoSegments --> renderVideoFunc
    VoiceAudio --> renderVideoFunc
    SubtitleFile --> renderVideoFunc
    BGMAudio --> renderVideoFunc
    
    renderVideoFunc --> executeFFmpegFunc
    executeFFmpegFunc --> ffmpegBinary
    ffmpegBinary --> FinalVideo
    FinalVideo --> CleanupTemp
```

Sources: [src/views/Home/index.vue:53-196](), [electron/ffmpeg/index.ts:26-158]()
</thinking>

## Render Invocation from Home View

The `handleRenderVideo` function in the Home view coordinates the rendering process by validating configuration, executing pipeline stages, and handling errors.

**Render Invocation Flow**
```mermaid
flowchart TD
    Start["handleRenderVideo()<br/>User Clicks Render"]
    
    subgraph "Validation Phase"
        CheckFileName["Check outputFileName<br/>line 54"]
        CheckPath["Check outputPath<br/>line 58"]
        CheckSize["Check outputSize<br/>line 62"]
        GetBGM["Random BGM Selection<br/>lines 67-102"]
    end
    
    subgraph "Stage Execution"
        Stage1["RenderStatus.GenerateText<br/>TextGenerateInstance.handleGenerate()"]
        Stage2["RenderStatus.SynthesizedSpeech<br/>TtsControlInstance.synthesizedSpeechToFile()"]
        Stage3["RenderStatus.SegmentVideo<br/>VideoManageInstance.getVideoSegments()"]
        Stage4["RenderStatus.Rendering<br/>window.electron.renderVideo()"]
    end
    
    subgraph "Completion"
        Success["RenderStatus.Completed<br/>Toast Success Message"]
        AutoBatch["Check appStore.autoBatch<br/>Restart Pipeline"]
        ErrorHandle["RenderStatus.Failed<br/>Display Error with Copy Action"]
    end
    
    Start --> CheckFileName
    CheckFileName --> CheckPath
    CheckPath --> CheckSize
    CheckSize --> GetBGM
    GetBGM --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Success
    Success --> AutoBatch
    Stage1 -.->|Error| ErrorHandle
    Stage2 -.->|Error| ErrorHandle
    Stage3 -.->|Error| ErrorHandle
    Stage4 -.->|Error| ErrorHandle
```

| Validation Check | Code Location | Error Message Key |
|------------------|---------------|-------------------|
| Output filename | [src/views/Home/index.vue:54-57]() | `features.render.errors.outputFileNameRequired` |
| Output path | [src/views/Home/index.vue:58-61]() | `features.render.errors.outputPathRequired` |
| Output dimensions | [src/views/Home/index.vue:62-65]() | `features.render.errors.outputSizeRequired` |

The function collects parameters from the pipeline stages and constructs the final render request:
```typescript
await window.electron.renderVideo({
  ...videoSegments,
  audioFiles: { bgm: randomBgm?.path },
  outputSize: { width, height },
  outputDuration: String(ttsResult.duration),
  outputPath: outputPath + '/' + fileName + fileExt
})
```

Sources: [src/views/Home/index.vue:53-196]()

## FFmpeg Command Construction

The `renderVideo` function in the FFmpeg module (`electron/ffmpeg/index.ts`) constructs and executes the FFmpeg command that produces the final video output.

### Input Processing and Default Configuration

The function begins by processing input parameters and applying default configurations:

| Input Type | Source | Default Behavior |
|------------|--------|------------------|
| Video files | `params.videoFiles` | From segment generation |
| Time ranges | `params.timeRanges` | From segment generation |
| Voice audio | `params.audioFiles?.voice` | `getTempTtsVoiceFilePath()` |
| Background music | `params.audioFiles?.bgm` | Optional, from random selection |
| Subtitle file | `params.subtitleFile` | Derived from voice audio path |
| Output path | `params.outputPath` | Validated with `generateUniqueFileName()` |

The function validates that the output directory exists and generates a unique filename to prevent overwrites: [electron/ffmpeg/index.ts:51-54]()

**FFmpeg Argument Building Process**
```mermaid
flowchart TD
    Start["renderVideo(params)"]
    
    subgraph "Input Arguments"
        VideoInputs["Add Video Inputs<br/>forEach: args.push('-i', file)"]
        VoiceInput["Add Voice Audio<br/>args.push('-i', audioFiles.voice)"]
        BGMInput["Add BGM (Optional)<br/>args.push('-i', audioFiles.bgm)"]
    end
    
    subgraph "Filter Complex Construction"
        BuildFilters["filters = []<br/>videoStreams = []"]
        VideoFilters["Per-Segment Filters<br/>trim, setpts, scale, pad"]
        ConcatFilter["concat Filter<br/>Combine segments"]
        SubtitleFilter["subtitles Filter<br/>Overlay captions"]
        AudioVolume["volume Filters<br/>voice=2, bgm=0.5"]
        AudioMix["amix Filter<br/>Combine audio tracks"]
    end
    
    subgraph "Output Arguments"
        FilterComplexArg["args.push('-filter_complex', filters.join(';'))"]
        MapStreams["args.push('-map', '[with_subs]', '-map', '[aout]')"]
        EncodingParams["Encoding Parameters<br/>libx264, aac, bitrates"]
        ProgressPipe["args.push('-progress', 'pipe:1')"]
    end
    
    Execute["executeFFmpeg(args, options)"]
    Cleanup["Cleanup Temporary Files<br/>voice.mp3, captions.srt"]
    Return["Return ExecuteFFmpegResult"]
    
    Start --> VideoInputs
    VideoInputs --> VoiceInput
    VoiceInput --> BGMInput
    BGMInput --> BuildFilters
    BuildFilters --> VideoFilters
    VideoFilters --> ConcatFilter
    ConcatFilter --> SubtitleFilter
    SubtitleFilter --> AudioVolume
    AudioVolume --> AudioMix
    AudioMix --> FilterComplexArg
    FilterComplexArg --> MapStreams
    MapStreams --> EncodingParams
    EncodingParams --> ProgressPipe
    ProgressPipe --> Execute
    Execute --> Cleanup
    Cleanup --> Return
```

Sources: [electron/ffmpeg/index.ts:26-158]()

## Filter Complex Generation

The filter complex is a multi-stage FFmpeg pipeline that processes video and audio streams. The system constructs filter chains dynamically based on the number of input segments and audio tracks.

### Video Processing Chain

Each video segment undergoes a series of transformations before concatenation:

**Video Filter Chain (Per Segment)**
```mermaid
flowchart LR
    Input["[index:v]<br/>Input Video Stream"]
    Trim["trim=start:end<br/>Extract Time Range"]
    SetPTS["setpts=PTS-STARTPTS<br/>Reset Timestamps"]
    Scale["scale=w:h:force_original_aspect_ratio=decrease<br/>Resize Maintaining Aspect"]
    Pad["pad=w:h:(ow-iw)/2:(oh-ih)/2<br/>Center with Letterbox"]
    FPS["fps=30<br/>Standardize Frame Rate"]
    Format["format=yuv420p<br/>Color Space"]
    SetSAR["setsar=1<br/>Square Pixel Aspect"]
    Output["[vN]<br/>Labeled Stream"]
    
    Input --> Trim
    Trim --> SetPTS
    SetPTS --> Scale
    Scale --> Pad
    Pad --> FPS
    FPS --> Format
    Format --> SetSAR
    SetSAR --> Output
```

The complete filter for each segment is constructed as a single chain: [electron/ffmpeg/index.ts:82-85]()

After individual segment processing, all video streams are concatenated:

| Filter | Purpose | Stream Label |
|--------|---------|--------------|
| `concat=n=N:v=1:a=0` | Concatenate N video segments | `[vconcat]` |
| `fps=30,format=yuv420p,setpts=PTS-STARTPTS` | Normalize output stream | `[vout]` |
| `subtitles=path` | Overlay subtitle file | `[with_subs]` |

The subtitle path requires special escaping for colons: [electron/ffmpeg/index.ts:94]()
```typescript
subtitles=${subtitleFile.replace(/\:/g, '\\\\:')}
```

Sources: [electron/ffmpeg/index.ts:72-95]()

### Audio Processing Chain

The audio pipeline adjusts volume levels and mixes multiple audio tracks:

**Audio Filter Pipeline**
```mermaid
flowchart LR
    VoiceInput["[N:a]<br/>Voice Track Input"]
    VoiceVolume["volume=2<br/>Amplify Voice"]
    VoiceLabeled["[voice]<br/>Processed Voice"]
    
    BGMInput["[N+1:a]<br/>BGM Track Input"]
    BGMVolume["volume=0.5<br/>Reduce BGM"]
    BGMLabeled["[bgm]<br/>Processed BGM"]
    
    Mix["amix=inputs=2:duration=longest<br/>or<br/>amix=inputs=1:duration=longest"]
    Output["[aout]<br/>Final Audio Stream"]
    
    VoiceInput --> VoiceVolume
    VoiceVolume --> VoiceLabeled
    VoiceLabeled --> Mix
    
    BGMInput --> BGMVolume
    BGMVolume --> BGMLabeled
    BGMLabeled --> Mix
    
    Mix --> Output
```

The audio mixing logic adapts based on whether background music is provided:
- With BGM: `[voice][bgm]amix=inputs=2:duration=longest[aout]`
- Without BGM: `[voice]amix=inputs=1:duration=longest[aout]`

Sources: [electron/ffmpeg/index.ts:96-105]()

### Filter Complex Assembly

The complete filter_complex is constructed by joining individual filter strings with semicolons:

```typescript
args.push('-filter_complex', `${filters.join(';')}`)
```

The final output streams are mapped explicitly:
```typescript
args.push('-map', '[with_subs]', '-map', '[aout]')
```

This ensures the video stream with subtitles and the mixed audio stream are included in the output file.

Sources: [electron/ffmpeg/index.ts:107-111]()

### Encoding Parameters

The final encoding arguments specify codecs, quality, and frame rate:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-c:v libx264` | H.264 codec | Video encoding |
| `-preset medium` | Encoding speed | Balance speed/quality |
| `-crf 23` | Constant Rate Factor | Quality level (18-28 typical) |
| `-r 30` | Frame rate | 30 FPS output |
| `-c:a aac` | AAC codec | Audio encoding |
| `-b:a 128k` | Audio bitrate | 128 kbps audio quality |
| `-fps_mode cfr` | Constant frame rate | Ensure consistent timing |
| `-s WxH` | Output dimensions | Final video size |

The `-progress pipe:1` argument enables real-time progress reporting through stdout: [electron/ffmpeg/index.ts:114-136]()

Sources: [electron/ffmpeg/index.ts:114-136]()

## FFmpeg Process Execution

The `executeFFmpeg` function spawns the FFmpeg child process and manages its lifecycle, including progress monitoring and cancellation support.

### Process Spawning and Stream Handling

The function uses Node.js `spawn` to create the FFmpeg child process with the constructed argument array:

**FFmpeg Execution Architecture**
```mermaid
flowchart TB
    Spawn["spawn(ffmpegPath, args)<br/>electron/ffmpeg/index.ts:177"]
    
    subgraph "Stream Handlers"
        StdoutHandler["child.stdout.on('data')<br/>line 183"]
        StderrHandler["child.stderr.on('data')<br/>line 190"]
        ParseProgress["parseProgress(data)<br/>line 186"]
        AccumulateStderr["stderr += data.toString()<br/>line 191"]
    end
    
    subgraph "Event Handlers"
        CloseHandler["child.on('close', code)<br/>line 196"]
        ErrorHandler["child.on('error')<br/>line 205"]
        AbortListener["abortSignal.addEventListener('abort')<br/>line 211"]
    end
    
    subgraph "Progress Callback"
        OnProgress["options?.onProgress?.(progress)<br/>line 187, 193"]
        CapProgress["progress >= 100 ? 99 : progress<br/>Cap at 99% until complete"]
    end
    
    subgraph "Result Resolution"
        Success["code === 0<br/>onProgress(100)<br/>resolve(result)"]
        Failure["code !== 0<br/>reject(Error with stderr)"]
        ProcessError["reject(Failed to start FFmpeg)"]
        Aborted["child.kill('SIGTERM')<br/>Terminate process"]
    end
    
    Spawn --> StdoutHandler
    Spawn --> StderrHandler
    Spawn --> CloseHandler
    Spawn --> ErrorHandler
    
    StdoutHandler --> ParseProgress
    ParseProgress --> CapProgress
    CapProgress --> OnProgress
    
    StderrHandler --> AccumulateStderr
    AccumulateStderr --> OnProgress
    
    CloseHandler --> Success
    CloseHandler --> Failure
    ErrorHandler --> ProcessError
    
    AbortListener --> Aborted
```

The FFmpeg binary path is resolved differently in development vs production to handle ASAR packaging: [electron/ffmpeg/index.ts:12-14]()

Sources: [electron/ffmpeg/index.ts:160-216]()

### Progress Parsing

The `parseProgress` function extracts timing information from FFmpeg's output to calculate render progress:

**Progress Parsing Logic**
```mermaid
flowchart LR
    Input["FFmpeg stdout/stderr Output<br/>'time=HH:MM:SS.ss'"]
    RegexMatch["Regex: /time=(\d{2}):(\d{2}):(\d{2}\.\d{2})/<br/>line 235"]
    ExtractTime["Extract hours, minutes, seconds<br/>lines 236-238"]
    Calculate["hours * 3600 + minutes * 60 + seconds<br/>line 239"]
    ReturnSeconds["Return total seconds<br/>or null if no match"]
    
    Input --> RegexMatch
    RegexMatch -->|Match Found| ExtractTime
    RegexMatch -->|No Match| ReturnSeconds
    ExtractTime --> Calculate
    Calculate --> ReturnSeconds
```

The progress value is capped at 99% during processing and only reaches 100% when the process completes successfully: [electron/ffmpeg/index.ts:187-199]()

Example FFmpeg progress output:
```
frame=  123 fps= 45 q=25.0 size=    1024kB time=00:00:05.00 bitrate=1677.7kbits/s speed=1.5x
```

Sources: [electron/ffmpeg/index.ts:233-243]()

### Binary Path Resolution

The system resolves the FFmpeg binary path based on the runtime environment:

| Environment | Path Resolution | Purpose |
|-------------|-----------------|---------|
| Development | `require('ffmpeg-static')` | Direct path to binary |
| Production | Replace `app.asar` with `app.asar.unpacked` | Access unpacked native binary |

This is necessary because Electron's ASAR packaging cannot directly execute native binaries. The unpacked binary must be accessed from the `.asar.unpacked` directory: [electron/ffmpeg/index.ts:12-14]()

Sources: [electron/ffmpeg/index.ts:9-14]()

## File Management and Cleanup

The video processing system handles temporary file management and output path generation to ensure clean operation.

### Temporary File Lifecycle

| File Type | Source | Cleanup Location |
|-----------|--------|------------------|
| Voice Audio | `getTempTtsVoiceFilePath()` | [electron/ffmpeg/index.ts:147-149]() |
| Subtitle File | Generated SRT path | [electron/ffmpeg/index.ts:150-152]() |
| Output Video | `generateUniqueFileName()` | User-managed |

The system automatically generates unique output filenames to prevent overwrites and cleans up temporary audio and subtitle files after successful rendering.

Sources: [electron/ffmpeg/index.ts:38-55](), [electron/ffmpeg/index.ts:147-152]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/ffmpeg/index.ts](electron/ffmpeg/index.ts)
- [electron/ffmpeg/types.ts](electron/ffmpeg/types.ts)
- [electron/ipc.ts](electron/ipc.ts)
- [electron/tts/index.ts](electron/tts/index.ts)

</details>



## Purpose and Scope

This document describes the foundational systems that enable video generation in the AI Short Video Factory application. These infrastructure components operate in the Electron main process and provide core capabilities including video processing, speech synthesis, data persistence, and localization.

The core infrastructure consists of four primary systems:

1. **FFmpeg Integration** - Video and audio processing engine
2. **Edge TTS Integration** - Speech synthesis and caption generation
3. **Database Layer** - SQLite-based configuration and data persistence
4. **Internationalization System** - Multi-language support across processes

For information about how these systems are coordinated during video generation, see [Video Generation Pipeline](#3). For details on the IPC communication layer that exposes these services to the renderer process, see [Inter-Process Communication](#2.4).

---

## Infrastructure Overview

### Architecture and Component Relationships

**Component Dependency Graph**

```mermaid
graph TB
    subgraph "Main Process Infrastructure"
        IPC["ipc.ts<br/>IPC Handler Registry"]
        
        subgraph "Video Processing"
            FFmpeg["ffmpeg/index.ts<br/>renderVideo()<br/>executeFFmpeg()"]
            FFmpegStatic["ffmpeg-static<br/>Native Binary"]
            FFmpegTypes["ffmpeg/types.ts<br/>RenderVideoParams<br/>ExecuteFFmpegResult"]
        end
        
        subgraph "Speech Synthesis"
            TTS["tts/index.ts<br/>edgeTtsSynthesizeToFile()<br/>edgeTtsGetVoiceList()"]
            EdgeTTSLib["lib/edge-tts<br/>EdgeTTS Class"]
            TempFiles["getTempTtsVoiceFilePath()"]
        end
        
        subgraph "Data Persistence"
            SQLite["sqlite.ts<br/>sqQuery()<br/>sqInsert()<br/>sqUpdate()"]
            DBFile[("app.db<br/>SQLite Database")]
        end
        
        subgraph "Localization"
            I18nMain["i18n (Main)<br/>Menu Translations"]
            LocaleFiles["locales/*/common.json"]
        end
        
        subgraph "File System"
            FileOps["fs/path modules<br/>Directory Operations"]
            TempDir["Temp Directory<br/>app.getPath('temp')"]
            UserData["User Data<br/>app.getPath('userData')"]
        end
    end
    
    IPC -->|"render-video"| FFmpeg
    IPC -->|"edge-tts-synthesize-to-file"| TTS
    IPC -->|"sqlite-query/insert/update"| SQLite
    
    FFmpeg -->|spawn| FFmpegStatic
    FFmpeg -->|uses| FFmpegTypes
    FFmpeg -->|reads audio from| TempFiles
    
    TTS -->|uses| EdgeTTSLib
    TTS -->|writes to| TempDir
    TTS -->|exports| TempFiles
    
    SQLite -->|reads/writes| DBFile
    DBFile -->|stored in| UserData
    
    I18nMain -->|loads| LocaleFiles
    
    TempFiles -->|cleanup on| FileOps
```

**Sources:** [electron/ipc.ts:1-121](), [electron/ffmpeg/index.ts:1-244](), [electron/tts/index.ts:1-74]()

### IPC Handler Registration

The `initIPC()` function in [electron/ipc.ts:23-121]() registers all infrastructure handlers that expose main process capabilities to the renderer:

| Handler Channel | Target Function | Purpose |
|-----------------|----------------|---------|
| `sqlite-query` | `sqQuery()` | Execute SELECT queries |
| `sqlite-insert` | `sqInsert()` | Insert new records |
| `sqlite-update` | `sqUpdate()` | Update existing records |
| `sqlite-delete` | `sqDelete()` | Delete records |
| `sqlite-bulk-insert-or-update` | `sqBulkInsertOrUpdate()` | Batch operations |
| `edge-tts-get-voice-list` | `edgeTtsGetVoiceList()` | Retrieve available voices |
| `edge-tts-synthesize-to-base64` | `edgeTtsSynthesizeToBase64()` | Synthesize to Base64 string |
| `edge-tts-synthesize-to-file` | `edgeTtsSynthesizeToFile()` | Synthesize to file with captions |
| `render-video` | `renderVideo()` | Execute FFmpeg rendering |
| `select-folder` | `dialog.showOpenDialog()` | Native folder picker |
| `list-files-from-folder` | `fs.promises.readdir()` | List directory contents |
| `open-external` | `shell.openExternal()` | Open URLs in browser |

**Sources:** [electron/ipc.ts:24-120]()

---

## FFmpeg Integration

### Binary Management and Path Resolution

The FFmpeg binary is managed through the `ffmpeg-static` package. The path resolution logic handles both development and production environments:

```typescript
const ffmpegPath: string = VITE_DEV_SERVER_URL
  ? require('ffmpeg-static')
  : (require('ffmpeg-static') as string).replace('app.asar', 'app.asar.unpacked')
```

In development mode, the binary is loaded directly from `node_modules`. In production, Electron packages the app into an `app.asar` archive, but native binaries must remain unpacked. The path transformation at [electron/ffmpeg/index.ts:12-14]() ensures the binary is accessed from `app.asar.unpacked`.

**Binary Validation**

On Windows, the `validateExecutables()` function at [electron/ffmpeg/index.ts:218-231]() verifies:
- Binary file exists at the resolved path
- Execute permissions are set (Unix-like systems only)

**Cross-Platform Considerations**

| Platform | Binary Format | Special Handling |
|----------|---------------|------------------|
| Windows | `ffmpeg.exe` | No execute permission check |
| macOS | Universal binary (arm64+x64) | Created via `lipo-ffmpeg.js` script |
| Linux | ELF binary | Standard permissions required |

**Sources:** [electron/ffmpeg/index.ts:10-14](), [electron/ffmpeg/index.ts:218-231]()

### Video Rendering Pipeline

**FFmpeg Command Construction Flow**

```mermaid
sequenceDiagram
    participant Caller as "IPC Handler"
    participant RenderVideo as "renderVideo()"
    participant CmdBuilder as "Command Builder"
    participant FilterGen as "Filter Generator"
    participant Execute as "executeFFmpeg()"
    participant FFmpegBin as "ffmpeg-static"
    participant FS as "File System"
    
    Caller->>RenderVideo: RenderVideoParams + callbacks
    
    Note over RenderVideo: Parameter Validation
    RenderVideo->>RenderVideo: Check outputPath directory exists
    RenderVideo->>RenderVideo: generateUniqueFileName()
    
    Note over RenderVideo,CmdBuilder: Input Configuration
    RenderVideo->>CmdBuilder: Add video inputs (-i)
    RenderVideo->>CmdBuilder: Add voice audio (-i)
    RenderVideo->>CmdBuilder: Add BGM audio (-i, optional)
    
    Note over FilterGen: Filter Complex Generation
    RenderVideo->>FilterGen: Build video filters
    FilterGen->>FilterGen: trim + setpts + scale + pad
    FilterGen->>FilterGen: concat videos
    FilterGen->>FilterGen: add subtitles
    FilterGen->>FilterGen: volume adjustments
    FilterGen->>FilterGen: amix audio streams
    
    RenderVideo->>CmdBuilder: Add -filter_complex
    RenderVideo->>CmdBuilder: Add -map outputs
    RenderVideo->>CmdBuilder: Add encoding params
    
    RenderVideo->>Execute: executeFFmpeg(args, options)
    Execute->>FFmpegBin: spawn(ffmpegPath, args)
    
    loop Progress Updates
        FFmpegBin->>Execute: stdout data
        Execute->>Execute: parseProgress()
        Execute->>Caller: onProgress(percent)
    end
    
    FFmpegBin->>FS: Write output video
    FFmpegBin->>Execute: close event (code 0)
    Execute->>Caller: ExecuteFFmpegResult
    
    RenderVideo->>FS: Cleanup temp audio/subtitle files
```

**Sources:** [electron/ffmpeg/index.ts:26-158](), [electron/ffmpeg/index.ts:160-216]()

### Filter Complex Architecture

The `renderVideo()` function builds a sophisticated FFmpeg filter graph at [electron/ffmpeg/index.ts:72-108](). The filter pipeline consists of five stages:

**1. Video Segment Processing** [electron/ffmpeg/index.ts:76-85]()

For each video input, applies the following filter chain:
```
[N:v]trim=start=X:end=Y,setpts=PTS-STARTPTS,scale=W:H:force_original_aspect_ratio=decrease,pad=W:H:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p,setsar=1[vN]
```

| Filter | Purpose |
|--------|---------|
| `trim` | Extract time range `[start, end]` |
| `setpts=PTS-STARTPTS` | Reset timestamps to start at 0 |
| `scale` | Resize maintaining aspect ratio |
| `pad` | Add letterboxing to match output size |
| `fps=30` | Normalize frame rate |
| `format=yuv420p` | Ensure compatible color space |
| `setsar=1` | Set square aspect ratio |

**2. Video Concatenation** [electron/ffmpeg/index.ts:88]()

```
[v0][v1][v2]...concat=n=N:v=1:a=0[vconcat]
```
Joins all processed video segments into a single stream.

**3. Output Normalization** [electron/ffmpeg/index.ts:91]()

```
[vconcat]fps=30,format=yuv420p,setpts=PTS-STARTPTS[vout]
```
Reapplies frame rate and color space settings after concatenation.

**4. Subtitle Overlay** [electron/ffmpeg/index.ts:94]()

```
[vout]subtitles=path/to/file.srt[with_subs]
```
Burns subtitle captions from the SRT file generated by Edge TTS. Colons in the path are escaped as `\\:` to prevent filter syntax errors.

**5. Audio Mixing** [electron/ffmpeg/index.ts:97-105]()

Voice audio volume is amplified by 2x, BGM volume is reduced to 0.5x, then mixed:
```
[N:a]volume=2[voice]
[N+1:a]volume=0.5[bgm]
[voice][bgm]amix=inputs=2:duration=longest[aout]
```

**Encoding Parameters**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-c:v libx264` | H.264 codec | Maximum compatibility |
| `-preset medium` | Encoding speed | Balance quality/speed |
| `-crf 23` | Quality level | Standard quality (~95% perceptual) |
| `-r 30` | Frame rate | 30 fps output |
| `-c:a aac` | Audio codec | AAC for compatibility |
| `-b:a 128k` | Audio bitrate | Standard quality stereo |
| `-fps_mode cfr` | Constant frame rate | Consistent playback |
| `-progress pipe:1` | Progress output | Enable progress monitoring |

**Sources:** [electron/ffmpeg/index.ts:72-136]()

### Progress Tracking and Cancellation

**Progress Parsing**

The `parseProgress()` function at [electron/ffmpeg/index.ts:233-243]() extracts time information from FFmpeg's stderr output. It searches for patterns like:

```
time=00:00:05.00
```

And converts to seconds: `hours * 3600 + minutes * 60 + seconds`

The `executeFFmpeg()` function at [electron/ffmpeg/index.ts:183-188]() processes stdout data and invokes the progress callback, capping values at 99% until completion.

**Abort Signal Support**

Rendering can be cancelled via an `AbortSignal` passed in options. The signal listener at [electron/ffmpeg/index.ts:210-214]() kills the FFmpeg child process with `SIGTERM` when triggered.

The IPC handler at [electron/ipc.ts:106-120]() creates an `AbortController` and listens for the `cancel-render-video` event to abort in-progress renders.

**Sources:** [electron/ffmpeg/index.ts:160-216](), [electron/ffmpeg/index.ts:233-243](), [electron/ipc.ts:106-120]()

### Type Definitions

**RenderVideoParams Interface**

Located at [electron/ffmpeg/types.ts:1-9]():

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `videoFiles` | `string[]` | Yes | Absolute paths to video inputs |
| `timeRanges` | `[string, string][]` | Yes | `[start, end]` tuples in seconds |
| `audioFiles.voice` | `string` | No | Path to voice audio (defaults to temp TTS file) |
| `audioFiles.bgm` | `string` | No | Path to background music |
| `subtitleFile` | `string` | No | Path to SRT file (defaults to temp TTS SRT) |
| `outputSize` | `{width, height}` | Yes | Output video dimensions |
| `outputPath` | `string` | Yes | Destination path for rendered video |
| `outputDuration` | `string` | No | Maximum duration (FFmpeg `-t` format) |

**ExecuteFFmpegResult Interface**

Located at [electron/ffmpeg/types.ts:11-15]():

| Field | Type | Description |
|-------|------|-------------|
| `stdout` | `string` | Standard output (progress data) |
| `stderr` | `string` | Standard error (FFmpeg logs) |
| `code` | `number` | Exit code (0 = success) |

**Sources:** [electron/ffmpeg/types.ts:1-15]()

---

## Edge TTS Integration

### Temporary File Management

**File Path Generation**

The TTS module creates temporary files with a timestamp-based naming scheme to avoid conflicts:

```typescript
const setupTime = new Date().getTime()

export function getTempTtsVoiceFilePath() {
  return path.join(getAppTempPath(), `temp-tts-voice-${setupTime}.mp3`).replace(/\\/g, '/')
}
```

The `setupTime` constant at [electron/tts/index.ts:14]() captures the module initialization time. The function at [electron/tts/index.ts:16-18]() generates paths like:

```
/path/to/temp/short-video-factory/temp-tts-voice-1234567890.mp3
```

Path separators are normalized to forward slashes for cross-platform compatibility.

**Cleanup Lifecycle**

```mermaid
graph TB
    AppStart["Application Start"]
    CreateTemp["Create temp-tts-voice-{timestamp}.mp3"]
    CreateSRT["Create temp-tts-voice-{timestamp}.srt"]
    Render["FFmpeg Render"]
    RenderCleanup["renderVideo() cleanup"]
    AppQuit["Application Quit"]
    BeforeQuit["before-quit event"]
    FinalCleanup["clearCurrentTtsFiles()"]
    
    AppStart -->|"TTS module loads"| CreateTemp
    CreateTemp -->|"edgeTtsSynthesizeToFile()"| CreateSRT
    CreateSRT --> Render
    
    Render -->|"Success"| RenderCleanup
    Render -->|"Error"| RenderCleanup
    RenderCleanup -->|"Unlink files"| CleanupDone["Files Removed"]
    
    AppStart --> AppQuit
    AppQuit --> BeforeQuit
    BeforeQuit --> FinalCleanup
    FinalCleanup -->|"Unlink if exist"| FinalDone["Final Cleanup"]
    
    style CreateTemp fill:#e3f2fd
    style CreateSRT fill:#e3f2fd
    style RenderCleanup fill:#fff3e0
    style FinalCleanup fill:#ffebee
```

Temporary files are cleaned in two scenarios:

1. **Post-Render Cleanup** at [electron/ffmpeg/index.ts:146-151]() - After successful/failed render
2. **Application Quit** at [electron/tts/index.ts:31-33]() - `before-quit` event handler

**Sources:** [electron/tts/index.ts:14-33](), [electron/ffmpeg/index.ts:146-151]()

### Voice Synthesis Operations

**EdgeTTS Class Integration**

The module instantiates a singleton `EdgeTTS` class at [electron/tts/index.ts:13]():

```typescript
const edgeTts = new EdgeTTS()
```

This class is imported from `electron/lib/edge-tts` and provides the low-level Edge TTS API interface.

**Synthesis to Base64**

The `edgeTtsSynthesizeToBase64()` function at [electron/tts/index.ts:39-43]() performs in-memory synthesis:

```typescript
export async function edgeTtsSynthesizeToBase64(params: EdgeTtsSynthesizeCommonParams) {
  const { text, voice, options } = params
  const result = await edgeTts.synthesize(text, voice, options)
  return result.toBase64()
}
```

Used for preview/testing without writing files.

**Synthesis to File with Captions**

The `edgeTtsSynthesizeToFile()` function at [electron/tts/index.ts:45-73]() provides comprehensive file output:

**Processing Steps:**

1. **Synthesize Audio** - Call `edgeTts.synthesize(text, voice, options)`
2. **Determine Output Path** - Use provided path or default to temp location
3. **Cleanup Existing** - Remove old file if exists
4. **Create Directory** - Ensure output directory exists
5. **Write Audio File** - Call `result.toFile(outputPath)`
6. **Generate SRT Captions** (if `withCaption=true`)
   - Extract caption data via `result.getCaptionSrtString()`
   - Write `.srt` file alongside audio with same base name
7. **Extract Metadata** - Parse audio buffer to get duration
8. **Return Result** - `{ duration: number }`

**Caption Generation**

When `withCaption` is true [electron/tts/index.ts:60-67](), the function:

1. Calls `result.getCaptionSrtString()` to get SRT-formatted captions
2. Constructs SRT path by replacing `.mp3` extension with `.srt`
3. Writes the caption file

The subtitle file path is automatically discovered by `renderVideo()` at [electron/ffmpeg/index.ts:41-48]() using the same naming convention.

**Duration Extraction**

The `music-metadata` package parses the MP3 buffer at [electron/tts/index.ts:69-72]():

```typescript
const metadata = await parseBuffer(result.getBuffer())
return {
  duration: metadata.format.duration,
}
```

This duration is returned to the renderer process for video segment calculation.

**Sources:** [electron/tts/index.ts:35-73](), [electron/ffmpeg/index.ts:41-48]()

### Voice List Retrieval

The `edgeTtsGetVoiceList()` function at [electron/tts/index.ts:35-37]() delegates to the EdgeTTS instance:

```typescript
export function edgeTtsGetVoiceList() {
  return edgeTts.getVoices()
}
```

This returns an array of voice objects containing:
- Voice name (e.g., `zh-CN-XiaoxiaoNeural`)
- Display name
- Gender
- Locale
- Sample rate

The IPC handler at [electron/ipc.ts:95]() exposes this via the `edge-tts-get-voice-list` channel.

**Sources:** [electron/tts/index.ts:35-37](), [electron/ipc.ts:95]()

---

## Database Layer

### SQLite Integration Points

The database layer provides persistent storage for application configuration through a set of IPC handlers registered at [electron/ipc.ts:24-33]().

**Database Operation IPC Handlers**

```mermaid
graph LR
    subgraph "Renderer Process"
        Store["Pinia Store<br/>useAppStore()"]
        Components["Vue Components"]
    end
    
    subgraph "IPC Bridge"
        QueryHandler["sqlite-query"]
        InsertHandler["sqlite-insert"]
        UpdateHandler["sqlite-update"]
        DeleteHandler["sqlite-delete"]
        BulkHandler["sqlite-bulk-insert-or-update"]
    end
    
    subgraph "Main Process"
        QueryFn["sqQuery()"]
        InsertFn["sqInsert()"]
        UpdateFn["sqUpdate()"]
        DeleteFn["sqDelete()"]
        BulkFn["sqBulkInsertOrUpdate()"]
    end
    
    subgraph "Storage"
        DB[("app.db<br/>SQLite Database")]
    end
    
    Store -->|"IPC invoke"| QueryHandler
    Store -->|"IPC invoke"| InsertHandler
    Store -->|"IPC invoke"| UpdateHandler
    Components -->|"IPC invoke"| DeleteHandler
    Components -->|"IPC invoke"| BulkHandler
    
    QueryHandler --> QueryFn
    InsertHandler --> InsertFn
    UpdateHandler --> UpdateFn
    DeleteHandler --> DeleteFn
    BulkHandler --> BulkFn
    
    QueryFn -->|"SELECT"| DB
    InsertFn -->|"INSERT"| DB
    UpdateFn -->|"UPDATE"| DB
    DeleteFn -->|"DELETE"| DB
    BulkFn -->|"INSERT/UPDATE"| DB
```

**Sources:** [electron/ipc.ts:24-33]()

### Database Operations

**Handler Registration**

The IPC handlers bridge renderer requests to SQLite operations:

| Channel | Handler Function | SQL Operation |
|---------|------------------|---------------|
| `sqlite-query` | `sqQuery(params)` | `SELECT` statements |
| `sqlite-insert` | `sqInsert(params)` | `INSERT` statements |
| `sqlite-update` | `sqUpdate(params)` | `UPDATE` statements |
| `sqlite-delete` | `sqDelete(params)` | `DELETE` statements |
| `sqlite-bulk-insert-or-update` | `sqBulkInsertOrUpdate(params)` | Batch `INSERT OR REPLACE` |

All handlers are registered at [electron/ipc.ts:24-33]() and import functions from the `sqlite` module.

### Persisted Configuration

The database stores application state that must persist across sessions:

**Configuration Categories**

| Category | Stored Data | Usage |
|----------|-------------|-------|
| **LLM Configuration** | API endpoint, model name, API key, system prompts | Text generation settings |
| **TTS Configuration** | Voice ID, speech rate, pitch, volume | Speech synthesis parameters |
| **Render Configuration** | Output size, format, default paths | Video rendering preferences |
| **UI State** | Language selection, window position, theme | User interface settings |
| **Asset Configuration** | Default video/audio folder paths | Asset management |

**Database Location**

The SQLite database file `app.db` is stored in the Electron user data directory, accessible via `app.getPath('userData')`. This ensures data persists across application updates.

**Sources:** [electron/ipc.ts:24-33]()

---

## Internationalization System

### Dual-Process i18n Architecture

The application implements separate i18n instances for the main and renderer processes to handle their respective responsibilities.

**i18n Instance Distribution**

```mermaid
graph TB
    subgraph "Main Process i18n"
        MainI18n["electron/i18n<br/>i18next Backend"]
        MainMenu["buildMenu()<br/>Native Menu"]
        MainDialogs["dialog.showOpenDialog()<br/>System Dialogs"]
        
        MainI18n -->|"t('menu.file')"| MainMenu
        MainI18n -->|"t('dialog.selectFolder')"| MainDialogs
    end
    
    subgraph "Renderer Process i18n"
        RendererI18n["src/i18n.ts<br/>i18next Frontend"]
        I18NextVue["I18NextVue Plugin"]
        VueComponents["Vue Components"]
        
        RendererI18n --> I18NextVue
        I18NextVue -->|"$t('common.save')"| VueComponents
    end
    
    subgraph "Translation Files"
        ZhCN["locales/zh-CN/common.json"]
        EnUS["locales/en/common.json"]
    end
    
    subgraph "State Persistence"
        Store["useAppStore<br/>locale setting"]
        DB[("SQLite Database")]
        Store <--> DB
    end
    
    subgraph "Synchronization"
        IPCChange["IPC: i18n-changeLanguage"]
        LayoutSelector["Language Selector<br/>Layout Component"]
        
        LayoutSelector -->|"User changes language"| Store
        Store -->|"Notify main"| IPCChange
        IPCChange -->|"Reload menu"| MainI18n
        IPCChange -->|"Update renderer"| RendererI18n
    end
    
    ZhCN --> MainI18n
    ZhCN --> RendererI18n
    EnUS --> MainI18n
    EnUS --> RendererI18n
```

**Sources:** [electron/ipc.ts:1-121]() (IPC bridge), based on architecture diagram

### Translation File Structure

Translation files are organized by locale in the `locales/` directory:

```
locales/
├── zh-CN/
│   └── common.json
└── en/
    └── common.json
```

**Locale File Importance Scores**

| File | Importance | Primary Language |
|------|------------|------------------|
| `locales/zh-CN/common.json` | 11.25 | Chinese (Simplified) |
| `locales/en/common.json` | 9.25 | English |

The higher importance score for Chinese reflects its role as the default language.

### Language Synchronization

**Synchronization Flow**

When a user changes language through the UI:

1. **Layout Component** - User selects language in `src/layout/default.vue`
2. **Store Update** - `useAppStore` updates `locale` setting
3. **Database Persist** - Store saves locale to SQLite
4. **IPC Notification** - Sends `i18n-changeLanguage` event to main process
5. **Main Process Update** - Reloads menu translations and rebuilds native menu
6. **Renderer Update** - Updates all Vue component translations
7. **Dialog Update** - Future system dialogs use new language

This bidirectional synchronization ensures consistency between native menus and web content.

### Namespace Organization

Both processes use the `common` namespace for shared translations. The namespace structure supports:

- **UI Labels** - Button text, field labels, tooltips
- **Menu Items** - File, Edit, View, Help menu entries
- **Error Messages** - Validation errors, system errors
- **Status Messages** - Success notifications, progress updates
- **Dialog Content** - Confirmation prompts, folder selection titles

The `common` namespace is loaded by both i18n instances to ensure consistent terminology across the application.

**Sources:** Based on architecture diagrams and [electron/ipc.ts:1-121]()

---

## File System Operations

### Directory Structure

**Application Paths**

The infrastructure components interact with several standard Electron application directories:

| Path Type | Access Method | Purpose | Used By |
|-----------|---------------|---------|---------|
| **User Data** | `app.getPath('userData')` | SQLite database, persistent config | Database layer |
| **Temp Directory** | `app.getPath('temp')` | Temporary TTS audio and SRT files | TTS module |
| **Downloads** | `app.getPath('downloads')` | Default output location | Render module |
| **App Root** | `process.env.APP_ROOT` | Application base directory | Build system |

### File Operations

**Folder Selection**

The `select-folder` IPC handler at [electron/ipc.ts:66-81]() provides native folder picker dialogs:

```typescript
ipcMain.handle('select-folder', async (event, params?: SelectFolderParams) => {
  const win = BrowserWindow.fromWebContents(event.sender)
  const result = await dialog.showOpenDialog(win, {
    properties: ['openDirectory'],
    title: params?.title || '选择文件夹',
    defaultPath: params?.defaultPath || app.getPath('downloads'),
  })
  if (!result.canceled && result.filePaths.length > 0) {
    return result.filePaths[0] // Return absolute path
  }
  return null
})
```

**Directory Listing**

The `list-files-from-folder` handler at [electron/ipc.ts:84-92]() reads directory contents:

```typescript
ipcMain.handle('list-files-from-folder', async (_event, params: ListFilesFromFolderParams) => {
  const files = await fs.promises.readdir(params.folderPath, { withFileTypes: true })
  return files
    .filter((file) => file.isFile())
    .map((file) => ({
      name: file.name,
      path: path.join(params.folderPath, file.name).replace(/\\/g, '/'),
    }))
})
```

Returns an array of `{name, path}` objects with normalized paths.

**External Link Handling**

The `open-external` handler at [electron/ipc.ts:61-63]() opens URLs in the default browser:

```typescript
ipcMain.handle('open-external', (_event, params: OpenExternalParams) => {
  shell.openExternal(params.url)
})
```

This is used for documentation links and external resources.

**Sources:** [electron/ipc.ts:61-92]()

### Cross-Platform Path Normalization

All infrastructure modules normalize file paths for cross-platform compatibility:

**Path Separator Normalization**

Windows uses backslashes (`\`) while Unix-like systems use forward slashes (`/`). The infrastructure consistently converts to forward slashes:

```typescript
.replace(/\\/g, '/')
```

This pattern appears in:
- [electron/tts/index.ts:17]() - Temp TTS file paths
- [electron/ffmpeg/index.ts:48]() - Subtitle file paths
- [electron/ipc.ts:90]() - Directory listing paths

**Special Character Escaping**

FFmpeg filter syntax requires escaping colons in file paths at [electron/ffmpeg/index.ts:94]():

```typescript
subtitles=${subtitleFile.replace(/\:/g, '\\\\:')}
```

This prevents FFmpeg from misinterpreting colons as filter parameter separators.

**Sources:** [electron/tts/index.ts:16-18](), [electron/ffmpeg/index.ts:48](), [electron/ffmpeg/index.ts:94](), [electron/ipc.ts:84-92]()

---

## Error Handling and Validation

### FFmpeg Error Handling

**Binary Validation**

The `validateExecutables()` function at [electron/ffmpeg/index.ts:218-231]() checks:

1. **Existence Check** - Verifies binary file exists at resolved path
2. **Permission Check** - Validates execute permissions (Unix-like systems)
3. **Platform Exception** - Skips permission check on Windows

Throws descriptive errors if validation fails:
- `FFmpeg not found at: {path}`
- `FFmpeg executables do not have execute permissions`

**Execution Error Handling**

The `executeFFmpeg()` function at [electron/ffmpeg/index.ts:160-216]() handles multiple error scenarios:

| Error Type | Detection | Response |
|------------|-----------|----------|
| **Spawn Failure** | `child.on('error')` | Rejects with "Failed to start FFmpeg" |
| **Non-Zero Exit** | `child.on('close', code !== 0)` | Rejects with exit code and stderr |
| **Abort Signal** | `abortSignal` event | Kills process with SIGTERM |

**Rendering Validation**

The `renderVideo()` function validates parameters at [electron/ffmpeg/index.ts:51-54]():

```typescript
if (!fs.existsSync(path.dirname(params.outputPath))) {
  throw new Error(`输出路径不存在`)
}
```

**Sources:** [electron/ffmpeg/index.ts:51-54](), [electron/ffmpeg/index.ts:160-216](), [electron/ffmpeg/index.ts:218-231]()

### TTS Error Handling

**File System Errors**

The `edgeTtsSynthesizeToFile()` function handles file operations defensively:

1. **Existing File Cleanup** at [electron/tts/index.ts:52-54]() - Removes old file before writing
2. **Directory Creation** at [electron/tts/index.ts:55-57]() - Ensures output directory exists with `recursive: true`
3. **Caption File Cleanup** at [electron/tts/index.ts:63-65]() - Removes existing SRT file before writing

**Cleanup Error Handling**

The `clearCurrentTtsFiles()` function at [electron/tts/index.ts:20-29]() checks existence before unlinking to prevent errors.

**Sources:** [electron/tts/index.ts:20-29](), [electron/tts/index.ts:45-73]()

### IPC Error Propagation

IPC handlers at [electron/ipc.ts:23-121]() propagate errors from infrastructure modules to the renderer process. Errors thrown in handler functions are automatically serialized and rejected in the renderer's `ipcRenderer.invoke()` promise.

**Error Flow:**

1. Renderer invokes IPC channel
2. Handler executes infrastructure function
3. Infrastructure throws error
4. Electron serializes error
5. Renderer receives rejection
6. Vue component displays error via error handling system (see [Shared Components and Error Handling](#5.6))

**Sources:** [electron/ipc.ts:23-121]()

---

# Page: FFmpeg Integration

# FFmpeg Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmrc](.npmrc)
- [electron/ffmpeg/index.ts](electron/ffmpeg/index.ts)
- [electron/ffmpeg/types.ts](electron/ffmpeg/types.ts)
- [scripts/post-install.js](scripts/post-install.js)

</details>



## Purpose and Scope

This document details the FFmpeg module that provides video rendering capabilities for the short video factory application. The module handles binary management, video segment processing, audio mixing, subtitle overlay, and final video output generation. It is located in the main process at [electron/ffmpeg/]() and communicates with the renderer process via IPC (see [Inter-Process Communication](#2.4)).

For the overall video rendering workflow and how FFmpeg fits into the pipeline, see [Video Rendering Process](#3.5). For audio file generation that feeds into FFmpeg, see [Edge TTS Integration](#4.2).

---

## FFmpeg Binary Management

The application uses the `ffmpeg-static` npm package to bundle pre-compiled FFmpeg binaries for each platform. Binary acquisition and configuration occurs through a multi-stage process.

### Binary Installation Flow

```mermaid
graph TB
    subgraph "Installation Phase"
        npmInstall["npm install"]
        postInstall["scripts/post-install.js"]
        npmConfig[".npmrc configuration"]
        rebuild["npm rebuild ffmpeg-static"]
        
        npmInstall -->|triggers postinstall hook| postInstall
        postInstall -->|reads mirror URL| npmConfig
        postInstall -->|executes| rebuild
    end
    
    subgraph "Binary Download"
        mirror["FFMPEG_BINARIES_URL<br/>npmmirror.com/binaries/ffmpeg-static"]
        platform["Platform-specific binary<br/>win32/darwin/linux"]
        localPath["node_modules/ffmpeg-static"]
        
        rebuild -->|downloads from| mirror
        mirror -->|selects| platform
        platform -->|installs to| localPath
    end
    
    subgraph "Permission Setup"
        isWindows{Platform<br/>is Windows?}
        setPerms["fs.chmodSync(0o755)<br/>chmod +x"]
        done["Binary ready"]
        
        localPath --> isWindows
        isWindows -->|No| setPerms
        isWindows -->|Yes| done
        setPerms --> done
    end
```

**Sources:** [scripts/post-install.js](), [.npmrc:21-22]()

### Binary Path Resolution

The module resolves the FFmpeg binary path differently based on the execution environment:

| Environment | Path Resolution Strategy | Code Reference |
|------------|-------------------------|----------------|
| **Development** | Direct require of `ffmpeg-static` | [electron/ffmpeg/index.ts:12-13]() |
| **Production** | Replace `app.asar` with `app.asar.unpacked` | [electron/ffmpeg/index.ts:14]() |

The production path transformation is necessary because Electron packages the application into an ASAR archive, but native binaries cannot be executed from within the archive. Electron Builder automatically unpacks `ffmpeg-static` to `app.asar.unpacked/` during packaging.

```typescript
const ffmpegPath: string = VITE_DEV_SERVER_URL
  ? require('ffmpeg-static')
  : (require('ffmpeg-static') as string).replace('app.asar', 'app.asar.unpacked')
```

**Sources:** [electron/ffmpeg/index.ts:10-14]()

### Platform-Specific Configuration

The `.npmrc` file configures the mirror URL for downloading FFmpeg binaries:

```
ffmpeg_binaries_url=https://cdn.npmmirror.com/binaries/ffmpeg-static
```

This mirror is used in the post-install script to avoid network issues with the default GitHub releases:

[scripts/post-install.js:7-9]()

On non-Windows platforms, the script sets executable permissions using both Node.js APIs and shell commands to ensure cross-platform compatibility:

[scripts/post-install.js:12-17]()

**Sources:** [.npmrc:21-22](), [scripts/post-install.js:12-18]()

---

## Module Architecture

The FFmpeg module exposes two primary functions and associated type definitions:

```mermaid
graph LR
    subgraph "Public API"
        renderVideo["renderVideo()<br/>High-level rendering"]
        executeFFmpeg["executeFFmpeg()<br/>Low-level execution"]
    end
    
    subgraph "Type Definitions"
        RenderVideoParams["RenderVideoParams<br/>Input parameters"]
        ExecuteFFmpegResult["ExecuteFFmpegResult<br/>Execution result"]
    end
    
    subgraph "Internal Functions"
        validateExecutables["validateExecutables()<br/>Binary validation"]
        parseProgress["parseProgress()<br/>Progress parsing"]
    end
    
    subgraph "Dependencies"
        getTempTtsVoiceFilePath["getTempTtsVoiceFilePath()<br/>from electron/tts"]
        generateUniqueFileName["generateUniqueFileName()<br/>from electron/lib/tools"]
    end
    
    renderVideo -->|uses| executeFFmpeg
    renderVideo -->|validates input| RenderVideoParams
    renderVideo -->|calls| getTempTtsVoiceFilePath
    renderVideo -->|calls| generateUniqueFileName
    executeFFmpeg -->|validates binary| validateExecutables
    executeFFmpeg -->|parses output| parseProgress
    executeFFmpeg -->|returns| ExecuteFFmpegResult
```

**Sources:** [electron/ffmpeg/index.ts:26-158](), [electron/ffmpeg/index.ts:160-216](), [electron/ffmpeg/types.ts:1-15]()

### Type Definitions

The module defines two core interfaces:

**RenderVideoParams**

[electron/ffmpeg/types.ts:1-9]()

| Field | Type | Description |
|-------|------|-------------|
| `videoFiles` | `string[]` | Array of absolute paths to input video files |
| `timeRanges` | `[string, string][]` | Start and end timestamps for each video segment |
| `audioFiles` | `{ voice?: string; bgm?: string }` | Optional paths to voice and background music |
| `subtitleFile` | `string` | Optional path to SRT subtitle file |
| `outputSize` | `{ width: number; height: number }` | Output video resolution |
| `outputPath` | `string` | Destination path for rendered video |
| `outputDuration` | `string` | Optional maximum duration limit |

**ExecuteFFmpegResult**

[electron/ffmpeg/types.ts:11-15]()

| Field | Type | Description |
|-------|------|-------------|
| `stdout` | `string` | Standard output from FFmpeg process |
| `stderr` | `string` | Standard error/progress information |
| `code` | `number` | Exit code (0 = success) |

**Sources:** [electron/ffmpeg/types.ts]()

---

## renderVideo() Function

The `renderVideo()` function is the high-level entry point for video rendering. It orchestrates the entire FFmpeg command construction process.

### Execution Flow

```mermaid
graph TB
    subgraph "Input Processing"
        params["RenderVideoParams<br/>+ onProgress callback<br/>+ abortSignal"]
        destructure["Destructure parameters"]
        defaults["Apply defaults:<br/>- audioFiles.voice<br/>- subtitleFile<br/>- outputPath uniqueness"]
        validate["Validate output directory<br/>fs.existsSync()"]
        
        params --> destructure
        destructure --> defaults
        defaults --> validate
    end
    
    subgraph "Command Construction"
        argsArray["args: string[]"]
        addVideos["Add video inputs<br/>-i for each videoFile"]
        addAudio["Add audio inputs<br/>-i voice, -i bgm"]
        buildFilters["Build filter_complex"]
        addMaps["Add output mappings<br/>-map with_subs, -map aout"]
        addCodec["Add codec parameters<br/>libx264, aac, etc."]
        
        validate --> argsArray
        argsArray --> addVideos
        addVideos --> addAudio
        addAudio --> buildFilters
        buildFilters --> addMaps
        addMaps --> addCodec
    end
    
    subgraph "Execution"
        execute["executeFFmpeg(args,<br/>{onProgress, abortSignal})"]
        cleanup["Remove temporary files:<br/>- voice audio<br/>- subtitle SRT"]
        result["Return ExecuteFFmpegResult"]
        
        addCodec --> execute
        execute --> cleanup
        cleanup --> result
    end
    
    subgraph "Error Handling"
        error["Catch and re-throw<br/>original error"]
        validate -.->|directory missing| error
        execute -.->|FFmpeg failure| error
    end
```

**Sources:** [electron/ffmpeg/index.ts:26-158]()

### Default Value Resolution

The function applies intelligent defaults for optional parameters:

1. **Voice Audio File**: Uses temporary TTS output if not specified
   [electron/ffmpeg/index.ts:36-38]()

2. **Subtitle File**: Derives path from voice audio file by replacing `.mp3` extension with `.srt`
   [electron/ffmpeg/index.ts:41-48]()

3. **Output Path**: Generates unique filename to prevent overwriting
   [electron/ffmpeg/index.ts:54]()

**Sources:** [electron/ffmpeg/index.ts:33-54]()

### Input Arguments Construction

The function builds FFmpeg arguments in a specific order:

1. **Video Inputs**: One `-i` flag per video file
   [electron/ffmpeg/index.ts:59-62]()

2. **Audio Inputs**: Voice audio (required) and BGM (optional)
   [electron/ffmpeg/index.ts:64-69]()

3. **Filter Complex**: Single `-filter_complex` with semicolon-separated filters
   [electron/ffmpeg/index.ts:108]()

4. **Stream Mapping**: Map filtered video and audio outputs
   [electron/ffmpeg/index.ts:110-111]()

5. **Encoding Parameters**: Video/audio codecs, bitrate, framerate
   [electron/ffmpeg/index.ts:114-136]()

**Sources:** [electron/ffmpeg/index.ts:57-136]()

---

## Filter Complex Construction

The filter complex is the core of FFmpeg's processing pipeline. It defines how video segments are processed, concatenated, and mixed with audio.

### Filter Pipeline Architecture

```mermaid
graph TB
    subgraph "Video Processing Per Segment"
        input0["[0:v] Video input 0"]
        input1["[1:v] Video input 1"]
        inputN["[N:v] Video input N"]
        
        trim0["trim=start:end"]
        trim1["trim=start:end"]
        trimN["trim=start:end"]
        
        setpts0["setpts=PTS-STARTPTS"]
        setpts1["setpts=PTS-STARTPTS"]
        setptsN["setpts=PTS-STARTPTS"]
        
        scale0["scale=W:H:force_original_aspect_ratio=decrease"]
        scale1["scale=W:H:force_original_aspect_ratio=decrease"]
        scaleN["scale=W:H:force_original_aspect_ratio=decrease"]
        
        pad0["pad=W:H:(ow-iw)/2:(oh-ih)/2"]
        pad1["pad=W:H:(ow-iw)/2:(oh-ih)/2"]
        padN["pad=W:H:(ow-iw)/2:(oh-ih)/2"]
        
        fps0["fps=30,format=yuv420p,setsar=1"]
        fps1["fps=30,format=yuv420p,setsar=1"]
        fpsN["fps=30,format=yuv420p,setsar=1"]
        
        v0["[v0]"]
        v1["[v1]"]
        vN["[vN]"]
        
        input0 --> trim0 --> setpts0 --> scale0 --> pad0 --> fps0 --> v0
        input1 --> trim1 --> setpts1 --> scale1 --> pad1 --> fps1 --> v1
        inputN --> trimN --> setptsN --> scaleN --> padN --> fpsN --> vN
    end
    
    subgraph "Video Concatenation"
        v0 --> concat["concat=n=N:v=1:a=0"]
        v1 --> concat
        vN --> concat
        concat --> vconcat["[vconcat]"]
    end
    
    subgraph "Video Finalization"
        vconcat --> finalize["fps=30,format=yuv420p,setpts=PTS-STARTPTS"]
        finalize --> vout["[vout]"]
    end
    
    subgraph "Subtitle Overlay"
        vout --> subtitles["subtitles=file.srt"]
        subtitles --> withSubs["[with_subs]"]
    end
    
    subgraph "Audio Processing"
        voiceInput["[N:a] Voice audio"]
        bgmInput["[N+1:a] BGM audio"]
        
        voiceInput --> voiceVol["volume=2"]
        bgmInput --> bgmVol["volume=0.5"]
        
        voiceVol --> voice["[voice]"]
        bgmVol --> bgm["[bgm]"]
        
        voice --> amix["amix=inputs=2:duration=longest"]
        bgm --> amix
        amix --> aout["[aout]"]
    end
    
    subgraph "Output Mapping"
        withSubs --> mapVideo["-map [with_subs]"]
        aout --> mapAudio["-map [aout]"]
    end
```

**Sources:** [electron/ffmpeg/index.ts:71-111]()

### Filter Components

The filter complex consists of multiple stages:

**1. Video Segment Processing**

Each video segment undergoes identical processing:

```
[N:v]trim=start=S:end=E,setpts=PTS-STARTPTS,scale=W:H:force_original_aspect_ratio=decrease,pad=W:H:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p,setsar=1[vN]
```

| Operation | Purpose | Code Reference |
|-----------|---------|----------------|
| `trim` | Extract time range from source video | [electron/ffmpeg/index.ts:77]() |
| `setpts` | Reset presentation timestamps | [electron/ffmpeg/index.ts:83]() |
| `scale` | Resize while maintaining aspect ratio | [electron/ffmpeg/index.ts:83]() |
| `pad` | Add letterboxing/pillarboxing to fit target size | [electron/ffmpeg/index.ts:83]() |
| `fps` | Normalize framerate to 30fps | [electron/ffmpeg/index.ts:83]() |
| `format` | Convert to YUV420P color space | [electron/ffmpeg/index.ts:83]() |
| `setsar` | Set sample aspect ratio to 1:1 | [electron/ffmpeg/index.ts:83]() |

**Sources:** [electron/ffmpeg/index.ts:76-85]()

**2. Video Concatenation**

Processed segments are concatenated into a single stream:

```
[v0][v1]...[vN]concat=n=N:v=1:a=0[vconcat]
```

The `concat` filter joins video streams sequentially with `n` segments, `v=1` video stream, and `a=0` audio streams.

[electron/ffmpeg/index.ts:88]()

**3. Video Finalization**

The concatenated video is normalized again to ensure consistency:

```
[vconcat]fps=30,format=yuv420p,setpts=PTS-STARTPTS[vout]
```

[electron/ffmpeg/index.ts:91]()

**4. Subtitle Overlay**

Subtitles are burned into the video using the `subtitles` filter:

```
[vout]subtitles=file.srt[with_subs]
```

Note the path escaping: colons are replaced with `\\:` to prevent FFmpeg filter syntax conflicts:

[electron/ffmpeg/index.ts:94]()

**5. Audio Processing**

Audio tracks are processed separately:

- **Voice Track**: Volume amplified by 2x (`volume=2`)
- **BGM Track**: Volume reduced to 50% (`volume=0.5`)
- **Mixing**: Combined using `amix` with `duration=longest` to extend to longest input

[electron/ffmpeg/index.ts:96-105]()

**Sources:** [electron/ffmpeg/index.ts:71-108]()

### Encoding Parameters

After filter processing, encoding parameters are applied:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-c:v` | `libx264` | H.264 video codec |
| `-preset` | `medium` | Encoding speed/quality tradeoff |
| `-crf` | `23` | Constant Rate Factor (quality) |
| `-r` | `30` | Output framerate |
| `-c:a` | `aac` | AAC audio codec |
| `-b:a` | `128k` | Audio bitrate |
| `-fps_mode` | `cfr` | Constant framerate mode |
| `-s` | `WxH` | Output resolution |
| `-progress` | `pipe:1` | Stream progress to stdout |
| `-t` | `duration` | Optional duration limit |

**Sources:** [electron/ffmpeg/index.ts:114-136]()

---

## executeFFmpeg() Function

The `executeFFmpeg()` function provides low-level FFmpeg execution with progress tracking and cancellation support.

### Process Lifecycle

```mermaid
graph TB
    subgraph "Initialization"
        validateWin{Platform<br/>is Windows?}
        validate["validateExecutables()<br/>Check binary exists & executable"]
        createPromise["Create Promise"]
        
        validateWin -->|Yes| validate
        validateWin -->|No| createPromise
        validate --> createPromise
    end
    
    subgraph "Process Spawning"
        spawn["child_process.spawn()<br/>ffmpegPath + args"]
        stdout["stdout stream"]
        stderr["stderr stream"]
        
        createPromise --> spawn
        spawn --> stdout
        spawn --> stderr
    end
    
    subgraph "Progress Monitoring"
        stdoutData["stdout 'data' event"]
        parseProgress["parseProgress()<br/>Extract time from output"]
        callback["onProgress(percentage)"]
        
        stdout --> stdoutData
        stdoutData --> parseProgress
        parseProgress --> callback
    end
    
    subgraph "Completion"
        close["'close' event"]
        checkCode{Exit code<br/>is 0?}
        resolve["resolve({stdout, stderr, code})"]
        reject["reject(Error)"]
        
        close --> checkCode
        checkCode -->|Yes| resolve
        checkCode -->|No| reject
    end
    
    subgraph "Error Handling"
        errorEvent["'error' event"]
        rejectError["reject(spawn error)"]
        
        errorEvent --> rejectError
    end
    
    subgraph "Cancellation"
        abortSignal["abortSignal listener"]
        kill["child.kill('SIGTERM')"]
        
        abortSignal -.->|abort event| kill
        kill -.-> close
    end
```

**Sources:** [electron/ffmpeg/index.ts:160-216]()

### Binary Validation

On Windows, the function validates the FFmpeg binary before execution:

[electron/ffmpeg/index.ts:218-231]()

The validation performs two checks:

1. **Existence**: Verifies binary file exists at resolved path
2. **Permissions**: Checks execute permission (Unix-like systems only)

**Sources:** [electron/ffmpeg/index.ts:168](), [electron/ffmpeg/index.ts:218-231]()

### Progress Parsing

FFmpeg outputs progress information to stderr in the format:

```
frame=123 fps=45 q=25.0 size=1024kB time=00:00:05.00 bitrate=1677.7kbits/s speed=1.5x
```

The `parseProgress()` function extracts the `time` field and converts it to seconds:

[electron/ffmpeg/index.ts:233-243]()

The parsed time is passed to the `onProgress` callback, capped at 99% until completion:

[electron/ffmpeg/index.ts:183-194]()

This prevents the progress from reaching 100% prematurely, as FFmpeg may perform final processing after time tracking stops.

**Sources:** [electron/ffmpeg/index.ts:183-194](), [electron/ffmpeg/index.ts:233-243]()

### Cancellation Support

The function supports cancellation via `AbortSignal`:

[electron/ffmpeg/index.ts:210-214]()

When the signal fires, the child process is terminated with `SIGTERM`, which triggers the `close` event and rejects the promise.

**Sources:** [electron/ffmpeg/index.ts:29](), [electron/ffmpeg/index.ts:210-214]()

---

## Integration with Pipeline

The FFmpeg module integrates with the video generation pipeline through IPC handlers defined in [electron/ipc.ts](). The renderer process invokes rendering via the `renderVideo` IPC channel, passing `RenderVideoParams` and receiving progress updates via callbacks.

```mermaid
graph LR
    subgraph "Renderer Process"
        HomeView["Home View<br/>src/views/home/index.vue"]
        renderBtn["Render button click"]
    end
    
    subgraph "IPC Bridge"
        ipcRenderer["ipcRenderer.invoke<br/>('renderVideo', params)"]
        ipcMain["ipcMain.handle<br/>('renderVideo')"]
        progressEvent["webContents.send<br/>('renderVideo:progress')"]
    end
    
    subgraph "Main Process"
        renderVideo["renderVideo()<br/>electron/ffmpeg/index.ts"]
        executeFFmpeg["executeFFmpeg()<br/>spawn FFmpeg process"]
        ffmpegBinary["ffmpeg-static binary"]
    end
    
    HomeView --> renderBtn
    renderBtn --> ipcRenderer
    ipcRenderer --> ipcMain
    ipcMain --> renderVideo
    renderVideo --> executeFFmpeg
    executeFFmpeg --> ffmpegBinary
    
    executeFFmpeg -.->|progress callback| progressEvent
    progressEvent -.->|progress updates| HomeView
```

For complete pipeline orchestration details, see [Pipeline Overview and Orchestration](#3.1). For how the renderer process invokes rendering, see [Video Rendering Process](#3.5).

**Sources:** [electron/ffmpeg/index.ts:26-158]()

---

## Error Handling

The module employs multiple error handling strategies:

| Error Type | Detection | Handling |
|-----------|-----------|----------|
| Binary not found | File existence check in `validateExecutables()` | Throw descriptive error before spawning |
| Missing output directory | `fs.existsSync()` check | Throw error before command construction |
| FFmpeg execution failure | Non-zero exit code | Reject promise with stderr output |
| Process spawn failure | `error` event on child process | Reject promise with spawn error |
| User cancellation | `AbortSignal` event | Kill process with SIGTERM |

All errors propagate to the caller as rejected promises, allowing the IPC handler to catch and return them to the renderer process.

**Sources:** [electron/ffmpeg/index.ts:51-53](), [electron/ffmpeg/index.ts:155-157](), [electron/ffmpeg/index.ts:196-207](), [electron/ffmpeg/index.ts:218-231]()

---

## Summary

The FFmpeg integration provides a robust foundation for video rendering:

- **Binary Management**: Automated download, platform-specific configuration, and permission handling
- **High-Level API**: `renderVideo()` function simplifies complex FFmpeg operations
- **Filter Complex**: Sophisticated video processing pipeline with trimming, scaling, padding, concatenation, and subtitle overlay
- **Audio Processing**: Automatic volume adjustment and mixing of voice and background music
- **Progress Tracking**: Real-time progress parsing from FFmpeg output
- **Error Handling**: Comprehensive validation and error propagation
- **Cancellation**: AbortSignal support for user-initiated cancellation

This architecture abstracts FFmpeg complexity while providing fine-grained control over the rendering pipeline, enabling the application to generate professional-quality short videos from user-provided content.

**Sources:** [electron/ffmpeg/index.ts](), [electron/ffmpeg/types.ts](), [scripts/post-install.js](), [.npmrc]()

---

# Page: Edge TTS Integration

# Edge TTS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/tts/index.ts](electron/tts/index.ts)
- [src/views/Home/components/TtsControl.vue](src/views/Home/components/TtsControl.vue)

</details>



## Purpose and Scope

This document details the Edge TTS integration module, which provides speech synthesis capabilities using Microsoft's Edge TTS service. The module consists of a main process backend that interfaces with the Edge TTS library and a renderer process component that provides user configuration and control.

For information about how TTS fits into the overall video generation pipeline, see [Pipeline Overview and Orchestration](#3.1). For details on the TTS user interface, see [TTS Control Interface](#5.5).

---

## Architecture Overview

The Edge TTS integration follows Electron's process separation model, with the TTS library operating in the main process and the UI component in the renderer process communicating via IPC.

**Component Architecture**

```mermaid
graph TB
    subgraph RendererProcess["Renderer Process (Vue.js)"]
        TtsControl["TtsControl.vue<br/>Configuration UI"]
        AppStore["useAppStore<br/>State Management"]
    end
    
    subgraph MainProcess["Main Process (Node.js)"]
        TtsModule["electron/tts/index.ts<br/>TTS Module"]
        EdgeTTSLib["EdgeTTS Library<br/>edge-tts wrapper"]
        TempFiles["Temporary File System<br/>temp-tts-voice-*.mp3/srt"]
    end
    
    subgraph ExternalService["External Service"]
        EdgeTTSAPI["Microsoft Edge TTS<br/>Speech Service"]
    end
    
    TtsControl -->|"IPC: edgeTtsGetVoiceList"| TtsModule
    TtsControl -->|"IPC: edgeTtsSynthesizeToBase64"| TtsModule
    TtsControl -->|"IPC: edgeTtsSynthesizeToFile"| TtsModule
    TtsControl <-->|"Reads/Writes Config"| AppStore
    
    TtsModule --> EdgeTTSLib
    EdgeTTSLib -.->|"HTTPS Requests"| EdgeTTSAPI
    TtsModule -->|"Writes Audio/SRT"| TempFiles
    
    TtsModule -->|"parseBuffer"| MusicMetadata["music-metadata<br/>Duration Extraction"]
```

**Sources:** [electron/tts/index.ts:1-74](), [src/views/Home/components/TtsControl.vue:1-218]()

---

## Main Process Module

The main process module at [electron/tts/index.ts]() provides the core TTS functionality by wrapping the `EdgeTTS` library and exposing synthesis operations via IPC handlers.

### Module Initialization

The module creates a singleton `EdgeTTS` instance and tracks the application setup time for temporary file naming:

| Component | Purpose | Location |
|-----------|---------|----------|
| `edgeTts` | Singleton Edge TTS instance | [electron/tts/index.ts:13]() |
| `setupTime` | Timestamp for unique temp file naming | [electron/tts/index.ts:14]() |

**Sources:** [electron/tts/index.ts:13-14]()

### Voice List Retrieval

The `edgeTtsGetVoiceList()` function retrieves available voices from the Edge TTS service:

```typescript
export function edgeTtsGetVoiceList() {
  return edgeTts.getVoices()
}
```

This returns an array of voice objects containing properties like `Name`, `ShortName`, `FriendlyName`, and `Gender`. The renderer process uses this list to populate voice selection dropdowns filtered by language and gender.

**Sources:** [electron/tts/index.ts:35-37]()

### Base64 Synthesis

The `edgeTtsSynthesizeToBase64()` function synthesizes speech and returns it as a Base64-encoded string for immediate playback in the renderer process:

```mermaid
graph LR
    Input["text, voice, options"] --> Synthesize["edgeTts.synthesize()"]
    Synthesize --> Buffer["Audio Buffer"]
    Buffer --> Base64["toBase64()"]
    Base64 --> Output["Base64 String"]
```

This method is used by the "Try Listening" feature in the UI, allowing users to preview voices without creating files.

**Sources:** [electron/tts/index.ts:39-43]()

### File Synthesis

The `edgeTtsSynthesizeToFile()` function provides the primary synthesis operation for video generation, writing audio to disk and optionally generating subtitle files:

**Function Signature**

```typescript
async function edgeTtsSynthesizeToFile(
  params: EdgeTtsSynthesizeToFileParams
): Promise<EdgeTtsSynthesizeToFileResult>
```

**Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | string | Text to synthesize |
| `voice` | string | Voice ShortName (e.g., "en-US-JennyNeural") |
| `options` | object | Synthesis options including `rate` |
| `outputPath` | string (optional) | Custom output path; defaults to temp location |
| `withCaption` | boolean (optional) | Generate SRT subtitle file alongside audio |

**Return Value**

| Property | Type | Description |
|----------|------|-------------|
| `duration` | number | Audio duration in seconds, extracted via `music-metadata` |

**Sources:** [electron/tts/index.ts:45-73](), [electron/tts/types.ts]()

### Caption Generation

When `withCaption` is enabled, the function generates an SRT subtitle file alongside the audio:

```mermaid
graph TB
    Synthesize["edgeTts.synthesize()"] --> Result["EdgeTTS Result Object"]
    Result --> AudioFile["result.toFile(outputPath)"]
    Result --> SrtString["result.getCaptionSrtString()"]
    SrtString --> SrtPath["outputPath with .srt extension"]
    SrtPath --> WriteFile["fs.writeFileSync()"]
```

The SRT file is written to the same directory as the audio file with the same basename but `.srt` extension. This provides word-level timing information for subtitle overlay during video rendering.

**Sources:** [electron/tts/index.ts:60-67]()

### Temporary File Management

The module manages temporary TTS files with automatic cleanup:

**Temporary File Path Strategy**

```typescript
getTempTtsVoiceFilePath()
// Returns: <tempDir>/temp-tts-voice-<timestamp>.mp3
```

The path uses the application's temporary directory (via `getAppTempPath()`) and includes the setup timestamp to ensure uniqueness across application sessions.

**Cleanup Operations**

| Function | Trigger | Behavior |
|----------|---------|----------|
| `clearCurrentTtsFiles()` | Manual or app quit | Deletes current temp `.mp3` and `.srt` files |
| `app.on('before-quit')` | Application shutdown | Ensures cleanup before exit |

The cleanup function removes both the audio file and its associated SRT file if they exist:

[electron/tts/index.ts:20-29]()

**Sources:** [electron/tts/index.ts:16-33]()

---

## IPC Interface

The TTS module functions are exposed to the renderer process via IPC handlers registered in [electron/ipc.ts](). The renderer accesses these through the `window.electron` preload API:

**IPC Channel Mapping**

```mermaid
graph LR
    subgraph Renderer
        GetVoices["window.electron.edgeTtsGetVoiceList()"]
        ToBase64["window.electron.edgeTtsSynthesizeToBase64()"]
        ToFile["window.electron.edgeTtsSynthesizeToFile()"]
    end
    
    subgraph IPC
        IPCBridge["IPC Bridge"]
    end
    
    subgraph Main
        GetVoicesFn["edgeTtsGetVoiceList()"]
        ToBase64Fn["edgeTtsSynthesizeToBase64()"]
        ToFileFn["edgeTtsSynthesizeToFile()"]
    end
    
    GetVoices -->|IPC| IPCBridge
    ToBase64 -->|IPC| IPCBridge
    ToFile -->|IPC| IPCBridge
    
    IPCBridge --> GetVoicesFn
    IPCBridge --> ToBase64Fn
    IPCBridge --> ToFileFn
```

**Sources:** [src/views/Home/components/TtsControl.vue:94-100](), [src/views/Home/components/TtsControl.vue:159](), [src/views/Home/components/TtsControl.vue:197]()

---

## Frontend Integration

The `TtsControl.vue` component provides the user interface for TTS configuration and testing.

### Voice Configuration Interface

The component manages voice selection through a cascading filter system:

**Filter Hierarchy**

```mermaid
graph TD
    LanguageSelect["Language Selection<br/>appStore.language"]
    GenderSelect["Gender Selection<br/>appStore.gender<br/>(Male/Female)"]
    VoiceSelect["Voice Selection<br/>appStore.voice"]
    SpeedSelect["Speed Selection<br/>appStore.speed<br/>(-30, 0, 30)"]
    
    LanguageSelect -->|"Filters"| VoiceSelect
    GenderSelect -->|"Filters"| VoiceSelect
    VoiceSelect --> Final["Final Voice Configuration"]
    SpeedSelect --> Final
```

**Filtering Logic**

The `filteredVoicesList` computed property filters the original voice list based on selected language and gender:

[src/views/Home/components/TtsControl.vue:135-140]()

When language or gender changes, the selected voice is cleared via the `clearVoice()` method to maintain consistency.

**Speed Configuration**

| Label | Value | Rate Adjustment |
|-------|-------|----------------|
| Slow | -30 | 30% slower |
| Medium | 0 | Normal speed |
| Fast | 30 | 30% faster |

**Sources:** [src/views/Home/components/TtsControl.vue:5-54](), [src/views/Home/components/TtsControl.vue:131-155]()

### Try Listening Feature

The "Try Listening" button allows users to preview the configured voice without generating video:

**Try Listening Flow**

```mermaid
sequenceDiagram
    participant User
    participant TtsControl
    participant Validation
    participant IPC
    participant EdgeTTS
    participant Browser
    
    User->>TtsControl: Click "Try Listen" button
    TtsControl->>Validation: configValid()
    
    alt Invalid Config
        Validation-->>User: Toast warning
    else Valid Config
        TtsControl->>IPC: edgeTtsSynthesizeToBase64()
        IPC->>EdgeTTS: Synthesize audio
        EdgeTTS-->>IPC: Base64 audio data
        IPC-->>TtsControl: Base64 string
        TtsControl->>Browser: new Audio(data:audio/mp3;base64,...)
        Browser->>Browser: audio.play()
        TtsControl-->>User: Info toast
    end
```

**Validation Requirements**

The `configValid()` function ensures:
1. A voice is selected (`appStore.voice`)
2. Try text is not empty (`appStore.tryListeningText`)

**Error Handling**

Synthesis errors are caught and displayed using the `ActionToastEmbed` component, which provides:
- Localized error message
- Detailed error information
- Copy-to-clipboard action for debugging

[src/views/Home/components/TtsControl.vue:104-126]()

**Sources:** [src/views/Home/components/TtsControl.vue:74-130]()

### Voice List Initialization

On component mount, the voice list is fetched and the current voice selection is validated:

**Initialization Sequence**

```mermaid
graph TB
    Mount["onMounted()"] --> Fetch["fetchVoices()"]
    Fetch --> IPC["edgeTtsGetVoiceList()"]
    IPC --> Store["appStore.originalVoicesList = voices"]
    Store --> Validate["Validate current voice"]
    Validate -->|"Not found"| Clear["appStore.voice = null"]
    Validate -->|"Found"| Keep["Keep current voice"]
```

This ensures that if the Edge TTS service returns a different voice list (e.g., after a service update), any previously saved voice that no longer exists is cleared rather than causing errors.

**Sources:** [src/views/Home/components/TtsControl.vue:157-191]()

### Synthesis Invocation

The component exposes a `synthesizedSpeechToFile()` method that parent components (like Home view) call during video generation:

```typescript
defineExpose({ synthesizedSpeechToFile })
```

**Method Signature**

```typescript
async synthesizedSpeechToFile(option: { 
  text: string; 
  withCaption?: boolean 
}): Promise<EdgeTtsSynthesizeToFileResult>
```

This method:
1. Validates configuration via `configValid()`
2. Calls `window.electron.edgeTtsSynthesizeToFile()` with current store settings
3. Returns the synthesis result containing duration
4. Throws localized errors on failure

**Sources:** [src/views/Home/components/TtsControl.vue:193-212]()

---

## Data Flow

The complete TTS synthesis flow from user configuration to file generation:

**Complete Synthesis Flow**

```mermaid
sequenceDiagram
    participant User
    participant TtsControl
    participant AppStore
    participant IPC
    participant TtsModule
    participant EdgeTTS
    participant FileSystem
    
    Note over User,EdgeTTS: Initialization Phase
    User->>TtsControl: Component mounted
    TtsControl->>IPC: edgeTtsGetVoiceList()
    IPC->>TtsModule: edgeTtsGetVoiceList()
    TtsModule->>EdgeTTS: getVoices()
    EdgeTTS-->>TtsModule: Voice array
    TtsModule-->>IPC: Voice array
    IPC-->>TtsControl: Voice array
    TtsControl->>AppStore: originalVoicesList = voices
    
    Note over User,FileSystem: Configuration Phase
    User->>TtsControl: Select language, gender, voice, speed
    TtsControl->>AppStore: Store configuration
    
    Note over User,FileSystem: Synthesis Phase
    User->>TtsControl: Trigger synthesis (via Home view)
    TtsControl->>IPC: edgeTtsSynthesizeToFile({text, voice, options, withCaption})
    IPC->>TtsModule: edgeTtsSynthesizeToFile()
    TtsModule->>EdgeTTS: synthesize(text, voice, options)
    EdgeTTS-->>TtsModule: Result object with buffer
    TtsModule->>FileSystem: result.toFile(outputPath)
    
    alt withCaption enabled
        TtsModule->>TtsModule: result.getCaptionSrtString()
        TtsModule->>FileSystem: Write .srt file
    end
    
    TtsModule->>TtsModule: parseBuffer() for duration
    TtsModule-->>IPC: {duration}
    IPC-->>TtsControl: {duration}
    TtsControl-->>User: Synthesis complete
```

**Sources:** [src/views/Home/components/TtsControl.vue:1-218](), [electron/tts/index.ts:1-74]()

---

## File Management Strategy

The TTS module implements a temporary file strategy to avoid cluttering the file system:

**File Path Structure**

```
<Application Temp Directory>/
  └── temp-tts-voice-<setupTime>.mp3
  └── temp-tts-voice-<setupTime>.srt (if captions enabled)
```

**Lifecycle Management**

| Stage | Action | Files |
|-------|--------|-------|
| Synthesis Start | Delete existing temp files | `.mp3` and `.srt` |
| Synthesis Complete | Write new temp files | `.mp3` and optionally `.srt` |
| Application Quit | Delete all temp files | `.mp3` and `.srt` |

**Directory Creation**

The module ensures the output directory exists before writing files:

[electron/tts/index.ts:55-57]()

**Custom Output Paths**

While the default behavior uses temporary files, callers can specify a custom `outputPath` parameter for permanent storage. The Home view orchestrator uses temporary files during the pipeline, and the final video rendering consumes these files without requiring long-term persistence.

**Sources:** [electron/tts/index.ts:16-33](), [electron/tts/index.ts:51-58]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/ipc.ts](electron/ipc.ts)
- [src/store/app.ts](src/store/app.ts)

</details>



## Purpose and Scope

This document describes the SQLite database integration in the AI Short Video Factory application, covering how the database is accessed from both Electron processes, the IPC handlers that expose database operations to the renderer process, and the automatic state persistence mechanism.

For information about how the Pinia store manages application state in memory, see [State Management](#2.5). For details on the IPC communication architecture, see [Inter-Process Communication](#2.4).

---

## SQLite Integration Overview

The application uses SQLite as its embedded database for persistent storage. The database is accessed exclusively from the main process, with the renderer process communicating through IPC handlers. This architecture enforces security by preventing direct file system access from the web-based renderer process.

### Core Database Module

The SQLite module is located in the main process and provides five fundamental operations imported in [electron/ipc.ts:5]():

```
sqQuery, sqInsert, sqUpdate, sqDelete, sqBulkInsertOrUpdate
```

These functions are imported from `./sqlite` and wrapped by IPC handlers to expose them to the renderer process. Each operation accepts parameters from the renderer and returns results or status information.

**Sources:** [electron/ipc.ts:1-8]()

---

## IPC Database Handlers

The database operations are exposed to the renderer process through IPC handlers registered in the `initIPC()` function. Each handler follows a consistent pattern: receive parameters from the renderer, call the corresponding SQLite function, and return the result.

### Handler Registration

The following IPC channels are registered for database operations in [electron/ipc.ts:23-33]():

| IPC Channel | SQLite Function | Purpose |
|-------------|-----------------|---------|
| `sqlite-query` | `sqQuery()` | Execute SELECT queries to retrieve data |
| `sqlite-insert` | `sqInsert()` | Insert new records into tables |
| `sqlite-update` | `sqUpdate()` | Update existing records |
| `sqlite-delete` | `sqDelete()` | Delete records from tables |
| `sqlite-bulk-insert-or-update` | `sqBulkInsertOrUpdate()` | Batch insert or update multiple records |

### Query Handler

```typescript
ipcMain.handle('sqlite-query', (_event, params) => sqQuery(params))
```

The query handler accepts parameters that specify the SQL query and returns matching records. This is used primarily during application initialization to load persisted configuration.

**Source:** [electron/ipc.ts:25]()

### Insert Handler

```typescript
ipcMain.handle('sqlite-insert', (_event, params) => sqInsert(params))
```

The insert handler creates new database records. While the Pinia persistence plugin typically handles configuration saves, this handler is available for custom database operations.

**Source:** [electron/ipc.ts:27]()

### Update Handler

```typescript
ipcMain.handle('sqlite-update', (_event, params) => sqUpdate(params))
```

The update handler modifies existing records. The persistence plugin uses this to update configuration values when they change in the store.

**Source:** [electron/ipc.ts:29]()

### Delete Handler

```typescript
ipcMain.handle('sqlite-delete', (_event, params) => sqDelete(params))
```

The delete handler removes records from the database. This can be used to clear old configuration or temporary data.

**Source:** [electron/ipc.ts:31]()

### Bulk Insert/Update Handler

```typescript
ipcMain.handle('sqlite-bulk-insert-or-update', (_event, params) => sqBulkInsertOrUpdate(params))
```

The bulk handler efficiently processes multiple records in a single transaction, reducing the number of IPC calls and database operations needed for batch updates.

**Source:** [electron/ipc.ts:33]()

---

## IPC Database Communication Flow

```mermaid
sequenceDiagram
    participant Store as "useAppStore<br/>(Pinia Store)"
    participant Persist as "Persistence Plugin"
    participant IPC as "IPC Renderer"
    participant IPCMain as "IPC Main Handler<br/>(electron/ipc.ts)"
    participant SQLite as "SQLite Module<br/>(electron/sqlite)"
    participant DB as "SQLite Database<br/>(Local File)"
    
    Note over Store,DB: Configuration Update Flow
    
    Store->>Store: "updateLLMConfig(newConfig)"
    Store->>Persist: "State Changed"
    Persist->>IPC: "invoke('sqlite-update', params)"
    IPC->>IPCMain: "sqlite-update event"
    IPCMain->>SQLite: "sqUpdate(params)"
    SQLite->>DB: "UPDATE statement"
    DB-->>SQLite: "Success"
    SQLite-->>IPCMain: "Return result"
    IPCMain-->>IPC: "Return value"
    IPC-->>Persist: "Complete"
    
    Note over Store,DB: Configuration Load Flow
    
    Store->>Persist: "Initialize Store"
    Persist->>IPC: "invoke('sqlite-query', params)"
    IPC->>IPCMain: "sqlite-query event"
    IPCMain->>SQLite: "sqQuery(params)"
    SQLite->>DB: "SELECT statement"
    DB-->>SQLite: "Result rows"
    SQLite-->>IPCMain: "Return data"
    IPCMain-->>IPC: "Return value"
    IPC-->>Persist: "Loaded data"
    Persist->>Store: "Hydrate state"
```

**Diagram: Database Communication Pattern**

This sequence diagram illustrates the complete request-response cycle for database operations. All database access is funneled through the IPC layer, ensuring the renderer process never directly accesses the file system.

**Sources:** [electron/ipc.ts:23-33](), [src/store/app.ts:108-113]()

---

## State Persistence Pattern

The Pinia store uses a persistence plugin that automatically syncs store state with the SQLite database. This provides transparent persistence without requiring manual database calls throughout the application.

### Persistence Configuration

The `useAppStore` is configured with automatic persistence in [src/store/app.ts:108-113]():

```typescript
{
  persist: {
    omit: ['genderList', 'speedList', 'autoBatch', 'renderStatus'],
  },
}
```

This configuration specifies that all store properties should be persisted except for the four listed fields in the `omit` array. The omitted fields are either derived data or temporary runtime state that should not persist across application restarts.

### Persisted State

The following state is automatically persisted to SQLite:

| State Property | Type | Purpose |
|----------------|------|---------|
| `locale` | `string` | User's selected language (zh-CN or en) |
| `prompt` | `string` | Last entered text generation prompt |
| `llmConfig` | `object` | LLM API configuration (model, URL, key) |
| `videoAssetsFolder` | `string` | Selected video assets directory path |
| `videoExportFolder` | `string` | Output video directory path |
| `originalVoicesList` | `EdgeTTSVoice[]` | Cached TTS voice list |
| `language` | `string` | Selected TTS language |
| `gender` | `string` | Selected voice gender filter |
| `voice` | `EdgeTTSVoice` | Selected TTS voice configuration |
| `speed` | `number` | TTS speech rate adjustment |
| `tryListeningText` | `string` | Text for voice preview |
| `renderConfig` | `object` | Video rendering configuration |

**Sources:** [src/store/app.ts:18-106]()

### Non-Persisted State

The following state is ephemeral and resets on application restart:

- **`genderList`**: Static list of gender options, rebuilt on initialization
- **`speedList`**: Static list of speed options, rebuilt on initialization  
- **`autoBatch`**: Runtime toggle for continuous rendering mode
- **`renderStatus`**: Current pipeline status (RenderStatus enum), resets to `None`

**Sources:** [src/store/app.ts:110]()

---

## State Hydration and Persistence Flow

```mermaid
graph TD
    subgraph "Application Startup"
        AppStart["Application Launch"]
        StoreInit["Pinia Store<br/>Initialization"]
        PersistLoad["Persistence Plugin<br/>Load Phase"]
        DBQuery["IPC: sqlite-query"]
        SQLiteRead["SQLite Module<br/>sqQuery()"]
        DBFile[(SQLite Database)]
        Hydrate["Store State<br/>Hydration"]
        UIRender["UI Renders with<br/>Persisted Config"]
    end
    
    subgraph "Runtime Updates"
        UserAction["User Changes<br/>Configuration"]
        StoreUpdate["Store Mutation<br/>(e.g. updateLLMConfig)"]
        PersistWatch["Persistence Plugin<br/>Watch Triggered"]
        DBUpdate["IPC: sqlite-update"]
        SQLiteWrite["SQLite Module<br/>sqUpdate()"]
        DBWriteFile[(SQLite Database)]
    end
    
    AppStart --> StoreInit
    StoreInit --> PersistLoad
    PersistLoad --> DBQuery
    DBQuery --> SQLiteRead
    SQLiteRead --> DBFile
    DBFile --> SQLiteRead
    SQLiteRead --> DBQuery
    DBQuery --> PersistLoad
    PersistLoad --> Hydrate
    Hydrate --> UIRender
    
    UserAction --> StoreUpdate
    StoreUpdate --> PersistWatch
    PersistWatch --> DBUpdate
    DBUpdate --> SQLiteWrite
    SQLiteWrite --> DBWriteFile
```

**Diagram: State Lifecycle - Hydration and Persistence**

This diagram shows two distinct flows: the startup hydration flow (top) where persisted state is loaded from the database and applied to the store, and the runtime persistence flow (bottom) where store mutations automatically trigger database updates.

**Sources:** [src/store/app.ts:108-113](), [electron/ipc.ts:25-33]()

---

## Database Operation Patterns

### Configuration Save Pattern

When a user updates configuration through the UI:

1. UI component calls a store mutation (e.g., `updateLLMConfig()`)
2. Store updates the reactive state
3. Persistence plugin detects the state change
4. Plugin invokes `sqlite-update` via IPC
5. Main process updates the database
6. No confirmation needed - operation is fire-and-forget

### Configuration Load Pattern

During application initialization:

1. Pinia store is created
2. Persistence plugin initialization runs
3. Plugin invokes `sqlite-query` via IPC
4. Main process reads all persisted records
5. Plugin hydrates store state with database values
6. UI components reactively update with loaded configuration

### Selective Persistence

The `omit` array in [src/store/app.ts:110]() implements selective persistence:

```typescript
omit: ['genderList', 'speedList', 'autoBatch', 'renderStatus']
```

This prevents unnecessary database writes for static reference data and runtime-only state. The `genderList` and `speedList` are hardcoded options that don't need persistence. The `autoBatch` and `renderStatus` are session-specific and should reset to default values on application restart.

**Sources:** [src/store/app.ts:47-72]()

---

## Database Architecture Diagram

```mermaid
graph TB
    subgraph "Renderer Process"
        VueComponents["Vue Components<br/>(UI Layer)"]
        PiniaStore["useAppStore<br/>(src/store/app.ts)"]
        PersistPlugin["Pinia Persistence<br/>Plugin"]
        IPCRenderer["Electron IPC<br/>Renderer API"]
    end
    
    subgraph "IPC Bridge"
        IPCChannel["IPC Channels:<br/>- sqlite-query<br/>- sqlite-insert<br/>- sqlite-update<br/>- sqlite-delete<br/>- sqlite-bulk-insert-or-update"]
    end
    
    subgraph "Main Process"
        IPCHandlers["IPC Handlers<br/>(electron/ipc.ts:23-33)"]
        SQLiteModule["SQLite Module<br/>(electron/sqlite)"]
        DBFile[(SQLite Database<br/>Local File)]
    end
    
    VueComponents -->|"Read/Write State"| PiniaStore
    PiniaStore <-->|"Auto Sync"| PersistPlugin
    PersistPlugin -->|"invoke(channel, params)"| IPCRenderer
    IPCRenderer -->|"IPC Message"| IPCChannel
    IPCChannel -->|"ipcMain.handle()"| IPCHandlers
    IPCHandlers -->|"sqQuery()<br/>sqInsert()<br/>sqUpdate()<br/>sqDelete()<br/>sqBulkInsertOrUpdate()"| SQLiteModule
    SQLiteModule <-->|"SQL Operations"| DBFile
    
    IPCHandlers -.->|"Return Value"| IPCChannel
    IPCChannel -.->|"Promise Result"| IPCRenderer
    IPCRenderer -.->|"Data"| PersistPlugin
```

**Diagram: Complete Database Layer Architecture**

This architecture diagram shows the complete data persistence stack, from Vue components through the Pinia store, persistence plugin, IPC bridge, and finally to the SQLite database in the main process. The solid arrows represent the request flow, while dashed arrows show the response path.

**Sources:** [electron/ipc.ts:1-33](), [src/store/app.ts:15-113]()

---

## Summary

The database layer provides transparent persistence for application configuration through a three-tier architecture:

1. **SQLite Module** - Core database operations in the main process
2. **IPC Handlers** - Secure bridge exposing database operations to the renderer
3. **Pinia Persistence Plugin** - Automatic synchronization between reactive state and database

This design enforces Electron security best practices by isolating file system access in the main process while providing a seamless persistence experience for the Vue frontend. Configuration changes are automatically persisted without requiring explicit save actions, and the application state is fully restored on startup.

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/main.ts](electron/main.ts)
- [locales/en/common.json](locales/en/common.json)
- [locales/zh-CN/common.json](locales/zh-CN/common.json)
- [src/assets/base.scss](src/assets/base.scss)
- [src/layout/default.vue](src/layout/default.vue)

</details>



## Purpose and Scope

This document describes the internationalization (i18n) architecture that enables the AI Short Video Factory application to support multiple languages across both Electron processes. The system uses i18next as the core translation framework and maintains synchronized language state between the main process (native menus) and renderer process (Vue UI).

For information about state persistence and configuration storage, see [State Management](#2.5). For details about the Vue application and plugin initialization, see [Renderer Process and Vue Application](#2.3).

---

## Architecture Overview

The internationalization system operates in both Electron processes with separate i18next instances that are kept synchronized through IPC communication. Translation files are loaded from JSON files in the `locales/` directory, and language preferences are persisted to SQLite for consistency across sessions.

### Dual-Process i18n Architecture Diagram

```mermaid
graph TB
    subgraph LocaleFiles["Translation Files"]
        ZhCN["locales/zh-CN/common.json"]
        EnUS["locales/en/common.json"]
    end
    
    subgraph MainProcess["Main Process (Node.js)"]
        MainI18n["electron/i18n/index.ts<br/>i18next instance"]
        InitI18n["initI18n()"]
        ChangeAppLang["changeAppLanguage(code)"]
        BuildMenu["buildMenu()<br/>electron/main.ts:73-159"]
        AppMenu["Native Application Menu"]
        
        InitI18n -->|"initializes"| MainI18n
        MainI18n -->|"loads"| ZhCN
        MainI18n -->|"loads"| EnUS
        ChangeAppLang -->|"calls"| MainI18n
        MainI18n -->|"i18next.t()"| BuildMenu
        BuildMenu -->|"Menu.buildFromTemplate()"| AppMenu
    end
    
    subgraph RendererProcess["Renderer Process (Vue.js)"]
        RendererI18n["src/i18n.ts<br/>i18next instance"]
        I18NextVue["I18NextVue plugin"]
        LayoutComp["src/layout/default.vue:64-69<br/>handleChangeLanguage"]
        Components["Vue Components<br/>useTranslation()"]
        
        RendererI18n -->|"provides"| I18NextVue
        I18NextVue -->|"t() function"| Components
        LayoutComp -->|"window.i18n.changeLanguage()"| RendererI18n
    end
    
    subgraph IPCLayer["IPC Bridge"]
        IPCHandler["electron/ipc.ts<br/>i18n-changeLanguage"]
    end
    
    subgraph Persistence["State Persistence"]
        AppStore["useAppStore<br/>locale property"]
        SQLite["SQLite Database"]
        
        AppStore -->|"persists to"| SQLite
    end
    
    LayoutComp -->|"IPC invoke"| IPCHandler
    IPCHandler -->|"notify main"| ChangeAppLang
    IPCHandler -->|"notify renderer"| RendererI18n
    ChangeAppLang -->|"triggers"| BuildMenu
    
    AppStore -.->|"reads/writes"| RendererI18n
    AppStore -.->|"reads/writes"| MainI18n
```

**Sources:** [electron/main.ts:8-10](), [electron/main.ts:73-159](), [electron/main.ts:184-190](), [src/layout/default.vue:52-69]()

---

## Translation File Structure

Translation files are organized in a hierarchical JSON structure located at `locales/{language-code}/common.json`. The system currently supports Chinese (`zh-CN`) and English (`en`).

### Translation Key Organization

| Section | Purpose | Example Keys |
|---------|---------|--------------|
| `app` | Application-level strings | `app.name` |
| `menu` | Native menu translations | `menu.app.about`, `menu.edit.undo` |
| `common` | Shared UI elements | `common.buttons.save`, `common.states.noData` |
| `emptyStates` | Empty state messages | `emptyStates.noContent` |
| `dialogs` | Dialog titles | `dialogs.selectAssetsFolder` |
| `footer` | Footer content | `footer.poweredBy` |
| `features` | Feature-specific translations | `features.llm.config.promptLabel` |

### Feature-Specific Namespaces Diagram

```mermaid
graph LR
    Features["features"]
    
    LLM["llm"]
    TTS["tts"]
    Assets["assets"]
    Render["render"]
    
    LLMConfig["config"]
    LLMErrors["errors"]
    LLMSuccess["success"]
    
    TTSConfig["config"]
    TTSErrors["errors"]
    TTSInfo["info"]
    
    Features --> LLM
    Features --> TTS
    Features --> Assets
    Features --> Render
    
    LLM --> LLMConfig
    LLM --> LLMErrors
    LLM --> LLMSuccess
    
    TTS --> TTSConfig
    TTS --> TTSErrors
    TTS --> TTSInfo
```

The `features` section contains deeply nested translations organized by feature (llm, tts, assets, render) and message category (config, errors, success, info, status).

**Sources:** [locales/zh-CN/common.json:1-177](), [locales/en/common.json:1-177]()

---

## Main Process Internationalization

The main process uses i18next to translate native application menus and system-level messages. The i18n system is initialized early in the application lifecycle before window creation.

### Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant AppReady as "app.whenReady()"
    participant InitI18n as "initI18n()"
    participant I18nextMain as "i18next (main)"
    participant SQLite as "SQLite DB"
    participant BuildMenu as "buildMenu()"
    participant NativeMenu as "Native Menu"
    
    AppReady->>InitI18n: "call"
    InitI18n->>SQLite: "read locale preference"
    SQLite-->>InitI18n: "return saved locale"
    InitI18n->>I18nextMain: "init({ lng, resources })"
    I18nextMain->>I18nextMain: "load translation files"
    AppReady->>BuildMenu: "call"
    BuildMenu->>I18nextMain: "i18next.t('menu.app.about')"
    I18nextMain-->>BuildMenu: "translated string"
    BuildMenu->>NativeMenu: "Menu.setApplicationMenu()"
    
    Note over I18nextMain,BuildMenu: "on languageChanged event"
    I18nextMain->>BuildMenu: "rebuild menu"
```

**Sources:** [electron/main.ts:182-190](), [electron/main.ts:8-10]()

### Menu Translation Implementation

The `buildMenu()` function constructs the native application menu using translated strings. Each menu item's label is dynamically translated using `i18next.t()`.

Key implementation details in [electron/main.ts:73-159]():

- **Line 79**: Application name translation - `i18next.t('app.name')`
- **Lines 82-96**: macOS-specific app menu with platform conditional
- **Lines 101-110**: Language submenu with radio buttons mapped from `i18nLanguages`
- **Lines 112-122**: Edit menu with standard shortcuts (undo, redo, cut, copy, paste, selectAll)
- **Lines 124-133**: View menu with zoom controls
- **Lines 106-108**: Language change handler calls `changeAppLanguage(lng.code)`

The menu is rebuilt automatically when the language changes via the event listener at [electron/main.ts:188-190]():

```typescript
i18next.on('languageChanged', () => {
  buildMenu()
})
```

**Sources:** [electron/main.ts:73-159](), [electron/main.ts:188-190]()

---

## Renderer Process Internationalization

The renderer process uses i18next integrated with Vue through the `I18NextVue` plugin. This provides the `useTranslation()` composable and reactive translation updates across all Vue components.

### Vue Plugin Integration Diagram

```mermaid
graph TB
    subgraph VueApp["Vue Application Setup"]
        MainTS["src/main.ts"]
        I18nTS["src/i18n.ts"]
        I18NextPlugin["I18NextVue.install()"]
    end
    
    subgraph Components["Component Tree"]
        Layout["src/layout/default.vue"]
        Home["Home View"]
        TextGen["TextGenerate"]
        TTS["TtsControl"]
        VideoMgr["VideoManage"]
    end
    
    subgraph Composable["Translation API"]
        UseTranslation["useTranslation()"]
        TFunction["t(key, options)"]
        I18NextObj["i18next object"]
    end
    
    I18nTS -->|"creates instance"| I18NextPlugin
    MainTS -->|"app.use()"| I18NextPlugin
    I18NextPlugin -->|"provides"| UseTranslation
    
    Layout -->|"destructure"| UseTranslation
    Home -->|"destructure"| UseTranslation
    TextGen -->|"destructure"| UseTranslation
    TTS -->|"destructure"| UseTranslation
    VideoMgr -->|"destructure"| UseTranslation
    
    UseTranslation -->|"returns"| TFunction
    UseTranslation -->|"returns"| I18NextObj
```

**Sources:** [src/layout/default.vue:52-55]()

### Language Selector Component

The default layout component provides an in-app language selector that allows users to change the language without navigating to the native menu. This component is located in [src/layout/default.vue:9-32]().

Component structure:

- **Menu Trigger**: Icon button with translate icon (`mdi-translate`) [lines 11-13]()
- **Language List**: Displays all available languages from `i18nLanguages` array [lines 22-25]()
- **Active State**: Marks current language with `i18next.language` [line 18]()
- **Change Handler**: `handleChangeLanguage` function [lines 64-69]()

The change handler implementation:

```typescript
const handleChangeLanguage = (lng: unknown) => {
  console.log('handleChangeLanguage', lng)
  if ((lng as string[])[0]) {
    window.i18n.changeLanguage((lng as string[])[0])
  }
}
```

This calls `window.i18n.changeLanguage()`, which is an IPC bridge method exposed through the preload script.

**Sources:** [src/layout/default.vue:9-32](), [src/layout/default.vue:64-69]()

---

## Language Synchronization Mechanism

Language changes must be synchronized across both processes to ensure consistency between the native menu and the web UI. This is achieved through IPC communication.

### Bidirectional Sync Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant LayoutUI as "Layout Component<br/>(Renderer)"
    participant NativeMenu as "Native Menu<br/>(Main)"
    participant IPC as "IPC Bridge"
    participant MainI18n as "i18next (Main)"
    participant RendererI18n as "i18next (Renderer)"
    participant AppStore as "useAppStore"
    participant SQLite as "SQLite DB"
    
    alt User changes via UI
        User->>LayoutUI: "select language"
        LayoutUI->>IPC: "window.i18n.changeLanguage(code)"
        IPC->>MainI18n: "changeAppLanguage(code)"
        MainI18n->>MainI18n: "i18next.changeLanguage()"
        MainI18n-->>NativeMenu: "languageChanged event"
        NativeMenu->>NativeMenu: "buildMenu()"
        IPC->>RendererI18n: "notify renderer"
        RendererI18n->>RendererI18n: "changeLanguage()"
        RendererI18n->>AppStore: "update locale"
        AppStore->>SQLite: "persist locale"
    end
    
    alt User changes via Native Menu
        User->>NativeMenu: "select language"
        NativeMenu->>MainI18n: "changeAppLanguage(code)"
        MainI18n->>MainI18n: "i18next.changeLanguage()"
        MainI18n-->>NativeMenu: "languageChanged event"
        NativeMenu->>NativeMenu: "buildMenu()"
        MainI18n->>IPC: "notify renderer"
        IPC->>RendererI18n: "changeLanguage()"
        RendererI18n->>AppStore: "update locale"
        AppStore->>SQLite: "persist locale"
    end
```

**Sources:** [electron/main.ts:106-108](), [electron/main.ts:188-190](), [src/layout/default.vue:64-69]()

### IPC Handler Implementation

The IPC bridge provides the `i18n-changeLanguage` channel that handles language change requests from the renderer process. The handler must:

1. Update the main process i18next instance
2. Trigger menu rebuild via the `languageChanged` event
3. Notify the renderer process to update its instance
4. Persist the new locale to SQLite via the app store

This ensures both native menus and web UI remain synchronized regardless of which interface initiates the change.

**Sources:** Referenced from high-level architecture diagram

---

## Translation Usage Patterns

Components access translations using consistent patterns throughout the application. The `useTranslation()` composable provides two key properties.

### Translation Function (`t`)

The `t` function accepts a translation key and optional interpolation parameters:

```typescript
const { t } = useTranslation()

// Simple translation
const label = t('common.buttons.save')  // Returns: "保存" or "Save"

// Nested key access
const errorMsg = t('features.llm.errors.connectionFailed')

// Document title in layout
document.title = t('app.name')  // [src/layout/default.vue:59]()
```

### i18next Object Access

Direct access to the i18next instance is available for advanced operations:

```typescript
const { i18next } = useTranslation()

// Get current language code
const currentLang = i18next.language  // [src/layout/default.vue:18]()

// Check language in conditionals
if (i18next.language === 'zh-CN') {
  // Chinese-specific logic
}
```

**Sources:** [src/layout/default.vue:52-59]()

---

## Language Configuration

The system defines available languages through a shared configuration array `i18nLanguages`, which is imported from `electron/i18n/common-options`. This array is used by both processes to maintain consistency.

### Language Definition Structure Diagram

```mermaid
graph LR
    CommonOptions["electron/i18n/common-options.ts"]
    
    subgraph LanguageArray["i18nLanguages[]"]
        LangZhCN["{ code: 'zh-CN',<br/>name: '简体中文' }"]
        LangEn["{ code: 'en',<br/>name: 'English' }"]
    end
    
    subgraph MainProcess["Main Process Usage"]
        MenuLang["Language submenu<br/>electron/main.ts:102-109"]
    end
    
    subgraph Renderer["Renderer Process Usage"]
        LayoutLang["Language selector<br/>src/layout/default.vue:22-30"]
    end
    
    CommonOptions --> LangZhCN
    CommonOptions --> LangEn
    
    LangZhCN --> MenuLang
    LangEn --> MenuLang
    LangZhCN --> LayoutLang
    LangEn --> LayoutLang
```

Each language object contains:
- `code`: The locale identifier (e.g., `zh-CN`, `en`)
- `name`: The display name in the language selector (e.g., `简体中文`, `English`)

**Sources:** [electron/main.ts:10](), [electron/main.ts:102-109](), [src/layout/default.vue:22-30](), [src/layout/default.vue:53]()

---

## State Persistence

Language preferences are persisted to SQLite through the Pinia app store. This ensures the selected language is retained across application sessions.

### Persistence Flow

| Step | Component | Action |
|------|-----------|--------|
| 1 | User | Selects new language |
| 2 | Language handler | Calls `i18next.changeLanguage(code)` |
| 3 | App Store | Updates `locale` property |
| 4 | Store persistence | Writes to SQLite via IPC |
| 5 | Next launch | `initI18n()` reads saved locale from database |

The app store's `locale` property is automatically synchronized with SQLite, enabling seamless restoration of user preferences on application startup.

**Sources:** Referenced from high-level architecture diagram

---

## Translation Key Naming Conventions

The codebase follows consistent naming patterns for translation keys:

### Key Format Table

| Category | Format | Examples |
|----------|--------|----------|
| Menu Keys | `menu.{section}.{item}` | `menu.app.quit`, `menu.edit.copy`, `menu.view.toggleFullscreen` |
| Common UI Elements | `common.{category}.{element}` | `common.buttons.save`, `common.states.noData` |
| Feature-Specific Keys | `features.{feature}.{category}.{key}` | `features.llm.config.apiUrl`, `features.tts.errors.synthesisFailed` |
| Status Messages | `features.{feature}.{messageType}.{key}` | `features.render.status.rendering`, `features.assets.success.loadSucceeded` |

### Message Type Categories

- `config`: Configuration labels and options
- `errors`: Error messages
- `success`: Success notifications
- `info`: Informational messages
- `status`: Pipeline status descriptions

This hierarchical structure enables logical grouping and prevents key collisions across different features.

**Sources:** [locales/zh-CN/common.json:1-177](), [locales/en/common.json:1-177]()

---

## Dynamic Document Title

The application dynamically sets the document title based on the current language. This occurs in the default layout component immediately after the translation composable is initialized.

Implementation at [src/layout/default.vue:59]():

```typescript
const { i18next, t } = useTranslation()
document.title = t('app.name')
```

This ensures the browser window title reflects the localized application name:
- **Chinese**: "AI Short Video Factory - 短视频工厂"
- **English**: "AI Short Video Factory"

**Sources:** [src/layout/default.vue:52-59](), [locales/zh-CN/common.json:2-4](), [locales/en/common.json:2-4]()

---

## Extension Considerations

Adding new languages requires:

1. **Create translation file**: Add `locales/{language-code}/common.json` with complete translation set matching the structure of existing files
2. **Update language array**: Add language entry to `i18nLanguages` in `electron/i18n/common-options`
3. **No code changes required**: The system automatically discovers and loads new languages

The architecture supports unlimited languages without modifying component code, as both the menu builder [electron/main.ts:102-109]() and language selector [src/layout/default.vue:22-30]() dynamically iterate over the `i18nLanguages` array.

**Sources:** [electron/main.ts:102-109](), [src/layout/default.vue:22-30]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/main.ts](electron/main.ts)
- [index.html](index.html)
- [src/App.vue](src/App.vue)
- [src/assets/base.scss](src/assets/base.scss)
- [src/layout/default.vue](src/layout/default.vue)
- [src/main.ts](src/main.ts)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

This document describes the Vue.js-based user interface architecture of the AI Short Video Factory application. It covers the component hierarchy, layout structure, individual component responsibilities, and user interaction patterns in the renderer process.

For information about the main process window management and native menus, see [Application Architecture](#2). For state management details, see [State Management](#2.5). For the complete video generation workflow coordinated by these components, see [Video Generation Pipeline](#3).

---

## Component Architecture Overview

The application uses Vue 3 with Vuetify for UI components, vue-toastification for notifications, and Pinia for state management. The interface consists of a frameless window with custom controls, a main orchestrator view, and four specialized components that handle distinct stages of video generation.

### Component Hierarchy

```mermaid
graph TB
    App["App.vue<br/>(Root)"]
    Layout["default.vue<br/>(Layout Container)"]
    HomeView["Home/index.vue<br/>(Orchestrator)"]
    
    subgraph "Window Controls"
        Logo["Application Logo"]
        LangSelector["Language Selector<br/>(v-menu)"]
        WinControls["Window Controls<br/>(Min/Max/Close)"]
    end
    
    subgraph "Specialized Components"
        TextGen["TextGenerate.vue<br/>(LLM Interface)"]
        VideoMgmt["VideoManage.vue<br/>(Asset Management)"]
        TtsCtrl["TtsControl.vue<br/>(Speech Synthesis)"]
        VideoRender["VideoRender.vue<br/>(Render Control)"]
    end
    
    subgraph "Infrastructure"
        Router["Vue Router"]
        Store["Pinia Store<br/>(useAppStore)"]
        Toast["vue-toastification"]
        Vuetify["Vuetify Components"]
        I18n["I18NextVue Plugin"]
    end
    
    App --> Router
    Router --> Layout
    Layout --> Logo
    Layout --> LangSelector
    Layout --> WinControls
    Layout --> HomeView
    
    HomeView --> TextGen
    HomeView --> VideoMgmt
    HomeView --> TtsCtrl
    HomeView --> VideoRender
    
    HomeView --> Store
    HomeView --> Toast
    
    LangSelector --> I18n
    TextGen --> Vuetify
    VideoMgmt --> Vuetify
    TtsCtrl --> Vuetify
    VideoRender --> Vuetify
```

**Sources:** [src/App.vue:1-11](), [src/layout/default.vue:1-147](), [src/views/Home/index.vue:1-29](), [src/main.ts:1-62]()

---

## Vue Application Initialization

The application bootstrap process initializes plugins, establishes IPC communication, and mounts the Vue application.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as main.ts
    participant Vuetify as Vuetify Plugin
    participant Toast as vue-toastification
    participant Router as Vue Router
    participant Store as Pinia Store
    participant I18n as i18next
    participant App as Vue Application
    participant IPC as IPC Bridge
    
    Main->>Vuetify: createVuetify({components, directives})
    Main->>Toast: app.use(Toast, {position: 'bottom-left'})
    Main->>Router: app.use(router)
    Main->>Store: app.use(store)
    Main->>I18n: i18nInitialized()
    I18n-->>Main: Promise resolved
    Main->>I18n: app.use(I18NextVue, {i18next})
    Main->>App: app.mount('#app')
    App->>IPC: Listen 'main-process-message'
    App->>IPC: Listen 'i18n-changeLanguage'
    IPC-->>Store: updateLocale(lng)
```

**Sources:** [src/main.ts:23-61]()

### Plugin Configuration

| Plugin | Configuration | Purpose |
|--------|---------------|---------|
| `Vuetify` | Material Design Icons (mdi) | UI component library |
| `vue-toastification` | Position: bottom-left, pauseOnFocusLoss: false | User notifications |
| `Vue Router` | Default configuration | View navigation |
| `Pinia` | Default store | State management |
| `I18NextVue` | i18next instance | Internationalization |

**Sources:** [src/main.ts:23-44]()

---

## Layout Container System

The `default.vue` layout provides a frameless window with custom controls, application branding, and navigation structure.

### Layout Structure

The layout implements a custom title bar for the frameless Electron window, consisting of three main regions:

```mermaid
graph LR
    Container["Layout Container<br/>(100vw × 100vh)"]
    
    subgraph "Title Bar (40px height)"
        Logo["Logo + App Name<br/>(left aligned)"]
        Controls["Control Bar<br/>(right aligned)"]
    end
    
    subgraph "Control Bar Elements"
        LangBtn["Language Selector<br/>(v-menu + v-list)"]
        MinBtn["Minimize Button<br/>(window.electron.winMin)"]
        MaxBtn["Maximize Button<br/>(window.electron.winMax)"]
        CloseBtn["Close Button<br/>(window.electron.winClose)"]
    end
    
    Content["RouterView<br/>(Main Content)"]
    
    Container --> Logo
    Container --> Controls
    Container --> Content
    
    Controls --> LangBtn
    Controls --> MinBtn
    Controls --> MaxBtn
    Controls --> CloseBtn
```

**Sources:** [src/layout/default.vue:1-147]()

### Window Control Implementation

The layout implements custom window controls by calling IPC methods exposed through the preload script:

| Button | Icon | IPC Method | Functionality |
|--------|------|------------|---------------|
| Minimize | `mdi-window-minimize` | `window.electron.winMin()` | Minimizes window |
| Maximize | `mdi-window-maximize` / `mdi-window-restore` | `window.electron.winMax()` | Toggles maximize state |
| Close | `mdi-window-close` | `window.electron.winClose()` | Closes application |

The maximize button dynamically switches icons based on window state, tracked through a `windowIsMaxed` ref that updates on window resize events [src/layout/default.vue:62-73]().

### Language Selection Interface

The language selector uses a Vuetify `v-menu` component with an activatable `v-list`:

```
<v-menu location="bottom right">
  <v-list :activated="i18next.language" @update:activated="handleChangeLanguage">
    <v-list-item v-for="item in i18nLanguages" :value="item.code">
```

When a language is selected, the `handleChangeLanguage` method invokes `window.i18n.changeLanguage()` [src/layout/default.vue:64-69](), which triggers IPC synchronization to update both renderer and main process language settings.

**Sources:** [src/layout/default.vue:7-44](), [src/layout/default.vue:64-83]()

---

## Home View Orchestrator

The Home view (`src/views/Home/index.vue`) serves as the central coordinator for the video generation pipeline, managing component lifecycles, status transitions, and error handling.

### Layout Structure

The Home view divides the screen into three equal columns:

```mermaid
graph TB
    HomeView["Home View Container<br/>(Full Height)"]
    
    subgraph "Left Column (33%)"
        TextGen["TextGenerate Component<br/>ref='TextGenerateInstance'"]
    end
    
    subgraph "Middle Column (33%)"
        VideoMgmt["VideoManage Component<br/>ref='VideoManageInstance'"]
    end
    
    subgraph "Right Column (33%)"
        TtsCtrl["TtsControl Component<br/>ref='TtsControlInstance'"]
        Render["VideoRender Component<br/>(No ref needed)"]
    end
    
    HomeView --> TextGen
    HomeView --> VideoMgmt
    HomeView --> TtsCtrl
    HomeView --> Render
```

**Sources:** [src/views/Home/index.vue:2-28]()

### Component Reference Pattern

The Home view accesses child component methods through template refs:

```typescript
const TextGenerateInstance = ref<InstanceType<typeof TextGenerate> | null>()
const VideoManageInstance = ref<InstanceType<typeof VideoManage> | null>()
const TtsControlInstance = ref<InstanceType<typeof TtsControl> | null>()
```

These refs enable method invocation on child components:
- `TextGenerateInstance.value?.getCurrentOutputText()`
- `TextGenerateInstance.value?.handleGenerate()`
- `TtsControlInstance.value?.synthesizedSpeechToFile()`
- `VideoManageInstance.value?.getVideoSegments()`

**Sources:** [src/views/Home/index.vue:50-52]()

### Render Pipeline Orchestration

The `handleRenderVideo` method implements the complete four-stage pipeline:

```mermaid
stateDiagram-v2
    [*] --> Validate: handleRenderVideo()
    Validate --> GenerateText: Validation passed
    Validate --> [*]: Validation failed (toast.warning)
    
    GenerateText --> SynthesizedSpeech: Text generated
    GenerateText --> [*]: User cancels
    
    SynthesizedSpeech --> SegmentVideo: Audio ready (duration > 0)
    SynthesizedSpeech --> Failed: Duration = 0 or undefined
    
    SegmentVideo --> Rendering: Segments computed
    SegmentVideo --> [*]: User cancels
    
    Rendering --> Completed: FFmpeg success
    Rendering --> Failed: FFmpeg error
    
    Completed --> GenerateText: autoBatch enabled
    Completed --> [*]: autoBatch disabled
    
    Failed --> [*]: Error displayed
```

**Sources:** [src/views/Home/index.vue:53-196]()

### Status Transition Management

The orchestrator updates `appStore.renderStatus` at each pipeline stage:

| Stage | RenderStatus Value | Component Method Invoked |
|-------|-------------------|--------------------------|
| Validation | N/A | Configuration checks |
| Stage 1 | `RenderStatus.GenerateText` | `TextGenerateInstance.value?.handleGenerate()` |
| Stage 2 | `RenderStatus.SynthesizedSpeech` | `TtsControlInstance.value?.synthesizedSpeechToFile()` |
| Stage 3 | `RenderStatus.SegmentVideo` | `VideoManageInstance.value?.getVideoSegments()` |
| Stage 4 | `RenderStatus.Rendering` | `window.electron.renderVideo()` |
| Success | `RenderStatus.Completed` | N/A |
| Error | `RenderStatus.Failed` | N/A |
| Cancel | `RenderStatus.None` | N/A |

Each status update enables conditional UI rendering through component `:disabled` props [src/views/Home/index.vue:11-24]().

**Sources:** [src/views/Home/index.vue:106-163]()

### Component Disabling Logic

Components are disabled during their respective execution stages:

```vue
<TextGenerate :disabled="appStore.renderStatus === RenderStatus.GenerateText" />
<VideoManage :disabled="appStore.renderStatus === RenderStatus.SegmentVideo" />
<TtsControl :disabled="appStore.renderStatus === RenderStatus.SynthesizedSpeech" />
```

This prevents user modifications during processing and provides visual feedback through the disabled state.

**Sources:** [src/views/Home/index.vue:11-24]()

---

## Error Handling and User Feedback

The Home view implements comprehensive error handling using toast notifications with custom action components.

### Error Display Pattern

Errors are displayed using the `ActionToastEmbed` component rendered through Vue's `h()` function:

```mermaid
graph LR
    Error["Error Caught"]
    Toast["toast.error()"]
    VNode["h(ActionToastEmbed)"]
    Display["Toast UI"]
    Action["Copy Error Button"]
    Clipboard["navigator.clipboard"]
    
    Error --> Toast
    Toast --> VNode
    VNode --> Display
    Display --> Action
    Action --> Clipboard
    Clipboard --> SuccessToast["toast.success()"]
```

**Sources:** [src/views/Home/index.vue:170-194]()

### Error Information Structure

The error toast displays:

| Field | Source | Example |
|-------|--------|---------|
| `message` | i18n translation key | `t('features.render.errors.failed')` |
| `detail` | `error?.error?.message \|\| error?.message \|\| error` | FFmpeg error output |
| `actionText` | i18n translation key | `t('common.buttons.copyErrorDetail')` |

When the user clicks the action button, the error is serialized to JSON and copied to clipboard [src/views/Home/index.vue:182-190]().

### Cancel Operation Handling

The `handleCancelRender` method terminates the current pipeline stage:

```typescript
const handleCancelRender = () => {
  switch (appStore.renderStatus) {
    case RenderStatus.GenerateText:
      TextGenerateInstance.value?.handleStopGenerate()
      break
    case RenderStatus.Rendering:
      window.ipcRenderer.send('cancel-render-video')
      break
    // Other stages: no-op
  }
  appStore.updateRenderStatus(RenderStatus.None)
  toast.info(t('features.render.info.canceled'))
}
```

Only the text generation and rendering stages support cancellation [src/views/Home/index.vue:197-219]().

**Sources:** [src/views/Home/index.vue:197-219]()

---

## Toast Notification System

The application uses `vue-toastification` for user feedback throughout the interface.

### Toast Configuration

Toast notifications are configured with the following settings:

```typescript
app.use(Toast, {
  position: 'bottom-left',
  pauseOnFocusLoss: false,
  closeOnClick: false,
} as PluginOptions)
```

**Sources:** [src/main.ts:38-42]()

### Toast Usage Pattern

Components access the toast API through the `useToast()` composable:

```typescript
const toast = useToast()

// Success notification
toast.success(t('features.render.success.succeeded'))

// Warning notification
toast.warning(t('features.render.errors.outputFileNameRequired'))

// Info notification
toast.info(t('features.render.info.canceled'))

// Error notification with custom component
toast.error({
  component: {
    render: () => h(ActionToastEmbed, { /* props */ })
  }
})
```

**Sources:** [src/views/Home/index.vue:45-100]()

### ActionToastEmbed Component

This custom component renders error details with a copy action:

```mermaid
graph TB
    ActionToast["ActionToastEmbed Component"]
    
    subgraph "Props"
        Message["message: string"]
        Detail["detail: string"]
        ActionText["actionText: string"]
    end
    
    subgraph "Layout"
        Display["Message + Detail Display"]
        Button["Action Button"]
    end
    
    subgraph "Event"
        Trigger["onActionTrigger()"]
        Copy["Copy to clipboard"]
        Success["Show success toast"]
    end
    
    ActionToast --> Message
    ActionToast --> Detail
    ActionToast --> ActionText
    
    Message --> Display
    Detail --> Display
    ActionText --> Button
    
    Button --> Trigger
    Trigger --> Copy
    Copy --> Success
```

The component is referenced but not defined in the provided files. It is imported from `@/components/ActionToastEmbed.vue` [src/views/Home/index.vue:42]().

**Sources:** [src/views/Home/index.vue:82-98]()

---

## Component Communication Patterns

### Parent-to-Child Method Invocation

The Home view uses template refs to invoke methods on child components:

| Component | Ref Variable | Methods Called |
|-----------|--------------|----------------|
| TextGenerate | `TextGenerateInstance` | `getCurrentOutputText()`, `handleGenerate()`, `clearOutputText()`, `handleStopGenerate()` |
| VideoManage | `VideoManageInstance` | `getVideoSegments({duration})` |
| TtsControl | `TtsControlInstance` | `synthesizedSpeechToFile({text, withCaption})` |
| VideoRender | No ref | Event listeners only |

**Sources:** [src/views/Home/index.vue:50-52](), [src/views/Home/index.vue:108-168]()

### Child-to-Parent Event Emission

The VideoRender component emits events handled by the Home view:

```vue
<VideoRender 
  @render-video="handleRenderVideo" 
  @cancel-render="handleCancelRender" 
/>
```

This pattern allows child components to trigger orchestrator methods without direct coupling.

**Sources:** [src/views/Home/index.vue:25]()

### State-Based Communication

Components read shared state from the Pinia store:

```typescript
const appStore = useAppStore()

// Components react to renderStatus changes
:disabled="appStore.renderStatus === RenderStatus.GenerateText"

// Components access configuration
appStore.renderConfig.outputFileName
appStore.renderConfig.outputPath
appStore.renderConfig.outputSize
```

The store serves as a single source of truth for application state across all components.

**Sources:** [src/views/Home/index.vue:38-65]()

---

## Styling and Layout System

### CSS Architecture

The application uses multiple styling approaches:

| Technology | Purpose | Example |
|------------|---------|---------|
| SCSS | Component-specific styles | [src/layout/default.vue:86-147]() |
| Tailwind CSS (UnoCSS) | Utility classes | `class="w-full h-full flex flex-col"` |
| Vuetify | Material Design components | `<v-menu>`, `<v-list>`, `<v-icon>` |

**Sources:** [src/views/Home/index.vue:7](), [src/layout/default.vue:86-147](), [src/main.ts:11]()

### Window Drag Regions

The frameless window requires careful management of draggable regions:

```scss
.logo {
  -webkit-app-region: drag; // Enables dragging
}

.control-btn {
  // No drag region specified - remains interactive
}
```

The title bar area in Home view includes a drag region with a no-drag mask for controls [src/views/Home/index.vue:3-4]().

**Sources:** [src/layout/default.vue:95-113](), [src/views/Home/index.vue:3-4]()

### Scrollbar Customization

Custom scrollbar styles are defined globally:

```scss
::-webkit-scrollbar {
  width: 10px;
  height: 10px;
  
  &-track {
    background: #f1f1f1;
    border-radius: 10px;
  }
  
  &-thumb {
    background: #9e9e9e;
    border-radius: 10px;
    
    &:hover {
      background: #555;
    }
  }
}
```

**Sources:** [src/assets/base.scss:15-38]()

---

## Global Styles and Fonts

### Typography Configuration

The application uses system font stacks for optimal readability:

```scss
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 
  'Helvetica Neue', Arial, 'Noto Sans', 'Source Han Sans', 'PingFang SC', 
  'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
```

This stack prioritizes platform-native fonts and includes CJK (Chinese, Japanese, Korean) fonts for international support.

**Sources:** [src/assets/base.scss:1-13]()

### Background Gradient

The application background uses a subtle gradient:

```scss
body {
  background: linear-gradient(180deg, #f3f3f3, #ffffff);
}
```

This matches the `backgroundColor: '#F3F3F3'` set in the main process window configuration [electron/main.ts:47]().

**Sources:** [src/assets/base.scss:12](), [electron/main.ts:47]()

---

## Summary Table: Component Responsibilities

| Component | Location | Primary Responsibility | Communication Pattern |
|-----------|----------|------------------------|----------------------|
| `App.vue` | [src/App.vue:1-11]() | Root component with RouterView | N/A |
| `default.vue` | [src/layout/default.vue:1-147]() | Layout, window controls, language selector | IPC for window operations |
| `Home/index.vue` | [src/views/Home/index.vue:1-225]() | Pipeline orchestration, error handling | Template refs, events, store |
| `TextGenerate` | Referenced at [src/views/Home/index.vue:32]() | LLM text generation interface | Method invocation via ref |
| `VideoManage` | Referenced at [src/views/Home/index.vue:33]() | Asset selection and segmentation | Method invocation via ref |
| `TtsControl` | Referenced at [src/views/Home/index.vue:34]() | Speech synthesis control | Method invocation via ref |
| `VideoRender` | Referenced at [src/views/Home/index.vue:35]() | Render trigger UI | Event emission |
| `ActionToastEmbed` | Referenced at [src/views/Home/index.vue:42]() | Custom error toast with actions | VNode rendering |

---

# Page: Application Layout and Navigation

# Application Layout and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/main.ts](electron/main.ts)
- [index.html](index.html)
- [src/App.vue](src/App.vue)
- [src/assets/base.scss](src/assets/base.scss)
- [src/layout/default.vue](src/layout/default.vue)
- [src/main.ts](src/main.ts)

</details>



## Purpose and Scope

This document explains the application's layout structure, including the default layout component, custom window controls for the frameless window design, the language selector interface, and the routing architecture. For details about specific page components that render within this layout, see [Home View Orchestrator](#5.2), [Text Generation Interface](#5.3), [Video Management Interface](#5.4), and [TTS Control Interface](#5.5). For the internationalization system architecture and translation management, see [Internationalization System](#4.4).

---

## Layout Component Hierarchy

The application follows a nested component structure where the root `App.vue` delegates to the router, which wraps content pages in the `default.vue` layout.

### Component Tree Diagram

```mermaid
graph TB
    HTML["index.html<br/>#app mount point"]
    App["App.vue<br/>Root Component"]
    Router1["RouterView<br/>Level 1"]
    Layout["default.vue<br/>Layout Container"]
    Router2["RouterView<br/>Level 2"]
    Pages["Page Components<br/>Home, etc."]
    
    Logo["Logo Section<br/>Draggable Region"]
    WindowBar["Window Control Bar"]
    LangBtn["Language Selector<br/>v-menu"]
    MinBtn["Minimize Button"]
    MaxBtn["Maximize Button"]
    CloseBtn["Close Button"]
    
    HTML --> App
    App --> Router1
    Router1 --> Layout
    Layout --> Logo
    Layout --> WindowBar
    Layout --> Router2
    Router2 --> Pages
    
    WindowBar --> LangBtn
    WindowBar --> MinBtn
    WindowBar --> MaxBtn
    WindowBar --> CloseBtn
```

**Sources:** [src/App.vue:1-11](), [src/layout/default.vue:1-148](), [index.html:10-19]()

---

## Default Layout Component Structure

The `default.vue` layout component provides the application frame with a custom title bar, window controls, and a content area for routed pages.

### Layout Template Structure

The layout component is divided into three main areas:

| Area | Purpose | Visibility Control |
|------|---------|-------------------|
| Logo Section | Displays app icon and name, provides drag region | Conditional via `route.meta.hideAppIcon` |
| Window Control Bar | Contains language selector and window control buttons | Always visible |
| RouterView Slot | Renders the active route's component | Always visible |

The logo section uses the `-webkit-app-region: drag` CSS property to enable window dragging on the frameless window. This allows users to move the window by clicking and dragging the logo area.

```mermaid
graph LR
    subgraph LayoutContainer["layout-container div"]
        subgraph LogoArea["Logo Section"]
            Icon["icon.png"]
            AppName["app.name translation"]
        end
        
        subgraph ControlBar["Window Control Bar"]
            LangMenu["Language Menu<br/>v-menu component"]
            MinButton["Minimize<br/>mdi-window-minimize"]
            MaxButton["Maximize/Restore<br/>mdi-window-maximize"]
            CloseButton["Close<br/>mdi-window-close"]
        end
        
        ContentArea["RouterView<br/>Content Outlet"]
    end
    
    LogoArea -->|"webkit-app-region: drag"| DragHandler["Main Process<br/>Window Dragging"]
    LangMenu -->|"handleChangeLanguage"| I18nChange["window.i18n.changeLanguage"]
    MinButton -->|"handleMin"| IPCMin["window.electron.winMin"]
    MaxButton -->|"handleMax"| IPCMax["window.electron.winMax"]
    CloseButton -->|"handleClose"| IPCClose["window.electron.winClose"]
```

**Sources:** [src/layout/default.vue:1-46](), [src/layout/default.vue:86-147]()

---

## Frameless Window and Custom Window Controls

The application uses Electron's frameless window mode to provide a custom title bar that integrates seamlessly with the application design.

### Frameless Window Configuration

The main process creates the window with `frame: false`, which removes the default operating system window chrome:

```
BrowserWindow configuration (electron/main.ts:41-54):
- frame: false (no native title bar)
- minWidth: 800, minHeight: 650
- backgroundColor: '#F3F3F3'
- show: false (optimized loading)
```

This configuration requires custom implementation of all window control functionality.

### Window Control Implementation

```mermaid
sequenceDiagram
    participant User
    participant LayoutVue as "default.vue<br/>Layout Component"
    participant Preload as "preload.js<br/>IPC Bridge"
    participant Main as "electron/main.ts<br/>BrowserWindow"
    
    Note over LayoutVue: User clicks control button
    
    User->>LayoutVue: Click Minimize
    LayoutVue->>Preload: window.electron.winMin()
    Preload->>Main: ipcRenderer.send('win-min')
    Main->>Main: win.minimize()
    
    User->>LayoutVue: Click Maximize
    LayoutVue->>Preload: window.electron.winMax()
    Preload->>Main: ipcRenderer.send('win-max')
    Main->>Main: win.isMaximized() ? restore() : maximize()
    Main-->>Preload: 'resize' event
    Preload-->>LayoutVue: window 'resize' listener
    LayoutVue->>Preload: window.electron.isWinMaxed()
    Preload->>Main: ipcRenderer.invoke('win-is-maxed')
    Main-->>Preload: boolean (maximized state)
    Preload-->>LayoutVue: Update windowIsMaxed ref
    LayoutVue->>LayoutVue: Toggle icon display
    
    User->>LayoutVue: Click Close
    LayoutVue->>Preload: window.electron.winClose()
    Preload->>Main: ipcRenderer.send('win-close')
    Main->>Main: win.close()
```

The layout component maintains a reactive reference to track window maximization state:

```
Window State Management (default.vue:62-73):
- windowIsMaxed ref initialized to false
- Window 'resize' event listener calls window.electron.isWinMaxed()
- Icon toggles between mdi-window-maximize and mdi-window-restore
```

**Sources:** [src/layout/default.vue:34-43](), [src/layout/default.vue:62-83](), [electron/main.ts:39-71]()

---

## Language Selection Interface

The language selector provides a dropdown menu in the window control bar for switching between supported languages. It demonstrates bidirectional synchronization between the renderer and main processes.

### Language Selection UI Component

```mermaid
graph TB
    subgraph RendererProcess["Renderer Process"]
        MenuBtn["Language Button<br/>mdi-translate icon"]
        VMenu["v-menu Component<br/>location: bottom right"]
        VList["v-list Component<br/>activatable"]
        ListItems["v-list-item for each language<br/>from i18nLanguages"]
        
        MenuBtn --> VMenu
        VMenu --> VList
        VList --> ListItems
    end
    
    subgraph StateManagement["State & Events"]
        ActiveLang["activated: i18next.language<br/>current language"]
        UpdateEvent["@update:activated handler<br/>handleChangeLanguage"]
        
        VList --> ActiveLang
        VList --> UpdateEvent
    end
    
    subgraph I18nSync["Language Change Flow"]
        ChangeCall["window.i18n.changeLanguage(code)"]
        IPCEvent["IPC: i18n-changeLanguage"]
        MainProcess["Main Process i18n"]
        AppStore["useAppStore().updateLocale()"]
        
        UpdateEvent --> ChangeCall
        ChangeCall --> IPCEvent
        IPCEvent --> MainProcess
        IPCEvent --> AppStore
    end
```

The language selector uses Vuetify's `v-menu` component with a list of language options defined in `i18nLanguages`:

```
Language Options (imported from electron/i18n/common-options):
- Array of {code, name} objects
- Example: [{code: 'zh-CN', name: '简体中文'}, {code: 'en', name: 'English'}]
```

### Bidirectional Language Synchronization

The application supports language changes from both the renderer process (in-app selector) and main process (native application menu):

```mermaid
sequenceDiagram
    participant User
    participant LayoutVue as "default.vue"
    participant i18next as "i18next Instance"
    participant Preload as "preload.js"
    participant Main as "Main Process i18n"
    participant AppStore as "useAppStore"
    
    rect rgb(240, 240, 240)
        Note over User,AppStore: User changes language in app
        User->>LayoutVue: Select language from menu
        LayoutVue->>Preload: window.i18n.changeLanguage(code)
        Preload->>Main: IPC: i18n-changeLanguage
        Main->>Main: changeAppLanguage(code)
        Main->>Main: buildMenu() with new translations
        Main-->>Preload: IPC: i18n-changeLanguage (broadcast)
        Preload-->>i18next: changeLanguage(lng)
        Preload-->>AppStore: updateLocale(lng)
    end
    
    rect rgb(240, 240, 240)
        Note over User,AppStore: User changes language from native menu
        User->>Main: Click language in app menu
        Main->>Main: changeAppLanguage(code)
        Main->>Main: buildMenu() with new translations
        Main-->>Preload: IPC: i18n-changeLanguage
        Preload-->>i18next: changeLanguage(lng)
        Preload-->>AppStore: updateLocale(lng)
        LayoutVue->>LayoutVue: Reactive UI update
    end
```

The synchronization ensures that:
1. Language changes update both the renderer UI and main process menu
2. The active language indicator in the menu reflects the current state
3. The app store persists the language selection to SQLite

**Sources:** [src/layout/default.vue:8-32](), [src/layout/default.vue:49-69](), [src/main.ts:56-59]()

---

## Application Initialization Flow

The application follows a specific initialization sequence to ensure all dependencies are available before mounting the Vue application.

### Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant Browser
    participant IndexHTML as "index.html"
    participant MainTS as "src/main.ts"
    participant I18nInit as "i18nInitialized()"
    participant VueApp as "Vue App Instance"
    participant Router as "Vue Router"
    participant Store as "Pinia Store"
    participant Layout as "default.vue"
    
    Browser->>IndexHTML: Load application
    IndexHTML->>MainTS: Load module
    MainTS->>MainTS: createApp(App)
    
    Note over MainTS: Register plugins (order matters)
    MainTS->>VueApp: use(vuetify)
    MainTS->>VueApp: use(Toast)
    MainTS->>VueApp: use(router)
    MainTS->>VueApp: use(store)
    
    MainTS->>I18nInit: Initialize i18n
    I18nInit-->>MainTS: Promise resolved
    MainTS->>VueApp: use(I18NextVue, {i18next})
    MainTS->>VueApp: mount('#app')
    
    VueApp->>VueApp: nextTick()
    VueApp->>VueApp: Register IPC listeners
    Note over VueApp: - main-process-message<br/>- i18n-changeLanguage
    
    VueApp->>Router: Route to initial location
    Router->>Layout: Render layout
    Layout->>Layout: Set document.title
    Layout->>Layout: Render RouterView
```

### Plugin Registration Order

The plugins are registered in a specific order to ensure dependencies are satisfied:

| Order | Plugin | Purpose | Dependencies |
|-------|--------|---------|--------------|
| 1 | Vuetify | UI component framework | None |
| 2 | Toast | Notification system | None |
| 3 | Router | Route management | None |
| 4 | Pinia | State management | None |
| 5 | I18NextVue | Internationalization | Requires i18n initialization |

The i18n system requires asynchronous initialization before the app can mount:

```
i18n Initialization (src/main.ts:46-61):
1. Call i18nInitialized() which returns Promise
2. Wait for i18n resources to load
3. Register I18NextVue plugin with initialized i18next instance
4. Mount app to #app element
5. Register IPC event listeners in nextTick callback
```

### Vuetify Configuration

The application configures Vuetify with Material Design Icons:

```
Vuetify Setup (src/main.ts:23-33):
- Components: All vuetify/components
- Directives: All vuetify/directives
- Icons: MDI (Material Design Icons) as default set
```

**Sources:** [src/main.ts:1-62](), [index.html:10-19]()

---

## Routing Architecture

The application uses Vue Router with a simple single-route structure that wraps all pages in the default layout.

### Router Configuration

The router setup delegates content rendering to the layout component:

```mermaid
graph TB
    subgraph RouterSetup["Router Instance"]
        History["createWebHistory()"]
        Routes["routes array"]
    end
    
    subgraph RouteDefinition["Route Definition"]
        RootPath["path: '/'"]
        LayoutComp["component: Layout"]
        ChildRoutes["children: [...]"]
    end
    
    subgraph ChildRoute["Child Routes"]
        HomePage["path: ''<br/>name: 'home'<br/>component: Home"]
        MetaHidden["meta.hideAppIcon"]
    end
    
    History --> RouterSetup
    Routes --> RouterSetup
    Routes --> RouteDefinition
    RootPath --> RouteDefinition
    LayoutComp --> RouteDefinition
    ChildRoutes --> RouteDefinition
    ChildRoutes --> ChildRoute
    HomePage --> ChildRoute
    MetaHidden -.->|"controls logo visibility"| ChildRoute
```

The routing structure follows this pattern:

```
Route Hierarchy:
/                          → Layout component wrapper
├── '' (default child)     → Home view (main orchestrator)
└── (future routes)        → Additional pages if added
```

### Route Metadata

Routes can use the `meta` object to control layout behavior:

```
Route Meta Options:
- hideAppIcon: boolean - Controls logo section visibility in layout
  - If true: Logo section (icon + name) is hidden
  - If false/undefined: Logo section is displayed
  - Accessed via route.meta.hideAppIcon in layout template
```

The layout component conditionally renders the logo based on this metadata:

```
Logo Conditional Rendering (default.vue:3):
<div class="logo" v-if="!route.meta.hideAppIcon">
```

### Document Title Management

The layout component sets the document title using the i18n translation system:

```
Title Setting (default.vue:59):
document.title = t('app.name')
```

This ensures the browser tab and window title display the localized application name.

**Sources:** [src/layout/default.vue:3](), [src/layout/default.vue:49-61]()

---

## CSS Architecture and Styling

The application uses a combination of scoped component styles and global base styles to maintain consistent appearance.

### Global Base Styles

The base stylesheet defines application-wide styles:

```
Global Styles (src/assets/base.scss):
- html/body: Zero margin/padding, hidden overflow
- Font stack: System fonts with Chinese character support
  - -apple-system, BlinkMacSystemFont, Segoe UI, Roboto
  - Source Han Sans, PingFang SC, Hiragino Sans GB, Microsoft YaHei
- Background: Linear gradient from #f3f3f3 to #ffffff
- Custom scrollbar styling with rounded thumbs and tracks
```

### Layout-Specific Styles

The layout component uses scoped styles with CSS custom properties:

```
Layout Styling (default.vue:86-147):
- --title-bar-height: 40px (custom property for title bar)
- .logo: Absolute positioning, -webkit-app-region: drag
- .window-control-bar: Absolute positioning top-right
- .control-btn: 42px width, hover effects
- Tailwind CSS utility classes (@apply) for colors
```

The title bar height is defined as a CSS custom property to enable easy adjustment and reuse throughout the layout styles.

**Sources:** [src/assets/base.scss:1-39](), [src/layout/default.vue:86-147]()

---

## Summary

The application layout system provides:

| Component | Responsibility | Key Files |
|-----------|---------------|-----------|
| `App.vue` | Root component with top-level RouterView | [src/App.vue:1-11]() |
| `default.vue` | Layout wrapper with custom title bar and controls | [src/layout/default.vue:1-148]() |
| `main.ts` | Application initialization and plugin registration | [src/main.ts:1-62]() |
| `electron/main.ts` | Frameless window creation and configuration | [electron/main.ts:39-71]() |

The architecture follows Electron best practices by:
- Using frameless windows for custom UI design
- Implementing window controls via IPC for security
- Synchronizing language changes across processes
- Providing a clean layout wrapper for all page content
- Managing global state through the store

**Sources:** [src/App.vue:1-11](), [src/layout/default.vue:1-148](), [src/main.ts:1-62](), [electron/main.ts:39-71](), [index.html:1-20](), [src/assets/base.scss:1-39]()

---

# Page: Home View Orchestrator

# Home View Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/store/app.ts](src/store/app.ts)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

The Home View Orchestrator is the central coordination component that manages the entire video generation pipeline. It renders and coordinates four specialized child components (TextGenerate, VideoManage, TtsControl, VideoRender) and executes a sequential four-stage workflow to produce final video outputs. This document focuses on the orchestration logic, pipeline state management, error handling, and component coordination.

For details on individual child components, see [Text Generation Interface](#5.3), [Video Management Interface](#5.4), and [TTS Control Interface](#5.5). For the underlying state management system, see [State Management](#2.5). For the complete pipeline overview, see [Pipeline Overview and Orchestration](#3.1).

**Sources:** [src/views/Home/index.vue:1-220]()

---

## Component Structure

### Layout Architecture

The Home view implements a three-column responsive layout that organizes the video generation workflow spatially:

```mermaid
graph TB
    subgraph HomeView["Home View (index.vue)"]
        subgraph Column1["Column 1 (33% width)"]
            TextGen["TextGenerate Component<br/>ref: TextGenerateInstance"]
        end
        
        subgraph Column2["Column 2 (33% width)"]
            VideoMgmt["VideoManage Component<br/>ref: VideoManageInstance"]
        end
        
        subgraph Column3["Column 3 (33% width)"]
            TTSCtrl["TtsControl Component<br/>ref: TtsControlInstance"]
            VideoRend["VideoRender Component<br/>(no ref, event-based)"]
        end
    end
    
    HomeView -->|"Template slot"| TextGen
    HomeView -->|"Template slot"| VideoMgmt
    HomeView -->|"Template slot"| TTSCtrl
    HomeView -->|"Template slot"| VideoRend
    
    VideoRend -->|"@render-video event"| handleRenderVideo["handleRenderVideo()"]
    VideoRend -->|"@cancel-render event"| handleCancelRender["handleCancelRender()"]
```

**Sources:** [src/views/Home/index.vue:7-27]()

### Component References

The orchestrator maintains typed references to three child components to enable direct method invocation:

| Reference Variable | Component Type | Purpose | Usage Pattern |
|-------------------|---------------|---------|---------------|
| `TextGenerateInstance` | `InstanceType<typeof TextGenerate>` | Text script generation | `getCurrentOutputText()`, `handleGenerate()`, `clearOutputText()`, `handleStopGenerate()` |
| `VideoManageInstance` | `InstanceType<typeof VideoManage>` | Video asset management | `getVideoSegments(duration)` |
| `TtsControlInstance` | `InstanceType<typeof TtsControl>` | Speech synthesis | `synthesizedSpeechToFile({ text, withCaption })` |

**Sources:** [src/views/Home/index.vue:50-52]()

### Disabled State Propagation

Each child component receives a `disabled` prop that reflects the current pipeline stage, preventing user interaction during active processing:

```vue
<TextGenerate
  :disabled="appStore.renderStatus === RenderStatus.GenerateText"
/>
<VideoManage
  :disabled="appStore.renderStatus === RenderStatus.SegmentVideo"
/>
<TtsControl
  :disabled="appStore.renderStatus === RenderStatus.SynthesizedSpeech"
/>
```

This creates visual feedback where the actively processing component appears disabled while others remain interactive.

**Sources:** [src/views/Home/index.vue:9-24]()

---

## Pipeline State Machine

### RenderStatus Enumeration

The orchestrator uses the `RenderStatus` enum from the Pinia store to track pipeline progression:

```mermaid
stateDiagram-v2
    [*] --> None
    None --> GenerateText: handleRenderVideo() called
    
    GenerateText --> SynthesizedSpeech: Text generated
    GenerateText --> Failed: LLM error
    GenerateText --> None: User cancels
    
    SynthesizedSpeech --> SegmentVideo: Audio synthesized
    SynthesizedSpeech --> Failed: TTS error
    SynthesizedSpeech --> None: User cancels
    
    SegmentVideo --> Rendering: Segments selected
    SegmentVideo --> Failed: Segmentation error
    SegmentVideo --> None: User cancels
    
    Rendering --> Completed: FFmpeg success
    Rendering --> Failed: FFmpeg error
    Rendering --> None: User cancels
    
    Completed --> GenerateText: Auto-batch enabled
    Completed --> [*]: Auto-batch disabled
    
    Failed --> [*]: User acknowledges
```

**Sources:** [src/store/app.ts:5-13](), [src/views/Home/index.vue:106-163]()

### State Values and Semantics

| RenderStatus Value | Numeric Code | Active Stage | Component Processing | Can Cancel |
|-------------------|--------------|--------------|---------------------|------------|
| `None` | 0 | Idle | None | N/A |
| `GenerateText` | 1 | Stage 1: Text Generation | `TextGenerateInstance` | Yes (stops LLM API call) |
| `SynthesizedSpeech` | 2 | Stage 2: Speech Synthesis | `TtsControlInstance` | Yes (aborts TTS) |
| `SegmentVideo` | 3 | Stage 3: Asset Selection | `VideoManageInstance` | Yes (stops selection) |
| `Rendering` | 4 | Stage 4: Final Render | FFmpeg (main process) | Yes (sends IPC cancel) |
| `Completed` | 5 | Success state | None | N/A |
| `Failed` | 6 | Error state | None | N/A |

**Sources:** [src/store/app.ts:5-13](), [src/views/Home/index.vue:199-216]()

---

## Pipeline Orchestration Logic

### Main Workflow: handleRenderVideo

The `handleRenderVideo` function implements a sequential execution pattern with status checks between each stage:

```mermaid
sequenceDiagram
    participant User
    participant handleRenderVideo
    participant Store as "appStore (Pinia)"
    participant TextGen as "TextGenerateInstance"
    participant TTS as "TtsControlInstance"
    participant VideoMgr as "VideoManageInstance"
    participant IPC as "window.electron"
    
    User->>handleRenderVideo: Trigger render
    
    rect rgb(240, 240, 240)
        Note over handleRenderVideo: Validation Phase
        handleRenderVideo->>Store: Check outputFileName
        handleRenderVideo->>Store: Check outputPath
        handleRenderVideo->>Store: Check outputSize
        alt Validation fails
            handleRenderVideo->>User: toast.warning()
            handleRenderVideo-->>User: Return early
        end
    end
    
    rect rgb(240, 240, 240)
        Note over handleRenderVideo,IPC: BGM Selection (Optional)
        alt bgmPath configured
            handleRenderVideo->>IPC: listFilesFromFolder(bgmPath)
            IPC-->>handleRenderVideo: List of .mp3 files
            handleRenderVideo->>handleRenderVideo: random.choice(bgmList)
        end
    end
    
    rect rgb(240, 240, 240)
        Note over handleRenderVideo,TextGen: Stage 1: GenerateText
        handleRenderVideo->>Store: updateRenderStatus(GenerateText)
        handleRenderVideo->>TextGen: getCurrentOutputText() OR handleGenerate()
        TextGen-->>handleRenderVideo: text
        alt Status changed (user canceled)
            handleRenderVideo-->>User: Return early
        end
    end
    
    rect rgb(240, 240, 240)
        Note over handleRenderVideo,TTS: Stage 2: SynthesizedSpeech
        handleRenderVideo->>Store: updateRenderStatus(SynthesizedSpeech)
        handleRenderVideo->>TTS: synthesizedSpeechToFile({text, withCaption: true})
        TTS-->>handleRenderVideo: {duration, path}
        handleRenderVideo->>handleRenderVideo: Validate duration > 0
        alt Status changed (user canceled)
            handleRenderVideo-->>User: Return early
        end
    end
    
    rect rgb(240, 240, 240)
        Note over handleRenderVideo,VideoMgr: Stage 3: SegmentVideo
        handleRenderVideo->>Store: updateRenderStatus(SegmentVideo)
        handleRenderVideo->>VideoMgr: getVideoSegments({duration})
        VideoMgr-->>handleRenderVideo: {videoFiles, timeRanges}
        handleRenderVideo->>handleRenderVideo: Random delay 1-3s
        alt Status changed (user canceled)
            handleRenderVideo-->>User: Return early
        end
    end
    
    rect rgb(240, 240, 240)
        Note over handleRenderVideo,IPC: Stage 4: Rendering
        handleRenderVideo->>Store: updateRenderStatus(Rendering)
        handleRenderVideo->>IPC: renderVideo({segments, audio, size, path})
        IPC-->>handleRenderVideo: Success
        handleRenderVideo->>Store: updateRenderStatus(Completed)
        handleRenderVideo->>User: toast.success()
    end
    
    alt Auto-batch enabled
        handleRenderVideo->>TextGen: clearOutputText()
        handleRenderVideo->>handleRenderVideo: Recursive call
    end
```

**Sources:** [src/views/Home/index.vue:53-196]()

### Validation Phase

Before pipeline execution, the orchestrator validates three required render configuration parameters:

```typescript
// Lines 54-65
if (!appStore.renderConfig.outputFileName) {
  toast.warning(t('features.render.errors.outputFileNameRequired'))
  return
}
if (!appStore.renderConfig.outputPath) {
  toast.warning(t('features.render.errors.outputPathRequired'))
  return
}
if (!appStore.renderConfig.outputSize?.width || !appStore.renderConfig.outputSize?.height) {
  toast.warning(t('features.render.errors.outputSizeRequired'))
  return
}
```

**Sources:** [src/views/Home/index.vue:54-65]()

### BGM Random Selection Logic

If a BGM path is configured, the orchestrator performs random background music selection before pipeline execution:

```mermaid
flowchart TD
    Start["Check appStore.renderConfig.bgmPath"]
    Start -->|"Path exists"| ListFiles["IPC: listFilesFromFolder(bgmPath)"]
    Start -->|"No path"| NoBGM["randomBgm = undefined"]
    
    ListFiles --> FilterMP3["Filter .mp3 files"]
    FilterMP3 --> CheckCount{"List length > 0?"}
    
    CheckCount -->|"Yes"| RandomChoice["randomBgm = random.choice(bgmList)"]
    CheckCount -->|"No"| NoBGM
    
    ListFiles -->|"Error"| LogError["console.log error"]
    LogError --> ToastError["toast.error(ActionToastEmbed)"]
    ToastError --> Continue["Continue (randomBgm = undefined)"]
    
    RandomChoice --> Continue
    NoBGM --> Continue
    Continue --> NextStage["Proceed to Stage 1"]
```

The BGM selection is non-blocking: if an error occurs, the orchestrator logs it and displays a toast notification but continues pipeline execution with `randomBgm = undefined`.

**Sources:** [src/views/Home/index.vue:67-102]()

### Status Check Pattern

Between each pipeline stage, the orchestrator validates that `renderStatus` matches the expected value. This prevents race conditions when users cancel mid-pipeline:

```typescript
// After Stage 1 (line 113-115)
if (appStore.renderStatus !== RenderStatus.GenerateText) {
  return
}

// After Stage 2 (line 130-132)
if (appStore.renderStatus !== RenderStatus.SynthesizedSpeech) {
  return
}

// After Stage 3 (line 141-143)
if (appStore.renderStatus !== RenderStatus.SegmentVideo) {
  return
}
```

This pattern ensures the orchestrator immediately exits if `handleCancelRender()` has changed the status to `RenderStatus.None`.

**Sources:** [src/views/Home/index.vue:113-143]()

---

## Stage Execution Details

### Stage 1: Text Generation

```typescript
appStore.updateRenderStatus(RenderStatus.GenerateText)
const text =
  TextGenerateInstance.value?.getCurrentOutputText() ||
  (await TextGenerateInstance.value?.handleGenerate())!
```

The orchestrator attempts to retrieve existing text from the output editor first. If empty, it triggers new text generation by calling `handleGenerate()`. This allows users to manually edit generated text before rendering.

**Sources:** [src/views/Home/index.vue:106-109]()

### Stage 2: TTS Synthesis

```typescript
appStore.updateRenderStatus(RenderStatus.SynthesizedSpeech)
const ttsResult = await TtsControlInstance.value?.synthesizedSpeechToFile({
  text,
  withCaption: true,
})
if (ttsResult?.duration === undefined) {
  throw new Error(t('features.tts.errors.fileCorrupt'))
}
if (ttsResult?.duration === 0) {
  throw new Error(t('features.tts.errors.zeroDuration'))
}
```

The orchestrator requests TTS synthesis with caption generation enabled. It validates the returned duration to ensure the audio file is valid and non-empty before proceeding.

**Sources:** [src/views/Home/index.vue:116-126]()

### Stage 3: Video Segmentation

```typescript
appStore.updateRenderStatus(RenderStatus.SegmentVideo)
const videoSegments = VideoManageInstance.value?.getVideoSegments({
  duration: ttsResult.duration,
})!
await new Promise((resolve) => setTimeout(resolve, random.integer(1000, 3000)))
```

The orchestrator requests video segments matching the TTS audio duration. A random delay of 1-3 seconds is introduced to simulate processing time and prevent UI flickering.

**Sources:** [src/views/Home/index.vue:133-137]()

### Stage 4: Final Rendering

```typescript
appStore.updateRenderStatus(RenderStatus.Rendering)
await window.electron.renderVideo({
  ...videoSegments,
  audioFiles: {
    bgm: randomBgm?.path,
  },
  outputSize: {
    width: appStore.renderConfig.outputSize.width,
    height: appStore.renderConfig.outputSize.height,
  },
  outputDuration: String(ttsResult.duration),
  outputPath:
    appStore.renderConfig.outputPath.replace(/\\/g, '/') +
    '/' +
    appStore.renderConfig.outputFileName +
    appStore.renderConfig.outputFileExt,
})
```

The orchestrator combines all pipeline artifacts (video segments, TTS audio, BGM, output configuration) into a single IPC call to the main process FFmpeg module. Path normalization ensures cross-platform compatibility by converting backslashes to forward slashes.

**Sources:** [src/views/Home/index.vue:144-160]()

---

## Error Handling Strategy

### Rich Error Display

The orchestrator uses the `ActionToastEmbed` component to display detailed error information with copy-to-clipboard functionality:

```mermaid
flowchart TD
    Error["Pipeline throws error"]
    Error --> Extract["Extract error message<br/>error?.error?.message || error?.message || error"]
    Extract --> CreateToast["toast.error({ component })"]
    
    CreateToast --> RenderVNode["h(ActionToastEmbed, {<br/>message,<br/>detail,<br/>actionText,<br/>onActionTrigger<br/>})"]
    
    RenderVNode --> Display["Display toast with:<br/>- Translated error title<br/>- Detailed error message<br/>- Copy button"]
    
    Display --> UserAction{"User clicks copy?"}
    UserAction -->|"Yes"| CopyJSON["navigator.clipboard.writeText(<br/>JSON.stringify({message, detail})<br/>)"]
    UserAction -->|"No"| Dismiss["Toast auto-dismisses"]
    
    CopyJSON --> Success["toast.success('Copy successful')"]
```

**Sources:** [src/views/Home/index.vue:170-194]()

### Error Handling Code Pattern

```typescript
catch (error: any) {
  console.error('视频合成失败:', error)
  if (appStore.renderStatus === RenderStatus.None) return
  const errorMessage = error?.error?.message || error?.message || error
  toast.error({
    component: {
      render: () =>
        h(ActionToastEmbed, {
          message: t('features.render.errors.failed'),
          detail: String(errorMessage),
          actionText: t('common.buttons.copyErrorDetail'),
          onActionTirgger: () => {
            navigator.clipboard.writeText(
              JSON.stringify({
                message: t('features.render.errors.failed'),
                detail: String(errorMessage),
              }),
            )
            toast.success(t('common.messages.success.copySuccess'))
          },
        }),
    },
  })
  appStore.updateRenderStatus(RenderStatus.Failed)
}
```

The error handler:
1. Logs to console for debugging
2. Checks if status is `None` (already canceled) and exits early
3. Extracts nested error messages with fallback chain
4. Creates VNode-based toast with embedded action button
5. Updates status to `Failed`

**Sources:** [src/views/Home/index.vue:170-195]()

---

## Cancellation Mechanism

### handleCancelRender Function

The cancellation handler provides stage-specific abort logic:

```mermaid
flowchart TD
    Start["handleCancelRender() called"]
    Start --> CheckStatus["Switch on appStore.renderStatus"]
    
    CheckStatus -->|"GenerateText"| StopLLM["TextGenerateInstance.handleStopGenerate()"]
    CheckStatus -->|"SynthesizedSpeech"| NoOp1["// No action needed"]
    CheckStatus -->|"SegmentVideo"| NoOp2["// No action needed"]
    CheckStatus -->|"Rendering"| CancelIPC["window.ipcRenderer.send('cancel-render-video')"]
    CheckStatus -->|"Other"| NoOp3["// No action needed"]
    
    StopLLM --> UpdateStatus["appStore.updateRenderStatus(None)"]
    NoOp1 --> UpdateStatus
    NoOp2 --> UpdateStatus
    CancelIPC --> UpdateStatus
    NoOp3 --> UpdateStatus
    
    UpdateStatus --> Toast["toast.info('Render canceled')"]
```

**Sources:** [src/views/Home/index.vue:197-219]()

### Stage-Specific Cancellation Behavior

| Stage | Action | Effect |
|-------|--------|--------|
| `GenerateText` | `TextGenerateInstance.handleStopGenerate()` | Aborts LLM API streaming request |
| `SynthesizedSpeech` | No-op | TTS synthesis completes (cannot abort Edge TTS) |
| `SegmentVideo` | No-op | Quick operation, completes naturally |
| `Rendering` | `ipcRenderer.send('cancel-render-video')` | Sends IPC message to terminate FFmpeg process |

After stage-specific actions, the handler always:
1. Updates status to `RenderStatus.None`
2. Displays info toast notification

**Sources:** [src/views/Home/index.vue:197-218]()

---

## Auto-Batch Feature

### Automatic Pipeline Restart

When `appStore.autoBatch` is enabled, the orchestrator creates a continuous production loop:

```typescript
toast.success(t('features.render.success.succeeded'))
appStore.updateRenderStatus(RenderStatus.Completed)

if (appStore.autoBatch) {
  toast.info(t('features.render.info.batchNext'))
  TextGenerateInstance.value?.clearOutputText()
  handleRenderVideo()
}
```

**Execution Flow:**

```mermaid
flowchart LR
    Complete["Status = Completed"]
    Complete --> CheckBatch{"autoBatch enabled?"}
    
    CheckBatch -->|"No"| End["Pipeline ends"]
    CheckBatch -->|"Yes"| Toast["toast.info('Starting next')"]
    
    Toast --> Clear["TextGenerateInstance.clearOutputText()"]
    Clear --> Restart["handleRenderVideo() recursive call"]
    
    Restart --> Stage1["Stage 1: Generate new text"]
    Stage1 --> Stage2["Stage 2: Synthesize speech"]
    Stage2 --> Stage3["Stage 3: Segment video"]
    Stage3 --> Stage4["Stage 4: Render output"]
    Stage4 --> Complete
```

This creates an infinite loop where each video generation automatically triggers the next, useful for bulk content creation. The loop only terminates when:
- User disables auto-batch
- User cancels rendering
- An error occurs

**Sources:** [src/views/Home/index.vue:165-169]()

---

## Integration with Store

### Store Dependencies

The orchestrator reads from multiple store sections:

```mermaid
graph LR
    HomeView["Home View Orchestrator"]
    
    subgraph appStore["appStore (Pinia)"]
        renderConfig["renderConfig<br/>{outputFileName, outputPath,<br/>outputSize, outputFileExt, bgmPath}"]
        renderStatus["renderStatus<br/>(RenderStatus enum)"]
        autoBatch["autoBatch<br/>(boolean)"]
    end
    
    HomeView -->|"reads"| renderConfig
    HomeView -->|"reads/writes"| renderStatus
    HomeView -->|"reads"| autoBatch
    
    renderConfig -.->|"persisted to"| SQLite[(SQLite Database)]
    autoBatch -.->|"not persisted<br/>(session only)"| Memory[/"Memory"/]
    renderStatus -.->|"not persisted<br/>(session only)"| Memory
```

**Sources:** [src/views/Home/index.vue:46](), [src/store/app.ts:64-78](), [src/store/app.ts:109-111]()

### Store Update Pattern

The orchestrator only modifies the `renderStatus` field, using the dedicated mutator:

```typescript
appStore.updateRenderStatus(RenderStatus.GenerateText)
appStore.updateRenderStatus(RenderStatus.SynthesizedSpeech)
appStore.updateRenderStatus(RenderStatus.SegmentVideo)
appStore.updateRenderStatus(RenderStatus.Rendering)
appStore.updateRenderStatus(RenderStatus.Completed)
appStore.updateRenderStatus(RenderStatus.Failed)
appStore.updateRenderStatus(RenderStatus.None)
```

All other store fields are read-only from the orchestrator's perspective. Child components are responsible for updating their own configuration sections (e.g., `TextGenerateInstance` updates `llmConfig`, `TtsControlInstance` updates voice settings).

**Sources:** [src/views/Home/index.vue:106-217](), [src/store/app.ts:76-78]()

---

## Dependencies and Imports

The orchestrator imports functionality from multiple system layers:

```typescript
// Child Components (UI Layer)
import TextGenerate from './components/TextGenerate.vue'
import VideoManage from './components/VideoManage.vue'
import TtsControl from './components/TtsControl.vue'
import VideoRender from './components/VideoRender.vue'

// State Management
import { RenderStatus, useAppStore } from '@/store'

// UI Utilities
import { useTranslation } from 'i18next-vue'
import { useToast } from 'vue-toastification'
import ActionToastEmbed from '@/components/ActionToastEmbed.vue'

// System Utilities
import { h, ref } from 'vue'
import type { ListFilesFromFolderRecord } from '~/electron/types'
import random from 'random'
```

**Dependency Graph:**

```mermaid
graph TB
    HomeView["src/views/Home/index.vue"]
    
    subgraph Components["Child Components"]
        TextGen["./components/TextGenerate.vue"]
        VideoMgr["./components/VideoManage.vue"]
        TTS["./components/TtsControl.vue"]
        Render["./components/VideoRender.vue"]
    end
    
    subgraph State["State Management"]
        Store["@/store (Pinia)"]
        RenderStatusEnum["RenderStatus enum"]
    end
    
    subgraph UI["UI Utilities"]
        i18n["i18next-vue"]
        Toast["vue-toastification"]
        ActionToast["@/components/ActionToastEmbed.vue"]
    end
    
    subgraph System["System/Utilities"]
        Vue["vue (h, ref)"]
        Types["~/electron/types"]
        Random["random"]
    end
    
    HomeView --> TextGen
    HomeView --> VideoMgr
    HomeView --> TTS
    HomeView --> Render
    
    HomeView --> Store
    HomeView --> RenderStatusEnum
    
    HomeView --> i18n
    HomeView --> Toast
    HomeView --> ActionToast
    
    HomeView --> Vue
    HomeView --> Types
    HomeView --> Random
```

**Sources:** [src/views/Home/index.vue:32-43]()

---

# Page: Text Generation Interface

# Text Generation Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locales/zh-CN/common.json](locales/zh-CN/common.json)
- [src/views/Home/components/TextGenerate.vue](src/views/Home/components/TextGenerate.vue)

</details>



## Purpose and Scope

The Text Generation Interface is the first stage component in the video generation pipeline, providing a user interface for creating scripts using Large Language Models (LLMs). This document describes the `TextGenerate` Vue component, which enables users to configure OpenAI-compatible API endpoints, input prompts, generate text via streaming, and edit the generated output before proceeding to the next pipeline stage.

For information about how this component fits into the overall video generation workflow, see [Pipeline Overview and Orchestration](#3.1). For details about the Home view that orchestrates this component, see [Home View Orchestrator](#5.2).

## Component Architecture

The TextGenerate component is implemented as a standalone Vue Single File Component that manages its own state while synchronizing critical configuration data with the global Pinia store. The component communicates directly with external LLM services from the renderer process without requiring IPC mediation.

```mermaid
graph TB
    subgraph "TextGenerate Component"
        Template["Template Layer<br/>(v-form, v-textarea, v-dialog)"]
        Script["Script Layer<br/>(Composition API)"]
        
        subgraph "Internal State"
            OutputText["outputText ref<br/>(generated script)"]
            IsGenerating["isGenerating ref<br/>(status flag)"]
            AbortController["abortController ref<br/>(cancellation)"]
            ConfigLocal["config ref<br/>(dialog state)"]
            TestStatus["testStatus ref<br/>(connection test)"]
        end
        
        subgraph "Exposed Methods"
            HandleGenerate["handleGenerate()<br/>(main generation)"]
            HandleStop["handleStopGenerate()<br/>(abort stream)"]
            GetOutput["getCurrentOutputText()<br/>(getter)"]
            ClearOutput["clearOutputText()<br/>(reset)"]
        end
    end
    
    subgraph "External Dependencies"
        AppStore["useAppStore<br/>(Pinia store)"]
        AISDKOpenAI["@ai-sdk/openai<br/>(createOpenAI)"]
        AISDKCore["ai<br/>(streamText, generateText)"]
        Toast["vue-toastification<br/>(useToast)"]
        I18n["i18next-vue<br/>(useTranslation)"]
        ActionToast["ActionToastEmbed<br/>(error component)"]
    end
    
    Template --> Script
    Script --> OutputText
    Script --> IsGenerating
    Script --> AbortController
    Script --> ConfigLocal
    Script --> TestStatus
    
    Script --> HandleGenerate
    Script --> HandleStop
    Script --> GetOutput
    Script --> ClearOutput
    
    Script --> AppStore
    HandleGenerate --> AISDKOpenAI
    HandleGenerate --> AISDKCore
    Script --> Toast
    Script --> I18n
    Toast --> ActionToast
    
    AppStore -->|"reads prompt"| HandleGenerate
    AppStore -->|"reads llmConfig"| HandleGenerate
    HandleGenerate -->|"updates"| OutputText
```

**Sources:** [src/views/Home/components/TextGenerate.vue:1-274]()

## UI Layout Structure

The component presents a two-panel vertical layout with fixed and flexible sections:

| Section | Height | Purpose | Key Elements |
|---------|--------|---------|--------------|
| **Prompt Panel** | `200px` (fixed) | Input area for user prompts | `v-textarea` (prompt input), Generate/Stop button, Config button |
| **Output Panel** | `flex-1` (grows) | Editable generated text display | `v-textarea` (output editor) |

Both panels are wrapped in `v-sheet` components with border and rounded styling, providing visual separation. The entire form is controlled by a single `v-form` with a `disabled` prop that can lock the interface during active rendering operations.

```mermaid
graph TB
    subgraph "Template Structure"
        VForm["v-form<br/>(disabled prop from parent)"]
        
        subgraph "Prompt Sheet (h-[200px])"
            PromptTextarea["v-textarea<br/>v-model: appStore.prompt<br/>label: features.llm.config.promptLabel"]
            ButtonGroup["Button Group (flex-col)"]
            GenerateBtn["Generate Button<br/>v-if: !isGenerating<br/>@click: handleGenerate"]
            StopBtn["Stop Button<br/>v-else<br/>@click: handleStopGenerate"]
            ConfigDialog["v-dialog<br/>v-model: configDialogShow"]
            ConfigBtn["Config Button<br/>(dialog activator)"]
        end
        
        subgraph "Output Sheet (flex-1)"
            OutputTextarea["v-textarea<br/>v-model: outputText<br/>label: features.llm.config.outputLabel"]
        end
    end
    
    VForm --> PromptTextarea
    VForm --> ButtonGroup
    ButtonGroup --> GenerateBtn
    ButtonGroup --> StopBtn
    ButtonGroup --> ConfigBtn
    ConfigBtn --> ConfigDialog
    VForm --> OutputTextarea
```

**Sources:** [src/views/Home/components/TextGenerate.vue:1-108](), [locales/zh-CN/common.json:76-95]()

## LLM Configuration Dialog

The configuration dialog (`configDialogShow`) provides a persistent modal for configuring OpenAI-compatible API endpoints. The dialog implements a three-field form with validation and connection testing capabilities.

### Configuration Fields

| Field | Type | i18n Key | Purpose |
|-------|------|----------|---------|
| **Model Name** | `v-text-field` | `features.llm.config.modelName` | LLM model identifier (e.g., `gpt-4`, `claude-3`) |
| **API URL** | `v-text-field` | `features.llm.config.apiUrl` | Base URL for API endpoint |
| **API Key** | `v-text-field` (password) | `features.llm.config.apiKey` | Authentication token |

The configuration is stored in a local `config` ref [src/views/Home/components/TextGenerate.vue:200]() that mirrors the store's `llmConfig` until saved. This prevents partial edits from affecting active generation operations.

### Configuration Workflow

```mermaid
stateDiagram-v2
    [*] --> DialogClosed
    DialogClosed --> DialogOpen: Click Config Button
    DialogOpen --> EditingConfig: Load from appStore.llmConfig
    
    state EditingConfig {
        [*] --> FieldsEditable
        FieldsEditable --> TestingConnection: Click Test Button
        TestingConnection --> TestLoading: testStatus = LOADING
        TestLoading --> TestSuccess: API responds successfully
        TestLoading --> TestError: API fails
        TestSuccess --> FieldsEditable
        TestError --> FieldsEditable
    }
    
    EditingConfig --> DialogClosed: Click Close (discard changes)
    EditingConfig --> Saving: Click Save
    Saving --> UpdateStore: appStore.updateLLMConfig()
    UpdateStore --> DialogClosed
    DialogClosed --> [*]
```

**Dialog Action Handlers:**

- **Close** [src/views/Home/components/TextGenerate.vue:205-208](): Dismisses dialog and resets local config to store values via `resetConfigDialog()`
- **Test** [src/views/Home/components/TextGenerate.vue:221-257](): Calls `generateText()` with "Hello" prompt to validate connection
- **Save** [src/views/Home/components/TextGenerate.vue:209-212](): Persists `config.value` to `appStore.llmConfig` and closes dialog

**Sources:** [src/views/Home/components/TextGenerate.vue:35-93](), [src/views/Home/components/TextGenerate.vue:200-257](), [locales/zh-CN/common.json:78-86]()

## Text Generation Process

The component implements streaming text generation using the Vercel AI SDK, allowing real-time display of LLM output as it's generated. This provides better user experience compared to waiting for complete responses.

### Streaming Architecture

```mermaid
sequenceDiagram
    participant User
    participant Component as TextGenerate Component
    participant Store as useAppStore
    participant OpenAI as createOpenAI
    participant StreamText as streamText()
    participant LLM as External LLM API
    participant UI as outputText ref
    
    User->>Component: Click Generate Button
    Component->>Component: Check appStore.prompt not empty
    alt Prompt Empty
        Component->>User: Toast Warning (promptRequired)
        Component->>Component: Throw Error
    end
    
    Component->>Store: Read llmConfig (apiUrl, apiKey, modelName)
    Component->>OpenAI: createOpenAI({baseURL, apiKey})
    OpenAI-->>Component: openai client
    
    Component->>Component: Create new AbortController
    Component->>Component: Set isGenerating = true
    Component->>Component: Reset outputText = ''
    
    Component->>StreamText: streamText({model, prompt, abortSignal})
    StreamText->>LLM: HTTP POST (streaming)
    
    loop For each text chunk
        LLM-->>StreamText: Stream chunk
        StreamText-->>Component: Yield textPart
        Component->>UI: outputText += textPart
        UI-->>User: Real-time Display
    end
    
    alt Success
        StreamText-->>Component: Stream complete
        Component->>Component: Return outputText.value
    else Error
        StreamText-->>Component: Error thrown
        Component->>Component: Check if AbortError
        alt Not AbortError
            Component->>User: Toast Error with ActionToastEmbed
        end
        Component->>Component: Rethrow error
    end
    
    Component->>Component: Set isGenerating = false
    Component->>Component: Clear abortController
```

### Generation Method Implementation

The `handleGenerate()` method [src/views/Home/components/TextGenerate.vue:131-192]() implements the following key behaviors:

1. **Validation:** Checks `appStore.prompt` is not empty, throws error with i18n message if missing
2. **Client Creation:** Instantiates OpenAI client with store configuration [src/views/Home/components/TextGenerate.vue:137-140]()
3. **Abort Control:** Creates new `AbortController` for cancellation support [src/views/Home/components/TextGenerate.vue:141]()
4. **State Management:** Sets `isGenerating = true` and clears `outputText` [src/views/Home/components/TextGenerate.vue:142-143]()
5. **Streaming Loop:** Iterates over `result.textStream` asynchronously, appending each chunk [src/views/Home/components/TextGenerate.vue:155-157]()
6. **Error Handling:** Distinguishes between `AbortError` (user cancellation) and genuine errors [src/views/Home/components/TextGenerate.vue:162]()
7. **Cleanup:** Resets state in `finally` block [src/views/Home/components/TextGenerate.vue:188-191]()

### Abort Mechanism

The component supports graceful cancellation via `handleStopGenerate()` [src/views/Home/components/TextGenerate.vue:193-197](), which calls `abortController.abort()` if a generation is active. The AbortSignal is passed to `streamText()` [src/views/Home/components/TextGenerate.vue:153](), allowing the SDK to terminate the HTTP request cleanly.

**Sources:** [src/views/Home/components/TextGenerate.vue:131-197](), [locales/zh-CN/common.json:88-91]()

## Connection Testing

The test functionality validates LLM configuration without affecting the main generation workflow. It uses `generateText()` instead of `streamText()` for simplicity, sending a minimal "Hello" prompt.

### Test Status State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle: testStatus = undefined
    Idle --> Loading: Click Test Button
    Loading --> Success: API responds (200 OK)
    Loading --> Error: API fails or timeout
    Success --> Idle: Dialog closed
    Error --> Idle: Dialog closed
    Error --> Loading: Retry test
    Success --> Loading: Retry test
```

### Test Implementation

The `handleTestConfig()` method [src/views/Home/components/TextGenerate.vue:221-257]() follows this pattern:

1. **Status Update:** Sets `testStatus = TestStatusEnum.LOADING` to display loading indicator on button
2. **Client Creation:** Creates temporary OpenAI client with `config.value` (not store values) [src/views/Home/components/TextGenerate.vue:223]()
3. **API Call:** Executes `generateText()` with fixed "Hello" prompt [src/views/Home/components/TextGenerate.vue:225-228]()
4. **Success Path:** Sets `testStatus = TestStatusEnum.SUCCESS` and shows success toast [src/views/Home/components/TextGenerate.vue:230-231]()
5. **Error Path:** Sets `testStatus = TestStatusEnum.ERROR` and displays detailed error via `ActionToastEmbed` [src/views/Home/components/TextGenerate.vue:234-255]()

The test uses the unsaved `config.value` rather than `appStore.llmConfig`, allowing users to validate settings before persisting them.

**Sources:** [src/views/Home/components/TextGenerate.vue:214-257](), [locales/zh-CN/common.json:92-94]()

## Error Handling and User Feedback

The component implements a sophisticated error handling strategy using custom toast components for detailed error information with actionable buttons.

### Error Categories

| Error Type | Detection | Toast Message | User Action |
|------------|-----------|---------------|-------------|
| **Empty Prompt** | `!appStore.prompt` | `features.llm.errors.promptRequired` | Warning toast, throws error |
| **Generation Failure** | API error (non-abort) | `features.llm.errors.generateFailed` | Error toast with copy button |
| **Connection Test Failure** | Test API error | `features.llm.errors.connectionFailed` | Error toast with copy button |
| **User Abort** | `AbortError` | No toast | Silent cleanup |

### ActionToastEmbed Integration

For generation and test errors, the component creates custom error toasts using the `ActionToastEmbed` component [src/views/Home/components/TextGenerate.vue:166-184](). This pattern provides:

- **Primary Message:** Localized error title
- **Detail Text:** Raw error message from API/SDK
- **Copy Action:** Button to copy full error JSON to clipboard

The component is instantiated via Vue's `h()` render function:

```typescript
h(ActionToastEmbed, {
  message: t('features.llm.errors.generateFailed'),
  detail: String(errorMessage),
  actionText: t('common.buttons.copyErrorDetail'),
  onActionTirgger: () => {
    navigator.clipboard.writeText(
      JSON.stringify({
        message: t('features.llm.errors.generateFailed'),
        detail: String(errorMessage),
      }),
    )
    toast.success(t('common.messages.success.copySuccess'))
  },
})
```

This pattern is repeated for both generation errors [src/views/Home/components/TextGenerate.vue:166-184]() and test errors [src/views/Home/components/TextGenerate.vue:239-253]().

**Sources:** [src/views/Home/components/TextGenerate.vue:159-186](), [src/views/Home/components/TextGenerate.vue:232-256](), [locales/zh-CN/common.json:88-94]()

## State Management and Data Flow

The component maintains a hybrid state architecture, storing transient UI state locally while persisting configuration in the Pinia store.

### State Distribution

```mermaid
graph LR
    subgraph "Local Component State (ref)"
        OutputText["outputText<br/>(generated script)"]
        IsGenerating["isGenerating<br/>(boolean flag)"]
        AbortCtrl["abortController<br/>(AbortController | null)"]
        ConfigLocal["config<br/>(dialog temporary state)"]
        TestStatus["testStatus<br/>(TestStatusEnum)"]
        DialogShow["configDialogShow<br/>(boolean)"]
    end
    
    subgraph "Pinia Store (useAppStore)"
        Prompt["appStore.prompt<br/>(v-model binding)"]
        LLMConfig["appStore.llmConfig<br/>(persisted config)"]
    end
    
    subgraph "Component Props"
        Disabled["disabled<br/>(from parent)"]
    end
    
    subgraph "Exposed Methods"
        HandleGenerate["handleGenerate()"]
        HandleStop["handleStopGenerate()"]
        GetOutput["getCurrentOutputText()"]
        ClearOutput["clearOutputText()"]
    end
    
    Prompt -->|"read"| HandleGenerate
    LLMConfig -->|"read"| HandleGenerate
    HandleGenerate -->|"write"| OutputText
    HandleGenerate -->|"write"| IsGenerating
    
    ConfigLocal -->|"saved via"| LLMConfig
    LLMConfig -->|"initialized from"| ConfigLocal
    
    Disabled -->|"controls"| OutputText
    Disabled -->|"controls"| IsGenerating
    
    OutputText -->|"returned by"| GetOutput
    OutputText -->|"cleared by"| ClearOutput
```

### Store Integration

The component reads from `appStore` for:
- `appStore.prompt` [src/views/Home/components/TextGenerate.vue:7](): Bound directly to prompt textarea via `v-model`
- `appStore.llmConfig` [src/views/Home/components/TextGenerate.vue:138-139](): Used in `handleGenerate()` for API client creation

The component writes to `appStore` via:
- `appStore.updateLLMConfig()` [src/views/Home/components/TextGenerate.vue:210](): Called when saving dialog configuration

The `outputText` ref remains purely local because the generated script is consumed by the parent Home view through the exposed `getCurrentOutputText()` method [src/views/Home/components/TextGenerate.vue:260-262]().

### Exposed API

The component exposes four methods via `defineExpose` [src/views/Home/components/TextGenerate.vue:268]() for parent component orchestration:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `handleGenerate(options?)` | `Promise<string \| undefined>` | Triggers text generation, returns generated text |
| `handleStopGenerate()` | `void` | Aborts active generation |
| `getCurrentOutputText()` | `string` | Retrieves current output value |
| `clearOutputText()` | `void` | Resets output to empty string |

These methods enable the Home view to programmatically control the generation lifecycle and extract the generated script for downstream pipeline stages.

**Sources:** [src/views/Home/components/TextGenerate.vue:111-269](), [src/views/Home/components/TextGenerate.vue:260-268]()

## Internationalization

All user-facing strings are externalized using i18next-vue, accessed via the `useTranslation()` hook [src/views/Home/components/TextGenerate.vue:121]().

### Translation Key Mapping

| UI Element | Translation Key | English Value | Chinese Value |
|------------|-----------------|---------------|---------------|
| Prompt Label | `features.llm.config.promptLabel` | "Prompt" | "提示词" |
| Output Label | `features.llm.config.outputLabel` | "Output Script (Editable)" | "输出文案（可编辑）" |
| Generate Button | `common.buttons.generate` | "Generate" | "生成" |
| Stop Button | `common.buttons.stop` | "Stop" | "停止" |
| Config Button | `common.buttons.config` | "Config" | "配置" |
| Dialog Title | `features.llm.config.configTitle` | "Configure LLM Interface" | "配置大语言模型接口" |
| Model Name Field | `features.llm.config.modelName` | "Model Name" | "模型名称" |
| API URL Field | `features.llm.config.apiUrl` | "API Address" | "API 地址" |
| API Key Field | `features.llm.config.apiKey` | "API Key" | "API Key" |
| Compatibility Note | `features.llm.config.compatibleNote` | "Compatible with OpenAI Standard API" | "兼容任意 OpenAI 标准接口" |

All error messages, success notifications, and validation warnings are similarly externalized under the `features.llm.errors` and `features.llm.success` namespaces [locales/zh-CN/common.json:87-94]().

**Sources:** [src/views/Home/components/TextGenerate.vue:8-101](), [locales/zh-CN/common.json:76-95]()

---

# Page: Video Management Interface

# Video Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locales/zh-CN/common.json](locales/zh-CN/common.json)
- [src/views/Home/components/VideoManage.vue](src/views/Home/components/VideoManage.vue)

</details>



## Overview

The Video Management Interface provides the user interface for selecting, organizing, and previewing video source materials in Stage 3 of the video generation pipeline. Implemented as the `VideoManage.vue` component, it manages asset folder selection, displays video previews in a grid layout, and exposes segment generation functionality to the Home view orchestrator.

This page documents the UI structure, user interactions, and component API. For the rendering pipeline integration, see [3.5](). For the asset selection stage in the pipeline context, see [3.4]().

## Component Structure

The VideoManage component implements a complete asset management interface using two primary Vue components.

```mermaid
graph TB
    subgraph "VideoManage Component"
        VForm["v-form<br/>Form Container"]
        VSheet["v-sheet<br/>Card Layout"]
        FolderRow["Folder Selection Row"]
        PreviewGrid["Preview Grid<br/>3-column layout"]
        RefreshBtn["Refresh Button"]
    end
    
    subgraph "Child Components"
        VTextField["v-text-field<br/>appStore.videoAssetsFolder"]
        VBtn["v-btn<br/>Select Folder"]
        VideoAutoPreview["VideoAutoPreview<br/>×N instances"]
        VEmptyState["v-empty-state<br/>No Content"]
    end
    
    subgraph "Component State"
        videoAssets["videoAssets: Ref<ListFilesFromFolderRecord[]>"]
        videoInfoList["videoInfoList: Ref<VideoInfo[]>"]
        refreshAssetsLoading["refreshAssetsLoading: Ref<boolean>"]
    end
    
    subgraph "Exposed API"
        getVideoSegments["getVideoSegments(duration)<br/>defineExpose"]
    end
    
    VForm --> VSheet
    VSheet --> FolderRow
    VSheet --> PreviewGrid
    VSheet --> RefreshBtn
    
    FolderRow --> VTextField
    FolderRow --> VBtn
    PreviewGrid --> VideoAutoPreview
    PreviewGrid --> VEmptyState
    
    VideoManage --> videoAssets
    VideoManage --> videoInfoList
    VideoManage --> refreshAssetsLoading
    VideoManage --> getVideoSegments
```

**VideoManage Component Architecture**

Sources: [src/views/Home/components/VideoManage.vue:1-64]()

## UI Layout and Components

### Form Container and Disabled State

The component wraps all UI elements in a `v-form` with a `disabled` prop that can be controlled by the parent component during rendering operations:

```mermaid
graph TD
    VForm["v-form<br/>disabled prop binding"]
    VSheet["v-sheet<br/>border, rounded, p-2"]
    FlexCol["flex flex-col<br/>h-full"]
    
    VForm --> VSheet
    VSheet --> FlexCol
    FlexCol --> FolderRow["Folder Selection Row"]
    FlexCol --> PreviewArea["Preview Area<br/>flex-1 h-0"]
    FlexCol --> RefreshSection["Refresh Button Section"]
```

**Form Layout Hierarchy**

Sources: [src/views/Home/components/VideoManage.vue:2-4](), [src/views/Home/components/VideoManage.vue:82-84]()

### Folder Selection Row

The folder selection interface displays the current path and provides a button to open the native folder picker:

| UI Element | Binding/Configuration | Purpose |
|------------|----------------------|---------|
| `v-text-field` | `v-model="appStore.videoAssetsFolder"` | Displays selected folder path |
| Label | `t('features.assets.config.folderLabel')` | i18n label for folder field |
| Readonly attribute | `readonly` | Prevents manual text editing |
| `v-btn` | `@click="handleSelectFolder"` | Triggers folder selection dialog |
| Button icon | `prepend-icon="mdi-folder-open"` | Material Design folder icon |
| Button text | `t('common.buttons.select')` | i18n "Select" button text |

Sources: [src/views/Home/components/VideoManage.vue:5-22](), [locales/zh-CN/common.json:47](), [locales/zh-CN/common.json:127]()

### Preview Grid Layout

The preview area uses a responsive CSS grid to display video assets:

```mermaid
graph TB
    Container["Preview Container<br/>flex-1 h-0 border"]
    
    subgraph "With Assets"
        Grid["grid grid-cols-3 gap-2<br/>overflow-y-auto"]
        Items["VideoAutoPreview<br/>×N items<br/>max-h-[200px]"]
    end
    
    subgraph "Empty State"
        EmptyState["v-empty-state<br/>headline + text"]
    end
    
    Container --> Grid
    Container --> EmptyState
    Grid --> Items
```

**Preview Grid Conditional Rendering**

The grid displays when `videoAssets.length > 0`, otherwise shows an empty state component with translated text:

- Headline: `t('emptyStates.noContent')` → "暂无内容"
- Text: `t('emptyStates.hintSelectFolder')` → "从上面选择一个包含足够分镜素材的文件夹"

Sources: [src/views/Home/components/VideoManage.vue:24-49](), [locales/zh-CN/common.json:63-64]()

## Asset Folder Selection

### Folder Selection Handler

The `handleSelectFolder` function implements the folder selection workflow:

```mermaid
sequenceDiagram
    participant User
    participant Component as "VideoManage"
    participant IPC as "window.electron"
    participant Store as "appStore"
    
    User->>Component: "Click Select Button"
    Component->>IPC: "selectFolder({title, defaultPath})"
    IPC->>User: "Open Native Dialog"
    User->>IPC: "Select Folder Path"
    IPC->>Component: "Return folderPath"
    
    alt "folderPath exists"
        Component->>Store: "videoAssetsFolder = folderPath"
        Component->>Component: "refreshAssets()"
    end
```

**Folder Selection Flow**

The function passes the dialog configuration with:
- `title`: `t('dialogs.selectAssetsFolder')` → "选择分镜素材文件夹"
- `defaultPath`: Current `appStore.videoAssetsFolder` value

Sources: [src/views/Home/components/VideoManage.vue:86-97](), [locales/zh-CN/common.json:68]()

## Asset Refresh System

### Refresh Button

The refresh button is located at the bottom of the component with the following configuration:

| Property | Value | Purpose |
|----------|-------|---------|
| `block` | `true` | Full width button |
| `prepend-icon` | `"mdi-refresh"` | Refresh icon |
| `:disabled` | `disabled \|\| !appStore.videoAssetsFolder` | Disabled when rendering or no folder selected |
| `:loading` | `refreshAssetsLoading` | Shows loading spinner during refresh |
| `@click` | `refreshAssets` | Triggers asset enumeration |

Button text: `t('common.buttons.refreshAssets')` → "刷新素材库"

Sources: [src/views/Home/components/VideoManage.vue:51-61](), [locales/zh-CN/common.json:50]()

### refreshAssets Function

The `refreshAssets` function enumerates and filters video files from the selected folder:

```mermaid
graph TD
    Start["refreshAssets()"]
    CheckPath{"appStore.videoAssetsFolder<br/>exists?"}
    SetLoading["refreshAssetsLoading = true"]
    CallIPC["window.electron.listFilesFromFolder()"]
    FilterMp4["Filter assets.filter<br/>name.endsWith('.mp4')"]
    CheckResults{"videoAssets.length<br/>> 0?"}
    
    CheckEmpty{"Original assets.length<br/>> 0?"}
    
    Start --> CheckPath
    CheckPath -->|"No"| Return["Return Early"]
    CheckPath -->|"Yes"| SetLoading
    SetLoading --> CallIPC
    CallIPC --> FilterMp4
    FilterMp4 --> CheckResults
    
    CheckResults -->|"Yes"| Success["toast.success<br/>loadSucceeded"]
    CheckResults -->|"No"| CheckEmpty
    
    CheckEmpty -->|"Yes"| WarnNoMp4["toast.warning<br/>noMp4InFolder"]
    CheckEmpty -->|"No"| WarnEmpty["toast.warning<br/>assetsFolderEmpty"]
    
    Success --> Finally["refreshAssetsLoading = false"]
    WarnNoMp4 --> Finally
    WarnEmpty --> Finally
```

**Asset Refresh Logic**

Sources: [src/views/Home/components/VideoManage.vue:99-148]()

### Error Handling and User Feedback

The refresh process implements comprehensive error handling with toast notifications:

| Condition | Toast Type | Translation Key | Message (Chinese) |
|-----------|------------|-----------------|-------------------|
| Success with MP4s | `toast.success` | `features.assets.success.loadSucceeded` | "素材读取成功" |
| No MP4 files | `toast.warning` | `features.assets.errors.noMp4InFolder` | "选择的文件夹中不包含MP4视频文件" |
| Empty folder | `toast.warning` | `emptyStates.assetsFolderEmpty` | "选择的文件夹为空" |
| IPC error | `toast.error` with `ActionToastEmbed` | `features.assets.errors.loadFailed` | "素材读取失败，请检查文件夹是否存在" |

The error toast uses `ActionToastEmbed` component to provide a "Copy Error Detail" action for debugging:

Sources: [src/views/Home/components/VideoManage.vue:112-145](), [locales/zh-CN/common.json:129-136]()

## Video Preview System

### VideoAutoPreview Component Integration

Each video asset is rendered in the preview grid using the `VideoAutoPreview` component, which provides hover-to-play functionality and metadata extraction.

```mermaid
graph TB
    Loop["v-for loop<br/>videoAssets array"]
    Container["div.w-full.h-full<br/>max-h-[200px]"]
    Preview["VideoAutoPreview<br/>:asset prop"]
    Loaded["@loaded event"]
    Handler["Event handler<br/>videoInfoList[index] = info"]
    
    Loop --> Container
    Container --> Preview
    Preview --> Loaded
    Loaded --> Handler
```

**Preview Component Rendering**

The grid iterates over `videoAssets` and passes each asset to a `VideoAutoPreview` instance. The `@loaded` event captures video metadata:

```typescript
// Event handler signature
@loaded="(info) => { videoInfoList[index] = info }"
```

Sources: [src/views/Home/components/VideoManage.vue:29-42]()

### VideoInfo Interface

The `VideoAutoPreview` component emits metadata through the `loaded` event:

| Property | Type | Source | Purpose |
|----------|------|--------|---------|
| `duration` | `number` | `video.duration` | Total video length in seconds |
| `width` | `number` | `video.videoWidth` | Video width in pixels |
| `height` | `number` | `video.videoHeight` | Video height in pixels |

The `videoInfoList` ref maintains an indexed array of metadata corresponding to each asset in `videoAssets`:

```typescript
const videoInfoList = ref<VideoInfo[]>([])
```

Sources: [src/views/Home/components/VideoManage.vue:154](), [src/views/Home/components/VideoManage.vue:74]()

## Segment Generation Algorithm

The `getVideoSegments` function generates randomized video segments to match a target duration for the final rendered video.

### Algorithm Overview

```mermaid
graph TD
    Start["getVideoSegments({duration})"]
    CalcTotal["videeAssetsTotalDuration = Σ videoInfoList.duration"]
    CheckTotal{"totalDuration >= 1?"}
    ThrowError["throw Error<br/>durationInsufficient"]
    
    Init["Initialize segments<br/>videoFiles=[], timeRanges=[]<br/>currentTotalDuration=0"]
    
    WhileLoop{"currentTotalDuration<br/>< target?"}
    CheckPool{"tempVideoAssets<br/>empty?"}
    ResetPool["tempVideoAssets = clone(videoAssets)"]
    
    SelectRandom["randomAsset = random.choice()<br/>randomAssetIndex = findIndex()"]
    RemoveFromPool["tempVideoAssets.splice(index, 1)"]
    
    CheckDuration{"duration <<br/>minSegmentDuration?"}
    AddFull["Add full asset<br/>timeRange: [0, duration]"]
    CalcSegment["Calculate random segment<br/>duration & start position"]
    AddSegment["Add segment<br/>timeRange: [start, end]"]
    
    UpdateTotal["currentTotalDuration += segmentDuration"]
    
    Return["return {videoFiles, timeRanges}"]
    
    Start --> CalcTotal
    CalcTotal --> CheckTotal
    CheckTotal -->|"< 1"| ThrowError
    CheckTotal -->|">= 1"| Init
    Init --> WhileLoop
    
    WhileLoop -->|"No"| Return
    WhileLoop -->|"Yes"| CheckPool
    CheckPool -->|"Yes"| ResetPool
    CheckPool -->|"No"| SelectRandom
    ResetPool --> SelectRandom
    
    SelectRandom --> RemoveFromPool
    RemoveFromPool --> CheckDuration
    CheckDuration -->|"Yes"| AddFull
    CheckDuration -->|"No"| CalcSegment
    AddFull --> UpdateTotal
    CalcSegment --> AddSegment
    AddSegment --> UpdateTotal
    UpdateTotal --> WhileLoop
```

**Segment Generation Algorithm Flow**

Sources: [src/views/Home/components/VideoManage.vue:155-244]()

### Segment Constraints

The algorithm enforces constraints on segment selection:

| Constant | Value | Purpose |
|----------|-------|---------|
| `minSegmentDuration` | `2` seconds | Minimum clip length to avoid jarring cuts |
| `maxSegmentDuration` | `15` seconds | Maximum clip length for variety |
| Time precision helper | `trunc3(n) = ((n * 1e3) << 0) / 1e3` | Truncates to 3 decimal places |

Sources: [src/views/Home/components/VideoManage.vue:174-179]()

### Random Selection Logic

The algorithm uses the `random` library for asset selection:

```typescript
import random from 'random'

// Select random asset from pool
const randomAsset = random.choice(tempVideoAssets)!

// Select random segment within asset
let randomSegmentDuration = random.float(
  minSegmentDuration,
  Math.min(maxSegmentDuration, randomAssetInfo.duration)
)

let randomSegmentStart = random.float(0, randomAssetInfo.duration - randomSegmentDuration)
```

The `tempVideoAssets` pool is cloned from `videoAssets` and depleted during selection. When empty, it resets to ensure all assets can be reused.

Sources: [src/views/Home/components/VideoManage.vue:76](), [src/views/Home/components/VideoManage.vue:178-184](), [src/views/Home/components/VideoManage.vue:188]()

### Edge Case Handling

The algorithm handles several edge cases:

| Case | Condition | Behavior |
|------|-----------|----------|
| Short asset | `duration < minSegmentDuration` | Use entire asset without segmentation |
| Final segment overflow | `currentDuration + segment > target` | Truncate segment to exactly match target |
| Final segment too short | `remaining < minSegmentDuration` | Extend final segment to use remaining duration |

Sources: [src/views/Home/components/VideoManage.vue:195-219]()

### Return Value

The function returns an object matching the `RenderVideoParams` interface:

```typescript
type SegmentOutput = Pick<RenderVideoParams, 'videoFiles' | 'timeRanges'>

// Structure:
{
  videoFiles: string[],        // Absolute file paths
  timeRanges: string[][]       // [["0.000", "5.234"], ["3.456", "8.901"], ...]
}
```

Sources: [src/views/Home/components/VideoManage.vue:170-173](), [src/views/Home/components/VideoManage.vue:73]()

## Integration with Rendering Pipeline

The video asset management system exposes the `getVideoSegments` method to parent components through Vue's `defineExpose` API, allowing the rendering system to request video segments on demand.

```mermaid
graph LR
    subgraph "Asset Management"
        VM["video-manage.vue"]
        GVS["getVideoSegments()"]
        VA["videoAssets[]"]
        VI["videoInfoList[]"]
    end
    
    subgraph "Rendering Pipeline"
        RC["Render Controller"]
        RVP["RenderVideoParams"]
        FFmpeg["FFmpeg Processing"]
    end
    
    VM --> GVS
    GVS --> VA
    GVS --> VI
    RC --> GVS
    GVS --> RVP
    RVP --> FFmpeg
```

**Asset Management to Rendering Integration**

The exposed interface allows other components to request video segments with specific duration requirements, making the asset management system a crucial component in the automated video generation workflow.

Sources: [src/views/Home/components/video-manage.vue:213](), [src/views/Home/components/video-manage.vue:73]()

---

# Page: TTS Control Interface

# TTS Control Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locales/zh-CN/common.json](locales/zh-CN/common.json)
- [src/views/Home/components/TtsControl.vue](src/views/Home/components/TtsControl.vue)

</details>



## Purpose and Scope

The TTS Control Interface is the user-facing component responsible for configuring and testing text-to-speech synthesis using Microsoft Edge TTS. This component is located at [src/views/Home/components/TtsControl.vue]() and provides controls for voice selection, speed adjustment, and preview functionality. It represents Stage 2 in the video generation pipeline and is orchestrated by the Home view (see [5.2](#5.2)).

For information about the underlying TTS backend module that performs actual synthesis, see [4.2](#4.2). For details on how the Home view coordinates this component with others, see [3.3](#3.3).

---

## Component Architecture

The `TtsControl` component is a self-contained Vue form that manages Edge TTS configuration through the global Pinia store. It exposes a single public method `synthesizedSpeechToFile` that the parent Home view calls during the video generation pipeline.

### Component Structure

```mermaid
graph TB
    subgraph "TtsControl.vue Component"
        Template["Template Layer<br/>(v-form)"]
        Script["Script Setup Layer"]
        Exposed["Exposed API<br/>synthesizedSpeechToFile()"]
    end
    
    subgraph "UI Controls"
        LanguageCombo["v-combobox<br/>appStore.language"]
        GenderSelect["v-select<br/>appStore.gender"]
        VoiceSelect["v-select<br/>appStore.voice"]
        SpeedSelect["v-select<br/>appStore.speed"]
        TryText["v-text-field<br/>appStore.tryListeningText"]
        TryBtn["v-btn<br/>handleTryListening()"]
    end
    
    subgraph "Computed Properties"
        FilteredVoices["filteredVoicesList<br/>Filters by language & gender"]
        GenderItems["genderItems<br/>Male/Female labels"]
        SpeedItems["speedItems<br/>-30/0/30 labels"]
    end
    
    subgraph "Store Integration"
        AppStore["useAppStore()<br/>State Management"]
        VoicesList["originalVoicesList<br/>Full voice list cache"]
    end
    
    subgraph "IPC Handlers"
        GetVoices["window.electron.edgeTtsGetVoiceList()"]
        SynthBase64["window.electron.edgeTtsSynthesizeToBase64()"]
        SynthFile["window.electron.edgeTtsSynthesizeToFile()"]
    end
    
    Template --> LanguageCombo
    Template --> GenderSelect
    Template --> VoiceSelect
    Template --> SpeedSelect
    Template --> TryText
    Template --> TryBtn
    
    LanguageCombo --> AppStore
    GenderSelect --> AppStore
    VoiceSelect --> AppStore
    SpeedSelect --> AppStore
    TryText --> AppStore
    
    VoiceSelect --> FilteredVoices
    FilteredVoices --> VoicesList
    FilteredVoices --> AppStore
    
    Script --> GenderItems
    Script --> SpeedItems
    
    TryBtn --> TryListeningLoading["tryListeningLoading ref"]
    TryBtn --> ConfigValid["configValid() validation"]
    TryBtn --> SynthBase64
    
    Exposed --> ConfigValid
    Exposed --> SynthFile
    
    Script --> GetVoices
    GetVoices --> VoicesList
```

**Sources:** [src/views/Home/components/TtsControl.vue:1-218]()

---

## State Management

The component relies heavily on the global Pinia store for persistent configuration. All TTS settings are stored in `useAppStore()` and automatically saved to the SQLite database when changed.

### Store Properties

| Property | Type | Purpose |
|----------|------|---------|
| `language` | `string` | Selected language (e.g., "Chinese", "English") |
| `gender` | `'Male' \| 'Female'` | Selected voice gender |
| `voice` | `Voice \| null` | Selected voice object with `Name`, `ShortName`, `FriendlyName`, `Gender` |
| `speed` | `number` | Speech rate modifier (-30 = slow, 0 = normal, 30 = fast) |
| `tryListeningText` | `string` | Preview text for testing |
| `originalVoicesList` | `Voice[]` | Full list of available Edge TTS voices |

**Sources:** [src/views/Home/components/TtsControl.vue:4-43](), [src/views/Home/components/TtsControl.vue:61-67]()

---

## Voice Selection Logic

The voice selection process uses a cascading filter approach where language and gender selections narrow down the available voices.

### Voice Filtering Flow

```mermaid
sequenceDiagram
    participant User
    participant LanguageCombo as "v-combobox<br/>(language)"
    participant GenderSelect as "v-select<br/>(gender)"
    participant VoiceSelect as "v-select<br/>(voice)"
    participant FilteredVoices as "filteredVoicesList<br/>(computed)"
    participant Store as "appStore"
    participant ClearVoice as "clearVoice()"
    
    User->>LanguageCombo: Select Language
    LanguageCombo->>Store: Update appStore.language
    LanguageCombo->>ClearVoice: Trigger clearVoice()
    ClearVoice->>Store: Set appStore.voice = null
    Note over FilteredVoices: Reactively recomputes
    FilteredVoices->>Store: Read language, gender
    FilteredVoices->>Store: Read originalVoicesList
    FilteredVoices->>FilteredVoices: Filter by language in FriendlyName<br/>AND gender match
    FilteredVoices->>VoiceSelect: Update :items
    
    User->>GenderSelect: Select Gender
    GenderSelect->>Store: Update appStore.gender
    GenderSelect->>ClearVoice: Trigger clearVoice()
    ClearVoice->>Store: Set appStore.voice = null
    Note over FilteredVoices: Reactively recomputes
    FilteredVoices->>VoiceSelect: Update :items with new filter
    
    User->>VoiceSelect: Select Voice
    VoiceSelect->>Store: Update appStore.voice<br/>(entire Voice object)
```

**Sources:** [src/views/Home/components/TtsControl.vue:135-140](), [src/views/Home/components/TtsControl.vue:5-30](), [src/views/Home/components/TtsControl.vue:131-133]()

### Filter Implementation

The `filteredVoicesList` computed property [src/views/Home/components/TtsControl.vue:135-140]() implements the filtering logic:

```typescript
const filteredVoicesList = computed(() => {
  if (!appStore.language || !appStore.gender) return []
  return appStore.originalVoicesList.filter(
    (voice) => voice.FriendlyName.includes(appStore.language!) && voice.Gender === appStore.gender,
  )
})
```

The filter checks:
1. **Language match:** `FriendlyName.includes(appStore.language!)` - searches for language substring in the friendly name
2. **Gender match:** `voice.Gender === appStore.gender` - exact equality check

**Sources:** [src/views/Home/components/TtsControl.vue:135-140]()

---

## Voice List Initialization

On component mount, the component fetches the complete Edge TTS voice catalog and validates the previously selected voice.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Lifecycle as "onMounted()"
    participant FetchVoices as "fetchVoices()"
    participant IPC as "window.electron"
    participant EdgeTTS as "Edge TTS Service"
    participant Store as "appStore"
    participant Toast as "toast (vue-toastification)"
    
    Lifecycle->>FetchVoices: Call fetchVoices()
    FetchVoices->>IPC: edgeTtsGetVoiceList()
    IPC->>EdgeTTS: HTTP Request
    EdgeTTS-->>IPC: Voice List JSON
    
    alt Success
        IPC-->>FetchVoices: Return Voice[]
        FetchVoices->>Store: Update originalVoicesList
        FetchVoices->>FetchVoices: Log to console
    else Network Error
        IPC-->>FetchVoices: Throw Error
        FetchVoices->>Toast: error() with ActionToastEmbed
        Note over Toast: Display error with<br/>"Copy Error Detail" button
    end
    
    Lifecycle->>Store: Check if voice.Name exists<br/>in originalVoicesList
    
    alt Voice Not Found
        Lifecycle->>Store: Set appStore.voice = null
        Note over Store: User must reselect voice
    end
```

**Sources:** [src/views/Home/components/TtsControl.vue:186-191](), [src/views/Home/components/TtsControl.vue:157-185]()

### Error Handling

Voice fetch errors display a toast notification with the `ActionToastEmbed` component [src/views/Home/components/TtsControl.vue:164-183](), which renders:
- Main message: `features.tts.errors.fetchVoicesFailed` (localized)
- Detailed error message from exception
- "Copy Error Detail" action button

**Sources:** [src/views/Home/components/TtsControl.vue:157-185](), [locales/zh-CN/common.json:114]()

---

## Try-Listen Functionality

The try-listen feature allows users to preview a voice before using it in production. This uses the `edgeTtsSynthesizeToBase64` IPC handler to generate audio without saving to disk.

### Try-Listen Data Flow

```mermaid
graph LR
    subgraph "User Interaction"
        User[/"User clicks<br/>Try Listen button"/]
        Button["v-btn<br/>@click=handleTryListening"]
    end
    
    subgraph "Validation Layer"
        ConfigValid["configValid()<br/>Check voice & text"]
        VoiceCheck{"appStore.voice<br/>exists?"}
        TextCheck{"appStore.tryListeningText<br/>not empty?"}
    end
    
    subgraph "Synthesis Request"
        BuildParams["Build params:<br/>{ text, voice, options }"]
        IPCCall["window.electron<br/>.edgeTtsSynthesizeToBase64()"]
    end
    
    subgraph "Audio Playback"
        Base64Response["Base64 MP3 string"]
        AudioObj["new Audio()<br/>data:audio/mp3;base64,..."]
        Play["audio.play()"]
    end
    
    subgraph "User Feedback"
        LoadingState["tryListeningLoading = true"]
        ToastInfo["toast.info()<br/>'Play try audio'"]
        ToastError["toast.error()<br/>ActionToastEmbed"]
    end
    
    User --> Button
    Button --> LoadingState
    Button --> ConfigValid
    ConfigValid --> VoiceCheck
    VoiceCheck -->|"false"| ToastWarning1["toast.warning()<br/>'Select voice'"]
    VoiceCheck -->|"true"| TextCheck
    TextCheck -->|"false"| ToastWarning2["toast.warning()<br/>'Text empty'"]
    TextCheck -->|"true"| BuildParams
    
    BuildParams --> IPCCall
    IPCCall -->|"Success"| Base64Response
    IPCCall -->|"Error"| ToastError
    
    Base64Response --> AudioObj
    AudioObj --> Play
    Play --> ToastInfo
    
    ToastInfo --> LoadingEnd["tryListeningLoading = false"]
    ToastError --> LoadingEnd
```

**Sources:** [src/views/Home/components/TtsControl.vue:88-130](), [src/views/Home/components/TtsControl.vue:74-86]()

### Implementation Details

The `handleTryListening` function [src/views/Home/components/TtsControl.vue:89-130]() performs the following steps:

1. **Validation** [src/views/Home/components/TtsControl.vue:90](): Calls `configValid()` to ensure voice and text are set
2. **Set Loading State** [src/views/Home/components/TtsControl.vue:92](): `tryListeningLoading.value = true`
3. **IPC Synthesis** [src/views/Home/components/TtsControl.vue:94-100](): Calls `edgeTtsSynthesizeToBase64` with:
   - `text`: `appStore.tryListeningText`
   - `voice`: `appStore.voice!.ShortName`
   - `options.rate`: `appStore.speed`
4. **Audio Playback** [src/views/Home/components/TtsControl.vue:101-102](): Creates `Audio` element with base64 data URI and plays
5. **User Notification** [src/views/Home/components/TtsControl.vue:103](): Shows info toast

**Sources:** [src/views/Home/components/TtsControl.vue:88-130]()

---

## Production Synthesis API

The component exposes the `synthesizedSpeechToFile` method via `defineExpose` [src/views/Home/components/TtsControl.vue:212](), allowing the Home view orchestrator to trigger synthesis during the pipeline.

### Exposed Method Signature

```typescript
async function synthesizedSpeechToFile(option: { 
  text: string
  withCaption?: boolean 
}): Promise<{
  duration: number
  audioPath: string
  captionPath?: string
}>
```

**Sources:** [src/views/Home/components/TtsControl.vue:193-212]()

### Synthesis Process

```mermaid
sequenceDiagram
    participant Home as "Home View"
    participant Method as "synthesizedSpeechToFile()"
    participant Validation as "configValid()"
    participant IPC as "window.electron"
    participant TTS as "electron/tts/index.ts"
    participant FS as "File System"
    
    Home->>Method: Call with { text, withCaption }
    Method->>Validation: Check config validity
    
    alt Invalid Config
        Validation-->>Method: Return false
        Method-->>Home: Throw Error<br/>"TTS config invalid"
    end
    
    Validation-->>Method: Return true
    Method->>IPC: edgeTtsSynthesizeToFile({<br/>  text,<br/>  voice: appStore.voice.ShortName,<br/>  options: { rate: appStore.speed },<br/>  withCaption<br/>})
    
    IPC->>TTS: Forward request
    TTS->>TTS: Generate unique filename<br/>in temp directory
    TTS->>TTS: Call Edge TTS API
    TTS->>FS: Write audio file (.mp3)
    
    alt withCaption = true
        TTS->>FS: Write caption file (.srt)
    end
    
    TTS->>TTS: Probe audio duration<br/>using ffprobe
    TTS-->>IPC: Return {<br/>  duration,<br/>  audioPath,<br/>  captionPath?<br/>}
    
    IPC-->>Method: Return result
    
    alt Success
        Method-->>Home: Return result object
    else Error
        Method->>Method: Log to console
        Method-->>Home: Throw Error<br/>"Synthesis failed"
    end
```

**Sources:** [src/views/Home/components/TtsControl.vue:193-210]()

### Error Handling Strategy

The method implements two-level error handling:

1. **Pre-validation** [src/views/Home/components/TtsControl.vue:194](): Throws localized error if `configValid()` returns false
2. **Synthesis errors** [src/views/Home/components/TtsControl.vue:206-209](): Catches exceptions, logs to console, and throws localized error message

This allows the Home view to catch errors and display them consistently with other pipeline stages (see [3.3](#3.3)).

**Sources:** [src/views/Home/components/TtsControl.vue:193-210]()

---

## Localized Speed Settings

The speed control uses discrete presets rather than a continuous slider, mapped to Edge TTS rate values.

### Speed Configuration

| Label Key | Display Value | Rate Value | Description |
|-----------|---------------|------------|-------------|
| `features.tts.config.speedSlow` | "慢" (Slow) | `-30` | 30% slower than normal |
| `features.tts.config.speedMedium` | "中" (Medium) | `0` | Normal speaking rate |
| `features.tts.config.speedFast` | "快" (Fast) | `30` | 30% faster than normal |

**Sources:** [src/views/Home/components/TtsControl.vue:149-155](), [locales/zh-CN/common.json:109-111]()

### Implementation

```typescript
const speedItems = computed(() => {
  return [
    { label: t('features.tts.config.speedSlow'), value: -30 },
    { label: t('features.tts.config.speedMedium'), value: 0 },
    { label: t('features.tts.config.speedFast'), value: 30 },
  ]
})
```

The `value` field maps directly to the Edge TTS `rate` option, which accepts percentage adjustments.

**Sources:** [src/views/Home/components/TtsControl.vue:149-155]()

---

## Disabled State Propagation

The component accepts a `disabled` prop from the parent Home view, which disables the entire form during rendering operations.

### Prop Definition and Usage

```vue
<v-form :disabled="disabled">
  <!-- All form controls inherit disabled state -->
</v-form>

<v-btn :disabled="disabled" @click="handleTryListening">
  <!-- Try Listen button also disabled -->
</v-btn>
```

**Sources:** [src/views/Home/components/TtsControl.vue:3](), [src/views/Home/components/TtsControl.vue:49](), [src/views/Home/components/TtsControl.vue:70-72]()

When the Home view enters the `Rendering` status, it passes `disabled={true}` to prevent configuration changes mid-pipeline.

---

## Error Display Patterns

The component uses `ActionToastEmbed` for detailed error reporting with user actions. This pattern is consistent across both voice fetching and try-listen failures.

### Error Toast Structure

```mermaid
graph TB
    subgraph "Error Occurrence"
        TriggerError["Exception thrown"]
    end
    
    subgraph "Error Processing"
        ExtractMsg["Extract message:<br/>error?.error?.message<br/>|| error?.message<br/>|| error"]
    end
    
    subgraph "Toast Rendering"
        VNode["h(ActionToastEmbed, {<br/>  message: localized,<br/>  detail: String(errorMessage),<br/>  actionText: 'Copy Error Detail',<br/>  onActionTrigger: copyFn<br/>})"]
    end
    
    subgraph "User Actions"
        Display["Display toast with:<br/>- Main message<br/>- Detailed error<br/>- Action button"]
        CopyAction["User clicks 'Copy Error Detail'"]
        Clipboard["navigator.clipboard.writeText(<br/>  JSON.stringify({<br/>    message,<br/>    detail<br/>  })<br/>)"]
        SuccessToast["toast.success()<br/>'Copy success'"]
    end
    
    TriggerError --> ExtractMsg
    ExtractMsg --> VNode
    VNode --> Display
    Display --> CopyAction
    CopyAction --> Clipboard
    Clipboard --> SuccessToast
```

**Sources:** [src/views/Home/components/TtsControl.vue:104-126](), [src/views/Home/components/TtsControl.vue:164-183]()

### Error Message Extraction

Both error handlers use the same extraction pattern [src/views/Home/components/TtsControl.vue:106](), [src/views/Home/components/TtsControl.vue:163]():

```typescript
const errorMessage = error?.error?.message || error?.message || error
```

This handles errors from multiple sources:
- IPC handler errors with nested structure
- JavaScript native errors
- String error messages

**Sources:** [src/views/Home/components/TtsControl.vue:106](), [src/views/Home/components/TtsControl.vue:163]()

---

## Integration with Pipeline

The Home view orchestrator calls `synthesizedSpeechToFile` during Stage 2 of the video generation pipeline. The component's reactive state automatically updates the UI when the Home view changes the disabled state.

### Component Lifecycle in Pipeline

```mermaid
stateDiagram-v2
    [*] --> Idle: Component mounted
    Idle --> VoicesFetching: onMounted()
    VoicesFetching --> Idle: Voices loaded
    VoicesFetching --> Error: Fetch failed
    Error --> Idle: User dismisses toast
    
    Idle --> TryListen: User clicks Try Listen
    TryListen --> Idle: Audio plays
    TryListen --> Error: Synthesis failed
    
    Idle --> Disabled: Home starts pipeline
    Disabled --> Synthesizing: Home calls synthesizedSpeechToFile()
    Synthesizing --> Disabled: Returns result
    Synthesizing --> Error: Synthesis failed
    Error --> Disabled: Error thrown to Home
    
    Disabled --> Idle: Home completes/fails pipeline
```

**Sources:** [src/views/Home/components/TtsControl.vue:1-218]()

The component remains in the `Disabled` state throughout pipeline execution, preventing user modifications that could cause inconsistencies. See [3.3](#3.3) for the complete pipeline integration.

---

## Translation Keys

The component uses the following i18n keys from `locales/zh-CN/common.json`:

### Configuration Labels
- `features.tts.config.language` [locales/zh-CN/common.json:98]()
- `features.tts.config.gender` [locales/zh-CN/common.json:99]()
- `features.tts.config.voice` [locales/zh-CN/common.json:100]()
- `features.tts.config.speed` [locales/zh-CN/common.json:101]()
- `features.tts.config.tryText` [locales/zh-CN/common.json:102]()
- `features.tts.config.tryListen` [locales/zh-CN/common.json:103]()

### Gender Options
- `features.tts.config.genderMale` [locales/zh-CN/common.json:107]()
- `features.tts.config.genderFemale` [locales/zh-CN/common.json:108]()

### Speed Options
- `features.tts.config.speedSlow` [locales/zh-CN/common.json:109]()
- `features.tts.config.speedMedium` [locales/zh-CN/common.json:110]()
- `features.tts.config.speedFast` [locales/zh-CN/common.json:111]()

### Error Messages
- `features.tts.errors.fetchVoicesFailed` [locales/zh-CN/common.json:114]()
- `features.tts.errors.synthesisFailed` [locales/zh-CN/common.json:115]()
- `features.tts.errors.configInvalid` [locales/zh-CN/common.json:118]()
- `features.tts.errors.trySynthesisNetwork` [locales/zh-CN/common.json:119]()

### Warning Messages
- `features.tts.config.selectVoiceWarning` [locales/zh-CN/common.json:105]()
- `features.tts.config.tryTextEmptyWarning` [locales/zh-CN/common.json:106]()

**Sources:** [locales/zh-CN/common.json:96-124]()

---

# Page: Shared Components and Error Handling

# Shared Components and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ActionToastEmbed.vue](src/components/ActionToastEmbed.vue)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

This document covers the reusable UI components and error handling mechanisms that provide consistent user feedback throughout the application. It focuses on the `ActionToastEmbed` component for rich error display and the comprehensive error handling patterns implemented in the video generation pipeline.

For information about the core UI components that orchestrate video generation, see [Home View Orchestrator](#5.2). For details on the overall state management system, see [State Management](#2.5).

---

## ActionToastEmbed Component

### Component Structure

The `ActionToastEmbed` component is a specialized toast notification embed that displays error messages with detailed information and an action button. It is designed to be embedded within toast notifications to provide enhanced error reporting capabilities.

```mermaid
graph TB
    subgraph "ActionToastEmbed Component"
        Props["Props<br/>{message, detail, actionText}"]
        Template["Template<br/>Error Display"]
        Emit["Emit<br/>actionTirgger"]
        
        Props --> Template
        Template --> DetailComputed["Computed: detailShort<br/>Truncates detail to 100 chars"]
        Template --> ActionButton["Action Button<br/>Triggers emit"]
        ActionButton --> Emit
    end
    
    subgraph "Usage Pattern"
        ToastError["toast.error()"]
        VNodeRender["h() VNode Render"]
        ActionHandler["Action Handler<br/>Copy to clipboard"]
        
        ToastError --> VNodeRender
        VNodeRender --> Props
        Emit --> ActionHandler
    end
```

**Sources:** [src/components/ActionToastEmbed.vue:1-36]()

### Component Interface

The component accepts three required properties:

| Property | Type | Description |
|----------|------|-------------|
| `message` | string | Primary error message displayed prominently |
| `detail` | string | Detailed error information (truncated if > 100 chars) |
| `actionText` | string | Label for the action button |

The component emits a single event:

| Event | Description |
|-------|-------------|
| `actionTirgger` | Emitted when user clicks the action button |

**Sources:** [src/components/ActionToastEmbed.vue:19-26]()

### Detail Truncation Logic

The component implements automatic detail truncation to prevent excessively long error messages from overwhelming the UI:

```mermaid
flowchart LR
    DetailProp["detail prop"]
    CheckLength{"length > 100?"}
    Truncate["Slice to 100 chars<br/>+ '...'"]
    FullDetail["Show full detail"]
    Display["Display detailShort"]
    
    DetailProp --> CheckLength
    CheckLength -->|Yes| Truncate
    CheckLength -->|No| FullDetail
    Truncate --> Display
    FullDetail --> Display
```

**Sources:** [src/components/ActionToastEmbed.vue:28-30]()

---

## Toast Notification System

### Integration with vue-toastification

The application uses the `vue-toastification` library for displaying toast notifications across all components. The Home view orchestrator serves as the primary consumer of this system.

```mermaid
graph TB
    subgraph "Toast System Initialization"
        VueApp["Vue Application<br/>src/main.ts"]
        ToastPlugin["vue-toastification Plugin"]
        VueApp --> ToastPlugin
    end
    
    subgraph "Component Usage"
        HomeView["Home View<br/>src/views/Home/index.vue"]
        UseToast["useToast() composable"]
        ToastInstance["toast instance"]
        
        HomeView --> UseToast
        UseToast --> ToastInstance
    end
    
    subgraph "Toast Types"
        ToastInstance --> Success["toast.success()<br/>Operation succeeded"]
        ToastInstance --> Error["toast.error()<br/>Operation failed"]
        ToastInstance --> Warning["toast.warning()<br/>Validation failed"]
        ToastInstance --> Info["toast.info()<br/>Status update"]
    end
    
    subgraph "Custom Error Toast"
        Error --> CustomComponent["component: { render }"]
        CustomComponent --> HFunction["h(ActionToastEmbed, props)"]
        HFunction --> ActionToastEmbed["ActionToastEmbed VNode"]
    end
```

**Sources:** [src/views/Home/index.vue:40-45]()

### Toast Usage Patterns

The Home view demonstrates four distinct toast notification patterns:

| Toast Type | Usage Scenario | Example |
|------------|----------------|---------|
| `toast.success()` | Operation completed successfully | Video render succeeded, clipboard copy succeeded |
| `toast.error()` | Operation failed with error details | Render failed, BGM list failed |
| `toast.warning()` | Validation error before operation | Missing output path, invalid size configuration |
| `toast.info()` | Status update or informational message | Batch mode starting next render, render canceled |

**Sources:** [src/views/Home/index.vue:54-65, 162-163, 166-167, 218]()

---

## Error Handling Patterns

### Validation Error Pattern

The orchestrator implements comprehensive pre-flight validation before starting the render pipeline. Each validation check displays a translated warning message using the toast system.

```mermaid
sequenceDiagram
    participant User
    participant handleRenderVideo
    participant appStore
    participant toast
    participant t
    
    User->>handleRenderVideo: Click Render
    handleRenderVideo->>appStore: Check outputFileName
    alt outputFileName empty
        handleRenderVideo->>t: Get translation key
        t-->>handleRenderVideo: Translated message
        handleRenderVideo->>toast: toast.warning()
        toast-->>User: Display warning
        handleRenderVideo-->>User: Return early
    end
    
    handleRenderVideo->>appStore: Check outputPath
    alt outputPath empty
        handleRenderVideo->>toast: toast.warning()
        toast-->>User: Display warning
        handleRenderVideo-->>User: Return early
    end
    
    handleRenderVideo->>appStore: Check outputSize
    alt width/height invalid
        handleRenderVideo->>toast: toast.warning()
        toast-->>User: Display warning
        handleRenderVideo-->>User: Return early
    end
    
    handleRenderVideo->>handleRenderVideo: Proceed with render
```

**Sources:** [src/views/Home/index.vue:53-65]()

### Nested Try-Catch Error Pattern

The render pipeline implements a nested error handling structure where individual stages can fail independently, with specialized error handling for each failure scenario.

```mermaid
graph TB
    subgraph "Outer Try-Catch Block"
        OuterTry["try {"]
        
        subgraph "Stage 1: Generate Text"
            GenText["TextGenerateInstance.handleGenerate()"]
            StatusCheck1["Check renderStatus"]
        end
        
        subgraph "Stage 2: TTS Synthesis"
            TTSValidation["Validate duration != 0"]
            StatusCheck2["Check renderStatus"]
        end
        
        subgraph "Stage 3: Video Segments"
            GetSegments["VideoManageInstance.getVideoSegments()"]
            StatusCheck3["Check renderStatus"]
        end
        
        subgraph "Stage 4: Render"
            RenderVideo["window.electron.renderVideo()"]
        end
        
        OuterCatch["catch (error)"]
        ErrorToast["ActionToastEmbed Toast"]
        UpdateFailed["updateRenderStatus(Failed)"]
    end
    
    subgraph "Inner Try-Catch: BGM"
        InnerTry["try { Get BGM List }"]
        InnerCatch["catch (error)"]
        BGMErrorToast["ActionToastEmbed Toast<br/>BGM list failed"]
    end
    
    OuterTry --> InnerTry
    InnerTry --> InnerCatch
    InnerCatch --> BGMErrorToast
    
    OuterTry --> GenText
    GenText --> StatusCheck1
    StatusCheck1 --> TTSValidation
    TTSValidation --> StatusCheck2
    StatusCheck2 --> GetSegments
    GetSegments --> StatusCheck3
    StatusCheck3 --> RenderVideo
    
    GenText -.->|Error| OuterCatch
    TTSValidation -.->|Error| OuterCatch
    GetSegments -.->|Error| OuterCatch
    RenderVideo -.->|Error| OuterCatch
    
    OuterCatch --> ErrorToast
    ErrorToast --> UpdateFailed
```

**Sources:** [src/views/Home/index.vue:68-102, 104-195]()

### Error Message Extraction Pattern

The application implements a consistent pattern for extracting error messages from various error object structures:

```mermaid
flowchart TB
    ErrorObject["error object"]
    Extract["errorMessage =<br/>error?.error?.message ||<br/>error?.message ||<br/>error"]
    ToString["String(errorMessage)"]
    UseInToast["Use in ActionToastEmbed<br/>detail prop"]
    
    ErrorObject --> Extract
    Extract --> ToString
    ToString --> UseInToast
```

This pattern handles error objects from:
- IPC responses with nested `error.error.message` structure
- Standard JavaScript errors with `error.message`
- Primitive error values (strings, numbers)

**Sources:** [src/views/Home/index.vue:80, 173]()

---

## Rich Error Display Pattern

### VNode-Based Custom Toast

The application uses Vue's `h()` function to create virtual nodes for custom toast content, enabling full component composition with proper TypeScript type inference:

```mermaid
sequenceDiagram
    participant ErrorCatch as "catch block"
    participant ToastError as "toast.error()"
    participant HFunction as "h() function"
    participant ActionToastEmbed as "ActionToastEmbed"
    participant Clipboard as "navigator.clipboard"
    
    ErrorCatch->>ToastError: Call with component option
    ToastError->>HFunction: render: () => h(ActionToastEmbed)
    HFunction->>ActionToastEmbed: Create VNode with props
    Note over ActionToastEmbed: Props:<br/>- message<br/>- detail<br/>- actionText<br/>- onActionTirgger
    ActionToastEmbed-->>ToastError: Return VNode
    ToastError-->>User: Display rich toast
    
    User->>ActionToastEmbed: Click action button
    ActionToastEmbed->>Clipboard: writeText(JSON.stringify(error))
    Clipboard-->>ActionToastEmbed: Copy succeeded
    ActionToastEmbed->>ToastError: toast.success(copySuccess)
    ToastError-->>User: Confirmation toast
```

**Sources:** [src/views/Home/index.vue:81-99, 174-192]()

### Error Detail Format

When copying error details to the clipboard, the application stringifies a structured error object containing both the translated message and the raw error detail:

```javascript
JSON.stringify({
  message: t('features.render.errors.failed'),
  detail: String(errorMessage),
})
```

This format provides developers with both user-facing context and technical details for debugging.

**Sources:** [src/views/Home/index.vue:90-94, 184-187]()

---

## User Feedback Mechanisms

### Success Feedback Flow

```mermaid
flowchart LR
    RenderComplete["Video render completed"]
    SuccessToast["toast.success()<br/>Render succeeded"]
    UpdateStatus["updateRenderStatus(Completed)"]
    CheckAutoBatch{"autoBatch enabled?"}
    InfoToast["toast.info()<br/>Batch next"]
    ClearOutput["Clear text output"]
    Restart["handleRenderVideo()"]
    
    RenderComplete --> SuccessToast
    SuccessToast --> UpdateStatus
    UpdateStatus --> CheckAutoBatch
    CheckAutoBatch -->|Yes| InfoToast
    InfoToast --> ClearOutput
    ClearOutput --> Restart
    CheckAutoBatch -->|No| End["End"]
```

**Sources:** [src/views/Home/index.vue:162-169]()

### Cancel Feedback Flow

The cancel operation provides immediate feedback and cleans up the current render state:

```mermaid
stateDiagram-v2
    [*] --> CheckStatus: handleCancelRender()
    
    CheckStatus --> GenerateText: renderStatus = GenerateText
    CheckStatus --> SynthesizedSpeech: renderStatus = SynthesizedSpeech
    CheckStatus --> SegmentVideo: renderStatus = SegmentVideo
    CheckStatus --> Rendering: renderStatus = Rendering
    CheckStatus --> None: Other status
    
    GenerateText --> StopGenerate: TextGenerateInstance.handleStopGenerate()
    SynthesizedSpeech --> NoAction: No action needed
    SegmentVideo --> NoAction: No action needed
    Rendering --> IPCCancel: ipcRenderer.send('cancel-render-video')
    
    StopGenerate --> UpdateStatus
    NoAction --> UpdateStatus
    IPCCancel --> UpdateStatus
    
    UpdateStatus --> InfoToast: updateRenderStatus(None)
    InfoToast --> [*]: toast.info('canceled')
```

**Sources:** [src/views/Home/index.vue:197-219]()

---

## Translation Integration

### Error Message Localization

All user-facing error messages are translated using the `i18next-vue` integration. The translation keys follow a consistent hierarchical structure:

| Translation Key Pattern | Usage |
|------------------------|-------|
| `features.render.errors.*` | Render pipeline error messages |
| `features.tts.errors.*` | TTS-related error messages |
| `common.buttons.*` | Button labels for actions |
| `common.messages.success.*` | Success confirmation messages |

Example usage pattern:

```javascript
toast.error({
  component: {
    render: () =>
      h(ActionToastEmbed, {
        message: t('features.render.errors.failed'),
        detail: String(errorMessage),
        actionText: t('common.buttons.copyErrorDetail'),
        onActionTirgger: () => {
          // Handle action
        },
      }),
  },
})
```

**Sources:** [src/views/Home/index.vue:39, 86-88, 179-181]()

---

## Error Recovery and State Management

### Render Status Checks

The pipeline implements defensive status checks between each stage to support early termination when the user cancels the operation:

```mermaid
flowchart TD
    Stage1["Stage 1: Generate Text"]
    UpdateStatus1["updateRenderStatus(GenerateText)"]
    Complete1["Complete text generation"]
    Check1{"renderStatus still<br/>GenerateText?"}
    
    Stage2["Stage 2: Synthesized Speech"]
    UpdateStatus2["updateRenderStatus(SynthesizedSpeech)"]
    Complete2["Complete TTS synthesis"]
    Check2{"renderStatus still<br/>SynthesizedSpeech?"}
    
    Stage3["Stage 3: Segment Video"]
    UpdateStatus3["updateRenderStatus(SegmentVideo)"]
    Complete3["Get video segments"]
    Check3{"renderStatus still<br/>SegmentVideo?"}
    
    Stage4["Stage 4: Render"]
    UpdateStatus4["updateRenderStatus(Rendering)"]
    
    Stage1 --> UpdateStatus1
    UpdateStatus1 --> Complete1
    Complete1 --> Check1
    Check1 -->|Yes| Stage2
    Check1 -->|No| Exit["Early exit"]
    
    Stage2 --> UpdateStatus2
    UpdateStatus2 --> Complete2
    Complete2 --> Check2
    Check2 -->|Yes| Stage3
    Check2 -->|No| Exit
    
    Stage3 --> UpdateStatus3
    UpdateStatus3 --> Complete3
    Complete3 --> Check3
    Check3 -->|Yes| Stage4
    Check3 -->|No| Exit
    
    Stage4 --> UpdateStatus4
```

**Sources:** [src/views/Home/index.vue:106-116, 113-116, 130-133, 141-144]()

### Error State Handling

When errors occur, the application ensures proper state cleanup:

1. **Log Error**: Console error with descriptive prefix
2. **Check Status**: Verify `renderStatus !== RenderStatus.None` (already canceled)
3. **Display Error**: Show ActionToastEmbed with error details
4. **Update Status**: Set `renderStatus` to `RenderStatus.Failed`

This pattern prevents error toasts from appearing after the user has already canceled the operation.

**Sources:** [src/views/Home/index.vue:171-194]()

---

## Summary Table

### Component and Pattern Reference

| Component/Pattern | File Location | Primary Purpose |
|-------------------|---------------|-----------------|
| `ActionToastEmbed` | [src/components/ActionToastEmbed.vue]() | Rich error display with action button |
| Validation Pattern | [src/views/Home/index.vue:53-65]() | Pre-flight checks with warning toasts |
| Nested Error Handling | [src/views/Home/index.vue:68-195]() | Stage-by-stage error isolation |
| Error Message Extraction | [src/views/Home/index.vue:80, 173]() | Consistent error object parsing |
| VNode Custom Toast | [src/views/Home/index.vue:81-99]() | Component composition in toasts |
| Status Check Pattern | [src/views/Home/index.vue:113-144]() | Early exit on cancellation |
| Cancel Handler | [src/views/Home/index.vue:197-219]() | Clean termination by stage |

**Sources:** [src/views/Home/index.vue:1-225](), [src/components/ActionToastEmbed.vue:1-36]()

---

# Page: Build and Distribution System

# Build and Distribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [electron-builder.json5](electron-builder.json5)
- [package.json](package.json)
- [scripts/lipo-ffmpeg.js](scripts/lipo-ffmpeg.js)

</details>



This document explains the complete build pipeline, dependency management, CI/CD automation, and platform-specific packaging for the AI Short Video Factory application. The system orchestrates TypeScript compilation, Vite bundling, Electron packaging, and cross-platform distribution through GitHub Actions.

The build system consists of four interconnected subsystems: Build Configuration (section 6.1) defines compilation and packaging settings, Package Management (section 6.2) handles dependencies and scripts, CI/CD Pipeline (section 6.3) automates multi-platform releases, and FFmpeg Binary Management (section 6.4) ensures proper native binary distribution across architectures.

## Build Configuration

The build configuration is centralized in `electron-builder.json5`, which defines platform-specific packaging options, output directories, and asset inclusion patterns. The configuration uses Electron Builder's JSON5 format with schema validation.

### Electron Builder Configuration Structure

```mermaid
graph TB
    BuildConfig["electron-builder.json5"]
    
    subgraph "Core Settings"
        ProductName["productName: '短视频工厂'"]
        AppId["appId: com.yils.short-video-factory"]
        Asar["asar: true"]
        OutputDir["directories.output:<br/>release/${version}"]
    end
    
    subgraph "Files & Assets"
        Files["files:<br/>dist, dist-electron,<br/>dist-native, locales"]
        NpmRebuild["npmRebuild: false"]
        BeforePack["beforePack:<br/>scripts/before-pack.js"]
    end
    
    subgraph "Platform Targets"
        Mac["mac.target:<br/>dmg [universal]"]
        Win["win.target:<br/>nsis"]
        Linux["linux.target:<br/>AppImage"]
    end
    
    subgraph "Artifact Naming"
        MacArtifact["${name}-${version}-<br/>mac-${arch}-installer.${ext}"]
        WinArtifact["${name}-${version}-<br/>win-${arch}-setup.${ext}"]
        LinuxArtifact["${name}-${version}-<br/>linux-${arch}.${ext}"]
    end
    
    BuildConfig --> ProductName
    BuildConfig --> AppId
    BuildConfig --> Asar
    BuildConfig --> OutputDir
    BuildConfig --> Files
    BuildConfig --> NpmRebuild
    BuildConfig --> BeforePack
    BuildConfig --> Mac
    BuildConfig --> Win
    BuildConfig --> Linux
    Mac --> MacArtifact
    Win --> WinArtifact
    Linux --> LinuxArtifact
```

**Sources:** [electron-builder.json5:1-45]()

### Platform-Specific Build Targets

The configuration defines distinct packaging strategies for each operating system:

| Platform | Target Type | Architecture | Artifact Pattern |
|----------|-------------|--------------|------------------|
| macOS | `dmg` | `universal` | `${name}-${version}-mac-${arch}-installer.dmg` |
| Windows | `nsis` | Default | `${name}-${version}-win-${arch}-setup.exe` |
| Linux | `AppImage` | Default | `${name}-${version}-linux-${arch}.AppImage` |

The macOS build explicitly specifies `universal` architecture to create a single binary supporting both Intel (x64) and Apple Silicon (arm64). The Windows build uses NSIS installer with language code `0x0804` (Simplified Chinese) and allows installation directory customization [electron-builder.json5:32-37](). Linux builds produce AppImage packages for maximum distribution compatibility [electron-builder.json5:39-43]().

**Key Configuration Properties:**

- `asar: true` - Packages application into a single archive for performance and obfuscation [electron-builder.json5:6]()
- `npmRebuild: false` - Uses prebuilt native binaries instead of rebuilding during packaging [electron-builder.json5:11]()
- `beforePack: './scripts/before-pack.js'` - Executes custom script before packaging begins [electron-builder.json5:12]()
- `publish: null` - Disables automatic publishing to prevent duplicate releases [electron-builder.json5:44]()

**Sources:** [electron-builder.json5:1-45]()

### Output Directory Structure

The build system outputs to a version-specific directory structure: `release/${version}/`. This pattern isolates each release version and is referenced in both the Electron Builder configuration [electron-builder.json5:8]() and the GitHub Actions workflow [.github/workflows/build.yml:79-84](). The structure contains platform-specific installers (.dmg, .exe, .deb, .rpm, .AppImage) along with metadata files.

**Sources:** [electron-builder.json5:7-9](), [.github/workflows/build.yml:79-84]()

## Package Management

Package management is handled through `pnpm` with strict version enforcement and specialized handling for native dependencies. The `package.json` file serves as the central configuration hub, defining scripts, dependencies, and build constraints.

### Package Scripts and Build Pipeline

```mermaid
flowchart LR
    subgraph "Development"
        Dev["npm run dev<br/>(cross-env + vite)"]
        Preview["npm run preview<br/>(vite preview)"]
    end
    
    subgraph "Build Pipeline"
        Build["npm run build"]
        VueTsc["vue-tsc<br/>(TypeScript compilation)"]
        ViteBuild["vite build<br/>(Bundle frontend + electron)"]
        ElectronBuilder["electron-builder<br/>(Package for platforms)"]
    end
    
    subgraph "Maintenance"
        Format["npm run format<br/>(prettier --write .)"]
        Preinstall["preinstall<br/>(npx only-allow pnpm)"]
        Postinstall["postinstall<br/>(scripts/post-install.js)"]
        LipoFFmpeg["lipo-ffmpeg<br/>(scripts/lipo-ffmpeg.js)"]
    end
    
    Build --> VueTsc
    VueTsc --> ViteBuild
    ViteBuild --> ElectronBuilder
    
    Dev -.->|Development mode| ViteBuild
```

**Sources:** [package.json:13-21]()

### Script Execution Order and Hooks

The build pipeline chains multiple commands in sequence through the `build` script [package.json:15]():

1. `vue-tsc` - Compiles TypeScript without emitting files (type checking only)
2. `vite build` - Bundles Vue.js frontend and Electron main process code
3. `electron-builder` - Packages the application for target platforms

The `postinstall` hook executes `scripts/post-install.js` automatically after dependency installation [package.json:19](), which handles FFmpeg binary setup. The `lipo-ffmpeg` script creates universal macOS binaries by merging x64 and arm64 architectures [package.json:20]().

**Sources:** [package.json:13-21]()

### Dependency Categories

The project segregates dependencies into runtime and development categories:

**Runtime Dependencies** (bundled with application):

| Package | Version | Purpose |
|---------|---------|---------|
| `axios` | ^1.11.0 | HTTP client for LLM API calls |
| `better-sqlite3` | 9.6.0 | Native SQLite database bindings |
| `ffmpeg-static` | ^5.2.0 | Static FFmpeg binary distribution |
| `i18next` | ^25.4.0 | Internationalization framework |
| `i18next-fs-backend` | ^2.3.2 | File system backend for main process |
| `music-metadata` | ^11.7.3 | Audio file metadata extraction |
| `subtitle` | 4.2.2-alpha.0 | Caption/subtitle file parsing |
| `ws` | ^8.18.3 | WebSocket library for TTS streaming |

**Development Dependencies** (build-time only):

- `electron` ^22.3.27 - Desktop application framework
- `electron-builder` ^24.13.3 - Cross-platform packaging
- `vite` ^7.0.3 - Development server and bundler
- `vue` ^3.5.17 - Frontend framework
- `vuetify` ^3.11.5 - Material Design component library
- `typescript` 5.6.2 - Type system and compiler
- `pinia` ^3.0.3 - State management

**Sources:** [package.json:22-64]()

### Native Module Configuration

The `pnpm` configuration block specifies custom handling for native modules:

```json
{
  "pnpm": {
    "ignoredBuiltDependencies": [
      "better-sqlite3",
      "ffmpeg-static"
    ],
    "onlyBuiltDependencies": [
      "@parcel/watcher",
      "bufferutil",
      "electron",
      "esbuild",
      "utf-8-validate",
      "vue-demi"
    ]
  }
}
```

The `ignoredBuiltDependencies` array prevents pnpm from rebuilding `better-sqlite3` and `ffmpeg-static`, relying on prebuilt binaries instead [package.json:66-69](). The `onlyBuiltDependencies` whitelist ensures critical native modules are properly built for the target platform [package.json:70-77]().

**Sources:** [package.json:65-78]()

### Version Constraints and Package Manager

The project enforces strict version requirements to ensure build reproducibility:

- **Node.js**: `>=22.17.0` - Required for native module compatibility and ES module support
- **pnpm**: `>=10.12.4` - Specific package manager version for lock file stability
- **Package Manager**: `pnpm@10.12.4` - Enforced through package manager field

The `preinstall` script uses `npx only-allow pnpm` to prevent installation with npm or yarn [package.json:18](), ensuring consistent dependency resolution across development environments.

**Sources:** [package.json:18](), [package.json:79-83]()

## CI/CD Pipeline

The GitHub Actions workflow automates cross-platform building and releasing. The workflow file `.github/workflows/build.yml` defines a matrix strategy that builds for macOS, Windows, and Linux in parallel, then publishes artifacts as a unified GitHub Release.

### Build Workflow Trigger and Matrix Strategy

The workflow activates on Git tag pushes matching pattern `v*` [.github/workflows/build.yml:4-6](). The matrix strategy defines three OS targets:

```yaml
strategy:
  matrix:
    os: [macos-latest, windows-latest, ubuntu-latest]
```

Each matrix job executes independently on GitHub-hosted runners, producing platform-specific artifacts [.github/workflows/build.yml:12-14]().

**Sources:** [.github/workflows/build.yml:1-14]()

### Platform-Specific Build Steps

```mermaid
graph TB
    subgraph "Workflow: build.yml"
        Trigger["on.push.tags: 'v*'"]
        Matrix["strategy.matrix.os"]
    end
    
    subgraph "Common Steps"
        Checkout["actions/checkout@v4"]
        NodeSetup["actions/setup-node@v4<br/>node-version: 22.17.0"]
        PnpmInstall["npm install -g pnpm@10.12.4<br/>pnpm install"]
    end
    
    subgraph "macOS Build"
        MacEnv["env.ELECTRON_BUILDER_EXTRA_ARGS:<br/>--universal"]
        LipoFFmpeg["pnpm run lipo-ffmpeg"]
        MacBuild["pnpm run build"]
        MacDMG["Artifact:<br/>${name}-${version}-mac-universal-installer.dmg"]
    end
    
    subgraph "Windows Build"
        WinBuild["pnpm run build"]
        WinExe["Artifact:<br/>${name}-${version}-win-x64-setup.exe"]
    end
    
    subgraph "Linux Build"
        AptInstall["apt-get install:<br/>libgtk-3-dev, webkit2gtk-4.0,<br/>libappindicator3-dev, librsvg2-dev, patchelf"]
        LinuxBuild["pnpm run build"]
        LinuxAppImage["Artifact:<br/>${name}-${version}-linux-x64.AppImage"]
    end
    
    subgraph "Release Publication"
        GetVersion["Get version from tag:<br/>VERSION=${GITHUB_REF#refs/tags/v}"]
        ReadChangelog["Read release notes from CHANGELOG.md:<br/>awk pattern matching"]
        PublishRelease["softprops/action-gh-release@v2"]
    end
    
    Trigger --> Matrix
    Matrix --> Checkout
    Checkout --> NodeSetup
    NodeSetup --> PnpmInstall
    
    PnpmInstall --> MacEnv
    MacEnv --> LipoFFmpeg
    LipoFFmpeg --> MacBuild
    MacBuild --> MacDMG
    
    PnpmInstall --> WinBuild
    WinBuild --> WinExe
    
    PnpmInstall --> AptInstall
    AptInstall --> LinuxBuild
    LinuxBuild --> LinuxAppImage
    
    MacDMG --> GetVersion
    WinExe --> GetVersion
    LinuxAppImage --> GetVersion
    GetVersion --> ReadChangelog
    ReadChangelog --> PublishRelease
```

**Sources:** [.github/workflows/build.yml:1-89]()

### macOS Universal Binary Build

The macOS build requires special handling to create a universal binary supporting both Intel and Apple Silicon architectures:

1. Set environment variable: `ELECTRON_BUILDER_EXTRA_ARGS="--universal"` [.github/workflows/build.yml:34]()
2. Execute `pnpm run lipo-ffmpeg` to merge FFmpeg binaries [.github/workflows/build.yml:35]()
3. Run standard build command: `pnpm run build` [.github/workflows/build.yml:36]()
4. Disable code signing: `CSC_IDENTITY_AUTO_DISCOVERY: false` [.github/workflows/build.yml:39]()

The universal binary creation is critical because `ffmpeg-static` provides separate x64 and arm64 binaries. The `lipo-ffmpeg` script merges these into a single fat binary that works on both architectures.

**Sources:** [.github/workflows/build.yml:30-40]()

### Linux System Dependencies

The Linux build step installs required system libraries before compilation [.github/workflows/build.yml:52-55]():

```bash
sudo apt-get update
sudo apt-get install -y libgtk-3-dev webkit2gtk-4.0 \
  libappindicator3-dev librsvg2-dev patchelf
```

These dependencies are necessary for:
- `libgtk-3-dev` - GTK+ 3 UI toolkit
- `webkit2gtk-4.0` - WebKit rendering engine
- `libappindicator3-dev` - System tray integration
- `librsvg2-dev` - SVG icon rendering
- `patchelf` - ELF binary patching for AppImage

**Sources:** [.github/workflows/build.yml:50-57]()

### Version Extraction and Changelog Parsing

The workflow extracts version information and release notes through shell scripting:

**Version Extraction** [.github/workflows/build.yml:60-63]():
```bash
echo "VERSION=${GITHUB_REF#refs/tags/v}" >> $GITHUB_ENV
```
This removes the `refs/tags/v` prefix from the Git reference, leaving only the semantic version (e.g., `1.1.10`).

**Changelog Parsing** [.github/workflows/build.yml:66-73]():
```bash
NOTES=$(awk "/## \[v${{ env.VERSION }}\]/{p=1;print;next} /## \[v/{p=0}p" CHANGELOG.md)
```
The awk command extracts content between version headers in `CHANGELOG.md`, starting from `## [v$VERSION]` and ending at the next version header.

**Sources:** [.github/workflows/build.yml:59-73]()

### Artifact Publication

The final step uses `softprops/action-gh-release@v2` to create a GitHub Release [.github/workflows/build.yml:76-89]():

**Artifact Patterns**:
- `release/${{ env.VERSION }}/*.dmg` - macOS installer
- `release/${{ env.VERSION }}/*.exe` - Windows setup
- `release/${{ env.VERSION }}/*.deb` - Debian package
- `release/${{ env.VERSION }}/*.rpm` - RPM package
- `release/${{ env.VERSION }}/*.AppImage` - Linux AppImage

The action publishes all matching artifacts from the version-specific output directory [.github/workflows/build.yml:79-84](), attaches the parsed changelog as release notes [.github/workflows/build.yml:85](), and sets `draft: false` and `prerelease: false` to immediately publish the release [.github/workflows/build.yml:86-87]().

**Sources:** [.github/workflows/build.yml:76-89]()

## Build System Technology Stack

### Core Build Dependencies

The build system leverages several key technologies for different aspects of the development and packaging process:

| Technology | Purpose | Configuration |
|------------|---------|---------------|
| `electron-builder` | Cross-platform packaging | Configured via `package.json` |
| `vite` | Frontend bundling and dev server | Module-based bundling |
| `vue-tsc` | TypeScript compilation | Vue.js TypeScript support |
| `cross-env` | Environment variable management | Cross-platform compatibility |
| `pnpm` | Package manager | Workspace and dependency management |

**Sources:** [package.json:29-58]()

### Native Module Handling

The application includes native dependencies that require special handling during build:

- `better-sqlite3`: Native SQLite bindings, version pinned to `9.6.0`
- `ffmpeg-static`: Static FFmpeg binary distribution
- Platform-specific rebuild requirements during CI/CD

**Sources:** [package.json:21-27]()

## Environment and Version Constraints

The project enforces specific runtime and tooling versions to ensure build consistency:

### Engine Requirements

```json
{
  "engines": {
    "node": ">=22.17.0",
    "pnpm": ">=10.12.4"
  },
  "packageManager": "pnpm@10.12.4"
}
```

These constraints ensure:
- Node.js compatibility with native modules
- pnpm version consistency across development environments
- Reproducible builds in CI/CD environments

**Sources:** [package.json:60-64]()

### Development Environment Setup

The build system includes safeguards and automation:
- `preinstall` script enforces pnpm usage with `npx only-allow pnpm`
- `postinstall` script executes custom setup via `scripts/post-install.js`
- Cross-platform environment variable handling with `cross-env`

**Sources:** [package.json:18-19]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron-builder.json5](electron-builder.json5)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)
- [tsconfig.node.json](tsconfig.node.json)

</details>



## Purpose and Scope

This document covers the build configuration system for the short-video-factory Electron application, including TypeScript compiler options, Electron Builder packaging settings, and platform-specific build targets. For information about package management and dependency installation, see [Package Management](#6.2). For CI/CD automation and release workflows, see [CI/CD Pipeline](#6.3). For FFmpeg binary handling during builds, see [FFmpeg Binary Management](#6.4).

---

## Configuration File Overview

The build system consists of four primary configuration files that control compilation, type checking, and application packaging:

```mermaid
graph TB
    packageJson["package.json<br/>Build Scripts & Dependencies"]
    tsconfig["tsconfig.json<br/>Main TypeScript Config"]
    tsconfigNode["tsconfig.node.json<br/>Build Tool Config"]
    electronBuilder["electron-builder.json5<br/>Packaging Config"]
    
    packageJson -->|"references in build script"| tsconfig
    packageJson -->|"references in build script"| electronBuilder
    tsconfig -->|"references"| tsconfigNode
    
    subgraph "Compilation Phase"
        tsconfig -->|"compiles"| srcFiles["src/**/*.ts<br/>src/**/*.vue<br/>electron/**/*.ts"]
        tsconfigNode -->|"compiles"| viteConfig["vite.config.ts"]
    end
    
    subgraph "Packaging Phase"
        electronBuilder -->|"packages"| distFiles["dist/<br/>dist-electron/<br/>dist-native/<br/>locales/"]
        electronBuilder -->|"calls"| beforePack["scripts/before-pack.js"]
        electronBuilder -->|"generates"| artifacts["Platform-specific<br/>installers"]
    end
    
    packageJson -->|"npm run build"| Compilation
    Compilation -->|"outputs"| distFiles
    distFiles -->|"input to"| Packaging
```

**Sources:** [package.json:1-84](), [tsconfig.json:1-31](), [tsconfig.node.json:1-15](), [electron-builder.json5:1-45]()

---

## TypeScript Configuration

### Main Configuration (tsconfig.json)

The primary TypeScript configuration targets modern JavaScript (ES2020) with strict type checking enabled. Key compiler options:

| Option | Value | Purpose |
|--------|-------|---------|
| `target` | `ES2020` | Output JavaScript version |
| `module` | `ESNext` | Module system (ESM) |
| `lib` | `["ES2020", "DOM", "DOM.Iterable"]` | Available built-in type definitions |
| `moduleResolution` | `bundler` | Vite/bundler-aware resolution |
| `jsx` | `preserve` | Preserve JSX for Vue processing |
| `noEmit` | `true` | No direct JS output (Vite handles it) |
| `strict` | `true` | Enable all strict type checking |

**Path Mappings:**
- `@/*` → `./src/*` - Application source code
- `~/*` → `./*` - Project root

The configuration includes source files from both renderer process (`src/**/*.ts`, `src/**/*.vue`) and main process (`electron/**/*.ts`) directories [tsconfig.json:25]().

**Sources:** [tsconfig.json:1-31]()

### Build Tool Configuration (tsconfig.node.json)

A separate TypeScript configuration exists specifically for build tools like Vite, marked with `"composite": true` to support TypeScript project references. This configuration:

- Uses the same module resolution strategy (`bundler`) [tsconfig.node.json:6]()
- Includes only the Vite configuration file [tsconfig.node.json:14]()
- Allows synthetic default imports for CommonJS compatibility [tsconfig.node.json:7]()

The main `tsconfig.json` references this configuration via the `references` array [tsconfig.json:26-29](), enabling incremental compilation.

**Sources:** [tsconfig.node.json:1-15](), [tsconfig.json:26-29]()

---

## Electron Builder Configuration

The `electron-builder.json5` file defines packaging rules, output formats, and platform-specific build targets.

### Global Settings

```mermaid
graph LR
    subgraph "electron-builder.json5"
        productName["productName:<br/>'短视频工厂'"]
        appId["appId:<br/>'com.yils.short-video-factory'"]
        asar["asar: true"]
        directories["directories.output:<br/>'release/$${version}'"]
        files["files: [<br/>'dist',<br/>'dist-electron',<br/>'dist-native',<br/>'locales']"]
        npmRebuild["npmRebuild: false"]
        beforePack["beforePack:<br/>'./scripts/before-pack.js'"]
    end
    
    asar -->|"packages into"| asarArchive["app.asar<br/>Single-file archive"]
    files -->|"includes"| finalPackage["Final installer"]
    beforePack -->|"executes before"| finalPackage
    npmRebuild -->|"prevents"| rebuild["Native module<br/>recompilation"]
```

Key configuration properties:

| Property | Value | Purpose |
|----------|-------|---------|
| `productName` | `'短视频工厂'` | Display name in installers |
| `appId` | `'com.yils.short-video-factory'` | Unique application identifier |
| `asar` | `true` | Package app into single archive |
| `directories.output` | `'release/${version}'` | Output directory with version number |
| `npmRebuild` | `false` | Use prebuilt binaries, skip recompilation |
| `beforePack` | `'./scripts/before-pack.js'` | Pre-packaging hook script |

The `npmRebuild: false` setting [electron-builder.json5:11]() is critical - it prevents Electron Builder from attempting to recompile native modules (like `ffmpeg-static` and `better-sqlite3`), instead using the prebuilt binaries included in the packages.

**Sources:** [electron-builder.json5:1-12]()

### File Inclusion

The `files` array [electron-builder.json5:10]() specifies directories to include in the packaged application:

- `dist` - Compiled Vue renderer process
- `dist-electron` - Compiled Electron main process
- `dist-native` - Native binaries (FFmpeg)
- `locales` - i18n translation files

**Sources:** [electron-builder.json5:10]()

---

## Platform-Specific Build Targets

### Build Target Matrix

```mermaid
graph TB
    subgraph "Platform Configurations"
        mac["mac:<br/>target: dmg<br/>arch: universal"]
        win["win:<br/>target: nsis"]
        linux["linux:<br/>target: AppImage"]
    end
    
    subgraph "macOS Universal Binary"
        mac -->|"produces"| dmg["short-video-factory-{version}-<br/>mac-universal-installer.dmg"]
        dmg -->|"contains"| x64["x64 executable"]
        dmg -->|"contains"| arm64["arm64 executable"]
    end
    
    subgraph "Windows Installer"
        win -->|"produces"| nsis["short-video-factory-{version}-<br/>win-{arch}-setup.exe"]
        nsis -->|"configured via"| nsisOptions["nsis:<br/>language: 0x0804 (Chinese)<br/>oneClick: false<br/>perMachine: false<br/>allowToChangeInstallationDirectory: true"]
    end
    
    subgraph "Linux Package"
        linux -->|"produces"| appImage["short-video-factory-{version}-<br/>linux-{arch}.AppImage"]
    end
```

### macOS Configuration

The macOS build creates a universal binary DMG installer supporting both Intel and Apple Silicon architectures:

```json5
mac: {
  target: [{ target: 'dmg', arch: ['universal'] }],
  artifactName: '${name}-${version}-mac-${arch}-installer.${ext}',
  icon: './public/icon.png',
}
```

The `universal` architecture [electron-builder.json5:17]() requires special handling via the `lipo-ffmpeg` script (see [FFmpeg Binary Management](#6.4)) to combine separate x64 and arm64 FFmpeg binaries.

**Sources:** [electron-builder.json5:13-22]()

### Windows Configuration

The Windows build uses the NSIS installer system with Chinese language support:

```json5
win: {
  target: [{ target: 'nsis' }],
  artifactName: '${name}-${version}-win-${arch}-setup.${ext}',
  icon: './public/icon.png',
},
nsis: {
  language: '0x0804',  // Chinese (Simplified)
  oneClick: false,
  perMachine: false,
  allowToChangeInstallationDirectory: true,
  deleteAppDataOnUninstall: false,
}
```

Notable NSIS options:
- `oneClick: false` - Displays installation wizard instead of one-click install [electron-builder.json5:34]()
- `perMachine: false` - Installs per-user, not system-wide [electron-builder.json5:35]()
- `allowToChangeInstallationDirectory: true` - User can choose install location [electron-builder.json5:36]()
- `deleteAppDataOnUninstall: false` - Preserves user data on uninstall [electron-builder.json5:37]()

**Sources:** [electron-builder.json5:23-38]()

### Linux Configuration

The Linux build produces an AppImage portable executable:

```json5
linux: {
  target: ['AppImage'],
  artifactName: '${name}-${version}-linux-${arch}.${ext}',
  icon: './public/icon.png',
}
```

AppImage format allows running the application without installation, making it distribution-agnostic.

**Sources:** [electron-builder.json5:39-43]()

---

## Build Script Workflow

The `package.json` defines the complete build pipeline through npm scripts:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant npm as npm/pnpm
    participant vueTsc as vue-tsc
    participant vite as Vite
    participant electronBuilder as electron-builder
    participant postInstall as scripts/post-install.js
    participant beforePack as scripts/before-pack.js
    
    Dev->>npm: pnpm install
    npm->>postInstall: Run postinstall hook
    postInstall->>postInstall: Download FFmpeg binaries
    
    Dev->>npm: npm run build
    npm->>vueTsc: Type checking
    vueTsc->>vueTsc: Check src/** and electron/**
    vueTsc-->>npm: Type check complete
    
    npm->>vite: vite build
    vite->>vite: Compile Vue app → dist/
    vite->>vite: Compile Electron main → dist-electron/
    vite-->>npm: Build complete
    
    npm->>electronBuilder: electron-builder
    electronBuilder->>beforePack: Execute beforePack hook
    beforePack->>beforePack: Copy FFmpeg binaries to dist-native/
    beforePack-->>electronBuilder: Preparation complete
    
    electronBuilder->>electronBuilder: Package for mac/win/linux
    electronBuilder->>electronBuilder: Generate installers
    electronBuilder-->>npm: Build artifacts in release/${version}/
    
    npm-->>Dev: Build complete
```

### Key Build Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `cross-env VITE_CJS_IGNORE_WARNING=true vite` | Development server with hot reload |
| `build` | `vue-tsc && ... vite build && electron-builder` | Full production build pipeline |
| `preview` | `vite preview` | Preview production build locally |
| `postinstall` | `node scripts/post-install.js` | Download FFmpeg binaries after install |
| `lipo-ffmpeg` | `node scripts/lipo-ffmpeg.js` | Create universal FFmpeg binary for macOS |

The build script [package.json:15]() executes three sequential operations:
1. **Type Checking** - `vue-tsc` validates TypeScript types across the entire codebase
2. **Compilation** - `vite build` compiles Vue app and Electron main process
3. **Packaging** - `electron-builder` creates platform-specific installers

The `VITE_CJS_IGNORE_WARNING=true` environment variable [package.json:14-15]() suppresses CommonJS module warnings during development.

**Sources:** [package.json:13-21]()

---

## Compilation Targets and Output Structure

### Vite Build Output

Vite produces multiple output directories through the `vite-plugin-electron` configuration:

```
├── dist/               # Renderer process (Vue app)
│   ├── index.html
│   ├── assets/
│   └── ...
├── dist-electron/      # Main process
│   ├── main.js
│   └── preload.js
└── dist-native/        # Native binaries (created by beforePack)
    └── ffmpeg-...
```

### Electron Builder Output

After packaging, the final installers are placed in versioned directories:

```
release/
└── 1.1.10/           # ${version} from package.json
    ├── short-video-factory-1.1.10-mac-universal-installer.dmg
    ├── short-video-factory-1.1.10-win-x64-setup.exe
    └── short-video-factory-1.1.10-linux-x64.AppImage
```

The output directory pattern `release/${version}` [electron-builder.json5:8]() ensures each version's artifacts are isolated.

**Sources:** [electron-builder.json5:7-10](), [package.json:4]()

---

## Build Hooks and Pre-processing

### beforePack Hook

The `beforePack` configuration [electron-builder.json5:12]() references `scripts/before-pack.js`, which executes immediately before Electron Builder packages the application. This script typically:

1. Copies FFmpeg binaries from `node_modules/ffmpeg-static` to `dist-native/`
2. Ensures proper binary permissions
3. Performs any last-minute file transformations

This hook is essential for including native binaries that must be available at runtime but aren't automatically included in the ASAR archive.

**Sources:** [electron-builder.json5:12]()

### Publish Configuration

The configuration explicitly disables automatic publishing:

```json5
publish: null  // disable auto publish 防止重复发版
```

This prevents Electron Builder from attempting automatic uploads to GitHub Releases or other distribution channels [electron-builder.json5:44](). The CI/CD pipeline (see [CI/CD Pipeline](#6.3)) handles publishing explicitly.

**Sources:** [electron-builder.json5:44]()

---

## Native Module Handling

### Build Configuration for Native Dependencies

The `pnpm` configuration in `package.json` specifies special handling for native modules:

```json
"pnpm": {
  "ignoredBuiltDependencies": [
    "better-sqlite3",
    "ffmpeg-static"
  ],
  "onlyBuiltDependencies": [
    "@parcel/watcher",
    "bufferutil",
    "electron",
    "esbuild",
    "utf-8-validate",
    "vue-demi"
  ]
}
```

- **`ignoredBuiltDependencies`** [package.json:66-69]() - Prevents pnpm from attempting to rebuild these modules, using prebuilt binaries instead
- **`onlyBuiltDependencies`** [package.json:70-77]() - Only these modules will be rebuilt during installation

This configuration works in conjunction with `npmRebuild: false` in Electron Builder [electron-builder.json5:11]() to ensure consistent native module handling across development and production builds.

**Sources:** [package.json:65-78](), [electron-builder.json5:11]()

---

## Engine Requirements

The build system enforces specific Node.js and pnpm versions:

```json
"engines": {
  "node": ">=22.17.0",
  "pnpm": ">=10.12.4"
},
"packageManager": "pnpm@10.12.4"
```

These constraints [package.json:80-83]() ensure:
- Consistent build behavior across environments
- Compatibility with native modules (especially `better-sqlite3` which requires Node.js 22+)
- Predictable dependency resolution via pnpm lockfile

The `preinstall` script [package.json:18]() enforces pnpm usage:

```json
"preinstall": "npx only-allow pnpm"
```

This prevents accidental usage of npm or yarn, which would create incompatible lockfiles.

**Sources:** [package.json:18](), [package.json:79-83]()

---

# Page: Package Management

# Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmrc](.npmrc)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/post-install.js](scripts/post-install.js)

</details>



This document covers the package management system used by the short-video-factory application, including the pnpm workspace configuration, dependency architecture, package scripts, and registry mirror setup. The application uses pnpm as its package manager to ensure deterministic dependency resolution and efficient disk space usage.

For information about TypeScript and Electron Builder configuration, see [Build Configuration](#6.1). For FFmpeg binary management details beyond the post-install script, see [FFmpeg Binary Management](#6.4). For CI/CD dependency installation, see [CI/CD Pipeline](#6.3).

---

## Package Manager: pnpm

The project enforces the use of pnpm through a `preinstall` script that prevents installation with npm or yarn.

### pnpm Enforcement

**Preinstall Hook**

```javascript
"preinstall": "npx only-allow pnpm"
```

[package.json:18]()

This script runs before any package installation and ensures only pnpm is used. The `only-allow` utility will throw an error if npm or yarn is detected.

### Version Requirements

| Tool | Minimum Version | Specified In |
|------|----------------|--------------|
| Node.js | `>=22.17.0` | [package.json:81]() |
| pnpm | `>=10.12.4` | [package.json:82]() |

The `packageManager` field pins the exact pnpm version:

```json
"packageManager": "pnpm@10.12.4"
```

[package.json:79]()

**Sources:** [package.json:18-19](), [package.json:79-82]()

---

## pnpm Configuration

### Workspace Settings

The project uses pnpm workspace features configured in [pnpm-workspace.yaml]() (referenced but not shown in provided files) and special settings in [package.json:65-78]().

### Build Dependencies Control

```json
{
  "pnpm": {
    "ignoredBuiltDependencies": [
      "better-sqlite3",
      "ffmpeg-static"
    ],
    "onlyBuiltDependencies": [
      "@parcel/watcher",
      "bufferutil",
      "electron",
      "esbuild",
      "utf-8-validate",
      "vue-demi"
    ]
  }
}
```

[package.json:65-78]()

| Configuration | Purpose |
|--------------|---------|
| `ignoredBuiltDependencies` | Prevents pnpm from building native binaries for these packages (handled by custom post-install script) |
| `onlyBuiltDependencies` | Limits native compilation to only these critical packages |

This configuration optimizes installation time by:
- Skipping unnecessary native rebuilds
- Handling FFmpeg and SQLite through custom scripts
- Only building essential native modules

**Sources:** [package.json:65-78]()

---

## Registry and Binary Mirrors

### NPM Registry Configuration

The [.npmrc]() file configures Chinese mirror URLs for faster downloads in China and provides fallback for global users.

```mermaid
graph LR
    subgraph "Registry Configuration"
        npmrc[".npmrc"]
        mainRegistry["registry.npmmirror.com<br/>(Main NPM Registry)"]
        
        subgraph "Binary Mirrors"
            electronMirror["electron_mirror<br/>npmmirror.com/mirrors/electron"]
            ffmpegMirror["ffmpeg_binaries_url<br/>cdn.npmmirror.com/.../ffmpeg-static"]
            sqliteMirror["better_sqlite3_binary_host<br/>registry.npmmirror.com/.../better-sqlite3"]
            sassMirror["sass_binary_site<br/>npmmirror.com/mirrors/node-sass"]
        end
    end
    
    npmrc --> mainRegistry
    npmrc --> electronMirror
    npmrc --> ffmpegMirror
    npmrc --> sqliteMirror
    npmrc --> sassMirror
```

**Mirror Configuration Table**

| Package/Tool | Mirror URL | Configuration Key |
|--------------|-----------|-------------------|
| NPM Packages | `https://registry.npmmirror.com/` | `registry` |
| Electron | `https://npmmirror.com/mirrors/electron/` | `electron_mirror` |
| FFmpeg Static | `https://cdn.npmmirror.com/binaries/ffmpeg-static` | `ffmpeg_binaries_url` |
| better-sqlite3 | `https://registry.npmmirror.com/-/binary/better-sqlite3` | `better_sqlite3_binary_host` |
| node-sass | `https://npmmirror.com/mirrors/node-sass/` | `sass_binary_site` |
| ChromeDriver | `https://npmmirror.com/mirrors/chromedriver` | `chromedriver_cdnurl` |

[.npmrc:1-22]()

### Special pnpm Flags

```ini
shamefully-hoist=true
engine-strict=true
update-notifier=false
```

[.npmrc:24-26]()

| Flag | Purpose |
|------|---------|
| `shamefully-hoist=true` | Flattens node_modules for electron-builder dependency analysis |
| `engine-strict=true` | Enforces Node.js and pnpm version requirements |
| `update-notifier=false` | Disables update notifications during development |

**Sources:** [.npmrc:1-27]()

---

## Dependency Architecture

### Production Dependencies

```mermaid
graph TB
    subgraph "Main Process Dependencies"
        betterSqlite3["better-sqlite3@9.6.0<br/>(Database)"]
        ffmpegStatic["ffmpeg-static@5.2.0<br/>(Video Processing)"]
        i18next["i18next@25.4.0<br/>(i18n Backend)"]
        i18nextFs["i18next-fs-backend@2.3.2<br/>(File Loading)"]
        ws["ws@8.18.3<br/>(WebSocket)"]
        musicMeta["music-metadata@11.7.3<br/>(Audio Analysis)"]
        subtitle["subtitle@4.2.2-alpha.0<br/>(Caption Parsing)"]
    end
    
    subgraph "Shared Dependencies"
        axios["axios@1.11.0<br/>(HTTP Client)"]
    end
    
    betterSqlite3 --> |"stores config"|SQLiteDB["SQLite Database"]
    ffmpegStatic --> |"provides binary"|FFmpegBinary["FFmpeg Executable"]
    i18next --> i18nextFs
    musicMeta --> |"analyzes"|BGMAudio["BGM Files"]
    subtitle --> |"generates"|SRTFiles["SRT Captions"]
```

**Production Dependency Table**

| Package | Version | Purpose in Application |
|---------|---------|----------------------|
| `axios` | ^1.11.0 | HTTP client for LLM API calls ([src/components/TextGenerate.vue]()) |
| `better-sqlite3` | 9.6.0 | SQLite database for configuration persistence ([electron/db/index.ts]()) |
| `ffmpeg-static` | ^5.2.0 | Provides platform-specific FFmpeg binary ([electron/ffmpeg/index.ts]()) |
| `i18next` | ^25.4.0 | i18n framework for main process menu localization ([electron/i18n/index.ts]()) |
| `i18next-fs-backend` | ^2.3.2 | Loads translation files from filesystem ([electron/i18n/index.ts]()) |
| `music-metadata` | ^11.7.3 | Analyzes audio file duration for BGM timing ([electron/ipc.ts]()) |
| `subtitle` | 4.2.2-alpha.0 | Parses and generates SRT subtitle files ([electron/tts/index.ts]()) |
| `ws` | ^8.18.3 | WebSocket client for Edge TTS service ([electron/tts/index.ts]()) |

[package.json:22-30]()

**Sources:** [package.json:22-30]()

### Development Dependencies

```mermaid
graph TB
    subgraph "Build Tools"
        electron["electron@22.3.27<br/>(Framework)"]
        electronBuilder["electron-builder@24.13.3<br/>(Packager)"]
        vite["vite@7.0.3<br/>(Dev Server)"]
        viteElectron["vite-plugin-electron@0.29.0<br/>(Integration)"]
        vueTsc["vue-tsc@3.0.1<br/>(Type Checker)"]
    end
    
    subgraph "Vue Ecosystem"
        vue["vue@3.5.17<br/>(Framework)"]
        vueRouter["vue-router@4.5.1<br/>(Routing)"]
        pinia["pinia@3.0.3<br/>(State)"]
        vuetify["vuetify@3.11.5<br/>(UI Components)"]
    end
    
    subgraph "AI SDK"
        aiSdk["ai@4.3.19<br/>(Vercel AI SDK)"]
        openaiProvider["@ai-sdk/openai@1.3.23<br/>(OpenAI Provider)"]
    end
    
    subgraph "i18n (Renderer)"
        i18nextVue["i18next-vue@5.3.0<br/>(Vue Plugin)"]
        i18nextHttp["i18next-http-backend@3.0.2<br/>(HTTP Loader)"]
    end
    
    subgraph "Utilities"
        vueuse["@vueuse/core@13.5.0<br/>(Composition Utils)"]
        mitt["mitt@3.0.1<br/>(Event Bus)"]
        unocss["unocss@66.3.3<br/>(Atomic CSS)"]
    end
```

**Key Development Dependencies**

| Category | Package | Version | Usage |
|----------|---------|---------|-------|
| **Framework** | electron | ^22.3.27 | Desktop application framework |
| **Build** | electron-builder | ^24.13.3 | Creates platform-specific installers |
| **Dev Server** | vite | ^7.0.3 | Development server with HMR |
| **Vue** | vue | ^3.5.17 | Frontend framework |
| **State** | pinia | ^3.0.3 | Application state management |
| **UI** | vuetify | ^3.11.5 | Material Design component library |
| **AI** | ai | ^4.3.19 | Vercel AI SDK for streaming LLM responses |
| **i18n** | i18next-vue | ^5.3.0 | Vue integration for i18next |
| **Utilities** | @vueuse/core | ^13.5.0 | Composition API utilities |

[package.json:32-63]()

**Sources:** [package.json:32-63]()

---

## Package Scripts

### Script Workflow

```mermaid
graph TD
    Install["pnpm install"]
    Preinstall["preinstall<br/>npx only-allow pnpm"]
    Postinstall["postinstall<br/>node scripts/post-install.js"]
    
    Dev["pnpm dev<br/>cross-env ... vite"]
    Build["pnpm build<br/>vue-tsc && vite build && electron-builder"]
    
    VueTsc["vue-tsc<br/>(Type Checking)"]
    ViteBuild["vite build<br/>(Compile)"]
    ElectronBuilder["electron-builder<br/>(Package)"]
    
    Install --> Preinstall
    Preinstall --> |"validates pnpm"|Postinstall
    Postinstall --> |"downloads FFmpeg"|Ready["Ready for Development"]
    
    Ready --> Dev
    Ready --> Build
    
    Build --> VueTsc
    VueTsc --> |"passes"|ViteBuild
    ViteBuild --> |"complete"|ElectronBuilder
```

### Script Definitions

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `cross-env VITE_CJS_IGNORE_WARNING=true vite` | Starts Vite development server with HMR |
| `build` | `vue-tsc && cross-env VITE_CJS_IGNORE_WARNING=true vite build && electron-builder` | Full production build pipeline |
| `preview` | `vite preview` | Preview production build locally |
| `format` | `prettier --write .` | Format all code with Prettier |
| `preinstall` | `npx only-allow pnpm` | Enforce pnpm usage |
| `postinstall` | `node scripts/post-install.js` | Setup FFmpeg binary permissions |
| `lipo-ffmpeg` | `node scripts/lipo-ffmpeg.js` | Create universal binary for macOS (see [FFmpeg Binary Management](#6.4)) |

[package.json:13-20]()

### Development Workflow Script

The `dev` script uses environment variables to suppress warnings:

```bash
cross-env VITE_CJS_IGNORE_WARNING=true vite
```

[package.json:14]()

- `cross-env` - Cross-platform environment variable setter
- `VITE_CJS_IGNORE_WARNING=true` - Suppresses CommonJS deprecation warnings from Electron modules

### Build Pipeline Script

```bash
vue-tsc && cross-env VITE_CJS_IGNORE_WARNING=true vite build && electron-builder
```

[package.json:15]()

The build executes three stages sequentially:
1. **Type Check** - `vue-tsc` validates TypeScript types across all Vue files
2. **Compile** - `vite build` compiles renderer and main process code
3. **Package** - `electron-builder` creates platform-specific distributables

**Sources:** [package.json:13-20]()

---

## Post-Install Lifecycle Hook

### FFmpeg Binary Setup

The `postinstall` script handles FFmpeg binary download and permission setup.

```mermaid
graph TD
    PostInstall["postinstall hook triggered"]
    DownloadFFmpeg["npm rebuild ffmpeg-static<br/>with FFMPEG_BINARIES_URL"]
    CheckPlatform{"Platform?"}
    SetPermissions["chmod +x ffmpeg<br/>fs.chmodSync(ffmpeg, 0o755)"]
    Complete["FFmpeg Ready"]
    
    PostInstall --> DownloadFFmpeg
    DownloadFFmpeg --> CheckPlatform
    CheckPlatform --> |"Windows"|Complete
    CheckPlatform --> |"macOS/Linux"|SetPermissions
    SetPermissions --> Complete
```

### Script Logic

```javascript
// Download FFmpeg using configured mirror
execSync(
  `cross-env FFMPEG_BINARIES_URL=${process.env['npm_config_ffmpeg_binaries_url']} npm rebuild ffmpeg-static`,
)

// Set executable permissions on Unix-like systems
const isWindows = process.platform === 'win32'
if (!isWindows) {
  fs.chmodSync(ffmpeg, 0o755)
  execSync(`chmod +x ${ffmpeg}`)
}
```

[scripts/post-install.js:7-17]()

### Environment Variable Flow

1. `.npmrc` defines `ffmpeg_binaries_url=https://cdn.npmmirror.com/binaries/ffmpeg-static`
2. npm converts this to `npm_config_ffmpeg_binaries_url` environment variable
3. `post-install.js` passes it to `ffmpeg-static` rebuild process
4. `ffmpeg-static` downloads from the mirror instead of GitHub

**Sources:** [scripts/post-install.js:1-18](), [.npmrc:22]()

---

## Lockfile Structure

### pnpm-lock.yaml Organization

The lockfile uses pnpm's lockfile version 9.0 format with several key sections:

```yaml
lockfileVersion: '9.0'

settings:
  autoInstallPeers: true
  excludeLinksFromLockfile: false
```

[pnpm-lock.yaml:1-5]()

### Importers Section

```yaml
importers:
  .:
    dependencies:
      axios:
        specifier: ^1.11.0
        version: 1.11.0
      better-sqlite3:
        specifier: 9.6.0
        version: 9.6.0
```

[pnpm-lock.yaml:7-15]()

The root workspace (`.`) lists all direct dependencies with:
- `specifier` - The version range from package.json
- `version` - The exact resolved version

### Packages Section

```mermaid
graph LR
    subgraph "Lockfile Structure"
        Importers["importers:<br/>Direct Dependencies"]
        Packages["packages:<br/>All Transitive Deps"]
        
        subgraph "Package Entry"
            Resolution["resolution:<br/>integrity hash"]
            Engines["engines:<br/>node version"]
            PeerDeps["peerDependencies"]
            OptionalPeer["peerDependenciesMeta:<br/>optional flags"]
        end
    end
    
    Importers --> |"references"|Packages
    Packages --> Resolution
    Packages --> Engines
    Packages --> PeerDeps
    Packages --> OptionalPeer
```

Example package entry structure:

```yaml
'@ai-sdk/openai@1.3.23':
  resolution:
    integrity: sha512-86U7rFp8yacUAOE...
  engines: { node: '>=18' }
  peerDependencies:
    zod: ^3.0.0
```

[pnpm-lock.yaml:136-143]()

### Automatic Peer Dependency Installation

The setting `autoInstallPeers: true` automatically installs peer dependencies:

```yaml
settings:
  autoInstallPeers: true
```

[pnpm-lock.yaml:3-4]()

This is critical for packages like:
- `vuetify` which requires `vue` 
- `pinia` which requires `vue` and `typescript`
- `@ai-sdk/openai` which requires `zod`

**Sources:** [pnpm-lock.yaml:1-128]()

---

## Dependency Version Resolution

### Semantic Versioning Ranges

| Range Type | Example | Meaning |
|------------|---------|---------|
| Caret | `^1.11.0` | >=1.11.0 <2.0.0 |
| Exact | `9.6.0` | Exactly 9.6.0 |
| Tilde | `~1.0.0` | >=1.0.0 <1.1.0 |

The project uses different strategies:

**Exact Versions** (no prefix):
```json
{
  "better-sqlite3": "9.6.0",
  "typescript": "5.6.2"
}
```

[package.json:24](), [package.json:53]()

These are pinned to exact versions for critical native dependencies and TypeScript.

**Caret Ranges** (^):
```json
{
  "axios": "^1.11.0",
  "ffmpeg-static": "^5.2.0",
  "i18next": "^25.4.0"
}
```

[package.json:23](), [package.json:25-26]()

These allow patch and minor version updates.

### Workspace Protocol

The lockfile resolves workspace dependencies but this project uses a single package (no workspace members besides root).

**Sources:** [package.json:22-63](), [pnpm-lock.yaml:7-128]()

---

## Key Package Justifications

### Why better-sqlite3 instead of sqlite3?

`better-sqlite3@9.6.0` provides:
- Synchronous API (simpler for Electron main process)
- Better performance for small databases
- Type-safe API with TypeScript support

Used in: [electron/db/index.ts]()

### Why i18next over vue-i18n?

The dual-process architecture requires:
- `i18next` + `i18next-fs-backend` for main process (menu localization)
- `i18next-vue` + `i18next-http-backend` for renderer process

Both use the same translation files at [locales/]().

### Why Vercel AI SDK?

`ai@4.3.19` with `@ai-sdk/openai@1.3.23` provides:
- Streaming support for LLM responses
- OpenAI-compatible provider abstraction
- Built-in React hooks (unused, but available)

Used in: [src/components/TextGenerate.vue]()

**Sources:** [package.json:22-63]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [electron-builder.json5](electron-builder.json5)
- [scripts/lipo-ffmpeg.js](scripts/lipo-ffmpeg.js)

</details>



## Purpose and Scope

This document describes the automated build and release pipeline implemented using GitHub Actions. The CI/CD system handles cross-platform compilation, version management, changelog extraction, and automated release publishing to GitHub. The pipeline produces platform-specific installers for macOS (universal DMG), Windows (NSIS EXE), and Linux (AppImage) from a single workflow trigger.

For build configuration details, see [Build Configuration](#6.1). For package management and dependency handling, see [Package Management](#6.2). For FFmpeg binary management specifics, see [FFmpeg Binary Management](#6.4).

---

## Workflow Architecture Overview

The CI/CD pipeline is defined in a single GitHub Actions workflow file that orchestrates parallel builds across three operating systems.

```mermaid
graph TB
    subgraph "Trigger Event"
        GitTag["Git Tag Push<br/>pattern: v*"]
    end
    
    subgraph "GitHub Actions Workflow"
        WorkflowFile[".github/workflows/build.yml"]
        MatrixStrategy["Matrix Strategy<br/>os: [macos-latest, windows-latest, ubuntu-latest]"]
    end
    
    subgraph "Parallel Build Jobs"
        MacOSRunner["macos-latest Runner"]
        WindowsRunner["windows-latest Runner"]
        LinuxRunner["ubuntu-latest Runner"]
    end
    
    subgraph "Build Steps"
        Checkout["Checkout Repository<br/>actions/checkout@v4"]
        NodeSetup["Setup Node.js 22.17.0<br/>actions/setup-node@v4"]
        PNPMInstall["Install pnpm 10.12.4<br/>Install Dependencies"]
        PlatformBuild["Platform-Specific Build"]
    end
    
    subgraph "Post-Build Processing"
        VersionExtract["Extract Version from Tag<br/>GITHUB_REF manipulation"]
        ChangelogParse["Parse CHANGELOG.md<br/>Extract release notes"]
    end
    
    subgraph "Release Publishing"
        GHRelease["Create GitHub Release<br/>softprops/action-gh-release@v2"]
        ArtifactUpload["Upload Build Artifacts<br/>DMG, EXE, AppImage"]
    end
    
    GitTag -->|triggers| WorkflowFile
    WorkflowFile --> MatrixStrategy
    MatrixStrategy --> MacOSRunner
    MatrixStrategy --> WindowsRunner
    MatrixStrategy --> LinuxRunner
    
    MacOSRunner --> Checkout
    WindowsRunner --> Checkout
    LinuxRunner --> Checkout
    
    Checkout --> NodeSetup
    NodeSetup --> PNPMInstall
    PNPMInstall --> PlatformBuild
    
    PlatformBuild --> VersionExtract
    VersionExtract --> ChangelogParse
    ChangelogParse --> GHRelease
    GHRelease --> ArtifactUpload
```

**Sources:** [.github/workflows/build.yml:1-90]()

---

## Trigger Configuration

The workflow activates exclusively on Git tag pushes matching the pattern `v*`, ensuring that only versioned releases trigger the build pipeline.

```yaml
on:
  push:
    tags:
      - 'v*'
```

This configuration means that pushing a tag like `v1.1.10` or `v1.0.0` will start the automated build process. Commits without tags do not trigger builds, preventing unnecessary resource consumption.

**Sources:** [.github/workflows/build.yml:3-6]()

---

## Build Matrix Strategy

The workflow employs a matrix strategy to execute parallel builds across three platforms simultaneously:

| Operating System | GitHub Runner | Output Format | Architecture |
|-----------------|---------------|---------------|--------------|
| macOS | `macos-latest` | Universal DMG | arm64 + x64 |
| Windows | `windows-latest` | NSIS Installer | x64 |
| Linux | `ubuntu-latest` | AppImage | x64 |

```mermaid
graph LR
    subgraph "Matrix Definition"
        MatrixOS["matrix.os<br/>[macos-latest, windows-latest, ubuntu-latest]"]
    end
    
    subgraph "Job Execution"
        Job1["Job Instance 1<br/>os: macos-latest"]
        Job2["Job Instance 2<br/>os: windows-latest"]
        Job3["Job Instance 3<br/>os: ubuntu-latest"]
    end
    
    subgraph "Conditional Steps"
        MacCondition["if: matrix.os == 'macos-latest'"]
        WinCondition["if: matrix.os == 'windows-latest'"]
        LinuxCondition["if: matrix.os == 'ubuntu-latest'"]
    end
    
    MatrixOS --> Job1
    MatrixOS --> Job2
    MatrixOS --> Job3
    
    Job1 --> MacCondition
    Job2 --> WinCondition
    Job3 --> LinuxCondition
    
    MacCondition --> MacBuild["Build MacOS Step<br/>lines 31-40"]
    WinCondition --> WinBuild["Build Windows Step<br/>lines 43-47"]
    LinuxCondition --> LinuxBuild["Build Linux Step<br/>lines 50-57"]
```

The matrix configuration at [.github/workflows/build.yml:12-14]() defines the three parallel jobs. Each job runs independently with platform-specific conditional steps.

**Sources:** [.github/workflows/build.yml:10-14]()

---

## Common Build Steps

All three platform builds share a common initialization sequence before diverging into platform-specific compilation.

### Repository Checkout

```yaml
- name: Check out Git repository
  uses: actions/checkout@v4
```

Uses the official GitHub checkout action (v4) to clone the repository at the tagged commit.

### Node.js Environment Setup

```yaml
- name: Install Node.js
  uses: actions/setup-node@v4
  with:
    node-version: '22.17.0'
```

Installs a specific Node.js version (22.17.0) to ensure consistent build environments across all runners.

### Dependency Installation

```yaml
- name: Install Dependencies
  run: |
    npm install -g pnpm@10.12.4
    pnpm install
```

Installs pnpm (version 10.12.4) globally and then uses it to install project dependencies. The exact pnpm version ensures reproducible dependency resolution.

**Sources:** [.github/workflows/build.yml:16-28]()

---

## Platform-Specific Build Steps

### macOS Build Process

The macOS build requires special handling to create a universal binary that runs on both Intel (x64) and Apple Silicon (arm64) architectures.

```mermaid
graph TB
    subgraph "macOS Build Steps"
        SetEnv["Set Environment Variable<br/>ELECTRON_BUILDER_EXTRA_ARGS=--universal"]
        LipoFFmpeg["Run lipo-ffmpeg Script<br/>pnpm run lipo-ffmpeg"]
        Build["Execute Build<br/>pnpm run build"]
    end
    
    subgraph "Environment Variables"
        GHToken["GH_TOKEN: secrets.GITHUB_TOKEN"]
        CSCIdentity["CSC_IDENTITY_AUTO_DISCOVERY: false"]
        Debug["DEBUG: electron-builder"]
    end
    
    subgraph "lipo-ffmpeg Process"
        RemoveBinary["Remove existing ffmpeg binary"]
        BuildX64["Build ffmpeg for x64<br/>npm_config_arch=x64"]
        BuildARM["Build ffmpeg for arm64<br/>npm_config_arch=arm64"]
        Merge["Merge with lipo command<br/>lipo -create ffmpeg-arm64 ffmpeg-x64"]
        Universal["Universal FFmpeg Binary"]
    end
    
    SetEnv --> LipoFFmpeg
    LipoFFmpeg --> RemoveBinary
    RemoveBinary --> BuildX64
    RemoveBinary --> BuildARM
    BuildX64 --> Merge
    BuildARM --> Merge
    Merge --> Universal
    Universal --> Build
    
    GHToken --> Build
    CSCIdentity --> Build
    Debug --> Build
```

The macOS-specific steps at [.github/workflows/build.yml:31-40]() include:

1. **ELECTRON_BUILDER_EXTRA_ARGS**: Passed to electron-builder to enable universal binary packaging
2. **lipo-ffmpeg script**: Creates a universal FFmpeg binary by merging x64 and arm64 versions using Apple's `lipo` tool (see [FFmpeg Binary Management](#6.4))
3. **CSC_IDENTITY_AUTO_DISCOVERY=false**: Disables automatic code signing certificate discovery
4. **DEBUG=electron-builder**: Enables verbose logging for troubleshooting

The `lipo-ffmpeg.js` script at [scripts/lipo-ffmpeg.js:1-49]() performs the following operations:

| Step | Command | Purpose |
|------|---------|---------|
| Remove existing binary | `rm -f ffmpeg` | Clean slate for rebuild |
| Build x64 | `npm_config_arch=x64 npm run install` | Download x64 FFmpeg |
| Build arm64 | `npm_config_arch=arm64 npm run install` | Download arm64 FFmpeg |
| Merge | `lipo -create ffmpeg-arm64 ffmpeg-x64 -output ffmpeg` | Create universal binary |
| Set permissions | `chmod 0755 ffmpeg` | Make executable |

**Sources:** [.github/workflows/build.yml:31-40](), [scripts/lipo-ffmpeg.js:1-49]()

### Windows Build Process

The Windows build is the simplest, requiring only the standard build command.

```yaml
- name: Build Windows
  if: matrix.os == 'windows-latest'
  run: pnpm run build
  env:
    GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

The build command invokes electron-builder with the Windows-specific configuration from `electron-builder.json5`, which generates an NSIS installer at [electron-builder.json5:23-38]().

**Sources:** [.github/workflows/build.yml:43-47]()

### Linux Build Process

The Linux build requires installing system dependencies before building.

```yaml
- name: Build Linux
  if: matrix.os == 'ubuntu-latest'
  run: |
    sudo apt-get update
    sudo apt-get install -y libgtk-3-dev webkit2gtk-4.0 libappindicator3-dev librsvg2-dev patchelf
    pnpm run build
  env:
    GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

Required system packages:

| Package | Purpose |
|---------|---------|
| `libgtk-3-dev` | GTK+ 3 development files for UI |
| `webkit2gtk-4.0` | WebKit engine for rendering |
| `libappindicator3-dev` | System tray integration |
| `librsvg2-dev` | SVG rendering support |
| `patchelf` | ELF binary modification for AppImage |

**Sources:** [.github/workflows/build.yml:50-57]()

---

## Version Extraction

After building, the workflow extracts the version number from the Git tag to determine output paths and release metadata.

```yaml
- name: Get version from tag
  id: get_version
  run: echo "VERSION=${GITHUB_REF#refs/tags/v}" >> $GITHUB_ENV
  shell: bash
```

This step performs shell parameter expansion on the `GITHUB_REF` environment variable:

- Input: `refs/tags/v1.1.10`
- Parameter expansion: `${GITHUB_REF#refs/tags/v}` removes prefix `refs/tags/v`
- Output: `1.1.10`
- Stored in: `VERSION` environment variable

The extracted version is used in:
1. Artifact file paths: `release/${VERSION}/*.dmg`
2. Release title generation
3. Changelog section lookup

**Sources:** [.github/workflows/build.yml:60-63]()

---

## Changelog Extraction

The workflow automatically extracts release notes from `CHANGELOG.md` for the current version.

```yaml
- name: Read release notes
  id: release_notes
  run: |
    NOTES=$(awk "/## \[v${{ env.VERSION }}\]/{p=1;print;next} /## \[v/{p=0}p" CHANGELOG.md)
    echo "NOTES<<EOF" >> $GITHUB_ENV
    echo "$NOTES" >> $GITHUB_ENV
    echo "EOF" >> $GITHUB_ENV
  shell: bash
```

### AWK Pattern Matching Logic

The `awk` command implements a state machine to extract the relevant section:

```mermaid
stateDiagram-v2
    [*] --> Searching
    Searching --> Capturing: Match ## [vX.X.X]
    Capturing --> Captured: Print line
    Captured --> Captured: Print line (p=1)
    Captured --> Searching: Match next ## [v
    Searching --> [*]
```

| AWK Pattern | Action | Description |
|-------------|--------|-------------|
| `/## \[v$VERSION\]/` | `p=1; print; next` | Start capturing when version header found |
| `/## \[v/` | `p=0` | Stop capturing at next version header |
| `p` | Print current line | Print if p=1 (capturing mode) |

### CHANGELOG.md Structure

The changelog follows a structured format:

```
## [vX.X.X] - YYYY-MM-DD

### Added
- Feature descriptions

### Fixed
- Bug fix descriptions

## [vY.Y.Y] - YYYY-MM-DD
...
```

For example, extracting version `1.1.10` from [CHANGELOG.md:6-28]() yields:

```
## [v1.1.10] - 2025-10-22

### Added
- Add MAC embedding FFmpeg support

### Fixed
- Resolve the error of not setting BGM folder
...
```

This extracted text is stored in the `NOTES` environment variable using the heredoc syntax (`<<EOF`), preserving multi-line content.

**Sources:** [.github/workflows/build.yml:66-73](), [CHANGELOG.md:1-75]()

---

## Release Artifact Publishing

The final step creates a GitHub Release and uploads all platform-specific build artifacts.

```yaml
- name: Publish Release
  uses: softprops/action-gh-release@v2
  with:
    files: |
      release/${{ env.VERSION }}/*.dmg
      release/${{ env.VERSION }}/*.exe
      release/${{ env.VERSION }}/*.deb
      release/${{ env.VERSION }}/*.rpm
      release/${{ env.VERSION }}/*.AppImage
    body: ${{ env.NOTES }}
    draft: false
    prerelease: false
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

### Artifact File Patterns

The workflow uploads files matching these patterns from the version-specific output directory:

| Platform | File Pattern | Example Filename |
|----------|-------------|------------------|
| macOS | `*.dmg` | `短视频工厂-1.1.10-mac-universal-installer.dmg` |
| Windows | `*.exe` | `短视频工厂-1.1.10-win-x64-setup.exe` |
| Linux (Debian) | `*.deb` | `短视频工厂-1.1.10-linux-x64.deb` |
| Linux (RPM) | `*.rpm` | `短视频工厂-1.1.10-linux-x64.rpm` |
| Linux (AppImage) | `*.AppImage` | `短视频工厂-1.1.10-linux-x64.AppImage` |

The output directory structure is defined by electron-builder at [electron-builder.json5:7-9]():

```json5
directories: {
  output: 'release/${version}',
}
```

### Release Configuration

| Parameter | Value | Effect |
|-----------|-------|--------|
| `body` | `${{ env.NOTES }}` | Uses extracted changelog content |
| `draft` | `false` | Publishes immediately (not draft) |
| `prerelease` | `false` | Marks as stable release |
| `GITHUB_TOKEN` | `secrets.GITHUB_TOKEN` | Authenticates with GitHub API |

The `softprops/action-gh-release@v2` action creates or updates a release for the pushed tag, uploading all matching artifacts from the three parallel build jobs.

**Sources:** [.github/workflows/build.yml:76-89](), [electron-builder.json5:7-9]()

---

## Build Configuration Integration

The CI/CD pipeline relies on `electron-builder.json5` for platform-specific packaging instructions.

```mermaid
graph TB
    subgraph "electron-builder.json5 Configuration"
        ProductName["productName: '短视频工厂'"]
        AppId["appId: 'com.yils.short-video-factory'"]
        OutputDir["directories.output: 'release/$\{version\}'"]
        FilesInclude["files: [dist, dist-electron, dist-native, locales]"]
    end
    
    subgraph "Platform Targets"
        MacTarget["mac.target: dmg<br/>mac.arch: universal"]
        WinTarget["win.target: nsis"]
        LinuxTarget["linux.target: AppImage"]
    end
    
    subgraph "Artifact Naming"
        MacArtifact["mac.artifactName<br/>${name}-${version}-mac-${arch}-installer.${ext}"]
        WinArtifact["win.artifactName<br/>${name}-${version}-win-${arch}-setup.${ext}"]
        LinuxArtifact["linux.artifactName<br/>${name}-${version}-linux-${arch}.${ext}"]
    end
    
    subgraph "CI/CD Workflow"
        BuildCommand["pnpm run build"]
        ElectronBuilder["electron-builder CLI"]
        ArtifactOutput["release/$\{version\}/ directory"]
    end
    
    ProductName --> BuildCommand
    AppId --> BuildCommand
    OutputDir --> ArtifactOutput
    FilesInclude --> ElectronBuilder
    
    BuildCommand --> ElectronBuilder
    
    MacTarget --> ElectronBuilder
    WinTarget --> ElectronBuilder
    LinuxTarget --> ElectronBuilder
    
    MacArtifact --> ArtifactOutput
    WinArtifact --> ArtifactOutput
    LinuxArtifact --> ArtifactOutput
```

### Key Configuration Elements

**Output Directory Structure** [electron-builder.json5:7-9]()
```json5
directories: {
  output: 'release/${version}',
}
```
This ensures all artifacts are organized by version, matching the publish step's file pattern expectations.

**Included Files** [electron-builder.json5:10]()
```json5
files: ['dist', 'dist-electron', 'dist-native', 'locales']
```
Specifies which directories are packaged into the application bundle.

**macOS Configuration** [electron-builder.json5:13-22]()
- Target: DMG disk image
- Architecture: Universal (arm64 + x64)
- Requires `lipo-ffmpeg` script execution before build

**Windows Configuration** [electron-builder.json5:23-38]()
- Target: NSIS installer
- Language: Chinese (0x0804)
- Non-silent installation with directory selection

**Linux Configuration** [electron-builder.json5:39-43]()
- Target: AppImage portable format
- Self-contained executable

**Publish Prevention** [electron-builder.json5:44]()
```json5
publish: null, // disable auto publish 防止重复发版
```
Disables electron-builder's built-in publishing to prevent duplicate releases, since the GitHub Actions workflow handles publishing.

**Sources:** [electron-builder.json5:1-45]()

---

## Complete Pipeline Flow

The following diagram shows the end-to-end execution flow from tag push to published release:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant GHA as GitHub Actions
    participant MacRunner as macOS Runner
    participant WinRunner as Windows Runner
    participant LinuxRunner as Linux Runner
    participant Release as GitHub Release

    Dev->>Git: Push tag (e.g., v1.1.10)
    Git->>GHA: Trigger workflow (.github/workflows/build.yml)
    
    par Parallel Build Jobs
        GHA->>MacRunner: Start macos-latest job
        GHA->>WinRunner: Start windows-latest job
        GHA->>LinuxRunner: Start ubuntu-latest job
    end
    
    rect rgb(245, 245, 245)
        Note over MacRunner: macOS Build Process
        MacRunner->>MacRunner: Checkout repository
        MacRunner->>MacRunner: Setup Node.js 22.17.0
        MacRunner->>MacRunner: Install pnpm 10.12.4
        MacRunner->>MacRunner: pnpm install
        MacRunner->>MacRunner: pnpm run lipo-ffmpeg
        MacRunner->>MacRunner: pnpm run build (--universal)
        MacRunner->>MacRunner: Generate .dmg artifact
    end
    
    rect rgb(245, 245, 245)
        Note over WinRunner: Windows Build Process
        WinRunner->>WinRunner: Checkout repository
        WinRunner->>WinRunner: Setup Node.js 22.17.0
        WinRunner->>WinRunner: Install pnpm 10.12.4
        WinRunner->>WinRunner: pnpm install
        WinRunner->>WinRunner: pnpm run build
        WinRunner->>WinRunner: Generate .exe artifact
    end
    
    rect rgb(245, 245, 245)
        Note over LinuxRunner: Linux Build Process
        LinuxRunner->>LinuxRunner: Checkout repository
        LinuxRunner->>LinuxRunner: Setup Node.js 22.17.0
        LinuxRunner->>LinuxRunner: Install pnpm 10.12.4
        LinuxRunner->>LinuxRunner: Install system dependencies
        LinuxRunner->>LinuxRunner: pnpm install
        LinuxRunner->>LinuxRunner: pnpm run build
        LinuxRunner->>LinuxRunner: Generate .AppImage artifact
    end
    
    par Post-Build Steps (All Runners)
        MacRunner->>MacRunner: Extract VERSION from GITHUB_REF
        WinRunner->>WinRunner: Extract VERSION from GITHUB_REF
        LinuxRunner->>LinuxRunner: Extract VERSION from GITHUB_REF
    end
    
    par Changelog Extraction
        MacRunner->>MacRunner: Parse CHANGELOG.md with awk
        WinRunner->>WinRunner: Parse CHANGELOG.md with awk
        LinuxRunner->>LinuxRunner: Parse CHANGELOG.md with awk
    end
    
    MacRunner->>Release: Upload release/1.1.10/*.dmg
    WinRunner->>Release: Upload release/1.1.10/*.exe
    LinuxRunner->>Release: Upload release/1.1.10/*.AppImage
    
    Release->>Release: Create release with extracted notes
    Release->>Dev: Notify release published
```

### Execution Timeline

For a typical release (e.g., v1.1.10), the pipeline executes as follows:

| Time | Event | Runners Active |
|------|-------|----------------|
| T+0s | Tag pushed to GitHub | 0 |
| T+5s | Workflow triggered, matrix strategy initialized | 3 (starting) |
| T+30s | All runners checking out code and installing Node.js | 3 |
| T+90s | Dependencies installed via pnpm | 3 |
| T+120s | Platform-specific builds begin | 3 |
| T+5min | macOS build completes (universal binary) | 2 |
| T+6min | Windows build completes | 1 |
| T+7min | Linux build completes | 0 |
| T+7.5min | All runners extract version and changelog | 3 |
| T+8min | Release created with all artifacts | 0 |

The macOS build typically takes longest due to the `lipo-ffmpeg` script creating universal binaries.

**Sources:** [.github/workflows/build.yml:1-90](), [scripts/lipo-ffmpeg.js:1-49](), [electron-builder.json5:1-45](), [CHANGELOG.md:1-75]()

---

# Page: FFmpeg Binary Management

# FFmpeg Binary Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.npmrc](.npmrc)
- [package.json](package.json)
- [scripts/lipo-ffmpeg.js](scripts/lipo-ffmpeg.js)
- [scripts/post-install.js](scripts/post-install.js)

</details>



## Purpose and Scope

This document explains the FFmpeg binary management system responsible for acquiring, configuring, and preparing FFmpeg executables across different platforms and architectures. The system handles automatic binary downloads during installation, permission configuration, and the creation of universal binaries for macOS that support both Intel (x64) and Apple Silicon (arm64) architectures.

For information about how FFmpeg is used during video rendering, see [4.1](#4.1). For CI/CD automation that invokes these scripts, see [6.3](#6.3).

---

## FFmpeg Dependency Architecture

The application depends on the `ffmpeg-static` npm package, which provides pre-compiled FFmpeg binaries for various platforms. This dependency is managed through a combination of package configuration, post-install hooks, and platform-specific build scripts.

```mermaid
graph TB
    subgraph "Package Configuration"
        PackageJSON["package.json"]
        NPMrc[".npmrc"]
        PNPMConfig["pnpm.ignoredBuiltDependencies"]
    end
    
    subgraph "Installation Scripts"
        PostInstall["scripts/post-install.js"]
        LipoFFmpeg["scripts/lipo-ffmpeg.js"]
    end
    
    subgraph "Runtime Binary"
        FFmpegStatic["node_modules/ffmpeg-static"]
        X64Binary["ffmpeg-x64"]
        ARM64Binary["ffmpeg-arm64"]
        UniversalBinary["ffmpeg (universal)"]
    end
    
    subgraph "Build Process"
        CIWorkflow[".github/workflows/build.yml"]
        MacOSBuild["macOS Build Job"]
        WinLinuxBuild["Windows/Linux Build Jobs"]
    end
    
    PackageJSON -->|"postinstall hook"| PostInstall
    PackageJSON -->|"lipo-ffmpeg script"| LipoFFmpeg
    NPMrc -->|"provides mirror URL"| PostInstall
    PNPMConfig -->|"skip auto-rebuild"| FFmpegStatic
    
    PostInstall -->|"npm rebuild"| FFmpegStatic
    PostInstall -->|"chmod +x"| FFmpegStatic
    
    LipoFFmpeg -->|"rebuild x64"| X64Binary
    LipoFFmpeg -->|"rebuild arm64"| ARM64Binary
    LipoFFmpeg -->|"lipo -create"| UniversalBinary
    
    CIWorkflow -->|"macos-latest"| MacOSBuild
    CIWorkflow -->|"other platforms"| WinLinuxBuild
    MacOSBuild -->|"pnpm run lipo-ffmpeg"| LipoFFmpeg
    WinLinuxBuild -->|"automatic"| PostInstall
    
    UniversalBinary -.->|"bundled in .dmg"| MacOSBuild
    FFmpegStatic -.->|"bundled in .exe/.AppImage"| WinLinuxBuild
```

**Sources:** [package.json:22-25](), [package.json:65-69](), [.npmrc:21-22](), [.github/workflows/build.yml:30-40]()

The `ffmpeg-static` package is declared as an ignored built dependency in pnpm configuration [package.json:66-69](), preventing automatic native module rebuilds that could interfere with the custom binary management process.

---

## Post-Install Binary Setup

The `scripts/post-install.js` script executes automatically after `pnpm install` via the `postinstall` hook [package.json:19](). This script performs two critical functions: downloading the appropriate FFmpeg binary and configuring executable permissions.

### Post-Install Process Flow

```mermaid
sequenceDiagram
    participant PNPM as "pnpm install"
    participant Hook as "postinstall hook"
    participant PostInstall as "post-install.js"
    participant NPMrc as ".npmrc"
    participant Rebuild as "npm rebuild"
    participant FFmpegPkg as "ffmpeg-static package"
    participant FileSystem as "File System"
    
    PNPM->>Hook: Installation complete
    Hook->>PostInstall: Execute script
    PostInstall->>NPMrc: Read FFMPEG_BINARIES_URL
    NPMrc-->>PostInstall: https://cdn.npmmirror.com/binaries/ffmpeg-static
    
    PostInstall->>Rebuild: cross-env FFMPEG_BINARIES_URL=... npm rebuild ffmpeg-static
    Rebuild->>FFmpegPkg: Trigger native download
    FFmpegPkg->>FileSystem: Download platform binary
    FFmpegPkg-->>Rebuild: Binary path
    Rebuild-->>PostInstall: node_modules/ffmpeg-static/ffmpeg
    
    alt Platform is not Windows
        PostInstall->>FileSystem: fs.chmodSync(ffmpeg, 0o755)
        PostInstall->>FileSystem: execSync('chmod +x')
        FileSystem-->>PostInstall: Permissions set
    end
    
    PostInstall-->>Hook: Complete
```

**Sources:** [scripts/post-install.js:1-18](), [package.json:19](), [.npmrc:21-22]()

### Binary Download and Configuration

The script uses environment variable substitution to override the default FFmpeg binary source:

| Component | Purpose | Source |
|-----------|---------|--------|
| `FFMPEG_BINARIES_URL` | Custom mirror URL for binary downloads | [.npmrc:22]() |
| `npm rebuild ffmpeg-static` | Forces re-download of platform-specific binary | [scripts/post-install.js:8]() |
| `fs.chmodSync(ffmpeg, 0o755)` | Sets executable permissions (Unix-like systems) | [scripts/post-install.js:15]() |
| `execSync('chmod +x')` | Backup permission command | [scripts/post-install.js:16]() |

The mirror URL `https://cdn.npmmirror.com/binaries/ffmpeg-static` [.npmrc:22]() is configured to use Alibaba's npm mirror service, which provides faster downloads for users in regions with slower access to default npm registries.

**Sources:** [scripts/post-install.js:1-18](), [.npmrc:21-22]()

---

## Universal Binary Creation for macOS

macOS applications built for distribution must support both Intel (x64) and Apple Silicon (arm64) architectures. The `scripts/lipo-ffmpeg.js` script creates a universal binary by merging two architecture-specific FFmpeg executables using the `lipo` command-line tool.

### Lipo Process Architecture

```mermaid
graph TB
    subgraph "Input: Architecture-Specific Binaries"
        X64Source["npm_config_arch=x64<br/>npm run install"]
        ARM64Source["npm_config_arch=arm64<br/>npm run install"]
        X64Binary["ffmpeg-x64"]
        ARM64Binary["ffmpeg-arm64"]
    end
    
    subgraph "Lipo Process"
        Remove["rm -f ffmpeg"]
        DownloadX64["Rebuild for x64"]
        RenameX64["mv ffmpeg ffmpeg-x64"]
        DownloadARM64["Rebuild for arm64"]
        RenameARM64["mv ffmpeg ffmpeg-arm64"]
        Merge["lipo -create ffmpeg-arm64 ffmpeg-x64 -output ffmpeg"]
        Chmod["chmod 0755 ffmpeg"]
    end
    
    subgraph "Output: Universal Binary"
        UniversalFFmpeg["node_modules/ffmpeg-static/ffmpeg<br/>(Universal Binary)"]
    end
    
    X64Source --> DownloadX64
    ARM64Source --> DownloadARM64
    
    Remove --> DownloadX64
    DownloadX64 --> RenameX64
    RenameX64 --> X64Binary
    X64Binary --> Merge
    
    DownloadARM64 --> RenameARM64
    RenameARM64 --> ARM64Binary
    ARM64Binary --> Merge
    
    Merge --> Chmod
    Chmod --> UniversalFFmpeg
```

**Sources:** [scripts/lipo-ffmpeg.js:1-49]()

### Implementation Details

The script executes the following sequence [scripts/lipo-ffmpeg.js:24-48]():

1. **Remove existing binary**: `rm -f ffmpeg` [scripts/lipo-ffmpeg.js:29]() clears any previous FFmpeg binary from the `node_modules/ffmpeg-static` directory
2. **Download x64 binary**: Sets `npm_config_arch=x64` and runs `npm run install` in the ffmpeg-static directory [scripts/lipo-ffmpeg.js:33-38]()
3. **Rename x64 binary**: `mv ffmpeg ffmpeg-x64` [scripts/lipo-ffmpeg.js:39]() preserves the x64 binary
4. **Download arm64 binary**: Sets `npm_config_arch=arm64` and rebuilds [scripts/lipo-ffmpeg.js:33-38]()
5. **Rename arm64 binary**: `mv ffmpeg ffmpeg-arm64` [scripts/lipo-ffmpeg.js:39]()
6. **Merge architectures**: `lipo -create ffmpeg-arm64 ffmpeg-x64 -output ffmpeg` [scripts/lipo-ffmpeg.js:43]() combines both binaries into a single universal executable
7. **Set permissions**: `chmod 0755 ffmpeg` [scripts/lipo-ffmpeg.js:46]() ensures the binary is executable

The `run()` function wrapper [scripts/lipo-ffmpeg.js:14-22]() provides error handling and exits the process if any command fails.

**Sources:** [scripts/lipo-ffmpeg.js:24-49]()

### Environment Variable Propagation

The script respects the `FFMPEG_BINARIES_URL` environment variable configured in `.npmrc`:

```javascript
const FFMPEG_BINARIES_URL = process.env['npm_config_ffmpeg_binaries_url']
```

This value is then passed to the rebuild commands via `cross-env FFMPEG_BINARIES_URL=${FFMPEG_BINARIES_URL}` [scripts/lipo-ffmpeg.js:34](), ensuring both architecture-specific downloads use the same mirror source.

**Sources:** [scripts/lipo-ffmpeg.js:11](), [scripts/lipo-ffmpeg.js:34]()

---

## Mirror Configuration

The `.npmrc` file centralizes binary mirror configuration for multiple native dependencies, including FFmpeg. This configuration accelerates downloads and provides fallback sources when primary registries are unavailable.

### Mirror Configuration Table

| Package | Configuration Key | Mirror URL |
|---------|------------------|------------|
| FFmpeg | `ffmpeg_binaries_url` | `https://cdn.npmmirror.com/binaries/ffmpeg-static` |
| Electron | `electron_mirror` | `https://npmmirror.com/mirrors/electron/` |
| Better SQLite3 | `better_sqlite3_binary_host` | `https://registry.npmmirror.com/-/binary/better-sqlite3` |
| Node Sass | `sass_binary_site` | `https://npmmirror.com/mirrors/node-sass/` |

**Sources:** [.npmrc:1-27]()

### Configuration Mechanism

The `ffmpeg_binaries_url` configuration [.npmrc:22]() is automatically converted by npm/pnpm into the environment variable `npm_config_ffmpeg_binaries_url`, which is then read by the post-install scripts. This follows npm's standard convention for translating `.npmrc` keys into environment variables.

Additional configuration includes:
- **Registry**: `https://registry.npmmirror.com/` [.npmrc:2]() for faster package index lookups
- **Shamefully-hoist**: `true` [.npmrc:24]() ensures dependencies are flattened for Electron Builder's dependency analysis
- **Engine-strict**: `true` [.npmrc:25]() enforces Node.js version requirements [package.json:80-83]()

**Sources:** [.npmrc:1-27]()

---

## Integration with CI/CD Pipeline

The FFmpeg binary management scripts integrate seamlessly with the GitHub Actions build workflow, with platform-specific handling for macOS universal binary creation.

### Build Workflow Integration

```mermaid
graph TB
    subgraph "GitHub Actions Trigger"
        TagPush["Git tag push: v*"]
    end
    
    subgraph "Matrix Strategy"
        MacOS["macos-latest"]
        Windows["windows-latest"]
        Linux["ubuntu-latest"]
    end
    
    subgraph "Dependency Installation"
        InstallPNPM["npm install -g pnpm@10.12.4"]
        PNPMInstall["pnpm install"]
        PostInstallAuto["Automatic: post-install.js"]
    end
    
    subgraph "macOS-Specific"
        EnvVar["ELECTRON_BUILDER_EXTRA_ARGS=--universal"]
        LipoScript["pnpm run lipo-ffmpeg"]
        MacBuild["pnpm run build"]
        DMG["Universal .dmg"]
    end
    
    subgraph "Windows/Linux Build"
        StandardBuild["pnpm run build"]
        WinExe[".exe (x64)"]
        LinuxAppImage[".AppImage (x64)"]
    end
    
    TagPush --> MacOS
    TagPush --> Windows
    TagPush --> Linux
    
    MacOS --> InstallPNPM
    Windows --> InstallPNPM
    Linux --> InstallPNPM
    
    InstallPNPM --> PNPMInstall
    PNPMInstall --> PostInstallAuto
    
    PostInstallAuto --> EnvVar
    EnvVar --> LipoScript
    LipoScript --> MacBuild
    MacBuild --> DMG
    
    PostInstallAuto --> StandardBuild
    StandardBuild --> WinExe
    StandardBuild --> LinuxAppImage
```

**Sources:** [.github/workflows/build.yml:1-90]()

### Platform-Specific Build Commands

The workflow differentiates between platforms at [.github/workflows/build.yml:30-57]():

**macOS Build** [.github/workflows/build.yml:31-40]():
```bash
export ELECTRON_BUILDER_EXTRA_ARGS="--universal"
pnpm run lipo-ffmpeg
pnpm run build
```

The `--universal` flag tells Electron Builder to create a universal application bundle, and the `lipo-ffmpeg` script is explicitly invoked before building to prepare the universal FFmpeg binary.

**Windows/Linux Builds** [.github/workflows/build.yml:43-57]():
```bash
pnpm run build
```

These platforms rely solely on the automatic `post-install.js` execution during `pnpm install`, which downloads the appropriate platform-specific binary (x64 for both Windows and Linux in the current configuration).

**Sources:** [.github/workflows/build.yml:30-57]()

---

## Binary Verification and Debugging

The post-install script includes logging to verify successful binary acquisition:

```javascript
console.log(`FFmpeg downloaded to path: ${ffmpeg}`)
console.log('FFmpeg permissions already set.')
```

These console messages appear during installation and can be used to diagnose download or permission issues. The `ffmpeg` constant is imported from `ffmpeg-static` [scripts/post-install.js:2](), which exports the absolute path to the binary after installation.

For CI/CD debugging, the macOS build job includes the `DEBUG: electron-builder` environment variable [.github/workflows/build.yml:40](), which provides verbose output during the Electron Builder packaging process.

**Sources:** [scripts/post-install.js:10](), [scripts/post-install.js:17](), [.github/workflows/build.yml:40]()

---

## Error Handling and Recovery

The lipo-ffmpeg script implements fail-fast error handling via the `run()` function wrapper:

```javascript
function run(cmd, opts = {}) {
  console.log(`\n→ ${cmd}`)
  try {
    execSync(cmd, { stdio: 'inherit', shell: true, ...opts })
  } catch (e) {
    console.error(`❌ 命令失败: ${cmd}`)
    process.exit(1)
  }
}
```

Any command failure triggers immediate process termination with exit code 1 [scripts/lipo-ffmpeg.js:20](), causing the CI/CD pipeline to halt and report the error. The `stdio: 'inherit'` option [scripts/lipo-ffmpeg.js:17]() ensures command output is visible in logs for troubleshooting.

**Sources:** [scripts/lipo-ffmpeg.js:14-22]()

---

## Package Manager Constraints

The system enforces specific package manager usage through multiple mechanisms:

| Mechanism | Configuration | Purpose |
|-----------|--------------|---------|
| Preinstall hook | `npx only-allow pnpm` [package.json:18]() | Prevents accidental use of npm/yarn |
| Package manager field | `"packageManager": "pnpm@10.12.4"` [package.json:79]() | Declares required pnpm version |
| Engine requirements | `"pnpm": ">=10.12.4"` [package.json:82]() | Enforces minimum pnpm version |
| Engine strict mode | `engine-strict = true` [.npmrc:25]() | Fails installation on version mismatch |

This constraint system ensures consistent binary management behavior across all development and CI environments.

**Sources:** [package.json:18](), [package.json:79-83](), [.npmrc:25]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [.vscode/unocss.json](.vscode/unocss.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)
- [tsconfig.node.json](tsconfig.node.json)

</details>



This document provides comprehensive guidance for setting up the development environment, configuring VS Code, code formatting practices, and debugging workflows for the AI Short Video Factory application. The development environment is optimized for Electron application development with Vue.js and TypeScript.

For information about the build system and distribution, see [Build Configuration](6.1). For details about the CI/CD pipeline, see [CI/CD Pipeline](6.3).

## Prerequisites and Installation

### System Requirements

The application requires specific versions of Node.js and pnpm to ensure compatibility with native modules and build tools:

| Tool | Required Version | Purpose |
|------|-----------------|---------|
| Node.js | >= 22.17.0 | Runtime environment |
| pnpm | >= 10.12.4 | Package manager |

Sources: [package.json:80-83]()

### Installation Process

**Installation Process Diagram**

```mermaid
graph TB
    Clone["git clone repository"]
    PNPMCheck["pnpm --version check"]
    PreInstall["preinstall hook<br/>npx only-allow pnpm"]
    Install["pnpm install"]
    PostInstall["postinstall hook<br/>scripts/post-install.js"]
    FFmpegSetup["Download FFmpeg binaries<br/>Configure for platform"]
    Ready["Development Ready"]
    
    Clone --> PNPMCheck
    PNPMCheck --> Install
    Install --> PreInstall
    PreInstall --> PostInstall
    PostInstall --> FFmpegSetup
    FFmpegSetup --> Ready
```

Sources: [package.json:18-20]()

The installation process includes several automated steps:

1. **Package Manager Enforcement**: The `preinstall` script ensures only pnpm is used via the `only-allow` package
2. **Dependency Installation**: pnpm installs all dependencies with proper hoisting for Electron
3. **Post-Install Setup**: The `postinstall` script configures FFmpeg binaries for the current platform

Sources: [package.json:18-20]()

### Native Module Configuration

The project requires several native modules with platform-specific binaries. The `.npmrc` file configures mirror URLs for these binaries, particularly optimized for developers in China:

| Module | Binary Mirror |
|--------|---------------|
| `ffmpeg-static` | https://cdn.npmmirror.com/binaries/ffmpeg-static |
| `better-sqlite3` | https://registry.npmmirror.com/-/binary/better-sqlite3 |
| `electron` | https://npmmirror.com/mirrors/electron/ |

The `shamefully-hoist=true` setting flattens the dependency tree, which is critical for `electron-builder` to correctly analyze and package dependencies during the build process.

Sources: [package.json:65-78]()

## VS Code Configuration

The project includes pre-configured VS Code settings to ensure consistent development experience across all contributors.

### Editor Settings

**VS Code Configuration Structure**

```mermaid
graph TB
    VSCodeSettings[".vscode/settings.json"]
    
    subgraph "Formatter Configuration"
        DefaultFormatter["editor.defaultFormatter<br/>esbenp.prettier-vscode"]
        JSONCFormatter["[jsonc] section<br/>Prettier for JSON"]
    end
    
    subgraph "IntelliSense Configuration"
        QuickSuggestions["editor.quickSuggestions<br/>strings: on"]
        CSSCustomData["css.customData<br/>.vscode/unocss.json"]
    end
    
    subgraph "Extension Integration"
        PrettierExt["Prettier Extension"]
        UnoCSSExt["UnoCSS Extension"]
    end
    
    VSCodeSettings --> DefaultFormatter
    VSCodeSettings --> JSONCFormatter
    VSCodeSettings --> QuickSuggestions
    VSCodeSettings --> CSSCustomData
    
    DefaultFormatter --> PrettierExt
    CSSCustomData --> UnoCSSExt
```

Sources: [.vscode/settings.json:1-10]()

The configuration includes:

| Setting | Value | Purpose |
|---------|-------|---------|
| `editor.defaultFormatter` | `esbenp.prettier-vscode` | Sets Prettier as the default code formatter |
| `editor.quickSuggestions.strings` | `on` | Enables IntelliSense inside string literals |
| `css.customData` | `.vscode/unocss.json` | Provides custom CSS autocomplete for UnoCSS |
| `[jsonc].editor.defaultFormatter` | `esbenp.prettier-vscode` | Ensures JSON files use Prettier |

Sources: [.vscode/settings.json:2-9]()

### UnoCSS Integration

The `.vscode/unocss.json` file provides custom CSS directive definitions for VS Code's CSS language features:

**UnoCSS VS Code Integration**

```mermaid
graph LR
    UnoCSSJSON[".vscode/unocss.json"]
    
    subgraph "Custom Directives"
        ApplyDirective["@apply directive"]
        ScreenDirective["@screen directive"]
    end
    
    subgraph "VS Code Features"
        Autocomplete["CSS Autocomplete"]
        Validation["Syntax Validation"]
        Highlighting["Syntax Highlighting"]
    end
    
    UnoCSSJSON --> ApplyDirective
    UnoCSSJSON --> ScreenDirective
    
    ApplyDirective --> Autocomplete
    ApplyDirective --> Validation
    ScreenDirective --> Highlighting
```

Sources: [.vscode/unocss.json:1-11]()

The configuration defines two UnoCSS-specific at-directives (`@apply` and `@screen`) to enable proper syntax highlighting and validation in Vue single-file components.

Sources: [.vscode/unocss.json:3-10]()

## Code Formatting and Linting

### Prettier Configuration

The project uses Prettier for automatic code formatting. The `format` script formats all files in the project:

```bash
npm run format
# or
pnpm format
```

Sources: [package.json:17]()

**Code Formatting Workflow**

```mermaid
graph LR
    SourceFiles["Source Files<br/>.ts .vue .json"]
    PrettierCmd["pnpm format<br/>prettier --write ."]
    FormattedFiles["Formatted Files"]
    VSCodeFormat["VS Code Auto-Format<br/>on Save"]
    
    SourceFiles --> PrettierCmd
    PrettierCmd --> FormattedFiles
    
    SourceFiles --> VSCodeFormat
    VSCodeFormat --> FormattedFiles
```

Sources: [package.json:17](), [.vscode/settings.json:2]()

The VS Code configuration automatically formats files on save using the Prettier extension, ensuring consistent formatting without manual intervention.

Sources: [.vscode/settings.json:2-9]()

## TypeScript Configuration

### Main TypeScript Configuration

The `tsconfig.json` file configures TypeScript compilation for the entire application, including both the main process and renderer process code.

**TypeScript Configuration Structure**

```mermaid
graph TB
    TSConfig["tsconfig.json"]
    TSConfigNode["tsconfig.node.json"]
    
    subgraph "Compiler Options"
        Target["target: ES2020"]
        Module["module: ESNext"]
        ModuleRes["moduleResolution: bundler"]
        Strict["strict: true"]
    end
    
    subgraph "Path Aliases"
        SrcAlias["@/* → ./src/*"]
        RootAlias["~/* → ./*"]
    end
    
    subgraph "Include Paths"
        SrcFiles["src/**/*.ts"]
        VueFiles["src/**/*.vue"]
        ElectronFiles["electron"]
    end
    
    TSConfig --> Target
    TSConfig --> Module
    TSConfig --> ModuleRes
    TSConfig --> Strict
    TSConfig --> SrcAlias
    TSConfig --> RootAlias
    TSConfig --> SrcFiles
    TSConfig --> VueFiles
    TSConfig --> ElectronFiles
    
    TSConfig -.->|references| TSConfigNode
```

Sources: [tsconfig.json:1-31]()

Key configuration settings:

| Option | Value | Purpose |
|--------|-------|---------|
| `target` | `ES2020` | Target JavaScript version |
| `module` | `ESNext` | Use latest ECMAScript module syntax |
| `moduleResolution` | `bundler` | Optimize for Vite bundler |
| `strict` | `true` | Enable all strict type checking |
| `noUnusedLocals` | `true` | Error on unused variables |
| `noUnusedParameters` | `true` | Error on unused function parameters |

Sources: [tsconfig.json:3-19]()

### Path Aliases

TypeScript is configured with two path aliases for convenient imports:

```typescript
// @/ resolves to ./src/
import { useAppStore } from '@/stores/app'

// ~/ resolves to project root
import type { SomeType } from '~/electron/types'
```

Sources: [tsconfig.json:20-23](), [tsconfig.node.json:9-12]()

### Build Configuration TypeScript

The `tsconfig.node.json` file provides separate configuration for build scripts and configuration files like `vite.config.ts`:

Sources: [tsconfig.node.json:1-15]()

## Development Environment Configuration

The project configuration supports a comprehensive development environment setup that accommodates the specific needs of Electron application development.

### Configuration File Relationships

```mermaid
graph TB
    subgraph "Configuration Files Ecosystem"
        NPMRC[".npmrc"]
        LICENSE["LICENSE"]
        GLOBAL_DTS["src/global.d.ts"]
        
        subgraph "Build System Integration"
            PACKAGE_JSON["package.json"]
            TSCONFIG["tsconfig.json"]
            ELECTRON_BUILDER["electron-builder config"]
        end
        
        subgraph "Development Workflow"
            DEPENDENCIES["Dependency Installation"]
            TYPE_CHECKING["TypeScript Compilation"]
            BINARY_PACKAGING["Binary Distribution"]
        end
    end
    
    NPMRC --> DEPENDENCIES
    GLOBAL_DTS --> TYPE_CHECKING
    LICENSE --> BINARY_PACKAGING
    
    DEPENDENCIES --> PACKAGE_JSON
    TYPE_CHECKING --> TSCONFIG
    BINARY_PACKAGING --> ELECTRON_BUILDER
```

Sources: [.npmrc:1-27](), [LICENSE:1-661](), [src/global.d.ts:1]()

### Environment-Specific Considerations

The configuration setup addresses several environment-specific challenges:

1. **Network Access**: Chinese mirror configurations for improved download speeds
2. **Native Modules**: Specialized binary hosting for Electron-compatible builds
3. **Cross-Platform**: Configuration that works across macOS, Windows, and Linux
4. **License Compliance**: Clear licensing terms for both development and distribution

The combination of these configuration files ensures that the development environment is optimized for the specific requirements of building and distributing an Electron-based AI application with native dependencies.

Sources: [.npmrc:1-27](), [LICENSE:1-661]()