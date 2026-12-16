<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 8 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/curious-bears-zip.md](.changeset/curious-bears-zip.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTEXT.md](CONTEXT.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/INVENTORY-MANIFEST.json](docs/INVENTORY-MANIFEST.json)
- [docs/INVENTORY.md](docs/INVENTORY.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.39.0-rc.4.md](docs/RELEASE-v1.39.0-rc.4.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [get-shit-done/bin/lib/project-root.generated.cjs](get-shit-done/bin/lib/project-root.generated.cjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sdk/package.json](sdk/package.json)
- [sdk/scripts/check-project-root-fresh.mjs](sdk/scripts/check-project-root-fresh.mjs)
- [sdk/scripts/gen-project-root.mjs](sdk/scripts/gen-project-root.mjs)
- [sdk/scripts/gen-state-document.ts](sdk/scripts/gen-state-document.ts)
- [tests/workflow-shell-pinning.test.cjs](tests/workflow-shell-pinning.test.cjs)

</details>



## Purpose and Scope

This section provides in-depth coverage of advanced features and architectural patterns in GSD (Get Shit Done) for power users and contributors who require fine-grained knowledge of internal mechanisms. These advanced topics optimize project execution, control agent behavior, and improve integration with existing workflows beyond the standard user guides and command references.

Key advanced areas include:

- Parallel Execution and Waves  
- Checkpoints and User Interaction  
- Deviation Rules  
- Quick Mode  
- Git Integration and Branching  
- Brownfield Projects  
- Auto-Advance and Workflow Chaining  
- Test-Driven Development (TDD)  
- Model Profiles and Cost Optimization  
- Local Patch Preservation  
- Spike and Sketch Workflows  
- Namespace Meta-Skills  
- Skill Surface Budgeting

For foundational understanding, refer to [Development Lifecycle](#3.2), and for agent behaviors see [Agent Reference](#6).

---

## Overview of Advanced Features

GSD offers a rich set of features to address complex workflows, optimize AI runtimes, and handle real-world project scenarios. These features are often toggled via configuration or invoked through dedicated commands:

| Feature                  | Command / Config                          | Purpose / Use Case                                                  |
|--------------------------|-----------------------------------------|-------------------------------------------------------------------|
| **Parallel Execution / Waves**  | `parallelization.enabled: true`             | Runs independent plans concurrently using a wave assignment algorithm to maximize throughput [docs/CONFIGURATION.md:85-91]() |
| **Checkpoint System**         | Checkpoint tasks (e.g. `type="checkpoint:*"`)  | Pauses execution for human verification, decisions, or manual actions [docs/USER-GUIDE.md:160-165]() |
| **Deviation Rules**            | Built-in automatic handling                 | Allows controlled divergence during execution for bugs, critical issues, blocking problems, or architectural concerns [docs/USER-GUIDE.md:150-165]() |
| **Quick Mode**                | `/gsd:quick`                              | Runs single or small numbers of tasks without the full phase lifecycle overhead [docs/FEATURES.md:20]() |
| **Git Integration and Branching** | Config settings for atomic commits and branch templates | Maintains clean git history with atomic commits and flexible branching (none/phase/milestone) [docs/CONFIGURATION.md:93-99]() |
| **Brownfield Projects**        | `/gsd:map-codebase`                        | Enables integration with existing codebases by codebase scanning and mapping [docs/COMMANDS.md:150]() |
| **Auto-Advance and Workflow Chaining** | `--auto` flag, workflow._auto_chain_active          | Controls automatic progression through phase steps or chaining of related workflows without interruptions [docs/FEATURES.md:24]() |
| **Test-Driven Development (TDD)** | `workflow.tdd_mode: true`                     | Enforces RED-GREEN-REFACTOR discipline and specialized task plans to optimize test coverage and code correctness [docs/CONFIGURATION.md:43-44]() |
| **Model Profiles and Cost Optimization** | `model_profile` setting, `model_overrides`           | Maps abstract model tiers (opus/sonnet/haiku) to runtime-specific models for cost/performance balance; supports dynamic escalation [docs/CONFIGURATION.md:110-146]() |
| **Local Patch Preservation**   | `/gsd:reapply-patches`                     | Preserves local source modifications when updating or changing workflows [docs/COMMANDS.md:168]() |
| **Spike and Sketch Workflows**  | `/gsd:spike` and `/gsd:sketch`              | Rapid feasibility validation and UI design prototyping with risk-ordered breakdowns and variant generation [docs/COMMANDS.md:213-241]() |
| **Namespace Meta-Skills**       | `/gsd-ns-*` commands                       | Utilizes two-stage hierarchical routing to reduce runtime prompt overhead dramatically while preserving skill discoverability [docs/COMMANDS.md:17-32]() |
| **Skill Surface Budgeting**     | `/gsd:surface`                            | Dynamically toggles clusters of skills without reinstall, using install profiles and skill-state files to optimize load and prompt cost |

Sources: [docs/CONFIGURATION.md:11-110](), [docs/FEATURES.md:10-50, 120-130](), [docs/COMMANDS.md:17-241](), [docs/USER-GUIDE.md:150-180]()

---

## Advanced Execution Architecture

### Wave-Based Parallel Execution

To improve efficiency, GSD divides plan tasks into *waves* based on dependency graphs generated by the `gsd-planner` agent. Tasks without mutual dependencies are grouped into the same wave to execute in parallel, while sequential waves depend on completion of prior waves.

This strategy balances maximizing parallelism while respecting task ordering and file ownership. Execution agents (`gsd-executor`) are spawned per task, each with fresh isolated context windows, avoiding context rot.

**Wave Execution System Diagram**

```mermaid
graph TB
    subgraph "Planning_Space"
        "gsd-planner" --> "Dependency_Analysis"
        "Dependency_Analysis" --> "Wave_Assignment"
    end

    subgraph "Execution_Space"
        "gsd-sdk query init.execute-phase" --> "Group_Plans_By_Wave"

        subgraph "Wave 1 (Parallel Tasks)"
            "gsd-executor: 01-01-PLAN.md"
            "gsd-executor: 01-02-PLAN.md"
        end

        "Group_Plans_By_Wave" --> "gsd-executor: 01-01-PLAN.md"
        "Group_Plans_By_Wave" --> "gsd-executor: 01-02-PLAN.md"

        "gsd-executor: 01-01-PLAN.md" --> "Wave1_Complete"
        "gsd-executor: 01-02-PLAN.md" --> "Wave1_Complete"

        subgraph "Wave 2 (Sequential Task)"
            "gsd-executor: 01-03-PLAN.md"
        end

        "Wave1_Complete" --> "gsd-executor: 01-03-PLAN.md"
    end

    subgraph "Post-Execution"
        "Wave 2" --> "gsd-tools state advance-plan"
        "gsd-tools state advance-plan" --> "gsd-verifier Checks"
    end
```

Sources: [docs/AGENTS.md:150-180](), [docs/USER-GUIDE.md:160-180](), [docs/ARCHITECTURE.md:122-140]()

---

### Checkpoints and User Interaction

GSD supports three main checkpoint types during execution that involve human interaction or decision-making:

- **human-verify:** Requires human confirmation after an automated step, typically post-execution verification.
- **decision:** Pauses workflow awaiting choices (e.g., approve or reject).
- **human-action:** Prompts manual intervention or external effects before continuing.

Checkpoints enable safe pauses for user input or quality gates and can spawn continuations upon resolution. Auto-approval logic is configurable for batch or unattended runs.

For details on checkpoint logic and continuation spawning, see [Checkpoints and User Interaction](#8.2).

---

### Deviation Rules

During execution, deviations from the original plan may occur. GSD classifies deviations into four categories:

- **Bug:** Implementation bugs needing fix attempts.
- **Critical:** Critical design or implementation issues.
- **Blocking:** Issues that block further progress.
- **Architectural:** Architectural divergences or significant refactors.

The system enforces limits on automated fix attempts and routes deviations to human review or checkpoint tasks when necessary.

See [Deviation Rules](#8.3) for how these rules are applied and managed.

---

### Quick Mode

The `/gsd:quick` command executes planned tasks or commands rapidly by skipping some agents (planning or checking) and using streamlined workflows. This mode is useful for running small, isolated tasks or scripts that do not require full phase orchestration.

Quick Mode trades off thorough verification and context against speed and manual control.

Details are covered under [Quick Mode](#8.4).

---

### Git Integration and Branching

GSD integrates tightly with Git to maintain clean, atomic commits per executed task. It supports multiple branching strategies configurable in `.planning/config.json`:

- **none:** No automatic branching.
- **phase:** Each phase uses a unique branch prefix.
- **milestone:** Branches correspond to milestones for long-term feature collections.

Commit message patterns are standardized to support traceability.

Refer to [Git Integration and Branching](#8.5) for configuration options, operational details, and how GSD manages clean git histories.

---

### Brownfield Projects

GSD can integrate into existing ("brownfield") codebases using `/gsd:map-codebase`. This command performs a deep analysis and mapping of the project’s source files, directory structure, and documentation to generate structured context artifacts.

This facilitates adopting GSD workflows incrementally without disrupting existing project layouts.

See [Brownfield Projects](#8.6) for usage and integration guidance.

---

### Auto-Advance and Workflow Chaining

The `--auto` flag enables workflows to proceed through multiple phases or steps without pauses or manual confirmation, facilitating end-to-end automation.

The internal flag `workflow._auto_chain_active` tracks chaining state. GSD distinguishes between chaining *Skills* (reusable modular workflows) versus chained *Tasks*.

The `--no-transition` flag prevents workflow advancement to the next phase or step, useful for controlled pauses.

Details are in [Auto-Advance and Workflow Chaining](#8.7).

---

### Test-Driven Development (TDD)

Enabling TDD mode (`workflow.tdd_mode`) configures GSD to generate plans that follow the RED-GREEN-REFACTOR cycle, creating tests first, then implementation, then refactoring.

TDD plans differ structurally to optimize context budgets and verification coverage.

See [Test-Driven Development (TDD)](#8.8) for plan format specifics and operational guidance.

---

### Model Profiles and Cost Optimization

GSD maps abstract model tiers — `quality`, `balanced`, `budget` (mapped internally to `opus`, `sonnet`, `haiku`) — to runtime-specific model identifiers. This allows seamless switching between AI runtimes (Claude Code, Gemini, Codex, etc.) without changing config logic.

**Model Tier Examples**

| Tier      | Claude Default Model          | Description                          |
|-----------|------------------------------|------------------------------------|
| Opus      | `claude-3-5-opus`             | Highest reasoning effort tier      |
| Sonnet    | `claude-3-5-sonnet`           | Standard execution tier             |
| Haiku     | `claude-3-5-haiku`            | Budget or fast tier                 |

Dynamic routing optionally escalates model tiers on failures.

Sources: [docs/CONFIGURATION.md:130-146](), [docs/FEATURES.md:38]()

---

### Local Patch Preservation

The `/gsd:reapply-patches` command allows local source patches or changes to be preserved and re-applied automatically during GSD updates, thereby avoiding loss of local manual edits when refreshing project artifacts.

Refer to [Local Patch Preservation](#8.10) for usage patterns.

---

### Spike and Sketch Workflows

GSD supports fast, exploratory workflows to validate technical feasibility or UI prototypes:

- **Spike (`/gsd:spike`):** Decomposes a technical question into prioritized risk-ordered tasks to rapidly assess risks or unknowns before fuller commitment.
- **Sketch (`/gsd:sketch`):** Generates multiple UI variants and HTML mockups for client or stakeholder review.

These workflows produce findings that can be integrated into standard discussion and planning phases.

See [Spike and Sketch Workflows](#8.11) for details on commands, task breakdown, and integration.

---

### Namespace Meta-Skills

Version 1.41 introduced a **two-stage hierarchical routing** system replacing the prior flat listing of 86 skills with six namespace routers:

- `gsd:workflow` — phase lifecycle commands  
- `gsd:project` — project management and milestones  
- `gsd:review` — quality gates and audits  
- `gsd:context` — codebase intelligence commands  
- `gsd:manage` — config, updates, workspace, thread  
- `gsd:ideate` — exploration, spike, sketch, capture  

This approach reduces cold-start system prompt overhead from about 2,150 tokens to ~120 tokens while keeping all sub-skills accessible directly.

The `--minimal` install mode further reduces overhead by limiting skills installed.

**Namespace Routing Diagram**

```mermaid
graph LR
    subgraph "User Intent (Natural Language)"
        "UserMsg[I need to review code quality]"
    end

    subgraph "Namespace Routers"
        "UserMsg" --> "Router[gsd:review]"
    end

    subgraph "Concrete Commands (Code Entity Space)"
        "Router" -- "routes to" --> "Cmd1[/gsd-code-review]"
        "Router" -- "routes to" --> "Cmd2[/gsd-debug]"
        "Router" -- "routes to" --> "Cmd3[/gsd-secure-phase]"
    end
```

Sources: [docs/COMMANDS.md:17-32](), [docs/USER-GUIDE.md:37-51](), [CHANGELOG.md:26-46]()

---

### Skill Surface Budgeting

The `/gsd:surface` command allows dynamic toggling of skill clusters without reinstalling, letting users tailor the skill footprint for faster startup or smaller context windows.

Install profiles include:

- **core:** Minimal essential skills  
- **standard:** Typical default skill set  
- **full:** Complete feature and command surface  

GSD maintains `.gsd-surface.json` to persist surface state. The `runtime-artifact-layout` module resolves skill staging paths per runtime.

See [Skill Surface Budgeting](#8.13) for management details.

---

## Related Advanced Topics and Further Reading

For deep technical detail, recommended next steps:

- [Parallel Execution and Waves](#8.1) — Wave assignment algorithm, dependency analysis, vertical-horizon slicing, and file ownership strategy.  
- [Checkpoints and User Interaction](#8.2) — Types of checkpoints, auto-approval policies, and continuation spawning.  
- [Deviation Rules](#8.3) — Classification of deviations, auto-fix limits, and resolution strategies.  
- [Quick Mode](#8.4) — Fast workflows with limited agent involvement.  
- [Git Integration and Branching](#8.5) — Commit atomicity, message conventions, and branching strategies.  
- [Brownfield Projects](#8.6) — Codebase mapping and adaptation for existing repositories.  
- [Auto-Advance and Workflow Chaining](#8.7) — Automating step progression and chaining workflows.  
- [Test-Driven Development (TDD)](#8.8) — Plan format and RED-GREEN-REFACTOR cycles.  
- [Model Profiles and Cost Optimization](#8.9) — Model tier mapping, overrides, and adaptive routing.  
- [Local Patch Preservation](#8.10) — Managing local edits through GSD updates.  
- [Spike and Sketch Workflows](#8.11) — Rapid prototyping commands and workflows.  
- [Namespace Meta-Skills](#8.12) — Hierarchical command routing and prompt cost reduction.  
- [Skill Surface Budgeting](#8.13) — Dynamic skill toggling and install profiles.

---

This page frames the landscape of GSD's advanced mechanisms and prepares the user to dive into targeted child pages for each feature's implementation and usage details.

Sources:  
- [docs/CONFIGURATION.md:11-108]()  
- [docs/FEATURES.md:1-50,120-130]()  
- [docs/COMMANDS.md:17-241]()  
- [docs/USER-GUIDE.md:150-180]()  
- [docs/AGENTS.md:150-180]()  
- [docs/ARCHITECTURE.md:120-140]()  
- [CHANGELOG.md:20-47]()

---

