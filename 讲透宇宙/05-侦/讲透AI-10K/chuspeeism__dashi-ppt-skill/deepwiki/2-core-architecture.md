<!-- source: DeepWiki mcp.deepwiki.com · repo chuspeeism/dashi-ppt-skill · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)
- [skills/dashi-ppt/project/package-lock.json](skills/dashi-ppt/project/package-lock.json)
- [skills/dashi-ppt/project/package.json](skills/dashi-ppt/project/package.json)

</details>



The Dashi PPT system is a template-driven deck orchestrator designed to bridge natural language requirements with structured slide generation. It operates as a local project generator that transforms a high-level `goal.json` specification into a portable, interactive HTML presentation, which can subsequently be exported to professional formats like PPTX and PDF.

The architecture is centered around a "Double-Loop" workflow: the AI agent manages the content strategy and layout selection, while the local runtime handles the deterministic rendering, media processing, and export logic.

### System Overview Diagram

The following diagram illustrates the data flow from initial user input through the various transformation stages.

**Deck Generation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        Agent["AI Agent (Claude/Codex)"]
    end

    subgraph "Logic & Orchestration"
        GoalJSON["goal.json"]
        Scaffold["goal:scaffold"]
        Query["layout:query"]
    end

    subgraph "Code Entity Space (project/scripts/)"
        RenderGoal["render-goal-deck.jsx"]
        DeckComposer["deckComposer.jsx"]
        RenderDeck["renderDeck.jsx"]
        PreviewServer["start-preview-server.mjs"]
        ExportEngine["export-pptx.mjs"]
    end

    subgraph "Output Artifacts"
        HTML["index.html + assets/"]
        PPTX["Editable .pptx"]
        PDF["Static .pdf"]
    end

    User --> Agent
    Agent -- "1. Plan Layouts" --> Query
    Agent -- "2. Structure Deck" --> Scaffold
    Scaffold --> GoalJSON
    GoalJSON --> RenderGoal
    RenderGoal --> DeckComposer
    DeckComposer --> RenderDeck
    RenderDeck --> HTML
    HTML --> PreviewServer
    PreviewServer --> ExportEngine
    ExportEngine --> PPTX
    ExportEngine --> PDF
```
Sources: [skills/dashi-ppt/SKILL.md:8-10](), [skills/dashi-ppt/SKILL.md:109-120](), [skills/dashi-ppt/project/package.json:7-19]()

---

## 2.1 Goal Specification & Deck Composition

The `goal.json` file serves as the primary contract between the AI agent and the rendering engine. It defines the `themePack`, `language`, and a sequence of `slides` containing specific `layout` identifiers and content `props`.

For complex decks, the system utilizes a **scaffolding workflow**. The `goal:scaffold` script generates a layout skeleton and a `fill-plan.json`, which informs the agent of the exact character budgets and field requirements for each chosen slide. The `deckComposer.jsx` then translates these specifications into a unified view model.

For details, see [Goal Specification & Deck Composition](#2.1).

Sources: [skills/dashi-ppt/SKILL.md:78-79](), [skills/dashi-ppt/SKILL.md:85-90](), [skills/dashi-ppt/project/package.json:11]()

---

## 2.2 Rendering Pipeline

The rendering pipeline is responsible for turning the abstract deck model into a physical `index.html` file. This process is driven by `render-goal-deck.jsx`, which invokes `renderDeck.jsx` to perform React Server-Side Rendering (SSR).

Key responsibilities include:
*   **Theme Injection**: Selecting and loading the specified `themePack` (e.g., `theme01` to `theme12`).
*   **Asset Management**: Copying theme-specific CSS, fonts, and user-staged media into the `assets/` directory.
*   **i18n**: Applying language settings (defaulting to Chinese, with `"en"` support).

For details, see [Rendering Pipeline](#2.2).

Sources: [skills/dashi-ppt/SKILL.md:33-34](), [skills/dashi-ppt/SKILL.md:55-58](), [skills/dashi-ppt/project/package.json:13]()

---

## 2.3 Preview Server & Browser-Side Runtime

Once rendered, the deck is served via a local HTTPS preview server. This environment provides more than just viewing; it includes a `client-runtime.jsx` hydration layer that enables:
*   **Live Editing**: A per-page console for manual content adjustments.
*   **State Persistence**: Saving modifications back to the local environment via `/api/save-deck-state`.
*   **Interactivity**: Handling slide transitions and animations (powered by `gsap`).

For details, see [Preview Server & Browser-Side Runtime](#2.3).

Sources: [skills/dashi-ppt/SKILL.md:96](), [skills/dashi-ppt/project/package.json:14-15](), [skills/dashi-ppt/project/package.json:22]()

---

## 2.4 Export Pipeline (PPTX & PDF)

The export pipeline converts the dynamic HTML deck into static or editable documents. The `export-pptx.mjs` script utilizes **Playwright** to drive a headless Chrome instance. 

*   **PPTX Export**: Uses a proprietary "capture-and-map" approach to translate HTML elements into native PowerPoint objects via `pptxgenjs`.
*   **PDF Export**: Captures high-fidelity screenshots of each slide and assembles them using `pdf-lib`.

The pipeline supports both browser-initiated exports and direct CLI execution for environments without a GUI.

For details, see [Export Pipeline (PPTX & PDF)](#2.4).

Sources: [skills/dashi-ppt/SKILL.md:56-57](), [skills/dashi-ppt/SKILL.md:98](), [skills/dashi-ppt/project/package.json:18-19](), [skills/dashi-ppt/project/package.json:24](), [skills/dashi-ppt/project/package.json:32-33]()

---

