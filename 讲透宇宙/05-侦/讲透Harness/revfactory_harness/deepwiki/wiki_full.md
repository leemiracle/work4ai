# Page: Harness Overview

# Harness Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_JA.md](README_JA.md)
- [README_KO.md](README_KO.md)
- [index.html](index.html)
- [privacy.html](privacy.html)

</details>



Harness is the **Team-Architecture Factory** for Claude Code [README.md:20-24](). It operates at the **L3 Meta-Factory** layer of the ecosystem, meaning it is a tool designed to generate other harnesses rather than being a single-purpose automation script [README.md:30-32]().

### What is Harness?

Harness leverages Claude Code's agent team system to decompose complex tasks into coordinated teams of specialized agents [README.md:28](). By saying **"build a harness for this project"**, the plugin analyzes your domain and automatically generates agent definitions (`.claude/agents/`) and skills (`.claude/skills/`) based on one of six pre-defined architectural patterns [README.md:24-28]().

### The "Harness" Concept

In this ecosystem, a "Harness" is a tailored environment where specialized agents collaborate. Harness (the factory) uses a **Harness Evolution Mechanism** to improve its output: it captures the "delta" between an initial generated architecture and the final version used in a successful project, feeding those improvements back into the factory for future generations [README.md:61-74]().

#### Bridging Natural Language to Code Entities

The following diagram shows how a high-level domain description is transformed into concrete code entities within the Claude Code environment.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'Build a harness for full-stack web development'"]
    end

    subgraph "Harness Factory [L3 Layer]"
        SKILL["skills/harness/SKILL.md (6-Phase Workflow)"]
        Patterns["references/agent-design-patterns.md"]
    end

    subgraph "Code Entity Space (Generated)"
        AgentMD[".claude/agents/frontend_dev.md"]
        SkillMD[".claude/skills/deploy_site/SKILL.md"]
        Config["CLAUDE.md (Harness Pointers)"]
    end

    Input -->|"Triggers Meta-Skill"| SKILL
    SKILL -->|"Selects Pattern"| Patterns
    SKILL -->|"Writes Agent Definitions"| AgentMD
    SKILL -->|"Writes Logic"| SkillMD
    SKILL -->|"Registers Pointers"| Config
```
**Sources:** [README.md:24-32](), [README.md:78-90](), [CHANGELOG.md:30-33]()

---

### Core Components

Harness is built upon a structured methodology for agentic orchestration:

1.  **6-Phase Workflow**: A lifecycle that guides the transformation from a domain sentence to a validated team (Analysis, Design, Agent Gen, Skill Gen, Integration, and Validation) [README.md:78-90]().
2.  **Architecture Patterns**: Six coordination models including Pipeline, Fan-out/Fan-in, Expert Pool, Producer-Reviewer, Supervisor, and Hierarchical Delegation [README.md:55-56]().
3.  **Execution Modes**: Flexible deployment via `Agent Teams` (TeamCreate/SendMessage), `Subagents` (Agent tool), or `Hybrid` modes [README.md:142-147](), [CHANGELOG.md:37-38]().
4.  **Progressive Disclosure**: A context-management pattern for skills that splits information into metadata, core logic, and external references to keep agent context windows lean [README.md:57](), [CHANGELOG.md:86]().

**System Architecture & Data Flow**
```mermaid
graph LR
    subgraph "Claude Code Plugin System"
        Plugin["plugin.json (Manifest)"]
        Market["marketplace.json"]
    end

    subgraph "Harness Meta-Skill"
        Main["SKILL.md (Orchestrator)"]
        Guides["references/*.md (Guides & Templates)"]
    end

    subgraph "Filesystem Output"
        Agents[".claude/agents/"]
        Skills[".claude/skills/"]
        Workspace["_workspace/ (Audit/Logs)"]
    end

    Plugin -->|"Defines"| Main
    Main -->|"Uses"| Guides
    Main -->|"Generates"| Agents
    Main -->|"Generates"| Skills
    Main -->|"Logs Deltas"| Workspace
```
**Sources:** [.claude-plugin/plugin.json:1-25](), [README.md:113-130](), [CHANGELOG.md:10]()

---

### Installation & Setup

Harness is currently at version **1.2.0** [README.md:6](). It can be installed through two primary methods:

*   **Marketplace**: Register the `revfactory` marketplace and install via `/plugin install harness@harness` [README.md:94-104]().
*   **Manual**: Copy the `skills/harness` directory directly into the global Claude Code skills path (`~/.claude/skills/harness/`) [README.md:106-111]().

**Note:** Usage of Agent Teams requires the `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` environment variable to be enabled.

For a step-by-step guide, see **[Getting Started & Installation](#1.1)**.

---

### Plugin Manifest & Distribution

The plugin is defined in `.claude-plugin/plugin.json` with a comprehensive set of keywords for discovery, including `harness-factory`, `team-architecture-factory`, and specific pattern names [CHANGELOG.md:23-24](). It is licensed under Apache 2.0 [README.md:7]().

For details on configuration and marketplace metadata, see **[Plugin Manifest & Distribution](#1.2)**.

---

### Use Cases

Harness is optimized for multi-agent collaboration in diverse fields:
*   **Software Engineering**: Parallel code review, full-stack development pipelines, and data pipeline design [README.md:182-187](), [README.md:201-205]().
*   **Content & Creative**: Webtoon production and YouTube content planning [README.md:188-199]().
*   **Research & Analysis**: Deep research with cross-validation and academic sourcing [README.md:176-181]().

**Sources:** [README.md:172-224](), [CHANGELOG.md:90-91]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)
- [docs/experimental-dependency.md](docs/experimental-dependency.md)
- [docs/quickstart.md](docs/quickstart.md)

</details>



This page provides a technical guide for installing and initializing **Harness**, the meta-skill for designing agent teams and skills within the Claude Code ecosystem. Harness automates the creation of specialized agent definitions and the hierarchical skill structures they require to perform complex, multi-agent tasks.

## Prerequisites

Before installation, ensure your environment meets the following requirements:

*   **Claude Code v2.x+**: Agent Teams functionality was introduced in version 2.0. Verify via `claude --version` [docs/quickstart.md:9-10]().
*   **Agent Teams Enabled**: Harness relies on the experimental agent team features. You must set the following environment variable in your shell configuration (e.g., `.bashrc` or `.zshrc`):
    `export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` [docs/quickstart.md:32-32]().

### Experimental Flag Dependency Rationale

Harness is built on top of the Claude Code **Agent Teams API**. Without the `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` flag, the system cannot access the necessary primitives for multi-agent orchestration [docs/experimental-dependency.md:11-13]().

| Primitive | Purpose | Flag Gated? |
| :--- | :--- | :--- |
| `TeamCreate` | Instantiates a multi-agent team with shared context | **Yes** |
| `SendMessage` | Routes messages between team members | **Yes** |
| `TaskCreate` | Spawns long-running subtasks inside a team | **Yes** |
| `Agent` tool | Single-agent dispatch | No (GA) |

**Sources:** [docs/experimental-dependency.md:15-20](), [README.md:10-10]()

---

## Installation Methods

Harness can be installed either via the Claude Code plugin marketplace or manually as a global skill.

### 1. Via Plugin Marketplace (Recommended)
This method allows for standardized version management via the `claude` CLI.

1.  **Add the Marketplace**:
    ```bash
    claude plugin marketplace add revfactory/harness
    ```
    *This registers the marketplace so Claude Code can discover plugins from `revfactory`* [docs/quickstart.md:19-22]().
2.  **Install the Plugin**:
    ```bash
    claude plugin install harness@harness
    ```
    *Installs the manifest defined in `plugin.json`* [.claude-plugin/plugin.json:1-31]().

**Sources:** [README.md:94-104](), [docs/quickstart.md:16-33]()

### 2. Manual Installation (Global Skill)
To install Harness as a global skill available across all projects without using the plugin manager:

```bash
# Copy the skills directory to the local Claude configuration
cp -r skills/harness ~/.claude/skills/harness
```

**Sources:** [README.md:106-111]()

---

## Technical Architecture & Data Flow

When Harness is triggered, it follows a 6-phase workflow to transform a natural language request into a structured "Code Entity Space" consisting of agent definitions and skill files.

### Natural Language to Code Entity Mapping

The following diagram illustrates how user intent is translated into specific filesystem artifacts and tool calls.

**Intent Translation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User_Prompt"["'build a harness for a fintech risk-assessment team'"]
    end

    subgraph "Harness Logic (SKILL.md)"
        "Phase_1"["Phase 1: Domain Analysis"]
        "Phase_2"["Phase 2: Team Architecture Design"]
        "Phase_3"["Phase 3: Agent Definition Generation"]
        "Phase_4"["Phase 4: Skill Generation"]
    end

    subgraph "Code Entity Space (Filesystem)"
        "Agent_MD"["'.claude/agents/risk-analyst.md'"]
        "Skill_MD"["'.claude/skills/risk-assessment/skill.md'"]
        "Ref_MD"["'.claude/skills/risk-assessment/references/*.md'"]
    end

    "User_Prompt" --> "Phase_1"
    "Phase_1" --> "Phase_2"
    "Phase_2" --> "Phase_3"
    "Phase_2" --> "Phase_4"
    
    "Phase_3" --> "Agent_MD"
    "Phase_4" --> "Skill_MD"
    "Skill_MD" -.-. "Ref_MD"
```
**Sources:** [README.md:78-90](), [docs/quickstart.md:48-59](), [skills/harness/SKILL.md:1-10]()

---

## Triggering the Meta-Skill

Harness functions as a "Meta-Factory" (L3) because its output is the creation of *other* agents and skills [README.md:30-36]().

### 5-Minute Quickstart Trigger
1.  **Generate**: Run `claude "build a harness for [your domain]"` [docs/quickstart.md:48-48]().
2.  **Verify**: Check that `.claude/agents/` and `.claude/skills/` contain 3–5 new files [docs/quickstart.md:68-70]().
3.  **Execute**: Run a task against the new team. Claude Code will automatically detect the agents in `.claude/agents/` and utilize the generated patterns [docs/quickstart.md:87-91]().

**System Initialization Sequence**
```mermaid
sequenceDiagram
    participant U as User
    participant C as Claude Code
    participant H as Harness (SKILL.md)
    participant FS as Filesystem (.claude/)

    U->>C: "Build a harness for [Domain]"
    C->>H: Invoke /harness:harness meta-skill
    Note over H: Phase 1-2: Domain Analysis & Team Design
    H->>FS: Create Agent Definitions (.claude/agents/*.md)
    H->>FS: Create Skills (.claude/skills/*/skill.md)
    Note over H: Phase 5-6: Orchestration & Validation
    H->>U: Report Harness Ready (3-5 agents created)
```
**Sources:** [README.md:132-141](), [docs/quickstart.md:45-64](), [skills/harness/SKILL.md:1-10]()

---

## Future Scenarios for the Experimental Dependency

As Harness depends on experimental APIs, the project maintains a roadmap for three potential upstream changes from Anthropic:

| Scenario | Trigger | Action |
| :--- | :--- | :--- |
| **A: GA Promotion** | Flag removed from Claude Code | Remove `export` requirements; update `plugin.json` bounds. |
| **B: Managed Agents** | Server-side execution GA | Re-position Harness as the design-time layer for Managed Agents. |
| **C: Breaking Change** | API signature mutation | Patch affected call sites within 24-72 hours. |

**Sources:** [docs/experimental-dependency.md:59-109]()

---

# Page: Plugin Manifest & Distribution

# Plugin Manifest & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)

</details>



This page details the configuration files and distribution mechanisms used by Harness to integrate with the Claude Code plugin ecosystem. It covers the structure of the plugin metadata, marketplace registration, and the synchronization of versioning across the project.

## Overview of Distribution Files

Harness relies on two primary JSON configuration files located in the `.claude-plugin/` directory to define its identity, capabilities, and marketplace presence. These files allow Claude Code to discover, install, and update the Harness meta-skill.

| File | Purpose | Key Content |
| :--- | :--- | :--- |
| `plugin.json` | Core plugin manifest | Canonical name, version, author, and detailed keywords for search. |
| `marketplace.json` | Marketplace discovery | Registry information, source location, and owner details. |

**Sources:**
- [.claude-plugin/plugin.json:1-31]()
- [.claude-plugin/marketplace.json:1-17]()

## Plugin Configuration (`plugin.json`)

The `plugin.json` file serves as the primary manifest for the Harness plugin. As of version 1.2.0, it positions Harness as a "team-architecture factory" [.claude-plugin/plugin.json:3-3](), moving beyond a simple orchestrator to a meta-factory for generating multi-agent systems.

### Metadata Fields
- **Name**: Identified as `harness` [.claude-plugin/plugin.json:2-2]().
- **Description**: Defines Harness as "The team-architecture factory for Claude Code" with support for six pre-defined patterns (Pipeline, Fan-out/Fan-in, Expert Pool, Producer-Reviewer, Supervisor, Hierarchical Delegation) [.claude-plugin/plugin.json:3-3]().
- **Keywords**: Expanded to 17 keywords including specific architecture patterns (e.g., `fan-out-fan-in`, `supervisor`) and category tags like `harness-factory` and `agent-scaffolding` [.claude-plugin/plugin.json:12-30]().
- **Version**: Synchronized at `1.2.0` [.claude-plugin/plugin.json:4-4]().

### Plugin Metadata Structure
The following diagram illustrates how the `plugin.json` data structure maps to the logical identity of the Harness system.

**Title: Harness Plugin Identity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Harness Factory'"]
        B["'Multi-Agent Architect'"]
    end

    subgraph "Code Entity Space (.claude-plugin/plugin.json)"
        direction LR
        JSON["plugin.json"]
        JSON --> NAME["name: 'harness'"]
        JSON --> DESC["description: 'team-architecture factory'"]
        JSON --> KEY["keywords: ['harness-factory', 'multi-agent', 'pipeline']"]
        JSON --> VER["version: '1.2.0'"]
    end

    A --- NAME
    B --- DESC
    B --- KEY
```
**Sources:**
- [.claude-plugin/plugin.json:1-31]()
- [CHANGELOG.md:23-24]()

## Marketplace Registration (`marketplace.json`)

The `marketplace.json` file acts as the registration entry for the Harness marketplace. It defines how the plugin is sourced and who the responsible entity is for its maintenance.

- **Owner**: The plugin is owned by `revfactory` [.claude-plugin/marketplace.json:3-7]().
- **Source**: The source is defined as `./`, indicating that the marketplace entry points to the current directory as the root of the plugin distribution [.claude-plugin/marketplace.json:11-11]().
- **Localization**: The description in `marketplace.json` includes Korean localization to support a broader developer base: "에이전트 팀 & 스킬 아키텍트..." [.claude-plugin/marketplace.json:12-12]().

### Discovery Flow
The diagram below shows how the Claude Code environment utilizes these files to register the Harness plugin.

**Title: Plugin Discovery and Registration Flow**
```mermaid
sequenceDiagram
    participant CC as "Claude Code CLI"
    participant MPJ as "marketplace.json"
    participant PJ as "plugin.json"
    
    CC->>MPJ: "Read 'harness-marketplace'"
    MPJ->>CC: "Return source path ('./')"
    CC->>PJ: "Load metadata from source path"
    PJ->>CC: "Return 'name': 'harness', 'version': '1.2.0'"
    CC->>CC: "Register Meta-skill in Local Registry"
```
**Sources:**
- [.claude-plugin/marketplace.json:1-17]()
- [.claude-plugin/plugin.json:1-31]()

## Versioning and Updates

Harness follows [Semantic Versioning](https://semver.org/) [CHANGELOG.md:3-3](). In version 1.2.1, a major synchronization effort was undertaken to resolve inconsistencies where the README, `marketplace.json`, and `plugin.json` had diverged [CHANGELOG.md:9-9]().

- **Current Version**: `1.2.0` is the canonical version used across all manifest files [CHANGELOG.md:21-22]().
- **Update Mechanism**: When a user installs or updates the plugin, Claude Code references the `repository` field in `plugin.json` [.claude-plugin/plugin.json:10-10]() to pull the latest manifests and associated skills.
- **Release Audit**: The project maintains a release audit to ensure tagged releases match the manifest versions [CHANGELOG.md:10-10]().

## Licensing

Harness is distributed under the **Apache License, Version 2.0** [.claude-plugin/plugin.json:11-11](). This license allows for redistribution and the creation of derivative works, provided that prominent notices of changes are included.

**Sources:**
- [.claude-plugin/plugin.json:11-11]()
- [CHANGELOG.md:1-5]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [skills/harness/SKILL.md](skills/harness/SKILL.md)

</details>



Harness is a meta-skill designed to architect domain-specific agent teams and their supporting skills within the Claude Code ecosystem. It functions by analyzing a user's project requirements and generating a structured environment consisting of specialized agent definitions and high-quality skills.

The system is built on the principle of separating **"Who"** (the Agent) from **"How"** (the Skill), enabling complex tasks to be decomposed into manageable, coordinated workflows [skills/harness/SKILL.md:161-165]().

### The Meta-Skill Concept

Harness lives at the **L3 Meta-Factory** layer—the layer that generates other harnesses rather than being one [README.md:32-36](). When triggered with commands like "build a harness for this project", it acts as an architect that builds a customized infrastructure of agents and skills tailored to the specific project domain [README.md:24-28]().

---

### The 6-Phase Workflow Lifecycle

Harness follows a standardized lifecycle to move from a natural language request to a fully functional, validated multi-agent team [README.md:78-90]().

| Phase | Name | Primary Objective | Key Output |
|:---|:---|:---|:---|
| **Phase 0** | **Status Audit** | Detect existing harness, drift, and route to New/Expand/Maintain [skills/harness/SKILL.md:18-26](). | Audit Report |
| **Phase 1** | **Domain Analysis** | Identify task types, tech stack, and user expertise level [skills/harness/SKILL.md:37-42](). | Project Context |
| **Phase 2** | **Team Architecture** | Select execution mode (Team/Subagent/Hybrid) and patterns [skills/harness/SKILL.md:44-72](). | Architecture Blueprint |
| **Phase 3** | **Agent Generation** | Define roles and protocols in `.claude/agents/` [skills/harness/SKILL.md:78-91](). | Agent Definitions |
| **Phase 4** | **Skill Generation** | Create "Pushy" descriptions and progressive disclosure skills [skills/harness/SKILL.md:101-160](). | `.claude/skills/` |
| **Phase 5** | **Orchestration** | Link agents via an Orchestrator skill and `CLAUDE.md` pointers [skills/harness/SKILL.md:169-212](). | Orchestrator Skill |
| **Phase 6** | **Validation** | Verify triggers and run comparative quality tests [skills/harness/SKILL.md:214-232](). | Test Reports |

For a detailed walkthrough of each phase, see [The 6-Phase Workflow](#2.1).

**Sources:** [skills/harness/SKILL.md:16-232](), [README.md:78-90]()

---

### Execution Modes

Harness supports three primary execution modes to balance collaboration overhead with task efficiency [skills/harness/SKILL.md:46-61]().

1.  **Agent Teams (Default):** Utilizes `TeamCreate`, `SendMessage`, and `TaskCreate`. This mode is preferred for 2+ agents requiring real-time collaboration and shared task tracking [skills/harness/SKILL.md:48-52]().
2.  **Subagents:** Utilizes the direct `Agent` tool invocation. Optimized for one-off tasks where results are simply returned to the main session [skills/harness/SKILL.md:53]().
3.  **Hybrid:** A v1.2.0 feature that mixes modes by phase (e.g., Subagents for parallel data collection, followed by an Agent Team for synthesis) [CHANGELOG.md:37-39](), [skills/harness/SKILL.md:54]().

#### Mode Selection Logic
The choice is governed by an **Expertise, Parallelism, Context, and Reusability** framework [skills/harness/SKILL.md:74-76](). All agents generated, regardless of mode, default to `model: "opus"` for maximum reasoning quality [skills/harness/SKILL.md:87]().

For details on decision trees and team reconstruction, see [Execution Modes: Agent Teams vs Subagents](#2.2).

**Sources:** [skills/harness/SKILL.md:46-61](), [CHANGELOG.md:37-41](), [README.md:142-148]()

---

### System Entity Mapping

The following diagram bridges the conceptual workflow to the specific code entities and tools used within the Harness environment.

**Harness System Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Build a harness for deep research'"]
    end

    subgraph "Code Entity Space (Harness Logic)"
        MetaSkill["SKILL.md (harness)"]
        DesignPatterns["agent-design-patterns.md"]
        OrchTemplate["orchestrator-template.md"]
    end

    subgraph "Claude Code Tool Space"
        TeamTool["TeamCreate / TaskCreate"]
        AgentTool["Agent (subagent_type)"]
        MsgTool["SendMessage"]
    end

    UserRequest --> MetaSkill
    MetaSkill --> DesignPatterns
    MetaSkill --> OrchTemplate
    
    OrchTemplate -- "Agent Teams Mode" --> TeamTool
    OrchTemplate -- "Subagent Mode" --> AgentTool
    TeamTool -.-> MsgTool
```
**Sources:** [skills/harness/SKILL.md:169-181](), [README.md:113-130](), [skills/harness/SKILL.md:46-61]()

