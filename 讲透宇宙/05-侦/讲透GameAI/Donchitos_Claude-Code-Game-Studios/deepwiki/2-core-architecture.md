<!-- source: DeepWiki mcp.deepwiki.com · repo Donchitos/Claude-Code-Game-Studios · page 2 Core Architecture · fetched 2026-11-12 -->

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

