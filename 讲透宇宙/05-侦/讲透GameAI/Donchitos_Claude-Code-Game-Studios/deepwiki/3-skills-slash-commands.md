<!-- source: DeepWiki mcp.deepwiki.com · repo Donchitos/Claude-Code-Game-Studios · page 3 Skills (Slash Commands) · fetched 2026-11-12 -->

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