---

### Generated Output Structure

Harness produces a standardized filesystem structure within the target project. This ensures that agents and skills are persistent across sessions and discoverable by the Claude Code environment [skills/harness/SKILL.md:78-83]().

**File Distribution Diagram**
```mermaid
graph DIR
    Root["Project Root /"]
    
    subgraph "Generated Infrastructure"
        ClaudeDir[".claude/"]
        AgentsDir["agents/"]
        SkillsDir["skills/"]
        ClaudeMd["CLAUDE.md"]
        
        AgentFile["{agent_name}.md"]
        SkillDir["{skill_name}/"]
        SkillFile["SKILL.md"]
        RefDir["references/"]
    end

    subgraph "Execution Workspace"
        WorkDir["_workspace/"]
        Artifacts["{phase}_{agent}_{artifact}.ext"]
    end

    Root --> ClaudeDir
    Root --> WorkDir
    Root --> ClaudeMd
    ClaudeDir --> AgentsDir
    ClaudeDir --> SkillsDir
    AgentsDir --> AgentFile
    SkillsDir --> SkillDir
    SkillDir --> SkillFile
    SkillDir --> RefDir
    WorkDir --> Artifacts
```

*   **`.claude/agents/`**: Contains markdown files defining the "Who"—persona, principles, and communication protocols [skills/harness/SKILL.md:91]().
*   **`.claude/skills/`**: Contains the "How"—logic, "pushy" descriptions, and progressive disclosure references [skills/harness/SKILL.md:103-116]().
*   **`CLAUDE.md`**: Stores "Harness Pointers" (trigger rules and change history) to ensure the orchestrator is re-triggered in new sessions [skills/harness/SKILL.md:13](), [CHANGELOG.md:30-33]().
*   **`_workspace/`**: A convention for storing intermediate artifacts to maintain an audit trail without polluting the main project tree [skills/harness/SKILL.md:243-247]().

