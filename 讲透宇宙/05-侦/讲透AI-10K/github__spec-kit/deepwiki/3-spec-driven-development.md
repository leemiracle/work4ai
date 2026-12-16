<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 3 Spec-Driven Development · fetched 2026-11-19 -->

# Spec-Driven Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/community/friends.md](docs/community/friends.md)
- [docs/community/walkthroughs.md](docs/community/walkthroughs.md)
- [docs/concepts/complex-features.md](docs/concepts/complex-features.md)
- [docs/concepts/sdd.md](docs/concepts/sdd.md)
- [docs/concepts/spec-of-specs.md](docs/concepts/spec-of-specs.md)
- [docs/concepts/spec-persistence.md](docs/concepts/spec-persistence.md)
- [docs/docfx.json](docs/docfx.json)
- [docs/guides/evolving-specs.md](docs/guides/evolving-specs.md)
- [docs/guides/existing-projects.md](docs/guides/existing-projects.md)
- [docs/history.md](docs/history.md)
- [docs/images/spec-kit-logo.webp](docs/images/spec-kit-logo.webp)
- [docs/index.md](docs/index.md)
- [docs/install/pypi.md](docs/install/pypi.md)
- [docs/installation.md](docs/installation.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/template/public/main.css](docs/template/public/main.css)
- [docs/toc.yml](docs/toc.yml)
- [docs/upgrade.md](docs/upgrade.md)
- [spec-driven.md](spec-driven.md)
- [templates/commands/analyze.md](templates/commands/analyze.md)
- [templates/commands/checklist.md](templates/commands/checklist.md)
- [templates/commands/clarify.md](templates/commands/clarify.md)
- [templates/commands/constitution.md](templates/commands/constitution.md)
- [templates/commands/implement.md](templates/commands/implement.md)
- [templates/commands/plan.md](templates/commands/plan.md)
- [templates/commands/specify.md](templates/commands/specify.md)
- [templates/commands/tasks.md](templates/commands/tasks.md)
- [templates/plan-template.md](templates/plan-template.md)
- [templates/spec-template.md](templates/spec-template.md)
- [templates/tasks-template.md](templates/tasks-template.md)

</details>



This page explains the Spec-Driven Development (SDD) methodology implemented by Spec Kit. It covers the philosophy of executable specifications, the structured workflow phases (constitution → specify → plan → tasks → implement), and the technical implementation via commands, scripts, and templates.

## The Core Philosophy: Power Inversion

Traditional software development treats code as the primary source of truth. Specifications (PRDs, design docs) are often discarded or become outdated as the "real work" of coding progresses. SDD inverts this relationship: **specifications don't serve code; code serves specifications** [[spec-driven.md:5-7]]().

Key tenets of this inversion include:
*   **Specifications as Executable Assets**: Specifications and implementation plans are precise enough to generate working code via AI agents [[spec-driven.md:9-11]]().
*   **Intent-Driven Development**: The development team focuses on expressing the **what** and **why** (intent) in natural language, rather than just the tech stack [[spec-driven.md:13-13]]().
*   **The Single Source of Truth**: Maintaining software means evolving the `spec.md` and `plan.md`. Debugging involves fixing the specification or the implementation plan that generated the incorrect code [[spec-driven.md:15-15]]().

**Sources:** [[spec-driven.md:5-17]]()

---

## The SDD Workflow Phases

The workflow is a structured pipeline that transforms a vague idea into a verified implementation through a series of artifacts. Spec Kit provides a built-in workflow system to orchestrate these steps [[docs/toc.yml:38-41]]().

### 1. Constitution Phase (`/speckit.constitution`)
Before any features are built, the project establishes its governing principles. This creates a `constitution.md` file (typically in `.specify/memory/`) that acts as a permanent context for the AI agent [[docs/quickstart.md:54-56]]().
*   **Logic**: The command establishes project-specific values, such as architecture style and security requirements [[docs/quickstart.md:59-60]]().
*   **Persistence**: The constitution is written to `.specify/memory/constitution.md` [[templates/commands/constitution.md:77-78]]() and is read by all downstream commands to ensure compliance [[templates/commands/plan.md:64-64]]().

