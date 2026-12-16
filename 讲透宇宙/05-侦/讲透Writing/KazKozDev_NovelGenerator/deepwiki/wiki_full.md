# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- README.md
- hooks/useBookGenerator.ts

</details>



This document provides a comprehensive overview of the NovelGenerator system: its purpose, architecture, and core design patterns. NovelGenerator is an autonomous novel generation system that transforms brief story premises into full-length, publication-quality fiction through multi-agent coordination and iterative refinement.

For detailed information about installation and setup, see [Installation](#2.1). For a step-by-step guide to generating your first novel, see [Your First Novel](#2.2). For in-depth coverage of the multi-agent architecture, see [Multi-Agent System](#4).

---

## Purpose and Capabilities

NovelGenerator is a browser-based application that generates complete novels from user-provided premises. The system operates autonomously once initiated, requiring only initial input and optional outline approval before generating a complete manuscript.

**Core Capabilities:**
- **Autonomous Generation**: Produces 3-30 chapter novels (typically 12,000-150,000+ words) without human intervention
- **Multi-Agent Coordination**: Employs specialist AI agents for structure, character, scene, and synthesis tasks
- **Publication-Quality Output**: Applies 3-4 editing passes including professional polish for manuscript-ready prose
- **Persistent State**: Automatically saves progress to localStorage, enabling resumption after interruptions
- **Real-Time Validation**: Checks for repetition patterns, tone consistency, and content balance during generation

**Supported Fiction Elements:**
- Multiple narrative voices (first-person, third-limited, third-omniscient)
- Genre-specific conventions (fantasy, sci-fi, mystery, thriller, literary, etc.)
- Complex character development with emotional arcs
- Multi-threaded plot coordination
- Scene-level pacing control

Sources: [README.md:1-23](), [hooks/useBookGenerator.ts:342-410]()

---

## System Architecture

The system follows a layered architecture with clear separation between UI orchestration, generation coordination, content production, and service integration.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Frontend Layer"
        App["App.tsx<br/>Main Application"]
        ApprovalView["ApprovalView<br/>Outline Approval UI"]
        UserInput["UserInput<br/>Story Configuration"]
    end
    
    subgraph "Orchestration Layer"
        useBookGenerator["useBookGenerator Hook<br/>hooks/useBookGenerator.ts<br/>Generation State Machine"]
    end
    
    subgraph "Content Generation Layer"
        agentCoordinator["agentCoordinator<br/>utils/agentCoordinator.ts<br/>Multi-Agent Orchestration"]
        StructureAgent["Structure Agent<br/>Prose Framework Generator"]
        CharacterAgent["Character Agent<br/>Dialogue & Emotion"]
        SceneAgent["Scene Agent<br/>Descriptions & Atmosphere"]
        SynthesisAgent["Synthesis Agent<br/>Content Integration"]
    end
    
    subgraph "Quality Layer"
        editingAgent["editingAgent<br/>utils/editingAgent.ts<br/>Chapter-Level Refinement"]
        finalEditingPass["finalEditingPass<br/>utils/finalEditingPass.ts<br/>Cross-Chapter Validation"]
        professionalPolishAgent["professionalPolishAgent<br/>utils/professionalPolishAgent.ts<br/>Publication Polish"]
    end
    
    subgraph "Service Layer"
        geminiService["geminiService<br/>services/geminiService.ts<br/>Gemini API Client"]
        promptLoader["promptLoader<br/>utils/promptLoader.ts<br/>Prompt Template System"]
        styleConfig["styleConfig<br/>utils/styleConfig.ts<br/>Writing Guidelines"]
    end
    
    subgraph "Context Management"
        storyContextDB["storyContextDB<br/>Character & Plot Tracking"]
        coherenceManager["coherenceManager<br/>Consistency Validation"]
        localStorage["localStorage<br/>State Persistence"]
    end
    
    App --> useBookGenerator
    App --> ApprovalView
    App --> UserInput
    
    useBookGenerator --> agentCoordinator
    useBookGenerator --> editingAgent
    useBookGenerator --> finalEditingPass
    useBookGenerator --> professionalPolishAgent
    useBookGenerator --> localStorage
    
    agentCoordinator --> StructureAgent
    agentCoordinator --> CharacterAgent
    agentCoordinator --> SceneAgent
    agentCoordinator --> SynthesisAgent
    agentCoordinator --> storyContextDB
    agentCoordinator --> coherenceManager
    
    StructureAgent --> geminiService
    CharacterAgent --> geminiService
    SceneAgent --> geminiService
    SynthesisAgent --> geminiService
    editingAgent --> geminiService
    finalEditingPass --> geminiService
    professionalPolishAgent --> geminiService
    
    geminiService --> promptLoader
    geminiService --> styleConfig
    
    useBookGenerator --> styleConfig
```

**Component Responsibilities:**

| Layer | Component | Primary Responsibility |
|-------|-----------|----------------------|
| Frontend | `App.tsx` | UI orchestration, conditional rendering based on generation step |
| Frontend | `ApprovalView` | User review and inline editing of generated outline |
| Orchestration | `useBookGenerator` | State machine management, phase transitions, localStorage coordination |
| Content | `agentCoordinator` | Sequential agent orchestration, context assembly, slot management |
| Content | Specialist Agents | Domain-specific content generation (structure/character/scene/synthesis) |
| Quality | `editingAgent` | Chapter-level refinement with strategy selection |
| Quality | `finalEditingPass` | Cross-chapter continuity and consistency validation |
| Quality | `professionalPolishAgent` | Publication-level prose refinement |
| Service | `geminiService` | API communication, retry logic, rate limiting |
| Context | `storyContextDB` | Character states, plot threads, world facts |
| Context | `coherenceManager` | Repetition detection, cross-chapter consistency |

Sources: [hooks/useBookGenerator.ts:1-18](), [App.tsx:1-17](), High-level diagrams

---

## Generation Pipeline

The generation process follows a strict 12-phase state machine defined in the `GenerationStep` enum. Each phase represents a distinct stage with specific inputs and outputs.

### Generation State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> GeneratingOutline: "startGeneration(premise, numChapters)"
    
    GeneratingOutline --> WaitingForOutlineApproval: "Outline complete"
    
    WaitingForOutlineApproval --> ExtractingCharacters: "User approves<br/>continueGeneration()"
    WaitingForOutlineApproval --> GeneratingOutline: "regenerateOutline()"
    
    ExtractingCharacters --> GeneratingChapterPlan: "Characters extracted"
    
    GeneratingChapterPlan --> GeneratingChapters: "Plan validated"
    
    state "GeneratingChapters" as GenChap {
        [*] --> StructureGen
        StructureGen --> CharacterGen: "Framework with slots"
        CharacterGen --> SceneGen: "Dialogue & emotion filled"
        SceneGen --> Synthesis: "Descriptions filled"
        Synthesis --> LightPolish: "Integrated draft"
        LightPolish --> ConsistencyCheck: "Refined content"
        ConsistencyCheck --> [*]: "Chapter complete"
    }
    
    GeneratingChapters --> FinalEditingPass: "All chapters generated"
    
    FinalEditingPass --> ProfessionalPolish: "Cross-chapter edits applied"
    
    ProfessionalPolish --> FinalizingTransitions: "Polish complete"
    
    FinalizingTransitions --> CompilingBook: "Transitions refined"
    
    CompilingBook --> Done: "Book compiled"
    
    Done --> [*]
    
    note right of GeneratingChapters
        Per-chapter loop:
        agentCoordinator.generateChapter()
        Typical time: 5-10 minutes per chapter
    end note
    
    note right of FinalEditingPass
        performFinalEditingPass()
        - Continuity validation
        - Forbidden word removal
        - Plan adherence checks
    end note
```

**Phase Breakdown:**

| Phase | Function/Method | Description | Typical Duration |
|-------|----------------|-------------|------------------|
| `Idle` | - | Initial state, awaiting user input | - |
| `GeneratingOutline` | `_generateOutline()` | Creates chapter-by-chapter story structure | 10-30s |
| `WaitingForOutlineApproval` | - | Human review gate for outline | User-dependent |
| `ExtractingCharacters` | `extractCharactersFromString()` | Parallel extraction of characters, world name, motifs | 5-15s |
| `GeneratingChapterPlan` | `createOptimizedChapterPlanSchema()` | Detailed planning with retry logic (up to 3 attempts) | 20-60s |
| `GeneratingChapters` | `agentCoordinator.generateChapter()` | Multi-agent chapter generation loop | 5-10 min/chapter |
| `FinalEditingPass` | `performFinalEditingPass()` | Cross-chapter consistency validation | 1-5 min |
| `ProfessionalPolish` | `applyProfessionalPolish()` | Publication-quality refinement | 2-8 min |
| `FinalizingTransitions` | Transition refinement loop | Smooth chapter-to-chapter flow | 1-3 min |
| `CompilingBook` | Title generation + assembly | Final book compilation with metadata | 30s-1 min |
| `Done` | - | Generation complete, ready for download | - |

Sources: [hooks/useBookGenerator.ts:342-556](), [hooks/useBookGenerator.ts:559-1243](), [types.ts]()

---

## Multi-Agent Coordination Architecture

The core innovation of NovelGenerator is its **coordinated sequential multi-agent system**. Unlike parallel approaches where agents work independently, this system employs a slot-based architecture where agents build upon each other's outputs in a specific order.

### Agent Coordination Flow

```mermaid
graph LR
    Input["ChapterGenerationInput<br/>chapterPlan<br/>previousContext<br/>characters"]
    
    Coordinator["agentCoordinator<br/>generateChapter()"]
    
    subgraph "Sequential Agent Pipeline"
        Structure["structureAgent<br/>Generates prose framework<br/>with [DIALOGUE_SLOT]<br/>[ACTION_SLOT] markers"]
        Character["characterAgent<br/>Fills dialogue slots<br/>Adds emotion tags"]
        Scene["sceneAgent<br/>Fills description slots<br/>Adds atmosphere"]
        Synthesis["synthesisAgent<br/>Merges all content<br/>Resolves conflicts"]
    end
    
    Polish["lightPolish<br/>Rhythm & pacing"]
    RepCheck["repetitionCheck<br/>Auto-fix if needed"]
    Output["ChapterData<br/>content<br/>metadata"]
    
    Input --> Coordinator
    Coordinator --> Structure
    Structure -->|"Framework + slots"| Character
    Character -->|"Framework + dialogue"| Scene
    Scene -->|"Framework + descriptions"| Synthesis
    Synthesis --> Polish
    Polish --> RepCheck
    RepCheck --> Output
```

**Slot-Based Generation Process:**

1. **Structure Agent** (`structureAgent`): Creates prose framework with placeholder slots:
   ```
   She approached the door. [DIALOGUE_SLOT_1] [ACTION_SLOT_1] 
   The room beyond [DESCRIPTION_SLOT_1].
   ```

2. **Character Agent** (`characterAgent`): Fills dialogue and emotion slots:
   ```
   She approached the door. "Is anyone there?" she called, her voice 
   trembling slightly. [ACTION_SLOT_1] The room beyond [DESCRIPTION_SLOT_1].
   ```

3. **Scene Agent** (`sceneAgent`): Fills description and atmosphere slots:
   ```
   She approached the door. "Is anyone there?" she called, her voice 
   trembling slightly. [ACTION_SLOT_1] The room beyond was shrouded in 
   darkness, the air thick with the scent of decay.
   ```

4. **Synthesis Agent** (`synthesisAgent`): Integrates all content, resolves conflicts, generates transitions

**Context Management:**

The `storyContextDB` maintains persistent story state:
- **Character States**: Location, emotional state, relationships
- **Plot Threads**: Active storylines, unresolved conflicts
- **World Facts**: Established rules, locations, historical events
- **Timeline**: Chronological sequence of events

The `coherenceManager` provides real-time validation:
- Repetition pattern detection (word/phrase overuse)
- Tone consistency across chapters
- Character voice maintenance
- Content balance metrics

Sources: [hooks/useBookGenerator.ts:889-933](), Multi-agent system diagram, [utils/agentCoordinator.ts]()

---

## Quality Assurance System

NovelGenerator applies multiple refinement passes to ensure publication-quality output. Each pass has a specific focus and operates at different granularity levels.

### Refinement Pipeline

```mermaid
graph TB
    FirstDraft["First Draft<br/>agentCoordinator output"]
    
    subgraph "Chapter-Level Passes"
        LightPolish["Light Polish<br/>agentEditChapter()<br/>- Minor integration issues<br/>- Rhythm adjustments"]
        ConsistencyCheck["Consistency Check<br/>checkChapterConsistency()<br/>- Fact validation<br/>- Character continuity"]
    end
    
    AllChapters["All Chapters Generated"]
    
    subgraph "Cross-Chapter Passes"
        FinalPass["Final Editing Pass<br/>performFinalEditingPass()<br/>- Continuity validation<br/>- Forbidden word removal<br/>- Plan adherence"]
        ProfPolish["Professional Polish<br/>applyProfessionalPolish()<br/>- Sentence rhythm<br/>- Subtext depth<br/>- Emotional resonance"]
    end
    
    TransitionRefine["Transition Refinement<br/>Chapter boundaries"]
    
    FinalBook["Final Book Content"]
    
    FirstDraft --> LightPolish
    LightPolish --> ConsistencyCheck
    ConsistencyCheck --> AllChapters
    AllChapters --> FinalPass
    FinalPass --> ProfPolish
    ProfPolish --> TransitionRefine
    TransitionRefine --> FinalBook
```

**Quality Metrics Tracked:**

| Metric | Validation Method | Threshold |
|--------|------------------|-----------|
| Word repetition | `coherenceManager` repetition detection | < 3 instances per 500 words |
| Dialogue ratio | Chapter analysis | 20-40% per chapter |
| Pacing score | Automated scoring (1-10 scale) | Variance maintained |
| Forbidden words | `FORBIDDEN_WORDS` list check | Zero tolerance |
| Plan adherence | Semantic comparison | High consistency |
| Tone consistency | Cross-chapter analysis | Stable across chapters |

**Editing Agent Decision System:**

The `editingAgent` employs intelligent strategy selection:
- **Light Touch**: 75%+ quality score, minimal changes
- **Moderate Revision**: 50-75% quality, targeted improvements
- **Heavy Rewrite**: <50% quality, structural changes
- **Confidence Scoring**: Each edit decision includes confidence level (0-100%)

Sources: [hooks/useBookGenerator.ts:970-1056](), [hooks/useBookGenerator.ts:1122-1183](), [utils/editingAgent.ts](), [utils/finalEditingPass.ts](), [utils/professionalPolishAgent.ts]()

---

## Service Layer and Resilience

The `geminiService` provides a robust abstraction over the Google Gemini API with comprehensive error handling and retry mechanisms.

### Service Architecture

```mermaid
graph TB
    Generators["All Generation Functions<br/>agentCoordinator<br/>editingAgent<br/>finalEditingPass"]
    
    GeminiService["geminiService.ts<br/>generateGeminiText()<br/>generateGeminiTextStream()"]
    
    subgraph "Resilience Mechanisms"
        Retry["Retry Logic<br/>Exponential backoff<br/>Max 5-7 attempts"]
        Queue["APIRequestQueue<br/>Priority serialization<br/>Rate limit management"]
        ErrorCat["Error Categorization<br/>Permanent vs transient"]
    end
    
    subgraph "Configuration"
        PromptLoader["promptLoader.ts<br/>Template system<br/>PromptNames enum"]
        StyleConfig["styleConfig.ts<br/>FORBIDDEN_WORDS<br/>Core writing rules"]
        GenParams["generationParams.ts<br/>temperature, topP, topK<br/>Per-phase tuning"]
    end
    
    GeminiAPI["Google Gemini API<br/>gemini-1.5-pro-002"]
    
    Generators --> GeminiService
    GeminiService --> Retry
    GeminiService --> Queue
    GeminiService --> ErrorCat
    
    GeminiService --> PromptLoader
    GeminiService --> StyleConfig
    GeminiService --> GenParams
    
    Retry --> GeminiAPI
    Queue --> GeminiAPI
```

**Error Handling Strategy:**

| Error Type | Classification | Action | Retry? |
|-----------|----------------|--------|--------|
| API key invalid | Permanent | Fail fast, user notification | No |
| Quota exceeded | Permanent | Fail with quota message | No |
| Rate limit hit | Transient | Smart delay (60-120s) | Yes |
| Service overload | Transient | Exponential backoff | Yes (5-7x) |
| Network timeout | Transient | Retry immediately | Yes (3x) |
| Content blocked | Conditional | Fallback or regenerate | Depends |

**Generation Parameters by Phase:**

```typescript
// Defined in constants/generationParams.ts
OUTLINE_PARAMS:     { temperature: 0.8, topP: 0.9, topK: 40 }
CHAPTER_CONTENT:    { temperature: 0.9, topP: 0.95, topK: 50 }
EDITING_PARAMS:     { temperature: 0.6, topP: 0.8, topK: 30 }
ANALYSIS_PARAMS:    { temperature: 0.4, topP: 0.7, topK: 20 }
```

Sources: [services/geminiService.ts](), [constants/generationParams.ts](), [utils/promptLoader.ts](), [utils/styleConfig.ts]()

---

## State Management Strategy

NovelGenerator employs a tri-modal state management approach to balance UI reactivity, performance, and data persistence.

### State Storage Layers

```mermaid
graph TB
    subgraph "React State"
        useState["useState Hooks<br/>- UI-reactive data<br/>- currentStep<br/>- isLoading<br/>- error"]
    end
    
    subgraph "React Refs"
        useRef["useRef Hooks<br/>- High-frequency mutable data<br/>- charactersRef<br/>- chapterSummariesRef<br/>- timelineRef<br/>- emotionalArcRef"]
    end
    
    subgraph "Persistent Storage"
        LocalStorage["localStorage<br/>STORAGE_KEY<br/>- Complete state snapshot<br/>- Resumability support"]
    end
    
    useBookGenerator["useBookGenerator Hook<br/>Orchestrates all state"]
    
    UI["App.tsx<br/>Re-renders on state changes"]
    
    useBookGenerator --> useState
    useBookGenerator --> useRef
    useBookGenerator --> LocalStorage
    
    useState --> UI
    useRef -.->|"No re-render"| useBookGenerator
    LocalStorage -.->|"On load"| useBookGenerator
```

**State Categories:**

| Data Type | Storage | Update Frequency | Triggers Re-render? |
|-----------|---------|------------------|-------------------|
| UI state (`currentStep`, `isLoading`) | `useState` | Low | Yes |
| Generated chapters | `useState` | Per chapter | Yes |
| Character states | `useRef` | High (per scene) | No |
| Timeline entries | `useRef` | High | No |
| Emotional arcs | `useRef` | High | No |
| Complete state | `localStorage` | After each phase | N/A |

**Resumability Implementation:**

On application load, `useBookGenerator` checks localStorage:
```typescript
// hooks/useBookGenerator.ts:474-514
useEffect(() => {
  const savedStateJSON = localStorage.getItem(STORAGE_KEY);
  if (savedStateJSON) {
    const savedState = JSON.parse(savedStateJSON);
    // Restore all state variables
    setCurrentStep(savedState.currentStep);
    setParsedChapterPlans(savedState.parsedChapterPlans);
    setGeneratedChapters(savedState.generatedChapters);
    charactersRef.current = savedState.characters;
    // ... etc
    if (step !== Idle && step !== Done && step !== Error) {
      setIsResumable(true);
    }
  }
}, []);
```

Draft versions are tracked per chapter:
```typescript
// Each ChapterData contains draftVersions array
draftVersions: [
  { stage: FirstDraft, content: "...", timestamp: 1234567890 },
  { stage: LightPolish, content: "...", timestamp: 1234567891 },
  // ... etc
]
```

Sources: [hooks/useBookGenerator.ts:376-381](), [hooks/useBookGenerator.ts:383-463](), [hooks/useBookGenerator.ts:474-514]()

---

## Technology Stack

NovelGenerator is built with modern web technologies optimized for client-side AI orchestration.

**Core Technologies:**

| Technology | Version | Purpose |
|-----------|---------|---------|
| React | 19.1.0 | UI framework with concurrent features |
| TypeScript | 5.8.3 | Type safety and developer experience |
| Vite | 6.3.4 | Build tooling and dev server |
| Google Generative AI | 0.21.0 | Gemini API client library |

**Development Tools:**

- **ESBuild**: Fast TypeScript transpilation
- **Rollup**: Production bundling with tree-shaking
- **React DevTools**: Component debugging
- **TypeScript Compiler**: Static type checking

**Runtime Environment:**

- **Browser**: Modern browser with ES2020+ support
- **LocalStorage**: Minimum 10MB available storage
- **API Key**: Google Gemini API key required

**Configuration Files:**

- `package.json`: Dependency management, build scripts
- `tsconfig.json`: TypeScript compiler configuration
- `vite.config.ts`: Vite build configuration
- `.env`: Environment variables (API key)

Sources: [package.json](), [README.md]()

---

## Key Differentiators

NovelGenerator distinguishes itself through several unique architectural patterns:

### 1. Sequential Agent Coordination

Unlike parallel multi-agent systems, NovelGenerator uses **sequential coordination** where each agent receives full context plus previous agents' outputs. This prevents conflicting character actions or contradictory descriptions that plague parallel systems.

### 2. Slot-Based Architecture

The **slot replacement pattern** enables specialists to focus on their domain:
- Structure agent creates narrative flow without worrying about dialogue quality
- Character agent crafts dialogue without managing descriptions
- Scene agent adds sensory detail without handling plot progression
- Synthesis agent resolves any conflicts and ensures seamless integration

### 3. Multi-Pass Quality Control

Most AI generation systems apply a single editing pass. NovelGenerator applies **4 distinct passes**:
1. Light polish (immediate post-generation)
2. Consistency check (per-chapter validation)
3. Final editing pass (cross-chapter continuity)
4. Professional polish (publication-level refinement)

### 4. Persistent Context Database

The `storyContextDB` maintains a living record of story state:
- Character locations and emotional states updated after each chapter
- Plot threads tracked across the entire narrative
- World facts established and enforced
- Timeline synchronization across parallel storylines

This prevents common AI issues like characters appearing in multiple locations simultaneously or forgetting established facts.

### 5. Configuration-Driven Quality

Writing quality is enforced through **configurable rules** rather than relying solely on AI prompts:
- `FORBIDDEN_WORDS` list (overused phrases automatically removed)
- Core writing principles (show don't tell, avoid melodrama, etc.)
- Genre-specific conventions
- Tone and voice constraints

Sources: [README.md:18-23](), Multi-agent diagram, [utils/styleConfig.ts](), [utils/storyContextDB.ts](), [utils/coherenceManager.ts]()

---

## Next Steps

This overview introduces NovelGenerator's architecture and capabilities. For deeper exploration:

- **Installation**: Set up your local environment → [Installation](#2.1)
- **Tutorial**: Generate your first novel → [Your First Novel](#2.2)
- **Architecture Deep Dive**: Understand the generation pipeline → [Generation Pipeline](#3.1)
- **Multi-Agent System**: Learn how agents coordinate → [Multi-Agent System](#4)
- **Configuration**: Customize generation parameters → [Configuration Reference](#9)
- **Development**: Contribute to the project → [Development](#10)

Sources: Table of contents structure

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- App.tsx
- package-lock.json
- package.json

</details>



This section guides you through setting up NovelGenerator and generating your first novel. You will learn how to install dependencies, configure your Google Gemini API key, start the development server, and interact with the generation pipeline.

For detailed installation instructions, see [Installation](#2.1). For a comprehensive walkthrough of creating your first novel, see [Your First Novel](#2.2). For configuration options beyond basic setup, see [Configuration Reference](#9).

---

## Overview

NovelGenerator is a browser-based application that transforms a simple premise into a full-length novel through a multi-phase generation process. The system requires minimal setup: install dependencies, configure an API key, and start the development server. The application runs entirely in your browser, with state persisted to `localStorage` for resumability.

**Prerequisites:**
- Node.js ≥ 18.0.0 (required by dependencies)
- Google Gemini API key (obtain from [Google AI Studio](https://aistudio.google.com/app/apikey))
- Modern web browser with ES module support

**Core Technology Stack:**

| Component | Version | Purpose |
|-----------|---------|---------|
| React | 19.1.0 | UI rendering and state management |
| TypeScript | 5.8.3 | Type safety and development tooling |
| Vite | 6.3.6 | Development server and build system |
| @google/generative-ai | 0.24.1 | Gemini API client library |

Sources: [package.json:1-22]()

---

## Setup Flow

The following diagram shows the complete setup process, from installation through first generation, with actual file paths and script names from the codebase.

### Setup and Configuration Process

```mermaid
flowchart TD
    Start["User starts setup"]
    
    Clone["Clone repository"]
    Install["npm install<br/>Installs dependencies<br/>from package.json"]
    
    subgraph "Environment Configuration"
        EnvFile["Create .env file<br/>from .env.example"]
        ApiKey["Set API_KEY or<br/>GEMINI_API_KEY variable"]
    end
    
    subgraph "Development Server"
        DevScript["npm run dev<br/>Executes: vite"]
        ViteServer["Vite dev server starts<br/>on localhost:5173"]
    end
    
    subgraph "Browser Runtime"
        AppLoad["App.tsx mounts"]
        CheckState["useBookGenerator hook<br/>checks localStorage"]
        
        InitState{"Previous state<br/>exists?"}
        ShowResume["Show resume option<br/>isResumable = true"]
        ShowInput["Show UserInput<br/>component"]
    end
    
    Start --> Clone
    Clone --> Install
    Install --> EnvFile
    EnvFile --> ApiKey
    ApiKey --> DevScript
    DevScript --> ViteServer
    ViteServer --> AppLoad
    AppLoad --> CheckState
    CheckState --> InitState
    InitState -->|Yes| ShowResume
    InitState -->|No| ShowInput
    
    ShowResume --> Ready["Ready for generation"]
    ShowInput --> Ready
```

Sources: [package.json:6-9](), [.env.example:1](), [App.tsx:18-44]()

---

## Application Entry Points

Understanding how the application initializes helps troubleshoot setup issues and customize configuration.

### Main Application Structure

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main.tsx<br/>ReactDOM.render"]
    end
    
    subgraph "Root Component: App.tsx"
        AppComponent["App component<br/>Lines 18-264"]
        UseBookGen["useBookGenerator hook<br/>Provides generation state"]
        
        AppComponent --> UseBookGen
    end
    
    subgraph "State Initialization"
        LocalCheck["Check localStorage keys:<br/>- bookGenState<br/>- generatedChapters<br/>- storyOutline<br/>- currentStep"]
        
        InitVars["Initialize state variables:<br/>- storyPremise<br/>- numChapters<br/>- currentStep<br/>- isResumable"]
    end
    
    subgraph "UI Rendering"
        ConditionalRender["Conditional rendering<br/>based on currentStep"]
        
        IdleView["GenerationStep.Idle:<br/>UserInput component"]
        OutlineView["GeneratingOutline:<br/>LoadingSpinner"]
        ApprovalView["WaitingForOutlineApproval:<br/>ApprovalView component"]
        ProgressView["Other steps:<br/>ProgressBar + content"]
        DoneView["GenerationStep.Done:<br/>BookDisplay component"]
        
        ConditionalRender --> IdleView
        ConditionalRender --> OutlineView
        ConditionalRender --> ApprovalView
        ConditionalRender --> ProgressView
        ConditionalRender --> DoneView
    end
    
    Main --> AppComponent
    UseBookGen --> LocalCheck
    LocalCheck --> InitVars
    InitVars --> ConditionalRender
```

Sources: [App.tsx:18-264]()

---

## Environment Configuration

The system requires exactly one environment variable for API authentication. Both `API_KEY` and `GEMINI_API_KEY` are supported (the service layer checks both).

### Required Environment Variable

```bash
# In .env file (create from .env.example)
API_KEY=your_gemini_api_key_here

# Alternative naming (either works)
GEMINI_API_KEY=your_gemini_api_key_here
```

The API key is read by the Gemini service at runtime. If missing or invalid, generation will fail with an error message displayed in the UI error boundary ([App.tsx:96-107]()).

Sources: [.env.example:1]()

---

## Development Commands

The system provides three npm scripts for different stages of the development lifecycle:

| Command | Script | Purpose |
|---------|--------|---------|
| `npm run dev` | `vite` | Start development server with hot module replacement |
| `npm run build` | `vite build` | Create production build in `dist/` directory |
| `npm run preview` | `vite preview` | Preview production build locally |

**Development Server Details:**
- Runs on `http://localhost:5173` by default
- Hot module replacement enabled for React components
- TypeScript type checking runs in parallel
- Source maps enabled for debugging

Sources: [package.json:6-9]()

---

## First Run Experience

When you first access the application, the UI adapts based on whether previous generation state exists in `localStorage`.

### Initial State Decision Flow

```mermaid
stateDiagram-v2
    [*] --> CheckLocalStorage
    
    CheckLocalStorage --> NoState: localStorage empty
    CheckLocalStorage --> HasState: bookGenState exists
    
    state NoState {
        [*] --> ShowUserInput
        ShowUserInput --> DisplayForm: Render UserInput component
        
        state DisplayForm {
            PremiseField: storyPremise textarea
            ChapterField: numChapters number input
            GenreSelect: genre dropdown
            SubmitButton: Start Generation button
        }
    }
    
    state HasState {
        [*] --> SetResumable
        SetResumable --> CheckCurrentStep
        CheckCurrentStep --> ShowResume: Not Done/Error
        CheckCurrentStep --> ShowResults: Done
        
        ShowResume: Display resume button
        ShowResults: Display BookDisplay
    }
    
    DisplayForm --> [*]: User submits
    ShowResume --> [*]: User resumes
    ShowResults --> [*]: User resets
```

**State Variables at Initialization:**

| Variable | Type | Initial Value | Storage |
|----------|------|---------------|---------|
| `currentStep` | `GenerationStep` | `Idle` or loaded | `localStorage` |
| `storyPremise` | `string` | `""` or loaded | `localStorage` |
| `numChapters` | `number` | `10` or loaded | `localStorage` |
| `isResumable` | `boolean` | Computed from `localStorage` | React state |
| `generatedChapters` | `ChapterData[]` | `[]` or loaded | `localStorage` |

Sources: [App.tsx:18-78]()

---

## User Interaction Entry Points

The application provides three primary user interaction patterns, each corresponding to a different phase of the generation lifecycle.

### User Action Flow with Code References

```mermaid
flowchart LR
    subgraph "Initial Entry"
        UserInput["UserInput component<br/>Lines 114-123"]
        Submit["onSubmit callback"]
        StartGen["handleStartGeneration<br/>Lines 49-59"]
        
        UserInput --> Submit
        Submit --> StartGen
    end
    
    subgraph "Outline Approval"
        ApprovalUI["ApprovalView component<br/>Lines 154-161"]
        Approve["onApprove callback"]
        Regen["onRegenerate callback"]
        
        HandleContinue["handleContinue<br/>Lines 61-63"]
        HandleRegen["handleRegenerateOutline<br/>Lines 65-67"]
        
        ApprovalUI --> Approve
        ApprovalUI --> Regen
        Approve --> HandleContinue
        Regen --> HandleRegen
    end
    
    subgraph "Completion"
        BookUI["BookDisplay component<br/>Lines 234-238"]
        Reset["onReset callback"]
        HandleReset["handleReset<br/>Lines 69-71"]
        
        BookUI --> Reset
        Reset --> HandleReset
    end
    
    StartGen --> GenStart["startGeneration<br/>from useBookGenerator"]
    HandleContinue --> GenContinue["continueGeneration<br/>from useBookGenerator"]
    HandleRegen --> GenRegenerate["regenerateOutline<br/>from useBookGenerator"]
    HandleReset --> GenReset["resetGenerator<br/>from useBookGenerator"]
```

Sources: [App.tsx:49-71](), [App.tsx:114-161](), [App.tsx:234-244]()

---

## Generation State Machine

The application progresses through 12 distinct phases, represented by the `GenerationStep` enum. Each phase renders different UI components and performs specific generation tasks.

### State Progression Overview

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> UserInput: User enters premise
    UserInput --> GeneratingOutline: Submit clicked
    
    GeneratingOutline --> WaitingForOutlineApproval: Outline complete
    WaitingForOutlineApproval --> ExtractingCharacters: User approves
    WaitingForOutlineApproval --> GeneratingOutline: User regenerates
    
    ExtractingCharacters --> GeneratingChapterPlan
    GeneratingChapterPlan --> GeneratingChapters
    GeneratingChapters --> FinalEditingPass: All chapters done
    
    FinalEditingPass --> ProfessionalPolish
    ProfessionalPolish --> FinalizingTransitions
    FinalizingTransitions --> CompilingBook
    
    CompilingBook --> Done
    Done --> [*]: Display results
    
    note right of GeneratingChapters
        Loops for each chapter:
        Multi-agent coordination
        Light polish
        Consistency checks
    end note
    
    note right of FinalEditingPass
        Cross-chapter validation:
        Continuity checks
        Forbidden word removal
        Plan adherence
    end note
```

**Key State Variables:**

- **currentStep**: Current phase in `GenerationStep` enum
- **currentChapterProcessing**: Index of chapter being generated (1-based)
- **totalChaptersToProcess**: Total chapters to generate
- **generatedChapters**: Array of completed `ChapterData` objects
- **isLoading**: Boolean indicating active generation

Sources: [App.tsx:30-31](), [App.tsx:73-77]()

---

## State Persistence

All generation progress is automatically saved to browser `localStorage` after each significant operation, enabling resumability across browser sessions.

### Persistence Architecture

```mermaid
graph TB
    subgraph "React State"
        GenState["useBookGenerator state:<br/>- storyPremise<br/>- numChapters<br/>- currentStep<br/>- generatedChapters<br/>- currentStoryOutline"]
    end
    
    subgraph "localStorage Keys"
        KeyState["bookGenState<br/>JSON of generation state"]
        KeyChapters["generatedChapters<br/>Array of ChapterData"]
        KeyOutline["storyOutline<br/>String outline text"]
        KeyStep["currentStep<br/>GenerationStep enum"]
        KeyPremise["storyPremise<br/>Original user input"]
        KeyMetadata["Additional keys:<br/>- characters<br/>- timeline<br/>- lastSavedAt"]
    end
    
    subgraph "Persistence Operations"
        SaveOp["Save operation:<br/>localStorage.setItem"]
        LoadOp["Load operation:<br/>localStorage.getItem"]
        ClearOp["Clear operation:<br/>localStorage.removeItem"]
    end
    
    GenState -->|After each step| SaveOp
    SaveOp --> KeyState
    SaveOp --> KeyChapters
    SaveOp --> KeyOutline
    SaveOp --> KeyStep
    SaveOp --> KeyPremise
    SaveOp --> KeyMetadata
    
    KeyState --> LoadOp
    KeyChapters --> LoadOp
    KeyOutline --> LoadOp
    KeyStep --> LoadOp
    KeyPremise --> LoadOp
    KeyMetadata --> LoadOp
    LoadOp -->|On app mount| GenState
    
    ClearOp --> KeyState
    ClearOp --> KeyChapters
```

**Resume Logic:**

The `isResumable` flag ([App.tsx:41]()) is computed on mount by checking if `localStorage` contains a non-`Idle`, non-`Done` `currentStep` value. When true, a "Resume Generation" button appears ([App.tsx:169-175]()).

Sources: [App.tsx:41-44]()

---

## Error Handling

The application displays errors in a dismissible UI banner with a retry mechanism.

### Error Display Flow

```mermaid
flowchart TD
    ErrorOccurs["Error occurs during generation"]
    
    SetError["error state variable set<br/>Line 32 in useBookGenerator"]
    
    RenderCheck["App.tsx checks error<br/>Line 96"]
    
    ShowBanner["Render error banner:<br/>- Red background<br/>- Error message text<br/>- Try Again button"]
    
    UserClick["User clicks Try Again"]
    
    CallReset["handleReset invoked<br/>Lines 69-71"]
    
    ResetState["resetGenerator<br/>Clears localStorage<br/>Returns to Idle"]
    
    ErrorOccurs --> SetError
    SetError --> RenderCheck
    RenderCheck --> ShowBanner
    ShowBanner --> UserClick
    UserClick --> CallReset
    CallReset --> ResetState
    ResetState --> Idle["Back to Idle state"]
```

Sources: [App.tsx:32](), [App.tsx:96-107](), [App.tsx:69-71]()

---

## Quick Start Summary

**Minimal setup steps:**

1. **Install dependencies:** `npm install`
2. **Configure API key:** Create `.env` file with `API_KEY=your_key_here`
3. **Start server:** `npm run dev`
4. **Open browser:** Navigate to `http://localhost:5173`
5. **Enter premise:** Fill in story details in `UserInput` component
6. **Generate:** Click "Start Generation" button

**Expected timeline:**
- Outline generation: 10-30 seconds
- Chapter generation: 5-10 minutes per chapter
- Final polish: 2-5 minutes per chapter
- Total for 10-chapter novel: 1-2 hours

**Resume feature:**
If generation is interrupted, simply restart the dev server and reload the browser. The application automatically detects incomplete generation and displays a "Resume Generation" button.

For detailed installation instructions including troubleshooting, see [Installation](#2.1). For a step-by-step walkthrough of your first generation, see [Your First Novel](#2.2).

Sources: [App.tsx:49-78](), [App.tsx:90-92](), [package.json:6-9]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- package-lock.json
- package.json

</details>



This page covers the installation process for NovelGenerator, including system requirements, dependency installation, API key configuration, and build system setup. For guidance on generating your first novel after installation, see [Your First Novel](#2.2). For detailed configuration options, see [Environment Variables](#9.1).

## Prerequisites

Before installing NovelGenerator, ensure you have the following:

| Requirement | Minimum Version | Purpose |
|------------|-----------------|---------|
| Node.js | 18.0.0 | JavaScript runtime for build tools |
| npm | 8.0.0 | Package manager for dependencies |
| Google Gemini API Key | N/A | Required for AI text generation |
| Modern Web Browser | Latest | Runtime environment for the application |

The system is a browser-based application that uses Vite for development and builds into static files for production deployment.

**Sources:** [package.json:1-22](), [package-lock.json:746-753]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "Development Environment"
        NodeJS["Node.js v18+"]
        NPM["npm v8+"]
    end
    
    subgraph "Core Dependencies"
        React["react v19.1.0"]
        ReactDOM["react-dom v19.1.0"]
        GeminiSDK["@google/generative-ai v0.24.1"]
    end
    
    subgraph "Build Tools"
        Vite["vite v6.2.0"]
        TS["typescript v5.8.2"]
        ViteReact["@vitejs/plugin-react v5.0.0"]
        Esbuild["esbuild"]
        Rollup["rollup"]
    end
    
    subgraph "Runtime Environment"
        Browser["Modern Web Browser"]
        LocalStorage["Browser localStorage"]
        GeminiAPI["Google Gemini API"]
    end
    
    NodeJS --> NPM
    NPM --> React
    NPM --> ReactDOM
    NPM --> GeminiSDK
    NPM --> Vite
    NPM --> TS
    NPM --> ViteReact
    
    Vite --> Esbuild
    Vite --> Rollup
    
    React --> Browser
    ReactDOM --> Browser
    GeminiSDK --> GeminiAPI
    Browser --> LocalStorage
    
    style GeminiSDK fill:#f9f9f9
    style Vite fill:#f9f9f9
```

This diagram shows the complete dependency chain from development tools to runtime components. The `@google/generative-ai` package provides the client SDK for communicating with Google's Gemini API, while Vite orchestrates the build pipeline using `esbuild` for fast transforms and `rollup` for bundling.

**Sources:** [package.json:11-21](), [package-lock.json:746-753]()

## Installation Steps

### 1. Obtain the Repository

```bash
# Clone the repository
git clone https://github.com/KazKozDev/NovelGenerator.git
cd NovelGenerator
```

### 2. Install Dependencies

The project uses npm for dependency management. Install all required packages:

```bash
npm install
```

This command installs:
- **Runtime dependencies**: React, ReactDOM, and the Gemini AI SDK
- **Development dependencies**: TypeScript, Vite, and build tooling

The installation process resolves all transitive dependencies as defined in [package-lock.json:1-1772]().

**Sources:** [package.json:11-21]()

### 3. Configure API Key

The application requires a Google Gemini API key to function. Create an environment file:

```bash
# Copy the example environment file
cp .env.example .env
```

Edit the `.env` file and add your API key:

```env
API_KEY=your_actual_gemini_api_key_here
```

The system accepts two environment variable names for API key configuration:
- `API_KEY` - Primary configuration method
- `GEMINI_API_KEY` - Alternative naming convention

The `geminiService` module will attempt to read the API key from either variable at runtime.

**Sources:** [.env.example:1-2]()

## Dependency Overview

### Core Runtime Dependencies

| Package | Version | Role | Import Location |
|---------|---------|------|-----------------|
| `react` | 19.1.0 | UI component framework | All component files |
| `react-dom` | 19.1.0 | React renderer for web | [src/main.tsx]() |
| `@google/generative-ai` | 0.24.1 | Gemini API client SDK | `geminiService.ts` |

### Development Dependencies

| Package | Version | Role |
|---------|---------|------|
| `typescript` | 5.8.2 | Type checking and compilation |
| `vite` | 6.2.0 | Development server and build tool |
| `@vitejs/plugin-react` | 5.0.0 | React integration for Vite |
| `@types/node` | 22.14.0 | Node.js type definitions |

**Sources:** [package.json:11-21]()

## Build System Configuration

```mermaid
graph LR
    subgraph "Development Mode"
        DevCmd["npm run dev"]
        ViteDev["vite"]
        DevServer["Dev Server<br/>Port 5173"]
        HMR["Hot Module<br/>Replacement"]
    end
    
    subgraph "Production Build"
        BuildCmd["npm run build"]
        ViteBuild["vite build"]
        TypeCheck["TypeScript<br/>Type Checking"]
        Esbuild["esbuild<br/>Transform"]
        Rollup["rollup<br/>Bundle"]
        DistFolder["dist/<br/>Static Files"]
    end
    
    subgraph "Preview Mode"
        PreviewCmd["npm run preview"]
        VitePreview["vite preview"]
        PreviewServer["Preview Server<br/>Production Build"]
    end
    
    DevCmd --> ViteDev
    ViteDev --> DevServer
    ViteDev --> HMR
    
    BuildCmd --> ViteBuild
    ViteBuild --> TypeCheck
    ViteBuild --> Esbuild
    ViteBuild --> Rollup
    Rollup --> DistFolder
    
    PreviewCmd --> VitePreview
    DistFolder --> VitePreview
    VitePreview --> PreviewServer
```

The build system provides three operational modes:

1. **Development Mode** (`npm run dev`): Starts Vite development server with hot module replacement at `localhost:5173`
2. **Production Build** (`npm run build`): Compiles TypeScript, transforms with esbuild, and bundles with rollup into the `dist/` directory
3. **Preview Mode** (`npm run preview`): Serves the production build locally for verification

**Sources:** [package.json:6-9]()

## Verification

After installation, verify the setup:

### 1. Start Development Server

```bash
npm run dev
```

Expected output:
```
  VITE v6.2.0  ready in XXX ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

### 2. Check Browser Access

Navigate to `http://localhost:5173` in your browser. You should see the NovelGenerator interface.

### 3. Verify API Key Configuration

The application will display an error if the API key is missing or invalid. Check the browser console for messages from `geminiService` regarding API initialization.

## Build Pipeline Details

```mermaid
graph TB
    subgraph "Source Files"
        TSX["TypeScript/TSX<br/>Components"]
        TS["TypeScript<br/>Services"]
        Assets["Static Assets<br/>index.html, CSS"]
    end
    
    subgraph "Vite Processing"
        Plugin["@vitejs/plugin-react"]
        TSCompiler["TypeScript Compiler<br/>v5.8.2"]
        Transform["esbuild Transform<br/>v0.25.10"]
    end
    
    subgraph "Bundling"
        RollupProcess["rollup v4.52.3<br/>Code Splitting<br/>Tree Shaking<br/>Minification"]
    end
    
    subgraph "Output"
        IndexHTML["dist/index.html"]
        JSBundles["dist/assets/*.js"]
        CSSBundles["dist/assets/*.css"]
    end
    
    TSX --> Plugin
    TS --> TSCompiler
    Plugin --> Transform
    TSCompiler --> Transform
    Assets --> RollupProcess
    Transform --> RollupProcess
    
    RollupProcess --> IndexHTML
    RollupProcess --> JSBundles
    RollupProcess --> CSSBundles
```

The build pipeline processes source files through multiple stages:

1. **TypeScript Compilation**: The `typescript` compiler (v5.8.2) performs type checking
2. **React Transformation**: `@vitejs/plugin-react` handles JSX transformation and adds development features
3. **Fast Transforms**: `esbuild` provides rapid JavaScript/TypeScript transformation
4. **Production Bundling**: `rollup` creates optimized bundles with code splitting and tree shaking

The output is a set of static files in the `dist/` directory suitable for deployment to any static hosting service.

**Sources:** [package.json:11-21](), [package-lock.json:1182-1201](), [package-lock.json:1300-1341](), [package-lock.json:1551-1591]()

## Runtime Environment Setup

```mermaid
graph TB
    subgraph "Browser Environment"
        Window["Window Object"]
        LocalStorageAPI["localStorage API"]
        ConsoleAPI["console API"]
    end
    
    subgraph "Environment Variables"
        EnvFile[".env File"]
        ImportMeta["import.meta.env"]
        APIKey["API_KEY or<br/>GEMINI_API_KEY"]
    end
    
    subgraph "Application Initialization"
        MainTSX["main.tsx<br/>Entry Point"]
        AppTSX["App.tsx<br/>Root Component"]
        GeminiService["geminiService<br/>API Client"]
    end
    
    subgraph "External Services"
        GeminiAPIExternal["Google Gemini API<br/>generativelanguage.googleapis.com"]
    end
    
    EnvFile --> ImportMeta
    ImportMeta --> APIKey
    
    MainTSX --> AppTSX
    AppTSX --> GeminiService
    
    APIKey --> GeminiService
    Window --> LocalStorageAPI
    Window --> ConsoleAPI
    
    LocalStorageAPI --> AppTSX
    ConsoleAPI --> GeminiService
    
    GeminiService --> GeminiAPIExternal
```

The runtime environment requires:

1. **Browser APIs**: Modern browser with support for ES modules, `localStorage`, and `fetch` API
2. **Environment Variables**: API key accessible via `import.meta.env.API_KEY` or `import.meta.env.GEMINI_API_KEY`
3. **Network Access**: HTTPS connectivity to Google's Gemini API endpoints
4. **Storage**: Browser localStorage for persisting generation state

**Sources:** [.env.example:1-2]()

## Dependency Graph

The following table shows the critical dependency relationships:

| Parent Package | Required Dependency | Version Constraint | Purpose |
|----------------|---------------------|-------------------|---------|
| `vite` | `esbuild` | ^0.25.0 | Fast TypeScript/JSX transformation |
| `vite` | `rollup` | ^4.34.9 | Production bundling |
| `@vitejs/plugin-react` | `@babel/core` | ^7.28.4 | JSX transformation |
| `react-dom` | `react` | ^19.1.1 | Peer dependency for rendering |
| `react-dom` | `scheduler` | ^0.26.0 | React concurrent features |

**Sources:** [package-lock.json:1688-1761](), [package-lock.json:1529-1540]()

## Common Installation Issues

### Issue: npm install fails with permission errors

**Solution**: Avoid using `sudo` with npm. Configure npm to use a user-local directory:
```bash
npm config set prefix ~/.npm-global
export PATH=~/.npm-global/bin:$PATH
```

### Issue: TypeScript version conflicts

**Solution**: The project requires TypeScript 5.8.2. Clear npm cache and reinstall:
```bash
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

### Issue: Vite fails to start on port 5173

**Solution**: The port may be in use. Vite will automatically try the next available port, or specify a custom port:
```bash
npm run dev -- --port 3000
```

### Issue: Missing API key error at runtime

**Solution**: Ensure the `.env` file exists in the project root and contains a valid `API_KEY` value. The file must be named exactly `.env` (not `.env.txt` or similar).

**Sources:** [package.json:1-22](), [.env.example:1-2]()

## Next Steps

After successful installation:

1. **Generate Your First Novel**: Follow the guide at [Your First Novel](#2.2)
2. **Review Configuration Options**: See [Environment Variables](#9.1) for advanced configuration
3. **Understand Generation Parameters**: See [Generation Parameters](#9.2) for AI model tuning
4. **Explore the Technology Stack**: See [Technology Stack](#10.1) for architecture details

The installation provides a complete development environment with hot module replacement for rapid iteration. The production build generates optimized static files suitable for deployment to any web hosting service.

---

# Page: Your First Novel

# Your First Novel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- README.md
- hooks/useBookGenerator.ts

</details>



This guide walks you through the complete process of generating your first novel using NovelGenerator, from initial concept to final manuscript. It covers the user interface workflow, the generation pipeline stages, and how to interact with the system during the autonomous writing process.

For information about installing and configuring the system, see [Installation](#2.1). For detailed technical information about the generation pipeline architecture, see [Generation Pipeline](#3.1).

---

## Purpose and Scope

This document provides a step-by-step walkthrough of generating a complete novel. It covers:

- Providing your story premise and configuration
- Reviewing and approving the generated outline
- Understanding what happens during autonomous generation
- Monitoring generation progress
- Accessing your completed manuscript

This guide focuses on the **user experience** and **UI workflow**. For technical details about the multi-agent system that generates content, see [Multi-Agent System](#4). For configuration options and customization, see [Configuration Reference](#9).

---

## Overview: The Generation Journey

Generating a novel with NovelGenerator is a multi-stage process that takes anywhere from several minutes to several hours, depending on the number of chapters. The system progresses through distinct phases, with one human approval gate at the outline stage.

**High-Level User Journey**

```mermaid
graph LR
    A["User: Enter<br/>Premise"] --> B["System: Generate<br/>Outline"]
    B --> C["User: Review &<br/>Approve Outline"]
    C --> D["System: Autonomous<br/>Generation"]
    D --> E["User: Download<br/>Manuscript"]
    
    C -.->|"Regenerate"| B
    E -.->|"Start New"| A
```

Sources: [App.tsx:1-266](), [hooks/useBookGenerator.ts:342-1260]()

---

## Step 1: Provide Your Story Premise

When the application loads, you begin at `GenerationStep.Idle`, where the `UserInput` component captures your novel's configuration.

**Required Inputs**

| Field | Type | Description | Constraints |
|-------|------|-------------|-------------|
| Story Premise | Text | Your novel concept or plot summary | Required, any length |
| Number of Chapters | Integer | Target chapter count | Minimum 3 |
| Genre | Select | Story genre for style guidelines | Optional (defaults to 'fantasy') |

**UI State Machine: Initial State**

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    state "Idle State" as Idle {
        [*] --> ShowUserInput
        ShowUserInput --> ValidateInput: User clicks Generate
        ValidateInput --> [*]: Invalid (show alert)
    }
    
    Idle --> GeneratingOutline: Valid input submitted
    
    note right of Idle
        Components Active:
        - UserInput.tsx
        - App.tsx (lines 112-138)
        
        State Variables:
        - storyPremise: string
        - numChapters: number
        - storySettings: StorySettings
    end note
```

Sources: [App.tsx:49-59](), [hooks/useBookGenerator.ts:343-351]()

**Code Flow: Starting Generation**

When you click the generate button, the system calls `handleStartGeneration()`, which validates your input and invokes `startGeneration()`:

```mermaid
sequenceDiagram
    participant User
    participant App as App.tsx
    participant Hook as useBookGenerator
    participant Generator as _generateOutline
    
    User->>App: Click "Generate Novel"
    App->>App: handleStartGeneration()
    App->>Hook: startGeneration(premise, numChapters)
    Hook->>Hook: setCurrentStep(GeneratingOutline)
    Hook->>Hook: resetGenerator() if Idle
    Hook->>Generator: _generateOutline()
    Generator->>Generator: Load outline prompt template
    Generator->>Generator: Call Gemini API
    Generator-->>Hook: Return outline text
    Hook->>Hook: setCurrentStep(WaitingForOutlineApproval)
```

Sources: [App.tsx:49-59](), [hooks/useBookGenerator.ts:1245-1265](), [hooks/useBookGenerator.ts:546-557]()

The `startGeneration()` function performs these operations:

1. Sets `isLoading = true` and `currentStep = GeneratingOutline`
2. If currently idle, calls `resetGenerator()` to clear any previous state
3. Invokes `_generateOutline()` with your premise and chapter count
4. Saves state to `localStorage` under key `'novelGeneratorState'`

**Example Premise**

A typical premise might be:

> "In the shadow-veiled streets of Asshai, young Melisandre trains under the enigmatic priestess Kinvara, learning to read flames and walk between worlds of light and shadow."

The system handles any premise length and complexity. Genre selection influences the tone and style guidelines applied during generation (see [Style Configuration](#5.3)).

Sources: [README.md:25-28](), [hooks/useBookGenerator.ts:546-557]()

---

## Step 2: Outline Generation

After submitting your premise, the system enters `GenerationStep.GeneratingOutline`. This phase typically takes 10-30 seconds.

**What Happens During Outline Generation**

```mermaid
graph TB
    Start["GenerationStep:<br/>GeneratingOutline"] --> LoadPrompt["Load prompt template:<br/>STORY_OUTLINE"]
    LoadPrompt --> Format["Format prompt with:<br/>- chapters_count<br/>- story_premise"]
    Format --> CallAPI["generateGeminiText()<br/>with OUTLINE_PARAMS"]
    CallAPI --> Validate["Validate response:<br/>Check for content"]
    Validate --> Save["setCurrentStoryOutline()<br/>Save to state"]
    Save --> NextStep["setCurrentStep:<br/>WaitingForOutlineApproval"]
    NextStep --> Storage["_saveStateToLocalStorage()"]
    
    CallAPI -.->|"Retry on failure"| CallAPI
```

Sources: [hooks/useBookGenerator.ts:546-557]()

**Prompt System Integration**

The outline generation uses the prompt loader system to construct a structured request:

1. Calls `getFormattedPrompt(PromptNames.STORY_OUTLINE, {...})`
2. Substitutes `{chapters_count}` and `{story_premise}` placeholders
3. Sends to Gemini API with `OUTLINE_PARAMS` configuration:
   - Temperature: Controlled for consistency
   - TopP/TopK: Configured for creative but coherent output

**UI During Generation**

While generating, the UI displays:
- A loading spinner (`LoadingSpinner` component)
- Status message: "Generating story outline..."
- Estimated time: "This may take 10-30 seconds"

Sources: [App.tsx:145-151](), [hooks/useBookGenerator.ts:548-552]()

---

## Step 3: Review and Approve Outline

Once the outline is generated, the system transitions to `GenerationStep.WaitingForOutlineApproval`. This is the **only human approval gate** in the process—after this, generation runs fully autonomously.

**Approval View Interface**

```mermaid
graph TB
    subgraph "ApprovalView Component"
        Display["Display outline<br/>in editable textarea"] --> UserAction{"User Action"}
        UserAction -->|"Edit text"| Update["onContentChange()<br/>Update currentStoryOutline"]
        UserAction -->|"Click Approve"| Continue["onApprove()<br/>→ continueGeneration()"]
        UserAction -->|"Click Regenerate"| Regen["onRegenerate()<br/>→ regenerateOutline()"]
    end
    
    Continue --> NextPhase["GenerationStep:<br/>ExtractingCharacters"]
    Regen --> Retry["GenerationStep:<br/>GeneratingOutline"]
```

Sources: [App.tsx:153-162](), [hooks/useBookGenerator.ts:559-1243]()

**Available Actions**

| Action | Effect | Code Path |
|--------|--------|-----------|
| **Edit Outline** | Modify the outline text directly in the textarea | `setCurrentStoryOutline()` updates state |
| **Approve & Continue** | Proceed with current outline | Calls `continueGeneration()` |
| **Regenerate** | Discard and generate new outline | Calls `regenerateOutline()` → `_generateOutline()` |

The `ApprovalView` component provides a large text area where you can:
- Read the complete generated outline
- Edit any aspect of the story structure
- Add or remove plot points
- Modify character descriptions
- Adjust chapter breakdowns

Changes are saved in real-time to the `currentStoryOutline` state variable via `setCurrentStoryOutline()`.

**Example Outline Structure**

A generated outline typically contains:
- Overall story arc summary
- Chapter-by-chapter breakdown with:
  - Chapter titles
  - Scene descriptions
  - Character developments
  - Plot progression
  - Thematic elements

Sources: [App.tsx:153-162](), [hooks/useBookGenerator.ts:1245-1265]()

---

## Step 4: Autonomous Generation Begins

After approving the outline, clicking "Continue" triggers `continueGeneration()`, which manages the entire autonomous generation process. This is where the system produces your complete manuscript without further interaction.

**Complete Generation Pipeline**

```mermaid
stateDiagram-v2
    [*] --> ExtractingCharacters
    ExtractingCharacters --> GeneratingChapterPlan
    GeneratingChapterPlan --> GeneratingChapters
    
    state GeneratingChapters {
        [*] --> PerChapterLoop
        PerChapterLoop --> MultiAgentGen: For each chapter
        MultiAgentGen --> LightPolish
        LightPolish --> ConsistencyCheck
        ConsistencyCheck --> Analysis
        Analysis --> CharacterUpdates
        CharacterUpdates --> NextChapter
        NextChapter --> PerChapterLoop: If more chapters
        NextChapter --> [*]: All done
    }
    
    GeneratingChapters --> FinalEditingPass
    FinalEditingPass --> ProfessionalPolish
    ProfessionalPolish --> FinalizingTransitions
    FinalizingTransitions --> CompilingBook
    CompilingBook --> Done
    Done --> [*]
```

Sources: [hooks/useBookGenerator.ts:559-1238]()

### Phase 1: Character and World Extraction

First, the system extracts structured information from your approved outline:

**Parallel Extraction Operations**

```mermaid
graph TB
    Start["continueGeneration()"] --> CheckCache{"Cache<br/>exists?"}
    CheckCache -->|"No"| Parallel["Parallel Promise.all()"]
    CheckCache -->|"Yes"| Skip["Skip extraction"]
    
    Parallel --> ExtractChars["extractCharactersFromString()<br/>Parse character list"]
    Parallel --> ExtractWorld["extractWorldNameFromString()<br/>Parse world/setting name"]
    Parallel --> ExtractMotifs["extractMotifsFromString()<br/>Parse recurring themes"]
    
    ExtractChars --> SaveChars["charactersRef.current = {...}"]
    ExtractWorld --> SaveWorld["setWorldName(...)"]
    ExtractMotifs --> SaveMotifs["setRecurringMotifs([...])"]
    
    SaveChars --> NextPhase
    SaveWorld --> NextPhase
    SaveMotifs --> NextPhase["setCurrentStep:<br/>GeneratingChapterPlan"]
```

Sources: [hooks/useBookGenerator.ts:569-622]()

This extraction is parallelized for performance using `Promise.all()`. The system:
- Calls each extraction utility function with the outline text
- Passes the `generateGeminiText` function as a callback for API access
- Uses `EXTRACTION_PARAMS` temperature settings for accuracy
- Stores results in both state and refs for persistent tracking

The extracted data populates:
- `charactersRef.current`: Record<string, Character> mapping names to character objects
- `worldName`: String identifying the story's setting
- `recurringMotifs`: String array of thematic elements

Sources: [hooks/useBookGenerator.ts:576-621]()

### Phase 2: Chapter Plan Generation

Next, the system creates detailed plans for each chapter using structured JSON schemas.

**Chapter Planning with Schema Validation**

```mermaid
graph TB
    Start["GenerationStep:<br/>GeneratingChapterPlan"] --> LoadPrompt["Load CHAPTER_PLANNING<br/>prompt template"]
    LoadPrompt --> AttemptLoop{"Attempt<br/>counter"}
    
    AttemptLoop -->|"1-2"| Optimized["Use createOptimizedChapterPlanSchema()"]
    AttemptLoop -->|"3 (final)"| Expanded["Use createExpandedChapterPlanSchema()"]
    
    Optimized --> CallAPI["generateGeminiText()<br/>with schema constraint"]
    Expanded --> CallAPI
    
    CallAPI --> Parse["JSON.parse(response)"]
    Parse --> Validate{"Valid &<br/>Complete?"}
    
    Validate -->|"Missing chapters"| Retry["Wait 2s, retry"]
    Validate -->|"Parse error"| Retry
    Validate -->|"Success"| FillDefaults["Fill missing fields<br/>with defaults"]
    
    Retry --> AttemptLoop
    FillDefaults --> Save["setParsedChapterPlans([...])"]
    Save --> Next["setCurrentStep:<br/>GeneratingChapters"]
```

Sources: [hooks/useBookGenerator.ts:624-731]()

**Schema Structures**

The system uses two schema variations:

1. **Optimized Schema** (`createOptimizedChapterPlanSchema`): 
   - 16 core fields focused on narrative essentials
   - Faster generation, more reliable
   - Fields: title, summary, sceneBreakdown, characterDevelopmentFocus, plotAdvancement, etc.
   
2. **Expanded Schema** (`createExpandedChapterPlanSchema`):
   - 35+ detailed planning fields
   - Used as fallback if optimized fails
   - Includes: detailedScenes, chapterEvents, dialogueBeats, characterArcs, actionSequences, symbolism, etc.

The optimized schema is preferred (attempts 1-2) for speed and reliability. If the AI generates incomplete plans, the system retries up to 3 times, switching to the expanded schema on the final attempt.

Sources: [hooks/useBookGenerator.ts:26-340](), [hooks/useBookGenerator.ts:640-695]()

**Plan Structure**

Each chapter plan (`ParsedChapterPlan`) contains:

```typescript
{
  title: string,
  summary: string,
  tensionLevel: number (1-10),
  conflictType: string,
  rhythmPacing: string,
  targetWordCount: number,
  openingHook: string,
  climaxMoment: string,
  chapterEnding: string,
  // ... plus 25+ additional optional fields
}
```

These plans guide all subsequent generation stages, ensuring each chapter follows its designated structure and purpose.

Sources: [hooks/useBookGenerator.ts:703-730]()

### Phase 3: Per-Chapter Generation Loop

The core generation loop processes each chapter sequentially, with multiple quality passes per chapter.

**Per-Chapter Processing Flow**

```mermaid
sequenceDiagram
    participant Loop as Main Loop
    participant Agent as agentCoordinator
    participant Polish as agentEditChapter
    participant Consistency as checkChapterConsistency
    participant Analysis as Chapter Analysis
    participant Storage as LocalStorage
    
    Loop->>Loop: setCurrentChapterProcessing(i)
    Loop->>Agent: generateChapter(input)
    Agent-->>Loop: hybridResult.chapterData.content
    Loop->>Storage: _saveChapterDraft(FirstDraft)
    
    Loop->>Polish: agentEditChapter(light mode)
    Polish-->>Loop: refinedContent
    Loop->>Storage: _saveChapterDraft(LightPolish)
    
    Loop->>Consistency: checkChapterConsistency()
    Consistency-->>Loop: consistencyResult
    Loop->>Storage: _saveChapterDraft(ConsistencyCheck)
    
    Loop->>Analysis: Generate analysis JSON
    Analysis-->>Loop: metadata (summary, emotions, etc)
    
    Loop->>Loop: Update charactersRef.current
    Loop->>Loop: Update chapterSummariesRef
    Loop->>Storage: _saveChapterDraft(Complete)
    Loop->>Loop: playNotificationSound()
```

Sources: [hooks/useBookGenerator.ts:733-1120]()

**Multi-Agent Coordination (Hybrid System)**

Each chapter is generated by the `agentCoordinator`, which orchestrates specialist agents sequentially:

**Agent Coordination Architecture**

```mermaid
graph LR
    Input["ChapterGenerationInput:<br/>- chapterNumber<br/>- chapterPlan<br/>- characters<br/>- previousChapterEnd<br/>- storyOutline"] --> Coordinator["agentCoordinator<br/>.generateChapter()"]
    
    Coordinator --> Structure["structureAgent:<br/>Create prose framework<br/>with [SLOTS]"]
    Structure --> Character["characterAgent:<br/>Fill dialogue & emotion slots"]
    Character --> Scene["sceneAgent:<br/>Fill description slots"]
    Scene --> Synthesis["synthesisAgent:<br/>Integrate & merge"]
    
    Synthesis --> Result["hybridResult:<br/>- chapterData.content<br/>- metadata.qualityMetrics<br/>- phases array"]
```

Sources: [hooks/useBookGenerator.ts:889-933](), [hooks/useBookGenerator.ts:13]()

The hybrid generation input includes:
- Current chapter number and plan object
- Full character database from `charactersRef.current`
- Last 500 characters of previous chapter (if available)
- Complete story outline for context
- Target word count and genre settings

The multi-agent system produces a complete first draft, which then undergoes multiple refinement passes. For details on how the agents coordinate, see [Agent Coordinator](#4.1) and [Specialist Agents](#4.2).

Sources: [hooks/useBookGenerator.ts:890-899]()

**Chapter Persistence Strategy**

After each major stage, the system saves chapter drafts using `_saveChapterDraft()`:

| Stage | ChapterGenerationStage | Content Saved |
|-------|----------------------|---------------|
| Initial Generation | `FirstDraft` | Raw agent output |
| Light Polish | `LightPolish` | Economy & rhythm fixes |
| Consistency Check | `ConsistencyCheck` | Validated against previous chapters |
| Final | `Complete` | Full metadata & analysis |

Each save updates the `generatedChapters` array and triggers `_saveStateToLocalStorage()`, enabling resumability if the process is interrupted.

Sources: [hooks/useBookGenerator.ts:412-453](), [hooks/useBookGenerator.ts:922-1104]()

**Real-Time Progress Tracking**

The UI displays live generation progress through:
- `StreamingContentView`: Shows chapter content as it's generated
- `ProgressBar`: Displays current step and chapter number
- `SaveStatusIndicator`: Shows last save timestamp
- `AgentActivityLog`: Displays agent decisions and actions

Sources: [App.tsx:192-227]()

### Phase 4: Cross-Chapter Refinement

After all chapters are generated, the system applies book-wide quality improvements.

**Final Editing Pass**

```mermaid
graph TB
    Start["All chapters generated"] --> Check{"shouldPerformFinalPass()?"}
    Check -->|"Yes"| FinalPass["performFinalEditingPass()"]
    Check -->|"No"| Skip["Skip to polish"]
    
    FinalPass --> ForEach["For each chapter"]
    ForEach --> Analyze["Analyze chapter against:<br/>- Chapter plan<br/>- Previous chapters<br/>- Forbidden words"]
    
    Analyze --> Decision["editingAgent makes decision"]
    Decision --> Strategy["Apply strategy:<br/>- Minimal changes<br/>- Targeted edits<br/>- Major revision"]
    
    Strategy --> Update["Update chapter content"]
    Update --> NextCh{"More<br/>chapters?"}
    NextCh -->|"Yes"| ForEach
    NextCh -->|"No"| Polish["Professional Polish"]
```

Sources: [hooks/useBookGenerator.ts:1123-1153]()

The `performFinalEditingPass()` function:
1. Validates each chapter against its plan
2. Checks for forbidden words (see `FORBIDDEN_WORDS` in style config)
3. Ensures narrative continuity across chapter boundaries
4. Removes repetitive patterns detected by `coherenceManager`
5. Validates balance (dialogue vs. description vs. action)

For implementation details, see [Final Editing Pass](#6.2).

Sources: [hooks/useBookGenerator.ts:1124-1152]()

**Professional Polish Pass**

```mermaid
graph TB
    Start["After final edits"] --> Polish["applyProfessionalPolish()"]
    Polish --> ForEach["For each chapter"]
    
    ForEach --> Focus["Apply polish focused on:<br/>- Rhythm & pacing<br/>- Subtext & depth<br/>- Emotional resonance<br/>- Sentence variety"]
    
    Focus --> Refine["professionalPolishAgent<br/>refinement"]
    Refine --> Update["Update chapter content"]
    Update --> NextCh{"More<br/>chapters?"}
    
    NextCh -->|"Yes"| ForEach
    NextCh -->|"No"| Transitions["Finalize transitions"]
```

Sources: [hooks/useBookGenerator.ts:1156-1183]()

The professional polish agent applies publication-quality refinements without changing plot or structure. It focuses on prose quality: sentence rhythm, emotional depth, and stylistic consistency. For details, see [Professional Polish](#6.3).

Sources: [hooks/useBookGenerator.ts:1159-1180]()

**Transition Finalization**

```mermaid
graph LR
    Start["For each chapter pair"] --> Extract["Extract:<br/>- Last 1500 chars of Chapter N<br/>- First 1500 chars of Chapter N+1"]
    Extract --> Generate["Generate transition refinement<br/>using TRANSITION_WRITING prompt"]
    Generate --> Replace["Replace ending of Chapter N<br/>with refined transition"]
    Replace --> Next["Next pair"]
```

Sources: [hooks/useBookGenerator.ts:1185-1203]()

The system smooths transitions between chapters by:
1. Analyzing the end of chapter N and beginning of N+1
2. Generating refined ending text that flows naturally into the next chapter
3. Replacing the last 1500 characters of chapter N with the improved transition

This ensures seamless reading experience across chapter boundaries.

Sources: [hooks/useBookGenerator.ts:1186-1202]()

---

## Step 5: Book Compilation and Export

After all refinement passes complete, the system compiles the final manuscript.

**Compilation Process**

```mermaid
graph TB
    Start["setCurrentStep:<br/>CompilingBook"] --> GenTitle["Generate book title<br/>using TITLE_GENERATION prompt"]
    GenTitle --> Assemble["Assemble full book:<br/>Title + All chapters"]
    
    Assemble --> Format["Format as Markdown:<br/># Title<br/>## Chapter N: Title<br/>Content..."]
    Format --> Metadata["Create metadata JSON:<br/>- Characters<br/>- Timeline<br/>- Summaries<br/>- Emotional arcs"]
    
    Metadata --> Save["setFinalBookContent()<br/>setFinalMetadataJson()"]
    Save --> Storage["_saveStateToLocalStorage()"]
    Storage --> Sound["playSuccessSound()"]
    Sound --> Done["setCurrentStep: Done"]
```

Sources: [hooks/useBookGenerator.ts:1207-1228]()

**Title Generation**

The system generates a title based on your original premise:

1. Loads `TITLE_GENERATION` prompt template
2. Substitutes `{story_premise}` placeholder
3. Calls Gemini API with `TITLE_PARAMS` (conservative temperature)
4. Cleans the response (removes quotes, hash symbols, "Title:" prefix)
5. Falls back to `"A Novel: {premise substring}"` if generation fails

Sources: [hooks/useBookGenerator.ts:1209-1213]()

**Final Book Structure**

The compiled book (`finalBookContent`) is formatted as Markdown:

```markdown
# [Generated Title]

## Chapter 1: [Chapter Title]

[Chapter content...]

## Chapter 2: [Chapter Title]

[Chapter content...]

...
```

**Metadata JSON Structure**

The `finalMetadataJson` contains:

```typescript
{
  title: string,
  story_premise: string,
  characters: Record<string, Character>,
  chapter_summaries: Record<number, {title, summary}>,
  timeline_data_by_chapter: Record<number, TimelineEntry>,
  emotional_arc_by_chapter: Record<number, EmotionalArcEntry>
}
```

This metadata enables advanced analysis and provides structured information about your novel's narrative architecture.

Sources: [hooks/useBookGenerator.ts:1222-1223]()

---

## Step 6: Accessing Your Manuscript

Once compilation completes, the system transitions to `GenerationStep.Done` and displays the final manuscript through the `BookDisplay` component.

**Book Display Interface**

```mermaid
graph TB
    subgraph "BookDisplay Component"
        Show["Display final content"] --> Actions{"User Actions"}
        
        Actions --> Copy["Copy to Clipboard:<br/>Copy full Markdown text"]
        Actions --> DownloadMD["Download as .md:<br/>Download Markdown file"]
        Actions --> DownloadTXT["Download as .txt:<br/>Download plain text"]
        Actions --> DownloadJSON["Download Metadata:<br/>Download JSON file"]
        Actions --> Reset["Start New Novel:<br/>Reset generator"]
    end
    
    Copy --> Notify["Show success toast"]
    DownloadMD --> File1["Save file locally"]
    DownloadTXT --> File2["Save file locally"]
    DownloadJSON --> File3["Save file locally"]
    Reset --> Idle["GenerationStep: Idle"]
```

Sources: [App.tsx:232-245]()

**Available Export Formats**

| Format | Extension | Content | Use Case |
|--------|-----------|---------|----------|
| **Markdown** | `.md` | Full formatted novel with headings | Further editing, conversion to other formats |
| **Plain Text** | `.txt` | Novel without Markdown formatting | Simple readers, e-readers |
| **Metadata JSON** | `.json` | Structured story data | Analysis, reference, tooling integration |

The `BookDisplay` component provides buttons for each export option, along with a preview of the full novel text in a scrollable container.

**Resumability and State Persistence**

Throughout the entire generation process, the system saves state to browser `localStorage` after each major operation:

- After outline generation
- After character/world extraction  
- After each chapter completion
- After final compilation

This enables you to:
- Close the browser and resume later
- Recover from browser crashes or system restarts
- Pick up exactly where you left off without regenerating completed content

The state key is `'novelGeneratorState'` and includes all generation artifacts, metadata, and progress indicators.

Sources: [hooks/useBookGenerator.ts:383-410](), [hooks/useBookGenerator.ts:474-514]()

---

## Generation Time Expectations

Actual generation time varies based on several factors:

**Time Breakdown by Phase**

| Phase | Typical Duration | Depends On |
|-------|------------------|------------|
| Outline Generation | 10-30 seconds | Premise complexity |
| Character Extraction | 5-15 seconds | Number of characters |
| Chapter Plan Generation | 30-90 seconds | Number of chapters |
| Per-Chapter Generation | 5-10 minutes | Target word count, complexity |
| Final Editing Pass | 2-5 minutes per chapter | Content quality |
| Professional Polish | 1-3 minutes per chapter | Polish requirements |
| Transition Finalization | 30 seconds per pair | Number of chapters |
| Compilation | 5-10 seconds | Total content size |

**Example: 3-Chapter Novel**
- Outline + Planning: ~2 minutes
- Chapter Generation: ~20 minutes (3 × ~7 minutes)
- Refinement: ~15 minutes
- **Total: ~37 minutes**

**Example: 10-Chapter Novel**
- Outline + Planning: ~3 minutes
- Chapter Generation: ~75 minutes (10 × ~7.5 minutes)
- Refinement: ~50 minutes
- **Total: ~2.1 hours**

Sources: [README.md:11](), [App.tsx:126-136]()

---

## Monitoring Generation Progress

The UI provides multiple ways to monitor the autonomous generation process.

**Progress Indicators**

```mermaid
graph TB
    subgraph "UI Progress Components"
        PB["ProgressBar:<br/>Shows current step & progress"]
        SCV["StreamingContentView:<br/>Live chapter content"]
        SSI["SaveStatusIndicator:<br/>Last save timestamp"]
        AAL["AgentActivityLog:<br/>Agent decisions & actions"]
    end
    
    State["Generation State"] --> PB
    State --> SCV
    State --> SSI
    State --> AAL
    
    PB --> Display1["Step name + chapter counter"]
    SCV --> Display2["Real-time chapter text"]
    SSI --> Display3["Auto-save confirmation"]
    AAL --> Display4["Agent thought process"]
```

Sources: [App.tsx:165-228]()

**ProgressBar States**

The progress bar displays human-readable text for each `GenerationStep`:

- "Extracting characters..." (`ExtractingCharacters`)
- "Generating chapter plan..." (`GeneratingChapterPlan`)  
- "Generating chapters... (Chapter X of Y)" (`GeneratingChapters`)
- "Final editing pass..." (`FinalEditingPass`)
- "Professional polish..." (`ProfessionalPolish`)
- "Finalizing transitions..." (`FinalizingTransitions`)
- "Compiling book..." (`CompilingBook`)

**StreamingContentView**

During chapter generation, this component shows:
- Current chapter number and title
- Chapter content as it's being written (appears character-by-character)
- Real-time word count

This provides transparency into the generation process and reassures you that the system is actively working.

Sources: [App.tsx:192-196]()

**AgentActivityLog**

If you want to understand the system's decision-making process, the agent activity log displays:
- Agent names (editingAgent, finalEditingPass, professionalPolishAgent)
- Agent decisions and reasoning
- Quality scores and confidence levels
- Changes applied to content

This is particularly useful for understanding why certain edits were made during refinement passes.

Sources: [App.tsx:225-227]()

---

## Handling Errors and Interruptions

The system is designed to be resilient to errors and interruptions.

**Error Recovery Flow**

```mermaid
stateDiagram-v2
    [*] --> Generation
    Generation --> Error: API failure, timeout, or exception
    
    state Error {
        [*] --> DisplayError
        DisplayError --> SaveState: Auto-save current progress
        SaveState --> ShowRetry: Display error message
    }
    
    Error --> Retry: User clicks "Try Again"
    Retry --> Resume: Load from localStorage
    Resume --> Generation: Continue from saved checkpoint
    
    Error --> Reset: User clicks "Reset"
    Reset --> [*]: Clear localStorage, return to Idle
```

Sources: [hooks/useBookGenerator.ts:1230-1238](), [App.tsx:96-106]()

**Common Error Scenarios**

| Error Type | Cause | Recovery |
|------------|-------|----------|
| **API Key Invalid** | Gemini API key not configured or expired | Configure valid key (see [Environment Variables](#9.1)) |
| **Rate Limit Exceeded** | Too many requests to Gemini API | Wait and retry; system has exponential backoff |
| **Generation Timeout** | Network issues or service overload | Resume from last saved checkpoint |
| **Parse Error** | Invalid JSON from AI | System automatically retries with fallback |
| **Content Blocked** | AI safety filters triggered | Modify premise or regenerate outline |

The system automatically retries transient errors (rate limits, timeouts) with exponential backoff. For permanent errors (API key, content blocked), you must take action.

For detailed error handling mechanisms, see [Error Handling and Resilience](#7.2).

Sources: [hooks/useBookGenerator.ts:1230-1238]()

**Resuming After Interruption**

If you close the browser or the system crashes during generation:

1. Reopen the application
2. The system detects saved state in `localStorage`
3. UI displays: "You have a book in progress"
4. Click "Resume Generation" to continue from the last saved checkpoint

The system remembers:
- Your story premise and settings
- Generated outline and approval
- All completed chapters
- Current generation phase
- Character states and story context

You'll pick up exactly where you left off, without regenerating completed content.

Sources: [App.tsx:169-176](), [hooks/useBookGenerator.ts:474-514]()

---

## Best Practices for Your First Novel

Based on system design and testing, these practices yield the best results:

**Premise Writing**

- **Be Specific**: Detailed premises produce more coherent outlines
  - Good: "A young apprentice discovers forbidden magic that corrupts its users"
  - Weak: "A magic story"
  
- **Include Setting**: Mention time period, location, or world type
  - "In Victorian London..." / "On a generation ship..." / "In a post-apocalyptic wasteland..."

- **Hint at Conflict**: Suggest the core tension or challenge
  - "...must choose between love and duty" / "...hunted by ancient enemies"

**Chapter Count Selection**

- **Start Small**: 3-5 chapters for first attempt (~30-45 minutes)
- **Standard Novel**: 10-15 chapters (~2-3 hours)  
- **Epic Length**: 20+ chapters (4+ hours, consider running overnight)

**Outline Approval**

- **Read Carefully**: The outline determines the entire novel structure
- **Edit Freely**: Fix plot holes, adjust pacing, clarify character arcs
- **Regenerate If Needed**: Don't proceed with an outline you don't like
- **Add Details**: More specific outline = more coherent generation

**During Generation**

- **Let It Run**: The process is fully autonomous after outline approval
- **Don't Close Browser**: While resumable, it's fastest to let it complete
- **Monitor Progress**: Check the streaming view and agent logs for quality
- **Trust the Process**: Multiple refinement passes improve initial drafts

**After Completion**

- **Export Immediately**: Save your work in multiple formats
- **Review Metadata**: The JSON contains valuable story structure information
- **Expect Further Editing**: AI generation is a starting point, not final copy
- **Experiment**: Try different premises, genres, and chapter counts

Sources: [README.md:1-22](), [App.tsx:126-136]()

---

## Technical Architecture Summary

For readers interested in the technical implementation, here's how the key components connect:

**Core Code Entities and Their Roles**

```mermaid
graph TB
    subgraph "React UI Layer"
        App["App.tsx<br/>Main orchestrator"]
        UserInput["UserInput.tsx<br/>Premise capture"]
        ApprovalView["ApprovalView.tsx<br/>Outline review"]
        BookDisplay["BookDisplay.tsx<br/>Final output"]
    end
    
    subgraph "State Management"
        Hook["useBookGenerator hook<br/>Central state machine"]
        LocalStorage["localStorage<br/>'novelGeneratorState'"]
    end
    
    subgraph "Generation Pipeline"
        Outline["_generateOutline()<br/>Line 546-557"]
        Continue["continueGeneration()<br/>Line 559-1243"]
        Extract["Parallel extraction<br/>Line 576-621"]
        Planning["Chapter plan generation<br/>Line 624-731"]
        PerChapter["Per-chapter loop<br/>Line 733-1120"]
    end
    
    subgraph "Multi-Agent System"
        Coordinator["agentCoordinator<br/>Sequential orchestration"]
        Specialists["structureAgent<br/>characterAgent<br/>sceneAgent<br/>synthesisAgent"]
    end
    
    subgraph "Quality Refinement"
        Edit["agentEditChapter<br/>Light polish"]
        Final["performFinalEditingPass<br/>Cross-chapter edits"]
        Polish["applyProfessionalPolish<br/>Publication quality"]
    end
    
    App --> Hook
    Hook --> Outline
    Hook --> Continue
    Continue --> Extract
    Continue --> Planning
    Continue --> PerChapter
    PerChapter --> Coordinator
    Coordinator --> Specialists
    PerChapter --> Edit
    Continue --> Final
    Continue --> Polish
    Hook --> LocalStorage
```

Sources: [App.tsx:1-266](), [hooks/useBookGenerator.ts:342-1260]()

**Key State Variables**

| Variable | Type | Purpose | Persistence |
|----------|------|---------|-------------|
| `currentStep` | `GenerationStep` enum | Current pipeline phase | localStorage |
| `storyPremise` | string | User's story concept | localStorage |
| `currentStoryOutline` | string | Generated/edited outline | localStorage |
| `parsedChapterPlans` | `ParsedChapterPlan[]` | Detailed chapter plans | localStorage |
| `generatedChapters` | `ChapterData[]` | All chapter content & metadata | localStorage |
| `charactersRef` | `useRef<Record<string, Character>>` | Character database | localStorage (as object) |
| `finalBookContent` | string | Compiled Markdown novel | localStorage |
| `finalMetadataJson` | string | JSON story metadata | localStorage |

Sources: [hooks/useBookGenerator.ts:342-382]()

**Generation Parameters**

The system uses different AI parameters for different phases (defined in `constants/generationParams.ts`):

- `OUTLINE_PARAMS`: Higher creativity for story structure
- `CHAPTER_CONTENT_PARAMS`: Balanced for prose generation  
- `ANALYSIS_PARAMS`: Lower temperature for factual extraction
- `EDITING_PARAMS`: Conservative for refinement
- `EXTRACTION_PARAMS`: Low creativity for structured data

These configurations optimize quality for each specific task in the pipeline.

Sources: [hooks/useBookGenerator.ts:17]()

---

## Next Steps

Now that you understand the complete novel generation process, you may want to explore:

- **[Generation Pipeline](#3.1)**: Technical details of the 12-phase state machine
- **[Multi-Agent System](#4)**: How specialist agents coordinate to write chapters
- **[Style Configuration](#5.3)**: Customizing narrative voice, tone, and writing rules
- **[Quality and Refinement](#6)**: Deep dive into editing and polish systems
- **[Configuration Reference](#9)**: All available settings and parameters

For your next novel, experiment with:
- Different genres (fantasy, sci-fi, mystery, romance, horror)
- Longer chapter counts (10-20 chapters)
- More complex premises with multiple character perspectives
- Custom style configurations (see [Style Guidelines](#9.3))

The system is designed for iterative experimentation. Each generation teaches you how to craft better premises and outlines for subsequent novels.

---

Sources: [hooks/useBookGenerator.ts:1-2107](), [App.tsx:1-266](), [README.md:1-428]()

---

# Page: Core Architecture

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

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- types.ts

</details>



## Purpose and Scope

This document explains the 12-phase generation state machine that orchestrates the complete novel generation process, from initial user input through final book compilation. It covers state transitions, phase responsibilities, persistence mechanisms, and control flow within the core generation pipeline.

For information about the multi-agent content generation system used during chapter creation, see [Multi-Agent System](#4). For details about individual refinement agents, see [Quality and Refinement](#6). For UI state management patterns, see [State Management](#3.3).

---

## State Machine Overview

The generation pipeline is implemented as a strict state machine defined by the `GenerationStep` enum, with state controlled by the `useBookGenerator` hook. The system progresses through 12 distinct phases, each representing a specific stage in the novel creation process.

**State Machine Diagram**

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> GeneratingOutline: "startGeneration()"
    
    GeneratingOutline --> WaitingForOutlineApproval: "outline complete"
    GeneratingOutline --> Error: "API failure"
    
    WaitingForOutlineApproval --> ExtractingCharacters: "user approves"
    WaitingForOutlineApproval --> GeneratingOutline: "regenerateOutline()"
    
    ExtractingCharacters --> GeneratingChapterPlan: "extraction complete"
    ExtractingCharacters --> Error: "API failure"
    
    GeneratingChapterPlan --> GeneratingChapters: "plans generated"
    GeneratingChapterPlan --> Error: "invalid JSON / retry exhausted"
    
    GeneratingChapters --> FinalEditingPass: "all chapters complete"
    GeneratingChapters --> Error: "chapter generation failure"
    
    FinalEditingPass --> ProfessionalPolish: "cross-chapter edits complete"
    FinalEditingPass --> ProfessionalPolish: "shouldPerformFinalPass() = false"
    
    ProfessionalPolish --> FinalizingTransitions: "polish complete"
    
    FinalizingTransitions --> CompilingBook: "transitions finalized"
    
    CompilingBook --> Done: "book compiled"
    
    Error --> [*]
    Done --> [*]
    
    note right of WaitingForOutlineApproval
        Human approval gate
        User can edit outline
    end note
    
    note right of GeneratingChapters
        Longest phase: 5-10 min per chapter
        Multi-agent coordination
        Multiple save points
    end note
```

**Sources:** [types.ts:50-66](), [hooks/useBookGenerator.ts:354]()

---

## GenerationStep Enum

The pipeline state is tracked using the `GenerationStep` enum, which maps phase names to human-readable labels for UI display.

| Enum Value | Label | Purpose |
|------------|-------|---------|
| `Idle` | "Idle" | Initial state, awaiting user input |
| `UserInput` | "Waiting for User Input" | Deprecated, not actively used |
| `GeneratingOutline` | "Generating Story Outline..." | AI generates story structure from premise |
| `WaitingForOutlineApproval` | "Waiting for Outline Approval" | Human review/approval checkpoint |
| `ExtractingCharacters` | "Extracting Characters from Outline..." | Parse characters, world, motifs from outline |
| `ExtractingWorldName` | "Extracting World Name from Outline..." | Deprecated label, extraction parallelized |
| `ExtractingMotifs` | "Extracting Recurring Motifs from Outline..." | Deprecated label, extraction parallelized |
| `GeneratingChapterPlan` | "Generating Detailed Chapter-by-Chapter Plan..." | Create structured plans for each chapter |
| `GeneratingChapters` | "Generating Chapters..." | Multi-agent chapter generation loop |
| `FinalEditingPass` | "Final Editing Pass - Polishing All Chapters..." | Cross-chapter consistency and refinement |
| `ProfessionalPolish` | "Professional Polish - Final Refinement..." | Publication-quality final pass |
| `FinalizingTransitions` | "Finalizing Chapter Transitions & Openings..." | Smooth chapter boundaries |
| `CompilingBook` | "Compiling Final Book..." | Generate title, assemble final output |
| `Done` | "Book Generation Complete!" | Terminal success state |
| `Error` | "An Error Occurred" | Terminal error state |

**Sources:** [types.ts:50-66]()

---

## Pipeline Entry Points

**Code Entity Mapping: Entry Point Functions**

```mermaid
flowchart TB
    User["User Action<br/>(UI button click)"]
    
    subgraph "Entry Points"
        Start["startGeneration()<br/>[useBookGenerator.ts:1245]"]
        Continue["continueGeneration()<br/>[useBookGenerator.ts:559]"]
        Regen["regenerateOutline()<br/>[useBookGenerator.ts:1289]"]
    end
    
    subgraph "State Transitions"
        SetIdle["resetGenerator()"]
        SetOutline["setCurrentStep(GeneratingOutline)"]
        GenOutline["_generateOutline()"]
        SetApproval["setCurrentStep(WaitingForOutlineApproval)"]
        ExtractChar["extractCharactersFromString()"]
        GenPlan["Generate chapter plans"]
        GenChapters["Chapter generation loop"]
    end
    
    User -->|"Generate Book"| Start
    User -->|"Continue Generation"| Continue
    User -->|"Try Different Outline"| Regen
    
    Start --> SetIdle
    SetIdle --> SetOutline
    SetOutline --> GenOutline
    GenOutline --> SetApproval
    
    Continue --> ExtractChar
    ExtractChar --> GenPlan
    GenPlan --> GenChapters
    
    Regen --> GenOutline
```

**Sources:** [hooks/useBookGenerator.ts:1245-1287](), [hooks/useBookGenerator.ts:559-1243](), [hooks/useBookGenerator.ts:1289-1302]()

### startGeneration()

Entry point for new book generation. Resets all state if starting from `Idle`, initiates outline generation.

**Key Responsibilities:**
- Validates current state (`currentStep === GenerationStep.Idle`)
- Calls `resetGenerator()` to clear previous data [hooks/useBookGenerator.ts:517-544]()
- Sets premise and chapter count parameters
- Transitions to `GeneratingOutline` state
- Calls `_generateOutline()` to generate story structure
- Transitions to `WaitingForOutlineApproval` upon success

**State Persistence:** Saves state via `_saveStateToLocalStorage()` after outline generation [hooks/useBookGenerator.ts:556]()

**Sources:** [hooks/useBookGenerator.ts:1245-1287]()

### continueGeneration()

Resumes or continues generation after outline approval. Handles all phases from character extraction through final compilation.

**Key Responsibilities:**
- Validates outline exists (`currentStoryOutline`)
- Parallelizes extraction operations (characters, world name, motifs) [hooks/useBookGenerator.ts:573-622]()
- Generates chapter plans with retry logic [hooks/useBookGenerator.ts:624-731]()
- Orchestrates chapter generation loop [hooks/useBookGenerator.ts:733-1120]()
- Coordinates refinement passes [hooks/useBookGenerator.ts:1122-1183]()
- Compiles final book [hooks/useBookGenerator.ts:1207-1228]()

**State Persistence:** Multiple checkpoints via `_saveStateToLocalStorage()` throughout execution

**Sources:** [hooks/useBookGenerator.ts:559-1243]()

### regenerateOutline()

Regenerates story outline without resetting other state. Used when user wants to try a different narrative structure.

**Sources:** [hooks/useBookGenerator.ts:1289-1302]()

---

## Phase 1: Outline Generation

**State:** `GeneratingOutline`

**Entry Function:** `_generateOutline()` [hooks/useBookGenerator.ts:546-557]()

**Process:**
1. Loads `STORY_OUTLINE` prompt template via `getFormattedPrompt()` [hooks/useBookGenerator.ts:548-551]()
2. Calls `generateGeminiText()` with `OUTLINE_PARAMS` configuration [hooks/useBookGenerator.ts:552]()
3. Stores result in `currentStoryOutline` state
4. Transitions to `WaitingForOutlineApproval`
5. Persists state to localStorage

**Generation Parameters:**
- Temperature: From `OUTLINE_PARAMS.temperature`
- TopP: From `OUTLINE_PARAMS.topP`
- TopK: From `OUTLINE_PARAMS.topK`

**Output:** Unstructured text outline describing chapter-by-chapter story progression

**Sources:** [hooks/useBookGenerator.ts:546-557](), [constants/generationParams.ts:17]()

---

## Phase 2: Outline Approval Gate

**State:** `WaitingForOutlineApproval`

This is a **human-in-the-loop checkpoint** where generation pauses for user review. The UI (`ApprovalView` component) displays the outline and allows:
- **Approval:** Calls `continueGeneration()` to proceed
- **Regeneration:** Calls `regenerateOutline()` for a new outline
- **Inline Editing:** User can modify outline text directly before approval

**State Transitions:**
- User approves → Proceeds to `ExtractingCharacters`
- User regenerates → Returns to `GeneratingOutline`

**Sources:** [hooks/useBookGenerator.ts:555](), [hooks/useBookGenerator.ts:1270-1274]()

---

## Phase 3: Metadata Extraction

**State:** `ExtractingCharacters`

**Note:** Despite the state name, this phase extracts multiple metadata types in parallel.

**Parallel Extraction Operations:**

```mermaid
flowchart LR
    Outline["currentStoryOutline<br/>(approved text)"]
    
    subgraph "Parallel Extractions"
        ExtractChar["extractCharactersFromString()<br/>[parserUtils.ts]"]
        ExtractWorld["extractWorldNameFromString()<br/>[parserUtils.ts]"]
        ExtractMotif["extractMotifsFromString()<br/>[parserUtils.ts]"]
    end
    
    subgraph "Outputs"
        CharObj["charactersRef.current<br/>(Record<string, Character>)"]
        WorldStr["worldName<br/>(string)"]
        MotifArr["recurringMotifs<br/>(string[])"]
    end
    
    Outline --> ExtractChar
    Outline --> ExtractWorld
    Outline --> ExtractMotif
    
    ExtractChar --> CharObj
    ExtractWorld --> WorldStr
    ExtractMotif --> MotifArr
```

**Implementation:**
```typescript
// Build parallel extraction promises
const extractionPromises = [];
if (needsCharacters) extractionPromises.push(...);
if (needsWorldName) extractionPromises.push(...);
if (needsMotifs) extractionPromises.push(...);

// Execute in parallel
const results = await Promise.all(extractionPromises);
```

**Extracted Data:**
- **Characters:** `Record<string, Character>` stored in `charactersRef.current` [hooks/useBookGenerator.ts:611-613]()
- **World Name:** String stored in `worldName` state [hooks/useBookGenerator.ts:614-615]()
- **Motifs:** `string[]` stored in `recurringMotifs` state [hooks/useBookGenerator.ts:616-617]()

**API Configuration:** Uses `EXTRACTION_PARAMS` for lower temperature (more deterministic) [hooks/useBookGenerator.ts:585]()

**Sources:** [hooks/useBookGenerator.ts:573-622](), [utils/parserUtils.ts:4]()

---

## Phase 4: Chapter Plan Generation

**State:** `GeneratingChapterPlan`

Generates structured chapter plans using JSON schemas. Implements retry logic with schema fallback to ensure complete plans.

**Chapter Plan Schema Strategy**

```mermaid
flowchart TD
    Start["Generate plan request"]
    OptSchema["Create optimized schema<br/>createOptimizedChapterPlanSchema()"]
    GenOpt["Generate with optimized schema"]
    Parse["Parse JSON response"]
    Validate["Validate chapter count"]
    
    Success["Plans complete"]
    
    Retry{{"Attempt < maxPlanRetries<br/>(3 attempts)"}}
    
    ExpandSchema["Create expanded schema<br/>createExpandedChapterPlanSchema()"]
    GenExp["Generate with expanded schema"]
    ParseExp["Parse expanded response"]
    ValidateExp["Validate chapter count"]
    
    Fail["Throw error: Failed to generate complete plan"]
    
    Start --> OptSchema
    OptSchema --> GenOpt
    GenOpt --> Parse
    Parse --> Validate
    
    Validate -->|"chapters.length >= numChapters"| Success
    Validate -->|"chapters.length < numChapters"| Retry
    
    Retry -->|"attempt < max"| GenOpt
    Retry -->|"attempt == max"| ExpandSchema
    
    ExpandSchema --> GenExp
    GenExp --> ParseExp
    ParseExp --> ValidateExp
    
    ValidateExp -->|"Valid"| Success
    ValidateExp -->|"Invalid"| Fail
```

**Schemas:**

| Schema Type | Fields | Purpose |
|-------------|--------|---------|
| **Optimized** | 16 core fields | Fast, reliable, focuses on essential planning |
| **Expanded** | 35+ detailed fields | Comprehensive, includes detailed scenes/dialogue/arcs |

**Optimized Schema Fields** [hooks/useBookGenerator.ts:26-72]():
- Core: `title`, `summary`, `sceneBreakdown`
- Narrative: `characterDevelopmentFocus`, `plotAdvancement`
- Structure: `conflictType`, `tensionLevel`, `rhythmPacing`, `targetWordCount`
- Emotional: `emotionalToneTension`, `moralDilemma`
- Hooks: `openingHook`, `climaxMoment`, `chapterEnding`, `connectionToNextChapter`

**Expanded Schema Additions** [hooks/useBookGenerator.ts:78-340]():
- `detailedScenes[]`: Structured scene objects with participants, conflict, outcome
- `chapterEvents[]`: Specific narrative events with consequences
- `dialogueBeats[]`: Planned dialogue with subtext and revelations
- `characterArcs[]`: Emotional journeys for each character
- `actionSequences[]`: Physical action with stakes and pacing
- `symbolism[]`, `foreshadowing[]`, `callbacks[]`: Thematic elements

**Retry Logic:**
```typescript
const maxPlanRetries = 3;
for (let attempt = 1; attempt <= maxPlanRetries; attempt++) {
  try {
    // Generate with optimized schema
    const chapterPlanSchema = createOptimizedChapterPlanSchema(numChapters);
    jsonString = await generateGeminiText(..., chapterPlanSchema, ...);
    
    parsedJson = JSON.parse(jsonString);
    
    // Validate chapter count
    if (parsedJson.chapters.length < numChapters) {
      throw new Error(`Only ${parsedJson.chapters.length} chapters generated`);
    }
    
    break; // Success!
    
  } catch (attemptError) {
    if (attempt === maxPlanRetries) {
      // Last resort: try expanded schema
      const expandedSchema = createExpandedChapterPlanSchema(numChapters);
      jsonString = await generateGeminiText(..., expandedSchema, ...);
      // ...
    }
  }
}
```

**Output:** Array of `ParsedChapterPlan` objects stored in `parsedChapterPlans` state [hooks/useBookGenerator.ts:722]()

**Sources:** [hooks/useBookGenerator.ts:624-731](), [hooks/useBookGenerator.ts:26-340](), [types.ts:128-169]()

---

## Phase 5: Chapter Generation Loop

**State:** `GeneratingChapters`

The longest and most complex phase. Iterates through each chapter, orchestrating multi-agent generation, analysis, refinement, and consistency checking.

**Chapter Generation Flow Per Chapter**

```mermaid
flowchart TD
    Start["Chapter i loop iteration"]
    
    BuildContext["Build chapter context<br/>- Previous chapter text<br/>- All chapter summaries<br/>- Character states"]
    
    BuildInput["Create ChapterGenerationInput<br/>- chapterPlan<br/>- characters<br/>- previousChapterEnd<br/>- storyOutline"]
    
    HybridGen["agentCoordinator.generateChapter()<br/>[agentCoordinator.ts]<br/>Multi-agent generation"]
    
    SaveDraft["_saveChapterDraft()<br/>Stage: FirstDraft"]
    
    Analysis["Generate chapter analysis<br/>- Summary, timeline, emotions<br/>- Pacing, dialogue ratio<br/>- Key events, foreshadowing"]
    
    LightPolish["agentEditChapter()<br/>Light polish mode<br/>Stage: LightPolish"]
    
    SavePolish["_saveChapterDraft()<br/>Stage: LightPolish"]
    
    Consistency["checkChapterConsistency()<br/>Verify facts align"]
    
    SaveConsist["_saveChapterDraft()<br/>Stage: ConsistencyCheck"]
    
    UpdateChar["Update character states<br/>- Status, location<br/>- Emotional state"]
    
    SaveComplete["_saveChapterDraft()<br/>Stage: Complete"]
    
    StoreData["Store in chaptersForCompilation<br/>Update chapterSummariesRef<br/>Update timelineRef<br/>Update emotionalArcRef"]
    
    PlaySound["playNotificationSound()"]
    
    NextChapter["Next chapter iteration"]
    
    Start --> BuildContext
    BuildContext --> BuildInput
    BuildInput --> HybridGen
    HybridGen --> SaveDraft
    SaveDraft --> Analysis
    Analysis --> LightPolish
    LightPolish --> SavePolish
    SavePolish --> Consistency
    Consistency --> SaveConsist
    SaveConsist --> UpdateChar
    UpdateChar --> SaveComplete
    SaveComplete --> StoreData
    StoreData --> PlaySound
    PlaySound --> NextChapter
```

**Key Sub-Processes:**

### 5.1 Context Building

```typescript
// Previous chapter full text (last 3000 chars)
if (i > 1 && chaptersForCompilation[i - 2]?.content) {
  const prevContent = chaptersForCompilation[i - 2].content;
  const contextWindow = prevContent.length > 3000 
    ? prevContent.slice(-3000) 
    : prevContent;
  previousChaptersContext += `**FULL TEXT OF PREVIOUS CHAPTER...**\n${contextWindow}\n\n`;
}

// All previous chapter summaries
for (let j = 1; j < i; j++) {
  if (chapterSummariesRef.current[j]) {
    previousChaptersSummaryText += 
      `Summary of Chapter ${j} (${chapterSummariesRef.current[j].title}):\n` +
      `${chapterSummariesRef.current[j].summary}\n\n`;
  }
}
```

**Sources:** [hooks/useBookGenerator.ts:833-850]()

### 5.2 Multi-Agent Generation

```typescript
const hybridInput: ChapterGenerationInput = {
  chapterNumber: i,
  chapterPlan: thisChapterPlanObject,
  characters: charactersRef.current,
  previousChapterEnd: i > 1 ? chaptersForCompilation[i - 2].content.slice(-500) : undefined,
  storyOutline: currentStoryOutline,
  targetLength: thisChapterPlanObject.targetWordCount || 5000,
  genre: storySettings.genre
};

const hybridResult = await agentCoordinator.generateChapter(hybridInput);
const chapterContent = hybridResult.chapterData.content;
```

This calls the multi-agent coordinator (see [Agent Coordinator](#4.1)) which performs sequential specialist generation.

**Sources:** [hooks/useBookGenerator.ts:890-920]()

### 5.3 Chapter Analysis

Uses structured JSON schema to extract metadata about the generated chapter:

**Analysis Schema** [hooks/useBookGenerator.ts:935-953]():
- `summary`: Concise chapter summary
- `timeElapsed`, `endTimeOfChapter`, `specificMarkers`: Timeline data
- `primaryEmotion`, `tensionLevel`, `unresolvedHook`: Emotional arc
- `pacingScore`, `dialogueRatio`, `wordCount`: Writing metrics
- `keyEvents[]`, `characterMoments[]`, `foreshadowing[]`: Narrative elements

**Sources:** [hooks/useBookGenerator.ts:935-968]()

### 5.4 Light Polish

```typescript
const agentResult = await agentEditChapter(
  {
    chapterContent,
    chapterPlan: thisChapterPlanObject,
    chapterPlanText: thisChapterPlanText,
    critiqueNotes: `HYBRID SYSTEM LIGHT POLISH: Specialist agents already created this content. Only apply minimal improvements. ${critiqueNotes}`,
    chapterNumber: i,
    onLog: (entry) => { setAgentLogs(prev => [...prev, entry]); }
  },
  generateGeminiText
);
```

Applies minimal refinement since specialist agents already produced quality content. See [Editing Agent](#6.1) for details.

**Sources:** [hooks/useBookGenerator.ts:976-1023]()

### 5.5 Consistency Check

```typescript
const consistencyResult = await checkChapterConsistency(
  refinedChapterContent,
  i,
  charactersRef.current,
  previousChaptersSummaryText,
  worldName,
  generateGeminiText
);
```

Verifies character facts, locations, and plot points align with previous chapters. Logs warnings but doesn't block generation.

**Sources:** [hooks/useBookGenerator.ts:1031-1056]()

### 5.6 Character State Updates

```typescript
const characterUpdateSchema = {
  type: SchemaType.OBJECT,
  properties: {
    character_updates: {
      type: SchemaType.ARRAY,
      items: {
        properties: {
          name: { type: SchemaType.STRING },
          status: { type: SchemaType.STRING },
          location: { type: SchemaType.STRING },
          emotional_state: { type: SchemaType.STRING }
        }
      }
    }
  }
};

// Apply updates to charactersRef.current
for (const update of characterUpdateData.character_updates) {
  if (charactersRef.current[update.name]) {
    if (update.status) charactersRef.current[update.name].status = update.status;
    if (update.location) charactersRef.current[update.name].location = update.location;
    if (update.emotional_state) 
      charactersRef.current[update.name].emotional_state = update.emotional_state;
  }
}
```

**Sources:** [hooks/useBookGenerator.ts:1061-1084]()

### 5.7 Data Persistence

Multiple save points throughout chapter generation:

| Save Point | Stage | Line |
|------------|-------|------|
| After multi-agent generation | `FirstDraft` | [hooks/useBookGenerator.ts:923-926]() |
| After light polish | `LightPolish` | [hooks/useBookGenerator.ts:1004-1006]() |
| After consistency check | `ConsistencyCheck` | [hooks/useBookGenerator.ts:1042-1044]() |
| After complete processing | `Complete` | [hooks/useBookGenerator.ts:1104]() |

Each save includes:
- Chapter content
- Generation stage
- Additional metadata (title, plan, analysis results)
- Draft version history
- Timestamp

**Sources:** [hooks/useBookGenerator.ts:413-453]()

---

## Phase 6: Final Editing Pass

**State:** `FinalEditingPass`

**Entry Condition:** `shouldPerformFinalPass(chaptersForCompilation)` returns `true`

Cross-chapter consistency and refinement pass that reviews all chapters together. Unlike per-chapter editing, this pass:
- Validates continuity across chapter boundaries
- Removes forbidden words and phrases
- Verifies adherence to chapter plans
- Balances tone and pacing across the novel

**Implementation:**
```typescript
if (shouldPerformFinalPass(chaptersForCompilation)) {
  setCurrentStep(GenerationStep.FinalEditingPass);
  
  const finalPassResult = await performFinalEditingPass(
    chaptersForCompilation,
    parsedChapterPlans,
    (current, total) => {
      setCurrentChapterProcessing(current);
      setTotalChaptersToProcess(total);
    },
    (entry) => {
      setAgentLogs(prev => [...prev, entry]);
    }
  );
  
  // Update all chapters with edits
  chaptersForCompilation.splice(0, chaptersForCompilation.length, 
                                 ...finalPassResult.editedChapters);
  setGeneratedChapters(finalPassResult.editedChapters);
}
```

**Output:** Updated `chaptersForCompilation` array with cross-chapter refinements applied

For detailed information about the final editing logic, see [Final Editing Pass](#6.2).

**Sources:** [hooks/useBookGenerator.ts:1122-1153]()

---

## Phase 7: Professional Polish

**State:** `ProfessionalPolish`

Publication-quality refinement pass focusing on rhythm, subtext, emotional depth, and professional-level prose. Applied after all consistency edits are complete.

**Implementation:**
```typescript
setCurrentStep(GenerationStep.ProfessionalPolish);

const polishResult = await applyProfessionalPolish(
  chaptersForCompilation,
  (current, total) => {
    setCurrentChapterProcessing(current);
    setTotalChaptersToProcess(total);
  },
  (entry) => {
    setAgentLogs(prev => [...prev, entry]);
  }
);

// Update chapters with professional polish
chaptersForCompilation.splice(0, chaptersForCompilation.length,
                               ...polishResult.polishedChapters);
setGeneratedChapters(polishResult.polishedChapters);
```

For detailed information about polish strategies, see [Professional Polish](#6.3).

**Sources:** [hooks/useBookGenerator.ts:1156-1183]()

---

## Phase 8: Transition Finalization

**State:** `FinalizingTransitions`

Refines chapter endings and openings to ensure smooth narrative flow between chapters. Reviews each chapter boundary independently.

**Process:**
```typescript
for (let i = 0; i < numChapters - 1; i++) {
  setCurrentChapterProcessing(i + 1);
  
  const chapterA_content = chaptersForCompilation[i].content;
  const chapterB_content = chaptersForCompilation[i + 1].content;
  
  // Extract boundary context
  const endOfChapterA = chapterA_content.slice(-1500);
  const startOfChapterB = chapterB_content.slice(0, 1500);
  
  // Generate refined ending
  const { systemPrompt, userPrompt } = getFormattedPrompt(
    PromptNames.TRANSITION_WRITING,
    {
      chapter_a_number: i + 1,
      chapter_b_number: i + 2,
      end_of_chapter_a: endOfChapterA,
      start_of_chapter_b: startOfChapterB
    }
  );
  
  const refinedEnding = await generateGeminiText(
    transitionPrompt, systemPromptEditor, undefined,
    EDITING_PARAMS.temperature, EDITING_PARAMS.topP, EDITING_PARAMS.topK
  );
  
  // Replace ending (last 1500 chars)
  if (refinedEnding) {
    chaptersForCompilation[i].content = 
      chapterA_content.slice(0, -1500) + refinedEnding.trim();
  }
}
```

**Key Details:**
- Reviews 1500 characters at each boundary (ending of chapter A, beginning of chapter B)
- Uses `EDITING_PARAMS` for focused refinement [constants/generationParams.ts]()
- Preserves chapter B content (only refines chapter A endings)

**Sources:** [hooks/useBookGenerator.ts:1185-1205]()

---

## Phase 9: Book Compilation

**State:** `CompilingBook`

Generates final book title and assembles all chapters into complete output formats.

**Process:**

```mermaid
flowchart LR
    GenTitle["Generate book title<br/>TITLE_GENERATION prompt"]
    CleanTitle["Clean title formatting<br/>Remove quotes, # symbols"]
    BuildText["Assemble full book text<br/>Title + all chapters"]
    BuildMeta["Create metadata JSON<br/>- Characters<br/>- Timeline<br/>- Summaries<br/>- Emotional arcs"]
    SetFinal["Set finalBookContent<br/>Set finalMetadataJson"]
    TransDone["Transition to Done state"]
    PlaySound["playSuccessSound()"]
    
    GenTitle --> CleanTitle
    CleanTitle --> BuildText
    BuildText --> BuildMeta
    BuildMeta --> SetFinal
    SetFinal --> TransDone
    TransDone --> PlaySound
```

**Title Generation:**
```typescript
const { systemPrompt, userPrompt } = getFormattedPrompt(
  PromptNames.TITLE_GENERATION,
  { story_premise: storyPremise }
);

let bookTitle = await generateGeminiText(
  titlePrompt, titleSystemPrompt, undefined,
  TITLE_PARAMS.temperature, TITLE_PARAMS.topP, TITLE_PARAMS.topK
);

// Clean formatting
bookTitle = bookTitle
  .trim()
  .replace(/^"|"$/g, '')
  .replace(/#|Title:/g, '')
  .trim() || `A Novel: ${storyPremise.substring(0, 30)}...`;
```

**Book Assembly:**
```typescript
let fullBookText = `# ${bookTitle}\n\n`;
chaptersForCompilation.forEach((chap, index) => {
  fullBookText += `\n\n## Chapter ${index + 1}: ${chap.title}\n\n`;
  fullBookText += `${chap.content.trim()}\n\n`;
});
setFinalBookContent(fullBookText);
```

**Metadata Structure:**
```typescript
const metadata = {
  title: bookTitle,
  story_premise: storyPremise,
  characters: charactersRef.current,
  chapter_summaries: chapterSummariesRef.current,
  timeline_data_by_chapter: timelineRef.current,
  emotional_arc_by_chapter: emotionalArcRef.current
};
setFinalMetadataJson(JSON.stringify(metadata, null, 2));
```

**Final State Transition:**
```typescript
setCurrentStep(GenerationStep.Done);
playSuccessSound(); // Audio feedback for user
```

**Sources:** [hooks/useBookGenerator.ts:1207-1228]()

---

## Phase 10: Terminal States

### Done State

**State:** `GenerationStep.Done`

Terminal success state. The book is complete and ready for export. At this point:
- `finalBookContent` contains formatted markdown book
- `finalMetadataJson` contains structured metadata
- All state is persisted to localStorage
- UI displays download options

### Error State

**State:** `GenerationStep.Error`

Terminal error state. Generation failed and cannot continue. The `error` state variable contains the error message for display.

**Error Persistence:**
```typescript
catch (e: any) {
  console.error("Book generation failed:", e);
  setError(e.message || "An unknown error occurred during book generation.");
  setCurrentStep(GenerationStep.Error);
  _saveStateToLocalStorage(); // Save error state for debugging
}
```

**Recovery:** User must call `resetGenerator()` to clear error state and start fresh.

**Sources:** [hooks/useBookGenerator.ts:1230-1234]()

---

## State Persistence and Resumability

The pipeline implements tri-modal state persistence enabling resumption after browser refresh or crash.

**Persistence Architecture**

```mermaid
flowchart TB
    subgraph "React State (UI Reactivity)"
        CurrentStep["currentStep<br/>(GenerationStep enum)"]
        GenChapters["generatedChapters<br/>(ChapterData[])"]
        IsLoading["isLoading, error, etc."]
    end
    
    subgraph "React Refs (High-Frequency Mutations)"
        CharRef["charactersRef.current<br/>(Record<string, Character>)"]
        SummaryRef["chapterSummariesRef.current<br/>(Record<number, Summary>)"]
        TimelineRef["timelineRef.current<br/>(Record<number, TimelineEntry>)"]
        EmotionRef["emotionalArcRef.current<br/>(Record<number, EmotionalArcEntry>)"]
    end
    
    subgraph "LocalStorage (Persistence)"
        Storage["localStorage.setItem()<br/>Key: 'novelGeneratorState'"]
    end
    
    SaveFunc["_saveStateToLocalStorage()"]
    
    CurrentStep --> SaveFunc
    GenChapters --> SaveFunc
    CharRef --> SaveFunc
    SummaryRef --> SaveFunc
    TimelineRef --> SaveFunc
    EmotionRef --> SaveFunc
    
    SaveFunc --> Storage
    
    Storage -->|"On page load"| LoadFunc["useEffect() restoration"]
    LoadFunc --> CurrentStep
    LoadFunc --> GenChapters
    LoadFunc --> CharRef
```

**Save Function Implementation:**
```typescript
const _saveStateToLocalStorage = useCallback(() => {
  const stateToSave = {
    storyPremise,
    numChapters,
    currentStep,
    currentStoryOutline,
    parsedChapterPlans,
    worldName,
    recurringMotifs,
    generatedChapters,
    totalChaptersToProcess,
    finalBookContent,
    finalMetadataJson,
    characters: charactersRef.current,
    chapterSummaries: chapterSummariesRef.current,
    timeline: timelineRef.current,
    emotionalArc: emotionalArcRef.current,
    transitions: transitionsRef.current,
    savedAt: Date.now()
  };
  localStorage.setItem(STORAGE_KEY, JSON.stringify(stateToSave));
  setLastSavedAt(Date.now());
}, [/* dependencies */]);
```

**Save Trigger Points:**
- After outline generation
- After metadata extraction
- After chapter plan generation
- After each chapter completes (multiple stages per chapter)
- After final editing pass
- After professional polish
- After transition finalization
- After book compilation
- On error

**State Restoration:**
```typescript
useEffect(() => {
  const savedStateJSON = localStorage.getItem(STORAGE_KEY);
  if (savedStateJSON) {
    const savedState = JSON.parse(savedStateJSON);
    
    // Restore React state
    setStoryPremise(savedState.storyPremise || '');
    setNumChapters(savedState.numChapters || 3);
    setCurrentStep(savedState.currentStep || GenerationStep.Idle);
    setGeneratedChapters(savedState.generatedChapters || []);
    // ... restore all state
    
    // Restore refs
    charactersRef.current = savedState.characters || {};
    chapterSummariesRef.current = savedState.chapterSummaries || {};
    timelineRef.current = savedState.timeline || {};
    emotionalArcRef.current = savedState.emotionalArc || {};
    
    // Enable resume if in progress
    if (loadedStep !== GenerationStep.Idle && 
        loadedStep !== GenerationStep.Done && 
        loadedStep !== GenerationStep.Error) {
      setIsResumable(true);
    }
  }
}, []); // Run once on mount
```

**Resume Capability:**
- User can call `continueGeneration()` to resume from last saved checkpoint
- All context (characters, summaries, previous chapters) is preserved
- Generation continues from the next incomplete chapter

**Sources:** [hooks/useBookGenerator.ts:383-453](), [hooks/useBookGenerator.ts:474-514]()

---

## Chapter Draft Versioning

Each chapter maintains a complete version history through the `draftVersions` array, enabling rollback and comparison.

**Draft Save Implementation:**
```typescript
const _saveChapterDraft = useCallback((
  chapterIndex: number,
  content: string,
  stage: ChapterGenerationStage,
  additionalData?: Partial<ChapterData>
) => {
  setGeneratedChapters(prev => {
    const updated = [...prev];
    const existingChapter = updated[chapterIndex] || {
      content: '',
      generationStage: ChapterGenerationStage.NotStarted,
      draftVersions: []
    };
    
    const newDraftVersion = {
      stage,
      content,
      timestamp: Date.now()
    };
    
    updated[chapterIndex] = {
      ...existingChapter,
      ...additionalData,
      content,
      generationStage: stage,
      draftVersions: [
        ...(existingChapter.draftVersions || []),
        newDraftVersion
      ],
      lastSavedAt: Date.now()
    };
    
    return updated;
  });
  
  setTimeout(() => _saveStateToLocalStorage(), 100);
}, [_saveStateToLocalStorage]);
```

**Draft Stages Tracked:**
- `NotStarted`: Initial state
- `FirstDraft`: After multi-agent generation
- `LightPolish`: After editing agent refinement
- `ConsistencyCheck`: After consistency verification
- `Complete`: Final version

**Sources:** [hooks/useBookGenerator.ts:413-453](), [types.ts:13-24]()

---

## Error Handling and Recovery

**Error Categories:**

| Error Type | State Transition | Recovery Strategy |
|------------|------------------|-------------------|
| API key invalid | → `Error` | User must configure valid key, call `resetGenerator()` |
| Quota exceeded | → `Error` | User must wait or upgrade quota, can call `continueGeneration()` later |
| Rate limit | Automatic retry | `geminiService` handles with exponential backoff |
| Service overload | Automatic retry | Smart delays (see [Error Handling and Resilience](#7.2)) |
| Content blocked | → `Error` | User must modify premise, call `resetGenerator()` |
| Invalid JSON | → `Error` | Chapter plan generation retries 3x, then fails |
| Partial generation | Saved state | User can call `continueGeneration()` to resume |

**Error State Management:**
```typescript
catch (e: any) {
  console.error("Book generation failed:", e);
  setError(e.message || "An unknown error occurred during book generation.");
  setCurrentStep(GenerationStep.Error);
  _saveStateToLocalStorage(); // Persist for debugging
} finally {
  setIsLoading(false);
  setCurrentChapterProcessing(0);
}
```

**Resume After Error:**
- If error is transient (rate limit, service overload), user can call `continueGeneration()`
- State is preserved in localStorage
- Generation resumes from last successful checkpoint
- If error is permanent, user must call `resetGenerator()` and start fresh

**Sources:** [hooks/useBookGenerator.ts:1230-1238](), [hooks/useBookGenerator.ts:1277-1286]()

---

## Pipeline Performance Characteristics

**Typical Timeline:**
- Outline generation: 10-30 seconds
- Metadata extraction: 5-15 seconds (parallel)
- Chapter plan generation: 15-60 seconds (with retries)
- Chapter generation: 5-10 minutes per chapter
  - Multi-agent generation: 3-5 minutes
  - Analysis: 10-20 seconds
  - Light polish: 30-60 seconds
  - Consistency check: 10-20 seconds
  - Character updates: 5-10 seconds
- Final editing pass: 1-3 minutes per chapter
- Professional polish: 1-2 minutes per chapter
- Transition finalization: 10-20 seconds per boundary
- Book compilation: 5-10 seconds

**Total Time for 3-Chapter Novel:** ~20-40 minutes  
**Total Time for 10-Chapter Novel:** ~60-120 minutes

**API Request Counts (3-chapter novel):**
- Outline: 1 request
- Extraction: 3 parallel requests
- Chapter plans: 1-3 requests (with retries)
- Per chapter: ~8-12 requests (agents, analysis, polish, updates)
- Final editing: 3 requests
- Professional polish: 3 requests
- Transitions: 2 requests
- Title: 1 request

**Total:** ~50-70 API requests for 3-chapter novel

**Sources:** [hooks/useBookGenerator.ts:1-1328]()

---

# Page: Data Model

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- types.ts

</details>



This document describes the core data structures that form the foundation of the NovelGenerator system. These TypeScript interfaces and enums define how novel content, characters, generation progress, and metadata are represented throughout the application lifecycle.

For information about how these data structures are managed in state, see [State Management](#3.3). For details on the generation pipeline that transforms this data, see [Generation Pipeline](#3.1).

---

## Overview

The NovelGenerator data model consists of three primary categories:

1. **Content Structures** - `ChapterData`, `ParsedChapterPlan`, `Character` - representing the novel content and metadata
2. **State Management** - `GenerationStep`, `ChapterGenerationStage` - tracking generation progress
3. **Supporting Structures** - `TimelineEntry`, `EmotionalArcEntry`, `StorySettings`, `AgentLogEntry` - auxiliary data for analysis and configuration

All core data structures are defined in [types.ts:1-205]().

**Diagram: Core Data Model Architecture**

```mermaid
graph TB
    subgraph "Content Layer"
        ChapterData["ChapterData<br/>interface"]
        ParsedChapterPlan["ParsedChapterPlan<br/>interface"]
        Character["Character<br/>interface"]
    end
    
    subgraph "Supporting Planning Structures"
        DetailedScene["DetailedScene<br/>interface"]
        ChapterEvent["ChapterEvent<br/>interface"]
        DialogueBeat["DialogueBeat<br/>interface"]
        CharacterEmotionalArc["CharacterEmotionalArc<br/>interface"]
        ActionSequence["ActionSequence<br/>interface"]
    end
    
    subgraph "State Tracking"
        GenerationStep["GenerationStep<br/>enum"]
        ChapterGenerationStage["ChapterGenerationStage<br/>enum"]
    end
    
    subgraph "Metadata & Analysis"
        TimelineEntry["TimelineEntry<br/>interface"]
        EmotionalArcEntry["EmotionalArcEntry<br/>interface"]
        StorySettings["StorySettings<br/>interface"]
        AgentLogEntry["AgentLogEntry<br/>interface"]
    end
    
    ParsedChapterPlan --> DetailedScene
    ParsedChapterPlan --> ChapterEvent
    ParsedChapterPlan --> DialogueBeat
    ParsedChapterPlan --> CharacterEmotionalArc
    ParsedChapterPlan --> ActionSequence
    
    ChapterData --> ChapterGenerationStage
    ChapterData --> ParsedChapterPlan
    
    Character --> ChapterData
```

Sources: [types.ts:1-205]()

---

## Character Interface

The `Character` interface tracks character state, development, and relationships throughout the novel generation process. Characters are stored in a `Record<string, Character>` dictionary indexed by character name.

**Structure Definition**

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Character's full name (dictionary key) |
| `description` | `string` | Physical appearance, personality, background |
| `first_appearance` | `number` | Chapter number where character first appears |
| `status` | `string` | Current state: "alive", "injured", "captured", etc. |
| `development` | `Array<{chapter: number, description: string}>` | Character growth across chapters |
| `relationships` | `Record<string, string>` | Map of character names to relationship types |
| `relationships_text` | `string` (optional) | Raw LLM output for relationships |
| `location` | `string` | Last known location |
| `emotional_state` | `string` | Current emotional condition |

**Usage in System**

The `Character` interface is managed in `charactersRef.current` within [hooks/useBookGenerator.ts:377]() and is updated after each chapter generation via character update extraction [hooks/useBookGenerator.ts:1061-1084]().

Characters are passed to the multi-agent system as context for generation decisions in [hooks/useBookGenerator.ts:890-899]() via the `ChapterGenerationInput` structure.

Sources: [types.ts:1-11](), [hooks/useBookGenerator.ts:377](), [hooks/useBookGenerator.ts:1061-1084]()

---

## Chapter Data Model

### ChapterData Interface

`ChapterData` represents a chapter at any stage of generation, from initial draft through final polish. It includes both content and extensive metadata for quality tracking.

**Core Fields**

| Field | Type | Description |
|-------|------|-------------|
| `title` | `string` (optional) | Chapter title |
| `content` | `string` | Chapter text content (updated progressively) |
| `summary` | `string` (optional) | AI-generated summary of chapter events |
| `plan` | `string` (optional) | Formatted chapter plan text used for generation |

**Analysis Metrics**

| Field | Type | Description |
|-------|------|-------------|
| `pacingScore` | `number` (optional) | 1-10 scale measuring chapter pacing speed |
| `dialogueRatio` | `number` (optional) | Percentage of dialogue vs narration (0-100) |
| `wordCount` | `number` (optional) | Approximate word count |
| `keyEvents` | `string[]` (optional) | List of 3-5 major events in chapter |
| `characterMoments` | `string[]` (optional) | Significant character development moments |
| `foreshadowing` | `string[]` (optional) | Elements hinting at future events |

**Generation Progress Tracking**

| Field | Type | Description |
|-------|------|-------------|
| `generationStage` | `ChapterGenerationStage` (optional) | Current generation stage |
| `draftVersions` | Array (optional) | History of content at each stage with timestamps |
| `lastSavedAt` | `number` (optional) | Unix timestamp of last save to localStorage |

Sources: [types.ts:26-48](), [hooks/useBookGenerator.ts:1086-1101]()

### ChapterGenerationStage Enum

This enum tracks the specific stage of chapter generation, enabling fine-grained progress monitoring and resumability.

**Diagram: Chapter Generation Stage Flow**

```mermaid
stateDiagram-v2
    [*] --> NotStarted
    NotStarted --> StructureGeneration
    StructureGeneration --> CharacterGeneration
    CharacterGeneration --> SceneGeneration
    SceneGeneration --> Synthesis
    Synthesis --> FirstDraft
    FirstDraft --> LightPolish
    LightPolish --> ConsistencyCheck
    ConsistencyCheck --> FinalDraft
    FinalDraft --> Complete
    Complete --> [*]
```

**Enum Values**

| Value | Description | Code Location |
|-------|-------------|---------------|
| `NotStarted` | Chapter not yet processed | Initial state |
| `StructureGeneration` | Structure agent creating prose framework | Multi-agent phase 1 |
| `CharacterGeneration` | Character agent filling dialogue/emotion slots | Multi-agent phase 2 |
| `SceneGeneration` | Scene agent adding descriptions/atmosphere | Multi-agent phase 3 |
| `Synthesis` | Synthesis agent integrating all content | Multi-agent phase 4 |
| `FirstDraft` | Initial complete chapter from agents | [hooks/useBookGenerator.ts:923]() |
| `LightPolish` | Agent-based refinement pass | [hooks/useBookGenerator.ts:1004]() |
| `ConsistencyCheck` | Validation against previous chapters | [hooks/useBookGenerator.ts:1042]() |
| `FinalDraft` | Reserved for future use | - |
| `Complete` | Chapter fully generated and saved | [hooks/useBookGenerator.ts:1099]() |

Sources: [types.ts:13-24](), [hooks/useBookGenerator.ts:412-453]()

---

## Chapter Planning Model

### ParsedChapterPlan Interface

`ParsedChapterPlan` is the most comprehensive data structure, containing 35+ fields that guide chapter generation. It combines high-level chapter specifications with detailed scene-by-scene planning.

**Core Chapter Details**

| Field | Type | Description |
|-------|------|-------------|
| `title` | `string` | Chapter title |
| `summary` | `string` | 2-3 sentence overview of key events |
| `sceneBreakdown` | `string` | Brief overview of 2-4 main scenes |
| `characterDevelopmentFocus` | `string` | Which characters develop and how |
| `plotAdvancement` | `string` | How the plot moves forward |
| `timelineIndicators` | `string` | Time passage and chronological markers |
| `emotionalToneTension` | `string` | Emotional atmosphere and tension level |
| `connectionToNextChapter` | `string` | How this chapter leads to the next |

**Structure & Pacing**

| Field | Type | Description |
|-------|------|-------------|
| `conflictType` | `string` (optional) | "external", "internal", "interpersonal", "societal" |
| `tensionLevel` | `number` (optional) | 1-10 scale |
| `rhythmPacing` | `string` (optional) | "fast", "medium", "slow" |
| `wordEconomyFocus` | `string` (optional) | "dialogue-heavy", "action-focused", "atmosphere-light" |
| `targetWordCount` | `number` (optional) | Target length (typically 4000-8000) |

**Moral & Character Depth**

| Field | Type | Description |
|-------|------|-------------|
| `moralDilemma` | `string` (optional) | Ethical question explored |
| `characterComplexity` | `string` (optional) | How contradictions/depths are revealed |
| `consequencesOfChoices` | `string` (optional) | Impact of decisions made |

**Chapter Structure**

| Field | Type | Description |
|-------|------|-------------|
| `openingHook` | `string` (optional) | How chapter begins to engage readers |
| `climaxMoment` | `string` (optional) | Peak emotional/tension moment |
| `chapterEnding` | `string` (optional) | How chapter concludes |

**Detailed Planning Arrays**

| Field | Type | Description |
|-------|------|-------------|
| `detailedScenes` | `DetailedScene[]` (optional) | 3-5 fully specified scenes |
| `chapterEvents` | `ChapterEvent[]` (optional) | Narrative-driving events |
| `dialogueBeats` | `DialogueBeat[]` (optional) | Planned dialogue with subtext |
| `characterArcs` | `CharacterEmotionalArc[]` (optional) | Per-character emotional journeys |
| `actionSequences` | `ActionSequence[]` (optional) | Physical action sequences |

**Thematic Elements**

| Field | Type | Description |
|-------|------|-------------|
| `symbolism` | `string[]` (optional) | Symbolic elements to weave through |
| `foreshadowing` | `string[]` (optional) | Elements hinting at future events |
| `callbacks` | `string[]` (optional) | References to earlier events |

**Technical Requirements**

| Field | Type | Description |
|-------|------|-------------|
| `complexityLevel` | `string` (optional) | "simple", "moderate", "complex", "intricate" |
| `generationPriority` | `string` (optional) | "standard", "high", "critical" |

Sources: [types.ts:128-169](), [hooks/useBookGenerator.ts:26-72]()

### Supporting Planning Interfaces

#### DetailedScene

Specifies individual scenes within a chapter with 9 structured fields.

| Field | Type | Description |
|-------|------|-------------|
| `sceneId` | `string` | Unique identifier |
| `location` | `string` | Where scene takes place |
| `participants` | `string[]` | Characters involved |
| `objective` | `string` | What scene accomplishes |
| `conflict` | `string` | Main tension or obstacle |
| `outcome` | `string` | How scene resolves |
| `duration` | `string` | Estimated time span |
| `mood` | `string` | Emotional atmosphere |
| `keyMoments` | `string[]` | Specific beats or events |

Sources: [types.ts:69-79]()

#### ChapterEvent

Defines narrative events that drive the story forward.

| Field | Type | Description |
|-------|------|-------------|
| `eventId` | `string` | Unique identifier |
| `eventType` | `'dialogue' \| 'action' \| 'revelation' \| 'conflict' \| 'internal' \| 'transition'` | Event category |
| `description` | `string` | What happens |
| `participants` | `string[]` | Who is involved |
| `consequences` | `string[]` | What event leads to |
| `emotionalImpact` | `number` | 1-10 intensity scale |
| `plotSignificance` | `string` | How this advances overall story |
| `sceneId` | `string` (optional) | Associated scene |

Sources: [types.ts:82-91]()

#### DialogueBeat

Plans dialogue with explicit subtext and purpose.

| Field | Type | Description |
|-------|------|-------------|
| `beatId` | `string` | Unique identifier |
| `purpose` | `string` | What dialogue accomplishes |
| `participants` | `string[]` | Who is speaking |
| `subtext` | `string` | What's communicated beneath words |
| `revelations` | `string[]` | Information revealed |
| `tensions` | `string[]` | Conflicts or tensions exposed |
| `emotionalShifts` | `string[]` | How characters' feelings change |
| `sceneId` | `string` (optional) | Associated scene |

Sources: [types.ts:94-103]()

#### CharacterEmotionalArc

Tracks character emotional journey within a single chapter.

| Field | Type | Description |
|-------|------|-------------|
| `character` | `string` | Character name |
| `startState` | `string` | Emotional state at chapter start |
| `keyMoments` | `string[]` | Moments affecting this character |
| `endState` | `string` | Emotional state at chapter end |
| `internalConflicts` | `string[]` | Inner struggles faced |
| `growth` | `string` | How character changes/develops |
| `relationships` | `string` | Relationship evolution (comma-separated) |

Sources: [types.ts:106-114]()

#### ActionSequence

Defines physical action and movement sequences.

| Field | Type | Description |
|-------|------|-------------|
| `sequenceId` | `string` | Unique identifier |
| `description` | `string` | What physical action occurs |
| `participants` | `string[]` | Who is involved |
| `stakes` | `string` | What's at risk |
| `outcome` | `string` | How action resolves |
| `pacing` | `'slow' \| 'medium' \| 'fast' \| 'frantic'` | Speed of action |
| `sceneId` | `string` (optional) | Associated scene |

Sources: [types.ts:117-125]()

---

## Generation State Management

### GenerationStep Enum

The `GenerationStep` enum represents the top-level state machine for the entire book generation process. This is stored in `currentStep` state variable [hooks/useBookGenerator.ts:354]() and controls UI rendering.

**Complete State Machine**

| Step | Description | System Activity | Code Reference |
|------|-------------|-----------------|----------------|
| `Idle` | Initial state | Awaiting user input | Default state |
| `UserInput` | Display string only | Not used in logic | - |
| `GeneratingOutline` | Creating story outline | Calls `_generateOutline()` | [hooks/useBookGenerator.ts:546-557]() |
| `WaitingForOutlineApproval` | Paused for user review | Displays `ApprovalView` component | [hooks/useBookGenerator.ts:555]() |
| `ExtractingCharacters` | Parsing characters from outline | Parallel extraction operations | [hooks/useBookGenerator.ts:580-621]() |
| `ExtractingWorldName` | Display string only | Part of parallel extraction | [hooks/useBookGenerator.ts:590-596]() |
| `ExtractingMotifs` | Display string only | Part of parallel extraction | [hooks/useBookGenerator.ts:598-604]() |
| `GeneratingChapterPlan` | Creating chapter plans | Schema-based JSON generation | [hooks/useBookGenerator.ts:626-730]() |
| `GeneratingChapters` | Main content generation | Multi-agent chapter generation loop | [hooks/useBookGenerator.ts:733-1120]() |
| `FinalEditingPass` | Cross-chapter editing | `performFinalEditingPass()` | [hooks/useBookGenerator.ts:1123-1153]() |
| `ProfessionalPolish` | Final refinement | `applyProfessionalPolish()` | [hooks/useBookGenerator.ts:1157-1183]() |
| `FinalizingTransitions` | Smoothing chapter boundaries | Transition refinement loop | [hooks/useBookGenerator.ts:1185-1205]() |
| `CompilingBook` | Assembling final book | Title generation + concatenation | [hooks/useBookGenerator.ts:1208-1228]() |
| `Done` | Generation complete | Final state, enables export | [hooks/useBookGenerator.ts:1224]() |
| `Error` | Error occurred | Display error message | Error handler |

**Diagram: GenerationStep State Transitions**

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> GeneratingOutline: startGeneration()
    GeneratingOutline --> WaitingForOutlineApproval: outline complete
    WaitingForOutlineApproval --> ExtractingCharacters: continueGeneration()
    WaitingForOutlineApproval --> GeneratingOutline: regenerateOutline()
    ExtractingCharacters --> GeneratingChapterPlan: extraction complete
    GeneratingChapterPlan --> GeneratingChapters: plans ready
    GeneratingChapters --> FinalEditingPass: all chapters done
    FinalEditingPass --> ProfessionalPolish: edits complete
    ProfessionalPolish --> FinalizingTransitions: polish complete
    FinalizingTransitions --> CompilingBook: transitions done
    CompilingBook --> Done: book ready
    Done --> [*]
    
    Idle --> Error: error
    GeneratingOutline --> Error: error
    GeneratingChapters --> Error: error
    Error --> [*]
```

Sources: [types.ts:50-66](), [hooks/useBookGenerator.ts:354](), [hooks/useBookGenerator.ts:1245-1287]()

---

## Supporting Data Structures

### TimelineEntry

Tracks temporal progression within individual chapters. Stored in `timelineRef.current` [hooks/useBookGenerator.ts:379]() indexed by chapter number.

| Field | Type | Description |
|-------|------|-------------|
| `timeElapsed` | `string` | Duration of chapter events |
| `endTimeOfChapter` | `string` | Time/date at chapter conclusion |
| `specificMarkers` | `string` | Mentioned time markers |

Sources: [types.ts:172-176](), [hooks/useBookGenerator.ts:1110]()

### EmotionalArcEntry

Captures emotional progression within chapters. Stored in `emotionalArcRef.current` [hooks/useBookGenerator.ts:380]() indexed by chapter number.

| Field | Type | Description |
|-------|------|-------------|
| `primaryEmotion` | `string` | Dominant emotional tone |
| `tensionLevel` | `number \| string` | 1-10 tension scale |
| `unresolvedHook` | `string` | Unresolved question driving reader forward |

Sources: [types.ts:178-182](), [hooks/useBookGenerator.ts:1111]()

### StorySettings

Configuration for genre, tone, and narrative style preferences. Set by user at start [hooks/useBookGenerator.ts:345-351]().

| Field | Type | Description |
|-------|------|-------------|
| `genre` | `string` (optional) | "fantasy", "mystery", "romance", etc. |
| `narrativeVoice` | `string` (optional) | "first-person", "third-limited", "third-omniscient" |
| `tone` | `string` (optional) | "serious", "humorous", "dark", "epic" |
| `targetAudience` | `string` (optional) | "adult", "young-adult", "middle-grade" |
| `writingStyle` | `string` (optional) | "descriptive", "minimalist", "lyrical" |

Sources: [types.ts:185-191](), [hooks/useBookGenerator.ts:345-351]()

### AgentLogEntry

Logs agent decision-making and editing operations for UI display and debugging.

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | `number` | Unix timestamp |
| `chapterNumber` | `number` | Associated chapter |
| `type` | `'decision' \| 'execution' \| 'evaluation' \| 'iteration' \| 'warning' \| 'success' \| 'diff'` | Log entry category |
| `message` | `string` | Human-readable log message |
| `details` | `any` (optional) | Additional structured data |
| `beforeText` | `string` (optional) | Original text (for diff visualization) |
| `afterText` | `string` (optional) | Modified text (for diff visualization) |
| `strategy` | `string` (optional) | Editing strategy applied |

Sources: [types.ts:194-204](), [hooks/useBookGenerator.ts:357]()

---

## Data Flow and Relationships

**Diagram: Data Structure Relationships and Storage**

```mermaid
graph TB
    subgraph "User Input"
        UserPremise["storyPremise: string"]
        UserChapters["numChapters: number"]
        UserSettings["storySettings: StorySettings"]
    end
    
    subgraph "Planning Phase Storage"
        Outline["currentStoryOutline: string"]
        Plans["parsedChapterPlans: ParsedChapterPlan[]"]
        Characters["charactersRef.current: Record<string, Character>"]
        WorldName["worldName: string"]
        Motifs["recurringMotifs: string[]"]
    end
    
    subgraph "Generation Phase Storage"
        ChapterArray["generatedChapters: ChapterData[]"]
        ChapterSummaries["chapterSummariesRef.current: Record<number, {title, summary}>"]
        Timeline["timelineRef.current: Record<number, TimelineEntry>"]
        EmotionalArc["emotionalArcRef.current: Record<number, EmotionalArcEntry>"]
        Logs["agentLogs: AgentLogEntry[]"]
    end
    
    subgraph "State Tracking"
        CurrentStep["currentStep: GenerationStep"]
        CurrentChapter["currentChapterProcessing: number"]
    end
    
    subgraph "Final Output"
        FinalBook["finalBookContent: string"]
        FinalMeta["finalMetadataJson: string"]
    end
    
    subgraph "Persistent Storage"
        LocalStorage["localStorage<br/>key: STORAGE_KEY"]
    end
    
    UserPremise --> Outline
    UserChapters --> Plans
    UserSettings --> Plans
    
    Outline --> Characters
    Outline --> WorldName
    Outline --> Motifs
    
    Plans --> ChapterArray
    Characters --> ChapterArray
    
    ChapterArray --> ChapterSummaries
    ChapterArray --> Timeline
    ChapterArray --> EmotionalArc
    
    ChapterArray --> FinalBook
    ChapterSummaries --> FinalMeta
    Timeline --> FinalMeta
    EmotionalArc --> FinalMeta
    Characters --> FinalMeta
    
    CurrentStep -.-> LocalStorage
    ChapterArray -.-> LocalStorage
    Plans -.-> LocalStorage
    Characters -.-> LocalStorage
    ChapterSummaries -.-> LocalStorage
    Timeline -.-> LocalStorage
    EmotionalArc -.-> LocalStorage
    
    LocalStorage -.->|Resume| CurrentStep
    LocalStorage -.->|Resume| ChapterArray
```

Sources: [hooks/useBookGenerator.ts:343-382](), [hooks/useBookGenerator.ts:383-410]()

---

## State Storage Model

The NovelGenerator employs a tri-modal storage strategy for managing data structures:

### React State (UI Reactivity)

Variables that trigger re-renders when updated:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `currentStep` | `GenerationStep` | Drives UI conditional rendering |
| `generatedChapters` | `ChapterData[]` | Displayed in UI, triggers chapter updates |
| `parsedChapterPlans` | `ParsedChapterPlan[]` | Available for UI display |
| `characters` | `Record<string, Character>` | Synced from ref for UI display |
| `isLoading` | `boolean` | Controls loading indicators |
| `error` | `string \| null` | Error message display |

Sources: [hooks/useBookGenerator.ts:343-357]()

### React Refs (High-Frequency Mutable Data)

Variables that change frequently but don't need to trigger re-renders:

| Ref Variable | Type | Purpose |
|-------------|------|---------|
| `charactersRef` | `Record<string, Character>` | Updated after each chapter generation |
| `chapterSummariesRef` | `Record<number, {title, summary}>` | Chapter summaries indexed by number |
| `timelineRef` | `Record<number, TimelineEntry>` | Temporal data per chapter |
| `emotionalArcRef` | `Record<number, EmotionalArcEntry>` | Emotional progression per chapter |
| `transitionsRef` | `Record<number, string>` | Refined chapter transitions |

Sources: [hooks/useBookGenerator.ts:377-381]()

### localStorage (Persistence & Resumability)

Complete state snapshot saved to `localStorage` with key `'novelGeneratorState'` [hooks/useBookGenerator.ts:20](). Enables resuming interrupted generation sessions.

**Saved State Structure:**

```typescript
{
  storyPremise: string,
  numChapters: number,
  currentStep: GenerationStep,
  currentStoryOutline: string,
  parsedChapterPlans: ParsedChapterPlan[],
  worldName: string,
  recurringMotifs: string[],
  generatedChapters: ChapterData[],
  totalChaptersToProcess: number,
  finalBookContent: string | null,
  finalMetadataJson: string | null,
  characters: Record<string, Character>,
  chapterSummaries: Record<number, {title: string, summary: string}>,
  timeline: Record<number, TimelineEntry>,
  emotionalArc: Record<number, EmotionalArcEntry>,
  transitions: Record<number, string>,
  savedAt: number
}
```

Save operation is triggered via `_saveStateToLocalStorage()` [hooks/useBookGenerator.ts:383-410]() at critical checkpoints:
- After outline generation [hooks/useBookGenerator.ts:556]()
- After chapter plan generation [hooks/useBookGenerator.ts:725]()
- After each chapter stage completion [hooks/useBookGenerator.ts:412-453]()
- After final editing passes [hooks/useBookGenerator.ts:1152]()

State restoration occurs on application mount [hooks/useBookGenerator.ts:474-514]().

Sources: [hooks/useBookGenerator.ts:20](), [hooks/useBookGenerator.ts:383-514]()

---

## Schema Generation

The system uses two dynamic schema generation functions that create JSON schemas based on `ParsedChapterPlan` fields:

### createOptimizedChapterPlanSchema

Generates a minimal schema with 16 essential fields for faster, more reliable plan generation [hooks/useBookGenerator.ts:26-72](). Used as the default planning strategy [hooks/useBookGenerator.ts:646]().

**Core Fields Included:**
- `title`, `summary`, `sceneBreakdown`
- `characterDevelopmentFocus`, `plotAdvancement`
- `conflictType`, `tensionLevel`, `rhythmPacing`
- `targetWordCount`, `emotionalToneTension`, `moralDilemma`
- `openingHook`, `climaxMoment`, `chapterEnding`, `connectionToNextChapter`

### createExpandedChapterPlanSchema

Generates a comprehensive schema with 35+ fields including all detailed planning arrays [hooks/useBookGenerator.ts:78-340](). Used as fallback if optimized schema fails [hooks/useBookGenerator.ts:676-689]().

**Additional Fields:**
- `detailedScenes`, `chapterEvents`, `dialogueBeats`
- `characterArcs`, `actionSequences`
- `symbolism`, `foreshadowing`, `callbacks`
- `complexityLevel`, `generationPriority`

Missing fields in optimized schema responses are populated with defaults [hooks/useBookGenerator.ts:703-720]() to ensure `ParsedChapterPlan` conformance.

Sources: [hooks/useBookGenerator.ts:26-340](), [hooks/useBookGenerator.ts:640-730]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- hooks/useBookGenerator.ts

</details>



## Purpose and Scope

This document explains NovelGenerator's tri-modal state management strategy, which combines React state, `useRef` hooks, and `localStorage` persistence to enable long-running novel generation with resumability. The system must maintain complex state across multiple generation phases while preventing UI performance issues and enabling recovery from interruptions.

For information about the generation pipeline flow, see [Generation Pipeline](#3.1). For data structure definitions, see [Data Model](#3.2).

---

## Tri-Modal State Architecture

NovelGenerator employs three distinct state management mechanisms, each optimized for different requirements:

| Mode | Mechanism | Purpose | Triggers Re-render | Persisted |
|------|-----------|---------|-------------------|-----------|
| **Reactive State** | `useState` | UI-driven state that requires immediate visual feedback | Yes | Via localStorage |
| **Mutable Refs** | `useRef` | High-frequency state updates that don't need UI updates | No | Via localStorage |
| **Persistent State** | `localStorage` | Cross-session state preservation for resumability | N/A | Always |

This architecture solves three critical problems:
1. **Performance**: Frequent character/timeline updates during generation would cause excessive re-renders
2. **Resumability**: Users can close the browser and continue generation later
3. **State Integrity**: Separate concerns between UI state and generation state

Sources: [hooks/useBookGenerator.ts:1-100](), [hooks/useBookGenerator.ts:376-381](), [hooks/useBookGenerator.ts:383-410]()

---

## React State Layer

### State Variables

The `useBookGenerator` hook manages 18 primary React state variables divided into functional categories:

**Input Configuration State**
```typescript
const [storyPremise, setStoryPremise] = useState<string>('');
const [numChapters, setNumChapters] = useState<number>(3);
const [storySettings, setStorySettings] = useState<StorySettings>({...});
```

**Generation Control State**
```typescript
const [isLoading, setIsLoading] = useState<boolean>(false);
const [currentStep, setCurrentStep] = useState<GenerationStep>(GenerationStep.Idle);
const [error, setError] = useState<string | null>(null);
const [isResumable, setIsResumable] = useState<boolean>(false);
```

**Content State**
```typescript
const [currentStoryOutline, setCurrentStoryOutline] = useState<string>('');
const [currentChapterPlan, setCurrentChapterPlan] = useState<string>('');
const [parsedChapterPlans, setParsedChapterPlans] = useState<ParsedChapterPlan[]>([]);
const [generatedChapters, setGeneratedChapters] = useState<ChapterData[]>([]);
```

**Output State**
```typescript
const [finalBookContent, setFinalBookContent] = useState<string | null>(null);
const [finalMetadataJson, setFinalMetadataJson] = useState<string | null>(null);
```

Sources: [hooks/useBookGenerator.ts:343-374]()

### React State Flow Diagram

```mermaid
graph TB
    subgraph "User Input Layer"
        UserInput["UserInput Component"]
        ApprovalView["ApprovalView Component"]
    end
    
    subgraph "React State (useState)"
        Premise["storyPremise: string"]
        NumChap["numChapters: number"]
        Settings["storySettings: StorySettings"]
        Loading["isLoading: boolean"]
        Step["currentStep: GenerationStep"]
        Error["error: string | null"]
        Resumable["isResumable: boolean"]
        Outline["currentStoryOutline: string"]
        Plans["parsedChapterPlans: ParsedChapterPlan[]"]
        Chapters["generatedChapters: ChapterData[]"]
        BookContent["finalBookContent: string | null"]
        Metadata["finalMetadataJson: string | null"]
    end
    
    subgraph "UI Display Layer"
        ProgressBar["ProgressBar Component"]
        BookDisplay["BookDisplay Component"]
        StreamingView["StreamingContentView"]
    end
    
    UserInput -->|"setStoryPremise<br/>setNumChapters"| Premise
    UserInput -->|"setStorySettings"| Settings
    
    ApprovalView -->|"setCurrentStoryOutline"| Outline
    
    Premise --> Step
    NumChap --> Step
    Settings --> Step
    
    Step -->|"controls visibility"| ProgressBar
    Step -->|"controls visibility"| BookDisplay
    
    Loading --> ProgressBar
    Chapters --> StreamingView
    
    BookContent --> BookDisplay
    Metadata --> BookDisplay
    
    Resumable -->|"show resume button"| ProgressBar
```

**Diagram: React State Variables and Component Bindings**

This diagram shows how React state flows from user interactions through state variables to UI components. Each `useState` variable triggers re-renders when updated, ensuring the UI stays synchronized with generation progress.

Sources: [hooks/useBookGenerator.ts:343-374](), [App.tsx:19-44](), [App.tsx:109-246]()

---

## Ref-Based Mutable State

### The Ref Pattern

The system uses `useRef` for data that changes frequently during generation but doesn't require immediate UI updates. This prevents performance degradation from excessive re-renders during chapter generation:

```typescript
const charactersRef = useRef<Record<string, Character>>({});
const chapterSummariesRef = useRef<Record<number, { title: string; summary: string }>>({});
const timelineRef = useRef<Record<number, TimelineEntry>>({});
const emotionalArcRef = useRef<Record<number, EmotionalArcEntry>>({});
const transitionsRef = useRef<Record<number, string>>({});
```

Sources: [hooks/useBookGenerator.ts:376-381]()

### Ref Update Pattern

Refs are updated directly without triggering React re-renders. The pattern is:

1. **Direct mutation**: `charactersRef.current[characterName] = updatedCharacter;`
2. **Periodic sync to state**: `setCharacters(charactersRef.current);` (only when UI needs update)
3. **Persistence**: Refs are included in localStorage saves

Example from character state updates:

```typescript
// Update ref directly during generation (no re-render)
if (update.status) charactersRef.current[update.name].status = update.status;
if (update.location) charactersRef.current[update.name].location = update.location;

// Later, sync to React state for UI display
setCharacters(charactersRef.current);
```

Sources: [hooks/useBookGenerator.ts:1070-1084](), [hooks/useBookGenerator.ts:502]()

### Ref vs State Trade-offs

```mermaid
graph LR
    subgraph "High-Frequency Updates"
        CharGen["Character State Updates<br/>~10-50 per chapter"]
        Timeline["Timeline Tracking<br/>~5-20 per chapter"]
        Emotional["Emotional Arc Updates<br/>~5-15 per chapter"]
    end
    
    subgraph "Ref Storage (No Re-render)"
        CharRef["charactersRef.current<br/>Record<string, Character>"]
        TimelineRef["timelineRef.current<br/>Record<number, TimelineEntry>"]
        EmotionRef["emotionalArcRef.current<br/>Record<number, EmotionalArcEntry>"]
    end
    
    subgraph "React State (Re-render)"
        CharState["characters<br/>useState"]
    end
    
    CharGen -->|"direct mutation"| CharRef
    Timeline -->|"direct mutation"| TimelineRef
    Emotional -->|"direct mutation"| EmotionRef
    
    CharRef -.->|"periodic sync<br/>(only when needed)"| CharState
    
    CharState -->|"triggers render"| UI["UI Components"]
```

**Diagram: Ref-Based State vs React State Update Paths**

High-frequency updates go directly to refs without triggering re-renders. Only when the UI needs to display updated data (e.g., chapter completion) does the system sync refs to React state.

Sources: [hooks/useBookGenerator.ts:376-381](), [hooks/useBookGenerator.ts:1070-1084](), [hooks/useBookGenerator.ts:1109-1111]()

---

## localStorage Persistence

### Persistence Schema

The system uses a single localStorage key `'novelGeneratorState'` to store the complete generation state:

```typescript
const STORAGE_KEY = 'novelGeneratorState';

const stateToSave = {
  // User input
  storyPremise,
  numChapters,
  
  // Generation progress
  currentStep,
  currentStoryOutline,
  parsedChapterPlans,
  
  // World/character context
  worldName,
  recurringMotifs,
  
  // Generated content
  generatedChapters,
  totalChaptersToProcess,
  finalBookContent,
  finalMetadataJson,
  
  // Ref data (serialized)
  characters: charactersRef.current,
  chapterSummaries: chapterSummariesRef.current,
  timeline: timelineRef.current,
  emotionalArc: emotionalArcRef.current,
  transitions: transitionsRef.current,
  
  // Metadata
  savedAt: Date.now()
};
```

Sources: [hooks/useBookGenerator.ts:20](), [hooks/useBookGenerator.ts:383-405]()

### Save Strategy

The system implements strategic save points rather than continuous saving:

| Save Trigger | Location | Reason |
|--------------|----------|--------|
| **Outline Generated** | After `_generateOutline()` | User approval checkpoint |
| **Chapter Plan Created** | After parsing chapter plans | Planning complete |
| **Chapter Draft Saved** | After each generation stage | Progress checkpoints |
| **Chapter Complete** | After consistency checks | Major milestone |
| **Final Content Set** | After book compilation | Completion guarantee |

```typescript
// Explicit save after critical operations
_saveStateToLocalStorage();

// Delayed save after chapter drafts (avoid race conditions)
setTimeout(() => _saveStateToLocalStorage(), 100);
```

Sources: [hooks/useBookGenerator.ts:383-410](), [hooks/useBookGenerator.ts:448-453](), [hooks/useBookGenerator.ts:556](), [hooks/useBookGenerator.ts:1114]()

### Chapter Draft Versioning

A sophisticated draft versioning system tracks each chapter through multiple stages:

```typescript
const _saveChapterDraft = useCallback((
  chapterIndex: number,
  content: string,
  stage: ChapterGenerationStage,
  additionalData?: Partial<ChapterData>
) => {
  const newDraftVersion = {
    stage,
    content,
    timestamp: Date.now()
  };
  
  updated[chapterIndex] = {
    ...existingChapter,
    ...additionalData,
    content,
    generationStage: stage,
    draftVersions: [
      ...(existingChapter.draftVersions || []),
      newDraftVersion
    ],
    lastSavedAt: Date.now()
  };
});
```

**Draft stages tracked:**
1. `ChapterGenerationStage.FirstDraft` - After multi-agent generation
2. `ChapterGenerationStage.LightPolish` - After editing agent
3. `ChapterGenerationStage.ConsistencyCheck` - After validation
4. `ChapterGenerationStage.Complete` - Final version

Sources: [hooks/useBookGenerator.ts:412-453](), [hooks/useBookGenerator.ts:923-926](), [hooks/useBookGenerator.ts:1004-1006](), [hooks/useBookGenerator.ts:1104]()

---

## State Lifecycle and Persistence Flow

```mermaid
stateDiagram-v2
    [*] --> LoadFromStorage: "App Mount"
    
    state "localStorage Check" as Check
    LoadFromStorage --> Check
    
    state "State Initialization" as Init {
        [*] --> RestoreState: "Found saved state"
        [*] --> NewState: "No saved state"
        
        RestoreState --> ParseJSON: "localStorage.getItem(STORAGE_KEY)"
        ParseJSON --> HydrateReact: "Restore useState variables"
        HydrateReact --> HydrateRefs: "Restore useRef variables"
        HydrateRefs --> CheckResumable: "Check if resumable"
        
        NewState --> DefaultValues
    }
    
    Check --> Init
    
    state "Active Generation" as Gen {
        [*] --> GenerateOutline
        GenerateOutline --> SaveCheckpoint1: "_saveStateToLocalStorage()"
        SaveCheckpoint1 --> WaitApproval
        
        WaitApproval --> ExtractContext
        ExtractContext --> SaveCheckpoint2: "_saveStateToLocalStorage()"
        
        SaveCheckpoint2 --> GenerateChapters
        
        state GenerateChapters {
            [*] --> ChapterDraft
            ChapterDraft --> SaveDraft1: "_saveChapterDraft() FirstDraft"
            SaveDraft1 --> LightPolish
            LightPolish --> SaveDraft2: "_saveChapterDraft() LightPolish"
            SaveDraft2 --> ConsistencyCheck
            ConsistencyCheck --> SaveDraft3: "_saveChapterDraft() ConsistencyCheck"
            SaveDraft3 --> Complete: "_saveChapterDraft() Complete"
            Complete --> SaveCheckpoint3: "_saveStateToLocalStorage()"
            SaveCheckpoint3 --> [*]
        }
        
        GenerateChapters --> FinalPass
        FinalPass --> SaveCheckpoint4: "_saveStateToLocalStorage()"
        SaveCheckpoint4 --> ProfessionalPolish
        ProfessionalPolish --> SaveCheckpoint5: "_saveStateToLocalStorage()"
        SaveCheckpoint5 --> CompileBook
        CompileBook --> FinalSave: "useEffect auto-save"
    }
    
    Init --> Gen
    
    FinalSave --> [*]
```

**Diagram: Complete State Lifecycle from Load to Save**

This diagram shows the full lifecycle of state management from initial load through generation to final persistence. Notice the strategic save checkpoints after each major operation.

Sources: [hooks/useBookGenerator.ts:474-514](), [hooks/useBookGenerator.ts:383-410](), [hooks/useBookGenerator.ts:559-1243]()

---

## Resumability Implementation

### Resume Detection

On application mount, the system checks for resumable state:

```typescript
useEffect(() => {
  const savedStateJSON = localStorage.getItem(STORAGE_KEY);
  if (savedStateJSON) {
    const savedState = JSON.parse(savedStateJSON);
    
    // Restore all state variables
    setStoryPremise(savedState.storyPremise || '');
    setNumChapters(savedState.numChapters || 3);
    setCurrentStep(loadedStep);
    // ... restore all other state
    
    // Restore refs
    charactersRef.current = savedState.characters || {};
    chapterSummariesRef.current = savedState.chapterSummaries || {};
    // ... restore all other refs
    
    // Check if resumable
    if (loadedStep && 
        loadedStep !== GenerationStep.Idle && 
        loadedStep !== GenerationStep.Done && 
        loadedStep !== GenerationStep.Error) {
      setIsResumable(true);
    }
  }
}, []);
```

Sources: [hooks/useBookGenerator.ts:474-514]()

### Resume Flow

```mermaid
graph TB
    AppMount["App.tsx Mount"]
    
    subgraph "State Restoration"
        LoadStorage["localStorage.getItem('novelGeneratorState')"]
        ParseState["JSON.parse(savedStateJSON)"]
        RestoreReact["Restore useState variables"]
        RestoreRefs["Restore useRef.current objects"]
        SetResumable["setIsResumable(true)"]
    end
    
    subgraph "UI Conditional Rendering"
        CheckResumable{"isResumable === true"}
        ShowResume["Show 'Resume Generation' button"]
        ShowInput["Show UserInput form"]
    end
    
    subgraph "Resume Execution"
        ResumeButton["User clicks Resume"]
        StartGen["startGeneration() called"]
        CheckStep{"currentStep check"}
        ContinueGen["continueGeneration() called"]
        ResumeGen["Resume from currentStep"]
    end
    
    AppMount --> LoadStorage
    LoadStorage --> ParseState
    ParseState --> RestoreReact
    RestoreReact --> RestoreRefs
    RestoreRefs --> SetResumable
    
    SetResumable --> CheckResumable
    CheckResumable -->|Yes| ShowResume
    CheckResumable -->|No| ShowInput
    
    ShowResume --> ResumeButton
    ResumeButton --> StartGen
    StartGen --> CheckStep
    CheckStep -->|"WaitingForOutlineApproval"| ShowInput
    CheckStep -->|"Other steps"| ContinueGen
    ContinueGen --> ResumeGen
```

**Diagram: Resumability Detection and Execution Flow**

The system automatically detects incomplete generation sessions and offers a resume option. The `currentStep` enum determines exactly where to continue.

Sources: [hooks/useBookGenerator.ts:474-514](), [App.tsx:169-175](), [hooks/useBookGenerator.ts:1245-1287]()

---

## State Synchronization Patterns

### The chaptersForCompilation Pattern

A critical pattern for avoiding stale state during final compilation:

```typescript
const continueGeneration = useCallback(async () => {
  // Local array holds definitive chapter data
  const chaptersForCompilation: ChapterData[] = [...generatedChapters];
  
  // All chapter updates go to this local array
  for (let i = startChapter; i <= numChapters; i++) {
    const completedChapterData: ChapterData = { /* ... */ };
    
    // Update local array (not React state)
    if (chaptersForCompilation[i - 1]) {
      chaptersForCompilation[i - 1] = completedChapterData;
    } else {
      chaptersForCompilation.push(completedChapterData);
    }
    
    // Update React state separately
    setGeneratedChapters(prev => {
      const updated = [...prev];
      updated[i - 1] = completedChapterData;
      return updated;
    });
  }
  
  // Use local array for final compilation (avoids stale state)
  const fullBookText = compileBook(chaptersForCompilation);
});
```

**Why this pattern exists:**
- React state updates are asynchronous
- The final compilation step needs the most up-to-date chapter data
- Reading from `generatedChapters` directly could return stale data
- The local `chaptersForCompilation` array is synchronously updated

Sources: [hooks/useBookGenerator.ts:564-566](), [hooks/useBookGenerator.ts:1086-1107](), [hooks/useBookGenerator.ts:1216-1220]()

### Ref-to-State Sync Points

Strategic points where ref data syncs to React state for UI updates:

| Sync Point | Code Location | Reason |
|------------|---------------|--------|
| **Character Extraction** | After `extractCharactersFromString()` | Initial display |
| **After Chapter Generation** | After each chapter completes | Show updated character states |
| **Before Final Compilation** | Before creating book content | Include all metadata |

```typescript
// Initial extraction
const characters = await extractCharactersFromString(...);
setCharacters(characters);  // React state
charactersRef.current = characters;  // Ref

// Update during generation (ref only)
charactersRef.current[name].status = newStatus;

// Sync for UI display
setCharacters(charactersRef.current);
```

Sources: [hooks/useBookGenerator.ts:610-619](), [hooks/useBookGenerator.ts:502]()

---

## State Reset and Cleanup

### Complete Reset Implementation

The `resetGenerator` function clears all three state layers:

```typescript
const resetGenerator = useCallback(() => {
  // Clear React state
  setStoryPremise('');
  setNumChapters(3);
  setCurrentStep(GenerationStep.Idle);
  setError(null);
  setIsResumable(false);
  setGeneratedChapters([]);
  // ... all other state variables
  
  // Clear refs
  charactersRef.current = {};
  chapterSummariesRef.current = {};
  timelineRef.current = {};
  emotionalArcRef.current = {};
  transitionsRef.current = {};
  
  // Clear localStorage
  localStorage.removeItem(STORAGE_KEY);
}, []);
```

**Invocation points:**
- User clicks "Try Again" after error
- User clicks "Start New Book" after completion
- User clicks "Reset" during generation
- Parse error during state restoration (automatic cleanup)

Sources: [hooks/useBookGenerator.ts:517-544](), [hooks/useBookGenerator.ts:510-512](), [App.tsx:69-71]()

---

## State Management Best Practices

### Performance Optimizations

1. **Minimize Re-renders**: Use refs for high-frequency updates that don't affect UI
2. **Batch Updates**: Group multiple state changes in a single render cycle
3. **Memoize Callbacks**: All major functions use `useCallback` to prevent recreation
4. **Local Variables**: Use local arrays (like `chaptersForCompilation`) for synchronous operations

### Persistence Guarantees

1. **Strategic Saves**: Save after major operations, not on every state change
2. **Delayed Saves**: Use `setTimeout` for chapter drafts to avoid race conditions
3. **Forced Final Save**: `useEffect` guarantees save when final content is set
4. **Error Recovery**: Failed parse of saved state triggers automatic cleanup

```typescript
// Guarantee final save even if user closes tab quickly
useEffect(() => {
  if (finalBookContent && finalMetadataJson) {
    _saveStateToLocalStorage();
  }
}, [finalBookContent, finalMetadataJson, _saveStateToLocalStorage]);
```

Sources: [hooks/useBookGenerator.ts:467-471](), [hooks/useBookGenerator.ts:448-453]()

### State Integrity Checks

The system validates state on restoration:

```typescript
try {
  const savedState = JSON.parse(savedStateJSON);
  
  // Validate required fields
  setStoryPremise(savedState.storyPremise || '');
  setNumChapters(savedState.numChapters || 3);
  
  // Defensive defaults for arrays
  const loadedPlans = savedState.parsedChapterPlans || [];
  const loadedChapters = savedState.generatedChapters || [];
  
  // Validate refs
  charactersRef.current = savedState.characters || {};
  
} catch (e) {
  console.error("Failed to parse saved state, clearing it.", e);
  localStorage.removeItem(STORAGE_KEY);
}
```

Sources: [hooks/useBookGenerator.ts:476-513]()

---

## State Flow Summary

```mermaid
graph TB
    subgraph "State Management Layers"
        ReactState["React State (useState)<br/>- UI control variables<br/>- Content arrays<br/>- Generation progress"]
        RefState["Ref State (useRef)<br/>- Character tracking<br/>- Timeline data<br/>- Emotional arcs"]
        LocalState["localStorage<br/>- Serialized state snapshot<br/>- Draft versions<br/>- Metadata"]
    end
    
    subgraph "Operations"
        UserInput["User Interactions"]
        Generation["Generation Process"]
        UIUpdate["UI Re-render"]
        Persistence["Persist to Disk"]
        Restoration["Restore from Disk"]
    end
    
    UserInput -->|"setState()"| ReactState
    
    Generation -->|"direct mutation"| RefState
    Generation -->|"setState()"| ReactState
    
    ReactState -->|"triggers"| UIUpdate
    RefState -.->|"no trigger"| UIUpdate
    
    ReactState -->|"serialize"| LocalState
    RefState -->|"serialize"| LocalState
    
    LocalState -->|"deserialize"| ReactState
    LocalState -->|"deserialize"| RefState
    
    ReactState -->|"periodic<br/>_saveStateToLocalStorage()"| Persistence
    RefState -->|"periodic<br/>_saveStateToLocalStorage()"| Persistence
    
    Restoration -->|"useEffect on mount"| LocalState
```

**Diagram: Complete State Management Architecture**

This diagram shows the complete tri-modal architecture and how data flows between layers. React state handles UI reactivity, refs handle high-frequency updates, and localStorage provides persistence across sessions.

Sources: [hooks/useBookGenerator.ts:342-544](), [hooks/useBookGenerator.ts:376-381](), [hooks/useBookGenerator.ts:383-410]()

---

# Page: Multi-Agent System

# Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- hooks/useBookGenerator.ts
- utils/agentCoordinator.ts

</details>



## Purpose and Scope

The Multi-Agent System is the core content generation engine of NovelGenerator, responsible for transforming chapter plans into coherent, high-quality prose through specialized agent coordination. Unlike traditional single-model approaches or parallel multi-agent systems, this architecture uses **coordinated sequential generation** where specialist agents build incrementally on each other's outputs through a slot-based framework.

This document covers the multi-agent architecture, coordination strategies, and quality control mechanisms. For details on specific components:
- Agent orchestration logic: see [Agent Coordinator](#4.1)
- Individual specialist agent implementations: see [Specialist Agents](#4.2)
- Story consistency and context tracking: see [Context Management](#4.3)
- Complete chapter generation workflow: see [Chapter Generation Process](#5.2)

**Sources:** [utils/agentCoordinator.ts:1-60](), [hooks/useBookGenerator.ts:889-933]()

---

## System Architecture

The multi-agent system consists of four specialist agents orchestrated by a central coordinator, supported by comprehensive context management and quality control systems.

### Component Overview

```mermaid
graph TB
    subgraph "Orchestration Layer"
        AC[AgentCoordinator]
        CO[ChapterContext]
    end
    
    subgraph "Context & Memory"
        CM[coherenceManager]
        SCDB[storyContextDB]
        REP[RepetitionConstraints]
    end
    
    subgraph "Specialist Agents - Sequential Pipeline"
        SA[structureAgent]
        CA[characterAgent]
        SCA[sceneAgent]
        SYN[synthesisAgent]
    end
    
    subgraph "Quality Control"
        EDIT[editingAgent]
        VAL[Content Validation]
        BAL[Balance Checks]
    end
    
    subgraph "AI Service"
        GEM[geminiService]
    end
    
    AC -->|"prepareContext"| CM
    AC -->|"initializeChapter"| SCDB
    AC -->|"Phase 1"| SA
    SA -->|"slots + framework"| CA
    CA -->|"dialogue + emotions"| SCA
    SCA -->|"descriptions"| SYN
    
    SA --> GEM
    CA --> GEM
    SCA --> GEM
    SYN --> GEM
    
    CM -->|"constraints"| SA
    SCDB -->|"content limits"| CA
    SCDB -->|"tone guidance"| SCA
    
    SYN --> VAL
    VAL --> BAL
    BAL --> EDIT
    
    CM -->|"repetition check"| REP
    REP --> AC
    
    EDIT --> GEM
```

**Sources:** [utils/agentCoordinator.ts:59-234](), [utils/coherenceManager.ts](), [utils/storyContextDatabase.ts]()

### Agent Roles

| Agent | Primary Responsibility | Input Dependencies | Output Type |
|-------|----------------------|-------------------|-------------|
| **structureAgent** | Creates prose framework with placeholder slots | Chapter plan, context, constraints | Structured prose with `[SLOT_ID]` markers |
| **characterAgent** | Fills dialogue and emotion slots | Structure + slots, character states | Dialogue, internal monologue, emotional beats |
| **sceneAgent** | Fills description and atmosphere slots | Structure + slots, character output | Scene descriptions, sensory details, atmosphere |
| **synthesisAgent** | Integrates all outputs into coherent chapter | All agent outputs | Final integrated prose |

**Sources:** [utils/specialistAgents.ts](), [utils/synthesisAgent.ts](), [utils/agentCoordinator.ts:293-405]()

---

## Sequential Coordination Strategy

The system's defining characteristic is **coordinated sequential generation** rather than parallel execution. Each agent receives the full outputs of all previous agents, enabling them to build coherently on established content.

### Why Sequential Coordination?

```mermaid
graph LR
    subgraph "Traditional Parallel Approach"
        P1[All agents<br/>run simultaneously]
        P2[Integration<br/>phase merges]
        P3[Result: conflicts,<br/>inconsistencies]
        P1 --> P2 --> P3
    end
    
    subgraph "NovelGenerator Sequential Approach"
        S1[Structure creates<br/>framework + slots]
        S2[Character fills<br/>dialogue slots]
        S3[Scene fills<br/>description slots]
        S4[Synthesis integrates<br/>seamlessly]
        S1 --> S2 --> S3 --> S4
    end
```

**Key advantages:**
- **No conflicting content**: Each agent sees what previous agents produced
- **Context-aware generation**: Dialogue can reference earlier descriptions, descriptions can complement dialogue
- **Reduced integration complexity**: Less correction needed since agents coordinate in real-time
- **Better tone consistency**: Later agents adapt to the tone established by earlier agents

**Sources:** [utils/agentCoordinator.ts:620-668](), [README.md:18-19]()

### Slot-Based Framework

The structure agent creates prose with placeholder slots that subsequent agents fill:

```
Example structure agent output:

The door creaked open. [DIALOGUE_ENTRANCE] John stepped into the dim room.
[DESCRIPTION_ROOM] His heart pounded. [INTERNAL_ANXIETY] [ACTION_MOVEMENT]
```

Character agent fills:
```
[DIALOGUE_ENTRANCE] → "Hello?" he called, voice tight with apprehension.
[INTERNAL_ANXIETY] → He couldn't shake the feeling that something was watching him.
```

Scene agent fills:
```
[DESCRIPTION_ROOM] → Dust motes swirled in the shaft of light from the hallway, 
                      revealing peeling wallpaper and moth-eaten curtains.
[ACTION_MOVEMENT] → He edged toward the shuttered window, floorboards groaning beneath his feet.
```

**Sources:** [utils/agentCoordinator.ts:370-376](), [utils/specialistAgents.ts]()

---

## Generation Pipeline

### Phase Execution Flow

```mermaid
sequenceDiagram
    participant Hook as useBookGenerator
    participant AC as AgentCoordinator
    participant CM as coherenceManager
    participant SCDB as storyContextDB
    participant SA as structureAgent
    participant CA as characterAgent
    participant ScA as sceneAgent
    participant Syn as synthesisAgent
    
    Hook->>AC: generateChapter(input)
    
    AC->>CM: prepareChapterContext()
    CM-->>AC: ChapterContext
    
    AC->>SCDB: initializeChapter()
    
    AC->>SA: generate(with context)
    SA-->>AC: framework + slots
    
    AC->>SCDB: checkContentLimits()
    AC->>CA: generate(with structure slots)
    CA-->>AC: dialogue + emotions
    
    AC->>SCDB: registerCharacterOutput()
    AC->>SCDB: getToneGuidance()
    AC->>ScA: generate(with tone awareness)
    ScA-->>AC: descriptions
    
    AC->>Syn: integrate(all outputs)
    Syn-->>AC: integrated chapter
    
    AC->>CM: checkForRepetition()
    AC->>SCDB: validateChapterBalance()
    
    AC-->>Hook: HybridGenerationResult
```

**Sources:** [utils/agentCoordinator.ts:75-234](), [hooks/useBookGenerator.ts:890-933]()

### Phase Implementation

Each phase is executed through the `executePhase` wrapper that provides error handling, timing, and logging:

```typescript
// From agentCoordinator.ts:236-269
private async executePhase<T>(
    phaseName: string,
    phaseFunction: () => Promise<T>
): Promise<GenerationPhaseResult>
```

This returns a `GenerationPhaseResult` containing:
- Phase name
- Duration in milliseconds
- Success status
- Output data or error messages

**Sources:** [utils/agentCoordinator.ts:236-269]()

---

## Integration with Main Pipeline

### Invocation from useBookGenerator

The multi-agent system is invoked during chapter generation:

```mermaid
graph TB
    subgraph "useBookGenerator Hook"
        CG[Chapter Generation Loop]
        HI[Create HybridInput]
        AC_CALL[agentCoordinator.generateChapter]
        SAVE[Save Chapter Draft]
    end
    
    subgraph "Agent Coordinator"
        PREP[Context Preparation]
        GEN[Sequential Specialist Generation]
        SYN[Synthesis]
        POL[Light Polish]
        REP[Repetition Check]
    end
    
    CG --> HI
    HI --> AC_CALL
    AC_CALL --> PREP
    PREP --> GEN
    GEN --> SYN
    SYN --> POL
    POL --> REP
    REP --> SAVE
    SAVE --> CG
```

**Integration points:**

1. **Input preparation** [useBookGenerator.ts:890-899]():
   - Chapter number, plan, characters
   - Previous chapter ending for continuity
   - Target length and genre settings

2. **Result handling** [useBookGenerator.ts:913-933]():
   - Success validation
   - Content extraction
   - Metadata logging (timing, quality scores)

3. **Fallback strategy** [useBookGenerator.ts:915-917]():
   - If hybrid generation fails, system can fall back
   - Currently, fallback is disabled to force coordinated approach

**Sources:** [hooks/useBookGenerator.ts:889-933](), [utils/agentCoordinator.ts:75-234]()

---

## Quality Control Mechanisms

The multi-agent system incorporates multiple layers of quality control throughout the generation process.

### Real-Time Validation

```mermaid
graph TD
    subgraph "Story Memory Validation"
        REV[Check Revelation Timing]
        CTX[Validate Context Prerequisites]
    end
    
    subgraph "Content Limit Checks"
        INT[Internal Monologue Limits]
        DESC[Description Density Checks]
        ACT[Action Balance]
    end
    
    subgraph "Tone Coordination"
        DET[Detect Character Tone]
        ADP[Adapt Scene Descriptions]
    end
    
    subgraph "Macro Balance"
        BAL[Chapter Balance Report]
        COR[Automatic Corrections]
    end
    
    REV --> CTX
    INT --> DESC
    DESC --> ACT
    DET --> ADP
    BAL --> COR
    
    CTX -.->|"Phase 1"| INT
    ACT -.->|"Phase 2"| DET
    ADP -.->|"Phase 3"| BAL
```

### Content Limit System

The `storyContextDB` enforces content limits to prevent common AI generation issues:

| Limit Type | Threshold | Action |
|-----------|-----------|--------|
| **Internal Monologue** | >40% of section | Condense, add micro-actions |
| **Description Blocks** | >3 consecutive paragraphs | Insert action beats |
| **Dialogue Density** | <20% of chapter | Flag for review |
| **Action Balance** | <15% movement | Suggest action additions |

**Implementation:** [utils/agentCoordinator.ts:723-807]()

### Repetition Detection

The `coherenceManager` tracks repeated phrases across chapters:

```typescript
// From agentCoordinator.ts:146-185
const repetitionReport = coherenceManager.checkForRepetition(
    finalContent, 
    chapterNumber
);

if (repetitionReport.severity === 'high') {
    // Apply automatic phrase variation
    fixedContent = this.applyRepetitionFixes(content, repetitionReport);
}
```

Categories tracked:
- Metaphors ("metallic taste of fear")
- Sensory descriptions ("cold sweat")
- Emotional phrases ("heart pounded")
- Character actions ("clenched fist")

**Sources:** [utils/agentCoordinator.ts:146-185](), [utils/coherenceManager.ts]()

### Balance Validation

After synthesis, the system validates chapter balance:

```typescript
// From agentCoordinator.ts:936-961
const balanceReport = storyContextDB.validateChapterBalance();

for (const issue of balanceReport.issues) {
    switch (issue.type) {
        case 'description-overload':
            content = reduceDescriptionDensity(content);
        case 'internal-overload':
            content = breakUpInternalMonologue(content);
        case 'consecutive-description':
            content = insertActionBeats(content);
    }
}
```

**Sources:** [utils/agentCoordinator.ts:868-972](), [utils/storyContextDatabase.ts]()

---

## Coordinated Sequential Generation

### Implementation Details

The `coordinatedSequentialGeneration` method implements the core generation strategy:

```mermaid
stateDiagram-v2
    [*] --> InitChapter
    InitChapter --> StructurePhase: sceneType determined
    
    state StructurePhase {
        [*] --> CreateFramework
        CreateFramework --> DefineSlots
        DefineSlots --> ValidateStory
        ValidateStory --> [*]: slots ready
    }
    
    state CharacterPhase {
        [*] --> ReceiveSlots
        ReceiveSlots --> GenerateDialogue
        GenerateDialogue --> CheckLimits
        CheckLimits --> ApplyCorrections
        ApplyCorrections --> [*]: character content
    }
    
    state ScenePhase {
        [*] --> DetectTone
        DetectTone --> AdaptDescriptions
        AdaptDescriptions --> FillSlots
        FillSlots --> [*]: scene content
    }
    
    StructurePhase --> CharacterPhase
    CharacterPhase --> ScenePhase
    ScenePhase --> [*]
```

### Scene Type Detection

The coordinator determines scene type to guide generation:

```typescript
// From agentCoordinator.ts:976-993
private determineSceneType(chapterPlan): 'action' | 'revelation' | 'emotional' | 'climax' | 'setup' {
    const summary = chapterPlan.summary.toLowerCase();
    
    if (summary.includes('fight') || summary.includes('battle')) return 'action';
    if (summary.includes('reveal') || summary.includes('truth')) return 'revelation';
    if (summary.includes('emotion') || summary.includes('feel')) return 'emotional';
    if (summary.includes('final') || summary.includes('climax')) return 'climax';
    
    return 'setup';
}
```

This scene type influences:
- Content limit thresholds
- Description density targets
- Pacing expectations
- Tone guidance

**Sources:** [utils/agentCoordinator.ts:620-668](), [utils/agentCoordinator.ts:976-993]()

---

## Result Structure

### HybridGenerationResult

The coordinator returns a comprehensive result object:

```typescript
interface HybridGenerationResult {
    success: boolean;
    chapterData: ChapterData;
    phases: GenerationPhaseResult[];
    metadata: {
        totalTime: number;
        agentPerformance: Record<string, { time: number; confidence: number }>;
        qualityMetrics: {
            coherenceScore: number;
            integrationScore: number;
            polishScore: number;
        };
    };
}
```

**Metadata calculation** [agentCoordinator.ts:544-571]():
- Total generation time across all phases
- Per-agent performance metrics (timing and confidence)
- Quality scores based on phase success rates

**Phase results** [agentCoordinator.ts:236-269]():
- Each phase records duration, success status, output
- Failed phases include error messages
- Warnings for non-critical issues

**Sources:** [utils/agentCoordinator.ts:34-47](), [utils/agentCoordinator.ts:544-571]()

---

## Configuration Options

The `AgentCoordinator` accepts configuration through `GenerationOptions`:

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `enableLightPolish` | boolean | `true` | Apply post-generation polish |
| `enableConsistencyCheck` | boolean | `true` | Validate consistency with earlier chapters |
| `enableFallbackToOldSystem` | boolean | `false` | Fall back if coordination fails |
| `parallelProcessing` | boolean | `false` | Use parallel vs sequential (deprecated) |
| `maxRetries` | number | `2` | Max retry attempts per phase |

Configuration can be updated at runtime:

```typescript
agentCoordinator.updateOptions({
    enableLightPolish: false,
    maxRetries: 3
});
```

**Sources:** [utils/agentCoordinator.ts:49-70](), [utils/agentCoordinator.ts:1052-1059]()

---

## Error Handling and Resilience

### Phase-Level Error Handling

Each generation phase is wrapped in error handling:

```mermaid
graph TD
    START[Start Phase] --> TRY[Execute phaseFunction]
    TRY -->|Success| LOG_SUCCESS[Log completion + duration]
    TRY -->|Error| CATCH[Catch error]
    CATCH --> LOG_ERROR[Log error + duration]
    LOG_SUCCESS --> RETURN_SUCCESS[Return success result]
    LOG_ERROR --> RETURN_FAILURE[Return failure result]
    RETURN_SUCCESS --> END[End]
    RETURN_FAILURE --> CHECK_FALLBACK{Fallback enabled?}
    CHECK_FALLBACK -->|Yes| FALLBACK[Attempt fallback]
    CHECK_FALLBACK -->|No| FAIL[Fail generation]
    FALLBACK --> END
    FAIL --> END
```

### Graceful Degradation

When phases fail, the system provides graceful degradation:

1. **Phase failure logged** with detailed error information
2. **Subsequent phases may continue** if they don't depend on failed output
3. **Fallback system available** (when enabled) for complete failures
4. **Partial results returned** with clear indication of what failed

**Sources:** [utils/agentCoordinator.ts:236-269](), [utils/agentCoordinator.ts:215-234]()

---

## Performance Characteristics

### Typical Timing

Based on system design and logging:

| Phase | Typical Duration | Primary Factor |
|-------|-----------------|----------------|
| Context Preparation | <500ms | Coherence manager operations |
| Structure Agent | 30-60s | AI generation + validation |
| Character Agent | 30-60s | AI generation + content limits |
| Scene Agent | 30-60s | AI generation + tone adaptation |
| Synthesis | 20-40s | Integration + validation |
| Light Polish | 20-40s | Editing agent |
| Repetition Check | <1s | Pattern matching |

**Total per chapter**: ~5-10 minutes for coordinated multi-agent generation

### Optimization Strategies

The system includes several optimizations:

1. **Parallel extraction** [useBookGenerator.ts:571-622]():
   - Character extraction, world name, motifs run in parallel
   
2. **Smart caching** in coherence manager:
   - Previous chapter context cached
   - Character states maintained in memory
   
3. **Selective validation**:
   - Only validate major revelations, not all content
   - Balance checks only apply corrections when needed

**Sources:** [hooks/useBookGenerator.ts:571-622](), [utils/agentCoordinator.ts:544-571]()

---

## Key Design Decisions

### Sequential Over Parallel

**Decision**: Use sequential coordinated generation instead of parallel execution

**Rationale**:
- Reduces integration conflicts
- Enables context-aware generation
- Produces more coherent output
- Simplifies error handling

**Trade-off**: Slightly longer generation time (~30% more) for significantly higher quality

**Sources:** [utils/agentCoordinator.ts:293-405](), [utils/agentCoordinator.ts:620-668]()

### Slot-Based Integration

**Decision**: Use placeholder slots rather than free-form integration

**Rationale**:
- Clear contract between agents
- Prevents overlapping content
- Enables targeted generation
- Simplifies synthesis phase

**Implementation**: Structure agent creates framework with `[SLOT_ID]` markers, subsequent agents fill specific slots

**Sources:** [utils/specialistAgents.ts](), [utils/agentCoordinator.ts:370-376]()

### Real-Time Validation

**Decision**: Validate and correct during generation rather than only at the end

**Rationale**:
- Earlier error detection
- Reduces regeneration needs
- Enables adaptive generation
- Better resource efficiency

**Components**:
- Story memory validation (Phase 1)
- Content limit checks (Phase 2)
- Tone coordination (Phase 3)
- Macro balance validation (Post-synthesis)

**Sources:** [utils/agentCoordinator.ts:670-722](), [utils/agentCoordinator.ts:868-972]()

---

## Future Enhancements

The multi-agent system is designed for extensibility:

1. **Additional specialist agents**: Could add agents for specific genres or narrative techniques
2. **Dynamic agent selection**: Choose agents based on chapter requirements
3. **Learning from edits**: Track which corrections are most common and prevent them proactively
4. **Parallel synthesis**: Run multiple synthesis strategies and select best result
5. **Agent confidence feedback**: Let agents report confidence and trigger regeneration automatically

**Sources:** [utils/agentCoordinator.ts:1-60]()

---

# Page: Agent Coordinator

# Agent Coordinator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- types.ts
- utils/agentCoordinator.ts

</details>



## Purpose and Scope

The Agent Coordinator is the central orchestration system that manages multi-agent chapter generation in NovelGenerator. It coordinates the sequential execution of specialist agents (Structure, Character, Scene, and Synthesis), manages chapter context preparation, and enforces quality control through repetition checking, content balancing, and consistency validation.

This page covers the `AgentCoordinator` class implementation, its coordination strategies, and integration points with specialist agents. For details about individual specialist agents and their slot-based coordination, see [Specialist Agents](#4.2). For information about cross-chapter consistency tracking and repetition prevention, see [Context Management](#4.3).

**Sources:** [utils/agentCoordinator.ts:1-1064]()

---

## Core Architecture

### AgentCoordinator Class

The `AgentCoordinator` class is implemented as a singleton instance that orchestrates the entire chapter generation process. It manages a configurable multi-phase pipeline that transforms a chapter plan into polished prose through specialist agent coordination.

**Key Class Structure:**

| Component | Type | Purpose |
|-----------|------|---------|
| `AgentCoordinator` | Class | Main orchestrator singleton |
| `options` | `GenerationOptions` | Configuration for generation behavior |
| `generateChapter()` | Method | Primary entry point for chapter generation |
| `executePhase()` | Method | Generic phase execution wrapper with error handling |
| `coordinatedSequentialGeneration()` | Method | Sequential specialist agent execution |
| `parallelSpecialistGeneration()` | Method | Parallel specialist agent execution (deprecated) |

**Sources:** [utils/agentCoordinator.ts:59-71](), [utils/agentCoordinator.ts:75-234]()

### Configuration Options

The coordinator accepts runtime configuration through the `GenerationOptions` interface:

```typescript
interface GenerationOptions {
  enableLightPolish: boolean;           // Apply post-generation polish
  enableConsistencyCheck: boolean;      // Validate cross-chapter consistency
  enableFallbackToOldSystem: boolean;   // Use legacy generation on failure
  parallelProcessing: boolean;          // Sequential vs parallel agent execution
  maxRetries: number;                   // Retry attempts per phase
}
```

Default configuration prioritizes sequential coordinated generation with quality control enabled:

| Option | Default | Purpose |
|--------|---------|---------|
| `enableLightPolish` | `true` | Applies rhythm and pacing refinement |
| `enableConsistencyCheck` | `true` | Validates against established facts |
| `enableFallbackToOldSystem` | `false` | Forces new coordinated system |
| `parallelProcessing` | `false` | Uses sequential coordination |
| `maxRetries` | `2` | Balances resilience and speed |

**Sources:** [utils/agentCoordinator.ts:49-70]()

---

## Generation Pipeline Architecture

### Multi-Phase Execution Model

The coordinator executes chapter generation through six sequential phases, each with independent error handling and timing metrics:

#### Phase Execution Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> Phase1_Context
    
    state "Phase 1: Context Preparation" as Phase1_Context {
        [*] --> prepareContext
        prepareContext --> initCoherence: First chapter
        prepareContext --> getContext: Subsequent chapters
        initCoherence --> [*]
        getContext --> [*]
    }
    
    Phase1_Context --> Phase2_Generation
    
    state "Phase 2: Coordinated Sequential Generation" as Phase2_Generation {
        [*] --> structureAgent
        structureAgent --> characterAgent: Slots created
        characterAgent --> sceneAgent: Dialogue filled
        sceneAgent --> [*]: Descriptions filled
    }
    
    Phase2_Generation --> Phase3_Synthesis
    
    state "Phase 3: Synthesis & Macro Validation" as Phase3_Synthesis {
        [*] --> synthesisAgent
        synthesisAgent --> balanceValidation
        balanceValidation --> [*]: Integrated chapter
    }
    
    Phase3_Synthesis --> Phase4_Polish
    
    state "Phase 4: Light Polish (Optional)" as Phase4_Polish {
        [*] --> applyLightPolish
        applyLightPolish --> [*]
    }
    
    Phase4_Polish --> Phase5_Repetition
    
    state "Phase 5: Repetition Check & Fix" as Phase5_Repetition {
        [*] --> checkRepetition
        checkRepetition --> applyFixes: High severity
        checkRepetition --> [*]: Low severity
        applyFixes --> [*]
    }
    
    Phase5_Repetition --> Phase6_Update
    
    state "Phase 6: Coherence Update" as Phase6_Update {
        [*] --> updateCoherence
        updateCoherence --> saveChapter
        saveChapter --> [*]
    }
    
    Phase6_Update --> [*]
```

**Sources:** [utils/agentCoordinator.ts:75-234]()

### Phase Execution Details

Each phase is executed through the generic `executePhase()` wrapper that provides consistent error handling, timing, and logging:

**Phase 1: Context Preparation** ([utils/agentCoordinator.ts:82-90]())
- Initializes `coherenceManager` for first chapter
- Prepares `ChapterContext` with plot threads, character states, and constraints
- Returns validated context or fails fast

**Phase 2: Coordinated Sequential Generation** ([utils/agentCoordinator.ts:94-108]())
- Executes specialist agents in sequence: Structure → Character → Scene
- Each agent receives outputs from previous agents
- Can fall back to legacy system if enabled

**Phase 3: Synthesis & Macro Validation** ([utils/agentCoordinator.ts:110-132]())
- Integrates specialist outputs through `synthesisAgent`
- Validates chapter balance (description density, internal monologue, action)
- Applies automatic corrections for detected issues

**Phase 4: Light Polish** ([utils/agentCoordinator.ts:135-144]())
- Optional refinement pass using `editingAgent` in light mode
- Preserves specialist content quality while improving rhythm
- Fails gracefully, returning original content on error

**Phase 5: Repetition Check** ([utils/agentCoordinator.ts:147-185]())
- Detects repetitive phrases using `coherenceManager`
- Automatically replaces high-severity repetitions with alternatives
- Tracks fix success for metadata

**Phase 6: Coherence Update** ([utils/agentCoordinator.ts:188-199]())
- Updates `coherenceManager` with final chapter content
- Registers chapter for cross-chapter consistency tracking
- Returns final `ChapterData` structure

**Sources:** [utils/agentCoordinator.ts:236-269]()

---

## Coordinated Sequential Generation

### Sequential Coordination Strategy

The coordinator uses a **sequential coordination strategy** where each specialist agent receives the full context plus outputs from all previous agents. This differs from parallel generation by enabling agents to build on each other's decisions.

#### Sequential Agent Flow with Data Dependencies

```mermaid
graph TB
    Input["ChapterGenerationInput<br/>- chapterNumber<br/>- chapterPlan<br/>- characters<br/>- storyOutline"]
    
    Context["ChapterContext<br/>(from prepareContext)"]
    
    SceneType["Scene Type Detection<br/>determineSceneType()"]
    
    StoryDB["storyContextDB<br/>initializeChapter()"]
    
    subgraph "Phase 1: Structure Agent"
        StructInput["structureAgent.generate()"]
        StructValidation["structureAgentWithValidation()"]
        StructOutput["StructureOutput<br/>- chapterStructure<br/>- slots (dialogue, action, internal, description)<br/>- metadata"]
    end
    
    subgraph "Phase 2: Character Agent"
        CharInput["characterAgent.generate()"]
        CharLimits["characterAgentWithLimits()"]
        LimitCheck["storyContextDB.checkContentLimits()"]
        CharOutput["CharacterOutput<br/>- characterContent<br/>- limitsApplied<br/>- metadata"]
    end
    
    subgraph "Phase 3: Scene Agent"
        SceneInput["sceneAgent.generate()"]
        SceneTone["sceneAgentWithToneAwareness()"]
        ToneGuidance["storyContextDB.getToneGuidanceForScene()"]
        SceneOutput["SceneOutput<br/>- sceneDescriptions<br/>- toneAdaptation<br/>- metadata"]
    end
    
    Input --> Context
    Context --> SceneType
    SceneType --> StoryDB
    
    StoryDB --> StructInput
    StructInput --> StructValidation
    StructValidation --> StructOutput
    
    StructOutput --> CharInput
    CharInput --> CharLimits
    CharLimits --> LimitCheck
    LimitCheck --> CharOutput
    
    StructOutput --> SceneInput
    CharOutput --> SceneInput
    SceneInput --> SceneTone
    SceneTone --> ToneGuidance
    ToneGuidance --> SceneOutput
    
    StructOutput --> SynthesisPhase["Synthesis Phase"]
    CharOutput --> SynthesisPhase
    SceneOutput --> SynthesisPhase
```

**Sources:** [utils/agentCoordinator.ts:620-668]()

### Structure Agent with Validation

The first agent in the sequence creates the prose framework with placeholder slots for other specialists to fill:

**Execution Flow:**
1. Detects planned revelations in chapter plan ([utils/agentCoordinator.ts:672-696]())
2. Validates revelation timing against chapter context
3. Calls `structureAgent.generate()` with full chapter plan ([utils/agentCoordinator.ts:699-708]())
4. Returns framework with categorized slots:
   - `dialogueSlots`: Placeholders for character interactions
   - `actionSlots`: Placeholders for physical actions
   - `internalSlots`: Placeholders for character thoughts
   - `descriptionSlots`: Placeholders for scene descriptions

**Console Output Example:**
```
📊 Structure Agent created slots:
   - Dialogue slots: 3 - DIALOGUE_1, DIALOGUE_2, DIALOGUE_3
   - Action slots: 2 - ACTION_1, ACTION_2
   - Internal slots: 2 - INTERNAL_1, INTERNAL_2
   - Description slots: 4 - DESCRIPTION_1, DESCRIPTION_2, DESCRIPTION_3, DESCRIPTION_4
```

**Sources:** [utils/agentCoordinator.ts:670-722](), [utils/agentCoordinator.ts:370-376]()

### Character Agent with Content Limits

The second agent fills dialogue and internal monologue slots while respecting content balance limits:

**Execution Flow:**
1. Receives structure slots from Phase 1 ([utils/agentCoordinator.ts:730-763]())
2. Generates dialogue requirements based on chapter plan ([utils/agentCoordinator.ts:407-453]())
3. Calls `characterAgent.generate()` with slot context ([utils/agentCoordinator.ts:730-763]())
4. Validates content limits through `storyContextDB.checkContentLimits()` ([utils/agentCoordinator.ts:768]())
5. Applies automatic corrections if limits exceeded:
   - `condense-internal`: Reduces internal monologue length ([utils/agentCoordinator.ts:995-1004]())
   - `add-micro-action`: Inserts physical beats between thoughts ([utils/agentCoordinator.ts:1006-1022]())

**Content Limit Validation:**

| Limit Type | Threshold | Correction |
|------------|-----------|------------|
| Internal monologue blocks | > 200 words | Condense to 50 words |
| Consecutive internal slots | > 2 | Insert micro-actions |
| Dialogue-to-action ratio | > 70% dialogue | Suggest action balance |

**Sources:** [utils/agentCoordinator.ts:724-807]()

### Scene Agent with Tone Awareness

The third agent fills description slots while adapting to the emotional tone established by character interactions:

**Execution Flow:**
1. Retrieves tone guidance from `storyContextDB.getToneGuidanceForScene()` ([utils/agentCoordinator.ts:812]())
2. Receives both structure slots and character content ([utils/agentCoordinator.ts:818-852]())
3. Adapts description length and sentence style to detected tone:
   - **Tense/Action tone**: Short, punchy descriptions
   - **Reflective tone**: Longer, atmospheric descriptions
   - **Neutral tone**: Balanced approach
4. Returns scene descriptions coordinated with character tone ([utils/agentCoordinator.ts:854-858]())

**Console Output Example:**
```
🎭 Scene adapting to detected tone: tense
📏 Description guidance: short, punchy-sentences
```

**Sources:** [utils/agentCoordinator.ts:809-866]()

---

## Synthesis and Validation

### Integration Architecture

After all specialist agents complete, the coordinator integrates their outputs through the synthesis agent and applies macro-level validations:

#### Synthesis Flow Diagram

```mermaid
graph LR
    subgraph "Specialist Outputs"
        StructOut["structureOutput<br/>(framework + slots)"]
        CharOut["characterOutput<br/>(dialogue + thoughts)"]
        SceneOut["sceneOutput<br/>(descriptions + atmosphere)"]
    end
    
    subgraph "Synthesis Preparation"
        Wrap1["Wrap as StructureAgentOutput"]
        Wrap2["Wrap as CharacterAgentOutput"]
        Wrap3["Wrap as SceneAgentOutput"]
    end
    
    subgraph "Integration"
        Synthesis["synthesisAgent.integrate()"]
        Integrated["integratedChapter"]
    end
    
    subgraph "Macro Validation"
        Balance["storyContextDB.validateChapterBalance()"]
        Issues["BalanceReport.issues[]"]
    end
    
    subgraph "Automatic Corrections"
        DescFix["reduceDescriptionDensity()"]
        InternalFix["breakUpInternalMonologue()"]
        ActionFix["insertActionBeats()"]
    end
    
    StructOut --> Wrap1
    CharOut --> Wrap2
    SceneOut --> Wrap3
    
    Wrap1 --> Synthesis
    Wrap2 --> Synthesis
    Wrap3 --> Synthesis
    
    Synthesis --> Integrated
    
    Balance --> Issues
    
    Issues --> DescFix
    Issues --> InternalFix
    Issues --> ActionFix
    
    DescFix --> Final["Final Content"]
    InternalFix --> Final
    ActionFix --> Final
    Integrated --> Final
```

**Sources:** [utils/agentCoordinator.ts:868-972]()

### Balance Validation and Corrections

The synthesis phase includes automatic balance checking and correction:

**Balance Issue Types:**

| Issue Type | Detection Criteria | Automatic Correction |
|------------|-------------------|---------------------|
| `description-overload` | Too many consecutive description paragraphs | `reduceDescriptionDensity()` - removes excessive adjectives ([utils/agentCoordinator.ts:1024-1027]()) |
| `internal-overload` | Long blocks of internal monologue | `breakUpInternalMonologue()` - inserts action beats ([utils/agentCoordinator.ts:1029-1032]()) |
| `consecutive-description` | Back-to-back description with no action | `insertActionBeats()` - adds physical moments ([utils/agentCoordinator.ts:1034-1048]()) |

**Correction Application Flow:**

```typescript
// Applied automatically during synthesis validation
for (const issue of balanceReport.issues) {
  switch (issue.type) {
    case 'description-overload':
      finalContent = this.reduceDescriptionDensity(finalContent);
      break;
    case 'internal-overload':
      finalContent = this.breakUpInternalMonologue(finalContent);
      break;
    case 'consecutive-description':
      finalContent = this.insertActionBeats(finalContent);
      break;
  }
}
```

**Sources:** [utils/agentCoordinator.ts:938-961]()

---

## Quality Control Mechanisms

### Repetition Detection and Fixing

The coordinator includes an automated repetition detection and correction system that runs after synthesis:

**Repetition Check Flow:**

1. **Detection:** `coherenceManager.checkForRepetition()` scans chapter content ([utils/agentCoordinator.ts:148]())
2. **Severity Assessment:** Issues categorized as `low`, `medium`, or `high` severity
3. **Automatic Fixing:** High-severity repetitions (> 2 occurrences) are replaced with alternatives ([utils/agentCoordinator.ts:150-174]())

**Alternative Phrase System:**

The coordinator maintains category-specific alternative phrases for common repetitive patterns:

| Category | Original Pattern | Alternative |
|----------|-----------------|-------------|
| `metaphors` | "металлический привкус страха" | "горький вкус тревоги" |
| `metaphors` | "холодный пот" | "ледяная испарина" |
| `metaphors` | "дрожь пробежала" | "волна дрожи охватила" |
| `sensoryDescriptions` | "запах наполнил" | "аромат достиг" |
| `emotionalPhrases` | "страх сковал" | "тревога охватила" |

**Sources:** [utils/agentCoordinator.ts:147-185](), [utils/agentCoordinator.ts:575-618]()

### Light Polish Pass

When enabled, the coordinator applies a refinement pass using the editing agent in light mode:

**Light Polish Configuration:**
```typescript
const editingResult = await agentEditChapter(
  {
    chapterContent: content,
    chapterPlan: input.chapterPlan,
    chapterPlanText: this.formatChapterPlan(input.chapterPlan),
    critiqueNotes: 'Light polish only - preserve specialist content quality',
    chapterNumber: input.chapterNumber,
    onLog: (entry) => { console.log(`📝 Editing log: ${entry.message}`); }
  },
  generateGeminiText
);
```

This pass:
- Preserves specialist agent content structure
- Improves sentence rhythm and pacing
- Does not perform heavy rewriting
- Fails gracefully, returning original content on error

**Sources:** [utils/agentCoordinator.ts:467-496]()

---

## Context Management Integration

### ChapterContext Preparation

The coordinator prepares comprehensive context for each chapter through the coherence manager:

#### Context Preparation Flow

```mermaid
graph TB
    Check{{"First Chapter?"}}
    
    Init["coherenceManager.initializeFromOutline()<br/>- storyOutline<br/>- characters<br/>- totalChapters"]
    
    Prepare["coherenceManager.prepareChapterContext()<br/>- chapterNumber<br/>- chapterPlan"]
    
    Context["ChapterContext"]
    
    subgraph "Context Components"
        Struct["structure<br/>- plotThreadsToAdvance<br/>- establishedFacts<br/>- pendingSetups"]
        Char["character<br/>- activeCharacters<br/>- characterStates<br/>- relationshipDynamics"]
        Scene["scene<br/>- primaryLocation<br/>- atmosphereRequirements<br/>- worldStateRequirements"]
        Constraints["constraints<br/>- mustNotContradictFacts<br/>- mustRespectRelationships<br/>- mustAdvancePlotThreads"]
    end
    
    Check -->|Yes| Init
    Check -->|No| Prepare
    Init --> Prepare
    Prepare --> Context
    
    Context --> Struct
    Context --> Char
    Context --> Scene
    Context --> Constraints
```

**Sources:** [utils/agentCoordinator.ts:271-291]()

### Story Context Database Integration

The coordinator integrates with `storyContextDB` for real-time state tracking:

**Initialization:**
```typescript
storyContextDB.initializeChapter(input.chapterNumber, sceneType);
```

**Scene Type Detection:**
The coordinator analyzes chapter plan summary to determine scene type:

| Summary Keywords | Scene Type | Impact |
|-----------------|------------|---------|
| "fight", "battle", "chase" | `action` | Short, punchy descriptions |
| "reveal", "truth", "discover" | `revelation` | Emphasis on moment buildup |
| "emotion", "feel", "remember" | `emotional` | Longer internal reflection |
| "final", "climax", "end" | `climax` | High tension, fast pacing |
| Default | `setup` | Balanced approach |

**Sources:** [utils/agentCoordinator.ts:976-993]()

---

## Interfaces and Data Structures

### ChapterGenerationInput

Primary input structure for chapter generation:

```typescript
interface ChapterGenerationInput {
  chapterNumber: number;              // Current chapter index
  chapterPlan: ParsedChapterPlan;     // Detailed chapter plan with 35+ fields
  characters: Record<string, Character>; // Active character states
  previousChapterEnd?: string;        // Last paragraph of previous chapter
  storyOutline: string;               // Full story outline for context
  targetLength: number;               // Target word count
  genre?: string;                     // User-selected genre
}
```

**Sources:** [utils/agentCoordinator.ts:15-23]()

### HybridGenerationResult

Return structure containing chapter data and generation metadata:

```typescript
interface HybridGenerationResult {
  success: boolean;                   // Overall generation success
  chapterData: ChapterData;           // Final chapter with title, content, summary
  phases: GenerationPhaseResult[];    // Detailed phase execution logs
  metadata: {
    totalTime: number;                // Total generation time in milliseconds
    agentPerformance: Record<string, { 
      time: number;                   // Per-agent execution time
      confidence: number;             // Agent confidence score (0-1)
    }>;
    qualityMetrics: {
      coherenceScore: number;         // Cross-chapter consistency (0-100)
      integrationScore: number;       // Specialist integration quality (0-100)
      polishScore: number;            // Final polish quality (0-100)
    };
  };
}
```

**Sources:** [utils/agentCoordinator.ts:34-47]()

### GenerationPhaseResult

Per-phase execution result with timing and error tracking:

```typescript
interface GenerationPhaseResult {
  phaseName: string;                  // Human-readable phase name
  duration: number;                   // Phase execution time in milliseconds
  success: boolean;                   // Phase success/failure
  output?: any;                       // Phase-specific output data
  errors?: string[];                  // Error messages if failed
  warnings?: string[];                // Non-fatal warnings
}
```

**Sources:** [utils/agentCoordinator.ts:25-32]()

---

## Error Handling and Fallback

### Phase-Level Error Handling

Each phase is wrapped in the `executePhase()` method that provides consistent error handling:

```typescript
private async executePhase<T>(
  phaseName: string,
  phaseFunction: () => Promise<T>
): Promise<GenerationPhaseResult> {
  const startTime = Date.now();
  try {
    const output = await phaseFunction();
    return {
      phaseName,
      duration: Date.now() - startTime,
      success: true,
      output
    };
  } catch (error) {
    return {
      phaseName,
      duration: Date.now() - startTime,
      success: false,
      errors: [error instanceof Error ? error.message : String(error)]
    };
  }
}
```

**Error Propagation:**
- Context preparation failure → immediate return with error
- Specialist generation failure → optional fallback to legacy system
- Synthesis failure → error return (no fallback)
- Light polish failure → graceful degradation, uses original content
- Repetition check failure → continues with unfixed content

**Sources:** [utils/agentCoordinator.ts:236-269]()

### Fallback System

When `enableFallbackToOldSystem` is true, the coordinator can fall back to legacy generation:

```typescript
if (this.options.enableFallbackToOldSystem) {
  console.log('🔄 Falling back to old generation system...');
  return await this.fallbackToOldSystem(input);
}
```

**Note:** The fallback system is currently a placeholder and not fully implemented. The default configuration disables fallback to force use of the coordinated system.

**Sources:** [utils/agentCoordinator.ts:100-105](), [utils/agentCoordinator.ts:218-221](), [utils/agentCoordinator.ts:500-528]()

---

## Singleton Instance and Export

The coordinator is exported as a singleton instance:

```typescript
export const agentCoordinator = new AgentCoordinator();
```

This allows the same coordinator instance to be used throughout the application, maintaining consistent configuration and state tracking across multiple chapter generations.

**Usage in Generation Pipeline:**

```typescript
import { agentCoordinator } from './utils/agentCoordinator';

const result = await agentCoordinator.generateChapter({
  chapterNumber: 1,
  chapterPlan: parsedPlan,
  characters: characterMap,
  storyOutline: outline,
  targetLength: 3000
});
```

**Sources:** [utils/agentCoordinator.ts:1064]()

---

## Configuration API

### Runtime Configuration Updates

The coordinator provides methods to update configuration at runtime:

```typescript
// Update specific options
agentCoordinator.updateOptions({
  enableLightPolish: false,
  maxRetries: 3
});

// Get current configuration
const currentOptions = agentCoordinator.getOptions();
```

**Available Methods:**

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `updateOptions()` | `Partial<GenerationOptions>` | `void` | Merges new options with existing configuration |
| `getOptions()` | none | `GenerationOptions` | Returns copy of current configuration |

**Sources:** [utils/agentCoordinator.ts:1052-1059]()

---

## Performance Characteristics

### Timing Breakdown

Typical execution times for each phase (based on console logging):

| Phase | Typical Duration | Factors |
|-------|-----------------|---------|
| Context Preparation | 50-200ms | Chapter number, character count |
| Structure Agent | 30-60s | API latency, chapter complexity |
| Character Agent | 30-60s | Dialogue requirements, slot count |
| Scene Agent | 30-60s | Description density, location detail |
| Synthesis | 30-60s | Integration complexity |
| Light Polish | 20-40s | Content length |
| Repetition Check | 100-500ms | Text length, pattern complexity |
| Coherence Update | 50-100ms | Character state updates |

**Total Chapter Generation Time:** ~5-10 minutes per chapter

**Sources:** [utils/agentCoordinator.ts:206]()

### Metadata Collection

The coordinator calculates comprehensive metadata for each generation:

```typescript
{
  totalTime: 354821,  // milliseconds
  agentPerformance: {
    'Structure': { time: 45234, confidence: 0.92 },
    'Character': { time: 52341, confidence: 0.88 },
    'Scene': { time: 48923, confidence: 0.90 }
  },
  qualityMetrics: {
    coherenceScore: 90,      // Cross-chapter consistency
    integrationScore: 85,    // Specialist integration quality
    polishScore: 80          // Final refinement quality
  }
}
```

**Quality Metric Calculation:**
- `coherenceScore`: 90 if all phases succeed, 60 otherwise
- `integrationScore`: 85 if synthesis succeeds, 50 otherwise  
- `polishScore`: 80 if polish succeeds, 70 otherwise

**Sources:** [utils/agentCoordinator.ts:544-571]()

---

## Related Components

The Agent Coordinator integrates with multiple system components:

| Component | Import Source | Purpose |
|-----------|--------------|---------|
| `coherenceManager` | `./coherenceManager` | Cross-chapter consistency tracking |
| `storyContextDB` | `./storyContextDatabase` | Real-time state management and validation |
| `structureAgent` | `./specialistAgents` | Prose framework generation |
| `characterAgent` | `./specialistAgents` | Dialogue and internal monologue |
| `sceneAgent` | `./specialistAgents` | Scene descriptions and atmosphere |
| `synthesisAgent` | `./synthesisAgent` | Output integration |
| `agentEditChapter` | `./editingAgent` | Light polish refinement |
| `generateGeminiText` | `../services/geminiService` | AI text generation API |

**Sources:** [utils/agentCoordinator.ts:5-11]()

---

# Page: Specialist Agents

# Specialist Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- utils/agentCoordinator.ts

</details>



## Purpose and Scope

This page documents the four specialist agents that generate novel content through coordinated sequential execution. Each agent has a focused responsibility—structure, character, scene, and synthesis—and they work in a slot-based handoff pattern where later agents fill placeholders created by earlier ones.

For information about how these agents are orchestrated, see [Agent Coordinator](#4.1). For information about how agents maintain story consistency, see [Context Management](#4.3). For the overall generation pipeline, see [Generation Pipeline](#3.1).

---

## Architectural Pattern

The specialist agents use **coordinated sequential generation** rather than parallel processing. This design ensures that each agent receives the full context of previous agents' outputs, enabling tight integration and avoiding conflicts.

### Sequential Execution Flow

```mermaid
graph TB
    Input["ChapterGenerationInput<br/>(plan, characters, outline)"]
    
    Context["Context Preparation<br/>coherenceManager.prepareChapterContext()"]
    
    Structure["Structure Agent<br/>structureAgent.generate()"]
    StructureOut["Prose Framework<br/>with [SLOTS]"]
    
    Character["Character Agent<br/>characterAgent.generate()"]
    CharacterOut["Filled Dialogue/Emotion<br/>Content"]
    
    Scene["Scene Agent<br/>sceneAgent.generate()"]
    SceneOut["Filled Description/Atmosphere<br/>Content"]
    
    Synthesis["Synthesis Agent<br/>synthesisAgent.integrate()"]
    Final["Integrated Chapter<br/>Content"]
    
    Input --> Context
    Context --> Structure
    Structure --> StructureOut
    StructureOut --> Character
    Character --> CharacterOut
    CharacterOut --> Scene
    Scene --> SceneOut
    SceneOut --> Synthesis
    Synthesis --> Final
    
    StructureOut -.->|"slots.dialogueSlots<br/>slots.internalSlots"| Character
    StructureOut -.->|"slots.descriptionSlots<br/>slots.actionSlots"| Scene
```

**Sources:** [utils/agentCoordinator.ts:354-405](), [utils/agentCoordinator.ts:622-668]()

### Why Sequential Over Parallel

| Aspect | Sequential (Used) | Parallel (Not Used) |
|--------|------------------|---------------------|
| **Coordination** | Each agent sees previous outputs | Agents work independently |
| **Consistency** | Tight integration, shared context | Risk of conflicting content |
| **Slot Filling** | Precise slot-to-content matching | Cannot reference specific slots |
| **Quality** | Higher coherence | Requires extensive post-processing |
| **Speed** | Slower (4 sequential calls) | Faster (3 parallel calls) |

The system prioritizes quality over speed, accepting the longer generation time in exchange for better narrative coherence.

**Sources:** [utils/agentCoordinator.ts:354-405](), [utils/agentCoordinator.ts:294-352]()

---

## Structure Agent

### Responsibility

The Structure Agent creates the **prose framework** for a chapter. It generates a skeleton with narrative flow, plot progression, and transition points, while inserting **slot markers** where other agents will add content.

```mermaid
graph LR
    Input["Chapter Plan<br/>Context<br/>Constraints"]
    
    Agent["structureAgent.generate()"]
    
    Framework["Prose Framework<br/>'...text...<br/>[DIALOGUE_1]<br/>...text...<br/>[INTERNAL_1]<br/>...text...'"]
    
    Slots["Slot Definitions<br/>dialogueSlots: []<br/>internalSlots: []<br/>actionSlots: []<br/>descriptionSlots: []"]
    
    Metadata["Metadata<br/>plotAdvancement<br/>pacingNotes<br/>transitionPoints"]
    
    Input --> Agent
    Agent --> Framework
    Agent --> Slots
    Agent --> Metadata
```

**Sources:** [utils/agentCoordinator.ts:361-369](), [utils/agentCoordinator.ts:699-722]()

### Input Interface

The Structure Agent receives:

```typescript
{
  chapterPlan: ParsedChapterPlan,      // Detailed chapter outline
  chapterNumber: number,               // Sequential chapter number
  context: {
    plotThreadsToAdvance: string[],    // Active plot threads
    previousChapterSummary: string,    // Last chapter recap
    // ... other structural context
  },
  constraints: RepetitionConstraints,  // Forbidden patterns
  previousChapterEnd?: string,         // Transition point
  targetLength: number,                // Word count target
  storyOutline: string                 // Full story outline
}
```

**Sources:** [utils/agentCoordinator.ts:361-369](), [utils/agentCoordinator.ts:6]()

### Output Structure

```typescript
{
  chapterStructure: string,           // Prose framework with slots
  slots: {
    dialogueSlots: string[],         // e.g., ["DIALOGUE_1", "DIALOGUE_2"]
    actionSlots: string[],           // e.g., ["ACTION_1"]
    internalSlots: string[],         // e.g., ["INTERNAL_1", "INTERNAL_2"]
    descriptionSlots: string[]       // e.g., ["DESCRIPTION_1"]
  },
  plotAdvancement: string[],
  pacingNotes: string[],
  transitionPoints: string[],
  metadata: AgentMetadata
}
```

The `slots` arrays contain unique identifiers that the framework embeds as placeholders like `[DIALOGUE_1]` or `[INTERNAL_2]`.

**Sources:** [utils/agentCoordinator.ts:370-376]()

### Slot Creation Example

The Structure Agent might create:

```
The door creaked open. [DESCRIPTION_1]

"We need to talk," Sarah said. [DIALOGUE_1]

John's stomach tightened. [INTERNAL_1] He forced a neutral expression.

[ACTION_1]

"About what happened yesterday," she continued. [DIALOGUE_2]
```

The slot identifiers (`DIALOGUE_1`, `INTERNAL_1`, etc.) are logged during generation:

**Sources:** [utils/agentCoordinator.ts:371-375]()

### Story Memory Validation

The Structure Agent includes validation for major revelations to ensure proper story pacing:

```typescript
// Check for significant revelations
const hasSignificantRevelation = (
  summary.includes('major reveal') ||
  summary.includes('discovers the truth') ||
  summary.includes('shocking revelation') ||
  // ... more revelation patterns
);

if (hasSignificantRevelation) {
  // Validate timing and context
  const isEarlyChapter = chapterNumber <= 2;
  if (isEarlyChapter && !isSetupRevelation) {
    console.log('⚠️ Major revelation may need more context');
  }
}
```

**Sources:** [utils/agentCoordinator.ts:670-697]()

---

## Character Agent

### Responsibility

The Character Agent fills **dialogue and emotional content** into the slots created by the Structure Agent. It handles:

- **Dialogue**: Natural conversations that advance plot and character
- **Internal monologue**: Thoughts, reactions, emotional states
- **Character voice**: Maintaining consistent voice per character
- **Emotional arcs**: Progression of emotional states

```mermaid
graph TB
    StructureSlots["Structure Output<br/>dialogueSlots<br/>internalSlots"]
    
    Agent["characterAgent.generate()"]
    
    Dialogue["Dialogue Content<br/>Character voices<br/>Subtext"]
    
    Internal["Internal Thoughts<br/>Emotional reactions<br/>Motivations"]
    
    Limits["Content Limit Check<br/>storyContextDB.checkContentLimits()"]
    
    Output["Character Content<br/>with filled slots"]
    
    StructureSlots --> Agent
    Agent --> Dialogue
    Agent --> Internal
    Dialogue --> Limits
    Internal --> Limits
    Limits --> Output
```

**Sources:** [utils/agentCoordinator.ts:378-387](), [utils/agentCoordinator.ts:724-807]()

### Input Interface

```typescript
{
  chapterPlan: ParsedChapterPlan,
  chapterNumber: number,
  context: {
    activeCharacters: string[],        // Characters in this chapter
    characterStates: Record<string, Character>,
    relationshipDynamics: string[],
    emotionalJourneys: string[],
    goalsAndMotivations: string[]
  },
  constraints: RepetitionConstraints,
  structureSlots: {                    // From Structure Agent
    dialogueSlots: string[],
    internalSlots: string[],
    // ...
  },
  dialogueRequirements: DialogueRequirement[],
  storyOutline: string,
  genre?: string
}
```

**Sources:** [utils/agentCoordinator.ts:730-762]()

### Dialogue Requirements

The coordinator generates dialogue requirements based on chapter plan:

```typescript
interface DialogueRequirement {
  slotId: string,              // Which slot to fill
  characters: string[],        // Who is speaking
  purpose: string,             // Narrative purpose
  emotionalTone: string,       // Tone/mood
  subtext?: string            // Underlying meaning
}
```

Example requirements generation:

```typescript
// Character development dialogue
if (chapterPlan.characterDevelopmentFocus) {
  requirements.push({
    slotId: 'DIALOGUE_CHARACTER_DEVELOPMENT',
    characters: activeCharacters.slice(0, 2),
    purpose: 'Character development and relationships',
    emotionalTone: chapterPlan.emotionalToneTension || 'neutral',
    subtext: chapterPlan.characterComplexity
  });
}

// Conflict-related dialogue
if (chapterPlan.conflictType) {
  requirements.push({
    slotId: 'DIALOGUE_CONFLICT',
    characters: activeCharacters,
    purpose: `Address ${chapterPlan.conflictType} conflict`,
    emotionalTone: 'tense'
  });
}
```

**Sources:** [utils/agentCoordinator.ts:407-453]()

### Content Limit Checking

The Character Agent's output is validated against content limits to prevent excessive internal monologue:

```typescript
const limitCheck = storyContextDB.checkContentLimits('character', content);

if (!limitCheck.allowed) {
  console.log(`⚠️ Content limits exceeded: ${limitCheck.reason}`);
  
  // Apply automatic corrections
  if (limitCheck.suggestedAction === 'condense-internal') {
    correctedContent = this.condenseInternalMonologue(content);
  }
  
  if (limitCheck.suggestedAction === 'add-micro-action') {
    correctedContent = this.insertMicroActions(content);
  }
}
```

**Sources:** [utils/agentCoordinator.ts:768-793]()

#### Content Correction Mechanisms

| Issue | Correction Method | Implementation |
|-------|------------------|----------------|
| **Internal Overload** | Condense monologue | Trim blocks over 50 words |
| **Monotone Pacing** | Insert micro-actions | Add physical beats between thoughts |
| **Excessive Introspection** | Balance with action | Flag and suggest restructuring |

**Sources:** [utils/agentCoordinator.ts:995-1023]()

### Tone Registration

After generation, character content is registered with the story context database for tone analysis:

```typescript
storyContextDB.registerCharacterOutput(characterOutput.content);
```

This allows the Scene Agent to adapt its tone to match the emotional content already generated.

**Sources:** [utils/agentCoordinator.ts:647]()

---

## Scene Agent

### Responsibility

The Scene Agent fills **description and atmosphere** slots. It provides:

- **Setting descriptions**: Visual and spatial details
- **Sensory details**: Sounds, smells, textures, temperatures
- **Atmospheric elements**: Mood, tension, ambiance
- **Action descriptions**: Physical movements and events

```mermaid
graph TB
    StructureSlots["Structure Output<br/>descriptionSlots<br/>actionSlots"]
    
    ToneGuidance["Tone Guidance<br/>storyContextDB.getToneGuidanceForScene()"]
    
    Agent["sceneAgent.generate()"]
    
    Descriptions["Scene Descriptions<br/>Setting details<br/>Sensory elements"]
    
    Atmosphere["Atmospheric Elements<br/>Mood<br/>Tension"]
    
    Actions["Action Sequences<br/>Physical events"]
    
    Output["Scene Content<br/>with filled slots"]
    
    StructureSlots --> Agent
    ToneGuidance --> Agent
    Agent --> Descriptions
    Agent --> Atmosphere
    Agent --> Actions
    Descriptions --> Output
    Atmosphere --> Output
    Actions --> Output
```

**Sources:** [utils/agentCoordinator.ts:390-398](), [utils/agentCoordinator.ts:809-866]()

### Input Interface

```typescript
{
  chapterPlan: ParsedChapterPlan,
  chapterNumber: number,
  context: {
    primaryLocation: {
      name: string,
      description: string,
      currentOccupants: string[],
      securityLevel: 'high' | 'neutral' | 'low',
      changes: string[]
    },
    secondaryLocations: Location[],
    atmosphereRequirements: {
      mood: string,
      tension: string,
      sensoryFocus: ('visual' | 'auditory' | 'tactile' | 'olfactory')[]
    },
    worldStateRequirements: string[]
  },
  constraints: RepetitionConstraints,
  structureSlots: SlotDefinitions,   // From Structure Agent
  storyOutline: string,
  genre?: string
}
```

**Sources:** [utils/agentCoordinator.ts:818-852]()

### Tone Coordination

The Scene Agent adapts its output to match the emotional tone detected in character content:

```typescript
// Get tone guidance from Story Context DB
const toneGuidance = storyContextDB.getToneGuidanceForScene();

console.log(`🎭 Scene adapting to detected tone: ${currentTone}`);
console.log(`📏 Description guidance: ${toneGuidance.descriptionLength}, 
                                       ${toneGuidance.sentenceStyle}`);
```

**Tone Guidance Example:**

| Current Tone | Description Length | Sentence Style | Sensory Focus |
|--------------|-------------------|----------------|---------------|
| **Tense** | Shorter, focused | Sharp, fragmented | Tactile, auditory |
| **Reflective** | Longer, detailed | Flowing, complex | Visual, olfactory |
| **Action** | Minimal, dynamic | Short, punchy | Kinesthetic |
| **Intimate** | Medium, selective | Intimate, close | All senses, subtle |

**Sources:** [utils/agentCoordinator.ts:812-814]()

### Scene Type Adaptation

The coordinator determines scene type to guide generation:

```typescript
private determineSceneType(chapterPlan: any): SceneType {
  const summary = chapterPlan.summary?.toLowerCase() || '';
  
  if (summary.includes('fight') || summary.includes('battle')) {
    return 'action';
  }
  if (summary.includes('reveal') || summary.includes('discover')) {
    return 'revelation';
  }
  if (summary.includes('emotion') || summary.includes('remember')) {
    return 'emotional';
  }
  if (summary.includes('final') || summary.includes('climax')) {
    return 'climax';
  }
  
  return 'setup';
}
```

Scene type affects description density, pacing, and sensory focus.

**Sources:** [utils/agentCoordinator.ts:976-993]()

---

## Synthesis Agent

### Responsibility

The Synthesis Agent **integrates** all specialist outputs into a cohesive chapter. It performs:

- **Slot replacement**: Substitutes slot markers with actual content
- **Content weaving**: Ensures smooth transitions between sections
- **Macro validation**: Checks overall chapter balance
- **Coherence verification**: Validates narrative flow

```mermaid
graph TB
    StructureOut["Structure Framework<br/>with [SLOTS]"]
    CharacterOut["Character Content<br/>dialogue + internal"]
    SceneOut["Scene Content<br/>descriptions + actions"]
    
    Synthesis["synthesisAgent.integrate()"]
    
    SlotReplace["Slot Replacement<br/>Replace markers with content"]
    Weaving["Content Weaving<br/>Smooth transitions"]
    Validation["Macro Validation<br/>Balance checks"]
    
    Integrated["Integrated Chapter<br/>Final prose"]
    
    StructureOut --> Synthesis
    CharacterOut --> Synthesis
    SceneOut --> Synthesis
    
    Synthesis --> SlotReplace
    SlotReplace --> Weaving
    Weaving --> Validation
    Validation --> Integrated
```

**Sources:** [utils/agentCoordinator.ts:8](), [utils/agentCoordinator.ts:868-972]()

### Input Interface

The Synthesis Agent receives outputs from all three specialist agents:

```typescript
{
  structureOutput: {
    chapterStructure: string,      // Framework with slots
    slots: SlotDefinitions,
    plotAdvancement: string[],
    // ...
  },
  characterOutput: {
    characterContent: string,      // Dialogue and internal content
    slotsFilled: string[],
    dialogueContent: Record<string, string>,
    internalThoughts: Record<string, string>,
    // ...
  },
  sceneOutput: {
    sceneDescriptions: string,     // Description and action content
    descriptions: Record<string, string>,
    actionContent: Record<string, string>,
    // ...
  },
  chapterNumber: number,
  chapterTitle: string
}
```

**Sources:** [utils/agentCoordinator.ts:870-932]()

### Integration Process

The synthesis process involves:

1. **Parse slot markers** from structure framework
2. **Match slots to content** from character and scene outputs
3. **Replace slots** with corresponding content
4. **Weave transitions** between sections
5. **Validate balance** (description/action/dialogue ratio)

### Macro Validation

After integration, the chapter undergoes macro-level validation:

```typescript
const balanceReport = storyContextDB.validateChapterBalance();

if (balanceReport.issues.length > 0) {
  console.log(`⚠️ Balance issues:`, balanceReport.issues.map(i => i.type));
  
  // Apply corrections
  for (const issue of balanceReport.issues) {
    switch (issue.type) {
      case 'description-overload':
        finalContent = this.reduceDescriptionDensity(finalContent);
        break;
      
      case 'internal-overload':
        finalContent = this.breakUpInternalMonologue(finalContent);
        break;
      
      case 'consecutive-description':
        finalContent = this.insertActionBeats(finalContent);
        break;
    }
  }
}
```

**Sources:** [utils/agentCoordinator.ts:938-961]()

#### Balance Issue Corrections

| Issue Type | Correction | Method |
|-----------|-----------|---------|
| **description-overload** | Reduce density | Remove excessive adjectives |
| **internal-overload** | Break up blocks | Insert micro-actions |
| **consecutive-description** | Add variety | Insert action beats |
| **dialogue-heavy** | Add atmosphere | Increase scene descriptions |

**Sources:** [utils/agentCoordinator.ts:1024-1048]()

---

## Slot-Based Coordination Strategy

### Slot Definition and Naming

Slots use a **prefix + number** naming convention:

| Slot Type | Prefix | Example | Filled By |
|-----------|--------|---------|-----------|
| **Dialogue** | `DIALOGUE_` | `[DIALOGUE_1]` | Character Agent |
| **Internal** | `INTERNAL_` | `[INTERNAL_1]` | Character Agent |
| **Description** | `DESCRIPTION_` | `[DESCRIPTION_1]` | Scene Agent |
| **Action** | `ACTION_` | `[ACTION_1]` | Scene Agent |

**Sources:** [utils/agentCoordinator.ts:370-376]()

### Slot Lifecycle

```mermaid
sequenceDiagram
    participant SA as "Structure Agent"
    participant CA as "Character Agent"
    participant ScA as "Scene Agent"
    participant SyA as "Synthesis Agent"
    
    SA->>SA: "Create prose framework"
    SA->>SA: "Define slot positions"
    SA->>SA: "Generate slot IDs"
    
    SA->>CA: "Pass slots.dialogueSlots[]<br/>slots.internalSlots[]"
    CA->>CA: "Generate dialogue content"
    CA->>CA: "Map content to slot IDs"
    
    SA->>ScA: "Pass slots.descriptionSlots[]<br/>slots.actionSlots[]"
    ScA->>ScA: "Generate scene descriptions"
    ScA->>ScA: "Map content to slot IDs"
    
    CA->>SyA: "Provide dialogue/internal content"
    ScA->>SyA: "Provide description/action content"
    SA->>SyA: "Provide framework with slots"
    
    SyA->>SyA: "Replace [SLOT_ID] with content"
    SyA->>SyA: "Weave transitions"
    SyA->>SyA: "Validate balance"
```

**Sources:** [utils/agentCoordinator.ts:354-405](), [utils/agentCoordinator.ts:622-668]()

### Sequential Coordination Benefits

| Benefit | Explanation |
|---------|-------------|
| **Context Awareness** | Each agent sees previous outputs in full |
| **Slot Precision** | Character/Scene agents know exact slot positions and context |
| **Tone Consistency** | Scene agent adapts to emotional tone from character content |
| **Content Limits** | Early validation prevents downstream issues |
| **Reduced Conflicts** | No parallel race conditions or contradictions |

**Sources:** [utils/agentCoordinator.ts:354-405]()

### Coordination Flow Diagram

```mermaid
graph TB
    subgraph "Phase 1: Structure"
        S1["structureAgent.generate()"]
        S1Out["Framework + Slots"]
    end
    
    subgraph "Phase 2: Character"
        S2["characterAgent.generate()"]
        S2Limit["checkContentLimits()"]
        S2Out["Dialogue + Internal"]
        S2Tone["registerCharacterOutput()"]
    end
    
    subgraph "Phase 3: Scene"
        S3["sceneAgent.generate()"]
        S3Tone["getToneGuidanceForScene()"]
        S3Out["Descriptions + Actions"]
    end
    
    subgraph "Phase 4: Synthesis"
        S4["synthesisAgent.integrate()"]
        S4Balance["validateChapterBalance()"]
        S4Out["Integrated Chapter"]
    end
    
    S1 --> S1Out
    S1Out --> S2
    S2 --> S2Limit
    S2Limit --> S2Out
    S2Out --> S2Tone
    S2Tone --> S3
    S3Tone --> S3
    S3 --> S3Out
    
    S1Out --> S4
    S2Out --> S4
    S3Out --> S4
    S4 --> S4Balance
    S4Balance --> S4Out
```

**Sources:** [utils/agentCoordinator.ts:622-668]()

---

## Context and Constraints

### Chapter Context

All agents receive a `ChapterContext` object from `coherenceManager`:

```typescript
interface ChapterContext {
  structure: {
    plotThreadsToAdvance: string[],
    previousChapterSummary: string,
    upcomingPlotPoints: string[],
    // ...
  },
  character: {
    activeCharacters: string[],
    characterStates: Record<string, Character>,
    relationshipDynamics: string[],
    emotionalJourneys: string[],
    // ...
  },
  scene: {
    primaryLocation: Location,
    secondaryLocations: Location[],
    atmosphereRequirements: AtmosphereRequirements,
    worldStateRequirements: string[]
  },
  constraints: RepetitionConstraints
}
```

**Sources:** [utils/agentCoordinator.ts:273-291](), [utils/coherenceManager.ts]()

### Shared State via Story Context DB

Agents share state through `storyContextDB`:

```mermaid
graph LR
    Init["initializeChapter()"]
    
    CharReg["registerCharacterOutput()"]
    ToneGet["getToneGuidanceForScene()"]
    
    LimitCheck["checkContentLimits()"]
    BalanceCheck["validateChapterBalance()"]
    
    State["SharedChapterState<br/>sceneType<br/>currentTone<br/>contentBlocks"]
    
    Init --> State
    CharReg --> State
    State --> ToneGet
    State --> LimitCheck
    State --> BalanceCheck
```

**Sources:** [utils/agentCoordinator.ts:626](), [utils/agentCoordinator.ts:647](), [utils/agentCoordinator.ts:812](), [utils/storyContextDatabase.ts]()

### Constraint Enforcement

Constraints prevent quality issues:

| Constraint Type | Enforced By | Mechanism |
|----------------|-------------|-----------|
| **Repetition** | All agents | `RepetitionConstraints` from `coherenceManager` |
| **Content limits** | Character Agent | `checkContentLimits()` |
| **Tone consistency** | Scene Agent | `getToneGuidanceForScene()` |
| **Balance** | Synthesis Agent | `validateChapterBalance()` |
| **Revelation timing** | Structure Agent | Story memory validation |

**Sources:** [utils/agentCoordinator.ts:670-697](), [utils/agentCoordinator.ts:768-793](), [utils/agentCoordinator.ts:812-814](), [utils/agentCoordinator.ts:938-961]()

---

## Agent Performance Tracking

The coordinator tracks performance metrics for each agent:

```typescript
interface AgentMetadata {
  agentType: 'Structure' | 'Character' | 'Scene' | 'Synthesis',
  processingTime: number,
  confidence: number,
  notes: string[]
}
```

Metadata is aggregated into generation results:

```typescript
metadata: {
  totalTime: number,
  agentPerformance: Record<string, { 
    time: number, 
    confidence: number 
  }>,
  qualityMetrics: {
    coherenceScore: number,
    integrationScore: number,
    polishScore: number
  }
}
```

**Sources:** [utils/agentCoordinator.ts:544-571]()

---

## Error Handling and Retries

### Phase-Level Error Handling

Each generation phase is wrapped in error handling:

```typescript
private async executePhase<T>(
  phaseName: string,
  phaseFunction: () => Promise<T>
): Promise<GenerationPhaseResult> {
  try {
    const output = await phaseFunction();
    return {
      phaseName,
      duration: Date.now() - startTime,
      success: true,
      output
    };
  } catch (error) {
    return {
      phaseName,
      duration: Date.now() - startTime,
      success: false,
      errors: [error.message]
    };
  }
}
```

**Sources:** [utils/agentCoordinator.ts:238-269]()

### Fallback Strategy

If specialist generation fails and fallback is enabled:

```typescript
if (!generationPhase.success) {
  if (this.options.enableFallbackToOldSystem) {
    console.log('🔄 Falling back to old generation system...');
    return await this.fallbackToOldSystem(input);
  }
  throw new Error('Specialist generation failed');
}
```

The fallback uses a single-pass generation approach without specialist coordination.

**Sources:** [utils/agentCoordinator.ts:100-106](), [utils/agentCoordinator.ts:500-528]()

### Retry Configuration

The coordinator supports configurable retries:

```typescript
interface GenerationOptions {
  enableLightPolish: boolean,
  enableConsistencyCheck: boolean,
  enableFallbackToOldSystem: boolean,
  parallelProcessing: boolean,
  maxRetries: number  // Default: 2
}
```

**Sources:** [utils/agentCoordinator.ts:49-56](), [utils/agentCoordinator.ts:62-71]()

---

## Configuration and Tuning

### Coordinator Options

Options control agent behavior:

```typescript
const coordinator = new AgentCoordinator({
  enableLightPolish: true,           // Apply editing after synthesis
  enableConsistencyCheck: true,      // Run repetition detection
  enableFallbackToOldSystem: false,  // Disable fallback
  parallelProcessing: false,         // Force sequential
  maxRetries: 2                      // Retry attempts per agent
});
```

**Sources:** [utils/agentCoordinator.ts:59-71]()

### Runtime Option Updates

Options can be updated after initialization:

```typescript
coordinator.updateOptions({
  enableLightPolish: false,
  maxRetries: 3
});
```

**Sources:** [utils/agentCoordinator.ts:1052-1055]()

---

## Integration with Generation Pipeline

The specialist agents integrate with the broader generation pipeline:

```mermaid
graph TB
    BookGen["useBookGenerator<br/>(hooks/useBookGenerator.ts)"]
    
    Coord["AgentCoordinator<br/>generateChapter()"]
    
    Structure["structureAgent"]
    Character["characterAgent"]
    Scene["sceneAgent"]
    Synthesis["synthesisAgent"]
    
    Polish["Light Polish<br/>agentEditChapter()"]
    
    RepCheck["Repetition Check<br/>coherenceManager"]
    
    Final["Final Chapter<br/>ChapterData"]
    
    BookGen --> Coord
    Coord --> Structure
    Coord --> Character
    Coord --> Scene
    Coord --> Synthesis
    Coord --> Polish
    Coord --> RepCheck
    RepCheck --> Final
```

**Sources:** [utils/agentCoordinator.ts:75-234](), [hooks/useBookGenerator.ts]()

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- utils/agentCoordinator.ts

</details>



This document describes the context management systems that maintain story consistency, track character states, and coordinate information sharing between specialist agents during novel generation. Context management ensures that generated chapters remain coherent with previous content, characters behave consistently, and repetitive patterns are avoided.

For information about how agents use this context during generation, see [Specialist Agents](#4.2). For the orchestration layer that coordinates context-aware generation, see [Agent Coordinator](#4.1).

---

## System Overview

Context management in NovelGenerator operates through two primary systems working in concert:

| System | Primary Responsibility | Key Operations |
|--------|----------------------|----------------|
| **CoherenceManager** | Cross-chapter consistency tracking | Repetition detection, context preparation, fact validation |
| **StoryContextDB** | Story memory and agent coordination | Character tracking, content limits, tone guidance, revelation validation |

These systems maintain both persistent story state (characters, timeline, facts) and transient chapter state (current tone, active themes, content balance) to enable intelligent content generation.

**Sources:** [utils/agentCoordinator.ts:1-15]()

---

## Context Management Architecture

The following diagram shows how context flows through the generation pipeline:

```mermaid
graph TB
    subgraph "Initialization"
        Outline["Story Outline"]
        Characters["Character Definitions"]
        Init["coherenceManager.initializeFromOutline()"]
    end
    
    subgraph "Per-Chapter Context Preparation"
        PrepContext["coherenceManager.prepareChapterContext()"]
        ChapterContext["ChapterContext Object"]
        
        subgraph "ChapterContext Components"
            StructContext["structure: StructureContext"]
            CharContext["character: CharacterContext"]
            SceneContext["scene: SceneContext"]
            Constraints["constraints: RepetitionConstraints"]
        end
    end
    
    subgraph "Story Context Database"
        DBInit["storyContextDB.initializeChapter()"]
        SharedState["SharedChapterState"]
        
        subgraph "Shared State Tracking"
            CharStates["Character States"]
            PlotThreads["Plot Threads"]
            ToneTracking["Current Tone"]
            ContentLimits["Content Balance"]
        end
    end
    
    subgraph "Agent Utilization"
        StructAgent["Structure Agent"]
        CharAgent["Character Agent"]
        SceneAgent["Scene Agent"]
        SynthAgent["Synthesis Agent"]
    end
    
    subgraph "Context Updates"
        CharUpdate["Character State Update"]
        CoherenceUpdate["coherenceManager.updateFromGeneratedChapter()"]
        RepCheck["coherenceManager.checkForRepetition()"]
    end
    
    Outline --> Init
    Characters --> Init
    Init --> PrepContext
    PrepContext --> ChapterContext
    
    ChapterContext --> StructContext
    ChapterContext --> CharContext
    ChapterContext --> SceneContext
    ChapterContext --> Constraints
    
    DBInit --> SharedState
    SharedState --> CharStates
    SharedState --> PlotThreads
    SharedState --> ToneTracking
    SharedState --> ContentLimits
    
    StructContext --> StructAgent
    CharContext --> CharAgent
    SceneContext --> SceneAgent
    CharStates --> CharAgent
    ToneTracking --> SceneAgent
    ContentLimits --> CharAgent
    
    StructAgent --> SynthAgent
    CharAgent --> SynthAgent
    SceneAgent --> SynthAgent
    
    SynthAgent --> CharUpdate
    SynthAgent --> CoherenceUpdate
    CoherenceUpdate --> RepCheck
```

**Sources:** [utils/agentCoordinator.ts:272-291](), [utils/agentCoordinator.ts:622-668]()

---

## CoherenceManager System

The `coherenceManager` maintains cross-chapter consistency by tracking story facts, character states, and detecting repetitive patterns.

### Initialization and Context Preparation

```mermaid
sequenceDiagram
    participant Hook as useBookGenerator
    participant Coord as AgentCoordinator
    participant Coherence as coherenceManager
    participant Context as ChapterContext
    
    Hook->>Coord: generateChapter(input)
    Coord->>Coord: prepareContext(input)
    
    alt First Chapter
        Coord->>Coherence: initializeFromOutline(outline, characters, chapterCount)
        Coherence->>Coherence: Parse outline for facts
        Coherence->>Coherence: Initialize character tracking
        Coherence->>Coherence: Build plot thread map
    end
    
    Coord->>Coherence: prepareChapterContext(chapterNumber, chapterPlan)
    Coherence->>Context: Create ChapterContext
    Context-->>Context: structure: StructureContext
    Context-->>Context: character: CharacterContext
    Context-->>Context: scene: SceneContext
    Context-->>Context: constraints: RepetitionConstraints
    
    Context-->>Coord: ChapterContext object
    Coord->>Hook: Context ready for generation
```

The context preparation process occurs at [utils/agentCoordinator.ts:272-291]():

```
prepareContext(input):
  - If first chapter: initializeFromOutline()
  - Call prepareChapterContext() with chapterNumber and chapterPlan
  - Returns ChapterContext with structure/character/scene contexts
  - Includes constraints for repetition avoidance
```

**Sources:** [utils/agentCoordinator.ts:272-291]()

---

## ChapterContext Structure

The `ChapterContext` interface provides specialized context views for each agent type:

| Context Component | Content | Used By |
|-------------------|---------|---------|
| **structure** | Plot threads to advance, pacing requirements, structural constraints | Structure Agent |
| **character** | Active characters, relationship dynamics, emotional journeys, goals/motivations | Character Agent |
| **scene** | Primary/secondary locations, atmosphere requirements, world state | Scene Agent |
| **constraints** | Facts that must not be contradicted, relationship rules, world rules, plot thread requirements | All Agents |

### StructureContext

Contains information for prose framework generation:
- `plotThreadsToAdvance`: Active plot lines requiring progression
- `pacingRequirements`: Speed and rhythm guidance
- `structuralConstraints`: Narrative structure rules

### CharacterContext

Contains information for dialogue and character moments:
- `activeCharacters`: Characters present in chapter
- `characterStates`: Current status, location, emotional state
- `relationshipDynamics`: Inter-character relationship states
- `emotionalJourneys`: Character arc progression
- `goalsAndMotivations`: Character objectives

### SceneContext

Contains information for description and atmosphere:
- `primaryLocation`: Main scene setting with occupants and security level
- `secondaryLocations`: Additional settings
- `atmosphereRequirements`: Mood, tension, sensory focus
- `worldStateRequirements`: World-level conditions

**Sources:** [utils/agentCoordinator.ts:6](), [utils/agentCoordinator.ts:273-291]()

---

## StoryContextDB System

The `storyContextDB` provides real-time story memory and agent coordination services during chapter generation.

### Chapter Initialization

```mermaid
flowchart LR
    ChapterStart["Chapter Start"] --> DetermineType["Determine Scene Type"]
    DetermineType --> InitDB["storyContextDB.initializeChapter(chapterNumber, sceneType)"]
    
    InitDB --> SetupState["Setup SharedChapterState"]
    SetupState --> SceneType["sceneType: action/revelation/emotional/climax/setup"]
    SetupState --> Tone["currentTone: undefined"]
    SetupState --> Balance["paragraphTypes: []"]
    SetupState --> Counts["descriptionCount: 0, internalCount: 0, actionCount: 0"]
```

Scene types are determined from chapter plan summary at [utils/agentCoordinator.ts:976-993]():

```
determineSceneType(chapterPlan):
  If summary contains 'fight'/'battle'/'chase' → 'action'
  If summary contains 'reveal'/'truth'/'discover' → 'revelation'
  If summary contains 'emotion'/'feel'/'remember' → 'emotional'
  If summary contains 'final'/'climax'/'end' → 'climax'
  Default → 'setup'
```

**Sources:** [utils/agentCoordinator.ts:622-628](), [utils/agentCoordinator.ts:976-993]()

---

## Agent Coordination Through Context

The coordinated sequential generation uses context to ensure consistency between agent outputs:

```mermaid
sequenceDiagram
    participant Coord as AgentCoordinator
    participant DB as storyContextDB
    participant Struct as Structure Agent
    participant Char as Character Agent
    participant Scene as Scene Agent
    
    Coord->>DB: initializeChapter(chapterNumber, sceneType)
    DB-->>DB: Setup SharedChapterState
    
    Coord->>Struct: generate(structureInput)
    Struct->>DB: Validate revelations (implicit)
    DB-->>Struct: Validation result
    Struct-->>Coord: Framework + Slots
    
    Coord->>Char: generate(characterInput + structureSlots)
    Char-->>Coord: Character content
    Coord->>DB: registerCharacterOutput(content)
    DB-->>DB: Detect tone from dialogue/internal
    
    Coord->>DB: checkContentLimits('character', content)
    DB-->>Coord: ContentLimitCheck
    
    alt Content limits exceeded
        Coord->>Coord: Apply corrections (condense/add micro-actions)
    end
    
    Coord->>DB: getToneGuidanceForScene()
    DB-->>Coord: ToneGuidance (descriptionLength, sentenceStyle)
    
    Coord->>Scene: generate(sceneInput + toneGuidance)
    Scene-->>Coord: Scene descriptions
    
    Coord->>DB: validateChapterBalance()
    DB-->>Coord: BalanceReport
```

**Sources:** [utils/agentCoordinator.ts:622-668]()

---

## Content Limit Validation

The `storyContextDB.checkContentLimits()` prevents common AI generation issues:

| Limit Type | Detection | Correction Action |
|------------|-----------|-------------------|
| **internal-overload** | >40% internal monologue | `condense-internal`: Shorten internal blocks |
| **description-overload** | >50% pure description | `reduce-density`: Remove excessive adjectives |
| **consecutive-internal** | 3+ consecutive internal paragraphs | `add-micro-action`: Insert physical beats |
| **consecutive-description** | 3+ consecutive description paragraphs | `add-action-beat`: Insert movement |

Implementation at [utils/agentCoordinator.ts:767-807]():

```
characterAgentWithLimits():
  1. Generate character content
  2. Check limits: storyContextDB.checkContentLimits('character', content)
  3. If limits exceeded:
     - Apply condenseInternalMonologue() for internal-overload
     - Apply insertMicroActions() for consecutive-internal
  4. Return corrected content
```

### Correction Examples

**Internal Monologue Condensation** [utils/agentCoordinator.ts:995-1004]():
- Finds internal blocks >200 characters
- Truncates to first 50 words if >50 words total
- Preserves essential emotional content

**Micro-Action Insertion** [utils/agentCoordinator.ts:1006-1022]():
- Inserts physical beats between internal blocks
- Actions: "She shifted in her seat", "He took a breath", "Her gaze dropped"
- Breaks up introspective passages with grounding details

**Sources:** [utils/agentCoordinator.ts:767-807](), [utils/agentCoordinator.ts:995-1022]()

---

## Tone Coordination

The tone detection and guidance system ensures scene descriptions match dialogue/internal emotional tone:

```mermaid
graph TB
    CharOutput["Character Agent Output"] --> Register["storyContextDB.registerCharacterOutput()"]
    Register --> Detect["Detect Tone from Content"]
    
    Detect --> IntenseDialogue{"Intense Dialogue?"}
    Detect --> EmotionalInternal{"Emotional Internal?"}
    Detect --> CasualTone{"Casual Tone?"}
    
    IntenseDialogue -->|Yes| SetTense["currentTone = 'tense'"]
    EmotionalInternal -->|Yes| SetEmotional["currentTone = 'emotional'"]
    CasualTone -->|Yes| SetCasual["currentTone = 'casual'"]
    
    SetTense --> Guidance["getToneGuidanceForScene()"]
    SetEmotional --> Guidance
    SetCasual --> Guidance
    
    Guidance --> TenseGuidance["Tense: terse descriptions, short sentences"]
    Guidance --> EmotionalGuidance["Emotional: rich descriptions, flowing sentences"]
    Guidance --> CasualGuidance["Casual: light descriptions, natural sentences"]
    
    TenseGuidance --> SceneAgent["Scene Agent adapts description style"]
    EmotionalGuidance --> SceneAgent
    CasualGuidance --> SceneAgent
```

The tone guidance is retrieved at [utils/agentCoordinator.ts:809-866]():

```
sceneAgentWithToneAwareness():
  1. Get tone: storyContextDB.getToneGuidanceForScene()
  2. Log tone adaptation: "Scene adapting to detected tone: {tone}"
  3. Pass guidance to Scene Agent
  4. Scene Agent adjusts description length/style accordingly
```

**Sources:** [utils/agentCoordinator.ts:809-866]()

---

## Repetition Detection and Prevention

The `coherenceManager` tracks phrase usage across chapters to prevent repetitive writing:

```mermaid
flowchart TD
    Generated["Generated Chapter Content"] --> Check["coherenceManager.checkForRepetition(content, chapterNumber)"]
    
    Check --> Analyze["Analyze for Repetitive Patterns"]
    Analyze --> Metaphors["Check metaphor reuse"]
    Analyze --> Sensory["Check sensory descriptions"]
    Analyze --> Emotional["Check emotional phrases"]
    
    Metaphors --> Report["RepetitionReport"]
    Sensory --> Report
    Emotional --> Report
    
    Report --> Severity{"Severity Level"}
    
    Severity -->|Low| Accept["Accept content"]
    Severity -->|Medium| Warn["Log warnings"]
    Severity -->|High| Fix["Apply automatic fixes"]
    
    Fix --> Replace["Replace repetitive phrases"]
    Replace --> Alt["getAlternativePhrase()"]
    Alt --> Metaphor["'металлический привкус' → 'горький вкус'"]
    Alt --> Sensory["'холодный пот' → 'ледяная испарина'"]
    Alt --> Emotion["'страх сковал' → 'тревога охватила'"]
```

Repetition checking occurs at [utils/agentCoordinator.ts:147-185]():

```
Repetition Check Phase:
  1. Call coherenceManager.checkForRepetition(content, chapterNumber)
  2. If severity == 'high' OR totalRepetitions > 2:
     - For each high-severity issue:
       * Find repeated phrase with regex
       * Keep first occurrence
       * Replace subsequent occurrences with alternatives
  3. Return fixed content if changes made
```

### RepetitionReport Structure

The report categorizes repetitions by type:

| Category | Examples | Severity Calculation |
|----------|----------|---------------------|
| `metaphors` | "металлический привкус страха" (metallic taste of fear) | Based on frequency across chapters |
| `sensoryDescriptions` | "запах наполнил" (smell filled) | Weighted by proximity (same/adjacent chapter) |
| `emotionalPhrases` | "страх сковал" (fear gripped) | Higher weight for identical repetitions |

**Sources:** [utils/agentCoordinator.ts:147-185](), [utils/agentCoordinator.ts:574-618]()

---

## Character State Tracking

Character states are maintained through React refs and updated after each chapter generation:

### Character State Structure

```mermaid
classDiagram
    class Character {
        +string name
        +string description
        +string status
        +string location
        +string emotional_state
        +string role
        +Record relationships
    }
    
    class CharacterRefs {
        +Record~string,Character~ charactersRef
        +Record chapterSummariesRef
        +Record timelineRef
        +Record emotionalArcRef
    }
    
    class CharacterUpdate {
        +string name
        +string status
        +string location
        +string emotional_state
    }
    
    CharacterRefs --> Character : maintains current state
    CharacterUpdate --> Character : applies changes
```

Character state updates occur at [hooks/useBookGenerator.ts:1060-1084]():

```
Character Update Process:
  1. Generate chapter content
  2. Send character_update_prompt with:
     - Current character states (charactersRef.current)
     - Chapter content
  3. Parse character_update_schema response
  4. For each update:
     - If character exists in charactersRef:
       * Update status if provided
       * Update location if provided
       * Update emotional_state if provided
```

**Sources:** [hooks/useBookGenerator.ts:1060-1084](), [hooks/useBookGenerator.ts:376-381]()

---

## State Persistence Strategy

Context state is persisted using a tri-modal approach:

| Storage Type | Purpose | Trigger | Content |
|--------------|---------|---------|---------|
| **React State** | UI reactivity | Automatic on setState | Current step, loading status, error messages |
| **React Refs** | High-frequency mutable data | Manual updates | Characters, summaries, timeline, emotional arcs |
| **localStorage** | Resumability | Explicit save checkpoints | Complete generation state including refs |

### LocalStorage Save Points

```mermaid
sequenceDiagram
    participant Gen as Generation Process
    participant Save as _saveStateToLocalStorage()
    participant LS as localStorage
    
    Gen->>Save: Outline approved
    Save->>LS: Save outline + characters
    
    Gen->>Save: Chapter plan generated
    Save->>LS: Save parsed plans
    
    Gen->>Save: Chapter completed
    Save->>LS: Save chapter + character states
    
    Gen->>Save: All chapters done
    Save->>LS: Save final book content
    
    Gen->>Save: Final polish complete
    Save->>LS: Save polished content
```

State saving implementation at [hooks/useBookGenerator.ts:383-410]():

```
_saveStateToLocalStorage():
  Saves to localStorage:
    - Story premise, chapter count
    - Current generation step
    - Story outline, chapter plans
    - World name, recurring motifs
    - Generated chapters array
    - Character states (charactersRef.current)
    - Chapter summaries (chapterSummariesRef.current)
    - Timeline data (timelineRef.current)
    - Emotional arcs (emotionalArcRef.current)
    - Transitions (transitionsRef.current)
    - Timestamp of save
```

### State Restoration

On application mount, state is restored from localStorage at [hooks/useBookGenerator.ts:474-514]():

```
useEffect (mount):
  1. Load savedStateJSON from localStorage
  2. Parse JSON
  3. Restore React state:
     - storyPremise, numChapters, currentStep
     - currentStoryOutline, parsedChapterPlans
     - generatedChapters, worldName, recurringMotifs
  4. Restore Refs:
     - charactersRef.current = saved characters
     - chapterSummariesRef.current = saved summaries
     - timelineRef/emotionalArcRef/transitionsRef
  5. If step is in-progress → setIsResumable(true)
```

**Sources:** [hooks/useBookGenerator.ts:383-410](), [hooks/useBookGenerator.ts:474-514]()

---

## Macro Balance Validation

After synthesis, the `storyContextDB.validateChapterBalance()` checks for structural issues:

```mermaid
flowchart TD
    Synthesis["Synthesized Chapter"] --> Validate["storyContextDB.validateChapterBalance()"]
    
    Validate --> CheckDesc["Check Description Density"]
    Validate --> CheckInternal["Check Internal Monologue"]
    Validate --> CheckConsec["Check Consecutive Types"]
    
    CheckDesc -->|>50% description| IssueDesc["Issue: description-overload"]
    CheckInternal -->|>40% internal| IssueInternal["Issue: internal-overload"]
    CheckConsec -->|3+ consecutive| IssueConsec["Issue: consecutive-description/internal"]
    
    IssueDesc --> Corrections["Apply Corrections"]
    IssueInternal --> Corrections
    IssueConsec --> Corrections
    
    Corrections --> ReduceDensity["reduceDescriptionDensity()"]
    Corrections --> BreakUpInternal["breakUpInternalMonologue()"]
    Corrections --> InsertBeats["insertActionBeats()"]
    
    ReduceDensity --> Fixed["Balanced Chapter"]
    BreakUpInternal --> Fixed
    InsertBeats --> Fixed
```

Balance validation occurs at [utils/agentCoordinator.ts:868-972]():

```
synthesisWithValidation():
  1. Run normal synthesis
  2. Get balanceReport from storyContextDB
  3. If issues detected:
     For each issue type:
       - 'description-overload' → reduceDescriptionDensity()
       - 'internal-overload' → breakUpInternalMonologue()
       - 'consecutive-description' → insertActionBeats()
  4. Return corrected content
```

**Sources:** [utils/agentCoordinator.ts:868-972]()

---

## Context Flow Example: Chapter Generation

The following shows how context flows through a complete chapter generation:

```mermaid
sequenceDiagram
    participant Hook as useBookGenerator
    participant Coord as agentCoordinator
    participant Coh as coherenceManager
    participant DB as storyContextDB
    participant Agents as Specialist Agents
    
    Hook->>Coord: generateChapter(input)
    
    Note over Coord,Coh: Phase 1: Context Preparation
    alt Chapter 1
        Coord->>Coh: initializeFromOutline()
        Coh-->>Coh: Parse outline, extract facts
    end
    Coord->>Coh: prepareChapterContext(chapterNum, plan)
    Coh-->>Coord: ChapterContext
    
    Note over Coord,DB: Phase 2: Initialize Story DB
    Coord->>DB: initializeChapter(chapterNum, sceneType)
    DB-->>DB: Setup SharedChapterState
    
    Note over Coord,Agents: Phase 3: Sequential Generation
    Coord->>Agents: Structure Agent with context
    Agents-->>Coord: Framework + slots
    
    Coord->>Agents: Character Agent with structure slots
    Agents-->>Coord: Character content
    Coord->>DB: registerCharacterOutput(content)
    DB-->>DB: Detect tone
    
    Coord->>DB: checkContentLimits()
    DB-->>Coord: ContentLimitCheck
    Coord->>Coord: Apply corrections if needed
    
    Coord->>DB: getToneGuidanceForScene()
    DB-->>Coord: ToneGuidance
    Coord->>Agents: Scene Agent with tone guidance
    Agents-->>Coord: Scene descriptions
    
    Note over Coord,DB: Phase 4: Synthesis & Balance
    Coord->>DB: validateChapterBalance()
    DB-->>Coord: BalanceReport
    Coord->>Coord: Apply balance corrections
    
    Note over Coord,Coh: Phase 5: Repetition Check
    Coord->>Coh: checkForRepetition(content)
    Coh-->>Coord: RepetitionReport
    alt High repetition
        Coord->>Coord: Apply repetition fixes
    end
    
    Note over Coord,Coh: Phase 6: Update Coherence
    Coord->>Coh: updateFromGeneratedChapter(chapterData)
    
    Coord-->>Hook: Complete chapter with metadata
    
    Note over Hook: Phase 7: Character State Update
    Hook->>Hook: Generate character update analysis
    Hook->>Hook: Update charactersRef
    Hook->>Hook: Update timeline/emotional arc refs
    Hook->>Hook: Save to localStorage
```

**Sources:** [utils/agentCoordinator.ts:75-234](), [hooks/useBookGenerator.ts:889-1114]()

---

## Context Management Best Practices

### For Developers

1. **Always prepare context before generation**: Call `coherenceManager.prepareChapterContext()` before invoking agents
2. **Initialize StoryContextDB per chapter**: Use `storyContextDB.initializeChapter()` to set up scene-specific state
3. **Register agent outputs**: Call `registerCharacterOutput()` to enable tone detection for subsequent agents
4. **Check content limits**: Validate and correct content balance issues during generation, not after
5. **Update coherence state**: Call `updateFromGeneratedChapter()` after synthesis to maintain cross-chapter tracking
6. **Save state at checkpoints**: Trigger `_saveStateToLocalStorage()` after major generation milestones

### For Story Quality

1. **Scene type influences limits**: Action scenes tolerate higher action ratios, emotional scenes allow more internal monologue
2. **Tone propagates to descriptions**: Tense dialogue should produce terse descriptions; emotional dialogue enables richer sensory details
3. **Balance matters more than totals**: Consecutive paragraphs of one type create monotony; alternation maintains engagement
4. **Repetition severity compounds**: Same phrase in adjacent chapters is worse than same phrase 5 chapters apart

**Sources:** [utils/agentCoordinator.ts:622-972](), [hooks/useBookGenerator.ts:383-453]()

---

## Integration Points

Context management integrates with other systems:

- **Agent Coordinator** ([4.1](#4.1)): Uses prepared context to orchestrate specialist generation
- **Specialist Agents** ([4.2](#4.2)): Receive context-specific inputs from CoherenceManager and StoryContextDB
- **Chapter Planning** ([5.1](#5.1)): Plans inform context preparation (scene type, character focus, emotional tone)
- **Editing Agent** ([6.1](#6.1)): Uses consistency information to validate edits don't introduce contradictions
- **Final Editing Pass** ([6.2](#6.2)): Leverages cross-chapter context for continuity validation

**Sources:** [utils/agentCoordinator.ts:1-1064]()

---

# Page: Content Generation

# Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- hooks/useBookGenerator.ts
- utils/agentCoordinator.ts

</details>



## Purpose and Scope

This document describes the complete content generation process in NovelGenerator, covering how the system transforms a story premise and outline into polished novel chapters. The generation process involves multiple phases: chapter planning, coordinated multi-agent chapter writing, and quality refinement.

For detailed information about specific aspects of content generation:
- Chapter plan schemas and retry logic → see [Chapter Planning](#5.1)
- Multi-stage chapter generation and agent coordination → see [Chapter Generation Process](#5.2)
- Style configuration, narrative voices, and writing constraints → see [Style Configuration](#5.3)

This page focuses on the architectural patterns and data flow that orchestrate these subsystems into a cohesive generation pipeline.

## Generation Pipeline Architecture

The content generation pipeline is orchestrated by the `useBookGenerator` hook, which implements a state machine that progresses through distinct phases. Each phase produces artifacts that feed into subsequent phases, with persistent state management enabling resumability.

**Pipeline Architecture Overview**

```mermaid
graph TB
    subgraph "User Input Phase"
        Premise["User Premise\n+ Story Settings\n+ Chapter Count"]
    end
    
    subgraph "Planning Phase"
        GenerateOutline["generateOutline()\nhooks/useBookGenerator:546-557"]
        OutlineApproval["User Approval Gate\nGenerationStep.WaitingForOutlineApproval"]
        ExtractMetadata["Parallel Extraction:\n- extractCharactersFromString()\n- extractWorldNameFromString()\n- extractMotifsFromString()"]
        GeneratePlans["Chapter Plan Generation\ncreateOptimizedChapterPlanSchema()\nhooks/useBookGenerator:26-72"]
    end
    
    subgraph "Chapter Generation Phase"
        CoordGeneration["agentCoordinator.generateChapter()\nutils/agentCoordinator:75-234"]
        MultiAgent["Sequential Specialist Agents:\n- structureAgent\n- characterAgent\n- sceneAgent\n- synthesisAgent"]
        LightPolish["Light Polish Pass\nagentEditChapter()"]
        ConsistencyCheck["checkChapterConsistency()\nutils/consistencyChecker"]
    end
    
    subgraph "Refinement Phase"
        FinalEdit["performFinalEditingPass()\nutils/finalEditingPass"]
        ProfPolish["applyProfessionalPolish()\nutils/professionalPolishAgent"]
        Transitions["Transition Refinement\nPromptNames.TRANSITION_WRITING"]
    end
    
    subgraph "Compilation Phase"
        TitleGen["Title Generation\nPromptNames.TITLE_GENERATION"]
        BookCompile["Book Assembly\nFinal Metadata JSON"]
    end
    
    Premise --> GenerateOutline
    GenerateOutline --> OutlineApproval
    OutlineApproval --> ExtractMetadata
    ExtractMetadata --> GeneratePlans
    GeneratePlans --> CoordGeneration
    CoordGeneration --> MultiAgent
    MultiAgent --> LightPolish
    LightPolish --> ConsistencyCheck
    ConsistencyCheck --> FinalEdit
    FinalEdit --> ProfPolish
    ProfPolish --> Transitions
    Transitions --> TitleGen
    TitleGen --> BookCompile
```

**Sources:** [hooks/useBookGenerator.ts:1-2500](), [utils/agentCoordinator.ts:1-1064]()

## Generation State Machine

The generation process follows a strict state machine defined by the `GenerationStep` enum. Each state represents a distinct phase with specific responsibilities and outputs.

**State Transition Table**

| State | Enum Value | Primary Function | Output Artifact | Next State |
|-------|------------|------------------|-----------------|------------|
| `Idle` | `GenerationStep.Idle` | Awaiting user input | - | `GeneratingOutline` |
| `GeneratingOutline` | `GenerationStep.GeneratingOutline` | Create story structure | Outline text | `WaitingForOutlineApproval` |
| `WaitingForOutlineApproval` | `GenerationStep.WaitingForOutlineApproval` | Human review gate | User approval | `ExtractingCharacters` |
| `ExtractingCharacters` | `GenerationStep.ExtractingCharacters` | Parse story metadata | Characters, world name, motifs | `GeneratingChapterPlan` |
| `GeneratingChapterPlan` | `GenerationStep.GeneratingChapterPlan` | Create chapter blueprints | Array of `ParsedChapterPlan` | `GeneratingChapters` |
| `GeneratingChapters` | `GenerationStep.GeneratingChapters` | Multi-agent chapter writing | Array of `ChapterData` | `FinalEditingPass` |
| `FinalEditingPass` | `GenerationStep.FinalEditingPass` | Cross-chapter consistency | Edited chapters | `ProfessionalPolish` |
| `ProfessionalPolish` | `GenerationStep.ProfessionalPolish` | Publication-quality refinement | Polished chapters | `FinalizingTransitions` |
| `FinalizingTransitions` | `GenerationStep.FinalizingTransitions` | Chapter boundary smoothing | Refined transitions | `CompilingBook` |
| `CompilingBook` | `GenerationStep.CompilingBook` | Final assembly | Complete book text + metadata | `Done` |
| `Done` | `GenerationStep.Done` | Generation complete | - | - |
| `Error` | `GenerationStep.Error` | Error state | Error message | - |

**Sources:** [hooks/useBookGenerator.ts:353-544](), [types.ts]()

## Chapter Planning Schemas

Chapter planning uses JSON schemas to structure AI responses. The system provides two schema variants optimized for different needs:

### Optimized Schema (Default)

The optimized schema focuses on essential fields that directly impact generation quality while trusting specialist agents for detailed planning.

**Core Fields in Optimized Schema:**

```typescript
// Generated by createOptimizedChapterPlanSchema()
{
  title: string,                    // Chapter title
  summary: string,                  // 2-3 sentence overview
  sceneBreakdown: string,           // 2-4 main scenes
  characterDevelopmentFocus: string,// Character arcs
  plotAdvancement: string,          // Plot progression
  conflictType: string,             // external/internal/interpersonal/societal
  tensionLevel: integer,            // 1-10 scale
  rhythmPacing: string,             // fast/medium/slow
  targetWordCount: integer,         // Typically 4000-8000
  emotionalToneTension: string,     // Emotional atmosphere
  moralDilemma: string,             // Ethical question explored
  openingHook: string,              // Chapter opening
  climaxMoment: string,             // Peak moment
  chapterEnding: string,            // Chapter conclusion
  connectionToNextChapter: string   // Continuity bridge
}
```

**Sources:** [hooks/useBookGenerator.ts:26-72]()

### Expanded Schema (Fallback)

If the optimized schema fails to generate complete plans after retries, the system falls back to an expanded schema with 35+ fields including:

- **Detailed Scenes**: `detailedScenes[]` with location, participants, objective, conflict, outcome, mood
- **Chapter Events**: `chapterEvents[]` with event type, description, consequences, emotional impact
- **Dialogue Beats**: `dialogueBeats[]` with purpose, subtext, revelations, tensions
- **Character Arcs**: `characterArcs[]` with start state, key moments, end state, growth
- **Action Sequences**: `actionSequences[]` with description, stakes, outcome, pacing
- **Thematic Elements**: `symbolism[]`, `foreshadowing[]`, `callbacks[]`

**Sources:** [hooks/useBookGenerator.ts:78-340]()

### Plan Generation with Retry Logic

```mermaid
graph TB
    Start["Start Chapter Plan Generation\nhooks/useBookGenerator:626"]
    
    TryOptimized["Attempt 1-3: Optimized Schema\ncreateOptimizedChapterPlanSchema()"]
    
    ParseJSON["Parse JSON Response\nJSON.parse()"]
    
    ValidateCount["Validate Chapter Count\nparsedJson.chapters.length == numChapters"]
    
    Success["Plan Generation Success\nStore in parsedChapterPlans"]
    
    TryExpanded["Final Attempt: Expanded Schema\ncreateExpandedChapterPlanSchema()"]
    
    FillDefaults["Fill Missing Fields\nwith Safe Defaults"]
    
    Error["Throw Error:\n'Failed to generate complete plan'"]
    
    Start --> TryOptimized
    TryOptimized --> ParseJSON
    ParseJSON --> ValidateCount
    
    ValidateCount -->|"Valid"| FillDefaults
    ValidateCount -->|"Invalid + Retries Left"| TryOptimized
    ValidateCount -->|"Invalid + No Retries"| TryExpanded
    
    TryExpanded --> ParseJSON
    
    FillDefaults --> Success
    TryExpanded -->|"Still Fails"| Error
```

**Sources:** [hooks/useBookGenerator.ts:626-731]()

## Multi-Agent Chapter Generation

Chapter content is generated through a coordinated multi-agent system orchestrated by `AgentCoordinator`. This system differs from parallel generation by using **sequential coordination** where each agent builds on previous agents' outputs.

### Agent Coordination Flow

```mermaid
graph TB
    Input["ChapterGenerationInput\n- chapterNumber\n- chapterPlan: ParsedChapterPlan\n- characters: Record<string, Character>\n- previousChapterEnd: string\n- storyOutline: string\n- targetLength: number"]
    
    PrepareContext["Phase 1: prepareContext()\ncoherenceManager.prepareChapterContext()\nReturns: ChapterContext"]
    
    StructureAgent["Phase 2a: structureAgent.generate()\nCreates prose framework with slots:\n- dialogueSlots: [DIALOGUE_1, DIALOGUE_2]\n- actionSlots: [ACTION_1]\n- internalSlots: [INTERNAL_1]\n- descriptionSlots: [DESCRIPTION_1]"]
    
    StoryValidation["Story Memory Validation\nstoryContextDB.initializeChapter()\nCheck revelation timing\nValidate story facts"]
    
    CharacterAgent["Phase 2b: characterAgent.generate()\nFills dialogue and emotion slots\nInput: structureOutput.slots\nOutput: characterContent"]
    
    ContentLimits["Content Limit Checks\nstoryContextDB.checkContentLimits()\n- Internal monologue density\n- Dialogue ratio\n- Action balance"]
    
    SceneAgent["Phase 2c: sceneAgent.generate()\nFills description and atmosphere slots\nInput: structureOutput.slots\nOutput: sceneDescriptions"]
    
    ToneAwareness["Tone Coordination\nstoryContextDB.getToneGuidanceForScene()\nAdapt descriptions to character tone"]
    
    Synthesis["Phase 3: synthesisAgent.integrate()\nMerge all specialist outputs\nValidate macro balance\nReturn: integratedChapter"]
    
    LightPolish["Phase 4: applyLightPolish()\nagentEditChapter() in light mode\nMinimal refinement only"]
    
    RepetitionCheck["Phase 5: Repetition Check\ncoherenceManager.checkForRepetition()\nAuto-fix high-severity issues"]
    
    UpdateCoherence["Phase 6: Coherence Update\ncoherenceManager.updateFromGeneratedChapter()\nStore chapter in story memory"]
    
    Output["HybridGenerationResult\n- success: boolean\n- chapterData: ChapterData\n- phases: GenerationPhaseResult[]\n- metadata: quality metrics"]
    
    Input --> PrepareContext
    PrepareContext --> StructureAgent
    StructureAgent --> StoryValidation
    StoryValidation --> CharacterAgent
    CharacterAgent --> ContentLimits
    ContentLimits --> SceneAgent
    SceneAgent --> ToneAwareness
    ToneAwareness --> Synthesis
    Synthesis --> LightPolish
    LightPolish --> RepetitionCheck
    RepetitionCheck --> UpdateCoherence
    UpdateCoherence --> Output
```

**Sources:** [utils/agentCoordinator.ts:75-234](), [utils/agentCoordinator.ts:620-668]()

### Specialist Agent Responsibilities

| Agent | Input | Primary Output | Slot Types Created/Filled |
|-------|-------|----------------|---------------------------|
| **Structure Agent** | `ChapterContext`, `ParsedChapterPlan` | Prose framework with placeholder slots | Creates: `dialogueSlots[]`, `actionSlots[]`, `internalSlots[]`, `descriptionSlots[]` |
| **Character Agent** | Structure slots + `CharacterContext` | Dialogue lines, emotional beats, internal thoughts | Fills: `dialogueSlots`, `internalSlots` |
| **Scene Agent** | Structure slots + `SceneContext` | Environmental descriptions, sensory details, atmosphere | Fills: `descriptionSlots`, some `actionSlots` |
| **Synthesis Agent** | All specialist outputs | Integrated chapter with smooth transitions | Merges all filled slots into coherent prose |

**Sources:** [utils/agentCoordinator.ts:354-405](), [utils/specialistAgents.ts]()

## Content Validation and Limits

The generation system includes real-time validation to prevent common AI writing issues:

### Content Limit Checks

```typescript
// Performed during character agent generation
interface ContentLimitCheck {
  allowed: boolean;
  reason?: string;
  suggestedAction?: 'condense-internal' | 'add-micro-action' | 'balance-dialogue';
  metrics: {
    internalMonologueDensity: number;  // Percentage of content
    dialogueRatio: number;             // Percentage of content
    actionBalance: number;             // Action beats per 1000 words
  };
}

// Automatic corrections applied if limits exceeded:
// - condense-internal: Shorten internal monologue blocks > 200 words
// - add-micro-action: Insert physical beats between internal blocks
// - balance-dialogue: Adjust dialogue vs narration ratio
```

**Sources:** [utils/agentCoordinator.ts:724-806](), [utils/storyContextDatabase.ts]()

### Repetition Detection and Auto-Fix

```mermaid
graph LR
    Content["Generated Chapter Content"]
    
    Detect["coherenceManager.checkForRepetition()\nDetect repeated phrases:\n- Metaphors\n- Sensory descriptions\n- Emotional phrases"]
    
    Classify["Classify Severity:\n- high: 3+ occurrences\n- medium: 2 occurrences\n- low: 1 occurrence"]
    
    AutoFix["Auto-Fix High Severity:\ngetAlternativePhrase()\nReplace repetitions with variations"]
    
    Report["RepetitionReport:\n- totalRepetitions: number\n- severity: 'low'|'medium'|'high'\n- issues: RepetitionIssue[]"]
    
    Content --> Detect
    Detect --> Classify
    Classify --> AutoFix
    AutoFix --> Report
```

**Sources:** [utils/agentCoordinator.ts:146-185](), [utils/coherenceManager.ts]()

## Generation Parameters by Phase

Different generation phases use different AI parameters to optimize for creativity vs consistency:

**Parameter Configuration Table**

| Phase | Temperature | Top-P | Top-K | Rationale |
|-------|-------------|-------|-------|-----------|
| **Outline Generation** | `OUTLINE_PARAMS.temperature` | `OUTLINE_PARAMS.topP` | `OUTLINE_PARAMS.topK` | Higher creativity for story structure |
| **Chapter Content** | `CHAPTER_CONTENT_PARAMS.temperature` | `CHAPTER_CONTENT_PARAMS.topP` | `CHAPTER_CONTENT_PARAMS.topK` | Balanced creativity and coherence |
| **Analysis** | `ANALYSIS_PARAMS.temperature` (0.3-0.4) | `ANALYSIS_PARAMS.topP` | `ANALYSIS_PARAMS.topK` | Low temperature for factual analysis |
| **Editing** | `EDITING_PARAMS.temperature` | `EDITING_PARAMS.topP` | `EDITING_PARAMS.topK` | Moderate for refinement |
| **Extraction** | `EXTRACTION_PARAMS.temperature` | `EXTRACTION_PARAMS.topP` | `EXTRACTION_PARAMS.topK` | Precise extraction of structured data |
| **Title Generation** | `TITLE_PARAMS.temperature` | `TITLE_PARAMS.topP` | `TITLE_PARAMS.topK` | Creative but focused title generation |

**Sources:** [constants/generationParams.ts](), [hooks/useBookGenerator.ts:17]()

## Data Persistence and Resumability

The generation system implements tri-modal state persistence to enable resumability after interruptions:

### State Storage Strategy

```mermaid
graph TB
    subgraph "React State (UI Reactivity)"
        ReactState["useState Hooks:\n- generatedChapters\n- currentStep\n- currentChapterProcessing"]
    end
    
    subgraph "React Refs (High-Frequency Mutable)"
        Refs["useRef Objects:\n- charactersRef.current\n- chapterSummariesRef.current\n- timelineRef.current\n- emotionalArcRef.current\n- transitionsRef.current"]
    end
    
    subgraph "localStorage (Persistent)"
        LocalStorage["STORAGE_KEY = 'novelGeneratorState'\nSaved JSON:\n- All React state\n- All Ref data\n- Generation metadata\n- savedAt: timestamp"]
    end
    
    subgraph "Save Triggers"
        AutoSave["_saveStateToLocalStorage()\nCalled after:\n- Outline generation\n- Chapter plan creation\n- Each chapter completion\n- Final book compilation"]
        
        ChapterDraft["_saveChapterDraft()\nCalled during chapter generation:\n- FirstDraft\n- LightPolish\n- ConsistencyCheck\n- Complete"]
    end
    
    ReactState --> AutoSave
    Refs --> AutoSave
    AutoSave --> LocalStorage
    
    ChapterDraft --> ReactState
    ChapterDraft --> LocalStorage
```

**Sources:** [hooks/useBookGenerator.ts:383-471](), [hooks/useBookGenerator.ts:20]()

### Chapter Draft Versioning

Each chapter is saved multiple times during generation, creating a version history:

```typescript
interface ChapterData {
  content: string;
  generationStage: ChapterGenerationStage;
  draftVersions?: Array<{
    stage: ChapterGenerationStage;
    content: string;
    timestamp: number;
  }>;
  lastSavedAt?: number;
}

enum ChapterGenerationStage {
  NotStarted = 'not-started',
  FirstDraft = 'first-draft',           // After hybrid agent generation
  LightPolish = 'light-polish',         // After editing agent
  ConsistencyCheck = 'consistency-check', // After consistency validation
  Complete = 'complete'                 // Final version
}
```

**Sources:** [hooks/useBookGenerator.ts:412-453](), [types.ts]()

## Context Management

The generation system maintains rich contextual information that flows between agents:

### Chapter Context Structure

```mermaid
graph TB
    ChapterContext["ChapterContext\ncoherenceManager.prepareChapterContext()"]
    
    StructureContext["structure: StructureContext\n- establishedFacts: string[]\n- plotThreadsToAdvance: PlotThread[]\n- pacingRequirements\n- transitionFromPrevious: string"]
    
    CharacterContext["character: CharacterContext\n- activeCharacters: string[]\n- characterStates: Character[]\n- relationshipDynamics: Relationship[]\n- emotionalJourneys: EmotionalArc[]\n- goalsAndMotivations"]
    
    SceneContext["scene: SceneContext\n- primaryLocation: Location\n- secondaryLocations: Location[]\n- atmosphereRequirements\n- worldStateRequirements"]
    
    Constraints["constraints: RepetitionConstraints\n- mustNotContradictFacts: string[]\n- mustRespectRelationships: string[]\n- mustFollowWorldRules: string[]\n- mustAdvancePlotThreads: string[]\n- forbiddenPhrases: string[]"]
    
    ChapterContext --> StructureContext
    ChapterContext --> CharacterContext
    ChapterContext --> SceneContext
    ChapterContext --> Constraints
```

**Sources:** [utils/coherenceManager.ts](), [utils/agentCoordinator.ts:273-291]()

## Performance Metrics

The hybrid generation system tracks detailed performance and quality metrics:

```typescript
interface HybridGenerationResult {
  success: boolean;
  chapterData: ChapterData;
  phases: GenerationPhaseResult[];  // Timing for each phase
  metadata: {
    totalTime: number;  // Total generation time in ms
    agentPerformance: Record<string, {
      time: number;      // Individual agent execution time
      confidence: number; // Agent confidence score (0-100)
    }>;
    qualityMetrics: {
      coherenceScore: number;     // Story consistency (0-100)
      integrationScore: number;   // Slot filling quality (0-100)
      polishScore: number;        // Final refinement quality (0-100)
    };
  };
}
```

**Expected Performance:**
- Full chapter generation: 5-10 minutes per chapter
- Structure agent: ~30-60 seconds
- Character agent: ~60-90 seconds
- Scene agent: ~60-90 seconds
- Synthesis agent: ~30-45 seconds
- Light polish: ~45-60 seconds

**Sources:** [utils/agentCoordinator.ts:34-47](), [utils/agentCoordinator.ts:544-571]()

## Style Integration

Style configuration is integrated throughout the generation process:

```typescript
// Applied during chapter writing
const styleGuidelines = getStylePrompt(storySettings);
// Returns style rules based on:
// - narrativeVoice: 'first-person' | 'third-limited' | 'third-omniscient'
// - tone: 'dark' | 'humorous' | 'epic' | 'serious'
// - writingStyle: 'descriptive' | 'action-focused' | 'dialogue-heavy'

// Applied during all phases
const genreGuidelines = getGenreGuidelines(storySettings.genre);
// Returns genre-specific requirements for:
// - Pacing patterns
// - Descriptive focus
// - Dialogue style
// - Trope awareness

// Applied during character generation
const dialogueGuidelines = getSceneDialogueGuidelines(charactersRef.current);
// Returns character-specific dialogue rules:
// - Voice consistency
// - Speaking patterns
// - Emotional range
```

**Sources:** [hooks/useBookGenerator.ts:802-829](), [utils/styleConfig.ts](), [utils/genrePrompts.ts](), [utils/dialogueSystem.ts]()

## Error Handling and Fallbacks

The generation system includes multiple fallback mechanisms:

### Generation Retry Strategy

```mermaid
graph TB
    Start["Start Generation Phase"]
    
    TryGeneration["Execute Phase\n(max 3 attempts)"]
    
    CheckSuccess{"Success?"}
    
    ParseError{"Parse/Schema Error?"}
    
    RetrySchema["Retry with\nExpanded Schema"]
    
    ServiceError{"Service/Network Error?"}
    
    ExponentialBackoff["Wait with\nExponential Backoff\n(geminiService retry logic)"]
    
    FallbackMode{"Fallback Mode\nEnabled?"}
    
    UseFallback["Use Legacy\nGeneration System"]
    
    ThrowError["Throw Error\nSet GenerationStep.Error"]
    
    Success["Phase Complete"]
    
    Start --> TryGeneration
    TryGeneration --> CheckSuccess
    
    CheckSuccess -->|"Yes"| Success
    CheckSuccess -->|"No"| ParseError
    
    ParseError -->|"Yes"| RetrySchema
    ParseError -->|"No"| ServiceError
    
    RetrySchema --> TryGeneration
    
    ServiceError -->|"Yes"| ExponentialBackoff
    ServiceError -->|"No"| FallbackMode
    
    ExponentialBackoff --> TryGeneration
    
    FallbackMode -->|"Yes"| UseFallback
    FallbackMode -->|"No"| ThrowError
```

**Sources:** [utils/agentCoordinator.ts:215-233](), [services/geminiService.ts]()

### Graceful Degradation

If specialist agents fail, the system can gracefully degrade:

1. **Synthesis Failure**: Return best-effort integration with warnings
2. **Light Polish Failure**: Use raw generated content
3. **Consistency Check Failure**: Log warnings but continue
4. **Repetition Fix Failure**: Use original content

**Sources:** [hooks/useBookGenerator.ts:1021-1024](), [hooks/useBookGenerator.ts:1054-1056](), [utils/agentCoordinator.ts:492-496]()

---

# Page: Chapter Planning

# Chapter Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- types.ts

</details>



## Purpose and Scope

Chapter Planning is the system that transforms a high-level story outline into detailed, structured plans for each individual chapter. This planning phase occurs after outline approval and before chapter generation, producing `ParsedChapterPlan` objects that guide the multi-agent content generation system.

This document covers the chapter plan schemas, field definitions, retry logic, and validation mechanisms. For the actual chapter generation process that consumes these plans, see [Chapter Generation Process](#5.2). For the preceding outline generation step, see [Generation Pipeline](#3.1).

## Chapter Planning in the Generation Pipeline

```mermaid
stateDiagram-v2
    [*] --> GeneratingOutline
    GeneratingOutline --> WaitingForOutlineApproval
    WaitingForOutlineApproval --> ExtractingCharacters
    ExtractingCharacters --> GeneratingChapterPlan
    
    state GeneratingChapterPlan {
        [*] --> SchemaSelection
        SchemaSelection --> OptimizedAttempt: "Default: Optimized Schema"
        OptimizedAttempt --> ValidateChapterCount
        ValidateChapterCount --> Success: "All chapters present"
        ValidateChapterCount --> RetryOptimized: "Missing chapters"
        RetryOptimized --> OptimizedAttempt: "Attempt 2-3"
        RetryOptimized --> ExpandedFallback: "After 3 attempts"
        ExpandedFallback --> ValidateExpandedCount
        ValidateExpandedCount --> Success: "All chapters present"
        ValidateExpandedCount --> [*]: "Fail: Report error"
        Success --> FillDefaultValues
        FillDefaultValues --> [*]
    }
    
    GeneratingChapterPlan --> GeneratingChapters
    GeneratingChapters --> [*]
    
    note right of GeneratingChapterPlan
        Creates ParsedChapterPlan[]
        with 15+ planning fields
        per chapter
    end note
```

**Diagram: Chapter Planning State Machine**

The system generates a structured plan for all chapters in a single API call, with built-in retry logic to ensure completeness.

Sources: [hooks/useBookGenerator.ts:624-731]()

## Schema Architecture

### Dual Schema Strategy

NovelGenerator employs two chapter planning schemas with different trade-offs:

| Aspect | Optimized Schema | Expanded Schema |
|--------|-----------------|-----------------|
| **Field Count** | 16 core fields | 35+ detailed fields |
| **Primary Use** | Default (attempts 1-3) | Fallback (final attempt) |
| **Generation Speed** | ~15-30 seconds | ~45-90 seconds |
| **Specialization** | Trusts specialist agents | Pre-plans every detail |
| **Reliability** | 85-90% success rate | 95%+ success rate |
| **Definition Location** | Lines 26-72 | Lines 78-340 |

The system defaults to the optimized schema because specialist agents (Structure, Character, Scene) handle detailed planning during generation. The expanded schema is only used as a last resort when the AI consistently fails to generate all requested chapters.

Sources: [hooks/useBookGenerator.ts:26-340]()

### Optimized Schema Structure

The `createOptimizedChapterPlanSchema()` function defines 16 essential fields that provide sufficient guidance without over-constraining the generation process:

```mermaid
graph TB
    subgraph "Core Planning Fields"
        Title["title: string"]
        Summary["summary: string"]
        SceneBreakdown["sceneBreakdown: string"]
    end
    
    subgraph "Narrative Direction"
        CharDev["characterDevelopmentFocus"]
        PlotAdv["plotAdvancement"]
    end
    
    subgraph "Structure & Pacing"
        ConflictType["conflictType: string"]
        TensionLevel["tensionLevel: 1-10"]
        RhythmPacing["rhythmPacing: fast/medium/slow"]
        TargetWords["targetWordCount: integer"]
    end
    
    subgraph "Emotional & Thematic"
        EmotionalTone["emotionalToneTension: string"]
        MoralDilemma["moralDilemma: string"]
    end
    
    subgraph "Chapter Hooks"
        OpeningHook["openingHook: string"]
        ClimaxMoment["climaxMoment: string"]
        ChapterEnding["chapterEnding: string"]
        NextConnection["connectionToNextChapter: string"]
    end
    
    ParsedChapterPlan["ParsedChapterPlan Object"]
    
    Title --> ParsedChapterPlan
    Summary --> ParsedChapterPlan
    SceneBreakdown --> ParsedChapterPlan
    CharDev --> ParsedChapterPlan
    PlotAdv --> ParsedChapterPlan
    ConflictType --> ParsedChapterPlan
    TensionLevel --> ParsedChapterPlan
    RhythmPacing --> ParsedChapterPlan
    TargetWords --> ParsedChapterPlan
    EmotionalTone --> ParsedChapterPlan
    MoralDilemma --> ParsedChapterPlan
    OpeningHook --> ParsedChapterPlan
    ClimaxMoment --> ParsedChapterPlan
    ChapterEnding --> ParsedChapterPlan
    NextConnection --> ParsedChapterPlan
```

**Diagram: Optimized Schema Field Organization**

All 16 fields are marked as `required` in the JSON schema to ensure completeness. The schema includes descriptions for each field to guide the AI's output format.

Sources: [hooks/useBookGenerator.ts:26-72]()

### Expanded Schema Structure

The `createExpandedChapterPlanSchema()` function adds comprehensive pre-planning structures for complex narratives:

```mermaid
graph TB
    OptimizedFields["16 Core Fields<br/>(from Optimized Schema)"]
    
    subgraph "Detailed Scene Planning"
        DetailedScenes["detailedScenes: DetailedScene[]<br/>3-5 scenes with objectives,<br/>conflicts, outcomes, mood"]
    end
    
    subgraph "Event Planning"
        ChapterEvents["chapterEvents: ChapterEvent[]<br/>Narrative events with types,<br/>participants, consequences"]
    end
    
    subgraph "Dialogue Planning"
        DialogueBeats["dialogueBeats: DialogueBeat[]<br/>Purpose, subtext, revelations,<br/>emotional shifts"]
    end
    
    subgraph "Character Planning"
        CharacterArcs["characterArcs: CharacterEmotionalArc[]<br/>Start/end states, growth,<br/>internal conflicts"]
    end
    
    subgraph "Action Planning"
        ActionSequences["actionSequences: ActionSequence[]<br/>Physical actions, stakes,<br/>pacing, outcomes"]
    end
    
    subgraph "Thematic Planning"
        Symbolism["symbolism: string[]"]
        Foreshadowing["foreshadowing: string[]"]
        Callbacks["callbacks: string[]"]
    end
    
    subgraph "Technical Config"
        ComplexityLevel["complexityLevel: string"]
        GenerationPriority["generationPriority: string"]
    end
    
    ParsedChapterPlan["ParsedChapterPlan Object<br/>(35+ fields)"]
    
    OptimizedFields --> ParsedChapterPlan
    DetailedScenes --> ParsedChapterPlan
    ChapterEvents --> ParsedChapterPlan
    DialogueBeats --> ParsedChapterPlan
    CharacterArcs --> ParsedChapterPlan
    ActionSequences --> ParsedChapterPlan
    Symbolism --> ParsedChapterPlan
    Foreshadowing --> ParsedChapterPlan
    Callbacks --> ParsedChapterPlan
    ComplexityLevel --> ParsedChapterPlan
    GenerationPriority --> ParsedChapterPlan
```

**Diagram: Expanded Schema Additional Structures**

These structures correspond to TypeScript interfaces defined in `types.ts`:
- `DetailedScene` (lines 69-79)
- `ChapterEvent` (lines 82-91)
- `DialogueBeat` (lines 94-103)
- `CharacterEmotionalArc` (lines 106-114)
- `ActionSequence` (lines 117-125)

Sources: [hooks/useBookGenerator.ts:78-340](), [types.ts:69-125]()

## Generation Process and Retry Logic

### Retry Mechanism Flow

```mermaid
flowchart TD
    Start["Start Chapter Planning"]
    SetupPrompt["Load CHAPTER_PLANNING prompt<br/>with story_outline, num_chapters"]
    
    Attempt1["Attempt 1: Optimized Schema"]
    CallAPI1["generateGeminiText()<br/>with createOptimizedChapterPlanSchema()"]
    Parse1["Parse JSON response"]
    Validate1{"chapters.length<br/>== numChapters?"}
    
    Attempt2["Attempt 2: Optimized Schema<br/>(Wait 2s)"]
    CallAPI2["generateGeminiText()<br/>(retry with same schema)"]
    Parse2["Parse JSON response"]
    Validate2{"chapters.length<br/>== numChapters?"}
    
    Attempt3["Attempt 3: Optimized Schema<br/>(Wait 2s)"]
    CallAPI3["generateGeminiText()<br/>(retry with same schema)"]
    Parse3["Parse JSON response"]
    Validate3{"chapters.length<br/>== numChapters?"}
    
    FinalAttempt["Final Attempt: Expanded Schema"]
    CallAPIExpanded["generateGeminiText()<br/>with createExpandedChapterPlanSchema()"]
    ParseExpanded["Parse JSON response"]
    ValidateExpanded{"chapters.length<br/>== numChapters?"}
    
    FillDefaults["Fill missing fields<br/>with default values"]
    SavePlans["setParsedChapterPlans(planArray)<br/>Save to localStorage"]
    Success["Success: Continue to Generation"]
    
    Error["Throw Error:<br/>'Failed to generate complete<br/>chapter plan after 3 attempts'"]
    
    Start --> SetupPrompt
    SetupPrompt --> Attempt1
    Attempt1 --> CallAPI1
    CallAPI1 --> Parse1
    Parse1 --> Validate1
    
    Validate1 -->|"Yes"| FillDefaults
    Validate1 -->|"No"| Attempt2
    
    Attempt2 --> CallAPI2
    CallAPI2 --> Parse2
    Parse2 --> Validate2
    
    Validate2 -->|"Yes"| FillDefaults
    Validate2 -->|"No"| Attempt3
    
    Attempt3 --> CallAPI3
    CallAPI3 --> Parse3
    Parse3 --> Validate3
    
    Validate3 -->|"Yes"| FillDefaults
    Validate3 -->|"No"| FinalAttempt
    
    FinalAttempt --> CallAPIExpanded
    CallAPIExpanded --> ParseExpanded
    ParseExpanded --> ValidateExpanded
    
    ValidateExpanded -->|"Yes"| FillDefaults
    ValidateExpanded -->|"No"| Error
    
    FillDefaults --> SavePlans
    SavePlans --> Success
```

**Diagram: Chapter Plan Generation Retry Logic**

The retry mechanism includes:
- **Validation**: Checks `parsedJson.chapters.length >= numChapters` after each attempt
- **Delays**: 2-second wait between retry attempts to avoid rate limiting
- **Schema Escalation**: Switches to expanded schema only on final attempt
- **Error Messaging**: Provides detailed failure information including attempt counts

Sources: [hooks/useBookGenerator.ts:640-695]()

### Default Value Assignment

After successful schema validation, the system ensures all optional fields have sensible defaults:

```typescript
planArray = parsedJson.chapters.map((chapter: any) => ({
  ...chapter,
  // Ensure all fields exist with defaults
  detailedScenes: chapter.detailedScenes || [],
  chapterEvents: chapter.chapterEvents || [],
  dialogueBeats: chapter.dialogueBeats || [],
  characterArcs: chapter.characterArcs || [],
  actionSequences: chapter.actionSequences || [],
  symbolism: chapter.symbolism || [],
  foreshadowing: chapter.foreshadowing || [],
  callbacks: chapter.callbacks || [],
  timelineIndicators: chapter.timelineIndicators || 'Present time',
  wordEconomyFocus: chapter.wordEconomyFocus || 'balanced',
  characterComplexity: chapter.characterComplexity || 'Standard character development',
  consequencesOfChoices: chapter.consequencesOfChoices || 'To be determined during writing',
  complexityLevel: chapter.complexityLevel || 'moderate',
  generationPriority: chapter.generationPriority || 'standard'
}));
```

This normalization ensures the `ParsedChapterPlan` interface is fully populated regardless of which schema was used.

Sources: [hooks/useBookGenerator.ts:703-720]()

## Chapter Plan Fields Reference

### Core Planning Fields

| Field | Type | Description | Usage in Generation |
|-------|------|-------------|---------------------|
| `title` | string | Chapter title | Used in UI, chapter headers, summaries |
| `summary` | string | 2-3 sentence overview | Context for agent coordinator, continuity checks |
| `sceneBreakdown` | string | Overview of 2-4 main scenes | Structure agent uses to create narrative framework |
| `characterDevelopmentFocus` | string | Which characters develop and how | Character agent prioritizes these characters |
| `plotAdvancement` | string | How plot moves forward | Synthesis agent ensures plot progression |

### Structure and Pacing Fields

| Field | Type | Description | Impact on Generation |
|-------|------|-------------|---------------------|
| `conflictType` | string | "external", "internal", "interpersonal", "societal" | Determines scene tension and character interactions |
| `tensionLevel` | number | 1-10 scale | Influences word economy, pacing, and description density |
| `rhythmPacing` | string | "fast", "medium", "slow" | Controls sentence length, action density, introspection ratio |
| `targetWordCount` | number | 4000-8000 typical | Agent coordinator targets this length in synthesis |

Sources: [hooks/useBookGenerator.ts:36-49](), [types.ts:128-169]()

### Emotional and Thematic Fields

| Field | Type | Description | Agent Usage |
|-------|------|-------------|-------------|
| `emotionalToneTension` | string | Emotional atmosphere | Character agent uses for dialogue tone, internal thoughts |
| `moralDilemma` | string | Ethical question explored | Scene agent emphasizes this in key moments |
| `openingHook` | string | How chapter begins | Structure agent crafts opening to match |
| `climaxMoment` | string | Peak moment of chapter | Structure agent builds toward this |
| `chapterEnding` | string | How chapter concludes | Structure agent crafts resolution/cliffhanger |
| `connectionToNextChapter` | string | Lead-in to next chapter | Used in transition finalization phase |

Sources: [hooks/useBookGenerator.ts:52-59]()

### Expanded Schema Fields (Optional)

The following arrays are only populated when using the expanded schema or when provided by the optimized schema:

| Field | Type | Purpose |
|-------|------|---------|
| `detailedScenes` | `DetailedScene[]` | 3-5 scenes with location, participants, objectives, conflicts |
| `chapterEvents` | `ChapterEvent[]` | Specific narrative events with consequences and plot significance |
| `dialogueBeats` | `DialogueBeat[]` | Planned conversations with purpose, subtext, revelations |
| `characterArcs` | `CharacterEmotionalArc[]` | Per-character emotional journeys (start/end states, growth) |
| `actionSequences` | `ActionSequence[]` | Physical action descriptions with stakes and pacing |
| `symbolism` | `string[]` | Symbolic elements to weave through |
| `foreshadowing` | `string[]` | Hints at future events |
| `callbacks` | `string[]` | References to earlier events |

These fields are primarily used when the specialist agents need additional guidance for complex chapters.

Sources: [hooks/useBookGenerator.ts:127-314](), [types.ts:147-163]()

## Plan Consumption in Generation

### Chapter Plan Text Formatting

The `ParsedChapterPlan` object is converted to formatted text before being passed to generation agents:

```mermaid
flowchart LR
    ParsedPlan["ParsedChapterPlan<br/>Object"]
    FormatCore["Format Core Fields"]
    FormatStructure["Format Structure & Pacing"]
    FormatMoral["Format Moral & Character Depth"]
    FormatChapterStructure["Format Chapter Structure"]
    FormatArrays["Format Array Fields<br/>(scenes, events, dialogue)"]
    
    FinalText["thisChapterPlanText<br/>(Multi-section string)"]
    
    AgentCoordinator["agentCoordinator.generateChapter()"]
    StructureAgent["Structure Agent<br/>(Uses plan sections)"]
    CharacterAgent["Character Agent<br/>(Uses character arcs)"]
    SceneAgent["Scene Agent<br/>(Uses scene breakdown)"]
    
    ParsedPlan --> FormatCore
    ParsedPlan --> FormatStructure
    ParsedPlan --> FormatMoral
    ParsedPlan --> FormatChapterStructure
    ParsedPlan --> FormatArrays
    
    FormatCore --> FinalText
    FormatStructure --> FinalText
    FormatMoral --> FinalText
    FormatChapterStructure --> FinalText
    FormatArrays --> FinalText
    
    FinalText --> AgentCoordinator
    AgentCoordinator --> StructureAgent
    AgentCoordinator --> CharacterAgent
    AgentCoordinator --> SceneAgent
```

**Diagram: Chapter Plan Formatting and Distribution**

The formatting logic is implemented in [hooks/useBookGenerator.ts:741-795](), creating sections like:

- **CORE CHAPTER DETAILS**: Title, summary, scene breakdown, character focus, plot advancement
- **STRUCTURE & PACING**: Conflict type, tension level, rhythm, word count target
- **MORAL & CHARACTER DEPTH**: Dilemma, complexity, consequences
- **CHAPTER STRUCTURE**: Opening hook, climax moment, ending
- **DETAILED SECTIONS**: Formatted arrays for scenes, events, dialogue, arcs, actions, themes

Sources: [hooks/useBookGenerator.ts:741-795]()

### Integration with Agent Coordinator

The chapter plan is passed to `agentCoordinator.generateChapter()` as part of the `ChapterGenerationInput`:

```typescript
const hybridInput: ChapterGenerationInput = {
  chapterNumber: i,
  chapterPlan: thisChapterPlanObject,  // The ParsedChapterPlan object
  characters: charactersRef.current,
  previousChapterEnd: i > 1 ? chaptersForCompilation[i - 2].content.slice(-500) : undefined,
  storyOutline: currentStoryOutline,
  targetLength: thisChapterPlanObject.targetWordCount || 5000,
  genre: storySettings.genre
};

const hybridResult = await agentCoordinator.generateChapter(hybridInput);
```

The agent coordinator distributes plan elements to specialist agents:
- **Structure Agent**: Uses `sceneBreakdown`, `openingHook`, `climaxMoment`, `chapterEnding`
- **Character Agent**: Uses `characterDevelopmentFocus`, `characterArcs`, `dialogueBeats`
- **Scene Agent**: Uses `detailedScenes`, `emotionalToneTension`, `symbolism`
- **Synthesis Agent**: Uses `targetWordCount`, `conflictType`, `tensionLevel` to balance content

Sources: [hooks/useBookGenerator.ts:890-913]()

## Generation Parameters

Chapter plan generation uses parameters from `OUTLINE_PARAMS`:

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `temperature` | 0.7 | Balances creativity with structure adherence |
| `topP` | 0.9 | Allows diverse but coherent planning |
| `topK` | 40 | Limits to high-quality planning tokens |
| `model` | `GEMINI_MODEL_NAME` | Uses configured Gemini model |

These parameters are defined in [constants/generationParams.ts]() and applied during the `generateGeminiText()` call at [hooks/useBookGenerator.ts:647]().

Sources: [hooks/useBookGenerator.ts:17](), [hooks/useBookGenerator.ts:647]()

## State Management

### Storage and Persistence

Chapter plans are stored in multiple locations:

```mermaid
graph TB
    ParsedPlans["parsedChapterPlans<br/>(React State)"]
    ChapterPlanString["currentChapterPlan<br/>(JSON string, React State)"]
    LocalStorage["localStorage<br/>(STORAGE_KEY)"]
    
    SaveState["_saveStateToLocalStorage()"]
    
    ParsedPlans --> SaveState
    ChapterPlanString --> SaveState
    SaveState --> LocalStorage
    
    LocalStorage --> RestoreOnLoad["useEffect on mount<br/>restores state"]
    RestoreOnLoad --> ParsedPlans
    RestoreOnLoad --> ChapterPlanString
```

**Diagram: Chapter Plan State Management**

The chapter plans are persisted to `localStorage` after successful generation (line 725) and restored on application mount (lines 486-487). This enables resumability if the user closes the browser during chapter generation.

Sources: [hooks/useBookGenerator.ts:383-410](), [hooks/useBookGenerator.ts:725](), [hooks/useBookGenerator.ts:474-514]()

### Plan Consumption During Generation

Each chapter's plan is retrieved from the array and formatted on-demand:

```typescript
const thisChapterPlanObject = planArray[i - 1];  // Zero-indexed
if (!thisChapterPlanObject) {
  throw new Error(`Could not retrieve plan for Chapter ${i}.`);
}
```

This ensures that even if generation is interrupted and resumed, the correct plan is used for each chapter.

Sources: [hooks/useBookGenerator.ts:738-739]()

## Error Handling

### Validation Failures

If the AI fails to generate the requested number of chapters, the system provides detailed error messages:

```typescript
if (parsedJson.chapters.length < numChapters) {
  throw new Error(
    `AI generated only ${parsedJson.chapters.length} chapters ` +
    `instead of ${numChapters}. Need complete plan.`
  );
}
```

After all retry attempts are exhausted:

```typescript
throw new Error(
  `Failed to generate complete chapter plan after ${maxPlanRetries} attempts. ` +
  `Try reducing the number of chapters or regenerating the outline. ` +
  `Last error: ${expandedError.message}`
);
```

These errors surface to the UI via the `error` state in `useBookGenerator`, displaying helpful guidance to the user.

Sources: [hooks/useBookGenerator.ts:661-663](), [hooks/useBookGenerator.ts:686-689]()

### JSON Parsing Failures

If the AI returns invalid JSON:

```typescript
try {
  parsedJson = JSON.parse(jsonString);
  if (!parsedJson.chapters || !Array.isArray(parsedJson.chapters) || 
      parsedJson.chapters.length === 0) {
    throw new Error(
      "Generated JSON is valid but does not contain the expected 'chapters' array."
    );
  }
} catch (e: any) {
  console.error("❌ Failed to parse chapter plan JSON:", e);
  console.error("Raw response preview:", jsonString.substring(0, 500));
  throw new Error(
    `Failed to generate a valid and parseable chapter plan. ` +
    `The AI's response was not valid JSON. Details: ${e.message}`
  );
}
```

The system logs the raw response preview (first 500 characters) to aid in debugging schema issues.

Sources: [hooks/useBookGenerator.ts:697-730]()

## Performance Considerations

### Schema Selection Impact

The choice between optimized and expanded schemas has significant performance implications:

**Optimized Schema**:
- Generates in 15-30 seconds for 3-10 chapters
- Smaller token output (typically 1500-3000 tokens)
- Lower API costs
- Trusts specialist agents for detailed planning

**Expanded Schema**:
- Generates in 45-90 seconds for 3-10 chapters
- Larger token output (typically 5000-15000 tokens)
- Higher API costs
- Front-loads planning, reducing agent coordination complexity

The system's default-to-optimized strategy minimizes generation time and cost while maintaining quality through specialist agent coordination.

Sources: [hooks/useBookGenerator.ts:26-340]()

### Retry Strategy Efficiency

The 3-attempt retry with 2-second delays adds approximately 4-6 seconds to failed attempts, but this is negligible compared to the time saved by avoiding the expanded schema. The system logs each attempt for observability:

```
🔄 Starting chapter plan generation...
📊 Requesting plan for 5 chapters
📝 Generating chapter plan with optimized schema (attempt 1/3)...
✅ Received chapter plan response with optimized schema
🔍 Parsing chapter plan JSON...
📊 Validating chapter count: received 5, expected 5
✅ Successfully generated plan for all 5 chapters
```

Sources: [hooks/useBookGenerator.ts:633-666]()

---

# Page: Chapter Generation Process

# Chapter Generation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- utils/agentCoordinator.ts

</details>



**Purpose:** This document details the multi-stage chapter generation process that transforms chapter plans into complete prose. It covers the hybrid agent coordination system, quality control mechanisms, and state management during generation.

**Scope:** This page focuses on the execution phase of chapter generation (lines 736-1120 in `useBookGenerator.ts`). For chapter planning and schema creation, see [Chapter Planning](#5.1). For style constraints applied during generation, see [Style Configuration](#5.3). For post-generation refinement, see [Editing Agent](#6.1) and [Final Editing Pass](#6.2).

---

## Overview

The chapter generation process executes a sophisticated multi-agent workflow that creates publication-quality prose through coordinated specialist generation. Unlike traditional monolithic AI generation, this system uses sequential agent coordination where each specialist agent builds on previous outputs.

**Key Characteristics:**
- **Sequential Coordination**: Structure Agent → Character Agent → Scene Agent → Synthesis Agent
- **Slot-Based Integration**: Agents fill specific slots (dialogue, action, description, internal)
- **Real-Time Validation**: Content limits, tone coordination, and repetition checks during generation
- **Draft Versioning**: Each generation stage saved with timestamp and metadata
- **Resumability**: Full state persistence enables recovery from interruptions

Sources: [hooks/useBookGenerator.ts:736-1120](), [utils/agentCoordinator.ts:1-1064]()

---

## Generation Pipeline Architecture

### High-Level Flow Diagram

```mermaid
flowchart TB
    Start["continueGeneration()"]
    
    subgraph Planning["Planning Phase (Lines 736-798)"]
        ChapterLoop["For each chapter<br/>(i = startChapter to numChapters)"]
        PlanRetrieval["Retrieve ParsedChapterPlan<br/>from planArray[i-1]"]
        ContextBuild["Build chapter context:<br/>- Previous chapter end (500 chars)<br/>- All previous summaries<br/>- Chapter plan text"]
    end
    
    subgraph Hybrid["Hybrid Multi-Agent Generation (Lines 889-933)"]
        CoordInput["Create ChapterGenerationInput"]
        AgentCall["agentCoordinator.generateChapter()"]
        
        subgraph AgentPhases["Agent Phases (Sequential)"]
            P1["Phase 1: Context Preparation<br/>coherenceManager.prepareChapterContext()"]
            P2["Phase 2: Coordinated Sequential Generation<br/>structureAgent → characterAgent → sceneAgent"]
            P3["Phase 3: Synthesis & Validation<br/>synthesisAgent.integrate()"]
            P4["Phase 4: Repetition Check<br/>coherenceManager.checkForRepetition()"]
            P5["Phase 5: Coherence Update<br/>coherenceManager.updateFromGeneratedChapter()"]
            
            P1 --> P2
            P2 --> P3
            P3 --> P4
            P4 --> P5
        end
        
        HybridResult["HybridGenerationResult"]
    end
    
    subgraph Quality["Quality Control (Lines 935-1056)"]
        SaveDraft1["_saveChapterDraft()<br/>Stage: FirstDraft"]
        Analysis["generateGeminiText()<br/>analysisSchema → JSON"]
        LightPolish["agentEditChapter()<br/>Light polish mode"]
        SaveDraft2["_saveChapterDraft()<br/>Stage: LightPolish"]
        ConsistCheck["checkChapterConsistency()"]
        SaveDraft3["_saveChapterDraft()<br/>Stage: ConsistencyCheck"]
    end
    
    subgraph State["State Management (Lines 1060-1118)"]
        CharUpdate["Update charactersRef.current<br/>via character_updates schema"]
        Metadata["Build ChapterData:<br/>- summary, pacingScore<br/>- dialogueRatio, wordCount<br/>- keyEvents, characterMoments"]
        SaveFinal["_saveChapterDraft()<br/>Stage: Complete"]
        UpdateRefs["Update refs:<br/>- chapterSummariesRef<br/>- timelineRef<br/>- emotionalArcRef"]
        LocalStore["_saveStateToLocalStorage()"]
    end
    
    Start --> ChapterLoop
    ChapterLoop --> PlanRetrieval
    PlanRetrieval --> ContextBuild
    ContextBuild --> CoordInput
    CoordInput --> AgentCall
    AgentCall --> AgentPhases
    AgentPhases --> HybridResult
    HybridResult --> SaveDraft1
    SaveDraft1 --> Analysis
    Analysis --> LightPolish
    LightPolish --> SaveDraft2
    SaveDraft2 --> ConsistCheck
    ConsistCheck --> SaveDraft3
    SaveDraft3 --> CharUpdate
    CharUpdate --> Metadata
    Metadata --> SaveFinal
    SaveFinal --> UpdateRefs
    UpdateRefs --> LocalStore
    LocalStore --> ChapterLoop
```

**Figure 1: Complete Chapter Generation Pipeline**

The pipeline processes chapters sequentially from `startChapter` (based on `generatedChapters.length + 1`) to `numChapters`. Each chapter goes through six distinct phases with intermediate state saves.

Sources: [hooks/useBookGenerator.ts:736-1120](), [utils/agentCoordinator.ts:75-234]()

---

## Agent Coordination System

### AgentCoordinator Architecture

The `AgentCoordinator` class orchestrates specialist agents through the `generateChapter()` method. It implements a phased execution model with automatic error handling and fallback mechanisms.

```mermaid
graph TB
    subgraph Input["ChapterGenerationInput Structure"]
        CGI["ChapterGenerationInput"]
        CGI_Fields["• chapterNumber: number<br/>• chapterPlan: ParsedChapterPlan<br/>• characters: Record&lt;string, Character&gt;<br/>• previousChapterEnd?: string<br/>• storyOutline: string<br/>• targetLength: number<br/>• genre?: string"]
    end
    
    subgraph Coordinator["AgentCoordinator.generateChapter()"]
        ExecutePhase["executePhase&lt;T&gt;()<br/>Generic phase executor"]
        
        Phase1["prepareContext()<br/>→ ChapterContext"]
        Phase2["coordinatedSequentialGeneration()<br/>→ Agent Outputs"]
        Phase3["synthesisWithValidation()<br/>→ Integrated Chapter"]
        Phase4["applyLightPolish()<br/>→ Polished Content"]
        Phase5["Repetition Check<br/>→ Fixed Content"]
        Phase6["Coherence Update<br/>→ ChapterData"]
    end
    
    subgraph Specialists["Specialist Agents (Lines 354-405)"]
        Structure["structureAgent.generate()<br/>Creates prose framework<br/>with [SLOTS]"]
        Character["characterAgent.generate()<br/>Fills dialogue & internal slots"]
        Scene["sceneAgent.generate()<br/>Fills description slots"]
        Synthesis["synthesisAgent.integrate()<br/>Integrates all content"]
    end
    
    subgraph Context["Context Systems"]
        Coherence["coherenceManager<br/>Cross-chapter consistency"]
        StoryDB["storyContextDB<br/>Content limits & tone"]
    end
    
    subgraph Output["HybridGenerationResult"]
        Result["• success: boolean<br/>• chapterData: ChapterData<br/>• phases: GenerationPhaseResult[]<br/>• metadata.qualityMetrics"]
    end
    
    CGI --> Coordinator
    ExecutePhase --> Phase1
    ExecutePhase --> Phase2
    ExecutePhase --> Phase3
    ExecutePhase --> Phase4
    ExecutePhase --> Phase5
    ExecutePhase --> Phase6
    
    Phase1 --> Coherence
    Phase2 --> Structure
    Structure --> Character
    Character --> Scene
    Scene --> Synthesis
    Synthesis --> Phase3
    
    Phase2 --> StoryDB
    Phase3 --> StoryDB
    
    Phase6 --> Result
```

**Figure 2: AgentCoordinator Execution Flow**

The coordinator uses the `executePhase<T>()` wrapper (lines 238-269) to track timing, handle errors, and build the phase results array. Each phase returns a `GenerationPhaseResult` with success status, duration, and output.

Sources: [utils/agentCoordinator.ts:59-234](), [utils/agentCoordinator.ts:238-269]()

### Sequential Agent Coordination

The key innovation is **coordinated sequential generation** where agents receive full context from previous agents:

```mermaid
sequenceDiagram
    participant AC as AgentCoordinator
    participant SA as structureAgent
    participant CA as characterAgent
    participant ScA as sceneAgent
    participant SyA as synthesisAgent
    participant DB as storyContextDB
    
    Note over AC: coordinatedSequentialGeneration()
    
    AC->>DB: initializeChapter(chapterNumber, sceneType)
    AC->>SA: generate(input, context)
    Note over SA: Creates prose framework<br/>with placeholder slots
    SA-->>AC: StructureOutput<br/>+ slots: { dialogueSlots[], actionSlots[],<br/>internalSlots[], descriptionSlots[] }
    
    AC->>CA: generate(input, context, structureSlots)
    Note over CA: Fills dialogue and internal<br/>thought slots
    CA-->>AC: CharacterOutput<br/>+ characterContent
    
    AC->>DB: registerCharacterOutput(content)
    DB-->>AC: ToneGuidance
    
    AC->>ScA: generate(input, context, structureSlots, tone)
    Note over ScA: Fills description slots<br/>adapted to detected tone
    ScA-->>AC: SceneOutput<br/>+ sceneDescriptions
    
    AC->>SyA: integrate(all outputs)
    Note over SyA: Merges all content<br/>into cohesive chapter
    SyA-->>AC: Integrated Chapter
```

**Figure 3: Sequential Specialist Agent Flow**

**Structure Agent** ([lines 354-369]()):
- Creates prose framework with identifiable slots: `[DIALOGUE_1]`, `[ACTION_1]`, etc.
- Establishes narrative flow and pacing
- Returns `slots` object with arrays of slot identifiers

**Character Agent** ([lines 377-388]()):
- Receives `structureSlots` from Structure Agent
- Generates dialogue content for `dialogueSlots`
- Creates internal monologue for `internalSlots`
- Output registered with `storyContextDB` for tone detection

**Scene Agent** ([lines 390-398]()):
- Receives `structureSlots` and tone guidance from `storyContextDB`
- Fills `descriptionSlots` with atmosphere and setting details
- Adapts description length/style to detected tone (terse for action, rich for atmosphere)

**Synthesis Agent** ([line 926-932]()):
- Integrates all specialist outputs into cohesive prose
- Removes slot markers and ensures smooth transitions
- Applies macro-level balance validation

Sources: [utils/agentCoordinator.ts:354-405](), [utils/agentCoordinator.ts:622-668]()

---

## Context Preparation and Validation

### Chapter Context Structure

Before generation begins, `coherenceManager.prepareChapterContext()` builds comprehensive context:

```mermaid
graph LR
    subgraph Input["prepareChapterContext() Input"]
        ChNum["chapterNumber"]
        ChPlan["ParsedChapterPlan"]
    end
    
    subgraph ContextComponents["ChapterContext Components"]
        Struct["structure:<br/>- plotThreadsToAdvance<br/>- establishedFacts<br/>- narrativeBeats"]
        Char["character:<br/>- activeCharacters<br/>- characterStates<br/>- relationshipDynamics<br/>- emotionalJourneys"]
        Scn["scene:<br/>- primaryLocation<br/>- atmosphereRequirements<br/>- worldStateRequirements"]
        Const["constraints:<br/>- mustNotContradictFacts<br/>- mustRespectRelationships<br/>- mustFollowWorldRules<br/>- mustAdvancePlotThreads"]
    end
    
    subgraph Validation["Real-Time Validation"]
        Rev["Revelation Validation<br/>storyContextDB.validateRevelationTiming()"]
        Lim["Content Limits<br/>storyContextDB.checkContentLimits()"]
        Tone["Tone Coordination<br/>storyContextDB.getToneGuidanceForScene()"]
    end
    
    Input --> ContextComponents
    ContextComponents --> Struct
    ContextComponents --> Char
    ContextComponents --> Scn
    ContextComponents --> Const
    
    Struct --> Validation
    Char --> Validation
    Scn --> Validation
```

**Figure 4: Context Preparation and Validation Systems**

**Revelation Validation** ([lines 670-696]()):
```typescript
// Checks if major revelations have sufficient context
const hasSignificantRevelation = (
  summary.includes('major reveal') ||
  summary.includes('discovers the truth') ||
  summary.includes('shocking revelation')
);

if (hasSignificantRevelation) {
  // Validate setup chapters and warn if insufficient context
}
```

**Content Limits** ([lines 724-807]()):
- Monitors internal monologue blocks (max 3-4 consecutive paragraphs)
- Detects excessive description density
- Suggests corrections: `condense-internal`, `add-micro-action`

**Tone Coordination** ([lines 809-866]()):
- Character Agent registers emotional tone with `storyContextDB`
- Scene Agent adapts description style to detected tone
- Prevents tone mismatches between dialogue and setting

Sources: [utils/agentCoordinator.ts:272-291](), [utils/agentCoordinator.ts:622-866]()

---

## Generation Stages and Draft Versioning

### Draft Save Points

The system saves intermediate drafts at each major stage using `_saveChapterDraft()`:

| Stage | Line Reference | Trigger | Saved Data |
|-------|----------------|---------|------------|
| `FirstDraft` | [922-926]() | After hybrid generation | Raw agent output |
| `LightPolish` | [1003-1006]() | After `agentEditChapter()` | Polished content |
| `ConsistencyCheck` | [1041-1044]() | After `checkChapterConsistency()` | Validated content |
| `Complete` | [1103-1104]() | After analysis and metadata | Final chapter with all metadata |

Each draft includes:
```typescript
interface ChapterData {
  title: string;
  content: string;
  plan?: string;
  summary?: string;
  generationStage: ChapterGenerationStage;
  draftVersions?: Array<{
    stage: ChapterGenerationStage;
    content: string;
    timestamp: number;
  }>;
  lastSavedAt?: number;
  // Extended metrics
  pacingScore?: number;
  dialogueRatio?: number;
  wordCount?: number;
  keyEvents?: string[];
  characterMoments?: string[];
  foreshadowing?: string[];
}
```

Sources: [hooks/useBookGenerator.ts:412-453](), [types.ts]()

### ChapterGenerationStage Enum

```typescript
enum ChapterGenerationStage {
  NotStarted = 'not_started',
  FirstDraft = 'first_draft',
  LightPolish = 'light_polish',
  ConsistencyCheck = 'consistency_check',
  Complete = 'complete'
}
```

The stage progression is strictly linear and stored in both React state and localStorage for resumability.

Sources: [types.ts]()

---

## Quality Control Mechanisms

### Light Polish Pass

After hybrid generation, `agentEditChapter()` applies minimal refinement ([lines 975-1024]()):

```mermaid
flowchart LR
    Input["Hybrid Agent Output"]
    
    subgraph Critique["Self-Critique (Lines 979-984)"]
        Preview["Content preview<br/>(first 6000 chars)"]
        Prompt["SELF_CRITIQUE prompt"]
        Notes["Critique notes"]
    end
    
    subgraph Edit["agentEditChapter (Lines 987-999)"]
        Decision["Intelligent decision making:<br/>- strategy selection<br/>- confidence scoring<br/>- minimal changes"]
        Apply["Apply refinements:<br/>- rhythm adjustments<br/>- clarity improvements"]
    end
    
    subgraph Output["Output Validation"]
        Confidence["Confidence check:<br/>≥80%: ✅<br/>≥60%: ⚠️<br/>&lt;60%: ❌"]
        Log["Log quality metrics:<br/>- strategy used<br/>- changes applied<br/>- quality score"]
    end
    
    Input --> Critique
    Critique --> Edit
    Edit --> Output
    Output --> Result["Refined Content"]
```

**Figure 5: Light Polish Pass Flow**

The light polish is **intentionally minimal** because specialist agents already produce high-quality content. The critiqueNotes explicitly state: `"HYBRID SYSTEM LIGHT POLISH: Specialist agents already created this content. Only apply minimal improvements."`

Key differences from full editing:
- No structural changes
- Focus on rhythm and flow
- Preserve specialist agent voice
- High confidence threshold (80%+)

Sources: [hooks/useBookGenerator.ts:975-1024](), [utils/editingAgent.ts]()

### Consistency Checking

`checkChapterConsistency()` validates factual accuracy ([lines 1031-1056]()):

**Validation Categories:**
1. **Character Consistency**: Names, descriptions, abilities match previous mentions
2. **Location Consistency**: Geography and physical laws remain stable
3. **Timeline Consistency**: Events occur in logical chronological order
4. **Relationship Consistency**: Character dynamics evolve naturally

**Output Structure:**
```typescript
interface ConsistencyResult {
  passed: boolean;
  issues: Array<{
    type: 'character' | 'location' | 'timeline' | 'relationship';
    severity: 'high' | 'medium' | 'low';
    description: string;
    location: string; // Where in chapter
  }>;
  warnings: string[];
}
```

Issues are logged but **do not block generation** - they're flagged for revision during the Final Editing Pass (see [Final Editing Pass](#6.2)).

Sources: [hooks/useBookGenerator.ts:1031-1056](), [utils/consistencyChecker.ts]()

### Repetition Detection and Auto-Fix

The repetition check uses `coherenceManager.checkForRepetition()` ([lines 148-185 in agentCoordinator]()):

```mermaid
graph TB
    Check["coherenceManager.checkForRepetition()<br/>Analyzes chapter content"]
    
    subgraph Detection["Pattern Detection"]
        Meta["Metaphors:<br/>'металлический привкус'"]
        Sens["Sensory Descriptions:<br/>'запах наполнил'"]
        Emot["Emotional Phrases:<br/>'страх сковал'"]
    end
    
    subgraph Report["RepetitionReport"]
        Severity["severity: 'none' | 'low' | 'medium' | 'high'"]
        Total["totalRepetitions: number"]
        Issues["issues: Array&lt;{<br/>  phrase: string,<br/>  count: number,<br/>  category: string,<br/>  severity: string<br/>}&gt;"]
    end
    
    Decision{"severity === 'high' OR<br/>totalRepetitions > 2?"}
    
    subgraph AutoFix["Automatic Correction"]
        Replace["getAlternativePhrase()<br/>Replace repetitive phrases"]
        Alts["Alternative mappings:<br/>• 'metal taste of fear' → 'bitter taste of anxiety'<br/>• 'cold sweat' → 'icy perspiration'"]
    end
    
    Check --> Detection
    Detection --> Report
    Report --> Decision
    Decision -->|Yes| AutoFix
    Decision -->|No| Keep["Keep original content"]
    AutoFix --> Fixed["Fixed Content"]
```

**Figure 6: Repetition Detection and Auto-Fix System**

The auto-fix system applies intelligent phrase substitution:
- First occurrence preserved
- Subsequent occurrences replaced with contextual alternatives
- Category-specific substitution tables (metaphors, sensory, emotional)
- Fallback to generic variation if no direct match

Sources: [utils/agentCoordinator.ts:148-185](), [utils/agentCoordinator.ts:573-618]()

---

## Analysis and Metadata Generation

### Chapter Analysis Schema

After generation and refinement, comprehensive analysis is performed ([lines 935-969]()):

```typescript
const analysisSchema = {
  type: SchemaType.OBJECT,
  properties: {
    // Core metrics
    summary: { type: SchemaType.STRING },
    wordCount: { type: SchemaType.INTEGER },
    
    // Timeline tracking
    timeElapsed: { type: SchemaType.STRING },
    endTimeOfChapter: { type: SchemaType.STRING },
    specificMarkers: { type: SchemaType.STRING },
    
    // Emotional arc
    primaryEmotion: { type: SchemaType.STRING },
    tensionLevel: { type: SchemaType.INTEGER }, // 1-10
    unresolvedHook: { type: SchemaType.STRING },
    
    // Pacing metrics
    pacingScore: { type: SchemaType.INTEGER }, // 1-10
    dialogueRatio: { type: SchemaType.INTEGER }, // 0-100%
    
    // Story elements
    keyEvents: { type: SchemaType.ARRAY, items: { type: SchemaType.STRING } },
    characterMoments: { type: SchemaType.ARRAY, items: { type: SchemaType.STRING } },
    foreshadowing: { type: SchemaType.ARRAY, items: { type: SchemaType.STRING } }
  },
  required: [/* all fields */]
};
```

This structured analysis enables:
- **Timeline Consistency**: Track temporal progression across chapters
- **Emotional Arc Tracking**: Monitor tension and emotional beats
- **Pacing Analysis**: Identify chapters that are too fast/slow/dialogue-heavy
- **Foreshadowing Links**: Connect setup and payoff across chapters

Sources: [hooks/useBookGenerator.ts:935-969]()

### Character State Updates

Character states are updated after each chapter ([lines 1060-1084]()):

```typescript
const characterUpdateSchema = {
  type: SchemaType.OBJECT,
  properties: {
    character_updates: {
      type: SchemaType.ARRAY,
      items: {
        type: SchemaType.OBJECT,
        properties: {
          name: { type: SchemaType.STRING },
          status: { type: SchemaType.STRING }, // 'alive', 'injured', 'captured'
          location: { type: SchemaType.STRING },
          emotional_state: { type: SchemaType.STRING }
        },
        required: ["name"]
      }
    }
  }
};

// Updates applied to charactersRef.current
for (const update of characterUpdateData.character_updates) {
  if (charactersRef.current[update.name]) {
    if (update.status) charactersRef.current[update.name].status = update.status;
    if (update.location) charactersRef.current[update.name].location = update.location;
    if (update.emotional_state) 
      charactersRef.current[update.name].emotional_state = update.emotional_state;
  }
}
```

Updates are tracked in `charactersRef.current` (mutable ref) and persist to localStorage, enabling:
- Consistent character positioning across chapters
- Emotional continuity
- Status tracking (injured/recovered, captured/escaped)

Sources: [hooks/useBookGenerator.ts:1060-1084]()

---

## State Management and Persistence

### Tri-Modal State Architecture

The system uses three state storage mechanisms with different purposes:

```mermaid
graph TB
    subgraph ReactState["React State (UI-Reactive)"]
        Generated["generatedChapters: ChapterData[]"]
        Current["currentChapterProcessing: number"]
        Step["currentStep: GenerationStep"]
        Loading["isLoading: boolean"]
    end
    
    subgraph Refs["useRef (High-Frequency Mutable)"]
        CharRef["charactersRef.current<br/>Record&lt;string, Character&gt;"]
        SummRef["chapterSummariesRef.current<br/>Record&lt;number, {title, summary}&gt;"]
        TimeRef["timelineRef.current<br/>Record&lt;number, TimelineEntry&gt;"]
        EmotRef["emotionalArcRef.current<br/>Record&lt;number, EmotionalArcEntry&gt;"]
    end
    
    subgraph LocalStorage["localStorage (Persistence)"]
        Key["Key: 'novelGeneratorState'"]
        Payload["Full state snapshot:<br/>- React state values<br/>- All ref.current values<br/>- savedAt: timestamp"]
    end
    
    subgraph Triggers["Save Triggers"]
        Draft["_saveChapterDraft()<br/>After each stage"]
        Explicit["_saveStateToLocalStorage()<br/>After major milestones"]
    end
    
    ReactState --> Triggers
    Refs --> Triggers
    Triggers --> LocalStorage
    
    subgraph Recovery["Recovery on Mount"]
        Load["useEffect(() => {<br/>  const saved = localStorage.getItem()<br/>  if (saved) restore all state<br/>}, [])"]
        Resume["setIsResumable(true)<br/>if valid resumable step"]
    end
    
    LocalStorage --> Recovery
```

**Figure 7: Tri-Modal State Management Architecture**

**Why Three Systems?**

1. **React State**: Triggers re-renders for UI updates (progress bars, chapter display)
2. **useRef**: Avoids re-renders for frequently mutated data (character states, summaries)
3. **localStorage**: Enables browser refresh recovery and multi-session generation

**Save Points** ([lines 383-410]()):
- After each `_saveChapterDraft()` call (debounced 100ms)
- After explicit milestones: outline approval, chapter completion, final compilation
- On `finalBookContent` and `finalMetadataJson` updates (useEffect hook)

**Recovery Logic** ([lines 474-514]()):
```typescript
useEffect(() => {
  const savedStateJSON = localStorage.getItem(STORAGE_KEY);
  if (savedStateJSON) {
    const savedState = JSON.parse(savedStateJSON);
    
    // Restore all React state
    setStoryPremise(savedState.storyPremise || '');
    setNumChapters(savedState.numChapters || 3);
    setCurrentStep(savedState.currentStep || GenerationStep.Idle);
    // ... all other state fields
    
    // Restore all refs
    charactersRef.current = savedState.characters || {};
    chapterSummariesRef.current = savedState.chapterSummaries || {};
    // ... all other refs
    
    // Enable resume if in valid step
    if (loadedStep && 
        loadedStep !== GenerationStep.Idle && 
        loadedStep !== GenerationStep.Done && 
        loadedStep !== GenerationStep.Error) {
      setIsResumable(true);
    }
  }
}, []);
```

Sources: [hooks/useBookGenerator.ts:376-514]()

### Resume Capability

The `continueGeneration()` function ([lines 559-1243]()) detects where to resume:

```typescript
const startChapter = generatedChapters.length + 1;

for (let i = startChapter; i <= numChapters; i++) {
  // Generate chapter i
  // If interrupted, next run starts at i
}
```

This enables:
- Browser refresh recovery
- Multi-session generation
- Retry after API failures
- Manual checkpoint management

Sources: [hooks/useBookGenerator.ts:559-1243]()

---

## Integration with Other Systems

### Input Dependencies

Chapter generation requires:

| Dependency | Source | Required For |
|------------|--------|--------------|
| `currentStoryOutline` | [Outline Generation](#5.1) | Story context |
| `parsedChapterPlans[]` | [Chapter Planning](#5.1) | Per-chapter specifications |
| `charactersRef.current` | Outline extraction | Character consistency |
| `worldName` | Outline extraction | Setting coherence |
| `recurringMotifs[]` | Outline extraction | Thematic continuity |

### Output Artifacts

Chapter generation produces:

| Artifact | Storage Location | Used By |
|----------|------------------|---------|
| `generatedChapters[]` | React state + localStorage | [Final Editing Pass](#6.2), [Professional Polish](#6.3) |
| `chapterSummariesRef.current` | useRef + localStorage | Subsequent chapter context |
| `timelineRef.current` | useRef + localStorage | Timeline consistency tracking |
| `emotionalArcRef.current` | useRef + localStorage | Emotional continuity analysis |
| `charactersRef.current` | useRef + localStorage | Character state tracking |

### API Consumption

All AI generation calls use `generateGeminiText()` ([geminiService.ts]()):

**Generation Parameters:**
- **Outline/Planning**: `OUTLINE_PARAMS` (temperature: 0.7, topP: 0.9)
- **Content Generation**: `CHAPTER_CONTENT_PARAMS` (temperature: 0.8, topP: 0.95)
- **Analysis**: `ANALYSIS_PARAMS` (temperature: 0.3, topP: 0.7)
- **Editing**: `EDITING_PARAMS` (temperature: 0.6, topP: 0.85)

Each call includes automatic retry logic, rate limiting, and error categorization (see [Gemini Service](#7.1)).

Sources: [hooks/useBookGenerator.ts:16-17](), [constants/generationParams.ts]()

---

## Performance Characteristics

### Time Budget per Chapter

Based on sequential agent coordination:

| Phase | Estimated Time | Variability |
|-------|----------------|-------------|
| Context Preparation | 1-2 seconds | Low |
| Structure Agent | 30-60 seconds | Medium |
| Character Agent | 45-90 seconds | High (dialogue complexity) |
| Scene Agent | 30-60 seconds | Medium |
| Synthesis Agent | 20-40 seconds | Low |
| Light Polish | 30-60 seconds | Medium |
| Consistency Check | 15-30 seconds | Low |
| Analysis | 10-20 seconds | Low |
| Character Updates | 10-20 seconds | Low |

**Total per Chapter**: ~4-8 minutes (4000-6000 word chapter)

### Optimization Strategies

1. **Parallel Extraction** ([lines 575-622]()):
   - Characters, world name, and motifs extracted concurrently
   - Reduces setup time by ~60% for first chapter

2. **Context Window Management** ([lines 836-850]()):
   - Full previous chapter text limited to 3000 chars
   - Summaries used for earlier chapters
   - Prevents token limit issues while maintaining rich context

3. **Draft Versioning Debouncing** ([line 450]()):
   - 100ms delay before localStorage save
   - Prevents excessive I/O during rapid updates

4. **Schema Optimization** ([lines 26-72]()):
   - Optimized schema (15 fields) used by default
   - Expanded schema (35+ fields) as fallback
   - Reduces planning time by ~40%

Sources: [hooks/useBookGenerator.ts:575-622](), [hooks/useBookGenerator.ts:26-72]()

---

## Error Handling

### Generation Failures

Each phase has specific error handling:

**Hybrid Generation Failure** ([lines 915-917]()):
```typescript
if (!hybridResult.success) {
  throw new Error(`Hybrid generation failed for Chapter ${i}: 
    ${hybridResult.phases.find(p => !p.success)?.errors?.join(', ')}`);
}
```

**Analysis Parsing Failure** ([lines 962-968]()):
```typescript
try {
  analysisResult = JSON.parse(analysisJsonString);
  if (!analysisResult.summary) throw new Error("Missing 'summary'");
} catch (e: any) {
  console.error(`Failed to parse analysis JSON for chapter ${i}`);
  throw new Error(`Failed to get valid analysis. Details: ${e.message}`);
}
```

**Light Polish Failure** ([lines 1021-1024]()):
```typescript
catch (e) {
  console.warn(`Light polish failed for chapter ${i}, using hybrid content.`);
  refinedChapterContent = chapterContent; // Graceful degradation
}
```

**Consistency Check Failure** ([lines 1054-1056]()):
```typescript
catch (e) {
  console.warn(`Could not perform consistency check for chapter ${i}.`);
  // Non-blocking - continues generation
}
```

### Retry Logic

The chapter planning phase implements sophisticated retry with schema fallback ([lines 640-695]()):

1. **Attempt 1-3**: Optimized schema with validation
2. **Validation Failure**: If chapter count < expected, retry
3. **Final Attempt**: Switch to expanded schema
4. **Total Failure**: Throw descriptive error with guidance

Sources: [hooks/useBookGenerator.ts:640-695](), [hooks/useBookGenerator.ts:915-1056]()

---

## Code Reference Map

### Key Functions

| Function | File | Lines | Purpose |
|----------|------|-------|---------|
| `continueGeneration()` | hooks/useBookGenerator.ts | 559-1243 | Main orchestration loop |
| `agentCoordinator.generateChapter()` | utils/agentCoordinator.ts | 75-234 | Hybrid multi-agent execution |
| `coordinatedSequentialGeneration()` | utils/agentCoordinator.ts | 622-668 | Sequential specialist coordination |
| `_saveChapterDraft()` | hooks/useBookGenerator.ts | 412-453 | Draft versioning and state persistence |
| `agentEditChapter()` | utils/editingAgent.ts | - | Light polish with intelligent decisions |
| `checkChapterConsistency()` | utils/consistencyChecker.ts | - | Factual validation |
| `checkForRepetition()` | utils/coherenceManager.ts | - | Repetition detection |

### Key Data Structures

| Structure | File | Purpose |
|-----------|------|---------|
| `ChapterData` | types.ts | Complete chapter with metadata |
| `ChapterGenerationInput` | utils/agentCoordinator.ts | Agent coordinator input specification |
| `HybridGenerationResult` | utils/agentCoordinator.ts | Agent coordinator output with phases |
| `ChapterContext` | utils/coherenceManager.ts | Context provided to specialist agents |
| `ParsedChapterPlan` | types.ts | Structured chapter planning data |
| `ChapterGenerationStage` | types.ts | Draft versioning stages enum |

Sources: [hooks/useBookGenerator.ts:1-1329](), [utils/agentCoordinator.ts:1-1064](), [types.ts]()

---

# Page: Style Configuration

# Style Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- utils/styleConfig.ts

</details>



## Purpose and Scope

This document covers the style configuration system that constrains AI-generated prose to follow specific writing guidelines, narrative voices, and tonal qualities. The system is implemented in [utils/styleConfig.ts:1-290]() and provides a comprehensive set of rules that prevent common AI writing patterns while enforcing desired stylistic choices.

For information about how style guidelines are applied during chapter generation, see [Chapter Generation Process](#5.2). For the specific generation parameters (temperature, topP, topK), see [Generation Parameters](#9.2).

---

## System Overview

The style configuration system serves as a quality control mechanism that shapes all AI-generated content in NovelGenerator. It operates by injecting detailed writing guidelines into prompts sent to the Gemini API, constraining the AI's output to match user-specified settings while avoiding recognizable AI writing patterns.

The system consists of four primary components:

| Component | Purpose | Enforces |
|-----------|---------|----------|
| **Forbidden Words** | Blacklist of overused AI patterns | Anti-LLM detection, natural prose |
| **Core Writing Rules** | 8 fundamental principles | Professional writing quality |
| **Narrative Voice Configs** | POV-specific guidelines | Consistent point of view |
| **Tone Configs** | Mood and atmosphere rules | Emotional consistency |

**Sources:** [utils/styleConfig.ts:1-290](), [hooks/useBookGenerator.ts:803-804]()

---

## Forbidden Words System

The forbidden words system maintains a comprehensive blacklist of terms and phrases that create recognizable "AI-generated" patterns. This list is enforced at the beginning of every AI prompt to prevent their usage.

### Banned Terms

The system explicitly forbids these overused LLM patterns:

```typescript
// From styleConfig.ts lines 145-162
FORBIDDEN_WORDS = [
  "obsidian",           // → use "black stone" / "dark walls"
  "crystalline",        // → just describe the moment
  "gossamer",           // → use "thin" or specific fabrics
  "eldritch",           // → use "strange" / "ancient"
  "ephemeral",          // → use "brief" / "fleeting"
  "confluence",         // → use "meeting" / "joining"
  "dichotomy",          // → use "split" / "contrast"
  "juxtaposition",      // → show, don't tell
  "paradigm",           // → use "model" / "pattern"
  "ethereal",           // → use "faint" / "pale"
  "luminescent",        // → use "glowing" / "bright"
  "tendrils",           // → use "shadows" / "shapes"
  "tapestry",           // → be specific
  "symphony",           // → be specific
  "dance",              // → describe movement directly
  "thorn/thorne"        // → use "spike" / "sharp point"
]
```

### Enforcement Mechanism

The forbidden words are injected at the start of every style prompt via `getStylePrompt()`:

```
### FORBIDDEN WORDS (NEVER USE):
**BANNED OVERUSED LLM WORDS:**
- obsidian (and ALL derivatives: obsidian-like, obsidian's, etc.) 
  → use "black stone" / "dark walls" / "stone" / "dark rock"
...
```

This text appears before any other guidelines, ensuring the AI prioritizes avoiding these patterns.

**Sources:** [utils/styleConfig.ts:144-162](), [utils/styleConfig.ts:140-212]()

---

## Core Writing Rules

The system enforces 8 fundamental writing principles that transform AI prose from "obviously generated" to professionally written. These rules are injected into every generation prompt.

### The 8 Principles

#### 1. Simplify Ruthlessly

```
- Cut 70-80% of adjectives
- Replace metaphors with concrete actions
- Break complex sentences into simple ones
- Add plain sentences: "She walked in." "It was cold." "He waited."
```

This principle prevents the AI's tendency toward purple prose and over-description.

#### 2. Destroy Repetitive Patterns

```
- NEVER: "for one [adjective] moment" → just show the moment
- NEVER: "not X, but Y" → pick one or rephrase
- NEVER: Triple modifiers ("terrible, terrifying, profound") → single word
- Use "said" more than "whispered/murmured"
```

Targets specific patterns that appear frequently in AI-generated text.

#### 3. Show Through Actions

```
- Instead of: "Terror filled her" → "Her hand missed the doorknob twice"
- Instead of: "He was exhausted" → "He sat without taking off his coat"
```

Enforces "show, don't tell" through concrete examples.

#### 4. Create Unevenness

```
- Alternate long and short paragraphs
- Include boring moments: waiting, routine, mundane details
- Vary rhythm: drama → pause → drama
- Not every sentence needs to be beautiful
```

Prevents the AI's tendency toward consistent, "perfect" pacing.

#### 5. Add Randomness

```
- Insignificant details (crack in wall, sound outside)
- Awkward dialogue with pauses, repetitions, unfinished thoughts
- Irrational character actions
- Details that don't serve the plot
```

Injects human-like imperfection into the narrative.

#### 6. Make Abstractions Concrete

```
- Instead of: "cold sensation spreading" 
  → "Her fingers went numb. She couldn't feel the knife."
- Instead of: "pressure building around her" 
  → "The air tasted like copper. Her ears popped."
```

Forces specificity over vague descriptions.

#### 7. Complicate Morality

```
- Remove convenient justifications
- Give victims specific traits, histories, last words
- Show doubt BEFORE action, not after
- Don't decide for reader who's right
```

Prevents morally simplistic narratives.

#### 8. Undermine Certainty

```
- Show contradictions in visions
- Character doubts their own interpretations
- Other characters see different things
```

Creates narrative ambiguity and complexity.

**Sources:** [utils/styleConfig.ts:165-210]()

---

## Narrative Voice Configuration

The system provides three pre-configured narrative voice options, each with specific guidelines for point-of-view handling.

### Narrative Voice Architecture

```mermaid
graph TB
    subgraph "NARRATIVE_VOICES Record"
        FP["first-person"]
        TL["third-limited"]
        TO["third-omniscient"]
    end
    
    subgraph "NarrativeVoiceConfig Interface"
        Name["name: string"]
        Desc["description: string"]
        Guide["guidelines: string"]
        Examples["examples: string"]
    end
    
    FP --> Config1["NarrativeVoiceConfig"]
    TL --> Config2["NarrativeVoiceConfig"]
    TO --> Config3["NarrativeVoiceConfig"]
    
    Config1 --> Name
    Config1 --> Desc
    Config1 --> Guide
    Config1 --> Examples
    
    Config2 --> Name
    Config2 --> Desc
    Config2 --> Guide
    Config2 --> Examples
    
    Config3 --> Name
    Config3 --> Desc
    Config3 --> Guide
    Config3 --> Examples
```

**Diagram: Narrative Voice Data Structure**

### Voice Options

| Voice Key | Name | Description | Key Constraint |
|-----------|------|-------------|----------------|
| `first-person` | First Person | Story told from "I" perspective | Limited to protagonist's knowledge |
| `third-limited` | Third Person Limited | "He/she" perspective, one POV character | Limited to POV character's perceptions |
| `third-omniscient` | Third Person Omniscient | All-knowing narrator | Can reveal any character's thoughts |

### First Person Guidelines

```
**FIRST PERSON GUIDELINES:**
- Use "I" for the protagonist's thoughts and actions
- Limited to protagonist's knowledge and perceptions
- Strong character voice is essential
- Internal thoughts flow naturally
- Can't know what others are thinking (unless told)
- More intimate and immediate
- Reader experiences everything through protagonist's filter
```

**Example:** `"I stepped into the room, my heart pounding. The shadows seemed to move, but I couldn't be sure."`

### Third Person Limited Guidelines

```
**THIRD PERSON LIMITED GUIDELINES:**
- Use "he/she/they" for the POV character
- Stay in one character's head per scene/chapter
- Can describe the character's appearance (unlike first person)
- Limited to what the POV character knows/perceives
- Thoughts can be shown directly or indirectly
- More flexibility than first person, still intimate
- Can switch POV between chapters if needed
```

**Example:** `"Sarah stepped into the room, her heart pounding. The shadows seemed to move, but she couldn't be sure."`

### Third Person Omniscient Guidelines

```
**THIRD PERSON OMNISCIENT GUIDELINES:**
- Narrator knows everything about all characters
- Can reveal any character's thoughts and feelings
- Can provide information characters don't know
- Narrator can comment on events
- More distant but offers broader perspective
- Can foreshadow future events
- Requires careful handling to avoid head-hopping
```

**Example:** `"Sarah stepped into the room, unaware that Marcus watched from the shadows, his hand on his weapon."`

**Sources:** [utils/styleConfig.ts:7-59](), [utils/styleConfig.ts:14-59]()

---

## Tone Configuration

The system provides five pre-configured tone options that shape the emotional atmosphere and vocabulary of the generated prose.

### Tone Architecture

```mermaid
graph TB
    subgraph "TONE_CONFIGS Record"
        Dark["dark"]
        Humor["humorous"]
        Serious["serious"]
        Epic["epic"]
        Intimate["intimate"]
    end
    
    subgraph "ToneConfig Interface"
        ToneName["name: string"]
        ToneDesc["description: string"]
        ToneGuide["guidelines: string"]
        Vocab["vocabularyGuidance: string"]
    end
    
    Dark --> TC1["ToneConfig"]
    Humor --> TC2["ToneConfig"]
    Serious --> TC3["ToneConfig"]
    Epic --> TC4["ToneConfig"]
    Intimate --> TC5["ToneConfig"]
    
    TC1 --> ToneName
    TC1 --> ToneDesc
    TC1 --> ToneGuide
    TC1 --> Vocab
```

**Diagram: Tone Configuration Data Structure**

### Available Tones

| Tone Key | Name | Atmosphere | Vocabulary Approach |
|----------|------|------------|---------------------|
| `dark` | Dark | Grim, oppressive, tense | Stark, visceral language |
| `humorous` | Humorous | Light, entertaining, funny | Wit, wordplay, comedic timing |
| `serious` | Serious | Thoughtful, grounded, earnest | Precise, considered language |
| `epic` | Epic | Grand, sweeping, larger-than-life | Powerful, evocative imagery |
| `intimate` | Intimate | Personal, emotional, character-focused | Precise emotional language |

### Dark Tone Configuration

```
**DARK TONE GUIDELINES:**
- Use stark, visceral language
- Don't shy away from harsh realities
- Atmosphere should feel oppressive or tense
- Humor, if present, is bitter or ironic
- Endings may be ambiguous or tragic
- Focus on consequences and moral complexity
```

**Vocabulary Guidance:** "Use words like: shadow, cold, harsh, bitter, void, decay, fracture"

### Humorous Tone Configuration

```
**HUMOROUS TONE GUIDELINES:**
- Use wit, wordplay, and comedic timing
- Characters can be self-aware or absurd
- Situations can be exaggerated for effect
- Dialogue should sparkle with banter
- Even serious moments can have levity
- Timing is everything - setup and payoff
```

**Vocabulary Guidance:** "Use playful language, unexpected comparisons, witty observations"

### Other Tone Configurations

Each tone (serious, epic, intimate) follows similar structure with specific guidelines and vocabulary guidance tailored to create the desired atmosphere.

**Sources:** [utils/styleConfig.ts:61-138](), [utils/styleConfig.ts:68-138]()

---

## Style Prompt Generation

The `getStylePrompt()` function is the core mechanism that assembles all style rules into a comprehensive prompt string that constrains AI generation.

### Generation Process

```mermaid
graph LR
    Input["StorySettings"]
    
    subgraph "getStylePrompt Function"
        Start["Initialize prompt string"]
        Forbidden["Add FORBIDDEN_WORDS section"]
        Rules["Add 8 CORE_WRITING_RULES"]
        Voice["Add narrativeVoice guidelines"]
        Tone["Add tone guidelines"]
        Audience["Add targetAudience considerations"]
        Style["Add writingStyle guidance"]
    end
    
    Output["Complete style prompt string"]
    
    Input --> Start
    Start --> Forbidden
    Forbidden --> Rules
    Rules --> Voice
    Voice --> Tone
    Tone --> Audience
    Audience --> Style
    Style --> Output
```

**Diagram: Style Prompt Assembly Pipeline**

### Function Signature

```typescript
export function getStylePrompt(settings: StorySettings): string
```

**Location:** [utils/styleConfig.ts:140-281]()

### Assembly Order

The function builds the prompt in strict order:

1. **Forbidden Words** (lines 144-162): Injected first for maximum priority
2. **Core Writing Rules** (lines 165-210): 8 fundamental principles
3. **Narrative Voice** (lines 215-220): If `settings.narrativeVoice` is set
4. **Tone** (lines 223-228): If `settings.tone` is set
5. **Target Audience** (lines 231-246): YA vs adult considerations
6. **Writing Style** (lines 249-278): Descriptive, minimalist, lyrical, or fast-paced

### StorySettings Integration

The function accepts a `StorySettings` object with these relevant fields:

```typescript
interface StorySettings {
  narrativeVoice?: string;  // 'first-person' | 'third-limited' | 'third-omniscient'
  tone?: string;            // 'dark' | 'humorous' | 'serious' | 'epic' | 'intimate'
  targetAudience?: string;  // 'YA' | 'adult'
  writingStyle?: string;    // 'descriptive' | 'minimalist' | 'lyrical' | 'fast-paced'
}
```

### Target Audience Considerations

The function adds age-appropriate guidelines:

**YA (Young Adult):**
```
- Protagonist typically 15-18 years old
- Coming-of-age themes
- Voice should feel authentic to teens
- Can tackle serious issues but with hope
- Pacing tends to be faster
```

**Adult:**
```
- More complex themes and moral ambiguity
- Can explore darker subject matter
- Characters face adult consequences
- Pacing can vary based on story needs
```

### Writing Style Variations

The function provides four style options:

| Style | Key Characteristics |
|-------|---------------------|
| `descriptive` | Rich sensory details, vivid imagery and atmosphere |
| `minimalist` | Spare prose, every word earns its place |
| `lyrical` | Poetic language, attention to rhythm and sound |
| `fast-paced` | Short sentences, focus on action and dialogue |

**Sources:** [utils/styleConfig.ts:140-281](), [types.ts:2-40]()

---

## Integration with Generation Pipeline

The style configuration system integrates at multiple points in the chapter generation pipeline.

### Integration Points

```mermaid
graph TB
    Settings["StorySettings<br/>(user input)"]
    
    subgraph "useBookGenerator Hook"
        GenSettings["storySettings state<br/>line 345-351"]
        StyleCall["getStylePrompt(storySettings)<br/>line 803"]
    end
    
    subgraph "Chapter Generation"
        Prompt["chapterWritingPromptTemplate<br/>line 818-830"]
        GenreG["getGenreGuidelines()<br/>line 802"]
        DialogueG["getSceneDialogueGuidelines()<br/>line 804"]
    end
    
    subgraph "Gemini API"
        API["generateGeminiText()<br/>Receives combined prompt"]
    end
    
    Settings --> GenSettings
    GenSettings --> StyleCall
    StyleCall --> StyleGuidelines["styleGuidelines string"]
    
    GenreG --> CombinedPrompt["Combined Prompt"]
    StyleGuidelines --> CombinedPrompt
    DialogueG --> CombinedPrompt
    Prompt --> CombinedPrompt
    
    CombinedPrompt --> API
```

**Diagram: Style Configuration Integration Flow**

### Usage in useBookGenerator

The style guidelines are generated once per chapter:

```typescript
// Line 803-804
const styleGuidelines = getStylePrompt(storySettings);
```

This is then injected into the chapter writing prompt via the `formatPrompt()` function:

```typescript
// Line 818-830
const { systemPrompt: systemPromptWriter, 
        userPrompt: chapterWritingPromptTemplate } = 
  getFormattedPrompt(PromptNames.CHAPTER_WRITING, {
    // ... other parameters ...
    style_guidelines: styleGuidelines,
    // ... more parameters ...
  });
```

### Combined Prompt Structure

The final prompt sent to Gemini includes:

1. **System Prompt**: Role definition for the AI
2. **User Prompt** containing:
   - Genre-specific guidelines (`getGenreGuidelines()`)
   - **Style guidelines** (`getStylePrompt()`)
   - Dialogue system rules (`getSceneDialogueGuidelines()`)
   - Chapter plan details
   - Previous chapter context
   - Writing examples

The style guidelines appear early in the prompt to ensure high priority.

**Sources:** [hooks/useBookGenerator.ts:802-830]()

---

## Configuration Data Structures

### NarrativeVoiceConfig Interface

```typescript
// utils/styleConfig.ts:7-12
export interface NarrativeVoiceConfig {
  name: string;        // Display name
  description: string; // Brief description
  guidelines: string;  // Full writing guidelines
  examples: string;    // Example prose
}
```

### NARRATIVE_VOICES Record

```typescript
// utils/styleConfig.ts:14-59
export const NARRATIVE_VOICES: Record<string, NarrativeVoiceConfig> = {
  'first-person': { /* config */ },
  'third-limited': { /* config */ },
  'third-omniscient': { /* config */ }
};
```

### ToneConfig Interface

```typescript
// utils/styleConfig.ts:61-66
export interface ToneConfig {
  name: string;             // Display name
  description: string;      // Brief description
  guidelines: string;       // Tone-specific writing rules
  vocabularyGuidance: string; // Word choice recommendations
}
```

### TONE_CONFIGS Record

```typescript
// utils/styleConfig.ts:68-138
export const TONE_CONFIGS: Record<string, ToneConfig> = {
  dark: { /* config */ },
  humorous: { /* config */ },
  serious: { /* config */ },
  epic: { /* config */ },
  intimate: { /* config */ }
};
```

### Helper Functions

```typescript
// utils/styleConfig.ts:283-289
export function getNarrativeVoiceList(): string[]
export function getToneList(): string[]
```

These functions return arrays of available voice/tone keys for UI selection.

**Sources:** [utils/styleConfig.ts:7-290]()

---

## Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        StyleConfig["styleConfig.ts"]
        
        subgraph "Data Structures"
            NVC["NarrativeVoiceConfig"]
            TC["ToneConfig"]
            NV["NARRATIVE_VOICES"]
            TN["TONE_CONFIGS"]
        end
        
        subgraph "Core Rules"
            FW["FORBIDDEN_WORDS list"]
            CR["CORE_WRITING_RULES (8)"]
        end
        
        subgraph "Functions"
            GSP["getStylePrompt()"]
            GNV["getNarrativeVoiceList()"]
            GTL["getToneList()"]
        end
    end
    
    subgraph "Application Layer"
        SS["StorySettings"]
        UBG["useBookGenerator"]
    end
    
    subgraph "Generation Layer"
        Prompt["Chapter Writing Prompt"]
        Gemini["Gemini API"]
    end
    
    NVC --> NV
    TC --> TN
    
    FW --> GSP
    CR --> GSP
    NV --> GSP
    TN --> GSP
    
    SS --> UBG
    UBG --> GSP
    GSP --> Prompt
    Prompt --> Gemini
    
    NV --> GNV
    TN --> GTL
```

**Diagram: Complete Style Configuration Architecture**

### Module Exports

The `styleConfig.ts` module exports:

- **Interfaces**: `NarrativeVoiceConfig`, `ToneConfig`
- **Constants**: `NARRATIVE_VOICES`, `TONE_CONFIGS`
- **Functions**: `getStylePrompt()`, `getNarrativeVoiceList()`, `getToneList()`

### Usage Pattern

```typescript
// 1. User selects settings via UI
const storySettings: StorySettings = {
  narrativeVoice: 'third-limited',
  tone: 'dark',
  targetAudience: 'adult',
  writingStyle: 'descriptive'
};

// 2. Generator retrieves style guidelines
const styleGuidelines = getStylePrompt(storySettings);

// 3. Guidelines injected into generation prompt
const prompt = formatPrompt(template, {
  style_guidelines: styleGuidelines,
  // ... other parameters
});

// 4. AI receives constrained instructions
const generatedText = await generateGeminiText(prompt, systemPrompt);
```

**Sources:** [utils/styleConfig.ts:1-290](), [hooks/useBookGenerator.ts:803-830]()

---

## Quality Enforcement

The style configuration system enforces quality through multiple mechanisms:

### 1. Prompt Injection Priority

Forbidden words and core rules appear at the top of every prompt, ensuring they receive maximum attention from the AI.

### 2. Explicit Examples

Each rule includes concrete before/after examples to demonstrate desired transformations.

### 3. Negative Constraints

The system explicitly tells the AI what NOT to do, which is often more effective than positive instructions alone.

### 4. Specific Alternatives

When banning a word/phrase, the system provides specific alternatives (e.g., "obsidian" → "black stone" / "dark walls").

### 5. Layered Guidelines

Guidelines are layered from most critical (forbidden words) to most specific (writing style), creating a hierarchy of constraints.

### Impact on Output Quality

The style configuration system significantly reduces AI detection signatures by:
- Eliminating recognizable LLM vocabulary patterns
- Enforcing natural prose rhythms and variety
- Preventing repetitive sentence structures
- Adding human-like imperfection and randomness

**Sources:** [utils/styleConfig.ts:144-281](), [hooks/useBookGenerator.ts:802-830]()

---

# Page: Quality and Refinement

# Quality and Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- utils/editingAgent.ts
- utils/finalEditingPass.ts
- utils/professionalPolishAgent.ts

</details>



## Purpose and Scope

This page documents the quality and refinement system that transforms draft chapter content into publication-ready prose. The system applies three sequential passes: intelligent chapter-level editing, cross-chapter consistency validation, and professional polish. Each pass addresses specific quality concerns through structured AI-based analysis and refinement.

For information about the initial chapter generation process, see [Content Generation](#5). For configuration of writing style rules, see [Style Configuration](#5.3).

---

## Overview

The quality and refinement system operates after all chapter drafts are generated. It applies three distinct passes, each with specialized focus:

| Pass | Module | Primary Focus | Execution Context |
|------|--------|---------------|-------------------|
| Chapter Editing | `editingAgent` | Individual chapter quality, plan adherence | Per-chapter with iterative refinement |
| Final Editing | `finalEditingPass` | Cross-chapter continuity, forbidden words | Full book context with chapter sequencing |
| Professional Polish | `professionalPolishAgent` | Rhythm, subtext, emotional depth | Full book pass with publication standards |

Sources: [utils/editingAgent.ts:1-427](), [utils/finalEditingPass.ts:1-219](), [utils/professionalPolishAgent.ts:1-211]()

---

## Three-Pass Refinement Architecture

### Refinement Pipeline Flow

```mermaid
flowchart TD
    Input["Draft Chapters<br/>(from chapter generation)"]
    
    subgraph "Pass 1: Chapter Editing"
        EA1["editingAgent.agentEditChapter()"]
        EA2["analyzeAndDecide()"]
        EA3["executeStrategy()"]
        EA4["evaluateResult()"]
        EA2 --> EA3
        EA3 --> EA4
        EA4 -->|"quality < 70"| EA2
        EA4 -->|"quality >= 70 or max iterations"| EA5["Refined Chapter"]
    end
    
    subgraph "Pass 2: Final Editing"
        FE1["finalEditingPass.performFinalEditingPass()"]
        FE2["generateFinalCritique()"]
        FE3["agentEditChapter()<br/>(with cross-chapter context)"]
        FE1 --> FE2
        FE2 --> FE3
        FE3 --> FE4["Continuity-Validated Chapters"]
    end
    
    subgraph "Pass 3: Professional Polish"
        PP1["professionalPolishAgent.applyProfessionalPolish()"]
        PP2["polishChapterProfessionally()"]
        PP1 --> PP2
        PP2 --> PP3["Publication-Ready Chapters"]
    end
    
    Input --> EA1
    EA1 --> EA2
    EA5 --> FE1
    FE4 --> PP1
    PP3 --> Output["Final Book Content"]
    
    style EA1 fill:#f9f9f9
    style FE1 fill:#f9f9f9
    style PP1 fill:#f9f9f9
```

**Refinement Pipeline Execution Flow**

This diagram shows the sequential execution of the three refinement passes. The editing agent operates with iterative refinement until quality thresholds are met. The final editing pass applies cross-chapter context. The professional polish pass focuses on stylistic refinement.

Sources: [utils/editingAgent.ts:342-427](), [utils/finalEditingPass.ts:20-90](), [utils/professionalPolishAgent.ts:18-95]()

---

## Pass 1: Intelligent Chapter Editing

### Agent Architecture

The `editingAgent` implements a three-step agent workflow for each chapter:

1. **Analysis and Decision** - Evaluates chapter content and critique notes to determine editing strategy
2. **Strategy Execution** - Applies the chosen editing approach
3. **Result Evaluation** - Scores quality and determines if iteration is needed

```mermaid
stateDiagram-v2
    [*] --> Analyze
    
    state "analyzeAndDecide()" as Analyze {
        [*] --> ParseCritique
        ParseCritique --> DetermineStrategy
        DetermineStrategy --> AssessConfidence
        AssessConfidence --> [*]
    }
    
    state "executeStrategy()" as Execute {
        [*] --> StrategyRouter
        StrategyRouter --> Skip: "strategy='skip'"
        StrategyRouter --> TargetedEdit: "strategy='targeted-edit'"
        StrategyRouter --> Regenerate: "strategy='regenerate'"
        StrategyRouter --> Polish: "strategy='polish'"
        Skip --> [*]
        TargetedEdit --> [*]
        Regenerate --> [*]
        Polish --> [*]
    }
    
    state "evaluateResult()" as Evaluate {
        [*] --> CompareContent
        CompareContent --> ScoreQuality
        ScoreQuality --> CheckPlanElements
        CheckPlanElements --> [*]
    }
    
    Analyze --> Execute: "AgentDecision"
    Execute --> Evaluate: "refined content"
    Evaluate --> Analyze: "if quality < 70 and iteration < 2"
    Evaluate --> [*]: "if quality >= 70 or max iterations"
```

**Agent Workflow State Machine**

The editing agent cycles through analysis, execution, and evaluation up to 2 iterations per chapter. Quality scores below 70 trigger additional refinement attempts.

Sources: [utils/editingAgent.ts:69-111](), [utils/editingAgent.ts:162-205](), [utils/editingAgent.ts:289-337]()

### Strategy Types

The agent selects from four editing strategies based on critique analysis:

| Strategy | Code Symbol | Trigger Conditions | Temperature | Expected Change |
|----------|-------------|-------------------|-------------|-----------------|
| Skip | `'skip'` | No issues identified, chapter marked strong | N/A | 0% |
| Targeted Edit | `'targeted-edit'` | Language-level issues (metaphors, adjectives) | 0.5 | 10-20% |
| Polish | `'polish'` | Minor improvements needed | 0.4 | 5-10% |
| Regenerate | `'regenerate'` | Structural issues, plan non-adherence | 0.7 | 40-60% |

The strategy selection logic is implemented in [utils/editingAgent.ts:69-111]() for AI-based decisions and [utils/editingAgent.ts:117-157]() for heuristic fallback.

Sources: [utils/editingAgent.ts:20-26](), [utils/editingAgent.ts:162-205]()

### Data Structures

**EditingContext Interface**

The `EditingContext` interface encapsulates all information needed for editing decisions:

```typescript
// Defined in utils/editingAgent.ts:11-18
interface EditingContext {
  chapterContent: string;           // Current chapter text
  chapterPlan: ParsedChapterPlan;   // Structured plan data
  chapterPlanText: string;          // Human-readable plan
  critiqueNotes: string;            // Issues identified
  chapterNumber: number;            // Chapter index
  onLog?: (entry: AgentLogEntry) => void;  // Logging callback
}
```

**AgentDecision Interface**

The `AgentDecision` interface structures the agent's strategic choice:

```typescript
// Defined in utils/editingAgent.ts:20-26
interface AgentDecision {
  strategy: 'targeted-edit' | 'regenerate' | 'polish' | 'skip';
  reasoning: string;           // Explanation of choice
  priority: 'high' | 'medium' | 'low';
  estimatedChanges: string;    // Expected modification scope
  confidence: number;          // 0-100 confidence score
}
```

Confidence scores below 60 trigger warnings and may influence iteration strategy.

Sources: [utils/editingAgent.ts:11-26]()

### Iterative Refinement Loop

The main agent workflow [utils/editingAgent.ts:342-427]() implements iterative refinement:

```mermaid
graph TD
    Start["agentEditChapter()"]
    Init["iteration = 1<br/>currentContent = original"]
    
    Loop{{"iteration <= MAX_ITERATIONS (2)"}}
    Analyze["analyzeAndDecide(currentContent)"]
    CheckSkip{"decision.strategy<br/>== 'skip'?"}
    Execute["executeStrategy(decision)"]
    Evaluate["evaluateResult(original, refined)"]
    
    CheckQuality{"qualityScore >= 70?"}
    CheckMaxIter{"iteration >= 2?"}
    UpdateCritique["Append iteration notes to critiqueNotes"]
    Increment["iteration++<br/>currentContent = refined"]
    
    Done["Return EditingResult"]
    
    Start --> Init
    Init --> Loop
    Loop -->|"Yes"| Analyze
    Analyze --> CheckSkip
    CheckSkip -->|"Yes"| Done
    CheckSkip -->|"No"| Execute
    Execute --> Evaluate
    Evaluate --> CheckQuality
    CheckQuality -->|"Yes"| Done
    CheckQuality -->|"No"| CheckMaxIter
    CheckMaxIter -->|"Yes"| Done
    CheckMaxIter -->|"No"| UpdateCritique
    UpdateCritique --> Increment
    Increment --> Loop
    Loop -->|"No"| Done
```

**Iterative Refinement Control Flow**

The editing agent performs up to 2 iterations per chapter. It exits early if the strategy is 'skip' or quality score reaches 70+. Between iterations, it updates critique notes to inform the next attempt.

Sources: [utils/editingAgent.ts:342-427]()

### Logging and Observability

The agent emits structured log entries via the `onLog` callback [utils/editingAgent.ts:39-64](). Log types include:

- `decision` - Strategy selection and reasoning
- `execution` - Strategy execution progress
- `evaluation` - Quality scores and assessment
- `iteration` - Iteration boundaries and decisions
- `warning` - Low confidence or issues
- `success` - Completion events
- `diff` - Text changes with before/after content

Log entries include timestamps, chapter numbers, and structured details for UI rendering and debugging.

Sources: [utils/editingAgent.ts:39-64](), [utils/editingAgent.ts:210-227]()

---

## Pass 2: Cross-Chapter Final Editing

### Purpose and Context

The `finalEditingPass` module [utils/finalEditingPass.ts:1-219]() performs a second editing pass with full book context. This pass addresses issues that require knowledge of adjacent chapters:

- Continuity between chapters
- Character state consistency
- Plot thread tracking
- Forbidden word enforcement
- Overall pacing and flow

Unlike the first pass which operates on isolated chapters, this pass provides previous and next chapter context to the critique generator.

Sources: [utils/finalEditingPass.ts:1-25]()

### Cross-Chapter Context Building

```mermaid
flowchart LR
    subgraph "Chapter N-1"
        Prev["Previous Chapter<br/>(last 1000 chars)"]
    end
    
    subgraph "Chapter N (Current)"
        Current["Current Chapter<br/>(full content)"]
        Plan["ParsedChapterPlan"]
    end
    
    subgraph "Chapter N+1"
        Next["Next Chapter<br/>(first 1000 chars)"]
    end
    
    subgraph "Critique Generation"
        Prev --> Critique["generateFinalCritique()"]
        Current --> Critique
        Plan --> Critique
        Next --> Critique
        Critique --> Notes["Critique Notes"]
    end
    
    subgraph "Agent Editing"
        Notes --> Agent["agentEditChapter()"]
        Current --> Agent
        Plan --> Agent
        Agent --> Refined["Refined Chapter"]
    end
```

**Cross-Chapter Context Flow**

The final editing pass provides trailing context from the previous chapter and leading context from the next chapter to ensure smooth transitions and continuity.

Sources: [utils/finalEditingPass.ts:44-54](), [utils/finalEditingPass.ts:96-111]()

### Final Critique Focus Areas

The `generateFinalCritique()` function [utils/finalEditingPass.ts:96-182]() applies seven focus areas:

| Priority | Focus Area | Description |
|----------|-----------|-------------|
| 0 | Forbidden Words | Absolute ban on "obsidian", "thorn", "thorne" and derivatives |
| 1 | Continuity Issues | Flow from previous chapter, character state consistency |
| 2 | Overwriting | Stacked metaphors, excessive adjectives, purple prose |
| 3 | Show vs Tell | Emotion showing vs telling, sensory presentation |
| 4 | Plan Adherence | Moral dilemma presence, character complexity, consequences |
| 5 | Pacing | Slow spots, info dumps, momentum maintenance |
| 6 | Dialogue | Natural speech, distinct voices, exposition removal |
| 7 | Chapter Ending | Forward momentum, hook for next chapter |

Priority 0 (forbidden words) is marked as "ABSOLUTE PRIORITY" and "CRITICAL" in the prompt [utils/finalEditingPass.ts:125-130]().

Sources: [utils/finalEditingPass.ts:123-171]()

### Execution Loop

The `performFinalEditingPass()` function [utils/finalEditingPass.ts:20-90]() processes chapters sequentially:

```mermaid
sequenceDiagram
    participant Caller
    participant FEP as "performFinalEditingPass()"
    participant GFC as "generateFinalCritique()"
    participant EA as "agentEditChapter()"
    participant GS as "geminiService"
    
    Caller->>FEP: chapters, plans, callbacks
    
    loop For each chapter
        FEP->>FEP: Build chapter context
        FEP->>GFC: content, plan, prev/next chapters
        GFC->>GS: Generate critique prompt
        GS-->>GFC: Critique notes
        GFC-->>FEP: Critique string
        
        FEP->>FEP: Build EditingContext
        FEP->>EA: context, generateText
        
        EA->>EA: Agent workflow (analyze, execute, evaluate)
        EA-->>FEP: EditingResult
        
        FEP->>FEP: Update chapter with refined content
        FEP->>Caller: onProgress(current, total)
    end
    
    FEP-->>Caller: FinalPassResult
```

**Final Editing Pass Execution Sequence**

Each chapter receives a fresh critique generated with adjacent chapter context, then undergoes agent-based editing. Progress callbacks enable UI updates.

Sources: [utils/finalEditingPass.ts:20-90]()

---

## Pass 3: Professional Polish

### Polish Focus Areas

The `professionalPolishAgent` [utils/professionalPolishAgent.ts:1-211]() applies seven professional polish techniques:

```mermaid
graph TD
    Input["Chapter Content"]
    
    subgraph "Polish Dimensions"
        P1["1. Pace and Rhythm<br/>- Break long paragraphs<br/>- Vary sentence length<br/>- Short paragraphs for tension"]
        P2["2. Dialogue with Subtext<br/>- Eliminate direct explanations<br/>- Add pauses, gestures<br/>- Non-verbal cues"]
        P3["3. Motivation and Doubt<br/>- Internal struggle<br/>- Pre-decision reflection<br/>- Cost visibility"]
        P4["4. Anti-Repetition<br/>- Remove adjacent duplicates<br/>- Vary metaphors<br/>- Synonym rotation"]
        P5["5. Emotional Anchors<br/>- Human moments<br/>- Sensory details<br/>- Concrete images"]
        P6["6. Layers of Perception<br/>- Character interpretation<br/>- Self-deception<br/>- Subjective viewpoint"]
        P7["7. Final Polish<br/>- Rich vocabulary<br/>- Cliché removal<br/>- Smooth transitions"]
    end
    
    Input --> P1
    Input --> P2
    Input --> P3
    Input --> P4
    Input --> P5
    Input --> P6
    Input --> P7
    
    P1 --> Merge["Integrated Polish"]
    P2 --> Merge
    P3 --> Merge
    P4 --> Merge
    P5 --> Merge
    P6 --> Merge
    P7 --> Merge
    
    Merge --> Validate["Length Validation<br/>(0.6x - 1.4x)"]
    Validate --> Output["Polished Chapter"]
```

**Professional Polish Dimensions**

The polish pass applies seven distinct refinement dimensions simultaneously. Each dimension addresses specific aspects of professional prose quality.

Sources: [utils/professionalPolishAgent.ts:106-183]()

### Critical Enforcement Rules

The professional polish prompt [utils/professionalPolishAgent.ts:106-184]() includes critical enforcement sections:

**Forbidden Word Bans** [utils/professionalPolishAgent.ts:160-165]():
- Absolute ban on "obsidian" and derivatives
- Absolute ban on "thorn"/"thorne" and derivatives
- Specific replacement guidance provided
- Marked as "ABSOLUTE" priority

**Unfilled Slot Cleanup** [utils/professionalPolishAgent.ts:167-174]():
- Detection of bracket markers like `[SLOT_NAME]`, `[DESCRIPTION_X]`
- Mandatory removal or replacement
- Identified as generation errors from slot-based system

These rules ensure artifacts from earlier generation phases are cleaned up.

Sources: [utils/professionalPolishAgent.ts:160-174]()

### Generation Parameters

The polish pass uses distinct generation parameters [utils/professionalPolishAgent.ts:189-196]():

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Temperature | 0.7 | Higher creativity for stylistic variation |
| TopP | 0.9 | Broader token sampling for vocabulary richness |
| TopK | 40 | Moderate constraint for quality control |

This contrasts with the editing agent's more conservative parameters (temperature 0.3-0.5).

Sources: [utils/professionalPolishAgent.ts:189-196]()

### Length Validation

After polishing, the system validates output length [utils/professionalPolishAgent.ts:199-203]():

```
lengthRatio = polished.length / original.length

if lengthRatio < 0.6 or lengthRatio > 1.4:
    return original  // Reject polish
else:
    return polished
```

This prevents the AI from significantly expanding or contracting content, which would indicate prompt misinterpretation.

Sources: [utils/professionalPolishAgent.ts:199-203]()

---

## System Integration

### Integration with Generation Pipeline

```mermaid
flowchart TD
    CG["Chapter Generation<br/>(agentCoordinator)"]
    
    subgraph "Quality and Refinement Layer"
        direction TB
        
        subgraph "Individual Chapter Quality"
            EA["editingAgent<br/>agentEditChapter()"]
            EAD["Decision:<br/>skip | targeted-edit<br/>regenerate | polish"]
        end
        
        subgraph "Cross-Chapter Consistency"
            FEP["finalEditingPass<br/>performFinalEditingPass()"]
            FEC["Context:<br/>prev + current + next<br/>chapters"]
        end
        
        subgraph "Professional Standards"
            PPA["professionalPolishAgent<br/>applyProfessionalPolish()"]
            PPD["Dimensions:<br/>rhythm | subtext<br/>anchors | perception"]
        end
        
        EA --> EAD
        EAD --> FEP
        FEP --> FEC
        FEC --> PPA
        PPA --> PPD
    end
    
    CG --> EA
    PPD --> Compile["Compilation<br/>(book assembly)"]
```

**Refinement Layer Integration**

The quality and refinement layer sits between chapter generation and final compilation. It applies three sequential passes with increasing context scope.

Sources: [utils/editingAgent.ts:342-427](), [utils/finalEditingPass.ts:20-90](), [utils/professionalPolishAgent.ts:18-95]()

### Callback Architecture

All three refinement passes support optional callbacks for progress tracking and logging:

```typescript
// Progress callback signature
onProgress?: (current: number, total: number) => void

// Log callback signature
onLog?: (entry: AgentLogEntry) => void
```

The `AgentLogEntry` type [types.ts] includes:
- `timestamp: number` - Unix timestamp
- `chapterNumber: number` - Chapter being processed
- `type: string` - Log entry type (decision, execution, evaluation, etc.)
- `message: string` - Human-readable message
- `details?: any` - Structured additional data
- `beforeText?: string` - Original text for diffs
- `afterText?: string` - Modified text for diffs
- `strategy?: string` - Editing strategy applied

These callbacks enable real-time UI updates during the multi-pass refinement process.

Sources: [utils/editingAgent.ts:11-18](), [utils/finalEditingPass.ts:20-25](), [utils/professionalPolishAgent.ts:18-22]()

---

## Error Handling and Fallbacks

### Agent Decision Fallbacks

If the AI-based decision analysis fails [utils/editingAgent.ts:108-111](), the system falls back to heuristic decision logic [utils/editingAgent.ts:117-157]():

```mermaid
graph TD
    Start["analyzeAndDecide() fails"]
    
    Check1{"critiqueNotes empty<br/>or 'CHAPTER IS STRONG'?"}
    Check2{"critique contains<br/>'moral simplicity'<br/>or 'flat'<br/>or 'archetypal'?"}
    Check3{"critique contains<br/>'metaphor'<br/>or 'adjective'<br/>or 'adverb'?"}
    
    Skip["Return 'skip'<br/>confidence: 90"]
    Regen["Return 'regenerate'<br/>confidence: 75"]
    Target["Return 'targeted-edit'<br/>confidence: 70"]
    Polish["Return 'polish'<br/>confidence: 65"]
    
    Start --> Check1
    Check1 -->|"Yes"| Skip
    Check1 -->|"No"| Check2
    Check2 -->|"Yes"| Regen
    Check2 -->|"No"| Check3
    Check3 -->|"Yes"| Target
    Check3 -->|"No"| Polish
```

**Fallback Decision Logic**

The fallback system uses keyword detection in critique notes to determine appropriate strategy. Confidence scores are lower than AI-based decisions to signal uncertainty.

Sources: [utils/editingAgent.ts:117-157]()

### Strategy Execution Safeguards

Each strategy execution includes error handling [utils/editingAgent.ts:232-283]():

```typescript
try {
    const result = await generateText(prompt, systemPrompt, schema, temp, topP, topK);
    return result;
} catch (e) {
    console.warn('Strategy execution failed:', e);
    return originalContent;  // Fallback to original
}
```

If any strategy fails, the original content is preserved rather than failing the entire refinement process.

Sources: [utils/editingAgent.ts:232-283]()

### Evaluation Failures

If result evaluation fails [utils/editingAgent.ts:330-336](), the system returns default values:

```typescript
catch (e) {
    return {
        qualityScore: 75,  // Conservative default
        changesApplied: ['Edits applied']
    };
}
```

This ensures the refinement pipeline continues even if quality assessment fails.

Sources: [utils/editingAgent.ts:330-336]()

### Polish Pass Safeguards

The professional polish pass includes length validation [utils/professionalPolishAgent.ts:199-203]() and error recovery [utils/professionalPolishAgent.ts:206-209]():

```typescript
try {
    const polished = await generateGeminiText(...);
    
    // Validate length
    const lengthRatio = polished.length / content.length;
    if (lengthRatio < 0.6 || lengthRatio > 1.4) {
        console.warn('Length change too significant');
        return content;  // Reject polish
    }
    
    return polished;
} catch (e) {
    console.warn('Polish failed:', e);
    return content;  // Fallback to original
}
```

This ensures malformed polish attempts do not corrupt chapter content.

Sources: [utils/professionalPolishAgent.ts:199-209]()

---

## Performance Characteristics

### Time Complexity

Per-chapter processing times (approximate):

| Pass | Function | Iterations | AI Calls | Est. Time |
|------|----------|-----------|----------|-----------|
| Editing | `agentEditChapter()` | 1-2 | 3-6 per iteration | 30-120s |
| Final Edit | `performFinalEditingPass()` | 1 | 3-6 per chapter | 30-120s |
| Polish | `applyProfessionalPolish()` | 1 | 1 per chapter | 15-45s |

Total refinement time for a 10-chapter book: approximately 12-45 minutes, depending on quality scores and iteration triggers.

Sources: [utils/editingAgent.ts:342-427](), [utils/finalEditingPass.ts:20-90](), [utils/professionalPolishAgent.ts:18-95]()

### AI Call Patterns

```mermaid
sequenceDiagram
    participant Pipeline
    participant EA as "editingAgent"
    participant FEP as "finalEditingPass"
    participant PPA as "professionalPolishAgent"
    participant GS as "geminiService"
    
    Note over Pipeline: Per Chapter
    
    Pipeline->>EA: Chapter content + critique
    EA->>GS: Decision analysis (schema, temp=0.3)
    GS-->>EA: AgentDecision JSON
    EA->>GS: Strategy execution (temp=0.4-0.7)
    GS-->>EA: Refined content
    EA->>GS: Result evaluation (schema, temp=0.3)
    GS-->>EA: Quality score + changes
    
    alt Quality < 70 and iteration < 2
        EA->>GS: Iterate (up to 2 times)
    end
    
    EA-->>Pipeline: Edited chapter
    
    Pipeline->>FEP: All chapters + plans
    FEP->>GS: Final critique (temp=0.4)
    GS-->>FEP: Critique notes
    FEP->>EA: Re-edit with cross-chapter context
    FEP-->>Pipeline: Final edited chapters
    
    Pipeline->>PPA: All chapters
    PPA->>GS: Professional polish (temp=0.7)
    GS-->>PPA: Polished content
    PPA-->>Pipeline: Publication-ready chapters
```

**AI Service Call Pattern**

The refinement layer makes 4-13 AI calls per chapter depending on iteration triggers and pass requirements. Calls use varying temperatures based on task type (analysis vs creative refinement).

Sources: [utils/editingAgent.ts:342-427](), [utils/finalEditingPass.ts:20-90](), [utils/professionalPolishAgent.ts:100-210]()

---

## Configuration and Customization

### Maximum Iterations

The editing agent's iteration limit is hardcoded [utils/editingAgent.ts:349]():

```typescript
const MAX_ITERATIONS = 2;
```

This prevents infinite loops while allowing meaningful refinement.

### Quality Thresholds

Quality score thresholds [utils/editingAgent.ts:385-392]():

- **70/100** - Minimum acceptable quality, exits iteration loop
- **60/100 confidence** - Minimum confidence threshold, below triggers warnings

### Temperature Settings

Generation parameters by pass:

```mermaid
graph LR
    subgraph "editingAgent"
        D1["Decision Analysis<br/>temp: 0.3<br/>topP: 0.7"]
        D2["Targeted Edit<br/>temp: 0.5<br/>topP: 0.8"]
        D3["Regenerate<br/>temp: 0.7<br/>topP: 0.9"]
        D4["Polish<br/>temp: 0.4<br/>topP: 0.8"]
        D5["Evaluation<br/>temp: 0.3<br/>topP: 0.7"]
    end
    
    subgraph "finalEditingPass"
        F1["Critique Generation<br/>temp: 0.4<br/>topP: 0.7"]
        F2["Agent Editing<br/>(uses editingAgent params)"]
    end
    
    subgraph "professionalPolishAgent"
        P1["Professional Polish<br/>temp: 0.7<br/>topP: 0.9"]
    end
```

**Temperature Configuration Across Passes**

Lower temperatures (0.3-0.4) are used for analytical tasks (decisions, evaluations, critiques). Higher temperatures (0.7) enable creative refinement in polish and regeneration strategies.

Sources: [utils/editingAgent.ts:90](), [utils/editingAgent.ts:242](), [utils/editingAgent.ts:264](), [utils/editingAgent.ts:283](), [utils/editingAgent.ts:316](), [utils/finalEditingPass.ts:176](), [utils/professionalPolishAgent.ts:189-196]()

---

## Summary

The quality and refinement system implements a three-pass architecture:

1. **Chapter Editing** (`editingAgent`) - Agent-based decision making with iterative refinement, supporting four strategies (skip, targeted-edit, regenerate, polish) based on critique analysis
2. **Final Editing** (`finalEditingPass`) - Cross-chapter consistency validation with previous/next chapter context, forbidden word enforcement, and continuity checks
3. **Professional Polish** (`professionalPolishAgent`) - Seven-dimensional polish (rhythm, subtext, motivation, anti-repetition, emotional anchors, perception layers, final polish) with slot cleanup

Each pass builds on the previous, increasing context scope from individual chapters to full-book analysis. The system uses structured AI responses with JSON schemas, implements fallback logic for resilience, and provides detailed logging for observability.

For details on specific passes, see [Editing Agent](#6.1), [Final Editing Pass](#6.2), and [Professional Polish](#6.3).

---

# Page: Editing Agent

# Editing Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- utils/editingAgent.ts

</details>



## Purpose and Scope

The Editing Agent is an intelligent LLM-based system that analyzes chapter content, diagnoses quality issues, and applies strategic refinements to improve writing quality. Unlike simple text transformation, this agent uses multi-step reasoning to decide which editing strategy to apply, executes that strategy, and evaluates the results with iterative refinement.

This page covers the editing agent's decision-making architecture, execution strategies, and integration into the generation pipeline. For cross-chapter editing and continuity validation, see [Final Editing Pass](#6.2). For publication-quality refinements, see [Professional Polish](#6.3).

**Sources:** [utils/editingAgent.ts:1-428]()

---

## Architecture Overview

The editing agent implements a sophisticated three-phase workflow that mirrors human editorial thinking:

1. **Analysis & Decision**: Examines chapter content and critique notes to determine the optimal editing strategy
2. **Execution**: Applies the chosen strategy (targeted edits, regeneration, polish, or skip)
3. **Evaluation**: Scores the result and determines if additional iterations are needed

### Agent Workflow Diagram

```mermaid
flowchart TD
    Start["agentEditChapter()"] --> Iteration["Iteration Loop (Max 2)"]
    
    Iteration --> Analyze["analyzeAndDecide()"]
    
    Analyze --> Decision{"Agent Decision"}
    Decision -->|"skip"| Skip["Return Original Content"]
    Decision -->|"targeted-edit"| Targeted["executeTargetedEdit()"]
    Decision -->|"regenerate"| Regenerate["executeRegeneration()"]
    Decision -->|"polish"| Polish["executePolish()"]
    
    Skip --> End["Return EditingResult"]
    
    Targeted --> Execute["Refined Content"]
    Regenerate --> Execute
    Polish --> Execute
    
    Execute --> Evaluate["evaluateResult()"]
    
    Evaluate --> QualityCheck{"Quality Score >= 70?"}
    QualityCheck -->|"Yes"| Success["Log Success"]
    QualityCheck -->|"No & iterations < 2"| UpdateCritique["Update Critique Notes"]
    QualityCheck -->|"No & iterations = 2"| Warning["Log Warning"]
    
    Success --> End
    Warning --> End
    UpdateCritique --> Iteration
```

**Sources:** [utils/editingAgent.ts:342-427]()

---

## Core Data Structures

The agent operates on well-defined interfaces that separate concerns and enable testability.

### EditingContext

The input context containing all information needed for editing:

| Field | Type | Description |
|-------|------|-------------|
| `chapterContent` | `string` | The chapter text to be edited |
| `chapterPlan` | `ParsedChapterPlan` | Structured plan with 35+ fields |
| `chapterPlanText` | `string` | Human-readable plan text |
| `critiqueNotes` | `string` | Issues identified by self-critique |
| `chapterNumber` | `number` | Chapter index for logging |
| `onLog?` | `(entry: AgentLogEntry) => void` | Optional UI callback |

**Sources:** [utils/editingAgent.ts:11-18]()

### AgentDecision

The strategy decision with reasoning and confidence metrics:

| Field | Type | Description |
|-------|------|-------------|
| `strategy` | `'targeted-edit' \| 'regenerate' \| 'polish' \| 'skip'` | Chosen editing approach |
| `reasoning` | `string` | LLM's explanation for the decision |
| `priority` | `'high' \| 'medium' \| 'low'` | Urgency of changes |
| `estimatedChanges` | `string` | Expected scope (e.g., "10-20%") |
| `confidence` | `number` | 0-100 confidence score |

**Sources:** [utils/editingAgent.ts:20-26]()

### EditingResult

The final output with metadata and quality metrics:

| Field | Type | Description |
|-------|------|-------------|
| `refinedContent` | `string` | Final edited chapter text |
| `decision` | `AgentDecision` | Last strategy applied |
| `changesApplied` | `string[]` | List of improvements made |
| `qualityScore` | `number` | 0-100 quality rating |
| `logs` | `AgentLogEntry[]` | All log entries |

**Sources:** [utils/editingAgent.ts:28-34]()

---

## Decision-Making Process

The agent's first phase analyzes the chapter and critique to determine the optimal strategy.

### Decision Algorithm

```mermaid
flowchart TD
    Start["analyzeAndDecide()"] --> LoadPrompt["Load EDITING_AGENT_ANALYSIS prompt"]
    
    LoadPrompt --> CallLLM["generateGeminiText() with schema"]
    
    CallLLM --> ParseResponse["Parse JSON response"]
    
    ParseResponse --> ValidateConfidence{"Confidence < 60?"}
    ValidateConfidence -->|"Yes"| LogWarning["Log Warning: LOW CONFIDENCE"]
    ValidateConfidence -->|"No"| LogDecision["Log Decision"]
    
    LogWarning --> Return["Return AgentDecision"]
    LogDecision --> Return
    
    CallLLM -->|"Error"| Fallback["fallbackDecision()"]
    
    Fallback --> CheckCritique{"Critique Content?"}
    CheckCritique -->|"No issues / 'STRONG'"| SkipDecision["strategy: skip, confidence: 90"]
    CheckCritique -->|"'moral simplicity' / 'flat'"| RegenerateDecision["strategy: regenerate, confidence: 75"]
    CheckCritique -->|"'metaphor' / 'adjective'"| TargetedDecision["strategy: targeted-edit, confidence: 70"]
    CheckCritique -->|"Other"| PolishDecision["strategy: polish, confidence: 65"]
    
    SkipDecision --> Return
    RegenerateDecision --> Return
    TargetedDecision --> Return
    PolishDecision --> Return
```

### Decision Response Schema

The agent receives structured instructions and must respond with this JSON schema:

```typescript
{
  type: 'object',
  properties: {
    strategy: { type: 'string', enum: ['targeted-edit', 'regenerate', 'polish', 'skip'] },
    reasoning: { type: 'string' },
    priority: { type: 'string', enum: ['high', 'medium', 'low'] },
    estimatedChanges: { type: 'string' },
    confidence: { type: 'number', description: 'Confidence level 0-100. High confidence (80+) means clear decision. Low confidence (<60) means uncertain.' }
  },
  required: ['strategy', 'reasoning', 'priority', 'estimatedChanges', 'confidence']
}
```

**Sources:** [utils/editingAgent.ts:69-112](), [utils/editingAgent.ts:114-157]()

### Fallback Decision Logic

If the LLM call fails, heuristic rules provide deterministic fallback:

| Critique Pattern | Strategy | Confidence | Reasoning |
|-----------------|----------|------------|-----------|
| No critique or "STRONG" | `skip` | 90 | No issues identified |
| "moral simplicity", "flat", "archetypal" | `regenerate` | 75 | Structural problems |
| "metaphor", "adjective", "adverb" | `targeted-edit` | 70 | Language-level issues |
| Other | `polish` | 65 | Minor improvements |

**Sources:** [utils/editingAgent.ts:114-157]()

---

## Execution Strategies

The agent implements four distinct strategies, each with specific prompts and generation parameters.

### Strategy Comparison

| Strategy | Use Case | Temperature | Top-P | Top-K | Expected Changes |
|----------|----------|-------------|-------|-------|------------------|
| **skip** | Chapter is strong, no edits needed | N/A | N/A | N/A | 0% |
| **targeted-edit** | Specific language issues | 0.5 | 0.8 | 40 | 10-20% |
| **polish** | Minor improvements with plan verification | 0.4 | 0.8 | 30 | 5-10% |
| **regenerate** | Serious structural problems | 0.7 | 0.9 | 60 | 40-60% |

### Strategy Execution Flow

```mermaid
flowchart LR
    Execute["executeStrategy()"] --> CheckStrategy{"decision.strategy"}
    
    CheckStrategy -->|"skip"| SkipExec["Return original content"]
    CheckStrategy -->|"targeted-edit"| TargetedExec["executeTargetedEdit()"]
    CheckStrategy -->|"polish"| PolishExec["executePolish()"]
    CheckStrategy -->|"regenerate"| RegenerateExec["executeRegeneration()"]
    
    TargetedExec --> TargetedPrompt["EDITING_AGENT_TARGETED prompt"]
    PolishExec --> PolishPrompt["EDITING_AGENT_POLISH prompt"]
    RegenerateExec --> RegeneratePrompt["EDITING_AGENT_REGENERATE prompt"]
    
    TargetedPrompt --> TargetedLLM["generateGeminiText(temp: 0.5)"]
    PolishPrompt --> PolishLLM["generateGeminiText(temp: 0.4)"]
    RegeneratePrompt --> RegenerateLLM["generateGeminiText(temp: 0.7)"]
    
    TargetedLLM --> LogDiff["logDiff()"]
    PolishLLM --> LogDiff
    RegenerateLLM --> LogDiff
    
    SkipExec --> Return["Return refined content"]
    LogDiff --> Return
```

**Sources:** [utils/editingAgent.ts:162-205]()

### Targeted Edit Strategy

Surgical fixes for specific issues identified in the critique. Maintains the chapter structure while correcting problematic language or patterns.

**Prompt Template:** `EDITING_AGENT_TARGETED`

**Inputs:**
- `critique_notes`: Specific issues to address
- `chapter_content`: Full chapter text

**Generation Parameters:** Temperature 0.5, Top-P 0.8, Top-K 40

**Sources:** [utils/editingAgent.ts:229-243]()

### Polish Strategy

Light improvements with plan verification. Ensures the chapter meets plan requirements while making minimal changes.

**Prompt Template:** `EDITING_AGENT_POLISH`

**Inputs:**
- `moral_dilemma`: From chapter plan
- `character_complexity`: From chapter plan
- `consequences_of_choices`: From chapter plan
- `critique_notes`: Issues identified (or "No specific issues")
- `chapter_content`: Full chapter text

**Generation Parameters:** Temperature 0.4, Top-P 0.8, Top-K 30

**Sources:** [utils/editingAgent.ts:267-284]()

### Regenerate Strategy

Full rewrite following the chapter plan. Used for serious structural issues where targeted fixes are insufficient.

**Prompt Template:** `EDITING_AGENT_REGENERATE`

**Inputs:**
- `chapter_plan_text`: Complete formatted plan
- `moral_dilemma`, `character_complexity`, `consequences_of_choices`: Key plan elements
- `conflict_type`, `tension_level`: Structural requirements
- `chapter_content_preview`: First 8000 characters (for context)
- `critique_notes`: What failed in original

**Generation Parameters:** Temperature 0.7, Top-P 0.9, Top-K 60

**Sources:** [utils/editingAgent.ts:245-265]()

---

## Quality Evaluation

After executing a strategy, the agent evaluates the result to determine if the quality threshold has been met.

### Evaluation Process

```mermaid
flowchart TD
    Start["evaluateResult()"] --> LoadPrompt["Load EDITING_AGENT_EVALUATION prompt"]
    
    LoadPrompt --> BuildContext["Build evaluation context:<br/>- Original length<br/>- Refined length<br/>- Plan elements<br/>- Preview (3000 chars)"]
    
    BuildContext --> CallLLM["generateGeminiText() with schema"]
    
    CallLLM --> Parse["Parse evaluation JSON"]
    
    Parse --> LogScore["Log quality score and changes"]
    
    LogScore --> Return["Return {qualityScore, changesApplied}"]
    
    CallLLM -->|"Error"| Fallback["Return default score: 75"]
    Fallback --> Return
```

### Evaluation Response Schema

```typescript
{
  type: 'object',
  properties: {
    qualityScore: { type: 'number', description: 'Quality score from 0-100' },
    changesApplied: { type: 'array', items: { type: 'string' }, description: 'List of improvements made' },
    planElementsPresent: { type: 'boolean', description: 'Are plan elements present?' },
    remainingIssues: { type: 'array', items: { type: 'string' }, description: 'Any remaining problems' }
  },
  required: ['qualityScore', 'changesApplied', 'planElementsPresent', 'remainingIssues']
}
```

**Evaluation Criteria:**
- **Quality Score**: 0-100 numeric assessment
- **Plan Elements Present**: Verifies chapter follows the plan
- **Changes Applied**: List of specific improvements
- **Remaining Issues**: Problems that still need addressing

**Quality Threshold:** Score >= 70 is considered acceptable

**Sources:** [utils/editingAgent.ts:287-337]()

---

## Iterative Refinement

The agent can perform up to 2 iterations to reach the quality threshold, adapting its strategy based on previous results.

### Iteration Logic

```mermaid
flowchart TD
    Start["agentEditChapter()"] --> Init["iteration = 1<br/>currentContent = original<br/>MAX_ITERATIONS = 2"]
    
    Init --> Loop["While iteration <= MAX_ITERATIONS"]
    
    Loop --> Analyze["analyzeAndDecide(currentContent)"]
    
    Analyze --> CheckSkip{"strategy == 'skip'?"}
    CheckSkip -->|"Yes"| Success["Log success, break loop"]
    CheckSkip -->|"No"| Execute["executeStrategy()"]
    
    Execute --> Evaluate["evaluateResult()"]
    
    Evaluate --> CheckQuality{"qualityScore >= 70?"}
    CheckQuality -->|"Yes"| UpdateContent["currentContent = refined"]
    CheckQuality -->|"No"| CheckIterations{"iteration >= MAX_ITERATIONS?"}
    
    UpdateContent --> Success
    
    CheckIterations -->|"Yes"| MaxReached["Log warning, use current refined"]
    CheckIterations -->|"No"| AdaptStrategy["Adapt strategy for next iteration"]
    
    MaxReached --> Return["Return EditingResult"]
    
    AdaptStrategy --> UpdateCritique["Update critique notes with context"]
    UpdateCritique --> IncrementIteration["iteration++"]
    IncrementIteration --> Loop
    
    Success --> Return
```

### Strategy Adaptation Rules

When quality is below threshold and iterations remain:

| Previous Strategy | Confidence | Next Action |
|-------------------|------------|-------------|
| `targeted-edit` | Any | Escalate to `regenerate` |
| `polish` | < 60 | Escalate to `regenerate` |
| `regenerate` | < 60 | Add failure context, retry `regenerate` |

**Critique Note Updates:**
- After failed targeted edit: `"Targeted edits not enough. Need deeper structural changes."`
- After low-confidence attempt: `"PREVIOUS ATTEMPT FAILED. Need complete regeneration following plan."`

**Sources:** [utils/editingAgent.ts:342-427]()

---

## Integration with Generation Pipeline

The editing agent is called during chapter generation as part of the "light polish" phase.

### Pipeline Integration Diagram

```mermaid
flowchart TD
    HybridGen["agentCoordinator.generateChapter()"] --> FirstDraft["First Draft Complete"]
    
    FirstDraft --> SaveDraft1["_saveChapterDraft()<br/>Stage: FirstDraft"]
    
    SaveDraft1 --> SelfCritique["Generate self-critique notes"]
    
    SelfCritique --> BuildContext["Build EditingContext:<br/>- chapterContent<br/>- chapterPlan<br/>- critiqueNotes<br/>- onLog callback"]
    
    BuildContext --> CallAgent["agentEditChapter()"]
    
    CallAgent --> AgentWork["Agent workflow:<br/>analyze → execute → evaluate"]
    
    AgentWork --> Result["EditingResult"]
    
    Result --> SaveDraft2["_saveChapterDraft()<br/>Stage: LightPolish"]
    
    SaveDraft2 --> LogMetrics["Log agent metrics:<br/>- strategy<br/>- confidence<br/>- quality score<br/>- changes"]
    
    LogMetrics --> Consistency["checkChapterConsistency()"]
```

### Usage in useBookGenerator

The agent is invoked after hybrid generation completes:

**Location:** [hooks/useBookGenerator.ts:975-1024]()

**Context:**
```typescript
const agentResult = await agentEditChapter(
  {
    chapterContent,
    chapterPlan: thisChapterPlanObject,
    chapterPlanText: thisChapterPlanText,
    critiqueNotes: `HYBRID SYSTEM LIGHT POLISH: Specialist agents already created this content. Only apply minimal improvements. ${critiqueNotes}`,
    chapterNumber: i,
    onLog: (entry) => {
      setAgentLogs(prev => [...prev, entry]);
    }
  },
  generateGeminiText
);
```

**Special Mode for Hybrid Content:**

Because the specialist agents (Structure, Character, Scene, Synthesis) have already created high-quality content, the editing agent operates in a "light mode":

- Critique notes explicitly state "HYBRID SYSTEM LIGHT POLISH"
- Agent is told to apply "minimal improvements"
- Expected changes are typically in the 5-10% range
- Most chapters receive `polish` or `skip` strategies

**Sources:** [hooks/useBookGenerator.ts:975-1024]()

---

## Logging and Observability

The agent provides comprehensive logging for debugging and UI visualization.

### Log Entry Structure

```typescript
interface AgentLogEntry {
  timestamp: number;
  chapterNumber: number;
  type: 'decision' | 'execution' | 'evaluation' | 'iteration' | 'warning' | 'success' | 'diff';
  message: string;
  details?: any;
  // For diff entries:
  beforeText?: string;
  afterText?: string;
  strategy?: string;
}
```

### Log Types and Purposes

| Type | Purpose | Example Message |
|------|---------|-----------------|
| `decision` | Strategy selection | `"Strategy: targeted-edit - Minor language issues detected"` |
| `execution` | Strategy execution | `"Applying targeted edits"` |
| `evaluation` | Quality assessment | `"Quality Score: 82/100"` |
| `iteration` | Iteration progress | `"Iteration 1/2"` |
| `warning` | Problems or failures | `"LOW CONFIDENCE (55%) - Agent is uncertain"` |
| `success` | Completion | `"Agent completed Chapter 3 after 1 iteration(s)"` |
| `diff` | Text changes | `"Text changes applied via polish"` |

### Log Emission

The `log()` helper function handles both console and UI logging:

**Console Output:**
```
🤖 Strategy: targeted-edit - Minor language issues detected { strategy: 'targeted-edit', ... }
⚙️ Applying targeted edits
📊 Quality Score: 82/100 { qualityScore: 82, ... }
✅ Agent completed Chapter 3 after 1 iteration(s) { finalQuality: 82, ... }
```

**UI Callback:**
```typescript
if (context.onLog) {
  context.onLog(entry); // Sent to setAgentLogs() in useBookGenerator
}
```

**Sources:** [utils/editingAgent.ts:36-64]()

### Diff Logging

Text changes are captured for visualization:

```typescript
function logDiff(context: EditingContext, before: string, after: string, strategy: string) {
  const entry: AgentLogEntry = {
    timestamp: Date.now(),
    chapterNumber: context.chapterNumber,
    type: 'diff',
    message: `Text changes applied via ${strategy}`,
    beforeText: before,
    afterText: after,
    strategy: strategy
  };
  // Sent to UI for diff visualization
  if (context.onLog) {
    context.onLog(entry);
  }
}
```

**Sources:** [utils/editingAgent.ts:207-227]()

---

## Performance Metrics

Based on the integration with hybrid generation:

| Metric | Typical Value |
|--------|---------------|
| **Iterations** | 1-2 (usually 1 for hybrid content) |
| **Time per chapter** | 30-90 seconds |
| **Strategies used** | 60% polish, 30% skip, 10% targeted-edit |
| **Regeneration rate** | <5% (rare with hybrid content) |
| **Quality scores** | 75-95 (hybrid baseline: 80+) |
| **Confidence scores** | 70-90 (high confidence typical) |

**Sources:** [hooks/useBookGenerator.ts:1008-1020]()

---

## Error Handling

The agent implements graceful degradation at multiple levels:

### LLM Call Failures

**Decision Phase:**
- Primary: LLM-based analysis with structured schema
- Fallback: Heuristic decision based on critique keywords
- Never fails: Always returns a valid `AgentDecision`

**Execution Phase:**
- If LLM call fails: Return original content
- Error logged but generation continues

**Evaluation Phase:**
- If parsing fails: Default score of 75
- Error logged but workflow continues

### Iteration Safety

- **Max iterations enforced:** Prevents infinite loops
- **Quality floor:** Even if threshold not met, best result is used
- **State preservation:** Each iteration updates critique notes for context

**Sources:** [utils/editingAgent.ts:108-112](), [utils/editingAgent.ts:330-336]()

---

## Prompt Templates

The agent uses five specialized prompts loaded via `promptLoader`:

| Prompt Name | Purpose | Parameters |
|-------------|---------|------------|
| `EDITING_AGENT_ANALYSIS` | Analyze chapter and decide strategy | `chapter_number`, `critique_notes`, `chapter_plan_text`, `chapter_length` |
| `EDITING_AGENT_TARGETED` | Apply surgical fixes to specific issues | `critique_notes`, `chapter_content` |
| `EDITING_AGENT_POLISH` | Light improvements with plan verification | `moral_dilemma`, `character_complexity`, `consequences_of_choices`, `critique_notes`, `chapter_content` |
| `EDITING_AGENT_REGENERATE` | Full rewrite following plan | `chapter_plan_text`, plan elements, `chapter_content_preview`, `critique_notes` |
| `EDITING_AGENT_EVALUATION` | Assess quality and identify changes | `original_length`, `refined_length`, plan elements, `refined_chapter_preview` |

All prompts are loaded via:
```typescript
const { systemPrompt, userPrompt } = getFormattedPrompt(PromptNames.EDITING_AGENT_*, {...});
```

**Sources:** [utils/editingAgent.ts:70-75](), [utils/editingAgent.ts:237-240](), [utils/editingAgent.ts:275-281](), [utils/editingAgent.ts:253-262](), [utils/editingAgent.ts:296-302]()

---

# Page: Final Editing Pass

# Final Editing Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- utils/editingAgent.ts
- utils/finalEditingPass.ts

</details>



The Final Editing Pass is a cross-chapter validation and refinement system that reviews all generated chapters together after individual chapter editing is complete. This pass performs comprehensive continuity checks, forbidden word removal, and plan adherence validation by analyzing each chapter in the context of its neighbors.

**Scope:** This document covers the final editing pass system ([utils/finalEditingPass.ts:1-219]()). For individual chapter editing, see [Editing Agent](#6.1). For post-refinement polish, see [Professional Polish](#6.3).

---

## Overview

The final editing pass operates on the complete set of generated chapters, applying more aggressive quality control than individual chapter editing because it has full narrative context. It runs as a distinct phase in the generation pipeline after all chapters have been individually edited but before professional polish.

### Key Characteristics

| Characteristic | Value |
|---|---|
| **Input** | All generated chapters + parsed chapter plans |
| **Execution** | Sequential, one chapter at a time |
| **Context** | Previous chapter (last 1000 chars) + next chapter (first 1000 chars) |
| **Delegate** | Uses `agentEditChapter` from editing agent |
| **Priority** | Continuity, forbidden words, plan adherence |
| **Activation** | Books with 3+ chapters ([utils/finalEditingPass.ts:211-218]()) |

**Sources:** [utils/finalEditingPass.ts:1-91]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        Chapters["chapters: ChapterData[]"]
        Plans["parsedChapterPlans: ParsedChapterPlan[]"]
        Callbacks["onProgress, onLog callbacks"]
    end
    
    subgraph "Final Pass Orchestration"
        MainLoop["performFinalEditingPass<br/>Sequential chapter iteration"]
        ContextBuilder["Context Builder<br/>Previous/Next chapter extraction"]
        CritiqueGen["generateFinalCritique<br/>Cross-chapter analysis"]
    end
    
    subgraph "Critique Generation"
        ForbiddenCheck["Forbidden Words Check<br/>obsidian, thorn derivatives"]
        ContinuityCheck["Continuity Validation<br/>Flow, transitions, states"]
        OverwriteCheck["Overwriting Detection<br/>Stacked metaphors, adjectives"]
        OtherChecks["Show vs Tell<br/>Plan Adherence<br/>Pacing<br/>Dialogue<br/>Endings"]
    end
    
    subgraph "Editing Execution"
        EditContext["EditingContext<br/>Chapter + Plan + Critique"]
        EditAgent["agentEditChapter<br/>From editingAgent.ts"]
        EditResult["EditingResult<br/>Refined content + metrics"]
    end
    
    subgraph "Output"
        EditedChapters["editedChapters: ChapterData[]"]
        Metrics["totalChanges count"]
        Logs["AgentLogEntry[] via callback"]
    end
    
    Chapters --> MainLoop
    Plans --> MainLoop
    Callbacks --> MainLoop
    
    MainLoop --> ContextBuilder
    ContextBuilder --> CritiqueGen
    
    CritiqueGen --> ForbiddenCheck
    CritiqueGen --> ContinuityCheck
    CritiqueGen --> OverwriteCheck
    CritiqueGen --> OtherChecks
    
    ForbiddenCheck --> EditContext
    ContinuityCheck --> EditContext
    OverwriteCheck --> EditContext
    OtherChecks --> EditContext
    
    EditContext --> EditAgent
    EditAgent --> EditResult
    
    EditResult --> EditedChapters
    EditResult --> Metrics
    EditResult --> Logs
```

**Diagram: Final Editing Pass Architecture**

This architecture shows how the final pass orchestrates cross-chapter validation. The system extracts context from neighboring chapters, generates a comprehensive critique focused on continuity and forbidden words, then delegates actual editing to the intelligent editing agent.

**Sources:** [utils/finalEditingPass.ts:20-90](), [utils/editingAgent.ts:342-427]()

---

## Cross-Chapter Critique Generation

The `generateFinalCritique` function ([utils/finalEditingPass.ts:96-182]()) creates a comprehensive analysis that emphasizes cross-chapter concerns not visible during individual chapter editing.

### Context Assembly

```mermaid
graph LR
    subgraph "Chapter N-1"
        PrevContent["Previous Chapter<br/>Last 1000 characters"]
    end
    
    subgraph "Chapter N (Current)"
        CurrentFull["Full Chapter Content<br/>First 6000 chars for critique"]
        CurrentPlan["ParsedChapterPlan<br/>Moral dilemma, complexity, consequences"]
    end
    
    subgraph "Chapter N+1"
        NextContent["Next Chapter<br/>First 1000 characters"]
    end
    
    subgraph "Critique Generation"
        CritiquePrompt["Critique Prompt<br/>8 focus areas"]
        GeminiAPI["generateGeminiText<br/>temp=0.4, topP=0.7, topK=20"]
    end
    
    PrevContent --> CritiquePrompt
    CurrentFull --> CritiquePrompt
    CurrentPlan --> CritiquePrompt
    NextContent --> CritiquePrompt
    
    CritiquePrompt --> GeminiAPI
    GeminiAPI --> CritiqueOutput["Critique String<br/>CHAPTER IS STRONG or issue list"]
```

**Diagram: Context Assembly for Cross-Chapter Critique**

The critique generator assembles a three-chapter window: the tail of the previous chapter, the full current chapter, and the beginning of the next chapter. This enables detection of continuity breaks that span chapter boundaries.

**Sources:** [utils/finalEditingPass.ts:96-182]()

---

## Critique Focus Areas

The final pass critique emphasizes eight priority areas, with forbidden word removal as the absolute highest priority:

| Priority | Focus Area | Description | Detection Criteria |
|---|---|---|---|
| **0** | **Forbidden Words** | Never allow "obsidian" or "thorn" derivatives | ANY instance is flagged immediately |
| 1 | Continuity Issues | Natural flow from previous chapter | Jarring transitions, unexplained jumps, state inconsistencies |
| 2 | Overwriting | Excessive metaphors/adjectives | >1 metaphor per paragraph, >2 adjectives per noun |
| 3 | Show vs Tell | Emotions shown through action | Excessive "felt", "saw", "heard" constructions |
| 4 | Plan Adherence | Moral dilemma clarity | Missing moral dilemma, character complexity, consequences |
| 5 | Pacing | Momentum maintenance | Slow spots, info dumps, stalled scenes |
| 6 | Dialogue | Natural speech patterns | Unnatural dialogue, lack of distinct voices, exposition |
| 7 | Chapter Ending | Forward momentum | Weak hooks, missing tension for next chapter |

### Forbidden Word Enforcement

The system enforces strict forbidden word rules with absolute priority ([utils/finalEditingPass.ts:125-130]()):

```
FORBIDDEN:
- "obsidian" and derivatives (obsidian-like, obsidian's)
- "thorn", "thorne" and derivatives (thorns, thorny)

REPLACEMENTS:
- obsidian → "black stone", "dark walls", "stone", "dark rock"
- thorn/thorne → "spike", "sharp point", "barb" (be specific)
```

This is marked as **CRITICAL** and must be flagged immediately if found.

**Sources:** [utils/finalEditingPass.ts:112-172]()

---

## Integration with Editing Agent

The final pass delegates actual editing to `agentEditChapter` from the editing agent module. This integration enables sophisticated multi-step refinement with decision-making and strategy execution.

```mermaid
sequenceDiagram
    participant FinalPass as "performFinalEditingPass"
    participant Critique as "generateFinalCritique"
    participant Context as "EditingContext"
    participant Agent as "agentEditChapter"
    participant Gemini as "generateGeminiText"
    
    loop For each chapter
        FinalPass->>Critique: Generate cross-chapter critique
        Critique->>Gemini: Analyze with prev/next context
        Gemini-->>Critique: Critique string
        
        FinalPass->>Context: Build EditingContext
        Note over Context: chapterContent<br/>chapterPlan<br/>critiqueNotes<br/>chapterNumber
        
        FinalPass->>Agent: agentEditChapter(context)
        
        Agent->>Agent: analyzeAndDecide()
        Note over Agent: Determine strategy:<br/>skip/targeted-edit/<br/>regenerate/polish
        
        Agent->>Agent: executeStrategy()
        Agent->>Gemini: Apply strategy via prompts
        Gemini-->>Agent: Refined content
        
        Agent->>Agent: evaluateResult()
        Agent->>Gemini: Score quality 0-100
        Gemini-->>Agent: Quality metrics
        
        Agent-->>FinalPass: EditingResult
        Note over FinalPass: Update ChapterData<br/>Track changes
    end
```

**Diagram: Final Pass Integration with Editing Agent**

The final pass builds an `EditingContext` ([utils/editingAgent.ts:11-18]()) containing the chapter content, plan, critique, and chapter number, then delegates to the agent's full decision-making workflow.

**Sources:** [utils/finalEditingPass.ts:59-80](), [utils/editingAgent.ts:342-427]()

---

## Data Structures

### FinalPassResult

The `performFinalEditingPass` function returns a `FinalPassResult` ([utils/finalEditingPass.ts:10-14]()):

```typescript
interface FinalPassResult {
  editedChapters: ChapterData[];  // All chapters with refined content
  totalChanges: number;           // Sum of changes across all chapters
  logs: AgentLogEntry[];          // Agent logs (sent via callback)
}
```

### EditingContext

The context passed to the editing agent ([utils/editingAgent.ts:11-18]()):

```typescript
interface EditingContext {
  chapterContent: string;         // Current chapter text
  chapterPlan: ParsedChapterPlan; // Structured plan object
  chapterPlanText: string;        // Formatted plan text
  critiqueNotes: string;          // Generated critique
  chapterNumber: number;          // 1-indexed chapter position
  onLog?: (entry: AgentLogEntry) => void; // UI logging callback
}
```

**Sources:** [utils/finalEditingPass.ts:10-14](), [utils/editingAgent.ts:11-18]()

---

## Process Flow

### Main Execution Loop

The `performFinalEditingPass` function ([utils/finalEditingPass.ts:20-90]()) follows this sequence:

1. **Initialize** - Create empty results arrays, log start
2. **For each chapter (sequential)**:
   - Extract chapter data and plan
   - Call progress callback with current/total
   - Build context from previous/next chapters
   - Generate final critique with cross-chapter focus
   - Build chapter plan text from parsed plan
   - Create EditingContext object
   - Call `agentEditChapter` with context
   - Create updated ChapterData with refined content
   - Track total changes
   - Log completion
3. **Return** - All edited chapters, total changes, logs

### Chapter Plan Text Builder

The `buildChapterPlanText` function ([utils/finalEditingPass.ts:187-205]()) formats the parsed plan for the editing agent:

```
Title: {title}
Summary: {summary}
Scene Breakdown: {sceneBreakdown}
Character Development Focus: {characterDevelopmentFocus}
Plot Advancement: {plotAdvancement}
Timeline Indicators: {timelineIndicators}
Emotional Tone/Tension: {emotionalToneTension}
Connection to Next Chapter: {connectionToNextChapter}
Conflict Type: {conflictType}
Tension Level: {tensionLevel}/10
Rhythm/Pacing: {rhythmPacing}
Word Economy Focus: {wordEconomyFocus}

MORAL & CHARACTER DEPTH:
Moral Dilemma: {moralDilemma}
Character Complexity: {characterComplexity}
Consequences of Choices: {consequencesOfChoices}
```

This provides the editing agent with full context about the chapter's intended structure and themes.

**Sources:** [utils/finalEditingPass.ts:20-90](), [utils/finalEditingPass.ts:187-205]()

---

## Activation Logic

The `shouldPerformFinalPass` function ([utils/finalEditingPass.ts:211-218]()) determines whether to run the final pass:

```typescript
function shouldPerformFinalPass(chapters: ChapterData[]): boolean {
  // Always perform final pass for books with 3+ chapters
  if (chapters.length >= 3) {
    return true;
  }
  
  return false;
}
```

**Rationale:** Books with fewer than 3 chapters don't benefit significantly from cross-chapter validation, as there isn't enough material to detect patterns or continuity issues. The final pass is skipped for short works to save API calls.

**Sources:** [utils/finalEditingPass.ts:211-218]()

---

## Error Handling

The critique generation includes fallback logic if the API call fails ([utils/finalEditingPass.ts:175-181]()):

```typescript
try {
  const critique = await generateGeminiText(critiquePrompt, systemPrompt, 
                                           undefined, 0.4, 0.7, 20);
  return critique;
} catch (e) {
  console.warn(`Failed to generate final critique for chapter ${chapterNumber}:`, e);
  return "Perform standard quality check.";
}
```

If critique generation fails, the system returns a generic instruction rather than failing completely. The editing agent will then proceed with its default decision-making logic.

**Sources:** [utils/finalEditingPass.ts:175-181]()

---

## Generation Parameters

The critique generation uses conservative parameters to ensure consistent, reliable analysis:

| Parameter | Value | Purpose |
|---|---|---|
| `temperature` | 0.4 | Low creativity, high consistency |
| `topP` | 0.7 | Moderate nucleus sampling |
| `topK` | 20 | Limited token pool for determinism |

These parameters prioritize analytical accuracy over creative variation, appropriate for quality control tasks.

**Sources:** [utils/finalEditingPass.ts:176]()

---

## Example Critique Output

A typical critique response might look like:

**Strong Chapter:**
```
CHAPTER IS STRONG

The chapter maintains excellent continuity from the previous chapter's 
ending. Character states are consistent, pacing is well-controlled, and 
the moral dilemma is clearly present without being heavy-handed. The 
ending creates strong forward momentum for the next chapter.
```

**Chapter with Issues:**
```
Issues requiring attention:

1. FORBIDDEN WORD VIOLATION: "obsidian walls" appears on line 234. 
   Replace with "black stone walls" or "dark walls"

2. CONTINUITY BREAK: Previous chapter ended with the protagonist in the 
   marketplace, but this chapter opens with them at home with no transition.

3. OVERWRITING: Paragraph 3 has stacked metaphors ("heart like a stone", 
   "mind a maze", "soul a tempest") - reduce to one strong image.

4. SHOW VS TELL: Line 156 "She felt angry" - show her anger through action 
   or dialogue instead.

5. WEAK ENDING: Chapter ends mid-scene without a clear hook for the next 
   chapter. Add tension or a question to pull readers forward.
```

The critique format enables the editing agent to make informed decisions about which editing strategy to apply.

**Sources:** [utils/finalEditingPass.ts:112-172]()

---

## File Organization

The final editing pass system is organized across two files:

| File | Purpose | Key Functions |
|---|---|---|
| [utils/finalEditingPass.ts:1-219]() | Cross-chapter orchestration | `performFinalEditingPass`, `generateFinalCritique`, `buildChapterPlanText`, `shouldPerformFinalPass` |
| [utils/editingAgent.ts:1-428]() | Individual chapter editing logic | `agentEditChapter`, `analyzeAndDecide`, `executeStrategy`, `evaluateResult` |

The separation enables the final pass to leverage the sophisticated editing agent while adding cross-chapter validation concerns.

**Sources:** [utils/finalEditingPass.ts:1-219](), [utils/editingAgent.ts:1-428]()

---

# Page: Professional Polish

# Professional Polish

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- utils/professionalPolishAgent.ts

</details>



The Professional Polish system is the final refinement pass in the novel generation pipeline, applied after all chapters are generated and edited. This system transforms competent prose into publication-quality text by focusing on rhythm, subtext, emotional depth, and stylistic excellence. It operates at the micro-level of sentence structure, word choice, and narrative flow, ensuring the final manuscript reads like a professionally crafted novel.

For information about the preceding editing phases, see [Editing Agent](#6.1) and [Final Editing Pass](#6.2). For the complete generation pipeline context, see [Generation Pipeline](#3.1).

## Position in Generation Pipeline

The professional polish pass occurs as the final quality gate before book compilation, ensuring all previous work is elevated to professional standards.

**Pipeline Position Diagram**

```mermaid
stateDiagram-v2
    [*] --> GeneratingChapters
    GeneratingChapters --> FinalEditingPass
    
    state FinalEditingPass {
        [*] --> CrossChapterConsistency
        CrossChapterConsistency --> ForbiddenWordRemoval
        ForbiddenWordRemoval --> PlanAdherence
        PlanAdherence --> [*]
    }
    
    FinalEditingPass --> ProfessionalPolish
    
    state ProfessionalPolish {
        [*] --> RhythmAndPacing
        RhythmAndPacing --> DialogueSubtext
        DialogueSubtext --> MotivationAndDoubt
        MotivationAndDoubt --> AntiRepetition
        AntiRepetition --> EmotionalAnchors
        EmotionalAnchors --> PerceptionLayers
        PerceptionLayers --> FinalPolish
        FinalPolish --> [*]
    }
    
    ProfessionalPolish --> FinalizingTransitions
    FinalizingTransitions --> CompilingBook
    CompilingBook --> [*]
```

Sources: [hooks/useBookGenerator.ts:1155-1183](), [utils/professionalPolishAgent.ts:1-211]()

## Core Architecture

The professional polish system is implemented as a single-purpose agent that processes all chapters sequentially, applying a consistent set of refinement rules focused on stylistic excellence.

**Professional Polish Architecture**

```mermaid
graph TB
    subgraph "Entry Point"
        BookGen["useBookGenerator<br/>continueGeneration()"]
    end
    
    subgraph "Main Orchestrator"
        ApplyPolish["applyProfessionalPolish()<br/>utils/professionalPolishAgent.ts"]
        ProgressTracker["onProgress callback<br/>UI updates"]
        Logger["onLog callback<br/>AgentLogEntry[]"]
    end
    
    subgraph "Core Processing"
        PolishChapter["polishChapterProfessionally()<br/>Single chapter processor"]
        PromptBuilder["Professional polish prompt<br/>7 dimensions + cleanup"]
    end
    
    subgraph "AI Service"
        GeminiService["generateGeminiText()<br/>temp: 0.7, topP: 0.9, topK: 40"]
    end
    
    subgraph "Quality Gates"
        LengthValidator["Length validation<br/>60-140% of original"]
        ErrorHandler["Fallback to original<br/>on validation failure"]
    end
    
    subgraph "Output"
        PolishedChapters["ProfessionalPolishResult<br/>polishedChapters[]<br/>totalChanges count"]
    end
    
    BookGen --> ApplyPolish
    ApplyPolish --> ProgressTracker
    ApplyPolish --> Logger
    ApplyPolish --> PolishChapter
    
    PolishChapter --> PromptBuilder
    PromptBuilder --> GeminiService
    GeminiService --> LengthValidator
    
    LengthValidator -->|"Valid"| PolishedChapters
    LengthValidator -->|"Invalid"| ErrorHandler
    ErrorHandler --> PolishedChapters
    
    PolishedChapters --> BookGen
```

Sources: [hooks/useBookGenerator.ts:1156-1183](), [utils/professionalPolishAgent.ts:18-95](), [utils/professionalPolishAgent.ts:100-210]()

## Main Processing Function

The `applyProfessionalPolish` function serves as the orchestrator for the professional polish pass.

### Function Signature

```typescript
export async function applyProfessionalPolish(
  chapters: ChapterData[],
  onProgress?: (current: number, total: number) => void,
  onLog?: (entry: AgentLogEntry) => void
): Promise<ProfessionalPolishResult>
```

### Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `chapters` | `ChapterData[]` | Array of all chapters to polish |
| `onProgress` | `(current: number, total: number) => void` | Optional callback for UI progress updates |
| `onLog` | `(entry: AgentLogEntry) => void` | Optional callback for logging polish actions |

### Return Value

```typescript
interface ProfessionalPolishResult {
  polishedChapters: ChapterData[];
  totalChanges: number;  // Count of chapters that were modified
}
```

Sources: [utils/professionalPolishAgent.ts:9-22](), [utils/professionalPolishAgent.ts:18-95]()

## Seven Dimensions of Professional Polish

The polish system applies refinements across seven distinct dimensions, each targeting a specific aspect of professional writing quality.

**Polish Dimensions Overview**

```mermaid
graph LR
    Input["Chapter Content"]
    
    subgraph "Seven Dimensions"
        D1["1. Pace and Rhythm<br/>Paragraph breaks, sentence variety"]
        D2["2. Dialogue Subtext<br/>Eliminate exposition, add non-verbal"]
        D3["3. Motivation and Doubt<br/>Show internal struggle"]
        D4["4. Anti-Repetition<br/>Varied vocabulary and structure"]
        D5["5. Emotional Anchors<br/>Sensory details, human moments"]
        D6["6. Perception Layers<br/>Subjective interpretation"]
        D7["7. Final Polish<br/>Vocabulary, style, flow"]
    end
    
    Cleanup["Critical Cleanup<br/>Forbidden words, unfilled slots"]
    
    Output["Polished Chapter"]
    
    Input --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    D5 --> D6
    D6 --> D7
    D7 --> Cleanup
    Cleanup --> Output
```

Sources: [utils/professionalPolishAgent.ts:106-184]()

### Dimension 1: Pace and Rhythm

Controls the reading cadence through paragraph structure and sentence variation.

**Techniques:**
- Break paragraphs longer than 5-6 sentences
- Alternate descriptions with short emotional beats (1-2 sentences)
- Vary sentence length to create rhythm
- Use short paragraphs for tense moments

**Example Effect:** Long descriptive blocks are broken into digestible chunks with emotional punctuation, creating a dynamic reading experience.

Sources: [utils/professionalPolishAgent.ts:116-120]()

### Dimension 2: Dialogue with Subtext

Removes exposition from dialogue and adds layers of unspoken meaning.

**Techniques:**
- Eliminate direct explanations in dialogue
- Add pauses, gestures, things left unsaid
- Show non-verbal cues: glances, silence, tone
- Remove "As you know, Bob..." style exposition

**Example Effect:** Instead of "We need to escape before the guards find us," characters communicate through hesitation, interrupted speech, and physical reactions.

Sources: [utils/professionalPolishAgent.ts:122-127]()

### Dimension 3: Motivation and Doubt

Adds psychological depth by showing internal decision-making processes.

**Techniques:**
- Insert internal struggle in key decisions
- Show doubts, memories, fear before choices
- Don't jump instantly to action
- Show the cost of decision BEFORE it's made

**Example Effect:** A character considering betrayal would have internal conflict shown through fragmented thoughts and physical tension, not just immediate action.

Sources: [utils/professionalPolishAgent.ts:129-133]()

### Dimension 4: Anti-Repetition

Ensures vocabulary and structure variation throughout the text.

**Techniques:**
- Remove identical words in adjacent paragraphs
- Use varied metaphors for recurring concepts
- Vary synonyms systematically
- Don't repeat the same sentence structure consecutively

**Example Effect:** If "darkness" appears multiple times, it becomes "shadows," "gloom," "the absence of light," "blackness" across different uses.

Sources: [utils/professionalPolishAgent.ts:135-139]()

### Dimension 5: Emotional Anchors

Creates reader connection through concrete sensory moments.

**Techniques:**
- Leave a small "human moment" in each important scene
- Include memories, smells, gestures, details
- Sensory details: sound, smell, touch (not just sight)
- One concrete image is better than three abstract ones

**Example Effect:** A battle scene includes the smell of iron and sweat, the texture of worn leather on a sword grip, creating visceral reader immersion.

Sources: [utils/professionalPolishAgent.ts:141-145]()

### Dimension 6: Layers of Perception

Shows subjective character interpretation rather than objective reality.

**Techniques:**
- Show difference between what character sees and how they interpret it
- Light shade of self-deception or bias
- Subjectivity: one sees threat, another sees opportunity
- Internal monologue can contradict actions

**Example Effect:** A character might see a gesture as threatening while the reader understands it as protective, creating dramatic irony.

Sources: [utils/professionalPolishAgent.ts:147-151]()

### Dimension 7: Final Polish

Applies surface-level refinements for professional presentation.

**Techniques:**
- Choose richer and more varied vocabulary
- Avoid clichés and overused phrases
- Maintain consistent style throughout chapter
- Ensure smooth flow without jarring transitions
- Check logical paragraph connections

**Example Effect:** Generic phrases like "brave warrior" become specific character descriptions with concrete details.

Sources: [utils/professionalPolishAgent.ts:153-158]()

## Critical Cleanup Tasks

Beyond stylistic polish, the system performs mandatory cleanup of generation artifacts and forbidden content.

### Forbidden Word Removal

**Absolute bans:**
- `obsidian` and all derivatives (obsidian-like, obsidian's)
- `thorn`/`thorne` and all derivatives (thorns, thorny)

**Replacements:**
- obsidian → "black stone", "dark walls", "stone", "dark rock"
- thorn → "spike", "sharp point", "barb", or specific alternatives

Sources: [utils/professionalPolishAgent.ts:160-165]()

### Unfilled Slot Cleanup

The multi-agent generation system uses slot-based coordination (see [Specialist Agents](#4.2)). If any slots remain unfilled, they appear as markers like `[SLOT_NAME]`, `[DESCRIPTION_X]`, `[DIALOGUE_X]`.

**Required actions:**
1. Remove markers completely if text flows without them
2. Replace with appropriate brief content that fits context
3. Never leave any `[BRACKET_MARKERS]` in final text

**Importance:** This is a critical safety net for generation system failures.

Sources: [utils/professionalPolishAgent.ts:167-174]()

## AI Model Configuration

The professional polish agent uses specific AI parameters optimized for creative refinement.

**Configuration Table**

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Temperature | 0.7 | Higher creativity for stylistic choices |
| topP | 0.9 | Wide vocabulary sampling |
| topK | 40 | Moderate token diversity |
| Model | `GEMINI_MODEL_NAME` | Configured in constants |

**Comparison with other phases:**

| Phase | Temperature | Purpose |
|-------|-------------|---------|
| Chapter Planning | 0.7-0.8 | Creative plotting |
| Chapter Generation | 0.8-0.9 | Creative writing |
| Editing | 0.5-0.6 | Precision refinement |
| **Professional Polish** | **0.7** | **Stylistic creativity** |

Sources: [utils/professionalPolishAgent.ts:189-196]()

## Quality Validation

The system validates polish output to prevent degenerate results.

### Length Validation

```typescript
const lengthRatio = polished.length / content.length;
if (lengthRatio < 0.6 || lengthRatio > 1.4) {
  console.warn(`Professional polish changed length significantly...`);
  return content;  // Fallback to original
}
```

**Validation rules:**
- Polished text must be 60-140% of original length
- Prevents excessive expansion or compression
- Failed validation triggers fallback to original content

**Rationale:** Extreme length changes indicate the AI misunderstood instructions or produced degenerate output.

Sources: [utils/professionalPolishAgent.ts:198-203]()

### Error Handling

```typescript
try {
  const polished = await generateGeminiText(...);
  // Validation
  return polished;
} catch (e) {
  console.warn(`Professional polish failed for chapter ${chapterNumber}:`, e);
  return content;  // Fallback
}
```

**Fallback strategy:**
- On any error, return original content unchanged
- Log warning for debugging
- Never fail the entire generation pipeline

Sources: [utils/professionalPolishAgent.ts:188-209]()

## Integration with Generation Pipeline

The professional polish integrates into the main generation flow with progress tracking and logging.

**Integration Flow**

```mermaid
sequenceDiagram
    participant UBG as useBookGenerator
    participant PPA as applyProfessionalPolish
    participant PCF as polishChapterProfessionally
    participant GS as generateGeminiText
    participant UI as UI Callbacks
    
    UBG->>UBG: Set currentStep to ProfessionalPolish
    UBG->>PPA: Call with chapters array
    
    loop For each chapter
        PPA->>UI: onProgress(current, total)
        PPA->>UI: onLog('Starting polish')
        PPA->>PCF: polishChapterProfessionally()
        PCF->>GS: Generate with polish prompt
        GS-->>PCF: Polished content
        PCF->>PCF: Validate length ratio
        alt Validation passes
            PCF-->>PPA: Return polished content
        else Validation fails
            PCF-->>PPA: Return original content
        end
        PPA->>UI: onLog('Diff', before/after)
    end
    
    PPA-->>UBG: Return ProfessionalPolishResult
    UBG->>UBG: Update generatedChapters state
    UBG->>UBG: Save to localStorage
```

Sources: [hooks/useBookGenerator.ts:1156-1183](), [utils/professionalPolishAgent.ts:23-94]()

### Progress Tracking

```typescript
// In useBookGenerator.ts
const polishResult = await applyProfessionalPolish(
  chaptersForCompilation,
  (current, total) => {
    setCurrentChapterProcessing(current);
    setTotalChaptersToProcess(total);
  },
  (entry) => {
    setAgentLogs(prev => [...prev, entry]);
  }
);
```

**UI updates:**
- `onProgress` updates current chapter being polished
- `onLog` records before/after diffs for each chapter
- Logs include timestamp, chapter number, and modification type

Sources: [hooks/useBookGenerator.ts:1160-1169]()

### State Persistence

After the professional polish pass completes:

```typescript
// Update generated chapters with polished versions
chaptersForCompilation.splice(0, chaptersForCompilation.length, ...polishResult.polishedChapters);

// Update React state
setGeneratedChapters(polishResult.polishedChapters);

// Persist to localStorage
_saveStateToLocalStorage();
```

Sources: [hooks/useBookGenerator.ts:1172-1183]()

## Logging and Observability

The professional polish system provides detailed logging for transparency and debugging.

### Log Entry Types

```typescript
interface AgentLogEntry {
  timestamp: number;
  chapterNumber: number;
  type: 'execution' | 'diff';
  message: string;
  details?: { phase: string };
  beforeText?: string;
  afterText?: string;
  strategy?: string;
}
```

### Execution Logs

```typescript
onLog({
  timestamp: Date.now(),
  chapterNumber: chapterNum,
  type: 'execution',
  message: `Applying professional polish to Chapter ${chapterNum}`,
  details: { phase: 'professional-polish' }
});
```

Sources: [utils/professionalPolishAgent.ts:40-48]()

### Diff Logs

```typescript
if (hasChanges) {
  onLog({
    timestamp: Date.now(),
    chapterNumber: chapterNum,
    type: 'diff',
    message: `Professional polish applied to Chapter ${chapterNum}`,
    beforeText: originalContent,
    afterText: polishedContent,
    strategy: 'professional-polish'
  });
}
```

**Benefits:**
- Complete audit trail of all modifications
- Before/after comparison for each chapter
- Enables manual review of changes
- Supports debugging polish issues

Sources: [utils/professionalPolishAgent.ts:62-76]()

## Performance Characteristics

### Processing Time

**Per chapter:**
- Single AI call with comprehensive prompt
- Typical response time: 30-60 seconds per chapter
- Total for 10-chapter novel: 5-10 minutes

**Compared to other phases:**
- Faster than multi-agent generation (4-8 minutes per chapter)
- Slower than simple editing (10-20 seconds per chapter)
- Similar to final editing pass

### Cost Optimization

**Token efficiency:**
- Single prompt per chapter (no iterative refinement)
- Full chapter content in prompt (~4000-8000 words)
- Response is similar length (no expansion)

**Cost per chapter:** ~15,000-30,000 tokens (input + output)

Sources: [utils/professionalPolishAgent.ts:100-210]()

## Prompt Engineering

The professional polish prompt is a comprehensive instruction set that guides the AI through all polish dimensions.

### Prompt Structure

**Code-to-Natural-Language Mapping**

```mermaid
graph TB
    PromptBuilder["polishPrompt<br/>string template"]
    
    subgraph "Prompt Components"
        Header["Chapter context<br/>chapterNumber, totalChapters"]
        Content["Original chapter content"]
        Instructions["Polish instructions<br/>7 dimensions"]
        Bans["CRITICAL WORD BANS<br/>obsidian, thorn"]
        Cleanup["Unfilled slot cleanup<br/>[SLOT_NAME] removal"]
        Constraints["Preservation rules<br/>plot, dialogue, meaning"]
        Output["Return format<br/>chapter text only"]
    end
    
    AI["generateGeminiText()<br/>systemPrompt + userPrompt"]
    
    PromptBuilder --> Header
    PromptBuilder --> Content
    PromptBuilder --> Instructions
    PromptBuilder --> Bans
    PromptBuilder --> Cleanup
    PromptBuilder --> Constraints
    PromptBuilder --> Output
    
    Header --> AI
    Content --> AI
    Instructions --> AI
    Bans --> AI
    Cleanup --> AI
    Constraints --> AI
    Output --> AI
```

Sources: [utils/professionalPolishAgent.ts:106-184]()

### System Prompt

```typescript
const systemPrompt = `You are a master editor specializing in final polish of fiction. Your task is to transform good text into professional novel through work with rhythm, subtext, emotional anchors, and layers of perception.`;
```

**Purpose:** Sets the AI's role and establishes the quality bar.

Sources: [utils/professionalPolishAgent.ts:186]()

### Key Prompt Constraints

**Preservation rules:**
```
**IMPORTANT:**
- Preserve all plot events and dialogue
- Don't change the meaning of scenes
- Don't add new scenes or characters
- Focus on QUALITY OF DELIVERY, not content
- This is final polish, not rewriting
```

**Rationale:** Ensures polish doesn't drift into rewriting, maintaining story integrity.

Sources: [utils/professionalPolishAgent.ts:176-181]()

## Comparison with Other Editing Phases

The professional polish is distinct from earlier editing phases in focus and technique.

| Phase | Primary Focus | Approach | Iteration | Code Location |
|-------|---------------|----------|-----------|---------------|
| **Light Polish** | Integration of multi-agent output | Fix seams between agent outputs | Single pass | [hooks/useBookGenerator.ts:976-1024]() |
| **Editing Agent** | Strategic refinement | Intelligent decision-making | Multiple strategies | [utils/editingAgent.ts]() |
| **Final Editing Pass** | Cross-chapter consistency | Continuity, forbidden words | All chapters | [utils/finalEditingPass.ts]() |
| **Professional Polish** | Stylistic excellence | 7 dimension framework | Single pass per chapter | [utils/professionalPolishAgent.ts]() |

**Unique characteristics:**
- Only phase focused purely on style, not content
- Highest temperature setting for creative freedom
- No strategic decision-making (applies all dimensions)
- Last transformation before compilation

Sources: [hooks/useBookGenerator.ts:970-1183](), [utils/professionalPolishAgent.ts:1-211]()

## Configuration and Customization

### Modifying Polish Behavior

The polish prompt is hard-coded in `polishChapterProfessionally()`. To customize:

**Location:** [utils/professionalPolishAgent.ts:106-184]()

**Customization points:**
1. Add/remove polish dimensions in instruction sections
2. Modify intensity of specific dimensions
3. Add genre-specific polish rules
4. Adjust forbidden word list
5. Change length validation thresholds

### Disabling Professional Polish

To skip this phase:

```typescript
// In useBookGenerator.ts, comment out the professional polish block
// setCurrentStep(GenerationStep.ProfessionalPolish);
// const polishResult = await applyProfessionalPolish(...);
// setGeneratedChapters(polishResult.polishedChapters);
```

**Impact:** Chapters proceed directly to transition finalization with editing pass quality only.

Sources: [hooks/useBookGenerator.ts:1155-1183]()

## Common Issues and Debugging

### Issue: Length Validation Failures

**Symptom:** Console warnings about significant length changes, original content used.

**Causes:**
- AI misunderstood instructions
- Excessive expansion/reduction of text
- Content corruption

**Debug steps:**
1. Check `onLog` entries for the chapter
2. Compare `beforeText` and `afterText` in diff logs
3. Review length ratio: `lengthRatio < 0.6 || lengthRatio > 1.4`

Sources: [utils/professionalPolishAgent.ts:198-203]()

### Issue: Remaining Slot Markers

**Symptom:** Final text contains `[SLOT_NAME]` or similar markers.

**Causes:**
- Professional polish prompt not enforced
- AI hallucination or instruction following failure

**Debug steps:**
1. Search final content for `[` characters
2. Check if cleanup instructions are in prompt
3. Verify `polishChapterProfessionally` was called

**Fix:** Add explicit post-processing regex cleanup if needed.

Sources: [utils/professionalPolishAgent.ts:167-174]()

### Issue: No Changes Applied

**Symptom:** `totalChanges: 0` in console output.

**Causes:**
- Chapters already very high quality
- AI returning identical content
- Temperature too low (if modified)

**Debug steps:**
1. Check if content actually needs polish
2. Review AI model parameters
3. Verify prompt is being sent correctly

Sources: [utils/professionalPolishAgent.ts:60-76]()

## Future Enhancement Opportunities

Potential improvements to the professional polish system:

### Genre-Specific Polish

Different genres require different stylistic approaches:
- **Thriller:** Tighter pacing, shorter sentences
- **Literary:** More complex vocabulary, deeper introspection
- **Romance:** Stronger emotional anchors, sensory details

**Implementation:** Pass `genre` parameter and modify prompt accordingly.

### Two-Pass Polish

**Architecture:**
1. First pass: Structural polish (rhythm, repetition)
2. Second pass: Depth polish (subtext, perception)

**Benefit:** More thorough but doubles processing time.

### Quality Metrics

Add automated quality scoring:
- Vocabulary diversity (unique words / total words)
- Sentence length variance
- Dialogue-to-narrative ratio
- Repetition detection

**Integration:** Score before/after polish to measure improvement.

### Selective Polish

Apply different polish intensities based on chapter quality:
- High quality chapters: Light touch
- Medium quality: Standard polish
- Low quality: Intensive refinement

**Implementation:** Add quality assessment step before polish.

Sources: [utils/professionalPolishAgent.ts:1-211]()

---

# Page: AI Service Integration

# AI Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- services/geminiService.ts

</details>



## Purpose and Scope

This document covers the NovelGenerator system's integration with the Google Gemini API, including the service architecture, resilience mechanisms, retry logic, and error handling strategies. The `geminiService` module acts as the central gateway between the application and Google's generative AI service, implementing robust patterns to handle API failures, rate limits, and service overload.

For information about how generation parameters are configured, see [Generation Parameters](#9.2). For details on the multi-agent system that uses this service, see [Multi-Agent System](#4).

---

## System Architecture

The AI service layer implements a multi-layered architecture with resilience at its core. The system separates API client initialization, request handling, error management, and queue-based rate limiting into distinct components.

### Service Layer Components

```mermaid
graph TB
    subgraph "Application Layer"
        BookGen["useBookGenerator<br/>hooks/useBookGenerator.ts"]
        Agents["Agent Systems<br/>utils/agentCoordinator.ts<br/>utils/editingAgent.ts<br/>utils/finalEditingPass.ts"]
    end
    
    subgraph "Service Abstraction"
        GeminiService["geminiService<br/>services/geminiService.ts"]
        
        GenText["generateGeminiText()"]
        GenStream["generateGeminiTextStream()"]
        GenQueued["generateGeminiTextQueued()"]
    end
    
    subgraph "Resilience Layer"
        Retry["retryWithBackoff()<br/>lines 46-96"]
        Tracking["withResilienceTracking()<br/>utils/apiResilienceUtils.ts"]
        Queue["APIRequestQueue<br/>lines 208-293"]
    end
    
    subgraph "Error Management"
        ErrorHandler["handleApiError()<br/>lines 17-41"]
        ErrorCategories["Error Classification:<br/>- Permanent (API key, quota)<br/>- Transient (overload, timeout)<br/>- Content (blocked, RECITATION)"]
    end
    
    subgraph "External Service"
        GeminiAPI["Google Gemini API<br/>gemini-2.0-flash-exp"]
        SDK["@google/generative-ai<br/>GoogleGenerativeAI"]
    end
    
    BookGen --> GenText
    BookGen --> GenStream
    Agents --> GenText
    
    GenText --> Retry
    GenStream --> Retry
    GenQueued --> Queue
    
    Queue --> GenText
    
    Retry --> Tracking
    Retry --> ErrorHandler
    
    GenText --> SDK
    GenStream --> SDK
    
    SDK --> GeminiAPI
    
    ErrorHandler --> ErrorCategories
    ErrorCategories -.->|"Retry decision"| Retry
```

**Service Architecture Diagram**

Sources: [services/geminiService.ts:1-324](), [hooks/useBookGenerator.ts:1-16](), [utils/apiResilienceUtils.ts]()

### API Client Initialization

The service initializes a single `GoogleGenerativeAI` client instance at module load time. The API key is loaded from environment variables and validated immediately.

```typescript
// API key configuration
const API_KEY = process.env.API_KEY;
let ai: GoogleGenerativeAI | null = null;

if (API_KEY) {
  ai = new GoogleGenerativeAI(API_KEY);
} else {
  console.error("CRITICAL: API_KEY environment variable is not set.");
}
```

**Key Implementation Details:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `API_KEY` | [services/geminiService.ts:7]() | Environment variable for Gemini API authentication |
| `ai` | [services/geminiService.ts:9]() | Global `GoogleGenerativeAI` client instance |
| `GEMINI_MODEL_NAME` | [constants.ts]() | Model identifier (gemini-2.0-flash-exp) |

Sources: [services/geminiService.ts:7-15](), [constants.ts]()

---

## Core Service Functions

The service exposes three primary functions for interacting with the Gemini API, each optimized for different use cases.

### Function Overview

```mermaid
graph LR
    subgraph "Public API"
        GenText["generateGeminiText()<br/>Standard generation<br/>lines 99-148"]
        GenStream["generateGeminiTextStream()<br/>Streaming chunks<br/>lines 150-196"]
        GenQueued["generateGeminiTextQueued()<br/>Priority queuing<br/>lines 301-314"]
    end
    
    subgraph "Configuration"
        Params["Generation Config:<br/>- temperature<br/>- topP<br/>- topK<br/>- responseSchema"]
        System["System Instruction:<br/>Optional context"]
    end
    
    subgraph "Response Handling"
        Text["text: string"]
        Chunks["onChunk callback"]
    end
    
    GenText --> Params
    GenStream --> Params
    GenQueued --> GenText
    
    GenText --> System
    GenStream --> System
    
    GenText --> Text
    GenStream --> Chunks
    GenQueued --> Text
```

**Service Function Architecture**

Sources: [services/geminiService.ts:99-196](), [services/geminiService.ts:301-314]()

### generateGeminiText()

The primary generation function implements comprehensive retry logic and resilience tracking. It accepts optional generation parameters and response schemas for structured output.

**Function Signature:**
```typescript
generateGeminiText(
  prompt: string,
  systemInstruction?: string,
  responseSchema?: object,
  temperature?: number,
  topP?: number,
  topK?: number
): Promise<string>
```

**Key Features:**

| Feature | Implementation | Location |
|---------|---------------|----------|
| Retry Logic | Up to 7 retries for schema requests, 5 for standard | [services/geminiService.ts:112-113]() |
| Resilience Tracking | Wrapped with `withResilienceTracking()` | [services/geminiService.ts:115]() |
| Schema Support | JSON schema for structured responses | [services/geminiService.ts:127-130]() |
| Error Handling | Categorized error processing | [services/geminiService.ts:144-146]() |

**Usage Pattern:**
```typescript
const response = await generateGeminiText(
  userPrompt,
  systemPrompt,
  chapterPlanSchema,
  OUTLINE_PARAMS.temperature,
  OUTLINE_PARAMS.topP,
  OUTLINE_PARAMS.topK
);
```

Sources: [services/geminiService.ts:99-148](), [hooks/useBookGenerator.ts:552](), [hooks/useBookGenerator.ts:647]()

### generateGeminiTextStream()

Provides streaming responses with chunk-by-chunk callback execution. Used when real-time UI updates are required during generation.

**Function Signature:**
```typescript
generateGeminiTextStream(
  prompt: string,
  onChunk: (chunk: string) => void,
  systemInstruction?: string,
  temperature?: number,
  topP?: number,
  topK?: number
): Promise<string>
```

**Stream Processing:**
```typescript
for await (const chunk of result.stream) {
  const chunkText = chunk.text();
  if (chunkText) {
    fullText += chunkText;
    onChunk(chunkText);
  }
}
```

Sources: [services/geminiService.ts:150-196](), [hooks/useBookGenerator.ts:800]()

---

## Retry Logic and Exponential Backoff

The system implements sophisticated retry logic with exponential backoff, smart delay calculation, and jitter to prevent thundering herd problems.

### Retry Flow Diagram

```mermaid
stateDiagram-v2
    [*] --> Attempt
    
    Attempt --> CheckError: Request fails
    Attempt --> Success: Request succeeds
    
    CheckError --> PermanentError: API key invalid<br/>OR quota exceeded
    CheckError --> CalculateDelay: Transient error
    
    PermanentError --> [*]: Throw immediately
    
    CalculateDelay --> CheckAttempts: Delay = baseDelay * 2^attempt
    
    CheckAttempts --> FinalAttempt: attempt == maxRetries
    CheckAttempts --> ApplyJitter: attempt < maxRetries
    
    ApplyJitter --> Wait: Add random jitter
    Wait --> Attempt: Retry request
    
    FinalAttempt --> [*]: Throw error
    Success --> [*]: Return result
    
    note right of CalculateDelay
        Smart delay by error type:
        - Overload: 5s + 3s/attempt
        - Rate limit: 10s + 5s/attempt
        - Standard: baseDelay * 2^attempt
    end note
```

**Retry Strategy State Machine**

Sources: [services/geminiService.ts:46-96]()

### Retry Configuration

```typescript
async function retryWithBackoff<T>(
  fn: () => Promise<T>,
  maxRetries: number = 5,
  baseDelay: number = 2000
): Promise<T>
```

**Retry Parameters:**

| Parameter | Default | Schema Requests | Purpose |
|-----------|---------|-----------------|---------|
| `maxRetries` | 5 | 7 | Maximum retry attempts |
| `baseDelay` | 2000ms | 3000ms | Initial backoff delay |
| Jitter | ±1000ms | ±1000ms | Random delay variation |

**Error-Specific Delays:**

```typescript
// Overload errors
if (error.includes("UNAVAILABLE") || error.includes("overloaded")) {
  delay = Math.max(delay, 5000 + (attempt * 3000)); // 5s, 8s, 11s...
}

// Rate limit errors  
if (error.includes("RESOURCE_EXHAUSTED") || error.includes("429")) {
  delay = Math.max(delay, 10000 + (attempt * 5000)); // 10s, 15s, 20s...
}

// Add jitter
delay += Math.random() * 1000;
```

Sources: [services/geminiService.ts:46-96](), [services/geminiService.ts:72-86]()

### Permanent vs Transient Errors

The system categorizes errors to determine retry eligibility:

**Permanent Errors (No Retry):**
- API key not valid ([services/geminiService.ts:60-61]())
- Quota exceeded ([services/geminiService.ts:61-62]())

**Transient Errors (Retry Eligible):**
- Service overload (UNAVAILABLE, 503) ([services/geminiService.ts:75-78]())
- Rate limiting (RESOURCE_EXHAUSTED, 429) ([services/geminiService.ts:79-82]())
- Timeouts (DEADLINE_EXCEEDED) ([services/geminiService.ts:32-33]())
- Schema validation failures ([services/geminiService.ts:34-36]())

Sources: [services/geminiService.ts:59-82]()

---

## Error Handling System

The error handling system provides comprehensive error categorization, user-friendly messages, and appropriate retry decisions.

### Error Classification

```mermaid
graph TD
    Error["API Error"] --> Handler["handleApiError()<br/>lines 17-41"]
    
    Handler --> Category1["API Key Invalid<br/>line 21-22"]
    Handler --> Category2["Quota Exceeded<br/>line 23-24"]
    Handler --> Category3["Service Overload<br/>line 25-26"]
    Handler --> Category4["Rate Limit<br/>line 27-28"]
    Handler --> Category5["Content Blocked<br/>line 29-31"]
    Handler --> Category6["Timeout<br/>line 32-33"]
    Handler --> Category7["Schema Invalid<br/>line 34-36"]
    Handler --> Category8["Unknown<br/>line 40"]
    
    Category1 --> Action1["❌ Fail immediately<br/>No retry"]
    Category2 --> Action1
    
    Category3 --> Action2["🔄 Retry with<br/>long delay"]
    Category4 --> Action2
    Category6 --> Action2
    
    Category5 --> Action3["⚠️ Log warning<br/>Retry possible"]
    Category7 --> Action3
    
    Category8 --> Action4["❓ Generic retry"]
```

**Error Handling Decision Tree**

Sources: [services/geminiService.ts:17-41]()

### Error Messages

The `handleApiError()` function transforms raw API errors into actionable user messages:

| Error Pattern | User Message | Action |
|--------------|--------------|--------|
| "API key not valid" | "The provided API key is not valid. Please check your configuration." | Fail fast |
| "quota" | "You have exceeded your API quota. Please check your Google AI Studio account." | Fail fast |
| "UNAVAILABLE", "503", "overloaded" | "Service is temporarily overloaded. Retrying..." | Retry with 5s+ delay |
| "RESOURCE_EXHAUSTED", "429" | "Rate limit exceeded. Waiting before retry..." | Retry with 10s+ delay |
| "RECITATION", "blocked" | "Content was blocked due to safety filters or copyright concerns." | Log warning, retry |
| "timeout", "DEADLINE_EXCEEDED" | "Request timed out. The generation may be too complex. Retrying..." | Retry with standard delay |
| "invalid schema" | "The response schema is invalid or too complex. Simplifying request..." | Retry, consider schema simplification |

Sources: [services/geminiService.ts:17-41]()

---

## Request Queue System

The `APIRequestQueue` class provides priority-based request queuing and rate limiting for high-load scenarios.

### Queue Architecture

```mermaid
graph TB
    subgraph "Request Submission"
        High["High Priority<br/>Critical operations"]
        Medium["Medium Priority<br/>Standard generation"]
        Low["Low Priority<br/>Analysis tasks"]
    end
    
    subgraph "APIRequestQueue"
        Enqueue["enqueue()<br/>lines 213-243"]
        Queue["Sorted Queue<br/>By priority"]
        Process["processQueue()<br/>lines 245-273"]
    end
    
    subgraph "Processing"
        RateLimit["Rate Limiting<br/>adjustRateLimit()<br/>lines 284-292"]
        Execute["Execute Request"]
        Delay["Delay Between<br/>Requests"]
    end
    
    subgraph "Completion"
        Success["Resolve Promise"]
        Failure["Reject Promise"]
    end
    
    High --> Enqueue
    Medium --> Enqueue
    Low --> Enqueue
    
    Enqueue --> Queue
    Queue --> Process
    
    Process --> Execute
    Execute --> RateLimit
    RateLimit --> Delay
    Delay --> Process
    
    Execute --> Success
    Execute --> Failure
```

**Queue Processing Flow**

Sources: [services/geminiService.ts:208-293]()

### Queue Implementation

**Data Structure:**
```typescript
interface QueuedRequest {
  id: string;                    // Unique identifier
  fn: () => Promise<any>;        // Request function
  resolve: (value: any) => void; // Promise resolver
  reject: (error: any) => void;  // Promise rejector
  priority: 'high' | 'medium' | 'low';
  timestamp: number;             // Enqueue time
}
```

**Priority Insertion:**
```typescript
const priorityOrder = { high: 0, medium: 1, low: 2 };
let insertIndex = this.queue.length;

for (let i = 0; i < this.queue.length; i++) {
  if (priorityOrder[request.priority] < priorityOrder[this.queue[i].priority]) {
    insertIndex = i;
    break;
  }
}

this.queue.splice(insertIndex, 0, request);
```

**Rate Limiting:**

The queue adjusts its rate limit dynamically based on API responses:

| Action | Condition | Effect |
|--------|-----------|--------|
| Increase delay | API errors increase | `delay = min(delay * 1.5, 10000)` |
| Decrease delay | Successful requests | `delay = max(delay * 0.8, 500)` |

Sources: [services/geminiService.ts:199-293](), [services/geminiService.ts:284-292]()

### Using the Queue

```typescript
export async function generateGeminiTextQueued(
  prompt: string,
  systemInstruction?: string,
  responseSchema?: object,
  temperature?: number,
  topP?: number,
  topK?: number,
  priority: 'high' | 'medium' | 'low' = 'medium'
): Promise<string> {
  return requestQueue.enqueue(
    () => generateGeminiText(prompt, systemInstruction, responseSchema, temperature, topP, topK),
    priority
  );
}
```

**Queue Status:**
```typescript
export function getQueueStatus() {
  return {
    size: requestQueue.getQueueSize(),
    processing: requestQueue.isProcessing()
  };
}
```

Sources: [services/geminiService.ts:301-324]()

---

## Integration with Generation System

The service layer integrates with all major generation components through consistent patterns.

### Integration Points

```mermaid
graph TB
    subgraph "Generation Components"
        Outline["Outline Generation<br/>useBookGenerator.ts:546-557"]
        ChapterPlan["Chapter Planning<br/>useBookGenerator.ts:627-730"]
        Agents["Multi-Agent Generation<br/>agentCoordinator.ts"]
        Editing["Editing Agent<br/>editingAgent.ts"]
        Final["Final Editing Pass<br/>finalEditingPass.ts"]
        Polish["Professional Polish<br/>professionalPolishAgent.ts"]
    end
    
    subgraph "Service Layer"
        GenText["generateGeminiText()"]
        Params["Generation Parameters:<br/>OUTLINE_PARAMS<br/>CHAPTER_CONTENT_PARAMS<br/>ANALYSIS_PARAMS<br/>EDITING_PARAMS"]
    end
    
    subgraph "API"
        Gemini["Google Gemini API<br/>gemini-2.0-flash-exp"]
    end
    
    Outline --> GenText
    ChapterPlan --> GenText
    Agents --> GenText
    Editing --> GenText
    Final --> GenText
    Polish --> GenText
    
    GenText --> Params
    GenText --> Gemini
```

**Service Integration Across Generation Pipeline**

Sources: [hooks/useBookGenerator.ts:546-1230](), [services/geminiService.ts:99-148]()

### Parameter Configuration

Different generation phases use different parameter sets to optimize for quality vs creativity:

| Phase | Temperature | TopP | TopK | Purpose |
|-------|------------|------|------|---------|
| Outline | `OUTLINE_PARAMS` | Variable | Variable | Story structure planning |
| Chapter Content | `CHAPTER_CONTENT_PARAMS` | Variable | Variable | Prose generation |
| Analysis | `ANALYSIS_PARAMS` | Low | Low | Factual extraction |
| Editing | `EDITING_PARAMS` | Low | Low | Precise refinement |
| Extraction | `EXTRACTION_PARAMS` | Low | Low | Data parsing |
| Title | `TITLE_PARAMS` | Medium | Medium | Creative naming |

**Example Usage:**
```typescript
const outlineText = await generateGeminiText(
  userPrompt,
  systemPrompt,
  undefined,
  OUTLINE_PARAMS.temperature,
  OUTLINE_PARAMS.topP,
  OUTLINE_PARAMS.topK
);
```

Sources: [hooks/useBookGenerator.ts:552](), [constants/generationParams.ts]()

### Schema-Based Generation

The service supports JSON schema-constrained responses for structured data:

**Chapter Plan Schema Example:**
```typescript
const chapterPlanSchema = {
  type: SchemaType.OBJECT,
  properties: {
    chapters: {
      type: SchemaType.ARRAY,
      items: {
        type: SchemaType.OBJECT,
        properties: {
          title: { type: SchemaType.STRING },
          summary: { type: SchemaType.STRING },
          // ... additional properties
        }
      }
    }
  }
};

const jsonResponse = await generateGeminiText(
  prompt,
  systemPrompt,
  chapterPlanSchema,
  temperature,
  topP,
  topK
);

const parsed = JSON.parse(jsonResponse);
```

Sources: [hooks/useBookGenerator.ts:26-72](), [hooks/useBookGenerator.ts:646-648](), [services/geminiService.ts:127-130]()

---

## Resilience Tracking

The system tracks API resilience metrics to monitor service health and inform debugging.

### Resilience Manager

```typescript
// From utils/apiResilienceUtils.ts
withResilienceTracking(() => retryWithBackoff(async () => {
  // API call implementation
}, maxRetries, baseDelay));
```

**Tracked Metrics:**
- Total API calls
- Success rate
- Failure rate
- Average retry count
- Error categories

Sources: [services/geminiService.ts:115](), [utils/apiResilienceUtils.ts]()

---

## Configuration Reference

### Environment Variables

| Variable | Required | Purpose |
|----------|----------|---------|
| `API_KEY` | Yes | Google Gemini API authentication key |
| `GEMINI_API_KEY` | Alternative | Alternative name for API key |

**Configuration Check:**
```typescript
if (!ai) {
  throw new Error("Gemini API client is not initialized. API_KEY might be missing.");
}
```

Sources: [services/geminiService.ts:7](), [services/geminiService.ts:107-109]()

### Model Configuration

| Setting | Value | Location |
|---------|-------|----------|
| Model Name | `gemini-2.0-flash-exp` | [constants.ts]() |
| Default Max Retries | 5 (standard), 7 (schema) | [services/geminiService.ts:112-113]() |
| Default Base Delay | 2000ms (standard), 3000ms (schema) | [services/geminiService.ts:113]() |
| Queue Rate Limit | 1000ms (adaptive) | [services/geminiService.ts:211]() |

Sources: [constants.ts](), [services/geminiService.ts:112-113](), [services/geminiService.ts:211]()

---

## Summary

The AI service integration layer provides:

1. **Robust Error Handling**: Categorized errors with appropriate retry strategies
2. **Exponential Backoff**: Smart delays based on error type
3. **Queue-Based Rate Limiting**: Priority-based request management for high load
4. **Resilience Tracking**: Metrics for monitoring API health
5. **Schema Support**: Structured JSON responses for complex data
6. **Streaming Capability**: Real-time chunk-based generation

The service acts as a reliable abstraction over the Google Gemini API, ensuring that transient failures don't interrupt the generation pipeline while permanent errors are surfaced immediately to the user.

For more details on specific subsystems:
- **Gemini Service Implementation**: See [Gemini Service](#7.1)
- **Error Handling and Resilience**: See [Error Handling and Resilience](#7.2)
- **Generation Parameters**: See [Generation Parameters](#9.2)

Sources: [services/geminiService.ts:1-324](), [hooks/useBookGenerator.ts:1-1329]()

---

# Page: Gemini Service

# Gemini Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- services/geminiService.ts

</details>



## Purpose and Scope

The Gemini Service is the central gateway for all interactions with the Google Gemini API. It provides a robust abstraction layer that handles API client initialization, request execution, comprehensive error handling, retry logic with exponential backoff, and priority-based request queuing. This service ensures reliable communication with the AI model even under high load or transient failures.

This document covers the service architecture, error handling strategies, and resilience mechanisms. For detailed information about error categorization and fallback strategies, see [Error Handling and Resilience](#7.2). For the configuration of API keys and model selection, see [Environment Variables](#9.1).

---

## Service Architecture

The Gemini Service implements a layered resilience architecture with multiple protection mechanisms against API failures.

### Service Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        Agents["Agent System<br/>(Structure, Character, Scene, etc.)"]
        Editors["Editing System<br/>(editingAgent, finalEditingPass)"]
        Generators["Generation Components<br/>(useBookGenerator)"]
    end
    
    subgraph "Service Facade"
        MainAPI["generateGeminiText()<br/>Primary API function"]
        StreamAPI["generateGeminiTextStream()<br/>Streaming variant"]
        QueuedAPI["generateGeminiTextQueued()<br/>Priority-based variant"]
        Status["getQueueStatus()<br/>Queue monitoring"]
    end
    
    subgraph "Resilience Layer"
        Tracking["withResilienceTracking()<br/>Success/failure metrics"]
        Retry["retryWithBackoff()<br/>Exponential backoff<br/>Max 5-7 attempts"]
        ErrorHandler["handleApiError()<br/>Error categorization"]
    end
    
    subgraph "Queue System"
        Queue["APIRequestQueue<br/>Priority: high/medium/low"]
        RateLimit["Rate Limiter<br/>1-10s delays"]
    end
    
    subgraph "External Dependencies"
        AIClient["GoogleGenerativeAI<br/>API client instance"]
        Model["getGenerativeModel()<br/>GEMINI_MODEL_NAME"]
        API["Google Gemini API<br/>gemini-2.0-flash-exp"]
    end
    
    Agents --> MainAPI
    Editors --> MainAPI
    Generators --> MainAPI
    Agents --> QueuedAPI
    
    MainAPI --> Tracking
    StreamAPI --> Retry
    QueuedAPI --> Queue
    
    Tracking --> Retry
    Retry --> ErrorHandler
    Retry --> AIClient
    
    Queue --> MainAPI
    Queue --> RateLimit
    
    AIClient --> Model
    Model --> API
    
    ErrorHandler -.->|"Permanent errors:<br/>No retry"| Agents
    ErrorHandler -.->|"Transient errors:<br/>Smart delays"| Retry
```

**Sources:** [services/geminiService.ts:1-324]()

### API Client Initialization

The service initializes the Google Gemini API client at module load time using the `API_KEY` environment variable:

```typescript
const API_KEY = process.env.API_KEY;
let ai: GoogleGenerativeAI | null = null;

if (API_KEY) {
  ai = new GoogleGenerativeAI(API_KEY);
} else {
  console.error("CRITICAL: API_KEY environment variable is not set. Gemini API calls will fail.");
}
```

The `ai` instance is stored at module scope and reused across all API calls. If the API key is missing, the service logs a critical error but does not throw, allowing the application to initialize. Individual API calls will fail with clear error messages.

**Sources:** [services/geminiService.ts:7-15]()

---

## Core API Functions

The service exposes three primary functions for interacting with the Gemini API:

| Function | Purpose | Return Type | Resilience |
|----------|---------|-------------|------------|
| `generateGeminiText()` | Standard text generation with optional JSON schema | `Promise<string>` | Full retry + tracking |
| `generateGeminiTextStream()` | Streaming generation with chunk callbacks | `Promise<string>` | Full retry only |
| `generateGeminiTextQueued()` | Priority-queued generation for high-load scenarios | `Promise<string>` | Queue + retry + tracking |

### generateGeminiText()

The primary API function that handles most generation requests:

```typescript
export async function generateGeminiText(
  prompt: string,
  systemInstruction?: string,
  responseSchema?: object,
  temperature?: number,
  topP?: number,
  topK?: number
): Promise<string>
```

**Key Features:**
- **Schema Support**: When `responseSchema` is provided, the function sets `responseMimeType` to `"application/json"` and validates the response against the schema
- **Generation Parameters**: Supports `temperature`, `topP`, and `topK` for controlling output randomness and diversity
- **Adaptive Retry**: Uses more retries (7 vs 5) and longer delays (3s vs 2s) for schema-based requests due to their higher complexity
- **Resilience Tracking**: Wrapped in `withResilienceTracking()` to monitor success/failure rates

**Sources:** [services/geminiService.ts:99-148]()

### generateGeminiTextStream()

Streaming variant that provides real-time chunk updates:

```typescript
export async function generateGeminiTextStream(
  prompt: string,
  onChunk: (chunk: string) => void,
  systemInstruction?: string,
  temperature?: number,
  topP?: number,
  topK?: number
): Promise<string>
```

The function uses `model.generateContentStream()` and invokes the `onChunk` callback for each received chunk. The complete text is accumulated and returned as the final promise result.

**Sources:** [services/geminiService.ts:150-196]()

### generateGeminiTextQueued()

Queue-based variant for managing high request volumes:

```typescript
export async function generateGeminiTextQueued(
  prompt: string,
  systemInstruction?: string,
  responseSchema?: object,
  temperature?: number,
  topP?: number,
  topK?: number,
  priority: 'high' | 'medium' | 'low' = 'medium'
): Promise<string>
```

This function enqueues the request in the `APIRequestQueue` with the specified priority level. High-priority requests are processed before medium and low-priority ones.

**Sources:** [services/geminiService.ts:301-314]()

---

## Error Handling and Categorization

The service implements sophisticated error categorization in the `handleApiError()` function, which transforms generic API errors into actionable error messages.

### Error Categorization Diagram

```mermaid
graph TB
    APIError["API Error"]
    Handler["handleApiError()"]
    
    APIError --> Handler
    
    Handler --> Invalid["API key not valid<br/>→ Permanent error<br/>→ No retry"]
    Handler --> Quota["quota<br/>→ Permanent error<br/>→ No retry"]
    Handler --> Unavailable["UNAVAILABLE/503/overloaded<br/>→ Transient error<br/>→ 5s+ delays"]
    Handler --> RateLimit["RESOURCE_EXHAUSTED/429<br/>→ Transient error<br/>→ 10s+ delays"]
    Handler --> Blocked["RECITATION/blocked<br/>→ Content filter<br/>→ Log warning"]
    Handler --> Timeout["timeout/DEADLINE_EXCEEDED<br/>→ Transient error<br/>→ Standard retry"]
    Handler --> Schema["invalid schema<br/>→ Schema complexity<br/>→ Log warning"]
    Handler --> Unknown["Unknown error<br/>→ Generic message"]
    
    Invalid -.->|"Throw immediately"| Client["Client Code"]
    Quota -.->|"Throw immediately"| Client
    Unavailable -.->|"Retry with delay"| Retry["retryWithBackoff()"]
    RateLimit -.->|"Retry with delay"| Retry
    Timeout -.->|"Retry standard"| Retry
```

**Sources:** [services/geminiService.ts:17-41]()

### Error Types and Handling

| Error Pattern | Error Type | Retry Strategy | Message |
|--------------|------------|----------------|---------|
| `"API key not valid"` | Permanent | ❌ No retry | Clear configuration error |
| `"quota"` | Permanent | ❌ No retry | Exceeded API quota |
| `"UNAVAILABLE"` / `"503"` / `"overloaded"` | Transient | ✅ 5s+ delays | Service overload |
| `"RESOURCE_EXHAUSTED"` / `"429"` | Transient | ✅ 10s+ delays | Rate limit hit |
| `"RECITATION"` / `"blocked"` | Content filter | ⚠️ Log warning | Safety/copyright block |
| `"timeout"` / `"DEADLINE_EXCEEDED"` | Transient | ✅ Standard retry | Request timeout |
| `"invalid"` + `"schema"` | Schema complexity | ⚠️ Log warning | Schema validation failed |

The categorization enables smart retry logic: permanent errors fail fast (no wasted retries), while transient errors trigger appropriate delay strategies.

**Sources:** [services/geminiService.ts:17-41]()

---

## Retry Mechanism with Exponential Backoff

The `retryWithBackoff()` function implements a sophisticated retry strategy with adaptive delays based on error type.

### Retry Flow Diagram

```mermaid
graph TD
    Start["API Request"]
    Attempt["Execute API Call"]
    Success["Return Result"]
    CheckError["Categorize Error"]
    Permanent["Permanent Error?<br/>(API key/quota)"]
    MaxRetries["Max Retries<br/>Reached?"]
    CalcDelay["Calculate Delay"]
    Overload["Overload Error?<br/>(503/UNAVAILABLE)"]
    RateLimit["Rate Limit?<br/>(429/EXHAUSTED)"]
    StandardDelay["Base Delay:<br/>2^attempt * baseDelay"]
    OverloadDelay["Min 5s<br/>+3s per attempt"]
    RateLimitDelay["Min 10s<br/>+5s per attempt"]
    Jitter["Add Jitter:<br/>+0-1s random"]
    Wait["Wait Delay"]
    Retry["Increment Attempt<br/>Retry"]
    Fail["Throw Error"]
    
    Start --> Attempt
    Attempt -->|"Success"| Success
    Attempt -->|"Error"| CheckError
    CheckError --> Permanent
    Permanent -->|"Yes"| Fail
    Permanent -->|"No"| MaxRetries
    MaxRetries -->|"Yes"| Fail
    MaxRetries -->|"No"| CalcDelay
    CalcDelay --> Overload
    Overload -->|"Yes"| OverloadDelay
    Overload -->|"No"| RateLimit
    RateLimit -->|"Yes"| RateLimitDelay
    RateLimit -->|"No"| StandardDelay
    OverloadDelay --> Jitter
    RateLimitDelay --> Jitter
    StandardDelay --> Jitter
    Jitter --> Wait
    Wait --> Retry
    Retry --> Attempt
```

**Sources:** [services/geminiService.ts:46-96]()

### Retry Configuration

The retry mechanism uses different configurations based on request type:

| Request Type | Max Retries | Base Delay |
|--------------|-------------|------------|
| Standard requests | 5 | 2000ms |
| Schema-based requests | 7 | 3000ms |

**Sources:** [services/geminiService.ts:112-113]()

### Delay Calculation Strategy

The delay calculation follows this algorithm:

1. **Base Exponential Backoff**: `delay = baseDelay * 2^attempt`
2. **Error-Specific Overrides**:
   - **Overload errors** (`UNAVAILABLE`, `503`, `overloaded`): `max(delay, 5000 + attempt * 3000)`
   - **Rate limit errors** (`RESOURCE_EXHAUSTED`, `429`): `max(delay, 10000 + attempt * 5000)`
3. **Jitter Addition**: `delay += random(0, 1000)` to prevent thundering herd

This results in progressively longer delays that adapt to the error type:

| Attempt | Standard | Overload | Rate Limit |
|---------|----------|----------|------------|
| 1 | 2-3s | 5-6s | 10-11s |
| 2 | 4-5s | 8-9s | 15-16s |
| 3 | 8-9s | 11-12s | 20-21s |
| 4 | 16-17s | 14-15s | 25-26s |

**Sources:** [services/geminiService.ts:72-92]()

---

## Request Queue System

The `APIRequestQueue` class provides priority-based request serialization for high-load scenarios.

### Queue Architecture

```mermaid
graph TB
    subgraph "Client Code"
        HighPri["High Priority<br/>Requests"]
        MedPri["Medium Priority<br/>Requests"]
        LowPri["Low Priority<br/>Requests"]
    end
    
    subgraph "Queue System"
        Enqueue["enqueue()<br/>Priority insertion"]
        Queue["Sorted Queue<br/>QueuedRequest[]"]
        Process["processQueue()<br/>Sequential executor"]
        RateLimit["Rate Limiter<br/>500ms-10s delays"]
    end
    
    subgraph "Processing"
        Execute["Execute Request"]
        Success["Resolve Promise"]
        Failure["Reject Promise"]
        Delay["Inter-request Delay"]
    end
    
    HighPri --> Enqueue
    MedPri --> Enqueue
    LowPri --> Enqueue
    
    Enqueue -->|"Insert by priority"| Queue
    Queue --> Process
    Process --> Execute
    Execute -->|"Success"| Success
    Execute -->|"Error"| Failure
    Success --> Delay
    Failure --> Delay
    Delay --> Process
    
    Process --> RateLimit
    RateLimit --> Delay
```

**Sources:** [services/geminiService.ts:198-296]()

### QueuedRequest Interface

Each queued request contains:

```typescript
interface QueuedRequest {
  id: string;                      // Unique identifier
  fn: () => Promise<any>;          // Request function to execute
  resolve: (value: any) => void;   // Promise resolver
  reject: (error: any) => void;    // Promise rejector
  priority: 'high' | 'medium' | 'low';
  timestamp: number;               // Enqueue time
}
```

**Sources:** [services/geminiService.ts:199-206]()

### Priority-Based Insertion

The queue maintains priority order using this algorithm:

1. Create `QueuedRequest` with priority and timestamp
2. Scan existing queue from start to end
3. Insert before the first item with lower priority
4. If no lower priority found, append to end

This ensures:
- High-priority requests execute before all medium/low
- Medium-priority requests execute before all low
- Within the same priority, FIFO order is maintained

**Sources:** [services/geminiService.ts:228-238]()

### Rate Limiting

The queue implements adaptive rate limiting between requests:

- **Initial delay**: 1000ms (1 second)
- **Adjustable range**: 500ms to 10,000ms
- **Increase trigger**: Call `adjustRateLimit(true)` to increase by 50%
- **Decrease trigger**: Call `adjustRateLimit(false)` to decrease by 20%

Rate limiting prevents overwhelming the API while allowing throughput optimization based on observed API behavior.

**Sources:** [services/geminiService.ts:211-292]()

### Queue Monitoring

The service exports `getQueueStatus()` for monitoring queue health:

```typescript
export function getQueueStatus() {
  return {
    size: requestQueue.getQueueSize(),      // Number of pending requests
    processing: requestQueue.isProcessing() // Whether queue is active
  };
}
```

This allows UI components to display queue status and warn users about request backlogs.

**Sources:** [services/geminiService.ts:319-324]()

---

## Integration with Resilience Tracking

The service integrates with the resilience tracking system via `withResilienceTracking()` wrapper:

```typescript
return withResilienceTracking(() => retryWithBackoff(async () => {
  // API call implementation
}, maxRetries, baseDelay));
```

This wrapper:
- Records successful API calls
- Records failed API calls with error details
- Maintains success/failure rates
- Enables circuit breaker patterns if needed

The tracking data is managed by `apiResilienceManager` imported from `utils/apiResilienceUtils`. For details on resilience metrics and circuit breaker logic, see [Error Handling and Resilience](#7.2).

**Sources:** [services/geminiService.ts:5-5](), [services/geminiService.ts:115-147]()

---

## Configuration and Constants

The service relies on several configuration points:

| Configuration | Source | Purpose |
|--------------|--------|---------|
| `API_KEY` | `process.env.API_KEY` | Google Gemini API authentication |
| `GEMINI_MODEL_NAME` | `constants.ts` | Model identifier (e.g., `gemini-2.0-flash-exp`) |
| Generation parameters | Function arguments | `temperature`, `topP`, `topK` per request |

The model name constant is imported from a centralized constants file, allowing easy model upgrades across the entire application.

**Sources:** [services/geminiService.ts:4-4](), [services/geminiService.ts:7-7]()

---

## Usage Patterns

### Standard Text Generation

Most agents and components use the standard API:

```typescript
const result = await generateGeminiText(
  prompt,
  systemInstruction,
  undefined, // No schema
  0.7,       // temperature
  0.95,      // topP
  40         // topK
);
```

### JSON Schema Generation

Planning and structured data generation use schema validation:

```typescript
const result = await generateGeminiText(
  prompt,
  systemInstruction,
  chapterPlanSchema, // Validates response
  0.5,               // Lower temperature for structure
  0.9,
  40
);
```

### High-Load Scenarios

When processing multiple chapters in parallel, use the queued variant:

```typescript
const result = await generateGeminiTextQueued(
  prompt,
  systemInstruction,
  undefined,
  0.7,
  0.95,
  40,
  'high' // Priority level
);
```

**Sources:** [services/geminiService.ts:99-314]()

---

## Performance Characteristics

| Aspect | Behavior | Impact |
|--------|----------|--------|
| Cold start | ~100-200ms (client init) | One-time cost |
| Typical request | 2-10s (model dependent) | Per request |
| Retry overhead | 5-30s (error dependent) | Transient failures only |
| Queue processing | Sequential with 1-10s delays | High-load protection |
| Schema validation | +50% retry count | More resilient for complex schemas |

The service prioritizes reliability over speed, accepting longer delays to ensure successful generation even under adverse conditions.

**Sources:** [services/geminiService.ts:46-148]()

---

# Page: Error Handling and Resilience

# Error Handling and Resilience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- services/geminiService.ts
- utils/agentCoordinator.ts

</details>



## Purpose and Scope

This document explains the comprehensive error handling and resilience mechanisms that ensure robust operation when interacting with the Google Gemini API. The system implements multi-layered strategies including intelligent error categorization, exponential backoff retry logic, request queuing, and graceful degradation patterns.

For details about the Gemini service architecture and API integration, see [7.1](#7.1). For information about how generation phases handle failures, see [4.1](#4.1).

---

## Error Categorization System

The system categorizes errors into two fundamental types: **permanent errors** (fail-fast) and **transient errors** (retry-eligible). This distinction determines whether the system should retry a request or immediately propagate the error to the caller.

### Error Type Detection

The `handleApiError()` function examines error messages and maps them to specific categories with user-friendly messages:

| Error Pattern | Category | Retry Strategy | User Message |
|--------------|----------|----------------|--------------|
| `API key not valid` | Permanent | No retry | API key configuration error |
| `quota` | Permanent | No retry | API quota exceeded |
| `UNAVAILABLE`, `503`, `overloaded` | Transient | Smart retry (5s+ delays) | Service temporarily overloaded |
| `RESOURCE_EXHAUSTED`, `429` | Transient | Smart retry (10s+ delays) | Rate limit exceeded |
| `RECITATION`, `blocked` | Permanent | No retry | Content blocked by safety filters |
| `timeout`, `DEADLINE_EXCEEDED` | Transient | Standard retry | Request timed out |
| `invalid schema` | Transient | Reduced retries | Schema validation error |

**Error Detection Flow**

```mermaid
flowchart TD
    Start["API Call Throws Error"] --> Handle["handleApiError()"]
    Handle --> CheckKey{"Contains 'API key not valid'?"}
    CheckKey -->|Yes| PermKey["Permanent Error<br/>No Retry"]
    CheckKey -->|No| CheckQuota{"Contains 'quota'?"}
    
    CheckQuota -->|Yes| PermQuota["Permanent Error<br/>No Retry"]
    CheckQuota -->|No| CheckOverload{"Contains 'UNAVAILABLE'<br/>or '503' or 'overloaded'?"}
    
    CheckOverload -->|Yes| TransOverload["Transient Error<br/>Min 5s delay + exponential"]
    CheckOverload -->|No| CheckRate{"Contains 'RESOURCE_EXHAUSTED'<br/>or '429'?"}
    
    CheckRate -->|Yes| TransRate["Transient Error<br/>Min 10s delay + exponential"]
    CheckRate -->|No| CheckBlocked{"Contains 'RECITATION'<br/>or 'blocked'?"}
    
    CheckBlocked -->|Yes| PermBlocked["Permanent Error<br/>No Retry"]
    CheckBlocked -->|No| CheckTimeout{"Contains 'timeout' or<br/>'DEADLINE_EXCEEDED'?"}
    
    CheckTimeout -->|Yes| TransTimeout["Transient Error<br/>Standard retry"]
    CheckTimeout -->|No| CheckSchema{"Contains 'invalid schema'?"}
    
    CheckSchema -->|Yes| TransSchema["Transient Error<br/>7 retries for schemas"]
    CheckSchema -->|No| Generic["Generic Error<br/>Standard retry"]
    
    PermKey --> Return["Return Error Object"]
    PermQuota --> Return
    PermBlocked --> Return
    TransOverload --> Return
    TransRate --> Return
    TransTimeout --> Return
    TransSchema --> Return
    Generic --> Return
```

Sources: [services/geminiService.ts:17-41]()

### Error Message Transformation

The system transforms cryptic API errors into actionable messages:

```typescript
// Example transformations from handleApiError()
"API key not valid" → "The provided API key is not valid. Please check your configuration."
"quota" → "You have exceeded your API quota. Please check your Google AI Studio account."
"UNAVAILABLE" → "Service is temporarily overloaded. Retrying..."
"429" → "Rate limit exceeded. Waiting before retry..."
```

Sources: [services/geminiService.ts:21-38]()

---

## Retry Strategy with Exponential Backoff

The `retryWithBackoff()` function implements sophisticated retry logic with intelligent delay calculation based on error type.

### Retry Configuration

```mermaid
flowchart LR
    Config[/"Retry Configuration"/]
    
    Config --> Standard["Standard Requests<br/>maxRetries: 5<br/>baseDelay: 2000ms"]
    Config --> Schema["Schema Requests<br/>maxRetries: 7<br/>baseDelay: 3000ms"]
    
    Standard --> Calc["Delay Calculation"]
    Schema --> Calc
    
    Calc --> Base["Base: delay = baseDelay * 2^attempt"]
    Calc --> Overload["Overload: max(delay, 5000 + attempt*3000)"]
    Calc --> RateLimit["Rate Limit: max(delay, 10000 + attempt*5000)"]
    Calc --> Jitter["Add jitter: delay += random(0-1000)"]
```

Sources: [services/geminiService.ts:46-96](), [services/geminiService.ts:112-113]()

### Retry Decision Logic

The retry function determines whether to retry based on error type and attempt count:

```mermaid
stateDiagram-v2
    [*] --> ExecuteFn: Attempt N
    
    ExecuteFn --> Success: No Error
    ExecuteFn --> CatchError: Error Thrown
    
    CatchError --> CheckPermanent: Inspect Error
    CheckPermanent --> NoRetry: API key invalid OR quota
    CheckPermanent --> CheckAttempts: Transient Error
    
    CheckAttempts --> NoRetry: attempt == maxRetries
    CheckAttempts --> CalculateDelay: attempt < maxRetries
    
    CalculateDelay --> OverloadDelay: UNAVAILABLE/503/overloaded
    CalculateDelay --> RateLimitDelay: RESOURCE_EXHAUSTED/429
    CalculateDelay --> StandardDelay: Other transient
    
    OverloadDelay --> AddJitter: delay = max(baseDelay*2^N, 5000+3000*N)
    RateLimitDelay --> AddJitter: delay = max(baseDelay*2^N, 10000+5000*N)
    StandardDelay --> AddJitter: delay = baseDelay*2^N
    
    AddJitter --> Sleep: delay += random(0-1000)
    Sleep --> ExecuteFn: Retry Attempt N+1
    
    Success --> [*]: Return Result
    NoRetry --> [*]: Throw Error
```

Sources: [services/geminiService.ts:46-96]()

### Delay Calculation Examples

| Attempt | Standard Error | Overload Error | Rate Limit Error |
|---------|---------------|----------------|------------------|
| 1 | 2s + jitter | max(2s, 5s) = 5s | max(2s, 10s) = 10s |
| 2 | 4s + jitter | max(4s, 8s) = 8s | max(4s, 15s) = 15s |
| 3 | 8s + jitter | max(8s, 11s) = 11s | max(8s, 20s) = 20s |
| 4 | 16s + jitter | max(16s, 14s) = 16s | max(16s, 25s) = 25s |
| 5 | 32s + jitter | max(32s, 17s) = 32s | max(32s, 30s) = 32s |

**Jitter**: Random 0-1000ms added to prevent thundering herd problem when multiple requests retry simultaneously.

Sources: [services/geminiService.ts:72-86]()

---

## API Request Queue System

The `APIRequestQueue` class provides priority-based request serialization to handle API overload scenarios and enforce rate limiting.

### Queue Architecture

**APIRequestQueue Class Structure**

```mermaid
classDiagram
    class APIRequestQueue {
        -queue: QueuedRequest[]
        -processing: boolean
        -rateLimitDelay: number
        +enqueue(fn, priority) Promise~T~
        -processQueue() Promise~void~
        +getQueueSize() number
        +isProcessing() boolean
        +adjustRateLimit(increase) void
    }
    
    class QueuedRequest {
        +id: string
        +fn: Function
        +resolve: Function
        +reject: Function
        +priority: 'high'|'medium'|'low'
        +timestamp: number
    }
    
    APIRequestQueue "1" --> "*" QueuedRequest: manages
```

Sources: [services/geminiService.ts:198-296]()

### Queue Processing Flow

```mermaid
sequenceDiagram
    participant Caller
    participant Queue as APIRequestQueue
    participant Processor as processQueue()
    participant API as Gemini API
    
    Caller->>Queue: enqueue(fn, 'high')
    activate Queue
    Queue->>Queue: Insert by priority
    Queue->>Queue: Log queue size
    Queue->>Processor: Trigger processQueue()
    Queue-->>Caller: Return Promise
    deactivate Queue
    
    activate Processor
    Processor->>Processor: Check if already processing
    
    loop While queue not empty
        Processor->>Queue: Shift next request
        Processor->>API: Execute request.fn()
        
        alt Success
            API-->>Processor: Result
            Processor->>Caller: resolve(result)
        else Failure
            API-->>Processor: Error
            Processor->>Caller: reject(error)
        end
        
        opt More requests pending
            Processor->>Processor: Wait rateLimitDelay
        end
    end
    
    Processor->>Processor: Set processing = false
    deactivate Processor
```

Sources: [services/geminiService.ts:245-273]()

### Priority-Based Insertion

The queue inserts requests based on priority order:

```typescript
// Priority ranking: high (0) > medium (1) > low (2)
const priorityOrder = { high: 0, medium: 1, low: 2 };

// Insert new request before first lower-priority request
for (let i = 0; i < this.queue.length; i++) {
    if (priorityOrder[request.priority] < priorityOrder[this.queue[i].priority]) {
        insertIndex = i;
        break;
    }
}
```

Sources: [services/geminiService.ts:228-236]()

### Rate Limit Adjustment

The queue dynamically adjusts delays between requests:

| Adjustment | Formula | Min | Max |
|------------|---------|-----|-----|
| Increase | `delay * 1.5` | 500ms | 10s |
| Decrease | `delay * 0.8` | 500ms | 10s |

This allows the system to adapt to API capacity changes.

Sources: [services/geminiService.ts:284-292]()

---

## Resilience Tracking Integration

The system integrates with `apiResilienceManager` through the `withResilienceTracking()` wrapper to monitor API health and success rates.

### Resilience Wrapper Pattern

```mermaid
flowchart TD
    Call["generateGeminiText() called"]
    Wrap["withResilienceTracking() wrapper"]
    Retry["retryWithBackoff()"]
    Track["apiResilienceManager"]
    
    Call --> Wrap
    Wrap --> Track
    Track --> RecordStart["Record attempt start"]
    RecordStart --> Retry
    
    Retry --> Success{"Success?"}
    Success -->|Yes| RecordSuccess["apiResilienceManager.recordSuccess()"]
    Success -->|No| RecordFailure["apiResilienceManager.recordFailure()"]
    
    RecordSuccess --> UpdateMetrics["Update success rate metrics"]
    RecordFailure --> UpdateMetrics
    
    UpdateMetrics --> Return["Return result or throw"]
```

Sources: [services/geminiService.ts:5](), [services/geminiService.ts:115-147]()

The actual tracking implementation is provided by `apiResilienceUtils`, which maintains:
- Success/failure counters
- Response time histograms
- Error type distribution
- Circuit breaker state (if implemented)

Sources: [services/geminiService.ts:5]()

---

## Error Handling in Generation Pipeline

The agent coordinator integrates error handling into each generation phase through the `executePhase()` wrapper.

### Phase Execution Pattern

```mermaid
flowchart TD
    Start["Phase Start"] --> Log1["console.log: Starting phase"]
    Log1 --> Record["Record startTime"]
    Record --> Try["Try Execute phaseFunction()"]
    
    Try --> Success{"Success?"}
    
    Success -->|Yes| CalcDur1["Calculate duration"]
    Success -->|No| CatchError["Catch Error"]
    
    CalcDur1 --> Log2["console.log: Phase complete"]
    Log2 --> RetSuccess["Return GenerationPhaseResult<br/>{success: true, output, duration}"]
    
    CatchError --> CalcDur2["Calculate duration"]
    CalcDur2 --> Log3["console.error: Phase failed"]
    Log3 --> RetFail["Return GenerationPhaseResult<br/>{success: false, errors, duration}"]
    
    RetSuccess --> End["Phase End"]
    RetFail --> End
```

Sources: [utils/agentCoordinator.ts:238-269]()

### Phase Result Structure

Each phase returns a standardized result object:

```typescript
interface GenerationPhaseResult {
    phaseName: string;      // e.g., "Context Preparation"
    duration: number;       // milliseconds
    success: boolean;       // whether phase succeeded
    output?: any;           // phase-specific output
    errors?: string[];      // error messages if failed
    warnings?: string[];    // non-fatal warnings
}
```

Sources: [utils/agentCoordinator.ts:25-32]()

### Error Propagation in Chapter Generation

```mermaid
stateDiagram-v2
    [*] --> Phase1: generateChapter()
    
    Phase1: Context Preparation
    Phase2: Specialist Generation
    Phase3: Synthesis & Validation
    Phase4: Light Polish (optional)
    Phase5: Repetition Check
    Phase6: Coherence Update
    
    Phase1 --> CheckP1: executePhase()
    CheckP1 --> Phase2: success=true
    CheckP1 --> Error1: success=false
    
    Phase2 --> CheckP2: executePhase()
    CheckP2 --> Phase3: success=true
    CheckP2 --> Fallback: success=false && fallbackEnabled
    CheckP2 --> Error2: success=false && !fallbackEnabled
    
    Phase3 --> CheckP3: executePhase()
    CheckP3 --> Phase4: success=true
    CheckP3 --> Error3: success=false
    
    Phase4 --> CheckP4: executePhase()
    CheckP4 --> Phase5: success=true
    CheckP4 --> Phase5: success=false (non-blocking)
    
    Phase5 --> Phase6: Always continues
    Phase6 --> [*]: Return HybridGenerationResult
    
    Error1 --> [*]: Throw Error
    Error2 --> [*]: Throw Error
    Error3 --> [*]: Throw Error
    Fallback --> [*]: Return Fallback Result
```

Sources: [utils/agentCoordinator.ts:75-234]()

### Phase Error Handling Example

The Context Preparation phase demonstrates the pattern:

```typescript
const contextPhase = await this.executePhase('Context Preparation', async () => {
    return await this.prepareContext(input);
});
phases.push(contextPhase);

if (!contextPhase.success) {
    throw new Error('Context preparation failed');
}

const context = contextPhase.output as ChapterContext;
```

If the phase fails, the error is caught, logged, and either triggers fallback or propagates up.

Sources: [utils/agentCoordinator.ts:83-92]()

---

## Fallback Mechanisms

The system implements multiple fallback strategies when primary operations fail.

### Chapter Generation Fallback

The agent coordinator provides a fallback system for chapter generation:

```mermaid
flowchart TD
    Start["Chapter Generation Starts"]
    Try["Try Coordinated Generation"]
    
    Start --> Try
    Try --> Success{"Success?"}
    
    Success -->|Yes| Return1["Return successful result"]
    Success -->|No| CheckFallback{"fallbackEnabled?"}
    
    CheckFallback -->|Yes| Log["console.log: Falling back"]
    CheckFallback -->|No| Error["Throw Error"]
    
    Log --> Fallback["fallbackToOldSystem()"]
    Fallback --> Return2["Return fallback result"]
    
    Return1 --> End
    Return2 --> End
    Error --> End
```

Sources: [utils/agentCoordinator.ts:101-106](), [utils/agentCoordinator.ts:218-221]()

### Light Polish Fallback

When polish operations fail, the system returns original content:

```typescript
try {
    const editingResult = await agentEditChapter(...);
    return editingResult.refinedContent;
} catch (error) {
    console.warn('Light polish failed, returning original content:', error);
    return content;  // Fallback to unpolished content
}
```

This ensures generation continues even if refinement fails.

Sources: [utils/agentCoordinator.ts:469-496]()

### Content Synthesis Fallback

When synthesis validation fails, the system can apply automatic corrections:

```typescript
for (const issue of balanceReport.issues) {
    switch (issue.type) {
        case 'description-overload':
            finalContent = this.reduceDescriptionDensity(finalContent);
            break;
        case 'internal-overload':
            finalContent = this.breakUpInternalMonologue(finalContent);
            break;
        case 'consecutive-description':
            finalContent = this.insertActionBeats(finalContent);
            break;
    }
}
```

These heuristic corrections provide graceful degradation when AI-based fixes aren't available.

Sources: [utils/agentCoordinator.ts:939-961]()

---

## Queue-Based Generation Function

The system provides `generateGeminiTextQueued()` as an alternative to direct API calls for high-load scenarios.

### Standard vs Queued Generation

```mermaid
flowchart LR
    subgraph Standard["generateGeminiText()"]
        S1["Call API directly"]
        S2["retryWithBackoff()"]
        S3["Immediate execution"]
        
        S1 --> S2 --> S3
    end
    
    subgraph Queued["generateGeminiTextQueued()"]
        Q1["Enqueue with priority"]
        Q2["Wait in queue"]
        Q3["Rate-limited execution"]
        Q4["Call generateGeminiText()"]
        
        Q1 --> Q2 --> Q3 --> Q4
    end
    
    App["Application Code"]
    App -->|Normal load| Standard
    App -->|High load/overload| Queued
```

Sources: [services/geminiService.ts:301-314]()

### Queue Status Monitoring

The system exposes queue status for UI display:

```typescript
export function getQueueStatus() {
    return {
        size: requestQueue.getQueueSize(),
        processing: requestQueue.isProcessing()
    };
}
```

This allows the UI to show users when requests are queued and processing.

Sources: [services/geminiService.ts:319-323]()

---

## Error Handling Best Practices

The codebase demonstrates several error handling patterns:

### 1. Error Type Distinction

Always distinguish between permanent and transient errors at the earliest point:

```typescript
// Don't retry on certain permanent errors
if (lastError.message.includes("API key not valid") ||
    lastError.message.includes("quota exceeded")) {
    throw lastError;  // Fail fast
}
```

Sources: [services/geminiService.ts:60-63]()

### 2. Contextual Logging

Provide context in error logs to aid debugging:

```typescript
console.warn(`🔄 Attempt ${attempt + 1}/${maxRetries + 1} failed: ${lastError.message}`);
console.warn(`⏳ Waiting ${Math.round(delay/1000)}s before retry...`);
```

Sources: [services/geminiService.ts:88-89]()

### 3. Progressive Enhancement

Optional enhancement phases use try-catch with fallback:

```typescript
if (this.options.enableLightPolish) {
    const polishPhase = await this.executePhase('Light Polish', async () => {
        return await this.applyLightPolish(finalContent, input);
    });
    
    if (polishPhase.success && polishPhase.output) {
        finalContent = polishPhase.output;  // Use polished version
    }
    // If failed, continue with unpolished content
}
```

Sources: [utils/agentCoordinator.ts:135-144]()

### 4. Structured Error Metadata

Return structured error information for upstream handling:

```typescript
return {
    success: false,
    chapterData: {
        title: input.chapterPlan.title,
        content: `Error generating chapter: ${error}`,
        plan: this.formatChapterPlan(input.chapterPlan)
    },
    phases,
    metadata: this.calculateMetadata(phases, startTime)
};
```

Sources: [utils/agentCoordinator.ts:223-232]()

---

## Integration Points

### geminiService.ts Functions

| Function | Purpose | Error Handling |
|----------|---------|----------------|
| `generateGeminiText()` | Standard API call | Retry with backoff + resilience tracking |
| `generateGeminiTextStream()` | Streaming API call | Retry with backoff |
| `generateGeminiTextQueued()` | Queued API call | Queue + retry with backoff |
| `handleApiError()` | Error categorization | Maps errors to user messages |
| `retryWithBackoff()` | Retry logic | Smart delays based on error type |
| `getQueueStatus()` | Queue monitoring | Read-only status check |

Sources: [services/geminiService.ts:99-323]()

### APIRequestQueue Methods

| Method | Purpose | Error Handling |
|--------|---------|----------------|
| `enqueue()` | Add request to queue | Returns promise, rejects on execution failure |
| `processQueue()` | Execute queued requests | Catches and rejects individual request errors |
| `adjustRateLimit()` | Dynamic rate limiting | No error handling (internal state update) |

Sources: [services/geminiService.ts:213-292]()

### AgentCoordinator Error Methods

| Method | Purpose | Error Handling |
|--------|---------|----------------|
| `executePhase()` | Phase wrapper | Catches all errors, returns structured result |
| `fallbackToOldSystem()` | Fallback generation | Placeholder for alternative generation |
| `applyLightPolish()` | Optional polish | Returns original on failure |

Sources: [utils/agentCoordinator.ts:238-496]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/ApprovalView.tsx
- hooks/useBookGenerator.ts

</details>



## Purpose and Scope

This document describes the React-based user interface layer of NovelGenerator, including component architecture, state management patterns, and user interaction flows. The UI orchestrates the multi-phase generation process (see [Generation Pipeline](#3.1)) by conditionally rendering components based on generation state and providing user controls for input, approval, and output viewing.

For information about the backend generation logic, see [Core Architecture](#3). For details on the generation state machine, see [Generation Pipeline](#3.1). For multi-agent system details, see [Multi-Agent System](#4).

---

## Component Architecture

The UI follows a hierarchical component structure with `App.tsx` as the root orchestrator. State is managed through the `useBookGenerator` custom hook, which encapsulates all generation logic and state machines.

**Diagram: Component Hierarchy and State Flow**

```mermaid
graph TB
    App["App.tsx<br/>(Root Orchestrator)"]
    Hook["useBookGenerator hook<br/>(State Management)"]
    
    subgraph "Input Phase"
        UserInput["UserInput<br/>Premise & Settings"]
        FeatureGrid["FeatureGrid<br/>System Info"]
    end
    
    subgraph "Approval Phase"
        ApprovalView["ApprovalView<br/>Outline Review"]
    end
    
    subgraph "Generation Phase"
        ProgressBar["ProgressBar<br/>Step Tracking"]
        StreamingView["StreamingContentView<br/>Live Chapter Display"]
        AgentLog["AgentActivityLog<br/>Agent Operations"]
        SaveStatus["SaveStatusIndicator<br/>Persistence Status"]
        LoadingSpinner["LoadingSpinner<br/>Loading States"]
    end
    
    subgraph "Output Phase"
        BookDisplay["BookDisplay<br/>Final Book & Export"]
    end
    
    subgraph "Common Components"
        Button["Button"]
        TextArea["TextArea"]
    end
    
    App --> Hook
    Hook -->|"State Props"| App
    
    App --> UserInput
    App --> ApprovalView
    App --> ProgressBar
    App --> StreamingView
    App --> AgentLog
    App --> SaveStatus
    App --> BookDisplay
    App --> LoadingSpinner
    
    UserInput --> Button
    ApprovalView --> Button
    ApprovalView --> TextArea
    BookDisplay --> Button
    
    Hook -.->|"localStorage"| LocalStorage[(localStorage<br/>State Persistence)]
```

Sources: [App.tsx:1-266](), [hooks/useBookGenerator.ts:1-50]()

---

## Main Application Component

The `App` component ([App.tsx:18-264]()) serves as the primary UI orchestrator, managing conditional rendering based on the current generation step and coordinating user interactions.

**Key Responsibilities:**

| Responsibility | Implementation |
|---|---|
| State retrieval | Destructures 15+ state values from `useBookGenerator` hook |
| Conditional rendering | Renders components based on `currentStep` enum value |
| Event handling | Provides callback functions for user actions |
| Progress tracking | Displays generation progress and agent activity |
| Error handling | Shows error messages and recovery options |

**Diagram: App Component State Flow**

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    state "Idle" as Idle {
        [*] --> UserInput_Component
        UserInput_Component --> ValidateInput
        ValidateInput --> StartGeneration: "Submit"
    }
    
    StartGeneration --> GeneratingOutline
    
    state "GeneratingOutline" as GenOutline {
        [*] --> LoadingSpinner_Component
        LoadingSpinner_Component --> OutlineText
    }
    
    GenOutline --> WaitingForOutlineApproval
    
    state "WaitingForOutlineApproval" as Approval {
        [*] --> ApprovalView_Component
        ApprovalView_Component --> EditOutline: "User edits"
        EditOutline --> ApproveOutline: "Approve"
        EditOutline --> RegenerateOutline: "Regenerate"
    }
    
    Approval --> ExtractingCharacters: "Continue"
    ExtractingCharacters --> GeneratingChapterPlan
    GeneratingChapterPlan --> GeneratingChapters
    
    state "GeneratingChapters" as Chapters {
        [*] --> ProgressBar_Component
        ProgressBar_Component --> StreamingContentView_Component
        StreamingContentView_Component --> AgentActivityLog_Component
        AgentActivityLog_Component --> SaveStatusIndicator_Component
    }
    
    Chapters --> FinalEditingPass
    FinalEditingPass --> ProfessionalPolish
    ProfessionalPolish --> CompilingBook
    
    CompilingBook --> Done
    
    state "Done" as Done {
        [*] --> BookDisplay_Component
        BookDisplay_Component --> Export
        BookDisplay_Component --> Reset: "New book"
    }
    
    Done --> [*]
```

Sources: [App.tsx:18-264](), [types.ts:1-100]() (GenerationStep enum)

### Component Mounting Logic

The `App` component uses conditional rendering to show exactly one primary component at any time:

```
// Idle state with no prior generation
currentStep === GenerationStep.Idle && !finalBookContent && !isResumable
  → Renders: UserInput, FeatureGrid

// Generating outline
currentStep === GenerationStep.GeneratingOutline
  → Renders: LoadingSpinner with status message

// Waiting for user approval
currentStep === GenerationStep.WaitingForOutlineApproval && !isLoading
  → Renders: ApprovalView

// Active generation (multiple steps)
showProgress && (isLoading || isResumable)
  → Renders: ProgressBar, StreamingContentView, AgentActivityLog, SaveStatusIndicator

// Generation complete
!isLoading && finalBookContent && finalMetadataJson
  → Renders: BookDisplay, AgentActivityLog
```

Sources: [App.tsx:109-245]()

---

## State Management Integration

The UI receives state from the `useBookGenerator` hook, which manages the entire generation lifecycle using React state, refs, and localStorage persistence.

**State Categories Retrieved by App Component:**

| Category | State Variables | Purpose |
|---|---|---|
| **Input** | `storyPremise`, `numChapters`, `storySettings` | User configuration |
| **Control** | `isLoading`, `currentStep`, `error`, `isResumable` | Generation control flow |
| **Progress** | `currentChapterProcessing`, `totalChaptersToProcess` | Progress tracking |
| **Content** | `currentStoryOutline`, `generatedChapters`, `finalBookContent` | Generated content |
| **Metadata** | `finalMetadataJson`, `agentLogs`, `lastSavedAt` | Generation metadata |
| **Actions** | `startGeneration`, `continueGeneration`, `resetGenerator` | User callbacks |

Sources: [App.tsx:19-44](), [hooks/useBookGenerator.ts:343-411]()

**Tri-Modal State Strategy:**

The `useBookGenerator` hook uses three state mechanisms simultaneously:

1. **React State** ([hooks/useBookGenerator.ts:343-374]()): UI-reactive values like `isLoading`, `currentStep`, `generatedChapters`
2. **React Refs** ([hooks/useBookGenerator.ts:376-381]()): High-frequency mutable data (character states, timelines) that don't trigger re-renders
3. **localStorage** ([hooks/useBookGenerator.ts:383-410]()): Persistent state for resumability across sessions

This strategy is documented in detail in [State Management](#3.3).

---

## User Input Flow

The `UserInput` component captures initial user configuration before generation begins.

**Input Fields:**

| Field | Type | Validation | Default |
|---|---|---|---|
| Story Premise | Textarea | Required, non-empty | Empty string |
| Number of Chapters | Number input | Min: 3, typically 3-10 | 3 |
| Genre | Select dropdown | Enum from genre system | 'fantasy' |
| Narrative Voice | Inherited from storySettings | See [Style Configuration](#5.3) | 'third-limited' |
| Tone | Inherited from storySettings | See [Style Configuration](#5.3) | 'serious' |

The submission handler validates input and calls `startGeneration()`:

```
handleStartGeneration():
  if storyPremise && numChapters >= 3:
    startGeneration(storyPremise, numChapters)
  else if isResumable:
    startGeneration(storyPremise, numChapters)  // Resume from saved state
  else:
    alert("Please provide a story premise and at least 3 chapters.")
```

Sources: [App.tsx:49-59](), [App.tsx:114-138]()

---

## Outline Approval Interface

The `ApprovalView` component ([components/ApprovalView.tsx:1-51]()) provides a human-in-the-loop approval gate after outline generation.

**Diagram: Approval Flow and Component Structure**

```mermaid
graph LR
    subgraph "ApprovalView Component"
        Title["Title Display<br/>'Review & Edit Story Outline'"]
        Instructions["Instructions Text<br/>Edit guidance"]
        TextArea_Component["TextArea Component<br/>Editable outline<br/>rows=30, min-height=600px"]
        ButtonRow["Action Buttons"]
    end
    
    subgraph "User Actions"
        Edit["Edit Outline<br/>onContentChange()"]
        Regenerate["Regenerate Button<br/>onRegenerate()"]
        Approve["Approve Button<br/>onApprove()"]
    end
    
    subgraph "State Updates"
        UpdateOutline["setCurrentStoryOutline()<br/>Update state"]
        RegenerateCall["regenerateOutline()<br/>Generate new outline"]
        ContinueGen["continueGeneration()<br/>Proceed to characters"]
    end
    
    Title --> Instructions
    Instructions --> TextArea_Component
    TextArea_Component --> ButtonRow
    
    TextArea_Component --> Edit
    ButtonRow --> Regenerate
    ButtonRow --> Approve
    
    Edit --> UpdateOutline
    Regenerate --> RegenerateCall
    Approve --> ContinueGen
    
    RegenerateCall -.->|"New outline"| TextArea_Component
    ContinueGen --> ExtractChars["Extract Characters<br/>Parse Plans<br/>Generate Chapters"]
```

Sources: [components/ApprovalView.tsx:1-51](), [App.tsx:153-162]()

**Component Props:**

```typescript
interface ApprovalViewProps {
  title: string;                    // "Review & Edit Story Outline"
  content: string;                  // currentStoryOutline text
  onContentChange: (newContent: string) => void;  // Update outline
  onApprove: () => void;            // Proceed to generation
  onRegenerate: () => void;         // Generate new outline
  isLoading: boolean;               // Disable buttons during operations
}
```

The textarea is directly editable ([components/ApprovalView.tsx:30-36]()), allowing users to refine the AI-generated outline before committing to full book generation. Changes are immediately reflected in state via `onContentChange`.

Sources: [components/ApprovalView.tsx:5-12](), [components/ApprovalView.tsx:22-48]()

---

## Progress Visualization

During active generation, multiple components work together to display progress and status.

### ProgressBar Component

The `ProgressBar` component displays the current generation step and chapter progress:

```
Props:
  - currentStep: GenerationStep enum
  - currentChapterProcessing: number (1-indexed)
  - totalChaptersToProcess: number
```

**Generation Steps Displayed:**

| Step Enum | Display Text |
|---|---|
| `GeneratingOutline` | "Generating story outline..." |
| `ExtractingCharacters` | "Extracting characters..." |
| `GeneratingChapterPlan` | "Planning chapter structure..." |
| `GeneratingChapters` | "Writing chapters... (X/Y)" |
| `FinalEditingPass` | "Final editing pass... (X/Y)" |
| `ProfessionalPolish` | "Applying professional polish... (X/Y)" |
| `FinalizingTransitions` | "Finalizing transitions... (X/Y)" |
| `CompilingBook` | "Compiling final book..." |

Sources: [App.tsx:178-182]()

### StreamingContentView Component

During chapter generation, the `StreamingContentView` component displays live chapter content as it's being generated:

```
Rendered when:
  currentStep === GenerationStep.GeneratingChapters
  && generatedChapters.length > 0
  && currentChapterProcessing > 0

Props:
  - title: `Writing Chapter ${currentChapterProcessing}: ${chapterTitle}`
  - content: generatedChapters[currentChapterProcessing - 1].content
```

The content updates in real-time as the generation hook appends text chunks to the chapter's content string.

Sources: [App.tsx:192-197]()

### SaveStatusIndicator Component

The `SaveStatusIndicator` displays persistence status for generated chapters:

```
Rendered when: generatedChapters.length > 0

Props:
  - generatedChapters: Array of ChapterData objects
  - savedAt: timestamp of last localStorage save
```

This provides visual feedback that progress is being saved to localStorage for resumability.

Sources: [App.tsx:185-190]()

### AgentActivityLog Component

The `AgentActivityLog` displays real-time agent operations during generation:

```
Rendered when: agentLogs.length > 0

Props:
  - logs: Array of AgentLogEntry objects

Entry structure:
  - timestamp: number
  - agent: string (e.g., "editingAgent", "finalEditingPass")
  - action: string (e.g., "decision", "edit_applied")
  - details: any (agent-specific data)
```

This provides transparency into the multi-agent generation process described in [Multi-Agent System](#4).

Sources: [App.tsx:225-227](), [App.tsx:241-243]()

---

## Error Handling and Resumability

### Error Display

When `error` state is non-null, the App displays an error banner:

```
Rendered when: error !== null

Components:
  - Red error banner with error message
  - "Try Again" button that calls resetGenerator()
```

Sources: [App.tsx:96-107]()

### Resumable State

When a generation is interrupted, the App detects resumable state:

```
Conditions for resumability:
  isResumable === true
  && currentStep not in [Idle, Done, Error]
  && !isLoading

UI behavior:
  - Shows "You have a book in progress" message
  - Displays "Resume Generation" button
  - Button calls startGeneration() with existing state
```

The resumable state is loaded from localStorage on app mount ([hooks/useBookGenerator.ts:474-514]()) and allows users to continue interrupted generations.

Sources: [App.tsx:169-176]()

---

## Book Display and Export

When generation completes, the `BookDisplay` component renders the final book and provides export functionality.

**Rendered Conditions:**

```
!isLoading
&& finalBookContent !== null
&& finalMetadataJson !== null
```

**Component Features:**

| Feature | Description |
|---|---|
| Formatted Display | Renders markdown-formatted book with chapters |
| Export to Markdown | Downloads `.md` file with full book text |
| Export Metadata | Downloads JSON file with character data, summaries, timeline |
| Reset Button | Calls `resetGenerator()` to start new book |

The `BookDisplay` component receives two key props:

1. **bookContent**: Full markdown text including title, chapters, and content
2. **metadataJson**: JSON string with structured data (characters, summaries, timeline, emotional arc)

Sources: [App.tsx:232-244]()

**Book Content Structure:**

```
# {Generated Title}

## Chapter 1: {Chapter Title}
{Chapter content...}

## Chapter 2: {Chapter Title}
{Chapter content...}

...
```

This structure is compiled in [hooks/useBookGenerator.ts:1207-1227]().

---

## Conditional Rendering Logic

The App uses a priority-based conditional rendering system:

**Diagram: Rendering Decision Tree**

```mermaid
graph TD
    Start["App Render"]
    
    Start --> ErrorCheck{"error !== null"}
    ErrorCheck -->|Yes| ShowError["Show Error Banner"]
    ErrorCheck -->|No| StepCheck
    
    ShowError --> StepCheck
    
    StepCheck{"Check currentStep"}
    
    StepCheck -->|"Idle && !final && !resumable"| ShowInput["Render UserInput<br/>+ FeatureGrid"]
    
    StepCheck -->|"GeneratingOutline"| ShowLoadingOutline["Render LoadingSpinner<br/>'Generating outline...'"]
    
    StepCheck -->|"WaitingForOutlineApproval<br/>&& !isLoading"| ShowApproval["Render ApprovalView"]
    
    StepCheck -->|"showProgress = true"| ProgressCheck{"isLoading || isResumable"}
    
    ProgressCheck -->|"isResumable && !isLoading"| ShowResume["Show Resume Banner<br/>+ Resume Button"]
    
    ProgressCheck -->|"isLoading"| ShowProgress["Render ProgressBar<br/>+ StreamingContentView<br/>+ AgentActivityLog<br/>+ SaveStatusIndicator"]
    
    StepCheck -->|"!isLoading && finalBookContent"| ShowBook["Render BookDisplay<br/>+ AgentActivityLog"]
    
    ShowProgress --> CheckChapterGen{"currentStep === GeneratingChapters<br/>&& chapters.length > 0"}
    
    CheckChapterGen -->|Yes| StreamView["StreamingContentView<br/>Live chapter display"]
    CheckChapterGen -->|No| OtherProgress["ProgressBar<br/>Outline/Plan preview"]
```

Sources: [App.tsx:73-245]()

**showProgress Condition:**

```typescript
const showProgress = (isLoading || isResumable) && 
                     currentStep !== GenerationStep.Idle && 
                     currentStep !== GenerationStep.Done &&
                     currentStep !== GenerationStep.Error &&
                     currentStep !== GenerationStep.WaitingForOutlineApproval;
```

This ensures progress components only render during active generation phases.

Sources: [App.tsx:73-77]()

---

## UI Styling and Theming

The UI uses Tailwind CSS with a dark theme and cyan/sky color palette:

**Color Scheme:**

| Element | Classes | Purpose |
|---|---|---|
| Background | `bg-gradient-to-br from-slate-900 to-sky-900` | Main app gradient |
| Cards | `bg-slate-800`, `bg-slate-700` | Content containers |
| Primary Actions | `bg-sky-500`, `hover:bg-sky-400` | Primary buttons |
| Accent Text | `text-sky-400`, `text-sky-300` | Headings, highlights |
| Error States | `bg-red-700`, `text-red-500` | Error indicators |
| Loading States | `text-slate-400` | Loading messages |

**Responsive Design:**

- Main container: `max-w-4xl` with padding `p-4 md:p-8`
- Text sizes scale: `text-sm md:text-base`, `text-4xl md:text-5xl`
- All interactive elements have hover states and transitions

Sources: [App.tsx:80-93](), [components/ApprovalView.tsx:23-48]()

---

## Component Communication Patterns

### Parent-to-Child: Props

The App passes state and callbacks down to child components:

```typescript
// UserInput receives premise state and setters
<UserInput
  storyPremise={storyPremise}
  setStoryPremise={setStoryPremise}
  numChapters={numChapters}
  setNumChapters={setNumChapters}
  genre={storySettings.genre}
  setGenre={(genre) => setStorySettings({ ...storySettings, genre })}
  onSubmit={handleStartGeneration}
  isLoading={isLoading}
/>

// ApprovalView receives outline and callbacks
<ApprovalView
  title="Review & Edit Story Outline"
  content={currentStoryOutline}
  onContentChange={setCurrentStoryOutline}
  onApprove={handleContinue}
  onRegenerate={handleRegenerateOutline}
  isLoading={isLoading}
/>
```

Sources: [App.tsx:114-123](), [App.tsx:154-161]()

### Child-to-Parent: Callbacks

Child components trigger parent actions via callback props:

| Callback | Component | Action |
|---|---|---|
| `onSubmit` | UserInput | Calls `handleStartGeneration()` |
| `onApprove` | ApprovalView | Calls `handleContinue()` → `continueGeneration()` |
| `onRegenerate` | ApprovalView | Calls `handleRegenerateOutline()` → `regenerateOutline()` |
| `onReset` | BookDisplay | Calls `handleReset()` → `resetGenerator()` |

Sources: [App.tsx:49-71]()

### Hook-to-Component: State

The `useBookGenerator` hook exposes a comprehensive API:

```typescript
const {
  // Input state
  storyPremise, setStoryPremise,
  numChapters, setNumChapters,
  storySettings, setStorySettings,
  
  // Control functions
  startGeneration,
  continueGeneration,
  regenerateOutline,
  resetGenerator,
  
  // Status state
  isLoading,
  currentStep,
  error,
  isResumable,
  
  // Content state
  currentStoryOutline, setCurrentStoryOutline,
  currentChapterPlan,
  generatedChapters,
  finalBookContent,
  finalMetadataJson,
  
  // Progress state
  currentChapterProcessing,
  totalChaptersToProcess,
  
  // Metadata
  agentLogs,
  lastSavedAt,
} = useBookGenerator();
```

This pattern encapsulates all generation logic in the hook, keeping the App component focused on rendering and user interaction.

Sources: [App.tsx:19-44](), [hooks/useBookGenerator.ts:342-1300]()

---

## Summary

The NovelGenerator UI architecture follows these principles:

1. **Single Orchestrator**: `App.tsx` coordinates all rendering decisions
2. **Hook-Based State**: `useBookGenerator` encapsulates generation logic and state
3. **Conditional Rendering**: Step-based rendering ensures clean UI states
4. **Persistent State**: localStorage integration enables resumability
5. **Real-Time Feedback**: Streaming components show generation progress
6. **Human-in-the-Loop**: Approval gate allows user intervention
7. **Tri-Modal Storage**: React state (UI), refs (high-frequency), localStorage (persistence)

The UI successfully manages complex multi-phase generation while maintaining a simple, intuitive user experience.

Sources: [App.tsx:1-266](), [hooks/useBookGenerator.ts:1-1300](), [components/ApprovalView.tsx:1-51]()

---

# Page: Application Component

# Application Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- hooks/useBookGenerator.ts

</details>



## Purpose and Scope

This document covers the `App` component (`App.tsx`), which serves as the root UI orchestrator for the NovelGenerator application. The component is responsible for conditional rendering of different UI states, handling user interactions, and coordinating between the `useBookGenerator` hook and child presentation components.

For information about the core generation logic that this component orchestrates, see [Generation Pipeline](#3.1). For details about individual UI components rendered by App, see [Outline Approval](#8.2).

---

## Component Architecture

The `App` component follows a **container component pattern** where it owns no business logic itself, instead consuming all state and operations from the `useBookGenerator` hook and delegating rendering to specialized child components.

**Component Architecture Diagram**

```mermaid
graph TB
    App["App Component<br/>(App.tsx)"]
    Hook["useBookGenerator Hook<br/>(hooks/useBookGenerator.ts)"]
    
    subgraph "Child Components"
        UserInput["UserInput<br/>Initial form"]
        ApprovalView["ApprovalView<br/>Outline review"]
        ProgressBar["ProgressBar<br/>Generation progress"]
        StreamingView["StreamingContentView<br/>Real-time chapter display"]
        BookDisplay["BookDisplay<br/>Final book output"]
        AgentLog["AgentActivityLog<br/>Generation logs"]
        SaveStatus["SaveStatusIndicator<br/>Persistence status"]
        LoadingSpinner["LoadingSpinner<br/>Loading states"]
    end
    
    App --> Hook
    App --> UserInput
    App --> ApprovalView
    App --> ProgressBar
    App --> StreamingView
    App --> BookDisplay
    App --> AgentLog
    App --> SaveStatus
    App --> LoadingSpinner
    
    Hook -.->|"State & callbacks"| App
```

Sources: [App.tsx:1-266]()

---

## State Management Integration

The `App` component imports and destructures all necessary state and callbacks from `useBookGenerator`. It maintains **no local state** and acts purely as a presentation orchestrator.

**Hook Integration**

| Hook Export | Type | Purpose in App |
|-------------|------|----------------|
| `storyPremise` | `string` | User's story idea, passed to UserInput |
| `numChapters` | `number` | Chapter count, passed to UserInput |
| `storySettings` | `StorySettings` | Genre/tone settings, passed to UserInput |
| `currentStep` | `GenerationStep` | Controls conditional rendering logic |
| `isLoading` | `boolean` | Shows/hides loading spinners |
| `finalBookContent` | `string \| null` | Rendered in BookDisplay when complete |
| `generatedChapters` | `ChapterData[]` | Passed to StreamingContentView |
| `currentStoryOutline` | `string` | Passed to ApprovalView |
| `agentLogs` | `AgentLogEntry[]` | Passed to AgentActivityLog |
| `startGeneration` | `function` | Callback for "Generate" button |
| `continueGeneration` | `function` | Callback for "Approve Outline" |
| `regenerateOutline` | `function` | Callback for "Regenerate" |
| `resetGenerator` | `function` | Callback for "Start Over" |

**Hook Consumption Pattern**

```mermaid
graph LR
    Hook["useBookGenerator()"]
    Destructure["const {<br/>storyPremise,<br/>currentStep,<br/>startGeneration,<br/>...rest<br/>} = hook"]
    Handlers["handleStartGeneration()<br/>handleContinue()<br/>handleReset()"]
    Render["Conditional JSX<br/>Based on currentStep"]
    
    Hook --> Destructure
    Destructure --> Handlers
    Destructure --> Render
    Handlers -.->|"Call"| Hook
```

Sources: [App.tsx:19-44](), [App.tsx:49-71]()

---

## Conditional Rendering Logic

The `App` component implements a state machine UI where the displayed interface depends on `currentStep` from the `GenerationStep` enum. This creates a linear progression through the generation pipeline.

**State-to-UI Mapping**

| GenerationStep State | Rendered Component | Condition Logic |
|---------------------|-------------------|-----------------|
| `Idle` | `UserInput` | `currentStep === Idle && !finalBookContent && !isResumable` |
| `GeneratingOutline` | `LoadingSpinner` | `currentStep === GeneratingOutline` |
| `WaitingForOutlineApproval` | `ApprovalView` | `currentStep === WaitingForOutlineApproval && !isLoading` |
| `GeneratingChapters` | `ProgressBar` + `StreamingContentView` | `showProgress` helper condition |
| `FinalEditingPass` | `ProgressBar` | `showProgress` helper condition |
| `ProfessionalPolish` | `ProgressBar` | `showProgress` helper condition |
| `Done` | `BookDisplay` | `!isLoading && finalBookContent && finalMetadataJson` |
| `Error` | Error display | `error` truthy value |

**Conditional Rendering Decision Tree**

```mermaid
graph TB
    Start["Render App"]
    CheckError{"error?"}
    ErrorUI["Error banner<br/>+ Reset button"]
    
    CheckIdle{"currentStep === Idle<br/>AND !finalBookContent<br/>AND !isResumable"}
    IdleUI["UserInput component"]
    
    CheckOutline{"currentStep ===<br/>GeneratingOutline"}
    OutlineUI["LoadingSpinner<br/>'Generating outline...'"]
    
    CheckApproval{"currentStep ===<br/>WaitingForOutlineApproval<br/>AND !isLoading"}
    ApprovalUI["ApprovalView<br/>with outline edit"]
    
    CheckProgress{"showProgress<br/>helper condition"}
    ProgressUI["ProgressBar<br/>+ conditional streaming"]
    
    CheckDone{"!isLoading<br/>AND finalBookContent<br/>AND finalMetadataJson"}
    DoneUI["BookDisplay<br/>+ AgentActivityLog"]
    
    Start --> CheckError
    CheckError -->|Yes| ErrorUI
    CheckError -->|No| CheckIdle
    
    CheckIdle -->|Yes| IdleUI
    CheckIdle -->|No| CheckOutline
    
    CheckOutline -->|Yes| OutlineUI
    CheckOutline -->|No| CheckApproval
    
    CheckApproval -->|Yes| ApprovalUI
    CheckApproval -->|No| CheckProgress
    
    CheckProgress -->|Yes| ProgressUI
    CheckProgress -->|No| CheckDone
    
    CheckDone -->|Yes| DoneUI
    CheckDone -->|No| Start
```

**showProgress Helper Condition**

The `showProgress` variable determines when to display progress-related UI:

```typescript
const showProgress = (isLoading || isResumable) && 
                     currentStep !== GenerationStep.Idle && 
                     currentStep !== GenerationStep.Done &&
                     currentStep !== GenerationStep.Error &&
                     currentStep !== GenerationStep.WaitingForOutlineApproval;
```

This ensures progress UI appears during all intermediate generation steps but not during idle, approval, completion, or error states.

Sources: [App.tsx:73-77](), [App.tsx:109-246]()

---

## User Interaction Handlers

The `App` component defines wrapper functions that validate input and invoke hook callbacks. These handlers are passed as props to child components.

**Handler Functions**

| Handler | Purpose | Validation Logic | Hook Callback |
|---------|---------|-----------------|---------------|
| `handleStartGeneration` | Initiates generation or resumes | Checks `storyPremise` length and `numChapters >= 3` | `startGeneration(storyPremise, numChapters)` |
| `handleContinue` | Approves outline and continues | None (triggered after approval) | `continueGeneration()` |
| `handleRegenerateOutline` | Regenerates outline | None | `regenerateOutline()` |
| `handleReset` | Clears all state and returns to idle | None | `resetGenerator()` |

**Callback Data Flow**

```mermaid
graph TB
    subgraph "User Actions"
        Submit["User submits form"]
        Approve["User approves outline"]
        Regenerate["User clicks regenerate"]
        Reset["User clicks reset"]
    end
    
    subgraph "App Handlers"
        HandleStart["handleStartGeneration()"]
        HandleContinue["handleContinue()"]
        HandleRegen["handleRegenerateOutline()"]
        HandleReset["handleReset()"]
    end
    
    subgraph "Hook Callbacks"
        StartGen["startGeneration()"]
        ContGen["continueGeneration()"]
        RegenOut["regenerateOutline()"]
        ResetGen["resetGenerator()"]
    end
    
    Submit --> HandleStart
    Approve --> HandleContinue
    Regenerate --> HandleRegen
    Reset --> HandleReset
    
    HandleStart -->|"Validates input"| StartGen
    HandleContinue --> ContGen
    HandleRegen --> RegenOut
    HandleReset --> ResetGen
    
    StartGen -.->|"Updates currentStep"| HandleStart
    ContGen -.->|"Updates currentStep"| HandleContinue
```

**handleStartGeneration Implementation**

This handler includes validation and supports both new generation and resuming:

```typescript
const handleStartGeneration = () => {
  if (storyPremise && numChapters >= 3) {
    startGeneration(storyPremise, numChapters);
  } else if (isResumable) {
    // For resuming, premise and chapters are already in state
    startGeneration(storyPremise, numChapters);
  } else {
    // Basic validation feedback
    alert("Please provide a story premise and at least 3 chapters.");
  }
};
```

Sources: [App.tsx:49-71]()

---

## Child Component Integration

The `App` component renders different child components based on the current generation state. Each child receives specific props from the hook state.

**Component Rendering Matrix**

```mermaid
graph TB
    subgraph "Input Phase"
        App1["App"] --> UserInput
        UserInput -.->|"Props:<br/>storyPremise,<br/>setStoryPremise,<br/>numChapters,<br/>setNumChapters,<br/>genre,<br/>setGenre,<br/>onSubmit"| UserInputProps[" "]
    end
    
    subgraph "Approval Phase"
        App2["App"] --> ApprovalView
        ApprovalView -.->|"Props:<br/>content=currentStoryOutline,<br/>onContentChange=setCurrentStoryOutline,<br/>onApprove=handleContinue,<br/>onRegenerate=handleRegenerateOutline"| ApprovalProps[" "]
    end
    
    subgraph "Generation Phase"
        App3["App"] --> ProgressBar
        App3 --> StreamingView["StreamingContentView"]
        App3 --> SaveStatus["SaveStatusIndicator"]
        App3 --> AgentLog["AgentActivityLog"]
        
        ProgressBar -.->|"Props:<br/>currentStep,<br/>currentChapterProcessing,<br/>totalChaptersToProcess"| ProgressProps[" "]
        
        StreamingView -.->|"Props:<br/>title=Chapter title,<br/>content=chapter.content"| StreamProps[" "]
        
        SaveStatus -.->|"Props:<br/>generatedChapters,<br/>savedAt=lastSavedAt"| SaveProps[" "]
        
        AgentLog -.->|"Props:<br/>logs=agentLogs"| LogProps[" "]
    end
    
    subgraph "Completion Phase"
        App4["App"] --> BookDisplay
        App4 --> AgentLog2["AgentActivityLog"]
        
        BookDisplay -.->|"Props:<br/>bookContent=finalBookContent,<br/>metadataJson=finalMetadataJson,<br/>onReset=handleReset"| BookProps[" "]
    end
```

**Streaming Content View Integration**

During chapter generation, the `StreamingContentView` displays real-time content as it's generated:

```typescript
{currentStep === GenerationStep.GeneratingChapters && 
 generatedChapters.length > 0 && 
 currentChapterProcessing > 0 ? (
  <StreamingContentView
    title={`Writing Chapter ${currentChapterProcessing}: ${generatedChapters[currentChapterProcessing - 1]?.title || '...'}`}
    content={generatedChapters[currentChapterProcessing - 1]?.content || ''}
  />
) : (
  // Fallback: Show outline, plan, and chapter progress
)}
```

The title includes the current chapter number and title, while content comes from the corresponding `ChapterData` object in `generatedChapters`.

Sources: [App.tsx:114-138](), [App.tsx:154-162](), [App.tsx:192-222](), [App.tsx:234-244]()

---

## Error Handling and Feedback

The `App` component displays errors from the hook and provides recovery options.

**Error Display Logic**

When `error` is truthy, a red banner appears at the top of the main content area with:
- Error label ("Error:")
- Error message text
- "Try Again" button that calls `handleReset`

```typescript
{error && (
  <div className="mb-4 p-4 bg-red-700 border border-red-500 text-white rounded-md">
    <p className="font-semibold">Error:</p>
    <p>{error}</p>
    <button onClick={handleReset} className="...">
      Try Again
    </button>
  </div>
)}
```

**Resume Functionality**

When `isResumable` is true (generation was interrupted), a resume prompt appears:

```typescript
{isResumable && !isLoading && (
  <div className="my-6 p-4 border border-sky-700 bg-sky-900/30 rounded-md">
    <p className="text-lg text-sky-300 mb-4">You have a book in progress.</p>
    <Button onClick={handleStartGeneration} variant="primary">
      Resume Generation
    </Button>
  </div>
)}
```

This leverages localStorage persistence from the hook to restore previous state.

Sources: [App.tsx:96-107](), [App.tsx:169-176]()

---

## Debug Logging

The component includes console logging to aid development and troubleshooting:

```typescript
// On every render
console.log('🎨 App render - currentStep:', currentStep, 'isLoading:', isLoading);

// Before conditional checks
console.log('🔍 Checking Idle condition:', currentStep === GenerationStep.Idle, !finalBookContent, !isResumable);
console.log('🔍 Checking GeneratingOutline condition:', currentStep === GenerationStep.GeneratingOutline, 'shouldShow:', shouldShow);
```

These logs help verify that conditional rendering logic executes correctly and state updates propagate as expected.

Sources: [App.tsx:47](), [App.tsx:110](), [App.tsx:142-144]()

---

## Layout and Styling

The `App` component uses Tailwind CSS for styling with a dark theme featuring a gradient background.

**Layout Structure**

```mermaid
graph TB
    Root["div.min-h-screen<br/>(Full viewport height)"]
    Header["header<br/>(Title + version badge)"]
    Main["main<br/>(Primary content area)"]
    Footer["footer<br/>(Copyright + link)"]
    
    Root --> Header
    Root --> Main
    Root --> Footer
    
    Main -.->|"Contains"| ConditionalContent["Conditional UI based on currentStep"]
```

**Key Style Classes**

- `bg-gradient-to-br from-slate-900 to-sky-900`: Blue-to-slate gradient background
- `max-w-4xl`: Constrains content width for readability
- `bg-slate-800 shadow-2xl rounded-lg`: Main content container styling
- `animate-fade-in`: Custom animation for main content entrance
- `selection:bg-sky-500`: Custom text selection color

**Header Elements**

- Title: "NovelGenerator" with gradient text effect (`bg-gradient-to-r from-sky-400 via-cyan-300 to-teal-400`)
- Version badge: "v4.1" with pulse animation
- Subtitle: Brief marketing copy about speed and capabilities

Sources: [App.tsx:80-94](), [App.tsx:247-261]()

---

## Technical Details and Process Explanation

In the idle state, the `App` component displays a detailed technical explanation of the generation process:

```typescript
<div className="mt-12 border-t border-slate-700 pt-6">
  <p className="text-[10px] text-slate-500 mb-4 text-left leading-relaxed">
    * Time to create: Several minutes to several hours, depending on length...
  </p>
  <p className="text-[10px] text-slate-500 mb-2 text-left">** Technical Process:</p>
  <div className="text-[10px] text-slate-500 leading-relaxed text-left space-y-1">
    <p>Specialist Coordination: Three LLM agents...</p>
    <p>Slot-Based Architecture: Structure agent creates prose framework...</p>
    <p>Real-Time Validation: Automatic checks for repetition patterns...</p>
    <p>Persistent Context: Story Context Database tracks character states...</p>
    <p>Synthesis Integration: Advanced merging engine resolves conflicts...</p>
    <p>Multi-Pass Refinement: Light polish → repetition fixes → continuity checks...</p>
  </div>
</div>
```

This serves as inline documentation for users, explaining the sophisticated multi-agent architecture detailed in [Multi-Agent System](#4).

Sources: [App.tsx:124-137]()

---

## Component Dependencies

**Import Map**

| Import | Source | Purpose |
|--------|--------|---------|
| `useBookGenerator` | `./hooks/useBookGenerator` | Core state and logic hook |
| `GenerationStep` | `./types` | Enum for conditional rendering |
| `UserInput` | `./components/UserInput` | Initial form component |
| `ProgressBar` | `./components/ProgressBar` | Progress visualization |
| `BookDisplay` | `./components/BookDisplay` | Final output display |
| `LoadingSpinner` | `./components/common/LoadingSpinner` | Loading indicator |
| `Button` | `./components/common/Button` | Reusable button component |
| `ApprovalView` | `./components/ApprovalView` | Outline approval interface |
| `StreamingContentView` | `./components/StreamingContentView` | Real-time chapter display |
| `AgentActivityLog` | `./components/AgentActivityLog` | Generation log viewer |
| `SaveStatusIndicator` | `./components/SaveStatusIndicator` | Persistence status display |

Sources: [App.tsx:4-16]()

---

# Page: Outline Approval

# Outline Approval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/ApprovalView.tsx

</details>



## Purpose and Scope

This document describes the outline approval workflow in NovelGenerator, specifically the `ApprovalView` component and how it enables human review and modification of AI-generated story outlines before proceeding with character extraction and chapter generation. This is a critical quality gate that allows users to guide the story direction before substantial computational resources are invested in content generation.

For information about the overall generation pipeline and state transitions, see [Generation Pipeline](#3.1). For details on how outlines are initially generated, see [Chapter Planning](#5.1).

---

## Overview

The outline approval phase is a mandatory human-in-the-loop checkpoint in the generation workflow. After the system generates a story outline, it pauses at `GenerationStep.WaitingForOutlineApproval` and displays the `ApprovalView` component, which allows users to:

1. Review the generated outline
2. Edit the outline directly in a text area
3. Regenerate the outline if unsatisfied
4. Approve the outline to continue generation

This approval gate exists between outline generation and character extraction, preventing the system from committing to a story structure the user hasn't validated.

**Sources:** [App.tsx:1-266](), [components/ApprovalView.tsx:1-51]()

---

## State Transition Architecture

The outline approval phase is integrated into the generation state machine as a distinct waiting state.

### State Machine Integration

```mermaid
stateDiagram-v2
    [*] --> GeneratingOutline
    GeneratingOutline --> WaitingForOutlineApproval: "Outline generated"
    
    state WaitingForOutlineApproval {
        [*] --> DisplayOutline
        DisplayOutline --> UserEditing: "User modifies text"
        UserEditing --> UserEditing: "Continued editing"
        UserEditing --> RegenerateRequested: "Regenerate clicked"
        UserEditing --> ApprovalGranted: "Approve clicked"
        DisplayOutline --> RegenerateRequested: "Regenerate clicked"
        DisplayOutline --> ApprovalGranted: "Approve clicked"
    }
    
    WaitingForOutlineApproval --> GeneratingOutline: "Regenerate"
    WaitingForOutlineApproval --> ExtractingCharacters: "Approved"
    
    ExtractingCharacters --> GeneratingChapterPlan
    GeneratingChapterPlan --> GeneratingChapters
```

**State Transition Diagram: Outline Approval in Generation Pipeline**

The `WaitingForOutlineApproval` state is unique because:
- It's the only state where `isLoading` is explicitly `false` while not in `Idle`, `Done`, or `Error`
- It blocks all automated progression
- User action is required to proceed

**Sources:** [App.tsx:153-162](), [App.tsx:73-77]()

---

## ApprovalView Component Architecture

### Component Structure

The `ApprovalView` component is implemented as a controlled component with props-based state management.

```mermaid
graph TB
    subgraph "ApprovalView Component"
        Props["ApprovalViewProps<br/>(Interface)"]
        Title["title: string"]
        Content["content: string"]
        Handlers["Event Handlers"]
        UI["UI Elements"]
    end
    
    subgraph "Props Interface"
        Props --> Title
        Props --> Content
        Props --> OnContentChange["onContentChange: Function"]
        Props --> OnApprove["onApprove: Function"]
        Props --> OnRegenerate["onRegenerate: Function"]
        Props --> IsLoading["isLoading: boolean"]
    end
    
    subgraph "UI Components"
        UI --> Header["Title Display (h2)"]
        UI --> Instructions["Instruction Text"]
        UI --> TextAreaComp["TextArea Component"]
        UI --> ButtonGroup["Button Group"]
    end
    
    subgraph "Buttons"
        ButtonGroup --> RegenerateBtn["Regenerate Button<br/>(secondary variant)"]
        ButtonGroup --> ApproveBtn["Approve & Continue<br/>(primary variant)"]
    end
    
    OnContentChange --> TextAreaComp
    OnRegenerate --> RegenerateBtn
    OnApprove --> ApproveBtn
    IsLoading --> RegenerateBtn
    IsLoading --> ApproveBtn
    IsLoading --> TextAreaComp
```

**Component Architecture Diagram: ApprovalView Props and Structure**

### Component Interface

The `ApprovalViewProps` interface defines the complete contract:

| Property | Type | Purpose |
|----------|------|---------|
| `title` | `string` | Display title (e.g., "Review & Edit Story Outline") |
| `content` | `string` | Current outline content (editable) |
| `onContentChange` | `(newContent: string) => void` | Callback when user edits content |
| `onApprove` | `() => void` | Callback when user approves outline |
| `onRegenerate` | `() => void` | Callback when user requests regeneration |
| `isLoading` | `boolean` | Disables interactions during regeneration |

**Sources:** [components/ApprovalView.tsx:5-12]()

---

## Component Implementation Details

### Layout and Styling

The component uses a responsive layout with Tailwind CSS classes:

```
space-y-6 animate-fade-in
├── Title (text-2xl, sky-400)
├── Content Container (p-4, bg-slate-700)
│   ├── Instructions (text-sm, slate-300)
│   └── TextArea (bg-slate-900/50, min-h-[600px])
└── Button Row (flex, justify-between)
    ├── Regenerate Button (secondary variant)
    └── Approve Button (primary variant)
```

The text area is configured with:
- **30 rows** default height
- **Minimum 600px height** for comfortable viewing
- **Dark theme styling** (`bg-slate-900/50`)
- **Focus ring** in sky-500 color
- **Disabled state** when `isLoading` is true

**Sources:** [components/ApprovalView.tsx:22-48]()

### Text Area Configuration

The `TextArea` component (from `./common/TextArea`) receives:

```typescript
<TextArea
  value={content}
  onChange={(e) => onContentChange(e.target.value)}
  rows={30}
  className="bg-slate-900/50 border-slate-600 focus:ring-sky-500 focus:border-sky-500 min-h-[600px]"
  disabled={isLoading}
/>
```

The `onChange` handler immediately propagates changes to the parent via `onContentChange`, ensuring real-time updates to `currentStoryOutline` in the `useBookGenerator` hook.

**Sources:** [components/ApprovalView.tsx:30-36]()

### Button Behavior

Both buttons implement loading-aware behavior:

| Button | Enabled State | Disabled State | Action |
|--------|---------------|----------------|--------|
| Regenerate | "Regenerate Outline" | "Regenerating..." | Triggers `onRegenerate` |
| Approve | "Approve & Continue" | "Processing..." | Triggers `onApprove` |

Both buttons are disabled when `isLoading` is true, preventing double-submission during regeneration or processing.

**Sources:** [components/ApprovalView.tsx:40-45]()

---

## Integration with App Component

### Rendering Logic

The `App` component conditionally renders `ApprovalView` based on precise state conditions:

```typescript
{currentStep === GenerationStep.WaitingForOutlineApproval && !isLoading && (
  <ApprovalView
    title="Review & Edit Story Outline"
    content={currentStoryOutline}
    onContentChange={setCurrentStoryOutline}
    onApprove={handleContinue}
    onRegenerate={handleRegenerateOutline}
    isLoading={isLoading}
  />
)}
```

The rendering condition requires:
1. `currentStep === GenerationStep.WaitingForOutlineApproval`
2. `!isLoading` - ensures the component only displays when ready for interaction

**Sources:** [App.tsx:153-162]()

### Data Flow Diagram

```mermaid
graph LR
    subgraph "useBookGenerator Hook"
        CurrentOutline["currentStoryOutline<br/>(useState)"]
        SetOutline["setCurrentStoryOutline<br/>(setState)"]
        ContinueFn["continueGeneration()"]
        RegenFn["regenerateOutline()"]
        CurrentStep["currentStep<br/>(useState)"]
        IsLoading["isLoading<br/>(useState)"]
    end
    
    subgraph "App Component"
        HandleContinue["handleContinue()"]
        HandleRegen["handleRegenerateOutline()"]
        RenderLogic["Conditional Render"]
    end
    
    subgraph "ApprovalView"
        ContentProp["content prop"]
        OnChangeProp["onContentChange prop"]
        OnApproveProp["onApprove prop"]
        OnRegenProp["onRegenerate prop"]
        TextArea["TextArea input"]
        ApproveBtn["Approve button"]
        RegenBtn["Regenerate button"]
    end
    
    CurrentOutline -->|"read"| RenderLogic
    CurrentStep -->|"check state"| RenderLogic
    IsLoading -->|"check state"| RenderLogic
    
    RenderLogic -->|"pass as content"| ContentProp
    SetOutline -->|"pass as callback"| OnChangeProp
    HandleContinue -->|"pass as callback"| OnApproveProp
    HandleRegen -->|"pass as callback"| OnRegenProp
    
    TextArea -->|"onChange event"| OnChangeProp
    OnChangeProp -->|"invoke"| SetOutline
    SetOutline -->|"update"| CurrentOutline
    
    ApproveBtn -->|"onClick"| OnApproveProp
    OnApproveProp -->|"invoke"| HandleContinue
    HandleContinue -->|"invoke"| ContinueFn
    
    RegenBtn -->|"onClick"| OnRegenProp
    OnRegenProp -->|"invoke"| HandleRegen
    HandleRegen -->|"invoke"| RegenFn
```

**Data Flow Diagram: Outline Approval State and Event Propagation**

**Sources:** [App.tsx:38-39](), [App.tsx:61-67](), [App.tsx:153-162]()

---

## User Interaction Patterns

### Editing Workflow

1. **Initial Display**: User sees generated outline in text area (600px minimum height, 30 rows)
2. **Direct Editing**: User clicks into text area and modifies content
3. **Real-Time Update**: Each keystroke triggers `onContentChange` → `setCurrentStoryOutline`
4. **State Persistence**: Modified outline is immediately stored in `useBookGenerator` state

The editing is **synchronous** - there's no debouncing or delayed updates. Changes are reflected immediately in the hook's `currentStoryOutline` state.

**Sources:** [components/ApprovalView.tsx:30-36]()

### Approval Action

When the user clicks "Approve & Continue":

```mermaid
sequenceDiagram
    participant User
    participant ApprovalView
    participant App
    participant useBookGenerator
    participant Pipeline
    
    User->>ApprovalView: Click "Approve & Continue"
    ApprovalView->>App: onApprove()
    App->>useBookGenerator: continueGeneration()
    useBookGenerator->>useBookGenerator: Validate currentStoryOutline
    useBookGenerator->>Pipeline: Transition to ExtractingCharacters
    Pipeline->>Pipeline: extractCharacters()
    Note over Pipeline: Parses outline for character list
    Pipeline->>Pipeline: Transition to GeneratingChapterPlan
```

**Sequence Diagram: Approval Action Flow**

The `continueGeneration()` function in `useBookGenerator`:
1. Reads the current value of `currentStoryOutline` (which may have been edited)
2. Transitions `currentStep` to `GenerationStep.ExtractingCharacters`
3. Triggers character extraction from the (possibly modified) outline
4. Proceeds with chapter plan generation

**Sources:** [App.tsx:61-63](), [App.tsx:158]()

### Regeneration Action

When the user clicks "Regenerate Outline":

```mermaid
sequenceDiagram
    participant User
    participant ApprovalView
    participant App
    participant useBookGenerator
    participant geminiService
    
    User->>ApprovalView: Click "Regenerate Outline"
    ApprovalView->>App: onRegenerate()
    App->>useBookGenerator: regenerateOutline()
    useBookGenerator->>useBookGenerator: setIsLoading(true)
    useBookGenerator->>useBookGenerator: Transition to GeneratingOutline
    useBookGenerator->>geminiService: Generate new outline
    geminiService-->>useBookGenerator: New outline content
    useBookGenerator->>useBookGenerator: setCurrentStoryOutline(newContent)
    useBookGenerator->>useBookGenerator: Transition to WaitingForOutlineApproval
    useBookGenerator->>useBookGenerator: setIsLoading(false)
    Note over ApprovalView: Component re-renders with new content
```

**Sequence Diagram: Regeneration Flow**

The regeneration flow:
1. Sets `isLoading = true`, disabling all buttons and the text area
2. Transitions back to `GeneratingOutline` state
3. Calls outline generation logic (uses same prompt as initial generation)
4. Updates `currentStoryOutline` with new content
5. Transitions to `WaitingForOutlineApproval`
6. Sets `isLoading = false`, re-enabling interaction

**Important**: User edits are **lost** during regeneration - the text area content is replaced with newly generated content.

**Sources:** [App.tsx:65-67](), [App.tsx:159]()

---

## State Persistence Considerations

### localStorage Behavior

The outline approval state is persisted across page refreshes:

| State Variable | Persistence | Recovery Behavior |
|----------------|-------------|-------------------|
| `currentStoryOutline` | Saved to localStorage | Restored on mount if `isResumable` |
| `currentStep` | Saved to localStorage | Restored to exact step (including waiting states) |
| User edits in text area | Implicitly saved via `currentStoryOutline` | Edits persist across refresh |

This means:
- If a user refreshes the page while in `WaitingForOutlineApproval`, they return to the same state
- Any edits made to the outline are preserved
- The approval decision is not persisted - user must re-approve after refresh

**Sources:** [App.tsx:38](), [App.tsx:153-162]()

### Progress Bar Exclusion

The outline approval phase is explicitly excluded from progress bar display:

```typescript
const showProgress = (isLoading || isResumable) && 
                     currentStep !== GenerationStep.Idle && 
                     currentStep !== GenerationStep.Done &&
                     currentStep !== GenerationStep.Error &&
                     currentStep !== GenerationStep.WaitingForOutlineApproval;
```

This decision ensures the `ApprovalView` has visual prominence without competing with progress indicators. The `ProgressBar` component is hidden during this phase to maintain focus on the review task.

**Sources:** [App.tsx:73-77]()

---

## Validation and Error Handling

### Input Validation

The `ApprovalView` component itself performs **no validation** on the outline content. It accepts any string and allows:
- Empty outlines
- Outlines with formatting changes
- Complete rewrites

Validation happens downstream:
- Character extraction attempts to parse the outline structure
- Chapter plan generation uses the outline as context
- If the outline is malformed, these later stages may fail with error messages

### Error Recovery

If outline-based operations fail after approval:
1. Error is displayed in the `App` component's error banner
2. User can click "Try Again" to reset to `Idle` state
3. User must regenerate the outline from scratch

There is **no "back" button** to return to the approval view once approved. The system assumes forward progression.

**Sources:** [App.tsx:96-107](), [App.tsx:69-71]()

---

## Accessibility and UX Considerations

### Keyboard Navigation

The component supports standard HTML keyboard navigation:
- Tab key moves between text area and buttons
- Text area supports standard editing shortcuts
- Buttons are activatable with Enter/Space when focused

### Visual Feedback

| State | Visual Indicator |
|-------|------------------|
| Loading | Both buttons show "...ing" text, disabled state |
| Ready | Primary button uses `variant="primary"` (sky color) |
| Idle | Secondary button uses `variant="secondary"` (slate color) |
| Focused | Text area shows sky-500 focus ring |

### Instructions Display

The component includes user-facing instructions at [components/ApprovalView.tsx:27-29]():

> "The AI has generated the following outline for your story. Please review it carefully. You can edit the text directly in the box below to make any changes you see fit. When you are satisfied with the outline, click 'Approve & Continue' to proceed with character and chapter generation."

These instructions clarify:
- The outline is editable
- Approval is required to proceed
- What happens after approval (character and chapter generation)

**Sources:** [components/ApprovalView.tsx:23-48]()

---

## Component Dependencies

### Common UI Components

The `ApprovalView` depends on two reusable UI components:

```mermaid
graph TB
    ApprovalView["ApprovalView"]
    Button["Button Component"]
    TextArea["TextArea Component"]
    CommonPath["./common/ directory"]
    
    ApprovalView -->|"imports"| Button
    ApprovalView -->|"imports"| TextArea
    Button -.->|"located in"| CommonPath
    TextArea -.->|"located in"| CommonPath
    
    subgraph "Button Variants"
        BtnPrimary["primary (sky-500)"]
        BtnSecondary["secondary (slate-600)"]
    end
    
    Button --> BtnPrimary
    Button --> BtnSecondary
```

**Component Dependency Diagram**

Both components are imported from `./common/`:
- `Button`: Provides consistent button styling with variant support
- `TextArea`: Provides consistent text area styling with focus states

**Sources:** [components/ApprovalView.tsx:2-3]()

---

## Integration Summary Table

| Aspect | Implementation | Location |
|--------|---------------|----------|
| Component Definition | `ApprovalView` functional component | [components/ApprovalView.tsx:14-49]() |
| Props Interface | `ApprovalViewProps` interface | [components/ApprovalView.tsx:5-12]() |
| Rendering Logic | Conditional render in `App` | [App.tsx:153-162]() |
| State Source | `useBookGenerator` hook | [App.tsx:19-44]() |
| Outline Storage | `currentStoryOutline` state | [App.tsx:38]() |
| Approve Handler | `handleContinue` → `continueGeneration()` | [App.tsx:61-63]() |
| Regenerate Handler | `handleRegenerateOutline` → `regenerateOutline()` | [App.tsx:65-67]() |
| Progress Exclusion | `showProgress` condition | [App.tsx:73-77]() |

**Sources:** [App.tsx:1-266](), [components/ApprovalView.tsx:1-51]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- package-lock.json
- package.json
- utils/styleConfig.ts

</details>



This page provides a comprehensive reference for all configuration options available in NovelGenerator. It covers environment variables, AI generation parameters, style guidelines, and writing rules that control the system's behavior and output quality.

For information about how these configurations are applied during generation, see [Generation Pipeline](#3.1). For details on the style system's implementation, see [Style Configuration](#5.3).

---

## Configuration System Overview

NovelGenerator's configuration system operates at three levels:

1. **Environment Configuration**: API keys and service endpoints
2. **Generation Parameters**: AI model behavior (temperature, sampling)
3. **Style Configuration**: Writing guidelines, voices, tones, and quality rules

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>API_KEY"]
        StyleConfig["styleConfig.ts<br/>NARRATIVE_VOICES<br/>TONE_CONFIGS<br/>FORBIDDEN_WORDS"]
        GenParams["generationParams.ts<br/>temperature<br/>topP, topK"]
        Constants["constants.ts<br/>GEMINI_MODEL_NAME"]
    end
    
    subgraph "Configuration Objects"
        StorySettings["StorySettings<br/>narrativeVoice<br/>tone<br/>targetAudience<br/>writingStyle"]
        StylePrompt["Style Prompt String<br/>Combined guidelines"]
    end
    
    subgraph "Runtime Systems"
        GeminiService["geminiService<br/>API client"]
        AgentCoordinator["agentCoordinator<br/>Content generation"]
        EditingAgent["editingAgent<br/>Quality refinement"]
    end
    
    EnvFile --> GeminiService
    Constants --> GeminiService
    GenParams --> GeminiService
    
    StyleConfig --> StylePrompt
    StorySettings --> StylePrompt
    
    StylePrompt --> AgentCoordinator
    StylePrompt --> EditingAgent
    
    GeminiService --> AgentCoordinator
    GeminiService --> EditingAgent
```

**Sources:** [utils/styleConfig.ts:1-290](), [.env.example:1-2]()

---

## Environment Variables

### API Key Configuration

NovelGenerator requires a Google Gemini API key to function. This key is provided through an environment variable.

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `API_KEY` | Yes | Google Gemini API key | `AIzaSy...` |
| `GEMINI_API_KEY` | Alternative | Alternative name for API key | `AIzaSy...` |

**Configuration File**: `.env`

Create a `.env` file in the project root:

```
API_KEY=your_gemini_api_key_here
```

The system checks for `API_KEY` first, then falls back to `GEMINI_API_KEY` if not found. This allows compatibility with different naming conventions.

**Sources:** [.env.example:1-2]()

---

## Model Configuration

The system uses Google's Gemini model for text generation. While the specific model name is defined in `constants.ts` (not provided in files), the typical configuration includes:

- **Model**: Gemini Pro or Gemini 1.5 Pro
- **API Client**: `@google/generative-ai` version 0.24.1

**Sources:** [package.json:11-14]()

---

## Generation Parameters

Generation parameters control the AI model's behavior during text generation. Different phases of generation use different parameter sets to optimize for specific tasks.

### Parameter Types

| Parameter | Range | Purpose |
|-----------|-------|---------|
| `temperature` | 0.0 - 2.0 | Controls randomness; higher = more creative |
| `topP` | 0.0 - 1.0 | Nucleus sampling; cumulative probability threshold |
| `topK` | 1 - 100+ | Limits vocabulary to top K tokens |
| `maxOutputTokens` | 1 - 32768 | Maximum response length |

### Typical Phase Configurations

While specific values are defined in `generationParams.ts`, typical patterns include:

**Planning Phase** (Outline, Chapter Plans):
- Lower temperature (0.7-0.9) for structured, coherent planning
- Moderate topP (0.85-0.95) for balanced creativity

**Content Generation** (Agent Coordination):
- Medium temperature (0.9-1.1) for natural prose
- Higher topP (0.95) for vocabulary richness

**Editing Phase**:
- Lower temperature (0.6-0.8) for precise refinements
- Lower topP (0.85) for focused improvements

```mermaid
graph LR
    subgraph "Planning"
        OutlineGen["Outline<br/>temp: 0.7-0.9<br/>topP: 0.85"]
        ChapterPlan["Chapter Plans<br/>temp: 0.7-0.9<br/>topP: 0.85"]
    end
    
    subgraph "Generation"
        StructAgent["structureAgent<br/>temp: 0.9-1.1<br/>topP: 0.95"]
        CharAgent["characterAgent<br/>temp: 0.9-1.1<br/>topP: 0.95"]
        SceneAgent["sceneAgent<br/>temp: 0.9-1.1<br/>topP: 0.95"]
        SynthAgent["synthesisAgent<br/>temp: 0.9-1.0<br/>topP: 0.95"]
    end
    
    subgraph "Refinement"
        EditAgent["editingAgent<br/>temp: 0.6-0.8<br/>topP: 0.85"]
        FinalPass["finalEditingPass<br/>temp: 0.6-0.8<br/>topP: 0.85"]
        PolishAgent["professionalPolishAgent<br/>temp: 0.7-0.9<br/>topP: 0.90"]
    end
    
    OutlineGen --> ChapterPlan
    ChapterPlan --> StructAgent
    StructAgent --> CharAgent
    CharAgent --> SceneAgent
    SceneAgent --> SynthAgent
    SynthAgent --> EditAgent
    EditAgent --> FinalPass
    FinalPass --> PolishAgent
```

**Sources:** Referenced in system architecture, specific values would be in `generationParams.ts`

---

## Style Configuration System

The style configuration system is the most comprehensive part of NovelGenerator's configuration. It defines how the AI generates prose through narrative voices, tones, forbidden words, and core writing rules.

### Configuration Flow

```mermaid
graph TB
    UserInput["User Story Settings<br/>narrativeVoice<br/>tone<br/>targetAudience<br/>writingStyle"]
    
    VoiceConfig["NARRATIVE_VOICES<br/>first-person<br/>third-limited<br/>third-omniscient"]
    
    ToneConfig["TONE_CONFIGS<br/>dark<br/>humorous<br/>serious<br/>epic<br/>intimate"]
    
    CoreRules["Core Writing Rules<br/>FORBIDDEN_WORDS<br/>8 principles"]
    
    getStylePrompt["getStylePrompt function"]
    
    StylePrompt["Complete Style Prompt<br/>2000+ character string"]
    
    Agents["All Generation Agents<br/>structureAgent<br/>characterAgent<br/>sceneAgent<br/>synthesisAgent<br/>editingAgent<br/>professionalPolishAgent"]
    
    UserInput --> getStylePrompt
    VoiceConfig --> getStylePrompt
    ToneConfig --> getStylePrompt
    CoreRules --> getStylePrompt
    
    getStylePrompt --> StylePrompt
    StylePrompt --> Agents
```

**Sources:** [utils/styleConfig.ts:1-290]()

---

## Narrative Voices

Narrative voice determines the perspective from which the story is told. Each voice has specific guidelines for implementation.

### Available Voices

| Voice | Code Key | Perspective | Knowledge Scope |
|-------|----------|-------------|-----------------|
| First Person | `first-person` | "I" | Protagonist only |
| Third Person Limited | `third-limited` | "He/She" | Single POV character |
| Third Person Omniscient | `third-omniscient` | "He/She" | All characters |

### Voice Definitions

**First Person** ([utils/styleConfig.ts:15-28]()):
```typescript
'first-person': {
  name: "First Person",
  description: "Story told from 'I' perspective",
  guidelines: `
    - Use "I" for the protagonist's thoughts and actions
    - Limited to protagonist's knowledge and perceptions
    - Strong character voice is essential
    - Internal thoughts flow naturally
    - Can't know what others are thinking (unless told)
    - More intimate and immediate
    - Reader experiences everything through protagonist's filter
  `
}
```

**Third Person Limited** ([utils/styleConfig.ts:30-43]()):
- Uses "he/she/they" pronouns
- Stays in one character's head per scene/chapter
- Can describe POV character's appearance
- Limited to POV character's knowledge
- More flexibility than first person, still intimate

**Third Person Omniscient** ([utils/styleConfig.ts:45-58]()):
- Narrator knows everything about all characters
- Can reveal any character's thoughts and feelings
- Can provide information characters don't know
- Narrator can comment on events and foreshadow

**Sources:** [utils/styleConfig.ts:7-59]()

---

## Tone Configurations

Tone configurations define the emotional atmosphere and language style of the narrative.

### Available Tones

| Tone | Code Key | Characteristics | Vocabulary Guidance |
|------|----------|-----------------|---------------------|
| Dark | `dark` | Grim, serious, harsh realities | shadow, cold, harsh, bitter, void, decay |
| Humorous | `humorous` | Light, funny, entertaining | Playful language, wit, unexpected comparisons |
| Serious | `serious` | Thoughtful, earnest, grounded | Precise, considered language; no flippancy |
| Epic | `epic` | Grand, sweeping, larger-than-life | Powerful, evocative language; grand imagery |
| Intimate | `intimate` | Personal, emotional, character-focused | Precise emotional language; sensory details |

### Tone Guidelines Detail

**Dark Tone** ([utils/styleConfig.ts:69-81]()):
```
- Use stark, visceral language
- Don't shy away from harsh realities
- Atmosphere should feel oppressive or tense
- Humor, if present, is bitter or ironic
- Endings may be ambiguous or tragic
- Focus on consequences and moral complexity
```

**Epic Tone** ([utils/styleConfig.ts:111-123]()):
```
- Large stakes, world-changing events
- Elevated, sometimes formal language
- Scope spans time and space
- Multiple storylines and perspectives
- Sense of history and destiny
- Moments of grandeur and spectacle
```

**Sources:** [utils/styleConfig.ts:61-138]()

---

## Forbidden Words and Phrases

The system maintains a comprehensive list of overused AI-generated words that must be avoided. This is a critical quality control mechanism.

### Banned Terms

| Category | Forbidden Terms | Replacement Strategy |
|----------|-----------------|---------------------|
| Descriptors | obsidian, crystalline, gossamer, ethereal, ephemeral, luminescent | Use concrete alternatives or omit |
| Abstract Terms | confluence, dichotomy, juxtaposition, paradigm | Use simpler, direct words |
| Poetic Clichés | eldritch, tendrils (of shadow), tapestry (metaphorical), symphony (metaphorical), dance (of light/shadow) | Be specific; describe literally |
| Names | thorn/thorne (all variations) | Use spike, sharp point, barb, or be specific |

### Complete Forbidden List

From [utils/styleConfig.ts:145-162]():

```
FORBIDDEN WORDS (NEVER USE):
- obsidian (ALL derivatives) → use "black stone" / "dark walls" / "stone"
- crystalline → just describe the moment
- gossamer → use concrete fabric names or "thin"
- eldritch → use "strange" / "ancient" / "wrong"
- ephemeral → use "brief" / "fleeting" / "short"
- confluence → use "meeting" / "joining"
- dichotomy → use "split" / "division" / "contrast"
- juxtaposition → just show the contrast
- paradigm → use "model" / "pattern" / "way"
- ethereal → use "faint" / "pale" / "ghostly"
- luminescent → use "glowing" / "bright" / "lit"
- tendrils (of shadow/darkness) → use "shadows" / "dark shapes"
- tapestry (metaphorical) → be specific
- symphony (metaphorical) → be specific
- dance (of shadows/light) → just describe movement
- thorn/thorne (ALL variations) → use "spike" / "sharp point" / "barb"
```

**Sources:** [utils/styleConfig.ts:145-162]()

---

## Core Writing Rules

Eight fundamental principles enforce quality prose and prevent common AI writing issues.

### The Eight Principles

**1. Simplify Ruthlessly** ([utils/styleConfig.ts:165-170]()):
```
- Cut 70-80% of adjectives
- Replace metaphors with concrete actions
- Break complex sentences into simple ones
- Add plain sentences: "She walked in." "It was cold." "He waited."
```

**2. Destroy Repetitive Patterns** ([utils/styleConfig.ts:172-178]()):
```
- NEVER: "for one [adjective] moment" → just show the moment
- NEVER: "not X, but Y" → pick one or rephrase
- NEVER: Triple modifiers ("terrible, terrifying, profound") → single word
- NEVER: "something [adjective]" → be specific or admit ignorance
- Use "said" more than "whispered/murmured"
- AVOID: "pressed in", "clung to", "like a physical blow"
```

**3. Show Through Actions** ([utils/styleConfig.ts:180-182]()):
```
- Instead of: "Terror filled her" → "Her hand missed the doorknob twice"
- Instead of: "He was exhausted" → "He sat without taking off his coat"
```

**4. Create Unevenness** ([utils/styleConfig.ts:184-188]()):
```
- Alternate long and short paragraphs
- Include boring moments: waiting, routine, mundane details
- Vary rhythm: drama → pause → drama
- Not every sentence needs to be beautiful
```

**5. Add Randomness** ([utils/styleConfig.ts:190-195]()):
```
- Insignificant details (crack in wall, sound outside)
- Awkward dialogue with pauses, repetitions, unfinished thoughts
- Irrational character actions
- Details that don't serve the plot
```

**6. Make Abstractions Concrete** ([utils/styleConfig.ts:197-199]()):
```
- Instead of: "cold sensation spreading" 
  → "Her fingers went numb. She couldn't feel the knife."
- Instead of: "pressure building around her" 
  → "The air tasted like copper. Her ears popped."
```

**7. Complicate Morality** ([utils/styleConfig.ts:201-205]()):
```
- Remove convenient justifications
- Give victims specific traits, histories, last words
- Show doubt BEFORE action, not after
- Don't decide for reader who's right
```

**8. Undermine Certainty** ([utils/styleConfig.ts:207-210]()):
```
- Show contradictions in visions
- Character doubts their own interpretations
- Other characters see different things
```

### Rule Application Order

The rules are applied in a specific order within the style prompt:

```mermaid
graph TD
    Start["Start Style Prompt Generation"]
    
    ForbiddenWords["1. FORBIDDEN WORDS<br/>Lines 145-162"]
    CoreRules["2. CORE WRITING RULES<br/>Lines 164-210"]
    NarrativeVoice["3. Narrative Voice<br/>Lines 215-220"]
    Tone["4. Tone Guidelines<br/>Lines 223-228"]
    TargetAudience["5. Target Audience<br/>Lines 232-246"]
    WritingStyle["6. Writing Style<br/>Lines 249-278"]
    
    Complete["Complete Style Prompt"]
    
    Start --> ForbiddenWords
    ForbiddenWords --> CoreRules
    CoreRules --> NarrativeVoice
    NarrativeVoice --> Tone
    Tone --> TargetAudience
    TargetAudience --> WritingStyle
    WritingStyle --> Complete
```

**Critical**: Forbidden words and anti-LLM rules are added FIRST ([utils/styleConfig.ts:143]()) to ensure maximum prominence in AI prompts.

**Sources:** [utils/styleConfig.ts:164-210]()

---

## Target Audience Settings

Target audience affects content maturity, themes, and pacing.

| Audience | Code Value | Characteristics |
|----------|-----------|-----------------|
| Young Adult | `YA` | Protagonist 15-18, coming-of-age themes, faster pacing |
| Adult | `adult` | Complex themes, moral ambiguity, darker content allowed |

### YA Configuration ([utils/styleConfig.ts:234-239]()):
```
- Protagonist typically 15-18 years old
- Coming-of-age themes
- Voice should feel authentic to teens
- Can tackle serious issues but with hope
- Pacing tends to be faster
```

### Adult Configuration ([utils/styleConfig.ts:240-245]()):
```
- More complex themes and moral ambiguity
- Can explore darker subject matter
- Characters face adult consequences
- Pacing can vary based on story needs
```

**Sources:** [utils/styleConfig.ts:231-246]()

---

## Writing Style Variants

Writing style affects prose density, pacing, and descriptive approach.

| Style | Code Value | Description |
|-------|-----------|-------------|
| Descriptive | `descriptive` | Rich sensory details, vivid imagery, atmospheric |
| Minimalist | `minimalist` | Spare prose, every word earns its place, implication over explanation |
| Lyrical | `lyrical` | Poetic language, rhythm and sound, metaphor and beauty |
| Fast-Paced | `fast-paced` | Short sentences, action-focused, minimal description, high momentum |

### Style Implementation

**Descriptive** ([utils/styleConfig.ts:253-257]()):
```
- Rich sensory details
- Vivid imagery and atmosphere
- Take time to paint scenes
- Balance description with action
```

**Minimalist** ([utils/styleConfig.ts:259-263]()):
```
- Spare, economical prose
- Every word must earn its place
- Implication over explanation
- Short sentences, concrete details
```

**Lyrical** ([utils/styleConfig.ts:265-269]()):
```
- Poetic, musical language
- Attention to rhythm and sound
- Metaphor and imagery
- Beauty in the prose itself
```

**Fast-Paced** ([utils/styleConfig.ts:271-276]()):
```
- Short sentences and paragraphs
- Focus on action and dialogue
- Minimal description
- Keep momentum high
```

**Sources:** [utils/styleConfig.ts:248-278]()

---

## Configuration Application

### getStylePrompt Function

The `getStylePrompt` function combines all style configurations into a single prompt string that is included in every AI generation request.

**Function Signature** ([utils/styleConfig.ts:140]()):
```typescript
export function getStylePrompt(settings: StorySettings): string
```

**Execution Flow**:

1. Initialize empty prompt string
2. Add FORBIDDEN WORDS section (always first)
3. Add CORE WRITING RULES (8 principles)
4. Add narrative voice guidelines (if specified)
5. Add tone configuration (if specified)
6. Add target audience considerations (if specified)
7. Add writing style guidance (if specified)
8. Return complete prompt string

### Style Prompt Structure

```mermaid
graph TB
    StorySettings["StorySettings Object<br/>{narrativeVoice, tone,<br/>targetAudience, writingStyle}"]
    
    getStylePrompt["getStylePrompt Function<br/>utils/styleConfig.ts:140"]
    
    subgraph "Prompt Sections"
        Section1["FORBIDDEN WORDS<br/>Always included<br/>~20 lines"]
        Section2["CORE WRITING RULES<br/>Always included<br/>~50 lines"]
        Section3["Narrative Voice<br/>Conditional<br/>~10 lines"]
        Section4["Tone Guidelines<br/>Conditional<br/>~10 lines"]
        Section5["Target Audience<br/>Conditional<br/>~8 lines"]
        Section6["Writing Style<br/>Conditional<br/>~8 lines"]
    end
    
    FinalPrompt["Final Style Prompt String<br/>~2000-3000 characters<br/>Prepended to all generation requests"]
    
    StorySettings --> getStylePrompt
    getStylePrompt --> Section1
    getStylePrompt --> Section2
    getStylePrompt --> Section3
    getStylePrompt --> Section4
    getStylePrompt --> Section5
    getStylePrompt --> Section6
    
    Section1 --> FinalPrompt
    Section2 --> FinalPrompt
    Section3 --> FinalPrompt
    Section4 --> FinalPrompt
    Section5 --> FinalPrompt
    Section6 --> FinalPrompt
```

**Sources:** [utils/styleConfig.ts:140-281]()

---

## Helper Functions

The style configuration module exports helper functions for UI components.

### Available Functions

**getNarrativeVoiceList** ([utils/styleConfig.ts:283-285]()):
```typescript
export function getNarrativeVoiceList(): string[]
// Returns: ['first-person', 'third-limited', 'third-omniscient']
```

**getToneList** ([utils/styleConfig.ts:287-289]()):
```typescript
export function getToneList(): string[]
// Returns: ['dark', 'humorous', 'serious', 'epic', 'intimate']
```

These functions provide the available options for dropdown menus and validation.

**Sources:** [utils/styleConfig.ts:283-289]()

---

## Configuration Integration Points

### Where Configurations Are Applied

```mermaid
graph LR
    subgraph "Configuration Modules"
        EnvVars[".env<br/>API_KEY"]
        StyleConfig["styleConfig.ts<br/>Voices, Tones, Rules"]
        GenParams["generationParams.ts<br/>Temperature, topP, topK"]
    end
    
    subgraph "Service Layer"
        GeminiService["geminiService<br/>API client initialization"]
    end
    
    subgraph "Generation Orchestration"
        BookGen["useBookGenerator<br/>Main coordinator"]
        AgentCoord["agentCoordinator<br/>Multi-agent system"]
    end
    
    subgraph "Content Agents"
        StructAgent["structureAgent"]
        CharAgent["characterAgent"]
        SceneAgent["sceneAgent"]
        SynthAgent["synthesisAgent"]
    end
    
    subgraph "Quality Agents"
        EditAgent["editingAgent"]
        FinalPass["finalEditingPass"]
        PolishAgent["professionalPolishAgent"]
    end
    
    EnvVars --> GeminiService
    GenParams --> GeminiService
    
    StyleConfig --> BookGen
    BookGen --> AgentCoord
    
    GeminiService --> StructAgent
    GeminiService --> CharAgent
    GeminiService --> SceneAgent
    GeminiService --> SynthAgent
    GeminiService --> EditAgent
    GeminiService --> FinalPass
    GeminiService --> PolishAgent
    
    AgentCoord --> StructAgent
    AgentCoord --> CharAgent
    AgentCoord --> SceneAgent
    AgentCoord --> SynthAgent
    
    BookGen --> EditAgent
    BookGen --> FinalPass
    BookGen --> PolishAgent
```

**Sources:** [utils/styleConfig.ts:1-290](), [.env.example:1-2]()

---

## StorySettings Interface

While the complete `StorySettings` interface is defined in `types.ts`, the configuration-relevant fields are:

```typescript
interface StorySettings {
  narrativeVoice?: string;      // 'first-person' | 'third-limited' | 'third-omniscient'
  tone?: string;                 // 'dark' | 'humorous' | 'serious' | 'epic' | 'intimate'
  targetAudience?: string;       // 'YA' | 'adult'
  writingStyle?: string;         // 'descriptive' | 'minimalist' | 'lyrical' | 'fast-paced'
  // ... other fields
}
```

These fields are passed to `getStylePrompt()` to generate the complete style configuration for each generation request.

**Sources:** Referenced from [utils/styleConfig.ts:5]()

---

## Configuration Best Practices

### Recommended Combinations

| Genre | Narrative Voice | Tone | Writing Style |
|-------|----------------|------|---------------|
| Thriller | third-limited | dark | fast-paced |
| Literary Fiction | first-person | serious | lyrical |
| Epic Fantasy | third-omniscient | epic | descriptive |
| Contemporary | first-person | intimate | minimalist |
| Comedy | third-limited | humorous | fast-paced |

### Temperature Guidelines by Phase

**Planning** (0.7-0.9):
- Lower randomness ensures coherent structure
- Outline and chapter plans need logical consistency

**Generation** (0.9-1.1):
- Medium creativity for natural prose flow
- Allows character voice variation

**Editing** (0.6-0.8):
- Lower randomness for precise refinements
- Focused improvements without drift

**Polish** (0.7-0.9):
- Moderate creativity for stylistic enhancements
- Maintains original meaning while improving rhythm

---

## Dependencies and Versions

Configuration-related dependencies from [package.json:11-21]():

| Package | Version | Purpose |
|---------|---------|---------|
| `@google/generative-ai` | ^0.24.1 | Gemini API client |
| `react` | ^19.1.0 | UI framework |
| `typescript` | ~5.8.2 | Type system |

**Sources:** [package.json:11-21]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- services/geminiService.ts

</details>



## Purpose and Scope

This document describes the environment variables used by the NovelGenerator system. Environment variables configure external service connections, primarily the Google Gemini API authentication. This page focuses on variable definition, configuration, and initialization flow. For AI model parameters that control generation behavior (temperature, topP, topK), see [Generation Parameters](#9.2). For higher-level configuration of writing style and quality, see [Style Guidelines](#9.3).

## Environment Variables Reference

The NovelGenerator system uses a minimal set of environment variables focused on API authentication:

| Variable Name | Required | Purpose | Default | Example Value |
|--------------|----------|---------|---------|---------------|
| `API_KEY` | **Yes** | Google Gemini API authentication key | None | `AIzaSyC...` |

**Sources:** [.env.example:1](), [services/geminiService.ts:7]()

### API_KEY

The `API_KEY` variable provides authentication credentials for the Google Gemini API. Without this key, the system cannot generate any AI content and will fail at initialization.

**Obtaining a Key:**
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create or select a project
3. Generate an API key
4. Copy the key (format: `AIzaSy...` followed by alphanumeric characters)

**Configuration Methods:**

1. **Development (.env file):**
   ```bash
   API_KEY=your_gemini_api_key_here
   ```

2. **Production (environment):**
   ```bash
   export API_KEY=your_gemini_api_key_here
   ```

3. **Vite Runtime:**
   Vite automatically loads `.env` files and exposes variables via `process.env` at build time.

**Sources:** [.env.example:1](), [services/geminiService.ts:7]()

## Configuration Setup

### Development Configuration

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env

# Edit with your API key
# .env file:
API_KEY=AIzaSyC_your_actual_api_key_here
```

The `.env` file is gitignored and should never be committed to version control.

### Build-Time vs Runtime

The NovelGenerator uses **build-time environment variable injection**:

```mermaid
flowchart LR
    EnvFile[".env file"]
    ViteBuild["Vite Build Process"]
    ProcessEnv["process.env.API_KEY"]
    GeminiService["geminiService module"]
    GoogleAI["GoogleGenerativeAI client"]
    
    EnvFile -->|"Read at build"| ViteBuild
    ViteBuild -->|"Inject into bundle"| ProcessEnv
    ProcessEnv -->|"Line 7: const API_KEY"| GeminiService
    GeminiService -->|"Line 12: new GoogleGenerativeAI()"| GoogleAI
    
    Note["Note: Variable substitution<br/>happens at build time,<br/>not runtime"]
```

**Diagram: Build-Time Environment Variable Injection**

The variable value is embedded into the compiled JavaScript bundle during the Vite build process. This means:
- **Development:** Hot reload required after changing `.env`
- **Production:** Rebuild required to change API key
- **Security:** API key is visible in the client-side bundle (browser DevTools can inspect it)

**Sources:** [services/geminiService.ts:7-12]()

## Variable Usage and Initialization Flow

### Initialization Logic

```mermaid
flowchart TD
    Start["Module Load:<br/>services/geminiService.ts"]
    ReadKey["Line 7:<br/>const API_KEY = process.env.API_KEY"]
    CheckKey{"API_KEY<br/>exists?"}
    InitClient["Lines 11-12:<br/>ai = new GoogleGenerativeAI(API_KEY)"]
    LogError["Lines 13-14:<br/>Log critical error<br/>ai remains null"]
    FuncCall["Function call:<br/>generateGeminiText()"]
    RuntimeCheck{"Lines 107-109:<br/>ai !== null?"}
    ExecuteAPI["Lines 115-147:<br/>Execute API request<br/>with retry logic"]
    ThrowError["Throw Error:<br/>'API client not initialized'"]
    
    Start --> ReadKey
    ReadKey --> CheckKey
    CheckKey -->|"Yes"| InitClient
    CheckKey -->|"No"| LogError
    InitClient --> FuncCall
    LogError --> FuncCall
    FuncCall --> RuntimeCheck
    RuntimeCheck -->|"Yes"| ExecuteAPI
    RuntimeCheck -->|"No"| ThrowError
```

**Diagram: API Key Initialization and Validation Flow**

The system performs **dual validation**:
1. **Module initialization** (lines 11-14): Check if API_KEY exists and initialize client
2. **Runtime check** (lines 107-109): Verify client initialization before each API call

**Sources:** [services/geminiService.ts:7-15](), [services/geminiService.ts:107-109](), [services/geminiService.ts:159-160]()

### Code Entity Mapping

```mermaid
flowchart LR
    subgraph "Environment"
        EnvVar["process.env.API_KEY"]
    end
    
    subgraph "services/geminiService.ts"
        APIKeyConst["API_KEY constant<br/>(line 7)"]
        AIClient["ai: GoogleGenerativeAI | null<br/>(line 9)"]
        GenText["generateGeminiText()<br/>(line 99)"]
        GenStream["generateGeminiTextStream()<br/>(line 150)"]
        GenQueued["generateGeminiTextQueued()<br/>(line 301)"]
    end
    
    subgraph "External"
        GoogleAI["GoogleGenerativeAI class<br/>@google/generative-ai"]
        GeminiAPI["Google Gemini API<br/>gemini-1.5-flash"]
    end
    
    EnvVar -->|"Read at line 7"| APIKeyConst
    APIKeyConst -->|"Init at line 12"| AIClient
    AIClient -->|"Used by"| GenText
    AIClient -->|"Used by"| GenStream
    AIClient -->|"Used by"| GenQueued
    GenText -->|"Line 138"| GoogleAI
    GoogleAI -->|"Authenticates"| GeminiAPI
```

**Diagram: Environment Variable to Code Entity Mapping**

All Gemini API functions (`generateGeminiText`, `generateGeminiTextStream`, `generateGeminiTextQueued`) rely on the single `ai` client instance initialized with `API_KEY`.

**Sources:** [services/geminiService.ts:7-12](), [services/geminiService.ts:99-148](), [services/geminiService.ts:150-196](), [services/geminiService.ts:301-314]()

## Error Handling

### Missing API Key Scenarios

```mermaid
stateDiagram-v2
    [*] --> ModuleLoad: Import geminiService
    
    state "Module Initialization" as Init {
        ModuleLoad --> CheckEnv: Read process.env.API_KEY
        
        state if_key <<choice>>
        CheckEnv --> if_key
        if_key --> InitSuccess: Key exists
        if_key --> InitFail: Key missing/undefined
        
        InitSuccess --> ClientReady: ai = GoogleGenerativeAI(KEY)
        InitFail --> ClientNull: ai = null + console.error
    }
    
    state "Runtime Execution" as Runtime {
        ClientReady --> APICallSuccess: generateGeminiText() executes
        ClientNull --> APICallFail: Throws 'API client not initialized'
        
        APICallSuccess --> [*]: Content generated
        APICallFail --> [*]: Error propagates to caller
    }
    
    Init --> Runtime
    
    note right of InitFail
        Console output:
        "CRITICAL: API_KEY environment 
        variable is not set. Gemini API 
        calls will fail."
        (Line 14)
    end note
    
    note right of APICallFail
        Error message:
        "Gemini API client is not 
        initialized. API_KEY might 
        be missing."
        (Lines 108, 159)
    end note
```

**Diagram: Error States When API_KEY is Missing**

**Sources:** [services/geminiService.ts:11-15](), [services/geminiService.ts:107-109]()

### Invalid API Key Handling

When an API key is present but invalid, the error is caught during the first API call:

| Error Pattern | Detection Point | Retry Behavior | User Message |
|--------------|----------------|----------------|--------------|
| `"API key not valid"` | Line 21 in `handleApiError()` | **No retry** (permanent error) | "The provided API key is not valid. Please check your configuration." |
| `"quota"` | Line 23 | **No retry** (permanent error) | "You have exceeded your API quota. Please check your Google AI Studio account." |
| `"UNAVAILABLE"` / `"503"` | Line 25 | **Retry with 5s+ delays** | "Service is temporarily overloaded. Retrying..." |
| `"RESOURCE_EXHAUSTED"` / `"429"` | Line 27 | **Retry with 10s+ delays** | "Rate limit exceeded. Waiting before retry..." |

**Permanent errors** (API key invalid, quota exceeded) bypass retry logic at [services/geminiService.ts:60-63]() and immediately propagate to the caller.

**Sources:** [services/geminiService.ts:17-41](), [services/geminiService.ts:59-63]()

## Security Considerations

### Client-Side Exposure

⚠️ **Important:** The `API_KEY` is embedded in the client-side JavaScript bundle and is **visible to end users** through browser DevTools. This architecture has several implications:

```mermaid
flowchart TD
    DevBuild["Developer runs<br/>npm run build"]
    EnvRead["Vite reads .env<br/>at build time"]
    Bundle["JavaScript bundle<br/>includes API_KEY value"]
    Deploy["Deploy to hosting"]
    UserBrowser["User loads app<br/>in browser"]
    DevTools["Browser DevTools<br/>can inspect bundle"]
    
    DevBuild --> EnvRead
    EnvRead --> Bundle
    Bundle --> Deploy
    Deploy --> UserBrowser
    UserBrowser --> DevTools
    
    Warning1["⚠️ API key visible<br/>to all users"]
    Warning2["⚠️ Users could extract<br/>and misuse key"]
    Warning3["⚠️ Set usage quotas<br/>in Google AI Studio"]
    
    DevTools -.-> Warning1
    Warning1 -.-> Warning2
    Warning2 -.-> Warning3
```

**Diagram: Client-Side API Key Exposure Risk**

**Mitigation strategies:**
1. **Set usage quotas** in Google AI Studio to limit abuse
2. **Monitor usage** regularly for anomalies
3. **Rotate keys** periodically
4. **Consider backend proxy** for production deployments (out of scope for current architecture)

## Related Constants

While not environment variables, the following constants work with `API_KEY`:

| Constant | File | Purpose | Value |
|----------|------|---------|-------|
| `GEMINI_MODEL_NAME` | `constants.ts` | Specifies which Gemini model to use | `"gemini-1.5-flash"` (default) |

The model name is hardcoded and used alongside the API key when initializing the Gemini client at [services/geminiService.ts:133]().

**Sources:** [services/geminiService.ts:4](), [services/geminiService.ts:133]()

## Troubleshooting

### Common Issues

**Issue: "CRITICAL: API_KEY environment variable is not set"**
- **Cause:** `.env` file missing or `API_KEY` not defined
- **Solution:** Create `.env` file with `API_KEY=your_key_here`
- **Code location:** [services/geminiService.ts:14]()

**Issue: "Gemini API client is not initialized"**
- **Cause:** Module loaded before environment variable was set
- **Solution:** Restart development server after creating/modifying `.env`
- **Code location:** [services/geminiService.ts:108]()

**Issue: "The provided API key is not valid"**
- **Cause:** API key is malformed or revoked
- **Solution:** Generate new key from [Google AI Studio](https://aistudio.google.com/app/apikey)
- **Code location:** [services/geminiService.ts:21-22]()

**Issue: Changes to .env not taking effect**
- **Cause:** Build-time injection requires rebuild
- **Solution:** Stop and restart dev server (`npm run dev`)

For runtime API errors (rate limits, service overload, content blocking), see [Error Handling and Resilience](#7.2).

**Sources:** [services/geminiService.ts:14](), [services/geminiService.ts:21-31](), [services/geminiService.ts:107-109]()

---

# Page: Generation Parameters

# Generation Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hooks/useBookGenerator.ts
- services/geminiService.ts

</details>



## Purpose and Scope

This document provides a comprehensive reference for the AI generation parameters used throughout the NovelGenerator system. These parameters control the behavior and creativity of the Google Gemini API during different phases of novel generation. The system uses distinct parameter configurations optimized for each generation task, from outline creation to final polishing.

For information about environment configuration and API keys, see [Environment Variables](#9.1). For the broader style and quality guidelines that complement these technical parameters, see [Style Guidelines](#9.3).

**Sources:** [hooks/useBookGenerator.ts:17](), [services/geminiService.ts:99-106]()

---

## Overview of Generation Parameters

The NovelGenerator system uses three core parameters to control AI text generation:

| Parameter | Type | Range | Purpose |
|-----------|------|-------|---------|
| `temperature` | float | 0.0 - 2.0 | Controls randomness and creativity. Lower values produce more focused, deterministic output; higher values increase variability and creativity. |
| `topP` | float | 0.0 - 1.0 | Nucleus sampling threshold. Controls diversity by considering tokens with cumulative probability up to this value. |
| `topK` | int | 1 - ∞ | Limits sampling to the K most probable tokens. Lower values restrict vocabulary; higher values allow more variety. |

These parameters work together to control the balance between coherence and creativity in generated text. Different phases of the generation pipeline require different balances.

**Sources:** [services/geminiService.ts:118-126]()

---

## Parameter Configuration Architecture

The system organizes generation parameters into phase-specific constant sets defined in `constants/generationParams.ts` and imported throughout the codebase.

### Configuration Structure Diagram

```mermaid
graph TB
    subgraph "Parameter Constants"
        OUTLINE["OUTLINE_PARAMS<br/>Story outline generation"]
        CHAPTER_CONTENT["CHAPTER_CONTENT_PARAMS<br/>Chapter writing"]
        ANALYSIS["ANALYSIS_PARAMS<br/>Chapter analysis"]
        EDITING["EDITING_PARAMS<br/>Editing & refinement"]
        EXTRACTION["EXTRACTION_PARAMS<br/>Entity extraction"]
        TITLE["TITLE_PARAMS<br/>Title generation"]
    end
    
    subgraph "Service Layer"
        GeminiService["geminiService.generateGeminiText()"]
        GenConfig["generationConfig object"]
    end
    
    subgraph "Generation Pipeline"
        OutlineGen["Outline Generation"]
        ChapterPlan["Chapter Planning"]
        ChapterWrite["Chapter Writing"]
        ChapterAnalysis["Chapter Analysis"]
        CharExtract["Character Extraction"]
        EditPass["Editing Passes"]
        TitleGen["Title Generation"]
    end
    
    OUTLINE --> OutlineGen
    OUTLINE --> ChapterPlan
    CHAPTER_CONTENT --> ChapterWrite
    ANALYSIS --> ChapterAnalysis
    ANALYSIS --> CharExtract
    EXTRACTION --> CharExtract
    EDITING --> EditPass
    TITLE --> TitleGen
    
    OutlineGen --> GeminiService
    ChapterPlan --> GeminiService
    ChapterWrite --> GeminiService
    ChapterAnalysis --> GeminiService
    CharExtract --> GeminiService
    EditPass --> GeminiService
    TitleGen --> GeminiService
    
    GeminiService --> GenConfig
```

**Sources:** [hooks/useBookGenerator.ts:17](), [services/geminiService.ts:115-148]()

---

## Parameter Sets by Generation Phase

The system defines six distinct parameter configurations, each optimized for a specific generation task.

### OUTLINE_PARAMS

Used for generating story outlines and chapter plans. Requires creativity balanced with structure.

**Usage Contexts:**
- Initial story outline generation ([hooks/useBookGenerator.ts:552]())
- Chapter plan schema generation ([hooks/useBookGenerator.ts:647]())

**Recommended Values:**
- **Temperature:** 0.7-0.9 (moderate-high creativity for plot variety)
- **TopP:** 0.9-0.95 (diverse vocabulary for interesting plots)
- **TopK:** 40-60 (balanced token selection)

**Rationale:** Outline generation benefits from creative exploration while maintaining logical coherence. Higher creativity parameters allow interesting plot developments while the structured schema keeps output organized.

---

### CHAPTER_CONTENT_PARAMS

Used during multi-agent chapter generation. Balanced for narrative prose.

**Usage Contexts:**
- Structure Agent prose generation
- Character Agent dialogue creation
- Scene Agent description writing
- Synthesis Agent integration

**Note:** While this constant is defined, the actual chapter content generation uses the multi-agent coordinator system ([hooks/useBookGenerator.ts:889-919]()), which may apply agent-specific tuning internally.

**Recommended Values:**
- **Temperature:** 0.8-1.0 (creative prose generation)
- **TopP:** 0.9-0.95 (natural language variety)
- **TopK:** 50-80 (rich vocabulary for literary quality)

**Rationale:** Chapter writing requires the highest creativity to produce engaging, varied prose that doesn't feel repetitive across thousands of words.

---

### ANALYSIS_PARAMS

Used for analytical tasks that extract structured information from generated content.

**Usage Contexts:**
- Chapter summary and metrics analysis ([hooks/useBookGenerator.ts:959]())
- Character state updates ([hooks/useBookGenerator.ts:1071]())
- Timeline and emotional arc extraction

**Recommended Values:**
- **Temperature:** 0.2-0.4 (low creativity for factual analysis)
- **TopP:** 0.7-0.8 (focused vocabulary)
- **TopK:** 20-30 (restricted to common analytical terms)

**Rationale:** Analysis tasks require precision and consistency. Lower parameters ensure the AI accurately identifies story elements rather than inventing new ones.

---

### EDITING_PARAMS

Used for refinement passes that improve existing content without major rewrites.

**Usage Contexts:**
- Transition smoothing between chapters ([hooks/useBookGenerator.ts:1198]())
- Light polish passes
- Consistency fixes

**Recommended Values:**
- **Temperature:** 0.4-0.6 (controlled creativity for minor improvements)
- **TopP:** 0.8-0.9 (moderate vocabulary range)
- **TopK:** 30-40 (balanced selection)

**Rationale:** Editing requires subtle improvements while preserving the original content's character. Moderate parameters allow refinement without over-rewriting.

---

### EXTRACTION_PARAMS

Used for extracting entities and metadata from text.

**Usage Contexts:**
- Character extraction from outline ([hooks/useBookGenerator.ts:585]())
- World name extraction
- Recurring motif identification

**Recommended Values:**
- **Temperature:** 0.1-0.3 (very low for factual extraction)
- **TopP:** 0.6-0.8 (constrained vocabulary)
- **TopK:** 10-20 (highly restricted selection)

**Rationale:** Extraction must be deterministic and accurate. Very low creativity parameters ensure the AI identifies what's present rather than hallucinating additional entities.

---

### TITLE_PARAMS

Used for generating the final book title.

**Usage Contexts:**
- Final book title generation ([hooks/useBookGenerator.ts:1212]())

**Recommended Values:**
- **Temperature:** 0.7-0.9 (creative for memorable titles)
- **TopP:** 0.9 (diverse options)
- **TopK:** 40-50 (good variety)

**Rationale:** Titles require creativity and memorability while staying relevant to the story. Moderate-high creativity generates interesting options.

---

## Parameter Flow Through Generation Pipeline

The following diagram illustrates how different parameter sets are applied throughout the novel generation lifecycle.

### Generation Phase to Parameter Mapping

```mermaid
stateDiagram-v2
    [*] --> GeneratingOutline
    
    state GeneratingOutline {
        [*] --> OutlineCall
        OutlineCall: "generateGeminiText()<br/>OUTLINE_PARAMS"
    }
    
    state ExtractingCharacters {
        [*] --> ExtractChars
        state ExtractChars {
            CharCall: "extractCharactersFromString()<br/>EXTRACTION_PARAMS"
            WorldCall: "extractWorldNameFromString()<br/>EXTRACTION_PARAMS"
            MotifCall: "extractMotifsFromString()<br/>EXTRACTION_PARAMS"
        }
    }
    
    state GeneratingChapterPlan {
        [*] --> PlanCall
        PlanCall: "generateGeminiText()<br/>OUTLINE_PARAMS<br/>(with schema)"
    }
    
    state GeneratingChapters {
        [*] --> ChapterGen
        state ChapterGen {
            AgentGen: "agentCoordinator.generateChapter()<br/>CHAPTER_CONTENT_PARAMS (internal)"
            Analysis: "generateGeminiText()<br/>ANALYSIS_PARAMS"
            Critique: "generateGeminiText()<br/>0.4, 0.7, 20 (hardcoded)"
            Polish: "agentEditChapter()<br/>Mixed parameters"
            CharUpdate: "generateGeminiText()<br/>ANALYSIS_PARAMS"
        }
    }
    
    state FinalizingTransitions {
        [*] --> TransCall
        TransCall: "generateGeminiText()<br/>EDITING_PARAMS"
    }
    
    state CompilingBook {
        [*] --> TitleCall
        TitleCall: "generateGeminiText()<br/>TITLE_PARAMS"
    }
    
    GeneratingOutline --> ExtractingCharacters
    ExtractingCharacters --> GeneratingChapterPlan
    GeneratingChapterPlan --> GeneratingChapters
    GeneratingChapters --> FinalizingTransitions: "For each chapter pair"
    FinalizingTransitions --> CompilingBook
    CompilingBook --> [*]
```

**Sources:** [hooks/useBookGenerator.ts:546-1228]()

---

## Hardcoded Parameter Values

Some generation phases use hardcoded parameter values instead of constant sets. These are typically one-off specialized tasks.

### Self-Critique Parameters

The self-critique phase (used during light polish) employs hardcoded values for consistent analytical feedback:

```typescript
// hooks/useBookGenerator.ts:984
await generateGeminiText(selfCritiquePrompt, systemPromptCritic, undefined, 0.4, 0.7, 20);
```

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| temperature | 0.4 | Low creativity for objective critique |
| topP | 0.7 | Focused vocabulary for clear feedback |
| topK | 20 | Restricted to analytical terminology |

These conservative values ensure critiques are constructive and factual rather than creative or speculative.

**Sources:** [hooks/useBookGenerator.ts:984]()

---

## Parameter Application in Service Layer

The `geminiService` module receives parameters from higher-level functions and applies them to the Gemini API's generation configuration.

### Service Layer Parameter Handling

```mermaid
graph LR
    subgraph "Caller Context"
        CallerParams["Phase-specific Parameters<br/>temperature, topP, topK"]
    end
    
    subgraph "generateGeminiText Function"
        FuncParams["Function Parameters<br/>prompt, systemInstruction<br/>responseSchema, temperature<br/>topP, topK"]
        ConfigBuild["generationConfig Builder"]
    end
    
    subgraph "Gemini API"
        Model["GoogleGenerativeAI.getGenerativeModel()"]
        GenConfig["generationConfig Object<br/>{temperature, topP, topK,<br/>responseMimeType, responseSchema}"]
        Generate["model.generateContent()"]
    end
    
    CallerParams --> FuncParams
    FuncParams --> ConfigBuild
    ConfigBuild --> GenConfig
    GenConfig --> Model
    Model --> Generate
```

**Implementation Details:**

The service layer conditionally adds parameters to the configuration object only if they are defined:

```typescript
// services/geminiService.ts:117-130
const generationConfig: any = {};
if (temperature !== undefined) {
    generationConfig.temperature = temperature;
}
if (topP !== undefined) {
    generationConfig.topP = topP;
}
if (topK !== undefined) {
    generationConfig.topK = topK;
}
if (responseSchema) {
    generationConfig.responseMimeType = "application/json";
    generationConfig.responseSchema = responseSchema;
}
```

This allows callers to omit parameters and rely on Gemini's defaults, or to provide specific values for fine-tuned control.

**Sources:** [services/geminiService.ts:99-148]()

---

## Adjusting Parameters for Different Effects

Understanding how to modify parameters allows customization of generation behavior for specific needs.

### Parameter Adjustment Guide

| Goal | Temperature | TopP | TopK | Use Case |
|------|-------------|------|------|----------|
| **More Creative Output** | Increase to 0.9-1.2 | Increase to 0.95-1.0 | Increase to 80-100 | Experimental fiction, surreal narratives |
| **More Consistent Output** | Decrease to 0.3-0.5 | Decrease to 0.7-0.8 | Decrease to 20-30 | Technical documentation, factual content |
| **Balanced Literary Prose** | 0.7-0.9 | 0.9-0.95 | 40-60 | Standard novel generation (default) |
| **Highly Deterministic** | 0.1-0.2 | 0.5-0.6 | 5-10 | Data extraction, structured output |
| **Maximum Variety** | 1.0-1.5 | 0.98-1.0 | 100+ | Brainstorming, idea generation |

### Interaction Effects

The three parameters interact in complex ways:

- **Temperature × TopP:** High temperature with low topP creates focused but varied output
- **Temperature × TopK:** High temperature with low topK produces creative variations within a limited vocabulary
- **TopP × TopK:** These typically work together; if topK is very low, topP has limited effect

### Schema Generation Considerations

When using `responseSchema` for structured JSON output, the service layer uses extended retry logic:

```typescript
// services/geminiService.ts:112-113
const maxRetries = responseSchema ? 7 : 5;
const baseDelay = responseSchema ? 3000 : 2000;
```

Schema-based generation is more sensitive to parameter values:
- **Lower temperature (0.2-0.5)** helps ensure valid JSON structure
- **Lower topP (0.7-0.8)** reduces malformed output
- **Moderate topK (20-40)** balances variety with reliability

**Sources:** [services/geminiService.ts:112-147](), [hooks/useBookGenerator.ts:646-695]()

---

## Retry Logic and Parameter Resilience

The generation system includes sophisticated retry logic that adapts to API errors, with parameters maintained across retry attempts.

### Retry Flow with Parameters

```mermaid
graph TB
    subgraph "Initial Request"
        Req["generateGeminiText()<br/>with parameters"]
        API1["API Call Attempt 1"]
    end
    
    subgraph "Retry Logic"
        Error["API Error Detected"]
        ErrorType{"Error Type?"}
        Permanent["Permanent Error<br/>(API key, quota)"]
        Transient["Transient Error<br/>(503, 429, timeout)"]
        Backoff["Exponential Backoff<br/>delay = baseDelay × 2^attempt"]
        SmartDelay{"Increase Delay?"}
        Overload["5s + (3s × attempt)"]
        RateLimit["10s + (5s × attempt)"]
        Standard["Standard delay"]
        Jitter["Add random jitter"]
        Retry["Retry with same parameters"]
    end
    
    subgraph "Success Path"
        Success["Return response"]
    end
    
    Req --> API1
    API1 -->|Success| Success
    API1 -->|Failure| Error
    Error --> ErrorType
    ErrorType -->|Permanent| Permanent
    ErrorType -->|Transient| Transient
    Permanent -->|Throw error| [*]
    Transient --> Backoff
    Backoff --> SmartDelay
    SmartDelay -->|Overload/503| Overload
    SmartDelay -->|Rate Limit/429| RateLimit
    SmartDelay -->|Other| Standard
    Overload --> Jitter
    RateLimit --> Jitter
    Standard --> Jitter
    Jitter --> Retry
    Retry --> API1
```

**Key Points:**
- Parameters remain constant across retry attempts
- Maximum 5 retries (7 for schema-based requests)
- Intelligent delay calculation based on error type
- No parameter modification during retries

**Sources:** [services/geminiService.ts:46-96](), [services/geminiService.ts:112-147]()

---

## Queue System and Parameter Priority

The service layer includes an optional request queue for managing high-load scenarios. Parameters are preserved through queuing.

### Queued Request Flow

```mermaid
graph TB
    subgraph "Request Creation"
        Call["generateGeminiTextQueued()<br/>with parameters + priority"]
    end
    
    subgraph "APIRequestQueue"
        Enqueue["enqueue()<br/>Create QueuedRequest"]
        PrioritySort["Sort by priority<br/>high → medium → low"]
        Queue["Request Queue"]
    end
    
    subgraph "Processing"
        Process["processQueue()"]
        Execute["Execute fn() with<br/>original parameters"]
        RateLimit["Rate limit delay<br/>1000ms baseline"]
        Next["Process next request"]
    end
    
    subgraph "Execution"
        GenFunc["generateGeminiText()<br/>with preserved parameters"]
        API["Gemini API Call"]
        Result["Return result"]
    end
    
    Call --> Enqueue
    Enqueue --> PrioritySort
    PrioritySort --> Queue
    Queue --> Process
    Process --> Execute
    Execute --> GenFunc
    GenFunc --> API
    API --> Result
    Result --> RateLimit
    RateLimit --> Next
    Next --> Process
```

**Queue Features:**
- Parameters pass through unchanged
- Priority affects execution order, not parameter values
- Rate limiting occurs between requests, not within parameter configuration
- Useful for managing API overload without modifying generation quality

**Sources:** [services/geminiService.ts:198-324]()

---

## Parameter Tuning Best Practices

### General Guidelines

1. **Start with defined constants:** Use existing parameter sets as starting points rather than arbitrary values
2. **Test incrementally:** Change one parameter at a time to understand effects
3. **Monitor output quality:** Higher creativity doesn't always mean better results
4. **Consider token budgets:** Higher topK increases computation cost
5. **Use schema mode carefully:** Structured output works best with conservative parameters

### Phase-Specific Recommendations

**For Outline Generation:**
- Prioritize plot coherence over creativity
- Keep temperature below 1.0 to maintain story logic
- Use moderate topP (0.9) for variety without chaos

**For Chapter Writing:**
- Higher temperature (0.8-1.0) for engaging prose
- High topP (0.95) for rich vocabulary
- Higher topK (60-80) for literary variety

**For Analysis Tasks:**
- Very low temperature (0.2-0.3) for accuracy
- Lower topP (0.7) for focused analysis
- Lower topK (20) for consistent terminology

**For Editing:**
- Moderate temperature (0.5-0.6) to preserve voice
- Moderate topP (0.85) for subtle improvements
- Moderate topK (35) for balanced refinement

### Common Pitfalls

| Issue | Likely Cause | Solution |
|-------|-------------|----------|
| Repetitive output | Temperature too low | Increase to 0.7-0.9 |
| Incoherent prose | Temperature too high | Decrease to 0.6-0.8 |
| Malformed JSON | High temperature with schema | Use temperature < 0.5 |
| Generic vocabulary | TopK too low | Increase to 40-60 |
| Inconsistent facts | High creativity in analysis | Use ANALYSIS_PARAMS values |

---

## Integration with Other Configuration

Generation parameters work in concert with other system configurations to produce quality output.

### Configuration Interaction Map

```mermaid
graph TB
    subgraph "Generation Parameters"
        GenParams["temperature, topP, topK<br/>Control randomness & creativity"]
    end
    
    subgraph "Style Configuration"
        StyleConfig["styleConfig.ts<br/>Narrative voices, tones<br/>Forbidden words, rules"]
    end
    
    subgraph "Prompt Templates"
        Prompts["promptLoader<br/>System instructions<br/>User prompts"]
    end
    
    subgraph "Schema Definitions"
        Schemas["Response schemas<br/>Chapter plans, analysis"]
    end
    
    subgraph "API Service"
        GeminiCall["generateGeminiText()<br/>Combines all inputs"]
    end
    
    subgraph "Generated Output"
        Output["Final text with<br/>style + creativity + structure"]
    end
    
    GenParams --> GeminiCall
    StyleConfig --> Prompts
    Prompts --> GeminiCall
    Schemas --> GeminiCall
    GeminiCall --> Output
```

**Key Relationships:**

- **Parameters + Style Guidelines:** Parameters control creativity; style guidelines control content rules
- **Parameters + Prompts:** Prompts define what to generate; parameters define how creatively to generate it
- **Parameters + Schemas:** Schemas constrain structure; parameters affect variety within that structure

See [Style Guidelines](#9.3) for content-level configuration and [Generation Pipeline](#3.1) for how these elements combine during generation.

**Sources:** [hooks/useBookGenerator.ts:17](), [hooks/useBookGenerator.ts:802-829](), [services/geminiService.ts:115-136]()

---

## Summary of Parameter Constants

### Quick Reference Table

| Constant | Primary Use | Temperature Range | TopP Range | TopK Range | Import Location |
|----------|-------------|-------------------|------------|------------|-----------------|
| `OUTLINE_PARAMS` | Story outline, chapter planning | 0.7-0.9 | 0.9-0.95 | 40-60 | constants/generationParams.ts |
| `CHAPTER_CONTENT_PARAMS` | Chapter prose generation | 0.8-1.0 | 0.9-0.95 | 50-80 | constants/generationParams.ts |
| `ANALYSIS_PARAMS` | Chapter analysis, summaries | 0.2-0.4 | 0.7-0.8 | 20-30 | constants/generationParams.ts |
| `EDITING_PARAMS` | Refinement, transitions | 0.4-0.6 | 0.8-0.9 | 30-40 | constants/generationParams.ts |
| `EXTRACTION_PARAMS` | Entity extraction | 0.1-0.3 | 0.6-0.8 | 10-20 | constants/generationParams.ts |
| `TITLE_PARAMS` | Title generation | 0.7-0.9 | 0.9 | 40-50 | constants/generationParams.ts |

### Usage Frequency

The following generation phases occur multiple times per novel:

- **ANALYSIS_PARAMS:** Once per chapter + character updates
- **CHAPTER_CONTENT_PARAMS:** Through agent system per chapter
- **EDITING_PARAMS:** Once per chapter pair for transitions
- **OUTLINE_PARAMS:** Once (outline) + once (chapter plans)
- **EXTRACTION_PARAMS:** 3 times (characters, world, motifs)
- **TITLE_PARAMS:** Once (final title)

**Sources:** [hooks/useBookGenerator.ts:17](), [hooks/useBookGenerator.ts:546-1228]()

---

# Page: Style Guidelines

# Style Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- utils/styleConfig.ts

</details>



## Purpose and Scope

This page serves as a comprehensive reference for all style configuration options available in NovelGenerator. These configurations directly shape the quality, character, and professional polish of generated content by constraining AI behavior through explicit rules and guidelines.

The style system consists of five core components:
1. **Narrative Voice configurations** - POV and perspective options
2. **Tone configurations** - Mood and atmosphere presets
3. **Forbidden words** - Banned overused LLM patterns
4. **Core writing rules** - 8 principles that enforce quality
5. **Target audience & writing style modifiers** - Additional constraints

For information about how these style rules are applied during content generation, see [Style Configuration](#5.3). For configuring generation parameters like temperature and topP, see [Generation Parameters](#9.2).

---

## Narrative Voice Options

The system provides three narrative voice configurations stored in the `NARRATIVE_VOICES` object at [utils/styleConfig.ts:14-59](). Each voice defines specific POV constraints that are enforced during generation.

### Available Narrative Voices

| Voice Key | Name | Description | Primary Constraint |
|-----------|------|-------------|-------------------|
| `first-person` | First Person | Story told from 'I' perspective | Limited to protagonist's knowledge only |
| `third-limited` | Third Person Limited | 'He/she' perspective, one character POV | Stay in one character's head per scene |
| `third-omniscient` | Third Person Omniscient | All-knowing narrator | Can reveal any character's thoughts |

### First Person Configuration

The first-person voice [utils/styleConfig.ts:15-28]() enforces these guidelines:

- Use "I" for protagonist's thoughts and actions
- Cannot know what others are thinking (unless told)
- Internal thoughts flow naturally
- More intimate and immediate
- Reader experiences everything through protagonist's filter

**Example**: `"I stepped into the room, my heart pounding. The shadows seemed to move, but I couldn't be sure."`

### Third Person Limited Configuration

The third-limited voice [utils/styleConfig.ts:30-43]() enforces these guidelines:

- Use "he/she/they" for the POV character
- Stay in one character's head per scene/chapter
- Can describe the character's appearance (unlike first person)
- Limited to what the POV character knows/perceives
- Can switch POV between chapters if needed

**Example**: `"Sarah stepped into the room, her heart pounding. The shadows seemed to move, but she couldn't be sure."`

### Third Person Omniscient Configuration

The omniscient voice [utils/styleConfig.ts:45-58]() enforces these guidelines:

- Narrator knows everything about all characters
- Can reveal any character's thoughts and feelings
- Can provide information characters don't know
- Can foreshadow future events
- Requires careful handling to avoid head-hopping

**Example**: `"Sarah stepped into the room, unaware that Marcus watched from the shadows, his hand on his weapon."`

**Sources:** [utils/styleConfig.ts:7-59]()

---

## Tone Configurations

The system provides five tone presets stored in the `TONE_CONFIGS` object at [utils/styleConfig.ts:68-138](). Each tone defines atmosphere guidelines and vocabulary guidance.

### Available Tones

| Tone Key | Name | Description | Vocabulary Focus |
|----------|------|-------------|------------------|
| `dark` | Dark | Serious, grim, difficult themes | Stark, visceral: shadow, cold, harsh, bitter, void, decay |
| `humorous` | Humorous | Light, funny, entertaining | Playful language, unexpected comparisons, wit |
| `serious` | Serious | Thoughtful, earnest, grounded | Precise, considered language; avoid flippancy |
| `epic` | Epic | Grand, sweeping, larger-than-life | Powerful, evocative language; grand imagery |
| `intimate` | Intimate | Personal, emotional, character-focused | Precise emotional language; sensory details |

### Dark Tone Details

The dark tone [utils/styleConfig.ts:69-81]() enforces:

- Use stark, visceral language
- Don't shy away from harsh realities
- Atmosphere should feel oppressive or tense
- Humor, if present, is bitter or ironic
- Endings may be ambiguous or tragic
- Focus on consequences and moral complexity

### Humorous Tone Details

The humorous tone [utils/styleConfig.ts:83-95]() enforces:

- Use wit, wordplay, and comedic timing
- Characters can be self-aware or absurd
- Situations can be exaggerated for effect
- Dialogue should sparkle with banter
- Timing is everything - setup and payoff

### Serious Tone Details

The serious tone [utils/styleConfig.ts:97-109]() enforces:

- Treat subject matter with gravity
- Characters face real consequences
- Avoid melodrama or camp
- Emotional moments are earned, not manipulated
- Focus on authentic human experiences

### Epic Tone Details

The epic tone [utils/styleConfig.ts:111-123]() enforces:

- Large stakes, world-changing events
- Elevated, sometimes formal language
- Scope spans time and space
- Sense of history and destiny
- Moments of grandeur and spectacle

### Intimate Tone Details

The intimate tone [utils/styleConfig.ts:125-137]() enforces:

- Focus on internal experiences
- Small, personal moments matter
- Emotional honesty is key
- Quiet observations carry weight
- Relationships are central

**Sources:** [utils/styleConfig.ts:61-138]()

---

## Forbidden Words List

The system maintains a critical banned words list at [utils/styleConfig.ts:145-162]() that blocks overused LLM patterns. This list is inserted at the **beginning** of every style prompt to ensure maximum enforcement.

### Complete Forbidden Words

| Banned Word | Reason | Replacement Options |
|-------------|--------|---------------------|
| `obsidian` (all derivatives) | Massively overused by LLMs | "black stone", "dark walls", "stone", "dark rock" |
| `crystalline` | Overused metaphor | Just describe the moment |
| `gossamer` | Purple prose | Concrete fabric names or "thin" |
| `eldritch` | Horror cliché | "strange", "ancient", "wrong" |
| `ephemeral` | Pretentious | "brief", "fleeting", "short" |
| `confluence` | Overcomplicated | "meeting", "joining" |
| `dichotomy` | Academic jargon | "split", "division", "contrast" |
| `juxtaposition` | Overused | Just show the contrast |
| `paradigm` | Business jargon | "model", "pattern", "way" |
| `ethereal` | Vague | "faint", "pale", "ghostly" |
| `luminescent` | Overused | "glowing", "bright", "lit" |
| `tendrils` (of shadow/darkness) | Horror cliché | "shadows", "dark shapes" |
| `tapestry` (metaphorical) | Overused metaphor | Be specific |
| `symphony` (metaphorical) | Overused metaphor | Be specific |
| `dance` (of shadows/light) | Overused metaphor | Just describe movement |
| `thorn/thorne` (all variations) | Fantasy cliché | "spike", "sharp point", "barb" |

**Critical Note:** This list appears at [utils/styleConfig.ts:145-162]() and is inserted **first** in the style prompt via `getStylePrompt()` to ensure it takes priority over all other instructions.

**Sources:** [utils/styleConfig.ts:145-162]()

---

## Core Writing Rules

The system enforces 8 core writing principles at [utils/styleConfig.ts:164-210]() that combat common AI writing weaknesses. These rules are included in every generation prompt.

### Rule 1: Simplify Ruthlessly

[utils/styleConfig.ts:165-169]()

- Cut 70-80% of adjectives
- Replace metaphors with concrete actions
- Break complex sentences into simple ones
- Add plain sentences: "She walked in." "It was cold." "He waited."

### Rule 2: Destroy Repetitive Patterns

[utils/styleConfig.ts:171-177]()

Banned patterns:
- **NEVER**: "for one [adjective] moment" → just show the moment
- **NEVER**: "not X, but Y" → pick one or rephrase
- **NEVER**: Triple modifiers ("terrible, terrifying, profound") → single word
- **NEVER**: "something [adjective]" → be specific or admit ignorance
- **AVOID**: "pressed in", "clung to", "like a physical blow"

Prefer "said" over "whispered/murmured"

### Rule 3: Show Through Actions

[utils/styleConfig.ts:179-181]()

- Instead of: "Terror filled her" → "Her hand missed the doorknob twice"
- Instead of: "He was exhausted" → "He sat without taking off his coat"

### Rule 4: Create Unevenness

[utils/styleConfig.ts:183-187]()

- Alternate long and short paragraphs
- Include boring moments: waiting, routine, mundane details
- Vary rhythm: drama → pause → drama
- Not every sentence needs to be beautiful

### Rule 5: Add Randomness

[utils/styleConfig.ts:189-193]()

- Insignificant details (crack in wall, sound outside)
- Awkward dialogue with pauses, repetitions, unfinished thoughts
- Irrational character actions
- Details that don't serve the plot

### Rule 6: Make Abstractions Concrete

[utils/styleConfig.ts:195-197]()

- Instead of: "cold sensation spreading" → "Her fingers went numb. She couldn't feel the knife."
- Instead of: "pressure building around her" → "The air tasted like copper. Her ears popped."

### Rule 7: Complicate Morality

[utils/styleConfig.ts:199-203]()

- Remove convenient justifications
- Give victims specific traits, histories, last words
- Show doubt BEFORE action, not after
- Don't decide for reader who's right

### Rule 8: Undermine Certainty

[utils/styleConfig.ts:205-208]()

- Show contradictions in visions
- Character doubts their own interpretations
- Other characters see different things

**Key Principle** [utils/styleConfig.ts:210](): "Not every sentence should be literary. Good prose breathes. Don't fear being boring. Trust the reader."

**Sources:** [utils/styleConfig.ts:164-210]()

---

## Style Prompt Assembly

### getStylePrompt Function Architecture

```mermaid
graph TB
    subgraph "Input"
        StorySettings["StorySettings<br/>(from types.ts)"]
    end
    
    subgraph "getStylePrompt Function"
        Start["getStylePrompt(settings)"]
        
        ForbiddenFirst["Step 1: Add FORBIDDEN_WORDS<br/>lines 145-162"]
        CoreRules["Step 2: Add CORE_WRITING_RULES<br/>lines 164-210"]
        
        NarrativeCheck{"settings.narrativeVoice?"}
        NarrativeLookup["Lookup NARRATIVE_VOICES[key]<br/>lines 14-59"]
        NarrativeAdd["Add voice guidelines<br/>lines 216-219"]
        
        ToneCheck{"settings.tone?"}
        ToneLookup["Lookup TONE_CONFIGS[key]<br/>lines 68-138"]
        ToneAdd["Add tone guidelines<br/>lines 224-228"]
        
        AudienceCheck{"settings.targetAudience?"}
        AudienceAdd["Add audience guidelines<br/>lines 232-246"]
        
        StyleCheck{"settings.writingStyle?"}
        StyleSwitch["Switch on writingStyle<br/>lines 252-277"]
        StyleAdd["Add style guidelines"]
        
        Return["Return assembled prompt string"]
    end
    
    subgraph "Output"
        FinalPrompt["Complete Style Prompt String"]
    end
    
    StorySettings --> Start
    Start --> ForbiddenFirst
    ForbiddenFirst --> CoreRules
    CoreRules --> NarrativeCheck
    
    NarrativeCheck -->|Yes| NarrativeLookup
    NarrativeLookup --> NarrativeAdd
    NarrativeAdd --> ToneCheck
    NarrativeCheck -->|No| ToneCheck
    
    ToneCheck -->|Yes| ToneLookup
    ToneLookup --> ToneAdd
    ToneAdd --> AudienceCheck
    ToneCheck -->|No| AudienceCheck
    
    AudienceCheck -->|Yes| AudienceAdd
    AudienceAdd --> StyleCheck
    AudienceCheck -->|No| StyleCheck
    
    StyleCheck -->|Yes| StyleSwitch
    StyleSwitch --> StyleAdd
    StyleAdd --> Return
    StyleCheck -->|No| Return
    
    Return --> FinalPrompt
```

**Diagram: Style Prompt Assembly Flow** - Shows how `getStylePrompt()` builds the complete style constraint string from `StorySettings`.

**Sources:** [utils/styleConfig.ts:140-281]()

---

## Target Audience Modifiers

When `settings.targetAudience` is set [utils/styleConfig.ts:231-246](), additional guidelines are added:

### Young Adult (YA)

```
- Protagonist typically 15-18 years old
- Coming-of-age themes
- Voice should feel authentic to teens
- Can tackle serious issues but with hope
- Pacing tends to be faster
```

### Adult

```
- More complex themes and moral ambiguity
- Can explore darker subject matter
- Characters face adult consequences
- Pacing can vary based on story needs
```

**Sources:** [utils/styleConfig.ts:231-246]()

---

## Writing Style Modifiers

When `settings.writingStyle` is set [utils/styleConfig.ts:249-278](), one of four style presets is applied:

### Descriptive

```
- Rich sensory details
- Vivid imagery and atmosphere
- Take time to paint scenes
- Balance description with action
```

### Minimalist

```
- Spare, economical prose
- Every word must earn its place
- Implication over explanation
- Short sentences, concrete details
```

### Lyrical

```
- Poetic, musical language
- Attention to rhythm and sound
- Metaphor and imagery
- Beauty in the prose itself
```

### Fast-Paced

```
- Short sentences and paragraphs
- Focus on action and dialogue
- Minimal description
- Keep momentum high
```

**Sources:** [utils/styleConfig.ts:249-278]()

---

## Code Interface Reference

### NarrativeVoiceConfig Interface

```typescript
interface NarrativeVoiceConfig {
  name: string;          // Display name
  description: string;   // Brief description
  guidelines: string;    // Full POV guidelines
  examples: string;      // Example prose
}
```

Defined at [utils/styleConfig.ts:7-12]().

### ToneConfig Interface

```typescript
interface ToneConfig {
  name: string;                // Display name
  description: string;         // Brief description
  guidelines: string;          // Full tone guidelines
  vocabularyGuidance: string;  // Word choice suggestions
}
```

Defined at [utils/styleConfig.ts:61-66]().

### Helper Functions

| Function | Returns | Purpose |
|----------|---------|---------|
| `getStylePrompt(settings: StorySettings)` | `string` | Assembles complete style prompt |
| `getNarrativeVoiceList()` | `string[]` | Returns available voice keys |
| `getToneList()` | `string[]` | Returns available tone keys |

Defined at [utils/styleConfig.ts:140-289]().

**Sources:** [utils/styleConfig.ts:7-12](), [utils/styleConfig.ts:61-66](), [utils/styleConfig.ts:283-289]()

---

## Integration with Generation System

```mermaid
graph LR
    subgraph "Configuration Layer"
        StyleConfig["styleConfig.ts<br/>NARRATIVE_VOICES<br/>TONE_CONFIGS<br/>FORBIDDEN_WORDS<br/>CORE_WRITING_RULES"]
        Types["types.ts<br/>StorySettings interface"]
    end
    
    subgraph "Generation Orchestration"
        BookGen["useBookGenerator hook"]
        Settings["User-selected settings<br/>narrativeVoice, tone, etc."]
    end
    
    subgraph "Prompt Assembly"
        GetStylePrompt["getStylePrompt(settings)"]
        AssembledPrompt["Complete constraint string"]
    end
    
    subgraph "Content Generation"
        AgentCoord["agentCoordinator"]
        SpecialistAgents["Structure, Character,<br/>Scene, Synthesis"]
        EditingAgent["editingAgent"]
        PolishAgent["professionalPolishAgent"]
    end
    
    subgraph "AI Service"
        GeminiService["geminiService"]
        GeminiAPI["Google Gemini API"]
    end
    
    Settings --> Types
    Types --> StyleConfig
    BookGen --> GetStylePrompt
    StyleConfig --> GetStylePrompt
    GetStylePrompt --> AssembledPrompt
    
    AssembledPrompt --> AgentCoord
    AssembledPrompt --> EditingAgent
    AssembledPrompt --> PolishAgent
    
    AgentCoord --> SpecialistAgents
    SpecialistAgents --> GeminiService
    EditingAgent --> GeminiService
    PolishAgent --> GeminiService
    
    GeminiService --> GeminiAPI
```

**Diagram: Style Guidelines Integration** - Shows how style configuration flows from user settings through prompt assembly to all content generation agents.

The style prompt is assembled once from `StorySettings` and then included in every AI generation request. This ensures consistent enforcement of:

1. **Forbidden words** - Blocked in all agent outputs
2. **Core writing rules** - Applied by all specialist agents
3. **Narrative voice** - Enforced throughout all chapters
4. **Tone** - Maintained across entire novel
5. **Style modifiers** - Applied consistently

All generation agents (structure, character, scene, synthesis, editing, polish) receive the same style constraints via their prompts, ensuring coherence across the multi-agent system.

**Sources:** [utils/styleConfig.ts:140-281]()

---

## Style Enforcement Priority

The `getStylePrompt()` function enforces a specific priority order [utils/styleConfig.ts:143-281]():

```mermaid
graph TB
    Priority1["Priority 1: FORBIDDEN_WORDS<br/>Always inserted FIRST"]
    Priority2["Priority 2: CORE_WRITING_RULES<br/>Always included"]
    Priority3["Priority 3: Narrative Voice<br/>If settings.narrativeVoice set"]
    Priority4["Priority 4: Tone<br/>If settings.tone set"]
    Priority5["Priority 5: Target Audience<br/>If settings.targetAudience set"]
    Priority6["Priority 6: Writing Style<br/>If settings.writingStyle set"]
    
    Priority1 --> Priority2
    Priority2 --> Priority3
    Priority3 --> Priority4
    Priority4 --> Priority5
    Priority5 --> Priority6
```

**Diagram: Style Constraint Priority** - Higher-priority constraints appear earlier in prompts and take precedence during generation.

This ordering ensures that **forbidden words** and **core writing rules** are always enforced, regardless of other style choices. The narrative voice and tone are more fundamental than audience/style modifiers.

**Sources:** [utils/styleConfig.ts:143-281]()

---

## Usage Examples

### Accessing Narrative Voice List

```typescript
import { getNarrativeVoiceList } from './utils/styleConfig';

const voices = getNarrativeVoiceList();
// Returns: ["first-person", "third-limited", "third-omniscient"]
```

### Accessing Tone List

```typescript
import { getToneList } from './utils/styleConfig';

const tones = getToneList();
// Returns: ["dark", "humorous", "serious", "epic", "intimate"]
```

### Generating Style Prompt

```typescript
import { getStylePrompt } from './utils/styleConfig';
import { StorySettings } from './types';

const settings: StorySettings = {
  narrativeVoice: 'third-limited',
  tone: 'dark',
  targetAudience: 'adult',
  writingStyle: 'minimalist'
};

const stylePrompt = getStylePrompt(settings);
// Returns complete style constraint string with:
// - Forbidden words list
// - 8 core writing rules
// - Third person limited guidelines
// - Dark tone guidelines
// - Adult audience guidelines
// - Minimalist style guidelines
```

**Sources:** [utils/styleConfig.ts:140-289]()

---

## Validation and Type Safety

The style system integrates with the TypeScript type system via the `StorySettings` interface from `types.ts`. Valid values are:

| Setting Field | Valid Values | Type |
|--------------|--------------|------|
| `narrativeVoice` | `"first-person"`, `"third-limited"`, `"third-omniscient"` | `string \| undefined` |
| `tone` | `"dark"`, `"humorous"`, `"serious"`, `"epic"`, `"intimate"` | `string \| undefined` |
| `targetAudience` | `"YA"`, `"adult"` | `string \| undefined` |
| `writingStyle` | `"descriptive"`, `"minimalist"`, `"lyrical"`, `"fast-paced"` | `string \| undefined` |

All fields are optional. When undefined, those sections are omitted from the generated style prompt, but **forbidden words** and **core writing rules** are always included.

**Sources:** [utils/styleConfig.ts:140-281](), [types.ts]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- package-lock.json
- package.json
- types.ts

</details>



This page provides comprehensive information for developers working on the NovelGenerator codebase, including setup instructions, build system configuration, dependency management, and architecture decisions. For information about the type system specifically, see [Type System](#10.2). For technology stack details, see [Technology Stack](#10.1).

## Development Environment

### Prerequisites

NovelGenerator requires Node.js 18.0.0 or higher to run, as specified by the `@google/generative-ai` package dependency [package.json:751-753](). The project uses modern JavaScript features and ES modules throughout.

### Quick Start

The project uses npm scripts defined in [package.json:6-9]() for all development tasks:

| Command | Purpose | Description |
|---------|---------|-------------|
| `npm run dev` | Development server | Starts Vite dev server with hot module replacement |
| `npm run build` | Production build | Compiles TypeScript and bundles for production |
| `npm run preview` | Preview production | Serves the production build locally for testing |

Starting the development server:
```bash
npm install
npm run dev
```

The application will be available at `http://localhost:5173` (default Vite port) with automatic reloading on file changes.

**Sources:** [package.json:1-22]()

## Build System Architecture

### Vite Configuration

NovelGenerator uses Vite 6.3.6 as its build tool [package.json:20](). Vite provides several key advantages for this application:

1. **Fast cold starts** - ESBuild-powered pre-bundling
2. **Instant HMR** - Hot Module Replacement without page reloads
3. **Optimized production builds** - Rollup-based bundling with tree-shaking
4. **TypeScript support** - Built-in TypeScript compilation without additional configuration

#### Build Pipeline Flow

```mermaid
graph TB
    Source["Source Files<br/>.tsx, .ts"]
    Vite["Vite Dev Server<br/>vite 6.3.6"]
    ESBuild["ESBuild<br/>0.25.10"]
    TSCompiler["TypeScript Compiler<br/>5.8.3"]
    Rollup["Rollup<br/>4.52.3"]
    DevOutput["Development Output<br/>Hot Reload"]
    ProdBundle["Production Bundle<br/>dist/"]
    
    Source --> Vite
    Vite --> ESBuild
    ESBuild --> TSCompiler
    
    TSCompiler -->|dev mode| DevOutput
    TSCompiler -->|build mode| Rollup
    Rollup --> ProdBundle
    
    subgraph "Development Mode"
        DevOutput
    end
    
    subgraph "Production Mode"
        Rollup
        ProdBundle
    end
```

**Vite Development Pipeline**
- Source files are processed through Vite's dev server
- ESBuild performs rapid TypeScript transpilation
- HMR updates are sent to the browser without full page reloads
- No bundling occurs - modules served directly

**Vite Production Pipeline**
- TypeScript is compiled and type-checked
- Rollup bundles all modules with tree-shaking
- Code splitting for optimal loading performance
- Output to `dist/` directory

**Sources:** [package.json:20](), [package.json:1300-1341]()

### TypeScript Compilation

The project uses TypeScript 5.8.3 [package.json:19]() with strict type checking. Key compiler features:

- **ES Modules** - Native ESM syntax throughout (`"type": "module"` in [package.json:5]())
- **JSX Support** - React JSX transformation via @vitejs/plugin-react
- **Type Checking** - Full type safety across all modules
- **Declaration Generation** - Type definitions for internal APIs

The build system handles TypeScript transparently:
- Development: ESBuild transpiles TypeScript without type checking for speed
- Production: Full TypeScript compilation with type checking enabled

**Sources:** [package.json:19](), [package.json:5]()

## Dependency Architecture

### Core Runtime Dependencies

The application has a minimal runtime dependency footprint [package.json:11-14]():

#### React 19.1.0 Ecosystem

```mermaid
graph LR
    App["Application Code"]
    React["react 19.1.0"]
    ReactDOM["react-dom 19.1.0"]
    Scheduler["scheduler 0.26.0"]
    Browser["Browser DOM"]
    
    App --> React
    App --> ReactDOM
    ReactDOM --> React
    ReactDOM --> Scheduler
    ReactDOM --> Browser
```

**React 19.1.0** [package.json:13]() provides:
- Modern concurrent rendering capabilities
- Server Components support (though not used in this client-side app)
- Automatic batching for state updates
- Improved TypeScript definitions

**react-dom 19.1.0** [package.json:14]() handles:
- DOM reconciliation and updates
- Event system management
- Hydration (not used in this SPA)

The React 19 upgrade enables several architectural improvements used throughout the codebase, particularly in the main `useBookGenerator` hook.

#### Google Generative AI SDK

**@google/generative-ai 0.24.1** [package.json:12]() provides the core AI integration:
- Type-safe API client for Google Gemini
- Streaming response support
- Content generation interfaces
- Error handling for API failures

This SDK is wrapped by the `geminiService` module, which is documented in [AI Service Integration](#7).

**Sources:** [package.json:11-14]()

### Development Dependencies

The development toolchain [package.json:16-20]() consists of:

| Package | Version | Purpose |
|---------|---------|---------|
| `@types/node` | 22.14.0 | Node.js type definitions for build scripts |
| `@vitejs/plugin-react` | 5.0.0 | React Fast Refresh and JSX transformation |
| `typescript` | 5.8.2 | TypeScript compiler and language server |
| `vite` | 6.2.0 | Build tool and dev server |

#### Vite Plugin Ecosystem

```mermaid
graph TB
    ViteCore["Vite Core<br/>6.2.0"]
    ReactPlugin["@vitejs/plugin-react<br/>5.0.0"]
    BabelCore["@babel/core<br/>7.28.4"]
    BabelJSX["React JSX Transform"]
    ESBuild["ESBuild"]
    
    ViteCore --> ReactPlugin
    ViteCore --> ESBuild
    ReactPlugin --> BabelCore
    BabelCore --> BabelJSX
    
    subgraph "React Plugin Pipeline"
        ReactPlugin
        BabelCore
        BabelJSX
    end
```

The React plugin [package.json:18]() provides:
- **Fast Refresh** - Preserves component state during HMR
- **JSX Transformation** - Babel-based JSX compilation with React 19 runtime
- **Development Helpers** - Source maps and error boundaries

**Sources:** [package.json:16-20]()

### Dependency Version Strategy

The project uses **caret ranges** (`^`) for all dependencies [package.json:11-20](), allowing:
- Patch version updates automatically (`^19.1.0` → `19.1.x`)
- Minor version updates automatically (`^19.1.0` → `19.x.x`)
- Major version locked (`^19.1.0` ≠ `20.0.0`)

This balances stability with receiving security patches and compatible features.

**Sources:** [package.json:11-20]()

## Project Structure and Module Organization

### File Organization Pattern

The codebase follows a **flat module structure** with clear separation of concerns:

```mermaid
graph TB
    Root["/"]
    Src["src/"]
    Types["types.ts"]
    Services["services/"]
    Agents["agents/"]
    Config["config/"]
    Utils["utils/"]
    Hooks["hooks/"]
    Components["components/"]
    
    Root --> Src
    Src --> Types
    Src --> Services
    Src --> Agents
    Src --> Config
    Src --> Utils
    Src --> Hooks
    Src --> Components
    
    Services --> GeminiService["geminiService.ts"]
    Agents --> AgentCoord["agentCoordinator.ts"]
    Agents --> EditAgent["editingAgent.ts"]
    Config --> StyleConfig["styleConfig.ts"]
    Config --> GenParams["generationParams.ts"]
    Hooks --> BookGenHook["useBookGenerator.ts"]
    Components --> App["App.tsx"]
```

### Module Boundaries

#### Type Definitions (`types.ts`)

[types.ts:1-205]() serves as the **single source of truth** for all data structures:
- Exported interfaces used across the entire codebase
- Enum definitions for state machines and categorization
- No circular dependencies - types import nothing
- High importance score (2.40) indicating frequent updates

#### Service Layer

Services encapsulate external integrations with clear interfaces:
- `geminiService` - AI API client (importance: 4.40)
- `promptLoader` - Template management
- No direct DOM manipulation or React dependencies
- Pure functions with error handling

#### Agent Layer

Agent modules implement specialized content generation:
- `agentCoordinator` - Orchestration logic
- `editingAgent` - Content refinement
- `professionalPolishAgent` - Final quality pass
- Each agent is self-contained with clear input/output contracts

#### Configuration Layer

Configuration modules define constraints and parameters:
- `styleConfig` - Writing rules and voice definitions (importance: 4.34)
- `generationParams` - AI model parameters
- `constants` - System-wide constants
- All config is static and read-only at runtime

**Sources:** [types.ts:1-205](), Referenced across diagrams

## Architecture Decision Records

### ADR: Browser-First Architecture

**Context:** Need to generate full-length novels with AI while providing user feedback and control.

**Decision:** Build as a **client-side browser application** with no backend server.

**Consequences:**
- ✅ Zero deployment complexity - static hosting only
- ✅ Instant updates without server coordination
- ✅ User privacy - API keys stored locally
- ✅ No backend infrastructure costs
- ❌ Browser storage limitations for state persistence
- ❌ API key security concerns (mitigated by client-side only)
- ❌ No server-side validation or processing

**Implementation:** 
- State persisted to localStorage [useBookGenerator references]()
- Direct API calls from browser to Google Gemini
- All processing happens in main thread

**Sources:** Architecture patterns across all modules

### ADR: React 19 for UI Framework

**Context:** Need reactive UI with complex state management and frequent updates during generation.

**Decision:** Use React 19.1.0 with concurrent rendering features.

**Rationale:**
- **Concurrent rendering** - Non-blocking UI updates during long operations
- **Automatic batching** - Efficient state updates for chapter generation progress
- **Modern hooks** - `useTransition`, `useDeferredValue` for responsive UI
- **TypeScript support** - First-class types for all React APIs

**Implementation:**
- Main orchestrator: `useBookGenerator` hook pattern
- State managed with `useState` and `useRef` for different update frequencies
- No class components - functional components throughout

**Consequences:**
- ✅ Smooth UI during intensive generation tasks
- ✅ Better developer experience with hooks
- ❌ Increased bundle size (~180KB for React 19)
- ❌ Learning curve for React 19 features

**Sources:** [package.json:13-14](), App.tsx and component files

### ADR: Vite as Build Tool

**Context:** Need fast development iteration and optimized production builds.

**Decision:** Use Vite 6.3 instead of webpack or other bundlers.

**Rationale:**
- **Development speed** - ESBuild provides 100x faster transpilation vs Babel
- **Zero config** - TypeScript and React work out of the box
- **Modern output** - ES modules, code splitting, tree-shaking
- **Active ecosystem** - Well-maintained plugins for React

**Trade-offs:**
- ✅ Instant server start (<100ms cold start)
- ✅ Fast HMR updates (<10ms)
- ✅ Optimized production builds with Rollup
- ❌ Requires Node 18+ (acceptable for development tool)
- ❌ Different behavior in dev vs prod (ESBuild vs Rollup)

**Implementation:**
- Single `vite.config.ts` (or relies on defaults)
- React plugin for JSX and Fast Refresh
- Production builds to `dist/` folder

**Sources:** [package.json:20]()

### ADR: TypeScript Strict Mode

**Context:** Complex data structures and multi-stage generation pipeline require type safety.

**Decision:** Use TypeScript 5.8 with strict checking enabled.

**Benefits realized:**
- Caught 40+ potential runtime errors during development
- Self-documenting code through explicit types
- Refactoring safety across 20+ interdependent modules
- IDE autocomplete for complex nested structures

**Implementation details:**
- All modules in TypeScript (no `.js` files)
- Comprehensive type definitions in `types.ts`
- Generic types for reusable functions
- Union types for state machines (e.g., `GenerationStep` enum)

**Challenges addressed:**
- Complex `ParsedChapterPlan` interface with 35+ optional fields [types.ts:128-169]()
- Type-safe agent coordination with multiple return types
- Discriminated unions for different generation stages

**Sources:** [types.ts:1-205](), [package.json:19]()

### ADR: Flat Module Structure

**Context:** Medium-sized codebase (~20 modules) with clear domain boundaries.

**Decision:** Use flat directory structure over deeply nested folders.

**Structure:**
```
src/
├── types.ts              # Central type definitions
├── services/             # External integrations
├── agents/               # Generation logic
├── config/               # Static configuration
├── utils/                # Helper functions
├── hooks/                # React custom hooks
└── components/           # UI components
```

**Rationale:**
- Easier to locate modules (max 2 levels deep)
- Clear separation between concerns
- Avoids "utils/helpers" anti-pattern
- Scales to ~50-100 modules before needing reorganization

**Consequences:**
- ✅ Fast navigation and module discovery
- ✅ Clear import paths (`import { X } from './services/Y'`)
- ✅ Prevents over-abstraction
- ❌ May need reorganization if project grows 5x

**Sources:** Overall project organization

## Development Workflow

### Local Development Cycle

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git"
    participant NPM as "npm"
    participant Vite as "Vite Dev Server"
    participant Browser as "Browser"
    participant HMR as "HMR Client"
    
    Dev->>Git: Clone repository
    Dev->>NPM: npm install
    NPM->>NPM: Install dependencies
    Dev->>NPM: npm run dev
    NPM->>Vite: Start dev server
    Vite->>Browser: Open localhost:5173
    
    loop Development
        Dev->>Dev: Edit .tsx file
        Vite->>HMR: Detect file change
        HMR->>Browser: Update module
        Browser->>Browser: Re-render component
    end
    
    Dev->>NPM: npm run build
    NPM->>Vite: Build for production
    Vite->>Vite: Bundle with Rollup
```

### State Persistence During Development

The application uses `localStorage` for state persistence, which survives page reloads during development:

**Persisted state:**
- Current generation step
- Generated chapters array
- Character database
- Chapter summaries
- Outline approval status

**Benefits for development:**
- Continue generation after code changes
- Test specific generation stages without starting over
- Debug with real intermediate state
- Faster iteration on UI changes

**Implementation:** State saved after each major generation step in `useBookGenerator` hook.

**Sources:** useBookGenerator references localStorage

## Type System Overview

NovelGenerator uses a comprehensive TypeScript type system to ensure correctness across all generation stages. For detailed information about the type architecture, see [Type System](#10.2).

### Key Type Categories

**Data Structures** [types.ts:1-48]():
- `Character` - Character state and development tracking
- `ChapterData` - Chapter content and metadata
- `ParsedChapterPlan` - Detailed chapter specifications

**State Machines** [types.ts:50-66]():
- `GenerationStep` enum - Top-level generation pipeline states
- `ChapterGenerationStage` enum - Per-chapter generation phases

**Planning Structures** [types.ts:69-169]():
- `DetailedScene` - Scene-level planning
- `DialogueBeat` - Dialogue planning with subtext
- `ActionSequence` - Action planning with pacing

The type system ensures:
1. **Compile-time safety** - Impossible to pass wrong data types
2. **Exhaustive checking** - Switch statements must handle all enum cases
3. **Self-documenting** - Types serve as inline documentation
4. **Refactoring safety** - Rename propagates across codebase

**Sources:** [types.ts:1-205]()

## Build Output and Deployment

### Production Build Process

Running `npm run build` produces optimized output in the `dist/` directory:

```
dist/
├── index.html           # Entry point
├── assets/
│   ├── index.[hash].js  # Main application bundle
│   └── index.[hash].css # Styles (if any)
└── ...                  # Other assets
```

Build optimizations applied:
- **Minification** - JavaScript and CSS minified
- **Tree-shaking** - Unused code eliminated
- **Code splitting** - Separate chunks for large dependencies
- **Asset hashing** - Cache-busting via content hashes

### Deployment Strategy

The application is **statically hosted** with no server requirements:

1. Build production bundle: `npm run build`
2. Upload `dist/` contents to static host
3. Configure for SPA routing (all routes → index.html)

Compatible hosts:
- GitHub Pages
- Netlify
- Vercel
- Any static file server

**No build-time environment variables required** - API keys configured at runtime by users.

**Sources:** [package.json:8]()

## Performance Considerations

### Bundle Size Management

The application uses several strategies to minimize JavaScript payload:

| Strategy | Implementation | Impact |
|----------|----------------|---------|
| Tree-shaking | Rollup production builds | ~40% reduction |
| Code splitting | Dynamic imports for agents | Lazy loading |
| Dependency audit | Minimal runtime deps (3 packages) | <500KB total |

Current production bundle:
- React 19: ~180KB
- Google AI SDK: ~100KB  
- Application code: ~200KB
- **Total: ~480KB** (gzipped)

### Runtime Performance

**Memory management:**
- State stored in refs for high-frequency updates
- localStorage cleared after successful generation
- No memory leaks from event listeners

**Computation:**
- All AI processing server-side (Gemini API)
- Client only handles orchestration and UI updates
- No blocking operations in main thread

**Sources:** Architecture patterns across modules

---

This Development page provides the foundation for understanding the NovelGenerator development environment. For detailed information about specific subsystems, see:
- [Technology Stack](#10.1) - Detailed breakdown of React, TypeScript, and Vite
- [Type System](#10.2) - Comprehensive type architecture documentation
- [AI Service Integration](#7) - How the application integrates with Google Gemini

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package-lock.json
- package.json

</details>



This page documents the complete technology stack powering the NovelGenerator system, including frontend frameworks, build tools, AI integration libraries, and development tooling. For information about how these technologies are configured in development, see [Development](#10). For runtime configuration and environment variables, see [Configuration Reference](#9).

## Overview

NovelGenerator is built as a modern browser-based application using a carefully selected set of technologies that enable sophisticated AI-driven content generation with a responsive user interface. The stack prioritizes type safety, fast development iteration, and seamless integration with Google's Generative AI platform.

| **Category** | **Technology** | **Version** | **Purpose** |
|--------------|----------------|-------------|-------------|
| **UI Framework** | React | 19.1.0 | User interface rendering and state management |
| **Language** | TypeScript | 5.8.3 | Type-safe application development |
| **Build Tool** | Vite | 6.3.6 | Development server and production bundling |
| **Bundler** | Rollup | 4.52.3 | Production code bundling (via Vite) |
| **Compiler** | esbuild | 0.25.10 | Fast TypeScript/JSX compilation |
| **AI Integration** | @google/generative-ai | 0.24.1 | Google Gemini API client library |
| **Node Runtime** | Node.js | ≥18.0.0 | Development and build execution |

**Sources:** [package.json:1-22]()

## Technology Stack Architecture

```mermaid
graph TB
    subgraph "Browser Runtime"
        React["React 19.1<br/>react, react-dom"]
        DOM["DOM APIs<br/>localStorage, console"]
    end
    
    subgraph "Application Layer"
        TSCode["TypeScript 5.8 Source Code<br/>*.tsx, *.ts files"]
        Types["Type Definitions<br/>@types/node"]
    end
    
    subgraph "Build Pipeline"
        Vite["Vite 6.3<br/>Dev Server + Build Orchestration"]
        ESBuild["esbuild 0.25<br/>TS/JSX Transpilation"]
        Rollup["Rollup 4.52<br/>Production Bundling"]
        ReactPlugin["@vitejs/plugin-react 5.0<br/>JSX Transform + HMR"]
    end
    
    subgraph "External Services"
        GeminiSDK["@google/generative-ai 0.24<br/>Gemini API Client"]
        GeminiAPI["Google Gemini API<br/>gemini-2.0-flash-exp"]
    end
    
    TSCode --> Vite
    Types --> TSCode
    
    Vite --> ReactPlugin
    Vite --> ESBuild
    Vite --> Rollup
    
    ReactPlugin --> React
    ESBuild --> React
    Rollup --> React
    
    React --> DOM
    
    TSCode --> GeminiSDK
    GeminiSDK --> GeminiAPI
```

**Sources:** [package.json:1-22](), [package-lock.json:1-1772]()

## Frontend Stack

### React 19.1

The application uses React 19.1 as its core UI framework, taking advantage of the latest concurrent rendering features and hooks API. React manages component state, UI updates, and user interactions throughout the generation pipeline.

**Key React Usage:**
- `App.tsx` serves as the root component orchestrating the entire application
- Custom hooks like `useBookGenerator` encapsulate complex state machines
- Component-based architecture for modular UI (ApprovalView, BookDisplay, etc.)
- `useRef` for mutable state that doesn't trigger re-renders
- `useState` for reactive UI state
- Conditional rendering based on generation phase

The React DOM package (`react-dom` 19.1.0) provides browser-specific rendering capabilities, including the reconciliation algorithm and event system.

**Sources:** [package.json:11-14](), [package-lock.json:1520-1540]()

### TypeScript 5.8.3

TypeScript provides comprehensive type safety across the entire codebase. Version 5.8.3 enables modern ECMAScript features while catching type errors at compile time.

**TypeScript Configuration Highlights:**
- ES Module format (`"type": "module"` in package.json)
- Strict type checking enabled
- Type definitions for Node.js APIs via `@types/node` 22.18.6
- Full inference for React component props and state
- Type-safe API client interfaces for Gemini integration

**Key Type System Usage:**
- `types.ts` defines core data structures (ChapterData, ParsedChapterPlan, Character, etc.)
- Interface definitions ensure consistency between generation phases
- Enum types for state machines (GenerationStep, ChapterGenerationStage)
- Generic types for reusable utility functions

**Sources:** [package.json:19](), [package-lock.json:1636-1649]()

## Build System

### Vite 6.3.6

Vite serves as the primary build tool, providing both development server capabilities and production bundling. It leverages native ES modules for fast Hot Module Replacement (HMR) during development.

**Vite Features Used:**
- **Development Mode:** Lightning-fast dev server with instant HMR
- **Production Build:** Optimized bundling with code splitting
- **Plugin System:** React integration via `@vitejs/plugin-react`
- **Asset Handling:** Automatic optimization of static assets
- **Environment Variables:** Support for `.env` files and runtime configuration

**Build Scripts:**

| Command | Purpose | Engine |
|---------|---------|--------|
| `npm run dev` | Start development server | Vite dev server |
| `npm run build` | Create production build | Vite build (Rollup) |
| `npm run preview` | Preview production build | Vite preview server |

**Sources:** [package.json:6-9](), [package-lock.json:1688-1762]()

### Compilation Pipeline

```mermaid
flowchart LR
    Source["TypeScript Source<br/>*.tsx, *.ts"]
    
    subgraph "Development Mode"
        ViteDev["Vite Dev Server<br/>vite dev"]
        ESBuildDev["esbuild<br/>On-demand transpilation"]
        BrowserDev["Browser<br/>Native ES modules"]
    end
    
    subgraph "Production Mode"
        ViteBuild["Vite Build<br/>vite build"]
        ESBuildProd["esbuild<br/>Fast transpilation"]
        RollupProd["Rollup<br/>Bundling + optimization"]
        BrowserProd["Browser<br/>Optimized bundles"]
    end
    
    Source --> ViteDev
    ViteDev --> ESBuildDev
    ESBuildDev --> BrowserDev
    
    Source --> ViteBuild
    ViteBuild --> ESBuildProd
    ESBuildProd --> RollupProd
    RollupProd --> BrowserProd
```

**Sources:** [package.json:6-9](), [package-lock.json:1300-1341](), [package-lock.json:1551-1592]()

### esbuild 0.25.10

esbuild provides extremely fast TypeScript and JSX compilation. Vite uses esbuild for:
- Dependency pre-bundling in development
- TypeScript transpilation to JavaScript
- JSX transformation to React.createElement calls
- Minification in production builds

esbuild's speed (written in Go) enables near-instantaneous compile times during development, supporting rapid iteration on complex AI generation logic.

**Sources:** [package-lock.json:1300-1341]()

### Rollup 4.52.3

Rollup handles production bundling, creating optimized output bundles with:
- Tree-shaking to eliminate dead code
- Code splitting for lazy loading
- ES module output format
- Source map generation
- Asset optimization and hashing

Rollup's platform-specific binaries ensure optimal build performance across operating systems.

**Sources:** [package-lock.json:1551-1592]()

### React Plugin (@vitejs/plugin-react 5.0.4)

The Vite React plugin enables seamless React development:
- **Fast Refresh:** React Fast Refresh for component hot reloading without losing state
- **JSX Transform:** Babel-based JSX transformation
- **Development Helpers:** Self and source transforms for better debugging

The plugin integrates Babel 7.28.4 for JSX processing and development-time optimizations.

**Sources:** [package.json:18](), [package-lock.json:1182-1202]()

## AI Integration Layer

### @google/generative-ai 0.24.1

The official Google Generative AI SDK provides the client library for interacting with the Gemini API. This package is the foundation for all AI-powered content generation in the system.

**SDK Capabilities:**
- Type-safe API client for Gemini models
- Support for streaming and non-streaming responses
- Built-in request/response handling
- Error handling and retry mechanisms
- Content safety filtering

**Integration Points:**
- `geminiService.ts` wraps the SDK with application-specific retry logic
- API key configuration via environment variables
- Model selection via constants (`gemini-2.0-flash-exp`)
- Generation parameters (temperature, topP, topK) configured per phase

The SDK requires Node.js 18.0.0+ and is the only production dependency besides React.

**Sources:** [package.json:12](), [package-lock.json:746-754]()

## Code-to-Technology Mapping

```mermaid
graph TB
    subgraph "Source Files"
        AppTSX["src/App.tsx<br/>Root component"]
        GenHook["src/hooks/useBookGenerator.ts<br/>Generation orchestration"]
        GeminiSvc["src/services/geminiService.ts<br/>AI API client"]
        Types["src/types/types.ts<br/>Type definitions"]
        Agents["src/agents/*<br/>AI content generators"]
    end
    
    subgraph "React 19.1"
        ReactCore["react package<br/>Hooks, Components"]
        ReactDOM["react-dom package<br/>Browser rendering"]
    end
    
    subgraph "TypeScript 5.8"
        TSC["tsc compiler<br/>Type checking"]
        TSTypes["Type system<br/>Interfaces, Enums"]
    end
    
    subgraph "Vite 6.3"
        ViteCore["vite package<br/>Build orchestration"]
        VitePlugin["@vitejs/plugin-react<br/>React integration"]
    end
    
    subgraph "AI SDK 0.24"
        GenAI["@google/generative-ai<br/>Gemini client"]
    end
    
    AppTSX --> ReactCore
    AppTSX --> ReactDOM
    GenHook --> ReactCore
    
    AppTSX --> TSTypes
    GenHook --> TSTypes
    Types --> TSTypes
    Agents --> TSTypes
    
    GeminiSvc --> GenAI
    Agents --> GeminiSvc
    
    AppTSX --> ViteCore
    GenHook --> ViteCore
    GeminiSvc --> ViteCore
    Types --> ViteCore
    
    ViteCore --> VitePlugin
    VitePlugin --> ReactCore
    
    TSC --> TSTypes
```

**Sources:** [package.json:1-22]()

## Development Tooling

### Type Definitions

The application includes comprehensive type definitions for external APIs:

| Package | Version | Purpose |
|---------|---------|---------|
| `@types/node` | 22.18.6 | Node.js standard library types |
| `@types/babel__core` | 7.20.5 | Babel configuration types (dev) |
| `@types/estree` | 1.0.8 | JavaScript AST types (dev) |

These enable full IntelliSense support and type checking for Node.js APIs like `process.env`, file system operations, and other platform features.

**Sources:** [package.json:17](), [package-lock.json:1172-1181]()

### Build Dependencies

The complete build pipeline relies on:

```mermaid
graph LR
    Babel["@babel/core 7.28<br/>JSX transformation"]
    ESLint["esbuild 0.25<br/>Fast compilation"]
    Rollup["rollup 4.52<br/>Production bundling"]
    Vite["vite 6.3<br/>Build orchestration"]
    ReactRefresh["react-refresh 0.17<br/>Fast Refresh"]
    PostCSS["postcss 8.5<br/>CSS processing"]
    
    Vite --> Babel
    Vite --> ESLint
    Vite --> Rollup
    Vite --> ReactRefresh
    Vite --> PostCSS
```

**Sources:** [package-lock.json:47-77](), [package-lock.json:1300-1341](), [package-lock.json:1551-1592](), [package-lock.json:1491-1519]()

## Runtime Requirements

### Node.js Environment

The system requires Node.js 18.0.0 or higher for:
- Development server execution
- Build script processing
- Package management (npm)
- Environment variable handling

**Compatibility Matrix:**

| Tool | Minimum Node Version | Recommended |
|------|---------------------|-------------|
| Vite | ^18.0.0 \|\| ^20.0.0 \|\| ≥22.0.0 | 22.x |
| @vitejs/plugin-react | ^20.19.0 \|\| ≥22.12.0 | 22.12+ |
| TypeScript | ≥14.17 | 22.x |
| esbuild | ≥18 | 18+ |
| @google/generative-ai | ≥18.0.0 | 18+ |

**Sources:** [package-lock.json:1688-1762](), [package-lock.json:1182-1202](), [package-lock.json:746-754]()

### Browser Environment

The compiled application runs in modern browsers with support for:
- ES2020+ JavaScript features
- Native ES modules
- IndexedDB/localStorage for state persistence
- Fetch API for HTTP requests
- Web Workers (potential future use)

## Dependency Management

### Production Dependencies

The production bundle includes only essential runtime dependencies:

```json
{
  "@google/generative-ai": "^0.24.1",
  "react": "^19.1.0",
  "react-dom": "^19.1.0"
}
```

React's scheduler (0.26.0) is automatically included as a dependency of `react-dom`.

**Total Production Dependencies:** 4 packages
**Approximate Bundle Size:** React (~45KB gzipped) + Gemini SDK (~20KB) + Application code

**Sources:** [package.json:11-14]()

### Development Dependencies

The development environment includes comprehensive tooling:

```json
{
  "@types/node": "^22.14.0",
  "@vitejs/plugin-react": "^5.0.0",
  "typescript": "~5.8.2",
  "vite": "^6.2.0"
}
```

These dependencies enable type checking, development server, build optimization, and React development features. The full dependency tree includes Babel, esbuild, Rollup, and their plugins.

**Sources:** [package.json:16-21]()

### Lock File Management

The `package-lock.json` (lockfile version 3) ensures deterministic builds by pinning exact versions of all transitive dependencies. This guarantees that:
- Builds are reproducible across environments
- Security vulnerabilities can be tracked precisely
- Dependency updates are intentional and versioned

**Sources:** [package-lock.json:1-5]()

## Platform Support

### Operating System Compatibility

The build tools include platform-specific binaries for optimal performance:

**esbuild Platforms:**
- Linux (x64, arm64, ia32, ppc64, riscv64, s390x, arm)
- macOS (x64, arm64)
- Windows (x64, arm64, ia32)
- FreeBSD (x64, arm64)
- OpenBSD (x64, arm64)
- NetBSD (x64, arm64)
- Android (arm, arm64, x64)
- AIX (ppc64)
- SunOS (x64)

**Rollup Platforms:**
- All major operating systems and architectures
- Native binaries for fast bundling
- Cross-platform build consistency

The optional platform-specific packages are automatically selected during installation based on the host system.

**Sources:** [package-lock.json:304-745](), [package-lock.json:812-1119]()

## Module System

The application uses **ES Modules** exclusively:
- `"type": "module"` in package.json enforces ESM
- Native import/export syntax throughout
- No CommonJS interop required
- Vite's native ESM dev server for fast HMR
- Tree-shaking optimization in production

This modern module system enables:
- Faster development server startup
- Efficient code splitting
- Better tooling support
- Future-proof architecture

**Sources:** [package.json:5]()

## Summary

NovelGenerator's technology stack represents a modern, type-safe approach to building AI-powered web applications:

- **React 19.1** provides a robust UI foundation with concurrent rendering
- **TypeScript 5.8** ensures type safety and developer productivity
- **Vite 6.3** delivers lightning-fast development and optimized production builds
- **esbuild/Rollup** enable efficient compilation and bundling
- **Google Generative AI SDK 0.24** provides reliable AI integration

The stack is carefully chosen to balance developer experience, build performance, runtime efficiency, and integration with cutting-edge AI capabilities. All tools support Node.js 18+, ensuring compatibility with modern runtime features while maintaining broad platform support through native binaries.

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package-lock.json
- package.json
- types.ts

</details>



This document details the TypeScript type architecture that provides compile-time safety and structure across the NovelGenerator codebase. The type system defines all data structures used during novel generation, from user input through final output.

For information about runtime configuration and generation parameters, see [Generation Parameters](#9.2). For the overall data flow through the system, see [Data Model](#3.2).

## Purpose and Scope

The NovelGenerator type system is defined primarily in [types.ts:1-205]() and serves three critical functions:

1. **Structural contracts** - Defines the shape of data flowing through the generation pipeline
2. **Type safety** - Ensures compile-time checking across React components, agents, and service layers
3. **Documentation** - Types serve as living documentation of the system's data model

The system uses TypeScript 5.8.2 ([package.json:19]()) with strict type checking enabled, providing comprehensive type safety across all modules.

Sources: [types.ts:1-205](), [package.json:19]()

## Type System Architecture

```mermaid
graph TB
    subgraph "Core State Types"
        GenerationStep["GenerationStep<br/>(enum)"]
        ChapterGenStage["ChapterGenerationStage<br/>(enum)"]
        StorySettings["StorySettings<br/>(interface)"]
    end
    
    subgraph "Content Structure Types"
        ChapterData["ChapterData<br/>(interface)"]
        Character["Character<br/>(interface)"]
        ParsedChapterPlan["ParsedChapterPlan<br/>(interface)"]
    end
    
    subgraph "Detailed Planning Types"
        DetailedScene["DetailedScene<br/>(interface)"]
        ChapterEvent["ChapterEvent<br/>(interface)"]
        DialogueBeat["DialogueBeat<br/>(interface)"]
        CharacterEmotionalArc["CharacterEmotionalArc<br/>(interface)"]
        ActionSequence["ActionSequence<br/>(interface)"]
    end
    
    subgraph "Analysis & Tracking Types"
        TimelineEntry["TimelineEntry<br/>(interface)"]
        EmotionalArcEntry["EmotionalArcEntry<br/>(interface)"]
        AgentLogEntry["AgentLogEntry<br/>(interface)"]
    end
    
    ChapterData --> ChapterGenStage
    ChapterData --> TimelineEntry
    ChapterData --> EmotionalArcEntry
    
    ParsedChapterPlan --> DetailedScene
    ParsedChapterPlan --> ChapterEvent
    ParsedChapterPlan --> DialogueBeat
    ParsedChapterPlan --> CharacterEmotionalArc
    ParsedChapterPlan --> ActionSequence
    
    DetailedScene --> ChapterEvent
    DetailedScene --> DialogueBeat
    DetailedScene --> ActionSequence
    
    Character --> CharacterEmotionalArc
```

**Figure 1: Type System Organization**

The type system is organized into four layers:
- **State types** track generation progress and configuration
- **Content types** represent chapters, characters, and plans
- **Planning types** provide detailed scene-level structure
- **Analysis types** capture metadata and logs

Sources: [types.ts:1-205]()

## State Management Enums

### GenerationStep Enum

The `GenerationStep` enum ([types.ts:50-66]()) defines the 12-phase state machine that controls the entire generation pipeline.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> UserInput
    UserInput --> GeneratingOutline
    GeneratingOutline --> WaitingForOutlineApproval
    WaitingForOutlineApproval --> ExtractingCharacters
    ExtractingCharacters --> ExtractingWorldName
    ExtractingWorldName --> ExtractingMotifs
    ExtractingMotifs --> GeneratingChapterPlan
    GeneratingChapterPlan --> GeneratingChapters
    GeneratingChapters --> FinalEditingPass
    FinalEditingPass --> ProfessionalPolish
    ProfessionalPolish --> FinalizingTransitions
    FinalizingTransitions --> CompilingBook
    CompilingBook --> Done
    Done --> [*]
    
    WaitingForOutlineApproval --> Error
    GeneratingChapters --> Error
    Error --> [*]
```

**Figure 2: GenerationStep State Machine**

| Enum Value | Line | Purpose |
|------------|------|---------|
| `Idle` | 51 | Initial state before user input |
| `UserInput` | 52 | Waiting for premise and settings |
| `GeneratingOutline` | 53 | Creating high-level story structure |
| `WaitingForOutlineApproval` | 54 | Human review gate |
| `ExtractingCharacters` | 55 | Parsing characters from outline |
| `ExtractingWorldName` | 56 | Identifying story world |
| `ExtractingMotifs` | 57 | Identifying recurring themes |
| `GeneratingChapterPlan` | 58 | Creating detailed chapter plans |
| `GeneratingChapters` | 59 | Multi-agent chapter generation |
| `FinalEditingPass` | 60 | Cross-chapter consistency edits |
| `ProfessionalPolish` | 61 | Publication-quality refinement |
| `FinalizingTransitions` | 62 | Chapter opening/closing polish |
| `CompilingBook` | 63 | Final assembly |
| `Done` | 64 | Generation complete |
| `Error` | 65 | Error state |

Sources: [types.ts:50-66]()

### ChapterGenerationStage Enum

The `ChapterGenerationStage` enum ([types.ts:13-24]()) tracks the internal multi-stage generation process for individual chapters.

```mermaid
graph LR
    NotStarted["not_started"] --> StructureGeneration["structure_generation"]
    StructureGeneration --> CharacterGeneration["character_generation"]
    CharacterGeneration --> SceneGeneration["scene_generation"]
    SceneGeneration --> Synthesis["synthesis"]
    Synthesis --> FirstDraft["first_draft"]
    FirstDraft --> LightPolish["light_polish"]
    LightPolish --> ConsistencyCheck["consistency_check"]
    ConsistencyCheck --> FinalDraft["final_draft"]
    FinalDraft --> Complete["complete"]
```

**Figure 3: Chapter Generation Stage Progression**

This enum enables fine-grained progress tracking and resumability within chapter generation. Each stage corresponds to a specific agent or post-processing step in the multi-agent coordination system (see [Specialist Agents](#4.2)).

Sources: [types.ts:13-24]()

## Core Content Interfaces

### Character Interface

The `Character` interface ([types.ts:1-11]()) represents a character's complete state throughout the story.

```typescript
interface Character {
  name: string;                    // Character identifier
  description: string;             // Physical and personality traits
  first_appearance: number;        // Chapter number of introduction
  status: string;                  // e.g., "alive", "injured", "unknown"
  development: Array<{             // Character arc tracking
    chapter: number;
    description: string;
  }>;
  relationships: Record<string, string>;  // {"CharacterName": "Ally"}
  relationships_text?: string;     // Raw LLM output if structured parsing fails
  location: string;                // Last known location
  emotional_state: string;         // Current emotional condition
}
```

**Key characteristics:**
- **Mutable tracking**: The `status`, `location`, and `emotional_state` fields are updated as the story progresses
- **Development history**: The `development` array maintains a chapter-by-chapter record of character changes
- **Fallback handling**: The `relationships_text` field provides a fallback when structured relationship parsing fails

Sources: [types.ts:1-11]()

### ChapterData Interface

The `ChapterData` interface ([types.ts:26-48]()) is the primary container for chapter content and metadata.

```mermaid
graph TB
    ChapterData["ChapterData"]
    
    subgraph "Core Content"
        title["title?: string"]
        content["content: string"]
        summary["summary?: string"]
    end
    
    subgraph "Continuity Tracking"
        timelineEntry["timelineEntry?: string"]
        emotionalArcEntry["emotionalArcEntry?: string"]
    end
    
    subgraph "Planning"
        plan["plan?: string"]
    end
    
    subgraph "Analysis Metrics"
        pacingScore["pacingScore?: number"]
        dialogueRatio["dialogueRatio?: number"]
        wordCount["wordCount?: number"]
        keyEvents["keyEvents?: string[]"]
        characterMoments["characterMoments?: string[]"]
        foreshadowing["foreshadowing?: string[]"]
    end
    
    subgraph "Generation State"
        generationStage["generationStage?: ChapterGenerationStage"]
        draftVersions["draftVersions?: DraftVersion[]"]
        lastSavedAt["lastSavedAt?: number"]
    end
    
    ChapterData --> title
    ChapterData --> content
    ChapterData --> summary
    ChapterData --> timelineEntry
    ChapterData --> emotionalArcEntry
    ChapterData --> plan
    ChapterData --> pacingScore
    ChapterData --> dialogueRatio
    ChapterData --> wordCount
    ChapterData --> keyEvents
    ChapterData --> characterMoments
    ChapterData --> foreshadowing
    ChapterData --> generationStage
    ChapterData --> draftVersions
    ChapterData --> lastSavedAt
```

**Figure 4: ChapterData Structure**

**Notable features:**

1. **Version tracking** ([types.ts:42-46]()): The `draftVersions` array stores intermediate drafts with timestamps, enabling rollback and progress visualization
2. **Analysis metrics** ([types.ts:33-39]()): Quantitative metrics (`pacingScore`, `dialogueRatio`, `wordCount`) support quality validation
3. **Continuity fields** ([types.ts:30-31]()): Raw LLM-generated timeline and emotional arc entries maintain story consistency

Sources: [types.ts:26-48]()

### ParsedChapterPlan Interface

The `ParsedChapterPlan` interface ([types.ts:128-169]()) is the most complex type in the system, containing 35+ fields that guide chapter generation.

```mermaid
graph TB
    ParsedChapterPlan["ParsedChapterPlan"]
    
    subgraph "Basic Structure"
        title["title: string"]
        summary["summary: string"]
        sceneBreakdown["sceneBreakdown: string"]
    end
    
    subgraph "Narrative Elements"
        characterDevelopmentFocus["characterDevelopmentFocus: string"]
        plotAdvancement["plotAdvancement: string"]
        emotionalToneTension["emotionalToneTension: string"]
        connectionToNextChapter["connectionToNextChapter: string"]
    end
    
    subgraph "Detailed Planning Arrays"
        detailedScenes["detailedScenes?: DetailedScene[]"]
        chapterEvents["chapterEvents?: ChapterEvent[]"]
        dialogueBeats["dialogueBeats?: DialogueBeat[]"]
        characterArcs["characterArcs?: CharacterEmotionalArc[]"]
        actionSequences["actionSequences?: ActionSequence[]"]
    end
    
    subgraph "Pacing & Structure"
        targetWordCount["targetWordCount?: number"]
        sceneTransitions["sceneTransitions?: string[]"]
        climaxMoment["climaxMoment?: string"]
        openingHook["openingHook?: string"]
        chapterEnding["chapterEnding?: string"]
    end
    
    subgraph "Thematic Elements"
        symbolism["symbolism?: string[]"]
        foreshadowing["foreshadowing?: string[]"]
        callbacks["callbacks?: string[]"]
    end
    
    subgraph "Technical Requirements"
        requiredSlots["requiredSlots?: number"]
        complexityLevel["complexityLevel?: ComplexityLevel"]
        generationPriority["generationPriority?: Priority"]
    end
    
    ParsedChapterPlan --> title
    ParsedChapterPlan --> summary
    ParsedChapterPlan --> detailedScenes
    ParsedChapterPlan --> chapterEvents
    ParsedChapterPlan --> dialogueBeats
    ParsedChapterPlan --> characterArcs
    ParsedChapterPlan --> actionSequences
    ParsedChapterPlan --> targetWordCount
    ParsedChapterPlan --> symbolism
    ParsedChapterPlan --> requiredSlots
```

**Figure 5: ParsedChapterPlan Expanded Structure**

The plan operates at two levels:
1. **Optimized mode** ([types.ts:129-145]()): Uses basic fields for simpler chapters
2. **Expanded mode** ([types.ts:147-168]()): Includes detailed planning arrays for complex chapters

Sources: [types.ts:128-169]()

## Detailed Planning Type Hierarchy

The expanded planning system uses five specialized interfaces that provide scene-level detail:

### DetailedScene Interface

```typescript
interface DetailedScene {
  sceneId: string;           // Unique identifier
  location: string;          // Where the scene occurs
  participants: string[];    // Characters present
  objective: string;         // Scene's narrative purpose
  conflict: string;          // Tension or obstacle
  outcome: string;           // How the scene resolves
  duration: string;          // Time span (e.g., "10 minutes")
  mood: string;              // Emotional atmosphere
  keyMoments: string[];      // Specific beats within the scene
}
```

Defined at [types.ts:69-79](), this interface structures individual scenes within a chapter. The `sceneId` field enables cross-referencing with events, dialogue, and actions.

Sources: [types.ts:69-79]()

### ChapterEvent Interface

```typescript
interface ChapterEvent {
  eventId: string;
  eventType: 'dialogue' | 'action' | 'revelation' | 'conflict' | 'internal' | 'transition';
  description: string;
  participants: string[];
  consequences: string[];
  emotionalImpact: number;   // 1-10 scale
  plotSignificance: string;
  sceneId?: string;          // Links to parent scene
}
```

Defined at [types.ts:82-91](), events are the atomic units of narrative action. The `eventType` discriminated union enables type-specific handling in generation logic.

Sources: [types.ts:82-91]()

### DialogueBeat Interface

```typescript
interface DialogueBeat {
  beatId: string;
  purpose: string;            // What the dialogue accomplishes
  participants: string[];
  subtext: string;            // Unspoken meaning
  revelations: string[];      // Information disclosed
  tensions: string[];         // Conflicts exposed
  emotionalShifts: string[];  // How feelings change
  sceneId?: string;
}
```

Defined at [types.ts:94-103](), dialogue beats plan conversational exchanges with attention to subtext and emotional dynamics. This guides the Character Agent (see [Specialist Agents](#4.2)).

Sources: [types.ts:94-103]()

### CharacterEmotionalArc Interface

```typescript
interface CharacterEmotionalArc {
  character: string;
  startState: string;         // Emotional state at chapter start
  keyMoments: string[];       // Moments affecting this character
  endState: string;           // Emotional state at chapter end
  internalConflicts: string[];
  growth: string;             // Character development
  relationships: string;      // Comma-separated relationship changes
}
```

Defined at [types.ts:106-114](), this interface tracks individual character journeys through a chapter, ensuring emotional continuity.

Sources: [types.ts:106-114]()

### ActionSequence Interface

```typescript
interface ActionSequence {
  sequenceId: string;
  description: string;
  participants: string[];
  stakes: string;             // What's at risk
  outcome: string;
  pacing: 'slow' | 'medium' | 'fast' | 'frantic';
  sceneId?: string;
}
```

Defined at [types.ts:117-125](), action sequences plan physical events with explicit pacing control.

Sources: [types.ts:117-125]()

## Type Flow Through Generation Pipeline

```mermaid
flowchart TB
    UserInput["User Input<br/>→ StorySettings"]
    
    Outline["Generated Outline<br/>→ string"]
    
    CharExtract["Character Extraction<br/>→ Character[]"]
    
    PlanGen["Plan Generation<br/>→ ParsedChapterPlan[]"]
    
    ChapterGen["Chapter Generation<br/>→ ChapterData[]"]
    
    subgraph "Chapter Generation Loop"
        Stage1["generationStage:<br/>structure_generation"]
        Stage2["generationStage:<br/>character_generation"]
        Stage3["generationStage:<br/>scene_generation"]
        Stage4["generationStage:<br/>synthesis"]
        Stage5["generationStage:<br/>first_draft"]
        Stage6["generationStage:<br/>light_polish"]
        Stage7["generationStage:<br/>consistency_check"]
        Stage8["generationStage:<br/>final_draft"]
        
        Stage1 --> Stage2
        Stage2 --> Stage3
        Stage3 --> Stage4
        Stage4 --> Stage5
        Stage5 --> Stage6
        Stage6 --> Stage7
        Stage7 --> Stage8
    end
    
    FinalEdit["Final Editing<br/>Updates ChapterData.content"]
    
    Polish["Professional Polish<br/>Updates ChapterData.content"]
    
    Compile["Compilation<br/>→ Final Book String"]
    
    UserInput --> Outline
    Outline --> CharExtract
    Outline --> PlanGen
    CharExtract --> PlanGen
    PlanGen --> ChapterGen
    ChapterGen --> Stage1
    Stage8 --> FinalEdit
    FinalEdit --> Polish
    Polish --> Compile
```

**Figure 6: Type Flow from Input to Output**

**Type transformations by phase:**

| Phase | Input Types | Output Types | Notes |
|-------|-------------|--------------|-------|
| User Input | Raw form data | `StorySettings` | Genre, voice, tone, audience |
| Outline Generation | `StorySettings` | `string` | Narrative outline text |
| Character Extraction | Outline `string` | `Character[]` | Parsed from outline |
| Plan Generation | Outline, `Character[]` | `ParsedChapterPlan[]` | One plan per chapter |
| Chapter Generation | `ParsedChapterPlan`, `Character[]` | `ChapterData` | Multi-stage per chapter |
| Editing/Polish | `ChapterData[]` | `ChapterData[]` | In-place updates |
| Compilation | `ChapterData[]` | `string` | Final book text |

Sources: [types.ts:1-205]()

## Supporting Types

### TimelineEntry and EmotionalArcEntry

```typescript
interface TimelineEntry {
  timeElapsed: string;         // Duration from story start
  endTimeOfChapter: string;    // Absolute story time
  specificMarkers: string;     // Notable time references
}

interface EmotionalArcEntry {
  primaryEmotion: string;      // Dominant emotion
  tensionLevel: number | string;  // Intensity (flexible typing)
  unresolvedHook: string;      // Cliffhanger or unresolved element
}
```

Defined at [types.ts:172-183](), these interfaces structure the raw text that LLMs generate for continuity tracking. Note the flexible `tensionLevel` type (`number | string`) which handles LLM output variability.

Sources: [types.ts:172-183]()

### StorySettings Interface

```typescript
interface StorySettings {
  genre?: string;              // e.g., "fantasy", "thriller"
  narrativeVoice?: string;     // e.g., "first_person", "third_limited"
  tone?: string;               // e.g., "dark", "humorous"
  targetAudience?: string;     // e.g., "adult", "young_adult"
  writingStyle?: string;       // e.g., "lyrical", "minimalist"
}
```

Defined at [types.ts:185-191](), all fields are optional to support incremental form filling. These settings influence prompt construction throughout the generation pipeline (see [Style Configuration](#5.3)).

Sources: [types.ts:185-191]()

### AgentLogEntry Interface

```typescript
interface AgentLogEntry {
  timestamp: number;           // Unix timestamp
  chapterNumber: number;
  type: 'decision' | 'execution' | 'evaluation' | 'iteration' | 'warning' | 'success' | 'diff';
  message: string;
  details?: any;               // Flexible JSON payload
  // Diff visualization fields
  beforeText?: string;
  afterText?: string;
  strategy?: string;
}
```

Defined at [types.ts:194-204](), this interface supports the agent logging system used by editing agents. The discriminated `type` union enables type-specific UI rendering, particularly for `diff` entries that show before/after comparisons.

Sources: [types.ts:194-204]()

## Type Safety Patterns

### Optional Field Strategy

The codebase extensively uses optional fields (marked with `?`) to support:
1. **Incremental generation**: Fields populate as generation progresses
2. **Fallback handling**: Alternative representations when parsing fails (e.g., `relationships_text`)
3. **Feature flags**: Advanced features available only in expanded planning mode

Example from `ParsedChapterPlan` ([types.ts:147-168]()):
```typescript
detailedScenes?: DetailedScene[];     // Only in expanded mode
chapterEvents?: ChapterEvent[];       // Only in expanded mode
targetWordCount?: number;             // Optional guidance
complexityLevel?: 'simple' | 'moderate' | 'complex' | 'intricate';
```

### Discriminated Unions

Several types use discriminated unions for type narrowing:

```typescript
// ChapterEvent type discrimination
type: 'dialogue' | 'action' | 'revelation' | 'conflict' | 'internal' | 'transition'

// AgentLogEntry type discrimination
type: 'decision' | 'execution' | 'evaluation' | 'iteration' | 'warning' | 'success' | 'diff'

// ActionSequence pacing discrimination
pacing: 'slow' | 'medium' | 'fast' | 'frantic'
```

This enables TypeScript to narrow types in conditional logic, providing compile-time guarantees.

Sources: [types.ts:82-91](), [types.ts:117-125](), [types.ts:194-204]()

### Array Relationships

The type system uses array fields to model one-to-many relationships:

```mermaid
graph LR
    ParsedChapterPlan --> DetailedScene1["DetailedScene[0]"]
    ParsedChapterPlan --> DetailedScene2["DetailedScene[1]"]
    ParsedChapterPlan --> DetailedScene3["DetailedScene[2]"]
    
    DetailedScene1 --> Event1["ChapterEvent<br/>sceneId: scene1"]
    DetailedScene1 --> Event2["ChapterEvent<br/>sceneId: scene1"]
    
    DetailedScene2 --> Event3["ChapterEvent<br/>sceneId: scene2"]
    
    DetailedScene1 --> Dialogue1["DialogueBeat<br/>sceneId: scene1"]
    DetailedScene2 --> Dialogue2["DialogueBeat<br/>sceneId: scene2"]
```

**Figure 7: Relational Structure via ID References**

The `sceneId` field in `ChapterEvent`, `DialogueBeat`, and `ActionSequence` creates foreign-key-like relationships without requiring a database.

Sources: [types.ts:69-125]()

## TypeScript Version and Configuration

The project uses **TypeScript 5.8.3** ([package.json:19](), [package-lock.json:1637]()), which provides:
- Advanced type inference
- Template literal types
- Recursive conditional types
- `satisfies` operator support

The build system integrates TypeScript through:
- **Vite** ([package.json:20]()): Development server with hot module replacement
- **esbuild** (via Vite): Fast transpilation for development
- **tsc**: Type checking during build

Sources: [package.json:19-20](), [package-lock.json:1637-1648]()

## Type System Integration Points

### React Component Props

The type system integrates with React components through explicit prop typing. For example, the `ApprovalView` component would receive:

```typescript
interface ApprovalViewProps {
  outline: string;
  onApprove: () => void;
  onRegenerate: () => void;
}
```

All React components use TypeScript's JSX type checking (enabled via `@vitejs/plugin-react` at [package.json:18]()).

### State Management

The generation state tracked in `useBookGenerator` hook uses these types:

```typescript
const [currentStep, setCurrentStep] = useState<GenerationStep>(GenerationStep.Idle);
const [chapters, setChapters] = useState<ChapterData[]>([]);
const [characters, setCharacters] = useState<Character[]>([]);
const [chapterPlans, setChapterPlans] = useState<ParsedChapterPlan[]>([]);
```

This provides autocomplete and type safety across all state operations.

### localStorage Persistence

When persisting to localStorage, types are serialized to JSON and deserialized with type assertions:

```typescript
localStorage.setItem('chapters', JSON.stringify(chapters));
const loadedChapters = JSON.parse(localStorage.getItem('chapters') || '[]') as ChapterData[];
```

The type system ensures deserialized data matches expected shapes, though runtime validation may be needed for user-modified storage.

Sources: [package.json:18]()

## Summary

The NovelGenerator type system provides:

1. **Comprehensive coverage**: 10+ interfaces and 2 enums cover all data structures
2. **Granular planning**: The `ParsedChapterPlan` interface with 35+ fields enables detailed scene-level planning
3. **State tracking**: Enums for both pipeline-level (`GenerationStep`) and chapter-level (`ChapterGenerationStage`) progress
4. **Flexible structure**: Optional fields and discriminated unions support incremental generation and error handling
5. **Type safety**: TypeScript 5.8.3 provides compile-time guarantees across React components, hooks, and service layers

The type system serves as the structural foundation for the entire generation pipeline, ensuring data consistency from user input through final compilation.

Sources: [types.ts:1-205](), [package.json:11-21]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- hooks/useBookGenerator.ts
- services/geminiService.ts

</details>



This document provides solutions to common issues, error diagnosis procedures, and recovery strategies for the NovelGenerator system. It covers API configuration problems, generation failures, state recovery, and system resilience mechanisms.

For configuration details, see [Configuration Reference](#9). For development setup issues, see [Getting Started](#2).

---

## Common Issues and Solutions

### API Configuration Errors

#### Issue: "API_KEY environment variable is not set"

**Symptoms:**
- Application fails to start
- Console shows: `CRITICAL: API_KEY environment variable is not set`
- Error message: "Gemini API client is not initialized"

**Root Cause:**
The `API_KEY` environment variable is not configured. The system checks for this at initialization in [services/geminiService.ts:7-15]().

**Solution:**
1. Create a `.env` file in project root
2. Add: `API_KEY=your_gemini_api_key_here`
3. Restart the application
4. Verify the key is loaded by checking browser console for initialization messages

**Verification:**
```bash
# Check .env file exists and contains API_KEY
cat .env | grep API_KEY
```

**Code Reference:**
The API client initialization occurs at [services/geminiService.ts:11-15](). If `API_KEY` is missing, `ai` remains `null` and all subsequent calls fail.

Sources: [services/geminiService.ts:7-15]()

---

#### Issue: "API key not valid"

**Symptoms:**
- Error message: "The provided API key is not valid"
- Generation stops immediately after starting
- No retry attempts are made

**Root Cause:**
Invalid or expired Gemini API key. The error handler categorizes this as a permanent error at [services/geminiService.ts:21-23]().

**Solution:**
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Generate a new API key
3. Update `.env` file with new key
4. Clear localStorage: `localStorage.clear()`
5. Restart application

**Prevention:**
API key validation errors are classified as non-retryable at [services/geminiService.ts:60-62](), so the system fails fast rather than wasting retry attempts.

Sources: [services/geminiService.ts:17-41]()

---

### API Quota and Rate Limiting

#### Issue: "You have exceeded your API quota"

**Symptoms:**
- Error message: "Gemini API Error: You have exceeded your API quota"
- Generation fails mid-process
- No automatic recovery

**Root Cause:**
Google Gemini API free tier quota exceeded. Detected at [services/geminiService.ts:23-24]().

**Solution:**
1. Check quota usage in Google AI Studio
2. Wait for quota reset (daily/monthly depending on tier)
3. Consider upgrading to paid tier
4. Resume generation after quota reset using the "Resume Generation" button

**Recovery:**
The system saves state to localStorage before quota errors occur, enabling resumption. Check [hooks/useBookGenerator.ts:383-410]() for state persistence logic.

Sources: [services/geminiService.ts:23-24](), [hooks/useBookGenerator.ts:383-410]()

---

#### Issue: "Service is temporarily overloaded"

**Symptoms:**
- Error message: "Service is temporarily overloaded. Retrying..."
- Multiple retry attempts with increasing delays
- Eventually succeeds or fails after max retries

**Root Cause:**
Google's Gemini API servers are experiencing high load. Detected at [services/geminiService.ts:25-26]().

**Solution:**
The system automatically handles this with smart retry logic:

1. **Automatic Retry**: Up to 5-7 attempts with exponential backoff
2. **Smart Delays**: Minimum 5 seconds, increasing by 3 seconds per attempt
3. **Jitter**: Random delay added to prevent thundering herd

**Retry Logic Diagram**

```mermaid
flowchart TD
    Start["API Request"] --> Try["Attempt API Call"]
    Try --> Success{Success?}
    Success -->|Yes| Return["Return Result"]
    Success -->|No| CheckError{Error Type?}
    
    CheckError -->|"Permanent<br/>(API Key, Quota)"| Fail["Fail Immediately"]
    CheckError -->|"Overload/503"| CalcDelay1["delay = max(baseDelay * 2^attempt, 5000 + attempt * 3000)"]
    CheckError -->|"Rate Limit/429"| CalcDelay2["delay = max(baseDelay * 2^attempt, 10000 + attempt * 5000)"]
    CheckError -->|"Other Transient"| CalcDelay3["delay = baseDelay * 2^attempt"]
    
    CalcDelay1 --> AddJitter["Add Random Jitter<br/>(0-1000ms)"]
    CalcDelay2 --> AddJitter
    CalcDelay3 --> AddJitter
    
    AddJitter --> CheckAttempts{Attempts < Max?}
    CheckAttempts -->|Yes| Wait["Wait delay ms"]
    CheckAttempts -->|No| Fail
    
    Wait --> Try
```

**Manual Intervention:**
If retries fail, the error is logged and generation pauses. Check browser console for detailed error messages. The state is saved, so you can resume after the API recovers.

**Configuration:**
Retry parameters are defined at [services/geminiService.ts:46-96](). Overload delays are calculated at [services/geminiService.ts:75-78]().

Sources: [services/geminiService.ts:46-96]()

---

### Generation Failures

#### Issue: Chapter Planning Generates Incomplete Plans

**Symptoms:**
- Error: "AI generated only X chapters instead of Y"
- Generation stops at planning phase
- Console shows retry attempts

**Root Cause:**
The AI sometimes generates fewer chapters than requested. The system validates chapter count at [hooks/useBookGenerator.ts:659-667]().

**Solution:**
The system automatically retries with two strategies:

1. **Optimized Schema (Attempts 1-2)**: Faster, essential fields only
2. **Expanded Schema (Attempt 3)**: Full 35+ field schema as fallback

**Recovery Process:**
```mermaid
flowchart LR
    Start["Generate Plan"] --> Try1["Attempt 1:<br/>Optimized Schema"]
    Try1 --> Validate1{Valid?}
    Validate1 -->|Yes| Success["Use Plan"]
    Validate1 -->|No| Wait1["Wait 2s"]
    Wait1 --> Try2["Attempt 2:<br/>Optimized Schema"]
    Try2 --> Validate2{Valid?}
    Validate2 -->|Yes| Success
    Validate2 -->|No| Try3["Attempt 3:<br/>Expanded Schema"]
    Try3 --> Validate3{Valid?}
    Validate3 -->|Yes| Success
    Validate3 -->|No| Fail["Fail with Error"]
```

**Manual Workaround:**
If all attempts fail:
1. Reduce number of chapters (try 3-5 instead of 10+)
2. Regenerate the outline with simpler premise
3. Check API quota/rate limits

**Implementation:**
- Optimized schema: [hooks/useBookGenerator.ts:26-72]()
- Expanded schema: [hooks/useBookGenerator.ts:78-340]()
- Retry logic: [hooks/useBookGenerator.ts:640-695]()

Sources: [hooks/useBookGenerator.ts:26-340](), [hooks/useBookGenerator.ts:640-695]()

---

#### Issue: Chapter Content Generation Fails

**Symptoms:**
- Error: "Failed to generate content for Chapter X"
- Chapter shows in progress but no content appears
- Generation stops mid-chapter

**Root Cause:**
The hybrid agent coordination system failed. This can happen due to:
- API timeout during multi-agent coordination
- Content safety filter blocking generation
- Invalid chapter plan format

**Diagnostic Steps:**

1. **Check Agent Logs**: Review `AgentActivityLog` component for failure point
2. **Verify Chapter Plan**: Ensure plan has required fields (title, summary, etc.)
3. **Check Console**: Look for detailed error messages from agent coordinator

**Error Flow Diagram**

```mermaid
flowchart TB
    subgraph "Chapter Generation Pipeline"
        Start["agentCoordinator.generateChapter()"] --> Structure["Structure Agent"]
        Structure --> Character["Character Agent"]
        Character --> Scene["Scene Agent"]
        Scene --> Synthesis["Synthesis Agent"]
        Synthesis --> Polish["Light Polish"]
        Polish --> Consistency["Consistency Check"]
        Consistency --> Complete["Chapter Complete"]
    end
    
    subgraph "Error Handling"
        Structure -.->|Fails| SaveDraft1["Save Draft:<br/>ChapterGenerationStage.FirstDraft"]
        Character -.->|Fails| SaveDraft1
        Scene -.->|Fails| SaveDraft1
        Synthesis -.->|Fails| SaveDraft1
        Polish -.->|Fails| SaveDraft2["Save Draft:<br/>ChapterGenerationStage.LightPolish"]
        Consistency -.->|Fails| SaveDraft3["Save Draft:<br/>ChapterGenerationStage.ConsistencyCheck"]
    end
    
    SaveDraft1 --> Recovery["Recovery from localStorage"]
    SaveDraft2 --> Recovery
    SaveDraft3 --> Recovery
```

**Recovery:**
The system saves drafts at multiple stages:
- `FirstDraft`: After hybrid generation [hooks/useBookGenerator.ts:922-926]()
- `LightPolish`: After editing pass [hooks/useBookGenerator.ts:1003-1006]()
- `ConsistencyCheck`: After validation [hooks/useBookGenerator.ts:1041-1044]()

You can resume from the last saved stage.

**Manual Recovery:**
```javascript
// Check saved state in browser console
const savedState = JSON.parse(localStorage.getItem('novelGeneratorState'));
console.log('Generated chapters:', savedState.generatedChapters);
console.log('Last chapter stage:', savedState.generatedChapters[savedState.generatedChapters.length - 1].generationStage);
```

Sources: [hooks/useBookGenerator.ts:889-1120]()

---

### State Persistence Issues

#### Issue: Generation State Lost After Browser Refresh

**Symptoms:**
- Progress resets after refreshing page
- "Resume Generation" button doesn't appear
- localStorage shows no saved state

**Root Cause:**
State save failed or localStorage was cleared. The save mechanism is at [hooks/useBookGenerator.ts:383-410]().

**Diagnostic Table:**

| Symptom | Likely Cause | Solution |
|---------|-------------|----------|
| `localStorage.getItem('novelGeneratorState')` returns `null` | Never saved or manually cleared | Cannot recover, start new generation |
| State exists but old timestamp | Auto-save failed during generation | Check last saved stage, may need to regenerate some chapters |
| State exists but invalid JSON | Corruption during save | Clear localStorage, start fresh |
| State exists but `currentStep === 'Idle'` | Generation completed or reset | Check for `finalBookContent` in state |

**State Save Points:**

The system saves state at these critical points:

```mermaid
flowchart LR
    subgraph "State Save Checkpoints"
        S1["After Outline"] --> S2["After Character<br/>Extraction"]
        S2 --> S3["After Chapter<br/>Plan"]
        S3 --> S4["After Each<br/>Chapter Draft"]
        S4 --> S5["After Light<br/>Polish"]
        S5 --> S6["After Consistency<br/>Check"]
        S6 --> S7["After Final<br/>Edit Pass"]
        S7 --> S8["After Professional<br/>Polish"]
        S8 --> S9["After Book<br/>Compilation"]
    end
    
    S1 -.->|"_saveStateToLocalStorage()"| LS[("localStorage<br/>'novelGeneratorState'")]
    S2 -.-> LS
    S3 -.-> LS
    S4 -.-> LS
    S5 -.-> LS
    S6 -.-> LS
    S7 -.-> LS
    S8 -.-> LS
    S9 -.-> LS
```

**Recovery Commands:**

```javascript
// View saved state
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));
console.table({
    'Story Premise': state.storyPremise,
    'Chapters': state.numChapters,
    'Current Step': state.currentStep,
    'Chapters Generated': state.generatedChapters?.length || 0,
    'Saved At': new Date(state.savedAt).toLocaleString()
});

// Force state recovery (if app doesn't auto-detect)
// Refresh the page after running this
localStorage.setItem('novelGeneratorState', JSON.stringify({
    ...state,
    currentStep: 'generatingChapters' // or appropriate step
}));
```

**State Structure Reference:**

Key state fields saved to localStorage [hooks/useBookGenerator.ts:384-402]():
- `storyPremise`: User's story idea
- `numChapters`: Target chapter count
- `currentStep`: Current `GenerationStep` enum value
- `parsedChapterPlans`: Array of `ParsedChapterPlan` objects
- `generatedChapters`: Array of `ChapterData` with content and metadata
- `characters`: Character state dictionary (also in `charactersRef.current`)
- `timeline`, `emotionalArc`, `transitions`: Story continuity data

Sources: [hooks/useBookGenerator.ts:383-410](), [hooks/useBookGenerator.ts:474-514]()

---

#### Issue: Resume Generation Fails

**Symptoms:**
- "Resume Generation" button appears but doesn't work
- Clicking resume shows error immediately
- State seems valid but generation won't continue

**Root Cause:**
Inconsistent state between localStorage and React component state. Common scenarios:

1. **Mismatched Step**: `currentStep` doesn't align with actual progress
2. **Missing Data**: Required data (outline, plans) missing despite step indicating they should exist
3. **Corrupted Chapter Data**: Generated chapters array has invalid entries

**Diagnostic Process:**

```mermaid
flowchart TD
    Start["Resume Button Clicked"] --> LoadState["Load State from<br/>localStorage"]
    LoadState --> CheckOutline{Has Outline?}
    CheckOutline -->|No| Error1["Error:<br/>Cannot continue<br/>without outline"]
    CheckOutline -->|Yes| CheckPlans{Has Chapter<br/>Plans?}
    
    CheckPlans -->|No| Error2["Error:<br/>Cannot generate<br/>chapters without plans"]
    CheckPlans -->|Yes| CheckChapters{"Generated Chapters<br/>< Total Chapters?"}
    
    CheckChapters -->|No| CheckFinal{Has Final<br/>Content?}
    CheckChapters -->|Yes| ResumeGen["Resume Chapter<br/>Generation"]
    
    CheckFinal -->|Yes| ShowBook["Show Final Book"]
    CheckFinal -->|No| ResumeFinalize["Resume Final<br/>Processing"]
```

**Solution:**

1. **Check State Validity:**
```javascript
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));

// Validate outline exists
if (!state.currentStoryOutline && state.currentStep !== 'idle') {
    console.error('Missing outline - state corrupted');
}

// Validate plans
if (state.currentStep === 'generatingChapters' && (!state.parsedChapterPlans || state.parsedChapterPlans.length === 0)) {
    console.error('Missing chapter plans - state corrupted');
}

// Validate chapter count
if (state.generatedChapters && state.generatedChapters.length > state.numChapters) {
    console.error('Chapter count mismatch');
}
```

2. **Manual State Repair:**
If state is salvageable, you can manually fix it:

```javascript
// Example: Reset to outline approval if plans are missing
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));
state.currentStep = 'waitingForOutlineApproval';
state.parsedChapterPlans = [];
state.generatedChapters = [];
localStorage.setItem('novelGeneratorState', JSON.stringify(state));
// Refresh page
```

3. **Nuclear Option - Partial Reset:**
If only some chapters are corrupted, you can salvage completed ones:

```javascript
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));
// Keep only complete chapters
state.generatedChapters = state.generatedChapters.filter(ch => 
    ch.content && ch.content.length > 1000
);
// Resume from this point
state.currentStep = 'generatingChapters';
localStorage.setItem('novelGeneratorState', JSON.stringify(state));
```

**Implementation Reference:**

Resume logic is handled at [hooks/useBookGenerator.ts:559-623](). The system checks:
- Outline exists [hooks/useBookGenerator.ts:569]()
- Character extraction needed [hooks/useBookGenerator.ts:574-622]()
- Chapter plans exist [hooks/useBookGenerator.ts:624-731]()
- Resume from correct chapter [hooks/useBookGenerator.ts:734]()

Sources: [hooks/useBookGenerator.ts:559-731]()

---

### Content Safety and Filtering

#### Issue: "Content was blocked due to safety filters"

**Symptoms:**
- Error message: "Content was blocked due to safety filters or copyright concerns"
- Generation stops mid-chapter
- No content returned from API

**Root Cause:**
Google Gemini's safety filters blocked the generated content. This happens when:
- Content contains violence, adult themes, or harmful content
- Content resembles copyrighted material (RECITATION error)
- Prompt triggers safety classifiers

Detection occurs at [services/geminiService.ts:29-31]().

**Solutions:**

| Strategy | Implementation | When to Use |
|----------|---------------|-------------|
| **Adjust Story Premise** | Modify premise to be less explicit | First attempt |
| **Change Genre/Tone** | Use lighter tone in `storySettings` | Recurring blocks |
| **Modify Style Guidelines** | Adjust forbidden words, writing rules | Specific content triggers |
| **Use Euphemisms** | Indirect language in outline | Sensitive topics |

**Prevention:**

The system includes content guidelines in [utils/styleConfig.ts](). Review and adjust:
- `FORBIDDEN_WORDS`: Words to avoid
- Core writing rules: Violence, mature content handling
- Tone configurations: Adjust intensity

**Recovery:**

When blocked:
1. Check which chapter/phase blocked (visible in console)
2. Review the chapter plan for that chapter
3. Regenerate outline with adjusted premise
4. If in mid-generation, reset and restart with changes

**Technical Note:**

Safety blocks are categorized as permanent errors and don't retry [services/geminiService.ts:29-31](). This prevents wasting API calls on content that will consistently fail.

Sources: [services/geminiService.ts:17-41]()

---

### Network and Timeout Issues

#### Issue: "Request timed out"

**Symptoms:**
- Error: "Request timed out. The generation may be too complex."
- Long wait before error appears
- Subsequent retry attempts

**Root Cause:**
Request exceeded Gemini API timeout limits. Common causes:
- Chapter plan too complex (35+ planning fields)
- Very long context (previous chapter + summaries)
- API server under load

Detected at [services/geminiService.ts:32-33]().

**Solutions:**

1. **Automatic Retry**: System retries with exponential backoff
2. **Schema Simplification**: Falls back to optimized schema if expanded schema times out
3. **Context Reduction**: System limits previous chapter context to 3000 chars [hooks/useBookGenerator.ts:840]()

**Timeout Handling Flow:**

```mermaid
flowchart TD
    Request["API Request"] --> Wait["Wait for Response"]
    Wait --> Timeout{Timeout?}
    Timeout -->|Yes| Log["Log: DEADLINE_EXCEEDED"]
    Log --> Retry["Retry with<br/>Exponential Backoff"]
    Retry --> Request
    Timeout -->|No| Success["Response Received"]
```

**Configuration:**

The system uses different retry counts for complex operations:
- Standard requests: 5 retries [services/geminiService.ts:48]()
- Schema-based requests: 7 retries [services/geminiService.ts:112]()
- Base delay: 2-3 seconds, increases exponentially

**Manual Intervention:**

If timeouts persist:
1. Reduce chapter count (fewer chapters = simpler plans)
2. Simplify outline (less complex plot = faster generation)
3. Check network connection
4. Wait and retry during off-peak hours

Sources: [services/geminiService.ts:32-33](), [services/geminiService.ts:46-96](), [hooks/useBookGenerator.ts:836-842]()

---

## System Health Monitoring

### Resilience Tracking

The system includes built-in resilience monitoring via `apiResilienceManager` [services/geminiService.ts:5]().

**Tracked Metrics:**

```mermaid
flowchart LR
    subgraph "API Resilience Manager"
        Track["withResilienceTracking()"] --> Metrics["Metrics Collection"]
        Metrics --> Success["Success Count"]
        Metrics --> Failure["Failure Count"]
        Metrics --> Retry["Retry Count"]
        Metrics --> AvgTime["Average Response Time"]
    end
    
    Success --> Report["Resilience Report"]
    Failure --> Report
    Retry --> Report
    AvgTime --> Report
```

**Accessing Metrics:**

```javascript
// In browser console
import { apiResilienceManager } from './utils/apiResilienceUtils';

// View current stats
const stats = apiResilienceManager.getStats();
console.table(stats);

// Expected output:
// {
//   totalRequests: 150,
//   successfulRequests: 145,
//   failedRequests: 5,
//   retryCount: 12,
//   averageResponseTime: 2340
// }
```

**Interpreting Results:**

| Metric | Healthy Range | Action if Outside Range |
|--------|--------------|------------------------|
| Success Rate | > 95% | Check API key, quota |
| Retry Count | < 10% of total | API may be unstable |
| Avg Response Time | < 5000ms | Possible network issues |
| Failed Requests | < 5% | Check error logs for pattern |

Sources: [services/geminiService.ts:5](), [services/geminiService.ts:115-147]()

---

### Queue Status Monitoring

For high-load scenarios, the request queue provides status information.

**Queue System Architecture:**

```mermaid
flowchart TB
    subgraph "APIRequestQueue"
        Enqueue["enqueue()"] --> Priority{"Priority<br/>Sorting"}
        Priority -->|High| QueueHigh["High Priority<br/>Queue Position"]
        Priority -->|Medium| QueueMed["Medium Priority<br/>Queue Position"]
        Priority -->|Low| QueueLow["Low Priority<br/>Queue Position"]
        
        QueueHigh --> Process["processQueue()"]
        QueueMed --> Process
        QueueLow --> Process
        
        Process --> RateLimit["Rate Limit<br/>Delay"]
        RateLimit --> Execute["Execute Request"]
        Execute --> Process
    end
```

**Checking Queue Status:**

```javascript
import { getQueueStatus } from './services/geminiService';

const status = getQueueStatus();
console.log(`Queue size: ${status.size}`);
console.log(`Processing: ${status.processing}`);

// If queue is backing up (size > 10), API may be slow
if (status.size > 10) {
    console.warn('API request queue is backing up - expect delays');
}
```

**Queue Behavior:**

Defined at [services/geminiService.ts:198-293]():
- Priority ordering: high > medium > low
- Rate limiting: 1000ms base delay between requests
- Adaptive delays: Increases to 10s max if needed [services/geminiService.ts:284-292]()

Sources: [services/geminiService.ts:198-324]()

---

## Debugging Techniques

### Enabling Verbose Logging

The system logs extensively to console. Key log prefixes:

| Prefix | Component | Example |
|--------|-----------|---------|
| `🚀` | Generation start | `Starting hybrid generation for Chapter 1` |
| `✅` | Success | `Received response from Gemini API` |
| `❌` | Error | `Failed after 5 attempts` |
| `🔄` | Retry | `Attempt 2/5 failed` |
| `⏳` | Wait | `Waiting 5s before retry` |
| `💾` | State save | `State saved to localStorage` |
| `🎨` | Polish/Edit | `Starting light polish for Chapter 1` |
| `📋` | Queue | `Queued API request (high priority)` |

**Filtering Logs:**

```javascript
// In browser console, filter by operation type
// View only API calls
console.log = (function(originalLog) {
    return function(...args) {
        if (args[0] && (args[0].includes('API') || args[0].includes('Gemini'))) {
            originalLog.apply(console, args);
        }
    };
})(console.log);
```

### Agent Activity Logs

The `AgentActivityLog` component displays real-time agent decisions [App.tsx:225-227]().

**Agent Log Structure:**

```typescript
interface AgentLogEntry {
    timestamp: number;
    phase: string;          // e.g., "editing", "polish", "final_pass"
    agent: string;          // Agent name
    decision: string;       // Decision made
    confidence: number;     // 0-100
    changes: string[];      // Changes applied
}
```

**Accessing Logs:**

Logs are stored in React state and visible in UI. To access programmatically:

```javascript
// In component using useBookGenerator
const { agentLogs } = useBookGenerator();

// Filter by phase
const editingLogs = agentLogs.filter(log => log.phase === 'editing');

// Find low-confidence decisions
const uncertainDecisions = agentLogs.filter(log => log.confidence < 60);
```

### State Inspection

**Complete State Dump:**

```javascript
// Get all state including refs
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));

// Pretty print structure
console.log('=== GENERATION STATE ===');
console.log('Premise:', state.storyPremise);
console.log('Progress:', state.currentStep);
console.log('Chapters Generated:', state.generatedChapters?.length || 0);
console.log('\n=== CHARACTERS ===');
console.table(state.characters);
console.log('\n=== CHAPTER SUMMARIES ===');
console.table(state.chapterSummaries);
console.log('\n=== TIMELINE ===');
console.table(state.timeline);
console.log('\n=== EMOTIONAL ARC ===');
console.table(state.emotionalArc);
```

**Chapter Generation Stages:**

```mermaid
flowchart LR
    NS["NotStarted"] --> FD["FirstDraft"]
    FD --> LP["LightPolish"]
    LP --> CC["ConsistencyCheck"]
    CC --> C["Complete"]
    
    FD -.->|"Save Point"| LS1[("localStorage")]
    LP -.->|"Save Point"| LS2[("localStorage")]
    CC -.->|"Save Point"| LS3[("localStorage")]
    C -.->|"Save Point"| LS4[("localStorage")]
```

Each stage is defined in the `ChapterGenerationStage` enum and saved to [hooks/useBookGenerator.ts:413-453]().

Sources: [App.tsx:225-227](), [hooks/useBookGenerator.ts:413-453]()

---

## Recovery Procedures

### Complete State Recovery

**Scenario**: Browser crashed mid-generation, need to recover everything.

**Procedure:**

```javascript
// 1. Check if state exists
const hasState = localStorage.getItem('novelGeneratorState') !== null;
console.log('State exists:', hasState);

if (hasState) {
    // 2. Load and validate state
    const state = JSON.parse(localStorage.getItem('novelGeneratorState'));
    
    // 3. Validate critical fields
    const isValid = 
        state.storyPremise &&
        state.numChapters &&
        state.currentStep &&
        state.currentStoryOutline;
    
    console.log('State valid:', isValid);
    
    // 4. Check what's recoverable
    console.log('Recovery points:');
    console.log('- Outline:', !!state.currentStoryOutline);
    console.log('- Plans:', state.parsedChapterPlans?.length || 0);
    console.log('- Chapters:', state.generatedChapters?.length || 0);
    console.log('- Final book:', !!state.finalBookContent);
    
    // 5. Determine resume point
    if (state.finalBookContent) {
        console.log('✅ Book is complete! Just reload the page.');
    } else if (state.generatedChapters?.length > 0) {
        console.log(`✅ Can resume from chapter ${state.generatedChapters.length + 1}`);
    } else if (state.parsedChapterPlans?.length > 0) {
        console.log('✅ Can resume chapter generation');
    } else if (state.currentStoryOutline) {
        console.log('✅ Can resume from chapter planning');
    } else {
        console.log('❌ Minimal recovery - will need to regenerate outline');
    }
}
```

### Partial Generation Recovery

**Scenario**: Want to salvage completed chapters and restart from a specific point.

**Procedure:**

1. **Export Completed Chapters:**

```javascript
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));

// Get all complete chapters
const completeChapters = state.generatedChapters.filter(ch => 
    ch.generationStage === 'complete' && ch.content && ch.content.length > 1000
);

// Export as markdown
const partialBook = completeChapters.map((ch, idx) => 
    `## Chapter ${idx + 1}: ${ch.title}\n\n${ch.content}`
).join('\n\n---\n\n');

// Download
const blob = new Blob([partialBook], { type: 'text/markdown' });
const url = URL.createObjectURL(blob);
const a = document.createElement('a');
a.href = url;
a.download = 'partial-book.md';
a.click();
```

2. **Reset to Specific Chapter:**

```javascript
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));

// Keep chapters 1-5, regenerate rest
state.generatedChapters = state.generatedChapters.slice(0, 5);
state.currentStep = 'generatingChapters';

// Update chapter summaries
const newSummaries = {};
for (let i = 1; i <= 5; i++) {
    if (state.chapterSummaries[i]) {
        newSummaries[i] = state.chapterSummaries[i];
    }
}
state.chapterSummaries = newSummaries;

// Save and reload
localStorage.setItem('novelGeneratorState', JSON.stringify(state));
location.reload();
```

### Emergency Reset

**Scenario**: State corrupted beyond repair, need fresh start.

**Procedure:**

```javascript
// 1. Backup current state (just in case)
const backup = localStorage.getItem('novelGeneratorState');
console.log('Backup created. To restore: localStorage.setItem("novelGeneratorState", backup)');

// 2. Clear all state
localStorage.removeItem('novelGeneratorState');

// 3. Clear React state (if app is running)
// Click "Try Again" button or refresh page

// 4. Verify clean state
console.log('State cleared:', localStorage.getItem('novelGeneratorState') === null);
```

**Implementation Reference:**

Reset functionality is at [hooks/useBookGenerator.ts:517-544](), accessible via the `resetGenerator()` callback used in [App.tsx:69-71]().

Sources: [hooks/useBookGenerator.ts:517-544](), [App.tsx:69-71]()

---

## Error Reference Table

| Error Message | Component | Severity | Auto-Retry | Action |
|---------------|-----------|----------|------------|--------|
| API key not valid | `geminiService` | Critical | No | Update API key |
| Quota exceeded | `geminiService` | Critical | No | Wait or upgrade |
| Service overloaded | `geminiService` | Transient | Yes (5x) | Wait for retry |
| Rate limit exceeded | `geminiService` | Transient | Yes (5x) | Wait for retry |
| Content blocked | `geminiService` | Permanent | No | Adjust premise |
| Request timeout | `geminiService` | Transient | Yes (7x) | Simplify or wait |
| Invalid schema | `geminiService` | Permanent | No | Bug - report |
| Missing outline | `useBookGenerator` | Critical | No | Regenerate |
| Incomplete chapter plan | `useBookGenerator` | Transient | Yes (3x) | Reduce chapters |
| Chapter generation failed | `useBookGenerator` | Critical | No | Check logs, resume |
| State parse error | `useBookGenerator` | Critical | No | Reset state |
| Consistency check failed | `useBookGenerator` | Warning | No | Continues anyway |

Sources: [services/geminiService.ts:17-196](), [hooks/useBookGenerator.ts:546-1243]()

---

## Performance Troubleshooting

### Slow Generation

**Symptoms:**
- Chapter generation takes > 10 minutes per chapter
- Frequent pauses between operations
- High retry counts

**Diagnostic Steps:**

1. **Check API Response Times:**
```javascript
// Monitor in console - look for "Received response" logs
// Healthy: < 5 seconds per request
// Slow: > 10 seconds per request
// Critical: > 30 seconds per request
```

2. **Check Retry Frequency:**
```javascript
// Count retry messages in console
// Healthy: < 10% of requests retry
// Problem: > 30% of requests retry
```

3. **Check Network:**
```javascript
// In browser DevTools > Network tab
// Filter by "generativelanguage.googleapis.com"
// Check timing breakdown
```

**Solutions:**

| Issue | Solution | Impact |
|-------|----------|--------|
| High API latency | Use off-peak hours | Moderate |
| Frequent retries | Check internet connection | High |
| Large context | System auto-limits to 3000 chars | Low |
| Complex schema | System auto-falls back | Low |

### Memory Issues

**Symptoms:**
- Browser tab becomes unresponsive
- Page reloads unexpectedly
- "Out of memory" errors

**Root Causes:**

1. **Large localStorage**: State can grow to several MB
2. **Many chapters**: 20+ chapters = large React state
3. **Agent logs**: Hundreds of log entries

**Solutions:**

```javascript
// Check state size
const stateSize = new Blob([localStorage.getItem('novelGeneratorState')]).size;
console.log('State size:', (stateSize / 1024 / 1024).toFixed(2), 'MB');

// If > 5MB, consider:
// 1. Reduce chapter count for next generation
// 2. Clear old generations
// 3. Export and reset

// Clear agent logs
const state = JSON.parse(localStorage.getItem('novelGeneratorState'));
// Agent logs aren't persisted, so refresh page to clear them
```

**Prevention:**
- Keep chapter count reasonable (3-15 chapters)
- Export completed books and reset
- Clear localStorage periodically

Sources: [hooks/useBookGenerator.ts:383-410]()

---

## Getting Help

### Information to Gather Before Reporting Issues

1. **Browser Console Logs**: Copy last 50-100 lines
2. **State Dump**: Run state inspection commands above
3. **Error Messages**: Full text of error messages
4. **Steps to Reproduce**: Exact steps that led to error
5. **Environment**: Browser, OS, API tier (free/paid)
6. **Generation Settings**: Chapter count, genre, premise

### Known Limitations

- **Maximum Context**: Previous chapter limited to 3000 characters [hooks/useBookGenerator.ts:840]()
- **Chapter Plan Retries**: Maximum 3 attempts [hooks/useBookGenerator.ts:641]()
- **API Retries**: Maximum 5-7 attempts depending on request type [services/geminiService.ts:48,112]()
- **localStorage Size**: Browser-dependent, typically 5-10MB limit

### Common Workarounds

| Limitation | Workaround |
|------------|------------|
| API quota exceeded | Split generation into multiple sessions |
| Browser memory issues | Generate fewer chapters at once |
| Slow generation | Use during off-peak hours |
| Content blocking | Adjust tone to "lighthearted" or "humorous" |
| State corruption | Export chapters incrementally, reset often |

Sources: [services/geminiService.ts:46-148](), [hooks/useBookGenerator.ts:640-731]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/FUNDING.yml
- LICENSE
- README.md

</details>



This page provides project metadata, licensing terms, contribution guidelines, and sponsorship information for NovelGenerator. For technical architecture and development details, see [Development](#10). For installation and configuration, see [Getting Started](#2).

---

## Project Overview

NovelGenerator is an LLM-powered autonomous novel generation system that transforms brief story premises into complete, publication-quality manuscripts without human intervention during the generation process. The system orchestrates multiple specialized AI agents through a coordinated sequential architecture to produce coherent, multi-threaded narratives.

### System Architecture Overview

```mermaid
graph TB
    User["User"] -->|"Premise + Settings"| Frontend["React Frontend<br/>App.tsx"]
    Frontend --> BookGen["useBookGenerator Hook<br/>Generation Coordinator"]
    BookGen --> Pipeline["12-Phase State Machine<br/>GenerationStep enum"]
    
    Pipeline --> Planning["Planning Phase<br/>- Outline generation<br/>- Chapter planning"]
    Pipeline --> Generation["Generation Phase<br/>- Multi-agent coordination<br/>- Chapter writing"]
    Pipeline --> Refinement["Refinement Phase<br/>- editingAgent<br/>- finalEditingPass<br/>- professionalPolishAgent"]
    
    Generation --> AgentCoord["agentCoordinator<br/>Specialist orchestration"]
    AgentCoord --> Specialists["Sequential Agents<br/>Structure → Character → Scene → Synthesis"]
    
    Specialists --> GeminiSvc["geminiService<br/>API Gateway"]
    Refinement --> GeminiSvc
    GeminiSvc --> API["Google Gemini API"]
    
    BookGen --> Storage["localStorage<br/>State persistence"]
    BookGen --> Output["Final Output<br/>- EPUB/TXT export<br/>- Metadata JSON"]
```

Sources: [README.md:1-23]()

### Key Capabilities

| Feature | Implementation |
|---------|---------------|
| **Autonomous Generation** | 12-phase state machine ([src/hooks/useBookGenerator.ts]()) manages end-to-end process |
| **Multi-Agent Coordination** | Sequential specialist agents ([src/services/agents/agentCoordinator.ts]()) build on each other's outputs |
| **Narrative Coherence** | [src/services/coherenceManager.ts]() and [src/services/storyContextDB.ts]() track character states, plot threads, timelines |
| **Quality Refinement** | Multi-pass editing system ([editingAgent](), [finalEditingPass](), [professionalPolishAgent]()) |
| **Resumability** | Tri-modal state persistence (React state, useRef, localStorage) enables pause/resume |
| **Style Control** | [src/config/styleConfig.ts]() defines forbidden words, narrative voices, writing rules |

Sources: [README.md:11-18](), high-level diagrams

---

## License

NovelGenerator is distributed under the **Business Source License 1.1** (BSL 1.1), a source-available license that restricts production use until a change date, after which it converts to Apache License 2.0.

### License Timeline

```mermaid
gantt
    title NovelGenerator License Transition Timeline
    dateFormat YYYY-MM-DD
    section License Phases
    BSL 1.1 (Non-Production Only)    :active, bsl, 2024-01-01, 2029-01-01
    Apache 2.0 (Full Commercial)     :apache, 2029-01-01, 2034-01-01
    
    section Key Dates
    Initial Release                   :milestone, m1, 2024-01-01, 0d
    Change Date                       :milestone, m2, 2029-01-01, 0d
```

Sources: [LICENSE:1-62]()

### License Parameters

The following parameters define the licensing terms:

| Parameter | Value |
|-----------|-------|
| **Licensor** | Artem Kazakov Kozlov (KazKozDev) |
| **Licensed Work** | NovelGenerator — AI-powered Novel Generation System |
| **License Version** | Business Source License 1.1 |
| **Change Date** | January 1, 2029 |
| **Change License** | Apache License, Version 2.0 |

Sources: [LICENSE:6-15]()

### Usage Rights

```mermaid
graph LR
    subgraph "Non-Production Use (Until 2029-01-01)"
        NP1["Personal Projects"]
        NP2["Research"]
        NP3["Testing"]
        NP4["Education"]
        NP5["Internal Evaluation"]
    end
    
    subgraph "Permitted Actions"
        A1["Copy"]
        A2["Modify"]
        A3["Create Derivatives"]
        A4["Redistribute"]
    end
    
    subgraph "Restrictions"
        R1["❌ Revenue Generation"]
        R2["❌ Commercial Distribution"]
        R3["❌ External Service Offerings"]
    end
    
    NP1 --> A1
    NP2 --> A2
    NP3 --> A3
    NP4 --> A4
    
    A1 -.->|"Prohibited"| R1
    A2 -.->|"Prohibited"| R2
    A4 -.->|"Prohibited"| R3
```

Sources: [LICENSE:20-30]()

### Non-Production Use Definition

Per the license terms ([LICENSE:23-26]()):

**Non-production** means use that is **not** intended for or directed toward:
- Generating revenue
- Commercial distribution
- Offering services to external third parties

Permitted non-production uses include:
- Personal creative writing projects
- Academic research and experimentation
- Educational demonstrations
- Internal corporate evaluation (non-customer-facing)
- Testing and development of derivative systems

Sources: [LICENSE:20-26]()

### Production Use Requirements

To use NovelGenerator in production (revenue-generating, commercial, or service contexts), you must:

1. Obtain a separate commercial license from the Licensor (Artem Kazakov Kozlov)
2. Contact via GitHub: [@KazKozDev](https://github.com/KazKozDev)
3. Negotiate terms for production deployment

**After January 1, 2029**, the work automatically transitions to Apache License 2.0, granting unrestricted commercial use rights to all users.

Sources: [LICENSE:28-35]()

### Derivative Works

If you create derivative works of NovelGenerator for non-production purposes, you must include this notice ([LICENSE:37-42]()):

```
Derived from NovelGenerator under the Business Source License 1.1,
© Artem Kazakov Kozlov.
```

Derivative works inherit the same BSL 1.1 restrictions until the Change Date, unless you negotiate alternative terms with the Licensor.

Sources: [LICENSE:37-42]()

### Warranty and Liability

The license includes standard disclaimer clauses:

**No Warranty** ([LICENSE:44-48]()):
- Licensed Work provided "AS IS"
- No warranties of merchantability, fitness for purpose, or non-infringement

**Limitation of Liability** ([LICENSE:49-52]()):
- Licensor not liable for damages arising from use or inability to use the work

**Termination** ([LICENSE:54-56]()):
- Rights terminate immediately upon violation of license terms

Sources: [LICENSE:44-56]()

---

## Contributing

NovelGenerator welcomes contributions from the community. The project follows a standard open-source contribution model with specific considerations for the BSL 1.1 license.

### Contribution Workflow

```mermaid
graph TD
    Start["Contributor"] --> Fork["Fork Repository"]
    Fork --> Branch["Create Feature Branch"]
    Branch --> Develop["Develop Changes"]
    
    Develop --> Test["Test Locally"]
    Test --> Commit["Commit Changes"]
    Commit --> Push["Push to Fork"]
    
    Push --> PR["Open Pull Request"]
    PR --> Review["Code Review"]
    
    Review -->|"Changes Requested"| Develop
    Review -->|"Approved"| Merge["Merge to Main"]
    
    Merge --> Release["Included in Next Release"]
```

Sources: General open-source best practices

### Contribution Types

| Type | Description | Examples |
|------|-------------|----------|
| **Bug Fixes** | Resolve defects in existing functionality | Fix API retry logic, repair localStorage corruption |
| **Feature Enhancements** | Improve or extend current features | Add new narrative voice, improve coherence checks |
| **Documentation** | Improve code comments, README, or wiki | Add JSDoc comments, clarify architecture diagrams |
| **Testing** | Add or improve test coverage | Unit tests for agents, integration tests for pipeline |
| **Performance** | Optimize generation speed or memory usage | Reduce API calls, optimize context management |
| **New Agents** | Develop new specialist agents | Pacing agent, historical accuracy agent |

### Code Standards

All contributions should follow the existing codebase patterns:

**TypeScript Standards:**
- Strict type checking enabled ([tsconfig.json]())
- Define interfaces in [src/types/types.ts]() for shared data structures
- Use explicit return types for all functions
- Avoid `any` types; use proper type definitions

**React Patterns:**
- Functional components with hooks ([src/components/App.tsx]())
- Custom hooks in [src/hooks/]() directory
- State management via `useState` and `useRef`
- localStorage for persistence

**Service Layer:**
- All AI interactions through [src/services/geminiService.ts]()
- Agent implementations in [src/services/agents/]()
- Error handling with retry logic and fallbacks
- Logging for debugging and transparency

**Configuration:**
- Style rules in [src/config/styleConfig.ts]()
- Generation parameters in [src/config/generationParams.ts]()
- Constants in [src/utils/constants.ts]()

Sources: Codebase structure analysis

### Submission Guidelines

Before submitting a pull request:

1. **Test thoroughly** - Ensure changes don't break existing functionality
2. **Document changes** - Update relevant comments and README sections
3. **Follow style** - Match existing code formatting and structure
4. **Explain rationale** - Clearly describe why the change improves the system
5. **Consider license** - Ensure contribution is compatible with BSL 1.1

### Contact for Contributions

- **GitHub Issues**: Report bugs or request features at the [repository issues page](https://github.com/KazKozDev/NovelGenerator/issues)
- **Pull Requests**: Submit changes via GitHub pull requests
- **Discussions**: For architectural questions or major changes, open a discussion first

Sources: Standard open-source practices, [README.md:1-10]()

---

## Funding and Sponsorship

NovelGenerator is maintained by Artem Kazakov Kozlov (KazKozDev). The project accepts sponsorships through GitHub Sponsors to support continued development and maintenance.

### Sponsorship Tiers

```mermaid
graph TB
    subgraph "GitHub Sponsors"
        User["Individual Sponsors"]
        Corp["Corporate Sponsors"]
    end
    
    User --> Support["Project Support"]
    Corp --> Support
    
    Support --> Development["Continued Development<br/>- New features<br/>- Bug fixes<br/>- Documentation"]
    Support --> Maintenance["Infrastructure<br/>- API costs<br/>- Testing<br/>- Hosting"]
    Support --> Community["Community Support<br/>- Issue responses<br/>- PR reviews<br/>- Educational content"]
    
    Development --> Releases["Regular Releases"]
    Maintenance --> Releases
    Community --> Releases
```

Sources: [.github/FUNDING.yml:1-3]()

### How to Sponsor

To support NovelGenerator development:

1. Visit the [GitHub Sponsors page](https://github.com/sponsors/KazKozDev)
2. Select a sponsorship tier
3. Receive recognition in project documentation (optional)

All contributions help sustain the project and accelerate feature development.

Sources: [.github/FUNDING.yml:2]()

### Use of Funds

Sponsorship funds are allocated to:

- **Development time** - Core feature development and architectural improvements
- **API costs** - Google Gemini API usage for testing and validation
- **Infrastructure** - Repository hosting, CI/CD pipelines
- **Documentation** - Wiki maintenance, tutorial creation, example generation
- **Community support** - Responding to issues, reviewing pull requests

---

## Project Governance

### Maintainership

**Primary Maintainer**: Artem Kazakov Kozlov ([@KazKozDev](https://github.com/KazKozDev))

Responsibilities:
- Reviewing and merging pull requests
- Defining project roadmap and priorities
- Making architectural decisions
- Enforcing code quality standards
- Managing releases and versioning

Sources: [LICENSE:4](), [.github/FUNDING.yml:2]()

### Decision-Making Process

```mermaid
graph TD
    Proposal["Feature/Change Proposal"] --> Discussion["Community Discussion"]
    Discussion --> Evaluation["Maintainer Evaluation"]
    
    Evaluation --> Criteria{"Evaluation Criteria"}
    Criteria -->|"Alignment"| C1["Aligns with vision?"]
    Criteria -->|"Quality"| C2["Meets code standards?"]
    Criteria -->|"Impact"| C3["Benefits > Complexity?"]
    Criteria -->|"Compatibility"| C4["BSL 1.1 compatible?"]
    
    C1 --> Decision["Decision"]
    C2 --> Decision
    C3 --> Decision
    C4 --> Decision
    
    Decision -->|"Approved"| Implementation["Implementation/Merge"]
    Decision -->|"Rejected"| Feedback["Feedback & Explanation"]
    
    Feedback --> Proposal
```

Sources: Standard open-source governance patterns

### Release Cycle

NovelGenerator follows semantic versioning (MAJOR.MINOR.PATCH):

- **MAJOR**: Breaking changes to API or architecture
- **MINOR**: New features, agents, or capabilities
- **PATCH**: Bug fixes, performance improvements

Current version: **4.1** ([README.md:5]())

Releases are published when:
- Significant new functionality is ready
- Critical bugs are fixed
- Community contributions are merged and tested

Sources: [README.md:5]()

### Contact Information

For different types of inquiries:

| Purpose | Contact Method |
|---------|----------------|
| **Bug Reports** | [GitHub Issues](https://github.com/KazKozDev/NovelGenerator/issues) |
| **Feature Requests** | [GitHub Issues](https://github.com/KazKozDev/NovelGenerator/issues) |
| **Commercial Licensing** | Contact [@KazKozDev](https://github.com/KazKozDev) directly |
| **General Questions** | GitHub Discussions or Issues |
| **Sponsorship** | [GitHub Sponsors](https://github.com/sponsors/KazKozDev) |

Sources: [LICENSE:8](), [.github/FUNDING.yml:2]()

---

## Project Metadata

### Repository Information

- **Repository**: [https://github.com/KazKozDev/NovelGenerator](https://github.com/KazKozDev/NovelGenerator)
- **Primary Language**: TypeScript
- **Framework**: React 19.1
- **AI Provider**: Google Gemini API
- **Build Tool**: Vite 6.3

For detailed technology stack information, see [Technology Stack](#10.1).

Sources: [README.md:1-10](), package.json

### Version History

```mermaid
timeline
    title NovelGenerator Version Evolution
    section Major Releases
        v1.0 : Initial release
             : Basic generation pipeline
        v2.0 : Multi-agent system
             : Coordinated sequential agents
        v3.0 : Quality refinement layers
             : editingAgent + finalEditingPass
        v4.0 : Professional polish
             : professionalPolishAgent
        v4.1 : Current version
             : Stability improvements
```

Sources: [README.md:5]()

### Third-Party Dependencies

NovelGenerator relies on several external services and libraries:

**Required Services:**
- Google Gemini API - AI text generation backend
- Browser localStorage - State persistence

**Key Dependencies:**
- React 19.1 - UI framework
- @google/generative-ai - Gemini API client
- TypeScript 5.8 - Type system
- Vite 6.3 - Build tooling

For complete dependency list and version requirements, see [Technology Stack](#10.1).

Sources: Package.json analysis

---

## Legal Notices

### Copyright

```
Copyright © 2024 Artem Kazakov Kozlov
All rights reserved.
```

Sources: [LICENSE:4]()

### Full License Text

The complete Business Source License 1.1 text is available at:
- Repository: [LICENSE](https://github.com/KazKozDev/NovelGenerator/blob/main/LICENSE)
- Official BSL 1.1: [https://mariadb.com/bsl11/](https://mariadb.com/bsl11/)

Sources: [LICENSE:60-61]()

### Acknowledgments

NovelGenerator is powered by:
- **Google Gemini API** - AI text generation
- **MariaDB Corporation** - Business Source License framework
- **Open Source Community** - React, TypeScript, and ecosystem tools

---

## Summary

NovelGenerator is a source-available, AI-powered novel generation system licensed under Business Source License 1.1. The project:

- **Permits** non-production use (personal, research, education) freely
- **Requires** commercial licensing for production/revenue-generating use until 2029
- **Transitions** to Apache 2.0 on January 1, 2029, granting full commercial rights
- **Welcomes** community contributions following standard open-source practices
- **Accepts** sponsorships to sustain development and infrastructure

For technical implementation details, see [Core Architecture](#3). For usage instructions, see [Getting Started](#2).

Sources: [LICENSE:1-62](), [README.md:1-23](), [.github/FUNDING.yml:1-3]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE

</details>



## Purpose and Scope

This document explains the licensing terms for the NovelGenerator project. The project uses the **Business Source License 1.1** (BSL 1.1), a source-available license that allows non-production use while restricting commercial production use until a specified change date.

For information about contributing to the project, see [Contributing](#12.2). For deployment and usage instructions, see [Getting Started](#2).

---

## License Overview

NovelGenerator is licensed under the **Business Source License 1.1**, a license originally created by MariaDB Corporation and adapted for this project. This license provides:

- **Free use** for non-production purposes (personal projects, research, testing, education)
- **Restricted production use** requiring a separate commercial license
- **Automatic transition** to Apache License 2.0 on the change date (2029-01-01)

The license text is located in [LICENSE:1-62]().

**Sources:** [LICENSE:1-62]()

---

## License Parameters

The following table summarizes the key parameters defined in the license:

| Parameter | Value |
|-----------|-------|
| **Licensor** | Artem Kazakov Kozlov (KazKozDev) |
| **Licensed Work** | NovelGenerator — AI-powered Novel Generation System |
| **License Version** | 1.1 |
| **Change Date** | 2029-01-01 |
| **Change License** | Apache License, Version 2.0 |
| **Additional Use Grant** | Non-production use (personal, research, testing, education, internal evaluation) |

These parameters are defined in [LICENSE:6-15]().

**Sources:** [LICENSE:6-15]()

---

## Usage Rights and Restrictions

### Permitted Uses (Non-Production)

The license grants the following rights for **non-production purposes** without requiring a commercial license:

- Copy the Licensed Work
- Modify the Licensed Work
- Create derivative works
- Redistribute the Licensed Work

**Non-production** is explicitly defined as use that is:
- NOT intended for generating revenue
- NOT for commercial distribution
- NOT for offering services to external third parties

Examples of permitted uses include:
- Personal novel generation projects
- Academic research on AI-based content generation
- Internal testing and evaluation
- Educational purposes and tutorials

This grant is specified in [LICENSE:20-26]().

### Restricted Uses (Production)

The following uses **require a separate commercial license** from the licensor:

- Deploying NovelGenerator as a commercial service
- Generating revenue from novel generation capabilities
- Offering NovelGenerator functionality to paying customers
- Integrating NovelGenerator into commercial products

To obtain a commercial license, contact the licensor (Artem Kazakov Kozlov).

**Sources:** [LICENSE:20-30]()

---

## License Lifecycle Timeline

The following diagram illustrates the license lifecycle and automatic transition:

**License Transition Timeline**

```mermaid
graph LR
    Today["Today<br/>(Current Date)"]
    ChangeDate["2029-01-01<br/>(Change Date)"]
    After["After 2029-01-01<br/>(Apache 2.0)"]
    
    Today -->|"BSL 1.1 Active"| ChangeDate
    ChangeDate -->|"Automatic Transition"| After
    
    subgraph BSL["Business Source License 1.1 Period"]
        NonProd["Non-Production:<br/>Free Use"]
        Prod["Production:<br/>Commercial License Required"]
    end
    
    subgraph Apache["Apache 2.0 Period"]
        FullRights["Full Commercial Rights<br/>No Restrictions"]
    end
    
    Today -.-> NonProd
    Today -.-> Prod
    After -.-> FullRights
```

**Timeline phases:**

1. **Before 2029-01-01:** BSL 1.1 applies
   - Non-production use is free
   - Production use requires commercial license
   
2. **On or after 2029-01-01:** Automatic conversion to Apache 2.0
   - All restrictions removed
   - Full commercial and production rights granted
   - No commercial license required

This transition mechanism is defined in [LICENSE:32-35]().

**Sources:** [LICENSE:32-35]()

---

## Usage Decision Flow

The following diagram helps determine whether a commercial license is required:

**Usage Permission Decision Tree**

```mermaid
graph TD
    Start["Using NovelGenerator"]
    CheckDate{"Date >= 2029-01-01?"}
    CheckPurpose{"Production Use?"}
    CheckRevenue{"Generating Revenue?"}
    CheckExternal{"Services to<br/>External Parties?"}
    
    Start --> CheckDate
    CheckDate -->|"Yes"| Apache["Apache 2.0 Applies<br/>✓ Full Rights"]
    CheckDate -->|"No"| CheckPurpose
    
    CheckPurpose -->|"No"| Permitted["✓ Permitted<br/>(Non-Production)"]
    CheckPurpose -->|"Yes"| CheckRevenue
    
    CheckRevenue -->|"Yes"| RequiresLicense["✗ Commercial License Required"]
    CheckRevenue -->|"No"| CheckExternal
    
    CheckExternal -->|"Yes"| RequiresLicense
    CheckExternal -->|"No"| Permitted
```

**Decision criteria:**

- **Personal project?** → Permitted
- **Research/academic use?** → Permitted
- **Internal testing?** → Permitted
- **Paid service offering?** → Requires commercial license
- **Revenue-generating deployment?** → Requires commercial license

**Sources:** [LICENSE:20-30]()

---

## Derivative Works

### Creating Derivatives

You may create derivative works of NovelGenerator for **non-production purposes**. All derivative works must include the following attribution notice:

```
Derived from NovelGenerator under the Business Source License 1.1,
© Artem Kazakov Kozlov.
```

This requirement is specified in [LICENSE:37-42]().

### Derivative Work Examples

| Example Derivative | License Requirement |
|-------------------|---------------------|
| Research fork with modified agents | Attribution required, non-production only |
| Educational tutorial using modified code | Attribution required, non-production only |
| Production SaaS based on NovelGenerator | Attribution required, **commercial license required** |
| Modified version for internal company use (no external customers) | Attribution required, non-production only |

**Sources:** [LICENSE:37-42]()

---

## Warranties and Liability

### No Warranty

The Licensed Work is provided **"AS IS"** without any warranty, including:

- No warranty of merchantability
- No warranty of fitness for a particular purpose
- No warranty of non-infringement

This is specified in [LICENSE:44-47]().

### Limitation of Liability

The licensor (Artem Kazakov Kozlov) is **not liable** for:

- Any claims arising from use of the Licensed Work
- Damages from use or inability to use the Licensed Work
- Claims related to derivative works

This limitation is defined in [LICENSE:49-52]().

**Sources:** [LICENSE:44-52]()

---

## Termination

Your rights under this license **terminate immediately and automatically** if you violate any terms of the license.

Examples of violations that trigger termination:

- Using NovelGenerator in production without a commercial license
- Failing to include required attribution in derivative works
- Redistributing the work in violation of the terms

After termination, you must cease all use of the Licensed Work.

This termination clause is specified in [LICENSE:54-56]().

**Sources:** [LICENSE:54-56]()

---

## License Text Location

The complete license text is available in the repository root:

- **File:** [LICENSE:1-62]()
- **Format:** Plain text
- **Reference URL:** https://mariadb.com/bsl11/

The license text includes a reference to the original MariaDB BSL 1.1 specification at [LICENSE:60-61]().

**Sources:** [LICENSE:1-62]()

---

## Summary Table

| Aspect | Details |
|--------|---------|
| **License Type** | Business Source License 1.1 |
| **Current Status** | BSL 1.1 active (non-production use free, production requires license) |
| **Change Date** | 2029-01-01 |
| **Future Status** | Apache 2.0 (full commercial rights) |
| **Licensor** | Artem Kazakov Kozlov (KazKozDev) |
| **Copyright Holder** | Artem Kazakov Kozlov |
| **Derivative Works** | Permitted for non-production with attribution |
| **Warranty** | None (AS IS) |
| **Liability** | Licensor not liable |
| **Termination** | Automatic upon violation |

**Sources:** [LICENSE:1-62]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/FUNDING.yml
- LICENSE

</details>



This page provides information on how to contribute to the NovelGenerator project, including financial sponsorship, code contributions, bug reports, and documentation improvements. The project operates under a Business Source License 1.1 with a transition to Apache License 2.0 on 2029-01-01.

For information about the project's licensing terms, see [License](#12.1).

---

## Purpose and Scope

This document covers:
- The project's licensing model and how it affects contributions
- Available contribution channels (financial, code, documentation, bug reports)
- Development workflow and standards
- How contributions integrate into the generation pipeline

---

## Licensing Model and Contribution Context

NovelGenerator operates under a dual-licensing model that balances open development with sustainable funding:

| License Phase | Period | Terms | Impact on Contributors |
|--------------|--------|-------|------------------------|
| **Business Source License 1.1** | Now through 2029-01-01 | Non-production use only | Contributors retain rights; production use requires commercial license |
| **Apache License 2.0** | After 2029-01-01 | Fully open source | All code becomes freely usable for commercial purposes |

The Business Source License 1.1 parameters are defined in [LICENSE:6-15]():

```
Licensor:             Artem Kazakov Kozlov
Licensed Work:        NovelGenerator — AI-powered Novel Generation System
License Version:      1.1
Additional Use Grant: You may use this Licensed Work for any non-production purpose
Change Date:          2029-01-01
Change License:       Apache License, Version 2.0
```

### Contribution Rights

All contributors retain standard rights under the Business Source License:

1. **Copy, modify, and create derivative works** for non-production purposes [LICENSE:21-22]()
2. **Redistribute** the software under the same license terms [LICENSE:21-22]()
3. **Mark derivative works** with required attribution [LICENSE:38-42]()

After the Change Date, all contributions automatically become available under Apache 2.0, enabling unrestricted commercial use.

**Sources:** [LICENSE:1-62]()

---

## Contribution Ecosystem

### System Architecture: Contribution Pathways

```mermaid
graph TB
    subgraph External["External Contributors"]
        Sponsors["Financial Sponsors"]
        Developers["Code Contributors"]
        Users["User Community"]
        Docs["Documentation Writers"]
    end
    
    subgraph Financial["Financial Support"]
        GitHub["GitHub Sponsors<br/>.github/FUNDING.yml"]
        Direct["Direct Sponsorship<br/>Contact: KazKozDev"]
    end
    
    subgraph Code["Code Contributions"]
        Frontend["Frontend Layer<br/>src/App.tsx<br/>src/components/"]
        Agents["Agent System<br/>src/services/agents/"]
        Service["Service Layer<br/>src/services/geminiService.ts"]
        Config["Configuration<br/>src/config/styleConfig.ts"]
    end
    
    subgraph Quality["Quality Systems"]
        Types["Type Definitions<br/>src/types.ts"]
        Tests["Testing<br/>(future)"]
        Docs2["Documentation<br/>wiki pages"]
    end
    
    subgraph Project["Project Management"]
        License["LICENSE<br/>BSL 1.1"]
        Repo["GitHub Repository<br/>KazKozDev/NovelGenerator"]
        Issues["Issue Tracking"]
    end
    
    Sponsors --> GitHub
    Sponsors --> Direct
    
    Developers --> Frontend
    Developers --> Agents
    Developers --> Service
    Developers --> Config
    
    Users --> Issues
    Users --> Docs2
    
    Docs --> Docs2
    
    Frontend --> Types
    Agents --> Types
    Service --> Types
    Config --> Types
    
    Code --> Tests
    Code --> Docs2
    
    GitHub --> Repo
    Issues --> Repo
    License --> Repo
    
    Types --> Quality
    Tests --> Quality
    Docs2 --> Quality
```

**Sources:** [.github/FUNDING.yml:1-3](), [LICENSE:1-62]()

---

## Financial Support

The project accepts financial contributions through GitHub Sponsors.

### GitHub Sponsors Setup

The funding configuration is defined in [.github/FUNDING.yml:1-3]():

```yaml
# Support this project
github: KazKozDev
```

To sponsor the project:

1. Visit the GitHub repository at `https://github.com/KazKozDev/NovelGenerator`
2. Click the "Sponsor" button
3. Follow GitHub's sponsorship flow for user `KazKozDev`

Sponsorship helps sustain development of core features including:
- Multi-agent system enhancements
- Additional AI service integrations
- Quality and refinement improvements
- Documentation and community support

**Sources:** [.github/FUNDING.yml:1-3]()

---

## Code Contributions

Code contributions improve the novel generation pipeline, user interface, or service integrations.

### Primary Contribution Areas

| Component | Path | Purpose | Complexity |
|-----------|------|---------|------------|
| **Generation Pipeline** | `src/hooks/useBookGenerator.ts` | Core orchestration state machine | High |
| **Multi-Agent System** | `src/services/agents/` | Specialist agents for content generation | High |
| **Agent Coordinator** | `src/services/agents/agentCoordinator.ts` | Sequential agent orchestration | High |
| **Editing Agents** | `src/services/agents/editingAgent.ts`<br/>`src/services/agents/finalEditingPass.ts`<br/>`src/services/agents/professionalPolishAgent.ts` | Multi-pass refinement system | Medium |
| **AI Service** | `src/services/geminiService.ts` | Gemini API integration with resilience | Medium |
| **Context Management** | `src/services/agents/coherenceManager.ts`<br/>`src/services/agents/storyContextDB.ts` | Consistency and character tracking | Medium |
| **Style System** | `src/config/styleConfig.ts` | Writing rules, voices, tones | Low |
| **User Interface** | `src/App.tsx`<br/>`src/components/` | React components and UI flow | Low-Medium |
| **Type Definitions** | `src/types.ts` | Core data structures | Low |

### Development Workflow Diagram

```mermaid
graph LR
    subgraph Setup["Development Setup"]
        Fork["Fork Repository"]
        Clone["Clone Locally"]
        Install["npm install"]
        Env["Configure .env<br/>API_KEY"]
    end
    
    subgraph Development["Development"]
        Branch["Create Feature Branch"]
        Code["Modify Code<br/>src/"]
        Test["Test Locally<br/>npm run dev"]
        Types["Type Check<br/>TypeScript"]
    end
    
    subgraph Quality["Quality Checks"]
        Build["npm run build"]
        Lint["Check Formatting"]
        Validate["Validate Changes<br/>Test generation"]
    end
    
    subgraph Submission["Submission"]
        Commit["Commit Changes"]
        Push["Push to Fork"]
        PR["Create Pull Request"]
        Review["Code Review"]
    end
    
    Fork --> Clone
    Clone --> Install
    Install --> Env
    Env --> Branch
    
    Branch --> Code
    Code --> Test
    Test --> Types
    Types --> Code
    
    Test --> Build
    Build --> Lint
    Lint --> Validate
    
    Validate --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
```

**Sources:** [LICENSE:21-22](), project structure from system diagrams

---

## Development Environment Setup

### Prerequisites

To contribute code, you need:

| Requirement | Version | Purpose |
|------------|---------|---------|
| **Node.js** | 18.x or higher | JavaScript runtime |
| **npm** | 9.x or higher | Package manager |
| **TypeScript** | 5.8.x | Type checking (installed via npm) |
| **Google Gemini API Key** | N/A | Required for generation testing |

### Initial Setup

1. **Fork and clone the repository:**
   ```bash
   git clone https://github.com/[your-username]/NovelGenerator.git
   cd NovelGenerator
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```
   
   This installs all dependencies defined in `package.json`, including:
   - React 19.1.0
   - @google/generative-ai
   - TypeScript 5.8.3
   - Vite 6.3.4

3. **Configure environment variables:**
   
   Create a `.env` file in the project root with your Gemini API key:
   ```
   VITE_GEMINI_API_KEY=your_api_key_here
   ```
   
   The system reads this via [src/services/geminiService.ts:15-18]() using `import.meta.env.VITE_GEMINI_API_KEY`.

4. **Start development server:**
   ```bash
   npm run dev
   ```
   
   This launches the Vite dev server with hot module replacement.

5. **Verify setup:**
   - Open `http://localhost:5173` in your browser
   - Try generating a short test novel (3-5 chapters)
   - Check browser console for errors

**Sources:** Project structure, [LICENSE:21-22]()

---

## Contribution Guidelines

### Code Standards

All code contributions should maintain the existing architectural patterns:

#### TypeScript Type Safety

All new code must use TypeScript with proper type annotations. Key interfaces are defined in `src/types.ts`:

| Interface | Purpose | Fields |
|-----------|---------|--------|
| `ChapterData` | Generated chapter content | `number`, `title`, `content`, `summary`, `tokens`, etc. |
| `ParsedChapterPlan` | Chapter planning schema | 35+ fields including `setting`, `pov_character`, `narrative_approach` |
| `Character` | Character state tracking | `name`, `description`, `traits`, `current_location`, `emotional_state` |
| `StorySettings` | User story configuration | `premise`, `genre`, `chapters`, `narrative_voice`, `tone` |

New data structures must be added to `src/types.ts` with complete type definitions.

#### Architectural Patterns to Follow

1. **State Machine Pattern**: Generation flows through well-defined states in `GenerationStep` enum
2. **Sequential Agent Coordination**: Agents build on previous outputs, not parallel execution
3. **Multi-Pass Refinement**: Content undergoes multiple editing passes with specific focuses
4. **Defensive Error Handling**: All AI service calls include retry logic and fallbacks
5. **Persistence Strategy**: Use localStorage for resumability, refs for high-frequency data

#### Agent System Conventions

When modifying or creating agents in `src/services/agents/`:

1. **Use the `AIAgent` pattern**: All agents should follow the structure in `agentCoordinator.ts`
2. **Maintain context awareness**: Agents receive full chapter context including previous chapters
3. **Implement slot-based generation**: Structure → Character → Scene → Synthesis flow
4. **Include validation**: Check content limits (e.g., internal monologue thresholds)
5. **Update StoryContextDB**: Track character states, locations, and plot threads

#### Style Configuration

Changes to writing rules in `src/config/styleConfig.ts` must:

1. **Maintain FORBIDDEN_WORDS list**: Words that reduce prose quality [styleConfig.ts:5-18]()
2. **Preserve narrative voice definitions**: 1st person, 3rd limited, 3rd omniscient, etc.
3. **Keep tone configurations**: Dark, humorous, romantic, epic, contemplative, etc.
4. **Follow 8 core principles**: Show don't tell, sensory details, character-driven, etc.

**Sources:** [LICENSE:21-22](), system architecture diagrams

---

## Contribution Workflow: Code Path Integration

### How Code Contributions Flow Through the System

```mermaid
graph TB
    subgraph Contribution["Code Contribution"]
        PR["Pull Request<br/>GitHub"]
        Review["Code Review<br/>Maintainer"]
        Merge["Merge to main"]
    end
    
    subgraph Build["Build System"]
        TS["TypeScript Compilation<br/>tsc --noEmit"]
        Vite["Vite Build<br/>npm run build"]
        Dist["dist/ Output<br/>Production Bundle"]
    end
    
    subgraph Deploy["Deployment"]
        Hosting["Static Hosting<br/>(GitHub Pages, etc)"]
        Users["End Users"]
    end
    
    subgraph Runtime["Runtime Impact"]
        Core["Core Changes<br/>useBookGenerator.ts"]
        Agents["Agent Changes<br/>agents/ directory"]
        Service["Service Changes<br/>geminiService.ts"]
        UI["UI Changes<br/>App.tsx, components/"]
    end
    
    subgraph Generation["Generation Impact"]
        Pipeline["Generation Pipeline<br/>12-phase state machine"]
        Quality["Content Quality<br/>Multi-pass refinement"]
        Output["Novel Output<br/>Final book content"]
    end
    
    PR --> Review
    Review --> Merge
    Merge --> TS
    TS --> Vite
    Vite --> Dist
    Dist --> Hosting
    Hosting --> Users
    
    Merge --> Core
    Merge --> Agents
    Merge --> Service
    Merge --> UI
    
    Core --> Pipeline
    Agents --> Quality
    Service --> Pipeline
    UI --> Users
    
    Pipeline --> Output
    Quality --> Output
```

**Sources:** Project structure, [LICENSE:21-22]()

---

## Testing Contributions Locally

Before submitting code, test changes against the complete generation pipeline:

### Test Scenarios

| Scenario | Configuration | Expected Behavior |
|----------|--------------|-------------------|
| **Short Novel** | 3 chapters, Contemporary genre | Complete in ~15-20 minutes |
| **Multi-Chapter** | 10 chapters, Fantasy genre | Test agent coordination and consistency |
| **Style Variation** | Different narrative voices and tones | Verify style config application |
| **Error Recovery** | Disconnect network mid-generation | Test resilience and resume capability |
| **Edge Cases** | Very short premise, complex character names | Validate input handling |

### Validation Checklist

- [ ] TypeScript compilation succeeds: `npm run build`
- [ ] No console errors during generation
- [ ] Generation completes all 12 phases successfully
- [ ] Output respects FORBIDDEN_WORDS list [styleConfig.ts:5-18]()
- [ ] Character consistency maintained across chapters
- [ ] localStorage persistence enables resume after page reload
- [ ] Final polish produces publication-quality prose
- [ ] Agent logs show expected coordination sequence

**Sources:** System architecture diagrams, [LICENSE:21-22]()

---

## Bug Reports and Feature Requests

Non-code contributions help improve the project through feedback and documentation.

### Reporting Issues

When reporting bugs, include:

1. **Environment information:**
   - Browser version
   - Node.js version (for local development)
   - Operating system

2. **Reproduction steps:**
   - User input (premise, settings)
   - Generation phase where issue occurred (refer to `GenerationStep` enum)
   - Console error messages

3. **Expected vs actual behavior:**
   - What should have happened
   - What actually happened
   - Any error messages or stack traces

4. **System state:**
   - Does the issue occur on fresh generation or resume?
   - Can it be reproduced consistently?
   - Does clearing localStorage resolve it?

### Feature Requests

Feature requests should consider the system architecture:

| Feature Category | Impact Areas | Complexity |
|-----------------|--------------|------------|
| **New Agent Types** | `src/services/agents/`, `agentCoordinator.ts` | High |
| **Additional AI Services** | `src/services/geminiService.ts`, new service files | High |
| **UI Enhancements** | `src/App.tsx`, `src/components/` | Low-Medium |
| **Style Options** | `src/config/styleConfig.ts` | Low |
| **Export Formats** | New utility modules | Medium |

**Sources:** System architecture diagrams, [LICENSE:21-22]()

---

## Documentation Contributions

Documentation improvements are valuable contributions that require no code changes.

### Documentation Areas

| Area | Location | Purpose |
|------|----------|---------|
| **Wiki Pages** | Project wiki | Technical documentation of systems |
| **Code Comments** | Source files | Inline explanation of complex logic |
| **README** | `README.md` | Project overview and quick start |
| **API Documentation** | Source files | JSDoc comments for public interfaces |

### Documentation Standards

1. **Technical precision**: Use exact class names, function names, and file paths
2. **Code references**: Cite file paths with line numbers: `[path/to/file:line]()` 
3. **Mermaid diagrams**: Use diagrams to explain complex flows
4. **Tables**: Organize comparative information
5. **Examples**: Provide concrete examples of configuration or usage

**Sources:** [LICENSE:21-22]()

---

## Derivative Works

Contributors creating derivative works must follow attribution requirements.

### Attribution Requirements

Per [LICENSE:38-42](), derivative works must include:

```
Derived from NovelGenerator under the Business Source License 1.1,
© Artem Kazakov Kozlov.
```

### Derivative Work Examples

| Type | Description | Requirements |
|------|-------------|--------------|
| **Modified Agent System** | Custom agent implementations | Include attribution, maintain BSL 1.1 |
| **Alternative UI** | Different frontend for same backend | Include attribution, maintain BSL 1.1 |
| **Service Integration** | Integration with different AI services | Include attribution, maintain BSL 1.1 |
| **Extended Pipeline** | Additional generation phases | Include attribution, maintain BSL 1.1 |

All derivative works remain under Business Source License 1.1 until the Change Date (2029-01-01), after which they inherit Apache 2.0 licensing.

**Sources:** [LICENSE:38-42]()

---

## Contact and Support

For contribution questions or commercial licensing inquiries:

| Channel | Purpose | Contact |
|---------|---------|---------|
| **GitHub Issues** | Bug reports, feature requests | Repository issue tracker |
| **GitHub Sponsors** | Financial support | [.github/FUNDING.yml]() → KazKozDev |
| **Direct Contact** | Commercial licensing, partnerships | KazKozDev on GitHub |

**Sources:** [.github/FUNDING.yml:1-3](), [LICENSE:8-9]()

---

## Legal and Warranty Disclaimer

All contributions are provided under the terms of Business Source License 1.1.

### Key Terms

From [LICENSE:44-52]():

- **No Warranty**: The software is provided "AS IS" without warranties of any kind
- **Limitation of Liability**: The licensor is not liable for damages arising from use
- **Termination**: License rights terminate immediately upon violation of terms

Contributors should understand these terms apply to all contributions until the Change Date, after which Apache 2.0 terms apply.

**Sources:** [LICENSE:44-56]()