<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 1 Overview · fetched 2026-11-12 -->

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