### 2. Specification Phase (`/speckit.specify`)
The user provides a natural language description. The agent creates a new feature directory and initializes a `spec.md` file [[templates/commands/specify.md:80-98]]().
*   **Directory Scaffolding**: Spec Kit tracks the active feature via `.specify/feature.json` [[templates/commands/specify.md:99-105]]().
*   **Resolution**: The `spec-template` is resolved through the resolution stack (overrides → presets → extensions → core) [[templates/commands/specify.md:96-97]]().
*   **Refinement**: Users use `/speckit.clarify` to detect ambiguity using a structured taxonomy (Functional, Domain, UX, Non-Functional) and fold answers back into the spec [[templates/commands/clarify.md:58-97]]().

### 3. Planning Phase (`/speckit.plan`)
The agent maps requirements to a specific tech stack. It generates a `plan.md` using the resolved `plan-template.md` [[templates/commands/plan.md:2-15]]().
*   **Phased Research (Phase 0)**: The agent identifies unknowns and documents technical context in `research.md` [[templates/commands/plan.md:114-135]]().
*   **Design Artifacts (Phase 1)**: It defines the `data-model.md`, interface `contracts/`, and a `quickstart.md` validation guide [[templates/commands/plan.md:137-158]]().
*   **Constitution Check**: A mandatory gate that evaluates the design against the principles in `constitution.md` [[templates/commands/plan.md:68-69]]().

### 4. Task Generation Phase (`/speckit.tasks`)
The agent breaks the plan into actionable, dependency-ordered tasks in `tasks.md` [[templates/commands/tasks.md:2-15]]().
*   **Dependency Ordering**: Tasks are organized into phases: Setup, Foundational, and one phase per User Story in priority order [[templates/commands/tasks.md:84-86]]().
*   **Verification**: Each phase must include independent test criteria to ensure the story is testable in isolation [[templates/commands/tasks.md:87-87]]().

### 5. Implementation Phase (`/speckit.implement`)
The agent executes the tasks in `tasks.md` in dependency order [[templates/commands/implement.md:2-7]]().
*   **Gatekeeping**: Before implementation, it reads the `checklists/` directory. If any checklist (like `requirements.md` or `ux.md`) has unchecked items, it stops and prompts the user [[templates/commands/implement.md:56-85]]().
*   **Verification**: The process concludes with `/speckit.converge`, which checks the codebase against the artifacts and appends missing tasks if gaps are found [[docs/quickstart.md:118-125]]().

**Sources:** [[docs/quickstart.md:15-125]](), [[templates/commands/specify.md:1-115]](), [[templates/commands/plan.md:1-158]](), [[templates/commands/tasks.md:1-141]](), [[templates/commands/implement.md:1-133]]()

---

## Technical Architecture: Data Flow

The following diagram illustrates how Spec Kit bridges "Natural Language Space" (User Intent) to "Code Entity Space" (Files and Scripts).

**Artifact Pipeline and Code Entity Mapping**
```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        Intent["User Feature Description"]
        ConstInput["Project Principles"]
    end

    subgraph Logic_Layer ["Logic Layer (Scripts & CLI)"]
        SpecifyCLI["specify CLI"]
        UpdateContext["update-agent-context script"]
        CheckPrereq["check-prerequisites script"]
    end

    subgraph Code_Entity_Space ["Code Entity Space (Artifacts)"]
        ConstFile[".specify/memory/constitution.md"]
        FeatureJSON[".specify/feature.json"]
        SpecFile["specs/NNN-name/spec.md"]
        PlanFile["specs/NNN-name/plan.md"]
        TasksFile["specs/NNN-name/tasks.md"]
        AgentFile["CLAUDE.md / GEMINI.md / .windsurf/..."]
        SourceCode["/src/**/*"]
    end

    Intent -->|"/speckit.specify"| SpecFile
    ConstInput -->|"/speckit.constitution"| ConstFile
    
    SpecFile -->|"/speckit.plan"| PlanFile
    PlanFile -->|Update Context| UpdateContext
    
    UpdateContext -->|Syncs Path| AgentFile
    FeatureJSON -.->|Reference| SpecFile
    
    PlanFile -->|"/speckit.tasks"| TasksFile
    
    TasksFile -->|"/speckit.implement"| CheckPrereq
    CheckPrereq -->|Verifies Tasks| SourceCode
    
    SpecifyCLI -->|Orchestrates| Logic_Layer
```
**Sources:** [[docs/quickstart.md:13-15]](), [[docs/quickstart.md:51-121]](), [[CONTRIBUTING.md:77-82]](), [[templates/commands/specify.md:99-105]]()

