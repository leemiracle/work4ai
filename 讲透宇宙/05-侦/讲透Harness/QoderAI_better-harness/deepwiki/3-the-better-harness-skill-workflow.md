<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 3 The /better-harness Skill & Workflow · fetched 2026-11-13 -->

# The /better-harness Skill & Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/better-harness-architecture-en.svg](assets/better-harness-architecture-en.svg)
- [docs/docs/hosts/adapter-matrix.md](docs/docs/hosts/adapter-matrix.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md)
- [docs/specs/2026-07-30-manual-direct-fix-routing.md](docs/specs/2026-07-30-manual-direct-fix-routing.md)
- [docs/specs/2026-08-03-asset-route-selection-freshness.md](docs/specs/2026-08-03-asset-route-selection-freshness.md)
- [docs/src/pages/index.js](docs/src/pages/index.js)
- [scripts/coding-agent-practices/asset-baseline.mjs](scripts/coding-agent-practices/asset-baseline.mjs)
- [scripts/coding-agent-practices/asset-integrity.mjs](scripts/coding-agent-practices/asset-integrity.mjs)
- [scripts/harness-analysis/evidence-bundle/cli.mjs](scripts/harness-analysis/evidence-bundle/cli.mjs)
- [scripts/harness-analysis/report-run.mjs](scripts/harness-analysis/report-run.mjs)
- [scripts/harness-analysis/task-loop-report.mjs](scripts/harness-analysis/task-loop-report.mjs)
- [scripts/harness-analysis/task-loop-source.mjs](scripts/harness-analysis/task-loop-source.mjs)
- [scripts/session-analysis/selection-profile.mjs](scripts/session-analysis/selection-profile.mjs)
- [scripts/session-analysis/usage-summary.mjs](scripts/session-analysis/usage-summary.mjs)
- [skills/better-harness/SKILL.md](skills/better-harness/SKILL.md)
- [skills/better-harness/references/manual-direct-fix.md](skills/better-harness/references/manual-direct-fix.md)

</details>



The `/better-harness` skill is the primary entry point for the Better Harness toolchain. It orchestrates a multi-agent pipeline designed to analyze a software project's "harness"—the infrastructure, processes, and evidence that support AI-assisted engineering. The workflow transforms raw project data and session history into a structured evaluation of the **Agent Work Loop** [README.md:122-133]().

## Pipeline Overview

The execution follows a strict five-step sequence defined in the canonical `SKILL.md` [skills/better-harness/SKILL.md:11-164](). This ensures that the final report is grounded in verifiable evidence rather than model hallucination.

