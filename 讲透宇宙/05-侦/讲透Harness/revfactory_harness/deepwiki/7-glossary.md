<!-- source: DeepWiki mcp.deepwiki.com · repo revfactory/harness · page 7 Glossary · fetched 2026-11-13 -->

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