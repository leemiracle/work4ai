<!-- source: DeepWiki mcp.deepwiki.com · repo shuyu-labs/BigBanana-AI-Director · page 2 Core Concepts · fetched 2026-11-12 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md
- README_JA.md
- components/StagePrompts.tsx
- images/qrcode.jpg
- types.ts

</details>



## Purpose and Scope

This page introduces the fundamental concepts that underpin the BigBanana AI Director system. It provides a high-level overview of the system's architecture, data model, and workflow philosophy. 

For detailed information about specific topics, see:
- Four-phase workflow implementation: [The Four-Phase Workflow](#2.1)
- Complete data structure reference: [Data Model](#2.2)
- Keyframe generation details: [Keyframe-Driven Philosophy](#2.3)
- AI provider configuration: [AI Model System](#2.4)

**Sources:** [README.md:1-248](), [types.ts:1-203]()

---

## The Industrial Workflow Philosophy

BigBanana adopts an **industrial "Script-to-Asset-to-Keyframe"** workflow that fundamentally differs from traditional "slot machine" generative approaches. This philosophy enforces sequential dependency: each phase requires completion of previous phases, ensuring visual consistency through asset-constrained generation.

The workflow prevents common AI generation problems like "character drift" by:
1. **Asset-First Generation**: Creating reusable character reference images and scene concepts before generating shots
2. **Constrained Synthesis**: All subsequent image and video generation references these assets
3. **Keyframe-Driven Motion**: Generating precise start/end frames before interpolating video

This approach treats video production as an **assembly pipeline** rather than a single-step generation task.

**Sources:** [README.md:13-45]()

---

## System Architecture Overview

The following diagram maps the system's natural language concepts to actual code entities:

```mermaid
graph TB
    subgraph "React Application Layer"
        App["App.tsx<br/>(Root Component)"]
        Sidebar["Sidebar Component<br/>(Navigation)"]
        Dashboard["Dashboard Component<br/>(Project Management)"]
    end
    
    subgraph "Stage Components"
        StageScript["StageScript<br/>(Phase 01)"]
        StageAssets["StageAssets<br/>(Phase 02)"]
        StageDirector["StageDirector<br/>(Phase 03)"]
        StageExport["StageExport<br/>(Phase 04)"]
        StagePrompts["StagePrompts<br/>(Prompt Management)"]
    end
    
    subgraph "Core Services"
        geminiService["geminiService<br/>(AI Operations)"]
        modelRegistry["modelRegistry<br/>(Model Config)"]
        storageService["storageService<br/>(IndexedDB)"]
        assetLibraryService["assetLibraryService<br/>(Asset Library)"]
        renderLogService["renderLogService<br/>(Usage Tracking)"]
    end
    
    subgraph "Data State"
        ProjectState["ProjectState<br/>(Single Source of Truth)"]
        IndexedDB[("IndexedDB<br/>BigBananaDB")]
    end
    
    App --> Sidebar
    App --> Dashboard
    App --> StageScript
    App --> StageAssets
    App --> StageDirector
    App --> StageExport
    App --> StagePrompts
    
    StageScript --> geminiService
    StageAssets --> geminiService
    StageDirector --> geminiService
    
    StageAssets --> assetLibraryService
    StageDirector --> assetLibraryService
    
    geminiService --> modelRegistry
    geminiService --> renderLogService
    
    App --> ProjectState
    ProjectState --> storageService
    storageService --> IndexedDB
    
    Dashboard --> storageService
```

**Architecture Layers:**

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **UI Layer** | `App.tsx`, `Sidebar`, `Dashboard`, Stage components | User interface, navigation, state management |
| **Service Layer** | `geminiService`, `modelRegistry`, `storageService` | Business logic, API calls, persistence |
| **Data Layer** | `ProjectState`, IndexedDB | State management, data persistence |

**Sources:** [README.md:81-89](), Diagram 1 from provided context

---

## The Four-Phase Pipeline

The system enforces a strict four-phase workflow. Each phase operates on specific sections of the `ProjectState` object:

```mermaid
graph LR
    Phase01["Phase 01: StageScript<br/>rawScript → scriptData + shots[]"]
    Phase02["Phase 02: StageAssets<br/>scriptData → Character/Scene images"]
    Phase03["Phase 03: StageDirector<br/>shots[] → Keyframes + Videos"]
    Phase04["Phase 04: StageExport<br/>shots[] → Timeline Assembly"]
    
    Phase01 --> Phase02
    Phase02 --> Phase03
    Phase03 --> Phase04
    
    style Phase01 fill:#f9f9f9
    style Phase02 fill:#f9f9f9
    style Phase03 fill:#f9f9f9
    style Phase04 fill:#f9f9f9
```

**Phase State Transitions:**

| Phase | Input State | Output State | Key Operations |
|-------|-------------|--------------|----------------|
| **Script** | `rawScript: string` | `scriptData: ScriptData`, `shots: Shot[]` | AI script parsing, shot list generation |
| **Assets** | `scriptData.characters[]`, `scriptData.scenes[]` | Character/Scene `referenceImage` (base64) | Visual prompt generation, image synthesis |
| **Director** | `shots[].keyframes[]` | `keyframes[].imageUrl`, `shots[].interval.videoUrl` | Keyframe generation, video interpolation |
| **Export** | All `shots[]` with videos | Timeline preview, asset export | Video assembly, file packaging |

The `ProjectState.stage` field tracks the current phase: `'script' | 'assets' | 'director' | 'export' | 'prompts'`.

**Sources:** [types.ts:113](), [README.md:48-79](), Diagram 2 from provided context

---

## Data Model Architecture

The core data structures form a hierarchical tree that represents the entire project:

```mermaid
graph TD
    ProjectState["ProjectState<br/>{id, title, stage, ...}"]
    ScriptData["scriptData: ScriptData<br/>{title, genre, characters[], scenes[], storyParagraphs[]}"]
    Characters["characters: Character[]<br/>{id, name, visualPrompt, referenceImage, variations[]}"]
    Scenes["scenes: Scene[]<br/>{id, location, visualPrompt, referenceImage}"]
    Shots["shots: Shot[]<br/>{id, sceneId, characters[], keyframes[], interval}"]
    Keyframes["keyframes: Keyframe[]<br/>{id, type, visualPrompt, imageUrl, status}"]
    VideoInterval["interval: VideoInterval<br/>{startKeyframeId, endKeyframeId, videoUrl, status}"]
    CharVariations["variations: CharacterVariation[]<br/>{id, name, visualPrompt, referenceImage}"]
    RenderLogs["renderLogs: RenderLog[]<br/>{timestamp, type, model, status, tokens}"]
    
    ProjectState --> ScriptData
    ProjectState --> Shots
    ProjectState --> RenderLogs
    
    ScriptData --> Characters
    ScriptData --> Scenes
    
    Characters --> CharVariations
    
    Shots --> Keyframes
    Shots --> VideoInterval
    
    Shots -.references.-> Characters
    Shots -.references.-> Scenes
    
    VideoInterval -.references.-> Keyframes
```

**Key Data Structures:**

- **`ProjectState`**: Top-level container for all project data ([types.ts:108-126]())
- **`ScriptData`**: Parsed script information including characters, scenes, and story paragraphs ([types.ts:79-90]())
- **`Character`**: Character definition with visual prompt and reference image ([types.ts:10-22]())
- **`CharacterVariation`**: Alternative appearances (wardrobe system) ([types.ts:1-8]())
- **`Scene`**: Location definition with reference image ([types.ts:24-33]())
- **`Shot`**: Individual shot with keyframes and video interval ([types.ts:65-77]())
- **`Keyframe`**: Start or end frame image ([types.ts:46-52]())
- **`VideoInterval`**: Generated video between two keyframes ([types.ts:54-63]())
- **`RenderLog`**: API usage tracking record ([types.ts:92-106]())

All images and videos are stored as **base64-encoded data URLs** directly in the data structures, avoiding URL expiration issues.

**Sources:** [types.ts:1-126]()

---

## State Management Pattern

The application follows a **unidirectional data flow** pattern with `ProjectState` as the single source of truth:

```mermaid
graph TB
    App["App.tsx<br/>(Manages ProjectState)"]
    ProjectState["ProjectState<br/>(React State)"]
    
    StageComponent["Stage Component<br/>(Read + Update)"]
    
    UpdateCallback["updateProject()<br/>(Callback Function)"]
    
    AutoSave["Auto-Save System<br/>(1s debounce)"]
    
    StorageService["storageService.saveProjectToDB()<br/>(Persistence)"]
    
    IndexedDB[("IndexedDB<br/>projects store")]
    
    App --> ProjectState
    App --> UpdateCallback
    
    ProjectState --> StageComponent
    StageComponent --> UpdateCallback
    
    UpdateCallback --> ProjectState
    
    ProjectState --> AutoSave
    AutoSave --> StorageService
    StorageService --> IndexedDB
```

**State Update Flow:**

1. **Stage Component** receives `projectState` and `updateProject` props
2. Component modifies specific state sections (e.g., `scriptData.characters[]`)
3. Calls `updateProject(updates)` to merge changes
4. `App.tsx` updates React state, triggering re-render
5. **Auto-save system** detects changes with 1-second debounce
6. Persists to IndexedDB via `storageService`

This pattern ensures:
- **Data consistency**: Single source of truth
- **Automatic persistence**: No manual save buttons needed
- **Clear ownership**: Each phase owns specific state sections

**Sources:** Diagram 4 from provided context

---

## Keyframe-Driven Philosophy

BigBanana uses a **"draw first, move later"** approach inspired by traditional animation:

```mermaid
graph LR
    Shot["Shot Definition<br/>(actionSummary, characters[])"]
    StartFrame["Start Keyframe<br/>(generateImage)"]
    EndFrame["End Keyframe<br/>(generateImage, optional)"]
    VideoGen["Video Interpolation<br/>(generateVideo)"]
    Video["Final Video Clip<br/>(MP4, base64)"]
    
    Shot --> StartFrame
    Shot --> EndFrame
    StartFrame --> VideoGen
    EndFrame --> VideoGen
    VideoGen --> Video
    
    CharRef["Character referenceImage"] -.constrains.-> StartFrame
    CharRef -.constrains.-> EndFrame
    SceneRef["Scene referenceImage"] -.constrains.-> StartFrame
    SceneRef -.constrains.-> EndFrame
```

**Generation Sequence:**

1. **Keyframe Generation**: Create precise start (and optionally end) images using:
   - Character `referenceImage` from Phase 02
   - Scene `referenceImage` from Phase 02
   - Shot `actionSummary` and `cameraMovement` descriptions
   
2. **Video Interpolation**: Use Veo or Sora models to generate smooth motion between keyframes

This approach provides:
- **Precise control**: Exact start/end states defined before motion
- **Visual consistency**: Asset references prevent character drift
- **Quality validation**: Review keyframes before expensive video generation

**Sources:** [README.md:39-45](), [types.ts:46-63](), Diagram 2 from provided context

---

## AI Model System

The system uses a **three-tier API key resolution** system with multiple AI providers:

```mermaid
graph TB
    subgraph "UI Layer"
        Components["Stage Components"]
        ModelConfigModal["ModelConfigModal<br/>(Configuration UI)"]
    end
    
    subgraph "Service Layer"
        geminiService["geminiService<br/>Orchestrator"]
        
        TextOps["chatCompletion()<br/>chatCompletionStream()"]
        ImageOps["generateImage()<br/>generateVisualPrompts()"]
        VideoOps["generateVideo()<br/>Veo/Sora routing"]
        
        CheckKey["checkApiKey()<br/>3-tier resolution"]
        ResolveModel["resolveModel()<br/>type + modelId"]
        RetryLogic["retryOperation()<br/>Exponential backoff"]
    end
    
    subgraph "Configuration State"
        modelRegistry["modelRegistry"]
        
        Providers["providers: ModelProvider[]<br/>{id, name, baseUrl, apiKey}"]
        Models["models: ModelDefinition[]<br/>{id, type, providerId}"]
        ActiveModels["activeModels<br/>{chat, image, video}"]
        GlobalKey["globalApiKey: string"]
    end
    
    subgraph "External APIs"
        ChatAPI["/v1/chat/completions"]
        ImageAPI["/v1beta/models/.../generateContent"]
        VideoAPI["/v1/chat/completions (Veo)<br/>/v1/videos (Sora)"]
    end
    
    Components --> TextOps
    Components --> ImageOps
    Components --> VideoOps
    
    TextOps --> CheckKey
    ImageOps --> CheckKey
    VideoOps --> CheckKey
    
    CheckKey --> ResolveModel
    ResolveModel --> Providers
    ResolveModel --> Models
    ResolveModel --> ActiveModels
    
    CheckKey --> GlobalKey
    
    TextOps --> RetryLogic
    ImageOps --> RetryLogic
    VideoOps --> RetryLogic
    
    RetryLogic --> ChatAPI
    RetryLogic --> ImageAPI
    RetryLogic --> VideoAPI
    
    ModelConfigModal --> Providers
    ModelConfigModal --> ActiveModels
```

**API Key Resolution Priority:**

1. **Model-specific key**: Set on individual `ModelDefinition`
2. **Provider-specific key**: Set on `ModelProvider.apiKey`
3. **Global key**: Fallback `modelRegistry.globalApiKey`

**Model Types:**

| Type | Interface | Example Models | Use Case |
|------|-----------|---------------|----------|
| `chat` | `/v1/chat/completions` | GPT-5.2, Claude 3.5 | Script parsing, prompt generation |
| `image` | `/v1beta/models/...` | Gemini-3-Pro | Character/scene/keyframe images |
| `video` | Veo (sync) / Sora (async) | Veo-3.1, Sora-2 | Video interpolation |

**Error Handling:**
- **Retry logic**: Exponential backoff for 429/5xx errors (max 3 attempts)
- **Error classification**: Distinguishes retryable (rate limit, server error) from non-retryable (content safety)
- **Logging**: All API calls tracked in `ProjectState.renderLogs[]`

**Sources:** [types.ts:131-203](), [README.md:84-110](), Diagram 3 from provided context

---

## Persistence and Storage

The system uses a **dual-storage strategy**:

```mermaid
graph TB
    ProjectState["ProjectState<br/>(React State)"]
    
    AutoSave["Auto-Save<br/>(1s debounce)"]
    
    storageService["storageService"]
    
    ProjectDB[("IndexedDB: projects<br/>{id, title, data: ProjectState}")]
    LibraryDB[("IndexedDB: assetLibrary<br/>{id, type, data: Character|Scene}")]
    
    LocalStorage[("localStorage<br/>API keys, config")]
    
    ProjectState --> AutoSave
    AutoSave --> storageService
    
    storageService --> ProjectDB
    storageService --> LibraryDB
    
    modelRegistry["modelRegistry"] --> LocalStorage
    
    Dashboard["Dashboard"] -.loads.-> storageService
    storageService -.returns.-> Dashboard
```

**Storage Locations:**

| Data Type | Storage | Key | Persistence |
|-----------|---------|-----|-------------|
| **Project data** | IndexedDB `projects` store | `project.id` | Complete `ProjectState` including base64 images/videos |
| **Asset library** | IndexedDB `assetLibrary` store | `item.id` | Reusable characters and scenes across projects |
| **Model config** | localStorage | `modelProviders`, `activeModels`, `globalApiKey` | Model/provider settings |

**Why IndexedDB for Media:**
- **No URL expiration**: Base64-encoded data stored directly
- **Offline access**: All project data available without network
- **Size limits**: ~1GB+ per origin (browser-dependent)
- **Migration**: Original URL-based storage deprecated due to expiration issues

**Sources:** Diagram 4 from provided context, [types.ts:108-126]()

---

## Asset Library System

The **asset library** enables reusability and consistency across projects:

```mermaid
graph LR
    Project1["Project A<br/>scriptData.characters[]"]
    Project2["Project B<br/>scriptData.characters[]"]
    
    AssetLibrary[("Asset Library<br/>IndexedDB: assetLibrary")]
    
    SaveOp["assetLibraryService<br/>createLibraryItemFromCharacter()"]
    ImportOp["assetLibraryService<br/>applyLibraryItemToProject()"]
    
    Project1 --> SaveOp
    SaveOp --> AssetLibrary
    
    AssetLibrary --> ImportOp
    ImportOp --> Project2
```

**Asset Library Workflow:**

1. **Save Asset**: In `StageAssets`, user clicks "Save to Library" → calls `createLibraryItemFromCharacter()`
2. **Browse Library**: User opens asset library browser, sees all saved characters/scenes
3. **Import Asset**: Select asset → calls `applyLibraryItemToProject()` → adds to current `scriptData`
4. **Replace Asset**: Replace existing character while preserving shot associations

**Benefits:**
- **Cross-project reuse**: Share character designs across multiple projects
- **Consistency**: Maintain visual identity
- **Efficiency**: Avoid regenerating common assets

**Sources:** Diagram 5 from provided context

---

## Error Handling and Resilience

The system implements **multi-layered error handling**:

**Retry Mechanism** (`geminiService.retryOperation`):
- Wraps all API calls
- Retries on: 429 (rate limit), 5xx (server error), network timeout
- No retry on: 400 (content safety), other 4xx
- Exponential backoff: 2s → 4s → 8s

**State Recovery** (Component mount checks):
- Detects "stuck" generation states (e.g., `status='generating'` but no `imageUrl`)
- Auto-resets to `'failed'` status on component mount
- Prevents permanent UI lockup from interrupted generation

**Global Error Handlers**:
- `window.onerror` and `window.onunhandledrejection` listeners
- Special handling for `ApiKeyError` → triggers configuration modal
- All errors logged to `ProjectState.renderLogs[]`

**Sources:** Diagram 6 from provided context

---

## Summary

BigBanana's core architecture is built on five foundational concepts:

1. **Industrial Workflow**: Sequential Script → Assets → Keyframes → Export pipeline
2. **Hierarchical Data Model**: `ProjectState` containing `ScriptData`, `Shot[]`, and all generated assets
3. **Keyframe-Driven Generation**: Precise frame-first approach with asset-constrained synthesis
4. **Flexible AI System**: Multi-provider support with 3-tier API key resolution
5. **Automatic Persistence**: Auto-save to IndexedDB with offline-capable base64 storage

These concepts work together to provide an **industrial-grade video production workbench** that maintains visual consistency while leveraging generative AI capabilities.

For implementation details, see child pages: [The Four-Phase Workflow](#2.1), [Data Model](#2.2), [Keyframe-Driven Philosophy](#2.3), [AI Model System](#2.4).

---

