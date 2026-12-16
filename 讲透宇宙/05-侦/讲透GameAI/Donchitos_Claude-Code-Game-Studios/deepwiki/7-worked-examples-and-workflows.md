<!-- source: DeepWiki mcp.deepwiki.com · repo Donchitos/Claude-Code-Game-Studios · page 7 Worked Examples and Workflows · fetched 2026-11-12 -->

# Worked Examples and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/examples/README.md
- docs/examples/session-adopt-brownfield.md
- docs/examples/session-design-system-skill.md
- docs/examples/session-gate-check-phase-transition.md
- docs/examples/session-story-lifecycle.md
- docs/examples/session-ux-pipeline.md
- docs/examples/skill-flow-diagrams.md

</details>



This page provides practical, high-level walkthroughs of the Claude Code Game Studios system in action. It bridges the theoretical architecture with real-world application, illustrating how the 49-agent hierarchy and 72 slash commands function during a typical development lifecycle. 

The system is built around a **Collaborative Protocol** [docs/examples/README.md:3]() that ensures the user remains the creative lead while agents act as expert consultants.

## The Collaborative Workflow Pattern

Every interaction in the system, whether designing a narrative arc or implementing a physics controller, follows a standardized five-step loop to ensure alignment and prevent autonomous errors.

### Question → Options → Decision → Draft → Approval

| Phase | Agent Action | User Role |
| :--- | :--- | :--- |
| **Question** | Reads context, identifies ambiguities, and asks clarifying questions [docs/examples/session-design-system-skill.md:34-41](). | Provides constraints, preferences, and creative vision. |
| **Options** | Presents 2-4 distinct approaches with pros/cons and MDA alignment [docs/examples/session-ux-pipeline.md:36-41](). | Evaluates trade-offs and selects a path. |
| **Decision** | Confirms the selected path and frames the technical or design implications [docs/examples/session-ux-pipeline.md:43-45](). | Finalizes the direction. |
| **Draft** | Shows work incrementally (e.g., section-by-section GDD or code snippets) [docs/examples/session-design-system-skill.md:42-44](). | Reviews for intent and provides iterative feedback. |
| **Approval** | Explicitly asks "May I write to [file]?" before using any file-writing tools [docs/examples/session-story-lifecycle.md:71-76](). | Grants permission to modify the codebase. |

**Sources:** [docs/examples/README.md:1-5](), [docs/examples/session-design-system-skill.md:39-45](), [docs/examples/session-ux-pipeline.md:34-55]()

---

## Project Lifecycle Paths (A–D)

When a user runs the `/start` command, the onboarding router identifies the project's current state and assigns one of four primary workflow paths.

### Path A: The "Blank Slate" (Ideation)
*   **Focus:** Going from zero to a concept.
*   **Key Skill:** `/brainstorm` [docs/examples/skill-flow-diagrams.md:13]().
*   **Outcome:** A `game-concept.md` and `game-pillars.md`.

### Path B: The "Vague Idea" (Definition)
*   **Focus:** Refining a high-level premise into mechanics.
*   **Key Skill:** `/design-system` [docs/examples/skill-flow-diagrams.md:23]().
*   **Outcome:** System-specific GDDs in `design/gdd/`.

### Path C: The "Clear Concept" (Pre-Production)
*   **Focus:** Setting up the technical foundation.
*   **Key Skill:** `/setup-engine` [docs/examples/skill-flow-diagrams.md:14]().
*   **Outcome:** `CLAUDE.md` configuration and `technical-preferences.md`.

### Path D: "Existing Work" (Integration)
*   **Focus:** Auditing existing code and documentation.
*   **Key Skill:** `/adopt` [docs/examples/session-adopt-brownfield.md:20-23]().
*   **Outcome:** A gap analysis report and a `design/gdd/systems-index.md` [docs/examples/session-adopt-brownfield.md:152]().

**Sources:** [docs/examples/skill-flow-diagrams.md:11-54](), [docs/examples/session-adopt-brownfield.md:1-17]()

---

## Bridge: Natural Language to Code Entity Space

The following diagrams illustrate how abstract user requests translate into specific code entities and file operations within the Game Studio architecture.

### Design to Documentation Workflow
This diagram shows how a user's natural language intent is processed by Tier 1 and Tier 2 agents into structured design documents using the `/design-system` skill.

```mermaid
graph TD
    User["User: 'I want a movement system'"] --> Slash["/design-system movement"]
    Slash --> GDA["game-designer (Tier 1)"]
    GDA --> |"Consults"| SDA["systems-designer (Tier 2)"]
    
    subgraph "Code Entity Space: Documentation"
        GDD["design/gdd/movement-system.md"]
        SI["design/gdd/systems-index.md"]
        Concept["design/gdd/game-concept.md"]
    end

    GDA --> |"Reads"| Concept
    SDA --> |"Drafts Section-by-Section"| GDD
    GDA --> |"Validates against"| SI
```
**Sources:** [docs/examples/session-design-system-skill.md:17-45](), [docs/examples/skill-flow-diagrams.md:116-134]()

### Implementation to Code Workflow
This diagram shows the transition from a story specification to a validated code implementation using the `/dev-story` workflow.

```mermaid
graph TD
    User["User: 'Implement STORY-MOV-001'"] --> Story["/dev-story STORY-MOV-001"]
    
    subgraph "Code Entity Space: Implementation"
        GPP["gameplay-programmer (Tier 2)"]
        GSS["godot-gdscript-specialist (Tier 3)"]
        Test["tests/unit/test_movement_formulas.gd"]
        Code["src/gameplay/movement/movement_component.gd"]
        ADR["docs/architecture/movement-adr-001.md"]
    end

    Story --> |"Reads Architecture"| ADR
    GPP --> |"Syntax/API Expert"| GSS
    GSS --> |"WriteFile"| Code
    GPP --> |"WriteFile"| Test
```
**Sources:** [docs/examples/session-story-lifecycle.md:85-150](), [docs/examples/skill-flow-diagrams.md:57-83]()

---

## Detailed Workflow Examples

The following child pages provide deep-dives into specific session transcripts, showing turn-by-turn interactions between the user and the agent roster.

### [Design Workflow Examples](#7.1)
Walks through a **Crafting System Design** session and the `/design-system` skill usage. Highlights how the `game-designer` presents 3 distinct design options and iterates on the GDD section-by-section. Also covers the `/ux-design` to `/team-ui` pipeline.
*   **Key Agents:** `game-designer`, `ux-designer`, `systems-designer`.
*   **Key Files:** `design/gdd/`, `design/ux/`, `design/gdd/systems-index.md`.
*   **For details, see [Design Workflow Examples](#7.1).**

### [Implementation Workflow Examples](#7.2)
Walks through the **Full Story Lifecycle** from `/story-readiness` to `/story-done`. Shows how the `gameplay-programmer` identifies ambiguities, proposes architecture, and implements code with unit tests. Also covers the `/adopt` brownfield workflow.
*   **Key Agents:** `gameplay-programmer`, `godot-specialist`, `technical-director`.
*   **Key Files:** `src/gameplay/`, `tests/`, `production/stories/`, `docs/architecture/`.
*   **For details, see [Implementation Workflow Examples](#7.2).**

**Sources:** [docs/examples/README.md:14-146](), [docs/examples/skill-flow-diagrams.md:1-112]()

---

