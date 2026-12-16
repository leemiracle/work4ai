<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- hooks/useBookGenerator.ts
- types.ts

</details>



## Purpose and Scope

This document provides a comprehensive overview of NovelGenerator's architectural design, examining how the system organizes its components, manages state, and coordinates complex operations. It covers the layered architecture, the central orchestration pattern, component organization, and key design decisions that enable autonomous novel generation.

For details on the 12-phase generation state machine, see [Generation Pipeline](#3.1). For comprehensive documentation of data structures and interfaces, see [Data Model](#3.2). For in-depth coverage of the tri-modal state persistence strategy, see [State Management](#3.3).

---

## Layered Architecture

NovelGenerator follows a strict layered architecture that separates concerns across five distinct layers. Each layer has well-defined responsibilities and communicates through explicit interfaces.

### System Layers Diagram

```mermaid
graph TB
    subgraph "Presentation Layer"
        App["App.tsx<br/>Main UI Component"]
        ApprovalView["ApprovalView.tsx<br/>Outline Review Interface"]
        BookDisplay["BookDisplay.tsx<br/>Content Renderer"]
        ProgressBar["ProgressBar.tsx<br/>Status Display"]
    end
    
    subgraph "Orchestration Layer"
        BookGen["useBookGenerator Hook<br/>hooks/useBookGenerator.ts<br/>Main Coordinator"]
        GenState["GenerationStep Enum<br/>types.ts:50-66<br/>State Machine Definition"]
    end
    
    subgraph "Execution Layer"
        AgentCoord["agentCoordinator<br/>utils/agentCoordinator.ts<br/>Multi-Agent Orchestration"]
        EditAgent["editingAgent<br/>utils/editingAgent.ts<br/>Chapter Refinement"]
        FinalPass["finalEditingPass<br/>utils/finalEditingPass.ts<br/>Cross-Chapter Review"]
        PolishAgent["professionalPolishAgent<br/>utils/professionalPolishAgent.ts<br/>Final Polish"]
    end
    
    subgraph "Service Layer"
        GeminiSvc["geminiService<br/>services/geminiService.ts<br/>AI API Client"]
        PromptLdr["promptLoader<br/>utils/promptLoader.ts<br/>Template Management"]
        StyleCfg["styleConfig<br/>utils/styleConfig.ts<br/>Writing Guidelines"]
    end
    
    subgraph "External Services"
        GeminiAPI["Google Gemini API<br/>Text Generation"]
        LocalStore["Browser localStorage<br/>State Persistence"]
    end
    
    App --> BookGen
    ApprovalView --> BookGen
    BookDisplay --> BookGen
    ProgressBar --> BookGen
    
    BookGen --> GenState
    BookGen --> AgentCoord
    BookGen --> EditAgent
    BookGen --> FinalPass
    BookGen --> PolishAgent
    
    AgentCoord --> GeminiSvc
    EditAgent --> GeminiSvc
    FinalPass --> GeminiSvc
    PolishAgent --> GeminiSvc
    
    GeminiSvc --> PromptLdr
    GeminiSvc --> StyleCfg
    GeminiSvc --> GeminiAPI
    
    BookGen --> LocalStore
```

**Sources:** [hooks/useBookGenerator.ts:1-342](), [types.ts:50-66](), [utils/agentCoordinator.ts](), [utils/editingAgent.ts](), [utils/finalEditingPass.ts](), [utils/professionalPolishAgent.ts](), [services/geminiService.ts]()

### Layer Responsibilities

| Layer | Primary Files | Responsibility |
|-------|---------------|----------------|
| **Presentation** | `components/*.tsx` | Renders UI, captures user input, displays progress and results |
| **Orchestration** | `hooks/useBookGenerator.ts` | Manages generation workflow, coordinates phases, maintains state |
| **Execution** | `utils/*Agent*.ts`, `utils/*Pass*.ts` | Executes specialized tasks (generation, editing, polish) |
| **Service** | `services/geminiService.ts`, `utils/promptLoader.ts` | Provides AI text generation, manages API communication |
| **External** | Google Gemini API, Browser APIs | Third-party services and browser capabilities |

**Sources:** [hooks/useBookGenerator.ts:1-50](), [components/](), [utils/](), [services/]()

---

## Central Orchestrator: useBookGenerator Hook

The `useBookGenerator` hook serves as the central orchestration point for the entire generation process. It is implemented as a React custom hook that manages state, coordinates execution phases, and provides the public API for UI components.

### Hook Architecture Diagram

```mermaid
graph LR
    subgraph "useBookGenerator Hook State"
        ReactState["React State<br/>useState<br/>UI-reactive data"]
        Refs["useRef Storage<br/>charactersRef<br/>timelineRef<br/>emotionalArcRef<br/>chapterSummariesRef<br/>transitionsRef"]
        LocalStorage["localStorage<br/>Persistent state<br/>Resume capability"]
    end
    
    subgraph "Public API"
        StartGen["startGeneration()<br/>Begin new book"]
        Continue["continueGeneration()<br/>Resume/continue"]
        Reset["resetGenerator()<br/>Clear all state"]
        Regenerate["regenerateOutline()<br/>Retry outline"]
    end
    
    subgraph "Internal Functions"
        GenOutline["_generateOutline()<br/>Create story plan"]
        SaveState["_saveStateToLocalStorage()<br/>Persist progress"]
        SaveDraft["_saveChapterDraft()<br/>Save intermediate"]
    end
    
    PublicAPI --> ReactState
    PublicAPI --> Refs
    InternalFns --> ReactState
    InternalFns --> Refs
    InternalFns --> LocalStorage
    
    StartGen --> GenOutline
    Continue --> GenOutline
    GenOutline --> SaveState
    SaveState --> LocalStorage
    SaveDraft --> LocalStorage
```

**Sources:** [hooks/useBookGenerator.ts:342-544](), [hooks/useBookGenerator.ts:383-410](), [hooks/useBookGenerator.ts:412-453]()

### Hook Responsibilities

The `useBookGenerator` hook manages:

1. **State Coordination**: Maintains generation state across 12 distinct phases via the `GenerationStep` enum
2. **Phase Orchestration**: Sequences outline generation, character extraction, chapter planning, chapter generation, editing passes, and final compilation
3. **Persistence Management**: Saves progress to `localStorage` at key checkpoints, enabling resume after browser refresh
4. **Error Handling**: Captures errors, sets error state, and preserves partial progress
5. **Progress Tracking**: Exposes current step, chapter progress, and loading status to UI components

**Key State Variables:**

- `currentStep: GenerationStep` - Current phase in the state machine [hooks/useBookGenerator.ts:354]()
- `generatedChapters: ChapterData[]` - Array of completed/in-progress chapters [hooks/useBookGenerator.ts:367]()
- `parsedChapterPlans: ParsedChapterPlan[]` - Detailed plans for each chapter [hooks/useBookGenerator.ts:365]()
- `currentStoryOutline: string` - The approved story outline [hooks/useBookGenerator.ts:360]()
- `finalBookContent: string | null` - Compiled book output [hooks/useBookGenerator.ts:372]()

**Sources:** [hooks/useBookGenerator.ts:342-382](), [types.ts:50-66]()

---

## Component Organization

The codebase is organized into a clear directory structure that reflects the layered architecture:

### Directory Structure

```
NovelGenerator/
├── components/           # React UI components (Presentation Layer)
│   ├── App.tsx          # Main application component
│   ├── ApprovalView.tsx # Outline approval interface
│   ├── BookDisplay.tsx  # Final book renderer
│   └── ProgressBar.tsx  # Generation progress display
│
├── hooks/               # React hooks (Orchestration Layer)
│   └── useBookGenerator.ts  # Central orchestrator hook
│
├── utils/               # Utility functions (Execution Layer)
│   ├── agentCoordinator.ts       # Multi-agent system
│   ├── editingAgent.ts           # Chapter editing logic
│   ├── finalEditingPass.ts       # Cross-chapter editing
│   ├── professionalPolishAgent.ts # Final polish pass
│   ├── consistencyChecker.ts     # Continuity validation
│   ├── coherenceManager.ts       # Story consistency tracking
│   ├── storyContextDB.ts         # Character/plot state database
│   ├── promptLoader.ts           # Prompt template system
│   └── styleConfig.ts            # Writing style guidelines
│
├── services/            # External service clients (Service Layer)
│   └── geminiService.ts # Google Gemini API client
│
├── constants/           # Configuration values
│   ├── constants.ts     # Model names, API settings
│   └── generationParams.ts # AI generation parameters
│
└── types.ts             # TypeScript type definitions
```

**Sources:** File system structure

### Component Interaction Pattern

```mermaid
graph TB
    User["User Interaction"]
    
    User --> AppComp["App.tsx<br/>Conditional Rendering"]
    
    AppComp --> GenHook["useBookGenerator Hook<br/>State & Orchestration"]
    
    GenHook --> CheckStep{"currentStep?"}
    
    CheckStep -->|"Idle"| InputUI["User Input Form"]
    CheckStep -->|"WaitingForOutlineApproval"| ApprovalUI["ApprovalView.tsx<br/>Outline Review"]
    CheckStep -->|"GeneratingChapters"| ProgressUI["ProgressBar.tsx<br/>Chapter Progress"]
    CheckStep -->|"Done"| DisplayUI["BookDisplay.tsx<br/>Final Book View"]
    
    GenHook --> Execution["Execution Layer<br/>Agents & Passes"]
    GenHook --> Services["Service Layer<br/>geminiService"]
    
    Execution --> Services
    Services --> ExtAPI["Google Gemini API"]
```

**Sources:** [components/App.tsx](), [hooks/useBookGenerator.ts:342-544]()

---

## Architectural Patterns

NovelGenerator employs several key design patterns that enable its complex autonomous generation capabilities:

### 1. State Machine Pattern

The generation process is modeled as a finite state machine with 12 distinct states defined in the `GenerationStep` enum:

```typescript
// From types.ts:50-66
enum GenerationStep {
  Idle = "Idle",
  UserInput = "Waiting for User Input",
  GeneratingOutline = "Generating Story Outline...",
  WaitingForOutlineApproval = "Waiting for Outline Approval",
  ExtractingCharacters = "Extracting Characters from Outline...",
  GeneratingChapterPlan = "Generating Detailed Chapter-by-Chapter Plan...",
  GeneratingChapters = "Generating Chapters...",
  FinalEditingPass = "Final Editing Pass - Polishing All Chapters...",
  ProfessionalPolish = "Professional Polish - Final Refinement...",
  FinalizingTransitions = "Finalizing Chapter Transitions & Openings...",
  CompilingBook = "Compiling Final Book...",
  Done = "Book Generation Complete!",
  Error = "An Error Occurred"
}
```

State transitions are strictly controlled by the orchestrator, ensuring the process moves through phases in the correct order. The state machine pattern provides:

- **Predictable flow**: Each state has well-defined entry/exit conditions
- **Resumability**: Current state is persisted to `localStorage`, allowing resume after interruption
- **Progress tracking**: UI can render appropriate components based on current state
- **Error recovery**: Error state allows graceful degradation and state preservation

**Sources:** [types.ts:50-66](), [hooks/useBookGenerator.ts:354]()

### 2. Coordinated Sequential Agents

Unlike typical multi-agent systems that run agents in parallel, NovelGenerator uses **sequential coordination** where each agent builds on previous agents' outputs:

```mermaid
graph LR
    Input["Chapter Plan<br/>& Context"]
    
    Input --> Struct["Structure Agent<br/>Creates prose framework<br/>with SLOT markers"]
    
    Struct --> Char["Character Agent<br/>Fills dialogue & emotion<br/>SLOT markers"]
    
    Char --> Scene["Scene Agent<br/>Fills description &<br/>atmosphere SLOTs"]
    
    Scene --> Synth["Synthesis Agent<br/>Integrates all content<br/>Removes markers"]
    
    Synth --> Output["Complete Chapter<br/>First Draft"]
```

This pattern ensures consistency because each agent receives the full context plus all previous agents' modifications. The slot-based approach prevents conflicts where parallel agents might generate contradictory content.

**Sources:** [utils/agentCoordinator.ts](), [hooks/useBookGenerator.ts:889-933]()

### 3. Multi-Pass Refinement

Generated content passes through multiple quality gates, each with a specific focus:

| Pass | Module | Focus | Typical Changes |
|------|--------|-------|-----------------|
| **First Draft** | `agentCoordinator` | Content generation | Creates complete chapter |
| **Light Polish** | `editingAgent` | Rhythm, pacing | 5-15 refinements |
| **Consistency Check** | `consistencyChecker` | Fact validation | Flags contradictions |
| **Final Editing** | `finalEditingPass` | Cross-chapter continuity | 10-30 fixes per book |
| **Professional Polish** | `professionalPolishAgent` | Publication quality | Subtext, emotional depth |

Each pass is optional based on heuristics. For example, `shouldPerformFinalPass()` checks if the book has sufficient chapters to warrant cross-chapter editing.

**Sources:** [hooks/useBookGenerator.ts:970-1025](), [hooks/useBookGenerator.ts:1122-1153](), [hooks/useBookGenerator.ts:1156-1183]()

### 4. Schema-Driven Generation

The system uses structured JSON schemas to guide AI generation, ensuring output conforms to expected formats:

```mermaid
graph TB
    Request["Generation Request"]
    
    Request --> Schema["JSON Schema Definition<br/>createOptimizedChapterPlanSchema()<br/>or createExpandedChapterPlanSchema()"]
    
    Schema --> Gemini["Google Gemini API<br/>generateGeminiText()"]
    
    Gemini --> Response["Structured JSON Response"]
    
    Response --> Parse["JSON.parse()"]
    
    Parse --> Validate{"Valid?"}
    
    Validate -->|Yes| Use["Use parsed data"]
    Validate -->|No| Retry["Retry with fallback schema"]
    
    Retry --> Schema
```

Example schemas:
- **Outline Schema**: Ensures outline has proper structure
- **Chapter Plan Schema**: Defines 16-35 fields per chapter (optimized vs. expanded)
- **Analysis Schema**: Extracts metrics (pacing, dialogue ratio, word count, key events)
- **Character Update Schema**: Tracks character state changes

**Sources:** [hooks/useBookGenerator.ts:26-72](), [hooks/useBookGenerator.ts:78-340](), [hooks/useBookGenerator.ts:626-730]()

### 5. Defensive Error Handling

The system implements multiple layers of error resilience:

1. **Service Layer**: `geminiService` handles API errors with retry logic and exponential backoff
2. **Orchestration Layer**: `useBookGenerator` wraps operations in try-catch blocks, preserves partial progress
3. **Schema Validation**: Retry with alternative schemas if parsing fails
4. **Fallback Content**: Continue with existing content if refinement passes fail

Example from chapter generation:

```typescript
// hooks/useBookGenerator.ts:1021-1024
} catch (e) {
    console.warn(`Light polish failed for chapter ${i}, using hybrid content. Error:`, e);
    refinedChapterContent = chapterContent; // Use hybrid content as-is
}
```

**Sources:** [hooks/useBookGenerator.ts:1021-1024](), [hooks/useBookGenerator.ts:1230-1238](), [services/geminiService.ts]()

---

## State Management Approach

NovelGenerator employs a **tri-modal state management strategy** that balances UI reactivity, performance, and persistence. This high-level overview introduces the approach; see [State Management](#3.3) for implementation details.

### Three State Storage Mechanisms

```mermaid
graph TB
    subgraph "React useState"
        UIState["currentStep<br/>isLoading<br/>error<br/>generatedChapters<br/>All UI-reactive data"]
    end
    
    subgraph "React useRef"
        RefState["charactersRef<br/>timelineRef<br/>emotionalArcRef<br/>chapterSummariesRef<br/>transitionsRef<br/>High-frequency mutable data"]
    end
    
    subgraph "Browser localStorage"
        PersistedState["Full state snapshot<br/>Saved at checkpoints<br/>Enables resume"]
    end
    
    UIUpdate["UI Update"] --> UIState
    UIState --> Render["Component Re-render"]
    
    FreqUpdate["Frequent Mutation<br/>No re-render needed"] --> RefState
    RefState --> DirectAccess["Direct Access<br/>No re-render"]
    
    Checkpoint["Generation Checkpoint"] --> Save["_saveStateToLocalStorage()"]
    Save --> PersistedState
    
    PageLoad["Page Load"] --> Load["Load from localStorage"]
    Load --> Restore["Restore all state"]
    Restore --> UIState
    Restore --> RefState
```

**Why Three Mechanisms?**

1. **React State (`useState`)**: For data that should trigger component re-renders (UI progress, current step, chapter array for display)
2. **React Refs (`useRef`)**: For high-frequency mutable data that doesn't need to trigger re-renders (character state updates during generation, timeline tracking)
3. **localStorage**: For persistence across browser sessions (entire state snapshot saved at key checkpoints)

**Sources:** [hooks/useBookGenerator.ts:376-381](), [hooks/useBookGenerator.ts:383-410](), [hooks/useBookGenerator.ts:474-514]()

### Persistence Strategy

State is saved to `localStorage` at critical checkpoints:

- After outline generation [hooks/useBookGenerator.ts:556]()
- After character extraction [hooks/useBookGenerator.ts:621]()
- After each chapter generation [hooks/useBookGenerator.ts:1114]()
- After editing passes [hooks/useBookGenerator.ts:1152](), [hooks/useBookGenerator.ts:1182]()
- When final book is compiled [hooks/useBookGenerator.ts:467-471]()

Intermediate chapter drafts are also saved during generation:

```typescript
// hooks/useBookGenerator.ts:412-453
const _saveChapterDraft = useCallback((
  chapterIndex: number,
  content: string,
  stage: ChapterGenerationStage,
  additionalData?: Partial<ChapterData>
) => {
  setGeneratedChapters(prev => {
    const updated = [...prev];
    // Save version to draft history
    const newDraftVersion = { stage, content, timestamp: Date.now() };
    updated[chapterIndex] = {
      ...existingChapter,
      ...additionalData,
      content,
      generationStage: stage,
      draftVersions: [...existingChapters.draftVersions, newDraftVersion]
    };
    return updated;
  });
  setTimeout(() => _saveStateToLocalStorage(), 100);
}, [_saveStateToLocalStorage]);
```

This enables:
- **Resume capability**: User can close browser and resume generation later
- **Version history**: Each chapter stores draft versions from different stages
- **Fault tolerance**: System preserves progress even if errors occur

**Sources:** [hooks/useBookGenerator.ts:412-453](), [hooks/useBookGenerator.ts:383-410]()

---

## Error Propagation and Recovery

Errors can occur at multiple layers. The system handles them with layer-appropriate strategies:

### Error Flow Diagram

```mermaid
graph TB
    ExtError["External API Error<br/>Google Gemini API"]
    
    ExtError --> ServiceLayer["Service Layer<br/>geminiService.ts"]
    
    ServiceLayer --> Categorize{"Error Type?"}
    
    Categorize -->|"Rate Limit<br/>Overload"| Retry["Exponential Backoff Retry<br/>Smart delays"]
    Categorize -->|"Invalid API Key<br/>Quota Exceeded"| Fail["Fail Fast<br/>Throw error"]
    Categorize -->|"Timeout<br/>Network"| RetryNetwork["Network Retry<br/>Limited attempts"]
    
    Retry --> Success{"Success?"}
    RetryNetwork --> Success
    
    Success -->|Yes| Return["Return Result"]
    Success -->|No| PropagateUp["Propagate to Orchestrator"]
    Fail --> PropagateUp
    
    PropagateUp --> Orchestrator["useBookGenerator<br/>try-catch blocks"]
    
    Orchestrator --> Preserve["Preserve Partial Progress<br/>_saveStateToLocalStorage()"]
    Orchestrator --> SetError["Set error state<br/>Display to user"]
    
    Preserve --> LocalStorage["localStorage"]
```

**Error Categories:**

| Category | Handling Strategy | Example |
|----------|-------------------|---------|
| **Transient** | Retry with exponential backoff | Rate limits, service overload |
| **Permanent** | Fail fast, no retry | Invalid API key, quota exceeded |
| **Generation** | Use fallback content, continue | Polish fails → use previous version |
| **Validation** | Retry with alternative schema | Invalid JSON → try expanded schema |

**Sources:** [services/geminiService.ts](), [hooks/useBookGenerator.ts:1230-1238](), [hooks/useBookGenerator.ts:669-694]()

---

## Execution Flow: High-Level Example

To illustrate how the layers interact, here's the execution flow for generating a single chapter:

```mermaid
sequenceDiagram
    participant User
    participant App as App.tsx
    participant Hook as useBookGenerator
    participant Coord as agentCoordinator
    participant Service as geminiService
    participant API as Gemini API
    
    User->>App: Clicks "Continue Generation"
    App->>Hook: continueGeneration()
    
    Hook->>Hook: setCurrentStep(GeneratingChapters)
    Hook->>Hook: _saveStateToLocalStorage()
    
    loop For each chapter
        Hook->>Coord: generateChapter(input)
        
        Coord->>Service: Structure Agent call
        Service->>API: generateGeminiText()
        API-->>Service: Prose framework with [SLOTs]
        Service-->>Coord: Framework text
        
        Coord->>Service: Character Agent call
        Service->>API: generateGeminiText()
        API-->>Service: Dialogue filled in [SLOTs]
        Service-->>Coord: Character content
        
        Coord->>Service: Scene Agent call
        Service->>API: generateGeminiText()
        API-->>Service: Descriptions filled in [SLOTs]
        Service-->>Coord: Scene content
        
        Coord->>Service: Synthesis Agent call
        Service->>API: generateGeminiText()
        API-->>Service: Integrated chapter
        Service-->>Coord: Final draft
        
        Coord-->>Hook: hybridResult
        
        Hook->>Hook: _saveChapterDraft(FirstDraft)
        Hook->>Hook: Light polish pass
        Hook->>Hook: _saveChapterDraft(LightPolish)
        Hook->>Hook: Consistency check
        Hook->>Hook: _saveChapterDraft(Complete)
        Hook->>Hook: Update UI state
    end
    
    Hook->>Hook: setCurrentStep(FinalEditingPass)
    Hook->>App: State update triggers re-render
    App->>User: Display updated progress
```

**Key Observations:**

1. **Single Entry Point**: All operations flow through `useBookGenerator`
2. **Service Abstraction**: `geminiService` shields from API details
3. **Incremental Persistence**: State saved after each significant step
4. **UI Reactivity**: State updates trigger automatic UI re-renders
5. **Error Boundaries**: Each layer handles its own errors before propagating

**Sources:** [hooks/useBookGenerator.ts:559-1238](), [utils/agentCoordinator.ts](), [services/geminiService.ts]()

---

## Summary

NovelGenerator's architecture demonstrates several sophisticated design principles:

- **Separation of Concerns**: Five distinct layers with clear boundaries
- **Single Orchestrator**: `useBookGenerator` hook coordinates all operations
- **Sequential Coordination**: Agents build on each other's outputs rather than working in parallel
- **Multi-Pass Quality**: Content refined through multiple specialized passes
- **Resilient Persistence**: Tri-modal state management enables resume capability
- **Defensive Design**: Multiple error handling layers prevent complete failures

This architecture enables the system to generate publication-quality novels autonomously while maintaining consistency, handling failures gracefully, and providing transparent progress to users.

**Sources:** [hooks/useBookGenerator.ts:1-2100](), [types.ts:1-205](), [utils/agentCoordinator.ts](), [services/geminiService.ts](), [components/App.tsx]()

---

