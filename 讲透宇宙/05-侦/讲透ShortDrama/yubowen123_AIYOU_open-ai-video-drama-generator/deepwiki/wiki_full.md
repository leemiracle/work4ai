# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-desktop.yml
- README.md
- package.json
- scripts/build-server.js
- src-tauri/src/lib.rs
- src-tauri/tauri.conf.json
- utils/nodeHelpers.test.ts
- utils/nodeValidation.test.ts
- vitest.config.ts

</details>



This page guides you through installing AIYOU, configuring API credentials, starting the development environment, and creating your first node-based workflow. By the end, you will have a running instance of the platform and understand how to construct basic content generation pipelines.

For architectural details about how the system components interact, see [Architecture Overview](#1.2). For comprehensive information about individual node types, see [Node Types Reference](#3).

---

## Prerequisites

AIYOU requires the following dependencies installed on your development machine:

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| Node.js | 18+ | Runtime for frontend and sidecar server |
| pnpm | 10+ | Package manager (preferred over npm/yarn) |
| Rust | stable | Required for Tauri desktop application |
| Git | any | Version control |

**Sources:** [package.json:1-57](), [README.md:104-108]()

---

## Installation

### Clone the Repository

```bash
git clone https://github.com/yubowen123/AIYOU_open-ai-video-drama-generator.git
cd AIYOU_open-ai-video-drama-generator
```

### Install Dependencies

The project consists of two separate Node.js applications that must be installed independently:

```bash
# Install frontend dependencies (React + Vite + Tauri)
pnpm install

# Install backend dependencies (Express server)
cd server
pnpm install
cd ..
```

The frontend dependency installation includes [package.json:26-36]():
- `@google/genai` for Gemini API integration
- `react`, `react-dom` for UI
- `zustand` for state management
- `react-flow` (implied from architecture diagrams) for node-based canvas

The backend dependencies include Express and Tencent COS SDK for file storage.

**Installation Flow Diagram**

```mermaid
graph TB
    Clone["git clone repository"]
    RootInstall["pnpm install<br/>(root directory)"]
    ServerInstall["pnpm install<br/>(server/ directory)"]
    BuildServer["node scripts/build-server.js<br/>(optional for desktop build)"]
    
    Clone --> RootInstall
    RootInstall --> ServerInstall
    ServerInstall --> BuildServer
    
    RootInstall -.installs.-> FrontendDeps["@google/genai<br/>react<br/>zustand<br/>@tauri-apps/cli"]
    ServerInstall -.installs.-> ServerDeps["express<br/>tencent-cos-sdk<br/>multer"]
```

**Sources:** [README.md:111-126](), [package.json:26-36]()

---

## Configuration

AIYOU requires API credentials for AI service providers and cloud storage. Configuration is split between environment files and runtime UI settings.

### Environment Variables

Create `.env.local` in the root directory:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Create `server/.env` for backend configuration:

```env
OSS_BUCKET=your_tencent_cos_bucket_name
OSS_REGION=ap-guangzhou
OSS_SECRET_ID=your_tencent_secret_id
OSS_SECRET_KEY=your_tencent_secret_key
PORT=3001
```

### Obtaining API Keys

| Service | Configuration Key | Where to Obtain |
|---------|------------------|-----------------|
| Google Gemini | `GEMINI_API_KEY` | [Google AI Studio](https://ai.google.dev/) |
| Tencent COS | `OSS_SECRET_ID`, `OSS_SECRET_KEY` | [Tencent Cloud Console](https://console.cloud.tencent.com/cos) |

**Note:** The Gemini API key can also be configured at runtime through the Settings panel in the UI. The system stores this in `localStorage` under the key `GEMINI_API_KEY` [as indicated in the architecture diagrams].

### Runtime Configuration Storage

AIYOU stores configuration in browser `localStorage` with the following schema:

```typescript
// LLM Provider Configuration
GEMINI_API_KEY: string
LLM_API_PROVIDER: "gemini" | "yunwu" | "custom"
YUNWU_API_KEY: string
CUSTOM_API_KEY: string
CUSTOM_API_URL: string

// Video Provider Configuration
sora_storage_config: JSON string
sora_oss_config: JSON string
sora_models: JSON string

// User Preferences
default_models: JSON string
grid_configs: JSON string
```

These settings are accessible through the Settings panel after the application launches.

**Sources:** [README.md:130-144](), [Architecture Diagrams - Diagram 5]()

---

## Running the Development Environment

AIYOU requires two processes running concurrently: the Express backend server and the Vite frontend development server.

### Start the Backend Server

Open a terminal and start the Express server:

```bash
cd server
npm start
```

The server will start on port `3001` as configured in `server/.env`. You should see output indicating the server is listening.

### Start the Frontend Development Server

In a separate terminal, start the Vite development server:

```bash
npm run dev
# or
pnpm dev
```

This command executes the `dev` script defined in [package.json:16](), which runs `vite`. The Vite development server will start on port `5173` (default) and open a browser window.

### Access the Application

Navigate to `http://localhost:5173` in your browser. The application will display the Welcome Screen with a galaxy animation.

**Development Environment Architecture**

```mermaid
graph TB
    subgraph "Terminal 1: Backend"
        BackendCmd["npm start<br/>(in server/ directory)"]
        ExpressServer["Express Server<br/>localhost:3001"]
        HealthEndpoint["/api/health"]
    end
    
    subgraph "Terminal 2: Frontend"
        FrontendCmd["pnpm dev<br/>(in root directory)"]
        ViteServer["Vite Dev Server<br/>localhost:5173"]
        HMR["Hot Module Replacement"]
    end
    
    subgraph "Browser"
        App["React Application<br/>App Component"]
        WelcomeScreen["WelcomeScreen"]
    end
    
    BackendCmd --> ExpressServer
    ExpressServer --> HealthEndpoint
    
    FrontendCmd --> ViteServer
    ViteServer --> HMR
    ViteServer --> App
    App --> WelcomeScreen
    
    App -.API requests.-> ExpressServer
```

**Sources:** [README.md:146-162](), [package.json:16](), [src-tauri/tauri.conf.json:8]()

---

## Creating Your First Workflow

Once the application is running, you can create a simple content generation workflow using the node-based canvas.

### Understanding the Node Canvas

The main interface displays a canvas powered by React Flow. You can:
- **Add nodes** via the sidebar dock (left side)
- **Connect nodes** by dragging from output ports to input ports
- **Execute nodes** via context menus (right-click on node)
- **View results** directly in node components

### Basic Workflow Example: Text-to-Image Generation

This example demonstrates the minimal workflow to generate an image from a text prompt:

```mermaid
graph LR
    PromptInput["PROMPT_INPUT<br/>NodeType.PROMPT_INPUT"]
    ImageGen["IMAGE_GENERATOR<br/>NodeType.IMAGE_GENERATOR"]
    
    PromptInput -->|"outputs text prompt"| ImageGen
```

**Step-by-Step Instructions:**

1. **Add a PROMPT_INPUT node**
   - Open the sidebar (left panel)
   - Click "Add Node" or equivalent
   - Select "创意描述" (Prompt Input)
   - The node appears on the canvas at coordinates determined by `findNearestFreePosition()`

2. **Configure the prompt**
   - Click on the PROMPT_INPUT node
   - Enter your text in the prompt field, e.g., "A serene mountain landscape at sunset"

3. **Add an IMAGE_GENERATOR node**
   - Open the sidebar again
   - Select "文字生图" (Text to Image)
   - The node appears on the canvas

4. **Connect the nodes**
   - Drag from the output port of PROMPT_INPUT
   - Drop on the input port of IMAGE_GENERATOR
   - The system validates the connection using `validateConnection()` from [utils/nodeValidation.test.ts:31-37]()

5. **Execute the workflow**
   - Right-click the IMAGE_GENERATOR node
   - Select "Generate" or equivalent action
   - The node status changes from `NodeStatus.IDLE` to `NodeStatus.LOADING`
   - Upon completion, the generated image displays in the node

### Node Connection Validation

The system enforces strict connection rules via `NODE_DEPENDENCY_RULES`. For example:

| From Node Type | To Node Type | Valid? | Reason |
|---------------|--------------|--------|---------|
| `PROMPT_INPUT` | `IMAGE_GENERATOR` | ✓ | Prompt provides text input |
| `PROMPT_INPUT` | `VIDEO_GENERATOR` | ✓ | Prompt provides text input |
| `AUDIO_GENERATOR` | `IMAGE_GENERATOR` | ✗ | Audio cannot be input to image gen |
| `IMAGE_GENERATOR` | `PROMPT_INPUT` | ✗ | Would create circular dependency |

The validation logic is implemented in `validateConnection()` which checks:
- Type compatibility via `canConnectNodeTypes()`
- Circular dependency detection
- Duplicate connection prevention
- Max input constraints

**Sources:** [utils/nodeValidation.test.ts:1-221](), [Architecture Diagrams - Diagram 2]()

---

## Understanding What's Running

### Development Mode

In development mode (`pnpm dev`), you have:

| Process | Port | Purpose | Configuration |
|---------|------|---------|---------------|
| Vite Dev Server | 5173 | Serves React frontend with HMR | [src-tauri/tauri.conf.json:8]() |
| Express Server | 3001 | API proxy, file uploads, health checks | `server/.env` PORT variable |

The frontend makes requests to the backend at `http://localhost:3001/api/*`.

### Production Mode (Tauri Desktop App)

When building for production using `pnpm tauri build`, the architecture changes significantly:

**Production Runtime Architecture**

```mermaid
graph TB
    TauriApp["Tauri Application<br/>AIYOU.exe / AIYOU.app"]
    TauriWebview["Webview<br/>(loads dist/index.html)"]
    RustBackend["Rust Backend<br/>src-tauri/src/lib.rs"]
    
    SidecarProcess["Sidecar Process<br/>aiyou-server"]
    NodeRuntime["Node.js Runtime"]
    ServerBundle["server-bundle.cjs<br/>(Express app)"]
    
    HealthCheck["Health Check Loop<br/>check_server_health()"]
    HealthEndpoint["http://localhost:3001/api/health"]
    
    TauriApp --> TauriWebview
    TauriApp --> RustBackend
    
    RustBackend -->|"spawns via shell plugin"| SidecarProcess
    SidecarProcess --> NodeRuntime
    NodeRuntime -->|"executes"| ServerBundle
    
    RustBackend -->|"polls 60x every 500ms"| HealthCheck
    HealthCheck -->|"HTTP GET"| HealthEndpoint
    ServerBundle -->|"responds to"| HealthEndpoint
```

The Rust code in [src-tauri/src/lib.rs:34-117]() handles:
- Spawning the sidecar server process
- Setting environment variables (`NODE_PATH`, `DB_CLIENT`)
- Polling `http://localhost:3001/api/health` up to 60 times
- Logging server output to console

The sidecar executable is created by [scripts/build-server.js:1-153]():
- On Windows: copies `node.exe` as `aiyou-server-{target}.exe`
- On macOS/Linux: creates shell script wrapper `aiyou-server-{target}`
- Bundles Express server into single `server-bundle.cjs` file using esbuild

**Sources:** [src-tauri/src/lib.rs:1-125](), [scripts/build-server.js:1-153](), [src-tauri/tauri.conf.json:39-43]()

---

## Next Steps

After completing this guide, you should have:
- ✓ AIYOU running locally in development mode
- ✓ API keys configured
- ✓ Created a basic text-to-image workflow
- ✓ Understanding of the two-process architecture

To continue learning:
- **Explore node types**: See [Node Types Reference](#3) for detailed documentation of all 18+ node types
- **Build complex workflows**: Learn about script generation, character design, and video workflows in [Core Concepts](#2)
- **Configure AI providers**: See [LLM Provider Configuration](#7.1) and [Video Provider Configuration](#7.2)
- **Build for production**: See [Build System and CI/CD](#6.1) for desktop app packaging

**Sources:** [README.md:1-297](), [Architecture Diagrams - All]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-desktop.yml
- App.tsx
- components/Node.tsx
- scripts/build-server.js
- src-tauri/src/lib.rs
- src-tauri/tauri.conf.json
- types.ts

</details>



## Purpose and Scope

This document provides a high-level architectural view of the AIYOU platform, covering the structure of the desktop application, the organization of frontend and backend layers, the node-based workflow engine, state management patterns, and service integration architecture. It serves as a technical map of how the major subsystems interact and where key responsibilities are located in the codebase.

For detailed information about specific node types and their functionality, see [Node Types Reference](#3). For state management implementation details, see [State Management](#2.2). For desktop packaging and distribution, see [Desktop Application](#6).

---

## System Overview

AIYOU is a **Tauri-based desktop application** that wraps a React frontend with a Node.js Express backend running as a sidecar process. The architecture follows a multi-layered design:

**System Architecture Diagram**

```mermaid
graph TB
    subgraph Desktop["Desktop Application Layer"]
        TauriRuntime["Tauri Runtime<br/>(lib.rs)"]
        SidecarProcess["Node.js Sidecar<br/>(server-bundle.cjs)"]
    end
    
    subgraph Frontend["Frontend Application Layer"]
        AppComponent["App Component<br/>(App.tsx)"]
        ReactFlow["Canvas System<br/>(React Flow)"]
        NodeComponents["Node Components<br/>(components/nodes/)"]
        LazyModals["Lazy-Loaded Modals<br/>(VideoEditor, ImageCropper, etc)"]
    end
    
    subgraph CoreSystems["Core Systems Layer"]
        NodeSystem["Node System<br/>(types.ts: NodeType enum)"]
        StateStores["Zustand Stores<br/>(stores/)"]
        ValidationEngine["Validation Engine<br/>(nodeValidation.ts)"]
        HistoryManager["History Manager<br/>(useHistory hook)"]
    end
    
    subgraph Services["AI Service Layer"]
        GeminiService["geminiService.ts<br/>(lazy-loaded)"]
        SoraService["soraService.ts<br/>(task polling)"]
        CharacterHandler["characterActionHandler.ts<br/>(profile/expression/view)"]
        VideoProviders["Video Provider Registry<br/>(Kling/Luma/Veo)"]
    end
    
    subgraph External["External APIs"]
        GeminiAPI["Google Gemini API"]
        VideoAPIs["Video Gen APIs<br/>(Yunwu/Sutu/Yijiapi)"]
        TencentCOS["Tencent COS Storage"]
        LocalStorage["Browser LocalStorage"]
    end
    
    TauriRuntime --> SidecarProcess
    TauriRuntime --> AppComponent
    
    AppComponent --> ReactFlow
    AppComponent --> LazyModals
    ReactFlow --> NodeComponents
    
    NodeComponents --> NodeSystem
    NodeSystem --> ValidationEngine
    NodeSystem --> StateStores
    StateStores --> HistoryManager
    
    NodeComponents --> GeminiService
    NodeComponents --> SoraService
    NodeComponents --> CharacterHandler
    NodeComponents --> VideoProviders
    
    GeminiService --> GeminiAPI
    SoraService --> VideoAPIs
    VideoProviders --> VideoAPIs
    StateStores --> LocalStorage
    
    SidecarProcess -.proxy.-> VideoAPIs
    SidecarProcess -.proxy.-> TencentCOS
```

**Sources**: [App.tsx:1-96](), [types.ts:1-637](), [src-tauri/src/lib.rs:1-125]()

---

## Desktop Application Architecture

The desktop application uses **Tauri** (Rust backend + webview frontend) with a **Node.js sidecar** pattern for backend operations.

**Tauri Sidecar Lifecycle**

```mermaid
sequenceDiagram
    participant User
    participant TauriApp["Tauri App<br/>(lib.rs)"]
    participant Sidecar["Node.js Sidecar<br/>(aiyou-server)"]
    participant Frontend["React Frontend<br/>(localhost:5173)"]
    participant HealthCheck["Health Endpoint<br/>(/api/health)"]
    
    User->>TauriApp: Launch Application
    TauriApp->>TauriApp: setup() function
    TauriApp->>Sidecar: spawn sidecar process<br/>(shell.sidecar)
    
    Note over TauriApp,Sidecar: Windows: node.exe copy + server-bundle.cjs arg<br/>macOS/Linux: shell script wrapper
    
    Sidecar->>Sidecar: Load server-bundle.cjs<br/>(Express app)
    Sidecar->>Sidecar: Initialize SQLite DB
    Sidecar->>Sidecar: Listen on port 3001
    
    loop Health Check (60 attempts, 500ms interval)
        TauriApp->>HealthCheck: GET /api/health
        HealthCheck-->>TauriApp: 200 OK or timeout
    end
    
    TauriApp->>Frontend: Load webview (dist/index.html)
    Frontend->>Frontend: Initialize React App
    Frontend->>HealthCheck: Verify backend connectivity
    HealthCheck-->>Frontend: Backend ready
    Frontend->>User: Application ready
```

**Key Components:**

| Component | File | Responsibility |
|-----------|------|----------------|
| Tauri Runtime | [src-tauri/src/lib.rs:24-124]() | Spawns sidecar, manages webview, provides shell plugin |
| Sidecar Configuration | [src-tauri/tauri.conf.json:39-63]() | Defines external binary, resources, and shell scope |
| Build Script | [scripts/build-server.js:1-154]() | Bundles Express server with esbuild, creates platform-specific sidecars |
| Server Bundle | `src-tauri/binaries/server-bundle.cjs` | Bundled Express app with all dependencies |
| Native Modules | `src-tauri/binaries/node_modules/better-sqlite3/` | Platform-specific native addon for SQLite |

**Platform-Specific Sidecar Implementation:**

- **Windows**: The sidecar is a **copy of node.exe** ([build-server.js:118-121]()). Tauri passes `server-bundle.cjs` as an argument ([lib.rs:51-55]()).
- **macOS/Linux**: The sidecar is a **shell script wrapper** ([build-server.js:126-143]()) that resolves the bundle path and executes `node server-bundle.cjs`.

**Sources**: [src-tauri/src/lib.rs:24-124](), [scripts/build-server.js:1-154](), [src-tauri/tauri.conf.json:39-63]()

---

## Frontend Application Architecture

The frontend is a **React application** built with Vite, using **React Flow** for the node-based canvas interface.

**Component Hierarchy**

```mermaid
graph TB
    App["App Component<br/>(App.tsx:96)"]
    
    subgraph Canvas["Canvas Layer"]
        WelcomeScreen["WelcomeScreen<br/>(lazy animation)"]
        CanvasView["Canvas Container<br/>(canvasRef)"]
        ConnectionLayer["MemoizedConnectionLayer<br/>(connection rendering)"]
        ContextMenu["CanvasContextMenu<br/>(right-click actions)"]
    end
    
    subgraph Nodes["Node Layer"]
        VisibleNodes["visibleNodes<br/>(viewport culling)"]
        NodeComponent["Node Component<br/>(components/nodes/index.tsx)"]
        NodeTypes["18+ Node Type Components<br/>(PromptInputNode, ScriptPlannerNode, etc)"]
    end
    
    subgraph Modals["Modal Layer (Lazy-Loaded)"]
        VideoEditor["VideoEditor<br/>(lazy import)"]
        ImageCropper["ImageCropper<br/>(lazy import)"]
        SketchEditor["SketchEditor<br/>(lazy import)"]
        CharacterLibrary["CharacterLibrary<br/>(lazy import)"]
        SettingsPanel["SettingsPanel<br/>(lazy import)"]
    end
    
    subgraph Sidebar["Sidebar Layer"]
        SidebarDock["SidebarDock<br/>(add/history/workflows)"]
        AssistantPanel["AssistantPanel<br/>(lazy import)"]
    end
    
    App --> WelcomeScreen
    App --> CanvasView
    App --> SidebarDock
    
    CanvasView --> ConnectionLayer
    CanvasView --> ContextMenu
    CanvasView --> VisibleNodes
    
    VisibleNodes --> NodeComponent
    NodeComponent --> NodeTypes
    
    App --> VideoEditor
    App --> ImageCropper
    App --> SketchEditor
    App --> CharacterLibrary
    App --> SettingsPanel
    App --> AssistantPanel
```

**Lazy Loading Strategy:**

Large UI components are lazy-loaded to reduce initial bundle size ([App.tsx:46-56]()):
- `VideoEditor`: ~200KB (video editing interface)
- `ImageCropper`: ~150KB (image cropping and frame extraction)
- `SketchEditor`: ~180KB (sketch-to-video canvas)
- `CharacterLibrary`: ~120KB (character management)
- `SettingsPanel`: ~80KB (configuration UI)

**Viewport Culling:**

The canvas uses viewport culling to render only visible nodes ([App.tsx:151-157]()):

```typescript
const visibleNodes = useViewportCulling(
  nodes,
  canvas.pan,
  canvas.scale,
  windowSize.width,
  windowSize.height
);
```

This dramatically improves performance for large workflows (100+ nodes).

**Sources**: [App.tsx:46-157](), [components/Node.tsx:1-12]()

---

## Core Systems Architecture

The core systems layer consists of the **node system**, **state management**, **validation engine**, and **workflow execution**.

**Node System Architecture**

```mermaid
graph TB
    subgraph NodeTypes["Node Type Enumeration"]
        NodeTypeEnum["NodeType enum<br/>(types.ts:32-53)"]
        PROMPT_INPUT["PROMPT_INPUT"]
        SCRIPT_PLANNER["SCRIPT_PLANNER"]
        SCRIPT_EPISODE["SCRIPT_EPISODE"]
        CHARACTER_NODE["CHARACTER_NODE"]
        STORYBOARD_IMAGE["STORYBOARD_IMAGE"]
        STORYBOARD_SPLITTER["STORYBOARD_SPLITTER"]
        SORA_VIDEO_GENERATOR["SORA_VIDEO_GENERATOR"]
        SORA_VIDEO_CHILD["SORA_VIDEO_CHILD"]
        STORYBOARD_VIDEO_GENERATOR["STORYBOARD_VIDEO_GENERATOR"]
        VIDEO_EDITOR["VIDEO_EDITOR"]
    end
    
    subgraph DataModel["Node Data Model"]
        AppNode["AppNode interface<br/>(types.ts:198-392)"]
        NodeData["data: object<br/>(varies by node type)"]
        NodeInputs["inputs: string[]<br/>(connected node IDs)"]
        NodeStatus["status: NodeStatus<br/>(IDLE/WORKING/SUCCESS/ERROR)"]
    end
    
    subgraph Validation["Validation System"]
        ValidationRules["NODE_DEPENDENCY_RULES<br/>(nodeValidation.ts)"]
        validateConnection["validateConnection()<br/>(checks connection validity)"]
        canExecuteNode["canExecuteNode()<br/>(checks if ready to run)"]
    end
    
    subgraph Execution["Execution System"]
        NodeActions["useNodeActions hook<br/>(handlers/useNodeActions.tsx)"]
        ActionHandlers["Node-specific handlers<br/>(scriptActionHandler, characterActionHandler, etc)"]
        ProgressTracking["Progress tracking<br/>(status/progress/error updates)"]
    end
    
    NodeTypeEnum --> AppNode
    AppNode --> NodeData
    AppNode --> NodeInputs
    AppNode --> NodeStatus
    
    AppNode --> ValidationRules
    ValidationRules --> validateConnection
    ValidationRules --> canExecuteNode
    
    canExecuteNode --> NodeActions
    NodeActions --> ActionHandlers
    ActionHandlers --> ProgressTracking
```

**Node Type Registry:**

All 18+ node types are defined in the `NodeType` enum ([types.ts:32-53]()):

| Category | Node Types |
|----------|-----------|
| **Input** | PROMPT_INPUT, VIDEO_ANALYZER, IMAGE_EDITOR |
| **Script** | SCRIPT_PLANNER, SCRIPT_EPISODE, DRAMA_ANALYZER, DRAMA_REFINED |
| **Character** | CHARACTER_NODE, STYLE_PRESET |
| **Storyboard** | STORYBOARD_GENERATOR, STORYBOARD_IMAGE, STORYBOARD_SPLITTER |
| **Video** | SORA_VIDEO_GENERATOR, SORA_VIDEO_CHILD, STORYBOARD_VIDEO_GENERATOR, STORYBOARD_VIDEO_CHILD, VIDEO_EDITOR |
| **Legacy** | VIDEO_GENERATOR, AUDIO_GENERATOR |

**Node Data Structure:**

Each node follows the `AppNode` interface ([types.ts:198-392]()):

```typescript
interface AppNode {
  id: string;
  type: NodeType;
  x: number;
  y: number;
  width?: number;
  height?: number;
  title: string;
  status: NodeStatus;
  data: { /* type-specific fields */ };
  inputs: string[]; // Connected input node IDs
}
```

**Sources**: [types.ts:32-392](), [App.tsx:664-730]()

---

## State Management Architecture

The application uses **Zustand** for state management with multiple stores for separation of concerns.

**State Store Architecture**

```mermaid
graph TB
    subgraph UIStore["useUIStore<br/>(stores/ui.store.ts)"]
        ModalStates["Modal visibility states<br/>(isVideoEditorOpen, isSettingsOpen, etc)"]
        PanelStates["Panel states<br/>(isChatOpen, isCharacterLibraryOpen)"]
        ContextMenuState["Context menu state<br/>(contextMenu, contextMenuTarget)"]
        ExpandedMedia["Expanded media state<br/>(expandedMedia)"]
    end
    
    subgraph EditorStore["useEditorStore<br/>(stores/editor.store.ts)"]
        NodesArray["nodes: AppNode[]<br/>(canvas node graph)"]
        ConnectionsArray["connections: Connection[]<br/>(node connections)"]
        GroupsArray["groups: Group[]<br/>(node grouping)"]
        WorkflowsArray["workflows: Workflow[]<br/>(saved projects)"]
        SelectionState["Selection state<br/>(selectedNodeIds, selectedGroupId)"]
        DragState["Drag state<br/>(draggingNodeId, connectionStart)"]
    end
    
    subgraph NotificationStore["useNotificationStore"]
        ToastMessages["Toast messages<br/>(success/error/info)"]
        ModelFallback["Model fallback alerts<br/>(when API fails)"]
    end
    
    subgraph LocalStorage["Browser LocalStorage"]
        LLMConfig["GEMINI_API_KEY<br/>LLM_API_PROVIDER<br/>YUNWU_API_KEY"]
        SoraConfig["sora_storage_config<br/>sora_oss_config"]
        WorkflowData["workflows<br/>assetHistory"]
    end
    
    subgraph SyncMiddleware["Sync Middleware<br/>(services/syncMiddleware.ts)"]
        BackendDB["Backend SQLite DB<br/>(via Express API)"]
        SyncLogic["initSync()<br/>setSyncProjectId()<br/>setOnlineStatus()"]
    end
    
    UIStore -.persist.-> LocalStorage
    EditorStore -.persist.-> LocalStorage
    EditorStore --> SyncLogic
    SyncLogic -.sync.-> BackendDB
```

**Store Responsibilities:**

| Store | File | Purpose | Key State |
|-------|------|---------|-----------|
| **UIStore** | `stores/ui.store.ts` | Ephemeral UI state (modals, panels, context menus) | `isVideoEditorOpen`, `contextMenu`, `expandedMedia` |
| **EditorStore** | `stores/editor.store.ts` | Canonical node graph, workflows, selection | `nodes`, `connections`, `groups`, `workflows` |
| **NotificationStore** | `stores/notification.store.ts` | User feedback (toasts, alerts) | Toast queue, model fallback notifications |

**Persistence Strategy:**

- **LocalStorage**: User preferences, API keys, workflows ([App.tsx:241-312]())
- **IndexedDB**: Image cache (disabled for videos to avoid main thread blocking)
- **Backend DB**: Optional cloud sync via sync middleware ([App.tsx:40-41]())

**Sources**: [App.tsx:106-147](), [App.tsx:241-312]()

---

## AI Service Integration Architecture

The platform integrates with multiple AI services through a **provider abstraction layer**.

**Service Layer Architecture**

```mermaid
graph TB
    subgraph ServiceLayer["Service Layer (Lazy-Loaded)"]
        geminiService["geminiService.ts<br/>(~36KB gzip)"]
        soraService["soraService.ts<br/>(task polling)"]
        videoGenerationService["videoGenerationService.ts<br/>(multi-provider)"]
        characterActionHandler["characterActionHandler.ts<br/>(character pipeline)"]
    end
    
    subgraph ProviderManagement["Provider Management"]
        LLMProviderManager["LLM Provider Manager<br/>(gemini/yunwu/custom)"]
        SoraProviderRegistry["Sora Provider Registry<br/>(5 providers)"]
        VideoProviderRegistry["Video Provider Registry<br/>(Kling/Luma/Veo)"]
    end
    
    subgraph BackendProxy["Backend Proxy<br/>(server/index.js)"]
        YunwuProxy["/api/yunwu/*<br/>(proxy to yunwu.ai)"]
        SutuProxy["/api/sutu/*<br/>(proxy to wuyinkeji.com)"]
        KlingProxy["/api/kling/*<br/>(proxy to klingai.com)"]
        OSSProxy["/api/upload-oss<br/>(Tencent COS upload)"]
    end
    
    subgraph ExternalAPIs["External APIs"]
        GeminiAPI["Google Gemini API<br/>(gemini-2.0-flash-exp)"]
        YunwuAPI["Yunwu API<br/>(yunwu.ai/v1/*)"]
        SutuAPI["Sutu API<br/>(api.wuyinkeji.com/*)"]
        KlingAPI["Kling AI API<br/>(api.klingai.com/*)"]
        TencentCOS["Tencent COS<br/>(cos.ap-*.myqcloud.com)"]
    end
    
    geminiService --> LLMProviderManager
    soraService --> SoraProviderRegistry
    videoGenerationService --> VideoProviderRegistry
    
    LLMProviderManager -->|direct| GeminiAPI
    LLMProviderManager -->|proxy| YunwuProxy
    
    SoraProviderRegistry --> YunwuProxy
    SoraProviderRegistry --> SutuProxy
    VideoProviderRegistry --> KlingProxy
    
    YunwuProxy --> YunwuAPI
    SutuProxy --> SutuAPI
    KlingProxy --> KlingAPI
    OSSProxy --> TencentCOS
```

**Service Loading Strategy:**

AI services are **lazy-loaded** to reduce initial bundle size ([App.tsx:18-19]()):

```typescript
// geminiService.ts is ~107KB raw, ~36KB gzip
// Loaded on first use to reduce initial page load time
import { getUserPriority, ModelCategory, getDefaultModel } from './services/modelConfig';
```

**Provider Abstraction:**

Each service type supports multiple providers:

| Service | Providers | Configuration |
|---------|-----------|---------------|
| **LLM/Image** | Gemini (direct), Yunwu (proxy), Custom API | `LLM_API_PROVIDER` in LocalStorage |
| **Sora Video** | Sutu, Yunwu, Dayuapi, Kie, Yijiapi | `sora_storage_config.provider` in LocalStorage |
| **Video Gen** | Kling, Luma, Veo, Runway, Minimax | Platform/model selection in node config |

**Backend Proxy Benefits:**

1. **API Key Security**: Keys stored server-side, not exposed to frontend
2. **CORS Handling**: Proxy adds required headers
3. **Request Logging**: Centralized logging for debugging
4. **Rate Limiting**: Can implement rate limiting at proxy layer

**Sources**: [App.tsx:18-22](), [types.ts:14-30](), [types.ts:505-546]()

---

## Data Flow and Communication Patterns

**Node Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant Canvas["Canvas<br/>(App.tsx)"]
    participant NodeActions["useNodeActions<br/>(handlers/useNodeActions.tsx)"]
    participant Validation["nodeValidation.ts"]
    participant ActionHandler["Node-specific handler<br/>(e.g., scriptActionHandler)"]
    participant Service["AI Service<br/>(e.g., geminiService)"]
    participant EditorStore["useEditorStore"]
    participant SyncMiddleware["syncMiddleware"]
    participant Backend["Express Backend<br/>(port 3001)"]
    
    User->>Canvas: Click "Generate" on node
    Canvas->>NodeActions: handleNodeAction(nodeId, 'GENERATE')
    NodeActions->>Validation: canExecuteNode(node)
    
    alt Node dependencies satisfied
        Validation-->>NodeActions: true
        NodeActions->>EditorStore: Update node status to WORKING
        NodeActions->>ActionHandler: Execute generation logic
        ActionHandler->>Service: API call (e.g., generateScriptPlanner)
        
        loop Progress updates
            Service->>EditorStore: Update node.data.progress
        end
        
        Service-->>ActionHandler: Generation result
        ActionHandler->>EditorStore: Update node with result data
        EditorStore->>SyncMiddleware: Trigger sync
        SyncMiddleware->>Backend: POST /api/nodes/update
        Backend-->>SyncMiddleware: Success
        EditorStore->>Canvas: Re-render node
        Canvas->>User: Display result
    else Dependencies not satisfied
        Validation-->>NodeActions: false
        NodeActions->>User: Show error notification
    end
```

**Sources**: [App.tsx:656-662]()

---

## Build and Deployment Architecture

The platform uses a **GitHub Actions CI/CD pipeline** for automated builds and releases.

**Build Pipeline**

```mermaid
graph TB
    subgraph Development["Development Environment"]
        ViteDev["Vite Dev Server<br/>(localhost:5173)"]
        ServerDev["Node Server<br/>(localhost:3001)"]
        HMR["Hot Module Replacement"]
    end
    
    subgraph BuildProcess["Build Process"]
        BuildFrontend["pnpm build<br/>(Vite → dist/)"]
        BuildServer["build-server.js<br/>(esbuild → server-bundle.cjs)"]
        BuildTauri["tauri build<br/>(Rust + Assets)"]
    end
    
    subgraph WindowsBundle["Windows Bundle"]
        WinExe["AIYOU.exe<br/>(Tauri app)"]
        WinSidecar["aiyou-server-*.exe<br/>(node.exe copy)"]
        WinBundle["server-bundle.cjs<br/>(Express app)"]
        WinNativeModules["binaries/node_modules/<br/>better-sqlite3/"]
    end
    
    subgraph MacOSBundle["macOS Bundle"]
        MacApp["AIYOU.app"]
        MacSidecar["aiyou-server<br/>(shell script)"]
        MacBundle["Resources/binaries/<br/>server-bundle.cjs"]
        MacNativeModules["Resources/binaries/<br/>node_modules/"]
    end
    
    subgraph CICD["CI/CD Pipeline"]
        GitTag["Git Tag Push<br/>(v*)"]
        WinJob["build-windows Job<br/>(GitHub Actions)"]
        MacJob["build-macos Job<br/>(GitHub Actions)"]
        Release["GitHub Release<br/>(draft)"]
    end
    
    ViteDev --> HMR
    ServerDev --> ViteDev
    
    BuildFrontend --> BuildTauri
    BuildServer --> BuildTauri
    
    BuildTauri --> WinExe
    BuildTauri --> MacApp
    
    WinExe --> WinSidecar
    WinSidecar --> WinBundle
    WinBundle --> WinNativeModules
    
    MacApp --> MacSidecar
    MacSidecar --> MacBundle
    MacBundle --> MacNativeModules
    
    GitTag --> WinJob
    GitTag --> MacJob
    WinJob --> Release
    MacJob --> Release
```

**Build Script Details:**

The `build-server.js` script ([scripts/build-server.js:1-154]()):

1. **Bundles Express server** with esbuild into `server-bundle.cjs` ([build-server.js:53-74]())
2. **Copies native modules** (better-sqlite3) to `binaries/node_modules/` ([build-server.js:79-89]())
3. **Creates platform-specific sidecars**:
   - Windows: Copy of node.exe ([build-server.js:118-121]())
   - macOS/Linux: Shell script wrapper ([build-server.js:126-143]())

**CI/CD Workflow:**

The GitHub Actions workflow ([.github/workflows/build-desktop.yml:1-134]()):

1. **Triggers**: On `v*` tag push or manual workflow dispatch
2. **Windows Job**: Builds NSIS installer on `windows-latest` runner
3. **macOS Job**: Builds universal DMG on `macos-latest` runner (ARM64 + x86_64)
4. **Release**: Creates draft GitHub release with installers attached

**Sources**: [scripts/build-server.js:1-154](), [.github/workflows/build-desktop.yml:1-134](), [src-tauri/tauri.conf.json:1-65]()

---

## Key Architecture Patterns

**Pattern Summary:**

| Pattern | Implementation | Benefit |
|---------|---------------|---------|
| **Lazy Loading** | Dynamic imports for large components ([App.tsx:46-56]()) | Reduces initial bundle size from ~2MB to ~500KB |
| **Viewport Culling** | Only render visible nodes ([App.tsx:151-157]()) | Handles 100+ node workflows without lag |
| **Provider Abstraction** | Swappable AI service backends ([types.ts:14-30]()) | Easy to add new AI providers without code changes |
| **Sidecar Pattern** | Express server bundled with Tauri app ([lib.rs:34-117]()) | Local-first operation, no external server dependency |
| **Local-First with Sync** | LocalStorage + optional cloud sync ([App.tsx:241-312]()) | Works offline, syncs when online |
| **Node Query Optimization** | O(1) node lookups via ref ([App.tsx:174]()) | Prevents full node array traversal on every render |

**Sources**: [App.tsx:46-174](), [types.ts:14-30](), [src-tauri/src/lib.rs:34-117]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Node.tsx
- types.ts

</details>



This page introduces the fundamental concepts and architectural patterns that underpin the AIYOU platform. Understanding these core abstractions is essential for working with any part of the system, as they form the foundation for the node-based workflow engine, state management, and AI service integration.

For detailed information about specific subsystems, see:
- Node system architecture and execution: [Node System](#2.1)
- State management with Zustand stores: [State Management](#2.2)  
- Complete type definitions: [Type System](#2.3)

---

## The Node-Based Paradigm

AIYOU is built around a **node-based workflow system** where content generation pipelines are constructed by connecting specialized nodes in a directed acyclic graph (DAG). Each node represents a discrete operation—from prompt input to video generation—and nodes communicate by passing data through typed connections.

**Core Node Structure:**

```typescript
interface AppNode {
  id: string;
  type: NodeType;           // One of 18+ predefined types
  x: number; y: number;     // Canvas position
  width?: number; height?: number;
  title: string;
  status: NodeStatus;       // IDLE | WORKING | SUCCESS | ERROR
  data: { /* node-specific data */ };
  inputs: string[];         // IDs of connected upstream nodes
}
```

This architecture enables:
- **Composability**: Complex workflows built from simple, reusable nodes
- **Visual Programming**: Users construct pipelines on a canvas without writing code
- **Dependency Tracking**: Automatic resolution of node execution order
- **Incremental Execution**: Only re-execute nodes affected by changes

Sources: [types.ts:198-392]()

---

## Node Type Hierarchy

The platform provides 18+ specialized node types organized into five functional categories:

| Category | Node Types | Purpose |
|----------|-----------|---------|
| **Input/Analysis** | `PROMPT_INPUT`, `VIDEO_ANALYZER`, `IMAGE_EDITOR`, `DRAMA_ANALYZER` | Bring content into workflows and analyze existing media |
| **Script Generation** | `SCRIPT_PLANNER`, `SCRIPT_EPISODE`, `DRAMA_REFINED` | Create narrative structure and episode breakdowns |
| **Character Design** | `CHARACTER_NODE`, `STYLE_PRESET` | Generate character profiles, expression sheets, 3-view references |
| **Storyboard** | `STORYBOARD_GENERATOR`, `STORYBOARD_IMAGE`, `STORYBOARD_SPLITTER` | Plan shots, generate storyboard grids, extract individual panels |
| **Video Generation** | `SORA_VIDEO_GENERATOR`, `STORYBOARD_VIDEO_GENERATOR`, `VIDEO_EDITOR`, child nodes | Produce final video content using AI services |

### Node Type Enumeration

```typescript
enum NodeType {
  // Input & Analysis
  PROMPT_INPUT = 'PROMPT_INPUT',
  VIDEO_ANALYZER = 'VIDEO_ANALYZER',
  IMAGE_EDITOR = 'IMAGE_EDITOR',
  DRAMA_ANALYZER = 'DRAMA_ANALYZER',
  
  // Script
  SCRIPT_PLANNER = 'SCRIPT_PLANNER',
  SCRIPT_EPISODE = 'SCRIPT_EPISODE',
  DRAMA_REFINED = 'DRAMA_REFINED',
  
  // Character
  CHARACTER_NODE = 'CHARACTER_NODE',
  STYLE_PRESET = 'STYLE_PRESET',
  
  // Storyboard
  STORYBOARD_GENERATOR = 'STORYBOARD_GENERATOR',
  STORYBOARD_IMAGE = 'STORYBOARD_IMAGE',
  STORYBOARD_SPLITTER = 'STORYBOARD_SPLITTER',
  
  // Video
  SORA_VIDEO_GENERATOR = 'SORA_VIDEO_GENERATOR',
  SORA_VIDEO_CHILD = 'SORA_VIDEO_CHILD',
  STORYBOARD_VIDEO_GENERATOR = 'STORYBOARD_VIDEO_GENERATOR',
  STORYBOARD_VIDEO_CHILD = 'STORYBOARD_VIDEO_CHILD',
  VIDEO_EDITOR = 'VIDEO_EDITOR',
}
```

Sources: [types.ts:32-53]()

---

## Connections and Data Flow

### Connection Structure

Nodes are linked through a simple connection model:

```typescript
interface Connection {
  id?: string;
  from: string;  // Source node ID
  to: string;    // Target node ID
}
```

Each `AppNode` maintains an `inputs` array containing IDs of nodes it connects from. This redundant storage pattern enables O(1) lookups for upstream dependencies without traversing the connection graph.

**Data Flow Direction:**

```mermaid
graph LR
    ScriptPlanner["SCRIPT_PLANNER<br/>(upstream source)"]
    ScriptEpisode["SCRIPT_EPISODE<br/>(downstream target)"]
    
    ScriptPlanner -->|"connection: {from: script-1, to: episode-1}"| ScriptEpisode
    
    note1["ScriptEpisode.inputs = ['script-1']"]
    ScriptEpisode -.->|"stores reference"| note1
```

### Input Order and Multi-Input Nodes

Some nodes accept multiple inputs with specific ordering requirements. The `inputs` array preserves connection order, and nodes like `STORYBOARD_VIDEO_GENERATOR` use `data.sortedInputIds` for explicit reordering:

```typescript
// Character references must be ordered consistently
node.data.sortedInputIds = ['char-1', 'char-2', 'storyboard-1']
```

Sources: [types.ts:403-407](), [App.tsx:1255-1260]()

---

## Validation and Dependency Rules

### Node Dependency Graph

The system enforces strict connection rules through `NODE_DEPENDENCY_RULES` to prevent invalid workflows:

**Validation Rules:**

```mermaid
graph TB
    subgraph "Valid Connections"
        SP[SCRIPT_PLANNER] --> SE[SCRIPT_EPISODE]
        SE --> SBG[STORYBOARD_GENERATOR]
        SBG --> SBI[STORYBOARD_IMAGE]
        SBI --> SBS[STORYBOARD_SPLITTER]
        SBS --> SVG[STORYBOARD_VIDEO_GENERATOR]
        
        CN[CHARACTER_NODE] --> SVG
        STY[STYLE_PRESET] -.-> SBI
        STY -.-> CN
    end
    
    subgraph "Validation Checks"
        V1["validateConnection(from, to, connections)"]
        V2["Check: Type compatibility"]
        V3["Check: Circular dependencies"]
        V4["Check: Duplicate connections"]
    end
```

### Validation Function

```typescript
function validateConnection(
  fromNode: AppNode,
  toNode: AppNode,
  connections: Connection[]
): { valid: boolean; error?: string }
```

The validation system checks:
1. **Type Compatibility**: Only allowed node type pairs can connect
2. **Circular Dependencies**: Prevents cycles in the DAG
3. **Duplicate Connections**: No redundant connections between same nodes
4. **Input Constraints**: Some nodes only accept specific input types

Sources: [App.tsx:24](), [App.tsx:1176-1207]()

---

## Node Lifecycle and Status Management

### Status State Machine

Every node progresses through a well-defined lifecycle represented by `NodeStatus`:

```typescript
enum NodeStatus {
  IDLE = 'IDLE',         // Initial state, ready to execute
  WORKING = 'WORKING',   // Currently executing/generating
  SUCCESS = 'SUCCESS',   // Execution completed successfully
  ERROR = 'ERROR'        // Execution failed
}
```

**Status Transition Diagram:**

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> WORKING: handleNodeAction(GENERATE)
    WORKING --> SUCCESS: Generation complete
    WORKING --> ERROR: Generation failed
    SUCCESS --> WORKING: handleNodeAction(RETRY)
    ERROR --> WORKING: handleNodeAction(RETRY)
    SUCCESS --> [*]: Node deleted
    ERROR --> [*]: Node deleted
```

### Status Updates in Code

Status transitions occur in the main action handler:

```typescript
// Start execution
setNodes(prev => prev.map(n => 
  n.id === nodeId ? { ...n, status: NodeStatus.WORKING } : n
));

// Complete successfully
setNodes(prev => prev.map(n =>
  n.id === nodeId ? { ...n, status: NodeStatus.SUCCESS, data: { ...result } } : n
));

// Handle error
setNodes(prev => prev.map(n =>
  n.id === nodeId ? { ...n, status: NodeStatus.ERROR, data: { error: message } } : n
));
```

Sources: [types.ts:55-60](), [App.tsx:560-575]()

---

## Execution Model

### Execution Pipeline

Node execution follows a strict pipeline: **Validation → Queue → Execute → Complete**

**Execution Flow:**

```mermaid
graph TB
    User["User Action<br/>(click Generate)"]
    Validate["ValidationPipeline<br/>canExecuteNode()"]
    Queue["ExecutionQueue<br/>handleNodeAction()"]
    Execute["AI Service Call<br/>(geminiService, soraService, etc)"]
    Progress["ProgressTracking<br/>(update node.status, node.data.progress)"]
    Error["ErrorHandling<br/>(retry logic, fallback models)"]
    Complete["Update Store<br/>(setNodes with result)"]
    
    User --> Validate
    Validate -->|"valid"| Queue
    Validate -->|"invalid"| Error
    Queue --> Execute
    Execute --> Progress
    Progress -->|"success"| Complete
    Progress -->|"failure"| Error
    Error -->|"retry"| Queue
    Complete --> User
```

### Validation Before Execution

```typescript
function canExecuteNode(node: AppNode, nodes: AppNode[]): boolean {
  // All upstream nodes must be in SUCCESS status
  const upstreamNodes = nodes.filter(n => node.inputs.includes(n.id));
  return upstreamNodes.every(n => n.status === NodeStatus.SUCCESS);
}
```

### Execution Handler Structure

The main action handler coordinates all node operations:

```typescript
const handleNodeAction = async (
  nodeId: string,
  action: 'GENERATE' | 'RETRY' | 'DELETE' | 'SAVE'
) => {
  const node = nodesRef.current.find(n => n.id === nodeId);
  
  // Validation
  if (!canExecuteNode(node, nodesRef.current)) {
    return; // Cannot execute yet
  }
  
  // Update status
  setNodes(prev => prev.map(n =>
    n.id === nodeId ? { ...n, status: NodeStatus.WORKING } : n
  ));
  
  // Execute based on node type
  switch (node.type) {
    case NodeType.SCRIPT_PLANNER:
      await executeScriptPlanner(node);
      break;
    case NodeType.CHARACTER_NODE:
      await executeCharacterGeneration(node);
      break;
    // ... other cases
  }
};
```

Sources: [App.tsx:1383-1392](), [App.tsx:24]()

---

## State Architecture Overview

The platform uses a **multi-tiered state management architecture** with clear separation of concerns:

**State Tiers:**

```mermaid
graph TB
    subgraph "In-Memory State (Zustand)"
        EditorStore["EditorStore<br/>nodes, connections, groups"]
        UIStore["UIStore<br/>modal visibility, panels"]
        NotificationStore["NotificationStore<br/>toasts, alerts"]
    end
    
    subgraph "Persistent State (LocalStorage)"
        LLMConfig["LLM Configuration<br/>GEMINI_API_KEY, provider"]
        SoraConfig["Sora Configuration<br/>API keys, models"]
        UserDefaults["User Defaults<br/>grid configs, platforms"]
    end
    
    subgraph "Cloud State (Backend/COS)"
        ProjectDB["SQLite/PostgreSQL<br/>workflows, user data"]
        TencentCOS["Tencent COS<br/>media assets"]
    end
    
    Components["React Components"] --> EditorStore
    Components --> UIStore
    Components --> NotificationStore
    
    EditorStore -.sync.-> ProjectDB
    EditorStore -.serialize.-> UserDefaults
    UIStore -.persist.-> UserDefaults
    
    MediaAssets["Media Upload"] --> TencentCOS
```

### Store Responsibilities

| Store | Purpose | Persistence |
|-------|---------|-------------|
| `EditorStore` | Canonical node graph state (nodes, connections, groups, workflows) | Synced to backend via `syncMiddleware` |
| `UIStore` | Ephemeral UI state (modals, panels, context menus) | LocalStorage for user preferences |
| `NotificationStore` | User feedback (toasts, model fallback alerts) | None (transient) |

For complete details, see [State Management](#2.2).

Sources: [App.tsx:106-147]()

---

## Type System Overview

AIYOU uses TypeScript extensively to enforce correctness at compile time. The type system defines:

### Core Type Hierarchy

```mermaid
graph TB
    AppNode["AppNode<br/>id, type, status, data, inputs"]
    NodeType["NodeType enum<br/>18+ node types"]
    NodeStatus["NodeStatus enum<br/>IDLE/WORKING/SUCCESS/ERROR"]
    
    Data["data: object"]
    ScriptData["Script-specific:<br/>scriptTheme, scriptOutline"]
    CharacterData["Character-specific:<br/>generatedCharacters[]"]
    StoryboardData["Storyboard-specific:<br/>storyboardShots[]"]
    VideoData["Video-specific:<br/>videoUri, taskGroups[]"]
    
    Connection["Connection<br/>from, to"]
    Workflow["Workflow<br/>nodes[], connections[], groups[]"]
    
    AppNode --> NodeType
    AppNode --> NodeStatus
    AppNode --> Data
    
    Data --> ScriptData
    Data --> CharacterData
    Data --> StoryboardData
    Data --> VideoData
    
    Workflow --> AppNode
    Workflow --> Connection
```

### Key Type Definitions

**Node Data Variants** (discriminated union based on `NodeType`):

```typescript
// Each node type has specific data fields
data: {
  // Common
  prompt?: string;
  model?: string;
  error?: string;
  progress?: number;
  
  // SCRIPT_PLANNER specific
  scriptTheme?: string;
  scriptGenre?: string;
  scriptOutline?: string;
  
  // CHARACTER_NODE specific
  generatedCharacters?: CharacterProfile[];
  
  // STORYBOARD_IMAGE specific
  storyboardGridImages?: string[];
  storyboardGridType?: '6' | '9' | '16' | '25';
  
  // SORA_VIDEO_GENERATOR specific
  taskGroups?: SoraTaskGroup[];
  
  // ... 50+ fields total
}
```

For the complete type catalog, see [Type System](#2.3).

Sources: [types.ts:198-392]()

---

## Workflows and Persistence

### Workflow Structure

A `Workflow` is a serializable snapshot of the entire canvas state:

```typescript
interface Workflow {
  id: string;
  title: string;
  thumbnail: string;
  nodes: AppNode[];
  connections: Connection[];
  groups: Group[];
  projectId?: string; // Backend sync ID
}
```

Workflows enable:
- **Save/Load**: Persist entire pipelines to LocalStorage or backend
- **Templates**: Reusable workflow patterns (e.g., "Character Design Pipeline")
- **Versioning**: Track changes via backend project system
- **Export**: Share workflows as JSON files

### Workflow Actions

The system provides workflow management utilities:

```typescript
// Save current canvas as workflow
saveCurrentAsWorkflow(title: string): void

// Load workflow (replaces canvas)
loadWorkflow(workflowId: string): void

// Save selected nodes as reusable template
saveGroupAsWorkflow(nodeIds: string[], title: string): void

// Create new empty workflow
createNewWorkflow(): void
```

Sources: [types.ts:416-424](), [App.tsx:1394-1397]()

---

## Error Handling and Resilience

### Error Propagation

Errors are captured at multiple levels:

1. **API Level**: Services return `{ success: boolean, error?: string }`
2. **Node Level**: Errors stored in `node.data.error` with `status: ERROR`
3. **UI Level**: `NotificationStore` displays user-facing messages

**Error Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Node
    participant Service as "AI Service"
    participant Store as "EditorStore"
    participant Notification
    
    User->>Node: Click Generate
    Node->>Service: generateScriptPlanner()
    Service-->>Node: Error: API_KEY_MISSING
    Node->>Store: Update node.status = ERROR
    Node->>Store: Update node.data.error = "API key missing"
    Node->>Notification: Show toast with error
    Notification-->>User: Display error message
```

### Retry Logic

Failed nodes can be retried via the `RETRY` action:

```typescript
handleNodeAction(nodeId, 'RETRY')
// Resets status to WORKING and re-executes the node
```

For video generation, retry includes:
- Clearing previous error state
- Re-validating upstream dependencies
- Using cached intermediate results when available

Sources: [App.tsx:550-575]()

---

## Summary

The AIYOU platform is built on these core concepts:

| Concept | Key Points |
|---------|------------|
| **Nodes** | Discrete operations with type-specific data, managed via `AppNode` interface |
| **Connections** | Directed edges forming a DAG, validated by dependency rules |
| **Status Lifecycle** | Four-state machine (IDLE → WORKING → SUCCESS/ERROR) with retry capability |
| **Execution Model** | Pipeline-based: validate → queue → execute → update |
| **State Management** | Three-tier: Zustand stores (in-memory), LocalStorage (config), Backend (sync) |
| **Type System** | Comprehensive TypeScript types ensuring compile-time correctness |
| **Workflows** | Serializable graph snapshots for save/load/template functionality |
| **Error Handling** | Multi-level capture with user-friendly notifications and retry logic |

These abstractions enable the construction of complex AI-powered content generation pipelines through simple visual programming on a node-based canvas.

Sources: [types.ts:1-637](), [App.tsx:1-3547]()

---

# Page: Node System

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- COMMERCIALIZATION_ROADMAP.md
- components/Node.tsx
- components/SidebarDock.tsx
- types.ts
- utils/nodeHelpers.ts
- utils/nodeValidation.ts

</details>



The Node System is the core architectural component of AIYOU that implements a visual programming interface for AI content generation. It provides a type-safe, validated graph-based workflow system where each node represents a content generation or transformation operation (script writing, character design, image generation, video production, etc.).

This page covers the node type taxonomy, dependency graph, validation rules, execution lifecycle, and helper utilities. For information about state management of nodes, see [State Management](#2.2). For the React components that render nodes, see [Canvas and Node Editor](#5.1). For extending the system with new node types, see [Extending with New Node Types](#8.3).

---

## Architecture Overview

The node system implements a directed acyclic graph (DAG) where nodes are connected by typed edges. The system enforces strict type safety through `NODE_DEPENDENCY_RULES` to prevent invalid workflows and circular dependencies.

```mermaid
graph TB
    subgraph "Node Type System"
        NodeType["NodeType enum<br/>(18+ types)"]
        AppNode["AppNode interface<br/>(position, data, status)"]
        NodeStatus["NodeStatus enum<br/>(IDLE/WORKING/SUCCESS/ERROR)"]
    end
    
    subgraph "Validation Layer"
        Rules["NODE_DEPENDENCY_RULES<br/>(allowedInputs/Outputs)"]
        ValidateConnection["validateConnection()<br/>(type checking, circular detection)"]
        CanExecute["canExecuteNode()<br/>(input requirements)"]
    end
    
    subgraph "Execution Layer"
        NodeActions["useNodeActions hook<br/>(GENERATE/DELETE/RETRY)"]
        Queue["Sequential Execution Queue<br/>(one node at a time)"]
        ServiceRegistry["NodeServiceRegistry<br/>(planned refactor)"]
    end
    
    subgraph "Helper Utilities"
        NodeHelpers["nodeHelpers.ts<br/>(layout, collision, snap)"]
        NodeQuery["createNodeQuery()<br/>(O(1) lookups)"]
        NodeBounds["getNodeBounds()<br/>(bounding boxes)"]
    end
    
    NodeType --> AppNode
    NodeStatus --> AppNode
    AppNode --> Rules
    Rules --> ValidateConnection
    ValidateConnection --> CanExecute
    CanExecute --> NodeActions
    NodeActions --> Queue
    Queue --> ServiceRegistry
    
    AppNode --> NodeHelpers
    NodeHelpers --> NodeQuery
    NodeHelpers --> NodeBounds
```

**Core Components:**
- **Type System**: `NodeType` enum defines 18+ node types, `AppNode` interface defines node structure, `NodeStatus` tracks execution state
- **Validation**: `NODE_DEPENDENCY_RULES` enforces allowed connections, validates input/output counts, detects cycles
- **Execution**: Action handlers trigger generation, queue manages sequential processing, services execute AI operations
- **Helpers**: Utilities for layout calculation, collision detection, magnetic snapping, and efficient lookups

Sources: [types.ts:32-637](), [utils/nodeValidation.ts:1-637](), [utils/nodeHelpers.ts:1-310](), [App.tsx:1-2964]()

---

## Node Type Taxonomy

The 18+ node types are organized into five functional categories. Each category serves a specific role in the content generation pipeline.

```mermaid
graph LR
    subgraph "Input Nodes"
        PROMPT_INPUT["PROMPT_INPUT<br/>(text entry)"]
        VIDEO_ANALYZER["VIDEO_ANALYZER<br/>(analysis)"]
        IMAGE_EDITOR["IMAGE_EDITOR<br/>(sketch)"]
    end
    
    subgraph "Script Nodes"
        SCRIPT_PLANNER["SCRIPT_PLANNER<br/>(outline)"]
        SCRIPT_EPISODE["SCRIPT_EPISODE<br/>(episodes)"]
        DRAMA_ANALYZER["DRAMA_ANALYZER<br/>(IP analysis)"]
        DRAMA_REFINED["DRAMA_REFINED<br/>(refinement)"]
    end
    
    subgraph "Character Nodes"
        CHARACTER_NODE["CHARACTER_NODE<br/>(design)"]
        STYLE_PRESET["STYLE_PRESET<br/>(global style)"]
    end
    
    subgraph "Storyboard Nodes"
        STORYBOARD_GENERATOR["STORYBOARD_GENERATOR<br/>(shot planning)"]
        STORYBOARD_IMAGE["STORYBOARD_IMAGE<br/>(grid layout)"]
        STORYBOARD_SPLITTER["STORYBOARD_SPLITTER<br/>(extraction)"]
    end
    
    subgraph "Video Nodes"
        SORA_VIDEO_GENERATOR["SORA_VIDEO_GENERATOR<br/>(Sora 2 API)"]
        SORA_VIDEO_CHILD["SORA_VIDEO_CHILD<br/>(result display)"]
        STORYBOARD_VIDEO_GENERATOR["STORYBOARD_VIDEO_GENERATOR<br/>(multi-provider)"]
        STORYBOARD_VIDEO_CHILD["STORYBOARD_VIDEO_CHILD<br/>(result display)"]
        VIDEO_EDITOR["VIDEO_EDITOR<br/>(composition)"]
    end
    
    PROMPT_INPUT --> SCRIPT_PLANNER
    SCRIPT_PLANNER --> SCRIPT_EPISODE
    SCRIPT_EPISODE --> CHARACTER_NODE
    CHARACTER_NODE --> STORYBOARD_IMAGE
    STORYBOARD_IMAGE --> STORYBOARD_SPLITTER
    STORYBOARD_SPLITTER --> SORA_VIDEO_GENERATOR
    SORA_VIDEO_GENERATOR --> SORA_VIDEO_CHILD
    SORA_VIDEO_CHILD --> VIDEO_EDITOR
```

**Category Breakdown:**

| Category | Node Types | Purpose | Key Data Fields |
|----------|------------|---------|-----------------|
| **Input** | `PROMPT_INPUT`, `VIDEO_ANALYZER`, `IMAGE_EDITOR` | Entry points for content/analysis | `prompt`, `analysis`, `image` |
| **Script** | `SCRIPT_PLANNER`, `SCRIPT_EPISODE`, `DRAMA_ANALYZER`, `DRAMA_REFINED` | Narrative structure generation | `scriptOutline`, `generatedEpisodes`, `dramaIntroduction` |
| **Character** | `CHARACTER_NODE`, `STYLE_PRESET` | Character consistency and style | `generatedCharacters`, `stylePrompt` |
| **Storyboard** | `STORYBOARD_GENERATOR`, `STORYBOARD_IMAGE`, `STORYBOARD_SPLITTER` | Shot-by-shot visualization | `storyboardShots`, `storyboardGridImages`, `splitShots` |
| **Video** | `SORA_VIDEO_GENERATOR`, `STORYBOARD_VIDEO_GENERATOR`, `VIDEO_EDITOR`, child nodes | Final video production | `taskGroups`, `videoUrl`, `childNodeIds` |

Sources: [types.ts:32-53](), [utils/nodeValidation.ts:8-325](), [components/SidebarDock.tsx:54-76](), [utils/nodeHelpers.ts:28-52]()

---

## Node Data Structure

Every node in the system conforms to the `AppNode` interface, which defines position, type, status, data payload, and input connections.

```mermaid
classDiagram
    class AppNode {
        +string id
        +NodeType type
        +number x
        +number y
        +number width
        +number height
        +string title
        +NodeStatus status
        +object data
        +string[] inputs
    }
    
    class NodeType {
        <<enumeration>>
        PROMPT_INPUT
        SCRIPT_PLANNER
        CHARACTER_NODE
        STORYBOARD_IMAGE
        SORA_VIDEO_GENERATOR
        VIDEO_EDITOR
        ...18+ types
    }
    
    class NodeStatus {
        <<enumeration>>
        IDLE
        WORKING
        SUCCESS
        ERROR
    }
    
    class NodeData {
        +string prompt
        +string model
        +string[] images
        +string videoUri
        +string error
        +number progress
        +CharacterProfile[] generatedCharacters
        +SoraTaskGroup[] taskGroups
        ...70+ optional fields
    }
    
    AppNode --> NodeType
    AppNode --> NodeStatus
    AppNode --> NodeData
```

**Key Properties:**

- **`id`**: Unique identifier (`n-{timestamp}-{random}`)
- **`type`**: One of 18+ `NodeType` enum values
- **`x, y`**: Canvas position (scale-independent)
- **`width, height`**: Optional custom dimensions
- **`status`**: Current execution state (`IDLE`/`WORKING`/`SUCCESS`/`ERROR`)
- **`data`**: Polymorphic object with type-specific fields (70+ optional properties)
- **`inputs`**: Array of node IDs that feed into this node

The `data` object is polymorphic and contains different fields depending on `type`. For example:
- `SCRIPT_PLANNER` nodes have: `scriptTheme`, `scriptGenre`, `scriptOutline`, `scriptEpisodes`
- `CHARACTER_NODE` nodes have: `extractedCharacterNames`, `generatedCharacters`, `characterConfigs`
- `SORA_VIDEO_GENERATOR` nodes have: `taskGroups`, `sora2Config`, `currentTaskId`

Sources: [types.ts:198-392](), [App.tsx:718-729]()

---

## Connection System and Dependency Rules

The connection system enforces a strict type system through `NODE_DEPENDENCY_RULES`, which defines allowed input/output types, minimum/maximum input counts, and descriptions for each node type.

### Dependency Rules Structure

```mermaid
graph TB
    subgraph "NODE_DEPENDENCY_RULES"
        Rule["NodeType → Rules Object"]
        AllowedIn["allowedInputs: NodeType[]"]
        AllowedOut["allowedOutputs: NodeType[]"]
        MinInputs["minInputs: number"]
        MaxInputs["maxInputs: number"]
        Desc["description: string"]
    end
    
    Rule --> AllowedIn
    Rule --> AllowedOut
    Rule --> MinInputs
    Rule --> MaxInputs
    Rule --> Desc
    
    subgraph "Validation Process"
        V1["1. Type compatibility check"]
        V2["2. Input count limits"]
        V3["3. Duplicate detection"]
        V4["4. Circular dependency check"]
        V5["5. Self-connection check"]
    end
    
    AllowedIn --> V1
    AllowedOut --> V1
    MinInputs --> V2
    MaxInputs --> V2
```

**Example Rule Definition** ([utils/nodeValidation.ts:15-29]()):

```typescript
[NodeType.PROMPT_INPUT]: {
  allowedInputs: [],
  allowedOutputs: [
    NodeType.IMAGE_GENERATOR,
    NodeType.VIDEO_GENERATOR,
    NodeType.AUDIO_GENERATOR,
    NodeType.SCRIPT_PLANNER,
    NodeType.CHARACTER_NODE,
    NodeType.STORYBOARD_IMAGE
  ],
  minInputs: 0,
  maxInputs: 0,
  description: '文本输入节点,作为工作流的起点'
}
```

**Validation Functions:**

| Function | Purpose | Return Type | Location |
|----------|---------|-------------|----------|
| `validateConnection()` | Validates a proposed connection between two nodes | `ValidationResult` | [utils/nodeValidation.ts:339-403]() |
| `canExecuteNode()` | Checks if a node has sufficient inputs to execute | `ValidationResult` | [utils/nodeValidation.ts:448-583]() |
| `hasCircularDependency()` | DFS-based cycle detection | `boolean` | [utils/nodeValidation.ts:408-443]() |
| `getAllowedOutputTypes()` | Gets valid output types for a node | `NodeType[]` | [utils/nodeValidation.ts:616-618]() |
| `canConnectNodeTypes()` | Static type compatibility check | `boolean` | [utils/nodeValidation.ts:630-636]() |

**Validation Flow:**

1. **Type Compatibility**: Check if `fromNode.type` is in `toNode.allowedInputs` AND `toNode.type` is in `fromNode.allowedOutputs`
2. **Input Count Limits**: Verify that adding this connection won't exceed `toNode.maxInputs` (-1 means unlimited)
3. **Duplicate Prevention**: Ensure this exact connection doesn't already exist
4. **Circular Dependency**: DFS traversal to detect cycles ([utils/nodeValidation.ts:408-443]())
5. **Self-Connection**: Reject connections from a node to itself

Sources: [utils/nodeValidation.ts:8-325](), [utils/nodeValidation.ts:339-403](), [utils/nodeValidation.ts:448-583]()

---

## Node Lifecycle and State Machine

Each node progresses through a state machine managed by `NodeStatus` enum. State transitions are triggered by user actions or execution results.

```mermaid
stateDiagram-v2
    [*] --> IDLE: Node Created
    
    IDLE --> WORKING: Execute Action
    IDLE --> ERROR: Validation Failed
    
    WORKING --> SUCCESS: Generation Complete
    WORKING --> ERROR: API Error / Timeout
    WORKING --> IDLE: User Cancels
    
    SUCCESS --> IDLE: Regenerate Action
    SUCCESS --> WORKING: Retry Action
    
    ERROR --> IDLE: Clear Error
    ERROR --> WORKING: Retry Action
    
    SUCCESS --> [*]: Node Deleted
    ERROR --> [*]: Node Deleted
    IDLE --> [*]: Node Deleted
```

**Status Definitions:**

| Status | Visual Indicator | Meaning | Transitions From | Transitions To |
|--------|-----------------|---------|------------------|----------------|
| `IDLE` | Gray/neutral | Ready for execution, no data yet | `[*]`, `SUCCESS`, `ERROR`, `WORKING` | `WORKING`, `ERROR`, `[*]` |
| `WORKING` | Spinner/progress bar | Currently executing AI generation | `IDLE`, `SUCCESS`, `ERROR` | `SUCCESS`, `ERROR`, `IDLE` |
| `SUCCESS` | Green checkmark | Execution completed successfully | `WORKING` | `IDLE`, `WORKING`, `[*]` |
| `ERROR` | Red alert icon | Execution failed with error | `IDLE`, `WORKING` | `IDLE`, `WORKING`, `[*]` |

**State Transitions in Code:**

- **IDLE → WORKING**: Triggered by `handleNodeAction('GENERATE')` in [handlers/useNodeActions.ts]()
- **WORKING → SUCCESS**: Set when AI service returns data ([App.tsx:550-575]() pattern)
- **WORKING → ERROR**: Set in catch blocks with `error` field populated ([App.tsx:550-575]() pattern)
- **SUCCESS → IDLE**: Triggered by "Regenerate" button in node UI
- **ERROR → WORKING**: Triggered by "Retry" action

**Progress Tracking:**

For long-running operations (video generation), nodes store `progress` (0-100) in `node.data.progress`. This is displayed as a progress bar overlay on the node.

Sources: [types.ts:55-60](), [App.tsx:550-575](), [handlers/useNodeActions.ts]()

---

## Node Execution Queue

The current implementation executes nodes sequentially through the `handleNodeAction` pattern in App.tsx. A planned refactor will move this to a `NodeServiceRegistry` pattern.

### Current Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant NodeUI as "Node Component"
    participant Action as "handleNodeAction"
    participant Validation as "canExecuteNode()"
    participant Service as "AI Service"
    participant Store as "setNodes()"
    
    User->>NodeUI: Click "Generate"
    NodeUI->>Action: handleNodeAction('GENERATE', nodeId)
    
    Action->>Validation: canExecuteNode(node, connections)
    
    alt Validation Failed
        Validation-->>Action: {valid: false, error: "..."}
        Action->>Store: Set status=ERROR, error=message
        Store-->>NodeUI: Re-render with error
    else Validation Passed
        Validation-->>Action: {valid: true}
        Action->>Store: Set status=WORKING
        Store-->>NodeUI: Show spinner
        
        Action->>Service: generateImage/Video/Script(...)
        
        alt Success
            Service-->>Action: {data: {...}}
            Action->>Store: Set status=SUCCESS, data=result
            Store-->>NodeUI: Display result
        else Error
            Service-->>Action: throw Error
            Action->>Store: Set status=ERROR, error=message
            Store-->>NodeUI: Display error
        end
    end
```

**Execution Trigger Points:**

1. **User Click**: "Generate" button in node UI
2. **Auto-Execute**: When all required inputs are connected (planned feature)
3. **Retry**: "Retry" button on failed nodes
4. **Regenerate**: "Regenerate" button on success nodes

**Execution Logic Location:**

The main execution dispatcher is in [App.tsx:664-730]() which creates nodes and sets default models, but the actual generation logic is embedded in giant if/else blocks throughout App.tsx (3000+ lines). The planned refactor will move this to [services/nodes/]() with a registry pattern ([COMMERCIALIZATION_ROADMAP.md:114-295]()).

**Current Pattern** (simplified):

```typescript
const handleNodeAction = (action: string, nodeId: string) => {
  const node = nodes.find(n => n.id === nodeId);
  
  // Validation
  const validation = canExecuteNode(node, connections);
  if (!validation.valid) {
    setNodes(prev => prev.map(n => 
      n.id === nodeId ? {...n, status: 'ERROR', data: {...n.data, error: validation.error}} : n
    ));
    return;
  }
  
  // Set WORKING state
  setNodes(prev => prev.map(n => 
    n.id === nodeId ? {...n, status: 'WORKING'} : n
  ));
  
  // Execute based on type
  if (node.type === NodeType.SCRIPT_PLANNER) {
    // Generate script...
  } else if (node.type === NodeType.CHARACTER_NODE) {
    // Generate characters...
  }
  // ... 15+ more conditions
};
```

Sources: [App.tsx:664-730](), [utils/nodeValidation.ts:448-583](), [COMMERCIALIZATION_ROADMAP.md:114-295]()

---

## Node Layout and Helper Utilities

The node system includes sophisticated layout helpers for auto-positioning, collision detection, magnetic snapping, and efficient lookups.

### Layout Calculation Functions

```mermaid
graph TB
    subgraph "Dimension Helpers"
        GetHeight["getApproxNodeHeight(node)<br/>Calculates node height"]
        GetBounds["getNodeBounds(node)<br/>Returns bounding box"]
    end
    
    subgraph "Collision Detection"
        Overlap["nodesOverlap(node1, node2)<br/>Checks intersection"]
        FindFree["findNearestFreePosition(x, y)<br/>Spiral search for space"]
    end
    
    subgraph "Alignment Helpers"
        SnapGrid["snapToGrid(value, gridSize)<br/>16px grid alignment"]
        MagSnap["magneticSnap(value, targets)<br/>8px magnetic threshold"]
    end
    
    subgraph "Query Optimization"
        NodeQuery["createNodeQuery(nodesRef)<br/>O(1) node lookups"]
    end
    
    GetHeight --> GetBounds
    GetBounds --> Overlap
    Overlap --> FindFree
    SnapGrid --> MagSnap
```

**Dimension Calculation** ([utils/nodeHelpers.ts:166-194]()):

| Node Type | Height Calculation | Default Height |
|-----------|-------------------|----------------|
| `STORYBOARD_GENERATOR` | Fixed | 500px |
| `STORYBOARD_IMAGE` | Fixed | 600px |
| `CHARACTER_NODE` | Fixed | 600px |
| `DRAMA_ANALYZER` | Fixed | 600px |
| `SORA_VIDEO_GENERATOR` | Fixed | 700px |
| `SORA_VIDEO_CHILD` | Fixed | 500px |
| `SCRIPT_PLANNER` (with outline) | Fixed | 500px |
| `AUDIO_GENERATOR` | Fixed | 200px |
| Image/Video nodes | Based on aspect ratio | `width * (height/width)` |
| Default | Fixed | 360px |

**Auto-Placement Algorithm** ([utils/nodeHelpers.ts:231-286]()):

1. Check if initial position `(x, y)` is free
2. If collision detected, perform spiral search:
   - Start with radius = 50px
   - Test positions at 30° increments (12 positions per ring)
   - Increment radius by 50px after each full rotation
   - Max search radius: 1000px
3. Return first non-overlapping position found

**Magnetic Snapping** ([App.tsx:883-906]()):

During node dragging, the system snaps to other nodes' edges/centers within 8px threshold:

```typescript
const SNAP_THRESHOLD = 8; // pixels
const SNAP = SNAP_THRESHOLD / canvas.scale;

// Test left/center/right alignment
if (Math.abs(myLeft - otherLeft) < SNAP) proposedX = otherLeft;
if (Math.abs(myCenter - otherCenter) < SNAP) proposedX = otherCenter - width/2;
if (Math.abs(myRight - otherRight) < SNAP) proposedX = otherRight - width;

// Test top/middle/bottom alignment
if (Math.abs(myTop - otherTop) < SNAP) proposedY = otherTop;
if (Math.abs(myMiddle - otherMiddle) < SNAP) proposedY = otherMiddle - height/2;
if (Math.abs(myBottom - otherBottom) < SNAP) proposedY = otherBottom - height;
```

**Performance Optimization** ([App.tsx:173-174]()):

The `createNodeQuery()` function creates a closure-based O(1) lookup cache to avoid passing the entire `nodes` array to child components:

```typescript
const nodeQuery = useRef(createNodeQuery(nodesRef));
// Usage: nodeQuery.current(nodeId) → AppNode | undefined
```

This prevents unnecessary re-renders when nodes update.

Sources: [utils/nodeHelpers.ts:166-310](), [App.tsx:883-906](), [App.tsx:173-174](), [hooks/usePerformanceOptimization.ts]()

---

## Node Metadata and Display

Each node type has associated metadata for UI rendering, including Chinese names, icons, colors, and descriptions.

### Metadata Functions

| Function | Returns | Purpose | Location |
|----------|---------|---------|----------|
| `getNodeNameCN(type)` | `string` | Chinese display name | [utils/nodeHelpers.ts:28-52]() |
| `getNodeIcon(type)` | Lucide Icon Component | Icon for node header | [utils/nodeHelpers.ts:107-131]() |
| `getNodeColor(type)` | `string` (hex color) | Accent color for node | [utils/nodeHelpers.ts:136-161]() |
| `getNodeInfo(type)` | `{description, inputs, outputs}` | Detailed node information | [utils/nodeHelpers.ts:57-102]() |

**Icon and Color Mapping:**

```mermaid
graph LR
    subgraph "Input Nodes - Blue Tones"
        PI["PROMPT_INPUT<br/>#6366f1<br/>Type icon"]
        VA["VIDEO_ANALYZER<br/>#06b6d4<br/>ScanFace icon"]
        IE["IMAGE_EDITOR<br/>#ec4899<br/>Brush icon"]
    end
    
    subgraph "Script Nodes - Blue/Teal"
        SP["SCRIPT_PLANNER<br/>#3b82f6<br/>ScrollText icon"]
        SE["SCRIPT_EPISODE<br/>#14b8a6<br/>BookOpen icon"]
        DA["DRAMA_ANALYZER<br/>#7c3aed<br/>Film icon"]
    end
    
    subgraph "Character Nodes - Orange/Purple"
        CN["CHARACTER_NODE<br/>#f97316<br/>User icon"]
        STY["STYLE_PRESET<br/>#a855f7<br/>Palette icon"]
    end
    
    subgraph "Video Nodes - Green/Purple/Red"
        SVG["SORA_VIDEO_GENERATOR<br/>#10b981<br/>Wand2 icon"]
        SBVG["STORYBOARD_VIDEO_GENERATOR<br/>#a855f7<br/>Film icon"]
        VE["VIDEO_EDITOR<br/>#ef4444<br/>Film icon"]
    end
```

**Name Translation Table:**

| NodeType | Chinese Name | English Equivalent |
|----------|--------------|-------------------|
| `PROMPT_INPUT` | 创意描述 | Creative Description |
| `SCRIPT_PLANNER` | 剧本大纲 | Script Outline |
| `SCRIPT_EPISODE` | 剧本分集 | Script Episodes |
| `CHARACTER_NODE` | 角色设计 | Character Design |
| `STORYBOARD_IMAGE` | 分镜图设计 | Storyboard Image Design |
| `STORYBOARD_SPLITTER` | 分镜图拆解 | Storyboard Splitter |
| `SORA_VIDEO_GENERATOR` | Sora 2 视频 | Sora 2 Video |
| `STORYBOARD_VIDEO_GENERATOR` | 分镜视频生成 | Storyboard Video Generation |
| `VIDEO_EDITOR` | 视频编辑器 | Video Editor |
| `DRAMA_ANALYZER` | 剧目分析 | Drama Analyzer |
| `STYLE_PRESET` | 全局风格 | Global Style |

Sources: [utils/nodeHelpers.ts:28-161](), [components/SidebarDock.tsx:54-76]()

---

## Node Creation and Deletion

Nodes are created through the `addNode()` function which handles initial positioning, default model selection, and type-specific data initialization.

### Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant Sidebar as "SidebarDock"
    participant Add as "addNode()"
    participant Model as "getUserDefaultModel()"
    participant Store as "setNodes()"
    participant Canvas
    
    User->>Sidebar: Click node type button
    Sidebar->>Add: addNode(NodeType.SCRIPT_PLANNER)
    
    Add->>Model: getUserDefaultModel('text')
    Model-->>Add: 'gemini-2.0-flash-exp'
    
    Add->>Add: Calculate center position<br/>(viewport-relative)
    Add->>Add: Create AppNode object<br/>(id, type, x, y, data)
    
    Add->>Store: setNodes([...prev, newNode])
    Store->>Canvas: Re-render with new node
    Canvas-->>User: Display new node at cursor
```

**Default Model Selection** ([App.tsx:672-700]()):

The system automatically selects appropriate models based on node type:

| Node Category | Model Type | Function Call | Default Model |
|---------------|------------|---------------|---------------|
| Video Generation | `video` | `getUserDefaultModel('video')` | Provider-specific |
| Image Generation | `image` | `getUserDefaultModel('image')` | `gemini-2.5-flash-image` |
| Audio Generation | `audio` | `getUserDefaultModel('audio')` | `gemini-exp-1206` |
| Text Processing | `text` | `getUserDefaultModel('text')` | `gemini-2.0-flash-exp` |

**Type-Specific Defaults** ([App.tsx:702-713]()):

```typescript
const defaults: any = {
  model: getDefaultModel(),
  generationMode: type === NodeType.VIDEO_GENERATOR ? 'DEFAULT' : undefined,
  scriptEpisodes: type === NodeType.SCRIPT_PLANNER ? 10 : undefined,
  scriptDuration: type === NodeType.SCRIPT_PLANNER ? 1 : undefined,
  scriptVisualStyle: type === NodeType.SCRIPT_PLANNER ? 'REAL' : undefined,
  episodeSplitCount: type === NodeType.SCRIPT_EPISODE ? 3 : undefined,
  storyboardCount: type === NodeType.STORYBOARD_GENERATOR ? 6 : undefined,
  storyboardDuration: type === NodeType.STORYBOARD_GENERATOR ? 4 : undefined,
  storyboardStyle: type === NodeType.STORYBOARD_GENERATOR ? 'REAL' : undefined,
  ...initialData
};
```

**Deletion Flow** ([App.tsx:656-662]()):

```typescript
const deleteNodes = useCallback((ids: string[]) => {
  saveHistory(); // Snapshot for undo
  setNodes(p => p.filter(n => !ids.includes(n.id))
    .map(n => ({...n, inputs: n.inputs.filter(i => !ids.includes(i))}))
  );
  setConnections(p => p.filter(c => !ids.includes(c.from) && !ids.includes(c.to)));
  setSelectedNodeIds([]);
}, [saveHistory]);
```

Deletion performs three operations atomically:
1. **Remove nodes** from `nodes` array
2. **Clean up inputs** - remove deleted node IDs from remaining nodes' `inputs` arrays
3. **Remove connections** - delete all connections involving deleted nodes

Sources: [App.tsx:664-730](), [App.tsx:656-662](), [services/modelConfig.ts]()

---

## Node Rendering and Viewport Culling

To optimize performance with large workflows (100+ nodes), the system implements viewport culling through `useViewportCulling()` hook.

### Culling Strategy

```mermaid
graph TB
    subgraph "Viewport System"
        WindowSize["useWindowSize()<br/>Tracks window dimensions"]
        CanvasState["canvas.pan, canvas.scale<br/>Current viewport transform"]
        AllNodes["nodes: AppNode[]<br/>Complete node list"]
    end
    
    subgraph "Culling Algorithm"
        CalcBounds["Calculate viewport bounds<br/>in canvas coordinates"]
        FilterNodes["Filter nodes by intersection<br/>with viewport + padding"]
        VisibleNodes["visibleNodes: AppNode[]<br/>Nodes to render"]
    end
    
    WindowSize --> CalcBounds
    CanvasState --> CalcBounds
    AllNodes --> FilterNodes
    CalcBounds --> FilterNodes
    FilterNodes --> VisibleNodes
    
    subgraph "Rendering"
        ReactFlow["React Flow Canvas"]
        NodeComponents["Only render visibleNodes"]
    end
    
    VisibleNodes --> NodeComponents
    NodeComponents --> ReactFlow
```

**Implementation** ([App.tsx:149-157]()):

```typescript
const windowSize = useWindowSize();
const visibleNodes = useViewportCulling(
  nodes,
  canvas.pan,
  canvas.scale,
  windowSize.width,
  windowSize.height
);

// Render only visible nodes
{visibleNodes.map(node => (
  <Node key={node.id} node={node} {...props} />
))}
```

**Culling Logic** ([hooks/useViewportCulling.ts]() - assumed):

1. Calculate viewport bounds in canvas space:
   ```
   left = (-pan.x) / scale
   right = (windowWidth - pan.x) / scale
   top = (-pan.y) / scale
   bottom = (windowHeight - pan.y) / scale
   ```

2. Add padding (e.g., 200px) to avoid pop-in during scrolling

3. Filter nodes: `node.x + node.width > left && node.x < right && node.y + node.height > top && node.y < bottom`

**Performance Impact:**

- **Without culling**: Rendering 100 nodes = 100 React components
- **With culling**: Rendering ~15-20 visible nodes at typical zoom levels
- **Benefit**: 80-85% reduction in rendered components

Sources: [App.tsx:149-157](), [hooks/useViewportCulling.ts](), [hooks/useWindowSize.ts]()

---

## Node Groups

The system supports visual grouping of related nodes through the `Group` interface, which provides organizational containers on the canvas.

### Group Structure

```mermaid
classDiagram
    class Group {
        +string id
        +number x
        +number y
        +number width
        +number height
        +string title
    }
    
    class AppNode {
        +string id
        +number x
        +number y
        +string[] inputs
    }
    
    Group "1" --o "*" AppNode: contains
```

**Group Operations:**

| Operation | Implementation | Location |
|-----------|----------------|----------|
| Create Group | User drags selection rectangle around nodes | [App.tsx]() |
| Resize Group | Drag resize handles on group boundary | [App.tsx]() |
| Move Group | Drag group header, all child nodes move together | [App.tsx:857-869]() |
| Delete Group | Group container removed, nodes remain | [App.tsx]() |

**Group Movement Logic** ([App.tsx:857-869]()):

```typescript
if (dragGroupRef.current) {
  const { id, startX, startY, mouseStartX, mouseStartY, childNodes } = dragGroupRef.current;
  const dx = (clientX - mouseStartX) / canvas.scale;
  const dy = (clientY - mouseStartY) / canvas.scale;
  
  // Move group container
  setGroups(prev => prev.map(g => 
    g.id === id ? { ...g, x: startX + dx, y: startY + dy } : g
  ));
  
  // Move all child nodes
  if (childNodes.length > 0) {
    setNodes(prev => prev.map(n => {
      const child = childNodes.find(c => c.id === n.id);
      return child ? { ...n, x: child.startX + dx, y: child.startY + dy } : n;
    }));
  }
}
```

Groups are purely visual containers and do not affect node execution or validation. They serve as organizational aids for complex workflows.

Sources: [types.ts:394-401](), [App.tsx:857-869](), [stores/editor.store.ts]()

---

## Summary

The Node System provides:

- **Type Safety**: 18+ strongly-typed node types with `NodeType` enum and `AppNode` interface
- **Validation**: `NODE_DEPENDENCY_RULES` enforces DAG structure with circular dependency detection
- **Lifecycle**: Four-state machine (`IDLE`/`WORKING`/`SUCCESS`/`ERROR`) with automatic transitions
- **Execution**: Sequential queue pattern (planned refactor to `NodeServiceRegistry`)
- **Layout**: Auto-positioning, collision detection, magnetic snapping, viewport culling
- **Metadata**: Localized names, icons, colors, descriptions for all node types
- **Persistence**: Full serialization/deserialization through Zustand stores

For implementation details of specific node types, see [Node Types Reference](#3). For state management patterns, see [State Management](#2.2). For rendering and UI components, see [Canvas and Node Editor](#5.1).

Sources: [types.ts:1-637](), [utils/nodeValidation.ts:1-637](), [utils/nodeHelpers.ts:1-310](), [App.tsx:1-2964]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Node.tsx
- components/SettingsPanel.tsx
- services/ossService.ts
- services/soraConfigService.ts

</details>



The AIYOU platform implements a multi-tiered state management architecture that separates concerns between ephemeral UI state, persistent configuration, cached media, and cloud-synchronized project data. This system uses Zustand for reactive in-memory state, LocalStorage for configuration persistence, IndexedDB for media caching, and optional backend synchronization for project data.

For information about the node workflow execution engine and validation, see [Node System](#2.1). For details on the TypeScript type definitions that define state structures, see [Type System](#2.3).

## Architecture Overview

The state management system is organized into four distinct tiers, each with specific responsibilities and persistence characteristics:

```mermaid
graph TB
    subgraph "Tier 1: In-Memory State (Zustand)"
        UIStore["useUIStore<br/>Modal/Panel visibility<br/>Context menus<br/>Expanded media"]
        EditorStore["useEditorStore<br/>nodes: AppNode[]<br/>connections: Connection[]<br/>groups: Group[]<br/>selectedNodeIds"]
        NotificationStore["useNotificationStore<br/>Toast messages<br/>Model fallback alerts"]
    end
    
    subgraph "Tier 2: LocalStorage Persistence"
        LLMConfig["GEMINI_API_KEY<br/>LLM_API_PROVIDER<br/>YUNWU_API_KEY<br/>CUSTOM_API_*"]
        SoraConfig["sora_storage_config<br/>sora_oss_config<br/>sora_models"]
        UserDefaults["User preferences<br/>Default models<br/>Grid configs"]
        ProjectData["workflows<br/>assetHistory<br/>syncProjectId"]
    end
    
    subgraph "Tier 3: IndexedDB Cache"
        ImageCache["Generated images<br/>Cropped frames<br/>Storyboard grids"]
        VideoCache["Local video files<br/>(DISABLED for Sora)"]
    end
    
    subgraph "Tier 4: Cloud Storage"
        BackendDB["SQLite/PostgreSQL<br/>Projects table<br/>User credits"]
        TencentCOS["Tencent COS<br/>Media assets<br/>Video files"]
    end
    
    UIStore -.serialize.-> UserDefaults
    EditorStore -.serialize.-> ProjectData
    EditorStore -.sync.-> BackendDB
    
    ImageCache -.upload.-> TencentCOS
    
    style EditorStore fill:#333,stroke:#666,stroke-width:2px
    style ProjectData fill:#333,stroke:#666,stroke-width:2px
```

**Sources:** [App.tsx:105-147](), [services/soraConfigService.ts:9-12]()

## Zustand Store Architecture

The platform uses three primary Zustand stores with clear separation of concerns. Each store is imported and consumed via React hooks.

### UIStore - Ephemeral UI State

`useUIStore` manages transient UI state that does not require persistence between sessions. It controls modal visibility, panel states, context menu positions, and temporary UI elements.

```mermaid
graph LR
    App["App.tsx"]
    Components["UI Components"]
    
    App --> useUIStore["useUIStore"]
    Components --> useUIStore
    
    useUIStore --> Modals["isChatOpen<br/>isSketchEditorOpen<br/>isVideoEditorOpen<br/>isSettingsOpen<br/>isCharacterLibraryOpen"]
    useUIStore --> Panels["isSonicStudioOpen<br/>isMultiFrameOpen<br/>isDebugOpen"]
    useUIStore --> Menus["contextMenu<br/>contextMenuTarget"]
    useUIStore --> TempState["expandedMedia<br/>croppingNodeId<br/>imageToCrop<br/>storageReconnectNeeded"]
```

**Key State Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `isChatOpen` | `boolean` | Assistant panel visibility |
| `isVideoEditorOpen` | `boolean` | Video editor modal state |
| `isSketchEditorOpen` | `boolean` | Sketch editor visibility |
| `isSettingsOpen` | `boolean` | Settings panel state |
| `contextMenu` | `ContextMenuState \| null` | Active context menu position/type |
| `expandedMedia` | `{type, src} \| null` | Full-screen media viewer |
| `videoEditorSources` | `VideoSource[]` | Sources for video editor |
| `viewingCharacter` | `CharacterProfile \| null` | Character detail modal data |

**Sources:** [App.tsx:106-124](), [stores/ui.store.ts]()

### EditorStore - Canonical Graph State

`useEditorStore` is the central store for the node graph, maintaining the canonical state of nodes, connections, groups, and workflows. This is the most critical store as it represents the user's work.

```mermaid
graph TB
    EditorStore["useEditorStore"]
    
    EditorStore --> GraphData["nodes: AppNode[]<br/>connections: Connection[]<br/>groups: Group[]"]
    EditorStore --> Selection["selectedNodeIds: string[]<br/>selectedGroupId: string | null<br/>activeGroupNodeIds: string[]"]
    EditorStore --> DragState["draggingNodeId: string | null<br/>draggingGroup: string | null<br/>connectionStart: string | null"]
    EditorStore --> Workflows["workflows: Workflow[]<br/>selectedWorkflowId: string | null<br/>isLoadingWorkflow: boolean"]
    EditorStore --> Clipboard["clipboard: AppNode | null"]
    EditorStore --> ResizeState["resizingNodeId: string | null<br/>resizingGroupId: string | null<br/>initialSize: {w, h}<br/>resizeStartPos: {x, y}"]
    EditorStore --> LoadState["isLoaded: boolean"]
    EditorStore --> AssetHistory["assetHistory: Asset[]"]
```

**Core State Properties:**

| Property | Type | Persistence | Purpose |
|----------|------|-------------|---------|
| `nodes` | `AppNode[]` | Backend DB | All nodes in the canvas |
| `connections` | `Connection[]` | Backend DB | All connections between nodes |
| `groups` | `Group[]` | Backend DB | Visual grouping containers |
| `workflows` | `Workflow[]` | LocalStorage | Saved workflow templates |
| `selectedNodeIds` | `string[]` | None | Multi-selection state |
| `clipboard` | `AppNode \| null` | None | Copy/paste buffer |
| `assetHistory` | `Asset[]` | LocalStorage | Recently generated media |

**Sources:** [App.tsx:126-147]()

### State Update Patterns

Both stores follow immutable update patterns using Zustand's set function:

```mermaid
sequenceDiagram
    participant Component
    participant Store as "Zustand Store"
    participant Subscribers as "React Components"
    
    Component->>Store: setNodes(prev => [...prev, newNode])
    Store->>Store: Shallow merge state
    Store->>Subscribers: Notify subscribers
    Subscribers->>Subscribers: Re-render affected components
```

**Example - Adding a Node:**

[App.tsx:664-730]() shows the `addNode` callback that updates `EditorStore`:

```typescript
setNodes(prev => [...prev, newNode]);
```

**Example - Multi-Node Update:**

[App.tsx:656-662]() shows complex state updates for node deletion:

```typescript
setNodes(p => p.filter(n => !ids.includes(n.id))
  .map(n => ({...n, inputs: n.inputs.filter(i => !ids.includes(i))})));
setConnections(p => p.filter(c => !ids.includes(c.from) && !ids.includes(c.to)));
```

**Sources:** [App.tsx:656-730]()

## LocalStorage Configuration Schema

Configuration and user preferences are persisted to LocalStorage using well-defined key schemas. The system uses JSON serialization for complex objects and plain strings for simple values.

### LLM Provider Configuration

```mermaid
graph TB
    subgraph "LocalStorage Keys"
        GeminiKey["GEMINI_API_KEY<br/>(string)"]
        Provider["LLM_API_PROVIDER<br/>(gemini | yunwu | custom)"]
        YunwuKey["YUNWU_API_KEY<br/>(string)"]
        YunwuModels["YUNWU_MODELS<br/>(JSON array)"]
        YunwuDefault["YUNWU_DEFAULT_MODEL<br/>(string)"]
        CustomUrl["CUSTOM_API_URL<br/>(string)"]
        CustomKey["CUSTOM_API_KEY<br/>(string)"]
    end
    
    subgraph "SettingsPanel.tsx"
        ValidateKey["validateApiKey()"]
        SaveKey["handleSaveApiKey()"]
        FetchModels["fetchYunwuModels()"]
    end
    
    SaveKey --> GeminiKey
    SaveKey --> Provider
    SaveKey --> YunwuKey
    SaveKey --> CustomUrl
    SaveKey --> CustomKey
    FetchModels --> YunwuModels
    FetchModels --> YunwuDefault
    
    ValidateKey -.checks.-> GeminiKey
    ValidateKey -.checks.-> YunwuKey
    ValidateKey -.checks.-> CustomKey
```

**Key-Value Schema:**

| LocalStorage Key | Type | Example Value |
|------------------|------|---------------|
| `GEMINI_API_KEY` | `string` | `"AIzaSy..."` |
| `LLM_API_PROVIDER` | `"gemini" \| "yunwu" \| "custom"` | `"gemini"` |
| `YUNWU_API_KEY` | `string` | `"sk-..."` |
| `YUNWU_MODELS` | `string` (JSON array) | `'["gemini-1.5-pro","gpt-4o"]'` |
| `YUNWU_DEFAULT_MODEL` | `string` | `"gemini-1.5-pro"` |
| `CUSTOM_API_URL` | `string` | `"https://your-api.com"` |
| `CUSTOM_API_KEY` | `string` | `"custom-key-..."` |

**Save Implementation:**

[components/SettingsPanel.tsx:112-148]() shows the API key save logic:

```typescript
localStorage.setItem('LLM_API_PROVIDER', llmProvider);
if (llmProvider === 'gemini') {
  localStorage.setItem('GEMINI_API_KEY', trimmedKey);
} else if (llmProvider === 'yunwu') {
  localStorage.setItem('YUNWU_API_KEY', trimmedKey);
} else {
  localStorage.setItem('CUSTOM_API_URL', customApiUrl.trim());
  localStorage.setItem('CUSTOM_API_KEY', trimmedKey);
}
window.dispatchEvent(new CustomEvent('llmProviderUpdated'));
```

**Sources:** [components/SettingsPanel.tsx:37-148]()

### Sora Configuration Schema

Sora settings use a structured JSON object stored in LocalStorage, managed by `soraConfigService.ts`.

```mermaid
graph TB
    subgraph "LocalStorage Keys"
        StorageConfig["sora_storage_config<br/>(JSON object)"]
        OSSConfig["sora_oss_config<br/>(JSON object)"]
        ModelsConfig["sora_models<br/>(JSON array)"]
    end
    
    subgraph "SoraStorageConfig Schema"
        Provider["provider: SoraProviderType<br/>(sutu | yunwu | dayuapi | kie | yijiapi)"]
        ApiKeys["sutuApiKey: string<br/>yunwuApiKey: string<br/>dayuapiApiKey: string<br/>kieApiKey: string<br/>yijiapiApiKey: string"]
        VideoKeys["videoPlatformKeys:<br/>Record<string, string>"]
    end
    
    subgraph "OSSConfig Schema"
        OSSProvider["provider: 'tencent' | 'aliyun' | 'imgbb'"]
        Credentials["accessKey: string<br/>secretKey: string<br/>bucket: string<br/>region: string"]
        ImgBB["imgbbApiKey: string<br/>imgbbExpiration: number"]
    end
    
    StorageConfig --> Provider
    StorageConfig --> ApiKeys
    StorageConfig --> VideoKeys
    
    OSSConfig --> OSSProvider
    OSSConfig --> Credentials
    OSSConfig --> ImgBB
```

**Service Functions:**

| Function | Purpose | Storage Key |
|----------|---------|-------------|
| `getSoraStorageConfig()` | Load Sora provider config | `sora_storage_config` |
| `saveSoraStorageConfig(config)` | Save Sora provider config | `sora_storage_config` |
| `getOSSConfig()` | Load OSS upload config | `sora_oss_config` |
| `saveOSSConfig(config)` | Save OSS upload config | `sora_oss_config` |
| `getSoraModels()` | Load model list | `sora_models` |
| `getProviderApiKey()` | Get current provider key | (computed from config) |
| `saveProviderApiKey(provider, key)` | Save provider key | `sora_storage_config` |

**Implementation:**

[services/soraConfigService.ts:160-183]() shows the config retrieval pattern:

```typescript
export function getSoraStorageConfig(): SoraStorageConfig {
  const stored = localStorage.getItem(SORA_CONFIG_KEY);
  if (!stored) return {};
  
  try {
    return JSON.parse(stored);
  } catch (e) {
    console.error('Failed to parse Sora storage config:', e);
    return {};
  }
}
```

**Sources:** [services/soraConfigService.ts:1-479]()

### OSS Configuration Validation

The OSS configuration includes validation logic to ensure complete credentials before use:

[services/soraConfigService.ts:189-215]() implements fallback logic:

```typescript
export function getOSSConfig(): OSSConfig | null {
  const stored = localStorage.getItem(OSS_CONFIG_KEY);
  if (!stored) return null;
  
  const config: OSSConfig = JSON.parse(stored);
  
  // Validate API Key validity, empty key treated as unconfigured
  if (config.provider === 'imgbb') {
    const apiKey = config.imgbbApiKey || config.accessKey;
    if (!apiKey || apiKey.trim() === '') {
      console.warn('[SoraConfig] ImgBB API Key empty, fallback to local storage');
      return null;
    }
  }
  // Returns null to trigger local storage fallback
  return config;
}
```

**Sources:** [services/soraConfigService.ts:189-227]()

## IndexedDB Media Caching

The platform uses IndexedDB for caching generated media assets, with specific handling for images vs. videos.

### Cache Strategy

```mermaid
graph TB
    subgraph "Media Generation Flow"
        Generate["Node generates media"]
        CheckCache["checkImageNodeCache()<br/>checkVideoNodeCache()"]
        SaveCache["saveImageNodeOutput()<br/>saveVideoNodeOutput()"]
    end
    
    subgraph "IndexedDB Storage"
        ImageDB["Image Cache DB<br/>Storyboard grids<br/>Cropped frames<br/>Character sheets"]
        VideoDBDisabled["Video Cache DB<br/>(DISABLED for Sora)"]
    end
    
    subgraph "Alternative Storage"
        LocalURL["Direct URL usage<br/>(Sora videos)"]
        OSSUpload["Upload to Tencent COS<br/>(Large files)"]
    end
    
    Generate --> CheckCache
    CheckCache -->|Cache miss| SaveCache
    CheckCache -->|Cache hit| Return["Return cached URL"]
    
    SaveCache -->|Images| ImageDB
    SaveCache -->|Videos| VideoDBDisabled
    
    VideoDBDisabled -.disabled.-> LocalURL
    VideoDBDisabled -.fallback.-> OSSUpload
```

**Cache Check Implementation:**

[App.tsx:22-23]() imports cache utilities:

```typescript
import { checkImageNodeCache, checkVideoNodeCache, checkAudioNodeCache } from './utils/cacheChecker';
```

**Video Cache Disabled:**

[App.tsx:79-82]() documents the video cache decision:

```typescript
/**
 * Save video to server database
 * Note: IndexedDB save disabled, directly use Sora URL to avoid lag
 * @param videoUrl Video URL
 * @param taskId Task ID
 * @returns videoId (directly return taskId)
 */
async function saveVideoToDatabase(videoUrl: string, taskId: string, ...): Promise<string> {
  // Directly return taskId, don't save to IndexedDB to avoid blocking main thread
  return taskId;
}
```

**Sources:** [App.tsx:22-23](), [App.tsx:79-82](), [utils/storageHelper.ts](), [utils/cacheChecker.ts]()

## Cloud Synchronization

The platform implements optional backend synchronization using middleware that coordinates between local EditorStore and the backend database.

### Sync Middleware Architecture

```mermaid
sequenceDiagram
    participant App as "App.tsx"
    participant SyncMW as "syncMiddleware"
    participant EditorStore as "useEditorStore"
    participant Backend as "Backend API<br/>/api/projects"
    participant LocalStorage as "LocalStorage"
    
    App->>SyncMW: initSync()
    SyncMW->>Backend: isApiAvailable()
    
    alt Backend Online
        Backend-->>SyncMW: true
        SyncMW->>Backend: getProjects()
        Backend-->>SyncMW: projects[]
        SyncMW->>App: Load first project
        App->>Backend: getProject(projectId)
        Backend-->>App: {nodes, connections, groups}
        App->>EditorStore: setNodes(dbNodes)
        App->>EditorStore: setConnections(dbConns)
        App->>EditorStore: setGroups(dbGroups)
        SyncMW->>SyncMW: setSyncProjectId(projectId)
        SyncMW->>SyncMW: setOnlineStatus(true)
    else Backend Offline
        Backend-->>SyncMW: false
        SyncMW->>SyncMW: setOnlineStatus(false)
        SyncMW->>LocalStorage: Load from localStorage
        LocalStorage-->>App: Empty canvas
    end
    
    Note over EditorStore,Backend: Ongoing Sync
    EditorStore->>SyncMW: State change detected
    SyncMW->>Backend: updateProject(nodes, connections, groups)
```

**Initialization Flow:**

[App.tsx:241-312]() shows the data loading sequence:

```typescript
const loadData = async () => {
  try {
    const apiOnline = await initSync();
    
    if (apiOnline) {
      const projectsRes = await getProjects();
      let projectId: string | null = null;
      
      if (projectsRes.success && projectsRes.data && projectsRes.data.length > 0) {
        // Build workflow list from database projects
        const dbWorkflows: Workflow[] = projectsRes.data.map((p: any) => ({
          id: `wf-db-${p.id}`,
          title: p.title,
          thumbnail: '',
          nodes: [], connections: [], groups: [],
          projectId: p.id,
        }));
        setWorkflows(dbWorkflows);
        projectId = projectsRes.data[0].id;
      } else {
        // No projects, create default
        const createRes = await createProject('默认项目');
        if (createRes.success && createRes.data) {
          projectId = createRes.data.id;
          // ...
        }
      }
      
      if (projectId) {
        setSyncProjectId(projectId);
        setOnlineStatus(true);
        const projectRes = await getProject(projectId);
        // Load nodes, connections, groups...
      }
    } else {
      // Backend unreachable, empty canvas
      setOnlineStatus(false);
    }
  } finally {
    setIsLoaded(true);
  }
};
```

**Sources:** [App.tsx:241-312](), [services/syncMiddleware.ts](), [services/api.ts:39]()

## State Restoration and Polling

### Sora Task Polling Restoration

The platform implements sophisticated state restoration for in-flight video generation tasks after page refresh:

```mermaid
graph TB
    subgraph "Page Load"
        LoadNodes["Load nodes from backend"]
        CheckSora["Find SORA_VIDEO_GENERATOR nodes"]
        FilterTasks["Filter taskGroups with<br/>generationStatus: 'generating'"]
    end
    
    subgraph "Restoration Logic"
        CheckAge["Check task age<br/>(created_at)"]
        InitialStatus["checkSoraTaskStatus()<br/>Get current status"]
    end
    
    subgraph "Task Decision Tree"
        TooOld{">10 minutes<br/>& still queued?"}
        Failed{status === 'error'<br/>or 'failed'?}
        Completed{status === 'completed'?}
        InProgress{"status === 'processing'<br/>or 'queued'?"}
    end
    
    subgraph "Actions"
        MarkFailed["Mark as failed<br/>Stop polling"]
        MarkCompleted["Update videoUri<br/>Mark completed"]
        StartPolling["pollSoraTaskUntilComplete()<br/>5s interval"]
    end
    
    LoadNodes --> CheckSora
    CheckSora --> FilterTasks
    FilterTasks --> CheckAge
    CheckAge --> InitialStatus
    
    InitialStatus --> TooOld
    TooOld -->|Yes| MarkFailed
    TooOld -->|No| Failed
    
    Failed -->|Yes| MarkFailed
    Failed -->|No| Completed
    
    Completed -->|Yes| MarkCompleted
    Completed -->|No| InProgress
    
    InProgress -->|Yes| StartPolling
    
    StartPolling --> UpdateProgress["Update progress<br/>in taskGroups"]
```

**Implementation:**

[App.tsx:334-524]() implements the restoration logic with age checks:

```typescript
useEffect(() => {
  if (!isLoaded) return;
  
  const restoreSoraPolling = async () => {
    const soraNodes = nodes.filter(n => n.type === NodeType.SORA_VIDEO_GENERATOR);
    
    for (const node of soraNodes) {
      const taskGroups = node.data.taskGroups || [];
      const generatingTasks = taskGroups.filter((tg: any) =>
        (tg.generationStatus === 'generating' || tg.generationStatus === 'uploading') &&
        tg.soraTaskId &&
        !restoredTasksRef.current.has(tg.soraTaskId)
      );
      
      for (const tg of generatingTasks) {
        restoredTasksRef.current.add(tg.soraTaskId);
        
        const initialResult = await checkSoraTaskStatus(tg.soraTaskId, ...);
        
        // Check if task is too old
        const now = Math.floor(Date.now() / 1000);
        const taskAge = now - (initialResult.created_at || now);
        
        if (taskAge > 600 && (initialResult.status === 'queued' || ...)) {
          // Mark as failed - too old
          setNodes(prevNodes => /* update to failed */);
          continue;
        }
        
        // Resume polling for active tasks
        const result = await pollSoraTaskUntilComplete(
          tg.soraTaskId,
          (progress) => { /* update progress */ },
          5000
        );
      }
    }
  };
  
  setTimeout(restoreSoraPolling, 1000);
}, [isLoaded]);
```

**Sources:** [App.tsx:334-524]()

## History Management

The platform implements undo/redo functionality through a separate history manager that snapshots graph state:

```mermaid
graph LR
    subgraph "History Hook"
        useHistory["useHistory(50)<br/>Max 50 snapshots"]
    end
    
    subgraph "History Buffer"
        Buffer["History Stack<br/>[{nodes, connections, groups}]"]
        CurrentIndex["currentIndex: number"]
    end
    
    subgraph "Operations"
        Save["saveToHistory()<br/>Debounced 1s"]
        Undo["undo()<br/>Return previous state"]
        Redo["redo()<br/>Return next state"]
    end
    
    useHistory --> Buffer
    useHistory --> CurrentIndex
    
    Save --> Buffer
    Undo --> Buffer
    Redo --> Buffer
    
    Buffer --> RestoreState["EditorStore.setNodes()<br/>EditorStore.setConnections()<br/>EditorStore.setGroups()"]
```

**Debounced Save:**

[App.tsx:626-645]() implements debounced history saving:

```typescript
const debouncedSaveHistoryRef = useRef<NodeJS.Timeout | null>(null);
const debouncedSaveHistory = useCallback(() => {
  if (debouncedSaveHistoryRef.current) {
    clearTimeout(debouncedSaveHistoryRef.current);
  }
  debouncedSaveHistoryRef.current = setTimeout(() => {
    saveHistory();
    debouncedSaveHistoryRef.current = null;
  }, 1000); // 1 second debounce
}, [saveHistory]);

// Cleanup on unmount
useEffect(() => {
  return () => {
    if (debouncedSaveHistoryRef.current) {
      clearTimeout(debouncedSaveHistoryRef.current);
      saveHistory();
    }
  };
}, [saveHistory]);
```

**Undo Implementation:**

[App.tsx:647-654]() shows the undo operation:

```typescript
const undo = useCallback(() => {
  const prevState = historyManager.undo();
  if (prevState) {
    setNodes(prevState.nodes);
    setConnections(prevState.connections);
    setGroups(prevState.groups);
  }
}, [historyManager]);
```

**Sources:** [App.tsx:102-104](), [App.tsx:613-654](), [hooks/useHistory.ts]()

## Performance Optimization

### Node Query System

To avoid passing entire arrays to child components and causing unnecessary re-renders, the platform uses a query system with refs:

```mermaid
graph TB
    subgraph "Problem: Prop Drilling"
        PassArray["Pass nodes[] to<br/>100+ Node components"]
        ReRender["Every node re-renders<br/>on any array change"]
    end
    
    subgraph "Solution: Query System"
        CreateQuery["createNodeQuery(nodesRef)"]
        QueryFunc["nodeQuery.getNodeById(id)<br/>nodeQuery.getConnectedNodes(id)"]
        RefAccess["Direct ref access<br/>No re-render trigger"]
    end
    
    PassArray --> ReRender
    CreateQuery --> QueryFunc
    QueryFunc --> RefAccess
    
    style PassArray fill:#333,stroke:#666,stroke-width:2px
    style CreateQuery fill:#333,stroke:#666,stroke-width:2px
```

**Implementation:**

[App.tsx:164-175]() creates the query system:

```typescript
const nodesRef = useRef(nodes);
const connectionsRef = useRef(connections);
const groupsRef = useRef(groups);

// Performance optimization: Create lightweight node query function
// Avoid passing entire nodes array causing all nodes to re-render
const nodeQuery = useRef(createNodeQuery(nodesRef));

useEffect(() => {
  nodesRef.current = nodes;
  connectionsRef.current = connections;
  groupsRef.current = groups;
}, [nodes, connections, groups]);
```

**Sources:** [App.tsx:164-222](), [hooks/usePerformanceOptimization.ts]()

### Viewport Culling

The platform implements viewport culling to render only visible nodes:

[App.tsx:149-157]() shows viewport culling usage:

```typescript
const windowSize = useWindowSize();
const visibleNodes = useViewportCulling(
  nodes,
  canvas.pan,
  canvas.scale,
  windowSize.width,
  windowSize.height
);
```

Only `visibleNodes` are rendered in the canvas, dramatically improving performance for large workflows.

**Sources:** [App.tsx:149-157](), [hooks/useViewportCulling.ts]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Node.tsx
- types.ts

</details>



This page documents the comprehensive TypeScript type system that defines the data model for the AIYOU platform. All types are defined in `types.ts`() and form the foundation for node-based workflows, AI service integration, and state management.

For information about how these types are used in runtime state management, see [State Management](#2.2). For details on node behavior and validation rules, see [Node System](#2.1).

---

## Overview

The type system provides strong typing for:

- **18+ node types** with specialized data structures
- **Workflow persistence** and serialization schemas
- **AI service configurations** (LLM providers, video platforms, storage)
- **Complex domain entities** (characters, storyboards, video tasks)
- **Runtime state tracking** (status, progress, errors)

All types are exported from a single file for consistency and are designed to support both in-memory state and database persistence.

**Sources:** [types.ts:1-637]()

---

## Core Enumerations

### NodeType Enum

The `NodeType` enum defines all 18 node types available in the platform, organized into five functional categories:

```typescript
export enum NodeType {
  // Input & Analysis
  PROMPT_INPUT = 'PROMPT_INPUT',
  VIDEO_ANALYZER = 'VIDEO_ANALYZER',
  IMAGE_EDITOR = 'IMAGE_EDITOR',
  
  // Script Generation
  SCRIPT_PLANNER = 'SCRIPT_PLANNER',
  SCRIPT_EPISODE = 'SCRIPT_EPISODE',
  DRAMA_ANALYZER = 'DRAMA_ANALYZER',
  DRAMA_REFINED = 'DRAMA_REFINED',
  
  // Character Design
  CHARACTER_NODE = 'CHARACTER_NODE',
  STYLE_PRESET = 'STYLE_PRESET',
  
  // Storyboard
  STORYBOARD_GENERATOR = 'STORYBOARD_GENERATOR',
  STORYBOARD_IMAGE = 'STORYBOARD_IMAGE',
  STORYBOARD_SPLITTER = 'STORYBOARD_SPLITTER',
  STORYBOARD_VIDEO_GENERATOR = 'STORYBOARD_VIDEO_GENERATOR',
  STORYBOARD_VIDEO_CHILD = 'STORYBOARD_VIDEO_CHILD',
  
  // Video Generation
  SORA_VIDEO_GENERATOR = 'SORA_VIDEO_GENERATOR',
  SORA_VIDEO_CHILD = 'SORA_VIDEO_CHILD',
  VIDEO_EDITOR = 'VIDEO_EDITOR',
  
  // Legacy/Deprecated
  IMAGE_GENERATOR = 'IMAGE_GENERATOR',
  VIDEO_GENERATOR = 'VIDEO_GENERATOR',
  AUDIO_GENERATOR = 'AUDIO_GENERATOR',
}
```

**Sources:** [types.ts:32-53]()

### NodeStatus Enum

Tracks the execution state of each node:

```typescript
export enum NodeStatus {
  IDLE = 'IDLE',        // Not yet executed
  WORKING = 'WORKING',  // Currently processing
  SUCCESS = 'SUCCESS',  // Completed successfully
  ERROR = 'ERROR',      // Failed with error
}
```

**Sources:** [types.ts:55-60]()

### Supporting Enums

| Enum | Purpose | Values | Location |
|------|---------|--------|----------|
| `VideoGenerationMode` | Video generation strategies | `DEFAULT`, `CONTINUE`, `CUT`, `FIRST_LAST_FRAME`, `CHARACTER_REF` | [types.ts:62]() |
| `StoryboardGridType` | Grid layout options | `'6'`, `'9'`, `'16'`, `'25'` | [types.ts:65]() |
| `StoryboardResolution` | Output quality | `'1k'`, `'2k'`, `'4k'` | [types.ts:68]() |

**Sources:** [types.ts:62-78]()

---

## Node System Types Hierarchy

### Type Relationship Diagram

```mermaid
graph TB
    subgraph "Core Node Types"
        AppNode["AppNode"]
        NodeType["NodeType (enum)"]
        NodeStatus["NodeStatus (enum)"]
        Connection["Connection"]
        Group["Group"]
        Workflow["Workflow"]
    end
    
    subgraph "AppNode.data Union"
        ScriptData["Script Fields<br/>scriptTheme, scriptOutline, etc."]
        CharacterData["Character Fields<br/>generatedCharacters, characterConfigs"]
        StoryboardData["Storyboard Fields<br/>storyboardShots, episodeStoryboard"]
        VideoData["Video Fields<br/>videoUri, taskGroups, sora2Config"]
        ImageData["Image Fields<br/>image, storyboardGridImages"]
    end
    
    subgraph "Specialized Structures"
        CharacterProfile["CharacterProfile"]
        StoryboardShot["StoryboardShot"]
        DetailedStoryboardShot["DetailedStoryboardShot"]
        SplitStoryboardShot["SplitStoryboardShot"]
        SoraTaskGroup["SoraTaskGroup"]
        EpisodeStoryboard["EpisodeStoryboard"]
    end
    
    subgraph "Configuration Types"
        LLMProviderConfig["LLMProviderConfig"]
        SoraStorageConfig["SoraStorageConfig"]
        OSSConfig["OSSConfig"]
        Sora2UserConfig["Sora2UserConfig"]
        GridConfig["GridConfig"]
    end
    
    AppNode -->|"type: NodeType"| NodeType
    AppNode -->|"status: NodeStatus"| NodeStatus
    AppNode -->|"data: {...}"| ScriptData
    AppNode -->|"data: {...}"| CharacterData
    AppNode -->|"data: {...}"| StoryboardData
    AppNode -->|"data: {...}"| VideoData
    AppNode -->|"data: {...}"| ImageData
    
    CharacterData -->|"generatedCharacters[]"| CharacterProfile
    StoryboardData -->|"storyboardShots[]"| StoryboardShot
    StoryboardData -->|"episodeStoryboard"| EpisodeStoryboard
    StoryboardData -->|"splitShots[]"| SplitStoryboardShot
    VideoData -->|"taskGroups[]"| SoraTaskGroup
    
    EpisodeStoryboard -->|"shots[]"| DetailedStoryboardShot
    SoraTaskGroup -->|"splitShots[]"| SplitStoryboardShot
    SoraTaskGroup -->|"sora2Config"| Sora2UserConfig
    
    Workflow -->|"nodes[]"| AppNode
    Workflow -->|"connections[]"| Connection
    Workflow -->|"groups[]"| Group
    
    Connection -->|"from/to"| AppNode
    Group -.contains.-> AppNode
```

**Sources:** [types.ts:32-392](), [types.ts:394-424]()

---

## AppNode Interface

The `AppNode` interface is the core type representing all nodes in the workflow graph. It uses a discriminated union pattern where the `type` field determines which `data` fields are relevant.

### Base Structure

```typescript
interface AppNode {
  // Identity
  id: string;                    // Unique identifier (e.g., "n-1234567890-123")
  type: NodeType;                // Discriminator for data fields
  
  // Position & Size
  x: number;
  y: number;
  width?: number;                // Default: 420px
  height?: number;               // Auto-calculated or custom
  
  // Display
  title: string;                 // Localized display name
  
  // Execution State
  status: NodeStatus;            // IDLE | WORKING | SUCCESS | ERROR
  
  // Type-Specific Data
  data: { /* 50+ optional fields */ };
  
  // Graph Topology
  inputs: string[];              // IDs of upstream nodes
}
```

**Key Characteristics:**

- **Position-based layout**: `x`, `y` are world coordinates on infinite canvas
- **Dynamic sizing**: `width`/`height` can be customized or auto-calculated via `getApproxNodeHeight()`
- **Status tracking**: Each node maintains its own execution state
- **Type safety**: The `type` field should guide which `data` fields are accessed

**Sources:** [types.ts:198-392]()

### AppNode.data Field Structure

The `data` object contains 50+ optional fields organized by functional domain. This design allows a single interface to support all node types while maintaining type safety through TypeScript's structural typing.

#### Common Fields (All Node Types)

| Field | Type | Purpose |
|-------|------|---------|
| `prompt` | `string` | User input text prompt |
| `model` | `string` | Selected AI model identifier |
| `error` | `string` | Error message if status is ERROR |
| `progress` | `number` | Progress percentage (0-100) |
| `statusMessage` | `string` | Human-readable status update |

**Sources:** [types.ts:207-221]()

#### Media Output Fields

| Field | Type | Usage |
|-------|------|-------|
| `image` | `string` | Base64 or URL of primary image |
| `images` | `string[]` | Multiple image outputs |
| `videoUri` | `string` | Primary video URL |
| `videoUris` | `string[]` | Multiple video outputs |
| `audioUri` | `string` | Audio file URL or Base64 |
| `videoUrl` | `string` | Alias for `videoUri` |

**Sources:** [types.ts:210-217](), [types.ts:326]()

---

## Node Type-Specific Data Fields

### Script Generation Fields

Used by `SCRIPT_PLANNER`, `SCRIPT_EPISODE`, `DRAMA_ANALYZER`, `DRAMA_REFINED`:

```typescript
// SCRIPT_PLANNER
scriptTheme?: string;              // e.g., "科幻冒险"
scriptGenre?: string;              // e.g., "动作"
scriptSetting?: string;            // e.g., "未来都市"
scriptVisualStyle?: 'REAL' | 'ANIME' | '3D';
scriptEpisodes?: number;           // 5-50
scriptDuration?: number;           // 1-5 minutes
scriptOutline?: string;            // Generated markdown outline

// SCRIPT_EPISODE
selectedChapter?: string;          // Chapter from outline
episodeSplitCount?: number;        // 1-10 episodes
episodeModificationSuggestion?: string;
generatedEpisodes?: Array<{        // Output episodes
  title: string;
  content: string;
  characters: string;
}>;

// DRAMA_ANALYZER
dramaName?: string;
dramaIntroduction?: string;
worldview?: string;
logicalConsistency?: string;
extensibility?: string;
characterTags?: string;
protagonistArc?: string;
audienceResonance?: string;
artStyle?: string;
selectedFields?: string[];         // Fields to pass downstream

// DRAMA_REFINED
refinedContent?: string | {
  characterTags?: string[];
  artStyle?: string;
  [key: string]: any;
};
```

**Sources:** [types.ts:226-243](), [types.ts:281-292](), [types.ts:310-311]()

### Character Generation Fields

Used by `CHARACTER_NODE`:

```typescript
extractedCharacterNames?: string[];           // Auto-extracted from script
characterConfigs?: Record<string, {           // Per-character generation method
  method: 'AI_AUTO' | 'AI_CUSTOM' | 'LIBRARY';
  customPrompt?: string;
  libraryId?: string;
}>;
generatedCharacters?: CharacterProfile[];     // Generated character data
```

The `CharacterProfile` interface (detailed below) contains profile data, expression sheets, three-view sheets, and per-task status tracking.

**Sources:** [types.ts:248-254]()

### Storyboard Fields

Used by `STORYBOARD_GENERATOR`, `STORYBOARD_IMAGE`, `STORYBOARD_SPLITTER`:

```typescript
// STORYBOARD_GENERATOR (shot descriptions)
storyboardCount?: number;           // 5-20 shots
storyboardDuration?: number;        // 2-10s per shot
storyboardStyle?: 'REAL' | 'ANIME' | '3D';
storyboardShots?: StoryboardShot[];

// STORYBOARD_IMAGE (grid image generation)
storyboardGridImages?: string[];    // Array of grid images (multi-page support)
storyboardGridType?: '6' | '9' | '16' | '25';
storyboardPanelOrientation?: '16:9' | '9:16';
storyboardResolution?: '1k' | '2k' | '4k';
storyboardCurrentPage?: number;     // 0-based page index
storyboardTotalPages?: number;

// STORYBOARD_SPLITTER (shot extraction)
selectedSourceNodes?: string[];     // STORYBOARD_IMAGE node IDs
splitShots?: SplitStoryboardShot[];
isSplitting?: boolean;

// Episode breakdown (PROMPT_INPUT nodes)
episodeStoryboard?: EpisodeStoryboard;
```

**Sources:** [types.ts:244-247](), [types.ts:265-279]()

### Video Generation Fields

#### Sora Video Generator Fields

Used by `SORA_VIDEO_GENERATOR` and `SORA_VIDEO_CHILD`:

```typescript
// SORA_VIDEO_GENERATOR (parent node)
taskGroups?: SoraTaskGroup[];       // Array of video generation tasks
sora2Config?: Sora2UserConfig;      // Global Sora2 settings
currentTaskId?: string;             // Active task being polled

// SORA_VIDEO_CHILD (result node)
parentId?: string;                  // Parent SORA_VIDEO_GENERATOR ID
provider?: 'yunwu' | 'sutu' | 'yijiapi' | 'kie' | 'dayuapi';
soraTaskId?: string;                // API task ID (deprecated, use taskGroupId)
taskGroupId?: string;               // Task group ID
taskNumber?: number;                // Task sequence number
soraPrompt?: string;                // Sora prompt text
videoUrlWatermarked?: string;       // Watermarked video URL
isCompliant?: boolean;
violationReason?: string;
locallySaved?: boolean;
```

**Sources:** [types.ts:293-309]()

#### Storyboard Video Generator Fields

Used by `STORYBOARD_VIDEO_GENERATOR` and `STORYBOARD_VIDEO_CHILD`:

```typescript
// STORYBOARD_VIDEO_GENERATOR (parent)
availableShots?: SplitStoryboardShot[];
selectedShotIds?: string[];
selectedShotIndex?: number;
characterData?: Array<any>;
generatedPrompt?: string;
promptModified?: boolean;
selectedPlatform?: string;          // 'yunwuapi', 'official', 'custom'
selectedModel?: string;             // 'veo', 'luma', 'runway', etc.
subModel?: string;                  // 'veo3.1-fast', 'ray-v2', etc.
enableImageFusion?: boolean;
fusionLayout?: 'grid' | 'horizontal' | 'vertical';
fusionColumns?: number;
includeCharacterViews?: boolean;
fusedImage?: string;                // Base64 fused image
fusedImageUrl?: string;             // Uploaded OSS URL
isLoadingFusion?: boolean;
childNodeIds?: string[];

// STORYBOARD_VIDEO_CHILD (result)
platformInfo?: {
  platformCode: string;
  modelName: string;
};
modelConfig?: {
  aspect_ratio: string;
  duration: string;
  quality: string;
};
promptExpanded?: boolean;
```

**Sources:** [types.ts:343-370]()

### Image Generation Fields

```typescript
imageCount?: number;               // 1-4 images
negativePrompt?: string;           // Inverse prompt
inputImages?: string[];            // Reference images
```

**Sources:** [types.ts:211-212](), [types.ts:322-323]()

### Video Strategy Fields

Used by `VIDEO_GENERATOR` for advanced strategies:

```typescript
generationMode?: VideoGenerationMode;  // DEFAULT | CONTINUE | CUT | etc.
selectedFrame?: string;                // Raw captured frame
croppedFrame?: string;                 // Edited/cropped frame
aspectRatio?: string;                  // '16:9', '4:3', etc.
resolution?: string;                   // '1080p', '4k'
duration?: number;                     // Duration in seconds
```

**Sources:** [types.ts:257-260](), [types.ts:222-224]()

---

## Specialized Data Structures

### CharacterProfile Interface

Represents a complete character design with profile, expressions, and views:

```typescript
interface CharacterProfile {
  // Identity
  id: string;
  name: string;
  alias?: string;
  roleType?: 'main' | 'supporting';
  
  // Profile Data
  basicStats?: string;              // "26岁, 女..."
  profession?: string;
  appearance?: string;              // Generation prompt
  personality?: string;
  motivation?: string;
  values?: string;
  weakness?: string;
  relationships?: string;
  habits?: string;
  interests?: string;
  
  // Generated Assets
  expressionSheet?: string;         // Base64 9-grid image
  threeViewSheet?: string;          // Base64 3-view image
  rawProfileData?: any;             // Full LLM response
  
  // Regeneration Prompts (stored for retry)
  expressionPromptZh?: string;
  expressionPromptEn?: string;
  threeViewPromptZh?: string;
  threeViewPromptEn?: string;
  
  // Overall Status
  status?: 'IDLE' | 'GENERATING' | 'SUCCESS' | 'ERROR';
  error?: string;
  isSaved?: boolean;
  
  // Individual Task Status (fine-grained tracking)
  profileStatus?: 'PENDING' | 'GENERATING' | 'SUCCESS' | 'FAILED';
  expressionStatus?: 'PENDING' | 'GENERATING' | 'SUCCESS' | 'FAILED';
  threeViewStatus?: 'PENDING' | 'GENERATING' | 'SUCCESS' | 'FAILED';
  
  // Task Flags
  isGeneratingExpression?: boolean;
  isGeneratingThreeView?: boolean;
  
  // Individual Task Errors
  expressionError?: string;
  threeViewError?: string;
}
```

**Key Features:**

- **Bilingual prompts**: Stores both Chinese and English versions for regeneration
- **Granular status tracking**: Separate status for profile, expression, and three-view
- **Asset persistence**: Base64 images stored directly in the structure
- **Raw data preservation**: `rawProfileData` allows future feature extraction

**Sources:** [types.ts:159-196]()

---

### Storyboard Shot Types

#### StoryboardShot (Basic)

Used by `STORYBOARD_GENERATOR` for shot descriptions:

```typescript
interface StoryboardShot {
  id: string;
  subject: string;              // Main subject
  scene: string;                // Scene description
  camera: string;               // Camera setup
  lighting: string;             // Lighting description
  dynamics: string;             // Movement/action
  audio: string;                // Sound description
  style: string;                // Visual style
  negative: string;             // Negative prompt
  imageUrl?: string;            // Generated image URL
  duration?: number;            // Shot duration in seconds
  visualDescription?: string;   // Detailed visual description
}
```

**Sources:** [types.ts:79-92]()

#### DetailedStoryboardShot

Used by `PROMPT_INPUT` nodes for episode breakdowns with professional film terminology:

```typescript
interface DetailedStoryboardShot {
  id: string;
  shotNumber: number;
  duration: number;             // 3-5 seconds
  
  // Basic Info
  scene: string;
  characters: string[];
  
  // Camera Info (标准影视术语)
  shotSize: string;             // 景别：大远景/远景/全景/中景/中近景/近景/特写/大特写
  cameraAngle: string;          // 拍摄角度：视平/高位俯拍/低位仰拍/斜拍/越肩/鸟瞰
  cameraMovement: string;       // 运镜方式：固定/横移/俯仰/横摇/升降/轨道推拉/变焦推拉/正跟随/倒跟随/环绕/滑轨横移
  
  // Content
  visualDescription: string;
  dialogue: string;
  
  // Effects
  visualEffects: string;
  audioEffects: string;
  
  // Timeline
  startTime: number;            // Seconds
  endTime: number;              // Seconds
}
```

**Sources:** [types.ts:95-120]()

#### SplitStoryboardShot

Created by `STORYBOARD_SPLITTER` from grid images:

```typescript
interface SplitStoryboardShot {
  // Identity
  id: string;
  shotNumber: number;
  
  // Source Tracking
  sourceNodeId: string;         // STORYBOARD_IMAGE node ID
  sourcePage: number;           // 0-based page index
  panelIndex: number;           // Panel in grid (0-8 for 9-grid, etc.)
  splitImage: string;           // Base64 of individual panel
  
  // Resolution Metadata
  sourceResolution?: '1k' | '2k' | '4k';
  sourceDimensions?: { width: number; height: number };
  splitDimensions?: { width: number; height: number };
  
  // Inherited from DetailedStoryboardShot
  scene: string;
  characters: string[];
  shotSize: string;
  cameraAngle: string;
  cameraMovement: string;
  visualDescription: string;
  dialogue: string;
  visualEffects: string;
  audioEffects: string;
  startTime: number;
  endTime: number;
  duration: number;
}
```

**Purpose**: Links generated grid images back to their source metadata, enabling downstream video generation with both visual reference (split image) and textual context (shot description).

**Sources:** [types.ts:131-157]()

---

### SoraTaskGroup Interface

Represents a batch of shots being processed as a single Sora video generation task:

```typescript
interface SoraTaskGroup {
  // Identity
  id: string;
  taskNumber: number;           // Sequential task number
  
  // Shot Composition
  totalDuration: number;        // Total seconds
  shotIds: string[];            // IDs of included shots
  splitShots: SplitStoryboardShot[];  // Full shot data
  
  // Model Configuration
  soraModelId?: string;         // Sora model ID
  sora2Config?: Sora2UserConfig;
  
  // Prompt
  soraPrompt: string;
  promptGenerated: boolean;
  promptModified?: boolean;     // User edited flag
  
  // Reference Image
  referenceImage?: string;      // Fused image URL or Base64
  imageFused: boolean;
  
  // Provider
  provider?: 'yunwu' | 'sutu' | 'yijiapi' | 'kie' | 'dayuapi';
  
  // Generation State
  generationStatus: 'idle' | 'prompt_ready' | 'image_fused' | 
                    'uploading' | 'generating' | 'completed' | 'failed';
  soraTaskId?: string;
  progress?: number;            // 0-100
  videoUrl?: string;
  videoUrlWatermarked?: string;
  videoFilePath?: string;       // Local path
  videoMetadata?: {
    duration: number;
    resolution: string;
    fileSize: number;
    createdAt: Date;
  };
  error?: string;
  
  // Sensitive Word Filtering
  isRemovingSensitiveWords?: boolean;
  removeSensitiveWordsSuccess?: boolean;
  removeSensitiveWordsError?: string;
  removeSensitiveWordsProgress?: string;
}
```

**State Machine Flow**:
```
idle → prompt_ready → image_fused → uploading → generating → completed
                                                            ↘ failed
```

**Sources:** [types.ts:458-503]()

---

## Configuration Types

### LLM Provider Configuration

```typescript
type LLMProviderType = 'gemini' | 'yunwu' | 'custom';

interface LLMProviderConfig {
  provider: LLMProviderType;
  geminiApiKey?: string;        // Google Gemini official
  yunwuApiKey?: string;         // Yunwu proxy
  customApiUrl?: string;        // Custom endpoint
  customApiKey?: string;        // Custom API key
}
```

**Purpose**: Allows switching between official Gemini API, third-party proxy (Yunwu), or custom-hosted endpoints. Stored in `localStorage` as `LLM_API_PROVIDER` and related keys.

**Sources:** [types.ts:10-30]()

### Sora Storage Configuration

```typescript
interface SoraStorageConfig {
  // Legacy Field (backward compatibility)
  apiKey?: string;              // Shared with sutuApiKey
  
  // Provider Selection
  provider?: 'sutu' | 'yunwu' | 'dayuapi' | 'kie' | 'yijiapi';
  
  // Individual Provider Keys
  sutuApiKey?: string;          // 速推 API
  yunwuApiKey?: string;         // 云雾 API (Sora official)
  dayuapiApiKey?: string;       // 大洋芋 API
  kieApiKey?: string;           // KIE AI API
  yijiapiApiKey?: string;       // 一加 API
  
  // Video Platform Keys (for STORYBOARD_VIDEO_GENERATOR)
  videoPlatformKeys?: {
    yunwuapi?: string;          // 云雾API平台（多模型聚合）
    // Future: official?, custom?, etc.
  };
}
```

**Storage Location**: `localStorage` key `sora_storage_config`

**Sources:** [types.ts:505-534]()

### OSS Configuration

```typescript
interface OSSConfig {
  provider: 'imgbb' | 'tencent' | 'aliyun';
  
  // ImgBB Specific
  imgbbApiKey?: string;
  imgbbExpiration?: number;     // Seconds, 0 = permanent
  
  // Tencent Cloud / Aliyun Specific
  bucket?: string;
  region?: string;
  accessKey?: string;
  secretKey?: string;
}
```

**Purpose**: Configures cloud storage for uploading reference images before video generation. Required for Sora providers that need publicly accessible image URLs.

**Sources:** [types.ts:536-546]()

### Sora2 User Configuration

```typescript
interface Sora2UserConfig {
  aspect_ratio: '16:9' | '9:16';
  duration: '10' | '15' | '25';  // Seconds
  hd: boolean;
}
```

Stored in `SoraTaskGroup.sora2Config` and `AppNode.data.sora2Config`.

**Sources:** [types.ts:452-456]()

### Grid Configuration

```typescript
interface GridConfig {
  gridType: '6' | '9' | '16' | '25';
  shotsPerGrid: number;
  gridLayout: '2x3' | '3x3' | '4x4' | '5x5';
  cols: number;
  rows: number;
}
```

Calculated dynamically by `getGridConfig()` in `services/storyboardConfig.ts`().

**Sources:** [types.ts:71-77]()

---

## Workflow and Graph Types

### Connection Interface

```typescript
interface Connection {
  id?: string;                  // Optional unique ID
  from: string;                 // Source node ID
  to: string;                   // Target node ID
}
```

**Usage**: Stored in `connections[]` arrays. The `to` node's `inputs[]` array duplicates this relationship for O(1) parent lookups.

**Sources:** [types.ts:403-407]()

### Group Interface

```typescript
interface Group {
  id: string;
  x: number;
  y: number;
  width: number;
  height: number;
  title: string;
}
```

**Purpose**: Visual grouping container for organizing nodes on the canvas. Does not enforce connection constraints.

**Sources:** [types.ts:394-401]()

### Workflow Interface

```typescript
interface Workflow {
  id: string;
  title: string;
  thumbnail: string;            // Base64 or URL
  nodes: AppNode[];
  connections: Connection[];
  groups: Group[];
  projectId?: string;           // Backend project ID for sync
}
```

**Serialization**: Workflows are JSON-serializable and stored in:
- `localStorage` (key: `workflows`)
- Backend database (via `syncMiddleware`)
- Export files (`.aiyou.json`)

**Sources:** [types.ts:416-424]()

---

## Type System Architecture Diagram

```mermaid
graph TB
    subgraph "localStorage Schema"
        LSLLM["LLM_API_PROVIDER<br/>GEMINI_API_KEY<br/>YUNWU_API_KEY<br/>CUSTOM_API_URL<br/>CUSTOM_API_KEY"]
        LSSora["sora_storage_config<br/>(SoraStorageConfig)"]
        LSOSS["sora_oss_config<br/>(OSSConfig)"]
        LSWorkflows["workflows<br/>(Workflow[])"]
    end
    
    subgraph "Runtime State (Zustand)"
        EditorStore["EditorStore<br/>nodes: AppNode[]<br/>connections: Connection[]<br/>groups: Group[]"]
        UIStore["UIStore<br/>Modal states<br/>Panel visibility"]
    end
    
    subgraph "Type Definitions (types.ts)"
        NodeTypeEnum["NodeType enum<br/>18 variants"]
        NodeStatusEnum["NodeStatus enum<br/>4 states"]
        AppNodeInterface["AppNode interface<br/>Base + 50+ data fields"]
        CharProfileInterface["CharacterProfile<br/>Profile + Assets + Status"]
        SoraTaskGroupInterface["SoraTaskGroup<br/>Shots + Prompt + Status"]
        StoryboardTypes["StoryboardShot<br/>DetailedStoryboardShot<br/>SplitStoryboardShot"]
        ConfigTypes["LLMProviderConfig<br/>SoraStorageConfig<br/>OSSConfig"]
        WorkflowInterface["Workflow<br/>Nodes + Connections + Groups"]
    end
    
    subgraph "Services (Type Consumers)"
        GeminiService["geminiService.ts<br/>Uses: AppNode.data<br/>CharacterProfile"]
        SoraService["soraService.ts<br/>Uses: SoraTaskGroup<br/>SoraStorageConfig"]
        CharHandler["characterActionHandler.ts<br/>Uses: CharacterProfile"]
        NodeActions["useNodeActions.ts<br/>Consumes: AppNode<br/>All data fields"]
    end
    
    LSLLM -.persisted.-> ConfigTypes
    LSSora -.persisted.-> ConfigTypes
    LSOSS -.persisted.-> ConfigTypes
    LSWorkflows -.persisted.-> WorkflowInterface
    
    EditorStore -->|"state: AppNode[]"| AppNodeInterface
    EditorStore -->|"state: Connection[]"| WorkflowInterface
    
    AppNodeInterface -->|"type"| NodeTypeEnum
    AppNodeInterface -->|"status"| NodeStatusEnum
    AppNodeInterface -->|"data.generatedCharacters"| CharProfileInterface
    AppNodeInterface -->|"data.taskGroups"| SoraTaskGroupInterface
    AppNodeInterface -->|"data.splitShots"| StoryboardTypes
    
    WorkflowInterface -->|"nodes[]"| AppNodeInterface
    
    GeminiService -->|"reads/writes"| AppNodeInterface
    GeminiService -->|"creates"| CharProfileInterface
    SoraService -->|"reads/writes"| SoraTaskGroupInterface
    SoraService -->|"loads"| ConfigTypes
    CharHandler -->|"mutates"| CharProfileInterface
    NodeActions -->|"dispatches"| AppNodeInterface
```

**Sources:** [types.ts:1-637](), [stores/editor.store.ts](), [stores/ui.store.ts]()

---

## Type Safety Patterns

### Discriminated Unions

The `AppNode` interface uses the `type` field as a discriminator. TypeScript's type narrowing allows safe access to type-specific fields:

```typescript
if (node.type === NodeType.CHARACTER_NODE) {
  // Safe to access node.data.generatedCharacters
  const chars = node.data.generatedCharacters || [];
}

if (node.type === NodeType.SORA_VIDEO_GENERATOR) {
  // Safe to access node.data.taskGroups
  const tasks = node.data.taskGroups || [];
}
```

**Implementation Example**: [App.tsx:339-518]() (Sora polling restoration logic)

### Optional Chaining for Data Fields

Since all `data` fields are optional, code consistently uses optional chaining:

```typescript
const prompt = node.data.soraPrompt ?? '';
const shots = node.data.splitShots || [];
const status = node.data.taskGroups?.[0]?.generationStatus;
```

**Sources:** Throughout codebase, especially [handlers/useNodeActions.ts]()

### Status Enums for State Machines

Status fields use string literal unions for type-safe state tracking:

```typescript
type GenerationStatus = 'idle' | 'prompt_ready' | 'image_fused' | 
                        'uploading' | 'generating' | 'completed' | 'failed';
```

This enables exhaustive switch statements and prevents typos.

**Sources:** [types.ts:484](), [types.ts:183-195]()

---

## Type Evolution and Backward Compatibility

### Deprecated Fields

Some fields are marked deprecated but retained for backward compatibility:

- `AppNode.data.storyboardGridImage` → use `storyboardGridImages[]` (multi-page support)
- `AppNode.data.soraTaskId` → use `taskGroupId` (hierarchical task management)
- `SoraStorageConfig.apiKey` → duplicates `sutuApiKey`

**Pattern**: New code uses the updated fields; old fields populated for read-only compatibility.

**Sources:** [types.ts:269](), [types.ts:296](), [types.ts:506]()

### Extensibility Fields

Several interfaces include catch-all fields for future features:

- `CharacterProfile.rawProfileData?: any` - stores full LLM response
- `AppNode.data.videoMetadata?: any` - extensible video metadata
- `DramaRefined.refinedContent?: string | { ... }` - flexible output format

**Sources:** [types.ts:176](), [types.ts:216](), [types.ts:311]()

---

## Summary

The AIYOU type system provides:

1. **Strong typing** for 18 node types through a discriminated union pattern
2. **50+ optional data fields** in `AppNode.data` supporting all node variants
3. **Specialized structures** for characters, storyboards, and video tasks
4. **Configuration schemas** for LLM providers, storage, and AI services
5. **Workflow persistence** through serializable JSON schemas
6. **Backward compatibility** via deprecated field retention

All types are centralized in `types.ts`() for consistency and are designed to support both in-memory state management and database persistence through the sync middleware.

**Sources:** [types.ts:1-637](), [App.tsx:17](), [stores/editor.store.ts]()

---

# Page: Node Types Reference

# Node Types Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/nodes/BottomPanel.tsx
- components/nodes/MediaContent.tsx
- components/nodes/index.tsx
- services/llmProviders/geminiProvider.ts
- types.ts

</details>



This page provides a comprehensive reference for all node types available in the AIYOU platform. Nodes are the fundamental building blocks of the production workflow, where each node type performs a specific function in the content generation pipeline. 

For information about the node system architecture and execution flow, see [Node System](#2.1). For details on how nodes validate connections and manage dependencies, see [Node Validation and Helpers](#3.6). For implementation details of AI service integration within nodes, see [AI Service Integration](#4).

## Node Type Overview

AIYOU provides **21 distinct node types** organized into five functional categories. Each node type is defined in the `NodeType` enum and implements a specific role in the production pipeline, from initial content input through final video export.

### Node Type Hierarchy

The following diagram shows how node types are organized by their functional category and primary purpose:

```mermaid
graph TB
    subgraph InputAnalysis["Input & Analysis Nodes"]
        PROMPT_INPUT["PROMPT_INPUT<br/>Text Input"]
        VIDEO_ANALYZER["VIDEO_ANALYZER<br/>Video Analysis"]
        IMAGE_EDITOR["IMAGE_EDITOR<br/>Image Editing"]
        DRAMA_ANALYZER["DRAMA_ANALYZER<br/>Drama Analysis"]
    end
    
    subgraph ScriptGen["Script Generation Nodes"]
        SCRIPT_PLANNER["SCRIPT_PLANNER<br/>Script Planning"]
        SCRIPT_EPISODE["SCRIPT_EPISODE<br/>Episode Breakdown"]
        DRAMA_REFINED["DRAMA_REFINED<br/>Refined Content"]
    end
    
    subgraph CharacterDesign["Character Design Nodes"]
        CHARACTER_NODE["CHARACTER_NODE<br/>Character Generator"]
        STYLE_PRESET["STYLE_PRESET<br/>Style Templates"]
    end
    
    subgraph Storyboard["Storyboard Nodes"]
        STORYBOARD_GENERATOR["STORYBOARD_GENERATOR<br/>Shot Planning"]
        STORYBOARD_IMAGE["STORYBOARD_IMAGE<br/>Grid Generation"]
        STORYBOARD_SPLITTER["STORYBOARD_SPLITTER<br/>Shot Extraction"]
    end
    
    subgraph VideoGen["Video Generation Nodes"]
        SORA_VIDEO_GENERATOR["SORA_VIDEO_GENERATOR<br/>Sora Pipeline"]
        SORA_VIDEO_CHILD["SORA_VIDEO_CHILD<br/>Sora Output"]
        STORYBOARD_VIDEO_GENERATOR["STORYBOARD_VIDEO_GENERATOR<br/>Multi-Provider Gen"]
        STORYBOARD_VIDEO_CHILD["STORYBOARD_VIDEO_CHILD<br/>Video Output"]
        VIDEO_EDITOR["VIDEO_EDITOR<br/>Video Editing"]
    end
    
    subgraph Legacy["Legacy Nodes"]
        IMAGE_GENERATOR["IMAGE_GENERATOR<br/>Image Gen"]
        VIDEO_GENERATOR["VIDEO_GENERATOR<br/>Video Gen"]
        AUDIO_GENERATOR["AUDIO_GENERATOR<br/>Audio Gen"]
    end
```

Sources: [types.ts:32-53]()

### Node Type Enumeration

All node types are defined in the `NodeType` enum, which serves as the canonical source of truth for node type identifiers throughout the codebase.

| Category | Node Types | Count |
|----------|-----------|-------|
| Input & Analysis | `PROMPT_INPUT`, `VIDEO_ANALYZER`, `IMAGE_EDITOR`, `DRAMA_ANALYZER` | 4 |
| Script Generation | `SCRIPT_PLANNER`, `SCRIPT_EPISODE`, `DRAMA_REFINED` | 3 |
| Character Design | `CHARACTER_NODE`, `STYLE_PRESET` | 2 |
| Storyboard | `STORYBOARD_GENERATOR`, `STORYBOARD_IMAGE`, `STORYBOARD_SPLITTER` | 3 |
| Video Generation | `SORA_VIDEO_GENERATOR`, `SORA_VIDEO_CHILD`, `STORYBOARD_VIDEO_GENERATOR`, `STORYBOARD_VIDEO_CHILD`, `VIDEO_EDITOR` | 5 |
| Legacy | `IMAGE_GENERATOR`, `VIDEO_GENERATOR`, `AUDIO_GENERATOR` | 3 |
| **Total** | | **21** |

Sources: [types.ts:32-53]()

## AppNode Data Structure

Every node instance in the workflow is represented by the `AppNode` interface, which defines the complete state and metadata for a node. The interface consists of several key components:

### Core Node Properties

```mermaid
graph LR
    AppNode["AppNode Interface"]
    
    AppNode --> Identity["Identity<br/>id: string<br/>type: NodeType"]
    AppNode --> Position["Position<br/>x: number<br/>y: number<br/>width?: number<br/>height?: number"]
    AppNode --> State["State<br/>title: string<br/>status: NodeStatus<br/>inputs: string[]"]
    AppNode --> Data["data: object<br/>(type-specific fields)"]
    
    Identity --> NodeType["NodeType enum<br/>21 types"]
    State --> NodeStatus["NodeStatus enum<br/>IDLE | WORKING<br/>SUCCESS | ERROR"]
```

Sources: [types.ts:198-392]()

### Node Data Field Categories

The `data` object within `AppNode` contains type-specific fields that vary based on the node's function. The following table summarizes the major field categories:

| Field Category | Example Fields | Used By Node Types |
|----------------|----------------|-------------------|
| **Prompt & Model** | `prompt`, `model`, `negativePrompt` | All generative nodes |
| **Media Output** | `image`, `images`, `videoUri`, `videoUris`, `audioUri` | All output nodes |
| **Script Data** | `scriptOutline`, `scriptTheme`, `scriptGenre`, `scriptVisualStyle`, `generatedEpisodes` | `SCRIPT_PLANNER`, `SCRIPT_EPISODE` |
| **Character Data** | `extractedCharacterNames`, `characterConfigs`, `generatedCharacters` | `CHARACTER_NODE` |
| **Storyboard Data** | `storyboardShots`, `storyboardGridImages`, `splitShots`, `episodeStoryboard` | Storyboard nodes |
| **Video Config** | `aspectRatio`, `resolution`, `duration`, `quality`, `modelConfig` | Video generation nodes |
| **Task Management** | `taskGroups`, `soraTaskId`, `taskGroupId`, `taskNumber`, `provider` | Sora nodes |
| **UI State** | `progress`, `error`, `statusMessage`, `isLoading`, `isCached` | All nodes |

Sources: [types.ts:207-390]()

## Node Type to Component Mapping

The rendering logic for nodes is distributed across several component files based on node type. The following diagram maps node types to their rendering implementations:

```mermaid
graph TB
    subgraph Routing["Node Component Routing<br/>(index.tsx)"]
        NodeComponent["NodeComponent<br/>Main Entry Point"]
    end
    
    subgraph MediaContent["MediaContent.tsx"]
        PROMPT_INPUT_Render["PROMPT_INPUT<br/>lines 81-424"]
        SCRIPT_PLANNER_Render["SCRIPT_PLANNER<br/>lines 427-463"]
        SCRIPT_EPISODE_Render["SCRIPT_EPISODE<br/>lines 465-482"]
        STORYBOARD_IMAGE_Render["STORYBOARD_IMAGE<br/>lines 483-790"]
        StoryboardVideo["STORYBOARD_VIDEO_GENERATOR<br/>STORYBOARD_VIDEO_CHILD<br/>lines 57-79"]
    end
    
    subgraph BottomPanel["BottomPanel.tsx"]
        DRAMA_ANALYZER_Panel["DRAMA_ANALYZER<br/>lines 69-112"]
        STYLE_PRESET_Panel["STYLE_PRESET<br/>lines 114-184"]
        SORA_VIDEO_Panel["SORA_VIDEO_GENERATOR<br/>lines 186-381"]
        SORA_CHILD_Panel["SORA_VIDEO_CHILD<br/>lines 384-611"]
        StoryboardVideo_Panel["STORYBOARD_VIDEO_GENERATOR<br/>lines 614-857"]
    end
    
    subgraph Specialized["Specialized Components"]
        StoryboardVideoNode["StoryboardVideoNode"]
        StoryboardVideoChildNode["StoryboardVideoChildNode"]
    end
    
    NodeComponent --> MediaContent
    NodeComponent --> BottomPanel
    
    StoryboardVideo --> StoryboardVideoNode
    StoryboardVideo --> StoryboardVideoChildNode
```

Sources: [components/nodes/index.tsx:1-749](), [components/nodes/MediaContent.tsx:1-800](), [components/nodes/BottomPanel.tsx:1-857]()

## Node Configuration System

Each node type has associated configuration that defines its visual appearance, default dimensions, and UI behavior:

### Visual Configuration

The `getNodeConfig()` function maps node types to their visual styling:

```mermaid
graph LR
    getNodeConfig["getNodeConfig()"]
    
    getNodeConfig --> Icons["Icon Mapping"]
    getNodeConfig --> Colors["Color Scheme"]
    getNodeConfig --> Borders["Border Styles"]
    
    Icons --> Type["lucide-react icons<br/>Type, ImageIcon, VideoIcon, etc."]
    Colors --> Tailwind["Tailwind color classes<br/>text-amber-400, text-cyan-400, etc."]
    Borders --> BorderColors["border-amber-500/30, etc."]
```

Sources: [components/nodes/index.tsx:578-594]()

### Dimension Configuration

The `getNodeHeight()` function determines default heights for each node type:

| Node Type | Default Height | Logic |
|-----------|----------------|-------|
| `STORYBOARD_GENERATOR` | `STORYBOARD_NODE_HEIGHT` (constant) | Fixed height for storyboard planning |
| `STORYBOARD_IMAGE` | 600px | Large canvas for grid display |
| `CHARACTER_NODE` | `CHARACTER_NODE_HEIGHT` (constant) | Character sheet layout |
| `DRAMA_ANALYZER` | 600px | Analysis result display |
| `SORA_VIDEO_GENERATOR` | 700px | Task group management UI |
| `SORA_VIDEO_CHILD` | 500px | Video preview + controls |
| `SCRIPT_PLANNER` (with outline) | 500px | Script outline display |
| Fixed-height nodes | `DEFAULT_FIXED_HEIGHT` | `VIDEO_ANALYZER`, `IMAGE_EDITOR`, `PROMPT_INPUT`, `SCRIPT_PLANNER`, `SCRIPT_EPISODE` |
| `AUDIO_GENERATOR` | `AUDIO_NODE_HEIGHT` | Audio waveform display |
| Aspect-ratio nodes | Calculated from aspect ratio | `IMAGE_GENERATOR`, `VIDEO_GENERATOR` |

Sources: [components/nodes/index.tsx:597-612](), [components/nodes/constants.ts:26-30]()

## Node Status Lifecycle

All nodes follow a common status lifecycle defined by the `NodeStatus` enum:

```mermaid
stateDiagram-v2
    [*] --> IDLE: Node created
    IDLE --> WORKING: Action triggered
    WORKING --> SUCCESS: Generation complete
    WORKING --> ERROR: Generation failed
    SUCCESS --> WORKING: Regenerate/Retry
    ERROR --> WORKING: Retry
    SUCCESS --> [*]
    ERROR --> [*]
```

The status values are:
- `IDLE`: Node is ready for input or configuration
- `WORKING`: Node is actively processing (AI generation, API calls, etc.)
- `SUCCESS`: Node has successfully completed its task
- `ERROR`: Node encountered an error during processing

Sources: [types.ts:55-60]()

## Type-Specific Data Interfaces

Several node types utilize specialized data structures defined in `types.ts`:

### Storyboard Shot Structures

| Interface | Purpose | Used By |
|-----------|---------|---------|
| `StoryboardShot` | Basic shot definition with 8 fields | `STORYBOARD_GENERATOR` |
| `DetailedStoryboardShot` | Full shot with camera, timeline, dialogue | `PROMPT_INPUT` (episodeStoryboard) |
| `SplitStoryboardShot` | Individual panel from grid with metadata | `STORYBOARD_SPLITTER`, `STORYBOARD_VIDEO_GENERATOR` |

Sources: [types.ts:79-157]()

### Character Profile Structure

The `CharacterProfile` interface defines a comprehensive character representation with 25+ fields including:
- Basic info: `name`, `alias`, `roleType`, `basicStats`, `profession`
- AI-generated content: `appearance`, `personality`, `motivation`, `values`, `weakness`
- Generated assets: `expressionSheet` (9-grid), `threeViewSheet` (3-view)
- Regeneration support: Stored prompts for expression and three-view
- Status tracking: Individual task statuses for profile, expression, three-view

Sources: [types.ts:159-196]()

### Task Group Structures

Video generation nodes use specialized task structures:

**`SoraTaskGroup`**: Used by `SORA_VIDEO_GENERATOR` to manage batch video generation with 20+ fields including shot data, Sora model config, reference images, provider settings, and generation status.

**`StoryboardVideoGeneratorData`**: Inline data structure for `STORYBOARD_VIDEO_GENERATOR` with shot selection, multi-provider model config, image fusion settings, and child node management.

Sources: [types.ts:458-503](), [types.ts:555-597]()

## Performance Optimization

The node component implements several performance optimizations:

### Memoization Strategy

The `arePropsEqual()` function uses a multi-tier comparison strategy to minimize unnecessary re-renders:

1. **Fast path**: Reference equality check for `node` object and scalar props
2. **Interaction state**: Check drag/resize/selection states
3. **Critical data keys**: Compare 40+ important `node.data` fields using a constant array
4. **Input arrays**: Deep comparison of `inputs` and `inputAssets`

The critical data keys array is defined at module level to avoid allocation on every comparison.

Sources: [components/nodes/index.tsx:68-166]()

### Memoized Event Handlers

Event handlers are memoized using `useCallback` to maintain referential equality across renders:

```typescript
const handleNodeMouseDown = useCallback((e: React.MouseEvent) => onNodeMouseDown(e, node.id), [onNodeMouseDown, node.id]);
const handleResizeMouseDown = useCallback((e: React.MouseEvent) => onResizeMouseDown(e, node.id, nodeWidth, nodeHeight), [onResizeMouseDown, node.id, nodeWidth, nodeHeight]);
```

Sources: [components/nodes/index.tsx:719-725]()

### Style Object Memoization

Container styles are memoized with `useMemo` to prevent object recreation:

```typescript
const containerStyle = useMemo(() => ({
    left: node.x, top: node.y, width: nodeWidth, height: nodeHeight,
    background: isSelected ? 'rgba(28, 28, 30, 0.85)' : 'rgba(28, 28, 30, 0.6)',
    transition: isInteracting ? 'none' : 'all 0.5s cubic-bezier(0.32, 0.72, 0, 1)',
    backdropFilter: isInteracting ? 'none' : 'blur(24px)',
    willChange: isInteracting ? 'left, top, width, height' : 'auto'
}), [node.x, node.y, nodeWidth, nodeHeight, isSelected, isInteracting]);
```

Sources: [components/nodes/index.tsx:709-716]()

## Code Organization

The node implementation is split across multiple files for maintainability:

| File | Responsibility | Lines |
|------|----------------|-------|
| `components/nodes/index.tsx` | Main node component, memoization, event handling | ~750 |
| `components/nodes/MediaContent.tsx` | Node-specific content rendering | ~3000+ |
| `components/nodes/BottomPanel.tsx` | Node-specific bottom control panels | ~2500+ |
| `components/nodes/constants.ts` | Shared constants (dimensions, colors, options) | ~200 |
| `components/nodes/helpers.tsx` | Utility components (SecureVideo, AudioVisualizer, etc.) | ~400 |
| `components/nodes/types.ts` | TypeScript interfaces for node props and context | ~100 |

Sources: [components/nodes/index.tsx:1-749](), [components/nodes/MediaContent.tsx:1-800](), [components/nodes/BottomPanel.tsx:1-857]()

---

# Page: Input and Analysis Nodes

# Input and Analysis Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/nodes/BottomPanel.tsx
- components/nodes/MediaContent.tsx
- components/nodes/index.tsx
- handlers/useNodeActions.ts
- services/llmProviders/geminiProvider.ts
- services/nodes/storyboardVideoGenerator.service.ts
- services/videoProviders/klingProvider.ts
- types.ts

</details>



Input and Analysis nodes form the foundational entry points for content in the AIYOU workflow system. These nodes are responsible for bringing external content into the pipeline (text prompts, videos, images, drama metadata) and performing initial analysis to extract structured information that downstream nodes can consume.

This page covers the four input/analysis node types: `PROMPT_INPUT`, `VIDEO_ANALYZER`, `IMAGE_EDITOR`, and `DRAMA_ANALYZER`. For script generation nodes that process this input, see [Script Generation Nodes](#3.2). For character extraction from text, see [Character Design Nodes](#3.3).

---

## Node Type Overview

The following table summarizes the input and analysis node types, their primary functions, and key data structures:

| Node Type | Purpose | Primary Input | Primary Output | Status Tracking |
|-----------|---------|---------------|----------------|-----------------|
| `PROMPT_INPUT` | Text content entry and episode storyboard generation | User text prompt | `prompt` string or `episodeStoryboard` object | Can generate detailed storyboards with camera movements |
| `VIDEO_ANALYZER` | Video content analysis via AI | Video file (upload/URL) | `analysis` text description | Analyzes scenes, characters, actions |
| `IMAGE_EDITOR` | Image upload and basic editing | Image file upload | `image` base64/URL | Cropping, reference images |
| `DRAMA_ANALYZER` | Drama/script metadata extraction | Drama name (search query) | Multi-field analysis object | Extracts worldview, character tags, art style |

**Sources:** [types.ts:32-53](), [components/nodes/index.tsx:579-593]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Input Node Layer"
        PI["PROMPT_INPUT<br/>(NodeType.PROMPT_INPUT)"]
        VA["VIDEO_ANALYZER<br/>(NodeType.VIDEO_ANALYZER)"]
        IE["IMAGE_EDITOR<br/>(NodeType.IMAGE_EDITOR)"]
        DA["DRAMA_ANALYZER<br/>(NodeType.DRAMA_ANALYZER)"]
    end
    
    subgraph "Core Services"
        GS["geminiService<br/>generateDetailedStoryboard()"]
        GC["geminiService<br/>generateContent()"]
        ET["extractRefinedTags()"]
        UMS["uploadMediaToServer()"]
    end
    
    subgraph "State Management"
        NodeData["AppNode.data<br/>{prompt, analysis, episodeStoryboard}"]
        EditorStore["useEditorStore<br/>nodes[], connections[]"]
    end
    
    subgraph "Downstream Consumers"
        SE["SCRIPT_EPISODE"]
        SB["STORYBOARD_IMAGE"]
        CN["CHARACTER_NODE"]
        DR["DRAMA_REFINED"]
    end
    
    PI -->|"prompt text"| SE
    PI -->|"generate-storyboard action"| GS
    GS -->|"DetailedStoryboardShot[]"| PI
    PI -->|"episodeStoryboard"| SB
    
    VA -->|"upload video"| UMS
    VA -->|"analyze prompt"| GC
    GC -->|"analysis text"| VA
    
    IE -->|"upload image"| UMS
    IE -->|"image base64/URL"| CN
    
    DA -->|"drama name"| GC
    GC -->|"multi-field analysis"| DA
    DA -->|"extract action"| ET
    ET -->|"create node"| DR
    
    PI -.-> NodeData
    VA -.-> NodeData
    IE -.-> NodeData
    DA -.-> NodeData
    NodeData -.-> EditorStore
```

**Sources:** [handlers/useNodeActions.ts:189-306](), [components/nodes/MediaContent.tsx:81-425](), [services/geminiService.ts]()

---

## PROMPT_INPUT Node

The `PROMPT_INPUT` node serves dual purposes: (1) basic text prompt entry for downstream script/image generation, and (2) episode storyboard breakdown when connected to `SCRIPT_EPISODE` nodes.

### Data Structure

```typescript
// Key fields in AppNode.data for PROMPT_INPUT
{
  prompt?: string;                    // User-entered text content
  episodeStoryboard?: {               // Generated storyboard breakdown
    episodeTitle: string;
    totalDuration: number;            // seconds
    totalShots: number;
    shots: DetailedStoryboardShot[];  // Camera angles, movements, dialogue
    visualStyle: 'REAL' | 'ANIME' | '3D';
  };
  isEpisodeChild?: boolean;           // Flag for episode-generated children
}

// DetailedStoryboardShot structure
interface DetailedStoryboardShot {
  id: string;
  shotNumber: number;
  duration: number;                   // 3-5 seconds per shot
  scene: string;
  characters: string[];
  shotSize: string;                   // 景别: 大远景/远景/全景/中景/特写...
  cameraAngle: string;                // 拍摄角度: 视平/高位俯拍/低位仰拍...
  cameraMovement: string;             // 运镜: 固定/横移/俯仰/升降/环绕...
  visualDescription: string;
  dialogue: string;
  visualEffects: string;
  audioEffects: string;
  startTime: number;
  endTime: number;
}
```

**Sources:** [types.ts:94-157](), [types.ts:198-392]()

### Rendering Modes

The node switches between two rendering modes based on data state:

**Mode 1: Text Input Mode** (default)
- Displays a resizable textarea for prompt entry
- Supports collapse/expand via chevron button
- Auto-commits on blur or Cmd+Enter
- Renders at line [components/nodes/MediaContent.tsx:392-424]()

**Mode 2: Episode Storyboard View**
- Displays when `node.data.episodeStoryboard` exists
- Shows scrollable list of shots with cinematic terminology
- Each shot displays: scene, characters, duration, camera specs, dialogue
- Edit button per shot opens modal editor
- Renders at line [components/nodes/MediaContent.tsx:87-387]()

```mermaid
stateDiagram-v2
    [*] --> TextInput: "Initial State"
    TextInput --> GeneratingStoryboard: "generate-storyboard action"
    GeneratingStoryboard --> StoryboardView: "episodeStoryboard created"
    StoryboardView --> EditingShot: "Edit button clicked"
    EditingShot --> StoryboardView: "Save changes"
    
    note right of GeneratingStoryboard
        Calls generateDetailedStoryboard()
        with episode content + duration
    end note
    
    note right of StoryboardView
        Displays DetailedStoryboardShot[]
        with camera angles, movements
    end note
```

**Sources:** [components/nodes/MediaContent.tsx:81-425]()

### Storyboard Generation Action

When the user triggers the `'generate-storyboard'` action, the following workflow executes:

1. **Extract episode content** from `node.data.prompt` (minimum 50 characters)
2. **Find parent nodes** to determine configured duration and visual style
3. **Call AI service** `generateDetailedStoryboard(title, content, duration, style)`
4. **Create structured storyboard** with camera specifications using film industry terminology
5. **Update node data** with `episodeStoryboard` object

```typescript
// Action handler in useNodeActions.ts:200-259
if (node.type === NodeType.PROMPT_INPUT && promptOverride === 'generate-storyboard') {
  const episodeContent = node.data.prompt || '';
  
  // Find SCRIPT_PLANNER to get duration and visual style
  const plannerNode = nodesRef.current.find(n =>
    n.type === NodeType.SCRIPT_PLANNER &&
    parentEpisodeNode.inputs.includes(n.id)
  );
  
  const configuredDuration = plannerNode?.data.scriptDuration 
    ? plannerNode.data.scriptDuration * 60  // minutes to seconds
    : 60;  // default 1 minute
  
  const visualStyle = plannerNode?.data.scriptVisualStyle || 'ANIME';
  
  const shots = await generateDetailedStoryboard(
    episodeTitle,
    episodeContent,
    estimatedDuration,
    visualStyle
  );
  
  handleNodeUpdate(id, { episodeStoryboard: storyboard });
}
```

**Sources:** [handlers/useNodeActions.ts:200-259]()

### Shot Editing Interface

The storyboard view provides inline shot editing with cinematic controls:

```mermaid
graph LR
    ShotCard["Shot Card Display"]
    EditModal["Edit Modal"]
    Controls["Editing Controls"]
    
    ShotCard -->|"Edit button"| EditModal
    
    EditModal --> Controls
    
    Controls --> SceneInput["scene: text input"]
    Controls --> CharInput["characters: comma-separated"]
    Controls --> DurInput["duration: 1-10s slider"]
    Controls --> ShotSize["shotSize: 8 types<br/>(大远景/远景/全景/中景/近景/特写...)"]
    Controls --> CamAngle["cameraAngle: 6 types<br/>(视平/高位俯拍/低位仰拍/斜拍/越肩/鸟瞰)"]
    Controls --> CamMove["cameraMovement: 11 types<br/>(固定/横移/俯仰/升降/轨道推拉/环绕...)"]
    Controls --> VisDesc["visualDescription: textarea"]
    Controls --> Dialogue["dialogue: textarea"]
    
    EditModal -->|"Save"| RecalcTimes["Recalculate start/end times"]
    RecalcTimes --> UpdateNode["onUpdate with new episodeStoryboard"]
```

The shot editor uses standardized film terminology constants defined in [components/nodes/constants.ts]():

- `SHOT_TYPES`: 8 景别 options (大远景, 远景, 全景, 中景, 中近景, 近景, 特写, 大特写)
- `CAMERA_ANGLES`: 6 拍摄角度 options (视平, 高位俯拍, 低位仰拍, 斜拍, 越肩, 鸟瞰)
- `CAMERA_MOVEMENTS`: 11 运镜方式 options (固定, 横移, 俯仰, 横摇, 升降, 轨道推拉, etc.)

**Sources:** [components/nodes/MediaContent.tsx:170-387](), [components/nodes/constants.ts]()

---

## VIDEO_ANALYZER Node

The `VIDEO_ANALYZER` node accepts video files (upload or URL) and uses AI to generate textual descriptions of the content.

### Data Structure

```typescript
{
  videoUri?: string;        // Base64 or URL of uploaded video
  analysis?: string;        // AI-generated description
  prompt?: string;          // Optional user guidance for analysis
  error?: string;
  progress?: number;
}
```

**Sources:** [types.ts:198-392]()

### Upload and Analysis Flow

```mermaid
sequenceDiagram
    participant User
    participant Node as "VIDEO_ANALYZER Node"
    participant Upload as "uploadMediaToServer()"
    participant Gemini as "geminiService"
    participant Store as "useEditorStore"
    
    User->>Node: "Click upload button"
    Node->>Node: "Open file picker"
    User->>Node: "Select video file"
    Node->>Upload: "uploadMediaToServer(base64, {nodeId, type:'video'})"
    Upload-->>Node: "videoUrl"
    Node->>Store: "onUpdate(id, {videoUri: url})"
    
    User->>Node: "Click analyze button"
    Node->>Gemini: "generateContent(videoUri + prompt)"
    Gemini-->>Node: "analysis text"
    Node->>Store: "onUpdate(id, {analysis})"
```

**Sources:** [components/nodes/helpers.ts](), [services/mediaStorageService.ts]()

### Video Display and Playback

The node uses the `SecureVideo` component wrapper to handle video lifecycle management:

```typescript
// Secure video playback with auto-pause on unmount
<SecureVideo
  ref={mediaRef}
  src={videoBlobUrl}
  className="w-full h-full object-contain"
  onMouseEnter={() => safePlay(mediaRef.current)}
  onMouseLeave={() => safePause(mediaRef.current)}
  controls
  playsInline
  preload="metadata"
/>
```

The node supports both local file loading and remote URLs, with automatic conversion to Blob URLs for performance.

**Sources:** [components/nodes/helpers.tsx](), [components/nodes/index.tsx:389-472]()

---

## IMAGE_EDITOR Node

The `IMAGE_EDITOR` node provides image upload and basic editing capabilities, primarily serving as a reference image provider for downstream generation nodes.

### Data Structure

```typescript
{
  image?: string;           // Base64 or URL of uploaded/edited image
  images?: string[];        // Multiple images if applicable
  prompt?: string;          // Optional prompt for context
  aspectRatio?: string;     // e.g., '16:9', '4:3'
  resolution?: string;      // e.g., '1080p', '4k'
}
```

**Sources:** [types.ts:198-392]()

### Upload Workflow

The image upload follows a similar pattern to video upload but uses instant preview:

```mermaid
graph TD
    ClickUpload["User clicks Upload button"]
    FilePicker["File input opens"]
    FileSelected["User selects image file"]
    ReadFile["FileReader.readAsDataURL()"]
    GetBase64["base64 string generated"]
    UploadServer["uploadMediaToServer(base64)"]
    GetURL["Server returns URL"]
    UpdateNode["onUpdate with image URL"]
    RenderPreview["Node displays image preview"]
    
    ClickUpload --> FilePicker
    FilePicker --> FileSelected
    FileSelected --> ReadFile
    ReadFile --> GetBase64
    GetBase64 --> UploadServer
    UploadServer --> GetURL
    GetURL --> UpdateNode
    UpdateNode --> RenderPreview
```

**Sources:** [components/nodes/index.tsx:547-563]()

### Cropping and Editing

The node integrates with the `ImageCropper` modal for advanced editing:

```typescript
// Triggered via onCrop callback
onCrop={(e) => {
  e.stopPropagation();
  if (onCrop) {
    onCrop({
      nodeId: node.id,
      imageUrl: node.data.image,
      onSave: (croppedBase64) => {
        onUpdate(node.id, { image: croppedBase64 });
      }
    });
  }
}}
```

The cropped result updates `node.data.image` and can be consumed by downstream nodes like `CHARACTER_NODE` for reference image generation.

**Sources:** [components/nodes/index.tsx](), [components/ImageCropper.tsx]()

---

## DRAMA_ANALYZER Node

The `DRAMA_ANALYZER` node performs AI-powered analysis of existing drama/script metadata by searching for drama information and extracting structured fields.

### Data Structure

```typescript
{
  dramaName?: string;                // User input: drama name to analyze
  dramaIntroduction?: string;        // AI retrieval result
  worldview?: string;                // 世界观分析
  logicalConsistency?: string;       // 逻辑自洽性
  extensibility?: string;            // 延展性分析
  characterTags?: string;            // 角色标签
  protagonistArc?: string;           // 主角弧光
  audienceResonance?: string;        // 受众共鸣点
  artStyle?: string;                 // 画风分析
  selectedFields?: string[];         // Fields selected for extraction
}
```

**Sources:** [types.ts:281-291]()

### Analysis Workflow

```mermaid
stateDiagram-v2
    [*] --> NameInput: "User enters drama name"
    NameInput --> Analyzing: "Click Analyze button"
    Analyzing --> FieldsReturned: "AI generates all fields"
    FieldsReturned --> UserSelection: "User selects fields to extract"
    UserSelection --> ExtractAction: "Click Extract button"
    ExtractAction --> RefinedNode: "Create DRAMA_REFINED child node"
    
    note right of Analyzing
        Calls geminiService with
        drama name as search query
        Returns 8 analysis fields
    end note
    
    note right of ExtractAction
        Calls extractRefinedTags()
        Creates new node with
        refined content
    end note
```

**Sources:** [components/nodes/BottomPanel.tsx:69-112](), [handlers/useNodeActions.ts:261-306]()

### Field Selection and Extraction

The bottom panel provides checkboxes for field selection:

```typescript
// Field labels mapping
const fieldLabels: Record<string, string> = {
  dramaIntroduction: '剧集介绍',
  worldview: '世界观分析',
  logicalConsistency: '逻辑自洽性',
  extensibility: '延展性分析',
  characterTags: '角色标签',
  protagonistArc: '主角弧光',
  audienceResonance: '受众共鸣点',
  artStyle: '画风分析'
};

// Render checkboxes for each field
{Object.entries(fieldLabels).map(([key, label]) => (
  <Checkbox
    checked={selectedFields.includes(key)}
    onChange={(checked) => toggleField(key)}
    label={label}
  />
))}
```

When the user clicks the "Extract" button, the action handler creates a new `DRAMA_REFINED` node containing only the selected fields in a structured format.

**Sources:** [components/nodes/BottomPanel.tsx:99-108](), [handlers/useNodeActions.ts:261-306]()

### Extract Action Implementation

```typescript
// In useNodeActions.ts
if (node.type === NodeType.DRAMA_ANALYZER && promptOverride === 'extract') {
  const selectedFields = node.data.selectedFields || [];
  
  // Call AI to refine and structure selected fields
  const { extractRefinedTags } = await import('../services/geminiService');
  const refinedContent = await extractRefinedTags(node.data, selectedFields);
  
  // Create child DRAMA_REFINED node
  const newNode: AppNode = {
    id: `n-refined-${Date.now()}-${Math.floor(Math.random()*1000)}`,
    type: NodeType.DRAMA_REFINED,
    x: node.x + (node.width || 420) + 150,
    y: node.y,
    data: {
      refinedContent,
      sourceDramaName: node.data.dramaName,
      selectedFields
    },
    inputs: [node.id]
  };
  
  setNodes(prev => [...prev, newNode]);
  setConnections(prev => [...prev, { from: node.id, to: newNode.id }]);
}
```

**Sources:** [handlers/useNodeActions.ts:261-306]()

---

## Data Flow Patterns

### Upstream Context Aggregation

Input and analysis nodes can recursively collect context from upstream nodes to enhance generation quality. The `getUpstreamContext()` helper traverses the node graph:

```mermaid
graph TD
    CurrentNode["Current Node<br/>(e.g., CHARACTER_NODE)"]
    PromptInput["PROMPT_INPUT<br/>(episode script)"]
    ScriptEpisode["SCRIPT_EPISODE<br/>(character list)"]
    ScriptPlanner["SCRIPT_PLANNER<br/>(worldview, genre)"]
    DramaAnalyzer["DRAMA_ANALYZER<br/>(character tags)"]
    DramaRefined["DRAMA_REFINED<br/>(refined tags)"]
    
    CurrentNode -->|"inputs[0]"| PromptInput
    PromptInput -->|"inputs[0]"| ScriptEpisode
    ScriptEpisode -->|"inputs[0]"| ScriptPlanner
    CurrentNode -->|"inputs[1]"| DramaAnalyzer
    DramaAnalyzer -->|"outputs[0]"| DramaRefined
    
    CurrentNode -.->|"Collect context from all paths"| Context["Aggregated Context:<br/>- Episode dialogue<br/>- Character names<br/>- Genre/setting<br/>- Art style<br/>- Character tags"]
```

**Sources:** [handlers/useNodeActions.ts:62-112]()

### Connection Validation

Input and analysis nodes have specific connection rules defined in `NODE_DEPENDENCY_RULES`:

```typescript
// Example dependency rules
PROMPT_INPUT: {
  allowedInputs: [
    NodeType.SCRIPT_EPISODE,      // Can receive episode content
    NodeType.DRAMA_REFINED,       // Can receive refined metadata
    NodeType.STYLE_PRESET         // Can receive style presets
  ],
  allowedOutputs: 'any',          // Can connect to any node
  maxInputs: Infinity,
  maxOutputs: Infinity
},

VIDEO_ANALYZER: {
  allowedInputs: [],              // No inputs (entry point)
  allowedOutputs: 'any',
  maxInputs: 0,
  maxOutputs: Infinity
},

DRAMA_ANALYZER: {
  allowedInputs: [],              // No inputs (entry point)
  allowedOutputs: [
    NodeType.DRAMA_REFINED,       // Only outputs to refined node
    NodeType.PROMPT_INPUT         // Or prompt nodes
  ]
}
```

**Sources:** [utils/nodeHelpers.ts](), [types.ts:32-53]()

---

## Common Features

### Status Indicators

All input/analysis nodes share common status rendering:

```typescript
// Status badge rendering
{node.status === NodeStatus.WORKING && (
  <div className="flex items-center gap-2 text-indigo-400">
    <Loader2 className="animate-spin" size={16} />
    <span className="text-xs">处理中...</span>
  </div>
)}

{node.status === NodeStatus.SUCCESS && (
  <CheckCircle size={16} className="text-green-400" />
)}

{node.status === NodeStatus.ERROR && (
  <div className="flex items-center gap-2 text-red-400">
    <AlertCircle size={16} />
    <span className="text-xs">{node.data.error}</span>
  </div>
)}
```

**Sources:** [components/nodes/index.tsx]()

### Media Upload Utilities

Shared upload handling with duplicate prevention:

```typescript
const [isUploading, setIsUploading] = useState(false);

const handleUploadImage = (e: React.ChangeEvent<HTMLInputElement>) => {
  if (isUploading) return;  // Prevent duplicate uploads
  
  const file = e.target.files?.[0];
  if (!file) return;
  
  setIsUploading(true);
  const reader = new FileReader();
  reader.onload = async (e) => {
    const base64 = e.target?.result as string;
    const url = await uploadMediaToServer(base64, {
      nodeId: node.id,
      type: 'image'
    });
    onUpdate(node.id, { image: url });
    setIsUploading(false);
  };
  reader.readAsDataURL(file);
};
```

**Sources:** [components/nodes/index.tsx:547-563]()

### Hover Toolbar

Input nodes display contextual actions on hover:

```typescript
const renderHoverToolbar = () => {
  const showToolbar = isSelected || isHovered;
  return (
    <div className={`absolute -top-9 right-0 ${showToolbar ? 'opacity-100' : 'opacity-0'}`}>
      {node.data.image && (
        <>
          <button onClick={handleDownload} title="下载">
            <Download size={14} />
          </button>
          <button onClick={handleExpand} title="全屏预览">
            <Maximize2 size={14} />
          </button>
        </>
      )}
    </div>
  );
};
```

**Sources:** [components/nodes/index.tsx:663-676]()

---

## Summary

Input and Analysis nodes provide the foundational data entry and extraction capabilities:

- **PROMPT_INPUT**: Dual-mode text entry and cinematic storyboard breakdown with industry-standard camera terminology
- **VIDEO_ANALYZER**: Video upload and AI-powered scene analysis
- **IMAGE_EDITOR**: Image upload and cropping for reference image workflows
- **DRAMA_ANALYZER**: Metadata extraction from existing dramas with selective field refinement

These nodes leverage the `geminiService` for AI capabilities, `uploadMediaToServer()` for cloud storage, and integrate tightly with the Zustand state management system. All nodes support upstream context aggregation for enhanced generation quality in downstream workflows.

**Sources:** [types.ts:32-392](), [components/nodes/MediaContent.tsx:81-425](), [components/nodes/BottomPanel.tsx:69-112](), [handlers/useNodeActions.ts:189-306](), [components/nodes/index.tsx:579-710]()

---

# Page: Script Generation Nodes

# Script Generation Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/nodes/BottomPanel.tsx
- components/nodes/MediaContent.tsx
- components/nodes/index.tsx
- server/model-config.json
- server/public/index.html
- services/geminiService.ts
- services/llmProviders/geminiProvider.ts
- types.ts

</details>



This page documents the script generation subsystem, which handles the creation of narrative content from initial concept to detailed episode scripts. This includes the `SCRIPT_PLANNER`, `SCRIPT_EPISODE`, and `DRAMA_REFINED` node types that form the backbone of the narrative generation pipeline.

For character extraction and design based on scripts, see [Character Design Nodes](#3.3). For converting scripts into visual storyboards, see [Storyboard Nodes](#3.4).

---

## Overview

The script generation subsystem transforms user ideas into structured, production-ready drama scripts through a three-stage pipeline:

| Node Type | Purpose | Inputs | Outputs |
|-----------|---------|--------|---------|
| `SCRIPT_PLANNER` | Creates multi-chapter script outlines with character/item catalogs | Theme, genre, settings | Markdown-formatted outline with chapter structure |
| `SCRIPT_EPISODE` | Breaks down chapters into detailed episode scripts | Script outline + chapter selection | Array of episode scripts with dialogue and stage directions |
| `DRAMA_REFINED` | Displays extracted narrative metadata | DRAMA_ANALYZER output | Read-only display of refined content |

**Sources:** [types.ts:32-53](), [types.ts:226-311]()

---

## Architecture Overview

### Node Type Definitions

```mermaid
graph LR
    subgraph "Script Generation Pipeline"
        PROMPT_INPUT["PROMPT_INPUT<br/>(User Concept)"]
        SCRIPT_PLANNER["SCRIPT_PLANNER<br/>scriptOutline"]
        SCRIPT_EPISODE["SCRIPT_EPISODE<br/>generatedEpisodes[]"]
        DRAMA_ANALYZER["DRAMA_ANALYZER<br/>dramaIntroduction"]
        DRAMA_REFINED["DRAMA_REFINED<br/>refinedContent"]
        
        PROMPT_INPUT --> SCRIPT_PLANNER
        SCRIPT_PLANNER --> SCRIPT_EPISODE
        DRAMA_ANALYZER --> DRAMA_REFINED
        
        SCRIPT_PLANNER -.references.-> DRAMA_REFINED
    end
    
    subgraph "Downstream Nodes"
        CHARACTER_NODE["CHARACTER_NODE<br/>extractedCharacterNames"]
        STORYBOARD_GEN["STORYBOARD_GENERATOR<br/>storyboardShots[]"]
        
        SCRIPT_PLANNER --> CHARACTER_NODE
        SCRIPT_EPISODE --> STORYBOARD_GEN
    end
```

**Diagram: Script Generation Node Flow**

The `SCRIPT_PLANNER` receives user inputs (theme, genre, visual style) and generates a hierarchical outline. `SCRIPT_EPISODE` then breaks individual chapters into detailed scripts. `DRAMA_REFINED` provides reference metadata from analyzed existing dramas to inform the planning process.

**Sources:** [types.ts:32-53](), [components/nodes/MediaContent.tsx:81-167]()

---

## SCRIPT_PLANNER Node

### Purpose

The `SCRIPT_PLANNER` node generates comprehensive script outlines using AI-assisted planning. It structures stories into chapters, defines character rosters with varying levels of detail, and establishes key props/items that drive the narrative.

### Data Structure

```typescript
// SCRIPT_PLANNER data fields (types.ts:226-233)
interface ScriptPlannerData {
  scriptTheme?: string;           // Core concept/theme
  scriptGenre?: string;           // Genre selection
  scriptSetting?: string;         // Story setting
  scriptVisualStyle?: 'REAL' | 'ANIME' | '3D';  // Visual aesthetic
  scriptEpisodes?: number;        // Total episodes (5-50)
  scriptDuration?: number;        // Episode duration (1-5 mins)
  scriptOutline?: string;         // Generated Markdown outline
}
```

**Sources:** [types.ts:226-233]()

### Generation Process

#### System Instruction Architecture

The `SCRIPT_PLANNER_INSTRUCTION` prompt template defines a hierarchical output structure:

```mermaid
graph TD
    UserInput["User Input<br/>Theme+Genre+Style"]
    Instruction["SCRIPT_PLANNER_INSTRUCTION<br/>438-620 lines"]
    
    UserInput --> Instruction
    
    Instruction --> ChapterCalc["Chapter Calculation<br/>TotalEpisodes ÷ EpisodesPerChapter"]
    Instruction --> CharacterTiers["Character Tier System<br/>Core/Supporting/Others"]
    Instruction --> ItemTiers["Item Tier System<br/>Core/Auxiliary/World"]
    Instruction --> RhythmRules["Rhythm Rules<br/>3-5集 小高潮<br/>10-15集 大转折"]
    
    ChapterCalc --> Output["Markdown Outline"]
    CharacterTiers --> Output
    ItemTiers --> Output
    RhythmRules --> Output
```

**Diagram: SCRIPT_PLANNER Instruction Processing**

The instruction system enforces narrative pacing rules:
- **Small Climaxes (小高潮)**: Every 3-5 episodes
- **Major Turning Points (大转折)**: Every 10-15 episodes

**Sources:** [services/geminiService.ts:438-620]()

#### Character and Item Tiering

The planner categorizes narrative elements by importance:

| Tier | Character Detail | Item Detail | Example |
|------|------------------|-------------|---------|
| **Core (A)** | 80-120 chars: full backstory, motivation | 30-50 chars: function, symbolism | Main protagonist, magical artifact |
| **Supporting (B)** | 20-40 chars: role and relationship | 15-25 chars: usage context | Mentor figure, key document |
| **Background (C)** | 5-10 chars: identity only | 10-15 chars: name only | Guard #3, generic sword |

This tiering prevents LLM over-elaboration on minor elements while ensuring core characters receive full development.

**Sources:** [services/geminiService.ts:456-597]()

#### Visual Style Integration

The planner receives a `scriptVisualStyle` parameter that propagates to all downstream nodes:

```typescript
// Visual style constants from BottomPanel.tsx
const VISUAL_STYLES = [
  { value: 'REAL', label: '真人', desc: 'Photorealistic, natural lighting' },
  { value: 'ANIME', label: '动漫', desc: '2D anime, cel shading' },
  { value: '3D', label: '3D动画', desc: 'Xianxia 3D, PBR rendering' }
];
```

This style selection influences:
- Character design prompts (see [Character Design Nodes](#3.3))
- Storyboard visual descriptions
- Camera angle terminology

**Sources:** [components/nodes/BottomPanel.tsx:520-542](), [services/geminiService.ts:598]()

#### Reference Information Integration

The planner can optionally receive refined drama metadata from `DRAMA_REFINED` nodes:

```
**如果提供了【参考信息 - 来自剧目精炼】：**
- 这些信息仅作为创作参考，用于启发灵感和确定方向
- 不要照搬，而是将其作为创作风格、主题方向的参考
```

This allows users to analyze existing dramas (via `DRAMA_ANALYZER`) and use those insights to inform new script generation.

**Sources:** [services/geminiService.ts:444-448]()

### Output Format

The generated `scriptOutline` follows this Markdown structure:

```markdown
# 剧名 (Title)
**一句话梗概 (Logline)**: [Core concept]
**类型 (Genre)**: [Genre] | **主题 (Theme)**: [Theme] | **背景 (Setting)**: [Setting] | **视觉风格**: [Visual Style]

---

## 主要人物小传
### 核心角色（详细小传，80-120字/人）
* **[Name]**: [Detailed profile]

### 重要配角（简单描述，20-40字/人）
* **[Name]**: [Brief role]

### 其他角色（一笔带过，5-10字/人）
* **[Name]**: [Identity]

---

## 关键物品设定
### 核心物品（30-50字/个）
* **[Item]**: [Detailed description]

### 辅助物品（15-25字/个）
* **[Item]**: [Brief description]

---

## 剧集结构规划（共 X 集，Y 章）
#### 第X章：章节名称（第A-B集）
**涉及角色**：[Character list]
**关键物品**：[Item list]
**章节剧情**（100-150字）：[Plot summary]
**关键节点**：[小高潮 or 大转折]
```

**Sources:** [services/geminiService.ts:517-586]()

### UI Implementation

The node displays the outline in a scrollable text area with chapter extraction for downstream use:

```typescript
// Chapter extraction regex (components/nodes/index.tsx:365-369)
const regex1 = /##\s+(第[一二三四五六七八九十\d]+章[：:][^\(\*]+|最终章[：:][^\(\*]+)/gm;
```

This regex identifies chapter headers in the format "## 第X章：章节名称 (Episodes A-B)" for the `SCRIPT_EPISODE` node's chapter selector.

**Sources:** [components/nodes/index.tsx:360-381](), [components/nodes/BottomPanel.tsx:520-620]()

---

## SCRIPT_EPISODE Node

### Purpose

The `SCRIPT_EPISODE` node converts chapter-level outlines into detailed, dialogue-rich episode scripts. It maintains narrative continuity across episodes and enforces strict word count requirements based on episode duration.

### Data Structure

```typescript
// SCRIPT_EPISODE data fields (types.ts:235-239)
interface ScriptEpisodeData {
  selectedChapter?: string;        // Chapter from SCRIPT_PLANNER outline
  episodeSplitCount?: number;      // Number of episodes (1-10)
  episodeModificationSuggestion?: string;  // User feedback for regeneration
  generatedEpisodes?: Array<{
    title: string;                 // Episode title
    content: string;               // Full script content
    characters: string;            // Characters appearing in this episode
  }>;
}
```

**Sources:** [types.ts:235-239]()

### Generation Process

#### Continuity and Consistency System

The `SCRIPT_EPISODE_INSTRUCTION` enforces multi-level consistency:

```mermaid
graph TD
    Input["Input Context"]
    Planner["SCRIPT_PLANNER<br/>scriptOutline"]
    PrevEpisodes["Previous Episodes<br/>Summary"]
    GlobalChars["Global Character<br/>Definitions"]
    GlobalItems["Global Item<br/>Definitions"]
    
    Input --> Planner
    Input --> PrevEpisodes
    Input --> GlobalChars
    Input --> GlobalItems
    
    Planner --> Validator["Consistency Validator"]
    PrevEpisodes --> Validator
    GlobalChars --> Validator
    GlobalItems --> Validator
    
    Validator --> Check1["Character Traits<br/>Consistent?"]
    Validator --> Check2["Item Names<br/>Unified?"]
    Validator --> Check3["Timeline<br/>Coherent?"]
    Validator --> Check4["Visual Style<br/>Matched?"]
    
    Check1 --> Output["Episode JSON[]"]
    Check2 --> Output
    Check3 --> Output
    Check4 --> Output
```

**Diagram: SCRIPT_EPISODE Consistency Enforcement**

The system explicitly checks:
1. **Character Consistency** (lines 638-648): Personality, speaking style, physical descriptions must match global definitions
2. **Item Naming** (lines 650-658): Uses standardized names (e.g., always "脊骨", never alternating with "灵骨")
3. **Plot Continuity** (lines 660-664): Knowledge states and event sequences must connect logically
4. **Scene Coherence** (lines 666-669): Environmental details remain consistent

**Sources:** [services/geminiService.ts:622-707](), [services/geminiService.ts:638-669]()

#### Word Count Requirements

The instruction enforces strict content length based on duration:

```
每分钟时长需要 **200-250字** 的详细剧本内容
例如：1分钟剧集 = 200-250字，2分钟剧集 = 400-500字
计算公式：目标字数 = 时长(分钟) × 200-250字/分钟
```

This prevents the LLM from generating overly brief summaries. If content falls short, the instruction mandates:
- More detailed scene descriptions (environment, lighting, atmosphere)
- Expanded character actions and micro-expressions
- Additional dialogue and character interactions
- Sensory details (sound, smell, touch)

**Sources:** [services/geminiService.ts:677-703]()

#### Output Structure

Each episode in the `generatedEpisodes` array contains:

```json
{
  "title": "第X集：[Episode Title]",
  "content": "[Detailed script with scene descriptions, actions, dialogue]",
  "characters": "[Character names appearing in this episode]",
  "keyItems": "[Items used in this episode]",
  "visualStyleNote": "[Visual style notes for this episode]",
  "continuityNote": "[How this connects to previous episodes]"
}
```

The `content` field must include:
- **场景描述 (Scene Action)**: Environment, lighting, spatial layout
- **肢体动作 (Physical Actions)**: Body language, movement, positioning
- **表情细节 (Facial Expressions)**: Eye contact, micro-expressions
- **精彩对白 (Dialogue)**: Character-appropriate speech
- **情感描写 (Emotional Depth)**: Internal thoughts, motivations

**Sources:** [services/geminiService.ts:662-697]()

### User Modification Workflow

The node supports iterative refinement:

```mermaid
sequenceDiagram
    participant User
    participant Node as SCRIPT_EPISODE
    participant LLM as Gemini Service
    
    User->>Node: Initial generation request
    Node->>LLM: generateScriptEpisodes(chapter, splitCount)
    LLM-->>Node: generatedEpisodes[]
    Node-->>User: Display episodes
    
    User->>Node: Add episodeModificationSuggestion
    User->>Node: Trigger regeneration
    Node->>LLM: generateScriptEpisodes(chapter, splitCount, suggestions)
    Note over LLM: Instruction includes:<br/>"如果提供了修改建议，<br/>请根据建议调整剧本内容"
    LLM-->>Node: Updated generatedEpisodes[]
    Node-->>User: Display refined episodes
```

**Diagram: Episode Modification Flow**

The `episodeModificationSuggestion` field allows users to request specific changes (e.g., "Add more action scenes", "Expand dialogue between characters A and B") without regenerating the entire chapter.

**Sources:** [services/geminiService.ts:705](), [types.ts:238]()

### UI Implementation

The node displays episodes in an expandable list with inline editing capabilities:

```typescript
// Episode viewer component (components/nodes/helpers.tsx)
export const EpisodeViewer: React.FC<{
  episodes: Array<{ title: string; content: string; characters: string }>;
  onUpdate?: (index: number, content: string) => void;
}> = ({ episodes, onUpdate }) => {
  // Renders each episode with:
  // - Collapsible title
  // - Scrollable content area
  // - Character list badge
  // - Optional edit mode
};
```

**Sources:** [components/nodes/helpers.tsx](), [components/nodes/MediaContent.tsx]()

---

## DRAMA_REFINED Node

### Purpose

`DRAMA_REFINED` is a **display-only node** that shows extracted narrative metadata from the `DRAMA_ANALYZER` node. It acts as a reference database for script planning.

### Data Structure

```typescript
// DRAMA_REFINED data fields (types.ts:311)
interface DramaRefinedData {
  refinedContent?: string | {
    characterTags?: string[];
    artStyle?: string;
    [key: string]: any;
  };
}
```

The content can be a simple string or a structured object containing specific extracted fields like character archetypes and art direction notes.

**Sources:** [types.ts:311]()

### Connection to DRAMA_ANALYZER

```mermaid
graph LR
    DRAMA_ANALYZER["DRAMA_ANALYZER<br/>dramaName input"]
    LLM["Gemini Service<br/>DRAMA_ANALYZER_INSTRUCTION"]
    DRAMA_REFINED["DRAMA_REFINED<br/>Display Node"]
    SCRIPT_PLANNER["SCRIPT_PLANNER<br/>Optional Reference"]
    
    DRAMA_ANALYZER -->|"Analyze existing drama"| LLM
    LLM -->|"JSON analysis result"| DRAMA_ANALYZER
    DRAMA_ANALYZER -->|"Extract selected fields"| DRAMA_REFINED
    DRAMA_REFINED -.->|"Reference data"| SCRIPT_PLANNER
```

**Diagram: DRAMA_REFINED Data Flow**

Users can:
1. Input a drama name into `DRAMA_ANALYZER`
2. Select specific fields (worldview, character tags, art style, etc.)
3. Extract those fields to a `DRAMA_REFINED` node
4. Reference the refined data when planning new scripts

**Sources:** [types.ts:46](), [types.ts:281-292]()

### UI Implementation

The node has no bottom panel (input-only display):

```typescript
// From BottomPanel.tsx:48-51
if (node.type === NodeType.DRAMA_REFINED) {
    return null;  // No bottom panel needed
}
```

Content is displayed in the main media area as formatted text or structured metadata cards.

**Sources:** [components/nodes/BottomPanel.tsx:48-51]()

---

## Prompt Engineering Details

### Visual Style-Specific Instructions

The system uses different character description approaches based on `scriptVisualStyle`:

| Style | Keyword Requirements | Forbidden Terms |
|-------|---------------------|-----------------|
| **3D** | `Xianxia 3D animation`, `PBR shading`, `subsurface scattering` | `2D illustration`, `cel shading`, `photorealistic` |
| **REAL** | `Photorealistic portrait`, `DSLR quality`, `natural skin texture` | `anime`, `cartoon`, `3d render` |
| **ANIME** | `Anime character`, `cel shading`, `clean linework` | `photorealistic`, `3d`, `realistic shading` |

These constraints are embedded in the `CHARACTER_PROFILE_INSTRUCTION` and `SUPPORTING_CHARACTER_INSTRUCTION` templates used during character extraction from scripts.

**Sources:** [services/geminiService.ts:302-387]()

### Rhythm and Pacing Rules

The planner enforces narrative rhythm through explicit constraints:

```
1. **小高潮**：每3-5集设置一次小高潮
   - 第3-5集：第一次小高潮
   - 第8-10集：第二次小高潮
   
2. **大转折**：每10-15集设置一次大转折
   - 第10-15集：剧情大反转/阵营重组
   - 第20-25集：中期转折/角色关系巨变
```

Each chapter in the output must be tagged with either `关键节点：小高潮` or `关键节点：大转折` to ensure adherence to this pacing structure.

**Sources:** [services/geminiService.ts:499-521]()

---

## Node Dependencies and Validation

### Connection Rules

```mermaid
graph LR
    subgraph "Valid Inputs"
        I1["PROMPT_INPUT"]
        I2["DRAMA_REFINED"]
    end
    
    subgraph "Script Planner"
        SP["SCRIPT_PLANNER"]
    end
    
    subgraph "Valid Outputs"
        O1["SCRIPT_EPISODE"]
        O2["CHARACTER_NODE"]
        O3["STORYBOARD_GENERATOR"]
    end
    
    I1 --> SP
    I2 -.optional.-> SP
    
    SP --> O1
    SP --> O2
    SP --> O3
```

**Diagram: SCRIPT_PLANNER Connection Rules**

The `NODE_DEPENDENCY_RULES` enforce:
- `SCRIPT_PLANNER` accepts: `PROMPT_INPUT` (required), `DRAMA_REFINED` (optional)
- `SCRIPT_EPISODE` requires: `SCRIPT_PLANNER` upstream
- `DRAMA_REFINED` requires: `DRAMA_ANALYZER` upstream

**Sources:** [utils/nodeValidation.ts]()

### Chapter Selection Validation

The `SCRIPT_EPISODE` node validates chapter selection:

```typescript
// Chapter refresh logic (components/nodes/index.tsx:360-381)
const handleRefreshChapters = useCallback(() => {
    if (node.type === NodeType.SCRIPT_EPISODE && nodeQuery) {
        const plannerNode = nodeQuery.getFirstUpstreamNode(node.id, NodeType.SCRIPT_PLANNER);
        if (plannerNode && plannerNode.data.scriptOutline) {
            const regex1 = /##\s+(第[一二三四五六七八九十\d]+章[：:][^\(\*]+|最终章[：:][^\(\*]+)/gm;
            const matches = [];
            let match;
            while ((match = regex1.exec(plannerNode.data.scriptOutline)) !== null) {
                matches.push(match[1].trim());
            }
            if (matches.length > 0) {
                setAvailableChapters(matches);
                // Auto-select first chapter if none selected
                if (!node.data.selectedChapter) {
                    onUpdate(node.id, { selectedChapter: matches[0] });
                }
            }
        }
    }
}, [node.type, node.inputs, node.id, nodeQuery, onUpdate]);
```

This ensures the episode node always has a valid chapter reference from its upstream planner.

**Sources:** [components/nodes/index.tsx:360-381]()

---

## Integration with Downstream Systems

### Character Extraction

The `CHARACTER_NODE` reads the `scriptOutline` and uses the `CHARACTER_EXTRACTION_INSTRUCTION` to identify all characters:

```
你是一位专业的选角导演。
你的任务是从剧本或大纲中提取所有出现的角色名称。
请只输出一个 JSON 字符串数组，不要包含其他内容。
例如: ["张三", "李四", "王五"]
```

This extraction feeds into the character design pipeline documented in [Character Design Nodes](#3.3).

**Sources:** [services/geminiService.ts:268-273]()

### Storyboard Generation

The `STORYBOARD_GENERATOR` node can accept:
- `SCRIPT_PLANNER` output for high-level scene planning
- `SCRIPT_EPISODE` output for detailed shot breakdowns

The visual style from the planner propagates through to storyboard image generation, ensuring consistent aesthetics.

**Sources:** See [Storyboard Nodes](#3.4)

---

## Performance Considerations

### Token Usage

Script generation nodes are among the most token-intensive operations:

| Node | Prompt Size | Typical Output | Total Tokens |
|------|-------------|----------------|--------------|
| `SCRIPT_PLANNER` | ~3,000 tokens (instruction) | ~4,000-8,000 tokens (outline) | ~7,000-11,000 |
| `SCRIPT_EPISODE` | ~4,000 tokens (instruction + context) | ~2,000-4,000 tokens per episode | ~6,000-8,000 per episode |

The system uses the `llmProviderManager` to route these requests through the configured LLM provider (Gemini, Yunwu, or custom).

**Sources:** [services/geminiService.ts:27-30](), [services/llmProviders/geminiProvider.ts:56-79]()

### Caching Strategy

Generated outlines and episodes are stored in the node's `data` object and persisted to `EditorStore`. The workflow system supports:
- Local-first storage in browser LocalStorage
- Optional cloud sync via backend database
- Export/import of complete workflows with embedded scripts

**Sources:** See [State Management](#2.2)

---

## Summary

The script generation subsystem provides a structured pipeline for transforming narrative concepts into production-ready scripts:

1. **SCRIPT_PLANNER**: Creates hierarchical outlines with character/item catalogs, enforcing narrative rhythm and visual style consistency
2. **SCRIPT_EPISODE**: Breaks chapters into detailed scripts with dialogue, maintaining continuity and enforcing word count requirements
3. **DRAMA_REFINED**: Displays extracted metadata from analyzed dramas for reference during planning

The system's prompt engineering ensures consistency across all generated content, with explicit validation of character traits, item naming, timeline coherence, and visual style adherence.

**Sources:** [types.ts:32-53](), [services/geminiService.ts:438-707](), [components/nodes/index.tsx:360-381]()

---

# Page: Character Design Nodes

# Character Design Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/VideoEditor.tsx
- components/nodes/BottomPanel.tsx
- components/nodes/MediaContent.tsx
- components/nodes/index.tsx
- services/characterActionHandler.ts
- services/characterGenerationManager.ts
- services/llmProviders/geminiProvider.ts
- services/promptManager.ts
- services/soraPromptBuilder.ts
- types.ts

</details>



This document covers the **CHARACTER_NODE** and **STYLE_PRESET** node types, which handle character extraction from scripts, character profile generation, 9-grid expression sheet creation, and 3-view reference sheet generation. These nodes support multiple visual styles (3D/REAL/ANIME) and integrate with the AI service layer to produce production-ready character assets.

For script-to-character extraction workflows, see [Script Generation Nodes](#3.2). For storyboard generation that uses character data, see [Storyboard Nodes](#3.4). For the underlying AI services, see [Gemini Service](#4.1) and [Character Generation Pipeline](#4.3).

---

## Node Types

The character design system consists of two primary node types:

| Node Type | Purpose | Primary Output | Key Configuration |
|-----------|---------|----------------|-------------------|
| `CHARACTER_NODE` | Extract characters from scripts, generate profiles, expression sheets, and three-view references | `CharacterProfile[]` in `node.data.generatedCharacters` | `characterConfigs`: per-character generation method (AI_AUTO, AI_CUSTOM, LIBRARY, SUPPORTING_ROLE) |
| `STYLE_PRESET` | Define reusable style prompts that apply to character or scene generation | `stylePrompt` string | `stylePresetType`: 'SCENE' or 'CHARACTER', `styleUserInput`: additional style description |

Sources: [types.ts:32-53](), [types.ts:159-196](), [components/nodes/BottomPanel.tsx:114-184]()

---

## Character Profile Data Structure

The `CharacterProfile` interface defines the complete data model for a generated character:

```typescript
interface CharacterProfile {
  // Identification
  id: string;
  name: string;
  alias?: string;
  roleType?: 'main' | 'supporting';
  
  // Profile Attributes
  basicStats?: string;        // Age, gender, physical traits
  profession?: string;
  appearance?: string;         // Detailed appearance description (used for generation)
  personality?: string;
  motivation?: string;
  values?: string;
  weakness?: string;
  relationships?: string;
  habits?: string;
  interests?: string;
  
  // Generated Assets
  expressionSheet?: string;    // Base64 URL of 9-grid expression image
  threeViewSheet?: string;     // Base64 URL of 3-view reference image
  
  // Stored Prompts (for regeneration)
  expressionPromptZh?: string;
  expressionPromptEn?: string;
  threeViewPromptZh?: string;
  threeViewPromptEn?: string;
  
  // Status Tracking
  status?: 'IDLE' | 'GENERATING' | 'SUCCESS' | 'ERROR';
  profileStatus?: 'PENDING' | 'GENERATING' | 'SUCCESS' | 'FAILED';
  expressionStatus?: 'PENDING' | 'GENERATING' | 'SUCCESS' | 'FAILED';
  threeViewStatus?: 'PENDING' | 'GENERATING' | 'SUCCESS' | 'FAILED';
  
  // UI Flags
  isGeneratingExpression?: boolean;
  isGeneratingThreeView?: boolean;
  isSaved?: boolean;
}
```

**Key Fields:**
- **appearance**: Primary prompt template variable `{APPEARANCE}` for visual generation
- **expressionSheet**: 9-grid (3×3) layout showing different facial expressions
- **threeViewSheet**: Vertical layout showing front, side, and back views
- **roleType**: Determines generation complexity (main characters get full profiles, supporting characters use simplified generation)

Sources: [types.ts:159-196]()

---

## Character Generation Workflow

### Three-Stage Generation Pipeline

```mermaid
graph TB
    subgraph "Stage 1: Profile Generation"
        ExtractNames["Extract Character Names<br/>from Script Text"]
        GenProfile["generateCharacterProfile()<br/>or generateSupportingCharacter()"]
        StoreProfile["Store in CharacterGenerationState<br/>profileStatus = SUCCESS"]
        
        ExtractNames --> GenProfile
        GenProfile --> StoreProfile
    end
    
    subgraph "Stage 2: Expression Sheet Generation"
        CheckProfile["Check profile exists<br/>profile != null"]
        BuildExprPrompt["promptManager.buildExpressionPrompt()<br/>Template: 3D/REAL/ANIME"]
        GenExprImage["generateImageWithFallback()<br/>3x3 grid, 1:1 aspect ratio"]
        DetectText["detectTextInImage()<br/>Retry if text detected (max 3)"]
        UploadExpr["uploadMediaToServer()<br/>Returns server URL"]
        
        CheckProfile -->|Valid| BuildExprPrompt
        BuildExprPrompt --> GenExprImage
        GenExprImage --> DetectText
        DetectText -->|Has text| GenExprImage
        DetectText -->|Clean| UploadExpr
    end
    
    subgraph "Stage 3: Three-View Generation"
        CheckExpr["Check expressionSheet exists<br/>(not required for supporting roles)"]
        BuildViewPrompt["promptManager.buildThreeViewPrompt()<br/>Uses expression as reference"]
        GenViewImage["generateImageWithFallback()<br/>16:9 aspect ratio, 1K resolution"]
        DetectTextView["detectTextInImage()<br/>Retry if text detected (max 3)"]
        UploadView["uploadMediaToServer()<br/>Returns server URL"]
        
        CheckExpr -->|Valid| BuildViewPrompt
        BuildViewPrompt --> GenViewImage
        GenViewImage --> DetectTextView
        DetectTextView -->|Has text| GenViewImage
        DetectTextView -->|Clean| UploadView
    end
    
    StoreProfile -.Optional.-> CheckProfile
    UploadExpr -.Optional.-> CheckExpr
    
    style ExtractNames fill:#e1f5ff
    style GenProfile fill:#fff4e1
    style GenExprImage fill:#fff4e1
    style GenViewImage fill:#fff4e1
```

**Critical Constraints:**
1. **Stage 2 requires Stage 1**: Expression generation needs a valid character profile
2. **Stage 3 requires Stage 2** (for main characters): Three-view generation uses the expression sheet as a reference image
3. **Supporting roles skip Stage 2**: Can directly generate three-view without expression sheet
4. **Text detection**: Each image generation retries up to 3 times if text is detected in the output

Sources: [services/characterActionHandler.ts:217-389](), [services/characterActionHandler.ts:391-586]()

---

## State Management Architecture

### CharacterGenerationManager

The `characterGenerationManager` singleton manages all character generation tasks with queue-based execution:

```mermaid
graph TB
    subgraph "CharacterGenerationManager State"
        StateMap["states: Map&lt;characterId, CharacterGenerationState&gt;<br/>Key: nodeId|characterName"]
        TaskMap["tasks: Map&lt;taskId, CharacterTask&gt;"]
        TaskQueue["queue: QueueItem[]<br/>Sequential execution"]
    end
    
    subgraph "CharacterGenerationState Fields"
        CharacterID["characterId: string<br/>nodeId: string<br/>characterName: string"]
        ProfileData["profile: CharacterProfile | null"]
        TaskStatuses["profileStatus: TaskStatus<br/>expressionStatus: TaskStatus<br/>threeViewStatus: TaskStatus"]
        GeneratedAssets["expressionSheet?: string<br/>threeViewSheet?: string"]
        StoredPrompts["expressionPromptZh/En?: string<br/>threeViewPromptZh/En?: string"]
    end
    
    subgraph "Task Queue Processing"
        Enqueue["enqueueTask(task, executor)<br/>Returns Promise"]
        ProcessQueue["processQueue()<br/>Sequential FIFO"]
        UpdateStatus["updateTaskStatus()<br/>Updates state + node.data"]
    end
    
    StateMap --> CharacterID
    StateMap --> ProfileData
    StateMap --> TaskStatuses
    StateMap --> GeneratedAssets
    StateMap --> StoredPrompts
    
    Enqueue --> TaskQueue
    TaskQueue --> ProcessQueue
    ProcessQueue --> UpdateStatus
    UpdateStatus --> StateMap
    
    style StateMap fill:#e1f5ff
    style TaskQueue fill:#fff4e1
```

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `initializeCharacter(nodeId, characterName)` | Create new character state entry | `CharacterGenerationState` |
| `generateProfile(nodeId, name, executor)` | Queue profile generation task | `Promise<CharacterProfile>` |
| `generateExpression(nodeId, name, executor)` | Queue expression sheet task | `Promise<string>` (URL) |
| `generateThreeView(nodeId, name, executor)` | Queue three-view task | `Promise<string>` (URL) |
| `getCharacterState(nodeId, name)` | Retrieve character state | `CharacterGenerationState | null` |
| `getCharactersForNode(nodeId)` | Get all characters for a node | `CharacterProfile[]` |
| `restoreCharacter(nodeId, name, data)` | Restore from `node.data` after page refresh | `void` |

**State Immutability:**
All state updates use `updateCharacterState()` which creates new objects to prevent mutation bugs:

```typescript
const newState = {
  ...currentState,
  ...updates,
  updatedAt: Date.now()
};
this.states.set(characterId, newState);
```

Sources: [services/characterGenerationManager.ts:79-680](), [services/characterActionHandler.ts:613-661]()

---

## Prompt Management System

### Style-Specific Templates

The `promptManager` service provides different prompt templates for three visual styles:

| Style Type | Base Aesthetic | Expression Template | Three-View Template |
|------------|----------------|---------------------|---------------------|
| `3D` | Xianxia 3D animation, semi-realistic, PBR shading | 3×3 grid close-up portraits | Vertical layout with front/side/back views |
| `REAL` | Photorealistic, professional portrait photography | Studio headshots, DSLR quality | Full-body fashion photography style |
| `ANIME` | 2D anime art, manga illustration, clean linework | Anime portrait composition | Character reference sheet, crisp outlines |

**Template Structure:**

Each template is a `PromptPair` with Chinese and English versions:

```typescript
interface PromptPair {
  zh: string;  // Chinese prompt
  en: string;  // English prompt
}

// Example: 3D Expression Template
const DEFAULT_3D_EXPRESSION_PROMPT: PromptPair = {
  zh: `3D动漫风格，...
       构图：特写肖像，仅头部和肩部...
       角色面部描述：{APPEARANCE}
       关键约束：
       - 仅特写肖像镜头（头部和肩部）
       - 无全身、无下半身、无腿部
       - 纯色平背景`,
  
  en: `Xianxia 3D animation character, semi-realistic style...
       PORTRAIT COMPOSITION: Extreme close-up, head and shoulders only...
       Character Face Description: {APPEARANCE}
       CRITICAL CONSTRAINTS:
       - Close-up portrait shots ONLY
       - NO full body, NO lower body, NO legs
       - SOLID FLAT BACKGROUND`
};
```

**Variable Substitution:**
- `{APPEARANCE}`: Replaced with `profile.appearance` or `profile.basicStats`
- `{STATS}`: Replaced with `profile.basicStats` (three-view only)

**Negative Prompts:**

Style-specific negative prompts prevent common generation issues:

```typescript
// 3D Style Negative Prompt
"nsfw, text, watermark, label, signature, bad anatomy, deformed, low quality, 
writing, letters, logo, interface, ui, username, website, chinese characters, 
full body, standing, legs, feet, full-length portrait, wide shot, 
environmental background, patterned background, gradient background, 
2D illustration, hand-drawn, anime 2D, flat shading"

// REAL Style Negative Prompt
"anime, cartoon, illustration, 3d render, cgi, 3d animation, painting, drawing"

// ANIME Style Negative Prompt
"3d render, cgi, photorealistic, realistic photo, live action"
```

Sources: [services/promptManager.ts:23-276](), [services/promptManager.ts:453-583]()

---

## Character Action Handlers

### Core Operations

The `handleCharacterAction()` function routes character operations:

```mermaid
graph LR
    HandleAction["handleCharacterAction(nodeId, action, charName, ...)"]
    
    DELETE["DELETE<br/>Remove from manager and node.data"]
    SAVE["SAVE<br/>Mark isSaved=true, generate three-view if missing"]
    RETRY["RETRY<br/>Regenerate character profile"]
    GEN_EXPR["GENERATE_EXPRESSION<br/>Build prompt → Generate 9-grid → Upload"]
    GEN_VIEW["GENERATE_THREE_VIEW<br/>Build prompt → Generate 3-view → Upload"]
    GEN_SINGLE["GENERATE_SINGLE<br/>Generate profile only"]
    GEN_ALL["GENERATE_ALL<br/>Generate profile → expression → three-view"]
    
    HandleAction --> DELETE
    HandleAction --> SAVE
    HandleAction --> RETRY
    HandleAction --> GEN_EXPR
    HandleAction --> GEN_VIEW
    HandleAction --> GEN_SINGLE
    HandleAction --> GEN_ALL
    
    style HandleAction fill:#e1f5ff
```

**Action Definitions:**

| Action | Preconditions | Steps | Updates |
|--------|--------------|-------|---------|
| `DELETE` | None | 1. Delete from `characterGenerationManager`<br/>2. Remove from `node.data.generatedCharacters`<br/>3. Remove from `node.data.characterConfigs`<br/>4. Remove from `node.data.extractedCharacterNames` | `onNodeUpdate(nodeId, { generatedCharacters, characterConfigs, extractedCharacterNames })` |
| `GENERATE_EXPRESSION` | `profile != null` | 1. Check profile exists<br/>2. Get style from upstream SCRIPT_PLANNER<br/>3. Build prompt with `promptManager.buildExpressionPrompt()`<br/>4. Generate with `generateImageWithFallback()`<br/>5. Detect text (retry max 3x)<br/>6. Upload with `uploadMediaToServer()` | `expressionSheet`, `expressionStatus`, `isGeneratingExpression` |
| `GENERATE_THREE_VIEW` | Main: `expressionSheet != null`<br/>Supporting: `profile != null` | 1. Check prerequisites<br/>2. Build prompt with `promptManager.buildThreeViewPrompt()`<br/>3. Use expression sheet as reference image<br/>4. Generate with `generateImageWithFallback()`<br/>5. Detect text (retry max 3x)<br/>6. Upload with `uploadMediaToServer()` | `threeViewSheet`, `threeViewStatus`, `isGeneratingThreeView` |
| `RETRY` | None | 1. Set status to GENERATING<br/>2. Get character config<br/>3. Get upstream context and style<br/>4. Call `generateCharacterProfile()` or `generateSupportingCharacter()`<br/>5. Update profile in manager | `profile`, `profileStatus` |

**Timeout Protection:**

Both expression and three-view generation have 5-minute timeouts:

```typescript
const timeoutMs = 5 * 60 * 1000;
const result = await Promise.race([
  characterGenerationManager.generateExpression(nodeId, charName, executor),
  new Promise((_, reject) => {
    setTimeout(() => {
      reject(new Error('表情图生成超时，请检查网络连接或API配置'));
    }, timeoutMs);
  })
]);
```

Sources: [services/characterActionHandler.ts:25-66](), [services/characterActionHandler.ts:217-389](), [services/characterActionHandler.ts:391-586]()

---

## Style Context Resolution

### Upstream Style Detection

Character generation retrieves visual style from upstream nodes:

```mermaid
graph TB
    CharNode["CHARACTER_NODE"]
    
    DirectInput["Direct Input Nodes<br/>Check node.inputs[]"]
    
    EpisodeNode["SCRIPT_EPISODE<br/>Check data.scriptVisualStyle"]
    PlannerNode["SCRIPT_PLANNER<br/>Check data.scriptVisualStyle<br/>data.scriptGenre<br/>data.scriptSetting"]
    StylePreset["STYLE_PRESET<br/>Check data.stylePrompt"]
    
    RecursiveSearch["Recursive Search<br/>findPlannerRecursive(node, visited)"]
    
    FallbackStyle["Fallback: style='3D'<br/>genre='', setting=''"]
    
    CharNode --> DirectInput
    DirectInput --> StylePreset
    DirectInput --> EpisodeNode
    DirectInput --> PlannerNode
    DirectInput --> RecursiveSearch
    RecursiveSearch --> PlannerNode
    PlannerNode --> FallbackStyle
    
    style CharNode fill:#e1f5ff
    style StylePreset fill:#fff4e1
    style FallbackStyle fill:#ffe1e1
```

**Resolution Priority:**
1. **STYLE_PRESET node**: Highest priority, returns `stylePreset.data.stylePrompt` directly
2. **SCRIPT_EPISODE node**: Check `scriptVisualStyle`, then trace to parent SCRIPT_PLANNER
3. **SCRIPT_PLANNER node**: Return `scriptVisualStyle`, `scriptGenre`, `scriptSetting`
4. **Recursive search**: Walk input graph until SCRIPT_PLANNER found
5. **Fallback**: Default to `'3D'` style if no upstream style found

**Style-to-Prompt Mapping:**

```typescript
function getVisualPromptPrefix(style: '3D' | 'REAL' | 'ANIME', genre: string, setting: string): string {
  switch (style) {
    case '3D':
      return `Xianxia 3D animation character, semi-realistic style, 
              high precision 3D modeling, PBR shading with soft translucency...`;
    case 'REAL':
      return `Professional portrait photography, photorealistic human, 
              cinematic photography, DSLR quality, 85mm lens...`;
    case 'ANIME':
      return `Anime character, 2D anime art, manga illustration style, 
              clean linework, crisp outlines...`;
  }
}
```

Sources: [services/characterActionHandler.ts:666-753]()

---

## Text Detection and Retry Logic

### Anti-Text Generation Strategy

Both expression and three-view generation implement text detection with automatic retry:

```mermaid
graph TB
    StartGen["Start Image Generation"]
    GenImage["generateImageWithFallback(prompt, model, ...)"]
    DetectText["detectTextInImage(image)<br/>Uses Gemini Vision API"]
    CheckAttempt["attempt < MAX_ATTEMPTS?<br/>(MAX_ATTEMPTS = 3)"]
    EnhancePrompt["Enhance negative prompt:<br/>+ 'NO TEXT. NO LABELS. NO LETTERS.'<br/>+ 'NO CHINESE CHARACTERS.'<br/>+ 'NO WATERMARKS. CLEAN IMAGE ONLY.'"]
    ReturnImage["Return image URL"]
    WarnUser["console.warn()<br/>'Still has text after retries'<br/>Return anyway"]
    
    StartGen --> GenImage
    GenImage --> DetectText
    DetectText -->|"hasText=true"| CheckAttempt
    DetectText -->|"hasText=false"| ReturnImage
    CheckAttempt -->|"Yes"| EnhancePrompt
    CheckAttempt -->|"No"| WarnUser
    EnhancePrompt --> GenImage
    WarnUser --> ReturnImage
    
    style DetectText fill:#fff4e1
    style WarnUser fill:#ffe1e1
```

**Implementation (Expression Sheet):**

```typescript
let exprImages: string[] = [];
let hasText = true;
let attempt = 0;
const MAX_ATTEMPTS = 3;

while (hasText && attempt < MAX_ATTEMPTS) {
  let currentPrompt = expressionPromptPair.zh;
  
  if (attempt > 0) {
    // Retry: enhance negative prompt
    currentPrompt = currentPrompt + 
      " NO TEXT. NO LABELS. NO LETTERS. NO CHINESE CHARACTERS. " +
      "NO ENGLISH TEXT. NO WATERMARKS. CLEAN IMAGE ONLY.";
  }
  
  exprImages = await generateImageWithFallback(
    currentPrompt,
    initialModel,
    [],
    { aspectRatio: '1:1', count: 1 },
    { nodeId, nodeType: node.type }
  );
  
  if (exprImages.length > 0) {
    hasText = await detectTextInImage(exprImages[0]);
  }
  attempt++;
}
```

**Why Text Detection Matters:**
- Character reference sheets must be clean for downstream use in video generation
- Text/labels in expression grids or three-views interfere with image-to-video models
- Gemini Vision API tends to add text labels if not explicitly prohibited

Sources: [services/characterActionHandler.ts:306-347](), [services/characterActionHandler.ts:504-540]()

---

## Code Entity Reference

### Service Layer Mapping

| Service File | Key Exports | Responsibilities |
|--------------|-------------|------------------|
| `services/characterActionHandler.ts` | `handleCharacterAction()`<br/>`handleGenerateExpression()`<br/>`handleGenerateThreeView()` | Routes character operations, manages generation workflow, uploads assets |
| `services/characterGenerationManager.ts` | `characterGenerationManager` singleton<br/>`CharacterGenerationState`<br/>`CharacterTask` | State management, task queuing, status tracking |
| `services/promptManager.ts` | `promptManager` singleton<br/>`buildExpressionPrompt()`<br/>`buildThreeViewPrompt()` | Prompt template selection, variable substitution, style adaptation |
| `services/geminiService.ts` | `generateCharacterProfile()`<br/>`generateSupportingCharacter()`<br/>`detectTextInImage()` | AI profile generation, text detection |
| `services/geminiServiceWithFallback.ts` | `generateImageWithFallback()` | Image generation with model fallback |
| `services/mediaStorageService.ts` | `uploadMediaToServer()` | Upload generated images to Tencent COS or server |

### Node Component Mapping

| Component File | Rendered Node Types | Key Functions |
|----------------|-------------------|---------------|
| `components/nodes/MediaContent.tsx` | All node types (media display) | Renders character profiles, expression sheets, three-view images |
| `components/nodes/BottomPanel.tsx` | All node types (action panels) | Renders character action buttons (generate expression, three-view, save) |
| `components/nodes/index.tsx` | All node types (main wrapper) | Orchestrates rendering, manages local state, handles user interactions |

Sources: [services/characterActionHandler.ts:1-770](), [services/characterGenerationManager.ts:1-680](), [services/promptManager.ts:1-583](), [components/nodes/MediaContent.tsx:1-3700](), [components/nodes/BottomPanel.tsx:1-1600]()

---

## Supporting vs Main Character Generation

### Generation Method Differences

| Aspect | Main Character (`roleType='main'`) | Supporting Character (`roleType='supporting'`) |
|--------|-----------------------------------|-----------------------------------------------|
| Profile Generation | `generateCharacterProfile()`<br/>Full psychological profile with 10+ fields | `generateSupportingCharacter()`<br/>Simplified profile (name, appearance, role) |
| Expression Sheet | **Required** before three-view<br/>9-grid with 9 different expressions | **Optional**<br/>Can skip directly to three-view |
| Three-View Generation | Uses expression sheet as reference image | Can generate without expression reference |
| Prompt Complexity | Detailed appearance + personality traits | Basic appearance only |
| UI Workflow | Profile → Expression → Three-View | Profile → Three-View (expression skipped) |

**Supporting Character Example:**

```typescript
if (config.method === 'SUPPORTING_ROLE') {
  // Simplified generation for supporting characters
  const { generateSupportingCharacter } = await import('./geminiService');
  
  profile = await characterGenerationManager.generateProfile(
    nodeId,
    charName,
    async () => {
      const result = await generateSupportingCharacter(
        charName,
        context,
        stylePrompt,
        getUserDefaultModel('text'),
        { nodeId, nodeType: node.type }
      );
      return result;
    }
  );
}
```

Sources: [services/characterActionHandler.ts:172-190](), [services/characterActionHandler.ts:442-453]()

---

## UI Rendering Flow

### Character Node Display

```mermaid
graph TB
    NodeIndex["components/nodes/index.tsx<br/>NodeComponent"]
    MediaContent["components/nodes/MediaContent.tsx<br/>MediaContent component"]
    BottomPanel["components/nodes/BottomPanel.tsx<br/>BottomPanel component"]
    
    CharacterCard["Character Card<br/>For each char in generatedCharacters[]"]
    ProfileSection["Profile Section<br/>basicStats, profession, personality"]
    ExpressionSection["Expression Sheet Section<br/>9-grid image display"]
    ThreeViewSection["Three-View Section<br/>3-view image display"]
    
    ActionButtons["Action Buttons<br/>Generate Expression<br/>Generate Three-View<br/>Save/Delete"]
    ConfigPanel["Configuration Panel<br/>AI_AUTO / AI_CUSTOM / LIBRARY<br/>Custom prompt input"]
    
    NodeIndex --> MediaContent
    NodeIndex --> BottomPanel
    
    MediaContent --> CharacterCard
    CharacterCard --> ProfileSection
    CharacterCard --> ExpressionSection
    CharacterCard --> ThreeViewSection
    
    BottomPanel --> ActionButtons
    BottomPanel --> ConfigPanel
    
    style NodeIndex fill:#e1f5ff
    style CharacterCard fill:#fff4e1
```

**Character Card Render Logic:**

Each character in `node.data.generatedCharacters` is rendered with:
1. **Header**: Character name, role type badge, status indicator
2. **Profile Fields**: Grid layout showing all profile attributes
3. **Expression Sheet**: Clickable image that opens in modal
4. **Three-View Sheet**: Clickable image that opens in modal
5. **Action Buttons**: Context-sensitive based on generation status

**Status Indicators:**

| Status | UI Display | Color |
|--------|-----------|-------|
| `GENERATING` | Spinning loader + "生成中..." | Blue/Cyan |
| `SUCCESS` | Checkmark icon | Green |
| `FAILED` | Error icon + error message | Red |
| `PENDING` | Dash icon | Gray |

Sources: [components/nodes/MediaContent.tsx:1-3700](), [components/nodes/BottomPanel.tsx:1-1600]()

---

# Page: Storyboard Nodes

# Storyboard Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StoryboardVideoNode.tsx
- server/model-config.json
- server/public/index.html
- services/geminiService.ts
- services/soraProviders/index.ts
- services/soraProviders/types.ts
- types.ts

</details>



## Purpose and Scope

This document covers the three node types responsible for storyboard generation and manipulation in AIYOU: `STORYBOARD_GENERATOR`, `STORYBOARD_IMAGE`, and `STORYBOARD_SPLITTER`. These nodes form a sequential pipeline that transforms script content into visual shot-by-shot references for video generation.

For script-to-storyboard workflow integration, see [Script Generation Nodes](#3.2). For using storyboard outputs in video production, see [Video Generation Nodes](#3.5).

## Storyboard Node Types Overview

The platform provides three specialized node types for storyboard creation and processing:

| Node Type | Purpose | Input | Output |
|-----------|---------|-------|--------|
| `STORYBOARD_GENERATOR` | Generate detailed shot descriptions from script | Episode script text | JSON array of shot metadata |
| `STORYBOARD_IMAGE` | Create visual grid layouts from shots | Shot descriptions | Base64 grid images (multi-page) |
| `STORYBOARD_SPLITTER` | Extract individual panels from grids | Grid images | Individual shot images with metadata |

Sources: [types.ts:32-53](), [types.ts:79-157]()

## Storyboard Generation Pipeline

The three nodes work together in a sequential pipeline where each node's output feeds the next:

```mermaid
graph LR
    ScriptEpisode["SCRIPT_EPISODE<br/>Episode Content"]
    
    StoryGen["STORYBOARD_GENERATOR<br/>Shot Planning"]
    ShotData["DetailedStoryboardShot[]<br/>JSON Metadata"]
    
    StoryImage["STORYBOARD_IMAGE<br/>Visual Grid Generation"]
    GridImages["Grid Images<br/>Base64 Multi-Page"]
    
    StorySplit["STORYBOARD_SPLITTER<br/>Panel Extraction"]
    SplitShots["SplitStoryboardShot[]<br/>Individual Panels"]
    
    VideoGen["STORYBOARD_VIDEO_GENERATOR<br/>Video Production"]
    
    ScriptEpisode -->|"episode text"| StoryGen
    StoryGen -->|"episodeStoryboard"| ShotData
    ShotData -->|"shots array"| StoryImage
    StoryImage -->|"storyboardGridImages[]"| GridImages
    GridImages -->|"selected nodes"| StorySplit
    StorySplit -->|"splitShots[]"| SplitShots
    SplitShots -->|"availableShots"| VideoGen
```

**Pipeline Flow:**
1. `STORYBOARD_GENERATOR` receives episode script and produces shot metadata
2. `STORYBOARD_IMAGE` converts shot metadata into visual grid layouts
3. `STORYBOARD_SPLITTER` extracts individual panels from grids
4. Video generation nodes consume the split shots for production

Sources: [types.ts:264-274](), [types.ts:277-279](), [components/StoryboardVideoNode.tsx:32-79]()

## STORYBOARD_GENERATOR Node

### Purpose

The `STORYBOARD_GENERATOR` node analyzes episode script content and breaks it down into individual cinematic shots with detailed metadata. It uses AI to determine shot composition, camera work, timing, and visual effects.

### Shot Data Structures

The node works with two related data structures depending on the use case:

#### StoryboardShot (Basic)

Used for simple storyboard generation with 8-field structure:

```typescript
interface StoryboardShot {
  id: string;
  subject: string;      // Character description
  scene: string;        // Location, time, atmosphere
  camera: string;       // Shot size, angle, movement
  lighting: string;     // Light sources and mood
  dynamics: string;     // Motion and effects
  audio: string;        // Sound design
  style: string;        // Visual aesthetic
  negative: string;     // Negative constraints
  imageUrl?: string;    // Generated image URL
  duration?: number;    // Shot length in seconds
  visualDescription?: string;
}
```

Sources: [types.ts:79-92]()

#### DetailedStoryboardShot (Professional)

Used for detailed episode breakdowns with cinematic terminology:

```typescript
interface DetailedStoryboardShot {
  id: string;
  shotNumber: number;
  duration: number;     // 1-4 seconds per shot
  
  // Scene information
  scene: string;        // "Location - Time - Position"
  characters: string[];
  
  // Cinematic parameters (uses industry-standard Chinese terms)
  shotSize: string;     // 景别: 大远景/远景/全景/中景/中近景/近景/特写/大特写
  cameraAngle: string;  // 拍摄角度: 视平/高位俯拍/低位仰拍/斜拍/越肩/鸟瞰
  cameraMovement: string; // 运镜: 固定/横移/俯仰/横摇/升降/轨道推拉/变焦推拉/正跟随/倒跟随/环绕/滑轨横移
  
  // Content
  visualDescription: string;
  dialogue: string;
  
  // Effects
  visualEffects: string;
  audioEffects: string;
  
  // Timeline
  startTime: number;
  endTime: number;
}
```

Sources: [types.ts:95-120]()

### AI Generation Process

The node uses the `DETAILED_STORYBOARD_INSTRUCTION` prompt to generate shots. Key constraints:

**Duration Control:**
- Each shot: 1-4 seconds (strictly enforced)
- Average shot length: 2-3 seconds for pacing
- Total duration must match or exceed target episode length

**Shot Count Calculation:**
- 1 minute content: minimum 20 shots (average 3s/shot)
- 2 minute content: minimum 40 shots
- 3 minute content: minimum 60 shots

**Intelligent Pacing:**
- Action scenes: 1-second shots (fast cuts)
- Dialogue scenes: 2-3 second shots
- Environmental shots: 3-4 second shots
- Climax moments: More frequent cuts (1-2s)

**Visual Description Requirements:**
The prompt enforces that every shot's `visualDescription` must start with the character's body posture in parentheses:

```
✅ Correct: "(秦烈躺在地上，浑身湿透)秦烈的眼睛里充满了不屈的怨毒..."
❌ Wrong: "秦烈的眼睛里充满了不屈的怨毒..."
```

This ensures physical continuity between consecutive shots.

Sources: [services/geminiService.ts:745-923]()

### Episode Storyboard Container

Shots are wrapped in an `EpisodeStoryboard` structure:

```typescript
interface EpisodeStoryboard {
  episodeTitle: string;
  totalDuration: number;  // seconds
  totalShots: number;
  shots: DetailedStoryboardShot[];
  visualStyle: string;    // '3D' | 'REAL' | 'ANIME'
}
```

This structure is stored in `node.data.episodeStoryboard` after generation.

Sources: [types.ts:122-128](), [types.ts:264-265]()

## STORYBOARD_IMAGE Node

### Purpose

The `STORYBOARD_IMAGE` node takes shot descriptions and generates visual grid layouts where multiple shots are arranged in a single image. This creates compact reference sheets for production planning.

### Grid Layout System

The node supports four grid types with configurable layouts:

| Grid Type | Layout | Panels | Use Case |
|-----------|--------|--------|----------|
| `'6'` | 2×3 | 6 shots | Quick overview |
| `'9'` | 3×3 | 9 shots | Standard storyboard |
| `'16'` | 4×4 | 16 shots | Detailed planning |
| `'25'` | 5×5 | 25 shots | High-density reference |

The grid configuration is defined by:

```typescript
interface GridConfig {
  gridType: StoryboardGridType;  // '6' | '9' | '16' | '25'
  shotsPerGrid: number;
  gridLayout: '2x3' | '3x3' | '4x4' | '5x5';
  cols: number;
  rows: number;
}
```

Sources: [types.ts:65-77]()

### Resolution Options

Three resolution tiers are available:

| Resolution | Typical Dimensions | Use Case |
|------------|-------------------|----------|
| `'1k'` | ~1280×720 per panel | Preview/draft |
| `'2k'` | ~2560×1440 per panel | Production reference |
| `'4k'` | ~3840×2160 per panel | High-quality reference |

Sources: [types.ts:68]()

### Panel Orientation

Panels can be generated in two aspect ratios:

- `'16:9'` - Landscape orientation (standard video)
- `'9:16'` - Portrait orientation (vertical video)

Sources: [types.ts:271]()

### Multi-Page Support

When shots exceed the grid capacity, the node automatically generates multiple pages:

```typescript
// Node data structure
{
  storyboardGridImages: string[];      // Array of base64 grid images
  storyboardGridType: StoryboardGridType;
  storyboardPanelOrientation: '16:9' | '9:16';
  storyboardResolution: StoryboardResolution;
  storyboardCurrentPage: number;       // 0-based index
  storyboardTotalPages: number;
}
```

**Example:** 30 shots with 9-panel grid = 4 pages (9+9+9+3)

Sources: [types.ts:268-274]()

### Grid Image Format

Each grid image is stored as a base64-encoded data URL with embedded metadata:
- Background color: `#1a1a1a` (dark gray)
- Panel spacing: 10px padding between cells
- Shot numbers overlaid on each panel
- Purple borders (`#a855f7`) around each cell

Sources: [components/StoryboardVideoNode.tsx:282-332]()

## STORYBOARD_SPLITTER Node

### Purpose

The `STORYBOARD_SPLITTER` node extracts individual shot panels from grid images, preserving all metadata from the original `DetailedStoryboardShot` structure. This enables downstream nodes to work with individual shots.

### Selection and Processing Flow

```mermaid
graph TB
    Input["User Selects<br/>STORYBOARD_IMAGE Nodes"]
    
    Collect["Collect Grid Images<br/>+ Shot Metadata"]
    
    Split["Canvas-based<br/>Image Splitting"]
    
    Metadata["Merge with<br/>DetailedStoryboardShot"]
    
    Output["SplitStoryboardShot[]<br/>With Images + Metadata"]
    
    Input --> Collect
    Collect --> Split
    Split --> Metadata
    Metadata --> Output
    
    Output --> VideoNode["STORYBOARD_VIDEO_GENERATOR<br/>availableShots"]
```

Sources: [types.ts:277-279]()

### SplitStoryboardShot Structure

The splitter produces an enriched shot structure that combines image data with cinematic metadata:

```typescript
interface SplitStoryboardShot {
  id: string;
  shotNumber: number;
  sourceNodeId: string;        // Origin STORYBOARD_IMAGE node
  sourcePage: number;          // Which page (0-based)
  panelIndex: number;          // Position in grid (0-8 for 9-grid)
  splitImage: string;          // Base64 of extracted panel
  
  // Resolution metadata (preserved from source)
  sourceResolution?: StoryboardResolution;  // '1k' | '2k' | '4k'
  sourceDimensions?: { width: number; height: number };
  splitDimensions?: { width: number; height: number };
  
  // All fields from DetailedStoryboardShot (inherited)
  scene: string;
  characters: string[];
  shotSize: string;            // 景别
  cameraAngle: string;         // 拍摄角度
  cameraMovement: string;      // 运镜方式
  visualDescription: string;
  dialogue: string;
  visualEffects: string;
  audioEffects: string;
  startTime: number;
  endTime: number;
  duration: number;
}
```

**Key Features:**
- Combines visual panel data (`splitImage`) with all cinematic metadata
- Preserves source tracking (`sourceNodeId`, `sourcePage`, `panelIndex`)
- Maintains resolution information for quality control
- Shot number provides ordering for sequencing

Sources: [types.ts:131-157]()

### Splitting Algorithm

The splitting process uses HTML5 Canvas API to extract panels:

1. **Load source grid image** - Decode base64 to Image object
2. **Calculate panel dimensions** - Based on grid type (2×3, 3×3, etc.)
3. **Account for padding** - Extract individual cells considering 10px spacing
4. **Extract to canvas** - Draw each panel to separate canvas
5. **Convert to base64** - Encode as PNG data URL
6. **Attach metadata** - Merge with corresponding `DetailedStoryboardShot`

The splitter preserves exact pixel dimensions and aspect ratios from the source grid.

Sources: [components/StoryboardVideoNode.tsx:254-332]()

## Grid Configuration System

### Grid Type Mappings

The platform uses a centralized grid configuration system:

```mermaid
graph LR
    User["User Selects Grid Type"]
    
    Config["GridConfig Object"]
    
    Props["gridType: '6'<br/>shotsPerGrid: 6<br/>gridLayout: '2x3'<br/>cols: 2<br/>rows: 3"]
    
    Gen["Image Generation<br/>geminiService"]
    
    User --> Config
    Config --> Props
    Props --> Gen
```

### Configuration Table

| `gridType` | `shotsPerGrid` | `gridLayout` | `cols` | `rows` | Aspect Optimization |
|------------|----------------|--------------|--------|--------|---------------------|
| `'6'` | 6 | `'2x3'` | 2 | 3 | Vertical content |
| `'9'` | 9 | `'3x3'` | 3 | 3 | Balanced layout |
| `'16'` | 16 | `'4x4'` | 4 | 4 | High density |
| `'25'` | 25 | `'5x5'` | 5 | 5 | Maximum coverage |

**Resolution Impact:**
- `1k` + 9-grid ≈ 400×300px per panel
- `2k` + 9-grid ≈ 800×600px per panel
- `4k` + 9-grid ≈ 1280×960px per panel

Sources: [types.ts:71-77]()

## Integration with Video Generation

### Storyboard to Video Pipeline

Split storyboard shots are the primary input for the `STORYBOARD_VIDEO_GENERATOR` node:

```mermaid
graph TB
    Splitter["STORYBOARD_SPLITTER<br/>node.data.splitShots[]"]
    
    VideoGen["STORYBOARD_VIDEO_GENERATOR<br/>Selection Phase"]
    
    Available["data.availableShots<br/>SplitStoryboardShot[]"]
    
    Select["User Selects Shots<br/>data.selectedShotIds[]"]
    
    Prompt["AI Prompt Generation<br/>Video Description"]
    
    Fusion["Image Fusion<br/>Multi-panel Reference"]
    
    Task["Video Task Submission<br/>Platform API"]
    
    Splitter -->|"upstream connection"| VideoGen
    VideoGen --> Available
    Available --> Select
    Select --> Prompt
    Select --> Fusion
    Prompt --> Task
    Fusion --> Task
```

### Data Flow

1. **Shot Collection:** Video node reads `splitShots[]` from connected `STORYBOARD_SPLITTER` nodes
2. **Shot Selection:** User chooses which shots to include in video via `selectedShotIds[]`
3. **Prompt Generation:** AI combines visual descriptions from selected shots
4. **Image Fusion:** Selected shot images are merged into a single reference grid
5. **Video Generation:** Fused image + prompt sent to video generation API

Sources: [components/StoryboardVideoNode.tsx:32-79](), [types.ts:344-360]()

### Shot Metadata Utilization

The video generation process leverages rich shot metadata:

| Metadata Field | Video Generation Use |
|----------------|----------------------|
| `visualDescription` | Included in video prompt |
| `shotSize` | Camera framing instructions |
| `cameraMovement` | Motion planning |
| `duration` | Video length calculation |
| `splitImage` | Visual reference for consistency |
| `characters` | Character reference matching |

This metadata ensures video generation accurately reflects the storyboard vision.

Sources: [types.ts:131-157](), [services/geminiService.ts:415-436]()

## Node Connection Rules

### Valid Input Connections

The storyboard nodes have strict connection requirements defined in `NODE_DEPENDENCY_RULES`:

**STORYBOARD_GENERATOR:**
- Must connect from: `PROMPT_INPUT` or `SCRIPT_EPISODE`
- Purpose: Receives episode script text

**STORYBOARD_IMAGE:**
- Must connect from: `STORYBOARD_GENERATOR`
- Purpose: Receives shot metadata for visualization

**STORYBOARD_SPLITTER:**
- Must connect from: `STORYBOARD_IMAGE` (supports multiple sources)
- Purpose: Collects grid images for panel extraction

### Example Valid Workflow

```
SCRIPT_EPISODE → STORYBOARD_GENERATOR → STORYBOARD_IMAGE → STORYBOARD_SPLITTER → STORYBOARD_VIDEO_GENERATOR
```

This enforces the sequential pipeline structure required for proper data flow.

Sources: The connection rules are defined in the workflow validation system referenced in the high-level diagrams.

---

**Summary:** The three storyboard nodes form a specialized pipeline that converts script text into production-ready shot references. `STORYBOARD_GENERATOR` provides detailed cinematic metadata, `STORYBOARD_IMAGE` creates visual grids, and `STORYBOARD_SPLITTER` extracts individual panels with preserved metadata for downstream video generation.

---

# Page: Video Generation Nodes

# Video Generation Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StoryboardVideoNode.tsx
- handlers/useNodeActions.ts
- server/index.js
- services/nodes/storyboardVideoGenerator.service.ts
- services/soraProviders/index.ts
- services/soraProviders/sutuProvider.ts
- services/soraProviders/types.ts
- services/soraProviders/yunwuProvider.ts
- services/soraService.ts
- services/videoProviders/klingProvider.ts
- types.ts

</details>



This document covers the video generation nodes in the AIYOU platform, which handle AI-powered video creation from text prompts and storyboard images. These nodes support multiple video generation providers (Sora, Kling, Luma, Veo, Runway) and implement a multi-stage pipeline for prompt generation, image fusion, and video synthesis.

For information about storyboard creation and shot planning, see [Storyboard Nodes](#3.4). For script-to-video workflows, see [Script Generation Nodes](#3.2). For character reference integration, see [Character Design Nodes](#3.3).

---

## Architecture Overview

The video generation system implements a provider-based architecture that abstracts multiple AI video platforms behind a unified interface. The system supports two primary workflows: direct Sora generation and storyboard-based multi-shot video generation.

### Video Generation System Architecture

```mermaid
graph TB
    subgraph "Node Layer"
        SORA["SORA_VIDEO_GENERATOR<br/>NodeType enum"]
        SORA_CHILD["SORA_VIDEO_CHILD<br/>Result display"]
        STORYBOARD_GEN["STORYBOARD_VIDEO_GENERATOR<br/>Multi-shot pipeline"]
        STORYBOARD_CHILD["STORYBOARD_VIDEO_CHILD<br/>Result display"]
        VIDEO_EDITOR["VIDEO_EDITOR<br/>Post-processing"]
    end
    
    subgraph "Service Layer"
        SoraService["soraService.ts<br/>submitSoraTask()<br/>pollSoraTaskUntilComplete()"]
        VideoGenService["videoGenerationService.ts<br/>generateVideoFromStoryboard()"]
        StoryboardVideoService["storyboardVideoGenerator.service.ts<br/>BaseNodeService implementation"]
        PromptBuilder["promptBuilderFactory<br/>GenericBuilder"]
    end
    
    subgraph "Provider Abstraction"
        ProviderRegistry["getProvider()<br/>soraProviders/index.ts"]
        SutuProvider["SutuProvider<br/>速创 API"]
        YunwuProvider["YunwuProvider<br/>云雾 API"]
        DayuapiProvider["DayuapiProvider<br/>大洋芋 API"]
        KlingProvider["KlingVideoProvider<br/>Kling AI"]
        LumaProvider["LumaVideoProvider<br/>Luma AI"]
    end
    
    subgraph "Backend Proxy"
        ProxyServer["server/index.js<br/>Express endpoints"]
        SutuProxy["/api/sutu/create<br/>/api/sutu/query"]
        YunwuProxy["/api/yunwu/create<br/>/api/yunwu/query"]
        DayuapiProxy["/api/dayuapi/create<br/>/api/dayuapi/query"]
        KlingProxy["/api/kling/create<br/>/api/kling/query"]
    end
    
    subgraph "External APIs"
        SutuAPI["速创 API<br/>api.wuyinkeji.com"]
        YunwuAPI["云雾 API<br/>yunwu.ai/v1"]
        DayuapiAPI["大洋芋 API<br/>api.dyuapi.com"]
        KlingAPI["Kling API<br/>api.klingai.com"]
    end
    
    SORA --> SoraService
    STORYBOARD_GEN --> VideoGenService
    STORYBOARD_GEN --> StoryboardVideoService
    
    SoraService --> ProviderRegistry
    VideoGenService --> ProviderRegistry
    StoryboardVideoService --> PromptBuilder
    
    ProviderRegistry --> SutuProvider
    ProviderRegistry --> YunwuProvider
    ProviderRegistry --> DayuapiProvider
    ProviderRegistry --> KlingProvider
    ProviderRegistry --> LumaProvider
    
    SutuProvider --> ProxyServer
    YunwuProvider --> ProxyServer
    DayuapiProvider --> ProxyServer
    KlingProvider --> ProxyServer
    
    ProxyServer --> SutuProxy
    ProxyServer --> YunwuProxy
    ProxyServer --> DayuapiProxy
    ProxyServer --> KlingProxy
    
    SutuProxy --> SutuAPI
    YunwuProxy --> YunwuAPI
    DayuapiProxy --> DayuapiAPI
    KlingProxy --> KlingAPI
    
    SoraService --> SORA_CHILD
    VideoGenService --> STORYBOARD_CHILD
```

**Sources:** [types.ts:32-53](), [services/soraService.ts:1-274](), [services/soraProviders/index.ts:1-64](), [services/nodes/storyboardVideoGenerator.service.ts:1-470](), [server/index.js:300-892]()

---

## Node Types

### SORA_VIDEO_GENERATOR

The `SORA_VIDEO_GENERATOR` node handles Sora 2.0 video generation with support for Story Mode (multi-shot sequences), task grouping, and batch processing. It organizes shots into task groups and generates videos sequentially.

#### Node Data Structure

The node stores its state in a `SoraTaskGroup[]` array, where each task group represents a batch of shots to be generated together:

| Field | Type | Description |
|-------|------|-------------|
| `taskGroups` | `SoraTaskGroup[]` | Array of shot groups for generation |
| `sora2Config` | `Sora2UserConfig` | Global configuration (aspect ratio, duration, HD) |
| `currentTaskId` | `string?` | Currently executing task ID |

Each `SoraTaskGroup` contains:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique task group identifier |
| `taskNumber` | `number` | Sequential task number |
| `splitShots` | `SplitStoryboardShot[]` | Shots included in this group |
| `soraPrompt` | `string` | Generated Story Mode prompt |
| `referenceImage` | `string?` | Fused reference image URL |
| `generationStatus` | `'idle' \| 'prompt_ready' \| 'image_fused' \| 'uploading' \| 'generating' \| 'completed' \| 'failed'` | Task lifecycle state |
| `videoUrl` | `string?` | Generated video URL |
| `provider` | `'yunwu' \| 'sutu' \| 'yijiapi' \| 'kie' \| 'dayuapi'` | Selected API provider |

**Sources:** [types.ts:305-309](), [types.ts:458-503]()

#### Generation Workflow

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> prompt_ready: Generate Prompt
    prompt_ready --> image_fused: Fuse Images
    image_fused --> uploading: Upload to OSS
    uploading --> generating: Submit Task
    generating --> completed: Video Ready
    generating --> failed: Error
    completed --> [*]
    failed --> [*]
    
    note right of prompt_ready
        buildSoraStoryPrompt()
        formats shots as Story Mode
    end note
    
    note right of image_fused
        fuseStoryboardWithCharacterViews()
        combines shots into grid
    end note
    
    note right of generating
        submitSoraTask()
        pollSoraTaskUntilComplete()
    end note
```

**Sources:** [types.ts:484](), [services/soraService.ts:196-273]()

#### Action Handlers

The node responds to several actions defined in `useNodeActions.ts`:

| Action | Trigger | Implementation |
|--------|---------|----------------|
| `regenerate-prompt:{index}` | User clicks "重新生成" | Calls `promptBuilderFactory.getByNodeType()` with black screen options |
| `edit-shots:{index}` | User clicks "编辑分镜" | Opens shot editing interface (placeholder) |
| `remove-sensitive-words:{index}` | User clicks "去敏感词" | Calls `removeSensitiveWords()` via AI |
| `generate-video:{index}` | User clicks "生成视频" | Executes full pipeline: upload → submit → poll |
| `retry-video:{index}` | User clicks "重试" | Re-runs video generation with same config |

**Sources:** [handlers/useNodeActions.ts:309-456]()

#### Provider Selection

The node uses the provider system defined in `soraProviders/`:

```typescript
// Get current provider
const providerName = getSoraProvider(); // 'yunwu' | 'sutu' | etc.
const apiKey = getProviderApiKey();
const provider = getProvider(providerName);

// Submit task
const result = await provider.submitTask(params, apiKey, context);

// Poll status
const status = await provider.checkStatus(taskId, apiKey, onProgress, context);
```

Each provider implements the `SoraProvider` interface with:
- `transformConfig()` - Converts `Sora2UserConfig` to provider-specific format
- `submitTask()` - Submits video generation task
- `checkStatus()` - Polls task status with progress callback

**Sources:** [services/soraService.ts:39-85](), [services/soraProviders/types.ts:60-99](), [services/soraProviders/index.ts:27-33]()

---

### SORA_VIDEO_CHILD

Child nodes created by `SORA_VIDEO_GENERATOR` to display individual video results. Each child represents one completed task group.

#### Node Data Structure

| Field | Type | Description |
|-------|------|-------------|
| `parentId` | `string` | Parent generator node ID |
| `provider` | `'yunwu' \| 'sutu' \| ...` | Provider used for generation |
| `taskGroupId` | `string` | Associated task group ID |
| `taskNumber` | `number` | Task group number |
| `soraPrompt` | `string` | Prompt used for generation |
| `videoUrlWatermarked` | `string?` | Video URL with watermark |
| `videoUri` | `string?` | Clean video URL |
| `isCompliant` | `boolean` | Content policy compliance status |
| `violationReason` | `string?` | Reason for rejection if non-compliant |
| `locallySaved` | `boolean` | Whether video is cached locally |

**Sources:** [types.ts:293-303]()

#### Rendering

Child nodes use a simple video player with download functionality. The implementation avoids IndexedDB caching for Sora videos due to size constraints:

```typescript
// Video is displayed directly from URL
<video src={videoUrl} controls />

// Download handler fetches from original URL
const handleDownload = async () => {
  const response = await fetch(videoUrl);
  const blob = await response.blob();
  // ... download logic
};
```

**Sources:** [components/StoryboardVideoNode.tsx:609-769]()

---

### STORYBOARD_VIDEO_GENERATOR

The `STORYBOARD_VIDEO_GENERATOR` node implements a 5-stage state machine for generating videos from storyboard shots. It supports multi-platform video generation (Kling, Luma, Veo, Runway) with image fusion and prompt enhancement.

#### State Machine

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> selecting: Fetch Shots
    selecting --> prompting: Generate Prompt
    prompting --> generating: Generate Video
    generating --> completed: Success
    completed --> prompting: Adjust & Retry
    
    note right of idle
        Empty state
        Action button in UI
    end note
    
    note right of selecting
        Load from STORYBOARD_SPLITTER
        Display shot selection grid
    end note
    
    note right of prompting
        AI-generated prompt
        Image fusion (optional)
        Model configuration
    end note
    
    note right of generating
        Progress: 0-30% upload
        30-100% video generation
        Polling every 10s
    end note
```

**Sources:** [components/StoryboardVideoNode.tsx:24-557](), [services/nodes/storyboardVideoGenerator.service.ts:44-67]()

#### Stage 1: Idle → Selecting (Fetch Shots)

When the user clicks "获取分镜", the node executes:

```typescript
// StoryboardVideoGeneratorNodeService.fetchShots()
const splitterNode = this.getUpstreamNode(context, node.id, NodeType.STORYBOARD_SPLITTER);
const splitShots = splitterNode.data.splitShots || [];
const characterNode = this.findUpstreamNode(context, node.id, NodeType.CHARACTER_NODE);
const characterData = characterNode?.data?.generatedCharacters || [];

this.updateNodeData(node.id, {
  availableShots: splitShots,
  selectedShotIds: [],
  characterData,
  status: 'selecting',
  childNodeIds: [],
});
```

The UI renders a two-column layout:
- **Left:** Selected shots grid (2-column grid with thumbnails)
- **Right:** All shots list (scrollable with checkboxes)

**Sources:** [services/nodes/storyboardVideoGenerator.service.ts:72-108](), [components/StoryboardVideoNode.tsx:76-223]()

#### Stage 2: Selecting → Prompting (Generate Prompt)

When the user clicks "生成提示词", the system:

1. Retrieves upstream style context (3D/REAL/ANIME from SCRIPT_PLANNER)
2. Calls `promptBuilderFactory.getByNodeType()` to generate AI prompt
3. Initializes default model configuration

```typescript
// Get visual style from upstream
const { style: styleType, genre, setting } = this.getUpstreamStyleContext(node, context);
const stylePrompt = this.getVisualStylePrompt(styleType);

// Generate prompt using GenericBuilder
const builder = promptBuilderFactory.getByNodeType(NodeType.STORYBOARD_VIDEO_GENERATOR);
const prompt = await builder.build(selectedShots, {
  visualStyle: stylePrompt,
  context: `类型：${genre}，背景：${setting}`,
  preserveDialogue: true  // Keep original dialogue, don't translate
});

// Initialize defaults
const defaultConfig = {
  selectedPlatform: 'yunwuapi',
  selectedModel: 'luma',
  modelConfig: {
    aspect_ratio: '16:9',
    duration: '5',
    quality: 'standard',
  },
  enableImageFusion: false,
  fusionLayout: 'grid',
  fusionColumns: 3,
  includeCharacterViews: false,
};
```

**Sources:** [services/nodes/storyboardVideoGenerator.service.ts:110-172](), [services/nodes/storyboardVideoGenerator.service.ts:398-468]()

#### Stage 3: Prompting UI (Edit & Configure)

The prompting stage displays a two-column interface:

**Left Column:** Storyboard images + fused image
- Grid of selected shots (2-column layout)
- "生成分镜融合图" button triggers image fusion
- Fused image preview with download/expand options

**Right Column:** Prompt editor
- Editable textarea for generated prompt
- Reset button (only enabled if `promptModified === true`)

The image fusion algorithm:

```typescript
// handleImageFusion() in StoryboardVideoNode.tsx
const canvas = document.createElement('canvas');
const ctx = canvas.getContext('2d');

// Load all images
const images = await Promise.all(
  selectedShots.map(shot => loadImage(shot.splitImage))
);

// Calculate grid layout
const cols = Math.ceil(Math.sqrt(selectedShots.length));
const rows = Math.ceil(selectedShots.length / cols);

// Set cell size (max 400px width)
const cellWidth = Math.min(400, maxNaturalWidth);
const cellHeight = Math.round(cellWidth / cellAspect);
const padding = 10;

canvas.width = cols * cellWidth + (cols + 1) * padding;
canvas.height = rows * cellHeight + (rows + 1) * padding + 30;

// Draw each image in grid (contain mode)
images.forEach((img, index) => {
  const col = index % cols;
  const row = Math.floor(index / cols);
  const scale = Math.min(cellWidth / img.naturalWidth, cellHeight / img.naturalHeight);
  // ... draw with centering
});

// Upload to server
const fusedDataUrl = canvas.toDataURL('image/png');
const fusedUrl = await uploadMediaToServer(fusedDataUrl, { nodeId, type: 'image' });
```

**Sources:** [components/StoryboardVideoNode.tsx:228-472](), [components/StoryboardVideoNode.tsx:236-332]()

#### Stage 4: Prompting → Generating (Generate Video)

When the user clicks "生成视频" (in the action panel), the node executes:

```typescript
// StoryboardVideoGeneratorNodeService.generateVideo()

// 1. Image fusion (if enabled)
if (data.enableImageFusion) {
  const characterViews = data.includeCharacterViews && data.characterData?.[0]
    ? {
        frontView: data.characterData[0].frontView,
        sideView: data.characterData[0].sideView,
        backView: data.characterData[0].backView,
      }
    : {};
  
  const fusedImage = await fuseStoryboardWithCharacterViews(
    selectedShots,
    characterViews,
    { layout: data.fusionLayout, columns: data.fusionColumns }
  );
  
  // Upload to OSS or local storage
  const ossConfig = getOSSConfig();
  if (ossConfig) {
    referenceImageUrl = await uploadFileToOSS(fusedImage, fileName, ossConfig);
  } else {
    referenceImageUrl = await uploadToLocal(fusedImage, fileName, projectId, episodeId, 'image');
  }
}

// 2. Get platform API key
const platformCode = data.selectedPlatform || 'yunwuapi';
const apiKey = getVideoPlatformApiKey(platformCode);

// 3. Generate video
const result = await generateVideoFromStoryboard(
  platformCode,
  model,
  data.generatedPrompt,
  referenceImageUrl,
  data.modelConfig,
  apiKey,
  {
    onProgress: (message, progress) => {
      const adjustedProgress = 30 + Math.round(progress * 0.7);
      this.updateNodeData(node.id, { progress: adjustedProgress, statusMessage: message });
    }
  }
);

// 4. Create child node
const childNodeId = await this.createChildNode(node, result, context);
```

Progress mapping:
- 0-10%: Image fusion
- 10-20%: OSS upload
- 20-30%: Task submission
- 30-100%: Video generation (polled from provider)

**Sources:** [services/nodes/storyboardVideoGenerator.service.ts:174-299]()

#### Stage 5: Generating → Completed

When video generation completes, the node:

1. Creates a `STORYBOARD_VIDEO_CHILD` node at `(x+300, y)` offset
2. Updates `childNodeIds` array
3. Sets status to `'completed'`
4. Displays the result in the child node

The system then returns to the prompting state (`renderCompleted()` calls `renderPrompting()`), allowing users to adjust parameters and regenerate.

**Sources:** [services/nodes/storyboardVideoGenerator.service.ts:285-293](), [components/StoryboardVideoNode.tsx:527-530]()

---

### STORYBOARD_VIDEO_CHILD

Child nodes created by `STORYBOARD_VIDEO_GENERATOR` to display video results. Similar to `SORA_VIDEO_CHILD` but includes platform/model metadata.

#### Node Data Structure

| Field | Type | Description |
|-------|------|-------------|
| `prompt` | `string` | Prompt used for generation |
| `platformInfo` | `{ platformCode, modelName }` | Platform and model identifiers |
| `modelConfig` | `{ aspect_ratio, duration, quality }` | Model configuration snapshot |
| `videoUrl` | `string` | Generated video URL |
| `videoDuration` | `number?` | Video duration in seconds |
| `videoResolution` | `string?` | Resolution (e.g., "1920x1080") |
| `fusedImageUrl` | `string?` | Reference image used |
| `promptExpanded` | `boolean` | UI state for prompt visibility |

**Sources:** [types.ts:600-625](), [types.ts:328-339]()

#### Rendering

The child node renders a video player with native controls and a right-click context menu:

```typescript
// components/StoryboardVideoNode.tsx (StoryboardVideoChildNodeComponent)
<video
  src={videoUrl}
  controls  // Native browser controls (includes download)
  loop
  playsInline
  onContextMenu={(e) => {
    e.preventDefault();
    setContextMenu({ x: e.clientX, y: e.clientY });
  }}
/>

// Right-click context menu
{contextMenu && (
  <div style={{ left: contextMenu.x, top: contextMenu.y }}>
    <button onClick={handleDownload}>下载视频</button>
  </div>
)}
```

**Sources:** [components/StoryboardVideoNode.tsx:609-769]()

---

### VIDEO_EDITOR

The `VIDEO_EDITOR` node type is defined in the type system but has minimal implementation in the current codebase. It's designed for post-processing and editing generated videos.

**Node Type:** `NodeType.VIDEO_EDITOR`

**Current Status:** Placeholder for future video editing features (trimming, merging, effects).

**Sources:** [types.ts:52]()

---

## Provider System

The video generation system uses a provider abstraction pattern to support multiple AI video platforms. Providers are organized into two categories:

### Sora Providers

Located in `services/soraProviders/`, these handle Sora 2.0-compatible APIs:

| Provider | Name | API Endpoint | Features |
|----------|------|--------------|----------|
| SutuProvider | `'sutu'` | `api.wuyinkeji.com` | Standard + Pro models, 10-25s duration |
| YunwuProvider | `'yunwu'` | `yunwu.ai/v1` | Veo 3.1, auto prompt enhancement |
| DayuapiProvider | `'dayuapi'` | `api.dyuapi.com` | Multiple models, image-to-video |
| KieProvider | `'kie'` | TBD | Placeholder |
| YijiapiProvider | `'yijiapi'` | TBD | Placeholder |

**Sources:** [services/soraProviders/index.ts:13-19]()

### Video Providers

Located in `services/videoProviders/`, these handle other video generation platforms:

| Provider | Name | Models | Max Duration |
|----------|------|--------|--------------|
| KlingVideoProvider | `'kling'` | Kling AI models | 10s |
| LumaVideoProvider | `'luma'` | Luma Dream Machine | 5s |
| VeoVideoProvider | `'veo'` | Google Veo | 15s |
| RunwayVideoProvider | `'runway'` | Runway Gen-3 | 10s |

**Sources:** [services/videoProviders/klingProvider.ts:16-25]()

### Provider Interface

All Sora providers implement the `SoraProvider` interface:

```typescript
interface SoraProvider {
  readonly name: SoraProviderType;
  readonly displayName: string;
  
  transformConfig(userConfig: Sora2UserConfig): ProviderSpecificConfig;
  
  submitTask(
    params: SoraSubmitParams,
    apiKey: string,
    context?: CallContext
  ): Promise<SoraSubmitResult>;
  
  checkStatus(
    taskId: string,
    apiKey: string,
    onProgress?: (progress: number) => void,
    context?: CallContext
  ): Promise<SoraVideoResult>;
}
```

**Sources:** [services/soraProviders/types.ts:60-99]()

### Configuration Transformation

Each provider transforms the universal `Sora2UserConfig` to provider-specific formats:

**YunwuProvider (Veo 3.1 format):**
```typescript
transformConfig(userConfig: Sora2UserConfig): ProviderSpecificConfig {
  return {
    aspect_ratio: userConfig.aspect_ratio,  // '16:9' | '9:16'
    enhance_prompt: false,  // Disabled to avoid translation timeout
    enable_upsample: true,  // Enable quality upsampling
  };
}
```

**SutuProvider (Standard/Pro format):**
```typescript
transformConfig(userConfig: Sora2UserConfig): ProviderSpecificConfig {
  return {
    aspect_ratio: userConfig.aspect_ratio,
    duration: userConfig.duration,
    hd: userConfig.hd,  // true = Pro, false = Standard
  };
}
```

**Sources:** [services/soraProviders/yunwuProvider.ts:30-49](), [services/soraProviders/sutuProvider.ts:30-36]()

### Backend Proxy Architecture

All provider API calls route through the Express backend server to:
- Secure API keys (not exposed to frontend)
- Enable CORS for third-party APIs
- Log requests for debugging
- Handle rate limiting

```mermaid
sequenceDiagram
    participant F as Frontend<br/>SoraProvider
    participant P as Backend Proxy<br/>localhost:3002
    participant A as External API<br/>Third-party
    
    F->>P: POST /api/yunwu/create<br/>X-API-Key: ***
    P->>A: POST yunwu.ai/v1/video/create<br/>Authorization: Bearer ***
    A-->>P: { id: "task_123", status: "pending" }
    P-->>F: { id: "task_123", status: "pending" }
    
    loop Polling (every 10s)
        F->>P: GET /api/yunwu/query?id=task_123
        P->>A: GET yunwu.ai/v1/video/query?id=task_123
        A-->>P: { status: "processing", progress: 50 }
        P-->>F: { status: "processing", progress: 50 }
    end
    
    F->>P: GET /api/yunwu/query?id=task_123
    P->>A: GET yunwu.ai/v1/video/query?id=task_123
    A-->>P: { status: "completed", url: "https://..." }
    P-->>F: { status: "completed", url: "https://..." }
```

**Backend Endpoints:**

| Provider | Submit Endpoint | Query Endpoint |
|----------|----------------|----------------|
| Yunwu | `POST /api/yunwu/create` | `GET /api/yunwu/query?id={id}` |
| Sutu | `POST /api/sutu/create` | `GET /api/sutu/query?id={id}` |
| Dayuapi | `POST /api/dayuapi/create` | `GET /api/dayuapi/query?id={id}` |
| Kling | `POST /api/kling/create` | `GET /api/kling/query?id={id}` |

**Sources:** [server/index.js:493-719](), [services/soraProviders/yunwuProvider.ts:54-132](), [services/soraProviders/sutuProvider.ts:42-156]()

---

## Video Generation Pipeline

### Sora Story Mode Pipeline

The complete Sora video generation flow (used by `SORA_VIDEO_GENERATOR`):

```mermaid
sequenceDiagram
    participant U as User Action
    participant N as Node Handler<br/>useNodeActions.ts
    participant S as SoraService<br/>soraService.ts
    participant P as Provider<br/>YunwuProvider
    participant O as OSS Service<br/>ossService.ts
    participant B as Backend Proxy
    participant A as API
    
    U->>N: Click "生成视频"
    N->>N: buildSoraStoryPrompt()<br/>Format shots as Story Mode
    
    alt Has reference image (base64)
        N->>O: uploadFileToOSS()<br/>Convert base64 to URL
        O-->>N: OSS URL
    end
    
    N->>S: generateSoraVideo(taskGroup)
    S->>P: submitTask(prompt, imageUrl, config)
    P->>B: POST /api/yunwu/create
    B->>A: POST yunwu.ai/v1/video/create
    A-->>B: { id: "task_123" }
    B-->>P: { id: "task_123" }
    P-->>S: { id: "task_123", status: "queued" }
    
    loop Poll every 5s (max 40 min)
        S->>P: checkStatus(taskId)
        P->>B: GET /api/yunwu/query?id=task_123
        B->>A: GET yunwu.ai/v1/video/query
        A-->>B: { status: "processing", progress: 50 }
        B-->>P: { status: "processing", progress: 50 }
        P-->>S: { status: "processing", progress: 50 }
        S->>N: onProgress(50)
        N->>U: Update UI: 50%
    end
    
    A-->>B: { status: "completed", url: "https://..." }
    B-->>P: { status: "completed", url: "https://..." }
    P-->>S: { status: "completed", videoUrl: "https://..." }
    S-->>N: VideoResult
    N->>N: Create SORA_VIDEO_CHILD node
    N->>U: Display video
```

**Key Functions:**

- `buildSoraStoryPrompt(shots)` - Formats shots as Sora 2 Story Mode prompt
- `submitSoraTask(prompt, imageUrl, config)` - Submits task to selected provider
- `pollSoraTaskUntilComplete(taskId)` - Polls until completion (max 240 attempts × 10s = 40 min)
- `generateSoraVideo(taskGroup)` - Complete workflow wrapper

**Sources:** [services/soraService.ts:24-33](), [services/soraService.ts:39-85](), [services/soraService.ts:116-192](), [services/soraService.ts:196-273]()

### Storyboard Video Pipeline

The multi-shot video generation flow (used by `STORYBOARD_VIDEO_GENERATOR`):

```mermaid
sequenceDiagram
    participant U as User
    participant N as StoryboardVideoNode
    participant S as StoryboardVideoService
    participant P as PromptBuilder
    participant F as ImageFusion
    participant V as VideoGenService
    participant Prov as VideoProvider
    
    U->>N: Click "获取分镜"
    N->>S: execute() [idle → selecting]
    S->>S: fetchShots()<br/>Get from STORYBOARD_SPLITTER
    S-->>N: { availableShots, characterData }
    N->>U: Display shot selection UI
    
    U->>N: Select shots + Click "生成提示词"
    N->>S: execute() [selecting → prompting]
    S->>S: getUpstreamStyleContext()<br/>Find SCRIPT_PLANNER
    S->>P: promptBuilderFactory.getByNodeType()<br/>STORYBOARD_VIDEO_GENERATOR
    P->>P: GenericBuilder.build(shots, options)
    P-->>S: AI-generated prompt
    S-->>N: { generatedPrompt, defaultConfig }
    N->>U: Display prompt editor
    
    U->>N: Configure + Click "生成视频"
    N->>S: execute() [prompting → generating]
    
    opt Image fusion enabled
        S->>F: fuseStoryboardWithCharacterViews()
        F-->>S: base64 fused image
        S->>S: uploadFileToOSS() or uploadToLocal()
    end
    
    S->>V: generateVideoFromStoryboard()
    V->>Prov: VideoProvider.submitTask()
    Prov-->>V: { taskId }
    
    loop Poll status
        V->>Prov: VideoProvider.checkStatus()
        Prov-->>V: { status, progress }
        V->>S: onProgress(message, progress)
        S->>N: Update progress bar
    end
    
    Prov-->>V: { status: "completed", videoUrl }
    V-->>S: VideoResult
    S->>S: createChildNode()<br/>STORYBOARD_VIDEO_CHILD
    S-->>N: { childNodeId }
    N->>U: Display completed state
```

**Sources:** [services/nodes/storyboardVideoGenerator.service.ts:44-299](), [components/StoryboardVideoNode.tsx:24-557]()

---

## Configuration and Models

### Model Configuration Types

The system uses three levels of configuration:

**1. User Config (UI Layer):**
```typescript
interface Sora2UserConfig {
  aspect_ratio: '16:9' | '9:16';
  duration: '10' | '15' | '25';  // seconds
  hd: boolean;  // Pro quality vs Standard
}
```

**2. Video Model Config (Platform Layer):**
```typescript
interface VideoModelConfig {
  aspect_ratio: '16:9' | '9:16';
  duration: '5' | '10' | '15' | '25';
  quality: 'standard' | 'pro' | 'hd';
}
```

**3. Provider-Specific Config (API Layer):**
- Transformed by each provider's `transformConfig()` method
- Format varies by API (form-data, JSON, query params)

**Sources:** [types.ts:9-13](), [types.ts:451-456](), [services/videoProviders/types.ts:12-17]()

### Model Selection

Models are dynamically loaded from backend configuration:

```typescript
// Get default model for user preference
const model = getUserDefaultModel('video');  // 'luma' | 'veo' | 'kling' | etc.

// Get Sora model name based on provider and quality
const soraModel = getSoraModelName('yunwu', true);  // 'veo3.1-fast' (HD)
const soraModel = getSoraModelName('sutu', false);  // 'sora-2' (Standard)
```

**Available Models (as of current implementation):**

| Platform | Model | Provider | Max Duration | Aspect Ratios |
|----------|-------|----------|--------------|---------------|
| Sora 2.0 | `sora-2` | Sutu (Standard) | 10-15s | 16:9, 9:16 |
| Sora 2.0 Pro | `sora-2-pro` | Sutu (Pro) | 15-25s | 16:9, 9:16 |
| Veo 3.1 | `veo3.1-fast` | Yunwu | Auto | 16:9, 9:16 |
| Kling AI | `kling-v1` | Kling | 10s | 16:9, 9:16 |
| Luma | `luma-ray-v2` | Luma | 5s | 16:9, 9:16 |

**Sources:** [services/modelConfig.ts](), [services/soraModelConfig.ts]()

### Storage Configuration

Video URLs are returned directly from providers and not stored in IndexedDB (unlike images). This avoids performance issues with large video files:

```typescript
// Video storage disabled (from types.ts comments)
// IndexedDB storage: DISABLED for Sora (large files cause lag)
// Videos use direct URLs from providers

// Local fallback (if OSS not configured)
const localUrl = await uploadToLocal(
  videoData,
  fileName,
  projectId,
  episodeId,
  'video'  // stored in server/uploads/{projectId}/{episodeId}/videos/
);
```

**Sources:** [types.ts:377](), [server/index.js:183-243]()

---

## Summary

The video generation system provides:

1. **Dual Workflow Support:** Sora Story Mode (multi-shot sequences) and Storyboard Video (single shots with fusion)
2. **Provider Abstraction:** 9+ providers (Sora, Kling, Luma, Veo, Runway) via unified interface
3. **5-Stage State Machine:** Idle → Selecting → Prompting → Generating → Completed
4. **Image Fusion:** Combine storyboard shots and character views into reference images
5. **Backend Proxy:** Secure API key management through Express server
6. **Polling System:** Long-running task support with progress callbacks
7. **Child Node Pattern:** Results displayed in separate nodes for multi-generation workflows

**Key Service Files:**
- [services/soraService.ts:1-274]() - Sora video generation orchestration
- [services/nodes/storyboardVideoGenerator.service.ts:1-470]() - Storyboard video node service
- [services/soraProviders/index.ts:1-64]() - Provider registry
- [components/StoryboardVideoNode.tsx:1-770]() - UI components
- [server/index.js:300-892]() - Backend proxy endpoints

---

# Page: Node Validation and Helpers

# Node Validation and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- COMMERCIALIZATION_ROADMAP.md
- components/Node.tsx
- components/SidebarDock.tsx
- package.json
- utils/nodeHelpers.test.ts
- utils/nodeHelpers.ts
- utils/nodeValidation.test.ts
- utils/nodeValidation.ts
- vitest.config.ts

</details>



This page documents the validation and layout helper systems that enforce workflow integrity and provide positioning utilities for the node-based canvas. The validation system prevents invalid node connections and ensures nodes have required inputs before execution, while the helper utilities handle node positioning, collision detection, and visual property assignment.

**Related pages**: For information about individual node types and their capabilities, see [Node Types Reference](#3). For the execution engine that uses these validation rules, see [Core Concepts](#2).

---

## Purpose and Scope

The node validation and helper systems serve two primary functions:

1. **Validation**: Enforcing structural constraints on the workflow graph through `NODE_DEPENDENCY_RULES`, connection validation, and circular dependency detection
2. **Layout Helpers**: Providing utilities for node positioning, collision detection, grid snapping, and visual property management

All validation logic is centralized in [utils/nodeValidation.ts]() while layout and visual helpers reside in [utils/nodeHelpers.ts](). These systems are consumed by [App.tsx]() during user interactions with the canvas.

---

## Node Dependency Rules System

The `NODE_DEPENDENCY_RULES` object defines a comprehensive rule set for all 18+ node types in the platform, specifying which connections are valid and what input requirements must be met.

### Rule Structure

```mermaid
graph TB
    subgraph "NODE_DEPENDENCY_RULES Record"
        NodeType["NodeType enum key"]
        Rules["Rule Definition Object"]
        
        NodeType --> Rules
        
        Rules --> AllowedInputs["allowedInputs: NodeType[]"]
        Rules --> AllowedOutputs["allowedOutputs: NodeType[]"]
        Rules --> MinInputs["minInputs: number"]
        Rules --> MaxInputs["maxInputs: number"]
        Rules --> Description["description: string"]
    end
    
    subgraph "Example: SCRIPT_PLANNER"
        SP_AI["allowedInputs: [PROMPT_INPUT, VIDEO_ANALYZER, DRAMA_REFINED]"]
        SP_AO["allowedOutputs: [SCRIPT_EPISODE, CHARACTER_NODE, STYLE_PRESET]"]
        SP_MIN["minInputs: 0"]
        SP_MAX["maxInputs: 3"]
        SP_DESC["description: '生成剧本大纲'"]
    end
```

Each node type has a rule definition object with five properties:

- `allowedInputs`: Array of node types that can connect **to** this node
- `allowedOutputs`: Array of node types this node can connect **to**
- `minInputs`: Minimum number of input connections required (0 means optional)
- `maxInputs`: Maximum input connections allowed (-1 means unlimited)
- `description`: Human-readable explanation of the rule

**Sources**: [utils/nodeValidation.ts:8-325]()

### Rule Categories by Node Type

The dependency rules enforce a hierarchical workflow structure. Here are the key patterns:

**Source Nodes** (no inputs required):
- `PROMPT_INPUT`: `minInputs: 0, maxInputs: 0` - workflow entry point
- `DRAMA_ANALYZER`: `minInputs: 0, maxInputs: 0` - standalone analysis node
- `STYLE_PRESET`: `minInputs: 0, maxInputs: 10` - optional style configuration

**Processing Nodes** (require specific inputs):
- `SCRIPT_EPISODE`: Must connect from `SCRIPT_PLANNER` only (`minInputs: 1, maxInputs: 1`)
- `STORYBOARD_SPLITTER`: Requires 1-5 `STORYBOARD_IMAGE` inputs
- `CHARACTER_NODE`: Requires script/prompt input, supports up to 10 for deduplication

**Terminal Nodes** (no outputs):
- `AUDIO_GENERATOR`: `allowedOutputs: []` - audio is final output
- `VIDEO_EDITOR`: `allowedOutputs: []` - final composition node

**Unlimited Input Nodes**:
- `VIDEO_EDITOR`: `maxInputs: -1` - accepts unlimited video sources for concatenation

**Sources**: [utils/nodeValidation.ts:16-325]()

### Validation Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant App as "App.tsx"
    participant Validation as "nodeValidation.ts"
    participant Rules as "NODE_DEPENDENCY_RULES"
    
    User->>App: "Drag connection from NodeA to NodeB"
    App->>Validation: "validateConnection(nodeA, nodeB, connections)"
    
    Validation->>Rules: "Get fromNode.type rules"
    Rules-->>Validation: "fromRules object"
    
    Validation->>Rules: "Get toNode.type rules"
    Rules-->>Validation: "toRules object"
    
    Validation->>Validation: "Check toNode.type in fromRules.allowedOutputs"
    Validation->>Validation: "Check fromNode.type in toRules.allowedInputs"
    Validation->>Validation: "Check input count vs toRules.maxInputs"
    Validation->>Validation: "Check duplicate connection"
    Validation->>Validation: "hasCircularDependency(fromId, toId, connections)"
    
    Validation-->>App: "ValidationResult {valid, error?}"
    
    alt valid === true
        App->>App: "Create connection"
        App->>User: "Show connected nodes"
    else valid === false
        App->>User: "Display error message"
    end
```

**Sources**: [utils/nodeValidation.ts:339-403](), [App.tsx:24]()

---

## Connection Validation

The `validateConnection` function performs five critical checks before allowing a connection between two nodes.

### Validation Checks

```typescript
// Function signature
function validateConnection(
  fromNode: AppNode,
  toNode: AppNode,
  existingConnections: Connection[]
): ValidationResult
```

**Check 1: Output Type Compatibility**
```typescript
if (!fromRules.allowedOutputs.includes(toNode.type)) {
  return { valid: false, error: `"${fromNode.title}" 不能连接到 "${toNode.title}"` };
}
```
Ensures the source node is allowed to output to the target node type.

**Check 2: Input Type Compatibility**
```typescript
if (!toRules.allowedInputs.includes(fromNode.type)) {
  return { valid: false, error: `"${toNode.title}" 不接受来自 "${fromNode.title}" 的输入` };
}
```
Ensures the target node accepts inputs from the source node type.

**Check 3: Maximum Input Limit**
```typescript
const currentInputs = existingConnections.filter(c => c.to === toNode.id);
if (toRules.maxInputs >= 0 && currentInputs.length >= toRules.maxInputs) {
  return { valid: false, error: `"${toNode.title}" 最多只能接收 ${toRules.maxInputs} 个输入` };
}
```
Prevents exceeding the maximum allowed inputs (unless `maxInputs === -1` for unlimited).

**Check 4: Duplicate Connection**
```typescript
const duplicateConnection = existingConnections.find(
  c => c.from === fromNode.id && c.to === toNode.id
);
if (duplicateConnection) {
  return { valid: false, error: '该连接已存在' };
}
```
Prevents creating the same connection twice.

**Check 5: Circular Dependency**
```typescript
if (hasCircularDependency(fromNode.id, toNode.id, existingConnections)) {
  return { valid: false, error: '不能创建循环依赖' };
}
```
Prevents cycles in the workflow graph using DFS (see [Circular Dependency Detection](#circular-dependency-detection)).

**Check 6: Self-Connection**
```typescript
if (fromNode.id === toNode.id) {
  return { valid: false, error: '节点不能连接到自己' };
}
```

**Sources**: [utils/nodeValidation.ts:339-403]()

### Usage in App Component

The validation is invoked when users attempt to create connections via drag-and-drop:

```mermaid
graph LR
    MouseUp["handleGlobalMouseUp event"] --> CheckConnection["Check if connectionStart exists"]
    CheckConnection --> FindTarget["Find target node under cursor"]
    FindTarget --> Validate["validateConnection(fromNode, toNode, connections)"]
    
    Validate --> ValidResult{"valid?"}
    ValidResult -->|true| CreateConn["Add connection to state"]
    ValidResult -->|false| ShowError["Display error toast"]
    
    CreateConn --> UpdateInputs["Update toNode.inputs array"]
    UpdateInputs --> SaveHistory["saveHistory()"]
```

**Sources**: [App.tsx:24](), App.tsx (handleGlobalMouseUp handler)

---

## Execution Validation

The `canExecuteNode` function validates whether a node has sufficient inputs and configuration to execute successfully.

### Execution Validation Logic

```mermaid
graph TB
    Start["canExecuteNode(node, connections)"] --> GetRules["Get NODE_DEPENDENCY_RULES[node.type]"]
    GetRules --> CountInputs["Count connections where c.to === node.id"]
    
    CountInputs --> CheckMin{"inputCount < rules.minInputs?"}
    CheckMin -->|true| ErrorMin["Return error: '至少需要 N 个输入'"]
    CheckMin -->|false| NodeSpecific["Node-specific validation switch"]
    
    NodeSpecific --> IMAGE_GEN{"node.type === IMAGE_GENERATOR?"}
    IMAGE_GEN -->|true| CheckPrompt1{"!node.data.prompt && inputCount === 0?"}
    CheckPrompt1 -->|true| ErrorPrompt1["Return error: '请输入提示词或连接节点'"]
    CheckPrompt1 -->|false| Success
    
    IMAGE_GEN -->|false| SCRIPT_PLANNER{"node.type === SCRIPT_PLANNER?"}
    SCRIPT_PLANNER -->|true| CheckTheme{"!node.data.scriptTheme?"}
    CheckTheme -->|true| ErrorTheme["Return error: '请配置剧本主题'"]
    CheckTheme -->|false| Success
    
    SCRIPT_PLANNER -->|false| CHARACTER{"node.type === CHARACTER_NODE?"}
    CHARACTER -->|true| CheckCharInput{"inputCount === 0?"}
    CheckCharInput -->|true| ErrorCharInput["Return error: '请连接剧本节点'"]
    CheckCharInput -->|false| Success
    
    CHARACTER -->|false| Success["Return {valid: true}"]
```

### Node-Specific Validation Rules

The function implements custom validation for different node types:

| Node Type | Validation Logic | Error Message |
|-----------|-----------------|---------------|
| `IMAGE_GENERATOR` | Requires `prompt` OR input connection | "请输入提示词或连接一个文本输入节点" |
| `VIDEO_GENERATOR` | Requires `prompt` OR input connection | "请输入提示词或连接一个输入节点" |
| `AUDIO_GENERATOR` | Requires `prompt` OR input connection | "请输入提示词或连接一个文本输入节点" |
| `SCRIPT_PLANNER` | Requires `scriptTheme` in data | "请配置剧本主题" |
| `SCRIPT_EPISODE` | Requires `selectedChapter` in data | "请选择要拆分的章节" |
| `STORYBOARD_GENERATOR` | Requires at least 1 input | "请连接一个剧本节点" |
| `STORYBOARD_IMAGE` | Requires input OR prompt | "请输入分镜描述或连接剧本节点" |
| `STORYBOARD_SPLITTER` | Requires at least 1 input | "请连接至少一个分镜图设计节点" |
| `SORA_VIDEO_GENERATOR` | Requires at least 1 input | "请连接至少一个分镜图拆解节点" |
| `CHARACTER_NODE` | Requires at least 1 input | "请连接一个剧本节点" |
| `VIDEO_ANALYZER` | Requires at least 1 input | "请连接一个视频生成节点" |
| `IMAGE_EDITOR` | Requires input AND prompt | "请连接图像节点" / "请输入编辑指令" |

**Sources**: [utils/nodeValidation.ts:448-583]()

---

## Circular Dependency Detection

The system uses Depth-First Search (DFS) to detect cycles in the workflow graph, preventing infinite loops during execution.

### DFS Algorithm Implementation

```mermaid
graph TB
    subgraph "hasCircularDependency Function"
        Start["hasCircularDependency(fromId, toId, connections)"] --> InitSets["Initialize visited & recursionStack Sets"]
        InitSets --> DFS["Start DFS from toId"]
        
        DFS --> CheckFrom{"currentId === fromId?"}
        CheckFrom -->|true| ReturnTrue["Return true (cycle found)"]
        CheckFrom -->|false| CheckVisited{"visited.has(currentId)?"}
        
        CheckVisited -->|true| ReturnFalse["Return false"]
        CheckVisited -->|false| MarkVisited["visited.add(currentId)<br/>recursionStack.add(currentId)"]
        
        MarkVisited --> FindOutgoing["Find connections where c.from === currentId"]
        FindOutgoing --> LoopConnections["For each outgoing connection"]
        
        LoopConnections --> RecursiveDFS["dfs(conn.to)"]
        RecursiveDFS --> FoundCycle{"Cycle found?"}
        FoundCycle -->|true| ReturnTrue
        FoundCycle -->|false| NextConnection["Next connection"]
        
        NextConnection --> RemoveFromStack["recursionStack.delete(currentId)"]
        RemoveFromStack --> ReturnFalse
    end
```

### Algorithm Explanation

The DFS algorithm maintains two sets:

1. **`visited`**: Tracks all nodes explored to avoid redundant checks
2. **`recursionStack`**: Tracks nodes in the current DFS path to detect back edges

**Key Logic** ([utils/nodeValidation.ts:408-443]()):

```typescript
function dfs(currentId: string): boolean {
  // If we've reached the starting node, cycle detected
  if (currentId === fromId) {
    return true;
  }
  
  // Skip already-visited nodes
  if (visited.has(currentId)) {
    return false;
  }
  
  visited.add(currentId);
  recursionStack.add(currentId);
  
  // Explore all outgoing connections
  const outgoingConnections = connections.filter(c => c.from === currentId);
  for (const conn of outgoingConnections) {
    if (dfs(conn.to)) {
      return true; // Cycle found in deeper path
    }
  }
  
  recursionStack.delete(currentId);
  return false;
}

return dfs(toId);
```

### Example Cycle Detection

```mermaid
graph LR
    A["Node A<br/>(SCRIPT_PLANNER)"] --> B["Node B<br/>(SCRIPT_EPISODE)"]
    B --> C["Node C<br/>(STORYBOARD_IMAGE)"]
    
    C -.->|"Attempted connection<br/>(would create cycle)"| A
    
    style C fill:#ff6b6b
```

When attempting to connect C → A:
1. DFS starts from A (the target)
2. Explores A → B → C
3. C would connect back to A (fromId)
4. Returns `true` (cycle detected)
5. Connection is rejected

**Sources**: [utils/nodeValidation.ts:408-443]()

---

## Node Layout Helpers

The layout helper utilities in [utils/nodeHelpers.ts]() provide positioning, collision detection, and alignment functions for the canvas.

### Node Bounds Calculation

```mermaid
graph LR
    Node["AppNode object"] --> GetBounds["getNodeBounds(node)"]
    
    GetBounds --> Width["width = node.width || 420"]
    GetBounds --> Height["height = getApproxNodeHeight(node)"]
    
    Width --> BoundsObj["Return bounds object"]
    Height --> BoundsObj
    
    BoundsObj --> X["x: node.x"]
    BoundsObj --> Y["y: node.y"]
    BoundsObj --> W["width"]
    BoundsObj --> H["height"]
    BoundsObj --> Right["right: node.x + width"]
    BoundsObj --> Bottom["bottom: node.y + height"]
```

The `getNodeBounds` function calculates the bounding box for a node, accounting for variable heights based on node type and content:

**Implementation** ([utils/nodeHelpers.ts:199-211]()):
```typescript
export function getNodeBounds(node: AppNode) {
  const width = node.width || 420;
  const height = getApproxNodeHeight(node);

  return {
    x: node.x,
    y: node.y,
    width,
    height,
    right: node.x + width,
    bottom: node.y + height
  };
}
```

**Sources**: [utils/nodeHelpers.ts:199-211]()

### Height Calculation Logic

The `getApproxNodeHeight` function returns node height based on type-specific rules:

| Node Type | Height Logic |
|-----------|-------------|
| `STORYBOARD_GENERATOR` | 500px fixed |
| `STORYBOARD_IMAGE` | 600px fixed |
| `CHARACTER_NODE` | 600px fixed |
| `DRAMA_ANALYZER` | 600px fixed |
| `SORA_VIDEO_GENERATOR` | 700px fixed |
| `SORA_VIDEO_CHILD` | 500px fixed |
| `SCRIPT_PLANNER` (with outline) | 500px fixed |
| `AUDIO_GENERATOR` | 200px fixed |
| Video/Image nodes | Calculated from `aspectRatio` (e.g., "16:9" → 420 × 9/16 = 236px) |
| Other nodes | 360px default |

**Sources**: [utils/nodeHelpers.ts:166-194]()

### Collision Detection

```mermaid
graph TB
    Start["nodesOverlap(node1, node2, padding)"] --> GetBounds1["bounds1 = getNodeBounds(node1)"]
    GetBounds1 --> GetBounds2["bounds2 = getNodeBounds(node2)"]
    
    GetBounds2 --> Check1{"bounds1.right + padding < bounds2.x?"}
    Check1 -->|true| NoOverlap["Return false (separated horizontally)"]
    Check1 -->|false| Check2{"bounds1.x - padding > bounds2.right?"}
    
    Check2 -->|true| NoOverlap
    Check2 -->|false| Check3{"bounds1.bottom + padding < bounds2.y?"}
    
    Check3 -->|true| NoOverlap
    Check3 -->|false| Check4{"bounds1.y - padding > bounds2.bottom?"}
    
    Check4 -->|true| NoOverlap
    Check4 -->|false| Overlap["Return true (nodes overlap)"]
```

The function uses axis-aligned bounding box (AABB) collision detection with optional padding ([utils/nodeHelpers.ts:216-226]()):

```typescript
export function nodesOverlap(node1: AppNode, node2: AppNode, padding = 0): boolean {
  const bounds1 = getNodeBounds(node1);
  const bounds2 = getNodeBounds(node2);

  return !(
    bounds1.right + padding < bounds2.x ||
    bounds1.x - padding > bounds2.right ||
    bounds1.bottom + padding < bounds2.y ||
    bounds1.y - padding > bounds2.bottom
  );
}
```

**Sources**: [utils/nodeHelpers.ts:216-226]()

### Free Position Finding

The `findNearestFreePosition` function uses spiral search to find non-overlapping placement for new nodes:

```mermaid
graph TB
    Start["findNearestFreePosition(x, y, existingNodes)"] --> CheckInitial{"Initial position overlaps?"}
    CheckInitial -->|false| ReturnInitial["Return {x, y}"]
    CheckInitial -->|true| SpiralSearch["Start spiral search"]
    
    SpiralSearch --> SetRadius["radius = 50px"]
    SpiralSearch --> SetAngle["angle = 0"]
    
    SetAngle --> CalcPos["testX = x + cos(angle) × radius<br/>testY = y + sin(angle) × radius"]
    CalcPos --> CheckOverlap{"Any overlap with testPos?"}
    
    CheckOverlap -->|false| ReturnTest["Return {testX, testY}"]
    CheckOverlap -->|true| IncrAngle["angle += π/6 (30°)"]
    
    IncrAngle --> CheckFullCircle{"angle >= 2π?"}
    CheckFullCircle -->|true| IncrRadius["radius += 50<br/>angle = 0"]
    CheckFullCircle -->|false| CalcPos
    
    IncrRadius --> CheckMaxRadius{"radius < 1000?"}
    CheckMaxRadius -->|true| CalcPos
    CheckMaxRadius -->|false| Fallback["Return {x + 50, y + 50}"]
```

**Algorithm** ([utils/nodeHelpers.ts:231-286]()):
- Starts at target position
- Spirals outward in 30° increments
- Each full circle expands radius by 50px
- Terminates at 1000px radius with fallback offset

**Sources**: [utils/nodeHelpers.ts:231-286]()

---

## Grid and Magnetic Snapping

### Grid Snapping

```typescript
export function snapToGrid(value: number, gridSize = 16): number {
  return Math.round(value / gridSize) * gridSize;
}
```

Snaps a coordinate to the nearest grid point. Used during node dragging when grid mode is enabled. Default grid size is 16px.

**Sources**: [utils/nodeHelpers.ts:291-293]()

### Magnetic Snapping

```typescript
export function magneticSnap(
  value: number,
  targets: number[],
  threshold = 8
): number {
  for (const target of targets) {
    if (Math.abs(value - target) < threshold) {
      return target;
    }
  }
  return value;
}
```

Snaps a coordinate to nearby alignment targets (e.g., other node edges). The function:
1. Iterates through target alignment values
2. Returns first target within `threshold` pixels
3. Returns original value if no targets are close enough

**Usage in App.tsx** (node dragging):
```typescript
// Collect snap targets from other nodes
const myL = proposedX;
const myR = proposedX + nodeWidth;
const myT = proposedY;
const myB = proposedY + nodeHeight;

// Check against other nodes
nodesRef.current.forEach(other => {
  if (other.id === draggingNodeId) return;
  const otherBounds = getNodeBounds(other);
  
  // Snap left edge to other edges
  if (!snappedX) {
    if (Math.abs(myL - otherBounds.x) < SNAP) {
      proposedX = otherBounds.x;
      snappedX = true;
    }
  }
  // ... similar for right, top, bottom edges
});
```

**Sources**: [utils/nodeHelpers.ts:298-309](), App.tsx (handleGlobalMouseMove implementation)

---

## Visual Property Helpers

### Node Naming

The `getNodeNameCN` function maps `NodeType` enum values to localized Chinese names:

```typescript
export function getNodeNameCN(type: NodeType): string {
  switch (type) {
    case NodeType.PROMPT_INPUT: return '创意描述';
    case NodeType.SCRIPT_PLANNER: return '剧本大纲';
    case NodeType.CHARACTER_NODE: return '角色设计';
    case NodeType.SORA_VIDEO_GENERATOR: return 'Sora 2 视频';
    // ... 18+ cases
    default: return type;
  }
}
```

Used throughout the UI for node titles, tooltips, and error messages.

**Sources**: [utils/nodeHelpers.ts:28-52]()

### Node Color Assignment

```typescript
export function getNodeColor(type: NodeType): string {
  const colors: Record<NodeType, string> = {
    [NodeType.PROMPT_INPUT]: '#6366f1',      // Indigo
    [NodeType.IMAGE_GENERATOR]: '#10b981',   // Green
    [NodeType.VIDEO_GENERATOR]: '#8b5cf6',   // Purple
    [NodeType.SCRIPT_PLANNER]: '#3b82f6',    // Blue
    [NodeType.CHARACTER_NODE]: '#f97316',    // Orange
    // ... complete mapping
  };
  return colors[type] || '#6366f1';
}
```

Returns hex color codes for node type differentiation. Used for connection lines, node borders, and status indicators.

**Sources**: [utils/nodeHelpers.ts:136-161]()

### Node Icon Assignment

```typescript
export function getNodeIcon(type: NodeType) {
  const icons: Record<NodeType, any> = {
    [NodeType.PROMPT_INPUT]: Type,           // lucide-react icon
    [NodeType.SCRIPT_PLANNER]: ScrollText,
    [NodeType.CHARACTER_NODE]: User,
    [NodeType.SORA_VIDEO_GENERATOR]: Wand2,
    // ... complete mapping
  };
  return icons[type] || Type;
}
```

Maps node types to Lucide React icon components for visual identification in the sidebar and node headers.

**Sources**: [utils/nodeHelpers.ts:107-131]()

---

## Integration with Test Suite

The validation and helper systems are covered by comprehensive unit tests:

### Validation Tests

Test file: [utils/nodeValidation.test.ts]()

**Test Coverage**:
- `validateConnection`: Valid connections, invalid type pairs, self-loops, duplicates, max inputs, circular dependencies
- `canExecuteNode`: Input requirements, prompt validation, node-specific rules
- `canConnectNodeTypes`: Type pair compatibility
- `getAllowedOutputTypes`, `getAllowedInputTypes`: Rule introspection
- `NODE_DEPENDENCY_RULES`: Completeness for all node types

**Example test case** ([utils/nodeValidation.test.ts:32-37]()):
```typescript
it('allows valid connection (PROMPT_INPUT → IMAGE_GENERATOR)', () => {
  const from = makeNode({ id: 'a', type: NodeType.PROMPT_INPUT, title: 'Prompt' });
  const to = makeNode({ id: 'b', type: NodeType.IMAGE_GENERATOR, title: 'Image' });
  const result = validateConnection(from, to, []);
  expect(result.valid).toBe(true);
});
```

### Helper Tests

Test file: [utils/nodeHelpers.test.ts]()

**Test Coverage**:
- `getNodeNameCN`: Chinese name mapping
- `getNodeColor`: Color assignment
- `getApproxNodeHeight`: Type-specific height calculation
- `getNodeBounds`: Bounds calculation with default width
- `nodesOverlap`: Collision detection with padding
- `findNearestFreePosition`: Spiral search algorithm
- `snapToGrid`: Grid alignment
- `magneticSnap`: Magnetic alignment with threshold

**Example test case** ([utils/nodeHelpers.test.ts:102-107]()):
```typescript
it('detects overlapping nodes', () => {
  const node1 = makeNode({ x: 0, y: 0, width: 420, height: 360 });
  const node2 = makeNode({ id: 'test-2', x: 200, y: 200, width: 420, height: 360 });
  expect(nodesOverlap(node1, node2)).toBe(true);
});
```

**Sources**: [utils/nodeValidation.test.ts:1-222](), [utils/nodeHelpers.test.ts:1-169](), [vitest.config.ts:10-14]()

---

## Summary

The validation and helper systems provide the foundational infrastructure for workflow integrity and canvas layout:

| System | Key Components | Purpose |
|--------|---------------|---------|
| **Validation** | `NODE_DEPENDENCY_RULES`, `validateConnection`, `canExecuteNode`, `hasCircularDependency` | Enforce structural constraints, prevent invalid workflows |
| **Layout Helpers** | `getNodeBounds`, `nodesOverlap`, `findNearestFreePosition`, `snapToGrid`, `magneticSnap` | Position management, collision detection, alignment |
| **Visual Helpers** | `getNodeNameCN`, `getNodeColor`, `getNodeIcon`, `getApproxNodeHeight` | Visual property assignment, consistent UI |

These systems are consumed by [App.tsx]() during all user interactions with the node canvas, ensuring workflow validity and smooth positioning behavior.

**Sources**: [utils/nodeValidation.ts:1-637](), [utils/nodeHelpers.ts:1-310](), [App.tsx:24-30]()

---

# Page: AI Service Integration

# AI Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/index.js
- server/model-config.json
- server/public/index.html
- services/geminiService.ts
- services/soraProviders/sutuProvider.ts
- services/soraProviders/yunwuProvider.ts
- services/soraService.ts

</details>



This page documents the AI service integration architecture of the AIYOU platform. It covers how the system integrates with multiple external AI providers (Gemini, Sora, Kling, Luma, Veo, etc.) through a unified provider abstraction layer and backend proxy server.

For detailed information about specific node action handlers that use these services, see [Node Types Reference](#3). For UI components that display service responses, see [User Interface Components](#5).

## Architecture Overview

The AI service integration follows a three-tier architecture: a **service layer** in the frontend that provides high-level APIs, a **provider abstraction layer** that implements provider-specific logic, and a **backend proxy server** that handles API key management and request forwarding.

```mermaid
graph TB
    subgraph "Frontend Service Layer"
        GeminiService["geminiService.ts<br/>Text/Image Generation"]
        SoraService["soraService.ts<br/>Video Task Management"]
        VideoGenService["videoGenerationService.ts<br/>Multi-provider Orchestration"]
        CharacterHandler["characterActionHandler.ts<br/>Character Generation Pipeline"]
    end
    
    subgraph "Provider Abstraction Layer"
        LLMProviderManager["llmProviderManager<br/>services/llmProviders/index.ts"]
        GeminiProvider["GeminiProvider<br/>services/llmProviders/gemini.ts"]
        YunwuLLMProvider["YunwuProvider<br/>services/llmProviders/yunwu.ts"]
        
        SoraProviderRegistry["getProvider()<br/>services/soraProviders/index.ts"]
        YunwuProvider["YunwuProvider<br/>services/soraProviders/yunwuProvider.ts"]
        SutuProvider["SutuProvider<br/>services/soraProviders/sutuProvider.ts"]
        DayuapiProvider["DayuapiProvider<br/>services/soraProviders/dayuapiProvider.ts"]
    end
    
    subgraph "Backend Proxy Server"
        ProxyServer["Express Server<br/>server/index.js:3001"]
        YunwuProxy["/api/yunwu/create<br/>/api/yunwu/query"]
        SutuProxy["/api/sutu/create<br/>/api/sutu/query"]
        DayuapiProxy["/api/dayuapi/create<br/>/api/dayuapi/query"]
        OSSProxy["/api/upload-oss"]
    end
    
    subgraph "External APIs"
        GeminiAPI["Google Gemini API<br/>generativelanguage.googleapis.com"]
        YunwuAPI["Yunwu API<br/>yunwu.ai/v1/*"]
        SutuAPI["Sutu API<br/>api.wuyinkeji.com/*"]
        DayuapiAPI["Dayuapi API<br/>api.dyuapi.com/v1/*"]
        TencentCOS["Tencent COS<br/>cos.ap-*.myqcloud.com"]
    end
    
    GeminiService --> LLMProviderManager
    LLMProviderManager --> GeminiProvider
    LLMProviderManager --> YunwuLLMProvider
    
    SoraService --> SoraProviderRegistry
    SoraProviderRegistry --> YunwuProvider
    SoraProviderRegistry --> SutuProvider
    SoraProviderRegistry --> DayuapiProvider
    
    CharacterHandler --> GeminiService
    VideoGenService --> SoraService
    
    GeminiProvider -->|Direct API Call| GeminiAPI
    YunwuLLMProvider --> YunwuProxy
    YunwuProvider --> YunwuProxy
    SutuProvider --> SutuProxy
    DayuapiProvider --> DayuapiProxy
    
    YunwuProxy --> YunwuAPI
    SutuProxy --> SutuAPI
    DayuapiProxy --> DayuapiAPI
    OSSProxy --> TencentCOS
    
    ProxyServer --> YunwuProxy
    ProxyServer --> SutuProxy
    ProxyServer --> DayuapiProxy
    ProxyServer --> OSSProxy
```

**Sources:** [services/geminiService.ts:1-1185](), [services/soraService.ts:1-315](), [server/index.js:1-1481](), [services/soraProviders/yunwuProvider.ts:1-246](), [services/soraProviders/sutuProvider.ts:1-255]()

## Provider Pattern

The platform uses the **Provider Pattern** to abstract differences between AI service providers. Each provider implements a common interface, allowing the system to switch between providers without modifying calling code.

### LLM Provider Interface

The LLM provider system manages text and image generation across multiple backends (Gemini, Yunwu, custom endpoints).

```mermaid
graph LR
    subgraph "Provider Manager"
        LLMManager["llmProviderManager<br/>getCurrentProvider()<br/>getCurrentProviderType()<br/>generateImages()"]
    end
    
    subgraph "Provider Implementations"
        GeminiProv["GeminiProvider<br/>getName(): 'Gemini API'<br/>getClient(): GoogleGenAI<br/>generateContent()<br/>generateImages()"]
        YunwuProv["YunwuProvider<br/>getName(): 'Yunwu API'<br/>getClient(): OpenAI-compatible<br/>generateContent()<br/>generateImages()"]
        CustomProv["CustomProvider<br/>getName(): 'Custom API'<br/>getClient(): OpenAI-compatible<br/>generateContent()<br/>generateImages()"]
    end
    
    subgraph "Configuration"
        LocalStorage["localStorage<br/>LLM_API_PROVIDER<br/>GEMINI_API_KEY<br/>YUNWU_API_KEY<br/>CUSTOM_API_*"]
    end
    
    LLMManager --> GeminiProv
    LLMManager --> YunwuProv
    LLMManager --> CustomProv
    
    GeminiProv -.reads.-> LocalStorage
    YunwuProv -.reads.-> LocalStorage
    CustomProv -.reads.-> LocalStorage
```

The `llmProviderManager` provides a unified interface that delegates to the currently selected provider:

| Method | Purpose | Returns |
|--------|---------|---------|
| `getCurrentProvider()` | Get active provider instance | `LLMProvider` |
| `getCurrentProviderType()` | Get provider type identifier | `'gemini' \| 'yunwu' \| 'custom'` |
| `generateContent(params)` | Generate text using current provider | `Promise<GenerateContentResponse>` |
| `generateImages(prompt, model, inputs, options)` | Generate images using current provider | `Promise<string[]>` |

**Sources:** [services/geminiService.ts:27-30](), [services/geminiService.ts:33-42]()

### Sora Provider Interface

The Sora provider system abstracts video generation APIs from multiple vendors (Sutu, Yunwu, Dayuapi, Kie, Yijiapi).

```mermaid
classDiagram
    class SoraProvider {
        <<interface>>
        +name: string
        +displayName: string
        +transformConfig(userConfig) ProviderSpecificConfig
        +submitTask(params, apiKey, context) Promise~SoraSubmitResult~
        +checkStatus(taskId, apiKey, onProgress, context) Promise~SoraVideoResult~
    }
    
    class YunwuProvider {
        +name: "yunwu"
        +displayName: "云雾 API"
        +transformConfig(userConfig)
        +submitTask(params, apiKey, context)
        +checkStatus(taskId, apiKey, onProgress, context)
    }
    
    class SutuProvider {
        +name: "sutu"
        +displayName: "速创 API"
        +transformConfig(userConfig)
        +submitTask(params, apiKey, context)
        +checkStatus(taskId, apiKey, onProgress, context)
    }
    
    class DayuapiProvider {
        +name: "dayuapi"
        +displayName: "大洋芋 API"
        +transformConfig(userConfig)
        +submitTask(params, apiKey, context)
        +checkStatus(taskId, apiKey, onProgress, context)
    }
    
    class SoraSubmitResult {
        +id: string
        +status: string
        +progress: number
        +createdAt: number
    }
    
    class SoraVideoResult {
        +taskId: string
        +status: "queued"|"processing"|"completed"|"error"
        +progress: number
        +videoUrl?: string
        +quality: string
        +isCompliant: boolean
        +violationReason?: string
    }
    
    SoraProvider <|.. YunwuProvider
    SoraProvider <|.. SutuProvider
    SoraProvider <|.. DayuapiProvider
    
    YunwuProvider ..> SoraSubmitResult
    YunwuProvider ..> SoraVideoResult
    SutuProvider ..> SoraSubmitResult
    SutuProvider ..> SoraVideoResult
```

Each provider implements three core methods:

1. **`transformConfig(userConfig)`** - Converts standard `Sora2UserConfig` to provider-specific parameters
2. **`submitTask(params, apiKey, context)`** - Submits video generation task, returns task ID
3. **`checkStatus(taskId, apiKey, onProgress, context)`** - Polls task status, returns result when complete

**Sources:** [services/soraProviders/yunwuProvider.ts:19-245](), [services/soraProviders/sutuProvider.ts:22-254]()

## Service Layer Components

### Gemini Service

The `geminiService.ts` provides high-level APIs for text and image generation, script planning, character profiling, and storyboard generation.

**Key Functions:**

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `generateImageFromText()` | Generate images from text prompts | `prompt, model, inputImages[], options` | `Promise<string[]>` (base64 images) |
| `generateVideo()` | Generate video using Veo model | `prompt, model, options, inputImage, videoInput` | `Promise<{uri, isFallbackImage, videoMetadata}>` |
| `generateScriptPlanner()` | Generate drama script outline | `userPrompt, visualStyle, constraints` | `Promise<string>` (Markdown) |
| `generateScriptEpisodes()` | Generate episode scripts | `plannerText, selectedChapter, constraints` | `Promise<Episode[]>` |
| `generateCharacterProfile()` | Generate detailed character profile | `characterName, scriptContext, visualStyle` | `Promise<CharacterProfile>` |
| `generateDetailedStoryboard()` | Generate shot-by-shot storyboard | `episodeContent, constraints, visualStyle` | `Promise<StoryboardShot[]>` |
| `extractCharactersFromText()` | Extract character names from script | `scriptText` | `Promise<string[]>` |

**Provider Requirement Checks:**

Some advanced features require the official Gemini provider. The service checks this using `requireGeminiProvider()`:

```typescript
// services/geminiService.ts:33-42
const requireGeminiProvider = (featureName: string): void => {
  const currentProvider = llmProviderManager.getCurrentProviderType();
  if (currentProvider !== 'gemini') {
    throw new Error(
        `"${featureName}" 功能需要使用 Gemini 官方 API。\n\n` +
        `当前提供商：${llmProviderManager.getCurrentProvider().getName()}\n\n` +
        `请切换到 Gemini API (Google Official) 以使用此功能。`
    );
  }
};
```

Features requiring Gemini:
- Video generation (`generateVideo`)
- Video analysis (`analyzeVideo`)
- Image editing (`editImageWithText`)

**Sources:** [services/geminiService.ts:929-1130](), [services/geminiService.ts:33-42]()

### Sora Service

The `soraService.ts` manages the complete lifecycle of Sora video generation tasks: submission, polling, and completion.

**Core Workflow:**

```mermaid
sequenceDiagram
    participant Node as "Node Action Handler"
    participant SoraService as "soraService.ts"
    participant Provider as "SoraProvider (Yunwu/Sutu)"
    participant ProxyServer as "Express Server :3002"
    participant ExternalAPI as "External API"
    
    Note over Node,ExternalAPI: 1. Task Submission Phase
    Node->>SoraService: submitSoraTask(prompt, imageUrl, config)
    SoraService->>SoraService: getSoraProvider() → "yunwu"
    SoraService->>SoraService: getProviderApiKey()
    SoraService->>Provider: provider.submitTask(params, apiKey)
    Provider->>ProxyServer: POST /api/yunwu/create
    ProxyServer->>ExternalAPI: POST yunwu.ai/v1/video/create
    ExternalAPI-->>ProxyServer: {id, status: "pending"}
    ProxyServer-->>Provider: {id, status}
    Provider-->>SoraService: SoraSubmitResult {id, status, progress: 0}
    SoraService-->>Node: taskId
    
    Note over Node,ExternalAPI: 2. Polling Phase (every 10s)
    loop Poll until complete
        Node->>SoraService: checkSoraTaskStatus(taskId, onProgress)
        SoraService->>Provider: provider.checkStatus(taskId, apiKey, onProgress)
        Provider->>ProxyServer: GET /api/yunwu/query?id=taskId
        ProxyServer->>ExternalAPI: GET yunwu.ai/v1/video/query?id=taskId
        ExternalAPI-->>ProxyServer: {status: "processing", progress: 45}
        ProxyServer-->>Provider: {status, progress}
        Provider->>Provider: Map status: "processing" → "processing"
        Provider-->>SoraService: SoraVideoResult {status, progress}
        SoraService->>Node: onProgress(45)
        Note over Node: Wait 10 seconds
    end
    
    Note over Node,ExternalAPI: 3. Completion Phase
    Provider->>ProxyServer: GET /api/yunwu/query?id=taskId
    ProxyServer->>ExternalAPI: GET yunwu.ai/v1/video/query?id=taskId
    ExternalAPI-->>ProxyServer: {status: "completed", videoUrl: "https://..."}
    ProxyServer-->>Provider: {status: "completed", videoUrl}
    Provider-->>SoraService: SoraVideoResult {status: "completed", videoUrl}
    SoraService-->>Node: videoUrl
```

**Key Functions:**

| Function | Purpose | Details |
|----------|---------|---------|
| `submitSoraTask()` | Submit video generation task | Gets current provider, submits via `provider.submitTask()`, returns task ID |
| `checkSoraTaskStatus()` | Query task progress | Calls `provider.checkStatus()`, invokes `onProgress` callback |
| `pollSoraTaskUntilComplete()` | Poll until completion | Loops every 10s, max 240 attempts (40 minutes), handles multiple status formats |
| `generateSoraVideo()` | Complete generation flow | Handles image upload to OSS, task submission, polling with progress updates |
| `generateMultipleSoraVideos()` | Batch generation | Processes multiple task groups sequentially, collects results in Map |

**Status Handling:**

The service normalizes various status strings from different providers:

```typescript
// services/soraService.ts:143-158
const isCompleted = result.status === 'completed' ||
                   result.status === 'succeeded' ||
                   result.status === 'success' ||
                   result.status === 'SUCCESS' ||
                   result.status === 'done' ||
                   result.status === 'finished';

const isError = result.status === 'error' ||
                result.status === 'failed' ||
                result.status === 'failure' ||
                result.status === 'FAILED';
```

**Sources:** [services/soraService.ts:39-85](), [services/soraService.ts:91-111](), [services/soraService.ts:116-192]()

## Backend Proxy Architecture

The Node.js Express server running on port 3002 acts as a proxy for all third-party API calls, providing API key management, request logging, and CORS handling.

**Proxy Endpoints:**

| Route | Method | Purpose | Target API |
|-------|--------|---------|------------|
| `/api/yunwu/create` | POST | Submit Yunwu video task | `https://yunwu.ai/v1/video/create` |
| `/api/yunwu/query` | GET | Query Yunwu task status | `https://yunwu.ai/v1/video/query?id={taskId}` |
| `/api/sutu/create` | POST | Submit Sutu video task | `https://api.wuyinkeji.com/sora2/generations` |
| `/api/sutu/query` | GET | Query Sutu task status | `https://api.wuyinkeji.com/sora2/query?id={taskId}` |
| `/api/dayuapi/create` | POST | Submit Dayuapi video task | `https://api.dyuapi.com/v1/videos` |
| `/api/dayuapi/query` | GET | Query Dayuapi task status | `https://api.dyuapi.com/v1/videos/{taskId}` |
| `/api/upload-oss` | POST | Upload file to Tencent COS | Tencent Cloud Object Storage |

### Yunwu Proxy Implementation

**Submission Endpoint:**

```mermaid
graph LR
    Frontend["Provider.submitTask()"] -->|"POST /api/yunwu/create<br/>X-API-Key: ***<br/>{prompt, images, model}"| Server["server/index.js:493-625"]
    Server -->|"POST https://yunwu.ai/v1/video/create<br/>Authorization: Bearer ***<br/>{prompt, images, model, aspect_ratio}"| YunwuAPI["Yunwu API"]
    YunwuAPI -->|"{id, status: 'pending'}"| Server
    Server -->|"{id, status}"| Frontend
    Server -.logs.-> Logger["writeLog()<br/>server/logger.js"]
```

The submission endpoint:
1. Extracts API key from `X-API-Key` header
2. Validates required fields (`prompt`)
3. Constructs Yunwu-specific request body with Veo parameters
4. Forwards to `https://yunwu.ai/v1/video/create` with Bearer token
5. Logs request/response for debugging
6. Returns task ID to frontend

**Query Endpoint:**

```mermaid
graph LR
    Frontend["Provider.checkStatus()"] -->|"GET /api/yunwu/query?id=xxx<br/>X-API-Key: ***"| Server["server/index.js:631-719"]
    Server -->|"GET https://yunwu.ai/v1/video/query?id=xxx<br/>Authorization: Bearer ***"| YunwuAPI["Yunwu API"]
    YunwuAPI -->|"{status, progress, detail: {generations: [{url}]}}"| Server
    Server -->|Parse nested structure| Server
    Server -->|"{status, progress, videoUrl}"| Frontend
```

The query endpoint handles complex response parsing:

```javascript
// server/index.js:670-689
const detail = data.detail || {};
const taskStatus = data.status || detail.status;
const progress = data.progress || detail.progress_pct || 0;

// Video URL may be in different locations
const generations = detail.generations || data.generations || [];
const videoUrl = generations[0]?.url || data.video_url || data.url;

console.log(`[${logId}] 🔍 解析后的数据:`, {
  hasDetail: !!data.detail,
  detailKeys: data.detail ? Object.keys(data.detail) : [],
  rootStatus: data.status,
  rootProgress: data.progress,
  detailStatus: detail.status,
  detailProgressPct: detail.progress_pct,
  generationsCount: generations.length,
  hasVideoUrl: !!videoUrl,
  videoUrl: videoUrl || 'none'
});
```

**Sources:** [server/index.js:493-625](), [server/index.js:631-719]()

### Sutu Proxy Implementation

The Sutu proxy follows a similar pattern but uses `application/x-www-form-urlencoded` encoding:

**Key Differences:**
- Uses FormData encoding instead of JSON
- Supports both standard and Pro models via `model` parameter
- Maps duration parameters (10/15/25 seconds)
- Includes `size` parameter for standard model

```javascript
// server/index.js:1165-1203
app.post('/api/sutu/create', async (req, res) => {
  const { prompt, url, model, aspectRatio, duration, size } = req.body;
  
  const formData = new URLSearchParams();
  formData.append('prompt', prompt);
  formData.append('model', model); // 'sora2' or 'sora2pro'
  if (url) formData.append('url', url);
  formData.append('aspectRatio', aspectRatio);
  formData.append('duration', duration);
  if (!model.includes('pro')) {
    formData.append('size', size || 'small');
  }
  
  const response = await fetch('https://api.wuyinkeji.com/sora2/generations', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${apiKey}`,
      'Content-Type': 'application/x-www-form-urlencoded;charset:utf-8;'
    },
    body: formData.toString()
  });
  
  // ... handle response
});
```

**Status Mapping:**

Sutu uses numeric status codes that the provider maps to standard status strings:

| Sutu Code | Mapped Status | Meaning |
|-----------|---------------|---------|
| 0 | `queued` | Waiting in queue |
| 1 | `completed` | Successfully generated |
| 2 | `error` | Generation failed |
| 3 | `processing` | Currently generating |

**Sources:** [server/index.js:1165-1289](), [services/soraProviders/sutuProvider.ts:196-205]()

## API Key Management

API keys are stored in `localStorage` and passed through the service layer to the backend proxy.

**Configuration Flow:**

```mermaid
graph TB
    SettingsPanel["SettingsPanel.tsx<br/>User configures API keys"]
    LocalStorage["localStorage<br/>GEMINI_API_KEY<br/>YUNWU_API_KEY<br/>SUTU_API_KEY<br/>LLM_API_PROVIDER<br/>sora_provider"]
    
    GeminiService["geminiService.ts<br/>getApiKey()"]
    SoraConfigService["soraConfigService.ts<br/>getProviderApiKey()"]
    
    Provider["Provider.submitTask()<br/>Provider.checkStatus()"]
    ProxyServer["Express Server<br/>Validates X-API-Key header"]
    
    SettingsPanel -->|saves| LocalStorage
    GeminiService -.reads.-> LocalStorage
    SoraConfigService -.reads.-> LocalStorage
    
    GeminiService -->|apiKey param| Provider
    SoraConfigService -->|apiKey param| Provider
    
    Provider -->|X-API-Key header| ProxyServer
    ProxyServer -.validates.-> ProxyServer
    ProxyServer -->|Authorization: Bearer| ExternalAPI["External API"]
```

**Gemini API Key:**

```typescript
// services/geminiService.ts:16-25
const getApiKey = (): string | null => {
  // Only use user configured API Key in localStorage
  const userApiKey = localStorage.getItem('GEMINI_API_KEY');
  if (userApiKey && userApiKey.trim()) {
    return userApiKey.trim();
  }

  // No fallback - user must configure their own key
  return null;
};
```

**Sora Provider API Key:**

```typescript
// services/soraConfigService.ts
export function getProviderApiKey(): string | null {
  const provider = getSoraProvider(); // 'sutu', 'yunwu', etc.
  
  switch (provider) {
    case 'sutu':
      return localStorage.getItem('SUTU_API_KEY');
    case 'yunwu':
      return localStorage.getItem('YUNWU_API_KEY');
    case 'dayuapi':
      return localStorage.getItem('DAYUAPI_API_KEY');
    // ... other providers
    default:
      return null;
  }
}
```

**Proxy Server Validation:**

```javascript
// server/index.js:498-506
const apiKey = req.headers['x-api-key'];
if (!apiKey) {
  console.error(`[${logId}] ❌ 缺少 API Key`);
  return res.status(401).json({
    success: false,
    error: '缺少 API Key，请在请求头中提供 X-API-Key'
  });
}
```

**Sources:** [services/geminiService.ts:16-25](), [server/index.js:498-506]()

## Request/Response Flow

### Text/Image Generation Flow

```mermaid
sequenceDiagram
    participant Node as "Script/Character Node"
    participant GeminiService as "geminiService.ts"
    participant LLMManager as "llmProviderManager"
    participant Provider as "GeminiProvider"
    participant API as "Google Gemini API"
    participant Logger as "apiLogger.ts"
    
    Node->>GeminiService: generateScriptPlanner(userPrompt, visualStyle, constraints)
    GeminiService->>GeminiService: Build SCRIPT_PLANNER_INSTRUCTION prompt
    GeminiService->>LLMManager: generateContent({model, contents})
    LLMManager->>LLMManager: getCurrentProvider() → GeminiProvider
    LLMManager->>Provider: provider.generateContent(params)
    Provider->>Provider: getClient() → GoogleGenAI instance
    
    Provider->>Logger: logAPICall('generateScriptPlanner', operation, metadata)
    Logger->>Logger: Create log entry with timestamp
    
    Provider->>API: POST /v1beta/models/gemini-2.0-flash-exp:generateContent
    API-->>Provider: {candidates: [{content: {parts: [{text}]}}]}
    
    Provider->>Logger: Log success with response summary
    Logger->>Logger: Store in apiLogs array
    
    Provider-->>LLMManager: GenerateContentResponse
    LLMManager-->>GeminiService: response.text
    GeminiService->>GeminiService: Parse Markdown result
    GeminiService-->>Node: scriptPlannerText (Markdown)
    
    alt Error occurs
        API-->>Provider: Error 503 (Overloaded)
        Provider->>Provider: retryWithBackoff (3 attempts)
        Provider->>Logger: Log error with retry info
    end
```

**Error Handling:**

The `retryWithBackoff` function handles transient API failures:

```typescript
// services/geminiService.ts:63-87
async function retryWithBackoff<T>(
  operation: () => Promise<T>, 
  maxRetries: number = 3, 
  baseDelay: number = 2000
): Promise<T> {
  let lastError: any;
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await operation();
    } catch (error: any) {
      lastError = error;
      const msg = getErrorMessage(error).toLowerCase();
      const isOverloaded = error.status === 503 || error.status === 429 || 
                          msg.includes("overloaded") || msg.includes("503");

      if (isOverloaded && i < maxRetries - 1) {
        const delay = baseDelay * Math.pow(2, i); // Exponential backoff
        console.warn(`API Overloaded (503/429). Retrying in ${delay}ms... (Attempt ${i + 1}/${maxRetries})`);
        await wait(delay);
        continue;
      }
      throw error;
    }
  }
  throw lastError;
}
```

**Sources:** [services/geminiService.ts:1133-1185](), [services/geminiService.ts:63-87]()

### Video Generation Flow

```mermaid
sequenceDiagram
    participant Node as "SORA_VIDEO_GENERATOR Node"
    participant SoraService as "soraService.ts"
    participant YunwuProvider as "YunwuProvider"
    participant ProxyServer as "Express :3002"
    participant YunwuAPI as "yunwu.ai API"
    participant OSSService as "ossService.ts"
    participant TencentCOS as "Tencent COS"
    
    Note over Node: User has fusion image (base64)
    Node->>SoraService: generateSoraVideo(taskGroup, onProgress)
    
    alt Reference image is base64
        SoraService->>OSSService: uploadFileToOSS(base64Image, fileName, ossConfig)
        OSSService->>TencentCOS: PUT /sora-reference-{id}-{timestamp}.png
        TencentCOS-->>OSSService: Success
        OSSService-->>SoraService: imageUrl (https://...)
    end
    
    SoraService->>SoraService: getSoraProvider() → "yunwu"
    SoraService->>SoraService: getProviderApiKey() → API key from localStorage
    SoraService->>YunwuProvider: submitTask({prompt, referenceImageUrl, config}, apiKey)
    
    YunwuProvider->>YunwuProvider: transformConfig(userConfig)
    Note over YunwuProvider: {aspect_ratio: "16:9", enhance_prompt: false, enable_upsample: true}
    
    YunwuProvider->>ProxyServer: POST /api/yunwu/create<br/>X-API-Key: ***<br/>{prompt, images: [imageUrl], model: "veo3.1-fast", ...}
    ProxyServer->>ProxyServer: Validate API key from header
    ProxyServer->>YunwuAPI: POST /v1/video/create<br/>Authorization: Bearer ***<br/>{prompt, images, model, ...}
    YunwuAPI-->>ProxyServer: {id: "task123", status: "pending", status_update_time: 1234567890}
    ProxyServer->>ProxyServer: writeLog({apiName: 'yunwuSubmitTask', ...})
    ProxyServer-->>YunwuProvider: {id, status}
    YunwuProvider-->>SoraService: {id: "task123", status: "pending", progress: 0}
    
    SoraService->>Node: onProgress("正在生成视频，请耐心等待...", 10)
    SoraService->>SoraService: pollSoraTaskUntilComplete(taskId, onProgress, interval: 10000)
    
    loop Every 10 seconds (max 240 attempts)
        SoraService->>YunwuProvider: checkStatus("task123", apiKey, onProgress)
        YunwuProvider->>ProxyServer: GET /api/yunwu/query?id=task123<br/>X-API-Key: ***
        ProxyServer->>YunwuAPI: GET /v1/video/query?id=task123<br/>Authorization: Bearer ***
        
        alt Task still processing
            YunwuAPI-->>ProxyServer: {status: "processing", progress: 45, detail: {...}}
            ProxyServer-->>YunwuProvider: {status: "processing", progress: 45}
            YunwuProvider->>YunwuProvider: Map status: "processing" → "processing"
            YunwuProvider->>Node: onProgress(45)
            YunwuProvider-->>SoraService: {status: "processing", progress: 45}
            Note over SoraService: Wait 10 seconds
        else Task completed
            YunwuAPI-->>ProxyServer: {status: "completed", detail: {generations: [{url: "https://..."}]}}
            ProxyServer-->>YunwuProvider: {status: "completed", ...}
            YunwuProvider->>YunwuProvider: Extract videoUrl from nested structure
            YunwuProvider-->>SoraService: {status: "completed", progress: 100, videoUrl: "https://..."}
            SoraService-->>Node: videoUrl
        end
    end
```

**Status Normalization:**

Different providers return status in different formats. The YunwuProvider maps these:

```typescript
// services/soraProviders/yunwuProvider.ts:194-204
const statusMap: Record<string, 'queued' | 'processing' | 'completed' | 'error'> = {
  'pending': 'queued',
  'processing': 'processing',
  'in_progress': 'processing',  // Yunwu API uses in_progress
  'completed': 'completed',
  'succeeded': 'completed',
  'failed': 'error',
  'error': 'error',
};

const mappedStatus = statusMap[apiStatus] || 'processing';
```

**Sources:** [services/soraService.ts:197-273](), [services/soraProviders/yunwuProvider.ts:136-244](), [server/index.js:493-625]()

## Model Configuration System

The platform supports dynamic model configuration through a JSON file that defines available platforms, models, and sub-models.

**Configuration Structure:**

```mermaid
graph TB
    ConfigFile["server/model-config.json"]
    
    subgraph "Configuration Hierarchy"
        Platform["Platform<br/>{id, code, name, baseUrl}"]
        Model["Model<br/>{id, code, name, checkEndpoint}"]
        SubModel["SubModel<br/>{id, code, name, enabled}"]
    end
    
    subgraph "Frontend Services"
        ModelConfig["modelConfig.ts<br/>getUserDefaultModel()"]
        SoraModelConfig["soraModelConfig.ts<br/>getSoraModelName()"]
    end
    
    subgraph "Backend API"
        AdminAPI["/api/admin/config<br/>GET config<br/>POST/PUT/DELETE CRUD"]
        AdminUI["server/public/index.html<br/>Web UI for model management"]
    end
    
    ConfigFile -.loaded by.-> AdminAPI
    AdminAPI --> AdminUI
    ModelConfig -.reads.-> ConfigFile
    SoraModelConfig -.reads.-> ConfigFile
    
    Platform -->|contains| Model
    Model -->|contains| SubModel
```

**Model Selection Flow:**

```typescript
// services/soraModelConfig.ts
export function getSoraModelName(provider: string, hd: boolean): string {
  switch (provider) {
    case 'yunwu':
      return hd ? 'veo3.1-fast' : 'veo3.1-fast-components';
    case 'sutu':
      return hd ? 'sora2pro' : 'sora2';
    case 'dayuapi':
      return 'sora-turbo';
    // ... other providers
    default:
      return 'sora-2';
  }
}
```

The model config file supports:
- Multiple platforms (Yunwu, Sutu, Dayuapi, etc.)
- Hierarchical model organization (Model → SubModel)
- Enable/disable flags at each level
- Platform-specific endpoints and settings
- Default model selection

**Sources:** [server/model-config.json:1-291](), [server/public/index.html:1-988]()

---

# Page: Gemini Service

# Gemini Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/SettingsPanel.tsx
- server/model-config.json
- server/public/index.html
- services/geminiService.ts
- services/ossService.ts
- services/soraConfigService.ts

</details>



The Gemini Service is the primary AI integration layer for text and image generation in the AIYOU platform. It provides a unified interface for interacting with Google's Gemini API while supporting multiple LLM providers through an abstraction layer. This service powers script generation, character profiling, storyboard creation, image synthesis, and video generation capabilities.

For video generation using Sora and other video providers, see [Video Generation Services](#4.2). For character-specific generation workflows, see [Character Generation Pipeline](#4.3). For prompt template management across visual styles, see [Prompt Management System](#4.4).

---

## Service Architecture

The Gemini Service implements a provider abstraction pattern that allows switching between Google Gemini, Yunwu API, and custom OpenAI-compatible endpoints without changing application code.

### Provider Manager System

```mermaid
graph TB
    subgraph "Client Layer"
        Node["Node Action Handlers"]
        UI["Settings Panel"]
    end
    
    subgraph "Service Layer - services/geminiService.ts"
        getClient["getClient()"]
        requireGemini["requireGeminiProvider()"]
        getApiKey["getApiKey()"]
        generateImage["generateImageFromText()"]
        generateScript["generateScriptPlanner()"]
        extractChars["extractCharactersFromText()"]
        genProfile["generateCharacterProfile()"]
        genVideo["generateVideo()"]
    end
    
    subgraph "Provider Abstraction - services/llmProviders"
        providerMgr["llmProviderManager"]
        geminiProv["GeminiProvider"]
        yunwuProv["YunwuProvider"]
        customProv["CustomProvider"]
    end
    
    subgraph "External APIs"
        geminiAPI["Google Gemini API<br/>generativelanguage.googleapis.com"]
        yunwuAPI["Yunwu API<br/>yunwu.ai"]
        customAPI["Custom OpenAI-compatible API"]
    end
    
    subgraph "Configuration Storage"
        localStorage["LocalStorage<br/>GEMINI_API_KEY<br/>LLM_API_PROVIDER<br/>YUNWU_API_KEY<br/>CUSTOM_API_*"]
    end
    
    Node --> getClient
    Node --> generateImage
    Node --> generateScript
    Node --> extractChars
    Node --> genProfile
    Node --> genVideo
    UI --> getApiKey
    
    getClient --> providerMgr
    requireGemini --> providerMgr
    generateImage --> providerMgr
    
    providerMgr --> geminiProv
    providerMgr --> yunwuProv
    providerMgr --> customProv
    
    geminiProv --> geminiAPI
    yunwuProv --> yunwuAPI
    customProv --> customAPI
    
    getApiKey --> localStorage
    providerMgr --> localStorage
```

**Sources:** [services/geminiService.ts:1-51](), [components/SettingsPanel.tsx:24-65]()

### API Key Configuration Flow

The service retrieves API keys from `localStorage` and validates them against the selected provider. The `llmProviderUpdated` event propagates configuration changes throughout the application.

| Configuration Key | Provider | Purpose |
|-------------------|----------|---------|
| `GEMINI_API_KEY` | Gemini (Google Official) | Official Google Gemini API access |
| `YUNWU_API_KEY` | Yunwu | Third-party Yunwu API access |
| `CUSTOM_API_URL` | Custom | Base URL for custom OpenAI-compatible endpoint |
| `CUSTOM_API_KEY` | Custom | API key for custom endpoint |
| `LLM_API_PROVIDER` | All | Currently selected provider type |

**Sources:** [services/geminiService.ts:16-25](), [components/SettingsPanel.tsx:37-65]()

---

## Core Generation Functions

### Text Generation API

The service provides high-level text generation functions that route through the provider manager and apply retry logic with exponential backoff.

```mermaid
graph LR
    subgraph "Public API Functions"
        planScript["generateScriptPlanner()"]
        genEpisodes["generateScriptEpisodes()"]
        extractChars["extractCharactersFromText()"]
        genProfile["generateCharacterProfile()"]
        analyzeDrama["analyzeDrama()"]
        genStoryboard["generateDetailedStoryboard()"]
    end
    
    subgraph "Prompt Templates"
        scriptPrompt["SCRIPT_PLANNER_INSTRUCTION"]
        episodePrompt["SCRIPT_EPISODE_INSTRUCTION"]
        charExtractPrompt["CHARACTER_EXTRACTION_INSTRUCTION"]
        profilePrompt["CHARACTER_PROFILE_INSTRUCTION"]
        dramaPrompt["DRAMA_ANALYZER_INSTRUCTION"]
        storyboardPrompt["DETAILED_STORYBOARD_INSTRUCTION"]
    end
    
    subgraph "Core Logic"
        providerMgr["llmProviderManager.generateContent()"]
        retryLogic["retryWithBackoff()"]
        apiLogger["logAPICall()"]
    end
    
    planScript --> scriptPrompt
    genEpisodes --> episodePrompt
    extractChars --> charExtractPrompt
    genProfile --> profilePrompt
    analyzeDrama --> dramaPrompt
    genStoryboard --> storyboardPrompt
    
    scriptPrompt --> providerMgr
    episodePrompt --> providerMgr
    charExtractPrompt --> providerMgr
    profilePrompt --> providerMgr
    dramaPrompt --> providerMgr
    storyboardPrompt --> providerMgr
    
    providerMgr --> retryLogic
    retryLogic --> apiLogger
```

**Sources:** [services/geminiService.ts:438-923](), [services/geminiService.ts:63-87]()

### Key Text Generation Functions

| Function | Lines | Purpose | Output Format |
|----------|-------|---------|---------------|
| `generateScriptPlanner()` | 1154-1203 | Creates chapter-based script outlines | Markdown with character/item lists |
| `generateScriptEpisodes()` | 1205-1260 | Splits chapters into detailed episodes | JSON array of episode objects |
| `extractCharactersFromText()` | 1262-1293 | Extracts character names from script | JSON string array |
| `generateCharacterProfile()` | 1295-1348 | Generates detailed character profiles | JSON object with profile fields |
| `generateSupportingCharacterProfile()` | 1350-1393 | Creates simplified supporting character profiles | JSON object (simplified) |
| `analyzeDrama()` | 1395-1431 | Analyzes drama IP potential | JSON object with analysis dimensions |
| `generateDetailedStoryboard()` | 1433-1500 | Creates shot-by-shot storyboard | JSON array of shot objects |

**Sources:** [services/geminiService.ts:1154-1500]()

---

## Image Generation System

### Image Generation Pipeline

```mermaid
sequenceDiagram
    participant Node as "Node Action Handler"
    participant Service as "geminiService"
    participant Provider as "llmProviderManager"
    participant Logger as "logAPICall"
    participant API as "Gemini/Yunwu API"
    
    Node->>Service: generateImageFromText(prompt, model, inputImages, options)
    Service->>Logger: Wrap with API logging
    Logger->>Provider: generateImages()
    Provider->>API: POST /models/generateContent
    API-->>Provider: { generatedImages: [...] }
    Provider-->>Logger: [base64URLs]
    Logger-->>Service: [base64URLs]
    Service-->>Node: [base64URLs]
    
    Note over Node,API: Supports reference images, aspect ratio, resolution
```

**Sources:** [services/geminiService.ts:929-950]()

The `generateImageFromText()` function signature:

```typescript
async function generateImageFromText(
  prompt: string,
  model: string,
  inputImages: string[] = [],
  options: { 
    aspectRatio?: string, 
    resolution?: string, 
    count?: number 
  } = {},
  context?: { nodeId?: string; nodeType?: string }
): Promise<string[]>
```

**Parameters:**
- `prompt`: Text description for image generation
- `model`: Model ID from `getUserDefaultModel('image')`
- `inputImages`: Optional reference images (base64 or URLs)
- `options.aspectRatio`: Target aspect ratio (e.g., "16:9", "1:1")
- `options.resolution`: Output resolution
- `options.count`: Number of images to generate (default: 1)
- `context`: Node context for logging

**Sources:** [services/geminiService.ts:929-950]()

### Image Utility Functions

| Function | Lines | Purpose |
|----------|-------|---------|
| `urlToBase64()` | 159-173 | Converts image URL to base64 data URI |
| `convertImageToCompatibleFormat()` | 175-199 | Ensures PNG/JPEG compatibility for Veo |
| `extractLastFrame()` | 201-224 | Extracts final frame from video as PNG |
| `detectTextInImage()` | 226-264 | Detects overlay text/watermarks in images |

**Sources:** [services/geminiService.ts:159-264]()

---

## Video Generation

The Gemini Service includes Veo video generation with automatic image fallback when video generation fails.

### Video Generation Flow

```mermaid
graph TB
    Start["generateVideo()"]
    RequireGemini["requireGeminiProvider()<br/>Throws if not Gemini"]
    ConvertImage["convertImageToCompatibleFormat()<br/>Ensure PNG/JPEG"]
    BuildInputs["Build inputs object<br/>prompt + image/video + config"]
    RetryLoop["retryWithBackoff()<br/>Max 3 retries, 2s base delay"]
    
    PollLoop["Poll operation status<br/>Wait 5s between checks"]
    CheckDone{"operation.done?"}
    
    Success["Extract video URIs<br/>Return primary + metadata"]
    FallbackImage["generateImageFromText()<br/>Use enhanced prompt"]
    
    Start --> RequireGemini
    RequireGemini --> ConvertImage
    ConvertImage --> BuildInputs
    BuildInputs --> RetryLoop
    RetryLoop --> PollLoop
    PollLoop --> CheckDone
    CheckDone -->|No| PollLoop
    CheckDone -->|Yes| Success
    RetryLoop -.503/429 Error.-> FallbackImage
    FallbackImage --> Success
```

**Sources:** [services/geminiService.ts:952-1083]()

### Video Generation Parameters

The `generateVideo()` function accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `prompt` | string | Video generation prompt (enhanced with quality suffix) |
| `model` | string | Veo model ID (e.g., "veo-3.1-generate-preview") |
| `options.aspectRatio` | string | Video aspect ratio (default: "16:9") |
| `options.resolution` | string | "720p" or "1080p" (based on model) |
| `options.count` | number | Number of videos to generate in parallel |
| `inputImageBase64` | string\|null | Reference image (converted to PNG/JPEG) |
| `referenceImages` | string[] | Additional reference images for Veo 3.1 |

**Quality Enhancement:** All prompts automatically append:
```
", cinematic lighting, highly detailed, photorealistic, 4k, smooth motion, professional color grading"
```

**Sources:** [services/geminiService.ts:952-1083](), [services/geminiService.ts:967-968]()

---

## Prompt Instruction Templates

The service includes comprehensive prompt engineering templates for different generation tasks. These templates enforce output format, style adherence, and content requirements.

### Prompt Template Structure

| Template Constant | Lines | Purpose | Output Format |
|-------------------|-------|---------|---------------|
| `SCRIPT_PLANNER_INSTRUCTION` | 438-620 | Chapter-based script planning with character/item classification | Markdown with structured sections |
| `SCRIPT_EPISODE_INSTRUCTION` | 622-707 | Episode-level script breakdown with continuity | JSON array |
| `CHARACTER_EXTRACTION_INSTRUCTION` | 268-273 | Extract character names from text | JSON string array |
| `CHARACTER_PROFILE_INSTRUCTION` | 275-334 | Detailed character profile with visual style | JSON object (11 fields) |
| `SUPPORTING_CHARACTER_INSTRUCTION` | 336-387 | Simplified supporting character profiles | JSON object (4 fields) |
| `DRAMA_ANALYZER_INSTRUCTION` | 389-413 | IP potential analysis across 8 dimensions | JSON object |
| `CINEMATIC_STORYBOARD_INSTRUCTION` | 709-743 | High-level cinematic shot descriptions | JSON array (8 fields per shot) |
| `DETAILED_STORYBOARD_INSTRUCTION` | 745-923 | Frame-accurate storyboard with timing | JSON array (detailed shot objects) |
| `VIDEO_ORCHESTRATOR_INSTRUCTION` | 415-436 | Multi-image video transition prompt | Plain text (English) |

**Sources:** [services/geminiService.ts:268-923]()

### Visual Style Integration

All character and storyboard prompts include style-specific requirements that adapt to the project's visual style setting:

**3D Animation Style Requirements:**
- Keywords: "Xianxia 3D animation character, semi-realistic style"
- Technical specs: "PBR shading with soft translucency, subsurface scattering"
- Forbidden terms: "2D illustration, hand-drawn, anime 2D, cel shading"

**REAL Photorealistic Style Requirements:**
- Keywords: "Photorealistic portrait, cinematic photography, DSLR quality"
- Technical specs: "Realistic skin texture, visible pores, 85mm lens"
- Forbidden terms: "anime, cartoon, illustration, 3d render"

**ANIME 2D Style Requirements:**
- Keywords: "Anime character, 2D anime art, manga illustration style"
- Technical specs: "Clean linework, cel shading, flat skin rendering"
- Forbidden terms: "photorealistic, realistic, photo, 3d, hyper-realistic"

**Sources:** [services/geminiService.ts:302-332](), [services/geminiService.ts:357-386]()

---

## Error Handling and Retry Logic

### Exponential Backoff Retry System

The service implements automatic retry for API rate limits and service overload conditions:

```typescript
async function retryWithBackoff<T>(
  operation: () => Promise<T>, 
  maxRetries: number = 3, 
  baseDelay: number = 2000
): Promise<T>
```

**Retry Conditions:**
- HTTP 503 (Service Overloaded)
- HTTP 429 (Rate Limit Exceeded)
- Error messages containing "overloaded" or "503"

**Retry Strategy:**
- Base delay: 2000ms
- Exponential backoff: `delay = baseDelay * 2^attemptNumber`
- Maximum retries: 3 attempts
- Delays: 2s → 4s → 8s

**Sources:** [services/geminiService.ts:63-87]()

### Error Message Extraction

The `getErrorMessage()` utility normalizes error responses from different sources:

```typescript
function getErrorMessage(error: any): string {
  if (!error) return "Unknown error";
  if (typeof error === 'string') return error;
  if (error.message) return error.message;
  if (error.error && error.error.message) return error.error.message;
  return JSON.stringify(error);
}
```

**Sources:** [services/geminiService.ts:53-59]()

### Provider-Specific Error Handling

The `requireGeminiProvider()` function enforces provider requirements for advanced features:

```typescript
function requireGeminiProvider(featureName: string): void {
  const currentProvider = llmProviderManager.getCurrentProviderType();
  if (currentProvider !== 'gemini') {
    throw new Error(
      `"${featureName}" 功能需要使用 Gemini 官方 API。\n\n` +
      `当前提供商：${llmProviderManager.getCurrentProvider().getName()}\n\n` +
      `请切换到 Gemini API (Google Official) 以使用此功能。`
    );
  }
}
```

**Features requiring Gemini provider:**
- Video generation (`generateVideo()`)
- Video analysis (`analyzeVideo()`)
- Image editing (`editImageWithText()`)

**Sources:** [services/geminiService.ts:32-42](), [services/geminiService.ts:964](), [services/geminiService.ts:1094](), [services/geminiService.ts:1128]()

---

## Audio/Video Utility Functions

The service includes PCM-to-WAV conversion utilities for audio processing:

### Audio Conversion Functions

| Function | Lines | Purpose |
|----------|-------|---------|
| `writeString()` | 90-94 | Writes string to DataView for WAV header |
| `base64ToUint8Array()` | 96-104 | Decodes base64 to Uint8Array |
| `combineBase64Chunks()` | 106-153 | Combines PCM chunks into WAV file |
| `pcmToWav()` | 155-157 | Converts single PCM chunk to WAV |

The `combineBase64Chunks()` function creates a complete WAV file header:

```
RIFF Header (12 bytes)
  - "RIFF" signature
  - File size - 8
  - "WAVE" format

fmt Chunk (24 bytes)
  - "fmt " signature
  - Chunk size (16)
  - Audio format (1 = PCM)
  - Channels (1 = mono)
  - Sample rate (24000 Hz default)
  - Byte rate
  - Block align
  - Bits per sample (16)

data Chunk (8 bytes + audio data)
  - "data" signature
  - Data size
  - PCM audio data
```

**Sources:** [services/geminiService.ts:90-157]()

---

## Integration with Node System

The Gemini Service integrates with the node action system through context-aware logging and model selection:

### API Call Logging

All generation functions wrap their operations with `logAPICall()` for monitoring and debugging:

```typescript
return logAPICall(
  'generateImageFromText',
  async () => {
    // Implementation
  },
  {
    model,
    prompt: prompt.substring(0, 200) + '...',
    options,
    inputs: inputImages.map(() => '[Image Data]')
  },
  context  // { nodeId, nodeType }
);
```

**Logged Information:**
- Operation name (e.g., "generateImageFromText")
- Model identifier
- Truncated prompt (first 200 chars)
- Options (aspect ratio, resolution, count)
- Input data summary
- Node context (ID and type)

**Sources:** [services/geminiService.ts:936-949]()

### Model Selection Integration

The service uses `getUserDefaultModel()` from `modelConfig` to select appropriate models:

```typescript
const response = await ai.models.generateContent({
  model: getUserDefaultModel('text'),  // Returns configured default text model
  contents: { /* ... */ }
});
```

**Model Categories:**
- `'text'`: Text generation tasks (scripts, profiles, analysis)
- `'image'`: Image generation tasks
- `'video'`: Video generation tasks (Veo models)

**Sources:** [services/geminiService.ts:249](), [services/modelConfig.ts]()

---

## Configuration Panel Integration

The Settings Panel provides user interface for configuring LLM providers and API keys:

### Provider Selection UI

```mermaid
graph TB
    SettingsPanel["SettingsPanel Component"]
    
    subgraph "Provider Options"
        GeminiBtn["Gemini API Button<br/>Google 官方接口"]
        YunwuBtn["云雾 API Button<br/>第三方接口"]
        CustomBtn["自定义 API Button<br/>Custom endpoint"]
    end
    
    subgraph "Configuration Forms"
        GeminiForm["GEMINI_API_KEY Input<br/>Show/Hide toggle"]
        YunwuForm["YUNWU_API_KEY Input<br/>Model selector<br/>Fetch models button"]
        CustomForm["CUSTOM_API_URL Input<br/>CUSTOM_API_KEY Input"]
    end
    
    subgraph "Validation"
        ValidateBtn["Save Button"]
        Validator["validateApiKey()<br/>Test against provider endpoint"]
        SaveConfig["localStorage.setItem()<br/>Dispatch llmProviderUpdated event"]
    end
    
    SettingsPanel --> GeminiBtn
    SettingsPanel --> YunwuBtn
    SettingsPanel --> CustomBtn
    
    GeminiBtn --> GeminiForm
    YunwuBtn --> YunwuForm
    CustomBtn --> CustomForm
    
    GeminiForm --> ValidateBtn
    YunwuForm --> ValidateBtn
    CustomForm --> ValidateBtn
    
    ValidateBtn --> Validator
    Validator --> SaveConfig
```

**Sources:** [components/SettingsPanel.tsx:24-172]()

### Yunwu Model Fetching

The Settings Panel can fetch available models from Yunwu API:

```typescript
const fetchYunwuModels = async () => {
  const response = await fetch('https://yunwu.ai/v1/models', {
    headers: { 'Authorization': `Bearer ${key}` }
  });
  const data = await response.json();
  const models = (data.data || [])
    .map((m: any) => m.id || '')
    .filter((name: string) => name.length > 0)
    .sort();
  
  localStorage.setItem('YUNWU_MODELS', JSON.stringify(models));
};
```

This retrieves the complete model list (600+ models) from Yunwu's OpenAI-compatible endpoint, rather than the limited Gemini-compatible endpoint which only returns ~48 models.

**Sources:** [components/SettingsPanel.tsx:174-236]()

---

## Summary

The Gemini Service provides a comprehensive abstraction layer for AI content generation in AIYOU:

**Key Capabilities:**
- Multi-provider support (Gemini, Yunwu, Custom)
- Text generation (scripts, characters, storyboards)
- Image generation with style enforcement
- Video generation with fallback
- Audio/video utilities
- Automatic retry with backoff
- Context-aware logging

**Design Patterns:**
- Provider abstraction for API flexibility
- Template-based prompt engineering
- Retry logic for reliability
- Type-safe interfaces
- Lazy client initialization

**Integration Points:**
- Node action handlers for generation tasks
- Settings panel for configuration
- Model config system for defaults
- API logger for monitoring
- Visual style system for prompts

**Sources:** [services/geminiService.ts:1-2188]()

---

# Page: Video Generation Services

# Video Generation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StoryboardVideoNode.tsx
- pnpm-lock.yaml
- server/index.js
- services/soraProviders/index.ts
- services/soraProviders/sutuProvider.ts
- services/soraProviders/types.ts
- services/soraProviders/yunwuProvider.ts
- services/soraService.ts
- services/videoProviders/lumaProvider.ts
- vite.config.ts

</details>



This document describes the video generation service layer, which provides a unified abstraction for multiple AI video generation APIs. The system implements a provider pattern to support 8+ video generation platforms (Sora providers: Sutu, Yunwu, Dayuapi, Kie, Yijiapi; other platforms: Kling, Luma, Veo) through a consistent interface.

For text and image generation with Gemini, see [Gemini Service](#4.1). For character-specific video generation workflows, see [Character Generation Pipeline](#4.3).

---

## Provider Abstraction Architecture

The video generation system uses a **provider pattern** to decouple the application logic from platform-specific API implementations. All providers implement a common interface defined in [services/soraProviders/types.ts:60-99]() and [services/videoProviders/types.ts]().

### Provider Interface Design

```mermaid
classDiagram
    class SoraProvider {
        <<interface>>
        +name: SoraProviderType
        +displayName: string
        +transformConfig(userConfig) ProviderSpecificConfig
        +submitTask(params, apiKey, context) Promise~SoraSubmitResult~
        +checkStatus(taskId, apiKey, onProgress, context) Promise~SoraVideoResult~
    }
    
    class SutuProvider {
        +name: "sutu"
        +displayName: "速创 API"
        +transformConfig()
        +submitTask()
        +checkStatus()
    }
    
    class YunwuProvider {
        +name: "yunwu"
        +displayName: "云雾 API"
        +transformConfig()
        +submitTask()
        +checkStatus()
    }
    
    class DayuapiProvider {
        +name: "dayuapi"
        +displayName: "大洋芋 API"
        +transformConfig()
        +submitTask()
        +checkStatus()
    }
    
    class KieProvider {
        +name: "kie"
        +displayName: "KIE AI API"
        +transformConfig()
        +submitTask()
        +checkStatus()
    }
    
    class YijiapiProvider {
        +name: "yijiapi"
        +displayName: "易甲 API"
        +transformConfig()
        +submitTask()
        +checkStatus()
    }
    
    SoraProvider <|.. SutuProvider
    SoraProvider <|.. YunwuProvider
    SoraProvider <|.. DayuapiProvider
    SoraProvider <|.. KieProvider
    SoraProvider <|.. YijiapiProvider
```

**Provider Registry and Factory**

The provider registry at [services/soraProviders/index.ts:13-19]() maintains a mapping of provider instances:

| Provider Name | Class | Display Name | API Documentation |
|--------------|-------|--------------|-------------------|
| `sutu` | `SutuProvider` | 速创 API | Sora2 Pro/Standard |
| `yunwu` | `YunwuProvider` | 云雾 API | Veo 3.1 format |
| `dayuapi` | `DayuapiProvider` | 大洋芋 API | Custom format |
| `kie` | `KieProvider` | KIE AI API | Custom format |
| `yijiapi` | `YijiapiProvider` | 易甲 API | Custom format |

The `getProvider()` function at [services/soraProviders/index.ts:27-33]() returns the appropriate provider instance based on the provider name.

Sources: [services/soraProviders/types.ts:60-99](), [services/soraProviders/index.ts:13-33](), [services/videoProviders/types.ts]()

---

## Sora Video Generation Service

### Core Service Layer

The `soraService.ts` module provides high-level APIs that abstract provider-specific details. Key functions:

| Function | Purpose | Location |
|----------|---------|----------|
| `submitSoraTask()` | Submit video generation task | [services/soraService.ts:39-85]() |
| `checkSoraTaskStatus()` | Query single task status | [services/soraService.ts:91-111]() |
| `pollSoraTaskUntilComplete()` | Poll until completion | [services/soraService.ts:116-192]() |
| `generateSoraVideo()` | Full generation workflow | [services/soraService.ts:197-273]() |
| `generateMultipleSoraVideos()` | Batch processing | [services/soraService.ts:278-314]() |

### Task Submission and Polling Flow

```mermaid
sequenceDiagram
    participant Node as "STORYBOARD_VIDEO_GENERATOR Node"
    participant Service as "soraService"
    participant Provider as "SoraProvider Instance"
    participant Proxy as "Backend Proxy :3002"
    participant API as "External API"
    
    Note over Node,API: Task Submission Phase
    Node->>Service: generateSoraVideo(taskGroup, onProgress)
    Service->>Service: Check for referenceImage
    alt referenceImage is base64
        Service->>Service: uploadFileToOSS()
        Note over Service: Convert base64 to OSS URL
    end
    
    Service->>Service: submitSoraTask(prompt, imageUrl, config)
    Service->>Provider: submitTask(params, apiKey, context)
    Provider->>Provider: transformConfig(userConfig)
    Note over Provider: Map to provider-specific format
    Provider->>Proxy: POST /api/{provider}/create
    Proxy->>API: Forward request with API key
    API-->>Proxy: {id, status}
    Proxy-->>Provider: Task created
    Provider-->>Service: SoraSubmitResult {id, status, progress}
    Service-->>Node: Task ID returned
    
    Note over Node,API: Polling Phase
    loop Every 10 seconds
        Service->>Service: pollSoraTaskUntilComplete(taskId)
        Service->>Provider: checkStatus(taskId, apiKey, onProgress)
        Provider->>Proxy: GET /api/{provider}/query?id={taskId}
        Proxy->>API: Query status
        API-->>Proxy: {status, progress, videoUrl?}
        Proxy-->>Provider: Status data
        Provider->>Provider: Map status to standard format
        Provider-->>Service: SoraVideoResult
        Service->>Node: onProgress(message, progress)
        
        alt status is "completed" and videoUrl exists
            Service-->>Node: Return video result
        else status is "error"
            Service-->>Node: Throw error
        else status is "processing" or "queued"
            Note over Service: Continue polling
        end
    end
```

**Status Mapping**

Each provider returns different status values. The polling logic at [services/soraService.ts:143-176]() normalizes these:

```typescript
// Supported completion states (line 143-148)
const isCompleted = result.status === 'completed' ||
                   result.status === 'succeeded' ||
                   result.status === 'success' ||
                   result.status === 'SUCCESS' ||
                   result.status === 'done' ||
                   result.status === 'finished';

// Supported error states (line 150-153)
const isError = result.status === 'error' ||
                result.status === 'failed' ||
                result.status === 'failure' ||
                result.status === 'FAILED';
```

**Polling Configuration**

- Interval: 10 seconds (configurable via `pollingInterval` parameter)
- Max attempts: 240 × 10s = 40 minutes total timeout
- Location: [services/soraService.ts:119-123]()

Sources: [services/soraService.ts:39-314](), [components/StoryboardVideoNode.tsx:1-770]()

---

## Provider-Specific Implementations

### Sutu Provider (速创 API)

The Sutu provider supports both standard and Pro versions based on the `hd` configuration flag.

**Configuration Transformation** [services/soraProviders/sutuProvider.ts:30-36]():

```typescript
transformConfig(userConfig: Sora2UserConfig): ProviderSpecificConfig {
  return {
    aspect_ratio: userConfig.aspect_ratio,
    duration: userConfig.duration,
    hd: userConfig.hd,  // hd=true → Pro版, hd=false → Standard版
  };
}
```

**Model Selection** [services/soraProviders/sutuProvider.ts:53-54]():

- Standard version: `sora-2` (10s/15s duration)
- Pro version: `sora-2-pro` (15s/25s duration)

**Request Format** [services/soraProviders/sutuProvider.ts:57-91]():

Uses `application/x-www-form-urlencoded` format:
- `prompt`: Text prompt
- `model`: Dynamic model name from `getSoraModelName()`
- `url`: Optional reference image URL
- `aspectRatio`: `16:9` or `9:16`
- `duration`: `10`, `15`, or `25` (mapped per version)
- `size`: `small` (standard version only)

**Status Mapping** [services/soraProviders/sutuProvider.ts:196-201]():

| API Status Code | Mapped Status | Progress |
|----------------|---------------|----------|
| 0 | `queued` | 0% |
| 3 | `processing` | 50% |
| 1 | `completed` | 100% |
| 2 | `error` | 0% |

Sources: [services/soraProviders/sutuProvider.ts:1-255]()

### Yunwu Provider (云雾 API)

Uses Veo 3.1 parameter format with automatic prompt enhancement.

**Configuration Transformation** [services/soraProviders/yunwuProvider.ts:30-49]():

```typescript
transformConfig(userConfig: Sora2UserConfig): ProviderSpecificConfig {
  return {
    aspect_ratio: userConfig.aspect_ratio,  // '16:9' or '9:16'
    enhance_prompt: false,  // Disabled: long prompts cause API timeout
    enable_upsample: true,  // Upsampling for better quality
  };
}
```

**Model Selection**:
- Uses `veo3.1-fast` model
- Duration and resolution are model-determined (not user-configurable)

**Response Parsing** [services/soraProviders/yunwuProvider.ts:171-186]():

The Yunwu API returns nested response structures. Status and progress are at root level, video URL is in `detail.generations[0].url`:

```typescript
const detail = data.detail || {};
const apiStatus = data.status || detail.status;
const progress = data.progress ?? (detail.progress_pct || 0);
const generations = detail.generations || data.generations || [];
const videoUrl = generations[0]?.url || data.video_url || data.url;
```

**Status Mapping** [services/soraProviders/yunwuProvider.ts:194-202]():

| API Status | Mapped Status |
|-----------|---------------|
| `pending` | `queued` |
| `processing`, `in_progress` | `processing` |
| `completed`, `succeeded` | `completed` |
| `failed`, `error` | `error` |

Sources: [services/soraProviders/yunwuProvider.ts:1-246]()

### Dayuapi Provider (大洋芋 API)

**Configuration**: Uses simplified parameters with model selection.

**Response Format** [server/index.js:855-870]():

The backend logs detailed parsing information:
- `data.output` is an array of video objects
- Video URL: `data.output[0]?.url`
- Status: `data.status`
- Progress: `data.progress`

Sources: [services/soraProviders/dayuapiProvider.ts](), [server/index.js:729-960]()

### Kie Provider (KIE AI API)

**Task Creation** [server/index.js:993-1003]():

Uses `/api/v1/jobs/createTask` endpoint with nested `input` object:
- `model`: Model identifier
- `input.prompt`: Text prompt
- `input.image_urls`: Array of reference images
- `input.aspect_ratio`: Aspect ratio
- `input.n_frames`: Number of frames
- `input.remove_watermark`: Boolean flag

**Response Parsing** [server/index.js:1009-1020]():

The API returns task ID in `data.data.taskId` (not `data.id`):

```javascript
console.log('[KIE] data.data 字段详情:', JSON.stringify(data.data, null, 2));
console.log('[KIE] 响应摘要:', {
  hasTaskId: !!data.data?.taskId,
  hasTask_id: !!data.data?.task_id,
  hasId: !!data.data?.id,
});
```

Sources: [services/soraProviders/kieProvider.ts](), [server/index.js:966-1133]()

### Yijiapi Provider (易甲 API)

Placeholder implementation for future integration.

Sources: [services/soraProviders/yijiapiProvider.ts]()

---

## Backend Proxy Server Architecture

All video generation API calls route through the Express.js sidecar server at port 3002 to handle API key management, request logging, and CORS.

### Proxy Endpoint Routing

```mermaid
graph LR
    Frontend["Frontend Service Layer"]
    
    subgraph "Backend Proxy :3002"
        SutuSubmit["/api/sutu/create"]
        SutuQuery["/api/sutu/query"]
        YunwuSubmit["/api/yunwu/create"]
        YunwuQuery["/api/yunwu/query"]
        DayuapiSubmit["/api/dayuapi/create"]
        DayuapiQuery["/api/dayuapi/query"]
        KieSubmit["/api/kie/create"]
        KieQuery["/api/kie/query"]
    end
    
    subgraph "External APIs"
        SutuAPI["api.wuyinkeji.com"]
        YunwuAPI["yunwu.ai"]
        DayuapiAPI["api.dyuapi.com"]
        KieAPI["api.kie.ai"]
    end
    
    Frontend -->|"POST + X-API-Key"| SutuSubmit
    Frontend -->|"GET + X-API-Key"| SutuQuery
    Frontend -->|"POST + X-API-Key"| YunwuSubmit
    Frontend -->|"GET + X-API-Key"| YunwuQuery
    Frontend -->|"POST + X-API-Key"| DayuapiSubmit
    Frontend -->|"GET + X-API-Key"| DayuapiQuery
    Frontend -->|"POST + X-API-Key"| KieSubmit
    Frontend -->|"GET + X-API-Key"| KieQuery
    
    SutuSubmit -->|"Authorization: Bearer"| SutuAPI
    SutuQuery -->|"Authorization: Bearer"| SutuAPI
    YunwuSubmit -->|"Authorization: Bearer"| YunwuAPI
    YunwuQuery -->|"Authorization: Bearer"| YunwuAPI
    DayuapiSubmit -->|"Authorization: Bearer"| DayuapiAPI
    DayuapiQuery -->|"Authorization: Bearer"| DayuapiAPI
    KieSubmit -->|"Authorization: Bearer"| KieAPI
    KieQuery -->|"Authorization: Bearer"| KieAPI
```

### Proxy Endpoint Implementations

**Yunwu API Proxy** [server/index.js:493-719]():

```javascript
// Submit task
app.post('/api/yunwu/create', async (req, res) => {
  const apiKey = req.headers['x-api-key'];  // Frontend sends API key in header
  const { prompt, images, model, aspect_ratio, enhance_prompt, enable_upsample } = req.body;
  
  // Forward to Yunwu API
  const response = await fetch('https://yunwu.ai/v1/video/create', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${apiKey}`,  // Convert to Bearer token
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      prompt, model, images, aspect_ratio, enhance_prompt, enable_upsample
    }),
  });
  
  const data = await response.json();
  res.json(data);  // Return to frontend
});

// Query status
app.get('/api/yunwu/query', async (req, res) => {
  const taskId = req.query.id;
  const apiKey = req.headers['x-api-key'];
  
  const response = await fetch(
    `https://yunwu.ai/v1/video/query?id=${encodeURIComponent(taskId)}`,
    { headers: { 'Authorization': `Bearer ${apiKey}` } }
  );
  
  const data = await response.json();
  res.json(data);
});
```

**Logging Pattern**

Each proxy endpoint uses a consistent logging pattern with unique log IDs [server/index.js:495-624]():

```javascript
const logId = `yunwu-submit-${Date.now()}`;
console.log(`[${logId}] 📤 云雾 API 提交任务:`, { prompt, hasImages, apiKeyPrefix });
console.log(`[${logId}] 📋 发送到云雾 API 的请求体:`, JSON.stringify(requestBody, null, 2));
console.log(`[${logId}] 📥 云雾 API 原始响应:`, { status, responseText, duration });
console.log(`[${logId}] ✅ 云雾 API 成功:`, { taskId, taskStatus, duration });
```

**Error Handling** [server/index.js:589-594]():

```javascript
if (!response.ok) {
  return res.status(response.status).json({
    success: false,
    error: data.message || data.error || data.detail || `API 错误 (${response.status})`,
    details: data
  });
}
```

Sources: [server/index.js:493-1133]()

---

## Video Platform Providers (Non-Sora)

The system also supports other video generation platforms through a separate provider abstraction.

### Luma Dream Machine Provider

Placeholder implementation at [services/videoProviders/lumaProvider.ts:1-63]():

**Supported Features**:
- Text-to-video: Yes
- Image-to-video: Yes
- Max duration: 5 seconds
- Supported ratios: `16:9` only

**Status**: Not yet implemented. Throws `VideoProviderError` with code 501.

### Kling Provider

Similar placeholder pattern for Kling AI integration.

### Veo Provider

Placeholder for Google Veo integration.

Sources: [services/videoProviders/lumaProvider.ts:1-63]()

---

## Integration with Node System

### StoryboardVideoNode Component

The UI component at [components/StoryboardVideoNode.tsx]() implements a 5-stage state machine for video generation:

| Stage | Status | UI Display | User Actions |
|-------|--------|-----------|--------------|
| 1 | `idle` | Empty state with instructions | Click "获取分镜" |
| 2 | `selecting` | Shot selection grid | Select shots, click "生成提示词" |
| 3 | `prompting` | Prompt editor + shot preview | Edit prompt, click "生成视频" |
| 4 | `generating` | Progress indicator | Wait for completion |
| 5 | `completed` | Back to stage 3 (for re-generation) | Adjust and regenerate |

**Stage 2: Shot Selection** [components/StoryboardVideoNode.tsx:77-223]():

Two-column layout:
- Left: Selected shots grid (2 columns)
- Right: All shots list with checkboxes
- Local state tracking: `localSelectedIds` synced with `node.data.selectedShotIds`

**Stage 3: Image Fusion** [components/StoryboardVideoNode.tsx:236-332]():

The `handleImageFusion()` function creates a reference image by:
1. Loading all selected shot images
2. Calculating grid layout (cols = ceil(sqrt(count)))
3. Drawing images in contain mode with borders
4. Converting canvas to base64
5. Uploading to server via `uploadMediaToServer()`

**Stage 4: Progress Tracking** [components/StoryboardVideoNode.tsx:477-521]():

Displays:
- Circular progress indicator (0-100%)
- Status message from `data.statusMessage`
- Step indicators: "提交任务" → "图片融合" → "视频生成"

### Video Child Nodes

Generated videos are displayed in child nodes of type `STORYBOARD_VIDEO_CHILD` [components/StoryboardVideoNode.tsx:609-769]():

- Native HTML5 video player with controls
- Right-click context menu for download
- Error state overlay for failed generations
- Video metadata: duration, currentTime, isPlaying

Sources: [components/StoryboardVideoNode.tsx:1-770]()

---

## Configuration Management

### Model Configuration

The `getSoraModelName()` function at [services/soraModelConfig.ts]() returns provider-specific model identifiers:

| Provider | HD=false | HD=true |
|----------|----------|---------|
| `sutu` | `sora-2` | `sora-2-pro` |
| `yunwu` | `veo3.1-fast` | `veo3.1-fast` |
| `dayuapi` | Model varies | Model varies |
| `kie` | Model varies | Model varies |

### User Configuration Schema

Defined in [services/soraProviders/types.ts:9-13]():

```typescript
interface Sora2UserConfig {
  aspect_ratio: '16:9' | '9:16';
  duration: '10' | '15' | '25';
  hd: boolean;
}
```

**Default Configuration** from [services/soraConfigService.ts]():

```typescript
const DEFAULT_SORA2_CONFIG = {
  aspect_ratio: '16:9',
  duration: '10',
  hd: true
};
```

### API Key Management

API keys are stored in localStorage and injected via request headers:

1. Frontend: Reads API key from localStorage
2. Provider: Passes API key to backend via `X-API-Key` header
3. Backend: Converts to `Authorization: Bearer ${apiKey}` for external API

Sources: [services/soraConfigService.ts](), [services/soraModelConfig.ts](), [services/soraProviders/types.ts:9-13]()

---

## Error Handling and Logging

### SoraAPIError Class

Structured error type at [services/soraProviders/types.ts:104-114]():

```typescript
class SoraAPIError extends Error {
  constructor(
    public provider: SoraProviderType,
    public statusCode: number,
    public message: string,
    public details?: any
  ) {
    super(`[${provider.toUpperCase()} API] ${statusCode}: ${message}`);
  }
}
```

### API Call Logging

The `logAPICall()` wrapper at [services/apiLogger.ts]() records all API interactions:

- API name and timestamp
- Request parameters (sanitized)
- Response status and duration
- Error details (if any)

Example usage [services/soraProviders/sutuProvider.ts:93-155]():

```typescript
return logAPICall(
  'sutuSubmitTask',
  async () => { /* API call logic */ },
  {
    aspectRatio: config.aspect_ratio,
    duration: config.duration,
    hd: config.hd,
    hasReferenceImage: !!params.referenceImageUrl,
    promptLength: params.prompt.length,
  },
  { ...context, platform: this.displayName }
);
```

Sources: [services/apiLogger.ts](), [services/soraProviders/types.ts:104-114](), [services/soraProviders/sutuProvider.ts:93-155]()

---

# Page: Character Generation Pipeline

# Character Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/VideoEditor.tsx
- server/model-config.json
- server/public/index.html
- services/characterActionHandler.ts
- services/characterGenerationManager.ts
- services/geminiService.ts
- services/promptManager.ts
- services/soraPromptBuilder.ts

</details>



This page documents the character generation pipeline, which manages the end-to-end process of creating AI-generated character assets including profiles, expression sheets, and three-view reference images. For AI service integration details, see [Gemini Service](#4.1). For prompt templates, see [Prompt Management System](#4.4).

## Purpose and Scope

The character generation pipeline orchestrates multi-stage character asset creation within CHARACTER_NODE. It manages:
- Character name extraction from scripts
- Profile generation with visual style awareness
- Expression sheet generation (9-grid layout)
- Three-view reference sheet generation
- Task queue management and state persistence
- Generation retry and error recovery

The pipeline supports three visual styles (3D, REAL, ANIME) and differentiates between main characters (detailed profiles) and supporting roles (simplified profiles).

---

## Architecture Overview

The character generation system consists of three primary layers: state management, action handling, and AI service integration. The `CharacterGenerationManager` maintains task queues and generation state, while `characterActionHandler` coordinates user actions and the `PromptManager` provides style-specific templates.

### Character Generation System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        CharacterNode["CHARACTER_NODE<br/>(React Component)"]
        CharacterConfig["characterConfigs<br/>(per-character settings)"]
    end
    
    subgraph "Action Handler Layer"
        ActionHandler["characterActionHandler.ts<br/>handleCharacterAction()"]
        HandleRetry["handleRetry()"]
        HandleGenExpression["handleGenerateExpression()"]
        HandleGenThreeView["handleGenerateThreeView()"]
        HandleDelete["handleDelete()"]
    end
    
    subgraph "State Management Layer"
        GenManager["CharacterGenerationManager<br/>(Singleton)"]
        TaskQueue["Task Queue<br/>QueueItem[]"]
        StateMap["states: Map<br/>characterId → CharacterGenerationState"]
        TaskMap["tasks: Map<br/>taskId → CharacterTask"]
    end
    
    subgraph "Prompt Generation Layer"
        PromptMgr["PromptManager<br/>(promptManager)"]
        ExpressionTemplate["buildExpressionPrompt()"]
        ThreeViewTemplate["buildThreeViewPrompt()"]
        StyleTemplates["3D/REAL/ANIME Templates"]
    end
    
    subgraph "AI Service Layer"
        GeminiService["geminiService.ts"]
        GenProfile["generateCharacterProfile()"]
        GenSupporting["generateSupportingCharacter()"]
        GenImage["generateImageWithFallback()"]
        DetectText["detectTextInImage()"]
    end
    
    subgraph "Storage Layer"
        MediaStorage["uploadMediaToServer()"]
        NodeData["node.data.generatedCharacters"]
    end
    
    CharacterNode --> ActionHandler
    CharacterConfig --> ActionHandler
    
    ActionHandler --> HandleRetry
    ActionHandler --> HandleGenExpression
    ActionHandler --> HandleGenThreeView
    ActionHandler --> HandleDelete
    
    HandleRetry --> GenManager
    HandleGenExpression --> GenManager
    HandleGenThreeView --> GenManager
    HandleDelete --> GenManager
    
    GenManager --> TaskQueue
    GenManager --> StateMap
    GenManager --> TaskMap
    
    HandleRetry --> PromptMgr
    HandleGenExpression --> PromptMgr
    HandleGenThreeView --> PromptMgr
    
    PromptMgr --> ExpressionTemplate
    PromptMgr --> ThreeViewTemplate
    PromptMgr --> StyleTemplates
    
    HandleRetry --> GeminiService
    HandleGenExpression --> GeminiService
    HandleGenThreeView --> GeminiService
    
    GeminiService --> GenProfile
    GeminiService --> GenSupporting
    GeminiService --> GenImage
    GeminiService --> DetectText
    
    GenImage --> MediaStorage
    MediaStorage --> NodeData
    GenManager --> NodeData
```

**Sources:** [services/characterActionHandler.ts:1-66](), [services/characterGenerationManager.ts:79-88](), [services/promptManager.ts:453-484]()

---

## Generation Workflow

The character generation workflow follows a three-stage pipeline: profile generation, expression sheet generation, and three-view generation. Each stage is managed as an independent task with retry capabilities.

### Complete Character Generation Sequence

```mermaid
sequenceDiagram
    participant UI as "CHARACTER_NODE UI"
    participant Handler as "characterActionHandler"
    participant Manager as "CharacterGenerationManager"
    participant Queue as "Task Queue"
    participant Prompt as "PromptManager"
    participant Gemini as "geminiService"
    participant Storage as "mediaStorageService"
    participant NodeData as "node.data"
    
    Note over UI,NodeData: Stage 1: Profile Generation
    UI->>Handler: handleCharacterAction('RETRY', charName)
    Handler->>Handler: getUpstreamContext(node, allNodes)
    Handler->>Handler: getStylePrompt(node, allNodes)
    Handler->>Manager: generateProfile(nodeId, charName, executor)
    Manager->>Manager: createCharacterId(nodeId, charName)
    Manager->>Manager: createTaskId(..., 'PROFILE')
    Manager->>Manager: updateCharacterState({profileStatus: 'GENERATING'})
    Manager->>Queue: enqueueTask(task, executor)
    Queue->>Gemini: generateCharacterProfile(charName, context, stylePrompt)
    Note over Gemini: Executes CHARACTER_PROFILE_INSTRUCTION<br/>or SUPPORTING_CHARACTER_INSTRUCTION
    Gemini-->>Queue: CharacterProfile JSON
    Queue->>Manager: updateTaskStatus(taskId, 'SUCCESS', profile)
    Manager->>NodeData: updateCharacterState({profile, profileStatus: 'SUCCESS'})
    
    Note over UI,NodeData: Stage 2: Expression Sheet Generation
    UI->>Handler: handleCharacterAction('GENERATE_EXPRESSION', charName)
    Handler->>Manager: getCharacterState(nodeId, charName)
    Manager-->>Handler: state with profile
    Handler->>Prompt: buildExpressionPrompt(stylePrompt, profile, undefined, styleType)
    Prompt-->>Handler: {zh: promptZh, en: promptEn}
    Handler->>Manager: generateExpression(nodeId, charName, executor)
    Manager->>Manager: createTaskId(..., 'EXPRESSION')
    Manager->>Manager: updateCharacterState({expressionStatus: 'GENERATING'})
    Manager->>Queue: enqueueTask(task, executor)
    
    loop Text Detection Retry (max 3 attempts)
        Queue->>Gemini: generateImageWithFallback(promptZh, model, [], {aspectRatio: '1:1'})
        Gemini-->>Queue: expressionImage (base64)
        Queue->>Gemini: detectTextInImage(expressionImage)
        Gemini-->>Queue: hasText (boolean)
        alt hasText is true and attempt < 3
            Note over Queue: Retry with enhanced negative prompt
        end
    end
    
    Queue->>Storage: uploadMediaToServer(expressionImage)
    Storage-->>Queue: serverUrl
    Queue->>Manager: updateTaskStatus(taskId, 'SUCCESS', serverUrl)
    Manager->>NodeData: updateCharacterState({expressionSheet: url, expressionStatus: 'SUCCESS'})
    
    Note over UI,NodeData: Stage 3: Three-View Generation
    UI->>Handler: handleCharacterAction('GENERATE_THREE_VIEW', charName)
    Handler->>Manager: getCharacterState(nodeId, charName)
    Manager-->>Handler: state with profile + expressionSheet
    Handler->>Prompt: buildThreeViewPrompt(stylePrompt, profile, undefined, styleType)
    Prompt-->>Handler: {zh: promptZh, en: promptEn}
    Handler->>Manager: generateThreeView(nodeId, charName, executor)
    Manager->>Manager: createTaskId(..., 'THREE_VIEW')
    Manager->>Manager: updateCharacterState({threeViewStatus: 'GENERATING'})
    Manager->>Queue: enqueueTask(task, executor)
    
    loop Text Detection Retry (max 3 attempts)
        Queue->>Gemini: generateImageWithFallback(promptZh, model, [expressionSheet], {aspectRatio: '16:9'})
        Gemini-->>Queue: threeViewImage (base64)
        Queue->>Gemini: detectTextInImage(threeViewImage)
        Gemini-->>Queue: hasText (boolean)
    end
    
    Queue->>Storage: uploadMediaToServer(threeViewImage)
    Storage-->>Queue: serverUrl
    Queue->>Manager: updateTaskStatus(taskId, 'SUCCESS', serverUrl)
    Manager->>NodeData: updateCharacterState({threeViewSheet: url, threeViewStatus: 'SUCCESS'})
```

**Sources:** [services/characterActionHandler.ts:138-215](), [services/characterActionHandler.ts:220-389](), [services/characterActionHandler.ts:394-586](), [services/characterGenerationManager.ts:350-467]()

---

## State Management System

The `CharacterGenerationManager` maintains character generation state using a unique character ID system combining `nodeId` and `characterName`. Each character tracks profile, expression, and three-view generation status independently.

### CharacterGenerationState Structure

| Field | Type | Description |
|-------|------|-------------|
| `characterId` | `string` | Unique ID: `${nodeId}\|${characterName}` |
| `nodeId` | `string` | Parent node identifier |
| `characterName` | `string` | Display name of character |
| `profile` | `CharacterProfile \| null` | Generated profile data |
| `profileStatus` | `TaskStatus` | PENDING \| GENERATING \| SUCCESS \| FAILED |
| `expressionStatus` | `TaskStatus` | Status of expression sheet generation |
| `threeViewStatus` | `TaskStatus` | Status of three-view generation |
| `expressionSheet` | `string?` | Server URL of 9-grid expression image |
| `threeViewSheet` | `string?` | Server URL of three-view reference image |
| `expressionPromptZh` | `string?` | Chinese prompt used for generation |
| `expressionPromptEn` | `string?` | English prompt used for generation |
| `isSaved` | `boolean` | Whether character is saved to library |
| `createdAt` | `number` | Unix timestamp |
| `updatedAt` | `number` | Unix timestamp |

**Sources:** [services/characterGenerationManager.ts:28-69]()

### State Lifecycle

```mermaid
stateDiagram-v2
    [*] --> PENDING: initializeCharacter()
    
    PENDING --> GENERATING_PROFILE: generateProfile()
    GENERATING_PROFILE --> SUCCESS_PROFILE: Profile JSON received
    GENERATING_PROFILE --> FAILED_PROFILE: Error occurred
    FAILED_PROFILE --> GENERATING_PROFILE: Retry
    
    SUCCESS_PROFILE --> GENERATING_EXPRESSION: generateExpression()
    GENERATING_EXPRESSION --> SUCCESS_EXPRESSION: Image uploaded
    GENERATING_EXPRESSION --> FAILED_EXPRESSION: Error occurred
    FAILED_EXPRESSION --> GENERATING_EXPRESSION: Retry
    
    SUCCESS_EXPRESSION --> GENERATING_THREE_VIEW: generateThreeView()
    GENERATING_THREE_VIEW --> SUCCESS_THREE_VIEW: Image uploaded
    GENERATING_THREE_VIEW --> FAILED_THREE_VIEW: Error occurred
    FAILED_THREE_VIEW --> GENERATING_THREE_VIEW: Retry
    
    SUCCESS_THREE_VIEW --> SAVED: saveCharacter()
    
    note right of GENERATING_PROFILE
        Task ID created
        Status: GENERATING
        currentProfileTaskId set
    end note
    
    note right of GENERATING_EXPRESSION
        Uses expressionSheet as reference
        Max 3 retry attempts
        Text detection enabled
    end note
    
    note right of GENERATING_THREE_VIEW
        Uses expressionSheet + profile
        Aspect ratio: 16:9
        Text detection enabled
    end note
```

**Sources:** [services/characterGenerationManager.ts:130-152](), [services/characterGenerationManager.ts:248-347]()

---

## Task Queue and Execution

The character generation manager implements a sequential task queue to prevent race conditions and manage concurrent generation requests. Each task is assigned a unique ID and processed in order.

### Task Queue Processing

```mermaid
graph TB
    subgraph "Task Creation"
        CreateTask["Create CharacterTask<br/>{id, characterId, taskType, status}"]
        CreateTaskId["createTaskId()<br/>nodeId-characterId-taskType-timestamp-random"]
        StoreTask["tasks.set(taskId, task)"]
    end
    
    subgraph "Queue Management"
        EnqueueTask["enqueueTask(task, executor)"]
        QueueItem["QueueItem<br/>{task, executor, onSuccess, onError}"]
        QueueArray["queue: QueueItem[]"]
        ProcessQueue["processQueue()"]
    end
    
    subgraph "Sequential Execution"
        CheckProcessing["isProcessingQueue?"]
        SetProcessing["isProcessingQueue = true"]
        ShiftQueue["queue.shift()"]
        UpdateStatus["updateTaskStatus(taskId, 'GENERATING')"]
        ExecuteTask["await executor()"]
        TaskSuccess["updateTaskStatus('SUCCESS', result)"]
        TaskFailed["updateTaskStatus('FAILED', error)"]
        ClearProcessing["isProcessingQueue = false"]
    end
    
    subgraph "State Updates"
        UpdateCharState["updateCharacterState()"]
        UpdateNodeData["Update node.data.generatedCharacters"]
        DeleteTask["tasks.delete(taskId)"]
    end
    
    CreateTask --> CreateTaskId
    CreateTaskId --> StoreTask
    StoreTask --> EnqueueTask
    
    EnqueueTask --> QueueItem
    QueueItem --> QueueArray
    QueueArray --> ProcessQueue
    
    ProcessQueue --> CheckProcessing
    CheckProcessing -->|false| SetProcessing
    SetProcessing --> ShiftQueue
    ShiftQueue --> UpdateStatus
    UpdateStatus --> ExecuteTask
    
    ExecuteTask -->|Success| TaskSuccess
    ExecuteTask -->|Error| TaskFailed
    
    TaskSuccess --> UpdateCharState
    TaskFailed --> UpdateCharState
    UpdateCharState --> UpdateNodeData
    UpdateNodeData --> DeleteTask
    DeleteTask --> ClearProcessing
    ClearProcessing --> ProcessQueue
```

**Sources:** [services/characterGenerationManager.ts:94-102](), [services/characterGenerationManager.ts:186-245]()

### Task Types and Executors

| TaskType | Executor Function | Input Dependencies | Output |
|----------|------------------|-------------------|--------|
| `PROFILE` | `generateCharacterProfile()` or `generateSupportingCharacter()` | Character name, upstream context, style prompt | `CharacterProfile` JSON |
| `EXPRESSION` | `generateImageWithFallback()` + text detection loop | `profile`, `stylePrompt`, `styleType` | Server URL of 9-grid image |
| `THREE_VIEW` | `generateImageWithFallback()` + text detection loop | `profile`, `expressionSheet`, `stylePrompt` | Server URL of three-view image |

**Sources:** [services/characterActionHandler.ts:170-214](), [services/characterActionHandler.ts:273-389](), [services/characterActionHandler.ts:467-586]()

---

## Prompt Template System

The `PromptManager` provides style-specific prompt templates for expression and three-view generation. Templates adapt to three visual styles: 3D (Xianxia animation), REAL (photorealistic), and ANIME (2D manga).

### Expression Prompt Template Selection

```mermaid
graph LR
    Input["Input:<br/>styleType: '3D' | 'REAL' | 'ANIME'<br/>profile: CharacterProfile"]
    
    GetTemplate["getExpressionPromptTemplate(styleType)"]
    
    Template3D["DEFAULT_3D_EXPRESSION_PROMPT<br/>Xianxia 3D animation character<br/>PBR shading, subsurface scattering<br/>Close-up portrait, 3x3 grid"]
    
    TemplateREAL["DEFAULT_REAL_EXPRESSION_PROMPT<br/>Professional portrait photography<br/>DSLR quality, realistic skin texture<br/>Headshot composition, 3x3 grid"]
    
    TemplateANIME["DEFAULT_ANIME_EXPRESSION_PROMPT<br/>Anime character, 2D anime art<br/>Clean linework, cel shading<br/>Anime portrait, 3x3 grid"]
    
    BuildPrompt["buildExpressionPrompt()<br/>Replace {APPEARANCE}<br/>Add negative prompts"]
    
    Output["Output:<br/>{zh: chinesePrompt, en: englishPrompt}<br/>with style-specific constraints"]
    
    Input --> GetTemplate
    
    GetTemplate -->|styleType === '3D'| Template3D
    GetTemplate -->|styleType === 'REAL'| TemplateREAL
    GetTemplate -->|styleType === 'ANIME'| TemplateANIME
    
    Template3D --> BuildPrompt
    TemplateREAL --> BuildPrompt
    TemplateANIME --> BuildPrompt
    
    BuildPrompt --> Output
```

**Sources:** [services/promptManager.ts:453-516]()

### Style-Specific Constraints

Each visual style includes mandatory keywords and forbidden elements enforced through negative prompts:

**3D Style (Xianxia Animation)**
- **Required:** `high precision 3D modeling`, `PBR shading`, `subsurface scattering`, `flowing fabric clothing`, `individual hair strands`
- **Forbidden:** `2D illustration`, `hand-drawn`, `anime 2D`, `flat shading`, `cel shading`, `overly photorealistic`

**REAL Style (Photorealistic)**
- **Required:** `Professional portrait photography`, `DSLR quality`, `realistic skin texture`, `visible pores`, `natural lighting`
- **Forbidden:** `anime`, `cartoon`, `illustration`, `3d render`, `cgi`, `3d animation`, `painting`

**ANIME Style (2D Manga)**
- **Required:** `Anime character`, `2D anime art`, `clean linework`, `cel shading`, `flat shading`
- **Forbidden:** `photorealistic`, `realistic`, `photo`, `3d`, `cgi`, `hyper-realistic`, `skin texture`

**Sources:** [services/promptManager.ts:27-106](), [services/promptManager.ts:112-191](), [services/promptManager.ts:197-276]()

### Negative Prompt Construction

```mermaid
graph TB
    BaseNegative["Base Negative Prompts:<br/>nsfw, text, watermark, label, signature,<br/>bad anatomy, deformed, low quality,<br/>full body, legs, feet"]
    
    StyleCheck["Check styleType"]
    
    Add3D["Add 3D Exclusions:<br/>2D illustration, hand-drawn,<br/>anime 2D, flat shading,<br/>cel shading, toon shading,<br/>overly photorealistic"]
    
    AddREAL["Add REAL Exclusions:<br/>anime, cartoon, illustration,<br/>3d render, cgi, 3d animation,<br/>painting, drawing"]
    
    AddANIME["Add ANIME Exclusions:<br/>photorealistic, realistic,<br/>photo, 3d, cgi,<br/>live action, hyper-realistic,<br/>skin texture, pores"]
    
    FinalPrompt["Final Prompt:<br/>{zh} + '\\n\\n负面提示词：' + negative<br/>{en} + '\\n\\nNegative Prompt: ' + negative"]
    
    BaseNegative --> StyleCheck
    
    StyleCheck -->|styleType === '3D'| Add3D
    StyleCheck -->|styleType === 'REAL'| AddREAL
    StyleCheck -->|styleType === 'ANIME'| AddANIME
    
    Add3D --> FinalPrompt
    AddREAL --> FinalPrompt
    AddANIME --> FinalPrompt
```

**Sources:** [services/promptManager.ts:493-516](), [services/promptManager.ts:525-549]()

---

## Character Profile Generation

Character profiles are generated using two distinct instruction templates: detailed profiles for main characters and simplified profiles for supporting roles.

### Profile Generation Instructions

```mermaid
graph TB
    subgraph "Input Context"
        CharName["Character Name"]
        ScriptContext["Upstream Script Content<br/>(from SCRIPT_PLANNER/EPISODE)"]
        StyleContext["Visual Style Context<br/>(3D/REAL/ANIME)"]
        RoleType["Character Method<br/>(AI_AUTO vs SUPPORTING_ROLE)"]
    end
    
    subgraph "Profile Generation Path"
        CheckMethod["Check config.method"]
        
        MainPath["Main Character Path"]
        SupportPath["Supporting Role Path"]
        
        MainInstruction["CHARACTER_PROFILE_INSTRUCTION<br/>Fields: name, alias, basicStats,<br/>profession, background, personality,<br/>motivation, values, weakness,<br/>relationships, habits, appearancePrompt"]
        
        SupportInstruction["SUPPORTING_CHARACTER_INSTRUCTION<br/>Fields: name, basicStats,<br/>profession, introduction,<br/>appearancePrompt"]
    end
    
    subgraph "AI Service Call"
        GenProfile["generateCharacterProfile()<br/>or generateSupportingCharacter()"]
        LLMProvider["llmProviderManager.generateContent()"]
        ParseJSON["Parse JSON response"]
    end
    
    subgraph "Output"
        ProfileData["CharacterProfile Object<br/>Stored in manager state"]
    end
    
    CharName --> CheckMethod
    ScriptContext --> CheckMethod
    StyleContext --> CheckMethod
    RoleType --> CheckMethod
    
    CheckMethod -->|AI_AUTO| MainPath
    CheckMethod -->|SUPPORTING_ROLE| SupportPath
    
    MainPath --> MainInstruction
    SupportPath --> SupportInstruction
    
    MainInstruction --> GenProfile
    SupportInstruction --> GenProfile
    
    GenProfile --> LLMProvider
    LLMProvider --> ParseJSON
    ParseJSON --> ProfileData
```

**Sources:** [services/geminiService.ts:275-334](), [services/geminiService.ts:336-387](), [services/characterActionHandler.ts:170-214]()

### CHARACTER_PROFILE_INSTRUCTION Fields

The main character profile instruction generates a comprehensive JSON object with the following structure:

```json
{
  "name": "角色名",
  "alias": "称谓 (同事、家人等)",
  "basicStats": "基础属性 (年龄、性别、身高、身材、发型、特征、着装)",
  "profession": "职业 (含隐藏身份)",
  "background": "生活环境、生理特征、地域标签",
  "personality": "性格 (主性格+次性格)",
  "motivation": "核心动机",
  "values": "价值观",
  "weakness": "恐惧与弱点",
  "relationships": "核心关系及影响",
  "habits": "语言风格、行为习惯、兴趣爱好",
  "appearancePrompt": "用于AI生图的详细英文提示词 (Format: [Visual Style Keywords], [Character Description], [Clothing], [Face], [Lighting]. Ensure it strictly matches the Visual Style Context provided.)"
}
```

The `appearancePrompt` field is critical as it becomes the basis for expression and three-view generation. It must include style-specific keywords matching the visual style context (3D/REAL/ANIME).

**Sources:** [services/geminiService.ts:278-334]()

---

## Text Detection and Retry Logic

Both expression and three-view generation implement automatic text detection to prevent generated images from containing unwanted labels, watermarks, or Chinese/English text overlays.

### Text Detection Flow

```mermaid
graph TB
    StartGen["Start Image Generation<br/>(Expression or Three-View)"]
    
    InitAttempt["attempt = 0<br/>hasText = true<br/>MAX_ATTEMPTS = 3"]
    
    CheckAttempt["attempt < MAX_ATTEMPTS<br/>AND hasText?"]
    
    BuildPrompt["Build Prompt"]
    
    CheckRetry["attempt > 0?"]
    
    EnhancePrompt["Add Enhanced Negative:<br/>'NO TEXT. NO LABELS.<br/>NO LETTERS. NO CHINESE CHARACTERS.<br/>NO ENGLISH TEXT. NO WATERMARKS.<br/>CLEAN IMAGE ONLY.'"]
    
    GenerateImage["generateImageWithFallback(prompt, model, inputImages, options)"]
    
    DetectText["detectTextInImage(generatedImage)"]
    
    DetectInstruction["AI Vision Analysis:<br/>Detect: text labels, info boxes,<br/>watermarks, signatures, Chinese characters<br/>Return: 'YES' or 'NO'"]
    
    UpdateHasText["hasText = detectionResult"]
    
    IncrementAttempt["attempt++"]
    
    CheckFinal["hasText after all attempts?"]
    
    WarnUser["console.warn()<br/>'Still has text after retries'<br/>Return image anyway"]
    
    ReturnImage["Return generated image URL"]
    
    StartGen --> InitAttempt
    InitAttempt --> CheckAttempt
    
    CheckAttempt -->|true| BuildPrompt
    CheckAttempt -->|false| CheckFinal
    
    BuildPrompt --> CheckRetry
    
    CheckRetry -->|true| EnhancePrompt
    CheckRetry -->|false| GenerateImage
    EnhancePrompt --> GenerateImage
    
    GenerateImage --> DetectText
    DetectText --> DetectInstruction
    DetectInstruction --> UpdateHasText
    UpdateHasText --> IncrementAttempt
    IncrementAttempt --> CheckAttempt
    
    CheckFinal -->|true| WarnUser
    CheckFinal -->|false| ReturnImage
    WarnUser --> ReturnImage
```

**Sources:** [services/characterActionHandler.ts:306-350](), [services/characterActionHandler.ts:503-546](), [services/geminiService.ts:226-264]()

### detectTextInImage Implementation

The text detection uses Gemini vision capabilities with a specific instruction prompt:

```
Analyze this image carefully.
Does it contain any of the following visual elements?
1. Text labels (e.g., "Front View", "Side", names, "Fig 1").
2. Info boxes, stats blocks, or character descriptions overlaying the image.
3. Watermarks, signatures, or large logos.
4. Chinese characters or any handwritten notes.

Answer strictly "YES" if any of these are visibly present.
Answer "NO" if the image contains ONLY the character illustration with no overlay text.
```

The function returns `true` if the AI response contains "YES", triggering a retry with enhanced negative prompts.

**Sources:** [services/geminiService.ts:226-264]()

---

## Character Action Types

The `characterActionHandler` supports multiple action types for managing character lifecycle and generation stages.

### Action Type Dispatch

| Action | Handler Function | Description |
|--------|-----------------|-------------|
| `DELETE` | `handleDelete()` | Remove character from manager and node.data |
| `SAVE` | `handleSave()` | Mark character as saved, auto-generate three-view if missing |
| `RETRY` | `handleRetry()` | Regenerate character profile (respects AI_AUTO vs SUPPORTING_ROLE) |
| `GENERATE_EXPRESSION` | `handleGenerateExpression()` | Generate 9-grid expression sheet (requires profile) |
| `GENERATE_THREE_VIEW` | `handleGenerateThreeView()` | Generate three-view reference (requires profile, expression for main characters) |
| `GENERATE_SINGLE` | `handleGenerateSingle()` | Generate profile only (wrapper around RETRY) |
| `GENERATE_ALL` | `handleGenerateAll()` | Auto-execute full pipeline: profile → expression → three-view |

**Sources:** [services/characterActionHandler.ts:25-66]()

### Dependencies Between Actions

```mermaid
graph LR
    Profile["Profile Generation<br/>(RETRY/GENERATE_SINGLE)"]
    
    Expression["Expression Generation<br/>(GENERATE_EXPRESSION)"]
    
    ThreeView["Three-View Generation<br/>(GENERATE_THREE_VIEW)"]
    
    Save["Save to Library<br/>(SAVE)"]
    
    Profile -->|Required| Expression
    Profile -->|Required| ThreeView
    
    Expression -->|Required for Main Characters| ThreeView
    Expression -->|Optional for Supporting Roles| ThreeView
    
    ThreeView -->|Auto-generated if missing| Save
    
    Profile -.->|Direct Path| ThreeView
    
    Note1["Main Characters:<br/>Must have expression sheet<br/>before three-view"]
    
    Note2["Supporting Roles:<br/>Can generate three-view<br/>directly from profile"]
```

**Sources:** [services/characterActionHandler.ts:110-134](), [services/characterActionHandler.ts:442-453]()

---

## Integration with Node Data

The character generation manager synchronizes state with `node.data.generatedCharacters` to ensure UI consistency and persistence across page reloads.

### State Synchronization Flow

```mermaid
sequenceDiagram
    participant Manager as "CharacterGenerationManager"
    participant State as "states: Map<characterId, state>"
    participant Node as "node.data"
    participant UI as "CHARACTER_NODE UI"
    
    Note over Manager,UI: Initialization from node.data
    UI->>Manager: getCharacterState(nodeId, charName)
    Manager->>State: states.get(characterId)
    alt State not found
        Manager->>Node: Read node.data.generatedCharacters
        Node-->>Manager: existingCharacter
        Manager->>Manager: initializeCharacter(nodeId, charName)
        Manager->>Manager: updateCharacterState({profile: existingCharacter})
    end
    Manager-->>UI: CharacterGenerationState
    
    Note over Manager,UI: Generation Updates
    Manager->>Manager: updateCharacterState(nodeId, charName, updates)
    Manager->>Manager: states.set(characterId, newState)
    Manager->>Manager: getCharactersForNode(nodeId)
    Manager->>Manager: stateToProfile(state) for each character
    Manager->>Node: updateNodeUI() → onNodeUpdate(nodeId, {generatedCharacters})
    Node->>UI: Re-render with updated characters
    
    Note over Manager,UI: Merge Strategy (updateNodeUI)
    Manager->>Node: Read existing node.data.generatedCharacters
    Manager->>State: Read manager characters
    Manager->>Manager: mergedMap = new Map()
    
    loop For each existing character
        Manager->>Manager: mergedMap.set(c.name, {...c})
    end
    
    loop For each manager character
        Manager->>Manager: Merge only non-undefined fields
        Manager->>Manager: Preserve existing data
    end
    
    Manager->>Node: onNodeUpdate({generatedCharacters: mergedArray})
```

**Sources:** [services/characterActionHandler.ts:613-661](), [services/characterGenerationManager.ts:579-625]()

### stateToProfile Transformation

The `stateToProfile()` method converts internal `CharacterGenerationState` to `CharacterProfile` for node.data storage:

```typescript
// Only include fields with values (no undefined)
const result: any = {
  id: `${state.nodeId}-${state.characterName}`,
  name: state.characterName,
  status: getOverallStatus(state),
  profileStatus: state.profileStatus,
  expressionStatus: state.expressionStatus,
  threeViewStatus: state.threeViewStatus,
  isGeneratingExpression: state.expressionStatus === 'GENERATING',
  isGeneratingThreeView: state.threeViewStatus === 'GENERATING'
};

// Add profile fields only if they exist
if (state.profile) {
  for (const field of ['alias', 'basicStats', 'profession', ...]) {
    if (state.profile[field] !== undefined && state.profile[field] !== null) {
      result[field] = state.profile[field];
    }
  }
}

// Add generation results only if they exist
if (state.expressionSheet) result.expressionSheet = state.expressionSheet;
if (state.threeViewSheet) result.threeViewSheet = state.threeViewSheet;
```

This ensures that existing node.data fields are not overwritten with `undefined` values during state synchronization.

**Sources:** [services/characterGenerationManager.ts:579-625]()

---

## Error Handling and Recovery

The character generation pipeline implements multi-level error handling with automatic retry capabilities and timeout protection.

### Timeout Protection

Both expression and three-view generation include 5-minute timeout protection:

```mermaid
graph TB
    StartGen["Start Generation"]
    
    SetTimeout["Create timeout promise:<br/>setTimeout(reject, 5min)"]
    
    RacePromise["Promise.race([<br/>  generationPromise,<br/>  timeoutPromise<br/>])"]
    
    CheckResult["Check result"]
    
    Success["Generation succeeded<br/>Clear timeout<br/>Update state: SUCCESS"]
    
    Timeout["Timeout error<br/>Clear timeout<br/>Update state: FAILED"]
    
    APIError["API error<br/>Clear timeout<br/>Update state: FAILED"]
    
    UpdateUI["Update node.data<br/>Clear isGenerating flags<br/>Show error to user"]
    
    StartGen --> SetTimeout
    SetTimeout --> RacePromise
    
    RacePromise --> CheckResult
    
    CheckResult -->|Success| Success
    CheckResult -->|Timeout| Timeout
    CheckResult -->|Error| APIError
    
    Timeout --> UpdateUI
    APIError --> UpdateUI
```

**Sources:** [services/characterActionHandler.ts:274-389](), [services/characterActionHandler.ts:468-586]()

### Error State Management

When a task fails, the manager updates both task status and character state:

```typescript
// Update task status
task.status = 'FAILED';
task.endTime = Date.now();
task.error = error.message;

// Update character state based on task type
switch (task.taskType) {
  case 'PROFILE':
    updateCharacterState(nodeId, characterName, {
      profileStatus: 'FAILED',
      profileError: error?.message,
      currentProfileTaskId: undefined
    });
    break;
  case 'EXPRESSION':
    updateCharacterState(nodeId, characterName, {
      expressionStatus: 'FAILED',
      expressionError: error?.message,
      currentExpressionTaskId: undefined
    });
    break;
  case 'THREE_VIEW':
    updateCharacterState(nodeId, characterName, {
      threeViewStatus: 'FAILED',
      threeViewError: error?.message,
      isGeneratingThreeView: false,
      currentThreeViewTaskId: undefined
    });
    break;
}
```

This ensures UI reflects error state accurately and allows retry operations without stale processing flags.

**Sources:** [services/characterGenerationManager.ts:248-347]()

---

## File Organization

The character generation pipeline spans multiple service files with clear separation of concerns:

| File | Primary Responsibilities | Key Exports |
|------|------------------------|-------------|
| `services/characterGenerationManager.ts` | State management, task queue, lifecycle tracking | `CharacterGenerationManager` class, `characterGenerationManager` singleton |
| `services/characterActionHandler.ts` | Action dispatch, workflow orchestration, upstream context retrieval | `handleCharacterAction()` function |
| `services/promptManager.ts` | Style-specific prompt templates, negative prompt construction | `PromptManager` class, `promptManager` singleton |
| `services/geminiService.ts` | AI API calls, profile generation instructions, text detection | `generateCharacterProfile()`, `generateSupportingCharacter()`, `detectTextInImage()` |
| `services/geminiServiceWithFallback.ts` | Image generation with model fallback | `generateImageWithFallback()` |
| `services/mediaStorageService.ts` | File upload to server/OSS | `uploadMediaToServer()` |

**Sources:** [services/characterGenerationManager.ts:1-5](), [services/characterActionHandler.ts:1-14](), [services/promptManager.ts:1-5](), [services/geminiService.ts:1-13]()

---

# Page: Prompt Management System

# Prompt Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/VideoEditor.tsx
- handlers/useNodeActions.ts
- server/model-config.json
- server/public/index.html
- services/characterActionHandler.ts
- services/characterGenerationManager.ts
- services/geminiService.ts
- services/nodes/storyboardVideoGenerator.service.ts
- services/promptManager.ts
- services/soraPromptBuilder.ts
- services/videoProviders/klingProvider.ts

</details>



The Prompt Management System provides a centralized template-based architecture for generating AI prompts across character design and video generation workflows. It manages style-specific prompt templates (3D/REAL/ANIME), bilingual prompt pairs (Chinese/English), and dynamic prompt construction with placeholder substitution.

For AI service integration details, see [AI Service Integration](#4). For character generation workflows, see [Character Generation Pipeline](#4.3). For video generation workflows, see [Video Generation Services](#4.2).

---

## System Purpose and Scope

The `promptManager` service serves as the single source of truth for all AI generation prompts in the AIYOU platform. It:

- **Maintains style-specific templates** for three visual aesthetics (3D animation, photorealistic, 2D anime)
- **Generates bilingual prompts** (Chinese for user display, English for AI models)
- **Constructs context-aware prompts** by substituting character profiles and scene data into templates
- **Enforces visual consistency** across all generated assets through standardized prompt structures
- **Prevents negative artifacts** by embedding style-specific negative prompts (e.g., "no text", "no watermarks")

Sources: [services/promptManager.ts:1-524]()

---

## Template Architecture

### Template Type Hierarchy

```mermaid
graph TB
    PromptManager["PromptManager Class"]
    
    CharacterTemplates["Character Templates"]
    VideoTemplates["Video Templates"]
    
    ExpressionTemplates["Expression Templates<br/>(9-grid emotion sheets)"]
    ThreeViewTemplates["Three-View Templates<br/>(front/side/back)"]
    
    StoryboardTemplates["Storyboard Templates"]
    CinematicTemplates["Cinematic Templates"]
    SoraTemplates["Sora Templates"]
    
    Style3D["3D Animation Style"]
    StyleREAL["REAL Photorealistic Style"]
    StyleANIME["ANIME 2D Style"]
    
    PromptManager --> CharacterTemplates
    PromptManager --> VideoTemplates
    
    CharacterTemplates --> ExpressionTemplates
    CharacterTemplates --> ThreeViewTemplates
    
    VideoTemplates --> StoryboardTemplates
    VideoTemplates --> CinematicTemplates
    VideoTemplates --> SoraTemplates
    
    ExpressionTemplates --> Style3D
    ExpressionTemplates --> StyleREAL
    ExpressionTemplates --> StyleANIME
    
    ThreeViewTemplates --> Style3D
    ThreeViewTemplates --> StyleREAL
    ThreeViewTemplates --> StyleANIME
```

Sources: [services/promptManager.ts:7-21](), [services/promptManager.ts:450-524]()

### Core Data Structures

```typescript
interface PromptPair {
  zh: string;  // Chinese version (user-facing)
  en: string;  // English version (AI model input)
}

interface CharacterPrompts {
  expressionPrompt: PromptPair;
  threeViewPrompt: PromptPair;
}

interface VideoPrompts {
  storyboardPrompt: PromptPair;
  cinematicPrompt: PromptPair;
  soraPrompt: PromptPair;
}
```

All prompts are stored as **bilingual pairs** to support both Chinese-speaking users and English-optimized AI models. The `PromptManager` class exposes methods that return these pairs with placeholders replaced by actual data.

Sources: [services/promptManager.ts:7-21]()

---

## Visual Style System

### Style Enumeration

The system supports three primary visual styles, each with distinct rendering characteristics:

| Style Code | Display Name | Rendering Technique | Target Aesthetic |
|------------|--------------|---------------------|------------------|
| `3D` | 3D Animation | PBR shading, subsurface scattering | Xianxia semi-realistic 3D |
| `REAL` | Photorealistic | DSLR photography simulation | Live-action cinematic |
| `ANIME` | 2D Anime | Cel shading, clean linework | Japanese 2D animation |

Sources: [services/promptManager.ts:24-276]()

### Style-Specific Prompt Prefixes

Each style has a **visual prefix** that defines the core rendering characteristics:

**3D Style Prefix:**
```
Xianxia 3D animation character, semi-realistic style, 
high precision 3D modeling, PBR shading with soft translucency, 
subsurface scattering, ambient occlusion, delicate and smooth skin texture, 
flowing fabric clothing, individual hair strands, neutral studio lighting
```

**REAL Style Prefix:**
```
Professional portrait photography, photorealistic human, 
cinematic photography, DSLR quality, 85mm lens, sharp focus, 
realistic skin texture, visible pores, natural skin imperfections, 
subsurface scattering, natural lighting, studio portrait lighting
```

**ANIME Style Prefix:**
```
Anime character, anime style, 2D anime art, 
manga illustration style, clean linework, crisp outlines, 
detailed illustration, soft lighting, rim light, vibrant colors, 
cel shading lighting, flat shading
```

Sources: [services/promptManager.ts:27-59](), [services/promptManager.ts:112-144](), [services/promptManager.ts:197-229]()

### Negative Prompt Strategy

Each style includes **forbidden elements** to prevent unwanted artifacts:

**Common Negatives (All Styles):**
- `nsfw, text, watermark, label, signature, bad anatomy, deformed, low quality, writing, letters, logo, interface, ui, username, website, chinese characters`

**3D-Specific Negatives:**
- `2D illustration, hand-drawn, anime 2D, flat shading, cel shading, toon shading, cartoon 2D, overly photorealistic, hyper-realistic skin, photorealistic rendering`

**REAL-Specific Negatives:**
- `anime, cartoon, illustration, 3d render, cgi, 3d animation, painting, drawing`

**ANIME-Specific Negatives:**
- `photorealistic, realistic, photo, 3d, cgi, live action, hyper-realistic, skin texture, pores, realistic shading`

Sources: [services/promptManager.ts:504-513](), [services/promptManager.ts:515-521](), [services/promptManager.ts:523-529]()

---

## Character Prompt Building

### Expression Sheet Generation

The `buildExpressionPrompt()` method constructs prompts for **9-grid emotion sheets** showing different facial expressions (joy, anger, sadness, surprise, fear, disgust, neutral, thinking, tired).

#### Method Signature

```typescript
buildExpressionPrompt(
  stylePrompt: string,           // User-defined style context
  profile: CharacterProfile,     // Character data (appearance, stats)
  customPrompt?: PromptPair,     // Optional custom override
  styleType: '3D' | 'REAL' | 'ANIME' = '3D'
): { zh: string; en: string }
```

Sources: [services/promptManager.ts:492-543]()

#### Placeholder Substitution

The template contains placeholders that are dynamically replaced:

```
{APPEARANCE} → profile.appearance || profile.basicStats
```

**Example Template Structure (3D Style):**
```
3D动漫风格，风格化3D渲染，PBR材质渲染，高精度3D建模，3D动漫美学。

构图：特写肖像，仅头部和肩部，专注于面部表情。

角色面部表情参考表，3×3网格布局，展示9种不同的面部表情（喜悦、愤怒、悲伤、惊讶、恐惧、厌恶、中性、思考、疲惫）。

角色面部描述：{APPEARANCE}

关键约束：
- 仅特写肖像镜头（头部和肩部）
- 无全身、无下半身、无腿部
- 专注于面部特征、表情和头部
- 纯色平背景 - 仅纯色背景（白色、浅灰色或黑色），无图案、无渐变、无环境元素
- 所有9个表情中保持一致的角色设计
- 3×3网格构图
```

Sources: [services/promptManager.ts:27-59]()

#### Constraint Enforcement

Critical constraints prevent common AI generation failures:

- **Portrait-only composition**: "NO full body, NO lower body, NO legs"
- **Solid backgrounds**: "SOLID FLAT BACKGROUND - Plain solid color background ONLY (white, light gray, or black). NO patterns, NO gradients, NO environmental elements"
- **Grid layout**: "3x3 grid composition"
- **Consistency**: "Consistent character design across all 9 expressions"

Sources: [services/promptManager.ts:40-58]()

### Three-View Sheet Generation

The `buildThreeViewPrompt()` method generates prompts for **character reference sheets** showing front, side, and back views in vertical layout.

#### Method Signature

```typescript
buildThreeViewPrompt(
  stylePrompt: string,
  profile: CharacterProfile,
  customPrompt?: PromptPair,
  styleType: '3D' | 'REAL' | 'ANIME' = '3D'
): { zh: string; en: string }
```

Sources: [services/promptManager.ts:545-596]()

#### Placeholder Mapping

```
{APPEARANCE} → profile.appearance || profile.basicStats
{STATS} → profile.basicStats || profile.profession
```

**Example Template Structure (3D Style):**
```
角色三视图生成任务：生成角色三视图参考表（正视图、侧视图、后视图）。

角色描述：{APPEARANCE}
属性：{STATS}

构图：
- 创建垂直布局，包含3个视图：正视图、侧视图（侧面）、后视图
- 全身站立姿势，中性表情
- 纯色平背景
- 每个视图应清晰显示指定角度的角色

关键要求：
1. 一致的角色设计 - 三个视图必须显示相同的角色
2. 无文本、无标签 - 纯图像，无"正视图"或"侧视图"文字标签
3. 正确的解剖结构 - 确保每个视角的正确身体比例和自然姿势
4. 中性表情 - 在所有视图中使用平静、中性的面部表情
5. 清晰对齐 - 正视图、侧视图和后视图应垂直对齐且比例一致

参考图片：使用表情图作为面部和服装细节的视觉参考。
```

Sources: [services/promptManager.ts:61-106]()

#### Reference Image Handling

The three-view prompt explicitly instructs the AI to use the **expression sheet as visual reference**:
```
REFERENCE IMAGE: Use the expression sheet as visual reference for face and clothing details.
```

This ensures consistency between the 9-grid emotions and the full-body views.

Sources: [services/promptManager.ts:105]()

---

## Video Prompt Building

### Video Template Types

The system provides three video prompt templates optimized for different use cases:

```mermaid
graph LR
    StoryboardPrompt["Storyboard Video Prompt<br/>buildStoryboardVideoPrompt()"]
    CinematicPrompt["Cinematic Video Prompt<br/>buildCinematicVideoPrompt()"]
    SoraPrompt["Sora Video Prompt<br/>buildSoraVideoPrompt()"]
    
    StoryboardPrompt --> SplitShots["Split Storyboard Shots<br/>SplitStoryboardShot[]"]
    CinematicPrompt --> CinemaParams["Cinematography Parameters<br/>lighting/color/camera"]
    SoraPrompt --> SoraStoryMode["Sora Story Mode Format<br/>Shot-by-shot structure"]
    
    SplitShots --> Placeholders1["{SCENE_DESCRIPTION}<br/>{CAMERA_MOVEMENT}<br/>{VISUAL_STYLE}<br/>{CHARACTERS}<br/>{DURATION}"]
    CinemaParams --> Placeholders2["{SCENE}<br/>{LIGHTING}<br/>{COLOR_GRADE}<br/>{CAMERA_WORK}<br/>{SHOT_SIZE}"]
    SoraStoryMode --> Placeholders3["{SCENE}<br/>{VISUAL_DETAILS}<br/>{CAMERA_MOVEMENT}<br/>{ENVIRONMENT}<br/>{CHARACTERS_AND_ACTIONS}"]
```

Sources: [services/promptManager.ts:278-447]()

### Storyboard Video Prompt

Used for **simple shot-to-video conversion** from storyboard images:

```typescript
buildStoryboardVideoPrompt(
  shots: SplitStoryboardShot[],
  visualStyle: string,
  options?: any
): PromptPair
```

**Template Placeholders:**
- `{SCENE_DESCRIPTION}`: Combined visual descriptions from all shots
- `{CAMERA_MOVEMENT}`: Aggregated camera movements (pan, zoom, tracking)
- `{VISUAL_STYLE}`: Style prompt (3D/REAL/ANIME prefix)
- `{CHARACTERS}`: Character names and descriptions
- `{DURATION}`: Total video duration in seconds

Sources: [services/promptManager.ts:598-658]()

### Cinematic Video Prompt

Generates **professional-grade cinematic prompts** with detailed cinematography parameters:

**Key Parameters:**
- **Lighting**: Natural, studio, golden hour, rim light
- **Color Grade**: Film-style color timing (e.g., "teal and orange", "desaturated")
- **Camera Work**: Dolly, crane, steadicam, handheld
- **Shot Size**: Wide, medium, close-up, extreme close-up

**Technical Requirements Enforced:**
- 4K resolution, movie-grade quality
- Professional color grading
- Smooth camera movement
- High Dynamic Range (HDR) quality
- 24fps or 30fps frame rate
- No shaking, no flickering

Sources: [services/promptManager.ts:660-713]()

### Sora Video Prompt

Optimized for **OpenAI Sora** and similar high-quality video models:

**Template Structure:**
```
AI视频生成提示词，适用于Sora等高质量视频生成模型。

场景描述：{SCENE}

详细视觉要求：
{VISUAL_DETAILS}

镜头语言：
- 运镜方式：{CAMERA_MOVEMENT}
- 景别：{SHOT_SIZE}
- 拍摄角度：{ANGLE}
- 镜头语言：{LANGUAGE_OF_LENS}

环境与氛围：
- 场景设定：{ENVIRONMENT}
- 灯光：{LIGHTING}
- 色调：{MOOD}
- 氛围感：{ATMOSPHERE}

人物与动作：
{CHARACTERS_AND_ACTIONS}

技术规范：
- 视频比例：{ASPECT_RATIO}
- 视频时长：{DURATION}
- 画质质量：{QUALITY}

质量要求：
- 高度连贯的时序一致性
- 物理准确的运动和互动
- 稳定的画面质量，无闪烁或突变
- 自然的过渡和流畅的动作
- 符合现实世界的物理规律
```

Sources: [services/promptManager.ts:715-777]()

---

## Integration with Character Generation

### Character Action Handler Integration

The `characterActionHandler` service consumes `promptManager` to generate character assets:

```mermaid
sequenceDiagram
    participant Handler as characterActionHandler
    participant Manager as promptManager
    participant Gemini as geminiService
    participant Upload as mediaStorageService
    
    Handler->>Manager: buildExpressionPrompt(stylePrompt, profile, styleType)
    Manager-->>Handler: { zh: "...", en: "..." }
    
    Handler->>Gemini: generateImageWithFallback(promptPair.zh, model, ...)
    Gemini-->>Handler: base64Image
    
    Handler->>Handler: detectTextInImage(base64Image)
    
    alt Text Detected
        Handler->>Handler: Retry with enhanced negative prompt
        Handler->>Gemini: generateImageWithFallback(prompt + "NO TEXT", ...)
    end
    
    Handler->>Upload: uploadMediaToServer(base64Image)
    Upload-->>Handler: serverUrl
    
    Handler->>Manager: updateCharacterState(expressionSheet: serverUrl)
```

Sources: [services/characterActionHandler.ts:219-389]()

#### Expression Generation Workflow

Located in `handleGenerateExpression()`:

1. **Retrieve or Initialize State**: Get character state from `characterGenerationManager`
2. **Build Prompt**: Call `promptManager.buildExpressionPrompt(stylePrompt, profile, customPrompt, styleType)`
3. **Store Prompts**: Save both Chinese and English versions to state
4. **Generate Image**: Use `generateImageWithFallback()` with the Chinese prompt
5. **Text Detection Loop**: Check for unwanted text overlays
   - If text detected, retry with enhanced negative prompt: `prompt + " NO TEXT. NO LABELS. NO LETTERS..."`
   - Maximum 3 attempts
6. **Upload**: Upload to media server via `uploadMediaToServer()`
7. **Update State**: Store the final URL in character state

Sources: [services/characterActionHandler.ts:218-389]()

#### Three-View Generation Workflow

Located in `handleGenerateThreeView()`:

1. **Verify Prerequisites**: Check if expression sheet exists (required for reference)
2. **Build Prompt**: Call `promptManager.buildThreeViewPrompt(stylePrompt, profile, customPrompt, styleType)`
3. **Reference Image**: Pass expression sheet URL as `inputImages` parameter
4. **Generate with Retry**: Same text detection loop as expression generation
5. **Upload and Store**: Upload to server and update character state

Sources: [services/characterActionHandler.ts:391-586]()

---

## Integration with Video Generation

### Storyboard Video Generator Node

The `storyboardVideoGenerator.service.ts` uses `promptManager` in its prompt generation phase:

```typescript
// From storyboardVideoGenerator.service.ts
private async generatePrompt(node: AppNode, context: NodeExecutionContext) {
  const data = node.data as StoryboardVideoGeneratorData;
  const selectedShots = data.availableShots.filter(s => 
    data.selectedShotIds.includes(s.id)
  );
  
  // Get upstream style context
  const { style: styleType, genre, setting } = this.getUpstreamStyleContext(node, context);
  const stylePrompt = this.getVisualStylePrompt(styleType);
  
  // Call promptManager via promptBuilderFactory
  const builder = promptBuilderFactory.getByNodeType(NodeType.STORYBOARD_VIDEO_GENERATOR);
  const prompt = await builder.build(selectedShots, {
    visualStyle: stylePrompt,
    context: `类型：${genre}，背景：${setting}`,
    preserveDialogue: true
  });
  
  // Store prompt in node data
  this.updateNodeData(node.id, {
    ...data,
    generatedPrompt: prompt,
    status: 'prompting' as const,
  }, context);
}
```

Sources: [services/nodes/storyboardVideoGenerator.service.ts:110-172]()

### Prompt Builder Factory Pattern

The system uses a **factory pattern** to decouple prompt building from node execution:

```mermaid
graph TB
    PromptBuilderFactory["promptBuilderFactory"]
    
    GenericBuilder["GenericPromptBuilder"]
    SoraBuilder["SoraPromptBuilder"]
    
    PromptBuilderFactory -->|"getByNodeType(nodeType)"| GenericBuilder
    PromptBuilderFactory -->|"getByNodeType('SORA_VIDEO_GENERATOR')"| SoraBuilder
    
    GenericBuilder -->|"build(shots, options)"| PromptManager["promptManager.buildStoryboardVideoPrompt()"]
    SoraBuilder -->|"build(shots, options)"| SoraPromptLogic["Sora-specific formatting<br/>Black screen transitions"]
    
    PromptManager --> FinalPrompt["Final Video Prompt<br/>(zh + en pair)"]
    SoraPromptLogic --> SoraFormat["Sora Story Mode Format<br/>(Shot 1:, duration:, Scene:)"]
```

The factory allows different node types to use specialized prompt builders while maintaining a consistent interface.

Sources: [services/soraPromptBuilder.ts:14-43]()

---

## Prompt Construction Process

### Expression Prompt Flow

```mermaid
flowchart TD
    Start["Start: buildExpressionPrompt()"]
    
    GetTemplate["Get style-specific template<br/>getExpressionPromptTemplate(styleType)"]
    
    CheckCustom{"Custom prompt<br/>provided?"}
    
    UseCustom["Use customPrompt"]
    UseTemplate["Use default template<br/>(3D/REAL/ANIME)"]
    
    ExtractData["Extract character data<br/>appearance = profile.appearance || profile.basicStats"]
    
    ReplaceZh["Replace placeholders in zh template<br/>{APPEARANCE} → appearance"]
    ReplaceEn["Replace placeholders in en template<br/>{APPEARANCE} → appearance"]
    
    AddNegatives["Add style-specific negative prompts<br/>negativePrompt based on styleType"]
    
    Return["Return { zh: string, en: string }"]
    
    Start --> GetTemplate
    GetTemplate --> CheckCustom
    
    CheckCustom -->|Yes| UseCustom
    CheckCustom -->|No| UseTemplate
    
    UseCustom --> ExtractData
    UseTemplate --> ExtractData
    
    ExtractData --> ReplaceZh
    ExtractData --> ReplaceEn
    
    ReplaceZh --> AddNegatives
    ReplaceEn --> AddNegatives
    
    AddNegatives --> Return
```

Sources: [services/promptManager.ts:492-543]()

### Video Prompt Flow

```mermaid
flowchart TD
    Start["Start: buildStoryboardVideoPrompt()"]
    
    ValidateShots["Validate shots array<br/>(must not be empty)"]
    
    ExtractData["Extract shot data:<br/>- visualDescription<br/>- cameraMovement<br/>- characters<br/>- duration"]
    
    BuildScene["Build scene description<br/>Combine all shot descriptions"]
    
    BuildCamera["Build camera movement summary<br/>Aggregate movements (pan, zoom, etc.)"]
    
    BuildCharacters["Build character list<br/>Extract unique character names"]
    
    CalcDuration["Calculate total duration<br/>sum(shot.duration)"]
    
    GetTemplate["Get template based on prompt type<br/>(Storyboard/Cinematic/Sora)"]
    
    ReplaceZh["Replace placeholders in zh:<br/>{SCENE_DESCRIPTION}<br/>{CAMERA_MOVEMENT}<br/>{VISUAL_STYLE}<br/>{CHARACTERS}<br/>{DURATION}"]
    
    ReplaceEn["Replace placeholders in en:<br/>Same replacements"]
    
    AddOptions["Add optional parameters<br/>(aspect ratio, quality, etc.)"]
    
    Return["Return { zh: string, en: string }"]
    
    Start --> ValidateShots
    ValidateShots --> ExtractData
    
    ExtractData --> BuildScene
    ExtractData --> BuildCamera
    ExtractData --> BuildCharacters
    ExtractData --> CalcDuration
    
    BuildScene --> GetTemplate
    BuildCamera --> GetTemplate
    BuildCharacters --> GetTemplate
    CalcDuration --> GetTemplate
    
    GetTemplate --> ReplaceZh
    GetTemplate --> ReplaceEn
    
    ReplaceZh --> AddOptions
    ReplaceEn --> AddOptions
    
    AddOptions --> Return
```

Sources: [services/promptManager.ts:598-713]()

---

## Usage Examples

### Character Expression Generation

```typescript
// From characterActionHandler.ts
const stylePrompt = getStylePrompt(node, allNodes);
const { style: styleType } = getUpstreamStyleContextFromNode(node, allNodes);

// Generate bilingual expression prompt
const expressionPromptPair = promptManager.buildExpressionPrompt(
  stylePrompt,
  state.profile,
  customPrompt,  // Optional override
  styleType      // '3D' | 'REAL' | 'ANIME'
);

// Store for future reference
characterGenerationManager.updateCharacterState(nodeId, charName, {
  expressionPromptZh: expressionPromptPair.zh,
  expressionPromptEn: expressionPromptPair.en
});

// Generate image using Chinese prompt
const exprImages = await generateImageWithFallback(
  expressionPromptPair.zh,
  initialModel,
  [],
  { aspectRatio: '1:1', count: 1 }
);
```

Sources: [services/characterActionHandler.ts:283-329]()

### Video Prompt Generation

```typescript
// From storyboardVideoGenerator.service.ts
const builder = promptBuilderFactory.getByNodeType(NodeType.STORYBOARD_VIDEO_GENERATOR);

const prompt = await builder.build(selectedShots, {
  visualStyle: stylePrompt,         // "3D animation character, ..."
  context: `类型：${genre}，背景：${setting}`,
  preserveDialogue: true            // Keep original dialogue without translation
});

// Prompt is now ready for video generation API
const result = await generateVideoFromStoryboard(
  platformCode,
  model,
  prompt,  // Generated prompt
  referenceImageUrl,
  modelConfig
);
```

Sources: [services/nodes/storyboardVideoGenerator.service.ts:136-141]()

---

## Style Consistency Enforcement

### Visual Style Propagation

The system ensures **visual consistency** across all generated assets by propagating style context through the node graph:

```mermaid
graph TB
    ScriptPlanner["SCRIPT_PLANNER Node<br/>scriptVisualStyle: '3D'<br/>scriptGenre: 'Fantasy'<br/>scriptSetting: 'Ancient China'"]
    
    ScriptEpisode["SCRIPT_EPISODE Node<br/>(inherits style from planner)"]
    
    CharacterNode["CHARACTER_NODE<br/>Uses style for expressions<br/>and three-view generation"]
    
    StoryboardSplitter["STORYBOARD_SPLITTER<br/>Uses style for shot descriptions"]
    
    VideoGenerator["STORYBOARD_VIDEO_GENERATOR<br/>Uses style for video prompts"]
    
    ScriptPlanner --> ScriptEpisode
    ScriptEpisode --> CharacterNode
    ScriptEpisode --> StoryboardSplitter
    StoryboardSplitter --> VideoGenerator
    
    CharacterNode -.->|"getUpstreamStyleContext()"| StyleContext["Visual Style Context<br/>{ style: '3D', genre: 'Fantasy', setting: 'Ancient China' }"]
    VideoGenerator -.->|"getUpstreamStyleContext()"| StyleContext
    
    StyleContext --> PromptManager["promptManager<br/>Applies 3D-specific templates"]
```

Sources: [handlers/useNodeActions.ts:114-172](), [services/nodes/storyboardVideoGenerator.service.ts:398-449]()

### Upstream Style Context Resolution

The `getUpstreamStyleContext()` helper recursively searches the node graph to find the originating `SCRIPT_PLANNER` or `SCRIPT_EPISODE` node:

```typescript
// Recursive search for style context
const findPlannerRecursive = (currentNode: AppNode, visited = new Set<string>()) => {
  if (visited.has(currentNode.id)) return undefined;
  visited.add(currentNode.id);
  
  // Check if current node contains style data
  if (currentNode.type === NodeType.SCRIPT_PLANNER || 
      currentNode.type === NodeType.SCRIPT_EPISODE) {
    return currentNode;
  }
  
  // Recursively search upstream connections
  const connections = context.connections.filter(c => c.to === currentNode.id);
  for (const conn of connections) {
    const upstream = context.nodes.find(n => n.id === conn.from);
    if (upstream) {
      const found = findPlannerRecursive(upstream, visited);
      if (found) return found;
    }
  }
  
  return undefined;
};

const plannerNode = findPlannerRecursive(currentNode);
if (plannerNode) {
  style = plannerNode.data.scriptVisualStyle;
  genre = plannerNode.data.scriptGenre;
  setting = plannerNode.data.scriptSetting;
}
```

This ensures that all downstream nodes (characters, storyboards, videos) use the **same visual style** defined at the project level.

Sources: [handlers/useNodeActions.ts:114-172](), [services/nodes/storyboardVideoGenerator.service.ts:398-449]()

---

## Error Prevention Mechanisms

### Text Overlay Detection and Retry

The character generation workflow includes **automatic text detection** to prevent unwanted labels or watermarks:

```typescript
// Text detection loop with retry
let hasText = true;
let attempt = 0;
const MAX_ATTEMPTS = 3;

while (hasText && attempt < MAX_ATTEMPTS) {
  let currentPrompt = expressionPromptPair.zh;
  
  if (attempt > 0) {
    // Enhance negative prompt on retry
    currentPrompt = currentPrompt + 
      " NO TEXT. NO LABELS. NO LETTERS. NO CHINESE CHARACTERS. " +
      "NO ENGLISH TEXT. NO WATERMARKS. CLEAN IMAGE ONLY.";
  }
  
  const images = await generateImageWithFallback(currentPrompt, model, [], options);
  
  if (images.length > 0) {
    hasText = await detectTextInImage(images[0]);
    if (!hasText) break;  // Success
  }
  
  attempt++;
}
```

If text is still detected after 3 attempts, the image is returned with a warning, but the generation does not fail completely.

Sources: [services/characterActionHandler.ts:306-347]()

### Negative Prompt Injection

The `buildExpressionPrompt()` and `buildThreeViewPrompt()` methods automatically inject **style-specific negative prompts** to prevent cross-contamination:

**Example: 3D Style Negatives**
```
NEGATIVE PROMPTS (forbidden):
- 2D illustration, hand-drawn, anime 2D
- flat shading, cel shading, toon shading
- cartoon 2D, paper cutout
- overly photorealistic, hyper-realistic skin
- photorealistic rendering
```

**Example: REAL Style Negatives**
```
NEGATIVE PROMPTS (forbidden):
- anime, cartoon, illustration
- 3d render, cgi, 3d animation
- painting, drawing
- bad anatomy, deformed
```

This prevents the AI from mixing visual styles (e.g., generating anime-style characters when REAL style is selected).

Sources: [services/promptManager.ts:504-529]()

---

## Summary

The Prompt Management System provides:

1. **Centralized Template Repository**: All prompts defined in a single service
2. **Style-Aware Generation**: Automatic adaptation to 3D/REAL/ANIME aesthetics
3. **Bilingual Support**: Chinese user interface, English AI optimization
4. **Placeholder Substitution**: Dynamic insertion of character/scene data
5. **Quality Enforcement**: Negative prompts and constraint specifications
6. **Integration Points**: Used by `characterActionHandler`, `storyboardVideoGenerator`, and `soraPromptBuilder`

The system ensures **visual consistency** across the entire content generation pipeline by propagating style context from the initial `SCRIPT_PLANNER` node through all downstream character and video generation nodes.

Sources: [services/promptManager.ts:1-777](), [services/characterActionHandler.ts:1-663](), [services/nodes/storyboardVideoGenerator.service.ts:1-470]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Node.tsx
- components/nodes/BottomPanel.tsx
- components/nodes/MediaContent.tsx
- components/nodes/index.tsx
- services/llmProviders/geminiProvider.ts

</details>



This document provides an overview of the React-based user interface layer in AIYOU, covering the component hierarchy, lazy loading strategy for performance, and the major UI subsystems that enable node-based workflow editing.

For detailed information about specific UI subsystems, see:
- Canvas and node rendering system: [5.1](#5.1)
- Sidebar panels and controls: [5.2](#5.2)
- Specialized content editors: [5.3](#5.3)
- Welcome screen and visual effects: [5.4](#5.4)

For state management patterns used by these components, see [State Management](#2.2).

---

## Component Hierarchy and Architecture

The UI system follows a hierarchical architecture with `App` as the root orchestrator that manages global state and coordinates between subsystems.

```mermaid
graph TB
    App["App Component<br/>(App.tsx)"]
    
    subgraph "Core Canvas Layer"
        WelcomeScreen["WelcomeScreen<br/>(lazy loaded)"]
        CanvasView["Canvas View<br/>(main workspace)"]
        ConnectionLayer["MemoizedConnectionLayer<br/>(connection rendering)"]
        ContextMenus["CanvasContextMenu<br/>(right-click actions)"]
    end
    
    subgraph "Node Rendering System"
        NodeComponent["Node Component<br/>(components/nodes/index.tsx)"]
        MediaContent["MediaContent<br/>(MediaContent.tsx)"]
        BottomPanel["BottomPanel<br/>(BottomPanel.tsx)"]
        NodeInfoTooltip["NodeInfoTooltip<br/>(node metadata)"]
    end
    
    subgraph "Lazy Loaded Editors"
        VideoEditor["VideoEditor<br/>(lazy)"]
        ImageCropper["ImageCropper<br/>(lazy)"]
        SketchEditor["SketchEditor<br/>(lazy)"]
        SonicStudio["SonicStudio<br/>(lazy)"]
        CharacterLibrary["CharacterLibrary<br/>(lazy)"]
        CharacterDetailModal["CharacterDetailModal<br/>(lazy)"]
    end
    
    subgraph "Lazy Loaded Panels"
        AssistantPanel["AssistantPanel<br/>(lazy)"]
        SmartSequenceDock["SmartSequenceDock<br/>(lazy)"]
        SettingsPanel["SettingsPanel<br/>(lazy)"]
        DebugPanel["DebugPanel<br/>(lazy)"]
    end
    
    subgraph "Dock System"
        SidebarDock["SidebarDock<br/>(add/history/workflows)"]
    end
    
    subgraph "Shared Components"
        ExpandedView["ExpandedView<br/>(fullscreen media)"]
        ApiKeyPrompt["ApiKeyPrompt<br/>(API key config)"]
        ModelFallbackNotification["ModelFallbackNotification"]
        NotificationToast["NotificationToast"]
    end
    
    App --> WelcomeScreen
    App --> CanvasView
    App --> ConnectionLayer
    App --> ContextMenus
    App --> SidebarDock
    App --> VideoEditor
    App --> ImageCropper
    App --> SketchEditor
    App --> SonicStudio
    App --> CharacterLibrary
    App --> CharacterDetailModal
    App --> AssistantPanel
    App --> SmartSequenceDock
    App --> SettingsPanel
    App --> DebugPanel
    App --> ExpandedView
    App --> ApiKeyPrompt
    App --> ModelFallbackNotification
    App --> NotificationToast
    
    CanvasView --> NodeComponent
    NodeComponent --> MediaContent
    NodeComponent --> BottomPanel
    NodeComponent --> NodeInfoTooltip
```

**Sources:** [App.tsx:46-56](), [App.tsx:96-97](), [components/nodes/index.tsx:1-749]()

---

## Lazy Loading Strategy

AIYOU implements aggressive code splitting to minimize initial bundle size. Large editor components are lazy loaded only when needed, reducing the first paint time significantly.

### Lazy Loaded Components

| Component | File | Load Trigger | Typical Size Impact |
|-----------|------|--------------|---------------------|
| `VideoEditor` | components/VideoEditor | User opens video editing UI | Large (~50KB+) |
| `ImageCropper` | components/ImageCropper | User crops image/frame | Medium (~20KB) |
| `SketchEditor` | components/SketchEditor | User opens sketch editor | Large (~40KB+) |
| `SonicStudio` | components/SonicStudio | User opens audio studio | Large (~30KB+) |
| `CharacterLibrary` | components/CharacterLibrary | User opens character library | Medium (~25KB) |
| `CharacterDetailModal` | components/CharacterDetailModal | User views character details | Small (~10KB) |
| `AssistantPanel` | components/AssistantPanel | User opens AI assistant | Medium (~20KB) |
| `SmartSequenceDock` | components/SmartSequenceDock | User opens smart sequence | Medium (~15KB) |
| `SettingsPanel` | components/SettingsPanel | User opens settings | Medium (~20KB) |
| `DebugPanel` | components/DebugPanel | User opens debug panel | Small (~10KB) |

### Implementation Pattern

All lazy loaded components follow the same pattern:

```typescript
// Lazy import with named export extraction
const VideoEditor = lazy(() => 
  import('./components/VideoEditor').then(m => ({ default: m.VideoEditor }))
);

// Usage wrapped in Suspense boundary
<Suspense fallback={<div>Loading...</div>}>
  {isVideoEditorOpen && <VideoEditor {...props} />}
</Suspense>
```

The `Suspense` wrapper provides loading states while the component bundle is fetched. The double-arrow function pattern ensures named exports are converted to default exports for the `lazy()` API.

**Sources:** [App.tsx:46-56](), [App.tsx:18-19]()

---

## Node Component Architecture

The `Node` component is the core visual element, representing individual operations in the workflow graph. It uses a highly optimized rendering pipeline with custom memoization.

```mermaid
graph TB
    subgraph "Node Component Structure"
        NodeComponent["NodeComponent<br/>(index.tsx)"]
        arePropsEqual["arePropsEqual()<br/>(custom memo comparator)"]
        
        subgraph "Internal State"
            LocalState["Local State Hooks<br/>• isActionProcessing<br/>• isUploading<br/>• videoBlobUrl<br/>• isHovered<br/>• editingShot"]
            Refs["Refs<br/>• mediaRef<br/>• isHoveringRef<br/>• closeTimeoutRef<br/>• actionProcessingTimerRef"]
        end
        
        subgraph "Render Pipeline"
            TitleBar["renderTitleBar()<br/>(node header)"]
            HoverToolbar["renderHoverToolbar()<br/>(action buttons)"]
            MediaContentRender["MediaContent Component<br/>(content area)"]
            BottomPanelRender["BottomPanel Component<br/>(controls)"]
            Ports["Input/Output Ports<br/>(connection points)"]
            ResizeHandle["Resize Handle<br/>(bottom-right corner)"]
        end
    end
    
    NodeComponent --> LocalState
    NodeComponent --> Refs
    NodeComponent --> arePropsEqual
    
    NodeComponent --> TitleBar
    NodeComponent --> HoverToolbar
    NodeComponent --> MediaContentRender
    NodeComponent --> BottomPanelRender
    NodeComponent --> Ports
    NodeComponent --> ResizeHandle
    
    MediaContentRender --> MediaContentModule["MediaContent.tsx<br/>(18 node type handlers)"]
    BottomPanelRender --> BottomPanelModule["BottomPanel.tsx<br/>(node-specific configs)"]
```

### Node Memoization Strategy

The `Node` component uses `React.memo()` with a custom `arePropsEqual` function that implements intelligent diffing to avoid unnecessary re-renders:

**Critical Data Keys Checked:**
- Content data: `prompt`, `image`, `videoUri`, `audioUri`, `analysis`
- Script data: `scriptOutline`, `generatedEpisodes`, `episodeStoryboard`
- Storyboard data: `storyboardShots`, `storyboardGridImages`
- Character data: `extractedCharacterNames`, `generatedCharacters`
- Task data: `taskGroups`, `status`, `progress`, `error`
- Configuration: `model`, `aspectRatio`, `resolution`, `count`

The comparator performs shallow equality checks on these specific fields rather than deep-comparing the entire `node.data` object, improving performance by 60-80% in typical usage.

**Sources:** [components/nodes/index.tsx:68-166](), [components/nodes/index.tsx:91-106]()

---

## MediaContent Rendering System

The `MediaContent` component implements node-type-specific content rendering. It's extracted from the main `Node` component to improve modularity.

```mermaid
graph LR
    subgraph "Node Type Routing"
        MediaContent["MediaContent Component"]
        
        TypeSwitch{"node.type"}
        
        PromptInputView["PROMPT_INPUT<br/>Text editor or<br/>storyboard viewer"]
        ScriptPlannerView["SCRIPT_PLANNER<br/>Script outline display"]
        ScriptEpisodeView["SCRIPT_EPISODE<br/>Episode viewer"]
        StoryboardImageView["STORYBOARD_IMAGE<br/>Grid image + shots"]
        CharacterNodeView["CHARACTER_NODE<br/>Character profiles"]
        SoraVideoView["SORA_VIDEO_GENERATOR<br/>Task group manager"]
        SoraChildView["SORA_VIDEO_CHILD<br/>Video result player"]
        StoryboardVideoView["STORYBOARD_VIDEO_GENERATOR<br/>Custom node component"]
        DefaultView["Other Types<br/>Media display"]
    end
    
    MediaContent --> TypeSwitch
    TypeSwitch --> PromptInputView
    TypeSwitch --> ScriptPlannerView
    TypeSwitch --> ScriptEpisodeView
    TypeSwitch --> StoryboardImageView
    TypeSwitch --> CharacterNodeView
    TypeSwitch --> SoraVideoView
    TypeSwitch --> SoraChildView
    TypeSwitch --> StoryboardVideoView
    TypeSwitch --> DefaultView
```

### Node Type Handlers

Each node type has a dedicated rendering branch within `MediaContent`:

| Node Type | Lines | Key Features |
|-----------|-------|--------------|
| `PROMPT_INPUT` | [81-425]() | Text editor with storyboard shot viewer, edit modal for detailed shot parameters |
| `SCRIPT_PLANNER` | [427-462]() | Markdown outline display, expandable view toggle |
| `SCRIPT_EPISODE` | [465-482]() | Episode viewer with chapter selection |
| `STORYBOARD_IMAGE` | [483-803]() | Grid image pagination, shot editing, preview/edit modes |
| `CHARACTER_NODE` | (in MediaContent) | Character profile cards, expression/3-view sheets |
| `SORA_VIDEO_GENERATOR` | [56-67]() | Delegates to `StoryboardVideoNode` component |
| `SORA_VIDEO_CHILD` | [69-79]() | Delegates to `StoryboardVideoChildNode` component |

**Sources:** [components/nodes/MediaContent.tsx:32-803](), [components/nodes/MediaContent.tsx:56-79]()

---

## BottomPanel Configuration System

The `BottomPanel` component renders node-type-specific control panels that appear below nodes when hovered or selected.

```mermaid
graph TB
    subgraph "Bottom Panel Logic"
        BottomPanel["BottomPanel Component"]
        
        VisibilityCheck{"Panel Visibility"}
        AlwaysOpen["Always Open Nodes<br/>• STORYBOARD_VIDEO_GENERATOR<br/>  (status=prompting)<br/>• SORA_VIDEO_GENERATOR<br/>  (has taskGroups)<br/>• PROMPT_INPUT<br/>  (non-episode child)"]
        HoverOpen["Hover/Focus Nodes<br/>All other types"]
        
        TypeRouter{"node.type"}
        
        DramaAnalyzerPanel["DRAMA_ANALYZER<br/>Drama name input +<br/>field extraction"]
        StylePresetPanel["STYLE_PRESET<br/>Style type selector +<br/>user input"]
        SoraVideoPanel["SORA_VIDEO_GENERATOR<br/>Config (aspect/duration/HD) +<br/>action buttons"]
        SoraChildPanel["SORA_VIDEO_CHILD<br/>Refresh status +<br/>save locally"]
        StoryboardVideoPanel["STORYBOARD_VIDEO_GENERATOR<br/>Platform/model selector +<br/>multi-stage workflow"]
        DefaultPanel["Other Types<br/>Standard controls"]
    end
    
    BottomPanel --> VisibilityCheck
    VisibilityCheck --> AlwaysOpen
    VisibilityCheck --> HoverOpen
    
    AlwaysOpen --> TypeRouter
    HoverOpen --> TypeRouter
    
    TypeRouter --> DramaAnalyzerPanel
    TypeRouter --> StylePresetPanel
    TypeRouter --> SoraVideoPanel
    TypeRouter --> SoraChildPanel
    TypeRouter --> StoryboardVideoPanel
    TypeRouter --> DefaultPanel
```

### Panel Visibility Logic

Panels use a sophisticated visibility system that considers node type and state:

```typescript
// Always visible conditions
const isAlwaysOpen = 
  (node.type === NodeType.STORYBOARD_VIDEO_GENERATOR && node.data.status === 'prompting') ||
  (node.type === NodeType.SORA_VIDEO_GENERATOR && node.data.taskGroups && node.data.taskGroups.length > 0) ||
  (node.type === NodeType.PROMPT_INPUT && !isEpisodeChildNode);

// Combine with hover state
const isPanelOpen = isAlwaysOpen || (isHovered || isInputFocused);
```

This ensures critical configuration panels remain visible during multi-step workflows while hiding panels for simple nodes to reduce visual clutter.

**Sources:** [components/nodes/BottomPanel.tsx:54-62](), [components/nodes/BottomPanel.tsx:26-803]()

---

## Performance Optimizations

### Viewport Culling

The application implements viewport culling to render only nodes visible in the current canvas view:

```mermaid
graph LR
    AllNodes["nodes<br/>(all nodes array)"]
    ViewportCulling["useViewportCulling()<br/>hook"]
    
    CanvasPan["canvas.pan<br/>(x, y offset)"]
    CanvasScale["canvas.scale<br/>(zoom level)"]
    WindowSize["windowSize<br/>(width, height)"]
    
    VisibleNodes["visibleNodes<br/>(filtered subset)"]
    RenderLoop["Render Pipeline<br/>(only visible nodes)"]
    
    AllNodes --> ViewportCulling
    CanvasPan --> ViewportCulling
    CanvasScale --> ViewportCulling
    WindowSize --> ViewportCulling
    
    ViewportCulling --> VisibleNodes
    VisibleNodes --> RenderLoop
```

The culling calculation happens in `useViewportCulling` hook and dramatically reduces render overhead for large workflows with 50+ nodes.

**Sources:** [App.tsx:149-157]()

### RequestAnimationFrame Batching

Mouse move events are throttled using `requestAnimationFrame` to batch updates:

```typescript
const rafRef = useRef<number | null>(null);

const handleGlobalMouseMove = useCallback((e: MouseEvent) => {
  const { clientX, clientY } = e;

  if (rafRef.current) return; // Skip if RAF already scheduled
  rafRef.current = requestAnimationFrame(() => {
    rafRef.current = null;
    canvas.updateMousePos(clientX, clientY);

    // Only commit state when actively creating a connection
    if (connectionStartRef.current) {
      canvas.commitMousePos();
    }
    // ... additional updates
  });
}, [canvas]);
```

This prevents frame drops during pan/zoom/drag operations by ensuring updates occur at most once per frame.

**Sources:** [App.tsx:836-873]()

### Node Query O(1) Lookups

To avoid prop drilling the entire `nodes` array to every node component, a lightweight query system provides O(1) node lookups:

```typescript
// Create query function from ref (doesn't trigger re-renders)
const nodeQuery = useRef(createNodeQuery(nodesRef));

// Usage in child components
const parentNode = nodeQuery.getNode(parentId);
const upstreamPlanner = nodeQuery.getFirstUpstreamNode(node.id, NodeType.SCRIPT_PLANNER);
```

The query system uses the `nodesRef` reference which updates synchronously without triggering re-renders, preventing cascade updates across the node tree.

**Sources:** [App.tsx:174](), [components/nodes/index.tsx:169]()

---

## Component Context System

UI components receive a consolidated context object to avoid prop explosion:

```mermaid
graph TB
    subgraph "Context Structure"
        NodeContentContext["NodeContentContext Type<br/>(types.ts)"]
        
        subgraph "Node Data"
            NodeData["• node: AppNode<br/>• nodeQuery: NodeQuery<br/>• inputAssets: InputAsset[]<br/>• characterLibrary: CharacterProfile[]"]
        end
        
        subgraph "Callbacks"
            Callbacks["• onUpdate()<br/>• onAction()<br/>• onDelete()<br/>• onExpand()<br/>• onCrop()<br/>• onMediaContextMenu()"]
        end
        
        subgraph "Local State"
            LocalState["• isWorking<br/>• isActionDisabled<br/>• isHovered<br/>• localPrompt<br/>• videoBlobUrl<br/>• showImageGrid"]
        end
        
        subgraph "State Setters"
            Setters["• setLocalPrompt()<br/>• setVideoBlobUrl()<br/>• setShowImageGrid()<br/>• commitPrompt()"]
        end
        
        subgraph "Specialized"
            Specialized["• dynamicSubModels<br/>• localSoraConfigs<br/>• exportSettings"]
        end
    end
    
    NodeContentContext --> NodeData
    NodeContentContext --> Callbacks
    NodeContentContext --> LocalState
    NodeContentContext --> Setters
    NodeContentContext --> Specialized
    
    MediaContent["MediaContent"] --> NodeContentContext
    BottomPanel["BottomPanel"] --> NodeContentContext
```

This pattern consolidates ~30 individual props into a single context object, making the code more maintainable and reducing prop drilling overhead.

**Sources:** [components/nodes/types.ts (imported)](), [components/nodes/index.tsx:685-703]()

---

## Event Handling Architecture

### Mouse Event Flow

```mermaid
sequenceDiagram
    participant User
    participant Canvas
    participant App
    participant Node
    participant MediaContent
    participant BottomPanel
    
    User->>Canvas: mousedown (canvas area)
    Canvas->>App: handleCanvasMouseDown()
    App->>App: Start canvas drag or selection rect
    
    User->>Node: mousedown (node)
    Node->>App: onNodeMouseDown(e, nodeId)
    App->>App: Start node drag or multi-select
    
    User->>Node: mouseenter
    Node->>Node: setIsHovered(true)
    Node->>MediaContent: Re-render with hover state
    Node->>BottomPanel: Show panel (if applicable)
    
    User->>Node: mouseleave
    Node->>Node: setTimeout(() => setIsHovered(false), 300ms)
    Note over Node: 300ms delay allows moving to panel
    
    User->>BottomPanel: mouseenter
    BottomPanel->>Node: Cancel close timeout
    Node->>Node: Keep isHovered=true
```

The event system uses careful event propagation control with `stopPropagation()` to prevent canvas events from triggering when interacting with node controls.

**Sources:** [App.tsx:812-833](), [components/nodes/index.tsx:489-509]()

---

## Styling and Visual System

### Glass Morphism Design

The UI uses a consistent glass morphism aesthetic with these CSS patterns:

```typescript
// Defined in constants
export const GLASS_PANEL = 
  "bg-[#1c1c1e]/90 backdrop-blur-xl border border-white/10 shadow-2xl";
```

This creates the signature frosted glass appearance with:
- Semi-transparent dark background (`bg-[#1c1c1e]/90`)
- Backdrop blur for depth (`backdrop-blur-xl`)
- Subtle white borders (`border-white/10`)
- Soft shadows for elevation

**Sources:** [components/nodes/constants.ts (implied from usage)]()

### Responsive Scaling

Node bottom panels implement inverse scaling to remain clickable at low zoom levels:

```typescript
const canvasScale = ((window as unknown as { __canvasScale?: number }).__canvasScale) || 1;
const inverseScale = canvasScale < 0.5 ? 1 / canvasScale : 1;
```

When canvas zoom drops below 50%, panels scale up inversely to maintain usability.

**Sources:** [components/nodes/BottomPanel.tsx:65-66]()

---

## Summary

The AIYOU UI system achieves high performance through:

1. **Lazy loading** - Reduces initial bundle by ~200KB+ by deferring heavy editors
2. **Smart memoization** - Custom `arePropsEqual` prevents 60-80% of unnecessary node re-renders
3. **Viewport culling** - Only renders visible nodes, critical for workflows with 50+ nodes
4. **RAF batching** - Throttles mouse events to 60fps max
5. **Context consolidation** - Reduces prop drilling overhead
6. **Modular architecture** - `MediaContent` and `BottomPanel` separation improves code organization

The component hierarchy follows a clear pattern: `App` → Canvas/Panels → Nodes → Content/Controls, with each layer having well-defined responsibilities and minimal coupling.

**Sources:** [App.tsx:1-2475](), [components/nodes/index.tsx:1-749](), [components/nodes/MediaContent.tsx:1-803](), [components/nodes/BottomPanel.tsx:1-803]()

---

# Page: Canvas and Node Editor

# Canvas and Node Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Node.tsx
- components/nodes/BottomPanel.tsx
- components/nodes/MediaContent.tsx
- components/nodes/index.tsx
- services/llmProviders/geminiProvider.ts

</details>



The Canvas and Node Editor is the primary interactive workspace in the AIYOU platform where users visually construct AI workflows by placing, connecting, and configuring nodes on an infinite 2D canvas. This system handles viewport management, node rendering, connection drawing, and all user interactions including drag-and-drop, selection, and context menus.

This document covers the canvas interaction layer and node visual representation. For node execution logic and validation, see [Node System](#2.1). For specific node type implementations, see [Node Types Reference](#3).

---

## Canvas Architecture Overview

The canvas system follows a layered architecture where the `App` component orchestrates multiple subsystems through custom React hooks and renders an optimized viewport using React Flow patterns.

### Component Hierarchy

```mermaid
graph TB
    App["App Component<br/>(App.tsx)"]
    CanvasContainer["Canvas Container<br/>canvasRef"]
    
    subgraph "State Management Hooks"
        useCanvasState["useCanvasState<br/>pan, scale, zoom methods"]
        useNodeOperations["useNodeOperations<br/>add, delete, update"]
        useHistory["useHistory<br/>undo/redo stack"]
        useViewportCulling["useViewportCulling<br/>visible nodes filter"]
        useKeyboardShortcuts["useKeyboardShortcuts<br/>Cmd+Z, Delete, etc"]
    end
    
    subgraph "Rendering Layers"
        ConnectionLayer["MemoizedConnectionLayer<br/>SVG connections"]
        NodeLayer["Node Layer<br/>visibleNodes.map()"]
        ContextMenu["CanvasContextMenu<br/>right-click actions"]
        SelectionRect["Selection Rectangle<br/>Shift+drag"]
    end
    
    subgraph "Node Component"
        NodeIndex["Node (index.tsx)<br/>memo(NodeComponent)"]
        MediaContent["MediaContent.tsx<br/>node type rendering"]
        BottomPanel["BottomPanel.tsx<br/>configuration UI"]
        TitleBar["Title Bar<br/>node info & status"]
        Ports["Input/Output Ports<br/>connection points"]
    end
    
    App --> useCanvasState
    App --> useNodeOperations
    App --> useHistory
    App --> useViewportCulling
    App --> useKeyboardShortcuts
    
    App --> CanvasContainer
    CanvasContainer --> ConnectionLayer
    CanvasContainer --> NodeLayer
    CanvasContainer --> ContextMenu
    CanvasContainer --> SelectionRect
    
    NodeLayer --> NodeIndex
    NodeIndex --> TitleBar
    NodeIndex --> MediaContent
    NodeIndex --> BottomPanel
    NodeIndex --> Ports
```

**Sources:** [App.tsx:96-329](), [components/nodes/index.tsx:168-746]()

### Core State Flow

```mermaid
sequenceDiagram
    participant User
    participant App
    participant EditorStore as "EditorStore<br/>(Zustand)"
    participant HistoryManager as "HistoryManager<br/>(useHistory)"
    participant Node as "Node Component"
    
    User->>App: Mouse/Keyboard Event
    App->>EditorStore: setNodes/setConnections
    App->>HistoryManager: saveToHistory()
    EditorStore-->>Node: nodes prop update
    Node->>Node: arePropsEqual() check
    alt Props unchanged
        Node-->>User: Skip render
    else Props changed
        Node->>Node: Re-render
        Node-->>User: Visual update
    end
```

**Sources:** [App.tsx:100-103](), [App.tsx:613-645](), [components/nodes/index.tsx:91-166]()

---

## Viewport Management

The canvas implements infinite zoom/pan with viewport culling to render only visible nodes, enabling high-performance workflows with hundreds of nodes.

### Zoom and Pan System

| Feature | Implementation | File Reference |
|---------|---------------|----------------|
| Zoom Method | Wheel events with `zoomCanvas(delta, x, y)` | [App.tsx:775-792]() |
| Pan Method | Middle-click or left-click drag | [App.tsx:812-833]() |
| Zoom Range | 0.2x to 3.0x (20% to 300%) | [hooks/useCanvasState.ts]() |
| Coordinate Transform | `(clientX - pan.x) / scale` | [App.tsx:715-716]() |

```mermaid
graph LR
    WheelEvent["wheel event<br/>(passive: false)"]
    ZoomCanvas["canvas.zoomCanvas()<br/>delta, mouseX, mouseY"]
    UpdateScale["Update scale<br/>& pan position"]
    PreventDefault["e.preventDefault()<br/>block browser zoom"]
    
    WheelEvent --> PreventDefault
    WheelEvent --> ZoomCanvas
    ZoomCanvas --> UpdateScale
    
    CanvasDrag["canvas drag<br/>(left/middle click)"]
    StartDrag["canvas.startCanvasDrag()"]
    DragCanvas["canvas.dragCanvas()"]
    UpdatePan["Update pan.x, pan.y"]
    
    CanvasDrag --> StartDrag
    StartDrag --> DragCanvas
    DragCanvas --> UpdatePan
```

**Wheel Event Handler Implementation:**

[App.tsx:775-810]() implements non-passive wheel event listeners to prevent browser-level zooming while allowing canvas zoom. The event handler checks if the target is within a node container (`data-node-container`) to allow node-level scrolling.

**Sources:** [App.tsx:775-810](), [App.tsx:812-833]()

### Viewport Culling

The `useViewportCulling` hook filters the node list to only render nodes within the visible viewport plus a margin, dramatically improving performance for large workflows.

```mermaid
graph TB
    AllNodes["nodes: AppNode[]<br/>(EditorStore)"]
    WindowSize["windowSize<br/>(useWindowSize)"]
    CanvasState["pan, scale<br/>(useCanvasState)"]
    
    CullingHook["useViewportCulling<br/>hooks/useViewportCulling.ts"]
    
    ViewportBounds["Calculate viewport bounds:<br/>minX, maxX, minY, maxY"]
    FilterNodes["Filter nodes where<br/>node overlaps viewport"]
    VisibleNodes["visibleNodes: AppNode[]"]
    
    RenderLoop["visibleNodes.map()<br/>render Node components"]
    
    AllNodes --> CullingHook
    WindowSize --> CullingHook
    CanvasState --> CullingHook
    
    CullingHook --> ViewportBounds
    ViewportBounds --> FilterNodes
    FilterNodes --> VisibleNodes
    VisibleNodes --> RenderLoop
```

**Viewport Calculation Logic:**

```typescript
// Transform screen coordinates to canvas space
const viewportLeft = -pan.x / scale;
const viewportTop = -pan.y / scale;
const viewportRight = viewportLeft + (width / scale);
const viewportBottom = viewportTop + (height / scale);

// Filter nodes with bounding box overlap check
visibleNodes = nodes.filter(node => {
  const nodeRight = node.x + nodeWidth;
  const nodeBottom = node.y + nodeHeight;
  return !(nodeRight < viewportLeft || node.x > viewportRight ||
           nodeBottom < viewportTop || node.y > viewportBottom);
});
```

**Sources:** [App.tsx:149-157](), [hooks/useViewportCulling.ts]()

---

## Node Rendering System

Each node is rendered as a self-contained React component with memoization to prevent unnecessary re-renders. The `Node` component uses a custom equality check function `arePropsEqual` to optimize performance.

### Node Component Structure

```mermaid
graph TB
    NodeComponent["Node Component<br/>components/nodes/index.tsx"]
    
    subgraph "Visual Layers (z-index)"
        TitleBar["-top-9: Title Bar<br/>icon, name, status"]
        HoverToolbar["-top-9 right: Toolbar<br/>download, expand"]
        InputPort["-left-3: Input Port<br/>connection point"]
        OutputPort["-right-3: Output Port<br/>connection point"]
        ContentArea["Main Content<br/>MediaContent.tsx"]
        BottomPanel["Bottom Panel<br/>BottomPanel.tsx<br/>controls"]
        ResizeHandle["-bottom-3 -right-3:<br/>Resize Handle"]
    end
    
    NodeComponent --> TitleBar
    NodeComponent --> HoverToolbar
    NodeComponent --> InputPort
    NodeComponent --> OutputPort
    NodeComponent --> ContentArea
    NodeComponent --> BottomPanel
    NodeComponent --> ResizeHandle
    
    ContentArea --> MediaRender["Render by NodeType:<br/>PROMPT_INPUT,<br/>SCRIPT_PLANNER,<br/>CHARACTER_NODE, etc"]
```

**Sources:** [components/nodes/index.tsx:727-745](), [components/nodes/MediaContent.tsx:32-52]()

### Node Memoization Strategy

The `arePropsEqual` function at [components/nodes/index.tsx:91-166]() implements shallow comparison of critical properties to minimize re-renders:

| Check Type | Properties Checked | Performance Impact |
|-----------|-------------------|-------------------|
| Fast Path | `node` reference identity | ~90% of checks short-circuit |
| Interaction State | `isDragging`, `isResizing`, `isSelected` | Forces re-render on interaction |
| Node Basics | `id`, `type`, `x`, `y`, `width`, `height`, `status` | Position/size changes |
| Critical Data | 89 `CRITICAL_DATA_KEYS` fields | Content changes only |
| Input Arrays | `inputs[]`, `inputAssets[]` | Connection changes |

**Critical Data Keys Constant:**

[components/nodes/index.tsx:68-89]() defines a module-level constant array of critical data fields that are compared during memoization checks. This includes fields like `prompt`, `model`, `aspectRatio`, `videoUri`, `storyboardShots`, etc.

**Sources:** [components/nodes/index.tsx:68-166]()

### Node Dimensions and Layout

Node dimensions are calculated dynamically based on node type and content:

```mermaid
graph LR
    CalcHeight["getNodeHeight()"]
    
    CheckExplicit["node.height<br/>defined?"]
    CheckType["Switch on<br/>node.type"]
    
    TypeDefaults["Type-specific defaults:<br/>STORYBOARD: 600px<br/>CHARACTER: 800px<br/>AUDIO: 300px"]
    
    AspectRatio["Aspect ratio calc:<br/>(width * h) / w"]
    
    CalcHeight --> CheckExplicit
    CheckExplicit -->|Yes| ReturnExplicit["Return node.height"]
    CheckExplicit -->|No| CheckType
    CheckType --> TypeDefaults
    CheckType --> AspectRatio
    
    TypeDefaults --> FinalHeight["nodeHeight"]
    AspectRatio --> FinalHeight
    ReturnExplicit --> FinalHeight
```

**Default Dimensions:**

| Node Type | Default Width | Default Height | Source |
|-----------|--------------|---------------|--------|
| All Nodes | `420px` | Varies | [components/nodes/constants.ts]() |
| STORYBOARD_IMAGE | `420px` | `600px` | [components/nodes/index.tsx:600]() |
| CHARACTER_NODE | `420px` | `800px` (CHARACTER_NODE_HEIGHT) | [components/nodes/index.tsx:601]() |
| AUDIO_GENERATOR | `420px` | `300px` (AUDIO_NODE_HEIGHT) | [components/nodes/index.tsx:607]() |
| Image/Video Nodes | `420px` | Calculated from aspect ratio | [components/nodes/index.tsx:608-612]() |

**Sources:** [components/nodes/index.tsx:597-615](), [components/nodes/constants.ts]()

---

## Connection System

Connections between nodes are drawn as SVG paths in a dedicated `ConnectionLayer` component. The system supports creating, validating, and rendering connections with visual feedback.

### Connection Drawing Flow

```mermaid
sequenceDiagram
    participant User
    participant OutputPort as "Output Port<br/>(onPortMouseDown)"
    participant App
    participant ConnectionLayer as "MemoizedConnectionLayer"
    participant InputPort as "Input Port<br/>(onPortMouseUp)"
    participant Validation as "validateConnection<br/>(nodeValidation.ts)"
    
    User->>OutputPort: MouseDown on output port
    OutputPort->>App: setConnectionStart({from, type: 'output'})
    App->>ConnectionLayer: Render dragging line
    
    loop Mouse Move
        User->>App: Global mousemove
        App->>App: updateMousePos(x, y)
        App->>ConnectionLayer: Update line endpoint
    end
    
    User->>InputPort: MouseUp on input port
    InputPort->>Validation: validateConnection(from, to, nodes)
    
    alt Valid Connection
        Validation-->>App: true
        App->>App: setConnections([...connections, new])
        App->>ConnectionLayer: Render permanent connection
    else Invalid Connection
        Validation-->>App: false (with error)
        App->>App: Show error notification
    end
    
    App->>App: setConnectionStart(null)
```

**Sources:** [App.tsx:835-873](), [components/ConnectionLayer.tsx](), [utils/nodeValidation.ts]()

### Connection Rendering

The `MemoizedConnectionLayer` component at [App.tsx:26]() renders all connections as SVG `<path>` elements with cubic Bezier curves:

```mermaid
graph TB
    Connections["connections[]<br/>from EditorStore"]
    NodeQuery["nodeQuery<br/>(createNodeQuery)"]
    
    ConnectionLayer["MemoizedConnectionLayer<br/>components/ConnectionLayer.tsx"]
    
    subgraph "For Each Connection"
        GetNodes["Get fromNode, toNode<br/>via nodeQuery.getNode()"]
        CalcPorts["Calculate port positions:<br/>fromX, fromY, toX, toY"]
        BuildPath["Build SVG path:<br/>M fromX,fromY<br/>C cx1,cy1 cx2,cy2<br/>toX,toY"]
        RenderPath["Render <path><br/>with stroke color"]
    end
    
    Connections --> ConnectionLayer
    NodeQuery --> ConnectionLayer
    
    ConnectionLayer --> GetNodes
    GetNodes --> CalcPorts
    CalcPorts --> BuildPath
    BuildPath --> RenderPath
```

**Port Position Calculation:**

Output ports are positioned at `(node.x + nodeWidth + 3, node.y + nodeHeight / 2)` while input ports are at `(node.x - 3, node.y + nodeHeight / 2)`. Control points for the Bezier curve are offset horizontally to create smooth curves.

**Sources:** [components/ConnectionLayer.tsx](), [App.tsx:172-175]()

---

## Interaction Models

The canvas supports multiple interaction modes that can be active simultaneously. The system uses ref-based state tracking to ensure smooth 60fps interactions.

### Drag System Architecture

```mermaid
graph TB
    subgraph "Canvas Drag"
        CanvasMouseDown["Left/Middle click on canvas<br/>handleCanvasMouseDown"]
        StartCanvasDrag["canvas.startCanvasDrag()"]
        CanvasDragMove["canvas.dragCanvas()<br/>in global mousemove"]
    end
    
    subgraph "Node Drag"
        NodeMouseDown["Left click on node<br/>onNodeMouseDown"]
        SetDraggingNode["setDraggingNodeId(id)<br/>dragNodeRef.current = {...}"]
        NodeDragMove["Calculate dx, dy<br/>Apply snapping<br/>Update node position"]
    end
    
    subgraph "Multi-Select Drag"
        ShiftClickNode["Shift + Click nodes<br/>setSelectedNodeIds([...])"]
        MultiDragStart["dragNodeRef.current.isMultiDrag = true"]
        MultiDragMove["Move all selected nodes<br/>with same dx, dy"]
    end
    
    subgraph "Selection Rectangle"
        ShiftDragCanvas["Shift + Drag canvas"]
        SetSelectionRect["selectionRect = {startX, startY, currentX, currentY}"]
        UpdateRect["Update rect on mousemove"]
        SelectNodes["Find nodes inside rect<br/>setSelectedNodeIds([...])<br/>on mouseup"]
    end
    
    CanvasMouseDown --> StartCanvasDrag
    StartCanvasDrag --> CanvasDragMove
    
    NodeMouseDown --> SetDraggingNode
    SetDraggingNode --> NodeDragMove
    
    ShiftClickNode --> MultiDragStart
    MultiDragStart --> MultiDragMove
    
    ShiftDragCanvas --> SetSelectionRect
    SetSelectionRect --> UpdateRect
    UpdateRect --> SelectNodes
```

**Sources:** [App.tsx:812-833](), [App.tsx:875-931]()

### Node Snapping and Collision

When dragging a node, the system applies magnetic snapping to align with nearby nodes and detects collisions to prevent overlap.

**Snapping Algorithm:**

[App.tsx:883-906]() implements edge and center snapping with a threshold of `SNAP_THRESHOLD / canvas.scale` (default 8 pixels in canvas space):

```typescript
const SNAP_THRESHOLD = 8; // pixels at 1x scale
const SNAP = SNAP_THRESHOLD / canvas.scale;

// Check left/right/center alignment
if (Math.abs(myLeft - otherLeft) < SNAP) { snapToX = otherLeft; }
if (Math.abs(myCenter - otherCenter) < SNAP) { snapToX = otherCenter - nodeWidth/2; }
// ... similar for vertical alignment
```

**Collision Detection:**

The `COLLISION_PADDING` constant at [App.tsx:68]() defines 24 pixels of minimum spacing between nodes. When nodes would overlap, they "bounce" apart to maintain this spacing.

**Sources:** [App.tsx:66-68](), [App.tsx:875-931]()

### Context Menu System

Right-clicking on nodes or the canvas triggers a context menu with contextual actions.

| Context | Menu Items | Handler |
|---------|-----------|---------|
| Canvas | Add Node, Fit View, Paste | [components/CanvasContextMenu.tsx]() |
| Node | Copy, Delete, Duplicate, Retry | [App.tsx]() onNodeContextMenu |
| Media (Image/Video) | Download, Crop, Replace, Open in Editor | onMediaContextMenu |

**Context Menu State Management:**

The `useUIStore` Zustand store manages context menu visibility and position:

```typescript
contextMenu: { x: number; y: number } | null
contextMenuTarget: string | null  // node ID or null for canvas
```

**Sources:** [App.tsx:117-124](), [components/CanvasContextMenu.tsx](), [stores/ui.store.ts]()

---

## Performance Optimizations

The canvas implements multiple optimization strategies to maintain 60fps with hundreds of nodes.

### Optimization Techniques

| Technique | Implementation | Performance Gain |
|-----------|---------------|------------------|
| Viewport Culling | Only render visible nodes | ~80% reduction in DOM nodes |
| Node Memoization | `memo(NodeComponent, arePropsEqual)` | ~90% reduction in re-renders |
| Node Query O(1) | `createNodeQuery(nodesRef)` | Constant-time lookups |
| Throttled Mouse | `requestAnimationFrame` for mousemove | Smooth 60fps interaction |
| Ref-based Interaction | `dragNodeRef`, `selectionRectRef` | No re-renders during drag |

**Node Query System:**

[App.tsx:172-174]() creates a lightweight query interface that provides O(1) node lookups without passing the entire nodes array to every node component:

```typescript
const nodeQuery = useRef(createNodeQuery(nodesRef));

// Usage in Node component:
const parentNode = nodeQuery.getNode(parentId);
const upstreamNodes = nodeQuery.getUpstreamNodes(nodeId);
```

**Sources:** [App.tsx:172-174](), [hooks/usePerformanceOptimization.ts:createNodeQuery]()

### Request Animation Frame Throttling

Mouse movement events are throttled using `requestAnimationFrame` to ensure smooth rendering:

[App.tsx:836-873]() wraps mouse position updates in RAF:

```typescript
const rafRef = useRef<number | null>(null);

const handleGlobalMouseMove = (e: MouseEvent) => {
  if (rafRef.current) return; // Skip if already queued
  
  rafRef.current = requestAnimationFrame(() => {
    rafRef.current = null;
    canvas.updateMousePos(e.clientX, e.clientY);
    
    // Update dragging state, selection rect, etc.
  });
};
```

**Sources:** [App.tsx:175](), [App.tsx:836-873]()

### Lazy Component Loading

Large modals and editors are lazy-loaded to reduce initial bundle size:

```typescript
const VideoEditor = lazy(() => import('./components/VideoEditor'));
const ImageCropper = lazy(() => import('./components/ImageCropper'));
const SketchEditor = lazy(() => import('./components/SketchEditor'));
const SonicStudio = lazy(() => import('./components/SonicStudio'));
const CharacterLibrary = lazy(() => import('./components/CharacterLibrary'));
const SettingsPanel = lazy(() => import('./components/SettingsPanel'));
```

These components are wrapped in `<Suspense>` boundaries and only loaded when first opened.

**Sources:** [App.tsx:47-56]()

---

## Keyboard Shortcuts

The canvas supports keyboard shortcuts for common operations via the `useKeyboardShortcuts` hook.

| Shortcut | Action | Implementation |
|----------|--------|---------------|
| `Cmd/Ctrl + Z` | Undo | [App.tsx:647-654]() |
| `Delete` / `Backspace` | Delete selected nodes | [App.tsx:656-662]() |
| `Cmd/Ctrl + Enter` | Execute node (when focused) | [components/nodes/index.tsx:329-346]() |
| `Shift + Drag` | Multi-select rectangle | [App.tsx:820-826]() |

**Undo/Redo System:**

The `useHistory` hook at [App.tsx:102-103]() maintains a 50-entry history stack of canvas states:

```typescript
const historyManager = useHistory(50);

// Save state before mutations
saveHistory();

// Restore previous state
const prevState = historyManager.undo();
if (prevState) {
  setNodes(prevState.nodes);
  setConnections(prevState.connections);
  setGroups(prevState.groups);
}
```

**Sources:** [App.tsx:102-103](), [App.tsx:613-654](), [hooks/useHistory.ts]()

---

## Canvas State Persistence

Canvas state is persisted to both local storage and backend database through the `syncMiddleware` system.

```mermaid
graph LR
    EditorStore["EditorStore<br/>(Zustand)"]
    LocalStorage["LocalStorage<br/>workflows"]
    SyncMiddleware["syncMiddleware<br/>debounced sync"]
    BackendAPI["Backend API<br/>/api/projects/:id"]
    
    EditorStore -->|"Auto-save<br/>(debounced)"| SyncMiddleware
    SyncMiddleware -->|"Serialize<br/>JSON"| LocalStorage
    SyncMiddleware -->|"HTTP PUT"| BackendAPI
    
    BackendAPI -.->|"On load"| EditorStore
```

**Sync Initialization:**

[App.tsx:241-312]() initializes the sync system on app startup:

```typescript
const loadData = async () => {
  const apiOnline = await initSync();
  
  if (apiOnline) {
    const projectsRes = await getProjects();
    // Load from backend
    const projectRes = await getProject(projectId);
    setNodes(mappedNodes);
    setConnections(mappedConns);
  } else {
    // Fallback to local-only mode
  }
};
```

**Sources:** [App.tsx:241-328](), [services/syncMiddleware.ts]()

---

# Page: Sidebar and Control Panels

# Sidebar and Control Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- COMMERCIALIZATION_ROADMAP.md
- components/Node.tsx
- components/SettingsPanel.tsx
- components/SidebarDock.tsx
- services/ossService.ts
- services/soraConfigService.ts
- utils/nodeHelpers.ts
- utils/nodeValidation.ts

</details>



The sidebar and control panels provide the primary navigation and configuration interface for the AIYOU platform. The sidebar offers quick access to node creation, workflow management, asset history, and application settings, while control panels manage API credentials, model preferences, and storage configuration.

For information about the main canvas interface where nodes are edited, see [Canvas and Node Editor](#5.1). For details on specialized editors, see [Content Editors](#5.3).

---

## Architecture Overview

The sidebar system consists of two main components: the fixed vertical `SidebarDock` on the left edge of the screen and dynamically displayed slide-out panels that appear adjacent to the dock. The architecture follows a hover-based interaction pattern with debounced panel visibility to prevent accidental closures.

### Component Hierarchy

```mermaid
graph TB
    App["App.tsx"]
    SidebarDock["SidebarDock"]
    SettingsPanel["SettingsPanel"]
    UIStore["useUIStore"]
    EditorStore["useEditorStore"]
    
    App --> SidebarDock
    App --> SettingsPanel
    
    SidebarDock --> AddPanel["Add Nodes Panel"]
    SidebarDock --> HistoryPanel["History Panel"]
    SidebarDock --> WorkflowPanel["Workflow Panel"]
    SidebarDock --> ContextMenu["Context Menu"]
    
    SettingsPanel --> BasicTab["Basic Settings Tab"]
    SettingsPanel --> ModelsTab["Model Priority Tab"]
    SettingsPanel --> SoraTab["Sora Settings Tab"]
    SettingsPanel --> StorageTab["Storage Settings Tab"]
    
    SidebarDock --> UIStore
    SidebarDock --> EditorStore
    SettingsPanel --> UIStore
    
    UIStore -.manages.-> PanelState["Panel visibility<br/>Modal states"]
    EditorStore -.manages.-> WorkflowState["Workflows<br/>Asset history"]
```

**Sources**: [App.tsx:1-100](), [components/SidebarDock.tsx:1-413](), [components/SettingsPanel.tsx:1-590]()

---

## SidebarDock Component

The `SidebarDock` is a fixed vertical toolbar positioned at `left: 24px` with a glassmorphism design. It contains icon buttons that trigger different panels or actions.

### Button Configuration

| Button ID | Icon | Action Type | Opens Panel | Active State |
|-----------|------|-------------|-------------|--------------|
| `add` | `Plus` | Toggle panel | Add Nodes Panel | activePanel === 'add' |
| `workflow` | `FolderHeart` | Toggle panel | Workflow Panel | activePanel === 'workflow' |
| `character_library` | `User` | Callback | CharacterLibrary modal | isCharacterLibraryOpen |
| `history` | `History` | Toggle panel | History Panel | activePanel === 'history' |
| `debug` | `Bug` | Callback | DebugPanel modal | isDebugOpen |
| `undo` | `RotateCcw` | Callback | Triggers undo action | N/A |
| `settings` | `Settings` | Callback | SettingsPanel modal | isSettingsOpen |

**Sources**: [components/SidebarDock.tsx:333-370]()

### Hover Interaction System

The sidebar implements a sophisticated hover system with debounced panel visibility:

```mermaid
sequenceDiagram
    participant User
    participant Button
    participant Timeout
    participant Panel
    
    User->>Button: mouseEnter
    Button->>Timeout: clearTimeout(closeTimeout)
    Button->>Panel: setActivePanel(id)
    Panel->>Panel: Slide in (duration: 500ms)
    
    User->>Button: mouseLeave
    Button->>Timeout: setTimeout(500ms)
    
    alt User returns before timeout
        User->>Panel: mouseEnter
        Panel->>Timeout: clearTimeout(closeTimeout)
    else Timeout expires
        Timeout->>Panel: setActivePanel(null)
        Panel->>Panel: Slide out + fade
    end
```

**Implementation Details**:
- Hover delay: 0ms (immediate show)
- Leave delay: 500ms (debounced hide)
- Context menu open prevents panel closure
- Panel slide animation: 500ms cubic-bezier(0.32, 0.72, 0, 1)

**Sources**: [components/SidebarDock.tsx:112-138]()

### Visual Design Specifications

```typescript
// Glassmorphism styling
background: "gradient-to-br from-white/10 via-white/5 to-white/10"
backdrop-filter: "blur(2xl)" // 40px blur
border: "white/20" // 20% opacity
shadow: "inset 0 1px 0 0 rgba(255,255,255,0.1), 0 8px 32px 0 rgba(0,0,0,0.37)"
```

**Button States**:
- Default: `text-slate-300`, `hover:bg-white/10`
- Active: `bg-white text-black shadow-lg`
- Scale animation: `hover:scale-110`, `active:scale-95`

**Sources**: [components/SidebarDock.tsx:326-371]()

---

## Panel System

Panels are slide-out containers that appear at `left: 96px` (24px + 48px button + 24px gap). Each panel has a consistent structure with header, content area, and optional tabs.

### Add Nodes Panel

Displays a categorized list of node types that can be added to the canvas.

```mermaid
graph TB
    AddPanel["Add Nodes Panel"]
    
    AddPanel --> Header["Header<br/>- Close button<br/>- Title: 添加节点"]
    AddPanel --> NodeList["Node Button List"]
    
    NodeList --> Script["Script Nodes<br/>SCRIPT_PLANNER<br/>SCRIPT_EPISODE"]
    NodeList --> Character["Character Nodes<br/>CHARACTER_NODE"]
    NodeList --> Storyboard["Storyboard Nodes<br/>STORYBOARD_IMAGE<br/>STORYBOARD_SPLITTER"]
    NodeList --> Video["Video Nodes<br/>SORA_VIDEO_GENERATOR<br/>STORYBOARD_VIDEO_GENERATOR"]
    NodeList --> Analysis["Analysis Nodes<br/>DRAMA_ANALYZER"]
    NodeList --> Editor["Editor Nodes<br/>VIDEO_EDITOR"]
    
    NodeList -.onClick.-> AddNode["onAddNode(type)"]
    AddNode --> Canvas["Add node to canvas center"]
```

**Node Types Available** (in display order):
1. `SCRIPT_PLANNER` - 剧本大纲
2. `SCRIPT_EPISODE` - 剧本分集
3. `CHARACTER_NODE` - 角色设计
4. `STORYBOARD_IMAGE` - 分镜图设计
5. `STORYBOARD_SPLITTER` - 分镜图拆解
6. `SORA_VIDEO_GENERATOR` - Sora 2 视频
7. `STORYBOARD_VIDEO_GENERATOR` - 分镜视频生成
8. `DRAMA_ANALYZER` - 剧目分析
9. `VIDEO_EDITOR` - 视频编辑器

**Sources**: [components/SidebarDock.tsx:292-322](), [utils/nodeHelpers.ts:106-131]()

### History Panel

Displays previously generated assets (images and videos) with drag-and-drop support.

**Tab Structure**:
| Tab | Filter Condition | Empty State Icon |
|-----|------------------|------------------|
| Image | `type === 'image'` | `ImageIcon` (48px) |
| Video | `type === 'video'` | `Film` (48px) |

**Grid Layout**:
- Columns: 2
- Gap: 8px (2 in Tailwind)
- Item aspect ratio: `aspect-square`
- Hover effect: `border-cyan-500/50`

**Drag-and-Drop Implementation**:
```typescript
onDragStart={(e) => {
  e.dataTransfer.setData('application/json', JSON.stringify(asset));
  e.dataTransfer.effectAllowed = 'copy';
}}
```

**Context Menu Actions**:
- Delete asset: `onDeleteAsset(id)`

**Sources**: [components/SidebarDock.tsx:148-220]()

### Workflow Panel

Manages saved workflows with thumbnail previews, rename functionality, and context menu operations.

```mermaid
graph LR
    WorkflowPanel["Workflow Panel"]
    
    WorkflowPanel --> Header["Header<br/>+ New Workflow button"]
    WorkflowPanel --> Grid["Workflow Grid"]
    
    Grid --> Card["Workflow Card<br/>- Thumbnail (2:1)<br/>- Title<br/>- Node count"]
    
    Card -.onClick.-> Select["onSelectWorkflow(id)"]
    Card -.onDoubleClick.-> Edit["Enter rename mode"]
    Card -.onContextMenu.-> Menu["Context Menu<br/>- Rename<br/>- Delete"]
    Card -.onDragStart.-> Drag["application/workflow-id"]
```

**Card States**:
- Default: `border-white/5`
- Selected: `border-cyan-500/50 ring-1 ring-cyan-500/20`
- Hover: `bg-white/5 border-white/20`

**Empty State**:
- Icon: `FolderHeart` (48px)
- Message: "空空如也\n点击右上角「保存」保存工作流"

**Sources**: [components/SidebarDock.tsx:223-290]()

---

## Settings Panel

The `SettingsPanel` is a modal overlay (z-index: 200) that provides comprehensive configuration for API credentials, model preferences, and storage.

### Panel Architecture

```mermaid
graph TB
    SettingsPanel["SettingsPanel<br/>max-w-4xl modal"]
    
    SettingsPanel --> Header["Header Bar<br/>- Key icon<br/>- Title<br/>- Close button"]
    SettingsPanel --> Tabs["Tab Navigation"]
    SettingsPanel --> Content["Content Area<br/>overflow-y-auto"]
    SettingsPanel --> Footer["Footer Actions<br/>(conditional)"]
    
    Tabs --> BasicTab["basic<br/>基础设置"]
    Tabs --> ModelsTab["models<br/>默认模型"]
    Tabs --> SoraTab["sora<br/>Sora 2"]
    Tabs --> StorageTab["storage<br/>存储设置"]
    
    Content --> BasicContent["API Provider Config"]
    Content --> ModelsContent["ModelPriorityTab"]
    Content --> SoraContent["SoraSettingsTab"]
    Content --> StorageContent["StorageSettingsPanel"]
```

**Sources**: [components/SettingsPanel.tsx:240-295]()

### Basic Settings Tab

Manages LLM API provider configuration with support for three providers.

**Provider Selection UI**:

| Provider | Label | Color Theme | Storage Keys |
|----------|-------|-------------|--------------|
| `gemini` | Gemini API | cyan | `GEMINI_API_KEY` |
| `yunwu` | 云雾 API | purple | `YUNWU_API_KEY`, `YUNWU_DEFAULT_MODEL`, `YUNWU_MODELS` |
| `custom` | 自定义 API | orange | `CUSTOM_API_URL`, `CUSTOM_API_KEY` |

**API Key Validation Flow**:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Validator
    participant API
    participant LocalStorage
    
    User->>UI: Enter API Key
    User->>UI: Click "保存"
    UI->>Validator: validateApiKey(key)
    
    alt Gemini Provider
        Validator->>API: GET /v1beta/models?key={key}
    else Yunwu Provider
        Validator->>API: GET yunwu.ai/v1beta/models?key={key}
    else Custom Provider
        Validator->>API: GET {customUrl}/v1beta/models?key={key}
    end
    
    alt Validation Success
        API-->>Validator: 200 OK
        Validator-->>UI: {valid: true}
        UI->>LocalStorage: Save credentials
        UI->>Window: dispatchEvent('llmProviderUpdated')
        UI->>User: Close modal (1s delay)
    else Validation Failure
        API-->>Validator: 4xx/5xx Error
        Validator-->>UI: {valid: false, error}
        UI->>User: Display error message
    end
```

**Sources**: [components/SettingsPanel.tsx:67-149]()

**Yunwu Model Fetching**:

The Yunwu provider supports fetching available models dynamically:

```mermaid
graph LR
    Button["Refresh Button"] --> Fetch["fetchYunwuModels()"]
    
    Fetch --> Endpoint{Provider Type}
    
    Endpoint -->|yunwu| OpenAI["GET yunwu.ai/v1/models<br/>Bearer token auth"]
    Endpoint -->|gemini/custom| Paged["GET /v1beta/models<br/>Paginated with pageToken"]
    
    OpenAI --> Parse["Parse data.data[].id"]
    Paged --> Parse
    
    Parse --> Store["Save to YUNWU_MODELS"]
    Store --> Dropdown["Update model dropdown"]
```

**Sources**: [components/SettingsPanel.tsx:174-236]()

### Model Priority Tab

Implemented in `ModelPriorityTab` component (lazy loaded). Allows users to configure default models for different task categories.

**Configuration Categories**:
- Text generation (script, analysis)
- Image generation (storyboards, characters)
- Video generation
- Audio generation

**Storage Schema**:
```typescript
localStorage.getItem('DEFAULT_TEXT_MODEL')    // e.g., 'gemini-2.0-flash-exp'
localStorage.getItem('DEFAULT_IMAGE_MODEL')   // e.g., 'gemini-2.5-flash-image'
localStorage.getItem('DEFAULT_VIDEO_MODEL')   // e.g., 'veo-3.1-generate-preview'
localStorage.getItem('DEFAULT_AUDIO_MODEL')   // e.g., 'tts-1'
```

**Sources**: [components/SettingsPanel.tsx:535](), [components/settings/ModelPriorityTab.tsx]()

### Sora Settings Tab

Implemented in `SoraSettingsTab` component (lazy loaded). Manages Sora 2 video generation API credentials and OSS storage configuration.

**Provider Configuration**:
```typescript
// Storage keys per provider
config.sutuApiKey     // 速推 API
config.yunwuApiKey    // 云雾 API
config.dayuapiApiKey  // 大洋芋 API
config.kieApiKey      // KIE AI API
config.yijiapiApiKey  // 一加 API

// Video platform keys for multi-model support
config.videoPlatformKeys = {
  'kling': 'key...',
  'luma': 'key...',
  'veo': 'key...'
}
```

**OSS Configuration Options**:

| Provider | Required Fields | Optional Fields |
|----------|----------------|-----------------|
| `imgbb` | `imgbbApiKey` | `imgbbExpiration` |
| `tencent` | `bucket`, `region`, `accessKey`, `secretKey` | - |
| `aliyun` | `bucket`, `region`, `accessKey`, `secretKey` | - |

**Sources**: [components/SettingsPanel.tsx:536](), [services/soraConfigService.ts:273-479]()

### Storage Settings Tab

Implemented in `StorageSettingsPanel` component. Configures local file storage paths (desktop app only).

**Configuration**:
```typescript
interface FileStorageConfig {
  enabled: boolean;
  rootPath: string;  // Absolute path to storage directory
}
```

**Sources**: [components/SettingsPanel.tsx:539-542]()

---

## State Management

The sidebar and panels rely on two Zustand stores for state management.

### UIStore State Schema

```mermaid
graph TB
    UIStore["useUIStore"]
    
    UIStore --> Modals["Modal States"]
    UIStore --> Panels["Panel States"]
    UIStore --> Context["Context Menu"]
    
    Modals --> Chat["isChatOpen"]
    Modals --> Sketch["isSketchEditorOpen"]
    Modals --> MultiFrame["isMultiFrameOpen"]
    Modals --> Sonic["isSonicStudioOpen"]
    Modals --> CharLib["isCharacterLibraryOpen"]
    Modals --> Settings["isSettingsOpen"]
    Modals --> Debug["isDebugOpen"]
    Modals --> VideoEd["isVideoEditorOpen"]
    Modals --> ApiKey["isApiKeyPromptOpen"]
    
    Panels --> ViewChar["viewingCharacter: CharacterProfile | null"]
    Panels --> VideoSrc["videoEditorSources: VideoSource[]"]
    Panels --> Expanded["expandedMedia"]
    
    Context --> CtxMenu["contextMenu: ContextMenuState | null"]
    Context --> CtxTarget["contextMenuTarget"]
```

**Sources**: [App.tsx:106-124](), [stores/ui.store.ts]()

### EditorStore State Schema

```typescript
interface EditorStore {
  // Workflow management
  workflows: Workflow[];
  selectedWorkflowId: string | null;
  
  // Asset history
  assetHistory: Asset[];  // {id, type, src, title, timestamp}
  
  // Graph state
  nodes: AppNode[];
  connections: Connection[];
  groups: Group[];
  
  // Selection
  selectedNodeIds: string[];
  selectedGroupId: string | null;
  
  // Clipboard
  clipboard: {nodes: AppNode[], connections: Connection[]} | null;
}
```

**Sources**: [App.tsx:126-147](), [stores/editor.store.ts]()

---

## Context Menu System

Both the History Panel and Workflow Panel implement right-click context menus that appear at cursor position.

### Context Menu Positioning

```mermaid
graph TB
    RightClick["onContextMenu event"]
    
    RightClick --> Prevent["e.preventDefault()<br/>e.stopPropagation()"]
    Prevent --> Set["setContextMenu({<br/>visible: true,<br/>x: e.clientX,<br/>y: e.clientY,<br/>id: item.id,<br/>type: 'history' | 'workflow'<br/>})"]
    
    Set --> Render["Render at fixed position<br/>z-index: 100"]
    
    Render --> Actions{Menu Type}
    
    Actions -->|history| Delete["Delete Asset"]
    Actions -->|workflow| Rename["Rename Workflow"]
    Actions -->|workflow| DelWf["Delete Workflow"]
    
    Click["Global window click"] -.closes.-> Render
    MouseLeave["Menu mouseLeave"] -.closes.-> Render
```

**Menu Styling**:
- Background: `bg-[#2c2c2e]`
- Border: `border-white/10`
- Animations: `animate-in fade-in zoom-in-95 duration-200`
- Min width: 120px

**Sources**: [components/SidebarDock.tsx:196-201, 255-258, 386-410]()

---

## Event System

The sidebar components communicate with the main application through callback props and custom events.

### Callback Props Interface

```typescript
interface SidebarDockProps {
  // Node operations
  onAddNode: (type: NodeType) => void;
  onUndo: () => void;
  
  // Panel toggles
  onToggleChat: () => void;
  onToggleMultiFrame: () => void;
  onToggleSonicStudio?: () => void;
  onToggleCharacterLibrary?: () => void;
  onToggleDebug?: () => void;
  onOpenSettings: () => void;
  
  // History
  assetHistory: Asset[];
  onHistoryItemClick: (item: Asset) => void;
  onDeleteAsset: (id: string) => void;
  
  // Workflows
  workflows: Workflow[];
  selectedWorkflowId: string | null;
  onSelectWorkflow: (id: string | null) => void;
  onSaveWorkflow: () => void;
  onNewWorkflow: () => void;
  onDeleteWorkflow: (id: string) => void;
  onRenameWorkflow: (id: string, title: string) => void;
  
  // State
  isChatOpen: boolean;
  isMultiFrameOpen: boolean;
  isSonicStudioOpen?: boolean;
  isCharacterLibraryOpen?: boolean;
  isDebugOpen?: boolean;
}
```

**Sources**: [components/SidebarDock.tsx:13-51]()

### Custom Events

The settings panel dispatches custom events when configuration changes:

```javascript
// Notify application when LLM provider changes
window.dispatchEvent(new CustomEvent('llmProviderUpdated'));
```

This event is listened to by AI service layers to reload configuration.

**Sources**: [components/SettingsPanel.tsx:146, 171]()

---

## Accessibility Features

### Keyboard Navigation

- Settings modal: `Escape` key closes (native browser behavior on overlay click)
- Panel close buttons: Proper `aria-label` attributes
- Tooltips on icon-only buttons (Character Library, Debug)

### Visual Feedback

```mermaid
graph LR
    State["Component State"] --> Visual["Visual Indicator"]
    
    Visual --> Loading["Loading Spinner<br/>animate-spin on Loader2"]
    Visual --> Success["Green checkmark<br/>CheckCircle icon"]
    Visual --> Error["Red alert<br/>AlertCircle + error text"]
    Visual --> Validation["Input focus states<br/>border-cyan-500/50"]
```

**Button States**:
- Disabled: `opacity-50 cursor-not-allowed`
- Loading: `disabled={isValidating}` with spinner icon
- Success: Checkmark icon + green text
- Error: Alert icon + red background

**Sources**: [components/SettingsPanel.tsx:506-518, 567-580]()

---

## Performance Optimizations

### Lazy Loading

The Settings Panel implements code splitting for its sub-tabs:

```typescript
const ModelPriorityTab = lazy(() => import('./settings/ModelPriorityTab'));
const SoraSettingsTab = lazy(() => import('./settings/SoraSettingsTab'));
const StorageSettingsPanel = lazy(() => import('./StorageSettingsPanel'));
```

**Bundle Impact**:
- Initial load excludes settings UI (~50KB)
- Settings tabs load on-demand when first opened
- Wrapped in `<Suspense>` with loading state

**Sources**: [components/SettingsPanel.tsx:6-8]()

### Memoization

The `SettingsPanel` component is wrapped with `React.memo` to prevent unnecessary re-renders:

```typescript
export const SettingsPanel: React.FC<SettingsPanelProps> = React.memo(({ isOpen, onClose }) => {
  // Only re-renders when isOpen changes
});
```

**Sources**: [components/SettingsPanel.tsx:15]()

### Debounced Panel Closing

The sidebar panel uses `setTimeout` with 500ms delay to prevent accidental closures when the mouse briefly leaves the active area.

**Sources**: [components/SidebarDock.tsx:117-124]()

---

## Integration Points

### Canvas Interaction

**Drag-and-Drop to Canvas**:
```typescript
// History asset drop
onDragStart={(e) => {
  e.dataTransfer.setData('application/json', JSON.stringify(asset));
}}

// Workflow drop
onDragStart={(e) => {
  e.dataTransfer.setData('application/workflow-id', workflow.id);
}}
```

The canvas component listens for these drops and creates appropriate nodes.

**Sources**: [components/SidebarDock.tsx:192-195, 248-251]()

### Node Creation

When "Add Node" is clicked, the sidebar calls:
```typescript
onAddNode(nodeType)  // Defined in App.tsx:664-730
```

This creates a new node centered in the current viewport, with default configuration based on node type.

**Sources**: [App.tsx:664-730]()

### Workflow Loading

When a workflow card is clicked:
```typescript
onSelectWorkflow(workflowId)  // Triggers workflow load from database/localStorage
```

This replaces the current canvas state with the saved workflow's nodes and connections.

**Sources**: [components/SidebarDock.tsx:253]()

---

**Document Sources**: [App.tsx:1-100, 106-147, 664-730](), [components/SidebarDock.tsx:1-413](), [components/SettingsPanel.tsx:1-590](), [services/soraConfigService.ts:1-479](), [utils/nodeHelpers.ts:106-131](), [stores/ui.store.ts](), [stores/editor.store.ts]()

---

# Page: Content Editors

# Content Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/VideoEditor.tsx
- components/nodes/BottomPanel.tsx
- components/nodes/MediaContent.tsx
- components/nodes/index.tsx
- pnpm-lock.yaml
- services/characterActionHandler.ts
- services/characterGenerationManager.ts
- services/llmProviders/geminiProvider.ts
- services/promptManager.ts
- services/soraPromptBuilder.ts
- services/videoProviders/lumaProvider.ts
- vite.config.ts

</details>



Content editors are specialized modal and panel components that provide advanced editing capabilities for media assets (videos, images, audio) and character data. These editors are lazy-loaded to optimize the initial application bundle size and are invoked on-demand through callback mechanisms from the node system.

For information about the node components that invoke these editors, see [Canvas and Node Editor](#5.1). For media storage and upload services, see [Configuration System](#7).

---

## Overview and Architecture

Content editors are React components that operate as overlays or modals, providing focused editing interfaces for specific media types. The platform implements four categories of editors, each optimized for different content types and use cases.

### Editor Categories and Code Splitting

```mermaid
graph TB
    subgraph "Lazy-Loaded Editor Bundles"
        VideoBundle["editor-video chunk<br/>VideoEditor<br/>StoryboardVideoNode<br/>StoryboardEditor<br/>StoryboardTimeline"]
        ImageBundle["editor-image chunk<br/>ImageCropper<br/>SketchEditor"]
        AudioBundle["editor-audio chunk<br/>SonicStudio"]
        CharacterBundle["editor-character chunk<br/>CharacterLibrary<br/>CharacterDetailModal"]
    end
    
    subgraph "Node Components"
        NodeSystem["Node System<br/>MediaContent.tsx<br/>BottomPanel.tsx"]
    end
    
    subgraph "Editor Invocation"
        Callbacks["Callback Props<br/>onOpenVideoEditor<br/>onCrop<br/>onViewCharacter"]
    end
    
    NodeSystem -->|"triggers"| Callbacks
    Callbacks -->|"lazy imports"| VideoBundle
    Callbacks -->|"lazy imports"| ImageBundle
    Callbacks -->|"lazy imports"| AudioBundle
    Callbacks -->|"lazy imports"| CharacterBundle
    
    style VideoBundle fill:#f5f5f5
    style ImageBundle fill:#f5f5f5
    style AudioBundle fill:#f5f5f5
    style CharacterBundle fill:#f5f5f5
```

**Sources:** [vite.config.ts:58-61](), [components/nodes/index.tsx:169-170]()

### Lazy Loading Configuration

The build system separates editors into dedicated chunks to enable on-demand loading:

| Chunk Name | Components | Trigger Context |
|------------|-----------|-----------------|
| `editor-video` | VideoEditor, StoryboardVideoNode, StoryboardEditor, StoryboardTimeline | Video nodes, export operations |
| `editor-image` | ImageCropper, SketchEditor | Image cropping, manual drawing |
| `editor-audio` | SonicStudio | Audio editing, soundtrack creation |
| `editor-character` | CharacterLibrary, CharacterDetailModal | Character management, profile viewing |

**Sources:** [vite.config.ts:58-61]()

---

## Video Editors

### VideoEditor Component

The primary video editing interface provides timeline-based editing with clip management, trimming, and export capabilities using FFmpeg.wasm for client-side video processing.

```mermaid
graph TB
    subgraph "VideoEditor State"
        Videos["videos: VideoSource[]"]
        Clips["clips: TimelineClip[]"]
        Selection["selectedClipId: string | null"]
        Playback["currentTime: number<br/>isPlaying: boolean<br/>duration: number"]
        Processing["isProcessing: boolean<br/>progress: number"]
    end
    
    subgraph "Core Features"
        Timeline["Timeline Management<br/>handleDragStart<br/>handleDrop<br/>Clip reordering"]
        Trimming["Clip Trimming<br/>handleTrim<br/>trimStart/trimEnd"]
        Export["FFmpeg Export<br/>handleExport<br/>Video concatenation"]
        Playback2["Playback Control<br/>togglePlay<br/>handleTimeUpdate"]
    end
    
    subgraph "Data Types"
        VideoSource["VideoSource<br/>id, url, name<br/>duration, sourceNodeId"]
        TimelineClip["TimelineClip<br/>sourceId, startTime<br/>duration, trimStart, trimEnd"]
    end
    
    Videos --> Timeline
    Clips --> Timeline
    Clips --> Trimming
    Selection --> Trimming
    Playback --> Playback2
    Processing --> Export
    
    VideoSource -.defines.-> Videos
    TimelineClip -.defines.-> Clips
```

**Sources:** [components/VideoEditor.tsx:1-400]()

#### VideoEditor Interface

```typescript
interface VideoEditorProps {
  isOpen: boolean;
  onClose: () => void;
  initialVideos: VideoSource[];
  onExport?: (outputUrl: string) => void;
}

interface VideoSource {
  id: string;
  url: string;
  name: string;
  duration?: number;
  sourceNodeId?: string;
}

interface TimelineClip {
  id: string;
  sourceId: string;
  startTime: number;      // Position on timeline (seconds)
  duration: number;       // Display duration (seconds)
  sourceStart: number;    // Start time in source video
  trimStart: number;      // Trim start point (seconds)
  trimEnd: number;        // Trim end point (seconds)
}
```

**Sources:** [components/VideoEditor.tsx:11-29]()

#### Timeline Management

The timeline system manages clip ordering and positioning through drag-and-drop:

**Drag-and-Drop Flow:**
1. `handleDragStart` - Sets `clipId` in drag data transfer
2. `handleDragOver` - Prevents default to enable drop
3. `handleDrop` - Reorders clips and recalculates timeline positions
4. Time offset recalculation ensures continuous timeline

**Sources:** [components/VideoEditor.tsx:145-179]()

#### Trimming System

Clip trimming modifies individual clip boundaries:

```typescript
const handleTrim = (clipId: string, trimStart: number, trimEnd: number) => {
  // Update clip trim points
  // Recalculate clip duration
  // Update subsequent clip positions
  // Adjust total timeline duration
}
```

The trimming operation cascades position updates to maintain timeline continuity.

**Sources:** [components/VideoEditor.tsx:182-212]()

#### FFmpeg.wasm Export Pipeline

Video export uses FFmpeg.wasm for client-side processing:

1. **Initialization**: Load FFmpeg.wasm worker
2. **Progress Tracking**: Update progress through clip iteration
3. **Concatenation**: Combine clips based on timeline order and trim points
4. **Output**: Generate final video file with user-specified format

**Current Status**: Implementation placeholder exists at [components/VideoEditor.tsx:234-263](). Full FFmpeg integration requires:
- Loading `@ffmpeg/ffmpeg` and `@ffmpeg/util`
- Downloading source videos to memory
- Applying trim operations via FFmpeg commands
- Concatenating clips using concat demuxer

**Sources:** [components/VideoEditor.tsx:234-263]()

### StoryboardVideoNode

Referenced in the video editor bundle but implemented separately for storyboard-specific video generation workflows.

**Sources:** [vite.config.ts:58](), [components/nodes/MediaContent.tsx:16](), [components/nodes/MediaContent.tsx:57-79]()

---

## Image Editors

### ImageCropper

Provides image cropping functionality for frames extracted from videos and uploaded images.

**Invocation Pattern:**
```typescript
onCrop?: (
  nodeId: string,
  imageData: string,
  cropArea?: { x: number; y: number; width: number; height: number }
) => void
```

The cropper is invoked through the `onCrop` callback prop passed to node components, typically triggered from video frame extraction or manual image adjustment operations.

**Sources:** [components/nodes/index.tsx:169-170](), [vite.config.ts:59]()

### SketchEditor

Enables manual drawing and annotation on images, particularly useful for storyboard refinement and visual note-taking.

**Bundle:** Part of `editor-image` chunk for co-loading with ImageCropper

**Sources:** [vite.config.ts:59]()

---

## Audio Editor

### SonicStudio

Audio editing component for soundtrack creation, voice-over recording, and audio effect management.

**Bundle:** Isolated in `editor-audio` chunk due to potential audio processing library size

**Invocation Context:**
- AUDIO_GENERATOR node type
- Audio asset management
- Soundtrack composition for video sequences

**Sources:** [vite.config.ts:60](), [components/nodes/index.tsx:169-170]()

---

## Character Editors

### CharacterLibrary

Character management interface providing browsing, searching, and selection of generated characters across the workflow.

**Integration with Character System:**
```mermaid
graph LR
    CharLib["CharacterLibrary"]
    CharDetail["CharacterDetailModal"]
    CharNode["CHARACTER_NODE"]
    Manager["characterGenerationManager"]
    
    CharNode -->|"onViewCharacter"| CharLib
    CharLib -->|"view details"| CharDetail
    CharLib -.reads.-> Manager
    CharDetail -.reads.-> Manager
    
    subgraph "Character Data Flow"
        Manager -->|"profile state"| CharLib
        Manager -->|"expression/threeView"| CharDetail
    end
```

**Callback Interface:**
```typescript
onViewCharacter?: (
  nodeId: string,
  characterName: string
) => void
```

**Sources:** [components/nodes/index.tsx:169-170](), [vite.config.ts:61]()

### CharacterDetailModal

Modal view for displaying complete character profiles including:
- Basic stats and profession information
- Expression sheet (9-grid)
- Three-view reference sheet
- Prompt history (expressionPromptZh/En, threeViewPromptZh/En)

**Data Source:** Reads from `characterGenerationManager` state via `getCharacterState(nodeId, characterName)`

**Sources:** [services/characterGenerationManager.ts:108-110](), [vite.config.ts:61]()

---

## Editor Invocation and Lifecycle

### Callback Propagation Pattern

```mermaid
sequenceDiagram
    participant User
    participant Node as "Node Component"
    participant Callback as "Parent Callback"
    participant Loader as "Dynamic Import"
    participant Editor as "Editor Component"
    
    User->>Node: Click edit action
    Node->>Callback: Invoke callback prop<br/>(onOpenVideoEditor, etc.)
    Callback->>Loader: import('components/Editor')
    Loader-->>Callback: Editor module
    Callback->>Editor: Render with initial data
    Editor->>User: Display modal/overlay
    
    User->>Editor: Perform edits
    Editor->>Callback: onExport/onSave callback
    Callback->>Node: Update node data
    Node->>User: Reflect changes
```

**Sources:** [components/nodes/index.tsx:168-170]()

### Editor Props Interface Pattern

All editors follow a consistent prop interface:

```typescript
interface EditorProps {
  isOpen: boolean;           // Visibility toggle
  onClose: () => void;       // Close handler
  initial[Type]: T[];        // Initial data (videos, images, etc.)
  onExport?: (result: R) => void;  // Result callback
}
```

This pattern enables:
- **Declarative control**: Parent manages visibility state
- **Data initialization**: Pass initial data from node state
- **Result handling**: Receive processed output via callback
- **Cleanup**: Unmount on close for memory efficiency

**Sources:** [components/VideoEditor.tsx:31-36]()

### Lazy Import Strategy

Editors are imported dynamically only when needed:

```typescript
// Typical invocation pattern (not actual code, illustrative)
const handleOpenVideoEditor = async (videos: VideoSource[]) => {
  const { VideoEditor } = await import('../VideoEditor');
  // Render VideoEditor with videos
};
```

This reduces initial bundle size by approximately 200-300KB (combined editors) and improves Time to Interactive (TTI) metrics.

**Sources:** [vite.config.ts:58-61]()

---

## Integration with Media Storage

Editors interact with the media storage service for asset persistence:

```mermaid
graph LR
    Editor["Content Editor"]
    Storage["mediaStorageService<br/>uploadMediaToServer"]
    TencentCOS["Tencent COS"]
    LocalStorage["Browser Storage"]
    
    Editor -->|"processed media"| Storage
    Storage -->|"upload"| TencentCOS
    Storage -->|"cache metadata"| LocalStorage
    
    TencentCOS -.returns.-> Storage
    Storage -.URL.-> Editor
    Editor -->|"onExport(url)"| Node["Node Component"]
```

**Upload Flow:**
1. Editor generates/processes media (e.g., FFmpeg export)
2. Call `uploadMediaToServer(mediaData, { nodeId, type })`
3. Service uploads to Tencent COS
4. Returns server URL
5. Editor invokes `onExport(url)` callback
6. Parent node updates state with URL

**Sources:** [services/mediaStorageService.ts]() (referenced in [components/nodes/MediaContent.tsx:29]()), [services/characterActionHandler.ts:349]()

---

## Editor State Persistence

### Session State (In-Memory)

Editors maintain ephemeral state during editing sessions:
- Timeline clip positions
- Crop selection areas
- Audio waveform zoom levels
- Undo/redo stacks (if implemented)

This state is **not persisted** to node data and is discarded on editor close.

### Export State (Persistent)

Only finalized outputs are persisted:
- Exported video URLs
- Cropped image URLs
- Character profile data
- Audio file URLs

This data flows through `onExport` callbacks into node `data` fields, which are persisted via `useEditorStore`.

**Sources:** [components/VideoEditor.tsx:50-58]()

---

## Performance Considerations

### Bundle Size Impact

| Editor Category | Estimated Size | Lazy Load Trigger |
|----------------|----------------|-------------------|
| editor-video | ~120KB (with FFmpeg.wasm: +2MB) | First video edit action |
| editor-image | ~40KB | First crop/sketch action |
| editor-audio | ~80KB | First audio edit action |
| editor-character | ~30KB | First character view action |

The lazy loading strategy defers ~270KB+ from initial bundle to on-demand loading.

**Sources:** [vite.config.ts:58-61](), [vite.config.ts:69]()

### Memory Management

**VideoEditor Cleanup:**
- `useEffect` cleanup for video blob URLs: [components/VideoEditor.tsx:66-98]()
- Animation frame cancellation: [components/VideoEditor.tsx:132-141]()
- Video element pause on unmount

**General Pattern:**
```typescript
useEffect(() => {
  // Setup editor resources
  return () => {
    // Cleanup: revoke blob URLs, cancel timers, etc.
  };
}, [isOpen]);
```

This prevents memory leaks in long-running editing sessions.

**Sources:** [components/VideoEditor.tsx:66-141]()

---

## Development Guidelines

### Adding a New Editor

1. **Create Component**: `components/NewEditor.tsx` with standard props interface
2. **Register in Build Config**: Add to `vite.config.ts` manualChunks
3. **Add Callback Prop**: Update `NodeProps` interface with `onOpenNewEditor`
4. **Implement Invocation**: Add trigger in node component (MediaContent/BottomPanel)
5. **Test Lazy Loading**: Verify chunk creation in build output

### Editor Best Practices

- **Keep editors self-contained**: Minimize dependencies on global state
- **Use callback props**: Avoid direct store mutations
- **Implement loading states**: Show spinners during dynamic import
- **Handle errors gracefully**: Network failures, invalid inputs
- **Optimize re-renders**: Memoize expensive computations
- **Test with large datasets**: Video timelines with 50+ clips, etc.

**Sources:** [components/VideoEditor.tsx:1-400](), [vite.config.ts:58-66]()

---

# Page: Welcome Screen and UI Effects

# Welcome Screen and UI Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/Galaxy.tsx
- components/WelcomeScreen.tsx
- utils/logger.ts

</details>



This document covers the welcome screen interface and its animated galaxy background that users see when the canvas is empty. The welcome screen serves as the initial entry point to the application, providing visual feedback and branding while no workflow is loaded.

For information about the main canvas interface and node editing, see [Canvas and Node Editor](#5.1). For other UI panels and controls, see [Sidebar and Control Panels](#5.2).

## Overview

The welcome screen system consists of two primary components:

| Component | File | Purpose |
|-----------|------|---------|
| `WelcomeScreen` | [components/WelcomeScreen.tsx:1-90]() | Container component managing visibility, layout, and logo display |
| `Galaxy` | [components/Galaxy.tsx:1-257]() | Canvas-based particle animation rendering the background star field |

The system is designed to provide an engaging visual experience while remaining lightweight and performance-conscious through memoization and conditional rendering.

Sources: [components/WelcomeScreen.tsx:1-90](), [components/Galaxy.tsx:1-257]()

## Component Architecture

**WelcomeScreen Component Structure**

```mermaid
graph TB
    App["App.tsx<br/>Root Orchestrator"]
    UIStore["useUIStore<br/>State Management"]
    WelcomeScreen["WelcomeScreen<br/>React.memo"]
    Galaxy["Galaxy<br/>React.memo"]
    Canvas["Canvas Element<br/>requestAnimationFrame"]
    
    App -->|"visible prop"| WelcomeScreen
    UIStore -->|"canvas empty check"| App
    WelcomeScreen -->|"render when visible"| Galaxy
    Galaxy -->|"creates & manages"| Canvas
    
    WelcomeScreen -->|"renders"| LogoImage["Logo Image<br/>/logo.png"]
    WelcomeScreen -->|"renders"| WelcomeText["Welcome Text<br/>i18n t.welcome"]
    WelcomeScreen -->|"applies"| Transitions["CSS Transitions<br/>opacity/scale"]
```

The `WelcomeScreen` component is conditionally rendered based on the `visible` prop, which is controlled by the parent application based on whether the canvas contains any nodes. The component uses `React.memo` to prevent unnecessary re-renders when the prop doesn't change.

Sources: [components/WelcomeScreen.tsx:21-89]()

## WelcomeScreen Component

### Component Interface

The `WelcomeScreen` component accepts a single prop:

```typescript
interface WelcomeScreenProps {
  visible: boolean;
}
```

When `visible` is `false`, the component returns `null` immediately, preventing any DOM rendering or child component mounting.

Sources: [components/WelcomeScreen.tsx:13-24]()

### Layout and Structure

The welcome screen uses a layered approach with absolute positioning:

| Layer | Z-Index | Content |
|-------|---------|---------|
| Container | 50 | Main flex container with transitions |
| Background | -10 | Galaxy component |
| Content | Default | Logo and welcome text |

The layout is organized as follows:

```mermaid
graph TB
    Container["div.absolute.inset-0<br/>z-50 pointer-events-none"]
    Background["div.absolute.inset-0<br/>-z-10 overflow-hidden"]
    Content["div.flex.flex-col<br/>items-center justify-center"]
    
    Container --> Background
    Container --> Content
    
    Background --> GalaxyComponent["Galaxy Component"]
    
    Content --> LogoSection["Logo Section<br/>div.relative.mb-8"]
    Content --> TextSection["Text Section<br/>div.flex.items-center.gap-4"]
    
    LogoSection --> Logo["img src='/logo.png'<br/>h-40 md:h-52"]
    
    TextSection --> LineLeft["Gradient Line Left<br/>div.h-px.w-16"]
    TextSection --> Text["Welcome Text<br/>span with glow animation"]
    TextSection --> LineRight["Gradient Line Right<br/>div.h-px.w-16"]
```

Sources: [components/WelcomeScreen.tsx:26-86]()

### Visual Effects

**Transition Effects**

The container uses a custom cubic-bezier easing function for smooth transitions:

- **Duration**: 700ms
- **Easing**: `cubic-bezier(0.32, 0.72, 0, 1)`
- **Properties**: opacity and scale
- **States**: 
  - Visible: `opacity-100 scale-100`
  - Hidden: `opacity-0 scale-105`

**Glow Animation**

A custom CSS keyframe animation provides a pulsing glow effect on the welcome text:

```
@keyframes glow {
  0%, 100%: text-shadow with 20px/40px/60px blur radii
  50%:      text-shadow with 30px/60px/90px blur radii
}
```

The animation runs infinitely with a 2-second duration and ease-in-out timing. The glow uses cyan color (`rgba(34, 211, 238, *)`) with varying opacity levels.

Sources: [components/WelcomeScreen.tsx:28-85]()

## Galaxy Animation System

The `Galaxy` component implements a sophisticated particle system that renders an animated star field using the HTML5 Canvas API.

### Configuration Interface

**Galaxy Component Parameters**

```mermaid
graph LR
    GalaxyProps["GalaxyProps Interface"]
    
    GalaxyProps --> Positioning["Positioning<br/>focal: [x, y]<br/>rotation: [x, y]"]
    GalaxyProps --> Animation["Animation<br/>speed: number<br/>starSpeed: number<br/>rotationSpeed: number<br/>disableAnimation: boolean"]
    GalaxyProps --> Appearance["Appearance<br/>density: number<br/>hueShift: number<br/>glowIntensity: number<br/>saturation: number<br/>twinkleIntensity: number<br/>transparent: boolean"]
    GalaxyProps --> Interaction["Interaction<br/>mouseInteraction: boolean<br/>mouseRepulsion: boolean<br/>repulsionStrength: number<br/>autoCenterRepulsion: number"]
```

The component accepts 19 configurable parameters with sensible defaults. The `WelcomeScreen` configures it with specific values optimized for visual impact:

| Parameter | Value | Effect |
|-----------|-------|--------|
| `focal` | `[0.5, 0.5]` | Center point of star field |
| `rotation` | `[1.0, 0.0]` | Rotation vector |
| `starSpeed` | `0.5` | Star drift velocity |
| `density` | `1.2` | Star count multiplier |
| `hueShift` | `280` | Purple-blue color range |
| `speed` | `0.7` | Animation speed multiplier |
| `glowIntensity` | `0.6` | Star glow radius |
| `saturation` | `0.6` | Color saturation |
| `twinkleIntensity` | `0.3` | Brightness variation |
| `repulsionStrength` | `2` | Mouse repulsion force |

Sources: [components/WelcomeScreen.tsx:34-51](), [components/Galaxy.tsx:3-41]()

### Rendering Pipeline

**Galaxy Initialization and Animation Loop**

```mermaid
sequenceDiagram
    participant UseEffect as "useEffect Hook"
    participant Init as "Initialization Phase"
    participant Stars as "Stars Array Generation"
    participant Canvas as "Canvas Creation"
    participant Render as "Render Loop"
    participant RAF as "requestAnimationFrame"
    
    UseEffect->>Init: Component mounted
    Init->>Init: Get container dimensions
    Init->>Init: Calculate starCount = 250 * density
    Init->>Init: Calculate centerX, centerY, maxDist
    
    Init->>Stars: Generate star particles
    loop For each star (i = 0 to starCount)
        Stars->>Stars: Random driftAngle, initialRadius
        Stars->>Stars: Calculate x, y from polar coords
        Stars->>Stars: Random size (biased distribution)
        Stars->>Stars: Store in starsRef.current
    end
    
    Init->>Canvas: Create canvas element
    Canvas->>Canvas: Set width, height
    Canvas->>Canvas: Get 2D context
    Canvas->>Canvas: Append to container
    
    Init->>Render: Start render loop
    
    loop Animation active
        Render->>Render: Clear canvas
        Render->>Render: Increment time += 0.008 * speed
        
        loop For each star
            Render->>Render: Calculate currentRadius += driftOffset
            Render->>Render: Reset star if currentRadius > maxDist
            Render->>Render: Convert polar to cartesian
            Render->>Render: Apply mouse repulsion if enabled
            Render->>Render: Calculate twinkleFactor
            Render->>Render: Create radial gradient
            Render->>Render: Draw glow circle
            Render->>Render: Draw core for large stars
        end
        
        Render->>RAF: Request next frame
        RAF->>Render: Callback
    end
```

Sources: [components/Galaxy.tsx:66-238]()

### Star Particle System

**Star Data Structure**

Each star particle in `starsRef.current` contains:

```typescript
{
  x: number;              // Current X position
  y: number;              // Current Y position
  size: number;           // Star size (0.5-6.0)
  hue: number;            // Color hue (hueShift ± 10)
  brightness: number;     // Base brightness (0.7-1.0)
  twinkle: number;        // Twinkle phase offset
  driftAngle: number;     // Direction from center (radians)
  driftSpeed: number;     // Drift velocity multiplier
  initialRadius: number;  // Starting distance from center
}
```

**Star Size Distribution**

The size calculation uses a biased distribution to create visual variety:
- 85% of stars: Small (0.5-2.5px)
- 15% of stars: Large (2.5-6.0px)

Large stars receive an additional core rendering pass for increased visibility.

Sources: [components/Galaxy.tsx:45-55](), [components/Galaxy.tsx:77-112]()

### Animation Mechanics

**Star Movement Algorithm**

Stars drift outward from the center in a radial pattern:

1. **Calculate current radius**: `initialRadius + (time * driftSpeed * 5)`
2. **Check boundary**: If `currentRadius > maxDist`, reset star to center
3. **Convert to cartesian**: `x = centerX + cos(driftAngle) * currentRadius`
4. **Apply mouse repulsion** (if enabled):
   - Calculate distance to mouse
   - If within 300px range, apply repulsive force
   - Force strength: `pow((300 - dist) / 300, 1.5) * repulsionStrength * 0.8`

Sources: [components/Galaxy.tsx:142-172]()

**Twinkling Effect**

Star brightness varies over time using a sine wave:

```
twinkleFactor = 0.7 + sin(time * 0.3 + star.twinkle) * twinkleIntensity * 0.3
brightness = min(1, star.brightness * twinkleFactor)
```

This creates a subtle pulsing effect with each star on a different phase offset.

Sources: [components/Galaxy.tsx:174-175]()

### Rendering Techniques

**Radial Gradient Rendering**

Each star is rendered using a multi-stop radial gradient for realistic glow:

```
glowSize = star.size * (2 + glowIntensity * 5)
gradient stops:
  0.0: hsla(hue, sat%, bright%, bright)      // Core
  0.4: hsla(hue, sat%, bright*70%, bright*0.4)  // Mid-glow
  1.0: hsla(hue, sat%, bright*40%, 0)          // Outer fade
```

Large stars (size > 1.2) receive an additional solid core circle for enhanced visibility.

Sources: [components/Galaxy.tsx:180-197]()

**Color System**

Colors use HSL with dynamic parameters:
- **Hue**: `hueShift + random(-10, 10)` - Creates color variation around base hue
- **Saturation**: `saturation * 50%` - Configurable color intensity
- **Lightness**: `brightness * [40-100]%` - Varies by gradient stop

Sources: [components/Galaxy.tsx:177-186]()

### Performance Optimizations

**Memoization and Effect Dependencies**

The `Galaxy` component uses `React.memo` to prevent re-renders when props don't change. The main `useEffect` hook has comprehensive dependencies to ensure re-initialization only when necessary:

```typescript
useEffect(() => {
  // Initialization and rendering logic
}, [
  focal, rotation, starSpeed, density, hueShift, disableAnimation, speed,
  mouseInteraction, glowIntensity, saturation, mouseRepulsion, twinkleIntensity,
  rotationSpeed, repulsionStrength, autoCenterRepulsion, handleMouseMove
]);
```

Sources: [components/Galaxy.tsx:23](), [components/Galaxy.tsx:234-238]()

**Responsive Behavior**

A `ResizeObserver` monitors container size changes and updates the canvas dimensions dynamically. When resized, it triggers a re-render without recreating the entire star field, preserving performance.

Sources: [components/Galaxy.tsx:207-215]()

**Animation Cleanup**

The component properly cancels animation frames and disconnects observers on unmount to prevent memory leaks:

```typescript
return () => {
  if (animationId) {
    cancelAnimationFrame(animationId);
  }
  resizeObserver.disconnect();
  // Remove event listeners
};
```

Sources: [components/Galaxy.tsx:223-233]()

## Integration with Main Application

**Visibility Control Flow**

```mermaid
graph TB
    EditorStore["useEditorStore<br/>nodes: AppNode[]"]
    AppComponent["App Component"]
    CanvasEmpty["Canvas Empty Check<br/>nodes.length === 0"]
    WelcomeVisible["visible prop"]
    WelcomeScreen["WelcomeScreen Component"]
    
    EditorStore -->|"subscribe to nodes"| AppComponent
    AppComponent -->|"evaluate"| CanvasEmpty
    CanvasEmpty -->|"boolean result"| WelcomeVisible
    WelcomeVisible -->|"passed as prop"| WelcomeScreen
    
    WelcomeScreen -->|"if visible === false"| EarlyReturn["return null<br/>No DOM rendering"]
    WelcomeScreen -->|"if visible === true"| RenderUI["Render UI<br/>Galaxy + Logo + Text"]
```

The welcome screen is automatically shown when the canvas has no nodes and hidden when the user adds their first node. This provides a seamless transition between the empty state and active workflow editing.

Sources: [components/WelcomeScreen.tsx:21-24]()

## Internationalization

The welcome text uses the `useLanguage` hook from the i18n system to support multiple languages:

```typescript
const { t } = useLanguage();
// ...
<span>{t.welcome}</span>
```

This allows the welcome message to adapt to the user's selected language without requiring component changes.

Sources: [components/WelcomeScreen.tsx:22](), [components/WelcomeScreen.tsx:67]()

## CSS Animation Details

**Welcome Text Glow**

The glow effect uses three layered text shadows with increasing blur radii and decreasing opacity:

| Time | Shadow 1 | Shadow 2 | Shadow 3 |
|------|----------|----------|----------|
| 0%, 100% | 20px blur, 0.3 opacity | 40px blur, 0.2 opacity | 60px blur, 0.1 opacity |
| 50% | 30px blur, 0.6 opacity | 60px blur, 0.4 opacity | 90px blur, 0.2 opacity |

The animation creates a breathing effect that draws attention to the welcome message while maintaining visual elegance.

Sources: [components/WelcomeScreen.tsx:72-84]()

**Container Transitions**

The container uses Tailwind's transition utilities with a custom cubic-bezier timing function for professional-feeling animations. The pointer-events-none class prevents the welcome screen from interfering with UI interactions when fading out.

Sources: [components/WelcomeScreen.tsx:28-30]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-desktop.yml
- README.md
- scripts/build-server.js
- src-tauri/src/lib.rs
- src-tauri/tauri.conf.json

</details>



This document provides an overview of the Tauri-based desktop application architecture for AIYOU. It covers the application structure, runtime environment, and how the various components (Rust backend, Node.js sidecar, React frontend) integrate to create a native desktop experience.

For detailed information about the build process and automated releases, see [Build System and CI/CD](#6.1). For the Node.js server implementation, see [Sidecar Server Architecture](#6.2). For platform-specific packaging details, see [Platform-Specific Implementation](#6.3).

## Application Architecture

AIYOU is distributed as a native desktop application using Tauri, which wraps a React frontend in a Rust-based WebView container. The application follows a three-layer architecture where the Tauri runtime manages both the UI and a Node.js sidecar server process.

**Desktop Application Architecture**

```mermaid
graph TB
    subgraph TauriApp["Tauri Application Process"]
        RustBackend["lib.rs<br/>Tauri Runtime"]
        WebView["WebView Container<br/>React Frontend (dist/)"]
        ShellPlugin["tauri_plugin_shell<br/>Process Manager"]
    end
    
    subgraph SidecarProcess["Sidecar Process (Port 3001)"]
        NodeExe["Node.js Executable"]
        ServerBundle["server-bundle.cjs<br/>Express Application"]
        SQLite["better-sqlite3<br/>Native Module"]
    end
    
    subgraph BuildArtifacts["Build Artifacts"]
        WindowsExe["AIYOU.exe<br/>Windows NSIS Installer"]
        MacDMG["AIYOU.dmg<br/>macOS Installer"]
        BinariesDir["binaries/<br/>Sidecar + Resources"]
    end
    
    RustBackend -->|"spawn()"| ShellPlugin
    ShellPlugin -->|"sidecar command"| NodeExe
    NodeExe -->|"execute"| ServerBundle
    ServerBundle -->|"require()"| SQLite
    
    RustBackend -->|"health check<br/>localhost:3001/api/health"| ServerBundle
    WebView -->|"API requests<br/>localhost:3001/api/*"| ServerBundle
    
    RustBackend -.package.-> WindowsExe
    RustBackend -.package.-> MacDMG
    BinariesDir -.include.-> WindowsExe
    BinariesDir -.include.-> MacDMG
```

Sources: [src-tauri/src/lib.rs:1-125](), [src-tauri/tauri.conf.json:1-66](), [scripts/build-server.js:1-154]()

## Tauri Configuration

The application is configured through `tauri.conf.json`, which defines the application metadata, window properties, bundle settings, and plugin configurations.

| Configuration Aspect | Details |
|---------------------|---------|
| **Product Name** | `AIYOU` |
| **Identifier** | `com.aiyou.app` |
| **Window Dimensions** | 1400×900 (min: 1024×768) |
| **Frontend Source** | Dev: `http://localhost:5173`, Prod: `../dist` |
| **Bundle Targets** | All platforms (Windows NSIS, macOS DMG/app) |
| **External Binary** | `binaries/aiyou-server` (sidecar executable) |
| **Resources** | `server-bundle.cjs`, `node_modules/**/*` |

The configuration specifies the sidecar executable through the `externalBin` field and shell plugin scope [src-tauri/tauri.conf.json:39-63](). The sidecar name `aiyou-server` is resolved to platform-specific executables during build (e.g., `aiyou-server-x86_64-pc-windows-msvc.exe` on Windows).

Sources: [src-tauri/tauri.conf.json:1-66]()

## Application Lifecycle

**Startup and Health Check Sequence**

```mermaid
sequenceDiagram
    participant User
    participant TauriApp as "Tauri App<br/>(lib.rs)"
    participant ShellPlugin as "Shell Plugin"
    participant Sidecar as "Sidecar Process<br/>(aiyou-server)"
    participant HealthEndpoint as "Health Endpoint<br/>/api/health"
    participant Frontend as "WebView<br/>(React App)"
    
    User->>TauriApp: Launch application
    TauriApp->>TauriApp: setup() hook
    TauriApp->>ShellPlugin: resolve resource_dir
    TauriApp->>ShellPlugin: sidecar("aiyou-server")
    
    alt Windows Platform
        ShellPlugin->>Sidecar: spawn node.exe server-bundle.cjs
    else macOS/Linux Platform
        ShellPlugin->>Sidecar: spawn shell script wrapper
    end
    
    TauriApp->>TauriApp: Store child PID
    TauriApp->>TauriApp: Spawn log receiver
    
    loop Health Check (60 attempts × 500ms)
        TauriApp->>HealthEndpoint: GET localhost:3001/api/health
        alt Success
            HealthEndpoint-->>TauriApp: 200 OK
            TauriApp->>TauriApp: Server ready
        else Timeout/Error
            HealthEndpoint-->>TauriApp: Error
            TauriApp->>TauriApp: Sleep 500ms, retry
        end
    end
    
    TauriApp->>Frontend: Load WebView (localhost:3001 or file://)
    Frontend->>Sidecar: API requests
    User->>Frontend: Interact with application
```

Sources: [src-tauri/src/lib.rs:30-120]()

The Rust backend spawns the sidecar process during the `setup()` hook [src-tauri/src/lib.rs:30-31]() and performs a health check loop that polls `http://localhost:3001/api/health` up to 60 times with 500ms intervals [src-tauri/src/lib.rs:94-112](). This ensures the server is fully operational before the frontend loads.

## Runtime Environment

The Tauri runtime manages several critical aspects of the application environment:

**Environment Variables**

The sidecar process is launched with specific environment variables configured in Rust:

- `NODE_PATH`: Set to `{resource_dir}/binaries/node_modules` to resolve native modules [src-tauri/src/lib.rs:59]()
- `DB_CLIENT`: Set to `sqlite` for database client selection [src-tauri/src/lib.rs:60]()

On Windows, the sidecar receives `server-bundle.cjs` as a command-line argument since the executable is a copy of `node.exe` [src-tauri/src/lib.rs:51-55]().

**Resource Directory Resolution**

The Tauri application resolves the resource directory differently in development vs production:

- **Development**: `src-tauri/binaries/` directory
- **Production (macOS)**: `Contents/Resources/binaries/` within the `.app` bundle
- **Production (Windows)**: Adjacent to the executable in the installation directory

Sources: [src-tauri/src/lib.rs:37-42]()

## Application Bundle Structure

**Windows Bundle Structure**

```
AIYOU/
├── AIYOU.exe                          (Tauri application)
├── binaries/
│   ├── aiyou-server-*.exe             (Node.exe copy)
│   ├── server-bundle.cjs              (Express server bundle)
│   ├── .env                           (Environment configuration)
│   └── node_modules/
│       └── better-sqlite3/            (Native SQLite module)
└── resources/                         (Icons, assets)
```

**macOS Bundle Structure**

```
AIYOU.app/
├── Contents/
│   ├── MacOS/
│   │   ├── AIYOU                      (Tauri executable)
│   │   └── aiyou-server-*             (Shell script sidecar)
│   ├── Resources/
│   │   ├── binaries/
│   │   │   ├── server-bundle.cjs      (Express server bundle)
│   │   │   ├── .env                   (Environment configuration)
│   │   │   └── node_modules/
│   │   │       └── better-sqlite3/    (Native SQLite module)
│   │   └── icons/
│   └── Info.plist
```

The bundle structure varies by platform due to operating system conventions. macOS follows the standard `.app` bundle format with binaries in `MacOS/` and resources in `Resources/`, while Windows uses a flat directory structure.

Sources: [scripts/build-server.js:115-145](), [src-tauri/tauri.conf.json:29-52]()

## Development vs Production Modes

**Development Mode**

In development, the application runs with:

- **Frontend**: Vite dev server at `http://localhost:5173` with HMR [src-tauri/tauri.conf.json:7-8]()
- **Backend**: Manually started Node.js server at `http://localhost:3001`
- **Tauri**: Launches via `pnpm tauri dev` command [src-tauri/tauri.conf.json:7]()
- **No sidecar**: Developer runs backend separately for easier debugging

**Production Mode**

In production, the application runs with:

- **Frontend**: Static files bundled in `dist/` directory loaded via `file://` protocol [src-tauri/tauri.conf.json:10]()
- **Backend**: Sidecar process automatically spawned by Tauri runtime [src-tauri/src/lib.rs:34-91]()
- **Single executable**: All components packaged into platform-specific installer
- **Health monitoring**: Rust backend verifies sidecar availability before showing UI

Sources: [src-tauri/tauri.conf.json:6-10](), [src-tauri/src/lib.rs:30-120]()

## State Management

The Tauri runtime maintains application state through the `ServerState` struct, which tracks the spawned sidecar process:

```rust
struct ServerState {
    child_id: Mutex<Option<u32>>,
}
```

This state is managed by Tauri and accessible to command handlers via the `app.state::<ServerState>()` API [src-tauri/src/lib.rs:5-7](). The child PID is stored after spawning to enable proper cleanup on application termination [src-tauri/src/lib.rs:65-66]().

**Command Handlers**

The Rust backend exposes a single Tauri command for frontend-to-backend communication:

- `check_server_health()`: Async function that pings the health endpoint and returns server status [src-tauri/src/lib.rs:9-21]()

This command is registered via `tauri::generate_handler![]` macro [src-tauri/src/lib.rs:121]() and can be invoked from the frontend JavaScript using the Tauri API.

Sources: [src-tauri/src/lib.rs:5-29]()

## Logging and Error Handling

The Tauri runtime spawns a dedicated async task to consume sidecar stdout/stderr streams [src-tauri/src/lib.rs:69-91]():

| Event Type | Handler | Purpose |
|-----------|---------|---------|
| `CommandEvent::Stdout` | Print to console with `[server]` prefix | Monitor normal operation |
| `CommandEvent::Stderr` | Print to stderr with `[server:err]` prefix | Capture error messages |
| `CommandEvent::Terminated` | Log exit code and signal | Detect abnormal termination |

If the health check fails after 60 attempts (30 seconds total), the application prints an error message but does not terminate [src-tauri/src/lib.rs:114-116](). This allows for manual troubleshooting while the UI loads.

Sources: [src-tauri/src/lib.rs:69-116]()

## Plugin System

AIYOU uses the `tauri_plugin_shell` plugin to manage the sidecar process [src-tauri/src/lib.rs:2](), [src-tauri/tauri.conf.json:53-64]():

**Shell Plugin Configuration**

```json
{
  "plugins": {
    "shell": {
      "open": true,
      "scope": [
        {
          "name": "aiyou-server",
          "cmd": "binaries/aiyou-server",
          "args": true
        }
      ]
    }
  }
}
```

The scope configuration grants permission to execute the `aiyou-server` binary with arbitrary arguments [src-tauri/tauri.conf.json:56-62](). This is required for the Windows platform where command-line arguments specify the server bundle path.

Sources: [src-tauri/tauri.conf.json:53-64](), [src-tauri/src/lib.rs:1-2]()

## Security Considerations

The application configures a `null` Content Security Policy to allow all resources [src-tauri/tauri.conf.json:25-27](). This is necessary because:

1. The React frontend loads from `localhost:3001` in production (served by sidecar)
2. External AI APIs require unrestricted fetch permissions
3. Dynamic media URLs from cloud storage need to be loadable

For local-first operation, all sensitive API keys are stored in browser LocalStorage rather than being embedded in the binary, maintaining security even with relaxed CSP.

Sources: [src-tauri/tauri.conf.json:25-27]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-desktop.yml
- package.json
- scripts/build-server.js
- src-tauri/src/lib.rs
- src-tauri/tauri.conf.json
- utils/nodeHelpers.test.ts
- utils/nodeValidation.test.ts
- vitest.config.ts

</details>



This document covers the build pipeline and continuous integration/deployment system that packages AIYOU as a desktop application. It explains the multi-stage build process (frontend, server sidecar, Tauri wrapper), the GitHub Actions workflow that automates builds for Windows and macOS, and the configuration that controls bundling behavior.

For information about how the sidecar server runs at application startup, see [Sidecar Server Architecture](#6.2). For platform-specific implementation details of the packaged application structure, see [Platform-Specific Implementation](#6.3).

## Build Pipeline Overview

AIYOU uses a three-stage build process that produces platform-native desktop applications:

**Build Pipeline Architecture**

```mermaid
graph TB
    subgraph "Stage 1: Frontend Build"
        ViteBuild["pnpm build"]
        ViteConfig["vite.config.ts"]
        DistOutput["dist/ directory<br/>(React SPA)"]
    end
    
    subgraph "Stage 2: Server Bundling"
        BuildServerScript["scripts/build-server.js"]
        ServerDeps["server/node_modules"]
        EsbuildBundle["esbuild bundler"]
        ServerBundle["src-tauri/binaries/server-bundle.cjs"]
        BetterSqlite["src-tauri/binaries/node_modules/better-sqlite3"]
        SidecarExecutable["Platform sidecar:<br/>aiyou-server-{target}"]
    end
    
    subgraph "Stage 3: Tauri Packaging"
        TauriConf["src-tauri/tauri.conf.json"]
        TauriBuild["pnpm tauri build"]
        RustBackend["src-tauri/src/lib.rs"]
        WindowsInstaller["Windows NSIS installer<br/>(.exe)"]
        MacOSInstaller["macOS DMG<br/>(.dmg)"]
    end
    
    ViteBuild --> DistOutput
    DistOutput --> TauriBuild
    
    BuildServerScript --> ServerDeps
    BuildServerScript --> EsbuildBundle
    EsbuildBundle --> ServerBundle
    BuildServerScript --> BetterSqlite
    BuildServerScript --> SidecarExecutable
    
    ServerBundle --> TauriBuild
    SidecarExecutable --> TauriBuild
    TauriConf --> TauriBuild
    RustBackend --> TauriBuild
    
    TauriBuild --> WindowsInstaller
    TauriBuild --> MacOSInstaller
```

Sources: [package.json:15-24](), [scripts/build-server.js:38-148](), [src-tauri/tauri.conf.json:6-10]()

The build produces self-contained installers that include the React frontend, Node.js sidecar server, and all dependencies. No external runtime is required.

## Build Scripts and Commands

The root `package.json` defines the build commands:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `vite` | Start development server (port 5173) |
| `build` | `vite build` | Build frontend to `dist/` |
| `tauri:build-server` | `node scripts/build-server.js` | Bundle Express server as sidecar |
| `tauri:build` | `pnpm tauri:build-server && tauri build` | Full production build |
| `test` | `vitest run` | Run unit tests |
| `test:coverage` | `vitest run --coverage` | Generate coverage report |

Sources: [package.json:15-24]()

The development workflow uses `pnpm dev` to run Vite with HMR. The production workflow executes `tauri:build` which chains the server bundling and Tauri packaging steps.

## Server Bundling Process

The `scripts/build-server.js` script bundles the Express backend into a single executable sidecar using esbuild:

**Server Build Flow**

```mermaid
graph LR
    ServerEntry["server/index.js<br/>(Express app)"]
    EsbuildAPI["esbuild.build()"]
    SingleBundle["server-bundle.cjs<br/>(CJS format, node20)"]
    
    BetterSqliteNative["better-sqlite3<br/>(native addon)"]
    CopyNative["fs.cpSync()"]
    BinariesDir["src-tauri/binaries/node_modules/"]
    
    NodeExe["process.execPath<br/>(node.exe)"]
    ShellScript["Shell script wrapper<br/>(macOS/Linux)"]
    
    PlatformSidecar["aiyou-server-{target}<br/>(.exe on Windows)"]
    
    ServerEntry --> EsbuildAPI
    EsbuildAPI --> SingleBundle
    
    BetterSqliteNative --> CopyNative
    CopyNative --> BinariesDir
    
    NodeExe --> PlatformSidecar
    ShellScript --> PlatformSidecar
    
    SingleBundle --> PlatformSidecar
```

Sources: [scripts/build-server.js:49-74](), [scripts/build-server.js:78-89](), [scripts/build-server.js:112-145]()

### esbuild Configuration

The server is bundled using esbuild's JavaScript API with the following configuration:

```javascript
// scripts/build-server.js:53-74
await esbuild.build({
  entryPoints: [path.join(SERVER_DIR, 'index.js')],
  bundle: true,
  platform: 'node',
  target: 'node20',
  format: 'cjs',
  outfile: bundlePath,
  external: [
    'better-sqlite3',
    'mysql', 'mysql2', 'pg-query-stream', 'tedious', 'sqlite3', 'oracledb',
  ],
  banner: {
    js: [
      '// ESM compatibility shim for CJS bundle',
      'const __importMetaUrl = require("url").pathToFileURL(__filename).href;',
    ].join('\n'),
  },
  define: {
    'import.meta.url': '__importMetaUrl',
  },
});
```

Sources: [scripts/build-server.js:53-74]()

Key aspects:
- **Target**: Node.js 20 CJS format
- **External modules**: `better-sqlite3` is excluded because it's a native addon that must be copied separately
- **ESM compatibility**: Defines `import.meta.url` shim for CJS environment
- **Database drivers**: Optional Knex drivers are externalized (not installed)

### Platform-Specific Sidecar Creation

The script detects the build platform and creates appropriate sidecar executables:

**Target Triple Detection and Sidecar Creation**

```mermaid
graph TB
    GetTriple["getTargetTriple()<br/>Parse rustc -vV output"]
    WindowsTarget{"Contains 'windows'?"}
    DarwinTarget{"Contains 'apple-darwin'?"}
    
    CopyNodeExe["Copy process.execPath<br/>to aiyou-server-{target}.exe"]
    CreateShellScript["Write shell script<br/>aiyou-server-{target}"]
    ChmodScript["fs.chmodSync(0o755)"]
    
    UniversalTargets["Add universal-apple-darwin<br/>+ aarch64/x86_64 variants"]
    
    GetTriple --> WindowsTarget
    GetTriple --> DarwinTarget
    
    WindowsTarget -->|Yes| CopyNodeExe
    WindowsTarget -->|No| DarwinTarget
    
    DarwinTarget -->|Yes| UniversalTargets
    DarwinTarget -->|No| CreateShellScript
    
    UniversalTargets --> CreateShellScript
    CreateShellScript --> ChmodScript
```

Sources: [scripts/build-server.js:24-36](), [scripts/build-server.js:112-145]()

On **Windows**, the sidecar is a copy of `node.exe`. The Rust code passes `server-bundle.cjs` as an argument when spawning it ([src-tauri/src/lib.rs:50-55]()).

On **macOS/Linux**, the sidecar is a shell script that locates the bundle and executes it with `node`:

```bash
# scripts/build-server.js:126-139
#!/bin/sh
DIR="$(cd "$(dirname "$0")" && pwd)"
BUNDLE="$DIR/server-bundle.cjs"
if [ ! -f "$BUNDLE" ]; then
  BUNDLE="$DIR/../Resources/binaries/server-bundle.cjs"
fi
if [ -z "$NODE_PATH" ]; then
  export NODE_PATH="$DIR/node_modules"
fi
if [ -z "$DB_CLIENT" ]; then
  export DB_CLIENT=sqlite
fi
exec node "$BUNDLE" "$@"
```

Sources: [scripts/build-server.js:126-139]()

The shell script handles path resolution for both development mode (binaries in `src-tauri/binaries/`) and production mode (inside the `.app` bundle's `Resources` directory).

### Native Module Handling

`better-sqlite3` is a native Node.js addon that cannot be bundled by esbuild. The build script copies it manually:

```javascript
// scripts/build-server.js:78-89
const sqliteModuleSrc = path.join(SERVER_DIR, 'node_modules', 'better-sqlite3');
const sqliteModuleDst = path.join(BINARIES_DIR, 'node_modules', 'better-sqlite3');
if (fs.existsSync(sqliteModuleSrc)) {
  console.log('[build-server] Copying better-sqlite3 native module...');
  fs.mkdirSync(path.dirname(sqliteModuleDst), { recursive: true });
  if (fs.existsSync(sqliteModuleDst)) {
    fs.rmSync(sqliteModuleDst, { recursive: true });
  }
  fs.cpSync(sqliteModuleSrc, sqliteModuleDst, { recursive: true });
}
```

Sources: [scripts/build-server.js:78-89]()

This ensures the platform-specific `.node` binary is included in the final bundle. The `NODE_PATH` environment variable points to this directory at runtime.

## Tauri Configuration

The `src-tauri/tauri.conf.json` defines bundling behavior:

**Tauri Bundle Configuration**

```mermaid
graph TB
    TauriConf["tauri.conf.json"]
    
    subgraph "Build Settings"
        DevCommand["beforeDevCommand:<br/>pnpm dev"]
        DevURL["devUrl:<br/>http://localhost:5173"]
        BuildCommand["beforeBuildCommand:<br/>pnpm build"]
        FrontendDist["frontendDist:<br/>../dist"]
    end
    
    subgraph "Bundle Settings"
        ExternalBin["externalBin:<br/>binaries/aiyou-server"]
        Resources["resources:<br/>- server-bundle.cjs<br/>- node_modules/**/*"]
        Icons["icon: [PNG, ICNS, ICO]"]
        WindowsNSIS["windows.nsis.installMode:<br/>both"]
        MacOSMinVersion["macOS.minimumSystemVersion:<br/>10.15"]
    end
    
    subgraph "Shell Plugin"
        ShellScope["scope:<br/>- name: aiyou-server<br/>- cmd: binaries/aiyou-server"]
    end
    
    TauriConf --> DevCommand
    TauriConf --> BuildCommand
    TauriConf --> ExternalBin
    TauriConf --> Resources
    TauriConf --> Icons
    TauriConf --> WindowsNSIS
    TauriConf --> MacOSMinVersion
    TauriConf --> ShellScope
```

Sources: [src-tauri/tauri.conf.json:6-10](), [src-tauri/tauri.conf.json:39-43](), [src-tauri/tauri.conf.json:54-62]()

Key configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| `externalBin` | `binaries/aiyou-server` | Marks sidecar as external binary to include |
| `resources` | `server-bundle.cjs`, `node_modules/**/*` | Additional files to bundle |
| `windows.nsis.installMode` | `both` | Allow per-user or system-wide installation |
| `macOS.minimumSystemVersion` | `10.15` | macOS Catalina minimum |
| `shell.scope` | `aiyou-server` command | Whitelist sidecar for shell plugin |

Sources: [src-tauri/tauri.conf.json:29-63]()

The `shell.scope` configuration allows the Rust code to spawn the sidecar using Tauri's `shell.sidecar()` API ([src-tauri/src/lib.rs:46-48]()).

## CI/CD Workflow

The GitHub Actions workflow `.github/workflows/build-desktop.yml` automates builds for both platforms:

**GitHub Actions Workflow Structure**

```mermaid
graph TB
    Trigger["Trigger:<br/>- push tags v*<br/>- workflow_dispatch"]
    
    subgraph "build-windows Job"
        WinRunner["runs-on: windows-latest"]
        WinSetupPnpm["Setup pnpm@10"]
        WinSetupNode["Setup Node.js 20"]
        WinInstallRust["Install Rust toolchain"]
        WinRustCache["Rust cache: src-tauri -> target"]
        WinInstallFE["pnpm install (root)"]
        WinInstallServer["pnpm install (server/)"]
        WinBuildServer["node scripts/build-server.js"]
        WinVerifySidecar["Verify .exe sidecar"]
        WinBuildFrontend["pnpm build"]
        WinBuildTauri["pnpm tauri build --verbose"]
        WinUploadArtifact["Upload artifact:<br/>windows-installer"]
        WinRelease["Create GitHub release (draft)<br/>if tag v*"]
    end
    
    subgraph "build-macos Job"
        MacRunner["runs-on: macos-latest"]
        MacSetupPnpm["Setup pnpm@10"]
        MacSetupNode["Setup Node.js 20"]
        MacInstallRust["Install Rust:<br/>aarch64-apple-darwin<br/>x86_64-apple-darwin"]
        MacRustCache["Rust cache: src-tauri -> target"]
        MacInstallFE["pnpm install (root)"]
        MacInstallServer["pnpm install (server/)"]
        MacBuildServer["node scripts/build-server.js"]
        MacBuildFrontend["pnpm build"]
        MacBuildTauri["pnpm tauri build<br/>--target universal-apple-darwin"]
        MacUploadArtifact["Upload artifact:<br/>macos-installer"]
        MacRelease["Create GitHub release (draft)<br/>if tag v*"]
    end
    
    Trigger --> WinRunner
    Trigger --> MacRunner
    
    WinRunner --> WinSetupPnpm --> WinSetupNode --> WinInstallRust --> WinRustCache
    WinRustCache --> WinInstallFE --> WinInstallServer --> WinBuildServer
    WinBuildServer --> WinVerifySidecar --> WinBuildFrontend --> WinBuildTauri
    WinBuildTauri --> WinUploadArtifact --> WinRelease
    
    MacRunner --> MacSetupPnpm --> MacSetupNode --> MacInstallRust --> MacRustCache
    MacRustCache --> MacInstallFE --> MacInstallServer --> MacBuildServer
    MacBuildServer --> MacBuildFrontend --> MacBuildTauri
    MacBuildTauri --> MacUploadArtifact --> MacRelease
```

Sources: [.github/workflows/build-desktop.yml:3-7](), [.github/workflows/build-desktop.yml:13-79](), [.github/workflows/build-desktop.yml:80-134]()

### Workflow Triggers

The workflow runs on:
- **Tag push**: Any tag matching `v*` pattern
- **Manual dispatch**: Via GitHub UI using `workflow_dispatch`

Sources: [.github/workflows/build-desktop.yml:3-7]()

### Job: build-windows

Builds the Windows NSIS installer on `windows-latest` runner:

```yaml
# .github/workflows/build-desktop.yml:44-45
- name: Build server sidecar
  run: node scripts/build-server.js
```

```yaml
# .github/workflows/build-desktop.yml:47-52
- name: Verify sidecar files
  run: |
    dir src-tauri\binaries\ /b
    echo ---
    dir src-tauri\binaries\aiyou-server-*.exe /b 2>nul || echo "No .exe sidecar found"
  shell: cmd
```

```yaml
# .github/workflows/build-desktop.yml:58
- name: Build Tauri app
  run: pnpm tauri build --verbose 2>&1
```

Sources: [.github/workflows/build-desktop.yml:44-58]()

The Windows job verifies the `.exe` sidecar was created before proceeding to Tauri build. Output artifacts are located at:

```
src-tauri/target/release/bundle/nsis/*.exe
```

Sources: [.github/workflows/build-desktop.yml:71]()

### Job: build-macos

Builds a Universal macOS DMG on `macos-latest` runner:

```yaml
# .github/workflows/build-desktop.yml:96-99
- name: Install Rust
  uses: dtolnay/rust-toolchain@stable
  with:
    targets: aarch64-apple-darwin,x86_64-apple-darwin
```

```yaml
# .github/workflows/build-desktop.yml:119-120
- name: Build Tauri app (Universal)
  run: pnpm tauri build --target universal-apple-darwin
```

Sources: [.github/workflows/build-desktop.yml:96-120]()

The macOS job installs both ARM64 and x86_64 Rust targets, then builds a universal binary that runs on both Apple Silicon and Intel Macs. Output artifacts:

```
src-tauri/target/universal-apple-darwin/release/bundle/dmg/*.dmg
```

Sources: [.github/workflows/build-desktop.yml:126]()

### Caching Strategy

Both jobs use caching to speed up builds:

```yaml
# .github/workflows/build-desktop.yml:27
cache: 'pnpm'
```

```yaml
# .github/workflows/build-desktop.yml:32-35
- name: Rust cache
  uses: swatinem/rust-cache@v2
  with:
    workspaces: src-tauri -> target
```

Sources: [.github/workflows/build-desktop.yml:24-35]()

- **pnpm cache**: Caches `node_modules` based on lockfile
- **Rust cache**: Caches `src-tauri/target` directory for faster recompilation

### Release Automation

If the workflow is triggered by a version tag, it creates a GitHub release:

```yaml
# .github/workflows/build-desktop.yml:73-78
- name: Create or update release
  if: success() && startsWith(github.ref, 'refs/tags/')
  uses: softprops/action-gh-release@v2
  with:
    draft: true
    files: src-tauri/target/release/bundle/nsis/*.exe
```

Sources: [.github/workflows/build-desktop.yml:73-78](), [.github/workflows/build-desktop.yml:128-133]()

Releases are created as **drafts** to allow manual review before publishing. Both Windows `.exe` and macOS `.dmg` files are attached.

## Build Output Structure

The build process produces platform-specific bundles with different structures:

**Windows Bundle Contents**

```
AIYOU_Setup_0.1.0.exe (NSIS installer)
└─ Installs to: C:\Program Files\AIYOU\ or ~\AppData\Local\AIYOU\
   ├─ AIYOU.exe (Tauri WebView app)
   ├─ binaries/
   │  ├─ aiyou-server-x86_64-pc-windows-msvc.exe (node.exe copy)
   │  ├─ server-bundle.cjs
   │  └─ node_modules/
   │     └─ better-sqlite3/
   └─ resources/ (frontend assets)
```

**macOS Bundle Contents**

```
AIYOU_0.1.0_universal.dmg
└─ AIYOU.app/
   ├─ Contents/
   │  ├─ MacOS/
   │  │  ├─ AIYOU (Tauri executable)
   │  │  └─ aiyou-server-universal-apple-darwin (shell script)
   │  └─ Resources/
   │     ├─ binaries/
   │     │  ├─ server-bundle.cjs
   │     │  └─ node_modules/
   │     │     └─ better-sqlite3/
   │     └─ (frontend assets)
```

Sources: [src-tauri/tauri.conf.json:39-43](), [scripts/build-server.js:126-139]()

The key difference is sidecar location:
- **Windows**: Sidecar in `binaries/` next to the executable
- **macOS**: Sidecar in `Contents/MacOS/`, bundle in `Contents/Resources/binaries/`

The shell script in `build-server.js` handles both paths ([scripts/build-server.js:128-130]()).

## Testing Configuration

The project uses Vitest for unit testing with coverage support:

```typescript
// vitest.config.ts:5-14
test: {
  globals: true,
  environment: 'jsdom',
  setupFiles: [],
  include: ['**/*.test.{ts,tsx}'],
  coverage: {
    provider: 'v8',
    reporter: ['text', 'lcov'],
    include: ['utils/**', 'hooks/**', 'stores/**', 'services/**'],
  },
}
```

Sources: [vitest.config.ts:5-14]()

Test commands:
- `pnpm test`: Run all tests once
- `pnpm test:watch`: Run tests in watch mode
- `pnpm test:coverage`: Generate coverage reports

Coverage is tracked for utility functions, hooks, stores, and services. Frontend components are not currently included in coverage targets.

## Development vs Production Builds

The build system supports two modes:

| Mode | Command | Frontend | Backend | Tauri |
|------|---------|----------|---------|-------|
| **Development** | `pnpm dev` | Vite dev server (HMR) | `server/index.js` directly | Webview loads `localhost:5173` |
| **Production** | `pnpm tauri:build` | Static `dist/` bundle | `server-bundle.cjs` | Native installer with embedded webview |

Sources: [package.json:16-24](), [src-tauri/tauri.conf.json:7-10]()

In development mode:
- Frontend runs on Vite dev server with hot reload
- Backend runs unbundled with `node server/index.js`
- Tauri webview points to `http://localhost:5173`

In production mode:
- Frontend is pre-built to `dist/`
- Backend is bundled into single `.cjs` file
- Tauri webview loads from `tauri://localhost`
- Sidecar spawns automatically on app launch

The production build is fully self-contained with no external dependencies required.

---

# Page: Sidecar Server Architecture

# Sidecar Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-desktop.yml
- scripts/build-server.js
- server/index.js
- services/soraProviders/sutuProvider.ts
- services/soraProviders/yunwuProvider.ts
- services/soraService.ts
- src-tauri/src/lib.rs
- src-tauri/tauri.conf.json

</details>



The **Sidecar Server** is a Node.js Express application that runs alongside the Tauri desktop application, providing backend services for API proxying, file uploads, and cloud storage integration. It runs on `localhost:3001` (or `3002` in some configurations) and is automatically spawned, monitored, and terminated by the Tauri runtime.

For information about the overall desktop application structure, see [Desktop Application](#6). For details on the build and deployment pipeline, see [Build System and CI/CD](#6.1).

## Architecture Overview

The sidecar server follows a dual-purpose architecture: it acts as both a **backend API proxy** (forwarding requests to third-party AI services) and a **file upload handler** (managing media uploads to Tencent COS). This design isolates API keys and credentials from the frontend, provides CORS handling, and enables comprehensive request logging.

**Sidecar Server High-Level Architecture**

```mermaid
graph TB
    subgraph "Tauri Application"
        TauriRuntime["Tauri Runtime<br/>(Rust)"]
        FrontendApp["Frontend App<br/>(React/Vite)"]
    end
    
    subgraph "Sidecar Process"
        NodeExe["Node.js Process<br/>(aiyou-server)"]
        ExpressApp["Express Application<br/>(server-bundle.cjs)"]
        
        subgraph "API Endpoints"
            HealthCheck["/api/health"]
            OSSUpload["/api/upload-oss"]
            LocalUpload["/api/upload-local"]
            YunwuProxy["/api/yunwu/*"]
            SutuProxy["/api/sutu/*"]
            KieProxy["/api/kie/*"]
            DayuapiProxy["/api/dayuapi/*"]
            SoraProxy["/api/sora/*"]
        end
        
        subgraph "External Integrations"
            COSClient["Tencent COS SDK<br/>(cos-nodejs-sdk-v5)"]
            APILogger["API Logger<br/>(logger.js)"]
        end
    end
    
    subgraph "External Services"
        TencentCOS["Tencent COS<br/>(Cloud Storage)"]
        YunwuAPI["Yunwu API<br/>(yunwu.ai)"]
        SutuAPI["Sutu API<br/>(wuyinkeji.com)"]
        KieAPI["KIE AI API<br/>(kie.ai)"]
        DayuapiAPI["Dayuapi API<br/>(dyuapi.com)"]
    end
    
    TauriRuntime -->|"spawn & monitor"| NodeExe
    FrontendApp -->|"HTTP requests"| ExpressApp
    
    NodeExe -->|"execute"| ExpressApp
    
    ExpressApp --> HealthCheck
    ExpressApp --> OSSUpload
    ExpressApp --> LocalUpload
    ExpressApp --> YunwuProxy
    ExpressApp --> SutuProxy
    ExpressApp --> KieProxy
    ExpressApp --> DayuapiProxy
    ExpressApp --> SoraProxy
    
    OSSUpload --> COSClient
    COSClient --> TencentCOS
    
    YunwuProxy --> YunwuAPI
    SutuProxy --> SutuAPI
    KieProxy --> KieAPI
    DayuapiProxy --> DayuapiAPI
    
    ExpressApp --> APILogger
```

Sources: [server/index.js:1-1400](), [src-tauri/src/lib.rs:1-125]()

## Build Process

The sidecar server is built using a custom build script that bundles the Express application and creates platform-specific executables. This process happens during both development builds and CI/CD pipelines.

**Sidecar Build Pipeline**

```mermaid
graph LR
    subgraph "Source Files"
        ServerCode["server/index.js<br/>+ dependencies"]
        NodeModules["server/node_modules/<br/>(better-sqlite3, etc.)"]
        EnvFile[".env file"]
    end
    
    subgraph "Build Script"
        BuildScript["scripts/build-server.js"]
        Esbuild["esbuild bundler"]
        PlatformDetect["Platform Detection<br/>(getTargetTriple)"]
    end
    
    subgraph "Build Artifacts"
        Bundle["server-bundle.cjs<br/>(Single CJS file)"]
        NativeModules["binaries/node_modules/<br/>better-sqlite3/"]
        WinSidecar["aiyou-server-{target}.exe<br/>(Windows: node.exe copy)"]
        UnixSidecar["aiyou-server-{target}<br/>(macOS/Linux: shell script)"]
    end
    
    ServerCode --> BuildScript
    NodeModules --> BuildScript
    EnvFile --> BuildScript
    
    BuildScript --> Esbuild
    BuildScript --> PlatformDetect
    
    Esbuild --> Bundle
    BuildScript -->|"copy native modules"| NativeModules
    
    PlatformDetect -->|"Windows"| WinSidecar
    PlatformDetect -->|"macOS/Linux"| UnixSidecar
    
    Bundle --> WinSidecar
    Bundle --> UnixSidecar
```

Sources: [scripts/build-server.js:1-154](), [.github/workflows/build-desktop.yml:44-45]()

### Bundling with esbuild

The build script uses esbuild to create a single CommonJS bundle from the Express application:

[scripts/build-server.js:53-74]()

**Key bundling features:**
- **Target**: Node.js 20 (`target: 'node20'`)
- **Format**: CommonJS (`format: 'cjs'`)
- **External modules**: `better-sqlite3` and optional database drivers are excluded from the bundle
- **ESM compatibility**: Custom shim injected to support `import.meta.url` in CJS context
- **Output**: Single `server-bundle.cjs` file in `src-tauri/binaries/`

### Platform-Specific Sidecar Creation

The build script detects the target platform and creates appropriate sidecar executables:

| Platform | Sidecar Type | Implementation | File Path |
|----------|--------------|----------------|-----------|
| Windows | Executable (.exe) | Copy of `node.exe` from current runtime | `binaries/aiyou-server-{target}.exe` |
| macOS | Shell script | Wrapper that invokes Node.js with bundle | `binaries/aiyou-server-{target}` |
| Linux | Shell script | Wrapper that invokes Node.js with bundle | `binaries/aiyou-server-{target}` |

**Windows Implementation** [scripts/build-server.js:115-122]():
```javascript
// Copy node.exe as the sidecar, Rust code passes server-bundle.cjs as arg
const nodeExe = process.execPath;
const sidecarPath = path.join(BINARIES_DIR, `aiyou-server-${target}.exe`);
fs.copyFileSync(nodeExe, sidecarPath);
```

**macOS/Linux Implementation** [scripts/build-server.js:126-144]():
```bash
#!/bin/sh
DIR="$(cd "$(dirname "$0")" && pwd)"
BUNDLE="$DIR/server-bundle.cjs"
if [ ! -f "$BUNDLE" ]; then
  BUNDLE="$DIR/../Resources/binaries/server-bundle.cjs"
fi
exec node "$BUNDLE" "$@"
```

The macOS/Linux shell script handles two scenarios:
1. **Development mode**: Bundle is in the same directory as the sidecar
2. **Production .app bundle**: Bundle is in `Contents/Resources/binaries/`

Sources: [scripts/build-server.js:99-145]()

### Native Module Handling

The `better-sqlite3` module contains native bindings that cannot be bundled by esbuild. The build script copies the entire module directory:

[scripts/build-server.js:79-89]()

This ensures the native `.node` addon is available at runtime with the correct platform-specific binary.

Sources: [scripts/build-server.js:79-89]()

## Runtime Lifecycle

The Tauri application manages the sidecar server's complete lifecycle: spawning, health monitoring, logging, and termination.

**Sidecar Lifecycle Sequence**

```mermaid
sequenceDiagram
    participant Tauri as Tauri Runtime<br/>(lib.rs)
    participant Shell as Shell Plugin
    participant Sidecar as Sidecar Process<br/>(aiyou-server)
    participant Express as Express App<br/>(port 3001)
    participant Frontend as Frontend App
    
    Note over Tauri: Application startup
    Tauri->>Tauri: setup() callback
    Tauri->>Shell: resolve resource_dir
    Shell-->>Tauri: binaries/ path
    
    Tauri->>Shell: sidecar("aiyou-server")
    
    alt Windows
        Shell->>Shell: add arg: server-bundle.cjs
    end
    
    Shell->>Shell: env("NODE_PATH", "binaries/node_modules")
    Shell->>Shell: env("DB_CLIENT", "sqlite")
    
    Shell->>Sidecar: spawn()
    Sidecar->>Express: node server-bundle.cjs
    
    Note over Sidecar,Express: Server starting...
    
    loop Health Check (60 attempts × 500ms)
        Tauri->>Express: GET /api/health
        alt Server ready
            Express-->>Tauri: 200 OK
            Note over Tauri: Break loop, server ready
        else Server not ready
            Express--xTauri: Connection refused
            Tauri->>Tauri: sleep(500ms)
        end
    end
    
    Tauri->>Frontend: Load webview
    Frontend->>Express: API requests
    Express-->>Frontend: Responses
    
    Note over Tauri,Express: Application running...
    
    Sidecar->>Tauri: stdout/stderr events
    Tauri->>Tauri: Log to console
    
    Note over Tauri: Application exit
    Tauri->>Sidecar: SIGTERM
    Sidecar->>Tauri: Terminated event
```

Sources: [src-tauri/src/lib.rs:24-124]()

### Spawn Process

The Tauri Rust code spawns the sidecar using the shell plugin:

[src-tauri/src/lib.rs:34-66]()

**Environment setup:**
- `NODE_PATH`: Points to `binaries/node_modules/` for module resolution
- `DB_CLIENT`: Set to `sqlite` for database configuration

**Platform-specific arguments:**
- **Windows**: Passes `server-bundle.cjs` as the first argument (since sidecar is `node.exe`)
- **macOS/Linux**: No arguments needed (shell script handles bundle path)

Sources: [src-tauri/src/lib.rs:34-66]()

### Health Check Polling

After spawning, Tauri polls the health endpoint to verify the server is ready:

[src-tauri/src/lib.rs:93-116]()

**Polling parameters:**
- **Maximum attempts**: 60
- **Interval**: 500ms
- **Timeout per request**: 2 seconds
- **Total wait time**: Up to 30 seconds

If the server fails to respond within 30 seconds, Tauri logs an error but continues running (allowing manual intervention).

Sources: [src-tauri/src/lib.rs:93-116]()

### Output Logging

The Tauri runtime forwards all stdout/stderr from the sidecar to the console:

[src-tauri/src/lib.rs:69-91]()

**Event types:**
- `CommandEvent::Stdout`: Logged with `[server]` prefix
- `CommandEvent::Stderr`: Logged with `[server:err]` prefix
- `CommandEvent::Terminated`: Logs exit code and signal

Sources: [src-tauri/src/lib.rs:69-91]()

## API Endpoints

The sidecar server exposes multiple endpoint categories for different purposes.

### Core Endpoints

| Endpoint | Method | Purpose | Response |
|----------|--------|---------|----------|
| `/api/health` | GET | Health check for startup verification | `{status: 'ok', message: '...', timestamp: '...'}` |
| `/api/upload-oss` | POST | Upload files to Tencent COS | `{success: true, url: '...', fileName: '...'}` |
| `/api/upload-local` | POST | Fallback local file storage | `{success: true, url: 'http://localhost:3001/uploads/...'}` |
| `/api/oss-upload-url` | GET | Generate presigned upload URLs | `{success: true, uploadUrl: '...', expiresIn: 3600}` |

Sources: [server/index.js:64-297]()

### Video Generation Proxy Endpoints

The server proxies requests to multiple video generation providers, abstracting API differences and managing credentials:

**Yunwu API Proxy**

| Endpoint | Method | Proxies To | Purpose |
|----------|--------|------------|---------|
| `/api/yunwu/create` | POST | `https://yunwu.ai/v1/video/create` | Submit Veo video generation task |
| `/api/yunwu/query` | GET | `https://yunwu.ai/v1/video/query?id={taskId}` | Query task status |

[server/index.js:492-719]()

**Sutu API Proxy**

| Endpoint | Method | Proxies To | Purpose |
|----------|--------|------------|---------|
| `/api/sutu/create` | POST | `https://api.wuyinkeji.com/api/sora2-new/submit` | Submit Sora2 task |
| `/api/sutu/query` | GET | `https://api.wuyinkeji.com/api/sora2-new/query?id={taskId}` | Query task status |

[server/index.js:1141-1325]()

**KIE AI API Proxy**

| Endpoint | Method | Proxies To | Purpose |
|----------|--------|------------|---------|
| `/api/kie/create` | POST | `https://api.kie.ai/api/v1/jobs/createTask` | Create video generation task |
| `/api/kie/query` | GET | `https://api.kie.ai/api/v1/jobs/recordInfo?taskId={taskId}` | Query task status |

[server/index.js:966-1127]()

**Dayuapi Proxy**

| Endpoint | Method | Proxies To | Purpose |
|----------|--------|------------|---------|
| `/api/dayuapi/create` | POST | `https://api.dyuapi.com/v1/videos` | Create video task |
| `/api/dayuapi/query` | GET | `https://api.dyuapi.com/v1/videos/{taskId}` | Query task status |
| `/api/dayuapi/content` | GET | `https://api.dyuapi.com/v1/videos/{taskId}/content` | Get video content |

[server/index.js:729-960]()

Sources: [server/index.js:486-1400]()

### Proxy Request Flow

**API Proxy Architecture**

```mermaid
sequenceDiagram
    participant Frontend as Frontend Service<br/>(soraProviders/)
    participant Proxy as Sidecar Server<br/>(localhost:3001)
    participant ThirdParty as Third-Party API<br/>(yunwu.ai, etc.)
    participant Logger as API Logger<br/>(logger.js)
    
    Frontend->>Frontend: getProvider('yunwu')
    Frontend->>Frontend: getProviderApiKey()
    
    Frontend->>Proxy: POST /api/yunwu/create<br/>X-API-Key: ***
    
    Note over Proxy: Extract API key from header
    Proxy->>Proxy: Generate logId
    
    Proxy->>ThirdParty: POST /v1/video/create<br/>Authorization: Bearer ***
    ThirdParty-->>Proxy: {id: 'task-123', status: 'pending'}
    
    Proxy->>Logger: writeLog({apiName, status, duration})
    
    Proxy-->>Frontend: {id: 'task-123', status: 'pending'}
    
    Note over Frontend: Poll for completion
    
    loop Every 10 seconds
        Frontend->>Proxy: GET /api/yunwu/query?id=task-123<br/>X-API-Key: ***
        Proxy->>ThirdParty: GET /v1/video/query?id=task-123
        ThirdParty-->>Proxy: {status: 'processing', progress: 50}
        Proxy-->>Frontend: {status: 'processing', progress: 50}
    end
    
    Frontend->>Proxy: GET /api/yunwu/query?id=task-123
    Proxy->>ThirdParty: GET /v1/video/query?id=task-123
    ThirdParty-->>Proxy: {status: 'completed', url: 'https://...'}
    Proxy-->>Frontend: {status: 'completed', url: 'https://...'}
```

Sources: [services/soraProviders/yunwuProvider.ts:54-132](), [server/index.js:492-625]()

### Authentication Flow

All proxy endpoints use a **header-based authentication** pattern:

1. Frontend retrieves API key from LocalStorage via `getProviderApiKey()`
2. Frontend includes key in `X-API-Key` request header
3. Sidecar extracts key and forwards as `Authorization: Bearer {key}`
4. Third-party API validates and processes request

This approach keeps API keys out of the frontend bundle and enables server-side logging.

**Example: Yunwu Provider Authentication**

[services/soraProviders/yunwuProvider.ts:76-88]()

**Corresponding Server Handler**

[server/index.js:498-506]()

Sources: [services/soraProviders/yunwuProvider.ts:54-88](), [server/index.js:492-625]()

## File Upload Architecture

The sidecar server provides two upload strategies: cloud storage (Tencent COS) and local fallback.

**File Upload Flow**

```mermaid
graph TB
    subgraph "Frontend Upload Request"
        FileInput["File/Base64 Data"]
        UploadService["ossService.ts<br/>uploadFileToOSS()"]
    end
    
    subgraph "Sidecar Server"
        Multer["Multer Middleware<br/>(memory storage)"]
        UploadHandler["POST /api/upload-oss"]
        LocalHandler["POST /api/upload-local"]
        
        subgraph "Validation"
            TypeCheck["MIME type check"]
            SizeCheck["Size limit (50MB)"]
        end
        
        COSUpload["COS.putObject()"]
        LocalWrite["fs.writeFile()"]
    end
    
    subgraph "Storage Backends"
        TencentCOS["Tencent COS<br/>(Cloud Storage)"]
        LocalFS["server/uploads/<br/>{projectId}/{episodeId}/"]
    end
    
    FileInput --> UploadService
    UploadService -->|"multipart/form-data"| Multer
    
    Multer --> UploadHandler
    Multer --> LocalHandler
    
    UploadHandler --> TypeCheck
    UploadHandler --> SizeCheck
    
    TypeCheck --> COSUpload
    SizeCheck --> COSUpload
    COSUpload --> TencentCOS
    
    LocalHandler --> TypeCheck
    LocalHandler --> SizeCheck
    TypeCheck --> LocalWrite
    SizeCheck --> LocalWrite
    LocalWrite --> LocalFS
    
    TencentCOS -->|"https://{bucket}.cos.{region}.myqcloud.com/{path}"| UploadService
    LocalFS -->|"http://localhost:3001/uploads/{path}"| UploadService
```

Sources: [server/index.js:39-243]()

### OSS Upload Configuration

The sidecar reads Tencent COS credentials from environment variables:

[server/index.js:48-60]()

**Required environment variables:**
- `OSS_BUCKET`: Bucket name (default: `aiyou-1256635214`)
- `OSS_REGION`: Region (default: `ap-guangzhou`)
- `OSS_SECRET_ID`: Tencent Cloud Secret ID
- `OSS_SECRET_KEY`: Tencent Cloud Secret Key

Sources: [server/index.js:48-60]()

### Upload Validation

Both upload endpoints enforce strict validation:

**Allowed MIME types** [server/index.js:90-100]():
- Images: `image/jpeg`, `image/png`, `image/gif`, `image/webp`
- Videos: `video/mp4`, `video/webm`
- Audio: `audio/mpeg`, `audio/wav`, `audio/mp3`

**Size limits**:
- Multer configuration: 100MB per file, max 10 files [server/index.js:40-46]()
- OSS upload: 50MB per file [server/index.js:109-116]()

Sources: [server/index.js:39-116]()

### Local Upload Fallback

When OSS is not configured, the `/api/upload-local` endpoint provides file storage in a structured directory:

**Directory structure:**
```
server/uploads/
  └── {projectId}/
      └── {episodeId}/
          ├── images/
          │   └── {timestamp}_{random}.png
          └── videos/
              └── {timestamp}_{random}.mp4
```

[server/index.js:183-243]()

Files are accessible via `http://localhost:3001/uploads/{projectId}/{episodeId}/{type}/{filename}`.

Sources: [server/index.js:183-243]()

## Configuration and Middleware

The Express application uses standard middleware for cross-origin requests and large payloads:

**CORS Configuration** [server/index.js:25-36]():
- Allows requests from `localhost` and `127.0.0.1` on any port
- Enables credentials
- Development-friendly (allows all origins)

**Body Parser** [server/index.js:37]():
- JSON payload limit: 50MB (supports large base64-encoded images)

**Multer** [server/index.js:40-46]():
- Memory storage (buffers in RAM)
- File size limit: 100MB
- Max files: 10 per request

Sources: [server/index.js:25-46]()

## Tauri Configuration

The sidecar is declared in the Tauri configuration file:

[src-tauri/tauri.conf.json:39-63]()

**Key settings:**
- `externalBin`: Declares `aiyou-server` as a sidecar (Tauri auto-appends platform suffix)
- `resources`: Includes `server-bundle.cjs` and `node_modules/` in the app bundle
- `shell.scope`: Grants permission to execute the sidecar with arguments

Sources: [src-tauri/tauri.conf.json:39-63]()

## Development vs Production

The sidecar architecture supports both development and production modes:

| Aspect | Development | Production |
|--------|-------------|------------|
| Server source | `server/index.js` (unbundled) | `server-bundle.cjs` (bundled) |
| Node.js | System installation | Embedded in sidecar (Windows) or system (macOS/Linux) |
| Module resolution | `server/node_modules/` | `binaries/node_modules/` via `NODE_PATH` |
| Startup | Manual (`node server/index.js`) or sidecar | Tauri spawns automatically |
| Port | 3001 (default) or 3002 | 3001 (default) |
| Hot reload | Supported (nodemon, etc.) | Not supported |

**Development workflow:**
1. Run `pnpm dev` to start Vite dev server (port 5173)
2. Optionally run `node server/index.js` separately for server debugging
3. Tauri spawns sidecar automatically when running `pnpm tauri dev`

**Production build:**
1. `node scripts/build-server.js` bundles server
2. `pnpm build` builds frontend
3. `pnpm tauri build` packages everything into installer

Sources: [scripts/build-server.js:1-154](), [.github/workflows/build-desktop.yml:44-58]()

## Error Handling and Logging

The sidecar implements comprehensive error handling and logging:

**API request logging** [server/index.js:356-406]():
- Logs all successful API submissions with request/response details
- Records errors with full context
- Uses `writeLog()` utility for structured logging

**Console logging patterns:**
- Prefixed logs: `[${logId}]` for request tracing
- Emoji indicators: `📤` (submit), `📥` (query), `✅` (success), `❌` (error)
- Timing: `${durationMs}ms` for performance monitoring

**Error response format:**
```json
{
  "success": false,
  "error": "Human-readable error message",
  "details": { /* Additional context */ }
}
```

Sources: [server/index.js:356-435]()

## Security Considerations

The sidecar server implements several security measures:

1. **API key isolation**: Keys never exposed to frontend bundle, only in server environment
2. **CORS restrictions**: Only allows localhost origins (configurable for development)
3. **File type validation**: Strict MIME type whitelist prevents malicious uploads
4. **Size limits**: Prevents DoS via large file uploads
5. **Local-only binding**: Server binds to `localhost`, not externally accessible

**Health check endpoint** is intentionally unauthenticated to support Tauri startup verification.

Sources: [server/index.js:25-36](), [server/index.js:90-116]()

---

# Page: Platform-Specific Implementation

# Platform-Specific Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-desktop.yml
- scripts/build-server.js
- src-tauri/src/lib.rs
- src-tauri/tauri.conf.json

</details>



This document details how the AIYOU desktop application implements platform-specific functionality for Windows and macOS. The primary difference lies in the sidecar server packaging strategy: Windows uses a `node.exe` copy with arguments, while macOS uses a shell script wrapper. This page covers bundle structure, path resolution, build processes, and runtime execution differences.

For the overall sidecar architecture and server functionality, see [Sidecar Server Architecture](#6.2). For the build system and CI/CD pipeline, see [Build System and CI/CD](#6.1).

---

## Platform Packaging Strategy

The AIYOU application uses fundamentally different approaches to package and execute the Node.js sidecar server on Windows versus macOS, driven by platform-specific executable requirements and bundle structure conventions.

```mermaid
graph TB
    subgraph "Windows Strategy"
        WinBuild["build-server.js<br/>Windows detection"]
        NodeExeCopy["Copy process.execPath<br/>(node.exe)"]
        WinSidecar["aiyou-server-{target}.exe<br/>(node.exe clone)"]
        WinBundle["server-bundle.cjs<br/>(esbuild output)"]
        WinNativeModules["node_modules/better-sqlite3/<br/>(native addon)"]
        
        WinBuild --> NodeExeCopy
        NodeExeCopy --> WinSidecar
        WinSidecar --> |"passed as arg[0]"| WinBundle
        WinSidecar --> |"NODE_PATH env"| WinNativeModules
    end
    
    subgraph "macOS Strategy"
        MacDarwinBuild["build-server.js<br/>Darwin detection"]
        ShellScript["Shell script wrapper<br/>(executable chmod 755)"]
        MacDarwinSidecar["aiyou-server-{target}<br/>(bash script)"]
        MacDarwinBundle["server-bundle.cjs<br/>(same esbuild output)"]
        MacDarwinNativeModules["node_modules/better-sqlite3/<br/>(native addon)"]
        
        MacDarwinBuild --> ShellScript
        ShellScript --> MacDarwinSidecar
        MacDarwinSidecar --> |"finds via dirname"| MacDarwinBundle
        MacDarwinSidecar --> |"NODE_PATH env"| MacDarwinNativeModules
    end
    
    subgraph "Common Elements"
        EsbuildBundle["esbuild.build()<br/>server/index.js → CJS"]
        BetterSqlite["better-sqlite3 copy<br/>(cpSync recursive)"]
        
        EsbuildBundle --> WinBundle
        EsbuildBundle --> MacDarwinBundle
        BetterSqlite --> WinNativeModules
        BetterSqlite --> MacDarwinNativeModules
    end
    
    style WinSidecar fill:#f0f0f0
    style MacDarwinSidecar fill:#f0f0f0
    style EsbuildBundle fill:#f0f0f0
```

**Platform Detection and Sidecar Creation**

The build script detects the platform via target triple analysis and creates appropriate sidecar executables. Windows builds create `.exe` files by copying the current Node.js executable, while macOS/Linux builds generate shell scripts that wrap the Node.js invocation.

**Sources:** [scripts/build-server.js:113-145](), [scripts/build-server.js:23-36]()

---

## Windows Implementation

### Executable Structure

On Windows, Tauri requires sidecar binaries to have an `.exe` extension. Since the server is a Node.js application, the build script creates a sidecar by copying the current `node.exe` binary and relies on command-line arguments to specify the JavaScript bundle to execute.

```mermaid
graph LR
    ProcessExecPath["process.execPath<br/>(current node.exe)"]
    CopyOperation["fs.copyFileSync()"]
    TargetSidecar["binaries/aiyou-server-<br/>x86_64-pc-windows-msvc.exe"]
    
    ProcessExecPath --> CopyOperation
    CopyOperation --> TargetSidecar
    
    subgraph "Runtime Execution"
        TauriShell["tauri_plugin_shell::sidecar()"]
        SidecarCmd["Command::args([bundle_path])"]
        NodeExecution["node.exe server-bundle.cjs"]
        
        TauriShell --> |"target_os = windows"| SidecarCmd
        SidecarCmd --> NodeExecution
    end
    
    TargetSidecar --> TauriShell
```

**Sidecar Creation Logic**

The Windows sidecar is created by directly copying the Node.js executable that runs the build script:

[scripts/build-server.js:115-121]()

This approach ensures the sidecar is a legitimate Windows executable that Tauri can spawn as a child process.

**Runtime Argument Passing**

At runtime, the Rust code detects Windows via conditional compilation and passes `server-bundle.cjs` as a command-line argument:

[src-tauri/src/lib.rs:50-55]()

The `#[cfg(target_os = "windows")]` attribute ensures this argument injection only occurs on Windows builds.

**Sources:** [scripts/build-server.js:115-121](), [src-tauri/src/lib.rs:50-55]()

---

### Bundle Structure and Path Resolution

The Windows bundle has a flat structure in the `binaries/` directory with simple path resolution.

```mermaid
graph TB
    subgraph "Development (src-tauri/binaries/)"
        DevSidecar["aiyou-server-x86_64-pc-windows-msvc.exe"]
        DevBundle["server-bundle.cjs"]
        DevNodeModules["node_modules/better-sqlite3/"]
    end
    
    subgraph "Production Bundle (Program Files/AIYOU/)"
        ProdExe["AIYOU.exe<br/>(Tauri application)"]
        ProdResources["resources/<br/>(resource_dir)"]
        ProdBinaries["resources/binaries/"]
        ProdSidecar["resources/binaries/aiyou-server.exe"]
        ProdBundle["resources/binaries/server-bundle.cjs"]
        ProdNodeModules["resources/binaries/node_modules/"]
        
        ProdExe --> ProdResources
        ProdResources --> ProdBinaries
        ProdBinaries --> ProdSidecar
        ProdBinaries --> ProdBundle
        ProdBinaries --> ProdNodeModules
    end
    
    PathResolution["handle.path().resource_dir()<br/>→ resources/"]
    BinariesPath["resource_dir.join('binaries')"]
    BundlePath["binaries_res.join('server-bundle.cjs')"]
    NodePath["binaries_res.join('node_modules')"]
    
    PathResolution --> BinariesPath
    BinariesPath --> BundlePath
    BinariesPath --> NodePath
```

**Path Resolution in Rust Code**

The Tauri Rust code resolves paths relative to the resource directory:

[src-tauri/src/lib.rs:37-44]()

All resources are accessed through the `binaries_res` base path, with `NODE_PATH` set to enable native module resolution.

**Sources:** [src-tauri/src/lib.rs:37-44](), [src-tauri/src/lib.rs:58-60](), [src-tauri/tauri.conf.json:39-42]()

---

## macOS Implementation

### Shell Script Wrapper

macOS uses a shell script wrapper as the sidecar executable. This approach provides flexibility for path resolution within the `.app` bundle structure and allows environment variable configuration before Node.js execution.

```mermaid
graph TB
    ShellScriptContent["Shell Script Template<br/>(multi-line string)"]
    
    subgraph "Script Logic Flow"
        DirResolution["DIR=$(cd $(dirname $0) && pwd)"]
        BundleSearch["Check ./server-bundle.cjs"]
        FallbackSearch["Check ../Resources/binaries/server-bundle.cjs"]
        NodePathSet["export NODE_PATH=$DIR/node_modules"]
        DBClientSet["export DB_CLIENT=sqlite"]
        ExecNode["exec node $BUNDLE"]
        
        DirResolution --> BundleSearch
        BundleSearch --> |"not found"| FallbackSearch
        FallbackSearch --> NodePathSet
        NodePathSet --> DBClientSet
        DBClientSet --> ExecNode
    end
    
    ShellScriptContent --> DirResolution
    
    WriteFile["fs.writeFileSync(shPath, shContent)"]
    ChmodExec["fs.chmodSync(shPath, 0o755)"]
    
    ExecNode --> WriteFile
    WriteFile --> ChmodExec
```

**Script Generation**

The build script generates a shell script that handles both development and production path layouts:

[scripts/build-server.js:126-139]()

The script uses `dirname "$0"` to find its own location, then searches for `server-bundle.cjs` in two locations to support both development (sidecar in `binaries/`) and production (sidecar in `Contents/MacOS/`, bundle in `Contents/Resources/binaries/`) scenarios.

**Executable Permissions**

After writing the shell script, the build process sets executable permissions:

[scripts/build-server.js:141-142]()

The `0o755` permission (rwxr-xr-x) allows the script to be executed as a program.

**Sources:** [scripts/build-server.js:126-143]()

---

### App Bundle Structure

macOS `.app` bundles follow Apple's standard directory layout, requiring special path resolution logic to locate resources.

```mermaid
graph TB
    subgraph "Development Structure"
        DevRoot["src-tauri/binaries/"]
        DevSidecar["aiyou-server-aarch64-apple-darwin"]
        DevBundle["server-bundle.cjs"]
        DevModules["node_modules/"]
        
        DevRoot --> DevSidecar
        DevRoot --> DevBundle
        DevRoot --> DevModules
    end
    
    subgraph "Production App Bundle (AIYOU.app/)"
        AppRoot["AIYOU.app/"]
        Contents["Contents/"]
        MacOS["Contents/MacOS/"]
        Resources["Contents/Resources/"]
        Binaries["Contents/Resources/binaries/"]
        
        SidecarExec["Contents/MacOS/aiyou-server<br/>(shell script)"]
        BundleFile["Contents/Resources/binaries/server-bundle.cjs"]
        ModulesDir["Contents/Resources/binaries/node_modules/"]
        
        AppRoot --> Contents
        Contents --> MacOS
        Contents --> Resources
        MacOS --> SidecarExec
        Resources --> Binaries
        Binaries --> BundleFile
        Binaries --> ModulesDir
    end
    
    subgraph "Path Resolution Logic"
        SidecarLocation["$0 = Contents/MacOS/aiyou-server"]
        DirnameOp["dirname $0 = Contents/MacOS/"]
        FirstCheck["./server-bundle.cjs<br/>(not found)"]
        SecondCheck["../Resources/binaries/server-bundle.cjs<br/>(found)"]
        
        SidecarLocation --> DirnameOp
        DirnameOp --> FirstCheck
        FirstCheck --> SecondCheck
    end
    
    SidecarExec --> SidecarLocation
```

**Bundle Configuration**

The Tauri configuration specifies which files to include as resources in the app bundle:

[src-tauri/tauri.conf.json:39-42]()

The `externalBin` entry points to the sidecar script, while `resources` includes the bundle and native modules. Tauri automatically copies these to the appropriate locations in the `.app` structure.

**Sources:** [src-tauri/tauri.conf.json:39-46](), [scripts/build-server.js:126-139]()

---

### Universal Binary Support

macOS builds support both Intel (x86_64) and Apple Silicon (aarch64) architectures through universal binary builds. The build script automatically generates sidecars for both architectures when building for Darwin targets.

```mermaid
graph TB
    subgraph "Multi-Architecture Detection"
        TargetInput["Build target input"]
        DarwinCheck["target.includes('apple-darwin')"]
        AutoAdd["allTargets.add()<br/>for each arch"]
        
        TargetInput --> DarwinCheck
        DarwinCheck --> |"hasDarwin = true"| AutoAdd
    end
    
    subgraph "Generated Sidecars"
        X86Sidecar["aiyou-server-x86_64-apple-darwin"]
        ARM64Sidecar["aiyou-server-aarch64-apple-darwin"]
        UniversalSidecar["aiyou-server-universal-apple-darwin"]
        
        AutoAdd --> X86Sidecar
        AutoAdd --> ARM64Sidecar
        AutoAdd --> UniversalSidecar
    end
    
    subgraph "CI/CD Build"
        GitHubAction["build-macos job"]
        RustTargets["rust-toolchain targets:<br/>aarch64-apple-darwin<br/>x86_64-apple-darwin"]
        TauriBuild["tauri build --target<br/>universal-apple-darwin"]
        UniversalDMG["universal-apple-darwin/release/bundle/dmg/*.dmg"]
        
        GitHubAction --> RustTargets
        RustTargets --> TauriBuild
        TauriBuild --> UniversalDMG
    end
```

**Automatic Architecture Addition**

When building for macOS, the build script automatically adds all necessary architecture targets:

[scripts/build-server.js:105-110]()

This ensures sidecars exist for both Intel and ARM Macs, plus the universal target used by the final DMG.

**CI/CD Universal Build**

The GitHub Actions workflow builds a universal binary that runs natively on both architectures:

[.github/workflows/build-desktop.yml:96-120]()

The `--target universal-apple-darwin` flag instructs Tauri to create a fat binary containing both architectures.

**Sources:** [scripts/build-server.js:105-110](), [.github/workflows/build-desktop.yml:96-120]()

---

## Build Process Comparison

The build process follows the same high-level steps for both platforms but diverges in sidecar creation and bundle packaging.

```mermaid
sequenceDiagram
    participant BuildScript as "build-server.js"
    participant Esbuild as "esbuild.build()"
    participant FS as "fs operations"
    participant Platform as "Platform detection"
    participant WindowsOut as "Windows output"
    participant MacOSOut as "macOS output"
    
    Note over BuildScript,MacOSOut: Common Build Steps
    
    BuildScript->>Platform: getTargetTriple()
    Platform-->>BuildScript: x86_64-pc-windows-msvc / aarch64-apple-darwin
    
    BuildScript->>FS: mkdirSync(BINARIES_DIR)
    BuildScript->>FS: execSync('pnpm install', SERVER_DIR)
    
    BuildScript->>Esbuild: build({<br/>entryPoints: [server/index.js]<br/>bundle: true<br/>platform: 'node'<br/>format: 'cjs'<br/>})
    Esbuild-->>BuildScript: binaries/server-bundle.cjs
    
    BuildScript->>FS: cpSync(better-sqlite3)
    FS-->>BuildScript: binaries/node_modules/better-sqlite3/
    
    Note over BuildScript,MacOSOut: Platform-Specific Divergence
    
    alt Windows Build
        BuildScript->>Platform: target.includes('windows')
        BuildScript->>FS: copyFileSync(process.execPath)
        FS-->>WindowsOut: aiyou-server-{target}.exe
    else macOS/Linux Build
        BuildScript->>Platform: !target.includes('windows')
        BuildScript->>FS: writeFileSync(shellScript)
        BuildScript->>FS: chmodSync(0o755)
        FS-->>MacOSOut: aiyou-server-{target} (executable script)
    end
```

**Common Build Steps**

Both platforms share the core bundling process using esbuild:

[scripts/build-server.js:53-74]()

The esbuild configuration creates a single-file CommonJS bundle with ESM compatibility shims for constructs like `import.meta.url`.

**Native Module Handling**

Both platforms require special handling for the `better-sqlite3` native addon, which cannot be bundled by esbuild:

[scripts/build-server.js:78-89]()

The entire `better-sqlite3` module directory is copied recursively to preserve the compiled native bindings for each platform.

**Sources:** [scripts/build-server.js:38-148](), [.github/workflows/build-desktop.yml:44-58]()

---

## Runtime Execution Differences

The sidecar spawning process in the Rust code has platform-specific conditional logic to handle the different executable types.

### Sidecar Spawning Process

```mermaid
sequenceDiagram
    participant Tauri as "Tauri App Init"
    participant Setup as "app.setup()"
    participant Shell as "shell.sidecar()"
    participant Conditional as "Conditional Logic"
    participant WindowsCmd as "Windows Command"
    participant MacOSCmd as "macOS Command"
    participant Process as "Child Process"
    participant Health as "Health Check Loop"
    
    Tauri->>Setup: setup(|app|)
    Setup->>Setup: let resource_dir = path().resource_dir()
    Setup->>Setup: let binaries_res = resource_dir.join("binaries")
    Setup->>Setup: let node_path = binaries_res.join("node_modules")
    
    Setup->>Shell: sidecar("aiyou-server")
    Shell-->>Setup: Command builder
    
    Setup->>Conditional: Check target_os
    
    alt Windows (target_os = "windows")
        Conditional->>WindowsCmd: cmd.args([bundle_path])
        WindowsCmd->>WindowsCmd: bundle_path = binaries_res.join("server-bundle.cjs")
        WindowsCmd->>Setup: Command with args
    else macOS/Linux
        Setup->>MacOSCmd: No args (script finds bundle)
    end
    
    Setup->>Setup: cmd.env("NODE_PATH", node_path)
    Setup->>Setup: cmd.env("DB_CLIENT", "sqlite")
    
    Setup->>Process: cmd.spawn()
    Process-->>Setup: (rx, child)
    
    Setup->>Setup: Store child.pid() in ServerState
    
    loop 60 attempts × 500ms
        Setup->>Health: GET localhost:3001/api/health
        Health-->>Setup: Success / Timeout
    end
    
    Health-->>Tauri: Server ready / Failed
```

**Platform-Specific Argument Handling**

The conditional compilation attribute ensures arguments are only added on Windows:

[src-tauri/src/lib.rs:50-55]()

On macOS/Linux, the shell script wrapper handles locating the bundle internally, so no arguments are needed.

**Environment Variable Configuration**

Both platforms receive the same environment variables to configure the Node.js runtime:

[src-tauri/src/lib.rs:58-60]()

The `NODE_PATH` enables resolution of the `better-sqlite3` native module, while `DB_CLIENT` configures the backend database type.

**Sources:** [src-tauri/src/lib.rs:30-117]()

---

### Health Check and Readiness

The health check mechanism is identical across platforms, polling the sidecar's HTTP endpoint until it responds successfully.

```mermaid
graph TB
    SpawnComplete["Sidecar spawn() complete"]
    ClientCreate["reqwest::Client::new()"]
    LoopStart["for i in 0..60"]
    
    HTTPRequest["GET http://localhost:3001/api/health<br/>timeout: 2s"]
    ResponseCheck["resp.status().is_success()"]
    
    Ready["ready = true<br/>break"]
    Sleep["tokio::time::sleep(500ms)"]
    
    LoopEnd["Loop exhausted"]
    Failed["eprintln!('Server failed to start')"]
    Success["println!('Server ready')"]
    
    SpawnComplete --> ClientCreate
    ClientCreate --> LoopStart
    LoopStart --> HTTPRequest
    HTTPRequest --> ResponseCheck
    
    ResponseCheck --> |"success"| Ready
    ResponseCheck --> |"error or timeout"| Sleep
    
    Ready --> Success
    Sleep --> LoopStart
    
    LoopStart --> |"i >= 60"| LoopEnd
    LoopEnd --> Failed
```

**Health Check Loop**

The health check attempts 60 requests with 500ms intervals (30 seconds total):

[src-tauri/src/lib.rs:94-112]()

This gives the sidecar sufficient time to initialize the Express server, load the database, and start listening on port 3001.

**Sources:** [src-tauri/src/lib.rs:94-117]()

---

## Platform-Specific File Inventory

The following table summarizes the key files and their platform-specific variants:

| File Type | Windows | macOS/Linux | Purpose |
|-----------|---------|-------------|---------|
| Sidecar Binary | `aiyou-server-x86_64-pc-windows-msvc.exe` | `aiyou-server-aarch64-apple-darwin` | Executable entry point |
| Binary Type | Copy of `node.exe` | Shell script (`#!/bin/sh`) | Platform executable format |
| Bundle Location (Dev) | `src-tauri/binaries/server-bundle.cjs` | `src-tauri/binaries/server-bundle.cjs` | Same for both |
| Bundle Location (Prod) | `resources/binaries/server-bundle.cjs` | `Contents/Resources/binaries/server-bundle.cjs` | Follows platform conventions |
| Native Modules (Dev) | `src-tauri/binaries/node_modules/` | `src-tauri/binaries/node_modules/` | Same for both |
| Native Modules (Prod) | `resources/binaries/node_modules/` | `Contents/Resources/binaries/node_modules/` | Follows platform conventions |
| Bundle Argument | Passed via `cmd.args()` | Resolved by shell script | Different invocation |
| Installer Format | `.exe` (NSIS) | `.dmg` | Platform installer |
| Build Target | `x86_64-pc-windows-msvc` | `universal-apple-darwin` | Architecture support |

**Sources:** [scripts/build-server.js:113-145](), [src-tauri/tauri.conf.json:39-51](), [.github/workflows/build-desktop.yml:1-134]()

---

## Summary

The platform-specific implementation reflects the fundamental differences in how Windows and macOS structure and execute applications:

- **Windows** uses a direct copy of `node.exe` with command-line arguments, following the `.exe` executable convention
- **macOS** uses a shell script wrapper with built-in path resolution, conforming to the `.app` bundle structure
- **Build Process** creates platform-appropriate sidecars while sharing the same esbuild-generated JavaScript bundle
- **Runtime Execution** uses conditional compilation in Rust to handle platform differences transparently
- **Universal Binary** support on macOS enables native performance on both Intel and Apple Silicon

These implementation details are abstracted from the application logic, with the Tauri framework handling cross-platform compatibility while allowing platform-specific optimizations where necessary.

**Sources:** [scripts/build-server.js:1-154](), [src-tauri/src/lib.rs:1-125](), [src-tauri/tauri.conf.json:1-66](), [.github/workflows/build-desktop.yml:1-134]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Node.tsx
- components/SettingsPanel.tsx
- services/ossService.ts
- services/soraConfigService.ts

</details>



The Configuration System manages all application settings, API credentials, storage preferences, and user defaults across three persistence layers: LocalStorage (for configuration), IndexedDB (for media caching), and cloud storage (for asset hosting). This system provides a flexible, multi-provider architecture that supports multiple AI service providers and storage backends with automatic fallback mechanisms.

For information about the state management layer that uses these configurations, see [State Management](#2.2). For details about specific AI service integrations, see [AI Service Integration](#4).

---

## Multi-Tiered Configuration Architecture

The configuration system uses a layered approach where each storage tier serves a specific purpose:

### Configuration Storage Layers

```mermaid
graph TB
    subgraph "Application Layer"
        App["App.tsx<br/>Configuration Consumer"]
        SettingsPanel["SettingsPanel.tsx<br/>Configuration Editor"]
        SoraSettingsTab["SoraSettingsTab<br/>Video Provider Editor"]
    end
    
    subgraph "Configuration Services"
        SoraConfigService["soraConfigService.ts<br/>getSoraStorageConfig()<br/>getOSSConfig()<br/>getProviderApiKey()"]
        ModelConfig["modelConfig.ts<br/>getUserDefaultModel()"]
        StoryboardConfig["storyboardConfig.ts<br/>getGridConfig()"]
    end
    
    subgraph "LocalStorage Schema"
        LLMConfig["LLM Configuration<br/>GEMINI_API_KEY<br/>LLM_API_PROVIDER<br/>YUNWU_API_KEY<br/>CUSTOM_API_URL<br/>CUSTOM_API_KEY"]
        
        SoraConfig["Sora Configuration<br/>sora_storage_config<br/>{ provider, apiKey, sutuApiKey,<br/>yunwuApiKey, dayuapiApiKey,<br/>kieApiKey, yijiapiApiKey,<br/>videoPlatformKeys }"]
        
        OSSConfig["OSS Configuration<br/>sora_oss_config<br/>{ provider, bucket, region,<br/>accessKey, secretKey,<br/>imgbbApiKey }"]
        
        ModelsConfig["Model Lists<br/>sora_models<br/>YUNWU_MODELS<br/>YUNWU_DEFAULT_MODEL"]
        
        UserDefaults["User Defaults<br/>fileStorageConfig<br/>Default models per category"]
    end
    
    subgraph "IndexedDB Cache"
        ImageCache["Image Cache<br/>Generated images<br/>Cropped frames"]
        VideoCache["Video Cache<br/>DISABLED for Sora<br/>Uses direct URLs"]
    end
    
    subgraph "Cloud Storage"
        TencentCOS["Tencent COS<br/>uploadToTencentCOS()"]
        ImgBB["ImgBB<br/>uploadToImgBB()"]
        AliyunOSS["Aliyun OSS<br/>uploadToAliyunOSS()"]
        LocalUpload["Local Storage<br/>uploadToLocal()"]
    end
    
    App --> SoraConfigService
    SettingsPanel --> LLMConfig
    SettingsPanel --> SoraConfig
    SoraSettingsTab --> OSSConfig
    SoraSettingsTab --> ModelsConfig
    
    SoraConfigService --> SoraConfig
    SoraConfigService --> OSSConfig
    SoraConfigService --> ModelsConfig
    
    ModelConfig --> UserDefaults
    StoryboardConfig --> UserDefaults
    
    App --> ImageCache
    App -.disabled.-> VideoCache
    
    SoraConfigService --> TencentCOS
    SoraConfigService --> ImgBB
    SoraConfigService --> AliyunOSS
    SoraConfigService --> LocalUpload
```

**Sources:** [App.tsx:1-1000](), [components/SettingsPanel.tsx:1-590](), [services/soraConfigService.ts:1-479](), [services/ossService.ts:1-640]()

---

## LocalStorage Configuration Schema

All configuration is stored in browser LocalStorage with structured JSON schemas. The system uses specific keys for different configuration domains:

### LLM Provider Configuration Keys

| Key | Type | Description | Example |
|-----|------|-------------|---------|
| `GEMINI_API_KEY` | string | Google Gemini API Key | `"AIzaSy..."` |
| `LLM_API_PROVIDER` | `LLMProviderType` | Active provider: `gemini` \| `yunwu` \| `custom` | `"gemini"` |
| `YUNWU_API_KEY` | string | Yunwu API Key | `"sk-..."` |
| `YUNWU_MODELS` | string[] (JSON) | Available Yunwu models (600+) | `["gpt-4", ...]` |
| `YUNWU_DEFAULT_MODEL` | string | Default Yunwu model | `"gpt-4o"` |
| `CUSTOM_API_URL` | string | Custom API endpoint | `"https://api.custom.com"` |
| `CUSTOM_API_KEY` | string | Custom API key | `"sk-..."` |

**Sources:** [components/SettingsPanel.tsx:40-65]()

### Sora Storage Configuration Schema

The `sora_storage_config` key stores a `SoraStorageConfig` object:

```typescript
{
  provider: 'sutu' | 'yunwu' | 'dayuapi' | 'kie' | 'yijiapi',
  apiKey: string,           // Legacy field, now uses provider-specific keys
  sutuApiKey: string,       // Sutu API Key
  yunwuApiKey: string,      // Yunwu API Key
  dayuapiApiKey: string,    // Dayuapi API Key
  kieApiKey: string,        // KIE AI API Key
  yijiapiApiKey: string,    // Yijiapi API Key
  videoPlatformKeys: {      // Keys for video generation platforms
    [platformCode: string]: string
  }
}
```

**Sources:** [services/soraConfigService.ts:9-12](), [services/soraConfigService.ts:158-184]()

### OSS Configuration Schema

The `sora_oss_config` key stores an `OSSConfig` object:

```typescript
{
  provider: 'tencent' | 'aliyun' | 'imgbb',
  bucket: string,           // Bucket name (COS/OSS)
  region: string,           // Region (e.g., 'ap-beijing')
  accessKey: string,        // Access Key ID
  secretKey: string,        // Secret Key
  imgbbApiKey?: string,     // ImgBB API Key (if provider is imgbb)
  imgbbExpiration?: number  // ImgBB image expiration (seconds)
}
```

**Sources:** [services/soraConfigService.ts:186-227]()

### Sora Models Configuration

The `sora_models` key stores an array of `SoraModel` objects. If not configured, defaults to `DEFAULT_SORA_MODELS`:

```typescript
{
  id: string,                    // e.g., 'sora-2-yijia'
  name: string,                  // Display name
  duration: number,              // Video duration (seconds)
  aspectRatio: '16:9' | '9:16', // Aspect ratio
  resolution: string,            // e.g., '1280x720' or '1920x1080'
  description: string,           // Model description
  price: number,                 // Cost per generation
  endpointType: string,          // 'openai-video' or 'openai'
  provider: string,              // 'sora-2'
  billingType: string,           // '按次计费'
  tags: string[],                // ['视频', '横屏', 'Pro']
  isDefault?: boolean            // Default model flag
}
```

**Sources:** [services/soraConfigService.ts:18-156](), [services/soraConfigService.ts:231-243]()

---

## LLM Provider Configuration

The LLM provider system supports three backends with a unified configuration interface:

### Provider Selection Flow

```mermaid
graph TB
    User["User Action<br/>SettingsPanel"]
    
    SelectProvider["Select Provider<br/>gemini | yunwu | custom"]
    
    EnterKey["Enter API Key<br/>+ Optional Config"]
    
    ValidateKey["validateApiKey()<br/>SettingsPanel:67-110"]
    
    subgraph "Validation Endpoints"
        GeminiAPI["Gemini API<br/>generativelanguage.googleapis.com<br/>/v1beta/models"]
        YunwuAPI["Yunwu API<br/>yunwu.ai<br/>/v1beta/models"]
        CustomAPI["Custom API<br/>{customApiUrl}<br/>/v1beta/models"]
    end
    
    SaveConfig["Save to LocalStorage<br/>handleSaveApiKey()<br/>SettingsPanel:112-149"]
    
    DispatchEvent["Dispatch Event<br/>llmProviderUpdated"]
    
    ReloadServices["Services Reload<br/>geminiService.ts listens<br/>for provider changes"]
    
    User --> SelectProvider
    SelectProvider --> EnterKey
    EnterKey --> ValidateKey
    
    ValidateKey -->|provider=gemini| GeminiAPI
    ValidateKey -->|provider=yunwu| YunwuAPI
    ValidateKey -->|provider=custom| CustomAPI
    
    GeminiAPI --> SaveConfig
    YunwuAPI --> SaveConfig
    CustomAPI --> SaveConfig
    
    SaveConfig --> DispatchEvent
    DispatchEvent --> ReloadServices
```

**Sources:** [components/SettingsPanel.tsx:67-149]()

### API Key Validation Logic

The validation process checks API key validity by querying the provider's model list endpoint:

**Gemini Provider Validation:**
```
GET https://generativelanguage.googleapis.com/v1beta/models?key={apiKey}
```

**Yunwu Provider Validation:**
```
GET https://yunwu.ai/v1beta/models?key={apiKey}
```

**Custom Provider Validation:**
```
GET {customApiUrl}/v1beta/models?key={apiKey}
```

If the response is `200 OK`, the key is valid. Error responses are parsed and displayed to the user.

**Sources:** [components/SettingsPanel.tsx:67-110]()

### Provider-Specific Model Fetching

For Yunwu provider, the system can fetch the complete model list (600+ models):

```typescript
// Yunwu uses OpenAI-compatible endpoint for full model list
const response = await fetch('https://yunwu.ai/v1/models', {
  headers: { 'Authorization': `Bearer ${apiKey}` }
});
```

This returns all available models which are stored in `YUNWU_MODELS` localStorage key.

**Sources:** [components/SettingsPanel.tsx:174-236]()

### llmProviderUpdated Event System

When configuration changes are saved, a custom event is dispatched:

```typescript
window.dispatchEvent(new CustomEvent('llmProviderUpdated'));
```

This event triggers services (like `geminiService.ts`) to reload their provider configuration and reinitialize connections.

**Sources:** [components/SettingsPanel.tsx:146](), [components/SettingsPanel.tsx:171]()

---

## Video Provider Configuration

The video generation system supports multiple Sora API providers with independent API key management:

### Sora Provider Registry

```mermaid
graph LR
    SoraConfigService["soraConfigService.ts<br/>getSoraProvider()<br/>getProviderApiKey()"]
    
    subgraph "Provider Types"
        Sutu["Sutu Provider<br/>sutuApiKey<br/>Legacy: apiKey"]
        Yunwu["Yunwu Provider<br/>yunwuApiKey"]
        Dayuapi["Dayuapi Provider<br/>dayuapiApiKey"]
        Kie["KIE AI Provider<br/>kieApiKey"]
        Yijiapi["Yijiapi Provider<br/>yijiapiApiKey"]
    end
    
    LocalStorage["localStorage<br/>sora_storage_config"]
    
    SoraConfigService --> Sutu
    SoraConfigService --> Yunwu
    SoraConfigService --> Dayuapi
    SoraConfigService --> Kie
    SoraConfigService --> Yijiapi
    
    Sutu --> LocalStorage
    Yunwu --> LocalStorage
    Dayuapi --> LocalStorage
    Kie --> LocalStorage
    Yijiapi --> LocalStorage
```

**Sources:** [services/soraConfigService.ts:274-346]()

### Provider API Key Management Functions

The service provides unified functions for managing provider-specific keys:

| Function | Purpose |
|----------|---------|
| `getSoraProvider()` | Returns current provider (`sutu` \| `yunwu` \| `dayuapi` \| `kie` \| `yijiapi`) |
| `saveSoraProvider(provider)` | Sets active provider |
| `getProviderApiKey()` | Returns API key for current provider |
| `saveProviderApiKey(provider, key)` | Saves API key for specific provider |

**Example usage:**

```typescript
// Get current provider
const provider = getSoraProvider(); // 'sutu'

// Get its API key
const apiKey = getProviderApiKey(); // Returns sutuApiKey

// Switch to different provider
saveSoraProvider('yunwu');
saveProviderApiKey('yunwu', 'new-yunwu-key');
```

**Sources:** [services/soraConfigService.ts:277-346]()

### Sora Model Configuration

The system maintains a registry of Sora 2 models with detailed specifications:

**Model Structure:**
- **Basic Models (720p):** 10s/15s duration, both 16:9 and 9:16 ratios
- **Pro Models (1080p):** 10s/15s/25s duration, both aspect ratios

Each model includes:
- `id`: Unique identifier (e.g., `sora-2-yijia`)
- `duration`: Video length in seconds
- `aspectRatio`: `16:9` or `9:16`
- `resolution`: Output resolution (`1280x720` or `1920x1080`)
- `price`: Cost per generation
- `endpointType`: API endpoint type (`openai-video` or `openai`)

The default model list contains 9 pre-configured models ranging from ¥0.19 to ¥2.20 per generation.

**Sources:** [services/soraConfigService.ts:18-156]()

### Video Platform API Keys

For the storyboard video generator node, platform-specific keys are stored separately:

```typescript
// Save platform key
saveVideoPlatformApiKey('kling', 'kling-api-key');

// Retrieve platform key
const klingKey = getVideoPlatformApiKey('kling');

// Check if configured
const hasKey = hasVideoPlatformApiKey('kling'); // boolean
```

These keys are stored in the `videoPlatformKeys` object within `sora_storage_config`.

**Sources:** [services/soraConfigService.ts:436-478]()

---

## OSS Configuration and Storage

The system supports three cloud storage providers with automatic fallback to local storage:

### OSS Provider Configuration Flow

```mermaid
graph TB
    GetOSSConfig["getOSSConfig()<br/>soraConfigService:189-215"]
    
    CheckConfig{"Config Valid?<br/>Has required fields?"}
    
    TencentCOS["Tencent COS<br/>Requires: bucket, region,<br/>accessKey, secretKey"]
    
    AliyunOSS["Aliyun OSS<br/>Requires: bucket, region,<br/>accessKey, secretKey"]
    
    ImgBB["ImgBB<br/>Requires: imgbbApiKey<br/>or accessKey"]
    
    ReturnNull["Return null<br/>Triggers local fallback"]
    
    ReturnConfig["Return OSSConfig"]
    
    UploadService["uploadFileToOSS()<br/>ossService:596-639"]
    
    GetOSSConfig --> CheckConfig
    
    CheckConfig -->|provider=tencent| TencentCOS
    CheckConfig -->|provider=aliyun| AliyunOSS
    CheckConfig -->|provider=imgbb| ImgBB
    CheckConfig -->|invalid| ReturnNull
    
    TencentCOS -->|valid| ReturnConfig
    AliyunOSS -->|valid| ReturnConfig
    ImgBB -->|valid| ReturnConfig
    
    TencentCOS -->|invalid| ReturnNull
    AliyunOSS -->|invalid| ReturnNull
    ImgBB -->|empty key| ReturnNull
    
    ReturnConfig --> UploadService
    ReturnNull --> UploadService
```

**Sources:** [services/soraConfigService.ts:186-227](), [services/ossService.ts:596-639]()

### OSS Validation Logic

The `getOSSConfig()` function validates configuration before returning:

**Tencent/Aliyun Validation:**
```typescript
if (!config.accessKey || !config.secretKey || !config.bucket || !config.region) {
  console.warn(`[SoraConfig] ${config.provider} 配置不完整，降级为本地存储`);
  return null;
}
```

**ImgBB Validation:**
```typescript
const apiKey = config.imgbbApiKey || config.accessKey;
if (!apiKey || apiKey.trim() === '') {
  console.warn('[SoraConfig] ImgBB API Key 为空，降级为本地存储');
  return null;
}
```

**Sources:** [services/soraConfigService.ts:196-209]()

### Upload Service Architecture

```mermaid
graph TB
    UploadFile["uploadFileToOSS(file, fileName, config)<br/>ossService:596-639"]
    
    ConvertBlob{"Is String?<br/>base64 or URL"}
    
    FetchBlob["fetch() to Blob<br/>ossService:605-616"]
    
    CheckImage{"Is Image?<br/>isImageBlob()"}
    
    ConvertPNG["convertImageToPNG()<br/>Canvas re-encode<br/>ossService:46-88"]
    
    RouteProvider{"config.provider"}
    
    ImgBBUpload["uploadToImgBB()<br/>API: api.imgbb.com<br/>ossService:214-261"]
    
    TencentUpload["uploadToTencentCOS()<br/>Backend proxy: /api/upload-oss<br/>ossService:100-142"]
    
    AliyunUpload["uploadToAliyunOSS()<br/>Direct upload with HMAC-SHA1<br/>ossService:147-191"]
    
    UploadFile --> ConvertBlob
    ConvertBlob -->|Yes| FetchBlob
    ConvertBlob -->|No| CheckImage
    FetchBlob --> CheckImage
    
    CheckImage -->|Yes, not imgbb| ConvertPNG
    CheckImage -->|No or imgbb| RouteProvider
    ConvertPNG --> RouteProvider
    
    RouteProvider -->|imgbb| ImgBBUpload
    RouteProvider -->|tencent| TencentUpload
    RouteProvider -->|aliyun| AliyunUpload
```

**Sources:** [services/ossService.ts:596-639]()

### Image Format Conversion

To ensure compatibility with Sora API (which rejects WebP and some formats), images are converted to PNG:

```typescript
async function convertImageToPNG(blob: Blob): Promise<Blob> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => {
      const canvas = document.createElement('canvas');
      canvas.width = img.naturalWidth || img.width;
      canvas.height = img.naturalHeight || img.height;
      
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0);
      
      canvas.toBlob((pngBlob) => {
        resolve(pngBlob);
      }, 'image/png');
    };
  });
}
```

This conversion is **skipped for ImgBB** (which accepts multiple formats) but **applied for Tencent COS and Aliyun OSS**.

**Sources:** [services/ossService.ts:46-88](), [services/ossService.ts:618-629]()

### Local Storage Fallback

When OSS is not configured, the system falls back to local server storage:

```typescript
async function uploadToLocal(
  file: Blob | string,
  fileName: string,
  projectId: string = 'default',
  episodeId: string = 'default',
  type: 'image' | 'video' = 'image'
): Promise<string>
```

This uploads to `http://localhost:3002/api/upload-local` and returns a localhost URL.

**Sources:** [services/ossService.ts:540-591]()

### OSS Connection Testing

The service provides a test function to validate credentials:

```typescript
testOSSConnection(config: OSSConfig, onProgress?: (message: string) => void)
  : Promise<{ success: boolean; url?: string; error?: string }>
```

This:
1. Generates a 100×100 test image with gradient background
2. Uploads to OSS with filename `oss-test-{timestamp}.png`
3. Verifies the uploaded file is accessible (HEAD request)
4. Returns success status and URL

**Sources:** [services/ossService.ts:456-528]()

---

## IndexedDB Caching Strategy

The system uses IndexedDB for caching generated media, with specific policies:

### Cache Usage Policy

| Media Type | Cache Strategy | Reason |
|------------|----------------|--------|
| **Images** | ✅ Cached in IndexedDB | Small size, frequent reuse in UI |
| **Videos (Sora)** | ❌ **DISABLED** | Large files cause main thread blocking |
| **Audio** | ✅ Cached in IndexedDB | Moderate size, workflow reuse |

**Sora Video Caching Disabled:**

```typescript
async function saveVideoToDatabase(
  videoUrl: string, 
  taskId: string, 
  taskNumber: number, 
  soraPrompt: string
): Promise<string> {
  // 直接返回 taskId，不保存到 IndexedDB 避免阻塞主线程
  return taskId;
}
```

The application uses direct URLs from video providers instead of caching large video files.

**Sources:** [App.tsx:79-82]()

### Cache Checking Functions

Helper functions check cache before regenerating:

```typescript
checkImageNodeCache(nodeId: string): Promise<string | null>
checkVideoNodeCache(nodeId: string): Promise<string | null>
checkAudioNodeCache(nodeId: string): Promise<string | null>
```

These query IndexedDB by node ID and return cached URLs if available.

**Sources:** [App.tsx:23]()

---

## Sync Middleware and Cloud Persistence

The application supports optional cloud synchronization with backend database:

### Sync Architecture

```mermaid
graph TB
    EditorStore["EditorStore<br/>Zustand State<br/>nodes, connections, groups"]
    
    SyncMiddleware["syncMiddleware<br/>initSync()<br/>setSyncProjectId()<br/>setOnlineStatus()"]
    
    CheckAPI["isApiAvailable()<br/>api.ts"]
    
    BackendAPI["Backend API<br/>localhost:3001<br/>/api/projects"]
    
    LocalState["LocalStorage<br/>Fallback state"]
    
    ProjectDB["PostgreSQL/SQLite<br/>projects table<br/>nodes, connections"]
    
    EditorStore --> SyncMiddleware
    SyncMiddleware --> CheckAPI
    
    CheckAPI -->|Online| BackendAPI
    CheckAPI -->|Offline| LocalState
    
    BackendAPI --> ProjectDB
    
    SyncMiddleware -.auto-sync.-> BackendAPI
```

**Sources:** [App.tsx:40-41](), [App.tsx:241-312]()

### Initialization Flow

On application startup, the sync system:

1. **Checks API availability** via `initSync()`
2. **Loads projects** from backend via `getProjects()`
3. **Creates default project** if none exist via `createProject()`
4. **Sets sync project ID** via `setSyncProjectId(projectId)`
5. **Loads project data** via `getProject(projectId)`
6. **Populates canvas** with nodes/connections/groups

If backend is unavailable:
- Sets `onlineStatus` to `false`
- Displays empty canvas
- User can work locally (no sync)

**Sources:** [App.tsx:241-312]()

### Configuration Storage Reconnection

For local file storage configuration:

```typescript
const checkStorageConfig = () => {
  const savedConfig = JSON.parse(localStorage.getItem('fileStorageConfig') || '{}');
  if (savedConfig.enabled && savedConfig.rootPath) {
    setStorageReconnectNeeded(true); // Show UI badge
  }
};
```

This checks if user has previously configured local file storage and indicates reconnection is needed.

**Sources:** [App.tsx:315-327]()

---

## Configuration Service APIs

### Core Configuration Functions

**LLM Configuration:**
- `localStorage.getItem('GEMINI_API_KEY')`
- `localStorage.getItem('LLM_API_PROVIDER')`
- `localStorage.getItem('YUNWU_API_KEY')`

**Sora Configuration:**
- `getSoraStorageConfig(): SoraStorageConfig`
- `saveSoraStorageConfig(config: SoraStorageConfig): void`
- `getSoraProvider(): SoraProviderType`
- `saveSoraProvider(provider: SoraProviderType): void`
- `getProviderApiKey(): string | null`
- `saveProviderApiKey(provider, apiKey): void`

**OSS Configuration:**
- `getOSSConfig(): OSSConfig | null`
- `saveOSSConfig(config: OSSConfig): void`
- `testOSSConnection(config, onProgress): Promise<Result>`

**Sora Models:**
- `getSoraModels(): SoraModel[]`
- `getSoraModelById(modelId): SoraModel | undefined`

**Video Platforms:**
- `getVideoPlatformApiKey(platformCode): string | null`
- `saveVideoPlatformApiKey(platformCode, apiKey): void`
- `hasVideoPlatformApiKey(platformCode): boolean`

**Sources:** [services/soraConfigService.ts:158-478]()

---

## Configuration Best Practices

### API Key Security

1. **Browser-local storage only:** No keys are transmitted to backend except during API calls to service providers
2. **Validation before save:** All keys validated by querying provider's model list endpoint
3. **Provider isolation:** Each provider uses dedicated localStorage keys
4. **Empty key checks:** OSS config returns `null` if API key is empty, triggering local fallback

### Multi-Provider Strategy

1. **Unified interfaces:** `getProviderApiKey()` abstracts provider differences
2. **Backward compatibility:** Sutu provider supports legacy `apiKey` field
3. **Independent configuration:** Each provider can be configured independently
4. **Runtime switching:** Change active provider without losing other provider configurations

### Storage Fallback Chain

The system implements graceful degradation:

```
Cloud Storage (OSS) → Local Server Storage → IndexedDB Cache → In-memory URLs
```

Each layer can independently fail without breaking the application.

**Sources:** [services/soraConfigService.ts:189-215](), [services/ossService.ts:540-591]()

---

# Page: LLM Provider Configuration

# LLM Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/SettingsPanel.tsx
- server/model-config.json
- server/public/index.html
- services/geminiService.ts
- services/ossService.ts
- services/soraConfigService.ts

</details>



This document describes the LLM (Large Language Model) provider configuration system, which allows users to select and configure different AI text/image generation backends (Google Gemini, Yunwu API, or custom Gemini-compatible endpoints). The system manages API keys, validates provider connectivity, discovers available models, and enforces provider-specific feature restrictions.

For video generation provider configuration, see [Video Provider Configuration](#7.2). For general storage and persistence mechanisms, see [Storage and Persistence](#7.3).

---

## Provider Architecture

The LLM provider system uses a manager pattern to abstract multiple backend implementations behind a common interface. The `llmProviderManager` maintains the currently active provider and delegates all LLM operations to it.

### Provider Type Hierarchy

```mermaid
graph TB
    subgraph "Frontend Services"
        geminiService["geminiService.ts<br/>getClient() / generateImages() / generateContent()"]
        promptManager["promptManager<br/>Template Generation"]
    end
    
    subgraph "Provider Management Layer"
        llmProviderManager["llmProviderManager<br/>getCurrentProvider()<br/>getCurrentProviderType()<br/>generateImages()<br/>generateContent()"]
    end
    
    subgraph "Provider Implementations"
        GeminiProvider["GeminiProvider<br/>type: 'gemini'<br/>Official Google API"]
        YunwuProvider["YunwuProvider<br/>type: 'yunwu'<br/>Third-party API"]
        CustomProvider["CustomProvider<br/>type: 'custom'<br/>User-defined endpoint"]
    end
    
    subgraph "Configuration Storage"
        localStorage["localStorage<br/>GEMINI_API_KEY<br/>LLM_API_PROVIDER<br/>YUNWU_API_KEY<br/>CUSTOM_API_URL<br/>CUSTOM_API_KEY<br/>YUNWU_MODELS<br/>YUNWU_DEFAULT_MODEL"]
    end
    
    subgraph "External APIs"
        GeminiAPI["Google Gemini API<br/>generativelanguage.googleapis.com"]
        YunwuAPI["Yunwu API<br/>yunwu.ai"]
        CustomAPI["Custom Endpoint<br/>User-specified URL"]
    end
    
    geminiService --> llmProviderManager
    promptManager --> geminiService
    
    llmProviderManager --> GeminiProvider
    llmProviderManager --> YunwuProvider
    llmProviderManager --> CustomProvider
    
    GeminiProvider --> GeminiAPI
    YunwuProvider --> YunwuAPI
    CustomProvider --> CustomAPI
    
    llmProviderManager -.reads.-> localStorage
    
    SettingsPanel["SettingsPanel.tsx<br/>Provider Selection UI"] -.writes.-> localStorage
    SettingsPanel -.dispatches.-> llmProviderUpdated["CustomEvent: llmProviderUpdated"]
    llmProviderUpdated -.triggers.-> llmProviderManager
```

**Sources:** [services/geminiService.ts:1-50](), [components/SettingsPanel.tsx:24-30]()

The system supports three provider types:

| Provider Type | Code Identifier | Description | API Endpoint Pattern |
|---------------|-----------------|-------------|----------------------|
| **Gemini** | `'gemini'` | Google's official Gemini API | `https://generativelanguage.googleapis.com/v1beta/*` |
| **Yunwu** | `'yunwu'` | Third-party Gemini-compatible API (600+ models) | `https://yunwu.ai/v1/*` (OpenAI-compatible) or `/v1beta/*` (Gemini-compatible) |
| **Custom** | `'custom'` | User-specified Gemini-compatible endpoint | User-defined base URL + `/v1beta/*` |

**Sources:** [components/SettingsPanel.tsx:46-64](), [services/geminiService.ts:13]()

---

## Configuration Storage Schema

All LLM provider configuration is stored in browser `localStorage` with no server-side persistence. The configuration is read on application initialization and whenever the `llmProviderUpdated` event fires.

### LocalStorage Keys

```mermaid
graph LR
    subgraph "Provider Selection"
        LLM_API_PROVIDER["LLM_API_PROVIDER<br/>Type: string<br/>Values: 'gemini' | 'yunwu' | 'custom'"]
    end
    
    subgraph "Gemini Configuration"
        GEMINI_API_KEY["GEMINI_API_KEY<br/>Type: string<br/>Format: AIzaSy..."]
    end
    
    subgraph "Yunwu Configuration"
        YUNWU_API_KEY["YUNWU_API_KEY<br/>Type: string<br/>Bearer token"]
        YUNWU_MODELS["YUNWU_MODELS<br/>Type: JSON array<br/>Available model list"]
        YUNWU_DEFAULT_MODEL["YUNWU_DEFAULT_MODEL<br/>Type: string<br/>Selected model ID"]
    end
    
    subgraph "Custom Configuration"
        CUSTOM_API_URL["CUSTOM_API_URL<br/>Type: string<br/>Base URL (no trailing slash)"]
        CUSTOM_API_KEY["CUSTOM_API_KEY<br/>Type: string<br/>API key for custom endpoint"]
    end
    
    LLM_API_PROVIDER -.determines which set to use.-> GEMINI_API_KEY
    LLM_API_PROVIDER -.determines which set to use.-> YUNWU_API_KEY
    LLM_API_PROVIDER -.determines which set to use.-> CUSTOM_API_URL
```

**Sources:** [components/SettingsPanel.tsx:40-64]()

### Configuration Read Flow

```typescript
// Example: How geminiService reads configuration
const getApiKey = (): string | null => {
  const userApiKey = localStorage.getItem('GEMINI_API_KEY');
  if (userApiKey && userApiKey.trim()) {
    return userApiKey.trim();
  }
  return null; // No fallback - user must configure
};

const getClient = () => {
  return llmProviderManager.getCurrentProvider().getClient();
};
```

**Sources:** [services/geminiService.ts:16-30]()

### Configuration Write Flow

When a user saves settings in the UI:

```mermaid
sequenceDiagram
    participant User
    participant SettingsPanel
    participant localStorage
    participant ValidationAPI
    participant EventBus
    participant llmProviderManager
    
    User->>SettingsPanel: Select provider + Enter API Key
    SettingsPanel->>SettingsPanel: handleSaveApiKey()
    SettingsPanel->>ValidationAPI: validateApiKey(key)
    
    alt Gemini Provider
        ValidationAPI->>ValidationAPI: GET /v1beta/models?key=...
    else Yunwu Provider
        ValidationAPI->>ValidationAPI: GET yunwu.ai/v1beta/models?key=...
    else Custom Provider
        ValidationAPI->>ValidationAPI: GET ${customUrl}/v1beta/models?key=...
    end
    
    ValidationAPI-->>SettingsPanel: validation result
    
    alt Validation Success
        SettingsPanel->>localStorage: setItem('LLM_API_PROVIDER', provider)
        SettingsPanel->>localStorage: setItem('GEMINI_API_KEY' | 'YUNWU_API_KEY' | 'CUSTOM_API_KEY', key)
        SettingsPanel->>localStorage: setItem('CUSTOM_API_URL', url) [if custom]
        SettingsPanel->>EventBus: dispatchEvent('llmProviderUpdated')
        EventBus->>llmProviderManager: Reload provider configuration
        SettingsPanel->>User: Show success toast
    else Validation Failed
        SettingsPanel->>User: Show error message
    end
```

**Sources:** [components/SettingsPanel.tsx:67-149]()

---

## API Key Validation

API keys are validated by making a test request to the provider's model listing endpoint. This ensures the key is valid and the endpoint is accessible before saving the configuration.

### Validation Logic

```mermaid
flowchart TD
    Start["handleSaveApiKey()"]
    CheckLength{"API Key<br/>length >= 20?"}
    DetermineURL["Determine validation URL<br/>based on provider type"]
    
    GeminiURL["generativelanguage.googleapis.com<br/>/v1beta/models?key=KEY"]
    YunwuURL["yunwu.ai<br/>/v1beta/models?key=KEY"]
    CustomURL["Custom Base URL<br/>/v1beta/models?key=KEY"]
    
    FetchModels["fetch(url)"]
    CheckResponse{"response.ok?"}
    
    SaveConfig["Save to localStorage:<br/>- LLM_API_PROVIDER<br/>- API Key<br/>- Custom URL (if applicable)"]
    DispatchEvent["window.dispatchEvent<br/>('llmProviderUpdated')"]
    ShowSuccess["setValidationStatus('success')<br/>Close panel after 1s"]
    
    ShowError["setValidationStatus('error')<br/>setErrorMessage(...)"]
    
    Start --> CheckLength
    CheckLength -->|No| ShowError
    CheckLength -->|Yes| DetermineURL
    
    DetermineURL -->|gemini| GeminiURL
    DetermineURL -->|yunwu| YunwuURL
    DetermineURL -->|custom| CustomURL
    
    GeminiURL --> FetchModels
    YunwuURL --> FetchModels
    CustomURL --> FetchModels
    
    FetchModels --> CheckResponse
    CheckResponse -->|Yes| SaveConfig
    CheckResponse -->|No| ShowError
    
    SaveConfig --> DispatchEvent
    DispatchEvent --> ShowSuccess
```

**Sources:** [components/SettingsPanel.tsx:67-109](), [components/SettingsPanel.tsx:112-149]()

### Validation Implementation

The validation function at [components/SettingsPanel.tsx:67-110]() performs the following steps:

1. **Length Check**: Validates that the API key is at least 20 characters
2. **URL Construction**: Builds the validation endpoint based on provider type:
   - Gemini: `https://generativelanguage.googleapis.com/v1beta/models?key=${key}`
   - Yunwu: `https://yunwu.ai/v1beta/models?key=${key}`
   - Custom: `${customApiUrl.trim().replace(/\/+$/, '')}/v1beta/models?key=${key}`
3. **HTTP Request**: Issues a GET request to fetch available models
4. **Response Handling**: Checks `response.ok` and sets validation status accordingly
5. **Error Extraction**: Attempts to parse error message from response JSON

**Sources:** [components/SettingsPanel.tsx:67-110]()

---

## Model Discovery System

The Yunwu provider supports fetching a dynamic list of available models from the API. This allows users to see all 600+ available models and select a default.

### Model Fetching Flow

```mermaid
sequenceDiagram
    participant User
    participant SettingsPanel
    participant YunwuAPI
    participant localStorage
    
    User->>SettingsPanel: Click "Refresh Models" button
    SettingsPanel->>SettingsPanel: fetchYunwuModels()
    SettingsPanel->>SettingsPanel: Check YUNWU_API_KEY exists
    
    alt API Key Present
        SettingsPanel->>YunwuAPI: GET /v1/models<br/>Header: Authorization: Bearer ${key}
        YunwuAPI-->>SettingsPanel: { data: [{ id: "model-name" }, ...] }
        SettingsPanel->>SettingsPanel: Extract model IDs and sort
        SettingsPanel->>localStorage: setItem('YUNWU_MODELS', JSON.stringify(models))
        
        alt No default model set
            SettingsPanel->>localStorage: setItem('YUNWU_DEFAULT_MODEL', models[0])
        end
        
        SettingsPanel->>User: Display model dropdown with 600+ models
    else API Key Missing
        SettingsPanel->>User: Show error "请先输入云雾 API Key"
    end
```

**Sources:** [components/SettingsPanel.tsx:174-236]()

### Implementation Details

The `fetchYunwuModels()` function at [components/SettingsPanel.tsx:174-236]() handles model discovery:

- **Yunwu Provider**: Uses OpenAI-compatible endpoint `/v1/models` which returns the full model catalog (600+ models)
- **Gemini/Custom Providers**: Use `/v1beta/models` with pagination support (`pageSize=100` and `pageToken`)
- **Model Extraction**: Extracts model IDs from response, strips `models/` prefix for Gemini endpoints
- **Persistence**: Stores model list in `YUNWU_MODELS` and default selection in `YUNWU_DEFAULT_MODEL`

**Sources:** [components/SettingsPanel.tsx:174-236]()

---

## Provider-Specific Feature Restrictions

Certain advanced features are only available when using the official Gemini provider. The `requireGeminiProvider()` function enforces these restrictions.

### Feature Restriction Check

```mermaid
flowchart TD
    NodeAction["Node Action Triggered<br/>(e.g., Video Generation, Image Analysis)"]
    CheckFeature{"Feature requires<br/>Gemini provider?"}
    
    GetCurrentProvider["llmProviderManager.getCurrentProviderType()"]
    CheckProvider{"currentProvider<br/>=== 'gemini'?"}
    
    ExecuteFeature["Execute feature with<br/>official Gemini API"]
    ThrowError["throw Error:<br/>'${featureName} 功能需要使用 Gemini 官方 API'<br/>'当前提供商: ${providerName}'<br/>'请切换到 Gemini API'"]
    
    NodeAction --> CheckFeature
    CheckFeature -->|Yes| GetCurrentProvider
    CheckFeature -->|No| ExecuteFeature
    
    GetCurrentProvider --> CheckProvider
    CheckProvider -->|Yes| ExecuteFeature
    CheckProvider -->|No| ThrowError
```

**Sources:** [services/geminiService.ts:33-42]()

### Restricted Features

The following features require the official Gemini provider (as of [services/geminiService.ts:33-42]()):

| Feature | Function | Restriction Reason |
|---------|----------|-------------------|
| **Video Generation** | `generateVideo()` | Uses Gemini-specific video generation API (`models.generateVideos`) |
| **Video Analysis** | `analyzeVideo()` | Requires Gemini's multimodal video understanding capabilities |
| **Image Editing** | `editImageWithText()` | Uses Gemini's image editing API |

When a restricted feature is called with a non-Gemini provider, the error message includes:
- Feature name in Chinese
- Current provider name (obtained via `getCurrentProvider().getName()`)
- Instruction to switch to Gemini API

**Sources:** [services/geminiService.ts:33-42](), [services/geminiService.ts:1128](), [services/geminiService.ts:1094]()

---

## UI Configuration Interface

The `SettingsPanel` component provides a tabbed interface for configuring LLM providers. The basic settings tab contains provider selection and API key configuration.

### Settings Panel Structure

```mermaid
graph TB
    subgraph "SettingsPanel Component"
        TabBar["Tab Bar<br/>基础设置 | 默认模型 | Sora 2 | 存储设置"]
        BasicTab["Basic Settings Tab (activeTab === 'basic')"]
    end
    
    subgraph "Provider Selection Grid"
        GeminiButton["Gemini API Button<br/>border-cyan-500 when selected"]
        YunwuButton["云雾 API Button<br/>border-purple-500 when selected"]
        CustomButton["自定义 API Button<br/>border-orange-500 when selected"]
    end
    
    subgraph "Configuration Forms"
        GeminiForm["Gemini Form<br/>- API Key input (password)<br/>- Eye icon toggle<br/>- Link to aistudio.google.com"]
        
        YunwuForm["Yunwu Form<br/>- API Key input (password)<br/>- Model dropdown<br/>- Refresh button<br/>- Shows '共 X 个可用模型'"]
        
        CustomForm["Custom Form<br/>- API URL input<br/>- API Key input (password)<br/>- Validation note"]
    end
    
    subgraph "Action Buttons"
        ClearButton["清除 Button<br/>Clears current provider config"]
        CancelButton["取消 Button<br/>Closes panel"]
        SaveButton["保存 Button<br/>Validates + Saves + Dispatches event"]
    end
    
    TabBar --> BasicTab
    BasicTab --> GeminiButton
    BasicTab --> YunwuButton
    BasicTab --> CustomButton
    
    GeminiButton -.selected.-> GeminiForm
    YunwuButton -.selected.-> YunwuForm
    CustomButton -.selected.-> CustomForm
    
    GeminiForm --> SaveButton
    YunwuForm --> SaveButton
    CustomForm --> SaveButton
    
    SaveButton --> ClearButton
    SaveButton --> CancelButton
```

**Sources:** [components/SettingsPanel.tsx:240-586]()

### State Management

The panel maintains the following state variables (declared at [components/SettingsPanel.tsx:17-30]()):

| State Variable | Type | Purpose |
|----------------|------|---------|
| `llmProvider` | `LLMProviderType` | Currently selected provider ('gemini' \| 'yunwu' \| 'custom') |
| `apiKey` | `string` | Gemini API key |
| `yunwuLlmApiKey` | `string` | Yunwu API key |
| `customApiUrl` | `string` | Custom endpoint base URL |
| `customApiKey` | `string` | Custom endpoint API key |
| `yunwuModels` | `string[]` | List of available Yunwu models |
| `yunwuDefaultModel` | `string` | Selected default Yunwu model |
| `showApiKey` / `showYunwuLlmApiKey` / `showCustomApiKey` | `boolean` | Password field visibility toggles |
| `isValidating` | `boolean` | API key validation in progress |
| `validationStatus` | `'idle' \| 'success' \| 'error'` | Validation result state |
| `isFetchingModels` | `boolean` | Model list fetch in progress |

**Sources:** [components/SettingsPanel.tsx:17-30]()

### Provider Selection UI

The provider selection grid at [components/SettingsPanel.tsx:306-354]() displays three buttons:

1. **Gemini API**: Blue gradient (`border-cyan-500`, `bg-cyan-500/10`)
2. **云雾 API**: Purple gradient (`border-purple-500`, `bg-purple-500/10`)
3. **自定义 API**: Orange gradient (`border-orange-500`, `bg-orange-500/10`)

Clicking a button:
- Updates `llmProvider` state
- Resets `validationStatus` to `'idle'`
- Clears error messages
- Conditionally renders the appropriate configuration form

**Sources:** [components/SettingsPanel.tsx:306-354]()

---

## Event System and Reactivity

The provider configuration system uses a custom DOM event to notify the application when provider settings change.

### Event Dispatch Flow

```mermaid
sequenceDiagram
    participant SettingsPanel
    participant window
    participant llmProviderManager
    participant geminiService
    participant AppNodes
    
    Note over SettingsPanel: User saves new provider config
    
    SettingsPanel->>window: dispatchEvent(new CustomEvent('llmProviderUpdated'))
    
    window->>llmProviderManager: Event listener triggered
    llmProviderManager->>llmProviderManager: Reload provider from localStorage
    llmProviderManager->>llmProviderManager: Reinitialize active provider
    
    window->>geminiService: Event listener triggered (if registered)
    geminiService->>geminiService: Refresh client instance
    
    window->>AppNodes: Event listeners on nodes (if any)
    AppNodes->>AppNodes: Update node status / retry failed operations
```

**Sources:** [components/SettingsPanel.tsx:146]()

### Event Registration

The `llmProviderUpdated` event is dispatched at [components/SettingsPanel.tsx:146]() immediately after successful validation and storage:

```typescript
// After saving to localStorage
window.dispatchEvent(new CustomEvent('llmProviderUpdated'));
setTimeout(onClose, 1000); // Close panel after 1 second
```

Components can listen for this event to reactively update their state when the provider changes:

```typescript
useEffect(() => {
  const handleProviderUpdate = () => {
    // Reload provider-specific configuration
    // Retry failed operations with new provider
  };
  
  window.addEventListener('llmProviderUpdated', handleProviderUpdate);
  return () => window.removeEventListener('llmProviderUpdated', handleProviderUpdate);
}, []);
```

**Sources:** [components/SettingsPanel.tsx:146](), [components/SettingsPanel.tsx:37-65]()

---

## Configuration Persistence

All LLM provider configuration is stored exclusively in browser `localStorage` with no server-side backup. This follows the platform's local-first architecture principle.

### Data Retention Policy

| Configuration Item | Persistence | Cleared When |
|-------------------|-------------|--------------|
| Provider selection (`LLM_API_PROVIDER`) | Permanent (until manually cleared) | User clears browser data or clicks "清除" button |
| API keys (all providers) | Permanent (until manually cleared) | User clears browser data or clicks "清除" button |
| Yunwu model list | Permanent (until manually re-fetched) | User clears browser data or clicks "刷新" button |
| Validation status | Session-only (component state) | Page refresh or settings panel close |

**Sources:** [components/SettingsPanel.tsx:40-65](), [components/SettingsPanel.tsx:151-172]()

### Clear Configuration Function

The "清除" button at [components/SettingsPanel.tsx:151-172]() removes the current provider's configuration:

```typescript
const handleClearApiKey = () => {
  if (llmProvider === 'gemini') {
    setApiKey('');
    localStorage.removeItem('GEMINI_API_KEY');
  } else if (llmProvider === 'yunwu') {
    setYunwuLlmApiKey('');
    localStorage.removeItem('YUNWU_API_KEY');
  } else {
    setCustomApiUrl('');
    setCustomApiKey('');
    localStorage.removeItem('CUSTOM_API_URL');
    localStorage.removeItem('CUSTOM_API_KEY');
  }
  
  setValidationStatus('idle');
  setErrorMessage('');
  window.dispatchEvent(new CustomEvent('llmProviderUpdated'));
};
```

Note that clearing Yunwu configuration does **not** remove `YUNWU_MODELS` or `YUNWU_DEFAULT_MODEL`, allowing the model list to persist across configuration changes.

**Sources:** [components/SettingsPanel.tsx:151-172]()

---

## Security Considerations

### API Key Storage

- **Storage Location**: Browser `localStorage` (client-side only)
- **Transmission**: API keys are sent directly from client to provider endpoints (Google/Yunwu/Custom)
- **Server Access**: The AIYOU backend server never sees or stores LLM API keys
- **Exposure Risk**: Keys are visible in browser DevTools localStorage inspector

### Password Field Masking

All API key input fields use `type="password"` by default with an eye icon toggle to reveal the key. This prevents shoulder-surfing but does not encrypt the stored value.

**Sources:** [components/SettingsPanel.tsx:369-386](), [components/SettingsPanel.tsx:398-415](), [components/SettingsPanel.tsx:478-496]()

### Validation Endpoint Security

The validation requests at [components/SettingsPanel.tsx:78-89]() include the API key as a query parameter:

```typescript
const url = `https://generativelanguage.googleapis.com/v1beta/models?key=${key}`;
```

This means API keys are visible in:
- Browser network logs
- Server access logs (on provider side)
- Potential HTTPS interceptors

This is unavoidable given the Gemini API's authentication scheme.

**Sources:** [components/SettingsPanel.tsx:78-89]()

---

## Integration with Node System

LLM provider configuration affects all nodes that generate text, images, or perform AI-based analysis. The `geminiService` is used throughout the node action handlers.

### Nodes Affected by Provider Configuration

| Node Type | Functions Using geminiService | Provider Restriction |
|-----------|-------------------------------|---------------------|
| `SCRIPT_PLANNER` | `generateScriptPlanner()` | No restriction |
| `SCRIPT_EPISODE` | `generateScriptEpisodes()` | No restriction |
| `CHARACTER_NODE` | `extractCharactersFromText()`, `generateCharacterProfile()`, `generateImages()` | Image generation works with all providers |
| `STORYBOARD_GENERATOR` | `generateDetailedStoryboard()` | No restriction |
| `STORYBOARD_IMAGE` | `generateImages()` | No restriction |
| `VIDEO_ANALYZER` | `analyzeVideo()` | **Requires Gemini** |
| `SORA_VIDEO_GENERATOR` | `generateVideo()` | **Requires Gemini** |
| `IMAGE_EDITOR` | `editImageWithText()` | **Requires Gemini** |

When a node attempts to use a restricted feature with a non-Gemini provider, the error from `requireGeminiProvider()` is caught and displayed to the user with a suggestion to switch providers.

**Sources:** [services/geminiService.ts:33-42](), [services/geminiService.ts:1086-1125](), [services/geminiService.ts:952-1083](), [services/geminiService.ts:1127-1131]()

---

# Page: Video Provider Configuration

# Video Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/SettingsPanel.tsx
- server/index.js
- services/ossService.ts
- services/soraConfigService.ts
- services/soraProviders/sutuProvider.ts
- services/soraProviders/yunwuProvider.ts
- services/soraService.ts

</details>



This page documents the video provider configuration system in AIYOU, which manages API credentials, provider selection, and model settings for Sora 2 video generation services. The system supports five third-party API providers (Sutu, Yunwu, Dayuapi, KIE, and Yijiapi) through a unified abstraction layer.

For information about the Sora video generation workflow and task submission, see [AI Service Integration](#4). For OSS storage configuration used with video providers, see [Storage and Persistence](#7.3).

## Provider System Overview

The video provider system implements a pluggable architecture where multiple third-party video generation APIs are abstracted behind a common interface. This allows the application to switch between providers without modifying node logic.

**Architecture Diagram: Provider Abstraction Layer**

```mermaid
graph TB
    subgraph "Frontend_Configuration"
        SettingsPanel["SettingsPanel.tsx<br/>SoraSettingsTab"]
        ConfigService["soraConfigService.ts<br/>getSoraProvider()<br/>getProviderApiKey()"]
    end
    
    subgraph "Service_Layer"
        SoraService["soraService.ts<br/>submitSoraTask()<br/>checkSoraTaskStatus()"]
        ProviderRegistry["soraProviders/index.ts<br/>getProvider()"]
    end
    
    subgraph "Provider_Implementations"
        SutuProvider["SutuProvider<br/>速创 API"]
        YunwuProvider["YunwuProvider<br/>云雾 API"]
        DayuapiProvider["DayuapiProvider<br/>大洋芋 API"]
        KieProvider["KieProvider<br/>KIE AI API"]
        YijiapiProvider["YijiapiProvider<br/>一加 API"]
    end
    
    subgraph "Backend_Proxy"
        ExpressServer["Express Server<br/>localhost:3002"]
        SutuEndpoint["/api/sutu/*"]
        YunwuEndpoint["/api/yunwu/*"]
        DayuapiEndpoint["/api/dayuapi/*"]
        KieEndpoint["/api/kie/*"]
        YijiapiEndpoint["/api/yijiapi/*"]
    end
    
    subgraph "External_APIs"
        SutuAPI["api.wuyinkeji.com"]
        YunwuAPI["yunwu.ai/v1/video"]
        DayuapiAPI["api.dyuapi.com"]
        KieAPI["api.kie.ai"]
        YijiapiAPI["hk-api.gptbest.vip"]
    end
    
    SettingsPanel --> ConfigService
    ConfigService --> LocalStorage[(LocalStorage<br/>sora_storage_config)]
    
    SoraService --> ConfigService
    SoraService --> ProviderRegistry
    
    ProviderRegistry --> SutuProvider
    ProviderRegistry --> YunwuProvider
    ProviderRegistry --> DayuapiProvider
    ProviderRegistry --> KieProvider
    ProviderRegistry --> YijiapiProvider
    
    SutuProvider --> ExpressServer
    YunwuProvider --> ExpressServer
    DayuapiProvider --> ExpressServer
    KieProvider --> ExpressServer
    YijiapiProvider --> ExpressServer
    
    ExpressServer --> SutuEndpoint
    ExpressServer --> YunwuEndpoint
    ExpressServer --> DayuapiEndpoint
    ExpressServer --> KieEndpoint
    ExpressServer --> YijiapiEndpoint
    
    SutuEndpoint --> SutuAPI
    YunwuEndpoint --> YunwuAPI
    DayuapiEndpoint --> DayuapiAPI
    KieEndpoint --> KieAPI
    YijiapiEndpoint --> YijiapiAPI
```

Sources: [services/soraService.ts:1-274](), [services/soraConfigService.ts:273-346](), [server/index.js:485-1237]()

## Available Providers

The system supports five video generation providers, each with different capabilities and pricing models.

| Provider | Code | Display Name | Default Model | Aspect Ratios | Durations |
|----------|------|--------------|---------------|---------------|-----------|
| Sutu | `sutu` | 速创 API | `sora-2-small` / `sora-2-pro` | 16:9, 9:16 | 10s, 15s, 25s |
| Yunwu | `yunwu` | 云雾 API | `veo3.1-fast` / `veo3.1` | 16:9, 9:16 | Auto |
| Dayuapi | `dayuapi` | 大洋芋 API | `sora-2` | 16:9, 9:16 | Auto |
| KIE | `kie` | KIE AI API | `sora-2` | 16:9, 9:16 | Auto |
| Yijiapi | `yijiapi` | 一加 API | `sora-2` | 16:9, 9:16 | 10s, 15s, 25s |

Sources: [services/soraConfigService.ts:14-15](), [services/soraProviders/sutuProvider.ts:22-24](), [services/soraProviders/yunwuProvider.ts:19-21]()

## Configuration Storage Schema

All video provider settings are stored in `localStorage` under the key `sora_storage_config`. The configuration object uses a unified schema with provider-specific fields.

**Configuration Data Model**

```mermaid
graph LR
    subgraph "LocalStorage_Key:_sora_storage_config"
        Config["SoraStorageConfig"]
        
        Provider["provider: SoraProviderType<br/>'sutu' | 'yunwu' | 'dayuapi' | 'kie' | 'yijiapi'"]
        
        ApiKeys["API Keys<br/>apiKey (legacy)<br/>sutuApiKey<br/>yunwuApiKey<br/>dayuapiApiKey<br/>kieApiKey<br/>yijiapiApiKey"]
        
        VideoPlatformKeys["videoPlatformKeys<br/>Record<string, string><br/>For VIDEO_GENERATOR nodes"]
        
        Config --> Provider
        Config --> ApiKeys
        Config --> VideoPlatformKeys
    end
```

**Configuration Service Functions:**

| Function | Purpose | File Location |
|----------|---------|---------------|
| `getSoraProvider()` | Retrieve active provider | [services/soraConfigService.ts:280-283]() |
| `saveSoraProvider(provider)` | Save provider selection | [services/soraConfigService.ts:289-293]() |
| `getProviderApiKey()` | Get API key for current provider | [services/soraConfigService.ts:299-321]() |
| `saveProviderApiKey(provider, key)` | Save API key for provider | [services/soraConfigService.ts:328-346]() |
| `getVideoPlatformApiKey(code)` | Get API key for video platform | [services/soraConfigService.ts:437-442]() |
| `saveVideoPlatformApiKey(code, key)` | Save video platform API key | [services/soraConfigService.ts:449-459]() |

Sources: [services/soraConfigService.ts:273-479]()

## API Key Management

Each provider requires a separate API key. The system manages these keys through a centralized configuration service with provider-specific storage fields.

**API Key Storage and Retrieval Flow**

```mermaid
sequenceDiagram
    participant User
    participant SettingsPanel
    participant ConfigService
    participant LocalStorage
    participant SoraService
    
    Note over User,LocalStorage: Configuration Phase
    User->>SettingsPanel: Select provider (e.g., 'yunwu')
    SettingsPanel->>ConfigService: saveSoraProvider('yunwu')
    ConfigService->>LocalStorage: Set provider='yunwu'
    
    User->>SettingsPanel: Enter yunwuApiKey
    SettingsPanel->>ConfigService: saveProviderApiKey('yunwu', key)
    ConfigService->>LocalStorage: Set yunwuApiKey=key
    
    Note over User,SoraService: Video Generation Phase
    SoraService->>ConfigService: getSoraProvider()
    ConfigService->>LocalStorage: Get provider
    LocalStorage-->>ConfigService: 'yunwu'
    
    SoraService->>ConfigService: getProviderApiKey()
    ConfigService->>LocalStorage: Get yunwuApiKey
    LocalStorage-->>ConfigService: API key
    ConfigService-->>SoraService: API key
    
    SoraService->>SoraService: getProvider('yunwu')
    SoraService->>YunwuProvider: submitTask(params, apiKey)
```

**Provider-Specific Key Storage:**

```typescript
// Legacy field (backward compatibility with Sutu)
config.apiKey: string

// Provider-specific fields
config.sutuApiKey: string       // 速创 API
config.yunwuApiKey: string      // 云雾 API  
config.dayuapiApiKey: string    // 大洋芋 API
config.kieApiKey: string        // KIE AI API
config.yijiapiApiKey: string    // 一加 API

// Video platform keys (for STORYBOARD_VIDEO_GENERATOR)
config.videoPlatformKeys: Record<string, string>
```

Sources: [services/soraConfigService.ts:299-346](), [services/soraConfigService.ts:437-479](), [components/SettingsPanel.tsx:1-590]()

## Model Configuration

Each provider supports different model names and configurations. The system uses `getSoraModelName()` to dynamically select the appropriate model based on provider and quality settings.

**Model Selection Matrix:**

| Provider | HD=false | HD=true |
|----------|----------|---------|
| Sutu | `sora-2-small` | `sora-2-pro` |
| Yunwu | `veo3.1-fast` | `veo3.1` |
| Dayuapi | `sora-2` | `sora-2` |
| KIE | `sora-2` | `sora-2` |
| Yijiapi | `sora-2` | `sora-2-pro` |

The model configuration is accessed through:
- [services/soraModelConfig.ts]() - `getSoraModelName(provider, isHD)`
- [services/soraConfigService.ts:18-155]() - `DEFAULT_SORA_MODELS` array with 9 model variants

Sources: [services/soraProviders/sutuProvider.ts:53](), [services/soraProviders/yunwuProvider.ts:69](), [services/soraConfigService.ts:18-155]()

## Provider Implementation Details

Each provider implements the `SoraProvider` interface with two core methods: `submitTask()` and `checkStatus()`. Providers transform the unified `Sora2UserConfig` into provider-specific API parameters.

**Provider Interface and Configuration Transformation**

```mermaid
graph TB
    subgraph "Common_Interface"
        SoraProvider["SoraProvider Interface<br/>submitTask(params, apiKey)<br/>checkStatus(taskId, apiKey)"]
        
        UserConfig["Sora2UserConfig<br/>aspect_ratio: '16:9' | '9:16'<br/>duration: '10' | '15' | '25'<br/>hd: boolean"]
    end
    
    subgraph "Sutu_Provider"
        SutuTransform["transformConfig()<br/>aspectRatio: '16:9' | '9:16'<br/>duration: '10' | '15' | '25'<br/>size: 'small' (standard only)"]
        
        SutuSubmit["submitTask()<br/>application/x-www-form-urlencoded<br/>POST /api/sutu/create"]
        
        SutuStatus["checkStatus()<br/>GET /api/sutu/query?id=<br/>Status: 0,1,2,3 -> mapped"]
    end
    
    subgraph "Yunwu_Provider"
        YunwuTransform["transformConfig()<br/>aspect_ratio: '16:9' | '9:16'<br/>enhance_prompt: false<br/>enable_upsample: true"]
        
        YunwuSubmit["submitTask()<br/>application/json<br/>POST /api/yunwu/create"]
        
        YunwuStatus["checkStatus()<br/>GET /api/yunwu/query?id=<br/>Root-level status & progress"]
    end
    
    UserConfig --> SutuTransform
    UserConfig --> YunwuTransform
    
    SutuTransform --> SutuSubmit
    SutuSubmit --> SutuStatus
    
    YunwuTransform --> YunwuSubmit
    YunwuSubmit --> YunwuStatus
```

**Sutu Provider Configuration Mapping:**

| User Config | HD=false | HD=true |
|-------------|----------|---------|
| duration='10' | `duration=10, size=small` | `duration=15` (HD 15s) |
| duration='15' | `duration=15, size=small` | `duration=15` (HD 15s) |
| duration='25' | `duration=15, size=small` | `duration=25` (SD 25s) |

Implementation: [services/soraProviders/sutuProvider.ts:30-91]()

**Yunwu Provider Configuration:**

Yunwu uses the Veo 3.1 API format:
- `aspect_ratio`: Passed directly ('16:9' or '9:16')
- `enhance_prompt`: Set to `false` to avoid translation service timeout
- `enable_upsample`: Set to `true` for quality enhancement
- Duration and size are auto-determined by the Veo model

Implementation: [services/soraProviders/yunwuProvider.ts:30-72]()

Sources: [services/soraProviders/sutuProvider.ts:22-145](), [services/soraProviders/yunwuProvider.ts:19-132]()

## Backend Proxy Architecture

All provider API calls are routed through the Express backend server at `localhost:3002` to handle CORS, API key management, and request logging.

**Backend Proxy Endpoints**

```mermaid
graph TB
    subgraph "Provider_Frontend"
        SutuProviderClass["SutuProvider.submitTask()"]
        YunwuProviderClass["YunwuProvider.submitTask()"]
        DayuapiProviderClass["DayuapiProvider.submitTask()"]
        KieProviderClass["KieProvider.submitTask()"]
    end
    
    subgraph "Express_Server_localhost:3002"
        SutuCreate["POST /api/sutu/create<br/>FormData: prompt, model,<br/>url, aspectRatio, duration"]
        SutuQuery["GET /api/sutu/query?id=<br/>Returns: status, remote_url"]
        
        YunwuCreate["POST /api/yunwu/create<br/>JSON: prompt, model, images,<br/>aspect_ratio, enhance_prompt"]
        YunwuQuery["GET /api/yunwu/query?id=<br/>Returns: status, progress,<br/>detail.generations[0].url"]
        
        DayuapiCreate["POST /api/dayuapi/create<br/>JSON: prompt, model, image_url"]
        DayuapiQuery["GET /api/dayuapi/query?id=<br/>Returns: output[0].url"]
        
        KieCreate["POST /api/kie/create<br/>JSON: model, input"]
        KieQuery["GET /api/kie/query?taskId=<br/>Returns: data.resultJson"]
    end
    
    subgraph "External_Services"
        SutuAPI["api.wuyinkeji.com<br/>速创 API"]
        YunwuAPI["yunwu.ai/v1/video<br/>云雾 API"]
        DayuapiAPI["api.dyuapi.com/v1/videos<br/>大洋芋 API"]
        KieAPI["api.kie.ai/api/v1/jobs<br/>KIE AI API"]
    end
    
    SutuProviderClass -->|X-API-Key header| SutuCreate
    SutuCreate -->|Authorization: Bearer| SutuAPI
    SutuQuery -->|Authorization: Bearer| SutuAPI
    
    YunwuProviderClass -->|X-API-Key header| YunwuCreate
    YunwuCreate -->|Authorization: Bearer| YunwuAPI
    YunwuQuery -->|Authorization: Bearer| YunwuAPI
    
    DayuapiProviderClass -->|X-API-Key header| DayuapiCreate
    DayuapiCreate -->|Authorization: Bearer| DayuapiAPI
    DayuapiQuery -->|Authorization: Bearer| DayuapiAPI
    
    KieProviderClass -->|X-API-Key header| KieCreate
    KieCreate -->|Authorization: Bearer| KieAPI
    KieQuery -->|Authorization: Bearer| KieAPI
```

**Proxy Endpoint Implementation Details:**

| Endpoint | Method | Request Body | Response Fields |
|----------|--------|--------------|-----------------|
| `/api/sutu/create` | POST | `prompt, model, url, aspectRatio, duration, size` | `data.id, status` |
| `/api/sutu/query` | GET | Query: `id` | `data.status, data.remote_url` |
| `/api/yunwu/create` | POST | `prompt, model, images[], aspect_ratio, enhance_prompt, enable_upsample` | `id, status` |
| `/api/yunwu/query` | GET | Query: `id` | `status, progress, detail.generations[0].url` |
| `/api/dayuapi/create` | POST | `prompt, model, image_url` | `id, status` |
| `/api/dayuapi/query` | GET | Query: `id` | `output[0].url` |
| `/api/kie/create` | POST | `model, input{image_urls, aspect_ratio, n_frames, prompt}` | `data.taskId` |
| `/api/kie/query` | GET | Query: `taskId` | `data.resultJson` |

Sources: [server/index.js:486-625]() (Yunwu), [server/index.js:722-891]() (Dayuapi), [server/index.js:962-1040]() (KIE)

## Configuration UI Components

The Settings Panel provides a dedicated tab for Sora 2 configuration, rendered by the `SoraSettingsTab` component.

**Settings Panel Tab Structure:**

```mermaid
graph TB
    SettingsPanel["SettingsPanel.tsx<br/>activeTab state"]
    
    BasicTab["Basic Tab<br/>LLM Provider Config"]
    ModelsTab["Models Tab<br/>ModelPriorityTab"]
    SoraTab["Sora Tab<br/>SoraSettingsTab"]
    StorageTab["Storage Tab<br/>StorageSettingsPanel"]
    
    SettingsPanel --> BasicTab
    SettingsPanel --> ModelsTab
    SettingsPanel --> SoraTab
    SettingsPanel --> StorageTab
    
    SoraTab --> ProviderSelector["Provider Radio Buttons<br/>Sutu, Yunwu, Dayuapi, KIE, Yijiapi"]
    SoraTab --> ApiKeyInput["API Key Input Field<br/>Per-provider password field"]
    SoraTab --> OSSConfig["OSS Configuration<br/>Tencent COS, Aliyun, ImgBB"]
    SoraTab --> TestConnection["Test Connection Button<br/>Upload test image"]
```

The Settings Panel is accessed through:
1. UI Store: `useUIStore().openSettingsPanel()`
2. Tab Navigation: `activeTab` state controls which config screen is shown
3. Tab Order: `'basic' | 'models' | 'sora' | 'storage'`

Sources: [components/SettingsPanel.tsx:22-294](), [components/settings/SoraSettingsTab.tsx]() (referenced but not provided)

## Provider Selection Workflow

When a video generation task is submitted, the system follows this workflow to select and use the configured provider:

**Task Submission Flow with Provider Selection**

```mermaid
sequenceDiagram
    participant Node as "SORA_VIDEO_GENERATOR Node"
    participant Service as "soraService.ts"
    participant Config as "soraConfigService.ts"
    participant Registry as "getProvider()"
    participant Provider as "Active Provider Instance"
    participant Backend as "Express Server :3002"
    participant API as "External Provider API"
    
    Node->>Service: submitSoraTask(prompt, imageUrl, config)
    Service->>Config: getSoraProvider()
    Config-->>Service: 'yunwu'
    
    Service->>Config: getProviderApiKey()
    Config-->>Service: yunwuApiKey
    
    Service->>Service: Validate API key exists
    alt No API Key
        Service-->>Node: Error: "请先在设置中配置云雾 API Key"
    end
    
    Service->>Registry: getProvider('yunwu')
    Registry-->>Service: YunwuProvider instance
    
    Service->>Provider: submitTask(params, apiKey, context)
    Provider->>Provider: transformConfig(userConfig)
    Provider->>Backend: POST /api/yunwu/create
    
    Backend->>API: POST with Authorization header
    API-->>Backend: taskId, status
    Backend-->>Provider: Response JSON
    
    Provider-->>Service: SoraSubmitResult{ id, status, progress }
    Service-->>Node: taskId for polling
```

Sources: [services/soraService.ts:39-85](), [services/soraConfigService.ts:280-321](), [services/soraProviders/yunwuProvider.ts:54-132]()

## Error Handling and Validation

The provider system implements multi-layer error handling:

**Validation Layers:**

1. **Configuration Validation** ([services/soraConfigService.ts:299-321]()):
   - Check if provider is selected
   - Validate API key exists and is non-empty
   - Return `null` if not configured

2. **Service Layer Validation** ([services/soraService.ts:46-52]()):
   - Throw error if API key is missing
   - Display provider-specific error message (e.g., "请先在设置中配置速创 API Key")

3. **Provider-Specific Validation** ([services/soraProviders/yunwuProvider.ts:32-40]()):
   - Defensive checks for required config fields
   - Validate `aspect_ratio` is present
   - Ensure `userConfig` is not undefined/null

4. **Backend Proxy Validation** ([server/index.js:499-506]()):
   - Check `X-API-Key` header presence
   - Validate request body has required fields
   - Return 400/401 status codes for validation failures

5. **API Response Validation** ([services/soraProviders/yunwuProvider.ts:91-105]()):
   - Check HTTP status code
   - Parse JSON response safely
   - Throw `SoraAPIError` with provider context

Sources: [services/soraService.ts:39-85](), [services/soraProviders/yunwuProvider.ts:54-132](), [server/index.js:492-625]()

## Status Mapping and Polling

Each provider returns different status codes. The provider implementations map these to a unified status enum.

**Unified Status Model:**

```typescript
type SoraVideoStatus = 'queued' | 'processing' | 'completed' | 'error';
```

**Provider-Specific Status Mappings:**

| Provider | API Status | Mapped Status |
|----------|------------|---------------|
| **Sutu** | 0 | `queued` |
| | 1 | `completed` |
| | 2 | `error` |
| | 3 | `processing` |
| **Yunwu** | pending | `queued` |
| | processing, in_progress | `processing` |
| | completed, succeeded | `completed` |
| | failed, error | `error` |
| **Dayuapi** | pending | `queued` |
| | processing | `processing` |
| | completed | `completed` |
| | failed | `error` |

**Polling Implementation:**

The polling loop is implemented in [services/soraService.ts:116-192]():
- Default interval: 10 seconds
- Max attempts: 240 (40 minutes total)
- Progress callback: `onProgress(progress)` updates node UI
- Completion check: Status must be 'completed' AND `videoUrl` must exist
- Defense: Validates status field exists to prevent infinite loops

Sources: [services/soraService.ts:116-192](), [services/soraProviders/sutuProvider.ts:196-204](), [services/soraProviders/yunwuProvider.ts:194-213]()

---

# Page: Storage and Persistence

# Storage and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Node.tsx
- components/SettingsPanel.tsx
- server/index.js
- services/ossService.ts
- services/soraConfigService.ts
- services/soraProviders/sutuProvider.ts
- services/soraProviders/yunwuProvider.ts
- services/soraService.ts

</details>



This page documents the multi-layered storage architecture used by AIYOU to persist configuration, cache media assets, and synchronize project data. The platform implements a **local-first architecture** with optional cloud synchronization, ensuring the application can function offline while providing cloud backup capabilities when available.

For information about API key configuration and provider selection, see [LLM Provider Configuration](#7.1) and [Video Provider Configuration](#7.2). For details about the state management layer that sits above storage, see [State Management](#2.2).

---

## Storage Architecture Overview

AIYOU uses four distinct storage layers, each optimized for different types of data and access patterns:

```mermaid
graph TB
    subgraph "Frontend Application"
        App["App.tsx<br/>Application Root"]
        EditorStore["useEditorStore<br/>Zustand State"]
        UIStore["useUIStore<br/>UI State"]
    end
    
    subgraph "Browser Storage Layer"
        LocalStorage["localStorage<br/>Configuration & Keys"]
        IndexedDB["IndexedDB<br/>Media Cache"]
    end
    
    subgraph "Backend Services"
        SidecarServer["Node.js Server<br/>:3002"]
        Database["SQLite/PostgreSQL<br/>Projects & Nodes"]
    end
    
    subgraph "Cloud Storage"
        TencentCOS["Tencent COS<br/>Media Assets"]
        ImgBB["ImgBB<br/>Free Image Hosting"]
    end
    
    App -->|"initSync()"| SidecarServer
    App -->|"loads config"| LocalStorage
    
    EditorStore -->|"serialize to"| LocalStorage
    EditorStore -->|"sync via middleware"| SidecarServer
    
    UIStore -->|"persist settings"| LocalStorage
    
    App -->|"cache images"| IndexedDB
    
    SidecarServer -->|"persist projects"| Database
    SidecarServer -->|"proxy uploads"| TencentCOS
    SidecarServer -->|"proxy uploads"| ImgBB
    
    LocalStorage -.->|"API keys"| App
    Database -.->|"load on startup"| EditorStore
```

**Sources:** [App.tsx:241-328](), [services/soraConfigService.ts:1-479](), [services/ossService.ts:1-640](), [server/index.js:1-1000]()

---

## LocalStorage Schemas

LocalStorage serves as the primary configuration store for API keys, user preferences, and provider settings. The platform uses structured JSON schemas with specific key prefixes for organization.

### LLM Configuration Schema

```mermaid
graph LR
    subgraph "LLM Config Keys"
        GEMINI["GEMINI_API_KEY<br/>Google API Key"]
        PROVIDER["LLM_API_PROVIDER<br/>gemini | yunwu | custom"]
        YUNWU["YUNWU_API_KEY<br/>Yunwu API Key"]
        YUNWU_MODELS["YUNWU_MODELS<br/>JSON Array of Models"]
        YUNWU_DEFAULT["YUNWU_DEFAULT_MODEL<br/>Selected Model"]
        CUSTOM_URL["CUSTOM_API_URL<br/>Custom Endpoint"]
        CUSTOM_KEY["CUSTOM_API_KEY<br/>Custom API Key"]
    end
    
    PROVIDER -->|"determines which key to use"| GEMINI
    PROVIDER -->|"determines which key to use"| YUNWU
    PROVIDER -->|"determines which key to use"| CUSTOM_URL
```

| Key | Type | Purpose | Example |
|-----|------|---------|---------|
| `GEMINI_API_KEY` | string | Google Gemini API key | `"AIzaSy..."` |
| `LLM_API_PROVIDER` | `'gemini'` \| `'yunwu'` \| `'custom'` | Active LLM provider | `"gemini"` |
| `YUNWU_API_KEY` | string | Yunwu service API key | `"sk-..."` |
| `YUNWU_MODELS` | JSON array | Available models list | `["gemini-2.0-flash-exp", ...]` |
| `YUNWU_DEFAULT_MODEL` | string | Selected default model | `"gemini-2.0-flash-exp"` |
| `CUSTOM_API_URL` | string | Custom API base URL | `"https://api.example.com"` |
| `CUSTOM_API_KEY` | string | Custom provider API key | `"custom-key-123"` |

**Sources:** [components/SettingsPanel.tsx:37-65](), [components/SettingsPanel.tsx:112-149]()

### Sora Video Provider Configuration

The Sora configuration is stored as a single JSON object under the `sora_storage_config` key:

```typescript
interface SoraStorageConfig {
  provider?: 'sutu' | 'yunwu' | 'dayuapi' | 'kie' | 'yijiapi';
  apiKey?: string;           // Legacy: Sutu API key
  sutuApiKey?: string;       // Sutu API key (explicit)
  yunwuApiKey?: string;      // Yunwu API key
  dayuapiApiKey?: string;    // Dayuapi API key
  kieApiKey?: string;        // KIE AI API key
  yijiapiApiKey?: string;    // Yijiapi API key
  videoPlatformKeys?: Record<string, string>;  // Platform-specific keys
}
```

**Key Functions:**

- `getSoraStorageConfig()` - Retrieves and parses the config object
- `saveSoraStorageConfig(config)` - Serializes and stores config
- `getSoraProvider()` - Returns active provider name (default: `'sutu'`)
- `getProviderApiKey()` - Returns API key for current provider

**Sources:** [services/soraConfigService.ts:159-183](), [services/soraConfigService.ts:280-321]()

### OSS Configuration Schema

Cloud storage configuration is stored under `sora_oss_config`:

```typescript
interface OSSConfig {
  provider: 'tencent' | 'aliyun' | 'imgbb';
  bucket?: string;          // COS/OSS bucket name
  region?: string;          // Region identifier
  accessKey?: string;       // Access key (or ImgBB API key)
  secretKey?: string;       // Secret key (cloud providers only)
  imgbbApiKey?: string;     // ImgBB specific API key
  imgbbExpiration?: number; // Optional expiration time (seconds)
}
```

**Key Functions:**

- `getOSSConfig()` - Returns parsed config or `null` if invalid/empty
- `saveOSSConfig(config)` - Persists OSS configuration
- `testOSSConnection(config, onProgress?)` - Validates config by uploading test image

**Validation Logic:** The `getOSSConfig()` function returns `null` if API keys are empty or incomplete, triggering automatic fallback to local storage mode [services/soraConfigService.ts:189-215]().

**Sources:** [services/soraConfigService.ts:189-226](), [services/ossService.ts:456-528]()

### Workflow and Project Data

| Key | Type | Purpose |
|-----|------|---------|
| `workflows` | JSON array | Saved workflow definitions (local-only mode) |
| `assetHistory` | JSON array | Recently generated media assets |
| `syncProjectId` | string | Currently synced backend project ID |

**Sources:** [App.tsx:126-147]()

---

## IndexedDB Caching Strategy

AIYOU uses IndexedDB for caching generated images to reduce redundant API calls. **Video caching is explicitly disabled** to avoid main thread blocking with large files.

### Image Cache Implementation

```mermaid
graph TD
    GenerateImage["Generate Image<br/>via Gemini API"]
    CheckCache["checkImageNodeCache(node)"]
    IndexedDB["IndexedDB<br/>Image Store"]
    SaveCache["saveImageNodeOutput(node, imageUrl)"]
    
    GenerateImage --> CheckCache
    CheckCache -->|"cache hit"| Return["Return Cached URL"]
    CheckCache -->|"cache miss"| APICall["Call Gemini API"]
    APICall --> SaveCache
    SaveCache --> IndexedDB
    SaveCache --> Return
```

**Cache Helper Functions:**

- `checkImageNodeCache(node: AppNode)` - Returns cached URL or `null`
- `saveImageNodeOutput(node, imageUrl)` - Stores image URL in IndexedDB
- `checkVideoNodeCache(node)` - **Always returns `null`** (disabled)
- `saveVideoNodeOutput(node, videoUrl)` - **No-op** (disabled to prevent blocking)

**Disabled Video Caching:**

The `saveVideoToDatabase()` function explicitly skips IndexedDB to avoid UI freezing:

```typescript
// App.tsx:79-82
async function saveVideoToDatabase(videoUrl: string, taskId: string, 
                                   taskNumber: number, soraPrompt: string): Promise<string> {
    // 直接返回 taskId，不保存到 IndexedDB 避免阻塞主线程
    return taskId;
}
```

**Sources:** [App.tsx:79-82](), [utils/storageHelper.ts](), [utils/cacheChecker.ts]()

---

## Cloud Storage Integration

The platform supports three cloud storage providers for uploading reference images and media assets required by video generation APIs.

### Upload Flow Architecture

```mermaid
sequenceDiagram
    participant Node as "Node Component"
    participant OSS as "ossService.ts"
    participant Backend as "Backend Server<br/>:3002"
    participant Cloud as "Cloud Provider<br/>(COS/ImgBB)"
    
    Note over Node,Cloud: Upload Reference Image for Sora Video
    
    Node->>OSS: uploadFileToOSS(blob, fileName, config)
    
    alt Image Format Conversion
        OSS->>OSS: convertImageToPNG(blob)
        Note over OSS: Ensures Sora API compatibility
    end
    
    alt Provider: Tencent COS
        OSS->>Backend: POST /api/upload-oss
        Backend->>Cloud: COS.putObject(buffer)
        Cloud-->>Backend: Upload Success
        Backend-->>OSS: {url: "https://..."}
    end
    
    alt Provider: ImgBB
        OSS->>OSS: blobToBase64(blob)
        OSS->>Cloud: POST https://api.imgbb.com/1/upload
        Cloud-->>OSS: {data: {url}}
    end
    
    alt Provider: Local Fallback
        OSS->>Backend: POST /api/upload-local
        Backend->>Backend: fs.writeFile(uploads/...)
        Backend-->>OSS: {url: "http://localhost:3002/..."}
    end
    
    OSS-->>Node: Return URL
```

**Sources:** [services/ossService.ts:596-639](), [server/index.js:77-169](), [server/index.js:183-243]()

### Image Format Conversion

To ensure compatibility with Sora API (which rejects WebP and other formats), all images are automatically converted to PNG before upload:

```typescript
// services/ossService.ts:46-88
async function convertImageToPNG(blob: Blob): Promise<Blob> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    const canvas = document.createElement('canvas');
    canvas.width = img.naturalWidth || img.width;
    canvas.height = img.naturalHeight || img.height;
    
    const ctx = canvas.getContext('2d');
    ctx.drawImage(img, 0, 0);
    
    canvas.toBlob((pngBlob) => {
      resolve(pngBlob);
    }, 'image/png');  // ← Force PNG format
  });
}
```

**Note:** ImgBB provider skips PNG conversion as it supports multiple formats natively [services/ossService.ts:621-629]().

**Sources:** [services/ossService.ts:46-88](), [services/ossService.ts:618-629]()

### Backend Upload Endpoints

The Node.js sidecar server provides proxy endpoints for secure API key handling:

| Endpoint | Method | Purpose | Body Format |
|----------|--------|---------|-------------|
| `/api/upload-oss` | POST | Upload to Tencent COS | multipart/form-data |
| `/api/upload-local` | POST | Local file storage fallback | multipart/form-data |
| `/api/oss-upload-url` | GET | Generate presigned URL | query params |

**Tencent COS Upload Logic:**

[server/index.js:77-169]()

1. Validates file type (images, videos, audio)
2. Enforces 50MB size limit
3. Generates unique filename with timestamp + random ID
4. Uses `cos-nodejs-sdk-v5` to upload to COS
5. Returns public URL: `https://{bucket}.cos.{region}.myqcloud.com/{fileName}`

**Local Storage Fallback:**

[server/index.js:183-243]()

When OSS is not configured, files are saved locally:

- Directory: `server/uploads/{projectId}/{episodeId}/{typeFolder}/`
- Returns URL: `http://localhost:3002/uploads/{projectId}/{episodeId}/{typeFolder}/{fileName}`

**Sources:** [server/index.js:77-169](), [server/index.js:183-243]()

---

## Backend Database Synchronization

AIYOU implements a **sync middleware** pattern that coordinates between local Zustand stores and the backend database, enabling optional cloud persistence.

### Sync Middleware Architecture

```mermaid
graph TB
    subgraph "Frontend State"
        EditorStore["useEditorStore<br/>{nodes, connections, groups}"]
        LocalState["Local State<br/>(in-memory)"]
    end
    
    subgraph "Sync Middleware"
        InitSync["initSync()<br/>Check Backend Availability"]
        SetProjectId["setSyncProjectId(id)<br/>Bind to Project"]
        SetOnline["setOnlineStatus(bool)<br/>Connection State"]
        SyncMiddleware["syncMiddleware<br/>Auto-sync Changes"]
    end
    
    subgraph "Backend API"
        GetProjects["/api/projects<br/>List Projects"]
        GetProject["/api/projects/:id<br/>Load Project Data"]
        CreateProject["/api/projects<br/>Create New Project"]
        UpdateNodes["/api/nodes<br/>Batch Update"]
    end
    
    subgraph "Backend Database"
        ProjectsTable["projects<br/>{id, title, created_at}"]
        NodesTable["nodes<br/>{id, project_id, type, data}"]
        ConnectionsTable["connections<br/>{id, from_node, to_node}"]
    end
    
    EditorStore -->|"state changes"| SyncMiddleware
    SyncMiddleware -->|"debounced sync"| UpdateNodes
    
    InitSync -->|"on app start"| GetProjects
    GetProjects --> ProjectsTable
    
    SetProjectId -->|"load data"| GetProject
    GetProject --> NodesTable
    GetProject --> ConnectionsTable
    
    UpdateNodes --> NodesTable
    UpdateNodes --> ConnectionsTable
    
    NodesTable -.->|"load on startup"| EditorStore
```

**Sources:** [App.tsx:241-328](), [services/api.ts](), [services/syncMiddleware.ts]()

### Initialization Flow

On application startup, the sync system attempts to connect to the backend:

[App.tsx:241-328]()

```typescript
const loadData = async () => {
  try {
    const apiOnline = await initSync();
    
    if (apiOnline) {
      const projectsRes = await getProjects();
      let projectId: string | null = null;
      
      if (projectsRes.success && projectsRes.data.length > 0) {
        // Build workflows from database projects
        const dbWorkflows = projectsRes.data.map(p => ({
          id: `wf-db-${p.id}`,
          title: p.title,
          projectId: p.id,
          nodes: [], connections: [], groups: []
        }));
        setWorkflows(dbWorkflows);
        projectId = projectsRes.data[0].id;
      } else {
        // Create default project if none exist
        const createRes = await createProject('默认项目');
        projectId = createRes.data.id;
      }
      
      // Bind sync middleware to project
      setSyncProjectId(projectId);
      setOnlineStatus(true);
      
      // Load project data
      const projectRes = await getProject(projectId);
      const { nodes, connections, groups } = projectRes.data;
      setNodes(mapDbNodes(nodes));
      setConnections(mapDbConnections(connections));
      setGroups(groups || []);
    } else {
      // Backend unavailable - offline mode
      setOnlineStatus(false);
      console.warn('[App] Backend unreachable, canvas empty');
    }
  } catch (e) {
    console.error("Failed to load from database", e);
  } finally {
    setIsLoaded(true);
  }
};
```

**Key Functions:**

- `initSync()` - Tests backend availability, returns boolean
- `setSyncProjectId(id)` - Configures middleware to sync to specific project
- `setOnlineStatus(bool)` - Toggles online/offline mode
- `isApiAvailable()` - Health check endpoint (`/api/health`)

**Sources:** [App.tsx:241-328](), [services/syncMiddleware.ts]()

### Data Mapping

Backend database schema differs from frontend types, requiring transformation:

**Node Mapping:**

```typescript
// App.tsx:284-290
const mappedNodes = dbNodes.map((n: any) => {
  let data = n.data || {};
  if (typeof data === 'string') { 
    try { data = JSON.parse(data); } 
    catch { data = {}; } 
  }
  return { ...n, data, inputs, title: getNodeNameCN(n.type) };
});
```

**Connection Mapping:**

```typescript
// App.tsx:291-293
const mappedConns = (dbConns || []).map((c: any) => ({
  id: c.id, 
  from: c.from_node || c.from, 
  to: c.to_node || c.to,
}));
```

**Sources:** [App.tsx:284-296]()

---

## Sora Video Storage Flow

Video generation creates a complex storage chain involving reference images, task metadata, and result URLs.

### Reference Image Upload Process

```mermaid
sequenceDiagram
    participant Node as "SORA_VIDEO_GENERATOR"
    participant Service as "soraService.ts"
    participant OSS as "ossService.ts"
    participant Backend as "Backend Server"
    participant Provider as "Sora Provider API"
    
    Note over Node,Provider: Step 1: Upload Reference Image
    
    Node->>Service: generateSoraVideo(taskGroup)
    
    alt Reference Image is Base64
        Service->>Service: Check if referenceImage starts with 'data:'
        Service->>OSS: uploadFileToOSS(base64, fileName, ossConfig)
        OSS->>OSS: convertImageToPNG(blob)
        OSS->>Backend: POST /api/upload-oss
        Backend->>Backend: Upload to Tencent COS
        Backend-->>OSS: Return URL
        OSS-->>Service: referenceImageUrl
    end
    
    Note over Node,Provider: Step 2: Submit Video Task
    
    Service->>Provider: submitSoraTask(prompt, referenceImageUrl, config)
    Provider-->>Service: {id: taskId, status: 'queued'}
    
    Note over Node,Provider: Step 3: Poll Until Complete
    
    loop Every 5 seconds
        Service->>Provider: checkSoraTaskStatus(taskId)
        Provider-->>Service: {status, progress, videoUrl?}
    end
    
    Provider-->>Service: {status: 'completed', videoUrl}
    Service-->>Node: Update taskGroup with videoUrl
```

**Sources:** [services/soraService.ts:197-273](), [services/soraProviders/yunwuProvider.ts:54-132]()

### Task Group Persistence

Sora video generation tasks are stored in node data, **not** in IndexedDB:

```typescript
interface SoraTaskGroup {
  id: string;
  taskNumber: number;
  soraPrompt: string;
  referenceImage?: string;     // Base64 or URL
  soraTaskId?: string;          // Provider task ID
  generationStatus: 'idle' | 'uploading' | 'generating' | 'completed' | 'failed';
  progress: number;
  videoUri?: string;            // Final video URL
  sora2Config: {
    aspect_ratio: '16:9' | '9:16';
    duration: '10' | '15' | '25';
    hd: boolean;
  };
}
```

Task groups are persisted as part of the node's `data` field, which syncs to the backend database automatically via the sync middleware.

**Sources:** [types.ts](), [services/soraService.ts:197-273]()

### Restored Polling on Page Refresh

When the page reloads, AIYOU automatically restores polling for in-progress video tasks:

[App.tsx:334-524]()

```typescript
useEffect(() => {
  if (!isLoaded) return;
  
  const restoreSoraPolling = async () => {
    const soraNodes = nodes.filter(n => n.type === NodeType.SORA_VIDEO_GENERATOR);
    
    for (const node of soraNodes) {
      const taskGroups = node.data.taskGroups || [];
      const generatingTasks = taskGroups.filter(tg =>
        (tg.generationStatus === 'generating' || tg.generationStatus === 'uploading') &&
        tg.soraTaskId &&
        !restoredTasksRef.current.has(tg.soraTaskId)
      );
      
      for (const tg of generatingTasks) {
        restoredTasksRef.current.add(tg.soraTaskId);
        
        // Resume polling
        const result = await pollSoraTaskUntilComplete(
          tg.soraTaskId,
          (progress) => { /* update node state */ },
          5000
        );
        
        // Update final status
        setNodes(prev => /* update taskGroup status */);
      }
    }
  };
  
  setTimeout(restoreSoraPolling, 1000);
}, [isLoaded]);
```

**Timeout Prevention:** Tasks older than 10 minutes in `queued`/`processing` status are automatically marked as failed to prevent infinite polling [App.tsx:372-399]().

**Sources:** [App.tsx:334-524]()

---

## Configuration Management Patterns

### Event-Based Config Updates

When API keys or provider settings change, the system dispatches custom events to notify components:

```typescript
// components/SettingsPanel.tsx:146
window.dispatchEvent(new CustomEvent('llmProviderUpdated'));
```

Listening components can react to config changes:

```typescript
useEffect(() => {
  const handleConfigUpdate = () => {
    // Reload config, update UI, etc.
  };
  window.addEventListener('llmProviderUpdated', handleConfigUpdate);
  return () => window.removeEventListener('llmProviderUpdated', handleConfigUpdate);
}, []);
```

**Sources:** [components/SettingsPanel.tsx:146](), [components/SettingsPanel.tsx:171]()

### API Key Validation

Before saving, API keys are validated against their respective endpoints:

[components/SettingsPanel.tsx:67-110]()

```typescript
const validateApiKey = async (key: string): Promise<boolean> => {
  const url = llmProvider === 'gemini'
    ? `https://generativelanguage.googleapis.com/v1beta/models?key=${key}`
    : `https://yunwu.ai/v1beta/models?key=${key}`;
    
  const response = await fetch(url);
  return response.ok;
};
```

**Sources:** [components/SettingsPanel.tsx:67-110]()

### Fallback and Error Handling

The storage system implements graceful degradation:

1. **OSS Config Validation** - Returns `null` if keys are empty, triggering local storage fallback [services/soraConfigService.ts:189-215]()
2. **Database Unreachable** - App works offline with LocalStorage-only mode [App.tsx:302-305]()
3. **IndexedDB Errors** - Caught and logged, doesn't crash app [App.tsx:620-622]()

**Sources:** [services/soraConfigService.ts:189-215](), [App.tsx:302-305]()

---

## Summary Table: Storage Layers

| Layer | Technology | Purpose | Persistence | Capacity |
|-------|-----------|---------|-------------|----------|
| **Configuration** | LocalStorage | API keys, provider settings, user preferences | Persistent (until cleared) | ~10MB |
| **Media Cache** | IndexedDB | Generated images (videos disabled) | Persistent | ~50MB+ |
| **Project Data** | Backend DB (SQLite/PostgreSQL) | Nodes, connections, workflows | Persistent (server-side) | Unlimited |
| **Cloud Storage** | Tencent COS / ImgBB | Uploaded media assets, reference images | Persistent (CDN) | Unlimited |
| **Local Fallback** | Node.js file system | Media files when OSS unavailable | Persistent (server-side) | Disk-limited |

**Sources:** [App.tsx:1-3000](), [services/soraConfigService.ts:1-479](), [services/ossService.ts:1-640](), [server/index.js:1-1000]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- pnpm-lock.yaml
- services/videoProviders/lumaProvider.ts
- utils/nodeHelpers.test.ts
- utils/nodeValidation.test.ts
- vite.config.ts
- vitest.config.ts

</details>



This guide provides comprehensive documentation for developers working on the AIYOU codebase. It covers the development environment setup, project organization, build processes, testing strategies, and extension points for adding new features.

For specific topics, see:
- [Project Structure](#8.1) - Directory organization and file purposes
- [Build Configuration and Testing](#8.2) - Build setup and test infrastructure
- [Extending with New Node Types](#8.3) - Adding custom node types
- [Adding New AI Providers](#8.4) - Integrating new AI services

---

## Technology Stack Overview

AIYOU is built using modern web technologies packaged as a desktop application:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Desktop Runtime** | Tauri 2.10.0 | Native desktop wrapper (Rust + Webview) |
| **Frontend Framework** | React 19.2.0 | UI component system |
| **Build Tool** | Vite 6.2.0 | Fast development server and bundler |
| **State Management** | Zustand 5.0.10 | Lightweight stores with Immer integration |
| **Styling** | Tailwind CSS 4.1.18 | Utility-first CSS framework |
| **Type System** | TypeScript 5.8.2 | Static type checking |
| **Package Manager** | pnpm | Fast, disk-efficient package management |
| **Testing Framework** | Vitest 4.0.18 | Unit and integration testing |
| **Backend Server** | Node.js + Express | Sidecar server for API proxying |

**Sources:** [package.json:1-57](), [vite.config.ts:1-79]()

---

## Development Environment Setup

### Development Server Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        Dev["Developer"]
        
        subgraph "Frontend (Port 5173)"
            ViteDev["Vite Dev Server<br/>pnpm dev"]
            HMR["Hot Module Replacement"]
            ReactApp["React Application"]
        end
        
        subgraph "Backend (Port 3001)"
            NodeServer["Node.js Sidecar<br/>src-tauri/server.js"]
            APIProxy["API Proxy Routes"]
            FileUpload["File Upload Handler"]
        end
        
        subgraph "Desktop Runtime (Optional)"
            TauriDev["Tauri Dev Mode<br/>pnpm tauri:dev"]
            WebView["System WebView"]
        end
    end
    
    subgraph "External Services"
        GeminiAPI["Google Gemini API"]
        VideoAPIs["Video Generation APIs"]
        TencentCOS["Tencent Cloud Storage"]
    end
    
    Dev -->|"pnpm dev"| ViteDev
    Dev -->|"pnpm tauri:dev"| TauriDev
    
    ViteDev --> HMR
    HMR --> ReactApp
    
    TauriDev --> WebView
    WebView --> ViteDev
    TauriDev --> NodeServer
    
    ReactApp -.->|"HTTP requests"| NodeServer
    
    NodeServer --> APIProxy
    NodeServer --> FileUpload
    
    APIProxy --> GeminiAPI
    APIProxy --> VideoAPIs
    FileUpload --> TencentCOS
    
    style ViteDev fill:#4a9eff
    style TauriDev fill:#8b5cf6
    style NodeServer fill:#f59e0b
```

**Development Modes:**

1. **Web-only Development** (`pnpm dev`)
   - Fastest iteration cycle
   - Frontend runs on `localhost:5173`
   - Backend sidecar must be started separately
   - Suitable for UI/logic development

2. **Full Desktop Development** (`pnpm tauri:dev`)
   - Complete desktop environment
   - Tauri spawns both frontend and backend
   - Tests desktop-specific features
   - Slower startup but more realistic

**Sources:** [package.json:15-24](), [vite.config.ts:11-16]()

---

## Key Development Scripts

### Frontend Development

```bash
# Start Vite dev server (web-only mode)
pnpm dev

# Build production frontend
pnpm build

# Preview production build
pnpm preview
```

### Testing

```bash
# Run all tests once
pnpm test

# Run tests in watch mode (for TDD)
pnpm test:watch

# Generate coverage report
pnpm test:coverage
```

### Desktop Application

```bash
# Start Tauri development mode
pnpm tauri:dev

# Build sidecar server bundle
pnpm tauri:build-server

# Build complete desktop app (includes server build)
pnpm tauri:build
```

**Sources:** [package.json:15-24]()

---

## Code Organization Patterns

### Service Layer Architecture

```mermaid
graph TB
    subgraph "Component Layer"
        Components["React Components<br/>components/"]
        Hooks["Custom Hooks<br/>hooks/"]
    end
    
    subgraph "State Management Layer"
        UIStore["useUIStore<br/>stores/uiStore.ts"]
        EditorStore["useEditorStore<br/>stores/editorStore.ts"]
        WorkflowStore["useWorkflowStore<br/>stores/workflowStore.ts"]
    end
    
    subgraph "Service Layer"
        GeminiService["geminiService.ts<br/>AI text/image generation"]
        SoraService["soraService.ts<br/>Video generation"]
        CharacterService["characterActionHandler.ts<br/>Character generation"]
        VideoService["videoGenerationService.ts<br/>Multi-provider abstraction"]
        StorageService["ossService.ts<br/>File uploads"]
    end
    
    subgraph "Provider Layer"
        SoraProviders["Sora Providers<br/>services/soraProviders/"]
        VideoProviders["Video Providers<br/>services/videoPlatforms/"]
        LLMProviders["LLM Providers<br/>Gemini/Yunwu/Custom"]
    end
    
    subgraph "Utility Layer"
        NodeHelpers["nodeHelpers.ts<br/>Layout & collision"]
        NodeValidation["nodeValidation.ts<br/>Connection rules"]
        PromptManager["promptManager.ts<br/>Prompt templates"]
    end
    
    Components --> Hooks
    Hooks --> UIStore
    Hooks --> EditorStore
    
    Components --> GeminiService
    Components --> CharacterService
    
    EditorStore --> VideoService
    EditorStore --> SoraService
    
    GeminiService --> LLMProviders
    SoraService --> SoraProviders
    VideoService --> VideoProviders
    
    CharacterService --> GeminiService
    CharacterService --> PromptManager
    
    Components --> NodeHelpers
    EditorStore --> NodeValidation
    
    style EditorStore fill:#8b5cf6
    style GeminiService fill:#10b981
    style SoraService fill:#f59e0b
```

**Architectural Principles:**

1. **Layer Separation**: Components never import from providers directly; they use services as intermediaries
2. **Service Abstraction**: Services provide stable APIs that hide provider implementation details
3. **Store Centralization**: All state mutations go through Zustand stores
4. **Utility Purity**: Helper functions in `utils/` are pure and testable

**Sources:** [vite.config.ts:34-65]()

---

## Testing Strategy

### Test Configuration

The project uses Vitest with jsdom for component testing:

```typescript
// vitest.config.ts structure
{
  test: {
    globals: true,           // Enable global test functions
    environment: 'jsdom',    // Browser-like environment
    include: ['**/*.test.{ts,tsx}'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'lcov'],
      include: ['utils/**', 'hooks/**', 'stores/**', 'services/**']
    }
  }
}
```

**Sources:** [vitest.config.ts:1-21]()

### Test Organization Pattern

Tests follow a co-located pattern with `.test.ts` suffixes:

```
utils/
├── nodeHelpers.ts
├── nodeHelpers.test.ts      ✓ Tests utility functions
├── nodeValidation.ts
└── nodeValidation.test.ts   ✓ Tests validation logic
```

### Example Test Structure

```typescript
// From nodeHelpers.test.ts
describe('getNodeNameCN', () => {
  it('returns Chinese name for known node types', () => {
    expect(getNodeNameCN(NodeType.PROMPT_INPUT)).toBe('创意描述');
  });
  
  it('returns the type string for unknown types', () => {
    expect(getNodeNameCN('UNKNOWN_TYPE' as NodeType)).toBe('UNKNOWN_TYPE');
  });
});
```

**Testing Utilities:**

| Helper | Purpose | Example |
|--------|---------|---------|
| `makeNode()` | Create test node fixtures | [nodeHelpers.test.ts:14-26]() |
| `makeConnection()` | Create test connections | [nodeValidation.test.ts:26-29]() |
| `describe()` | Group related tests | All test files |
| `it()` | Individual test case | All test files |
| `expect()` | Assertion API | All test files |

**Sources:** [utils/nodeHelpers.test.ts:1-169](), [utils/nodeValidation.test.ts:1-222](), [vitest.config.ts:4-21]()

---

## Build Configuration

### Vite Build Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        TSX["React Components<br/>.tsx files"]
        TS["TypeScript<br/>.ts files"]
        CSS["Tailwind CSS"]
    end
    
    subgraph "Vite Build Process"
        Transform["TypeScript Transform<br/>target: es2022"]
        TailwindProcess["Tailwind Processing<br/>@tailwindcss/vite"]
        CodeSplit["Manual Code Splitting<br/>manualChunks()"]
        Minify["esbuild Minification<br/>Drop console/debugger"]
    end
    
    subgraph "Output Bundles"
        VendorReact["vendor-react.js<br/>React/ReactDOM"]
        VendorGenai["vendor-genai.js<br/>@google/genai"]
        ServicesAI["services-ai.js<br/>Gemini services"]
        ServicesSora["services-sora.js<br/>Sora providers"]
        EditorsVideo["editor-video.js<br/>Video editors (lazy)"]
        PanelsUI["panels-ui.js<br/>UI panels"]
    end
    
    TSX --> Transform
    TS --> Transform
    CSS --> TailwindProcess
    
    Transform --> CodeSplit
    TailwindProcess --> CodeSplit
    
    CodeSplit --> Minify
    
    Minify --> VendorReact
    Minify --> VendorGenai
    Minify --> ServicesAI
    Minify --> ServicesSora
    Minify --> EditorsVideo
    Minify --> PanelsUI
    
    style CodeSplit fill:#fbbf24
    style Minify fill:#8b5cf6
```

### Code Splitting Strategy

The build uses intelligent chunking to optimize load performance:

**Vendor Chunks** (loaded upfront):
- `vendor-react`: React core libraries
- `vendor-genai`: Google Gemini SDK (~36KB gzipped)
- `vendor-icons`: Lucide icon library
- `vendor-utils`: Zustand, SWR, jszip

**Service Chunks** (loaded on demand):
- `services-ai`: Gemini service layer
- `services-sora`: Sora video providers
- `services-storage`: OSS and storage
- `services-character`: Character generation
- `services-video-platforms`: Video platform adapters

**UI Chunks** (lazy loaded):
- `editor-video`: VideoEditor component
- `editor-image`: ImageCropper, SketchEditor
- `editor-audio`: SonicStudio
- `editor-character`: CharacterLibrary
- `panels-settings`: Settings panels
- `panels-ui`: Sidebar, Assistant, SmartSequence

**Sources:** [vite.config.ts:27-69]()

### Build Optimization Settings

```typescript
build: {
  target: 'es2022',              // Modern JS for better perf
  minify: 'esbuild',             // Fast minification
  sourcemap: !isProd,            // Source maps in dev only
  cssCodeSplit: true,            // Split CSS per chunk
  chunkSizeWarningLimit: 600,    // Alert if chunk > 600KB
}

esbuild: {
  drop: isProd ? ['console', 'debugger'] : [],  // Remove in prod
}
```

**Sources:** [vite.config.ts:27-73]()

---

## Development Workflow

### Typical Development Cycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant Vite as Vite Dev Server
    participant Tests as Vitest
    participant Browser as Browser
    
    Dev->>Git: git checkout -b feature/new-node
    Dev->>Vite: pnpm dev
    Vite->>Browser: Load app on localhost:5173
    
    loop Development Iteration
        Dev->>Dev: Write code
        Vite->>Browser: HMR update
        Browser-->>Dev: Visual feedback
        
        Dev->>Tests: pnpm test:watch
        Tests-->>Dev: Test results
        
        alt Tests failing
            Dev->>Dev: Fix issues
        end
    end
    
    Dev->>Tests: pnpm test:coverage
    Tests-->>Dev: Coverage report
    
    Dev->>Git: git add . && git commit
    Dev->>Git: git push origin feature/new-node
```

### Code Quality Checklist

Before submitting changes:

1. **Type Safety**
   - No TypeScript errors (`tsc --noEmit`)
   - All types properly defined in `types.ts`

2. **Testing**
   - Unit tests pass (`pnpm test`)
   - Coverage maintained (`pnpm test:coverage`)
   - New features have tests

3. **Build Validation**
   - Production build succeeds (`pnpm build`)
   - No chunk size warnings
   - Bundle size reasonable

4. **Code Organization**
   - Services in `services/`
   - Components in `components/`
   - Utilities in `utils/`
   - Types in `types.ts`

**Sources:** [package.json:15-24](), [vitest.config.ts:10-14]()

---

## Extension Points

The AIYOU platform provides several well-defined extension points for adding functionality:

### 1. New Node Types

Add custom node types to the workflow system. See [Extending with New Node Types](#8.3) for detailed implementation guide.

**Key Files:**
- `types.ts` - Add to `NodeType` enum
- `utils/nodeValidation.ts` - Define connection rules
- `components/nodes/` - Create node UI component
- `services/nodes/` - Implement node execution logic

### 2. New AI Providers

Integrate additional AI services. See [Adding New AI Providers](#8.4) for provider pattern documentation.

**Implementation Pattern:**

```typescript
// Example from lumaProvider.ts
export class LumaVideoProvider implements VideoProvider {
  readonly name = 'luma' as const;
  readonly displayName = 'Luma Dream Machine';
  
  async submitTask(params: VideoSubmitParams, apiKey: string) {
    // Provider-specific API call
  }
  
  async checkStatus(taskId: string, apiKey: string) {
    // Poll for task completion
  }
}
```

**Sources:** [services/videoProviders/lumaProvider.ts:1-63]()

### 3. Custom Storage Backends

Extend the storage system to support new cloud providers:

**Key Files:**
- `services/storage/ossService.ts` - Storage interface
- `services/storage/tencentCOS.ts` - Example implementation
- Configuration in LocalStorage

### 4. Workflow Templates

Add pre-built workflow templates:

**Key Files:**
- `stores/workflowStore.ts` - Workflow persistence
- `components/SidebarDock.tsx` - Template UI
- LocalStorage schema for templates

---

## Common Development Tasks

### Adding a New Test

```typescript
// 1. Create test file alongside source
// utils/myNewUtil.test.ts

import { describe, it, expect } from 'vitest';
import { myNewFunction } from './myNewUtil';

describe('myNewFunction', () => {
  it('handles basic case', () => {
    expect(myNewFunction('input')).toBe('expected');
  });
  
  it('handles edge case', () => {
    expect(myNewFunction('')).toBeUndefined();
  });
});

// 2. Run test in watch mode
// pnpm test:watch

// 3. Verify coverage
// pnpm test:coverage
```

**Sources:** [utils/nodeHelpers.test.ts:1-30]()

### Debugging the Sidecar Server

The Node.js backend runs on port 3001 and proxies API calls:

```bash
# View server logs during Tauri development
pnpm tauri:dev

# Server health check endpoint
curl http://localhost:3001/api/health

# Test API proxy routes
curl http://localhost:3001/api/yunwu/v1/models
```

### Profiling Build Performance

```bash
# Analyze bundle size
pnpm build

# Inspect chunk composition
ls -lh dist/assets/

# Vite bundle analyzer (if added as dev dependency)
pnpm dlx vite-bundle-visualizer
```

---

## Next Steps

For detailed implementation guides, see:

- **[Project Structure](#8.1)** - Learn the directory layout and file organization
- **[Build Configuration and Testing](#8.2)** - Deep dive into Vite config and test setup
- **[Extending with New Node Types](#8.3)** - Step-by-step node type implementation
- **[Adding New AI Providers](#8.4)** - Provider interface and integration patterns

**Sources:** [package.json:1-57](), [vite.config.ts:1-79](), [vitest.config.ts:1-21]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- package.json
- pnpm-lock.yaml
- services/videoProviders/lumaProvider.ts
- utils/nodeHelpers.test.ts
- utils/nodeValidation.test.ts
- vite.config.ts
- vitest.config.ts

</details>



This document describes the file and directory organization of the AIYOU codebase, explaining the purpose of each major directory and key configuration files. It serves as a guide for developers to navigate the codebase and understand where different types of code are located.

For information about the build process and CI/CD pipeline, see [Build System and CI/CD](#6.1). For details on the testing setup, see [Build Configuration and Testing](#8.2).

---

## Directory Overview

The AIYOU project follows a modular monorepo structure with clear separation between frontend application code, backend server logic, desktop packaging, and configuration files. All source code is located at the repository root, with no nested `src/` directory.

### High-Level Directory Structure

```mermaid
graph TB
    Root["/ (Repository Root)"]
    
    Root --> Components["components/<br/>React UI Components"]
    Root --> Services["services/<br/>AI & External Services"]
    Root --> Stores["stores/<br/>Zustand State Management"]
    Root --> Utils["utils/<br/>Helper Functions"]
    Root --> Types["types/<br/>TypeScript Definitions"]
    Root --> Handlers["handlers/<br/>Node Action Handlers"]
    Root --> Hooks["hooks/<br/>React Custom Hooks"]
    Root --> Server["server/<br/>Express Backend"]
    Root --> SrcTauri["src-tauri/<br/>Tauri Desktop App"]
    Root --> Scripts["scripts/<br/>Build Scripts"]
    Root --> Docs["docs/<br/>Documentation"]
    Root --> Config["*.config.ts<br/>Configuration Files"]
    
    Components --> ComponentsSub["VideoEditor.tsx<br/>ImageCropper.tsx<br/>SettingsPanel.tsx<br/>Canvas.tsx<br/>..."]
    Services --> ServicesSub["geminiService.ts<br/>soraService.ts<br/>videoProviders/<br/>storage/<br/>..."]
    Stores --> StoresSub["editorStore.ts<br/>uiStore.ts<br/>notificationStore.ts<br/>..."]
    Utils --> UtilsSub["nodeHelpers.ts<br/>nodeValidation.ts<br/>..."]
    Types --> TypesSub["index.ts<br/>(AppNode, Connection, etc.)"]
    
    style Root fill:#f9f9f9
    style Components fill:#e3f2fd
    style Services fill:#e8f5e9
    style Stores fill:#fff3e0
```

**Sources:** [package.json:1-57](), [vite.config.ts:1-78](), [README.md:91-98]()

---

## Root-Level Configuration Files

The repository root contains all primary configuration files that control the build system, testing, linting, and runtime behavior.

| File | Purpose | Key Configuration |
|------|---------|-------------------|
| `package.json` | NPM package manifest | Dependencies, scripts, project metadata |
| `vite.config.ts` | Vite build configuration | Code splitting, path aliases, dev server |
| `vitest.config.ts` | Vitest test runner configuration | Test environment (jsdom), coverage settings |
| `tailwind.config.js` | Tailwind CSS configuration | Theme customization, plugins |
| `tsconfig.json` | TypeScript compiler settings | Module resolution, type checking rules |
| `.env.local` | Local environment variables | API keys (GEMINI_API_KEY) |

### Package Configuration

```mermaid
graph LR
    PackageJson["package.json"]
    
    PackageJson --> Scripts["Scripts"]
    PackageJson --> Deps["Dependencies"]
    PackageJson --> DevDeps["DevDependencies"]
    
    Scripts --> Dev["dev: vite"]
    Scripts --> Build["build: vite build"]
    Scripts --> TauriBuild["tauri:build"]
    Scripts --> Test["test: vitest run"]
    
    Deps --> React["react: 19.2"]
    Deps --> Zustand["zustand: 5.0"]
    Deps --> Gemini["@google/genai: 1.30"]
    Deps --> FFmpeg["@ffmpeg/ffmpeg"]
    
    DevDeps --> Tauri["@tauri-apps/cli: 2.10"]
    DevDeps --> Vite["vite: 6.2"]
    DevDeps --> TypeScript["typescript: 5.8"]
    DevDeps --> Vitest["vitest: 4.0"]
```

**Sources:** [package.json:1-57](), [vite.config.ts:1-78](), [vitest.config.ts:1-21]()

---

## Frontend Application Structure

The frontend code is organized by functional purpose rather than technical layers, with clear separation between UI components, business logic services, and state management.

### Frontend Module Organization

```mermaid
graph TB
    subgraph "UI Layer"
        App["App.tsx<br/>(Root Component)"]
        Components["components/"]
        
        Components --> Canvas["Canvas.tsx<br/>Node-based Editor"]
        Components --> Editors["Lazy-loaded Editors"]
        Components --> Panels["Control Panels"]
        
        Editors --> VideoEditor["VideoEditor.tsx"]
        Editors --> ImageCropper["ImageCropper.tsx"]
        Editors --> SketchEditor["SketchEditor.tsx"]
        Editors --> SonicStudio["SonicStudio.tsx"]
        Editors --> CharLibrary["CharacterLibrary.tsx"]
        
        Panels --> Settings["SettingsPanel.tsx"]
        Panels --> Sidebar["SidebarDock.tsx"]
        Panels --> Assistant["AssistantPanel.tsx"]
    end
    
    subgraph "Business Logic"
        Services["services/"]
        Handlers["handlers/"]
        
        Services --> AI["AI Services"]
        Services --> Storage["Storage Services"]
        Services --> Video["Video Providers"]
        
        AI --> GeminiSvc["geminiService.ts"]
        AI --> SoraSvc["soraService.ts"]
        AI --> CharSvc["characterActionHandler.ts"]
        
        Handlers --> NodeActions["useNodeActions.ts<br/>Node execution logic"]
    end
    
    subgraph "State Management"
        Stores["stores/"]
        
        Stores --> EditorStore["editorStore.ts<br/>nodes, connections, groups"]
        Stores --> UIStore["uiStore.ts<br/>modal visibility, panels"]
        Stores --> NotifStore["notificationStore.ts<br/>toast messages"]
    end
    
    App --> Components
    Components --> Stores
    Components --> Handlers
    Handlers --> Services
    Services --> Stores
```

**Sources:** [vite.config.ts:34-66](), [README.md:91-98]()

### Components Directory

The `components/` directory contains all React components, organized by feature rather than component type. Large editor components are lazy-loaded to optimize initial bundle size.

| Component Category | File Examples | Code Split Chunk |
|-------------------|---------------|------------------|
| **Core Canvas** | `Canvas.tsx`, `WelcomeScreen.tsx` | Main bundle |
| **Video Editing** | `VideoEditor.tsx`, `StoryboardVideoNode.tsx`, `StoryboardTimeline.tsx` | `editor-video` |
| **Image Editing** | `ImageCropper.tsx`, `SketchEditor.tsx` | `editor-image` |
| **Audio Editing** | `SonicStudio.tsx` | `editor-audio` |
| **Character Management** | `CharacterLibrary.tsx`, `CharacterDetailModal.tsx` | `editor-character` |
| **Settings Panels** | `SettingsPanel.tsx`, `ModelConfigPanel.tsx`, `StorageSettingsPanel.tsx` | `panels-settings` |
| **UI Panels** | `SidebarDock.tsx`, `AssistantPanel.tsx`, `SmartSequenceDock.tsx` | `panels-ui` |

**Sources:** [vite.config.ts:57-65]()

---

## Services Directory

The `services/` directory contains all external service integrations, API clients, and business logic. Services are organized by functional domain and heavily code-split to reduce initial load time.

### Services Module Map

```mermaid
graph TB
    Services["services/"]
    
    Services --> AIServices["AI Service Integration"]
    Services --> VideoProviders["Video Platform Providers"]
    Services --> Storage["Storage & Media"]
    Services --> Config["Configuration Management"]
    Services --> Nodes["Node-specific Services"]
    
    AIServices --> GeminiService["geminiService.ts<br/>geminiServiceWithFallback.ts"]
    AIServices --> ModelFallback["modelFallback.ts"]
    
    VideoProviders --> Sora["Sora Providers"]
    VideoProviders --> Platforms["Video Platforms"]
    
    Sora --> SutuProvider["soraProviders/sutuProvider.ts"]
    Sora --> YunwuProvider["soraProviders/yunwuProvider.ts"]
    Sora --> SoraService["soraService.ts"]
    Sora --> SoraConfig["soraConfigService.ts"]
    
    Platforms --> KlingProvider["videoPlatforms/klingProvider.ts"]
    Platforms --> LumaProvider["videoPlatforms/lumaProvider.ts"]
    Platforms --> VeoProvider["videoPlatforms/veoProvider.ts"]
    Platforms --> VideoGenService["videoGenerationService.ts"]
    
    Storage --> OSSService["ossService.ts"]
    Storage --> StorageUtils["storage/"]
    
    Config --> ModelConfig["modelConfig.ts"]
    Config --> PromptManager["promptManager.ts"]
    Config --> ModelConfigLoader["modelConfigLoader.ts"]
    
    Nodes --> CharacterHandler["characterActionHandler.ts"]
    Nodes --> CharacterGenMgr["characterGenerationManager.ts"]
    Nodes --> NodesServices["nodes/"]
```

**Sources:** [vite.config.ts:44-52](), [services/videoProviders/lumaProvider.ts:1-63]()

### Code Splitting Strategy

The Vite configuration implements aggressive code splitting for services to optimize bundle size:

| Chunk Name | Services Included | Purpose |
|------------|-------------------|---------|
| `services-ai` | `geminiService.ts`, `geminiServiceWithFallback.ts`, `modelFallback.ts` | AI text/image generation (~36KB gzip) |
| `services-storage` | `storage/*`, `ossService.ts` | File upload and cloud storage |
| `services-sora` | `soraProviders/*`, `soraService.ts`, `soraConfigService.ts`, `soraModelConfig.ts`, `soraPromptBuilder.ts` | Sora video generation |
| `services-character` | `characterActionHandler.ts`, `characterGenerationManager.ts` | Character design pipeline |
| `services-config` | `modelConfig.ts`, `modelConfigManager.ts`, `modelConfigLoader.ts`, `promptManager.ts` | Dynamic model configuration |
| `services-video-platforms` | `videoPlatforms/*`, `videoGenerationService.ts` | Multi-provider video generation |
| `services-nodes` | `nodes/*` | Node-specific business logic |
| `services-interceptor` | `apiInterceptor/*` | API request/response interceptors |

**Sources:** [vite.config.ts:44-52]()

---

## State Management (Stores)

The `stores/` directory contains Zustand state management stores with clear separation of concerns. Each store manages a specific domain of application state.

### Store Architecture

```mermaid
graph LR
    Stores["stores/"]
    
    Stores --> EditorStore["editorStore.ts"]
    Stores --> UIStore["uiStore.ts"]
    Stores --> NotificationStore["notificationStore.ts"]
    Stores --> WorkflowStore["workflowStore.ts"]
    Stores --> HistoryStore["historyStore.ts"]
    
    EditorStore --> EditorState["State:<br/>nodes: AppNode[]<br/>connections: Connection[]<br/>groups: Group[]<br/>workflows: Workflow[]"]
    
    UIStore --> UIState["State:<br/>Modal visibility<br/>Panel states<br/>Context menus<br/>Loading indicators"]
    
    NotificationStore --> NotifState["State:<br/>Toast messages<br/>Model fallback alerts"]
    
    WorkflowStore --> WorkflowState["State:<br/>Save/Load projects<br/>Export workflows"]
    
    HistoryStore --> HistoryState["State:<br/>Undo/Redo stack<br/>Action tracking"]
```

| Store | File | Responsibilities |
|-------|------|------------------|
| **EditorStore** | `editorStore.ts` | Canonical node graph data (nodes, connections, groups), workflow persistence |
| **UIStore** | `uiStore.ts` | Ephemeral UI state (modal visibility, panel toggles, context menus) |
| **NotificationStore** | `notificationStore.ts` | User feedback (toast notifications, error messages, model fallback alerts) |
| **WorkflowStore** | `workflowStore.ts` | Project save/load operations, workflow import/export |
| **HistoryStore** | `historyStore.ts` | Undo/redo functionality, action history tracking |

**Sources:** Based on high-level architecture diagrams and vite.config.ts patterns

---

## Utilities and Helpers

The `utils/` directory contains pure functions for validation, calculations, and helper utilities with no side effects.

### Utilities Organization

```mermaid
graph TB
    Utils["utils/"]
    
    Utils --> NodeHelpers["nodeHelpers.ts"]
    Utils --> NodeValidation["nodeValidation.ts"]
    Utils --> OtherUtils["Other Utilities"]
    
    NodeHelpers --> HelperFuncs["Functions:<br/>getNodeNameCN()<br/>getNodeColor()<br/>getApproxNodeHeight()<br/>getNodeBounds()<br/>nodesOverlap()<br/>findNearestFreePosition()<br/>snapToGrid()<br/>magneticSnap()"]
    
    NodeValidation --> ValidationFuncs["Functions:<br/>validateConnection()<br/>canExecuteNode()<br/>getAllowedOutputTypes()<br/>getAllowedInputTypes()<br/>canConnectNodeTypes()<br/>NODE_DEPENDENCY_RULES"]
```

| File | Purpose | Key Functions |
|------|---------|---------------|
| `nodeHelpers.ts` | Node layout and positioning utilities | `getNodeBounds()`, `snapToGrid()`, `findNearestFreePosition()` |
| `nodeValidation.ts` | Connection validation and dependency rules | `validateConnection()`, `canExecuteNode()`, `NODE_DEPENDENCY_RULES` |

**Sources:** [utils/nodeHelpers.test.ts:1-169](), [utils/nodeValidation.test.ts:1-222]()

---

## Type Definitions

The `types/` directory (or `types.ts` file) contains all TypeScript type definitions used throughout the application.

### Core Type System

```mermaid
graph TB
    Types["types/index.ts"]
    
    Types --> NodeTypes["Node System Types"]
    Types --> StateTypes["State Management Types"]
    Types --> ServiceTypes["Service Integration Types"]
    
    NodeTypes --> NodeType["enum NodeType<br/>PROMPT_INPUT<br/>IMAGE_GENERATOR<br/>VIDEO_GENERATOR<br/>SCRIPT_PLANNER<br/>CHARACTER_NODE<br/>...18+ types"]
    
    NodeTypes --> AppNode["interface AppNode<br/>id: string<br/>type: NodeType<br/>x, y, width, height<br/>status: NodeStatus<br/>data: Record&lt;string, any&gt;<br/>inputs: string[]"]
    
    NodeTypes --> Connection["interface Connection<br/>from: string<br/>to: string"]
    
    NodeTypes --> NodeStatus["enum NodeStatus<br/>IDLE<br/>RUNNING<br/>SUCCESS<br/>ERROR"]
    
    StateTypes --> Workflow["interface Workflow"]
    StateTypes --> Group["interface Group"]
    
    ServiceTypes --> VideoTypes["Video Provider Types"]
    ServiceTypes --> AITypes["AI Service Types"]
```

**Sources:** [utils/nodeHelpers.test.ts:2-3](), [utils/nodeValidation.test.ts:2-3]()

---

## Server Directory

The `server/` directory contains the Express.js backend that runs as a sidecar process alongside the Tauri desktop application.

### Server Structure

```mermaid
graph TB
    Server["server/"]
    
    Server --> ServerMain["index.js<br/>(Express App Entry)"]
    Server --> Routes["routes/"]
    Server --> Middleware["middleware/"]
    Server --> Config["config/"]
    Server --> PackageJson["package.json"]
    Server --> EnvFile[".env"]
    
    Routes --> APIRoutes["API Endpoints"]
    
    APIRoutes --> YunwuProxy["/api/yunwu/*<br/>Yunwu API Proxy"]
    APIRoutes --> SutuProxy["/api/sutu/*<br/>Sutu API Proxy"]
    APIRoutes --> KlingProxy["/api/kling/*<br/>Kling API Proxy"]
    APIRoutes --> OSSUpload["/api/upload-oss<br/>Tencent COS Upload"]
    APIRoutes --> Health["/api/health<br/>Health Check"]
    
    Config --> EnvConfig["Environment Variables<br/>OSS_BUCKET<br/>OSS_REGION<br/>OSS_SECRET_ID<br/>OSS_SECRET_KEY<br/>PORT=3001"]
```

| Component | Purpose | Details |
|-----------|---------|---------|
| **Express Server** | Backend API and proxy service | Runs on `localhost:3001` (or configured PORT) |
| **API Proxy Routes** | Proxy third-party API calls | Handles Yunwu, Sutu, Kling APIs to manage API keys securely |
| **OSS Upload** | File upload to Tencent COS | Processes media uploads and returns cloud URLs |
| **Health Endpoint** | Application health check | Used by Tauri frontend to verify backend readiness |

**Sources:** [README.md:91-98](), [README.md:123-143]()

---

## Tauri Desktop Application

The `src-tauri/` directory contains the Rust-based Tauri configuration and code for packaging the application as a native desktop app.

### Tauri Directory Structure

```mermaid
graph TB
    SrcTauri["src-tauri/"]
    
    SrcTauri --> TauriConf["tauri.conf.json<br/>App Configuration"]
    SrcTauri --> CargoToml["Cargo.toml<br/>Rust Dependencies"]
    SrcTauri --> SrcMain["src/main.rs<br/>Tauri Entry Point"]
    SrcTauri --> Icons["icons/<br/>App Icons"]
    SrcTauri --> Binaries["binaries/<br/>Sidecar Binaries"]
    
    TauriConf --> AppMeta["App Metadata<br/>Name, Version, ID"]
    TauriConf --> BuildConfig["Build Configuration<br/>Frontend dist path<br/>Sidecar settings"]
    TauriConf --> WindowConfig["Window Configuration<br/>Size, Title, Min Size"]
    TauriConf --> BundleConfig["Bundle Configuration<br/>NSIS (Windows)<br/>DMG (macOS)"]
    
    Binaries --> WindowsBinaries["Windows:<br/>aiyou-server.exe<br/>(Node.exe copy)"]
    Binaries --> MacOSBinaries["macOS:<br/>aiyou-server<br/>(Shell script wrapper)"]
    Binaries --> ServerBundle["server-bundle.cjs<br/>(esbuild output)"]
```

**Key Tauri configuration areas:**

| Configuration | File/Location | Purpose |
|---------------|---------------|---------|
| **App Manifest** | `tauri.conf.json` → `package` | Application name, version, identifier |
| **Build Settings** | `tauri.conf.json` → `build` | Points to Vite output (`dist/`), sidecar binary paths |
| **Sidecar Server** | `tauri.conf.json` → `tauri.bundle.externalBin` | Defines `aiyou-server` sidecar for each platform |
| **Window Config** | `tauri.conf.json` → `tauri.windows` | Default window size, title, constraints |
| **Bundle Settings** | `tauri.conf.json` → `tauri.bundle` | NSIS installer (Windows), DMG (macOS) |

**Sources:** Based on architecture diagrams and package.json scripts

---

## Build Scripts

The `scripts/` directory contains custom build scripts used by the CI/CD pipeline and local development.

### Build Script: `build-server.js`

```mermaid
graph LR
    BuildScript["scripts/build-server.js"]
    
    BuildScript --> ServerInput["Input:<br/>server/index.js<br/>+ dependencies"]
    
    BuildScript --> Esbuild["esbuild Bundler"]
    
    Esbuild --> Config["Configuration:<br/>platform: 'node'<br/>target: 'node18'<br/>bundle: true<br/>minify: true"]
    
    Config --> Output["Output:<br/>server-bundle.cjs<br/>(Single file CJS bundle)"]
    
    Output --> TauriBinding["Copied to src-tauri/binaries/<br/>for Tauri packaging"]
```

| Script | Purpose | Key Technology |
|--------|---------|----------------|
| `build-server.js` | Bundle Express server into single CJS file | esbuild (v0.27.3) |

**Usage:** Called by `pnpm tauri:build-server` before `tauri build` to prepare the sidecar server bundle.

**Sources:** [package.json:23-24](), architecture diagrams

---

## Testing Infrastructure

Test files are colocated with source code using the `.test.ts` or `.test.tsx` suffix and discovered by Vitest.

### Test Organization

```mermaid
graph TB
    Tests["Test Files"]
    
    Tests --> UtilTests["utils/*.test.ts"]
    Tests --> StoreTests["stores/*.test.ts"]
    Tests --> ServiceTests["services/*.test.ts"]
    Tests --> HookTests["hooks/*.test.ts"]
    
    UtilTests --> NodeHelpersTest["nodeHelpers.test.ts<br/>Tests layout helpers"]
    UtilTests --> NodeValidationTest["nodeValidation.test.ts<br/>Tests connection rules"]
    
    VitestConfig["vitest.config.ts"] --> TestEnv["Test Environment:<br/>jsdom (browser simulation)"]
    VitestConfig --> Coverage["Coverage:<br/>Provider: v8<br/>Include: utils, hooks, stores, services"]
```

| Test Suite | File Pattern | Coverage Target |
|------------|-------------|-----------------|
| **Utilities** | `utils/*.test.ts` | Pure functions, helpers |
| **Validation** | `utils/nodeValidation.test.ts` | Connection rules, dependency graph |
| **Stores** | `stores/*.test.ts` | State management logic |
| **Services** | `services/*.test.ts` | API integration, mocking |

**Test Commands:**
- `pnpm test` - Run all tests once
- `pnpm test:watch` - Run tests in watch mode
- `pnpm test:coverage` - Generate coverage report

**Sources:** [vitest.config.ts:1-21](), [utils/nodeHelpers.test.ts:1-169](), [utils/nodeValidation.test.ts:1-222](), [package.json:19-21]()

---

## Path Aliases and Module Resolution

The project uses TypeScript path aliases for cleaner imports across the codebase.

### Path Alias Configuration

```mermaid
graph LR
    ImportPath["Import Statement"]
    
    ImportPath --> Alias["@/components/Canvas"]
    
    Alias --> ViteResolve["vite.config.ts<br/>resolve.alias"]
    Alias --> TSConfigResolve["tsconfig.json<br/>paths"]
    Alias --> VitestResolve["vitest.config.ts<br/>resolve.alias"]
    
    ViteResolve --> Resolved["Resolves to:<br/>./components/Canvas"]
    TSConfigResolve --> Resolved
    VitestResolve --> Resolved
```

**Configuration:**
- **Vite:** [vite.config.ts:22-26]() defines `'@': path.resolve(__dirname, '.')`
- **Vitest:** [vitest.config.ts:16-20]() mirrors Vite configuration
- **TypeScript:** `tsconfig.json` defines `"@/*": ["./*"]` for type checking

**Usage Example:**
```typescript
import { Canvas } from '@/components/Canvas';
import { geminiService } from '@/services/geminiService';
import { useEditorStore } from '@/stores/editorStore';
```

**Sources:** [vite.config.ts:22-26](), [vitest.config.ts:16-20]()

---

## Summary

The AIYOU project structure follows these organizational principles:

1. **Flat root structure** - No nested `src/` directory; all source code at repository root
2. **Feature-based organization** - Directories organized by domain (services, stores, components) rather than technical layers
3. **Aggressive code splitting** - Services and large components split into separate chunks to optimize bundle size
4. **Colocated tests** - Test files placed alongside source code with `.test.ts` suffix
5. **Clear separation of concerns** - UI (components), business logic (services, handlers), state (stores), utilities (utils)
6. **Desktop app structure** - Tauri configuration in `src-tauri/`, backend server in `server/`
7. **Configuration at root** - All build and configuration files at repository root for easy discovery

This structure supports the platform's architecture as a desktop application with embedded web frontend and sidecar backend server, enabling efficient development, testing, and distribution.

**Sources:** [package.json:1-57](), [vite.config.ts:1-78](), [vitest.config.ts:1-21](), [README.md:91-98]()

---

# Page: Build Configuration and Testing

# Build Configuration and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- pnpm-lock.yaml
- services/videoProviders/lumaProvider.ts
- utils/nodeHelpers.test.ts
- utils/nodeValidation.test.ts
- vite.config.ts
- vitest.config.ts

</details>



This page documents the build configuration, code splitting strategy, and testing framework used in the AIYOU platform. It covers the Vite build system, esbuild bundling, manual chunk optimization, and Vitest test setup.

For information about the overall project structure and directory organization, see [Project Structure](#8.1). For deployment and CI/CD processes, see [Build System and CI/CD](#6.1).

---

## Overview

AIYOU uses **Vite 6** as its primary build tool with **esbuild** for fast minification. The build system implements aggressive code splitting to optimize bundle sizes for the desktop application, with special attention to lazy-loaded editor components and service modules. Testing is handled by **Vitest 4** with jsdom environment and v8 coverage provider.

The build configuration supports both development and production modes, with distinct behaviors for hot module replacement, source maps, and console statement removal.

---

## Build System Architecture

### Build Tool Stack

```mermaid
graph TB
    subgraph "Development Tools"
        ViteDevServer["Vite Dev Server<br/>Port 5173"]
        HMR["Hot Module Replacement<br/>React Fast Refresh"]
        EnvLoader["Environment Loader<br/>loadEnv()"]
    end
    
    subgraph "Build Pipeline"
        ViteBuild["vite build<br/>Entry: index.html"]
        ESBuild["esbuild Minifier<br/>Target: es2022"]
        Rollup["Rollup Bundler<br/>manualChunks()"]
        TailwindCSS["Tailwind CSS<br/>@tailwindcss/vite"]
        ReactPlugin["@vitejs/plugin-react<br/>JSX Transform"]
    end
    
    subgraph "Output Artifacts"
        DistDir["dist/<br/>Static Assets"]
        VendorChunks["vendor-*.js<br/>React/Genai/Icons/Utils"]
        ServiceChunks["services-*.js<br/>AI/Storage/Sora/Character"]
        EditorChunks["editor-*.js<br/>Video/Image/Audio"]
        PanelChunks["panels-*.js<br/>Settings/UI"]
        IndexHTML["index.html<br/>Entry Point"]
    end
    
    subgraph "Server Bundle"
        BuildServerScript["scripts/build-server.js<br/>esbuild"]
        ServerBundle["server-bundle.cjs<br/>Express App"]
        Binaries["binaries/<br/>Native Deps"]
    end
    
    ViteDevServer --> HMR
    ViteDevServer --> EnvLoader
    
    ViteBuild --> ESBuild
    ViteBuild --> Rollup
    ViteBuild --> TailwindCSS
    ViteBuild --> ReactPlugin
    
    Rollup --> VendorChunks
    Rollup --> ServiceChunks
    Rollup --> EditorChunks
    Rollup --> PanelChunks
    
    ViteBuild --> DistDir
    ViteBuild --> IndexHTML
    
    BuildServerScript --> ServerBundle
    BuildServerScript --> Binaries
    
    style Rollup fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ESBuild fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [vite.config.ts:1-78](), [package.json:15-24]()

---

## Vite Configuration

### Core Build Settings

The Vite configuration defines build targets, optimization strategies, and development server settings.

[vite.config.ts:6-26]()
```typescript
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '.', '');
  const isProd = mode === 'production';

  return {
    clearScreen: false,
    server: {
      port: 5173,
      host: '0.0.0.0',
      strictPort: true,
    },
    plugins: [tailwindcss(), react()],
    define: {
      'process.env.API_KEY': JSON.stringify(env.GEMINI_API_KEY),
      'process.env.GEMINI_API_KEY': JSON.stringify(env.GEMINI_API_KEY)
    },
    resolve: {
      alias: {
        '@': path.resolve(__dirname, '.'),
      }
    },
    // ... build configuration
  };
});
```

| Configuration | Development | Production |
|--------------|-------------|------------|
| **Port** | 5173 | N/A |
| **Host** | 0.0.0.0 | N/A |
| **Source Maps** | Enabled | Disabled |
| **Minification** | None | esbuild |
| **Console Removal** | No | Yes |
| **CSS Code Split** | Yes | Yes |
| **Target** | es2022 | es2022 |

**Sources:** [vite.config.ts:6-26]()

---

## Code Splitting Strategy

### Manual Chunk Configuration

The build system uses a sophisticated `manualChunks` function to organize code into optimized bundles based on import patterns.

```mermaid
graph LR
    subgraph "Vendor Chunks"
        VendorReact["vendor-react.js<br/>react + react-dom"]
        VendorGenai["vendor-genai.js<br/>@google/genai"]
        VendorIcons["vendor-icons.js<br/>lucide-react"]
        VendorUtils["vendor-utils.js<br/>zustand + swr + jszip"]
    end
    
    subgraph "Service Chunks"
        ServicesAI["services-ai.js<br/>geminiService<br/>modelFallback"]
        ServicesStorage["services-storage.js<br/>storage/ + ossService"]
        ServicesSora["services-sora.js<br/>soraProviders/<br/>soraService"]
        ServicesCharacter["services-character.js<br/>characterActionHandler<br/>characterGenerationManager"]
        ServicesConfig["services-config.js<br/>modelConfig<br/>promptManager"]
        ServicesVideo["services-video-platforms.js<br/>videoPlatforms/<br/>videoGenerationService"]
        ServicesNodes["services-nodes.js<br/>services/nodes/"]
        ServicesInterceptor["services-interceptor.js<br/>apiInterceptor/"]
    end
    
    subgraph "Editor Chunks"
        EditorVideo["editor-video.js<br/>VideoEditor<br/>StoryboardVideoNode"]
        EditorImage["editor-image.js<br/>ImageCropper<br/>SketchEditor"]
        EditorAudio["editor-audio.js<br/>SonicStudio"]
        EditorCharacter["editor-character.js<br/>CharacterLibrary<br/>CharacterDetailModal"]
    end
    
    subgraph "Panel Chunks"
        PanelsSettings["panels-settings.js<br/>SettingsPanel<br/>ModelConfigPanel"]
        PanelsUI["panels-ui.js<br/>SmartSequenceDock<br/>AssistantPanel<br/>Galaxy"]
    end
    
    subgraph "Handler Chunks"
        HandlersNode["services-node-handlers.js<br/>useNodeActions"]
    end
    
    style ServicesAI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EditorVideo fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Chunk Size Distribution:**

[vite.config.ts:34-66]()
```typescript
manualChunks(id) {
  // Vendor chunks
  if (id.includes('node_modules')) {
    if (id.includes('react-dom') || id.includes('/react/')) return 'vendor-react';
    if (id.includes('@google/genai')) return 'vendor-genai';
    if (id.includes('lucide-react')) return 'vendor-icons';
    if (id.includes('zustand') || id.includes('swr') || id.includes('jszip')) 
      return 'vendor-utils';
    return; // let vite handle other node_modules
  }

  // Services
  if (id.includes('/services/geminiService') || 
      id.includes('/services/geminiServiceWithFallback') || 
      id.includes('/services/modelFallback')) 
    return 'services-ai';
  
  if (id.includes('/services/storage/') || id.includes('/services/ossService')) 
    return 'services-storage';
  
  // ... additional chunk rules
}
```

| Chunk Category | Target Size | Purpose |
|---------------|-------------|---------|
| **vendor-react** | ~150KB | React core and DOM |
| **vendor-genai** | ~36KB gzip | Google Gemini SDK |
| **vendor-icons** | ~80KB | Lucide icon library |
| **services-ai** | ~100KB | AI generation services |
| **editor-video** | ~200KB | Video editing components (lazy) |
| **panels-settings** | ~120KB | Settings panels (lazy) |

The chunk size warning limit is set to 600KB: [vite.config.ts:69]()

**Sources:** [vite.config.ts:27-70]()

---

## Build Scripts

### Package Scripts Overview

```mermaid
graph TB
    subgraph "Development"
        DevScript["pnpm dev<br/>vite"]
        TauriDev["pnpm tauri:dev<br/>tauri dev"]
    end
    
    subgraph "Production Build"
        Build["pnpm build<br/>vite build"]
        BuildServer["pnpm tauri:build-server<br/>node scripts/build-server.js"]
        TauriBuild["pnpm tauri:build<br/>tauri build"]
    end
    
    subgraph "Testing"
        Test["pnpm test<br/>vitest run"]
        TestWatch["pnpm test:watch<br/>vitest"]
        TestCoverage["pnpm test:coverage<br/>vitest run --coverage"]
    end
    
    subgraph "Preview"
        Preview["pnpm preview<br/>vite preview"]
    end
    
    DevScript --> ViteDevServer["localhost:5173"]
    TauriDev --> TauriApp["Tauri Desktop App"]
    
    BuildServer --> ServerCJS["server-bundle.cjs"]
    Build --> DistFolder["dist/"]
    TauriBuild --> BuildServer
    TauriBuild --> Build
    TauriBuild --> Installer["Platform Installer"]
    
    Test --> TestResults["Test Results"]
    TestWatch --> LiveResults["Live Test Results"]
    TestCoverage --> CoverageReport["Coverage Report<br/>text + lcov"]
    
    Preview --> DistPreview["Preview dist/ on localhost:4173"]
    
    style TauriBuild fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TestCoverage fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Script Definitions:**

[package.json:15-24]()
```json
"scripts": {
  "dev": "vite",
  "build": "vite build",
  "preview": "vite preview",
  "test": "vitest run",
  "test:watch": "vitest",
  "test:coverage": "vitest run --coverage",
  "tauri:dev": "tauri dev",
  "tauri:build-server": "node scripts/build-server.js",
  "tauri:build": "pnpm tauri:build-server && tauri build"
}
```

**Sources:** [package.json:15-24]()

---

## Testing Framework

### Vitest Configuration

The project uses Vitest with jsdom environment for component testing and v8 for coverage reporting.

[vitest.config.ts:1-21]()
```typescript
export default defineConfig({
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: [],
    include: ['**/*.test.{ts,tsx}'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'lcov'],
      include: ['utils/**', 'hooks/**', 'stores/**', 'services/**'],
    },
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, '.'),
    },
  },
});
```

**Test Configuration Details:**

| Setting | Value | Purpose |
|---------|-------|---------|
| **Environment** | jsdom | Browser-like environment for DOM testing |
| **Globals** | true | Enables global `describe`, `it`, `expect` |
| **Coverage Provider** | v8 | V8 engine coverage instrumentation |
| **Coverage Reporters** | text, lcov | Console output + LCOV format |
| **Coverage Include** | utils/, hooks/, stores/, services/ | Directories to instrument |
| **Test Pattern** | `**/*.test.{ts,tsx}` | Test file matching |
| **Alias** | @ → root directory | Import path resolution |

**Sources:** [vitest.config.ts:1-21]()

### Test Structure and Patterns

#### Node Helper Tests

The test suite demonstrates comprehensive unit testing patterns for utility functions.

[utils/nodeHelpers.test.ts:1-169]()

**Test Organization:**
```typescript
describe('getNodeNameCN', () => {
  it('returns Chinese name for known node types', () => {
    expect(getNodeNameCN(NodeType.PROMPT_INPUT)).toBe('创意描述');
    expect(getNodeNameCN(NodeType.IMAGE_GENERATOR)).toBe('文字生图');
  });

  it('returns the type string for unknown types', () => {
    expect(getNodeNameCN('UNKNOWN_TYPE' as NodeType)).toBe('UNKNOWN_TYPE');
  });
});
```

**Test Helper Pattern:**
[utils/nodeHelpers.test.ts:14-26]()
```typescript
const makeNode = (overrides: Record<string, any> = {}) => ({
  id: 'test-1',
  type: NodeType.PROMPT_INPUT,
  x: 0,
  y: 0,
  width: 420,
  height: 360,
  title: 'Test',
  status: NodeStatus.IDLE,
  data: {},
  inputs: [],
  ...overrides,
});
```

**Coverage of Test Suites:**

| Test File | Functions Tested | Assertions |
|-----------|------------------|------------|
| **nodeHelpers.test.ts** | 8 functions | 40+ assertions |
| **nodeValidation.test.ts** | 6 functions | 50+ assertions |

Key test categories:
- **Unit Tests**: Pure function testing (getNodeNameCN, getNodeColor)
- **Integration Tests**: Connection validation with multiple nodes
- **Edge Cases**: Circular dependencies, max input limits
- **Boundary Tests**: Grid snapping, magnetic snap thresholds

**Sources:** [utils/nodeHelpers.test.ts:1-169](), [utils/nodeValidation.test.ts:1-222]()

---

## Build Optimization

### Production Build Settings

[vite.config.ts:27-73]()
```typescript
build: {
  target: 'es2022',
  minify: 'esbuild',
  sourcemap: !isProd,
  cssCodeSplit: true,
  rollupOptions: {
    output: {
      manualChunks(id) {
        // ... chunk strategy
      },
    },
  },
  chunkSizeWarningLimit: 600,
},
esbuild: {
  drop: isProd ? ['console', 'debugger'] : [],
},
```

**Optimization Strategies:**

1. **Tree Shaking**: Enabled by default with ES modules
2. **Minification**: esbuild (faster than terser)
3. **Code Splitting**: Manual chunks + dynamic imports
4. **CSS Splitting**: Separate CSS files per chunk
5. **Console Removal**: Production builds strip console statements
6. **Source Maps**: Disabled in production for smaller bundles

**Dependency Optimization:**

[vite.config.ts:74-76]()
```typescript
optimizeDeps: {
  include: ['react', 'react-dom', 'zustand', 'swr', 'lucide-react'],
},
```

This pre-bundles frequently used dependencies during development for faster HMR.

**Sources:** [vite.config.ts:27-76]()

---

## Environment Variables

### Build-Time Variable Injection

Vite injects environment variables at build time using the `define` option:

[vite.config.ts:18-21]()
```typescript
define: {
  'process.env.API_KEY': JSON.stringify(env.GEMINI_API_KEY),
  'process.env.GEMINI_API_KEY': JSON.stringify(env.GEMINI_API_KEY)
},
```

Variables are loaded from `.env` files using `loadEnv(mode, '.', '')` on [vite.config.ts:7]().

**Usage in Code:**
```typescript
const apiKey = process.env.GEMINI_API_KEY;
```

**Note**: These variables are replaced with their literal values at build time, not runtime. For runtime configuration, the platform uses LocalStorage (see [Storage and Persistence](#7.3)).

**Sources:** [vite.config.ts:7-21]()

---

## Coverage Reports

### Coverage Configuration

The test coverage system instruments specific directories for comprehensive reporting:

[vitest.config.ts:10-14]()
```typescript
coverage: {
  provider: 'v8',
  reporter: ['text', 'lcov'],
  include: ['utils/**', 'hooks/**', 'stores/**', 'services/**'],
},
```

**Coverage Targets:**

| Directory | Purpose | Priority |
|-----------|---------|----------|
| **utils/** | Helper functions, validation, node operations | High |
| **hooks/** | React hooks for state and effects | High |
| **stores/** | Zustand store logic | High |
| **services/** | AI service integrations, API calls | Medium |

**Running Coverage:**
```bash
pnpm test:coverage
```

This generates:
- **text**: Console summary with percentages
- **lcov**: Detailed HTML coverage report in `coverage/`

**Sources:** [vitest.config.ts:10-14]()

---

## Build Pipeline Flow

### Complete Build Process

```mermaid
graph TB
    subgraph "Source Files"
        TSFiles["TypeScript Files<br/>.ts, .tsx"]
        CSSFiles["CSS Files<br/>Tailwind"]
        Assets["Static Assets<br/>images, fonts"]
        EnvFiles[".env Files<br/>Environment Variables"]
    end
    
    subgraph "Vite Build Process"
        LoadEnv["loadEnv()<br/>Parse .env files"]
        TypeCheck["TypeScript Compilation<br/>Type Checking"]
        TailwindProcess["Tailwind Processing<br/>@tailwindcss/vite"]
        ReactTransform["React JSX Transform<br/>@vitejs/plugin-react"]
        CodeSplit["Code Splitting<br/>manualChunks()"]
        ESBuildMin["esbuild Minification<br/>target: es2022"]
        ConsoleStrip["Console Removal<br/>drop: ['console']"]
    end
    
    subgraph "Output"
        DistHTML["dist/index.html<br/>Entry Point"]
        DistVendor["dist/assets/vendor-*.js<br/>Third-party Code"]
        DistServices["dist/assets/services-*.js<br/>Business Logic"]
        DistEditors["dist/assets/editor-*.js<br/>Lazy-loaded Editors"]
        DistCSS["dist/assets/*.css<br/>Styles"]
        DistAssets["dist/assets/*<br/>Images, Fonts"]
    end
    
    TSFiles --> LoadEnv
    CSSFiles --> LoadEnv
    EnvFiles --> LoadEnv
    
    LoadEnv --> TypeCheck
    TypeCheck --> TailwindProcess
    TailwindProcess --> ReactTransform
    ReactTransform --> CodeSplit
    CodeSplit --> ESBuildMin
    ESBuildMin --> ConsoleStrip
    
    ConsoleStrip --> DistHTML
    ConsoleStrip --> DistVendor
    ConsoleStrip --> DistServices
    ConsoleStrip --> DistEditors
    ConsoleStrip --> DistCSS
    
    Assets --> DistAssets
    
    style CodeSplit fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ESBuildMin fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [vite.config.ts:1-78](), [package.json:15-24]()

---

## Development Workflow

### Hot Module Replacement

Vite provides fast HMR during development:

```bash
pnpm dev
# → Starts Vite dev server on localhost:5173
# → Watches for file changes
# → Hot-reloads modules without full page refresh
```

**HMR Behavior:**
- **Component Changes**: React Fast Refresh preserves component state
- **Store Changes**: Zustand stores reload with new logic
- **Service Changes**: Service modules reload, may require manual refresh
- **CSS Changes**: Instant style updates without reload

**Development Server Settings:**

[vite.config.ts:12-16]()
```typescript
server: {
  port: 5173,
  host: '0.0.0.0',
  strictPort: true,
},
```

The `host: '0.0.0.0'` allows access from other devices on the network, useful for testing the Tauri app.

**Sources:** [vite.config.ts:12-16]()

---

## Dependencies and Versioning

### Build-Time Dependencies

[package.json:38-56]()
```json
"devDependencies": {
  "@tailwindcss/vite": "^4.1.18",
  "@tauri-apps/cli": "^2.10.0",
  "@vitejs/plugin-react": "^5.0.0",
  "esbuild": "^0.27.3",
  "tailwindcss": "^4.1.18",
  "typescript": "~5.8.2",
  "vite": "^6.2.0",
  "vitest": "^4.0.18"
}
```

**Version Constraints:**

| Package | Version | Purpose |
|---------|---------|---------|
| **vite** | ^6.2.0 | Build tool and dev server |
| **esbuild** | ^0.27.3 | Fast bundling and minification |
| **vitest** | ^4.0.18 | Testing framework |
| **typescript** | ~5.8.2 | Type checking (exact minor version) |
| **@tauri-apps/cli** | ^2.10.0 | Desktop app bundling |

**PNPM Configuration:**

[package.json:12-14]()
```json
"pnpm": {
  "onlyBuiltDependencies": ["esbuild", "@tauri-apps/cli"]
}
```

This ensures native dependencies are rebuilt for the current platform during installation.

**Sources:** [package.json:12-14](), [package.json:38-56]()

---

## Testing Best Practices

### Test File Organization

Tests follow a consistent pattern demonstrated in the provided test files:

**1. Import Test Utilities**
```typescript
import { describe, it, expect } from 'vitest';
```

**2. Import Code Under Test**
```typescript
import { validateConnection, canExecuteNode } from './nodeValidation';
```

**3. Define Test Helpers**
[utils/nodeValidation.test.ts:12-29]()
```typescript
const makeNode = (overrides: Record<string, any> = {}) => ({
  id: 'node-1',
  type: NodeType.PROMPT_INPUT,
  // ... defaults
  ...overrides,
});

const makeConnection = (from: string, to: string): Connection => ({
  from,
  to,
});
```

**4. Group Related Tests**
```typescript
describe('validateConnection', () => {
  it('allows valid connection', () => { /* ... */ });
  it('rejects invalid connection', () => { /* ... */ });
  it('rejects self-connection', () => { /* ... */ });
});
```

**Testing Patterns Used:**

| Pattern | Example | Purpose |
|---------|---------|---------|
| **Factory Functions** | `makeNode()`, `makeConnection()` | Create test data with defaults |
| **Descriptive Names** | `rejects invalid connection` | Self-documenting tests |
| **Edge Cases** | Circular dependencies, max inputs | Boundary condition testing |
| **Positive/Negative** | `allows X`, `rejects Y` | Complete coverage |

**Sources:** [utils/nodeHelpers.test.ts:14-26](), [utils/nodeValidation.test.ts:12-29]()

---

## Build Performance

### Optimization Metrics

**Development Build:**
- **Initial Start**: ~2-3 seconds (Vite cold start)
- **HMR Update**: <100ms (React Fast Refresh)
- **Full Reload**: ~1-2 seconds

**Production Build:**
- **Total Time**: ~30-60 seconds (depending on hardware)
- **esbuild Minification**: ~5-10 seconds
- **Chunk Generation**: ~10-20 seconds
- **Asset Optimization**: ~5-10 seconds

**Bundle Size Analysis:**

After code splitting, typical output sizes:

| Bundle | Uncompressed | Gzipped | Purpose |
|--------|--------------|---------|---------|
| **vendor-react** | ~150KB | ~50KB | React core |
| **vendor-genai** | ~120KB | ~36KB | Gemini SDK |
| **services-ai** | ~200KB | ~60KB | AI services |
| **editor-video** | ~400KB | ~120KB | Video editor (lazy) |
| **index** | ~100KB | ~30KB | Entry point |

**Total Initial Load:** ~300KB gzipped (vendor-react + vendor-utils + index)

**Lazy-Loaded:** ~800KB additional (editors + panels loaded on demand)

**Sources:** [vite.config.ts:34-69]()

---

## Troubleshooting

### Common Build Issues

**1. Out of Memory During Build**
```bash
# Increase Node.js memory limit
NODE_OPTIONS=--max-old-space-size=4096 pnpm build
```

**2. Chunk Size Warning**
If a chunk exceeds 600KB, adjust the warning limit or split the chunk further:
[vite.config.ts:69]()

**3. Missing Environment Variables**
Ensure `.env` file exists with required keys:
```env
GEMINI_API_KEY=your_key_here
```

**4. TypeScript Errors During Build**
Run type checking separately:
```bash
npx tsc --noEmit
```

**5. Test Failures in CI**
Ensure jsdom is installed for headless browser testing:
[vitest.config.ts:7]()

**Sources:** [vite.config.ts:69](), [vitest.config.ts:7]()

---

# Page: Extending with New Node Types

# Extending with New Node Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- COMMERCIALIZATION_ROADMAP.md
- components/SidebarDock.tsx
- components/nodes/BottomPanel.tsx
- components/nodes/MediaContent.tsx
- components/nodes/index.tsx
- handlers/useNodeActions.ts
- services/llmProviders/geminiProvider.ts
- services/nodes/storyboardVideoGenerator.service.ts
- services/videoProviders/klingProvider.ts
- types.ts
- utils/nodeHelpers.ts
- utils/nodeValidation.ts

</details>



This guide explains how to add new node types to the AIYOU platform. Node types are the fundamental building blocks of the workflow system, each providing specific functionality in the content generation pipeline.

**Scope**: This document covers the complete process of implementing a new node type, from type definitions to UI rendering and execution logic. For information about the existing node type architecture, see [2.1](#2.1). For details on node validation rules and connection constraints, see [3.6](#3.6).

---

## Overview of Node Architecture

AIYOU's node system follows a modular architecture where each node type is defined across multiple layers: type system, validation rules, UI components, action handlers, and optional service classes.

### Node Type Lifecycle

```mermaid
graph TD
    TypeDef["NodeType Enum Definition<br/>types.ts"]
    ValidationRules["Validation Rules<br/>nodeValidation.ts"]
    UIRegistration["UI Registration<br/>SidebarDock.tsx"]
    Rendering["Rendering Logic<br/>MediaContent.tsx<br/>BottomPanel.tsx"]
    Helpers["Helper Functions<br/>nodeHelpers.ts"]
    ActionHandler["Action Handler<br/>useNodeActions.ts"]
    ServiceClass["Service Class (Optional)<br/>services/nodes/*.service.ts"]
    
    TypeDef --> ValidationRules
    TypeDef --> UIRegistration
    TypeDef --> Rendering
    TypeDef --> Helpers
    ValidationRules --> Rendering
    UIRegistration --> Rendering
    Rendering --> ActionHandler
    ActionHandler --> ServiceClass
    
    style TypeDef fill:#f9f9f9
    style ServiceClass fill:#f9f9f9
```

**Sources**: [types.ts:32-53](), [utils/nodeValidation.ts:1-637](), [components/SidebarDock.tsx:1-413](), [components/nodes/MediaContent.tsx:1-end](), [components/nodes/BottomPanel.tsx:1-end](), [utils/nodeHelpers.ts:1-310](), [handlers/useNodeActions.ts:1-end]()

---

## Step 1: Type Definition

Add your new node type to the `NodeType` enum and define its data structure in `AppNode.data`.

### Adding to NodeType Enum

```typescript
// In types.ts
export enum NodeType {
  PROMPT_INPUT = 'PROMPT_INPUT',
  // ... existing types
  YOUR_NEW_NODE = 'YOUR_NEW_NODE',  // Add your new type here
}
```

### Defining Node Data Structure

The `AppNode.data` field is a union type containing all possible node-specific fields. Add fields specific to your node type:

```typescript
// In types.ts, AppNode interface (lines 198-392)
export interface AppNode {
  id: string;
  type: NodeType;
  x: number;
  y: number;
  width?: number;
  height?: number;
  title: string;
  status: NodeStatus;
  data: {
    // Common fields used by many nodes
    prompt?: string;
    model?: string;
    
    // Add your node-specific fields here
    yourCustomField?: string;
    yourCustomConfig?: YourConfigType;
    
    // ... hundreds of other node-specific fields
  };
  inputs: string[]; // IDs of upstream nodes
}
```

### Data Structure Pattern by Category

```mermaid
graph LR
    subgraph "Input Nodes"
        PROMPT["PROMPT_INPUT<br/>prompt: string<br/>episodeStoryboard?: EpisodeStoryboard"]
    end
    
    subgraph "Generation Nodes"
        IMAGE["IMAGE_GENERATOR<br/>image?: string<br/>images?: string[]<br/>imageCount?: number<br/>aspectRatio?: string"]
        VIDEO["VIDEO_GENERATOR<br/>videoUri?: string<br/>videoCount?: number<br/>generationMode?: VideoGenerationMode"]
    end
    
    subgraph "Script Nodes"
        PLANNER["SCRIPT_PLANNER<br/>scriptTheme?: string<br/>scriptGenre?: string<br/>scriptOutline?: string"]
        EPISODE["SCRIPT_EPISODE<br/>selectedChapter?: string<br/>generatedEpisodes?: Episode[]"]
    end
    
    subgraph "Storyboard Nodes"
        STORYBOARD_IMG["STORYBOARD_IMAGE<br/>storyboardGridImages?: string[]<br/>storyboardGridType?: StoryboardGridType"]
        SPLITTER["STORYBOARD_SPLITTER<br/>selectedSourceNodes?: string[]<br/>splitShots?: SplitStoryboardShot[]"]
    end
    
    subgraph "Video Generation Nodes"
        SORA["SORA_VIDEO_GENERATOR<br/>taskGroups?: SoraTaskGroup[]<br/>sora2Config?: Sora2UserConfig"]
        STORYBOARD_VIDEO["STORYBOARD_VIDEO_GENERATOR<br/>availableShots?: SplitStoryboardShot[]<br/>selectedShotIds?: string[]<br/>selectedPlatform?: string"]
    end
```

**Sources**: [types.ts:32-53](), [types.ts:198-392]()

---

## Step 2: Validation Rules

Define connection rules in `NODE_DEPENDENCY_RULES` to specify which nodes can connect to your new node and which nodes your node can connect to.

### Validation Rule Structure

```typescript
// In utils/nodeValidation.ts (lines 8-325)
export const NODE_DEPENDENCY_RULES: Record<NodeType, {
  allowedInputs: NodeType[];      // Nodes that can connect TO this node
  allowedOutputs: NodeType[];     // Nodes this node can connect TO
  minInputs: number;              // Minimum required inputs
  maxInputs: number;              // Maximum allowed inputs (-1 = unlimited)
  description: string;
}> = {
  // Example: STORYBOARD_VIDEO_GENERATOR
  [NodeType.STORYBOARD_VIDEO_GENERATOR]: {
    allowedInputs: [
      NodeType.STORYBOARD_SPLITTER
    ],
    allowedOutputs: [
      NodeType.VIDEO_EDITOR
    ],
    minInputs: 1,
    maxInputs: 5,
    description: '从分镜拆解节点获取分镜，支持多平台多模型视频生成'
  },
  
  // Add your new node here:
  [NodeType.YOUR_NEW_NODE]: {
    allowedInputs: [NodeType.PROMPT_INPUT, NodeType.SCRIPT_PLANNER],
    allowedOutputs: [NodeType.IMAGE_GENERATOR],
    minInputs: 1,
    maxInputs: 3,
    description: 'Your node description'
  }
};
```

### Connection Validation Flow

```mermaid
sequenceDiagram
    participant User
    participant Canvas
    participant validateConnection
    participant NODE_DEPENDENCY_RULES
    participant hasCircularDependency
    
    User->>Canvas: Attempt to connect Node A → Node B
    Canvas->>validateConnection: validateConnection(nodeA, nodeB, connections)
    
    validateConnection->>NODE_DEPENDENCY_RULES: Check nodeA.allowedOutputs
    NODE_DEPENDENCY_RULES-->>validateConnection: [NodeType.B, ...]
    
    validateConnection->>NODE_DEPENDENCY_RULES: Check nodeB.allowedInputs
    NODE_DEPENDENCY_RULES-->>validateConnection: [NodeType.A, ...]
    
    validateConnection->>validateConnection: Check input count limit
    validateConnection->>validateConnection: Check for duplicate connection
    
    validateConnection->>hasCircularDependency: Check for cycles
    hasCircularDependency-->>validateConnection: boolean
    
    validateConnection-->>Canvas: ValidationResult {valid, error?}
    Canvas-->>User: Show success or error message
```

**Sources**: [utils/nodeValidation.ts:8-325](), [utils/nodeValidation.ts:337-403](), [utils/nodeValidation.ts:405-443]()

---

## Step 3: UI Registration

Add your node to the sidebar so users can add it to the canvas.

### Adding to SidebarDock

```typescript
// In components/SidebarDock.tsx (lines 302-320)
<div className="flex-1 overflow-y-auto p-2 custom-scrollbar space-y-2">
  {[
    NodeType.SCRIPT_PLANNER,
    NodeType.SCRIPT_EPISODE,
    NodeType.CHARACTER_NODE,
    NodeType.YOUR_NEW_NODE,  // Add your node here
    // ... other nodes
  ].map(t => {
    const ItemIcon = getNodeIcon(t);
    return (
      <button
        key={t}
        onClick={(e) => { e.stopPropagation(); onAddNode(t); setActivePanel(null); }}
        className="w-full text-left p-3 rounded-xl bg-white/5 hover:bg-white/10 flex items-center gap-3"
      >
        <div className="p-2 bg-white/10 rounded-lg">
          <ItemIcon size={16} />
        </div>
        <span className="font-medium text-xs">{getNodeNameCN(t)}</span>
      </button>
    );
  })}
</div>
```

### Icon Mapping

```typescript
// In components/SidebarDock.tsx (lines 54-76)
const getNodeIcon = (t: string) => {
  switch(t) {
    case NodeType.PROMPT_INPUT: return Type;
    case NodeType.IMAGE_GENERATOR: return ImageIcon;
    case NodeType.VIDEO_GENERATOR: return Film;
    case NodeType.YOUR_NEW_NODE: return YourIcon;  // Add icon mapping
    // ... other mappings
    default: return Plus;
  }
};
```

**Sources**: [components/SidebarDock.tsx:54-76](), [components/SidebarDock.tsx:302-320]()

---

## Step 4: Helper Functions

Define display names, descriptions, icons, and colors for your node in `nodeHelpers.ts`.

### Helper Function Mapping

```mermaid
graph TB
    subgraph "nodeHelpers.ts Functions"
        getNodeNameCN["getNodeNameCN(type)<br/>Returns Chinese name"]
        getNodeInfo["getNodeInfo(type)<br/>Returns description, inputs, outputs"]
        getNodeIcon["getNodeIcon(type)<br/>Returns Lucide icon component"]
        getNodeColor["getNodeColor(type)<br/>Returns hex color string"]
    end
    
    subgraph "Usage in UI"
        SidebarDock["SidebarDock.tsx<br/>Node list display"]
        NodeComponent["Node.tsx<br/>Title bar rendering"]
        NodeInfoTooltip["NodeInfoTooltip<br/>Hover info display"]
    end
    
    getNodeNameCN --> SidebarDock
    getNodeNameCN --> NodeComponent
    getNodeInfo --> NodeInfoTooltip
    getNodeIcon --> SidebarDock
    getNodeColor --> NodeComponent
```

### Implementation

```typescript
// In utils/nodeHelpers.ts

// 1. Chinese Name (lines 28-52)
export function getNodeNameCN(type: NodeType): string {
  switch (type) {
    case NodeType.YOUR_NEW_NODE: return '你的节点名';
    // ... other cases
  }
}

// 2. Node Info (lines 57-102)
export function getNodeInfo(type: NodeType): {
  description: string;
  inputs: string;
  outputs: string;
} {
  switch (type) {
    case NodeType.YOUR_NEW_NODE:
      return {
        description: '你的节点功能描述',
        inputs: '创意描述、剧本大纲',
        outputs: '文字生图、分镜图设计'
      };
    // ... other cases
  }
}

// 3. Icon (lines 107-131)
export function getNodeIcon(type: NodeType) {
  const icons: Record<NodeType, any> = {
    [NodeType.YOUR_NEW_NODE]: YourIcon,
    // ... other icons
  };
  return icons[type] || Type;
}

// 4. Color (lines 136-161)
export function getNodeColor(type: NodeType): string {
  const colors: Record<NodeType, string> = {
    [NodeType.YOUR_NEW_NODE]: '#10b981',  // Green
    // ... other colors
  };
  return colors[type] || '#6366f1';
}
```

**Sources**: [utils/nodeHelpers.ts:28-52](), [utils/nodeHelpers.ts:57-102](), [utils/nodeHelpers.ts:107-131](), [utils/nodeHelpers.ts:136-161]()

---

## Step 5: Rendering Logic

Implement the visual representation of your node in `MediaContent.tsx` and `BottomPanel.tsx`.

### Rendering Architecture

```mermaid
graph TB
    subgraph "Node Component (index.tsx)"
        NodeWrapper["NodeComponent<br/>Main wrapper with title bar,<br/>ports, status indicators"]
    end
    
    subgraph "Content Area"
        MediaContent["MediaContent.tsx<br/>Renders main node content<br/>based on node type"]
        
        PROMPT_CONTENT["PROMPT_INPUT:<br/>Textarea for text input"]
        SCRIPT_CONTENT["SCRIPT_PLANNER:<br/>Script configuration form<br/>or generated outline"]
        STORYBOARD_CONTENT["STORYBOARD_VIDEO_GENERATOR:<br/>StoryboardVideoNode component"]
        YOUR_CONTENT["YOUR_NEW_NODE:<br/>Your custom rendering"]
    end
    
    subgraph "Bottom Panel"
        BottomPanel["BottomPanel.tsx<br/>Renders controls/actions<br/>based on node type"]
        
        SCRIPT_PANEL["SCRIPT_PLANNER:<br/>Theme, genre, settings inputs"]
        SORA_PANEL["SORA_VIDEO_GENERATOR:<br/>Config + action buttons"]
        YOUR_PANEL["YOUR_NEW_NODE:<br/>Your custom controls"]
    end
    
    NodeWrapper --> MediaContent
    NodeWrapper --> BottomPanel
    
    MediaContent --> PROMPT_CONTENT
    MediaContent --> SCRIPT_CONTENT
    MediaContent --> STORYBOARD_CONTENT
    MediaContent --> YOUR_CONTENT
    
    BottomPanel --> SCRIPT_PANEL
    BottomPanel --> SORA_PANEL
    BottomPanel --> YOUR_PANEL
```

### MediaContent Implementation Pattern

Add a type-specific rendering block in `MediaContent.tsx`:

```typescript
// In components/nodes/MediaContent.tsx
export const MediaContent: React.FC<NodeContentContext> = (ctx) => {
  const { node, onUpdate, onAction, isWorking, /* ... */ } = ctx;
  
  // Handle your new node type
  if (node.type === NodeType.YOUR_NEW_NODE) {
    return (
      <div className="w-full h-full flex flex-col">
        {/* Your custom rendering logic */}
        {!node.data.yourGeneratedContent ? (
          // Input state
          <div className="p-4">
            <input
              value={node.data.yourInputField || ''}
              onChange={(e) => onUpdate(node.id, { yourInputField: e.target.value })}
              className="w-full bg-black/20 border border-white/10 rounded-lg px-3 py-2"
            />
          </div>
        ) : (
          // Output state
          <div className="p-4">
            <div className="text-sm text-slate-300">
              {node.data.yourGeneratedContent}
            </div>
          </div>
        )}
      </div>
    );
  }
  
  // ... other node types
};
```

### BottomPanel Implementation Pattern

Add control panel rendering in `BottomPanel.tsx`:

```typescript
// In components/nodes/BottomPanel.tsx
export const BottomPanel: React.FC<BottomPanelContext> = (ctx) => {
  const { node, onUpdate, isWorking, handleActionClick, /* ... */ } = ctx;
  
  // Handle your new node type
  if (node.type === NodeType.YOUR_NEW_NODE) {
    return (
      <div className={`absolute top-full left-1/2 -translate-x-1/2 w-[98%] pt-2 z-50 
                       transition-all duration-500 ${isPanelOpen ? 'opacity-100' : 'opacity-0'}`}>
        <div className={`w-full rounded-[20px] p-3 flex flex-col gap-3 ${GLASS_PANEL}`}>
          {/* Configuration inputs */}
          <div className="flex flex-col gap-2">
            <label className="text-[10px] text-slate-400">Your Setting</label>
            <select
              value={node.data.yourSetting || 'default'}
              onChange={(e) => onUpdate(node.id, { yourSetting: e.target.value })}
              className="bg-black/20 border border-white/10 rounded-lg px-3 py-2"
            >
              <option value="option1">Option 1</option>
              <option value="option2">Option 2</option>
            </select>
          </div>
          
          {/* Action button */}
          <button
            onClick={handleActionClick}
            disabled={isWorking}
            className={`px-4 py-2 rounded-lg text-xs font-bold transition-all
                       ${isWorking ? 'bg-white/5 text-slate-500' : 'bg-gradient-to-r from-blue-500 to-cyan-500'}`}
          >
            {isWorking ? 'Processing...' : 'Generate'}
          </button>
        </div>
      </div>
    );
  }
  
  // ... other node types
};
```

**Sources**: [components/nodes/MediaContent.tsx:32-end](), [components/nodes/BottomPanel.tsx:26-end]()

---

## Step 6: Action Handling

Implement the business logic that executes when the user triggers your node.

### Action Handler Integration

```mermaid
sequenceDiagram
    participant User
    participant Node
    participant handleActionClick
    participant handleNodeAction
    participant YourLogic
    participant GeminiService
    participant handleNodeUpdate
    
    User->>Node: Click "Generate" button
    Node->>handleActionClick: onClick
    handleActionClick->>handleActionClick: commitPrompt()
    handleActionClick->>handleNodeAction: onAction(nodeId, prompt)
    
    handleNodeAction->>handleNodeAction: Find node by ID
    handleNodeAction->>handleNodeUpdate: Set status to WORKING
    handleNodeUpdate->>Node: Re-render with loading state
    
    alt Your Node Type
        handleNodeAction->>YourLogic: Execute custom logic
        YourLogic->>GeminiService: Call AI service
        GeminiService-->>YourLogic: Return result
        YourLogic-->>handleNodeAction: Processing complete
    end
    
    handleNodeAction->>handleNodeUpdate: Set status to SUCCESS + update data
    handleNodeUpdate->>Node: Re-render with results
```

### Implementation in useNodeActions.ts

```typescript
// In handlers/useNodeActions.ts (function handleNodeAction)
const handleNodeAction = useCallback(async (id: string, promptOverride?: string) => {
  const node = nodesRef.current.find(n => n.id === id);
  if (!node) return;
  
  // Set node to working state
  setNodes(p => p.map(n => n.id === id ? { ...n, status: NodeStatus.WORKING } : n));
  
  try {
    // Handle your new node type
    if (node.type === NodeType.YOUR_NEW_NODE) {
      const inputField = node.data.yourInputField || '';
      
      if (!inputField) {
        throw new Error('Please provide input');
      }
      
      // Call AI service or perform processing
      const { yourServiceFunction } = await import('../services/yourService');
      const result = await yourServiceFunction(inputField, {
        nodeId: node.id,
        nodeType: node.type
      });
      
      // Update node with results
      handleNodeUpdate(id, {
        yourGeneratedContent: result.content,
        yourMetadata: result.metadata
      });
      
      setNodes(p => p.map(n => n.id === id ? { ...n, status: NodeStatus.SUCCESS } : n));
      return;
    }
    
    // ... handle other node types
    
  } catch (error: any) {
    console.error('[handleNodeAction] Error:', error);
    const errMsg = typeof error === 'string' ? error : (error?.message || String(error));
    setNodes(p => p.map(n => n.id === id ? {
      ...n,
      status: NodeStatus.ERROR,
      data: { ...n.data, error: errMsg }
    } : n));
  }
}, [/* dependencies */]);
```

### Accessing Upstream Data

Use `nodeQuery` to traverse the node graph and access upstream data:

```typescript
// Get direct upstream nodes
const inputs = node.inputs.map(i => nodesRef.current.find(n => n.id === i)).filter(Boolean);

// Find specific upstream node type
const scriptPlanner = inputs.find(n => n.type === NodeType.SCRIPT_PLANNER);
if (scriptPlanner) {
  const theme = scriptPlanner.data.scriptTheme;
  const genre = scriptPlanner.data.scriptGenre;
}

// Recursively collect context from all upstream nodes
const getUpstreamContext = (node: AppNode, visited = new Set<string>()): string[] => {
  if (visited.has(node.id)) return [];
  visited.add(node.id);
  
  const texts: string[] = [];
  const inputs = node.inputs.map(i => nodesRef.current.find(n => n.id === i)).filter(Boolean);
  
  for (const inputNode of inputs) {
    if (inputNode.type === NodeType.PROMPT_INPUT && inputNode.data.prompt) {
      texts.push(inputNode.data.prompt);
    }
    // Recursively collect from upstream
    texts.push(...getUpstreamContext(inputNode, visited));
  }
  
  return texts;
};
```

**Sources**: [handlers/useNodeActions.ts:189-end](), [handlers/useNodeActions.ts:62-112]()

---

## Step 7: Service Class (Optional)

For nodes with complex execution logic, create a dedicated service class implementing `BaseNodeService`.

### Service Class Architecture

```mermaid
classDiagram
    class BaseNodeService {
        <<abstract>>
        +nodeType: string
        +validateInputs(node, context) ValidationResult
        +execute(node, context) Promise~NodeExecutionResult~
        #getUpstreamNode(context, nodeId, nodeType) AppNode
        #updateNodeData(nodeId, data, context) void
        #createSuccessResult(data?) NodeExecutionResult
        #createErrorResult(error) NodeExecutionResult
    }
    
    class StoryboardVideoGeneratorNodeService {
        +nodeType: "STORYBOARD_VIDEO_GENERATOR"
        +validateInputs(node, context) ValidationResult
        +execute(node, context) Promise~NodeExecutionResult~
        -fetchShots(node, context) Promise~NodeExecutionResult~
        -generatePrompt(node, context) Promise~NodeExecutionResult~
        -generateVideo(node, context) Promise~NodeExecutionResult~
        -createChildNode(parent, result, context) Promise~string~
        -getUpstreamStyleContext(node, context) StyleContext
    }
    
    class YourNodeService {
        +nodeType: "YOUR_NEW_NODE"
        +validateInputs(node, context) ValidationResult
        +execute(node, context) Promise~NodeExecutionResult~
        -yourCustomMethod1(node, context) Promise~Result~
        -yourCustomMethod2(params) void
    }
    
    BaseNodeService <|-- StoryboardVideoGeneratorNodeService
    BaseNodeService <|-- YourNodeService
```

### Example Service Implementation

```typescript
// In services/nodes/yourNode.service.ts
import { AppNode, NodeType, NodeStatus } from '../../types';
import { BaseNodeService, NodeExecutionContext, NodeExecutionResult } from './baseNode.service';

export class YourNodeService extends BaseNodeService {
  readonly nodeType = 'YOUR_NEW_NODE';
  
  /**
   * Validate inputs before execution
   */
  protected validateInputs(
    node: AppNode,
    context: NodeExecutionContext
  ): { valid: boolean; errors: string[] } {
    const errors: string[] = [];
    
    // Check required upstream nodes
    const requiredInput = this.getUpstreamNode(
      context,
      node.id,
      NodeType.PROMPT_INPUT
    );
    
    if (!requiredInput) {
      errors.push('Please connect a Prompt Input node');
    }
    
    // Check required fields
    if (!node.data.yourInputField) {
      errors.push('Please provide input field');
    }
    
    return {
      valid: errors.length === 0,
      errors
    };
  }
  
  /**
   * Execute the node logic
   */
  async execute(
    node: AppNode,
    context: NodeExecutionContext
  ): Promise<NodeExecutionResult> {
    try {
      // Get upstream data
      const promptNode = this.getUpstreamNode(context, node.id, NodeType.PROMPT_INPUT);
      const promptText = promptNode?.data.prompt || '';
      
      // Perform processing
      const { yourServiceFunction } = await import('../yourService');
      const result = await yourServiceFunction(promptText, node.data.yourInputField);
      
      // Update node data
      this.updateNodeData(node.id, {
        yourGeneratedContent: result.content,
        yourMetadata: result.metadata
      }, context);
      
      return this.createSuccessResult({
        content: result.content
      });
      
    } catch (error: any) {
      console.error('[YourNodeService] Execution failed:', error);
      return this.createErrorResult(error.message);
    }
  }
  
  /**
   * Helper method specific to your node
   */
  private async yourCustomMethod(params: any): Promise<any> {
    // Your custom logic
  }
}
```

### Registering the Service

If using a service registry pattern (not currently implemented in the codebase but recommended for scalability):

```typescript
// In services/nodes/index.ts
import { YourNodeService } from './yourNode.service';

export const nodeServices = {
  [NodeType.STORYBOARD_VIDEO_GENERATOR]: new StoryboardVideoGeneratorNodeService(),
  [NodeType.YOUR_NEW_NODE]: new YourNodeService(),
  // ... other services
};
```

**Sources**: [services/nodes/storyboardVideoGenerator.service.ts:1-470]()

---

## Complete Integration Checklist

Use this checklist to ensure you've covered all necessary integration points:

| Component | File Path | What to Add | Mandatory |
|-----------|-----------|-------------|-----------|
| **Type Definition** | `types.ts` | Add to `NodeType` enum | ✅ Yes |
| **Type Definition** | `types.ts` | Add fields to `AppNode.data` | ✅ Yes |
| **Validation Rules** | `utils/nodeValidation.ts` | Add to `NODE_DEPENDENCY_RULES` | ✅ Yes |
| **Validation Logic** | `utils/nodeValidation.ts` | Add to `canExecuteNode()` switch | ⚠️ If has special validation |
| **UI Registration** | `components/SidebarDock.tsx` | Add to node list array | ✅ Yes |
| **UI Registration** | `components/SidebarDock.tsx` | Add to `getNodeIcon()` | ✅ Yes |
| **Helper - Name** | `utils/nodeHelpers.ts` | Add to `getNodeNameCN()` | ✅ Yes |
| **Helper - Info** | `utils/nodeHelpers.ts` | Add to `getNodeInfo()` | ✅ Yes |
| **Helper - Icon** | `utils/nodeHelpers.ts` | Add to `getNodeIcon()` | ✅ Yes |
| **Helper - Color** | `utils/nodeHelpers.ts` | Add to `getNodeColor()` | ✅ Yes |
| **Helper - Height** | `utils/nodeHelpers.ts` | Add to `getApproxNodeHeight()` | ⚠️ If custom height |
| **Rendering** | `components/nodes/MediaContent.tsx` | Add type-specific rendering block | ✅ Yes |
| **Controls** | `components/nodes/BottomPanel.tsx` | Add type-specific panel block | ⚠️ If needs controls |
| **Action Handler** | `handlers/useNodeActions.ts` | Add to `handleNodeAction()` | ✅ Yes |
| **Service Class** | `services/nodes/yourNode.service.ts` | Create service class | ⚠️ If complex logic |
| **Critical Data Keys** | `components/nodes/index.tsx` | Add to `CRITICAL_DATA_KEYS` | ⚠️ If needs render optimization |

**Sources**: All files listed in table

---

## Example: Minimal Working Node

Here's a complete minimal example implementing a simple "Text Transformer" node that converts text to uppercase:

### 1. Type Definition

```typescript
// types.ts
export enum NodeType {
  // ... existing types
  TEXT_TRANSFORMER = 'TEXT_TRANSFORMER',
}

// AppNode.data interface
{
  // ... existing fields
  transformedText?: string;  // Add this field
}
```

### 2. Validation Rules

```typescript
// utils/nodeValidation.ts
[NodeType.TEXT_TRANSFORMER]: {
  allowedInputs: [NodeType.PROMPT_INPUT],
  allowedOutputs: [NodeType.IMAGE_GENERATOR, NodeType.VIDEO_GENERATOR],
  minInputs: 1,
  maxInputs: 1,
  description: '将输入文本转换为大写'
}
```

### 3. UI Registration & Helpers

```typescript
// components/SidebarDock.tsx - Add to array
[NodeType.TEXT_TRANSFORMER, ...]

// utils/nodeHelpers.ts
getNodeNameCN: return '文本转换器';
getNodeInfo: { description: '将文本转换为大写', inputs: '创意描述', outputs: '文字生图、文生视频' }
getNodeIcon: Type
getNodeColor: '#3b82f6'
```

### 4. Rendering

```typescript
// components/nodes/MediaContent.tsx
if (node.type === NodeType.TEXT_TRANSFORMER) {
  return (
    <div className="w-full h-full p-4 flex flex-col gap-3">
      {node.data.transformedText ? (
        <div className="bg-black/20 rounded-lg p-3">
          <pre className="text-sm text-green-300">{node.data.transformedText}</pre>
        </div>
      ) : (
        <div className="text-xs text-slate-500 text-center">
          Connect a Prompt Input node and click Generate
        </div>
      )}
    </div>
  );
}

// components/nodes/BottomPanel.tsx
if (node.type === NodeType.TEXT_TRANSFORMER) {
  return (
    <div className="absolute top-full left-1/2 -translate-x-1/2 w-[98%] pt-2">
      <button
        onClick={handleActionClick}
        disabled={isWorking}
        className="px-4 py-2 bg-blue-500 rounded-lg text-white"
      >
        {isWorking ? 'Transforming...' : 'Transform to Uppercase'}
      </button>
    </div>
  );
}
```

### 5. Action Handler

```typescript
// handlers/useNodeActions.ts
if (node.type === NodeType.TEXT_TRANSFORMER) {
  // Get input text
  const inputNode = nodesRef.current.find(n => node.inputs.includes(n.id));
  const inputText = inputNode?.data.prompt || '';
  
  if (!inputText) {
    throw new Error('No input text found');
  }
  
  // Transform (simple example - no async needed)
  const transformed = inputText.toUpperCase();
  
  // Update node
  handleNodeUpdate(id, { transformedText: transformed });
  setNodes(p => p.map(n => n.id === id ? { ...n, status: NodeStatus.SUCCESS } : n));
  return;
}
```

**Sources**: All code snippets are examples based on patterns from [types.ts](), [utils/nodeValidation.ts](), [utils/nodeHelpers.ts](), [components/nodes/MediaContent.tsx](), [components/nodes/BottomPanel.tsx](), [handlers/useNodeActions.ts]()

---

## Advanced Patterns

### Multi-Stage Nodes with State Progression

Some nodes like `STORYBOARD_VIDEO_GENERATOR` have multiple execution stages tracked via a status field:

```typescript
// In types.ts - StoryboardVideoGeneratorData interface
status: 'idle' | 'selecting' | 'prompting' | 'generating' | 'completed';

// In service class
async execute(node, context) {
  switch (data.status) {
    case 'idle': return await this.fetchShots(node, context);
    case 'selecting': return await this.generatePrompt(node, context);
    case 'prompting': return await this.generateVideo(node, context);
    default: return this.createSuccessResult();
  }
}
```

### Creating Child Nodes

Nodes can spawn child result nodes (pattern used by `SORA_VIDEO_GENERATOR` and `STORYBOARD_VIDEO_GENERATOR`):

```typescript
// Create child node
const childNode: AppNode = {
  id: `node_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
  type: NodeType.YOUR_CHILD_NODE,
  x: parentNode.x + 300,
  y: parentNode.y,
  data: { /* child data */ },
  title: 'Result #1',
  status: NodeStatus.SUCCESS,
  inputs: [parentNode.id]
};

// Add to canvas
context.nodes.push(childNode);

// Track child IDs in parent
handleNodeUpdate(parentNode.id, {
  childNodeIds: [...(parentNode.data.childNodeIds || []), childNode.id]
});
```

### Progress Tracking

For long-running operations, update progress in real-time:

```typescript
// In action handler
const result = await generateVideoFromStoryboard(
  platform,
  model,
  prompt,
  imageUrl,
  config,
  apiKey,
  {
    onProgress: (message, progress) => {
      handleNodeUpdate(node.id, {
        progress: progress,        // 0-100
        statusMessage: message     // "Processing frame 3/10..."
      });
    }
  }
);
```

**Sources**: [services/nodes/storyboardVideoGenerator.service.ts:42-67](), [services/nodes/storyboardVideoGenerator.service.ts:302-354](), [services/videoGenerationService.ts]() (implied)

---

## Testing Your Node

### Manual Testing Checklist

1. **Canvas Integration**
   - [ ] Node appears in sidebar
   - [ ] Can be added to canvas
   - [ ] Displays correct title and icon
   - [ ] Can be dragged and repositioned
   - [ ] Can be resized (if applicable)

2. **Connection Validation**
   - [ ] Only allowed upstream nodes can connect
   - [ ] Only allowed downstream nodes accept connection
   - [ ] Min/max input limits enforced
   - [ ] Circular dependency prevented
   - [ ] Duplicate connections prevented

3. **Rendering**
   - [ ] Media content renders correctly
   - [ ] Bottom panel shows/hides on hover
   - [ ] Status indicators work (IDLE/WORKING/SUCCESS/ERROR)
   - [ ] Data persists after reload
   - [ ] UI updates when data changes

4. **Execution**
   - [ ] Action button triggers correctly
   - [ ] Node goes to WORKING state
   - [ ] Errors display properly
   - [ ] Success updates data correctly
   - [ ] Downstream nodes receive updated data

5. **Edge Cases**
   - [ ] Works with no upstream nodes (if minInputs=0)
   - [ ] Works with max upstream nodes
   - [ ] Handles missing data gracefully
   - [ ] Recovers from API errors
   - [ ] Properly cleans up resources

### Debug Tools

Use the built-in debug panel to inspect node state:

```typescript
// Enable debug panel
onToggleDebug()  // In SidebarDock

// Access debug info
console.log('Node state:', node);
console.log('Upstream nodes:', node.inputs.map(id => nodesRef.current.find(n => n.id === id)));
console.log('Node query:', nodeQuery?.getNode(node.id));
```

**Sources**: [components/SidebarDock.tsx:341]() (debug panel reference)

---

## Common Pitfalls

### 1. Forgetting to Update CRITICAL_DATA_KEYS

If your node's data fields don't trigger re-renders, add them to `CRITICAL_DATA_KEYS`:

```typescript
// In components/nodes/index.tsx (lines 68-89)
const CRITICAL_DATA_KEYS: readonly string[] = [
  'prompt', 'model', 'aspectRatio',
  'yourCustomField',  // Add your fields here
  // ...
];
```

### 2. Validation Rules Mismatch

Ensure validation rules match actual functionality:
- If node generates child nodes, child type must be in `allowedOutputs`
- If node uses data from upstream, upstream type must be in `allowedInputs`
- `minInputs` should reflect actual requirements in `canExecuteNode()`

### 3. Missing Status Updates

Always update node status during execution:
```typescript
setNodes(p => p.map(n => n.id === id ? { ...n, status: NodeStatus.WORKING } : n));  // Start
setNodes(p => p.map(n => n.id === id ? { ...n, status: NodeStatus.SUCCESS } : n)); // Success
setNodes(p => p.map(n => n.id === id ? { ...n, status: NodeStatus.ERROR, data: {...n.data, error} } : n)); // Error
```

### 4. Not Handling Async Errors

Wrap async operations in try-catch:
```typescript
try {
  const result = await yourAsyncFunction();
  handleNodeUpdate(id, { result });
  setNodes(p => p.map(n => n.id === id ? { ...n, status: NodeStatus.SUCCESS } : n));
} catch (error: any) {
  const errMsg = error?.message || String(error);
  setNodes(p => p.map(n => n.id === id ? { ...n, status: NodeStatus.ERROR, data: {...n.data, error: errMsg} } : n));
}
```

**Sources**: [components/nodes/index.tsx:68-89](), [handlers/useNodeActions.ts:189-end]()

---

# Page: Adding New AI Providers

# Adding New AI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StoryboardVideoNode.tsx
- pnpm-lock.yaml
- server/index.js
- server/model-config.json
- server/public/index.html
- services/geminiService.ts
- services/soraProviders/index.ts
- services/soraProviders/sutuProvider.ts
- services/soraProviders/types.ts
- services/soraProviders/yunwuProvider.ts
- services/soraService.ts
- services/videoProviders/lumaProvider.ts
- vite.config.ts

</details>



This guide provides a comprehensive walkthrough for developers who want to extend the AIYOU platform by integrating new AI service providers. The platform uses a provider abstraction pattern that allows flexible integration of multiple AI services for video generation, text generation, and image generation.

For information about using existing providers, see [Video Provider Configuration](#7.2). For details about the LLM configuration system, see [LLM Provider Configuration](#7.1).

**Scope**: This document covers the technical implementation details for creating new provider adapters, including interface implementation, backend proxy setup, configuration schemas, and registration procedures. It applies to three provider types: Sora providers (dedicated video generation), Video providers (general video platforms), and LLM providers (text/image generation).

---

## Provider Architecture Overview

### Provider Pattern Design

AIYOU uses a **provider abstraction pattern** to decouple the core application logic from specific AI service APIs. Each provider type implements a common interface, enabling the system to swap between different services without modifying business logic.

**Provider Type Hierarchy**:

```mermaid
graph TB
    subgraph "Provider Types"
        SoraProvider["SoraProvider Interface<br/>(services/soraProviders/types.ts)"]
        VideoProvider["VideoProvider Interface<br/>(services/videoProviders/types.ts)"]
        LLMProvider["LLM Provider Manager<br/>(services/llmProviders)"]
    end
    
    subgraph "Sora Implementations"
        SutuProvider["SutuProvider<br/>(sutuProvider.ts)"]
        YunwuProvider["YunwuProvider<br/>(yunwuProvider.ts)"]
        DayuapiProvider["DayuapiProvider<br/>(dayuapiProvider.ts)"]
        KieProvider["KieProvider<br/>(kieProvider.ts)"]
        YijiapiProvider["YijiapiProvider<br/>(yijiapiProvider.ts)"]
    end
    
    subgraph "Video Implementations"
        LumaVideoProvider["LumaVideoProvider<br/>(lumaProvider.ts)"]
        KlingProvider["KlingProvider"]
        VeoProvider["VeoProvider"]
    end
    
    subgraph "Core Services"
        SoraService["soraService.ts<br/>getProvider()"]
        VideoGenService["videoGenerationService.ts"]
        GeminiService["geminiService.ts<br/>llmProviderManager"]
    end
    
    subgraph "Backend Proxy"
        ExpressServer["Express Server<br/>(server/index.js)"]
        ProxyRoutes["/api/yunwu/*<br/>/api/sutu/*<br/>/api/kling/*"]
    end
    
    SoraProvider --> SutuProvider
    SoraProvider --> YunwuProvider
    SoraProvider --> DayuapiProvider
    SoraProvider --> KieProvider
    SoraProvider --> YijiapiProvider
    
    VideoProvider --> LumaVideoProvider
    
    SoraService --> SoraProvider
    VideoGenService --> VideoProvider
    GeminiService --> LLMProvider
    
    SutuProvider --> ProxyRoutes
    YunwuProvider --> ProxyRoutes
    LumaVideoProvider --> ProxyRoutes
    
    ProxyRoutes --> ExpressServer
```

**Sources**: [services/soraProviders/types.ts:1-115](), [services/soraProviders/index.ts:1-64](), [services/soraService.ts:1-315](), [server/index.js:1-706]()

---

### Data Flow Architecture

The following diagram illustrates how requests flow from the UI through providers to external APIs:

```mermaid
sequenceDiagram
    participant UI as "StoryboardVideoNode<br/>(UI Component)"
    participant Action as "nodeActions.ts<br/>(Action Handler)"
    participant Service as "soraService.ts<br/>submitSoraTask()"
    participant Registry as "soraProviders/index.ts<br/>getProvider()"
    participant Provider as "YunwuProvider<br/>(Provider Implementation)"
    participant Proxy as "Express Server<br/>localhost:3002"
    participant API as "External API<br/>(yunwu.ai)"
    
    UI->>Action: onAction('generate-video')
    Action->>Service: submitSoraTask(prompt, imageUrl, config)
    Service->>Service: getSoraProvider()<br/>from localStorage
    Service->>Registry: getProvider('yunwu')
    Registry-->>Service: yunwuProviderInstance
    Service->>Provider: submitTask(params, apiKey)
    Provider->>Provider: transformConfig(userConfig)
    Provider->>Proxy: POST /api/yunwu/create
    Proxy->>API: POST /v1/video/create
    API-->>Proxy: {id, status}
    Proxy-->>Provider: {id, status}
    Provider-->>Service: SoraSubmitResult
    Service-->>Action: {id, status, progress}
    Action->>UI: Update node.data
```

**Sources**: [components/StoryboardVideoNode.tsx:1-605](), [services/soraService.ts:39-85](), [services/soraProviders/index.ts:27-33](), [services/soraProviders/yunwuProvider.ts:54-132](), [server/index.js:493-625]()

---

## Implementing a Sora Provider

Sora providers are specialized for video generation services that support the Sora 2 API format. They handle task submission, polling, and result retrieval.

### Step 1: Define the Provider Class

Create a new file in `services/soraProviders/` implementing the `SoraProvider` interface:

**Interface Contract** ([services/soraProviders/types.ts:60-99]()):
```typescript
export interface SoraProvider {
  readonly name: SoraProviderType;
  readonly displayName: string;
  
  transformConfig(userConfig: Sora2UserConfig): ProviderSpecificConfig;
  submitTask(params: SoraSubmitParams, apiKey: string, context?: CallContext): Promise<SoraSubmitResult>;
  checkStatus(taskId: string, apiKey: string, onProgress?: (progress: number) => void, context?: CallContext): Promise<SoraVideoResult>;
}
```

**Example Implementation Pattern** (based on [services/soraProviders/yunwuProvider.ts:19-245]()):

```typescript
// services/soraProviders/myNewProvider.ts
import {
  SoraProvider,
  SoraSubmitParams,
  SoraSubmitResult,
  SoraVideoResult,
  Sora2UserConfig,
  ProviderSpecificConfig,
  CallContext,
  SoraAPIError
} from './types';
import { logAPICall } from '../apiLogger';
import { getSoraModelName } from '../soraModelConfig';

export class MyNewProvider implements SoraProvider {
  readonly name = 'mynew' as const;  // Must be unique
  readonly displayName = 'MyNew API';
  
  transformConfig(userConfig: Sora2UserConfig): ProviderSpecificConfig {
    // Transform user config to provider-specific format
    // Example: map aspect_ratio, duration, hd fields
    return {
      aspect_ratio: userConfig.aspect_ratio,
      duration: parseInt(userConfig.duration),
      quality: userConfig.hd ? 'high' : 'standard'
    };
  }
  
  async submitTask(params: SoraSubmitParams, apiKey: string, context?: CallContext): Promise<SoraSubmitResult> {
    const config = this.transformConfig(params.config);
    
    return logAPICall(
      'myNewSubmitTask',
      async () => {
        const response = await fetch('http://localhost:3002/api/mynew/create', {
          method: 'POST',
          headers: {
            'X-API-Key': apiKey,
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            prompt: params.prompt,
            image_url: params.referenceImageUrl,
            ...config
          })
        });
        
        if (!response.ok) {
          throw new SoraAPIError(this.name, response.status, 'Submit failed', {});
        }
        
        const result = await response.json();
        
        return {
          id: result.task_id,
          status: 'queued',
          progress: 0,
          createdAt: Date.now()
        };
      },
      { /* metadata */ },
      { ...context, platform: this.displayName }
    );
  }
  
  async checkStatus(taskId: string, apiKey: string, onProgress?: (progress: number) => void, context?: CallContext): Promise<SoraVideoResult> {
    // Implement status checking logic
  }
}
```

**Sources**: [services/soraProviders/types.ts:60-99](), [services/soraProviders/yunwuProvider.ts:19-245](), [services/soraProviders/sutuProvider.ts:22-254]()

---

### Step 2: Implement Status Polling

The `checkStatus` method must map provider-specific status codes to the standard format:

**Standard Status Values** ([services/soraProviders/types.ts:33-43]()):
- `'queued'` - Task is waiting to be processed
- `'processing'` - Task is actively generating
- `'completed'` - Task finished successfully
- `'error'` / `'failed'` - Task failed

**Status Mapping Example** (from [services/soraProviders/sutuProvider.ts:161-252]()):

```typescript
async checkStatus(taskId: string, apiKey: string, onProgress?: (progress: number) => void, context?: CallContext): Promise<SoraVideoResult> {
  return logAPICall('myNewCheckStatus', async () => {
    const response = await fetch(`http://localhost:3002/api/mynew/query?id=${taskId}`, {
      method: 'GET',
      headers: { 'X-API-Key': apiKey }
    });
    
    const result = await response.json();
    
    // Map provider statuses to standard statuses
    const statusMap = {
      'pending': 'queued',
      'in_progress': 'processing',
      'completed': 'completed',
      'failed': 'error'
    };
    
    const status = statusMap[result.status] || 'processing';
    
    // Calculate progress (0-100)
    let progress = result.progress_percent || 0;
    if (status === 'completed') progress = 100;
    
    if (onProgress) onProgress(progress);
    
    return {
      taskId,
      status,
      progress,
      videoUrl: result.video_url,
      duration: result.duration,
      quality: 'standard',
      isCompliant: status !== 'error',
      violationReason: result.error_message,
      _rawData: result  // For debugging
    };
  }, { taskId }, { ...context, platform: this.displayName, logType: 'polling' });
}
```

**Key Points**:
1. Always call `onProgress()` callback to update UI
2. Set `progress: 100` when `status === 'completed'`
3. Return `videoUrl` only when actually available
4. Include `_rawData` for debugging API response format issues

**Sources**: [services/soraProviders/sutuProvider.ts:161-252](), [services/soraProviders/yunwuProvider.ts:137-244]()

---

### Step 3: Register the Provider

Add your provider to the registry in [services/soraProviders/index.ts:1-64]():

```typescript
// services/soraProviders/index.ts
import { MyNewProvider } from './myNewProvider';

// Add to SoraProviderType union
export type SoraProviderType = 'sutu' | 'yunwu' | 'dayuapi' | 'kie' | 'yijiapi' | 'mynew';

// Register instance
const providers: Record<SoraProviderType, SoraProvider> = {
  sutu: new SutuProvider(),
  yunwu: new YunwuProvider(),
  dayuapi: new DayuapiProvider(),
  kie: new KieProvider(),
  yijiapi: new YijiapiProvider(),
  mynew: new MyNewProvider(),  // Add your provider
};
```

**Export the provider class**:
```typescript
export { MyNewProvider } from './myNewProvider';
```

**Sources**: [services/soraProviders/index.ts:1-64](), [services/soraProviders/types.ts:6-6]()

---

### Step 4: Add Backend Proxy Routes

Create proxy endpoints in [server/index.js:1-706]() to handle CORS and API key management:

```javascript
// server/index.js

/**
 * MyNew API Proxy - Submit Task
 * POST /api/mynew/create
 */
app.post('/api/mynew/create', async (req, res) => {
  const startTime = Date.now();
  const logId = `mynew-submit-${Date.now()}`;
  
  try {
    const apiKey = req.headers['x-api-key'];
    if (!apiKey) {
      return res.status(401).json({
        success: false,
        error: 'Missing API Key in X-API-Key header'
      });
    }
    
    const { prompt, image_url, aspect_ratio, duration, quality } = req.body;
    
    const response = await fetch('https://api.mynewprovider.com/v1/create', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ prompt, image_url, aspect_ratio, duration, quality })
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      return res.status(response.status).json({
        success: false,
        error: data.message || 'API request failed',
        details: data
      });
    }
    
    res.json(data);
    
  } catch (error) {
    console.error('[MyNew API] Submit failed:', error);
    res.status(500).json({
      success: false,
      error: error.message || 'Proxy request failed'
    });
  }
});

/**
 * MyNew API Proxy - Query Status
 * GET /api/mynew/query
 */
app.get('/api/mynew/query', async (req, res) => {
  try {
    const taskId = req.query.id;
    const apiKey = req.headers['x-api-key'];
    
    if (!taskId || !apiKey) {
      return res.status(400).json({
        success: false,
        error: 'Missing task ID or API Key'
      });
    }
    
    const response = await fetch(`https://api.mynewprovider.com/v1/query?id=${taskId}`, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${apiKey}`
      }
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      return res.status(response.status).json({
        success: false,
        error: data.message || 'Query failed',
        details: data
      });
    }
    
    res.json(data);
    
  } catch (error) {
    console.error('[MyNew API] Query failed:', error);
    res.status(500).json({
      success: false,
      error: error.message || 'Query failed'
    });
  }
});
```

**Why Backend Proxy?**
1. **CORS Handling**: External APIs often don't allow browser requests
2. **API Key Security**: Keys are sent from server, not exposed in client code
3. **Request Logging**: Centralized logging for debugging
4. **Error Transformation**: Standardize error formats

**Sources**: [server/index.js:493-625](), [server/index.js:627-704]()

---

### Step 5: Add Configuration UI

Update the provider selection in `soraConfigService.ts` and settings panel:

**Add to Provider List**:
```typescript
// services/soraConfigService.ts
export type SoraProviderName = 'sutu' | 'yunwu' | 'dayuapi' | 'kie' | 'yijiapi' | 'mynew';

export const SORA_PROVIDER_DISPLAY_NAMES: Record<SoraProviderName, string> = {
  sutu: '速创 API',
  yunwu: '云雾 API',
  dayuapi: '大鱼API',
  kie: 'Kie API',
  yijiapi: '易简API',
  mynew: 'MyNew API',  // Add display name
};
```

**Add Configuration Schema**:
```typescript
// Store API key
localStorage.setItem('SORA_API_KEY_MYNEW', apiKey);

// Get API key
export function getProviderApiKey(): string | null {
  const provider = getSoraProvider();
  const key = `SORA_API_KEY_${provider.toUpperCase()}`;
  return localStorage.getItem(key);
}
```

**Sources**: Configuration patterns from [services/soraConfigService.ts]() (referenced but not shown in files)

---

## Implementing a Video Provider

Video providers are for general video generation platforms (Luma, Kling, Runway, etc.) that may not use the Sora API format.

### Video Provider Interface

**Interface Definition** (from [services/videoProviders/lumaProvider.ts:7-61]()):

```typescript
export interface VideoProvider {
  readonly name: string;
  readonly displayName: string;
  readonly supportedFeatures: {
    textToVideo: boolean;
    imageToVideo: boolean;
    maxDuration: number;
    supportedRatios: readonly string[];
  };
  
  transformConfig(userConfig: VideoModelConfig): any;
  submitTask(params: VideoSubmitParams, apiKey: string, context?: VideoProviderContext): Promise<VideoSubmitResult>;
  checkStatus(taskId: string, apiKey: string, onProgress?: (progress: number) => void, context?: VideoProviderContext): Promise<VideoGenerationResult>;
}
```

### Example: Luma Provider Stub

**Current Implementation** ([services/videoProviders/lumaProvider.ts:16-62]()):

```typescript
export class LumaVideoProvider implements VideoProvider {
  readonly name = 'luma' as const;
  readonly displayName = 'Luma Dream Machine';
  
  readonly supportedFeatures = {
    textToVideo: true,
    imageToVideo: true,
    maxDuration: 5,
    supportedRatios: ['16:9'] as const,
  };
  
  transformConfig(userConfig: VideoModelConfig) {
    return {
      aspect_ratio: userConfig.aspect_ratio,
      duration: parseInt(userConfig.duration),
    };
  }
  
  async submitTask(params: VideoSubmitParams, apiKey: string, context?: VideoProviderContext): Promise<VideoSubmitResult> {
    // TODO: Implement Luma API call
    throw new VideoProviderError(this.name, 501, 'Luma adapter not implemented', {});
  }
  
  async checkStatus(taskId: string, apiKey: string, onProgress?: (progress: number) => void, context?: VideoProviderContext): Promise<VideoGenerationResult> {
    // TODO: Implement Luma API query
    throw new VideoProviderError(this.name, 501, 'Luma adapter not implemented', {});
  }
}
```

**To Complete Implementation**:
1. Replace `throw` statements with actual API calls
2. Add backend proxy routes for Luma API
3. Map Luma-specific response format to `VideoGenerationResult`
4. Register in video provider registry

**Sources**: [services/videoProviders/lumaProvider.ts:1-63]()

---

## Implementing an LLM Provider

LLM providers handle text generation, image generation, and multimodal tasks (used by Gemini service).

### LLM Provider Manager Pattern

The system uses `llmProviderManager` ([services/geminiService.ts:13-13](), [services/geminiService.ts:28-30]()) to abstract different LLM APIs:

```typescript
// services/geminiService.ts
import { llmProviderManager } from "./llmProviders";

export const getClient = () => {
  return llmProviderManager.getCurrentProvider().getClient();
};

// Check if current provider is Gemini (for advanced features)
const requireGeminiProvider = (featureName: string): void => {
  const currentProvider = llmProviderManager.getCurrentProviderType();
  if (currentProvider !== 'gemini') {
    throw new Error(
      `"${featureName}" requires Gemini Official API.\n\n` +
      `Current provider: ${llmProviderManager.getCurrentProvider().getName()}\n\n` +
      `Please switch to Gemini API (Google Official) to use this feature.`
    );
  }
};
```

### Provider Requirements

**Minimum Interface** (inferred from usage):
- `getClient()` - Returns client instance compatible with Gemini SDK
- `getName()` - Returns display name
- `generateImages(prompt, model, inputImages, options)` - Image generation
- `generateContent(params)` - Text/multimodal generation

**Feature Compatibility**:
- **Basic**: Text generation, simple image generation
- **Advanced** (Gemini-only): Video analysis ([services/geminiService.ts:1086-1125]()), video generation ([services/geminiService.ts:952-1083]()), multimodal with function calling

### Example: Adding OpenAI Provider

```typescript
// services/llmProviders/openaiProvider.ts
import OpenAI from 'openai';

export class OpenAIProvider {
  private client: OpenAI;
  
  constructor(apiKey: string) {
    this.client = new OpenAI({ apiKey, dangerouslyAllowBrowser: true });
  }
  
  getName() {
    return 'OpenAI';
  }
  
  getClient() {
    return this.client;  // Must have compatible interface
  }
  
  async generateImages(prompt: string, model: string, inputImages: string[] = [], options: any = {}) {
    // Translate to OpenAI DALL-E API
    const response = await this.client.images.generate({
      model: 'dall-e-3',
      prompt,
      n: options.count || 1,
      size: options.resolution || '1024x1024'
    });
    
    return response.data.map(img => img.url || '');
  }
  
  async generateContent(params: any) {
    // Translate to OpenAI Chat Completions API
    const messages = this.convertToOpenAIMessages(params.contents);
    
    const response = await this.client.chat.completions.create({
      model: params.model || 'gpt-4',
      messages,
    });
    
    return {
      text: response.choices[0]?.message?.content || ''
    };
  }
  
  private convertToOpenAIMessages(geminiContents: any): any[] {
    // Convert Gemini format to OpenAI format
    // This is critical for compatibility
  }
}
```

**Register in Manager**:
```typescript
// services/llmProviders/index.ts
import { OpenAIProvider } from './openaiProvider';

class LLMProviderManager {
  private providers = new Map();
  private currentProviderType: 'gemini' | 'yunwu' | 'custom' | 'openai' = 'gemini';
  
  initialize() {
    // Register providers
    this.providers.set('openai', new OpenAIProvider(apiKey));
  }
  
  getCurrentProvider() {
    return this.providers.get(this.currentProviderType);
  }
}
```

**Sources**: [services/geminiService.ts:13-13](), [services/geminiService.ts:28-42](), [services/geminiService.ts:929-950]()

---

## Configuration Management

### Model Configuration Schema

The platform uses a centralized JSON configuration for all video platforms and models ([server/model-config.json:1-291]()):

```mermaid
graph TB
    ConfigJSON["model-config.json<br/>(Backend)"]
    
    subgraph "Configuration Structure"
        Platform["Platform Object<br/>{id, code, name, baseUrl}"]
        Model["Model Object<br/>{id, code, name, subModels[]}"]
        SubModel["SubModel Object<br/>{id, code, name, enabled}"]
    end
    
    subgraph "Frontend Access"
        ModelConfig["modelConfig.ts<br/>getUserDefaultModel()"]
        ModelConfigLoader["modelConfigLoader.ts<br/>loadPlatforms()"]
        ModelConfigPanel["ModelConfigPanel.tsx<br/>(UI)"]
    end
    
    subgraph "APIs"
        AdminAPI["/api/admin/config<br/>(GET/PUT)"]
        ModelsAPI["/api/admin/platforms<br/>/api/admin/models"]
    end
    
    ConfigJSON --> AdminAPI
    AdminAPI --> ModelConfigLoader
    ModelConfigLoader --> ModelConfig
    ModelConfigPanel --> AdminAPI
    
    Platform --> Model
    Model --> SubModel
```

### Adding Provider to Configuration

**Add Platform Entry** ([server/model-config.json:1-291]()):

```json
{
  "platforms": [
    {
      "id": "mynew-platform",
      "code": "mynewapi",
      "name": "MyNew API",
      "description": "MyNew AI video generation platform",
      "enabled": true,
      "baseUrl": "https://api.mynewprovider.com",
      "apiKeyRequired": true,
      "models": [
        {
          "id": "mynew-video-model",
          "platformId": "mynew-platform",
          "code": "mynew-video",
          "name": "MyNew Video",
          "description": "Standard video generation model",
          "enabled": true,
          "useUnifiedEndpoint": true,
          "checkEndpoint": "/mynew/status",
          "subModels": [
            {
              "id": "mynew-fast",
              "modelId": "mynew-video-model",
              "code": "mynew-fast",
              "name": "MyNew Fast",
              "description": "Fast generation mode",
              "enabled": true,
              "default": true
            },
            {
              "id": "mynew-pro",
              "modelId": "mynew-video-model",
              "code": "mynew-pro",
              "name": "MyNew Pro",
              "description": "High quality mode",
              "enabled": true
            }
          ],
          "defaultSubModel": "mynew-fast",
          "supportsImageRef": true,
          "maxDuration": 10,
          "maxPromptLength": 500
        }
      ]
    }
  ]
}
```

**Configuration Fields**:
- `useUnifiedEndpoint`: If `true`, uses `/api/unified/create`, otherwise uses model-specific endpoint
- `supportsImageRef`: Whether model accepts reference images
- `maxDuration`: Maximum video length in seconds
- `apiKeyRequired`: Whether API key is needed

**Sources**: [server/model-config.json:1-291]()

---

## Testing and Debugging

### Testing Checklist

**Provider Implementation**:
- [ ] `transformConfig()` correctly maps all user config fields
- [ ] `submitTask()` returns valid `SoraSubmitResult` with `id`
- [ ] `checkStatus()` correctly maps all provider status codes
- [ ] Progress callback is called during polling
- [ ] Error states return proper `SoraAPIError` or `VideoProviderError`
- [ ] `_rawData` is included in responses for debugging

**Backend Proxy**:
- [ ] `/api/{provider}/create` endpoint handles POST requests
- [ ] `/api/{provider}/query` endpoint handles GET requests
- [ ] API keys are extracted from `X-API-Key` header
- [ ] CORS headers are set correctly
- [ ] Error responses include detailed error messages
- [ ] Requests are logged with `console.log()` for debugging

**Configuration**:
- [ ] Provider added to `model-config.json`
- [ ] API key storage key follows pattern `SORA_API_KEY_{PROVIDER}`
- [ ] Provider appears in UI selection dropdown
- [ ] Model/submodel hierarchy displays correctly

**Integration**:
- [ ] Provider registered in `services/soraProviders/index.ts`
- [ ] Node actions can submit tasks to provider
- [ ] Polling updates node progress correctly
- [ ] Video URL displays in child node after completion
- [ ] Error messages show in UI

### Debug API Calls

The platform includes API logging ([services/apiLogger.ts]() - referenced in code):

```typescript
// All API calls are automatically logged
return logAPICall(
  'myNewSubmitTask',
  async () => { /* API logic */ },
  { prompt: prompt.substring(0, 100), hasImage: !!imageUrl },  // Request metadata
  { nodeId: 'abc123', nodeType: 'SORA_VIDEO_GENERATOR' }       // Context
);
```

**Logs appear in**:
- Browser console (development)
- Backend logs: `server/logs/api-calls.log`
- Debug panel in UI (if implemented)

### Common Issues

**Issue**: `checkStatus()` returns undefined status

**Solution**: Check status mapping. Provider may use different status codes than expected. Add debug logging:
```typescript
console.log('[MyNew] Raw API response:', JSON.stringify(result, null, 2));
```

**Issue**: Progress never reaches 100%

**Solution**: Ensure you set `progress: 100` when `status === 'completed'`, not just when API returns progress value.

**Issue**: Video URL not showing

**Solution**: Check that `videoUrl` field in `SoraVideoResult` matches the API response structure. Use `_rawData` to inspect actual response.

**Issue**: CORS errors in browser

**Solution**: Ensure all API calls go through backend proxy (`http://localhost:3002/api/{provider}/*`), not directly to external API.

**Sources**: API logging pattern from [services/soraProviders/yunwuProvider.ts:75-131](), [services/soraProviders/sutuProvider.ts:93-155]()

---

## Build Configuration

### Vite Code Splitting

Ensure provider code is included in appropriate chunks ([vite.config.ts:1-78]()):

```typescript
// vite.config.ts
export default defineConfig({
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          // Sora providers
          if (id.includes('/services/soraProviders/') || 
              id.includes('/services/soraService') || 
              id.includes('/services/soraConfigService')) {
            return 'services-sora';
          }
          
          // Video providers
          if (id.includes('/services/videoPlatforms/') || 
              id.includes('/services/videoGenerationService')) {
            return 'services-video-platforms';
          }
        }
      }
    }
  }
});
```

This ensures provider code is lazy-loaded only when needed, reducing initial bundle size.

**Sources**: [vite.config.ts:32-67]()

---

## Summary

### Provider Implementation Steps

1. **Create Provider Class**
   - Implement interface (`SoraProvider`, `VideoProvider`, or LLM provider pattern)
   - Define `name`, `displayName`, and configuration transform logic
   - Implement `submitTask()` and `checkStatus()` methods

2. **Add Backend Proxy**
   - Create `/api/{provider}/create` and `/api/{provider}/query` endpoints
   - Handle API key authentication via `X-API-Key` header
   - Map external API responses to standard format

3. **Register Provider**
   - Add to provider registry (`soraProviders/index.ts` or equivalent)
   - Add type to `SoraProviderType` union
   - Export provider class

4. **Configure UI**
   - Add to `model-config.json` with platform/model/submodel hierarchy
   - Add API key storage pattern
   - Add to provider selection UI

5. **Test Integration**
   - Test task submission and polling
   - Verify status mapping and progress updates
   - Ensure error handling works correctly
   - Test with actual API credentials

### File Checklist

| File | Purpose |
|------|---------|
| `services/soraProviders/myNewProvider.ts` | Provider implementation |
| `services/soraProviders/index.ts` | Provider registration |
| `services/soraProviders/types.ts` | Add provider type to union |
| `server/index.js` | Backend proxy routes |
| `server/model-config.json` | Configuration schema |
| `vite.config.ts` | Build configuration (if needed) |

**Sources**: Summary based on patterns from [services/soraProviders/yunwuProvider.ts:1-246](), [services/soraProviders/sutuProvider.ts:1-255](), [services/soraProviders/index.ts:1-64](), [server/index.js:493-704](), [server/model-config.json:1-291]()