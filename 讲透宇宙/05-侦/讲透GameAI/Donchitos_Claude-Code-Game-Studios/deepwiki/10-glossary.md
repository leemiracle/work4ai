<!-- source: DeepWiki mcp.deepwiki.com · repo Donchitos/Claude-Code-Game-Studios · page 10 Glossary · fetched 2026-11-12 -->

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