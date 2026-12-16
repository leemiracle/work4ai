<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 5 Scripts & CLI Capabilities · fetched 2026-11-13 -->

# Scripts & CLI Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/specs/2026-07-28-a04-agent-customize-help-only.md](docs/specs/2026-07-28-a04-agent-customize-help-only.md)
- [docs/specs/2026-07-31-ha02-provider-aware-checkup-plan.md](docs/specs/2026-07-31-ha02-provider-aware-checkup-plan.md)
- [package.json](package.json)
- [qwen-extension.json](qwen-extension.json)
- [roadmap.md](roadmap.md)
- [scripts/agent-customize/cli.mjs](scripts/agent-customize/cli.mjs)
- [scripts/better-harness-cli/cli.mjs](scripts/better-harness-cli/cli.mjs)
- [scripts/better-harness-cli/registry.mjs](scripts/better-harness-cli/registry.mjs)
- [scripts/coding-agent-practices/checkup/contract.mjs](scripts/coding-agent-practices/checkup/contract.mjs)
- [scripts/coding-agent-practices/checkup/plan.mjs](scripts/coding-agent-practices/checkup/plan.mjs)
- [scripts/coding-agent-practices/checkup/scan.mjs](scripts/coding-agent-practices/checkup/scan.mjs)
- [scripts/commit-session-link/session-view.mjs](scripts/commit-session-link/session-view.mjs)
- [scripts/session-analysis/analyzer.mjs](scripts/session-analysis/analyzer.mjs)
- [test/fixtures/scripts-refactor-contract/root-help.txt](test/fixtures/scripts-refactor-contract/root-help.txt)
- [test/fixtures/scripts-refactor-contract/session-help.txt](test/fixtures/scripts-refactor-contract/session-help.txt)

</details>



The `scripts/` directory serves as the executable engine of the Better Harness ecosystem. It houses atomic, business-named capability modules designed for automation, hook execution, and AI-driven workflows. The architecture follows a strict "thin facade" pattern, where the root entrypoint dispatches commands to specialized capability owners [docs/ARCHITECTURE.md:7-11]().

## Root CLI Facade

The primary entrypoint for all operations is `scripts/better-harness.mjs` (exposed via the `better-harness` bin [package.json:72-74]()). The CLI logic is centralized in `scripts/better-harness-cli/cli.mjs`, which manages a command registry and dispatches to specific capability modules [scripts/better-harness-cli/cli.mjs:7-14]().

### CLI Command Registry
Commands are classified into three audience tiers to ensure discoverability and safety [scripts/better-harness-cli/registry.mjs:6-13]():
*   **Workflow:** Primary commands for standard agent and developer loops (e.g., `report`, `doctor`) [scripts/better-harness-cli/cli.mjs:25-29]().
*   **Advanced:** Tools for deep analysis and specialized evidence collection (e.g., `session-analysis`, `inspector`) [scripts/better-harness-cli/cli.mjs:36-44]().
*   **Maintainer:** Infrastructure and diagnostics utilities (e.g., `core-change-watch`) [scripts/better-harness-cli/cli.mjs:46-49]().

| Feature | Description |
| :--- | :--- |
| **Machine-First Contracts** | Supports `--json` for machine-readable inventory and command contracts [scripts/better-harness-cli/cli.mjs:168-171](). |
| **Thin Dispatch** | The registry maps commands to specific script paths (e.g., `agent-customize/cli.mjs`) [scripts/better-harness-cli/registry.mjs:25-31](). |
| **Unified Help** | A central `usage` function provides grouped help based on the user's audience level [scripts/better-harness-cli/cli.mjs:112-142](). |

**Sources:** [scripts/better-harness-cli/cli.mjs:1-175](), [scripts/better-harness-cli/registry.mjs:1-200](), [package.json:72-74]()

---

## Capability Directory Structure

The `scripts/` layout is organized around business-named capabilities. Each capability is designed to be atomic and testable [docs/ARCHITECTURE.md:7]().

### Mapping Natural Language Intent to Code Entities

The following diagram illustrates how high-level user intents map to specific script modules and CLI commands.

**Intent to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Intent"
        I1["'Analyze my session history'"]
        I2["'Open the provenance workbench'"]
        I3["'Inventory my agent skills'"]
        I4["'Check plugin status'"]
    end

    subgraph "Code Entity Space (scripts/)"
        C1["session-analysis.mjs"]
        C2["harness-inspector/cli.mjs"]
        C3["agent-customize/cli.mjs"]
        C4["plugin-lifecycle/command-manifest.mjs"]
    end

    subgraph "CLI Command (better-harness)"
        CMD1["session-analysis sessions"]
        CMD2["inspector render --open"]
        CMD3["agent-customize inventory"]
        CMD4["plugin status"]
    end

    I1 --> CMD1 --> C1
    I2 --> CMD2 --> C2
    I3 --> CMD3 --> C3
    I4 --> CMD4 --> C4