For details on naming standards and YAML requirements, see [Generated Output Structure](#2.3).

**Sources:** [README.md:113-130](), [skills/harness/SKILL.md:78-116](), [CHANGELOG.md:30-33]()

---

# Page: The 6-Phase Workflow

# The 6-Phase Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [skills/harness/SKILL.md](skills/harness/SKILL.md)

</details>



This page provides a technical deep dive into the structured lifecycle used by the Harness meta-skill to design and deploy multi-agent systems. Harness operates through a strictly sequenced 6-phase workflow that transitions from high-level domain requirements to functional code entities, preceded by a "Phase 0" audit for existing environments.

## Workflow Overview

The Harness workflow is designed to decompose complex human intent into a coordinated team of specialized agents. Each phase produces specific artifacts within the `.claude/` directory of a project [README.md:113-130]().

### Workflow Execution Bridge
The following diagram maps the conceptual phases to the specific file types and directory structures they manage in the codebase.

**Diagram: Phase-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P0["Phase 0: Status Audit"]
        P1["Phase 1: Domain Analysis"]
        P2["Phase 2: Team Architecture Design"]
    end

    subgraph "Code Entity Space"
        P3["Phase 3: Agent Generation"] --> A1[".claude/agents/*.md"]
        P4["Phase 4: Skill Generation"] --> S1[".claude/skills/*/SKILL.md"]
        P5["Phase 5: Orchestration"] --> O1["orchestrator-template.md"]
        P6["Phase 6: Validation"] --> V1["_workspace/"]
    end

    P0 -.->|"Audit Results"| P1
    P1 -.->|"Context"| P2
    P2 -.->|"Pattern Selection"| P3
    P3 -.->|"Role Assignment"| P4
    P4 -.->|"Tooling"| P5
    P5 -.->|"Integration"| P6

    style A1 stroke-dasharray: 5 5
    style S1 stroke-dasharray: 5 5
```
**Sources:** [README.md:76-90](), [skills/harness/SKILL.md:18-36]()

---

## Phase 0: Status Audit
Before any design begins, Harness audits the current project state to determine if it is a **New Build**, an **Extension**, or **Maintenance** [skills/harness/SKILL.md:18-26]().

*   **Drift Detection:** Compares existing `.claude/agents/` and `.claude/skills/` against the `CLAUDE.md` registry [skills/harness/SKILL.md:34]().
*   **Phase Matrix:** If extending an existing harness, the system skips unnecessary phases (e.g., skipping Phase 1/2 if only adding a single skill) [skills/harness/SKILL.md:28-33]().

**Sources:** [skills/harness/SKILL.md:18-36]()

---

## Phase 1: Domain Analysis
The objective is to identify core task types and technical constraints.

*   **Task Identification:** Distinguishing between generation, verification, editing, and analysis tasks [skills/harness/SKILL.md:39]().
*   **Codebase Exploration:** Inspecting technical stacks and data models to ensure agents have relevant context [skills/harness/SKILL.md:41]().
*   **User Proficiency Detection:** Adjusting communication based on user technical level to avoid friction with complex terminology like "assertion" or "JSON schema" [skills/harness/SKILL.md:42]().

**Sources:** [skills/harness/SKILL.md:37-43]()

---

## Phase 2: Team Architecture Design
Determines the "Execution Mode" and "Coordination Pattern."

### 2.1 Execution Mode Selection
Harness selects between three modes [skills/harness/SKILL.md:50-54]():
1.  **Agent Teams (Default):** Uses `TeamCreate`, `SendMessage`, and `TaskCreate` for multi-agent collaboration [README.md:146]().
2.  **Subagents:** Direct `Agent` tool invocation for one-off tasks [README.md:147]().
3.  **Hybrid:** Mixing modes by phase (e.g., parallel data collection via Subagents followed by consensus via Agent Teams) [skills/harness/SKILL.md:54]().

### 2.2 Coordination Patterns
Harness applies patterns from `references/agent-design-patterns.md`, such as **Pipeline**, **Fan-out/Fan-in**, **Expert Pool**, **Producer-Reviewer**, **Supervisor**, and **Hierarchical Delegation** [skills/harness/SKILL.md:67-72]().

**Sources:** [README.md:155-161](), [skills/harness/SKILL.md:44-77]()

---

## Phase 3: Agent Definition Generation
Harness materializes agent roles into physical files in `.claude/agents/{name}.md` [skills/harness/SKILL.md:78-80]().

*   **Model Selection:** All agents must use `model: "opus"` for maximum reasoning quality [skills/harness/SKILL.md:87]().
*   **Structure:** Includes Core Role, Principles, I/O Protocol, and Error Handling. For Agent Teams, a `## Team Communication Protocol` is mandatory [skills/harness/SKILL.md:91-93]().
*   **QA Agents:** If included, must use `general-purpose` types to allow script execution, focusing on "interface boundary comparison" rather than simple existence checks [skills/harness/SKILL.md:95-99]().

**Sources:** [skills/harness/SKILL.md:78-100]()

---

## Phase 4: Skill Generation
Skills define *how* an agent performs its tasks, stored in `.claude/skills/{name}/SKILL.md` [skills/harness/SKILL.md:103]().

### 4.1 Progressive Disclosure Pattern
To manage context window limits, Harness uses a 3-tier system [skills/harness/SKILL.md:137-145]():
1.  **Metadata:** `name` and `description` (always in context).
2.  **SKILL.md Body:** Loaded on trigger (target < 500 lines).
3.  **references/**: Loaded conditionally based on logic pointers in the main body.

### 4.2 Pushy Descriptions
Descriptions are written aggressively to ensure the LLM triggers the skill even when the prompt is vague [skills/harness/SKILL.md:118-124]().

**Sources:** [skills/harness/SKILL.md:101-168]()

---

## Phase 5: Integration & Orchestration
The Orchestrator is a skill that manages the sequence of agents.

**Diagram: Orchestration Data Flow**
```mermaid
sequenceDiagram
    participant O as "Orchestrator (skill.md)"
    participant CC as "Claude Code (TeamCreate)"
    participant A1 as "Agent 1 (.claude/agents/a1.md)"
    participant A2 as "Agent 2 (.claude/agents/a2.md)"
    participant FS as "_workspace/ (File System)"

    O->>CC: "TeamCreate(name, members)"
    O->>CC: "TaskCreate(dependencies)"
    CC->>A1: "Assign Task"
    A1->>FS: "Write 01_output.json"
    A1->>A2: "SendMessage (Handover)"
    A2->>FS: "Read 01_output.json"
    A2->>O: "Final Report"
    O->>O: "Update CLAUDE.md Pointer"
```

### Data Passing Strategies
| Strategy | Mode | Implementation |
| :--- | :--- | :--- |
| **Message-based** | Team | `SendMessage` for real-time feedback [skills/harness/SKILL.md:180]() |
| **Task-based** | Team | `TaskCreate` for dependency tracking [skills/harness/SKILL.md:180]() |
| **Return-value** | Subagent | Direct tool output [CHANGELOG.md:40]() |
| **File-based** | All | `_workspace/` for large artifacts [skills/harness/SKILL.md:182-185]() |

**Sources:** [skills/harness/SKILL.md:169-202](), [CHANGELOG.md:37-42]()

---

## Phase 6: Validation & Testing
The final phase ensures the harness is functional.

*   **Structure Check:** Validates YAML frontmatter and directory hierarchy [skills/harness/SKILL.md:207-210]().
*   **Trigger Verification:** Ensures pushy descriptions activate the correct skills [skills/harness/SKILL.md:211]().
*   **Registry Update:** Registers the harness "pointer" (trigger rules and change history) in `CLAUDE.md` [skills/harness/SKILL.md:213]().

**Sources:** [skills/harness/SKILL.md:203-214](), [CHANGELOG.md:30-33]()

---

# Page: Execution Modes: Agent Teams vs Subagents

# Execution Modes: Agent Teams vs Subagents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/experimental-dependency.md](docs/experimental-dependency.md)
- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/orchestrator-template.md](skills/harness/references/orchestrator-template.md)

</details>



This page details the two primary execution modes available in the Harness framework: **Agent Teams** and **Subagents**, as well as the **Hybrid Mode** introduced in v1.2.0. It covers technical implementation, decision logic for choosing between modes, and patterns for managing complex workflows within system constraints.

## Overview of Execution Modes

Harness facilitates multi-agent orchestration through two distinct mechanisms. The choice of mode dictates how agents communicate, how tasks are distributed, and how the underlying LLM instances are managed.

| Feature | Agent Teams (Default) | Subagents (Alternative) |
|:---|:---|:---|
| **Core Tools** | `TeamCreate`, `SendMessage`, `TaskCreate` | `Agent` |
| **Communication** | Peer-to-peer (Direct & Broadcast) | Hierarchical (Parent-to-Child only) |
| **Coordination** | Shared Task List (Self-correction) | Centralized Orchestrator |
| **Model** | Always `model: "opus"` | Always `model: "opus"` |
| **Best For** | Complex collaboration, cross-validation | Isolated, deterministic sub-tasks |

**Sources:** [skills/harness/SKILL.md:46-54](), [skills/harness/SKILL.md:87-88](), [skills/harness/references/orchestrator-template.md:3-7]()

---

## 1. Agent Teams (Primary Mode)

Agent Teams are the default execution mode. In this mode, an Orchestrator initializes a team where members operate as semi-autonomous agents capable of real-time adjustment.

### Implementation & Data Flow
The team operates via a shared state and direct messaging protocol. Team members can challenge findings, share discoveries, and update a global task board.

- **`TeamCreate`**: Instantiates the team structure with specific member roles and definitions [skills/harness/references/orchestrator-template.md:59-67]().
- **`TaskCreate`**: Registers a list of tasks with dependencies (`depends_on`) that agents "claim" and execute [skills/harness/references/orchestrator-template.md:71-77]().
- **`SendMessage`**: Routes messages between team members for discovery sharing or conflict resolution [skills/harness/references/orchestrator-template.md:88-92]().
- **`TaskGet`**: Used by the leader to monitor progress and detect idle agents [skills/harness/references/orchestrator-template.md:100-104]().

### Team Architecture Diagram
This diagram bridges the Natural Language concept of a team to the specific Claude Code primitives used in the `orchestrator-template.md`.

```mermaid
graph TD
    subgraph "Claude Code Session (EXPERIMENTAL_AGENT_TEAMS=1)"
        Orchestrator["Orchestrator Skill (Leader)"]
        
        subgraph "Agent Team Instance"
            AgentA["Agent A (Member)"]
            AgentB["Agent B (Member)"]
        end
        
        Orchestrator -- "TeamCreate(members:[...])" --> AgentA
        Orchestrator -- "TeamCreate(members:[...])" --> AgentB
        
        AgentA -- "SendMessage({to: 'AgentB'})" --> AgentB
        AgentB -- "SendMessage({to: 'AgentA'})" --> AgentA
        
        SharedTaskBoard["Shared Task List (TaskCreate)"]
        AgentA -.-> SharedTaskBoard
        AgentB -.-> SharedTaskBoard
        
        Orchestrator -- "TaskGet()" --> SharedTaskBoard
    end
```
**Sources:** [skills/harness/references/orchestrator-template.md:57-104](), [docs/experimental-dependency.md:12-20]()

---

## 2. Subagents (Alternative Mode)

The Subagent mode is a hierarchical pattern where the orchestrator calls the `Agent` tool directly.

### Characteristics & Constraints
- **Unidirectional**: Results are returned only to the caller. Subagents cannot communicate with each other [skills/harness/SKILL.md:53]().
- **Parallelism**: Supports `run_in_background: true` for simultaneous execution of independent tasks [skills/harness/references/orchestrator-template.md:195-201]().
- **Context Management**: Useful when team communication overhead (tokens/time) exceeds the benefit of collaboration [skills/harness/SKILL.md:58]().

### Subagent Execution Diagram

```mermaid
graph TD
    subgraph "Orchestrator Context"
        Main["Orchestrator Skill"]
        
        subgraph "Subagent Instances"
            SubA["Subagent A (Agent Tool)"]
            SubB["Subagent B (Agent Tool)"]
        end
        
        Main -- "Agent(run_in_background: true)" --> SubA
        Main -- "Agent(run_in_background: true)" --> SubB
        
        SubA -- "Return value/Artifacts" --> Main
        SubB -- "Return value/Artifacts" --> Main
    end
```
**Sources:** [skills/harness/SKILL.md:53-54](), [skills/harness/references/orchestrator-template.md:166-205]()

---

## 3. Hybrid Mode (v1.2.0)

Introduced to handle complex workflows where different phases require different interaction models. The Orchestrator switches modes between phases.

### Transition Rules
- **Team → Subagent**: Must call `TeamDelete` to clean up the active team before invoking the `Agent` tool [skills/harness/references/orchestrator-template.md:261]().
- **Subagent → Team**: Results from subagents (usually files in `_workspace/`) are passed to the new team members via their initialization prompt or `Read` tool [skills/harness/references/orchestrator-template.md:262]().

**Hybrid Workflow Example:**
1. **Phase 2 (Subagent)**: Parallel data collection.
2. **Phase 3 (Agent Team)**: Discussion and consensus-building based on collected data.
3. **Phase 4 (Subagent)**: Independent QA verification.

**Sources:** [skills/harness/SKILL.md:54](), [skills/harness/references/orchestrator-template.md:219-258]()

---

## 4. Decision Logic: Selecting a Mode

Harness enforces a "Team-First" principle. Subagents are selected only when structural overhead is prohibitive.

```mermaid
graph TD
    Start("Requirement: Multi-Agent Execution") --> Count{"Number of Agents?"}
    Count -- "1 Agent" --> SubagentMode["Subagent Mode"]
    Count -- "2+ Agents" --> PeerComm{"Is Real-time Coordination / 
    Cross-Validation needed?"}
    
    PeerComm -- "Yes" --> TeamMode["Agent Team (Default)"]
    PeerComm -- "No (Result-only)" --> SubagentMode
    
    subgraph "Execution Mode Decision"
        TeamMode
        SubagentMode
    end
```
**Sources:** [skills/harness/SKILL.md:46-61](), [skills/harness/references/orchestrator-template.md:11-13]()

---

## 5. Constraints & Team Reconstruction

A critical technical constraint is that **only one agent team can be active per session** [skills/harness/SKILL.md:89](). Harness utilizes the **Team Reconstruction Pattern** to overcome this.

### Reconstruction Workflow
1. **Artifact Persistence**: Agents save outputs to `_workspace/{phase}_{agent}_{artifact}.md` [skills/harness/references/orchestrator-template.md:97-98]().
2. **Team Dissolution**: The orchestrator calls `TeamDelete` [skills/harness/references/orchestrator-template.md:113]().
3. **New Initialization**: Orchestrator calls `TeamCreate` with a different expert set for the next phase [skills/harness/SKILL.md:89-91]().
4. **Context Handover**: The new team reads the persisted files from the `_workspace/` to resume [skills/harness/references/orchestrator-template.md:117]().

### Configuration Mandates
- **Model Selection**: Every agent (Team or Subagent) MUST use `model: "opus"` to ensure reasoning quality [skills/harness/SKILL.md:87]().
- **Agent Definitions**: All agents must be defined in `.claude/agents/*.md`. Defining agents inline in tool prompts is strictly prohibited [skills/harness/SKILL.md:78-83]().
- **Experimental Flag**: Agent Team primitives require `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` [docs/experimental-dependency.md:25]().

**Sources:** [skills/harness/SKILL.md:78-91](), [skills/harness/references/orchestrator-template.md:111-117](), [docs/experimental-dependency.md:11-28]()

---

# Page: Generated Output Structure

# Generated Output Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_workspace/01_auditor_repo_audit.md](_workspace/01_auditor_repo_audit.md)
- [_workspace/02_content_launch_contents.md](_workspace/02_content_launch_contents.md)
- [_workspace/03_scout_outreach_map.md](_workspace/03_scout_outreach_map.md)
- [_workspace/04_strategist_launch_plan.md](_workspace/04_strategist_launch_plan.md)
- [skills/harness/SKILL.md](skills/harness/SKILL.md)

</details>



This page describes the filesystem artifacts produced by the Harness meta-skill during its 6-phase workflow. Harness generates structured markdown files and directory hierarchies that define how specialized agents behave and how they coordinate to solve complex tasks within the Claude Code ecosystem.

## Overview of Generated Artifacts

When Harness is triggered to "build a harness," it populates the local project directory with a standardized `.claude/` structure. This separation ensures that "who" an agent is (Definition) remains distinct from "how" an agent performs a task (Skill) [skills/harness/SKILL.md:83-85]().

| Artifact Type | Filesystem Path | Purpose |
| :--- | :--- | :--- |
| **Agent Definitions** | `.claude/agents/*.md` | Defines roles, principles, and communication protocols for specific agents [skills/harness/SKILL.md:11-11](). |
| **Skills** | `.claude/skills/{name}/SKILL.md` | Provides the executable logic, tools, and domain knowledge for agents [skills/harness/SKILL.md:103-103](). |
| **Skill Resources** | `.claude/skills/{name}/{scripts|references|assets}/` | Bundled resources including executable code, conditional docs, and templates [skills/harness/SKILL.md:107-116](). |
| **Intermediate Data** | `_workspace/` | Stores inter-agent communication artifacts and phase-specific audit logs [skills/harness/SKILL.md:183-184](). |

**Sources:** [skills/harness/SKILL.md:10-15](), [skills/harness/SKILL.md:103-116](), [skills/harness/SKILL.md:182-186]()

---

## Agent Definition Files (`.claude/agents/`)

Every agent in a harness must be explicitly defined in a markdown file within the `.claude/agents/` directory. Harness strictly prohibits passing raw prompts to the `Agent` tool without a backing definition file to ensure persistence across sessions and clarity in team protocols [skills/harness/SKILL.md:78-85]().

### File Naming and Structure
Files are named after the agent's role (e.g., `analyst.md`, `qa.md`). These files utilize the `model: "opus"` setting by default to ensure high-reasoning capabilities for complex coordination [skills/harness/SKILL.md:87-87]().

**Key Sections in Agent Definitions [skills/harness/SKILL.md:91-92]():**
1.  **Core Role:** High-level mission statement.
2.  **Working Principles:** Constraints and behavioral guidelines.
3.  **Input/Output Protocol:** Expected data formats.
4.  **Error Handling:** Procedures for failure states.
5.  **Team Communication Protocol:** (Required for Agent Teams mode) Defines message recipients and task scope [skills/harness/SKILL.md:91-92]().

### Mapping Natural Language Roles to Code Entities
The following diagram illustrates how a user's natural language request for a "Team" is transformed into specific filesystem entities and `subagent_type` parameters.

**Harness Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserReq["'Build a harness for deep research'"]
    end

    subgraph "Code_Entity_Space_Filesystem"
        AgentFile1[".claude/agents/researcher.md"]
        AgentFile2[".claude/agents/writer.md"]
        SkillFile1[".claude/skills/research/SKILL.md"]
    end

    subgraph "Claude_Code_Runtime_Tools"
        AgentTool["Agent tool (subagent_type: 'general-purpose')"]
        TeamTool["TeamCreate (members: ['researcher', 'writer'])"]
    end

    UserReq -->|Phase_3| AgentFile1
    UserReq -->|Phase_3| AgentFile2
    UserReq -->|Phase_4| SkillFile1
    AgentFile1 -.->|References| AgentTool
    AgentFile2 -.->|References| AgentTool
    AgentFile1 & AgentFile2 -->|Instantiated_by| TeamTool
```
**Sources:** [skills/harness/SKILL.md:46-59](), [skills/harness/SKILL.md:78-93](), [skills/harness/SKILL.md:182-186]()

---

## Skill Files (`.claude/skills/`)

Skills are stored in subdirectories under `.claude/skills/`. Each skill consists of a mandatory `SKILL.md` and optional supporting resources [skills/harness/SKILL.md:105-116]().

### The `SKILL.md` Structure
Each `SKILL.md` file must contain:
*   **YAML Frontmatter:** Includes `name` and a **"pushy"** `description` designed to aggressively trigger the skill when relevant keywords are detected [skills/harness/SKILL.md:118-125]().
*   **Markdown Body:** Instructional content following the **"Why-First"** principle, limited to approximately 500 lines to preserve context window space [skills/harness/SKILL.md:127-135]().

### Progressive Disclosure Directory
For large domains, Harness uses a 3-tier loading system to manage context economy [skills/harness/SKILL.md:137-140]():
1.  **Metadata:** (Name/Description) Always in context (~100 words) [skills/harness/SKILL.md:143-143]().
2.  **SKILL.md Body:** Loaded when the skill triggers (<500 lines) [skills/harness/SKILL.md:144-144]().
3.  **references/:** Stored in `references/` and loaded only when specific conditions are met (e.g., choosing a specific cloud provider) [skills/harness/SKILL.md:145-160]().

**Sources:** [skills/harness/SKILL.md:103-116](), [skills/harness/SKILL.md:118-125](), [skills/harness/SKILL.md:137-160]()

---

## The `_workspace/` Convention

Harness utilizes a dedicated `_workspace/` directory within the project root to manage data flow between agents, especially in **Agent Teams** mode. This prevents cluttering the main project source while providing an audit trail for multi-agent workflows [skills/harness/SKILL.md:183-184]().

### File Naming Standards
To maintain order across phases and agents, files in `_workspace/` follow a strict naming convention:
`{phase}_{agent}_{artifact}.{ext}`

**Example Artifacts:**
*   `01_auditor_repo_audit.md` [_workspace/01_auditor_repo_audit.md:1-1]()
*   `02_content_launch_contents.md` [_workspace/02_content_launch_contents.md:1-1]()
*   `03_scout_outreach_map.md` [_workspace/03_scout_outreach_map.md:1-1]()

### Data Flow and Orchestration
The Orchestrator (a specialized skill) manages the movement of data between these files using `TaskCreate` and `SendMessage` [skills/harness/SKILL.md:179-181]().

**Data Flow Implementation**
```mermaid
sequenceDiagram
    participant Orchestrator as "Orchestrator (SKILL.md)"
    participant Analyst as "analyst.md (Agent)"
    participant FS as "_workspace/ Directory"
    participant Builder as "builder.md (Agent)"

    Orchestrator->>Analyst: TaskCreate (Analyze Requirements)
    Analyst->>FS: Write "01_analyst_reqs.md"
    Analyst-->>Orchestrator: SendMessage (Phase 1 Complete)
    Orchestrator->>Builder: TaskCreate (Generate Code)
    Builder->>FS: Read "01_analyst_reqs.md"
    Builder->>FS: Write "02_builder_output.ts"
```
**Sources:** [skills/harness/SKILL.md:171-173](), [skills/harness/SKILL.md:179-186](), [_workspace/01_auditor_repo_audit.md:1-5]()

---

## Summary of Standards

| Standard | Rule |
| :--- | :--- |
| **Model** | Always use `model: "opus"` for agents [skills/harness/SKILL.md:87-87](). |
| **Skill Limit** | Keep `SKILL.md` under 500 lines; use `references/` for overflow [skills/harness/SKILL.md:148-148](). |
| **Triggering** | Use "pushy" descriptions in YAML to ensure Claude triggers the skill [skills/harness/SKILL.md:120-125](). |
| **QA Type** | QA agents must use `general-purpose` (not `Explore`) to allow script execution [skills/harness/SKILL.md:96-96](). |
| **Intermediate Files** | Always store in `_workspace/` with the `{phase}_{agent}_{artifact}` prefix [skills/harness/SKILL.md:183-184](). |

**Sources:** [skills/harness/SKILL.md:87-87](), [skills/harness/SKILL.md:96-96](), [skills/harness/SKILL.md:120-125](), [skills/harness/SKILL.md:148-148](), [skills/harness/SKILL.md:183-184]()

---

# Page: Agent Design Patterns

# Agent Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)
- [skills/harness/references/agent-design-patterns.md](skills/harness/references/agent-design-patterns.md)
- [skills/harness/references/qa-agent-guide.md](skills/harness/references/qa-agent-guide.md)
- [skills/harness/references/skill-testing-guide.md](skills/harness/references/skill-testing-guide.md)

</details>



Harness utilizes six primary architectural patterns to coordinate multi-agent teams. These patterns define how agents communicate, share tasks, and validate outputs to solve complex problems. Choosing the correct pattern is a critical step in **Phase 2: Team Architecture Design** of the Harness workflow [.claude-plugin/plugin.json:2-3]().

## Execution Modes: Agent Teams vs. Subagents

Before selecting a coordination pattern, the system determines the execution mode. Harness supports two distinct ways of running agents within Claude Code.

| Mode | Tooling | Characteristics |
| :--- | :--- | :--- |
| **Agent Teams** (Default) | `TeamCreate`, `SendMessage`, `TaskCreate` | High collaboration; agents talk to each other; shared task list; persistent instances. |
| **Subagents** | `Agent` tool | Lightweight; main agent orchestrates everything; no inter-agent communication; results return to main context. |

The **Agent Teams** mode is the default for Harness when two or more agents must collaborate, as it allows for cross-validation and real-time feedback [skills/harness/references/agent-design-patterns.md:7-34](). **Subagents** are reserved for one-off, isolated tasks where inter-agent communication is not required [skills/harness/references/agent-design-patterns.md:39-60]().

For details on mode constraints and team reconstruction, see **[Execution Modes: Agent Teams vs Subagents](#2.2)**.

---

## The Six Coordination Patterns

Harness categorizes agent interactions into six fundamental patterns. While these can be used in isolation, real-world harnesses often combine them into composite architectures [skills/harness/references/agent-design-patterns.md:162-171]().

### 1. Pipeline
Sequential workflow where the output of one agent serves as the direct input for the next.
*   **Best for:** Tasks with strong linear dependencies (e.g., Novel writing: Worldbuilding → Characters → Plot → Drafting).
*   **Source:** [skills/harness/references/agent-design-patterns.md:83-93]()

### 2. Fan-out/Fan-in
Parallel processing of independent tasks followed by a consolidation phase.
*   **Best for:** Comprehensive research or multi-faceted analysis. In Agent Team mode, agents can share discoveries in real-time to adjust search directions.
*   **Source:** [skills/harness/references/agent-design-patterns.md:95-107]()

### 3. Expert Pool
A router agent selects the most appropriate specialist from a pool based on the specific input type.
*   **Best for:** Context-dependent tasks where only a subset of expertise is needed at any given time (e.g., Code review: Security vs. Performance).
*   **Source:** [skills/harness/references/agent-design-patterns.md:109-119]()

### 4. Producer-Reviewer
A generation agent and a validation agent work in a feedback loop.
*   **Best for:** High-precision tasks with objective quality standards (e.g., Webtoon creation: Artist → Reviewer).
*   **Source:** [skills/harness/references/agent-design-patterns.md:121-131]()

### 5. Supervisor
A central agent manages the state and dynamically distributes tasks to workers via a shared task list.
*   **Best for:** Variable workloads or large-scale migrations where task distribution happens at runtime.
*   **Source:** [skills/harness/references/agent-design-patterns.md:133-146]()

### 6. Hierarchical Delegation
Top-down recursive delegation where a lead agent manages "team leads" who in turn manage workers.
*   **Best for:** Extremely complex domains like full-stack application development.
*   **Source:** [skills/harness/references/agent-design-patterns.md:148-160]()

For a deep dive into when to use each and how to combine them, see **[The Six Coordination Patterns](#3.1)**.

---

## Pattern Implementation in Code

The following diagram bridges the conceptual design patterns to the actual code entities and tools used by Harness to implement them.

### Diagram: Pattern to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space (Patterns)"
        P1["Pipeline"]
        P2["Fan-out/Fan-in"]
        P3["Supervisor"]
    end

    subgraph "Code Entity Space (Tools & Templates)"
        TC["TeamCreate()"]
        SM["SendMessage()"]
        TK["TaskCreate()"]
        ORCH["orchestrator-template.md"]
    end

    subgraph "Filesystem Artifacts"
        AD[".claude/agents/*.md"]
        SD[".claude/skills/*/skill.md"]
    end

    P1 --> ORCH
    P2 --> TC
    P2 --> SM
    P3 --> TK
    
    ORCH --> AD
    ORCH --> SD
```
Sources: [README.md:125-138](), [skills/harness/references/agent-design-patterns.md:17-21](), [skills/harness/references/orchestrator-template.md:1-20]()

---

## Agent Definitions and Team Communication

Every agent in a Harness-designed team is defined by a specific markdown file in `.claude/agents/`. These files serve as the "identity" and "protocol" for the agent, ensuring they know how to interact within the chosen pattern. All agents are recommended to use `model: "opus"` for complex reasoning [skills/harness/references/agent-design-patterns.md:213-214]().

### Core Components of an Agent Definition
*   **Core Role:** Expert persona and domain boundaries.
*   **I/O Protocol:** Specific files the agent reads from and writes to.
*   **Team Communication Protocol:** Defines who the agent receives messages from and who it should update [skills/harness/references/agent-design-patterns.md:215-251]().

For the full specification and templates, see **[Agent Definition Files](#3.2)**.

### Diagram: Agent Communication Flow (Supervisor Pattern)

This diagram illustrates how code-level tools like `TaskCreate` and `SendMessage` facilitate the Supervisor pattern within the `Agent Team` mode.

```mermaid
sequenceDiagram
    participant S as "[Supervisor Agent]"
    participant T as "[Task List (TaskCreate)]"
    participant W as "[Worker Agent]"

    Note over S, W: Initialized via "TeamCreate"
    S->>T: "TaskCreate({title: 'Analyze Module A'})"
    S->>T: "TaskCreate({title: 'Analyze Module B'})"
    W->>T: "TaskUpdate({status: 'in_progress'})"
    W->>W: Executes Logic via "skill.md"
    W->>S: "SendMessage({to: 'supervisor', body: 'Module A Done'})"
    S->>T: "TaskUpdate({status: 'completed'})"
```
Sources: [skills/harness/references/agent-design-patterns.md:9-21](), [skills/harness/references/agent-design-patterns.md:133-146]()

---

## Real-World Reference Implementations

Harness provides several reference implementations that demonstrate these patterns in action. These include:
*   **Research Team:** Uses Fan-out/Fan-in to investigate topics from multiple angles [skills/harness/references/team-examples.md:1-10]().
*   **Code Review Team:** Uses the Expert Pool pattern to assign security, performance, and architecture tasks.
*   **Migration Team:** Uses the Supervisor pattern for large-scale code changes.
*   **Webtoon/Novel Teams:** Utilize Producer-Reviewer and Pipeline patterns for creative workflows [skills/harness/references/agent-design-patterns.md:129-131]().

For concrete examples and walkthroughs of these teams, see **[Team Examples & Reference Implementations](#3.3)**.

---
**Sources:**
* `README.md:28-31, 110-120, 125-138`
* `.claude-plugin/plugin.json:2-3`
* `skills/harness/references/agent-design-patterns.md:3-78, 81-183, 213-251`
* `skills/harness/references/orchestrator-template.md:1-20`

---

# Page: The Six Coordination Patterns

# The Six Coordination Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/agent-design-patterns.md](skills/harness/references/agent-design-patterns.md)
- [skills/harness/references/qa-agent-guide.md](skills/harness/references/qa-agent-guide.md)
- [skills/harness/references/skill-testing-guide.md](skills/harness/references/skill-testing-guide.md)

</details>



This page provides an in-depth technical reference for the six architectural patterns used to coordinate multi-agent systems within Harness. It details the implementation logic, data flow, and suitability of each pattern for different execution modes (Agent Teams vs. Subagents).

## Overview of Coordination Logic

Harness facilitates complex task execution by organizing agents into specific structural relationships. These patterns dictate how information flows between entities, how tasks are decomposed, and how quality is enforced across the workflow.

### Core Execution Modes
The choice of coordination pattern is heavily influenced by the underlying execution mode:

| Mode | Tooling | Communication | Best For |
| :--- | :--- | :--- | :--- |
| **Agent Teams** | `TeamCreate`, `SendMessage`, `TaskCreate` | Peer-to-peer, shared task list | High-stakes collaboration, real-time feedback |
| **Subagents** | `Agent()` | Hierarchical (Parent-to-Child only) | Parallel processing, isolated expert lookups |
| **Hybrid** | Mixed | Phase-dependent | Complex workflows (e.g., Parallel collection → Consensus integration) |

**Sources:** [skills/harness/references/agent-design-patterns.md:7-61](), [skills/harness/SKILL.md:50-54]()

---

## 1. Pipeline
The Pipeline pattern represents a sequential workflow where the output of one agent serves as the direct input for the next.

### Implementation & Data Flow
In a Pipeline, agents are chained together. This is often implemented across different **Phases** of a Harness workflow. Data is typically passed via files in the `_workspace/` directory to maintain state between transitions. Since Claude Code sessions have limitations on active teams, Harness often uses the **Team Reconstruction Pattern**: saving artifacts to the workspace, destroying the current team, and spawning a new specialized team for the next phase.

```mermaid
graph LR
    subgraph "Pipeline Pattern (Sequential Dependency)"
    A["[Analysis Agent]"] -- "writes to _workspace/analysis.md" --> B["[Design Agent]"]
    B -- "writes to _workspace/spec.md" --> C["[Implementation Agent]"]
    C -- "writes to _workspace/code.js" --> D["[Validation Agent]"]
    end
```

*   **When to use:** When tasks have strict linear dependencies (e.g., World Building → Character Design → Plotting → Writing).
*   **Team Mode Suitability:** Limited. Since steps are sequential, the real-time communication of Agent Teams is often wasted. However, if a specific stage in the pipeline requires internal parallel work, a team can be spawned for that phase.

**Sources:** [skills/harness/references/agent-design-patterns.md:83-94](), [skills/harness/references/agent-design-patterns.md:36-38]()

---

## 2. Fan-out / Fan-in
This pattern involves distributing a single input to multiple agents working in parallel (Fan-out) and then aggregating their results into a single output (Fan-in).

### Implementation & Data Flow
This is the most natural pattern for the **Agent Teams** mode. Agents use `SendMessage` to share discoveries in real-time, allowing one agent's finding to influence another's search parameters.

```mermaid
graph TD
    subgraph "Fan-out / Fan-in (Agent Team Mode)"
    Distributor["[Orchestrator]"] -- "TaskCreate" --> SharedList{{"Shared Task List"}}
    SharedList -.-> A["[Expert A]"]
    SharedList -.-> B["[Expert B]"]
    SharedList -.-> C["[Expert C]"]
    A -- "SendMessage" --> B
    B -- "SendMessage" --> C
    A -- "TaskUpdate (Result)" --> SharedList
    B -- "TaskUpdate (Result)" --> SharedList
    C -- "TaskUpdate (Result)" --> SharedList
    SharedList -- "Aggregation" --> Aggregator["[Integrator Agent]"]
    end
```

*   **When to use:** Multi-perspective research, comprehensive code reviews, or any task requiring simultaneous exploration of different domains.
*   **Team Mode Suitability:** **Mandatory.** Peer-to-peer communication significantly increases the quality of the final integration through real-time feedback and challenges.

**Sources:** [skills/harness/references/agent-design-patterns.md:95-108]()

---

## 3. Expert Pool
A router agent evaluates the input and dispatches the task to the most qualified specialist from a pre-defined pool.

### Implementation & Data Flow
Typically implemented using the **Subagents** mode. The router calls the `Agent` tool with a specific `subagent_type` based on the classification of the request.

```mermaid
graph TD
    subgraph "Expert Pool (Subagent Mode)"
    Input["User Request"] --> Router["[Router Agent]"]
    Router -- "Agent(subagent_type='security')" --> S["[Security Expert]"]
    Router -- "Agent(subagent_type='perf')" --> P["[Performance Expert]"]
    Router -- "Agent(subagent_type='arch')" --> Arch["[Architect]"]
    S --> Result["Final Response"]
    P --> Result
    Arch --> Result
    end
```

*   **When to use:** When the required expertise varies significantly based on the input (e.g., a support bot routing to Billing vs. Technical Support).
*   **Team Mode Suitability:** Low. Since only one expert is usually active at a time, maintaining a full team is token-inefficient.

**Sources:** [skills/harness/references/agent-design-patterns.md:109-120]()

---

## 4. Producer-Reviewer
A two-agent loop where a Producer generates an artifact and a Reviewer validates it against specific criteria. If it fails, the Producer must regenerate it based on the Reviewer's feedback.

### Implementation & Data Flow
In **Agent Teams**, this is handled via `SendMessage`. The Producer sends the draft; the Reviewer sends back a "Rejection" or "Approval" message. To prevent infinite loops, Harness enforces a maximum retry limit (usually 2-3). This pattern is often augmented with a specialized **QA Agent** that performs "Boundary Mismatch" checks.

```mermaid
graph LR
    subgraph "Producer-Reviewer Loop"
    P["[Producer]"] -- "SendMessage (Draft)" --> R["[Reviewer]"]
    R -- "SendMessage (Feedback)" --> P
    R -- "TaskUpdate (Complete)" --> Done["[Done]"]
    end
```

*   **When to use:** High-quality content generation (e.g., Webtoons, Translation) where objective quality standards exist.
*   **Team Mode Suitability:** High. Real-time feedback loops are faster and more context-aware in team mode.

**Sources:** [skills/harness/references/agent-design-patterns.md:121-132](), [skills/harness/references/qa-agent-guide.md:19-31]()

---

## 5. Supervisor
A central Supervisor agent manages the state of a complex project and dynamically assigns tasks to a pool of Workers based on progress.

### Implementation & Data Flow
This maps directly to the `TaskCreate` and `TaskUpdate` lifecycle in **Agent Teams**. The Supervisor populates the task list, and Workers pick up tasks or are assigned them via `SendMessage`.

*   **Supervisor Role:** Monitors `TaskUpdate` signals and handles exceptions.
*   **Worker Role:** Executes tasks and signals completion.

```mermaid
graph TD
    subgraph "Supervisor Pattern (Dynamic Allocation)"
    Super["[Supervisor Agent]"] -- "TaskCreate" --> List[("Shared Task List")]
    List -- "Assign" --> W1["[Worker A]"]
    List -- "Assign" --> W2["[Worker B]"]
    W1 -- "TaskUpdate" --> List
    W2 -- "TaskUpdate" --> List
    List -- "Status Notification" --> Super
    end
```

*   **When to use:** Large-scale migrations or refactors where the task list is dynamic and depends on the results of earlier tasks.
*   **Difference from Fan-out:** Fan-out is static distribution; Supervisor is dynamic, runtime redistribution.

**Sources:** [skills/harness/references/agent-design-patterns.md:133-147]()

---

## 6. Hierarchical Delegation
Tasks are recursively decomposed by a lead agent into sub-tasks, which are then delegated to mid-level managers, who in turn manage individual contributors.

### Implementation & Constraints
Harness restricts `TeamCreate` to the top-level orchestrator (no nested teams). Therefore, Hierarchical Delegation is implemented as a "Flattened Team" or by using **Subagents** for the leaf nodes.

*   **Level 1 (Orchestrator):** Uses `TeamCreate` to spawn "Leads".
*   **Level 2 (Leads):** Use the `Agent` tool (Subagents) to handle specific sub-tasks.

**Sources:** [skills/harness/references/agent-design-patterns.md:148-161]()

---

## Composite Patterns

Real-world harnesses rarely use a single pattern. Common combinations include:

| Composite Pattern | Components | Example Use Case |
| :--- | :--- | :--- |
| **Parallel QA** | Fan-out + Producer-Reviewer | Translating into 4 languages simultaneously, each with its own native reviewer. |
| **Staged Build** | Pipeline + Fan-out | Phase 1: Sequential Analysis. Phase 2: Parallel Implementation of components. |
| **Dynamic Triage** | Supervisor + Expert Pool | A supervisor analyzes a bug report and dynamically calls a specific specialist subagent. |

### Selection Principles
When designing a composite pattern, the "Expertise, Parallelism, Context, Reusability" (4-axis) framework should be used to decide when to split or merge agents.

**Sources:** [skills/harness/references/agent-design-patterns.md:162-184](), [skills/harness/references/agent-design-patterns.md:253-261]()

---

# Page: Agent Definition Files

# Agent Definition Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/agent-design-patterns.md](skills/harness/references/agent-design-patterns.md)
- [skills/harness/references/qa-agent-guide.md](skills/harness/references/qa-agent-guide.md)
- [skills/harness/references/skill-testing-guide.md](skills/harness/references/skill-testing-guide.md)

</details>



Agent Definition Files are the foundational blueprints for every specialist within a Harness. Located at `.claude/agents/*.md`, these files define the persona, operational boundaries, and communication protocols for agents within a team [skills/harness/SKILL.md:78-83](). By formalizing agents as filesystem artifacts, Harness ensures that team structures are persistent across sessions and that inter-agent collaboration is governed by explicit protocols [skills/harness/SKILL.md:81-83]().

## Core Structure and Required Sections

Every agent definition must follow a standardized Markdown structure to ensure compatibility with the Harness orchestration logic.

### Metadata (YAML Frontmatter)
The file must begin with a YAML block containing the agent's `name` and a `description`. The description serves as the primary trigger for the agent's role and is used when calling the `Agent` tool [skills/harness/references/agent-design-patterns.md:218-221]().

### Mandatory Sections
As defined in the Harness workflow, the following sections are required for a complete agent definition [skills/harness/SKILL.md:91-92]():

| Section | Purpose |
| :--- | :--- |
| **Core Role** | A high-level summary of the agent's expertise and primary objective [skills/harness/references/agent-design-patterns.md:227-230](). |
| **Principles** | Behavioral guidelines and "Why-First" instructions the agent must follow [skills/harness/references/agent-design-patterns.md:231-234](). |
| **I/O Protocol** | Specifies where the agent reads inputs and where it writes its artifacts (e.g., `_workspace/`) [skills/harness/references/agent-design-patterns.md:235-239](). |
| **Team Communication** | Required for **Agent Team** mode. Defines message targets and task request scope [skills/harness/SKILL.md:91-92](). |
| **Error Handling** | Instructions on how to proceed if a task fails or a timeout occurs [skills/harness/references/agent-design-patterns.md:245-248](). |

### Model Selection: Opus
Harness mandates the use of `model: "opus"` for all agents [skills/harness/SKILL.md:87-88](). The reasoning is that the quality of a multi-agent harness depends entirely on the reasoning capabilities of its members; Claude 3 Opus provides the highest reliability for complex coordination, peer-review, and tool use [skills/harness/SKILL.md:87-88]().

**Sources:** [skills/harness/SKILL.md:78-93](), [skills/harness/references/agent-design-patterns.md:215-251]()

---

## Agent Lifecycle and Data Flow

The following diagram illustrates how an Agent Definition file bridges the natural language role description into the code execution space within the Harness environment.

### Diagram: From Definition to Execution
"Natural Language Space" refers to the `.md` definition, while "Code Entity Space" refers to the `Agent` tool calls and the `TeamCreate` lifecycle.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[".claude/agents/*.md"] --> B["## Core Role"]
        A --> C["## Team Communication Protocol"]
    end

    subgraph "CodeEntitySpace"
        B --> D["Agent(subagent_type: 'custom_name')"]
        C --> E["TeamCreate(members: [...])"]
        E --> F["SendMessage(to: 'agent_name')"]
        E --> G["TaskCreate(title, description)"]
    end

    D -- "Loads persona from" --> A
    F -- "Governed by" --> C
    G -- "Tracked in" --> H["_workspace/"]
```
**Sources:** [skills/harness/SKILL.md:48-55](), [skills/harness/references/agent-design-patterns.md:7-21](), [skills/harness/references/agent-design-patterns.md:215-251]()

---

## Built-in vs. Custom Agent Types

Harness supports both built-in types provided by the platform and custom-defined specialists. Even when using a built-in type, a `.claude/agents/*.md` file should be created to document the specific role within the team [skills/harness/SKILL.md:85-86]().

| Type | Tool Access | Recommended Use Case |
| :--- | :--- | :--- |
| `general-purpose` | Full (Web, Edit, Shell) | Default for most specialists; **mandatory** for QA agents to run scripts [skills/harness/SKILL.md:95-96](). |
| `Explore` | Read-only | Codebase analysis, security auditing, or review roles [skills/harness/references/agent-design-patterns.md:194-207](). |
| `Plan` | Read-only | High-level architecture and task decomposition [skills/harness/references/agent-design-patterns.md:195-208](). |
| `Custom` | Full | Specialized roles requiring specific personas and complex tool usage [skills/harness/references/agent-design-patterns.md:199-209](). |

---

## Team Communication Protocol

In **Agent Team** mode (the default for Harness), agents do not work in isolation. They utilize the `SendMessage` and `TaskCreate` tools to coordinate [skills/harness/references/agent-design-patterns.md:7-9]().

### Communication Patterns in Code
The following diagram maps the communication sections of the definition file to the internal tool-based interactions between agents.

```mermaid
graph LR
    subgraph "OrchestratorEntity"
        A_Tool["TeamCreate()"]
        A_Task["TaskCreate()"]
    end

    subgraph "AgentEntity"
        B_Def["agent-definition.md"]
        B_Tool["SendMessage()"]
        B_Update["TaskUpdate()"]
    end

    subgraph "SharedWorkspace"
        Tasks["tasks.json"]
        Files["_workspace/artifacts/"]
    end

    B_Def -- "Defines Protocols" --> B_Tool
    A_Tool -- "Spawns" --> B_Tool
    A_Task -- "Registers in" --> Tasks
    B_Tool -- "Communicates to Peer" --> B_Tool
    B_Update -- "Updates Status in" --> Tasks
    B_Tool -- "Reads/Writes" --> Files
```
**Sources:** [skills/harness/SKILL.md:48-55](), [skills/harness/references/agent-design-patterns.md:7-21](), [skills/harness/references/agent-design-patterns.md:170-182]()

### Implementation Rules:
1.  **SendMessage:** Used for real-time feedback, challenges, and peer review. Use `{to: "name"}` for specific peers or `{to: "all"}` for rare broadcasts [skills/harness/references/agent-design-patterns.md:19-20]().
2.  **TaskCreate/Update:** Used for tracking progress and managing dependencies within the team [skills/harness/references/agent-design-patterns.md:21]().
3.  **Team Reconstruction:** Since only one team can be active per session, Phase-specific specialists are handled by saving artifacts to `_workspace/`, clearing the current team, and creating a new one [skills/harness/references/agent-design-patterns.md:31-37]().

---

## QA Agent Specializations

When defining a QA agent in `.claude/agents/qa-inspector.md`, specific principles must be applied to catch "Boundary Mismatch" defects [skills/harness/references/qa-agent-guide.md:19-21]().

*   **Boundary Comparison:** The QA agent must be instructed to "read both sides" of an interface simultaneously (e.g., the API route and the Frontend hook) [skills/harness/references/qa-agent-guide.md:122-129]().
*   **Incremental QA:** Definitions should specify that validation happens immediately after a module is finished, not just at the end of the workflow [skills/harness/references/qa-agent-guide.md:131-137]().
*   **Tooling:** Must use `general-purpose` type to allow for grep patterns and custom validation scripts [skills/harness/references/qa-agent-guide.md:104-111]().

**Sources:**
- [skills/harness/SKILL.md:78-100]() (Agent Definition Workflow)
- [skills/harness/references/agent-design-patterns.md:3-38]() (Execution Modes)
- [skills/harness/references/agent-design-patterns.md:185-214]() (Agent Type Selection)
- [skills/harness/references/agent-design-patterns.md:215-251]() (Definition Template)
- [skills/harness/references/qa-agent-guide.md:102-138]() (QA Agent Principles)

---

# Page: Team Examples & Reference Implementations

# Team Examples & Reference Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness/references/agent-design-patterns.md](skills/harness/references/agent-design-patterns.md)
- [skills/harness/references/qa-agent-guide.md](skills/harness/references/qa-agent-guide.md)
- [skills/harness/references/skill-testing-guide.md](skills/harness/references/skill-testing-guide.md)
- [skills/harness/references/team-examples.md](skills/harness/references/team-examples.md)

</details>



This page provides concrete reference implementations for agent teams using the Harness framework. It demonstrates how different architectural patterns translate into orchestrator workflows, agent definitions, and communication protocols.

## 1. Research Team (Fan-out/Fan-in)

The Research Team utilizes the **Fan-out/Fan-in** pattern in **Agent Team Mode**. This configuration is optimal for high-quality data gathering where agents must cross-reference findings in real-time.

### Architecture & Data Flow
In this model, the Orchestrator (Leader) distributes independent research domains to specialized agents. Unlike a simple parallel execution, these agents use `SendMessage` to share discoveries that might impact another agent's scope [skills/harness/references/team-examples.md:52-58]().

**Code Entity Mapping:**
- **Orchestrator Logic:** Defined in the orchestrator skill (Logic for `TeamCreate` and `TaskCreate`) [skills/harness/references/team-examples.md:33-50]().
- **Agent Definitions:** `.claude/agents/official-researcher.md`, `.claude/agents/media-researcher.md`, `.claude/agents/community-researcher.md`, and `.claude/agents/background-researcher.md` [skills/harness/references/team-examples.md:21-27]().
- **Shared Workspace:** `_workspace/` (Storage for `research_official.md`, `research_media.md`, etc.) [skills/harness/references/team-examples.md:36-60]().

### Implementation Diagram
The following diagram bridges the natural language workflow to the specific tool calls and file interactions used in the codebase.

"Research Team Orchestration"
```mermaid
graph TD
    subgraph "Orchestrator Context"
        START["Start Research"] --> TC["TeamCreate(research-team)"]
        TC --> TKC["TaskCreate(4 Research Tasks)"]
    end

    subgraph "Agent Team (Independent Instances)"
        OFF["official-researcher"]
        MED["media-researcher"]
        COM["community-researcher"]
        BCK["background-researcher"]
    end

    subgraph "Communication (Code Tools)"
        MED -- "SendMessage({to: 'background'})" --> BCK
        OFF -- "TaskUpdate(status: 'completed')" --> TKC
    end

    subgraph "Filesystem (Code Entity Space)"
        OFF -- "Write" --> F1["_workspace/research_official.md"]
        MED -- "Write" --> F2["_workspace/research_media.md"]
        COM -- "Write" --> F3["_workspace/research_community.md"]
        BCK -- "Write" --> F4["_workspace/research_background.md"]
    end

    F1 & F2 & F3 & F4 --> READ["Orchestrator: Read()"]
    READ --> REPORT["Final Report Generation"]
```

**Sources:** [skills/harness/references/team-examples.md:5-17](), [skills/harness/references/team-examples.md:33-68](), [skills/harness/references/agent-design-patterns.md:95-108]()

---

## 2. Novel Writing Team (Pipeline + Fan-out)

The Novel Writing Team demonstrates a **Composite Pattern**. It uses multiple phases where the execution mode shifts between **Agent Team** (for collaborative design) and **Sub-agents** (for isolated execution) [skills/harness/references/team-examples.md:84-94]().

### Phase Transitions
1.  **Phase 1 (Collaborative Design):** `worldbuilder`, `character-designer`, and `plot-architect` form a team via `TeamCreate` to ensure internal consistency via `SendMessage` [skills/harness/references/team-examples.md:154-159]().
2.  **Phase 2 (Drafting):** The team is disbanded. A `prose-stylist` is invoked as a sub-agent using the `Agent` tool to write based on the workspace files [skills/harness/references/team-examples.md:160-163]().
3.  **Phase 3 (Review):** A new team (`review-team`) of `science-consultant` and `continuity-manager` is created to check for scientific accuracy [skills/harness/references/team-examples.md:164-168]().

### Agent Definition Example: `worldbuilder.md`
The agent definition file [skills/harness/references/team-examples.md:109-149]() specifies the interaction protocols:
- **Input:** User concepts and genre requirements.
- **Output:** `_workspace/01_worldbuilder_setting.md`.
- **Protocol:** `SendMessage` to `character-designer` regarding social structures and `plot-architect` regarding conflict [skills/harness/references/team-examples.md:135-140]().

**Sources:** [skills/harness/references/team-examples.md:82-94](), [skills/harness/references/team-examples.md:153-171]()

---

## 3. Webtoon Production (Producer-Reviewer)

This team uses the **Producer-Reviewer** pattern in **Sub-agent Mode**. Since the interaction is strictly linear (Generate -> Review -> Fix), the overhead of a full Agent Team is avoided [skills/harness/references/team-examples.md:177-186]().

### Quality Control Loop
The orchestrator manages a retry loop (maximum 2 attempts) where the `webtoon-reviewer` provides a structured report (`PASS/FIX/REDO`) to the `webtoon-artist` [skills/harness/references/team-examples.md:240-246]().

| Agent | `subagent_type` | Role | Key Skill |
| :--- | :--- | :--- | :--- |
| `webtoon-artist` | Custom | Panel Image Generation | `generate-webtoon` |
| `webtoon-reviewer` | Custom | Quality Audit (Composition, Consistency) | `review-webtoon` |

### Logic Flow Diagram
"Webtoon Sub-agent Workflow"
```mermaid
graph TD
    subgraph "Main Orchestrator"
        START["Start Episode"] --> P1["Agent(prompt, subagent_type: 'webtoon-artist')"]
        P1 --> P2["Agent(prompt, subagent_type: 'webtoon-reviewer')"]
        P2 --> CHECK{"Is REDO?"}
        CHECK -- "Yes (Loop < 2)" --> P1
        CHECK -- "No / Max Retries" --> END["Finalize Episode"]
    end

    subgraph "Filesystem (Code Entity Space)"
        P1 -- "Write" --> IMG["_workspace/panels/*.png"]
        P2 -- "Read" --> IMG
        P2 -- "Write" --> RPT["_workspace/review_report.md"]
    end
```

**Sources:** [skills/harness/references/team-examples.md:175-186](), [skills/harness/references/team-examples.md:195-236](), [skills/harness/references/agent-design-patterns.md:121-131]()

---

## 4. Code Review & Migration Teams

### Code Review (Expert Pool + Discussion)
In this implementation, reviewers do not just work in parallel; they challenge each other's findings via `SendMessage` [skills/harness/references/team-examples.md:254-263]().
- **Pattern:** Fan-out/Fan-in + Real-time Discussion.
- **Protocol:** A `security-reviewer` might message a `performance-reviewer` to check if a specific security fix (e.g., SQL injection mitigation) introduces a bottleneck [skills/harness/references/team-examples.md:268-270]().

### Migration Team (Supervisor Pattern)
Used for large-scale refactoring (e.g., migrating a codebase from JavaScript to TypeScript).
- **Supervisor Role:** Analyzes the file tree and uses `TaskCreate` to populate a shared backlog [skills/harness/references/agent-design-patterns.md:133-141]().
- **Worker Agents:** Dynamically claim and update tasks using `TaskUpdate` [skills/harness/references/agent-design-patterns.md:146-147]().
- **Advantage:** Prevents the bottleneck of a fixed distribution; faster workers process more files from the shared list [skills/harness/references/agent-design-patterns.md:143-146]().

**Sources:** [skills/harness/references/team-examples.md:249-263](), [skills/harness/references/agent-design-patterns.md:133-146]()

---

## 5. QA Integration & Integration Coherence

For teams involving web development, a specialized **QA Inspector** agent is often included to catch **Boundary Mismatches** [skills/harness/references/qa-agent-guide.md:19-31]().

### Integration Coherence Verification (ICV)
The QA agent performs "Both-Sides Reading," comparing the producer and consumer code entities simultaneously [skills/harness/references/qa-agent-guide.md:122-129]().

| Verification Target | Producer Entity | Consumer Entity |
| :--- | :--- | :--- |
| **API Response** | `NextResponse.json()` in `route.ts` | `fetchJson<T>` in `hooks/` |
| **Routing** | `src/app/` file structure | `href` or `router.push` values |
| **State Machine** | `STATE_TRANSITIONS` map | `.update({ status })` calls |

**Sources:** [skills/harness/references/qa-agent-guide.md:40-98](), [skills/harness/references/qa-agent-guide.md:196-206]()

---

## Summary of Reference Implementations

| Team Type | Pattern | Execution Mode | Key Communication |
| :--- | :--- | :--- | :--- |
| **Research** | Fan-out/Fan-in | Agent Team | Discovery sharing via `SendMessage` |
| **Novel** | Composite | Mixed | Consistency sync (Team) -> Drafting (Sub) |
| **Webtoon** | Producer-Reviewer | Sub-agent | Feedback via `_workspace/review_report.md` |
| **Code Review** | Expert Pool | Agent Team | Cross-domain challenge via `SendMessage` |
| **Migration** | Supervisor | Agent Team | Dynamic allocation via `TaskCreate/Update` |

**Sources:** [skills/harness/references/team-examples.md:1-270](), [skills/harness/references/agent-design-patterns.md:81-162]()

---

# Page: Skill Authoring

# Skill Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/skill-writing-guide.md](skills/harness/references/skill-writing-guide.md)

</details>



Skill authoring is the process of defining "how" an agent performs specific tasks. While Agent Definitions (`.claude/agents/*.md`) define roles and identities, Skills (`.claude/skills/*/skill.md`) contain the procedural knowledge, constraints, and specialized tools required to execute complex workflows. Harness treats skills as the primary mechanism for extending agent capabilities beyond general reasoning.

### Skill-Centric Architecture

In the Harness ecosystem, skills are structured to be context-efficient and highly triggerable. They bridge the gap between high-level natural language instructions and concrete execution logic (scripts, templates, and API calls).

#### Natural Language to Code Entity Mapping
The following diagram illustrates how natural language requirements are transformed into structured code entities within the Harness filesystem during **Phase 4: Skill Generation**.

**Diagram: Skill Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        req["User Requirement: 'Process PDFs'"]
        goal["Goal: Extract tables & OCR"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (Filesystem)"]
        skill_dir["skills/pdf-processor/"]
        skill_md["SKILL.md (Main Logic)"]
        script_py["scripts/extract_tables.py"]
        ref_md["references/ocr-guide.md"]
        
        skill_dir --> skill_md
        skill_dir --> script_py
        skill_dir --> ref_md
    end

    req -->|"Phase 4: Skill Generation"| skill_md
    goal -->|"Phase 4: Skill Generation"| script_py
```
Sources: [skills/harness/SKILL.md:101-116](), [skills/harness/references/skill-writing-guide.md:1-17]()

---

## 4.1 Skill Writing Guide
The quality of an agent's output is directly proportional to the clarity and structure of its skills. Harness enforces specific authoring standards to ensure reliability and minimize hallucinations.

- **Pushy Descriptions**: Since the `description` in the YAML frontmatter is the only trigger mechanism, it must be written aggressively ("pushy") to ensure Claude invokes the skill when relevant [skills/harness/SKILL.md:118-126](), [skills/harness/references/skill-writing-guide.md:20-49]().
- **Why-First Logic**: Instead of just providing commands, skills explain the reasoning behind specific technical choices (e.g., using `pdfplumber` over `PyPDF2` for table structure) [skills/harness/SKILL.md:131-131](), [skills/harness/references/skill-writing-guide.md:59-74]().
- **Generalization Principle**: Skills should describe principles that apply to various inputs (e.g., detecting "amount" keywords) rather than overfitting to specific examples [skills/harness/SKILL.md:133-133](), [skills/harness/references/skill-writing-guide.md:75-89]().
- **Context Economy**: Every sentence must justify its token cost. Content that is not essential for immediate execution is moved to reference files or scripts [skills/harness/SKILL.md:132-132](), [skills/harness/references/skill-writing-guide.md:94-101]().

For details, see [Skill Writing Guide](#4.1).

Sources: [skills/harness/SKILL.md:101-136](), [skills/harness/references/skill-writing-guide.md:20-101]()

---

## 4.2 Progressive Disclosure Pattern
To prevent context window saturation, Harness employs a 3-tier loading system. This ensures that the agent only processes the information it needs for the current step of a task.

| Tier | Component | Loading Trigger | Size Target |
|:---|:---|:---|:---|
| **Tier 1** | Metadata | Always present in `available_skills` | ~100 words |
| **Tier 2** | `SKILL.md` Body | When the skill is triggered | < 500 lines |
| **Tier 3** | `references/` | Explicitly loaded by the agent when needed | Unlimited |

This pattern allows for "Domain-based splitting," where specific technical details (e.g., AWS vs. GCP configurations) are stored in separate reference files and only read if the agent identifies that specific environment [skills/harness/SKILL.md:147-160](), [skills/harness/references/skill-writing-guide.md:141-153]().

For details, see [Progressive Disclosure Pattern](#4.2).

Sources: [skills/harness/SKILL.md:137-160](), [skills/harness/references/skill-writing-guide.md:139-184]()

---

## 4.3 Orchestrator Template
An Orchestrator is a specialized skill that coordinates multiple agents into a unified workflow. It defines the "who, when, and how" of team collaboration.

**Diagram: Orchestrator Execution Flow**
```mermaid
sequenceDiagram
    participant O as "Orchestrator (Skill)"
    participant T as "TeamCreate (Tool)"
    participant A as "Agent A (Member)"
    participant B as "Agent B (Member)"

    O->>T: "TeamCreate(team_name, members)"
    O->>A: "TaskCreate: Phase 1 (Analysis)"
    A->>B: "SendMessage: Request Data"
    B-->>A: "SendMessage: Provide Data"
    A->>O: "Task status update"
    O->>O: "Consolidate Results (_workspace/)"
```
Sources: [skills/harness/SKILL.md:179-186](), [skills/harness/references/orchestrator-template.md:1-50]()

The orchestrator template provides standardized protocols for:
- **Execution Modes**: Selecting between `Agent Teams` (default), `Subagents`, or `Hybrid` modes [skills/harness/SKILL.md:46-61]().
- **Data Passing**: Protocols for `SendMessage` (real-time), `TaskCreate` (tracking), or file-based communication via the `_workspace/` directory [skills/harness/SKILL.md:182-185]().
- **Error Handling**: Strategies for handling conflicts and validation failures during orchestration [skills/harness/SKILL.md:187-192]().

For details, see [Orchestrator Template](#4.3).

Sources: [skills/harness/SKILL.md:169-202](), [skills/harness/references/orchestrator-template.md:1-100]()

---

# Page: Skill Writing Guide

# Skill Writing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/skill-writing-guide.md](skills/harness/references/skill-writing-guide.md)

</details>



This guide defines the authoring standards for creating high-quality skills within the Harness ecosystem. Skills in Harness are the "how-to" manuals for agents, distinct from agent definitions which define "who" the agent is. Adhering to these standards ensures that Claude triggers skills reliably and executes complex workflows with high precision.

## 1. Skill File Structure

Every skill created by Harness must follow a standardized directory structure to support the **Progressive Disclosure** pattern and script bundling.

### Standard Directory Layout
```text
skill-name/
├── SKILL.md (Required)
│   ├── YAML frontmatter (name, description)
│   └── Markdown body (instructions)
└── Bundled Resources (Optional)
    ├── scripts/    - Deterministic execution code (Python/JS)
    ├── references/ - Large documents loaded conditionally
    ├── assets/     - Templates, images, or static data
    └── tests/      - Evaluation metadata and test prompts
```

### Implementation Rules
- **Separation of Concerns**: Skills contain the "how" (process), while agents defined in `.claude/agents/*.md` contain the "who" (persona and protocol) [skills/harness/SKILL.md:83-84](), [skills/harness/SKILL.md:165-165]().
- **File Location**: Skills must be placed in `PROJECT_ROOT/.claude/skills/{name}/SKILL.md` [skills/harness/SKILL.md:103-103]().
- **Frontmatter**: The YAML header must include `name` and `description` [skills/harness/SKILL.md:110-110]().

**Sources:** [skills/harness/SKILL.md:105-116](), [skills/harness/SKILL.md:161-167](), [skills/harness/references/skill-writing-guide.md:1-16]()

---

## 2. YAML Frontmatter & "Pushy" Descriptions

The `description` field in the YAML frontmatter is the **only** mechanism Claude uses to decide whether to trigger a skill. Because Claude is naturally conservative about calling tools for simple tasks, descriptions must be "pushy" and explicit.

### Trigger Mechanism
Claude evaluates the `name` and `description` from the `available_skills` list. If a request seems simple (e.g., "Read this PDF"), Claude may bypass a skill using its built-in capabilities. Descriptions must emphasize complexity and professional requirements to force a trigger [skills/harness/references/skill-writing-guide.md:22-26]().

### Writing Principles
1.  **Capabilities + Situations**: State what the skill does AND specific phrases/scenarios that should trigger it [skills/harness/references/skill-writing-guide.md:30-30]().
2.  **Boundary Conditions**: Explicitly mention when NOT to use the skill to avoid over-triggering [skills/harness/references/skill-writing-guide.md:31-31]().
3.  **The "Must" Instruction**: Use forceful language like "MUST use this skill when..." to compensate for LLM conservatism [skills/harness/references/skill-writing-guide.md:32-32]().

### Comparison Table

| Quality | Example | Why it works/fails |
| :--- | :--- | :--- |
| **Bad** | `"A skill for processing data"` | Too vague; no specific file types or actions [skills/harness/references/skill-writing-guide.md:52-52](). |
| **Bad** | `"PDF related tasks"` | No trigger situations; Claude might use default tools [skills/harness/references/skill-writing-guide.md:53-53](). |
| **Good** | `"Performs all PDF operations: text/table extraction, merging, OCR. If a user mentions .pdf or asks for PDF output, MUST use this skill."` | Includes file extensions, specific tools, and a mandatory trigger clause [skills/harness/references/skill-writing-guide.md:37-41](). |

**Sources:** [skills/harness/SKILL.md:118-125](), [skills/harness/references/skill-writing-guide.md:20-54]()

---

## 3. The "Why-First" Body Style

Instructional content in `SKILL.md` should prioritize rationale over blind commands. LLMs perform better across edge cases when they understand the underlying logic.

### Logic Flow: Natural Language to Execution
The following diagram illustrates how "Why-First" instructions bridge the gap between human intent and code-level execution entities like `scripts/`.

**Diagram: Instruction Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        A["User Request"] --> B["Skill Trigger (description)"]
    end

    subgraph "Instruction Space (SKILL.md)"
        B --> C["'Why-First' Rationale"]
        C --> D["Generalization Principle"]
        D --> E["Imperative Command"]
    end

    subgraph "Code Entity Space (Execution)"
        E --> F["scripts/helper_script.py"]
        E --> G["Agent Tool Call (subagent_type)"]
    end

    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```

### Writing Rules
- **Rationale over Force**: Instead of "ALWAYS use X," explain "Use X because Y handles row/column structures better than Z" [skills/harness/references/skill-writing-guide.md:63-73]().
- **Generalization**: Avoid overfitting to specific examples. Define principles that apply to categories of data (e.g., "Convert columns with 'Revenue' or 'Amount' to numbers") [skills/harness/references/skill-writing-guide.md:75-88]().
- **Imperative Tone**: Use direct commands ("~한다", "~하라") rather than passive suggestions [skills/harness/SKILL.md:135-135](), [skills/harness/references/skill-writing-guide.md:90-92]().

**Sources:** [skills/harness/SKILL.md:129-136](), [skills/harness/references/skill-writing-guide.md:57-92]()

---

## 4. Context Economy & The 500-Line Rule

Context window space is a "public good" within a multi-agent team. Skills must be lean to prevent context overflow and performance degradation.

### The 500-Line Limit
- **The Rule**: The main `SKILL.md` body should aim for under 500 lines [skills/harness/SKILL.md:132-132]().
- **Action**: If a skill exceeds 500 lines, move details, examples, or domain-specific logic to the `references/` directory [skills/harness/SKILL.md:148-148]().

### Progressive Disclosure Tiers
Harness manages context using a 3-tier loading system:

| Tier | Component | Loading Trigger | Size Goal |
| :--- | :--- | :--- | :--- |
| **1** | Metadata (YAML) | Always in context | ~100 words [skills/harness/SKILL.md:143-143]() |
| **2** | `SKILL.md` Body | Skill is triggered | < 500 lines [skills/harness/SKILL.md:144-144]() |
| **3** | `references/` | Conditional pointer in body | Unlimited [skills/harness/SKILL.md:145-145]() |

### Reference File Standards
- **Table of Contents (ToC)**: Any reference file over 300 lines must include a ToC at the top for easy navigation [skills/harness/SKILL.md:149-149](), [skills/harness/references/skill-writing-guide.md:169-171]().
- **Domain Splitting**: For skills supporting multiple platforms (e.g., AWS vs. GCP), split instructions into `references/aws.md` and `references/gcp.md` so the agent only loads what is relevant [skills/harness/SKILL.md:152-159]().

**Sources:** [skills/harness/SKILL.md:137-160](), [skills/harness/references/skill-writing-guide.md:139-184]()

---

## 5. Script Bundling & Data Standards

To ensure deterministic behavior, repetitive or complex logic should be moved from LLM prompts into executable scripts.

### Bundling Criteria
Move logic to `scripts/` if:
1.  The same helper script is generated across multiple test runs [skills/harness/references/skill-writing-guide.md:194-194]().
2.  The task requires consistent multi-step data processing or specific dependency installations [skills/harness/references/skill-writing-guide.md:195-196]().
3.  The agent repeatedly makes the same error that requires a specific code-based workaround [skills/harness/references/skill-writing-guide.md:197-197]().

### Standardized Data Schemas
Skills should use standard JSON formats for evaluation and metadata to ensure interoperability across the harness.

**Example: `eval_metadata.json`**
Used for defining test assertions for a skill [skills/harness/references/skill-writing-guide.md:207-221]().
```json
{
  "eval_id": 0,
  "eval_name": "descriptive-name-here",
  "prompt": "사용자의 작업 프롬프트",
  "assertions": [
    "산출물에 X가 포함되어 있다",
    "Y 형식으로 파일이 생성되었다"
  ]
}
```

**Example: `timing.json`**
Must capture `total_tokens` and `duration_ms` immediately upon subagent completion, as this data is volatile and cannot be recovered later [skills/harness/references/skill-writing-guide.md:247-260]().

**Sources:** [skills/harness/SKILL.md:134-134](), [skills/harness/references/skill-writing-guide.md:188-201](), [skills/harness/references/skill-writing-guide.md:203-260]()

---

## 6. Implementation Workflow

The following diagram maps the skill creation process to the specific phases of the Harness `SKILL.md` workflow.

**Diagram: Skill Authoring Workflow**
```mermaid
flowchart TD
    Phase1["Phase 1: Domain Analysis"] --> Phase2["Phase 2: Team Architecture"]
    Phase2 --> Phase4["Phase 4: Skill Generation"]
    
    subgraph "Phase 4: Authoring Logic"
        P4_1["Draft Pushy Description"]
        P4_2["Apply Why-First Style"]
        P4_3["Check 500-Line Limit"]
        P4_3 -- "> 500 lines" --> P4_Ref["Move to references/"]
        P4_3 -- "< 500 lines" --> P4_Final["Finalize SKILL.md"]
    end
    
    Phase4 --> P4_1
    P4_Ref --> P4_Final
    P4_Final --> Phase5["Phase 5: Orchestration"]
    
    subgraph "Filesystem Artifacts"
        P4_Final --> File1[".claude/skills/NAME/SKILL.md"]
        P4_Ref --> File2[".claude/skills/NAME/references/*.md"]
        P4_Logic["Script Bundling"] --> File3[".claude/skills/NAME/scripts/*.py"]
    end
```

**Sources:** [skills/harness/SKILL.md:37-42](), [skills/harness/SKILL.md:44-76](), [skills/harness/SKILL.md:101-167](), [skills/harness/SKILL.md:169-173]()

---

# Page: Progressive Disclosure Pattern

# Progressive Disclosure Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/skill-writing-guide.md](skills/harness/references/skill-writing-guide.md)

</details>



The Progressive Disclosure Pattern is a context management strategy used by Harness to maintain high performance and accuracy in LLM-driven skills while adhering to the 500-line limit rule for skill definitions [skills/harness/SKILL.md:147-150](). It implements a 3-tier loading system that prevents context window saturation by only providing the agent with the specific information required for its current task.

### Purpose and Scope
As agents perform increasingly complex tasks, the volume of documentation, API references, and domain-specific rules can exceed the effective context window of the model, leading to "lost in the middle" phenomena or trigger failures. The Progressive Disclosure Pattern solves this by structuring skills into a hierarchical discovery system:
1.  **Metadata (Trigger):** High-level intent matching via name and description.
2.  **Skill Body (Core Logic):** Essential execution flow and "Why-First" principles in `SKILL.md`.
3.  **References (On-Demand Detail):** Deep technical specifications in the `references/` directory, loaded only when a specific domain or edge case is encountered.

Sources: [skills/harness/SKILL.md:137-150](), [skills/harness/references/skill-writing-guide.md:139-140]()

---

## The 3-Tier Loading System

The architecture of a generated skill follows a strict filesystem and content structure to enable conditional loading [skills/harness/SKILL.md:105-116]().

### Tier 1: Metadata (Name & Description)
The `description` field in the YAML frontmatter serves as the primary trigger mechanism [skills/harness/references/skill-writing-guide.md:20-22](). It must be "pushy" and explicitly state when the skill should be invoked to overcome Claude's conservative tool-calling tendencies [skills/harness/SKILL.md:118-126]().

### Tier 2: `SKILL.md` Body
The main body contains the core instructions, general principles, and the "Why-First" logic [skills/harness/references/skill-writing-guide.md:59-61](). It acts as a router to the third tier. To maintain context economy, the body is targeted to stay under 500 lines [skills/harness/SKILL.md:147-148]().

### Tier 3: `references/` Directory
The `references/` folder contains specialized markdown files [skills/harness/SKILL.md:114](). These are not loaded by default but are referenced within `SKILL.md` using conditional pointers (e.g., "If task involves AWS, refer to `references/aws.md`").

### Data Flow for Context Loading

The following diagram illustrates how the agent navigates these tiers based on the user prompt and the internal logic of the `SKILL.md` file.

**Context Discovery Flow**
```mermaid
graph TD
    subgraph "Claude_Code_Runtime"
        Prompt["User Prompt"] --> Match["available_skills Match"]
    end

    subgraph "Skill_Entity (Tier 1 & 2)"
        Match -- "name + description" --> SkillMD["SKILL.md (Main Body)"]
        SkillMD --> WhyFirst["Why-First Logic"]
    end

    subgraph "On-Demand_Reference (Tier 3)"
        WhyFirst -- "Condition: Domain A" --> RefA["references/domain-a.md"]
        WhyFirst -- "Condition: Domain B" --> RefB["references/domain-b.md"]
        WhyFirst -- "Action: Repeated Task" --> Scripts["scripts/bundled_helper.py"]
    end

    RefA -.-> Result["Task Execution"]
    RefB -.-> Result
    Scripts -.-> Result
```
Sources: [skills/harness/SKILL.md:137-160](), [skills/harness/references/skill-writing-guide.md:20-41](), [skills/harness/references/skill-writing-guide.md:139-165]()

---

## Implementation Patterns

Harness utilizes three primary implementation patterns for disclosure to optimize the context window [skills/harness/references/skill-writing-guide.md:139-186]().

### 1. Domain-Based Splitting
Large skills are divided by functional domain. For example, a BigQuery skill might separate references for Finance, Sales, and Product usage [skills/harness/references/skill-writing-guide.md:141-152](). This ensures the agent does not waste tokens on Sales metrics when the user is asking about Billing.

### 2. Conditional Detail Loading
Instructions within `SKILL.md` use explicit conditional markers. If a specific tool or sub-library is needed (e.g., `docx-js` for document generation vs. direct XML editing), the skill directs the agent to the specific reference file [skills/harness/references/skill-writing-guide.md:154-165]().

### 3. Table-of-Contents (ToC) Rules
For reference files exceeding 300 lines, a Table of Contents is mandatory at the top of the file [skills/harness/SKILL.md:149](). This allows the agent to navigate the document efficiently without processing the entire file linearly [skills/harness/references/skill-writing-guide.md:167-184]().

| Pattern | Trigger Condition | Storage Location |
| :--- | :--- | :--- |
| **Domain Splitting** | User intent shifts to a specific sub-topic | `references/{domain}.md` |
| **Conditional Detail** | Execution requires a specific technical library | `references/{tool}.md` |
| **Script Bundling** | Repeated multi-step logic identified in tests | `scripts/` |

Sources: [skills/harness/SKILL.md:147-160](), [skills/harness/references/skill-writing-guide.md:139-186]()

---

## Script Bundling and Automation

Progressive disclosure also applies to executable code. Instead of writing long scripts from scratch in every turn, Harness identifies repeated patterns during the "Validation & Testing" phase and bundles them into the skill's `scripts/` directory [skills/harness/SKILL.md:113]().

### Bundling Decision Matrix
Harness uses the following criteria to move logic from the "Instruction Space" (Markdown) to the "Code Entity Space" (Scripts) [skills/harness/references/skill-writing-guide.md:188-199]():

| Signal | Action |
| :--- | :--- |
| Helper script generated in 3/3 tests | Bundle into `scripts/` |
| Repeated `pip install` / `npm install` | Add to skill dependency list |
| Same multi-step procedure repeated | Define as standard procedure in `SKILL.md` |
| Consistent error requiring same workaround | Document in "Known Issues" section |

**Script Bundling Logic**
```mermaid
graph LR
    subgraph "Phase_6: Validation_&_Testing"
        T1["Test Run 1"] --> Logs["Transcript Analysis"]
        T2["Test Run 2"] --> Logs
        T3["Test Run 3"] --> Logs
    end

    subgraph "Harness_Decision_Engine"
        Logs -- "Pattern Identified" --> Bundler["Script Bundler"]
        Bundler -- "Create" --> ScriptFile["scripts/helper.py"]
        Bundler -- "Update" --> SkillRef["Update SKILL.md Instructions"]
    end

    subgraph "Final_Skill_Artifact"
        SkillRef --> Artifact[".claude/skills/{name}/"]
        ScriptFile --> Artifact
    end
```
Sources: [skills/harness/references/skill-writing-guide.md:188-201](), [README.md:89-90]()

---

## Data Schema Standards

To facilitate seamless transitions between the 3-tier levels and across different agents, Harness enforces standard data schemas for metadata and evaluation [skills/harness/references/skill-writing-guide.md:203-205]().

### Key Entities:
*   **`eval_metadata.json`**: Stores the prompt and assertions for testing the disclosure logic [skills/harness/references/skill-writing-guide.md:207-221]().
*   **`grading.json`**: Records the success of the skill in navigating the reference hierarchy, using strict fields like `text`, `passed`, and `evidence` [skills/harness/references/skill-writing-guide.md:223-245]().
*   **`timing.json`**: Measures token usage and duration, providing empirical data on context economy [skills/harness/references/skill-writing-guide.md:247-260]().

Sources: [skills/harness/references/skill-writing-guide.md:203-260]()

---

# Page: Orchestrator Template

# Orchestrator Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/orchestrator-template.md](skills/harness/references/orchestrator-template.md)

</details>



The Orchestrator is a specialized skill pattern within the Harness ecosystem designed to coordinate multiple agents and skills into a unified workflow. While individual skills define "how" a task is performed, the Orchestrator defines "who" performs it, in "what sequence," and which execution mode is most efficient for the given phase [skills/harness/SKILL.md:169-171]().

## Execution Modes

Harness supports three primary execution modes for orchestration, selected during the design phase based on the complexity of the task and the need for agent autonomy [skills/harness/SKILL.md:46-54]().

### 1. Agent Team Mode (Default)
This is the highest-priority mode for any collaboration involving two or more agents [skills/harness/SKILL.md:48](). It allows for real-time coordination and peer-to-peer feedback.

*   **Mechanism:** Uses `TeamCreate` to initialize the group and `TaskCreate` to manage a shared backlog [skills/harness/SKILL.md:180-185]().
*   **Communication:** Agents use `SendMessage` to negotiate, share findings, or resolve conflicts directly [skills/harness/references/orchestrator-template.md:88-92]().
*   **Lifecycle:** The Orchestrator acts as a Leader, monitoring progress via `TaskGet` and dissolving the team with `TeamDelete` upon completion [skills/harness/references/orchestrator-template.md:111-114]().

### 2. Subagent Mode
A lightweight alternative used when tasks are independent or the overhead of team communication exceeds the benefit [skills/harness/SKILL.md:53]().

*   **Mechanism:** The Orchestrator calls the `Agent` tool directly [skills/harness/SKILL.md:53]().
*   **Concurrency:** Supports parallel execution using the `run_in_background: true` parameter [skills/harness/references/orchestrator-template.md:195-201]().
*   **Lifecycle:** Subagents are transient and return results directly to the main orchestrator session [skills/harness/references/orchestrator-template.md:168]().

### 3. Hybrid Mode
Introduced in v1.2.0, this mode mixes execution types by phase (e.g., parallel data collection via Subagents followed by consensus-building via an Agent Team) [skills/harness/SKILL.md:54](), [skills/harness/references/orchestrator-template.md:219-236]().

---

## Orchestrator Implementation Logic

The following diagram maps the logical flow of an Orchestrator skill to the specific code-level tools and file conventions used in the Harness framework.

**Orchestrator Logic to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Harness this domain'"] --> B["Orchestrator Skill Trigger"]
    end

    subgraph "Code Entity Space (Execution)"
        B --> C["Phase 1: Setup"]
        C --> C1["_workspace/00_input/"]
        
        B --> D["Phase 2: Initialization"]
        D --> D1["TeamCreate() / TaskCreate()"]
        D --> D2[".claude/agents/*.md definitions"]
        
        B --> E["Phase 3: Execution Loop"]
        E --> E1["SendMessage()"]
        E --> E2["TaskUpdate() / TaskGet()"]
        E --> E3["_workspace/{phase}_{agent}_{artifact}"]
        
        B --> F["Phase 4: Integration"]
        F --> F1["Read() artifacts"]
        F --> F2["Final Output Generation"]
        
        B --> G["Phase 5: Cleanup"]
        G --> G1["TeamDelete()"]
    end

    style C1 stroke-dasharray: 5 5
    style E3 stroke-dasharray: 5 5
```
Sources: [skills/harness/references/orchestrator-template.md:37-116](), [skills/harness/SKILL.md:180-185]()

---

## Data-Passing Protocols

Orchestrators must explicitly define how data moves between agents to prevent context loss or state corruption [skills/harness/SKILL.md:170-172]().

| Strategy | Implementation | Best Use Case |
| :--- | :--- | :--- |
| **Message-Based** | `SendMessage` tool | Real-time feedback, peer-to-peer negotiation, and status pings [skills/harness/references/orchestrator-template.md:88-92](). |
| **Task-Based** | `TaskCreate` / `TaskUpdate` | Formal work handoffs and dependency management [skills/harness/references/orchestrator-template.md:69-79](). |
| **File-Based** | `_workspace/` directory | Large datasets, persistent artifacts, and cross-team handoffs [skills/harness/references/orchestrator-template.md:93-99](). |

**File Naming Convention:** `{phase}_{agent}_{artifact}.{ext}` (e.g., `03_researcher_raw.md`) [skills/harness/references/orchestrator-template.md:97-98]().

---

## Error Handling Strategies

Orchestrators are designed with the principle that "not everything will succeed." They include explicit recovery logic for common failure modes [skills/harness/references/orchestrator-template.md:134]().

| Failure Scenario | Orchestrator Strategy |
| :--- | :--- |
| **Single Agent Failure** | Leader detects idle/error -> `SendMessage` to check status -> Restart or reassign task to another member [skills/harness/references/orchestrator-template.md:138](). |
| **Data Conflict** | Do not delete conflicting data; present both versions with sources cited [skills/harness/references/orchestrator-template.md:141](). |
| **Timeout** | Collect partial results from completed agents and terminate pending ones [skills/harness/references/orchestrator-template.md:140](). |
| **Team Stalling** | Monitor via `TaskGet`; if progress lags, use `TaskUpdate` or manual intervention [skills/harness/references/orchestrator-template.md:142](). |

---

## Orchestrator Structure & Team Reconstruction

For complex workflows requiring different expertise at different stages, Harness utilizes a **Phase-based Team Reconstruction** pattern. Since only one team can be active per session, the orchestrator must cycle teams [skills/harness/SKILL.md:89]().

**Team Reconstruction Workflow**

```mermaid
sequenceDiagram
    participant O as Orchestrator (Leader)
    participant T1 as Team Alpha (Phase 2)
    participant W as _workspace/
    participant T2 as Team Beta (Phase 4)

    O->>T1: TeamCreate(Alpha)
    T1->>W: Write Phase 2 Artifacts
    O->>T1: TeamDelete()
    Note over O, W: Artifacts persist in _workspace/
    O->>T2: TeamCreate(Beta)
    T2->>W: Read Phase 2 Artifacts
    T2->>W: Write Phase 4 Artifacts
    O->>T2: TeamDelete()
```
Sources: [skills/harness/SKILL.md:89](), [skills/harness/references/orchestrator-template.md:117](), [skills/harness/references/orchestrator-template.md:260-263]().

### Team Size Guidelines
To minimize coordination overhead, the Orchestrator should scale the team size based on the number of tasks [skills/harness/references/orchestrator-template.md:79]():
*   **Standard Workload:** 2-4 agents.
*   **Task Density:** Aim for 5-6 tasks per team member to ensure focus and prevent context saturation [skills/harness/references/orchestrator-template.md:79]().

Sources: [skills/harness/SKILL.md:48-54](), [skills/harness/references/orchestrator-template.md:79]().

---

# Page: Quality Assurance & Testing

# Quality Assurance & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/agent-design-patterns.md](skills/harness/references/agent-design-patterns.md)
- [skills/harness/references/qa-agent-guide.md](skills/harness/references/qa-agent-guide.md)
- [skills/harness/references/skill-testing-guide.md](skills/harness/references/skill-testing-guide.md)

</details>



The Quality Assurance (QA) and Testing phase in Harness is the final stage of the skill and agent generation lifecycle, occurring in Phase 6 of the `harness` meta-skill workflow [skills/harness/SKILL.md:188-193](). It ensures that the generated artifacts—whether they are individual skills or complex multi-agent teams—meet functional requirements and maintain "Integration Coherence" across component boundaries.

Harness moves beyond simple static analysis by employing dynamic validation strategies, including parallel "With-skill vs. Without-skill" benchmarking and specialized QA agents designed to detect runtime defects that escape standard TypeScript compilers [skills/harness/references/qa-agent-guide.md:32-37]().

## Validation Framework Overview

The testing subsystem is divided into two primary methodologies: automated skill benchmarking and agent-based integration testing.

### 1. Skill Benchmarking (With vs. Without)
This methodology focuses on quantifying the value-add of a specific skill. By spawning two parallel subagents—one equipped with the new skill and a "baseline" agent without it—Harness measures improvements in accuracy, token efficiency, and execution time [skills/harness/references/skill-testing-guide.md:75-93]().

*   **Assertion-Based Scoring**: Objective criteria (e.g., "File X was created with valid JSON") are used to calculate a pass rate [skills/harness/references/skill-testing-guide.md:116-162]().
*   **Trigger Verification**: A suite of "should-trigger" and "should-NOT-trigger" (near-miss) queries ensures the skill's YAML description correctly invokes the model only when appropriate [skills/harness/references/skill-testing-guide.md:233-274]().

For details, see [Skill Testing & Iterative Improvement](#5.1).

### 2. Integration Coherence Verification (ICV)
When building multi-agent teams, the primary source of failure is the "Boundary Mismatch"—where two agents work correctly in isolation but fail at the connection point (e.g., an API returning camelCase while the Frontend expects snake_case) [skills/harness/references/qa-agent-guide.md:19-31]().

*   **QA Agent Role**: A specialized `qa-inspector` agent is defined in `.claude/agents/` to perform "Cross-Comparison" (reading both sides of a boundary simultaneously) [skills/harness/references/qa-agent-guide.md:178-212]().
*   **Incremental QA**: Validation is performed immediately after each module is completed, rather than waiting for the entire system build to finish [skills/harness/references/qa-agent-guide.md:131-138]().

For details, see [QA Agent Integration](#5.2).

## Testing Architecture: Code to Concept Map

The following diagram illustrates how the testing concepts map to the physical workspace structure and agent roles.

**Harness Testing Infrastructure**
```mermaid
graph TD
    subgraph "Workspace Space (_workspace/)"
        WS["_workspace/"]
        IT["iteration-N/"]
        EV["eval-descriptive-name/"]
        OUT_W["with_skill/outputs/"]
        OUT_B["without_skill/outputs/"]
        META["eval_metadata.json"]
    end

    subgraph "Agent Space (Code Entities)"
        GRADER["Grader Agent (5-1)"]
        COMP["Comparator Agent (5-2)"]
        QA_A["qa-inspector (.claude/agents/qa-inspector.md)"]
    end

    WS --> IT
    IT --> EV
    EV --> OUT_W
    EV --> OUT_B
    EV --> META

    OUT_W -- "Assertion Check" --> GRADER
    OUT_B -- "Baseline Comparison" --> GRADER
    OUT_W -- "Blind A/B Test" --> COMP
    
    QA_A -- "Cross-reads" --> OUT_W
```
**Sources:** [skills/harness/references/skill-testing-guide.md:278-308](), [skills/harness/references/skill-testing-guide.md:166-196](), [skills/harness/references/qa-agent-guide.md:174-212]()

---

## 5.1 Skill Testing & Iterative Improvement
The skill testing framework is designed to eliminate "vague" quality assessments. It relies on a rigorous iterative loop: **Write → Execute → Evaluate → Improve → Re-test** [skills/harness/references/skill-testing-guide.md:29-30]().

### Key Components
| Component | Description |
| :--- | :--- |
| **Baseline Selection** | Comparing a new skill against "No Skill" or an older version of the same skill [skills/harness/references/skill-testing-guide.md:95-101](). |
| **Assertion Scoring** | Programmatic or agent-led checks that return boolean pass/fail results [skills/harness/references/skill-testing-guide.md:116-130](). |
| **Trigger Eval** | 20+ queries to test the sensitivity of the skill's trigger description [skills/harness/references/skill-testing-guide.md:235-255](). |
| **Iterative Refinement** | Generalizing feedback to prevent "overfitting" to a single test case [skills/harness/references/skill-testing-guide.md:205-211](). |

For a deep dive into writing test prompts and managing the iteration workspace, see the [Skill Testing & Iterative Improvement](#5.1) child page.

**Sources:** [skills/harness/references/skill-testing-guide.md:1-308]()

---

## 5.2 QA Agent Integration
QA in Harness is not just "testing"; it is "Integration Coherence Verification." This methodology addresses the fact that `npm run build` or TypeScript's strict mode often fails to catch runtime contract mismatches [skills/harness/references/qa-agent-guide.md:32-37]().

### Boundary Mismatch Patterns
Harness identifies specific "Boundary Mismatches" that the QA agent is trained to find:
*   **API vs. Hook**: Shape mismatches (e.g., `{projects: []}` vs `[]`) [skills/harness/references/qa-agent-guide.md:23-25]().
*   **Path vs. Link**: File system routes not matching `href` attributes [skills/harness/references/qa-agent-guide.md:27-27]().
*   **State vs. Code**: Defined state transitions in `STATE_TRANSITIONS` missing their implementation in the logic [skills/harness/references/qa-agent-guide.md:75-86]().

**QA "Both Sides" Methodology**
```mermaid
sequenceDiagram
    participant QA as qa-inspector (Agent)
    participant P as Producer (e.g. API Route)
    participant C as Consumer (e.g. Frontend Hook)

    Note over QA: Principle: "Read Both Sides Simultaneously"
    QA->>P: Extract NextResponse.json() shape
    QA->>C: Extract fetchJson<T> generic type
    rect gray
        Note right of QA: Comparison Logic
        QA->>QA: Compare shape vs T
        QA->>QA: Check for snake_case/camelCase mismatch
    end
    QA->>C: Request fix (Line: X)
```
**Sources:** [skills/harness/references/qa-agent-guide.md:196-206](), [skills/harness/references/qa-agent-guide.md:44-54]()

For the full QA agent template and a list of the 7 real-world bug case studies, see the [QA Agent Integration](#5.2) child page.

**Sources:** [skills/harness/references/qa-agent-guide.md:1-229]()

---

# Page: Skill Testing & Iterative Improvement

# Skill Testing & Iterative Improvement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/agent-design-patterns.md](skills/harness/references/agent-design-patterns.md)
- [skills/harness/references/qa-agent-guide.md](skills/harness/references/qa-agent-guide.md)
- [skills/harness/references/skill-testing-guide.md](skills/harness/references/skill-testing-guide.md)

</details>



The Harness framework employs a rigorous "With-skill vs. Without-skill" comparative testing methodology to ensure that generated skills provide measurable value over baseline LLM capabilities. This process is formalized in Phase 6 of the Harness workflow and focuses on objective verification through parallel execution, assertion-based scoring, and trigger boundary testing.

### 1. Comparative Testing Framework

The core of the testing methodology is the simultaneous execution of two subagents to isolate the impact of a specific skill. This "A/B" testing approach ensures that the skill is actually improving performance rather than just adding context overhead.

#### 3-Tier Execution Structure
For every test prompt, the system spawns two parallel environments:
1.  **With-skill Execution**: The agent runs the prompt with the target skill loaded [skills/harness/references/skill-testing-guide.md:81-86]().
2.  **Baseline Execution**: The agent runs the identical prompt without the skill (or with a previous version) [skills/harness/references/skill-testing-guide.md:88-93]().
3.  **Data Capture**: Performance metrics (`total_tokens`, `duration_ms`) are captured immediately upon subagent completion as this data is not recoverable later [skills/harness/references/skill-testing-guide.md:102-112]().

**Entity Relationship: Testing Flow**
The following diagram illustrates how the testing logic bridges natural language prompts to the execution of `Agent` tools in specific workspace directories.

| Component | Code Entity / Path | Role |
|:---|:---|:---|
| **Test Runner** | `Phase 6: Validation & Testing` | Orchestrates the comparison loop [skills/harness/SKILL.md:203-205](). |
| **Workspace** | `_workspace/iteration-N/` | Isolated directory for artifact comparison [skills/harness/references/skill-testing-guide.md:282-302](). |
| **Metrics** | `timing.json` | Stores `total_tokens` and `duration_ms` [skills/harness/references/skill-testing-guide.md:106-112](). |

**Harness Testing Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Test Prompt (Natural Language)"]
        B["Assertions (Expectations)"]
    end

    subgraph "CodeExecutionSpace"
        C["Agent_Tool (with_skill)"]
        D["Agent_Tool (without_skill)"]
        E["_workspace/iteration-N/"]
        F["grading.json"]
    end

    A -->|"Input to"| C
    A -->|"Input to"| D
    C -->|"Outputs to"| E
    D -->|"Outputs to"| E
    B -->|"Evaluated by Grader"| F
    E -->|"Source for"| F
```
Sources: [skills/harness/references/skill-testing-guide.md:79-93](), [skills/harness/references/skill-testing-guide.md:282-302]()

---

### 2. Assertion-Based Scoring

To move beyond subjective evaluation, Harness uses specialized agents to evaluate outputs against predefined assertions.

*   **Objective Assertions**: Must be binary (True/False) and verifiable from the output (e.g., "Column X exists in the CSV") [skills/harness/references/skill-testing-guide.md:122-126]().
*   **Discrimination Check**: If an assertion passes in both "With-skill" and "Baseline" runs, it is labeled "Non-discriminating" and should be replaced with a more challenging test [skills/harness/references/skill-testing-guide.md:135-137]().
*   **Specialized Agents**: 
    *   **Grader**: Performs assertion-based scoring and evidence extraction [skills/harness/references/skill-testing-guide.md:170-178]().
    *   **Comparator**: Performs blind A/B testing to determine if the new version is qualitatively better [skills/harness/references/skill-testing-guide.md:179-189]().
    *   **Analyzer**: Identifies statistical patterns such as high-variance evaluations or cost/quality trade-offs [skills/harness/references/skill-testing-guide.md:190-196]().

**Scoring Schema Example**
The `Grader` produces a `grading.json` file following this structure [skills/harness/references/skill-testing-guide.md:141-161]():
```json
{
  "expectations": [
    { "text": "Specific header format", "passed": true, "evidence": "Line 1 matches regex" }
  ],
  "summary": { "pass_rate": 1.0, "total": 1 }
}
```
Sources: [skills/harness/references/skill-testing-guide.md:116-161](), [skills/harness/references/skill-testing-guide.md:166-196]()

---

### 3. Trigger Verification (Description Testing)

Since the `description` in the YAML frontmatter is the primary mechanism Claude uses to trigger a skill, it must be tested for both "False Negatives" (Should-Trigger) and "False Positives" (Should-NOT-Trigger) [skills/harness/SKILL.md:120-125]().

#### Near-Miss Query Testing
The framework requires 20 evaluation queries to stress-test the trigger boundary [skills/harness/references/skill-testing-guide.md:237-238]():
1.  **Should-Trigger (10 queries)**: Variations in tone, implicit requests, and edge cases where the skill is necessary [skills/harness/references/skill-testing-guide.md:245-250]().
2.  **Should-NOT-Trigger (10 queries)**: "Near-miss" queries that use similar keywords but should be handled by general knowledge or other skills. Testing for "Fibonacci functions" is considered low-value; focus on adjacent domains [skills/harness/references/skill-testing-guide.md:251-255]().

**Trigger Boundary Mapping**
```mermaid
graph LR
    subgraph "QuerySpace"
        Q1["'Process this PDF'"]
        Q2["'Extract table from PDF'"]
        Q3["'Write a PDF viewer in C++'"]
    end

    subgraph "Skill_pdf_processor"
        DESC["description: 'All PDF tasks...'"]
    end

    Q1 -->|"Matches"| DESC
    Q2 -->|"Matches (Edge)"| DESC
    Q3 -.->|"Near-Miss (Should NOT Trigger)"| DESC
```
Sources: [skills/harness/references/skill-testing-guide.md:237-255](), [skills/harness/SKILL.md:120-125]()

---

### 4. Iterative Improvement Loop

The improvement process is a recursive cycle where feedback from the `Grader` and `Analyzer` agents is used to refine the `SKILL.md` file.

1.  **Generalization**: Avoid "overfitting" the skill to the specific test prompt. Refine the underlying principle in the skill [skills/harness/references/skill-testing-guide.md:207]().
2.  **Weight Reduction**: If the agent performs unproductive steps in the transcript, remove those instructions from the skill to save context ("Lean principle") [skills/harness/references/skill-testing-guide.md:208]().
3.  **Script Bundling**: If agents repeatedly write the same helper code during tests, move that code into the skill's `scripts/` directory [skills/harness/references/skill-testing-guide.md:210]().
4.  **Incremental QA**: For multi-agent teams, QA should be performed immediately after each module is completed rather than only at the end [skills/harness/references/qa-agent-guide.md:131-137]().

**The Iteration Directory Structure**
Harness maintains a strict history of iterations in the filesystem to allow for "Rollback" and long-term trend analysis.
*   `_workspace/iteration-1/`
*   `_workspace/iteration-2/`
*   `_workspace/benchmark.json` (Aggregated stats across iterations) [skills/harness/references/skill-testing-guide.md:282-302]()

Sources: [skills/harness/references/skill-testing-guide.md:199-230](), [skills/harness/SKILL.md:203-214](), [skills/harness/references/qa-agent-guide.md:131-137]()

---

# Page: QA Agent Integration

# QA Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/agent-design-patterns.md](skills/harness/references/agent-design-patterns.md)
- [skills/harness/references/qa-agent-guide.md](skills/harness/references/qa-agent-guide.md)
- [skills/harness/references/skill-testing-guide.md](skills/harness/references/skill-testing-guide.md)

</details>



The **QA Agent Integration** guide provides the methodology for embedding specialized Quality Assurance agents within a Harness team. Unlike traditional testing which focuses on unit-level correctness, Harness QA focuses on **Integration Coherence Verification (ICV)**—detecting mismatches at the boundaries between components (e.g., API vs. Frontend) that static analysis and compilers often miss.

## 1. Boundary Mismatch Defect Patterns

Most runtime failures in multi-agent generated code occur at the "seams" where two components interact. The QA agent is specifically designed to catch these **Boundary Mismatches**.

| Pattern | Description | Example Defect |
|:---|:---|:---|
| **Data Shape Mismatch** | API returns an object/wrapper, but the consumer expects a raw array. | API returns `{ projects: [] }`, but Hook expects `SlideProject[]` [skills/harness/references/qa-agent-guide.md:25-25](). |
| **Naming Mismatch** | Case convention differences between the producer and consumer. | API uses `thumbnailUrl` (camelCase) while the Type definition uses `thumbnail_url` (snake_case) [skills/harness/references/qa-agent-guide.md:26-26](). |
| **Routing Mismatch** | Disconnect between physical file structure and logical links. | Page exists at `/dashboard/create` but the Link `href` is set to `/create` [skills/harness/references/qa-agent-guide.md:27-27](). |
| **State Transition Gap** | Logic defines a state machine, but the implementation skips a step. | `generating_template` → `template_approved` is in the map, but the update call is missing [skills/harness/references/qa-agent-guide.md:28-28](). |
| **Orphaned Endpoints** | API exists but no frontend hook or component calls it. | API exists but no corresponding hook is implemented [skills/harness/references/qa-agent-guide.md:29-29](). |
| **Async Timing Mismatch** | Consumer treats a 202 Accepted response as a final result. | API returns status immediately, but frontend tries to access background data fields [skills/harness/references/qa-agent-guide.md:30-30](). |

**Sources:** [skills/harness/references/qa-agent-guide.md:19-31]()

---

## 2. Integration Coherence Verification (ICV)

The ICV methodology requires the QA agent to perform **Cross-Comparison** rather than simple existence checks. This bridges the gap between the intended design and the actual implementation across different files.

### The "Read Both Sides" Principle
A QA agent must never validate a component in isolation. It must open the "Producer" (e.g., API route) and "Consumer" (e.g., Frontend Hook) files simultaneously to verify the contract [skills/harness/references/qa-agent-guide.md:122-130]().

#### Data Flow Verification Diagram
This diagram illustrates how the QA agent bridges the Natural Language requirements to the Code Entity Space by verifying the link between producers and consumers.

```mermaid
graph TD
    subgraph "Producer Space (Backend/Logic)"
        A["API Route: route.ts"] -- "NextResponse.json()" --> B["JSON Response Shape"]
        C["DB Schema"] -- "defines" --> D["Column Names"]
        I["STATE_TRANSITIONS Map"] -- "defines" --> J["Valid Transitions"]
    end

    subgraph "Consumer Space (Frontend/UI)"
        E["Custom Hook: use*.ts"] -- "fetchJson<T>" --> F["Type Parameter T"]
        G["UI Component"] -- "router.push()" --> H["href Path"]
        K["Action Handler"] -- ".update({status})" --> L["Status Update Code"]
    end

    subgraph "QA Agent Logic (ICV)"
        QA["QA Inspector"]
        QA -.->|"Compare Shape vs T"| B
        QA -.->|"Compare Shape vs T"| F
        QA -.->|"Verify URL Mapping"| A
        QA -.->|"Verify URL Mapping"| H
        QA -.->|"Trace Transitions"| I
        QA -.->|"Trace Transitions"| L
        QA -.->|"Field Name Sync"| D
        QA -.->|"Field Name Sync"| F
    end
```

**Sources:** [skills/harness/references/qa-agent-guide.md:44-98](), [skills/harness/references/qa-agent-guide.md:196-206]()

---

## 3. Incremental QA Strategy

Harness moves away from "Big Bang" testing at the end of a project. Instead, it employs an **Incremental QA** strategy where verification happens immediately after a module is completed [skills/harness/SKILL.md:98-98]().

1.  **Phase-Level QA**: As soon as a Backend API is generated, the QA agent verifies its shape against the intended Frontend Hook [skills/harness/references/qa-agent-guide.md:137-138]().
2.  **State-Trace QA**: Every time a status update logic is added, the agent traces the transition against the `STATE_TRANSITIONS` map [skills/harness/references/qa-agent-guide.md:75-87]().
3.  **Path-Link QA**: When new pages are added to `src/app/`, the agent immediately scans for `href` and `router.push` calls to ensure they point to valid paths [skills/harness/references/qa-agent-guide.md:61-74]().

**Sources:** [skills/harness/SKILL.md:95-99](), [skills/harness/references/qa-agent-guide.md:131-138]()

---

## 4. QA Agent Implementation

### 4.1. Agent Definition Template
When defining a QA agent in `.claude/agents/qa-inspector.md`, specific constraints must be applied to ensure it has the necessary permissions and focus.

| Requirement | Specification | Reason |
|:---|:---|:---|
| **Agent Type** | `general-purpose` | `Explore` type is read-only; QA needs to run `grep` and test scripts [skills/harness/SKILL.md:96-96](). |
| **Model** | `opus` | Highest reasoning capability required for cross-file logic comparison [skills/harness/SKILL.md:87-87](). |
| **Priority** | Integration > Spec > Design | Boundary mismatches are the highest risk for runtime crashes [skills/harness/references/qa-agent-guide.md:189-195](). |

### 4.2. Communication Protocol
The QA agent follows a strict reporting protocol within the team:
*   **To Peer Agents**: Send specific "Fix Requests" including file path, line number, and suggested fix [skills/harness/references/qa-agent-guide.md:209-209]().
*   **To Orchestrator**: Provide a structured verification report (Pass/Fail/Not Tested) [skills/harness/references/qa-agent-guide.md:211-211]().
*   **Boundary Issues**: Notify both the producer agent and the consumer agent of the mismatch [skills/harness/references/qa-agent-guide.md:210-210]().

**Sources:** [skills/harness/SKILL.md:95-99](), [skills/harness/references/qa-agent-guide.md:104-112](), [skills/harness/references/qa-agent-guide.md:178-212]()

---

## 5. Case Studies: Real-World Bug Patterns

The following table details 7 bug patterns extracted from real-world Harness executions (e.g., the SatangSlide project) that the QA Agent is specifically tasked to prevent.

| Bug Symptom | Root Cause | QA Verification Step |
|:---|:---|:---|
| `projects?.filter is not a function` | API returned object `{projects:[]}`, Hook expected array `[]`. | **ICV 2-1**: Compare `NextResponse` shape with `fetchJson<T>` [skills/harness/references/qa-agent-guide.md:222-222](). |
| Dashboard links return 404 | Missing `/dashboard/` prefix in `href` attributes. | **ICV 2-2**: Map `src/app/` paths to all `href` values [skills/harness/references/qa-agent-guide.md:223-223](). |
| Theme images not displaying | Field name mismatch: `thumbnailUrl` vs `thumbnail_url`. | **ICV 2-1**: Cross-check DB columns with API JSON keys [skills/harness/references/qa-agent-guide.md:224-224](). |
| Theme selection not saving | API endpoint existed, but no Hook was written to call it. | **ICV 2-4**: 1:1 mapping of API routes to Frontend Hooks [skills/harness/references/qa-agent-guide.md:225-225](). |
| Page stuck on "Generating..." | Missing code to transition state to `template_approved`. | **ICV 2-3**: Trace all `.update({status})` calls against map [skills/harness/references/qa-agent-guide.md:226-226](). |
| `data.failedIndices` crash | Accessing async results in a sync 202 Accepted response. | **ICV 2-1**: Verify sync/async response shape handling [skills/harness/references/qa-agent-guide.md:227-227](). |
| View Slide returns 404 | URL changed from `/projects/` to `/dashboard/projects/`. | **ICV 2-2**: Verify route group `(group)` URL resolution [skills/harness/references/qa-agent-guide.md:228-228](). |

**Sources:** [skills/harness/references/qa-agent-guide.md:216-229]()

---

# Page: Contributing & Community

# Contributing & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page outlines the standards and processes for contributing to the **Harness** project. As a meta-skill factory for Claude Code, Harness relies on a structured contribution model to ensure that generated agent teams and skills remain high-quality, maintainable, and aligned with the latest experimental features of the Claude ecosystem.

The Harness project maintains a strict commitment to transparency through defined Service Level Agreements (SLAs) for issue triage, pull request reviews, and security disclosures [CONTRIBUTING.md:9-21]().

## High-Level Overview

Contributing to Harness involves more than just code; it encompasses architectural patterns, skill templates, and documentation. The project follows a biweekly release cadence, with tags following the `vMAJOR.MINOR.PATCH` format [CONTRIBUTING.md:173-178]().

### Development & Workflow Links
*   **[Development Setup & Local Testing](#6.1)**: Covers prerequisites like Node.js ≥18, Claude Code v2.x, and the `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` flag. It also details how to use `claude plugin link` for local iteration [CONTRIBUTING.md:61-91]().
*   **[PR & Issue Workflow](#6.2)**: Detailed guide on branch naming (e.g., `feat/`, `fix/`), Conventional Commits, and the four GitHub issue templates (Bug, Feature, Question, Discussion) [CONTRIBUTING.md:111-168]().

## Response SLAs

The maintainers commit to the following response targets to ensure a predictable feedback loop for the community [CONTRIBUTING.md:13-19]().

| Surface | Target | Notes |
| :--- | :--- | :--- |
| **PR — 1st response** | < 72h | Business days; includes a label and acknowledgement. |
| **Issue Triage** | < 48h | Labeling as `bug`, `enhancement`, `question`, or `discussion`. |
| **Bug Resolve (P0/P1)** | < 14d | P0 covers data loss, security, or broken installation. |
| **Security Report** | < 7d | Initial acknowledgement; 30-day patch target. |
| **Release Cadence** | Biweekly | Every 2 weeks unless no shippable changes exist. |

Sources: [CONTRIBUTING.md:9-21]()

## Community Entry Points

Harness utilizes GitHub's native features to categorize community interactions. Users are encouraged to select the template that best fits their needs to ensure the correct triage SLA is applied.

### GitHub Issue Templates
The project provides structured forms for different types of feedback:
*   **Bug Report**: Requires Claude Code version, OS, and experimental flag state [.github/ISSUE_TEMPLATE/bug_report.yml:17-37]().
*   **Feature Request**: Asks for the "why" before the "what" and requires association with one of the 6 team-architecture patterns [.github/ISSUE_TEMPLATE/feature_request.yml:13-54]().
*   **Question**: For clarifications; users are encouraged to check existing docs first [.github/ISSUE_TEMPLATE/question.yml:13-35]().
*   **Discussions**: Hosted on GitHub Discussions for open-ended RFCs and design ideas [.github/ISSUE_TEMPLATE/config.yml:3-5]().

### Security Disclosures
Security vulnerabilities should **never** be reported via public issues. Instead, contributors should email `robin.hwang@kakaocorp.com` with the subject prefix `[harness-security]` [CONTRIBUTING.md:53-58]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-87](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-63](), [CONTRIBUTING.md:25-58]()

## Code Entity Mapping

The following diagrams illustrate how community-facing templates and contribution rules map to specific files and enforcement mechanisms within the repository.

### Contribution Pipeline: Issue to Release
This diagram shows how a user's input through GitHub templates flows through the repository's configuration files into the release process.

```mermaid
graph TD
    subgraph "Natural Language Space (GitHub UI)"
        A["Bug Report Form"]
        B["Feature Request Form"]
        C["PR Description"]
    end

    subgraph "Code Entity Space (Repository)"
        A1[".github/ISSUE_TEMPLATE/bug_report.yml"]
        B1[".github/ISSUE_TEMPLATE/feature_request.yml"]
        C1[".github/PULL_REQUEST_TEMPLATE.md"]
        D1["CONTRIBUTING.md"]
        E1["CHANGELOG.md"]
    end

    subgraph "Enforcement & Logic"
        F1["scripts/validate_skills.py"]
        G1["markdownlint"]
    end

    A --> A1
    B --> B1
    C --> C1
    D1 -- "Defines SLAs & Rules" --> A1
    D1 -- "Defines Commit Rules" --> C1
    C1 -- "Requires Update" --> E1
    E1 -- "Drives" --> Release["vMAJOR.MINOR.PATCH Tag"]
    C1 -- "Checklist item" --> F1
    C1 -- "Checklist item" --> G1
```
Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-7](), [.github/PULL_REQUEST_TEMPLATE.md:40-54](), [CONTRIBUTING.md:101-107](), [CONTRIBUTING.md:173-178]()

### Local Development Entity Mapping
This diagram maps the development setup commands to the underlying entities they interact with.

```mermaid
graph LR
    subgraph "CLI Commands"
        LC["claude plugin link ./harness"]
        EX["export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1"]
        MS["claude 'build a harness for...'"]
    end

    subgraph "Internal Logic & Files"
        PM["plugin.json"]
        AS[".claude/agents/*.md"]
        SK[".claude/skills/*/skill.md"]
        ED["docs/experimental-dependency.md"]
    end

    LC -- "Registers" --> PM
    EX -- "Satisfies" --> ED
    MS -- "Generates" --> AS
    MS -- "Generates" --> SK
```
Sources: [CONTRIBUTING.md:71-77](), [CONTRIBUTING.md:81-89](), [CONTRIBUTING.md:95-99]()

## Maintainers & Conduct

Harness adheres to the **Contributor Covenant v1.4**. Maintainers are expected to be welcoming and inclusive, critiquing ideas rather than individuals [CONTRIBUTING.md:181-188]().

For the current list of maintainers and their specific areas of expertise, please refer to the bottom of the `CONTRIBUTING.md` file.

Sources: [CONTRIBUTING.md:181-188]()

---

# Page: Development Setup & Local Testing

# Development Setup & Local Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/experimental-dependency.md](docs/experimental-dependency.md)
- [docs/quickstart.md](docs/quickstart.md)

</details>



This page provides the technical requirements and procedures for setting up a local development environment for **Harness**. It covers the necessary environment configuration, local plugin linking for iterative development, and the validation tools used to ensure code quality and skill integrity.

## Prerequisites

To develop or test Harness locally, the following environment specifications must be met:

*   **Claude Code v2.x or later**: Harness relies on the Agent Teams API introduced in version 2.0. [docs/quickstart.md:9-10]().
*   **Node.js >= 18**: Required for running local tooling and CI-related scripts. [CONTRIBUTING.md:66-66]().
*   **Git**: For version control and repository management. [CONTRIBUTING.md:67-67]().
*   **Python**: Required for executing the skill metadata validation scripts. [CONTRIBUTING.md:105-105]().

## Environment Configuration

Harness is built on top of Claude Code's **Agent Teams API**. Currently, this API is gated behind an experimental flag. Without this flag, the generated teams will fall back to single-agent execution, breaking coordination patterns such as Pipeline, Fan-out/Fan-in, and Supervisor. [docs/experimental-dependency.md:11-28]().

### The Experimental Flag
Developers must set the following environment variable in their shell profile (e.g., `.zshrc` or `.bashrc`) or within the active session:

```bash
export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1
```
[CONTRIBUTING.md:71-75]().

### API Primitives Enabled by the Flag
The following primitives are invoked by Harness and require the flag for proper orchestration:

| Primitive | Purpose |
| :--- | :--- |
| `TeamCreate` | Instantiates a multi-agent team with shared context. |
| `SendMessage` | Routes messages between team members (supervisor ↔ worker). |
| `TaskCreate` | Spawns long-running subtasks inside a team. |

[docs/experimental-dependency.md:15-19]().

## Local Development Workflow

To iterate on the Harness codebase and test changes without publishing to a marketplace, developers use the `claude plugin link` command. This creates a symlink between the local repository and the Claude Code plugin registry.

### Linking the Plugin
1.  Navigate to your local checkout of the Harness repository.
2.  Run the link command pointing to the `harness` directory.
3.  Verify the link status.

```bash
# From your checkout root
claude plugin link ./harness

# Verify the link
claude plugin list | grep harness
```
[CONTRIBUTING.md:83-89]().

### Testing the Meta-Skill
Once linked, you can trigger the Harness meta-skill locally to verify generation logic. This will scaffold agents and skills into the `.claude/` directory of your current working directory. [CONTRIBUTING.md:95-99]().

```bash
claude "build a harness for a fintech risk-assessment team"
```

### Unlinking
To revert to the production version of the plugin or remove the local link:
```bash
claude plugin unlink harness
```
[CONTRIBUTING.md:91-91]().

## Data Flow: Local Development to Execution

The following diagram illustrates how the local development environment interacts with the Claude Code CLI and the target project filesystem.

**Harness Local Development Data Flow**

```mermaid
graph TD
    subgraph "Local Environment"
        Dev["Developer"]
        Repo["Harness Repository"]
        Env["Shell: EXPERIMENTAL_AGENT_TEAMS=1"]
    end

    subgraph "Claude Code CLI"
        CLI["claude-code binary"]
        PluginRegistry["Plugin Registry"]
    end

    subgraph "Target Project Filesystem"
        AgentsDir[".claude/agents/*.md"]
        SkillsDir[".claude/skills/*/skill.md"]
    end

    Dev -->|"Modifies"| Repo
    Repo -->|"claude plugin link"| PluginRegistry
    CLI -->|"Reads Registry"| PluginRegistry
    Env -->|"Authorizes API"| CLI
    CLI -->|"Meta-skill Execution"| AgentsDir
    CLI -->|"Meta-skill Execution"| SkillsDir
```

**Sources:** [CONTRIBUTING.md:71-99](), [docs/quickstart.md:47-52]().

## Lints and Validation

Harness employs several linting and validation tools to maintain high standards for documentation and skill metadata. These should be run locally before submitting a Pull Request.

### Markdown Linting
Ensures all documentation and agent definition templates follow consistent formatting rules.
```bash
npx markdownlint '**/*.md'
```
[CONTRIBUTING.md:103-103]().

### YAML Linting
Validates GitHub issue templates and workflow configurations.
```bash
npx yaml-lint .github/
```
[CONTRIBUTING.md:104-104]().

### Skill Metadata Validation
A specialized Python script validates the structure and required fields of generated skill metadata to ensure they are compatible with Claude Code's discovery mechanism.
```bash
python scripts/validate_skills.py
```
[CONTRIBUTING.md:105-105]().

## System Entity Mapping

This diagram maps the natural language commands and environmental triggers to the specific code entities and filesystem artifacts they interact with.

**Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language / CLI"
        Prompt["'build a harness for...'"]
        Flag["export CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1"]
        LinkCmd["claude plugin link"]
    end

    subgraph "Code Entity Space"
        MetaSkill["/harness:harness (Meta-skill)"]
        TeamAPI["TeamCreate / TaskCreate / SendMessage"]
        PluginManifest["plugin.json"]
    end

    subgraph "Filesystem Artifacts"
        AgentDef[".claude/agents/"]
        SkillDef[".claude/skills/"]
    end

    Prompt --> MetaSkill
    Flag --> TeamAPI
    LinkCmd --> PluginManifest
    MetaSkill --> AgentDef
    MetaSkill --> SkillDef
    TeamAPI --> AgentDef
```

**Sources:** [CONTRIBUTING.md:71-105](), [docs/experimental-dependency.md:13-20](), [docs/quickstart.md:47-52]().

## PR and Contribution Standards

When contributing changes discovered during local testing, follow these conventions:

*   **Branch Naming**: Use `type/description` (e.g., `feat/new-pattern` or `fix/flag-detection`). [CONTRIBUTING.md:113-115]().
*   **Commit Messages**: Follow a light variant of **Conventional Commits** (e.g., `feat:`, `fix:`, `docs:`). [CONTRIBUTING.md:149-160]().
*   **SemVer Impact**:
    *   `feat!:` or `BREAKING CHANGE:` triggers a **Major** version bump.
    *   `feat:` triggers a **Minor** version bump.
    *   `fix:` triggers a **Patch** version bump.
[CONTRIBUTING.md:161-168]().

**Sources:** [CONTRIBUTING.md:113-168]().

---

# Page: PR & Issue Workflow

# PR & Issue Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides a detailed guide to the contribution workflow for the Harness project. It covers the lifecycle of an idea from its initial proposal as a GitHub issue through development, pull request (PR) review, and final release. Adhering to these standards ensures that the project maintains a high velocity while ensuring stability and clear communication for both contributors and maintainers.

## Issue Triage & Management

The Harness project uses structured GitHub Issue templates to categorize incoming requests and bug reports. Every new issue is initially labeled with `needs-triage` and is expected to be triaged within 48 hours [CONTRIBUTING.md:16-16]().

### Issue Templates

Harness provides four primary entry points for community interaction:

| Template | Purpose | Labels Applied | Required Fields |
| :--- | :--- | :--- | :--- |
| **Bug Report** | Report a defect or crash | `bug`, `needs-triage` | Claude Code version, Experimental flag state, Repro steps [.github/ISSUE_TEMPLATE/bug_report.yml:1-50]() |
| **Feature Request** | Propose new capabilities | `enhancement`, `needs-discussion` | Problem description, Proposed solution, Related pattern [.github/ISSUE_TEMPLATE/feature_request.yml:1-55]() |
| **Question** | Ask for clarification | `question`, `needs-triage` | The question, Attempted solutions [.github/ISSUE_TEMPLATE/question.yml:1-28]() |
| **Discussion** | Open-ended RFCs | N/A | Handled via GitHub Discussions [.github/ISSUE_TEMPLATE/feature_request.yml:11-11]() |

### Triage Data Flow

The following diagram illustrates how an issue moves from creation to a prioritized state in the project backlog.

**Issue Triage and Resolution Logic**
```mermaid
graph TD
    "User" -- "Submits Form" --> "IssueTemplate"["Issue Template (.github/ISSUE_TEMPLATE/)"]
    "IssueTemplate" -- "bug_report.yml" --> "BugLabel"["label: bug"]
    "IssueTemplate" -- "feature_request.yml" --> "FeatLabel"["label: enhancement"]
    
    "BugLabel" --> "SLA_Check"{"Triage SLA (< 48h)"}
    "FeatLabel" --> "SLA_Check"
    
    "SLA_Check" -- "Needs Info" --> "User"
    "SLA_Check" -- "Validated" --> "Maintainer"["Maintainer (revfactory)"]
    
    "Maintainer" -- "P0/P1 Bug" --> "FixSLA"["Resolve < 14d"]
    "Maintainer" -- "Feature" --> "Roadmap"["Tracked on Roadmap"]

    subgraph "Code Entities"
        "bug_report.yml"
        "feature_request.yml"
        "CONTRIBUTING.md"
    end
```
**Sources:** [.github/ISSUE_TEMPLATE/bug_report.yml:1-4](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-4](), [CONTRIBUTING.md:9-19]()

## Development Workflow

Once an issue is approved for implementation, contributors follow a standardized branching and commit convention.

### Branch Naming Conventions
Contributors must use the `type/short-description` format for branches [CONTRIBUTING.md:113-115]().

| Prefix | Usage | Example |
| :--- | :--- | :--- |
| `feat/` | New user-visible capability | `feat/expert-pool-variance-mode` |
| `fix/` | Bug fix | `fix/agent-teams-flag-detection` |
| `docs/` | Documentation-only changes | `docs/quickstart-guide` |
| `refactor/` | Internal structure changes (no behavior change) | `refactor/skill-loader-split` |
| `chore/` | Housekeeping, dependencies, or build tasks | `chore/upgrade-markdownlint` |
| `test/` | Adding or updating tests | `test/fan-out-fan-in-e2e` |

**Sources:** [CONTRIBUTING.md:117-124]()

### Commit Message Convention (SemVer Mapping)
Harness follows **Conventional Commits** to automate versioning and changelog generation. The commit type directly determines the Semantic Versioning (SemVer) impact [CONTRIBUTING.md:149-152]().

*   **Format:** `<type>(<scope>)!: <short summary>` [CONTRIBUTING.md:153-159]()
*   **Language:** Both English and Korean are accepted for commit summaries [CONTRIBUTING.md:127-130]().

| Commit Type | SemVer Impact | Version Bump |
| :--- | :--- | :--- |
| `feat!:` or `BREAKING CHANGE:` | **Major** | `1.x.x` → `2.0.0` |
| `feat:` | **Minor** | `1.2.x` → `1.3.0` |
| `fix:` | **Patch** | `1.2.3` → `1.2.4` |
| `docs:`, `chore:`, `refactor:`, `test:` | **None** | No release bump |

**Sources:** [CONTRIBUTING.md:161-171]()

## Pull Request Process

The PR is the primary mechanism for code review and integration. Every PR must use the provided template to ensure reviewers have sufficient context.

### PR Template Fields
The template in `.github/PULL_REQUEST_TEMPLATE.md` requires the following sections:
1.  **Summary:** 2–4 sentences on the "what" and "why" [.github/PULL_REQUEST_TEMPLATE.md:7-9]().
2.  **Motivation:** Link to the relevant issue or RFC [.github/PULL_REQUEST_TEMPLATE.md:11-17]().
3.  **Scope of Change:** Checklist of affected areas (e.g., Skill logic, Agent templates, Plugin manifest) [.github/PULL_REQUEST_TEMPLATE.md:18-30]().
4.  **Tests:** Documentation of local testing (e.g., `markdownlint`, manual reproduction) [.github/PULL_REQUEST_TEMPLATE.md:31-39]().
5.  **SemVer Impact:** Selection of Patch, Minor, or Major impact [.github/PULL_REQUEST_TEMPLATE.md:47-55]().

### Review Expectations
*   **SLA:** Maintainers aim for a first response (label + comment) within 72 business hours [CONTRIBUTING.md:13-15]().
*   **Approval:** At least one approving review from a maintainer is required for merging [CONTRIBUTING.md:142-145]().
*   **CI Checks:** PRs must pass `npx markdownlint`, `npx yaml-lint`, and `python scripts/validate_skills.py` [CONTRIBUTING.md:101-107]().

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1-59](), [CONTRIBUTING.md:101-107](), [CONTRIBUTING.md:132-146]()

## Release Cadence

Harness follows a biweekly release schedule to provide a predictable heartbeat for updates [CONTRIBUTING.md:19-19]().

### Biweekly Release Cycle
1.  **Development Phase:** Features and fixes land on the `main` branch via PRs.
2.  **Release Preparation:** The `CHANGELOG.md` is updated under the `Unreleased` section [.github/PULL_REQUEST_TEMPLATE.md:40-45]().
3.  **Tagging:** Every 2 weeks, a maintainer cuts a new tag from `main` following the `vMAJOR.MINOR.PATCH` format (e.g., `v1.3.0`) [CONTRIBUTING.md:173-178]().
4.  **Emergency Patches:** P0 fixes (security, data loss, broken install) may trigger an off-schedule patch release [CONTRIBUTING.md:19-19]().

### Contribution to Release Pipeline
The following diagram maps the contribution workflow to the underlying files and versioning logic.

**Workflow Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "UserIdea"["User Idea / Bug Report"]
        "CodeReview"["Peer Review"]
    end

    subgraph "Code Entity Space"
        "Issue"["Issue (.github/ISSUE_TEMPLATE/)"]
        "Branch"["Branch (type/description)"]
        "PR"["Pull Request (.github/PULL_REQUEST_TEMPLATE.md)"]
        "Commit"["Commit (Conventional Commits)"]
        "Changelog"["CHANGELOG.md"]
        "Manifest"["plugin.json / marketplace.json"]
    end

    "UserIdea" --> "Issue"
    "Issue" --> "Branch"
    "Branch" --> "Commit"
    "Commit" --> "PR"
    "PR" --> "CodeReview"
    "CodeReview" --> "Changelog"
    "Changelog" --> "Manifest"
    "Manifest" -- "Release" --> "Tag"["vMAJOR.MINOR.PATCH"]

    style "Issue" stroke-dasharray: 5 5
    style "PR" stroke-dasharray: 5 5
```
**Sources:** [CONTRIBUTING.md:111-140](), [CONTRIBUTING.md:149-178](), [.github/PULL_REQUEST_TEMPLATE.md:24-26]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/experimental-dependency.md](docs/experimental-dependency.md)
- [skills/harness/SKILL.md](skills/harness/SKILL.md)
- [skills/harness/references/agent-design-patterns.md](skills/harness/references/agent-design-patterns.md)
- [skills/harness/references/orchestrator-template.md](skills/harness/references/orchestrator-template.md)
- [skills/harness/references/qa-agent-guide.md](skills/harness/references/qa-agent-guide.md)
- [skills/harness/references/skill-testing-guide.md](skills/harness/references/skill-testing-guide.md)
- [skills/harness/references/skill-writing-guide.md](skills/harness/references/skill-writing-guide.md)

</details>



This page provides definitions for all codebase-specific terms, jargon, abbreviations, and domain concepts used within the Harness ecosystem. It serves as a technical reference for onboarding engineers to understand the relationship between architectural concepts and their implementation in the code.

## Core Concepts

| Term | Definition | Code Entity / Pointer |
|:---|:---|:---|
| **Harness** | The team-architecture factory for Claude Code that designs and generates domain-specific agent teams and their associated skills. | [README.md:20-28]() |
| **Meta-skill** | A skill designed specifically to create other skills and agent definitions (e.g., the `harness` skill itself). | [skills/harness/SKILL.md:6-8]() |
| **Agent Definition** | A markdown file defining an agent's persona, role, principles, and communication protocols. | [.claude/agents/]() |
| **Skill** | A bundled set of procedural instructions and resources (scripts, references) that extend an agent's capabilities. | [.claude/skills/]() |
| **Orchestrator** | A specialized skill that manages the lifecycle and coordination of an agent team using patterns like `TeamCreate`. | [skills/harness/references/orchestrator-template.md:1-3]() |
| **Progressive Disclosure** | A 3-tier loading pattern (Metadata → Body → References) used to manage LLM context windows efficiently. | [skills/harness/SKILL.md:137-145]() |
| **Harness Evolution** | A mechanism that feeds deltas (what worked/didn't) back into the factory to improve future generations. | [README.md:61-75]() |

**Sources:** [README.md:20-75](), [skills/harness/SKILL.md:1-150](), [skills/harness/references/orchestrator-template.md:1-10]()

---

## Execution Modes

Harness operates in three primary execution modes, determining how agents interact with one another.

### 1. Agent Teams (Default)
A collaborative mode where multiple independent Claude Code instances work together.
*   **TeamCreate**: Tool used by the Orchestrator to spawn the team and specify members. [skills/harness/references/orchestrator-template.md:57-67]()
*   **SendMessage**: Protocol for inter-agent communication (direct or broadcast). [skills/harness/references/agent-design-patterns.md:19-20]()
*   **TaskCreate / TaskUpdate**: Shared task list for team coordination and progress tracking. [skills/harness/references/agent-design-patterns.md:21-21]()

### 2. Subagents (Lightweight)
A hierarchical mode where a main agent invokes workers directly via the `Agent` tool.
*   **run_in_background**: Parameter used to execute multiple subagents in parallel. [skills/harness/references/orchestrator-template.md:195-201]()
*   **subagent_type**: Parameter used to specify the custom or built-in persona (e.g., `general-purpose`, `Explore`) for the worker. [skills/harness/references/agent-design-patterns.md:189-196]()

### 3. Hybrid Mode
A mode that mixes Agent Teams and Subagents across different phases of a single workflow.
*   **Implementation**: Phase-level mode specification in the orchestrator. [skills/harness/references/orchestrator-template.md:219-259]()

**Sources:** [skills/harness/references/agent-design-patterns.md:3-78](), [skills/harness/references/orchestrator-template.md:7-259]()

---

## Architectural Patterns

The system supports six standard coordination patterns for multi-agent workflows.

| Pattern | Description | Logic Implementation |
|:---|:---|:---|
| **Pipeline** | Sequential tasks where output $A$ becomes input $B$. | [skills/harness/references/agent-design-patterns.md:83-94]() |
| **Fan-out/Fan-in** | Parallel independent tasks consolidated into a single report. | [skills/harness/references/agent-design-patterns.md:95-108]() |
| **Expert Pool** | Routing requests to specialized agents based on domain. | [skills/harness/references/agent-design-patterns.md:109-120]() |
| **Producer-Reviewer** | A generation agent followed by a validation agent for quality assurance. | [skills/harness/references/agent-design-patterns.md:121-132]() |
| **Supervisor** | A central agent managing dynamic task distribution via `TaskCreate`. | [skills/harness/references/agent-design-patterns.md:133-147]() |
| **Hierarchical Delegation** | Top-down recursive delegation (limited to 2 levels). | [skills/harness/references/agent-design-patterns.md:148-161]() |

**Sources:** [skills/harness/references/agent-design-patterns.md:81-161]()

---

## Data & File Conventions

Harness enforces strict naming and storage conventions to ensure cross-agent compatibility.

*   **_workspace/**: A dedicated directory created within the project root for intermediate artifacts and inter-agent data passing. [skills/harness/references/orchestrator-template.md:50-54]()
*   **Artifact Naming**: Files follow the `{phase}_{agent}_{artifact}.{ext}` convention (e.g., `01_analyst_requirements.md`). [skills/harness/references/orchestrator-template.md:97-98]()
*   **YAML Frontmatter**: Required metadata at the top of every `SKILL.md` file, containing `name` and `description`. [skills/harness/SKILL.md:109-111]()
*   **Pushy Description**: A technique of writing skill descriptions with explicit trigger keywords to overcome LLM conservative tool-calling. [skills/harness/references/skill-writing-guide.md:20-55]()
*   **CLAUDE.md Pointer**: A minimal record in `CLAUDE.md` containing trigger rules and change history to re-trigger the harness in new sessions. [skills/harness/SKILL.md:10-15]()

**Sources:** [skills/harness/SKILL.md:10-145](), [skills/harness/references/skill-writing-guide.md:20-55](), [skills/harness/references/orchestrator-template.md:50-98]()

---

## Validation & Testing Jargon

*   **Boundary Mismatch**: A defect where two components are correct individually but fail at their interface (e.g., API response shape vs. Frontend Hook expectation). [skills/harness/references/qa-agent-guide.md:19-31]()
*   **Integration Coherence Verification (ICV)**: A methodology for cross-comparing producer and consumer codebases simultaneously. [skills/harness/references/qa-agent-guide.md:40-98]()
*   **With-skill vs. Baseline**: A testing framework that compares agent output quality with and without the generated skill. [skills/harness/references/skill-testing-guide.md:75-94]()
*   **Assertion-based Scoring**: Quantitative evaluation using boolean checks on output artifacts (e.g., `grading.json`). [skills/harness/references/skill-testing-guide.md:116-163]()
*   **Near-miss Query**: A test prompt designed to be *almost* relevant to a skill to verify that the `description` does not trigger it incorrectly. [skills/harness/references/skill-testing-guide.md:251-255]()

**Sources:** [skills/harness/references/qa-agent-guide.md:1-138](), [skills/harness/references/skill-testing-guide.md:1-274]()

---

## System Architecture Diagrams

### From Natural Language Space to Code Entity Space (Generation)

The following diagram illustrates how a user's natural language request is transformed into specific code entities within the Harness filesystem via the 6-Phase workflow.

```mermaid
graph TD
    User["User Request: 'Build a harness for X'"] -- "Phase 1: Domain Analysis" --> SkillMD["skills/harness/SKILL.md"]
    SkillMD -- "Phase 2: Pattern Selection" --> Patterns["references/agent-design-patterns.md"]
    
    subgraph "Code Entity Space (Output)"
        AgentFiles[".claude/agents/*.md"]
        SkillFiles[".claude/skills/*/SKILL.md"]
        Orchestrator[".claude/skills/orchestrator/SKILL.md"]
        ClaudeMD["CLAUDE.md (Pointers)"]
    end

    Patterns -- "Phase 3: Agent Definition" --> AgentFiles
    Patterns -- "Phase 4: Skill Generation" --> SkillFiles
    Patterns -- "Phase 5: Orchestration" --> Orchestrator
    Orchestrator -- "Phase 5-4: Pointer Registration" --> ClaudeMD
    
    Orchestrator -- "Uses Template" --> OrchTemplate["references/orchestrator-template.md"]
    SkillFiles -- "Follows Guide" --> SkillGuide["references/skill-writing-guide.md"]
```
**Sources:** [README.md:78-90](), [skills/harness/SKILL.md:10-171](), [skills/harness/references/orchestrator-template.md:1-10]()

### Orchestration Data Flow (Runtime)

This diagram shows how code entities interact during the execution of a generated Harness, utilizing the shared workspace for inter-agent communication.

```mermaid
graph LR
    subgraph "Agent Team Mode (Runtime)"
        Leader["Orchestrator Skill"] -- "TeamCreate" --> Team["Agent Team"]
        Leader -- "TaskCreate" --> TaskList["Shared Task List"]
    end

    Team -- "SendMessage" --> Team
    
    subgraph "File-based Data Passing"
        AgentA["Agent A (.claude/agents/A.md)"] -- "Write" --> ArtA["_workspace/03_A_output.md"]
        AgentB["Agent B (.claude/agents/B.md)"] -- "Read" --> ArtA
        AgentB -- "Write" --> ArtB["_workspace/03_B_output.md"]
    end

    Leader -- "Read & Integrate" --> ArtB
    Leader -- "Final Output" --> UserOut["Final Artifact"]

    style ArtA stroke-dasharray: 5 5
    style ArtB stroke-dasharray: 5 5
```
**Sources:** [skills/harness/references/orchestrator-template.md:119-132](), [skills/harness/SKILL.md:179-186]()