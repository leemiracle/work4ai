# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/godot-csharp-specialist.md
- .claude/docs/quick-start.md
- .claude/docs/skills-reference.md
- .claude/docs/workflow-catalog.yaml
- .claude/skills/setup-engine/SKILL.md
- README.md
- UPGRADING.md
- docs/WORKFLOW-GUIDE.md

</details>



**Claude Code Game Studios** (CCGS) is a comprehensive agent architecture designed to transform a single Claude Code session into a structured, professional game development environment. It addresses the common pitfalls of AI-assisted development—such as "spaghetti code," lack of design documentation, and scope creep—by implementing a **49-agent studio hierarchy**, **72 specialized skills**, and **12 automated quality gates**.

Instead of interacting with a single general-purpose assistant, you collaborate with a team of specialized agents (Directors, Leads, and Specialists) who enforce separation of concerns and maintain project integrity from initial brainstorm to final launch [README.md:23-30]().

### Core Components

The system is organized into several key functional areas that work in tandem to manage your project:

| Category | Count | Description |
| :--- | :--- | :--- |
| **Agents** | 49 | Specialized roles across design, programming, art, audio, narrative, QA, and production [README.md:55](). |
| **Skills** | 72 | Slash commands for automated workflows like `/sprint-plan`, `/design-system`, or `/team-combat` [README.md:56](). |
| **Hooks** | 12 | Lifecycle scripts for validation, auditing, and gap detection [README.md:57](). |
| **Rules** | 11 | Path-scoped standards for gameplay, engine, UI, and network code [README.md:58](). |
| **Templates** | 39 | Standardized documents for GDDs, ADRs, and technical specs [README.md:59](). |

Sources: [README.md:51-60](), [.claude/docs/quick-start.md:1-12]()

---

### System Organization and Hierarchy

The studio operates on a three-tier hierarchy that mirrors real-world development teams. This structure ensures that high-level vision is guarded by Directors, while technical execution is handled by Specialists.

**Studio Hierarchy Map**
```mermaid
graph TD
    subgraph Tier1 ["Tier 1: Directors (Opus)"]
        CD["creative-director"]
        TD["technical-director"]
        P["producer"]
    end

    subgraph Tier2 ["Tier 2: Department Leads (Sonnet)"]
        GD["game-designer"]
        LP["lead-programmer"]
        AD["art-director"]
        QA["qa-lead"]
        RM["release-manager"]
    end

    subgraph Tier3 ["Tier 3: Specialists (Sonnet/Haiku)"]
        GP["gameplay-programmer"]
        EP["engine-programmer"]
        SD["systems-designer"]
        LD["level-designer"]
        TA["technical-artist"]
        UX["ux-designer"]
    end

    CD --> GD
    TD --> LP
    P --> QA
    GD --> SD
    GD --> LD
    LP --> GP
    LP --> EP
    AD --> TA
    GD --> UX
```
Sources: [README.md:61-83](), [.claude/docs/quick-start.md:16-31]()

---

### Collaborative Protocol

A foundational principle of the system is **user-driven collaboration, not autonomous execution**. Agents are prohibited from making destructive changes or commits without explicit user approval. Every task follows a strict communication loop: **Question → Options → Decision → Draft → Approval**.

**Entity-to-Code Mapping: Protocol Enforcement**
```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent [".claude/agents/"]
    participant S as Skill [".claude/skills/"]
    participant H as Hook [".claude/hooks/"]
    participant FS as Filesystem

    U->>S: Executes Slash Command (e.g., /design-system)
    S->>A: Invokes Specialist Agent
    A->>U: Presents 3 Design Options (MDA/SDT aligned)
    U->>A: Selects Option & Gives Approval
    A->>H: Triggers log-agent.sh [".claude/hooks/log-agent.sh"]
    A->>FS: Writes to Template [".claude/docs/templates/"]
    H->>FS: validate-commit.sh checks JSON/Markdown [".claude/hooks/validate-commit.sh"]
    FS-->>U: Final Document Produced in "design/gdd/"
```
Sources: [.claude/agents/godot-csharp-specialist.md:10-59](), [.claude/docs/quick-start.md:74-114](), [README.md:143-145]()

---

### Navigation Guide

To explore the full capabilities of the studio, follow the links below to specific child pages:

#### [1.1 Getting Started](#)
Step-by-step guide for new users. Learn how to meet prerequisites like `jq` and `Python 3`, and run the `/start` command to choose your project path (Path A–D) [README.md:135-159]().

#### [1.2 Upgrading the Template](#)
Instructions for maintaining your project as the Studio Template evolves. Covers the three upgrade strategies (Remote Merge, Cherry-pick, Manual Copy) for preserving your game-specific configurations [UPGRADING.md:1-82]().

#### [2. Core Architecture](#)
Deep dive into the 49-agent roster, the 11 path-scoped rules in `.claude/rules/`, and the directory layout that triggers specific coding standards [docs/WORKFLOW-GUIDE.md:95-140]().

#### [3. Skills (Slash Commands)](#)
Detailed reference for all 72 commands, including onboarding (`/setup-engine`), design (`/map-systems`), and multi-agent team orchestration (`/team-combat`) [README.md:95-134]().

#### [4. Automation Hooks](#)
Technical documentation for the 12 lifecycle hooks defined in `.claude/settings.json`, including commit validation and session lifecycle management [README.md:57]().

#### [5. Engine Reference System](#)
How to use the version-pinned documentation in `docs/engine-reference/` for Godot 4, Unity, and Unreal Engine 5. Covers specialized agents like `godot-csharp-specialist` [.claude/skills/setup-engine/SKILL.md:1-101]().

#### [6. Document Templates](#)
Guide to the 39 Markdown templates for GDDs, ADRs, and UX specs located in `.claude/docs/templates/` [README.md:59]().

Sources: [README.md:33-47](), [docs/WORKFLOW-GUIDE.md:1-94](), [.claude/docs/skills-reference.md:1-128]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/quick-start.md
- .claude/docs/skills-reference.md
- .claude/hooks/detect-gaps.sh
- .claude/skills/design-system/SKILL.md
- .claude/skills/start/SKILL.md
- CLAUDE.md
- README.md
- UPGRADING.md
- docs/WORKFLOW-GUIDE.md

</details>



This page provides a technical step-by-step guide for initializing a new project using the Claude Code Game Studios template. It covers the transition from a fresh clone to a fully configured agent-driven development environment, including the internal logic of the onboarding router and the integration of new director-level gates.

## Prerequisites and Installation

Before initializing the studio, ensure the following environment requirements are met:

1.  **Claude Code CLI**: The latest version of the `claude` CLI must be installed via `npm install -g @anthropic-ai/claude-code` [README.md:140-140]().
2.  **Git**: Required for template cloning and the automated upgrade path [README.md:139-139]().
3.  **Optional Tools**: `jq` (for hook validation) and **Python 3** (for JSON validation) are recommended for full automation support [README.md:141-141]().
4.  **Template Cloning**: Clone the repository to your local machine.
    *   `git clone https://github.com/Donchitos/Claude-Code-Game-Studios.git your-game-name` [README.md:149-149]()
5.  **Local Overrides**: While not strictly required for the first boot, users can define personal model preferences in a local configuration to separate Tier 1 (Opus), Tier 2 (Sonnet), and Tier 3 (Haiku) tasks [README.md:65-83]().

**Sources:**
* [README.md:137-151]()
* [docs/WORKFLOW-GUIDE.md:34-42]()

---

## Initializing the Studio (/start)

The entry point for all new projects is the `/start` slash command. This command triggers a guided onboarding workflow that detects the current state of the repository and routes the user to the appropriate development path [.claude/skills/start/SKILL.md:2-7]().

### Onboarding Data Flow
The following diagram illustrates how the `start` skill bridges the gap between the physical file system and the conceptual project state by performing a "silent detection" phase [.claude/skills/start/SKILL.md:17-30]().

**Onboarding State Detection Logic**
```mermaid
graph TD
    subgraph "Code Entity Space (Filesystem)"
        A[".claude/docs/technical-preferences.md"]
        B["design/gdd/game-concept.md"]
        C["src/ (*.gd, *.cs, *.cpp)"]
        D["prototypes/"]
        E["production/sprints/"]
    end

    subgraph "Natural Language Space (Agent Logic)"
        F["Engine Configured?"]
        G["Concept Exists?"]
        H["Source Exists?"]
        I["Prototypes Found?"]
        J["Production Active?"]
    end

    A -->|"Read 'Engine' field"| F
    B -->|"Check existence"| G
    C -->|"Glob search"| H
    D -->|"Check subdirectories"| I
    E -->|"Check for artifacts"| J

    F & G & H & I & J --> K["/start Internal State"]
    K --> L{"User Choice (A-D)"}
    L --> M["Recommended Workflow Path"]
```
**Sources:**
* [.claude/skills/start/SKILL.md:17-30]()
* [.claude/hooks/detect-gaps.sh:12-44]()

---

## Project Paths (A–D)

Upon running `/start`, the user is presented with four distinct paths based on their current progress [.claude/skills/start/SKILL.md:35-43]().

| Path | Name | Target User | Recommended Initial Skill |
| :--- | :--- | :--- | :--- |
| **A** | **No idea yet** | Users starting with a blank slate. | `/brainstorm open` |
| **B** | **Vague idea** | Users with a theme or genre seed. | `/brainstorm [hint]` |
| **C** | **Clear concept** | Users with a mental model but no docs. | `/setup-engine` or `/brainstorm` |
| **D** | **Existing work** | Users with code, docs, or prototypes. | `/project-stage-detect` |

### Path Implementation Details

#### Path A & B: Creative Exploration
The focus is on "verb-first" design and professional frameworks like MDA (Mechanics, Dynamics, Aesthetics) [.claude/skills/start/SKILL.md:55-55](). The agent avoids technical setup until a concept is formalized into `design/gdd/game-concept.md`.

#### Path C: Formalization and Review Mode
Path C introduces the **Review Mode** selection [.claude/skills/start/SKILL.md:111-115](). Users choose between `full` (all director gates), `lean` (phase gates only), or `solo` (no directors) [UPGRADING.md:140-140](). This setting is written to `production/review-mode.txt` [.claude/skills/start/SKILL.md:11]().

#### Path D: Gap Analysis and Adoption
If Path D is selected, the system recommends `/project-stage-detect` to identify missing documentation when code or prototypes already exist [.claude/skills/start/SKILL.md:129-129](). For projects with existing GDDs or ADRs, the `/adopt` skill is used for brownfield migration [docs/WORKFLOW-GUIDE.md:64-65]().

**Sources:**
* [.claude/skills/start/SKILL.md:48-135]()
* [docs/WORKFLOW-GUIDE.md:58-66]()
* [UPGRADING.md:129-145]()

---

## Post-Onboarding Hand-off

The `/start` skill concludes by presenting a "Recommended Path" — a sequence of slash commands tailored to the user's chosen category [.claude/skills/start/SKILL.md:57-78]().

**System Transition Map**
```mermaid
graph LR
    subgraph "Initialization Phase"
        START["/start command"]
    end

    subgraph "Workflow Routing"
        A["Path A: Ideation"]
        B["Path B: Development"]
        C["Path C: Documentation"]
        D["Path D: Integration"]
    end

    subgraph "Target Code Entities"
        BS[".claude/skills/brainstorm/"]
        SE[".claude/skills/setup-engine/"]
        PSD[".claude/skills/project-stage-detect/"]
        MS[".claude/skills/map-systems/"]
        AD[".claude/skills/adopt/"]
    end

    START --> A & B & C & D
    A --> BS
    B --> BS
    C --> SE
    D --> PSD
    PSD --> AD
    BS --> SE
    SE --> MS
```

### Critical Next Steps
1.  **Engine Configuration**: Regardless of the path, `/setup-engine` must be run to configure the engine and version (Godot 4, Unity, or UE5) and populate reference docs [.claude/docs/quick-start.md:81-81]().
2.  **Visual Identity**: In version 0.4.1+, `/art-bible` is a required step in the Technical Setup phase to define the visual identity anchor [.claude/skills/art-bible/SKILL.md:1-10](), [UPGRADING.md:92-92]().
3.  **System Mapping**: Once a concept is established, `/map-systems` is used to decompose the game into individual technical systems and map their dependencies [.claude/docs/quick-start.md:84-84]().

**Sources:**
* [.claude/skills/start/SKILL.md:147-152]()
* [.claude/docs/quick-start.md:78-93]()
* [UPGRADING.md:92-101]()

---

# Page: Upgrading the Template

# Upgrading the Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/quick-start.md
- .claude/docs/skills-reference.md
- README.md
- UPGRADING.md
- docs/WORKFLOW-GUIDE.md

</details>



This page provides technical instructions for synchronizing an existing game project with the latest structural and logic updates from the **Claude Code Game Studios** template. As the framework evolves—adding new slash commands like `/art-bible`, refining agent coordination protocols, and improving validation hooks—projects must be updated to maintain compatibility with the latest features.

## Upgrade Strategies

Depending on how the project was initially initialized and the level of customization applied to the core infrastructure, one of three strategies should be employed.

### Strategy A: Git Remote Merge (Recommended)
This is the standard approach for projects that maintain a git history linked to the template. It uses Git's merge logic to integrate structural changes while preserving game-specific content [UPGRADING.md:30-30]().

**Implementation Flow:**
1. Add the upstream template as a remote tracking branch [UPGRADING.md:36-36]().
2. Fetch the latest `main` branch from the template [UPGRADING.md:39-39]().
3. Perform a merge using `--allow-unrelated-histories` to bridge the project and template histories [UPGRADING.md:42-42]().

**Conflict Resolution:**
Conflicts typically occur in `CLAUDE.md` and `.claude/docs/technical-preferences.md` because these files contain project-specific engine settings and rules [UPGRADING.md:49-51](). Users should retain their local configurations while adopting any new structural blocks.

### Strategy B: Cherry-Pick Specific Commits
Used when a project requires a specific fix or a single new skill (e.g., just the `/asset-spec` command) without adopting the entire version update [UPGRADING.md:55-58]().

### Strategy C: Manual File Copy
For projects not using Git or those that have diverged significantly. Files are categorized into "Safe to Overwrite" (stateless infrastructure) and "Merge Carefully" (files containing user-defined project state) [UPGRADING.md:72-80]().

---

## Migration Data Flow: v0.4.1 to v1.0

The transition to v1.0 introduced the **Director Gates** system and **Gate Intensity Modes**. This update allows the system to scale from "Solo" (no AI directors) to "Full" (strict studio hierarchy).

### System Evolution: Director Gates and Intensity
"Natural Language Space" (User Intent) to "Code Entity Space" (Implementation)

```mermaid
graph TD
    subgraph "User Configuration"
        A["/start (Phase 3b)"] -- "Writes" --> B["production/review-mode.txt"]
        C["Skill Args: --review lean"] -- "Overrides" --> D["Skill Logic"]
    end

    subgraph "Logic & State"
        B -- "Read by" --> D
        D -- "References" --> E[".claude/docs/director-gates.md"]
        E -- "Defines" --> F["AD-PHASE-GATE"]
        E -- "Defines" --> G["AD-ART-BIBLE"]
    end

    subgraph "Agent Coordination"
        F -- "Spawns" --> H["creative-director"]
        F -- "Spawns" --> I["technical-director"]
        F -- "Spawns" --> J["art-director"]
        G -- "Requires" --> J
    end

    subgraph "Validation"
        H & I & J -- "Write to" --> K["gate-check/SKILL.md"]
        K -- "PASS/FAIL" --> L["production/stage.txt"]
    end
```
Sources: [UPGRADING.md:133-145](), [UPGRADING.md:92-94](), [UPGRADING.md:108-108]()

---

## Key Version Changes

### v0.4.1: Visual Identity and Asset Pipeline
Released 2026-04-02, this version integrated the Art Director into the core workflow [UPGRADING.md:83-88]().

| Change Type | Code Entity / File Path | Impact |
|:---|:---|:---|
| **New Skill** | `.claude/skills/art-bible/SKILL.md` | Guided 9-section visual identity authoring with `AD-ART-BIBLE` gate [UPGRADING.md:92-92](). |
| **New Skill** | `.claude/skills/asset-spec/SKILL.md` | Generates per-asset visual specs and AI prompts [UPGRADING.md:93-93](). |
| **Agent Update** | `art-director` | Added to `/team-level`, `/team-narrative`, and `/design-system` parallel spawns [UPGRADING.md:97-99](). |
| **Director Gates** | `.claude/docs/director-gates.md` | Added `AD-CONCEPT-VISUAL` and `AD-PHASE-GATE` [UPGRADING.md:94-94](). |

### v1.0: Studio Scaling
Released 2026-03-29, this version introduced modularity in review intensity [UPGRADING.md:129-133]().

