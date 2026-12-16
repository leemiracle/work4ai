<!-- source: DeepWiki mcp.deepwiki.com · repo cobusgreyling/loop-engineering · page 5 CLI Tooling · fetched 2026-11-19 -->

# CLI Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/assets/css/showcase.css](docs/assets/css/showcase.css)
- [docs/index.html](docs/index.html)
- [tools/loop-audit/CHANGELOG.md](tools/loop-audit/CHANGELOG.md)
- [tools/loop-audit/README.md](tools/loop-audit/README.md)
- [tools/loop-audit/package-lock.json](tools/loop-audit/package-lock.json)
- [tools/loop-audit/package.json](tools/loop-audit/package.json)
- [tools/loop-cost/package.json](tools/loop-cost/package.json)
- [tools/loop-init/package.json](tools/loop-init/package.json)

</details>



The Loop Engineering framework provides a suite of CLI tools designed to guide engineers through the lifecycle of loop development: from assessing project readiness and scaffolding starters to estimating costs and managing runtime state. These tools are distributed via npm and can be executed directly using `npx`.

### The Loop Lifecycle
The CLI tools are designed to be used in a specific sequence to move a project from manual prompting to autonomous execution:

1.  **Audit**: Use `loop-audit` to evaluate the current state and identify missing primitives.
2.  **Initialize**: Use `loop-init` to scaffold standard patterns (e.g., `daily-triage`) and tool configurations.
3.  **Estimate**: Use `loop-cost` to calculate the token budget required for the chosen pattern.
4.  **Sync & Context**: Use `loop-sync` to ensure documentation matches reality and `loop-context` to manage long-running execution state.
5.  **Verify**: Re-run `loop-audit` to confirm the project has reached the target readiness level (L1–L3).

### CLI Tool Interoperability
The following diagram illustrates how the CLI tools interact with codebase entities to transition a project across readiness levels.

