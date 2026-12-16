<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [agents/gsd-debugger.md](agents/gsd-debugger.md)
- [agents/gsd-executor.md](agents/gsd-executor.md)
- [agents/gsd-phase-researcher.md](agents/gsd-phase-researcher.md)
- [agents/gsd-plan-checker.md](agents/gsd-plan-checker.md)
- [agents/gsd-planner.md](agents/gsd-planner.md)
- [agents/gsd-verifier.md](agents/gsd-verifier.md)
- [commands/gsd/stats.md](commands/gsd/stats.md)
- [commands/gsd/surface.md](commands/gsd/surface.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [docs/adr/3660-runtime-artifact-layout-module.md](docs/adr/3660-runtime-artifact-layout-module.md)
- [docs/pt-BR/COMMANDS.md](docs/pt-BR/COMMANDS.md)
- [docs/pt-BR/USER-GUIDE.md](docs/pt-BR/USER-GUIDE.md)
- [docs/zh-CN/README.md](docs/zh-CN/README.md)
- [docs/zh-CN/USER-GUIDE.md](docs/zh-CN/USER-GUIDE.md)
- [get-shit-done/bin/gsd-tools.cjs](get-shit-done/bin/gsd-tools.cjs)
- [get-shit-done/bin/lib/commands.cjs](get-shit-done/bin/lib/commands.cjs)
- [get-shit-done/bin/lib/core.cjs](get-shit-done/bin/lib/core.cjs)
- [get-shit-done/bin/lib/init.cjs](get-shit-done/bin/lib/init.cjs)
- [get-shit-done/bin/lib/phase.cjs](get-shit-done/bin/lib/phase.cjs)
- [get-shit-done/bin/lib/roadmap.cjs](get-shit-done/bin/lib/roadmap.cjs)
- [get-shit-done/bin/lib/runtime-artifact-layout.cjs](get-shit-done/bin/lib/runtime-artifact-layout.cjs)
- [get-shit-done/bin/lib/state.cjs](get-shit-done/bin/lib/state.cjs)
- [get-shit-done/bin/lib/surface.cjs](get-shit-done/bin/lib/surface.cjs)
- [get-shit-done/bin/lib/verify.cjs](get-shit-done/bin/lib/verify.cjs)
- [get-shit-done/templates/discussion-log.md](get-shit-done/templates/discussion-log.md)
- [get-shit-done/workflows/stats.md](get-shit-done/workflows/stats.md)
- [get-shit-done/workflows/verify-phase.md](get-shit-done/workflows/verify-phase.md)
- [tests/agent-frontmatter.test.cjs](tests/agent-frontmatter.test.cjs)
- [tests/commands.test.cjs](tests/commands.test.cjs)
- [tests/core.test.cjs](tests/core.test.cjs)
- [tests/init.test.cjs](tests/init.test.cjs)
- [tests/phase.test.cjs](tests/phase.test.cjs)
- [tests/runtime-artifact-layout-resolve.test.cjs](tests/runtime-artifact-layout-resolve.test.cjs)
- [tests/state.test.cjs](tests/state.test.cjs)
- [tests/surface-apply.test.cjs](tests/surface-apply.test.cjs)
- [tests/surface-state.test.cjs](tests/surface-state.test.cjs)

</details>



This glossary defines technical terms, architectural patterns, and jargon specific to the **Get Shit Done (GSD)** codebase. It serves as a reference for onboarding engineers to understand the underlying mechanics of context engineering, agent orchestration, and state management.

## System Architecture Overview

The following diagram bridges the gap between the natural language concepts used in the GSD workflow and the actual code entities (files and functions) that implement them.

### Code Entity Mapping: Orchestration and State
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["/gsd:execute-phase"]
        B["Context Rot Prevention"]
        C["Goal-Backward Verification"]
        D["Model Selection"]
        E["Spike/Sketch Validation"]
    end

    subgraph "Code Entity Space"
        A1["get-shit-done/workflows/execute-phase.md"]
        A2["get-shit-done/bin/lib/init.cjs#cmdInitExecutePhase"]
        B1["get-shit-done/bin/lib/core.cjs#findProjectRoot"]
        B2["get-shit-done/bin/lib/core.cjs#reapStaleTempFiles"]
        C1["agents/gsd-verifier.md"]
        C2["get-shit-done/workflows/verify-phase.md"]
        D1["get-shit-done/bin/lib/model-profiles.cjs"]
        E1["get-shit-done/bin/gsd-tools.cjs"]
    end

    A --> A1
    A1 -- "calls" --> A2
    B --> B1
    B --> B2
    C --> C1
    C1 -- "implements" --> C2
    D --> D1
    E --> E1
```
Sources: [get-shit-done/bin/lib/init.cjs:150-188](), [get-shit-done/bin/lib/core.cjs:27-27](), [get-shit-done/bin/lib/core.cjs:93-117](), [get-shit-done/bin/lib/model-profiles.cjs:1-15](), [get-shit-done/bin/gsd-tools.cjs:1-40]()

---

## Core Definitions

### AI-SPEC.md
The design contract generated during the `/gsd:ai-integration-phase`. It locks framework selection, implementation guidance, and evaluation strategies for AI-specific features.
Sources: [docs/COMMANDS.md:180-185]()

### Advisor Mode
A state where the `gsd-advisor` agent is consulted to provide high-level guidance or skills discovery without directly modifying the codebase.
Sources: [docs/COMMANDS.md:27-28]()

### Analysis Paralysis Guard
A mechanism within `gsd-planner` and `gsd-discuss-phase` to prevent the AI from over-thinking implementation details. It enforces a "Thinking Partner" philosophy.
Sources: [agents/gsd-planner.md:123-128](), [docs/CONFIGURATION.md:118-118]()

### Atomic Commits
The practice of committing changes at the task level. The `gsd-executor` is instructed to perform a commit for every completed task in a `PLAN.md`.
Sources: [agents/gsd-executor.md:15-19](), [agents/gsd-executor.md:125-134]()

### Brownfield Project
An existing codebase that was not started with GSD. The `/gsd-map-codebase` command is used to scan and index the current state.
Sources: [README.md:81-82](), [docs/COMMANDS.md:214-215]()

### Canonical Refs
Standardized `@file` references (e.g., `@~/.claude/get-shit-done/references/mandatory-initial-read.md`) used across all agents to ensure consistent behavior.
Sources: [agents/gsd-planner.md:25-25](), [agents/gsd-executor.md:21-21]()

### Checkpoint Protocol
A structured pause in execution defined in `PLAN.md`. The `gsd-executor` stops at `type="checkpoint:*"` tasks and returns a structured message.
Sources: [agents/gsd-executor.md:107-117](), [agents/gsd-executor.md:136-139]()

### Context Rot
The quality degradation that happens as an AI fills its context window. GSD solves this by using specialized subagents with tiered context budgets.
Sources: [README.md:9-9](), [agents/gsd-planner.md:140-149]()

### Cross-AI Execution
The ability to offload work to different AI runtimes or cloud infrastructure.
Sources: [docs/CONFIGURATION.md:53-55]()

### Deviation Rules
A set of rules governing how a `gsd-executor` handles unexpected issues:
1. **Rule 1: Auto-fix bugs**: Broken behavior or logic errors.
2. **Rule 2: Auto-add missing critical functionality**: Essential security or correctness features.
3. **Rule 3: Auto-fix blocking issues**: Issues preventing task completion.
4. **Rule 4: Ask about architectural changes**: Significant structural modifications.
Sources: [agents/gsd-executor.md:145-178]()

### Disk Status
The ground-truth state of the project as determined by the filesystem (e.g., existence of phase directories) rather than the `STATE.md` file.
Sources: [get-shit-done/bin/lib/phase.cjs:148-167](), [get-shit-done/bin/lib/core.cjs:52-68]()

### Eval Review
A command (`/gsd:eval-review`) used for retroactive audit of AI phase evaluation coverage.
Sources: [docs/COMMANDS.md:187-190]()

### Explore Mode
A Socratic ideation workflow (`/gsd:explore`) for brainstorming and technical discovery.
Sources: [docs/COMMANDS.md:225-227]()

### Fast Mode
A high-speed execution path (`/gsd:fast`) for trivial inline tasks that skips subagent spawning.
Sources: [docs/COMMANDS.md:175-177]()

### Fallow Structural Review
A code quality setting that enables background structural analysis of the codebase during idle periods.
Sources: [docs/CONFIGURATION.md:63-70]()

### Gap Closure
The process of identifying and planning work for missing requirements after a phase execution, typically triggered by `/gsd-plan-phase --gaps`.
Sources: [agents/gsd-planner.md:19-19](), [docs/COMMANDS.md:149-149]()

### Goal-Backward
The verification methodology where the `gsd-verifier` starts from the roadmap goal and works backward to verify truths and artifacts.
Sources: [agents/gsd-planner.md:31-31]()

### Graduation Scan
A lightweight codebase assessment (`/gsd:scan`) used when moving from a spike/sketch phase to a formal project structure.
Sources: [docs/COMMANDS.md:229-231]()

### Gray Areas
Implementation decisions identified during `discuss-phase` to capture user intent for downstream agents.
Sources: [README.md:85-91](), [docs/COMMANDS.md:87-101]()

### Hollow Artifact
A file that exists but lacks substantive implementation (e.g., a stub or placeholder). The verifier specifically checks for these.
Sources: [get-shit-done/bin/gsd-tools.cjs:112-113]()

### Ingest-Docs
A command (`/gsd-ingest-docs`) that bootstraps or merges a `.planning/` setup from existing repository documentation.
Sources: [docs/COMMANDS.md:200-202]()

### Model Profile
A setting (`quality`, `balanced`, `budget`, `adaptive`, `inherit`) in `config.json` that determines model selection for agents.
Sources: [get-shit-done/bin/lib/core.cjs:9-10](), [docs/CONFIGURATION.md:139-142]()

### Namespace Meta-Skills
A hierarchical routing system grouping skills into six namespaces (`gsd:workflow`, `gsd:project`, `gsd:quality`, `gsd:context`, `gsd:manage`, `gsd:ideate`) to reduce token overhead.
Sources: [docs/COMMANDS.md:17-31]()

### Node Repair
A mechanism to restore or fix corrupted GSD metadata or structure.
Sources: [docs/CONFIGURATION.md:36-37]()

### Nyquist Rule (GSD Context)
A validation principle ensuring that verification density is sufficient to catch regressions.
Sources: [docs/CONFIGURATION.md:32-32](), [get-shit-done/bin/lib/core.cjs:71-71]()

### Package Legitimacy Gate
A security check in `gsd-phase-researcher` to verify package provenance and prevent slopsquatting.
Sources: [agents/gsd-phase-researcher.md:33-36]()

### Phase and Milestone
- **Phase**: A decimal-numbered unit of work (e.g., 1.0, 1.1) representing a specific goal.
- **Milestone**: A collection of phases (e.g., v1.0) that are archived together.
Sources: [get-shit-done/bin/lib/phase.cjs:42-53](), [get-shit-done/bin/gsd-tools.cjs:58-62]()

### Plan Bounce
A workflow where a plan is refined through multiple passes or external scripts before execution.
Sources: [docs/CONFIGURATION.md:48-50](), [docs/COMMANDS.md:156-157]()

### PRD Express Path
A workflow option (`/gsd-plan-phase --prd`) that skips interactive discussion by using a pre-written requirements document.
Sources: [docs/COMMANDS.md:151-151]()

### Regression Gate
A check performed during verification to ensure new changes haven't broken existing functionality.
Sources: [get-shit-done/bin/gsd-tools.cjs:114-115]()

### Runtime Artifact Layout
A module that resolves where skills and agents are staged based on the active AI runtime.
Sources: [README.md:147-147]()

### SEEDS and THREADS
- **SEEDS**: Persistent project-level skills or knowledge planted via `/gsd-plant-seed`.
- **THREADS**: Command (`/gsd-thread`) used to manage specific conversation contexts.
Sources: [docs/COMMANDS.md:237-237](), [docs/COMMANDS.md:239-239]()

### Skill Surface
The set of active GSD commands/skills available to the runtime, managed via `/gsd:surface`.
Sources: [README.md:166-166](), [get-shit-done/bin/lib/surface.cjs:1-10]()

### Slopsquatting
The practice of publishing low-quality or malicious packages with names similar to popular libraries; GSD researchers use a `Package Legitimacy Gate` to detect this.
Sources: [agents/gsd-phase-researcher.md:33-36]()

### Spec Phase
A Socratic refinement process (`/gsd-spec-phase`) that clarifies "WHAT" a phase delivers before implementation.
Sources: [docs/COMMANDS.md:117-120]()

### Spike and Sketch
- **Spike**: Rapid feasibility experiments (`/gsd:spike`) to validate technical approaches.
- **Sketch**: UI/UX exploration (`/gsd:sketch`) producing mockup variants.
Sources: [docs/COMMANDS.md:218-223]()

### Thin Orchestrator
The pattern where a primary agent manages the workflow and state while spawning specialized subagents for technical tasks.
Sources: [agents/gsd-planner.md:3-3](), [agents/gsd-executor.md:3-3]()

### UAT (User Acceptance Testing)
A verification step where the AI identifies items that require manual human confirmation.
Sources: [get-shit-done/bin/gsd-tools.cjs:74-77]()

### Vertical Slices
The planning philosophy of decomposing work into parallel-optimized plans that deliver end-to-end functionality.
Sources: [agents/gsd-planner.md:29-30]()

### Waves
A group of plans within a phase that can be executed in parallel because they share the same dependency depth.
Sources: [get-shit-done/bin/gsd-tools.cjs:37-37](), [docs/CONFIGURATION.md:85-92]()

### Workstream
A specific session or thread of work, managed via `planning-workspace.cjs`.
Sources: [get-shit-done/bin/lib/core.cjs:24-26]()

### YOLO Mode
A high-speed execution mode that auto-approves decisions.
Sources: [docs/CONFIGURATION.md:137-137]()

---

## Data Flow: Phase Execution

The following diagram illustrates how terms like **Waves**, **Thin Orchestrator**, and **Atomic Commits** interact during the `execute-phase` workflow.

### Execution Data Flow
```mermaid
sequenceDiagram
    participant O as Thin Orchestrator
    participant S as GSD SDK (gsd-tools.cjs)
    participant E as gsd-executor (Subagent)
    participant G as Git Repository

    O->>S: state load (PHASE_ARG)
    S-->>O: Return JSON (plans, waves, config)
    loop Wave N
        Note over O: Grouping plans by wave assignment
        O->>E: Spawn Task(agent="gsd-executor")
        Note over E: Context: load_project_state
        loop Task M in Plan
            E->>E: Execute (type="auto")
            E->>E: Apply Deviation Rules (1-4)
            E->>G: commit (task_commit_protocol)
        end
        E-->>O: Return SUMMARY.md + Commit Hashes
    end
    O->>S: state update-progress
```
Sources: [get-shit-done/bin/gsd-tools.cjs:15-28](), [agents/gsd-executor.md:70-90](), [agents/gsd-executor.md:119-141](), [agents/gsd-executor.md:145-178]()