### 1. Scope Resolution
The workflow identifies the boundaries of the analysis, including the host environment (e.g., Claude Code, Qoder, Cursor), project root, and user-provided flags for depth (Quick vs. Normal) [skills/better-harness/SKILL.md:18-32]().
*   For details, see [Evidence Bundle Collection](#3.1).

### 2. Evidence Bundle Collection
The `harness evidence-bundle` command freezes the state of the project [scripts/harness-analysis/evidence-bundle/cli.mjs:17-20](). It collects three distinct lanes of data: **Session Evidence**, **Project Harness**, and **Agent Customize** [skills/better-harness/SKILL.md:51-53]().
*   For details, see [Evidence Bundle Collection](#3.1).

### 3. Three-Agent Evidence Passes
The bundle is processed by three independent specialist agents in parallel [skills/better-harness/SKILL.md:69-73](). Isolation prevents cross-contamination and ensures each domain is evaluated against its specific references.
*   **Agent 1 (Session):** Evaluates task episodes and facts [skills/better-harness/SKILL.md:75-89]().
*   **Agent 2 (Harness):** Evaluates infrastructure and delivery evidence [skills/better-harness/SKILL.md:90-95]().
*   **Agent 3 (Customize):** Audits agent assets, linting, and integrity [skills/better-harness/SKILL.md:97-104]().
*   For details, see [Three-Agent Evidence Passes](#3.2).

### 4. Lead Reconciliation
A Lead Agent reconciles specialist candidates [skills/better-harness/SKILL.md:121-128](). It assigns severity, derives scores for the five dimensions (Task Understanding, Controlled Execution, Change Validation, Reliable Delivery, Learning Capture), and selects a support track [scripts/harness-analysis/task-loop-report.mjs:101-142]().
*   For details, see [Lead Reconciliation, Findings & Scoring](#3.3).

### 5. Report Rendering
The reconciled findings are passed to the renderer to generate artifacts like the Qoder Canvas, portable HTML, or Markdown reports [scripts/harness-analysis/report-run.mjs:142-156]().
*   For details, see [Report Rendering & Output Modes](#3.4).

## Workflow Architecture

The following diagrams map the logical workflow stages to the specific code entities and scripts that execute them.

### Pipeline Execution Map
```mermaid
graph TD
    User["User Command: /better-harness"] --> CLI["scripts/better-harness.mjs"]
    
    subgraph "Phase 1: Collection"
        CLI --> EB["scripts/harness-analysis/evidence-bundle/index.mjs"]
        EB --> S1["Session Facts Discovery"]
        EB --> S2["Harness Discovery"]
        EB --> S3["Asset Inventory"]
    end

    subgraph "Phase 2: Analysis (Parallel)"
        S1 --> A1["Agent 1: Session Evidence Specialist"]
        S2 --> A2["Agent 2: Project Harness Specialist"]
        S3 --> A3["Agent 3: Agent Customize Specialist"]
    end

    subgraph "Phase 3: Synthesis"
        A1 & A2 & A3 --> Lead["Lead Reconciliation"]
        Lead --> Findings["findings.json"]
    end

    subgraph "Phase 4: Output"
        Findings --> Render["scripts/harness-analysis/render.mjs"]
        Render --> HTML["report.html"]
        Render --> Canvas["canvas.json"]
        Render --> MD["report.md"]
    end
```
**Sources:**
- Pipeline orchestration: [skills/better-harness/SKILL.md:11-164]()
- CLI entrypoint: [scripts/harness-analysis/report-run.mjs:24-40]()
- Evidence Bundle Logic: [scripts/harness-analysis/evidence-bundle/cli.mjs:17-41]()

### Data Flow & Entity Association
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["'Does the agent know the goal?'"]
        P2["'Is work repeatable?'"]
    end

    subgraph "Code Entity Space"
        P1 --- DIM1["task-understanding dimension"]
        P2 --- DIM2["controlled-execution dimension"]
        
        DIM1 --- SCRIPT1["task-loop-report.mjs"]
        DIM2 --- SCRIPT1
        
        SCRIPT1 --- OBJ1["AGENT_WORK_LOOP_DIMENSIONS"]
    end
```
**Sources:**
- Dimension definitions: [scripts/harness-analysis/task-loop-report.mjs:12-21]()
- Mapping logic: [scripts/harness-analysis/task-loop-report.mjs:101-106]()

---

## Stage Details

### Evidence Bundle Collection
The evidence bundle is the "source of truth" for the entire run. It uses the `harness evidence-bundle` CLI to aggregate facts into a single JSON envelope [scripts/harness-analysis/evidence-bundle/cli.mjs:19-20](). This prevents agents from performing expensive file-system crawls during analysis.
*   **Key Script:** `scripts/harness-analysis/evidence-bundle/index.mjs`
*   **Output:** `bundle.json` containing `sessionEvidence`, `projectHarness`, and `agentCustomize` lanes [skills/better-harness/SKILL.md:51-53]().
*   **See also:** [Evidence Bundle Collection](#3.1)

### Three-Agent Evidence Passes
To maintain high precision, the system uses a "Specialist-Lead" architecture. Each specialist agent is constrained by a specific reference set in `references/` [skills/better-harness/SKILL.md:85-101]().
*   **Session Agent:** Uses `references/session-evidence/` to analyze episodes [skills/better-harness/SKILL.md:85]().
*   **Harness Agent:** Uses `references/project-harness/` to evaluate project infrastructure [skills/better-harness/SKILL.md:94]().
*   **Customize Agent:** Uses `references/agent-customize/` to audit `AGENTS.md` and Skills [skills/better-harness/SKILL.md:101]().
*   **See also:** [Three-Agent Evidence Passes](#3.2)

### Lead Reconciliation & Scoring
The Lead Agent acts as the quality gate. It reconciles conflicting evidence and maps findings to the **Agent Work Loop** dimensions [scripts/harness-analysis/task-loop-report.mjs:12-21](). It derives the final dimension scores and identifies the Support Track (Bootstrap, Operationalize, or Optimize) [scripts/harness-analysis/task-loop-report.mjs:107-142]().
*   **Key Logic:** `scripts/harness-analysis/task-loop-report.mjs`
*   **See also:** [Lead Reconciliation, Findings & Scoring](#3.3)

### Report Rendering
Rendering separates the data (findings) from the presentation. The system supports multiple output modes including Qoder/Cursor Canvas and portable HTML [docs/docs/hosts/adapter-matrix.md:65-74]().
*   **Key Script:** `scripts/harness-analysis/report-run.mjs`
*   **Artifacts:** `findings.json`, `report.html`, `report.md` [README.md:216-218]().
*   **See also:** [Report Rendering & Output Modes](#3.4)

## Skill Discovery & Metadata
The skill is defined as a canonical workflow that can be mirrored into host-specific directories.

| Entity | Path | Role |
| :--- | :--- | :--- |
| **Canonical Skill** | `skills/better-harness/SKILL.md` | The platform-agnostic execution contract [skills/better-harness/SKILL.md:1-4](). |
| **Evidence Collection** | `scripts/harness-analysis/evidence-bundle/` | Aggregates project and session data [scripts/harness-analysis/evidence-bundle/cli.mjs:1-41](). |
| **Reconciliation Logic** | `scripts/harness-analysis/task-loop-report.mjs` | Scores the Agent Work Loop dimensions [scripts/harness-analysis/task-loop-report.mjs:1-35](). |

**Sources:**
- Skill Definition: [skills/better-harness/SKILL.md:1-4]()
- CLI Arguments: [scripts/harness-analysis/evidence-bundle/cli.mjs:17-41]()

---

