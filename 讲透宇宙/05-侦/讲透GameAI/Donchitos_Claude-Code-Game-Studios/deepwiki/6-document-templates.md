<!-- source: DeepWiki mcp.deepwiki.com · repo Donchitos/Claude-Code-Game-Studios · page 6 Document Templates · fetched 2026-11-12 -->

# Document Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/context-management.md
- .claude/docs/templates/architecture-decision-record.md
- .claude/docs/templates/game-concept.md
- .claude/docs/templates/game-design-document.md
- .claude/docs/templates/systems-index.md
- .claude/hooks/log-agent.sh
- .claude/hooks/validate-commit.sh

</details>



The Claude Code Game Studios framework provides a comprehensive library of standardized document templates located in `.claude/docs/templates/`. These templates ensure consistency across the game development lifecycle, from initial high-level ideation to technical implementation and post-launch operations.

The system utilizes a multi-stage document workflow where documents evolve through statuses such as `[Draft | In Review | Approved | Implemented]` [.claude/docs/templates/game-design-document.md:3-3](). This structured approach allows the 49-agent hierarchy to maintain a "single source of truth" for the project's design and technical requirements.

## Document Workflow Overview

The documentation process follows a logical progression, typically triggered by specific slash commands. For example, the `/brainstorm` command initiates the creation of a `game-concept.md` [.claude/docs/templates/game-concept.md:1-175](), which then feeds into the `/map-systems` command to generate a `systems-index.md` [.claude/docs/templates/systems-index.md:6-6]().

### The Documentation Pipeline

The following diagram illustrates how high-level natural language concepts are transformed into structured technical specifications that guide code implementation.

**From Concept to Code Specification**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CONCEPT["game-concept.md<br/>(Core Identity & MDA)"]
        GDD["game-design-document.md<br/>(8-Section Standard)"]
        SYSTEMS["systems-index.md<br/>(Dependency Mapping)"]
    end

    subgraph "Technical Specification Space"
        TDD["technical-design-document.md<br/>(Architecture & Logic)"]
        ADR["architecture-decision-record.md<br/>(Design Choices)"]
        TEST["test-plan.md<br/>(Validation Criteria)"]
    end

    subgraph "Code Entity Space"
        ENGINE_REF["docs/engine-reference/<br/>(API Constraints)"]
        IMPL["Game Logic & Systems<br/>(GDScript / C# / C++)"]
    end

    CONCEPT --> GDD
    GDD --> SYSTEMS
    SYSTEMS --> TDD
    TDD --> ADR
    TDD --> TEST
    TDD -.-> ENGINE_REF
    ADR --> IMPL
    TEST --> IMPL
```
Sources: [.claude/docs/templates/game-concept.md:1-175](), [.claude/docs/templates/systems-index.md:1-147]()

## Game Design Document Templates

These templates focus on the "What" and "Why" of the game. They use frameworks like MDA (Mechanics-Dynamics-Aesthetics) to ensure that mechanical systems align with the intended player experience [.claude/docs/templates/game-concept.md:68-71](). A key feature of the CCGS GDD is the "Game Feel" section, which targets input responsiveness and animation frame data to prevent expensive late-stage reworks [.claude/docs/templates/game-design-document.md:103-112]().

Key design templates include:
*   **Game Concept**: Captures the elevator pitch, core fantasy, and unique hook [.claude/docs/templates/game-concept.md:8-64]().
*   **Systems Index**: Enumerates all required systems, categorizes them (Core, Gameplay, UI, etc.), and maps their dependencies [.claude/docs/templates/systems-index.md:18-85]().
*   **Game Design Document (GDD)**: The 8-section standard for individual mechanics, including formulas and edge cases [.claude/docs/templates/game-design-document.md:1-172]().

For a detailed breakdown of design-facing templates, see [Game Design Document Templates](#6.1).

## Technical and Production Templates

Technical templates bridge the gap between design and code, focusing on the "How." They provide a rigorous framework for architectural decisions and quality assurance. Architecture Decision Records (ADRs) are specifically designed to track "Knowledge Risk" regarding engine versions and post-cutoff APIs [.claude/docs/templates/architecture-decision-record.md:28-40]().

**Technical Execution Flow**
```mermaid
graph LR
    subgraph "Production Planning"
        SPRINT["sprint-plan.md"]
        MILESTONE["milestone-definition.md"]
    end

    subgraph "Technical Definition"
        TDD_FILE["technical-design-document.md"]
        ADR_FILE["architecture-decision-record.md"]
    end

    subgraph "Quality & Release"
        CHECKLIST["release-checklist-template.md"]
        POST["post-mortem.md"]
    end

    SPRINT --> TDD_FILE
    TDD_FILE --> ADR_FILE
    ADR_FILE --> CHECKLIST
    CHECKLIST --> POST
```
Sources: [.claude/docs/templates/systems-index.md:88-101](), [.claude/docs/templates/architecture-decision-record.md:42-50]()

Key technical and production templates include:
*   **Architecture Decision Record (ADR)**: Documents the "why" behind specific technical choices, including ASCII architecture diagrams and performance implications [.claude/docs/templates/architecture-decision-record.md:81-140]().
*   **Technical Design Document (TDD)**: Detailed implementation plan including class structures and data schemas.
*   **Sprint & Milestone Plans**: Tracks progress and defines success criteria for development cycles.
*   **Release Checklist**: A Go/No-Go validation list used by the `release-specialist` agent before deployment.

For details on technical specifications and project management docs, see [Technical and Production Templates](#6.2).

## Automated Validation

Documents are not just passive text; they are actively validated by system hooks. The `validate-commit.sh` hook scans staged GDD files to ensure they contain all required sections (Overview, Player Fantasy, Detailed Design, etc.) [.claude/hooks/validate-commit.sh:31-43](). It also enforces that TODOs in code are tagged with an assignee [.claude/hooks/validate-commit.sh:85-94]().

## Template Categories

| Category | Count | Primary Goal | Example File |
| :--- | :--- | :--- | :--- |
| **Foundational** | 3 | Establish project identity and scope | `game-concept.md` |
| **Design** | 8 | Detail mechanics, narrative, and world | `game-design-document.md` |
| **Technical** | 5 | Define architecture and code standards | `architecture-decision-record.md` |
| **Production** | 7 | Manage tasks, risks, and milestones | `sprint-plan.md` |
| **Quality/Ops** | 5 | Ensure stability and handle releases | `test-plan.md`, `release-notes.md` |

Sources: [.claude/docs/templates/game-concept.md:1-175](), [.claude/docs/templates/systems-index.md:1-147](), [.claude/docs/templates/architecture-decision-record.md:1-177]()

---

