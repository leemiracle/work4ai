<!-- source: DeepWiki mcp.deepwiki.com · repo shuyu-labs/BigBanana-AI-Director · page 7 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Sidebar.tsx
- components/StagePrompts.tsx
- types.ts

</details>



This document provides technical guidance for developers working on the BigBanana AI Director codebase. It covers core architectural patterns, development workflows, and key concepts needed to understand and extend the system.

For specific topics, see:
- Component structure and modularization: [Component Architecture](#7.1)
- TypeScript types and interfaces: [Type System Reference](#7.2)
- Helper functions and utilities: [Utility Functions](#7.3)
- Error handling patterns: [Error Handling & Resilience](#7.4)
- Debugging techniques: [Testing & Debugging](#7.5)

For architectural deep-dives, see [Technical Architecture](#4).

---

## Development Environment Setup

### Prerequisites

The application requires:
- **Node.js** 18.x or higher
- **npm** 9.x or higher (or equivalent yarn/pnpm)
- Modern browser with IndexedDB support
- Desktop environment (mobile devices show warning screen)

### Installation

```bash
# Clone repository
git clone https://github.com/shuyu-labs/BigBanana-AI-Director
cd BigBanana-AI-Director

# Install dependencies
npm install

# Start development server
npm run dev
```

The application will be available at `http://localhost:5173` (default Vite port).

### Mobile Detection

The application detects mobile devices on mount and displays a warning screen for non-desktop environments. Detection logic checks both user agent and viewport width:

[App.tsx:33-43]()

Sources: App.tsx, README.md

---

## Project Structure

The codebase follows a modular architecture with clear separation between UI components, services, and type definitions.

**Directory Layout**

```mermaid
graph TB
    Root["/"]
    Root --> App["App.tsx<br/>Root orchestrator"]
    Root --> Types["types.ts<br/>Type definitions"]
    Root --> Components["components/<br/>UI components"]
    Root --> Services["services/<br/>Business logic"]
    Root --> Utils["utils/<br/>Helper functions"]
    
    Components --> Sidebar["Sidebar.tsx"]
    Components --> Dashboard["Dashboard.tsx"]
    Components --> StageScript["StageScript/<br/>Modular structure"]
    Components --> StageAssets["StageAssets/<br/>Modular structure"]
    Components --> StageDirector["StageDirector/<br/>Modular structure"]
    Components --> StageExport["StageExport/<br/>Modular structure"]
    Components --> StagePrompts["StagePrompts/<br/>Modular structure"]
    Components --> Shared["Shared UI components"]
    
    Services --> Gemini["geminiService.ts<br/>AI orchestration"]
    Services --> Model["modelRegistry.ts<br/>Model config"]
    Services --> Storage["storageService.ts<br/>IndexedDB"]
    Services --> Asset["assetLibraryService.ts<br/>Asset management"]
    Services --> RenderLog["renderLogService.ts<br/>Usage tracking"]
    
    style Root fill:#1a1a1a
    style Components fill:#2a2a2a
    style Services fill:#2a2a2a
```

**Key Files**

| File | Purpose | Lines of Code |
|------|---------|---------------|
| `App.tsx` | Root component, orchestrates stage routing and state management | ~336 |
| `types.ts` | All TypeScript interfaces, discriminated unions, type definitions | ~203 |
| `components/Sidebar.tsx` | Navigation sidebar with stage selection | ~104 |
| `components/Dashboard.tsx` | Project list and creation interface | - |
| `components/StageScript/` | Phase 01 components (script parsing, shot generation) | - |
| `components/StageAssets/` | Phase 02 components (character/scene generation) | - |
| `components/StageDirector/` | Phase 03 components (keyframe/video generation) | - |
| `components/StageExport/` | Phase 04 components (timeline, export) | - |
| `services/geminiService.ts` | AI API orchestration, retry logic, error handling | - |
| `services/modelRegistry.ts` | Model provider configuration, API key management | - |
| `services/storageService.ts` | IndexedDB persistence operations | - |

Sources: App.tsx, types.ts, components/Sidebar.tsx, components/StagePrompts.tsx

---

## Core Architecture Patterns

### React Component Hierarchy

The application uses a prop-drilling pattern with `App.tsx` as the root orchestrator maintaining global state.

**Component Tree Structure**

```mermaid
graph TB
    App["App.tsx<br/>{ProjectState, updateProject}"]
    
    App --> Dashboard["Dashboard<br/>onOpenProject callback"]
    App --> Sidebar["Sidebar<br/>currentStage, setStage"]
    App --> Stage["Stage* Components<br/>project, updateProject"]
    
    Stage --> StageScript["StageScript"]
    Stage --> StageAssets["StageAssets"]
    Stage --> StageDirector["StageDirector"]
    Stage --> StageExport["StageExport"]
    Stage --> StagePrompts["StagePrompts"]
    
    App --> Modals["Modal Components"]
    Modals --> Onboarding["Onboarding"]
    Modals --> ModelConfig["ModelConfigModal"]
    
    App -.Auto-save.-> StorageService["storageService.saveProjectToDB()"]
    App -.Render logs.-> RenderLogService["renderLogService callbacks"]
    
    Dashboard -.Load project.-> StorageService
    Stage -.AI operations.-> GeminiService["geminiService.*()"]
    Stage -.Update state.-> App
```

**Key Pattern: Props Flow**

All stage components receive identical props signature:

```typescript
interface StageProps {
  project: ProjectState;           // Read-only reference to current state
  updateProject: (updates: Partial<ProjectState> | 
                  ((prev: ProjectState) => ProjectState)) => void;
}
```

This pattern is implemented in [App.tsx:188-198]() and consumed by all stage components.

Sources: App.tsx:188-233

---

### State Management Pattern

The application uses a **unidirectional data flow** with `ProjectState` as the single source of truth.

**State Flow Diagram**

```mermaid
graph LR
    User["User Action"]
    Component["Stage Component"]
    UpdateFn["updateProject()<br/>App.tsx:188-198"]
    SetProject["setProject()<br/>React.useState"]
    ProjectState["ProjectState<br/>Single Source of Truth"]
    AutoSave["Auto-Save<br/>1s debounce<br/>App.tsx:148-168"]
    IndexedDB[("IndexedDB<br/>projects store")]
    
    User --> Component
    Component --> UpdateFn
    UpdateFn --> SetProject
    SetProject --> ProjectState
    ProjectState --> AutoSave
    AutoSave --> IndexedDB
    ProjectState -.re-render.-> Component
```

**updateProject Implementation**

The `updateProject` function supports both object spread and functional updates:

[App.tsx:188-198]()

This pattern allows components to update state either with partial objects or transformation functions:

```typescript
// Object spread pattern
updateProject({ title: 'New Title' });

// Functional update pattern (for complex updates)
updateProject(prev => ({
  ...prev,
  shots: prev.shots.map(shot => 
    shot.id === targetId ? { ...shot, status: 'completed' } : shot
  )
}));
```

Sources: App.tsx:188-198, App.tsx:148-168

---

### Auto-Save System

The application implements automatic persistence with debounced saves to IndexedDB.

**Auto-Save Flow**

```mermaid
graph TB
    StateChange["ProjectState Changed"]
    Debounce["Clear existing timer<br/>Start 1s timeout<br/>App.tsx:153"]
    SetUnsaved["setSaveStatus('unsaved')"]
    Wait["Wait 1 second"]
    SetSaving["setSaveStatus('saving')"]
    SaveDB["saveProjectToDB(project)<br/>App.tsx:158"]
    SetSaved["setSaveStatus('saved')"]
    HideTimer["Hide status after 2s<br/>App.tsx:174"]
    
    StateChange --> SetUnsaved
    StateChange --> Debounce
    Debounce --> Wait
    Wait --> SetSaving
    SetSaving --> SaveDB
    SaveDB --> SetSaved
    SetSaved --> HideTimer
```

**Implementation Details**

The auto-save logic uses React `useEffect` with `project` as dependency:

[App.tsx:148-168]()

Key aspects:
- **1-second debounce**: Prevents excessive saves during rapid state changes
- **Status indicator**: Visual feedback shows "saving..." or "saved" states
- **Auto-hide**: Status disappears 2 seconds after save completes
- **Cleanup**: Timeouts cleared on component unmount

Sources: App.tsx:148-168, App.tsx:171-185, App.tsx:299-314

---

### Service Layer Architecture

Services abstract external API calls and complex business logic from UI components.

**Service Integration Pattern**

```mermaid
graph TB
    Component["Stage Component"]
    
    Component --> ParseScript["geminiService.parseScriptToData()"]
    Component --> GenImage["geminiService.generateImage()"]
    Component --> GenVideo["geminiService.generateVideo()"]
    
    ParseScript --> CheckKey["checkApiKey()<br/>3-tier resolution"]
    GenImage --> CheckKey
    GenVideo --> CheckKey
    
    CheckKey --> ResolveModel["resolveModel()<br/>type + modelId"]
    ResolveModel --> ModelRegistry["modelRegistry<br/>getActiveModel()"]
    
    CheckKey --> RetryWrapper["retryOperation()<br/>maxRetries=3"]
    RetryWrapper --> ExternalAPI["External AI API"]
    
    RetryWrapper --> LogCallback["renderLogService<br/>logCallback()"]
    LogCallback --> AppState["App.tsx renderLogs[]"]
    
    RetryWrapper -.Error.-> ErrorHandler["Global Error Handler<br/>App.tsx:96-126"]
    ErrorHandler --> ModelConfigModal["ModelConfigModal<br/>API Key Setup"]
```

**Calling Services from Components**

Example pattern for AI generation:

```typescript
// 1. Call service with required parameters
const result = await geminiService.generateImage({
  prompt: visualPrompt,
  modelId: 'imagen-3',
  // ... other params
});

// 2. Handle result and update state
updateProject(prev => ({
  ...prev,
  characters: prev.characters.map(char =>
    char.id === characterId 
      ? { ...char, referenceImage: result.imageUrl, status: 'completed' }
      : char
  )
}));

// 3. Errors are caught by global handler
// No need for try-catch in component
```

The service layer automatically handles:
- API key resolution (model → provider → global)
- Retry logic with exponential backoff
- Render log tracking
- Error classification and recovery

Sources: App.tsx:96-126, App.tsx:129-145

---

## Stage-Based Navigation

The application implements a four-phase workflow with explicit stage transitions.

**Stage Routing System**

The stage is stored in `ProjectState.stage` and determines which component renders:

[App.tsx:216-232]()

**Stage Navigation Flow**

```mermaid
graph LR
    Dashboard["Dashboard<br/>(no project)"]
    Script["StageScript<br/>stage='script'"]
    Assets["StageAssets<br/>stage='assets'"]
    Director["StageDirector<br/>stage='director'"]
    Export["StageExport<br/>stage='export'"]
    Prompts["StagePrompts<br/>stage='prompts'"]
    
    Dashboard --> Script
    Script --> Assets
    Assets --> Director
    Director --> Export
    
    Script -.Any time.-> Prompts
    Assets -.Any time.-> Prompts
    Director -.Any time.-> Prompts
    Export -.Any time.-> Prompts
    
    Export -.Exit.-> Dashboard
```

**Sidebar Integration**

The `Sidebar` component provides navigation between stages:

[Sidebar.tsx:14-21]()

Stage transitions update `ProjectState.stage` via the `setStage` callback:

[App.tsx:200-202]()

Sources: App.tsx:200-202, App.tsx:216-232, Sidebar.tsx:14-76

---

## Type-First Development

The codebase uses TypeScript extensively with discriminated unions and strict type checking.

**Core Type Hierarchy**

```mermaid
graph TB
    ProjectState["ProjectState<br/>Top-level state"]
    
    ProjectState --> RawScript["rawScript: string<br/>targetDuration: string<br/>visualStyle: string"]
    ProjectState --> ScriptData["scriptData: ScriptData | null"]
    ProjectState --> Shots["shots: Shot[]"]
    ProjectState --> RenderLogs["renderLogs: RenderLog[]"]
    
    ScriptData --> Characters["characters: Character[]"]
    ScriptData --> Scenes["scenes: Scene[]"]
    ScriptData --> StoryParagraphs["storyParagraphs[]"]
    
    Characters --> Variations["variations: CharacterVariation[]"]
    
    Shot --> Keyframes["keyframes: Keyframe[]"]
    Shot --> Interval["interval?: VideoInterval"]
    
    Keyframes --> Start["type: 'start'"]
    Keyframes --> End["type: 'end'"]
    
    style ProjectState fill:#1a1a1a
```

**Status Discriminated Unions**

Many entities use a `status` field for state management:

```typescript
status: 'pending' | 'generating' | 'completed' | 'failed'
```

This pattern appears in:
- `Character` [types.ts:21]()
- `CharacterVariation` [types.ts:7]()
- `Scene` [types.ts:32]()
- `Keyframe` [types.ts:51]()
- `VideoInterval` [types.ts:62]()

**Type Safety Benefits**

The type system enforces:
1. **Completeness**: All required fields must be provided
2. **Consistency**: Status values are restricted to valid states
3. **Refactoring safety**: Changes propagate through type checking
4. **IDE support**: Auto-complete and inline documentation

Sources: types.ts:1-203

---

## Re-Export Pattern for Modularity

Complex components use a re-export pattern to maintain clean imports while organizing code into subdirectories.

**Pattern Implementation**

The `StagePrompts` component demonstrates this pattern:

[components/StagePrompts.tsx:1-7]()

This allows:
```typescript
// Clean import at top level
import StagePrompts from './components/StagePrompts';

// While actual implementation lives in subdirectory
// ./components/StagePrompts/index.tsx
// ./components/StagePrompts/README.md
// ./components/StagePrompts/SubComponent1.tsx
// ./components/StagePrompts/SubComponent2.tsx
```

**Benefits**

| Aspect | Benefit |
|--------|---------|
| Import paths | Remain stable when refactoring internal structure |
| Organization | Complex components split into manageable files |
| Documentation | Each module can have its own README |
| Testing | Sub-components can be tested independently |
| Code review | Changes isolated to specific sub-modules |

**Recommended for**

- Components exceeding ~500 lines
- Components with multiple sub-components
- Components with complex state management
- Components requiring separate documentation

Sources: components/StagePrompts.tsx

---

## Global Error Handling Strategy

The application implements multi-layered error handling to catch and recover from failures gracefully.

**Error Handler Architecture**

```mermaid
graph TB
    Source["Error Source"]
    
    Source --> WindowError["window.addEventListener('error')<br/>App.tsx:97"]
    Source --> UnhandledRejection["window.addEventListener('unhandledrejection')<br/>App.tsx:108"]
    
    WindowError --> CheckApiKey["Check if ApiKeyError?"]
    UnhandledRejection --> CheckApiKey
    
    CheckApiKey --> ShowModal["setShowModelConfig(true)<br/>App.tsx:103"]
    ShowModal --> ModelConfigModal["ModelConfigModal<br/>User configures API key"]
    
    CheckApiKey -.Other errors.-> DefaultHandler["Default error display"]
    
    Source --> ServiceRetry["retryOperation()<br/>in geminiService"]
    ServiceRetry --> ClassifyError["Classify error type"]
    
    ClassifyError --> Retryable["429 Rate Limit<br/>5xx Server Error<br/>Network Timeout"]
    ClassifyError --> NonRetryable["400 Content Safety<br/>401 Auth<br/>Other 4xx"]
    
    Retryable --> Backoff["Exponential Backoff<br/>2s, 4s, 8s"]
    Backoff --> Retry["Retry API call"]
    Backoff -.Max retries.-> Failed["Log failure<br/>Reset status"]
    
    NonRetryable --> Failed
```

**Global Error Listeners**

Installed in `App.tsx` on mount to catch uncaught errors:

[App.tsx:96-126]()

**API Key Error Detection**

Specialized handling for missing API keys:
- Detects `ApiKeyError` by name or message content
- Automatically opens `ModelConfigModal` for configuration
- Prevents default error display to avoid confusion

**Service-Level Retry Logic**

Services implement retry mechanism with exponential backoff (documented in [Error Handling & Resilience](#7.4)).

Sources: App.tsx:96-126

---

## Mobile Device Handling

The application detects mobile devices and displays a desktop-only warning screen.

**Detection Logic**

[App.tsx:33-43]()

**Detection Criteria**

| Method | Check |
|--------|-------|
| User Agent | Matches mobile device strings (Android, iPhone, iPad, etc.) |
| Viewport Width | Less than 1024px |
| Resize Events | Re-checks on window resize |

**Mobile Screen**

When `isMobile === true`, renders dedicated warning screen instead of workspace:

[App.tsx:235-257]()

This prevents layout issues and broken functionality on small screens or touch-only devices.

Sources: App.tsx:33-43, App.tsx:235-257

---

## Render Log Tracking

The application tracks all AI API calls for debugging and cost monitoring.

**Log Callback System**

```mermaid
graph LR
    Service["geminiService<br/>AI operation"]
    
    Service --> Complete["Operation completes<br/>success or failure"]
    Complete --> CreateLog["Create RenderLog object<br/>id, timestamp, type, etc."]
    CreateLog --> Callback["Call logCallback()<br/>renderLogService"]
    
    Callback --> AppEffect["useEffect in App.tsx<br/>Line 129-145"]
    AppEffect --> UpdateState["updateProject()<br/>Append to renderLogs[]"]
    
    UpdateState --> ProjectState["ProjectState.renderLogs[]"]
    ProjectState --> AutoSave["Auto-save to IndexedDB"]
```

**Callback Setup**

Render log callback is configured when a project is loaded:

[App.tsx:129-145]()

**Log Structure**

Each log entry captures:

```typescript
interface RenderLog {
  id: string;                    // Unique log ID
  timestamp: number;             // Unix timestamp
  type: 'character' | 'scene' | 'keyframe' | 'video' | 'script-parsing';
  resourceId: string;            // ID of generated resource
  resourceName: string;          // Human-readable name
  status: 'success' | 'failed';  // Operation result
  model: string;                 // Model used (e.g., 'imagen-3')
  prompt?: string;               // Generation prompt (for debugging)
  error?: string;                // Error message if failed
  inputTokens?: number;          // Token usage (if available)
  outputTokens?: number;
  totalTokens?: number;
  duration?: number;             // Time in milliseconds
}
```

This data enables debugging, cost analysis, and usage tracking (see [Testing & Debugging](#7.5)).

Sources: App.tsx:129-145, types.ts:92-106

---

## Development Workflow Best Practices

### Adding New Features

When extending the application:

1. **Define types first** in `types.ts`
2. **Add service methods** if external APIs needed
3. **Create UI components** following existing patterns
4. **Update ProjectState** if new data needs persistence
5. **Add to auto-save** by including in `ProjectState` interface
6. **Test error handling** for API failures and edge cases

### Working with Services

Service calls should:
- Use `await` for async operations
- Let global error handler catch exceptions (no try-catch needed in components)
- Pass callbacks for progress updates if long-running
- Use render log system for tracking

### State Updates

Always use `updateProject` callback:
- Use object spread for simple updates
- Use functional updates for array transformations
- Never mutate `ProjectState` directly

### Component Organization

Follow modular patterns:
- Extract reusable logic into hooks
- Split large components using re-export pattern
- Keep components under 500 lines
- Document complex state management

### Testing Strategy

Focus areas:
- Service retry logic under network failures
- Auto-save behavior during rapid state changes
- Error recovery flows
- State consistency during concurrent operations

Sources: App.tsx (general patterns)

---

This development guide provides the foundation for working with the BigBanana AI Director codebase. For detailed information on specific subsystems, refer to the child pages [7.1](#7.1) through [7.5](#7.5).

---