---

## Spec Persistence Models

Spec Kit supports different ways of evolving specifications over time [[docs/toc.yml:60-61]]():

*   **Flow-Forward**: Artifacts are generated sequentially. Changes to the spec require re-running planning and task generation to propagate changes.
*   **Flow-Back**: As implementation details emerge, the agent updates the `plan.md` or `spec.md` to reflect the reality of the code [[spec-driven.md:15-17]]().
*   **Living Spec**: The specification remains the primary source of truth for the lifetime of the feature. The `/speckit.converge` command ensures the code and spec stay in sync [[docs/quickstart.md:118-120]]().

**Sources:** [[docs/quickstart.md:118-125]](), [[spec-driven.md:15-17]]()

---

## Handling Complexity: Spec-of-Specs

For large features, Spec Kit encourages decomposition via the **Spec-of-Specs** model [[docs/toc.yml:62-65]]().
*   **Decomposition**: A high-level feature is broken into sub-features, each with its own directory under `specs/` [[templates/commands/specify.md:80-93]]().
*   **Phased Implementation**: Implementation can be scoped to specific user stories or sub-phases to maintain manageable context windows for AI agents [[templates/commands/implement.md:112-113]]().

**Sources:** [[templates/commands/specify.md:80-93]](), [[templates/commands/implement.md:112-113]]()

---

## Implementation Detail: Task Execution

The `/speckit.tasks` command uses `check-prerequisites` scripts to gather context about the current feature directory and available documentation.

**Task Parsing and Implementation Flow**
```mermaid
flowchart LR
    subgraph Input_Processing ["Input Processing"]
        Prereq["check-prerequisites script"]
        ReadPlan["Read plan.md\n(Extracts Tech Stack)"]
    end

    subgraph Task_Generation ["Task Generation"]
        direction TB
        Tmpl["tasks-template.md"]
        Rules["Task Rules:\n1. Group by Story\n2. Priority Order\n3. File Paths"]
    end

    subgraph Implementation_Loop ["Implementation Loop"]
        Parse["Parse tasks.md"]
        Gate["Check checklist/ state"]
        Code["Write Code"]
        Update["Mark [x] in tasks.md"]
    end

    Prereq --> ReadPlan
    ReadPlan --> Tmpl
    Tmpl --> Rules
    Rules -->|Generates| TasksFile["tasks.md"]
    TasksFile --> Parse
    Parse --> Gate
    Gate --> Code
    Code --> Update
    Update --> Parse
```
**Sources:** [[templates/commands/tasks.md:12-15]](), [[templates/commands/tasks.md:62-93]](), [[templates/commands/implement.md:56-85]]()

### The Task Format
Tasks generated into `tasks.md` serve as the execution plan. They must follow a strict checklist format including:
*   **Checkbox and ID**: For tracking progress.
*   **Labels**: Such as `[P]` for parallelizable tasks.
*   **File Paths**: Explicit paths for every implementation task to minimize agent navigation errors [[templates/commands/tasks.md:89-92]]().

**Sources:** [[templates/commands/tasks.md:82-93]](), [[templates/commands/implement.md:91-98]]()

---

