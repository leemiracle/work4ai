<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 2 Getting Started · fetched 2026-11-12 -->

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

