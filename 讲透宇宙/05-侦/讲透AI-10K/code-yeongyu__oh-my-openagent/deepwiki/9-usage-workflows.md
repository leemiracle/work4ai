<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 9 Usage Workflows · fetched 2026-11-19 -->

# Usage Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh-cn.md](README.zh-cn.md)
- [assets/oh-my-opencode.schema.json](assets/oh-my-opencode.schema.json)
- [docs/examples/coding-focused.jsonc](docs/examples/coding-focused.jsonc)
- [docs/examples/default.jsonc](docs/examples/default.jsonc)
- [docs/examples/planning-focused.jsonc](docs/examples/planning-focused.jsonc)
- [docs/guide/agent-model-matching.md](docs/guide/agent-model-matching.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [docs/guide/orchestration.md](docs/guide/orchestration.md)
- [docs/guide/overview.md](docs/guide/overview.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [docs/reference/features.md](docs/reference/features.md)
- [docs/reference/omo-json.md](docs/reference/omo-json.md)
- [script/build-schema-document.ts](script/build-schema-document.ts)
- [script/build-schema.test.ts](script/build-schema.test.ts)
- [script/build-schema.ts](script/build-schema.ts)
- [script/script-typecheck.test.ts](script/script-typecheck.test.ts)

</details>



This page summarizes common usage patterns for `oh-my-openagent` and related OmO harnesses. It is a parent-page overview: it connects user intent to the main workflow entry points and links to child pages for details. OmO’s orchestration model uses a main agent that plans, delegates, and verifies; available workflows range from direct ultrawork prompts to reviewed plans, consultation, headless runs, and DAG-based execution. [docs/guide/overview.md:67-92]() [README.md:71-76]()

For details, see [Ultrawork Mode](#9.1), [Planning Workflow](#9.2), [Deep Work with Hephaestus](#9.3), [Debugging and Consultation](#9.4), [Non-Interactive and CI Mode](#9.5), and [mass-ulw and DAG Orchestration](#9.6).

Sources: [docs/guide/overview.md:67-92]() [README.md:71-76]()

---

## Overview

Choose a workflow according to how much structure and autonomy the task needs. A direct `ultrawork` prompt asks the agent to explore, plan, implement, and verify; `/ulw-plan` offers an interview-based planning path before `/ulw-execute`; and `mass ulw` expresses a request as a graph of parallel agent work. [docs/guide/overview.md:24-35]() [README.md:71-76]()

| Workflow | Entry point | High-level purpose |
|---|---|---|
| [Ultrawork Mode](#9.1) | `ultrawork` or `ulw` | Autonomous, multi-step work with exploration, planning, and verification. [docs/guide/overview.md:24-35]() |
| [Planning Workflow](#9.2) | `/ulw-plan`, then `/ulw-execute` | Interview-based planning and execution of an approved plan. [docs/guide/overview.md:32-35]() |
| [Deep Work with Hephaestus](#9.3) | Delegate to Hephaestus | A dedicated child-page workflow for autonomous deep work. |
| [Debugging and Consultation](#9.4) | `@oracle`, `@explore`, `@librarian` | Architecture advice, codebase search, and documentation or OSS code research. [docs/guide/overview.md:78-90]() |
| [Non-Interactive and CI Mode](#9.5) | `oh-my-openagent run` | Headless execution and CI-oriented output. |
| [mass-ulw and DAG Orchestration](#9.6) | `mass ulw` | Large tasks represented as agent graphs, with parallel work and checks. [README.md:71-76]() |

Sources: [docs/guide/overview.md:24-35]() [docs/guide/overview.md:67-92]() [README.md:71-76]()

---

## Natural Language Space to Code Entity Space

A workflow begins with a user request. In the documented OmO Native flow, the `IntentGate` injects mode prompts for directives such as `ultrawork`/`ulw`; the main agent then plans, delegates, and verifies through the `task` tool. [docs/guide/overview.md:67-90]()

### Prompt Directives to Orchestration Entities

```mermaid
flowchart TB
    UserPrompt["Natural language request: 'ulw implement and verify a feature'"]
    IntentGate["IntentGate"]
    MainAgent["Main agent: session model"]
    TaskTool["task tool"]
    CategoryWorker["task(category: ...)"]
    ExploreAgent["task(subagent_type: 'explore')"]
    LibrarianAgent["task(subagent_type: 'librarian')"]

    UserPrompt --> IntentGate
    IntentGate --> MainAgent
    MainAgent --> TaskTool
    TaskTool --> CategoryWorker
    TaskTool --> ExploreAgent
    TaskTool --> LibrarianAgent
```

Sources: [docs/guide/overview.md:67-90]()

Planning takes a related path: `/ulw-plan` runs planning and review in the same session, then `/ulw-execute` hands the approved work plan to the main agent for execution. [docs/guide/overview.md:32-35]() [docs/guide/overview.md:86-92]()

### Planning Directives to Planning Entities

```mermaid
flowchart LR
    UserIntent["Natural language request: 'plan this work'"]
    UlwPlan["/ulw-plan"]
    PlanConsultant["plan-consultant"]
    PlanReviewer["plan-reviewer"]
    UlwExecute["/ulw-execute"]
    MainAgent["Main agent"]

    UserIntent --> UlwPlan
    UlwPlan --> PlanConsultant
    PlanConsultant --> PlanReviewer
    PlanReviewer --> UlwExecute
    UlwExecute --> MainAgent
```

Sources: [docs/guide/overview.md:86-92]() [docs/guide/overview.md:113-121]()

---

## Workflow Selection

The main agent runs in the user’s session and delegates by task type. Curated read-only agents such as `explore`, `librarian`, `plan-consultant`, and `plan-reviewer` are invoked by `subagent_type`; implementation work can be routed through a `category`, which supplies its own model and skills. [docs/guide/overview.md:96-121]() [docs/reference/features.md:29-47]()

| If the task needs… | Start with… | Relationship to the rest |
|---|---|---|
| End-to-end work with minimal upfront process | `ultrawork` / `ulw` | The main agent explores, plans, implements, and verifies. [docs/guide/overview.md:24-35]() |
| A reviewed plan before implementation | `/ulw-plan` | The planning path uses consultant and reviewer roles before `/ulw-execute`. [docs/guide/overview.md:86-92]() |
| A focused specialist perspective | `@explore`, `@librarian`, or `task(category: "architect")` | Read-only agents support search and research; the `architect` category provides a consultation lane. [docs/guide/overview.md:78-90]() |
| Broad work that can be split into parallel parts | `mass ulw` | The request is framed as an agent graph with parallel work and checks. [README.md:71-76]() |
| Automation outside an interactive session | `oh-my-openagent run` | See the CI and headless workflow child page. |

Sources: [docs/guide/overview.md:24-35]() [docs/guide/overview.md:67-92]() [docs/guide/overview.md:96-121]() [docs/reference/features.md:29-47]() [README.md:71-76]()

---

## Sub-Pages Overview

The child pages provide the operational detail for each workflow. Ultrawork and planning are complementary: use ultrawork for direct execution, or begin with `/ulw-plan` when the plan itself needs to be developed and reviewed before execution. [docs/guide/overview.md:24-35]() [docs/guide/overview.md:86-92]()

- **[Ultrawork Mode](#9.1)** — `/ultrawork` and `ulw` entry points, directive behavior, and session-level workflow details.
- **[Planning Workflow](#9.2)** — `/start-work` and `ulw-plan`, interview-mode planning, plan scaffolding, and review gates.
- **[Deep Work with Hephaestus](#9.3)** — Delegating autonomous exploration and end-to-end execution to Hephaestus.
- **[Debugging and Consultation](#9.4)** — Using Oracle, Explore, and Librarian for architecture, codebase search, documentation, and debugging.
- **[Non-Interactive and CI Mode](#9.5)** — Headless `oh-my-openagent run` workflows, event streaming, completion detection, and JSON output.
- **[mass-ulw and DAG Orchestration](#9.6)** — `mass-ulw`, DAG orchestration, parallel waves, verification, and failure handling.

Sources: [docs/guide/overview.md:24-35]() [docs/guide/overview.md:67-92]() [docs/guide/overview.md:113-121]() [README.md:71-76]()

---

## Summary

Usage workflows range from a single natural-language request to deliberate planning or large-scale parallel execution. The main agent coordinates work through the `task` tool, with categories and curated agents providing specialized paths; child pages cover the mechanics of each workflow. [docs/guide/overview.md:67-92]() [docs/guide/overview.md:96-121]()

Sources: [docs/guide/overview.md:67-92]() [docs/guide/overview.md:96-121]()

---

