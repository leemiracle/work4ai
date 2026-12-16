<!-- source: DeepWiki mcp.deepwiki.com · repo YILS-LIN/short-video-factory · page 1 Overview · fetched 2026-11-17 -->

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

