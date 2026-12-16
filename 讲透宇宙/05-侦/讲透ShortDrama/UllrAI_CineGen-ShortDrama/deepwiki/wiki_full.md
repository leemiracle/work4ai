# Page: CineGen AI Director — Overview

# CineGen AI Director — Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_EN.md
- UI.png

</details>



**CineGen AI Director** is a professional productivity suite designed for the production of **AI Motion Comics**, **Webtoons**, and **Video Animatics**. Unlike traditional "stochastic" or "slot-machine" AI video generators, CineGen implements a structured, industrial workflow to ensure visual consistency and directorial control.

The system is built as a high-performance, frontend-only React 19 application that leverages Google’s Gemini 2.5 and Veo models to transform raw narratives into production-ready video assets [README.md:9-14]().

## Core Philosophy: Script-to-Asset-to-Keyframe

The fundamental design of CineGen moves away from simple text-to-video prompting. Instead, it follows a rigorous production pipeline that anchors every generation to a central source of truth [README_EN.md:14-15]().

1.  **Script-to-Asset**: Narratives are first decomposed into structured data. Characters and locations are then "cast" by generating reference assets that serve as visual anchors for all subsequent shots [README.md:27-37]().
2.  **Asset-to-Keyframe**: Instead of generating video blindly, the system generates precise **Keyframes** (Start and End frames). These frames are strictly constrained by the reference assets to maintain character and scene consistency [README.md:18-24]().
3.  **Keyframe-Driven Motion**: Video is generated through interpolation between keyframes or Image-to-Video (I2V) transformation using the `veo-3.1-fast-generate-preview` model [README.md:44-57]().

