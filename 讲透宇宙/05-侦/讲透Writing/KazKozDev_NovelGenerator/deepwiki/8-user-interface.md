<!-- source: DeepWiki mcp.deepwiki.com · repo KazKozDev/NovelGenerator · page 8 User Interface · fetched 2026-11-12 -->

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

