<!-- source: DeepWiki mcp.deepwiki.com · repo cobusgreyling/loop-engineering · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-loop-context.yml](.github/workflows/release-loop-context.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/adopters.md](docs/adopters.md)
- [docs/assets/css/showcase.css](docs/assets/css/showcase.css)
- [docs/index.html](docs/index.html)
- [docs/primitives-matrix.md](docs/primitives-matrix.md)
- [examples/hermes/daily-triage.md](examples/hermes/daily-triage.md)
- [package.json](package.json)
- [scripts/ci-validate-gates.sh](scripts/ci-validate-gates.sh)
- [tools/goal-audit/package.json](tools/goal-audit/package.json)
- [tools/goal-audit/test/auditor.test.mjs](tools/goal-audit/test/auditor.test.mjs)
- [tools/goal-audit/test/fixtures/good-goal-project/AGENTS.md](tools/goal-audit/test/fixtures/good-goal-project/AGENTS.md)
- [tools/goal-audit/test/fixtures/good-goal-project/GOAL.md](tools/goal-audit/test/fixtures/good-goal-project/GOAL.md)
- [tools/goal-audit/test/fixtures/good-goal-project/package.json](tools/goal-audit/test/fixtures/good-goal-project/package.json)
- [tools/goal-audit/test/fixtures/good-goal-project/skills/goal-verifier/SKILL.md](tools/goal-audit/test/fixtures/good-goal-project/skills/goal-verifier/SKILL.md)
- [tools/loop-context/README.md](tools/loop-context/README.md)
- [tools/loop-context/dist/cli.d.ts](tools/loop-context/dist/cli.d.ts)
- [tools/loop-context/dist/context-manager.d.ts](tools/loop-context/dist/context-manager.d.ts)
- [tools/loop-context/dist/context-manager.js](tools/loop-context/dist/context-manager.js)
- [tools/loop-init/dist/cli.js](tools/loop-init/dist/cli.js)
- [tools/loop-init/src/cli.ts](tools/loop-init/src/cli.ts)

</details>



This glossary provides technical definitions for terms, jargon, and domain-specific concepts used throughout the `loop-engineering` codebase. It serves as a reference for onboarding engineers to map abstract loop concepts to concrete file structures, classes, and logic.

## Core System Terms

### Loop
A recursive, autonomous goal execution cycle where an AI agent iterates—often using sub-agents and external state—until a goal is achieved or human intervention is requested [README.md:47-48](). In code, loops are defined by the presence of a `LOOP.md` file and are supported by five primitives plus memory [README.md:115-117]().

### Readiness Level (L0–L3)
A scoring system used to determine the maturity and safety of a loop implementation.
*   **L0**: No loop infrastructure detected.
*   **L1 (Report-only)**: Discovery and triage are automated, but the loop only proposes changes or writes reports [tools/loop-init/src/cli.ts:158-160]().
*   **L2 (Assisted Action)**: The loop can perform actions (e.g., fixing CI) but requires a verifier and circuit breaker [tools/loop-init/src/cli.ts:40-41](), [tools/loop-init/src/cli.ts:156-157]().
*   **L3 (Autonomous)**: High-trust loops with full observability, cost controls, and automated verification. This repo dogfoods its own L3 implementation [docs/adopters.md:35]().

### Maker/Checker Split
An architectural pattern where the agent implementing a change (**Maker**) must be distinct from the agent validating the change (**Checker** or **Verifier**) [README.md:110-113](). This is implemented by providing a `loop-verifier` skill or agent that is separate from the primary implementation skill [tools/loop-init/src/cli.ts:138-143]().

## Implementation Primitives

### Skill
Persistent project knowledge and instructions authored in `SKILL.md` files. Skills are tool-agnostic but placed in tool-specific directories like `.grok/skills/`, `.claude/skills/`, or project-local `skills/` [tools/loop-init/src/cli.ts:127-132]().
*   **loop-triage**: Scans for new work and updates state [examples/hermes/daily-triage.md:33-38]().
*   **minimal-fix**: Implements small, scoped changes for L2 loops [tools/loop-init/src/cli.ts:180]().
*   **loop-verifier**: Independent validation agent template [tools/loop-init/src/cli.ts:167-168]().
*   **loop-guard**: The skill that manages circuit breaking for fix-capable loops [tools/loop-init/src/cli.ts:164]().

