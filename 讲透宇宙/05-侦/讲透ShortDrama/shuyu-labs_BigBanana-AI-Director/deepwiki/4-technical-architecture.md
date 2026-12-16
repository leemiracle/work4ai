<!-- source: DeepWiki mcp.deepwiki.com · repo shuyu-labs/BigBanana-AI-Director · page 4 Technical Architecture · fetched 2026-11-12 -->

# Technical Architecture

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



## Purpose and Scope

This document provides a comprehensive technical overview of the BigBanana AI Director system architecture, aimed at developers and technical users who need to understand how the codebase is structured and how its components interact.

This page covers the **foundational technical architecture**: the React application structure, service layer design, state management patterns, persistence mechanisms, and external API integrations. For specific feature implementations, see:
- Four-phase workflow mechanics: [The Four-Phase Workflow](#2.1)
- Data structures and relationships: [Data Model](#2.2)
- Service APIs: [API Reference](#8)
- Component implementation details: [Component Architecture](#7.1)

---

## Technology Stack

BigBanana AI Director is a **client-side React application** with no backend server. All application logic runs in the browser, with data persisted locally.

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Frontend Framework** | React 19 | UI rendering and component management |
| **Styling** | Tailwind CSS | Utility-first styling with Sony Industrial Design aesthetic |
| **State Management** | React State (useState) | Single source of truth in `App.tsx` |
| **Client Storage** | IndexedDB | Project data, assets (images/videos as base64) |
| **Configuration Storage** | localStorage | API keys, model preferences, user settings |
| **Build Tool** | Vite | Fast development server and production builds |
| **Type System** | TypeScript | Type safety across the codebase |
| **AI Integration** | REST APIs | OpenAI-compatible endpoints for multiple providers |

**Sources:** [README.md:81-88]()

---

## Application Layer Architecture

### React Component Hierarchy

The application follows a hierarchical component structure with `App.tsx` as the root orchestrator.

**Root Application Structure Diagram**

```mermaid
graph TB
    App["App.tsx<br/>(Root Orchestrator)"]
    Dashboard["Dashboard.tsx<br/>(Project Management)"]
    Sidebar["Sidebar.tsx<br/>(Navigation)"]
    
    subgraph "Stage Components"
        StageScript["StageScript.tsx<br/>(Phase 01)"]
        StageAssets["StageAssets.tsx<br/>(Phase 02)"]
        StageDirector["StageDirector.tsx<br/>(Phase 03)"]
        StageExport["StageExport.tsx<br/>(Phase 04)"]
        StagePrompts["StagePrompts.tsx<br/>(Advanced)"]
    end
    
    subgraph "Modal Components"
        Onboarding["Onboarding.tsx<br/>(First-time Guide)"]
        ModelConfig["ModelConfigModal.tsx<br/>(AI Configuration)"]
    end
    
    App --> Dashboard
    App --> Sidebar
    App --> StageScript
    App --> StageAssets
    App --> StageDirector
    App --> StageExport
    App --> StagePrompts
    App --> Onboarding
    App --> ModelConfig
    
    Dashboard -.navigates to.-> App
```

**Sources:** [App.tsx:1-17]()

### App.tsx Responsibilities

The `App` component serves as the central orchestrator with the following responsibilities:

| Responsibility | Implementation | Lines |
|----------------|----------------|-------|
| **State Management** | Maintains `ProjectState` as single source of truth | [App.tsx:19]() |
| **Routing** | Conditionally renders stage components based on `project.stage` | [App.tsx:216-232]() |
| **Auto-Save** | Debounced persistence to IndexedDB (1s delay) | [App.tsx:148-168]() |
| **API Key Management** | Loads from localStorage, provides to services | [App.tsx:46-56]() |
| **Error Handling** | Global error listeners for API key issues | [App.tsx:96-126]() |
| **Render Log Callback** | Collects AI operation logs into ProjectState | [App.tsx:129-145]() |
| **Mobile Detection** | Shows warning screen on mobile devices | [App.tsx:33-43](), [App.tsx:235-257]() |

**Key State Variables:**

```typescript
const [project, setProject] = useState<ProjectState | null>(null);
const [apiKey, setApiKey] = useState<string>('');
const [saveStatus, setSaveStatus] = useState<'saved' | 'saving' | 'unsaved'>('saved');
const [showOnboarding, setShowOnboarding] = useState(false);
const [showModelConfig, setShowModelConfig] = useState(false);
```

**Sources:** [App.tsx:18-26]()

### Navigation and Stage Routing

Navigation is managed through the `Sidebar` component, which provides stage-switching functionality.

**Navigation Flow Diagram**

```mermaid
graph LR
    User["User Click"]
    Sidebar["Sidebar.tsx<br/>setStage()"]
    App["App.tsx<br/>updateProject()"]
    ProjectState["ProjectState.stage"]
    RenderStage["renderStage()"]
    StageComponent["Stage Component"]
    
    User --> Sidebar
    Sidebar --> App
    App --> ProjectState
    ProjectState --> RenderStage
    RenderStage --> StageComponent
```

The `Sidebar` defines five navigation items:

```typescript
const navItems = [
  { id: 'script', label: '剧本与故事', icon: FileText, sub: 'Phase 01' },
  { id: 'assets', label: '角色与场景', icon: Users, sub: 'Phase 02' },
  { id: 'director', label: '导演工作台', icon: Clapperboard, sub: 'Phase 03' },
  { id: 'export', label: '成片与导出', icon: Film, sub: 'Phase 04' },
  { id: 'prompts', label: '提示词管理', icon: ListTree, sub: 'Advanced' },
];
```

**Sources:** [components/Sidebar.tsx:15-21](), [App.tsx:200-202](), [App.tsx:216-232]()

---

## Service Layer Architecture

The service layer provides abstraction between UI components and external systems (AI APIs, storage). Services are implemented as **JavaScript modules** that export functions.

**Service Layer Overview Diagram**

```mermaid
graph TB
    subgraph "UI Components"
        StageComponents["Stage Components<br/>(Script/Assets/Director)"]
    end
    
    subgraph "Service Layer"
        geminiService["geminiService.ts<br/>(AI Orchestrator)"]
        modelRegistry["modelRegistry.ts<br/>(Model Config)"]
        storageService["storageService.ts<br/>(IndexedDB)"]
        assetLibraryService["assetLibraryService.ts<br/>(Asset Library)"]
        renderLogService["renderLogService.ts<br/>(Usage Tracking)"]
    end
    
    subgraph "External Systems"
        APIs["AI Provider APIs<br/>(OpenAI, Google, etc.)"]
        IndexedDB[("IndexedDB<br/>BigBananaDB")]
        LocalStorage[("localStorage<br/>Config")]
    end
    
    StageComponents --> geminiService
    StageComponents --> storageService
    StageComponents --> assetLibraryService
    
    geminiService --> modelRegistry
    geminiService --> renderLogService
    geminiService --> APIs
    
    modelRegistry --> LocalStorage
    storageService --> IndexedDB
    assetLibraryService --> IndexedDB
```

**Sources:** [README.md:81-88]()

### geminiService: AI Operations Orchestrator

`geminiService` is the central AI orchestration layer, providing unified interfaces for all AI operations across multiple providers.

**Service Structure:**

| Function Category | Functions | Purpose |
|-------------------|-----------|---------|
| **Configuration** | `setGlobalApiKey()` | Set fallback API key |
| **Text Operations** | `chatCompletion()`, `chatCompletionStream()` | Text generation |
| **Script Analysis** | `parseScriptToData()`, `generateShotList()` | Phase 01 AI operations |
| **Visual Prompts** | `generateVisualPrompts()` | Convert text to image prompts |
| **Image Generation** | `generateImage()` | Generate reference images |
| **Video Generation** | `generateVideo()` | Veo/Sora video generation |
| **Utility** | `checkApiKey()`, `resolveModel()` | Key resolution, model lookup |
| **Resilience** | `retryOperation()` | Exponential backoff retry logic |

**API Key Resolution Flow:**

```mermaid
graph TD
    Request["AI Request<br/>(type, modelId)"]
    CheckKey["checkApiKey()<br/>3-tier resolution"]
    
    Tier1{{"Model-specific<br/>API key?"}}
    Tier2{{"Provider-specific<br/>API key?"}}
    Tier3{{"Global API key?"}}
    
    ModelKey["Use model.apiKey"]
    ProviderKey["Use provider.apiKey"]
    GlobalKey["Use globalApiKey"]
    Error["throw ApiKeyError"]
    
    ResolveModel["resolveModel()<br/>Get model config"]
    BuildURL["Construct API URL<br/>baseUrl + endpoint"]
    MakeRequest["HTTP POST<br/>with auth header"]
    
    Request --> CheckKey
    CheckKey --> ResolveModel
    ResolveModel --> Tier1
    
    Tier1 -->|Yes| ModelKey
    Tier1 -->|No| Tier2
    Tier2 -->|Yes| ProviderKey
    Tier2 -->|No| Tier3
    Tier3 -->|Yes| GlobalKey
    Tier3 -->|No| Error
    
    ModelKey --> BuildURL
    ProviderKey --> BuildURL
    GlobalKey --> BuildURL
    BuildURL --> MakeRequest
```

**Retry Logic with Exponential Backoff:**

The `retryOperation()` function wraps all external API calls:

- **Max Retries:** 3 attempts
- **Retryable Errors:** 429 (rate limit), 5xx (server errors), network timeouts
- **Non-Retryable:** 400 (content safety), other 4xx
- **Backoff:** 2s → 4s → 8s between retries

**Sources:** Service architecture inferred from system diagrams and [App.tsx:14]() import statement

---

### modelRegistry: Configuration State

`modelRegistry` maintains AI model configurations and manages API key storage.

**Registry Data Structures:**

```mermaid
graph TB
    Registry["modelRegistry.ts"]
    
    subgraph "Configuration State"
        Providers["ModelProvider[]<br/>API endpoints"]
        Models["ModelDefinition[]<br/>Chat/Image/Video specs"]
        ActiveModels["activeModels<br/>Current selections"]
        GlobalKey["globalApiKey<br/>Fallback key"]
    end
    
    subgraph "Storage"
        LocalStorage[("localStorage<br/>Persisted config")]
    end
    
    Registry --> Providers
    Registry --> Models
    Registry --> ActiveModels
    Registry --> GlobalKey
    
    Providers -.saved to.-> LocalStorage
    Models -.saved to.-> LocalStorage
    ActiveModels -.saved to.-> LocalStorage
    GlobalKey -.saved to.-> LocalStorage
```

**Key Functions:**

| Function | Purpose |
|----------|---------|
| `getProviders()` | List all configured AI providers |
| `getModelsByType(type)` | Filter models by 'chat', 'image', or 'video' |
| `getActiveModel(type)` | Get currently selected model for a type |
| `setActiveModel(type, modelId)` | Change active model selection |
| `getApiKeyForModel(modelId)` | Resolve API key using 3-tier logic |
| `registerModel(model)` | Add custom model configuration |
| `updateProvider(provider)` | Modify provider settings |

**Sources:** Inferred from system diagrams and service layer architecture

---

### storageService: IndexedDB Operations

`storageService` handles all IndexedDB operations for project persistence.

**Database Schema:**

```mermaid
erDiagram
    BigBananaDB {
        string name "BigBananaDB"
        int version "1"
    }
    
    projects {
        string id PK "UUID"
        string title
        string stage "script|assets|director|export"
        timestamp createdAt
        timestamp lastModified
        object rawScript
        object scriptData
        array shots
        array renderLogs
    }
    
    assetLibrary {
        string id PK "UUID"
        string type "character|scene"
        string name
        string description
        string imageUrl "base64"
        timestamp createdAt
    }
    
    BigBananaDB ||--o{ projects : "contains"
    BigBananaDB ||--o{ assetLibrary : "contains"
```

**Key Functions:**

| Function | Purpose | Lines |
|----------|---------|-------|
| `initDB()` | Open/create IndexedDB database | - |
| `saveProjectToDB(project)` | Persist entire ProjectState | - |
| `loadProjectFromDB(id)` | Retrieve project by ID | - |
| `listAllProjects()` | Get metadata for all projects | - |
| `deleteProjectFromDB(id)` | Remove project | - |
| `exportIndexedDBData()` | Serialize all data to JSON | - |
| `importIndexedDBData(data)` | Restore from JSON backup | - |

**Auto-Save Implementation:**

[App.tsx:148-168]() implements debounced auto-save:

1. Any `project` state change triggers a 1-second timer
2. Timer resets on subsequent changes (debounce)
3. After 1s of inactivity, `saveProjectToDB()` is called
4. Save status indicator shows "saving" → "saved"

**Sources:** [App.tsx:13](), [App.tsx:148-168](), [App.tsx:208-214]()

---

## State Management Architecture

BigBanana uses **React state with unidirectional data flow**. There is no Redux, MobX, or other state management library—just React's built-in `useState`.

**State Flow Diagram**

```mermaid
graph TB
    AppState["App.tsx<br/>ProjectState (useState)"]
    
    subgraph "Read Access"
        StageScript["StageScript<br/>props.project"]
        StageAssets["StageAssets<br/>props.project"]
        StageDirector["StageDirector<br/>props.project"]
        StageExport["StageExport<br/>props.project"]
    end
    
    subgraph "Write Access"
        UpdateProject["props.updateProject()<br/>Callback function"]
    end
    
    subgraph "Persistence"
        AutoSave["Auto-Save<br/>(1s debounce)"]
        StorageService["storageService.saveProjectToDB()"]
        IndexedDB[("IndexedDB")]
    end
    
    AppState --> StageScript
    AppState --> StageAssets
    AppState --> StageDirector
    AppState --> StageExport
    
    StageScript -.calls.-> UpdateProject
    StageAssets -.calls.-> UpdateProject
    StageDirector -.calls.-> UpdateProject
    
    UpdateProject --> AppState
    AppState --> AutoSave
    AutoSave --> StorageService
    StorageService --> IndexedDB
```

### ProjectState Structure

The `ProjectState` type is the single source of truth for all project data:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | UUID identifier |
| `title` | `string` | Project name |
| `stage` | `'script'\|'assets'\|'director'\|'export'\|'prompts'` | Current workflow phase |
| `createdAt` | `number` | Unix timestamp |
| `lastModified` | `number` | Unix timestamp |
| `rawScript` | `RawScript` | User input script and settings |
| `scriptData` | `ScriptData \| null` | Parsed characters, scenes, paragraphs |
| `shots` | `Shot[]` | Array of shot definitions |
| `renderLogs` | `RenderLog[]` | API usage audit trail |

**Sources:** Inferred from diagrams, defined in `types.ts`

### Update Pattern

Stage components receive two props:

```typescript
interface StageProps {
  project: ProjectState;
  updateProject: (updates: Partial<ProjectState> | ((prev: ProjectState) => ProjectState)) => void;
}
```

The `updateProject` function supports both **object merge** and **functional update** patterns:

```typescript
// Object merge pattern
updateProject({ title: 'New Title' });

// Functional update pattern
updateProject(prev => ({
  ...prev,
  shots: [...prev.shots, newShot]
}));
```

**Sources:** [App.tsx:188-198]()

---

## Persistence Layer

### IndexedDB Architecture

BigBanana stores all project data in the browser's IndexedDB, enabling:

- **Offline Operation:** No server required
- **Large Storage:** Handles base64-encoded images and videos (up to GB scale)
- **Privacy:** Data never leaves the user's machine
- **Fast Access:** Indexed queries for project lists

**Storage Strategy:**

```mermaid
graph LR
    subgraph "Application Memory"
        ProjectState["ProjectState<br/>(React State)"]
    end
    
    subgraph "Browser Storage"
        IndexedDB[("IndexedDB<br/>BigBananaDB")]
        LocalStorage[("localStorage")]
    end
    
    subgraph "Data Types"
        Projects["projects<br/>(Full state)"]
        Assets["assetLibrary<br/>(Reusable assets)"]
        Config["API Keys<br/>Model Config<br/>UI Preferences"]
    end
    
    ProjectState -.auto-save.-> Projects
    Projects --> IndexedDB
    Assets --> IndexedDB
    Config --> LocalStorage
```

### Data Size Considerations

| Data Type | Storage Location | Size Implications |
|-----------|------------------|-------------------|
| **Text Data** | IndexedDB | Negligible (<100KB per project) |
| **Reference Images** | IndexedDB as base64 | ~500KB - 2MB per image |
| **Video Clips** | IndexedDB as base64 | ~5MB - 50MB per clip |
| **API Keys** | localStorage | <1KB |
| **Model Config** | localStorage | <10KB |

**Why Base64 for Videos?**

Videos are stored as base64-encoded strings because:
1. Some AI providers return videos as base64 (Sora-2)
2. Consistent storage format across providers
3. No need for Blob URL management
4. Simplifies import/export

For details, see [Base64 Video Storage](#6.3).

**Sources:** [README.md:88]()

---

## External API Integration

### Multi-Provider Architecture

BigBanana supports multiple AI providers through a unified abstraction layer:

**Provider Integration Diagram**

```mermaid
graph TB
    geminiService["geminiService.ts<br/>(Unified Interface)"]
    
    subgraph "Request Pipeline"
        ResolveModel["resolveModel()<br/>Get provider + endpoint"]
        BuildRequest["Build HTTP Request<br/>Headers + Body"]
        RetryWrapper["retryOperation()<br/>Exponential Backoff"]
    end
    
    subgraph "AI Providers"
        OpenAI["OpenAI API<br/>/v1/chat/completions<br/>/v1/images/generations"]
        Google["Google AI API<br/>/v1beta/models/.../generateContent"]
        AntSK["AntSK API<br/>(OpenAI-compatible)"]
        Custom["Custom Providers<br/>(User-configured)"]
    end
    
    subgraph "Response Handling"
        ParseResponse["Parse Response<br/>Extract content"]
        LogUsage["renderLogService<br/>Track tokens/cost"]
        ReturnData["Return to Component"]
    end
    
    geminiService --> ResolveModel
    ResolveModel --> BuildRequest
    BuildRequest --> RetryWrapper
    
    RetryWrapper --> OpenAI
    RetryWrapper --> Google
    RetryWrapper --> AntSK
    RetryWrapper --> Custom
    
    OpenAI --> ParseResponse
    Google --> ParseResponse
    AntSK --> ParseResponse
    Custom --> ParseResponse
    
    ParseResponse --> LogUsage
    LogUsage --> ReturnData
```

### API Request Construction

For each AI request, `geminiService` performs these steps:

1. **Model Resolution:** `resolveModel(type, modelId)` looks up model configuration
2. **API Key Resolution:** 3-tier check (model → provider → global)
3. **URL Construction:** `provider.baseUrl + model.endpoint`
4. **Request Building:** Standard OpenAI-compatible format
5. **Retry Wrapper:** `retryOperation()` handles failures
6. **Response Parsing:** Extract text/image/video from provider-specific format

**Sources:** Inferred from system diagrams

### Video Generation: Sync vs Async

Two video generation modes are supported:

| Mode | Provider | Workflow | Function |
|------|----------|----------|----------|
| **Synchronous** | Veo 3.1 | Request → Wait → Get video URL | `generateVideo()` returns URL |
| **Asynchronous** | Sora-2 | Request → Get job ID → Poll status → Get video | `generateVideo()` polls until complete |

**Sora-2 Async Polling:**

```mermaid
sequenceDiagram
    participant UI as StageDirector
    participant Service as geminiService
    participant API as Sora-2 API
    
    UI->>Service: generateVideo()
    Service->>API: POST /v1/videos
    API-->>Service: { id: "job123", status: "pending" }
    
    loop Poll every 5s
        Service->>API: GET /v1/videos/job123
        API-->>Service: { status: "processing" }
    end
    
    Service->>API: GET /v1/videos/job123
    API-->>Service: { status: "completed", video_url: "..." }
    Service-->>UI: Return video URL
```

For details, see [Veo vs Sora: Sync vs Async](#6.1).

**Sources:** Inferred from system diagrams and [README.md:84-87]()

---

## Error Handling and Resilience

### Multi-Layer Error Handling

**Error Handling Architecture**

```mermaid
graph TB
    subgraph "Detection Layer"
        ServiceCall["Service API Call"]
        GlobalHandler["Window Error Handler<br/>(App.tsx)"]
        RetryLogic["retryOperation()<br/>(geminiService)"]
    end
    
    subgraph "Classification"
        ErrorType{{"Error Type?"}}
        Retryable["Retryable<br/>(429, 5xx, timeout)"]
        NonRetryable["Non-Retryable<br/>(400, 401, 403)"]
        ApiKeyMissing["API Key Missing"]
    end
    
    subgraph "Recovery Actions"
        ExponentialBackoff["Exponential Backoff<br/>(2s, 4s, 8s)"]
        ShowConfig["Show ModelConfigModal"]
        LogError["Add to renderLogs"]
        ResetState["Reset to 'failed'"]
        ShowAlert["GlobalAlert notification"]
    end
    
    ServiceCall --> RetryLogic
    RetryLogic --> ErrorType
    
    ErrorType --> Retryable
    ErrorType --> NonRetryable
    ErrorType --> ApiKeyMissing
    
    Retryable --> ExponentialBackoff
    ExponentialBackoff -.retry.-> ServiceCall
    ExponentialBackoff -.max retries.-> LogError
    
    NonRetryable --> LogError
    ApiKeyMissing --> ShowConfig
    
    LogError --> ResetState
    ResetState --> ShowAlert
    
    ServiceCall -.throws.-> GlobalHandler
    GlobalHandler --> ApiKeyMissing
```

### Global Error Handler

[App.tsx:96-126]() implements window-level error listeners:

```typescript
useEffect(() => {
  const handleError = (event: ErrorEvent) => {
    if (event.error?.name === 'ApiKeyError' || 
        event.error?.message?.includes('API Key missing')) {
      setShowModelConfig(true);
      event.preventDefault();
    }
  };

  const handleUnhandledRejection = (event: PromiseRejectionEvent) => {
    if (event.reason?.name === 'ApiKeyError') {
      setShowModelConfig(true);
      event.preventDefault();
    }
  };

  window.addEventListener('error', handleError);
  window.addEventListener('unhandledrejection', handleUnhandledRejection);

  return () => {
    window.removeEventListener('error', handleError);
    window.removeEventListener('unhandledrejection', handleUnhandledRejection);
  };
}, []);
```

This catches uncaught exceptions and automatically prompts users to configure API keys.

**Sources:** [App.tsx:96-126]()

### Render Log Callback System

The `renderLogService` provides a callback mechanism for logging all AI operations:

**Logging Flow:**

```mermaid
graph LR
    ServiceCall["geminiService function"]
    CreateLog["Create RenderLog object"]
    Callback["Invoke logCallback()"]
    AppState["App.tsx updates ProjectState"]
    RenderLogs["ProjectState.renderLogs[]"]
    
    ServiceCall --> CreateLog
    CreateLog --> Callback
    Callback --> AppState
    AppState --> RenderLogs
```

Setup in [App.tsx:129-145]():

```typescript
useEffect(() => {
  if (project) {
    setLogCallback((log) => {
      setProject(prev => ({
        ...prev,
        renderLogs: [...(prev.renderLogs || []), log]
      }));
    });
  } else {
    clearLogCallback();
  }
  
  return () => clearLogCallback();
}, [project?.id]);
```

Each log entry records:
- Operation type (chat, image, video)
- Model used
- Token usage
- Cost estimation
- Success/failure status
- Error messages

**Sources:** [App.tsx:129-145]()

### State Recovery on Component Mount

To handle interrupted generation states (e.g., browser crash mid-operation), components implement **stuck state detection**:

```typescript
useEffect(() => {
  // Check for stuck generation states on mount
  if (character.status === 'generating' && !character.imageUrl) {
    // Reset to 'failed' to allow user retry
    updateCharacter(character.id, { status: 'failed' });
  }
}, []);
```

This prevents permanent UI lockup by auto-resetting any entities stuck in "generating" state without results.

**Sources:** Inferred from error handling diagram

---

## Deployment Architecture

### Client-Side Only Architecture

BigBanana is a **pure frontend application** with no backend server:

```mermaid
graph TB
    subgraph "Development"
        DevServer["Vite Dev Server<br/>localhost:3000"]
        HMR["Hot Module Reload"]
    end
    
    subgraph "Production Build"
        ViteBuild["npm run build<br/>Static HTML/JS/CSS"]
        DistFolder["dist/ folder"]
    end
    
    subgraph "Deployment Options"
        Static["Static File Server<br/>(Nginx, Apache)"]
        Docker["Docker Container<br/>(nginx:alpine)"]
        CDN["CDN Hosting<br/>(Netlify, Vercel)"]
    end
    
    subgraph "User Browser"
        Browser["Browser"]
        IndexedDB[("IndexedDB")]
        LocalStorage[("localStorage")]
    end
    
    DevServer --> HMR
    ViteBuild --> DistFolder
    
    DistFolder --> Static
    DistFolder --> Docker
    DistFolder --> CDN
    
    Static --> Browser
    Docker --> Browser
    CDN --> Browser
    
    Browser --> IndexedDB
    Browser --> LocalStorage
```

### Docker Deployment

The recommended deployment method is Docker with nginx:

**Dockerfile Structure:**

```dockerfile
FROM node:20-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

This creates a two-stage build:
1. **Build Stage:** Compile React app with Vite
2. **Runtime Stage:** Serve static files with nginx

**Sources:** [README.md:160-179](), [README.md:180-201]()

---

## Summary

BigBanana AI Director's technical architecture is characterized by:

1. **Client-Side Architecture:** Pure frontend React app, no backend required
2. **Centralized State:** Single `ProjectState` managed in `App.tsx`
3. **Service Abstraction:** Unified AI service layer supporting multiple providers
4. **Local Persistence:** IndexedDB for projects, localStorage for configuration
5. **Resilient Integration:** Retry logic, error recovery, and state healing
6. **Modular Components:** Stage-based workflow with clear component boundaries

The architecture prioritizes **developer experience** (TypeScript, clear abstractions), **user privacy** (all data local), and **resilience** (automatic retry, state recovery) while supporting the complex four-phase workflow for AI-driven video production.

For implementation details of specific subsystems, see:
- [Application Structure](#4.1) - Component hierarchy and routing
- [AI Service Integration](#4.2) - Service layer deep dive
- [Storage & Persistence](#4.3) - IndexedDB schemas and patterns
- [State Management](#4.4) - React state patterns and update flows

---

