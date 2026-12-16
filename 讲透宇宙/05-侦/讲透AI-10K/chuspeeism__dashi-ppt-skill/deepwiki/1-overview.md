<!-- source: DeepWiki mcp.deepwiki.com · repo chuspeeism/dashi-ppt-skill · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [skills/dashi-ppt/README.md](skills/dashi-ppt/README.md)
- [skills/dashi-ppt/SKILL.md](skills/dashi-ppt/SKILL.md)

</details>



`dashi-ppt-skill` is a professional-grade AI agent skill designed to transform natural language requirements and raw documents into structured, visually consistent, and fully editable presentation decks. Unlike traditional "AI PPT" tools that generate static images or flat files, this skill produces a **Live HTML Deck** that functions as a browser-based editor, which can then be exported into native, editable **PPTX** or **PDF** formats.

The system is built on a "Layout + Prop" philosophy: agents do not write free-form HTML. Instead, they select from over 1,000 pre-designed layouts across 12 visual themes and populate them with content via a strictly validated JSON "Goal" specification.

### System Concept: Natural Language to Presentation
The following diagram illustrates how user intent is translated into code entities and physical files.

**Flow: Intent to Entity**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt / Document"]
        Agent["AI Agent (Claude/Codex/Doubao)"]
    end

    subgraph "Code Entity Space"
        GoalSpec["goal.json [Goal Specification]"]
        LayoutQuery["layout:query [Layout Selection]"]
        InspectLayout["inspect:layout [Prop Contract]"]
        RenderEngine["render-goal-deck.jsx [SSR Engine]"]
    end

    subgraph "Physical Output"
        HTML["index.html [Interactive Editor]"]
        PPTX["deck.pptx [Editable PowerPoint]"]
    end

    User -->|Desires| Agent
    Agent -->|Calls| LayoutQuery
    LayoutQuery -->|Returns Candidates| Agent
    Agent -->|Checks| InspectLayout
    Agent -->|Writes| GoalSpec
    GoalSpec -->|Input to| RenderEngine
    RenderEngine -->|Generates| HTML
    HTML -->|Export Pipeline| PPTX
```
Sources: [skills/dashi-ppt/SKILL.md:8-9](), [skills/dashi-ppt/SKILL.md:42-45](), [skills/dashi-ppt/SKILL.md:75-78]()

---

### Key Concepts

| Concept | Description |
|:---|:---|
| **Theme Pack** | One of 12 visual systems (e.g., `theme01` Neumorphism, `theme05` Chart-heavy). Each has its own unique React components and design language. |
| **Layout** | A specific slide template (e.g., `theme02_page015`) with defined "slots" for text, arrays, or media. |
| **Goal Spec** | The `goal.json` file. It is the single source of truth defining the deck's metadata and the `props` for every slide. |
| **Prop Contract** | A schema derived from a layout's `defaultProps` that tells the agent exactly which fields (and character limits) it can write to. |
| **Double-Loop Workflow** | The process where an agent generates a deck, the user edits it in the browser, and the agent can then "read back" those changes to continue refining. |

Sources: [skills/dashi-ppt/SKILL.md:58-73](), [skills/dashi-ppt/SKILL.md:86-93](), [README.md:75-80]()

---

### End-to-End Execution Flow

The skill operates through a structured pipeline that ensures technical validity before rendering.

**Technical Pipeline Diagram**
```mermaid
sequenceDiagram
    participant A as AI Agent
    participant CLI as CLI Tools (Node.js)
    participant FS as File System
    participant SRV as Preview Server

    A->>CLI: media:stage (Process local images/videos)
    CLI-->>FS: Write .stage-media-manifest.json
    A->>CLI: layout:query (Find suitable slide templates)
    A->>CLI: inspect:layout (Get field character limits/budgets)
    A->>FS: Save goal.json (The Deck Plan)
    A->>CLI: render_goal_deck.sh/ps1
    CLI->>FS: Generate index.html & assets/
    CLI->>SRV: Start serve-preview-https.mjs
    SRV-->>A: Return http://127.0.0.1:port
```
Sources: [skills/dashi-ppt/SKILL.md:101-107](), [skills/dashi-ppt/SKILL.md:33-34](), [README.md:164-170]()

---

### Subsystems and Navigation

#### [Getting Started & Installation](#1.1)
Covers environment requirements (Node.js 20+), the `npx dashi-ppt-skill` installer, and how to set up the skill for specific agents like Claude Code or Doubao.
*   **Key Files:** `npm-dist/install.mjs`, `package.json`.

#### [Agent Integration & Skill Interface](#1.2)
Details the communication protocol between the AI and the codebase, including the `SKILL.md` instructions and the `goal:scaffold` workflow for handling large decks (30+ pages).
*   **Key Files:** `skills/dashi-ppt/SKILL.md`, `skills/dashi-ppt/README.md`.

#### [Core Architecture](#2)
A deep dive into the rendering pipeline, the local preview server, and the export engine that converts React-rendered HTML into native PPTX shapes.
*   **Key Files:** `project/scripts/render-goal-deck.jsx`, `project/scripts/serve-preview-https.mjs`, `project/scripts/export-pptx.mjs`.

#### [Theme System](#3)
Explains the layout registry, how themes are bundled using `esbuild`, and the logic behind the `layout:query` mechanism.
*   **Key Files:** `project/src/theme-pack-manifest.js`, `project/scripts/layout-query.mjs`.

#### [Prop Contracts & Validation](#4)
Technical specifications on how the system prevents agents from "breaking" layouts by enforcing character budgets and HTML tag whitelists.
*   **Key Files:** `project/scripts/prop-contract-core.mjs`, `project/scripts/validate-goal-spec.mjs`.

#### [Media Handling](#5)
How the skill manages assets, including image downscaling via `sips`, video poster extraction via `ffmpeg`, and integration with image-generation subagents.
*   **Key Files:** `project/scripts/stage-media.mjs`, `project/scripts/media-slots.mjs`.

#### [Distribution & Publishing](#6)
The internals of the NPM publishing pipeline and the logic used to ensure cross-platform compatibility.
*   **Key Files:** `scripts/publish-npm-skill.mjs`.

---
Sources: [README.md:57-58](), [README.md:88-97](), [skills/dashi-ppt/SKILL.md:11-21](), [skills/dashi-ppt/SKILL.md:78-80]()

---

