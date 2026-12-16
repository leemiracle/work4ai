<!-- source: DeepWiki mcp.deepwiki.com · repo revfactory/harness · page 2 Core Architecture · fetched 2026-11-13 -->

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

