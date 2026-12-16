<!-- source: DeepWiki mcp.deepwiki.com · repo abi/screenshot-to-code · page 3 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/llm.py](backend/llm.py)
- [backend/main.py](backend/main.py)
- [backend/routes/generate_code.py](backend/routes/generate_code.py)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/constants.ts](frontend/src/constants.ts)
- [frontend/src/generateCode.ts](frontend/src/generateCode.ts)
- [frontend/src/lib/stacks.ts](frontend/src/lib/stacks.ts)
- [frontend/src/types.ts](frontend/src/types.ts)

</details>



## Purpose and Scope

This document describes the high-level architecture of the screenshot-to-code system, including the overall system design, component interactions, and data flow patterns. It covers the three-tier architecture, communication protocols, and core architectural patterns used throughout the codebase.

For detailed information about frontend-backend communication protocols, see [Frontend-Backend Communication](#3.1). For specific technology choices and dependencies, see [Technology Stack](#3.2). For implementation details of frontend components, see [Frontend Architecture](#4). For backend implementation details, see [Backend Architecture](#5).

---

## System Overview

The screenshot-to-code application follows a three-tier architecture that separates presentation logic, application orchestration, and AI processing into distinct layers.

### Three-Tier Architecture

```mermaid
graph TB
    subgraph "Presentation Layer"
        Browser["Browser"]
        Vite["Vite Dev Server<br/>Port 5173"]
        AppTsx["App.tsx<br/>Main Component"]
        useAppStore["useAppStore<br/>UI State"]
        useProjectStore["useProjectStore<br/>Project State"]
    end
    
    subgraph "Application Layer"
        MainPy["main.py<br/>FastAPI Entry"]
        GenerateCodeRouter["generate_code.router<br/>WebSocket Endpoint"]
        EvalRouter["evals.router<br/>REST Endpoints"]
        Pipeline["Pipeline<br/>Middleware Chain"]
        WebSocketCommunicator["WebSocketCommunicator"]
    end
    
    subgraph "AI/LLM Layer"
        stream_openai["stream_openai_response"]
        stream_claude["stream_claude_response"]
        stream_gemini["stream_gemini_response"]
        OpenAIAPI["OpenAI API"]
        AnthropicAPI["Anthropic API"]
        GeminiAPI["Google GenAI API"]
    end
    
    subgraph "Storage"
        LocalStorage["Browser LocalStorage<br/>Settings"]
        FileSystem["Backend Filesystem<br/>evals/outputs/"]
    end
    
    Browser --> Vite
    Vite --> AppTsx
    AppTsx --> useAppStore
    AppTsx --> useProjectStore
    AppTsx --> LocalStorage
    
    AppTsx -->|"WebSocket /generate-code"| GenerateCodeRouter
    AppTsx -->|"REST /evals, /models"| EvalRouter
    
    GenerateCodeRouter --> Pipeline
    Pipeline --> WebSocketCommunicator
    Pipeline --> stream_openai
    Pipeline --> stream_claude
    Pipeline --> stream_gemini
    
    stream_openai --> OpenAIAPI
    stream_claude --> AnthropicAPI
    stream_gemini --> GeminiAPI
    
    EvalRouter --> FileSystem
```

**Sources:** [backend/main.py:1-27](), [frontend/src/App.tsx:1-426](), [backend/routes/generate_code.py:1-958]()

---

## Component Responsibilities

### Presentation Layer Components

| Component | File | Responsibility |
|-----------|------|----------------|
| `App.tsx` | [frontend/src/App.tsx:27-426]() | Root orchestrator, manages code generation lifecycle |
| `useAppStore` | [frontend/src/store/app-store.ts]() | UI state (AppState, editing mode) |
| `useProjectStore` | [frontend/src/store/project-store.ts]() | Project data (commits, variants, history) |
| `generateCode()` | [frontend/src/generateCode.ts:38-94]() | WebSocket client initialization |
| `LocalStorage` | [frontend/src/hooks/usePersistedState.ts]() | Settings persistence |

**Sources:** [frontend/src/App.tsx:1-426](), [frontend/src/types.ts:1-48](), [frontend/src/generateCode.ts:1-95]()

### Application Layer Components

| Component | File | Responsibility |
|-----------|------|----------------|
| `FastAPI` app | [backend/main.py:11-27]() | HTTP server and CORS configuration |
| `generate_code.router` | [backend/routes/generate_code.py:68]() | WebSocket endpoint routing |
| `Pipeline` | [backend/routes/generate_code.py:116-151]() | Middleware chain execution |
| `WebSocketCommunicator` | [backend/routes/generate_code.py:154-206]() | WebSocket message handling |
| Middleware classes | [backend/routes/generate_code.py:781-942]() | Request processing stages |

**Sources:** [backend/main.py:1-27](), [backend/routes/generate_code.py:1-958]()

### AI/LLM Layer Components

| Component | File | Responsibility |
|-----------|------|----------------|
| `Llm` enum | [backend/llm.py:6-29]() | Model version definitions |
| `stream_openai_response()` | [backend/models.py]() | OpenAI streaming integration |
| `stream_claude_response()` | [backend/models.py]() | Anthropic streaming integration |
| `stream_gemini_response()` | [backend/models.py]() | Google GenAI streaming integration |
| `ModelSelectionStage` | [backend/routes/generate_code.py:313-401]() | Model variant selection logic |

**Sources:** [backend/llm.py:1-71](), [backend/routes/generate_code.py:313-401]()

---

## Data Flow Architecture

### Code Generation Request Flow

```mermaid
sequenceDiagram
    participant User
    participant AppTsx as "App.tsx"
    participant generateCode as "generateCode()"
    participant WebSocket as "WebSocket<br/>/generate-code"
    participant Pipeline as "Pipeline"
    participant ParameterExtractionMiddleware as "ParameterExtractionMiddleware"
    participant ModelSelectionStage as "ModelSelectionStage"
    participant ParallelGenerationStage as "ParallelGenerationStage"
    participant useProjectStore as "useProjectStore"
    
    User->>AppTsx: "Upload image or enter text"
    AppTsx->>AppTsx: "doCreate() or doCreateFromText()"
    AppTsx->>useProjectStore: "createCommit(), addCommit()"
    AppTsx->>generateCode: "generateCode(wsRef, params, callbacks)"
    
    generateCode->>WebSocket: "new WebSocket(WS_BACKEND_URL)"
    WebSocket->>Pipeline: "execute(websocket)"
    
    Pipeline->>ParameterExtractionMiddleware: "process()"
    ParameterExtractionMiddleware->>ParameterExtractionMiddleware: "extract_and_validate(params)"
    
    Pipeline->>ModelSelectionStage: "select_models()"
    ModelSelectionStage->>Pipeline: "List[Llm]"
    
    Pipeline->>WebSocket: "variantCount message"
    WebSocket->>generateCode: "onVariantCount(count)"
    generateCode->>AppTsx: "callback"
    AppTsx->>useProjectStore: "resizeVariants()"
    
    Pipeline->>ParallelGenerationStage: "process_variants()"
    
    loop "For each variant (parallel)"
        ParallelGenerationStage->>WebSocket: "chunk messages"
        WebSocket->>generateCode: "onChange callback"
        generateCode->>AppTsx: "callback"
        AppTsx->>useProjectStore: "appendCommitCode()"
    end
    
    ParallelGenerationStage->>WebSocket: "variantComplete messages"
    WebSocket->>generateCode: "onVariantComplete"
    generateCode->>AppTsx: "callback"
    AppTsx->>useProjectStore: "updateVariantStatus('complete')"
    
    Pipeline->>WebSocket: "close connection"
    WebSocket->>generateCode: "onComplete"
    generateCode->>AppTsx: "callback"
    AppTsx->>AppTsx: "setAppState(CODE_READY)"
```

**Sources:** [frontend/src/App.tsx:170-238](), [frontend/src/generateCode.ts:38-94](), [backend/routes/generate_code.py:116-151]()

---

## Backend Pipeline Architecture

The backend uses a middleware pattern for processing WebSocket requests. The pipeline executes a chain of middleware components, each responsible for a specific aspect of request processing.

### Pipeline Middleware Chain

```mermaid
graph LR
    WebSocket["WebSocket<br/>Connection"] --> WSSetup["WebSocketSetupMiddleware<br/>line 781"]
    WSSetup --> ParamExtract["ParameterExtractionMiddleware<br/>line 798"]
    ParamExtract --> StatusBroadcast["StatusBroadcastMiddleware<br/>line 822"]
    StatusBroadcast --> PromptCreate["PromptCreationMiddleware<br/>line 837"]
    PromptCreate --> CodeGen["CodeGenerationMiddleware<br/>line 854"]
    CodeGen --> PostProcess["PostProcessingMiddleware<br/>line 931"]
    
    CodeGen --> Mock["MockResponseStage<br/>line 435"]
    CodeGen --> Video["VideoGenerationStage<br/>line 465"]
    CodeGen --> ModelSelect["ModelSelectionStage<br/>line 313"]
    ModelSelect --> ParallelGen["ParallelGenerationStage<br/>line 537"]
```

**Sources:** [backend/routes/generate_code.py:781-942](), [backend/routes/generate_code.py:945-958]()

### Pipeline Context Object

The `PipelineContext` dataclass carries state through the middleware chain:

| Field | Type | Purpose |
|-------|------|---------|
| `websocket` | `WebSocket` | WebSocket connection |
| `ws_comm` | `WebSocketCommunicator` | Message sending interface |
| `params` | `Dict[str, str]` | Raw request parameters |
| `extracted_params` | `ExtractedParams` | Validated parameters |
| `prompt_messages` | `List[ChatCompletionMessageParam]` | Assembled prompts |
| `image_cache` | `Dict[str, str]` | Base64 image data |
| `variant_models` | `List[Llm]` | Selected LLM models |
| `variant_completions` | `Dict[int, str]` | Generated code by variant |

**Sources:** [backend/routes/generate_code.py:79-103]()

---

## State Management Architecture

### Frontend State Stores

The frontend uses Zustand for state management with two primary stores:

```mermaid
graph TB
    subgraph "useAppStore"
        appState["appState: AppState<br/>INITIAL/CODING/CODE_READY"]
        updateInstruction["updateInstruction: string"]
        updateImages["updateImages: string[]"]
        inSelectAndEditMode["inSelectAndEditMode: boolean"]
    end
    
    subgraph "useProjectStore"
        commits["commits: Record<CommitHash, Commit>"]
        head["head: CommitHash | null"]
        inputMode["inputMode: 'image'|'video'|'text'"]
        referenceImages["referenceImages: string[]"]
        executionConsoles["executionConsoles: string[][]"]
    end
    
    subgraph "LocalStorage (usePersistedState)"
        settings["Settings<br/>API keys, theme, stack, model"]
    end
    
    AppTsx["App.tsx"] --> appState
    AppTsx --> updateInstruction
    AppTsx --> commits
    AppTsx --> head
    AppTsx --> settings
    
    Sidebar["Sidebar"] --> appState
    Sidebar --> commits
    PreviewPane["PreviewPane"] --> commits
    PreviewPane --> head
```

**Sources:** [frontend/src/App.tsx:28-63](), [frontend/src/types.ts:9-26]()

### State Transitions

| From State | To State | Trigger | Location |
|------------|----------|---------|----------|
| `INITIAL` | `CODING` | `doGenerateCode()` called | [frontend/src/App.tsx:175]() |
| `CODING` | `CODE_READY` | All variants complete | [frontend/src/App.tsx:235]() |
| `CODE_READY` | `INITIAL` | `reset()` called | [frontend/src/App.tsx:105]() |
| `CODE_READY` | `CODING` | `doUpdate()` called | [frontend/src/App.tsx:314]() |

**Sources:** [frontend/src/App.tsx:104-327](), [frontend/src/types.ts:22-26]()

---

## Multi-Provider LLM Integration

The system supports multiple LLM providers with automatic model selection based on available API keys.

### Model Provider Mapping

```mermaid
graph TB
    ModelSelectionStage["ModelSelectionStage._get_variant_models()"] --> Decision{"API Keys<br/>Available?"}
    
    Decision -->|"OpenAI + Anthropic + Gemini"| ThreeProviders["Models:<br/>GPT_4_1_2025_04_14<br/>CLAUDE_3_7_SONNET_2025_02_19<br/>GEMINI_2_0_FLASH"]
    Decision -->|"OpenAI + Anthropic"| TwoProviders["Models:<br/>CLAUDE_3_7_SONNET_2025_02_19<br/>GPT_4_1_2025_04_14"]
    Decision -->|"Anthropic only"| AnthropicOnly["Models:<br/>CLAUDE_3_7_SONNET_2025_02_19<br/>CLAUDE_4_5_SONNET_2025_09_29"]
    Decision -->|"OpenAI only"| OpenAIOnly["Models:<br/>GPT_4_1_2025_04_14<br/>GPT_4O_2024_11_20"]
    
    ThreeProviders --> ParallelGenerationStage["ParallelGenerationStage.process_variants()"]
    TwoProviders --> ParallelGenerationStage
    AnthropicOnly --> ParallelGenerationStage
    OpenAIOnly --> ParallelGenerationStage
    
    ParallelGenerationStage --> Task1["Variant 0<br/>stream_openai_response()"]
    ParallelGenerationStage --> Task2["Variant 1<br/>stream_claude_response()"]
    ParallelGenerationStage --> Task3["Variant 2<br/>stream_gemini_response()"]
```

**Sources:** [backend/routes/generate_code.py:352-401](), [backend/llm.py:39-70]()

### Model-to-Provider Association

The system maintains explicit model-to-provider mappings:

| Provider | Models | Check Method |
|----------|--------|--------------|
| OpenAI | `OPENAI_MODELS` set | [backend/llm.py:68]() |
| Anthropic | `ANTHROPIC_MODELS` set | [backend/llm.py:69]() |
| Google GenAI | `GEMINI_MODELS` set | [backend/llm.py:70]() |

**Sources:** [backend/llm.py:36-70](), [backend/routes/generate_code.py:586-636]()

---

## Communication Protocols

### WebSocket Protocol

The WebSocket endpoint at `/generate-code` uses custom message types for streaming:

| Message Type | Direction | Purpose | Handler |
|--------------|-----------|---------|---------|
| `chunk` | Backend → Frontend | Streaming code tokens | [frontend/src/generateCode.ts:55-56]() |
| `status` | Backend → Frontend | Status updates | [frontend/src/generateCode.ts:57-58]() |
| `setCode` | Backend → Frontend | Complete variant code | [frontend/src/generateCode.ts:59-60]() |
| `variantComplete` | Backend → Frontend | Variant finished | [frontend/src/generateCode.ts:61-62]() |
| `variantError` | Backend → Frontend | Variant error | [frontend/src/generateCode.ts:63-64]() |
| `variantCount` | Backend → Frontend | Number of variants | [frontend/src/generateCode.ts:65-66]() |
| `error` | Backend → Frontend | Fatal error | [frontend/src/generateCode.ts:67-70]() |

**Sources:** [backend/routes/generate_code.py:49-58](), [frontend/src/generateCode.ts:14-25]()

### REST API Endpoints

| Endpoint | Method | Purpose | Router |
|----------|--------|---------|--------|
| `/generate-code` | WebSocket | Code generation streaming | [backend/routes/generate_code.py:945]() |
| `/screenshot` | POST | URL screenshot capture | [backend/routes/screenshot.py]() |
| `/models` | GET | Available models list | [backend/routes/evals.py]() |
| `/run_evals` | POST | Execute evaluations | [backend/routes/evals.py]() |
| `/pairwise-evals` | GET | Load pairwise results | [backend/routes/evals.py]() |

**Sources:** [backend/main.py:23-26]()

---

## Configuration and Environment

### Settings Management

Settings are managed at multiple levels:

```mermaid
graph TB
    User["User Input"] --> SettingsDialog["SettingsDialog"]
    
    SettingsDialog --> LocalStorage["LocalStorage<br/>usePersistedState('setting')"]
    LocalStorage --> Settings["Settings Object"]
    
    EnvFile[".env File"] --> ConfigPy["config.py"]
    ConfigPy --> EnvVars["Environment Variables"]
    
    Settings -->|"Client Settings"| Params["Request Params"]
    EnvVars -->|"Backend Defaults"| Params
    
    Params --> ParameterExtractionStage["ParameterExtractionStage<br/>._get_from_settings_dialog_or_env()"]
```

**Sources:** [frontend/src/App.tsx:66-80](), [backend/routes/generate_code.py:297-310](), [backend/config.py]()

### Configuration Precedence

1. **Client-side settings** (from Settings Dialog) - highest priority
2. **Environment variables** (from backend/.env)
3. **Default values** - fallback

**Sources:** [backend/routes/generate_code.py:246-310]()

---

## Supported Technology Stacks

The system generates code for multiple frontend technology stacks:

| Stack | Enum Value | Components | Beta Status |
|-------|------------|------------|-------------|
| HTML + Tailwind | `html_tailwind` | HTML, Tailwind CSS | Stable |
| HTML + CSS | `html_css` | HTML, CSS | Stable |
| React + Tailwind | `react_tailwind` | React, Tailwind CSS | Stable |
| Bootstrap | `bootstrap` | Bootstrap | Stable |
| Vue + Tailwind | `vue_tailwind` | Vue, Tailwind CSS | Beta |
| Ionic + Tailwind | `ionic_tailwind` | Ionic, Tailwind CSS | Beta |
| SVG | `svg` | SVG | Beta |

**Sources:** [frontend/src/lib/stacks.ts:3-23](), [backend/prompts/types.py]()

---

## Error Handling Strategy

### Frontend Error Handling

| Error Type | Close Code | Handler | Action |
|------------|------------|---------|--------|
| User cancellation | `4333` | [frontend/src/generateCode.ts:75-77]() | Show success toast, call `onCancel()` |
| App error | `4332` | [frontend/src/generateCode.ts:78-80]() | Log error, call `onCancel()` |
| Unknown error | Other codes | [frontend/src/generateCode.ts:81-84]() | Show error toast, call `onCancel()` |
| Normal close | `1000` | [frontend/src/generateCode.ts:85-87]() | Call `onComplete()` |

**Sources:** [frontend/src/generateCode.ts:73-88](), [frontend/src/constants.ts:1-4]()

### Backend Error Handling

The `ParallelGenerationStage` implements per-variant error handling to prevent cascading failures:

1. **OpenAI-specific errors** - [backend/routes/generate_code.py:658-697]()
   - `AuthenticationError` - Invalid API key
   - `NotFoundError` - Model not found
   - `RateLimitError` - Quota exceeded

2. **Generic errors** - [backend/routes/generate_code.py:768-776]()
   - Variant marked as errored but doesn't block other variants

3. **Error isolation** - Each variant runs in its own `asyncio.Task`, ensuring independent error handling

**Sources:** [backend/routes/generate_code.py:731-776]()

---

