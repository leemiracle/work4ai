<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/better-harness-architecture-en.svg](assets/better-harness-architecture-en.svg)
- [docs/docs/concepts/glossary.md](docs/docs/concepts/glossary.md)
- [docs/docs/hosts/adapter-matrix.md](docs/docs/hosts/adapter-matrix.md)
- [docs/docs/reference/architecture.md](docs/docs/reference/architecture.md)
- [docs/i18n/zh-Hans/code.json](docs/i18n/zh-Hans/code.json)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/glossary.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/concepts/glossary.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/hosts/adapter-matrix.md)
- [docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/architecture.md](docs/i18n/zh-Hans/docusaurus-plugin-content-docs/current/reference/architecture.md)
- [docs/specs/2026-08-04-drive-plane-selection.md](docs/specs/2026-08-04-drive-plane-selection.md)
- [docs/specs/2026-08-04-verification-environment-design.md](docs/specs/2026-08-04-verification-environment-design.md)
- [docs/specs/2026-08-04-verify-intent-and-repair-loop.md](docs/specs/2026-08-04-verify-intent-and-repair-loop.md)
- [docs/specs/2026-08-14-inspector-chrome-naming.md](docs/specs/2026-08-14-inspector-chrome-naming.md)
- [docs/src/pages/index.js](docs/src/pages/index.js)
- [docs/src/pages/inspector/index.js](docs/src/pages/inspector/index.js)
- [references/project-harness/README.md](references/project-harness/README.md)
- [references/project-harness/agent-verify-loop.md](references/project-harness/agent-verify-loop.md)
- [references/project-harness/sensitive-write-boundary.md](references/project-harness/sensitive-write-boundary.md)
- [references/project-harness/ui-and-system-drivers.md](references/project-harness/ui-and-system-drivers.md)
- [references/project-harness/verification-environment.md](references/project-harness/verification-environment.md)
- [scripts/harness-inspector/render-html.mjs](scripts/harness-inspector/render-html.mjs)
- [scripts/harness-inspector/report-model.mjs](scripts/harness-inspector/report-model.mjs)
- [scripts/harness-inspector/ui/workbench.css](scripts/harness-inspector/ui/workbench.css)
- [scripts/harness-inspector/ui/workbench.html](scripts/harness-inspector/ui/workbench.html)
- [scripts/harness-inspector/ui/workbench.js](scripts/harness-inspector/ui/workbench.js)
- [test/reporting/harness-inspector.test.mjs](test/reporting/harness-inspector.test.mjs)
- [test/sessions/commit-session-link.test.mjs](test/sessions/commit-session-link.test.mjs)

</details>



This glossary provides a technical reference for the vocabulary, implementation concepts, and domain-specific terminology used throughout the Better Harness codebase. It serves as a bridge between high-level engineering concepts and their specific manifestations in the code.

## Core Domain Concepts

### Harness
In the context of this project, a **Harness** is the engineering environment surrounding an AI agent that makes a change loop bounded and recoverable [docs/docs/concepts/glossary.md:24-24](). It includes the rules, tools, and configurations that allow an agent to understand, change, validate, and repair code safely [README.md:16-19]().

### Agent Work Loop
The default evaluation model used by the `/better-harness` skill. It decomposes the AI coding lifecycle into five dimensions to identify where a task lost control [README.md:122-125]().

| Dimension | Description | Code Pointer |
| :--- | :--- | :--- |
| **Task Understanding** | Does the agent know the goal and what "done" means? | [docs/src/pages/index.js:12-20]() |
| **Controlled Execution** | Is the work on supported, repeatable paths? | [docs/src/pages/index.js:21-30]() |
| **Change Validation** | Is there evidence the change actually works? | [docs/src/pages/index.js:31-40]() |
| **Reliable Delivery** | Does AI speed bypass quality checks or acceptance? | [docs/src/pages/index.js:41-50]() |
| **Learning Capture** | Does the next task benefit from this one? | [docs/src/pages/index.js:51-61]() |

### Task Episode
A single unit of work performed by an agent, captured as a "session" or "task". The `report-source` capability normalizes these episodes into a standard format for analysis. The system represents these as `Session` objects within the report model [scripts/harness-inspector/report-model.mjs:203-228]().

### Software Fluency
A project-centric lens used for static repository scores. Unlike the Agent Work Loop (which focuses on active task behavior), Software Fluency evaluates the "readiness" of the codebase across capabilities like Context Map and Environment Readiness [docs/docs/concepts/glossary.md:26-26]().

### AI Readiness Ladder
A maturity scale ranging from **L1 (Awareness)** to **L5 (Closed-Loop)**. It is used to categorize the sophistication of a repository's harness and the autonomy of its agents [docs/docs/concepts/glossary.md:36-36]().

---

## Technical Implementation Terms

### Evidence Bundle
The collection of artifacts gathered by the harness analysis capability. It includes static project files, git history, and session logs, forming the basis for the findings report [README.md:130-132]().

### Blast Radius
A metric calculated by a symbol-graph analysis of a change. It uses language parsers to determine the reach and impact of a diff [docs/docs/concepts/glossary.md:61-61]().

### SKILL.md
The canonical entrypoint and execution contract for an agent skill. It defines the skill's name, description, operational modes, and routing logic [README.md:142-144]().

### AGENTS.md
A repository-level instruction file that agents read to understand local project rules, available skills, and specific constraints [README.md:128-128]().

### Host Adapter
Thin shells that integrate Better Harness with specific AI environments (Claude Code, Codex, Qoder, Cursor, etc.) [docs/docs/hosts/adapter-matrix.md:9-12](). They handle native install metadata and session evidence extraction [docs/docs/hosts/adapter-matrix.md:24-35]().

