<!-- source: DeepWiki mcp.deepwiki.com · repo cobusgreyling/loop-engineering · page 6 Safety, Operations & Observability · fetched 2026-11-19 -->

# Safety, Operations & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/loop-design-checklist.md](docs/loop-design-checklist.md)
- [docs/operating-loops.md](docs/operating-loops.md)
- [docs/safety.md](docs/safety.md)
- [patterns/post-merge-cleanup.md](patterns/post-merge-cleanup.md)
- [starters/minimal-loop/LOOP.md](starters/minimal-loop/LOOP.md)
- [templates/SKILL.md.loop-constraints](templates/SKILL.md.loop-constraints)
- [templates/loop-constraints.md](templates/loop-constraints.md)
- [tools/loop-audit/dist/auditor.d.ts](tools/loop-audit/dist/auditor.d.ts)

</details>



This section provides a high-level overview of the frameworks and tools used to ensure loops are production-ready. While the core of loop engineering is automation, the "engineering" discipline is defined by how we handle safety guardrails, manage operational costs, log execution history, and mitigate known failure modes.

## Purpose & Scope

Operating loops requires moving from manual prompting to a system of **recursive goals**. This shift necessitates a robust operational layer to prevent "Cognitive Surrender" (letting the loop run without human judgment) and "Comprehension Debt" (shipping code that no one understands).

The following sections detail the three pillars of loop operations:
1.  **Safety & Guardrails**: Preventing unauthorized access and dangerous code changes.
2.  **Operations & Observability**: Tracking costs, performance, and health.
3.  **Failure Handling**: Categorizing and mitigating systemic risks.

---

## Safety & Guardrails

Safety in loop engineering is enforced through a combination of path denylists, restricted connector scopes, and machine-readable constraints. A primary rule is that loops must never auto-edit sensitive files such as `.env`, `auth/**`, or `payments/**` [docs/safety.md:5-22]().

### Core Safety Mechanisms
*   **Path Denylist**: Enforced in the `minimal-fix` and implementer skills to prevent modification of secrets, infrastructure (Terraform/K8s), or core billing logic [docs/safety.md:24-27]().
*   **Loop Constraints**: The `loop-constraints.md` file provides binding rules that the `loop-constraints` skill reads at the start of every run [templates/loop-constraints.md:1-5](). This includes "Never auto-merge to main" and "Max 3 fix attempts" [templates/loop-constraints.md:9-20]().
*   **Auto-Merge Policy**: The default policy is **no auto-merge** [docs/safety.md:30-30](). Auto-merge is only permitted for trivial, allowlisted paths like documentation typos or lint fixes in test files [docs/safety.md:34-39]().
*   **Least Privilege (MCP)**: Connectors like GitHub or Slack are scoped to the minimum necessary permissions (e.g., read-only for issue discovery, write-access limited to comments) [docs/safety.md:43-52]().

For details, see [Safety & Guardrails](#6.1).

**Sources:** [docs/safety.md:1-103](), [templates/loop-constraints.md:1-33](), [templates/SKILL.md.loop-constraints:1-49]()

---

## Operating Loops: Cost, Logging & Metrics

Observability transforms a "black box" agent into a transparent system. We use structured logging and budget files to ensure loops remain within financial and operational limits.

### Operational Primitives
*   **Token Budgeting**: The `loop-budget.md` file (referenced in `LOOP.md`) defines daily limits for tokens and sub-agent spawns per pattern [starters/minimal-loop/LOOP.md:14-17]().
*   **Run Logging**: Every run should append an entry to `loop-run-log.md`, tracking duration, items found, and token estimates [docs/operating-loops.md:50-63]().
*   **Kill Switches**: Loops are designed with immediate pauses via labels like `loop-pause-all`. The `loop-constraints` skill is explicitly tasked with checking this flag and exiting immediately if active [templates/SKILL.md.loop-constraints:15-15](), [starters/minimal-loop/LOOP.md:19-19]().

### Bridge: From Operations to Code
The following diagram illustrates how operational constraints in markdown files are enforced by specific code entities and skills.

**Loop Observability & Constraint Flow**
```mermaid
graph TD
    subgraph "Filesystem (State & Config)"
        BUDGET["loop-budget.md"]
        LOG["loop-run-log.md"]
        CONSTRAINTS["loop-constraints.md"]
    end

    subgraph "Code Entities (Enforcement)"
        COST_CLI["loop-cost CLI"]
        AUDIT_CLI["loop-audit CLI"]
        CONSTRAINTS_SKILL["loop-constraints (Skill)"]
        BUDGET_SKILL["loop-budget (Skill)"]
    end

    BUDGET --> COST_CLI
    COST_CLI -- "Validates Spend" --> LOG
    AUDIT_CLI -- "Signals: cost/constraints" --> BUDGET_SKILL
    CONSTRAINTS --> CONSTRAINTS_SKILL
    CONSTRAINTS_SKILL -- "Binding Rules" --> ACTION_SKILLS["Action Skills (minimal-fix)"]
    BUDGET_SKILL -- "Checks Cap" --> LOG
```

For details, see [Operating Loops: Cost, Logging & Metrics](#6.2).

**Sources:** [docs/operating-loops.md:1-125](), [starters/minimal-loop/LOOP.md:14-25](), [tools/loop-audit/dist/auditor.d.ts:46-55]()

---

## Failure Mode Catalog

Loops can fail in predictable ways. The framework identifies 11 named failure modes, categorized by severity from S1 (Annoying) to S3 (Critical).

### Common Failure Modes
| Mode | Severity | Cause | Mitigation |
| :--- | :--- | :--- | :--- |
| **Infinite Fix Loop** | S2 | Weak verifier or flaky tests | `loop-constraints` attempt limit (Max 3) [templates/loop-constraints.md:20-20]() |
| **State Rot** | S2 | No prune step at end of run | `loop-triage` prune discipline [docs/loop-design-checklist.md:39-39]() |
| **Token Burn** | S1 | Sub-minute cadence | `loop-budget` skill and daily caps [docs/operating-loops.md:31-35]() |
| **Over-Reach** | S2 | No path restrictions | `loop-constraints.md` Path Denylist [templates/loop-constraints.md:13-14]() |

### Bridge: Failure Detection in Code
This diagram shows how specific code signals and skills are designed to catch or prevent these failure modes.

**Failure Mitigation Mapping**
```mermaid
graph LR
    subgraph "Failure Mode"
        FL_INF["Infinite Fix Loop"]
        FL_OR["Over-Reach"]
        FL_TB["Token Burn"]
    end

    subgraph "Code/Pattern Mitigation"
        V_SEP["Maker/Checker Split"]
        C_ENFORCE["loop-constraints skill"]
        B_CHECK["loop-budget skill"]
    end

    FL_INF -- "Mitigated by" --> V_SEP
    FL_OR -- "Mitigated by" --> C_ENFORCE
    FL_TB -- "Mitigated by" --> B_CHECK

    V_SEP -- "Verified by" --> AUDIT["loop-audit (verifier signal)"]
    C_ENFORCE -- "Reads" --> CONSTR_FILE["loop-constraints.md"]
    B_CHECK -- "Reads" --> BUDG_FILE["loop-budget.md"]
```

For details, see [Failure Mode Catalog](#6.3).

**Sources:** [docs/loop-design-checklist.md:90-98](), [tools/loop-audit/dist/auditor.d.ts:14-16](), [templates/SKILL.md.loop-constraints:35-41]()

---

