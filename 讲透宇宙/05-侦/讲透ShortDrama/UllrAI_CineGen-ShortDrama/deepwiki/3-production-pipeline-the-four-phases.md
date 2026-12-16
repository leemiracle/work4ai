<!-- source: DeepWiki mcp.deepwiki.com · repo UllrAI/CineGen-ShortDrama · page 3 Production Pipeline — The Four Phases · fetched 2026-11-12 -->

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