### State / Memory
A durable record of the loop's progress maintained outside the LLM's context window. It is typically stored in a `STATE.md` file or pattern-specific state files (e.g., `ci-sweeper-state.md`) [tools/loop-init/src/cli.ts:49-57]().

### Worktree
An isolated Git working directory used for safe parallel execution [docs/primitives-matrix.md:9](). Subagents use `isolation: "worktree"` to prevent collisions during simultaneous tasks [docs/primitives-matrix.md:9]().

### MCP (Model Context Protocol)
A protocol used to connect agents to external tools (GitHub, Slack, etc.). This repo ships a reference MCP server in `tools/mcp-server/` [docs/primitives-matrix.md:15]().

## Tooling and Observability

### loop-audit
A CLI tool that calculates a "Loop Readiness Score" and suggests improvements. It can generate a README badge for the project [docs/adopters.md:9-13]().

### loop-init
A scaffolding tool that copies pattern starters and injects observability files like `loop-budget.md` and `loop-run-log.md` [tools/loop-init/src/cli.ts:203-210]().

### loop-sync
A runtime tool that detects drift between the intended loop design (`LOOP.md`) and the actual progress recorded in `STATE.md` [README.md:91]().

### loop-context
A stateful memory manager and circuit breaker for long-running agent sessions. it uses a `loop-ledger.json` to track execution history [README.md:92](), [tools/loop-init/src/cli.ts:187-196]().

---

## Technical Mapping Diagrams

### Loop Anatomy to Code Entities
This diagram maps the conceptual "Anatomy of a Loop" to specific file entities and skills found in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Schedule["Schedule / Cadence"]
        Triage["Triage Work"]
        Memory["Persistent Memory"]
        Action["Perform Fix"]
        Verify["Independent Check"]
    end

    subgraph "Code Entity Space"
        WF[".github/workflows/daily-triage.yml"]
        SkillT["skills/loop-triage/SKILL.md"]
        State["STATE.md"]
        SkillF["skills/minimal-fix/SKILL.md"]
        Verifier["skills/loop-verifier/SKILL.md"]
    end

    Schedule --- WF
    Triage --- SkillT
    Memory --- State
    Action --- SkillF
    Verify --- Verifier
```
**Sources:** [README.md:117-123](), [tools/loop-init/src/cli.ts:49-57](), [tools/loop-init/src/cli.ts:138-143](), [examples/hermes/daily-triage.md:11-13]()

### Tooling Lifecycle and Data Flow
This diagram illustrates how the CLI tools interact with project files to manage the loop lifecycle.

```mermaid
flowchart LR
    Init["loop-init"] -- "scaffolds" --> Files["skills/ <br/> STATE.md <br/> loop-budget.md <br/> loop-run-log.md"]
    Files -- "analyzed by" --> Audit["loop-audit"]
    Files -- "monitored by" --> Sync["loop-sync"]
    Files -- "guarded by" --> Context["loop-context"]
    Audit -- "produces" --> Score["Readiness Score"]

    subgraph "CLI Tool Suite"
        Init
        Audit
        Sync
        Context
    end
```
**Sources:** [tools/loop-init/src/cli.ts:203-210](), [README.md:88-92](), [tools/loop-init/src/cli.ts:161-164]()

---

## Glossary Table

| Term | Implementation / File Pointer | Description |
| :--- | :--- | :--- |
| **Cadence** | `tools/loop-init/src/cli.ts` (maxRunsPerDay) | The frequency at which a loop runs, determining the daily token budget [tools/loop-init/src/cli.ts:60-71](). |
| **Circuit Breaker** | `tools/loop-context` | Logic to halt loops if they stagnate or exceed budgets, using `loop-ledger.json` [tools/loop-init/src/cli.ts:187-196](). |
| **Goal** | `LEDGER_GOAL` | A persistent objective seeded into the circuit breaker to prevent infinite loops [tools/loop-init/src/cli.ts:188-196](). |
| **Kill Switch** | `loop-budget.md` | A manual override file used to immediately pause all automated loop activity [tools/loop-init/src/cli.ts:204-205](). |
| **Pattern** | `Pattern` type | A predefined loop configuration (e.g., `pr-babysitter`, `ci-sweeper`) supported by starters [tools/loop-init/src/cli.ts:12-19](). |
| **Token Cap** | `dailyCap` | The maximum number of tokens a loop is allowed to consume per day [tools/loop-init/src/cli.ts:60-71](). |

**Sources:** [tools/loop-init/src/cli.ts:12-71](), [tools/loop-init/src/cli.ts:187-196](), [README.md:88-94]()