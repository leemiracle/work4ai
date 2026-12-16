<!-- source: DeepWiki mcp.deepwiki.com · repo yubowen123/AIYOU_open-ai-video-drama-generator · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- README.md
- components/Node.tsx

</details>



AIYOU is an AI-powered desktop application for short drama production that enables creators to generate professional video content through a node-based workflow interface. The platform automates the entire production pipeline—from script writing and character design to storyboard generation and video synthesis—using multiple AI service providers.

This page provides a high-level introduction to the system architecture, core technologies, and main components. For detailed information about specific subsystems, see:
- Getting started with installation and setup: [Getting Started](#1.1)
- Detailed architectural patterns: [Architecture Overview](#1.2)
- Core workflow concepts: [Core Concepts](#2)
- Individual node type documentation: [Node Types Reference](#3)

---

## Platform Purpose

AIYOU addresses the complexity and cost of traditional video drama production by providing an integrated toolchain that:

- **Automates repetitive tasks**: Script structuring, character profiling, storyboard planning
- **Orchestrates AI services**: Coordinates 15+ AI providers (Gemini, Sora, Kling, Luma, Veo, Runway) through a unified interface
- **Maintains production context**: Shares style, character, and narrative information across the entire workflow
- **Enables rapid iteration**: Node-based architecture allows non-linear editing and experimentation
- **Operates locally-first**: Desktop application with optional cloud sync for privacy-sensitive projects

The platform is designed for solo creators, small studios, and content producers who need professional-quality output without a full production team.

Sources: [README.md:19-41](), [App.tsx:1-8]()

---

## System Architecture Overview

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Desktop Environment"
        TauriApp["Tauri Application<br/>(Rust + WebView)"]
        SidecarServer["Node.js Sidecar Server<br/>Express on Port 3001"]
    end
    
    subgraph "Frontend Layer"
        AppComponent["App Component<br/>App.tsx"]
        ReactFlow["React Flow Canvas<br/>Node Editor"]
        ZustandStores["Zustand State Stores<br/>useEditorStore, useUIStore"]
    end
    
    subgraph "Core Systems"
        NodeEngine["Node Execution Engine<br/>handlers/useNodeActions.ts"]
        ValidationSystem["Validation System<br/>utils/nodeValidation.ts"]
        StateSync["State Sync Middleware<br/>services/syncMiddleware.ts"]
    end
    
    subgraph "AI Service Layer"
        GeminiSvc["geminiService.ts<br/>Text/Image Generation"]
        SoraSvc["soraService.ts<br/>Video Task Management"]
        CharacterMgr["characterActionHandler.ts<br/>Character Generation Queue"]
        VideoProviders["Video Provider Registry<br/>Kling/Luma/Veo/Runway"]
    end
    
    subgraph "External Dependencies"
        GeminiAPI["Google Gemini API"]
        VideoAPIs["Video Generation APIs<br/>Yunwu/Sutu/Yijiapi"]
        TencentCOS["Tencent COS<br/>Cloud Storage"]
    end
    
    TauriApp --> AppComponent
    SidecarServer -.proxy.-> VideoAPIs
    SidecarServer -.upload.-> TencentCOS
    
    AppComponent --> ReactFlow
    AppComponent --> ZustandStores
    ReactFlow --> NodeEngine
    
    NodeEngine --> ValidationSystem
    NodeEngine --> GeminiSvc
    NodeEngine --> SoraSvc
    NodeEngine --> CharacterMgr
    NodeEngine --> VideoProviders
    
    ZustandStores --> StateSync
    StateSync -.sync.-> SidecarServer
    
    GeminiSvc --> GeminiAPI
    SoraSvc --> VideoAPIs
    VideoProviders --> VideoAPIs
```

**Key architectural decisions:**

1. **Tauri Desktop Packaging**: Provides native OS integration while maintaining web technology stack
2. **Sidecar Architecture**: Separates API proxying and file handling from frontend concerns
3. **Node-Based Workflow**: Directed acyclic graph (DAG) of tasks with dependency validation
4. **Provider Abstraction**: Pluggable AI service backends with automatic fallback
5. **Local-First Storage**: LocalStorage and IndexedDB as primary data layer with optional cloud sync

Sources: [App.tsx:96-148](), Diagram 1 from system context

---

## Core Workflow: Node-Based Production Pipeline

### Workflow Execution Model

```mermaid
graph LR
    Input["PROMPT_INPUT<br/>User Idea"]
    ScriptPlanner["SCRIPT_PLANNER<br/>Series Outline"]
    ScriptEpisode["SCRIPT_EPISODE<br/>Episode Scripts"]
    Character["CHARACTER_NODE<br/>Character Design"]
    Storyboard["STORYBOARD_IMAGE<br/>Shot Visualization"]
    SoraVideo["SORA_VIDEO_GENERATOR<br/>Video Synthesis"]
    VideoEditor["VIDEO_EDITOR<br/>Final Assembly"]
    
    Input --> ScriptPlanner
    ScriptPlanner --> ScriptEpisode
    ScriptPlanner --> Character
    ScriptEpisode --> Storyboard
    Character --> Storyboard
    Storyboard --> SoraVideo
    SoraVideo --> VideoEditor
```

**Execution Flow:**

1. **User creates nodes**: Drag from sidebar or double-click canvas (see SidebarDock component)
2. **Establish connections**: Connect output ports to input ports with validation rules ([utils/nodeValidation.ts:24]())
3. **Node execution**: Triggered manually via "Generate" button or automatically on input change
4. **State propagation**: Results stored in node data, accessible to downstream nodes
5. **Asset persistence**: Generated media uploaded to storage and cached locally

Each node type has strict dependency rules defined in `NODE_DEPENDENCY_RULES` that prevent invalid connections (e.g., cannot connect video node to script node).

Sources: [App.tsx:664-730](), [README.md:202-213]()

---

## Technology Stack

### Frontend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| **React** | 19.2 | UI rendering and component lifecycle |
| **TypeScript** | 5.8 | Type safety and developer experience |
| **Vite** | 6.2 | Build tooling and HMR |
| **React Flow** | - | Node-based canvas editor |
| **Zustand** | - | Global state management |
| **Tailwind CSS** | - | Utility-first styling |

### Backend & Desktop

| Technology | Purpose |
|------------|---------|
| **Tauri** | Desktop application wrapper (Rust) |
| **Node.js 18+** | Sidecar server runtime |
| **Express** | HTTP server for API proxying |
| **esbuild** | Server bundle compilation |

### AI Service Integration

| Provider | Capabilities | Configuration Key |
|----------|-------------|-------------------|
| **Google Gemini** | Text, image generation, script planning | `GEMINI_API_KEY` |
| **Sora** | Video generation (5 provider backends) | `sora_storage_config` |
| **Kling AI** | Video generation | Platform-specific API keys |
| **Luma Dream Machine** | Video generation | Platform-specific API keys |
| **Veo** | Video generation | Platform-specific API keys |

All AI service calls route through provider abstraction layers (`services/geminiService.ts`, `services/soraService.ts`, `services/videoGenerationService.ts`) enabling:
- Automatic model fallback when quota exceeded
- Provider switching without code changes
- Unified error handling

Sources: [README.md:166-186](), [App.tsx:18-20]()

---

## State Management Architecture

### Zustand Store Organization

```mermaid
graph TB
    subgraph "Store Layer"
        EditorStore["useEditorStore<br/>editor.store.ts"]
        UIStore["useUIStore<br/>ui.store.ts"]
        NotificationStore["useNotificationStore"]
    end
    
    subgraph "EditorStore State"
        NodesArray["nodes: AppNode[]<br/>Canvas graph nodes"]
        ConnectionsArray["connections: Connection[]<br/>Node links"]
        GroupsArray["groups: Group[]<br/>Visual groupings"]
        WorkflowsArray["workflows: Workflow[]<br/>Saved projects"]
    end
    
    subgraph "UIStore State"
        Modals["Modal States<br/>isVideoEditorOpen<br/>isCharacterLibraryOpen"]
        Panels["Panel States<br/>isSettingsOpen<br/>isChatOpen"]
        ContextMenus["contextMenu: ContextMenuState"]
    end
    
    subgraph "Persistence Layer"
        LocalStorage["LocalStorage<br/>API keys, preferences"]
        IndexedDB["IndexedDB<br/>Image cache"]
        SyncMiddleware["syncMiddleware.ts<br/>Cloud sync coordination"]
    end
    
    EditorStore --> NodesArray
    EditorStore --> ConnectionsArray
    EditorStore --> GroupsArray
    EditorStore --> WorkflowsArray
    
    UIStore --> Modals
    UIStore --> Panels
    UIStore --> ContextMenus
    
    EditorStore -.persist.-> SyncMiddleware
    EditorStore -.persist.-> LocalStorage
    UIStore -.persist.-> LocalStorage
    NodesArray -.cache.-> IndexedDB
```

**Store Responsibilities:**

- **`useEditorStore`** ([stores/editor.store.ts]()): Canonical source of truth for node graph, connections, and workflows. Handles undo/redo state snapshots.

- **`useUIStore`** ([stores/ui.store.ts]()): Ephemeral UI state like modal visibility, panel toggles, context menus. Not persisted.

- **`useNotificationStore`**: Toast notifications and model fallback alerts. Temporary state only.

**State Update Pattern:**
```typescript
// Immutable updates using Zustand's set function
setNodes(prev => prev.map(n => 
  n.id === nodeId ? { ...n, data: { ...n.data, ...updates } } : n
));
```

Sources: [App.tsx:106-147](), Diagram 5 from system context

---

## Data Flow: From User Input to AI Output

### Typical Generation Sequence

```mermaid
sequenceDiagram
    participant User
    participant Canvas as "Canvas<br/>(React Flow)"
    participant NodeAction as "useNodeActions<br/>handleNodeAction()"
    participant Validation as "nodeValidation.ts<br/>canExecuteNode()"
    participant GeminiService as "geminiService.ts"
    participant Storage as "mediaStorageService.ts"
    participant EditorStore as "useEditorStore"
    
    User->>Canvas: Click "Generate" on SCRIPT_PLANNER
    Canvas->>NodeAction: handleNodeAction('GENERATE')
    NodeAction->>Validation: canExecuteNode(node, nodes)
    Validation-->>NodeAction: {valid: true}
    
    NodeAction->>EditorStore: Update status to PENDING
    NodeAction->>GeminiService: generateScriptPlanner(prompt, config)
    
    Note over GeminiService: Constructs prompt from template<br/>buildScriptPrompt()
    
    GeminiService->>GeminiAPI: POST /generateContent
    GeminiAPI-->>GeminiService: Markdown script response
    
    GeminiService->>Storage: uploadMediaToServer(scriptText)
    Storage-->>GeminiService: Server URL
    
    GeminiService-->>NodeAction: {scriptContent, scriptUrl}
    NodeAction->>EditorStore: Update node.data with results
    NodeAction->>EditorStore: Update status to SUCCESS
    
    EditorStore-->>Canvas: Re-render node with output
```

**Key execution steps:**

1. **Validation**: Check node has required inputs and no circular dependencies
2. **State update**: Set node status to `PENDING`, clear previous errors
3. **Service invocation**: Call appropriate AI service method with context
4. **Result persistence**: Upload generated content to storage server
5. **State finalization**: Update node data with outputs, set status to `SUCCESS` or `ERROR`

Error handling includes:
- API key validation ([App.tsx:550-582]())
- Model fallback on quota exceeded
- Retry logic with exponential backoff (video polling)

Sources: [App.tsx:1384-1392](), handlers/useNodeActions.ts implementation

---

## File Organization

### Project Structure

```
aiyou/
├── App.tsx                          # Main application orchestrator
├── components/
│   ├── nodes/                       # Node type implementations
│   │   ├── index.tsx               # Node renderer router
│   │   ├── PromptInputNode.tsx     # Individual node components
│   │   └── types.ts                # Shared node interfaces
│   ├── SidebarDock.tsx             # Node palette and history
│   ├── VideoEditor.tsx             # Video editing modal
│   └── WelcomeScreen.tsx           # Initial landing screen
├── handlers/
│   ├── useNodeActions.ts           # Node action orchestration
│   ├── useWorkflowActions.ts       # Workflow save/load
│   └── useKeyboardShortcuts.ts     # Global keyboard events
├── services/
│   ├── geminiService.ts            # Gemini API integration
│   ├── soraService.ts              # Sora video task management
│   ├── characterActionHandler.ts   # Character generation queue
│   ├── mediaStorageService.ts      # File upload to COS
│   └── syncMiddleware.ts           # Cloud sync coordination
├── stores/
│   ├── editor.store.ts             # Node graph state
│   └── ui.store.ts                 # UI visibility state
├── utils/
│   ├── nodeValidation.ts           # Connection rules
│   └── nodeHelpers.ts              # Layout and collision
├── types.ts                         # Global type definitions
└── server/
    └── index.js                     # Express sidecar server
```

**Key directories:**

- **`components/`**: UI layer, heavily lazy-loaded for performance ([App.tsx:46-56]())
- **`handlers/`**: Business logic extracted from App.tsx for maintainability
- **`services/`**: External API integration with provider abstraction
- **`stores/`**: Zustand state management with persistence middleware
- **`utils/`**: Pure functions for validation, layout, caching
- **`server/`**: Backend sidecar for API proxying and file storage

Sources: [README.md:93-98](), [App.tsx:11-64]()

---

## Node Type Taxonomy

AIYOU provides 18+ specialized node types organized into five functional categories:

### Input & Analysis
- `PROMPT_INPUT`: Free-text idea entry
- `VIDEO_ANALYZER`: Extract script from existing video
- `IMAGE_EDITOR`: Sketch-based input
- `DRAMA_ANALYZER`: Analyze narrative structure

### Script Generation
- `SCRIPT_PLANNER`: Generate series outline (5-50 episodes)
- `SCRIPT_EPISODE`: Break down episode scripts with dialogue
- `DRAMA_REFINED`: Optimize narrative flow

### Character Design
- `CHARACTER_NODE`: Extract characters, generate profiles, expression sheets (9-grid), three-view references
- `STYLE_PRESET`: Define global visual style (3D/REAL/ANIME)

### Storyboard
- `STORYBOARD_GENERATOR`: Plan shots with professional cinematography
- `STORYBOARD_IMAGE`: Generate 2K storyboard grids (6-grid or 9-grid)
- `STORYBOARD_SPLITTER`: Split grid into individual shots

### Video Generation
- `SORA_VIDEO_GENERATOR`: Batch video generation with image fusion
- `STORYBOARD_VIDEO_GENERATOR`: Single shot video with multi-provider support
- `VIDEO_EDITOR`: Assemble final video from clips
- `*_CHILD` nodes: Output containers for batch operations

Each node type has:
- Defined input/output schemas ([types.ts]())
- Dependency rules preventing invalid connections
- Provider-specific configuration options
- State machine tracking generation status

For detailed node documentation, see [Node Types Reference](#3).

Sources: [App.tsx:527-546](), [README.md:49-78]()

---

## Desktop Application Deployment

### Build & Distribution Pipeline

```mermaid
graph LR
    subgraph "Development"
        DevServer["npm run dev<br/>Vite HMR"]
        NodeServer["cd server && npm start<br/>Express on :3001"]
    end
    
    subgraph "Build Process"
        BuildFrontend["pnpm build<br/>Vite → dist/"]
        BuildServer["build-server.js<br/>esbuild → server-bundle.cjs"]
        TauriBuild["tauri build<br/>Platform bundler"]
    end
    
    subgraph "Windows Artifacts"
        WinExe["AIYOU.exe"]
        WinSidecar["aiyou-server.exe<br/>(node.exe copy)"]
        WinBundle["server-bundle.cjs"]
    end
    
    subgraph "macOS Artifacts"
        MacApp["AIYOU.app"]
        MacSidecar["aiyou-server<br/>(shell wrapper)"]
        MacBundle["server-bundle.cjs"]
    end
    
    DevServer -.dev mode.-> NodeServer
    
    BuildFrontend --> TauriBuild
    BuildServer --> TauriBuild
    
    TauriBuild --> WinExe
    TauriBuild --> MacApp
    
    WinExe --> WinSidecar
    WinSidecar --> WinBundle
    
    MacApp --> MacSidecar
    MacSidecar --> MacBundle
```

**Deployment characteristics:**

- **Self-contained**: No external dependencies after installation
- **Sidecar lifecycle**: Tauri spawns Node.js server on startup, polls `/api/health` endpoint
- **Platform-specific**: Windows uses Node.exe copy, macOS uses shell script wrapper
- **CI/CD**: GitHub Actions builds both platforms on version tag (`v*`) push

The sidecar server provides:
- API proxying to avoid CORS issues
- File upload to Tencent COS
- Request logging and error handling

For build system details, see [Build System and CI/CD](#6.1).

Sources: Diagram 4 from system context, [README.md:102-162]()

---

## Configuration Management

### Multi-Layer Configuration Schema

| Layer | Storage | Purpose | Examples |
|-------|---------|---------|----------|
| **API Keys** | LocalStorage | Service authentication | `GEMINI_API_KEY`, `YUNWU_API_KEY` |
| **Provider Settings** | LocalStorage | AI service config | `sora_storage_config`, `sora_models` |
| **User Preferences** | LocalStorage | Default models, grid layouts | `defaultModel_text`, `defaultModel_video` |
| **Project Data** | LocalStorage + Cloud | Workflows, node graphs | `workflows`, `nodes`, `connections` |
| **Media Cache** | IndexedDB | Generated images | Image blobs keyed by node ID |

**Configuration loading priority:**
1. Environment variables (`.env.local`)
2. LocalStorage user overrides
3. Hard-coded defaults in `services/modelConfig.ts`

**Event-driven updates:**
```typescript
// LLM provider configuration change
window.dispatchEvent(new CustomEvent('llmProviderUpdated'));
```

All configuration is accessible via Settings Panel (⚙️ icon) with real-time validation. Invalid API keys trigger the `ApiKeyPrompt` modal ([App.tsx:550-582]()).

For detailed configuration schemas, see [Configuration System](#7).

Sources: [App.tsx:230-240](), Diagram 5 from system context

---

## Performance Optimization Strategies

### Key Optimizations

1. **Component Lazy Loading**: Large modals loaded on-demand to reduce initial bundle size ([App.tsx:46-56]())
   ```typescript
   const VideoEditor = lazy(() => import('./components/VideoEditor'));
   ```

2. **Viewport Culling**: Only render nodes visible in current canvas view ([App.tsx:151-157]())
   ```typescript
   const visibleNodes = useViewportCulling(nodes, pan, scale, width, height);
   ```

3. **Node Query Optimization**: O(1) node lookups without prop drilling ([App.tsx:174]())
   ```typescript
   const nodeQuery = useRef(createNodeQuery(nodesRef));
   ```

4. **Debounced History**: Save undo snapshots at most once per second ([App.tsx:625-635]())

5. **RAF Throttling**: Mouse move events batched via `requestAnimationFrame` ([App.tsx:839-849]())

6. **IndexedDB Media Cache**: Generated images cached to avoid re-generation

**Bundle size:**
- Frontend: ~400KB gzipped (lazy chunks separate)
- Gemini service: ~36KB gzipped (lazy loaded)
- Server bundle: Single ~200KB CJS file

Sources: [App.tsx:149-157](), [App.tsx:625-645]()

---

## Error Handling & Resilience

### Multi-Layer Error Strategy

```mermaid
graph TD
    UserAction["User Action<br/>(Generate)"]
    Validation["Validation Layer<br/>nodeValidation.ts"]
    ServiceCall["AI Service Call<br/>geminiService.ts"]
    Fallback["Model Fallback<br/>ModelFallbackNotification"]
    ErrorState["Node Error State<br/>status: ERROR"]
    UserRetry["User Retry Action"]
    
    UserAction --> Validation
    Validation -->|Invalid| ErrorState
    Validation -->|Valid| ServiceCall
    ServiceCall -->|Quota Exceeded| Fallback
    ServiceCall -->|Error| ErrorState
    Fallback --> ServiceCall
    ErrorState --> UserRetry
    UserRetry --> ServiceCall
```

**Error handling layers:**

1. **Validation errors**: Prevent execution before API call
   - Missing required inputs
   - Circular dependencies
   - Invalid connection types

2. **API errors**: Graceful degradation
   - Missing API key → Show `ApiKeyPrompt` ([App.tsx:550-575]())
   - Quota exceeded → Auto-switch to fallback model
   - Network timeout → Retry with exponential backoff

3. **Task polling errors**: Video generation failures
   - Task too old (>10 min) → Mark as failed ([App.tsx:372-399]())
   - Task status = error → Display violation reason

4. **State recovery**: Page refresh restores in-progress tasks ([App.tsx:334-524]())

All errors surface to user via:
- Node error badge (red indicator)
- Toast notifications (`NotificationToast` component)
- Console logging with stack traces

Sources: [App.tsx:550-582](), [App.tsx:334-524]()

---

## Next Steps

This overview covers the fundamental architecture and components of AIYOU. For deeper exploration:

- **Setup Instructions**: [Getting Started](#1.1) - Install dependencies, configure API keys, run dev servers
- **Architectural Patterns**: [Architecture Overview](#1.2) - Detailed component diagrams and data flow
- **Node System Deep Dive**: [Node System](#2.1) - Dependency graph, execution queue, lifecycle
- **AI Integration**: [AI Service Integration](#4) - Provider patterns, prompt management, fallback logic
- **Development Guide**: [Development Guide](#8) - Extending nodes, adding providers, testing

For questions or contributions, see the [GitHub repository](https://github.com/yubowen123/AIYOU_open-ai-video-drama-generator).

Sources: [README.md:189-250]()

---

