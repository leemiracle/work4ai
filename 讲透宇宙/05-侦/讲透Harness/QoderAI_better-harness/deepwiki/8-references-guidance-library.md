<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 8 References & Guidance Library · fetched 2026-11-13 -->

# References & Guidance Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/better-harness-doc-links.mmd](docs/better-harness-doc-links.mmd)
- [docs/specs/2026-08-04-bootstrap-reference-domain.md](docs/specs/2026-08-04-bootstrap-reference-domain.md)
- [references/README.md](references/README.md)
- [references/agent-customize/README.md](references/agent-customize/README.md)
- [references/bootstrap/README.md](references/bootstrap/README.md)
- [references/bootstrap/examples/README.md](references/bootstrap/examples/README.md)
- [references/bootstrap/examples/backend-service-spec.md](references/bootstrap/examples/backend-service-spec.md)
- [references/bootstrap/examples/frontend-web-spec.md](references/bootstrap/examples/frontend-web-spec.md)
- [references/bootstrap/examples/mobile-app-spec.md](references/bootstrap/examples/mobile-app-spec.md)
- [references/bootstrap/spec-structure.md](references/bootstrap/spec-structure.md)
- [skills/better-harness/references/support-bootstrap.md](skills/better-harness/references/support-bootstrap.md)

</details>



The `references/` directory serves as the human-readable guidance layer for the Better Harness ecosystem. While `scripts/` contain the executable logic and `models/` define the scoring rubrics, the **References & Guidance Library** provides the prose, patterns, and diagnostic checklists that bridge "Natural Language Space" to "Code Entity Space" [references/README.md:1-5]().

This library is organized into five primary domains, each serving a specific phase of the Agent Work Loop and repository lifecycle.

### Domain Routing & Structure

The library is partitioned to allow specialized agents to load only the guidance relevant to their specific evidence pass [references/README.md:6-22]().

```mermaid
graph TD
    subgraph "Natural Language Space (Guidance)"
        R["references/"] --> SE["8.1 Session Evidence"]
        R --> PH["8.2 Project Harness"]
        R --> AC["8.3 Agent Customize"]
        R --> LE["8.4 Loop Engineering"]
        R --> BS["8.5 Bootstrap"]
    end

    subgraph "Code Entity Space (Execution)"
        SE_S["scripts/session-analysis/"]
        PH_S["scripts/core-change-watch/"]
        AC_S["scripts/agent-customize/"]
        LE_S["skills/harness-skill-creator/"]
        BS_S["support-bootstrap.md"]
    end

    SE -.-> SE_S
    PH -.-> PH_S
    AC -.-> AC_S
    LE -.-> LE_S
    BS -.-> BS_S

    style R stroke-width:2px
```
**Sources:** [references/README.md:6-22](), [docs/better-harness-doc-links.mmd:4-51]()

---

### 8.1 Session Evidence References
This domain provides guidance on interpreting the behavioral artifacts of a task episode. It defines how to move from raw transcripts to structured "facts" and "facets." It supports the `session-analysis` capability by providing checklists for session discovery and usage efficiency.

*   **Key Focus:** Diagnostics for session-insights-reports and normalizing behavior across different AI hosts [references/session-evidence/README.md]().
*   **For details, see [Session Evidence References](#8.1).**

**Sources:** [references/README.md:8-9](), [docs/better-harness-doc-links.mmd:49-51]()

### 8.2 Project Harness References
These references cover the static "Readiness" of the repository. They define the standards for `design-md-contracts`, observability, and the recovery evidence required for reliable delivery. This section guides the `core-change-watch` and `git-hooks` logic.

*   **Key Focus:** Sensitive code identification, project-overlay guidance, and the review-trigger protocol [references/project-harness/README.md]().
*   **For details, see [Project Harness References](#8.2).**

**Sources:** [references/README.md:10-11](), [docs/better-harness-doc-links.mmd:44-48]()

### 8.3 Agent Customize References
This domain acts as the routing switchboard for AI host configurations. It provides the guidance for reviewing `AGENTS.md`, discovering skills, and evaluating MCP (Model Context Protocol) or memory assets. It bridges the gap between the repository and the specific capabilities of Claude, Codex, Qoder, or Cursor.

*   **Key Focus:** Knowledge asset reviews, platform-specific guidance, and the global-assets inventory [references/agent-customize/README.md:8-19]().
*   **For details, see [Agent Customize References](#8.3).**

**Sources:** [references/agent-customize/README.md:1-20](), [references/README.md:12-14]()

### 8.4 Loop Engineering References
Loop Engineering is the "Learning Capture" engine of Better Harness. These references provide the blueprints and state ledgers for turning recurring manual work into automated "Loops." It includes the patterns for loop-discovery and automation-readiness.

*   **Key Focus:** Loop-spec-cards, demand-source analysis, and the loop-primitives library [references/loop-engineering/README.md]().
*   **For details, see [Loop Engineering References](#8.4).**

**Sources:** [references/README.md:18-20](), [docs/better-harness-doc-links.mmd:41-43]()

### 8.5 Bootstrap References
The Bootstrap domain handles the "0 -> 1" move for projects lacking an established coding-agent harness. It treats the specification as the first harness asset, providing a rigorous structure to prevent underspecified requests [references/bootstrap/README.md:11-16]().

*   **Key Focus:** Specification structure contracts (`BR-*`/`E-*`/`AC-*` schemes) and stack-specific calibration examples for backend, frontend, and mobile [references/bootstrap/README.md:35-42]().
*   **For details, see [Bootstrap References](#8.5).**

**Sources:** [references/bootstrap/README.md:1-23](), [docs/specs/2026-08-04-bootstrap-reference-domain.md:9-22]()

---

### Guidance to Code Mapping

The following diagram illustrates how specific guidance documents in `references/` inform the automated checks and CLI outputs in the `scripts/` directory.

```mermaid
sequenceDiagram
    participant U as User / Agent
    participant R as references/ (Guidance)
    participant S as scripts/ (Code)
    participant O as Output (Report)

    U->>S: better-harness report
    S->>R: Load "design-md-contract" [references/project-harness/design-md-contract.md]
    S->>S: Validate README.md / DESIGN.md
    S->>R: Load "spec-structure.md" [references/bootstrap/spec-structure.md]
    S->>S: scripts/session-analysis/platforms/
    S->>O: Render findings.json
    O->>U: Display Score & Next Steps
```
**Sources:** [references/bootstrap/spec-structure.md:1-7](), [skills/better-harness/references/support-bootstrap.md:33-40](), [references/README.md:24-28]()

---

