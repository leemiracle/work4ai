<!-- source: DeepWiki mcp.deepwiki.com · repo shuyu-labs/BigBanana-AI-Director · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- LICENSE
- README.md
- README_EN.md
- README_JA.md
- components/Sidebar.tsx
- images/qrcode.jpg

</details>



**BigBanana AI Director** is an industrial AI motion comic and video workbench designed for systematic short drama production. This document provides a high-level introduction to the system's core philosophy, workflow architecture, and technical foundation.

For detailed information about specific phases, see:
- Phase 01 (Script & Storyboard): [Phase 01: Script & Storyboard](#3.1)
- Phase 02 (Assets & Casting): [Phase 02: Assets & Casting](#3.2)
- Phase 03 (Director Workbench): [Phase 03: Director Workbench](#3.3)
- Phase 04 (Export & Timeline): [Phase 04: Export & Timeline](#3.4)

For technical architecture details, see [Technical Architecture](#4).

---

## Purpose and Scope

BigBanana AI Director addresses the fundamental problem of traditional Text-to-Video generation: lack of control over character consistency, scene continuity, and precise camera movements. Instead of "slot machine" style generation, it implements an **industrial workflow** that treats AI generation as a controlled, repeatable process.

The system enables creators to:
1. Transform raw scripts into structured storyboards via AI analysis
2. Generate visual assets (character reference images, scene concepts) as constraints
3. Produce keyframe-precise video segments using asset-constrained generation
4. Export production-ready assets for post-production tools (Premiere, After Effects)

**Sources:** [README.md:1-45](), [README_EN.md:1-43]()

---

## Core Philosophy: Keyframe-Driven Generation

Traditional Text-to-Video models generate complete video sequences from text prompts, making it difficult to control specific frames or maintain visual consistency across shots. BigBanana adopts the animation industry's **keyframe** concept:

### The "Draw First, Move Later" Approach

```mermaid
graph LR
    TextPrompt["Text Description:<br/>'Character turns head'"]
    TraditionalT2V["Traditional T2V:<br/>Black Box Generation"]
    UncontrolledVideo["Uncontrolled Video:<br/>Random results"]
    
    KeyframeApproach["BigBanana Approach"]
    StartFrame["Start Frame:<br/>Generate precise start image"]
    EndFrame["End Frame:<br/>Generate precise end image"]
    Interpolation["Video Interpolation:<br/>Veo/Sora between frames"]
    ControlledVideo["Controlled Video:<br/>Predictable results"]
    
    TextPrompt --> TraditionalT2V
    TraditionalT2V --> UncontrolledVideo
    
    TextPrompt --> KeyframeApproach
    KeyframeApproach --> StartFrame
    KeyframeApproach --> EndFrame
    StartFrame --> Interpolation
    EndFrame --> Interpolation
    Interpolation --> ControlledVideo
    
    style StartFrame fill:#1a1a1a
    style EndFrame fill:#1a1a1a
    style Interpolation fill:#1a1a1a
```

### Three-Stage Constraint Hierarchy

1. **Asset Constraint**: All image generation references pre-generated `Character` and `Scene` objects stored in `ProjectState.scriptData`
2. **Keyframe Generation**: Each `Shot` has `startKeyframe` and optional `endKeyframe` that define exact visual states
3. **Video Interpolation**: Models like `veo_3_1_i2v_s_fast_fl_landscape` or `sora-2` fill motion between keyframes

This hierarchy prevents "character drift" — the common problem where AI-generated characters change appearance across frames.

**Sources:** [README.md:39-45](), [README_EN.md:36-42]()

---

## Script-to-Asset-to-Keyframe Workflow

### Application Component Mapping

```mermaid
graph TB
    subgraph "User Journey"
        UserScript["1. Raw Script Input"]
        UserAssets["2. Visual Asset Creation"]
        UserDirector["3. Shot Production"]
        UserExport["4. Final Export"]
    end
    
    subgraph "React Components (src/components/)"
        StageScript["StageScript.tsx<br/>AI Script Analysis"]
        StageAssets["StageAssets.tsx<br/>Character & Scene Gen"]
        StageDirector["StageDirector.tsx<br/>Keyframe & Video Gen"]
        StageExport["StageExport.tsx<br/>Timeline Preview"]
    end
    
    subgraph "Data Structures (src/types.ts)"
        ProjectState["ProjectState<br/>{rawScript, scriptData, shots}"]
        ScriptData["ScriptData<br/>{characters[], scenes[], storyParagraphs[]}"]
        Shot["Shot<br/>{startKeyframe, endKeyframe, videoIntervals[]}"]
        Keyframe["Keyframe<br/>{imageUrl, prompt, status}"]
    end
    
    subgraph "AI Services (src/services/)"
        GeminiService["geminiService.ts<br/>AI Orchestration Layer"]
        ModelRegistry["modelRegistry.ts<br/>Provider & Model Config"]
    end
    
    UserScript --> StageScript
    StageScript --> ProjectState
    ProjectState --> ScriptData
    
    UserAssets --> StageAssets
    StageAssets --> ScriptData
    
    UserDirector --> StageDirector
    StageDirector --> Shot
    Shot --> Keyframe
    
    UserExport --> StageExport
    
    StageScript --> GeminiService
    StageAssets --> GeminiService
    StageDirector --> GeminiService
    
    GeminiService --> ModelRegistry
```

### Phase-by-Phase Data Flow

| Phase | Component | Input | AI Operation | Output | Storage Location |
|-------|-----------|-------|--------------|--------|------------------|
| **01: Script** | `StageScript` | `rawScript` string | `parseScriptToData()` | `scriptData.characters[]`, `scriptData.scenes[]`, `shots[]` | `ProjectState.scriptData`, `ProjectState.shots` |
| **02: Assets** | `StageAssets` | `scriptData` | `generateVisualPrompts()` + `generateImage()` | Character/Scene `imageUrl` (base64) | `Character.imageUrl`, `Scene.imageUrl` |
| **03: Director** | `StageDirector` | `shots[]`, `scriptData` | `generateImage()` + `generateVideo()` | `Keyframe.imageUrl`, `VideoInterval.videoUrl` | `Shot.startKeyframe`, `Shot.videoIntervals[]` |
| **04: Export** | `StageExport` | `shots[]` | N/A (read-only) | Timeline preview, asset export | Display only |

**Sources:** [App.tsx:216-232](), [components/StageScript.tsx:1-10](), [components/StageAssets.tsx:1-10](), [components/StageDirector.tsx:1-10]()

---

## Key Differentiators from Traditional Approaches

### 1. Asset-Constrained Generation

Traditional T2V systems regenerate visuals from text each time, leading to inconsistency. BigBanana uses:

- **Character Reference Images**: Each `Character` object stores a base64-encoded reference image in `Character.imageUrl`
- **Wardrobe Variations**: `Character.variations[]` array maintains multiple appearances (casual, combat, injured) while preserving facial identity
- **Scene Concepts**: Each `Scene` object stores environmental reference images to ensure lighting/atmosphere consistency

When generating keyframes, the AI receives both text prompts AND reference images as constraints.

**Sources:** [README.md:59-65](), [types.ts:Character](), [types.ts:Scene]()

### 2. Hierarchical Shot Structure

Each `Shot` in `ProjectState.shots[]` contains:

```typescript
Shot {
  id: string (e.g., "1.1", "2.3a" for sub-shots)
  startKeyframe: Keyframe
  endKeyframe?: Keyframe (optional)
  videoIntervals: VideoInterval[]
  characterIds: string[]
  sceneId: string
  // ... timing, camera, movement specs
}
```

This structure enables:
- **Shot Continuity**: Copy `shot[n].endKeyframe` to `shot[n+1].startKeyframe` for seamless transitions
- **Shot Splitting**: Break complex shots into sub-shots with hierarchical IDs (e.g., "2.3" → "2.3a", "2.3b")
- **Selective Regeneration**: Regenerate individual keyframes without affecting the entire shot

**Sources:** [types.ts:Shot]()

### 3. Multi-Provider AI Orchestration

The `geminiService` provides a unified API abstraction over multiple AI providers:

```mermaid
graph TB
    Components["UI Components<br/>(StageScript, StageAssets, etc.)"]
    
    subgraph "geminiService.ts Unified API"
        ChatOps["chatCompletion()<br/>chatCompletionStream()"]
        ImageOps["generateImage()<br/>generateVisualPrompts()"]
        VideoOps["generateVideo()<br/>(Veo sync / Sora async)"]
    end
    
    subgraph "modelRegistry.ts Configuration"
        Providers["ModelProvider[]<br/>(OpenAI, Google, AntSK)"]
        Models["ModelDefinition[]<br/>(chat, image, video)"]
        ActiveModels["activeModels:<br/>{chat, image, video}"]
        ApiKeys["3-tier key resolution:<br/>model → provider → global"]
    end
    
    subgraph "External APIs"
        ChatAPI["/v1/chat/completions<br/>(GPT-5, Claude, etc.)"]
        ImageAPI["/v1beta/models/.../generateContent<br/>(Gemini-3-Pro)"]
        VideoSync["/v1/chat/completions<br/>(Veo models - sync)"]
        VideoAsync["/v1/videos<br/>(Sora-2 - async + polling)"]
    end
    
    Components --> ChatOps
    Components --> ImageOps
    Components --> VideoOps
    
    ChatOps --> Providers
    ImageOps --> Providers
    VideoOps --> Providers
    
    Providers --> Models
    Models --> ActiveModels
    ActiveModels --> ApiKeys
    
    ChatOps --> ChatAPI
    ImageOps --> ImageAPI
    VideoOps --> VideoSync
    VideoOps --> VideoAsync
```

Users can mix providers (e.g., GPT for script analysis, Gemini for images, Veo for video) while maintaining a consistent interface in UI components.

**Sources:** [services/geminiService.ts:checkApiKey](), [services/modelRegistry.ts:resolveModel]()

---

## System Architecture Overview

### Application Structure

The application follows a component-based React architecture with centralized state management:

```mermaid
graph TB
    subgraph "Entry Point"
        AppTsx["App.tsx<br/>Root Component"]
    end
    
    subgraph "Navigation Layer"
        Sidebar["Sidebar.tsx<br/>Stage Selection"]
        Dashboard["Dashboard.tsx<br/>Project Management"]
    end
    
    subgraph "Stage Components"
        StageScript["StageScript.tsx"]
        StageAssets["StageAssets.tsx"]
        StageDirector["StageDirector.tsx"]
        StageExport["StageExport.tsx"]
        StagePrompts["StagePrompts.tsx"]
    end
    
    subgraph "Core Services"
        GeminiService["geminiService.ts"]
        ModelRegistry["modelRegistry.ts"]
        StorageService["storageService.ts"]
        AssetLibraryService["assetLibraryService.ts"]
        RenderLogService["renderLogService.ts"]
    end
    
    subgraph "Persistence"
        IndexedDB["IndexedDB<br/>('BigBananaDB')"]
        LocalStorage["localStorage<br/>(API keys, config)"]
    end
    
    AppTsx --> Sidebar
    AppTsx --> Dashboard
    AppTsx --> StageScript
    AppTsx --> StageAssets
    AppTsx --> StageDirector
    AppTsx --> StageExport
    AppTsx --> StagePrompts
    
    StageScript --> GeminiService
    StageAssets --> GeminiService
    StageDirector --> GeminiService
    
    StageAssets --> AssetLibraryService
    StageDirector --> AssetLibraryService
    
    GeminiService --> ModelRegistry
    GeminiService --> RenderLogService
    
    AppTsx --> StorageService
    Dashboard --> StorageService
    
    StorageService --> IndexedDB
    ModelRegistry --> LocalStorage
    AssetLibraryService --> IndexedDB
```

### State Management Pattern

`App.tsx` maintains `ProjectState` as the single source of truth in React state ([App.tsx:19]()):

- **Read**: Stage components receive `project` as a prop
- **Update**: Stage components call `updateProject()` callback with partial updates
- **Auto-Save**: Changes trigger debounced save to IndexedDB after 1 second ([App.tsx:148-168]())

```mermaid
graph LR
    AppState["App.tsx<br/>useState&lt;ProjectState&gt;"]
    Stage["Stage Components<br/>(StageScript, etc.)"]
    AutoSave["Auto-Save Logic<br/>(1s debounce)"]
    StorageService["storageService.saveProjectToDB()"]
    IndexedDB["IndexedDB<br/>'projects' store"]
    
    AppState -->|"project prop"| Stage
    Stage -->|"updateProject(updates)"| AppState
    AppState --> AutoSave
    AutoSave --> StorageService
    StorageService --> IndexedDB
```

**Sources:** [App.tsx:18-198](), [services/storageService.ts:saveProjectToDB]()

---

## Technology Stack

### Frontend

- **Framework**: React 19 with TypeScript
- **Styling**: Tailwind CSS (Sony Industrial Design aesthetic)
- **Icons**: Lucide React
- **State Management**: React `useState` (no external state library)
- **Routing**: Component-based stage switching (no react-router)

### AI Integration

The system integrates with multiple AI providers through standardized endpoints:

| Model Type | Default Model | Provider | Function |
|------------|---------------|----------|----------|
| **Chat/Text** | `gpt-5.2` | OpenAI-compatible | Script analysis, shot generation |
| **Image** | `gemini-3-pro-image-preview` | Google Gemini | Character/scene/keyframe generation |
| **Video (Sync)** | `veo_3_1_i2v_s_fast_fl_landscape` | Google Veo | Real-time video interpolation |
| **Video (Async)** | `sora-2` | OpenAI Sora | Batch video generation with polling |

Configuration is managed through `modelRegistry` with 3-tier API key resolution:
1. Model-specific key (highest priority)
2. Provider-specific key
3. Global API key (fallback)

**Sources:** [README.md:84-88](), [services/modelRegistry.ts:defaultModels](), [services/geminiService.ts:checkApiKey]()

### Persistence Layer

- **Project Data**: IndexedDB database named `BigBananaDB` ([services/storageService.ts:openDB]())
  - `projects` store: Full `ProjectState` objects including base64-encoded images/videos
  - `assetLibrary` store: Reusable character/scene assets for cross-project use
- **Configuration**: `localStorage` for API keys, model selections, and user preferences
- **No Backend**: Fully client-side application with offline capabilities

### Deployment

Supports multiple deployment methods:
- **Local Development**: `npm run dev` on port 3000
- **Docker Compose**: `docker-compose up -d` on port 3005 (recommended)
- **Docker Standalone**: `docker build` + `docker run` on port 3005

**Sources:** [README.md:141-215](), [Dockerfile:1-20](), [docker-compose.yml:1-20]()

---

## Entry Points and Navigation

### Application Bootstrap

1. **Mobile Detection**: [App.tsx:33-43]() checks screen size and user agent
2. **API Key Loading**: [App.tsx:46-56]() loads stored API key from `localStorage`
3. **Onboarding Check**: [App.tsx:53-55]() determines if first-time user guidance is needed
4. **Global Error Handlers**: [App.tsx:96-126]() catches `ApiKeyError` exceptions and opens configuration modal

### Navigation Flow

```mermaid
stateDiagram-v2
    [*] --> Dashboard: App launch
    Dashboard --> Onboarding: First time
    Onboarding --> Dashboard: Complete
    Dashboard --> Workspace: Select project
    
    state Workspace {
        [*] --> Script
        Script --> Assets: Phase complete
        Assets --> Director: Characters/scenes ready
        Director --> Export: Videos generated
        Export --> [*]: View/export
        
        Script --> Prompts: Advanced editing
        Assets --> Prompts: Advanced editing
        Director --> Prompts: Advanced editing
        Prompts --> Script
        Prompts --> Assets
        Prompts --> Director
    }
    
    Workspace --> Dashboard: Exit project
```

The `Sidebar` component ([components/Sidebar.tsx:14-102]()) provides navigation between stages:
- Phase 01: `script` (FileText icon)
- Phase 02: `assets` (Users icon)
- Phase 03: `director` (Clapperboard icon)
- Phase 04: `export` (Film icon)
- Advanced: `prompts` (ListTree icon)

**Sources:** [App.tsx:200-202](), [App.tsx:216-232](), [components/Sidebar.tsx:15-21]()

---

## Data Model Hierarchy

The complete data structure follows a hierarchical ownership model:

```
ProjectState (root)
├── id, title, stage, timestamps
├── rawScript (Phase 01 input)
├── scriptData (Phase 01 output)
│   ├── characters: Character[]
│   │   └── variations: CharacterVariation[]
│   ├── scenes: Scene[]
│   └── storyParagraphs: StoryParagraph[]
├── shots: Shot[] (Phase 01 output, Phase 03 enhanced)
│   ├── startKeyframe: Keyframe
│   ├── endKeyframe?: Keyframe
│   └── videoIntervals: VideoInterval[]
└── renderLogs: RenderLog[] (audit trail)
```

For detailed data structure documentation, see [Data Model](#2.2).

**Sources:** [types.ts:ProjectState](), [types.ts:ScriptData](), [types.ts:Shot]()

---

## License and Attribution

BigBanana AI Director is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/):
- ✅ Personal learning and non-commercial use allowed
- ✅ Modification and derivative works allowed (same license required)
- ❌ Commercial use prohibited (requires commercial license)

The project is based on [CineGen-AI](https://github.com/Will-Water/CineGen-AI) with enhanced features and optimizations.

For commercial licensing, contact: antskpro@qq.com

**Sources:** [LICENSE:1-59](), [README.md:228-245]()

---

