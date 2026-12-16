<!-- source: DeepWiki mcp.deepwiki.com · repo jtydhr88/screenwriting-skills · page 3 Workflow Orchestration Layer · fetched 2026-11-12 -->

# Workflow Orchestration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- plugins/screenwriting/skills/sw-workflow/SKILL.md

</details>



The Workflow Orchestration Layer (`sw-workflow`) acts as the project control center for the screenwriting skill set. It introduces no standalone craft doctrine; instead, it coordinates project sequencing and state persistence. By routing scripts through precise stage tables—ranging from standard feature films and streaming series to specialized Chinese opera tracks—the orchestrator invokes the correct domain-specific `sw-*` skills at the right moment, tracks deliverables, and enforces advisory exit criteria [plugins/screenwriting/skills/sw-workflow/SKILL.md:1-10]().

---

## 1. Stage Tables and Entry Paths

Projects enter the orchestration layer through varied pathways depending on the medium, format, and production point. The workflow manages standard feature films through stages 0 to 7 (encompassing premise, structure, character, scene craft, draft, revision, and submission), television series through an alternative S0 to S7 engine-driven pipeline, and traditional Chinese opera formats via dedicated Banqiang (`X0-X6`) and Qupai (`Q0-Q6`) tracks [plugins/screenwriting/skills/sw-workflow/SKILL.md:39-92](). Entry checks and exit criteria ensure that a project only advances when concrete structural requirements are satisfied.

For full details on feature sequences, television tracks, opera paths, adaptation protocols, and exit checks, see [Stage Tables and Entry Paths](#3.1).

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:39-92`

---

## 2. story-bible.md State Management

To bridge gaps across agent sessions and prevent context loss, the orchestration layer maintains project state inside a designated `story-bible.md` file [plugins/screenwriting/skills/sw-workflow/SKILL.md:16-30](). This document records project metadata, entry paths, current stages, decisions, and an immutable decision log. The session protocol dictates that the agent reads state summaries upon session initialization and updates milestones incrementally. To maintain efficiency, prose outputs and deep drafts are isolated into independent files while the bible retains only structural conclusions, adhering to strict size budgets and parallelization limits.

For details on session protocols, persisted decisions, size management, and client-format precedence, see [story-bible.md State Management](#3.2).

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:16-34`

---

## Workflow Orchestration Architecture

```mermaid
graph TD
    UserQuery["User Input / Request"] --> SwWorkflow["sw-workflow (Meta-Skill)"]
    SwWorkflow --> CheckBible{"story-bible.md Exists?"}
    CheckBible -->|Yes| ReadState["Read Current Stage & Decisions"]
    CheckBible -->|No| InitState["Initialize Entry Path & Bible"]
    
    ReadState --> RouteEngine{Select Track}
    InitState --> RouteEngine
    
    RouteEngine -->|Feature Film| StageFeature["Stages 0-7 (sw-premise-theme, sw-story-structure)"]
    RouteEngine -->|TV / Series| StageSeries["Series S0-S7 (sw-series-engine-bible)"]
    RouteEngine -->|Chinese Opera| StageOpera["Opera X0-X6 / Q0-Q6 (sw-chinese-opera-banqiang)"]
    
    StageFeature --> UpdateBible["Update story-bible.md State"]
    StageSeries --> UpdateBible
    StageOpera --> UpdateBible
```
*Figure 3.1: Orchestration routing flow from user invocation through state resolution to specialized stage execution.*

Sources: `plugins/screenwriting/skills/sw-workflow/SKILL.md:16-92`

---

