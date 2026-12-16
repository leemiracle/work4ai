<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenRoom · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [apps/webuiapps/src/components/ChatPanel/index.tsx](apps/webuiapps/src/components/ChatPanel/index.tsx)
- [apps/webuiapps/src/components/Shell/index.tsx](apps/webuiapps/src/components/Shell/index.tsx)
- [apps/webuiapps/src/lib/diskStorage.ts](apps/webuiapps/src/lib/diskStorage.ts)
- [apps/webuiapps/src/lib/llmClient.ts](apps/webuiapps/src/lib/llmClient.ts)
- [apps/webuiapps/src/lib/modManager.ts](apps/webuiapps/src/lib/modManager.ts)

</details>



This page describes the purpose and high-level structure of the **OpenRoom** repository. It explains what the project is, the two primary systems it contains, and how the repository is organized at the directory level. For details on any specific system, follow the links to the relevant child pages.

---

## What is OpenRoom?

OpenRoom is a monorepo that provides both a **runtime platform for AI-driven micro-frontend applications** (called VibeApps) and an **AI-powered development workflow** for generating those applications using Claude. The two systems are co-located because the workflow generates code that targets the runtime, so they share conventions, rules, and type contracts.

The runtime platform hosts VibeApps as isolated `iframe` micro-frontends inside a single parent React application. An external Agent (LLM) communicates with each app at runtime through a structured `postMessage`-based action system.

The AI workflow provides the `/vibe` Claude command, which drives a multi-stage pipeline that produces a complete, production-quality VibeApp from a plain-language description.

---

## Repository Structure

**Top-Level Directory Map**

```mermaid
graph TD
    REPO["OpenRoom/"]

    REPO --> SRC["src/\n(Vibe runtime platform)"]
    REPO --> CLAUDE[".claude/\n(AI development workflow)"]
    REPO --> TOOLCHAIN["toolchain config\n(.eslintrc, .husky/, .github/)"]

    SRC --> ROUTERS["src/routers/\n(route registration)"]
    SRC --> LIB["src/lib/\n(postMessage wrapper, appRegistry.ts)"]
    SRC --> PAGES["src/pages/{AppName}/\n(VibeApp source code)"]

    CLAUDE --> COMMANDS[".claude/commands/vibe.md\n(orchestrator entry point)"]
    CLAUDE --> STAGES[".claude/workflow/stages/\n(per-stage instructions)"]
    CLAUDE --> RULES[".claude/workflow/rules/\n(code generation constraints)"]
    CLAUDE --> THINKING[".claude/thinking/{AppName}/\n(per-app state, gitignored)"]

    TOOLCHAIN --> ESLINT[".eslintrc\nlint-staged"]
    TOOLCHAIN --> HUSKY[".husky/\npre-commit, commit-msg"]
    TOOLCHAIN --> CI[".github/workflows/ci.yml\n.github/dependabot.yml"]
```

Sources: [.gitignore:1-30](), [.claude/commands/vibe.md:1-20]()

---

## The Two Main Systems

### System 1 — Vibe Runtime Platform

The runtime platform is a React + TypeScript + Vite single-page application located under `src/`. Its role is to:

- Register and route to VibeApps via `src/lib/appRegistry.ts` and `src/routers/`
- Render each VibeApp inside an isolated `iframe`
- Broker all communication between the external Agent and each VibeApp via `postMessage` through the `@/lib` module

Each VibeApp lives under `src/pages/{AppName}/` and follows a strict directory contract. The app exposes its lifecycle through `index.tsx` (using `reportLifecycle`) and communicates with the Agent using `reportAction` and `useAgentActionListener`, both from `@/lib`.