For a deep dive into these principles, see [Core Concepts and Terminology](#1.2).

## The Four Production Phases

The application orchestrates the creative process through four sequential stages, managed by the `ProjectState.stage` property [README.md:25-50]().

| Phase | Name | Primary Responsibility | Key Code Entities |
| :--- | :--- | :--- | :--- |
| **01** | **Script & Storyboard** | Narrative ingestion and shot breakdown. | `StageScript.tsx`, `parseScriptToData` |
| **02** | **Assets & Casting** | Character design, wardrobe, and scene concepts. | `StageAssets.tsx`, `WardrobeModal.tsx` |
| **03** | **Director Workbench** | Keyframe generation and video synthesis. | `StageDirector.tsx`, `generateVideo` |
| **04** | **Export & Rendering** | Sequence assembly and asset packaging. | `StageExport.tsx`, `SequenceMap.tsx` |

For detailed documentation on each phase, see [Production Pipeline — The Four Phases](#3).

## System Context & AI Integration

CineGen functions as a multi-agent system where different AI models handle specific cognitive or generative tasks. The logic is centralized in the `geminiService.ts` layer.

### Logical to Generative Mapping
The following diagram illustrates how natural language inputs are transformed into code-managed entities via specific AI agents.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Story/Novel Text"]
        B["Visual Descriptions"]
    end

    subgraph "Code Entity Space (types.ts)"
        C["ProjectState.scriptData"]
        D["Character / CharacterVariation"]
        E["Shot.keyframes"]
        F["Shot.interval.videoUrl"]
    end

    subgraph "AI Agents (geminiService.ts)"
        Agent1["Agent 1: parseScriptToData"]
        Agent4["Agent 4: generateImage (Character)"]
        Agent6["Agent 6: generateImage (Keyframe)"]
        Agent8["Agent 8: generateVideo (Veo)"]
    end

    A --> Agent1
    Agent1 --> C
    C --> Agent4
    Agent4 --> D
    D --> Agent6
    Agent6 --> E
    E --> Agent8
    Agent8 --> F
```
**Sources:** [README.md:54-58](), [README_EN.md:52-57]()

### Data Flow and Persistence
CineGen is a "privacy-first" application. It does not use a traditional backend; instead, it persists all project data locally in the user's browser.

```mermaid
graph LR
    subgraph "UI Layer"
        App["App.tsx (Root State)"]
        UI["React Components"]
    end

    subgraph "Persistence Layer"
        DB["CineGenDB (IndexedDB)"]
        SS["storageService.ts"]
    end

    subgraph "External Services"
        GAI["Google Generative AI API"]
    end

    UI -- "updateProject()" --> App
    App -- "debounced auto-save" --> SS
    SS -- "saveProjectToDB()" --> DB
    App -- "API Requests" --> GAI
    GAI -- "Base64/Binary URIs" --> App
```
**Sources:** [README.md:58-59](), [README_EN.md:57]()

## Navigation and Setup

To begin using or developing for the CineGen AI Director, follow these steps:

1.  **Deployment**: The system requires a Google Gemini API Key with access to Flash 2.5 and Veo 3.1.
2.  **Installation**: Run the Vite development server to launch the SPA.
3.  **Project Creation**: Use the Dashboard to initialize a new project, which creates a `ProjectState` object in IndexedDB.

For step-by-step instructions, see [Getting Started](#1.1).

---
**Sources:**
- [README.md:9-59]()
- [README_EN.md:12-57]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- index.html
- package.json
- vite.config.ts

</details>



This page provides a technical guide for setting up and running the **CineGen AI Director** application locally. CineGen is a browser-based, AI-driven video production suite that leverages Google Gemini models for script analysis and asset generation.

## Prerequisites

Before running the application, ensure your environment meets the following requirements:

*   **Node.js**: Version 18.x or higher.
*   **Package Manager**: `npm` (included with Node.js).
*   **Google Gemini API Key**: A valid key from [Google AI Studio](https://aistudiocdn.com/) with access to `gemini-2.0-flash` and `veo-2.0-generate-preview`.
*   **Modern Browser**: Chrome or Edge is recommended for IndexedDB support and performance.

**Sources:** [package.json:1-23](), [App.tsx:157-160]()

## Installation and Local Setup

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/UllrAI/CineGen-ShortDrama.git
    cd CineGen-ShortDrama
    ```

2.  **Install Dependencies**:
    The project uses Vite 6 and React 19.
    ```bash
    npm install
    ```

3.  **Environment Configuration**:
    While the application provides a UI for entering the API key, you can pre-configure it by creating a `.env` file in the root directory:
    ```env
    GEMINI_API_KEY=your_api_key_here
    ```
    Vite is configured to inject this key into the build via `process.env.GEMINI_API_KEY` [vite.config.ts:13-16]().

4.  **Start Development Server**:
    ```bash
    npm run dev
    ```
    The application will be available at `http://localhost:3000` [vite.config.ts:8-10]().

**Sources:** [package.json:6-10](), [vite.config.ts:1-23]()

## Initial Authentication

Upon the first launch, the application presents an **API Key Entry Screen**. This is required because the application operates entirely on the client side and does not include a backend for key management.

*   **Logic**: The `App` component checks for a stored key in `localStorage` under the key `cinegen_api_key` [App.tsx:45-51]().
*   **Validation**: If no key is found, the UI renders the authentication form [App.tsx:127-181]().
*   **Persistence**: When `handleSaveKey` is called, the key is saved to `localStorage` and initialized in the `geminiService` via `setGlobalApiKey` [App.tsx:75-80]().

### Authentication Data Flow

This diagram illustrates how the API key moves from user input to the service layer.

**Authentication Flow**
```mermaid
graph TD
    subgraph "Browser Storage"
        LS["localStorage ('cinegen_api_key')"]
    end

    subgraph "App.tsx (Code Entity Space)"
        Input["UI: inputKey"]
        SetKey["handleSaveKey()"]
        Effect["useEffect (Mount)"]
    end

    subgraph "geminiService.ts (Code Entity Space)"
        GlobalVar["globalApiKey (Internal State)"]
        SetGlobal["setGlobalApiKey(key)"]
    end

    Input --> SetKey
    SetKey --> LS
    SetKey --> SetGlobal
    Effect -- "Reads Key" --> LS
    Effect -- "Hydrates" --> SetGlobal
    SetGlobal --> GlobalVar
```

**Sources:** [App.tsx:45-51](), [App.tsx:75-80](), [App.tsx:127-169]()

## Project Initialization

Once authenticated, the user is directed to the `Dashboard` component [App.tsx:184-188](). This view handles the creation and loading of projects from IndexedDB.

### First Project Creation

1.  **Dashboard Rendering**: The `Dashboard` displays a list of existing projects or an empty state.
2.  **New Project**: Clicking "New Project" triggers the creation of a `ProjectState` object.
3.  **State Initialization**: The application uses a factory pattern (likely in `storageService.ts`) to generate a default `ProjectState` with `stage: 'script'`.
4.  **Navigation**: The `App` component's `project` state is updated via `handleOpenProject(proj)`, which triggers the rendering of `StageScript` [App.tsx:98-100](), [App.tsx:112-114]().

### System Initialization Diagram

This diagram maps the transition from the Dashboard to the Production Pipeline.

**System Initialization**
```mermaid
sequenceDiagram
    participant U as User
    participant A as App.tsx
    participant D as Dashboard.tsx
    participant S as storageService.ts
    participant DB as IndexedDB (CineGenDB)

    U->>A: Open App
    A->>S: getAllProjectsMetadata()
    S->>DB: Query Projects
    DB-->>S: Project List
    S-->>A: Metadata[]
    A->>D: Render List
    U->>D: Click "New Project"
    D->>S: createNewProjectState()
    S-->>D: ProjectState { stage: 'script' }
    D->>A: handleOpenProject(project)
    A->>A: updateProject()
    A->>A: renderStage()
    A->>DB: saveProjectToDB(project)
```

**Sources:** [App.tsx:98-124](), [App.tsx:184-188](), [services/storageService.ts:1-106]() (referenced by import)

## Core Tech Stack Reference

| Technology | Role | Implementation Detail |
| :--- | :--- | :--- |
| **Vite 6** | Build Tool | Configured with `@` aliases and port 3000 [vite.config.ts:8-21]() |
| **React 19** | UI Library | Uses `useState` and `useEffect` for state orchestration [App.tsx:1-8]() |
| **Tailwind CSS** | Styling | Loaded via CDN in `index.html` for rapid prototyping [index.html:7]() |
| **Google Generative AI** | AI Engine | Imported via CDN `importmap` [index.html:42-52]() |
| **Lucide React** | Iconography | Used for industrial UI design [App.tsx:9]() |
| **IndexedDB** | Persistence | Managed via `storageService.ts` [App.tsx:10]() |

**Sources:** [index.html:1-58](), [package.json:11-23](), [vite.config.ts:1-23]()

---

# Page: Core Concepts and Terminology

# Core Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_EN.md
- README_JA.md
- types.ts

</details>



This page defines the foundational concepts and technical workflow of the CineGen AI Director. The system is built on a structured, industrial approach to AI video production, moving away from stochastic "prompt engineering" toward a deterministic **Script-to-Asset-to-Keyframe** pipeline.

## 1. Script-to-Asset-to-Keyframe Workflow

The core philosophy of CineGen is a sequential dependency model. Visual generation cannot occur in a vacuum; it must be constrained by pre-defined assets and script parameters to ensure professional-grade output.

### The Pipeline Stages
The workflow is divided into four distinct phases, tracked by the `stage` property in `ProjectState` [types.ts:75-75]():

1.  **Script (Phase 01):** Structural breakdown of raw text into `ScriptData` [types.ts:59-68]().
2.  **Assets (Phase 02):** Generation of "Source of Truth" references for `Character` and `Scene` entities [types.ts:8-26]().
3.  **Director (Phase 03):** Creation of `Keyframe` images and `VideoInterval` interpolation [types.ts:28-44]().
4.  **Export (Phase 04):** Final sequence assembly and MP4 generation.

### Conceptual Data Flow
The following diagram illustrates how natural language inputs are transformed into structured code entities across the pipeline.

**From Narrative to Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Script / Story"]
    end

    subgraph "Code Entity Space (types.ts)"
        B["ProjectState.rawScript"]
        C["ScriptData"]
        D["Character & Scene Objects"]
        E["Shot Array"]
        F["Keyframe & VideoInterval"]
    end

    A -->|"parseScriptToData()"| B
    B --> C
    C -->|"Extracted Entities"| D
    C -->|"Shot Breakdown"| E
    E -->|"Visual Synthesis"| F
```
**Sources:** [types.ts:70-85](), [README.md:20-23]()

---

## 2. Keyframe-Driven Generation

Unlike traditional Text-to-Video models that generate motion from a single prompt, CineGen utilizes **Keyframe-Driven** logic. This mimics traditional animation where specific "extremes" (Start and End) are defined first.

*   **Start Frame:** The initial visual state of a shot. It is strictly constrained by character and scene assets to ensure continuity [README_EN.md:41-41]().
*   **End Frame:** (Optional) The terminal visual state. Defining both allows the AI to calculate a specific trajectory (e.g., a character walking from left to right) [README_EN.md:41-41]().
*   **Interpolation:** The process of using the `veo-3.1-fast-generate-preview` model to generate the "in-between" frames between two keyframes [README.md:57-57]().

**Keyframe Entity Structure**
The `Keyframe` interface [types.ts:28-34]() manages the `visualPrompt`, the resulting `imageUrl`, and a `status` enum to track the generation lifecycle.

**Sources:** [types.ts:28-34](), [README.md:18-23]()

---

## 3. Character Consistency & Wardrobe System

Maintaining a consistent character appearance across different shots is achieved through a hierarchical reference system.

### Base Look vs. Variations
1.  **Base Look:** Defined in the `Character` interface. It contains the primary `referenceImage` (the "Casting" photo) [types.ts:15-15]().
2.  **Wardrobe System:** Managed via `CharacterVariation` [types.ts:1-6](). This allows a character to have multiple outfits (e.g., "Battle Armor", "Casual") while the AI maintains the facial features from the Base Look [README.md:35-35]().

### Context Awareness
When generating a specific `Shot`, the system resolves the character's appearance using a mapping in `shot.characterVariations` [types.ts:54-54](). This ensures that if a character is "Injured" in the script, the `Keyframe` generator uses the "Injured" `referenceImage` instead of the default one.

**Character Logic Diagram**
```mermaid
graph LR
    subgraph "Character Entity"
        Base["Character (Base Look)"]
        V1["Variation: Casual"]
        V2["Variation: Combat"]
    end

    subgraph "Director Workbench"
        Shot["Shot Object"]
        Engine["Context Resolution"]
    end

    Base --> Engine
    Shot -->|"characterVariations Map"| Engine
    V2 --> Engine
    Engine -->|"Resolved Context"| Gen["Keyframe Generation"]
```
**Sources:** [types.ts:1-17](), [types.ts:54-54](), [README.md:33-36]()

---

## 4. AI Model Roles

CineGen utilizes a multi-agent architecture where different Google Gemini models are assigned specialized tasks based on their strengths.

| Model | Code Reference / Role | Primary Task |
| :--- | :--- | :--- |
| **Gemini 2.5 Flash** | `Logic/Text` | Analyzing `rawScript`, generating `Shot` lists, and drafting `visualPrompts` [README.md:55-55](). |
| **Gemini 2.5 Flash Image** | `Vision` (Nano Banana) | Synthesizing high-speed `referenceImage` for characters and `imageUrl` for keyframes [README.md:56-56](). |
| **Veo 3.1 Fast** | `Video` | Generating `videoUrl` for `VideoInterval` objects using image-to-video or interpolation [README.md:57-57](). |

**Sources:** [README.md:54-57](), [types.ts:42-42](), [types.ts:32-32]()

---

## 5. Technical Terminology Glossary

*   **Shot:** The smallest unit of production, containing an `actionSummary`, `cameraMovement`, and associated `Keyframe` objects [types.ts:46-57]().
*   **VideoInterval:** A data structure that links two `Keyframe` IDs and stores the resulting `videoUrl` generated by the Veo model [types.ts:36-44]().
*   **Scene Concept:** A `Scene` object's `referenceImage` which provides the environmental context (lighting, architecture) for all shots occurring in that location [types.ts:19-26]().
*   **Industrial Workflow:** The philosophy of "Draw First, Move Later," prioritizing control and consistency over random generation [README.md:11-11]().

**Sources:** [types.ts:1-68](), [README.md:18-24]()

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- index.html
- index.tsx

</details>



CineGen AI Director is a frontend-only Single Page Application (SPA) built with **React 19** and **TypeScript**. The architecture is designed for privacy and performance, utilizing local browser storage for project persistence and direct integration with Google Gemini APIs for generative tasks.

The application follows a linear production pipeline, where the central state is managed by a top-level orchestrator that coordinates between different production stages: Script, Assets, Director, and Export.

## System Overview

The system is hosted as a client-side application without a traditional backend. It relies on `IndexedDB` for data persistence and `localStorage` for authentication tokens. The entry point of the application is `index.tsx` [index.tsx:1-15](), which mounts the `App` component to the DOM [index.html:55-56]().

### Core Architecture Diagram
This diagram illustrates how the `App` component acts as the central hub, managing state and routing between different production stages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input / Script"]
        B["AI Generation Phases"]
        C["Local Project Data"]
    end

    subgraph "Code Entity Space"
        App["App.tsx (Orchestrator)"]
        State["ProjectState (types.ts)"]
        Store["storageService.ts (IndexedDB)"]
        Stage1["StageScript.tsx"]
        Stage2["StageAssets.tsx"]
        Stage3["StageDirector.tsx"]
        Stage4["StageExport.tsx"]
        Gemini["geminiService.ts"]
    end

    A --> Stage1
    Stage1 --> App
    App -- "updateProject()" --> State
    App -- "saveProjectToDB()" --> Store
    State -- "project.stage" --> App
    App -- "renderStage()" --> Stage2
    App -- "renderStage()" --> Stage3
    App -- "renderStage()" --> Stage4
    Stage2 & Stage3 & Stage4 -- "API Calls" --> Gemini
```
**Sources:** [App.tsx:35-124](), [types.ts:1-120](), [services/storageService.ts:1-80]()

---

## State Orchestration

The `App` component serves as the primary controller for the application's lifecycle. It manages three critical pieces of information:
1.  **Authentication**: The Google Gemini API key, stored in `localStorage` [App.tsx:45-51]().
2.  **Project State**: The active `ProjectState` object containing all script, character, and shot data [App.tsx:36]().
3.  **Persistence Status**: A `saveStatus` indicator tracking the state of the auto-save mechanism [App.tsx:39]().

### The updateProject Pattern
Communication from child components (stages) back to the central state is handled via the `updateProject` function [App.tsx:89-92](). This function accepts partial updates to the `ProjectState` and triggers a re-render and a subsequent auto-save.

For details on the data structures, see [Data Models (types.ts)](#2.1).
For details on the save lifecycle, see [State Management and Auto-Save](#2.2).

**Sources:** [App.tsx:35-42](), [App.tsx:89-96]()

---

## Stage-Based Routing

CineGen does not use a URL-based router (like React Router). Instead, it uses a **Stage-Based Routing** pattern where the UI is rendered conditionally based on the `project.stage` property [App.tsx:110-124]().

| Stage | Component | Responsibility |
| :--- | :--- | :--- |
| `script` | `StageScript` | Script ingestion, breakdown, and shot list generation. |
| `assets` | `StageAssets` | Character design, wardrobe management, and concept art. |
| `director` | `StageDirector` | Keyframe generation and video synthesis. |
| `export` | `StageExport` | Sequence assembly and final file exports. |

Navigation between these stages is controlled by the `Sidebar` component [App.tsx:197-202](), which provides the interface for switching the `project.stage` value.

For details on the UI layout, see [Navigation and UI Shell](#2.4).

**Sources:** [App.tsx:110-124](), [components/Sidebar.tsx:1-50]()

---

## Data Persistence & Privacy

CineGen follows a "Privacy-First" architecture. No project data is ever sent to a CineGen server.
*   **IndexedDB**: The `storageService.ts` module manages a local database named `CineGenDB` [services/storageService.ts:1-10]().
*   **Auto-Save**: The application implements a 1000ms debounced auto-save mechanism in `App.tsx` [App.tsx:54-73](). Whenever the `project` state changes, a timer is started to persist the state to `IndexedDB`.

### Data Flow Diagram
This diagram shows the relationship between the runtime React state and the local storage layer.

```mermaid
sequenceDiagram
    participant UI as "Stage Components"
    participant App as "App.tsx (State)"
    participant DB as "IndexedDB (CineGenDB)"

    UI->>App: updateProject(updates)
    App->>App: setProject(newState)
    Note over App: Wait 1000ms (Debounce)
    App->>DB: saveProjectToDB(project)
    DB-->>App: Success
    App->>UI: setSaveStatus('saved')
```

For details on the storage implementation, see [Local Persistence (IndexedDB / storageService)](#2.3).

**Sources:** [App.tsx:54-73](), [services/storageService.ts:1-80]()

---

## Authentication and Security

The application requires a Google Gemini API key to function. 
*   **Storage**: The key is stored in the browser's `localStorage` under the key `cinegen_api_key` [App.tsx:46-51]().
*   **Global Access**: Upon loading or entry, the key is passed to `setGlobalApiKey` in the `geminiService` [App.tsx:78](), which configures all subsequent AI requests.
*   **UI Lock**: If no API key is present, the application renders a dedicated "Authentication Required" screen, blocking access to the dashboard and production tools [App.tsx:127-181]().

**Sources:** [App.tsx:127-181](), [services/geminiService.ts:1-20]()

---

# Page: Data Models (types.ts)

# Data Models (types.ts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- types.ts

</details>



The `types.ts` file serves as the central schema definition for the CineGen AI Director. It defines the structural integrity of the "Script-to-Asset-to-Keyframe" workflow by establishing a strictly typed, relational data model. The application uses a flat, ID-based linking system to maintain consistency across the four production phases (Script, Assets, Director, and Export).

## Core Entity Relationship Diagram

The following diagram illustrates how the primary data entities relate to one another within the `ProjectState`.

**CineGen Entity Relationships**

```mermaid
classDiagram
    class ProjectState {
        +string id
        +string stage
        +ScriptData scriptData
        +Shot[] shots
    }

    class ScriptData {
        +Character[] characters
        +Scene[] scenes
        +StoryParagraph[] storyParagraphs
    }

    class Character {
        +string id
        +string name
        +CharacterVariation[] variations
    }

    class CharacterVariation {
        +string id
        +string visualPrompt
    }

    class Scene {
        +string id
        +string visualPrompt
    }

    class Shot {
        +string id
        +string sceneId
        +string[] characters
        +Map~charId, varId~ characterVariations
        +Keyframe[] keyframes
        +VideoInterval interval
    }

    class Keyframe {
        +string id
        +enum status
        +string imageUrl
    }

    class VideoInterval {
        +string startKeyframeId
        +string endKeyframeId
        +string videoUrl
    }

    ProjectState *-- ScriptData : contains
    ProjectState *-- Shot : manages
    ScriptData *-- Character : defines
    ScriptData *-- Scene : defines
    Character *-- CharacterVariation : owns
    Shot ..> Scene : references (sceneId)
    Shot ..> Character : references (characters)
    Shot *-- Keyframe : contains
    Shot *-- VideoInterval : contains
    VideoInterval ..> Keyframe : references (start/end)
```

**Sources:** [types.ts:1-85]()

---

## 1. Project Management Models

### ProjectState
The `ProjectState` interface is the root object for a CineGen project. It tracks the current production `stage` and holds all generated metadata and assets.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier for the project. |
| `stage` | `'script' \| 'assets' \| 'director' \| 'export'` | Controls the UI routing and active production phase. |
| `rawScript` | `string` | The initial text input provided by the user. |
| `scriptData` | `ScriptData \| null` | The structured output of the AI script analysis. |
| `shots` | `Shot[]` | The primary array of production units used in Phases 3 and 4. |

**Sources:** [types.ts:70-85]()

---

## 2. Script & Asset Models

The `ScriptData` structure represents the world-building elements parsed from the raw text.

### Character & CharacterVariation
CineGen uses a "Base Look + Wardrobe" system. A `Character` holds the core identity, while `CharacterVariation` allows for specific outfits or states (e.g., "Casual", "Tactical Gear") required for specific shots.

| Interface | Field | Description |
| :--- | :--- | :--- |
| `Character` | `visualPrompt` | The base description for image generation. |
| `Character` | `referenceImage` | The URL/Base64 of the "Master" character look. |
| `CharacterVariation` | `visualPrompt` | Overrides/Adds to the base look for a specific context. |

### Scene
A `Scene` represents a unique location and time. It serves as the background context for multiple shots.

**Sources:** [types.ts:1-26](), [types.ts:59-68]()

---

## 3. Production & Rendering Models

The `Shot` is the atomic unit of the Director Workbench. It links characters and scenes to visual keyframes.

### Shot
The `Shot` interface links the high-level script to low-level video generation. It utilizes a `characterVariations` map to determine which specific look a character should use in that specific shot.

| Field | Type | Description |
| :--- | :--- | :--- |
| `sceneId` | `string` | Foreign key to a `Scene` in `scriptData`. |
| `characters` | `string[]` | List of `Character` IDs present in the shot. |
| `characterVariations` | `{ [charId: string]: string }` | Maps a `Character.id` to a `CharacterVariation.id`. |
| `keyframes` | `Keyframe[]` | Usually contains two frames: `start` and `end`. |

### Keyframe & VideoInterval
These models track the status of AI generation. The `status` enum (`pending`, `generating`, `completed`, `failed`) is used by the UI to show progress bars and retry buttons.

*   **Keyframe**: Represents a single static image at a point in time.
*   **VideoInterval**: Represents the generated motion between two keyframes. It references keyframes by ID (`startKeyframeId`, `endKeyframeId`) to ensure the Image-to-Video (I2V) process uses the correct visual references.

**Sources:** [types.ts:28-57]()

---

## 4. Data Flow: Script to Code Entities

The following diagram maps the transformation from natural language script elements to the code entities defined in `types.ts`.

**Natural Language to Entity Mapping**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        S["Raw Story/Script Text"]
        C["'John, a 30-year-old pilot'"]
        L["'Interior Cockpit - Night'"]
        A["'John flips a switch'"]
    end

    subgraph "Code Entity Space (types.ts)"
        PS["ProjectState.rawScript"]
        CHAR["Character Interface"]
        SCENE["Scene Interface"]
        SHOT["Shot Interface"]
        KF["Keyframe Interface"]
    end

    S -- "parseScriptToData()" --> PS
    C -- "Agent 1: Extraction" --> CHAR
    L -- "Agent 1: Extraction" --> SCENE
    A -- "Agent 2: Shot List" --> SHOT
    SHOT -- "Agent 3: Visuals" --> KF

    style PS stroke-dasharray: 5 5
    style CHAR stroke-dasharray: 5 5
    style SCENE stroke-dasharray: 5 5
    style SHOT stroke-dasharray: 5 5
    style KF stroke-dasharray: 5 5
```

**Sources:** [types.ts:1-85](), [geminiService.ts: (implied mapping)]()

---

# Page: State Management and Auto-Save

# State Management and Auto-Save

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- services/storageService.ts

</details>



The CineGen AI Director application utilizes a centralized state management pattern orchestrated within the root `App` component. Because the application operates as a single-page interface without URL-based routing, the entire lifecycle of a production—from script ingestion to video export—is governed by a single `ProjectState` object. To ensure data integrity and a seamless user experience, the system implements a non-blocking, debounced auto-save mechanism that persists state to a local IndexedDB instance.

## Centralized Project State

The `App` component serves as the "Source of Truth" for the active project. It manages the `ProjectState` using React's `useState` hook [App.tsx:36](). This state is propagated to specialized stage components (e.g., `StageScript`, `StageAssets`) via props, along with an `updateProject` callback to handle immutable state transitions.

### The updateProject Function
State updates are performed using a partial update pattern. The `updateProject` function accepts a `Partial<ProjectState>` and merges it with the existing state, triggering a re-render and subsequently the auto-save logic [App.tsx:89-92]().

### Stage-Based Routing
The UI determines which production phase to display by evaluating the `project.stage` property within the `renderStage()` function [App.tsx:110-124]().

| Stage Name | Component | Primary Responsibility |
| :--- | :--- | :--- |
| `script` | `StageScript` | Text input, script parsing, and shot list generation. |
| `assets` | `StageAssets` | Character design and scene concept generation. |
| `director` | `StageDirector` | Keyframe orchestration and video synthesis. |
| `export` | `StageExport` | Final sequence assembly and file downloading. |

**Sources:** [App.tsx:36-124](), [types.ts:101-115]()

## Auto-Save and Persistence Lifecycle

The application implements a debounced auto-save pattern to minimize disk I/O while ensuring user progress is never lost. This logic is encapsulated within a `useEffect` hook that monitors changes to the `project` state [App.tsx:54-73]().

### Save Workflow
1.  **Trigger**: Any change to the `project` state sets `saveStatus` to `'unsaved'` [App.tsx:57]().
2.  **Debounce**: A timer is initialized with a **1000 ms** delay. If another change occurs before the timer expires, the previous timer is cleared [App.tsx:58-60]().
3.  **Execution**: Upon timer expiration, the `saveStatus` changes to `'saving'` and the `saveProjectToDB` service is called [App.tsx:61-63]().
4.  **Completion**: On success, the `saveStatus` is updated to `'saved'`. On failure, the error is logged to the console [App.tsx:64-67]().

### Data Flow: State to IndexedDB
The following diagram illustrates how the React state interacts with the persistence layer.

**Project State Persistence Flow**
```mermaid
graph TD
    subgraph "React Space (App.tsx)"
        A["setProject(newProject)"] -- "Triggers Effect" --> B{"Debounce (1000ms)"}
        B -- "Timer Expired" --> C["saveProjectToDB(project)"]
        D["updateProject(updates)"] -- "Functional Update" --> A
    end

    subgraph "Storage Space (storageService.ts)"
        C -- "IDB Transaction" --> E["CineGenDB (IndexedDB)"]
        E -- "Put Object" --> F["'projects' ObjectStore"]
    end

    subgraph "UI Feedback"
        B -- "Pending" --> G["saveStatus: 'unsaved'"]
        C -- "In Progress" --> H["saveStatus: 'saving'"]
        F -- "Success" --> I["saveStatus: 'saved'"]
    end
```
**Sources:** [App.tsx:39-73](), [services/storageService.ts:21-31]()

## Implementation Details

### saveStatus Indicator
The application tracks the persistence state via the `saveStatus` state variable, which can be one of three values: `'saved'`, `'saving'`, or `'unsaved'` [App.tsx:39](). This is typically reflected in the UI to give the user confidence that their work is secure.

### Force Save on Exit
To prevent data loss when a user navigates back to the Dashboard, the `handleExitProject` function explicitly awaits a final `saveProjectToDB` call before nullifying the active project state [App.tsx:102-108]().

### Storage Service (storageService.ts)
The `storageService.ts` module abstracts the IndexedDB complexity. It handles:
*   **Database Initialization**: `openDB` creates the `CineGenDB` and the `projects` store with `id` as the key path [services/storageService.ts:7-19]().
*   **Timestamping**: Before saving, `saveProjectToDB` injects a `lastModified` timestamp into the project object [services/storageService.ts:26]().
*   **Metadata Retrieval**: `getAllProjectsMetadata` fetches all stored projects and sorts them by `lastModified` descending for the Dashboard view [services/storageService.ts:33-47]().

**Entity Mapping: Code to Storage**
```mermaid
classDiagram
    class ProjectState {
        +String id
        +String stage
        +Object scriptData
        +Array shots
        +Number lastModified
    }
    class storageService {
        +saveProjectToDB(project)
        +getAllProjectsMetadata()
        +deleteProjectFromDB(id)
        +createNewProjectState()
    }
    class IndexedDB {
        +Database: CineGenDB
        +ObjectStore: projects
        +KeyPath: id
    }

    ProjectState --|> storageService : "Passed to"
    storageService --|> IndexedDB : "Persists to"
```
**Sources:** [services/storageService.ts:1-60](), [App.tsx:102-108]()

## Project Initialization
When a user creates a new project, the `createNewProjectState` factory function generates a fresh `ProjectState` object with a unique ID (prefixed with `proj_`), default configuration (60s duration, Chinese language), and a template script [services/storageService.ts:61-84](). This initial state is then passed to `setProject` in `App.tsx` to begin the production lifecycle.

**Sources:** [services/storageService.ts:61-84](), [App.tsx:98-100]()

---

# Page: Local Persistence (IndexedDB / storageService)

# Local Persistence (IndexedDB / storageService)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- services/storageService.ts

</details>



The CineGen AI Director is designed with a **privacy-first, local-only architecture**. All project data, including generated scripts, character metadata, and references to generated media, are stored directly in the user's browser using **IndexedDB**. The `storageService.ts` module acts as the Data Access Layer (DAL) for managing these persistent records without requiring a backend server.

### Privacy-First Local Storage Design
CineGen adopts a decentralized approach to data management. By utilizing IndexedDB, the application ensures that creative assets and sensitive script data never leave the user's local environment unless explicitly exported by the user. This design choice minimizes latency for project saving and provides a robust offline-capable foundation for the production pipeline.

---

### storageService.ts Implementation Details

The `storageService.ts` file encapsulates the logic for interacting with the browser's IndexedDB API. It manages a single database instance with a dedicated object store for projects.

#### Database Schema
The system uses a single object store named `projects` with an `id` field as the primary key.

| Entity | Type | Key Path | Description |
| :--- | :--- | :--- | :--- |
| **DB Name** | `CineGenDB` | N/A | The IndexedDB database name [[services/storageService.ts:3-3]](). |
| **Object Store** | `projects` | `id` | Stores serialized `ProjectState` objects [[services/storageService.ts:5-15]](). |
| **Version** | `1` | N/A | Current schema version [[services/storageService.ts:4-4]](). |

#### The openDB Lifecycle
The `openDB` function is a private utility that returns a `Promise<IDBDatabase>`. It handles the asynchronous connection to IndexedDB and performs schema migrations (creating the object store) if the database is being initialized for the first time [[services/storageService.ts:7-19]]().

**Persistence Data Flow**

The following diagram illustrates how the application interacts with `storageService.ts` to persist `ProjectState`.

"Storage Data Flow"
```mermaid
graph TD
    subgraph "Application Space"
        [App.tsx] -- "Calls" --> [saveProjectToDB]
        [App.tsx] -- "Calls" --> [getAllProjectsMetadata]
    end

    subgraph "storageService.ts"
        [saveProjectToDB] -- "Awaits" --> [openDB]
        [getAllProjectsMetadata] -- "Awaits" --> [openDB]
        [openDB] -- "Initializes" --> [CineGenDB]
    end

    subgraph "Browser Storage (IndexedDB)"
        [CineGenDB] -- "Contains" --> [projects_Store]
        [projects_Store] -- "Stores" --> [ProjectState_Object]
    end

    [ProjectState_Object] -- "KeyPath" --> ID["id (string)"]
```
**Sources:** [[services/storageService.ts:7-58]]()

---

### Key Functions and API

#### `saveProjectToDB(project: ProjectState)`
This function persists the current state of a project. Before saving, it automatically updates the `lastModified` timestamp to the current time [[services/storageService.ts:21-31]](). It uses a `readwrite` transaction to `put` the object into the store, which acts as an "upsert" (update or insert).

#### `getAllProjectsMetadata()`
Retrieves all projects stored in the database. Upon retrieval, it sorts the projects in descending order based on the `lastModified` timestamp, ensuring the most recent projects appear first in the Dashboard UI [[services/storageService.ts:33-47]]().

#### `deleteProjectFromDB(id: string)`
Removes a project record from the `projects` store using its unique ID [[services/storageService.ts:49-58]]().

#### `createNewProjectState()`
This factory function serves as the template for every new CineGen project. It generates a unique ID prefixed with `proj_` using a base-36 timestamp [[services/storageService.ts:61-62]]().

**Default Project Template Configuration:**
*   **Stage:** Initialized to `'script'` [[services/storageService.ts:68-68]]().
*   **Target Duration:** Defaults to `60s` [[services/storageService.ts:69-69]]().
*   **Language:** Defaults to `中文` (Chinese) [[services/storageService.ts:70-70]]().
*   **Raw Script:** Includes a boilerplate "Detective in the Rain" script to guide the user [[services/storageService.ts:71-79]]().

**Sources:** [[services/storageService.ts:21-84]]()

---

### Data Entity Mapping

The following diagram bridges the "Natural Language" project concepts to the specific code entities used within the `storageService`.

"Code Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL_Project["Project Record"]
        NL_Schema["Storage Layout"]
        NL_Factory["New Project Template"]
    end

    subgraph "Code Entity Space (storageService.ts)"
        CE_State["ProjectState (Interface)"]
        CE_DB["DB_NAME: 'CineGenDB'"]
        CE_Store["STORE_NAME: 'projects'"]
        CE_Create["createNewProjectState()"]
        CE_Save["saveProjectToDB()"]
    end

    NL_Project --> CE_State
    NL_Schema --> CE_DB
    NL_Schema --> CE_Store
    NL_Factory --> CE_Create
    CE_Create -- "Returns" --> CE_State
    CE_Save -- "Persists" --> CE_State
```
**Sources:** [[services/storageService.ts:1-84]]()

---

### Project Lifecycle in Storage

The project state transitions through various phases, all of which are captured by the `saveProjectToDB` function during the application's auto-save cycles.

| Function | Transaction Type | Logic Description |
| :--- | :--- | :--- |
| `openDB` | N/A | Uses `indexedDB.open` with `onupgradeneeded` for schema setup [[services/storageService.ts:9-17]](). |
| `saveProjectToDB` | `readwrite` | Spreads project object and overrides `lastModified` [[services/storageService.ts:24-27]](). |
| `getAllProjectsMetadata` | `readonly` | Uses `store.getAll()` and JS `sort()` [[services/storageService.ts:36-43]](). |
| `deleteProjectFromDB` | `readwrite` | Executes `store.delete(id)` [[services/storageService.ts:52-54]](). |

**Sources:** [[services/storageService.ts:7-58]]()

---

# Page: Navigation and UI Shell

# Navigation and UI Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/Dashboard.tsx
- components/Sidebar.tsx
- index.html

</details>



The CineGen AI Director utilizes a custom Single Page Application (SPA) layout designed for high-density creative workflows. Unlike traditional web applications, it does not use URL-based routing (e.g., `react-router`). Instead, the UI state is managed through a central `currentProject` object and a `stage` discriminator that determines which primary component is mounted in the viewport.

## Global Layout Structure

The application shell is defined in the root component and consists of a fixed left rail (Sidebar) and a dynamic main content area. The styling follows a "Sony-style" aesthetic: dark backgrounds (`#050505`), high-contrast typography, and thin rectangular scrollbars [index.html:10-29]().

### UI Shell Components
| Component | Responsibility | Implementation |
| :--- | :--- | :--- |
| **Sidebar** | Fixed 72-unit rail for phase navigation and project metadata. | `components/Sidebar.tsx` |
| **Dashboard** | Full-screen project manager and entry point. | `components/Dashboard.tsx` |
| **Main Viewport** | The active production stage (Script, Assets, Director, or Export). | `App.tsx` (via `renderStage`) |

**Sources:** [index.html:1-58](), [components/Sidebar.tsx:1-83](), [components/Dashboard.tsx:1-160]()

---

## Sidebar (Navigation Rail)

The `Sidebar` is a fixed-position component (`fixed left-0 top-0`) with a width of 72 units (`w-72`) [components/Sidebar.tsx:20-20](). It serves as the primary navigation interface for moving between the four production phases.

### Navigation Items
The sidebar defines four hard-coded `navItems` representing the sequential production pipeline [components/Sidebar.tsx:12-17]():
1.  **Phase 01 (Script):** `script` - Script & Storyboard.
2.  **Phase 02 (Assets):** `assets` - Characters & Scenes.
3.  **Phase 03 (Director):** `director` - Director Workbench.
4.  **Phase 04 (Export):** `export` - Render & Export.

### Key Interactions
-   **Stage Switching:** Clicking a navigation item calls `setStage`, which updates the `ProjectState.stage` in the parent component [components/Sidebar.tsx:55-55]().
-   **Exit Callback:** The `onExit` button (labeled "返回项目列表") triggers a return to the `Dashboard` by clearing the active project state [components/Sidebar.tsx:33-40]().
-   **Project Display:** Displays the current `projectName` with a fallback to "未命名项目" (Untitled Project) [components/Sidebar.tsx:43-46]().

### Visual Feedback
The active stage is indicated by a white left border (`border-l-2 border-white`) and a subtle background highlight (`bg-zinc-900/50`) [components/Sidebar.tsx:56-60]().

**Sources:** [components/Sidebar.tsx:4-9](), [components/Sidebar.tsx:12-17](), [components/Sidebar.tsx:43-70]()

---

## Dashboard (Project Manager)

The `Dashboard` is the application's home screen. It manages the lifecycle of projects stored in IndexedDB before a specific project is loaded into the production shell.

### Project Grid
The dashboard renders a responsive grid of project cards [components/Dashboard.tsx:88-106](). Each card displays:
-   The project title.
-   The current production stage (e.g., "剧本阶段").
-   The last modified date, formatted via `toLocaleDateString` [components/Dashboard.tsx:59-61]().

### Data Flow and Operations
-   **Loading:** On mount, it calls `getAllProjectsMetadata()` to fetch project headers from local storage [components/Dashboard.tsx:15-29]().
-   **Creation:** The `handleCreate` function invokes `createNewProjectState()` to generate a fresh `ProjectState` object and passes it to `onOpenProject` [components/Dashboard.tsx:31-34]().
-   **Deletion:** A two-step deletion process uses a `deleteConfirmId` state to show an overlay before calling `deleteProjectFromDB(id)` [components/Dashboard.tsx:36-57]().

**Sources:** [components/Dashboard.tsx:11-25](), [components/Dashboard.tsx:31-34](), [components/Dashboard.tsx:102-156]()

---

## Technical Diagrams

### UI Shell Logic to Code Mapping
This diagram maps the visual regions of the UI to their respective React components and state handlers.

```mermaid
graph TD
    subgraph "Browser Window"
        subgraph "Sidebar Component [components/Sidebar.tsx]"
            S1["Project Title (projectName)"]
            S2["Phase Nav (navItems)"]
            S3["Exit Button (onExit)"]
        end
        
        subgraph "Main Content Area"
            D["Dashboard [components/Dashboard.tsx]"]
            P1["StageScript [components/StageScript.tsx]"]
            P2["StageAssets [components/StageAssets.tsx]"]
            P3["StageDirector [components/StageDirector.tsx]"]
            P4["StageExport [components/StageExport.tsx]"]
        end
    end

    S2 -- "setStage('assets')" --> AppState["App.tsx: currentProject.stage"]
    AppState -- "renderStage()" --> P2
    S3 -- "onExit()" --> AppState2["App.tsx: currentProject = null"]
    AppState2 --> D
```
**Sources:** [components/Sidebar.tsx:11-17](), [components/Dashboard.tsx:10-12](), [components/Sidebar.tsx:33-40]()

### Navigation and State Flow
The flow of data when a user interacts with the UI shell to navigate between phases or projects.

```mermaid
sequenceDiagram
    participant U as User
    participant S as Sidebar.tsx
    participant A as App.tsx
    participant ST as storageService.ts
    participant DB as Dashboard.tsx

    U->>DB: Clicks "New Project"
    DB->>ST: createNewProjectState()
    ST-->>DB: Returns ProjectState
    DB->>A: onOpenProject(newProject)
    A->>A: setState(currentProject)
    A->>S: Render Sidebar(projectName)
    
    U->>S: Clicks "Phase 02"
    S->>A: setStage('assets')
    A->>A: updateProject({ stage: 'assets' })
    A->>A: renderStage() mounts StageAssets
```
**Sources:** [components/Dashboard.tsx:31-34](), [components/Sidebar.tsx:53-69](), [components/Sidebar.tsx:11-17]()

---

## SPA Routing (renderStage)

CineGen AI Director uses a conditional rendering pattern in `App.tsx` instead of a router library. The `renderStage()` function (referenced in logic but implemented via state) switches components based on the `currentProject.stage` value.

| Stage Value | Component Mounted | Purpose |
| :--- | :--- | :--- |
| `null` (No Project) | `Dashboard` | Project selection and creation. |
| `'script'` | `StageScript` | AI-assisted script writing and breakdown. |
| `'assets'` | `StageAssets` | Character and environment generation. |
| `'director'` | `StageDirector` | Shot-by-shot keyframing and video generation. |
| `'export'` | `StageExport` | Final sequence assembly and file export. |

**Sources:** [components/Sidebar.tsx:4-9](), [components/Dashboard.tsx:152-156](), [components/Sidebar.tsx:12-17]()

---

# Page: Production Pipeline — The Four Phases

# Production Pipeline — The Four Phases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Sidebar.tsx

</details>



The CineGen AI Director production pipeline is a linear, four-stage workflow designed to transform raw narrative concepts into a fully rendered short drama. This pipeline is strictly governed by the `ProjectState.stage` property, which determines the active functional component rendered within the `App.tsx` shell [App.tsx:110-124]().

## Pipeline Overview

The system transitions from high-level creative input to granular asset generation, precise visual direction, and finally, technical assembly. Each phase builds upon the data generated in the previous one, maintaining consistency through a shared `ScriptData` model.

### State-Driven Rendering
The `App` component acts as the primary orchestrator. It monitors the `project.stage` value and switches the view between the four phase components.

| Stage Value | Component | Primary Responsibility |
|:---|:---|:---|
| `script` | `StageScript` | Script parsing, shot list generation, and metadata setup. |
| `assets` | `StageAssets` | Character casting, wardrobe definition, and scene concepting. |
| `director` | `StageDirector` | Keyframe synthesis (I2I) and video generation (I2V). |
| `export` | `StageExport` | Final sequence assembly and media packaging. |

**Sources:**
- [App.tsx:110-124]() (Stage routing logic)
- [components/Sidebar.tsx:12-17]() (Navigation item definitions)

---

## Phase 01: Script & Storyboard

The production begins in `StageScript`. The user provides a natural language story or a structured script, which is then processed by a multi-agent LLM pipeline to generate a structured `ScriptData` object. This includes the extraction of characters, scenes, and a chronological list of `Shot` objects.

*   **Key Logic:** The `handleAnalyze` function triggers the `parseScriptToData` and `generateShotList` services.
*   **Outcome:** A complete project manifest including character names, scene locations, and shot-by-shot descriptions.

For details, see [Phase 01 — Script & Storyboard (StageScript)](#3.1).

**Sources:**
- [App.tsx:113-114]()
- [components/Sidebar.tsx:13]()

---

## Phase 02: Assets & Casting

Once the script is broken down, `StageAssets` handles the visual identity of the production. This phase focuses on "Casting" (Character generation) and "Concepting" (Scene generation).

*   **Key Logic:** Generates `baseLook` images for characters and `conceptUrl` images for scenes. It also manages the **Wardrobe System**, creating `CharacterVariation` entries to ensure visual consistency across different script segments.
*   **Outcome:** A library of reference images that the AI Director will use to maintain consistency in later stages.

For details, see [Phase 02 — Assets & Casting (StageAssets)](#3.2).

**Sources:**
- [App.tsx:115-116]()
- [components/Sidebar.tsx:14]()

---

## Phase 03: Director Workbench

`StageDirector` is the most complex phase, where static assets are transformed into cinematic motion. The workbench provides a granular interface for generating keyframes and video intervals for every shot defined in Phase 01.

*   **Key Logic:** Uses the **Reference Resolution Engine** to pull the correct character and scene images from Phase 02 into the image generation prompt. It handles the `startFrame` and `endFrame` generation followed by the `veo-3.1` video synthesis.
*   **Outcome:** A series of `.mp4` video intervals corresponding to the project's shot list.

For details, see [Phase 03 — Director Workbench (StageDirector)](#3.3).

**Sources:**
- [App.tsx:117-118]()
- [components/Sidebar.tsx:15]()

---

## Phase 04: Export & Rendering

The final stage, `StageExport`, aggregates all generated video intervals into a cohesive timeline. It provides a visual overview of the production progress and tools for final delivery.

*   **Key Logic:** Maps the `shot.interval.videoUrl` values into a `Sequence Map`.
*   **Outcome:** Final master sequence playback, EDL/XML metadata for external NLEs (like Premiere or Resolve), and bulk download of all production assets.

For details, see [Phase 04 — Export & Rendering (StageExport)](#3.4).

**Sources:**
- [App.tsx:119-120]()
- [components/Sidebar.tsx:16]()

---

## Technical Mapping: Logic to Components

The following diagrams illustrate how the user's progression through the production pipeline maps to the internal code structure and the transition of the `ProjectState`.

### System Stage Transition Flow
This diagram shows how `Sidebar.tsx` interacts with `App.tsx` to drive the `renderStage` logic.

```mermaid
graph TD
    subgraph "UI Shell (App.tsx)"
        "App_State[ProjectState.stage]"
        "App_Render[renderStage()]"
    end

    subgraph "Navigation (Sidebar.tsx)"
        "Nav_Click[setStage(id)]"
    end

    subgraph "Production Components"
        "S1[StageScript.tsx]"
        "S2[StageAssets.tsx]"
        "S3[StageDirector.tsx]"
        "S4[StageExport.tsx]"
    end

    "Nav_Click" -- "updates" --> "App_State"
    "App_State" -- "triggers" --> "App_Render"
    
    "App_Render" -- "stage == 'script'" --> "S1"
    "App_Render" -- "stage == 'assets'" --> "S2"
    "App_Render" -- "stage == 'director'" --> "S3"
    "App_Render" -- "stage == 'export'" --> "S4"
```
**Sources:**
- [App.tsx:89-96]() (updateProject and setStage)
- [App.tsx:110-124]() (renderStage switch)
- [components/Sidebar.tsx:50-69]() (Nav item rendering)

### Data Transformation Pipeline
This diagram associates the natural language production steps with the code entities they modify within the `ProjectState`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "Story[Story/Script Text]"
        "Casting[Character Looks]"
        "Directing[Shot Composition]"
        "Finishing[Final Cut]"
    end

    subgraph "Code Entity Space"
        "SD[ScriptData]"
        "CH[Character & CharacterVariation]"
        "SH[Shot & Keyframe]"
        "VI[VideoInterval]"
    end

    "Story" -- "parseScriptToData" --> "SD"
    "Casting" -- "generateImage" --> "CH"
    "Directing" -- "generateVideo" --> "SH"
    "Finishing" -- "Sequence Map" --> "VI"

    "SD" -. "contains" .-> "CH"
    "CH" -. "referenced by" .-> "SH"
    "SH" -. "produces" .-> "VI"
```
**Sources:**
- [App.tsx:91-92]() (Immutable update pattern)
- [components/Sidebar.tsx:13-16]() (Phase naming conventions)

---

# Page: Phase 01 — Script & Storyboard (StageScript)

# Phase 01 — Script & Storyboard (StageScript)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StageScript.tsx
- services/geminiService.ts

</details>



The `StageScript` component serves as the entry point for the CineGen production pipeline. It is responsible for transforming raw natural language stories into structured data models (`ScriptData`) and subsequent cinematic shot lists (`Shot[]`). This phase utilizes a multi-agent AI pipeline to perform structural analysis, character extraction, and camera blocking.

## 1. UI Architecture & Navigation

The interface is divided into a two-tab system managed by the `activeTab` state [components/StageScript.tsx:30]().

| Tab | Purpose | UI Components |
| :--- | :--- | :--- |
| **Story Input** (`story`) | Initial data entry and project configuration. | Textarea for raw script, configuration sidebar (title, language, duration). |
| **Script Breakdown** (`script`) | Read-only manifest of the AI-generated structure. | Cards for Characters, Scenes, and the Storyboard. |

### 1.1 Buffered Local State Pattern
To prevent excessive re-renders and unnecessary auto-saves during typing, `StageScript` maintains local state for all input fields. These are synchronized with the global `ProjectState` only when the `handleAnalyze` function is triggered [components/StageScript.tsx:32-36]().

- `localScript`: Tracks the raw text input.
- `localTitle`: Tracks the project name.
- `localDuration`: Tracks the selected duration preset or custom value.
- `localLanguage`: Tracks the target output language for AI generation.

**Sources:** [components/StageScript.tsx:30-46]()

---

## 2. The Analysis Pipeline (`handleAnalyze`)

The `handleAnalyze` function orchestrates the transition from raw text to structured cinematic data. It follows a sequential execution flow that updates the global project state at key milestones.

### 2.1 Pipeline Flow Diagram

Title: Script Analysis and Shot Generation Pipeline
```mermaid
graph TD
    subgraph "StageScript.tsx"
        A["handleAnalyze()"] --> B["updateProject({ isParsingScript: true })"]
        B --> C["Call parseScriptToData()"]
        F["Call generateShotList()"] --> G["updateProject({ scriptData, shots })"]
        G --> H["setActiveTab('script')"]
    end

    subgraph "geminiService.ts"
        C --> D["Agent 1: Script Structuring"]
        D --> E["Return ScriptData Object"]
        E --> F
        F --> I["Agent 2: Shot Generation"]
        I --> J["Return Shot[] Array"]
        J --> F
    end
```
**Sources:** [components/StageScript.tsx:59-109](), [services/geminiService.ts:54-157]()

### 2.2 Execution Steps
1.  **Validation**: Checks if `localScript` and `finalDuration` are present [components/StageScript.tsx:60-69]().
2.  **Structural Parsing**: Calls `parseScriptToData` to convert the raw string into a `ScriptData` object containing `characters`, `scenes`, and `storyParagraphs` [services/geminiService.ts:54-124]().
3.  **Data Normalization**: Enforces string IDs and initializes empty variation arrays for characters to ensure schema consistency [services/geminiService.ts:137-145]().
4.  **Shot Generation**: Passes the structured `ScriptData` to `generateShotList`. This agent acts as a "cinematographer" to create camera blocking (angles, movement, and lighting) for every scene [services/geminiService.ts:157-196]().
5.  **State Update**: The resulting data is committed to the global state via `updateProject`, which triggers the debounced save to IndexedDB [components/StageScript.tsx:93-98]().

---

## 3. Data Entities and AI Agents

The transformation from natural language to code entities is handled by specific agents defined in `geminiService.ts`.

### 3.1 Entity Mapping: Natural Language to Code Space

Title: Natural Language to Code Entity Mapping
```mermaid
classDiagram
    class RawScript {
        <<Natural Language>>
        "User-written story"
    }

    class ScriptData {
        <<Code Entity>>
        title: string
        characters: Character[]
        scenes: Scene[]
        storyParagraphs: Paragraph[]
    }

    class Shot {
        <<Code Entity>>
        id: string
        description: string
        cameraAngle: string
        visualPrompt: string
    }

    RawScript --|> ScriptData : "parseScriptToData() (Agent 1)"
    ScriptData --|> Shot : "generateShotList() (Agent 2)"
```
**Sources:** [services/geminiService.ts:54-157](), [types.ts:1-50]()

### 3.2 Key AI Agents
-   **Agent 1 (Script Structuring)**: Uses `gemini-2.5-flash` with a strict `responseSchema`. It extracts metadata and establishes relationships (e.g., linking a `storyParagraph` to a `sceneRefId`) [services/geminiService.ts:75-122]().
-   **Agent 2 (Shot Generation)**: Iterates through the scenes. It receives scene context (location, time, atmosphere) and character descriptions to generate a sequence of shots [services/geminiService.ts:167-196]().

---

## 4. Script Manifest View

Once analysis is complete, the `renderScriptManifest` function displays the structured data. This view provides the user with a high-level overview of the production assets before proceeding to Phase 02.

### 4.1 Manifest Components
-   **Project Metadata**: Displays the title, genre, and target duration [components/StageScript.tsx:238-255]().
-   **Character List**: A grid of cards showing the name, age, and personality of extracted characters [components/StageScript.tsx:265-285]().
-   **Scene & Storyboard**: Lists scenes with their respective atmosphere and the specific narrative paragraphs associated with them [components/StageScript.tsx:310-335]().

**Sources:** [components/StageScript.tsx:218-350]()

## 5. Error Handling and Resilience

The analysis process includes several safety mechanisms:
-   **Retry Logic**: `retryOperation` handles `429 (Resource Exhausted)` errors from the Gemini API using exponential backoff [services/geminiService.ts:22-40]().
-   **JSON Cleaning**: `cleanJsonString` removes Markdown fences (e.g., \` \` \`json) that AI models often include in responses [services/geminiService.ts:43-48]().
-   **Context Limiting**: The raw script input is sliced to 30,000 characters to prevent exceeding model context windows [services/geminiService.ts:66]().

**Sources:** [services/geminiService.ts:21-66]()

---

# Page: Phase 02 — Assets & Casting (StageAssets)

# Phase 02 — Assets & Casting (StageAssets)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StageAssets.tsx
- services/geminiService.ts

</details>



Phase 02 focuses on the visual synthesis of the production's foundation. It transforms the textual entities extracted in Phase 01 (Characters and Scenes) into visual reference assets. This stage is critical for maintaining character consistency and establishing the environmental aesthetic before entering the Director Workbench.

### Overview of Asset Generation
The `StageAssets` component provides a dual-interface for managing "Casting" (Characters) and "Location Scouting" (Scenes). It leverages Agent 4 (Image Generation) and Agent 6 (Character Consistency) from the `geminiService` to create high-fidelity reference images that are persisted directly into the `ProjectState`.

**Key Responsibilities:**
- **Base Look Generation:** Creating the primary reference image for each character and scene.
- **Wardrobe System:** Managing `CharacterVariation` entities to handle different outfits or states while maintaining facial consistency.
- **Batch Processing:** Sequential generation of all missing assets with built-in rate-limit mitigation.
- **Visual Prompt Refinement:** Automatically generating detailed visual descriptions if they were not provided during the script breakdown.

---

### Data Flow and State Persistence

The component operates as a controlled view of the `project.scriptData`. Any generation or modification triggers the `updateProject` callback, which propagates changes back to the root `App.tsx` state and subsequently to IndexedDB.

#### Asset Generation Lifecycle
1.  **Trigger:** User clicks "Generate" on a specific card or "Batch Generate" for a category [components/StageAssets.tsx:20-21]().
2.  **Prompt Acquisition:** The system checks for an existing `visualPrompt`. If missing, it calls `generateVisualPrompts` to create one based on the entity's metadata [components/StageAssets.tsx:26-30]().
3.  **Synthesis:** `generateImage` is called. For character variations, the "Base Look" reference image is passed as a context buffer to ensure facial consistency [components/StageAssets.tsx:115-119]().
4.  **Persistence:** The resulting URL (typically a base64 or blob string) is inserted into the `scriptData` object, and `updateProject` is invoked to sync the state [components/StageAssets.tsx:46]().

**Sources:** [components/StageAssets.tsx:20-54](), [services/geminiService.ts:157-196]()

---

### Character Consistency and Wardrobe System

The "Wardrobe" feature allows the creation of `CharacterVariation` objects. This is essential for scripts where characters change clothes or appearance across scenes.

#### Implementation Details
- **Base Reference:** When generating a variation, the `Character.referenceImage` (Base Look) is used as a reference for the AI model [components/StageAssets.tsx:115]().
- **Prompt Enhancement:** The system automatically prepends character identity instructions to the variation prompt: `Character: ${char.name}. ${variation.visualPrompt}. Keep facial features consistent with reference.` [components/StageAssets.tsx:117]().
- **Data Structure:** Variations are stored in an array within the `Character` object [types.ts: Character.variations]().

**Asset Generation Logic**
```mermaid
graph TD
    A["User: Generate Variation"] --> B["Retrieve Base Look (Character.referenceImage)"]
    B --> C["Construct Enhanced Prompt"]
    C --> D["geminiService.generateImage(prompt, [refImage])"]
    D --> E["Update Character.variations[i].referenceImage"]
    E --> F["App.updateProject()"]
```
**Sources:** [components/StageAssets.tsx:107-133](), [types.ts:32-47]()

---

### Batch Generation and Rate Limiting

To avoid `429 Resource Exhausted` errors from the Gemini API, `StageAssets` implements a sequential batch processing queue.

#### Rate-Limit Mitigation Strategy
1.  **Sequential Execution:** The system uses a `for` loop rather than `Promise.all` to ensure requests are handled one at a time [components/StageAssets.tsx:75-81]().
2.  **Artificial Delay:** A `3000ms` sleep timer is inserted between consecutive requests in a batch [components/StageAssets.tsx:77]().
3.  **Retry Logic:** At the service level, `retryOperation` provides exponential backoff for any transient 429 errors [services/geminiService.ts:22-40]().

#### Progress Tracking
The `batchProgress` state tracks the `current` and `total` count, which is rendered as a global progress overlay to prevent user interaction during the sensitive generation phase [components/StageAssets.tsx:159-168]().

**Sources:** [components/StageAssets.tsx:56-84](), [services/geminiService.ts:22-40]()

---

### Component Architecture

The interface is divided into two main sections: **Character Casting** and **Scene Concept**.

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Character Grid** | `project.scriptData.characters` | Displays cards for each character with "Base Look" status. |
| **Scene Grid** | `project.scriptData.scenes` | Displays environment concepts for location scouting. |
| **Wardrobe Modal** | `selectedCharId` state | A specialized UI for adding and generating character outfits. |
| **Batch Actions** | `handleBatchGenerate` | Logic for processing all missing assets in a category. |

#### System Entity Mapping
The following diagram bridges the UI concepts to the underlying code entities and service calls.

```mermaid
graph LR
    subgraph "UI Layer (StageAssets.tsx)"
        UI_CHAR["Character Card"]
        UI_SCENE["Scene Card"]
        UI_MODAL["Wardrobe Modal"]
    end

    subgraph "Logic Layer"
        HGA["handleGenerateAsset"]
        HGV["handleGenerateVariation"]
        UP["updateProject (callback)"]
    end

    subgraph "Service Layer (geminiService.ts)"
        GVP["generateVisualPrompts"]
        GI["generateImage"]
    end

    UI_CHAR --> HGA
    UI_SCENE --> HGA
    UI_MODAL --> HGV
    
    HGA --> GVP
    HGA --> GI
    HGV --> GI
    
    GI --> UP
    UP --> DB[("IndexedDB (storageService)")]
```
**Sources:** [components/StageAssets.tsx:1-156](), [services/geminiService.ts:11-54]()

---

### Key Functions Reference

#### `handleGenerateAsset(type, id)`
Main entry point for single asset generation. It resolves the prompt (generating one if necessary) and updates the specific character or scene in the `scriptData` [components/StageAssets.tsx:20-54]().

#### `handleBatchGenerate(type)`
Filters the `scriptData` for items missing `referenceImage` and iterates through them using `handleGenerateAsset`, respecting the 3-second throttle [components/StageAssets.tsx:56-84]().

#### `handleGenerateVariation(charId, varId)`
Specialized generator for wardrobe items. It explicitly pulls the character's primary `referenceImage` to pass to the AI as a visual constraint [components/StageAssets.tsx:107-133]().

**Sources:** [components/StageAssets.tsx:20-133]()

---

# Page: Phase 03 — Director Workbench (StageDirector)

# Phase 03 — Director Workbench (StageDirector)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StageDirector.tsx
- services/geminiService.ts

</details>



The **Director Workbench** (`StageDirector`) is the central creative hub where the abstract shot list is transformed into visual assets. This phase manages the generation of keyframes (images) and video intervals, utilizing a **Reference Resolution Engine** to maintain visual consistency across scenes and characters.

## 1. UI Architecture: Dual-View System

`StageDirector.tsx` implements a dual-view interface to balance high-level project management with granular shot editing.

### Grid Overview (Canvas)
The main area displays a scrollable grid of all shots in the project. Each card shows the current status of the `start` keyframe and the `videoUrl` if generated.
- **Batch Controls**: Located at the top, allowing for "Batch Generate All Start Frames" [components/StageDirector.tsx:151-218]().
- **Shot Selection**: Clicking a shot card sets the `activeShotId`, triggering the Workbench Sidebar [components/StageDirector.tsx:12]().

### Workbench Sidebar (Inspector)
When a shot is selected, a sidebar slides in to provide detailed controls:
- **Visual Prompt Editing**: Users can refine the `visualPrompt` for specific keyframes [components/StageDirector.tsx:70]().
- **Keyframe Lifecycle**: Buttons to trigger `handleGenerateKeyframe` for both `start` and `end` types [components/StageDirector.tsx:66]().
- **Video Controls**: Access to `handleGenerateVideo` and motion strength parameters [components/StageDirector.tsx:109]().

**Sources:** [components/StageDirector.tsx:1-25](), [components/StageDirector.tsx:265-280]()

---

## 2. Reference Resolution Engine

The `getRefImagesForShot` function is the core mechanism for visual consistency. It resolves which reference images (from Phase 02) should be passed to the AI model to guide the generation of a specific shot.

### Resolution Logic Hierarchy
1.  **Scene Priority**: The engine first fetches the `referenceImage` for the `sceneId` associated with the shot [components/StageDirector.tsx:34-38]().
2.  **Character Variation**: If the shot has a specific `characterVariation` selected, that variation's image is prioritized over the base look [components/StageDirector.tsx:46-54]().
3.  **Base Character Fallback**: If no variation is specified, it falls back to the character's base `referenceImage` [components/StageDirector.tsx:57-59]().

### Data Flow: Reference Resolution
The following diagram illustrates how `getRefImagesForShot` bridges the `ProjectState` data to the `geminiService`.

**Reference Resolution Mapping**
```mermaid
graph TD
    subgraph "ProjectState (Data Space)"
        A["Shot.sceneId"]
        B["Shot.characterVariations"]
        C["Shot.characters"]
    end

    subgraph "StageDirector Logic (Reference Resolution Engine)"
        D["getRefImagesForShot()"]
        E{"Variation Selected?"}
        F["Fetch Scene.referenceImage"]
    end

    subgraph "geminiService (AI Space)"
        G["generateImage(prompt, referenceImages)"]
    end

    A --> F
    F --> D
    B --> E
    E -- "Yes" --> H["Fetch CharacterVariation.referenceImage"]
    E -- "No" --> I["Fetch Character.referenceImage"]
    H --> D
    I --> D
    D --> G
```
**Sources:** [components/StageDirector.tsx:31-64](), [services/geminiService.ts:157-193]()

---

## 3. Keyframe & Video Generation Lifecycles

### Keyframe Generation (`handleGenerateKeyframe`)
Keyframes represent the visual anchors of a shot.
1.  **State Initialization**: Sets `processingState` to show a loading spinner on the specific keyframe slot [components/StageDirector.tsx:72]().
2.  **Image Synthesis**: Calls `generateImage` (Agent 4/6) with the resolved reference images [components/StageDirector.tsx:76]().
3.  **Immutable Update**: Uses a mapping pattern to update the specific shot's `keyframes` array within the `ProjectState` [components/StageDirector.tsx:78-100]().

### Video Generation (`handleGenerateVideo`)
The system supports two modes of video generation:
- **I2V (Image-to-Video)**: Used when only a `start` keyframe is present.
- **Interpolation**: Triggered when both `start` and `end` keyframes are provided, allowing the AI to morph between two visual states [components/StageDirector.tsx:128-136]().

**Director Workflow State Machine**
```mermaid
stateDiagram-v2
    [*] --> Shot_Pending: Shot Created
    Shot_Pending --> Keyframe_Generating: handleGenerateKeyframe('start')
    Keyframe_Generating --> Start_Frame_Ready: generateImage() Success
    
    state Start_Frame_Ready {
        [*] --> Video_Generating: handleGenerateVideo()
        Video_Generating --> Video_Ready: generateVideo() [I2V Mode]
    }
    
    Start_Frame_Ready --> End_Frame_Generating: handleGenerateKeyframe('end')
    End_Frame_Generating --> Dual_Frames_Ready: generateImage() Success
    
    state Dual_Frames_Ready {
        [*] --> Interpolating: handleGenerateVideo()
        Interpolating --> Video_Ready: generateVideo() [Morph Mode]
    }
```
**Sources:** [components/StageDirector.tsx:66-107](), [components/StageDirector.tsx:109-149]()

---

## 4. Implementation Details

### Batch Processing and Rate Limiting
To prevent `429 Resource Exhausted` errors from the Gemini API, `handleBatchGenerateImages` implements a sequential processing loop with a hardcoded delay.
- **Sequential Execution**: Shots are processed one by one using an `async for` loop [components/StageDirector.tsx:173]().
- **Delay Buffer**: A `3000ms` delay is enforced between every API call in the batch [components/StageDirector.tsx:175]().
- **Progress Tracking**: The `batchProgress` state updates the UI with "X of Y" status [components/StageDirector.tsx:178-182]().

### The `updateShot` Pattern
To maintain state purity in React, `StageDirector` uses a helper function `updateShot` to perform immutable updates on the `project.shots` array.
- **Signature**: `(shotId: string, transform: (s: Shot) => Shot) => void` [components/StageDirector.tsx:26]().
- **Logic**: It maps over the shots, applies the transformation function only to the matching ID, and then calls the global `updateProject` [components/StageDirector.tsx:27-29]().

### Video Intervals
The `VideoInterval` object is used to track generation metadata. Even for legacy projects, the system "backfills" an interval object during generation to ensure compatibility with the video player [components/StageDirector.tsx:117-124]().

**Sources:** [components/StageDirector.tsx:26-30](), [components/StageDirector.tsx:151-218](), [components/StageDirector.tsx:117-124]()

---

# Page: Phase 04 — Export & Rendering (StageExport)

# Phase 04 — Export & Rendering (StageExport)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StageExport.tsx

</details>



The **Export & Rendering** phase is the final stage of the CineGen AI Director production pipeline. It provides a centralized dashboard for monitoring the completion status of all generated video intervals, visualizing the sequence timeline, and exporting the final production assets including master sequences, metadata, and source files.

## Overview and Progress Tracking

`StageExport.tsx` functions as a project-level audit tool. It calculates the overall project completion percentage by verifying the presence of `videoUrl` within each shot's `VideoInterval` object.

### Progress Calculation
The component calculates progress using a simple ratio of completed shots to total shots defined in the script breakdown.

| Metric | Calculation Logic |
| :--- | :--- |
| **Completed Shots** | `project.shots.filter(s => s.interval?.videoUrl)` [components/StageExport.tsx:10-10]() |
| **Total Progress** | `(completedShots.length / totalShots) * 100` [components/StageExport.tsx:12-12]() |
| **Est. Duration** | Sum of `s.interval.duration` (defaulting to 3s if undefined) [components/StageExport.tsx:15-15]() |

Sources: [components/StageExport.tsx:9-16]()

---

## Sequence Map Visualizer

The **Sequence Map** is a horizontal timeline visualizer that represents the structural integrity of the project. It provides a granular view of which segments of the narrative have been successfully rendered.

### Implementation Details
The visualizer maps over `project.shots` to generate a flex-based timeline. Each segment's visual state is driven by the completion status of the corresponding video asset.

- **Completed Segments**: Rendered with an indigo background (`bg-indigo-900/40`) and a border (`border-indigo-500/30`) [components/StageExport.tsx:100-101]().
- **Pending Segments**: Rendered in a muted zinc style (`bg-zinc-900`) [components/StageExport.tsx:102-102]().
- **Interactivity**: Each segment includes a hover tooltip showing the shot index and action summary [components/StageExport.tsx:104-116]().

### Data-to-UI Mapping (Sequence Map)

```mermaid
graph TD
    subgraph "ProjectState (Data Space)"
        PS["ProjectState"]
        S["shots: Shot[]"]
        IV["Shot.interval: VideoInterval"]
        URL["videoUrl: string | undefined"]
    end

    subgraph "StageExport (UI Space)"
        SM["Sequence Map Strip"]
        TS["Timeline Segment"]
        ST["Status: READY / IN PROGRESS"]
    end

    PS --> S
    S --> IV
    IV --> URL
    
    URL -- "exists" --> TS
    URL -- "null" --> TS
    
    TS -- "Map items" --> SM
    URL -- "Count / Total" --> ST
```

Sources: [components/StageExport.tsx:87-119](), [types.ts:114-124]()

---

## Export Functions and Metadata

The export section is divided into three primary categories: **Master Sequence**, **Production Metadata**, and **Source Assets**. While the current implementation primarily provides UI placeholders for these triggers, the data flow is designed to aggregate `ProjectState` into industry-standard formats.

### 1. Master Sequence (MP4/MOV)
This trigger is disabled until `progress === 100` [components/StageExport.tsx:125-125](). It is intended to trigger a client-side concatenation or a cloud-render request of all `videoUrl` blobs identified in the shot list.

### 2. Production Metadata (EDL/XML)
This allows for "Round-tripping" to Professional NLEs (Non-Linear Editors) like DaVinci Resolve or Premiere Pro.
- **EDL (Edit Decision List)**: Captures the sequence of shots and durations.
- **XML (FCPXML)**: Captures richer metadata including character names and shot descriptions.

### 3. Source Assets
Exports the raw materials generated during Phase 02 and Phase 03:
- **Character Reference Sheets**: `Character.imageUrl`.
- **Keyframes**: `Keyframe.imageUrl`.
- **Prompt Manifest**: The visual prompts generated by Agent 3 in `geminiService`.

### Export Logic Flow

```mermaid
graph LR
    A["StageExport.tsx"] --> B{Check Progress}
    B -- "Progress < 100%" --> C["Disable Download Buttons"]
    B -- "Progress == 100%" --> D["Enable Export Options"]
    
    D --> E["Master Sequence (.mp4)"]
    D --> F["Metadata (.xml/.edl)"]
    D --> G["Source Bundle (.zip)"]
    
    E -.-> H["Aggregate project.shots[].interval.videoUrl"]
    F -.-> I["Transform project.shots to Timeline XML"]
    G -.-> J["Collect all Blob URLs from IndexedDB"]
```

Sources: [components/StageExport.tsx:123-140](), [types.ts:80-124]()

---

## Render Logs and Audit Trail

The bottom section of the interface (referenced in the UI as "Render Logs") serves as a diagnostic area. It displays the status of the underlying generation engine.

- **Status Badge**: Displays `READY` only when all shots have valid `videoUrl` entries [components/StageExport.tsx:31-32]().
- **Target Comparison**: Displays the `estimatedDuration` against the `project.targetDuration` defined in Phase 01 to ensure the generated content meets the script requirements [components/StageExport.tsx:58-65]().

Sources: [components/StageExport.tsx:30-34](), [components/StageExport.tsx:51-67]()

---

# Page: AI Services Layer

# AI Services Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- services/geminiService.ts

</details>



The **AI Services Layer** is the core intelligence engine of CineGen, responsible for transforming raw natural language scripts into structured cinematic data and visual assets. It leverages the **Google Generative AI** (Gemini) suite through a multi-agent pipeline where different models are specialized for text analysis, image synthesis, and video generation.

The integration is centralized in `services/geminiService.ts`, which manages API authentication, model orchestration, and error handling (such as exponential backoff for rate limits).

### Multi-Agent Pipeline Overview

The production process is divided into eight specialized agents that operate sequentially or in parallel depending on the production phase.

| Agent | Role | Model Used |
| :--- | :--- | :--- |
| **Agent 1 & 2** | Script Structuring & Scene Breakdown | `gemini-2.5-flash` |
| **Agent 3** | Visual Prompt Engineering | `gemini-2.5-flash` |
| **Agent 4 & 6** | Character & Scene Asset Synthesis | `gemini-2.5-flash-image` |
| **Agent 8** | Video Preview Generation | `veo-3.1-fast-generate-preview` |

**Sources:**
- [services/geminiService.ts:50-53]()
- [services/geminiService.ts:69-70]()

### Integration Architecture

The following diagram illustrates how the `geminiService` bridges the gap between high-level user intent and concrete code entities.

**AI Service Flow: Script to Structure**

```mermaid
graph TD
    User["User Script (Text)"] --> parseScript["parseScriptToData()"]
    subgraph "geminiService.ts"
        parseScript --> client["getAiClient()"]
        client --> flashModel["Model: gemini-2.5-flash"]
        flashModel --> schema["responseSchema (JSON)"]
    end
    schema --> scriptData["Interface: ScriptData"]
    scriptData --> chars["Character[]"]
    scriptData --> scenes["Scene[]"]
    scriptData --> story["StoryParagraph[]"]

    style flashModel stroke-dasharray: 5 5
```

**Sources:**
- [services/geminiService.ts:16-19]()
- [services/geminiService.ts:54-124]()
- [services/geminiService.ts:138-155]()

### Core Service Components

#### API Configuration and Resilience
The service uses a runtime configuration pattern via `setGlobalApiKey`. To handle the high volume of requests during batch generation (e.g., generating 20 shots at once), a `retryOperation` wrapper implements exponential backoff specifically for `429 RESOURCE_EXHAUSTED` errors.

- **Global Key Management**: `setGlobalApiKey(key: string)` [services/geminiService.ts:11-13]()
- **Retry Logic**: `retryOperation<T>(operation, maxRetries, baseDelay)` [services/geminiService.ts:22-40]()

#### Structured Data Extraction
The system utilizes `responseMimeType: "application/json"` and a strict `responseSchema` to ensure that the AI output can be directly cast into TypeScript interfaces like `ScriptData` and `Shot[]`.

- **Script Ingestion**: `parseScriptToData` extracts the manifest (characters, scenes, paragraphs). [services/geminiService.ts:54-155]()
- **Shot Generation**: `generateShotList` breaks scenes into specific camera blocking. [services/geminiService.ts:157-196]()

---

### Detailed Service Areas

The AI Services Layer is further documented in the following child pages:

#### [geminiService — Script and Shot Generation (Agents 1–3)](#4.1)
Covers the logic for transforming raw text into a production-ready manifest.
- **Agent 1/2**: Script parsing with `responseSchema` and ID normalization for relational integrity.
- **Agent 2**: Sequential shot generation using a `BATCH_SIZE=1` pattern with a 1500ms delay to respect rate limits.
- **Agent 3**: Visual prompt generation that converts personality traits into descriptive physical attributes.

#### [geminiService — Image and Video Generation (Agents 4–8)](#4.2)
Covers the synthesis of visual assets.
- **Agent 4/6**: Image generation using `gemini-2.5-flash-image`, supporting base64 reference images for character consistency.
- **Agent 8**: Video synthesis using `veo-3.1-fast-generate-preview`, including the polling loop for job completion and binary URI retrieval.
- **Resilience**: Detailed implementation of `retryOperation` for handling high-concurrency asset requests.

**Sources:**
- [services/geminiService.ts:11-13]()
- [services/geminiService.ts:22-40]()
- [services/geminiService.ts:54-124]()
- [services/geminiService.ts:157-196]()

---

# Page: geminiService — Script and Shot Generation (Agents 1–3)

# geminiService — Script and Shot Generation (Agents 1–3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- services/geminiService.ts

</details>



The `geminiService.ts` module acts as the core orchestration layer for AI-driven production. It utilizes the Google Gemini API (specifically `gemini-2.5-flash`) to transform raw natural language scripts into structured data models and cinematic shot lists. This page details the first three agents in the pipeline: Script Ingestion, Scene Breakdown, and Shot List Generation.

## 1. API Configuration and Lifecycle

The service manages the Gemini API lifecycle through a global runtime key and a centralized client factory. This allows the application to handle API keys provided via environment variables or user input during the "Getting Started" phase.

### Key Functions
- `setGlobalApiKey(key: string)`: Updates the `runtimeApiKey` module-level variable [services/geminiService.ts:11-13]().
- `getAiClient()`: Instantiates a new `GoogleGenAI` client using the current `runtimeApiKey`. It throws an error if the key is missing [services/geminiService.ts:16-19]().
- `retryOperation<T>(...)`: A wrapper for AI calls that implements exponential backoff specifically for `429` (Rate Limit) and `RESOURCE_EXHAUSTED` errors [services/geminiService.ts:22-40]().

### Sources:
- [services/geminiService.ts:4-40]()

---

## 2. Agent 1 & 2: Script Ingestion (parseScriptToData)

This agent performs the transition from "Natural Language Space" (raw text) to "Code Entity Space" (the `ScriptData` interface). It uses a strict JSON schema to ensure the AI returns data compatible with the application's internal types.

### Implementation Details
The `parseScriptToData` function sends the raw script text to the model with a `responseMimeType: "application/json"` configuration [services/geminiService.ts:54-73]().

**Response Schema Definition:**
The agent enforces a structured output including:
- **Metadata:** Title, Genre, Logline [services/geminiService.ts:78-80]().
- **Characters:** Mapping name, gender, age, and personality to a unique ID [services/geminiService.ts:81-94]().
- **Scenes:** Extracting location, time, and atmosphere [services/geminiService.ts:95-107]().
- **Story Paragraphs:** Breaking the text into chunks linked to `sceneRefId` [services/geminiService.ts:108-119]().

**ID Normalization:**
After receiving the JSON, the service performs "ID Normalization," casting all IDs to `String` and initializing empty `variations` arrays for characters to prevent runtime errors in Phase 02 [services/geminiService.ts:137-144]().

### Data Flow: Script Ingestion
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Script Text"]
    end

    subgraph "geminiService (Agent 1/2)"
        B["parseScriptToData()"]
        C["responseSchema (JSON)"]
    end

    subgraph "Code Entity Space (types.ts)"
        D["ScriptData Interface"]
        E["Character[]"]
        F["Scene[]"]
        G["StoryParagraph[]"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
```

### Sources:
- [services/geminiService.ts:54-155]()
- [types.ts:11-42]()

---

## 3. Agent 2: Shot List Generation (generateShotList)

Once the script is structured, the system generates a cinematic shot list. To avoid token limits and potential JSON truncation in long scripts, the system processes scenes sequentially rather than in one large batch.

### Execution Strategy
1. **Sequential Processing:** The service iterates through `scriptData.scenes` [services/geminiService.ts:249-251]().
2. **Batch Size & Delay:** It uses a `BATCH_SIZE = 1` and a `1500 ms` delay between scenes to respect API rate limits [services/geminiService.ts:246-247]().
3. **Context Injection:** For each scene, the prompt includes character visual descriptions, atmosphere, and the specific `storyParagraphs` associated with that scene [services/geminiService.ts:168-193]().

### Shot Schema
Each `Shot` object generated includes:
- `shotNumber` and `type` (e.g., Close-up, Wide).
- `description` (The action occurring).
- `visualPrompt` (Agent 3's initial output).
- `characterIds` (Array of IDs present in the shot) [services/geminiService.ts:206-224]().

### System Mapping: Script to Shots
```mermaid
graph LR
    subgraph "Input Entities"
        SC["Scene (id, location)"]
        SP["StoryParagraphs"]
        CH["Characters"]
    end

    subgraph "Agent 2 Logic"
        PS["processScene()"]
        BL["BATCH_SIZE = 1"]
        DL["1500ms Delay"]
    end

    subgraph "Output Entities"
        SH["Shot[]"]
        VP["visualPrompt"]
        CI["characterIds"]
    end

    SC & SP & CH --> PS
    PS --> BL
    BL --> DL
    DL --> SH
    SH --> VP
    SH --> CI
```

### Sources:
- [services/geminiService.ts:157-263]()
- [types.ts:68-88]()

---

## 4. Agent 3: Visual Prompt Refinement

Agent 3 is technically integrated into the `generateShotList` and `generateVisualPrompts` (if called independently) workflows. Its purpose is to translate the cinematic description into a technical prompt suitable for Image/Video models (Agents 4–8).

### Implementation
The prompt instructions require the AI to:
1. Identify which characters from the `ScriptData` are visible in the shot [services/geminiService.ts:223]().
2. Translate the "Atmosphere" and "Location" into visual descriptors (lighting, color grading).
3. Ensure the `visualPrompt` field in the `Shot` object is ready for the `StageDirector` workbench [services/geminiService.ts:222]().

### Sources:
- [services/geminiService.ts:194-225]()
- [services/geminiService.ts:265-310]()

---

# Page: geminiService — Image and Video Generation (Agents 4–8)

# geminiService — Image and Video Generation (Agents 4–8)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- services/geminiService.ts

</details>



This section details the asset-synthesis layer of the CineGen AI Director. While Agents 1–3 focus on structural analysis and shot listing, Agents 4–8 handle the generation of visual media using the Google Gemini 2.0 and Veo 3.1 models. This layer is responsible for maintaining character consistency through base64 reference injection and managing the asynchronous lifecycle of video generation.

## Visual Generation Architecture

The generation service utilizes a tiered approach to visual synthesis, moving from static character references to dynamic video sequences.

### Asset Synthesis Agents
*   **Agent 4 (Character Synthesis):** Generates "Base Look" reference images for characters using `gemini-2.5-flash-image`.
*   **Agent 6 (Shot Synthesis):** Generates keyframes (Start/End) for specific shots, utilizing reference images from Agent 4 to ensure visual continuity.
*   **Agent 8 (Video Synthesis):** Transforms image pairs into video sequences using `veo-3.1-fast-generate-preview`.

### Data Flow: Natural Language to Visual Asset

The following diagram illustrates how natural language prompts and character metadata are transformed into binary assets through the `geminiService`.

**Diagram: Visual Synthesis Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Character Metadata (id, name, personality)"]
        B["Shot Description (cameraAngle, movement)"]
        C["Visual Prompts (Agent 3 Output)"]
    end

    subgraph "geminiService (Code Entity Space)"
        D["generateImage() [Agent 4/6]"]
        E["generateVideo() [Agent 8]"]
        F["retryOperation()"]
        G["getAiClient()"]
    end

    subgraph "External AI Services"
        H["gemini-2.5-flash-image"]
        I["veo-3.1-fast-generate-preview"]
    end

    A --> D
    C --> D
    D -- "Base64 Reference" --> D
    D -- "Image URIs" --> E
    E --> I
    D --> H
    
    F -. "Wraps" .-> D
    F -. "Wraps" .-> E
    G -- "Provides GoogleGenAI Instance" --> D
    G -- "Provides GoogleGenAI Instance" --> E
```
Sources: [services/geminiService.ts:1-22](), [services/geminiService.ts:51-54]()

---

## Image Generation (Agents 4 & 6)

The `generateImage` function is the primary entry point for all static visual generation. It supports both initial character creation and shot-specific keyframe generation.

### Character Consistency (Agent 4)
When generating character assets, the system requests a "Base Look." Once generated, the resulting image is stored and passed back to the model as a base64-encoded reference in subsequent calls to maintain visual identity across different scenes.

### Keyframe Generation (Agent 6)
For `StageDirector`, `generateImage` is called to produce the `startFrame` and `endFrame` for a `Shot`. It consumes the `visualPrompt` generated by Agent 3 and combines it with the character's reference images.

### Implementation Details
*   **Model:** `gemini-2.5-flash-image` [services/geminiService.ts:70]().
*   **Reference Handling:** The function accepts an optional `referenceImages` array of base64 strings, which are injected into the model's `contents` array to provide visual context.
*   **Retry Logic:** Wrapped in `retryOperation` to handle `429 RESOURCE_EXHAUSTED` errors using exponential backoff [services/geminiService.ts:22-40]().

Sources: [services/geminiService.ts:22-40](), [services/geminiService.ts:69-71]()

---

## Video Generation (Agent 8)

The `generateVideo` function manages the transition from static keyframes to temporal video sequences. This is an asynchronous process involving a polling loop to track generation progress.

### The Veo 3.1 Lifecycle
Unlike image generation, video generation is not instantaneous. The service follows a Submit-Poll-Retrieve pattern.

1.  **Submission:** The service sends the `startFrame` and `endFrame` URIs to the `veo-3.1-fast-generate-preview` model.
2.  **Polling Loop:** The system enters a `while` loop, checking the status of the generation at 2-second intervals.
3.  **URI Retrieval:** Once the status is "SUCCEEDED", the service retrieves the binary URI.
4.  **Key Authorization:** To allow the browser to render the video, the `runtimeApiKey` is appended to the video URI as a query parameter.

**Diagram: Video Generation State Machine**
```mermaid
stateDiagram-v2
    [*] --> "generateVideo() Call"
    "generateVideo() Call" --> "Submit to Veo 3.1"
    "Submit to Veo 3.1" --> "Polling Loop"
    
    state "Polling Loop" {
        "Check Status" --> "Wait 2000ms": Status == PROCESSING
        "Wait 2000ms" --> "Check Status"
    }
    
    "Check Status" --> "Retrieve URI": Status == SUCCEEDED
    "Check Status" --> "Error Handling": Status == FAILED
    
    "Retrieve URI" --> "Append API Key": ?key=runtimeApiKey
    "Append API Key" --> [*]: Return videoUrl
```
Sources: [services/geminiService.ts:9-13](), [services/geminiService.ts:22-35]()

---

## Error Handling and Resiliency

The generation layer is designed to be resilient against the volatile nature of LLM APIs, specifically addressing rate limits and malformed JSON.

### Exponential Backoff (`retryOperation`)
The `retryOperation` utility wraps all critical AI calls. It specifically looks for status code `429` or messages containing `quota` or `RESOURCE_EXHAUSTED` [services/geminiService.ts:30]().

*   **Initial Delay:** 2000ms.
*   **Scaling:** $Delay = baseDelay \times 2^i$.
*   **Max Retries:** 3 [services/geminiService.ts:22-24]().

### JSON Sanitization (`cleanJsonString`)
Since models occasionally wrap JSON in Markdown fences (e.g., ` ```json `), the `cleanJsonString` function uses regex to strip these markers before passing the string to `JSON.parse` [services/geminiService.ts:43-48]().

| Function | Responsibility | Logic |
| :--- | :--- | :--- |
| `retryOperation` | Rate limit handling | Catch 429, wait with backoff, retry |
| `cleanJsonString` | Data integrity | Strip Markdown fences, trim whitespace |
| `getAiClient` | Authentication | Instantiate `GoogleGenAI` with `runtimeApiKey` |

Sources: [services/geminiService.ts:16-19](), [services/geminiService.ts:22-40](), [services/geminiService.ts:43-48]()

---

# Page: Configuration and Tooling

# Configuration and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- index.html
- license.md
- metadata.json
- package.json
- tsconfig.json
- vite.config.ts

</details>



The CineGen AI Director development environment is built on a modern **Vite 6** and **React 19** stack, optimized for high-performance AI interactions and a seamless developer experience. This section outlines the toolchain, module resolution strategies, environment configuration, and the licensing framework governing the project.

The system utilizes a hybrid dependency model, combining local development tools with CDN-delivered runtime assets to ensure compatibility with specific AI execution environments.

### System Configuration Overview

The application is configured as a modern TypeScript SPA (Single Page Application). It leverages Vite's fast HMR (Hot Module Replacement) and a custom path aliasing system to maintain a clean directory structure.

Vite Configuration to Runtime Bridge:
```mermaid
graph TD
    subgraph "Build Time (Vite 6)"
        "vite.config.ts" --> "env_loading[loadEnv]"
        "env_loading" --> "define_block[define: process.env]"
        "alias_config[resolve.alias: @]" --> "ts_config[tsconfig.json: paths]"
    end

    subgraph "Runtime (Browser)"
        "index.html" --> "import_map[importmap]"
        "import_map" --> "react_dep[React 19.2]"
        "import_map" --> "genai_dep[@google/genai]"
        "define_block" --> "gemini_svc[geminiService.ts]"
    end

    "ts_config" -.-> "ide_support[IDE Intelligence]"
```
Sources: [vite.config.ts:1-23](), [index.html:42-52](), [tsconfig.json:21-25]()

### Build System and Dependencies

The project uses **Vite 6.2.0** as the primary build tool and development server [package.json:21-21](). While standard dependencies like `react` and `@google/genai` are listed in `package.json`, the production runtime resolves these via a `script type="importmap"` in `index.html` [index.html:42-52](). This approach ensures that the application uses optimized versions of these libraries from `aistudiocdn.com`.

Key aspects of the build system include:
*   **Path Aliasing**: The `@` symbol is mapped to the root directory, allowing for clean imports across the codebase [vite.config.ts:17-21]().
*   **TypeScript Configuration**: Targets `ES2022` and uses `bundler` module resolution to align with Vite's expectations [tsconfig.json:3-16]().
*   **Styling**: Tailwind CSS is loaded via CDN for rapid UI development and styling of the "Sony Style" dark theme [index.html:7-7]().

For details, see [Build System and Dependencies](#5.1).

### Environment Variable Handling

Security and flexibility in API management are handled through Vite's `define` configuration. The system specifically looks for a `GEMINI_API_KEY` in the environment files [vite.config.ts:14-15]().

Variable Mapping:
| Source Env | Target Process Variable | Usage |
| :--- | :--- | :--- |
| `GEMINI_API_KEY` | `process.env.GEMINI_API_KEY` | Primary key for Gemini Pro/Flash/Veo models |
| `GEMINI_API_KEY` | `process.env.API_KEY` | Legacy/Alternative alias for service compatibility |

Sources: [vite.config.ts:13-16]()

### Licensing and Attribution

CineGen AI Director is released under the **AniKuku Community License (ACL) v1.0**. This license is designed to encourage personal, educational, and research use while protecting the intellectual property and branding of AniKuku.com [license.md:1-7]().

License Compliance Flow:
```mermaid
graph TD
    "user[User/Developer]" -- "Uses Software" --> "check_use{Commercial Use?}"
    "check_use" -- "No (Research/Edu)" --> "attr_req[Mandatory Attribution]"
    "check_use" -- "Yes" --> "comm_lic[Contact CineGen@ullrai.com]"
    
    subgraph "ACL v1.0 Requirements"
        "attr_req" --> "link1[Hyperlink to AniKuku.com]"
        "attr_req" --> "link2[Hyperlink to Source Repo]"
        "link1" & "link2" --> "visibility[Must be visible & no-login]"
    end
```
Sources: [license.md:4-39]()

The license strictly prohibits the removal of attribution or misrepresentation of the software's origin [license.md:41-47](). For details, see [Licensing and Attribution](#5.2).

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- index.html
- package.json
- tsconfig.json
- vite.config.ts

</details>



This page details the technical infrastructure of CineGen AI Director, covering the build pipeline, dependency management, and environmental configuration. The project utilizes a modern **Vite 6** and **React 19** stack, optimized for fast development and lightweight production builds through the use of browser-native features like Import Maps and CDN-hosted assets.

## Core Technology Stack

The application is built as a Single Page Application (SPA) using a strictly typed TypeScript environment.

| Component | Technology | Version / Source |
| :--- | :--- | :--- |
| **Build Tool** | Vite | `^6.2.0` [package.json:21-21]() |
| **Frontend Library** | React | `^19.2.0` [package.json:12-12]() |
| **Language** | TypeScript | `~5.8.2` [package.json:20-20]() |
| **Styling** | Tailwind CSS | CDN-loaded [index.html:7-7]() |
| **AI SDK** | Google Generative AI | `^1.30.0` [package.json:14-14]() |
| **Icons** | Lucide React | `^0.554.0` [package.json:15-15]() |

**Sources:** [package.json:1-24](), [index.html:1-58]()

## Module Resolution and Import Maps

CineGen employs a hybrid dependency strategy. While dependencies are declared in `package.json` for development and type-checking, the runtime resolution for key libraries is handled via an **Import Map** in the HTML entry point.

### Import Map Implementation
The `index.html` file defines a `type="importmap"` block. This allows the browser to resolve ES module imports directly from a CDN, reducing the final bundle size and leveraging browser caching.

```mermaid
graph TD
    subgraph "Browser Runtime"
        A["index.tsx"] -- "import { useState } from 'react'" --> B["Import Map Lookup"]
        B -- "react" --> C["https://aistudiocdn.com/react@^19.2.0"]
        B -- "@google/genai" --> D["https://aistudiocdn.com/@google/genai@^1.30.0"]
        B -- "lucide-react" --> E["https://aistudiocdn.com/lucide-react@^0.554.0"]
    end
```

**Sources:** [index.html:42-52]()

### Path Aliasing
The system uses a `@` alias to represent the project root, simplifying imports across the directory structure. This is configured in both the TypeScript compiler and the Vite bundler.

*   **TypeScript Configuration**: Defined in `tsconfig.json` under `compilerOptions.paths` [tsconfig.json:21-25]().
*   **Vite Configuration**: Defined in `vite.config.ts` using `path.resolve` [vite.config.ts:17-21]().

## Build Configuration (vite.config.ts)

The `vite.config.ts` file orchestrates the development server and the production build process.

### Environment Variable Injection
The build system specifically handles the `GEMINI_API_KEY` to ensure it is available to the `geminiService`. Vite loads variables from `.env` files and injects them into the global `process.env` object during the build [vite.config.ts:6-16]().

### Development Server
The server is configured to run on port `3000` and is accessible via `0.0.0.0` to allow for network-wide testing [vite.config.ts:8-11]().

**Sources:** [vite.config.ts:1-24]()

## Dependency Flow and Entity Mapping

The following diagram illustrates how build-time configurations (Vite/TS) map to the runtime environment and the code entities that consume them.

**Build-to-Runtime Entity Map**
```mermaid
graph LR
    subgraph "Build System (Node.js)"
        ViteConfig["vite.config.ts"]
        TSConfig["tsconfig.json"]
        PkgJson["package.json"]
    end

    subgraph "Code Entity Space"
        GeminiSvc["geminiService.ts"]
        AppRoot["index.tsx"]
        StorageSvc["storageService.ts"]
    end

    ViteConfig -- "Defines process.env.API_KEY" --> GeminiSvc
    TSConfig -- "Enables @/ Path Alias" --> AppRoot
    PkgJson -- "Provides Types for" --> StorageSvc
    
    subgraph "Runtime (Browser)"
        HTML["index.html"]
        ImpMap["Import Map"]
    end

    HTML -- "Loads" --> AppRoot
    ImpMap -- "Resolves React/GenAI" --> GeminiSvc
```

**Sources:** [vite.config.ts:13-16](), [tsconfig.json:21-25](), [index.html:42-52]()

## TypeScript Configuration

The project uses `ES2022` as the target for modern browser compatibility.

| Setting | Value | Purpose |
| :--- | :--- | :--- |
| `target` | `ES2022` | Modern JS feature support [tsconfig.json:3-3]() |
| `moduleResolution` | `bundler` | Optimized for Vite's resolution logic [tsconfig.json:16-16]() |
| `jsx` | `react-jsx` | Enables React 19 JSX transform [tsconfig.json:20-20]() |
| `noEmit` | `true` | Vite handles transpilation; TS is for type-checking only [tsconfig.json:27-27]() |

**Sources:** [tsconfig.json:1-29]()

## Available Scripts

The project provides standard NPM scripts for the development lifecycle:

1.  **`npm run dev`**: Starts the Vite development server at `http://localhost:3000` [package.json:7-7]().
2.  **`npm run build`**: Generates a production-ready build in the `dist/` directory [package.json:8-8]().
3.  **`npm run preview`**: Serves the local production build for final testing [package.json:9-9]().

**Sources:** [package.json:6-10]()

---

# Page: Licensing and Attribution

# Licensing and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- license.md

</details>



This page details the **AniKuku Community License (ACL) v1.0**, which governs the use, modification, and distribution of the CineGen-ShortDrama codebase. The license is designed to foster an open-source community for research and education while protecting the intellectual property and branding of AniKuku.com for commercial applications.

## 1. License Overview (ACL v1.0)

The Software is licensed under the AniKuku Community License (ACL) v1.0 [license.md:1-2](). It grants specific permissions for non-commercial use while enforcing strict attribution requirements for any public deployment or redistribution.

### Permitted Uses
Subject to the terms of the ACL, users are granted permission to use, copy, modify, and distribute the Software for the following purposes [license.md:4-7]():
*   **Personal Use:** Individual projects and local experimentation.
*   **Educational Use:** Classroom instruction, tutorials, and learning.
*   **Research:** Academic or private research into AI-driven cinematography and script-to-video pipelines.
*   **Non-Commercial Purposes:** Any use that does not involve the sale of the software, SaaS subscriptions, or revenue generation through its deployment.

### Prohibited Actions
The following actions are strictly prohibited under the ACL [license.md:41-47]():
*   **License Removal:** Removing the `license.md` file or the license header from the source code.
*   **Misrepresentation:** Falsely claiming the software was developed by another entity.
*   **Trademark Infringement:** Using AniKuku branding or trademarks beyond the scope of the required attribution links.

## 2. Mandatory Attribution Requirements

Any public use, redistribution, or modification of CineGen-ShortDrama—including hosting the application as a service (SaaS)—must adhere to the attribution standards defined in Section 2 of the license [license.md:10-12]().

### Required Links
The following two hyperlinks must be clearly and prominently displayed [license.md:14-15]():
1.  **AniKuku Official Site:** `https://AniKuku.com`
2.  **Source Repository:** The original GitHub repository link for CineGen-ShortDrama.

### Display Standards
To comply with the license, these links must meet the following technical and UI criteria [license.md:17-21]():
*   **Visibility:** Must be in a reasonable location such as a footer, "About" page, or UI credits section.
*   **Accessibility:** Must be publicly accessible and not hidden behind login walls or authentication screens.
*   **SEO Integrity:** Links must **not** use `rel="nofollow"` or other attributes designed to suppress search engine indexing or attribution value.

### Logic Flow: Attribution Compliance

The following diagram illustrates the decision logic for determining if a deployment is compliant with the ACL v1.0.

**Attribution Compliance Workflow**
```mermaid
graph TD
    subgraph "License Logic"
    A["Start: Deploy/Distribute Software"] --> B{"Is it Public?"}
    B -- "No (Private/Local)" --> C["No Attribution Required"]
    B -- "Yes" --> D{"Commercial Use?"}
    
    D -- "Yes" --> E{"Has Commercial License?"}
    E -- "No" --> F["VIOLATION: Contact CineGen@ullrai.com"]
    E -- "Yes" --> G["Follow Custom License Terms"]
    
    D -- "No (Personal/Edu)" --> H{"Hyperlinks Present?"}
    H -- "No" --> I["VIOLATION: Add Links to AniKuku.com"]
    H -- "Yes" --> J{"Hidden or 'nofollow'?"}
    J -- "Yes" --> I
    J -- "No" --> K["COMPLIANT"]
    end
```
**Sources:** [license.md:10-21](), [license.md:29-39]()

## 3. Commercial Use and Modifications

The ACL distinguishes between community contributions and commercial exploitation.

### Modifications and Derivatives
Users are permitted to create derivative works and modify the source code, provided that the original `license.md` is included in the distribution and all attribution requirements are preserved [license.md:23-27]().

### Commercial Licensing
Commercial use is defined as any use not covered under personal, educational, or research categories [license.md:8-9](). A separate **Commercial License** is required if a user intends to [license.md:29-36]():
*   Use the software commercially without visible hyperlinks.
*   Remove the mandatory attribution from the UI.
*   Embed the CineGen engine into a proprietary product without providing credit.

**Contact for Commercial Inquiries:** `CineGen@ullrai.com` [license.md:38-39]()

## 4. Legal Disclaimer

The software is provided on an "AS IS" basis. The authors and copyright holders (AniKuku.com) provide no warranties regarding the software's fitness for a particular purpose and shall not be held liable for any claims or damages arising from its use [license.md:48-53](). By using or distributing the software, the user signifies acceptance of these terms [license.md:54-56]().

### Summary Table: ACL v1.0 Permissions

| Feature | Community (ACL v1.0) | Commercial License |
| :--- | :--- | :--- |
| **Personal/Research Use** | Permitted | Permitted |
| **Modify Source Code** | Permitted | Permitted |
| **Redistribute** | Permitted (with ACL) | Permitted (Custom) |
| **Remove Hyperlinks** | **Prohibited** | Permitted |
| **SaaS Deployment** | Permitted (with Links) | Permitted (White-label) |
| **Contact Requirement** | N/A | CineGen@ullrai.com |

**Sources:** [license.md:1-57]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_EN.md
- components/StageAssets.tsx
- components/StageDirector.tsx
- components/StageExport.tsx
- license.md
- services/geminiService.ts
- services/storageService.ts
- types.ts

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and UI labels used within the CineGen AI Director. It serves as a technical reference for engineers to map conceptual terminology to specific code entities and data structures.

## Core Concepts & Workflow Terms

### Script-to-Asset-to-Keyframe
The foundational production philosophy of the system. Unlike "slot-machine" style generation where a single prompt creates a random video, CineGen enforces a linear dependency where high-level script data dictates the creation of visual assets, which in turn constrain the generation of specific keyframes.
*   **Implementation**: This is enforced by the `stage` property in `ProjectState` [[types.ts:75-75]]().
*   **Data Flow**: `ScriptData` -> `Character`/`Scene` Reference Images -> `Keyframe.imageUrl`.

### Keyframe (关键帧)
A static image representing a specific point in time within a shot.
*   **Start Frame**: The mandatory initial state of a shot.
*   **End Frame**: An optional terminal state used for interpolation.
*   **Code Entity**: The `Keyframe` interface [[types.ts:28-34]]().
*   **Generation**: Handled by `handleGenerateKeyframe` in `StageDirector.tsx` [[components/StageDirector.tsx:66-107]]().

### Reference Resolution Engine
The logic used to maintain visual consistency by gathering relevant reference images (Character Base Looks, Wardrobe Variations, and Scene Concepts) before calling the Image Generation API.
*   **Key Function**: `getRefImagesForShot` [[components/StageDirector.tsx:31-64]]().
*   **Logic**: It prioritizes `Scene.referenceImage` and then looks for specific `CharacterVariation` images assigned to the shot before falling back to the `Character.referenceImage` [[components/StageDirector.tsx:35-59]]().

### Wardrobe System (衣橱系统)
A sub-system within the Assets phase that allows for "Variations" of a character (e.g., different clothing or states like "injured") while maintaining the same facial identity.
*   **Code Entity**: `CharacterVariation` [[types.ts:1-6]]().
*   **Implementation**: The `handleGenerateVariation` function passes the character's "Base Look" (`Character.referenceImage`) as a reference to the AI to ensure facial consistency [[components/StageAssets.tsx:107-133]]().

---

## Technical Mapping: Natural Language to Code

The following diagram maps common production terms to their internal code representations and the services that handle them.

**Diagram: Terminology to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Script["Script/Story"]
        NL_Cast["Casting/Characters"]
        NL_Wardrobe["Outfits/Looks"]
        NL_Storyboard["Storyboard/Shots"]
        NL_Video["Motion/Video"]
    end

    subgraph "Code Entity Space (types.ts)"
        CE_ScriptData["ScriptData"]
        CE_Character["Character"]
        CE_Variation["CharacterVariation"]
        CE_Shot["Shot"]
        CE_Keyframe["Keyframe"]
        CE_Interval["VideoInterval"]
    end

    subgraph "Service Layer (geminiService.ts)"
        S_Parse["parseScriptToData"]
        S_Img["generateImage"]
        S_Vid["generateVideo"]
    end

    NL_Script --> CE_ScriptData
    NL_Cast --> CE_Character
    NL_Wardrobe --> CE_Variation
    NL_Storyboard --> CE_Shot
    NL_Storyboard --> CE_Keyframe
    NL_Video --> CE_Interval

    CE_ScriptData -.-> S_Parse
    CE_Character -.-> S_Img
    CE_Variation -.-> S_Img
    CE_Keyframe -.-> S_Img
    CE_Interval -.-> S_Vid
```
**Sources**: [types.ts:1-85](), [services/geminiService.ts:54-155](), [services/geminiService.ts:240-265](), [services/geminiService.ts:280-320]()

---

## Chinese UI Labels & Abbreviations

The application uses a "Sony Industrial Design" inspired UI with specific Chinese labels.

| UI Label (Chinese) | English Equivalent | Code Context / Reference |
| :--- | :--- | :--- |
| **分镜脚本** | Shot List / Storyboard | `project.shots` in `StageScript.tsx` |
| **定妆照** | Character Reference / Base Look | `Character.referenceImage` in `StageAssets.tsx` |
| **场景概念图** | Scene Concept / Environment Ref | `Scene.referenceImage` in `StageAssets.tsx` |
| **衣橱管理** | Wardrobe Management | `Character.variations` modal in `StageAssets.tsx` |
| **导演工作台** | Director Workbench | `StageDirector.tsx` component |
| **插值生成** | Keyframe Interpolation | `generateVideo` with two images in `geminiService.ts` |
| **成片与导出** | Export & Rendering | `StageExport.tsx` component |

---

## Data Flow Architecture

This diagram illustrates how data transitions from raw text input to a finalized video sequence.

**Diagram: Production Data Pipeline**
```mermaid
sequenceDiagram
    participant U as User
    participant SS as StageScript.tsx
    participant GS as geminiService.ts
    participant DB as IndexedDB (storageService)
    participant SD as StageDirector.tsx

    U->>SS: Input rawScript
    SS->>GS: parseScriptToData(rawText)
    GS-->>SS: return ScriptData (JSON)
    SS->>DB: saveProjectToDB(ProjectState)
    
    U->>SD: Request Keyframe
    SD->>GS: generateImage(visualPrompt, refImages)
    GS-->>SD: return imageUrl (base64/blob)
    SD->>DB: updateShot(shotId, { keyframes })
    
    U->>SD: Request Video
    SD->>GS: generateVideo(prompt, startImg, endImg)
    GS-->>SD: return videoUrl
    SD->>DB: updateShot(shotId, { interval })
```
**Sources**: [components/StageScript.tsx:45-80](), [services/geminiService.ts:54-155](), [components/StageDirector.tsx:66-107](), [components/StageDirector.tsx:109-149](), [services/storageService.ts:21-31]()

---

## System Abbreviations

*   **ACL**: AniKuku Community License [[license.md:1-3]]().
*   **I2V**: Image-to-Video. The process of generating motion from a single `Start Frame`.
*   **Interpolation**: The process of generating motion between a `Start Frame` and an `End Frame`.
*   **429 / Quota**: Refers to API rate limiting, handled by `retryOperation` with exponential backoff [[services/geminiService.ts:21-40]]().
*   **TC**: Timecode. Used in the `Sequence Map` on the Export stage [[components/StageExport.tsx:85-85]]().

**Sources**:
- [types.ts:1-85]()
- [services/geminiService.ts:1-320]()
- [components/StageDirector.tsx:1-150]()
- [components/StageAssets.tsx:1-150]()
- [components/StageExport.tsx:1-130]()
- [services/storageService.ts:1-84]()
- [license.md:1-57]()