### Porcelain State
Refers to the deterministic, machine-readable output of CLI commands (often JSON), as opposed to human-centric formatting [scripts/harness-inspector/report-model.mjs:6-7]().

### Traceability Chain
The link from a requirement to its implementation and verification, often traced from a `Story` to its `Session` and `Commit` links [scripts/harness-inspector/report-model.mjs:300-318]().

---

## Evidence & Analysis (Harness Inspector)

### Harness Inspector
A local, read-only delivery provenance workbench that correlates product intent (Feature Tree), coding-agent sessions, tool calls, and Git commits [README.md:70-73](). It is invoked via `npx @qoder-ai/better-harness inspector` [docs/src/pages/inspector/index.js:42-42]().

### Evidence States (Inspector)
The Inspector classifies links between entities into specific states to denote confidence [docs/i18n/zh-Hans/code.json:98-109]():
* **Explicit:** Retained references directly connect a Story, Session, or Commit [scripts/harness-inspector/ui/workbench.js:88-88]().
* **Observed:** Session and Commit share exact repository paths [scripts/harness-inspector/report-model.mjs:157-157]().
* **Candidate:** Structural or timing information suggests a useful link that requires human confirmation [scripts/harness-inspector/report-model.mjs:85-85]().
* **Contextual:** Nearby history helps explain the delivery but does not claim a direct link [scripts/harness-inspector/report-model.mjs:8-8]().

### NormalizedToolActivityV1
A schema for tool activity that classifies calls into "families" (inspect, change, execute, verify, coordinate, deliver) to allow cross-platform analysis [scripts/harness-inspector/report-model.mjs:15-21]().

### Feature Tree / Capability Tree
A hierarchical checklist (often parsed from Markdown) that defines the intended product capabilities. It serves as the "Intent" lane in the Inspector [scripts/harness-inspector/report-model.mjs:69-95]().

### Entire-Checkpoint / Harness-Session Trailer
Git commit trailers used to create **Explicit** links. `Harness-Session` correlates a commit to a specific agent session ID [test/reporting/harness-inspector.test.mjs:158-158]().

### Drive Plane (D0–D4)
A classification for verification environments, ranging from D0 (No Driver) to D4 (Full System/UI Driver) [references/project-harness/ui-and-system-drivers.md:1-10]().

---

## Data Flow Diagrams

### From Natural Language to Code Entities
This diagram maps conceptual "Agent Work Loop" dimensions to the specific code modules and schemas that implement them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Task Understanding"]
        B["Controlled Execution"]
        C["Change Validation"]
        D["Reliable Delivery"]
        E["Learning Capture"]
    end

    subgraph "Code Entity Space"
        A --> FT["FeatureTree (report-model.mjs)"]
        B --> NTA["NormalizedToolActivityV1"]
        C --> VLOOP["agent-verify-loop.md"]
        D --> CSL["correlate.mjs (commit-session-link)"]
        E --> RD["learning-loop-research-basis"]
    end

    subgraph "Implementation Classes"
        FT --> BHIR["buildHarnessInspectorReport"]
        NTA --> PTA["projectToolActivity"]
        CSL --> BSL["buildStoryLinks"]
    end
```
**Sources:** [scripts/harness-inspector/report-model.mjs:15-21](), [scripts/harness-inspector/report-model.mjs:134-164](), [docs/src/pages/index.js:12-61]()

### Harness Inspector Evidence Correlation
This diagram illustrates how the `buildHarnessInspectorReport` function bridges disparate data sources into a unified report.

```mermaid
graph LR
    subgraph "Raw Evidence"
        GT["Git Log (git-facts.mjs)"]
        ST["Session Transcripts"]
        MD["Feature Markdown"]
    end

    subgraph "Correlation Engine (report-model.mjs)"
        GT --> PC["projectCommit"]
        ST --> PS["projectSession"]
        MD --> STREE["safeTree"]
        
        PC & PS & STREE --> BSL["buildStoryLinks"]
    end

    subgraph "Workbench UI (workbench.js)"
        BSL --> WB["Workbench View"]
        WB --> ED["Evidence Drawer"]
    end
```
**Sources:** [scripts/harness-inspector/report-model.mjs:97-132](), [scripts/harness-inspector/report-model.mjs:203-228](), [scripts/harness-inspector/report-model.mjs:300-318](), [scripts/harness-inspector/ui/workbench.js:43-47]()

---

## Reference Table: Support Tracks & Logic

| Concept | Implementation / Logic | Purpose |
| :--- | :--- | :--- |
| **Bootstrap Track** | `references/bootstrap/` | Guides 0→1 setup for projects without an existing harness. |
| **Evidence Drawer** | `evidence-drawer` (workbench.html) | Explains the confidence and limitations of a selected link [scripts/harness-inspector/ui/workbench.html:43-47](). |
| **Session Replay** | `sessionMode: 'replay'` (workbench.js) | A read-only playback of agent activity and tool calls [scripts/harness-inspector/ui/workbench.js:47-52](). |
| **Tool Families** | `TOOL_FAMILIES` (report-model.mjs) | Groups tools like `Read` (inspect) and `Bash` (verify) [scripts/harness-inspector/report-model.mjs:15-15](). |
| **ULID** | Session ID convention | Provides sortable, unique identifiers for task episodes. |

**Sources:** [scripts/harness-inspector/report-model.mjs:15-21](), [scripts/harness-inspector/ui/workbench.js:35-58](), [scripts/harness-inspector/ui/workbench.html:43-47]()