See [Vibe Platform](#2) and [VibeApp Runtime Model](#2.1) for full details.

**Runtime Communication Model**

```mermaid
graph LR
    AGENT["Agent\n(external LLM)"]

    subgraph "Host Browser"
        HOST["Vibe Host App\nsrc/routers/, src/lib/"]
        REGISTRY["APP_STATIC_REGISTRY\nsrc/lib/appRegistry.ts"]

        subgraph "iframe per VibeApp"
            IDX["index.tsx\nreportLifecycle()"]
            COMPS["React Components\nreportAction()\nuseAgentActionListener()"]
            REPOS["repositories/\ncreateAppFileApi()"]
            LIB["@/lib\n(postMessage wrapper)"]
        end
    end

    NAS["NAS Storage\napps/{AppName}/data/"]

    AGENT <-->|"dispatches / receives actions"| LIB
    HOST <-->|"postMessage"| LIB
    HOST --> REGISTRY
    IDX --> LIB
    COMPS --> LIB
    REPOS --> LIB
    REPOS <-->|"relative file paths"| NAS
```

Sources: [.claude/workflow/rules/app-definition.md:1-98]()

---

### System 2 — AI Development Workflow

The workflow system is driven by a single Claude command defined in [.claude/commands/vibe.md:1-166](). The entry point is `/vibe {AppName} [Description]`.

The command orchestrates two pipelines depending on the state tracked in `.claude/thinking/{AppName}/workflow.json`:

| Mode | Trigger | Stages |
|------|---------|--------|
| **Creation** | `workflow.json` does not exist | 6 stages: analysis → architecture → planning → codegen → assets → integration |
| **Resume** | `workflow.json` exists, no new description | Continues from `currentStage` |
| **Change** | `workflow.json` exists, all stages completed, new description provided | 4 stages: change-analysis → change-planning → change-codegen → change-verification |

The `--from=XX` flag resets any stage and all subsequent stages to `pending`, enabling targeted reruns.

See [AI Development Workflow](#3) and [Workflow Orchestrator](#3.1) for full details.

**Workflow Mode Selection and Pipelines**

```mermaid
flowchart TD
    CMD["/vibe AppName args"]
    CHECK{"workflow.json\nexists?"}

    CMD --> CHECK

    CHECK -->|"No"| CREATE["Creation Mode\nmode = create\n.claude/commands/vibe.md:50-53"]
    CHECK -->|"Yes, no Description"| RESUME["Resume Mode\nread currentStage\n.claude/commands/vibe.md:61-63"]
    CHECK -->|"Yes + Description"| DONE{"All stages\ncompleted?"}
    DONE -->|"No"| RESUME
    DONE -->|"Yes"| CHANGE["Change Mode\nmode = change\n.claude/commands/vibe.md:55-59"]

    CREATE --> P1["01-analysis\n02-architecture\n03-planning\n04-codegen\n05-assets\n06-integration"]
    CHANGE --> P2["01-change-analysis\n02-change-planning\n03-change-codegen\n04-change-verification"]
    RESUME --> REWIND["--from=XX flag:\nreset target + subsequent\nstages to pending"]
```

Sources: [.claude/commands/vibe.md:14-22](), [.claude/commands/vibe.md:46-65]()

---

### System 3 — Developer Toolchain

Standard developer tooling enforces code quality and CI without AI involvement:

| Tool | Config File | Purpose |
|------|-------------|---------|
| ESLint + Prettier | `.eslintrc` | Code style and quality linting |
| Husky | `.husky/pre-commit`, `.husky/commit-msg` | Git hook enforcement |
| lint-staged | `package.json` | Per-staged-file lint on commit |
| commitlint | `.commitlintrc` | Enforce conventional commit types |
| GitHub Actions | `.github/workflows/ci.yml` | `pnpm lint` + `pnpm build` on push/PR |
| Dependabot | `.github/dependabot.yml` | Weekly npm and Actions updates |

See [Developer Toolchain](#6) for full details.

---

## Key Conventions Shared Between Systems

The AI workflow generates code that runs on the Vibe platform. Several conventions are shared as a contract between them:

- **`APP_ID`**: Each VibeApp has a unique kebab-case string identifier registered in `src/lib/appRegistry.ts` and embedded in the app's `meta/meta.yaml`.
- **`@/lib`**: All platform APIs (`reportLifecycle`, `reportAction`, `useAgentActionListener`, `createAppFileApi`) are accessed through this path alias. The workflow rules prohibit direct calls to `@gui/vibe-container`.
- **`workflow.json`**: Persisted at `.claude/thinking/{AppName}/workflow.json`, tracks the stage state for a given VibeApp across invocations. This directory is gitignored ([.gitignore:25]()).
- **Rule files**: `.claude/workflow/rules/` contains Markdown rule files (e.g., `app-definition.md`, `data-interaction.md`) that are injected as context into each pipeline stage. See [Development Rules](#4).

**Code Entity Map: Workflow Output → Runtime Target**

```mermaid
graph LR
    subgraph "AI Workflow outputs"
        WF["workflow.json\n.claude/thinking/{AppName}/"]
        RB["requirement-breakdown.json\noutputs/"]
        SD["solution-design.json\noutputs/"]
        AM["asset-manifest.json\noutputs/"]
    end

    subgraph "Runtime code generated"
        APPDIR["src/pages/{AppName}/\n(components, actions, repositories)"]
        ROUTE["src/routers/index.tsx\n(route entry)"]
        REG["src/lib/appRegistry.ts\n(APP_STATIC_REGISTRY entry)"]
        META["src/pages/{AppName}/meta/\nguide.md + meta.yaml"]
        SEED["src/pages/{AppName}/data/\n(seed JSON)"]
    end

    SD -->|"drives codegen"| APPDIR
    SD -->|"06-integration registers"| ROUTE
    SD -->|"06-integration registers"| REG
    RB -->|"informs"| META
    AM -->|"informs asset placement"| APPDIR
    WF -->|"tracks stage status"| SEED
```

Sources: [.claude/commands/vibe.md:66-104](), [.claude/workflow/rules/app-definition.md:56-78]()

---

