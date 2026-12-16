<!-- source: DeepWiki mcp.deepwiki.com · repo abi/screenshot-to-code · page 4 Frontend Architecture · fetched 2026-11-16 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/UpdateImageUpload.tsx](frontend/src/components/UpdateImageUpload.tsx)
- [frontend/src/components/commits/types.ts](frontend/src/components/commits/types.ts)
- [frontend/src/components/commits/utils.ts](frontend/src/components/commits/utils.ts)
- [frontend/src/components/sidebar/Sidebar.tsx](frontend/src/components/sidebar/Sidebar.tsx)
- [frontend/src/components/variants/Variants.tsx](frontend/src/components/variants/Variants.tsx)
- [frontend/src/store/app-store.ts](frontend/src/store/app-store.ts)
- [frontend/src/store/project-store.ts](frontend/src/store/project-store.ts)
- [frontend/src/types.ts](frontend/src/types.ts)

</details>



This document provides a comprehensive overview of the frontend architecture of the Screenshot-to-Code application. It outlines the component structure, state management approach, user interface flow, and version control system used to manage code generation and updates.

The frontend is built using React and TypeScript, with Zustand for state management. This documentation focuses on the client-side implementation; for information about the backend integration, see [System Architecture](#2).

## Core Architecture Overview

The frontend architecture follows a component-based structure with centralized state management. The application manages various states to handle the code generation workflow, from screenshot upload to code editing and refinement.

```mermaid
flowchart TD
    subgraph "Application State Lifecycle"
        INITIAL["INITIAL: Upload UI"] --> CODING["CODING: Processing"]
        CODING --> CODE_READY["CODE_READY: Preview UI"]
        CODE_READY --> CODING
    end

    subgraph "Core Components"
        App["App Component"] --> StartPane["StartPane: Screenshot Upload & Import"]
        App --> PreviewPane["PreviewPane: Generated Code Display"]
        App --> Sidebar["Sidebar: Updates & History"]
    end

    subgraph "State Management"
        AppStore["useAppStore: Application State"] 
        ProjectStore["useProjectStore: Code & History"]
    end

    App --> AppStore
    App --> ProjectStore
```

Sources: [frontend/src/App.tsx:27-394](), [frontend/src/types.ts:22-26]()

## Component Structure

The frontend consists of three main sections that are conditionally rendered based on the application state:

1. **StartPane**: Displayed when the application is in the INITIAL state, allowing users to upload screenshots, import code, or provide URLs.
2. **PreviewPane**: Shown during CODING and CODE_READY states, displaying the generated code and preview.
3. **Sidebar**: Appears alongside the PreviewPane, providing access to update instructions, version history, and code variants.

```mermaid
flowchart TD
    App["App Component"] --> Header["Header with Settings"]
    App --> MainContent["Main Content"]

    MainContent --> |AppState.INITIAL| StartPane["StartPane"]
    MainContent --> |AppState.CODING or CODE_READY| PreviewArea["Preview Area"]

    StartPane --> ImageUpload["Image Upload"]
    StartPane --> UrlInput["URL Input"]
    StartPane --> ImportCode["Import Code"]

    PreviewArea --> PreviewPane["PreviewPane"]
    PreviewArea --> Sidebar["Sidebar"]

    Sidebar --> UpdateInterface["Update Instructions"]
    Sidebar --> Variants["Code Variants"]
    Sidebar --> History["Version History"]
    Sidebar --> Controls["Controls (Reset/Regenerate)"]
```

Sources: [frontend/src/App.tsx:338-391]()

## State Management

The application uses Zustand for state management, with two main stores:

1. **AppStore**: Manages the application state, update instructions, and select/edit mode
2. **ProjectStore**: Manages project-related data, including commits, code variants, and execution consoles

### AppStore Structure

The AppStore handles the overall application state, including the current mode (INITIAL, CODING, CODE_READY) and UI-related functionality.

### ProjectStore Structure

The ProjectStore maintains the project's code history, variants, and execution state. It follows a commit-based approach for tracking changes.

```mermaid
classDiagram
    class AppStore {
        appState: AppState
        updateInstruction: string
        isInSelectAndEditMode: boolean
        selectedElement: HTMLElement | null
        setAppState()
        setUpdateInstruction()
        enableInSelectAndEditMode()
        disableInSelectAndEditMode()
    }

    class ProjectStore {
        inputMode: "image" | "video"
        isImportedFromCode: boolean
        referenceImages: string[]
        commits: Record~string, Commit~
        head: CommitHash | null
        executionConsoles: Record~number, string[]~
        addCommit()
        removeCommit()
        appendCommitCode()
        setCommitCode()
        setHead()
    }

    class Commit {
        hash: CommitHash
        parentHash: CommitHash | null
        dateCreated: Date
        isCommitted: boolean
        variants: Variant[]
        selectedVariantIndex: number
        type: "ai_create" | "ai_edit" | "code_create"
    }

    class Variant {
        code: string
    }

    ProjectStore --> Commit: contains
    Commit --> Variant: contains
```

Sources: [frontend/src/store/project-store.ts:4-149](), [frontend/src/components/commits/types.ts:1-37]()

## State Transition Flow

The application transitions between states as users upload screenshots, generate code, and request updates. The following diagram shows the key state transitions and their triggers:

```mermaid
stateDiagram-v2
    [*] --> INITIAL
    INITIAL --> CODING: Upload screenshot/URL
    INITIAL --> CODE_READY: Import code
    CODING --> CODE_READY: Code generation complete
    CODE_READY --> CODING: Request code update
    CODING --> INITIAL: Cancel/Error
    CODE_READY --> INITIAL: Reset
```

Sources: [frontend/src/App.tsx:109-166](), [frontend/src/App.tsx:231-297]()

## Code Generation and Update Flow

When a user uploads a screenshot or provides a URL, the frontend initiates the code generation process through a series of function calls and state updates.

```mermaid
sequenceDiagram
    participant User
    participant Components
    participant AppStore
    participant ProjectStore
    participant WebSocket

    User->>Components: Upload screenshot
    Components->>ProjectStore: setReferenceImages()
    Components->>AppStore: setAppState(CODING)
    Components->>ProjectStore: createCommit()
    Components->>ProjectStore: addCommit()
    Components->>ProjectStore: setHead()
    Components->>WebSocket: generateCode()

    WebSocket-->>ProjectStore: appendCommitCode()
    WebSocket-->>ProjectStore: appendExecutionConsole()
    WebSocket-->>AppStore: setAppState(CODE_READY)

    User->>Components: Enter update instruction
    Components->>AppStore: setUpdateInstruction()
    Components->>AppStore: setAppState(CODING)
    Components->>ProjectStore: createCommit()
    Components->>ProjectStore: addCommit()
    Components->>ProjectStore: setHead()
    Components->>WebSocket: generateCode()
```

Sources: [frontend/src/App.tsx:168-228](), [frontend/src/App.tsx:231-297]()

## Version Control System

The Screenshot-to-Code application implements a Git-like version control system to track changes to the generated code. This system is built around the concept of commits, which represent snapshots of the code at different points in time.

### Commit Structure

Each commit contains:
- A unique hash identifier
- Reference to its parent commit (or null for the initial commit)
- Creation timestamp
- Flag indicating whether it's committed (finalized)
- Array of code variants
- Selected variant index
- Type of commit (ai_create, ai_edit, code_create)

```mermaid
flowchart LR
    subgraph "Commit History Structure"
        C1["Commit (ai_create)"] --> C2["Commit (ai_edit)"]
        C2 --> C3["Commit (ai_edit)"]
    end

    subgraph "Commit Details"
        Commit["Commit"] --> Hash["hash: string"]
        Commit --> ParentHash["parentHash: string"]
        Commit --> Type["type: ai_create|ai_edit|code_create"]
        Commit --> Variants["variants: Array of code versions"]
        Commit --> SelectedVariant["selectedVariantIndex: number"]
        Commit --> IsCommitted["isCommitted: boolean"]
    end
```

Sources: [frontend/src/components/commits/types.ts:1-37](), [frontend/src/components/commits/utils.ts:1-32]()

### Variants Management

The system supports generating multiple versions (variants) of code for the same input, allowing users to select their preferred implementation.

```mermaid
flowchart TD
    Commit["Current Commit"] --> Variant1["Variant 1"]
    Commit --> Variant2["Variant 2"]

    Variant1 --> |User selects| SelectedVariant["Selected Variant"]
    Variant2 --> |User selects| SelectedVariant

    SelectedVariant --> |Updates| NextCommit["Next Commit"]
```

Sources: [frontend/src/components/variants/Variants.tsx:1-43](), [frontend/src/store/project-store.ts:114-132]()

## User Interface Components

The application's UI is divided into distinct components that serve specific purposes in the workflow:

### StartPane

The StartPane is displayed when the application is in the INITIAL state. It provides options for:
- Uploading a screenshot
- Entering a URL
- Importing existing code

### PreviewPane

The PreviewPane displays the generated code and its rendered output. It includes:
- Code editor with syntax highlighting
- Visual preview of the rendered HTML
- Controls for code manipulation

### Sidebar

The Sidebar provides tools for code refinement and history navigation:
- Update instruction input
- Variant selection
- Version history navigation
- Controls for regeneration and reset

## Data Flow and State Updates

The application's data flow follows a unidirectional pattern, where user actions trigger state updates that propagate to the UI:

```mermaid
flowchart LR
    UserAction["User Action"] --> StoreUpdate["Store Update"]
    StoreUpdate --> UIUpdate["UI Update"]
    UIUpdate --> CodeGeneration["Code Generation"]
    CodeGeneration --> StoreUpdate
```

The key functions that manage this flow include:

- `doCreate`: Handles initial code generation from screenshots
- `doUpdate`: Processes user update instructions
- `doGenerateCode`: Common code generation interface
- `appendCommitCode`/`setCommitCode`: Updates code in the store
- `setAppState`: Updates the application state

Sources: [frontend/src/App.tsx:231-297](), [frontend/src/App.tsx:168-228]()

## Settings Management

The application maintains user settings through the `usePersistedState` hook, allowing preferences to persist across sessions. Settings include:

- API keys for various AI providers
- Selected code generation stack
- Code editor theme
- Image generation preferences
- Model selection

These settings are accessed and modified through the SettingsDialog component.

Sources: [frontend/src/App.tsx:60-73]()

## Technical Implementation

The frontend is built using the following technologies:

| Technology | Purpose |
|------------|---------|
| React      | UI library |
| TypeScript | Type-safe JavaScript |
| Zustand    | State management |
| WebSockets | Real-time communication with backend |
| CodeMirror | Code editor |
| TailwindCSS| Styling |

Sources: [frontend/package.json:15-51]()

## Conclusion

The Screenshot-to-Code frontend architecture employs a component-based structure with centralized state management to create a seamless user experience for converting screenshots to code. The application's state system, version control mechanism, and real-time code generation capabilities allow for an interactive and iterative development process.

---