```
**Sources:** [scripts/better-harness-cli/registry.mjs:15-187](), [scripts/better-harness-cli/cli.mjs:52-65]()

---

## Major Capability Areas

The codebase is partitioned into four primary capability areas, each with its own lifecycle and internal logic.

### 5.1 Harness Analysis Capability
Located in `scripts/harness-analysis/`, this capability orchestrates the generation of Harness Reports. It manages evidence-bundle collection, report-run orchestration, and multi-format rendering including Qoder Canvas and portable HTML [package.json:83-84]().
*   **Key Entity:** `canvas-preview-server.mjs` serves local interactive visualizations [package.json:83-84]().
*   **For details, see [Harness Analysis Capability](#5.1).**

### 5.2 Session Analysis Capability
Located in `scripts/session-analysis/`, this capability provides platform adapters for Claude, Codex, Qoder, Cursor, Grok, and more [scripts/session-analysis/analyzer.mjs:30-32](). It processes raw session data into facts, facets, and insights.
*   **Key Entity:** `SessionAnalyzer` class in `analyzer.mjs` [scripts/session-analysis/analyzer.mjs:69-122]().
*   **Key Entity:** `usage-summary.mjs` provides model-evidence boundaries [scripts/better-harness-cli/registry.mjs:162-167]().
*   **For details, see [Session Analysis Capability](#5.2).**

### 5.3 Agent Customize & Coding-Agent Practices
These capabilities focus on the "Agent" dimension. They inventory configured assets (Skills, MCPs, hooks) and evaluate coding practices against baselines.
*   **Key Entity:** `agent-customize/cli.mjs` dispatches `inventory` and `manage` commands [scripts/agent-customize/cli.mjs:83-86]().
*   **Key Entity:** `coding-agent-practices/asset-baseline.mjs` for collecting lint and integrity evidence [scripts/better-harness-cli/registry.mjs:195-200]().
*   **For details, see [Agent Customize & Coding-Agent Practices](#5.3).**

### 5.4 Core Change Watch & Supporting Scripts
This area covers monitoring project drift and utility scripts for governance and packaging.
*   **Key Entity:** `scripts/harness-inspector/cli.mjs` relates Feature Trees to sessions and commits [scripts/better-harness-cli/registry.mjs:101-115]().
*   **Key Entity:** `scripts/npm-package/` handles bundle creation and verification [package.json:76-80]().
*   **For details, see [Core Change Watch, Dependency Governance & Supporting Scripts](#5.4).**

---

## Communication & Composition

Capabilities communicate through public surfaces and normalized data models, such as the `NormalizedToolActivityV1` or the `SessionAnalyzer` interface.

**Capability Interaction Flow**
```mermaid
flowchart LR
    subgraph "Root Facade"
        BH["better-harness.mjs"]
        REG["registry.mjs"]
    end

    subgraph "Harness Inspector"
        HI_CLI["inspector/cli.mjs"]
        HI_CORR["commit-session-link/correlate.mjs"]
    end

    subgraph "Session Analysis"
        SA_CORE["analyzer.mjs"]
        SA_NORM["session-view.mjs"]
    end

    BH --> REG
    REG -- "dispatches" --> HI_CLI
    HI_CLI -- "links" --> HI_CORR
    HI_CORR -- "uses" --> SA_CORE
    SA_CORE -- "normalizes via" --> SA_NORM
```
**Sources:** [scripts/better-harness-cli/registry.mjs:1-15](), [scripts/session-analysis/analyzer.mjs:95-104](), [scripts/commit-session-link/session-view.mjs:137-174]()

---

## Stability & Refactoring Rules

The `scripts/` directory is governed by strict characterization tests. Changes to the CLI must be validated against expected help output and command routing to ensure existing automation does not break [CONTRIBUTING.md:98-103]().

*   **Version Gate:** The CLI reports the version from `package.json` [scripts/better-harness-cli/cli.mjs:99-106]().
*   **Schema Integrity:** The CLI can emit an `OpenCLI` schema for machine validation [scripts/better-harness-cli/cli.mjs:171]().

**Sources:** [scripts/better-harness-cli/cli.mjs:99-171](), [CONTRIBUTING.md:93-109](), [CHANGELOG.md:115-125]()

---