**Diagram: CLI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "CLI_Tooling_Space" ["CLI Tooling Space"]
        AUDIT["@cobusgreyling/loop-audit"]
        INIT["@cobusgreyling/loop-init"]
        COST["@cobusgreyling/loop-cost"]
        SYNC["@cobusgreyling/loop-sync"]
        CONTEXT["@cobusgreyling/loop-context"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space (Project Files)"]
        STATE["STATE.md / *-state.md"]
        SKILLS["SKILL.md (loop-triage, loop-verifier)"]
        BUDGET["loop-budget.md"]
        LOG["loop-run-log.md"]
        CONFIG["LOOP.md"]
        CONSTRAINTS["loop-constraints.md"]
    end

    AUDIT -- "scans_for" --> STATE
    AUDIT -- "detects" --> SKILLS
    AUDIT -- "checks" --> CONSTRAINTS
    INIT -- "scaffolds" --> CONFIG
    INIT -- "generates" --> BUDGET
    INIT -- "generates" --> LOG
    COST -- "reads_registry.json_for" --> CONFIG
    SYNC -- "compares" --> STATE
    SYNC -- "compares" --> CONFIG
    CONTEXT -- "manages_circuit_breaker_via" --> LOG
    
    style AUDIT stroke-dasharray: 5 5
    style INIT stroke-dasharray: 5 5
    style COST stroke-dasharray: 5 5
```
Sources: [tools/loop-audit/README.md:55-74](), [tools/loop-init/package.json:2-4](), [tools/loop-cost/package.json:2-4](), [README.md:91-92]()

---

## loop-audit: Readiness Scoring

`loop-audit` is the primary diagnostic tool. It computes a **Loop Readiness Score** (0–100) by detecting signals in the codebase, such as the presence of state files, triage skills, and verifier agents.

*   **Key Functionality**: Detects 15+ signals including `loop-constraints.md`, `loop-budget.md`, and verifier agents for maker/checker splits [tools/loop-audit/README.md:55-74]().
*   **Levels**:
    *   **L0 (Draft)**: Intent is documented but no automation exists.
    *   **L1 (Report-only)**: Loop identifies issues but does not modify code.
    *   **L2 (Assisted)**: Loop can propose fixes with a mandatory `loop-verifier` check.
    *   **L3 (Unattended)**: High-confidence loops with robust safety docs and proven activity [tools/loop-audit/README.md:79-84]().
*   **CI Integration**: Returns exit code `2` if the score is below 40, allowing it to function as a quality gate [tools/loop-audit/README.md:43-43]().

For details, see [loop-audit: Readiness Scoring](#5.1).

---

## loop-init: Project Scaffolding

`loop-init` automates the creation of the boilerplate required for a loop. It uses a pattern-based approach to inject the correct `STATE.md`, `SKILL.md`, and configuration files into a target directory.

*   **Supported Patterns**: Includes `daily-triage`, `pr-babysitter`, `ci-sweeper`, and `changelog-drafter` [tools/loop-init/package.json:4-4]().
*   **Observability Scaffolding**: Automatically creates `loop-budget.md` for token caps and `loop-run-log.md` for append-only execution history [README.md:89-89]().
*   **Tool Support**: Configures environments for `grok`, `claude`, `codex`, and `opencode` [tools/loop-init/package.json:4-4]().

For details, see [loop-init: Project Scaffolding](#5.2).

---

## loop-cost: Token Budget Estimation

`loop-cost` provides financial predictability for autonomous loops. It estimates daily and monthly token costs based on the pattern, the tool used, and the desired execution cadence.

*   **Estimation Logic**: Uses a realistic mix to blend scenarios (noop, report, action) across different readiness levels (L1/L2/L3) [tools/loop-cost/package.json:2-4]().
*   **Data Source**: Driven by a `registry.json` that contains token usage benchmarks for various coding agents [tools/loop-cost/package.json:11-11]().

For details, see [loop-cost: Token Budget Estimation](#5.3).

---

## loop-sync & loop-context: Drift and Circuit Breaking

These tools manage the runtime health of a loop by ensuring consistency and preventing runaway execution.

*   **loop-sync**: Detects drift between the intended configuration in `LOOP.md` and the actual status in `STATE.md`. Includes an `--auto-fix` flag to realign documentation [README.md:91-91]().
*   **loop-context**: A stateful memory manager and circuit breaker. It uses a ledger (e.g., `run.json`) to track progress and triggers a circuit break if stagnation or budget limits are reached [README.md:92-92]().

For details, see [loop-sync & loop-context: Drift Detection and Circuit Breaking](#5.4).

---

## goal-audit & loop-mcp-server: Advanced Runtime

*   **goal-audit**: A companion to `loop-audit` that focuses on `/goal` workflow readiness (G0–G3), checking for `GOAL.md` and goal-specific verifiers [README.md:94-94]().
*   **loop-mcp-server**: An MCP (Model Context Protocol) server that exposes loop patterns, skills, and state as queryable resources for AI agents [README.md:93-93]().

For details, see [goal-audit & loop-mcp-server: Goal Readiness and MCP Runtime](#5.5).

---

## Tool Integration Flow

The following sequence shows how the tools are invoked during a standard setup.

**Diagram: CLI Command Sequence**
```mermaid
sequenceDiagram
    participant User
    participant Audit as loop-audit
    participant Init as loop-init
    participant Cost as loop-cost
    participant Sync as loop-sync

    User->>Audit: npx loop-audit . --suggest
    Audit-->>User: Score: 10 (L0). Suggestion: Run loop-init.
    User->>Init: npx loop-init . --pattern daily-triage --tool grok
    Init-->>User: Created STATE.md, loop-budget.md, etc.
    User->>Cost: npx loop-cost
    Cost-->>User: Estimated Cost: $0.50 / day (Realistic Blend).
    User->>Sync: npx loop-sync .
    Sync-->>User: Score: 100. State matches config.
    User->>Audit: npx loop-audit .
    Audit-->>User: Score: 65 (L1). Project Ready.
```
Sources: [tools/loop-audit/README.md:36-39](), [tools/loop-init/package.json:4-4](), [README.md:90-91]()

### Summary Table

| Tool | Purpose | Primary Output |
| :--- | :--- | :--- |
| `loop-audit` | Assessment | Readiness Score (L0-L3) & Findings [tools/loop-audit/README.md:79-84]() |
| `loop-init` | Scaffolding | Starter files (Skills, State, Budget) [README.md:89-89]() |
| `loop-cost` | Budgeting | Token Cost Estimates [tools/loop-cost/package.json:2-4]() |
| `loop-sync` | Verification | Drift Score & Consistency Fixes [README.md:91-91]() |
| `loop-context`| Operations | Circuit Breaker Status & Ledger [README.md:92-92]() |

Sources: [tools/loop-audit/package.json:3-4](), [tools/loop-init/package.json:3-4](), [tools/loop-cost/package.json:2-4](), [README.md:91-92]()

---