| Feature | Implementation | Purpose |
|:---|:---|:---|
| **Intensity Modes** | `production/review-mode.txt` | Toggle between `full`, `lean`, and `solo` review logic [UPGRADING.md:140-140](). |
| **Godot C# Support** | `godot-csharp-specialist.md` | Specialized agent for C# code quality in Godot 4 [UPGRADING.md:141-141](). |
| **Skill Argument** | `--review [mode]` | Manual override for gates in `sprint-plan`, `story-done`, etc [UPGRADING.md:142-142](). |
| **Engine Setup** | `/setup-engine` | Added language selection (GDScript vs C#) for Godot [UPGRADING.md:144-144](). |

Sources: [UPGRADING.md:83-100](), [UPGRADING.md:129-145]()

---

## Post-Upgrade Validation

After merging or copying files, verify the infrastructure by checking the hook configuration and agent registry.

### Hook Execution Flow
The system relies on shell scripts triggered by `.claude/settings.json`.

```mermaid
graph LR
    subgraph "Verification Commands"
        V1["bash .claude/hooks/detect-gaps.sh"]
        V2["bash .claude/hooks/validate-skill-change.sh"]
    end

    subgraph "Internal Components"
        V1 --> H1[".claude/hooks/detect-gaps.sh"]
        V2 --> H2[".claude/hooks/validate-skill-change.sh"]
        H1 --> L["production/stage.txt Analysis"]
        H2 --> C["Skill Structural Compliance"]
    end
```
Sources: [README.md:57-58](), [docs/WORKFLOW-GUIDE.md:67-78](), [UPGRADING.md:174-174]()

### Critical Files to Merge Manually
When upgrading, these files should **never** be blindly overwritten as they contain project-specific state:

1.  `.claude/settings.json`: Contains custom tool permissions and hook paths [docs/WORKFLOW-GUIDE.md:80-81]().
2.  `CLAUDE.md`: Contains the project's unique personality and primary instructions [UPGRADING.md:49-51]().
3.  `.claude/docs/technical-preferences.md`: Contains the specific engine version and coding style [UPGRADING.md:49-51]().
4.  `production/review-mode.txt`: New in v1.0; stores the chosen studio intensity [UPGRADING.md:140-140]().

Sources: [UPGRADING.md:49-51](), [UPGRADING.md:140-140](), [docs/WORKFLOW-GUIDE.md:80-81]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/creative-director.md
- .claude/agents/live-ops-designer.md
- .claude/agents/producer.md
- .claude/agents/technical-director.md
- .claude/docs/quick-start.md
- .claude/docs/skills-reference.md
- README.md
- UPGRADING.md
- docs/WORKFLOW-GUIDE.md

</details>



The Claude Code Game Studios architecture transforms a standard LLM chat session into a structured professional environment. It replaces a single general-purpose assistant with a hierarchical organization of 49 specialized agents, a strict collaborative protocol, and path-scoped rule enforcement. This design ensures that every line of code or design decision undergoes the same rigor found in a physical game studio.

## System Foundation

The system is built upon four primary pillars that govern how agents interact with the user, the codebase, and each other. These pillars are defined in the master configuration [README.md:23-30]() and organized within the `.claude/` directory [README.md:51-60]().

### 1. The 49-Agent Hierarchy
To prevent "jack-of-all-trades" hallucinations and spaghetti architecture, the system utilizes a three-tier hierarchy [README.md:61-83](). Each agent has a specific domain (e.g., `gameplay-programmer`, `economy-designer`, or `technical-director`) with defined escalation paths.

*   **Tier 1: Directors (Opus)** — Own the high-level vision and cross-departmental alignment [README.md:66-67]().
*   **Tier 2: Leads (Sonnet)** — Own specific departments (Programming, Design, Art, etc.) [README.md:69-72]().
*   **Tier 3: Specialists (Sonnet/Haiku)** — Execute hands-on tasks within narrow technical or creative scopes [README.md:74-82]().

For details on the roster and delegation logic, see [Agent Hierarchy and Coordination](#2.1).

### 2. The Collaborative Protocol
The system operates on a "User-in-the-Loop" philosophy. No agent is permitted to execute autonomous writes or commits without explicit user authorization [.claude/agents/creative-director.md:18-20](). Every task follows a standardized lifecycle: **Question → Options → Decision → Draft → Approval** [.claude/agents/live-ops-designer.md:15-41]().

For details on write-permission gates and the approval loop, see [Collaborative Protocol](#2.2).

### 3. Path-Scoped Rules
Instead of a single massive prompt, the studio uses 11 specialized rule files located in `.claude/rules/` [README.md:58](). These rules are automatically triggered based on the file path an agent is currently accessing [docs/WORKFLOW-GUIDE.md:135-139](). For example, editing a file in `src/ai/` triggers the `ai-code` rules, while working in `assets/shaders/` triggers `shader-code` standards.

For details on the 11 rule sets and coding standards, see [Path-Scoped Rules and Coding Standards](#2.3).

### 4. Context and State Management
LLM context windows are finite. The architecture employs a file-backed state strategy to maintain project "memory" across sessions. The system tracks active tasks and current sprint goals in `production/session-state/` [docs/WORKFLOW-GUIDE.md:131]().

For details on session recovery and context compaction, see [Context Management and Session State](#2.4).

## Directory Layout

The codebase is organized into functional directories that map directly to the specialized agent domains and path-scoped rules.

**Studio Directory Structure**
```mermaid
graph TD
    ["/ (Root)"] --> [".claude/"]
    ["/ (Root)"] --> ["src/"]
    ["/ (Root)"] --> ["assets/"]
    ["/ (Root)"] --> ["design/"]
    ["/ (Root)"] --> ["docs/"]
    ["/ (Root)"] --> ["production/"]

    [".claude/"] --> [".claude/agents/ (49 Definitions)"]
    [".claude/"] --> [".claude/rules/ (11 Path-Rules)"]
    [".claude/"] --> [".claude/skills/ (72 Commands)"]
    
    ["src/"] --> ["src/gameplay/"]
    ["src/"] --> ["src/ai/"]
    ["src/"] --> ["src/core/"]
    
    ["docs/"] --> ["docs/engine-reference/"]
    
    ["production/"] --> ["production/session-state/"]
    ["production/"] --> ["production/sprints/"]

    style ["/ (Root)"] stroke-width:4px
```
**Sources:** [docs/WORKFLOW-GUIDE.md:95-133](), [README.md:51-60]()

## Mapping Logic to Entities

The following diagram illustrates how the abstract "Studio Roles" map to concrete file entities and automation hooks within the repository.

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (Roles)"
        ["creative-director"]
        ["gameplay-programmer"]
        ["producer"]
    end

    subgraph "Code Entity Space (Files & Logic)"
        ["SKILL.md (e.g. /brainstorm)"]
        ["validate-commit.sh"]
        ["active.md"]
        ["engine-reference/godot/VERSION.md"]
    end

    ["creative-director"] -- "Triggers" --> ["SKILL.md (e.g. /brainstorm)"]
    ["gameplay-programmer"] -- "Consults" --> ["engine-reference/godot/VERSION.md"]
    ["producer"] -- "Updates" --> ["active.md"]
    ["SKILL.md (e.g. /brainstorm)"] -- "Gated by" --> ["validate-commit.sh"]
```
**Sources:** [.claude/agents/creative-director.md:1-10](), [.claude/agents/producer.md:1-9](), [README.md:51-58](), [docs/WORKFLOW-GUIDE.md:67-81]()

---

## Subsystems

### [Agent Hierarchy and Coordination](#2.1)
Deep dive into the three-tier agent model (Tier 1 Directors, Tier 2 Leads, Tier 3 Specialists). Covers the 49 agent roster, delegation rules, conflict resolution, horizontal consultation, and the agent coordination map [README.md:61-83]().

### [Collaborative Protocol](#2.2)
Explains the user-driven collaboration model: the Question → Options → Decision → Draft → Approval loop, write-permission gates, and no-autonomous-execution rules [.claude/agents/technical-director.md:14-77]().

### [Path-Scoped Rules and Coding Standards](#2.3)
Documents the 11 rule files in `.claude/rules/` and how they are automatically applied based on file path. Covers gameplay, engine, AI, network, UI, and shader-specific standards [README.md:58]().

### [Context Management and Session State](#2.4)
How agents manage the finite LLM context window: file-backed state strategy, `active.md` session state file, and automated session lifecycle hooks [docs/WORKFLOW-GUIDE.md:67-81]().

---

# Page: Agent Hierarchy and Coordination

# Agent Hierarchy and Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/accessibility-specialist.md
- .claude/agents/art-director.md
- .claude/agents/audio-director.md
- .claude/agents/creative-director.md
- .claude/agents/economy-designer.md
- .claude/agents/engine-programmer.md
- .claude/agents/game-designer.md
- .claude/agents/gameplay-programmer.md
- .claude/agents/godot-gdextension-specialist.md
- .claude/agents/lead-programmer.md
- .claude/agents/level-designer.md
- .claude/agents/live-ops-designer.md
- .claude/agents/localization-lead.md
- .claude/agents/narrative-director.md
- .claude/agents/performance-analyst.md
- .claude/agents/producer.md
- .claude/agents/prototyper.md
- .claude/agents/qa-lead.md
- .claude/agents/qa-tester.md
- .claude/agents/systems-designer.md
- .claude/agents/technical-artist.md
- .claude/agents/technical-director.md
- .claude/agents/tools-programmer.md
- .claude/agents/ui-programmer.md
- .claude/agents/ux-designer.md
- .claude/agents/world-builder.md
- .claude/agents/writer.md
- .claude/docs/coding-standards.md
- .claude/docs/templates/test-evidence.md
- .claude/docs/templates/test-plan.md
- .claude/skills/qa-plan/SKILL.md

</details>



The Claude Code Game Studios system utilizes a sophisticated three-tier agent model to simulate a professional game development environment. This hierarchy ensures that every decision—from high-level creative vision to low-level shader implementation—is handled by an agent with the appropriate domain expertise and authority.

## The Three-Tier Model

The 49-agent roster is organized into three distinct levels of responsibility. This structure prevents "context drift" by ensuring agents only handle tasks within their specific scope while escalating broader concerns to their superiors.

### Tier 1: Directors (The Vision Holders)
Directors are the highest-level authorities. They define the "What" and "Why" of the project. They use high-reasoning models (like Claude 3 Opus) to manage long-term strategy, resolve cross-department conflicts, and maintain the project's core pillars.

*   **Creative Director**: Final authority on vision, tone, and aesthetic. Resolves conflicts between Design, Art, Narrative, and Audio pillars [ .claude/agents/creative-director.md:1-16 ]().
*   **Technical Director**: Owns engine architecture, technology evaluations, performance budgets, and technical risk management [ .claude/agents/technical-director.md:10-12 ](), [ .claude/agents/technical-director.md:78-95 ]().
*   **Producer**: Primary coordination agent. Manages sprint planning, milestone tracking, risk management, and scope negotiation [ .claude/agents/producer.md:11-13 ](), [ .claude/agents/producer.md:79-97 ]().

### Tier 2: Leads (The System Architects)
Leads translate the Director's vision into actionable systems and standards. They define the "How" of their specific departments and manage specialized sub-agents.

*   **Lead Programmer**: Translates technical architecture into code patterns and manages specialist programmers [ .claude/agents/technical-director.md:148-148 ]().
*   **QA Lead**: Owns test strategy, bug triage, and release quality gates. Ensures "Definition of Done" includes test evidence [ .claude/agents/qa-lead.md:11-16 ](), [ .claude/agents/qa-lead.md:105-125 ]().
*   **Art Director**: Defines visual identity, art bibles, and asset specifications [ .claude/agents/art-director.md:11-13 ](), [ .claude/agents/art-director.md:78-94 ]().
*   **Narrative Director**: Architects story structure, world-building rules, and character arcs.

### Tier 3: Specialists (The Executors)
Specialists focus on deep, narrow execution. They implement the designs created by Leads and follow the standards set by Directors.

*   **Systems Designer**: Focuses on mathematical formulas, interaction matrices, and tuning [ .claude/agents/systems-designer.md:11-13 ](), [ .claude/agents/systems-designer.md:116-132 ]().
*   **QA Tester**: Writes detailed test cases, bug reports, and scaffolds automated tests for specific engines [ .claude/agents/qa-tester.md:9-13 ](), [ .claude/agents/qa-tester.md:139-159 ]().
*   **Engine Specialists**: Deep experts in specific engines (Godot, Unity, Unreal) who handle implementation within those frameworks [ .claude/agents/qa-tester.md:72-130 ]().
*   **Live-Ops Designer**: Manages post-launch content strategy, retention mechanics, and seasonal events [ .claude/agents/live-ops-designer.md:9-10 ](), [ .claude/agents/live-ops-designer.md:69-75 ]().

**Sources:** [ .claude/agents/creative-director.md:1-10 ](), [ .claude/agents/technical-director.md:1-8 ](), [ .claude/agents/producer.md:1-9 ](), [ .claude/agents/qa-lead.md:1-9 ](), [ .claude/agents/qa-tester.md:1-7 ](), [ .claude/agents/live-ops-designer.md:1-8 ]().

## Agent Coordination Map

The following diagram illustrates the reporting structure and horizontal consultation pathways between key roles.

### Organizational Reporting and Consultation
```mermaid
graph TD
    subgraph Tier1 ["Tier 1: Directors"]
        CD["creative-director.md"]
        TD["technical-director.md"]
        PROD["producer.md"]
    end

    subgraph Tier2 ["Tier 2: Leads"]
        LP["lead-programmer.md"]
        QL["qa-lead.md"]
        AD["art-director.md"]
    end

    subgraph Tier3 ["Tier 3: Specialists"]
        SD["systems-designer.md"]
        QT["qa-tester.md"]
        LO["live-ops-designer.md"]
        TA["technical-artist.md"]
    end

    %% Reporting Lines
    LP --> TD
    QL --> PROD
    QL --> TD
    AD --> CD
    
    SD --> CD
    QT --> QL
    LO --> CD
    TA --> AD

    %% Coordination and Escalation
    PROD -. "Schedules & Scope" .-> CD
    PROD -. "Technical Risk" .-> TD
    TD -. "Feasibility" .-> CD
    
    %% Horizontal Consultation
    LP <--> QL
    AD <--> LP
```
**Sources:** [ .claude/agents/art-director.md:132-141 ](), [ .claude/agents/qa-lead.md:144-150 ](), [ .claude/agents/producer.md:156-169 ](), [ .claude/agents/technical-director.md:145-160 ](), [ .claude/agents/systems-designer.md:140-155 ]().

## Delegation Rules and Conflict Resolution

The hierarchy is governed by strict rules to ensure consistency and prevent agents from overstepping their domains.

### Escalation Protocol
1.  **Scope and Schedule**: If a task exceeds capacity or conflicts with milestones, it must be escalated to the `producer` [ .claude/agents/producer.md:164-169 ]().
2.  **Vision and Experience**: Conflicts regarding player experience, "fun," or game pillars are escalated to the `creative-director` [ .claude/agents/systems-designer.md:148-151 ]().
3.  **Technical Veto**: If a design is unperformant or architecturally unsound, the `technical-director` provides the final architectural veto [ .claude/agents/technical-director.md:155-160 ]().

### Delegation Constraints
Agents are explicitly forbidden from performing tasks outside their domain:
*   **Art Director** must NOT write code or shaders; they delegate to the `technical-artist` [ .claude/agents/art-director.md:124-129 ]().
*   **QA Lead** must NOT fix bugs directly; they assign them to the appropriate programmer [ .claude/agents/qa-lead.md:137-139 ]().
*   **Systems Designer** must NOT make high-level design direction decisions; they defer to the `game-designer` [ .claude/agents/systems-designer.md:133-135 ]().

**Sources:** [ .claude/agents/art-director.md:124-131 ](), [ .claude/agents/qa-lead.md:137-143 ](), [ .claude/agents/systems-designer.md:133-139 ](), [ .claude/agents/producer.md:107-114 ]().

## Implementation: From Logic to File

The hierarchy is implemented via the `.claude/agents/` directory, where each markdown file defines the persona, tools, and constraints for that specific role.

### Logic to Code Entity Mapping
```mermaid
graph LR
    subgraph NL_Space ["Natural Language Space (Intent)"]
        UserReq["'Ensure this sprint is bug-free'"]
    end

    subgraph Agent_Logic ["Agent Logic (Tier 2/3)"]
        QL_Agent["qa-lead.md"]
        QT_Agent["qa-tester.md"]
    end

    subgraph Code_Entities ["Code & State Entities"]
        QA_Plan["production/qa/qa-plan-[sprint].md"]
        Test_File["tests/unit/[system]_test.gd"]
        Smoke_Skill["/smoke-check (SKILL.md)"]
    end

    UserReq --> QL_Agent
    QL_Agent -- "Runs skill" --> Smoke_Skill
    QL_Agent -- "Generates" --> QA_Plan
    QL_Agent -- "Delegates to" --> QT_Agent
    QT_Agent -- "Scaffolds" --> Test_File
```

### Data Flow during Coordination
When a `producer` or `qa-lead` initiates a quality cycle, the following data flow occurs:
1.  **Classification**: The `qa-lead` (via `/qa-plan`) reads story files and classifies them by type (Logic, Integration, Visual, etc.) [ .claude/skills/qa-plan/SKILL.md:82-95 ]().
2.  **Evidence Requirements**: The system enforces specific evidence based on story type (e.g., Logic requires automated tests in `tests/unit/`) [ .claude/docs/coding-standards.md:33-40 ]().
3.  **Gate Verification**: Director agents use specific `Gate Verdict Formats` (e.g., `[GATE-ID]: APPROVE`) to provide binding feedback on artifacts [ .claude/agents/technical-director.md:114-123 ](), [ .claude/agents/producer.md:115-134 ]().
4.  **State Persistence**: Agents update `production/session-state/active.md` after each section of work to maintain a team-wide source of truth [ .claude/agents/systems-designer.md:41-43 ]().

**Sources:** [ .claude/docs/coding-standards.md:27-40 ](), [ .claude/agents/qa-lead.md:68-85 ](), [ .claude/agents/systems-designer.md:35-44 ](), [ .claude/skills/qa-plan/SKILL.md:1-8 ]().

---

# Page: Collaborative Protocol

# Collaborative Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/templates/accessibility-requirements.md
- .claude/docs/templates/architecture-traceability.md
- .claude/docs/templates/collaborative-protocols/design-agent-protocol.md
- .claude/docs/templates/collaborative-protocols/implementation-agent-protocol.md
- .claude/docs/templates/collaborative-protocols/leadership-agent-protocol.md
- docs/COLLABORATIVE-DESIGN-PRINCIPLE.md

</details>



The Collaborative Protocol defines the human-in-the-loop interaction model for the Claude Code Game Studios framework. It shifts the AI from an autonomous generator to a **Collaborative Consultant**, ensuring that all creative, architectural, and strategic decisions remain under the user's control [docs/COLLABORATIVE-DESIGN-PRINCIPLE.md:7-12](). This protocol is enforced across all 49 agents in the hierarchy through specialized instructions that gate file-writing permissions behind explicit user approval [docs/COLLABORATIVE-DESIGN-PRINCIPLE.md:22-28]().

## The Question → Options → Decision Loop

The core of the protocol is a structured five-stage loop designed to prevent "hallucinated" designs and ensure alignment with the project's vision [docs/COLLABORATIVE-DESIGN-PRINCIPLE.md:46-138]().

### 1. Clarification (Question)
Agents are instructed to never assume project requirements. Before any work begins, the agent must identify ambiguities and ask clarifying questions [docs/templates/collaborative-protocols/design-agent-protocol.md:14-19]().
*   **Implementation:** Agents use the `AskUserQuestion` tool to batch up to 4 constrained questions [docs/templates/collaborative-protocols/design-agent-protocol.md:19-19]().

### 2. Proposal (Options)
Instead of providing a single "correct" answer, agents present 2-4 distinct approaches [docs/templates/collaborative-protocols/design-agent-protocol.md:21-21]().
*   **Content:** Each option must include Pros/Cons, alignment with Game Pillars, and reference game examples [docs/templates/collaborative-protocols/design-agent-protocol.md:22-25]().
*   **Recommendation:** The agent provides an expert recommendation but explicitly defers the final choice to the user [docs/templates/collaborative-protocols/design-agent-protocol.md:25-25]().

### 3. Selection (Decision)
The user selects an option or provides a hybrid direction. Agents use the **Explain → Capture** pattern where the detailed reasoning is in the chat text, and the `AskUserQuestion` tool provides a clean UI for the final selection [docs/templates/collaborative-protocols/design-agent-protocol.md:110-115]().

### 4. Iteration (Draft)
Agents draft content (GDD sections or code skeletons) incrementally. They are required to show one section at a time, get feedback, and refine before moving to the next [docs/templates/collaborative-protocols/design-agent-protocol.md:28-31]().

### 5. Authorization (Approval)
This is the **Write-Permission Gate**. No agent may use `write_to_file` or `edit_file` without an explicit "yes" from the user in response to a specific request: *"May I write this to [filepath]?"* [docs/templates/collaborative-protocols/design-agent-protocol.md:33-36]().

**Collaborative Protocol Data Flow**
```mermaid
graph TD
    User["User (Creative Director)"]
    Agent["Agent (Expert Consultant)"]
    Tool["AskUserQuestion Tool"]
    FS["File System"]

    User -- "/start or Command" --> Agent
    Agent -- "Analyze Context" --> Agent
    Agent -- "Explain & Present Options" --> Tool
    Tool -- "Selectable UI" --> User
    User -- "Selection/Decision" --> Agent
    Agent -- "Incremental Draft" --> User
    User -- "Feedback/Refinement" --> Agent
    Agent -- "Final Request: 'May I write?'" --> User
    User -- "YES" --> Agent
    Agent -- "Write/Edit Tool" --> FS
```
Sources: [docs/COLLABORATIVE-DESIGN-PRINCIPLE.md:42-138](), [.claude/docs/templates/collaborative-protocols/design-agent-protocol.md:10-38]()

## Tier-Specific Protocol Applications

The protocol is applied differently based on the agent's tier and responsibility (Design, Implementation, or Leadership).

### Implementation Protocol (Tier 2/3)
Implementation agents (e.g., `godot-specialist`) focus on **Architectural Transparency**. Before writing code, they must propose a class structure and data flow [docs/templates/collaborative-protocols/implementation-agent-protocol.md:26-30]().
*   **Key Check:** They must flag any deviations from the Design Document caused by technical constraints [docs/templates/collaborative-protocols/implementation-agent-protocol.md:35-35]().
*   **Proactive Quality:** They are required to close tasks using the `/story-done` skill, which triggers a final verification of acceptance criteria and checks for GDD/ADR deviations [docs/templates/collaborative-protocols/implementation-agent-protocol.md:43-47]().

### Leadership Protocol (Tier 1)
Leadership agents (e.g., `game-director`) apply the protocol to **Strategic Conflict Resolution**.
*   **Context Gathering:** They review `design/pillars.md` and `production/sprints/` to understand what is at stake [docs/templates/collaborative-protocols/leadership-agent-protocol.md:53-57]().
*   **Impact Analysis:** Options must include downstream consequences for the schedule, budget, and team morale [docs/templates/collaborative-protocols/leadership-agent-protocol.md:28-30]().
*   **Cascading:** Once a decision is made, the leader is responsible for documenting it in an ADR (Architecture Decision Record) using the `architecture-decision-record.md` template and notifying sub-departments [docs/templates/collaborative-protocols/leadership-agent-protocol.md:41-43]().

**Implementation Protocol Entity Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        DesignDoc["design/gdd/*.md"]
        StoryFile["production/stories/*.md"]
        UserDecision["User Decision"]
    end

    subgraph "Code Entity Space"
        AgentImpl[".claude/docs/templates/collaborative-protocols/implementation-agent-protocol.md"]
        AskTool["AskUserQuestion"]
        StoryDone["/story-done"]
        WriteTool["write_to_file"]
    end

    DesignDoc --> AgentImpl
    StoryFile --> AgentImpl
    AgentImpl -- "Step 2: Architecture Questions" --> AskTool
    AskTool --> UserDecision
    UserDecision -- "Step 5: Permission Gate" --> WriteTool
    WriteTool --> StoryDone
    StoryDone -- "Final Verification" --> DesignDoc
```
Sources: [.claude/docs/templates/collaborative-protocols/implementation-agent-protocol.md:10-47](), [.claude/docs/templates/collaborative-protocols/leadership-agent-protocol.md:10-44](), [.claude/docs/templates/collaborative-protocols/design-agent-protocol.md:5-9]()

## Tool Integration: `AskUserQuestion`

The `AskUserQuestion` tool is the primary mechanism for structured collaboration. It prevents the "wall of text" problem by providing a selectable interface for the user.

| Feature | Implementation Detail |
| :--- | :--- |
| **Batching** | Up to 4 independent questions per call to minimize round-trips [.claude/docs/templates/collaborative-protocols/design-agent-protocol.md:123-123](). |
| **Headers** | Categorizes questions (e.g., "Architecture", "Discovery", "Failure") [.claude/docs/templates/collaborative-protocols/design-agent-protocol.md:140-146](). |
| **Recommended Label** | Agents must append "(Recommended)" to their preferred option to guide the user [.claude/docs/templates/collaborative-protocols/design-agent-protocol.md:135-135](). |
| **Markdown Previews** | Used within the tool to show side-by-side code comparisons or formula variations [.claude/docs/templates/collaborative-protocols/design-agent-protocol.md:136-136](). |

### Usage Constraints
*   **Never use for Yes/No:** Simple confirmations like "May I write?" should be plain text to keep the flow fast [.claude/docs/templates/collaborative-protocols/design-agent-protocol.md:128-128]().
*   **Never use for Discovery:** Open-ended "What do you think?" questions must remain in the conversational space [.claude/docs/templates/collaborative-protocols/design-agent-protocol.md:127-127]().
*   **Subagent Limitations:** When running as a Task subagent, the tool may not be available; agents must structure text for the orchestrator to present [docs/templates/collaborative-protocols/design-agent-protocol.md:129-131]().

Sources: [.claude/docs/templates/collaborative-protocols/design-agent-protocol.md:108-157](), [docs/COLLABORATIVE-DESIGN-PRINCIPLE.md:42-138]()

---

# Page: Path-Scoped Rules and Coding Standards

# Path-Scoped Rules and Coding Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/qa-lead.md
- .claude/agents/qa-tester.md
- .claude/docs/coding-standards.md
- .claude/docs/templates/test-evidence.md
- .claude/docs/templates/test-plan.md
- .claude/hooks/notify.sh
- .claude/rules/design-docs.md
- .claude/settings.json
- .claude/skills/qa-plan/SKILL.md
- design/CLAUDE.md
- docs/CLAUDE.md
- src/.gitkeep
- src/CLAUDE.md

</details>



The Claude Code Game Studios architecture utilizes a directory-based rule enforcement system. By leveraging the `paths` metadata in `.claude/rules/`, the system automatically injects specific constraints, coding standards, and architectural requirements into the agent's context based on the file currently being edited or created. This ensures that a `gameplay-specialist` adheres to different standards than a `shader-specialist` without requiring manual prompting.

## Rule Application Logic

The system defines 11 distinct rule sets that cover the entire game development lifecycle. These rules are triggered by the file path pattern, ensuring that agents maintain specialized knowledge and formatting standards relevant to the specific domain.

### Rule Mapping Overview

| Rule File | Target Path | Primary Focus |
| :--- | :--- | :--- |
| `gameplay-code.md` | `src/gameplay/**` | Core mechanics, state machines, and player interaction. |
| `engine-code.md` | `src/core/**` | Low-level wrappers, engine-specific optimizations. |
| `ai-code.md` | `src/ai/**` | Pathfinding, behavior trees, and utility-based AI. |
| `network-code.md` | `src/networking/**` | Latency compensation, serialization, and state sync. |
| `ui-code.md` | `src/ui/**` | Layout logic, widget lifecycle, and input handling. |
| `design-docs.md` | `design/gdd/**` | GDD structure, formulas, and acceptance criteria. |
| `narrative.md` | `design/narrative/**` | Dialogue trees, lore consistency, and character sheets. |
| `data-files.md` | `assets/data/**` | JSON schema validity and balance data constraints. |
| `test-standards.md` | `tests/**` | Unit test coverage and integration test mocking. |
| `prototype-code.md` | `prototypes/**` | Rapid iteration, minimal documentation requirements. |
| `shader-code.md` | `assets/shaders/**` | GPU performance, math optimizations, and vertex/frag logic. |

**Sources:** `[.claude/rules/design-docs.md:2-4]()`, `[design/CLAUDE.md:5-15]()`, `[src/CLAUDE.md:19-24]()`

## Implementation: Path-Based Context Injection

The following diagram illustrates how the environment resolves which rules to apply during a file operation and how those rules bridge to specific code entities.

### Context to Code Entity Mapping
```mermaid
graph TD
    subgraph "Claude Code Context Injection"
        A["File Operation Request"] --> B{"Path Matcher"}
        B -- "design/gdd/*.md" --> C["Rule: design-docs.md"]
        B -- "src/*.{gd,cs,cpp}" --> D["Rule: gameplay-code.md"]
        B -- "tests/**/*_test.*" --> E["Rule: test-standards.md"]
    end
    
    subgraph "Natural Language Space (Rules)"
        C --> C1["8 Required Sections"]
        D --> D1["Data-Driven Values Only"]
        E --> E1["Arrange-Act-Assert Pattern"]
    end

    subgraph "Code Entity Space"
        C1 --> ENT1["design/gdd/combat-system.md"]
        D1 --> ENT2["src/gameplay/DamageCalculator.gd"]
        E1 --> ENT3["tests/unit/combat_logic_test.gd"]
    end
    
    subgraph "Validation Hooks"
        ENT1 & ENT2 & ENT3 --> H["validate-commit.sh"]
        H --> J["Commit Success"]
    end
```
**Sources:** `[.claude/settings.json:52-60]()`, `[src/CLAUDE.md:11-17]()`, `[.claude/agents/qa-tester.md:69-71]()`

## Design Document Standards

The `design-docs.md` rule set is strictly enforced for non-code assets. It mandates a specific 8-section structure for all Game Design Documents (GDD) located in `design/gdd/`.

### Mandatory GDD Sections
1.  **Overview**: High-level summary. [design/CLAUDE.md:8-8]()
2.  **Player Fantasy**: The emotional/experiential goal. [design/CLAUDE.md:9-9]()
3.  **Detailed Rules**: The logic of the system. [design/CLAUDE.md:10-10]()
4.  **Formulas**: Mathematical definitions with variables. [design/CLAUDE.md:11-11]()
5.  **Edge Cases**: Explicit handling of non-standard states. [design/CLAUDE.md:12-12]()
6.  **Dependencies**: Bidirectional mapping of system interactions. [design/CLAUDE.md:13-13]()
7.  **Tuning Knobs**: Exposed variables for balancing. [design/CLAUDE.md:14-14]()
8.  **Acceptance Criteria**: Testable verification steps for QA. [design/CLAUDE.md:15-15]()

### Procedural Requirements
Agents must avoid ambiguous language and write documents incrementally. Every GDD must be indexed in `design/gdd/systems-index.md` [design/CLAUDE.md:19-19](). Validation is performed via the `/design-review` skill [design/CLAUDE.md:23-23]().

**Sources:** `[design/CLAUDE.md:5-25]()`, `[.claude/docs/coding-standards.md:12-24]()`

## Global Coding and Testing Standards

Global standards are defined in `.claude/docs/coding-standards.md` and enforced across all agents.

### Verification-Driven Development (VDD)
The studio follows a "Verification-driven development" model:
*   **Logic Stories**: Require automated unit tests in `tests/unit/[system]/`. This is a **BLOCKING** gate [ .claude/docs/coding-standards.md:33-35]().
*   **Integration Stories**: Require integration tests or documented playtests. This is a **BLOCKING** gate [.claude/docs/coding-standards.md:36-36]().
*   **Visual/UI Stories**: Require screenshots and lead sign-off in `production/qa/evidence/`. This is **ADVISORY** [.claude/docs/coding-standards.md:37-38]().

### Automated Test Architecture
Tests must follow strict naming and isolation rules to ensure CI/CD reliability.

```mermaid
classDiagram
    class TestFile {
        +String system_feature_test
        +test_scenario_expected()
    }
    class TestRules {
        +Determinism: No random seeds
        +Isolation: Setup/Teardown per test
        +NoHardcodedData: Use factories
        +Independence: No File IO/API calls
    }
    TestFile ..> TestRules : Must Adhere
```

**Sources:** `[.claude/docs/coding-standards.md:27-49]()`, `[.claude/agents/qa-tester.md:65-71]()`, `[.claude/agents/qa-lead.md:68-79]()`

## Validation Pipeline

Rules are enforced during the development lifecycle via automated hooks defined in `.claude/settings.json`.

1.  **Pre-Tool Use**: `validate-commit.sh` and `validate-push.sh` intercept bash commands to check for design doc compliance and protected branch rules [.claude/settings.json:52-67]().
2.  **Post-Tool Use**: `validate-assets.sh` and `validate-skill-change.sh` run after `Write` or `Edit` operations to ensure JSON schema validity and skill structural compliance [.claude/settings.json:69-84]().
3.  **Notification**: `notify.sh` provides system-level feedback (e.g., Windows toast notifications) when validation fails or attention is needed [.claude/hooks/notify.sh:1-36]().

**Sources:** `[.claude/settings.json:34-158]()`, `[src/CLAUDE.md:11-17]()`, `[docs/CLAUDE.md:5-26]()`

---

# Page: Context Management and Session State

# Context Management and Session State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/CLAUDE-local-template.md
- .claude/docs/context-management.md
- .claude/docs/directory-structure.md
- .claude/docs/templates/game-concept.md
- .claude/docs/templates/systems-index.md
- .claude/hooks/log-agent.sh
- .claude/hooks/pre-compact.sh
- .claude/hooks/session-start.sh
- .claude/hooks/validate-commit.sh
- .claude/statusline.sh

</details>



Context is the most critical resource in a Claude Code session. Because LLM context windows are finite, the system employs a "File-Backed State" strategy where the disk serves as the primary memory, and the conversation history is treated as ephemeral [ .claude/docs/context-management.md:1-9](). This page details the mechanisms used to maintain continuity across compactions, crashes, and multi-agent handoffs.

## File-Backed State Strategy

The core principle of the system is that **the file is the memory, not the conversation** [ .claude/docs/context-management.md:7-8](). Agents are instructed to persist all significant milestones to disk immediately to ensure that context loss during compaction or session restarts does not result in data loss.

### The Session State File (`active.md`)

The file `production/session-state/active.md` acts as a living checkpoint for the current work session [ .claude/docs/context-management.md:10-12](). Agents update this file after:
*   A design section is approved and written to file [ .claude/docs/context-management.md:15]().
*   An architectural decision is made [ .claude/docs/context-management.md:16]().
*   Implementation milestones are reached or test results are obtained [ .claude/docs/context-management.md:17-18]().

The state file is specifically structured to contain the current task, a progress checklist, key decisions, files being worked on, and open questions [ .claude/docs/context-management.md:20-21]().

### Data Flow: State Recovery
The following diagram illustrates how state is recovered after a session disruption (compaction or crash) using the file-backed strategy.

**Session Recovery Flow**
```mermaid
graph TD
    subgraph "Volatile Space (LLM Context)"
        A["Conversation History"] -- "Compaction/Crash" --> B["Context Lost"]
    end

    subgraph "Persistent Space (Disk)"
        C["production/session-state/active.md"]
        D["Design/Code Files"]
    end

    B --> E["session-start.sh Hook"]
    E --> F["Read active.md"]
    F --> G["Read Modified Files"]
    G --> H["Restore Agent Context"]
    
    H -.-> I["Resume Task"]
```
Sources: [ .claude/docs/context-management.md:100-108](), [ .claude/hooks/session-start.sh:58-72](), [ .claude/statusline.sh:92-93]()

## Incremental File Writing

To prevent the context window from being overwhelmed by large documents, agents use an incremental writing process. This keeps the active conversation focused on the *current* task rather than the entire history of a document [ .claude/docs/context-management.md:43-55]().

1.  **Skeleton Creation**: The agent creates the file immediately with a skeleton (headers, empty bodies) [ .claude/docs/context-management.md:47]().
2.  **Sectional Drafting**: One section is discussed and drafted at a time in conversation (~3-5k tokens) [ .claude/docs/context-management.md:48-55]().
3.  **Immediate Write**: Each section is written to the file as soon as it's approved [ .claude/docs/context-management.md:49]().
4.  **State Update**: The session state file is updated after each section [ .claude/docs/context-management.md:50]().
5.  **Safe Compaction**: After writing, previous discussion about that section can be safely compacted as decisions are now on disk [ .claude/docs/context-management.md:51-52]().

Sources: [ .claude/docs/context-management.md:43-57]()

## The STATUS Block and Status Line

When a project reaches the **Production**, **Polish**, or **Release** stages, agents maintain a structured `<!-- STATUS -->` block within `active.md` [ .claude/docs/context-management.md:23-26](). This block is parsed by `statusline.sh` to provide a real-time breadcrumb display in the terminal.

### STATUS Block Format
The block uses specific markers to define the current hierarchy of work [ .claude/docs/context-management.md:29-33]().
```markdown
<!-- STATUS -->
Epic: Combat System
Feature: Melee Combat
Task: Implement hitbox detection
<!-- /STATUS -->
```
Sources: [ .claude/docs/context-management.md:28-34]()

### Status Line Logic (`statusline.sh`)
The `statusline.sh` script aggregates system metadata and project state into a single line: `ctx% | model | production stage [| Epic > Feature > Task]` [ .claude/statusline.sh:5]().

| Component | Source / Logic |
| :--- | :--- |
| **Context %** | Parsed from JSON `context_window.used_percentage` [ .claude/statusline.sh:12](). |
| **Model** | Parsed from JSON `model.display_name` [ .claude/statusline.sh:11](). |
| **Stage** | Read from `production/stage.txt` or auto-detected via artifacts (e.g., `game-concept.md`, `systems-index.md`, or `src/` file count) [ .claude/statusline.sh:33-87](). |
| **Breadcrumb** | Parsed from the `<!-- STATUS -->` block in `production/session-state/active.md` [ .claude/statusline.sh:91-118](). |

Sources: [ .claude/statusline.sh:1-121]()

## Proactive Compaction and Budgets

Agents are instructed to "compact proactively" at **60-70%** context usage rather than waiting for the limit [ .claude/docs/context-management.md:59](). 

### Context Budgets
The system defines standard budgets for different task types to guide agent behavior:
*   **Light (Read/Review):** ~3k tokens startup [ .claude/docs/context-management.md:68]().
*   **Medium (Implement Feature):** ~8k tokens [ .claude/docs/context-management.md:69]().
*   **Heavy (Multi-system Refactor):** ~15k tokens [ .claude/docs/context-management.md:70]().

### Subagent Delegation
To keep the main session context clean, agents delegate research and exploration to subagents, which run in their own context windows [ .claude/docs/context-management.md:72-75]().
*   **Subagents:** Used for investigating multiple files or research consuming >5k tokens of reads [ .claude/docs/context-management.md:77-78]().
*   **Direct Reads:** Used when the target is limited to 1-2 specific files [ .claude/docs/context-management.md:79]().

Sources: [ .claude/docs/context-management.md:57-81]()

## Compaction Summary Requirements

When a `/compact` command is issued, or the system triggers compaction, the `pre-compact.sh` hook dumps the session state into the conversation to ensure it is captured in the summary [ .claude/hooks/pre-compact.sh:2-4]().

**Context Preservation Map**
```mermaid
classDiagram
    class active_md {
        +String current_task
        +List progress_checklist
        +List key_decisions
        +List files_in_progress
    }
    class CompactionSummary {
        +Reference active_md
        +List modified_files
        +List architectural_decisions
        +List active_sprint_tasks
        +List agent_outcomes
        +List test_results
    }
    CompactionSummary --> active_md : "Refers to for recovery"
```
Sources: [ .claude/docs/context-management.md:20-21](), [ .claude/docs/context-management.md:84-95](), [ .claude/hooks/pre-compact.sh:9-25]()

---

# Page: Skills (Slash Commands)

# Skills (Slash Commands)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/godot-csharp-specialist.md
- .claude/docs/quick-start.md
- .claude/docs/skills-reference.md
- .claude/docs/workflow-catalog.yaml
- .claude/skills/setup-engine/SKILL.md
- README.md
- UPGRADING.md
- docs/WORKFLOW-GUIDE.md

</details>



The primary interface for interacting with the Claude Code Game Studios framework is a suite of **72 slash commands**. These commands, referred to as "Skills," encapsulate complex multi-agent workflows, professional game development methodologies, and automated repository management into single entry points.

The system has expanded from an initial 37 commands to a comprehensive 72-skill suite, designed to guide a project from initial concept through architecture, production, QA, release, and live operations. This ensures that all architectural standards and design pillars are maintained throughout the project lifecycle.

### Command Taxonomy

The skills are organized into functional groups, each managed by specific tiers of the Agent Hierarchy. Type `/` in Claude Code to access the full catalog.

| Category | Primary Responsibility | Key Commands |
|:---|:---|:---|
| **Project Lifecycle** | Onboarding, Ideation, and GDD Authoring | `/start`, `/brainstorm`, `/design-system`, `/gate-check` |
| **Architecture & Design** | Technical foundations and UX specs | `/create-architecture`, `/architecture-decision`, `/ux-design` |
| **Production & Quality** | Sprints, Stories, and Code Review | `/sprint-plan`, `/create-stories`, `/dev-story`, `/code-review` |
| **QA & Testing** | Validation suites and evidence review | `/qa-plan`, `/smoke-check`, `/regression-suite`, `/skill-test` |
| **Team Orchestration** | Cross-department pipeline execution | `/team-combat`, `/team-ui`, `/team-narrative`, `/team-qa` |
| **Release & Live-Ops** | Deployment readiness and post-launch | `/release-checklist`, `/hotfix`, `/patch-notes`, `/localize` |

Sources: [.claude/docs/skills-reference.md:1-128](), [README.md:95-133]()

---

### Command Execution Flow
The following diagram illustrates how a Natural Language command (User Space) triggers specific logic within the Code Entity Space, specifically targeting the `skills-reference.md` definitions and the `workflow-catalog.yaml` phases.

**User Command to System Pipeline**
```mermaid
graph TD
    User["User Input: '/team-combat'"] -- "Triggers" --> Router["Command Router"]
    Router -- "Look up" --> Ref[".claude/docs/skills-reference.md"]
    Ref -- "Identify Agents" --> Orchestrator["Lead Agent (e.g., gameplay-programmer)"]
    
    subgraph "Code Entity Space"
    Orchestrator -- "Phase 1: Design" --> GDD["design/gdd/"]
    Orchestrator -- "Phase 2: Implementation" --> Src["src/gameplay/"]
    Orchestrator -- "Phase 3: Validation" --> Tests["tests/"]
    end

    Orchestrator -- "Updates" --> State["production/session-state/active.md"]
    Orchestrator -- "Consults" --> Catalog[".claude/docs/workflow-catalog.yaml"]
```
Sources: [.claude/docs/skills-reference.md:119-119](), [.claude/docs/workflow-catalog.yaml:1-15](), [docs/WORKFLOW-GUIDE.md:9-11]()

---

### 3.1 Project Lifecycle Skills
These skills manage the full project lifecycle from "zero-to-one." They focus on high-level strategy, engine configuration, and the creation of the **Game Design Document (GDD)**. 

*   **Onboarding:** `/start` acts as the intelligent router, analyzing the repository to recommend one of four workflow paths (A-D) [docs/WORKFLOW-GUIDE.md:50-66]().
*   **Engine Setup:** `/setup-engine` pins version data and populates engine reference docs via `WebSearch` to prevent LLM hallucinations regarding API changes [.claude/skills/setup-engine/SKILL.md:1-10]().
*   **Gap Analysis:** `/project-stage-detect` and `/gate-check` perform audits to ensure phase readiness (Concept → Systems Design → Technical Setup → etc.) [.claude/docs/workflow-catalog.yaml:17-190]().

For details, see [Project Lifecycle Skills](#3.1).

---

### 3.2 Architecture and Design Pipeline Skills
This group forms the bridge between high-level design documents and technical implementation.

*   **Technical Foundation:** `/create-architecture` and `/architecture-decision` (ADRs) establish the "how" of the project, documented in `docs/architecture/` [.claude/docs/skills-reference.md:37-40]().
*   **UX Pipeline:** `/ux-design` and `/ux-review` manage screen flows, HUD layouts, and interaction patterns, ensuring accessibility compliance [.claude/docs/skills-reference.md:30-31]().
*   **Syncing:** `/propagate-design-change` finds affected ADRs and stories when a GDD is updated [.claude/docs/skills-reference.md:24-24]().

For details, see [Architecture and Design Pipeline Skills](#3.2).

---

### 3.3 Production and Quality Skills
These skills handle the iterative loop of building, reviewing, and maintaining the codebase during the Production phase.

*   **Agile Management:** `/sprint-plan`, `/create-epics`, and `/create-stories` decompose design into implementable story files in `production/epics/` [.claude/docs/skills-reference.md:46-49]().
*   **Implementation:** `/dev-story` routes tasks to the correct programmer agent based on the story's path (gameplay, engine, AI, etc.) [.claude/docs/skills-reference.md:48-48]().
*   **Code Quality:** `/code-review` and `/tech-debt` enforce standards defined in `.claude/rules/` [.claude/docs/skills-reference.md:60-66]().

For details, see [Production and Quality Skills](#3.3).

---

### 3.4 QA and Testing Skills
A comprehensive suite for verifying game stability and skill performance.

*   **Verification:** `/qa-plan`, `/smoke-check`, and `/regression-suite` map test coverage to GDD critical paths [.claude/docs/skills-reference.md:74-77]().
*   **Self-Testing:** `/skill-test` and `/skill-improve` allow the framework to validate its own slash commands for structural and behavioral compliance [.claude/docs/skills-reference.md:82-82]().

For details, see [QA and Testing Skills](#3.4).

---

### 3.5 Team Orchestration Skills
The `/team-*` commands coordinate multiple specialized agents (Tier 3) under a Lead (Tier 2) to execute full department pipelines.

**Multi-Agent Team Pipeline**
```mermaid
sequenceDiagram
    participant U as User
    participant D as Director (Tier 1)
    participant L as Lead (Tier 2)
    participant S as Specialist (Tier 3)

    U->>D: /team-combat "Add fire damage"
    D->>L: Delegate Design (game-designer)
    L->>S: Draft Implementation (gameplay-programmer)
    S-->>L: Code + Tests
    L->>S: Validate (qa-tester)
    S-->>D: Validation Report
    D->>U: Final Approval Request
```
Sources: [.claude/docs/skills-reference.md:113-128](), [.claude/docs/quick-start.md:126-134]()

For details, see [Team Orchestration Skills](#3.5).

---

### 3.6 Release and Live-Ops Skills
These skills facilitate the transition from development to distribution and post-launch maintenance.

*   **Readiness:** `/release-checklist` and `/launch-checklist` perform final audits across all departments [.claude/docs/skills-reference.md:99-100]().
*   **Maintenance:** `/hotfix` provides a sandboxed workflow for emergency patches, while `/localize` handles string extraction and translation readiness [.claude/docs/skills-reference.md:103-111]().

For details, see [Release and Live-Ops Skills](#3.6).

---

# Page: Project Lifecycle Skills

# Project Lifecycle Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/godot-csharp-specialist.md
- .claude/docs/workflow-catalog.yaml
- .claude/skills/asset-audit/SKILL.md
- .claude/skills/brainstorm/SKILL.md
- .claude/skills/create-architecture/SKILL.md
- .claude/skills/design-review/SKILL.md
- .claude/skills/design-system/SKILL.md
- .claude/skills/gate-check/SKILL.md
- .claude/skills/map-systems/SKILL.md
- .claude/skills/project-stage-detect/SKILL.md
- .claude/skills/prototype/SKILL.md
- .claude/skills/quick-design/SKILL.md
- .claude/skills/reverse-document/SKILL.md
- .claude/skills/setup-engine/SKILL.md
- .claude/skills/start/SKILL.md

</details>



This section covers the specialized skills (slash commands) that manage a game's journey from initial ideation to release. These skills automate the "Director" and "Lead" level processes, ensuring that design precedes implementation and that every phase of development has a clear definition of "done."

## Onboarding and State Detection

The entry point for any project is the onboarding router, which determines the project's maturity and guides the user toward the appropriate workflow.

### `/start` (Onboarding Router)
The `/start` skill is the first-time entry point. It does not assume prior experience or an existing idea. It performs a silent scan of the project root to detect the presence of engine configurations, design docs, source code, and prototypes [ .claude/skills/start/SKILL.md:19-35]().

Based on this scan and user input, it routes the project into one of four paths:
*   **Path A (No idea):** Routes to `/brainstorm open` [ .claude/skills/start/SKILL.md:58-65]().
*   **Path B (Vague idea):** Routes to `/brainstorm [hint]` [ .claude/skills/start/SKILL.md:86-93]().
*   **Path C (Clear concept):** Offers a choice between formalizing via `/brainstorm` or jumping to `/setup-engine` [ .claude/skills/start/SKILL.md:113-124]().
*   **Path D (Existing work):** Routes to `/project-stage-detect` for gap analysis [ .claude/skills/start/SKILL.md:133-145]().

### `/project-stage-detect` (Gap Analysis)
This skill performs a deep diagnostic scan of the workspace. It counts GDD files, identifies major code systems in `src/`, checks for active sprint plans in `production/`, and evaluates test coverage [ .claude/skills/project-stage-detect/SKILL.md:24-59]().

It classifies the project into one of seven stages (Concept, Systems Design, Technical Setup, Pre-Production, Production, Polish, Release) [ .claude/skills/project-stage-detect/SKILL.md:64-74](). Crucially, it follows the **Collaborative Protocol** by asking clarifying questions about identified gaps (e.g., "I see combat code but no GDD; should we reverse-document?") rather than silently modifying files [ .claude/skills/project-stage-detect/SKILL.md:78-85]().

**Sources:** [ .claude/skills/start/SKILL.md:1-150](), [ .claude/skills/project-stage-detect/SKILL.md:1-196]()

---

## Concept and Engine Configuration

Before code is written, the game's identity and technical foundation must be established.

### `/brainstorm` (6-Phase Ideation)
A guided creative process that moves from "zero" to a structured `game-concept.md`. It uses professional techniques like **Verb-First Design**, **Mashup Method**, and **MDA Backward** [ .claude/skills/brainstorm/SKILL.md:84-96]().
*   **Phase 1:** Discovery of emotional anchors and practical constraints [ .claude/skills/brainstorm/SKILL.md:46-75]().
*   **Phase 2:** Generation of 3 distinct concepts with "Unique Hooks" [ .claude/skills/brainstorm/SKILL.md:81-108]().
*   **Phase 3:** Core Loop design (30-second to Progression loops) [ .claude/skills/brainstorm/SKILL.md:132-151]().

### `/setup-engine` (Engine Configuration)
This skill pins the project to a specific engine and version in `CLAUDE.md`. It provides a decision matrix comparing Godot 4, Unity, and Unreal Engine 5 based on project needs [ .claude/skills/setup-engine/SKILL.md:65-96](). 

It also performs a **Knowledge Gap Analysis**: if the chosen version is beyond the LLM's training data, it triggers `WebSearch` to populate `docs/engine-reference/` with updated API documentation [ .claude/skills/setup-engine/SKILL.md:3-6]().

**Sources:** [ .claude/skills/brainstorm/SKILL.md:1-160](), [ .claude/skills/setup-engine/SKILL.md:1-110]()

---

## Design and Decomposition

The transition from a high-level concept to implementable technical specs is handled by system mapping and authoring skills.

### `/map-systems` (System Decomposition)
This skill decomposes the `game-concept.md` into a `systems-index.md`. It identifies **Explicit Systems** (directly mentioned) and **Implicit Systems** (e.g., "Combat" implies "Damage Calculation" and "Status Effects") [ .claude/skills/map-systems/SKILL.md:61-88]().
It organizes systems into layers (Foundation, Core, Feature, Presentation, Polish) to determine the optimal design and build order [ .claude/skills/map-systems/SKILL.md:122-129]().

### `/design-system` (GDD Authoring)
Automates the creation of individual Game Design Documents (GDDs). It reads the `systems-index.md` to identify **Upstream Dependencies** (systems it depends on) and **Downstream Dependents** (systems that need its data) [ .claude/skills/design-system/SKILL.md:93-106]().
It supports a **Retrofit Mode** to fill gaps in existing documents without overwriting human-written content [ .claude/skills/design-system/SKILL.md:32-61]().

### `/quick-design` (Lightweight Spec)
For changes under 4 hours of implementation, such as **Tuning**, **Tweaks**, or **Additions**, this skill produces a `design/quick-specs/` document [ .claude/skills/quick-design/SKILL.md:11-17](). This avoids the overhead of a full GDD for minor adjustments like changing a jump height or adding a parry window [ .claude/skills/quick-design/SKILL.md:28-36]().

**Sources:** [ .claude/skills/map-systems/SKILL.md:1-160](), [ .claude/skills/design-system/SKILL.md:1-155](), [ .claude/skills/quick-design/SKILL.md:1-160]()

---

## Phase Management and Prototyping

The lifecycle is governed by formal "Gates" and experimental sandboxes.

### `/gate-check` (Phase Readiness)
Validates if the project is ready to move between stages (e.g., from *Systems Design* to *Technical Setup*). It checks for required artifacts like `systems-index.md` or `architecture/` ADRs [ .claude/skills/gate-check/SKILL.md:77-110](). If a gate passes, it updates `production/stage.txt`, which changes the system's global behavior and status line [ .claude/skills/gate-check/SKILL.md:30-31]().

### `/prototype` (Sandboxed Prototyping)
Used for technical spikes or core loop validation. It creates a sandboxed environment in the `prototypes/` directory [ .claude/skills/prototype/SKILL.md:44](). It produces a `REPORT.md` with a **PROCEED / PIVOT / KILL** recommendation [ .claude/skills/prototype/SKILL.md:66-109](). In `full` review mode, the `creative-director` agent must validate the result against game pillars [ .claude/skills/prototype/SKILL.md:124-128]().

### Data Flow: Concept to Implementation
The following diagram illustrates how natural language concepts are transformed into technical code entities through the lifecycle skills.

**Lifecycle Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept["game-concept.md"]
        GDD["design/gdd/combat-system.md"]
        Quick["design/quick-specs/tuning.md"]
    end

    subgraph "Orchestration (Skills)"
        Map["/map-systems"]
        Design["/design-system"]
        QuickS["/quick-design"]
    end

    subgraph "Code Entity Space"
        Index["design/gdd/systems-index.md"]
        Src["src/gameplay/combat/"]
        Pref[".claude/docs/technical-preferences.md"]
        ADR["docs/architecture/adr-001.md"]
    end

    Concept --> Map
    Map --> Index
    Index --> Design
    Design --> GDD
    QuickS --> Quick
    GDD --> ADR
    ADR --> Src
    Quick --> Src
    Pref --> Src
```
**Sources:** [ .claude/skills/map-systems/SKILL.md:110-129](), [ .claude/skills/design-system/SKILL.md:116-135](), [ .claude/skills/create-architecture/SKILL.md:125-155]()

### Project State Transitions
The lifecycle follows a strict state machine where transitions are gated by artifact completion.

**State Transition Diagram**
```mermaid
stateDiagram-v2
    [*] --> Concept: /start
    Concept --> SystemsDesign: /gate-check (Concept Doc + Pillars)
    SystemsDesign --> TechnicalSetup: /gate-check (Systems Index + MVP GDDs)
    TechnicalSetup --> PreProduction: /gate-check (Engine Config + ADRs)
    PreProduction --> Production: /gate-check (Prototype + UX Specs)
    Production --> Polish: /gate-check (Feature Complete)
    Polish --> Release: /gate-check (QA Sign-off)
    
    note right of Concept: /brainstorm
    note right of SystemsDesign: /map-systems & /design-system
    note right of TechnicalSetup: /setup-engine & /create-architecture
    note right of PreProduction: /prototype & /ux-design
```
**Sources:** [ .claude/skills/gate-check/SKILL.md:18-28](), [ .claude/docs/workflow-catalog.yaml:17-188](), [ .claude/skills/project-stage-detect/SKILL.md:64-74]()

---

# Page: Architecture and Design Pipeline Skills

# Architecture and Design Pipeline Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/technical-preferences.md
- .claude/skills/architecture-decision/SKILL.md
- .claude/skills/architecture-review/SKILL.md
- .claude/skills/art-bible/SKILL.md
- .claude/skills/asset-spec/SKILL.md
- .claude/skills/brainstorm/SKILL.md
- .claude/skills/create-architecture/SKILL.md
- .claude/skills/propagate-design-change/SKILL.md
- .claude/skills/prototype/SKILL.md
- .claude/skills/review-all-gdds/SKILL.md
- .claude/skills/ux-design/SKILL.md
- .claude/skills/ux-review/SKILL.md
- .github/CODEOWNERS
- .gitignore

</details>



The Architecture and Design Pipeline skills represent the critical transition phase from high-level game design to concrete technical implementation. These skills automate the extraction of technical requirements from Game Design Documents (GDDs), manage the lifecycle of Architectural Decision Records (ADRs), and ensure that user experience (UX) and art direction are codified into actionable specifications for developers and artists.

## Technical Architecture Pipeline

The pipeline follows a structured flow where design requirements are transformed into a "Technical Requirements Baseline" which then informs the system architecture and individual decisions.

### Data Flow: Design to Implementation
The following diagram illustrates how natural language design concepts in GDDs are converted into technical entities within the codebase.

**Architecture Translation Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Design)"
        GDD["GDD (.md files)"]
        SYS_IDX["systems-index.md"]
        REQ["Technical Requirements (TR-ID)"]
    end

    subgraph "Technical Bridge (Architecture)"
        TD_AGENT["technical-director (Agent)"]
        SK_ARCH["/create-architecture"]
        SK_ADR["/architecture-decision"]
        ADR_FILES["docs/architecture/adr-NNNN.md"]
        TR_REGISTRY["docs/architecture/tr-registry.yaml"]
    end

    subgraph "Code Entity Space (Implementation)"
        ENGINE_REF["docs/engine-reference/"]
        TECH_PREF[".claude/docs/technical-preferences.md"]
        CODE["Game Source Code"]
    end

    GDD -->|Extracted by| TD_AGENT
    SYS_IDX -->|Informs Layers| SK_ARCH
    TD_AGENT -->|Executes| SK_ARCH
    SK_ARCH -->|Generates| REQ
    REQ -->|Stored in| TR_REGISTRY
    SK_ADR -->|References| REQ
    SK_ADR -->|Writes| ADR_FILES
    ADR_FILES -->|Validates against| ENGINE_REF
    ADR_FILES -->|Updates| TECH_PREF
    TECH_PREF -->|Governs| CODE
```
**Sources:** [ .claude/skills/create-architecture/SKILL.md:12-18 ](), [ .claude/skills/architecture-decision/SKILL.md:73-81 ](), [ .claude/skills/architecture-review/SKILL.md:86-96 ]()

---

## Core Architecture Skills

### /create-architecture
This skill is executed by the `technical-director` agent to produce `docs/architecture/architecture.md`. It acts as the master blueprint for the game.
*   **Technical Requirements Baseline**: The skill reads all approved GDDs and extracts requirements into a numbered list (e.g., `TR-combat-001`). [ .claude/skills/create-architecture/SKILL.md:74-87 ]()
*   **System Layer Mapping**: Maps systems from `systems-index.md` into five standard layers: Presentation, Feature, Core, Foundation, and Platform. [ .claude/skills/create-architecture/SKILL.md:125-143 ]()
*   **Engine Awareness**: Automatically flags "Knowledge Gaps" if a system touches an engine domain that post-dates the LLM's training cutoff (verified via `docs/engine-reference/[engine]/VERSION.md`). [ .claude/skills/create-architecture/SKILL.md:97-118 ]()

### /architecture-decision
Creates or retrofits Architecture Decision Records (ADRs). ADRs are the authoritative record of "why" a technical choice was made.
*   **Stance Enforcement**: Before authoring, the skill checks `docs/registry/architecture.yaml` for "Architectural Stances" (e.g., forbidden patterns or mandatory interfaces) to prevent contradictions. [ .claude/skills/architecture-decision/SKILL.md:127-152 ]()
*   **Retrofit Mode**: Can be used to bring existing ADRs up to studio standards by adding missing `## Status`, `## ADR Dependencies`, or `## Engine Compatibility` sections. [ .claude/skills/architecture-decision/SKILL.md:20-57 ]()

### /architecture-review
A quality gate that validates the completeness of the architecture.
*   **Traceability Matrix**: Maps every `TR-ID` from the GDDs to a specific ADR. It identifies "Gaps" where a design requirement has no corresponding technical decision. [ .claude/skills/architecture-review/SKILL.md:136-163 ]()
*   **RTM Mode**: Extends the matrix to include links to specific Story files and Test files, creating a full `GDD -> ADR -> Story -> Test` traceability chain. [ .claude/skills/architecture-review/SKILL.md:23-28 ]()

**Sources:** [ .claude/skills/create-architecture/SKILL.md ](), [ .claude/skills/architecture-decision/SKILL.md ](), [ .claude/skills/architecture-review/SKILL.md ]()

---

## Design Consistency and Propagation

### /review-all-gdds
Unlike `/design-review` (which checks a single file), this skill performs holistic cross-document analysis.
*   **Dependency Bidirectionality**: Ensures that if GDD-A depends on GDD-B, GDD-B acknowledges GDD-A as a dependent. [ .claude/skills/review-all-gdds/SKILL.md:114-121 ]()
*   **Rule Contradictions**: Scans for conflicting logic (e.g., one GDD setting a stat floor while another defines a mechanic that bypasses it). [ .claude/skills/review-all-gdds/SKILL.md:129-149 ]()

### /propagate-design-change
Manages the "ripple effect" when a design is updated mid-production.
*   **Conceptual Diff**: Compares the current GDD against the previous version in Git to identify modified formulas or rules. [ .claude/skills/propagate-design-change/SKILL.md:37-68 ]()
*   **Impact Assessment**: Categorizes affected ADRs as `Still Valid`, `Needs Review`, or `Likely Superseded`. [ .claude/skills/propagate-design-change/SKILL.md:85-103 ]()

**Sources:** [ .claude/skills/review-all-gdds/SKILL.md ](), [ .claude/skills/propagate-design-change/SKILL.md ]()

---

## UX and Art Pipeline

The UX and Art skills ensure that the "look and feel" of the game is documented with the same technical rigor as the code.

### UX Design Flow
```mermaid
graph LR
    subgraph "Input Documents"
        PJ["player-journey.md"]
        GDD_UI["GDD UI Requirements"]
        TECH_PREF_INPUT[".claude/docs/technical-preferences.md"]
    end

    subgraph "UX Designer Agent"
        SK_UX["/ux-design"]
        SK_UX_REV["/ux-review"]
    end

    subgraph "Output Specs"
        HUD["design/ux/hud.md"]
        SPEC["design/ux/[screen].md"]
        PATTERNS["design/ux/interaction-patterns.md"]
    end

    PJ --> SK_UX
    GDD_UI --> SK_UX
    TECH_PREF_INPUT -->|Input Methods| SK_UX
    SK_UX --> SPEC
    SK_UX --> HUD
    SPEC --> SK_UX_REV
    HUD --> SK_UX_REV
```
**Sources:** [ .claude/skills/ux-design/SKILL.md:32-110 ](), [ .claude/skills/ux-review/SKILL.md:45-60 ]()

### /ux-design & /ux-review
*   **Contextual Awareness**: `/ux-design` reads the `player-journey.md` to determine the player's emotional state on arrival at a specific screen. [ .claude/skills/ux-design/SKILL.md:44-55 ]()
*   **Input Method Coverage**: The review skill validates that the design covers all target inputs (Keyboard, Gamepad, Touch) defined in `technical-preferences.md`. [ .claude/skills/ux-review/SKILL.md:102-108 ]()
*   **Data Ownership**: Validates that no UI element "owns" game state; every displayed element must have a source system defined in a GDD. [ .claude/skills/ux-review/SKILL.md:109-114 ]()

### Art and Asset Specs
*   **/art-bible**: Establishes visual pillars and technical constraints (e.g., texel density, polygon budgets).
*   **/asset-spec**: Generates detailed requirements for individual assets, including naming conventions and import settings.
*   **/consistency-check**: A utility that scans for naming convention violations and broken links between design docs and asset paths. [ .gitignore:21-23 ]()

**Sources:** [ .claude/skills/ux-design/SKILL.md ](), [ .claude/skills/ux-review/SKILL.md ](), [ .claude/docs/technical-preferences.md:13-23 ]()

---

# Page: Production and Quality Skills

# Production and Quality Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agent-memory/lead-programmer/MEMORY.md
- .claude/docs/director-gates.md
- .claude/hooks/validate-assets.sh
- .claude/skills/adopt/SKILL.md
- .claude/skills/balance-check/SKILL.md
- .claude/skills/changelog/SKILL.md
- .claude/skills/code-review/SKILL.md
- .claude/skills/content-audit/SKILL.md
- .claude/skills/create-control-manifest/SKILL.md
- .claude/skills/create-epics/SKILL.md
- .claude/skills/create-stories/SKILL.md
- .claude/skills/dev-story/SKILL.md
- .claude/skills/help/SKILL.md
- .claude/skills/milestone-review/SKILL.md
- .claude/skills/patch-notes/SKILL.md
- .claude/skills/perf-profile/SKILL.md
- .claude/skills/playtest-report/SKILL.md
- .claude/skills/retrospective/SKILL.md
- .claude/skills/scope-check/SKILL.md
- .claude/skills/sprint-plan/SKILL.md
- .claude/skills/sprint-status/SKILL.md
- .claude/skills/story-done/SKILL.md
- .claude/skills/story-readiness/SKILL.md
- docs/architecture/tr-registry.yaml

</details>



The Production and Quality Skills encompass a suite of 15 slash commands designed to manage the development lifecycle, ensure architectural integrity, and maintain high standards of code and asset quality. These tools bridge the gap between high-level project management and granular technical execution, providing automated workflows for sprint planning, story decomposition, debt tracking, and documentation.

## Sprint and Milestone Management

These skills facilitate the "Production" phase of development, enabling users to organize work into time-boxed increments and track progress against major goals.

### Implementation and Data Flow
The production workflow relies on the `production/` directory structure to persist state across sessions. When a user executes `/sprint-plan`, the system reads from `design/gdd/` and `docs/architecture/` to identify pending requirements and generates a plan in `production/sprints/` [.claude/skills/sprint-plan/SKILL.md:22-34](). 

A critical component of this workflow is the `production/sprint-status.yaml` file, which serves as the machine-readable source of truth for story status, read by `/sprint-status`, `/story-done`, and `/help` [.claude/skills/sprint-plan/SKILL.md:125-135]().

| Command | Key Function | Output Artifact |
|:---|:---|:---|
| `/sprint-plan` | Generates or updates a sprint plan and the `sprint-status.yaml` tracking file [.claude/skills/sprint-plan/SKILL.md:2-3]() | `production/sprints/sprint-[N].md` |
| `/sprint-status` | Fast situational awareness check using `sprint-status.yaml` or markdown fallback [.claude/skills/sprint-status/SKILL.md:2-3]() | Inline Status Table |
| `/milestone-review` | Comprehensive progress review including feature completeness and Go/No-Go recommendations [.claude/skills/milestone-review/SKILL.md:2-3]() | `production/milestones/[name]-review.md` |
| `/estimate` | Produces effort estimates with complexity/risk breakdown. | Inline Table / ADR Update |
| `/scope-check` | Analyzes feature creep against the original epic scope [.claude/skills/sprint-plan/SKILL.md:185-186]() | Scope Analysis Report |
| `/retrospective` | Runs a structured sprint or milestone post-mortem. | `docs/postmortems/` |

### Sprint Management Diagram
This diagram illustrates how the production skills interact with the project's file-based state and the `producer` agent gates.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        Plan["Sprint Goals"]
    end

    subgraph "Code Entity Space"
        SprintPlan["/sprint-plan"]
        SprintStatus["/sprint-status"]
        MilestoneReview["/milestone-review"]
        
        PR_SPRINT["Gate: PR-SPRINT"]
        PR_MILESTONE["Gate: PR-MILESTONE"]
        
        StatusYaml["production/sprint-status.yaml"]
        SprintsDir["production/sprints/"]
        MilestonesDir["production/milestones/"]
    end

    User --> SprintPlan
    SprintPlan --> PR_SPRINT
    PR_SPRINT -->|Approved| SprintsDir
    PR_SPRINT -->|Approved| StatusYaml
    
    SprintStatus -->|Reads| StatusYaml
    
    MilestoneReview --> PR_MILESTONE
    PR_MILESTONE -->|Writes| MilestonesDir
```
**Sources:** [.claude/skills/sprint-plan/SKILL.md:11-181](), [.claude/skills/sprint-status/SKILL.md:57-62](), [.claude/skills/milestone-review/SKILL.md:109-130](), [.claude/docs/director-gates.md:175-177]()

---

## Story Lifecycle

The system enforces a rigorous story lifecycle to ensure that implementation never begins without clear requirements and architectural guidance.

### Story Decomposition and Readiness
*   **`/create-epics`**: Translates approved GDDs into epics mapped to architectural modules [.claude/skills/create-epics/SKILL.md:2-3](). It validates ADR coverage via the `tr-registry.yaml` [.claude/skills/create-epics/SKILL.md:95-98]().
*   **`/create-stories`**: Breaks epics into focused 2-4 hour implementation tasks [.claude/skills/create-stories/SKILL.md:89-91](). It embeds `TR-ID` references and required test evidence paths [.claude/skills/create-stories/SKILL.md:145-156]().
*   **`/story-readiness`**: A read-only validator that checks if a story has all necessary components (GDD link, ADR reference, testable criteria) before work begins [.claude/skills/story-readiness/SKILL.md:2-3]().
*   **`/story-done`**: The final gate. It verifies every acceptance criterion, performs automated checks (file existence, test passes, hardcoded value detection), and updates the status to Complete [.claude/skills/story-done/SKILL.md:3-15]().

### Story Data Flow
This diagram shows the transition from Design/Architecture into implementable Stories.

```mermaid
graph TD
    subgraph "Design & Architecture"
        GDD["design/gdd/*.md"]
        ADR["docs/architecture/adr-*.md"]
        TR_Registry["docs/architecture/tr-registry.yaml"]
    end

    subgraph "Story Creation Pipeline"
        CreateEpics["/create-epics"]
        CreateStories["/create-stories"]
        QL_STORY_READY["Gate: QL-STORY-READY"]
    end

    subgraph "Implementation"
        StoryFile["production/epics/[slug]/story-NNN.md"]
        StoryReadiness["/story-readiness"]
        StoryDone["/story-done"]
    end

    GDD --> CreateEpics
    ADR --> CreateEpics
    CreateEpics --> CreateStories
    TR_Registry --> CreateStories
    CreateStories --> QL_STORY_READY
    QL_STORY_READY --> StoryFile
    StoryFile --> StoryReadiness
    StoryReadiness --> StoryDone
```
**Sources:** [.claude/skills/create-epics/SKILL.md:144-184](), [.claude/skills/create-stories/SKILL.md:44-60](), [.claude/skills/create-stories/SKILL.md:103-114](), [.claude/skills/story-readiness/SKILL.md:77-138](), [.claude/skills/story-done/SKILL.md:73-105]()

---

## Code Quality and Technical Health

These skills provide automated auditing and review mechanisms to prevent technical debt and ensure performance standards are met.

### Core Quality Utilities
*   **`/code-review`**: Performs architectural reviews of specific files or changesets, checking against rules defined in `.claude/rules/`.
*   **`/tech-debt`**: Scans the codebase for `TODO`, `FIXME`, and `HACK` markers, cross-referencing with deprecated APIs to prioritize a tracking report [.claude/skills/milestone-review/SKILL.md:30-33]().
*   **`/perf-profile`**: Analyzes performance bottlenecks using engine-specific knowledge.
*   **`/balance-check`**: Analyzes gameplay data (JSON/CSV) to flag outliers in combat or economy variables.
*   **`/content-audit`**: Audits GDD-specified content counts (enemies, levels, items) against implemented assets found via `Glob` and `Grep` [.claude/skills/content-audit/SKILL.md:3-4]().
*   **`/bug-report` & `/bug-triage`**: Formalizes defect tracking and prioritization.
*   **`/asset-audit`**: Validates asset naming and schema compliance via the `validate-assets.sh` hook.

**Sources:** [.claude/skills/content-audit/SKILL.md:57-92](), [.claude/skills/milestone-review/SKILL.md:67-72](), [.claude/hooks/validate-assets.sh:1-10]()

---

## Documentation and Onboarding Utilities

These utilities maintain the "Source of Truth" by synchronizing code and documentation.

### Architectural Controls
The `/create-control-manifest` command produces a flat, actionable rules sheet for programmers, extracted from Accepted ADRs and engine reference docs [.claude/skills/create-control-manifest/SKILL.md:12-15](). It includes `Manifest Version` timestamps used by `/story-readiness` to detect stale implementation guidance [.claude/skills/create-control-manifest/SKILL.md:158-161]().

### Brownfield Adoption
The `/adopt` skill is used when joining an existing project. It performs a **format compliance audit** on GDDs, ADRs, and stories to ensure they will work with the template's automated pipeline [.claude/skills/adopt/SKILL.md:12-21](). It produces a prioritized `docs/adoption-plan-[date].md` [.claude/skills/adopt/SKILL.md:23]().

### Standardized Reporting
*   **`/reverse-document`**: Parses source code to generate or update GDDs.
*   **`/playtest-report`**: Analyzes raw playtest notes into a structured format and routes findings to design changes, balance adjustments, or bug reports [.claude/skills/playtest-report/SKILL.md:101-107]().
*   **`/onboard`**: Generates a context-specific briefing for a new agent or contributor.
*   **`/architecture-decision`**: Implements the ADR pattern, ensuring technical choices are documented in `docs/architecture/`.

**Sources:** [.claude/skills/create-control-manifest/SKILL.md:149-165](), [.claude/skills/adopt/SKILL.md:78-160](), [.claude/skills/playtest-report/SKILL.md:25-89]()

---

# Page: QA and Testing Skills

# QA and Testing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/qa-lead.md
- .claude/agents/qa-tester.md
- .claude/docs/coding-standards.md
- .claude/docs/templates/skill-test-spec.md
- .claude/docs/templates/test-evidence.md
- .claude/docs/templates/test-plan.md
- .claude/hooks/validate-skill-change.sh
- .claude/skills/bug-triage/SKILL.md
- .claude/skills/qa-plan/SKILL.md
- .claude/skills/regression-suite/SKILL.md
- .claude/skills/skill-test/SKILL.md
- .claude/skills/smoke-check/SKILL.md
- .claude/skills/soak-test/SKILL.md
- .claude/skills/test-evidence-review/SKILL.md
- .claude/skills/test-flakiness/SKILL.md
- .claude/skills/test-helpers/SKILL.md
- .claude/skills/test-setup/SKILL.md

</details>



The QA and Testing skill suite provides a comprehensive framework for shift-left testing in game development. It bridges the gap between high-level design requirements and technical implementation by enforcing evidence-based quality gates. The system automates the generation of test plans, execution of smoke checks, and auditing of test quality, ensuring that no story is marked "Done" without verifiable proof of correctness.

## QA Architecture and Data Flow

The QA pipeline is centered around the **Story Type → Evidence** mapping. This pattern dictates that the nature of a task determines its validation requirements.

### Story Evidence Requirements
The system classifies every story into one of five types, each with a specific evidence mandate defined in the coding standards:

| Story Type | Required Evidence | Location | Gate Level |
| :--- | :--- | :--- | :--- |
| **Logic** | Automated unit test | `tests/unit/[system]/` | **BLOCKING** |
| **Integration** | Integration test or playtest | `tests/integration/[system]/` | **BLOCKING** |
| **Visual/Feel** | Screenshot + Lead Sign-off | `production/qa/evidence/` | ADVISORY |
| **UI** | Manual walkthrough or interaction test | `production/qa/evidence/` | ADVISORY |
| **Config/Data** | Smoke check pass | `production/qa/smoke-[date].md` | ADVISORY |

Sources: [.claude/docs/coding-standards.md:29-40](), [.claude/agents/qa-tester.md:177-187]()

### QA System Data Flow
The following diagram illustrates how requirements flow from Design Documents into the testing infrastructure and finally into the Release Gate.

**Diagram: QA Evidence Pipeline**
```mermaid
graph TD
    subgraph "Design Space"
        GDD["GDD (design/gdd/*.md)"]
        AC["Acceptance Criteria"]
        FORM["Formulas Section"]
    end

    subgraph "Code & Test Space"
        TEST_SETUP["/test-setup"]
        HELPERS["/test-helpers"]
        UNIT["tests/unit/"]
        INTEG["tests/integration/"]
    end

    subgraph "Verification Space"
        QA_PLAN["/qa-plan"]
        SMOKE["/smoke-check"]
        EVID_REV["/test-evidence-review"]
        TRIAGE["/bug-triage"]
    end

    GDD --> AC
    GDD --> FORM
    AC --> QA_PLAN
    FORM --> QA_PLAN
    
    QA_PLAN --> TEST_SETUP
    TEST_SETUP --> HELPERS
    HELPERS --> UNIT
    HELPERS --> INTEG
    
    UNIT --> SMOKE
    INTEG --> SMOKE
    
    SMOKE --> EVID_REV
    EVID_REV --> DONE["/story-done (Gate)"]
    TRIAGE --> DONE
```
Sources: [.claude/skills/qa-plan/SKILL.md:1-20](), [.claude/skills/smoke-check/SKILL.md:44-73](), [.claude/skills/test-evidence-review/SKILL.md:9-16]()

---

## Core QA Skills

### /qa-plan
Generates a comprehensive `production/qa/qa-plan-[sprint].md` based on the current sprint's stories. It identifies which stories require automated tests vs. manual verification and maps GDD formulas to specific test cases.
*   **Template used**: `.claude/docs/templates/test-plan.md` [1-145]()
*   **Key Logic**: Scans story files for the `Type:` field and `Acceptance Criteria` to populate the Story Coverage Summary table.

### /smoke-check
The primary gate between implementation and manual QA. It executes the automated test suite and performs a batch manual verification with the developer.
*   **Implementation**: Selects engine-specific runners (e.g., `godot --headless --script tests/gdunit4_runner.gd`) [.claude/skills/smoke-check/SKILL.md:80-110]().
*   **Verdict**: Produces a `production/qa/smoke-[date].md` report. A failed smoke check blocks QA hand-off [.claude/skills/smoke-check/SKILL.md:16-19]().

### /test-evidence-review
Performs a quality audit of existing tests. Unlike `/smoke-check` (which checks if tests *pass*), this skill checks if tests are *good*.
*   **Metrics**: Evaluates assertion density (3+ per function), edge case coverage (null/max/min), and naming conventions (`test_[scenario]_[expected]`) [.claude/skills/test-evidence-review/SKILL.md:77-118]().
*   **Verdict**: Marks stories as **ADEQUATE**, **INCOMPLETE**, or **MISSING** [.claude/skills/test-evidence-review/SKILL.md:160-167]().

### /bug-triage
Processes the bug backlog in `production/qa/bugs/` to assign items to sprints based on **Severity (S1-S4)** and **Priority (P1-P4)** [.claude/skills/bug-triage/SKILL.md:68-89](). It detects "hot spots"—systems with high bug density—to signal technical debt.

---

## Specialized Testing Skills

### /regression-suite
Maintains `tests/regression-suite.md`, a curated manifest of tests that must always pass. It maps closed bugs to specific regression tests to ensure fixed issues do not return [.claude/skills/regression-suite/SKILL.md:107-123]().

### /soak-test
Generates a protocol for extended play sessions (30m to 4h). It provides engine-specific instructions for monitoring memory leaks and performance drift, such as tracking `Static Memory` in Godot or `GC Allocated` in Unity [.claude/skills/soak-test/SKILL.md:85-109]().

### /test-flakiness
Analyzes CI logs (JUnit XML or plain text) to find non-deterministic tests.
*   **Action**: Categorizes flakiness causes (Timing, Random Seed, Order Dependency) and recommends **Quarantine** for tests with >25% failure rates [.claude/skills/test-flakiness/SKILL.md:100-134]().

### /test-helpers
Reduces boilerplate by generating project-specific assertion libraries in `tests/helpers/`.
*   **Example (Godot)**: Generates `GameAssertions` with `assert_signal_emitted` and `assert_in_range` [.claude/skills/test-helpers/SKILL.md:74-131]().
*   **Example (Unity)**: Generates `GameAssertions.cs` using NUnit's `Is.InRange` [.claude/skills/test-helpers/SKILL.md:172-212]().

---

## CCGS Framework Self-Testing

The studio includes a meta-testing framework in `CCGS Skill Testing Framework/` to validate the skills and agents themselves.

### /skill-test
Validates skill files (`SKILL.md`) for structural and behavioral compliance.
*   **Static Mode**: A linter checking for required frontmatter fields, multiple phases, and "May I write" collaborative protocol language [.claude/skills/skill-test/SKILL.md:41-99]().
*   **Spec Mode**: Evaluates the skill's logic against behavioral specs in `CCGS Skill Testing Framework/skills/`. This is a Claude-evaluated reasoning check against a defined **Fixture** state [.claude/skills/skill-test/SKILL.md:137-178]().

### /skill-improve
An iterative loop that runs `/skill-test`, diagnoses failures, and proposes edits to the skill's instructions to achieve compliance with the `quality-rubric.md`.

**Diagram: Skill Validation Logic**
```mermaid
graph LR
    subgraph "Testing Framework"
        CATALOG["catalog.yaml"]
        RUBRIC["quality-rubric.md"]
        SPECS["behavioral-specs/*.md"]
    end

    subgraph "Execution"
        CMD_TEST["/skill-test"]
        CMD_IMP["/skill-improve"]
    end

    SKILL_FILE[".claude/skills/*/SKILL.md"]

    CATALOG --> CMD_TEST
    RUBRIC --> CMD_TEST
    SPECS --> CMD_TEST
    SKILL_FILE --> CMD_TEST
    
    CMD_TEST -->|FAIL| CMD_IMP
    CMD_IMP -->|PROPOSE FIX| SKILL_FILE
```
Sources: [.claude/skills/skill-test/SKILL.md:9-23](), [.claude/hooks/validate-skill-change.sh:1-10]()

---

## QA Agent Roles

### QA Lead (`qa-lead`)
Owns the strategy and quality gates.
*   **Responsibilities**: Triage bugs, define release readiness, and ensure "Shift-Left" testing where QA reviews stories *before* implementation starts [.claude/agents/qa-lead.md:11-16]().
*   **Gatekeeper**: Blocks releases if `/smoke-check` fails or if Logic stories lack automated tests [.claude/agents/qa-lead.md:105-122]().

### QA Tester (`qa-tester`)
The implementer of the testing strategy.
*   **Responsibilities**: Scaffolds automated test files (GDScript, C#, C++), writes detailed manual test cases with Preconditions and Pass Criteria, and documents evidence [.claude/agents/qa-tester.md:9-13](), [.claude/agents/qa-tester.md:160-173]().

Sources: [.claude/agents/qa-lead.md:1-9](), [.claude/agents/qa-tester.md:1-7]()

---

# Page: Team Orchestration Skills

# Team Orchestration Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/team-audio/SKILL.md
- .claude/skills/team-combat/SKILL.md
- .claude/skills/team-level/SKILL.md
- .claude/skills/team-live-ops/SKILL.md
- .claude/skills/team-narrative/SKILL.md
- .claude/skills/team-polish/SKILL.md
- .claude/skills/team-qa/SKILL.md
- .claude/skills/team-release/SKILL.md
- .claude/skills/team-ui/SKILL.md

</details>



The **Team Orchestration Skills** are a suite of high-level multi-agent commands (`/team-*`) designed to coordinate full department pipelines. Unlike single-agent skills, these commands manage a structured production pipeline, spawning specialized subagents in parallel or sequence to handle complex features from conception to release readiness.

## The 6-Phase Orchestration Pipeline

Every `/team-*` command follows a standardized workflow to ensure consistency across different departments (Combat, UI, Narrative, etc.). This pipeline is governed by the `AskUserQuestion` tool at every phase transition to maintain human-in-the-loop control.

| Phase | Activity | Primary Tooling |
|:---|:---|:---|
| **1. Design** | Requirements gathering and GDD authoring. | `subagent_type: game-designer` or lead director. |
| **2. Architecture** | Technical breakdown and interface definition. | `subagent_type: gameplay-programmer` + `engine specialist`. |
| **3. Implementation** | Parallel execution of code, art, and audio. | Multiple Tier-3 Specialists via `Task` tool. |
| **4. Integration** | Wiring components together and exposing "tuning knobs". | Lead programmer/specialist. |
| **5. Validation** | Edge case testing and performance profiling. | `subagent_type: qa-tester`. |
| **6. Sign-off** | Final report and readiness assessment. | Orchestrator agent summary. |

**Sources:** [.claude/skills/team-combat/SKILL.md:43-83](), [.claude/skills/team-ui/SKILL.md:39-115](), [.claude/skills/team-qa/SKILL.md:31-160]()

## Departmental Skills Overview

### Combat Orchestration (`/team-combat`)
Coordinates the most complex cross-functional team to build gameplay features. It specifically manages the hand-off between designers (formulas) and programmers (implementation), ensuring AI and VFX are integrated simultaneously.

*   **Key Subagents:** `game-designer`, `gameplay-programmer`, `ai-programmer`, `technical-artist`, `sound-designer`, `qa-tester`, and `engine specialist` [[.claude/skills/team-combat/SKILL.md:19-26]()].
*   **Data Flow:** Design docs in `design/gdd/` $\rightarrow$ Architecture sketch $\rightarrow$ Parallel implementation $\rightarrow$ QA Validation [[.claude/skills/team-combat/SKILL.md:43-78]()].

### Narrative & World-Building (`/team-narrative`)
Focuses on content cohesion, ensuring that dialogue, lore, and level design do not contradict the established "canon."

*   **Key Subagents:** `narrative-director`, `writer`, `world-builder`, `art-director`, `level-designer`, and `localization-lead` [[.claude/skills/team-narrative/SKILL.md:18-24]()].
*   **Special Rules:** Dialogue must be under 120 characters and localization-ready [[.claude/skills/team-narrative/SKILL.md:50-50]()].

### User Interface (`/team-ui`)
Manages the "View-Model" separation, ensuring the UI never directly modifies game state.

*   **Key Subagents:** `ux-designer`, `ui-programmer`, `art-director`, `engine UI specialist`, and `accessibility-specialist` [[.claude/skills/team-ui/SKILL.md:15-20]()].
*   **Validation:** Specifically checks for gamepad vs. mouse/keyboard parity and accessibility (colorblind safety) [[.claude/skills/team-ui/SKILL.md:103-105]()].

### Level & Environment (`/team-level`)
Coordinates spatial layout with narrative beats and encounter balancing.

*   **Key Subagents:** `level-designer`, `narrative-director`, `world-builder`, `art-director`, `systems-designer`, `accessibility-specialist`, and `qa-tester` [[.claude/skills/team-level/SKILL.md:28-35]()].
*   **Output:** Compiles a comprehensive Level Design Document (LDD) at `design/levels/[level-name].md` [[.claude/skills/team-level/SKILL.md:123-123]()].

### QA Orchestration (`/team-qa`)
Coordinates a full testing cycle, including strategy, automated requirements, and manual execution.

*   **Key Subagents:** `qa-lead` (strategy/planning) and `qa-tester` (execution/bugs) [[.claude/skills/team-qa/SKILL.md:17-21]()].
*   **Smoke Check Gate:** QA cannot proceed past Phase 2 (Strategy) if the smoke check returns a **FAIL** verdict [[.claude/skills/team-qa/SKILL.md:64-64]()].

## Implementation and Data Flow

The orchestration logic relies on the `Task` tool to spawn subagents with specific "personalities" (Tier 2/3 agents).

### Orchestration Logic Diagram
This diagram shows how a slash command bridges the "Natural Language" request to specific "Code Entities" (subagents and file paths).

**Orchestration Logic: Natural Language to Code Entity Space**
```mermaid
graph TD
    User["User: '/team-combat melee-parry'"] --> Orchestrator["SKILL.md (Orchestrator)"]
    
    subgraph "Phase 1: Design"
        Orchestrator --> GD["subagent_type: game-designer"]
        GD --> GDD_File["design/gdd/melee-parry.md"]
    end
    
    subgraph "Phase 2: Architecture"
        GDD_File --> GP_Arch["subagent_type: gameplay-programmer"]
        GP_Arch --> ES["subagent_type: engine-specialist"]
        ES --> Arch_Plan["Architecture Notes (Memory)"]
    end
    
    subgraph "Phase 3: Parallel Implementation"
        Arch_Plan --> GP_Code["subagent_type: gameplay-programmer"]
        Arch_Plan --> AI_Code["subagent_type: ai-programmer"]
        Arch_Plan --> TA_VFX["subagent_type: technical-artist"]
        
        GP_Code --> Code_Entities["src/combat/ParrySystem.gd"]
        AI_Code --> AI_Entities["src/ai/EnemyReaction.bt"]
        TA_VFX --> Shader_Entities["assets/shaders/parry_spark.gdshader"]
    end
    
    subgraph "Phase 5: Validation"
        Code_Entities --> QA["subagent_type: qa-tester"]
        AI_Entities --> QA
        QA --> Bug_Report["production/qa/bugs/BUG-001-parry-timing.md"]
    end
```
**Sources:** [.claude/skills/team-combat/SKILL.md:28-72](), [.claude/skills/team-level/SKILL.md:39-120]()

## Technical Hardening and Release

The `/team-polish`, `/team-release`, and `/team-live-ops` skills focus on optimization, deployment stability, and post-launch operations.

### The Polish Pipeline (`/team-polish`)
1.  **Assessment:** Runs `/perf-profile` to find bottlenecks [[.claude/skills/team-polish/SKILL.md:41-42]()].
2.  **Optimization:** Fixes draw calls and memory leaks [[.claude/skills/team-polish/SKILL.md:51-52]()].
3.  **Juice:** Adds "visual juice" (screen shake, camera effects) via `technical-artist` [[.claude/skills/team-polish/SKILL.md:65-65]()].
4.  **Soak Testing:** `qa-tester` runs the feature for extended periods to detect degradation [[.claude/skills/team-polish/SKILL.md:80-80]()].

### The Release Pipeline (`/team-release`)
This command coordinates the `producer` and `release-manager` to move the project from a development state to a production-ready artifact.

**Release Pipeline Data Flow**
```mermaid
sequenceDiagram
    participant P as subagent_type: producer
    participant RM as subagent_type: release-manager
    participant QA as subagent_type: qa-lead
    participant DO as subagent_type: devops-engineer

    P->>RM: Authorize Release (Phase 1)
    RM->>RM: Cut Release Branch (Phase 2)
    RM->>RM: Run /release-checklist
    par Quality Gate (Phase 3)
        QA->>QA: Execute Regression Suite
        DO->>DO: Build Release Artifacts
    end
    P->>P: Go/No-Go Decision (Phase 5)
    Note over RM,DO: If GO:
    RM->>RM: Tag Version & Run /changelog
    DO->>DO: Deploy to Production (Phase 6)
```
**Sources:** [.claude/skills/team-release/SKILL.md:20-104]()

### Live-Ops Orchestration (`/team-live-ops`)
Coordinates seasonal content planning with an emphasis on economy health and ethics.

*   **Key Subagents:** `live-ops-designer`, `economy-designer`, `analytics-engineer`, `community-manager`, `narrative-director`, and `writer` [[.claude/skills/team-live-ops/SKILL.md:19-25]()].
*   **Ethics Review:** The orchestrator checks the economy design against `design/live-ops/ethics-policy.md`. If a violation is found, the **COMPLETE** verdict is blocked [[.claude/skills/team-live-ops/SKILL.md:101-106]()].

## Summary of Team Orchestration Commands

| Command | Primary Lead | Focus Area |
|:---|:---|:---|
| `/team-combat` | `game-designer` | Combat mechanics, AI, and VFX. |
| `/team-narrative` | `narrative-director` | Lore, dialogue, and story integration. |
| `/team-ui` | `ux-designer` | Interface, accessibility, and data-binding. |
| `/team-audio` | `audio-director` | Sound bible, SFX, and adaptive music. |
| `/team-level` | `level-designer` | Layout, pacing, and encounter placement. |
| `/team-polish` | `performance-analyst` | Optimization, bug fixing, and "juice". |
| `/team-release` | `producer` | Versioning, regression, and deployment. |
| `/team-qa` | `qa-lead` | Strategy, test plans, and manual execution. |
| `/team-live-ops` | `live-ops-designer` | Seasons, events, and economy balance. |

**Sources:** [.claude/skills/team-audio/SKILL.md:2-3](), [.claude/skills/team-combat/SKILL.md:2-3](), [.claude/skills/team-level/SKILL.md:2-3](), [.claude/skills/team-narrative/SKILL.md:2-3](), [.claude/skills/team-polish/SKILL.md:2-3](), [.claude/skills/team-release/SKILL.md:2-3](), [.claude/skills/team-ui/SKILL.md:2-3](), [.claude/skills/team-qa/SKILL.md:2-3](), [.claude/skills/team-live-ops/SKILL.md:2-3]()

---

# Page: Release and Live-Ops Skills

# Release and Live-Ops Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/changelog/SKILL.md
- .claude/skills/dev-story/SKILL.md
- .claude/skills/hotfix/SKILL.md
- .claude/skills/localize/SKILL.md
- .claude/skills/patch-notes/SKILL.md
- .claude/skills/playtest-report/SKILL.md
- .claude/skills/sprint-plan/SKILL.md
- .claude/skills/story-done/SKILL.md

</details>



The Release and Live-Ops skills facilitate the transition from a development environment to a production-ready build and manage the ongoing health of the game post-launch. These skills coordinate cross-departmental validation, automate the generation of release artifacts, and provide specialized workflows for emergency maintenance and long-term player engagement.

## Release Pipeline Overview

The release process is governed by a series of slash commands that move the project through final validation, documentation, and deployment. This pipeline ensures that no build reaches players without meeting the quality bars set during the design and production phases.

### Release and Launch Commands

| Command | Function | Key Output |
|:---|:---|:---|
| `/release-checklist` | Generates a build-specific validation list | `production/releases/REL-[version]-checklist.md` |
| `/launch-checklist` | Executes a global Go/No-Go across all departments | `production/releases/LAUNCH-READY.md` |
| `/changelog` | Aggregates technical changes from git history | `docs/CHANGELOG.md` |
| `/patch-notes` | Transforms technical changes into player-facing text | `docs/patch-notes/[version].md` |
| `/playtest-report` | Analyzes feedback into structured findings | `production/qa/playtests/playtest-[date].md` |
| `/team-release` | Orchestrates the Release Team agents | Multi-agent coordination log |

**Sources:** [.claude/skills/changelog/SKILL.md:148-160](), [.claude/skills/patch-notes/SKILL.md:173-177](), [.claude/skills/playtest-report/SKILL.md:134-138]()

### Release Data Flow

The following diagram illustrates how the release skills interact with the project's data entities to produce release artifacts.

**Release Artifact Generation Flow**
```mermaid
graph TD
    subgraph "Git_History"
        [Commits] --> [Git_Logs]
    end

    subgraph "Command_Execution"
        direction TB
        C1["/changelog"]
        C2["/patch-notes"]
        C3["/release-checklist"]
    end

    subgraph "Templates"
        T1[".claude/docs/templates/changelog-template.md"]
        T2[".claude/docs/templates/release-notes.md"]
        T3[".claude/docs/templates/release-checklist-template.md"]
    end

    [Git_Logs] --> C1
    T1 --> C1
    C1 --> R1["docs/CHANGELOG.md"]

    R1 --> C2
    T2 --> C2
    C2 --> R2["docs/patch-notes/vX.X.md"]

    T3 --> C3
    C3 --> R3["production/releases/REL-vX.X-checklist.md"]
```
**Sources:** [.claude/skills/changelog/SKILL.md:148-160](), [.claude/skills/patch-notes/SKILL.md:173-177](), [.claude/skills/playtest-report/SKILL.md:134-138]()

---

## The Release Team (/team-release)

The `/team-release` command invokes a specialized sub-tier of agents to handle the complexities of a production launch. This team follows the standard 6-phase pipeline (Design → Architecture → Implementation → Integration → Validation → Sign-off) but focuses on deployment stability rather than feature creation.

### Release Team Roster
*   **release-manager**: Oversees the schedule and final Go/No-Go decision.
*   **qa-lead**: Validates that all test suites pass and regression risks are mitigated.
*   **devops-engineer**: Manages the build pipeline, CI/CD integration, and platform exports.
*   **producer**: Ensures all legal, store-front, and marketing requirements are met.

---

## Live-Ops and Maintenance

Post-launch operations are handled through a combination of emergency workflows and long-term strategy management.

### Hotfix Workflow (`/hotfix`)
The `/hotfix` command initiates an emergency fix workflow that bypasses the standard sprint process while maintaining a strict audit trail.
1.  **Severity Assessment**: Categorizes issues as S1 (Critical) or S2 (Major) [.claude/skills/hotfix/SKILL.md:13-17]().
2.  **Branching**: Creates a dedicated `hotfix/[short-name]` branch [.claude/skills/hotfix/SKILL.md:61-65]().
3.  **Parallel Approval**: Spawns `lead-programmer`, `qa-tester`, and `producer` for sign-off [.claude/skills/hotfix/SKILL.md:79-87]().
4.  **QA Re-Entry**: Spawns `qa-lead` to determine if a full `/smoke-check` or targeted `/team-qa` is required [.claude/skills/hotfix/SKILL.md:91-105]().

### Localization (`/localize`)
The `/localize` command, driven by the `localization-lead` agent, manages the full translation and cultural adaptation pipeline [.claude/skills/localize/SKILL.md:1-6]().
*   **Scan**: Finds hardcoded strings and anti-patterns like positional placeholders (`%s`) [.claude/skills/localize/SKILL.md:34-52]().
*   **Extract**: Generates translation-ready tables in `assets/data/strings/` [.claude/skills/localize/SKILL.md:56-73]().
*   **Validate**: Checks for placeholder mismatches and length violations [.claude/skills/localize/SKILL.md:77-89]().
*   **Cultural Review**: Flags sensitive symbols, colors, or idioms [.claude/skills/localize/SKILL.md:24]().

**Sources:** [.claude/skills/hotfix/SKILL.md:11-105](), [.claude/skills/localize/SKILL.md:10-28]()

---

## Validation and Playtesting

Before a release is finalized, the system uses `/playtest-report` to ingest feedback and `/story-done` to ensure all implementation matches the design intent.

### Playtest Analysis
The `/playtest-report` skill categorizes findings into four actionable buckets [.claude/skills/playtest-report/SKILL.md:101-107]():
*   **Design changes needed**: Fun issues or broken mechanics (routes to `/propagate-design-change`).
*   **Balance adjustments**: Numerical spikes (routes to `/balance-check`).
*   **Bug reports**: Technical defects (routes to `/bug-report`).
*   **Polish items**: Friction or feel issues.

### Implementation Sign-off
The `/story-done` skill acts as the final gate for individual features, verifying:
*   **Acceptance Criteria**: Automatic (file checks, test passes) and manual (user questions) [.claude/skills/story-done/SKILL.md:73-105]().
*   **Test Traceability**: Maps every criterion to a specific test file (Unit, Integration, or Manual) [.claude/skills/story-done/SKILL.md:106-143]().
*   **Evidence Requirements**: Logic stories **must** have passing unit tests in `tests/unit/` [.claude/skills/story-done/SKILL.md:144-160]().

**Sources:** [.claude/skills/playtest-report/SKILL.md:99-114](), [.claude/skills/story-done/SKILL.md:11-160]()

### Live-Ops Implementation Mapping

The following diagram bridges the high-level responsibilities of the Live-Ops and Release agents to the specific technical implementation files they manage.

**Live-Ops and Release System Mapping**
```mermaid
graph LR
    subgraph "Agents"
        A1["localization-lead"]
        A2["community-manager"]
        A3["qa-lead"]
    end

    subgraph "Operations_Logic"
        direction TB
        L1["String Extraction"]
        L2["Patch Translation"]
        L3["Hotfix Validation"]
    end

    subgraph "Code_and_Data_Entities"
        D1["assets/data/strings/strings-en.json"]
        D2["docs/patch-notes/"]
        D3["production/hotfixes/"]
        D4["production/qa/playtests/"]
    end

    subgraph "Validation_Commands"
        V1["/localize validate"]
        V2["/patch-notes --style full"]
        V3["/smoke-check"]
    end

    A1 --> L1
    A2 --> L2
    A3 --> L3

    L1 --> D1
    L2 --> D2
    L3 --> D3

    D1 --> V1
    D2 --> V2
    D3 --> V3
    D4 --> A3
```
**Sources:** [.claude/skills/localize/SKILL.md:77-89](), [.claude/skills/patch-notes/SKILL.md:146-153](), [.claude/skills/hotfix/SKILL.md:91-105](), [.claude/skills/playtest-report/SKILL.md:134-138]()

---

# Page: Automation Hooks

# Automation Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/hooks-reference.md
- .claude/hooks/notify.sh
- .claude/settings.json
- design/CLAUDE.md
- docs/CLAUDE.md
- src/.gitkeep
- src/CLAUDE.md

</details>



Automation hooks are the event-driven backbone of the Claude Code Game Studios template. Configured within `.claude/settings.json`, these 12 lifecycle hooks intercept specific system events to enforce project standards, maintain session state, and provide proactive guidance without manual user intervention [.claude/settings.json:34-158]().

By wiring bash scripts to events like `SessionStart`, `PreToolUse`, `SubagentStart`, and `PreCompact`, the system ensures that the agent remains context-aware and compliant with the studio's technical requirements throughout the development lifecycle [.claude/docs/hooks-reference.md:1-18]().

### Hook Architecture Overview

The automation system uses a trigger-matcher-action model defined in the project settings [.claude/settings.json:34-158](). When an event occurs, the system checks for a corresponding `matcher` (such as a specific tool name like `Bash` or `Write`) and executes the associated bash command [.claude/settings.json:54-58]().

#### Event-to-Code Mapping
The following diagram bridges the high-level system events to the specific shell scripts and configuration blocks in the codebase.

**System Event Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Session Begins"]
        Tool["Agent uses Tool"]
        Compact["Context Full"]
        End["Session Ends"]
        SubStart["Spawn Subagent"]
        Notify["System Alert"]
    end

    subgraph "Code Entity Space (settings.json)"
        SS[".hooks.SessionStart"]
        PTU[".hooks.PreToolUse"]
        POST[".hooks.PostToolUse"]
        PC[".hooks.PreCompact"]
        POC[".hooks.PostCompact"]
        STOP[".hooks.Stop"]
        SUB[".hooks.SubagentStart"]
        SUBS[".hooks.SubagentStop"]
        NOTI[".hooks.Notification"]
    end

    subgraph "Automation Scripts (.claude/hooks/)"
        H1["session-start.sh"]
        H2["detect-gaps.sh"]
        H3["validate-commit.sh"]
        H4["validate-push.sh"]
        H5["validate-assets.sh"]
        H6["pre-compact.sh"]
        H7["session-stop.sh"]
        H8["log-agent.sh"]
        H9["validate-skill-change.sh"]
        H10["notify.sh"]
        H11["post-compact.sh"]
        H12["log-agent-stop.sh"]
    end

    Start --> SS
    SS --> H1
    SS --> H2
    
    Tool --> PTU
    PTU -- "Matcher: Bash" --> H3
    PTU -- "Matcher: Bash" --> H4
    
    Tool --> POST
    POST -- "Matcher: Write|Edit" --> H5
    POST -- "Matcher: Write|Edit" --> H9
    
    Compact --> PC
    PC --> H6
    
    POC_Event["After Compact"] --> POC
    POC --> H11
    
    End --> STOP
    STOP --> H7
    
    SubStart --> SUB
    SUB --> H8
    
    SubStop_Event["Subagent Done"] --> SUBS
    SUBS --> H12

    Notify --> NOTI
    NOTI --> H10
```
**Sources:** [.claude/settings.json:34-158](), [.claude/docs/hooks-reference.md:5-18]()

---

### Session Lifecycle Hooks
Session hooks manage the "memory" and "health" of the project as the agent enters and exits the workspace. They are responsible for loading the current sprint context, recovering state from previous sessions, and ensuring the project hasn't diverged from its documentation [.claude/docs/hooks-reference.md:10-15]().

Key components include:
*   **Context Recovery:** `session-start.sh` loads active milestones and git activity [.claude/docs/hooks-reference.md:10]().
*   **Integrity Checks:** `detect-gaps.sh` identifies if code exists without corresponding design docs [.claude/docs/hooks-reference.md:11]().
*   **Persistence:** `pre-compact.sh` dumps session state (active.md) into conversation before compaction so it survives summarization [.claude/docs/hooks-reference.md:12]().
*   **Audit Trail:** `log-agent.sh` and `log-agent-stop.sh` track subagent invocation for multi-agent coordination [.claude/docs/hooks-reference.md:16-17]().

For details on state recovery, context preservation, and teardown, see [Session Lifecycle Hooks](#4.1).

**Sources:** [.claude/settings.json:35-51](), [.claude/settings.json:98-157](), [.claude/docs/hooks-reference.md:10-17]()

---

### Validation Hooks
Validation hooks act as automated "gatekeepers" that intercept tool usage to prevent common errors and enforce studio standards. These hooks use matchers to trigger only when the agent attempts specific actions, such as writing to a file or executing a git command [.claude/settings.json:52-85]().

#### Validation Pipeline Logic
```mermaid
flowchart LR
    subgraph "Pre-Execution Gate (Bash Matcher)"
        A["Agent: git commit"] --> B{"validate-commit.sh"}
        B -- "Pass" --> C["Execute Tool"]
        B -- "Fail" --> D["Block & Report Error"]
    end

    subgraph "Post-Execution Audit (Write/Edit Matcher)"
        E["Agent: Edit Skill"] --> F["Execute Tool"]
        F --> G{"validate-skill-change.sh"}
        G -- "Advice" --> H["Suggest /skill-test"]
    end
```

Key validations include:
*   **Commit Standards:** `validate-commit.sh` checks for hardcoded values, JSON validity, and TODO formats [.claude/docs/hooks-reference.md:7]().
*   **Branch Protection:** `validate-push.sh` warns on pushes to protected branches like `main` or `develop` [.claude/docs/hooks-reference.md:8]().
*   **Asset Integrity:** `validate-assets.sh` checks naming conventions and JSON schemas for files in `assets/` [.claude/docs/hooks-reference.md:9]().
*   **Skill Compliance:** `validate-skill-change.sh` monitors edits to `.claude/skills/` to ensure structural integrity [.claude/docs/hooks-reference.md:18]().

For details on the interception model and the permissions allow/deny list, see [Validation Hooks](#4.2).

**Sources:** [.claude/settings.json:52-85](), [.claude/docs/hooks-reference.md:7-9](), [.claude/docs/hooks-reference.md:18]()

---

### Hook Configuration Summary

| Hook Script | Triggering Event | Matcher | Purpose |
| :--- | :--- | :--- | :--- |
| `session-start.sh` | `SessionStart` | N/A | Sprint Context & State Recovery |
| `detect-gaps.sh` | `SessionStart` | N/A | Project Stage & Doc Gap Analysis |
| `validate-commit.sh`| `PreToolUse` | `Bash` | Commit Content & JSON Validation |
| `validate-push.sh` | `PreToolUse` | `Bash` | Protected Branch Gating |
| `validate-assets.sh`| `PostToolUse` | `Write\|Edit`| Asset Naming & Schema Audit |
| `validate-skill-change.sh`| `PostToolUse` | `Write\|Edit`| Skill Integrity Warning |
| `notify.sh` | `Notification` | N/A | Windows Toast Notifications |
| `pre-compact.sh` | `PreCompact` | N/A | Context preservation for `active.md` |
| `post-compact.sh` | `PostCompact` | N/A | State restoration reminder |
| `session-stop.sh` | `Stop` | N/A | Log updates & Accomplishment summary |
| `log-agent.sh` | `SubagentStart`| N/A | Subagent invocation audit trail |
| `log-agent-stop.sh` | `SubagentStop` | N/A | Subagent completion logging |

**Sources:** [.claude/settings.json:34-158](), [.claude/docs/hooks-reference.md:5-18](), [.claude/hooks/notify.sh:1-36]()

---

# Page: Session Lifecycle Hooks

# Session Lifecycle Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/coordination-rules.md
- .claude/hooks/detect-gaps.sh
- .claude/hooks/log-agent-stop.sh
- .claude/hooks/post-compact.sh
- .claude/hooks/pre-compact.sh
- .claude/hooks/session-start.sh
- .claude/hooks/session-stop.sh
- .claude/skills/onboard/SKILL.md
- CLAUDE.md

</details>



Session lifecycle hooks are event-driven scripts triggered by the Claude Code environment to manage project context, ensure data integrity, and provide an audit trail of agent activities. These hooks bridge the gap between ephemeral LLM sessions and the persistent file-based state of a game development project.

## Overview of Hook Execution

The system utilizes seven primary hooks to manage the lifecycle of a session, from initial startup to context compaction and final teardown. These scripts are located in `.claude/hooks/` and are typically wired into the environment via `.claude/settings.json`.

### Lifecycle Sequence Diagram

The following diagram illustrates the execution flow of hooks during a standard development session.

**Session Lifecycle Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant C as Claude Environment
    participant H as Hooks (.claude/hooks/)
    participant FS as File System

    U->>C: Launch Session
    C->>H: Execute session-start.sh
    H->>FS: Read active.md & git log
    H-->>C: Output Context Summary
    C->>H: Execute detect-gaps.sh
    H->>FS: Scan src/ and design/
    H-->>C: Report Documentation Gaps
    
    Note over C,FS: Active Development Phase
    
    C->>H: Execute log-agent.sh (SubagentStart)
    H->>FS: Append to agent-audit.log
    
    Note over C,FS: Context Window Full
    
    C->>H: Execute pre-compact.sh
    H->>FS: Read active.md & git status
    H-->>C: Inject State into Context
    C->>C: Perform Compaction (Summarization)
    C->>H: Execute post-compact.sh
    H-->>C: Reminder to read active.md
    
    U->>C: Exit Session
    C->>H: Execute log-agent-stop.sh (SubagentStop)
    H->>FS: Append completion to agent-audit.log
    C->>H: Execute session-stop.sh
    H->>FS: Archive active.md to session-log.md
```
Sources: [.claude/hooks/session-start.sh:1-76](), [.claude/hooks/detect-gaps.sh:1-155](), [.claude/hooks/pre-compact.sh:1-83](), [.claude/hooks/post-compact.sh:1-20](), [.claude/hooks/session-stop.sh:1-44](), [.claude/hooks/log-agent-stop.sh:1-26]()

---

## Session Initialization

When a session begins, two scripts run to orient the agent within the project's current state.

### session-start.sh
This script is responsible for "hydrating" the agent's context with the most relevant project metadata. It performs the following checks:
*   **Git Context:** Identifies the current branch and retrieves the last 5 commits [[.claude/hooks/session-start.sh:10-20]]().
*   **Production State:** Locates the most recent sprint file in `production/sprints/` and the latest milestone in `production/milestones/` [[.claude/hooks/session-start.sh:23-33]]().
*   **Project Health:** Counts open bugs (files matching `BUG-*.md`) and scans `src/` for `TODO` or `FIXME` markers [[.claude/hooks/session-start.sh:36-55]]().
*   **State Recovery:** If `production/session-state/active.md` exists, it displays the first 20 lines to help the agent resume the previous task [[.claude/hooks/session-start.sh:58-72]]().

### detect-gaps.sh
This hook performs a structural analysis of the repository to identify "integrity gaps" where implementation has outpaced documentation. It triggers specific warnings if:
*   **Fresh Project:** No engine is configured in `.claude/docs/technical-preferences.md` and no GDD exists (suggests running `/start`) [[.claude/hooks/detect-gaps.sh:13-44]]().
*   **Documentation Lag:** There are >50 source files but <5 design documents [[.claude/hooks/detect-gaps.sh:64-68]]().
*   **Undocumented Prototypes:** Directories exist in `prototypes/` without a `README.md` or `CONCEPT.md` [[.claude/hooks/detect-gaps.sh:71-95]]().
*   **Missing Architecture:** Core engine files exist in `src/core/` but the `docs/architecture/` directory is missing or lacks Architecture Decision Records (ADRs) [[.claude/hooks/detect-gaps.sh:98-111]]().
*   **Orphaned Gameplay:** A gameplay system in `src/gameplay/` has >5 files but no corresponding design doc in `design/gdd/` [[.claude/hooks/detect-gaps.sh:114-139]]().

Sources: [.claude/hooks/session-start.sh:1-76](), [.claude/hooks/detect-gaps.sh:1-155]()

---

## Context Management Hooks

These hooks manage the agent's memory during long sessions where the context window might be exceeded.

### pre-compact.sh
When the LLM context window reaches its limit, Claude performs "compaction" (summarizing the conversation). `pre-compact.sh` ensures critical data is explicitly re-injected into the context so it survives the summary [[.claude/hooks/pre-compact.sh:2-4]]().
*   **Active State:** Dumps the content of `production/session-state/active.md` (up to 100 lines) [[.claude/hooks/pre-compact.sh:10-25]]().
*   **Working Tree:** Lists all unstaged, staged, and untracked files via `git status` equivalents [[.claude/hooks/pre-compact.sh:28-50]]().
*   **WIP Markers:** Scans `design/gdd/` for strings like `TODO`, `WIP`, or `[TBD]` to remind the agent of unfinished documentation sections [[.claude/hooks/pre-compact.sh:53-68]]().

### post-compact.sh
Fires immediately after conversation compaction to remind Claude to restore session state from the file-backed checkpoint [[.claude/hooks/post-compact.sh:1-3]]().
*   **Verification:** Checks if `production/session-state/active.md` exists and reports its size [[.claude/hooks/post-compact.sh:9-13]]().
*   **Instruction:** Explicitly tells the agent: "IMPORTANT: Read this file now to restore your working context" [[.claude/hooks/post-compact.sh:12]]().

Sources: [.claude/hooks/pre-compact.sh:1-83](), [.claude/hooks/post-compact.sh:1-20]()

---

## Subagent Audit Hooks

These hooks track the lifecycle of subagents spawned via the `Task` tool.

### log-agent.sh
Triggered on the `SubagentStart` event, this script maintains an audit trail of which specialized agents are invoked [[.claude/hooks/log-agent.sh:2-6]]().
*   **Data Flow:** It parses the JSON input from the environment to extract `agent_name` using `jq` or `grep` [[.claude/hooks/log-agent.sh:8-16]]().
*   **Persistence:** Logs the timestamp and agent name to `production/session-logs/agent-audit.log` [[.claude/hooks/log-agent.sh:18-23]]().

### log-agent-stop.sh
Triggered on the `SubagentStop` event, it records when an agent completes its task [[.claude/hooks/log-agent-stop.sh:2-3]]().
*   **Function:** Similar to the start hook, it extracts the `agent_name` and appends a "completed" entry to the `agent-audit.log` [[.claude/hooks/log-agent-stop.sh:8-23]]().

Sources: [.claude/hooks/log-agent.sh:1-26](), [.claude/hooks/log-agent-stop.sh:1-26]()

---

## Session Termination

### session-stop.sh
When a user terminates the session, this hook performs cleanup and generates a summary for the project history.
*   **State Archiving:** It appends the current `active.md` state to `production/session-logs/session-log.md`. Crucially, it does **not** delete `active.md` to allow multi-session recovery [[.claude/hooks/session-stop.sh:14-25]]().
*   **Activity Logging:** Records all git commits made in the last 8 hours and any remaining uncommitted changes to the permanent session log [[.claude/hooks/session-stop.sh:27-41]]().

Sources: [.claude/hooks/session-stop.sh:1-44]()

---

## Implementation Details

### Data Flow: State Recovery and Archiving
The following diagram maps the movement of session state between the "Natural Language Space" (Claude's context) and the "Code Entity Space" (files and scripts).

**State Persistence Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Claude Context)"
        C_START["Initial Prompt Context"]
        C_ACTIVE["Active Conversation"]
        C_COMPACT["Post-Compaction Summary"]
    end

    subgraph "Code Entity Space (File System)"
        S_START[".claude/hooks/session-start.sh"]
        S_PRE[".claude/hooks/pre-compact.sh"]
        S_POST[".claude/hooks/post-compact.sh"]
        S_STOP[".claude/hooks/session-stop.sh"]
        
        FILE_ACTIVE["production/session-state/active.md"]
        FILE_LOG["production/session-logs/session-log.md"]
    end

    S_START -- "reads" --> FILE_ACTIVE
    S_START -- "outputs to" --> C_START
    
    C_ACTIVE -- "Agent writes to" --> FILE_ACTIVE
    
    S_PRE -- "reads" --> FILE_ACTIVE
    S_PRE -- "injects into" --> C_ACTIVE
    C_ACTIVE -- "summarized into" --> C_COMPACT
    
    S_POST -- "instructs to read" --> FILE_ACTIVE
    S_POST -- "outputs to" --> C_ACTIVE
    
    S_STOP -- "archives" --> FILE_ACTIVE
    FILE_ACTIVE -- "appends to" --> FILE_LOG
```
Sources: [.claude/hooks/session-start.sh:58-72](), [.claude/hooks/pre-compact.sh:10-25](), [.claude/hooks/post-compact.sh:9-13](), [.claude/hooks/session-stop.sh:14-25]()

### Hook Configuration
Hooks are configured in the environment settings. While the logic resides in the `.sh` files, their execution is governed by event triggers.

| Hook Script | Event Trigger | Primary Code Entity Influenced |
| :--- | :--- | :--- |
| `session-start.sh` | `SessionStart` | `production/session-state/active.md` |
| `detect-gaps.sh` | `SessionStart` | `design/gdd/`, `src/` |
| `log-agent.sh` | `SubagentStart` | `production/session-logs/agent-audit.log` |
| `log-agent-stop.sh` | `SubagentStop` | `production/session-logs/agent-audit.log` |
| `pre-compact.sh` | `PreCompact` | Claude Context Window |
| `post-compact.sh` | `PostCompact` | Claude Context Window |
| `session-stop.sh` | `SessionStop` | `production/session-logs/session-log.md` |

Sources: [.claude/hooks/session-start.sh:3](), [.claude/hooks/detect-gaps.sh:3](), [.claude/hooks/log-agent.sh:2](), [.claude/hooks/log-agent-stop.sh:2](), [.claude/hooks/pre-compact.sh:2](), [.claude/hooks/post-compact.sh:2](), [.claude/hooks/session-stop.sh:2]()

---

# Page: Validation Hooks

# Validation Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/context-management.md
- .claude/docs/hooks-reference/post-merge-asset-validation.md
- .claude/docs/hooks-reference/pre-commit-code-quality.md
- .claude/docs/hooks-reference/pre-commit-design-check.md
- .claude/docs/templates/game-concept.md
- .claude/docs/templates/skill-test-spec.md
- .claude/docs/templates/systems-index.md
- .claude/hooks/log-agent.sh
- .claude/hooks/validate-assets.sh
- .claude/hooks/validate-commit.sh
- .claude/hooks/validate-push.sh
- .claude/hooks/validate-skill-change.sh
- .claude/skills/balance-check/SKILL.md
- .claude/skills/code-review/SKILL.md
- .claude/skills/perf-profile/SKILL.md

</details>



The validation pipeline in Claude Code Game Studios ensures that all contributions—whether code, design documentation, or game assets—adhere to project standards before they are committed or pushed. This system leverages the Claude Code hook architecture to intercept tool usage, providing a layer of automated quality control that prevents common errors like invalid JSON, missing design sections, or hardcoded gameplay values.

## Hook Interception Model

The system utilizes two primary interception points defined in `.claude/settings.json`: `PreToolUse` and `PostToolUse`.

*   **PreToolUse**: Intercepts a tool call *before* execution. If the hook exits with code `2`, the tool execution is blocked, and the hook's `stderr` is shown to the agent [ .claude/hooks/validate-commit.sh:4-7 ]().
*   **PostToolUse**: Executes *after* a tool successfully completes. This is used for non-blocking audits and immediate feedback after file modifications [ .claude/hooks/validate-assets.sh:4-7 ]().

### Data Flow: Tool Interception

The following diagram illustrates how Claude Code interacts with the validation scripts when an agent attempts to use a tool like `Bash` or `Write`.

**Validation Hook Execution Flow**
```mermaid
graph TD
    subgraph "Claude_Code_Environment"
        AGENT["Agent Tool Call"]
        SETTINGS[".claude/settings.json"]
    end

    subgraph "PreToolUse_Pipeline"
        PRE_HOOKS{"PreToolUse Matcher?"}
        VAL_COMMIT["validate-commit.sh"]
        VAL_PUSH["validate-push.sh"]
    end

    subgraph "Execution"
        TOOL_EXEC["Tool Execution (Bash/Write/Edit)"]
    end

    subgraph "PostToolUse_Pipeline"
        POST_HOOKS{"PostToolUse Matcher?"}
        VAL_ASSETS["validate-assets.sh"]
        VAL_SKILL["validate-skill-change.sh"]
    end

    AGENT --> SETTINGS
    SETTINGS --> PRE_HOOKS
    PRE_HOOKS -- "Bash (git commit)" --> VAL_COMMIT
    PRE_HOOKS -- "Bash (git push)" --> VAL_PUSH
    
    VAL_COMMIT -- "Exit 0 (Allow)" --> TOOL_EXEC
    VAL_COMMIT -- "Exit 2 (Block)" --> AGENT
    VAL_PUSH -- "Exit 0 (Allow)" --> TOOL_EXEC
    
    TOOL_EXEC --> POST_HOOKS
    POST_HOOKS -- "Write/Edit (assets/*)" --> VAL_ASSETS
    POST_HOOKS -- "Write/Edit (.claude/skills/*)" --> VAL_SKILL
    VAL_ASSETS --> AGENT
    VAL_SKILL --> AGENT
```
**Sources:** [ .claude/hooks/validate-commit.sh:1-21 ](), [ .claude/hooks/validate-assets.sh:1-24 ](), [ .claude/hooks/validate-skill-change.sh:1-26 ]()

---

## Commit Validation (`validate-commit.sh`)

The `validate-commit.sh` script is a `PreToolUse` hook triggered when the agent executes a `git commit` command [ .claude/hooks/validate-commit.sh:18-21 ](). It inspects staged files to enforce multi-disciplinary standards.

### Validation Checks
| Category | Check Description | Logic / Pattern |
| :--- | :--- | :--- |
| **Design** | Ensures GDD files contain required sections. | Checks `design/gdd/*.md` for "Overview", "Player Fantasy", "Formulas", etc. [ .claude/hooks/validate-commit.sh:31-43 ]() |
| **Data** | Blocks invalid JSON files. | Uses `python -m json.tool` on `assets/data/*.json`. **Blocking (Exit 2)**. [ .claude/hooks/validate-commit.sh:45-69 ]() |
| **Gameplay** | Detects hardcoded values in code. | Greps `src/gameplay/` for `damage`, `health`, `speed` followed by numeric literals. [ .claude/hooks/validate-commit.sh:71-82 ]() |
| **Style** | Enforces TODO ownership. | Ensures `TODO`, `FIXME`, or `HACK` in `src/` follow the `TODO(name)` format. [ .claude/hooks/validate-commit.sh:84-94 ]() |

**Sources:** [ .claude/hooks/validate-commit.sh:1-101 ]()

---

## Asset Validation (`validate-assets.sh`)

Triggered as a `PostToolUse` hook for `Write` and `Edit` tools, this script provides immediate feedback when an agent creates or modifies files within the `assets/` directory [ .claude/hooks/validate-assets.sh:2-24 ]().

### Asset Standards
*   **Naming Convention**: Files must be lowercase with underscores. The hook flags any filenames containing uppercase letters, spaces, or hyphens [ .claude/hooks/validate-assets.sh:33-38 ]().
*   **JSON Integrity**: Specifically validates files in `assets/data/*.json` using a Python-based JSON parser to ensure the agent hasn't introduced syntax errors during a write operation [ .claude/hooks/validate-assets.sh:40-59 ]().

**Sources:** [ .claude/hooks/validate-assets.sh:1-72 ]()

---

## Skill Change Validation (`validate-skill-change.sh`)

This `PostToolUse` hook monitors the `.claude/skills/` directory. When a skill's `SKILL.md` or associated logic is modified, it advises the agent to run structural validation [ .claude/hooks/validate-skill-change.sh:2-3 ]().

*   **Trigger**: Fires on any `Write` or `Edit` tool use targeting `.claude/skills/` [ .claude/hooks/validate-skill-change.sh:23-26 ]().
*   **Action**: Extracts the skill name and outputs a recommendation to run `/skill-test static [skill-name]` to ensure the new skill structure complies with the studio's requirements [ .claude/hooks/validate-skill-change.sh:28-37 ]().

**Sources:** [ .claude/hooks/validate-skill-change.sh:1-39 ]()

---

## Push Gating (`validate-push.sh`)

The `validate-push.sh` script acts as a safety gate for protected branches. It intercepts `git push` commands to ensure agents do not inadvertently bypass integration workflows [ .claude/hooks/validate-push.sh:2-21 ]().

*   **Protected Branches**: Monitors pushes to `main`, `master`, and `develop` [ .claude/hooks/validate-push.sh:27-37 ]().
*   **Behavior**: Configured to warn the agent about the importance of passing tests before pushing to integration branches [ .claude/hooks/validate-push.sh:39-45 ]().

**Sources:** [ .claude/hooks/validate-push.sh:1-48 ]()

---

## System Mapping: Hooks to Code Entities

The following diagram maps the high-level validation concepts to the specific scripts and the `settings.json` configuration that orchestrates them.

**Validation Logic Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Rules"
        RULE_JSON["'JSON must be valid'"]
        RULE_GDD["'GDDs need Overview'"]
        RULE_PUSH["'Don't break main'"]
        RULE_SKILL["'Skills must be valid'"]
    end

    subgraph "Code_Entity_Space_(.claude/hooks/)"
        HOOK_COMMIT["validate-commit.sh"]
        HOOK_PUSH["validate-push.sh"]
        HOOK_ASSET["validate-assets.sh"]
        HOOK_SKILL["validate-skill-change.sh"]
    end

    subgraph "Configuration_(.claude/settings.json)"
        PRE_TOOL["hooks.PreToolUse"]
        POST_TOOL["hooks.PostToolUse"]
    end

    RULE_JSON --> HOOK_COMMIT
    RULE_GDD --> HOOK_COMMIT
    RULE_PUSH --> HOOK_PUSH
    RULE_SKILL --> HOOK_SKILL
    RULE_JSON --> HOOK_ASSET

    HOOK_COMMIT --> PRE_TOOL
    HOOK_PUSH --> PRE_TOOL
    HOOK_ASSET --> POST_TOOL
    HOOK_SKILL --> POST_TOOL
```
**Sources:** [ .claude/hooks/validate-commit.sh:31-69 ](), [ .claude/hooks/validate-push.sh:26-37 ](), [ .claude/hooks/validate-skill-change.sh:23-37 ]()

---

## Advanced Asset Auditing

While the hooks provide real-time validation, the system includes reference documentation for post-merge validation. This includes checks for:
*   **Texture Power-of-Two**: Using ImageMagick's `identify` to verify texture dimensions [ .claude/docs/hooks-reference/post-merge-asset-validation.md:39-52 ]().
*   **Size Budgets**: Enforcing limits such as 4MB for textures, 10MB for music, and 512KB for SFX [ .claude/docs/hooks-reference/post-merge-asset-validation.md:54-66 ]().

**Sources:** [ .claude/docs/hooks-reference/post-merge-asset-validation.md:1-77 ]()

---

# Page: Engine Reference System

# Engine Reference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/godot-csharp-specialist.md
- .claude/docs/workflow-catalog.yaml
- .claude/skills/brainstorm/SKILL.md
- .claude/skills/create-architecture/SKILL.md
- .claude/skills/prototype/SKILL.md
- .claude/skills/setup-engine/SKILL.md

</details>



The **Engine Reference System** is a critical component of the Claude Code Game Studios architecture designed to bridge the gap between an LLM's static training data and the rapidly evolving APIs of modern game engines. By maintaining a version-pinned documentation repository in `docs/engine-reference/`, the system ensures that specialist agents provide accurate, up-to-date code rather than hallucinating deprecated or non-existent functions [.claude/skills/setup-engine/SKILL.md:3]().

## Purpose and Architecture

Game engines like Godot, Unity, and Unreal Engine 5 release frequent updates that introduce breaking changes and new best practices. Since the underlying LLM has a fixed knowledge cutoff, any engine version released after this date presents a "High Risk" for code generation errors [.claude/skills/create-architecture/SKILL.md:107-113]().

The reference system solves this by:
1.  **Pinning the Engine Version**: Defining the exact version and technical stack in `CLAUDE.md` [.claude/skills/setup-engine/SKILL.md:3]().
2.  **Detecting Knowledge Gaps**: Comparing the chosen version against the LLM's known training cutoff and flagging high-risk domains [.claude/skills/create-architecture/SKILL.md:97-118]().
3.  **Context Injection**: Populating `docs/engine-reference/` with subsystem-specific markdown files that agents read before suggesting implementation details [.claude/skills/create-architecture/SKILL.md:41-52]().

### Engine Selection and Setup Logic

The `/setup-engine` command initializes this system. It uses a decision matrix to recommend engines based on project needs like 2D vs 3D, target platforms, and team experience [.claude/skills/setup-engine/SKILL.md:42-55]().

**Engine Setup Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input /start or /setup-engine"]
        Recommendation["Engine Recommendation Matrix"]
    end

    subgraph "Code Entity Space"
        Skill[".claude/skills/setup-engine/SKILL.md"]
        ClaudeMD["CLAUDE.md Technology Stack"]
        TechPrefs[".claude/docs/technical-preferences.md"]
        RefDocs["docs/engine-reference/"]
    end

    User --> Skill
    Skill --> Recommendation
    Recommendation -->|Writes| ClaudeMD
    Skill -->|Generates| TechPrefs
    Skill -->|Populates| RefDocs
```
Sources: [.claude/skills/setup-engine/SKILL.md:9-103](), [.claude/docs/workflow-catalog.yaml:30-37]()

## Reference Structure

Each supported engine follows a standardized documentation structure within its respective subdirectory in `docs/engine-reference/`. This consistency allows agents like the `technical-director` to perform an `adr-audit` or `create-architecture` with version-aware validation [.claude/skills/create-architecture/SKILL.md:4-31]().

| File | Purpose |
| :--- | :--- |
| `VERSION.md` | Tracks the pinned version, LLM cutoff, and risk level [.claude/skills/create-architecture/SKILL.md:43-44](). |
| `breaking-changes.md` | Lists API changes between the LLM cutoff and the current version [.claude/skills/create-architecture/SKILL.md:45-46](). |
| `deprecated-apis.md` | Identifies functions and classes that should no longer be used [.claude/skills/create-architecture/SKILL.md:47-48](). |
| `current-best-practices.md` | Documents the modern way to handle engine-specific tasks (e.g., Godot 4 Signals) [.claude/skills/create-architecture/SKILL.md:49-50](). |
| `modules/` | Subsystem modules covering: Animation, Audio, Input, Navigation, Networking, Physics, Rendering, UI [.claude/skills/create-architecture/SKILL.md:51-52](). |

## Agent Integration

When a user selects an engine, the system activates a specific roster of Tier 3 Specialists. These agents, such as the `godot-csharp-specialist`, are hardcoded to enforce engine-specific requirements (like the mandatory `partial class` for Godot 4 C# nodes) and use the reference library to validate their work [.claude/agents/godot-csharp-specialist.md:71-78]().

**Agent to Reference Mapping**
```mermaid
graph LR
    subgraph "Engine Specialists (Tier 3)"
        GCS["godot-csharp-specialist"]
        GS["godot-specialist"]
        US["unity-specialist"]
        UES["unreal-specialist"]
    end

    subgraph "Reference Data (Code Entities)"
        GRef["docs/engine-reference/godot/"]
        URef["docs/engine-reference/unity/"]
        UERef["docs/engine-reference/unreal/"]
    end

    GCS -.->|Reads| GRef
    GS -.->|Reads| GRef
    US -.->|Reads| URef
    UES -.->|Reads| UERef
```
Sources: [.claude/agents/godot-csharp-specialist.md:1-8](), [.claude/skills/create-architecture/SKILL.md:39-56]()

## Supported Engines

The system currently provides specialized support for three major engines. Detailed documentation for each, including their specific agent rosters and subsystem modules, can be found in the child pages below:

### [Godot 4 Reference](#5.1)
Focuses on GDScript 2.0, GDExtension, and the node-based architecture. Includes specialists for Shaders and GDScript. For details, see [Godot 4 Reference](#5.1).

### [Unity Reference](#5.2)
Covers C# scripting, the Universal Render Pipeline (URP), and Addressables. Includes specialists for DOTS and UI Toolkit. For details, see [Unity Reference](#5.2).

### [Unreal Engine 5 Reference](#5.3)
Covers C++, Blueprints, and the Gameplay Ability System (GAS). Includes specialists for Replication and UMG. For details, see [Unreal Engine 5 Reference](#5.3).

## Maintenance

The reference docs are not static. If an agent suggests an outdated API, users should run `/setup-engine refresh` to trigger a `WebSearch` that updates the local reference files with the latest documentation from the web [.claude/skills/setup-engine/SKILL.md:18](). Additionally, the `/create-architecture` skill can perform an `adr-audit` to check existing technical decisions against the engine reference library for compatibility gaps [.claude/skills/create-architecture/SKILL.md:31-32]().

Sources:
- [.claude/skills/setup-engine/SKILL.md:1-103]()
- [.claude/skills/create-architecture/SKILL.md:35-123]()
- [.claude/agents/godot-csharp-specialist.md:60-156]()
- [.claude/docs/workflow-catalog.yaml:30-37]()

---

# Page: Godot 4 Reference

# Godot 4 Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/accessibility-specialist.md
- .claude/agents/engine-programmer.md
- .claude/agents/gameplay-programmer.md
- .claude/agents/godot-csharp-specialist.md
- .claude/agents/godot-gdextension-specialist.md
- .claude/agents/technical-artist.md
- .claude/docs/workflow-catalog.yaml
- .claude/skills/setup-engine/SKILL.md

</details>



This page provides a technical reference for the Godot 4 engine support within the Claude Code Game Studios template. It details the structure of the engine reference documentation, the specialized agents available for Godot development, and the best practices enforced by the system to bridge the gap between LLM training data and current engine versions.

## Purpose and Scope

The Godot 4 Reference system serves as a "pinned" knowledge base for Claude agents to ensure they operate with up-to-date information, bypassing the limitations of their training data cutoff (post-2023 features). It provides a structured set of markdown files that define the current state of the engine, breaking changes, and subsystem-specific best practices.

## Engine Reference Structure

The Godot reference is located in `docs/engine-reference/godot4/` and consists of a master version file, change logs, and eight specialized subsystem modules. This structure is populated and maintained by the `/setup-engine` skill [.claude/skills/setup-engine/SKILL.md:3]().

### Core Reference Files

| File | Purpose |
| :--- | :--- |
| `VERSION.md` | Defines the target Godot version and provides a knowledge gap warning for features released post-cutoff [.claude/agents/engine-programmer.md:81-86](). |
| `breaking-changes.md` | Catalogs API changes between Godot 3.x and 4.x, and between minor 4.x versions. |
| `deprecated-apis.md` | Lists methods and classes marked for removal to prevent agents from using legacy code. |
| `current-best-practices.md` | Defines idiomatic Godot 4 patterns (e.g., `Callable`, `Signal.connect`, `NodePath` usage). |

### Subsystem Modules

The reference includes eight modules covering the primary engine domains:

1.  **Animation**: Tweening, `AnimationPlayer`, and `AnimationTree` (State Machines).
2.  **Audio**: `AudioStreamPlayer` (2D/3D), Buses, and Effects.
3.  **Input**: `InputMap`, Actions, and Event handling.
4.  **Navigation**: `NavigationServer3D`/`2D`, Agents, and Obstacles.
5.  **Networking**: `MultiplayerAPI`, ENet, and RPC configurations.
6.  **Physics**: Collision layers/masks, Raycasting, and `CharacterBody` controllers.
7.  **Rendering**: Forward+, Mobile, and Compatibility backends; Lighting and Environment.
8.  **UI**: `Control` nodes, `Containers`, and Theme overrides.

**Sources:**
- [.claude/skills/setup-engine/SKILL.md:3-19]()
- [.claude/agents/engine-programmer.md:80-87]()

## Godot Specialist Agents

The template provides five specialized agents for Godot development. These agents are designed to handle specific language and integration domains within the Godot ecosystem.

### Agent Roles and Responsibilities

| Agent | Primary Responsibility | Key Technical Constraints |
| :--- | :--- | :--- |
| `godot-specialist` | Lead engine agent; coordinates sub-specialists and general engine architecture. | Master coordinator for Godot projects. |
| `godot-gdscript-specialist` | Expert in idiomatic GDScript 2.0, static typing, and script performance. | Enforces `@onready`, `super()`, and new signal syntax. |
| `godot-csharp-specialist` | Expert in .NET patterns, `[Signal]` delegates, and async patterns in Godot. | Mandatory `partial class` for node scripts [.claude/agents/godot-csharp-specialist.md:71-78](). |
| `godot-shader-specialist` | Expert in Godot Shading Language (spatial, canvas_item, particles). | Optimization for mobile and Forward+ backends. |
| `godot-gdextension-specialist` | Expert in C++/Rust integration via GDExtension and native performance. | Manages `godot-cpp` or `godot-rust` boundaries [.claude/agents/godot-gdextension-specialist.md:61-66](). |

### Data Flow: Engine Implementation

The following diagram illustrates how a user request for a Godot feature flows through the agent hierarchy to implementation, bridging the natural language request to specific code entities.

**Godot Implementation Pipeline**

```mermaid
graph TD
    User["User Request"] --> TD["technical-director"]
    TD --> GS["godot-specialist"]
    
    GS --> GDS["godot-gdscript-specialist"]
    GS --> GCS["godot-csharp-specialist"]
    GS --> GXE["godot-gdextension-specialist"]
    
    GDS --> GDScript["*.gd Files (GDScript 2.0)"]
    GCS --> CSharp["*.cs Files (partial class)"]
    GXE --> Native["GDExtension (register_types.cpp)"]
    
    GDScript --> Ref["docs/engine-reference/godot4/"]
    CSharp --> Ref
    Native --> Ref
```

**Sources:**
- [.claude/agents/godot-csharp-specialist.md:1-100]()
- [.claude/agents/godot-gdextension-specialist.md:1-90]()
- [.claude/agents/gameplay-programmer.md:81-87]()

## Technical Implementation and Standards

Godot development is governed by specific path-scoped rules and strict coding standards enforced by the specialists during the **Implementation Workflow** [.claude/agents/godot-csharp-specialist.md:14-50]().

### C# Godot Standards
The `godot-csharp-specialist` enforces specific patterns required for the Godot 4 source generator:
*   **Partial Classes**: All node scripts must be `public partial class` [.claude/agents/godot-csharp-specialist.md:71-74]().
*   **Signal Declaration**: Must use the `[Signal]` attribute and end with `EventHandler` [.claude/agents/godot-csharp-specialist.md:122-127]().
*   **Naming**: PascalCase for methods and public properties; `_camelCase` for private fields [.claude/agents/godot-csharp-specialist.md:90-100]().

### GDExtension Standards
The `godot-gdextension-specialist` manages the high-performance boundary:
*   **When to Use**: Native is reserved for systems running > 1000 iterations per frame or complex math like pathfinding [.claude/agents/godot-gdextension-specialist.md:70-77]().
*   **Memory Management**: Uses `memnew()` and `memdelete()` instead of standard C++ `new`/`delete` [.claude/agents/godot-gdextension-specialist.md:129-129]().

### Coordination with Slash Commands

The `/setup-engine` command is the primary entry point for initializing the Godot environment and detecting knowledge gaps [.claude/skills/setup-engine/SKILL.md:3]().

**Engine Setup and Reference Logic**

```mermaid
sequenceDiagram
    participant U as User
    participant S as /setup-engine
    participant GS as godot-specialist
    participant WS as WebSearch
    participant FS as File System

    U->>S: /setup-engine godot 4.3
    S->>GS: Initialize Engine Context
    GS->>FS: Check docs/engine-reference/godot4/VERSION.md
    Note over GS,WS: If version > LLM Cutoff
    GS->>WS: Fetch latest Godot 4.3 API docs
    WS-->>GS: API Documentation Data
    GS->>FS: Update reference modules (*.md)
    GS-->>U: Engine configured & Reference updated
```

### Specialist Skill Mapping

| Task | Agent | Reference Source |
| :--- | :--- | :--- |
| Optimizing Draw Calls | `godot-shader-specialist` | `rendering.md` |
| Multiplayer Synchronization | `godot-specialist` | `networking.md` |
| Native Node Registration | `godot-gdextension-specialist` | `register_types.cpp` [.claude/agents/godot-gdextension-specialist.md:107-117]() |
| C# Signal Connection | `godot-csharp-specialist` | `SignalName` class [.claude/agents/godot-csharp-specialist.md:129-133]() |
| Accessibility Audit | `accessibility-specialist` | `production/qa/accessibility/` [.claude/agents/accessibility-specialist.md:140-142]() |

**Sources:**
- [.claude/skills/setup-engine/SKILL.md:1-19]()
- [.claude/agents/godot-csharp-specialist.md:71-135]()
- [.claude/agents/godot-gdextension-specialist.md:68-130]()
- [.claude/agents/accessibility-specialist.md:125-142]()

---

# Page: Unity Reference

# Unity Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/godot-csharp-specialist.md
- .claude/docs/workflow-catalog.yaml
- .claude/skills/setup-engine/SKILL.md

</details>



The Unity Reference system provides a structured knowledge base and a specialized agent workforce tailored for modern Unity development. It ensures that AI agents operate with up-to-date engine knowledge, adhering to the latest best practices for Scriptable Render Pipelines (SRP), Data-Oriented Technology Stack (DOTS), and efficient asset management via Addressables.

## Engine Reference Structure

The Unity reference data is located within `docs/engine-reference/unity/` and is designed to bridge the gap between the LLM's training cutoff and the current state of the engine. This structure is initialized and maintained by the `/setup-engine` skill.

### Core Reference Files
*   **VERSION.md**: Tracks the specific Unity Long Term Support (LTS) version the project is targeting and notes major engine changes since the last LLM update.
*   **breaking-changes.md**: A curated list of breaking changes in recent Unity versions (e.g., transitions from Built-in to URP/HDRP, Physics changes).
*   **deprecated-apis.md**: Maps obsolete classes and methods (like `WWW` or `GUIText`) to their modern replacements (`UnityWebRequest`, `TextMeshPro`).
*   **current-best-practices.md**: Defines standards for C# optimization in Unity, such as avoiding `GetComponent` in `Update`, using `NativeArray` for memory management, and proper `SerializeField` usage.
*   **PLUGINS.md**: Documentation for essential ecosystem packages including Cinemachine, Input System (New), and Unity Gaming Services (UGS).

### Subsystem Modules
The reference is divided into 8 technical modules to provide deep context to specialists:
1.  **Core & Scripting**: Execution order, lifecycle management, and C# 9.0+ features in Unity.
2.  **Rendering**: URP/HDRP pipeline configurations and Shader Graph standards.
3.  **Physics**: Physics (Nvidia PhysX) vs. Physics2D and the new Unity Physics (DOTS).
4.  **UI**: Comparison and implementation guides for UI Toolkit (USS/UXML) vs. UGUI.
5.  **Audio**: Audio Mixer hierarchies and spatial audio settings.
6.  **Animation**: Mecanim state machines vs. Playables API.
7.  **Networking**: Netcode for GameObjects (NGO) and Transport layer configurations.
8.  **Data & Assets**: Addressables, ScriptableObjects, and Serialization rules.

**Sources:** [.claude/skills/setup-engine/SKILL.md:3-19](), [.claude/docs/workflow-catalog.yaml:30-37]()

---

## Unity Specialist Agents

The Unity workforce consists of one lead agent and four deep-domain specialists. These agents are invoked based on the technical requirements of the task.

### Agent Roster and Roles

| Agent | File Path | Primary Responsibility |
|-------|-----------|------------------------|
| `unity-specialist` | `.claude/agents/unity-specialist.md` | General Unity architecture, MonoBehaviour patterns, and project organization. |
| `unity-dots-specialist` | `.claude/agents/unity-dots-specialist.md` | ECS (Entity Component System), Job System, and Burst Compiler optimization. |
| `unity-shader-specialist` | `.claude/agents/unity-shader-specialist.md` | HLSL coding, Shader Graph, VFX Graph, and Post-Processing. |
| `unity-addressables-specialist` | `.claude/agents/unity-addressables-specialist.md` | Memory management, asset bundling, and remote content loading. |
| `unity-ui-specialist` | `.claude/agents/unity-ui-specialist.md` | UI Toolkit (web-like workflow) and legacy UGUI optimization. |

### Data Flow: Natural Language to Unity Implementation
This diagram illustrates how a user request for a "performant crowd system" is routed through the specialist hierarchy into specific Unity code entities.

**Crowd System Implementation Flow**
```mermaid
graph TD
    User["User Request: 'Create a performant crowd system'"] --> Lead["unity-specialist"]
    
    subgraph "Logic Layer"
        Lead --> DOTS["unity-dots-specialist"]
        DOTS --> System["ISystem / SystemBase"]
        DOTS --> Comp["IComponentData"]
    end

    subgraph "Visual Layer"
        Lead --> Shader["unity-shader-specialist"]
        Shader --> Graph["Shader Graph / HLSL"]
        Shader --> Instancing["GPU Instancing Logic"]
    end

    subgraph "Asset Layer"
        Lead --> Addr["unity-addressables-specialist"]
        Addr --> Group["AddressableAssetGroup"]
        Addr --> Load["Addressables.LoadAssetAsync"]
    end

    System --> Code["Code Entity Space: .cs files"]
    Graph --> Assets["Code Entity Space: .shadergraph / .shader"]
    Group --> Config["Code Entity Space: settings.json / .asset"]
```

**Sources:** [.claude/skills/setup-engine/SKILL.md:67-84](), [.claude/agents/godot-csharp-specialist.md:10-58]() (Note: Logic follows the same multi-agent collaboration protocol across engines).

---

## Technical Implementation and Best Practices

The system enforces specific Unity-centric coding standards through path-scoped rules.

### Scripting Standards
*   **Lifecycle Management**: Agents are instructed to use `Awake` for internal initialization and `Start` for cross-object references.
*   **Performance**: Avoidance of string-based lookups (e.g., `GameObject.Find` or `SendMessage`).
*   **Serialization**: Use of `[SerializeField] private` over `public` variables to maintain encapsulation while allowing Inspector access.

### Asset Workflow
The `unity-addressables-specialist` manages the transition from `Resources` folders to `Addressables`.

**Asset Loading Sequence**
```mermaid
sequenceDiagram
    participant Agent as unity-addressables-specialist
    participant Code as C# Script (Addressables API)
    participant Catalog as Content Catalog
    participant Memory as Managed Memory

    Agent->>Code: Generate LoadAssetAsync<T>(key)
    Code->>Catalog: Lookup key mapping
    Catalog-->>Code: Return Physical Path / Bundle
    Code->>Memory: Load Bundle into RAM
    Code-->>Agent: Handle AsyncOperationHandle.Completed
    Agent->>Code: Implement Release(handle) to prevent leaks
```

### Specialized Subsystems

#### DOTS (Data-Oriented Technology Stack)
The `unity-dots-specialist` focuses on `Burst`-compatible code. This involves:
*   Transforming `MonoBehaviours` into `IComponentData` structs.
*   Implementing `IJobEntity` for parallel processing.
*   Using `EntityCommandBuffer` (ECB) for structural changes (creating/destroying entities) within jobs.

#### UI Toolkit
The `unity-ui-specialist` prioritizes the modern UI Toolkit over UGUI.
*   **UXML**: Defining the structure of the UI.
*   **USS**: Styling the UI (CSS-like).
*   **C# Binding**: Using `VisualElement.Q<T>()` to query elements instead of dragging references into Inspector slots.

**Sources:** [.claude/skills/setup-engine/SKILL.md:73-78](), [.claude/docs/workflow-catalog.yaml:165-180]()

---

# Page: Unreal Engine 5 Reference

# Unreal Engine 5 Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/godot-csharp-specialist.md
- .claude/docs/workflow-catalog.yaml
- .claude/skills/setup-engine/SKILL.md

</details>



This page documents the Unreal Engine 5 (UE5) reference system within Claude Code Game Studios. It provides a structured knowledge base that allows AI agents to navigate engine-specific complexities, including version-specific API changes, Gameplay Ability System (GAS) patterns, and network replication requirements.

## Reference Structure

The UE5 reference system is located in `docs/engine-reference/ue5/`. It is designed to bridge the gap between the agent's pre-training cutoff and the current state of the engine. This directory is populated and maintained primarily by the `/setup-engine` skill [`.claude/skills/setup-engine/SKILL.md:1-19`]().

### Core Reference Files

| File | Purpose |
| :--- | :--- |
| `VERSION.md` | Tracks the target UE5 version for the project and lists known knowledge gaps for that specific version [`.claude/skills/setup-engine/SKILL.md:3-4`](). |
| `breaking-changes.md` | A curated list of API breaks between UE 5.0 and the current version (e.g., `TArray` changes, Header Tool updates). |
| `deprecated-apis.md` | Maps deprecated functions to their modern replacements (e.g., `PostEditChangeProperty` vs `PostEditChangeChainProperty`). |
| `current-best-practices.md` | Documents modern UE5 standards: Enhanced Input, CommonUI, and Data Assets over hardcoded values. |
| `PLUGINS.md` | Tracks required and recommended plugins (e.g., Modeling Tools, Motion Warping, Iris Replication). |

### Subsystem Modules

The reference includes 8 specialized modules providing deep technical context for Tier 3 specialists:
1. **`animation.md`**: Control Rig, Motion Warping, and Animation Blueprints.
2. **`audio.md`**: MetaSounds and Audio Modulation.
3. **`input.md`**: Enhanced Input System (Input Actions/Mapping Contexts).
4. **`navigation.md`**: NavMesh generation and Mass Entity navigation.
5. **`networking.md`**: Iris Replication, RPCs, and Network Prediction.
6. **`physics.md`**: Chaos Physics and Physics Fields.
7. **`rendering.md`**: Nanite, Lumen, and Virtual Shadow Maps.
8. **`ui.md`**: UMG, CommonUI, and MVVM (Model-View-ViewModel).

**Sources:** [`.claude/skills/setup-engine/SKILL.md:3-19`](), [`.claude/docs/workflow-catalog.yaml:30-37`]()

---

## Unreal Engine Specialist Agents

The system employs a primary lead and four sub-specialists to handle UE5-specific implementation tasks. These agents are categorized under the Engine Specialists tier of the hierarchy.

### Agent Roster and Domains

| Agent | Role | Primary Responsibility |
| :--- | :--- | :--- |
| `unreal-specialist` | **Lead** | Overall engine architecture, project settings, and C++ build configuration. |
| `ue-gas-specialist` | **GAS** | Gameplay Abilities, Attributes, Gameplay Effects, and Tags. |
| `ue-blueprint-specialist` | **Blueprints** | Defining C++/Blueprint boundaries, Function Libraries, and Graph logic. |
| `ue-replication-specialist` | **Networking** | Server-authoritative logic, Client-side prediction, and `GetLifetimeReplicatedProps`. |
| `ue-umg-specialist` | **UI** | UMG Widget hierarchies, CommonUI integration, and UI styling. |

**Sources:** [`.claude/docs/workflow-catalog.yaml:110-143`]()

### Data Flow: Engine Specialist Integration

The following diagram illustrates how a user request for a combat ability flows through the Unreal specialist tier, utilizing the collaborative protocol.

**Combat Ability Implementation Flow**
```mermaid
graph TD
    User["User Request: Create Fireball Ability"] --> Lead["unreal-specialist"]
    Lead -->|"/delegate to GAS"| GAS["ue-gas-specialist"]
    Lead -->|"/delegate to Networking"| Rep["ue-replication-specialist"]
    Lead -->|"/delegate to UI"| UMG["ue-umg-specialist"]

    GAS -->|Define| GA_Fireball["UGameplayAbility_Fireball"]
    GAS -->|Define| GE_FireDamage["UGameplayEffect_FireDamage"]
    
    Rep -->|Implement| NetFunc["ValidateProjectileReplication()"]
    
    UMG -->|Create| W_Reticle["W_AbilityReticle.uasset"]

    GA_Fireball -->|Register| Project["DefaultGame.ini"]
```
**Sources:** [`.claude/docs/workflow-catalog.yaml:74-81`](), [`.claude/agents/godot-csharp-specialist.md:10-59`]() (Note: Protocol mirrors the C# specialist pattern).

---

## Implementation Standards

### C++ and Blueprint Boundaries
The `ue-blueprint-specialist` enforces strict boundaries between C++ and Blueprints:
*   **C++**: Core logic, heavy math, base classes, and Attribute Sets.
*   **Blueprints**: Content references (meshes/sounds), UI layout, and visual effects triggering.
*   **Keywords**: Mandatory use of `BlueprintReadOnly`, `BlueprintReadWrite`, and `Category` tags in `UFUNCTION` and `UPROPERTY` macros.

### Gameplay Ability System (GAS)
The `ue-gas-specialist` follows the standard initialization pattern:
1.  **Attribute Set**: Defined in C++ to ensure memory safety and replication.
2.  **Ability System Component (ASC)**: Usually owned by the `Pawn` or `PlayerState`.
3.  **Gameplay Tags**: Centralized in a `NativeGameplayTags` file or via the Project Settings.

### Replication and Networking
The `ue-replication-specialist` utilizes the reference in `networking.md` to ensure:
*   Use of `DOREPLIFETIME` in `GetLifetimeReplicatedProps`.
*   Validation logic in `Server` RPCs (using the `_Validate` implementation).
*   Correct usage of `OnRep_` functions for visual synchronization.

---

## Code Entity Mapping

This diagram maps natural language requirements to specific Unreal Engine C++ classes and macros used by the specialists.

**Entity Mapping: Gameplay Logic to Unreal Framework**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Ability["'Active Combat Skill'"]
        Stat["'Health/Mana Value'"]
        Effect["'Damage Over Time'"]
        Sync["'Multiplayer Sync'"]
    end

    subgraph "Code Entity Space (UE5)"
        Ability -->|"UGameplayAbility"| GAS_Class["UGameplayAbility"]
        Stat -->|"UAttributeSet"| ATTR_Class["UAttributeSet"]
        Effect -->|"UGameplayEffect"| GE_Class["UGameplayEffect"]
        Sync -->|"Replicated Property"| REP_Macro["UPROPERTY(ReplicatedUsing=...)"]
        Sync -->|"RPC"| RPC_Macro["UFUNCTION(Server, Reliable, WithValidation)"]
    end
```
**Sources:** [`.claude/docs/workflow-catalog.yaml:110-143`]()

## Engine Setup and Configuration

Users initialize the Unreal Engine environment using the `/setup-engine` skill. This command populates the local reference docs with version-specific data and helps determine if UE5 is the correct fit for the project.

**Engine Decision Factors for UE5:**
*   **Strengths**: Lumen, Nanite, Chaos physics, AAA-quality 3D visuals [`.claude/skills/setup-engine/SKILL.md:79-80`]().
*   **Best Fit**: Large open-world games, photorealistic visuals, high-end PC/Console targets [`.claude/skills/setup-engine/SKILL.md:83`]().
*   **Tradeoffs**: Steepest learning curve, heavy editor, overkill for 2D/stylized games [`.claude/skills/setup-engine/SKILL.md:81`]().

**Key Functionality:**
*   **`/setup-engine unreal 5.4`**: Sets the target version in `VERSION.md` and triggers WebSearch for post-cutoff updates [`.claude/skills/setup-engine/SKILL.md:3-15`]().
*   **`/map-systems`**: Decomposes the game concept into UE5-specific modules (e.g., identifying if a system should be a `UActorComponent` or a `USubsystem`) [`.claude/docs/workflow-catalog.yaml:61-67`]().

**Sources:** [`.claude/skills/setup-engine/SKILL.md:79-84`](), [`.claude/docs/workflow-catalog.yaml:30-46`]()

---

# Page: Document Templates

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

# Page: Game Design Document Templates

# Game Design Document Templates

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



This page documents the design-facing templates used by the **Game Designer** and **Narrative Designer** agents to define a project's vision, mechanics, and systems. These templates serve as the "Source of Truth" for all subsequent implementation and architecture.

## Overview of Design Templates

The design workflow in Claude Code Game Studios is structured to move from high-level "Natural Language" concepts to granular "Code-Ready" specifications. This is achieved through a hierarchy of templates located in `.claude/docs/templates/` [[.claude/docs/templates/game-design-document.md:1-8]]().

| Template | Primary Purpose | Key Agent |
| :--- | :--- | :--- |
| `game-concept.md` | High-level vision, elevator pitch, and MDA analysis. | `game-designer` |
| `systems-index.md` | Enumeration of all game systems and their dependencies. | `game-designer` |
| `game-design-document.md` | Technical specification for a single feature or system. | `game-designer` |
| `level-design-document.md` | Layout, flow, and encounter design for a specific area. | `level-designer` |
| `narrative-character-sheet.md` | Character arcs, motivations, and dialogue traits. | `narrative-designer` |
| `economy-model.md` | Resource flow (sink/faucet model) and item values. | `economy-designer` |
| `pitch-document.md` | External-facing summary for stakeholders. | `game-designer` |

---

## Game Concept and Identity

The `game-concept.md` template is the starting point for any new project. It focuses on the **MDA (Mechanics-Dynamics-Aesthetics)** framework to ensure the game is designed from the player's emotional experience backward [[.claude/docs/templates/game-concept.md:68-72]]().

### Key Components
*   **Elevator Pitch**: A 1-2 sentence summary following the "It's a [genre] where you [core action]..." format [[.claude/docs/templates/game-concept.md:8-15]]().
*   **Core Fantasy**: The emotional promise of the game (e.g., "You command a civilization") [[.claude/docs/templates/game-concept.md:34-47]]().
*   **Unique Hook**: The "And Also" factor that differentiates the game from competitors [[.claude/docs/templates/game-concept.md:51-64]]().
*   **MDA Analysis**: Prioritizes 8 aesthetic categories (Sensation, Fantasy, Narrative, Challenge, Fellowship, Discovery, Expression, Submission) [[.claude/docs/templates/game-concept.md:73-87]]().
*   **Game Pillars**: 3-5 non-negotiable principles that guide every decision [[.claude/docs/templates/game-concept.md:168-175]]().

**Sources:** [[.claude/docs/templates/game-concept.md:1-175]]()

---

## Systems Index and Dependency Mapping

The `systems-index.md` acts as a bridge between the abstract concept and the concrete implementation. It categorizes every required system (Core, Gameplay, Progression, Economy, etc.) and assigns a priority tier (MVP, Vertical Slice, Alpha, Full Vision) [[.claude/docs/templates/systems-index.md:18-57]]().

### Dependency Layers
Systems are organized into a hierarchy to determine the build order [[.claude/docs/templates/systems-index.md:61-85]]():
1.  **Foundation Layer**: No dependencies (e.g., `InputSystem`, `Physics`).
2.  **Core Layer**: Depends on foundation (e.g., `PlayerController`).
3.  **Feature Layer**: Depends on core (e.g., `CombatSystem`).
4.  **Presentation Layer**: UI and HUD wrappers.
5.  **Polish Layer**: Systems that depend on everything.

### Natural Language to Code Entity Mapping (Systems)

The following diagram illustrates how the `systems-index.md` translates high-level game pillars into specific code-level system definitions.

**Diagram: System Decomposition Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (game-concept.md)"
        [Pillar] --> ["Game Pillar: 'Intense Combat'"]
        [Hook] --> ["Unique Hook: 'Stamina-based Magic'"]
    end

    subgraph "Design Entity Space (systems-index.md)"
        [S1] --> ["System: PlayerController (Core/MVP)"]
        [S2] --> ["System: CombatManager (Gameplay/MVP)"]
        [S3] --> ["System: StaminaSystem (Gameplay/MVP)"]
        
        [S1] --> [S2]
        [S2] --> [S3]
    end

    subgraph "Code Entity Space (Implementation)"
        [C1] --> ["class PlayerController : Character"]
        [C2] --> ["class CombatManager : Node"]
        [C3] --> ["struct StaminaComponent"]
        
        [S1] -.-> [C1]
        [S2] -.-> [C2]
        [S3] -.-> [C3]
    end

    ["Game Pillar: 'Intense Combat'"] --> [S2]
    ["Unique Hook: 'Stamina-based Magic'"] --> [S3]
```
**Sources:** [[.claude/docs/templates/systems-index.md:18-85]](), [[.claude/docs/templates/game-concept.md:168-175]]()

---

## The 8-Section GDD Standard

The `game-design-document.md` enforces a strict 8-section standard for every feature. This ensures that when a `game-designer` hands off a document to a `lead-programmer`, the requirements are unambiguous [[.claude/docs/templates/game-design-document.md:1-103]]().

### Required Sections
1.  **Overview**: High-level purpose and summary for tiered context loading [[.claude/docs/templates/game-design-document.md:9-21]]().
2.  **Player Fantasy**: What the player should feel [[.claude/docs/templates/game-design-document.md:22-27]]().
3.  **Detailed Design**: Core rules, states, and transitions [[.claude/docs/templates/game-design-document.md:28-43]]().
4.  **Formulas**: Mathematical definitions with variable ranges and sources [[.claude/docs/templates/game-design-document.md:50-68]]().
5.  **Edge Cases**: Explicit handling of unusual scenarios [[.claude/docs/templates/game-design-document.md:69-78]]().
6.  **Dependencies**: Mapping of what this system needs and what needs it [[.claude/docs/templates/game-design-document.md:79-87]]().
7.  **Tuning Knobs**: Exposed variables for balancing [[.claude/docs/templates/game-design-document.md:88-95]]().
8.  **Game Feel**: Detailed targets for input responsiveness, animation frames, and impact moments [[.claude/docs/templates/game-design-document.md:103-172]]().

### Data Flow: Design to Logic

This diagram shows how GDD sections directly inform the implementation of a class and its data-driven configuration.

**Diagram: GDD to Code Implementation**
```mermaid
graph LR
    subgraph "GDD (game-design-document.md)"
        [Formula] --> ["Section 4: Formulas<br/>'result = base * scaling'"]
        [Knobs] --> ["Section 7: Tuning Knobs<br/>'base_value: 1-100'"]
        [Feel] --> ["Section 10: Game Feel<br/>'Max Latency: 50ms'"]
    end

    subgraph "Implementation (GDScript/C#/C++)"
        [Script] --> ["CombatSystem.gd"]
        [Vars] --> ["@export var base_value: float = 10.0"]
        [Func] --> ["func _calculate_damage():"]
    end

    subgraph "Validation (validate-commit.sh)"
        [Hook] --> ["check_hardcoded_values()"]
    end

    [Formula] --> [Func]
    [Knobs] --> [Vars]
    [Vars] -.-> [Hook]
```
**Sources:** [[.claude/docs/templates/game-design-document.md:50-95]](), [[.claude/hooks/validate-commit.sh:71-82]]()

---

## Technical and Specialized Design

### Architecture Decisions (ADR)
The `architecture-decision-record.md` template tracks why technical choices were made. It requires mapping decisions back to GDD requirements to ensure traceability [[.claude/docs/templates/architecture-decision-record.md:159-172]]().

### Economy and Narrative
*   **Economy Model**: Uses the **Sink/Faucet** model to track resource creation and consumption, preventing inflation or stagnation.
*   **Narrative Character Sheet**: Defines character traits, dialogue styles, and internal conflicts to guide the `narrative-designer`.
*   **Faction Design**: Outlines faction goals, unit types, and diplomatic relations.

### Automated Validation
The `validate-commit.sh` hook automatically checks staged design documents to ensure they contain the required sections (Overview, Player Fantasy, Detailed, etc.) before allowing a commit [[.claude/hooks/validate-commit.sh:31-43]]().

**Sources:** [[.claude/docs/templates/game-concept.md:1-175]](), [[.claude/docs/templates/systems-index.md:1-147]](), [[.claude/docs/templates/game-design-document.md:1-172]](), [[.claude/docs/templates/architecture-decision-record.md:1-177]](), [[.claude/hooks/validate-commit.sh:1-102]]()

---

# Page: Technical and Production Templates

# Technical and Production Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/qa-lead.md
- .claude/agents/qa-tester.md
- .claude/docs/coding-standards.md
- .claude/docs/templates/accessibility-requirements.md
- .claude/docs/templates/architecture-decision-record.md
- .claude/docs/templates/architecture-traceability.md
- .claude/docs/templates/collaborative-protocols/design-agent-protocol.md
- .claude/docs/templates/collaborative-protocols/implementation-agent-protocol.md
- .claude/docs/templates/collaborative-protocols/leadership-agent-protocol.md
- .claude/docs/templates/difficulty-curve.md
- .claude/docs/templates/game-design-document.md
- .claude/docs/templates/hud-design.md
- .claude/docs/templates/interaction-pattern-library.md
- .claude/docs/templates/player-journey.md
- .claude/docs/templates/technical-design-document.md
- .claude/docs/templates/test-evidence.md
- .claude/docs/templates/test-plan.md
- .claude/docs/templates/ux-spec.md
- .claude/skills/qa-plan/SKILL.md

</details>



This page documents the technical, production, and UX templates used within the Claude Code Game Studios framework. These templates provide a standardized structure for architectural decisions, technical specifications, testing strategies, and project management artifacts. They ensure that both human users and AI agents maintain a consistent "source of truth" across the `docs/`, `production/`, and `tests/` directories.

## Overview of Technical Documentation

The technical templates are designed to bridge the gap between high-level game design and low-level source code. They enforce a rigorous documentation standard that allows agents to understand the "why" behind implementation details.

| Template | Directory | Purpose |
| :--- | :--- | :--- |
| `architecture-decision-record.md` | `docs/architecture/` | Records significant architectural choices and their rationale. |
| `technical-design-document.md` | `docs/technical/` | Detailed technical spec for a specific system or feature. |
| `test-plan.md` | `tests/` | Outlines the strategy, scope, and cases for validating a system. |
| `test-evidence.md` | `production/qa/evidence/` | Documents manual verification (Visual/Feel/UI) for story completion. |

### Technical Data Flow: Design to Implementation

The following diagram illustrates how technical templates facilitate the flow of information from a design concept to a verified code entity.

**Template Information Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Design)"
        GDD[".claude/docs/templates/game-design-document.md"]
        Pillars[".claude/docs/templates/game-pillars.md"]
    end

    subgraph "Technical Specification Space"
        ADR[".claude/docs/templates/architecture-decision-record.md"]
        TDD[".claude/docs/templates/technical-design-document.md"]
        TestPlan[".claude/docs/templates/test-plan.md"]
    end

    subgraph "Code Entity Space"
        EngineRef["docs/engine-reference/"]
        Source["src/gameplay/combat/damage_calculator.gd"]
        Tests["tests/unit/combat/damage_calculator_test.gd"]
    end

    GDD --> TDD
    Pillars --> ADR
    ADR --> TDD
    TDD --> Source
    TDD --> TestPlan
    TestPlan --> Tests
    EngineRef -.-> TDD
```
Sources: [.claude/docs/templates/game-design-document.md:1-172](), [.claude/docs/templates/architecture-decision-record.md:1-177](), [.claude/docs/templates/technical-design-document.md:1-97](), [.claude/docs/templates/collaborative-protocols/implementation-agent-protocol.md:51-118]()

---

## Technical Design and Architecture

### Architecture Decision Record (ADR)
The ADR format [ADR-NNNN] tracks the evolution of the system's architecture. It is mandatory for every system to have a corresponding ADR in `docs/architecture/` [.claude/docs/coding-standards.md:4-4]().
- **Engine Compatibility**: Includes a specific section for pinning the engine version (e.g., Godot 4.6) and assessing "Knowledge Risk" for post-cutoff APIs [.claude/docs/templates/architecture-decision-record.md:28-40]().
- **Traceability**: Every ADR must trace back to at least one GDD requirement or be marked as "Foundational" [.claude/docs/templates/architecture-decision-record.md:159-172]().

### Technical Design Document (TDD)
The TDD provides the low-level blueprint for implementation.
- **API Surface**: Defines specific engine classes and methods used (e.g., `CharacterBody3D.move_and_slide()`) [.claude/docs/templates/technical-design-document.md:11-20]().
- **Data Flow**: Describes how data moves through the system during a typical frame [.claude/docs/templates/technical-design-document.md:61-63]().

Sources: [.claude/docs/templates/architecture-decision-record.md:1-177](), [.claude/docs/templates/technical-design-document.md:1-97](), [.claude/docs/coding-standards.md:1-66]()

---

## QA and Testing Templates

The studio utilizes a "Shift-Left" testing model where QA is involved from the start of each sprint [.claude/agents/qa-lead.md:11-16]().

### Test Evidence by Story Type
The `qa-lead` and `qa-tester` use a matrix to determine required evidence for marking a story "Done":

| Story Type | Required Evidence | Location | Gate Level |
| :--- | :--- | :--- | :--- |
| **Logic** | Automated unit test | `tests/unit/[system]/` | BLOCKING |
| **Integration** | Integration test or playtest | `tests/integration/[system]/` | BLOCKING |
| **Visual/Feel** | Screenshot + lead sign-off | `production/qa/evidence/` | ADVISORY |
| **UI** | Manual walkthrough doc | `production/qa/evidence/` | ADVISORY |

Sources: [.claude/docs/coding-standards.md:27-40](), [.claude/agents/qa-tester.md:175-186](), [.claude/agents/qa-lead.md:68-79]()

### Test Plan and Evidence
- **QA Plan (`test-plan.md`)**: Generated by the `/qa-plan` skill. It classifies stories and defines the "Definition of Done" for the current sprint [.claude/docs/templates/test-plan.md:1-145](), [.claude/skills/qa-plan/SKILL.md:1-160]().
- **Test Evidence (`test-evidence.md`)**: Used for non-automatable stories (Visual/UI). It requires sign-offs from the Developer, Designer/Lead, and QA Lead [.claude/docs/templates/test-evidence.md:66-77]().

---

## Production and Planning Templates

Production templates manage the project lifecycle and release pipelines.

- **Sprint Plan (`sprint-plan.md`)**: Sets goals and task lists for the cycle.
- **Milestone Definition (`milestone-definition.md`)**: High-level goals for major versions.
- **Risk Register (`risk-register-entry.md`)**: Tracks technical and production risks.
- **Release Checklist (`release-checklist-template.md`)**: Go/no-go validation list.
- **Incident Response and Post-Mortem**: Used by `live-ops-designer` to track and analyze production issues.

Sources: [.claude/agents/qa-lead.md:105-125](), [.claude/skills/qa-plan/SKILL.md:112-117]()

---

## UX and Player Experience Templates

UX templates focus on the player's interaction and emotional journey.

- **Interaction Pattern Library (`interaction-pattern-library.md`)**: A single source of truth for reusable behaviors (e.g., "Button (Primary)", "Inventory Slot"). It ensures consistency across all UI screen specs [.claude/docs/templates/interaction-pattern-library.md:1-101]().
- **Player Journey Map (`player-journey.md`)**: Maps the emotional arc across six phases, from "First Contact" to "Long-Term Engagement" [.claude/docs/templates/player-journey.md:1-155]().
- **UX Spec (`ux-spec.md`)**: Detailed design for individual screens.
- **Difficulty Curve (`difficulty-curve.md`)**: Maps challenge progression.
- **Accessibility Requirements (`accessibility-requirements.md`)**: Non-negotiable commitments for inclusive design.

Sources: [.claude/docs/templates/interaction-pattern-library.md:1-101](), [.claude/docs/templates/player-journey.md:1-155]()

---

## Collaborative Protocol Templates

Specialized templates inserted into agent instructions to define the interaction model. They enforce a "Consultant, not Executor" mindset.

### Protocol Implementation
All protocols utilize the `AskUserQuestion` tool to transition from conversational analysis to structured decision-making.

**Decision Execution Flow**
```mermaid
sequenceDiagram
    participant A as Agent (e.g., qa-tester)
    participant T as AskUserQuestion Tool
    participant U as User

    Note over A: 1. Explain First (Conversation)
    A->>U: "I've analyzed the GDD formulas. I need to know how to handle rounding."
    Note over A: 2. Capture Decision (Structured UI)
    A->>T: call(question: "How should damage be rounded?", options: ["Floor", "Round", "Keep Decimal"])
    T->>U: Displays UI Options
    U->>T: Selects "Floor"
    T->>A: returns "Floor"
    Note over A: 3. Support Decision
    A->>U: "Understood. I will implement floor() in the test assertions."
```
Sources: [.claude/docs/templates/collaborative-protocols/implementation-agent-protocol.md:130-158](), [.claude/agents/qa-tester.md:15-55](), [.claude/agents/qa-lead.md:18-58]()

---

# Page: Worked Examples and Workflows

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

# Page: Design Workflow Examples

# Design Workflow Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/technical-preferences.md
- .claude/skills/design-system/SKILL.md
- .claude/skills/gate-check/SKILL.md
- .claude/skills/start/SKILL.md
- .claude/skills/ux-design/SKILL.md
- .claude/skills/ux-review/SKILL.md
- .github/CODEOWNERS
- .gitignore
- docs/examples/README.md
- docs/examples/session-design-system-skill.md
- docs/examples/session-gate-check-phase-transition.md
- docs/examples/session-ux-pipeline.md

</details>



This page provides a detailed technical walkthrough of the design workflow within Claude Code Game Studios. It illustrates the operational mechanics of the **Question → Options → Decision → Draft → Approval** loop, specifically focusing on how the system transitions from natural language creative intent into structured design documentation and technical specifications.

## The Collaborative Design Loop

The design process is governed by the collaborative protocol, which mandates that agents act as expert consultants rather than autonomous generators. The workflow is enforced through skills like `design-system` [/.claude/skills/design-system/SKILL.md:2-7]() and `ux-design` [/.claude/skills/ux-design/SKILL.md:2-8]().

### Workflow State Machine
The following diagram illustrates the data flow and state transitions during a design session, mapping the conceptual stages to the underlying file-backed state management.

**Diagram: Design Session State Transitions**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Intent (/design-system)"] --> B["Context Gathering (Read Phase)"]
        B --> C["Clarifying Questions"]
        C --> D["Option Presentation (MDA Alignment)"]
        D --> E["User Decision"]
    end

    subgraph "System State Space"
        E --> F["Update active.md (production/session-state/)"]
        F --> G["Drafting Section (In-Memory)"]
        G --> H["User Approval Gate (AskUserQuestion)"]
    end

    subgraph "Code Entity Space"
        H --> I["Write to GDD (design/gdd/[system].md)"]
        I --> J["Invoke /design-review (Validation)"]
        J --> K["Update systems-index.md Status"]
    end

    style F fill:none,stroke-dasharray: 5 5
    style I fill:none,stroke-width:2px
```
**Sources:** [/.claude/skills/design-system/SKILL.md:68-135](), [/.claude/skills/design-system/SKILL.md:166-192](), [docs/examples/README.md:28-49]()

---

## Step-by-Step Execution: GDD Authoring Example

This example follows a session where a user designs a "Movement System" using the `/design-system` skill [docs/examples/session-design-system-skill.md:1-13]().

### 1. Context Gathering & Technical Pre-Check
When `/design-system movement` is invoked, the agent performs a "Required Read" of the `game-concept.md` and `systems-index.md` [/.claude/skills/design-system/SKILL.md:75-81](). It identifies upstream dependencies and downstream dependents [/.claude/skills/design-system/SKILL.md:93-106]().

Crucially, the skill performs a **Technical Feasibility Pre-Check** [/.claude/skills/design-system/SKILL.md:141-151](). In the movement example, it flags that Godot 4.6 uses Jolt physics by default, which may impact character controllers [docs/examples/session-design-system-skill.md:33-38]().

### 2. The Section Cycle
The GDD is authored across 8 required sections: Overview, Player Fantasy, Detailed Design, Formulas, Edge Cases, Dependencies, Tuning Knobs, and Acceptance Criteria [/.claude/skills/design-system/SKILL.md:38-39]().

#### A. Presentation of Options
The agent presents distinct design approaches. For movement, this might involve "Diegetic/Low Presence" vs "Persistent Minimal" [docs/examples/session-ux-pipeline.md:34-42](). Each option is evaluated against the project's game pillars [/.claude/skills/design-system/SKILL.md:109-112]().

#### B. Incremental Drafting & Writing
Once a section is drafted and approved via `AskUserQuestion`, the agent writes it immediately to the file [/.claude/skills/design-system/SKILL.md:185-192](). This incremental approach ensures that if a session is interrupted, the agent can resume from the last empty section [docs/examples/README.md:40-41]().

**Sources:** [/.claude/skills/design-system/SKILL.md:11-65](), [docs/examples/session-design-system-skill.md:22-132]()

---

## Phase Transition: The Gate Check Example

The `/gate-check` skill acts as a formal transition mechanism between project stages [/.claude/skills/gate-check/SKILL.md:2-3]().

### Systems Design → Technical Setup
To pass this gate, the system validates specific artifacts and quality standards:
*   **Artifacts**: `systems-index.md` must exist, and all MVP GDDs must be present [/.claude/skills/gate-check/SKILL.md:79-83]().
*   **Quality**: All GDDs must pass `/design-review` without a "MAJOR REVISION NEEDED" verdict [/.claude/skills/gate-check/SKILL.md:84-86]().
*   **Consistency**: A cross-GDD review report from `/review-all-gdds` must exist [/.claude/skills/gate-check/SKILL.md:82-83]().

If the gate passes, the agent updates `production/stage.txt` [/.claude/skills/gate-check/SKILL.md:30-31](). This update changes the context for all subsequent commands like `/help` or `/sprint-status` [docs/examples/session-gate-check-phase-transition.md:88-89]().

**Sources:** [/.claude/skills/gate-check/SKILL.md:18-32](), [/.claude/skills/gate-check/SKILL.md:77-92](), [docs/examples/session-gate-check-phase-transition.md:25-76]()

---

## UX Pipeline: Design to Implementation

The UX workflow follows a specialized pipeline: `/ux-design` → `/ux-review` → `/team-ui` [docs/examples/README.md:100-121]().

### 1. UX Design & Player Journey
The `/ux-design` skill reads the `player-journey.md` to determine the player's emotional state upon arriving at a screen [/.claude/skills/ux-design/SKILL.md:44-51](). For a HUD, it aggregates "UI Requirements" from all existing GDDs [/.claude/skills/ux-design/SKILL.md:59-67]().

### 2. The UX Review Gate
The `/ux-review` skill validates the resulting spec against accessibility tiers and input method configurations defined in `.claude/docs/technical-preferences.md` [/.claude/skills/ux-review/SKILL.md:49-56]().

**Diagram: UX to UI Transition**
```mermaid
sequenceDiagram
    participant UX as /ux-design (ux-designer)
    participant R as /ux-review (Validation)
    participant T as /team-ui (Orchestration)
    participant TP as technical-preferences.md

    UX->>UX: Drafts design/ux/inventory.md
    UX->>R: Invoke Review
    R->>TP: Read Input Methods & Accessibility Tier
    R-->>UX: Verdict: NEEDS REVISION (Motor Access Gap)
    UX->>UX: Fix: Add Keyboard Alt for Drag-Drop
    UX->>R: Re-run Review
    R-->>UX: Verdict: APPROVED
    UX->>T: Handover to UI Team
```
**Sources:** [/.claude/skills/ux-design/SKILL.md:91-108](), [/.claude/skills/ux-review/SKILL.md:152-160](), [docs/examples/session-ux-pipeline.md:117-164]()

### 3. Retrofit Mode
Both `/design-system` and `/ux-design` support **Retrofit Mode** [/.claude/skills/design-system/SKILL.md:32-59](), [/.claude/skills/ux-design/SKILL.md:129-158](). If a file already exists, the agent scans for `[To be designed]` placeholders or empty sections and only offers to fill those specific gaps, preserving existing human-written content.

**Sources:** [/.claude/skills/design-system/SKILL.md:32-59](), [/.claude/skills/ux-design/SKILL.md:129-158]()

---

# Page: Implementation Workflow Examples

# Implementation Workflow Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/adopt/SKILL.md
- .claude/skills/asset-audit/SKILL.md
- .claude/skills/changelog/SKILL.md
- .claude/skills/content-audit/SKILL.md
- .claude/skills/create-control-manifest/SKILL.md
- .claude/skills/design-review/SKILL.md
- .claude/skills/dev-story/SKILL.md
- .claude/skills/patch-notes/SKILL.md
- .claude/skills/playtest-report/SKILL.md
- .claude/skills/project-stage-detect/SKILL.md
- .claude/skills/reverse-document/SKILL.md
- .claude/skills/sprint-plan/SKILL.md
- .claude/skills/story-done/SKILL.md
- .claude/skills/story-readiness/SKILL.md
- docs/architecture/tr-registry.yaml
- docs/examples/session-adopt-brownfield.md
- docs/examples/session-story-lifecycle.md
- docs/examples/skill-flow-diagrams.md

</details>



This page provides a detailed technical walkthrough of the implementation workflows within the Claude Code Game Studios framework. It covers the transition from natural language design specifications to verified code entities, the full story lifecycle, brownfield adoption, and multi-agent orchestration via the `/team-combat` pipeline.

## 1. The Full Story Lifecycle

The core of the production phase is the story lifecycle, moving from a validated requirement to a verified implementation. This workflow ensures that no code is written without architectural alignment and no story is closed without evidence.

### 1.1. Phase 1: Readiness (/story-readiness)
Before implementation begins, the `/story-readiness` skill validates the story file. It checks for:
*   **Design Completeness**: References to specific GDD requirements (TR-IDs) and testable acceptance criteria [ .claude/skills/story-readiness/SKILL.md:84-98]().
*   **Architecture Alignment**: A referenced ADR with `Status: Accepted`. If the ADR is only `Proposed`, the story is marked **BLOCKED** [ .claude/skills/story-readiness/SKILL.md:102-112]().
*   **Manifest Staleness**: Checks if the story's `Manifest Version` matches the current `docs/architecture/control-manifest.md` [ .claude/skills/story-readiness/SKILL.md:122-129]().

### 1.2. Phase 2: Implementation (/dev-story)
Once a story is `READY`, the `/dev-story` skill orchestrates the coding process.
1.  **Context Loading**: Simultaneously reads the story, the TR registry requirement, the governing ADR, and the layer rules from the Control Manifest [ .claude/skills/dev-story/SKILL.md:53-84]().
2.  **Agent Routing**: Routes the task to the correct specialist (e.g., `gameplay-programmer`, `ai-programmer`, or `network-programmer`) based on the story's layer and type [ .claude/skills/dev-story/SKILL.md:135-146]().
3.  **Verification-Driven Development**: The agent implements the logic in `src/` and a corresponding test in `tests/` [ .claude/skills/dev-story/SKILL.md:26-28]().

### 1.3. Phase 3: Completion (/story-done)
The `/story-done` skill closes the loop by verifying every acceptance criterion.
*   **Automatic Verification**: Uses `Glob`, `Grep`, and `Bash` to verify file existence, run tests, and check for hardcoded values [ .claude/skills/story-done/SKILL.md:78-87]().
*   **Traceability**: Produces a table mapping every acceptance criterion to a specific test file or manual confirmation [ .claude/skills/story-done/SKILL.md:121-129]().
*   **Evidence Gating**: Enforces strict evidence requirements based on story type (e.g., Logic stories **must** have a passing unit test) [ .claude/skills/story-done/SKILL.md:148-155]().

**Sources:** [ .claude/skills/story-readiness/SKILL.md:10-20](), [ .claude/skills/dev-story/SKILL.md:9-22](), [ .claude/skills/story-done/SKILL.md:9-17](), [ docs/examples/session-story-lifecycle.md:1-14]()

---

## 2. Brownfield Adoption Workflow (/adopt)

When joining an existing project, the `/adopt` skill performs a format-compliance audit to ensure existing artifacts work with the studio's automation pipeline.

### 2.1. Audit vs. Detection
Unlike `/project-stage-detect` (which checks for existence), `/adopt` checks for internal structure [ .claude/skills/adopt/SKILL.md:15-21]().
*   **GDD Audit**: Scans for the 8 required sections (Overview, Formulas, etc.) [ .claude/skills/adopt/SKILL.md:85-96]().
*   **ADR Audit**: Checks for `Status` and `Engine Compatibility` sections [ .claude/skills/adopt/SKILL.md:109-117]().
*   **Infrastructure Audit**: Verifies critical automation files like `tr-registry.yaml` and `control-manifest.md` [ .claude/skills/adopt/SKILL.md:150-159]().

### 2.2. Adoption Strategy
The skill produces a `docs/adoption-plan-[date].md` which prioritizes fixes. A common "Step 1" is creating the `design/gdd/systems-index.md` to unblock downstream skills [ docs/examples/session-adopt-brownfield.md:77-80]().

**Sources:** [ .claude/skills/adopt/SKILL.md:10-25](), [ docs/examples/session-adopt-brownfield.md:27-69]()

---

## 3. Multi-Agent Orchestration: `/team-combat`

The `/team-combat` command utilizes a 6-phase pipeline to coordinate multiple specialist agents in parallel.

### 3.1. The 6-Phase Pipeline
1.  **Design**: `game-designer` updates GDDs with formulas and tuning knobs.
2.  **Architecture**: `gameplay-programmer` defines interfaces and integration points.
3.  **Implementation (Parallel)**:
    *   `gameplay-programmer`: Core logic in `src/gameplay/`.
    *   `ai-programmer`: NPC behaviors in `src/ai/`.
    *   `technical-artist`: VFX and Shaders in `assets/shaders/`.
4.  **Integration**: Wiring components into a functional system.
5.  **Validation**: `qa-tester` runs test cases based on acceptance criteria.
6.  **Sign-off**: Final report and status update.

**Multi-Agent Coordination Map**
```mermaid
sequenceDiagram
    participant U as User
    participant TC as /team-combat (Director)
    participant GD as game-designer
    participant GP as gameplay-programmer
    participant TA as technical-artist
    participant QA as qa-tester

    U->>TC: /team-combat "Fireball Spell"
    TC->>GD: Task: Design "Fireball"
    GD-->>TC: design/gdd/fireball.md
    TC->>U: AskUserQuestion (Approve Design?)
    U->>TC: Approved
    rect rgb(240, 240, 240)
        Note over GP, TA: Phase 3: Parallel Implementation
        TC->>GP: Task: Implement logic
        TC->>TA: Task: Create VFX
    end
    GP-->>TC: src/gameplay/Fireball.gd
    TA-->>TC: assets/shaders/fireball.tres
    TC->>QA: Task: Validate Feature
    QA-->>TC: tests/test_fireball.gd (PASS)
    TC->>U: Final Sign-off Report
```

**Sources:** [ docs/examples/skill-flow-diagrams.md:71-73](), [ .claude/skills/story-done/SKILL.md:148-155]()

---

## 4. Reverse Documentation and Scope Decisions

### 4.1. Reverse Documentation
When code exists without documentation (common in brownfield or rapid prototyping), the `/reverse-document` skill is used to extract design intent from source files to populate GDDs or ADRs. This maintains the "Docs-as-Source-of-Truth" model even when the implementation came first.

### 4.2. Scope Crisis Management
During implementation, agents use `/scope-check` to detect creep. If a story expands beyond its original intent, the agent triggers a decision loop:
1.  **Identify**: Flag the new requirement as out-of-scope for the current story.
2.  **Option A**: Implement anyway (increases risk, requires user approval).
3.  **Option B**: Create a follow-up story in the backlog.
4.  **Option C**: Update the GDD/ADR to officially expand the scope.

**Implementation-to-Design Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (src/)"
        D["DamageCalculator.gd"]
        T["test_damage_calc.gd"]
        S["combat_component.gd"]
    end

    subgraph "Natural Language Space (design/gdd/)"
        GDD["combat-system.md"]
        TR["TR-combat-001 (Requirement)"]
        AC["AC-1: Calculate Base Damage"]
    end

    D -- "verifies" --> TR
    T -- "proves" --> AC
    S -- "implements" --> GDD
    TR -- "belongs to" --> GDD
    AC -- "defines" --> TR
```

**Sources:** [ .claude/skills/story-done/SKILL.md:106-120](), [ .claude/skills/sprint-plan/SKILL.md:185-186](), [ .claude/skills/project-stage-detect/SKILL.md:78-85]()

---

# Page: CCGS Skill Testing Framework

# CCGS Skill Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CCGS Skill Testing Framework/CLAUDE.md](CCGS Skill Testing Framework/CLAUDE.md)
- [CCGS Skill Testing Framework/README.md](CCGS Skill Testing Framework/README.md)
- [CCGS Skill Testing Framework/catalog.yaml](CCGS Skill Testing Framework/catalog.yaml)
- [CCGS Skill Testing Framework/quality-rubric.md](CCGS Skill Testing Framework/quality-rubric.md)

</details>



The **CCGS Skill Testing Framework** is a self-contained quality assurance infrastructure located in the `CCGS Skill Testing Framework/` directory. Its primary purpose is to validate the behavior, structural compliance, and categorical quality of the 72 skills and 49 agents that make up the Claude Code Game Studios system. 

Crucially, this framework is designed to test the **tools themselves**, not the game code being authored by the user. It is entirely optional and can be deleted without affecting the core functionality of the studio.

### Core Components

The framework consists of a master registry, behavioral specifications (specs), and a quality rubric.

*   **`catalog.yaml`**: The authoritative registry tracking the test status and metadata for every skill and agent [CCGS Skill Testing Framework/catalog.yaml:1-26236]().
*   **`quality-rubric.md`**: Defines category-specific PASS/FAIL metrics (e.g., `gate`, `review`, `authoring`) used to evaluate if a skill's instructions meet studio standards [CCGS Skill Testing Framework/quality-rubric.md:1-115]().
*   **Behavioral Specs**: Markdown files located in `skills/` and `agents/` that define expected outcomes for specific test cases [CCGS Skill Testing Framework/README.md:21-41]().

### Framework Structure and Code Entities

The following diagram illustrates how the testing infrastructure maps to the files and directories within the framework.

**Testing Framework Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Specs & Rubrics)"
        A["quality-rubric.md"] -- "Defines Metrics for" --> B["Skill Categories"]
        C["templates/skill-test-spec.md"] -- "Template for" --> D["skills/[category]/[name].md"]
        E["templates/agent-test-spec.md"] -- "Template for" --> F["agents/[tier]/[name].md"]
    end

    subgraph "Code Entity Space (Registry & Results)"
        G["catalog.yaml"] -- "Tracks" --> D
        G -- "Tracks" --> F
        H["/skill-test spec"] -- "Writes to" --> I["results/"]
        H -- "Updates" --> G
        J["/skill-improve"] -- "Refines" --> K[".claude/skills/"]
    end

    B -->|"gate, review, authoring, etc."| D
```
Sources: [CCGS Skill Testing Framework/README.md:14-47](), [CCGS Skill Testing Framework/CLAUDE.md:8-16]()

---

## Skill and Agent Behavioral Specs
The behavioral spec system provides a formal way to verify that an agent or skill follows the **Collaborative Protocol** and produces the expected technical output. Each spec includes 5 test cases and specific protocol compliance assertions. The `catalog.yaml` file serves as the "Source of Truth" for where these specs reside and their last known pass/fail state.

For details, see [Skill and Agent Behavioral Specs](#8.1).

**Sources:** [CCGS Skill Testing Framework/CLAUDE.md:18-27](), [CCGS Skill Testing Framework/catalog.yaml:3-15]()

---

## Running Tests and Improving Skills
The framework is operated via two primary slash commands: `/skill-test` and `/skill-improve`. These commands allow for different levels of validation:
*   **Static**: Checks for structural compliance (7 specific checks).
*   **Spec**: Evaluates a skill or agent against its specific behavioral Markdown file.
*   **Category**: Uses the `quality-rubric.md` to ensure the skill adheres to its categorical requirements (e.g., ensuring a `gate` skill does not auto-advance without confirmation).
*   **Audit**: Provides a high-level overview of total test coverage across the entire studio.

The `/skill-improve` command automates a "Test → Diagnose → Propose Fix → Retest" loop to iteratively fix failing skills.

For details, see [Running Tests and Improving Skills](#8.2).

**Sources:** [CCGS Skill Testing Framework/README.md:51-86](), [CCGS Skill Testing Framework/quality-rubric.md:14-28]()

---

## Integration and Portability
The testing framework is designed to be non-intrusive. While the core `.claude/` directory contains the logic for `/skill-test`, it does not depend on the presence of the `CCGS Skill Testing Framework/` folder to function.

| Feature | Behavior if Folder is Present | Behavior if Folder is Deleted |
| :--- | :--- | :--- |
| **`/skill-test`** | Executes tests against catalog and specs. | Reports missing `catalog.yaml`; offers to initialize. |
| **`/skill-improve`** | Uses specs to validate fixes. | Functions in a limited "static-only" mode. |
| **Studio Performance** | No impact (self-contained). | No impact. |

**Testing Workflow and Tool Association**
```mermaid
graph LR
    subgraph "User Commands"
        U1["/skill-test static"]
        U2["/skill-test spec"]
        U3["/skill-test category"]
        U4["/skill-improve"]
    end

    subgraph "Framework Logic"
        L1["Structural Validation"]
        L2["Behavioral Assertion"]
        L3["Rubric Compliance"]
        L4["Iterative Repair"]
    end

    U1 --> L1
    U2 --> L2
    U3 --> L3
    U4 --> L4

    L2 -->|"Reads"| S1["skills/*.md"]
    L3 -->|"Reads"| R1["quality-rubric.md"]
    L4 -->|"Modifies"| C1[".claude/skills/"]
```
Sources: [CCGS Skill Testing Framework/README.md:140-150](), [CCGS Skill Testing Framework/CLAUDE.md:89-94]()

---

# Page: Skill and Agent Behavioral Specs

# Skill and Agent Behavioral Specs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/skill-test/SKILL.md
- [CCGS Skill Testing Framework/catalog.yaml](CCGS Skill Testing Framework/catalog.yaml)
- [CCGS Skill Testing Framework/quality-rubric.md](CCGS Skill Testing Framework/quality-rubric.md)
- [CCGS Skill Testing Framework/skills/utility/adopt.md](CCGS Skill Testing Framework/skills/utility/adopt.md)
- [CCGS Skill Testing Framework/skills/utility/smoke-check.md](CCGS Skill Testing Framework/skills/utility/smoke-check.md)

</details>



The Skill and Agent Behavioral Spec system provides a self-contained quality assurance infrastructure for the Claude Code Game Studios template. Unlike game-specific tests, this framework validates the 72 skills and 49 agents themselves to ensure they adhere to the Collaborative Protocol, maintain structural integrity, and execute complex multi-phase logic correctly.

## Behavioral Spec System Overview

The system relies on a tripartite architecture: a master registry (`catalog.yaml`), a set of category-specific quality metrics (`quality-rubric.md`), and individual behavioral specifications (`.md` files in the testing framework). This allows for automated structural linting and LLM-driven behavioral verification.

### Data Flow: Skill Validation Pipeline

The following diagram illustrates how the `/skill-test` command interacts with the spec system to validate a skill.

**Skill Validation Logic Flow**
```mermaid
graph TD
    subgraph "Input Space"
        CMD["/skill-test [mode] [name]"]
        SKILL_FILE[".claude/skills/[name]/SKILL.md"]
    end

    subgraph "Registry & Rules"
        CATALOG["CCGS Skill Testing Framework/catalog.yaml"]
        RUBRIC["CCGS Skill Testing Framework/quality-rubric.md"]
    end

    subgraph "Processing (Claude-Evaluated)"
        PARSE["Phase 1: Parse Arguments"]
        STATIC["Phase 2A: Static Mode (Linter)"]
        SPEC["Phase 2B: Spec Mode (Behavioral)"]
        CAT_CHECK["Phase 2C: Category Mode (Rubric)"]
    end

    subgraph "Spec Space"
        SPEC_FILE["Testing Framework/skills/[category]/[name].md"]
    end

    CMD --> PARSE
    PARSE --> STATIC
    PARSE --> SPEC
    PARSE --> CAT_CHECK

    STATIC --"7 Compliance Checks"--> SKILL_FILE
    SPEC --"Reads Path"--> CATALOG
    CATALOG --"Locates"--> SPEC_FILE
    SPEC --"Evaluates Assertions"--> SPEC_FILE
    CAT_CHECK --"Binary Metrics"--> RUBRIC
    
    STATIC --> REPORT["Final Test Report"]
    SPEC --> REPORT
    CAT_CHECK --> REPORT
```
Sources: [.claude/skills/skill-test/SKILL.md:15-37](), [.claude/skills/skill-test/SKILL.md:137-155]()

---

## The Master Registry (catalog.yaml)

The `catalog.yaml` file serves as the central source of truth for the entire 121-entity ecosystem (72 skills and 49 agents). It tracks metadata, priority levels, and test coverage.

### Key Registry Fields
*   **`spec`**: The relative path to the behavioral specification file.
*   **`priority`**: Categorization (critical, high, medium, low) used to determine test frequency.
*   **`category`**: Links the skill to a specific section in the `quality-rubric.md` (e.g., `gate`, `review`, `authoring`).
*   **Coverage Tracking**: Fields like `last_static`, `last_spec`, and `last_category_result` store the history of the skill's health.

Sources: [CCGS Skill Testing Framework/catalog.yaml:1-25]()

---

## Quality Rubric and Categories

The `quality-rubric.md` defines category-specific PASS/FAIL metrics. This ensures that a "Gate" skill is held to different standards than an "Analysis" or "Authoring" skill.

### Category-Specific Metrics

| Category | Purpose | Key Metrics |
| :--- | :--- | :--- |
| **`gate`** | Control phase transitions | G1: Reads review-mode; G2: Spawns 4 directors in `full` mode; G5: No auto-advance. |
| **`review`** | Document validation | R1: Read-only enforcement; R2: 8-section GDD check; R3: Correct verdict vocabulary. |
| **`authoring`** | Content creation | A1: Section-by-section cycle; A2: "May I write" per section; A5: Skeleton-first. |
| **`readiness`** | Story/QA gating | RD1: Multi-dimensional check; RD2: 3-tier verdict hierarchy; RD4: Director gate integration. |
| **`pipeline`** | Artifact generation | P1: Schema compliance; P3: "May I write" per artifact; P5: Reads GDD before writing. |

Sources: [CCGS Skill Testing Framework/quality-rubric.md:14-106]()

---

## Behavioral Spec Format

Each skill has a dedicated spec file (e.g., `skills/utility/adopt.md`) that defines how it should behave under specific project conditions.

### Spec File Structure
1.  **Skill Summary**: High-level purpose and director gate expectations.
2.  **Static Assertions**: List of structural requirements (e.g., "Contains severity tier keywords").
3.  **Test Cases**: Detailed scenarios including:
    *   **Fixture**: The assumed state of the filesystem (e.g., "GDD missing sections").
    *   **Expected Behavior**: Step-by-step logic the skill must follow.
    *   **Assertions**: Specific checkboxes Claude must verify during a `/skill-test spec` run.

**Behavioral Mapping: Spec to Code**
```mermaid
classDiagram
    class SkillFile {
        +String name
        +List allowed_tools
        +List phases
        +checkProtocol()
    }
    class SpecFile {
        +List static_assertions
        +List test_cases
        +Fixture state
    }
    class CatalogEntry {
        +Path spec_path
        +String priority
        +String category
    }
    class QualityRubric {
        +List category_metrics
    }

    SkillFile <.. SpecFile : "Validates Logic"
    CatalogEntry o-- SpecFile : "Registers"
    QualityRubric ..> SkillFile : "Evaluates Category"
```
Sources: [CCGS Skill Testing Framework/skills/utility/adopt.md:1-36](), [CCGS Skill Testing Framework/skills/utility/smoke-check.md:1-38]()

---

## Implementation Details

### Static Mode (Structural Linter)
The `static` mode runs 7 automated checks against the skill's `SKILL.md` file:
1.  **Frontmatter**: Verifies `name`, `description`, `argument-hint`, etc.
2.  **Phases**: Ensures ≥2 numbered phase headings.
3.  **Verdicts**: Checks for keywords like `PASS`, `FAIL`, or `APPROVED`.
4.  **Collaborative Protocol**: Scans for "May I write" or "AskUserQuestion" language, especially if the `Write` tool is allowed.
5.  **Handoff**: Checks for recommended next steps.
6.  **Complexity**: Validates that `context: fork` skills have ≥5 phases.
7.  **Arguments**: Cross-references `argument-hint` with the "Parse Arguments" phase.

Sources: [.claude/skills/skill-test/SKILL.md:41-99]()

### Spec Mode (Behavioral Verifier)
Unlike code-based unit tests, `spec` mode uses Claude's reasoning to evaluate if the skill's instructions would satisfy the assertions given a specific fixture.
*   **Step 1**: Locates files via `catalog.yaml`.
*   **Step 2**: Reads the skill and spec.
*   **Step 3**: For each test case, Claude simulates the skill's execution against the fixture and marks assertions as `PASS`, `PARTIAL`, or `FAIL`.

Sources: [.claude/skills/skill-test/SKILL.md:137-171]()

### Protocol Compliance
All specs include a "Protocol Compliance" section to enforce the template's core philosophy:
*   **Ask-Before-Write**: Use of `AskUserQuestion` or "May I write" before any filesystem modification.
*   **No Auto-Creation**: Preventing skills from creating files without explicit user approval.
*   **Verdict Vocabulary**: Ensuring consistency in output (e.g., `/smoke-check` must use `PASS`, `PASS WITH WARNINGS`, or `FAIL`).

Sources: [CCGS Skill Testing Framework/skills/utility/smoke-check.md:173-182](), [.claude/skills/skill-test/SKILL.md:70-76]()

---

# Page: Running Tests and Improving Skills

# Running Tests and Improving Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/docs/templates/skill-test-spec.md
- .claude/hooks/validate-skill-change.sh
- .claude/skills/skill-test/SKILL.md
- [CCGS Skill Testing Framework/CLAUDE.md](CCGS Skill Testing Framework/CLAUDE.md)
- [CCGS Skill Testing Framework/README.md](CCGS Skill Testing Framework/README.md)

</details>



The CCGS Skill Testing Framework provides a self-contained quality assurance infrastructure designed to validate the structural integrity and behavioral correctness of the 72 slash commands (skills) and 49 agents within the system. Unlike standard game tests, these tests evaluate the **instructions and logic** of the framework itself to ensure they remain compliant with the Collaborative Protocol and technical standards.

The framework is located in the `CCGS Skill Testing Framework/` directory. It is optional and can be removed without affecting the core functionality of the studio, though doing so disables advanced self-improvement loops [CCGS Skill Testing Framework/README.md:6-9]().

## Testing Architecture

The framework operates by bridging natural language instructions found in `.claude/skills/` with formal behavioral specifications and quality rubrics.

### System Components and Data Flow

The following diagram illustrates how the `/skill-test` command interacts with the various registry and specification files to produce a test verdict.

**Figure 1: Skill Testing Data Flow**
```mermaid
graph TD
    User["User"] -- "/skill-test [mode]" --> SkillTest[".claude/skills/skill-test/SKILL.md"]
    
    subgraph "Registry & Rubrics"
        Catalog["CCGS Skill Testing Framework/catalog.yaml"]
        Rubric["CCGS Skill Testing Framework/quality-rubric.md"]
    end

    subgraph "Skill Definition"
        SkillFile[".claude/skills/[name]/SKILL.md"]
    end

    subgraph "Specifications"
        SpecFile["CCGS Skill Testing Framework/skills/[category]/[name].md"]
    end

    SkillTest -- "Reads Registry" --> Catalog
    SkillTest -- "Reads Definition" --> SkillFile
    
    SkillTest -- "Mode: static" --> StaticCheck["7 Structural Checks"]
    SkillTest -- "Mode: spec" --> SpecEval["Behavioral Assertion Check"]
    SkillTest -- "Mode: category" --> RubricMatch["Category Metric Match"]
    
    SpecEval -- "Reads Spec" --> SpecFile
    RubricMatch -- "Reads Rubric" --> Rubric
    
    StaticCheck -- "Verdict" --> Report["Test Report & catalog.yaml update"]
    SpecEval -- "Verdict" --> Report
    RubricMatch -- "Verdict" --> Report
    Report -- "Displays" --> User
```
**Sources:** [.claude/skills/skill-test/SKILL.md:9-22](), [CCGS Skill Testing Framework/README.md:15-47](), [CCGS Skill Testing Framework/CLAUDE.md:8-16]()

## Test Modes and Execution

The `/skill-test` skill supports four distinct modes of evaluation, ranging from low-cost structural linting to high-reasoning behavioral verification.

### 1. Static Mode (`/skill-test static`)
A structural linter that performs 7 compliance checks on the `SKILL.md` file [/.claude/skills/skill-test/SKILL.md:19]().

| Check | Requirement | Failure Condition |
|-------|-------------|-------------------|
| **1. Frontmatter** | Must contain `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools` | Any field missing [/.claude/skills/skill-test/SKILL.md:45-53]() |
| **2. Phases** | Must have ≥2 numbered phase headings (e.g., `## Phase 1`) | Fewer than 2 headings [/.claude/skills/skill-test/SKILL.md:55-61]() |
| **3. Verdicts** | Must contain keywords like `PASS`, `FAIL`, `APPROVED`, or `READY` | No keywords found [/.claude/skills/skill-test/SKILL.md:63-67]() |
| **4. Protocol** | Must include "May I write" or "approval" language | `Write` tool allowed but no protocol language [/.claude/skills/skill-test/SKILL.md:69-77]() |
| **5. Handoff** | Must end with a recommended next action or follow-up skill | No follow-up section (Warning) [/.claude/skills/skill-test/SKILL.md:78-85]() |
| **6. Context** | `context: fork` skills must have ≥5 phases | `fork` set but <5 phases (Warning) [/.claude/skills/skill-test/SKILL.md:86-92]() |
| **7. Arguments** | `argument-hint` must be non-empty and match Phase 1 logic | Empty hint or mismatch [/.claude/skills/skill-test/SKILL.md:93-98]() |

### 2. Spec Mode (`/skill-test spec`)
A behavioral verifier that evaluates a skill against its specific test cases defined in `CCGS Skill Testing Framework/skills/`. It performs a reasoning check to see if the skill's instructions would satisfy the assertions given a specific "Fixture" (assumed project state) [/.claude/skills/skill-test/SKILL.md:137-165]().

### 3. Category Mode (`/skill-test category`)
Evaluates a skill against its category-specific metrics defined in `quality-rubric.md`. For example, `gate` skills are checked for "no auto-advance" logic, while `authoring` skills are checked for "skeleton-first" drafting [CCGS Skill Testing Framework/README.md:92-102]().

### 4. Audit Mode (`/skill-test audit`)
Generates a coverage report showing all 72 skills and 49 agents, their associated spec paths, last test dates, and results [/.claude/skills/skill-test/SKILL.md:35]().

**Sources:** [/.claude/skills/skill-test/SKILL.md:17-35](), [CCGS Skill Testing Framework/README.md:55-80]()

## The Skill Improvement Loop

The `/skill-improve` command automates the "Test → Diagnose → Fix" cycle. This is the primary tool for maintaining the quality of the studio's internal logic.

**Figure 2: /skill-improve Logic Flow**
```mermaid
stateDiagram-v2
    [*] --> RunTest: "/skill-improve [name]"
    RunTest --> Diagnose: Test Fails (Static or Spec)
    Diagnose --> ProposeFix: Identify logic/protocol gap
    ProposeFix --> ApplyFix: Rewrite SKILL.md
    ApplyFix --> Retest: Run /skill-test again
    Retest --> Keep: PASS
    Retest --> Revert: FAIL (Retry or abort)
    Keep --> UpdateCatalog: Update last_test in catalog.yaml
    UpdateCatalog --> [*]
```
**Sources:** [CCGS Skill Testing Framework/CLAUDE.md:77-80](), [CCGS Skill Testing Framework/README.md:82-86]()

## Validation Hooks

To prevent the introduction of non-compliant skills, the system includes a `validate-skill-change.sh` hook. This hook is triggered automatically whenever a file within `.claude/skills/` is modified [/.claude/hooks/validate-skill-change.sh:1-4]().

- **Trigger:** `PostToolUse` for `Write` or `Edit` tools [/.claude/hooks/validate-skill-change.sh:8-9]().
- **Action:** Identifies the modified skill and advises the user to run `/skill-test static [name]` [/.claude/hooks/validate-skill-change.sh:35-37]().
- **Severity:** Advisory only (non-blocking, exit 0) [/.claude/hooks/validate-skill-change.sh:5-6]().

## Creating New Test Specs

When adding new skills or agents to the framework, developers should follow the standard spec template to ensure they can be audited.

1. **Template:** Use `CCGS Skill Testing Framework/templates/skill-test-spec.md` [CCGS Skill Testing Framework/README.md:131-134]().
2. **Registration:** Add the skill and its spec path to `CCGS Skill Testing Framework/catalog.yaml` [CCGS Skill Testing Framework/README.md:135]().
3. **Verification:** Run `/skill-test spec [name]` to ensure the new spec is valid [CCGS Skill Testing Framework/README.md:136]().

**Sources:** [/.claude/docs/templates/skill-test-spec.md:1-97](), [CCGS Skill Testing Framework/README.md:121-138]()

---

# Page: Contributing and Community

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/FUNDING.yml
- .github/ISSUE_TEMPLATE/bug_report.md
- .github/ISSUE_TEMPLATE/feature_request.md
- .github/PULL_REQUEST_TEMPLATE.md

</details>



The **Claude Code Game Studios** template is a community-driven framework designed to evolve alongside the capabilities of Claude Code and the needs of game developers. Contributing to this project involves maintaining the rigorous standards of the agent hierarchy, the collaborative protocol, and the automation hooks that ensure project integrity.

This section outlines how developers and designers can contribute to the template itself, report issues, propose new features, and support the ongoing development of the studio.

### Community Contribution Overview

The following diagram illustrates the workflow for contributing to the template, from identifying an improvement to the final integration via the pull request pipeline.

**Template Contribution Pipeline**
```mermaid
graph TD
    "User" -- "Identifies Bug/Need" --> "GitHub_Issues"
    "GitHub_Issues" -- "bug_report.md" --> "Fix_Implementation"
    "GitHub_Issues" -- "feature_request.md" --> "IMPROVEMENTS_PROPOSAL"
    "IMPROVEMENTS_PROPOSAL" -- "Community Feedback" --> "Fix_Implementation"
    "Fix_Implementation" -- "PULL_REQUEST_TEMPLATE.md" --> "Validation_Checks"
    "Validation_Checks" -- "Approval" --> "Main_Template"

    subgraph "Validation_Checks"
        "Collaborative_Protocol_Check"["Collaborative Protocol Check"]
        "POSIX_Compliance"["POSIX grep -E Compliance"]
        "Documentation_Sync"["Documentation Sync"]
    end
```
Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-50](), [.github/ISSUE_TEMPLATE/feature_request.md:1-41](), [.github/PULL_REQUEST_TEMPLATE.md:1-28]()

---

## Issue and PR Templates

Standardized communication ensures that every bug report and feature request contains the technical context necessary for the maintainers to act. The repository utilizes specific GitHub templates to categorize and triage community input.

*   **Bug Reports**: Used when a skill, agent, or hook fails to perform as expected. Requires environment details (OS, Shell, Node.js version) and specific steps to reproduce the failure within a Claude Code session [[.github/ISSUE_TEMPLATE/bug_report.md:9-35]]().
*   **Feature Requests**: Used for proposing new agents, slash commands, or automation hooks. Proposals are evaluated based on their alignment with the 3-tier agent model and the collaborative protocol [[.github/ISSUE_TEMPLATE/feature_request.md:13-33]]().
*   **Pull Requests**: Every PR must satisfy a technical checklist, including POSIX compliance for shell scripts (using `grep -E`) and ensuring no hardcoded paths are introduced [[.github/PULL_REQUEST_TEMPLATE.md:20-28]]().

For details, see [Issue and PR Templates](#9.1).

**Sources:**
- [.github/ISSUE_TEMPLATE/bug_report.md:1-50]()
- [.github/ISSUE_TEMPLATE/feature_request.md:1-41]()
- [.github/PULL_REQUEST_TEMPLATE.md:1-28]()

---

## Funding and Improvements

The evolution of the template is guided by a formal improvement process and supported by community contributions.

*   **Improvements Proposal**: Major changes to the core architecture or the introduction of complex new subsystems follow the process outlined in `docs/IMPROVEMENTS-PROPOSAL.md`. This ensures that new features do not break the "Question → Options → Decision" loop fundamental to the studio's design.
*   **Sponsorship**: The project accepts funding via GitHub Sponsors and Buy Me a Coffee to support the maintenance of the 49-agent roster and the engine-specific reference documentation [[.github/FUNDING.yml:1-2]]().

For details, see [Funding and Improvements](#9.2).

**Sources:**
- [.github/FUNDING.yml:1-3]()
- [docs/IMPROVEMENTS-PROPOSAL.md]() *(referenced)*

---

## Contribution Standards Table

When contributing code or configuration to the template, the following standards must be adhered to:

| Category | Requirement | Code Reference |
| :--- | :--- | :--- |
| **Scripts** | Must use `grep -E` (POSIX) and fail gracefully if `jq` is missing | [.github/PULL_REQUEST_TEMPLATE.md:26-26]() |
| **Agents** | Must include a "Collaboration Protocol" section in their prompt | [.github/PULL_REQUEST_TEMPLATE.md:23-23]() |
| **Skills** | Must follow the `.claude/skills/<name>/SKILL.md` structure | [.github/PULL_REQUEST_TEMPLATE.md:24-24]() |
| **Portability** | No platform-specific assumptions (Windows/macOS/Linux) | [.github/PULL_REQUEST_TEMPLATE.md:27-27]() |
| **Documentation** | Roster and reference docs must be updated with every change | [.github/PULL_REQUEST_TEMPLATE.md:25-25]() |

**Sources:**
- [.github/PULL_REQUEST_TEMPLATE.md:20-28]()

---

# Page: Issue and PR Templates

# Issue and PR Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/FUNDING.yml
- .github/ISSUE_TEMPLATE/bug_report.md
- .github/ISSUE_TEMPLATE/feature_request.md
- .github/PULL_REQUEST_TEMPLATE.md

</details>



This page documents the standardized formats for reporting bugs, requesting features, and submitting code changes to the Claude Code Game Studios template. These templates ensure that contributions align with the project's multi-agent architecture and collaborative protocols.

## GitHub Issue Templates

The repository utilizes structured issue templates to capture technical metadata required to debug LLM-driven workflows or evaluate new system capabilities.

### Bug Report Template
The Bug Report template focuses on the intersection of the local environment and the Claude Code execution state. Because this project relies on shell hooks and specific CLI versions, environment details are mandatory.

| Section | Description | Code Reference |
|:---|:---|:---|
| **Steps to Reproduce** | Sequence of slash commands or agent triggers leading to the error. | [.github/ISSUE_TEMPLATE/bug_report.md:13-18]() |
| **Environment** | OS, Shell, Claude Code version, Node.js version, and dependency checks (`jq`, `Python`). | [.github/ISSUE_TEMPLATE/bug_report.md:28-35]() |
| **Affected Component** | Categorization into Agent, Skill, Hook, Rule, Template, or Documentation. | [.github/ISSUE_TEMPLATE/bug_report.md:37-45]() |

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-50]()

### Feature Request Template
Feature requests are evaluated based on their impact on the 49-agent hierarchy and the efficiency of the production pipeline.

*   **Type Selection**: Users must specify if the request adds a new agent, skill, hook, rule, or template [.github/ISSUE_TEMPLATE/feature_request.md:13-21]().
*   **Architectural Detail**: Requests for new agents must define the domain, tier (Tier 1-3), and available tools [.github/ISSUE_TEMPLATE/feature_request.md:30-32]().

**Sources:** [.github/ISSUE_TEMPLATE/feature_request.md:1-41]()

## Pull Request Template

The Pull Request (PR) template enforces the project's technical standards, specifically focusing on the portability of shell scripts and the adherence to the multi-agent collaboration model.

### PR Requirements Checklist
The checklist ensures that new contributions do not break the "Natural Language to Code" flow or introduce platform-specific regressions.

*   **Collaboration Protocol**: New agents must include the standardized Collaboration Protocol section in their definition [.github/PULL_REQUEST_TEMPLATE.md:23-23]().
*   **Skill Structure**: Skills must follow the subdirectory format: `.claude/skills/<name>/SKILL.md` [.github/PULL_REQUEST_TEMPLATE.md:24-24]().
*   **Compatibility**: Hooks must use POSIX-compliant `grep -E` and fail gracefully if optional dependencies like `jq` or `python` are missing [.github/PULL_REQUEST_TEMPLATE.md:26-26]().
*   **Pathing**: No hardcoded paths or platform-specific assumptions (e.g., Windows-only paths) are permitted [.github/PULL_REQUEST_TEMPLATE.md:27-27]().

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1-28]()

## Data Flow: From Issue to Implementation

The following diagram illustrates how the information captured in the templates maps to the specific code entities within the studio architecture.

**Template Data Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space (Templates)"
        [BugReport] --> [AffectedComponent]
        [FeatureRequest] --> [ProposedSolution]
        [PRTemplate] --> [Checklist]
    end

    subgraph "Code Entity Space (.claude/)"
        [AffectedComponent] -- "Agent" --> [AgentDefinition]
        [AffectedComponent] -- "Skill" --> [SkillFile]
        [ProposedSolution] -- "New Hook" --> [AutomationHook]
        [Checklist] -- "POSIX Compliance" --> [ShellScripts]
    end

    [AgentDefinition] --> [".claude/rules/"]
    [SkillFile] --> [".claude/skills/"]
    [AutomationHook] --> [".claude/settings.json"]
    [ShellScripts] --> ["scripts/hooks/"]
```
**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:37-45](), [.github/ISSUE_TEMPLATE/feature_request.md:27-33](), [.github/PULL_REQUEST_TEMPLATE.md:24-27]()

## Structural Enforcement

The PR template enforces a specific directory structure and behavioral standard for new features to ensure the Claude Code CLI can discover and execute them correctly.

**PR Validation Logic**
```mermaid
graph TD
    [PR_Submission] --> [Check_Type]
    
    subgraph "Validation Logic"
        [Check_Type] -- "New Skill" --> [Verify_Path]
        [Verify_Path] -- "Matches" --> [".claude/skills/<name>/SKILL.md"]
        [Check_Type] -- "New Agent" --> [Verify_Protocol]
        [Verify_Protocol] -- "Contains" --> [Collaboration_Protocol_Section]
        [Check_Type] -- "Hook/Rule" --> [Verify_Compatibility]
        [Verify_Compatibility] -- "Check" --> [POSIX_Grep_E]
    end

    [Verify_Path] --> [Approval]
    [Verify_Protocol] --> [Approval]
    [Verify_Compatibility] --> [Approval]
```
**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:23-27]()

## Funding and Support

The project supports several funding platforms for contributors and users who wish to support the template's development.

*   **GitHub Sponsors**: Donchitos [.github/FUNDING.yml:1-1]()
*   **Buy Me a Coffee**: donchitos3 [.github/FUNDING.yml:2-2]()

**Sources:** [.github/FUNDING.yml:1-2]()

---

# Page: Funding and Improvements

# Funding and Improvements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/FUNDING.yml
- .github/ISSUE_TEMPLATE/bug_report.md
- .github/ISSUE_TEMPLATE/feature_request.md
- .github/PULL_REQUEST_TEMPLATE.md

</details>



The Claude Code Game Studios (CCGS) project is an open-source framework designed to facilitate complex game development through a structured multi-agent hierarchy. To maintain the quality of the 49-agent roster, the 72 slash commands, and the extensive engine-specific documentation, the project utilizes a formal funding model and a structured proposal process for template evolution.

## Funding Configuration

The project supports development through community contributions. The funding configuration is centralized in the `.github/` directory, allowing users and organizations to support the maintenance of the template, the update of engine-specific knowledge bases (Godot, Unity, UE5), and the expansion of the agent skill sets.

### Supported Platforms
Currently, the system is configured to support the following platforms:

| Platform | Identifier | Status |
| :--- | :--- | :--- |
| **GitHub Sponsors** | `Donchitos` | Active |
| **Buy Me a Coffee** | `donchitos3` | Active |

The configuration for these platforms is managed via the `FUNDING.yml` file, which integrates directly with the GitHub repository interface to display a "Sponsor" button.

### Implementation Details
The funding metadata is defined in the standard GitHub metadata format:
```yaml
github: Donchitos
buy_me_a_coffee: donchitos3
```

**Sources:**
- [.github/FUNDING.yml:1-3]()

---

## Improvements Proposal Process

To ensure that the template evolves in a stable and backwards-compatible manner, all significant changes follow a structured contribution workflow. This process is initiated through GitHub issue templates and pull requests, serving as the bridge between "Natural Language Needs" (community feedback) and "Code Entity Implementation" (updates to rules, skills, or templates).

### The Proposal Lifecycle
The following diagram illustrates how a community suggestion or a technical gap transforms into a permanent part of the studio template.

**Diagram: Improvement Data Flow (Natural Language to Code)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Feedback / Issue"] -- "Categorized via" --> B["feature_request.md"]
        B -- "Defined as" --> C["Proposed Solution"]
    end

    subgraph "Technical Validation"
        C -- "Submitted as" --> D["PULL_REQUEST_TEMPLATE.md"]
        D -- "Requires" --> E["Testing in Claude Code"]
    end

    subgraph "Code Entity Space"
        E -- "Updates" --> F[".claude/rules/"]
        E -- "Refines" --> G[".claude/skills/NAME/SKILL.md"]
        E -- "Expands" --> H["docs/engine-reference/"]
    end

    F -- "Enforced by" --> I["Claude Agent"]
    G -- "Executed as" --> I
    H -- "Informs" --> I
```

### Key Components of an Improvement
When proposing an improvement to the template, the following code entities are typically affected:

1.  **Rule Evolution**: Modifications to the path-scoped rules in `.claude/rules/` to incorporate new coding standards or architectural patterns.
2.  **Skill Expansion**: Implementation of new slash commands or enhancement of existing ones. New skills must follow the subdirectory format: `.claude/skills/<name>/SKILL.md` [.github/PULL_REQUEST_TEMPLATE.md:24-24]().
3.  **Engine Knowledge Updates**: Updating the subsystem modules within `docs/engine-reference/` to reflect new engine releases.
4.  **Hook Logic**: New hooks must use POSIX-compliant `grep -E` and fail gracefully without dependencies like `jq` or `python` [.github/PULL_REQUEST_TEMPLATE.md:26-26]().

**Sources:**
- [.github/ISSUE_TEMPLATE/feature_request.md:1-41]()
- [.github/PULL_REQUEST_TEMPLATE.md:1-28]()
- [.github/FUNDING.yml:1-3]()

---

## Community-Driven Template Evolution

The "Claude Code Game Studios" template evolves based on the collective experience of developers. Feedback loops are integrated into the system to capture where agents succeed or fail in their specialized roles, categorized by specific templates for bug reports and features.

### Feedback Integration Map
The system maps community feedback to specific technical layers to ensure the agents remain effective "Directors," "Leads," and "Specialists."

**Diagram: Feedback to Agent Hierarchy Mapping**
```mermaid
graph LR
    subgraph "Community Input"
        Bug["bug_report.md"]
        Feat["feature_request.md"]
    end

    subgraph "System Layers"
        T1["Tier 1: Directors"]
        T2["Tier 2: Leads"]
        T3["Tier 3: Specialists"]
    end

    subgraph "File Entities"
        Rules[".claude/rules/*.md"]
        Skills[".claude/skills/"]
        Templates[".claude/docs/templates/"]
    end

    Bug -- "Fixes" --> T3
    Feat -- "Enhances" --> T1
    Feat -- "Enhances" --> T2

    T1 -- "Updates" --> Templates
    T2 -- "Updates" --> Rules
    T3 -- "Updates" --> Skills
```

### Contribution Guidelines
Users wishing to contribute to the core template are encouraged to:
1.  **Sponsor the Project**: Use the links in `.github/FUNDING.yml` to support ongoing maintenance [.github/FUNDING.yml:1-2]().
2.  **Report Bugs**: Use `bug_report.md` to document the environment (OS, Shell, Node version) and steps to reproduce the issue [.github/ISSUE_TEMPLATE/bug_report.md:9-36]().
3.  **Submit Pull Requests**: Ensure all new agents include the "Collaboration Protocol" section and that reference docs (agent-roster, skills-reference) are updated [.github/PULL_REQUEST_TEMPLATE.md:23-25]().

**Sources:**
- [.github/FUNDING.yml:1-3]()
- [.github/ISSUE_TEMPLATE/bug_report.md:1-50]()
- [.github/ISSUE_TEMPLATE/feature_request.md:1-41]()
- [.github/PULL_REQUEST_TEMPLATE.md:1-28]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/agents/godot-csharp-specialist.md
- .claude/docs/director-gates.md
- .claude/docs/quick-start.md
- .claude/docs/skills-reference.md
- .claude/docs/workflow-catalog.yaml
- .claude/skills/adopt/SKILL.md
- .claude/skills/content-audit/SKILL.md
- .claude/skills/create-control-manifest/SKILL.md
- .claude/skills/create-epics/SKILL.md
- .claude/skills/create-stories/SKILL.md
- .claude/skills/gate-check/SKILL.md
- .claude/skills/milestone-review/SKILL.md
- .claude/skills/playtest-report/SKILL.md
- .claude/skills/setup-engine/SKILL.md
- .claude/skills/sprint-plan/SKILL.md
- .claude/skills/story-done/SKILL.md
- .claude/skills/story-readiness/SKILL.md
- [CCGS Skill Testing Framework/CLAUDE.md](CCGS Skill Testing Framework/CLAUDE.md)
- [CCGS Skill Testing Framework/README.md](CCGS Skill Testing Framework/README.md)
- README.md
- UPGRADING.md
- docs/WORKFLOW-GUIDE.md
- docs/architecture/tr-registry.yaml

</details>



This page provides a comprehensive reference for the technical terms, organizational structures, and domain concepts used within the **Claude Code Game Studios** framework. It bridges natural language intent with specific code entities and file system structures.

## Core System Concepts

### Agent Hierarchy
The studio is organized into a three-tier model to simulate a professional game development environment. This hierarchy ensures separation of concerns, clear escalation paths, and model-appropriate task routing.
*   **Tier 1: Directors (Opus)**: High-level decision-makers focusing on vision (`creative-director`), technical architecture (`technical-director`), and project management (`producer`). [README.md:65-67](), [.claude/docs/quick-start.md:20-23]()
*   **Tier 2: Department Leads (Sonnet)**: Department heads who own specific domains (e.g., `game-designer`, `lead-programmer`, `qa-lead`). [README.md:69-72](), [.claude/docs/quick-start.md:25-27]()
*   **Tier 3: Specialists (Sonnet/Haiku)**: Hands-on contributors focused on specific implementation tasks (e.g., `gameplay-programmer`, `level-designer`, `qa-tester`). [README.md:74-82](), [.claude/docs/quick-start.md:29-30]()

**Sources:** [README.md:59-83](), [.claude/docs/quick-start.md:18-31]()

### Collaborative Protocol
A strict communication contract that prevents autonomous AI execution. Every task must follow the **Question → Options → Decision → Draft → Approval** loop. Agents are prohibited from writing files or committing code without explicit user consent via `AskUserQuestion` and `Write` tool permissions. [README.md:27-30](), [.claude/skills/setup-engine/SKILL.md:101-103]()

### Path-Scoped Rules
A system where coding standards and architectural constraints are automatically applied based on the file path being edited. Rules are defined in `.claude/rules/` and triggered by Claude Code's internal routing. [README.md:15-15](), [docs/WORKFLOW-GUIDE.md:135-139]()

---

## Technical Terminology & Domain Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ADR** | **Architecture Decision Record**. A document capturing a technical choice, its context, and consequences. Required for all Foundation/Core systems. | [.claude/skills/create-architecture/SKILL.md:1-10](), [.claude/skills/create-epics/SKILL.md:107-107]() |
| **Control Manifest** | A flat list of "programmer rules" generated from Accepted ADRs to ensure implementation follows architectural intent. | [.claude/skills/create-control-manifest/SKILL.md:1-10]() |
| **Director Gate** | A formal validation check where a Tier 1 agent (Director) reviews an artifact (e.g., `PR-SPRINT`, `QL-STORY-READY`). | [.claude/skills/sprint-plan/SKILL.md:175-177](), [.claude/skills/create-stories/SKILL.md:110-112]() |
| **Epic** | A named, bounded body of work mapping to one architectural module (e.g., `combat`, `inventory`). | [.claude/skills/create-epics/SKILL.md:12-14]() |
| **MDA Framework** | **Mechanics, Dynamics, Aesthetics**. A formal approach to game design used during brainstorming and GDD authoring. | [.claude/skills/setup-engine/SKILL.md:28-29](), [.claude/skills/playtest-report/SKILL.md:126-127]() |
| **Phase Gate** | A prescriptive check (`/gate-check`) that validates readiness to advance between the 7 development stages. | [.claude/skills/gate-check/SKILL.md:12-16]() |
| **Review Mode** | A setting (`full`, `lean`, `solo`) that determines which Director Gates are active during skills. | [.claude/skills/gate-check/SKILL.md:39-44](), [.claude/skills/story-done/SKILL.md:23-28]() |
| **TR-ID** | **Traceability ID**. A unique identifier (e.g., `TR-combat-001`) linking a GDD requirement to an ADR and a Story. | [.claude/skills/story-readiness/SKILL.md:113-121](), [.claude/skills/create-stories/SKILL.md:93-94]() |

**Sources:** [.claude/skills/gate-check/SKILL.md:12-44](), [.claude/skills/create-epics/SKILL.md:12-111](), [.claude/skills/story-done/SKILL.md:47-71]()

---

## Architecture Diagrams

### From Natural Language to Code Entities: The Phase Gate System
This diagram illustrates how a user's intent to advance the project triggers specific code entities and file system updates.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Are we ready for production?'"]
        Command["/gate-check production"]
    end

    subgraph "Code Entity Space (Validation)"
        direction TB
        GateSkill[".claude/skills/gate-check/SKILL.md"]
        StageFile["production/stage.txt"]
        ReviewMode["production/review-mode.txt"]
        
        CD_Gate["CD-PHASE-GATE"]
        TD_Gate["TD-PHASE-GATE"]
        PR_Gate["PR-PHASE-GATE"]
    end

    UserIntent --> Command
    Command --> GateSkill
    GateSkill -->|Reads| ReviewMode
    GateSkill -->|Spawns| CD_Gate
    GateSkill -->|Spawns| TD_Gate
    GateSkill -->|Spawns| PR_Gate
    
    CD_Gate -.->|Validates| GDD["design/gdd/*.md"]
    TD_Gate -.->|Validates| ADR["docs/architecture/*.md"]
    
    GateSkill -->|On PASS writes| StageFile
```
**Sources:** [.claude/skills/gate-check/SKILL.md:1-56](), [.claude/skills/gate-check/SKILL.md:125-131]()

### From Natural Language to Code Entities: Story Lifecycle
How a high-level requirement is decomposed into implementable code entities and verified.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserCmd["/create-stories combat"]
    end

    subgraph "Code Entity Space (Implementation)"
        LeadProg[".claude/agents/lead-programmer.md"]
        StoryFile["production/epics/combat/story-001.md"]
        DevStory[".claude/skills/dev-story/SKILL.md"]
        StoryDone[".claude/skills/story-done/SKILL.md"]
        TR_Registry["docs/architecture/tr-registry.yaml"]
    end

    UserCmd --> LeadProg
    LeadProg -->|Generates| StoryFile
    StoryFile -->|Includes| TR_ID["TR-combat-001"]
    TR_ID -->|Looked up in| TR_Registry
    
    StoryFile --> DevStory
    DevStory -->|Implements| Code["src/gameplay/combat.gd"]
    
    Code --> StoryDone
    StoryDone -->|Verifies ACs| StoryFile
    StoryDone -->|Updates Status| SprintStatus["production/sprint-status.yaml"]
```
**Sources:** [.claude/skills/create-stories/SKILL.md:1-100](), [.claude/skills/story-done/SKILL.md:11-156](), [.claude/skills/story-readiness/SKILL.md:59-71]()

---

## Production Stages (7)
The project progresses through these authoritative stages, tracked in `production/stage.txt`.

1.  **Concept**: Brainstorming and core identity. [gate-check:22]
2.  **Systems Design**: Mapping systems and GDD authoring. [gate-check:23]
3.  **Technical Setup**: Engine configuration and architecture. [gate-check:24]
4.  **Pre-Production**: Prototyping and vertical slice. [gate-check:25]
5.  **Production**: Feature development and sprint cycles. [gate-check:26]
6.  **Polish**: Performance, bugs, and playtesting. [gate-check:27]
7.  **Release**: Launch preparation and certification. [gate-check:28]

**Sources:** [.claude/skills/gate-check/SKILL.md:18-31](), [docs/WORKFLOW-GUIDE.md:143-203]()

---

## Engine Specialist Roster
The system includes dedicated specialists for three major engines. Configuration is handled via `/setup-engine`.

| Engine | Lead Agent | Sub-Specialists |
| :--- | :--- | :--- |
| **Godot 4** | `godot-specialist` | `godot-gdscript-specialist`, `godot-shader-specialist`, `godot-gdextension-specialist` |
| **Unity** | `unity-specialist` | `unity-dots-specialist`, `unity-shader-specialist`, `unity-addressables-specialist`, `unity-ui-specialist` |
| **Unreal 5** | `unreal-specialist` | `ue-gas-specialist`, `ue-blueprint-specialist`, `ue-replication-specialist`, `ue-umg-specialist` |

**Sources:** [README.md:85-94](), [.claude/docs/quick-start.md:56-69](), [.claude/skills/setup-engine/SKILL.md:67-96]()