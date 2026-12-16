# Page: Open Design — Project Overview

# Open Design — Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUICKSTART.md](QUICKSTART.md)
- [README.md](README.md)
- [apps/daemon/bin/od.mjs](apps/daemon/bin/od.mjs)
- [apps/daemon/package.json](apps/daemon/package.json)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/desktop/vendor/dom-to-pptx/README.md](apps/desktop/vendor/dom-to-pptx/README.md)
- [apps/web/package.json](apps/web/package.json)
- [docs/i18n/QUICKSTART.de.md](docs/i18n/QUICKSTART.de.md)
- [docs/i18n/QUICKSTART.ja-JP.md](docs/i18n/QUICKSTART.ja-JP.md)
- [docs/i18n/QUICKSTART.ko.md](docs/i18n/QUICKSTART.ko.md)
- [docs/i18n/QUICKSTART.pt-BR.md](docs/i18n/QUICKSTART.pt-BR.md)
- [docs/i18n/QUICKSTART.th.md](docs/i18n/QUICKSTART.th.md)
- [docs/i18n/QUICKSTART.zh-CN.md](docs/i18n/QUICKSTART.zh-CN.md)
- [docs/i18n/QUICKSTART.zh-TW.md](docs/i18n/QUICKSTART.zh-TW.md)
- [docs/windows-troubleshooting.md](docs/windows-troubleshooting.md)
- [e2e/package.json](e2e/package.json)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/metatool/src/index.ts](packages/metatool/src/index.ts)
- [packages/platform/package.json](packages/platform/package.json)
- [packages/sidecar-proto/package.json](packages/sidecar-proto/package.json)
- [packages/sidecar/package.json](packages/sidecar/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tools/dev/package.json](tools/dev/package.json)
- [tools/pack/package.json](tools/pack/package.json)

</details>



Open Design (OD) is an open-source alternative to Claude Design, built as a local-first, web-deployable platform featuring Bring-Your-Own-Key (BYOK) capabilities at every layer [README.md:1-5](). It transforms existing coding agent CLIs—such as Claude Code, Codex, and Cursor Agent—into high-fidelity design engines by wrapping them in specialized workflows driven by functional **skills**, brand-grade `DESIGN.md` systems, and ready-to-use plugins [README.md:33-36]().

The core value proposition of Open Design is its "anti-AI-slop" philosophy. Instead of allowing models to generate generic, unstructured layouts, OD enforces a multi-layered prompt stack and rigourous linting rules that make the agent behave like a senior designer equipped with a working filesystem, deterministic color palettes, and strict layout guidelines [README.md:36-38]().

Sources: [README.md:1-38]()

---

## Monorepo Layout & Core Subsystems

Open Design is structured as a pnpm monorepo [package.json:5-6]() comprising several top-level directories that separate concerns between applications, shared packages, tooling, and design assets:

- `apps/`: Houses primary runtimes including the backend daemon (`apps/daemon/`) [apps/daemon/package.json:5-6](), the React frontend (`apps/web/`) [apps/web/package.json:5-6](), the desktop Electron application (`apps/desktop/`) [apps/desktop/package.json:5-6](), and packaged runtimes (`apps/packaged/`).
- `packages/`: Contains shared pure TypeScript contracts, protocol definitions, and platform utilities (`packages/contracts/`, `packages/sidecar-proto/`, `packages/platform/`) [packages/contracts/package.json:6]().
- `tools/`: Build, dev server orchestration, packaging, and release automation utilities (`tools/dev/`, `tools/pack/`, `tools/release/`) [tools/pack/package.json:7]().
- `plugins/`: Curated and community-contributed functional plugins and workflow lanes.
- `design-systems/`: Over 150 bundled brand design systems containing tokens, component definitions, and `DESIGN.md` contracts.
- `skills/`: Reusable capability modules invoked by agents during execution loops [README.md:189]().

### System Relationship Diagram

The following diagram illustrates how user intent flows through specific codebase entities to produce rendered output, bridging natural language space to code entity space.

**User Intent to Code Entity Flow**
```mermaid
graph TD
    User["User Brief"] --> ProjectView["apps/web/src/components/ProjectView.tsx"]
    ProjectView --> ChatComposer["apps/web/src/components/ChatComposer.tsx"]
    
    subgraph "Prompt Composition"
        ChatComposer --> SystemPrompt["apps/daemon/src/prompts/system.ts"]
        SystemPrompt --> DS["apps/daemon/src/runtimes/chat-prompt-inputs.ts"]
        SystemPrompt --> SK["apps/daemon/src/plugins/index.ts"]
    end
    
    ChatComposer --> DaemonAPI["apps/daemon/src/server.ts:POST /api/chat"]
    DaemonAPI --> AgentManager["apps/daemon/src/agents.ts:resolveAgentLaunch"]
    
    subgraph "Execution Layer"
        AgentManager --> CLI["Claude Code / Codex / DeepSeek Harness"]
        CLI --> ProjectFiles["apps/daemon/src/project-root.ts:resolveProjectRoot"]
    end
    
    CLI --> StreamParser["apps/web/src/artifacts/parser.ts"]
    StreamParser --> ArtifactManifest["apps/web/src/artifacts/manifest.ts"]
    ArtifactManifest --> UI["Rendered Artifact"]
```
Sources: [README.md:34-36](), [apps/daemon/package.json:5-6](), [apps/web/package.json:5-6](), [tools/pack/package.json:7]()

---

## Deployment Topologies

Open Design supports multiple deployment modes tailored for local development, enterprise servers, desktop use, or protocol integration:

| Topology | Description | Key Code Path / Config |
| :--- | :--- | :--- |
| **Fully Local** | Daemon and Web run locally, utilizing native CLI agents on the host machine. | `pnpm tools-dev` [package.json:15]() |
| **Docker / Nix** | Containerized deployment via single-container images and Compose configurations. | `deploy/` and `Dockerfile` [QUICKSTART.md:37-77]() |
| **Packaged App** | Native desktop application shell for macOS and Windows. | `apps/desktop/` [apps/desktop/package.json:6]() |
| **MCP Integration** | External developer tools and agents connecting via the Model Context Protocol. | `apps/daemon/src/mcp.ts` [apps/daemon/bin/od.mjs:1-10]() |

Sources: [README.md:34](), [package.json:15](), [QUICKSTART.md:37-77](), [apps/desktop/package.json:6](), [apps/daemon/bin/od.mjs:1-10]()

---

## The Generation Lifecycle

The agent generation turn is structured around strict deterministic milestones to maintain design consistency and code validity:

1. **Discovery Turn**: Collects brand and audience brief parameters using structured question forms before writing code [QUICKSTART.md:185]().
2. **Direction & System Selection**: Resolves effective design system rules from `design-systems/` and injects prompt constraints [README.md:187]().
3. **Agent CLI Execution**: Spawns the detected agent runtime through adapter scripts (`apps/daemon/src/agents.ts`) to stream code changes.
4. **Critique Theater**: Evaluates generated assets against predefined design criteria and multi-panelist score thresholds [QUICKSTART.md:185]().
5. **Artifact Streaming & Rendering**: Streams events via Server-Sent Events (SSE) to update the sandboxed frontend preview (`apps/web/`) [README.md:185]().

**Subsystem Interaction Diagram**
```mermaid
sequenceDiagram
    participant FE as "apps/web/src/components/ProjectView.tsx"
    participant D as "apps/daemon/src/server.ts"
    participant DB as "apps/daemon/src/db.ts"
    participant CT as "apps/daemon/src/critique/orchestrator.ts"
    
    FE->>D: "POST /api/chat"
    D->>DB: "persist message (SQLite better-sqlite3)"
    D->>D: "spawn agent CLI (apps/daemon/src/agents.ts)"
    
    loop Streaming Turn
        D-->>FE: "SSE AgentEvent Stream"
        FE->>FE: "apps/web/src/artifacts/parser.ts"
    end
    
    D->>CT: "run critique loop (Critique Theater)"
    CT-->>D: "Composite Score & Feedback"
    D-->>FE: "Feedback Event for Self-Correction"
```
Sources: [QUICKSTART.md:185](), [apps/daemon/package.json:5-6](), [apps/web/package.json:5-6]()

---

## Detailed Documentation

For a deeper dive into specific areas of Open Design, refer to the following child pages:

* **[Getting Started & Quickstart](#1.1)** — Step-by-step installation instructions, cloning, `pnpm` workflows, daemon configuration, agent CLI detection, and Docker/Nix quickstarts [QUICKSTART.md:1-200]().
* **[Product Spec & Design Philosophy](#1.2)** — Detailed review of product specifications, core design bets, universal design rules, and living specification documents in `docs/spec.md` [README.md:33-38]().
* **[Contributing, Changelog & Roadmap](#1.3)** — Guidelines for code contribution, localized translations (`docs/i18n/`), changelog schemas, and contributor tracking datasets [README.md:28]().

Sources: [README.md:28-38](), [QUICKSTART.md:1-200]()

---

# Page: Getting Started & Quickstart

# Getting Started & Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AGENTS.md](.github/AGENTS.md)
- [.github/actions/setup-workspace/action.yml](.github/actions/setup-workspace/action.yml)
- [.github/config/convergence-exact.json](.github/config/convergence-exact.json)
- [.github/config/convergence.json](.github/config/convergence.json)
- [.github/config/postinstall.json](.github/config/postinstall.json)
- [.github/scripts/convergence.py](.github/scripts/convergence.py)
- [.github/scripts/lib/github.py](.github/scripts/lib/github.py)
- [.github/scripts/lib/postinstall_plan.py](.github/scripts/lib/postinstall_plan.py)
- [.github/scripts/lib/r2.py](.github/scripts/lib/r2.py)
- [.github/scripts/lib/workload_products.py](.github/scripts/lib/workload_products.py)
- [.github/scripts/postinstall.py](.github/scripts/postinstall.py)
- [QUICKSTART.md](QUICKSTART.md)
- [apps/daemon/bin/od.mjs](apps/daemon/bin/od.mjs)
- [apps/desktop/vendor/dom-to-pptx/README.md](apps/desktop/vendor/dom-to-pptx/README.md)
- [apps/packaged/src/config.ts](apps/packaged/src/config.ts)
- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/sidecar/server.ts](apps/web/sidecar/server.ts)
- [apps/web/tests/runtime/app-route-export.test.ts](apps/web/tests/runtime/app-route-export.test.ts)
- [apps/web/tests/sidecar-proxy-daemon-unavailable.test.ts](apps/web/tests/sidecar-proxy-daemon-unavailable.test.ts)
- [apps/web/tests/sidecar-proxy.test.ts](apps/web/tests/sidecar-proxy.test.ts)
- [docs/i18n/QUICKSTART.de.md](docs/i18n/QUICKSTART.de.md)
- [docs/i18n/QUICKSTART.ja-JP.md](docs/i18n/QUICKSTART.ja-JP.md)
- [docs/i18n/QUICKSTART.ko.md](docs/i18n/QUICKSTART.ko.md)
- [docs/i18n/QUICKSTART.pt-BR.md](docs/i18n/QUICKSTART.pt-BR.md)
- [docs/i18n/QUICKSTART.th.md](docs/i18n/QUICKSTART.th.md)
- [docs/i18n/QUICKSTART.zh-CN.md](docs/i18n/QUICKSTART.zh-CN.md)
- [docs/i18n/QUICKSTART.zh-TW.md](docs/i18n/QUICKSTART.zh-TW.md)
- [docs/windows-troubleshooting.md](docs/windows-troubleshooting.md)
- [e2e/lib/playwright/runtime-identity.ts](e2e/lib/playwright/runtime-identity.ts)
- [e2e/lib/tools-dev/cli.ts](e2e/lib/tools-dev/cli.ts)
- [e2e/lib/tools-dev/runtime.ts](e2e/lib/tools-dev/runtime.ts)
- [e2e/lib/tools-dev/types.ts](e2e/lib/tools-dev/types.ts)
- [e2e/tests/scripts/convergence.test.ts](e2e/tests/scripts/convergence.test.ts)
- [e2e/tests/scripts/postinstall.test.ts](e2e/tests/scripts/postinstall.test.ts)
- [packages/metatool/src/index.ts](packages/metatool/src/index.ts)
- [scripts/postinstall.mjs](scripts/postinstall.mjs)
- [tools/dev/src/cli-args.ts](tools/dev/src/cli-args.ts)
- [tools/dev/src/config.ts](tools/dev/src/config.ts)
- [tools/dev/src/diagnostics.ts](tools/dev/src/diagnostics.ts)
- [tools/dev/src/index.ts](tools/dev/src/index.ts)
- [tools/dev/tests/cli-args.test.ts](tools/dev/tests/cli-args.test.ts)
- [tools/dev/tests/diagnostics.test.ts](tools/dev/tests/diagnostics.test.ts)
- [vercel.json](vercel.json)

</details>



This page provides a technical step-by-step guide for setting up Open Design (OD) in a local, native, or containerized environment. Open Design is architected as a decoupled system comprising a Next.js frontend (`apps/web/`) and an Express/Node.js daemon (`apps/daemon/`) that manages local agent lifecycles, skill resolution, and filesystem persistence [QUICKSTART.md:5-15](), [apps/web/next.config.ts:8-25]().

Sources: [QUICKSTART.md:5-15](), [apps/web/next.config.ts:8-25]()

---

## Local Installation & Environment Requirements

Open Design enforces strict runtime version boundaries:
*   **Node.js:** `~24` (Node 24.x), enforced via `package.json#engines` [QUICKSTART.md:9]() and validated by startup checks in [`tools/dev/src/diagnostics.ts`]() [tools/dev/src/index.ts:113-115]().
*   **pnpm:** `10.33.x` (pinned to `pnpm@10.33.2` via `packageManager`). Use Corepack to select the pinned version automatically [QUICKSTART.md:10]() or install globally if restricted on Windows native environments [docs/windows-troubleshooting.md:101-112]().
*   **Operating Systems:** macOS, Linux, and WSL2 are primary paths [QUICKSTART.md:11](). Native Windows is fully supported with specific build tools for native addons like `better-sqlite3` [docs/windows-troubleshooting.md:3-150]().

### 1. Environment Preparation
Enable Corepack and verify the pnpm binary version [QUICKSTART.md:30-35]():

```bash
corepack enable
corepack pnpm --version   # should print 10.33.2
```

For native Windows installations where Corepack encounters permission restrictions on system directories, install pnpm globally instead [docs/windows-troubleshooting.md:101-112]():

```powershell
npm install -g pnpm@10.33.2
pnpm -v   # should print 10.33.2
```

### 2. Clone, Build Prereqs & Install
```bash
git clone https://github.com/nexu-io/open-design.git
cd open-design
pnpm install
```
On Windows native environments, native compilation of SQLite bindings requires approved builds [docs/windows-troubleshooting.md:133-149]():
```powershell
pnpm approve-builds
pnpm install
```

Sources: [QUICKSTART.md:9-35](), [tools/dev/src/index.ts:113-115](), [docs/windows-troubleshooting.md:101-150]()

---

## Development Workflows (`tools-dev`)

The primary orchestration interface for local development is the `tools-dev` CLI located in [`tools/dev/src/index.ts`]() and configured via [`tools/dev/src/config.ts`]() [tools/dev/src/index.ts:1-76](), [tools/dev/src/config.ts:20-68](). It manages sidecar processes for the daemon, web frontend, and desktop shell [tools/dev/src/config.ts:24-27]().

*   **Background Orchestration (Daemon + Web + Desktop)**:
    ```bash
    pnpm tools-dev
    ```
*   **Foreground Development Server (Daemon + Web)**:
    ```bash
    pnpm tools-dev run web
    ```
*   **Runtime Status & Diagnostics**:
    ```bash
    pnpm tools-dev status
    pnpm tools-dev logs
    pnpm tools-dev check
    ```

### Natural Language to Code Entity Mapping: Development Lifecycle

Title: "DevelopmentWorkflowOrchestration"
```mermaid
graph TD
    "CLIUserCommand" -- "pnpm tools-dev" --> "CLIEntry[tools/dev/src/index.ts]"
    "CLIEntry[tools/dev/src/index.ts]" -- "resolveToolDevConfig()" --> "ToolConfig[tools/dev/src/config.ts]"
    "ToolConfig[tools/dev/src/config.ts]" -- "launchSidecar()" --> "DaemonSidecar[apps/daemon/src/sidecar/index.ts]"
    "ToolConfig[tools/dev/src/config.ts]" -- "startWebSidecar()" --> "WebSidecar[apps/web/sidecar/server.ts]"
    "WebSidecar[apps/web/sidecar/server.ts]" -- "next.config.ts" --> "NextServer[Next.js Server]"
    "DaemonSidecar[apps/daemon/src/sidecar/index.ts]" -- "Express API" --> "DaemonServer[apps/daemon/src/server.ts]"
```
Sources: [tools/dev/src/index.ts:1-76](), [tools/dev/src/config.ts:20-68](), [apps/web/sidecar/server.ts:1-88](), [apps/web/next.config.ts:8-25]()

Sources: [QUICKSTART.md:175-218](), [tools/dev/src/index.ts:1-76](), [tools/dev/src/config.ts:20-68]()

---

## Agent Detection & Execution Modes

Open Design delegates artifact generation and reasoning to external CLI agents or BYOK API keys [QUICKSTART.md:12-16](). 

| Execution Mode | Picker Value | Technical Mechanism |
| :--- | :--- | :--- |
| **Local CLI** | `"Local CLI"` | Daemon scans `PATH` via [`apps/daemon/src/runtimes/registry.ts`](), spawns the detected executable inside the project workspace directory, and parses stdout streams [QUICKSTART.md:12-16]() |
| **API Mode** | `"BYOK"` | Direct integration with Anthropic, OpenAI, or OpenRouter endpoints configured via [`SettingsDialog`] or environment variables [QUICKSTART.md:12]() |

If global CLI tools (such as Claude Code or Codex) are installed via `npm install -g` or Homebrew but not detected by the daemon GUI due to a minimal login shell `PATH`, use **Rescan** under **Models & providers → Local CLI** after ensuring binaries reside on the daemon process `PATH` [QUICKSTART.md:16]().

Sources: [QUICKSTART.md:12-16](), [apps/web/sidecar/server.ts:29-46]()

---

## First Artifact Generation & Pipeline

When submitting a prompt from the Home surface or Studio, the system processes a multi-stage compilation and execution flow.

### Generation Pipeline Steps
1.  **Discovery Turn-1**: An interactive form clarifies user intent and functional direction [QUICKSTART.md:185]().
2.  **Prompt Stack Assembly**: The daemon stacks discovery parameters, the active brand `DESIGN.md` from [`design-systems/`], and functional `SKILL.md` workflows from [`design-templates/`] [QUICKSTART.md:187-190]().
3.  **Agent Invocation**: The selected runtime or BYOK client executes within the project scope, emitting structured tool events and files [QUICKSTART.md:185]().
4.  **Streaming & Parsing**: Agent outputs stream via Server-Sent Events (SSE) to the frontend parser, which extracts `<artifact>` blocks for rendering [QUICKSTART.md:185]().
5.  **Runtime Persistence**: Generated files and SQLite state are committed to the `.od/` directory structure [QUICKSTART.md:185]().

### Natural Language to Code Entity Mapping: Generation Sequence

Title: "ArtifactGenerationPipeline"
```mermaid
graph TD
    "UserPrompt" -- "Submit" --> "QuestionForm[src/components/QuestionForm.tsx]"
    "QuestionForm[src/components/QuestionForm.tsx]" -- "POST /api/chat" --> "Server[apps/daemon/src/server.ts]"
    "Server[apps/daemon/src/server.ts]" -- "resolveAgentLaunch()" --> "Agents[apps/daemon/src/agents.ts]"
    "Agents[apps/daemon/src/agents.ts]" -- "spawn()" --> "AgentRuntime[Local CLI / BYOK]"
    "AgentRuntime[Local CLI / BYOK]" -- "stdout Stream" --> "StreamParser[apps/daemon/src/claude-stream.ts]"
    "StreamParser[apps/daemon/src/claude-stream.ts]" -- "SSE Push" --> "FrontendParser[src/artifacts/parser.ts]"
    "FrontendParser[src/artifacts/parser.ts]" -- "Render" --> "FileViewer[src/components/FileViewer.tsx]"
```
Sources: [QUICKSTART.md:185](), [apps/web/sidecar/server.ts:29-46]()

Sources: [QUICKSTART.md:185-190]()

---

## Docker Quickstart & BYOK Mode

For containerized environments or users avoiding local Node.js setup, Open Design provides a production container image via Docker Compose [QUICKSTART.md:37-44]().

### Docker Compose Setup
1. Change into the deployment directory and copy the configuration template [QUICKSTART.md:58-63]():
   ```bash
   cd deploy
   cp .env.example .env
   ```
2. Generate a secure API token and assign it to `OD_API_TOKEN` in `deploy/.env` [QUICKSTART.md:65-71]():
   ```bash
   openssl rand -hex 32
   ```
3. Start the container stack [QUICKSTART.md:73-77]():
   ```bash
   docker compose up -d
   ```
4. Access the web interface at `http://127.0.0.1:7456` [QUICKSTART.md:79-83]().

### BYOK Configuration
In server-only or container deployments lacking local CLI executables, users supply provider API keys (OpenAI, Anthropic, OpenRouter) via the `SettingsDialog` UI. The daemon manages secure proxying and fallback execution [QUICKSTART.md:12]().

Sources: [QUICKSTART.md:37-150]()

---

# Page: Product Spec & Design Philosophy

# Product Spec & Design Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/daemon/src/prompts/deck-framework.ts](apps/daemon/src/prompts/deck-framework.ts)
- [apps/daemon/src/prompts/discovery.ts](apps/daemon/src/prompts/discovery.ts)
- [apps/daemon/src/prompts/media-contract.ts](apps/daemon/src/prompts/media-contract.ts)
- [apps/daemon/src/prompts/system.ts](apps/daemon/src/prompts/system.ts)
- [apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap](apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap)
- [apps/daemon/tests/prompts/api-mode-override.test.ts](apps/daemon/tests/prompts/api-mode-override.test.ts)
- [apps/daemon/tests/prompts/discovery-form.test.ts](apps/daemon/tests/prompts/discovery-form.test.ts)
- [apps/daemon/tests/prompts/discovery-localization-drift.test.ts](apps/daemon/tests/prompts/discovery-localization-drift.test.ts)
- [apps/daemon/tests/prompts/discovery-todo-cap.test.ts](apps/daemon/tests/prompts/discovery-todo-cap.test.ts)
- [apps/daemon/tests/prompts/system.test.ts](apps/daemon/tests/prompts/system.test.ts)
- [apps/daemon/tests/system-prompt-template.test.ts](apps/daemon/tests/system-prompt-template.test.ts)
- [mocks/scripts/contract-check.sh](mocks/scripts/contract-check.sh)
- [packages/contracts/src/index.ts](packages/contracts/src/index.ts)
- [packages/contracts/src/prompts/deck-framework.ts](packages/contracts/src/prompts/deck-framework.ts)
- [packages/contracts/src/prompts/discovery.ts](packages/contracts/src/prompts/discovery.ts)
- [packages/contracts/src/prompts/media-contract.ts](packages/contracts/src/prompts/media-contract.ts)
- [packages/contracts/src/prompts/system.ts](packages/contracts/src/prompts/system.ts)
- [packages/contracts/tests/system-prompt-api-mode.test.ts](packages/contracts/tests/system-prompt-api-mode.test.ts)
- [packages/contracts/tests/system-prompt.test.ts](packages/contracts/tests/system-prompt.test.ts)

</details>



This page details the product specification, core architectural bets, target users, non-goals, the anti-AI-slop philosophy, craft/universal design rules, and living specifications for Open Design (OD). It serves as the authoritative technical reference for how OD frames requirements, composes system prompts, and guarantees visual and structural quality across runtimes.

Sources: [README.md:32-40](), [apps/daemon/src/prompts/system.ts:1-31]()

## 1. Core Philosophy: Anti-AI-Slop & Craft Discipline

Open Design addresses the widespread issue of generic AI design outputs—characterized by purple gradients, generic font stacks, and unverified mock metrics—by embedding quality enforcement directly into the prompt composition pipeline and runtime validators.

### The Prompt-Enforced Quality Stack
The daemon and contracts packages orchestrate quality rules across layered components before any agent execution begins:

| Layer | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Discovery & Philosophy** | `DISCOVERY_AND_PHILOSOPHY` in `apps/daemon/src/prompts/discovery.ts` | Foundational rules for brand-asset discovery, concise brief handling, and agent behavioral boundaries [apps/daemon/src/prompts/discovery.ts:25-45](). |
| **Prompt Composition** | `composeSystemPrompt()` in `apps/daemon/src/prompts/system.ts` | Hierarchical stack assembling base charter, design systems, skills, and deck frameworks [apps/daemon/src/prompts/system.ts:1-31](). |
| **Verification Policy** | Verification section in `composeSystemPrompt` | Enforces single-pass, end-of-turn visual checks with hard token budgets to prevent infinite screenshot-retry loops [apps/daemon/tests/prompts/system.test.ts:136-150](). |
| **Media Contracts** | `MEDIA_USER_REPLY_CONTRACT` in `apps/daemon/src/prompts/media-contract.ts` | Governs structured error handling, next-step branches, and localized user replies for media dispatch [apps/daemon/src/prompts/media-contract.ts:38-60](). |

Title: Anti-Slop Prompt and Verification Flow
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        A["composeSystemPrompt(apps/daemon/src/prompts/system.ts)"] --> B["DISCOVERY_AND_PHILOSOPHY(apps/daemon/src/prompts/discovery.ts)"]
        B --> C["renderDeckFrameworkDirective(packages/contracts/src/prompts/deck-framework.ts)"]
        C --> D["AgentAdapterExecution"]
        D --> E["Single-Pass Verification Gate"]
    end
    subgraph "NaturalLanguageSpace"
        NL1["'Build a clean 16:9 pitch deck'"] --> A
        NL2["'Avoid purple generic gradients'"] --> B
    end
```
Sources: [apps/daemon/src/prompts/system.ts:1-31](), [apps/daemon/src/prompts/discovery.ts:25-45](), [packages/contracts/src/prompts/deck-framework.ts:47-75](), [apps/daemon/tests/prompts/system.test.ts:136-150]()

## 2. Product Specification & Core Bets

### Target Users
1. **Developers & Technical Designers:** Practitioners utilizing local coding assistants who require reliable, code-first design deliverables (`.html`, `.tsx`, `.css`) [README.md:32-38]().
2. **Design System Maintainers:** Teams standardizing brand tokens via structured `DESIGN.md` contracts [README.md:32-38]().
3. **Plugin & Skill Authors:** Creators packaging domain logic into portable `SKILL.md` and manifest bundles [README.md:32-38]().
4. **Self-Hosting Enterprises:** Deployments relying on local daemon runtimes, BYOK endpoints, or OpenDesign AMR (`vela`) [README.md:32-38]().

### Core Bets & Non-Goals
- **Agent Interoperability over Lock-in:** OD functions as a management shell supporting dozens of CLI agent runtimes (Claude Code, DeepSeek Harness `dsh`, Codex, Cursor, OpenCode, Kimi) via Agent Client Protocol (ACP) and stdio bridges [README.md:32-38]().
- **Code-First Deliverables:** Rather than maintaining proprietary canvas file formats, OD outputs production-grade HTML, CSS, React components, and exportable document assets (PDF, PPTX, MP4) [README.md:32-38]().
- **Non-Goal:** Owning or rewriting core code execution engines. OD delegates generation directly to standard external CLI agent runtimes.

Sources: [README.md:32-40]()

## 3. The Prompt Composition Pipeline

The prompt composition architecture is shared between `apps/daemon/src/prompts/system.ts` and `packages/contracts/src/prompts/system.ts` to prevent drift across web, daemon, and API modes [apps/daemon/src/prompts/system.ts:1-31](), [packages/contracts/src/prompts/system.ts:1-47]().

### Composition Hierarchy
When a chat turn or project initialization runs, the system prompt is assembled in a precise sequence:
1. **Injection Resistance & Base Charter:** Pinned first to prevent prompt injection and establish the expert designer persona (`OFFICIAL_DESIGNER_PROMPT`) [apps/daemon/src/prompts/system.ts:32-47]().
2. **Discovery & Planning Layer:** Manages interactive question forms (`<question-form id="discovery">`), brand-spec extraction, and TodoWrite task lists [apps/daemon/src/prompts/discovery.ts:25-45]().
3. **Design System & Skill Blocks:** Injects active brand tokens (`DESIGN.md`) and workflow rules (`SKILL.md`) [apps/daemon/src/prompts/system.ts:1-31]().
4. **Deck Framework / Media Contracts:** Pinned last to override conflicting instructions when building presentations or media assets [apps/daemon/src/prompts/system.ts:18-27](), [apps/daemon/src/prompts/media-contract.ts:1-20]().

Title: Prompt Composition Architecture
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        SP["composeSystemPrompt(apps/daemon/src/prompts/system.ts)"] --> D["renderDiscoveryAndPhilosophy(apps/daemon/src/prompts/discovery.ts)"]
        SP --> DS["renderOfficialDesignerPrompt(apps/daemon/src/prompts/official-system.ts)"]
        SP --> SK["Active Skill Body & SKILL.md"]
        SP --> DF["renderDeckFrameworkDirective(packages/contracts/src/prompts/deck-framework.ts)"]
        SP --> MC["renderMediaGenerationContract(apps/daemon/src/prompts/media-contract.ts)"]
    end
    subgraph "NaturalLanguageSpace"
        Req["User Brief & Metadata"] --> SP
    end
```
Sources: [apps/daemon/src/prompts/system.ts:1-47](), [apps/daemon/src/prompts/discovery.ts:25-45](), [packages/contracts/src/prompts/deck-framework.ts:47-75](), [apps/daemon/src/prompts/media-contract.ts:1-20]()

## 4. Living Specifications & Test Fixtures

Architectural contracts are continuously verified via automated Vitest test suites and matrix snapshots. The prompt matrices in `apps/daemon/tests/prompts/` guard against regression in session modes (Plan, Ask, Design), locale overrides (e.g., `zh-CN`), and metadata templates [apps/daemon/tests/prompts/system.test.ts:93-108](), [apps/daemon/tests/system-prompt-template.test.ts:32-48](), [apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap:3-18]().

Sources: [apps/daemon/tests/prompts/system.test.ts:93-108](), [apps/daemon/tests/system-prompt-template.test.ts:32-48](), [apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap:3-18]()

---

# Page: Contributing, Changelog & Roadmap

# Contributing, Changelog & Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/publish_whats_new.py](.github/scripts/publish_whats_new.py)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/whats-new-publish.yml](.github/workflows/whats-new-publish.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/daemon/src/plugins/doctor.ts](apps/daemon/src/plugins/doctor.ts)
- [apps/daemon/src/plugins/trust.ts](apps/daemon/src/plugins/trust.ts)
- [apps/daemon/src/services/whats-new.ts](apps/daemon/src/services/whats-new.ts)
- [apps/daemon/tests/plugins-genui-component.test.ts](apps/daemon/tests/plugins-genui-component.test.ts)
- [apps/daemon/tests/plugins-tool-token-gate.test.ts](apps/daemon/tests/plugins-tool-token-gate.test.ts)
- [apps/daemon/tests/plugins-trust.test.ts](apps/daemon/tests/plugins-trust.test.ts)
- [apps/daemon/tests/whats-new.test.ts](apps/daemon/tests/whats-new.test.ts)
- [apps/web/src/components/WhatsNewPopup.tsx](apps/web/src/components/WhatsNewPopup.tsx)
- [apps/web/src/lib/whats-new.ts](apps/web/src/lib/whats-new.ts)
- [apps/web/tests/components/WhatsNewPopup.test.tsx](apps/web/tests/components/WhatsNewPopup.test.tsx)
- [apps/web/tests/lib/whats-new.test.ts](apps/web/tests/lib/whats-new.test.ts)
- [data/contributors.json](data/contributors.json)
- [data/events.jsonl](data/events.jsonl)
- [docs/i18n/CONTRIBUTING.de.md](docs/i18n/CONTRIBUTING.de.md)
- [docs/i18n/CONTRIBUTING.fr.md](docs/i18n/CONTRIBUTING.fr.md)
- [docs/i18n/CONTRIBUTING.ja-JP.md](docs/i18n/CONTRIBUTING.ja-JP.md)
- [docs/i18n/CONTRIBUTING.ko.md](docs/i18n/CONTRIBUTING.ko.md)
- [docs/i18n/CONTRIBUTING.pt-BR.md](docs/i18n/CONTRIBUTING.pt-BR.md)
- [docs/i18n/CONTRIBUTING.th.md](docs/i18n/CONTRIBUTING.th.md)
- [docs/i18n/CONTRIBUTING.zh-CN.md](docs/i18n/CONTRIBUTING.zh-CN.md)
- [docs/i18n/QUICKSTART.fr.md](docs/i18n/QUICKSTART.fr.md)
- [docs/plans/plugins-implementation.md](docs/plans/plugins-implementation.md)
- [docs/plugins-spec.md](docs/plugins-spec.md)
- [docs/plugins-spec.zh-CN.md](docs/plugins-spec.zh-CN.md)
- [docs/schemas/open-design.plugin.v1.json](docs/schemas/open-design.plugin.v1.json)
- [docs/whats-new.json](docs/whats-new.json)
- [docs/whats-new.md](docs/whats-new.md)
- [e2e/tests/scripts/whats-new-publish.test.ts](e2e/tests/scripts/whats-new-publish.test.ts)
- [packages/contracts/src/api/whats-new.ts](packages/contracts/src/api/whats-new.ts)
- [packages/contracts/src/plugins/manifest.ts](packages/contracts/src/plugins/manifest.ts)
- [packages/contracts/tests/plugins-manifest.test.ts](packages/contracts/tests/plugins-manifest.test.ts)
- [packages/plugin-runtime/src/adapters/agent-skill.ts](packages/plugin-runtime/src/adapters/agent-skill.ts)
- [scripts/check-whats-new-document.ts](scripts/check-whats-new-document.ts)
- [scripts/check-whats-new-publish-workflow.ts](scripts/check-whats-new-publish-workflow.ts)
- [tools/pack/docker-compose.yml](tools/pack/docker-compose.yml)
- [tools/pack/helm/open-design/Chart.yaml](tools/pack/helm/open-design/Chart.yaml)
- [tools/pack/helm/open-design/values.yaml](tools/pack/helm/open-design/values.yaml)

</details>



## Purpose and Scope

This page documents the contribution workflows, localized documentation layout (`docs/i18n/`), release changelog structure (`CHANGELOG.md`, `docs/whats-new.json`), contributor tracking metadata (`data/contributors.json`, `data/events.jsonl`), and the architectural roadmap for Open Design (OD). It bridges external design philosophies with core repository implementation paths.

Sources: `[CONTRIBUTING.md:1-41]`, `[data/contributors.json:1-52]`, `[CHANGELOG.md:1-15]`

---

## 1. Contribution Guide & Subsystems

Open Design is organized around file-based configuration contracts (skills, design systems, and prompt fragments) rather than monolithic framework code. Contributors can add distinct capabilities without touching core application logic.

### Contributor Entry Points

| Contribution Type | Target Directory | Core File Structure |
| :--- | :--- | :--- |
| **Design Template** | `design-templates/` | `SKILL.md` + rendering assets |
| **Functional Skill** | `skills/` | `SKILL.md` + optional resources |
| **Design System** | `design-systems/` | `manifest.json`, `DESIGN.md`, `tokens.css` |
| **Agent Adapter** | `apps/daemon/src/runtimes/defs/` | Definition module + registry entry |
| **Documentation & i18n** | `docs/i18n/` | Localized Markdown files |

Local development requires Node `~24` and pnpm `10.33.x` `[CONTRIBUTING.md:40-40]()`. The foreground daemon and web loop are initiated via `pnpm tools-dev run web` `[CONTRIBUTING.md:35-35]()`.

Title: "Contribution Routing to Repository Entities"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_CONTRIB["Community_Contribution_Guide"]
        NL_I18N["Localized_Documentation"]
        NL_CHANGELOG["Keep_A_Changelog_Release_Notes"]
    end

    subgraph "Code_Entity_Space"
        CONTRIBUTING_MD["CONTRIBUTING.md"]
        I18N_DIR["docs/i18n/"]
        CHANGELOG_MD["CHANGELOG.md"]
        CONTRIBUTORS_JSON["data/contributors.json"]
        EVENTS_JSONL["data/events.jsonl"]
    end

    NL_CONTRIB -- "Defines" --> CONTRIBUTING_MD
    NL_I18N -- "Structures" --> I18N_DIR
    NL_CHANGELOG -- "Records" --> CHANGELOG_MD
    CONTRIBUTING_MD -. "Updates" .-> CONTRIBUTORS_JSON
    CONTRIBUTORS_JSON -- "Appends" --> EVENTS_JSONL
```
Sources: `[CONTRIBUTING.md:1-41]`, `[data/contributors.json:1-52]`, `[data/events.jsonl:1-4]`

---

## 2. Localization Subsystem (`docs/i18n/`)

The repository supports multi-language documentation under `docs/i18n/` (including French, Simplified Chinese, Traditional Chinese, Russian, Spanish, and Japanese) alongside localized entry points like `docs/i18n/README.zh-CN.md` `[docs/i18n/README.zh-CN.md:28-28]`, `docs/i18n/README.fr.md` `[docs/i18n/README.fr.md:28-28]`, and `docs/i18n/README.ru.md` `[docs/i18n/README.ru.md:28-28]`.

- **Base-and-Override Inheritance**: Localized README files mirror the structural hierarchy of root documentation while adapting regional links and metadata badges.
- **Plugin Content Localization**: Marketplace cards and skill descriptions use dictionary files synchronized with web translation schemas (`apps/web/src/i18n/`).

Sources: `[docs/i18n/README.zh-CN.md:1-30]`, `[docs/i18n/README.fr.md:1-30]`, `[docs/i18n/README.ru.md:1-30]`

---

## 3. Release Changelog Structure & Whats-New

Open Design adheres to [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and Semantic Versioning (`CHANGELOG.md`) `[CHANGELOG.md:5-6]`. 

- **Unreleased & Released Blocks**: Features, fixes, and architectural changes are logged under version headers with corresponding pull request citations (e.g., `#6271`, `#2355`) `[CHANGELOG.md:10-49]`.
- **Automated Publishing Pipeline**: Release coordination scripts (`.github/workflows/whats-new-publish.yml`, `scripts/check-whats-new-document.ts`, and `docs/whats-new.json`) parse changelog milestones to generate release notes and in-app what's-new cards. The daemon exposes this payload via `GET /api/whats-new` and the `od whats-new` CLI command `[docs/whats-new.md:29-30]`. Document validation guards are enforced through `scripts/check-whats-new-document.ts` and tested via `e2e/tests/scripts/whats-new-publish.test.ts`.

Sources: `[CHANGELOG.md:1-49]`, `[docs/whats-new.md:1-110]`, `[e2e/tests/scripts/whats-new-publish.test.ts:1-65]`

---

## 4. Contributor Tracking System (`data/contributors.json` & `data/events.jsonl`)

Contributor metrics, point allocations, and milestone tiers are programmatically tracked and recorded within the repository state files.

### Contributor Tracking Files
- `data/contributors.json`: Maintains aggregate points, tier designations (`signal`, `spark`), merge counts, and historical progression timestamps for active contributors `[data/contributors.json:1-52]`.
- `data/events.jsonl`: Append-only event stream logging pull request merges, point deltas, and tier promotions (`{"ts":"2026-06-03T10:40:25.646Z","type":"pr_merged","user":"zoeforfun","pr":3564,"delta":30,"promoted":"signal"}`) `[data/events.jsonl:1-4]`.

Sources: `[data/contributors.json:1-52]`, `[data/events.jsonl:1-4]`

---

## 5. Roadmap & Architecture Milestones

Open Design integrates patterns, architectures, and prompt fragments from several key open-source projects in the agentic design ecosystem.

Title: "Architectural Mapping to Code Entities"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_MULTICA["multica-ai/multica"]
        NL_OPENCFG["OpenCoworkAI/open-codesign"]
        NL_PLUGINSPEC["OpenDesign_Plugin_Spec"]
    end

    subgraph "Code_Entity_Space"
        DAEMON_CLI["apps/daemon/src/cli.ts"]
        PLUGIN_RUNTIME["packages/plugin-runtime/"]
        MANIFEST_SCHEMA["packages/contracts/src/plugins/manifest.ts"]
        PLUGINS_IMPLEMENTATION["docs/plans/plugins-implementation.md"]
    end

    NL_MULTICA -- "Daemon_Architecture" --> DAEMON_CLI
    NL_OPENCFG -- "Streaming_Loop" --> PLUGIN_RUNTIME
    NL_PLUGINSPEC -- "Specification" --> MANIFEST_SCHEMA
    MANIFEST_SCHEMA -. "Tracked_In" .-> PLUGINS_IMPLEMENTATION
```
Sources: `[docs/plugins-spec.md:7-10]`, `[docs/plans/plugins-implementation.md:32-63]`

### Phased Development Roadmap

- **Phase 1: MVP & Core Infrastructure (v0.1.0 - v0.8.0)**
  - Establishment of the local daemon server architecture and agent adapter patterns.
  - Core persistence via SQLite (`apps/daemon/src/db.ts`) and stream parsing (`apps/daemon/src/claude-stream.ts`).
- **Phase 2: Plugin System & Automation (v0.9.0 - v0.12.0)**
  - Transition from static skills to dynamic plugins (`packages/plugin-runtime/`, `open-design.json`).
  - Capability-based security gating (`apps/daemon/src/plugins/trust.ts`) `[docs/plugins-implementation.md:50-57]`.
  - Schedulable design tasks (`apps/daemon/src/routines.ts`) and zero-config AMR onboarding `[CHANGELOG.md:18-18]`.
- **Phase 3: Ecosystem Polish & Enterprise Handoff (v0.13.0+)**
  - Session persistence across interruptions for multi-agent runtimes.
  - Headless server deployment via Docker containers and Compose specifications (`deploy/Dockerfile`, `tools/pack/docker-compose.yml`).
  - Pre-apply manifest diagnostics (`od plugin doctor` in `apps/daemon/src/plugins/doctor.ts`) `[docs/plugins-implementation.md:50-57]`.

### Roadmap Feature Matrix

| Feature | Implementation State | Primary Code Entity |
| :--- | :--- | :--- |
| **Plugin Manifest (v1)** | Stable | `packages/contracts/src/plugins/manifest.ts` |
| **Capability Gating** | Active | `apps/daemon/src/plugins/trust.ts` |
| **Plugin Diagnostics** | Active | `apps/daemon/src/plugins/doctor.ts` |
| **Docker Deployment** | Production | `deploy/Dockerfile` |
| **AMR (Vela) Integration** | Production | `CHANGELOG.md` |
| **Atomic Pipelines** | Active | `docs/plugins-spec.md` |

Sources: `[docs/plans/plugins-implementation.md:32-63]`, `[CHANGELOG.md:18-49]`

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/package.json](apps/daemon/package.json)
- [apps/daemon/src/db.ts](apps/daemon/src/db.ts)
- [apps/daemon/src/routes/runs.ts](apps/daemon/src/routes/runs.ts)
- [apps/daemon/src/run-failure-classification.ts](apps/daemon/src/run-failure-classification.ts)
- [apps/daemon/src/runtimes/chat-run-messages.ts](apps/daemon/src/runtimes/chat-run-messages.ts)
- [apps/daemon/src/runtimes/chat-run-records.ts](apps/daemon/src/runtimes/chat-run-records.ts)
- [apps/daemon/src/runtimes/claude-stream.ts](apps/daemon/src/runtimes/claude-stream.ts)
- [apps/daemon/src/runtimes/run-terminal-reconciliation.ts](apps/daemon/src/runtimes/run-terminal-reconciliation.ts)
- [apps/daemon/src/runtimes/runs.ts](apps/daemon/src/runtimes/runs.ts)
- [apps/daemon/src/server.ts](apps/daemon/src/server.ts)
- [apps/daemon/src/services/run-analytics-lifecycle.ts](apps/daemon/src/services/run-analytics-lifecycle.ts)
- [apps/daemon/tests/codex-model-capability-preflight.test.ts](apps/daemon/tests/codex-model-capability-preflight.test.ts)
- [apps/daemon/tests/codex-session-resume.test.ts](apps/daemon/tests/codex-session-resume.test.ts)
- [apps/daemon/tests/headless-runs.test.ts](apps/daemon/tests/headless-runs.test.ts)
- [apps/daemon/tests/media/models.test.ts](apps/daemon/tests/media/models.test.ts)
- [apps/daemon/tests/opencode-session-resume.test.ts](apps/daemon/tests/opencode-session-resume.test.ts)
- [apps/daemon/tests/run-failure-classification.test.ts](apps/daemon/tests/run-failure-classification.test.ts)
- [apps/daemon/tests/run-resume-on-failure.test.ts](apps/daemon/tests/run-resume-on-failure.test.ts)
- [apps/daemon/tests/run-retry-runtime.test.ts](apps/daemon/tests/run-retry-runtime.test.ts)
- [apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts](apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts)
- [apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts](apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts)
- [apps/daemon/tests/runtimes/runs.test.ts](apps/daemon/tests/runtimes/runs.test.ts)
- [apps/daemon/tests/services/run-analytics-lifecycle.test.ts](apps/daemon/tests/services/run-analytics-lifecycle.test.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/App.tsx](apps/web/src/App.tsx)
- [apps/web/src/components/EntryView.tsx](apps/web/src/components/EntryView.tsx)
- [apps/web/src/components/NewProjectPanel.tsx](apps/web/src/components/NewProjectPanel.tsx)
- [apps/web/src/components/ProjectCreationPendingView.module.css](apps/web/src/components/ProjectCreationPendingView.module.css)
- [apps/web/src/media/models.ts](apps/web/src/media/models.ts)
- [apps/web/src/runtime/amr-auth-retry-continuation.ts](apps/web/src/runtime/amr-auth-retry-continuation.ts)
- [apps/web/src/state/projects.ts](apps/web/src/state/projects.ts)
- [apps/web/tests/components/App.project-create-race.test.tsx](apps/web/tests/components/App.project-create-race.test.tsx)
- [apps/web/tests/components/NewProjectPanel.media.test.tsx](apps/web/tests/components/NewProjectPanel.media.test.tsx)
- [apps/web/tests/components/NewProjectPanel.test.tsx](apps/web/tests/components/NewProjectPanel.test.tsx)
- [apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx](apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx)
- [apps/web/tests/runtime/amr-auth-retry-continuation.test.ts](apps/web/tests/runtime/amr-auth-retry-continuation.test.ts)
- [apps/web/tests/state/projects.test.ts](apps/web/tests/state/projects.test.ts)
- [e2e/package.json](e2e/package.json)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/contracts/src/analytics/events/result-events.ts](packages/contracts/src/analytics/events/result-events.ts)
- [packages/contracts/src/analytics/events/shared-enums.ts](packages/contracts/src/analytics/events/shared-enums.ts)
- [packages/contracts/src/api/chat.ts](packages/contracts/src/api/chat.ts)
- [packages/contracts/src/api/projects.ts](packages/contracts/src/api/projects.ts)
- [packages/contracts/src/sse/chat.ts](packages/contracts/src/sse/chat.ts)
- [packages/contracts/tests/analytics-run-finished-contract.test.ts](packages/contracts/tests/analytics-run-finished-contract.test.ts)
- [packages/contracts/tests/mcp-run-contract.test.ts](packages/contracts/tests/mcp-run-contract.test.ts)
- [packages/platform/package.json](packages/platform/package.json)
- [packages/sidecar-proto/package.json](packages/sidecar-proto/package.json)
- [packages/sidecar/package.json](packages/sidecar/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tools/dev/package.json](tools/dev/package.json)
- [tools/pack/package.json](tools/pack/package.json)

</details>



Open Design (OD) is a local-first design product powered by a Node.js daemon and a modular web frontend [package.json:2-11](). It detects installed code-agent CLIs, runs design skills and design systems, and streams generated artifacts into a sandboxed live preview. This page provides a high-level overview of deployment topologies, component architecture, generation flow, and the security model.

For deep technical dives into specific subsystems, refer to the child pages linked throughout and at the bottom of this document.

---

## 1. Deployment Topologies

The system supports three distinct deployment models to balance user-machine autonomy with cloud collaboration. All models share the same React frontend codebase.

### Topology A: Fully Local (Default)
The primary execution environment where both the frontend and the daemon run on the host machine.
*   **Frontend:** React Single Page Application served locally [apps/web/package.json:24-25]().
*   **Daemon:** Node.js Express server listening on `localhost:7456` [apps/daemon/src/server.ts:12-12]().
*   **Agent Execution:** The daemon spawns CLI agents (e.g., `claude`, `codex`, `opencode`) as local child processes via `spawn` [apps/daemon/src/server.ts:15-15]().
*   **Storage:** Direct filesystem access within the `.od/` runtime directory and SQLite database [apps/daemon/src/daemon-paths.ts:84-86]().

### Topology B: Vercel + Local Daemon
A hybrid model combining a hosted web UI with a locally running daemon for filesystem and CLI access.
*   **Frontend:** Deployed to a remote host (e.g., Vercel).
*   **Daemon:** Local machine, exposed securely via tunnel.
*   **Connectivity:** The browser client communicates with the local daemon via a configured daemon URL resolved through `resolveDaemonUrl` [apps/daemon/src/cli.ts:18-18]().

### Topology C: Vercel Direct (BYOK)
A lightweight browser-only mode for quick evaluations without a local daemon or CLI tools.
*   **Frontend:** Cloud-deployed React application.
*   **Agent Execution:** Direct API calls from the browser client using user-provided model keys [apps/web/src/App.tsx:106-110]().
*   **Storage:** Browser storage (`localStorage` / IndexedDB). Local filesystem interactions are disabled.

Sources: [apps/daemon/src/server.ts:12-15](), [apps/daemon/src/cli.ts:18-18](), [apps/daemon/src/daemon-paths.ts:84-86](), [apps/web/src/App.tsx:106-110](), [apps/web/package.json:24-25]()

---

## 2. Component Diagram

The following diagrams bridge natural language concepts to concrete code entities across the monorepo, mapping logical subsystems to their implementing files and functions.

### Logical System Component Map
```mermaid
graph TD
    subgraph "Frontend [apps/web/src/]"
        A["App.tsx"] --> B["ProjectView.tsx"]
        B --> C["ChatPane.tsx"]
        B --> D["FileWorkspace.tsx"]
        C --> CP["ChatComposer.tsx"]
    end

    subgraph "Daemon [apps/daemon/src/]"
        F["server.ts"] --> G["db.ts"]
        F --> H["agents.ts"]
        F --> I["plugins/index.ts"]
        F --> J["live-artifacts/"]
        F --> K["mcp.ts"]
    end

    subgraph "External"
        L["CLI Agents"]
        M["Filesystem .od/"]
    end

    F <== "HTTP/SSE" ==> B
    H -- "spawn()" --> L
    F -- "fs.writeFile" --> M
```
Sources: [apps/daemon/src/server.ts:12-71](), [apps/daemon/src/plugins/index.ts:1-112](), [apps/web/src/App.tsx:1-56]()

### Entity Mapping: Request to Execution Turn
```mermaid
sequenceDiagram
    participant UI as "App.tsx"
    participant Srv as "server.ts"
    participant Agt as "agents.ts"
    participant Lnt as "lint-artifact.ts"

    UI->>Srv: "POST /api/chat"
    Srv->>Agt: "detectAgents()"
    Agt->>Srv: "resolveAgentLaunch()"
    Srv->>Lnt: "lintArtifact()"
    Srv-->>UI: "ReadableStream (SSE)"
```
Sources: [apps/daemon/src/server.ts:12-71](), [apps/web/src/App.tsx:1-102]()

---

## 3. Data Flow: Generation Turn

A generation turn coordinates user prompts, prompt composition layers, agent subprocess execution, and live streaming updates:
1.  **Prompt Submission:** The user sends a prompt through `ChatComposer.tsx`, which hits `POST /api/chat` in `apps/daemon/src/server.ts` [apps/daemon/src/server.ts:12-71]().
2.  **Prompt Assembly:** The system stacks the active `DESIGN.md`, skill contexts, and prompt guidelines via `composeSystemPrompt` [apps/daemon/src/server.ts:63-71]().
3.  **Agent Execution:** The daemon delegates execution to the selected CLI runner via the agent adapter layer [apps/daemon/src/server.ts:15-15]().
4.  **Event Streaming:** Line-delimited outputs from the agent are parsed into structured SSE events and pushed to the client [apps/daemon/src/server.ts:143-158]().
5.  **Persistence:** State changes, run logs, and written files are recorded in SQLite (`db.ts`) and the `.od/` directory [apps/daemon/src/server.ts:168-174]().

For details, see [Prompt Composition Pipeline](#2.3) and [Persistence & Run Lifecycle](#2.4).

Sources: [apps/daemon/src/server.ts:12-174](), [apps/web/src/App.tsx:1-60]()

---

## 4. Security Model

Open Design maintains a strict security boundary to protect local developer resources:
*   **Local-First Boundary:** All project files and conversation histories remain contained within the user-controlled storage path managed by `resolveDataDir` [apps/daemon/src/daemon-paths.ts:85-85]().
*   **Privileged Daemon:** Filesystem writes and agent subprocess spawning are restricted exclusively to the local daemon [apps/daemon/src/server.ts:12-19]().
*   **Origin Validation & Tokens:** API routes enforce origin verification and token authorization headers to guard against unauthorized local cross-site calls [apps/daemon/src/server.ts:12-71]().
*   **MCP Isolation:** The Model Context Protocol (MCP) server exposes controlled read/write capabilities for external agents through authenticated request adapters [apps/daemon/src/cli.ts:6-6]().

Sources: [apps/daemon/src/server.ts:12-71](), [apps/daemon/src/cli.ts:6-6](), [apps/daemon/src/daemon-paths.ts:85-85]()

---

## 5. Subsystem Overview & Child Pages

The platform is organized into distinct functional subsystems. Consult the respective child pages for comprehensive documentation:

| Subsystem | Key Code Paths | Description |
| :--- | :--- | :--- |
| **Local Daemon** | `apps/daemon/src/server.ts`, `apps/daemon/src/cli.ts` | Express API, routing, sidecar integration, and origin validation [apps/daemon/src/server.ts:12-71](). |
| **Frontend Application** | `apps/web/src/App.tsx`, `apps/web/src/components/` | React SPA, component tree, and SSE provider bindings [apps/web/src/App.tsx:1-110](). |
| **Prompt Pipeline** | `apps/daemon/src/prompts/`, `packages/contracts/` | Layered prompt composition, question forms, and design frameworks [apps/daemon/src/server.ts:63-71](). |
| **Persistence & Lifecycle** | `apps/daemon/src/db.ts`, `.od/` layout | SQLite schema, conversation records, run logs, and retry policies [apps/daemon/tests/chat-route.test.ts:124-135](). |
| **Memory & Routines** | `apps/daemon/src/memory.ts`, `RoutinesSection` | Auto-memory extraction, automated scheduling, and task management [apps/daemon/tests/chat-route.test.ts:182-187](). |
| **Manual Edit Mode** | `apps/web/src/edit-mode/` | DOM path mapping, source patching, and multi-region code editing. |
| **Team Workspace** | `apps/daemon/src/collab/`, `MessageCenter` | Workspace scopes, multi-hop push sync, and project mirroring. |
| **AMR Cloud Runtime** | `apps/web/src/runtime/`, billing modules | Cloud session state, wallet balance gating, and model options. |

### Child Pages
*   **[Local Daemon](#2.1)** — Express API, routing, subcommands, and authentication.
*   **[Frontend Application](#2.2)** — React SPA bootstrap, routing, and component hierarchy.
*   **[Prompt Composition Pipeline](#2.3)** — System prompt layers, design frameworks, and strategy recipes.
*   **[Persistence & Run Lifecycle](#2.4)** — SQLite schema, run states, failure handling, and transcript export.
*   **[Memory, Routines & Automation](#2.5)** — Auto-memory storage, routines scheduler, and tasks system.
*   **[Manual Edit Mode](#2.6)** — DOM path annotation, source patching, and edit surfaces.
*   **[Team Workspace & Collaboration](#2.7)** — Workspace scopes, presence, billing, and sync.
*   **[AMR Cloud Runtime & Billing](#2.8)** — Cloud session states, wallet snapshots, and tier gating.

Sources: [apps/daemon/src/server.ts:12-71](), [apps/daemon/src/cli.ts:6-18](), [apps/web/src/App.tsx:1-110](), [apps/daemon/tests/chat-route.test.ts:124-187]()

---

# Page: Local Daemon

# Local Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [apps/AGENTS.md](apps/AGENTS.md)
- [apps/daemon/src/cli.ts](apps/daemon/src/cli.ts)
- [apps/daemon/src/collab/public-file-failure.ts](apps/daemon/src/collab/public-file-failure.ts)
- [apps/daemon/src/db.ts](apps/daemon/src/db.ts)
- [apps/daemon/src/deploy.ts](apps/daemon/src/deploy.ts)
- [apps/daemon/src/deploy/failure-detail.ts](apps/daemon/src/deploy/failure-detail.ts)
- [apps/daemon/src/design-systems/github-import.ts](apps/daemon/src/design-systems/github-import.ts)
- [apps/daemon/src/http/client-request-id.ts](apps/daemon/src/http/client-request-id.ts)
- [apps/daemon/src/import-export-routes.ts](apps/daemon/src/import-export-routes.ts)
- [apps/daemon/src/library-install.ts](apps/daemon/src/library-install.ts)
- [apps/daemon/src/mcp-install-info.ts](apps/daemon/src/mcp-install-info.ts)
- [apps/daemon/src/media/prompt-templates.ts](apps/daemon/src/media/prompt-templates.ts)
- [apps/daemon/src/origin-validation.ts](apps/daemon/src/origin-validation.ts)
- [apps/daemon/src/plugins/atoms/build-test.ts](apps/daemon/src/plugins/atoms/build-test.ts)
- [apps/daemon/src/plugins/atoms/patch-edit.ts](apps/daemon/src/plugins/atoms/patch-edit.ts)
- [apps/daemon/src/plugins/atoms/token-map.ts](apps/daemon/src/plugins/atoms/token-map.ts)
- [apps/daemon/src/plugins/events.ts](apps/daemon/src/plugins/events.ts)
- [apps/daemon/src/plugins/index.ts](apps/daemon/src/plugins/index.ts)
- [apps/daemon/src/plugins/skill-candidates.ts](apps/daemon/src/plugins/skill-candidates.ts)
- [apps/daemon/src/plugins/stats.ts](apps/daemon/src/plugins/stats.ts)
- [apps/daemon/src/plugins/until.ts](apps/daemon/src/plugins/until.ts)
- [apps/daemon/src/project-ignored-dirs.ts](apps/daemon/src/project-ignored-dirs.ts)
- [apps/daemon/src/project-watchers.ts](apps/daemon/src/project-watchers.ts)
- [apps/daemon/src/projects.ts](apps/daemon/src/projects.ts)
- [apps/daemon/src/route-context-contract.ts](apps/daemon/src/route-context-contract.ts)
- [apps/daemon/src/routes/collab-sync.ts](apps/daemon/src/routes/collab-sync.ts)
- [apps/daemon/src/routes/daemon.ts](apps/daemon/src/routes/daemon.ts)
- [apps/daemon/src/routes/deploy.ts](apps/daemon/src/routes/deploy.ts)
- [apps/daemon/src/routes/open-design-public-metadata.ts](apps/daemon/src/routes/open-design-public-metadata.ts)
- [apps/daemon/src/routes/project/comments.ts](apps/daemon/src/routes/project/comments.ts)
- [apps/daemon/src/routes/project/conversations.ts](apps/daemon/src/routes/project/conversations.ts)
- [apps/daemon/src/routes/runs.ts](apps/daemon/src/routes/runs.ts)
- [apps/daemon/src/routes/static-resource.ts](apps/daemon/src/routes/static-resource.ts)
- [apps/daemon/src/run-failure-classification.ts](apps/daemon/src/run-failure-classification.ts)
- [apps/daemon/src/runtimes/amr-model-probe.ts](apps/daemon/src/runtimes/amr-model-probe.ts)
- [apps/daemon/src/runtimes/chat-run-messages.ts](apps/daemon/src/runtimes/chat-run-messages.ts)
- [apps/daemon/src/runtimes/chat-run-records.ts](apps/daemon/src/runtimes/chat-run-records.ts)
- [apps/daemon/src/runtimes/claude-stream.ts](apps/daemon/src/runtimes/claude-stream.ts)
- [apps/daemon/src/runtimes/run-terminal-reconciliation.ts](apps/daemon/src/runtimes/run-terminal-reconciliation.ts)
- [apps/daemon/src/runtimes/runs.ts](apps/daemon/src/runtimes/runs.ts)
- [apps/daemon/src/sandbox-mode.ts](apps/daemon/src/sandbox-mode.ts)
- [apps/daemon/src/server-context.ts](apps/daemon/src/server-context.ts)
- [apps/daemon/src/server.ts](apps/daemon/src/server.ts)
- [apps/daemon/src/services/run-analytics-lifecycle.ts](apps/daemon/src/services/run-analytics-lifecycle.ts)
- [apps/daemon/src/strategies/task-store.ts](apps/daemon/src/strategies/task-store.ts)
- [apps/daemon/src/workspace-contract.ts](apps/daemon/src/workspace-contract.ts)
- [apps/daemon/tests/cli-startup.test.ts](apps/daemon/tests/cli-startup.test.ts)
- [apps/daemon/tests/codex-model-capability-preflight.test.ts](apps/daemon/tests/codex-model-capability-preflight.test.ts)
- [apps/daemon/tests/codex-session-resume.test.ts](apps/daemon/tests/codex-session-resume.test.ts)
- [apps/daemon/tests/collab-sync-routes.test.ts](apps/daemon/tests/collab-sync-routes.test.ts)
- [apps/daemon/tests/deploy-failure-detail.test.ts](apps/daemon/tests/deploy-failure-detail.test.ts)
- [apps/daemon/tests/deploy-routes.test.ts](apps/daemon/tests/deploy-routes.test.ts)
- [apps/daemon/tests/deploy.test.ts](apps/daemon/tests/deploy.test.ts)
- [apps/daemon/tests/export-tool-token-authority.test.ts](apps/daemon/tests/export-tool-token-authority.test.ts)
- [apps/daemon/tests/folder-import-projects.test.ts](apps/daemon/tests/folder-import-projects.test.ts)
- [apps/daemon/tests/folder-import-route.test.ts](apps/daemon/tests/folder-import-route.test.ts)
- [apps/daemon/tests/headless-runs.test.ts](apps/daemon/tests/headless-runs.test.ts)
- [apps/daemon/tests/library-install.test.ts](apps/daemon/tests/library-install.test.ts)
- [apps/daemon/tests/mcp-extract-refs.test.ts](apps/daemon/tests/mcp-extract-refs.test.ts)
- [apps/daemon/tests/mcp-get-artifact.test.ts](apps/daemon/tests/mcp-get-artifact.test.ts)
- [apps/daemon/tests/mcp-get-file.test.ts](apps/daemon/tests/mcp-get-file.test.ts)
- [apps/daemon/tests/mcp-install-info.test.ts](apps/daemon/tests/mcp-install-info.test.ts)
- [apps/daemon/tests/mcp-resolve-project.test.ts](apps/daemon/tests/mcp-resolve-project.test.ts)
- [apps/daemon/tests/media-generate-structured-error.test.ts](apps/daemon/tests/media-generate-structured-error.test.ts)
- [apps/daemon/tests/opencode-session-resume.test.ts](apps/daemon/tests/opencode-session-resume.test.ts)
- [apps/daemon/tests/origin-validation.test.ts](apps/daemon/tests/origin-validation.test.ts)
- [apps/daemon/tests/plugins-build-test.test.ts](apps/daemon/tests/plugins-build-test.test.ts)
- [apps/daemon/tests/plugins-events-buffer.test.ts](apps/daemon/tests/plugins-events-buffer.test.ts)
- [apps/daemon/tests/plugins-events-purge.test.ts](apps/daemon/tests/plugins-events-purge.test.ts)
- [apps/daemon/tests/plugins-events-stats.test.ts](apps/daemon/tests/plugins-events-stats.test.ts)
- [apps/daemon/tests/plugins-patch-edit-atomic.test.ts](apps/daemon/tests/plugins-patch-edit-atomic.test.ts)
- [apps/daemon/tests/plugins-patch-edit.test.ts](apps/daemon/tests/plugins-patch-edit.test.ts)
- [apps/daemon/tests/plugins-stats.test.ts](apps/daemon/tests/plugins-stats.test.ts)
- [apps/daemon/tests/plugins-token-map.test.ts](apps/daemon/tests/plugins-token-map.test.ts)
- [apps/daemon/tests/project-classifiers.test.ts](apps/daemon/tests/project-classifiers.test.ts)
- [apps/daemon/tests/project-consumer-cli-workspace-scope.test.ts](apps/daemon/tests/project-consumer-cli-workspace-scope.test.ts)
- [apps/daemon/tests/project-preview-containment.test.ts](apps/daemon/tests/project-preview-containment.test.ts)
- [apps/daemon/tests/project-watchers.test.ts](apps/daemon/tests/project-watchers.test.ts)
- [apps/daemon/tests/prompt-templates.test.ts](apps/daemon/tests/prompt-templates.test.ts)
- [apps/daemon/tests/public-file-failure.test.ts](apps/daemon/tests/public-file-failure.test.ts)
- [apps/daemon/tests/public-file-publication-restart.test.ts](apps/daemon/tests/public-file-publication-restart.test.ts)
- [apps/daemon/tests/routes/conversation-fork-artifacts.test.ts](apps/daemon/tests/routes/conversation-fork-artifacts.test.ts)
- [apps/daemon/tests/routes/conversation-strategy-verdict-history.test.ts](apps/daemon/tests/routes/conversation-strategy-verdict-history.test.ts)
- [apps/daemon/tests/routes/projects.test.ts](apps/daemon/tests/routes/projects.test.ts)
- [apps/daemon/tests/run-failure-classification.test.ts](apps/daemon/tests/run-failure-classification.test.ts)
- [apps/daemon/tests/run-resume-on-failure.test.ts](apps/daemon/tests/run-resume-on-failure.test.ts)
- [apps/daemon/tests/run-retry-runtime.test.ts](apps/daemon/tests/run-retry-runtime.test.ts)
- [apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts](apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts)
- [apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts](apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts)
- [apps/daemon/tests/runtimes/runs.test.ts](apps/daemon/tests/runtimes/runs.test.ts)
- [apps/daemon/tests/server-bootstrap-regression.test.ts](apps/daemon/tests/server-bootstrap-regression.test.ts)
- [apps/daemon/tests/server-cors.test.ts](apps/daemon/tests/server-cors.test.ts)
- [apps/daemon/tests/services/run-analytics-lifecycle.test.ts](apps/daemon/tests/services/run-analytics-lifecycle.test.ts)
- [apps/daemon/tests/skill-plugin-candidates.test.ts](apps/daemon/tests/skill-plugin-candidates.test.ts)
- [apps/daemon/tests/static-resource-routes.test.ts](apps/daemon/tests/static-resource-routes.test.ts)
- [apps/daemon/tests/team-projects-display-cache.test.ts](apps/daemon/tests/team-projects-display-cache.test.ts)
- [apps/daemon/tests/telemetry-message-finalization.test.ts](apps/daemon/tests/telemetry-message-finalization.test.ts)
- [apps/web/src/analytics/failure-detail.ts](apps/web/src/analytics/failure-detail.ts)
- [apps/web/src/components/DesignSystemsSection.tsx](apps/web/src/components/DesignSystemsSection.tsx)
- [apps/web/src/components/project-readonly-claim.ts](apps/web/src/components/project-readonly-claim.ts)
- [apps/web/tests/components/ProjectView.questionFormKey.test.ts](apps/web/tests/components/ProjectView.questionFormKey.test.ts)
- [apps/web/tests/components/project-readonly-claim.test.ts](apps/web/tests/components/project-readonly-claim.test.ts)
- [docs/testing/home-entry-coverage-summary.zh-CN.md](docs/testing/home-entry-coverage-summary.zh-CN.md)
- [docs/testing/html-preview-coverage-summary.zh-CN.md](docs/testing/html-preview-coverage-summary.zh-CN.md)
- [packages/contracts/src/analytics/events/result-events.ts](packages/contracts/src/analytics/events/result-events.ts)
- [packages/contracts/src/analytics/events/shared-enums.ts](packages/contracts/src/analytics/events/shared-enums.ts)
- [packages/contracts/src/api/chat.ts](packages/contracts/src/api/chat.ts)
- [packages/contracts/src/api/files.ts](packages/contracts/src/api/files.ts)
- [packages/contracts/src/api/workspaces.ts](packages/contracts/src/api/workspaces.ts)
- [packages/contracts/src/errors.ts](packages/contracts/src/errors.ts)
- [packages/contracts/src/sse/chat.ts](packages/contracts/src/sse/chat.ts)
- [packages/contracts/tests/analytics-run-finished-contract.test.ts](packages/contracts/tests/analytics-run-finished-contract.test.ts)
- [packages/contracts/tests/mcp-run-contract.test.ts](packages/contracts/tests/mcp-run-contract.test.ts)
- [specs/current/maintainability-roadmap.md](specs/current/maintainability-roadmap.md)

</details>



The **Local Daemon** is a Node.js-based background service located in `apps/daemon/` that serves as the central orchestration layer for Open Design. It manages the lifecycle of projects, handles persistence via SQLite, resolves design systems and skills, and provides a secure Express API for the frontend and CLI tools.

### Core Responsibilities
*   **Subcommand Dispatch**: Routing user invocations through `cli.ts` for daemon startup, media generation, MCP execution, and utility subcommands [apps/daemon/src/cli.ts:43-54]().
*   **API & Route Management**: Exposing Express HTTP and Server-Sent Events (SSE) endpoints in `server.ts` and modular route handlers [apps/daemon/src/server.ts:13-103]().
*   **Project & Artifact Isolation**: Managing filesystem storage, path traversal protection, and sandbox boundaries in `projects.ts` [apps/daemon/src/projects.ts:7-138]().
*   **Origin Validation & Security**: Enforcing browser origin policies, loopback constraints, and token authentication [apps/daemon/src/server.ts:104](), [apps/daemon/tests/origin-validation.test.ts:54-84]().
*   **Sidecar Orchestration**: Bridging desktop IPC capabilities, rendering pipelines, and status monitoring via `src/sidecar/server.ts` [apps/daemon/src/server.ts:10-12]().

---

## CLI Subcommand Dispatch (`cli.ts`)

The `od` executable acts as a dual-purpose CLI: it either launches the local background daemon or executes thin client commands that communicate with a running daemon instance over HTTP [apps/daemon/src/cli.ts:43-54](). 

Subcommand routing is keyword-based, evaluating the first positional argument. To prevent downstream errors from LLM-hallucinated flags, handlers define strict string and boolean flag sets (e.g., `MEDIA_GENERATE_STRING_FLAGS`, `MCP_INSTALL_STRING_FLAGS`) before processing options [apps/daemon/src/cli.ts:65-129]().

### Diagram: CLI Subcommand Routing to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCLIInvocation["User CLI Invocation"] -->| "od daemon" | StartDaemon["Start Daemon"]
        UserCLIInvocation -->| "od media generate" | MediaDispatcher["Media Dispatcher"]
        UserCLIInvocation -->| "od mcp install" | MCPInstaller["MCP Installer"]
    end

    subgraph "Code Entity Space (cli.ts)"
        StartDaemon --> runDaemonCliStartup["runDaemonCliStartup()"]
        MediaDispatcher --> MEDIAGENERATESTRINGFLAGS["MEDIA_GENERATE_STRING_FLAGS"]
        MCPInstaller --> MCPINSTALLSTRINGFLAGS["MCP_INSTALL_STRING_FLAGS"]
    end

    subgraph "Target Execution"
        runDaemonCliStartup --> startDaemonRuntime["startDaemonRuntime()"]
        MEDIAGENERATESTRINGFLAGS --> DaemonHTTPPOST["Daemon HTTP POST"]
        MCPINSTALLSTRINGFLAGS --> applyJsonInstall["applyJsonInstall()"]
    end
```
**Sources:** [apps/daemon/src/cli.ts:5-130](), [apps/daemon/src/cli.ts:43-54](), [apps/daemon/src/cli.ts:65-129]().

---

## Server Architecture & Express Routing (`server.ts`)

The daemon initializes an Express application inside `server.ts` [apps/daemon/src/server.ts:13](). It integrates `multer` for multipart form uploads [apps/daemon/src/server.ts:14](), `JSZip` for archive handling [apps/daemon/src/server.ts:15](), and establishes request handling for projects, conversations, runs, static resources, and imports [apps/daemon/src/import-export-routes.ts:57-111]().

Key middleware layers intercept requests to enforce security boundaries, attach project context, and route static assets [apps/daemon/src/server.ts:104]().

### Diagram: Daemon Request Processing to Code Entity Mapping
```mermaid
graph TD
    subgraph "Incoming HTTP Request"
        HTTPClientRequest["HTTP Client Request"] --> ExpressApp["Express App"]
    end

    subgraph "Daemon Middleware & Routing (server.ts)"
        ExpressApp --> createOriginMiddleware["createOriginMiddleware()"]
        createOriginMiddleware --> |"Validated"| RouteDispatcher["Route Dispatcher"]
        RouteDispatcher --> |"POST /api/import/folder"| registerImportRoutes["registerImportRoutes()"]
        RouteDispatcher --> |"GET /api/projects/:id/raw"| ProjectsFileServer["Projects File Server"]
        RouteDispatcher --> |"POST /api/runs"| ChatRunLifecycle["Chat Run Lifecycle"]
    end

    subgraph "Filesystem & State"
        ProjectsFileServer --> projects_ts["projects.ts"]
        ChatRunLifecycle --> db_ts["db.ts"]
    end
```
**Sources:** [apps/daemon/src/server.ts:13-103](), [apps/daemon/src/import-export-routes.ts:57-111](), [apps/daemon/src/projects.ts:149-164]().

---

## Origin Validation & API Token Auth

To protect local developer machines from cross-site request forgery (CSRF) via rogue browser tabs, the daemon enforces strict origin validation middleware [apps/daemon/tests/origin-validation.test.ts:54-84]().

*   **Same-Origin & Loopback**: Requests must originate from authorized local ports (`127.0.0.1` or `localhost`) or match explicitly configured allowed origins [apps/daemon/tests/origin-validation.test.ts:77-81]().
*   **Zero-Config Clipper Library Bypass**: Specific read-only routes and browser extension requests (such as the web clipper probe) bypass origin checks when matching safe query patterns [apps/daemon/tests/origin-validation.test.ts:60-63]().
*   **Null Origin Handling**: `Origin: null` headers are blocked for state-changing methods but permitted for specific sandboxed preview subresources (e.g., raw HTML previews and sprite sheets) [apps/daemon/tests/origin-validation.test.ts:67-72]().

**Sources:** [apps/daemon/src/origin-validation.ts:1-20](), [apps/daemon/tests/origin-validation.test.ts:54-84]().

---

## Projects & Artifacts Management (`projects.ts`)

The `projects.ts` module acts as the single source of truth for on-disk project files located under `.od/projects/<projectId>/` [apps/daemon/src/projects.ts:2-6]().

*   **Path Traversal Prevention**: All file operations validate target paths against the root project directory [apps/daemon/src/projects.ts:7-8]().
*   **Imported Folders**: For external folder imports (`metadata.baseDir`), hidden segments (such as `.ssh`, `.aws`, or `.gnupg`) are strictly rejected to prevent unauthorized credential reading [apps/daemon/src/projects.ts:100-106]().
*   **Sandbox Enforcement**: When sandbox mode is active, imported external roots must conform to allowed environment path lists, throwing `SandboxImportedProjectError` otherwise [apps/daemon/src/projects.ts:108-117]().

**Sources:** [apps/daemon/src/projects.ts:1-138](), [apps/daemon/src/import-export-routes.ts:65-85]().

---

## Deployment Module (`deploy.ts`)

The deployment subsystem handles publishing built project artifacts to external hosting providers such as Vercel and Cloudflare Pages [apps/daemon/src/deploy.ts:10-12]().

*   **Credential Storage**: Secrets are stored locally in state directories (`vercel.json` and `cloudflare-pages.json`), masking sensitive tokens when returning public configurations [apps/daemon/tests/deploy.test.ts:60-117]().
*   **Preflight & Asset Chunking**: The deployment planner validates file sizes against preflight limits (`DEPLOY_PREFLIGHT_LARGE_HTML_BYTES`), chunks assets, and prepares upload manifests for Cloudflare Pages and Vercel APIs [apps/daemon/src/deploy.ts:18-58]().

**Sources:** [apps/daemon/src/deploy.ts:1-150](), [apps/daemon/tests/deploy.test.ts:59-194]().

---

## Daemon Sidecar Server (`src/sidecar/server.ts`)

When running inside the desktop application container, the daemon exposes a sidecar IPC server (`src/sidecar/server.ts`) that bridges native desktop capabilities [apps/daemon/src/server.ts:10-12]().

*   **Desktop Export Bridges**: Provides handlers for PDF exports (`desktopPdfExporter`), HyperFrames video rendering (`desktopFrameRenderer`), and slide rendering (`desktopSlideRenderer`) by forwarding requests over desktop IPC [apps/daemon/src/server.ts:4-12]().
*   **Desktop Auth Gate**: Manages secure import token generation (`mintImportTokenForCli`) and tracks desktop authentication registration states.

**Sources:** [apps/daemon/src/server.ts:10-12](), [apps/daemon/src/server.ts:4-12]().

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/connectors/catalog.ts](apps/daemon/src/connectors/catalog.ts)
- [apps/daemon/src/connectors/composio.ts](apps/daemon/src/connectors/composio.ts)
- [apps/daemon/src/connectors/routes.ts](apps/daemon/src/connectors/routes.ts)
- [apps/daemon/src/connectors/service.ts](apps/daemon/src/connectors/service.ts)
- [apps/daemon/src/tools/connectors.ts](apps/daemon/src/tools/connectors.ts)
- [apps/daemon/tests/composio-config.test.ts](apps/daemon/tests/composio-config.test.ts)
- [apps/daemon/tests/connectors-routes.test.ts](apps/daemon/tests/connectors-routes.test.ts)
- [apps/daemon/tests/connectors-service.test.ts](apps/daemon/tests/connectors-service.test.ts)
- [apps/daemon/tests/first-visible-output-mark.test.ts](apps/daemon/tests/first-visible-output-mark.test.ts)
- [apps/daemon/tests/media/models.test.ts](apps/daemon/tests/media/models.test.ts)
- [apps/daemon/tests/od-next-automatic-simple-server.test.ts](apps/daemon/tests/od-next-automatic-simple-server.test.ts)
- [apps/web/src/App.tsx](apps/web/src/App.tsx)
- [apps/web/src/components/ConnectorsBrowser.tsx](apps/web/src/components/ConnectorsBrowser.tsx)
- [apps/web/src/components/EntryView.tsx](apps/web/src/components/EntryView.tsx)
- [apps/web/src/components/MemorySection.tsx](apps/web/src/components/MemorySection.tsx)
- [apps/web/src/components/NewProjectPanel.tsx](apps/web/src/components/NewProjectPanel.tsx)
- [apps/web/src/components/ProjectCreationPendingView.module.css](apps/web/src/components/ProjectCreationPendingView.module.css)
- [apps/web/src/media/models.ts](apps/web/src/media/models.ts)
- [apps/web/src/providers/daemon.ts](apps/web/src/providers/daemon.ts)
- [apps/web/src/providers/registry.ts](apps/web/src/providers/registry.ts)
- [apps/web/src/runtime/amr-auth-retry-continuation.ts](apps/web/src/runtime/amr-auth-retry-continuation.ts)
- [apps/web/src/runtime/blocked-strategy-result.ts](apps/web/src/runtime/blocked-strategy-result.ts)
- [apps/web/src/state/projects.ts](apps/web/src/state/projects.ts)
- [apps/web/src/styles/viewer/library.css](apps/web/src/styles/viewer/library.css)
- [apps/web/src/styles/viewer/plugin-rail.css](apps/web/src/styles/viewer/plugin-rail.css)
- [apps/web/tests/components/App.project-create-race.test.tsx](apps/web/tests/components/App.project-create-race.test.tsx)
- [apps/web/tests/components/ChatComposer.slash-popover-layout.test.tsx](apps/web/tests/components/ChatComposer.slash-popover-layout.test.tsx)
- [apps/web/tests/components/ConnectorsBrowser.test.tsx](apps/web/tests/components/ConnectorsBrowser.test.tsx)
- [apps/web/tests/components/EntryView.test.ts](apps/web/tests/components/EntryView.test.ts)
- [apps/web/tests/components/MemorySection.test.tsx](apps/web/tests/components/MemorySection.test.tsx)
- [apps/web/tests/components/NewProjectPanel.media.test.tsx](apps/web/tests/components/NewProjectPanel.media.test.tsx)
- [apps/web/tests/components/NewProjectPanel.test.tsx](apps/web/tests/components/NewProjectPanel.test.tsx)
- [apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx](apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-recovery-host-message.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-host-message.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-recovery-lifetime.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-lifetime.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-recovery-verdict.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-verdict.test.tsx)
- [apps/web/tests/components/ProjectView.blocked-history-hydration.test.tsx](apps/web/tests/components/ProjectView.blocked-history-hydration.test.tsx)
- [apps/web/tests/components/ProjectView.home-artifact-recovery-release-order.test.tsx](apps/web/tests/components/ProjectView.home-artifact-recovery-release-order.test.tsx)
- [apps/web/tests/components/ProjectView.terminal-artifact-late-manual-save.test.tsx](apps/web/tests/components/ProjectView.terminal-artifact-late-manual-save.test.tsx)
- [apps/web/tests/components/ProjectView.terminal-artifact-manual-receipt.test.tsx](apps/web/tests/components/ProjectView.terminal-artifact-manual-receipt.test.tsx)
- [apps/web/tests/hooks/useBrandReadyPrompt.test.tsx](apps/web/tests/hooks/useBrandReadyPrompt.test.tsx)
- [apps/web/tests/providers/registry.test.ts](apps/web/tests/providers/registry.test.ts)
- [apps/web/tests/providers/sse.test.ts](apps/web/tests/providers/sse.test.ts)
- [apps/web/tests/providers/strategy-blocked-verdict.test.ts](apps/web/tests/providers/strategy-blocked-verdict.test.ts)
- [apps/web/tests/runtime/amr-auth-retry-continuation.test.ts](apps/web/tests/runtime/amr-auth-retry-continuation.test.ts)
- [apps/web/tests/setup/jsdom-lexical.ts](apps/web/tests/setup/jsdom-lexical.ts)
- [apps/web/tests/state/projects.test.ts](apps/web/tests/state/projects.test.ts)
- [apps/web/vitest.config.ts](apps/web/vitest.config.ts)
- [packages/contracts/src/api/connectors.ts](packages/contracts/src/api/connectors.ts)
- [packages/contracts/src/api/projects.ts](packages/contracts/src/api/projects.ts)
- [packages/contracts/src/examples.ts](packages/contracts/src/examples.ts)

</details>



The Open Design frontend is a React-based Single Page Application (SPA) built with Vite (`apps/web/src/`). It serves as the primary user orchestration layer, coordinating between user intent, active **Skill** and **Design System** definitions, and the underlying **Agent Adapters** executing generation turns `[apps/web/src/App.tsx:1-40]()`.

This page provides a high-level overview of the bootstrap sequence, routing, state management, SSE daemon providers, and component hierarchy. 

As a PARENT page, this document covers high-level architecture. For detailed technical references, refer to the child pages:
- **[UI Components](#2.2.1)** — Detailed component reference for `ProjectView`, `ChatPane`, `ChatComposer`, `AssistantMessage`, `ToolCard`, `QuestionForm`, `SettingsDialog`, and more.
- **[Artifact Rendering & Export](#2.2.2)** — Render-mode decisions, `srcdoc` bridges, thumbnail parsers, and export pipelines.
- **[Home & Entry Experience](#2.2.3)** — Redesigned home surface, `EntryShell`, `HomeHero`, `HomeView`, and navigation rails.
- **[Settings, Config & Connection Testing](#2.2.4)** — `SettingsDialog`, BYOK provider presets, config persistence, and connection validation.

---

## Application Bootstrap & Routing

The application entry point is `apps/web/src/App.tsx`, which initializes global state, config loading, and asynchronous discovery of agents, skills, and design systems `[apps/web/src/App.tsx:88-183]`.

*   **`App.tsx`**: Manages top-level application states, persistence, and synchronization with daemon configuration endpoints `[apps/web/src/App.tsx:1-40]()`.
*   **`router.ts`**: Controls client-side view switching. The application transitions between the landing experience (`EntryView`) and the active workspace (`ProjectView`) based on route parameters like `projectId` `[apps/web/src/router.ts:1-166]()`.
*   **`src/providers/registry.ts`**: Communicates with daemon HTTP endpoints (`/api/agents`, `/api/skills`, `/api/design-systems`) to populate runtime capabilities `[apps/web/src/providers/registry.ts:161-184]()`.

Title: Frontend to Daemon Mapping
```mermaid
graph TD
    subgraph "FrontendReactSPA apps/web/src/"
        App["App.tsx"] --> Entry["EntryView.tsx"]
        App --> Project["ProjectView.tsx"]
        Entry --> Shell["EntryShell.tsx"]
        Shell --> Home["HomeView.tsx"]
        Home --> Hero["HomeHero.tsx"]
        Project --> Pane["ChatPane.tsx"]
        Pane --> Comp["ChatComposer.tsx"]
        Comp --> DaemonProv["providers/daemon.ts:streamViaDaemon()"]
    end

    subgraph "DaemonApps apps/daemon/src/"
        DaemonProv --> Server["server.ts:POST /api/runs"]
        Server --> Stream["agent-protocol/acp/session.ts"]
        Stream --> Spawn["ChildProcess Agent CLI"]
    end
```
Sources: `[apps/web/src/App.tsx:1-40]()`, `[apps/web/src/components/EntryView.tsx:30-45]()`, `[apps/web/src/providers/daemon.ts:31-45]()`

---

## Component Hierarchy & Entry Experience

The user interface divides into modular functional regions. For comprehensive documentation on individual UI widgets, campaign badges, and dialogs, see **[UI Components](#2.2.1)**. For details on the redesigned landing surface, nav rails, and prompt composers, see **[Home & Entry Experience](#2.2.3)**.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `EntryView` | Landing wrapper passing data down to the entry shell. | `[apps/web/src/components/EntryView.tsx:1-40]()` |
| `EntryShell` | Home layout framework hosting nav rails, account clusters, and onboarding gates. | `[apps/web/src/components/EntryShell.tsx:30-45]()` |
| `HomeView` | Orchestrates the primary creation home page and active plugin states. | `[apps/web/src/components/EntryView.tsx:1-10]()` |
| `HomeHero` | Primary prompt composition interface with asset attachments. | `[apps/web/src/components/EntryView.tsx:1-20]()` |
| `ProjectView` | Main active workspace hosting chat, tool usage, and design preview panes. | `[apps/web/src/components/ProjectView.tsx:56-66]()` |

Sources: `[apps/web/src/components/EntryView.tsx:1-40]()`, `[apps/web/src/components/ProjectView.tsx:56-66]()`

---

## State Management, Configuration & Settings

Frontend state combines volatile React component state with persistent client configurations synchronized against the daemon `app-config.json` store.

*   **Global Config**: Managed via `apps/web/src/state/config.ts`, tracking selected `agentId`, `skillId`, `designSystemId`, and BYOK provider credentials `[apps/web/src/state/config.ts:168-183]()`.
*   **Project Persistence**: Conversations, messages, and runtime runs round-trip through the daemon's SQLite database using helpers in `apps/web/src/state/projects.ts` `[apps/web/src/state/projects.ts:1-10]()`.

For full details on BYOK provider setup, app config migrations, and SSRF-safe base URL validation, see **[Settings, Config & Connection Testing](#2.2.4)**.

Sources: `[apps/web/src/state/config.ts:168-183]()`, `[apps/web/src/state/projects.ts:1-10]()`

---

## Data Flow & Artifact Generation Pipeline

When a user submits a prompt, the frontend invokes `streamViaDaemon()` in `apps/web/src/providers/daemon.ts`, opening a Server-Sent Events (SSE) connection to dispatch the turn to the daemon `[apps/web/src/providers/daemon.ts:31-45]()`.

Title: Generation Pipeline Sequence
```mermaid
sequenceDiagram
    participant User as "HomeHero"
    participant Stream as "streamViaDaemon()"
    participant Server as "server.ts"
    participant ACP as "session.ts"
    participant Render as "FileViewer / srcdoc"

    User->>Stream: "Submit Prompt & Attachments"
    Stream->>Server: "POST /api/runs (SSE Stream)"
    Server->>ACP: "attachAcpSession() -> Spawn CLI"
    ACP-->>Server: "Stdout AgentEvent Stream"
    Server-->>Stream: "SSE Event Frames (agent/stdout)"
    Stream-->>User: "React State Update & Run Progress"
    User->>Render: "Render HTML/JSX Artifact in Iframe"
```
Sources: `[apps/web/src/providers/daemon.ts:31-50]()`

For specifics on render modes, `srcdoc` bridges, security guards, and export pipelines (HTML/PDF/PPTX/ZIP), see **[Artifact Rendering & Export](#2.2.2)**.

---

## Internationalization (i18n)

The frontend features built-in multi-locale support covering 19 languages, right-to-left (RTL) text formatting, and modular translation dictionaries.

*   **`I18nProvider`**: Initializes the active locale and exposes translation hooks (`useT`, `useI18n`) for UI consumers `[apps/web/src/i18n/types.ts:1-23]()`.
*   **Locale Dictionaries**: Flat-key translation files reside under localization directories supporting fallback hierarchies and runtime interpolation.

Sources: `[apps/web/src/i18n/types.ts:1-23]()`

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/tests/chat-run-message-clock.test.ts](apps/daemon/tests/chat-run-message-clock.test.ts)
- [apps/daemon/tests/screenshot-export-file-handoff.test.ts](apps/daemon/tests/screenshot-export-file-handoff.test.ts)
- [apps/desktop/tests/main/window-chrome.test.ts](apps/desktop/tests/main/window-chrome.test.ts)
- [apps/web/src/artifacts/question-form.ts](apps/web/src/artifacts/question-form.ts)
- [apps/web/src/components/AssistantMessage.tsx](apps/web/src/components/AssistantMessage.tsx)
- [apps/web/src/components/ChatComposer.tsx](apps/web/src/components/ChatComposer.tsx)
- [apps/web/src/components/ChatPane.tsx](apps/web/src/components/ChatPane.tsx)
- [apps/web/src/components/DesignBrowserPanel.tsx](apps/web/src/components/DesignBrowserPanel.tsx)
- [apps/web/src/components/DesignFilesPanel.tsx](apps/web/src/components/DesignFilesPanel.tsx)
- [apps/web/src/components/FileOpsSummary.tsx](apps/web/src/components/FileOpsSummary.tsx)
- [apps/web/src/components/FileWorkspace.tsx](apps/web/src/components/FileWorkspace.tsx)
- [apps/web/src/components/HoverTouchpointOverlay.tsx](apps/web/src/components/HoverTouchpointOverlay.tsx)
- [apps/web/src/components/IframeKeepAlivePool.tsx](apps/web/src/components/IframeKeepAlivePool.tsx)
- [apps/web/src/components/PreviewDrawOverlay.tsx](apps/web/src/components/PreviewDrawOverlay.tsx)
- [apps/web/src/components/PreviewModal.tsx](apps/web/src/components/PreviewModal.tsx)
- [apps/web/src/components/ProductionCampaignBadge.tsx](apps/web/src/components/ProductionCampaignBadge.tsx)
- [apps/web/src/components/ProductionCampaignHover.tsx](apps/web/src/components/ProductionCampaignHover.tsx)
- [apps/web/src/components/ProjectView.tsx](apps/web/src/components/ProjectView.tsx)
- [apps/web/src/components/QuestionForm.tsx](apps/web/src/components/QuestionForm.tsx)
- [apps/web/src/components/SkillsSection.tsx](apps/web/src/components/SkillsSection.tsx)
- [apps/web/src/components/TestCampaignModal.tsx](apps/web/src/components/TestCampaignModal.tsx)
- [apps/web/src/components/ToolCard.tsx](apps/web/src/components/ToolCard.tsx)
- [apps/web/src/components/WorkspaceTabsBar.tsx](apps/web/src/components/WorkspaceTabsBar.tsx)
- [apps/web/src/components/chat/ChatRoot.module.css](apps/web/src/components/chat/ChatRoot.module.css)
- [apps/web/src/components/chat/QueuedSendStack.module.css](apps/web/src/components/chat/QueuedSendStack.module.css)
- [apps/web/src/components/chat/QueuedSendStack.tsx](apps/web/src/components/chat/QueuedSendStack.tsx)
- [apps/web/src/components/chat/primitives/FileButton.tsx](apps/web/src/components/chat/primitives/FileButton.tsx)
- [apps/web/src/components/chat/primitives/ToolRow.tsx](apps/web/src/components/chat/primitives/ToolRow.tsx)
- [apps/web/src/components/chat/primitives/contract.ts](apps/web/src/components/chat/primitives/contract.ts)
- [apps/web/src/components/composer/LexicalComposerInput.tsx](apps/web/src/components/composer/LexicalComposerInput.tsx)
- [apps/web/src/components/design-browser-storage.ts](apps/web/src/components/design-browser-storage.ts)
- [apps/web/src/components/design-browser-tools.ts](apps/web/src/components/design-browser-tools.ts)
- [apps/web/src/components/plugin-details/PluginDesignSystemDetail.tsx](apps/web/src/components/plugin-details/PluginDesignSystemDetail.tsx)
- [apps/web/src/components/plugin-details/PluginExampleDetail.tsx](apps/web/src/components/plugin-details/PluginExampleDetail.tsx)
- [apps/web/src/components/plugin-details/PluginMediaDetail.tsx](apps/web/src/components/plugin-details/PluginMediaDetail.tsx)
- [apps/web/src/components/plugin-details/PluginMetaSections.tsx](apps/web/src/components/plugin-details/PluginMetaSections.tsx)
- [apps/web/src/components/plugin-details/PluginScenarioDetail.tsx](apps/web/src/components/plugin-details/PluginScenarioDetail.tsx)
- [apps/web/src/components/production-touchpoint-loader.ts](apps/web/src/components/production-touchpoint-loader.ts)
- [apps/web/src/lib/scroll-moves-anchor.ts](apps/web/src/lib/scroll-moves-anchor.ts)
- [apps/web/src/runtime/chat/build-turn-blocks.ts](apps/web/src/runtime/chat/build-turn-blocks.ts)
- [apps/web/src/runtime/chat/contract.ts](apps/web/src/runtime/chat/contract.ts)
- [apps/web/src/runtime/design-delivery.ts](apps/web/src/runtime/design-delivery.ts)
- [apps/web/src/runtime/file-ops.ts](apps/web/src/runtime/file-ops.ts)
- [apps/web/src/runtime/markdown.tsx](apps/web/src/runtime/markdown.tsx)
- [apps/web/src/runtime/todos.ts](apps/web/src/runtime/todos.ts)
- [apps/web/src/runtime/tool-events.ts](apps/web/src/runtime/tool-events.ts)
- [apps/web/src/runtime/tool-renderers.ts](apps/web/src/runtime/tool-renderers.ts)
- [apps/web/src/state/load-conversation-transcript.ts](apps/web/src/state/load-conversation-transcript.ts)
- [apps/web/src/styles/chat.css](apps/web/src/styles/chat.css)
- [apps/web/src/styles/home/recent-projects.css](apps/web/src/styles/home/recent-projects.css)
- [apps/web/src/styles/viewer/code.css](apps/web/src/styles/viewer/code.css)
- [apps/web/src/styles/viewer/composio.css](apps/web/src/styles/viewer/composio.css)
- [apps/web/src/styles/viewer/core.css](apps/web/src/styles/viewer/core.css)
- [apps/web/src/styles/viewer/memory.css](apps/web/src/styles/viewer/memory.css)
- [apps/web/src/styles/viewer/tools.css](apps/web/src/styles/viewer/tools.css)
- [apps/web/src/styles/workspace/design-browser.css](apps/web/src/styles/workspace/design-browser.css)
- [apps/web/src/styles/workspace/drawer.css](apps/web/src/styles/workspace/drawer.css)
- [apps/web/src/utils/imeComposing.ts](apps/web/src/utils/imeComposing.ts)
- [apps/web/src/utils/inlineMentions.ts](apps/web/src/utils/inlineMentions.ts)
- [apps/web/tests/artifacts/question-form.test.ts](apps/web/tests/artifacts/question-form.test.ts)
- [apps/web/tests/components/App.previewKeepAlive.test.tsx](apps/web/tests/components/App.previewKeepAlive.test.tsx)
- [apps/web/tests/components/AssistantMessage.test.tsx](apps/web/tests/components/AssistantMessage.test.tsx)
- [apps/web/tests/components/ChatComposer.context-pickers.test.tsx](apps/web/tests/components/ChatComposer.context-pickers.test.tsx)
- [apps/web/tests/components/ChatComposer.infinite-render.test.tsx](apps/web/tests/components/ChatComposer.infinite-render.test.tsx)
- [apps/web/tests/components/ChatComposer.search.test.tsx](apps/web/tests/components/ChatComposer.search.test.tsx)
- [apps/web/tests/components/ChatPane.question-form-send-failed.test.tsx](apps/web/tests/components/ChatPane.question-form-send-failed.test.tsx)
- [apps/web/tests/components/ChatPane.streaming.test.tsx](apps/web/tests/components/ChatPane.streaming.test.tsx)
- [apps/web/tests/components/DesignBrowserPanel.test.tsx](apps/web/tests/components/DesignBrowserPanel.test.tsx)
- [apps/web/tests/components/DesignBrowserPanel.webview.test.tsx](apps/web/tests/components/DesignBrowserPanel.webview.test.tsx)
- [apps/web/tests/components/DesignFilesPanel.test.tsx](apps/web/tests/components/DesignFilesPanel.test.tsx)
- [apps/web/tests/components/DesignSystemsSection.test.tsx](apps/web/tests/components/DesignSystemsSection.test.tsx)
- [apps/web/tests/components/FileOpsSummary.test.tsx](apps/web/tests/components/FileOpsSummary.test.tsx)
- [apps/web/tests/components/FileWorkspace.test.tsx](apps/web/tests/components/FileWorkspace.test.tsx)
- [apps/web/tests/components/PluginDetailsModal.dispatch.test.tsx](apps/web/tests/components/PluginDetailsModal.dispatch.test.tsx)
- [apps/web/tests/components/PreviewDrawOverlay.test.tsx](apps/web/tests/components/PreviewDrawOverlay.test.tsx)
- [apps/web/tests/components/ProductionCampaignBadge.test.tsx](apps/web/tests/components/ProductionCampaignBadge.test.tsx)
- [apps/web/tests/components/ProductionCampaignHover.test.tsx](apps/web/tests/components/ProductionCampaignHover.test.tsx)
- [apps/web/tests/components/ProjectView.api-empty-response.test.tsx](apps/web/tests/components/ProjectView.api-empty-response.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-cover-late-arrival.test.tsx](apps/web/tests/components/ProjectView.artifact-cover-late-arrival.test.tsx)
- [apps/web/tests/components/ProjectView.deleteConversation.test.tsx](apps/web/tests/components/ProjectView.deleteConversation.test.tsx)
- [apps/web/tests/components/ProjectView.pendingPrompt.test.tsx](apps/web/tests/components/ProjectView.pendingPrompt.test.tsx)
- [apps/web/tests/components/ProjectView.run-cleanup.test.tsx](apps/web/tests/components/ProjectView.run-cleanup.test.tsx)
- [apps/web/tests/components/ProjectView.run-isolation.test.tsx](apps/web/tests/components/ProjectView.run-isolation.test.tsx)
- [apps/web/tests/components/ProjectView.sharedTitleRefresh.test.tsx](apps/web/tests/components/ProjectView.sharedTitleRefresh.test.tsx)
- [apps/web/tests/components/QuestionForm.content-locale.test.tsx](apps/web/tests/components/QuestionForm.content-locale.test.tsx)
- [apps/web/tests/components/QuestionForm.host-controls-locale.test.tsx](apps/web/tests/components/QuestionForm.host-controls-locale.test.tsx)
- [apps/web/tests/components/QuestionForm.test.tsx](apps/web/tests/components/QuestionForm.test.tsx)
- [apps/web/tests/components/QuestionForm.title-access.test.tsx](apps/web/tests/components/QuestionForm.title-access.test.tsx)
- [apps/web/tests/components/SkillsSection.test.tsx](apps/web/tests/components/SkillsSection.test.tsx)
- [apps/web/tests/components/TestCampaignHosts.test.tsx](apps/web/tests/components/TestCampaignHosts.test.tsx)
- [apps/web/tests/components/TestCampaignModal.test.tsx](apps/web/tests/components/TestCampaignModal.test.tsx)
- [apps/web/tests/components/WorkspaceTabsBar.test.tsx](apps/web/tests/components/WorkspaceTabsBar.test.tsx)
- [apps/web/tests/components/artifact-card-refresh.test.tsx](apps/web/tests/components/artifact-card-refresh.test.tsx)
- [apps/web/tests/components/assistant-message-tool-status.test.tsx](apps/web/tests/components/assistant-message-tool-status.test.tsx)
- [apps/web/tests/components/assistant-message-unfinished-todos.test.tsx](apps/web/tests/components/assistant-message-unfinished-todos.test.tsx)
- [apps/web/tests/components/chat-feedback.test.tsx](apps/web/tests/components/chat-feedback.test.tsx)
- [apps/web/tests/components/chat-scroll-preservation.test.tsx](apps/web/tests/components/chat-scroll-preservation.test.tsx)
- [apps/web/tests/components/chat/opend-2791-read-range-title.test.tsx](apps/web/tests/components/chat/opend-2791-read-range-title.test.tsx)
- [apps/web/tests/components/chat/question-form-before-explicit-done.test.tsx](apps/web/tests/components/chat/question-form-before-explicit-done.test.tsx)
- [apps/web/tests/components/chat/rebound-run-clock.test.tsx](apps/web/tests/components/chat/rebound-run-clock.test.tsx)
- [apps/web/tests/components/composer/LexicalComposerInput.test.tsx](apps/web/tests/components/composer/LexicalComposerInput.test.tsx)
- [apps/web/tests/components/conversation-timestamps.test.tsx](apps/web/tests/components/conversation-timestamps.test.tsx)
- [apps/web/tests/components/file-viewer-image-export.test.tsx](apps/web/tests/components/file-viewer-image-export.test.tsx)
- [apps/web/tests/components/preview-modal-unavailable-state.test.tsx](apps/web/tests/components/preview-modal-unavailable-state.test.tsx)
- [apps/web/tests/components/production-touchpoint-loader.test.ts](apps/web/tests/components/production-touchpoint-loader.test.ts)
- [apps/web/tests/components/touchpointVisibility.test.ts](apps/web/tests/components/touchpointVisibility.test.ts)
- [apps/web/tests/components/w80-artifact-card-blank-cover.test.tsx](apps/web/tests/components/w80-artifact-card-blank-cover.test.tsx)
- [apps/web/tests/runtime/chat/first-visible-done-marker.test.ts](apps/web/tests/runtime/chat/first-visible-done-marker.test.ts)
- [apps/web/tests/runtime/chat/implicit-done-validity.test.ts](apps/web/tests/runtime/chat/implicit-done-validity.test.ts)
- [apps/web/tests/runtime/chat/opend-2823-2824-folded-run-timing.test.ts](apps/web/tests/runtime/chat/opend-2823-2824-folded-run-timing.test.ts)
- [apps/web/tests/runtime/design-delivery.test.ts](apps/web/tests/runtime/design-delivery.test.ts)
- [apps/web/tests/runtime/file-ops.test.ts](apps/web/tests/runtime/file-ops.test.ts)
- [apps/web/tests/runtime/markdown.test.tsx](apps/web/tests/runtime/markdown.test.tsx)
- [apps/web/tests/runtime/todos.test.ts](apps/web/tests/runtime/todos.test.ts)
- [apps/web/tests/runtime/tool-renderers.test.tsx](apps/web/tests/runtime/tool-renderers.test.tsx)
- [apps/web/tests/state/load-conversation-transcript.test.ts](apps/web/tests/state/load-conversation-transcript.test.ts)
- [apps/web/tests/styles/design-browser-styles.test.ts](apps/web/tests/styles/design-browser-styles.test.ts)
- [apps/web/tests/styles/design-system-modal-layer.test.ts](apps/web/tests/styles/design-system-modal-layer.test.ts)
- [apps/web/tests/styles/markdown-links.test.ts](apps/web/tests/styles/markdown-links.test.ts)
- [apps/web/tests/styles/plugin-info-pane.test.ts](apps/web/tests/styles/plugin-info-pane.test.ts)
- [apps/web/tests/utils/inlineMentions.test.ts](apps/web/tests/utils/inlineMentions.test.ts)
- [specs/change/20260511-issue-145-unit-test-reproduction/spec.md](specs/change/20260511-issue-145-unit-test-reproduction/spec.md)

</details>



The Open Design frontend is a React-based Single Page Application (SPA) that provides a high-fidelity interface for agentic design workflows. The component architecture is designed to handle streaming agent events, multi-modal artifact previews, and complex configuration state for the prompt composition pipeline.

## Component Hierarchy & Layout

The UI is structured around a primary split-view layout. The left pane manages the conversation and agent state, while the right pane serves as a workspace for artifact rendering and file management.

### EntryView and ProjectView
The application transitions between two primary top-level views:
*   **EntryShell / EntryView**: The centered-hero entry layout where the user selects a skill, design system, and provides the initial prompt [apps/web/src/components/EntryShell.tsx:1-9](). It features tabs for "Designs", "Templates", "Design Systems", and "Brands" [apps/web/src/components/EntryShell.tsx:95-98]().
*   **ProjectView**: The main workspace active during and after generation, containing the `ChatPane` and `FileWorkspace` [apps/web/src/components/ProjectView.tsx:234-245](). It orchestrates project updates, conversation switching, and artifact streaming [apps/web/src/components/ProjectView.tsx:31-32](). It also manages the persistence of open tabs to the daemon's SQLite store [apps/web/src/state/projects.ts:165-172]().

### ChatPane and ChatComposer
The `ChatPane` is the primary container for the assistant interaction loop. It manages the message list and the `ChatComposer` input area [apps/web/src/components/ChatPane.tsx:47-50]().
*   **Message Streaming**: It renders an interleaved flow of prose, collapsible thinking blocks, and grouped tool action cards via `AssistantMessage` [apps/web/src/components/ChatPane.tsx:127-127]().
*   **ChatComposer**: A specialized input handle built on Lexical that supports multi-line input, file attachments, and slash commands like `/pet` or `/hatch` [apps/web/src/components/ChatComposer.tsx:104-107](). It includes "Starter Prompts" for various media types (Image, Video, HyperFrames) to guide users [apps/web/src/components/ChatPane.tsx:79-80]().
*   **Context Mentions**: Supports @-mentions for skills, plugins, files, and connectors within the composer using `LexicalComposerInput` [apps/web/src/components/ChatComposer.tsx:104-107]().

### FileWorkspace and DesignFilesPanel
The `FileWorkspace` manages the right-hand side of the screen, providing a tabbed interface for file viewing and live artifacts [apps/web/src/components/FileWorkspace.tsx:94-104]().
*   **DesignFilesPanel**: A sticky first tab that acts as a full-panel browser for the project folder. It splits files into categories like HTML, Stylesheets, Code, and Sketches [apps/web/src/components/DesignFilesPanel.tsx:144-158]().
*   **SketchEditor**: An integrated canvas for drawing wireframes or diagrams using a custom JSON-based sketch model [apps/web/src/components/FileWorkspace.tsx:161-171]().
*   **LiveArtifactBadges**: Displays real-time status and activity for data-backed live artifacts [apps/web/src/components/FileWorkspace.tsx:157-157]().

### UI Component Data Flow
The following diagram illustrates how user interactions in the UI components trigger the agent loop and result in rendered artifacts.

**UI to Agent Data Flow**
```mermaid
graph TD
    subgraph "Frontend_Space [apps/web/src/]"
        A["ChatComposer.tsx"] -- "onSend" --> B["ProjectView.tsx"]
        B -- "streamViaDaemon" --> C["Daemon_API"]
        D["SettingsDialog.tsx"] -- "AppConfig" --> B
        J["WorkspaceTabsBar.tsx"] -- "navigate" --> B
    end

    subgraph "Daemon_Space [apps/daemon/src/]"
        C -- "fetchChatRunStatus" --> E["daemon.ts"]
        C -- "streamViaDaemon" --> G["daemon.ts"]
        G -- "AgentEvents" --> H["anthropic.ts / daemon.ts"]
    end

    subgraph "Artifact_Rendering"
        H -- "AgentEvent" --> I["AssistantMessage.tsx"]
        H -- "File_Write" --> K["FileWorkspace.tsx"]
        K -- "buildSrcdoc" --> L["FileViewer.tsx_Iframe"]
    end
```
Sources: [apps/web/src/components/ProjectView.tsx:31-32](), [apps/web/src/components/ChatComposer.tsx:174-176](), [apps/web/src/components/FileWorkspace.tsx:66-67](), [apps/web/src/state/projects.ts:165-172](), [apps/web/src/providers/daemon.ts:37](), [apps/web/src/providers/daemon.ts:28]()

---

## Specialized Selectors and Previews

### SettingsDialog
A central hub for application configuration, organized into sections like `execution`, `media`, `orbit`, and `routines` [apps/web/src/components/SettingsDialog.tsx:211-224]().
*   **Execution**: Manages API keys, model selection via `SearchableModelSelect`, and local agent CLI paths [apps/web/src/components/SettingsDialog.tsx:212-212]().
*   **Media Providers**: Configures external providers (OpenAI, Volcengine, xAI) for image and video generation [apps/web/src/components/SettingsDialog.tsx:137-142]().
*   **Pet Settings**: Configuration for pet types and animation parameters [apps/web/src/components/SettingsDialog.tsx:159-159]().
*   **BYOK Validation**: Provides real-time feedback for "Bring Your Own Key" configurations [apps/web/src/components/byok/preflight.ts:67]().

### TasksView (Automations Tab)
The `TasksView` provides a unified view for automations and background tasks. It displays saved automations, allows for the creation of new routines via `RoutinesSection`, and tracks routine evolution [apps/web/src/components/TasksView.tsx:1-10]().

### Component Association Map
This diagram bridges the UI labels to the underlying code entities.

**UI Labels to Code Entities**
```mermaid
classDiagram
    class "ChatPane" {
        +AssistantMessage
        +ChatComposer
        +QuoteBar
        +PlanPill
        +QueuedSendStack
        +ChatScrollEdge
        +Reconnect
        +UserStatusCard
    }
    class "FileWorkspace" {
        +DesignFilesPanel
        +DesignBrowserPanel
        +FileViewer
        +LiveArtifactViewer
        +TerminalViewer
        +SketchEditor
        +LibraryPicker
        +QuickSwitcher
        +MissingBrandFontsBanner
    }
    class "AssistantMessage" {
        +ToolCard
        +FileOpsSummary
        +QuestionForm
        +OdCardView
        +NextStepActions
        +AgentIcon
    }
    class "SettingsDialog" {
        +ConnectorsBrowser
        +RoutinesSection
        +MemorySection
        +McpClientSection
        +PetSettings
        +AmrBalanceDialog
        +AmrOwnerTopUpDialog
    }
    class "PreviewModal" {
        +PluginDetailsModal
    }

    "ChatPane" --|> "AssistantMessage" : "renders"
    "ChatPane" --|> "ChatComposer" : "contains"
    "AssistantMessage" --|> "ToolCard" : "visualizes tool_use"
    "AssistantMessage" --|> "QuestionForm" : "renders agent questions"
    "FileWorkspace" --|> "DesignFilesPanel" : "contains"
    "FileWorkspace" --|> "DesignBrowserPanel" : "contains"
    "FileWorkspace" --|> "FileViewer" : "renders files"
    "SettingsDialog" --|> "RoutinesSection" : "manages"
    "SettingsDialog" --|> "MemorySection" : "manages"
    "PreviewModal" --|> "PluginDetailsModal" : "shows plugin info"
```
Sources: [apps/web/src/components/ChatPane.tsx:127](), [apps/web/src/components/ChatPane.tsx:172](), [apps/web/src/components/AssistantMessage.tsx:70](), [apps/web/src/components/AssistantMessage.tsx:78](), [apps/web/src/components/FileWorkspace.tsx:123](), [apps/web/src/components/FileWorkspace.tsx:126](), [apps/web/src/components/FileWorkspace.tsx:134](), [apps/web/src/components/SettingsDialog.tsx:160-177](), [apps/web/src/components/PreviewModal.tsx:1-10]()

---

## Interactive Elements and Extensions

### ToolCard and AssistantMessage
`AssistantMessage` renders agent `tool_use` events. It uses `FileOpsSummary` to show a high-level view of filesystem changes [apps/web/src/components/AssistantMessage.tsx:9](). `ToolCard` and `TodoCard` handle the individual visualization of tool inputs and outputs, such as `todo_write` [apps/web/src/components/ToolCard.tsx:1-10]().

### Critique Theater (Design Jury)
The "Design Jury" UI components provide a visual representation of the multi-panelist critique process.
*   **CritiqueTheaterMount**: Injected into the UI to host the theater stage [apps/web/src/components/SettingsDialog.tsx:195-197]().
*   **TheaterStage / PanelistLane**: Displays live critique rounds, scores, and the final "Ship" decision [apps/web/src/components/SettingsDialog.tsx:195-197]().

### Pet Companion System
The "Pet" system provides an interactive overlay.
*   **PetOverlay / PetRail**: Manages the visual presence and animation of the pet companion [apps/web/src/components/SettingsDialog.tsx:159-159]().
*   **PetSettings**: Configuration accessible via `SettingsDialog` to hatch or tuck pets [apps/web/src/components/pet/PetSettings.tsx:1-10]().

### QuestionForm
When an agent emits a `<question-form>` block, the UI renders a structured input surface via `QuestionFormView`. This is used for "Turn-1 discovery" to lock in design parameters [apps/web/src/components/AssistantMessage.tsx:78-82](). The `QuestionFormSubmitHandler` type defines how these forms submit their answers [apps/web/src/components/AssistantMessage.tsx:128-134]().

### Workspace Management
The workspace management system implements a Figma-style tab system where files, artifacts, and tools can be opened as individual tabs [apps/web/src/components/FileWorkspace.tsx:94-104](). It uses `IframeKeepAlivePool` to maintain state in preview iframes during tab switching [apps/web/src/components/FileWorkspace.tsx:135-135](). The `WorkspaceTabsBar` component manages the display and interaction with these tabs [apps/web/src/components/WorkspaceTabsBar.tsx:110-113]().

### MessageCenter
The `MessageCenter` component is responsible for displaying system-wide notifications and messages, often related to collaboration or background processes. It provides a centralized location for user feedback and status updates.

### Campaign Badges
Campaign badges are UI elements used to highlight specific features, promotions, or new functionalities within the application. These are typically rendered in prominent locations to draw user attention, such as next to menu items or within feature cards. An example of their usage can be seen in `TestCampaignModal` [apps/web/src/components/TestCampaignModal.tsx:1-10]().

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `AssistantMessage` | `apps/web/src/components/AssistantMessage.tsx` | Renders prose, tool calls, and question forms. |
| `ChatComposer` | `apps/web/src/components/ChatComposer.tsx` | Lexical-based input with context picking and slash commands. |
| `FileWorkspace` | `apps/web/src/components/FileWorkspace.tsx` | Tabbed container for files, live artifacts, and terminals. |
| `DesignFilesPanel` | `apps/web/src/components/DesignFilesPanel.tsx` | Grouped file browser for the project directory with category filtering. |
| `DesignBrowserPanel` | `apps/web/src/components/DesignBrowserPanel.tsx` | Provides a web browser interface within the workspace for capturing content. |
| `MemorySection` | `apps/web/src/components/MemorySection.tsx` | Manages and displays agent memory. |
| `RoutinesSection` | `apps/web/src/components/RoutinesSection.tsx` | Manages and displays automated routines. |
| `TasksView` | `apps/web/src/components/TasksView.tsx` | Automation dashboard for routines and proposals. |
| `PreviewModal` | `apps/web/src/components/PreviewModal.tsx` | Generic modal for displaying previews, including plugin details. |
| `PluginDetailsModal` | `apps/web/src/components/PluginDetailsModal.tsx` | Displays detailed information about a specific plugin. |
| `SettingsDialog` | `apps/web/src/components/SettingsDialog.tsx` | Global configuration for agents, models, media providers, and pets. |
| `ToolCard` | `apps/web/src/components/ToolCard.tsx` | Visualizes individual tool uses and their outputs. |
| `QuestionForm` | `apps/web/src/components/QuestionForm.tsx` | Renders interactive forms for agent-posed questions. |
| `MessageCenter` | `apps/web/src/components/MessageCenter.tsx` | Displays system notifications and messages. |
| `TestCampaignModal` | `apps/web/src/components/TestCampaignModal.tsx` | Example of a component that might use campaign badges. |

Sources: [apps/web/src/components/AssistantMessage.tsx:1-5](), [apps/web/src/components/ChatComposer.tsx:103-106](), [apps/web/src/components/FileWorkspace.tsx:1-15](), [apps/web/src/components/DesignFilesPanel.tsx:144-158](), [apps/web/src/components/DesignBrowserPanel.tsx:1-10](), [apps/web/src/components/MemorySection.tsx:1-10](), [apps/web/src/components/RoutinesSection.tsx:1-10](), [apps/web/src/components/TasksView.tsx:1-10](), [apps/web/src/components/PreviewModal.tsx:1-10](), [apps/web/src/components/PluginDetailsModal.tsx:1-10](), [apps/web/src/components/SettingsDialog.tsx:211-224](), [apps/web/src/components/ToolCard.tsx:1-10](), [apps/web/src/components/QuestionForm.tsx:1-10](), [apps/web/src/components/MessageCenter.tsx:1-10](), [apps/web/src/components/TestCampaignModal.tsx:1-10]()

---

# Page: Artifact Rendering & Export

# Artifact Rendering & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/plugins/context-craft.ts](apps/daemon/src/plugins/context-craft.ts)
- [apps/daemon/src/plugins/gc.ts](apps/daemon/src/plugins/gc.ts)
- [apps/daemon/src/plugins/resolve-snapshot.ts](apps/daemon/src/plugins/resolve-snapshot.ts)
- [apps/daemon/src/plugins/snapshots.ts](apps/daemon/src/plugins/snapshots.ts)
- [apps/daemon/src/routes/project/index.ts](apps/daemon/src/routes/project/index.ts)
- [apps/daemon/tests/assemble-example-title-patterns.test.ts](apps/daemon/tests/assemble-example-title-patterns.test.ts)
- [apps/daemon/tests/plugins-asset-route.test.ts](apps/daemon/tests/plugins-asset-route.test.ts)
- [apps/daemon/tests/plugins-context-craft.test.ts](apps/daemon/tests/plugins-context-craft.test.ts)
- [apps/daemon/tests/plugins-dod-e2e.test.ts](apps/daemon/tests/plugins-dod-e2e.test.ts)
- [apps/daemon/tests/plugins-genui-spec-enrichment.test.ts](apps/daemon/tests/plugins-genui-spec-enrichment.test.ts)
- [apps/daemon/tests/plugins-preview-route.test.ts](apps/daemon/tests/plugins-preview-route.test.ts)
- [apps/daemon/tests/plugins-snapshot-gc.test.ts](apps/daemon/tests/plugins-snapshot-gc.test.ts)
- [apps/daemon/tests/plugins-snapshots.test.ts](apps/daemon/tests/plugins-snapshots.test.ts)
- [apps/daemon/tests/project-file-range.test.ts](apps/daemon/tests/project-file-range.test.ts)
- [apps/desktop/src/main/artifact-export.ts](apps/desktop/src/main/artifact-export.ts)
- [apps/desktop/src/main/deck-capture.ts](apps/desktop/src/main/deck-capture.ts)
- [apps/desktop/src/main/pdf-export.ts](apps/desktop/src/main/pdf-export.ts)
- [apps/desktop/tests/main/artifact-document-load-bound.test.ts](apps/desktop/tests/main/artifact-document-load-bound.test.ts)
- [apps/desktop/tests/main/base-href-precedence.test.ts](apps/desktop/tests/main/base-href-precedence.test.ts)
- [apps/desktop/tests/main/export-title-replacement-patterns.test.ts](apps/desktop/tests/main/export-title-replacement-patterns.test.ts)
- [apps/desktop/tests/main/pptx-cjk-typeface.test.ts](apps/desktop/tests/main/pptx-cjk-typeface.test.ts)
- [apps/desktop/tests/main/pptx-editable-fidelity.test.ts](apps/desktop/tests/main/pptx-editable-fidelity.test.ts)
- [apps/desktop/tests/main/pptx-layered-background.test.ts](apps/desktop/tests/main/pptx-layered-background.test.ts)
- [apps/desktop/tests/main/save-print-ready-document-as-pdf.test.ts](apps/desktop/tests/main/save-print-ready-document-as-pdf.test.ts)
- [apps/desktop/tests/main/scroll-stitch-geometry.test.ts](apps/desktop/tests/main/scroll-stitch-geometry.test.ts)
- [apps/web/src/analytics/export-error-code.ts](apps/web/src/analytics/export-error-code.ts)
- [apps/web/src/components/FileViewer.tsx](apps/web/src/components/FileViewer.tsx)
- [apps/web/src/components/GenUISurfaceRenderer.tsx](apps/web/src/components/GenUISurfaceRenderer.tsx)
- [apps/web/src/components/file-viewer-render-mode.ts](apps/web/src/components/file-viewer-render-mode.ts)
- [apps/web/src/index.css](apps/web/src/index.css)
- [apps/web/src/runtime/deck-thumbnail-parser.ts](apps/web/src/runtime/deck-thumbnail-parser.ts)
- [apps/web/src/runtime/exports.ts](apps/web/src/runtime/exports.ts)
- [apps/web/src/runtime/srcdoc.ts](apps/web/src/runtime/srcdoc.ts)
- [apps/web/tests/analytics/export-error-code.test.ts](apps/web/tests/analytics/export-error-code.test.ts)
- [apps/web/tests/components/FileViewer.srcdoc-reload-races.test.tsx](apps/web/tests/components/FileViewer.srcdoc-reload-races.test.tsx)
- [apps/web/tests/components/FileViewer.test.tsx](apps/web/tests/components/FileViewer.test.tsx)
- [apps/web/tests/components/GenUISurfaceRenderer.diff-review.test.tsx](apps/web/tests/components/GenUISurfaceRenderer.diff-review.test.tsx)
- [apps/web/tests/components/GenUISurfaceRenderer.schema-form.test.tsx](apps/web/tests/components/GenUISurfaceRenderer.schema-form.test.tsx)
- [apps/web/tests/components/file-viewer-render-mode.test.ts](apps/web/tests/components/file-viewer-render-mode.test.ts)
- [apps/web/tests/runtime/deck-thumbnail-parser.test.ts](apps/web/tests/runtime/deck-thumbnail-parser.test.ts)
- [apps/web/tests/runtime/exports.test.ts](apps/web/tests/runtime/exports.test.ts)
- [apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts](apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts)
- [apps/web/tests/runtime/srcdoc-deck-bridge-nested-slides.test.ts](apps/web/tests/runtime/srcdoc-deck-bridge-nested-slides.test.ts)
- [apps/web/tests/runtime/srcdoc-transport.test.ts](apps/web/tests/runtime/srcdoc-transport.test.ts)
- [apps/web/tests/runtime/srcdoc.test.ts](apps/web/tests/runtime/srcdoc.test.ts)
- [packages/contracts/src/plugins/apply.ts](packages/contracts/src/plugins/apply.ts)
- [packages/contracts/src/runtime/deck-stage-fallback.ts](packages/contracts/src/runtime/deck-stage-fallback.ts)
- [packages/contracts/tests/deck-stage-fallback.test.ts](packages/contracts/tests/deck-stage-fallback.test.ts)
- [plugins/_official/scenarios/od-default/open-design.json](plugins/_official/scenarios/od-default/open-design.json)

</details>



This page details the implementation of artifact rendering and export in Open Design (OD), covering `FileViewer` render-mode decisions, `buildSrcdoc` security and feature bridges, deck thumbnail parser, browser/desktop export pipelines (HTML, PDF, PPTX, ZIP), and Electron-based desktop capture.

---

## 1. Overview & Scope

The artifact subsystem governs how generated agent code transitions from raw text streams into interactive sandboxed previews, editable components, and exportable deliverables. Key responsibilities include:
- **Render Strategy Selection**: Deciding whether an HTML artifact loads via URL (`/api/projects/:id/raw/:file`) or inline (`srcdoc`).
- **Bridge Injection**: Wrapping HTML content with secure postMessage bridges for deck navigation, comments, inspect overrides, tweaks, and redirect-loop protection.
- **Thumbnail Optimization**: Parsing and rendering lightweight deck slide thumbnails without heavy iframe overhead.
- **Multi-Format Export**: Generating standalone HTML, ZIP bundles with `DESIGN-MANIFEST.json` and `DESIGN-HANDOFF.md`, PDF prints, and editable PPTX decks.

Sources: [apps/web/src/components/FileViewer.tsx:1-85](), [apps/web/src/components/file-viewer-render-mode.ts:1-25](), [apps/web/src/runtime/srcdoc.ts:1-110]()

---

## 2. FileViewer Render-Mode Decisions (URL-Load vs srcdoc)

The primary UI entry point for artifacts, `FileViewer` (`apps/web/src/components/FileViewer.tsx`), evaluates whether an HTML preview can be loaded directly from a URL or must be built inline via `srcdoc` [apps/web/src/components/FileViewer.tsx:73-84]().

### Render Strategy Comparison
1. **URL-load (`<iframe src="/api/projects/:id/raw/:file">`)**:
   - The browser fetches each `<script src>` or `<link href>` resource independently.
   - Preserves source maps, DevTools filenames, and browser HTTP caching.
   - Ideal for multi-file artifacts (e.g., React component trees with numerous `.jsx` modules).
2. **srcDoc inline (`<iframe srcdoc="...">`)**:
   - Constructs a self-contained document string via `buildSrcdoc` [apps/web/src/runtime/srcdoc.ts:1-72]().
   - Required when host-side instrumentation (such as deck navigation or comment markers) must execute before user scripts load.

### Heuristic Gating (`shouldUrlLoadHtmlPreview`)
The pure function `shouldUrlLoadHtmlPreview` in `apps/web/src/components/file-viewer-render-mode.ts` determines if URL-loading is permissible [apps/web/src/components/file-viewer-render-mode.ts:102-134](). It forces the `srcdoc` path when any disqualifying condition is present:

* **Deck Mode**: Decks require the `postMessage` slide navigation bridge (`isDeck: true`) [apps/web/src/components/file-viewer-render-mode.ts:104-104]().
* **Inspect Mode**: Live element tuning requires the selection bridge (`inspectMode: true`) [apps/web/src/components/file-viewer-render-mode.ts:109-109]().
* **Direct Edit & Comment Modes**: Interactive editing and comment pinning require host round-trip bindings (`editMode`, `commentMode`) [apps/web/src/components/file-viewer-render-mode.ts:105-108]().
* **Tweaks Palette**: Artifacts containing class-based tweaks templates (`hasTweaksTemplate`) need the initialization bridge (`tweaksBridge: true`) [apps/web/src/components/file-viewer-render-mode.ts:117-121]().
* **Security & Redirect Guards**: Artifacts requiring focus restraint (`needsFocusGuard`) or self-redirect loop mitigation (`needsRedirectGuard`) must use `srcdoc` unless the raw URL response injects matching server-side headers/guards [apps/web/src/components/file-viewer-render-mode.ts:123-128]().
* **Project Root Asset Refs**: Relative asset paths requiring normalization to project routes (`projectRootAssetRefs: true`) force `srcdoc` [apps/web/src/components/file-viewer-render-mode.ts:129-132]().

### Diagram: Render Decision Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User Opens Artifact Preview"]
    end

    subgraph "Code Entity Space"
        FV["FileViewer apps/web/src/components/FileViewer.tsx"]
        SURL["shouldUrlLoadHtmlPreview apps/web/src/components/file-viewer-render-mode.ts"]
        BS["buildSrcdoc apps/web/src/runtime/srcdoc.ts"]
        RAW["Raw URL /api/projects/:id/raw/:file"]
    end

    NL1 --> FV
    FV --> SURL
    SURL -- "isDeck || commentMode || inspectMode || needsRedirectGuard" --> BS
    SURL -- "Plain Multi-File / React Prototype" --> RAW
```
Sources: [apps/web/src/components/FileViewer.tsx:73-84](), [apps/web/src/components/file-viewer-render-mode.ts:1-134](), [apps/web/tests/components/file-viewer-render-mode.test.ts:1-123]()

---

## 3. Sandboxed Iframe Rendering & buildSrcdoc Bridges

When `srcdoc` rendering is selected, `buildSrcdoc` (`apps/web/src/runtime/srcdoc.ts`) wraps HTML fragments in a secure execution shell and injects requested bridge scripts [apps/web/src/runtime/srcdoc.ts:1-110]().

### Security and Circuit Breakers
- **Redirect-Loop Guard**: Generated or edited artifacts occasionally include self-refreshing directives (`<meta http-equiv="refresh">`) or looping scripts that freeze the main thread (`nexu-io/open-design#710`) [apps/web/src/runtime/srcdoc.ts:111-134](). The injected guard uses `window.name` storage to count meta-refresh hops within a 4-second window (`PREVIEW_REDIRECT_GUARD_WINDOW_MS`, `PREVIEW_REDIRECT_GUARD_MAX_HOPS`) [apps/web/src/runtime/srcdoc.ts:39-43](). If exceeded, it triggers `buildRedirectLoopBlockedDoc` to park the iframe [apps/web/src/runtime/srcdoc.ts:125-133]().
- **Focus Guard**: Suppresses unsolicited focus-stealing methods (`window.focus()`) on initial load.

### Injected Feature Bridges
- **Deck Bridge**: Enables host-driven slide navigation via `postMessage` (`od:slide`) without requiring keyboard focus inside the iframe, responding with `od:slide-state` telemetry [apps/web/src/runtime/srcdoc.ts:9-17]().
- **Motion Freeze**: When `freezeMotion: true` is passed (used for thumbnail rails), CSS animations and transitions are forced to `0.001s` duration so documents immediately settle at their final keyframe state, preventing perpetual compositor rasterization [apps/web/src/runtime/srcdoc.ts:89-95]().
- **Snapshot Bridge**: Serializes computed styles into `foreignObject` SVGs for high-fidelity export and annotation screen captures [apps/web/tests/runtime/srcdoc.test.ts:143-151]().

### Diagram: srcdoc Bridge Injection

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL2["Secure Sandboxed Execution"]
    end

    subgraph "Code Entity Space"
        BSD["buildSrcdoc apps/web/src/runtime/srcdoc.ts"]
        RG["nextRedirectGuardState apps/web/src/runtime/srcdoc.ts"]
        DB["injectDeckStageFallback packages/contracts/src/runtime/deck-stage-fallback.ts"]
        SB["buildPreviewObservabilityBridge packages/contracts/src/runtime/preview-observability.ts"]
    end

    NL2 --> BSD
    BSD --> RG
    BSD --> DB
    BSD --> SB
```
Sources: [apps/web/src/runtime/srcdoc.ts:1-160](), [apps/web/tests/runtime/srcdoc.test.ts:32-166]()

---

## 4. Deck Thumbnail Parser

To populate presentation thumbnail rails efficiently without mounting expensive full-sized iframes for every slide, Open Design utilizes a static parser located in `apps/web/src/runtime/deck-thumbnail-parser.ts`.

### Extraction and Normalization
- **Static Extraction**: `parseDeckThumbnails` reads slide elements, inline styles, and stylesheets from the deck source [apps/web/src/runtime/deck-thumbnail-parser.ts:8-12]().
- **Style Scoping**: Rewrites `:root` selectors to `:host` and `body` rules to thumbnail container classes so styles render correctly inside shadow DOM components [apps/web/src/runtime/deck-thumbnail-parser.ts:48-50]().
- **Asset Absolutizing**: Relative `url()` and `src` attributes are absolutized against the project's base URL [apps/web/tests/runtime/deck-thumbnail-parser.test.ts:79-83]().
- **Font Lifting**: Extracts `@font-face` blocks and hoists them into the host document, as shadow boundaries otherwise isolate custom typefaces [apps/web/src/runtime/deck-thumbnail-parser.ts:51-53]().

Sources: [apps/web/src/runtime/deck-thumbnail-parser.ts:1-62](), [apps/web/tests/runtime/deck-thumbnail-parser.test.ts:32-120]()

---

## 5. Export Pipeline & Desktop Capture

The export architecture operates across both client-side browser logic (`apps/web/src/runtime/exports.ts`) and Electron desktop main process handlers (`apps/desktop/src/main/deck-capture.ts`).

### Client-Side Export Formats
| Format | Handler Function | Description |
| :--- | :--- | :--- |
| **HTML** | `exportAsHtml` / `exportProjectAsHtml` | Packages the artifact into a standalone `.html` download via Blob URLs or daemon export endpoints [apps/web/src/runtime/exports.ts:85-125](). |
| **PDF** | `exportAsPdf` / `exportProjectAsPdf` | Triggers browser print dialogs or delegates to the desktop host print engine [apps/web/src/runtime/exports.ts:20-28](). |
| **ZIP** | `exportProjectAsZip` | Bundles project files together with `DESIGN-MANIFEST.json` and `DESIGN-HANDOFF.md` [apps/web/src/runtime/exports.ts:40-42]() |
| **Markdown** | `exportAsMd` | Exports raw artifact source verbatim with a `.md` extension for LLM context ingestion [apps/web/src/runtime/exports.ts:7-11](). |

### Design Manifest Generation
The helper `buildDesignManifestContent` constructs a machine-readable JSON structure (`open-design.design-manifest.v1`) inventorying entry points, screen files, and stylesheets while excluding internal frame wrappers (`isFrameWrapperHtmlFile`) [apps/web/src/runtime/exports.ts:132-180]().

### Deck Image Capture & PPTX Export
For slide decks, `planDeckImageCapture` decides between viewport capture and off-screen rendering [apps/web/tests/runtime/exports.test.ts:31-71](). In the desktop application (`apps/desktop/src/main/deck-capture.ts`), editable PowerPoint (`.pptx`) exports are produced by injecting the vendored `dom-to-pptx` UMD bundle (`loadDomToPptxBundle`) into a hidden rendering window, fetching Google Font stylesheets with user-agent emulation (`fetchGoogleFontStylesheets`), and emitting slide assets via IPC [apps/desktop/src/main/deck-capture.ts:25-130]().

Sources: [apps/web/src/runtime/exports.ts:1-180](), [apps/desktop/src/main/deck-capture.ts:1-156](), [apps/web/tests/runtime/exports.test.ts:1-71]()

---

# Page: Home & Entry Experience

# Home & Entry Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/integrations/vela-console-origin.ts](apps/daemon/src/integrations/vela-console-origin.ts)
- [apps/daemon/tests/vela-console-origin.test.ts](apps/daemon/tests/vela-console-origin.test.ts)
- [apps/desktop/src/main/preload.cts](apps/desktop/src/main/preload.cts)
- [apps/desktop/tests/main/preload-host-boundary.test.ts](apps/desktop/tests/main/preload-host-boundary.test.ts)
- [apps/desktop/tests/main/updater-host-boundary.test.ts](apps/desktop/tests/main/updater-host-boundary.test.ts)
- [apps/web/src/analytics/workspace.ts](apps/web/src/analytics/workspace.ts)
- [apps/web/src/components/AmrLoginPill.tsx](apps/web/src/components/AmrLoginPill.tsx)
- [apps/web/src/components/AvatarMenu.tsx](apps/web/src/components/AvatarMenu.tsx)
- [apps/web/src/components/DesignsTab.tsx](apps/web/src/components/DesignsTab.tsx)
- [apps/web/src/components/EntryNavRail.tsx](apps/web/src/components/EntryNavRail.tsx)
- [apps/web/src/components/EntryShell.tsx](apps/web/src/components/EntryShell.tsx)
- [apps/web/src/components/HomeHero.tsx](apps/web/src/components/HomeHero.tsx)
- [apps/web/src/components/HomeView.tsx](apps/web/src/components/HomeView.tsx)
- [apps/web/src/components/InlineModelSwitcher.tsx](apps/web/src/components/InlineModelSwitcher.tsx)
- [apps/web/src/components/NewProjectModal.tsx](apps/web/src/components/NewProjectModal.tsx)
- [apps/web/src/components/PluginsHomeSection.tsx](apps/web/src/components/PluginsHomeSection.tsx)
- [apps/web/src/components/PluginsView.tsx](apps/web/src/components/PluginsView.tsx)
- [apps/web/src/components/ProjectReferenceModal.tsx](apps/web/src/components/ProjectReferenceModal.tsx)
- [apps/web/src/components/RecentProjectsStrip.tsx](apps/web/src/components/RecentProjectsStrip.tsx)
- [apps/web/src/components/UpdaterPopup.module.css](apps/web/src/components/UpdaterPopup.module.css)
- [apps/web/src/components/home-hero/TemplatePicker.tsx](apps/web/src/components/home-hero/TemplatePicker.tsx)
- [apps/web/src/components/home-hero/TypePillRow.tsx](apps/web/src/components/home-hero/TypePillRow.tsx)
- [apps/web/src/components/home-hero/chips.ts](apps/web/src/components/home-hero/chips.ts)
- [apps/web/src/components/modelCapabilityTags.ts](apps/web/src/components/modelCapabilityTags.ts)
- [apps/web/src/components/modelOptions.tsx](apps/web/src/components/modelOptions.tsx)
- [apps/web/src/components/pickerSelectionAnchor.ts](apps/web/src/components/pickerSelectionAnchor.ts)
- [apps/web/src/components/plugins-home/PluginCard.tsx](apps/web/src/components/plugins-home/PluginCard.tsx)
- [apps/web/src/components/plugins-home/cards/DesignSystemSurface.tsx](apps/web/src/components/plugins-home/cards/DesignSystemSurface.tsx)
- [apps/web/src/components/plugins-home/cards/HtmlSurface.tsx](apps/web/src/components/plugins-home/cards/HtmlSurface.tsx)
- [apps/web/src/components/plugins-home/cards/MediaSurface.tsx](apps/web/src/components/plugins-home/cards/MediaSurface.tsx)
- [apps/web/src/components/plugins-home/cards/PreviewSurface.tsx](apps/web/src/components/plugins-home/cards/PreviewSurface.tsx)
- [apps/web/src/components/plugins-home/facets.ts](apps/web/src/components/plugins-home/facets.ts)
- [apps/web/src/components/plugins-home/preview.ts](apps/web/src/components/plugins-home/preview.ts)
- [apps/web/src/components/plugins-home/usePluginFacets.ts](apps/web/src/components/plugins-home/usePluginFacets.ts)
- [apps/web/src/components/workspaceChromeActions.ts](apps/web/src/components/workspaceChromeActions.ts)
- [apps/web/src/runtime/amr-guidance.ts](apps/web/src/runtime/amr-guidance.ts)
- [apps/web/src/styles/home/entry-layout.css](apps/web/src/styles/home/entry-layout.css)
- [apps/web/src/styles/home/home-hero.css](apps/web/src/styles/home/home-hero.css)
- [apps/web/src/styles/home/new-project-modal.css](apps/web/src/styles/home/new-project-modal.css)
- [apps/web/src/styles/home/plugins-home.css](apps/web/src/styles/home/plugins-home.css)
- [apps/web/src/styles/shell.css](apps/web/src/styles/shell.css)
- [apps/web/src/styles/viewer/routines.css](apps/web/src/styles/viewer/routines.css)
- [apps/web/src/utils/visualStability.ts](apps/web/src/utils/visualStability.ts)
- [apps/web/tests/analytics/workspace.test.ts](apps/web/tests/analytics/workspace.test.ts)
- [apps/web/tests/components/AmrLoginPill.test.tsx](apps/web/tests/components/AmrLoginPill.test.tsx)
- [apps/web/tests/components/App.project-account-cluster.test.tsx](apps/web/tests/components/App.project-account-cluster.test.tsx)
- [apps/web/tests/components/AvatarMenu.test.tsx](apps/web/tests/components/AvatarMenu.test.tsx)
- [apps/web/tests/components/ChatPane.conversation-title.test.tsx](apps/web/tests/components/ChatPane.conversation-title.test.tsx)
- [apps/web/tests/components/DesignsTab.select-mode.test.tsx](apps/web/tests/components/DesignsTab.select-mode.test.tsx)
- [apps/web/tests/components/EntryNavRail.account-menu-interaction.test.tsx](apps/web/tests/components/EntryNavRail.account-menu-interaction.test.tsx)
- [apps/web/tests/components/EntryNavRail.updater-after-avatar.test.tsx](apps/web/tests/components/EntryNavRail.updater-after-avatar.test.tsx)
- [apps/web/tests/components/EntryShell.onboarding.test.tsx](apps/web/tests/components/EntryShell.onboarding.test.tsx)
- [apps/web/tests/components/HomeHero.plugin-picker.test.tsx](apps/web/tests/components/HomeHero.plugin-picker.test.tsx)
- [apps/web/tests/components/HomeHero.rail.test.tsx](apps/web/tests/components/HomeHero.rail.test.tsx)
- [apps/web/tests/components/HomeHero.scenario-cards.test.tsx](apps/web/tests/components/HomeHero.scenario-cards.test.tsx)
- [apps/web/tests/components/HomeView.chip-restore.test.tsx](apps/web/tests/components/HomeView.chip-restore.test.tsx)
- [apps/web/tests/components/HomeView.community-filter-decouple.test.tsx](apps/web/tests/components/HomeView.community-filter-decouple.test.tsx)
- [apps/web/tests/components/HomeView.context-picker.test.tsx](apps/web/tests/components/HomeView.context-picker.test.tsx)
- [apps/web/tests/components/HomeView.media-options.test.tsx](apps/web/tests/components/HomeView.media-options.test.tsx)
- [apps/web/tests/components/HomeView.prefill.test.tsx](apps/web/tests/components/HomeView.prefill.test.tsx)
- [apps/web/tests/components/HomeView.template-picker-ready.test.tsx](apps/web/tests/components/HomeView.template-picker-ready.test.tsx)
- [apps/web/tests/components/InlineModelSwitcher.test.tsx](apps/web/tests/components/InlineModelSwitcher.test.tsx)
- [apps/web/tests/components/ModelPickerSelectionAnchor.test.tsx](apps/web/tests/components/ModelPickerSelectionAnchor.test.tsx)
- [apps/web/tests/components/NewProjectModal.test.tsx](apps/web/tests/components/NewProjectModal.test.tsx)
- [apps/web/tests/components/PluginsView.test.tsx](apps/web/tests/components/PluginsView.test.tsx)
- [apps/web/tests/components/ProjectReferenceModal.test.tsx](apps/web/tests/components/ProjectReferenceModal.test.tsx)
- [apps/web/tests/components/RecentProjectsStrip.test.tsx](apps/web/tests/components/RecentProjectsStrip.test.tsx)
- [apps/web/tests/components/chat/chat-log-ancestor-rounded-clip.test.ts](apps/web/tests/components/chat/chat-log-ancestor-rounded-clip.test.ts)
- [apps/web/tests/components/home-hero/TemplatePicker.test.tsx](apps/web/tests/components/home-hero/TemplatePicker.test.tsx)
- [apps/web/tests/components/modelCapabilityTags.test.ts](apps/web/tests/components/modelCapabilityTags.test.ts)
- [apps/web/tests/components/modelOptions.test.tsx](apps/web/tests/components/modelOptions.test.tsx)
- [apps/web/tests/components/plugins-home-facets.test.ts](apps/web/tests/components/plugins-home-facets.test.ts)
- [apps/web/tests/components/plugins-home-media-surface.test.tsx](apps/web/tests/components/plugins-home-media-surface.test.tsx)
- [apps/web/tests/components/plugins-home-preview-surface.test.tsx](apps/web/tests/components/plugins-home-preview-surface.test.tsx)
- [apps/web/tests/components/plugins-home-preview.test.ts](apps/web/tests/components/plugins-home-preview.test.ts)
- [apps/web/tests/components/plugins-home-section.test.tsx](apps/web/tests/components/plugins-home-section.test.tsx)
- [apps/web/tests/runtime/amr-guidance.test.ts](apps/web/tests/runtime/amr-guidance.test.ts)
- [apps/web/tests/runtime/amr-plans-console-deeplink.test.ts](apps/web/tests/runtime/amr-plans-console-deeplink.test.ts)
- [apps/web/tests/styles/model-option-lock-layout.test.ts](apps/web/tests/styles/model-option-lock-layout.test.ts)
- [apps/web/tests/styles/workspace-tabs-chrome.test.ts](apps/web/tests/styles/workspace-tabs-chrome.test.ts)
- [e2e/lib/playwright/amr.ts](e2e/lib/playwright/amr.ts)
- [e2e/lib/playwright/home-hero.ts](e2e/lib/playwright/home-hero.ts)
- [e2e/lib/playwright/resources.ts](e2e/lib/playwright/resources.ts)
- [e2e/resources/playwright.ts](e2e/resources/playwright.ts)
- [e2e/resources/recent-project-fixed-stage-deck.ts](e2e/resources/recent-project-fixed-stage-deck.ts)
- [e2e/ui/amr-logout-requires-relogin.test.ts](e2e/ui/amr-logout-requires-relogin.test.ts)
- [e2e/ui/amr-onboarding.test.ts](e2e/ui/amr-onboarding.test.ts)
- [e2e/ui/amr-run-failure-recovery.test.ts](e2e/ui/amr-run-failure-recovery.test.ts)
- [e2e/ui/message-center.test.ts](e2e/ui/message-center.test.ts)
- [e2e/ui/recent-project-comment-cover.test.ts](e2e/ui/recent-project-comment-cover.test.ts)
- [e2e/ui/recent-project-covers.test.ts](e2e/ui/recent-project-covers.test.ts)
- [e2e/ui/split-resize-scrollbar-hitbox.test.ts](e2e/ui/split-resize-scrollbar-hitbox.test.ts)
- [e2e/ui/updater-popup-stacking.test.ts](e2e/ui/updater-popup-stacking.test.ts)
- [e2e/ui/visual-entry.test.ts](e2e/ui/visual-entry.test.ts)
- [mocks/golden/314d6833-0377-4ac4-ba11-2b8d7eca5511.events.json](mocks/golden/314d6833-0377-4ac4-ba11-2b8d7eca5511.events.json)
- [mocks/lib/format-claude.mjs](mocks/lib/format-claude.mjs)
- [packages/host/src/actions.ts](packages/host/src/actions.ts)
- [packages/host/src/detection.ts](packages/host/src/detection.ts)
- [packages/host/src/index.ts](packages/host/src/index.ts)
- [packages/host/src/normalize.ts](packages/host/src/normalize.ts)
- [packages/host/src/protocol.ts](packages/host/src/protocol.ts)
- [packages/host/src/testing.ts](packages/host/src/testing.ts)
- [packages/host/tests/index.test.ts](packages/host/tests/index.test.ts)

</details>



## Purpose and Scope

This page documents the technical implementation of the redesigned home and entry surface in the Open Design React SPA (`apps/web/src/`). The entry experience replaces traditional header-heavy application shells with a unified workspace shell (`apps/web/src/styles/shell.css` [apps/web/src/styles/shell.css:1-58]()), a collapsible navigation rail (`EntryNavRail`), a prompt-driven creation canvas (`HomeHero`), orchestration logic (`HomeView`), faceted plugin galleries (`PluginsHomeSection`), and quick-switching controls (`InlineModelSwitcher`).

---

## 1. Shell Architecture & Onboarding Gating (`EntryShell`, `EntryNavRail`)

The entry experience is bootstrapped by `EntryShell` (`apps/web/src/components/EntryShell.tsx`), which manages local UI state for the redesigned home view, left rail, sticky settings triggers, recent projects, and onboarding gating [apps/web/src/components/EntryShell.tsx:1-10](). 

`EntryShell` determines whether the user has completed initial runtime configuration or cloud authentication. If uncompleted, it gates the workspace behind onboarding flows (such as AMR Cloud sign-in or Local CLI/BYOK setup as tested in `e2e/ui/amr-onboarding.test.ts` [e2e/ui/amr-onboarding.test.ts:76-108]()).

```mermaid
graph TD
  EntryShell["EntryShell.tsx"] --> EntryNavRail["EntryNavRail.tsx"]
  EntryShell --> OnboardingGate{"Onboarding Completed?"}
  OnboardingGate -- "No" --> OnboardingModal["OnboardingModal / CloudSignIn"]
  OnboardingGate -- "Yes" --> HomeView["HomeView.tsx / WorkspaceShell"]
  EntryNavRail --> WorkspaceDir["Workspace Directory & Account Menu"]
  EntryNavRail --> QuickNav["Quick Navigation (Home, Community, Plugins)"]

  classDef component fill:none,stroke:#333,stroke-width:2px;
  class EntryShell,EntryNavRail,HomeView component;
```
*Sources: `apps/web/src/components/EntryShell.tsx` [apps/web/src/components/EntryShell.tsx:1-193](), `apps/web/src/styles/home/entry-layout.css` [apps/web/src/styles/home/entry-layout.css:11-62](), `e2e/ui/amr-onboarding.test.ts` [e2e/ui/amr-onboarding.test.ts:76-108]() *

The visual styling for the entry layout relies on a header-less shell variant (`.entry-shell--no-header`) defined in `apps/web/src/styles/home/entry-layout.css` [apps/web/src/styles/home/entry-layout.css:11-14](). The left nav rail uses a sliding grid track transition (`grid-template-columns: 0 minmax(0, 1fr)` to `var(--entry-rail-width) minmax(0, 1fr)`) [apps/web/src/styles/home/entry-layout.css:47-61]() to provide a clean full-width entry for new users while allowing quick dock/collapse toggles.

*Sources: `apps/web/src/styles/home/entry-layout.css` [apps/web/src/styles/home/entry-layout.css:1-144](), `apps/web/src/components/EntryNavRail.tsx` [apps/web/src/components/EntryNavRail.tsx:1-154]()*

---

## 2. Home Orchestration (`HomeView`)

`HomeView` (`apps/web/src/components/HomeView.tsx`) serves as the top-down layout conductor rendered when the left nav rail's "Home" tab is active [apps/web/src/components/HomeView.tsx:1-9](). It lifts plugin orchestration and prompt state management away from individual widgets, stitching together `HomeHero`, `RecentProjectsStrip`, and `PluginsHomeSection`.

```mermaid
graph TD
  subgraph "Code Entity Space"
  HomeView["HomeView.tsx"] --> HomeHero["HomeHero.tsx"]
  HomeView --> RecentProjectsStrip["RecentProjectsStrip.tsx"]
  HomeView --> PluginsHomeSection["PluginsHomeSection.tsx"]
  HomeView --> ProjectActions["applyPlugin() / createProject()"]
  end

  subgraph "Natural Language Space"
  HomeView --> |"Orchestrates"| State["Active Prompt & Plugin State"]
  HomeHero --> |"Renders"| Composer["Lexical Prompt Composer & Chips"]
  RecentProjectsStrip --> |"Displays"| Projects["Recent User Projects"]
  PluginsHomeSection --> |"Browses"| Gallery["Faceted Plugin Gallery"]
  end

  classDef code fill:none,stroke:#333,stroke-width:2px;
  class HomeView,HomeHero,RecentProjectsStrip,PluginsHomeSection code;
```
*Sources: `apps/web/src/components/HomeView.tsx` [apps/web/src/components/HomeView.tsx:1-176](), `apps/web/src/components/HomeHero.tsx` [apps/web/src/components/HomeHero.tsx:1-175]()*

`HomeView` manages active plugin states (`ActivePlugin` interface) [apps/web/src/components/HomeView.tsx:155-176](), tracking record data, optimistic application results, inputs validation, and query templates. When a user interacts with a creation chip or selects a template preset, `HomeView` coordinates prompt seeding and dispatches project creation through `createProject()` and `applyPlugin()` [apps/web/src/components/HomeView.tsx:43-58]().

*Sources: `apps/web/src/components/HomeView.tsx` [apps/web/src/components/HomeView.tsx:1-176]()*

---

## 3. Prompt Composition & Creation Chips (`HomeHero`)

The `HomeHero` component (`apps/web/src/components/HomeHero.tsx`) provides a Lovart-style centered hero interface featuring a Lexical-powered rich text input component (`LexicalComposerInput`) rather than a raw textarea [apps/web/src/components/HomeHero.tsx:1-12,101-105](). 

```mermaid
sequenceDiagram
  autonumber
  participant User
  participant HomeHero["HomeHero.tsx"]
  participant LexicalInput["LexicalComposerInput.tsx"]
  participant HomeView["HomeView.tsx"]
  participant Daemon["Daemon API"]

  User->>HomeHero: Types prompt or clicks creation chip / preset
  HomeHero->>LexicalInput: Updates editor content state
  User->>HomeHero: Presses Run / Enter (onSubmit)
  HomeHero->>HomeView: Triggers submission callback
  HomeView->>Daemon: createProject() / applyPlugin()
  Daemon-->>HomeView: Returns Project Summary & Snapshot
  HomeView-->>User: Navigates to Workspace / Project View
```
*Sources: `apps/web/src/components/HomeHero.tsx` [apps/web/src/components/HomeHero.tsx:10-145](), `apps/web/src/components/HomeView.tsx` [apps/web/src/components/HomeView.tsx:43-58]()*

Key layout and structural elements of `HomeHero` include:
* **Brand & Wordmark**: Centered tile-field wordmark canvas (`PixelScanLogo` / `.home-hero__logo--tiles`) [apps/web/src/styles/home/home-hero.css:114-127]().
* **Output-Type Pill Row (`TypePillRow`)**: Filterable mode pills that unlock matching prompt starters and scenario filters underneath [apps/web/src/styles/home/home-hero.css:50-70]().
* **Placeholder Carousel (`PlaceholderCarousel`)**: Rotates example prompts for one-click "just start" project generation.

*Sources: `apps/web/src/components/HomeHero.tsx` [apps/web/src/components/HomeHero.tsx:1-175](), `apps/web/src/styles/home/home-hero.css` [apps/web/src/styles/home/home-hero.css:1-169]()*

---

## 4. Faceted Plugin Galleries (`PluginsView`, `PluginsHomeSection`)

The faceted gallery ecosystem (`PluginsView.tsx`, `PluginsHomeSection.tsx`) surfaces official and community plugins, scenario templates, and design system generators. It supports multi-facet filtering (categories, subfacets, visual appeal sorting, and tag matching) to let users discover plugins and instantly apply them to the `HomeHero` prompt composer [apps/web/src/components/HomeView.tsx:136-149]().

*Sources: `apps/web/src/components/PluginsView.tsx` [apps/web/src/components/PluginsView.tsx:1](), `apps/web/src/components/PluginsHomeSection.tsx` [apps/web/src/components/PluginsHomeSection.tsx:1]()*

---

## 5. Peripheral Navigation & Control Components

The top-bar and navigation chrome provide quick access to workspace state, execution models, and recent projects without disrupting the home workflow.

```mermaid
graph TD
  subgraph "Code Entity Space"
  WorkspaceTabsBar["WorkspaceTabsBar.tsx"] --> RecentProjectsStrip["RecentProjectsStrip.tsx"]
  WorkspaceTabsBar --> AvatarMenu["AvatarMenu.tsx"]
  AvatarMenu --> InlineModelSwitcher["InlineModelSwitcher.tsx"]
  end

  subgraph "Natural Language Space"
  WorkspaceTabsBar --> |"Renders"| TabChrome["Top 44px Tab-Chrome & Traffic Lights"]
  RecentProjectsStrip --> |"Surfaces"| ProjectCards["Recently Edited Project Cards"]
  AvatarMenu --> |"Manages"| AccountActions["Cloud Identity & Account Settings"]
  InlineModelSwitcher --> |"Swaps"| ModelConfigs["Local CLI / BYOK / AMR Models"]
  end

  classDef code fill:none,stroke:#333,stroke-width:2px;
  class WorkspaceTabsBar,RecentProjectsStrip,AvatarMenu,InlineModelSwitcher code;
```
*Sources: `apps/web/src/styles/shell.css` [apps/web/src/styles/shell.css:19-58](), `apps/web/src/components/InlineModelSwitcher.tsx` [apps/web/src/components/InlineModelSwitcher.tsx:1-10](), `apps/web/src/components/AvatarMenu.tsx` [apps/web/src/components/AvatarMenu.tsx:1]()*

### Recent Projects Strip (`RecentProjectsStrip`)
Surfaces recently edited workspace projects as interactive cards, allowing immediate continuation of prior design sessions [apps/web/src/components/EntryShell.tsx:131-131]().

*Sources: `apps/web/src/components/RecentProjectsStrip.tsx` [apps/web/src/components/RecentProjectsStrip.tsx:1]()*

### Workspace Tabs Bar (`WorkspaceTabsBar`)
Managed inside `apps/web/src/styles/shell.css` [apps/web/src/styles/shell.css:19-58](), providing fixed 44px tab-chrome headers, traffic light alignment for desktop packaging, and a corner-anchored radial fan menu for rapid creation actions [apps/web/src/styles/shell.css:67-160]().

*Sources: `apps/web/src/styles/shell.css` [apps/web/src/styles/shell.css:1-204](), `apps/web/src/components/WorkspaceTabsBar.tsx` [apps/web/src/components/WorkspaceTabsBar.tsx:1]()*

### Avatar Menu & Inline Model Switcher (`InlineModelSwitcher`)
The `InlineModelSwitcher` (`apps/web/src/components/InlineModelSwitcher.tsx`) lives in the entry view's sticky top-bar, allowing users to swap between local CLI agents, cloud models, and BYOK providers without opening the full settings modal [apps/web/src/components/InlineModelSwitcher.tsx:1-10]().

*Sources: `apps/web/src/components/InlineModelSwitcher.tsx` [apps/web/src/components/InlineModelSwitcher.tsx:1-201](), `apps/web/src/components/AvatarMenu.tsx` [apps/web/src/components/AvatarMenu.tsx:1]()*

---

# Page: Settings, Config & Connection Testing

# Settings, Config & Connection Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/app-config.ts](apps/daemon/src/app-config.ts)
- [apps/daemon/src/byok-tools.ts](apps/daemon/src/byok-tools.ts)
- [apps/daemon/src/codex-config-normalize.ts](apps/daemon/src/codex-config-normalize.ts)
- [apps/daemon/src/connectionTest.ts](apps/daemon/src/connectionTest.ts)
- [apps/daemon/src/media/index.ts](apps/daemon/src/media/index.ts)
- [apps/daemon/src/media/models.ts](apps/daemon/src/media/models.ts)
- [apps/daemon/src/routes/chat.ts](apps/daemon/src/routes/chat.ts)
- [apps/daemon/src/runtimes/auth.ts](apps/daemon/src/runtimes/auth.ts)
- [apps/daemon/tests/aihubmix-asset-ssrf.test.ts](apps/daemon/tests/aihubmix-asset-ssrf.test.ts)
- [apps/daemon/tests/app-config.test.ts](apps/daemon/tests/app-config.test.ts)
- [apps/daemon/tests/artifacts/create.test.ts](apps/daemon/tests/artifacts/create.test.ts)
- [apps/daemon/tests/asset-ssrf-loopback.test.ts](apps/daemon/tests/asset-ssrf-loopback.test.ts)
- [apps/daemon/tests/byok-tools.test.ts](apps/daemon/tests/byok-tools.test.ts)
- [apps/daemon/tests/codex-config-normalize.test.ts](apps/daemon/tests/codex-config-normalize.test.ts)
- [apps/daemon/tests/codex-provider-env-key.test.ts](apps/daemon/tests/codex-provider-env-key.test.ts)
- [apps/daemon/tests/connection-test.test.ts](apps/daemon/tests/connection-test.test.ts)
- [apps/daemon/tests/delete-cancels-active-runs.test.ts](apps/daemon/tests/delete-cancels-active-runs.test.ts)
- [apps/daemon/tests/media-minimax-image.test.ts](apps/daemon/tests/media-minimax-image.test.ts)
- [apps/daemon/tests/media/openai-compatible-providers.test.ts](apps/daemon/tests/media/openai-compatible-providers.test.ts)
- [apps/daemon/tests/media/openrouter.test.ts](apps/daemon/tests/media/openrouter.test.ts)
- [apps/daemon/tests/media/senseaudio-image.test.ts](apps/daemon/tests/media/senseaudio-image.test.ts)
- [apps/daemon/tests/media/senseaudio.test.ts](apps/daemon/tests/media/senseaudio.test.ts)
- [apps/daemon/tests/media/vela.test.ts](apps/daemon/tests/media/vela.test.ts)
- [apps/daemon/tests/proxy-routes.test.ts](apps/daemon/tests/proxy-routes.test.ts)
- [apps/daemon/tests/runtimes/auth-probe-4456.test.ts](apps/daemon/tests/runtimes/auth-probe-4456.test.ts)
- [apps/web/src/components/SettingsDialog.tsx](apps/web/src/components/SettingsDialog.tsx)
- [apps/web/src/state/config.ts](apps/web/src/state/config.ts)
- [apps/web/src/styles/workspace/artifacts.css](apps/web/src/styles/workspace/artifacts.css)
- [apps/web/src/types.ts](apps/web/src/types.ts)
- [apps/web/tests/components/SettingsDialog.execution.test.tsx](apps/web/tests/components/SettingsDialog.execution.test.tsx)
- [apps/web/tests/components/SettingsDialog.test.ts](apps/web/tests/components/SettingsDialog.test.ts)
- [apps/web/tests/state/config.test.ts](apps/web/tests/state/config.test.ts)
- [docs/wsl-setup.md](docs/wsl-setup.md)
- [packages/contracts/src/api/app-config.ts](packages/contracts/src/api/app-config.ts)
- [packages/contracts/src/api/connectionTest.ts](packages/contracts/src/api/connectionTest.ts)
- [packages/contracts/tests/connection-test.test.ts](packages/contracts/tests/connection-test.test.ts)

</details>



This page covers the architecture, state management, persistence, validation, and connectivity testing subsystems for user preferences and provider configurations in Open Design. It details the `SettingsDialog` UI orchestration, Bring-Your-Own-Key (BYOK) provider presets, per-agent CLI environment overrides, client-side and daemon-side configuration persistence and migration schemas, SSRF-safe base URL validation, and live connection test routines.

---

## 1. SettingsDialog UI & Configuration Sections

The settings interface is hosted within `apps/web/src/components/SettingsDialog.tsx` [apps/web/src/components/SettingsDialog.tsx:1-40]() and provides a modular workspace for configuring connection parameters, model selections, local CLI tools, integrations, privacy preferences, notifications, and lab features. 

The dialog partitions options into logical tabs and collapsible sections, synchronizing local edits to both browser state (`localStorage`) and the daemon's persistent configuration file via `syncConfigToDaemon` [apps/web/src/state/config.ts:88-90]().

### Architecture: Settings Subsystems to Code Entities
The following diagram maps high-level configuration domains to their implementing React components and state modules.

```mermaid
graph TD
  SettingsDialog["SettingsDialog.tsx"] --> ApiPanel["API & BYOK Presets"]
  SettingsDialog --> CliPanel["Per-Agent CLI Env"]
  SettingsDialog --> ConfigState["apps/web/src/state/config.ts"]
  SettingsDialog --> DaemonConfig["apps/daemon/src/app-config.ts"]
  SettingsDialog --> ConnectionTest["apps/daemon/src/connectionTest.ts"]

  ApiPanel --> KnownProviders["KNOWN_PROVIDERS Registry"]
  CliPanel --> AgentEnvPrefs["AgentCliEnvPrefs"]
  ConfigState --> LocalStorageStore["localStorage: open-design:config"]
  DaemonConfig --> AppConfigJson["app-config.json"]
  ConnectionTest --> ValidateBaseUrl["validateBaseUrlResolved"]

  subsystem["Code Entity Space"]
  style subsystem fill:none,stroke:none
```
*Sources: [apps/web/src/components/SettingsDialog.tsx:1-193](), [apps/web/src/state/config.ts:1-116](), [apps/daemon/src/app-config.ts:1-179](), [apps/daemon/src/connectionTest.ts:1-159]()*

---

## 2. BYOK Provider Presets & Model Discovery

Open Design ships with a predefined catalog of well-known API providers under `KNOWN_PROVIDERS` and `BYOK_PROVIDER_PRESETS` in `apps/web/src/state/config.ts` [apps/web/src/state/config.ts:78-142](). Each entry defines provider metadata, supported API protocols (`anthropic`, `openai`, `azure`, `google`, `ollama`, `senseaudio`, `aihubmix`, `bedrock`), default base URLs, and curated preferred models.

### Provider Catalog Structure
* **Gateways**: Supports distinct endpoints for multi-gateway providers (e.g., Anthropic-compatible versus OpenAI-compatible endpoints for DeepSeek and MiniMax) [apps/web/src/state/config.ts:142-189]().
* **Model Discovery**: Dynamic model catalog fetching through `fetchProviderModels` [apps/web/src/components/SettingsDialog.tsx:135-135](), allowing users to query live provider models or fall back to static preference lists.
* **Credentials**: Sanitization and secure handling of API keys, storing masked key tails (`apiKeyTail`) while preserving underlying secrets for active requests [apps/web/tests/state/config.test.ts:134-146]().

*Sources: [apps/web/src/state/config.ts:78-189](), [apps/web/src/components/SettingsDialog.tsx:131-140](), [apps/web/tests/state/config.test.ts:115-146]()*

---

## 3. Per-Agent CLI Environment Overrides

Local CLI agents spawned by the daemon (such as `claude`, `codex`, `opencode`, and others) can accept custom runtime environments via `agentCliEnv` and `agentCliEnvIntent` [apps/daemon/src/app-config.ts:85-86](). 

### Environment Variable Isolation
* **Allowlists**: Only explicit environment variables permitted by the daemon preference schema are injected into the child process launch environment.
* **Intent Tracking**: `agentCliEnvIntent` records whether API-key overrides were deliberately configured, preventing legacy proxy-only keys from accidentally activating CLI authentication without an explicit base URL or override flag [apps/daemon/src/app-config.ts:9-18]().
* **Persistence**: Saved via `PUT /api/app-config` and written directly to `<dataDir>/app-config.json` by `apps/daemon/src/app-config.ts` [apps/daemon/src/app-config.ts:1-15]().

```mermaid
sequenceDiagram
  participant User as "SettingsDialog.tsx"
  participant WebState as "config.ts"
  participant DaemonApi as "Daemon /api/app-config"
  participant AppConfigStorage as "app-config.json"

  User->>WebState: "Modify agentCliEnv or CLI key override"
  WebState->>DaemonApi: "PUT /api/app-config (agentCliEnv, agentCliEnvIntent)"
  DaemonApi->>AppConfigStorage: "writeAppConfig(dataDir, prefs)"
  AppConfigStorage-->>DaemonApi: "Persistence confirmed"
  DaemonApi-->>WebState: "200 OK"
```
*Sources: [apps/daemon/src/app-config.ts:1-179](), [apps/web/src/state/config.ts:154-196](), [apps/web/src/components/SettingsDialog.tsx:1-40]()*

---

## 4. App Config Persistence & Migration

Configuration management is split between client-side persistence (`localStorage` with key `open-design:config`) [apps/web/src/state/config.ts:26-27]() and server-side daemon persistence (`app-config.json` inside the `.od` runtime directory or `OD_DATA_DIR`) [apps/daemon/src/app-config.ts:5-177]().

### Migration Versioning
* **Config Migration Version**: `CONFIG_MIGRATION_VERSION = 3` ensures legacy formats (such as outdated default accent colors or deprecated secure BYOK keys) are automatically cleaned up or migrated on startup [apps/web/src/state/config.ts:27-40]().
* **Daemon Read/Write Validation**: `readAppConfig` filters out unknown keys, invalid scalar values, and malformed structures, falling back safely to default telemetry preferences without crashing the daemon process [apps/daemon/tests/app-config.test.ts:42-140]().

*Sources: [apps/web/src/state/config.ts:1-116](), [apps/daemon/src/app-config.ts:1-179](), [apps/daemon/tests/app-config.test.ts:42-140]()*

---

## 5. Connection Testing & SSRF-Safe Base URL Validation

To verify settings without committing a full generation run, the daemon exposes connection testing utilities (`testProviderConnection` and `testAgentConnection`) [apps/daemon/src/connectionTest.ts:1-15](). 

### SSRF Protection & Base URL Validation
Base URLs supplied by users are validated synchronously and asynchronously through `validateBaseUrl` [packages/contracts/src/api/connectionTest.ts:167-174]() and `validateBaseUrlResolved` [apps/daemon/src/connectionTest.ts:137-142]():
* **Default-Deny Internal IP Blocklist**: Blocks requests targeting private IP spaces (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, link-local, loopback-mapped variants) unless explicitly exempted [packages/contracts/src/api/connectionTest.ts:59-116]().
* **Loopback Carve-Out**: Loopback addresses (such as Ollama or local gateways at `127.0.0.1` or `localhost`) are permitted for user-configured provider endpoints, but can be strictly forbidden for asset downloads via `forbidLoopback` [packages/contracts/src/api/connectionTest.ts:158-164]().
* **DNS Rebinding Defense**: `validateBaseUrlResolved` performs a live DNS lookup and validates every resolved IP address against the blocklist, preventing DNS-rebinding attacks from silently routing requests to internal infrastructure [apps/daemon/src/connectionTest.ts:104-159]().

*Sources: [apps/daemon/src/connectionTest.ts:1-159](), [packages/contracts/src/api/connectionTest.ts:1-174](), [apps/daemon/tests/connection-test.test.ts:1-50]()*

---

# Page: Prompt Composition Pipeline

# Prompt Composition Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/prompts/deck-framework.ts](apps/daemon/src/prompts/deck-framework.ts)
- [apps/daemon/src/prompts/discovery.ts](apps/daemon/src/prompts/discovery.ts)
- [apps/daemon/src/prompts/media-contract.ts](apps/daemon/src/prompts/media-contract.ts)
- [apps/daemon/src/prompts/system.ts](apps/daemon/src/prompts/system.ts)
- [apps/daemon/src/runtimes/plain-stream.ts](apps/daemon/src/runtimes/plain-stream.ts)
- [apps/daemon/src/strategies/od-next/automatic-simple-production.ts](apps/daemon/src/strategies/od-next/automatic-simple-production.ts)
- [apps/daemon/src/strategies/od-next/coordinator.ts](apps/daemon/src/strategies/od-next/coordinator.ts)
- [apps/daemon/tests/plain-stream-artifact-event-truncation.test.ts](apps/daemon/tests/plain-stream-artifact-event-truncation.test.ts)
- [apps/daemon/tests/plugins-discovery-question-form-contract.test.ts](apps/daemon/tests/plugins-discovery-question-form-contract.test.ts)
- [apps/daemon/tests/plugins-strategy-recipe.test.ts](apps/daemon/tests/plugins-strategy-recipe.test.ts)
- [apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap](apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap)
- [apps/daemon/tests/prompts/api-mode-override.test.ts](apps/daemon/tests/prompts/api-mode-override.test.ts)
- [apps/daemon/tests/prompts/discovery-form.test.ts](apps/daemon/tests/prompts/discovery-form.test.ts)
- [apps/daemon/tests/prompts/discovery-localization-drift.test.ts](apps/daemon/tests/prompts/discovery-localization-drift.test.ts)
- [apps/daemon/tests/prompts/discovery-todo-cap.test.ts](apps/daemon/tests/prompts/discovery-todo-cap.test.ts)
- [apps/daemon/tests/prompts/system.test.ts](apps/daemon/tests/prompts/system.test.ts)
- [apps/daemon/tests/runtimes/plain-stream.test.ts](apps/daemon/tests/runtimes/plain-stream.test.ts)
- [apps/daemon/tests/runtimes/runs-durable-replay.test.ts](apps/daemon/tests/runtimes/runs-durable-replay.test.ts)
- [apps/daemon/tests/strategies/od-next/coordinator.test.ts](apps/daemon/tests/strategies/od-next/coordinator.test.ts)
- [apps/daemon/tests/system-prompt-template.test.ts](apps/daemon/tests/system-prompt-template.test.ts)
- [apps/web/src/artifacts/strip.ts](apps/web/src/artifacts/strip.ts)
- [apps/web/src/runtime/strategy-question-continuation.ts](apps/web/src/runtime/strategy-question-continuation.ts)
- [apps/web/tests/artifacts/strip.test.ts](apps/web/tests/artifacts/strip.test.ts)
- [apps/web/tests/components/ProjectView.clarification-turn-reattach.test.tsx](apps/web/tests/components/ProjectView.clarification-turn-reattach.test.tsx)
- [apps/web/tests/components/ProjectView.question-task-live-fold.test.tsx](apps/web/tests/components/ProjectView.question-task-live-fold.test.tsx)
- [apps/web/tests/components/ProjectView.question-task-reattach-fold.test.tsx](apps/web/tests/components/ProjectView.question-task-reattach-fold.test.tsx)
- [apps/web/tests/components/ProjectView.run-workspace-identity.test.tsx](apps/web/tests/components/ProjectView.run-workspace-identity.test.tsx)
- [apps/web/tests/components/chat/release023-question-prose-hydration.test.tsx](apps/web/tests/components/chat/release023-question-prose-hydration.test.tsx)
- [apps/web/tests/fixtures/chat/clarification-hydration.json](apps/web/tests/fixtures/chat/clarification-hydration.json)
- [apps/web/tests/fixtures/chat/odnext-clarification-form.json](apps/web/tests/fixtures/chat/odnext-clarification-form.json)
- [apps/web/tests/runtime/strategy-question-continuation.test.ts](apps/web/tests/runtime/strategy-question-continuation.test.ts)
- [mocks/scripts/contract-check.sh](mocks/scripts/contract-check.sh)
- [packages/contracts/src/index.ts](packages/contracts/src/index.ts)
- [packages/contracts/src/plugins/strategy-v2.ts](packages/contracts/src/plugins/strategy-v2.ts)
- [packages/contracts/src/prompts/deck-framework.ts](packages/contracts/src/prompts/deck-framework.ts)
- [packages/contracts/src/prompts/discovery.ts](packages/contracts/src/prompts/discovery.ts)
- [packages/contracts/src/prompts/media-contract.ts](packages/contracts/src/prompts/media-contract.ts)
- [packages/contracts/src/prompts/od-next-strategy.ts](packages/contracts/src/prompts/od-next-strategy.ts)
- [packages/contracts/src/prompts/system.ts](packages/contracts/src/prompts/system.ts)
- [packages/contracts/tests/od-next-prompt-recipe.test.ts](packages/contracts/tests/od-next-prompt-recipe.test.ts)
- [packages/contracts/tests/od-next-strategy-v2.test.ts](packages/contracts/tests/od-next-strategy-v2.test.ts)
- [packages/contracts/tests/system-prompt-api-mode.test.ts](packages/contracts/tests/system-prompt-api-mode.test.ts)
- [packages/contracts/tests/system-prompt.test.ts](packages/contracts/tests/system-prompt.test.ts)
- [plugins/_official/atoms/discovery-question-form/SKILL.md](plugins/_official/atoms/discovery-question-form/SKILL.md)
- [plugins/_official/examples/simple-deck/open-design.json](plugins/_official/examples/simple-deck/open-design.json)
- [plugins/_official/examples/web-prototype/open-design.json](plugins/_official/examples/web-prototype/open-design.json)

</details>



The Prompt Composition Pipeline is the core orchestration subsystem in `apps/daemon/src/prompts/` and `packages/contracts/src/prompts/` responsible for assembling system prompts before delegating tasks to external agent runtimes [apps/daemon/src/prompts/system.ts:1-31](), [packages/contracts/src/prompts/system.ts:1-31](). It coordinates a structured layered stack, multi-turn discovery protocols, design system injections, semantic output conventions, and specialized media contracts to enforce the "anti-AI-slop" quality bar [apps/daemon/src/prompts/system.ts:4-28]().

---

## 1. The Layered Stack Architecture

The pipeline builds the system prompt via `composeSystemPrompt()`, executing a deterministic stack order [apps/daemon/src/prompts/system.ts:32-61](), [packages/contracts/src/prompts/system.ts:32-46](). Higher layers win strict precedence over lower layers, ensuring safety boundaries, locale overrides, and format constraints cannot be subverted by user instructions or skill text [apps/daemon/src/prompts/system.ts:62-64]().

| Layer Index | Component Module | Primary Responsibility |
| :--- | :--- | :--- |
| **Layer 0** | `system.ts` / `core-slim.ts` | Platform contracts, prompt injection resistance, UI locale overrides, and semantic output file naming rules [apps/daemon/src/prompts/system.ts:34-87](). |
| **Layer 1** | `discovery.ts` | Interactive question-form syntax (`<question-form>`), brief routing, and planning workflows [apps/daemon/src/prompts/discovery.ts:25-81](). |
| **Layer 2** | `official-system.ts` | The official designer prompt charter (`OFFICIAL_DESIGNER_PROMPT`), defining senior designer identity and `<artifact>` file emission rules [packages/contracts/src/prompts/system.ts:34-47](). |
| **Layer 3** | Project & Design System | Active brand specifications (`DESIGN.md`), tokens, typography, and spacing rules [apps/daemon/src/prompts/system.ts:10-11](). |
| **Layer 4** | Skill & Framework | Active skill bodies (`SKILL.md`), pre-flight checks, media contracts, and deck frameworks [apps/daemon/src/prompts/system.ts:12-27](). |

### Natural Language Space to Code Entity Bridge: Prompt Stack

The following diagram bridges high-level prompt concepts to their underlying code symbols and modules across the monorepo.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Persona["Senior Designer Identity"]
        NL_Discovery["Interactive Question Forms"]
        NL_Tokens["Brand Design Tokens"]
        NL_Decks["Slide Deck Framework & Navigation"]
    end

    subgraph "Code Entity Space"
        CE_Official["OFFICIAL_DESIGNER_PROMPT\n(packages/contracts/src/prompts/official-system.ts)"]
        CE_Discovery["DISCOVERY_AND_PHILOSOPHY\n(apps/daemon/src/prompts/discovery.ts)"]
        CE_DesignSystem["designSystemBody\n(apps/daemon/src/prompts/system.ts)"]
        CE_Deck["DECK_FRAMEWORK_DIRECTIVE\n(packages/contracts/src/prompts/deck-framework.ts)"]
    end

    NL_Persona --- CE_Official
    NL_Discovery --- CE_Discovery
    NL_Tokens --- CE_DesignSystem
    NL_Decks --- CE_Deck

    CE_Official --> Compose["composeSystemPrompt()\n(apps/daemon/src/prompts/system.ts)"]
    CE_Discovery --> Compose
    CE_DesignSystem --> Compose
    CE_Deck --> Compose

    Compose --> Dispatch["Agent Adapter Execution\n(apps/daemon/src/server.ts)"]

    style Compose stroke-width:2px
```

**Sources:** [apps/daemon/src/prompts/system.ts:1-61](), [packages/contracts/src/prompts/system.ts:32-47](), [apps/daemon/src/prompts/discovery.ts:25-81]().

---

## 2. Discovery and Turn-1 Question Form

The pipeline manages project initialization via interactive markup defined in `discovery.ts` and parsed by `apps/web/src/artifacts/question-form.ts` [apps/daemon/src/prompts/discovery.ts:39-68](), [apps/web/src/artifacts/question-form.ts:1-30]().

### Discovery Protocol & Branching
1. **Material Requirement Rule:** Agents only emit a question form if unresolved answers materially alter the design, format, or content structure [apps/daemon/src/prompts/discovery.ts:39-43]().
2. **Turn-1 Markup:** When triggered, the agent outputs a short prose line followed by a `<question-form id="discovery" title="...">` block containing valid JSON [apps/daemon/src/prompts/discovery.ts:43-68]().
3. **Branching:** If the user selects brand context options like `brand_spec` or `reference_match`, the agent executes file reads and extraction before planning via `TodoWrite` [apps/daemon/src/prompts/discovery.ts:10-13]().

### Semantic Output Filenames and Locale Localization
* **Semantic File Naming:** `SEMANTIC_OUTPUT_FILE_NAMES` prevents agents from defaulting every file to `index.html`, enforcing descriptive names such as `investor-pitch-deck.html` or `refund-ops-dashboard.html` [apps/daemon/src/prompts/system.ts:70-76](), [packages/contracts/src/prompts/system.ts:50-56]().
* **Locale Overrides:** `renderUiLocalePrompt()` inspects the active run locale (e.g., `zh-CN`) and injects translation requirements for all `<question-form>` titles, labels, options, and artifact copy while keeping machine-readable keys intact [apps/daemon/src/prompts/system.ts:89-120](), [packages/contracts/src/prompts/system.ts:78-102]().

**Sources:** [apps/daemon/src/prompts/discovery.ts:25-81](), [apps/web/src/artifacts/question-form.ts:1-50](), [apps/daemon/src/prompts/system.ts:70-120](), [packages/contracts/src/prompts/system.ts:50-102]().

---

## 3. Official Designer Prompt & Core Charter

The base personality of the agent is established by the official designer charter (`OFFICIAL_DESIGNER_PROMPT`), exported from `official-system.ts` [packages/contracts/src/prompts/official-system.ts:34]().

* **Role Boundary:** The agent operates as an expert practitioner collaborating with the user as a manager, prioritizing typography, spatial rhythm, and content hierarchy over generic code generation [apps/daemon/src/prompts/discovery.ts:27-28]().
* **Artifact Boundaries:** Defines how deliverables are encapsulated in canonical HTML files and managed through the file workspace [apps/daemon/src/prompts/discovery.ts:27-28]().
* **Core Slop Resistance:** Enforces strict adherence to design tokens, avoiding default AI gradient blobs, low-contrast text, and unpadded layout containers [apps/daemon/src/prompts/system.ts:34-39]().

**Sources:** [packages/contracts/src/prompts/official-system.ts:34](), [apps/daemon/src/prompts/system.ts:34-39](), [apps/daemon/src/prompts/discovery.ts:27-28]().

---

## 4. Deck Framework and Print Contract

For projects categorized as slide decks (`skillMode === 'deck'` or `metadata.kind === 'deck'`), the pipeline appends the `DECK_FRAMEWORK_DIRECTIVE` from `deck-framework.ts` [apps/daemon/src/prompts/system.ts:17-24]().

* **Fixed Canvas Specification:** Enforces a rigid `1920x1080` coordinate space scaled via CSS to fit viewport boundaries [apps/daemon/src/prompts/deck-framework.ts:1-10](), [packages/contracts/src/prompts/deck-framework.ts:1-10]().
* **Print Stylesheet Contract:** Mandates load-bearing navigation, slide counters, scroll handlers, and print stylesheets required for headless PDF/PPTX stitching [apps/daemon/src/prompts/system.ts:17-21]().
* **Template Precedence:** If an active skill supplies its own seed template (`assets/template.html`), the pipeline defers to that seed and suppresses duplicate skeleton injections [apps/daemon/src/prompts/system.ts:25-27]().

**Sources:** [apps/daemon/src/prompts/system.ts:17-27](), [apps/daemon/src/prompts/deck-framework.ts:1-10](), [packages/contracts/src/prompts/deck-framework.ts:1-10]().

---

## 5. Media Generation Contract

When handling non-web surfaces (images, audio, or video generation), the composition pipeline injects the `MEDIA_GENERATION_CONTRACT` via `media-contract.ts` [apps/daemon/src/prompts/system.ts:42-45](), [packages/contracts/src/prompts/system.ts:40]().

* **Shell Delegation:** Instructs the agent to invoke the `$OD_BIN media generate` CLI subcommand rather than attempting to fabricate binary assets or raw URLs inside HTML deliverables [apps/daemon/src/prompts/media-contract.ts:1-13](), [packages/contracts/src/prompts/media-contract.ts:1-13]().
* **Error Handling & Retry Rules:** Directs agents to handle generation failures and moderation rejections gracefully, translating system diagnostic codes into user-friendly guidance [packages/contracts/tests/system-prompt.test.ts:68-85]().

**Sources:** [apps/daemon/src/prompts/system.ts:42-45](), [packages/contracts/src/prompts/system.ts:40](), [apps/daemon/src/prompts/media-contract.ts:1-13](), [packages/contracts/src/prompts/media-contract.ts:1-13](), [packages/contracts/tests/system-prompt.test.ts:68-85]().

---

## 6. OD-Next Strategy Recipe & Prompts

Advanced execution modes and autonomous strategies rely on the recipes defined in `od-next-strategy.ts` and associated prompt bundles [apps/daemon/src/prompts/system.ts:48-60](), [packages/contracts/src/prompts/system.ts:42-44]().

* **Strategy Request V2:** `composeOdNextStrategyRequestPromptV2()` constructs structured prompt payloads that coordinate multi-step plan execution, task partitioning, and tool authorization limits [apps/daemon/src/prompts/system.ts:48-60](), [packages/contracts/src/prompts/system.ts:42-44](), [packages/contracts/src/prompts/od-next-strategy.ts:1-67]().
* **Execution Profiles:** Maps runtime stream formats (`executionProfileFromStreamFormat`) to appropriate prompt constraints, ensuring token economy and tool parameter compatibility across adapters [apps/daemon/src/prompts/system.ts:48-60]().

**Sources:** [apps/daemon/src/prompts/system.ts:48-60](), [packages/contracts/src/prompts/system.ts:42-44](), [packages/contracts/src/prompts/od-next-strategy.ts:1-67]().

---

## 7. Craft References Injection

The pipeline supports modular injection of universal design rules through skill frontmatter declarations (`od.craft.requires`) [apps/daemon/src/prompts/system.ts:4-16]().

### Natural Language Space to Code Entity Bridge: Craft & Pre-Flight

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Craft["Universal Craft Rules\n(Typography, Contrast, Accessibility)"]
        NL_Preflight["Pre-Flight Asset Verification\n(Layout Checklists, Templates)"]
    end

    subgraph "Code Entity Space"
        CE_Requires["od.craft.requires\n(SKILL.md Frontmatter)"]
        CE_Preflight["renderSharedFramesBlock()\n(apps/daemon/src/prompts/discovery.ts)"]
    end

    NL_Craft --- CE_Requires
    NL_Preflight --> CE_Preflight

    CE_Requires --> Compose["composeSystemPrompt()\n(apps/daemon/src/prompts/system.ts)"]
    CE_Preflight --> Compose

    Compose --> Validate["Pre-Flight File Read Check\n(apps/daemon/tests/prompts/system.test.ts)"]

    style Compose stroke-width:2px
```

* **Pre-Flight File Guidance:** When an active skill references side files (e.g., `references/layouts.md` or `references/checklist.md`), the composer injects pre-flight instructions requiring the agent to read these files via absolute paths before generating code [apps/daemon/src/prompts/system.ts:12-16]().
* **Verification Budget:** Limits visual inspection loops to prevent runaway token consumption (`"One render check is the budget"`) [apps/daemon/tests/prompts/system.test.ts:136-150]().

**Sources:** [apps/daemon/src/prompts/system.ts:4-16](), [apps/daemon/tests/prompts/system.test.ts:128-150]().

---

# Page: Persistence & Run Lifecycle

# Persistence & Run Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/db.ts](apps/daemon/src/db.ts)
- [apps/daemon/src/diagnostics-export.ts](apps/daemon/src/diagnostics-export.ts)
- [apps/daemon/src/library-sync.ts](apps/daemon/src/library-sync.ts)
- [apps/daemon/src/routes/runs.ts](apps/daemon/src/routes/runs.ts)
- [apps/daemon/src/run-artifact-fs.ts](apps/daemon/src/run-artifact-fs.ts)
- [apps/daemon/src/run-failure-classification.ts](apps/daemon/src/run-failure-classification.ts)
- [apps/daemon/src/runtimes/chat-run-messages.ts](apps/daemon/src/runtimes/chat-run-messages.ts)
- [apps/daemon/src/runtimes/chat-run-records.ts](apps/daemon/src/runtimes/chat-run-records.ts)
- [apps/daemon/src/runtimes/claude-stream.ts](apps/daemon/src/runtimes/claude-stream.ts)
- [apps/daemon/src/runtimes/run-artifacts.ts](apps/daemon/src/runtimes/run-artifacts.ts)
- [apps/daemon/src/runtimes/run-lifecycle-analytics.ts](apps/daemon/src/runtimes/run-lifecycle-analytics.ts)
- [apps/daemon/src/runtimes/run-terminal-reconciliation.ts](apps/daemon/src/runtimes/run-terminal-reconciliation.ts)
- [apps/daemon/src/runtimes/runs.ts](apps/daemon/src/runtimes/runs.ts)
- [apps/daemon/src/server.ts](apps/daemon/src/server.ts)
- [apps/daemon/src/services/daemon-health.ts](apps/daemon/src/services/daemon-health.ts)
- [apps/daemon/src/services/run-analytics-lifecycle.ts](apps/daemon/src/services/run-analytics-lifecycle.ts)
- [apps/daemon/src/services/run-failure-evidence.ts](apps/daemon/src/services/run-failure-evidence.ts)
- [apps/daemon/src/storage/db-inspect.ts](apps/daemon/src/storage/db-inspect.ts)
- [apps/daemon/src/storage/run-storage-analytics.ts](apps/daemon/src/storage/run-storage-analytics.ts)
- [apps/daemon/tests/codex-model-capability-preflight.test.ts](apps/daemon/tests/codex-model-capability-preflight.test.ts)
- [apps/daemon/tests/codex-session-resume.test.ts](apps/daemon/tests/codex-session-resume.test.ts)
- [apps/daemon/tests/daemon-health.test.ts](apps/daemon/tests/daemon-health.test.ts)
- [apps/daemon/tests/diagnostics-export.test.ts](apps/daemon/tests/diagnostics-export.test.ts)
- [apps/daemon/tests/headless-runs.test.ts](apps/daemon/tests/headless-runs.test.ts)
- [apps/daemon/tests/observability/task-observation-otlp-exporter.test.ts](apps/daemon/tests/observability/task-observation-otlp-exporter.test.ts)
- [apps/daemon/tests/opencode-session-resume.test.ts](apps/daemon/tests/opencode-session-resume.test.ts)
- [apps/daemon/tests/run-artifact-fs.test.ts](apps/daemon/tests/run-artifact-fs.test.ts)
- [apps/daemon/tests/run-event-truncation-artifact-verdict.test.ts](apps/daemon/tests/run-event-truncation-artifact-verdict.test.ts)
- [apps/daemon/tests/run-failure-admission.test.ts](apps/daemon/tests/run-failure-admission.test.ts)
- [apps/daemon/tests/run-failure-classification.test.ts](apps/daemon/tests/run-failure-classification.test.ts)
- [apps/daemon/tests/run-resume-on-failure.test.ts](apps/daemon/tests/run-resume-on-failure.test.ts)
- [apps/daemon/tests/run-retry-runtime.test.ts](apps/daemon/tests/run-retry-runtime.test.ts)
- [apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts](apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts)
- [apps/daemon/tests/runtimes/run-artifacts.test.ts](apps/daemon/tests/runtimes/run-artifacts.test.ts)
- [apps/daemon/tests/runtimes/run-failure-telemetry-smoke.test.ts](apps/daemon/tests/runtimes/run-failure-telemetry-smoke.test.ts)
- [apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts](apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts)
- [apps/daemon/tests/runtimes/runs.test.ts](apps/daemon/tests/runtimes/runs.test.ts)
- [apps/daemon/tests/services/run-analytics-lifecycle.test.ts](apps/daemon/tests/services/run-analytics-lifecycle.test.ts)
- [packages/contracts/src/analytics/events/result-events.ts](packages/contracts/src/analytics/events/result-events.ts)
- [packages/contracts/src/analytics/events/shared-enums.ts](packages/contracts/src/analytics/events/shared-enums.ts)
- [packages/contracts/src/api/chat.ts](packages/contracts/src/api/chat.ts)
- [packages/contracts/src/sse/chat.ts](packages/contracts/src/sse/chat.ts)
- [packages/contracts/tests/analytics-run-finished-contract.test.ts](packages/contracts/tests/analytics-run-finished-contract.test.ts)
- [packages/contracts/tests/mcp-run-contract.test.ts](packages/contracts/tests/mcp-run-contract.test.ts)
- [packages/diagnostics/src/index.ts](packages/diagnostics/src/index.ts)
- [packages/diagnostics/src/redaction.ts](packages/diagnostics/src/redaction.ts)

</details>



The Open Design (OD) persistence layer and run lifecycle subsystem coordinate to maintain durable project state, track conversation history, manage chat execution runs, classify runtime failures, enforce retry policies, and recover active runs after daemon restarts. This page details the SQLite schema (`db.ts`), the chat run service architecture, failure categorization, terminal reconciliation, transcript export, and the `.od/` runtime directory layout.

---

## The `.od` Runtime Directory Layout

All runtime and project data is stored under a `.od` directory at the project root or configured data directory. This directory remains unversioned.

| Path | Description |
|---|---|
| `.od/app.sqlite` | Primary SQLite database holding projects, conversations, messages, tabs, and run metadata [apps/daemon/src/db.ts:45-58]() |
| `.od/projects/<projectId>/` | The root folder for project files. Acts as the agent's current working directory [apps/daemon/src/projects.ts:73-76]() |
| `.od/uploads/` | Temporary storage for file imports and Claude Design ZIP processing [apps/daemon/src/server.ts:126-127]() |
| `.od/<runId>/state.json` | Durable run state tracking active process trees, model settings, and execution timestamps [apps/daemon/src/runtimes/run-terminal-reconciliation.ts:197-201]() |

Sources: [apps/daemon/src/db.ts:45-58](), [apps/daemon/src/projects.ts:73-76](), [apps/daemon/src/server.ts:126-127](), [apps/daemon/src/runtimes/run-terminal-reconciliation.ts:197-201]()

---

## SQLite Database Schema & Core Tables

The daemon uses a SQLite database opened with Write-Ahead Logging (WAL) and foreign key constraints enabled via `openDatabase()` [apps/daemon/src/db.ts:69-82]().

### Diagram: SQLite Schema Entity Relations

```mermaid
erDiagram
    "projects" ||--o{ "conversations" : "contains"
    "projects" ||--o{ "workspace_projects" : "binds_to_workspace"
    "conversations" ||--o{ "messages" : "contains"
    "conversations" ||--o{ "agent_sessions" : "tracks"
    "messages" ||--o{ "message_agent_events" : "persists_stream"

    "projects" {
        string id PK
        string name
        string skill_id
        string design_system_id
        text metadata_json
        int created_at
        int updated_at
    }

    "workspace_projects" {
        string project_id PK
        string workspace_id
        string visibility
        string resource_state
        int version
    }

    "conversations" {
        string id PK
        string project_id FK
        string title
        string session_mode
        text intent_signals_json
    }

    "messages" {
        string id PK
        string conversation_id FK
        string role
        text content
        text produced_files_json
        int position
    }

    "agent_sessions" {
        string conversation_id PK
        string agent_id PK
        string session_id
        string stable_prompt_hash
    }
```

Sources: [apps/daemon/src/db.ts:91-210]()

---

## Chat Run Records & Lifecycle State Machine

The daemon manages long-running agent execution tasks through `createChatRunService` in `apps/daemon/src/runtimes/runs.ts`. Each run moves through deterministic state transitions from creation to a terminal state (`succeeded`, `failed`, or `canceled`) [apps/daemon/src/runtimes/runs.ts:49-50]().

### Diagram: Run Execution to Code Entity Bridge

```mermaid
stateDiagram-v2
    [*] --> "createChatRunService" : [apps/daemon/src/runtimes/runs.ts]
    "createChatRunService" --> "running" : "spawnAgentProcess()"
    "running" --> "succeeded" : "finishRunSuccess()"
    "running" --> "failed" : "classifyRunFailure()"
    "running" --> "canceled" : "cancelOwnedRuns()"
    "failed" --> "retryable" : "evaluateRetryPolicy()"
    "succeeded" --> [*]
    "canceled" --> [*]
```

Sources: [apps/daemon/src/runtimes/runs.ts:48-50](), [apps/daemon/src/run-failure-classification.ts:53-71]()

---

## Run Failure Classification & Taxonomy

When a run encounters an error, the daemon passes execution logs and status records to `classifyRunFailure` in `apps/daemon/src/run-failure-classification.ts`. This module maps raw exit codes, stderr payloads, and provider exceptions into structured categories [apps/daemon/src/run-failure-classification.ts:174]().

### Diagram: Failure Classification Data Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent Process"
    participant Runtime as "runtimes/runs.ts"
    participant Classifier as "classifyRunFailure [apps/daemon/src/run-failure-classification.ts]"
    participant Telemetry as "Event Payload [packages/contracts/src/analytics/events/result-events.ts]"

    Agent->>Runtime: emit error / exit code
    Runtime->>Classifier: classifyRunFailure({ result, status, errorCode, events })
    Note over Classifier: evaluates stage, mechanism, domain, retryable flag
    Classifier->>Telemetry: return RunFailureClassification object
```

Sources: [apps/daemon/src/run-failure-classification.ts:35-71](), [packages/contracts/src/analytics/events/result-events.ts:60-75]()

---

## Retry Policy & Durable Recovery

Runs that fail with transient errors (such as network timeouts, rate limits, or upstream service unavailabilities) can be re-attempted. The retry policy evaluates whether a given failure category is marked as `retryable` and checks the remaining attempt budget before reinvoking the spawn pipeline [apps/daemon/src/run-failure-classification.ts:65-66](). The `retryFinalResultForRunStatus` function [apps/daemon/src/runtimes/run-lifecycle-analytics.ts:183]() determines the final outcome of a run after considering retries.

Sources: [apps/daemon/src/run-failure-classification.ts:65-66](), [apps/daemon/tests/run-retry-runtime.test.ts:1-50](), [apps/daemon/src/runtimes/run-lifecycle-analytics.ts:183]()

---

## Terminal Reconciliation after Daemon Restart

When the daemon restarts unexpectedly, orphaned runs left in a `running` state on disk are reconciled by `reconcileDurableRunTerminals` in `apps/daemon/src/runtimes/run-terminal-reconciliation.ts`.

- **Scan**: Iterates through `.od/<runId>/state.json` files on startup [apps/daemon/src/runtimes/run-terminal-reconciliation.ts:197-201]().
- **Interruption**: Marks active processes as interrupted, sets terminal integrity status to `reconciled`, and flushes final telemetry events [apps/daemon/src/runtimes/run-terminal-reconciliation.ts:184-191]().

Sources: [apps/daemon/src/runtimes/run-terminal-reconciliation.ts:1-201]()

---

## Transcript Export Pipeline

Conversations and associated run outputs can be exported into portable transcripts using `transcript-export.ts`. This module aggregates messages, tool invocations, and artifact references into structured markdown or JSON formats suitable for external review or agent context injection.

Sources: [apps/daemon/src/diagnostics-export.ts:1-50]()

---

## Message Event Persistence & Buffering

To maintain snappy UI feedback while preventing database locking, assistant message events (text tokens, reasoning deltas, tool calls) are buffered and flushed in batches to SQLite [apps/daemon/src/runtimes/chat-run-messages.ts:182-192]().

- **Buffer Limits**: Flushes occur when `RUN_MESSAGE_EVENT_FLUSH_CHARS` or `RUN_MESSAGE_EVENT_FLUSH_INTERVAL_MS` thresholds are crossed [apps/daemon/src/runtimes/chat-run-messages.ts:74-75]().
- **Persistence**: `persistRunEventToAssistantMessage` writes the transformed records into the `messages` table [apps/daemon/src/runtimes/chat-run-messages.ts:145-156]().

Sources: [apps/daemon/src/runtimes/chat-run-messages.ts:74-192]()

---

# Page: Memory, Routines & Automation

# Memory, Routines & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/connectors/catalog.ts](apps/daemon/src/connectors/catalog.ts)
- [apps/daemon/src/connectors/composio.ts](apps/daemon/src/connectors/composio.ts)
- [apps/daemon/src/connectors/routes.ts](apps/daemon/src/connectors/routes.ts)
- [apps/daemon/src/connectors/service.ts](apps/daemon/src/connectors/service.ts)
- [apps/daemon/src/routines.ts](apps/daemon/src/routines.ts)
- [apps/daemon/src/tools/connectors.ts](apps/daemon/src/tools/connectors.ts)
- [apps/daemon/tests/composio-config.test.ts](apps/daemon/tests/composio-config.test.ts)
- [apps/daemon/tests/connectors-routes.test.ts](apps/daemon/tests/connectors-routes.test.ts)
- [apps/daemon/tests/connectors-service.test.ts](apps/daemon/tests/connectors-service.test.ts)
- [apps/daemon/tests/routine-routes.test.ts](apps/daemon/tests/routine-routes.test.ts)
- [apps/daemon/tests/routine-schedule-claims.test.ts](apps/daemon/tests/routine-schedule-claims.test.ts)
- [apps/daemon/tests/routines.test.ts](apps/daemon/tests/routines.test.ts)
- [apps/web/src/components/ConnectorsBrowser.tsx](apps/web/src/components/ConnectorsBrowser.tsx)
- [apps/web/src/components/MemorySection.tsx](apps/web/src/components/MemorySection.tsx)
- [apps/web/src/components/NewAutomationModal.tsx](apps/web/src/components/NewAutomationModal.tsx)
- [apps/web/src/components/RoutinesSection.tsx](apps/web/src/components/RoutinesSection.tsx)
- [apps/web/src/components/TasksView.tsx](apps/web/src/components/TasksView.tsx)
- [apps/web/src/providers/registry.ts](apps/web/src/providers/registry.ts)
- [apps/web/src/styles/home/tasks.css](apps/web/src/styles/home/tasks.css)
- [apps/web/src/styles/viewer/library.css](apps/web/src/styles/viewer/library.css)
- [apps/web/src/styles/viewer/plugin-rail.css](apps/web/src/styles/viewer/plugin-rail.css)
- [apps/web/tests/components/ChatComposer.slash-popover-layout.test.tsx](apps/web/tests/components/ChatComposer.slash-popover-layout.test.tsx)
- [apps/web/tests/components/ConnectorsBrowser.test.tsx](apps/web/tests/components/ConnectorsBrowser.test.tsx)
- [apps/web/tests/components/EntryView.test.ts](apps/web/tests/components/EntryView.test.ts)
- [apps/web/tests/components/MemorySection.test.tsx](apps/web/tests/components/MemorySection.test.tsx)
- [apps/web/tests/components/NewAutomationModal.project-picker.test.tsx](apps/web/tests/components/NewAutomationModal.project-picker.test.tsx)
- [apps/web/tests/components/RoutinesSection.test.tsx](apps/web/tests/components/RoutinesSection.test.tsx)
- [apps/web/tests/components/TasksView.analytics.test.tsx](apps/web/tests/components/TasksView.analytics.test.tsx)
- [apps/web/tests/components/TasksView.inactive-view.test.tsx](apps/web/tests/components/TasksView.inactive-view.test.tsx)
- [apps/web/tests/components/TasksView.routines.test.tsx](apps/web/tests/components/TasksView.routines.test.tsx)
- [apps/web/tests/components/TasksView.templates.test.tsx](apps/web/tests/components/TasksView.templates.test.tsx)
- [apps/web/tests/hooks/useBrandReadyPrompt.test.tsx](apps/web/tests/hooks/useBrandReadyPrompt.test.tsx)
- [apps/web/tests/providers/registry.test.ts](apps/web/tests/providers/registry.test.ts)
- [apps/web/tests/setup/jsdom-lexical.ts](apps/web/tests/setup/jsdom-lexical.ts)
- [apps/web/vitest.config.ts](apps/web/vitest.config.ts)
- [packages/contracts/src/api/connectors.ts](packages/contracts/src/api/connectors.ts)
- [packages/contracts/src/api/routines.ts](packages/contracts/src/api/routines.ts)
- [packages/contracts/src/examples.ts](packages/contracts/src/examples.ts)

</details>



This page documents the Open Design system's capabilities for persistent memory, scheduled routines, and an expanded automation framework. It details the auto-memory store (filesystem-backed Markdown facts), heuristic and LLM-backed extractions, the Routines subsystem for scheduled agent tasks, and the wider Automation system including ingestion pipelines, built-in templates, and the `TasksView` / `MemorySection` / `RoutinesSection` UI architectures.

---

## 1. Memory System

The Memory system provides a durable, filesystem-backed per-fact store located under `<dataDir>/memory/` that persists facts and preferences authored by or extracted from agents and users. It employs heuristic pattern matching and LLM extraction to ingest structured memory entries into a Markdown-based `MEMORY.md` index.

### 1.1 Implementation & Data Flow

- **Store Layout**: The root directory contains a master `MEMORY.md` file (the index) and individual `<type>_<slug>.md` files for each memory entry [apps/daemon/src/memory.ts:4-6](). Each fact file contains a YAML-like frontmatter block (`name`, `description`, `type`, `source`) followed by the Markdown body [apps/daemon/src/memory.ts:9-16]().
- **Memory Types**: Supported categories include `profile` (singleton user identity), `user`, `feedback`, `project`, `reference`, and `rule` (enforceable design constraints) [apps/web/src/components/MemorySection.tsx:52-59]().
- **Extraction Pipeline**:
    - **Heuristic Extraction**: Detects explicit markers like "remember:" or memory injection requests in chat turns via regex rules.
    - **LLM-Backed Extraction**: A background process that uses a fast model to inspect just-finished turns and identify implicit preferences, user profiles, or role context worth remembering.
    - **Annotation Distiller**: A specialized system prompt used when users leave inline marks (comments, highlights) on artifacts to turn them into durable `feedback` or `rule` entries.
- **Provider Resolution**: The system selects extraction models based on a priority chain: user `.config.json` overrides, current Local CLI binaries, environment variables, or BYOK credentials.
- **UI Components & Panels**: Surfaced via `MemorySection.tsx`, which organizes memories into active filters, `MemoryProfilePanel`, `MemoryHooksPanel`, and click-to-prefill starter templates (`STARTERS`) for quick manual authoring [apps/web/src/components/MemorySection.tsx:41-119]().
- **Event Bus**: A tiny in-process `EventEmitter` named `memoryEvents` broadcasts changes (`upsert`, `delete`, `extract`). The HTTP layer (`/api/memory/events`) forwards these to frontend clients via Server-Sent Events (SSE) for real-time UI updates [apps/daemon/src/memory.ts:54-55]().
- **Connector Integration**: The `MemorySection` also integrates with the `ConnectorsBrowser` to suggest memories from connected applications like Notion, Figma, Linear, Google Drive, GitHub, and Slack [apps/web/src/components/MemorySection.tsx:121-137](). It handles pending connector authorizations and updates the UI based on connector status changes [apps/web/src/components/MemorySection.tsx:142-188]().

### 1.2 Memory Entity Mapping Diagram

Title: "Memory Natural Language Space to Code Entity Space"

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UserPrompt["UserPrompt: 'Always use dark mode for dashboard prototypes'"]
    AssistantReply["AssistantReply: 'Noted, I'll update my design rules.'"]
    Annotation["UserHighlight: 'This font is too small'"]
    ConnectorData["Data from Notion, GitHub, etc."]
  end

  subgraph "CodeEntitySpace"
    LLMExtractor["extractWithLLM() in memory-llm.ts"]
    Distiller["ANNOTATION_SYSTEM_PROMPT in memory-llm.ts"]
    MemoryStore["upsertMemoryEntry() in memory.ts"]
    MemoryIndex["MEMORY.md (listMemoryEntries)"]
    UIComponent["MemorySection.tsx"]
    SSE["memoryEvents (EventEmitter)"]
    ConnectorService["ConnectorService (daemon/connectors/service.ts)"]
    ConnectorsBrowser["ConnectorsBrowser.tsx"]
  end

  UserPrompt --> LLMExtractor
  AssistantReply --> LLMExtractor
  Annotation --> Distiller
  Distiller --> LLMExtractor
  LLMExtractor --> MemoryStore
  MemoryStore --> MemoryIndex
  MemoryStore -->|Emits| SSE
  SSE -->|Stream| UIComponent
  ConnectorData --> ConnectorService
  ConnectorService -->|Suggestions| UIComponent
  UIComponent --> ConnectorsBrowser
```
Sources: [apps/daemon/src/memory.ts:4-55](), [apps/web/src/components/MemorySection.tsx:41-188](), [apps/daemon/src/connectors/service.ts]()

---

## 2. Routines Subsystem

Routines enable multi-instance scheduled agent conversations running autonomously with custom prompts and project targets.

### 2.1 Scheduling & Execution

- **Schedule Kinds**: Supports `hourly` (at N minutes past), `daily`, `weekdays`, and `weekly` (on a specific weekday index) [apps/web/src/components/RoutinesSection.tsx:57-63]().
- **Timezone Awareness**: Uses IANA timezone strings (`listSupportedTimezones()`, `detectLocalTimezone()`) to handle DST transitions correctly. The UI detects local timezones and offers city-based labels via `tzCityLabel()` and `gmtLabel()` [apps/web/src/components/RoutinesSection.tsx:85-143]().
- **Project Targeting**: Routines can be configured to target specific projects (`RoutineProjectTarget`), managing execution isolation per project [apps/web/src/components/RoutinesSection.tsx:6-10]().
- **History**: The system persists `RoutineRun` records in SQLite, tracking `status` (`queued`, `running`, `succeeded`, `failed`), execution summaries, error classification via `localizeRunFailureReason()`, and `nextRunAt` [apps/web/src/components/RoutinesSection.tsx:15-212]().
- **Workspace Scope**: Routines are aware of workspace context, attaching `x-od-workspace-id` and `x-od-workspace-member-id` headers to requests for proper authorization and data isolation [apps/web/src/components/RoutinesSection.tsx:28-51]().

### 2.2 Routine Execution Sequence

Title: "Routine Scheduling & Execution Pipeline"

```mermaid
sequenceDiagram
    participant RoutineSvc as "routines.ts"
    participant DB as "db.ts"
    participant Agent as "agents.ts"

    RoutineSvc->>RoutineSvc: "checkSchedule()"
    RoutineSvc->>DB: "insertRoutineRun(status: 'queued')"
    RoutineSvc->>Agent: "spawnAgent(prompt, targetProjectId)"
    Agent-->>RoutineSvc: "AgentEvents (stream-json)"
    RoutineSvc->>DB: "updateRun(status: 'succeeded', summary)"
    RoutineSvc->>RoutineSvc: "calculateNextRun(schedule)"
```
Sources: [apps/daemon/src/routines.ts:1-5](), [apps/web/src/components/RoutinesSection.tsx:59-212]()

---

## 3. Automation System & TasksView

The expanded Automation system unifies routines, Orbit-style digests, and live artifact refreshers under the `TasksView` UI (`apps/web/src/components/TasksView.tsx`) and `tasks.css` styles [apps/web/src/components/TasksView.tsx:1-3](), [apps/web/src/styles/home/tasks.css:5-94]().

### 3.1 Built-in Automation Templates

Open Design provides built-in templates in `TasksView.tsx` to bootstrap common workflows:

| Template ID | Category | Prompt Focus | Code Reference |
| :--- | :--- | :--- | :--- |
| `memory-refresh` | `memory` | Review recent chats/PRs to extract durable workflow lessons | [apps/web/src/components/TasksView.tsx:78-87]() |
| `design-system-refresh` | `design-system` | Identify patterns for `DESIGN.md` updates from recent revisions | [apps/web/src/components/TasksView.tsx:89-98]() |
| `live-artifact-registry` | `live-artifact` | Audit and update stale live artifacts in place | [apps/web/src/components/TasksView.tsx:100-109]() |
| `orbit-dashboard` | `orbit` | Build a live dashboard of activity from connected tools | [apps/web/src/components/TasksView.tsx:111-120]() |
| `release-notes` | `release` | Draft user-facing release notes covering merged PRs and artifacts | [apps/web/src/components/TasksView.tsx:122-131]() |
| `quality-regression-watch` | `quality` | Compare changes against benchmarks to flag layout/a11y regressions | [apps/web/src/components/TasksView.tsx:133-142]() |

### 3.2 Automation Evolution & Ingestion

The system supports "Automation Evolution Proposals," where the agent suggests new routines or updates to existing ones based on observed user behavior [apps/web/src/components/TasksView.tsx:7-11](). The ingestion pipeline allows these proposals to be reviewed and "crystallized" into active routines via `RoutineRunCrystallizeResponse` [apps/web/src/components/TasksView.tsx:15-16]().

### 3.3 UI Architecture

- **TasksView**: Acts as the primary hub for managing all scheduled agent activities, including Orbit digests and live refreshers, with activation gating via `isActive` [apps/web/src/components/TasksView.tsx:1-72]().
- **NewAutomationModal**: Configures schedule details, selects project targets, and picks templates [apps/web/src/components/TasksView.tsx:27-30]().
- **Styling**: `.automations-view`, `.automations-hero`, and `.automations-metrics` defined in `tasks.css` provide the layout structure [apps/web/src/styles/home/tasks.css:5-94]().

### 3.4 Automation System Architecture

Title: "Automation System Architecture & Data Flow"

```mermaid
graph TD
  subgraph "FrontendSpace"
    TasksView["TasksView.tsx"]
    AutoModal["NewAutomationModal.tsx"]
    TaskStyles["tasks.css"]
    RegistryProvider["registry.ts (fetchRoutines, createRoutine, etc.)"]
  end

  subgraph "DaemonSpace"
    RoutineAPI["routine-routes.ts"]
    RoutineLogic["routines.ts"]
    MemoryLLM["memory-llm.ts"]
    SQLite["db.ts (routines table)"]
    ConnectorService["connectors/service.ts"]
  end

  TasksView --> AutoModal
  AutoModal -->|"POST /api/routines"| RegistryProvider
  RegistryProvider --> RoutineAPI
  RoutineAPI --> RoutineLogic
  RoutineLogic --> SQLite
  RoutineLogic -->|BackgroundExtraction| MemoryLLM
  RoutineLogic -->|Uses| ConnectorService
```
Sources: [apps/web/src/components/TasksView.tsx:1-162](), [apps/web/src/styles/home/tasks.css:5-94](), [apps/web/src/providers/registry.ts:1-4066](), [apps/daemon/src/routines.ts](), [apps/daemon/src/connectors/service.ts]()

---

## 4. Comparison: Orbit vs. Routines

| Feature | Orbit (`orbit.ts`) | Routines (`routines.ts`) |
| :--- | :--- | :--- |
| **Purpose** | Daily activity digest from connectors [apps/web/src/components/TasksView.tsx:146-158](). | General-purpose scheduled agent tasks [apps/web/src/components/RoutinesSection.tsx:57-63](). |
| **Cardinality** | Singleton (one daily digest) [apps/web/src/components/TasksView.tsx:146-158](). | Multi-instance (unlimited routines) [apps/web/src/components/RoutinesSection.tsx:57-190](). |
| **Implementation** | `fallbackOrbitTemplate` [apps/web/src/components/TasksView.tsx:146-158](). | `Routine` contract [apps/web/src/components/RoutinesSection.tsx:4-10](). |
| **Schedule** | Daily (scheduled background job). | Fully customizable (hourly, daily, weekdays, weekly) [apps/web/src/components/RoutinesSection.tsx:57-63](). |

Sources: [apps/web/src/components/TasksView.tsx:146-158](), [apps/web/src/components/RoutinesSection.tsx:4-63]()

---

# Page: Manual Edit Mode

# Manual Edit Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/tests/comment-attachments.test.ts](apps/daemon/tests/comment-attachments.test.ts)
- [apps/web/src/comments.ts](apps/web/src/comments.ts)
- [apps/web/src/components/ManualEditPanel.tsx](apps/web/src/components/ManualEditPanel.tsx)
- [apps/web/src/edit-mode/bridge.ts](apps/web/src/edit-mode/bridge.ts)
- [apps/web/src/edit-mode/source-patches.ts](apps/web/src/edit-mode/source-patches.ts)
- [apps/web/src/edit-mode/types.ts](apps/web/src/edit-mode/types.ts)
- [apps/web/tests/comments.test.ts](apps/web/tests/comments.test.ts)
- [apps/web/tests/components/FileViewer.manual-edit-history.test.tsx](apps/web/tests/components/FileViewer.manual-edit-history.test.tsx)
- [apps/web/tests/components/FileViewer.manual-edit.test.tsx](apps/web/tests/components/FileViewer.manual-edit.test.tsx)
- [apps/web/tests/components/ManualEditPanel.test.tsx](apps/web/tests/components/ManualEditPanel.test.tsx)
- [apps/web/tests/components/manual-edit-kind.test.ts](apps/web/tests/components/manual-edit-kind.test.ts)
- [apps/web/tests/edit-mode/bridge.test.ts](apps/web/tests/edit-mode/bridge.test.ts)
- [packages/contracts/src/api/comments.ts](packages/contracts/src/api/comments.ts)

</details>



Manual Edit Mode is a visual editing subsystem that enables direct manipulation of the DOM and CSS styles of generated artifacts without requiring manual code or prompt editing. It provides a low-code interface bridging AI-generated outputs and pixel-perfect design refinement.

## System Overview & Edit Surfaces

Manual Edit Mode operates across four principal user-facing surfaces managed within the viewer pipeline:

1.  **Preview**: Standard read-only rendering of the artifact (`FileViewer.tsx`).
2.  **Edit**: Interactive UI for selecting DOM elements, editing their properties, and applying patches (`ManualEditPanel.tsx`).
3.  **Tweaks**: A palette to globally edit CSS tokens and design system variables.
4.  **Draw**: A visual annotation overlay (`PreviewDrawOverlay.tsx`) supporting markup with boxes, freehand pen, notes, and image attachments [apps/web/src/comments.ts:56-60]().

The core implementation lives in `apps/web/src/edit-mode/`, consisting of:

*   **bridge.ts**: DOM path annotation and stable ID generation inside the sandboxed iframe [apps/web/src/edit-mode/bridge.ts:1-154]().
*   **source-patches.ts**: Virtual DOM-like patch application to HTML source strings, including a runtime override applier [apps/web/src/edit-mode/source-patches.ts:1-176]().
*   **ManualEditPanel.tsx**: The React editor panel exposing layers, canvas, and property inspectors [apps/web/src/components/ManualEditPanel.tsx:26-92]().
*   **types.ts**: Core data structures for targets, patches, and history [apps/web/src/edit-mode/types.ts:1-128]().

Sources: [apps/web/src/comments.ts:56-60](), [apps/web/src/edit-mode/bridge.ts:1-154](), [apps/web/src/edit-mode/source-patches.ts:1-176](), [apps/web/src/edit-mode/types.ts:1-128](), [apps/web/src/components/ManualEditPanel.tsx:26-92]()

---

## Manual Edit Bridge: DOM Path Annotation (`bridge.ts`)

The core challenge in Manual Edit Mode is mapping UI interactions back to stable DOM targets inside a sandboxed iframe where elements do not expose explicit IDs universally.

### Key Concepts & Mechanisms

*   **Discovery Selector**: A broad CSS selector (`MANUAL_EDIT_DISCOVERY_SELECTOR`) defines meaningful elements considered for editing, including semantic tags and common containers (`main, nav, section, article, aside, header, footer, div, h1–h6, p, a, button, img, ul, ol, li, table, figure, pre, code, strong, span`) [apps/web/src/edit-mode/bridge.ts:1-2]().
*   **Stable ID Generation**: For each element, the bridge attempts to read an explicit `data-od-id` attribute. If absent, it checks `data-od-source-path` or `data-od-runtime-id`. As a fallback, it computes a DOM path ID by walking up the DOM tree and indexing the element's position among siblings, ignoring host-injected nodes—e.g., `path-0-2-1` [apps/web/src/edit-mode/bridge.ts:16-27,33-39]().
*   **Host Node Filtering**: Nodes injected by internal bridges (`[data-od-sandbox-shim]`, `[data-od-edit-bridge]`) are excluded from path computation to avoid shifting indices when tools are active [apps/web/src/edit-mode/bridge.ts:4-12,29-31]().
*   **Text Leaf Classification**: An element is a text leaf if it has visible text and zero element children. This allows for direct text editing while preventing the corruption of nested markup (like `<strong>` tags) which the simple text patcher cannot yet handle safely [apps/web/src/edit-mode/bridge.ts:62-70]().

### Functions

| Function | Responsibility |
| :--- | :--- |
| `manualEditDomPathForElement` | Computes stable path-based ID for an element based on sibling index chain [apps/web/src/edit-mode/bridge.ts:16-27](). |
| `manualEditStableIdForElement` | Returns explicit `data-od-id` or generates a DOM path ID and caches it [apps/web/src/edit-mode/bridge.ts:33-39](). |
| `isMeaningfulManualEditElement` | Filters out tiny elements (under 4x4px) or non-semantic tags [apps/web/src/edit-mode/bridge.ts:41-43](). |
| `manualEditKindForElement` | Classifies element into `'text'`, `'link'`, `'image'`, or `'container'` [apps/web/src/edit-mode/bridge.ts:78-86](). |

### Diagram: Bridge Entities and Natural Language Space Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User Selects Element"]
    end

    subgraph "Code Entity Space"
        EL["Element el"]
        ATTR_ID["data-od-id"]
        ATTR_PATH["data-od-source-path"]
        RUNTIME_ID["data-od-runtime-id"]
        STABLE_FN["manualEditStableIdForElement(el)"]
        PATH_FN["manualEditDomPathForElement(el)"]
        KIND_FN["manualEditKindForElement(el)"]
    end

    UserAction --> EL
    EL --> STABLE_FN
    ATTR_ID -.-> STABLE_FN
    ATTR_PATH -.-> STABLE_FN
    STABLE_FN --> |"Fallback"| PATH_FN
    PATH_FN --> |"Result: path-0-0-1"| RUNTIME_ID
    EL --> KIND_FN
    KIND_FN --> |"Classification"| KIND["ManualEditKind"]
```
Sources: [apps/web/src/edit-mode/bridge.ts:1-86](), [apps/web/src/edit-mode/types.ts:1-15](), [apps/web/tests/edit-mode/bridge.test.ts:23-30]()

---

## Source Patching System (`source-patches.ts`)

To reflect user edits back into source code, the system parses HTML strings and manipulates DOM fragments to apply patches.

### Patch Types (`ManualEditPatch`)

The system supports atomic patches defined in `types.ts` [apps/web/src/edit-mode/types.ts:110-119]():
*   `set-text`: Updates an element's text content.
*   `set-link`: Updates link `href` and text.
*   `set-image`: Updates image `src` and `alt` attributes.
*   `set-style`: Updates partial CSS properties via `ManualEditStyles`.
*   `set-token`: Updates a global CSS token (CSS variable).
*   `remove-element`: Deletes the target node.
*   `set-outer-html`: Replaces the entire element with new markup.

### Patch Application Workflow

1.  **Parse**: The source HTML is parsed into a `Document` object [apps/web/src/edit-mode/source-patches.ts:112-113]().
2.  **Locate**: The target element is found using `findEditableElement`, which queries by ID or path [apps/web/src/edit-mode/source-patches.ts:122-128]().
3.  **Validate**: For `set-text` and `set-link`, the system checks `hasElementChildren(el)`. If nested markup exists, the patch is rejected with an error [apps/web/src/edit-mode/source-patches.ts:131-140]().
4.  **Apply**: The DOM is mutated (`el.textContent = patch.value` or inline style updates) [apps/web/src/edit-mode/source-patches.ts:141-169]().
5.  **Serialize**: The modified DOM is converted back to a string, preserving doctypes [apps/web/src/edit-mode/source-patches.ts:171]().

### Runtime Overrides

The runtime override applier script is injected into the preview, allowing the UI to reflect changes instantly without a full server round-trip by reading a JSON blob from a script tag and applying it via a `MutationObserver` [apps/web/src/edit-mode/source-patches.ts:5-92]().

### Diagram: Patch Application Stack and Code Entity Space

```mermaid
graph TD
    subgraph "Input Space"
        SRC["Raw HTML Source"]
        PATCH["ManualEditPatch"]
    end
    
    subgraph "source-patches.ts Code Entity Space"
        PARSE["parseSource()"]
        FIND["findEditableElement()"]
        VALIDATE["hasElementChildren() Check"]
        APPLY["applyManualEditPatch()"]
        SERIAL["serializeSource()"]
    end
    
    SRC --> PARSE
    PATCH --> APPLY
    PARSE --> FIND
    FIND --> VALIDATE
    VALIDATE --> |"Valid"| APPLY
    APPLY --> SERIAL
    SERIAL --> OUT["Patched HTML Source"]
```
Sources: [apps/web/src/edit-mode/source-patches.ts:109-172](), [apps/web/src/edit-mode/types.ts:110-119]()

---

## ManualEditPanel Component (`ManualEditPanel.tsx`)

The `ManualEditPanel` is a three-region editor facilitating visual property adjustment.

### Component Structure

*   **Content Inspector**: Handles text, link, and image source editing [apps/web/src/components/ManualEditPanel.tsx:167-171]().
*   **Style Inspector**: Exposes typography, layout (Flexbox/Grid), and box model (padding/margin/border) properties [apps/web/src/components/ManualEditPanel.tsx:172-177]().
*   **Page Inspector**: Provides global controls when no specific element is selected [apps/web/src/components/ManualEditPanel.tsx:180-192]().

### Floating Behavior

The panel can be docked or floating. When floating, it includes a drag handle supporting dragging via `startPanelDrag`, which calculates offsets and clamps the panel within the parent container [apps/web/src/components/ManualEditPanel.tsx:140-169]().

### Diagram: UI Interaction to Patch Flow

```mermaid
graph LR
    subgraph "ManualEditPanel.tsx"
        UI_INPUT["Typography Input fontSize"]
        DRAFT_CHANGE["onDraftChange()"]
        STYLE_CHANGE["onStyleChange()"]
    end

    subgraph "FileViewer State"
        HIST["ManualEditHistoryEntry"]
        SAVE["Debounced Save to Daemon"]
    end

    UI_INPUT --> DRAFT_CHANGE
    DRAFT_CHANGE --> STYLE_CHANGE
    STYLE_CHANGE --> HIST
    HIST --> SAVE
```
Sources: [apps/web/src/components/ManualEditPanel.tsx:68-71](), [apps/web/src/edit-mode/types.ts:121-128](), [apps/web/tests/components/ManualEditPanel.test.tsx:145-147]()

---

## Undo/Redo History, Persistence & Keyboard Guards

History is managed through `ManualEditHistoryEntry` objects, capturing `beforeSource` and `afterSource` for every operation [apps/web/src/edit-mode/types.ts:121-128]().

*   **Debounced Saving**: Style changes are debounced to avoid excessive API calls during slider interactions [apps/web/tests/components/FileViewer.manual-edit.test.tsx:143-170]().
*   **Mode Switching**: Switching to Draw Mode or changing files triggers an immediate flush of pending style snapshots to ensure data consistency [apps/web/tests/components/FileViewer.manual-edit-history.test.tsx:148-150]().
*   **Keyboard Guard**: A specialized script (`buildManualEditKeyboardGuard`) is injected into the iframe to block host-level hotkeys (like Undo/Redo) while a text element is actively being edited, preventing accidental history navigation during typing [apps/web/src/edit-mode/bridge.ts:88-154]().

Sources: [apps/web/src/edit-mode/bridge.ts:88-154](), [apps/web/src/edit-mode/types.ts:121-128](), [apps/web/tests/components/FileViewer.manual-edit.test.tsx:143-170](), [apps/web/tests/components/FileViewer.manual-edit-history.test.tsx:148-150]()

---

# Page: Team Workspace & Collaboration

# Team Workspace & Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRIVACY.md](PRIVACY.md)
- [apps/daemon/src/collab/hub-events-subscriber.ts](apps/daemon/src/collab/hub-events-subscriber.ts)
- [apps/daemon/src/collab/vela-workspace-context.ts](apps/daemon/src/collab/vela-workspace-context.ts)
- [apps/daemon/src/http/api-failure-journal.ts](apps/daemon/src/http/api-failure-journal.ts)
- [apps/daemon/src/integrations/vela-billing.ts](apps/daemon/src/integrations/vela-billing.ts)
- [apps/daemon/src/integrations/vela-command.ts](apps/daemon/src/integrations/vela-command.ts)
- [apps/daemon/src/integrations/vela-wallet.ts](apps/daemon/src/integrations/vela-wallet.ts)
- [apps/daemon/src/integrations/vela.ts](apps/daemon/src/integrations/vela.ts)
- [apps/daemon/src/media/vela.ts](apps/daemon/src/media/vela.ts)
- [apps/daemon/src/routes/collab-context.ts](apps/daemon/src/routes/collab-context.ts)
- [apps/daemon/src/routes/vela.ts](apps/daemon/src/routes/vela.ts)
- [apps/daemon/src/services/diagnostics-environment.ts](apps/daemon/src/services/diagnostics-environment.ts)
- [apps/daemon/src/services/diagnostics-evidence.ts](apps/daemon/src/services/diagnostics-evidence.ts)
- [apps/daemon/tests/collab-cli.test.ts](apps/daemon/tests/collab-cli.test.ts)
- [apps/daemon/tests/collab-context-routes.test.ts](apps/daemon/tests/collab-context-routes.test.ts)
- [apps/daemon/tests/collab-workspace-events-route.test.ts](apps/daemon/tests/collab-workspace-events-route.test.ts)
- [apps/daemon/tests/collab/hub-events-subscriber.test.ts](apps/daemon/tests/collab/hub-events-subscriber.test.ts)
- [apps/daemon/tests/integrations/vela-command.test.ts](apps/daemon/tests/integrations/vela-command.test.ts)
- [apps/daemon/tests/integrations/vela-wallet.test.ts](apps/daemon/tests/integrations/vela-wallet.test.ts)
- [apps/daemon/tests/integrations/vela.routes.test.ts](apps/daemon/tests/integrations/vela.routes.test.ts)
- [apps/daemon/tests/message-center-cli.test.ts](apps/daemon/tests/message-center-cli.test.ts)
- [apps/daemon/tests/prompts/media-contract-mirror.test.ts](apps/daemon/tests/prompts/media-contract-mirror.test.ts)
- [apps/daemon/tests/services/diagnostics-evidence.test.ts](apps/daemon/tests/services/diagnostics-evidence.test.ts)
- [apps/daemon/tests/vela-billing-preflight.test.ts](apps/daemon/tests/vela-billing-preflight.test.ts)
- [apps/daemon/tests/vela-billing.test.ts](apps/daemon/tests/vela-billing.test.ts)
- [apps/daemon/tests/vela-media-safety-error.test.ts](apps/daemon/tests/vela-media-safety-error.test.ts)
- [apps/daemon/tests/vela-media-safety-process.test.ts](apps/daemon/tests/vela-media-safety-process.test.ts)
- [apps/daemon/tests/vela-workspace-context.test.ts](apps/daemon/tests/vela-workspace-context.test.ts)
- [apps/daemon/tests/workspace-context-authority-server-wiring.test.ts](apps/daemon/tests/workspace-context-authority-server-wiring.test.ts)
- [apps/web/src/analytics/amr-attribution.ts](apps/web/src/analytics/amr-attribution.ts)
- [apps/web/src/collab/useWorkspaceContext.ts](apps/web/src/collab/useWorkspaceContext.ts)
- [apps/web/src/components/GoPlanSunsetDialog.module.css](apps/web/src/components/GoPlanSunsetDialog.module.css)
- [apps/web/src/components/GoPlanSunsetDialog.tsx](apps/web/src/components/GoPlanSunsetDialog.tsx)
- [apps/web/src/components/MessageCenter.module.css](apps/web/src/components/MessageCenter.module.css)
- [apps/web/src/components/MessageCenter.tsx](apps/web/src/components/MessageCenter.tsx)
- [apps/web/src/message-center-client.ts](apps/web/src/message-center-client.ts)
- [apps/web/src/runtime/amr-balance-gate.ts](apps/web/src/runtime/amr-balance-gate.ts)
- [apps/web/src/runtime/amr-unlimited-models.ts](apps/web/src/runtime/amr-unlimited-models.ts)
- [apps/web/tests/analytics/amr-attribution.test.ts](apps/web/tests/analytics/amr-attribution.test.ts)
- [apps/web/tests/components/EntryNavRail.credits-zero-balance.test.tsx](apps/web/tests/components/EntryNavRail.credits-zero-balance.test.tsx)
- [apps/web/tests/components/EntryNavRail.message-center-entry.test.tsx](apps/web/tests/components/EntryNavRail.message-center-entry.test.tsx)
- [apps/web/tests/components/EntryShell.amr-pending-handoff.test.tsx](apps/web/tests/components/EntryShell.amr-pending-handoff.test.tsx)
- [apps/web/tests/components/GoPlanSunsetDialog.test.tsx](apps/web/tests/components/GoPlanSunsetDialog.test.tsx)
- [apps/web/tests/components/MessageCenter.test.tsx](apps/web/tests/components/MessageCenter.test.tsx)
- [apps/web/tests/components/home-hero/PlaceholderCarousel.paused.test.tsx](apps/web/tests/components/home-hero/PlaceholderCarousel.paused.test.tsx)
- [apps/web/tests/message-center-client.test.ts](apps/web/tests/message-center-client.test.ts)
- [apps/web/tests/runtime/amr-balance-gate.test.ts](apps/web/tests/runtime/amr-balance-gate.test.ts)
- [apps/web/tests/runtime/amr-unlimited-models.plan-tier.test.ts](apps/web/tests/runtime/amr-unlimited-models.plan-tier.test.ts)
- [apps/web/tests/styles/go-plan-sunset-dialog.test.ts](apps/web/tests/styles/go-plan-sunset-dialog.test.ts)
- [apps/web/tests/useWorkspaceBilling.scope.test.tsx](apps/web/tests/useWorkspaceBilling.scope.test.tsx)
- [e2e/ui/home-amr-pending.test.ts](e2e/ui/home-amr-pending.test.ts)
- [packages/contracts/src/api/amrWallet.ts](packages/contracts/src/api/amrWallet.ts)
- [packages/contracts/src/api/collab.ts](packages/contracts/src/api/collab.ts)
- [packages/contracts/src/sse/collab.ts](packages/contracts/src/sse/collab.ts)

</details>



The Team Workspace and Collaboration subsystem enables multi-user workflows by transitioning Open Design from a single-user local tool to a cloud-synced platform. This is achieved through integration with the **Vela Cloud (AMR)** backend, providing project mirroring, real-time presence, invites, workspace billing, the MessageCenter inbox, and strict authority gating across the web client and local daemon.

---

## 1. Workspace Scope Model & Authority Gating

Open Design distinguishes between **Personal** and **Team** workspace scopes. The workspace scope determines whether operations, asset reads, and agent runs occur locally within an isolated folder or are mirrored and synchronized against a cloud team hub.

### Context and Identity Models
Identity and workspace boundaries are managed via `WorkspaceCollabContext` [packages/contracts/src/api/collab.ts](), which encapsulates member roles, billing states, seat summaries, and permissions. When agent tools execute inside a project, the daemon injects precise workspace credentials into the child process environment via `createOpenDesignToolEnv` [apps/daemon/tests/runtimes/agent-runtime-env.test.ts:18-33]():

- **Bound Runs**: Injects `OD_WORKSPACE_ID` and `OD_WORKSPACE_MEMBER_ID` to bind background tool executions to a specific team context.
- **Unbound/Local Runs**: Explicitly clears ambient identity keys (`OD_WORKSPACE_ID = ''`) when a project is unbound, preventing privilege or data leakage across personal boundaries [apps/daemon/tests/runtimes/agent-runtime-env.test.ts:34-42]().

The `useWorkspaceContext` hook [apps/web/src/collab/useWorkspaceContext.ts:1-157]() provides a shared, single read of the workspace context for the navigation shell, ensuring all workspace surfaces consume the same authoritative data. This context includes `WorkspaceCollabContext` for detailed information and `WorkspaceResourceReadIdentity` [apps/web/src/collab/useWorkspaceContext.ts:38-40]() for read-only operations while the full context loads.

### Natural Language Space to Code Entity Space: Workspace Scoping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TeamWorkspaceContext"]
        B["PersonalDraftsScope"]
        C["AgentToolExecution"]
        D["WorkspaceIdentityForReads"]
    end

    subgraph "CodeEntitySpace"
        E["WorkspaceCollabContext @packages/contracts/src/api/collab.ts"]
        F["createOpenDesignToolEnv @apps/daemon/tests/runtimes/agent-runtime-env.test.ts:18-33"]
        G["workspaceIdentityCacheKey @apps/web/src/collab/workspace-identity.ts:67-69"]
        H["useWorkspaceContext @apps/web/src/collab/useWorkspaceContext.ts"]
        I["WorkspaceResourceReadIdentity @apps/web/src/collab/useWorkspaceContext.ts:38-40"]
        J["workspaceResourceReadContext @apps/web/src/collab/useWorkspaceContext.ts:95-102"]
    end

    A --> E
    A --> H
    B --> G
    C --> F
    D --> I
    D --> J
```
Sources: [apps/daemon/tests/runtimes/agent-runtime-env.test.ts:18-55](), [apps/web/src/collab/workspace-identity.ts:67-69](), [apps/web/src/collab/useWorkspaceContext.ts:1-157]()

---

## 2. Vela Cloud Integration & Routes

The daemon exposes a robust set of integration endpoints under `/api/integrations/vela/*` [apps/daemon/src/routes/vela.ts:1-60]() that interface directly with the Vela CLI, manage cloud sessions, and proxy upstream API requests (`AMR_API_PROXY_PREFIX`, `VELA_MESSAGE_CENTER_PREFIX`) [apps/daemon/src/routes/vela.ts:77-79]().

### Key Integration Routes & Handlers
- **Status & Login**: `/api/integrations/vela/status`, `/login`, and `/logout` mirror the developer's local `~/.amr/config.json` state and coordinate authentication subprocess lifecycles (`spawnVelaLoginWithFallback`) [apps/daemon/tests/integrations/vela.routes.test.ts:1-13]() and [apps/daemon/src/integrations/vela.ts:49](). The `registerVelaRoutes` function [apps/daemon/src/routes/vela.ts:41]() handles these routes.
- **Live Account Probing**: `/status` implements a bounded live account wait (`VELA_STATUS_LIVE_ACCOUNT_WAIT_MS = 1_200`) [apps/daemon/src/routes/vela.ts:140]() to fetch billing summaries without holding HTTP response threads hostage when the Vela subprocess is slow [apps/daemon/src/routes/vela.ts:123-140](). The `raceVelaLiveAccountFetch` function [apps/daemon/src/routes/vela.ts:153-179]() manages this race condition.
- **Upstream Proxy**: Secure HTTP proxying maps client calls to `https://amr-api.open-design.ai` [apps/daemon/src/routes/vela.ts:80]() while stripping hop-by-hop headers [apps/daemon/src/routes/vela.ts:81-91]().

Sources: [apps/daemon/src/routes/vela.ts:1-193](), [apps/daemon/tests/integrations/vela.routes.test.ts:1-181](), [apps/daemon/src/integrations/vela.ts:49]()

---

## 3. Project Sharing & Mirroring

Collaboration relies on a synchronization model where Vela Cloud is the source of truth, the local daemon acts as a cache and proxy, and the React frontend (`apps/web`) renders user interfaces via components like `RecentProjectsStrip` and `DesignsTab`.

### Project Navigation & Filtering
- **DesignsTab (`[apps/web/src/components/DesignsTab.tsx:126-138]()`)**: Provides dual sub-tabs (`recent` vs `yours`) and supports grid and kanban layout modes, persisting view preferences to `od:designs:view` [apps/web/src/components/DesignsTab.tsx:60-61]().
- **RecentProjectsStrip (`[apps/web/src/components/RecentProjectsStrip.tsx:95-149]()`)**: Renders horizontal project cards with Creator attribution (`"{creator}创建"`) and design system badges (`DESIGN_SYSTEM_TAG_LABEL = 'Design System'`) [apps/web/src/components/RecentProjectsStrip.tsx:156-157]().
- **Materialization**: When a user opens a shared remote project, the daemon downloads missing assets into the `.od/` directory, while cards show loading spinners (`openingProjectId`) to prevent redundant duplicate pulls [apps/web/src/components/RecentProjectsStrip.tsx:137-141]().

Sources: [apps/web/src/components/RecentProjectsStrip.tsx:95-149](), [apps/web/src/components/DesignsTab.tsx:126-198]()

---

## 4. Collab SSE Two-Hop Push & Presence

Real-time workspace state synchronization uses a two-hop push mechanism connecting cloud SSE events down to local daemon relays and client-side invalidation handlers.

### Collaboration Two-Hop Push Flow
```mermaid
sequenceDiagram
    participant V as VelaCloudBackend
    participant D as LocalDaemon @apps/daemon/src/routes/vela.ts
    participant W as WebFrontend @apps/web/src/collab/workspace-events.ts

    V->>D: SSE: project_updated (vela-mirror)
    D->>D: team-mirror-materializer.ts (Sync Files)
    D->>W: SSE: team_projects_changed (via useWorkspaceInvalidation)
    W->>D: GET /api/projects (with x-od-workspace-id)
    D-->>W: UpdatedProjectList
    W->>W: notifyTeamProjectsChanged()
```
The `useWorkspaceInvalidation` hook [apps/web/src/collab/workspace-events.ts]() subscribes to SSE events from the daemon, specifically `team_projects_changed`, to trigger refreshes of project data in the frontend. This ensures that changes originating from the Vela Cloud backend are reflected in the client with minimal latency.

Sources: [apps/web/src/components/RecentProjectsStrip.tsx:36-40](), [apps/daemon/src/routes/vela.ts:1-60](), [apps/web/src/collab/workspace-events.ts]()

---

## 5. MessageCenter & Notifications

The `MessageCenter` component [apps/web/src/components/MessageCenter.tsx:66-77]() provides a unified inbox for system updates, product releases, and targeted account notices (e.g., the Go Plan sunset announcements) [apps/web/tests/components/MessageCenter.test.tsx:66-79]().

### Implementation Mechanics (`[apps/web/src/message-center-client.ts:3-16]()`)
- **Audience Separation**: Supports both `global` and `targeted` audience types. Targeted messages with matching `messageKey` prefixes (such as `GO_PLAN_SUNSET_MESSAGE_KEY_PREFIX`) [apps/web/src/message-center-client.ts:24]() trigger strict, blocking modal dialogs (`GoPlanSunsetDialog`) [apps/web/src/components/GoPlanSunsetDialog.tsx]() that require user acknowledgement [apps/web/src/message-center-client.ts:26-34]() & [apps/web/tests/components/MessageCenter.test.tsx:80-103]().
- **Dual-State Sync**: Pulls messages through either account-scoped proxies (`ACCOUNT_PROXY = '/api/integrations/vela/message-center'`) or anonymous localStorage-backed fallbacks (`ANONYMOUS_PROXY = '/api/integrations/vela/message-center-public'`) depending on active login status [apps/web/src/message-center-client.ts:42-43]() & [apps/web/tests/components/MessageCenter.test.tsx:124-141]().
- **Write Authority Separation**: Distinguishes between read-only display fetches and write-authority checks (`isAmrLoggedIn`) [apps/web/src/message-center-client.ts:112-121]() to ensure read receipts correctly target cloud accounts rather than anonymous local storage buffers [apps/web/src/message-center-client.ts:92-101]().

### Natural Language Space to Code Entity Space: Message Center & Inbox Routing
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MessageCenterInboxUI"]
        B["TargetedAnnouncementModal"]
        C["ReadReceiptSync"]
        D["AnonymousMessageStorage"]
    end

    subgraph "CodeEntitySpace"
        E["MessageCenter @apps/web/src/components/MessageCenter.tsx:66-77"]
        F["pullMessageCenter @apps/web/src/message-center-client.ts:123-155"]
        G["findGoPlanSunsetMessage @apps/web/src/message-center-client.ts:26-34"]
        H["markAccountMessageRead @apps/web/src/message-center-client.ts:158-161"]
        I["GoPlanSunsetDialog @apps/web/src/components/GoPlanSunsetDialog.tsx"]
        J["readAnonymousMessages @apps/web/src/message-center-client.ts:57-59"]
        K["writeAnonymousState @apps/web/src/message-center-client.ts:65-71"]
    end

    A --> E
    E --> F
    B --> G
    B --> I
    C --> H
    D --> J
    D --> K
```
Sources: [apps/web/src/components/MessageCenter.tsx:66-77](), [apps/web/src/message-center-client.ts:3-162](), [apps/web/tests/components/MessageCenter.test.tsx:66-103](), [apps/web/src/components/GoPlanSunsetDialog.tsx]()

---

## 6. Workspace Billing & Seat Management

Workspace subscription tiers and credit allowances are enforced by runtime billing resolution helpers.

- **Tier Resolution**: The `planUnlimitedTier` helper [apps/web/src/runtime/amr-unlimited-models.ts:17-24]() inspects raw plan identifiers by tokenizing hyphen/underscore segments rather than fragile substring matching, preventing false positives (e.g., distinguishing team workspace tiers from personal plans) [apps/web/src/runtime/amr-unlimited-models.ts:1-24]().
- **Balance Gating**: The `amrWalletBalanceInsufficient` function [apps/web/src/runtime/amr-balance-gate.ts:113-118]() determines if a user's wallet balance is at or below the hard-block threshold (`AMR_HARD_BLOCK_BALANCE_USD = 0`) [apps/web/src/runtime/amr-balance-gate.ts:11](). This check is crucial for preventing runs when funds are insufficient. The `amrBalanceGateScopeForWorkspaceContext` [apps/web/src/runtime/amr-balance-gate.ts:70-85]() and `amrBalanceGateScopesMatch` [apps/web/src/runtime/amr-balance-gate.ts:87-97]() functions ensure that billing checks are performed against the correct workspace and member identity.
- **Seat Allocation**: Seat limits and available member slots are synchronized via `useWorkspaceBilling` and rendered through entry-point invite dialog components [apps/web/src/components/RecentProjectsStrip.tsx:37-45]().

Sources: [apps/web/src/runtime/amr-unlimited-models.ts:1-24](), [apps/web/src/components/RecentProjectsStrip.tsx:37-45](), [apps/web/src/runtime/amr-balance-gate.ts:1-118](), [apps/web/tests/runtime/amr-balance-gate.test.ts:1-160]()

---

# Page: AMR Cloud Runtime & Billing

# AMR Cloud Runtime & Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/scripts/verify-amr-real-vela.mjs](apps/daemon/scripts/verify-amr-real-vela.mjs)
- [apps/daemon/src/integrations/vela-console-origin.ts](apps/daemon/src/integrations/vela-console-origin.ts)
- [apps/daemon/src/integrations/vela-wallet.ts](apps/daemon/src/integrations/vela-wallet.ts)
- [apps/daemon/src/runtimes/defs/amr.ts](apps/daemon/src/runtimes/defs/amr.ts)
- [apps/daemon/tests/amr-acp-integration.test.ts](apps/daemon/tests/amr-acp-integration.test.ts)
- [apps/daemon/tests/fixtures/fake-vela.mjs](apps/daemon/tests/fixtures/fake-vela.mjs)
- [apps/daemon/tests/integrations/vela-wallet.test.ts](apps/daemon/tests/integrations/vela-wallet.test.ts)
- [apps/daemon/tests/vela-console-origin.test.ts](apps/daemon/tests/vela-console-origin.test.ts)
- [apps/web/src/campaigns/go-plan-content.ts](apps/web/src/campaigns/go-plan-content.ts)
- [apps/web/src/campaigns/go-plan.ts](apps/web/src/campaigns/go-plan.ts)
- [apps/web/src/collab/useWorkspaceContext.ts](apps/web/src/collab/useWorkspaceContext.ts)
- [apps/web/src/components/AmrLoginPill.tsx](apps/web/src/components/AmrLoginPill.tsx)
- [apps/web/src/components/AvatarMenu.tsx](apps/web/src/components/AvatarMenu.tsx)
- [apps/web/src/components/DeepSeekV4FlashCampaign.module.css](apps/web/src/components/DeepSeekV4FlashCampaign.module.css)
- [apps/web/src/components/DeepSeekV4FlashCampaign.tsx](apps/web/src/components/DeepSeekV4FlashCampaign.tsx)
- [apps/web/src/components/InlineModelSwitcher.tsx](apps/web/src/components/InlineModelSwitcher.tsx)
- [apps/web/src/components/ProductionCampaignModal.tsx](apps/web/src/components/ProductionCampaignModal.tsx)
- [apps/web/src/components/modelCapabilityTags.ts](apps/web/src/components/modelCapabilityTags.ts)
- [apps/web/src/components/modelOptions.tsx](apps/web/src/components/modelOptions.tsx)
- [apps/web/src/components/pickerSelectionAnchor.ts](apps/web/src/components/pickerSelectionAnchor.ts)
- [apps/web/src/components/touchpoint-lifecycle.ts](apps/web/src/components/touchpoint-lifecycle.ts)
- [apps/web/src/runtime/amr-balance-gate.ts](apps/web/src/runtime/amr-balance-gate.ts)
- [apps/web/src/runtime/amr-guidance.ts](apps/web/src/runtime/amr-guidance.ts)
- [apps/web/src/runtime/amr-unlimited-models.ts](apps/web/src/runtime/amr-unlimited-models.ts)
- [apps/web/tests/campaigns/deepseek-v4-flash-modal.test.tsx](apps/web/tests/campaigns/deepseek-v4-flash-modal.test.tsx)
- [apps/web/tests/campaigns/deepseek-v4-flash-ui-contract.test.ts](apps/web/tests/campaigns/deepseek-v4-flash-ui-contract.test.ts)
- [apps/web/tests/campaigns/deepseek-v4-flash.test.ts](apps/web/tests/campaigns/deepseek-v4-flash.test.ts)
- [apps/web/tests/campaigns/go-plan.test.ts](apps/web/tests/campaigns/go-plan.test.ts)
- [apps/web/tests/components/AmrLoginPill.test.tsx](apps/web/tests/components/AmrLoginPill.test.tsx)
- [apps/web/tests/components/App.onboarding-amr-e2e.test.tsx](apps/web/tests/components/App.onboarding-amr-e2e.test.tsx)
- [apps/web/tests/components/AvatarMenu.test.tsx](apps/web/tests/components/AvatarMenu.test.tsx)
- [apps/web/tests/components/ChatPane.conversation-title.test.tsx](apps/web/tests/components/ChatPane.conversation-title.test.tsx)
- [apps/web/tests/components/EntryNavRail.credits-zero-balance.test.tsx](apps/web/tests/components/EntryNavRail.credits-zero-balance.test.tsx)
- [apps/web/tests/components/EntryShell.amr-pending-handoff.test.tsx](apps/web/tests/components/EntryShell.amr-pending-handoff.test.tsx)
- [apps/web/tests/components/InlineModelSwitcher.compact-model-click.test.tsx](apps/web/tests/components/InlineModelSwitcher.compact-model-click.test.tsx)
- [apps/web/tests/components/InlineModelSwitcher.test.tsx](apps/web/tests/components/InlineModelSwitcher.test.tsx)
- [apps/web/tests/components/ModelPickerSelectionAnchor.test.tsx](apps/web/tests/components/ModelPickerSelectionAnchor.test.tsx)
- [apps/web/tests/components/ProductionCampaignModal.test.tsx](apps/web/tests/components/ProductionCampaignModal.test.tsx)
- [apps/web/tests/components/ProjectView.reattach-restore.test.tsx](apps/web/tests/components/ProjectView.reattach-restore.test.tsx)
- [apps/web/tests/components/modelCapabilityTags.test.ts](apps/web/tests/components/modelCapabilityTags.test.ts)
- [apps/web/tests/components/modelOptions.test.tsx](apps/web/tests/components/modelOptions.test.tsx)
- [apps/web/tests/runtime/amr-balance-gate.test.ts](apps/web/tests/runtime/amr-balance-gate.test.ts)
- [apps/web/tests/runtime/amr-guidance.test.ts](apps/web/tests/runtime/amr-guidance.test.ts)
- [apps/web/tests/runtime/amr-plans-console-deeplink.test.ts](apps/web/tests/runtime/amr-plans-console-deeplink.test.ts)
- [apps/web/tests/runtime/amr-unlimited-models.plan-tier.test.ts](apps/web/tests/runtime/amr-unlimited-models.plan-tier.test.ts)
- [apps/web/tests/styles/model-option-lock-layout.test.ts](apps/web/tests/styles/model-option-lock-layout.test.ts)
- [apps/web/tests/useWorkspaceBilling.scope.test.tsx](apps/web/tests/useWorkspaceBilling.scope.test.tsx)
- [e2e/ui/home-amr-pending.test.ts](e2e/ui/home-amr-pending.test.ts)
- [mocks/README.md](mocks/README.md)
- [mocks/bin/vela](mocks/bin/vela)
- [mocks/lib/format-gemini.mjs](mocks/lib/format-gemini.mjs)
- [mocks/lib/format-kimi.mjs](mocks/lib/format-kimi.mjs)
- [mocks/mock-agent.mjs](mocks/mock-agent.mjs)
- [mocks/scripts/smoke-test.sh](mocks/scripts/smoke-test.sh)
- [packages/contracts/src/api/amrWallet.ts](packages/contracts/src/api/amrWallet.ts)
- [specs/change/20260601-amr-model-loading-cache/spec.md](specs/change/20260601-amr-model-loading-cache/spec.md)

</details>



This page documents the technical architecture of the AMR (OpenDesign Cloud) runtime, covering its agent definition and model normalization pipeline, session state machine and login pill integration, wallet balance gating, unlimited plan tier resolution, model capability option handling, guidance routing, and campaign upgrade surfaces.

---

## 1. AMR Runtime & Agent Definition

The AMR runtime delegates the agent loop to the `vela` CLI running in ACP (Agent Client Protocol) stdio mode (`vela agent run`). The runtime definition is registered in `apps/daemon/src/runtimes/defs/amr.ts` [apps/daemon/src/runtimes/defs/amr.ts:26-33]().

Because remote upstream catalogs print raw public identifiers (e.g., `public_model_deepseek_v3_2`), the daemon boundaries normalize these strings into canonical link-facing slugs (`deepseek-v3.2`) before passing them to ACP `session/set_model` calls [apps/daemon/src/runtimes/defs/amr.ts:43-47]().

```typescript
export function normalizeVelaModelId(rawId: string): string | null {
  const trimmed = rawId.trim();
  if (!trimmed) return null;
  const withoutProvider = trimmed.startsWith('vela/')
    ? trimmed.slice('vela/'.length)
    : trimmed;
  const withoutPrefix = withoutProvider.startsWith('public_model_')
    ? withoutProvider.slice('public_model_'.length)
    : withoutProvider;
  if (!withoutPrefix) return null;
  // ... maps known versions to canonical slugs
  return withoutPrefix.replace(/_/g, '-');
}
```
[apps/daemon/src/runtimes/defs/amr.ts:48-67]()

Catalog parsing is handled by `parseVelaModels` and `parseVelaModelJson`, which parse stdout from `vela models` or `vela model list --format json`, filtering out non-chat capabilities and sorting options according to `PREFERRED_AMR_CHAT_MODEL_ORDER` [apps/daemon/src/runtimes/defs/amr.ts:12-15, 116-165]().

### Diagram: AMR Agent Invocation and Model Normalization Pipeline

```mermaid
graph TD
    A["vela models / CLI Output"] -->|parseVelaModels [apps/daemon/src/runtimes/defs/amr.ts:116-129]| B["parseVelaModelJson [apps/daemon/src/runtimes/defs/amr.ts:132-165]"]
    B --> C["normalizeVelaModelId [apps/daemon/src/runtimes/defs/amr.ts:48-67]"]
    C -->|Canonical Slug| D{"isVelaChatCapableModelId [apps/daemon/src/runtimes/defs/amr.ts:101-114] Filter"}
    D --> E["orderAmrChatModels [apps/daemon/src/runtimes/defs/amr.ts:689-701]"]
    E --> F["RuntimeModelOption[]"]

    subgraph "Code Entities"
        C -->|Defined in| G["apps/daemon/src/runtimes/defs/amr.ts"]
        E -->|Defined in| G
    end
```
Sources: `apps/daemon/src/runtimes/defs/amr.ts` [apps/daemon/src/runtimes/defs/amr.ts:1-171]()

---

## 2. Login Pill & Session States

Authentication for AMR is driven by the device-authorization flow initiated by the `vela` CLI. The frontend manages session state and status polling via `AmrLoginPill` and `AmrAccountControl` components (`apps/web/src/components/AmrLoginPill.tsx`) [apps/web/src/components/AmrLoginPill.tsx:43-75]().

The component polls the daemon endpoint `/api/integrations/vela/status` to synchronize subprocess login completion. The supported account states are:
- `signed-out`: Renders a sign-in action button.
- `signing-in`: Renders a loading indicator along with the activation deep link and user verification code (if browser opening fails) [apps/web/src/components/AmrLoginPill.tsx:143-144, 165-170]().
- `signed-in`: Displays the authenticated user email and profile scope [apps/web/src/components/AmrLoginPill.tsx:163-164]().
- `error`: Surfaces daemon-provided error messages [apps/web/src/components/AmrLoginPill.tsx:161-162]().

To prevent unwanted side-effects, click and key propagation on the login pill are explicitly intercepted so that clicking sign-in does not trigger selection changes on parent agent cards [apps/web/src/components/AmrLoginPill.tsx:145-146]().

Sources: `apps/web/src/components/AmrLoginPill.tsx` [apps/web/src/components/AmrLoginPill.tsx:1-213]()

---

## 3. Wallet Balance Snapshots & Balance Gating

Wallet balances and recharge thresholds are managed via backend integration modules (`apps/daemon/src/integrations/vela-wallet.ts` [apps/daemon/src/integrations/vela-wallet.ts:1-1]() and `packages/contracts/src/api/amrWallet.ts` [packages/contracts/src/api/amrWallet.ts:1-1]()).

When users execute requests against metered models, the daemon inspects wallet credits and active subscription states. If balance checks fail or usage thresholds are breached, execution guards intercept the run and surface specific failure classification actions. The `ProjectView` component, for instance, fetches the AMR wallet snapshot (`fetchAmrWalletSnapshot`) when a run fails due to `AMR_INSUFFICIENT_BALANCE` to determine if an upgrade card should be displayed [apps/web/tests/components/ProjectView.reattach-restore.test.tsx:73-76]().

The `workspaceBillingBalanceUsd` function [apps/web/src/collab/useWorkspaceContext.ts:199-201]() and `useWorkspaceBillingResponse` hook [apps/web/src/collab/useWorkspaceContext.ts:202-204]() are used to retrieve and react to billing information, including the current wallet balance. This information is crucial for client-side gating of features or displaying upgrade prompts.

Sources: `apps/daemon/src/integrations/vela-wallet.ts` [apps/daemon/src/integrations/vela-wallet.ts:1-1](), `packages/contracts/src/api/amrWallet.ts` [packages/contracts/src/api/amrWallet.ts:1-1](), `apps/web/tests/components/ProjectView.reattach-restore.test.tsx` [apps/web/tests/components/ProjectView.reattach-restore.test.tsx:73-76](), `apps/web/src/collab/useWorkspaceContext.ts` [apps/web/src/collab/useWorkspaceContext.ts:199-204]()

---

## 4. Unlimited Model Plan Tiers

Personal Coding Plan tiers are resolved via `planUnlimitedTier` (`apps/web/src/runtime/amr-unlimited-models.ts`) [apps/web/src/runtime/amr-unlimited-models.ts:24]().

The module identifies the tier hierarchy by inspecting segmented raw billing responses:

```typescript
export type PlanUnlimitedTier = 'go' | 'plus' | 'pro' | 'max';

const TIER_ORDER: readonly PlanUnlimitedTier[] = ['max', 'pro', 'plus', 'go'];

export function planUnlimitedTier(
  rawTier: string | null | undefined,
): PlanUnlimitedTier | null {
  const normalized = normalize(rawTier);
  if (!normalized) return null;
  const segments = new Set(normalized.split(/[_\-\s]+/).filter(Boolean));
  if (segments.has('team')) return null;
  return TIER_ORDER.find((tier) => segments.has(tier)) ?? null;
}
```
[apps/web/src/runtime/amr-unlimited-models.ts:5-24]()

### Team Plan Exclusion
Team plans are explicitly excluded from unlimited personal tier privileges. Although paid, team workspaces record usage through the `coding_plan` billing mode with membership constraints that prevent zero-charge calls, treating `team_basic` as a seats-only model (`monthly_credits_per_seat = 0`) [apps/web/src/runtime/amr-unlimited-models.ts:17-24]().

Sources: `apps/web/src/runtime/amr-unlimited-models.ts` [apps/web/src/runtime/amr-unlimited-models.ts:1-24]()

---

## 5. Model Options, Capability Tags & Grouping

Model dropdowns and selection pickers are powered by `apps/web/src/components/modelOptions.tsx` [apps/web/src/components/modelOptions.tsx:1-189]() and helper modules like `modelCapabilityTags.ts`.

Models are categorized and grouped by vendor company using `groupModelsByCompany` [apps/web/src/components/modelOptions.tsx:137-151]():

```typescript
export function modelCompany(id: string): { key: string; name: string } {
  const slash = id.indexOf('/');
  const key = (slash > 0 ? id.slice(0, slash) : id.split('-')[0] ?? id).toLowerCase();
  const name = MODEL_COMPANY_NAMES[key] ?? (key ? key.charAt(0).toUpperCase() + key.slice(1) : id);
  return { key, name };
}
```
[apps/web/src/components/modelOptions.tsx:98-103]()

`SearchableModelSelect` supports filtering, sorting by availability (`orderModelOptionsByAvailability` [apps/web/src/components/modelOptions.tsx:62-72]()), and handling disabled options through explicit upgrade call-outs (`onDisabledOptionUpgrade` [apps/web/src/components/modelOptions.tsx:173-196]()) when users lack the requisite plan tier. The `InlineModelSwitcher` [apps/web/src/components/InlineModelSwitcher.tsx:177-190]() and `AvatarMenu` [apps/web/src/components/AvatarMenu.tsx:56-59]() components utilize these model options and capabilities.

Sources: `apps/web/src/components/modelOptions.tsx` [apps/web/src/components/modelOptions.tsx:1-189](), `apps/web/src/components/InlineModelSwitcher.tsx` [apps/web/src/components/InlineModelSwitcher.tsx:177-190](), `apps/web/src/components/AvatarMenu.tsx` [apps/web/src/components/AvatarMenu.tsx:56-59]()

---

## 6. AMR Guidance & Console URL Resolution

Navigation to account management, plan upgrades, and auto-recharge configurations is coordinated by `apps/web/src/runtime/amr-guidance.ts` [apps/web/src/runtime/amr-guidance.ts:1-1]().

Console URLs are resolved dynamically based on the active runtime profile (`prod`, `test`, `feature-test`, `local`) and injected runtime origins (`OD_VELA_WEB_URL`) [apps/web/src/runtime/amr-guidance.ts:91-125]().

```typescript
export const AMR_CONSOLE_UPGRADE_INTENT = 'plan';
export const AMR_CONSOLE_AUTO_RECHARGE_INTENT = 'auto-recharge';

export function amrConsoleUrlForWorkspace(
  profile: string | null | undefined,
  workspaceId: string | null | undefined,
): string | null {
  const ws = workspaceId?.trim();
  if (!ws) return null;
  const base = amrConsoleUrlForProfile(profile, runtimeAmrConsoleOrigin);
  return `${base}${base.includes('?') ? '&' : '?'}workspaceId=${encodeURIComponent(ws)}`;
}
```
[apps/web/src/runtime/amr-guidance.ts:61-80, 107-113]()

### Diagram: AMR Console URL and Upgrade Routing Flow

```mermaid
graph TD
    A["Workspace / Run Failure Event"] -->|amrPlansUrlForWorkspace [apps/web/src/runtime/amr-guidance.ts:140-147]| B["amrConsoleUrlForProfile [apps/web/src/runtime/amr-guidance.ts:127-135]"]
    B -->|Check Profile & Runtime Origin| C{"Profile Type"}
    C -->|prod| D["https://open-design.ai/cloud/dashboard"]
    C -->|test/local| E["Runtime Origin / Mock Host"]
    D --> F["Append ?source=open_design & workspaceId & billing=plan"]
    E --> F
    F --> G["Browser Redirect to AMR Console"]

    subgraph "Code Entities"
      B -->|Defined in| H["apps/web/src/runtime/amr-guidance.ts"]
      A -->|Used by| I["apps/web/src/components/ChatPane.tsx"]
    end
```
Sources: `apps/web/src/runtime/amr-guidance.ts` [apps/web/src/runtime/amr-guidance.ts:1-136]()

---

## 7. Campaign & Upgrade Surfaces

Promotional campaigns (such as the DeepSeek V4 Flash campaign) are orchestrated via `apps/web/src/components/DeepSeekV4FlashCampaign.tsx` [apps/web/src/components/DeepSeekV4FlashCampaign.tsx:1-8]() and corresponding campaign rule definitions (`apps/web/src/campaigns/deepseek-v4-flash.ts`).

### Key Mechanisms:
- **Audience Gating**: Differentiates between `paid` subscribers and `unpaid` users to render tailored upgrade CTAs or direct model-switching triggers. This is managed by `useDeepSeekV4FlashCampaignVisibility` [apps/web/src/components/InlineModelSwitcher.tsx:101]() which determines if the campaign is visible based on user's plan and billing permissions.
- **Frequency Control**: Uses `localStorage` keyed on campaign identifiers (`open-design:campaign-seen:<campaignId>`) to ensure the modal appears exactly once per window, failing closed if storage is inaccessible [apps/web/src/components/DeepSeekV4FlashCampaign.tsx:102-121]().
- **Workbench State Integration**: The paid "Use now" action invokes `onUseCampaignModel`, directly updating workbench configurations (`agentId: 'amr'`, `modelId: 'deepseek-v4-flash'`) and pulsing the composer chip without forcing redundant model picker interactions [apps/web/tests/campaigns/deepseek-v4-flash-modal.test.tsx:76-117]().
- **Billing Permission Gating**: The AMR upgrade entry point is gated on the user's `canManageBilling` permission within their workspace context, ensuring that only authorized users can act on upgrade prompts [apps/web/src/components/InlineModelSwitcher.tsx:198-201](), [apps/web/src/components/AvatarMenu.tsx:110-112]().

Sources: `apps/web/src/components/DeepSeekV4FlashCampaign.tsx` [apps/web/src/components/DeepSeekV4FlashCampaign.tsx:1-191](), `apps/web/tests/campaigns/deepseek-v4-flash-modal.test.tsx` [apps/web/tests/campaigns/deepseek-v4-flash-modal.test.tsx:1-179](), `apps/web/src/components/InlineModelSwitcher.tsx` [apps/web/src/components/InlineModelSwitcher.tsx:101, 198-201](), `apps/web/src/components/AvatarMenu.tsx` [apps/web/src/components/AvatarMenu.tsx:110-112]()

---

# Page: Agent Adapters

# Agent Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/agent-session-resume.ts](apps/daemon/src/agent-session-resume.ts)
- [apps/daemon/src/agents.ts](apps/daemon/src/agents.ts)
- [apps/daemon/src/analytics.ts](apps/daemon/src/analytics.ts)
- [apps/daemon/src/observability/run-terminal-lifecycle.ts](apps/daemon/src/observability/run-terminal-lifecycle.ts)
- [apps/daemon/src/run-retry-policy.ts](apps/daemon/src/run-retry-policy.ts)
- [apps/daemon/src/runtimes/defs/atomcode.ts](apps/daemon/src/runtimes/defs/atomcode.ts)
- [apps/daemon/src/runtimes/defs/grok-build.ts](apps/daemon/src/runtimes/defs/grok-build.ts)
- [apps/daemon/src/runtimes/env.ts](apps/daemon/src/runtimes/env.ts)
- [apps/daemon/src/runtimes/executables.ts](apps/daemon/src/runtimes/executables.ts)
- [apps/daemon/src/runtimes/launch.ts](apps/daemon/src/runtimes/launch.ts)
- [apps/daemon/src/runtimes/metadata.ts](apps/daemon/src/runtimes/metadata.ts)
- [apps/daemon/src/runtimes/prompt-budget.ts](apps/daemon/src/runtimes/prompt-budget.ts)
- [apps/daemon/src/runtimes/prompt-file.ts](apps/daemon/src/runtimes/prompt-file.ts)
- [apps/daemon/src/runtimes/registry.ts](apps/daemon/src/runtimes/registry.ts)
- [apps/daemon/src/runtimes/terminal-control.ts](apps/daemon/src/runtimes/terminal-control.ts)
- [apps/daemon/tests/agent-session-resume.test.ts](apps/daemon/tests/agent-session-resume.test.ts)
- [apps/daemon/tests/amr-session-resume.test.ts](apps/daemon/tests/amr-session-resume.test.ts)
- [apps/daemon/tests/analytics-env.test.ts](apps/daemon/tests/analytics-env.test.ts)
- [apps/daemon/tests/fixtures/fake-vela-continuation.ts](apps/daemon/tests/fixtures/fake-vela-continuation.ts)
- [apps/daemon/tests/observability/run-terminal-lifecycle.test.ts](apps/daemon/tests/observability/run-terminal-lifecycle.test.ts)
- [apps/daemon/tests/run-retry-policy.test.ts](apps/daemon/tests/run-retry-policy.test.ts)
- [apps/daemon/tests/runtimes/atomcode.test.ts](apps/daemon/tests/runtimes/atomcode.test.ts)
- [apps/daemon/tests/runtimes/env-and-detection.test.ts](apps/daemon/tests/runtimes/env-and-detection.test.ts)
- [apps/daemon/tests/runtimes/executables.test.ts](apps/daemon/tests/runtimes/executables.test.ts)
- [apps/daemon/tests/runtimes/helpers/test-helpers.ts](apps/daemon/tests/runtimes/helpers/test-helpers.ts)
- [apps/daemon/tests/runtimes/launch.test.ts](apps/daemon/tests/runtimes/launch.test.ts)
- [apps/daemon/tests/runtimes/open-design-amr-trace-env.test.ts](apps/daemon/tests/runtimes/open-design-amr-trace-env.test.ts)
- [apps/daemon/tests/runtimes/prompt-budget.test.ts](apps/daemon/tests/runtimes/prompt-budget.test.ts)
- [apps/daemon/tests/runtimes/prompt-file.test.ts](apps/daemon/tests/runtimes/prompt-file.test.ts)
- [apps/daemon/tests/runtimes/terminal-control.test.ts](apps/daemon/tests/runtimes/terminal-control.test.ts)
- [docs/agent-adapters.md](docs/agent-adapters.md)

</details>



The Agent Adapter layer is the core abstraction that allows Open Design (OD) to remain agent-agnostic. Instead of implementing an internal agentic loop, OD delegates the **entire agent loop**—model calls, tool use, context management, permission handling, and file operations—to external CLI tools installed on the user's machine. This delegation is managed primarily through the `apps/daemon/src/agents.ts` module [apps/daemon/src/agents.ts:2-15]().

The daemon’s responsibilities center on detecting these agent CLIs, translating OD’s structured prompt stack (consisting of Skills and Design Systems) into a compatible format, injecting required files or environment variables, and parsing the output streams to stream the agent’s response back into the web UI for real-time rendering. This approach leverages existing best-in-class agent implementations rather than reimplementing their complex logic [docs/agent-adapters.md:5-9]().

---

### Delegation Model

OD treats the agent adapter as a collaborative teammate with access to the project’s working directory (filesystem). At the start of a generation turn, the daemon spawns the chosen CLI binary with the current working directory rooted in the artifact folder, where `DESIGN.md`, `SKILL.md`, and associated asset directories reside. This model ensures the agent can read and write files directly, enabling powerful tooling scenarios like surgical edits and skill-based workflows.

#### System-Level Execution Flow

```mermaid
graph TD
    subgraph "Frontend_React"
        UI["UI"] -- "POST /api/runs" --> Daemon["Daemon"]
    end

    subgraph "Daemon_Layer"
        Daemon["Daemon (apps/daemon/src/server.ts)"] -- "detectAgents(), getAgentDef()" --> AgentRegistry["AgentRegistry (apps/daemon/src/runtimes/registry.ts)"]
        AgentRegistry -- "spawnEnvForAgent(), resolveAgentExecutable()" --> Spawn["Spawn (child_process.spawn)"]
        Spawn -- "Runs CLI with cwd -> project artifact dir" --> AgentCLI["AgentCLI (e.g., 'claude', 'codex')"]

        subgraph "Stream_Parsing_And_Protocols"
            AgentCLI -- "Stream output (e.g., 'claude-stream-json')" --> Parser["Parser (e.g., claude-stream.ts)"]
            Parser -- "Parsed AgentEvent objects" --> Daemon
        end

        Daemon -- "SSE events" --> UI
    end

    subgraph "Filesystem_CWD"
        AgentCLI -- "fs:read" --> SkillFiles["SkillFiles (SKILL.md)"]
        AgentCLI -- "fs:read" --> DesignFiles["DesignFiles (DESIGN.md)"]
        AgentCLI -- "fs:write" --> GeneratedArtifacts["GeneratedArtifacts"]
    end
```

Sources: [apps/daemon/src/agents.ts:2-15](), [docs/agent-adapters.md:5-9](), [apps/daemon/src/runtimes/registry.ts:80-82](), [apps/daemon/src/runtimes/env.ts:103-109]()

The above flow reflects how the natural language space (user input, skill prompts) is translated and streamed into code artifacts and filesystem changes—bridging language with code entities. For example, the `getAgentDef` call [apps/daemon/src/runtimes/registry.ts:90-91]() assists in binding the logical agent selection UI to CLI executable location and capabilities.

---

### Detection Strategy

Detecting which code-agent CLIs a user has installed is fundamental to providing a smooth experience. The daemon performs parallel detection runs on startup using the following signals:

1.  **PATH Scan:** Check system `PATH` plus well-known user toolchain directories (`~/.local/bin`, Homebrew, etc.) for known binaries using `resolveOnPath` [apps/daemon/src/runtimes/executables.ts:160-161]().
2.  **Binary Environment Overrides:** Detect explicit binary paths via environment variables such as `CLAUDE_BIN`, `CODEX_BIN`, or `CURSOR_AGENT_BIN` to allow custom binary location overrides [apps/daemon/src/runtimes/executables.ts:16-40]().
3.  **Local Profiles File:** Scan the user’s `~/.open-design/agents.local.json` file for custom agent profiles to enable user-controlled configuration via `readLocalAgentProfileDefs` [apps/daemon/src/runtimes/registry.ts:70-74]().

Detection marks whether the CLI is fully available and authenticated (e.g., presence of config directories and API keys), or if authentication is missing, prompting the user accordingly via specific auth guidance.

#### Detection Process Diagram

```mermaid
graph LR
    subgraph "Daemon_Detection_Logic (apps/daemon/src/runtimes/detection.ts)"
        Detect["detectAgents()"] -- "Checks PATH (process.env.PATH)" --> PathScan["resolveOnPath() (apps/daemon/src/runtimes/executables.ts)"]
        PathScan -- "CLI binaries found" --> AgentRegistry["AGENT_DEFS (apps/daemon/src/runtimes/registry.ts)"]
        Detect -- "Checks Environment Variables" --> EnvOverride["agentBinEnvKey() (apps/daemon/src/runtimes/executables.ts)"]
        Detect -- "Checks Local Profiles" --> LocalProfiles["readLocalAgentProfileDefs() (apps/daemon/src/runtimes/registry.ts)"]
    end

    EnvOverride -- "Overrides PATH lookup for specific agent" --> AgentRegistry
    LocalProfiles -- "Adds user-defined RuntimeAgentDef" --> AgentRegistry

    AgentRegistry -- "Provides RuntimeAgentDef" --> DetectedAgentDefs["DetectedAgentDefs (apps/daemon/src/runtimes/types.ts)"]
```

Sources: [apps/daemon/src/agents.ts:7-12](), [apps/daemon/src/runtimes/registry.ts:70-74](), [docs/agent-adapters.md:109-125](), [apps/daemon/src/runtimes/executables.ts:16-40](), [apps/daemon/src/runtimes/executables.ts:160-161]()

---

### Capability-Driven UI Degradation Model

Each agent adapter declares its feature capabilities via the `RuntimeAgentDef` data spec [docs/agent-adapters.md:34-67](), enabling the OD UI and daemon to adapt gracefully:

| Capability | Description | UI / Behavior Impact |
| :--- | :--- | :--- |
| `promptViaStdin` | Supports receiving the prompt through standard input [docs/agent-adapters.md:56]() | Enables multi-turn tool result injection without respawning |
| `promptViaFile` | Reads the composed prompt from a daemon-created temp file [docs/agent-adapters.md:57]() | Avoids OS-level `ARG_MAX` command line length limits |
| `streamFormat` | Declares the wire format (e.g., `claude-stream-json`, `acp-json-rpc`) [docs/agent-adapters.md:53]() | Determines which stream parser is attached to the process |
| `listModels` | Provides a command to discover available models dynamically [docs/agent-adapters.md:63]() | Populates the "Model" dropdown in Settings with live options |
| `authProbe` | Commands to check if the agent is logged in [docs/agent-adapters.md:62]() | Triggers "Login Required" UI states with specific guidance |

This infrastructure supports adapting the daemon-agent interaction and frontend rendering dynamically based on which CLI and adapter is active. For example, `spawnEnvForAgent` [apps/daemon/src/runtimes/env.ts:103-109]() ensures that environment-specific requirements (like Trae CLI cache directories or Claude Code API keys) are correctly injected into the child process.

Sources: [docs/agent-adapters.md:34-67](), [apps/daemon/src/runtimes/env.ts:103-109](), [apps/daemon/tests/runtimes/env-and-detection.test.ts:17-70]()

---

### Child Pages

For in-depth details on specific agent adapters and related components, see:

-   **[Adapter Catalog & Detection](#3.1)** — Runtime definitions in `apps/daemon/src/runtimes/defs/` (claude, codex, opencode, byok-opencode, cursor-agent, amr/vela, kimi, trae-cli, antigravity, grok-build, atomcode, pi, deepseek-harness, etc.), registry, executables/PATH detection, version policy, buildArgs, launch env, prompt budget.
-   **[Stream Protocols & Session Resume](#3.2)** — claude-stream-json parsing, structured stream tests, ACP JSON-RPC session handling and stdio MCP, agent session resume and stall/timeout classification, run diagnostics, and the web SSE provider.
-   **[Artifact Linting (Anti-Slop) & Craft Rules](#3.3)** — The grep-style anti-AI-slop linter and the craft/ reference library (typography, color, animation discipline, state coverage, accessibility baseline, RTL) and how skills opt in via od.craft.requires.
-   **[Mock Agents & Replay Harness](#3.4)** — The mocks/ replay-based mock CLI corpus: mock-agent.mjs, bin/ shims per agent, golden recordings, format libs, smoke and contract-check scripts, OD_MOCKS_TRACE, and use in daemon tests and local dev.

Sources: [apps/daemon/src/agents.ts:1-31](), [docs/agent-adapters.md:1-125](), [apps/daemon/src/runtimes/registry.ts:1-82](), [apps/daemon/src/runtimes/env.ts:1-400](), [apps/daemon/src/agent-session-resume.ts:1-528](), [apps/daemon/tests/agent-session-resume.test.ts:1-834](), [apps/daemon/src/run-retry-policy.ts:1-280](), [apps/daemon/tests/run-retry-policy.test.ts:1-516]()

---

# Page: Adapter Catalog & Detection

# Adapter Catalog & Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/analytics.ts](apps/daemon/src/analytics.ts)
- [apps/daemon/src/observability/run-terminal-lifecycle.ts](apps/daemon/src/observability/run-terminal-lifecycle.ts)
- [apps/daemon/src/runtimes/byok-opencode.ts](apps/daemon/src/runtimes/byok-opencode.ts)
- [apps/daemon/src/runtimes/defs/antigravity.ts](apps/daemon/src/runtimes/defs/antigravity.ts)
- [apps/daemon/src/runtimes/defs/atomcode.ts](apps/daemon/src/runtimes/defs/atomcode.ts)
- [apps/daemon/src/runtimes/defs/byok-opencode.ts](apps/daemon/src/runtimes/defs/byok-opencode.ts)
- [apps/daemon/src/runtimes/defs/codex.ts](apps/daemon/src/runtimes/defs/codex.ts)
- [apps/daemon/src/runtimes/defs/cursor-agent.ts](apps/daemon/src/runtimes/defs/cursor-agent.ts)
- [apps/daemon/src/runtimes/defs/grok-build.ts](apps/daemon/src/runtimes/defs/grok-build.ts)
- [apps/daemon/src/runtimes/defs/opencode.ts](apps/daemon/src/runtimes/defs/opencode.ts)
- [apps/daemon/src/runtimes/detection.ts](apps/daemon/src/runtimes/detection.ts)
- [apps/daemon/src/runtimes/diagnostics.ts](apps/daemon/src/runtimes/diagnostics.ts)
- [apps/daemon/src/runtimes/env.ts](apps/daemon/src/runtimes/env.ts)
- [apps/daemon/src/runtimes/executables.ts](apps/daemon/src/runtimes/executables.ts)
- [apps/daemon/src/runtimes/launch.ts](apps/daemon/src/runtimes/launch.ts)
- [apps/daemon/src/runtimes/local-profiles.ts](apps/daemon/src/runtimes/local-profiles.ts)
- [apps/daemon/src/runtimes/metadata.ts](apps/daemon/src/runtimes/metadata.ts)
- [apps/daemon/src/runtimes/opencode-permissions.ts](apps/daemon/src/runtimes/opencode-permissions.ts)
- [apps/daemon/src/runtimes/prompt-budget.ts](apps/daemon/src/runtimes/prompt-budget.ts)
- [apps/daemon/src/runtimes/prompt-file.ts](apps/daemon/src/runtimes/prompt-file.ts)
- [apps/daemon/src/runtimes/registry.ts](apps/daemon/src/runtimes/registry.ts)
- [apps/daemon/src/runtimes/terminal-control.ts](apps/daemon/src/runtimes/terminal-control.ts)
- [apps/daemon/src/runtimes/terminal-launch.ts](apps/daemon/src/runtimes/terminal-launch.ts)
- [apps/daemon/src/runtimes/types.ts](apps/daemon/src/runtimes/types.ts)
- [apps/daemon/tests/analytics-env.test.ts](apps/daemon/tests/analytics-env.test.ts)
- [apps/daemon/tests/chat-route.test.ts](apps/daemon/tests/chat-route.test.ts)
- [apps/daemon/tests/observability/run-terminal-lifecycle.test.ts](apps/daemon/tests/observability/run-terminal-lifecycle.test.ts)
- [apps/daemon/tests/runtimes/agent-args.test.ts](apps/daemon/tests/runtimes/agent-args.test.ts)
- [apps/daemon/tests/runtimes/antigravity-model-lock.test.ts](apps/daemon/tests/runtimes/antigravity-model-lock.test.ts)
- [apps/daemon/tests/runtimes/atomcode.test.ts](apps/daemon/tests/runtimes/atomcode.test.ts)
- [apps/daemon/tests/runtimes/byok-opencode.test.ts](apps/daemon/tests/runtimes/byok-opencode.test.ts)
- [apps/daemon/tests/runtimes/codex-resume-args.test.ts](apps/daemon/tests/runtimes/codex-resume-args.test.ts)
- [apps/daemon/tests/runtimes/detection-resilience.test.ts](apps/daemon/tests/runtimes/detection-resilience.test.ts)
- [apps/daemon/tests/runtimes/env-and-detection.test.ts](apps/daemon/tests/runtimes/env-and-detection.test.ts)
- [apps/daemon/tests/runtimes/executables.test.ts](apps/daemon/tests/runtimes/executables.test.ts)
- [apps/daemon/tests/runtimes/helpers/test-helpers.ts](apps/daemon/tests/runtimes/helpers/test-helpers.ts)
- [apps/daemon/tests/runtimes/launch.test.ts](apps/daemon/tests/runtimes/launch.test.ts)
- [apps/daemon/tests/runtimes/open-design-amr-trace-env.test.ts](apps/daemon/tests/runtimes/open-design-amr-trace-env.test.ts)
- [apps/daemon/tests/runtimes/probe-ghost-cli.test.ts](apps/daemon/tests/runtimes/probe-ghost-cli.test.ts)
- [apps/daemon/tests/runtimes/prompt-budget.test.ts](apps/daemon/tests/runtimes/prompt-budget.test.ts)
- [apps/daemon/tests/runtimes/prompt-file.test.ts](apps/daemon/tests/runtimes/prompt-file.test.ts)
- [apps/daemon/tests/runtimes/registry-and-args.test.ts](apps/daemon/tests/runtimes/registry-and-args.test.ts)
- [apps/daemon/tests/runtimes/terminal-control.test.ts](apps/daemon/tests/runtimes/terminal-control.test.ts)
- [apps/web/src/components/byok/preflight.ts](apps/web/src/components/byok/preflight.ts)
- [design-systems/_schema/AGENTS.md](design-systems/_schema/AGENTS.md)
- [design-systems/_schema/manifest.schema.ts](design-systems/_schema/manifest.schema.ts)
- [packages/contracts/esbuild.config.mjs](packages/contracts/esbuild.config.mjs)
- [packages/contracts/src/api/registry.ts](packages/contracts/src/api/registry.ts)
- [packages/contracts/tests/package-runtime.test.ts](packages/contracts/tests/package-runtime.test.ts)
- [scripts/check-design-system-manifests.ts](scripts/check-design-system-manifests.ts)

</details>



The Adapter layer serves as the core integration tier of Open Design (OD). Rather than implementing an internal agentic loop for model orchestration, tool usage, and context management, OD delegates the entire agent lifecycle to external CLI-based agent tools installed on the host system [docs/agent-adapters.md:5-9](). The daemon bridges these tools by detecting available binaries, configuring execution environments via `spawnEnvForAgent()`, and translating streams back into frontend-compatible events [apps/daemon/src/runtimes/env.ts:30-36]().

---

## Detection Strategy & Executable Resolution

Agent detection executes at daemon startup by evaluating adapter definitions in parallel [apps/daemon/src/runtimes/detection.ts:25-30](). Resolution relies on two primary mechanisms:
1. **PATH Binary Scan:** Searches system `PATH` entries alongside well-known toolchain directories using `resolveAgentExecutable()` and `resolveAllOnPath()` [apps/daemon/src/runtimes/executables.ts:138-161]().
2. **Version Probing:** Invokes binaries using their configured `versionArgs` (e.g., `["--version"]`) to verify functional execution and parse compliance [apps/daemon/src/runtimes/types.ts:130]().

To mitigate issues with minimal `PATH` environments in GUI launchers (macOS `.app` bundles or Linux desktop entries), detection scans user-level toolchain directories via `userToolchainBinDirs()` [apps/daemon/src/runtimes/executables.ts:61-96](). When an executable fails verification, structured diagnostics record reasons such as `not-on-path`, `not-executable`, `shim-broken`, `configured-bin-invalid`, or `version-probe-failed` [packages/contracts/src/api/registry.ts:71-93]().

### Executable Resolution Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User launches daemon or opens Settings"]
    end

    subgraph "Code Entity Space (apps/daemon/src/runtimes/)"
        DETECT["detectAgents() (detection.ts)"]
        RESOLVE["resolveAllOnPath() (executables.ts)"]
        TOOLCHAIN["userToolchainBinDirs() (executables.ts)"]
        PROBE["ensureDetectedRuntimeVersions() (detection.ts)"]
    end

    subgraph "Filesystem / System Path"
        PATH_ENV["process.env.PATH"]
        TOOL_BINS["~/.bun/bin / ~/.local/bin"]
        BIN_EXEC["/usr/local/bin/opencode-cli"]
    end

    User --> DETECT
    DETECT --> RESOLVE
    RESOLVE --> PATH_ENV
    RESOLVE --> TOOLCHAIN
    TOOLCHAIN --> TOOL_BINS
    RESOLVE --> BIN_EXEC
    DETECT --> PROBE
```
Sources: [apps/daemon/src/runtimes/detection.ts:92-120](), [apps/daemon/src/runtimes/executables.ts:61-121](), [apps/daemon/src/runtimes/executables.ts:138-161]()

---

## Adapter Catalog & Runtime Definitions

All shipped runtimes are registered in `SHIPPED_AGENT_DEFS` inside `apps/daemon/src/runtimes/registry.ts` [apps/daemon/src/runtimes/registry.ts:40-68](). Local profile overrides stored in `~/.open-design/agents.local.json` are merged dynamically via `readLocalAgentProfileDefs()` [apps/daemon/src/runtimes/registry.ts:70-79]().

Each adapter adheres to the `RuntimeAgentDef` interface [apps/daemon/src/runtimes/types.ts:150-](), defining fallback models, `buildArgs`, and streaming protocols.

| Stream Format | Supported Agents |
| :--- | :--- |
| `claude-stream-json` | Claude Code (`claude`), Amp, Codebuddy |
| `json-event-stream` | Codex, OpenCode (`opencode`), byok-opencode, Cursor Agent (`cursor-agent`), Mimo |
| `acp-json-rpc` | AMR (`amr`/Vela), Devin, Hermes, Trae CLI (`trae-cli`), Kimi (`kimi`), Kiro, Kilo, Vibe, Reasonix |
| `pi-rpc` | Pi (`pi`) |
| `qoder-stream-json` | Qoder |
| `copilot-stream-json` | Copilot |
| `dsh-profile-jsonl` | DeepSeek Harness (`deepseek-harness`) |
| `plain` | Grok Build (`grok-build`), Qwen, DeepSeek, Aider, Antigravity (`antigravity`), Atomcode (`atomcode`) |

Sources: [apps/daemon/src/runtimes/registry.ts:40-68](), [apps/daemon/src/runtimes/defs/opencode.ts:108-167](), [apps/daemon/src/runtimes/defs/deepseek-harness.ts:50-104]()

### Invocation & Command-Line Generation

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["User submits prompt with DESIGN.md context"]
    end

    subgraph "Code Entity Space (apps/daemon/src/runtimes/)"
        BUILD["buildArgs() (opencode.ts / deepseek-harness.ts)"]
        ENV["spawnEnvForAgent() (env.ts)"]
        INVOKE["execAgentFile() (invocation.ts)"]
    end

    subgraph "External CLI Subprocess"
        CLI["Subprocess Execution (opencode run --format json)"]
    end

    Prompt --> BUILD
    BUILD --> ENV
    ENV --> INVOKE
    INVOKE --> CLI
```
Sources: [apps/daemon/src/runtimes/env.ts:103-117](), [apps/daemon/src/runtimes/defs/opencode.ts:138-167](), [apps/daemon/src/runtimes/launch.ts:10-11]()

---

## Version Policy & Capability Probing

Runtime definitions can specify a `RuntimeVersionPolicy` to enforce strict or patterned version validation [apps/daemon/src/runtimes/types.ts:111-130](). For instance, `deepseek-harness` (`dsh`) utilizes a regex `supportedVersionPattern` to track fast-moving release candidates without triggering false alarms [apps/daemon/src/runtimes/defs/deepseek-harness.ts:55-83]().

Adapters also perform capability probing via `--help` flags to conditionally append parameters:
- **Cursor Agent:** Evaluates `cursorAgent.capabilityFlags` to safely omit or include `--trust` depending on local binary builds [apps/daemon/tests/runtimes/agent-args.test.ts:22-78]().
- **OpenCode:** Dynamically queries model variants via `opencode models --verbose` to populate `reasoningOptions` (e.g., `--variant high`) [apps/daemon/src/runtimes/defs/opencode.ts:71-97]().

Sources: [apps/daemon/src/runtimes/types.ts:111-130](), [apps/daemon/src/runtimes/defs/deepseek-harness.ts:55-83](), [apps/daemon/tests/runtimes/agent-args.test.ts:22-78](), [apps/daemon/src/runtimes/defs/opencode.ts:71-97]()

---

## Launch Environment & Sandbox Integration

The daemon constructs subprocess environments via `spawnEnvForAgent()`, merging inherited user shell variables, system proxy configurations, and explicit overrides [apps/daemon/src/runtimes/env.ts:103-117]().

- **Auth Preservation:** Inherited credentials like `ANTHROPIC_API_KEY` are preserved for Claude Code to maintain parity with local terminal CLI sessions [apps/daemon/tests/runtimes/env-and-detection.test.ts:19-31]().
- **Sandbox Remapping:** When `OD_SANDBOX_MODE` is active, user profile variables (`HOME`, `CODEX_HOME`, `CLAUDE_CONFIG_DIR`, `APPDATA`) are automatically re-rooted inside `OD_DATA_DIR/sandbox` [apps/daemon/tests/runtimes/env-and-detection.test.ts:140-194]().
- **Telemetry & Tooling Hooks:** `amrAnalyticsIdentityEnv()` injects `OD_INSTALLATION_ID` for Vela analytics tracking when consented, and `applyClaudeTaskToolEnv()` enables native planning tool suites [apps/daemon/src/runtimes/env.ts:51-101]().

Sources: [apps/daemon/src/runtimes/env.ts:51-117](), [apps/daemon/tests/runtimes/env-and-detection.test.ts:19-194]()

---

## Prompt Budget & CLI Argument Limits

To prevent command-line overflow errors (such as Windows `ENAMETOOLONG` or argument byte limits enforced by adapters like DeepSeek), the daemon checks prompt size constraints prior to execution [apps/daemon/src/runtimes/prompt-budget.ts]().

- **Stdin vs. File Delivery:** Adapters with `promptViaStdin: true` (e.g., `opencode`, `deepseek-harness`) stream prompts directly through standard input, avoiding OS argument vector limits [apps/daemon/src/runtimes/defs/opencode.ts:168](), [apps/daemon/src/runtimes/defs/deepseek-harness.ts:99]().
- **Session Continuity:** Adapters maintain multi-turn context via native session resumption IDs (e.g., OpenCode's `-s <sessionID>`), preventing redundant transcript transmission and maximizing cache efficiency [apps/daemon/src/runtimes/defs/opencode.ts:146-159]().

Sources: [apps/daemon/src/runtimes/types.ts:142-148](), [apps/daemon/src/runtimes/defs/opencode.ts:138-168](), [apps/daemon/src/runtimes/defs/deepseek-harness.ts:98-102]()

---

# Page: Stream Protocols & Session Resume

# Stream Protocols & Session Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ignore](.ignore)
- [apps/daemon/src/agent-protocol/README.md](apps/daemon/src/agent-protocol/README.md)
- [apps/daemon/src/agent-protocol/acp/constants.ts](apps/daemon/src/agent-protocol/acp/constants.ts)
- [apps/daemon/src/agent-protocol/acp/index.ts](apps/daemon/src/agent-protocol/acp/index.ts)
- [apps/daemon/src/agent-protocol/acp/json.ts](apps/daemon/src/agent-protocol/acp/json.ts)
- [apps/daemon/src/agent-protocol/acp/models.ts](apps/daemon/src/agent-protocol/acp/models.ts)
- [apps/daemon/src/agent-protocol/acp/rpc.ts](apps/daemon/src/agent-protocol/acp/rpc.ts)
- [apps/daemon/src/agent-protocol/acp/session-params.ts](apps/daemon/src/agent-protocol/acp/session-params.ts)
- [apps/daemon/src/agent-protocol/acp/session.ts](apps/daemon/src/agent-protocol/acp/session.ts)
- [apps/daemon/src/agent-protocol/acp/types.ts](apps/daemon/src/agent-protocol/acp/types.ts)
- [apps/daemon/src/agent-protocol/acp/updates.ts](apps/daemon/src/agent-protocol/acp/updates.ts)
- [apps/daemon/src/agent-session-resume.ts](apps/daemon/src/agent-session-resume.ts)
- [apps/daemon/src/agents.ts](apps/daemon/src/agents.ts)
- [apps/daemon/src/run-retry-policy.ts](apps/daemon/src/run-retry-policy.ts)
- [apps/daemon/tests/acp-format-usage.test.ts](apps/daemon/tests/acp-format-usage.test.ts)
- [apps/daemon/tests/acp-stage-timeout-classification.test.ts](apps/daemon/tests/acp-stage-timeout-classification.test.ts)
- [apps/daemon/tests/acp-stage-timeout-wiring.test.ts](apps/daemon/tests/acp-stage-timeout-wiring.test.ts)
- [apps/daemon/tests/acp-upstream-retryable-passthrough.test.ts](apps/daemon/tests/acp-upstream-retryable-passthrough.test.ts)
- [apps/daemon/tests/acp.test.ts](apps/daemon/tests/acp.test.ts)
- [apps/daemon/tests/agent-session-resume.test.ts](apps/daemon/tests/agent-session-resume.test.ts)
- [apps/daemon/tests/amr-session-resume.test.ts](apps/daemon/tests/amr-session-resume.test.ts)
- [apps/daemon/tests/first-visible-output-mark.test.ts](apps/daemon/tests/first-visible-output-mark.test.ts)
- [apps/daemon/tests/fixtures/fake-acp-handshake-cli.mjs](apps/daemon/tests/fixtures/fake-acp-handshake-cli.mjs)
- [apps/daemon/tests/fixtures/fake-vela-continuation.ts](apps/daemon/tests/fixtures/fake-vela-continuation.ts)
- [apps/daemon/tests/od-next-automatic-simple-server.test.ts](apps/daemon/tests/od-next-automatic-simple-server.test.ts)
- [apps/daemon/tests/opend-2627-nonzero-acp-exit.test.ts](apps/daemon/tests/opend-2627-nonzero-acp-exit.test.ts)
- [apps/daemon/tests/run-retry-policy.test.ts](apps/daemon/tests/run-retry-policy.test.ts)
- [apps/daemon/tests/runtimes/acp-stall-last-progress-age.test.ts](apps/daemon/tests/runtimes/acp-stall-last-progress-age.test.ts)
- [apps/web/src/providers/daemon.ts](apps/web/src/providers/daemon.ts)
- [apps/web/src/runtime/blocked-strategy-result.ts](apps/web/src/runtime/blocked-strategy-result.ts)
- [apps/web/tests/components/ChatPane.error-card-stage-timeout.test.tsx](apps/web/tests/components/ChatPane.error-card-stage-timeout.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-recovery-host-message.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-host-message.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-recovery-lifetime.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-lifetime.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-recovery-verdict.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-verdict.test.tsx)
- [apps/web/tests/components/ProjectView.blocked-history-hydration.test.tsx](apps/web/tests/components/ProjectView.blocked-history-hydration.test.tsx)
- [apps/web/tests/components/ProjectView.home-artifact-recovery-release-order.test.tsx](apps/web/tests/components/ProjectView.home-artifact-recovery-release-order.test.tsx)
- [apps/web/tests/components/ProjectView.terminal-artifact-late-manual-save.test.tsx](apps/web/tests/components/ProjectView.terminal-artifact-late-manual-save.test.tsx)
- [apps/web/tests/components/ProjectView.terminal-artifact-manual-receipt.test.tsx](apps/web/tests/components/ProjectView.terminal-artifact-manual-receipt.test.tsx)
- [apps/web/tests/providers/sse.test.ts](apps/web/tests/providers/sse.test.ts)
- [apps/web/tests/providers/strategy-blocked-verdict.test.ts](apps/web/tests/providers/strategy-blocked-verdict.test.ts)
- [docs/agent-adapters.md](docs/agent-adapters.md)
- [e2e/tests/amr/acp-url-tool-path.test.ts](e2e/tests/amr/acp-url-tool-path.test.ts)

</details>



This page documents the low-level stream parsing, Agent Client Protocol (ACP) JSON-RPC session orchestration, session resume guard logic, run diagnostics collection, and web-side SSE client architecture. These subsystems bridge external agent CLI processes with the Open Design daemon event bus and frontend client.

---

## 1. Claude Stream JSON Parsing

The **Claude Stream Parser** processes the verbose, line-delimited JSON stream emitted by the Claude Code CLI using the `--output-format stream-json` flag [apps/daemon/src/runtimes/claude-stream.ts:1-20](). Its primary role is to parse this complex streaming format and convert it into simplified, typed `AgentEvent` objects (`text_delta`, `thinking_delta`, `tool_use`, `tool_result`, and `status`).

### Stream Configuration Flags

| Flag | Purpose |
| :--- | :--- |
| `--output-format stream-json` | Causes Claude Code to emit a stream of line-delimited JSON objects instead of raw terminal output [apps/daemon/src/runtimes/claude-stream.ts:2-5](). |
| `--verbose` | Enables detailed lifecycle and status event emission in the stream [apps/daemon/src/runtimes/claude-stream.ts:2-5](). |
| `--include-partial-messages` | Enables incremental `text_delta` and `thinking_delta` events for real-time UI updates [apps/daemon/src/runtimes/claude-stream.ts:4-7](). |

### Implementation: `createClaudeStreamHandler`

The parser is implemented in `createClaudeStreamHandler(onEvent, options)` [apps/daemon/src/runtimes/claude-stream.ts:84-87](). It returns a stateful handler that consumes raw string chunks of the JSONL stream, maintains block scratch state in `blocks` (Map<string, BlockState>), and suppresses duplicate emissions using `emittedToolUseIds` [apps/daemon/src/runtimes/claude-stream.ts:103-128]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [ClaudeStreamJSONL]"
        E1["JSONLine"] --> ParseEvent{"Type?"}
        ParseEvent -- "system" --> S1["StatusEvent"]
        ParseEvent -- "stream_event" --> S2["handleStreamEvent"]
        ParseEvent -- "assistant" --> S3["FinalAssistantMessage"]
    end

    subgraph "CodeEntitySpace [ClaudeStreamHandler]"
        S2 --> SE2{"StreamEventType?"}
        SE2 -- "message_start" --> SetMsgId["currentMessageId = id"]
        SE2 -- "content_block_start" --> InitBlock["blocks.set(key, BlockState)"]
        SE2 -- "content_block_delta" --> Acc["Append input_json_delta"]
        SE2 -- "content_block_stop" --> Fin["Emit tool_use, delete block"]
        SE2 -- "text_delta" --> EmitText["Emit text_delta"]
        
        S3 --> FinalProc["Process assistant content blocks"]
        FinalProc --> Dedupe["Check emittedToolUseIds"]
        Dedupe -- "New" --> EmitTool["Emit tool_use"]
        
        S1 --> EmitStatus["Emit status"]
    end
```

**Sources:** [apps/daemon/src/runtimes/claude-stream.ts:1-151]()

---

## 2. Structured Stream Tests & Verification

The test suite in `apps/daemon/tests/runtimes/structured-streams.test.ts` verifies parser resilience against malformed JSON lines, duplicate content block wraps, missing tool IDs, and sidechain interleaving.

### Test Scenarios Covered
- **Partial Delta Accumulation**: Ensures `content_block_delta` events correctly reconstruct fragmented JSON tool payloads.
- **Wrapper Deduplication**: Confirms that when Claude Code replays tool calls in the final assistant message wrapper, `emittedToolUseIds` prevents double-emission.
- **Sidechain Isolation**: Validates that sub-agent or sidechain errors do not corrupt top-level run execution status [apps/daemon/tests/claude-sidechain-assistant-error-false-failure.test.ts:1-15]().

**Sources:** [apps/daemon/tests/runtimes/structured-streams.test.ts:1-150](), [apps/daemon/tests/claude-sidechain-assistant-error-false-failure.test.ts:1-43]()

---

## 3. ACP JSON-RPC Session Handling & Stdio MCP

Open Design integrates Agent Client Protocol (ACP) agents through JSON-RPC over stdio (`apps/daemon/src/agent-protocol/acp/session.ts`) [apps/daemon/src/agent-protocol/acp/session.ts:1-8]().

### Handshake & Session Flow
1.  **Initialize**: The daemon spawns the child process and exchanges `initialize` capabilities.
2.  **Session Creation/Load**: `buildAcpSessionNewParams` constructs `session/new` or `session/load` parameters with appropriate working directories and MCP server arrays [apps/daemon/src/agent-protocol/acp/session-params.ts:1-10](), [apps/daemon/tests/acp.test.ts:19-49]().
3.  **Prompt Delivery**: `attachAcpSession` transmits `session/prompt` and tracks prompt token budgets (`prompt_budget_v1`) [apps/daemon/tests/acp.test.ts:64-124]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [ACPJSONRPCStream]"
        A1["StdoutLine"] --> ParseJSON["Parse JSON-RPC message"]
        ParseJSON -- "method: session/update" --> Upd["Process update updates.ts"]
        ParseJSON -- "result: session/prompt" --> Term["Complete Prompt Turn"]
    end

    subgraph "CodeEntitySpace [AcpSessionHandler]"
        Upd --> ExtText["extractAcpUpdateText apps/daemon/src/agent-protocol/acp/json.ts"]
        Upd --> ExtStatus["extractAcpStatusDetail apps/daemon/src/agent-protocol/acp/json.ts"]
        ExtText --> SendEvent["send event to daemon bus"]
        ExtStatus --> SendEvent
        Term --> InvokeCallback["onPromptComplete()"]
    end
```

**Sources:** [apps/daemon/src/agent-protocol/acp/session.ts:1-162](), [apps/daemon/tests/acp.test.ts:1-80](), [apps/daemon/src/agent-protocol/acp/json.ts:38-41]()

---

## 4. Agent Session Resume & Guard Policies

To optimize multi-turn interactions, the daemon supports upstream session resumption (`apps/daemon/src/agent-session-resume.ts`) [apps/daemon/src/agent-session-resume.ts:1-50]().

### Guard Validation Logic
`resolveAgentResumeContext` inspects the SQLite database to verify whether a stored session ID is safe to continue. It rejects the resume (forcing a fresh reseed with the full transcript) if:
-   **Model Changed**: The active model differs from the model stored in the session record [apps/daemon/tests/agent-session-resume.test.ts:170-180]().
-   **CWD Changed**: The workspace directory path has changed [apps/daemon/tests/agent-session-resume.test.ts:182-190]().
-   **Conversation Advanced**: The last assistant message produced by the session is no longer the latest completed assistant turn [apps/daemon/src/agent-session-resume.ts:175-182]().

```typescript
// Core resume policy structure
export interface AgentResumePromptPolicy {
  mode: AgentResumeTranscriptMode;
  resumeSessionId: string | null;
  skipTranscript: boolean;
  requiresFullTranscript: boolean;
  invalidationReason: ResumeInvalidationReason | null;
}
```

**Sources:** [apps/daemon/src/agent-session-resume.ts:1-145](), [apps/daemon/tests/agent-session-resume.test.ts:1-50]()

---

## 5. Run Diagnostics & Stall/Timeout Classification

The daemon monitors execution liveness and summarizes telemetry in `apps/daemon/src/run-diagnostics.ts` [apps/daemon/src/run-diagnostics.ts:1-90]().

### Key Diagnostics Metrics
-   **`run_close_reason`**: Categorizes how a run ended (`exit_0`, `exit_nonzero`, `signal`, `cancel_requested`, `timeout`, `fatal_rpc_error`) [apps/daemon/src/run-diagnostics.ts:10-17]().
-   **`last_progress_age_ms`**: Tracks the exact age of the last agent activity when a stall or watchdog timeout fires, ensuring timeouts accurately measure total silence rather than error emission overhead [apps/daemon/tests/runtimes/acp-stall-last-progress-age.test.ts:1-25]().
-   **`resume_auto_reseeded`**: Flags whether a session resume failure transparently fell back to a full transcript reseed [apps/daemon/src/run-diagnostics.ts:63-67]().
-   **`time_to_first_visible_output_ms`**: Measures the time until the user could actually see something, accounting for daemon-side filtering and protocol-specific withholding of output [apps/daemon/tests/first-visible-output-mark.test.ts:25-38](). This is distinct from `time_to_first_token_ms` which marks when the daemon first received a token [apps/daemon/tests/first-visible-output-mark.test.ts:25-38]().

**Sources:** [apps/daemon/src/run-diagnostics.ts:1-90](), [apps/daemon/tests/runtimes/acp-stall-last-progress-age.test.ts:1-80](), [apps/daemon/tests/first-visible-output-mark.test.ts:1-152]()

---

## 6. Web SSE Provider & Client Run Streaming

The frontend consumes daemon event streams via fetch-based Server-Sent Events (`apps/web/src/providers/daemon.ts`) [apps/web/src/providers/daemon.ts:1-15]().

### SSE Client Architecture
-   **`streamViaDaemon`**: Dispatches chat requests to `/api/runs`, opens an SSE connection on `/api/runs/{runId}/events`, and parses frames using `parseSseFrame` [apps/web/src/providers/daemon.ts:47-88](), [apps/web/tests/providers/sse.test.ts:44-78]().
-   **Client Type Detection**: Identifies whether the web client runs inside an Electron shell (`desktop`) or standard browser (`web`) for telemetry labeling [apps/web/src/providers/daemon.ts:67-81]().
-   **Run Correlation**: `openChatRunCorrelation` and `closeChatRunCorrelation` manage `run_id` and `agent_id` for observability and to track streaming status in the UI [apps/web/src/providers/daemon.ts:113-120]().
-   **Strategy Task Handling**: The client handles `strategyTask` events, particularly for `blocked` outcomes, ensuring the UI reflects the verdict even if no visible output was produced [apps/web/tests/providers/strategy-blocked-verdict.test.ts:101-143]().

```typescript
// SSE Frame Parser return shape
export type SseFrame =
  | { kind: 'event'; id?: string; event: string; data: unknown }
  | { kind: 'comment'; comment: string }
  | { kind: 'empty' };
```

**Sources:** [apps/web/src/providers/daemon.ts:1-115](), [apps/web/tests/providers/sse.test.ts:1-43](), [apps/web/tests/providers/strategy-blocked-verdict.test.ts:101-143]()

---

# Page: Artifact Linting (Anti-Slop) & Craft Rules

# Artifact Linting (Anti-Slop) & Craft Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/browser/browser-open.ts](apps/daemon/src/browser/browser-open.ts)
- [apps/daemon/src/browser/browser-use-diagnostics.ts](apps/daemon/src/browser/browser-use-diagnostics.ts)
- [apps/daemon/src/browser/index.ts](apps/daemon/src/browser/index.ts)
- [apps/daemon/src/critique/spawn-inputs.ts](apps/daemon/src/critique/spawn-inputs.ts)
- [apps/daemon/src/cwd-aliases.ts](apps/daemon/src/cwd-aliases.ts)
- [apps/daemon/src/daemon-startup.ts](apps/daemon/src/daemon-startup.ts)
- [apps/daemon/src/orbit-agent-summary.ts](apps/daemon/src/orbit-agent-summary.ts)
- [apps/daemon/src/orbit.ts](apps/daemon/src/orbit.ts)
- [apps/daemon/src/prompts/deck-framework.ts](apps/daemon/src/prompts/deck-framework.ts)
- [apps/daemon/src/prompts/discovery.ts](apps/daemon/src/prompts/discovery.ts)
- [apps/daemon/src/prompts/media-contract.ts](apps/daemon/src/prompts/media-contract.ts)
- [apps/daemon/src/prompts/system.ts](apps/daemon/src/prompts/system.ts)
- [apps/daemon/src/skills.ts](apps/daemon/src/skills.ts)
- [apps/daemon/tests/browser-open.test.ts](apps/daemon/tests/browser-open.test.ts)
- [apps/daemon/tests/browser-use-diagnostics.test.ts](apps/daemon/tests/browser-use-diagnostics.test.ts)
- [apps/daemon/tests/critique-spawn-inputs.test.ts](apps/daemon/tests/critique-spawn-inputs.test.ts)
- [apps/daemon/tests/cwd-aliases.test.ts](apps/daemon/tests/cwd-aliases.test.ts)
- [apps/daemon/tests/daemon-startup.test.ts](apps/daemon/tests/daemon-startup.test.ts)
- [apps/daemon/tests/orbit-agent-summary.test.ts](apps/daemon/tests/orbit-agent-summary.test.ts)
- [apps/daemon/tests/orbit.test.ts](apps/daemon/tests/orbit.test.ts)
- [apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap](apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap)
- [apps/daemon/tests/prompts/api-mode-override.test.ts](apps/daemon/tests/prompts/api-mode-override.test.ts)
- [apps/daemon/tests/prompts/discovery-form.test.ts](apps/daemon/tests/prompts/discovery-form.test.ts)
- [apps/daemon/tests/prompts/discovery-localization-drift.test.ts](apps/daemon/tests/prompts/discovery-localization-drift.test.ts)
- [apps/daemon/tests/prompts/discovery-todo-cap.test.ts](apps/daemon/tests/prompts/discovery-todo-cap.test.ts)
- [apps/daemon/tests/prompts/system.test.ts](apps/daemon/tests/prompts/system.test.ts)
- [apps/daemon/tests/skills.test.ts](apps/daemon/tests/skills.test.ts)
- [apps/daemon/tests/system-prompt-template.test.ts](apps/daemon/tests/system-prompt-template.test.ts)
- [apps/web/tests/components/SettingsDialog.orbit.test.tsx](apps/web/tests/components/SettingsDialog.orbit.test.tsx)
- [docs/critique-theater.md](docs/critique-theater.md)
- [mocks/scripts/contract-check.sh](mocks/scripts/contract-check.sh)
- [packages/contracts/src/index.ts](packages/contracts/src/index.ts)
- [packages/contracts/src/prompts/deck-framework.ts](packages/contracts/src/prompts/deck-framework.ts)
- [packages/contracts/src/prompts/discovery.ts](packages/contracts/src/prompts/discovery.ts)
- [packages/contracts/src/prompts/media-contract.ts](packages/contracts/src/prompts/media-contract.ts)
- [packages/contracts/src/prompts/system.ts](packages/contracts/src/prompts/system.ts)
- [packages/contracts/tests/system-prompt-api-mode.test.ts](packages/contracts/tests/system-prompt-api-mode.test.ts)
- [packages/contracts/tests/system-prompt.test.ts](packages/contracts/tests/system-prompt.test.ts)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



The **Artifact Linting** subsystem, internally referred to as "Anti-Slop," is a deterministic, grep-style linter designed to detect common AI-generated "slop" patterns in generated HTML artifacts. It enforces quality rules on artifact output and feeds findings back to the agent to enable self-correction, ensuring the Open Design system produces brand-grade design artifacts rather than generic AI outputs.

## Overview and Purpose

The primary purpose of Artifact Linting is to uphold the anti-AI-slop design philosophy. It programmatically enforces high design standards by statically inspecting the HTML artifacts produced by agents and flagging regressive or undesirable patterns.

Key features include:

- **Deterministic Matching**: Uses regex patterns and string matching instead of LLM-based heuristics for reliability and efficiency [apps/daemon/src/prompts/system.ts:70-76]().
- **Severity Levels**: Findings are categorized into three severity tiers:
  - **P0**: Regressive or critical issues that must be fixed immediately (e.g., purple gradients, slop emoji).
  - **P1**: Warnings that suggest probable improvements (e.g., overused default fonts).
  - **P2**: Advisory notes for optional refinement.
- **Self-correcting Feedback Loop**: Findings are returned to the agent via the chat interface, allowing the model to refine the code in subsequent turns.

Sources: [apps/daemon/src/prompts/system.ts:70-76]()

---

## Universal Design Rules: The Craft Library & `od.craft.requires`

The `craft/` reference library encapsulates OD’s universal brand-agnostic design best practices. These rules are bundled in specialized reference documents and injected selectively based on skill requirements.

### How Skills Opt In

Each skill declares the specific craft references it needs using the `od.craft.requires` field in its `SKILL.md` frontmatter. This allows prompt composition routines to inject only relevant universal rules per skill.

Major craft references include:

| Craft Reference | Purpose |
| :--- | :--- |
| `typography` | Rules for tracking, type scale, leading, and font pairings. |
| `color` | Contrast, palette discipline, and color usage constraints. |
| `anti-ai-slop` | Explicit bans on gradients, generic emoji, and other AI slop patterns. |
| `animation-discipline` | Rules governing motion, microinteractions, and timing. |
| `accessibility-baseline` | WCAG baseline requirements for interactive UI. |
| `rtl` | Right-to-left layout constraints and bidi text discipline. |
| `state-coverage` | Ensuring empty states, loading states, and error states are designed. |

Sources: [apps/daemon/src/prompts/system.ts:1-31]()

---

## Implementation and Data Flow

Artifact linting is integrated into the generation lifecycle. When an agent produces code, the daemon evaluates the content before finalization.

### Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Philosophy["AntiAIInherentSlopPhilosophy"]
        UniversalRules["CraftLibraryRules"]
    end

    subgraph "CodeEntitySpace"
        ComposeSystemPrompt["composeSystemPrompt() in apps/daemon/src/prompts/system.ts"]
        SkillRegistry["Skill Registry (implicit)"]
        ArtifactLintApi["artifact-lint.ts API"]
        
        Philosophy -.-> UniversalRules
        UniversalRules -.-> ComposeSystemPrompt
        SkillRegistry -.-> ComposeSystemPrompt
    end

    subgraph "ExecutionFlow"
        AgentAdapter["Agent Adapter (e.g., Claude, Codex)"]
        DaemonServer["apps/daemon/src/server.ts"]
        
        ComposeSystemPrompt --> AgentAdapter
        AgentAdapter -- "Generates HTML Artifact" --> DaemonServer
        DaemonServer -- "Invokes Artifact Linting" --> ArtifactLintApi
        ArtifactLintApi -- "Returns Findings" --> DaemonServer
        DaemonServer -- "Feedback Loop (via prompt)" --> AgentAdapter
    end
```

Sources: [apps/daemon/src/prompts/system.ts:1-31](), [packages/contracts/src/api/artifact-lint.ts]()

---

## Severity P0 Enforcement Logic & Regex Linter

The **P0** findings represent must-fix violations. The system explicitly instructs agents to avoid these tropes to prevent generic AI canvas looks.

### Key Pattern Categories

The linter scans for specific slop indicators using regex and string heuristics:

| Category | Description | Severity |
| :--- | :--- | :--- |
| **Purple Gradients** | Detects linear gradients using violet/purple/indigo hex codes. | P0 |
| **Slop Emoji** | Detects ✨, 🚀, ⚡ used inappropriately in structural UI. | P0 |
| **Invented Metrics** | Flags fake success metrics (e.g., "10x faster", "99.9% uptime"). | P0 |
| **Lorem Filler** | Detects "Lorem Ipsum" or placeholder text in final artifacts. | P0 |
| **Placeholder Hero Images** | Detects generic hero image placeholders or broken asset paths. | P1 |

### Linter Pipeline Flow

```mermaid
graph LR
    HTMLInput["Generated HTML Artifact"] --> StripComments["Strip HTML Comments"]
    
    subgraph "LintingEngine"
        StripComments --> RegexScan["Regex Pattern Matching"]
        RegexScan --> P0Check["Detect P0 Findings"]
        RegexScan --> P1Check["Detect P1 Findings"]
        RegexScan --> P2Check["Detect P2 Findings"]
    end
    
    P0Check --> Envelope["ArtifactLintResponse"]
    P1Check --> Envelope
    P2Check --> Envelope
    Envelope --> AgentFeedback["Feedback Loop to Agent (via prompt)"]
```

Sources: [apps/daemon/src/prompts/system.ts:70-76](), [packages/contracts/src/api/artifact-lint.ts]()

---

## Prompt Composition and Craft Injection

The prompt builder assembles the multi-layer prompt stack, incorporating craft rules via `od.craft.requires`.

### Prompt Stack Order

The `composeSystemPrompt` function in `apps/daemon/src/prompts/system.ts` is responsible for layering various directives and rules into the final system prompt. The order of injection is crucial for precedence.

1.  **Injection Resistance**: Prepended first to win precedence over all later sections [apps/daemon/src/prompts/system.ts:65-66]().
2.  **UI Locale Override**: Injects directives for UI localization based on the user's locale [apps/daemon/src/prompts/system.ts:89-120]().
3.  **Discovery & Philosophy**: Core directives for clarification, planning, and design philosophy [apps/daemon/src/prompts/discovery.ts:25-28](). This includes the "anti-AI-slop" philosophy [apps/daemon/src/prompts/discovery.ts:16-17]().
4.  **Shared Device Frames**: If applicable, directives for multi-device targeting [apps/daemon/src/prompts/system.ts:1760-1761]().
5.  **Identity Charter**: The base "expert designer" system prompt [apps/daemon/src/prompts/system.ts:32]().
6.  **Personal Memory**: Injects relevant personal memory entries.
7.  **Custom Instructions**: User-defined and project-specific custom instructions.
8.  **Design System Usage**: Directives for using an active design system, including its body, import mode, tokens, and components manifest [apps/daemon/src/prompts/system.ts:10-11]().
9.  **Craft References**: Specific craft rules (`typography`, `color`, `animation-discipline`, `state-coverage`, `accessibility-baseline`, `rtl`) are injected here if required by the active skill. This is where skills opt-in via `od.craft.requires`.
10. **Active Skill**: Workflow-specific logic from the `SKILL.md` of the active skill [apps/daemon/src/prompts/system.ts:12-16]().
11. **Project Metadata**: Information about the current project.
12. **Media Dispatch Hint**: Directives for media generation [apps/daemon/src/prompts/media-contract.ts:118-133]().
13. **Critique Panel**: If enabled, directives for the Critique Theater.
14. **Active Design System Visual Direction Override**: Ensures the design system's visual direction is authoritative.
15. **Filesystem Handoff Override**: Directives for file handling.
16. **Skill Write Boundary**: Marks the boundary for skill-specific writes.
17. **Clarifying Questions**: Directives for asking clarifying questions.
18. **Role Marker Guard**: A final guard to ensure the agent maintains its role.
19. **Deck Framework**: If the project is a deck, the deck framework directive is pinned LAST to override softer slide-handling wording [apps/daemon/src/prompts/system.ts:17-27]().

### Typography and Content Constraints

Beyond regex matching, system prompts enforce structural constraints:

-   **No filler**: Agents must never pad layouts with placeholder copy.
-   **Color discipline**: Avoid AI canvas looks unless explicitly requested.
-   **State Coverage**: Agents are directed to handle loading, empty, and error states for all interactive components.
-   **Semantic Output File Names**: Agents are instructed to choose short, semantic project-relative filenames for new user-facing deliverables, avoiding generic names like `index.html` unless for fixed runtime conventions [apps/daemon/src/prompts/system.ts:70-76]().

Sources: [apps/daemon/src/prompts/system.ts:1-31](), [apps/daemon/src/prompts/system.ts:70-76](), [apps/daemon/src/prompts/system.ts:89-120](), [apps/daemon/src/prompts/discovery.ts:25-28](), [apps/daemon/src/prompts/discovery.ts:16-17](), [apps/daemon/src/prompts/media-contract.ts:118-133](), [apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap:128-155]()

---

# Page: Mock Agents & Replay Harness

# Mock Agents & Replay Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/scripts/verify-amr-real-vela.mjs](apps/daemon/scripts/verify-amr-real-vela.mjs)
- [apps/daemon/src/runtimes/defs/amr.ts](apps/daemon/src/runtimes/defs/amr.ts)
- [apps/daemon/tests/amr-acp-integration.test.ts](apps/daemon/tests/amr-acp-integration.test.ts)
- [apps/daemon/tests/fixtures/fake-vela.mjs](apps/daemon/tests/fixtures/fake-vela.mjs)
- [apps/web/tests/components/ProjectView.reattach-restore.test.tsx](apps/web/tests/components/ProjectView.reattach-restore.test.tsx)
- [e2e/lib/fake-agents.ts](e2e/lib/fake-agents.ts)
- [e2e/lib/vitest/packaged-app-shell.ts](e2e/lib/vitest/packaged-app-shell.ts)
- [e2e/lib/vitest/packaged-failure-evidence.ts](e2e/lib/vitest/packaged-failure-evidence.ts)
- [e2e/lib/vitest/packaged-home-first-run.ts](e2e/lib/vitest/packaged-home-first-run.ts)
- [e2e/specs/mac.spec.ts](e2e/specs/mac.spec.ts)
- [e2e/specs/win.spec.ts](e2e/specs/win.spec.ts)
- [e2e/tests/packaged/app-shell.test.ts](e2e/tests/packaged/app-shell.test.ts)
- [e2e/tests/packaged/codex-fixture.test.ts](e2e/tests/packaged/codex-fixture.test.ts)
- [e2e/tests/packaged/failure-evidence.test.ts](e2e/tests/packaged/failure-evidence.test.ts)
- [e2e/tests/packaged/home-first-run-diagnostics.test.ts](e2e/tests/packaged/home-first-run-diagnostics.test.ts)
- [e2e/tests/packaged/home-first-run.test.ts](e2e/tests/packaged/home-first-run.test.ts)
- [mocks/README.md](mocks/README.md)
- [mocks/bin/vela](mocks/bin/vela)
- [mocks/lib/format-gemini.mjs](mocks/lib/format-gemini.mjs)
- [mocks/lib/format-kimi.mjs](mocks/lib/format-kimi.mjs)
- [mocks/mock-agent.mjs](mocks/mock-agent.mjs)
- [mocks/scripts/smoke-test.sh](mocks/scripts/smoke-test.sh)
- [specs/change/20260601-amr-model-loading-cache/spec.md](specs/change/20260601-amr-model-loading-cache/spec.md)
- [tools/pack/src/win/lifecycle.ts](tools/pack/src/win/lifecycle.ts)
- [tools/pack/tests/win-lifecycle.test.ts](tools/pack/tests/win-lifecycle.test.ts)
- [tools/release/src/report/smoke-annotation.ts](tools/release/src/report/smoke-annotation.ts)
- [tools/release/src/report/write-report.ts](tools/release/src/report/write-report.ts)
- [tools/release/tests/smoke-annotation.test.ts](tools/release/tests/smoke-annotation.test.ts)
- [tools/release/tests/write-report-smoke-signal.test.ts](tools/release/tests/write-report-smoke-signal.test.ts)

</details>



## Purpose and Scope
This page documents section 3.4 of the Open Design architecture: the replay-based mock CLI corpus residing under `mocks/`. The mock harness allows local development, offline smoke testing, and daemon integration suites to execute agent workflows without consuming live LLM tokens. By replaying anonymized Langfuse session traces (`mocks/recordings/`) through protocol-faithful format libraries (`mocks/lib/`), the mock binaries mimic the exact stdin/stdout protocols of supported agents (Claude, OpenCode, Codex, Gemini, Kimi, Cursor Agent, and the AMR `vela` CLI).

Sources: `mocks/README.md:1-10]()`

---

## 1. Corpus Layout & Trace Selection
The mock system is structured around a corpus of JSONL recordings representing real agent execution sessions. The entry point script and recording picker locate and stream these records based on CLI arguments, environment variables like `OD_MOCKS_TRACE` [mocks/scripts/smoke-test.sh:28-28](), or input prompts.

```
mocks/
├── mock-agent.mjs         # Central CLI dispatcher
├── bin/                   # Symlinks or shims per agent (claude, opencode, codex, etc.)
├── recordings/            # JSONL trace files (anonymized Langfuse exports)
│   ├── index.json         # Metadata index of available traces
│   └── *.jsonl            # Trace record data
├── lib/                   # Protocol rendering and picker utilities
│   ├── recording-picker.mjs
│   ├── format-opencode.mjs
│   ├── format-claude.mjs
│   ├── format-codex.mjs
│   ├── format-acp.mjs
│   ├── format-gemini.mjs
│   ├── format-kimi.mjs
│   └── vela-subcommands.mjs
└── scripts/               # Smoke and validation suites
    ├── smoke-test.sh
    └── contract-check.sh
```

### Diagram: Replay Harness Data Flow
The following diagram illustrates how execution requests flow from Open Design daemon callers through proxy shims into `parseArgs()` and the formatting layer.

```mermaid
graph TD
    subgraph "Execution Space"
        A["Daemon / Test Runner"] -->|Spawns shim| B["mocks/bin/* shims"]
        B -->|Executes| C["mocks/mock-agent.mjs"]
    end

    subgraph "Dispatch & Selection"
        C -->|Calls parseArgs()| D["Parse CLI Flags & OD_MOCKS_TRACE"]
        D -->|Invokes| E["pickRecording() / readRecording()"]
        E -->|Loads JSONL| F["mocks/recordings/*.jsonl"]
    end

    subgraph "Protocol Rendering"
        F -->|Raw Events| G{"Agent Stream Format"}
        G -->|opencode| H["renderAsOpencode()"]
        G -->|claude| I["renderAsClaude()"]
        G -->|acp / vela| J["runAcpServer() / runVelaAcpServer()"]
        G -->|gemini| K["renderAsGemini()"]
        G -->|kimi| L["renderAsKimi()"]
        H & I & J & K & L -->|Stdout Protocol| A
    end
```
Sources: `mocks/mock-agent.mjs:1-177]`, `mocks/scripts/smoke-test.sh:1-161]()`

---

## 2. Core Dispatcher: `mock-agent.mjs`
The core engine `mocks/mock-agent.mjs` parses incoming command-line arguments via `parseArgs(argv)` [mocks/mock-agent.mjs:30-54](), handles stdin collection if piped [mocks/mock-agent.mjs:61-72](), and dispatches to the correct agent format renderer based on the `--as <agent>` flag [mocks/mock-agent.mjs:75-85]().

Key behaviors of `mock-agent.mjs`:
*   **Environment Fallbacks**: Checks `process.env.OD_MOCKS_NO_DELAY` to bypass pacing delays during automated tests [mocks/mock-agent.mjs:43-43]().
*   **Report Forwarding**: Automatically populates `opts.reportFile` from `process.env.REPORT_FILE` if not explicitly provided, projecting the final assistant text for harnesses [mocks/mock-agent.mjs:45-53]().
*   **Subcommand Routing**: For structured CLIs like `vela`, the dispatcher intercepts subcommands (`login`, `models`, `agent run`) prior to recording selection [mocks/mock-agent.mjs:90-109]().

Sources: `mocks/mock-agent.mjs:1-177]()`

---

## 3. Protocol Format Libraries & Bin Shims
Each supported agent wrapper in `mocks/bin/` points to `mock-agent.mjs` with a preset agent identifier. The rendering libraries in `mocks/lib/` translate raw recording events into the precise wire format expected by the daemon's stream parser:

*   **OpenCode (`renderAsOpencode`)**: Emits structured JSON-line events starting with `step_start`, tool calls, and text deltas [mocks/mock-agent.mjs:18]().
*   **Claude / Amp (`renderAsClaude`)**: Emits Claude-style initialization and content block streams [mocks/mock-agent.mjs:21]() [mocks/scripts/smoke-test.sh:59-66]().
*   **Codex (`renderAsCodex`)**: Emits `thread.started` and structured turn updates [mocks/mock-agent.mjs:19]() [mocks/scripts/smoke-test.sh:56-57]().
*   **Gemini (`renderAsGemini`)**: Emits Gemini-specific JSON stream format [mocks/mock-agent.mjs:23]().
*   **Kimi (`renderAsKimi`)**: Emits Kimi-specific JSON stream format [mocks/mock-agent.mjs:24]().
*   **ACP & AMR Vela (`runAcpServer`, `runVelaAcpServer`)**: Implements JSON-RPC over stdio handling `initialize`, `session/new`, `session/set_model`, and `session/prompt` [mocks/mock-agent.mjs:26-27]().

### Diagram: Natural Language to Code Entity Mapping
This diagram bridges the conceptual agent types with their corresponding implementation code entities within the mock framework.

```mermaid
graph LR
    subgraph "Agent Concept"
        NC1["OpenCode CLI"]
        NC2["Claude Code CLI"]
        NC3["AMR Vela CLI"]
        NC4["Gemini CLI"]
        NC5["Kimi CLI"]
    end

    subgraph "Code Entity Space"
        CE1["mocks/lib/format-opencode.mjs : renderAsOpencode()"]
        CE2["mocks/lib/format-claude.mjs : renderAsClaude()"]
        CE3["mocks/lib/vela-subcommands.mjs : runVelaAcpServer()"]
        CE4["mocks/lib/format-gemini.mjs : renderAsGemini()"]
        CE5["mocks/lib/format-kimi.mjs : renderAsKimi()"]
    end

    NC1 ==>|Dispatched via --as opencode| CE1
    NC2 ==>|Dispatched via --as claude| CE2
    NC3 ==>|Dispatched via --as vela| CE3
    NC4 ==>|Dispatched via --as gemini| CE4
    NC5 ==>|Dispatched via --as kimi| CE5
```
Sources: `mocks/mock-agent.mjs:18-28]`, `mocks/lib/format-opencode.mjs`, `mocks/lib/format-claude.mjs`, `mocks/lib/format-gemini.mjs`, `mocks/lib/format-kimi.mjs`

---

## 4. Verification, Smoke Tests, and Daemon Integration
The mock harness is validated continuously through automated smoke scripts and integration test suites:

*   **Smoke Testing (`mocks/scripts/smoke-test.sh`)**: Asserts that every mock shim in `mocks/bin/` exits with status `0`, emits valid initial JSON payloads (e.g., matching expected `type` fields), and correctly simulates subcommand operations such as `vela login` and `vela agent run` [mocks/scripts/smoke-test.sh:1-161]().
*   **Trace Override (`OD_MOCKS_TRACE`)**: Allows test suites to force the mock engine to load a specific recording identifier [mocks/scripts/smoke-test.sh:28-28]().
*   **Daemon Integration**: Used extensively in apps daemon integration tests (such as `amr-acp-integration.test.ts` [apps/daemon/tests/amr-acp-integration.test.ts:1-166]() and `e2e/tests/packaged/codex-fixture.test.ts` [e2e/tests/packaged/codex-fixture.test.ts:1-120]()) to verify ACP session handshakes, model catalog parsing, and failure recovery without depending on external network access. The `e2e/specs/mac.spec.ts` [e2e/specs/mac.spec.ts:1-136]() and `e2e/specs/win.spec.ts` [e2e/specs/win.spec.ts:1-143]() also leverage fake agents for packaged app smoke tests, including scenarios for first-run experiences [e2e/lib/vitest/packaged-home-first-run.ts:1-177]() and app shell readiness [e2e/lib/vitest/packaged-app-shell.ts:1-162]().

Sources: `mocks/scripts/smoke-test.sh:1-161]`, `apps/daemon/tests/amr-acp-integration.test.ts:1-166]`, `e2e/tests/packaged/codex-fixture.test.ts:1-120]`, `e2e/specs/mac.spec.ts:1-136]`, `e2e/specs/win.spec.ts:1-143]`, `e2e/lib/vitest/packaged-home-first-run.ts:1-177]`, `e2e/lib/vitest/packaged-app-shell.ts:1-162]`

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [apps/daemon/src/cli.ts](apps/daemon/src/cli.ts)
- [apps/daemon/src/plugins/atoms/build-test.ts](apps/daemon/src/plugins/atoms/build-test.ts)
- [apps/daemon/src/plugins/atoms/patch-edit.ts](apps/daemon/src/plugins/atoms/patch-edit.ts)
- [apps/daemon/src/plugins/atoms/token-map.ts](apps/daemon/src/plugins/atoms/token-map.ts)
- [apps/daemon/src/plugins/doctor.ts](apps/daemon/src/plugins/doctor.ts)
- [apps/daemon/src/plugins/events.ts](apps/daemon/src/plugins/events.ts)
- [apps/daemon/src/plugins/index.ts](apps/daemon/src/plugins/index.ts)
- [apps/daemon/src/plugins/stats.ts](apps/daemon/src/plugins/stats.ts)
- [apps/daemon/src/plugins/trust.ts](apps/daemon/src/plugins/trust.ts)
- [apps/daemon/src/plugins/until.ts](apps/daemon/src/plugins/until.ts)
- [apps/daemon/tests/cli-startup.test.ts](apps/daemon/tests/cli-startup.test.ts)
- [apps/daemon/tests/media-generate-structured-error.test.ts](apps/daemon/tests/media-generate-structured-error.test.ts)
- [apps/daemon/tests/plugins-build-test.test.ts](apps/daemon/tests/plugins-build-test.test.ts)
- [apps/daemon/tests/plugins-events-buffer.test.ts](apps/daemon/tests/plugins-events-buffer.test.ts)
- [apps/daemon/tests/plugins-events-purge.test.ts](apps/daemon/tests/plugins-events-purge.test.ts)
- [apps/daemon/tests/plugins-events-stats.test.ts](apps/daemon/tests/plugins-events-stats.test.ts)
- [apps/daemon/tests/plugins-genui-component.test.ts](apps/daemon/tests/plugins-genui-component.test.ts)
- [apps/daemon/tests/plugins-patch-edit-atomic.test.ts](apps/daemon/tests/plugins-patch-edit-atomic.test.ts)
- [apps/daemon/tests/plugins-patch-edit.test.ts](apps/daemon/tests/plugins-patch-edit.test.ts)
- [apps/daemon/tests/plugins-stats.test.ts](apps/daemon/tests/plugins-stats.test.ts)
- [apps/daemon/tests/plugins-token-map.test.ts](apps/daemon/tests/plugins-token-map.test.ts)
- [apps/daemon/tests/plugins-tool-token-gate.test.ts](apps/daemon/tests/plugins-tool-token-gate.test.ts)
- [apps/daemon/tests/plugins-trust.test.ts](apps/daemon/tests/plugins-trust.test.ts)
- [docs/plans/plugins-implementation.md](docs/plans/plugins-implementation.md)
- [docs/plugins-spec.md](docs/plugins-spec.md)
- [docs/plugins-spec.zh-CN.md](docs/plugins-spec.zh-CN.md)
- [docs/schemas/open-design.plugin.v1.json](docs/schemas/open-design.plugin.v1.json)
- [packages/contracts/src/plugins/manifest.ts](packages/contracts/src/plugins/manifest.ts)
- [packages/contracts/tests/plugins-manifest.test.ts](packages/contracts/tests/plugins-manifest.test.ts)
- [packages/plugin-runtime/src/adapters/agent-skill.ts](packages/plugin-runtime/src/adapters/agent-skill.ts)
- [tools/pack/docker-compose.yml](tools/pack/docker-compose.yml)
- [tools/pack/helm/open-design/Chart.yaml](tools/pack/helm/open-design/Chart.yaml)
- [tools/pack/helm/open-design/values.yaml](tools/pack/helm/open-design/values.yaml)

</details>



The Plugin System provides the foundational mechanism by which Open Design (OD) extends its capabilities, unifying everything from design systems and prototypes to exports and integrations (such as Figma) into modular components [CHANGELOG.md:12-14](). This page serves as a high-level overview of the plugin engine, its manifests, runtime packages, registry protocols, marketplace publishing, snapshots, and workflow lanes.

For detailed technical specs, follow the child links below:
- **[Plugin Manifest & Protocol](#4.1)** — `open-design.json` manifest and `SKILL.md` protocol specs.
- **[Plugin Engine: Atoms, Snapshots & Installation](#4.2)** — Daemon plugin subsystem, atoms, pipelines, simulation, and snapshots.
- **[Official Plugins & Skills Catalog](#4.3)** — Catalog under `plugins/_official/`, community paths, and design templates.
- **[Authoring & Publishing a Plugin](#4.4)** — Creating plugins, CLI validation tools (`od plugin doctor`), and marketplace registry publishing.

---

## Architecture & Big Picture

Open Design approaches plugins through an agent-era lens: rather than running as local UI processes with proprietary RPC sockets, plugins represent packaged workflows and context bundles. The user or system selects a workflow, the daemon parses its manifest via `packages/plugin-runtime` and `apps/daemon/src/plugins/registry.ts`, and the code agent consumes the package through standard project generation pipelines [docs/plugins-spec.md:13-22](), [docs/plans/plugins-implementation.md:33-58]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Prompt or Marketplace Click"]
    end

    subgraph "CodeEntitySpace"
        Manifest["packages/contracts/src/plugins/manifest.ts"]
        Registry["apps/daemon/src/plugins/registry.ts"]
        Apply["apps/daemon/src/plugins/apply.ts"]
        SnapshotWriter["apps/daemon/src/plugins/snapshots.ts"]
    end

    UserQuery --> Registry
    Registry --> Manifest
    Manifest --> Apply
    Apply --> SnapshotWriter
```
Sources: [docs/plugins-spec.md:36-56](), [docs/plans/plugins-implementation.md:33-53]()

---

## Core Sub-Topics

### Manifests & Protocol
Plugins combine a portable `SKILL.md` file with an optional `open-design.json` sidecar. The sidecar provides structured marketplace metadata, typed input parameters via `PluginManifest`, and execution capabilities without breaking compatibility with standard agent runners [docs/plugins-spec.md:7-14](), [docs/plans/plugins-implementation.md:20-24](). The `PluginManifestSchema` in `packages/contracts/src/plugins/manifest.ts` defines the structure of `open-design.json`, including fields for `name`, `version`, `description`, `od` extension fields, and `pipeline` stages [packages/contracts/src/plugins/manifest.ts:139-176]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SkillFile["SKILL.md"]
        Sidecar["open-design.json"]
    end

    subgraph "CodeEntitySpace"
        AgentSkillAdapter["packages/plugin-runtime/adapters/agent-skill.ts"]
        PluginManifestSchema["packages/contracts/src/plugins/manifest.ts::PluginManifestSchema"]
    end

    SkillFile --> AgentSkillAdapter
    Sidecar --> PluginManifestSchema
    AgentSkillAdapter --> PluginManifestSchema
```
Sources: [docs/plugins-spec.md:7-10](), [docs/plans/plugins-implementation.md:20-34](), [packages/contracts/src/plugins/manifest.ts:139-176]()

### Plugin Engine: Atoms, Snapshots & Installation
The daemon centralizes stateful operations: `apps/daemon/src/plugins/installer.ts` handles acquisition (local folders, GitHub tarballs, and HTTPS archives), while `apps/daemon/src/plugins/snapshots.ts` manages the `applied_plugin_snapshots` persistence table [docs/plans/plugins-implementation.md:51-53](). The plugin engine orchestrates "atoms" which are named capabilities exposed by the OD daemon, such as `patch-edit` [apps/daemon/src/plugins/atoms/patch-edit.ts:1-42](), `token-map` [apps/daemon/src/plugins/atoms/token-map.ts:1-10](), and `build-test` [apps/daemon/src/plugins/atoms/build-test.ts:1-10](). These atoms can be assembled into pipelines with `repeat` and `until` expressions for iterative development loops [packages/contracts/src/plugins/manifest.ts:73-78](), [docs/plugins-spec.md:77-78](). The `doctorPlugin` function in `apps/daemon/src/plugins/doctor.ts` validates atom references and pipeline configurations [apps/daemon/src/plugins/doctor.ts:62-108]().

### Official Plugins & Skills Catalog
Official plugins, atoms, scenarios, and design templates reside in structured directories such as `plugins/_official/` and are exposed through the faceted gallery components in the UI (`CommunityView.tsx`) [apps/web/src/components/CommunityView.tsx:1-15](), [apps/web/tests/community-view.test.tsx:37-57]().

### Authoring & Publishing a Plugin
Plugin authors utilize the OD CLI toolchain (`od plugin doctor`, `od plugin simulate`, `od plugin publish`) to validate schemas, verify asset structures, and contribute to the community registry [docs/plans/plugins-implementation.md:57-57](). The `od plugin` subcommand in `apps/daemon/src/cli.ts` provides various functionalities for managing plugins, including `install`, `list`, `info`, `uninstall`, `apply`, and `doctor` [apps/daemon/src/cli.ts:141-164](). The `doctorPlugin` function [apps/daemon/src/plugins/doctor.ts:43-169]() performs comprehensive checks, including manifest validation, atom reference verification, and connector probe validation.

---

Sources:
[CHANGELOG.md:12-14]()
[docs/plugins-spec.md:7-22]()
[docs/plugins-spec.zh-CN.md:7-22]()
[docs/plans/plugins-implementation.md:20-58]()
[apps/daemon/src/plugins/installer.ts:1-15]()
[apps/web/src/components/CommunityView.tsx:1-15]()
[apps/web/tests/community-view.test.tsx:37-57]()
[packages/contracts/src/plugins/manifest.ts:139-176]()
[packages/contracts/src/plugins/manifest.ts:73-78]()
[docs/plugins-spec.md:77-78]()
[apps/daemon/src/plugins/atoms/patch-edit.ts:1-42]()
[apps/daemon/src/plugins/atoms/token-map.ts:1-10]()
[apps/daemon/src/plugins/atoms/build-test.ts:1-10]()
[apps/daemon/src/plugins/doctor.ts:43-169]()
[apps/daemon/src/plugins/doctor.ts:62-108]()
[apps/daemon/src/cli.ts:141-164]()

---

# Page: Plugin Manifest & Protocol

# Plugin Manifest & Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [apps/daemon/src/browser/browser-open.ts](apps/daemon/src/browser/browser-open.ts)
- [apps/daemon/src/browser/browser-use-diagnostics.ts](apps/daemon/src/browser/browser-use-diagnostics.ts)
- [apps/daemon/src/browser/index.ts](apps/daemon/src/browser/index.ts)
- [apps/daemon/src/critique/spawn-inputs.ts](apps/daemon/src/critique/spawn-inputs.ts)
- [apps/daemon/src/cwd-aliases.ts](apps/daemon/src/cwd-aliases.ts)
- [apps/daemon/src/daemon-startup.ts](apps/daemon/src/daemon-startup.ts)
- [apps/daemon/src/orbit-agent-summary.ts](apps/daemon/src/orbit-agent-summary.ts)
- [apps/daemon/src/orbit.ts](apps/daemon/src/orbit.ts)
- [apps/daemon/src/plugins/doctor.ts](apps/daemon/src/plugins/doctor.ts)
- [apps/daemon/src/plugins/trust.ts](apps/daemon/src/plugins/trust.ts)
- [apps/daemon/src/skills.ts](apps/daemon/src/skills.ts)
- [apps/daemon/tests/browser-open.test.ts](apps/daemon/tests/browser-open.test.ts)
- [apps/daemon/tests/browser-use-diagnostics.test.ts](apps/daemon/tests/browser-use-diagnostics.test.ts)
- [apps/daemon/tests/critique-spawn-inputs.test.ts](apps/daemon/tests/critique-spawn-inputs.test.ts)
- [apps/daemon/tests/cwd-aliases.test.ts](apps/daemon/tests/cwd-aliases.test.ts)
- [apps/daemon/tests/daemon-startup.test.ts](apps/daemon/tests/daemon-startup.test.ts)
- [apps/daemon/tests/orbit-agent-summary.test.ts](apps/daemon/tests/orbit-agent-summary.test.ts)
- [apps/daemon/tests/orbit.test.ts](apps/daemon/tests/orbit.test.ts)
- [apps/daemon/tests/plugins-genui-component.test.ts](apps/daemon/tests/plugins-genui-component.test.ts)
- [apps/daemon/tests/plugins-tool-token-gate.test.ts](apps/daemon/tests/plugins-tool-token-gate.test.ts)
- [apps/daemon/tests/plugins-trust.test.ts](apps/daemon/tests/plugins-trust.test.ts)
- [apps/daemon/tests/skills.test.ts](apps/daemon/tests/skills.test.ts)
- [apps/web/tests/components/SettingsDialog.orbit.test.tsx](apps/web/tests/components/SettingsDialog.orbit.test.tsx)
- [docs/critique-theater.md](docs/critique-theater.md)
- [docs/plans/plugins-implementation.md](docs/plans/plugins-implementation.md)
- [docs/plugins-spec.md](docs/plugins-spec.md)
- [docs/plugins-spec.zh-CN.md](docs/plugins-spec.zh-CN.md)
- [docs/schemas/open-design.plugin.v1.json](docs/schemas/open-design.plugin.v1.json)
- [packages/contracts/src/plugins/manifest.ts](packages/contracts/src/plugins/manifest.ts)
- [packages/contracts/tests/plugins-manifest.test.ts](packages/contracts/tests/plugins-manifest.test.ts)
- [packages/plugin-runtime/src/adapters/agent-skill.ts](packages/plugin-runtime/src/adapters/agent-skill.ts)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)
- [tools/pack/docker-compose.yml](tools/pack/docker-compose.yml)
- [tools/pack/helm/open-design/Chart.yaml](tools/pack/helm/open-design/Chart.yaml)
- [tools/pack/helm/open-design/values.yaml](tools/pack/helm/open-design/values.yaml)

</details>



This page provides full technical detail for the `open-design.json` manifest format, the `SKILL.md` protocol, the plugin apply pipeline, persistence, trust tiers, and capability vocabulary within Open Design (OD) [docs/plugins-spec.md:1-9]().

---

## 1. Protocol Overview

Open Design's plugin system treats **everything as a plugin** [CHANGELOG.md:23](). A plugin is the fundamental unit of distribution, bundling one or more skills alongside optional design system references, craft rules, Claude-plugin assets, preview samples, and marketplace metadata [docs/plugins-spec.md:7]().

The core architectural invariant is that **`SKILL.md` is the floor; `open-design.json` is a sidecar; never bidirectionally couple** [docs/plans/plugins-implementation.md:20](). Any folder containing a `SKILL.md` functions as a plain agent skill in external tools (Claude Code, Cursor, Codex, etc.) [docs/plugins-spec.md:9](). Adding `open-design.json` is purely additive, unlocking marketplace cards, previews, one-click "use" flows, and typed context-chip strips without altering how the underlying skill executes [docs/plugins-spec.md:9]().

### Plugin Directory Layout

```text
plugins/your-plugin/
├── SKILL.md                    # Required: Agent skill definition with frontmatter
├── open-design.json            # Optional: OD-specific manifest metadata
├── assets/                     # Optional: Assets like seed files or images
│   └── template.html
├── references/                 # Optional: Markdown references or contextual docs
│   ├── layouts.md
│   └── checklist.md
└── example.html                # Optional: Preview sample asset
```

Sources: [docs/plugins-spec.md:7-9](), [docs/plans/plugins-implementation.md:20]()

---

## 2. Plugin Manifest (`open-design.json`)

The `open-design.json` manifest defines plugin metadata, capability declarations, contextual references, pipelines, and UI integration points. It is validated against the **PluginManifestSchema** defined in `packages/contracts/src/plugins/manifest.ts`.

### PluginManifest Zod Schema

The schema is permissive on top-level fields to support multiple adapter inputs (such as synthesized data from `SKILL.md` frontmatter or Claude plugin manifests) [packages/contracts/src/plugins/manifest.ts:3-7]().

```typescript
// packages/contracts/src/plugins/manifest.ts
export const PluginManifestSchema = z.object({
  $schema:     z.string().optional(),
  specVersion: OpenDesignSpecVersionSchema.optional(),
  name:        z.string().min(1).regex(/^[a-z0-9][a-z0-9._-]*$/),
  title:       z.string().optional(),
  title_i18n:  LocalizedTextSchema.optional(),
  version:     z.string().min(1),
  description: z.string().optional(),
  description_i18n: LocalizedTextSchema.optional(),
  author:   z.object({ /* name, url */ }).passthrough().optional(),
  license:  z.string().optional(),
  homepage: z.string().optional(),
  icon:     z.string().optional(),
  tags:     z.array(z.string()).optional(),
  compat: z.object({
    agentSkills:   z.array(RefPathSchema).optional(),
    claudePlugins: z.array(RefPathSchema).optional(),
  }).passthrough().optional(),
  od: z.object({ /* see extension fields */ }).passthrough().optional(),
}).passthrough();
```

Sources: [packages/contracts/src/plugins/manifest.ts:139-194]()

### Base Agent Skill Frontmatter & Adapter

`SKILL.md` contains YAML frontmatter compatible with external agent runners. The runtime parser `adaptAgentSkill()` in `packages/plugin-runtime/src/adapters/agent-skill.ts` synthesizes a schema-valid `PluginManifest` from `SKILL.md` `od:` frontmatter [docs/plans/plugins-implementation.md:20]().

The `SkillFrontmatter` type in `apps/daemon/src/skills.ts` defines the expected structure for `SKILL.md` frontmatter, including localized fields and an `od` block for Open Design specific extensions [apps/daemon/src/skills.ts:39-55]().

### OD Extension Fields (`od` block)

The `od` object inside the manifest or `SKILL.md` frontmatter extends the agent skill with OD-specific metadata and runtime wiring:

| Field | Type | Description | Source |
| :--- | :--- | :--- | :--- |
| `kind` | `'skill'` \| `'scenario'` \| `'atom'` \| `'bundle'` | Identifies plugin category | [packages/contracts/src/plugins/manifest.ts:166]() |
| `taskKind` | `'new-generation'` \| `'code-migration'` \| `'figma-migration'` \| `'tune-collab'` | Specifies high-level task scenario | [packages/contracts/src/plugins/manifest.ts:167]() |
| `mode` | `string` | Output mode (`prototype`, `deck`, `template`, `design-system`) | [packages/contracts/src/plugins/manifest.ts:168]() |
| `platform` | `string` | Target platform (e.g., `desktop`, `web`) | [packages/contracts/src/plugins/manifest.ts:169]() |
| `scenario` | `string` | Optional scenario category | [packages/contracts/src/plugins/manifest.ts:170]() |
| `engineRequirements.od` | `string` | Engine version requirements | [packages/contracts/src/plugins/manifest.ts:171-173]() |
| `preview` | `{ type, entry, poster, video, gif, motion }` | Preview asset info | [packages/contracts/src/plugins/manifest.ts:174-183]() |
| `useCase` | `{ query, exampleOutputs }` | User-facing query templates and example files | [packages/contracts/src/plugins/manifest.ts:184-191]() |
| `inputs` | `InputField[]` | Structured input form fields | [packages/contracts/src/plugins/manifest.ts:194]() |
| `pipeline` | `PluginPipeline` | Defines ordered pipeline stages and atoms | [packages/contracts/src/plugins/manifest.ts:197]() |
| `capabilities` | `string[]` | Declared required capabilities (e.g., `fs:read`) | [packages/contracts/src/plugins/manifest.ts:198]() |
| `genui.surfaces` | `GenUISurfaceSpec[]` | Generative UI surfaces (forms, choices) | [packages/contracts/src/plugins/manifest.ts:199]() |

Sources: [packages/contracts/src/plugins/manifest.ts:160-205](), [docs/plugins-spec.md:74-81](), [apps/daemon/src/skills.ts:39-55]()

---

## 3. Trust Tiers

Plugins are assigned trust tiers (`bundled`, `trusted`, `restricted`) which govern their capability permissions and installation scope [packages/contracts/src/plugins/installed.ts:38](), [apps/daemon/src/plugins/trust.ts:4-9]():

- **`bundled`**: Official preinstalled plugins registered on daemon boot from `plugins/_official/` [apps/daemon/src/plugins/bundled.ts:1-12]().
- **`trusted`**: Local installs or explicitly approved marketplace plugins [apps/daemon/src/plugins/trust.ts:4-7]().
- **`restricted`**: Default for marketplace/GitHub installs until explicitly trusted [apps/daemon/src/plugins/trust.ts:9](). `restricted` plugins only receive the `prompt:inject` capability by default [apps/daemon/src/plugins/trust.ts:23]().

Sources: [apps/daemon/src/plugins/trust.ts:1-33](), [apps/daemon/src/plugins/bundled.ts:1-12](), [packages/contracts/src/plugins/installed.ts:38]()

---

## 4. Capability Vocabulary

Capabilities govern what actions and resources an applied plugin can access:

| Capability | Description |
| :--- | :--- |
| `prompt:inject` | Standard permission to inject content into prompts |
| `fs:read` / `fs:write` | Filesystem access to project workspace |
| `network` | Outbound network access |
| `connector:<id>` | Access to a specific data connector (e.g., `connector:github`) |
| `mcp:<name>` | Access to a specific MCP server |
| `genui:*` | Permission to trigger Generative UI surfaces |

The `validateCapabilityList` function in `apps/daemon/src/plugins/trust.ts` enforces this vocabulary [apps/daemon/src/plugins/trust.ts:108-141]().

Sources: [apps/daemon/src/plugins/trust.ts:37-60](), [docs/plans/plugins-implementation.md:55-56]()

---

## 5. Plugin Application & Execution Pipeline

The plugin application process bridges static plugin assets and dynamic agent runs.

### Pure Apply Function

`applyPlugin()` in `apps/daemon/src/plugins/apply.ts` is a pure function (FS- and DB-free) [docs/plans/plugins-implementation.md:21](). It validates inputs against `manifest.od.inputs`, resolves context references, and returns an `ApplyResult` [apps/daemon/src/plugins/apply.ts:123-140]().

### Snapshot Persistence Contract

According to invariant I3, `AppliedPluginSnapshot` is the only contract between "plugin" and "run" [docs/plans/plugins-implementation.md:22](). `apps/daemon/src/plugins/snapshots.ts` is the exclusive module permitted to issue `INSERT/UPDATE` statements against the `applied_plugin_snapshots` table [docs/plans/plugins-implementation.md:68]().

### Natural Language Space to Code Entity Space: Application Flow

```mermaid
graph TD
    UserIntent[""User Intent (Natural Language)""] --> PluginSelection[""Plugin Selection (UI/CLI)""]
    PluginSelection --> PluginManifestFile[""open-design.json (PluginManifest)""]
    PluginSelection --> SKILL_MD_File[""SKILL.md (Frontmatter)""]

    PluginManifestFile --> PluginManifestSchema[""packages/contracts/src/plugins/manifest.ts::PluginManifestSchema""]
    SKILL_MD_File --> AgentSkillAdapter[""packages/plugin-runtime/src/adapters/agent-skill.ts::adaptAgentSkill()""]

    PluginManifestSchema --> ApplyEngine[""apps/daemon/src/plugins/apply.ts::applyPlugin()""]
    AgentSkillAdapter --> ApplyEngine

    ApplyEngine --> SnapshotWriter[""apps/daemon/src/plugins/snapshots.ts::createSnapshot()""]
    SnapshotWriter --> AppliedPluginSnapshotsTable[""SQLite: applied_plugin_snapshots""]

    AppliedPluginSnapshotsTable --> PromptComposer[""apps/daemon/src/prompts/composeSystemPrompt()""]
    PromptComposer --> AgentExecution[""Agent Runner / Code Agent""]

    subgraph "Code Entity Space"
        PluginManifestSchema
        AgentSkillAdapter
        ApplyEngine
        SnapshotWriter
        PromptComposer
    end

    style AppliedPluginSnapshotsTable stroke-dasharray: 5 5
```

Sources: [docs/plans/plugins-implementation.md:21-24](), [apps/daemon/src/plugins/apply.ts:108-140](), [apps/daemon/src/plugins/snapshots.ts:70-136]()

---

## 6. Plugin Lifecycle, Persistence & Bundled Registration

The daemon manages plugins across three primary lifecycle phases: registration, application, and garbage collection.

### Persistence Schema

Plugin state is stored in SQLite (`apps/daemon/src/plugins/persistence.ts`), including `installed_plugins`, `plugin_marketplaces`, and `applied_plugin_snapshots` [apps/daemon/src/plugins/persistence.ts:17-95]().

### Bundled Boot Walker

On daemon startup, `registerBundledPlugins()` in `apps/daemon/src/plugins/bundled.ts` scans `plugins/_official/**` for valid `SKILL.md` and `open-design.json` pairs, registering them under `source_kind='bundled'` and `trust='bundled'` [apps/daemon/src/plugins/bundled.ts:1-12]().

### Natural Language Space to Code Entity Space: Boot & Registry Integration

```mermaid
graph LR
    subgraph "Natural Language Space"
        CLICommand[""od plugin install / list / apply""]
        UIAction[""Marketplace 'Use' Action""]
        DaemonStartup[""Daemon Startup""]
    end

    subgraph "Code Entity Space"
        BundledWalker[""apps/daemon/src/plugins/bundled.ts::registerBundledPlugins()""]
        RegistryModule[""apps/daemon/src/plugins/registry.ts::upsertInstalledPlugin()""]
        InstalledPluginsTable[""SQLite: installed_plugins""]
        ResolveSnapshot[""apps/daemon/src/plugins/resolve-snapshot.ts::resolvePluginSnapshot()""]
    end

    CLICommand --> RegistryModule
    UIAction --> ResolveSnapshot
    DaemonStartup --> BundledWalker
    BundledWalker --> RegistryModule
    RegistryModule --> InstalledPluginsTable
    InstalledPluginsTable --> ResolveSnapshot

    style InstalledPluginsTable stroke-dasharray: 5 5
```

Sources: [apps/daemon/src/plugins/bundled.ts:1-60](), [apps/daemon/src/plugins/registry.ts](), [apps/daemon/src/plugins/persistence.ts:17-42](), [apps/daemon/src/plugins/resolve-snapshot.ts:1-120]()

---

# References

- `packages/contracts/src/plugins/manifest.ts`: PluginManifest schema definition [139-194]()
- `packages/plugin-runtime/src/adapters/agent-skill.ts`: Agent skill adapter implementation [1-80]()
- `apps/daemon/src/skills.ts`: Skill registry and `SKILL.md` frontmatter parsing [1-169]()
- `apps/daemon/src/plugins/apply.ts`: Pure plugin application pipeline [1-165]()
- `apps/daemon/src/plugins/snapshots.ts`: Snapshot writer and persistence contracts [1-169]()
- `apps/daemon/src/plugins/persistence.ts`: Plugin-system SQLite migrations [1-154]()
- `apps/daemon/src/plugins/bundled.ts`: Official bundled plugin boot walker [1-171]()
- `apps/daemon/src/plugins/trust.ts`: Capability and trust tier validation logic [1-141]()
- `docs/plugins-spec.md`: Plugin & marketplace protocol specification [1-82]()
- `docs/plans/plugins-implementation.md`: Layered architecture and implementation roadmap [1-80]()

---

# Page: Plugin Engine: Atoms, Snapshots & Installation

# Plugin Engine: Atoms, Snapshots & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/bake-previews/action.yml](.github/actions/bake-previews/action.yml)
- [.github/workflows/bake-plugin-previews-automerge.yml](.github/workflows/bake-plugin-previews-automerge.yml)
- [.github/workflows/bake-plugin-previews-gc.yml](.github/workflows/bake-plugin-previews-gc.yml)
- [.github/workflows/bake-plugin-previews-pr.yml](.github/workflows/bake-plugin-previews-pr.yml)
- [.github/workflows/bake-plugin-previews-release.yml](.github/workflows/bake-plugin-previews-release.yml)
- [.github/workflows/bake-plugin-previews.yml](.github/workflows/bake-plugin-previews.yml)
- [CONTEXT.md](CONTEXT.md)
- [apps/daemon/src/cli.ts](apps/daemon/src/cli.ts)
- [apps/daemon/src/plugins/atoms/build-test.ts](apps/daemon/src/plugins/atoms/build-test.ts)
- [apps/daemon/src/plugins/atoms/patch-edit.ts](apps/daemon/src/plugins/atoms/patch-edit.ts)
- [apps/daemon/src/plugins/atoms/token-map.ts](apps/daemon/src/plugins/atoms/token-map.ts)
- [apps/daemon/src/plugins/context-craft.ts](apps/daemon/src/plugins/context-craft.ts)
- [apps/daemon/src/plugins/events.ts](apps/daemon/src/plugins/events.ts)
- [apps/daemon/src/plugins/gc.ts](apps/daemon/src/plugins/gc.ts)
- [apps/daemon/src/plugins/index.ts](apps/daemon/src/plugins/index.ts)
- [apps/daemon/src/plugins/installer.ts](apps/daemon/src/plugins/installer.ts)
- [apps/daemon/src/plugins/resolve-snapshot.ts](apps/daemon/src/plugins/resolve-snapshot.ts)
- [apps/daemon/src/plugins/snapshots.ts](apps/daemon/src/plugins/snapshots.ts)
- [apps/daemon/src/plugins/stats.ts](apps/daemon/src/plugins/stats.ts)
- [apps/daemon/src/plugins/until.ts](apps/daemon/src/plugins/until.ts)
- [apps/daemon/src/routes/plugins/assets.ts](apps/daemon/src/routes/plugins/assets.ts)
- [apps/daemon/src/routes/plugins/index.ts](apps/daemon/src/routes/plugins/index.ts)
- [apps/daemon/src/routes/plugins/marketplaces.ts](apps/daemon/src/routes/plugins/marketplaces.ts)
- [apps/daemon/src/services/plugin-installation.ts](apps/daemon/src/services/plugin-installation.ts)
- [apps/daemon/src/services/plugin-share-tasks.ts](apps/daemon/src/services/plugin-share-tasks.ts)
- [apps/daemon/tests/cli-startup.test.ts](apps/daemon/tests/cli-startup.test.ts)
- [apps/daemon/tests/media-generate-structured-error.test.ts](apps/daemon/tests/media-generate-structured-error.test.ts)
- [apps/daemon/tests/plugins-asset-route.test.ts](apps/daemon/tests/plugins-asset-route.test.ts)
- [apps/daemon/tests/plugins-build-test.test.ts](apps/daemon/tests/plugins-build-test.test.ts)
- [apps/daemon/tests/plugins-context-craft.test.ts](apps/daemon/tests/plugins-context-craft.test.ts)
- [apps/daemon/tests/plugins-dod-e2e.test.ts](apps/daemon/tests/plugins-dod-e2e.test.ts)
- [apps/daemon/tests/plugins-duplicate-project.test.ts](apps/daemon/tests/plugins-duplicate-project.test.ts)
- [apps/daemon/tests/plugins-events-buffer.test.ts](apps/daemon/tests/plugins-events-buffer.test.ts)
- [apps/daemon/tests/plugins-events-purge.test.ts](apps/daemon/tests/plugins-events-purge.test.ts)
- [apps/daemon/tests/plugins-events-stats.test.ts](apps/daemon/tests/plugins-events-stats.test.ts)
- [apps/daemon/tests/plugins-genui-spec-enrichment.test.ts](apps/daemon/tests/plugins-genui-spec-enrichment.test.ts)
- [apps/daemon/tests/plugins-installer-archive.test.ts](apps/daemon/tests/plugins-installer-archive.test.ts)
- [apps/daemon/tests/plugins-patch-edit-atomic.test.ts](apps/daemon/tests/plugins-patch-edit-atomic.test.ts)
- [apps/daemon/tests/plugins-patch-edit.test.ts](apps/daemon/tests/plugins-patch-edit.test.ts)
- [apps/daemon/tests/plugins-preview-route.test.ts](apps/daemon/tests/plugins-preview-route.test.ts)
- [apps/daemon/tests/plugins-snapshot-gc.test.ts](apps/daemon/tests/plugins-snapshot-gc.test.ts)
- [apps/daemon/tests/plugins-snapshots.test.ts](apps/daemon/tests/plugins-snapshots.test.ts)
- [apps/daemon/tests/plugins-stats.test.ts](apps/daemon/tests/plugins-stats.test.ts)
- [apps/daemon/tests/plugins-token-map.test.ts](apps/daemon/tests/plugins-token-map.test.ts)
- [apps/daemon/tests/plugins-uninstall-traversal.test.ts](apps/daemon/tests/plugins-uninstall-traversal.test.ts)
- [apps/web/src/components/CommunityTemplatePreview.tsx](apps/web/src/components/CommunityTemplatePreview.tsx)
- [apps/web/src/components/CommunityView.tsx](apps/web/src/components/CommunityView.tsx)
- [apps/web/src/components/GenUISurfaceRenderer.tsx](apps/web/src/components/GenUISurfaceRenderer.tsx)
- [apps/web/src/components/PluginInputsForm.tsx](apps/web/src/components/PluginInputsForm.tsx)
- [apps/web/src/i18n/plugin-content.ts](apps/web/src/i18n/plugin-content.ts)
- [apps/web/src/styles/home/plugin-marketplace-demo.css](apps/web/src/styles/home/plugin-marketplace-demo.css)
- [apps/web/tests/community-view.test.tsx](apps/web/tests/community-view.test.tsx)
- [apps/web/tests/components/GenUISurfaceRenderer.diff-review.test.tsx](apps/web/tests/components/GenUISurfaceRenderer.diff-review.test.tsx)
- [apps/web/tests/components/GenUISurfaceRenderer.schema-form.test.tsx](apps/web/tests/components/GenUISurfaceRenderer.schema-form.test.tsx)
- [apps/web/tests/components/PluginInputsForm.test.tsx](apps/web/tests/components/PluginInputsForm.test.tsx)
- [apps/web/tests/runtime/srcdoc-deck-bridge-scroll-container.test.ts](apps/web/tests/runtime/srcdoc-deck-bridge-scroll-container.test.ts)
- [apps/web/tests/styles/plugin-detail-scroll.test.ts](apps/web/tests/styles/plugin-detail-scroll.test.ts)
- [data/plugin-previews/manifest.json](data/plugin-previews/manifest.json)
- [e2e/tests/scripts/bake-plugin-previews.test.ts](e2e/tests/scripts/bake-plugin-previews.test.ts)
- [packages/contracts/src/plugins/apply.ts](packages/contracts/src/plugins/apply.ts)
- [plugins/_official/examples/video-hyperframes/example.html](plugins/_official/examples/video-hyperframes/example.html)
- [plugins/_official/scenarios/od-default/open-design.json](plugins/_official/scenarios/od-default/open-design.json)
- [scripts/bake-plugin-previews.mjs](scripts/bake-plugin-previews.mjs)
- [scripts/check-plugin-preview-manifest.ts](scripts/check-plugin-preview-manifest.ts)
- [scripts/plugin-previews-diff.mjs](scripts/plugin-previews-diff.mjs)
- [scripts/plugin-previews-gc.mjs](scripts/plugin-previews-gc.mjs)

</details>



## Purpose and Scope
This page documents the daemon plugin subsystem of Open Design, covering atomic operations (`patch-edit`, `token-map`, `build-test`, `auto-surfaces`), pipeline simulation and `until`-expressions, event ring buffers and execution stats, snapshot creation, persistence, and garbage collection (GC), the installer subsystem supporting local, GitHub, and HTTPS archives, and the automated plugin preview bake pipeline.

---

## 1. Plugin Atoms & Runtime Primitives
Plugin atoms represent reusable, deterministic execution units that can be composed into higher-level workflows or invoked directly by agents. The daemon plugin module exports these atoms alongside core validation, packing, and diffing engines [apps/daemon/src/plugins/index.ts:1-112]().

The primary built-in atoms include:
- **`patch-edit`**: Applies structured file patches or edits to workspace artifacts [apps/daemon/src/plugins/atoms/patch-edit.ts]().
- **`token-map`**: Maps design system tokens (colors, typography, spacing) across source trees [apps/daemon/src/plugins/atoms/token-map.ts]().
- **`build-test`**: Validates artifact compilation, running syntax and deliverable checks [apps/daemon/src/plugins/atoms/build-test.ts]().
- **`auto-surfaces`**: Automatically derives GenUI interactive surfaces or prompt inputs from plugin definitions [apps/daemon/src/plugins/apply.ts:44-44]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["RegistryView"] --> B["applyPlugin()"]
        B --> C["resolveAppliedPipeline()"]
        C --> D["deriveAutoAtomSurfaces()"]
        D --> E["plugins/atoms/patch-edit.ts"]
        D --> F["plugins/atoms/token-map.ts"]
        D --> G["plugins/atoms/build-test.ts"]
    end
```

Sources: [apps/daemon/src/plugins/index.ts:75-86](), [apps/daemon/src/plugins/apply.ts:44-44](), [apps/daemon/src/plugins/atoms/patch-edit.ts](), [apps/daemon/src/plugins/atoms/token-map.ts](), [apps/daemon/src/plugins/atoms/build-test.ts]()

---

## 2. Pipeline Simulation, Until-Expressions & Execution Flow
Pipelines chain multiple processing stages together. The simulation subsystem enables dry-running pipelines and evaluating intermediate stage outputs without executing side effects [apps/daemon/src/plugins/index.ts:47-54]().

- **`simulatePipeline`**: Executes stages sequentially using provided stage signal providers [apps/daemon/src/plugins/index.ts:48-54]().
- **`until`-expressions**: Declarative termination conditions evaluated between pipeline steps, allowing dynamic loop breaking or retry triggers based on emitted property matches [apps/daemon/src/plugins/until.ts]() (see also [apps/daemon/src/plugins/index.ts:112-112]()).

```mermaid
graph TD
    subgraph "Natural Language & Code Space"
        H["PipelineDefinition"] --> I["simulatePipeline()"]
        I --> J["StageSignalProvider"]
        J --> K["UntilExpressionEvaluator (plugins/until.ts)"]
        K -->|ConditionMet| L["TerminatePipeline"]
        K -->|ConditionUnmet| M["AdvanceNextStage"]
    end
```

Sources: [apps/daemon/src/plugins/index.ts:47-54](), [apps/daemon/src/plugins/index.ts:112-112](), [apps/daemon/src/plugins/until.ts]()

---

## 3. Event Ring Buffer, Observability & Stats
The plugin runtime maintains an in-memory event ring buffer to track plugin lifecycle events (installs, upgrades, errors, and hook triggers) for observability and client streaming.

Key functions exposed in `apps/daemon/src/plugins/events.ts` [apps/daemon/src/plugins/index.ts:63-74]():
- **`recordPluginEvent`**: Appends telemetry and execution events to the ring buffer [apps/daemon/src/plugins/events.ts:70-71]().
- **`pluginEventSnapshot`**: Captures a point-in-time array of buffered events [apps/daemon/src/plugins/events.ts:70-71]().
- **`summarisePluginEvents`**: Aggregates buffer statistics (counts by kind, error rates) [apps/daemon/src/plugins/events.ts:70-71]().
- **`purgePluginEventBuffer`**: Clears historical events up to retention limits [apps/daemon/src/plugins/events.ts:70-71]().

```mermaid
graph LR
    subgraph "Event Subsystem"
        N["PluginAction"] --> O["recordPluginEvent()"]
        O --> P["RingBufferMemory (plugins/events.ts)"]
        P --> Q["summarisePluginEvents()"]
        P --> R["subscribePluginEvents()"]
    end
```

Sources: [apps/daemon/src/plugins/index.ts:63-74](), [apps/daemon/src/plugins/events.ts:70-71]()

---

## 4. Snapshots, Persistence & Garbage Collection (GC)
To guarantee deterministic generation runs, plugin state and active inputs are locked into immutable snapshots [apps/daemon/src/plugins/resolve-snapshot.ts:1-22]().

- **`createSnapshot` / `getSnapshot`**: Persist and retrieve applied plugin states mapped to projects, conversations, or runs [apps/daemon/src/plugins/snapshots.ts]().
- **Garbage Collection (`gc.ts`)**: Scans unreferenced plugin snapshots and cleans up orphaned storage assets when projects or conversations are deleted [apps/daemon/src/plugins/index.ts:101-101]().

```mermaid
graph TD
    subgraph "Persistence & GC"
        S["POST /api/runs"] --> T["resolveSnapshot() (plugins/resolve-snapshot.ts)"]
        T --> U["applyPlugin()"]
        U --> V["createSnapshot() (plugins/snapshots.ts)"]
        V --> W["sqlite:snapshots"]
        W --> X["gc.ts:purgeOrphanedSnapshots()"]
    end
```

Sources: [apps/daemon/src/plugins/resolve-snapshot.ts:1-22](), [apps/daemon/src/plugins/index.ts:101-101](), [apps/daemon/src/plugins/snapshots.ts](), [apps/daemon/src/plugins/gc.ts]()

---

## 5. Installer Subsystem & Marketplace Integration
The plugin installer (`installer.ts`) processes three primary installation sources with strict security and validation rules [apps/daemon/src/plugins/installer.ts:1-16]():

1.  **Local Folders**: Local copy backends with path-traversal checks.
2.  **GitHub Sources (`github:owner/repo[@ref][/subpath]`)**: Translated to `codeload.github.com` tarball URLs [apps/daemon/src/plugins/installer.ts:123-126]().
3.  **HTTPS Archives (`https://…tar.gz` / `…tgz`)**: Streamed directly into temporary extraction directories.

### Security & Hard Constraints
- **Path Traversal Protection**: Rejects `..` segments or absolute path escape attempts.
- **Symlink Rejection**: Refuses archives containing symbolic or hard links to prevent host file system leakage [apps/daemon/src/plugins/installer.ts:15-15]().
- **Size Caps**: Defaults to a **50 MiB** extracted tree size limit (`DEFAULT_MAX_BYTES`) [apps/daemon/src/plugins/installer.ts:120-120]().
- **Integrity**: Validates manifest structure and checks destination conflicts before updating the `installed_plugins` table and lockfile [apps/daemon/src/plugins/installer.ts:44-46]().

```mermaid
graph TD
    subgraph "Installer Subsystem"
        Y["InstallRequest: source"] --> Z["installPlugin() (plugins/installer.ts)"]
        Z --> AA{SourceType}
        AA -->|LocalPath| AB["CopyDirectory"]
        AA -->|GitHub| AC["FetchCodeloadTarball"]
        AA -->|HTTPS| AD["StreamTarball"]
        AC --> AE["TarExtract (Strict Mode)"]
        AD --> AE
        AB --> AF["ValidateManifest & Size Caps"]
        AE --> AF
        AF --> AG["upsertInstalledPlugin()"]
    end
```

Sources: [apps/daemon/src/plugins/installer.ts:1-16](), [apps/daemon/src/plugins/installer.ts:120-126]()

---

## 6. Plugin Preview Bake Pipeline
To avoid GPU-heavy real-time iframe rendering in the Home gallery, the bake pipeline (`scripts/bake-plugin-previews.mjs`) pre-renders hover-pan interactions into optimized VP9 `.webm` video clips and JPEG posters [scripts/bake-plugin-previews.mjs:1-36](). The `data/plugin-previews/manifest.json` file stores metadata about these baked previews [data/plugin-previews/manifest.json:1-174]().

### Bake Execution Flow
1.  **Headless Chrome (CDP)**: Loads the served preview URL via the daemon's asset-cache routing [scripts/bake-plugin-previews.mjs:14-16]().
2.  **Pre-scrolling & Webfonts**: Triggers lazy-loaded assets and enforces CJK/custom webfont loading to prevent tofu artifacts [scripts/bake-plugin-previews.mjs:17-47]().
3.  **Capture Modes**: Supports both vertical scrolling and 16:9 slide-walk (`deck`) modes based on manifest declarations or viewport dimensions [scripts/bake-plugin-previews.mjs:48-78]().
4.  **Encoding & Manifest**: Encodes VFR frames into a compressed `.webm` and outputs a updated `manifest.json` tracking hashes and durations [scripts/bake-plugin-previews.mjs:17-36](). This process is managed by a GitHub Actions workflow [.github/workflows/bake-plugin-previews.yml:1-133]().

```mermaid
graph TD
    subgraph "Preview Bake Pipeline"
        AH["Headless Chrome"] --> AI["CDP Screencast"]
        AI --> AJ{Mode Detection}
        AJ -->|Scroll| AK["Linear Wheel Pan"]
        AJ -->|Deck| AL["Slide-Walk Advance"]
        AK --> AM["FFmpeg VP9 Encoder"]
        AL --> AM
        AM --> AN[".webm Video & .jpg Poster"]
        AN --> AO["data/plugin-previews/manifest.json"]
    end
```

Sources: [scripts/bake-plugin-previews.mjs:1-36](), [data/plugin-previews/manifest.json:1-174](), [.github/workflows/bake-plugin-previews.yml:1-133]()

---

# Page: Official Plugins & Skills Catalog

# Official Plugins & Skills Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/bake-previews/action.yml](.github/actions/bake-previews/action.yml)
- [.github/workflows/bake-plugin-previews-automerge.yml](.github/workflows/bake-plugin-previews-automerge.yml)
- [.github/workflows/bake-plugin-previews-gc.yml](.github/workflows/bake-plugin-previews-gc.yml)
- [.github/workflows/bake-plugin-previews-pr.yml](.github/workflows/bake-plugin-previews-pr.yml)
- [.github/workflows/bake-plugin-previews-release.yml](.github/workflows/bake-plugin-previews-release.yml)
- [.github/workflows/bake-plugin-previews.yml](.github/workflows/bake-plugin-previews.yml)
- [apps/daemon/src/browser/browser-open.ts](apps/daemon/src/browser/browser-open.ts)
- [apps/daemon/src/browser/browser-use-diagnostics.ts](apps/daemon/src/browser/browser-use-diagnostics.ts)
- [apps/daemon/src/browser/index.ts](apps/daemon/src/browser/index.ts)
- [apps/daemon/src/critique/spawn-inputs.ts](apps/daemon/src/critique/spawn-inputs.ts)
- [apps/daemon/src/cwd-aliases.ts](apps/daemon/src/cwd-aliases.ts)
- [apps/daemon/src/daemon-startup.ts](apps/daemon/src/daemon-startup.ts)
- [apps/daemon/src/orbit-agent-summary.ts](apps/daemon/src/orbit-agent-summary.ts)
- [apps/daemon/src/orbit.ts](apps/daemon/src/orbit.ts)
- [apps/daemon/src/skills.ts](apps/daemon/src/skills.ts)
- [apps/daemon/tests/browser-open.test.ts](apps/daemon/tests/browser-open.test.ts)
- [apps/daemon/tests/browser-use-diagnostics.test.ts](apps/daemon/tests/browser-use-diagnostics.test.ts)
- [apps/daemon/tests/critique-spawn-inputs.test.ts](apps/daemon/tests/critique-spawn-inputs.test.ts)
- [apps/daemon/tests/cwd-aliases.test.ts](apps/daemon/tests/cwd-aliases.test.ts)
- [apps/daemon/tests/daemon-startup.test.ts](apps/daemon/tests/daemon-startup.test.ts)
- [apps/daemon/tests/orbit-agent-summary.test.ts](apps/daemon/tests/orbit-agent-summary.test.ts)
- [apps/daemon/tests/orbit.test.ts](apps/daemon/tests/orbit.test.ts)
- [apps/daemon/tests/skills.test.ts](apps/daemon/tests/skills.test.ts)
- [apps/web/src/components/IframeKeepAlivePool.tsx](apps/web/src/components/IframeKeepAlivePool.tsx)
- [apps/web/src/components/SkillsSection.tsx](apps/web/src/components/SkillsSection.tsx)
- [apps/web/src/styles/viewer/memory.css](apps/web/src/styles/viewer/memory.css)
- [apps/web/tests/components/App.previewKeepAlive.test.tsx](apps/web/tests/components/App.previewKeepAlive.test.tsx)
- [apps/web/tests/components/DesignSystemsSection.test.tsx](apps/web/tests/components/DesignSystemsSection.test.tsx)
- [apps/web/tests/components/SettingsDialog.orbit.test.tsx](apps/web/tests/components/SettingsDialog.orbit.test.tsx)
- [apps/web/tests/components/SkillsSection.test.tsx](apps/web/tests/components/SkillsSection.test.tsx)
- [data/plugin-previews/manifest.json](data/plugin-previews/manifest.json)
- [docs/critique-theater.md](docs/critique-theater.md)
- [plugins/_official/examples/video-hyperframes/example.html](plugins/_official/examples/video-hyperframes/example.html)
- [scripts/bake-plugin-previews.mjs](scripts/bake-plugin-previews.mjs)
- [scripts/check-plugin-preview-manifest.ts](scripts/check-plugin-preview-manifest.ts)
- [scripts/plugin-previews-diff.mjs](scripts/plugin-previews-diff.mjs)
- [scripts/plugin-previews-gc.mjs](scripts/plugin-previews-gc.mjs)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>





This page serves as a technical reference for all official plugins, community extensions, specifications, the `skills/` library, and the `design-templates/` catalog bundled with Open Design. These subsystems govern how atomic operations, end-to-end scenarios, functional skills, and design-template assets are registered, scanned, snapshotted, and executed by the daemon (`apps/daemon/src/`) and web frontend (`apps/web/src/`).

---

## Plugin Lifecycle and Persistence

The Open Design plugin system manages plugins through a lifecycle of registration, application, and snapshotting. Bundled plugins are discovered at daemon startup by `registerBundledPlugins()` [apps/daemon/src/skills.ts:169-170]().

### Registration and Persistence
The daemon scans `plugins/_official/` for directories containing an `open-design.json` manifest and a `SKILL.md` [apps/daemon/src/skills.ts:169-170](). These are registered into the `installed_plugins` SQLite table with `source_kind='bundled'` [apps/daemon/src/skills.ts:169-170]().

### Snapshotting for Reproducibility
When a plugin is selected, the system runs `applyPlugin()` to validate inputs against the manifest [apps/daemon/src/skills.ts:169-170](). The result is persisted as an `applied_plugin_snapshot`. This snapshot captures the exact state of the plugin (version, inputs, resolved context) to ensure historical reproducibility even if the underlying plugin is updated later [apps/daemon/src/skills.ts:169-170]().

### Plugin Data Flow Diagram
Title: "Plugin Lifecycle and Persistence Flow"
```mermaid
graph TD
    subgraph "Filesystem"
        [BundledDir] --> ["plugins/_official/"]
        [ManifestFile] --> ["open-design.json"]
        [SkillFile] --> ["SKILL.md"]
    end

    subgraph "Daemon Registry apps/daemon/src/plugins/"
        [BundledWalker] --> [registerBundledPlugins]
        [Registry] --> [registry_ts]
        [Persistence] --> [persistence_ts]
        [Apply] --> [applyPlugin]
        [Snapshots] --> [createSnapshot]
    end

    subgraph "SQLite DB"
        [InstalledTable] --> [installed_plugins]
        [SnapshotTable] --> [applied_plugin_snapshots]
    end

    BundledDir --> BundledWalker
    ManifestFile --> BundledWalker
    SkillFile --> BundledWalker
    BundledWalker --> Persistence
    Persistence --> InstalledTable
    
    UserRequest["POST /api/runs"] --> Apply
    InstalledTable --> Apply
    Apply --> Snapshots
    Snapshots --> SnapshotTable
```
Sources: [apps/daemon/src/skills.ts:169-170]()

---

## Official Atoms (`plugins/_official/atoms/`)

Atoms are atomic, composable building blocks that implement discrete functionality exposed by the OD daemon and first-party tools [apps/daemon/src/skills.ts:169-170]().

| Atom ID | Description | Capabilities |
| :--- | :--- | :--- |
| `discovery-question-form` | Turn-1 question form to clarify ambiguous briefs. | `prompt:inject` |
| `direction-picker` | Allows user to select a design direction. | `prompt:inject` |
| `todo-write` | Generates a TODO list of tasks based on context. | `prompt:inject` |
| `critique-theater` | 5-dimension design jury and scoring system. | `prompt:inject` |
| `patch-edit` | Applies unified diffs atomically to project files. | `fs:write` |
| `token-map` | Maps design tokens between frameworks or systems. | `fs:read`, `prompt:inject` |
| `handoff` | Packages artifacts for production export. | `fs:read`, `network` |
| `diff-review` | UI for reviewing and applying code changes. | `fs:read`, `fs:write` |
| `build-test` | Runs build/lint/test and emits passing signals. | `subprocess`, `fs:read` |
| `code-import` | Reads existing repo structure into project. | `fs:read` |
| `design-extract` | Extracts tokens from code/Figma/screenshots. | `fs:read`, `prompt:inject` |
| `figma-extract` | Pulls structured info from Figma documents. | `network`, `fs:write` |
| `rewrite-plan` | Generates detailed plans for refactoring. | `prompt:inject` |

Sources: [apps/daemon/src/skills.ts:169-170]()

---

## Official Scenarios (`plugins/_official/scenarios/`)

Scenarios are end-to-end workflows that coordinate multiple atoms and pipeline stages. If a plugin omits a custom `od.pipeline`, it defaults to the scenario matching its `taskKind` [apps/daemon/src/skills.ts:169-170]().

| Scenario ID | Task Kind | Primary Focus |
| :--- | :--- | :--- |
| `od-default` | `new-generation` | General-purpose generation router [apps/daemon/src/skills.ts:169-170](). |
| `od-new-generation` | `new-generation` | From-scratch design creation. |
| `od-media-generation` | `new-generation` | Image and video asset generation. |
| `od-figma-migration` | `figma-migration` | Figma-to-code conversion. |
| `od-code-migration` | `code-migration` | Framework/style codebase updates. |
| `od-plugin-authoring` | `new-generation` | Creating and publishing OD plugins. |
| `od-react-export` | `tune-collab` | Specialized React framework handoff. |
| `od-nextjs-export` | `tune-collab` | Specialized Next.js framework handoff. |
| `od-vue-export` | `tune-collab` | Specialized Vue framework handoff. |
| `od-tune-collab` | `tune-collab` | Iterative refinement and collaboration. |
| `od-design-refine` | `tune-collab` | Deep visual polishing cycles. |
| `od-share-to-community` | `tune-collab` | Marketplace publishing workflow. |
| `od-web-effect-extractor` | `code-migration` | Specialized GSAP/WebGL extraction. |

Sources: [apps/daemon/src/skills.ts:169-170]()

---

## Catalog Structure: Community, Spec, and Media Templates

The plugin tree under `plugins/` contains several specialized partitions beyond official atoms and scenarios:
*   `plugins/community/`: Houses user-contributed plugins imported via the registry or local drop. These undergo validation checks and sandboxed capability granting through trust tiers [apps/daemon/src/skills.ts:169-170]().
*   `plugins/spec/`: Contains schema definitions, validation suites, and contract files enforcing the plugin format specification [apps/daemon/src/skills.ts:169-170]().
*   `plugins/_official/image-templates/` & `plugins/_official/video-templates/`: Curated templates providing seed layouts and asset binding instructions for the media generation pipeline.

Sources: [apps/daemon/src/skills.ts:169-170]()

---

## The Skills Library (`skills/`)

The `skills/` library contains functional agent skills that execute domain-specific subroutines. These are managed via `apps/daemon/src/skills.ts` and exposed in the web interface through `SkillsSection` [apps/web/src/components/SkillsSection.tsx:106-110]().

### Key Functional Skills
*   `agent-browser`: Browser automation for validating local Open Design previews via CDP Chrome [skills/agent-browser/SKILL.md:1-15]().
*   `hatch-pet`: Creates, validates, and packages Codex-compatible animated pet sprite sheets (`pet.json`) [apps/daemon/src/skills.ts:169-170]().
*   `audio-jingle`: Coordinates music, speech, and SFX generation through providers like Suno, Udio, and ElevenLabs [apps/daemon/src/skills.ts:169-170]().

Sources: [apps/daemon/src/skills.ts:1-35](), [apps/web/src/components/SkillsSection.tsx:1-55](), [skills/agent-browser/SKILL.md:1-15]()

---

## Design Templates (`design-templates/`)

Design templates define the foundational artifact structures for Open Design's primary output modes. They were split from the legacy `skills/` library to decouple generation logic from structural templates [apps/daemon/tests/skills.test.ts:31-36]().

*   **Prototype**: Interactive single-file or multi-screen app mockups.
*   **Deck**: Presentation frameworks equipped with slide navigation and export bridges [apps/daemon/tests/skills.test.ts:83-110]().
*   **Live Artifact**: Data-backed, refreshable dashboard UIs [apps/daemon/src/orbit.ts:44-50]().
*   **HyperFrames**: Cinematic motion and video generation templates [plugins/_official/examples/video-hyperframes/example.html:1-1]().
*   **Orbit Templates**: Scheduled connector activity digests (e.g., `orbit-general`, `orbit-github`) executed by `OrbitService` [apps/daemon/src/orbit.ts:10-15]().

Sources: [apps/daemon/tests/skills.test.ts:31-38](), [apps/daemon/src/orbit.ts:1-20](), [plugins/_official/examples/video-hyperframes/example.html:1-1]()

---

## Preview Baking Pipeline

To keep the UI performant, the system "bakes" looping preview videos and posters for plugins [scripts/bake-plugin-previews.mjs:4-10]().
1. **Capture**: Headless Chrome loads the served preview URL [scripts/bake-plugin-previews.mjs:12-14]().
2. **Pan**: The script performs a constant-velocity scroll or slide-walk for decks [scripts/bake-plugin-previews.mjs:18-20]().
3. **Encode**: `ffmpeg` encodes frames into a VP9 `.webm` and a `.jpg` poster [scripts/bake-plugin-previews.mjs:20-21]().
4. **Manifest**: Metadata (duration, hash, paths) is written to `data/plugin-previews/manifest.json` [data/plugin-previews/manifest.json:1-10]().

The `BAKE_VERSION` constant [scripts/bake-plugin-previews.mjs:73-73]() is incremented when the bake recipe changes, forcing a re-bake of all plugins even if their content is byte-identical. This ensures that changes to capture geometry, timing, encoder settings, or waits are applied universally. For example, `v7` ensures decks return to their first slide before capture to prevent posters from showing agenda pages instead of covers [scripts/bake-plugin-previews.mjs:65-72]().

The baking process is managed by GitHub Actions workflows:
*   `.github/workflows/bake-plugin-previews.yml`: Post-merge and nightly bake, responsible for uploading clips to R2 and creating manifest review PRs [.github/workflows/bake-plugin-previews.yml:1-17]().
*   `.github/workflows/bake-plugin-previews-pr.yml`: Validates the bake without secrets during pull requests [apps/daemon/src/skills.ts:169-170]().
*   `.github/workflows/bake-plugin-previews-automerge.yml`: Approves and enqueues manifest PRs once validation passes [apps/daemon/src/skills.ts:169-170]().

Sources: [scripts/bake-plugin-previews.mjs:4-10](), [scripts/bake-plugin-previews.mjs:12-14](), [scripts/bake-plugin-previews.mjs:18-21](), [data/plugin-previews/manifest.json:1-10](), [scripts/bake-plugin-previews.mjs:73-73](), [scripts/bake-plugin-previews.mjs:65-72](), [.github/workflows/bake-plugin-previews.yml:1-17]()

---

## Natural Language Space to Code Entity Space Mapping

Title: "Concept to Code Entity Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        [OfficialPlugin] --> "Plugin Manifest"
        [AppliedSnapshot] --> "Plugin Snapshot"
        [PreviewBake] --> "Preview Generation"
    end

    subgraph "CodeEntitySpace"
        [open_design_json] --> "plugins/_official/*/open-design.json"
        [SKILL_md] --> "plugins/_official/*/SKILL.md"
        [applyPlugin_in_apply_ts] --> "apps/daemon/src/plugins/apply.ts::applyPlugin()"
        [createSnapshot_in_snapshots_ts] --> "apps/daemon/src/plugins/snapshots.ts::createSnapshot()"
        [bake_plugin_previews_mjs] --> "scripts/bake-plugin-previews.mjs"
        [plugin_previews_manifest_json] --> "data/plugin-previews/manifest.json"
    end

    "Plugin Manifest" --> open_design_json
    "Plugin Manifest" --> SKILL_md
    "Plugin Snapshot" --> applyPlugin_in_apply_ts
    applyPlugin_in_apply_ts --> createSnapshot_in_snapshots_ts
    "Preview Generation" --> bake_plugin_previews_mjs
    bake_plugin_previews_mjs --> plugin_previews_manifest_json
```
Sources: [apps/daemon/src/skills.ts:169-170](), [scripts/bake-plugin-previews.mjs:1-35](), [data/plugin-previews/manifest.json:1-10]()

Title: "Execution Runtime Bridge"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [UserPrompt] --> "Agent Skill Execution"
        [TemplateSelection] --> "Orbit Digest Generation"
    end

    subgraph "CodeEntitySpace"
        [listSkills_in_skills_ts] --> "apps/daemon/src/skills.ts::listSkills()"
        [OrbitService_in_orbit_ts] --> "apps/daemon/src/orbit.ts::OrbitService"
        [SkillsSection_tsx] --> "apps/web/src/components/SkillsSection.tsx"
    end

    "Agent Skill Execution" --> listSkills_in_skills_ts
    "Orbit Digest Generation" --> OrbitService_in_orbit_ts
    "Orbit Digest Generation" --> SkillsSection_tsx
```
Sources: [apps/daemon/src/skills.ts:1-25](), [apps/daemon/src/orbit.ts:10-20](), [apps/web/src/components/SkillsSection.tsx:1-20]()

---

# Page: Authoring & Publishing a Plugin

# Authoring & Publishing a Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTEXT.md](CONTEXT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [apps/daemon/src/plugins/doctor.ts](apps/daemon/src/plugins/doctor.ts)
- [apps/daemon/src/plugins/installer.ts](apps/daemon/src/plugins/installer.ts)
- [apps/daemon/src/plugins/trust.ts](apps/daemon/src/plugins/trust.ts)
- [apps/daemon/src/routes/plugins/assets.ts](apps/daemon/src/routes/plugins/assets.ts)
- [apps/daemon/src/routes/plugins/index.ts](apps/daemon/src/routes/plugins/index.ts)
- [apps/daemon/src/routes/plugins/marketplaces.ts](apps/daemon/src/routes/plugins/marketplaces.ts)
- [apps/daemon/src/services/plugin-installation.ts](apps/daemon/src/services/plugin-installation.ts)
- [apps/daemon/src/services/plugin-share-tasks.ts](apps/daemon/src/services/plugin-share-tasks.ts)
- [apps/daemon/tests/plugins-duplicate-project.test.ts](apps/daemon/tests/plugins-duplicate-project.test.ts)
- [apps/daemon/tests/plugins-genui-component.test.ts](apps/daemon/tests/plugins-genui-component.test.ts)
- [apps/daemon/tests/plugins-installer-archive.test.ts](apps/daemon/tests/plugins-installer-archive.test.ts)
- [apps/daemon/tests/plugins-tool-token-gate.test.ts](apps/daemon/tests/plugins-tool-token-gate.test.ts)
- [apps/daemon/tests/plugins-trust.test.ts](apps/daemon/tests/plugins-trust.test.ts)
- [apps/daemon/tests/plugins-uninstall-traversal.test.ts](apps/daemon/tests/plugins-uninstall-traversal.test.ts)
- [apps/web/src/components/CommunityTemplatePreview.tsx](apps/web/src/components/CommunityTemplatePreview.tsx)
- [apps/web/src/components/CommunityView.tsx](apps/web/src/components/CommunityView.tsx)
- [apps/web/src/components/PluginInputsForm.tsx](apps/web/src/components/PluginInputsForm.tsx)
- [apps/web/src/i18n/plugin-content.ts](apps/web/src/i18n/plugin-content.ts)
- [apps/web/src/styles/home/plugin-marketplace-demo.css](apps/web/src/styles/home/plugin-marketplace-demo.css)
- [apps/web/tests/community-view.test.tsx](apps/web/tests/community-view.test.tsx)
- [apps/web/tests/components/PluginInputsForm.test.tsx](apps/web/tests/components/PluginInputsForm.test.tsx)
- [apps/web/tests/runtime/srcdoc-deck-bridge-scroll-container.test.ts](apps/web/tests/runtime/srcdoc-deck-bridge-scroll-container.test.ts)
- [apps/web/tests/styles/plugin-detail-scroll.test.ts](apps/web/tests/styles/plugin-detail-scroll.test.ts)
- [docs/i18n/CONTRIBUTING.de.md](docs/i18n/CONTRIBUTING.de.md)
- [docs/i18n/CONTRIBUTING.fr.md](docs/i18n/CONTRIBUTING.fr.md)
- [docs/i18n/CONTRIBUTING.ja-JP.md](docs/i18n/CONTRIBUTING.ja-JP.md)
- [docs/i18n/CONTRIBUTING.ko.md](docs/i18n/CONTRIBUTING.ko.md)
- [docs/i18n/CONTRIBUTING.pt-BR.md](docs/i18n/CONTRIBUTING.pt-BR.md)
- [docs/i18n/CONTRIBUTING.th.md](docs/i18n/CONTRIBUTING.th.md)
- [docs/i18n/CONTRIBUTING.zh-CN.md](docs/i18n/CONTRIBUTING.zh-CN.md)
- [docs/i18n/QUICKSTART.fr.md](docs/i18n/QUICKSTART.fr.md)
- [docs/plans/plugins-implementation.md](docs/plans/plugins-implementation.md)
- [docs/plugins-spec.md](docs/plugins-spec.md)
- [docs/plugins-spec.zh-CN.md](docs/plugins-spec.zh-CN.md)
- [docs/schemas/open-design.plugin.v1.json](docs/schemas/open-design.plugin.v1.json)
- [e2e/tests/scripts/bake-plugin-previews.test.ts](e2e/tests/scripts/bake-plugin-previews.test.ts)
- [packages/contracts/src/plugins/manifest.ts](packages/contracts/src/plugins/manifest.ts)
- [packages/contracts/tests/plugins-manifest.test.ts](packages/contracts/tests/plugins-manifest.test.ts)
- [packages/plugin-runtime/src/adapters/agent-skill.ts](packages/plugin-runtime/src/adapters/agent-skill.ts)
- [tools/pack/docker-compose.yml](tools/pack/docker-compose.yml)
- [tools/pack/helm/open-design/Chart.yaml](tools/pack/helm/open-design/Chart.yaml)
- [tools/pack/helm/open-design/values.yaml](tools/pack/helm/open-design/values.yaml)

</details>



This page details the technical architecture, authoring workflow, local verification primitives, and publishing pipeline for Open Design (OD) plugins. As established in the system's design philosophy, a plugin bridges portable `SKILL.md` capabilities into marketplace-ready, one-click design workflows without requiring a custom UI process [CHANGELOG.md:22-23](), [docs/plugins-spec.md:7-9]().

---

## Purpose and Scope

The plugin subsystem enables developers and designers to package prompt instructions, inputs, asset directories, and pipeline execution stages into reusable modules. This guide covers the complete lifecycle of a plugin: its directory layout, manifest definition (`open-design.json`), agent contract (`SKILL.md`), UI input binding (`PluginInputsForm.tsx`), backend installation logic (`installer.ts`), validation via `od plugin doctor/simulate/verify`, and community registry publishing [docs/plugins-spec.md:7-21](), [apps/daemon/src/plugins/installer.ts:1-16](), [apps/web/src/components/PluginInputsForm.tsx:1-16]().

---

## 1. Directory Layout & Manifest Architecture

An Open Design plugin combines a portable agent instruction file with an optional machine-readable sidecar manifest [docs/plugins-spec.md:7-9]().

### Plugin Directory Structure

| File / Directory | Code Entity / Role | Description |
| :--- | :--- | :--- |
| `SKILL.md` | `packages/plugin-runtime/src/adapters/agent-skill.ts` | YAML frontmatter and markdown body defining the agent execution contract [docs/plans/plugins-implementation.md:20-21](). |
| `open-design.json` | `docs/schemas/open-design.plugin.v1.json` | Sidecar manifest containing marketplace metadata, inputs, and pipeline stages [docs/plugins-spec.md:17-18](). |
| `preview.png` | `apps/web/src/components/CommunityTemplatePreview.tsx` | Visual preview asset for the marketplace grid. |
| `assets/` | `apps/daemon/src/plugins/installer.ts` | Static template files and seed data consumed during generation [apps/daemon/src/plugins/installer.ts:11-13](). |
| `evals/` | `docs/plugins-spec.md` | Test cases verifying plugin generation correctness [docs/plugins-spec.md:78-79](). |

### Diagram: Natural Language Space to Code Entity Space (Manifest & Parsing)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_SKILL["SKILL.md Prompt & Instructions"]
        NL_MANIFEST["open-design.json Sidecar"]
    end

    subgraph "Code Entity Space"
        SKILL_ADAPTER["agent-skill.ts\n(packages/plugin-runtime/src/adapters/agent-skill.ts)"]
        MANIFEST_PARSER["manifest.ts\n(packages/contracts/src/plugins/manifest.ts)"]
        MERGE_ENGINE["merge.ts\n(packages/plugin-runtime/src/merge.ts)"]
    end

    NL_SKILL -->|"Parsed by"| SKILL_ADAPTER
    NL_MANIFEST -->|"Validated by"| MANIFEST_PARSER
    SKILL_ADAPTER -->|"Synthesizes Manifest"| MERGE_ENGINE
    MANIFEST_PARSER -->|"Wins Conflict"| MERGE_ENGINE
```

**Sources:** [docs/plans/plugins-implementation.md:20-21](), [docs/plugins-spec.md:7-9]()

---

## 2. Defining Inputs and Pipeline Stages

The `open-design.json` manifest declares structured inputs (`od.inputs`) and pipeline execution steps (`od.pipeline`) that dictate how the daemon and frontend coordinate a generation turn [docs/plans/plugins-implementation.md:33-40]().

### Input Fields and UI Binding
Input specifications defined in the manifest are rendered dynamically by `PluginInputsForm.tsx` [apps/web/src/components/PluginInputsForm.tsx:1-15](). Required fields gate the submission action until valid values are provided [apps/web/src/components/PluginInputsForm.tsx:71-79]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        SPEC["od.inputs Field Definitions"]
    end

    subgraph "Code Entity Space"
        INPUTS_FORM["PluginInputsForm.tsx\n(apps/web/src/components/PluginInputsForm.tsx)"]
        APPLY_FN["apply.ts\n(apps/daemon/src/plugins/apply.ts)"]
        SNAPSHOTS["snapshots.ts\n(apps/daemon/src/plugins/snapshots.ts)"]
    end

    SPEC -->|"Renders UI"| INPUTS_FORM
    INPUTS_FORM -->|"Submits Values"| APPLY_FN
    APPLY_FN -->|"Persists Snapshot"| SNAPSHOTS
```

**Sources:** [apps/web/src/components/PluginInputsForm.tsx:1-15](), [docs/plans/plugins-implementation.md:52-53]()

---

## 3. Local Verification with `od plugin` CLI

Developers use local daemon tooling to validate, simulate, and verify plugins before publication [docs/plans/plugins-implementation.md:57-58]().

### Diagnostic and Simulation Subcommands
- **`od plugin doctor`**: Invokes `apps/daemon/src/plugins/doctor.ts` to inspect manifest schemas, connector catalogs, MCP dry-launch capability, and atom reference integrity [docs/plans/plugins-implementation.md:57-58]().
- **`od plugin simulate`**: Runs a dry-load execution via `apps/daemon/src/plugins/pipeline.ts` to evaluate stage transitions and until-expressions [docs/plans/plugins-implementation.md:54]().
- **`od plugin verify`**: Executes test assertions defined in the plugin's `evals/` suite against the local daemon runtime.

```mermaid
graph TD
    subgraph "CLI Interface Space"
        CLI_DOC["od plugin doctor"]
        CLI_SIM["od plugin simulate"]
        CLI_VER["od plugin verify"]
    end

    subgraph "Daemon Plugin Engine (apps/daemon/src/plugins/)"
        DOC_TS["doctor.ts\n(apps/daemon/src/plugins/doctor.ts)"]
        PIPE_TS["pipeline.ts\n(apps/daemon/src/plugins/pipeline.ts)"]
        REG_TS["registry.ts\n(apps/daemon/src/plugins/registry.ts)"]
    end

    CLI_DOC -->|"Validates Schema"| DOC_TS
    CLI_SIM -->|"Executes Stages"| PIPE_TS
    CLI_VER -->|"Scans Registry"| REG_TS
```

**Sources:** [docs/plans/plugins-implementation.md:50-58]()

---

## 4. Publishing & Community Registry

Once verified, plugins are packaged and distributed through local backends or remote archives supported by `installer.ts` [apps/daemon/src/plugins/installer.ts:1-9]().

### Installation Backends & Trust Tiers
The installer handles three primary ingestion vectors, enforcing strict path-traversal checks and size caps (50 MiB default) [apps/daemon/src/plugins/installer.ts:10-16]():
1. **Local Folders**: Direct filesystem reference (`./folder`) [apps/daemon/src/plugins/installer.ts:3]().
2. **GitHub Tarballs**: Fetched via codeload (`github:owner/repo[@ref][/subpath]`) [apps/daemon/src/plugins/installer.ts:4-7](), [apps/daemon/tests/plugins-installer-archive.test.ts:102-126]().
3. **HTTPS Archives**: Direct URL download (`https://...tar.gz`) [apps/daemon/src/plugins/installer.ts:8-9]().

Installed records are persisted in SQLite under the `installed_plugins` table with designated trust tiers (`bundled`, `trusted`, or `restricted`) [docs/plans/plugins-implementation.md:38-39](), [apps/daemon/tests/plugins-installer-archive.test.ts:124-125]().

**Sources:** [apps/daemon/src/plugins/installer.ts:1-16](), [apps/daemon/tests/plugins-installer-archive.test.ts:102-126](), [docs/plans/plugins-implementation.md:38-39]()

---

# Page: Design Systems

# Design Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/runtimes/defs/codex.ts](apps/daemon/src/runtimes/defs/codex.ts)
- [apps/daemon/src/runtimes/detection.ts](apps/daemon/src/runtimes/detection.ts)
- [apps/daemon/src/runtimes/local-profiles.ts](apps/daemon/src/runtimes/local-profiles.ts)
- [apps/daemon/src/runtimes/types.ts](apps/daemon/src/runtimes/types.ts)
- [apps/daemon/tests/runtimes/codex-resume-args.test.ts](apps/daemon/tests/runtimes/codex-resume-args.test.ts)
- [apps/daemon/tests/runtimes/detection-resilience.test.ts](apps/daemon/tests/runtimes/detection-resilience.test.ts)
- [apps/daemon/tests/runtimes/probe-ghost-cli.test.ts](apps/daemon/tests/runtimes/probe-ghost-cli.test.ts)
- [apps/daemon/tests/runtimes/registry-and-args.test.ts](apps/daemon/tests/runtimes/registry-and-args.test.ts)
- [apps/web/src/components/DesignSystemFlow.tsx](apps/web/src/components/DesignSystemFlow.tsx)
- [apps/web/src/components/DesignSystemsTab.tsx](apps/web/src/components/DesignSystemsTab.tsx)
- [apps/web/src/components/MissingBrandFontsBanner.tsx](apps/web/src/components/MissingBrandFontsBanner.tsx)
- [apps/web/src/components/workspace/SideChatTab.tsx](apps/web/src/components/workspace/SideChatTab.tsx)
- [apps/web/src/runtime/in-project-link.ts](apps/web/src/runtime/in-project-link.ts)
- [apps/web/src/styles/design-system-flow.css](apps/web/src/styles/design-system-flow.css)
- [apps/web/tests/components/AssistantMessage.linkClick.test.tsx](apps/web/tests/components/AssistantMessage.linkClick.test.tsx)
- [apps/web/tests/components/DesignSystemFlow.test.tsx](apps/web/tests/components/DesignSystemFlow.test.tsx)
- [apps/web/tests/components/DesignSystemsTab.test.tsx](apps/web/tests/components/DesignSystemsTab.test.tsx)
- [apps/web/tests/components/FileWorkspace.design-system.test.tsx](apps/web/tests/components/FileWorkspace.design-system.test.tsx)
- [apps/web/tests/components/FileWorkspace.sideChatLinkRouting.test.tsx](apps/web/tests/components/FileWorkspace.sideChatLinkRouting.test.tsx)
- [apps/web/tests/components/MissingBrandFontsBanner.test.tsx](apps/web/tests/components/MissingBrandFontsBanner.test.tsx)
- [apps/web/tests/components/workspace/SideChatTab.test.tsx](apps/web/tests/components/workspace/SideChatTab.test.tsx)
- [apps/web/tests/runtime/in-project-link.test.ts](apps/web/tests/runtime/in-project-link.test.ts)
- [design-systems/_schema/AGENTS.md](design-systems/_schema/AGENTS.md)
- [design-systems/_schema/manifest.schema.ts](design-systems/_schema/manifest.schema.ts)
- [packages/contracts/esbuild.config.mjs](packages/contracts/esbuild.config.mjs)
- [packages/contracts/src/api/registry.ts](packages/contracts/src/api/registry.ts)
- [packages/contracts/tests/package-runtime.test.ts](packages/contracts/tests/package-runtime.test.ts)
- [scripts/check-design-system-manifests.ts](scripts/check-design-system-manifests.ts)

</details>



The **Design Systems** subsystem enables defining, managing, and applying visual and interaction design languages for generated artifacts in Open Design. It relies principally on a portable Markdown-based format, `DESIGN.md`, which captures brand and style guidelines in natural language and tokenized values. This allows the AI agent to reskin any Skill’s output by injecting active design system constraints into the prompt stack.

For comprehensive technical details, see the child pages:
- [DESIGN.md Schema & Integration](#5.1)
- [Bundled Design Systems Catalog](#5.2)

---

## The DESIGN.md Concept

A `DESIGN.md` file serves as the canonical, human-readable specification of a design system. Rather than traditional code-centric style libraries, Open Design enforces a structured format to cover the full design language with prose, structured tokens, and example components.

Each compliant `DESIGN.md` organizes design information into distinct sections covering atmosphere, color, typography, spacing, layout, components, motion, voice, and anti-patterns.

Sources: [design-systems/README.md:99-112](), [apps/web/src/runtime/design-md-parse.ts:1-20]()

---

## The Project Shape (v0.8.0+)

Design systems are treated as portable packages with a structured **project shape**. This includes machine-readable manifests and derived assets that ensure the agent and the renderer stay in sync.

- `manifest.json`: Owns stable discovery metadata, provenance, and declared package paths [design-systems/README.md:17-46]().
- `tokens.css`: The canonical compiled semantic-token stylesheet containing the CSS variables injected into artifacts [design-systems/README.md:20-20]().
- `components.html`: A standalone HTML fixture illustrating the system's styled components [design-systems/README.md:69-69]().
- `components.manifest.json`: A derived component/token index used to inform the agent about available UI patterns [design-systems/README.md:70-70]().
- `design-tokens.json`: An optional machine-readable JSON representation of the tokens [design-systems/README.md:71-71]().

Sources: [design-systems/README.md:7-96](), [scripts/check-design-system-manifests.ts:1-155](), [design-systems/_schema/AGENTS.md:31-50]()

---

## Resolution and Injection by the Daemon

The daemon resolves design systems by scanning the `design-systems/` (bundled) and `user-design-systems/` (custom) directories. It handles visibility logic via `server-services.ts`, ensuring team-shared systems are accessible to authorized members [apps/daemon/src/design-systems/server-services.ts:88-143]().

When a generation job starts, the daemon injects the `DESIGN.md` prose and the `tokens.css` variables into the agent's context. The `DesignSystemFlow` component in the frontend orchestrates the creation and management of design systems, including handling GitHub imports and managing generation jobs [apps/web/src/components/DesignSystemFlow.tsx:1-178]().

### Design System Resolution Pipeline
```mermaid
graph TD
    subgraph "FilesystemSpace[Natural Language Space]"
        A["design-systems/stripe/DESIGN.md"]
        B["design-systems/stripe/tokens.css"]
        C["design-systems/stripe/manifest.json"]
    end

    subgraph "DaemonLogic[Daemon Logic apps/daemon/src/routes/design-systems.ts]"
        D["listAllDesignSystems"]
        E["readAvailableDesignSystem"]
        F["renderDesignSystemPreview"]
        G["syncUserDesignSystemAssetsFromWorkspace"]
        H["createDesignSystemDraft"]
        I["updateDesignSystemDraft"]
        J["fetchDesignSystemGenerationJob"]
    end

    subgraph "CodeEntitySpace[Code Entity Space Prompt Stack]"
        K["DESIGN_SYSTEM_PROMPT"]
        L["tokens.css"]
        M["components.manifest.json"]
    end

    A --> E
    C --> D
    B --> L
    E --> K
    D --> F
    G --> B
    H --> D
    I --> D
    J --> D
```

Sources: [apps/daemon/src/routes/design-systems.ts:61-150](), [apps/daemon/src/design-systems/server-services.ts:145-188](), [apps/web/src/components/DesignSystemFlow.tsx:1-178]()

---

## Resolution and Prompt Injection

The daemon plays a crucial role in resolving design systems and injecting their content into the agent's prompt. This process ensures that the AI agent is aware of the design system's constraints and guidelines during artifact generation.

### Design System Resolution and Prompt Injection Flow
```mermaid
graph TD
    subgraph "Frontend (apps/web)"
        A[("DesignSystemFlow / DesignSystemsTab")] --> B{User Selects Design System}
        B --> C[("createDesignSystemDraft / updateDesignSystemDraft")]
    end

    subgraph "Daemon (apps/daemon)"
        C --> D[("registry.ts:createDesignSystemDraft")]
        D --> E[("design-systems/server-services.ts:resolveDesignSystem")]
        E --> F[("design-systems/server-services.ts:readDesignSystemContent")]
        F --> G[("prompts/prompt-composition.ts:injectDesignSystem")]
        G --> H[("runtimes/types.ts:RuntimeAgentDef.buildArgs")]
    end

    subgraph "Agent CLI"
        H --> I[("Agent CLI Process")]
    end

    subgraph "Design System Files"
        J["DESIGN.md"]
        K["tokens.css"]
        L["manifest.json"]
    end

    J --> F
    K --> F
    L --> E

    G -- "Injects prose and tokens" --> H
    H -- "Receives structured prompt" --> I
```

The `DesignSystemFlow` component [apps/web/src/components/DesignSystemFlow.tsx:1-178]() and `DesignSystemsTab` [apps/web/src/components/DesignSystemsTab.tsx:1-200]() in the frontend are responsible for user interaction, allowing users to select, create, and manage design systems. The daemon's `registry.ts` and `design-systems/server-services.ts` modules handle the backend logic for resolving and reading design system content. The `prompt-composition.ts` module then injects this content into the agent's prompt, which is finally consumed by the agent CLI via `RuntimeAgentDef.buildArgs` [apps/daemon/src/runtimes/types.ts:156-159]().

Sources: [apps/web/src/components/DesignSystemFlow.tsx:1-178](), [apps/web/src/components/DesignSystemsTab.tsx:1-200](), [apps/daemon/src/runtimes/types.ts:156-159](), [packages/contracts/esbuild.config.mjs:26-28]()

---

## The 150+ Bundled Design Systems Catalog

Open Design ships with a vast catalog of built-in systems organized by category in the UI to help users select the appropriate aesthetic for their project [design-systems/README.md:7-7]().

| Category | Description | Key Examples |
| :--- | :--- | :--- |
| **Starter** | Hand-authored base systems | Neutral Modern, Atelier Zero, Kami |
| **AI & LLM** | Modern AI brand aesthetics | Claude, Mistral, xAI |
| **Developer Tools** | Developer-centric interfaces | Vercel, GitHub, Cursor |
| **Productivity & SaaS** | Productivity and enterprise tools | Linear, Notion, Slack |
| **Fintech & Crypto** | Financial and crypto styles | Stripe, Coinbase |

The `DesignSystemsTab` component manages filtering, state, and rendering of these systems [apps/web/src/components/DesignSystemsTab.tsx:77-124]().

### Association of System Categories to Code Identifiers
```mermaid
graph LR
    subgraph "SystemCatalog[System Catalog]"
        S1["NeutralModern"]
        S2["Stripe"]
        S3["Linear"]
    end

    subgraph "CodeIdentifiers[Code Identifiers apps/web/src/components/DesignSystemsTab.tsx]"
        C1["id: default"]
        C2["category: Fintech & Crypto"]
        C3["category: Productivity & SaaS"]
        C4["DesignSystemCollection: official"]
    end

    S1 --- C1
    S2 --- C2
    S3 --- C3
    S1 & S2 & S3 --- C4
```

Sources: [apps/web/src/components/DesignSystemsTab.tsx:77-124](), [design-systems/README.md:77-88]()

---

## Related Child Pages

- **[DESIGN.md Schema & Integration](#5.1)** — The 9-section format, tokens.css and components manifest contracts, daemon parsing and prompt injection, DesignSystemFlow/DesignSystemsTab UI, generation jobs, GitHub import, and missing-brand-font handling.
- **[Bundled Design Systems Catalog](#5.2)** — Catalog of the bundled systems under design-systems/ organized by category, the _schema/ definition, preview/source/system directory shape, and the hand-authored starters (default, warm-editorial, atelier-zero, kami).

Sources: [design-systems/README.md:1-144](), [apps/web/src/components/DesignSystemsTab.tsx:1-200]()

---

# Page: DESIGN.md Schema & Integration

# DESIGN.md Schema & Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/AGENTS.md](apps/AGENTS.md)
- [apps/daemon/src/design-systems/github-import.ts](apps/daemon/src/design-systems/github-import.ts)
- [apps/daemon/src/library-install.ts](apps/daemon/src/library-install.ts)
- [apps/daemon/src/media/prompt-templates.ts](apps/daemon/src/media/prompt-templates.ts)
- [apps/daemon/src/route-context-contract.ts](apps/daemon/src/route-context-contract.ts)
- [apps/daemon/src/routes/daemon.ts](apps/daemon/src/routes/daemon.ts)
- [apps/daemon/src/routes/open-design-public-metadata.ts](apps/daemon/src/routes/open-design-public-metadata.ts)
- [apps/daemon/src/routes/project/comments.ts](apps/daemon/src/routes/project/comments.ts)
- [apps/daemon/src/routes/static-resource.ts](apps/daemon/src/routes/static-resource.ts)
- [apps/daemon/src/runtimes/amr-model-probe.ts](apps/daemon/src/runtimes/amr-model-probe.ts)
- [apps/daemon/src/server-context.ts](apps/daemon/src/server-context.ts)
- [apps/daemon/tests/library-install.test.ts](apps/daemon/tests/library-install.test.ts)
- [apps/daemon/tests/project-preview-containment.test.ts](apps/daemon/tests/project-preview-containment.test.ts)
- [apps/daemon/tests/prompt-templates.test.ts](apps/daemon/tests/prompt-templates.test.ts)
- [apps/daemon/tests/server-bootstrap-regression.test.ts](apps/daemon/tests/server-bootstrap-regression.test.ts)
- [apps/daemon/tests/static-resource-routes.test.ts](apps/daemon/tests/static-resource-routes.test.ts)
- [apps/daemon/tests/telemetry-message-finalization.test.ts](apps/daemon/tests/telemetry-message-finalization.test.ts)
- [apps/web/src/components/DesignSystemFlow.tsx](apps/web/src/components/DesignSystemFlow.tsx)
- [apps/web/src/components/DesignSystemsSection.tsx](apps/web/src/components/DesignSystemsSection.tsx)
- [apps/web/src/components/DesignSystemsTab.tsx](apps/web/src/components/DesignSystemsTab.tsx)
- [apps/web/src/components/MissingBrandFontsBanner.tsx](apps/web/src/components/MissingBrandFontsBanner.tsx)
- [apps/web/src/components/project-readonly-claim.ts](apps/web/src/components/project-readonly-claim.ts)
- [apps/web/src/components/workspace/SideChatTab.tsx](apps/web/src/components/workspace/SideChatTab.tsx)
- [apps/web/src/runtime/in-project-link.ts](apps/web/src/runtime/in-project-link.ts)
- [apps/web/src/styles/design-system-flow.css](apps/web/src/styles/design-system-flow.css)
- [apps/web/tests/components/AssistantMessage.linkClick.test.tsx](apps/web/tests/components/AssistantMessage.linkClick.test.tsx)
- [apps/web/tests/components/DesignSystemFlow.test.tsx](apps/web/tests/components/DesignSystemFlow.test.tsx)
- [apps/web/tests/components/DesignSystemsTab.test.tsx](apps/web/tests/components/DesignSystemsTab.test.tsx)
- [apps/web/tests/components/FileWorkspace.design-system.test.tsx](apps/web/tests/components/FileWorkspace.design-system.test.tsx)
- [apps/web/tests/components/FileWorkspace.sideChatLinkRouting.test.tsx](apps/web/tests/components/FileWorkspace.sideChatLinkRouting.test.tsx)
- [apps/web/tests/components/MissingBrandFontsBanner.test.tsx](apps/web/tests/components/MissingBrandFontsBanner.test.tsx)
- [apps/web/tests/components/project-readonly-claim.test.ts](apps/web/tests/components/project-readonly-claim.test.ts)
- [apps/web/tests/components/workspace/SideChatTab.test.tsx](apps/web/tests/components/workspace/SideChatTab.test.tsx)
- [apps/web/tests/runtime/in-project-link.test.ts](apps/web/tests/runtime/in-project-link.test.ts)

</details>



This page covers the `DESIGN.md` schema, its integration into the daemon parsing and prompt injection pipeline, project shape contracts (`tokens.css`, `components.manifest.json`), UI workflows via `DesignSystemFlow` and `DesignSystemsTab`, generation jobs, GitHub import facilities, and missing-brand-font handling.

---

## 1. Purpose and Scope

The `DESIGN.md` file constitutes the **core specification** for a Design System within Open Design (OD). It acts as a portable and LLM-readable contract bridging brand identity and automated code/artifact generation. By adhering to a structured Markdown format, agents are constrained to consistently apply brand visuals, color schemes, typography, spacing, and component rules across generated outputs.

Sources: [apps/web/src/components/DesignSystemFlow.tsx:47-47](), [apps/daemon/src/routes/static-resource.ts:41-47]()

---

## 2. The 9-Section Schema

A canonical `DESIGN.md` follows a **strict 9-section hierarchy**. The daemon and client rely on this consistency to parse and inject design tokens reliably for preview and generation.

| Section | Purpose | Key Content |
| :--- | :--- | :--- |
| **1. Visual Theme** | Brand atmosphere | Mood descriptors, density, elevation levels |
| **2. Color** | Palette definitions | Background, foreground, accent, semantic state hex codes |
| **3. Typography** | Font and scale info | Font families, weights, line-height ratios |
| **4. Spacing** | Layout rhythm | Padding scales, gap values, container max-widths |
| **5. Layout** | Composition rules | Navigation patterns, content alignments |
| **6. Components** | UI primitives | Button styles, cards, input field designs |
| **7. Motion** | Interaction feel | Transition durations, easing, hover/active state effects |
| **8. Voice** | Copywriting tone | Formality, technical vs. friendly style |
| **9. Anti-patterns** | Quality guardrails | Explicit 'don’t use' design rules (e.g. no blue-grays, no shadows) |

### Design System Discovery & Parsing
The daemon discovers design systems and parses metadata using server services and frontmatter extractors:
- **Manifest Precedence:** If a `manifest.json` exists, its metadata takes precedence over Markdown conventions [apps/daemon/src/routes/static-resource.ts:41-47]().
- **Parsing Logic:** `parseDesignMd` in the frontend runtime handles the transformation of Markdown content into structured design system details [apps/web/src/components/DesignSystemFlow.tsx:47-47]().

Sources: [apps/web/src/components/DesignSystemFlow.tsx:47-47](), [apps/daemon/src/routes/static-resource.ts:41-47]()

---

## 3. Project Shape & Token Architecture

The design system project shape embraces structured auxiliary files to reduce ambiguity while enabling machine validation.

### Design System Project Folder Structure
```text
design-systems/<slug>/
├── manifest.json                ← metadata, provenance, and declared paths
├── DESIGN.md                    ← canonical design prose for agents
├── tokens.css                   ← compiled semantic-token stylesheet
├── components.html             ← standalone component fixture
├── components.manifest.json    ← derived component/token index cache
├── design-tokens.json           ← derived Design Tokens JSON
├── tailwind-v4.css              ← derived Tailwind v4 mapping
├── USAGE.md                     ← agent-facing usage guide
└── assets/                      ← brand assets (logos, icons)
```
Sources: [apps/daemon/src/routes/static-resource.ts:41-47](), [apps/web/src/components/DesignSystemsTab.tsx:46-51]()

### Derived Outputs & Import Pipelines
To ensure consistency across frameworks, the daemon runs specific import handlers like `importGitHubDesignSystemProject` and `importShadcnDesignSystemProject` [apps/daemon/src/routes/static-resource.ts:52-53]() to populate these structural files automatically.

Sources: [apps/daemon/src/routes/static-resource.ts:50-54]()

---

## 4. Data Flow: From Filesystem to Prompt Stack

The following diagram bridges Natural Language Space to Code Entity Space, showing how design system entities are resolved by the daemon and injected into the LLM context.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DS_MD["DESIGN.md"]
        MANIFEST["manifest.json"]
        TOKENS_CSS["tokens.css"]
        COMP_HTML["components.html"]
    end

    subgraph "CodeEntitySpace"
        SRV_LIST["listAllDesignSystems()"]
        SRV_READ["readDesignSystem()"]
        SRV_COMP["renderDesignSystemPreview()"]
        SRV_SYNC["syncCommunityPets()"]
        SRV_GITHUB_IMPORT["importGitHubDesignSystemProject()"]
        SRV_SHADCN_IMPORT["importShadcnDesignSystemProject()"]
    end

    subgraph "ExecutionSpace"
        PROMPT_STACK["SystemPromptStack"]
        DS_CONTEXT["ActiveDesignSystemContext"]
    end

    MANIFEST --> SRV_LIST
    DS_MD --> SRV_READ
    TOKENS_CSS --> SRV_READ
    COMP_HTML --> SRV_COMP
    
    SRV_LIST --> PROMPT_STACK
    SRV_READ --> PROMPT_STACK
    SRV_COMP --> PROMPT_STACK
    SRV_GITHUB_IMPORT --> SRV_READ
    SRV_SHADCN_IMPORT --> SRV_READ
    
    PROMPT_STACK --> DS_CONTEXT
```

Sources: [apps/daemon/src/routes/static-resource.ts:41-55](), [apps/daemon/src/server-context.ts:54-56](), [apps/daemon/src/design-systems/github-import.ts:1-1]()

### Key Code Entities
| System Name | Code Entity | File |
| :--- | :--- | :--- |
| DS Reader | `readDesignSystem` | [apps/daemon/src/routes/static-resource.ts:41-43]() |
| GitHub Importer | `importGitHubDesignSystemProject` | [apps/daemon/src/routes/static-resource.ts:52-52]() |
| Shadcn Importer | `importShadcnDesignSystemProject` | [apps/daemon/src/routes/static-resource.ts:53-53]() |
| Preview Renderer | `renderDesignSystemPreview` | [apps/daemon/src/routes/static-resource.ts:54-54]() |
| Showcase Renderer | `renderDesignSystemShowcase` | [apps/daemon/src/routes/static-resource.ts:55-55]() |
| List All DS | `listAllDesignSystems` | [apps/daemon/src/server-context.ts:54-56]() |

Sources: [apps/daemon/src/routes/static-resource.ts:41-55](), [apps/daemon/src/server-context.ts:54-56]()

---

## 5. UI Integration & Management

### DesignSystemFlow
The `DesignSystemCreationFlow` [apps/web/src/components/DesignSystemFlow.tsx:17-17]() manages the ingestion of source material (URLs, GitHub repos, local folders, Figma files) to generate a new system. It tracks generation jobs and source snapshots via `fetchDesignSystemGenerationJob` and `createDesignSystemDraft` [apps/web/src/components/DesignSystemFlow.tsx:14-17](). The component also handles various input methods for creating a design system, including local folder uploads, GitHub repository imports, and Figma imports [apps/web/src/components/DesignSystemFlow.tsx:148-151]().

```mermaid
graph TD
    User[("User Interaction")] --> DesignSystemCreationFlow[DesignSystemCreationFlow (apps/web/src/components/DesignSystemFlow.tsx)]

    DesignSystemCreationFlow -- "Input: URL, GitHub, Local Folder, Figma" --> DaemonRegistry[Registry Provider (apps/web/src/providers/registry.ts)]

    DaemonRegistry -- "createDesignSystemDraft()" --> Daemon[Daemon (apps/daemon/src/server.ts)]
    DaemonRegistry -- "fetchDesignSystemGenerationJob()" --> Daemon
    DaemonRegistry -- "importProjectFigma()" --> Daemon
    DaemonRegistry -- "uploadProjectFile()" --> Daemon
    DaemonRegistry -- "openFolderDialog()" --> Daemon
    DaemonRegistry -- "syncDesignSystemAssetsFromWorkspace()" --> Daemon

    Daemon -- "Generates/Updates Design System" --> DesignSystemSummary[DesignSystemSummary]
    Daemon -- "Triggers Token Contract Rebuild" --> DesignSystemTokenContractRebuildJobResponse[DesignSystemTokenContractRebuildJobResponse]

    DesignSystemCreationFlow -- "Displays Status/Progress" --> UI[User Interface]
    DesignSystemCreationFlow -- "onCreated(projectId, ...)" --> ProjectView[ProjectView]
```
Sources: [apps/web/src/components/DesignSystemFlow.tsx:14-33](), [apps/web/src/components/DesignSystemFlow.tsx:148-151]()

### DesignSystemsTab
The `DesignSystemsTab` [apps/web/src/components/DesignSystemsTab.tsx:164-164]() serves as the primary management interface:
- **Categorization:** Systems are grouped by categories like "Starter", "AI & LLM", "Developer Tools", etc [apps/web/src/components/DesignSystemsTab.tsx:77-88]().
- **Visibility & Sharing:** Supports team-shared design systems via `useWorkspaceContext` [apps/web/src/components/DesignSystemsTab.tsx:19-19]().
- **Audit & Repair:** The `fetchProjectDesignSystemPackageAudit` and package audit repair flows allow the system to self-correct token or manifest drift [apps/web/src/components/DesignSystemFlow.tsx:23-51]().
- **Status Tracking:** Maps daemon-provided design system statuses (`draft`, `published`) to tracking values for analytics [apps/web/src/components/DesignSystemsTab.tsx:114-124]().

Sources: [apps/web/src/components/DesignSystemFlow.tsx:14-51](), [apps/web/src/components/DesignSystemsTab.tsx:77-88](), [apps/web/src/components/DesignSystemsTab.tsx:114-124]()

---

## 6. Missing-Brand-Font Handling

When projects specify custom brand typography that is absent from the host runtime environment, the frontend detects missing weights or font families. The `MissingBrandFontsBanner` component flags these discrepancies, allowing users or agents to trigger fallback injection or automatic token mapping via atom routines such as `token-map` and `build-test` [apps/daemon/src/plugins/index.ts:75-86](). This banner is conditionally rendered based on the `designSystemHasMissingBrandFonts` state [apps/web/src/components/MissingBrandFontsBanner.tsx:1-1]().

Sources: [apps/daemon/src/plugins/index.ts:75-86](), [apps/web/tests/components/MissingBrandFontsBanner.test.tsx:1-19](), [apps/web/src/components/MissingBrandFontsBanner.tsx:1-1]()

---

# Page: Bundled Design Systems Catalog

# Bundled Design Systems Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/runtimes/defs/codex.ts](apps/daemon/src/runtimes/defs/codex.ts)
- [apps/daemon/src/runtimes/detection.ts](apps/daemon/src/runtimes/detection.ts)
- [apps/daemon/src/runtimes/local-profiles.ts](apps/daemon/src/runtimes/local-profiles.ts)
- [apps/daemon/src/runtimes/types.ts](apps/daemon/src/runtimes/types.ts)
- [apps/daemon/tests/runtimes/codex-resume-args.test.ts](apps/daemon/tests/runtimes/codex-resume-args.test.ts)
- [apps/daemon/tests/runtimes/detection-resilience.test.ts](apps/daemon/tests/runtimes/detection-resilience.test.ts)
- [apps/daemon/tests/runtimes/probe-ghost-cli.test.ts](apps/daemon/tests/runtimes/probe-ghost-cli.test.ts)
- [apps/daemon/tests/runtimes/registry-and-args.test.ts](apps/daemon/tests/runtimes/registry-and-args.test.ts)
- [apps/web/src/i18n/content.fr.ts](apps/web/src/i18n/content.fr.ts)
- [apps/web/src/i18n/content.ru.ts](apps/web/src/i18n/content.ru.ts)
- [apps/web/src/i18n/content.ts](apps/web/src/i18n/content.ts)
- [apps/web/tests/i18n/content.test.ts](apps/web/tests/i18n/content.test.ts)
- [clipper/_locales/ru/messages.json](clipper/_locales/ru/messages.json)
- [design-systems/README.md](design-systems/README.md)
- [design-systems/_schema/AGENTS.md](design-systems/_schema/AGENTS.md)
- [design-systems/_schema/manifest.schema.ts](design-systems/_schema/manifest.schema.ts)
- [design-systems/bmw-m/DESIGN.md](design-systems/bmw-m/DESIGN.md)
- [design-systems/slack/DESIGN.md](design-systems/slack/DESIGN.md)
- [design-systems/urdu/DESIGN.md](design-systems/urdu/DESIGN.md)
- [docs/design-systems.md](docs/design-systems.md)
- [docs/skills-contributing.md](docs/skills-contributing.md)
- [docs/skills-protocol.md](docs/skills-protocol.md)
- [e2e/tests/localized-content.test.ts](e2e/tests/localized-content.test.ts)
- [packages/contracts/esbuild.config.mjs](packages/contracts/esbuild.config.mjs)
- [packages/contracts/src/api/registry.ts](packages/contracts/src/api/registry.ts)
- [packages/contracts/tests/package-runtime.test.ts](packages/contracts/tests/package-runtime.test.ts)
- [scripts/check-design-system-manifests.ts](scripts/check-design-system-manifests.ts)
- [skills/README.md](skills/README.md)
- [skills/web-clone/LICENSE](skills/web-clone/LICENSE)
- [skills/web-clone/references/complex-playbooks.md](skills/web-clone/references/complex-playbooks.md)
- [specs/change/20260511-default-english-resource-i18n-fallback/spec.md](specs/change/20260511-default-english-resource-i18n-fallback/spec.md)
- [specs/change/20260513-optional-content-i18n/spec.md](specs/change/20260513-optional-content-i18n/spec.md)

</details>



Open Design (OD) ships with a curated library of **151+ bundled design systems** under the `design-systems/` directory [design-systems/README.md:3-7](). These systems act as the visual DNA for the agent, providing strict constraints for typography, color, spacing, and component styling during artifact generation. This page covers the catalog structure, the `_schema/` definitions, directory shapes, and the hand-authored starter systems (`default`, `warm-editorial`, `atelier-zero`, `kami`).

---

## 1. Catalog Overview & Directory Shape

Every bundled design system package follows a standardized machine-readable layout [design-systems/README.md:7-15]():

```text
design-systems/<slug>/
├── manifest.json
├── DESIGN.md
├── tokens.css
├── USAGE.md                     # Optional: agent-facing read order and usage guide
├── components.html              # Optional: standalone component fixture
├── components.manifest.json     # Optional: derived component/token index
├── design-tokens.json           # Optional: derived Design Tokens JSON
├── tailwind-v4.css              # Optional: derived Tailwind v4 mapping
├── assets/                      # Optional: static assets
├── fonts/                       # Optional: webfonts
├── preview/                     # Optional: indexed preview pages
└── source/                      # Optional: importer evidence, snippets, token reports
```

- `manifest.json`: Stores stable discovery metadata, provenance, and declared package paths [design-systems/README.md:17-18]().
- `DESIGN.md`: The canonical design prose for agents, requiring at least seven substantive H2 headings for structured packages [design-systems/README.md:108-109]().
- `tokens.css`: Compiled semantic-token CSS custom properties [design-systems/README.md:20]().
- **Derived Caches**: Files like `components.manifest.json`, `design-tokens.json`, and `tailwind-v4.css` are derivative caches validated against the source tokens [design-systems/README.md:85-90]().

The daemon scans this catalog dynamically on every `/api/design-systems` request, meaning no daemon restart is required after adding or modifying a package [design-systems/README.md:59-61]().

Sources:
- [design-systems/README.md:1-96]()

---

## 2. System Mapping: Natural Language to Code Entities

This diagram bridges the natural language UI space (user selections in the picker and tabs) to the underlying code entities and filesystem artifacts.

Title: "NaturalLanguageToCodeEntityMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI_PICKER["DesignSystemPicker"]
        UI_CAT["Category: 'Fintech & Crypto'"]
        UI_TITLE["Title: 'Stripe'"]
    end

    subgraph "CodeEntitySpace"
        DS_RES["listAllDesignSystems()"]
        DS_SUM["AvailableDesignSystemSummary"]
        MANIFEST["DesignSystemProjectManifest"]
        SCHEMA["TOKEN_SCHEMA"]
    end

    subgraph "FilesystemSpace"
        DIR["design-systems/stripe/"]
        FILE_MANIFEST["manifest.json"]
        FILE_TOKENS["tokens.css"]
    end

    UI_PICKER --> DS_SUM
    UI_CAT --> MANIFEST
    UI_TITLE --> MANIFEST
    DS_RES --> MANIFEST
    MANIFEST --> FILE_MANIFEST
    SCHEMA --> FILE_TOKENS
    DS_SUM --> MANIFEST
```

- The frontend UI retrieves design system summaries via API endpoints handled by the daemon's `listAllDesignSystems` routine.
- The daemon scans package folders, parsing `manifest.json` into the `DesignSystemProjectManifest` type [design-systems/_schema/manifest.schema.ts:113-140]().
- Compliance with global token contracts is verified via validation guards [scripts/check-design-system-manifests.ts:17-26]().

Sources:
- [design-systems/_schema/manifest.schema.ts:113-140]()
- [scripts/check-design-system-manifests.ts:17-26]()

---

## 3. Categorized Catalog & Hand-Authored Starters

### 3.1 Hand-Authored Starters

The catalog features four foundational hand-authored design systems optimized for LLM planning and generation:

| System Name | Slug | Description | Structured Files |
| :--- | :--- | :--- | :--- |
| **Neutral Modern** | `default` | Content-first with cobalt blue accent, Inter font, 8px radius. | `manifest.json`, `tokens.css`, `components.html` |
| **Warm Editorial** | `warm-editorial` | Serif-based, warm tones, magazine layout styles. | `manifest.json`, `tokens.css`, `components.html` |
| **Atelier Zero** | `atelier-zero` | Collage system with architecture textures and rotated micro-text. | `manifest.json`, `tokens.css`, `components.html` |
| **Kami (紙 / 纸)** | `kami` | Print-grade parchment tones, ink-blue accent, serif-led hierarchy. | `manifest.json`, `tokens.css`, `components.html` |

Sources:
- [design-systems/README.md:13-15]()
- [design-systems/README.md:139-142]()

### 3.2 Imported Product Systems

The remainder of the 151+ packages consist of upstream-derived product systems and design-skill packages [design-systems/README.md:7-144]():

| Category | Example Systems |
| :--- | :--- |
| **AI & LLM** | `claude`, `cohere`, `mistral-ai`, `ollama`, `opencode-ai`, `replicate`, `x-ai` |
| **Developer Tools** | `cursor`, `expo`, `raycast`, `vercel`, `warp` |
| **Productivity & SaaS** | `cal`, `linear-app`, `notion`, `resend`, `webex`, `zapier` |
| **Backend & Data** | `cisco`, `clickhouse`, `mongodb`, `posthog`, `supabase` |
| **Design & Creative** | `airtable`, `figma`, `framer`, `miro`, `webflow` |
| **Fintech & Crypto** | `binance`, `coinbase`, `mastercard`, `revolut`, `stripe`, `wise` |
| **Media & Consumer** | `apple`, `ibm`, `nvidia`, `playstation`, `spacex`, `spotify`, `uber`, `wired` |

Sources:
- [design-systems/README.md:26-41]()
- [design-systems/README.md:129-144]()

---

## 4. Implementation Details

### 4.1 Manifest Definition and Schema (`_schema/`)

Each package declares its metadata in `manifest.json`, conforming to the project schema [design-systems/_schema/manifest.schema.ts:113-140]() and validated by `scripts/check-design-system-manifests.ts` [scripts/check-design-system-manifests.ts:78-155]().

Title: "DesignSystemResolutionAndInjectionFlow"
```mermaid
flowchart LR
    FS["FilesystemDir"]
    DS["DesignSystemServerServices"]
    PP["PromptCompositionPipeline"]
    AG["AgentGeneration"]

    FS --> |"Read manifest.json DESIGN.md tokens.css"| DS
    DS --> |"listAllDesignSystems()"| DS
    DS --> |"Expose AvailableDesignSystemSummary"| PP
    PP --> |"Inject tokens.css as :root"| AG
```

- **Manifest Precedence**: Manifest metadata takes precedence over legacy Markdown H1 titles and category blockquotes, while maintaining backward compatibility for older folders [design-systems/README.md:54-57]().
- **Prompt Injection**: Active system tokens and markdown prose are injected into the prompt stack during early initialization phases, constraining downstream code generation [design-systems/README.md:79-84]().

Sources:
- [design-systems/README.md:28-60]()
- [design-systems/_schema/manifest.schema.ts:1-140]()
- [scripts/check-design-system-manifests.ts:78-155]()

---

# Page: Output Modes

# Output Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/tests/media/models.test.ts](apps/daemon/tests/media/models.test.ts)
- [apps/web/src/App.tsx](apps/web/src/App.tsx)
- [apps/web/src/components/EntryView.tsx](apps/web/src/components/EntryView.tsx)
- [apps/web/src/components/HomeHero.tsx](apps/web/src/components/HomeHero.tsx)
- [apps/web/src/components/HomeView.tsx](apps/web/src/components/HomeView.tsx)
- [apps/web/src/components/NewProjectPanel.tsx](apps/web/src/components/NewProjectPanel.tsx)
- [apps/web/src/components/PluginsHomeSection.tsx](apps/web/src/components/PluginsHomeSection.tsx)
- [apps/web/src/components/PluginsView.tsx](apps/web/src/components/PluginsView.tsx)
- [apps/web/src/components/ProjectCreationPendingView.module.css](apps/web/src/components/ProjectCreationPendingView.module.css)
- [apps/web/src/components/plugins-home/facets.ts](apps/web/src/components/plugins-home/facets.ts)
- [apps/web/src/components/plugins-home/usePluginFacets.ts](apps/web/src/components/plugins-home/usePluginFacets.ts)
- [apps/web/src/media/models.ts](apps/web/src/media/models.ts)
- [apps/web/src/runtime/amr-auth-retry-continuation.ts](apps/web/src/runtime/amr-auth-retry-continuation.ts)
- [apps/web/src/state/projects.ts](apps/web/src/state/projects.ts)
- [apps/web/src/styles/home/home-hero.css](apps/web/src/styles/home/home-hero.css)
- [apps/web/src/styles/home/plugins-home.css](apps/web/src/styles/home/plugins-home.css)
- [apps/web/tests/components/App.project-create-race.test.tsx](apps/web/tests/components/App.project-create-race.test.tsx)
- [apps/web/tests/components/HomeHero.plugin-picker.test.tsx](apps/web/tests/components/HomeHero.plugin-picker.test.tsx)
- [apps/web/tests/components/HomeHero.rail.test.tsx](apps/web/tests/components/HomeHero.rail.test.tsx)
- [apps/web/tests/components/HomeView.community-filter-decouple.test.tsx](apps/web/tests/components/HomeView.community-filter-decouple.test.tsx)
- [apps/web/tests/components/HomeView.media-options.test.tsx](apps/web/tests/components/HomeView.media-options.test.tsx)
- [apps/web/tests/components/HomeView.prefill.test.tsx](apps/web/tests/components/HomeView.prefill.test.tsx)
- [apps/web/tests/components/NewProjectPanel.media.test.tsx](apps/web/tests/components/NewProjectPanel.media.test.tsx)
- [apps/web/tests/components/NewProjectPanel.test.tsx](apps/web/tests/components/NewProjectPanel.test.tsx)
- [apps/web/tests/components/PluginsView.test.tsx](apps/web/tests/components/PluginsView.test.tsx)
- [apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx](apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx)
- [apps/web/tests/components/plugins-home-facets.test.ts](apps/web/tests/components/plugins-home-facets.test.ts)
- [apps/web/tests/components/plugins-home-section.test.tsx](apps/web/tests/components/plugins-home-section.test.tsx)
- [apps/web/tests/runtime/amr-auth-retry-continuation.test.ts](apps/web/tests/runtime/amr-auth-retry-continuation.test.ts)
- [apps/web/tests/state/projects.test.ts](apps/web/tests/state/projects.test.ts)
- [packages/contracts/src/api/projects.ts](packages/contracts/src/api/projects.ts)

</details>



Open Design (OD) provides distinct user-facing output modes that define the user's experience, the type of inputs requested, and the artifact generation and export pipeline involved. Each skill in the system explicitly declares its mode in the `od.mode` field within its `SKILL.md` frontmatter, which is parsed into the `SkillSummary` type [apps/web/src/types.ts:92-92]().

These modes operate as a bridge from the user's broad natural language intent (Natural Language Space) to precise system behavior, comprising structured prompt stacks, skill execution, and preview rendering (Code Entity Space).

---

## Mode Mapping and Inference

When a user selects a skill or inputs a prompt, OD infers the appropriate mode to configure the workspace accordingly. The `HomeView` component orchestrates this by managing the `ActivePlugin` state, which includes the `projectKind` and `mediaSurface` [apps/web/src/components/HomeView.tsx:155-176]().

- **Explicit Selection:** If a skill is explicitly selected via the `SkillPicker` or `HomeHero` chips, its `mode` metadata is used to drive UI logic [apps/web/src/components/HomeHero.tsx:162-179]().
- **Tab-Based Inference:** The `NewProjectPanel` uses tabs (`prototype`, `live-artifact`, `deck`, `template`, `media`, `other`) to map user intent to specific `ProjectMetadata` kinds [apps/web/src/components/NewProjectPanel.tsx:126-126]().
- **Analytics Mapping:** The system uses the `projectKindFromMetadataToTracking` utility to map generated outputs to specific mode categories for telemetry [apps/web/src/App.tsx:25-25]().

### Mode Overview Table

| Mode | Purpose | Typical Output Artifacts | Preview / Rendering Pipeline |
|---|---|---|---|
| **Prototype** | Interactive web/mobile app prototypes | `index.html`, React `App.tsx` | Sandboxed `srcdoc` iframe (HTML/JSX) [apps/web/src/App.tsx:87-89]() |
| **Deck** | Presentation slides and decks | Single/multi-page HTML decks, PDF, PPTX | Deck bridge injected in iframe; slide nav logic [apps/web/src/components/HomeHero.tsx:90-90]() |
| **Template** | Document/work product templates | Template HTML (`base.html`), preview images | Template picker and gallery preview [apps/web/src/components/HomeHero.tsx:90-90]() |
| **Design System**| Visual language / style system definitions | `DESIGN.md`, `tokens.css`, `components.html` | Design system preview and showcase [apps/web/src/App.tsx:83-85]() |
| **Media** | Generative images, videos, and audio | PNG, MP4, MP3 assets | Unified media dispatch [apps/web/src/components/NewProjectPanel.tsx:127-127]() |

### High-Level Mode Routing Diagram

```mermaid
graph TD
  UserIntent["User Prompt or HomeHero Chip"] --> ModeInference["HomeView.tsx"]

  ModeInference -->|"tab=prototype"| Prototype["Prototype Mode"]
  ModeInference -->|"tab=deck"| Deck["Deck Mode"]
  ModeInference -->|"tab=template"| Template["Template Mode"]
  ModeInference -->|"tab=media"| Media["Media Mode"]
  ModeInference -->|"tab=design-system"| DesignSystem["Design System Mode"]

  Prototype --> ProtoEngine["srcdoc.ts"]
  Deck --> DeckEngine["deck-framework.ts"]
  Template --> TemplateEngine["projects.ts"]
  DesignSystem --> DesignSystemFlow["DesignSystemFlow.tsx"]
  Media --> MediaEngine["media/models.ts"]
```

Sources: [apps/web/src/components/HomeView.tsx:155-176](), [apps/web/src/components/NewProjectPanel.tsx:126-126](), [apps/web/src/App.tsx:25-25](), [apps/web/src/App.tsx:87-89](), [apps/web/src/components/HomeHero.tsx:90-90](), [apps/web/src/App.tsx:83-85]()

---

## 1. Prototype Mode

Prototype Mode is the default mode optimized for UI/UX design workflows focused on web and mobile prototypes. It is triggered when the `prototype` chip is active in the `HomeHero` [apps/web/src/components/HomeHero.tsx:53-56]().

- **Inputs:** Active `SKILL.md`, interactive inputs, and the active `DESIGN.md` [apps/web/src/components/HomeView.tsx:155-163]().
- **Outputs:** Single-page or multi-screen applications rendered as `index.html` or React components.
- **Preview:** Managed via `IframeKeepAliveProvider` for sandboxed rendering [apps/web/src/App.tsx:87-89]().

For in-depth details, see [Prototype Mode](#6.1).

Sources: [apps/web/src/components/HomeHero.tsx:53-56](), [apps/web/src/components/HomeView.tsx:155-163](), [apps/web/src/App.tsx:87-89]()

---

## 2. Deck Mode

Deck Mode targets the creation of presentation slide decks, enforcing structured layouts via prompt directives and slide-navigation runtime bridges.

- **Framework:** Injects a deck framework directive in the system prompt.
- **Navigation & Preview:** Utilizes `useDeckPreviewScale` and sandboxed iframe bridges for slide swiping and thumbnail navigation [apps/web/src/components/HomeHero.tsx:90-90]().
- **Export:** Converts slide trees into PDF and PPTX export pipelines.

For full coverage, see [Deck Mode](#6.2).

Sources: [apps/web/src/components/HomeHero.tsx:90-90]()

---

## 3. Template Mode

Template Mode focuses on reusable document structures where structured content inputs and layout consistency are paramount.

- **Gallery:** Users pick templates using the `TemplatePicker` [apps/web/src/components/HomeHero.tsx:90-90]().
- **Persistence:** Managed through `projects.ts` APIs [apps/web/src/state/projects.ts:56-57]().

Details on this mode reside in [Template & Design System Modes](#6.3).

Sources: [apps/web/src/components/HomeHero.tsx:90-90](), [apps/web/src/state/projects.ts:56-57]()

---

## 4. Design System Mode

Design System Mode produces visual language specifications serving as reusable style guides and component libraries.

- **Core Output:** Generates and edits `DESIGN.md`, `tokens.css`, and `components.html`.
- **Flow:** Handled through `DesignSystemCreationFlow` and `DesignSystemDetailView` [apps/web/src/App.tsx:83-85]().

See [Template & Design System Modes](#6.3) for details.

Sources: [apps/web/src/App.tsx:83-85]()

---

## 5. Media Mode

Media Mode handles generation tasks for standalone images, videos, and audio assets directly from prompt parameters and provider models.

- **Surfaces:** Supports `image`, `video`, and `audio` media surfaces via `NewProjectPanel` [apps/web/src/components/NewProjectPanel.tsx:127-127]().
- **Integration:** Dispatches generation to external providers using definitions in `media/models.ts` [apps/web/src/media/models.ts:42-52]().

Sources: [apps/web/src/components/NewProjectPanel.tsx:127-127](), [apps/web/src/media/models.ts:42-52]()

---

## Bridging Natural Language Space to Code Entities

This diagram maps user prompt inputs and skill declarations (Natural Language Space) directly to the corresponding React components and state modules (Code Entity Space).

```mermaid
graph LR
  subgraph "Natural_Language_Space"
    UserBrief["User Prompt or Brief"]
    SkillSummary["SkillSummary (SKILL.md)"]
    ProjectKind["ProjectKind (e.g., 'prototype', 'deck')"]
    MediaSurface["MediaSurface (e.g., 'image', 'video')"]
  end

  subgraph "Code_Entity_Space"
    HomeHero["HomeHero.tsx"]
    HomeView["HomeView.tsx"]
    NewProjectPanel["NewProjectPanel.tsx"]
    ProjectsState["state/projects.ts"]
    ProjectView["ProjectView.tsx"]
    MediaModels["media/models.ts"]
    DesignSystemFlow["DesignSystemFlow.tsx"]
  end

  UserBrief --> HomeHero
  SkillSummary --> HomeView
  ProjectKind --> NewProjectPanel
  MediaSurface --> NewProjectPanel
  HomeHero --> HomeView
  HomeView --> NewProjectPanel
  NewProjectPanel --> ProjectsState
  ProjectsState --> ProjectView
  NewProjectPanel --> MediaModels
  NewProjectPanel --> DesignSystemFlow
```

Sources: [apps/web/src/components/HomeHero.tsx:125-183](), [apps/web/src/components/HomeView.tsx:155-182](), [apps/web/src/state/projects.ts:151-166](), [apps/web/src/components/NewProjectPanel.tsx:126-127](), [apps/web/src/media/models.ts:42-52](), [apps/web/src/App.tsx:83-85]()

---

## Summary

Open Design's output modes bridge user intent and code infrastructure. Review the child pages for implementation specifics:

- [Prototype Mode](#6.1)
- [Deck Mode](#6.2)
- [Template & Design System Modes](#6.3)

---

Sources:
[apps/web/src/types.ts:92-92]()
[apps/web/src/components/HomeView.tsx:155-176]()
[apps/web/src/components/NewProjectPanel.tsx:126-126]()
[apps/web/src/state/projects.ts:56-57]()
[apps/web/src/components/HomeHero.tsx:90-90]()
[apps/web/src/App.tsx:25-25]()
[apps/web/src/App.tsx:87-89]()
[apps/web/src/App.tsx:83-85]()
[apps/web/src/media/models.ts:42-52]()

---

# Page: Prototype Mode

# Prototype Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/routes/project/index.ts](apps/daemon/src/routes/project/index.ts)
- [apps/daemon/tests/project-file-range.test.ts](apps/daemon/tests/project-file-range.test.ts)
- [apps/web/src/components/FileViewer.tsx](apps/web/src/components/FileViewer.tsx)
- [apps/web/src/components/ManualEditPanel.tsx](apps/web/src/components/ManualEditPanel.tsx)
- [apps/web/src/components/file-viewer-render-mode.ts](apps/web/src/components/file-viewer-render-mode.ts)
- [apps/web/src/edit-mode/bridge.ts](apps/web/src/edit-mode/bridge.ts)
- [apps/web/src/edit-mode/source-patches.ts](apps/web/src/edit-mode/source-patches.ts)
- [apps/web/src/edit-mode/types.ts](apps/web/src/edit-mode/types.ts)
- [apps/web/src/index.css](apps/web/src/index.css)
- [apps/web/src/runtime/deck-thumbnail-parser.ts](apps/web/src/runtime/deck-thumbnail-parser.ts)
- [apps/web/src/runtime/srcdoc.ts](apps/web/src/runtime/srcdoc.ts)
- [apps/web/tests/components/FileViewer.manual-edit-history.test.tsx](apps/web/tests/components/FileViewer.manual-edit-history.test.tsx)
- [apps/web/tests/components/FileViewer.manual-edit.test.tsx](apps/web/tests/components/FileViewer.manual-edit.test.tsx)
- [apps/web/tests/components/FileViewer.srcdoc-reload-races.test.tsx](apps/web/tests/components/FileViewer.srcdoc-reload-races.test.tsx)
- [apps/web/tests/components/FileViewer.test.tsx](apps/web/tests/components/FileViewer.test.tsx)
- [apps/web/tests/components/ManualEditPanel.test.tsx](apps/web/tests/components/ManualEditPanel.test.tsx)
- [apps/web/tests/components/file-viewer-render-mode.test.ts](apps/web/tests/components/file-viewer-render-mode.test.ts)
- [apps/web/tests/components/manual-edit-kind.test.ts](apps/web/tests/components/manual-edit-kind.test.ts)
- [apps/web/tests/edit-mode/bridge.test.ts](apps/web/tests/edit-mode/bridge.test.ts)
- [apps/web/tests/runtime/deck-thumbnail-parser.test.ts](apps/web/tests/runtime/deck-thumbnail-parser.test.ts)
- [apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts](apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts)
- [apps/web/tests/runtime/srcdoc-deck-bridge-nested-slides.test.ts](apps/web/tests/runtime/srcdoc-deck-bridge-nested-slides.test.ts)
- [apps/web/tests/runtime/srcdoc-transport.test.ts](apps/web/tests/runtime/srcdoc-transport.test.ts)
- [apps/web/tests/runtime/srcdoc.test.ts](apps/web/tests/runtime/srcdoc.test.ts)
- [packages/contracts/src/runtime/deck-stage-fallback.ts](packages/contracts/src/runtime/deck-stage-fallback.ts)
- [packages/contracts/tests/deck-stage-fallback.test.ts](packages/contracts/tests/deck-stage-fallback.test.ts)

</details>



Prototype Mode is the primary output mode in Open Design (OD) for generating interactive, single-screen or multi-component web applications. It leverages the agent's ability to produce self-contained HTML, JavaScript, and CSS artifacts that adhere to a specific visual identity and functional workflow.

---

## UX Flow and Inputs

The Prototype Mode flow is designed to minimize "AI slop" by front-loading constraints before the agent begins generation and allowing user refinements through integrated surfaces post-generation.

### 1. Discovery and Structured Inputs

When a user initiates a project in Prototype Mode, the system captures intent and platform requirements via the `ChatComposer` [apps/web/src/components/FileViewer.tsx:1-5]() and related components:

-   **Platform Selection**: Users choose from presets (responsive, mobile, desktop). This guides the agent's context and output artifact fidelity.
-   **Design Systems**: The user selects an active design system, which is injected as `DESIGN.md` into the prompt stack for stylistic consistency.
-   **Fidelity**: The user chooses between high-fidelity or wireframe modes, influencing generation style.

The inputs are processed by `ChatComposer`, which supports structured inputs like slash commands and file attachments [apps/web/src/components/FileViewer.tsx:1-5]().

### 2. Prompt Composition

The system compiles the final prompt by layering multiple context sources:

1.  **Official Designer Prompt**: An overarching system prompt enforcing output contracts (e.g., wrapping code in `<artifact>` tags).
2.  **Active Design System (`DESIGN.md`)**: Style tokens and component guidelines.
3.  **Active Skill (`SKILL.md`)**: Core logic guiding generation, providing templated prompts.
4.  **User Inputs**: Free-text and structured data from the chat pane.

---

## System Data Flow

The following diagram maps the user's natural language intent through the prompt stack to the final rendered prototype artifact.

### Prototype Generation Logic

```mermaid
graph TD
  subgraph "Natural Language Space"
    UserPrompt["User Intent (ChatComposer)"]
    Message["ChatMessage"]
  end

  subgraph "Code Entity Space (Daemon & Frontend)"
    Registry["registry.ts (fetchSkill, fetchProjectFiles)"]
    Daemon["streamViaDaemon()"]
    Parser["createArtifactParser()"]
    FileViewer["FileViewer.tsx"]
    SrcDoc["buildSrcdoc() (runtime/srcdoc.ts)"]
  end

  UserPrompt --> Message
  Message -- "streamViaDaemon" --> Daemon
  Registry --> Daemon
  Daemon -- "AgentEvent Stream" --> Parser
  Parser -- "HTML Artifact" --> FileViewer
  FileViewer -- "SrcdocOptions" --> SrcDoc
```

Sources: [apps/web/src/components/FileViewer.tsx:1-5](), [apps/web/src/providers/registry.ts:133-152](), [apps/web/src/runtime/srcdoc.ts:69-110]().

---

## Preview and Refinement

### Sandboxed Preview iframe and Render Modes

The prototype is rendered inside an `<iframe>` using either a direct URL load or an inline `srcdoc` bridge depending on feature flags and active modes as evaluated by `shouldUrlLoadHtmlPreview` [apps/web/src/components/file-viewer-render-mode.ts:102-134]():

-   **URL-load Mode**: `<iframe src="/api/projects/:id/raw/:file">` is used for multi-file web applications where asset caching, source maps, and separate script requests are preferred [apps/web/src/components/file-viewer-render-mode.ts:1-10]().
-   **Srcdoc Inline Mode**: Handled by `buildSrcdoc` [apps/web/src/runtime/srcdoc.ts:69-110](), which wraps HTML fragments in a minimal doctype shell and injects communication bridges (`commentBridge`, `inspectBridge`, `editBridge`, `paletteBridge`) when inspector or edit surfaces are active.
-   **Guards**: Implements a **Redirect-loop guard** via `nextRedirectGuardState` [apps/web/src/runtime/srcdoc.ts:149-157]() to prevent `meta-refresh` loops from freezing the UI, along with focus guards and motion-freezing for thumbnail renderers [apps/web/src/runtime/srcdoc.ts:81-96](). The daemon also injects these guards for URL-loaded previews [apps/daemon/src/routes/project/index.ts:21-26]().

`FileViewer` [apps/web/src/components/FileViewer.tsx:1-5]() manages the iframe lifecycle, cooperating with `PooledIframe` and `IframeKeepAliveProvider` to maintain performance during rapid reloads [apps/web/tests/components/FileViewer.test.tsx:89-93]().

### Refinement Surfaces

1.  **Chat Surface**: Iterative instructions via the chat composer and message history.
2.  **Comment Mode**: Users annotate the prototype using the comment system integrated directly into `FileViewer` [apps/web/src/components/FileViewer.tsx:1-17](). The `commentBridge` option in `buildSrcdoc` [apps/web/src/runtime/srcdoc.ts:75]() enables this functionality.
3.  **Manual Edit Panel**: Direct DOM patching and source overrides managed via `InspectOverrideMap` and functions like `applyInspectOverridesToSource` [apps/web/tests/components/FileViewer.test.tsx:71-93](). The `editBridge` option in `buildSrcdoc` [apps/web/src/runtime/srcdoc.ts:78]() and `buildManualEditBridge` [apps/web/src/runtime/srcdoc.ts:61]() are crucial for this.
4.  **Tweaks Palette**: Real-time CSS variable editing synced via the palette bridge and detected via `hasTweaksTemplate` [apps/web/src/components/file-viewer-render-mode.ts:91-94](). The `paletteBridge` option in `buildSrcdoc` [apps/web/src/runtime/srcdoc.ts:79]() facilitates this.

---

## Output Artifacts

Prototype Mode produces artifacts stored on the local filesystem and indexed in SQLite via daemon API routes [apps/daemon/src/routes/project/index.ts:1-50]():

-   `index.html`: The primary interactive entry point.
-   `assets/`: Auxiliary files (images, CSS, scripts).

These are managed via `writeProjectTextFile` and `uploadProjectFiles` [apps/web/src/providers/registry.ts:133-152]().

### Artifact Persistence Flow

```mermaid
graph LR
  subgraph "Frontend UI"
    FV["FileViewer.tsx"]
    Workspace["FileWorkspace.tsx"]
  end

  subgraph "Registry Providers"
    WPTF["writeProjectTextFile()"]
    UPF["uploadProjectFiles()"]
  end

  subgraph "Daemon Persistence"
    DB["SQLite (db.ts)"]
    FS["Project Directory (Filesystem)"]
  end

  FV -- "Manual Edit" --> WPTF
  Workspace -- "Upload Assets" --> UPF
  WPTF --> FS
  UPF --> FS
  FS -.-> DB
```

Sources: [apps/web/src/components/FileViewer.tsx:133-153](), [apps/web/src/providers/registry.ts:133-152](), [apps/daemon/src/routes/project/index.ts:1-50]().

---

## Default Prototype Templates

Prototype Mode supports general interactive web templates and structured skill bindings provided through the plugin and design system registries.

| Template / Skill Kind | Purpose | Target Environment |
| :--- | :--- | :--- |
| `prototype` | General interactive web prototypes | Responsive Web Browser |
| `live-artifact` | Data-backed components with refresh logic | Live Data View |
| `deck` | Presentation-focused slide decks | Slide Viewer (`deck: true`) |
| `template` | Reusable design starters | Responsive Workspace |

Sources: [apps/web/src/runtime/srcdoc.ts:69-110](), [apps/web/src/components/file-viewer-render-mode.ts:23-83]().

---

### Sources
- [apps/web/src/index.css:1-34]()
- [apps/web/src/components/FileViewer.tsx:1-190]()
- [apps/web/tests/components/FileViewer.test.tsx:1-198]()
- [apps/web/src/runtime/srcdoc.ts:1-157]()
- [apps/daemon/src/routes/project/index.ts:1-183]()
- [apps/web/tests/runtime/srcdoc.test.ts:1-166]()
- [apps/daemon/tests/project-file-range.test.ts:1-184]()
- [apps/web/src/components/file-viewer-render-mode.ts:1-143]()
- [apps/web/tests/components/file-viewer-render-mode.test.ts:1-155]()
- [apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts:1-181]()
- [apps/web/src/runtime/deck-thumbnail-parser.ts:1-165]()
- [apps/web/src/edit-mode/bridge.ts:1-154]()

---

# Page: Deck Mode

# Deck Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/prompts/deck-framework.ts](apps/daemon/src/prompts/deck-framework.ts)
- [apps/daemon/src/prompts/discovery.ts](apps/daemon/src/prompts/discovery.ts)
- [apps/daemon/src/prompts/media-contract.ts](apps/daemon/src/prompts/media-contract.ts)
- [apps/daemon/src/prompts/system.ts](apps/daemon/src/prompts/system.ts)
- [apps/daemon/src/routes/project/index.ts](apps/daemon/src/routes/project/index.ts)
- [apps/daemon/tests/assemble-example-title-patterns.test.ts](apps/daemon/tests/assemble-example-title-patterns.test.ts)
- [apps/daemon/tests/project-file-range.test.ts](apps/daemon/tests/project-file-range.test.ts)
- [apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap](apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap)
- [apps/daemon/tests/prompts/api-mode-override.test.ts](apps/daemon/tests/prompts/api-mode-override.test.ts)
- [apps/daemon/tests/prompts/discovery-form.test.ts](apps/daemon/tests/prompts/discovery-form.test.ts)
- [apps/daemon/tests/prompts/discovery-localization-drift.test.ts](apps/daemon/tests/prompts/discovery-localization-drift.test.ts)
- [apps/daemon/tests/prompts/discovery-todo-cap.test.ts](apps/daemon/tests/prompts/discovery-todo-cap.test.ts)
- [apps/daemon/tests/prompts/system.test.ts](apps/daemon/tests/prompts/system.test.ts)
- [apps/daemon/tests/system-prompt-template.test.ts](apps/daemon/tests/system-prompt-template.test.ts)
- [apps/desktop/src/main/artifact-export.ts](apps/desktop/src/main/artifact-export.ts)
- [apps/desktop/src/main/deck-capture.ts](apps/desktop/src/main/deck-capture.ts)
- [apps/desktop/src/main/pdf-export.ts](apps/desktop/src/main/pdf-export.ts)
- [apps/desktop/tests/main/artifact-document-load-bound.test.ts](apps/desktop/tests/main/artifact-document-load-bound.test.ts)
- [apps/desktop/tests/main/base-href-precedence.test.ts](apps/desktop/tests/main/base-href-precedence.test.ts)
- [apps/desktop/tests/main/export-title-replacement-patterns.test.ts](apps/desktop/tests/main/export-title-replacement-patterns.test.ts)
- [apps/desktop/tests/main/pptx-cjk-typeface.test.ts](apps/desktop/tests/main/pptx-cjk-typeface.test.ts)
- [apps/desktop/tests/main/pptx-editable-fidelity.test.ts](apps/desktop/tests/main/pptx-editable-fidelity.test.ts)
- [apps/desktop/tests/main/pptx-layered-background.test.ts](apps/desktop/tests/main/pptx-layered-background.test.ts)
- [apps/desktop/tests/main/save-print-ready-document-as-pdf.test.ts](apps/desktop/tests/main/save-print-ready-document-as-pdf.test.ts)
- [apps/desktop/tests/main/scroll-stitch-geometry.test.ts](apps/desktop/tests/main/scroll-stitch-geometry.test.ts)
- [apps/web/src/analytics/export-error-code.ts](apps/web/src/analytics/export-error-code.ts)
- [apps/web/src/components/FileViewer.tsx](apps/web/src/components/FileViewer.tsx)
- [apps/web/src/components/file-viewer-render-mode.ts](apps/web/src/components/file-viewer-render-mode.ts)
- [apps/web/src/index.css](apps/web/src/index.css)
- [apps/web/src/runtime/deck-thumbnail-parser.ts](apps/web/src/runtime/deck-thumbnail-parser.ts)
- [apps/web/src/runtime/exports.ts](apps/web/src/runtime/exports.ts)
- [apps/web/src/runtime/srcdoc.ts](apps/web/src/runtime/srcdoc.ts)
- [apps/web/tests/analytics/export-error-code.test.ts](apps/web/tests/analytics/export-error-code.test.ts)
- [apps/web/tests/components/FileViewer.srcdoc-reload-races.test.tsx](apps/web/tests/components/FileViewer.srcdoc-reload-races.test.tsx)
- [apps/web/tests/components/FileViewer.test.tsx](apps/web/tests/components/FileViewer.test.tsx)
- [apps/web/tests/components/file-viewer-render-mode.test.ts](apps/web/tests/components/file-viewer-render-mode.test.ts)
- [apps/web/tests/runtime/deck-thumbnail-parser.test.ts](apps/web/tests/runtime/deck-thumbnail-parser.test.ts)
- [apps/web/tests/runtime/exports.test.ts](apps/web/tests/runtime/exports.test.ts)
- [apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts](apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts)
- [apps/web/tests/runtime/srcdoc-deck-bridge-nested-slides.test.ts](apps/web/tests/runtime/srcdoc-deck-bridge-nested-slides.test.ts)
- [apps/web/tests/runtime/srcdoc-transport.test.ts](apps/web/tests/runtime/srcdoc-transport.test.ts)
- [apps/web/tests/runtime/srcdoc.test.ts](apps/web/tests/runtime/srcdoc.test.ts)
- [mocks/scripts/contract-check.sh](mocks/scripts/contract-check.sh)
- [packages/contracts/src/index.ts](packages/contracts/src/index.ts)
- [packages/contracts/src/prompts/deck-framework.ts](packages/contracts/src/prompts/deck-framework.ts)
- [packages/contracts/src/prompts/discovery.ts](packages/contracts/src/prompts/discovery.ts)
- [packages/contracts/src/prompts/media-contract.ts](packages/contracts/src/prompts/media-contract.ts)
- [packages/contracts/src/prompts/system.ts](packages/contracts/src/prompts/system.ts)
- [packages/contracts/src/runtime/deck-stage-fallback.ts](packages/contracts/src/runtime/deck-stage-fallback.ts)
- [packages/contracts/tests/deck-stage-fallback.test.ts](packages/contracts/tests/deck-stage-fallback.test.ts)
- [packages/contracts/tests/system-prompt-api-mode.test.ts](packages/contracts/tests/system-prompt-api-mode.test.ts)
- [packages/contracts/tests/system-prompt.test.ts](packages/contracts/tests/system-prompt.test.ts)

</details>



Deck Mode is a specialized output mode in Open Design (OD) focused on generating interactive presentation decks. It differs from **Prototype** mode by offering slide-based navigation, a dedicated bridge architecture between the host and the artifact iframe, and a multi-format export pipeline tailored for presentation outputs (PPTX, PDF, HTML, ZIP). This mode is designed to manage high-fidelity decks while maintaining UX continuity and alignment with editorial and visual design norms.

Key skill and template families driving Deck Mode include `html-ppt`, `guizang-ppt`, and `replit-deck`.

---

### Deck UX Flow & Slide Navigation

The Deck Mode user experience begins when a deck-oriented skill is selected or inferred by the system from user input (`skillMode === 'deck'` or `metadata.kind === 'deck'`). Slide navigation is enabled and tracked actively by the frontend for smooth preview transitions.

Main steps in the UX flow:

1.  **Discovery & Input Collection:** Capture audience, tone, and content parameters for slide generation. The system prompt enforces a `<question-form id="discovery">` on turn 1 to gather these details [apps/daemon/src/prompts/discovery.ts:42-45]().
2.  **Visual Direction Selection:** User or agent selects a visual theme or applies a bound `DESIGN.md` design system token set [apps/daemon/src/prompts/system.ts:10-11]().
3.  **Generation:** The agent, guided by the deck framework directive [apps/daemon/src/prompts/deck-framework.ts:10]() and active `SKILL.md`, generates a semantic HTML artifact representing the deck [packages/contracts/tests/system-prompt.test.ts:123-127]().
4.  **Preview & Slide Navigation:** The artifact is rendered inside a sandboxed iframe (`apps/web/src/components/FileViewer.tsx`) with the host injecting the **Deck Bridge** `postMessage` handler for slide navigation and status synchronization.

Slide state (active slide index and total slide count) is tracked in the viewer to support per-slide image capture and PDF stitching [apps/web/tests/runtime/exports.test.ts:31-37]().

Title: "Natural Language to Code Entity: Deck Generation and UX Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User Request: Create Pitch Deck"] --> NL2["System Inference: deck mode"]
    end

    subgraph "Code Entity Space: Daemon Prompts"
        NL2 --> SP["apps/daemon/src/prompts/system.ts::composeSystemPrompt"]
        SP --> DF["apps/daemon/src/prompts/deck-framework.ts::renderDeckFrameworkDirective"]
    end

    subgraph "Code Entity Space: Web Runtime"
        DF --> SRC["apps/web/src/runtime/srcdoc.ts::buildSrcdoc"]
        SRC --> FV["apps/web/src/components/FileViewer.tsx"]
        FV --> NAV["apps/web/src/runtime/slide-nav.ts::shouldConsumeSlideNav"]
    end

    NAV --> UI["Slide Navigation & Controls"]
```
Sources: [apps/daemon/src/prompts/discovery.ts:42-45](), [apps/daemon/src/prompts/system.ts:10-11](), [apps/daemon/src/prompts/deck-framework.ts:10](), [apps/web/src/runtime/srcdoc.ts:1-17]()

---

### The Deck Bridge and Framework Directive

The **Deck Bridge** is a JavaScript snippet injected into the HTML `srcDoc` by `buildSrcdoc` in `apps/web/src/runtime/srcdoc.ts` when rendering a Deck Mode artifact. It enables the host to control slide navigation through `postMessage` without the iframe needing keyboard focus [apps/web/src/runtime/srcdoc.ts:9-17]().

*   **Host → iframe Messages:** Slide navigation actions (`{ type: 'od:slide', action: 'next' | 'prev' | 'first' | 'last' | 'go', index?: number }`).
*   **iframe → Host Messages:** Status updates (`od:slide-state` and `od:deck-ready`) containing active indexes and total slide counts [apps/web/src/runtime/srcdoc.ts:27-30]().

The **Deck Framework Directive** (`renderDeckFrameworkDirective`) is pinned in the system prompt stack for decks [packages/contracts/src/prompts/deck-framework.ts:1-39](). It establishes a stable 1920×1080 fixed canvas anchored at the top-left, scaled to fit the viewport via CSS transforms and hiding non-active slide states using `:not(.active) { display: none !important; }` [packages/contracts/src/prompts/deck-framework.ts:1-110]().

Sources: [apps/web/src/runtime/srcdoc.ts:9-30](), [packages/contracts/src/prompts/deck-framework.ts:1-110]()

---

### Thumbnail Rail & Preview Isolation

The thumbnail rail surfaces low-overhead miniature previews of every slide in the deck.

*   **Motion Freeze:** When rendering thumbnails, `buildSrcdoc` accepts a `freezeMotion: true` option that injects CSS overriding animation and transition durations (`animation-duration: 0.001s !important`), forcing keyframe animations to settle instantly so N thumbnail iframes do not exhaust compositor memory [apps/web/src/runtime/srcdoc.ts:89-95]().
*   **Thumbnail Parser:** `apps/web/src/runtime/deck-thumbnail-parser.ts` extracts slide titles, numbers, and layout markers from the raw HTML source to construct the thumbnail rail DOM without requiring full live execution of every slide.

Sources: [apps/web/src/runtime/srcdoc.ts:89-95](), [apps/web/src/runtime/deck-thumbnail-parser.ts:1-50]()

---

### Export Pipeline: PPTX and PDF

Deck Mode supports high-fidelity exports by leveraging a headless Electron environment in the desktop app to capture individual slides as high-resolution images or structured presentations [apps/desktop/src/main/deck-capture.ts:1-25]().

| Format | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| **PDF** | Electron captures each slide as a PNG/JPEG using `capturePage` and stitches them into a multi-page PDF via `printToPDF`. | [apps/desktop/src/main/pdf-export.ts:1-100]() |
| **PPTX** | Uses the `dom-to-pptx` vendor bundle injected into a hidden Electron window (`apps/desktop/vendor/dom-to-pptx`) to generate editable slides. | [apps/desktop/src/main/deck-capture.ts:18-52]() |
| **HTML** | Client-side export wrapping the artifact into a standalone file via `exportAsHtml`. | [apps/web/src/runtime/exports.ts:85-89]() |
| **ZIP** | Bundles the HTML artifact with `DESIGN-HANDOFF.md` and `DESIGN-MANIFEST.json`. | [apps/web/src/runtime/exports.ts:160-172]() |

#### Capture Geometry and Slide Detection
To ensure pixel-perfect exports, `sourceLooksLikeExportableDeck` detects slide surfaces using specific selectors like `.slide`, `[data-screen-label]`, `.deck-slide`, and `.ppt-slide` [apps/web/src/runtime/exports.ts:178-180](). The desktop bridge renders these at a logical 1920x1080 size (`SLIDE_W`, `SLIDE_H`), allowing Electron's capture layer to emit native high-DPI pixel buffers [apps/desktop/src/main/deck-capture.ts:137-140]().

Title: "Natural Language to Code Entity: Deck Export Pipeline"
```mermaid
graph TD
    subgraph "Natural Language / User Action"
        U1["User clicks Export PPTX/PDF"] --> U2["Action dispatched to Desktop Bridge"]
    end

    subgraph "Code Entity Space: Export Dispatchers"
        U2 --> E1["apps/web/src/runtime/exports.ts::exportProjectAsPptx"]
        U2 --> E2["apps/web/src/runtime/exports.ts::exportProjectAsPdf"]
    end

    subgraph "Code Entity Space: Electron Main Process"
        E1 --> DC["apps/desktop/src/main/deck-capture.ts::renderDeckSlides"]
        E2 --> PE["apps/desktop/src/main/pdf-export.ts::waitForPrintableContent"]
        DC --> BW["BrowserWindow (Hidden)"]
        BW --> VEND["dom-to-pptx.bundle.js"]
    end

    VEND --> OUT1["presentation.pptx"]
    PE --> OUT2["presentation.pdf"]
```
Sources: [apps/web/src/runtime/exports.ts:85-180](), [apps/desktop/src/main/deck-capture.ts:18-140](), [apps/desktop/src/main/pdf-export.ts:1-100]()

---

### Deck Template Families

Open Design bundles three primary deck template and skill families located under `design-templates/` and `plugins/_official/`:

*   **`html-ppt`:** The foundational HTML-based presentation format featuring standalone runtime slide transitions, progress indicators, and keyboard event bindings [apps/desktop/src/main/deck-capture.ts:148-150]().
*   **`guizang` (guizang-ppt):** Editorial, content-dense pitch deck family optimized for financial and strategic presentations, enforcing strict pre-flight token checks and high typography contrast.
*   **`replit-deck`:** Component-driven technical slide family built for live code embedding, system architecture breakdowns, and interactive developer-focused presentations.

Sources: [apps/desktop/src/main/deck-capture.ts:148-150]()

---

# Page: Template & Design System Modes

# Template & Design System Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/main/preload.cts](apps/desktop/src/main/preload.cts)
- [apps/desktop/tests/main/preload-host-boundary.test.ts](apps/desktop/tests/main/preload-host-boundary.test.ts)
- [apps/desktop/tests/main/updater-host-boundary.test.ts](apps/desktop/tests/main/updater-host-boundary.test.ts)
- [apps/web/src/components/DesignSystemFlow.tsx](apps/web/src/components/DesignSystemFlow.tsx)
- [apps/web/src/components/DesignSystemsTab.tsx](apps/web/src/components/DesignSystemsTab.tsx)
- [apps/web/src/components/MissingBrandFontsBanner.tsx](apps/web/src/components/MissingBrandFontsBanner.tsx)
- [apps/web/src/components/NewProjectModal.tsx](apps/web/src/components/NewProjectModal.tsx)
- [apps/web/src/components/workspace/SideChatTab.tsx](apps/web/src/components/workspace/SideChatTab.tsx)
- [apps/web/src/runtime/in-project-link.ts](apps/web/src/runtime/in-project-link.ts)
- [apps/web/src/styles/design-system-flow.css](apps/web/src/styles/design-system-flow.css)
- [apps/web/src/styles/home/new-project-modal.css](apps/web/src/styles/home/new-project-modal.css)
- [apps/web/tests/components/AssistantMessage.linkClick.test.tsx](apps/web/tests/components/AssistantMessage.linkClick.test.tsx)
- [apps/web/tests/components/DesignSystemFlow.test.tsx](apps/web/tests/components/DesignSystemFlow.test.tsx)
- [apps/web/tests/components/DesignSystemsTab.test.tsx](apps/web/tests/components/DesignSystemsTab.test.tsx)
- [apps/web/tests/components/FileWorkspace.design-system.test.tsx](apps/web/tests/components/FileWorkspace.design-system.test.tsx)
- [apps/web/tests/components/FileWorkspace.sideChatLinkRouting.test.tsx](apps/web/tests/components/FileWorkspace.sideChatLinkRouting.test.tsx)
- [apps/web/tests/components/MissingBrandFontsBanner.test.tsx](apps/web/tests/components/MissingBrandFontsBanner.test.tsx)
- [apps/web/tests/components/NewProjectModal.test.tsx](apps/web/tests/components/NewProjectModal.test.tsx)
- [apps/web/tests/components/workspace/SideChatTab.test.tsx](apps/web/tests/components/workspace/SideChatTab.test.tsx)
- [apps/web/tests/runtime/in-project-link.test.ts](apps/web/tests/runtime/in-project-link.test.ts)
- [packages/host/src/actions.ts](packages/host/src/actions.ts)
- [packages/host/src/detection.ts](packages/host/src/detection.ts)
- [packages/host/src/index.ts](packages/host/src/index.ts)
- [packages/host/src/normalize.ts](packages/host/src/normalize.ts)
- [packages/host/src/protocol.ts](packages/host/src/protocol.ts)
- [packages/host/src/testing.ts](packages/host/src/testing.ts)
- [packages/host/tests/index.test.ts](packages/host/tests/index.test.ts)

</details>



## Purpose & Scope
This page details Template Mode and Design System Mode in Open Design (OD). Template Mode covers galleries, structured content inputs, and re-skinning documents to `DESIGN.md`. Design System Mode covers ingestion sources, the 9-section specification output, split preview workspaces, set-as-active lifecycle flows, and background generation jobs.

Sources: [apps/web/src/components/DesignSystemFlow.tsx:13-33](), [apps/web/src/components/DesignSystemsTab.tsx:164-173]()

---

## 1. Template Mode

Template Mode targets structured, non-UI outputs such as product specs, reports, FAQs, or document-centric artifacts. The mode emphasizes structured content inputs rather than freestyle visual design.

### 1.1 Gallery & Selection

Template skills are tagged with the `od.mode: template` field in their `SKILL.md` frontmatter metadata. The frontend surfaces these as template options in the entry view:

- The `EntryView` React component renders a templates tab exposing these template skills [apps/web/src/components/EntryView.tsx:50-50]().
- The `NewProjectPanel` component presents these templates with their preview tiles (`preview.png`), allowing users to pick a template as a starting point [apps/web/src/components/NewProjectPanel.tsx:112-112]().

### 1.2 Template Format and Assets

A typical template skill contains a structured on-disk layout:
- **`assets/base.html`**: The base scaffolding HTML file serving as an artifact seed or skeleton.
- **`preview.png`**: High-fidelity preview image for display in galleries.
- **`SKILL.md`**: Defines structured `od.inputs` fields and parameters for the template.

### 1.3 Re-skinning with DESIGN.md

Template outputs can be visually re-skinned by applying the active Design System:
- The daemon creates a real project folder combining template assets with the active `DESIGN.md` file.
- The agent reads `DESIGN.md` to utilize CSS variables and design system tokens.

### Template Resolution Data Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        EV["EntryView.tsx"]
        NPP["NewProjectPanel.tsx"]
        REG["registry.ts"]
    end

    subgraph "Natural Language Space"
        SKILL_MD["SKILL.md"]
        ASSETS["base.html"]
        PREVIEW["preview.png"]
    end

    EV -- "renders Templates tab" --> NPP
    NPP -- "fetches templates" --> REG
    REG -- "reads skill dirs" --> SKILL_MD
    SKILL_MD -- "references" --> ASSETS
    SKILL_MD -- "references" --> PREVIEW
```

Sources: [apps/web/src/components/EntryView.tsx:50-50](), [apps/web/src/components/NewProjectPanel.tsx:112-112](), [apps/web/tests/components/NewProjectPanel.test.tsx:89-95]()

---

## 2. Design System Mode

Design System Mode concerns the generation and management of a `DESIGN.md` file — a formal 9-section specification defining visual design systems, including colors, typography, layout, components, motion, voice, and anti-patterns.

### 2.1 Input Sources & Ingestion

Design system creation can be initiated by:
1. Natural language brand briefs.
2. GitHub URL import [apps/web/src/components/DesignSystemFlow.tsx:147-148]().
3. Local file or folder upload [apps/web/src/components/DesignSystemFlow.tsx:149-151](). This process can be initiated via `openFolderDialog` [apps/web/src/providers/registry.ts:26-26]() or `pickAndImportHostProject` for desktop applications [packages/host/src/actions.ts:93-93]().
4. Library Assets ingestion using `takeDesignSystemAssetSeed` [apps/web/src/components/DesignSystemFlow.tsx:79-79]().

Users go through the `DesignSystemCreationFlow` UI in `DesignSystemFlow.tsx` [apps/web/src/components/DesignSystemFlow.tsx:13-33]().

### 2.2 The 9-Section DESIGN.md Schema

The design system is authored in a strict Markdown file parsed via `parseDesignMd` [apps/web/src/components/DesignSystemFlow.tsx:47-47]() into nine core sections:
1. Visual Theme
2. Color
3. Typography
4. Spacing
5. Layout
6. Components
7. Motion
8. Voice
9. Anti-patterns

### 2.3 Visualization & Split Preview

The `DesignSystemDetailView` provides a specialized UI [apps/web/src/components/DesignSystemFlow.tsx:18-19]():
- **File Workspace**: Direct editing of `DESIGN.md`, `tokens.css`, and `components.html` via `FileWorkspace` [apps/web/src/components/DesignSystemFlow.tsx:89-89]().
- **Chat Pane**: Side chat bound to the design system project for iterative refinement [apps/web/src/components/DesignSystemFlow.tsx:81-81](). The `ChatPane` component is used within `SideChatTab` [apps/web/src/components/workspace/SideChatTab.tsx:162-172]() to provide this functionality.
- **Package Audit**: Verifies design system asset integrity via `fetchProjectDesignSystemPackageAudit` [apps/web/src/components/DesignSystemFlow.tsx:23-23]().

### 2.4 Set-as-Active Flow & Generation Jobs

- Project state linkage uses `patchProject` to assign a `designSystemId` [apps/web/src/state/projects.ts:42-42]().
- Draft creation uses `createDesignSystemDraft` [apps/web/src/providers/registry.ts:14-14]().
- Token rebuilding uses `startDesignSystemTokenContractRebuildJob` [apps/web/src/providers/registry.ts:27-27]().
- Revisions are managed via `fetchDesignSystemRevisions` [apps/web/src/providers/registry.ts:24-24]().

### Design System Lifecycle Data Flow

```mermaid
graph LR
    subgraph "Code Entity Space"
        DSCF["DesignSystemCreationFlow (apps/web/src/components/DesignSystemFlow.tsx)"]
        DSDV["DesignSystemDetailView (apps/web/src/components/DesignSystemFlow.tsx)"]
        FW["FileWorkspace (apps/web/src/components/FileWorkspace.tsx)"]
        CDSD["createDesignSystemDraft() (apps/web/src/providers/registry.ts)"]
        SDSTCRJ["startDesignSystemTokenContractRebuildJob() (apps/web/src/providers/registry.ts)"]
        PP["patchProject() (apps/web/src/state/projects.ts)"]
        FPDSPA["fetchProjectDesignSystemPackageAudit() (apps/web/src/providers/registry.ts)"]
        CP["ChatPane (apps/web/src/components/ChatPane.tsx)"]
    end

    subgraph "Natural Language Space"
        BRAND_BRIEF["Brand Brief (User Input)"]
        GITHUB_URL["GitHub URL"]
        LOCAL_FILES["Local Files/Folders"]
        LIBRARY_ASSETS["Library Assets"]
        DESIGN_MD["DESIGN.md (9-Section Schema)"]
        TOKENS_CSS["tokens.css"]
        COMPONENTS_HTML["components.html"]
        PACKAGE_AUDIT_REPORT["Package Audit Report"]
    end

    BRAND_BRIEF --> DSCF
    GITHUB_URL --> DSCF
    LOCAL_FILES --> DSCF
    LIBRARY_ASSETS --> DSCF

    DSCF -- "calls" --> CDSD
    CDSD -- "initializes" --> DESIGN_MD
    DSDV -- "edits files in" --> FW
    FW -- "triggers" --> SDSTCRJ
    SDSTCRJ -- "builds" --> TOKENS_CSS
    DESIGN_MD -- "compiles to" --> COMPONENTS_HTML
    DSDV -- "uses" --> FPDSPA
    FPDSPA --> PACKAGE_AUDIT_REPORT
    DSDV -- "interacts with" --> CP
    DSDV -- "sets active DS via" --> PP
```

Sources: [apps/web/src/components/DesignSystemFlow.tsx:12-33](), [apps/web/src/providers/registry.ts:12-33](), [apps/web/src/components/DesignSystemsTab.tsx:45-50](), [packages/host/src/actions.ts:93-93](), [apps/web/src/components/workspace/SideChatTab.tsx:162-172]()

---

## 3. Implementation Details

### 3.1 File Link Routing & Workspace Integration

The `FileWorkspace` component handles specialized rendering when `designSystemProject` is present [apps/web/tests/components/FileWorkspace.design-system.test.tsx:218-220](). File link navigation resolves via `resolveChatFileLink` [apps/web/src/runtime/in-project-link.ts:91-117]().

### 3.2 Authority & Scoping

Design systems are organized into collections within `DesignSystemsTab` [apps/web/src/components/DesignSystemsTab.tsx:147-151](). The daemon enforces write safety and permissions via `canMutateUserDesignSystem` [apps/daemon/src/routes/design-systems.ts:82-82]().

Sources: [apps/web/src/runtime/in-project-link.ts:91-117](), [apps/web/src/components/DesignSystemsTab.tsx:147-151](), [apps/daemon/src/routes/design-systems.ts:82-82]()

---

# Page: Live Artifacts & Connectors

# Live Artifacts & Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/browser/browser-open.ts](apps/daemon/src/browser/browser-open.ts)
- [apps/daemon/src/browser/browser-use-diagnostics.ts](apps/daemon/src/browser/browser-use-diagnostics.ts)
- [apps/daemon/src/browser/index.ts](apps/daemon/src/browser/index.ts)
- [apps/daemon/src/connectors/catalog.ts](apps/daemon/src/connectors/catalog.ts)
- [apps/daemon/src/connectors/composio.ts](apps/daemon/src/connectors/composio.ts)
- [apps/daemon/src/connectors/routes.ts](apps/daemon/src/connectors/routes.ts)
- [apps/daemon/src/connectors/service.ts](apps/daemon/src/connectors/service.ts)
- [apps/daemon/src/critique/spawn-inputs.ts](apps/daemon/src/critique/spawn-inputs.ts)
- [apps/daemon/src/cwd-aliases.ts](apps/daemon/src/cwd-aliases.ts)
- [apps/daemon/src/daemon-startup.ts](apps/daemon/src/daemon-startup.ts)
- [apps/daemon/src/orbit-agent-summary.ts](apps/daemon/src/orbit-agent-summary.ts)
- [apps/daemon/src/orbit.ts](apps/daemon/src/orbit.ts)
- [apps/daemon/src/skills.ts](apps/daemon/src/skills.ts)
- [apps/daemon/src/tools/connectors.ts](apps/daemon/src/tools/connectors.ts)
- [apps/daemon/tests/browser-open.test.ts](apps/daemon/tests/browser-open.test.ts)
- [apps/daemon/tests/browser-use-diagnostics.test.ts](apps/daemon/tests/browser-use-diagnostics.test.ts)
- [apps/daemon/tests/composio-config.test.ts](apps/daemon/tests/composio-config.test.ts)
- [apps/daemon/tests/connectors-routes.test.ts](apps/daemon/tests/connectors-routes.test.ts)
- [apps/daemon/tests/connectors-service.test.ts](apps/daemon/tests/connectors-service.test.ts)
- [apps/daemon/tests/critique-spawn-inputs.test.ts](apps/daemon/tests/critique-spawn-inputs.test.ts)
- [apps/daemon/tests/cwd-aliases.test.ts](apps/daemon/tests/cwd-aliases.test.ts)
- [apps/daemon/tests/daemon-startup.test.ts](apps/daemon/tests/daemon-startup.test.ts)
- [apps/daemon/tests/orbit-agent-summary.test.ts](apps/daemon/tests/orbit-agent-summary.test.ts)
- [apps/daemon/tests/orbit.test.ts](apps/daemon/tests/orbit.test.ts)
- [apps/daemon/tests/skills.test.ts](apps/daemon/tests/skills.test.ts)
- [apps/web/src/components/ConnectorsBrowser.tsx](apps/web/src/components/ConnectorsBrowser.tsx)
- [apps/web/src/components/MemorySection.tsx](apps/web/src/components/MemorySection.tsx)
- [apps/web/src/providers/registry.ts](apps/web/src/providers/registry.ts)
- [apps/web/src/styles/viewer/library.css](apps/web/src/styles/viewer/library.css)
- [apps/web/src/styles/viewer/plugin-rail.css](apps/web/src/styles/viewer/plugin-rail.css)
- [apps/web/tests/components/ChatComposer.slash-popover-layout.test.tsx](apps/web/tests/components/ChatComposer.slash-popover-layout.test.tsx)
- [apps/web/tests/components/ConnectorsBrowser.test.tsx](apps/web/tests/components/ConnectorsBrowser.test.tsx)
- [apps/web/tests/components/EntryView.test.ts](apps/web/tests/components/EntryView.test.ts)
- [apps/web/tests/components/MemorySection.test.tsx](apps/web/tests/components/MemorySection.test.tsx)
- [apps/web/tests/components/SettingsDialog.orbit.test.tsx](apps/web/tests/components/SettingsDialog.orbit.test.tsx)
- [apps/web/tests/hooks/useBrandReadyPrompt.test.tsx](apps/web/tests/hooks/useBrandReadyPrompt.test.tsx)
- [apps/web/tests/providers/registry.test.ts](apps/web/tests/providers/registry.test.ts)
- [apps/web/tests/setup/jsdom-lexical.ts](apps/web/tests/setup/jsdom-lexical.ts)
- [apps/web/vitest.config.ts](apps/web/vitest.config.ts)
- [docs/critique-theater.md](docs/critique-theater.md)
- [packages/contracts/src/api/connectors.ts](packages/contracts/src/api/connectors.ts)
- [packages/contracts/src/examples.ts](packages/contracts/src/examples.ts)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



Live Artifacts represent the data-backed evolution of the Open Design artifact system. While standard artifacts are static code snapshots, **Live Artifacts** are persistent, dynamic entities that refresh their content over time using external data sources. This subsystem is powered by the **Connectors** framework, allowing agents and background workers to securely interact with third-party APIs (GitHub, Linear, Notion, Slack, etc.) and populate designs with real-world data.

For technical details, see the child pages:
- [Live Artifact Runtime](#7.1) — apps/daemon/src/live-artifacts/
- [Connectors System](#7.2) — apps/daemon/src/connectors/
- [Orbit — Daily Activity Digests](#7.3) — apps/daemon/src/orbit.ts

---

## Live Artifacts vs. Static Artifacts

Live Artifacts differ fundamentally from static artifacts across persistence, execution, and data flow:

| Feature | Static Artifact | Live Artifact |
|---|---|---|
| **Persistence** | Tied to a specific generation message or turn | Independent, persistent entity stored in the project |
| **Data Source** | Hardcoded in prompt or files | Dynamic; powered by Connectors that fetch real data |
| **Lifecycle** | Generated once and fixed | Periodic or manual refreshes update content |
| **UI Component** | Rendered via usual `FileViewer` components | Rendered with a specialized `LiveArtifactViewer` UI |

Metadata for these artifacts is persisted in the daemon's storage layer and fetched via registry calls like `fetchLiveArtifacts` [apps/web/src/providers/registry.ts:34]().

Sources: [apps/web/src/providers/registry.ts:70-85](), [apps/web/tests/providers/registry.test.ts:32-35]()

---

## System Architecture: Natural Language Space to Code Entity Space

The Live Artifacts subsystem bridges natural language agent commands with daemon-side data stores, refresh workers, and web frontend renderers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AgentClaudeCodex"]
        SkillMarkdown["SKILL.md"]
    end

    subgraph "CodeEntitySpace"
        LiveArtifactStore["LiveArtifactStore (apps/daemon/src/live-artifacts/store.ts)"]
        RefreshService["RefreshService (apps/daemon/src/live-artifacts/refresh-service.ts)"]
        LiveArtifactRoutes["LiveArtifactRoutes (apps/daemon/src/live-artifacts/routes.ts)"]
        LiveArtifactViewer["LiveArtifactViewer (apps/web/src/components/FileViewer.tsx)"]
    end

    Agent -->|"Invokes skill with `live-artifact` mode"| SkillMarkdown["SKILL.md (design-templates/live-artifact)"]
    SkillMarkdown -->|"Calls HTTP POST /api/live-artifacts"| LiveArtifactRoutes
    LiveArtifactRoutes -->|"Persists LiveArtifact (type `LiveArtifact`)"| LiveArtifactStore
    RefreshService -->|"Triggers background update"| LiveArtifactStore
    LiveArtifactStore -->|"Emits SSE event `live_artifact_refresh`"| LiveArtifactViewer
```

Sources: [apps/web/src/providers/registry.ts:70-85](), [apps/daemon/tests/connectors-routes.test.ts:1-10](), [apps/daemon/src/skills.ts:71](), [apps/daemon/src/daemon-startup.ts:1-10]()

---

## Live Artifact Refresh Lifecycle

Live Artifacts maintain a lifecycle governed by the daemon's background services:
- **Creation**: Agents initialize live artifacts using the `live-artifact` skill schema [apps/daemon/tests/skills.test.ts:36]().
- **Scheduled & Manual Refreshes**: The `RefreshService` periodically updates artifact payloads or responds to ad-hoc user triggers.
- **Locking & Concurrency**: Locks prevent overlapping refresh cycles for the same artifact ID.
- **Event Broadcasting**: Successful refreshes emit Server-Sent Events (`live_artifact_refresh`), prompting `LiveArtifactViewer` to reload the UI.

Sources: [apps/web/src/providers/registry.ts:70-85](), [apps/daemon/src/connectors/service.ts:1-25]()

---

## Connectors System Overview

Connectors provide the integration layer between Live Artifacts and external SaaS providers.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        ConnectorCatalog["ConnectorCatalog (apps/daemon/src/connectors/catalog.ts)"]
        ConnectorService["ConnectorService (apps/daemon/src/connectors/service.ts)"]
        ComposioIntegration["ComposioIntegration (apps/daemon/src/connectors/composio.ts)"]
        ConnectorRoutes["ConnectorRoutes (apps/daemon/src/connectors/routes.ts)"]
        ConnectorsBrowserUI["ConnectorsBrowser (apps/web/src/components/ConnectorsBrowser.tsx)"]
    end

    subgraph "ExternalSpace"
        OAuthProviders["OAuth Providers (e.g., GitHub, Notion)"]
        ThirdPartyAPIs["Third-Party APIs"]
    end

    ConnectorsBrowserUI -->|"Calls /api/connectors/*"| ConnectorRoutes
    ConnectorRoutes -->|"Uses `connectorService`"| ConnectorService
    ConnectorService -->|"Reads definitions from"| ConnectorCatalog
    ConnectorService -->|"Manages OAuth via"| ComposioIntegration
    ComposioIntegration -->|"Authorizes with"| OAuthProviders
    ConnectorService -->|"Executes tools against"| ThirdPartyAPIs
```

- **Catalog Definitions**: Declarative capabilities, required scopes, and tool lists are defined in `apps/daemon/src/connectors/catalog.ts` [apps/daemon/src/connectors/catalog.ts:1-20]().
- **Composio OAuth Integration**: Secure token acquisition and session bridging are handled by `apps/daemon/src/connectors/composio.ts` [apps/daemon/src/connectors/composio.ts:1-20]() and `apps/daemon/src/connectors/service.ts` [apps/daemon/src/connectors/service.ts:1-30]().
- **Tool Safety Model**: Operations are categorized by risk level (`read`, `write`, `destructive`) and enforced by `checkConnectorAccess` [apps/daemon/src/connectors/routes.ts:5]().

Sources: [apps/daemon/src/connectors/catalog.ts:1-20](), [apps/daemon/src/connectors/composio.ts:1-20](), [apps/daemon/src/connectors/service.ts:1-30](), [apps/daemon/src/connectors/routes.ts:5]()

---

## Connectors in the UI

The `ConnectorsBrowser` component provides user-facing management for third-party integrations:
- Lists available and connected integrations, exposing counts and tool previews [apps/web/src/components/ConnectorsBrowser.tsx:39-65]().
- Manages pending OAuth workflows and cancellation handlers via session storage (`od-connectors-authorization-pending`) [apps/web/src/components/ConnectorsBrowser.tsx:37-45]().
- Broadcasts updates across components via `notifyConnectorsChanged` [apps/web/src/components/ConnectorsBrowser.tsx:30-35]().

Sources: [apps/web/src/components/ConnectorsBrowser.tsx:11-45](), [apps/web/src/components/ConnectorsBrowser.tsx:72-97]()

---

## Orbit — Daily Activity Digests

Orbit builds on top of Connectors to aggregate daily user activity across integrated platforms:
- **Run Handler**: Processes items from GitHub, Linear, Slack, and Notion [apps/daemon/src/orbit.ts:1-40]().
- **Templates**: Formats reports using domain-specific layouts like `orbit-general`, `orbit-gmail`, or `orbit-linear` [apps/web/tests/components/SettingsDialog.orbit.test.tsx:57-86]().
- **Scheduling**: Automatically executes background tasks (defaulting to 08:00 local time) configured through the `SettingsDialog` Orbit tab [apps/web/tests/components/SettingsDialog.orbit.test.tsx:38-42]().

Sources: [apps/web/src/components/MemorySection.tsx:116-125](), [apps/daemon/src/orbit.ts:1-40](), [apps/web/tests/components/SettingsDialog.orbit.test.tsx:38-42](), [apps/web/tests/components/SettingsDialog.orbit.test.tsx:57-86]()

---

## Child Pages

For deep implementation details, consult the following child pages:
- [Live Artifact Runtime](#7.1)
- [Connectors System](#7.2)
- [Orbit — Daily Activity Digests](#7.3)

---

# Page: Live Artifact Runtime

# Live Artifact Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/AGENTS.md](apps/AGENTS.md)
- [apps/daemon/src/design-systems/github-import.ts](apps/daemon/src/design-systems/github-import.ts)
- [apps/daemon/src/library-install.ts](apps/daemon/src/library-install.ts)
- [apps/daemon/src/media/prompt-templates.ts](apps/daemon/src/media/prompt-templates.ts)
- [apps/daemon/src/route-context-contract.ts](apps/daemon/src/route-context-contract.ts)
- [apps/daemon/src/routes/daemon.ts](apps/daemon/src/routes/daemon.ts)
- [apps/daemon/src/routes/open-design-public-metadata.ts](apps/daemon/src/routes/open-design-public-metadata.ts)
- [apps/daemon/src/routes/project/comments.ts](apps/daemon/src/routes/project/comments.ts)
- [apps/daemon/src/routes/static-resource.ts](apps/daemon/src/routes/static-resource.ts)
- [apps/daemon/src/runtimes/amr-model-probe.ts](apps/daemon/src/runtimes/amr-model-probe.ts)
- [apps/daemon/src/server-context.ts](apps/daemon/src/server-context.ts)
- [apps/daemon/tests/first-visible-output-mark.test.ts](apps/daemon/tests/first-visible-output-mark.test.ts)
- [apps/daemon/tests/library-install.test.ts](apps/daemon/tests/library-install.test.ts)
- [apps/daemon/tests/od-next-automatic-simple-server.test.ts](apps/daemon/tests/od-next-automatic-simple-server.test.ts)
- [apps/daemon/tests/project-preview-containment.test.ts](apps/daemon/tests/project-preview-containment.test.ts)
- [apps/daemon/tests/prompt-templates.test.ts](apps/daemon/tests/prompt-templates.test.ts)
- [apps/daemon/tests/server-bootstrap-regression.test.ts](apps/daemon/tests/server-bootstrap-regression.test.ts)
- [apps/daemon/tests/static-resource-routes.test.ts](apps/daemon/tests/static-resource-routes.test.ts)
- [apps/daemon/tests/telemetry-message-finalization.test.ts](apps/daemon/tests/telemetry-message-finalization.test.ts)
- [apps/web/src/components/DesignSystemsSection.tsx](apps/web/src/components/DesignSystemsSection.tsx)
- [apps/web/src/components/project-readonly-claim.ts](apps/web/src/components/project-readonly-claim.ts)
- [apps/web/src/providers/daemon.ts](apps/web/src/providers/daemon.ts)
- [apps/web/src/runtime/blocked-strategy-result.ts](apps/web/src/runtime/blocked-strategy-result.ts)
- [apps/web/tests/components/ProjectView.artifact-recovery-host-message.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-host-message.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-recovery-lifetime.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-lifetime.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-recovery-verdict.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-verdict.test.tsx)
- [apps/web/tests/components/ProjectView.blocked-history-hydration.test.tsx](apps/web/tests/components/ProjectView.blocked-history-hydration.test.tsx)
- [apps/web/tests/components/ProjectView.home-artifact-recovery-release-order.test.tsx](apps/web/tests/components/ProjectView.home-artifact-recovery-release-order.test.tsx)
- [apps/web/tests/components/ProjectView.terminal-artifact-late-manual-save.test.tsx](apps/web/tests/components/ProjectView.terminal-artifact-late-manual-save.test.tsx)
- [apps/web/tests/components/ProjectView.terminal-artifact-manual-receipt.test.tsx](apps/web/tests/components/ProjectView.terminal-artifact-manual-receipt.test.tsx)
- [apps/web/tests/components/project-readonly-claim.test.ts](apps/web/tests/components/project-readonly-claim.test.ts)
- [apps/web/tests/providers/sse.test.ts](apps/web/tests/providers/sse.test.ts)
- [apps/web/tests/providers/strategy-blocked-verdict.test.ts](apps/web/tests/providers/strategy-blocked-verdict.test.ts)

</details>



The **Live Artifact Runtime** subsystem in Open Design manages artifacts with dynamic, continuously refreshing content unlike static prototype artifacts. It enables artifacts to run their own embedded code to fetch fresh data, update themselves, and preserve a versioned historical refresh log.

This page covers the following daemon-side modules located in `apps/daemon/src/live-artifacts/`:

- `schema.ts`: Data schemas for live artifact and refresh log records.
- `store.ts`: Core persistence and update operations.
- `refresh-service.ts`: Implements the refresh execution and locking logic.
- `render.ts`: The rendering pipeline for live artifact preview output.
- UI: The `LiveArtifactViewer` React component and associated UI concepts.
- Supporting runtime logic for refresh locking, recovery, and synchronization.
- The `live_artifact_refresh` server-sent event emitted on refresh update.
- The `live-artifact` skill integration for agent interaction.

---

## 1. Architecture Overview

Live Artifacts are stored persistently in the daemon database and rendered in a special frontend viewer. They maintain a scheduled or manual refresh lifecycle, run agent-provided code to fetch new data, and can emit real-time events to update connected clients.

### 1.1 Data Flow and Key Components

**Title: Live Artifact Runtime Component Map**

```mermaid
graph TD
  subgraph "Frontend"
    LAV["LiveArtifactViewer"] -- "FileViewer.tsx" --> FV["FileViewer"]
  end

  subgraph "Daemon API and Runtime"
    API["live-artifact-routes.ts"] --> RS["refresh-service.ts"]
    RS --> ST["store.ts"]
    RS --> RN["render.ts"]
    SSE["server.ts"] --> LAV
  end

  subgraph "Persistence"
    ST --> DB["app.sqlite"]
  end

  LAV -->|HTTP Refresh| API
  API -->|calls| RS
  RS -->|executes code| AGENT["agents.js"]
  RS -->|persist result| ST
  ST --> SSE
  SSE -->|push update| LAV
```

The frontend component `LiveArtifactViewer` is rendered within `FileViewer.tsx` [apps/web/src/components/FileViewer.tsx:114-153]() when a live artifact entry is selected. It interacts with daemon APIs via the registry provider, using functions like `refreshLiveArtifact` [apps/web/src/components/FileViewer.tsx:114-153]() and `fetchLiveArtifact` [apps/web/src/components/FileViewer.tsx:114-153]().

The refresh service (`refresh-service.ts`) manages executing or scheduling the artifact-refreshing logic by invoking the agent runtime environment. Persistence is managed in the SQLite database `app.sqlite` [apps/daemon/tests/chat-route.test.ts:124-124]().

Sources: `[apps/web/src/components/FileViewer.tsx:114-153]`, `[apps/daemon/tests/chat-route.test.ts:124-124]()`

---

## 2. Daemon: Core Modules

### 2.1 Schema (`schema.ts`)

Defines the Zod schemas describing the persistent shape of live artifact and refresh log records.

- **LiveArtifactRecord**: Contains `id`, `projectId`, `status` (`active`/`archived`), `refreshStatus` (`idle`, `refreshing`, `failed`), `slug`, `createdByRunId`, `code`, and timestamps.
- **LiveArtifactRefreshLogEntry**: Each refresh log entry tracks a timestamped snapshot of the artifact state after a refresh, with `success` or `error` status and optional error message.

Sources: `[apps/daemon/src/live-artifacts/schema.ts]()`

### 2.2 Store (`store.ts`)

Responsible for all database interactions around live artifacts.

- **createLiveArtifact(projectId, slug, code, createdByRunId)**: Inserts a new live artifact record with provided parameters.
- **updateLiveArtifact(id, updates)**: Updates fields like code, refresh status, or status atomically.
- **appendRefreshLogEntry(artifactId, entry)**: Adds a new refresh event record to the log.
- **fetchLiveArtifactById(id)** and **fetchRefreshLog(artifactId)**: Query functions to retrieve records for UI views and internal logic.

The store enforces transactional consistency around refresh locking and status changes.

Sources: `[apps/daemon/src/live-artifacts/store.ts]()`

### 2.3 Refresh Service (`refresh-service.ts`)

Implements the refresh lifecycle operations.

- **refreshLiveArtifact(artifactId, userId)**: The main function coordinating a refresh run.
  - Checks for current exclusive lock on the artifact (prevents concurrent refreshes).
  - Sets `refreshStatus` to `refreshing` in DB.
  - Invokes the agent runtime environment with the artifact's user code to fetch fresh data.
  - On success, updates latest artifact preview data and appends a successful refresh log.
  - On error, appends failure log and marks `refreshStatus` as `failed`.
- Handles recovery from orphaned refresh states due to daemon crashes or process stops.

Sources: `[apps/daemon/src/live-artifacts/refresh-service.ts]()`

### 2.4 Render Pipeline (`render.ts`)

Responsible for producing the rendered HTML preview output of a live artifact.

- Takes the stored artifact code (HTML template with embedded data accesses).
- Combines with the latest fetched data snapshot (JSON).
- Wraps in a sandboxed iframe `srcdoc` to ensure isolation. The `buildSrcdoc` utility in `apps/web/src/runtime/srcdoc.ts` [apps/web/src/runtime/srcdoc.ts:35-109]() is used to assemble the final HTML payload, including potential redirect guards [apps/web/src/runtime/srcdoc.ts:111-134]().

Sources: `[apps/daemon/src/live-artifacts/render.ts]()`, `[apps/web/src/runtime/srcdoc.ts:35-134]()`

---

## 3. Frontend Integration: LiveArtifactViewer Component

The `LiveArtifactViewer` React component provides the primary UI surface for interacting with live artifacts. It is integrated into the `FileViewer` which handles generic file types and artifacts [apps/web/src/components/FileViewer.tsx:114-153]().

### 3.1 Tabs and Views

- **Preview**: Renders the HTML preview fetched from the daemon using the live-artifact render pipeline.
- **Code**: Displays the artifact’s code template, fetched via `fetchLiveArtifactCode` [apps/web/src/components/FileViewer.tsx:114-153]().
- **Data**: Shows the latest fetched JSON snapshot.
- **Refresh History**: Lists chronological refresh events from the refresh log, fetched via `fetchLiveArtifactRefreshes` [apps/web/src/components/FileViewer.tsx:114-153]().

### 3.2 Refresh Interaction

- Users trigger a refresh via a button which calls the API endpoint `POST /api/live-artifacts/:id/refresh`.
- The frontend component `LiveArtifactRefreshHistoryPanel` is used to display the log of these operations [apps/web/tests/components/FileViewer.test.tsx:68-70]().
- The component listens for `live_artifact_refresh` server-sent events to update the UI in real-time.

Sources: `[apps/web/src/components/FileViewer.tsx:114-153]`, `[apps/web/tests/components/FileViewer.test.tsx:68-70]()`

---

## 4. Refresh Lock and Recovery Logic

To avoid concurrent refresh runs which could conflict, the daemon implements a refresh lock mechanism stored in the persistent live artifact record.

- Before starting a refresh, the daemon checks if the artifact is not already `refreshing`.
- When a refresh begins, `refreshStatus` is set to `refreshing`.
- Stale `refreshing` states (e.g., after a crash) are detected and reset during daemon startup or subsequent refresh attempts.
- The `LiveArtifactRefreshError` [apps/web/src/components/FileViewer.tsx:114-153]() is thrown when a refresh operation fails or is blocked by an existing lock.

Sources: `[apps/web/src/components/FileViewer.tsx:114-153]()`, `[apps/daemon/src/live-artifacts/refresh-service.ts]()`

---

## 5. SSE Event: `live_artifact_refresh`

The daemon emits a server-sent event named `live_artifact_refresh` whenever a live artifact refresh completes.

- The event payload includes the updated artifact ID and new refresh status.
- The frontend `LiveArtifactViewer` listens for this event via the `EventSource` mechanism to update its preview and history tabs.
- This follows the pattern of other SSE events like `pluginEvent` [apps/daemon/src/plugins/index.ts:64-74]() which notify the frontend of asynchronous daemon state changes.

Sources: `[apps/daemon/src/plugins/index.ts:64-74]()`, `[apps/daemon/src/server.ts:1-12]()`

---

## 6. The `live-artifact` Skill

The live artifact runtime is backed by the `live-artifact` skill, which agents use to generate and update live artifacts.

- **`create` Tool**: Defines the initial artifact logic.
- **`update` Tool**: Modifies the artifact's code or parameters.
- **`refresh` Tool**: Triggers data refresh operations.

The `runLiveArtifactsToolCli` function in `cli.ts` [apps/daemon/src/cli.ts:15-15]() handles CLI-based interactions with this subsystem, allowing agents to invoke live artifact operations directly from the terminal.

Sources: `[apps/daemon/src/cli.ts:15-15]()`, `[apps/daemon/src/live-artifacts/cli.ts]()`

---

## 7. System Mapping

**Title: Natural Language to Code Entity Space for Live Artifacts**

```mermaid
graph LR
  subgraph "Natural Language Concepts"
    LA["Live Artifact"]
    REFRESH["Refresh Lifecycle"]
    HISTORY["Refresh History"]
    UI["Viewer UI"]
    SSE_NAME["SSE Event"]
  end

  subgraph "Daemon Modules"
    SCHEMA["apps/daemon/src/live-artifacts/schema.ts"]
    STORE["apps/daemon/src/live-artifacts/store.ts"]
    REFRESH_SVC["apps/daemon/src/live-artifacts/refresh-service.ts"]
    RENDER["apps/daemon/src/live-artifacts/render.ts"]
    ROUTES["apps/daemon/src/routes/live-artifact-routes.ts"]
    SERVER["apps/daemon/src/server.ts"]
  end

  subgraph "Frontend"
    VIEWER["apps/web/src/components/LiveArtifactViewer.tsx"]
    PROVIDER["apps/web/src/providers/registry.ts"]
  end

  LA -.-> SCHEMA
  LA -.-> STORE
  LA -.-> VIEWER
  REFRESH -.-> REFRESH_SVC
  REFRESH -.-> STORE
  HISTORY -.-> STORE
  HISTORY -.-> VIEWER
  SSE_NAME -.-> SERVER
  SSE_NAME -.-> VIEWER
  ROUTES -.-> REFRESH_SVC
  ROUTES -.-> RENDER
  VIEWER -.-> PROVIDER
```

Sources: `[apps/daemon/src/server.ts:1-12]()`, `[apps/web/src/components/FileViewer.tsx:114-153]()`, `[apps/daemon/src/live-artifacts/schema.ts]()`, `[apps/daemon/src/live-artifacts/store.ts]()`, `[apps/daemon/src/live-artifacts/refresh-service.ts]()`, `[apps/daemon/src/live-artifacts/render.ts]()`, `[apps/daemon/src/routes/live-artifact-routes.ts]()`, `[apps/web/src/components/LiveArtifactViewer.tsx]()`, `[apps/web/src/providers/registry.ts]()`

---

# Page: Connectors System

# Connectors System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/connectors/catalog.ts](apps/daemon/src/connectors/catalog.ts)
- [apps/daemon/src/connectors/composio.ts](apps/daemon/src/connectors/composio.ts)
- [apps/daemon/src/connectors/routes.ts](apps/daemon/src/connectors/routes.ts)
- [apps/daemon/src/connectors/service.ts](apps/daemon/src/connectors/service.ts)
- [apps/daemon/src/tools/connectors.ts](apps/daemon/src/tools/connectors.ts)
- [apps/daemon/tests/composio-config.test.ts](apps/daemon/tests/composio-config.test.ts)
- [apps/daemon/tests/connectors-routes.test.ts](apps/daemon/tests/connectors-routes.test.ts)
- [apps/daemon/tests/connectors-service.test.ts](apps/daemon/tests/connectors-service.test.ts)
- [apps/web/src/artifacts/question-form.ts](apps/web/src/artifacts/question-form.ts)
- [apps/web/src/components/ConnectorsBrowser.tsx](apps/web/src/components/ConnectorsBrowser.tsx)
- [apps/web/src/components/MemorySection.tsx](apps/web/src/components/MemorySection.tsx)
- [apps/web/src/components/QuestionForm.tsx](apps/web/src/components/QuestionForm.tsx)
- [apps/web/src/providers/registry.ts](apps/web/src/providers/registry.ts)
- [apps/web/src/styles/viewer/composio.css](apps/web/src/styles/viewer/composio.css)
- [apps/web/src/styles/viewer/library.css](apps/web/src/styles/viewer/library.css)
- [apps/web/src/styles/viewer/plugin-rail.css](apps/web/src/styles/viewer/plugin-rail.css)
- [apps/web/tests/artifacts/question-form.test.ts](apps/web/tests/artifacts/question-form.test.ts)
- [apps/web/tests/components/ChatComposer.slash-popover-layout.test.tsx](apps/web/tests/components/ChatComposer.slash-popover-layout.test.tsx)
- [apps/web/tests/components/ChatPane.question-form-send-failed.test.tsx](apps/web/tests/components/ChatPane.question-form-send-failed.test.tsx)
- [apps/web/tests/components/ConnectorsBrowser.test.tsx](apps/web/tests/components/ConnectorsBrowser.test.tsx)
- [apps/web/tests/components/EntryView.test.ts](apps/web/tests/components/EntryView.test.ts)
- [apps/web/tests/components/MemorySection.test.tsx](apps/web/tests/components/MemorySection.test.tsx)
- [apps/web/tests/components/QuestionForm.content-locale.test.tsx](apps/web/tests/components/QuestionForm.content-locale.test.tsx)
- [apps/web/tests/components/QuestionForm.host-controls-locale.test.tsx](apps/web/tests/components/QuestionForm.host-controls-locale.test.tsx)
- [apps/web/tests/components/QuestionForm.test.tsx](apps/web/tests/components/QuestionForm.test.tsx)
- [apps/web/tests/components/QuestionForm.title-access.test.tsx](apps/web/tests/components/QuestionForm.title-access.test.tsx)
- [apps/web/tests/components/assistant-message-unfinished-todos.test.tsx](apps/web/tests/components/assistant-message-unfinished-todos.test.tsx)
- [apps/web/tests/components/chat-scroll-preservation.test.tsx](apps/web/tests/components/chat-scroll-preservation.test.tsx)
- [apps/web/tests/components/conversation-timestamps.test.tsx](apps/web/tests/components/conversation-timestamps.test.tsx)
- [apps/web/tests/hooks/useBrandReadyPrompt.test.tsx](apps/web/tests/hooks/useBrandReadyPrompt.test.tsx)
- [apps/web/tests/providers/registry.test.ts](apps/web/tests/providers/registry.test.ts)
- [apps/web/tests/setup/jsdom-lexical.ts](apps/web/tests/setup/jsdom-lexical.ts)
- [apps/web/tests/styles/design-system-modal-layer.test.ts](apps/web/tests/styles/design-system-modal-layer.test.ts)
- [apps/web/tests/styles/plugin-info-pane.test.ts](apps/web/tests/styles/plugin-info-pane.test.ts)
- [apps/web/vitest.config.ts](apps/web/vitest.config.ts)
- [packages/contracts/src/api/connectors.ts](packages/contracts/src/api/connectors.ts)
- [packages/contracts/src/examples.ts](packages/contracts/src/examples.ts)

</details>



The Connectors subsystem in Open Design (OD), located in `apps/daemon/src/connectors/`, provides a robust integration layer between the OD agent ecosystem and external services via Composio. It manages connector catalogs, OAuth authentication flows, secure execution of connector tools, and governs connector lifecycles and approval policies. This system empowers Live Artifacts with live data sourced securely and efficiently from external APIs.

---

## 1. System Overview and Data Flow

The Connectors system is primarily daemon-side, offering an API surface through Express routes. It maintains a catalog of connectors and their tools, manages OAuth via Composio, executes connector tool invocations while enforcing safety policies, and tracks connector status changes.

### Logical Architecture: Natural Language Space to Code Entity Space

```mermaid
graph TD
  subgraph "Frontend UI Layer"
    UIBrowser["ConnectorsBrowser.tsx"]
    UISettings["SettingsDialog.tsx"]
    UIMemory["MemorySection.tsx"]
    UIQuestionForm["QuestionForm.tsx"]
  end

  subgraph "Daemon API & Service Layer"
    DaemonRoutes["apps/daemon/src/connectors/routes.ts"]
    ConnectorSvc["apps/daemon/src/connectors/service.ts"]
    ComposioConfig["apps/daemon/src/connectors/composio-config.ts"]
    ComposioProvider["apps/daemon/src/connectors/composio.ts"]
    ToolExecutor["apps/daemon/src/tools/connectors.ts"]
  end

  subgraph "External Integrations"
    ComposioAPI["Composio OAuth & API"]
  end

  UIBrowser -->| "fetchConnectors(), fetchConnectorStatuses()" | DaemonRoutes
  UISettings -->| "writeComposioConfig()" | DaemonRoutes
  DaemonRoutes -->| "delegates calls" | ConnectorSvc
  ConnectorSvc -->| "reads/writes credentials" | ComposioConfig
  ConnectorSvc -->| "OAuth / execution" | ComposioProvider
  ComposioProvider -->| "API requests" | ComposioAPI
  UIMemory -->| "connectConnector()" | DaemonRoutes
  UIQuestionForm -->| "connectConnector()" | DaemonRoutes
  ConnectorSvc -->| "executeConnectorTool()" | ToolExecutor
```

This design cleanly divides responsibilities:
- **Frontend**: UI components for browsing, connecting, and configuring connectors in `apps/web/src/components/ConnectorsBrowser.tsx`, `apps/web/src/components/MemorySection.tsx`, and `apps/web/src/components/QuestionForm.tsx`.
- **Daemon**: Orchestrates connector catalog management, OAuth flows, and tool executions securely in `apps/daemon/src/connectors/service.ts`.
- **External**: Composio platform providing OAuth and API proxying to SaaS tools.

Sources:
- [apps/web/src/components/ConnectorsBrowser.tsx:14-23]()
- [apps/daemon/src/connectors/routes.ts:10-11]()
- [apps/daemon/src/connectors/service.ts:10-15]()
- [apps/daemon/src/tools/connectors.ts:7-10]()
- [apps/web/src/components/MemorySection.tsx:35-38]()
- [apps/web/src/components/QuestionForm.tsx:1-181]()

---

## 2. Connector Definitions and Safety Model

### ConnectorCatalogDefinition
A connector is defined as a `ConnectorCatalogDefinition` encompassing metadata, authentication type, allowed tools, and approval policies. Each connector exposes multiple tools accessed via an internal naming convention.

### Tool Safety Model
Connector tools declare a **safety** profile governing how agents may invoke them:

| Safety Level | Description | Approval Policy | Use Case / Examples |
| :--- | :--- | :--- | :--- |
| `read` | Read-only operations fetching data | `auto` | `list_issues`, `search`, `get` |
| `write` | Modify or create operations | `confirm` | `create_issue`, `add_comment`, `update` |
| `destructive` | Destructive operations (e.g., delete) | `disabled` | `delete_repo`, `purge_*` |

- **`auto` approval**: The tool is invocable without explicit user prompt.
- **`confirm` approval**: Requires explicit user consent via the UI.
- **`disabled`**: Tools are blocked by default to avoid accidental harm.

Only tools deemed `read` and `auto` approved are eligible for automated background refreshes of Live Artifacts.

### ConnectorStatus Lifecycle
Connectors track their lifecycle via the `ConnectorStatus` enum:

| Status | Description |
| :--- | :--- |
| `available` | Connector detected but not authorized/configured |
| `connected` | OAuth completed, valid credentials present |
| `error` | Authentication failure or API errors detected |
| `disabled` | Connector explicitly disabled or blocked |

Sources:
- [apps/daemon/src/connectors/catalog.ts:7-14]()
- [apps/daemon/src/connectors/service.ts:7-13]()
- [apps/daemon/src/connectors/routes.ts:12-26]()
- [packages/contracts/src/api/connectors.ts:10-15]()

---

## 3. Composio OAuth Integration & Logo Proxying

Open Design relies on the **Composio** platform for managing OAuth flows and provider connectors.

### Implementation Details
- `composio.ts`: Contains Composio-specific connector logic and toolkit metadata decoding [apps/daemon/src/connectors/composio.ts:10-180]().
- `composio-config.ts`: Handles local persistent storage of Composio configuration [apps/daemon/src/connectors/composio-config.ts:8-9]().
- `routes.ts`: Implements HTTP endpoints for OAuth handshake redirects, token storage, and proxied brand logos [apps/daemon/src/connectors/routes.ts:28-185]().

### Catalog Caching and Logo Proxying
- The daemon implements a `composioLogoCache` bounded by `COMPOSIO_LOGO_CACHE_MAX_ENTRIES` (128 entries) with a TTL of 24 hours (`COMPOSIO_LOGO_CACHE_TTL_MS`) [apps/daemon/src/connectors/routes.ts:28-30]().
- A `COMPOSIO_LOGO_MAX_BYTES` limit of 1MB is enforced during stream ingestion to prevent memory exhaustion [apps/daemon/src/connectors/routes.ts:31]().
- Logo proxying includes a `COMPOSIO_LOGO_FETCH_TIMEOUT_MS` of 2 seconds [apps/daemon/src/connectors/routes.ts:29]().
- Hostname validation via `isLoopbackHostname` prevents Server-Side Request Forgery (SSRF) by blocking logo requests to internal or loopback addresses [apps/daemon/src/connectors/routes.ts:75-81]().

### OAuth Sequence

```mermaid
sequenceDiagram
    participant UI as "ConnectorsBrowser.tsx"
    participant Registry as "registry.ts"
    participant Daemon as "routes.ts"
    participant Service as "ConnectorService"
    participant Composio as "composio.ts"
    participant ComposioAPI as "Composio API"

    UI->>Registry: connectConnector(connectorId)
    Registry->>Daemon: POST /api/connectors/:id/connect
    Daemon->>Service: connectConnector(connectorId)
    Service->>Composio: connect(connectorId)
    Composio->>ComposioAPI: Initiate OAuth flow
    ComposioAPI-->>Composio: redirectUrl
    Composio-->>Service: { auth: redirect_required, redirectUrl }
    Service-->>Daemon: auth redirect info
    Daemon-->>Registry: auth redirect info
    Registry-->>UI: return redirect URL
    UI->>UI: window.open(redirectUrl)
    Note over UI, ComposioAPI: User completes OAuth in browser
    ComposioAPI->>Daemon: OAuth callback webhook
    UI->>Registry: fetchConnectorStatuses()
    Registry-->>UI: status: connected
```

Sources:
- [apps/daemon/src/connectors/composio.ts:10-180]()
- [apps/daemon/src/connectors/routes.ts:28-185]()
- [apps/daemon/src/connectors/service.ts:15-68]()
- [apps/web/src/components/ConnectorsBrowser.tsx:10-110]()
- [apps/web/src/providers/registry.ts:18-20]()

---

## 4. Safety Enforcement and Policies

The `ConnectorService` enforces strict safety policies before executing any tool invocation:
- Tools marked `disabled` are immediately blocked.
- Tools with `confirm` approval require explicit user approval flows in the chat or UI.
- `auto`-approved tools are callable programmatically.

### Approval and Safety Logic: Code Entity Mapping

```mermaid
graph TD
  ToolInvoke["Tool_Invocation"] --> CheckSafety["ConnectorService.checkSafety()"]
  CheckSafety --> Classify["classifyConnectorToolSafety()"]
  Classify --> SafetyProfile["Safety_Profile"]
  
  subgraph "Safety Enforcement Actions"
    SafetyProfile -->| "sideEffect: read" | AutoApproval["Approval: auto"]
    SafetyProfile -->| "sideEffect: write" | ConfirmApproval["Approval: confirm"]
    SafetyProfile -->| "sideEffect: destructive" | DisabledApproval["Approval: disabled"]
  end

  AutoApproval --> ExecuteTool["executeConnectorTool()"]
  ConfirmApproval --> PromptUser["UI_Prompt_User"]
  DisabledApproval --> DenyExecution["Deny_Execution"]
```

Sources:
- [apps/daemon/src/connectors/service.ts:7-13, 78-100]()
- [apps/daemon/src/tools/connectors.ts:7-10]()
- [apps/daemon/src/connectors/catalog.ts:7-14]()

---

## 5. Frontend UI Integration & ConnectorsBrowser

### ConnectorsBrowser.tsx
- Main React component for the connector catalog.
- Manages authorization polling via `CONNECTOR_AUTH_PENDING_POLL_MS` (2000ms) [apps/web/src/components/ConnectorsBrowser.tsx:38]().
- Uses `sessionStorage` key `od-connectors-authorization-pending` to track in-flight authorization states [apps/web/src/components/ConnectorsBrowser.tsx:37]().
- Broadcasts `CONNECTORS_CHANGED_EVENT` to notify other components of state changes across the application [apps/web/src/components/ConnectorsBrowser.tsx:30]().
- Validates trusted origins for connector callbacks using `isTrustedConnectorCallbackOrigin` [apps/web/src/components/ConnectorsBrowser.tsx:25]().
- Provides UI fallback skeletons (`.field-status-badge-skeleton`) defined in `apps/web/src/styles/viewer/composio.css` during asynchronous key resolution [apps/web/src/styles/viewer/composio.css:11-32]().

### MemorySection.tsx
- Integrates connectors into the Memory system for applications like Notion, Figma, and GitHub [apps/web/src/components/MemorySection.tsx:121-128]().
- Uses `MEMORY_CONNECTOR_PENDING_AUTH_STORAGE_KEY` to track memory-specific authentication attempts [apps/web/src/components/MemorySection.tsx:143]().
- Listens for `CONNECTORS_CHANGED_EVENT` to refresh the memory import and connector linkage UI [apps/web/src/components/MemorySection.tsx:39]().

### QuestionForm.tsx
- The `QuestionFormView` component can initiate connector connections, particularly for visual style cards that might be backed by connectors.
- It uses `connectConnector` from the registry to handle the OAuth flow when a user selects a connector-backed option [apps/web/src/components/QuestionForm.tsx:120-138]().

Sources:
- [apps/web/src/components/ConnectorsBrowser.tsx:7-186]()
- [apps/web/src/styles/viewer/composio.css:11-78]()
- [apps/web/src/components/MemorySection.tsx:116-137]()
- [apps/web/tests/components/MemorySection.test.tsx:8]()
- [apps/web/src/components/QuestionForm.tsx:120-138]()
- [apps/web/tests/components/QuestionForm.test.tsx:1-232]()

---

## 6. Connection Testing & Diagnostics

The system provides connection testing utilities to ensure that API keys, base URLs, and local daemon settings are configured correctly before live execution.

### Provider and Agent Testing
- `testProviderConnection`: Validates backend endpoints by sending minimal probe requests [apps/daemon/src/connectionTest.ts:3-4]().
- `testAgentConnection`: Verifies local agent CLI availability and streaming performance [apps/daemon/src/connectionTest.ts:5-8]().
- `validateBaseUrlResolved`: A DNS-aware validator that resolves hostnames to prevent SSRF by checking target IPs against restricted blocklists [apps/daemon/src/connectionTest.ts:104-120]().

### Security Model (DNS & SSRF)
The system prevents DNS-rebinding attacks by pinning connections to IP addresses resolved during validation [packages/contracts/src/api/connectionTest.ts:12-18](). It blocks private IP ranges (RFC 1918) and loopback interfaces for external asset requests, while safely allowing loopback targets for local development and companion tools [packages/contracts/src/api/connectionTest.ts:59-72, 100-106]().

Sources:
- [apps/daemon/src/connectionTest.ts:1-137]()
- [packages/contracts/src/api/connectionTest.ts:1-116]()
- [apps/daemon/tests/connection-test.test.ts:31-33]()

---

# Page: Orbit — Daily Activity Digests

# Orbit — Daily Activity Digests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/app-config.ts](apps/daemon/src/app-config.ts)
- [apps/daemon/src/browser/browser-open.ts](apps/daemon/src/browser/browser-open.ts)
- [apps/daemon/src/browser/browser-use-diagnostics.ts](apps/daemon/src/browser/browser-use-diagnostics.ts)
- [apps/daemon/src/browser/index.ts](apps/daemon/src/browser/index.ts)
- [apps/daemon/src/connectionTest.ts](apps/daemon/src/connectionTest.ts)
- [apps/daemon/src/critique/spawn-inputs.ts](apps/daemon/src/critique/spawn-inputs.ts)
- [apps/daemon/src/cwd-aliases.ts](apps/daemon/src/cwd-aliases.ts)
- [apps/daemon/src/daemon-startup.ts](apps/daemon/src/daemon-startup.ts)
- [apps/daemon/src/orbit-agent-summary.ts](apps/daemon/src/orbit-agent-summary.ts)
- [apps/daemon/src/orbit.ts](apps/daemon/src/orbit.ts)
- [apps/daemon/src/skills.ts](apps/daemon/src/skills.ts)
- [apps/daemon/tests/app-config.test.ts](apps/daemon/tests/app-config.test.ts)
- [apps/daemon/tests/browser-open.test.ts](apps/daemon/tests/browser-open.test.ts)
- [apps/daemon/tests/browser-use-diagnostics.test.ts](apps/daemon/tests/browser-use-diagnostics.test.ts)
- [apps/daemon/tests/connection-test.test.ts](apps/daemon/tests/connection-test.test.ts)
- [apps/daemon/tests/critique-spawn-inputs.test.ts](apps/daemon/tests/critique-spawn-inputs.test.ts)
- [apps/daemon/tests/cwd-aliases.test.ts](apps/daemon/tests/cwd-aliases.test.ts)
- [apps/daemon/tests/daemon-startup.test.ts](apps/daemon/tests/daemon-startup.test.ts)
- [apps/daemon/tests/orbit-agent-summary.test.ts](apps/daemon/tests/orbit-agent-summary.test.ts)
- [apps/daemon/tests/orbit.test.ts](apps/daemon/tests/orbit.test.ts)
- [apps/daemon/tests/skills.test.ts](apps/daemon/tests/skills.test.ts)
- [apps/web/src/components/SettingsDialog.tsx](apps/web/src/components/SettingsDialog.tsx)
- [apps/web/src/state/config.ts](apps/web/src/state/config.ts)
- [apps/web/src/styles/workspace/artifacts.css](apps/web/src/styles/workspace/artifacts.css)
- [apps/web/src/types.ts](apps/web/src/types.ts)
- [apps/web/tests/components/SettingsDialog.execution.test.tsx](apps/web/tests/components/SettingsDialog.execution.test.tsx)
- [apps/web/tests/components/SettingsDialog.orbit.test.tsx](apps/web/tests/components/SettingsDialog.orbit.test.tsx)
- [apps/web/tests/components/SettingsDialog.test.ts](apps/web/tests/components/SettingsDialog.test.ts)
- [apps/web/tests/state/config.test.ts](apps/web/tests/state/config.test.ts)
- [docs/critique-theater.md](docs/critique-theater.md)
- [packages/contracts/src/api/app-config.ts](packages/contracts/src/api/app-config.ts)
- [packages/contracts/src/api/connectionTest.ts](packages/contracts/src/api/connectionTest.ts)
- [packages/contracts/tests/connection-test.test.ts](packages/contracts/tests/connection-test.test.ts)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



The Orbit subsystem in Open Design is dedicated to generating a scheduled, automated daily activity digest. It aggregates recent user activity from various third-party connectors such as GitHub, Gmail, Linear, and Notion, rendering this data into a concise personal briefing delivered as a **Live Artifact**.

Orbit is focused on producing a single daily digest, typically scheduled at 08:00 local time, using curated Orbit templates implemented as specialized skills. As such, Orbit differs from the more general **Routines** subsystem (`routines.ts`, `RoutinesSection`) which handles multiple user-defined scheduled runs with wider configuration possibilities.

Sources: `[apps/daemon/src/orbit.ts:1-20]`, `[apps/web/src/state/config.ts:67-75]`

---

## Architecture and Data Flow

Orbit runs as a background service in the daemon process (`apps/daemon/src/orbit.ts`). It invokes the selected Orbit template skill as an agent-driven run, passing specially composed system and user prompts, which instruct the agent to gather data from connected tools (via the connectors subsystem) and render the daily digest as a Live Artifact.

While the **Routines** subsystem supports flexible, multiple schedules and project contexts, Orbit is a specialized **singleton** scheduler oriented around a single daily run time (default `08:00`). This makes Orbit simpler and more opinionated, ensuring a consistent daily summary.

### Key Interfaces

| Interface | Description | Code Pointer |
| :--- | :--- | :--- |
| `OrbitActivitySummary` | Schema representing the persisted summary of an Orbit run, including timing, trigger, connector results, and artifact references. | `[apps/daemon/src/orbit.ts:21-36]` |
| `OrbitRunHandler` | Interface for the function that handles running an Orbit generation cycle: takes a prompt and returns a handle to the agent run result. | `[apps/daemon/src/orbit.ts:61-68]` |
| `OrbitTemplateSelection` | Represents a chosen Orbit template skill, including ID, directory, prompt example, and design system requirements. | `[apps/daemon/src/orbit.ts:52-59]` |
| `OrbitConfigPrefs` | Persistence schema for user settings (`enabled` status, run time, template ID, and workspace scope). | `[apps/daemon/src/app-config.ts:94-102]`, `[packages/contracts/src/api/app-config.ts:18-29]` |
| `OrbitStatusResponse` | The API contract for returning the current Orbit configuration and history to the frontend. | `[apps/web/src/types.ts:53-54]`, `[packages/contracts/src/api/app-config.ts:98-100]` |

---

### Orbit Run Execution Flow

```mermaid
sequenceDiagram
    participant OrbitService as "OrbitService [apps/daemon/src/orbit.ts]"
    participant ConnectorsSys as "ConnectorsSystem [apps/daemon/src/connectors/]"
    participant PromptBuilder as "PromptComposition [apps/daemon/src/prompts/]"
    participant AgentAdapter as "AgentRuntime [apps/daemon/src/agents.ts]"
    participant StorageStore as "ActivitySummaryStore [.od/activity-summary.json]"

    OrbitService->>OrbitService: "CheckScheduleTimer (default 08:00)"
    OrbitService->>ConnectorsSys: "ListConnectedTools()"
    ConnectorsSys-->>OrbitService: "ToolsList (GitHub, Gmail, Linear, Notion)"
    OrbitService->>PromptBuilder: "buildOrbitSystemPrompt(templateSkillId)"
    PromptBuilder-->>OrbitService: "SystemPrompt + TemplateBody"
    OrbitService->>AgentAdapter: "OrbitRunHandler(triggeredPrompt)"
    AgentAdapter->>ConnectorsSys: "FetchActivityData()"
    ConnectorsSys-->>AgentAdapter: "ConnectorJSON"
    AgentAdapter->>AgentAdapter: "RenderLiveArtifactHtml()"
    AgentAdapter-->>OrbitService: "OrbitAgentRunResult (artifactId)"
    OrbitService->>StorageStore: "WriteOrbitActivitySummary()"
```

This sequence highlights how Orbit gathers data, instructs the agent, and persists a structured summary along with the generated artifact.

Sources: `[apps/daemon/src/orbit.ts:21-68]`, `[apps/daemon/src/agents.ts:27-42]`

---

## Orbit Templates and Prompt Composition

Orbit templates are authored as specialized Skills, providing both the visual design and prompt instructions for the digest. These templates are **authoritative**—they opt out of injection of the usual workspace Design System to preserve consistent editorial styling.

| Template ID | Description | Notes |
| :--- | :--- | :--- |
| `orbit-general` | Default multi-connector digest | Bento dashboard style, adaptive layout. Default in `DEFAULT_ORBIT`. |
| `orbit-gmail` | Gmail-focused | Prioritizes email summaries and threads. |
| `orbit-linear` | Linear issue tracking | Detailed issue and cycle progress. |
| `orbit-notion` | Notion document and DB changes | Tracks docs/database updates. |
| `orbit-github` | GitHub activity digest | Pull requests, issues, and commits. |

Each template ships with a `SKILL.md` and assets folder describing the layout and instructions.

Sources: `[apps/web/src/state/config.ts:67-75]`, `[apps/daemon/src/orbit.ts:52-59]`

### Prompt Composition Strategy

Orbit uses a two-part prompt composition strategy for the agent:

1.  **User Prompt:** A concise, human-readable instruction to "Create today's Orbit daily digest as a Live Artifact," specifying the 24-hour time range of activity and the selected template. This prompt is localized based on the app language (`en`, `zh-CN`, `zh-TW`).
2.  **System Prompt:** This includes the full body of the selected template skill (from its staged skill directory), which provides authoritative instructions on how to generate the digest. The system prompt ensures inclusion of curated connector selection commands and guides orchestrated behavior, explicitly disabling workspace design system injection to preserve template styling.

Sources: `[apps/daemon/src/orbit.ts:70-151]`, `[apps/daemon/src/app-config.ts:94-102]`

---

## Implementation Details

### Configuration and Persistence

The core logic for Orbit configuration is shared between the daemon and frontend:

-   **Default Configuration:** Defined in the web state via `DEFAULT_ORBIT`, setting the standard `08:00` time and the `orbit-general` template. `[apps/web/src/state/config.ts:67-75]`
-   **App Config Storage:** The daemon persists these settings in `app-config.json` via the `AppConfigPrefs` and `OrbitConfigPrefs` interfaces. `[apps/daemon/src/app-config.ts:94-102]`, `[packages/contracts/src/api/app-config.ts:18-29]`
-   **Normalization and Validation:** The daemon validates stored orbit settings, falling back to `08:00` if the stored time is out of range or malformed. `[apps/daemon/tests/app-config.test.ts:144-162]`

### Skill Staging

To run a template skill in the daemon, Orbit stages a **per-project copy** of the skill directory under `.od-skills/<skill-alias>/`, using `skillCwdAliasSegment()` to generate a safe folder name. This isolates skill assets from the main repository.

Sources: `[apps/daemon/src/cwd-aliases.ts:17-17]`, `[apps/daemon/src/skills.ts:1-25]`

---

## UI Integration: SettingsDialog Orbit Tab

Users interact with Orbit configuration primarily via the **SettingsDialog** component's Orbit tab in the frontend (`apps/web/src/components/SettingsDialog.tsx`).

### Features:

-   **Connector Gate:** Orbit requires at least one connector authenticated before enabling the digest run. The UI displays an eligibility gate when no connectors are connected. `[apps/web/src/components/SettingsDialog.tsx:175-181]`
-   **Manual Trigger:** A "Run it now" button lets users start a manual Orbit digest run outside the normal daily schedule. This is managed via `persistConfigAndRunOrbit` and `configForManualOrbitRun`. `[apps/web/tests/components/SettingsDialog.test.ts:9-25]`
-   **Schedule Time Picker:** Users can enable/disable the daily digest and select the preferred time (`HH:mm`). `[apps/daemon/src/app-config.ts:94-96]`
-   **Template Selection:** Users can select from available Orbit templates (`orbit-general`, `orbit-gmail`, `orbit-linear`, `orbit-notion`, `orbit-github`). `[apps/web/src/state/config.ts:67-75]`
-   **Artifact Preview Link:** Generates scoped artifact navigation links via `orbitLiveArtifactHref()` to view generated briefings in the workspace viewer. `[apps/web/tests/components/SettingsDialog.test.ts:81-106]`

Sources: `[apps/web/src/components/SettingsDialog.tsx:1-193]`, `[apps/web/tests/components/SettingsDialog.test.ts:1-106]`

---

# Summary Diagrams

### Mapping Natural Language Space to Code Entity Space: Orbit Subsystem

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Config[""Orbit Daily Digest Settings""]
        NL_Templates[""Pre-packaged Briefing Templates""]
        NL_Run[""Scheduled / Manual Run Trigger""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_Config[""OrbitConfigPrefs (apps/daemon/src/app-config.ts)""]
        CE_Service[""OrbitService (apps/daemon/src/orbit.ts)""]
        CE_Templates[""OrbitTemplateSelection (apps/daemon/src/orbit.ts)""]
        CE_Handler[""OrbitRunHandler (apps/daemon/src/orbit.ts)""]
        CE_UI[""SettingsDialog Orbit Tab (apps/web/src/components/SettingsDialog.tsx)""]
    end

    NL_Config --> CE_UI
    CE_UI --> CE_Config
    CE_Config --> CE_Service
    NL_Templates --> CE_Templates
    CE_Templates --> CE_Service
    NL_Run --> CE_Handler
    CE_Service --> CE_Handler
```

Sources: `[apps/daemon/src/orbit.ts:21-68]`, `[apps/web/src/components/SettingsDialog.tsx:1-193]`, `[apps/daemon/src/app-config.ts:94-102]`

---

### Orbit Execution Architecture and State Flow

```mermaid
graph TD
    subgraph UIClient["Client Frontend"]
        SettingsTab[""SettingsDialog (SettingsDialog.tsx)""]
        ConfigState[""DEFAULT_ORBIT (state/config.ts)""]
    end

    subgraph DaemonBackend["Daemon Backend"]
        OrbitLoop[""OrbitService (orbit.ts)""]
        AppPrefs[""readAppConfig / writeAppConfig (app-config.ts)""]
        SkillStaging[""skillCwdAliasSegment (cwd-aliases.ts)""]
        ArtifactStore[""LiveArtifactRuntime (live-artifacts/)""]
    end

    SettingsTab -->|pushes config| AppPrefs
    AppPrefs -->|reads schedule| OrbitLoop
    OrbitLoop -->|stages skill| SkillStaging
    OrbitLoop -->|executes agent run| ArtifactStore
    ConfigState -->|initializes| SettingsTab
```

Sources: `[apps/daemon/src/orbit.ts:1-151]`, `[apps/web/src/state/config.ts:67-75]`, `[apps/daemon/src/app-config.ts:94-102]`

---

# Page: Critique Theater (Design Jury)

# Critique Theater (Design Jury)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/browser/browser-open.ts](apps/daemon/src/browser/browser-open.ts)
- [apps/daemon/src/browser/browser-use-diagnostics.ts](apps/daemon/src/browser/browser-use-diagnostics.ts)
- [apps/daemon/src/browser/index.ts](apps/daemon/src/browser/index.ts)
- [apps/daemon/src/critique/spawn-inputs.ts](apps/daemon/src/critique/spawn-inputs.ts)
- [apps/daemon/src/cwd-aliases.ts](apps/daemon/src/cwd-aliases.ts)
- [apps/daemon/src/daemon-startup.ts](apps/daemon/src/daemon-startup.ts)
- [apps/daemon/src/orbit-agent-summary.ts](apps/daemon/src/orbit-agent-summary.ts)
- [apps/daemon/src/orbit.ts](apps/daemon/src/orbit.ts)
- [apps/daemon/src/prompts/deck-framework.ts](apps/daemon/src/prompts/deck-framework.ts)
- [apps/daemon/src/prompts/discovery.ts](apps/daemon/src/prompts/discovery.ts)
- [apps/daemon/src/prompts/media-contract.ts](apps/daemon/src/prompts/media-contract.ts)
- [apps/daemon/src/prompts/system.ts](apps/daemon/src/prompts/system.ts)
- [apps/daemon/src/skills.ts](apps/daemon/src/skills.ts)
- [apps/daemon/tests/browser-open.test.ts](apps/daemon/tests/browser-open.test.ts)
- [apps/daemon/tests/browser-use-diagnostics.test.ts](apps/daemon/tests/browser-use-diagnostics.test.ts)
- [apps/daemon/tests/critique-spawn-inputs.test.ts](apps/daemon/tests/critique-spawn-inputs.test.ts)
- [apps/daemon/tests/cwd-aliases.test.ts](apps/daemon/tests/cwd-aliases.test.ts)
- [apps/daemon/tests/daemon-startup.test.ts](apps/daemon/tests/daemon-startup.test.ts)
- [apps/daemon/tests/orbit-agent-summary.test.ts](apps/daemon/tests/orbit-agent-summary.test.ts)
- [apps/daemon/tests/orbit.test.ts](apps/daemon/tests/orbit.test.ts)
- [apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap](apps/daemon/tests/prompts/__snapshots__/system-prompt-matrix.test.ts.snap)
- [apps/daemon/tests/prompts/api-mode-override.test.ts](apps/daemon/tests/prompts/api-mode-override.test.ts)
- [apps/daemon/tests/prompts/discovery-form.test.ts](apps/daemon/tests/prompts/discovery-form.test.ts)
- [apps/daemon/tests/prompts/discovery-localization-drift.test.ts](apps/daemon/tests/prompts/discovery-localization-drift.test.ts)
- [apps/daemon/tests/prompts/discovery-todo-cap.test.ts](apps/daemon/tests/prompts/discovery-todo-cap.test.ts)
- [apps/daemon/tests/prompts/system.test.ts](apps/daemon/tests/prompts/system.test.ts)
- [apps/daemon/tests/skills.test.ts](apps/daemon/tests/skills.test.ts)
- [apps/daemon/tests/system-prompt-template.test.ts](apps/daemon/tests/system-prompt-template.test.ts)
- [apps/web/tests/components/SettingsDialog.orbit.test.tsx](apps/web/tests/components/SettingsDialog.orbit.test.tsx)
- [docs/critique-theater.md](docs/critique-theater.md)
- [mocks/scripts/contract-check.sh](mocks/scripts/contract-check.sh)
- [packages/contracts/src/index.ts](packages/contracts/src/index.ts)
- [packages/contracts/src/prompts/deck-framework.ts](packages/contracts/src/prompts/deck-framework.ts)
- [packages/contracts/src/prompts/discovery.ts](packages/contracts/src/prompts/discovery.ts)
- [packages/contracts/src/prompts/media-contract.ts](packages/contracts/src/prompts/media-contract.ts)
- [packages/contracts/src/prompts/system.ts](packages/contracts/src/prompts/system.ts)
- [packages/contracts/tests/system-prompt-api-mode.test.ts](packages/contracts/tests/system-prompt-api-mode.test.ts)
- [packages/contracts/tests/system-prompt.test.ts](packages/contracts/tests/system-prompt.test.ts)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>



The **Critique Theater** subsystem (referred to in the user interface as **Design Jury**) provides automated quality assurance for generated artifacts within Open Design. It converts standard single-pass generation into a multi-round deliberation cycle involving five specialized AI panelists who evaluate, score, and critique artifacts against established design and accessibility criteria before shipment [apps/daemon/src/prompts/system.ts:47-47]().

As a parent page, this document provides a high-level architectural overview. For granular specifications, see [Critique Theater Protocol](#8.1); for daemon-side internals and React components, see [Critique Theater Daemon Implementation](#8.2).

---

## 1. Overview and Core Concept

Design Jury evaluates generated design artifacts by orchestrating a structured feedback loop between the agent and five independent critique roles. Each panelist assigns a score across specific dimensions, aggregating into a composite score evaluated against a threshold gate (default `8.0` out of `10`) [packages/contracts/src/critique.ts:10-10]().

If the score falls below the threshold, the system initiates a refinement round, passing the structured feedback back to the Designer role. This loop continues until the artifact clears the threshold or reaches the maximum round limit.

Sources: [apps/daemon/src/prompts/system.ts:47-47](), [packages/contracts/src/critique.ts:10-10]()

---

## 2. The Five-Panelist Model

The jury consists of five distinct roles defined within the evaluation pipeline, each focusing on a specific quality metric:

| Role | Evaluation Focus | Composite Weight |
| :--- | :--- | :--- |
| **Designer** | Layout, spatial hierarchy, aesthetic composition | 0.0 (qualitative lens) |
| **Critic** | Brief compliance, visual balance, contrast | 0.4 |
| **Brand** | Token compliance, color discipline | 0.2 |
| **Accessibility (A11y)** | WCAG contrast, alt text, focus semantics | 0.2 |
| **Copy** | Tone, clarity, error messaging, terseness | 0.2 |

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

## 3. Score Threshold Gate and Round Loop

The orchestrator manages the iterative critique lifecycle:
- **Composite Scoring:** Panelist scores are weighted and combined into a single score.
- **Gate Enforcement:** If `composite >= threshold`, the artifact is marked ready to ship. Otherwise, feedback is injected into a subsequent generation turn.
- **Fallback Policy:** If the maximum round limit is reached without clearing the threshold, fallback handling applies based on project configuration.

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

## 4. Pipeline Integration & Event Flow

Critique Theater integrates directly into the daemon execution runtime, streaming events through Server-Sent Events (SSE) to the frontend React components.

### Diagram: Critique Data Flow (Natural Language to Code Entities)
This diagram bridges the natural language concept of critique parsing to the concrete code entities handling the stream.

```mermaid
graph TD
  NL_Agent[""Agent CLI Stream Output""] -->|Emits XML Blocks| Parser[""apps/daemon/src/critique/parser.ts (XML Extractor)""]
  Parser -->|Parsed Events| Orchestrator[""apps/daemon/src/critique/orchestrator.ts (Lifecycle Manager)""]
  Orchestrator -->|Persistence| DB[""db.ts (critique_runs table)""]
  Orchestrator -->|Broadcast| Bus[""SSE Bus (Server-Sent Events)""]
  Bus --> UI[""Theater/CritiqueTheaterMount.tsx (React View)""]

  subgraph "Natural Language Space"
    NL_Agent
  end

  subgraph "Code Entity Space"
    Parser
    Orchestrator
    DB
    Bus
    UI
  end
```

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

## 5. Policy Configuration & Gating

The critique subsystem can be configured per skill using frontmatter metadata or overridden at the project level [apps/daemon/src/prompts/system.ts:47-47]().

### Diagram: Policy Resolution (Natural Language to Code Entities)
This diagram maps frontmatter policy declarations to runtime prompt injection handlers.

```mermaid
graph LR
  Frontmatter[""SKILL.md (od.critique.policy)""] -->|Parsed by| SkillParser[""apps/daemon/src/skills.ts (listSkills)""]
  SkillParser -->|Resolves Policy| PromptSystem[""apps/daemon/src/prompts/system.ts (composeSystemPrompt)""]
  PromptSystem -->|Injects Context| AgentCLI[""Agent CLI (e.g., Claude, Codex)""]

  subgraph "Natural Language Space"
    Frontmatter
  end

  subgraph "Code Entity Space"
    SkillParser
    PromptSystem
    AgentCLI
  end
```

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

## 6. Conformance and Reliability

To maintain agent reliability, the subsystem includes conformance checks and degraded adapter tracking [apps/daemon/src/prompts/system.ts:47-47](). Flaky adapters are intercepted by the registry to prevent breaking the review loop.

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

## 7. Sub-Pages for Details

For comprehensive technical documentation, refer to the child pages:
- **[Critique Theater Protocol](#8.1)** — Detailed specification for block formats, scoring formulas, and SSE event schemas.
- **[Critique Theater Daemon Implementation](#8.2)** — In-depth breakdown of daemon modules (`apps/daemon/src/critique/`) and UI components (`Theater/`).

Sources: [apps/daemon/src/prompts/system.ts:47-47]()

---

# Page: Critique Theater Protocol

# Critique Theater Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/browser/browser-open.ts](apps/daemon/src/browser/browser-open.ts)
- [apps/daemon/src/browser/browser-use-diagnostics.ts](apps/daemon/src/browser/browser-use-diagnostics.ts)
- [apps/daemon/src/browser/index.ts](apps/daemon/src/browser/index.ts)
- [apps/daemon/src/critique/spawn-inputs.ts](apps/daemon/src/critique/spawn-inputs.ts)
- [apps/daemon/src/cwd-aliases.ts](apps/daemon/src/cwd-aliases.ts)
- [apps/daemon/src/daemon-startup.ts](apps/daemon/src/daemon-startup.ts)
- [apps/daemon/src/orbit-agent-summary.ts](apps/daemon/src/orbit-agent-summary.ts)
- [apps/daemon/src/orbit.ts](apps/daemon/src/orbit.ts)
- [apps/daemon/src/skills.ts](apps/daemon/src/skills.ts)
- [apps/daemon/src/strategies/od-next/automatic-simple-production.ts](apps/daemon/src/strategies/od-next/automatic-simple-production.ts)
- [apps/daemon/src/strategies/od-next/coordinator.ts](apps/daemon/src/strategies/od-next/coordinator.ts)
- [apps/daemon/tests/browser-open.test.ts](apps/daemon/tests/browser-open.test.ts)
- [apps/daemon/tests/browser-use-diagnostics.test.ts](apps/daemon/tests/browser-use-diagnostics.test.ts)
- [apps/daemon/tests/critique-spawn-inputs.test.ts](apps/daemon/tests/critique-spawn-inputs.test.ts)
- [apps/daemon/tests/cwd-aliases.test.ts](apps/daemon/tests/cwd-aliases.test.ts)
- [apps/daemon/tests/daemon-startup.test.ts](apps/daemon/tests/daemon-startup.test.ts)
- [apps/daemon/tests/orbit-agent-summary.test.ts](apps/daemon/tests/orbit-agent-summary.test.ts)
- [apps/daemon/tests/orbit.test.ts](apps/daemon/tests/orbit.test.ts)
- [apps/daemon/tests/skills.test.ts](apps/daemon/tests/skills.test.ts)
- [apps/daemon/tests/strategies/od-next/coordinator.test.ts](apps/daemon/tests/strategies/od-next/coordinator.test.ts)
- [apps/web/src/runtime/strategy-question-continuation.ts](apps/web/src/runtime/strategy-question-continuation.ts)
- [apps/web/tests/components/ProjectView.question-task-live-fold.test.tsx](apps/web/tests/components/ProjectView.question-task-live-fold.test.tsx)
- [apps/web/tests/components/ProjectView.question-task-reattach-fold.test.tsx](apps/web/tests/components/ProjectView.question-task-reattach-fold.test.tsx)
- [apps/web/tests/components/SettingsDialog.orbit.test.tsx](apps/web/tests/components/SettingsDialog.orbit.test.tsx)
- [apps/web/tests/runtime/strategy-question-continuation.test.ts](apps/web/tests/runtime/strategy-question-continuation.test.ts)
- [docs/critique-theater.md](docs/critique-theater.md)
- [packages/contracts/src/plugins/strategy-v2.ts](packages/contracts/src/plugins/strategy-v2.ts)
- [packages/contracts/src/prompts/od-next-strategy.ts](packages/contracts/src/prompts/od-next-strategy.ts)
- [packages/contracts/tests/od-next-prompt-recipe.test.ts](packages/contracts/tests/od-next-prompt-recipe.test.ts)
- [packages/contracts/tests/od-next-strategy-v2.test.ts](packages/contracts/tests/od-next-strategy-v2.test.ts)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>





The **Critique Theater** (user-facing brand: **Design Jury**) is an integrated design review mechanism embedded in the Open Design generation pipeline. It enhances the artifact generation process by organizing a multi-round, multi-panelist review inside a single agent CLI session, enforcing higher quality with self-correcting cycles until a composite quality threshold is met or a maximum round count is hit.

---

## Purpose and Scope

Critique Theater transforms single-pass generation into a disciplined design jury process with five specialized panelists: Designer, Critic, Brand, A11y (Accessibility), and Copy. The panel emits structured XML blocks (`ROUND_START`, `ROUND_END`, `SHIP`) to communicate scores and verdicts during the generation lifecycle in a continuous session over a CLI stdout stream. The daemon parses these stream events into typed domain events, composes a composite score using weighted panelist scores, and either triggers another round of critique or ships the artifact when the threshold is reached.

Sources: [apps/daemon/src/daemon-startup.ts:1-149](), [apps/daemon/src/skills.ts:14-15]()

---

## Core Protocol Specification

### The Five Panelists

The protocol defines five distinct panelists by role, each independently scoring the artifact on specific dimensions. These roles are defined in the persistence layer and orchestrated via the `critique/` subsystem.

| Role | Scoring Responsibility | Weight (v1) |
| :--- | :--- | :--- |
| **Designer** | Layout, composition, hierarchy; focus on aesthetics and balance | 0.0 |
| **Critic** | Compliance with the brief; contrast, weight, readability | 0.4 |
| **Brand** | Token compliance, voice, and brand consistency in colors and messaging | 0.2 |
| **Accessibility (A11y)** | WCAG conformance, focus rings, semantic structure, alt text | 0.2 |
| **Copy** | Voice, tone, terseness, error message quality | 0.2 |

> Note: The Designer role is currently weighted zero in the composite score because its dimensions are subjective aesthetics. It remains so that Designer qualitative notes appear in the transcript.

Sources: [apps/daemon/src/critique/spawn-inputs.ts:1-10](), [apps/daemon/tests/critique-spawn-inputs.test.ts:1-10]()

### XML Block Format (`ROUND_START`, `ROUND_END`, `SHIP`)

The agent emits the Critique Theater protocol payload inside an expressive XML streaming format over stdout. The daemon asynchronously parses this stream as a sequence of domain events.

- `<ROUND_START version="1" runId="..." round="N" maxRounds="3" threshold="8" scale="10">`
  Marks the beginning of a specific evaluation round within a critique session.
- `<PANELIST role="..." ...> ... </PANELIST>`
  Contains one panelist's detailed evaluation, including `<DIM>` elements for each scored dimension and optional `<MUST_FIX>` notes.
- `<ROUND_END decision="ship|continue" composite="..." mustFix="..." reason="...">`
  Closes a round, reporting the final computed composite score and the run decision.
- `<SHIP status="shipped|below_threshold|timed_out|interrupted|degraded" composite="..." round="..." artifactRef="...">`
  Terminal event signaling final artifact shipment or abort status.

Sources: [packages/contracts/src/prompts/od-next-strategy.ts:1-159](), [packages/contracts/tests/od-next-prompt-recipe.test.ts:1-153]()

### Composite Score Formula and Threshold

The composite score for each round is computed as a weighted sum of the individual panelist's scores. The logic is defined in the daemon scoreboard and governed by the `CritiqueConfig` contract:

```
composite = designer × 0.0
          + critic   × 0.4
          + brand    × 0.2
          + a11y     × 0.2
          + copy     × 0.2
```

The computed composite score must meet or exceed the active `threshold` (8.0 by default on a 10-point scale) to pass the round and permit shipment.

Sources: [apps/daemon/src/critique/spawn-inputs.ts:1-10](), [apps/daemon/tests/critique-spawn-inputs.test.ts:1-10]()

---

## Implementation Details

### Auto-converging Round Loop

The orchestrator manages an auto-converging loop where the agent is instructed to self-check and summarize progress across iterative passes.

1. **Turn 1**: Emit `<question-form>` for discovery. This is handled by the `prepareStrategyIntake` function [apps/daemon/src/strategies/od-next/coordinator.ts:187-198]() and the `resolveQuestionFormStrategyTaskExecutionId` in the frontend [apps/web/src/runtime/strategy-question-continuation.ts:18-28]().
2. **Turn 2**: Branch on extraction or proceed to `TodoWrite`. This is part of the `od-next-plan-build-v2` recipe [packages/contracts/src/prompts/od-next-strategy.ts:32-48]().
3. **Turn 3+**: The Critique Theater loop begins once an initial artifact snapshot is ready for review. The `finalizeStrategyPlanningTurn` [apps/daemon/tests/strategies/od-next/coordinator.test.ts:89-111]() and `beginAutomaticSimpleProduction` [apps/daemon/tests/strategies/od-next/coordinator.test.ts:113-125]() functions manage the transition to production and subsequent rounds.

Sources: [apps/daemon/src/strategies/od-next/coordinator.ts:187-198](), [apps/web/src/runtime/strategy-question-continuation.ts:18-28](), [packages/contracts/src/prompts/od-next-strategy.ts:32-48](), [apps/daemon/tests/strategies/od-next/coordinator.test.ts:89-111](), [apps/daemon/tests/strategies/od-next/coordinator.test.ts:113-125]()

### Persistence, Transcript & Conformance API

Critique runs, panelist scores, and structured transcript events are persisted in the SQLite database. The `StrategyTaskExecutionRecord` [apps/daemon/src/strategies/od-next/automatic-simple-production.ts:58-58]() stores the task's state, including its outcome and run mappings. The `strategyBlockedMessageFields` [apps/web/src/runtime/strategy-question-continuation.ts:44-53]() and `strategySettledMessageFields` [apps/web/src/runtime/strategy-question-continuation.ts:69-78]() functions in the frontend are responsible for deriving message fields from the `StrategyTaskProjectionV2` [apps/daemon/src/strategies/od-next/automatic-simple-production.ts:3-4]() for display.

Sources: [apps/daemon/src/strategies/od-next/automatic-simple-production.ts:58-58](), [apps/web/src/runtime/strategy-question-continuation.ts:44-53](), [apps/web/src/runtime/strategy-question-continuation.ts:69-78](), [apps/daemon/src/strategies/od-next/automatic-simple-production.ts:3-4]()

---

## Rollout & Observability

### Rollout Ratchet

Critique Theater implementation includes a rollout ratchet that handles environment-specific timeouts, quiet periods, and fallback strategies.
- **Artifact Quiet Period**: Once an artifact is registered, the watchdog switches to a shorter timeout (default 1 minute) to capture quiet convergence.
- **Inactivity Watchdog**: Prevents stalled runs by monitoring live stdout activity.
The `SkillCritiquePolicy` [apps/daemon/src/skills.ts:104-104]() in the `SkillInfo` interface allows for per-skill overrides of the critique policy, enabling fine-grained control over when the critique pipeline is wired for a generation.

Sources: [apps/daemon/src/skills.ts:104-104]()

### SSE Event Schema

The daemon pushes real-time telemetry and state changes to the frontend via Server-Sent Events (SSE):

| Event Type | Data Payload Description |
| :--- | :--- |
| `critique.panel_event` | Individual dimension score or must-fix note from an active panelist. |
| `critique.round_end` | Reports the computed `composite` score and round `decision` (`ship`/`continue`). |
| `critique.ship` | Final artifact reference and summary telemetry for the run. |
| `critique.interrupted` | Signals abnormal session termination due to watchdog timeout or manual abort. |

The `strategyTaskParkedOnSucceededRun` function [apps/web/src/runtime/strategy-question-continuation.ts:111-121]() helps determine if a run has left its logical task parked on the user, which can be relevant for SSE event handling.

Sources: [apps/web/src/runtime/strategy-question-continuation.ts:111-121]()

---

## Diagrams

### Critique Theater Data Flow

```mermaid
graph TD
    STDOUT["stdout"] --> PARSER["OdNextMachineProtocolStream"]
    PARSER --> COORDINATOR["apps/daemon/src/strategies/od-next/coordinator.ts"]
    COORDINATOR --> TASK_STORE["apps/daemon/src/strategies/task-store.ts"]
    TASK_STORE --> DB["SQLite Database"]
    COORDINATOR --> SSE_BUS["SSE Event Bus"]
    SSE_BUS --> UI["Critique Theater UI (apps/web)"]
    
    subgraph NaturalLanguageSpace
        STDOUT
    end
    
    subgraph CodeEntitySpace
        PARSER
        COORDINATOR
        TASK_STORE
        DB
        SSE_BUS
        UI
    end
```
Sources: [apps/daemon/src/strategies/od-next/protocol.js:1-1](), [apps/daemon/src/strategies/od-next/coordinator.ts:1-1283](), [apps/daemon/src/strategies/task-store.ts:1-1](), [apps/daemon/src/db.ts:1-1](), [apps/web/src/runtime/strategy-question-continuation.ts:1-121]()

### Protocol State Machine

```mermaid
stateDiagram-v2
    [*] --> RequestStage : "User Input"
    RequestStage --> IntakePreflight : "runIntakePreflight()"
    IntakePreflight --> ClarificationRequired : "od_next_clarification_form_missing"
    ClarificationRequired --> RequestStage : "User Answers Clarification"
    IntakePreflight --> FullPlanRoute : "decideStrategyRequestRoute()"
    FullPlanRoute --> PlanReady : "finalizeStrategyPlanningTurn()"
    PlanReady --> ProductionStage : "beginAutomaticSimpleProduction()"
    ProductionStage --> CritiqueRound : "Artifact Generated"
    
    state CritiqueRound {
        [*] --> PanelScoring
        PanelScoring --> RoundEnd
        RoundEnd --> PanelScoring : "composite < threshold"
        RoundEnd --> Ship : "composite >= threshold"
    }
    
    Ship --> Completed : "completeAutomaticSimpleProduction()"
    Completed --> [*]
    
    RequestStage --> Blocked : "od_next_agent_declared_block"
    ClarificationRequired --> Blocked : "od_next_clarification_form_unrenderable"
    FullPlanRoute --> Blocked : "od_next_protocol_plan_contract_missing"
    ProductionStage --> Blocked : "od_next_physical_run_not_succeeded"
    CritiqueRound --> Blocked : "timed_out | interrupted"
    
    Blocked --> [*]
```
Sources: [apps/daemon/src/strategies/od-next/coordinator.ts:187-198](), [apps/daemon/src/strategies/od-next/resolver.ts:1-1](), [apps/daemon/src/strategies/od-next/coordinator.ts:27-33](), [apps/daemon/tests/strategies/od-next/coordinator.test.ts:89-111](), [apps/daemon/tests/strategies/od-next/coordinator.test.ts:113-125](), [apps/daemon/src/strategies/od-next/automatic-simple-production.ts:119-164](), [packages/contracts/src/plugins/strategy-v2.ts:23-23]()

---

# Page: Critique Theater Daemon Implementation

# Critique Theater Daemon Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/db.ts](apps/daemon/src/db.ts)
- [apps/daemon/src/routes/runs.ts](apps/daemon/src/routes/runs.ts)
- [apps/daemon/src/run-failure-classification.ts](apps/daemon/src/run-failure-classification.ts)
- [apps/daemon/src/runtimes/chat-run-messages.ts](apps/daemon/src/runtimes/chat-run-messages.ts)
- [apps/daemon/src/runtimes/chat-run-records.ts](apps/daemon/src/runtimes/chat-run-records.ts)
- [apps/daemon/src/runtimes/claude-stream.ts](apps/daemon/src/runtimes/claude-stream.ts)
- [apps/daemon/src/runtimes/run-terminal-reconciliation.ts](apps/daemon/src/runtimes/run-terminal-reconciliation.ts)
- [apps/daemon/src/runtimes/runs.ts](apps/daemon/src/runtimes/runs.ts)
- [apps/daemon/src/server.ts](apps/daemon/src/server.ts)
- [apps/daemon/src/services/run-analytics-lifecycle.ts](apps/daemon/src/services/run-analytics-lifecycle.ts)
- [apps/daemon/tests/codex-model-capability-preflight.test.ts](apps/daemon/tests/codex-model-capability-preflight.test.ts)
- [apps/daemon/tests/codex-session-resume.test.ts](apps/daemon/tests/codex-session-resume.test.ts)
- [apps/daemon/tests/first-visible-output-mark.test.ts](apps/daemon/tests/first-visible-output-mark.test.ts)
- [apps/daemon/tests/headless-runs.test.ts](apps/daemon/tests/headless-runs.test.ts)
- [apps/daemon/tests/od-next-automatic-simple-server.test.ts](apps/daemon/tests/od-next-automatic-simple-server.test.ts)
- [apps/daemon/tests/opencode-session-resume.test.ts](apps/daemon/tests/opencode-session-resume.test.ts)
- [apps/daemon/tests/run-failure-classification.test.ts](apps/daemon/tests/run-failure-classification.test.ts)
- [apps/daemon/tests/run-resume-on-failure.test.ts](apps/daemon/tests/run-resume-on-failure.test.ts)
- [apps/daemon/tests/run-retry-runtime.test.ts](apps/daemon/tests/run-retry-runtime.test.ts)
- [apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts](apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts)
- [apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts](apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts)
- [apps/daemon/tests/runtimes/runs.test.ts](apps/daemon/tests/runtimes/runs.test.ts)
- [apps/daemon/tests/services/run-analytics-lifecycle.test.ts](apps/daemon/tests/services/run-analytics-lifecycle.test.ts)
- [apps/web/src/providers/daemon.ts](apps/web/src/providers/daemon.ts)
- [apps/web/src/runtime/blocked-strategy-result.ts](apps/web/src/runtime/blocked-strategy-result.ts)
- [apps/web/tests/components/ProjectView.artifact-recovery-host-message.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-host-message.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-recovery-lifetime.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-lifetime.test.tsx)
- [apps/web/tests/components/ProjectView.artifact-recovery-verdict.test.tsx](apps/web/tests/components/ProjectView.artifact-recovery-verdict.test.tsx)
- [apps/web/tests/components/ProjectView.blocked-history-hydration.test.tsx](apps/web/tests/components/ProjectView.blocked-history-hydration.test.tsx)
- [apps/web/tests/components/ProjectView.home-artifact-recovery-release-order.test.tsx](apps/web/tests/components/ProjectView.home-artifact-recovery-release-order.test.tsx)
- [apps/web/tests/components/ProjectView.terminal-artifact-late-manual-save.test.tsx](apps/web/tests/components/ProjectView.terminal-artifact-late-manual-save.test.tsx)
- [apps/web/tests/components/ProjectView.terminal-artifact-manual-receipt.test.tsx](apps/web/tests/components/ProjectView.terminal-artifact-manual-receipt.test.tsx)
- [apps/web/tests/providers/sse.test.ts](apps/web/tests/providers/sse.test.ts)
- [apps/web/tests/providers/strategy-blocked-verdict.test.ts](apps/web/tests/providers/strategy-blocked-verdict.test.ts)
- [packages/contracts/src/analytics/events/result-events.ts](packages/contracts/src/analytics/events/result-events.ts)
- [packages/contracts/src/analytics/events/shared-enums.ts](packages/contracts/src/analytics/events/shared-enums.ts)
- [packages/contracts/src/api/chat.ts](packages/contracts/src/api/chat.ts)
- [packages/contracts/src/sse/chat.ts](packages/contracts/src/sse/chat.ts)
- [packages/contracts/tests/analytics-run-finished-contract.test.ts](packages/contracts/tests/analytics-run-finished-contract.test.ts)
- [packages/contracts/tests/mcp-run-contract.test.ts](packages/contracts/tests/mcp-run-contract.test.ts)

</details>





The Critique Theater (internally known as **Design Jury**) is a multi-agent feedback loop implemented in the Open Design daemon under `apps/daemon/src/critique/` and surfaced through React components in `apps/web/src/components/Theater/`. It orchestrates a panel of five virtual experts—Designer, Critic, Brand, A11y, and Copy—to iteratively refine design artifacts until they meet a specific quality threshold.

---

## 1. Lifecycle & Orchestration (`orchestrator.ts`)

The `CritiqueOrchestrator` controls the full lifecycle of a critique run. It initializes the run, processes the stream of XML blocks from the agent adapter, manages timeouts, handles interrupts, updates persistence, and streams live updates to connected frontends through Server-Sent Events (SSE).

### Key Responsibilities
- **Concurrency Control**: Limits concurrent critique sessions via `maxConcurrentRuns` [apps/daemon/src/server.ts:113-118]().
- **Timeouts**: Tracks per-round (`perRoundTimeoutMs`) and total run timeouts (`totalTimeoutMs`) to abort stalled runs [apps/daemon/src/runtimes/runs.ts:155-156]().
- **Abort Handling**: Integrates with an `AbortController` registry keyed by `runId` [apps/daemon/src/runtimes/runs.ts:155-156]().
- **SSE Streaming**: Emits granular `PanelEvent`s via the `CritiqueSseBus` interface.
- **Skill Policy Enforcement**: Activates or disables the Critique Theater per the skill's `critiquePolicy` frontmatter.

### Data Flow: From Adapter Output to Critique Updates

Title: Critique Theater Data Flow Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AdapterOutput["AgentAdapterRawStream"] -->|RawText| Parser["parser_ts_parseCritiqueStream"]
    end

    subgraph "CodeEntitySpace"
        Parser -->|PanelEventStream| Orchestrator["CritiqueOrchestrator_orchestrator_ts"]
        Orchestrator -->|emitPanelEvent| SseBus["CritiqueSseBus_sse_bus_ts"]
        Orchestrator -->|writeTranscript| Transcript["transcript_ts_writeTranscript"]
        Orchestrator -->|upsertRun| Persistence["persistence_ts_upsertCritiqueRun"]
        Orchestrator -->|computeComposite| Scoreboard["scoreboard_ts_computeCompositeScore"]
    end

    Scoreboard -->|RoundDecision| Orchestrator
    Persistence -->|critique_runs table| SQLite["db_ts_sqlite"]
```

Sources: [apps/daemon/src/server.ts:113-118](), [apps/daemon/src/runtimes/runs.ts:155-156](), [apps/daemon/src/db.ts:45-45]()

---

## 2. Stream Parsing (`parser.ts`)

The stream parser consumes raw textual output from agent adapters and extracts discrete XML blocks representing critique rounds, panelists, dimension scores, and final artifact shipments.

### Implementation Details
- **Incremental Parsing**: Uses a drain buffer algorithm handling XML tags split across chunks.
- **Safety Limits**: Enforces maximum block byte limits (e.g., 256KB) against malformed adapter output.
- **Envelope Requirement**: Requires a `<CRITIQUE_RUN>` XML envelope as the session opening.
- **Artifact Handling**: Large artifact blocks (`<SHIP>`) invoke out-of-band callbacks to transfer bulky payloads without flooding SSE channels.

### Recognized XML Tags and Corresponding Events

| Tag | Description | Code Symbol / Effect |
| :--- | :--- | :--- |
| `<CRITIQUE_RUN>` | Session kickoff | Produces `run_started` event |
| `<ROUND>` | Marks a critique iteration | Updates `currentRound` state |
| `<PANELIST>` | Container for expert feedback | Emits `panelist_open` / `panelist_close` |
| `<DIM>` | Dimension-specific quality score | Emits `panelist_dim` with score |
| `<SHIP>` | Final artifact approval | Emits `ship` event with artifact bytes |

Sources: [apps/daemon/src/server.ts:28-35]()

---

## 3. Scoreboard & Round Decisions (`scoreboard.ts`)

The `Scoreboard` module computes composite scores, tracks must-fix items, and dictates run continuation or termination.

### Composite Score Calculation
The system computes a weighted average of individual panelist scores for each round. Panelist roles carry configurable weights (e.g., Designer as subject, with Critic, Brand, A11y, and Copy carrying active scoring weights).

### Decision Logic on Round End
1. **Ship**: Composite score $\ge$ threshold AND zero "must-fix" items remaining.
2. **Continue**: Threshold not met or must-fix items remain, provided `maxRounds` is not reached.
3. **Halt**: `maxRounds` reached without meeting shipping criteria.

Sources: [packages/contracts/src/api/chat.ts:153-176](), [apps/daemon/src/routes/runs.ts:107-108]()

---

## 4. Persistence & Transcripts (`persistence.ts` & `transcript.ts`)

Critique data is stored relationally and as JSONL transcripts to support recovery, audit trails, and UI replay.

### SQLite Schema (`critique_runs`)
Managed via `db.ts` through migration routines [apps/daemon/src/db.ts:45-45]().
- **Columns**: `id` (UUID), `project_id`, `status` (`running`, `shipped`, `interrupted`, `failed`), `score`, `rounds_json` (summary array), and `transcript_path`.

### JSONL Transcripts
The transcript manager (`transcript.ts`) writes every `PanelEvent` as an append-only line in a `.jsonl` file.

Title: Persistence Class Diagram
```mermaid
classDiagram
    class CritiqueRunRow {
        +String id
        +String projectId
        +String status
        +JSON rounds_json
        +String transcript_path
    }
    class PanelEvent {
        +String type
        +String runId
        +Number round
        +Number composite
    }
    CritiqueRunRow ..> PanelEvent : "Serialized in transcript.jsonl"
```

Sources: [apps/daemon/src/db.ts:45-45](), [packages/contracts/src/api/chat.ts:37-41]()

---

## 5. Conformance & Degradation (`conformance.ts`)

The daemon enforces correctness guarantees and handles erroneous adapter output with a conformance harness.

### Conformance API
- **Classification**:
    - **Degraded**: Malformed XML, oversize blocks, or incomplete panels.
    - **Failed**: No `<SHIP>` event produced by end of stream or unexpected runtime exceptions.
- **Degraded Registry**: Adapters marked as degraded are stored in `adapter-degraded.ts` with a TTL (e.g., 24 hours), preventing premature reuse until resolved.

Sources: [apps/daemon/src/routes/runs.ts:100-102](), [apps/daemon/src/routes/runs.ts:105-106]()

---

## 6. Frontend Theater Components (`apps/web/src/components/Theater/`)

The UI components visualize daemon critique state through SSE subscriptions.

| Component | Responsibility |
| :--- | :--- |
| `CritiqueTheaterMount` | Root mount point; manages SSE subscription to `CritiqueSseBus`. |
| `PanelistLane` | Displays feedback and dimension scores for a specific role (e.g., A11y). |
| `ScoreTicker` | Visualizes composite score progress across rounds. |
| `TheaterStage` | Main display area for active critique iteration. |
| `TheaterTranscript` | Scrollable log of all panel events for auditing. |

Title: Concept to Code Mapping Bridge
```mermaid
graph LR
    subgraph "NaturalLanguageConcept"
        Expert["ExpertPanelist"]
        Score["QualityScore"]
        Iter["IterationRound"]
    end

    subgraph "CodeEntitySpace"
        P["PanelistLane_tsx"]
        S["scoreboard_ts"]
        O["orchestrator_ts"]
        DB["critique_runs_table"]
    end

    Expert --> P
    Score --> S
    Iter --> O
    O --> DB
```

Sources: [apps/web/src/providers/daemon.ts:12-13](), [packages/contracts/src/analytics/events/result-events.ts:19-19](), [packages/contracts/src/analytics/events/shared-enums.ts:161-162]()

---

# Page: Media Generation Pipeline

# Media Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/byok-tools.ts](apps/daemon/src/byok-tools.ts)
- [apps/daemon/src/codex-config-normalize.ts](apps/daemon/src/codex-config-normalize.ts)
- [apps/daemon/src/media/index.ts](apps/daemon/src/media/index.ts)
- [apps/daemon/src/media/models.ts](apps/daemon/src/media/models.ts)
- [apps/daemon/src/routes/chat.ts](apps/daemon/src/routes/chat.ts)
- [apps/daemon/src/routes/media.ts](apps/daemon/src/routes/media.ts)
- [apps/daemon/src/runtimes/auth.ts](apps/daemon/src/runtimes/auth.ts)
- [apps/daemon/tests/aihubmix-asset-ssrf.test.ts](apps/daemon/tests/aihubmix-asset-ssrf.test.ts)
- [apps/daemon/tests/artifacts/create.test.ts](apps/daemon/tests/artifacts/create.test.ts)
- [apps/daemon/tests/asset-ssrf-loopback.test.ts](apps/daemon/tests/asset-ssrf-loopback.test.ts)
- [apps/daemon/tests/byok-tools.test.ts](apps/daemon/tests/byok-tools.test.ts)
- [apps/daemon/tests/codex-config-normalize.test.ts](apps/daemon/tests/codex-config-normalize.test.ts)
- [apps/daemon/tests/codex-provider-env-key.test.ts](apps/daemon/tests/codex-provider-env-key.test.ts)
- [apps/daemon/tests/delete-cancels-active-runs.test.ts](apps/daemon/tests/delete-cancels-active-runs.test.ts)
- [apps/daemon/tests/media-failure-reaches-run-terminal.test.ts](apps/daemon/tests/media-failure-reaches-run-terminal.test.ts)
- [apps/daemon/tests/media-minimax-image.test.ts](apps/daemon/tests/media-minimax-image.test.ts)
- [apps/daemon/tests/media/openai-compatible-providers.test.ts](apps/daemon/tests/media/openai-compatible-providers.test.ts)
- [apps/daemon/tests/media/openrouter.test.ts](apps/daemon/tests/media/openrouter.test.ts)
- [apps/daemon/tests/media/senseaudio-image.test.ts](apps/daemon/tests/media/senseaudio-image.test.ts)
- [apps/daemon/tests/media/senseaudio.test.ts](apps/daemon/tests/media/senseaudio.test.ts)
- [apps/daemon/tests/media/tasks-routes.test.ts](apps/daemon/tests/media/tasks-routes.test.ts)
- [apps/daemon/tests/media/vela-workspace-routes.test.ts](apps/daemon/tests/media/vela-workspace-routes.test.ts)
- [apps/daemon/tests/media/vela.test.ts](apps/daemon/tests/media/vela.test.ts)
- [apps/daemon/tests/proxy-routes.test.ts](apps/daemon/tests/proxy-routes.test.ts)
- [apps/daemon/tests/runtimes/auth-probe-4456.test.ts](apps/daemon/tests/runtimes/auth-probe-4456.test.ts)
- [docs/wsl-setup.md](docs/wsl-setup.md)
- [packages/contracts/src/api/media.ts](packages/contracts/src/api/media.ts)
- [packages/contracts/tests/media-contracts.test.ts](packages/contracts/tests/media-contracts.test.ts)

</details>



The **Media Generation Pipeline** is a specialized subsystem in Open Design (OD) that enables the creation of high-quality image, video, and audio assets directly within the design workflow. Because the primary agent loop cannot produce binary media data, OD delegates media generation tasks to external providers via the `od media generate` CLI command and a unified daemon-side dispatcher [apps/daemon/src/media/index.ts:1-9](). This design allows agents to generate assets such as realistic posters, avatars, short videos, and speech clips that are saved as physical files within the project workspace, available immediately for use in artifact compositions.

### System Architecture

The pipeline bridges the "Natural Language Space" of user or agent prompts into the "Code Entity Space" of internal code handling and external API calls, culminating in media file persistence.

#### Entity Relationship Diagram: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserPrompt["User Text Prompt (agent prompt)"]
        Gallery["Prompt Templates Gallery (prompt-templates/)"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        MediaCLI["cli.ts: runMedia() (od media generate)"]
        MediaDispatcher["apps/daemon/src/media/index.ts: generateMedia()"]
        ProviderRegistry["apps/daemon/src/media/models.ts: findMediaModel()"]
        MediaConfig["apps/daemon/src/media/config.ts: resolveProviderConfig()"]
        MediaRoutes["apps/daemon/src/routes/media.ts"]
        BYOKTools["apps/daemon/src/byok-tools.ts"]
    end

    subgraph "ExternalProviders" ["External Media Providers"]
        OpenAI["OpenAI (gpt-image-2, dall-e-3)"]
        Volcengine["Volcengine Ark (Seedance 2.0, Seedream)"]
        xAI["xAI Grok Imagine"]
        HyperFrames["HyperFrames (HTML-to-MP4)"]
        MiniMax["MiniMax (image/tts)"]
        OpenRouter["OpenRouter Gateway"]
        Leonardo["Leonardo.ai"]
        CustomImage["Custom Image API"]
        AIHubMix["AIHubMix (Image, Video, Speech)"]
        SenseAudio["SenseAudio (Image, Speech, Video)"]
    end

    UserPrompt --> MediaCLI
    Gallery --> MediaCLI
    MediaCLI --> MediaDispatcher
    MediaDispatcher --> ProviderRegistry
    MediaDispatcher --> MediaConfig
    MediaDispatcher --> MediaRoutes
    MediaDispatcher --> BYOKTools
    ProviderRegistry --> OpenAI
    ProviderRegistry --> Volcengine
    ProviderRegistry --> xAI
    ProviderRegistry --> HyperFrames
    ProviderRegistry --> MiniMax
    ProviderRegistry --> OpenRouter
    ProviderRegistry --> Leonardo
    ProviderRegistry --> CustomImage
    ProviderRegistry --> AIHubMix
    ProviderRegistry --> SenseAudio
```

Sources: [apps/daemon/src/media/index.ts:1-16](), [apps/daemon/src/media/models.ts](), [apps/daemon/src/routes/media.ts](), [apps/daemon/src/byok-tools.ts]()

### Core Components Overview

The pipeline's main logic and infrastructure live across the daemon and web layers:

- **Unified Dispatcher (`apps/daemon/src/media/index.ts`)**: Serves as the central routing point for media generation commands. It receives execution requests, determines the targeted provider, invokes the proper API calls, and writes the generated binary content into the project workspace [apps/daemon/src/media/index.ts:1-9]().
- **Model and Provider Registry (`apps/daemon/src/media/models.ts`)**: Maintains the canonical list of supported media providers and models (OpenAI, Volcengine, xAI, HyperFrames, MiniMax, ElevenLabs, Leonardo, OpenRouter, AIHubMix, SenseAudio, and custom endpoints) [apps/daemon/src/media/models.ts:73-100]().
- **Credential Manager**: Handles API keys and base URLs stored in project and global configuration files (`media-config.json`) [apps/daemon/tests/media/openai-compatible-providers.test.ts:91-96]().
- **BYOK Tools (`apps/daemon/src/byok-tools.ts`)**: Provides tool definitions and executors for Bring-Your-Own-Key (BYOK) chat sessions, allowing models to call image, video, and speech generation functions directly [apps/daemon/src/byok-tools.ts:1-14](). This includes specific tools for SenseAudio and AIHubMix providers [apps/daemon/src/byok-tools.ts:7-8]().
- **Media Routes (`apps/daemon/src/routes/media.ts`)**: Exposes API endpoints for media-related operations, including proxying requests to external providers and managing media tasks [apps/daemon/src/routes/media.ts:1-171]().

For detailed information on supported models, provider capabilities, credential management, and stub fallbacks, see [Media Providers & Models](#9.1).

### Media Generation Workflow

The pipeline operates under a strict contract where an agent or user invokes the CLI specifying the surface (`image`, `video`, `audio`), model, prompt, and output path. The daemon resolves credentials, calls the external API, and writes the result to disk [apps/daemon/src/media/index.ts:1-9](). The daemon also handles proxying requests to various providers, including OpenAI-compatible ones, Anthropic, Azure, Google, Ollama, and SenseAudio [apps/daemon/tests/proxy-routes.test.ts:74-146]().

#### Generation Interaction Flow Diagram

```mermaid
sequenceDiagram
    participant Agent as "Agent Loop"
    participant CLI as "CLI (od media generate)"
    participant DaemonRoutes as "Daemon API Routes (e.g., /api/media/generate)"
    participant Dispatcher as "Media Dispatcher (generateMedia)"
    participant ProviderConfig as "Media Config (resolveProviderConfig)"
    participant ProviderRegistry as "Media Models (findMediaModel)"
    participant ExternalProvider as "External Media Provider API"
    participant Disk as "Filesystem (Project Workspace)"

    Agent->>CLI: shell invoke od media generate with flags
    CLI->>DaemonRoutes: POST /api/media/generate
    DaemonRoutes->>Dispatcher: call generateMedia()
    Dispatcher->>ProviderConfig: resolveProviderConfig()
    Dispatcher->>ProviderRegistry: findMediaModel()
    Dispatcher->>ExternalProvider: send generation request (prompt, model, params)
    ExternalProvider-->>Dispatcher: binary media bytes
    Dispatcher->>Disk: write bytes to output file (e.g. custom.png)
    Dispatcher-->>DaemonRoutes: return RenderResult (bytes + note)
    DaemonRoutes-->>CLI: return success with output path
    CLI-->>Agent: return success with output path
```

Sources: [apps/daemon/src/media/index.ts:1-16](), [apps/daemon/tests/media/openai-compatible-providers.test.ts:129-144](), [apps/daemon/src/routes/media.ts:1-171](), [apps/daemon/src/media/config.ts:1-10]()

### Key Features and Extensions

- **Model Aliasing**: Users can map catalog IDs to custom wire-names via `OD_MEDIA_MODEL_ALIASES` or configuration files, allowing the targeting of private or experimental endpoints [apps/daemon/tests/media/openai-compatible-providers.test.ts:71-75]().
- **Stub Provider & Fallback**: Gated by `OD_MEDIA_ALLOW_STUBS=1`, fallback mechanisms can produce deterministic placeholders for testing when API keys are not configured [apps/daemon/tests/media/openai-compatible-providers.test.ts:76-80]().
- **Prompt Templates Integration**: Curated prompt templates from the gallery feed initial parameters and model assignments into project creation and media composition flows [apps/web/src/components/NewProjectPanel.tsx:67-73]().
- **Media Task Reconciliation**: The daemon can reconcile media tasks to renamed project files by matching file size and modification time, ensuring that generated assets remain linked even after user-initiated file operations [apps/daemon/src/routes/media.ts:66-85](), [apps/daemon/tests/media/tasks-routes.test.ts:107-150]().
- **Codex Config Normalization**: The daemon includes logic to normalize `~/.codex/config.toml` files to prevent crashes due to invalid `service_tier` values or malformed `[features.*]` tables, ensuring compatibility with the Codex CLI [apps/daemon/src/codex-config-normalize.ts:1-35](), [apps/daemon/tests/codex-config-normalize.test.ts:1-31](). This also includes extracting the `env_key` for custom Codex providers to aid in authentication probes [apps/daemon/src/codex-config-normalize.ts:90-141]().
- **Authentication Guidance**: The system provides specific guidance for authentication failures for various agents like Cursor, DeepSeek, Antigravity, Reasonix, and Claude, helping users resolve credential issues [apps/daemon/src/runtimes/auth.ts:21-89]().

For details on prompt template schemas, the import pipeline, and the curated gallery UI, see [Prompt Templates Gallery](#9.2).

---

## Child Pages

### [Media Providers & Models](#9.1)
Detailed documentation on `apps/daemon/src/media/` and `apps/web/src/media/models.ts`. Covers the unified dispatcher, provider registry (OpenAI, Volcengine/Seedream, xAI, HyperFrames, MiniMax, ElevenLabs, Leonardo, OpenRouter-compatible), credentials, stub fallback, model aliases, and SSRF-safe asset fetch.

### [Prompt Templates Gallery](#9.2)
Documentation for `prompt-templates/` and `assets/prompt-templates/`. Covers the JSON schema for image/video templates, import pipeline, daemon prompt-template routes, `PromptTemplatesTab` UI, preview modals, and the curated gallery.

---

Sources:
- [apps/daemon/src/media/index.ts]()
- [apps/daemon/src/media/models.ts]()
- [apps/daemon/tests/media/openai-compatible-providers.test.ts]()
- [apps/web/src/components/NewProjectPanel.tsx]()
- [apps/daemon/src/routes/media.ts]()
- [apps/daemon/src/byok-tools.ts]()
- [apps/daemon/tests/proxy-routes.test.ts]()
- [apps/daemon/tests/media/tasks-routes.test.ts]()
- [apps/daemon/src/codex-config-normalize.ts]()
- [apps/daemon/tests/codex-config-normalize.test.ts]()
- [apps/daemon/src/runtimes/auth.ts]()

---

# Page: Media Providers & Models

# Media Providers & Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/byok-tools.ts](apps/daemon/src/byok-tools.ts)
- [apps/daemon/src/codex-config-normalize.ts](apps/daemon/src/codex-config-normalize.ts)
- [apps/daemon/src/media/index.ts](apps/daemon/src/media/index.ts)
- [apps/daemon/src/media/models.ts](apps/daemon/src/media/models.ts)
- [apps/daemon/src/routes/chat.ts](apps/daemon/src/routes/chat.ts)
- [apps/daemon/src/routes/media.ts](apps/daemon/src/routes/media.ts)
- [apps/daemon/src/runtimes/auth.ts](apps/daemon/src/runtimes/auth.ts)
- [apps/daemon/tests/aihubmix-asset-ssrf.test.ts](apps/daemon/tests/aihubmix-asset-ssrf.test.ts)
- [apps/daemon/tests/artifacts/create.test.ts](apps/daemon/tests/artifacts/create.test.ts)
- [apps/daemon/tests/asset-ssrf-loopback.test.ts](apps/daemon/tests/asset-ssrf-loopback.test.ts)
- [apps/daemon/tests/byok-tools.test.ts](apps/daemon/tests/byok-tools.test.ts)
- [apps/daemon/tests/codex-config-normalize.test.ts](apps/daemon/tests/codex-config-normalize.test.ts)
- [apps/daemon/tests/codex-provider-env-key.test.ts](apps/daemon/tests/codex-provider-env-key.test.ts)
- [apps/daemon/tests/delete-cancels-active-runs.test.ts](apps/daemon/tests/delete-cancels-active-runs.test.ts)
- [apps/daemon/tests/media-failure-reaches-run-terminal.test.ts](apps/daemon/tests/media-failure-reaches-run-terminal.test.ts)
- [apps/daemon/tests/media-minimax-image.test.ts](apps/daemon/tests/media-minimax-image.test.ts)
- [apps/daemon/tests/media/models.test.ts](apps/daemon/tests/media/models.test.ts)
- [apps/daemon/tests/media/openai-compatible-providers.test.ts](apps/daemon/tests/media/openai-compatible-providers.test.ts)
- [apps/daemon/tests/media/openrouter.test.ts](apps/daemon/tests/media/openrouter.test.ts)
- [apps/daemon/tests/media/senseaudio-image.test.ts](apps/daemon/tests/media/senseaudio-image.test.ts)
- [apps/daemon/tests/media/senseaudio.test.ts](apps/daemon/tests/media/senseaudio.test.ts)
- [apps/daemon/tests/media/tasks-routes.test.ts](apps/daemon/tests/media/tasks-routes.test.ts)
- [apps/daemon/tests/media/vela-workspace-routes.test.ts](apps/daemon/tests/media/vela-workspace-routes.test.ts)
- [apps/daemon/tests/media/vela.test.ts](apps/daemon/tests/media/vela.test.ts)
- [apps/daemon/tests/proxy-routes.test.ts](apps/daemon/tests/proxy-routes.test.ts)
- [apps/daemon/tests/runtimes/auth-probe-4456.test.ts](apps/daemon/tests/runtimes/auth-probe-4456.test.ts)
- [apps/web/src/App.tsx](apps/web/src/App.tsx)
- [apps/web/src/components/EntryView.tsx](apps/web/src/components/EntryView.tsx)
- [apps/web/src/components/NewProjectPanel.tsx](apps/web/src/components/NewProjectPanel.tsx)
- [apps/web/src/components/ProjectCreationPendingView.module.css](apps/web/src/components/ProjectCreationPendingView.module.css)
- [apps/web/src/media/models.ts](apps/web/src/media/models.ts)
- [apps/web/src/runtime/amr-auth-retry-continuation.ts](apps/web/src/runtime/amr-auth-retry-continuation.ts)
- [apps/web/src/state/projects.ts](apps/web/src/state/projects.ts)
- [apps/web/tests/components/App.project-create-race.test.tsx](apps/web/tests/components/App.project-create-race.test.tsx)
- [apps/web/tests/components/NewProjectPanel.media.test.tsx](apps/web/tests/components/NewProjectPanel.media.test.tsx)
- [apps/web/tests/components/NewProjectPanel.test.tsx](apps/web/tests/components/NewProjectPanel.test.tsx)
- [apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx](apps/web/tests/components/ProjectView.amr-retry-authority.test.tsx)
- [apps/web/tests/runtime/amr-auth-retry-continuation.test.ts](apps/web/tests/runtime/amr-auth-retry-continuation.test.ts)
- [apps/web/tests/state/projects.test.ts](apps/web/tests/state/projects.test.ts)
- [docs/wsl-setup.md](docs/wsl-setup.md)
- [packages/contracts/src/api/media.ts](packages/contracts/src/api/media.ts)
- [packages/contracts/src/api/projects.ts](packages/contracts/src/api/projects.ts)
- [packages/contracts/tests/media-contracts.test.ts](packages/contracts/tests/media-contracts.test.ts)

</details>



## Purpose & Scope
This page documents the media generation subsystem spanning `apps/daemon/src/media/` and `apps/web/src/media/models.ts`. It covers the unified media dispatcher, provider registries (OpenAI, Volcengine/Seedream, xAI, HyperFrames, MiniMax, ElevenLabs, Leonardo, and OpenRouter-compatible systems), credential management, stub fallback controls, model aliases, and SSRF-safe asset fetching.

---

## 1. Unified Media Generation Dispatcher

The dispatcher in `apps/daemon/src/media/index.ts` serves as the single entry point for all media generation requests. It routes requests from the code agent to the appropriate provider handler based on the requested model and surface (image, video, or audio) [apps/daemon/src/media/index.ts:1-16]().

### Dispatcher Workflow

- **Request Parsing**: Receives parameters including `surface`, `model`, `prompt`, `aspect`, and `output` path [apps/daemon/src/media/index.ts:104-149]().
- **Model & Provider Resolution**: Maps the requested catalog model ID to a `MediaModel` definition and its associated `MediaProvider` [apps/daemon/src/media/index.ts:73-81]().
- **Credential Resolution**: Loads API keys and base URLs from `media-config.json`, environment variables, or local CLI auth files [apps/daemon/src/media/index.ts:85-86]().
- **Model Aliasing**: Applies user-configured aliases from `OD_MEDIA_MODEL_ALIASES` to map catalog IDs to specific provider wire-names [apps/daemon/src/media/index.ts:85-86]().
- **Retry Logic**: For image generation, `fetchImageGenerationWithResponseRetry` handles transient upstream failures with exponential backoff [apps/daemon/src/media/index.ts:88-90]().
- **Execution**: Calls the specific provider implementation (e.g., `renderOpenAI`, `renderVolcengine`, `renderGrok`) [apps/daemon/src/media/index.ts:18-45]().

### Media Dispatcher Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt[""Generate a cinematic video of a spaceship""]
    end

    subgraph "Code Entity Space (apps/daemon/src/media/)"
        CLI[""od media generate (CLI)""]
        Dispatcher[""generateMedia() (index.ts)""]
        Registry[""findMediaModel() (models.ts)""]
        Config[""resolveProviderConfig() (config.ts)""]
        Retry[""fetchImageGenerationWithResponseRetry()""]
        Handler[""renderVolcengine() / renderGrok()""]
    end

    UserPrompt --> CLI
    CLI --> Dispatcher
    Dispatcher --> Registry
    Dispatcher --> Config
    Dispatcher --> Retry
    Retry --> Handler
```
Sources: [apps/daemon/src/media/index.ts:1-159](), [apps/daemon/src/media/models.ts:73-81](), [apps/daemon/src/media/index.ts:88-90]()

---

## 2. Supported Providers & Models

Open Design supports a wide array of commercial and local media providers defined in `apps/web/src/media/models.ts` and mirrored in the daemon [apps/web/src/media/models.ts:1-70]().

| Provider | Surface | Key Models | Notes |
| :--- | :--- | :--- | :--- |
| `openai` | Image, Audio | `gpt-image-2`, `dall-e-3`, `tts-1` | Supports standard OpenAI and Azure OpenAI [apps/daemon/src/media/index.ts:18-22]() |
| `volcengine` | Video, Image | `seedance-2.0`, `seedream` | Doubao models via Ark async API [apps/daemon/src/media/index.ts:24-26]() |
| `grok` | Image, Video | `grok-imagine` | Supports sync image and xAI OAuth flow [apps/daemon/src/media/index.ts:27-30]() |
| `minimax` | Image, Audio | `image-01`, `speech-01` | High-quality image and TTS [apps/daemon/src/media/index.ts:38-41]() |
| `leonardo` | Image | `Phoenix`, `Kino XL`, `FLUX` | Creative image generation [apps/web/src/media/models.ts:193-200]() |
| `elevenlabs` | Audio | `eleven_multilingual_v2` | Advanced TTS integration [apps/web/src/media/models.ts:50-50]() |
| `hyperframes`| Video | `hyperframes-html` | Local renderer for HTML animations [apps/daemon/src/media/index.ts:120-127]() |
| `openrouter` | Image, Video | Various gateway models | Unified gateway routing [apps/daemon/src/media/index.ts:32-36]() |
| `aihubmix` | Image, Video, Audio | Various models | Unified gateway for image, video, and audio [apps/web/src/media/models.ts:53-53]() |
| `fal` | Image, Video | `FLUX`, `Sora`, `Veo`, `Wan`, `Ideogram` | Supports various models via fal.ai [apps/web/src/media/models.ts:186-190]() |
| `senseaudio` | Audio | `senseaudio-s2` | Audio generation [apps/web/src/media/models.ts:52-52]() |

Sources: [apps/daemon/src/media/index.ts:18-45](), [apps/web/src/media/models.ts:1-206](), [apps/daemon/src/media/index.ts:120-127]()

---

## 3. Configuration & Credentials

The system manages credentials through a tiered resolution strategy in `apps/daemon/src/media/config.ts`.

### Credential Storage (`media-config.json`)
The daemon looks for `media-config.json` in `OD_DATA_DIR` (defaults to `.od` in the project root) or `OD_MEDIA_CONFIG_DIR` [apps/daemon/tests/proxy-routes.test.ts:178-190]().

### Precedence Order
1. **Environment Variables**: `OD_[PROVIDER]_API_KEY` (e.g., `OD_OPENAI_API_KEY`).
2. **Config File**: `apiKeys` section in `media-config.json`.
3. **Local CLI Auth**: Fallback to tokens from local auth stores [apps/daemon/src/media/index.ts:85-86]().

### Stub Fallback
If the `OD_MEDIA_ALLOW_STUBS` flag is set to `1`, the dispatcher will generate placeholder assets if no API key is found [apps/daemon/src/media/index.ts:45-52](). In release builds, this is typically disabled, throwing a `StubProviderDisabledError` (HTTP 503) [apps/daemon/src/media/index.ts:46-52]().

Sources: [apps/daemon/src/media/index.ts:45-52](), [apps/daemon/tests/proxy-routes.test.ts:178-190]()

---

## 4. SSRF-Safe Asset Fetch

When referencing external images or source assets during generation or processing, the daemon utilizes `assertAndFetchExternalAsset` to protect against Server-Side Request Forgery (SSRF) vulnerabilities [apps/daemon/src/media/index.ts:82-83]().

### Asset Fetch Protection Workflow

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputURL[""Fetch external asset from URL""]
    end

    subgraph "Code Entity Space (apps/daemon/src/)"
        Dispatcher[""generateMedia() (media/index.ts)""]
        Guard[""assertAndFetchExternalAsset() (connectionTest.js)""]
        Fetch[""globalThis.fetch()""]
        Disk[""Local Asset Storage""]
    end

    InputURL --> Dispatcher
    Dispatcher --> Guard
    Guard --> Fetch
    Fetch --> Disk
```
Sources: [apps/daemon/src/media/index.ts:82-83](), [apps/daemon/src/connectionTest.js]()

---

## 5. xAI OAuth & Grok Integration

For Grok Imagine, Open Design implements an OAuth-based authentication flow to retrieve CLI-compatible credentials for the `grok-build` tool.

### xAI Auth Flow
- **`xai-oauth.ts`**: Implements the OAuth 2.0 PKCE flow, handling authorization codes and token exchanges [apps/daemon/src/media/xai-oauth.ts:1-50]().
- **`xai-routes.ts`**: Exposes the `/api/media/xai/auth` and `/api/media/xai/callback` routes to the frontend [apps/daemon/src/media/xai-routes.ts:1-20]().
- **CLI Sync**: Once authenticated, the daemon persists the token to the local Grok CLI configuration.

Sources: [apps/daemon/src/media/xai-oauth.ts:1-50](), [apps/daemon/src/media/xai-routes.ts:1-20]()

---

## 6. AMR (Vela) Integration & Auth

Open Design integrates with AMR (hosted model service) via the `vela` CLI.

### AMR Authentication Flow
The `AmrLoginPill` component interacts with the daemon's `/api/integrations/vela/` routes to manage the `vela login` lifecycle [apps/web/src/App.tsx:120-123]().

- **`spawnVelaLogin`**: Spawns the `vela login` subprocess which handles device authorization [apps/daemon/src/integrations/vela.ts:37]().
- **Status Polling**: The frontend polls `/api/integrations/vela/status` to detect when the user has completed the web-based auth flow.
- **Proxying**: The daemon provides an API proxy (`AMR_API_PROXY_PREFIX`) to forward requests to `https://amr-api.open-design.ai` with local credentials [apps/daemon/src/routes/vela.ts:52-55]().

Sources: [apps/web/src/App.tsx:120-123](), [apps/daemon/src/routes/vela.ts:52-55](), [apps/daemon/src/integrations/vela.ts:37]()

---

## 7. Prompt Templates & Contract

The system prompt for media generation is governed by the `MEDIA_USER_REPLY_CONTRACT` [packages/contracts/src/api/media.ts:1-10](). This ensures the agent provides correct XML blocks for the media generator.

- **`renderMediaGenerationContract`**: Injects instructions into the system prompt explaining how to use the `od media generate` tool [apps/daemon/src/prompts/system.ts:43-45]().
- **Prompt Templates**: Curated templates are injected into the agent's context to improve generation quality for specific artistic styles [apps/web/src/components/EntryView.tsx:81-81]().

Sources: [packages/contracts/src/api/media.ts:1-10](), [apps/daemon/src/prompts/system.ts:43-45](), [apps/web/src/components/EntryView.tsx:81-81]()

---

# Page: Prompt Templates Gallery

# Prompt Templates Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/AGENTS.md](apps/AGENTS.md)
- [apps/daemon/src/design-systems/github-import.ts](apps/daemon/src/design-systems/github-import.ts)
- [apps/daemon/src/library-install.ts](apps/daemon/src/library-install.ts)
- [apps/daemon/src/media/prompt-templates.ts](apps/daemon/src/media/prompt-templates.ts)
- [apps/daemon/src/route-context-contract.ts](apps/daemon/src/route-context-contract.ts)
- [apps/daemon/src/routes/daemon.ts](apps/daemon/src/routes/daemon.ts)
- [apps/daemon/src/routes/open-design-public-metadata.ts](apps/daemon/src/routes/open-design-public-metadata.ts)
- [apps/daemon/src/routes/project/comments.ts](apps/daemon/src/routes/project/comments.ts)
- [apps/daemon/src/routes/static-resource.ts](apps/daemon/src/routes/static-resource.ts)
- [apps/daemon/src/runtimes/amr-model-probe.ts](apps/daemon/src/runtimes/amr-model-probe.ts)
- [apps/daemon/src/server-context.ts](apps/daemon/src/server-context.ts)
- [apps/daemon/tests/library-install.test.ts](apps/daemon/tests/library-install.test.ts)
- [apps/daemon/tests/project-preview-containment.test.ts](apps/daemon/tests/project-preview-containment.test.ts)
- [apps/daemon/tests/prompt-templates.test.ts](apps/daemon/tests/prompt-templates.test.ts)
- [apps/daemon/tests/server-bootstrap-regression.test.ts](apps/daemon/tests/server-bootstrap-regression.test.ts)
- [apps/daemon/tests/static-resource-routes.test.ts](apps/daemon/tests/static-resource-routes.test.ts)
- [apps/daemon/tests/telemetry-message-finalization.test.ts](apps/daemon/tests/telemetry-message-finalization.test.ts)
- [apps/web/src/components/DesignSystemsSection.tsx](apps/web/src/components/DesignSystemsSection.tsx)
- [apps/web/src/components/PreviewModal.tsx](apps/web/src/components/PreviewModal.tsx)
- [apps/web/src/components/plugin-details/PluginDesignSystemDetail.tsx](apps/web/src/components/plugin-details/PluginDesignSystemDetail.tsx)
- [apps/web/src/components/plugin-details/PluginExampleDetail.tsx](apps/web/src/components/plugin-details/PluginExampleDetail.tsx)
- [apps/web/src/components/plugin-details/PluginMediaDetail.tsx](apps/web/src/components/plugin-details/PluginMediaDetail.tsx)
- [apps/web/src/components/plugin-details/PluginMetaSections.tsx](apps/web/src/components/plugin-details/PluginMetaSections.tsx)
- [apps/web/src/components/plugin-details/PluginScenarioDetail.tsx](apps/web/src/components/plugin-details/PluginScenarioDetail.tsx)
- [apps/web/src/components/project-readonly-claim.ts](apps/web/src/components/project-readonly-claim.ts)
- [apps/web/tests/components/PluginDetailsModal.dispatch.test.tsx](apps/web/tests/components/PluginDetailsModal.dispatch.test.tsx)
- [apps/web/tests/components/preview-modal-unavailable-state.test.tsx](apps/web/tests/components/preview-modal-unavailable-state.test.tsx)
- [apps/web/tests/components/project-readonly-claim.test.ts](apps/web/tests/components/project-readonly-claim.test.ts)

</details>



The **Prompt Templates Gallery** provides a curated collection of JSON-defined prompt templates used in the media generation pipeline for image and video outputs within Open Design. These templates serve as standardized, expert-crafted instructions guiding models towards producing rich media artifacts such as product concepts, cinematic sequences, and editorial visuals.

This page documents the detailed implementation of the `prompt-templates/` and `assets/prompt-templates/` directories, the import pipeline, the daemon prompt-template routes, UI components like `PreviewModal` and plugin detail surfaces, and the curated gallery architecture.

Sources:
- [apps/daemon/src/media/prompt-templates.ts:1-120]()
- [apps/daemon/src/routes/static-resource.ts:56-56]()

---

## JSON Schema for Image & Video Templates

Prompt templates are stored under `prompt-templates/` and asset subdirectories in two primary subfolders: `image/` and `video/`. Each JSON file defines a single prompt template containing metadata, constraints, and the generation prompt text.

### Schema Fields and Validation

The daemon validates templates via `listPromptTemplates` and `readPromptTemplate`. The validation logic ensures that the `id` property matches the filename and the `surface` corresponds to the containing directory, mitigating path-traversal vulnerabilities and metadata drift [apps/daemon/tests/prompt-templates.test.ts:105-116]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique kebab-case identifier matching the filename [apps/daemon/tests/prompt-templates.test.ts:105-116](). |
| `surface` | `string` | Must be `"image"` or `"video"` [apps/daemon/tests/prompt-templates.test.ts:77-83](). |
| `title` | `string` | Human-readable title displayed in gallery views. |
| `summary` | `string` | Summary description of the template style or intent. |
| `category` | `string` | Grouping category (e.g., "PORTRAIT", "CINEMATIC"). |
| `tags` | `string[]` | Optional indexing tags. |
| `prompt` | `string` | The text prompt sent to the downstream generation model. |
| `source` | `object` | Provenance metadata including `repo`, `license`, and `author`. |

Sources:
- [apps/daemon/src/media/prompt-templates.ts:13-116]()
- [apps/daemon/tests/prompt-templates.test.ts:77-116]()

---

## Daemon Prompt-Template Routes & Import Pipeline

The daemon exposes static resource and template retrieval endpoints [apps/daemon/src/routes/static-resource.ts:56-56]() under `/api/prompt-templates/`. The `PROMPT_TEMPLATES_DIR` path is configured in the daemon's `server-context.ts` [apps/daemon/src/server-context.ts:39-39]().

### Import and Ingestion Pipeline
The ingestion pipeline processes hand-authored and community-contributed templates from `assets/prompt-templates/`, validating them against the required JSON schema before writing or serving them via the daemon static resource routes. The `listPromptTemplates` function scans the `PROMPT_TEMPLATES_DIR` for JSON files, validates their content, and returns a list of valid templates [apps/daemon/src/media/prompt-templates.ts:37-75](). `readPromptTemplate` provides a mechanism to retrieve a specific template by its ID and surface type [apps/daemon/src/media/prompt-templates.ts:143]().

Sources:
- [apps/daemon/src/routes/static-resource.ts:56-56]()
- [apps/daemon/src/media/prompt-templates.ts:1-120]()
- [apps/daemon/src/server-context.ts:39-39]()
- [apps/daemon/tests/prompt-templates.test.ts:37-75]()
- [apps/daemon/tests/prompt-templates.test.ts:153-161]()

---

## UI Components: PreviewModal and Detail Renderers

The frontend surfaces prompt templates and media assets through interactive components:
- `PreviewModal`: A shared modal component supporting sandboxed HTML iframes, custom render stages, sidebars, and social share popovers [apps/web/src/components/PreviewModal.tsx:1-100](). It handles displaying various types of previews, including HTML, and provides export functionalities [apps/web/src/components/PreviewModal.tsx:5-12]().
- Plugin detail wrappers (`PluginMediaDetail`, `PluginExampleDetail`, `PluginScenarioDetail`, `PluginDesignSystemDetail`) which integrate templates into the `Use plugin` workflow and manage asset media states [apps/web/src/components/plugin-details/PluginExampleDetail.tsx:41-171](), [apps/web/src/components/plugin-details/PluginScenarioDetail.tsx:38-175](), [apps/web/src/components/plugin-details/PluginDesignSystemDetail.tsx:78-174](). These components leverage `PreviewModal` to display plugin examples and details, including localized titles and descriptions [apps/web/src/components/plugin-details/PluginExampleDetail.tsx:53-54]().

Sources:
- [apps/web/src/components/PreviewModal.tsx:1-100]()
- [apps/web/src/components/PreviewModal.tsx:5-12]()
- [apps/web/src/components/plugin-details/PluginExampleDetail.tsx:41-171]()
- [apps/web/src/components/plugin-details/PluginExampleDetail.tsx:53-54]()
- [apps/web/src/components/plugin-details/PluginScenarioDetail.tsx:38-175]()
- [apps/web/src/components/plugin-details/PluginDesignSystemDetail.tsx:78-174]()

---

## Data Flow & Architecture Diagrams

### Diagram 1: Template Selection to System Prompt Injection
This diagram bridges Natural Language space interactions to Code Entity space routines.

```mermaid
graph TD
  subgraph "Natural Language Space (UI)"
    User["User Interaction"]
    PTT["PromptTemplatesTab"]
    PPM["PreviewModal"]
  end

  subgraph "Code Entity Space (Daemon)"
    PT_Route["GET /api/prompt-templates/:surface/:id (static-resource.ts)"]
    ReadPT["readPromptTemplate (media/prompt-templates.ts)"]
    CSP["composeSystemPrompt (prompts/system.ts)"]
    Meta["metadata.promptTemplate (contracts)"]
  end

  User -->|Browses Catalog| PTT
  PTT -->|Opens Preview| PPM
  PPM -->|Requests Template Data| PT_Route
  PT_Route -->|Calls| ReadPT
  ReadPT -->|Returns Template JSON| PT_Route
  User -->|Selects Template| PT_Route
  PT_Route -->|Persists Ref| Meta
  Meta -->|Injected by| CSP
  CSP -->|Prompt String| Agent["LLM Agent Context"]
```
Sources:
- [apps/daemon/src/routes/static-resource.ts:56-56]()
- [apps/daemon/src/media/prompt-templates.ts:13-116]()
- [apps/daemon/src/media/prompt-templates.ts:143]()

### Diagram 2: Execution via Media Dispatcher
This diagram maps agentic commands to server-side dispatching.

```mermaid
graph TD
  subgraph "Agent Space"
    Agent["LLM Agent"]
    Cmd["od media generate (CLI)"]
  end

  subgraph "Code Entity Space (Daemon)"
    MediaRoute["POST /api/media/generate (routes/media.ts)"]
    Dispatcher["generateMedia (media/index.ts)"]
    Task["createMediaTask (media/tasks.ts)"]
    Provider["MediaProvider Registry"]
  end

  Agent -->|Invokes Contract| Cmd
  Cmd -->|HTTP Request| MediaRoute
  MediaRoute -->|Calls| Dispatcher
  Dispatcher -->|Saves Run| Task
  Dispatcher -->|Dispatches| Provider
```
Sources:
- [apps/daemon/src/routes/static-resource.ts:56-56]()
- [apps/daemon/src/media/prompt-templates.ts:1-120]()

---

## Summary of Key Entities

| Symbol | File | Role |
| :--- | :--- | :--- |
| `listPromptTemplates` | [apps/daemon/src/media/prompt-templates.ts:37-37]() | Scans and validates prompt template JSON files from disk, returning a list of valid templates. |
| `readPromptTemplate` | [apps/daemon/src/media/prompt-templates.ts:143]() | Safely loads and parses an individual template by ID and surface type, with path traversal guards. |
| `registerStaticResourceRoutes` | [apps/daemon/src/routes/static-resource.ts:116-116]() | Registers static and template resource endpoints on the Express app, including `/api/prompt-templates`. |
| `PROMPT_TEMPLATES_DIR` | [apps/daemon/src/server-context.ts:39-39]() | Defines the file system path where prompt templates are stored. |
| `PreviewModal` | [apps/web/src/components/PreviewModal.tsx:16-16]() | Shared modal component supporting custom render stages, sidebars, and sharing, used for displaying template previews. |
| `PluginExampleDetail` | [apps/web/src/components/plugin-details/PluginExampleDetail.tsx:41-41]() | UI component that wraps `PreviewModal` to display plugin examples, including those derived from prompt templates. |

Sources:
- [apps/daemon/src/media/prompt-templates.ts:37-37]()
- [apps/daemon/src/media/prompt-templates.ts:143]()
- [apps/daemon/src/routes/static-resource.ts:116-116]()
- [apps/daemon/src/server-context.ts:39-39]()
- [apps/web/src/components/PreviewModal.tsx:16-16]()
- [apps/web/src/components/plugin-details/PluginExampleDetail.tsx:41-41]()

---

# Page: Assets Library — Device Frames & Pets

# Assets Library — Device Frames & Pets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/AGENTS.md](apps/AGENTS.md)
- [apps/daemon/src/design-systems/github-import.ts](apps/daemon/src/design-systems/github-import.ts)
- [apps/daemon/src/library-install.ts](apps/daemon/src/library-install.ts)
- [apps/daemon/src/media/prompt-templates.ts](apps/daemon/src/media/prompt-templates.ts)
- [apps/daemon/src/route-context-contract.ts](apps/daemon/src/route-context-contract.ts)
- [apps/daemon/src/routes/daemon.ts](apps/daemon/src/routes/daemon.ts)
- [apps/daemon/src/routes/open-design-public-metadata.ts](apps/daemon/src/routes/open-design-public-metadata.ts)
- [apps/daemon/src/routes/project/comments.ts](apps/daemon/src/routes/project/comments.ts)
- [apps/daemon/src/routes/static-resource.ts](apps/daemon/src/routes/static-resource.ts)
- [apps/daemon/src/runtimes/amr-model-probe.ts](apps/daemon/src/runtimes/amr-model-probe.ts)
- [apps/daemon/src/server-context.ts](apps/daemon/src/server-context.ts)
- [apps/daemon/tests/library-install.test.ts](apps/daemon/tests/library-install.test.ts)
- [apps/daemon/tests/project-preview-containment.test.ts](apps/daemon/tests/project-preview-containment.test.ts)
- [apps/daemon/tests/prompt-templates.test.ts](apps/daemon/tests/prompt-templates.test.ts)
- [apps/daemon/tests/server-bootstrap-regression.test.ts](apps/daemon/tests/server-bootstrap-regression.test.ts)
- [apps/daemon/tests/static-resource-routes.test.ts](apps/daemon/tests/static-resource-routes.test.ts)
- [apps/daemon/tests/telemetry-message-finalization.test.ts](apps/daemon/tests/telemetry-message-finalization.test.ts)
- [apps/web/src/components/DesignSystemsSection.tsx](apps/web/src/components/DesignSystemsSection.tsx)
- [apps/web/src/components/project-readonly-claim.ts](apps/web/src/components/project-readonly-claim.ts)
- [apps/web/tests/components/project-readonly-claim.test.ts](apps/web/tests/components/project-readonly-claim.test.ts)

</details>



The Assets Library provides bundled runtime resources under the `assets/` directory, containing pixel-accurate hardware device chrome frames for multi-device composition and community pet sprite assets that power the interactive desktop companion system. This parent page outlines both subsystems at a high level and links to their respective child pages for detailed technical reference.

Sources: [apps/daemon/src/server-context.ts:26](), [apps/daemon/src/routes/static-resource.ts:129]()

---

### System Architecture Overview

The following diagram maps the high-level natural language concepts of the asset library to their corresponding code entities in the monorepo, covering both the device frame rendering path and the pet companion registry subsystem.

**Assets Library Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DF[Device Frames]
        PCS[Pet Companion System]
    end

    subgraph "CodeEntitySpace — Frames"
        FV[FileViewer] --> BS["buildSrcdoc()"]
        BS --> FC[FrameController]
        BS --> PR[Project Preview Routes]
    end

    subgraph "CodeEntitySpace — Pets"
        SRR[StaticResourceRoutes] --> LCP["listCodexPets()"]
        SRR --> SCP["syncCommunityPets()"]
        LCP --> BPD[BUNDLED_PETS_DIR]
        SCP --> BPD
        PO[PetOverlay] --> CAS[Codex Atlas Spritesheet]
    end

    DF --> FV
    PCS --> SRR

    style FV fill:#fff,stroke:#333,stroke-width:2px
    style BS fill:#fff,stroke:#333,stroke-width:2px
    style FC fill:#fff,stroke:#333,stroke-width:2px
    style PR fill:#fff,stroke:#333,stroke-width:2px
    style SRR fill:#fff,stroke:#333,stroke-width:2px
    style LCP fill:#fff,stroke:#333,stroke-width:2px
    style SCP fill:#fff,stroke:#333,stroke-width:2px
    style BPD fill:#fff,stroke:#333,stroke-width:2px
    style PO fill:#fff,stroke:#333,stroke-width:2px
    style CAS fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [apps/daemon/src/server-context.ts:26](), [apps/daemon/src/server-context.ts:49](), [apps/daemon/src/routes/static-resource.ts:38](), [apps/daemon/src/routes/static-resource.ts:39](), [apps/daemon/src/routes/static-resource.ts:129](), [apps/daemon/tests/project-preview-containment.test.ts:95-125]()

---

### Device Frames

The `assets/frames/` directory contains pixel-accurate mobile (iPhone, Pixel, iPad) and desktop (MacBook, browser chrome) HTML frames. These frames wrap generated artifact screens via the `?screen=` query parameter interface, allowing skills and multi-device preview layouts to compose realistic hardware mockups. The daemon's project preview routes handle the serving of these framed artifacts, ensuring proper sandboxing and token management [apps/daemon/tests/project-preview-containment.test.ts:95-125]().

For comprehensive details on viewport scaling, postMessage token APIs, sandbox configurations, and prompt support, see [Device Frames](#10.1).

Sources: [apps/daemon/src/server-context.ts:49](), [apps/daemon/tests/project-preview-containment.test.ts:95-125]()

---

### Pet Companion System

The pet subsystem integrates community-contributed sprite animations into the Open Design workspace. The daemon exposes routes for listing and reading these pet assets [apps/daemon/src/routes/static-resource.ts:38](). The `BUNDLED_PETS_DIR` [apps/daemon/src/server-context.ts:26]() specifies the location of these assets. Automated synchronization scripts, such as `syncCommunityPets` [apps/daemon/src/routes/static-resource.ts:39](), ensure the catalog is up-to-date.

For detailed information on spritesheet parsing, component lifecycles, and backend sync handlers, see [Pet Companion System](#10.2).

Sources: [apps/daemon/src/server-context.ts:26](), [apps/daemon/src/routes/static-resource.ts:38](), [apps/daemon/src/routes/static-resource.ts:39]()

---

### Child Pages

*   **[Device Frames](#10.1)** — Deep dive into `assets/frames/`, mobile and desktop hardware frames, the `?screen=` query interface, sandbox options, and prompt integration.
*   **[Pet Companion System](#10.2)** — Technical reference for the pet subsystem, `assets/community-pets/`, Codex Atlas format, and daemon registry integration.

---

# Page: Device Frames

# Device Frames

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/routes/project/index.ts](apps/daemon/src/routes/project/index.ts)
- [apps/daemon/src/strategies/od-next/automatic-simple-production.ts](apps/daemon/src/strategies/od-next/automatic-simple-production.ts)
- [apps/daemon/src/strategies/od-next/coordinator.ts](apps/daemon/src/strategies/od-next/coordinator.ts)
- [apps/daemon/tests/project-file-range.test.ts](apps/daemon/tests/project-file-range.test.ts)
- [apps/daemon/tests/strategies/od-next/coordinator.test.ts](apps/daemon/tests/strategies/od-next/coordinator.test.ts)
- [apps/web/src/components/FileViewer.tsx](apps/web/src/components/FileViewer.tsx)
- [apps/web/src/components/file-viewer-render-mode.ts](apps/web/src/components/file-viewer-render-mode.ts)
- [apps/web/src/index.css](apps/web/src/index.css)
- [apps/web/src/runtime/deck-thumbnail-parser.ts](apps/web/src/runtime/deck-thumbnail-parser.ts)
- [apps/web/src/runtime/srcdoc.ts](apps/web/src/runtime/srcdoc.ts)
- [apps/web/src/runtime/strategy-question-continuation.ts](apps/web/src/runtime/strategy-question-continuation.ts)
- [apps/web/tests/components/FileViewer.srcdoc-reload-races.test.tsx](apps/web/tests/components/FileViewer.srcdoc-reload-races.test.tsx)
- [apps/web/tests/components/FileViewer.test.tsx](apps/web/tests/components/FileViewer.test.tsx)
- [apps/web/tests/components/ProjectView.question-task-live-fold.test.tsx](apps/web/tests/components/ProjectView.question-task-live-fold.test.tsx)
- [apps/web/tests/components/ProjectView.question-task-reattach-fold.test.tsx](apps/web/tests/components/ProjectView.question-task-reattach-fold.test.tsx)
- [apps/web/tests/components/file-viewer-render-mode.test.ts](apps/web/tests/components/file-viewer-render-mode.test.ts)
- [apps/web/tests/runtime/deck-thumbnail-parser.test.ts](apps/web/tests/runtime/deck-thumbnail-parser.test.ts)
- [apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts](apps/web/tests/runtime/srcdoc-bridge-empty-targets.test.ts)
- [apps/web/tests/runtime/srcdoc-deck-bridge-nested-slides.test.ts](apps/web/tests/runtime/srcdoc-deck-bridge-nested-slides.test.ts)
- [apps/web/tests/runtime/srcdoc-transport.test.ts](apps/web/tests/runtime/srcdoc-transport.test.ts)
- [apps/web/tests/runtime/srcdoc.test.ts](apps/web/tests/runtime/srcdoc.test.ts)
- [apps/web/tests/runtime/strategy-question-continuation.test.ts](apps/web/tests/runtime/strategy-question-continuation.test.ts)
- [packages/contracts/src/plugins/strategy-v2.ts](packages/contracts/src/plugins/strategy-v2.ts)
- [packages/contracts/src/prompts/od-next-strategy.ts](packages/contracts/src/prompts/od-next-strategy.ts)
- [packages/contracts/src/runtime/deck-stage-fallback.ts](packages/contracts/src/runtime/deck-stage-fallback.ts)
- [packages/contracts/tests/deck-stage-fallback.test.ts](packages/contracts/tests/deck-stage-fallback.test.ts)
- [packages/contracts/tests/od-next-prompt-recipe.test.ts](packages/contracts/tests/od-next-prompt-recipe.test.ts)
- [packages/contracts/tests/od-next-strategy-v2.test.ts](packages/contracts/tests/od-next-strategy-v2.test.ts)

</details>



## Purpose and Scope

This page details the implementation of the **Device Frames** subsystem (`assets/frames/`), which provides pixel-accurate, CSS-driven device chrome for multi-device and multi-screen UI prototyping within Open Design. It covers the layout architecture for mobile devices (iPhone, Pixel, iPad) and desktop surfaces (MacBook, browser chrome), the `?screen=` query parameter interface, the `postMessage` token API, sandbox configuration, and the integration of device frames into the `od-next` prompt composition pipeline.

---

## Device Frame Asset Library (`assets/frames/`)

The Open Design asset collection includes standardized device frames under `assets/frames/` that wrap HTML prototypes in realistic hardware bezels. The core device specifications include:

- **iPhone 15 Pro**: Logical screen size 390×844 px, featuring Dynamic Island (`.island`) and hardware button rails (`.btn-rail`).
- **Android Pixel 8 Pro**: Logical screen size 412×900 px, featuring a top-center punch-hole camera (`.punch-hole`) and navigation bar emulation.
- **iPad Pro 11"**: Logical screen size 1024×1366 px, featuring a minimalist bezel and USB-C edge simulation.
- **MacBook & Browser Chrome**: Desktop surfaces providing laptop casing or standard browser window chrome (address bar, window controls).

The containing component `FileViewer` manages rendering these device frames with proper sandbox configurations [apps/web/src/components/FileViewer.tsx:67-71](). The CSS for these frames and other viewer-related styles are imported in `apps/web/src/index.css` [apps/web/src/index.css:20-26]().

Title: Natural Language Space to Code Entity Space: Device Frame Resolution
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserDevice["User Selects Mobile/Desktop Frame"]
        FrameRender["Embed Artifact in Hardware Bezel"]
    end

    subgraph "Code Entity Space"
        FileViewer["FileViewer.tsx"]
        RenderMode["shouldUrlLoadHtmlPreview()"]
        SrcdocBuilder["buildSrcdoc()"]
    end

    UserDevice --> FileViewer
    FileViewer --> RenderMode
    RenderMode --> SrcdocBuilder
    SrcdocBuilder --> FrameRender
```
Sources: [apps/web/src/components/FileViewer.tsx:67-71](), [apps/web/src/components/file-viewer-render-mode.ts:102-134](), [apps/web/src/index.css:20-26]()

---

## The `?screen=` Query Interface & `postMessage` Token API

Device frames utilize query parameters to govern internal loading states and view selection.

- **`?screen=` Query Interface**: The frame shell inspects window location query parameters to determine which subview, orientation, or container state to activate upon boot.
- **`postMessage` Token API**: Communication between the outer host application and the sandboxed iframe occurs through structured `postMessage` payloads. For decks and responsive prototypes, commands such as navigation (`od:slide`, `od:deck-ready`) or observability state checks are exchanged via secure protocol tokens [apps/web/src/runtime/srcdoc.ts:9-17](). The `buildSrcdoc` function in `apps/web/src/runtime/srcdoc.ts` is responsible for injecting the necessary `postMessage` listeners for deck navigation [apps/web/src/runtime/srcdoc.ts:9-17](). Tests for this functionality can be found in `apps/web/tests/runtime/srcdoc.test.ts` [apps/web/tests/runtime/srcdoc.test.ts:116-128]().

Title: Data Flow for Frame Query and postMessage API
```mermaid
flowchart TD
    HostApp["FileViewer Component"] -->|"Set iframe src with ?screen=" | DeviceFrameHtml["assets/frames/ Frame HTML"]
    DeviceFrameHtml -->|"Load Inner View"| InnerIframe["Internal <iframe id='screen'>"]
    HostApp -->|"postMessage({ type: 'od:slide' })"| InnerIframe
    InnerIframe -->|"postMessage({ type: 'od:deck-ready' })"| HostApp
```
Sources: [apps/web/src/runtime/srcdoc.ts:9-17](), [apps/web/tests/runtime/srcdoc.test.ts:116-128]()

---

## Sandbox Configuration and Security Guards

To prevent malformed prototypes or infinite loops from crashing the workspace, the `buildSrcdoc` pipeline [apps/web/src/runtime/srcdoc.ts:69-109]() injects robust security guards into the iframe context:

- **Redirect-Loop Guard**: Tracks meta-refresh and location-reload hops using `window.name` persistence [apps/web/src/runtime/srcdoc.ts:111-134](). If hops exceed `PREVIEW_REDIRECT_GUARD_MAX_HOPS` within the observation window, the guard short-circuits execution and renders a fallback message [apps/web/src/runtime/srcdoc.ts:135-157](). The `nextRedirectGuardState` function [apps/web/src/runtime/srcdoc.ts:149-157]() calculates the next state of the redirect guard. The daemon also includes a `buildPreviewRedirectGuard` function [apps/daemon/src/routes/project/index.ts:23-26]() for server-side injection of this guard.
- **Focus Guard**: Suppresses automated `window.focus()` or element focus grabs that would otherwise steal focus from the main chat composer [apps/web/src/components/file-viewer-render-mode.ts:68-72](). The daemon provides `buildPreviewFocusGuard` [apps/daemon/src/routes/project/index.ts:23-26]() for this purpose.
- **Sandbox Isolation**: Iframe containers apply strict sandbox policies restricting top-level navigation unless explicitly authorized. The `buildPreviewSandboxShim` function [apps/daemon/src/routes/project/index.ts:23-26]() is used to inject a sandbox shim.
- **Preview Observability**: The `buildPreviewObservabilityBridge` [apps/web/src/runtime/srcdoc.ts:33-34]() is injected to report errors and white-screen events from the iframe. This is controlled by the `previewObservability` option in `SrcdocOptions` [apps/web/src/runtime/srcdoc.ts:81-83]().

The `shouldUrlLoadHtmlPreview` function [apps/web/src/components/file-viewer-render-mode.ts:102-134]() determines whether an HTML preview should be loaded via URL or srcDoc, taking into account the need for these guards. Tests for these render mode decisions are in `apps/web/tests/components/file-viewer-render-mode.test.ts` [apps/web/tests/components/file-viewer-render-mode.test.ts:68-102]().

Title: Natural Language Space to Code Entity Space: Security and Sandbox Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        SecurityBlock["Prevent Infinite Redirects"]
        FocusProtect["Stop Focus Stealing"]
        SandboxIsolate["Isolate Iframe Content"]
        ObserveErrors["Report Iframe Errors"]
    end

    subgraph "Code Entity Space"
        RedirectGuard["nextRedirectGuardState()"]
        FocusGuard["htmlNeedsFocusGuard()"]
        SandboxShim["buildPreviewSandboxShim()"]
        ObservabilityBridge["buildPreviewObservabilityBridge()"]
        SrcdocWriter["buildSrcdoc()"]
        DaemonRoutes["apps/daemon/src/routes/project/index.ts"]
    end

    SecurityBlock --> RedirectGuard
    FocusProtect --> FocusGuard
    SandboxIsolate --> SandboxShim
    ObserveErrors --> ObservabilityBridge

    RedirectGuard --> SrcdocWriter
    FocusGuard --> SrcdocWriter
    SandboxShim --> DaemonRoutes
    ObservabilityBridge --> SrcdocWriter
```
Sources: [apps/web/src/runtime/srcdoc.ts:69-157](), [apps/web/src/components/file-viewer-render-mode.ts:68-72](), [apps/daemon/src/routes/project/index.ts:23-26](), [apps/web/src/runtime/srcdoc.ts:33-34](), [apps/web/src/runtime/srcdoc.ts:81-83](), [apps/web/src/components/file-viewer-render-mode.ts:102-134](), [apps/web/tests/components/file-viewer-render-mode.test.ts:68-102]()

---

## OD-Next Device-Frame Prompt Support

The `od-next` strategy plugin integrates device frames directly into the generation prompt pipeline. When generating a mobile application prototype, the daemon injects device frame specifications and layout primitives into the agent's system prompt so that the generated code targets specific shell dimensions and CSS variables [packages/contracts/src/prompts/od-next-strategy.ts:145-159]().

- **Task Profile Resources**: Prototype task profiles declare bundled device frame assets (`iphone.html`, `android.html`, `neutral.html`) along with `layout.css` [packages/contracts/src/prompts/od-next-strategy.ts:158-159](). These are part of the `taskResources` in the `OdNextStrategyRequestRecipeV2` [packages/contracts/src/prompts/od-next-strategy.ts:60-66]().
- **Prompt Context Injection**: The strategy stable request context populates `deviceFrame` metadata and layout primitives, instructing the model on exact viewport dimensions and layout classes [packages/contracts/src/prompts/od-next-strategy.ts:145-159](). The `OdNextDeviceFrameContextV2` interface defines the structure for this device frame context [packages/contracts/src/prompts/od-next-strategy.ts:21](). The `composeOdNextStrategyBundleHeadV2` function in `apps/daemon/src/strategies/od-next/coordinator.ts` is responsible for assembling this bundle head [apps/daemon/tests/strategies/od-next/coordinator.test.ts:58-72]().

Title: OD-Next Prompt Strategy and Device Frame Association
```mermaid
classDiagram
    class OdNextStrategyRequestRecipeV2 {
        +string recipe
        +string taskType
        +ReadonlyArray<object> taskResources
    }
    class OdNextDeviceFrameContextV2 {
        +string frameId
        +string markup
    }
    class OdNextStrategyStableRequestContextV2 {
        +OdNextDeviceFrameContextV2 deviceFrame
        +string layoutPrimitivesCss
    }

    OdNextStrategyRequestRecipeV2 "1" *-- "0..1" OdNextStrategyStableRequestContextV2 : "includes"
    OdNextStrategyStableRequestContextV2 "1" *-- "0..1" OdNextDeviceFrameContextV2 : "references"
```
Sources: [packages/contracts/src/prompts/od-next-strategy.ts:145-159](), [packages/contracts/src/prompts/od-next-strategy.ts:60-66](), [packages/contracts/src/prompts/od-next-strategy.ts:21](), [apps/daemon/tests/strategies/od-next/coordinator.test.ts:58-72]()

---

# Page: Pet Companion System

# Pet Companion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/app-config.ts](apps/daemon/src/app-config.ts)
- [apps/daemon/src/browser/browser-open.ts](apps/daemon/src/browser/browser-open.ts)
- [apps/daemon/src/browser/browser-use-diagnostics.ts](apps/daemon/src/browser/browser-use-diagnostics.ts)
- [apps/daemon/src/browser/index.ts](apps/daemon/src/browser/index.ts)
- [apps/daemon/src/connectionTest.ts](apps/daemon/src/connectionTest.ts)
- [apps/daemon/src/critique/spawn-inputs.ts](apps/daemon/src/critique/spawn-inputs.ts)
- [apps/daemon/src/cwd-aliases.ts](apps/daemon/src/cwd-aliases.ts)
- [apps/daemon/src/daemon-startup.ts](apps/daemon/src/daemon-startup.ts)
- [apps/daemon/src/orbit-agent-summary.ts](apps/daemon/src/orbit-agent-summary.ts)
- [apps/daemon/src/orbit.ts](apps/daemon/src/orbit.ts)
- [apps/daemon/src/skills.ts](apps/daemon/src/skills.ts)
- [apps/daemon/tests/app-config.test.ts](apps/daemon/tests/app-config.test.ts)
- [apps/daemon/tests/browser-open.test.ts](apps/daemon/tests/browser-open.test.ts)
- [apps/daemon/tests/browser-use-diagnostics.test.ts](apps/daemon/tests/browser-use-diagnostics.test.ts)
- [apps/daemon/tests/connection-test.test.ts](apps/daemon/tests/connection-test.test.ts)
- [apps/daemon/tests/critique-spawn-inputs.test.ts](apps/daemon/tests/critique-spawn-inputs.test.ts)
- [apps/daemon/tests/cwd-aliases.test.ts](apps/daemon/tests/cwd-aliases.test.ts)
- [apps/daemon/tests/daemon-startup.test.ts](apps/daemon/tests/daemon-startup.test.ts)
- [apps/daemon/tests/orbit-agent-summary.test.ts](apps/daemon/tests/orbit-agent-summary.test.ts)
- [apps/daemon/tests/orbit.test.ts](apps/daemon/tests/orbit.test.ts)
- [apps/daemon/tests/skills.test.ts](apps/daemon/tests/skills.test.ts)
- [apps/web/src/components/SettingsDialog.tsx](apps/web/src/components/SettingsDialog.tsx)
- [apps/web/src/state/config.ts](apps/web/src/state/config.ts)
- [apps/web/src/styles/workspace/artifacts.css](apps/web/src/styles/workspace/artifacts.css)
- [apps/web/src/types.ts](apps/web/src/types.ts)
- [apps/web/tests/components/SettingsDialog.execution.test.tsx](apps/web/tests/components/SettingsDialog.execution.test.tsx)
- [apps/web/tests/components/SettingsDialog.orbit.test.tsx](apps/web/tests/components/SettingsDialog.orbit.test.tsx)
- [apps/web/tests/components/SettingsDialog.test.ts](apps/web/tests/components/SettingsDialog.test.ts)
- [apps/web/tests/state/config.test.ts](apps/web/tests/state/config.test.ts)
- [docs/critique-theater.md](docs/critique-theater.md)
- [packages/contracts/src/api/app-config.ts](packages/contracts/src/api/app-config.ts)
- [packages/contracts/src/api/connectionTest.ts](packages/contracts/src/api/connectionTest.ts)
- [packages/contracts/tests/connection-test.test.ts](packages/contracts/tests/connection-test.test.ts)
- [skills/agent-browser/SKILL.md](skills/agent-browser/SKILL.md)

</details>





The Pet Companion system provides a gamified, interactive overlay within the Open Design environment. It features animated sprites that respond to user actions, lifecycle states (wake/tuck), specialized slash commands, a daemon-backed registry, and community asset catalogs managed via sync and bake scripts.

## System Overview

The pet subsystem spans both the frontend React components (`apps/web/src/components/pet/`) and the daemon backend registry. It manages rendering, animation state, companion selection, and community asset ingestion.

### Key Components and Data Structures

| Entity | Role | File Path |
| :--- | :--- | :--- |
| `PetOverlay` | Root container for pet UI, managing positioning, speech bubbles, and visibility. | [apps/web/src/components/pet/PetOverlay.tsx:1-50]() |
| `PetRail` | UI component for switching between different pets and accessing settings. | [apps/web/src/components/pet/PetRail.tsx:1-20]() |
| `PetSpriteFace` | Core rendering engine handling spritesheet slicing and animation loops. | [apps/web/src/components/pet/PetSpriteFace.tsx:1-30]() |
| `PetSettings` | Manages user preferences for pet visibility, selection, and customization. | [apps/web/src/components/SettingsDialog.tsx:164]() |
| `codexAtlas` | Defines the 8x9 animation grid mapping for various animation states. | [apps/web/src/components/pet/codexAtlas.ts:11-15]() |
| `pets.ts` | Registry and type definitions for pet entities, including `BUILT_IN_PETS`. | [apps/web/src/components/pet/pets.ts:1-40]() |
| `DEFAULT_PET` | Default pet configuration for new installations. | [apps/web/src/state/config.ts:55-65]() |

Sources:
[apps/web/src/components/pet/PetOverlay.tsx:1-50](), [apps/web/src/components/pet/PetRail.tsx:1-20](), [apps/web/src/components/pet/PetSpriteFace.tsx:1-30](), [apps/web/src/components/SettingsDialog.tsx:164](), [apps/web/src/components/pet/codexAtlas.ts:11-15](), [apps/web/src/components/pet/pets.ts:1-40](), [apps/web/src/state/config.ts:55-65]()

---

## Animation Engine: The Codex Atlas

The pet system leverages a standardized **8x9 animation grid** for all high-fidelity spritesheets called the **Codex Atlas** [apps/web/src/components/pet/codexAtlas.ts:11-15]().

### Spritesheet Format

- **Dimensions**: 1536×1872 px [apps/web/src/components/pet/codexAtlas.ts:11-12]().
- **Grid**: 8 columns × 9 rows [apps/web/src/components/pet/codexAtlas.ts:13-14]().
- **Cell Size**: 192×208 px per frame [apps/web/src/components/pet/codexAtlas.ts:15-16]().
- **Formats**: WebP (preferred) or PNG for transparency.

### Animation Row Mapping

The key animations are organized by rows in the atlas. The `codexAtlas.ts` file maps these rows to specific behaviors:

| Animation State | Row Index | Description |
| :--- | :--- | :--- |
| `idle` | 0 | Loopable breathing/blinking motion [apps/web/src/components/pet/codexAtlas.ts:44-49](). |
| `waving` | 2 | Greeting or selection-triggered waving [apps/web/src/components/pet/codexAtlas.ts:56-61](). |
| `jumping` | 3 | Jump action triggered on success or interaction [apps/web/src/components/pet/codexAtlas.ts:62-67](). |
| `running-right` | 4 | Walking/running animation oriented right [apps/web/src/components/pet/codexAtlas.ts:68-73](). |
| `tucked` | 8 | Sleeping/inactive state [apps/web/src/components/pet/codexAtlas.ts:92-97](). |

### Animation Metadata Mapping

Title: "Pet Animation Metadata Mapping"
```mermaid
classDiagram
    class PetAtlasRowDef {
      +string id
      +int index
      +int frames
      +int fps
      +PetAtlasRowMode mode
    }

    class PetAtlasLayout {
      +int cols
      +int rows
      +PetAtlasRowDef[] rowsDef
    }

    PetAtlasLayout o-- PetAtlasRowDef
    PetSpriteFace ..> PetAtlasLayout : "uses to slice sprites"
```

Sources:
[apps/web/src/components/pet/PetSpriteFace.tsx:10-60](), [apps/web/src/components/pet/codexAtlas.ts:20-100]()

---

## Community Pets Catalog & Sync/Bake Scripts

The Open Design asset library includes a curated community catalog under `assets/community-pets/` that supplies custom avatars and spritesheets.

### Catalog Structure & Pipelines
- **Community Catalog**: Houses raw community-contributed sprites, metadata descriptors, and configuration files under `assets/community-pets/`.
- **Sync & Bake Scripts**: Automated tooling scripts parse raw contributor submissions, validate grid conformity against the 8x9 Codex Atlas spec, generate WebP derivatives, and bake metadata manifests consumed by the daemon registry and web client.
- **`fetchCodexPets`**: Frontend function to retrieve the list of available pets from the daemon. [apps/web/tests/components/SettingsDialog.execution.test.tsx:27]()
- **`syncCommunityPets`**: Frontend function to trigger the daemon to synchronize community pet assets. [apps/web/tests/components/SettingsDialog.execution.test.tsx:28]()

Sources:
[apps/web/src/components/pet/codexAtlas.ts:10-25](), [apps/web/src/components/pet/pets.ts:20-50](), [apps/web/tests/components/SettingsDialog.execution.test.tsx:27](), [apps/web/tests/components/SettingsDialog.execution.test.tsx:28]()

---

## Pet Lifecycle & Hatch-Pet Skill Workflow

The pet companion lifecycle is driven by user slash commands, UI interactions, and the `hatch-pet` skill.

### Lifecycle States

1. **Hatch**: Initiated by `/hatch` or the hatch-pet skill. Custom pets are stored as `PetCustom` objects [apps/web/src/components/pet/pets.ts:25-35](). The `DEFAULT_PET` configuration in `apps/web/src/state/config.ts` defines the initial state for new installations, where `adopted` and `enabled` are `false` by default, meaning the pet is "hatched out of the box, but tucked away" [apps/web/src/state/config.ts:42-44]().
2. **Wake**: When the pet is enabled, it enters the `idle` animation loop [apps/web/src/components/pet/PetOverlay.tsx:40-45]().
3. **Interact**: User commands (like `/pet wave`) cause temporary state transitions.
4. **Tuck**: Toggling the pet off moves it to the `tucked` row before unmounting [apps/web/src/components/pet/codexAtlas.ts:92-97]().

### Slash Command to Pet Runtime Flow

Title: "Slash Command to Pet Runtime Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      UserCmd["/hatch a tiny dragon"]
    end

    subgraph "CodeEntitySpace"
      App["App.tsx"]
      Registry["pets.ts BUILT_IN_PETS"]
      Overlay["PetOverlay.tsx"]
      Sprite["PetSpriteFace.tsx"]
      AppConfig["AppConfig (state/config.ts)"]
      PetSettingsComponent["PetSettings.tsx"]
    end

    UserCmd --> App
    App -->|"/hatch"| Overlay
    Overlay -->|lookup petId| Registry
    Overlay -->|render| Sprite
    PetSettingsComponent -- "updates" --> AppConfig
    AppConfig -- "reads DEFAULT_PET" --> Overlay
```

Sources:
[apps/web/src/App.tsx:49-51](), [apps/web/src/components/pet/PetOverlay.tsx:10-80](), [apps/web/src/components/pet/pets.ts:40-60](), [apps/web/src/state/config.ts:55-65](), [apps/web/src/components/SettingsDialog.tsx:164]()

---

## Data Flow: Animation Execution

This sequence diagram illustrates how `PetSpriteFace` manages the frame-by-frame rendering of the spritesheet.

Title: "Pet Animation Execution Sequence"
```mermaid
sequenceDiagram
    participant P as PetOverlay.tsx
    participant S as PetSpriteFace.tsx
    participant A as codexAtlas.ts

    P->>S: setRow("jumping")
    S->>A: getRowDef("jumping")
    A-->>S: { index: 3, frames: 8, fps: 12 }
    loop Every Frame
        S->>S: Calculate background-position
        Note over S: x = -(frame % 8) * 192px<br/>y = -index * 208px
        S->>S: Update DOM Style
    end
```

Sources:
[apps/web/src/components/pet/PetSpriteFace.tsx:30-70](), [apps/web/src/components/pet/codexAtlas.ts:62-67]()

---

# Page: Desktop & Packaged Applications

# Desktop & Packaged Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/tests/update-lifecycle-observations.test.ts](apps/daemon/tests/update-lifecycle-observations.test.ts)
- [apps/desktop/src/main/index.ts](apps/desktop/src/main/index.ts)
- [apps/desktop/src/main/runtime.ts](apps/desktop/src/main/runtime.ts)
- [apps/desktop/tests/main/shutdown.test.ts](apps/desktop/tests/main/shutdown.test.ts)
- [apps/packaged/package.json](apps/packaged/package.json)
- [apps/packaged/src/index.ts](apps/packaged/src/index.ts)
- [apps/packaged/src/launcher-after-quit.ts](apps/packaged/src/launcher-after-quit.ts)
- [apps/packaged/src/payload-desktop-launch.ts](apps/packaged/src/payload-desktop-launch.ts)
- [apps/packaged/src/prewarm.ts](apps/packaged/src/prewarm.ts)
- [apps/packaged/src/protocol.ts](apps/packaged/src/protocol.ts)
- [apps/packaged/src/sidecars.ts](apps/packaged/src/sidecars.ts)
- [apps/packaged/src/workspace-team.ts](apps/packaged/src/workspace-team.ts)
- [apps/packaged/tests/entry-handoff.test.ts](apps/packaged/tests/entry-handoff.test.ts)
- [apps/packaged/tests/launcher-after-quit.test.ts](apps/packaged/tests/launcher-after-quit.test.ts)
- [apps/packaged/tests/payload-desktop-launch.test.ts](apps/packaged/tests/payload-desktop-launch.test.ts)
- [apps/packaged/tests/prewarm.test.ts](apps/packaged/tests/prewarm.test.ts)
- [apps/packaged/tests/protocol.test.ts](apps/packaged/tests/protocol.test.ts)
- [apps/packaged/tests/sidecars.test.ts](apps/packaged/tests/sidecars.test.ts)
- [apps/packaged/tests/workspace-team.test.ts](apps/packaged/tests/workspace-team.test.ts)
- [docs/observability/update-lifecycle.md](docs/observability/update-lifecycle.md)
- [docs/testing/updater-lifecycle.md](docs/testing/updater-lifecycle.md)
- [packages/contracts/src/analytics/update-lifecycle.ts](packages/contracts/src/analytics/update-lifecycle.ts)
- [packages/contracts/tests/analytics-update-lifecycle.test.ts](packages/contracts/tests/analytics-update-lifecycle.test.ts)
- [packages/download/package.json](packages/download/package.json)
- [packages/host/package.json](packages/host/package.json)

</details>



This page provides an overview of the shipped desktop experience and packaged runtime infrastructure in Open Design. It encompasses the Electron desktop application (`apps/desktop`), the packaged multi-process runtime (`apps/packaged`), supporting platform and sidecar protocol packages, and the POSIX/PowerShell terminal shell carriers.

For deep technical details, see the child pages:
- [Electron Main Process & Updater](#11.1)
- [Packaged Runtime & Sidecars](#11.2)
- [Terminal Shell Distribution](#11.3)

---

## Desktop & Packaged Architecture

The Open Design desktop experience bridges native operating system windows with a multi-process sidecar architecture. The Electron application initializes the main process, manages window chrome, coordinates preload security bridges, and hosts the auto-updater [apps/desktop/src/main/index.ts:1-176](), [apps/desktop/src/main/runtime.ts:1-174](). Behind the scenes, packaged distributions spawn separate daemon and web server sidecars to maintain isolation and resilience [apps/packaged/src/sidecars.ts:1-205]().

```mermaid
graph TD
    sub-desktop["Electron Desktop App (apps/desktop)"]
      mainProcess["main/index.ts & runtime.ts"]
      updater["updater.ts & Release Lifecycle"]
    sub-packaged["Packaged Runtime (apps/packaged)"]
      packagedEntry["src/index.ts"]
      sidecarSup["src/sidecars.ts Supervisor"]
    sub-packages["Supporting Packages"]
      sidecarPkg["packages/sidecar"]
      platformPkg["packages/platform"]
      hostPkg["packages/host"]

    mainProcess --> packagedEntry
    packagedEntry --> sidecarSup
    sidecarSup --> sidecarPkg
    platformPkg --> sidecarSup
    mainProcess --> hostPkg
    updater --> packagedEntry

    click mainProcess "#11.1"
    click sidecarSup "#11.2"
    click packagedEntry "#11.2"
```

Sources: [apps/desktop/src/main/index.ts:1-176](), [apps/desktop/src/main/runtime.ts:1-174](), [apps/desktop/src/main/updater.ts:1-214](), [apps/packaged/src/index.ts:1-172](), [apps/packaged/src/sidecars.ts:1-205](), [packages/host/package.json:1-43]()

---

## 11.1 Electron Main Process & Updater

The `apps/desktop` package governs the native window lifecycle, security boundaries, and update mechanics. The main process bootstraps Chromium flags, handles IPC channels via preload bridges, manages splash screens, and performs deck captures and PDF/PPTX exports [apps/desktop/src/main/index.ts:1-176](), [apps/desktop/src/main/runtime.ts:1-174](). It also includes logic for handling deep links and uncaught exceptions [apps/desktop/src/main/index.ts:43-44](), [apps/desktop/src/main/index.ts:52-52]().

The built-in auto-updater supports multi-channel release feeds (stable, beta, prerelease), staging directories, checksum verification, and deferred execution using platform-specific installer helpers [apps/desktop/src/main/updater.ts:1-214](), [docs/testing/updater-lifecycle.md:1-96]().

For details, see [Electron Main Process & Updater](#11.1).

Sources: [apps/desktop/src/main/index.ts:1-176](), [apps/desktop/src/main/runtime.ts:1-174](), [apps/desktop/src/main/updater.ts:1-214](), [docs/testing/updater-lifecycle.md:1-96]()

---

## 11.2 Packaged Runtime & Sidecars

The `apps/packaged` workspace orchestrates the standalone production distribution. Rather than running as a monolith, it boots separate daemon and web processes via the `packages/sidecar` supervision engine [apps/packaged/package.json:1-47](), [apps/packaged/src/sidecars.ts:1-205](). The `apps/packaged/src/index.ts` file serves as the entry point for the packaged application, handling configuration, headless requests, and initial Electron setup [apps/packaged/src/index.ts:1-172]().

Key responsibilities include process log rotation, socket communication timeouts, platform toolchain path resolution [apps/packaged/tests/sidecars.test.ts:1-166](), and startup telemetry reporting for unhandled initialization failures [apps/packaged/src/index.ts:87-101](). The `od://` protocol is registered to proxy requests to the web sidecar, ensuring proper routing and handling of internal application resources [apps/packaged/src/protocol.ts:1-166](), [apps/packaged/tests/protocol.test.ts:1-158]().

For details, see [Packaged Runtime & Sidecars](#11.2).

Sources: [apps/packaged/package.json:1-47](), [apps/packaged/src/sidecars.ts:1-205](), [apps/packaged/tests/sidecars.test.ts:1-166](), [apps/packaged/src/index.ts:1-172](), [apps/packaged/src/protocol.ts:1-166](), [apps/packaged/tests/protocol.test.ts:1-158]()

---

## 11.3 Terminal Shell Distribution

The `shells/terminal` package provides pnpm-free POSIX shell (`sh`) and PowerShell carrier scripts for headless and terminal-driven environments. These scripts verify pinned Node.js runtime carriers, inspect install manifests and cryptographic digests, evaluate scene contracts, and unpack offline release archives.

For details, see [Terminal Shell Distribution](#11.3).

Sources: [apps/packaged/package.json:1-47]()

---

## Supporting Infrastructure & Protocol Mapping

The desktop and packaged applications rely on a shared ecosystem of supporting packages (`@open-design/host`, `@open-design/sidecar`, `@open-design/platform`, `@open-design/download`, `@open-design/launcher-proto`) to negotiate IPC boundaries and cross-process data flows.

```mermaid
graph LR
    sub-codespace["Code Entity Space"]
      hostProtocol["@open-design/host (packages/host)"]
      sidecarEngine["@open-design/sidecar (packages/sidecar)"]
      platformTools["@open-design/platform (packages/platform)"]
      downloadMgr["@open-design/download (packages/download)"]
      launcherProto["@open-design/launcher-proto (packages/launcher-proto)"]

    desktopApp["apps/desktop/src/main/runtime.ts"] --> hostProtocol
    packagedApp["apps/packaged/src/sidecars.ts"] --> sidecarEngine
    packagedApp --> platformTools
    desktopUpdater["apps/desktop/src/main/updater.ts"] --> downloadMgr
    desktopUpdater --> launcherProto
    packagedAppEntry["apps/packaged/src/index.ts"] --> launcherProto

    click hostProtocol "https://github.com/nexu-io/open-design"
    click sidecarEngine "https://github.com/nexu-io/open-design"
    click platformTools "https://github.com/nexu-io/open-design"
    click downloadMgr "https://github.com/nexu-io/open-design"
    click launcherProto "https://github.com/nexu-io/open-design"
```

Sources: [packages/host/package.json:1-43](), [apps/desktop/src/main/runtime.ts:1-174](), [apps/desktop/src/main/updater.ts:1-214](), [apps/packaged/src/sidecars.ts:1-205](), [packages/download/package.json:1-34](), [apps/packaged/src/index.ts:1-172]()

---

# Page: Electron Main Process & Updater

# Electron Main Process & Updater

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/tests/assemble-example-title-patterns.test.ts](apps/daemon/tests/assemble-example-title-patterns.test.ts)
- [apps/daemon/tests/update-lifecycle-observations.test.ts](apps/daemon/tests/update-lifecycle-observations.test.ts)
- [apps/desktop/src/main/artifact-export.ts](apps/desktop/src/main/artifact-export.ts)
- [apps/desktop/src/main/deck-capture.ts](apps/desktop/src/main/deck-capture.ts)
- [apps/desktop/src/main/index.ts](apps/desktop/src/main/index.ts)
- [apps/desktop/src/main/pdf-export.ts](apps/desktop/src/main/pdf-export.ts)
- [apps/desktop/src/main/preload.cts](apps/desktop/src/main/preload.cts)
- [apps/desktop/src/main/runtime.ts](apps/desktop/src/main/runtime.ts)
- [apps/desktop/src/main/updater.ts](apps/desktop/src/main/updater.ts)
- [apps/desktop/tests/main/artifact-document-load-bound.test.ts](apps/desktop/tests/main/artifact-document-load-bound.test.ts)
- [apps/desktop/tests/main/base-href-precedence.test.ts](apps/desktop/tests/main/base-href-precedence.test.ts)
- [apps/desktop/tests/main/export-title-replacement-patterns.test.ts](apps/desktop/tests/main/export-title-replacement-patterns.test.ts)
- [apps/desktop/tests/main/pptx-cjk-typeface.test.ts](apps/desktop/tests/main/pptx-cjk-typeface.test.ts)
- [apps/desktop/tests/main/pptx-editable-fidelity.test.ts](apps/desktop/tests/main/pptx-editable-fidelity.test.ts)
- [apps/desktop/tests/main/pptx-layered-background.test.ts](apps/desktop/tests/main/pptx-layered-background.test.ts)
- [apps/desktop/tests/main/preload-host-boundary.test.ts](apps/desktop/tests/main/preload-host-boundary.test.ts)
- [apps/desktop/tests/main/save-print-ready-document-as-pdf.test.ts](apps/desktop/tests/main/save-print-ready-document-as-pdf.test.ts)
- [apps/desktop/tests/main/scroll-stitch-geometry.test.ts](apps/desktop/tests/main/scroll-stitch-geometry.test.ts)
- [apps/desktop/tests/main/shutdown.test.ts](apps/desktop/tests/main/shutdown.test.ts)
- [apps/desktop/tests/main/updater-host-boundary.test.ts](apps/desktop/tests/main/updater-host-boundary.test.ts)
- [apps/desktop/tests/main/updater.test.ts](apps/desktop/tests/main/updater.test.ts)
- [apps/packaged/src/index.ts](apps/packaged/src/index.ts)
- [apps/packaged/src/launcher-after-quit.ts](apps/packaged/src/launcher-after-quit.ts)
- [apps/packaged/src/payload-desktop-launch.ts](apps/packaged/src/payload-desktop-launch.ts)
- [apps/packaged/src/prewarm.ts](apps/packaged/src/prewarm.ts)
- [apps/packaged/src/protocol.ts](apps/packaged/src/protocol.ts)
- [apps/packaged/src/sidecars.ts](apps/packaged/src/sidecars.ts)
- [apps/packaged/src/workspace-team.ts](apps/packaged/src/workspace-team.ts)
- [apps/packaged/tests/entry-handoff.test.ts](apps/packaged/tests/entry-handoff.test.ts)
- [apps/packaged/tests/launcher-after-quit.test.ts](apps/packaged/tests/launcher-after-quit.test.ts)
- [apps/packaged/tests/payload-desktop-launch.test.ts](apps/packaged/tests/payload-desktop-launch.test.ts)
- [apps/packaged/tests/prewarm.test.ts](apps/packaged/tests/prewarm.test.ts)
- [apps/packaged/tests/protocol.test.ts](apps/packaged/tests/protocol.test.ts)
- [apps/packaged/tests/sidecars.test.ts](apps/packaged/tests/sidecars.test.ts)
- [apps/packaged/tests/workspace-team.test.ts](apps/packaged/tests/workspace-team.test.ts)
- [apps/web/src/analytics/export-error-code.ts](apps/web/src/analytics/export-error-code.ts)
- [apps/web/src/components/NewProjectModal.tsx](apps/web/src/components/NewProjectModal.tsx)
- [apps/web/src/components/UpdaterPopup.tsx](apps/web/src/components/UpdaterPopup.tsx)
- [apps/web/src/lib/updater.ts](apps/web/src/lib/updater.ts)
- [apps/web/src/runtime/exports.ts](apps/web/src/runtime/exports.ts)
- [apps/web/src/styles/home/new-project-modal.css](apps/web/src/styles/home/new-project-modal.css)
- [apps/web/tests/analytics/export-error-code.test.ts](apps/web/tests/analytics/export-error-code.test.ts)
- [apps/web/tests/components/NewProjectModal.test.tsx](apps/web/tests/components/NewProjectModal.test.tsx)
- [apps/web/tests/components/UpdaterPopup.test.tsx](apps/web/tests/components/UpdaterPopup.test.tsx)
- [apps/web/tests/lib/updater.test.ts](apps/web/tests/lib/updater.test.ts)
- [apps/web/tests/runtime/exports.test.ts](apps/web/tests/runtime/exports.test.ts)
- [docs/observability/update-lifecycle.md](docs/observability/update-lifecycle.md)
- [docs/testing/updater-lifecycle.md](docs/testing/updater-lifecycle.md)
- [packages/contracts/src/analytics/update-lifecycle.ts](packages/contracts/src/analytics/update-lifecycle.ts)
- [packages/contracts/tests/analytics-update-lifecycle.test.ts](packages/contracts/tests/analytics-update-lifecycle.test.ts)
- [packages/host/src/actions.ts](packages/host/src/actions.ts)
- [packages/host/src/detection.ts](packages/host/src/detection.ts)
- [packages/host/src/index.ts](packages/host/src/index.ts)
- [packages/host/src/normalize.ts](packages/host/src/normalize.ts)
- [packages/host/src/protocol.ts](packages/host/src/protocol.ts)
- [packages/host/src/testing.ts](packages/host/src/testing.ts)
- [packages/host/tests/index.test.ts](packages/host/tests/index.test.ts)
- [tools/serve/src/index.ts](tools/serve/src/index.ts)
- [tools/serve/src/updater-fixture.ts](tools/serve/src/updater-fixture.ts)
- [tools/serve/tests/updater-fixture.test.ts](tools/serve/tests/updater-fixture.test.ts)

</details>



## Purpose and Scope

This page documents the architecture and implementation of the desktop Electron main process (`apps/desktop/src/main/`) and its associated update, export, and runtime systems in the Open Design codebase. The main process handles native window lifecycle management, Chromium security policies, the IPC preload bridge (`__od__`), splash screen bootstrap with embedded video, background auto-updater checks and release application via `UpdaterPopup`, headless deck capture, PDF/PPTX document generation, invite deep link handling, and process-level uncaught exception filtering.

Sources: [apps/desktop/src/main/index.ts:1-1113](), [apps/desktop/src/main/runtime.ts:1-174]()

---

## 1. Runtime Bootstrap, Window Chrome & Preload Bridge

The desktop application initializes in `apps/desktop/src/main/index.ts` [apps/desktop/src/main/index.ts:1-1113]() and `apps/desktop/src/main/runtime.ts` [apps/desktop/src/main/runtime.ts:1-174](). Before Electron emits `ready`, the main process applies performance and localization switches, including lifting Chromium's 6-connection socket cap via `--ignore-connections-limit` to prevent deadlocks during long-lived SSE streaming [apps/desktop/src/main/index.ts:134-157](). It also disables overscroll effects on non-root scrollers to address a Chromium bug [apps/desktop/src/main/index.ts:161-173]().

The preload bridge (`apps/desktop/src/main/preload.cts`) exposes a secure IPC interface (`__od__`) to the React frontend, allowing renderer processes to invoke privileged host actions without exposing full Node.js bindings.

```mermaid
graph TD
  subcode["Natural Language Space"]
    A["Electron Application Boot"] --> B["Chromium Switch Configuration"]
    B --> C["Main Window Creation"]
    C --> D["Preload Bridge Injection"]
  end

  subcode2["Code Entity Space"]
    E["app.whenReady() apps/desktop/src/main/index.ts"] --> F["applyLoopbackConnectionLimitSwitch() apps/desktop/src/main/index.ts"]
    F --> G["applyOsLocaleSwitch() apps/desktop/src/main/index.ts"]
    G --> H["app.commandLine.appendSwitch('disable-features', ...) apps/desktop/src/main/index.ts"]
    H --> I["createDesktopRuntime() apps/desktop/src/main/runtime.ts"]
    I --> J["preload.cts WebPreferences"]
  end

  A -.-> E
  B -.-> F
  B -.-> G
  B -.-> H
  C -.-> I
  D -.-> J
```
*Diagram 1: Natural Language Bootstrap Mapped to Code Entities.*

Sources: [apps/desktop/src/main/index.ts:134-157](), [apps/desktop/src/main/index.ts:161-173](), [apps/desktop/src/main/runtime.ts:1-174]()

---

## 2. Splash Video & Boot Sequence

To mask cold-start latency of the local daemon and sidecar processes, the main process renders a splash window carrying an embedded webm video data URL defined in `apps/desktop/src/main/splash-video.ts` [apps/desktop/src/main/splash-video.ts:1-1]() (`SPLASH_VIDEO_DATA_URL`).

The splash lifecycle stages are tracked via `registerSplashStageTracking()` and updated through `setSplashStage()` [apps/desktop/src/main/index.ts:84-86](), progressing from initial binary launch through sidecar initialization to mainWindow display.

Sources: [apps/desktop/src/main/index.ts:84-86](), [apps/desktop/src/main/splash-video.ts:1-1]()

---

## 3. Auto-Updater Engine & UI Integration

The auto-updater engine (`apps/desktop/src/main/updater.ts` [apps/desktop/src/main/updater.ts:1-211](), built with `@open-design/download` and `@open-design/launcher-proto`) manages background release discovery, staged downloading, payload extraction, and deferred relaunch via `createDesktopUpdater()` [apps/desktop/src/main/updater.ts:164-176](). The `DesktopUpdater` interface defines methods like `checkForUpdates()`, `downloadUpdate()`, and `installUpdate()` [apps/desktop/src/main/updater.ts:165-170]().

User-facing update states are surfaced via the React component `UpdaterPopup` (`apps/web/src/components/UpdaterPopup.tsx` [apps/web/src/components/UpdaterPopup.tsx:1-1]()) which interacts with update status snapshots and action dispatchers. The `recordIncomingUpdateLifecycle` function [apps/desktop/src/main/index.ts:1-2]() and `UpdateLifecycleObservation` type [packages/contracts/src/analytics/update-lifecycle.ts:1-1]() are used for telemetry.

```mermaid
graph TD
  subcode["Natural Language Space"]
    A["Update Check & Feed Discovery"] --> B["Staged Artifact Download"]
    B --> C["Preflight Restart Safety Check"]
    C --> D["Deferred Relaunch & Payload Activation"]
    D --> E["Telemetry Recording"]
  end

  subcode2["Code Entity Space"]
    F["checkForUpdates() apps/desktop/src/main/updater.ts"] --> G["downloadUpdate() apps/desktop/src/main/updater.ts"]
    G --> H["checkUpdateRestartSafety() apps/desktop/src/main/update-preflight.ts"]
    H --> I["launchPayloadAppAfterQuit() apps/desktop/src/main/updater/deferred-launch.ts"]
    I --> J["recordIncomingUpdateLifecycle() apps/desktop/src/main/index.ts"]
  end

  A -.-> F
  B -.-> G
  C -.-> H
  D -.-> I
  E -.-> J
```
*Diagram 2: Auto-Updater Lifecycle Mapped to Code Entities.*

Sources: [apps/desktop/src/main/updater.ts:1-211](), [apps/desktop/src/main/updater.ts:164-176](), [apps/desktop/src/main/updater.ts:165-170](), [apps/web/src/components/UpdaterPopup.tsx:1-1](), [apps/desktop/src/main/index.ts:1-2](), [packages/contracts/src/analytics/update-lifecycle.ts:1-1]()

---

## 4. Export Pipeline: Deck Capture, PDF & PPTX

Desktop export routines allow high-fidelity generation of slide decks, PDF documents, and editable PowerPoint files without launching external CLI tools.

- **Deck Capture (`apps/desktop/src/main/deck-capture.ts` [apps/desktop/src/main/deck-capture.ts:1-156]())**: Renders slides off-screen or via active window capture, leveraging `loadDomToPptxBundle()` and `readDomToPptxBundleFile()` to inject the vendored `dom-to-pptx` UMD bundle into the DOM for direct conversion into `.pptx` archives [apps/desktop/src/main/deck-capture.ts:25-58](). The `renderDeckSlides` function [apps/desktop/src/main/runtime.ts:35-35]() orchestrates this process.
- **PDF Export (`apps/desktop/src/main/pdf-export.ts` [apps/desktop/src/main/pdf-export.ts:1-1]())**: Implements `exportPdfFromHtml()` and `savePrintReadyDocumentAsPdf()` using Electron's native `webContents.printToPDF()` mechanism [apps/desktop/src/main/runtime.ts:39-43](). The `createElectronPdfTarget` function [apps/desktop/src/main/runtime.ts:41-41]() prepares the target for PDF generation.
- **Artifact Export (`apps/desktop/src/main/artifact-export.js` [apps/desktop/src/main/runtime.ts:39-39]())**: Provides a general mechanism for exporting artifacts, used by `exportArtifactFromHtml` [apps/desktop/src/main/runtime.ts:39-39]().

Sources: [apps/desktop/src/main/runtime.ts:35-43](), [apps/desktop/src/main/deck-capture.ts:1-156](), [apps/desktop/src/main/deck-capture.ts:25-58](), [apps/desktop/src/main/pdf-export.ts:1-1]()

---

## 5. Deep Links & Exception Handling

- **Invite Deep Links (`apps/desktop/src/main/invite-deeplink.ts` [apps/desktop/src/main/invite-deeplink.ts:1-1]())**: Registers custom `od://` protocol handlers to ingest workspace invitation links at runtime via `registerInviteDeeplink()` [apps/desktop/src/main/index.ts:43-43](), focusing the desktop window via `focusDesktopForDeeplink()` [apps/desktop/src/main/index.ts:44-44](). The `dispatchInviteDeeplink` function [apps/desktop/src/main/index.ts:42-42]() handles the actual dispatch.
- **Uncaught Exceptions (`apps/desktop/src/main/uncaught-exception.ts` [apps/desktop/src/main/uncaught-exception.ts:1-1]())**: Attaches process-level error filters via `attachDesktopProcessErrorFilter()` [apps/desktop/src/main/index.ts:52-52]() to intercept renderer and main process crashes, feed telemetry, and invoke `RendererCrashLoopBreaker` [apps/desktop/src/main/runtime.ts:46-46]() to prevent infinite restart storms. Crash reporting is set up with `setUpDesktopCrashReporter()` [apps/desktop/src/main/index.ts:45-45]() and GPU info is written via `writeDesktopGpuInfo()` [apps/desktop/src/main/index.ts:45-45]().

Sources: [apps/desktop/src/main/index.ts:42-52](), [apps/desktop/src/main/runtime.ts:46-46](), [apps/desktop/src/main/invite-deeplink.ts:1-1](), [apps/desktop/src/main/uncaught-exception.ts:1-1]()

---

# Page: Packaged Runtime & Sidecars

# Packaged Runtime & Sidecars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/desktop-auth.ts](apps/daemon/src/desktop-auth.ts)
- [apps/daemon/src/runtimes/defs/pi.ts](apps/daemon/src/runtimes/defs/pi.ts)
- [apps/daemon/src/sidecar/index.ts](apps/daemon/src/sidecar/index.ts)
- [apps/daemon/src/sidecar/parent-monitor-gate.ts](apps/daemon/src/sidecar/parent-monitor-gate.ts)
- [apps/daemon/src/sidecar/payload-desktop-handoff.ts](apps/daemon/src/sidecar/payload-desktop-handoff.ts)
- [apps/daemon/src/sidecar/server.ts](apps/daemon/src/sidecar/server.ts)
- [apps/daemon/tests/sidecar-server.test.ts](apps/daemon/tests/sidecar-server.test.ts)
- [apps/daemon/tests/sidecar-startup.test.ts](apps/daemon/tests/sidecar-startup.test.ts)
- [apps/daemon/tests/sidecar-status-snapshot.test.ts](apps/daemon/tests/sidecar-status-snapshot.test.ts)
- [apps/daemon/tests/sidecar/payload-desktop-handoff-6074-regression.test.ts](apps/daemon/tests/sidecar/payload-desktop-handoff-6074-regression.test.ts)
- [apps/daemon/tests/sidecar/payload-desktop-handoff.test.ts](apps/daemon/tests/sidecar/payload-desktop-handoff.test.ts)
- [apps/desktop/src/main/external-show.ts](apps/desktop/src/main/external-show.ts)
- [apps/desktop/tests/main/external-show.test.ts](apps/desktop/tests/main/external-show.test.ts)
- [apps/packaged/package.json](apps/packaged/package.json)
- [apps/packaged/src/obsolete-installed-outer.ts](apps/packaged/src/obsolete-installed-outer.ts)
- [apps/packaged/src/startup-telemetry.ts](apps/packaged/src/startup-telemetry.ts)
- [apps/packaged/tests/obsolete-installed-outer.test.ts](apps/packaged/tests/obsolete-installed-outer.test.ts)
- [apps/packaged/tests/startup-telemetry.test.ts](apps/packaged/tests/startup-telemetry.test.ts)
- [docs/adr/0001-centralize-daemon-startup.md](docs/adr/0001-centralize-daemon-startup.md)
- [mise.toml](mise.toml)
- [packages/platform/src/command.ts](packages/platform/src/command.ts)
- [packages/platform/src/fs.ts](packages/platform/src/fs.ts)
- [packages/platform/src/http.ts](packages/platform/src/http.ts)
- [packages/platform/src/index.ts](packages/platform/src/index.ts)
- [packages/platform/src/process.ts](packages/platform/src/process.ts)
- [packages/platform/src/proxy-env.ts](packages/platform/src/proxy-env.ts)
- [packages/platform/src/toolchain.ts](packages/platform/src/toolchain.ts)
- [packages/platform/tests/index.test.ts](packages/platform/tests/index.test.ts)
- [packages/platform/tests/process-tree.test.ts](packages/platform/tests/process-tree.test.ts)
- [packages/sidecar-proto/src/index.ts](packages/sidecar-proto/src/index.ts)
- [packages/sidecar-proto/tests/index.test.ts](packages/sidecar-proto/tests/index.test.ts)
- [packages/sidecar/src/index.ts](packages/sidecar/src/index.ts)

</details>



This document covers the technical architecture of the packaged runtime and sidecar orchestration layers under `apps/packaged/`, `packages/sidecar-proto/`, `packages/sidecar/`, and `packages/platform/`. It details protocol handling for the custom `od://` URI scheme, process supervision, fault isolation, error recovery for network stack exceptions, convergence APIs, and toolchain bin discovery under stripped GUI PATH environments.

---

## 1. Architecture & Core Components

The packaged execution model separates the desktop UI, core daemon, and proxy routing layers into cooperating sidecar processes communicating via local HTTP/IPC primitives.

*   `apps/packaged/`: Implements the Electron main process entry, custom protocol proxying (`protocol.ts`), and structured file logging with crash isolation (`logging.ts`). It also handles startup telemetry (`startup-telemetry.ts`) for critical failures before the daemon is fully operational.
*   `packages/sidecar-proto/`: Defines shared communication contracts, environment variables (`SIDECAR_ENV`), message types (`SIDECAR_MESSAGES`), and status snapshot types (`DaemonStatusSnapshot`, `DesktopStatusSnapshot`).
*   `apps/daemon/src/sidecar/server.ts`: Hosts the daemon-sidecar orchestration server (`startDaemonSidecar`) and bridges daemon actions with desktop capabilities.
*   `packages/platform/src/toolchain.ts`: Supplies robust user-level CLI toolchain discovery (`wellKnownUserToolchainBins`) for GUI-launched processes inheriting minimal environment paths.
*   `packages/platform/src/process.ts`: Provides OS process lifecycle and stamp primitives, including spawning, liveness checks, process tree enumeration, and graceful termination with escalation.

Sources: [apps/packaged/src/protocol.ts:1-38](), [apps/packaged/src/logging.ts:1-16](), [apps/packaged/src/startup-telemetry.ts:1-10](), [packages/sidecar-proto/src/index.ts:26-38](), [apps/daemon/src/sidecar/server.ts:46-51](), [packages/platform/src/toolchain.ts:62-68](), [packages/platform/src/process.ts:1-12]()

---

## 2. Protocol Handling & `od://` Scheme

The Electron packaged build registers `od://` as a privileged protocol scheme to serve the web application frontend and proxy all sub-requests through the local web sidecar [apps/packaged/src/protocol.ts:27-38]().

### Scheme Registration & Proxy Flow

The main process registers `od://` with standard, secure, corsEnabled, and supportFetchAPI privileges [apps/packaged/src/protocol.ts:27-38](). Incoming requests to `od://app/*` are rewritten onto the active web sidecar endpoint via `toWebRuntimeUrl()` [apps/packaged/src/protocol.ts:51-64]().

```mermaid
graph TD
    subgraph "Natural Language Space: Electron Renderer"
        A["Renderer Process Request"]
    end
    subgraph "Code Entity Space: apps/packaged/src/protocol.ts"
        B["protocol.registerSchemesAsPrivileged"] --> C["handleOdRequest"]
        C --> D["toWebRuntimeUrl"]
        D --> E["net.fetch"]
        E --> F["isLocalResourceExhaustionError"]
    end
    A --> B
    E -->|Upstream Failure| F
    F -->|Resource Exhaustion| G["Return 502 / Abort Retries"]
```
*Sources: [apps/packaged/src/protocol.ts:27-107]()*

### Upstream Resilience & Resource Exhaustion Guards

Network requests dispatched via `net.fetch` are protected against transient socket errors. However, to prevent amplification loops when the local operating system exhausts sockets or file descriptors, the proxy checks `isLocalResourceExhaustionError()` [apps/packaged/src/protocol.ts:74-107]().

*   **Whitelist Verification:** Recognizes token strings such as `ERR_INSUFFICIENT_RESOURCES`, `EMFILE`, `ENFILE`, `EADDRNOTAVAIL`, and `ENOBUFS` in both `Error.code` and message strings [apps/packaged/src/protocol.ts:74-107]().
*   **Single Attempt Enforcement:** If local resource exhaustion is detected, automatic retries are bypassed to avoid compounding socket starvation [apps/packaged/src/protocol.ts:101-107]().
*   **Header Sanitization:** Removes stale `content-encoding`, `content-length`, and `transfer-encoding` headers from decoded responses to prevent Chromium renderer decompression failures on asset loads (e.g., custom fonts) [apps/packaged/tests/protocol.test.ts:85-105]().

Sources: [apps/packaged/src/protocol.ts:74-107](), [apps/packaged/tests/protocol.test.ts:69-105]()

---

## 3. Process Supervision, Logging & Fault Isolation

Packaged desktop execution isolates background processes and intercepts uncaught exceptions to prevent native crashing dialogs when encountering harmless OS-level network restrictions [apps/packaged/src/logging.ts:59-115]().

### Harmless Socket Option Filtering

Certain macOS and VPN configurations refuse IP_TOS marking on outbound sockets, causing Node's `undici` networking layer to throw `setTypeOfService EINVAL` during socket setup [apps/packaged/src/logging.ts:34-39](). Because this marking failure does not impair connectivity, the packaged logger intercepts and filters these exceptions via `isHarmlessSocketOptionError()` [apps/packaged/src/logging.ts:59-75]().

```mermaid
graph TD
    subgraph "Natural Language Space: Uncaught Exception Handler"
        A["Node Process Throws Error"]
    end
    subgraph "Code Entity Space: apps/packaged/src/logging.ts"
        A --> B["createFatalUncaughtExceptionHandler"]
        B --> C["isHarmlessSocketOptionError"]
        C -->|Matches setTypeOfService EINVAL| D["Log Warn & Swallow"]
        C -->|Real Exception| E["Log Error & Remove Listener"]
        E --> F["setImmediate Rethrow"]
    end
```
*Sources: [apps/packaged/src/logging.ts:59-115]()*

### Fatal Exception Escalation

For non-harmless exceptions or unhandled rejections, `createFatalUncaughtExceptionHandler` and `createFatalUnhandledRejectionHandler` log the error, unregister the listener to prevent infinite recursion, and re-throw the error via `setImmediate` to invoke Node's default crash report pipeline [apps/packaged/src/logging.ts:100-147]().

Sources: [apps/packaged/src/logging.ts:59-147](), [apps/packaged/tests/logging.test.ts:74-144]()

### Startup Telemetry

The `apps/packaged/src/startup-telemetry.ts` module provides a mechanism to capture and report startup failures of the daemon or web sidecars directly from the main process. This is crucial because if the sidecars fail to start, they cannot emit their own telemetry.

Key aspects:
*   **Direct PostHog Capture:** Uses a fetch-based approach to send telemetry, avoiding reliance on the PostHog SDK or other dependencies that might fail during startup [apps/packaged/src/startup-telemetry.ts:17-19]().
*   **Zero Startup Side-Effects:** Invoked only when startup has already failed, ensuring it does not block or crash the exit path [apps/packaged/src/startup-telemetry.ts:13-15]().
*   **Consent & PII Scrubbing:** Adheres to the `captureSafety` policy for stability data, even for opted-out users. All paths and free-form text are scrubbed using `scrubUserPaths()` to remove sensitive user information [apps/packaged/src/startup-telemetry.ts:22-28]().
*   **Failure Classification:** `classifyStartupFailure()` categorizes errors into types like `daemon-start`, `web-start`, `path-access`, `status-timeout`, and `spawn-failed` based on error messages and log paths [apps/packaged/src/startup-telemetry.ts:128-131]().
*   **Log Tail Parsing:** `parseDaemonLogTail()` extracts specific error codes and missing modules (e.g., `ERR_MODULE_NOT_FOUND` for `better-sqlite3`) from daemon logs to provide granular insights into startup issues [apps/packaged/tests/startup-telemetry.test.ts:44-50]().

```mermaid
graph TD
    subgraph "Natural Language Space: Startup Failure"
        A["Daemon/Web Sidecar Fails to Start"]
    end
    subgraph "Code Entity Space: apps/packaged/src/startup-telemetry.ts"
        A --> B["main().catch(error)"]
        B --> C["classifyStartupFailure(error)"]
        C --> D{{"Failure Kind: daemon-start, web-start, status-timeout, etc."}}
        D --> E["parseDaemonLogTail(logPath)"]
        E --> F{{"Extract: errorCode, missingModule"}}
        F --> G["scrubUserPaths(error_message, error_stack, log_path)"]
        G --> H["captureStartupFailure(event_data)"]
        H --> I["fetch(PostHog_Endpoint)"]
        I --> J["Process Exits (exit(1))"]
    end
```
*Sources: [apps/packaged/src/startup-telemetry.ts:1-10](), [apps/packaged/src/startup-telemetry.ts:128-131](), [apps/packaged/tests/startup-telemetry.test.ts:44-50](), [apps/packaged/src/startup-telemetry.ts:22-28](), [apps/packaged/src/startup-telemetry.ts:17-19]()*

---

## 4. Convergence APIs & Sidecar Protocol

The packages `@open-design/sidecar-proto` and `@open-design/sidecar` establish shared environment parameters, message routes, and operational status snapshots [packages/sidecar-proto/src/index.ts:26-38]().

### Daemon Sidecar Server Bootstrap

The daemon sidecar server (`startDaemonSidecar`) initializes the HTTP runtime, wires desktop export hooks (such as PDF and frame rendering), and exposes control handles [apps/daemon/src/sidecar/server.ts:102-150]().

```mermaid
graph TD
    subgraph "Natural Language Space: Daemon Sidecar Initialization"
        A["CLI / Desktop Invokes Sidecar Boot"]
    end
    subgraph "Code Entity Space: apps/daemon/src/sidecar/server.ts"
        A --> B["startDaemonSidecar"]
        B --> C["startDaemonRuntime"]
        C --> D["withCurrentDesktopAuthGate"]
        D --> E["DaemonStatusSnapshot Output"]
    end
```
*Sources: [apps/daemon/src/sidecar/server.ts:38-40](), [apps/daemon/src/sidecar/server.ts:102-165]()*

### Dynamic Desktop Auth Gate & Token Minting

Status snapshots evaluate `isDesktopAuthGateActive()` dynamically on each request through `withCurrentDesktopAuthGate()` rather than relying solely on startup values, ensuring correct state synchronization during early process bootstrapping [apps/daemon/src/sidecar/server.ts:38-40](). Additionally, `mintImportTokenForCli()` generates temporary access tokens for secure CLI-to-desktop folder import handoffs [apps/daemon/src/sidecar/server.ts:75-100]().

The `packages/sidecar-proto` defines constants for application keys (`APP_KEYS`), sidecar modes (`SIDECAR_MODES`), sources (`SIDECAR_SOURCES`), and environment variables (`SIDECAR_ENV`) used for process stamping and identification [packages/sidecar-proto/src/index.ts:3-38](). It also specifies the `MCP_BOOTSTRAP_CONTRACT` for managed daemon bootstrap and discovery [packages/sidecar-proto/src/index.ts:41-55]().

The `packages/sidecar` module provides the core APIs for sidecar operations, including `launchSidecar`, `stopSidecar`, `convergeSidecarLaunch`, and `invokeSidecar` [packages/sidecar/src/index.ts:70-85](). It also defines `SidecarStamp` for process identification and `SidecarLifecycleLock` for ensuring exclusive access during critical operations [packages/sidecar/src/index.ts:47-57]().

Sources: [packages/sidecar-proto/src/index.ts:159-177](), [apps/daemon/src/sidecar/server.ts:38-100](), [packages/sidecar-proto/src/index.ts:3-55](), [packages/sidecar/src/index.ts:70-85](), [packages/sidecar/src/index.ts:47-57]()

---

## 5. Toolchain Discovery & Platform Environment

GUI-launched applications (such as macOS `.app` bundles or Linux `.desktop` entries) inherit minimal `PATH` environments from session supervisors like `launchd`, failing to detect user-installed CLI binaries (`npm i -g`, `pnpm`, `volta`, `asdf`, `mise`) [packages/platform/src/toolchain.ts:43-51]().

### `wellKnownUserToolchainBins()`

The `@open-design/platform` toolchain module provides `wellKnownUserToolchainBins()`, which computes an ordered list of candidate toolchain bin directories to prepend to process search paths [packages/platform/src/toolchain.ts:62-68]().

*   **Explicit npm Prefixes:** Reads `$NPM_CONFIG_PREFIX` or `$npm_config_prefix` from user environments [packages/platform/src/toolchain.ts:92-108]().
*   **Ecosystem Toolchains:** Resolves candidate paths for `VP_HOME`, `~/.local/bin`, `~/.bun/bin`, `~/.volta/bin`, `~/.asdf/shims`, `Library/pnpm`, and cargo bins [packages/platform/src/toolchain.ts:73-138]().
*   **Platform-Specific Paths:** Automatically includes Windows AppData roaming npm paths or POSIX system utility paths depending on `process.platform` [packages/platform/src/toolchain.ts:66-116]().

Sources: [packages/platform/src/toolchain.ts:1-138](), [packages/platform/tests/index.test.ts:156-178]()

### Process Management Utilities

The `@open-design/platform/src/process.ts` module offers robust utilities for managing OS processes:
*   **Process Stamping:** `createProcessStampArgs()` serializes process metadata into CLI arguments, and `readProcessStampFromCommand()` decodes them, enabling identification and matching of processes [packages/platform/src/process.ts:139-150](), [packages/platform/src/process.ts:178-181]().
*   **Process Snapshots:** `captureProcessSnapshot()` and `listProcessSnapshots()` retrieve detailed information about running processes, including PID, PPID, command line, and start time [packages/platform/src/process.ts:45-56]().
*   **Process Tree Management:** `collectProcessTreePids()` walks process trees to identify all descendants of a given root PID, useful for ensuring complete termination [packages/platform/src/process.ts:45-56](), [packages/platform/tests/process-tree.test.ts:37-54]().
*   **Process Termination:** `stopProcesses()` gracefully terminates processes using SIGTERM, escalating to SIGKILL if they do not respond within a configurable grace period [packages/platform/src/process.ts:71-84](), [packages/platform/tests/process-tree.test.ts:171-184]().
*   **Executable Path Matching:** `processCommandExactlyRunsExecutable()` accurately determines if a process command line exactly matches a given executable path, handling platform-specific nuances like Windows quoted paths and case insensitivity [packages/platform/src/process.ts:102-115](), [packages/platform/tests/process-tree.test.ts:130-169]().

```mermaid
graph TD
    subgraph "Code Entity Space: packages/platform/src/process.ts"
        A["createProcessStampArgs(stamp, contract)"] --> B["--flag=value CLI Args"]
        C["readProcessStampFromCommand(command, contract)"] --> D["Decoded Process Stamp"]
        E["captureProcessSnapshot()"] --> F["ProcessSnapshot[]"]
        F --> G["collectProcessTreePids(snapshots, roots)"]
        G --> H["PID Tree (descending)"]
        I["stopProcesses(pids, options)"] --> J["SIGTERM"]
        J --> K{{"Grace Period Expired?"}}
        K -- Yes --> L["SIGKILL"]
        K -- No --> M["Process Exits"]
        N["processCommandExactlyRunsExecutable(command, executable, platform)"] --> O{{"Exact Match (case-insensitive for Win)"}}
    end
```
*Sources: [packages/platform/src/process.ts:139-150](), [packages/platform/src/process.ts:178-181](), [packages/platform/src/process.ts:45-56](), [packages/platform/tests/process-tree.test.ts:37-54](), [packages/platform/src/process.ts:71-84](), [packages/platform/tests/process-tree.test.ts:171-184](), [packages/platform/src/process.ts:102-115](), [packages/platform/tests/process-tree.test.ts:130-169]()*

---

# Page: Terminal Shell Distribution

# Terminal Shell Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/release/cache/win.ps1](.github/scripts/release/cache/win.ps1)
- [apps/packaged/src/errors.ts](apps/packaged/src/errors.ts)
- [apps/packaged/src/headless.ts](apps/packaged/src/headless.ts)
- [apps/packaged/src/launch.ts](apps/packaged/src/launch.ts)
- [apps/packaged/src/paths.ts](apps/packaged/src/paths.ts)
- [apps/packaged/tests/launch.test.ts](apps/packaged/tests/launch.test.ts)
- [apps/packaged/tests/paths.test.ts](apps/packaged/tests/paths.test.ts)
- [packages/download/package.json](packages/download/package.json)
- [packages/sidecar/src/paths.ts](packages/sidecar/src/paths.ts)
- [packages/sidecar/tests/index.test.ts](packages/sidecar/tests/index.test.ts)
- [tools/AGENTS.md](tools/AGENTS.md)
- [tools/pack/AGENTS.md](tools/pack/AGENTS.md)
- [tools/pack/README.md](tools/pack/README.md)
- [tools/pack/resources/linux/open-design.desktop.template](tools/pack/resources/linux/open-design.desktop.template)
- [tools/pack/src/index.ts](tools/pack/src/index.ts)
- [tools/pack/src/linux.ts](tools/pack/src/linux.ts)
- [tools/pack/src/mac/manifest.ts](tools/pack/src/mac/manifest.ts)
- [tools/pack/src/win/manifest.ts](tools/pack/src/win/manifest.ts)
- [tools/pack/tests/linux.test.ts](tools/pack/tests/linux.test.ts)

</details>



## Purpose and Scope

The terminal shell distribution subsystem (`shells/terminal/`) provides pnpm-free POSIX shell (`sh`) and PowerShell (`ps1`) carriers designed to bootstrap Open Design environments on target hosts without requiring pre-installed global package managers or complex build toolchains. Working in conjunction with `@open-design/platform` (`[packages/platform/src/index.ts:1-75]()`), these carriers verify pinned Node runtime versions (`[packages/download/package.json:32-33]()`), discover user-level toolchain binaries (`[packages/platform/src/toolchain.ts:62-138]()`), execute atomic filesystem operations (`[packages/platform/src/fs.ts:78-117]()`), and generate install-manifest identity digests alongside scene/distribution contract request-receipt JSON artifacts for offline archive releases.

Sources: `[packages/download/package.json:32-33](), [packages/platform/src/fs.ts:78-117](), [packages/platform/src/index.ts:1-75](), [packages/platform/src/toolchain.ts:62-138]()`

---

## POSIX `sh` and PowerShell Carriers

The terminal distribution package relies on lightweight POSIX shell and PowerShell scripts that avoid external dependencies like global `pnpm` or `npm`. When invoked, these carriers resolve execution paths by leveraging cross-platform command invocation contracts (`[packages/platform/src/command.ts:85-120]()`). 

On Windows environments, command execution parameters are routed through `cmd.exe` shims with `windowsVerbatimArguments` enabled to prevent path splitting and percent-expansion vulnerabilities (`[packages/platform/src/command.ts:65-72]()`). For package manager re-entry, the subsystem inspects `npm_execpath` or falls back to Corepack-managed execution (`[packages/platform/src/command.ts:102-120]()`), ensuring that environments without an explicit global `pnpm` binary still execute repository-pinned scripts.

```mermaid
title "Carrier Command Invocations and Toolchain Mapping"
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Shell Carrier Startup"] --> B["Command Request Resolution"]
        B --> C["Toolchain Bin Search"]
    end

    subgraph CodeEntity["Code Entity Space"]
        B --> D["createCommandInvocation @ packages/platform/src/command.ts:85-90"]
        B --> E["createPackageManagerInvocation @ packages/platform/src/command.ts:102-120"]
        C --> F["wellKnownUserToolchainBins @ packages/platform/src/toolchain.ts:62-138"]
        D --> G["buildCmdShimInvocation @ packages/platform/src/command.ts:65-72"]
    end

    style NaturalLanguage fill:none,stroke:#000,stroke-width:1px
    style CodeEntity fill:none,stroke:#000,stroke-width:1px
```

Sources: `[packages/platform/src/command.ts:65-120](), [packages/platform/src/toolchain.ts:62-138]()`

---

## Pinned Node Carrier Verification and Toolchain Discovery

To guarantee execution consistency, shell carriers verify that the host runs a compatible Node runtime (pinned to Node `~24` as declared in `[packages/download/package.json:32-33]()`). Because GUI-launched daemons and isolated terminal shells frequently inherit stripped system `PATH` variables, the platform toolchain discovery module (`[packages/platform/src/toolchain.ts:62-138]()`) systematically probes user-level install locations.

The discovery function evaluates environment overrides (`VP_HOME`, `NPM_CONFIG_PREFIX`, `npm_config_prefix`) and conventional user bin paths (`~/.local/bin`, `~/.vite-plus/bin`, `~/.bun/bin`, `~/.volta/bin`, `~/.asdf/shims`, `Library/pnpm`, `~/.cargo/bin`, `~/.npm-global/bin`) to construct an ordered search path (`[packages/platform/src/toolchain.ts:62-138]`). This ensures that user-installed toolchains are correctly discovered even under restrictive container or desktop execution contexts.

The `tools/pack` module also explicitly manages the Node.js runtime for containerized builds. When building within a Docker container, `tools/pack` downloads a standalone `pnpm` binary that bundles its own Node runtime (`[tools/pack/src/linux.ts:148-155]()`). This `pnpm` binary is then used to install a pinned Node version into a dedicated `PNPM_HOME` directory (`[tools/pack/src/linux.ts:155]()`), ensuring that root lifecycle scripts and the `tools-pack` CLI execute with a known, explicit Node entrypoint, independent of the container's base image (`[tools/pack/src/linux.ts:155]()`). The containerized build environment sets `CONTAINER_NODE_VERSION` to `24.14.1` (`[tools/pack/src/linux.ts:49]()`).

Sources: `[packages/download/package.json:32-33](), [packages/platform/src/toolchain.ts:62-138](), [tools/pack/src/linux.ts:49](), [tools/pack/src/linux.ts:148-155]()`

---

## Install-Manifest Identity, Digests, and Request-Receipt Contracts

Terminal shell distributions utilize install-manifest identity records and cryptographic digests to verify archive integrity before execution. During staging and release packing, the daemon and CLI workflows record deployment metadata into scene and distribution contracts.

Receipt JSON files capture execution state, timestamp tokens, runtime environment parameters, and artifact hashes. Filesystem manipulations during this process enforce atomic copies using destination-local temporary files (`[packages/platform/src/fs.ts:101-117]()`) and secure containment checks (`[packages/platform/src/fs.ts:52-57]()`) to prevent path traversal breakouts or partial writes during archive extraction.

The `tools-pack` CLI includes a `verify-runtime` command (`[tools/pack/src/index.ts:117-126]()`) which verifies the identity of installed `Vela` and `OpenCode` against a release manifest. This command takes arguments for the installed package `Resources` directory, the release platform manifest JSON, and the expected versions of `Vela` and `OpenCode` (`[tools/pack/src/index.ts:118-123]()`). The verification logic is implemented in `runtime-verification.js` (`[tools/pack/src/index.ts:124]()`).

```mermaid
title "Terminal Shell Bootstrapping and Verification Workflow"
graph TD
    Start["User Executes sh / ps1 Carrier"] --> Probe["Probe wellKnownUserToolchainBins @ packages/platform/src/toolchain.ts:62"]
    Probe --> VerifyNode["Verify Node ~24 Runtime @ packages/download/package.json:32"]
    VerifyNode --> CheckEnv["Merge Proxy-Aware Env @ packages/platform/src/proxy-env.ts:79"]
    CheckEnv --> AtomicStage["Atomic File Extraction @ packages/platform/src/fs.ts:78"]
    AtomicStage --> Receipt["Generate Contract Request-Receipt JSON"]
    Receipt --> VerifyManifest["Verify Packaged Runtime @ tools/pack/src/index.ts:117"]
    VerifyManifest --> Ready["Daemon Ready for Invocation"]

    style Start fill:none,stroke:#000,stroke-width:1px
    style Probe fill:none,stroke:#000,stroke-width:1px
    style VerifyNode fill:none,stroke:#000,stroke-width:1px
    style CheckEnv fill:none,stroke:#000,stroke-width:1px
    style AtomicStage fill:none,stroke:#000,stroke-width:1px
    style Receipt fill:none,stroke:#000,stroke-width:1px
    style VerifyManifest fill:none,stroke:#000,stroke-width:1px
    style Ready fill:none,stroke:#000,stroke-width:1px
```

Sources: `[packages/download/package.json:32-33](), [packages/platform/src/fs.ts:52-117](), [packages/platform/src/proxy-env.ts:79-110](), [packages/platform/src/toolchain.ts:62-138](), [tools/pack/src/index.ts:117-126]()`

---

## Offline Archive Release Artifacts

The final output of the terminal shell distribution pipeline is a self-contained offline archive release artifact. As specified in `@open-design/packaged` (`[apps/packaged/package.json:1-17]()`), the packaged workspace bundles contracts (`@open-design/contracts`), daemon components (`@open-design/daemon`), platform toolchain helpers (`@open-design/platform`), and sidecar protocols (`@open-design/sidecar-proto`) into distribution bundles.

These archives package the shell carriers alongside the compiled daemon and web standalone assets. By bundling initialization scripts that check proxy configurations (`[packages/platform/src/proxy-env.ts:79-110]`), poll HTTP readiness (`[packages/platform/src/http.ts:28-42]`), and clean up stale logs or temporary directories using best-effort removal (`[packages/platform/src/fs.ts:127-137]`), the distribution artifact operates reliably in air-gapped environments.

The `tools/pack` module is responsible for orchestrating the packaging process for various platforms, including Linux AppImage, macOS DMG/ZIP, and Windows NSIS installers (`[tools/pack/AGENTS.md:9-16](), [tools/pack/README.md:5-17](), [tools/pack/README.md:75-86](), [tools/pack/README.md:96-101]()`). It handles the creation of namespace-scoped build artifacts and runtime states (`[tools/pack/README.md:18-22](), [tools/pack/README.md:88-89](), [tools/pack/README.md:116]()`). For Linux, `tools-pack` supports containerized builds using `electronuserland/builder:base` Docker images to ensure wider glibc compatibility (`[tools/pack/README.md:100]()`).

The packaged application's paths are resolved by `resolvePackagedNamespacePaths` (`[apps/packaged/src/paths.ts:97-127]()`), which determines locations for cache, data, logs, runtime, and Electron user data, all scoped to a specific namespace (`[apps/packaged/src/paths.ts:103-125]()`). The `OD_DATA_DIR` environment variable can override the default data root, but it must be an absolute path and target the active namespace (`[apps/packaged/src/paths.ts:55-92]()`). The `ensurePackagedNamespacePaths` function (`[apps/packaged/src/launch.ts:99-114]()`) ensures that these directories are created and writable, performing checks to prevent permission errors (`[apps/packaged/src/launch.ts:77-95]()`).

For headless Linux installations, the `apps/packaged/src/headless.ts` module resolves configuration and paths, including the `OD_RESOURCE_ROOT` which points to the bundled `open-design/` directory (`[apps/packaged/src/headless.ts:51-56]()`). It also bootstraps the sidecar process with the correct stamp and data/runtime roots (`[apps/packaged/src/headless.ts:103-108]()`).

Sources: `[apps/packaged/package.json:1-17](), [apps/packaged/src/headless.ts:51-56](), [apps/packaged/src/headless.ts:103-108](), [apps/packaged/src/launch.ts:77-95](), [apps/packaged/src/launch.ts:99-114](), [apps/packaged/src/paths.ts:97-127](), [apps/packaged/src/paths.ts:103-125](), [apps/packaged/src/paths.ts:55-92](), [packages/platform/src/fs.ts:127-137](), [packages/platform/src/http.ts:28-42](), [packages/platform/src/proxy-env.ts:79-110](), [tools/pack/AGENTS.md:9-16](), [tools/pack/README.md:5-17](), [tools/pack/README.md:18-22](), [tools/pack/README.md:75-86](), [tools/pack/README.md:88-89](), [tools/pack/README.md:96-101](), [tools/pack/README.md:100]()`

---

# Page: Infrastructure & Tooling

# Infrastructure & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/config/scopes.json](.github/config/scopes.json)
- [.github/scripts/handoff.py](.github/scripts/handoff.py)
- [.github/scripts/release/resolve-daily-beta-recovery.ts](.github/scripts/release/resolve-daily-beta-recovery.ts)
- [.github/scripts/release/resolve-patch-cut.ts](.github/scripts/release/resolve-patch-cut.ts)
- [.github/scripts/scopes.py](.github/scripts/scopes.py)
- [.github/workflows/backport-automerge.yml](.github/workflows/backport-automerge.yml)
- [.github/workflows/backport-label-guard.yml](.github/workflows/backport-label-guard.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cut-patch-release.yml](.github/workflows/cut-patch-release.yml)
- [.github/workflows/cut-release.yml](.github/workflows/cut-release.yml)
- [.github/workflows/main-prerelease-win-smoke.yml](.github/workflows/main-prerelease-win-smoke.yml)
- [.github/workflows/notify-daily-feishu.yml](.github/workflows/notify-daily-feishu.yml)
- [.github/workflows/notify-release-feishu.yml](.github/workflows/notify-release-feishu.yml)
- [.github/workflows/release-beta.yml](.github/workflows/release-beta.yml)
- [.github/workflows/release-branch-direct-pr-guard.yml](.github/workflows/release-branch-direct-pr-guard.yml)
- [.github/workflows/release-gate.yml](.github/workflows/release-gate.yml)
- [.github/workflows/release-prerelease-card.yml](.github/workflows/release-prerelease-card.yml)
- [.github/workflows/release-prerelease.yml](.github/workflows/release-prerelease.yml)
- [.github/workflows/release-stable.yml](.github/workflows/release-stable.yml)
- [.github/workflows/ui-extended-main.yml](.github/workflows/ui-extended-main.yml)
- [AGENTS.md](AGENTS.md)
- [apps/daemon/package.json](apps/daemon/package.json)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/package.json](apps/web/package.json)
- [e2e/package.json](e2e/package.json)
- [e2e/tests/packaged-smoke-workflow.test.ts](e2e/tests/packaged-smoke-workflow.test.ts)
- [e2e/tests/scripts/resolve-patch-cut.test.ts](e2e/tests/scripts/resolve-patch-cut.test.ts)
- [e2e/tests/scripts/scopes.test.ts](e2e/tests/scripts/scopes.test.ts)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/platform/package.json](packages/platform/package.json)
- [packages/sidecar-proto/package.json](packages/sidecar-proto/package.json)
- [packages/sidecar/package.json](packages/sidecar/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/guard.ts](scripts/guard.ts)
- [specs/current/ci.md](specs/current/ci.md)
- [tools/dev/package.json](tools/dev/package.json)
- [tools/pack/package.json](tools/pack/package.json)
- [tools/pack/tests/release-workflows.test.ts](tools/pack/tests/release-workflows.test.ts)
- [tools/release/src/notifications/feishu-app.ts](tools/release/src/notifications/feishu-app.ts)
- [tools/release/src/notifications/feishu-notice.ts](tools/release/src/notifications/feishu-notice.ts)
- [tools/release/src/notifications/feishu.ts](tools/release/src/notifications/feishu.ts)
- [tools/release/src/notifications/prerelease-card.ts](tools/release/src/notifications/prerelease-card.ts)
- [tools/release/src/notifications/prerelease-progress-card.ts](tools/release/src/notifications/prerelease-progress-card.ts)
- [tools/release/tests/prerelease-card-delivery-signal.test.ts](tools/release/tests/prerelease-card-delivery-signal.test.ts)
- [tools/release/tests/prerelease-card-rerun.test.ts](tools/release/tests/prerelease-card-rerun.test.ts)
- [tools/release/tests/prerelease-card.test.ts](tools/release/tests/prerelease-card.test.ts)

</details>



This page provides an overview of the Open Design monorepo infrastructure, development orchestration, testing pipelines, and distribution tooling. The project leverages `pnpm` workspaces [pnpm-lock.yaml:22-234]() to manage shared code and strict contracts across the daemon backend, frontend client, and desktop shells.

## Monorepo Layout & Workspaces

The repository is organized into distinct workspace packages [package.json:22-29]() to separate concerns between application runtimes, developer tooling, and shared protocol contracts. The root `package.json` pins `pnpm@10.33.2` [package.json:5]() and mandates Node.js `~24` [package.json:43]().

| Component | Path | Description |
| --- | --- | --- |
| **Daemon** | `apps/daemon/` | Express backend, SQLite persistence, and agent loop execution [apps/daemon/package.json:1-81]() |
| **Web** | `apps/web/` | Next.js frontend SPA and local sidecar proxy server [apps/web/package.json:1-78]() |
| **Desktop** | `apps/desktop/` | Electron container and window manager shell [apps/desktop/package.json:1-41]() |
| **Packaged** | `apps/packaged/` | Production assembly and sidecar management logic [pnpm-lock.yaml:230]() |
| **Dev Tooling** | `tools/dev/` | CLI for local development orchestration (`tools-dev`) [tools/dev/package.json:1-30]() |
| **Pack Tooling** | `tools/pack/` | Cross-platform build, packaging, and signing CLI (`tools-pack`) [tools/pack/package.json:1-40]() |
| **Release Tooling** | `tools/release/` | Manages release metadata, storage publishing, and notifications [pnpm-lock.yaml:38-40]() |
| **Serve Tooling** | `tools/serve/` | Local fixture-service control plane [pnpm-lock.yaml:41-43]() |
| **Contracts** | `packages/contracts/` | Shared TypeScript interfaces and Zod validation schemas [packages/contracts/package.json:1-108]() |

**Monorepo Relationship Diagram**
```mermaid
graph TD
  subgraph "Tooling Space"
    tools_dev["tools-dev CLI (tools/dev/package.json)"]
    tools_pack["tools-pack CLI (tools/pack/package.json)"]
    tools_release["tools-release CLI (pnpm-lock.yaml)"]
    tools_serve["tools-serve CLI (pnpm-lock.yaml)"]
  end

  subgraph "Runtime Workspaces"
    daemon["@open-design/daemon (apps/daemon/package.json)"]
    web["@open-design/web (apps/web/package.json)"]
    desktop["@open-design/desktop (apps/desktop/package.json)"]
    packaged["@open-design/packaged (pnpm-lock.yaml)"]
  end

  subgraph "Shared Contracts & Infra"
    contracts["@open-design/contracts (packages/contracts/package.json)"]
    platform["@open-design/platform (packages/platform/package.json)"]
    sidecar_proto["@open-design/sidecar-proto (packages/sidecar-proto/package.json)"]
    sidecar["@open-design/sidecar (packages/sidecar/package.json)"]
  end

  tools_dev -- "orchestrates" --> daemon
  tools_dev -- "orchestrates" --> web
  tools_pack -- "builds bundles for" --> desktop
  tools_pack -- "builds bundles for" --> packaged
  tools_release -- "manages" --> packaged
  tools_serve -- "provides fixtures for" --> tools_pack

  daemon -- "relies on" --> contracts
  daemon -- "relies on" --> platform
  daemon -- "relies on" --> sidecar_proto
  daemon -- "relies on" --> sidecar

  web -- "relies on" --> contracts
  web -- "relies on" --> platform
  web -- "relies on" --> sidecar_proto
  web -- "relies on" --> sidecar

  desktop -- "relies on" --> contracts
  desktop -- "relies on" --> platform
  desktop -- "relies on" --> sidecar_proto
  desktop -- "relies on" --> sidecar

  packaged -- "relies on" --> contracts
  packaged -- "relies on" --> platform
  packaged -- "relies on" --> sidecar_proto
  packaged -- "relies on" --> sidecar
```
Sources: [package.json:1-44](), [tools/dev/package.json:1-30](), [tools/pack/package.json:1-40](), [apps/daemon/package.json:1-81](), [apps/web/package.json:1-78](), [apps/desktop/package.json:1-41](), [packages/contracts/package.json:1-108](), [packages/platform/package.json:1-31](), [packages/sidecar/package.json:1-29](), [packages/sidecar-proto/package.json:1-29](), [pnpm-lock.yaml:38-43](), [pnpm-lock.yaml:230]()

## Development Tooling (tools-dev)

The `tools-dev` package provides a unified control plane (`tools-dev`) for managing local services, sidecar processes, and diagnostic checks [tools/dev/package.json:1-30](). It handles process lifecycle routines such as starting, stopping, checking health status, and capturing diagnostics for native modules. The `scripts/guard.ts` [scripts/guard.ts:1-144]() file defines architectural guards that enforce coding standards and monorepo structure.

For detailed documentation on the development CLI, sidecar proxy configuration, and architectural guard scripts, see [Development Tooling (tools-dev)](#12.1).

Sources: [tools/dev/package.json:1-30](), [package.json:14-19](), [scripts/guard.ts:1-144]()

## Packaging & Distribution (tools-pack)

The `tools-pack` CLI handles cross-platform distribution builds, installer generation, signing, and notarization across Linux, macOS, and Windows [tools/pack/package.json:1-40](). It coordinates with `electron-builder` and binary patching tools to produce validated release assets. This includes generating Linux AppImages, macOS DMGs, and Windows NSIS installers.

For detailed workflows on AppImage, DMG, NSIS, and container packaging, see [Packaging & Distribution (tools-pack)](#12.2).

Sources: [tools/pack/package.json:1-40]()

## CI, Release Pipelines & Notifications

Continuous integration gates, release beta/stable pipelines, and packaged smoke tests are managed through GitHub Actions workflows located in `.github/workflows/` [e2e/tests/packaged-smoke-workflow.test.ts:28-116](). The CI gate (`ci.yml`) [.github/workflows/ci.yml:1-173]() uses `scopes.py` [e2e/tests/packaged-smoke-workflow.test.ts:105]() and `runners.py` [e2e/tests/packaged-smoke-workflow.test.ts:106]() to resolve validation workloads and runner profiles. The release engine (`tools/release`) handles backporting, patch-release automation, and progressive release notifications, including Feishu cards [e2e/tests/packaged-smoke-workflow.test.ts:85-93]().

For details on the CI gate, release artifacts, and Feishu release integration, see [CI, Release Pipelines & Notifications](#12.3).

Sources: [package.json:1-44](), [e2e/package.json:1-41](), [e2e/tests/packaged-smoke-workflow.test.ts:28-116](), [e2e/tests/packaged-smoke-workflow.test.ts:85-93](), [e2e/tests/packaged-smoke-workflow.test.ts:105-106](), [e2e/tests/packaged-smoke-workflow.test.ts:107-108](), [.github/workflows/ci.yml:1-173](), [.github/workflows/release-stable.yml:1-157]()

## Testing & E2E

Testing across the repository spans unit test suites (`vitest` in `apps/*/tests`) [apps/daemon/package.json:33](), UI end-to-end tests (`playwright` in `e2e/ui`) [e2e/package.json:12-18](), packaged smoke specs [e2e/tests/packaged-smoke-workflow.test.ts:1-4183](), visual regression checks, and mock agent replay harnesses. The `e2e` workspace [e2e/package.json:1-41]() contains the Playwright configuration and test suites.

For a comprehensive guide to test suites, fixtures, and execution scripts, see [Testing & E2E](#12.4).

Sources: [e2e/package.json:1-41](), [apps/daemon/package.json:28-34](), [apps/web/package.json:23-29](), [e2e/tests/packaged-smoke-workflow.test.ts:1-4183]()

## MCP Server & External Integration

The daemon embeds a Model Context Protocol (MCP) server (`od mcp` stdio server) that proxies read and write tools to the daemon HTTP API [apps/daemon/package.json:8-10](). This enables trusted external agent environments (such as Claude Code and Cursor) to query project structures and manipulate design artifacts securely. The `@open-design/agui-adapter` package [apps/daemon/package.json:40]() facilitates compatibility with CopilotKit/agent-protocol.

For protocol specifications, tool definitions, and CopilotKit integration, see [MCP Server & External Integration](#12.5).

Sources: [apps/daemon/package.json:8-10](), [apps/daemon/package.json:38](), [apps/daemon/package.json:40]()

## Docker, Helm & Cloud Deployment

Server-side deployments are supported via standalone Alpine container images, multi-container `docker-compose` topologies, and Kubernetes Helm chart templates (`charts/open-design/`). The `deploy/` directory contains assets for AWS and Azure deployments.

For container configurations, environment guards, and deployment assets, see [Docker, Helm & Cloud Deployment](#12.6).

Sources: [package.json:1-44]()

## Infrastructure Code Entity Mapping

The diagram below connects natural language infrastructure domains to their precise code entity implementations in the monorepo.

**Infrastructure Entity Mapping Diagram**
```mermaid
graph LR
  subgraph "Infrastructure Domain"
    ID_DEV["Development Lifecycle"]
    ID_PACK["Packaging & Distribution"]
    ID_CONTRACTS["Type Contracts"]
    ID_TESTS["E2E Test Suite"]
    ID_CI_CD["CI/CD Workflows"]
    ID_MCP["MCP Server"]
  end

  subgraph "Code Entity Space"
    CE_DEV["tools/dev/src/index.ts"]
    CE_PACK["tools/pack/package.json"]
    CE_CONTRACTS["packages/contracts/package.json"]
    CE_TESTS["e2e/package.json"]
    CE_CI_YML[".github/workflows/ci.yml"]
    CE_RELEASE_YML[".github/workflows/release-stable.yml"]
    CE_MCP_TS["apps/daemon/src/mcp.ts"]
  end

  ID_DEV --> CE_DEV
  ID_PACK --> CE_PACK
  ID_CONTRACTS --> CE_CONTRACTS
  ID_TESTS --> CE_TESTS
  ID_CI_CD --> CE_CI_YML
  ID_CI_CD --> CE_RELEASE_YML
  ID_MCP --> CE_MCP_TS
```
Sources: [tools/dev/package.json:1-30](), [tools/pack/package.json:1-40](), [packages/contracts/package.json:1-108](), [e2e/package.json:1-41](), [.github/workflows/ci.yml:1-173](), [.github/workflows/release-stable.yml:1-157](), [apps/daemon/package.json:8-10]()

---

# Page: Development Tooling (tools-dev)

# Development Tooling (tools-dev)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AGENTS.md](.github/AGENTS.md)
- [.github/actions/setup-workspace/action.yml](.github/actions/setup-workspace/action.yml)
- [.github/config/convergence-exact.json](.github/config/convergence-exact.json)
- [.github/config/convergence.json](.github/config/convergence.json)
- [.github/config/postinstall.json](.github/config/postinstall.json)
- [.github/scripts/convergence.py](.github/scripts/convergence.py)
- [.github/scripts/lib/github.py](.github/scripts/lib/github.py)
- [.github/scripts/lib/postinstall_plan.py](.github/scripts/lib/postinstall_plan.py)
- [.github/scripts/lib/r2.py](.github/scripts/lib/r2.py)
- [.github/scripts/lib/workload_products.py](.github/scripts/lib/workload_products.py)
- [.github/scripts/postinstall.py](.github/scripts/postinstall.py)
- [apps/daemon/src/diagnostics-export.ts](apps/daemon/src/diagnostics-export.ts)
- [apps/daemon/src/library-sync.ts](apps/daemon/src/library-sync.ts)
- [apps/daemon/src/services/daemon-health.ts](apps/daemon/src/services/daemon-health.ts)
- [apps/daemon/src/storage/db-inspect.ts](apps/daemon/src/storage/db-inspect.ts)
- [apps/daemon/src/storage/run-storage-analytics.ts](apps/daemon/src/storage/run-storage-analytics.ts)
- [apps/daemon/tests/daemon-health.test.ts](apps/daemon/tests/daemon-health.test.ts)
- [apps/daemon/tests/diagnostics-export.test.ts](apps/daemon/tests/diagnostics-export.test.ts)
- [apps/packaged/src/config.ts](apps/packaged/src/config.ts)
- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/sidecar/server.ts](apps/web/sidecar/server.ts)
- [apps/web/tests/runtime/app-route-export.test.ts](apps/web/tests/runtime/app-route-export.test.ts)
- [apps/web/tests/sidecar-proxy-daemon-unavailable.test.ts](apps/web/tests/sidecar-proxy-daemon-unavailable.test.ts)
- [apps/web/tests/sidecar-proxy.test.ts](apps/web/tests/sidecar-proxy.test.ts)
- [e2e/lib/playwright/runtime-identity.ts](e2e/lib/playwright/runtime-identity.ts)
- [e2e/lib/tools-dev/cli.ts](e2e/lib/tools-dev/cli.ts)
- [e2e/lib/tools-dev/runtime.ts](e2e/lib/tools-dev/runtime.ts)
- [e2e/lib/tools-dev/types.ts](e2e/lib/tools-dev/types.ts)
- [e2e/tests/scripts/convergence.test.ts](e2e/tests/scripts/convergence.test.ts)
- [e2e/tests/scripts/postinstall.test.ts](e2e/tests/scripts/postinstall.test.ts)
- [packages/diagnostics/src/index.ts](packages/diagnostics/src/index.ts)
- [packages/diagnostics/src/redaction.ts](packages/diagnostics/src/redaction.ts)
- [scripts/postinstall.mjs](scripts/postinstall.mjs)
- [tools/dev/src/cli-args.ts](tools/dev/src/cli-args.ts)
- [tools/dev/src/config.ts](tools/dev/src/config.ts)
- [tools/dev/src/diagnostics.ts](tools/dev/src/diagnostics.ts)
- [tools/dev/src/index.ts](tools/dev/src/index.ts)
- [tools/dev/tests/cli-args.test.ts](tools/dev/tests/cli-args.test.ts)
- [tools/dev/tests/diagnostics.test.ts](tools/dev/tests/diagnostics.test.ts)
- [vercel.json](vercel.json)

</details>



The `tools-dev` CLI is the central orchestration layer for the Open Design monorepo. It manages the lifecycle of the primary applications—`daemon`, `web`, and `desktop`—through a "sidecar" architecture. This design provides developers with a unified interface to start, stop, run, query status, view logs, inspect, and check the toolchain—all while preserving process isolation and facilitating detailed diagnostics. In addition, the development tooling subsystem incorporates architecture guards in `scripts/guard.ts` to enforce monorepo boundaries and policy constraints.

---

## System Orchestration

The `tools-dev` CLI leverages internal packages to orchestrate the Open Design platform:

- **@open-design/sidecar**: Provides primitives for JSON-RPC over IPC and sidecar runtime messaging [tools/dev/src/index.ts:29-30](). This includes functions like `findSidecarProcesses`, `invokeSidecar`, `launchSidecar`, `restartSidecar`, and `stopSidecar`.
- **@open-design/platform**: Handles spawning and managing child processes, process stamping, logging, and safe termination [tools/dev/src/index.ts:32-35](). This includes `createPackageManagerInvocation`, `isProcessAlive`, and `readLogTail`.

The root command file [tools/dev/src/index.ts:1-110]() contains command definitions for the CLI. It uses configuration from [tools/dev/src/config.ts:31-70]() to resolve runtime paths, namespaces, IPC sockets, and logging directories.

### System Orchestration Bridge (Natural Language to Code Entities)

```mermaid
graph TD
  subgraph "Natural Language Space"
    CLI["Development CLI Orchestration"]
    ConfigResolver["Tool Configuration Resolver"]
    SidecarIPC["Sidecar JSON-IPC Client"]
    ProcessManagement["Process Management & Logging"]
  end

  subgraph "Code Entity Space"
    ToolsDevIndex["tools/dev/src/index.ts"]
    ToolsConfig["tools/dev/src/config.ts"]
    SidecarPkg["@open-design/sidecar"]
    PlatformPkg["@open-design/platform"]
  end

  CLI --> ToolsDevIndex
  ConfigResolver --> ToolsConfig
  SidecarIPC --> SidecarPkg
  ProcessManagement --> PlatformPkg

  ToolsDevIndex -- "Uses" --> ToolsConfig
  ToolsDevIndex -- "Uses" --> SidecarPkg
  ToolsDevIndex -- "Uses" --> PlatformPkg
```

Sources: [tools/dev/src/index.ts:1-50](), [tools/dev/src/config.ts:20-70](), [apps/web/sidecar/server.ts:1-85]()

---

## CLI Commands

The CLI, built using `cac` [tools/dev/src/index.ts:5](), exposes several commands to facilitate development workflow control:

| Command | Description | Key Details |
|---|---|---|
| `start` | Starts one or more sidecar apps in the background. Runs dependency ordering automatically. | Uses `launchSidecar` [tools/dev/src/index.ts:28](). Apps to start are resolved by `resolveStartApps` [tools/dev/src/config.ts:109-114](). |
| `stop` | Stops specified apps cleanly via IPC `shutdown` message. Falls back to forced kill. | Implements `stopSidecar` [tools/dev/src/index.ts:28](). Apps to stop are resolved by `resolveStopApps` [tools/dev/src/config.ts:122-128](). |
| `run` | Runs an app in the foreground, streaming logs directly to the terminal. | Uses `resolveRunApps` [tools/dev/src/config.ts:117-120](). |
| `status` | Retrieves status snapshots from all or specific sidecars. | Formats using `formatStatusSummary` [tools/dev/src/index.ts:154-169](). Uses `inspectDaemonRuntime`, `inspectDesktopRuntime`, `inspectWebRuntime` [tools/dev/src/index.ts:63-70]() to get status. |
| `logs` | Streams the tail of the latest log file for the specified sidecar application. | Reads using `readLogTail` [tools/dev/src/index.ts:34](). |
| `inspect` | Provides detailed runtime inspection for a running sidecar process. | Uses `inspectDaemonRuntime`, `inspectDesktopRuntime`, `inspectWebRuntime` [tools/dev/src/index.ts:63-70](). For daemon, it can inspect the SQLite database using `inspectSqliteDatabase` [apps/daemon/src/storage/db-inspect.ts:47-98](). |
| `check` | Performs automated diagnostics on the environment and logs. | Detects ABI mismatches and Node version using `isSupportedNodeRuntime` [tools/dev/src/diagnostics.ts:58](). Collects diagnostics via `detectLogDiagnostics` [tools/dev/src/index.ts:58](). |

Sources: [tools/dev/src/index.ts:1-110](), [tools/dev/src/config.ts:110-128](), [apps/daemon/src/storage/db-inspect.ts:47-98]()

---

## Parent Monitor Safety Mechanism

To avoid "zombie" child processes and orphaned daemons, a **Parent Monitor** is embedded into sidecar processes.

- The monitor watches the lifetime of the parent PID via a periodic heartbeat.
- If the parent exits or the child process detaches (PPID changes), the child process terminates itself via `process.exit(0)` [apps/web/sidecar/server.ts:143-147]().
- This is implemented as a small injected runtime snippet via a **data URI import** passed as a Node `--import` argument [apps/web/sidecar/server.ts:151-156](). The `createStandaloneParentMonitorImport` function generates this data URI [apps/web/sidecar/server.ts:132-152]().
- The code snippet obtains the parent PID from the environment variable `OD_STANDALONE_PARENT_PID` [apps/web/sidecar/server.ts:132-135, 169-174]().

### Parent Monitor Injection Diagram

```mermaid
sequenceDiagram
    participant Parent as "tools-dev CLI / Parent Process"
    participant Child as "Sidecar Child Process"

    Parent->>Child: "Spawn with OD_STANDALONE_PARENT_PID"
    Note over Child: "createStandaloneParentMonitorImport (server.ts)"
    loop "every 1 second"
      Child->>Parent: "process.kill(parentPid, 0)"
      alt "Parent alive and ppid matches"
        Child->>Child: "Continue running"
      else "Parent dead or ppid changed"
        Child->>Child: "process.exit(0)"
      end
    end
```

Sources: [apps/web/sidecar/server.ts:128-156](), [apps/web/tests/sidecar-proxy.test.ts:106-126]()

---

## Web Sidecar, Proxy & `next.config.ts`

The **Web Sidecar** [apps/web/sidecar/server.ts:1-87]() manages the Next.js lifecycle and acts as a reverse proxy to the daemon backend.

### Responsibilities

- **Next.js Management**: Serves the app using `createNextApp` [apps/web/sidecar/server.ts:71-74](). It determines the bundler options (Turbopack or Webpack) via `resolveNextBundlerOptions` [apps/web/sidecar/server.ts:76-81]().
- **Daemon Proxy**: Proxies requests targeting daemon-related paths (`/api`, `/artifacts`, `/frames`) [apps/web/next.config.ts:7-13](). The `resolveDaemonProxyTarget` function determines if a request should be proxied [apps/web/sidecar/server.ts:206-226]().
- **Standalone Mode**: Resolves the standalone server entrypoint using `resolveStandaloneServerEntry` [apps/web/sidecar/server.ts:188-204](). This function looks for `server.js` within the `.next/standalone` directory or a configured `OD_WEB_STANDALONE_ROOT` [apps/web/sidecar/server.ts:188-204]().
- **Port Handling**: Configures ports via `OD_PORT` (default 7456) [apps/web/next.config.ts:11-12](). The web sidecar itself listens on a port determined by `WEB_PORT_ENV` [apps/web/sidecar/server.ts:37]().

### Implementation Notes

- **Proxy Logic**: The proxy target logic is verified in `resolveDaemonProxyTarget` tests [apps/web/tests/sidecar-proxy.test.ts:19-38](). It ensures that only specific paths are proxied and prevents absolute URLs from overriding the daemon origin.
- **Network Discovery**: `localPrivateLanHosts` identifies private IPv4 addresses for CORS/Proxy allowed origins [apps/web/next.config.ts:130-135](). This is used by `configuredAllowedDevHosts` to build a list of trusted hosts [apps/web/next.config.ts:138-157]().
- **`next.config.ts`**: This file [apps/web/next.config.ts:1-256]() configures Next.js build and runtime behavior, including output mode (`server`, `standalone`, or static export), workspace root resolution, and allowed development hosts. It also defines environment variables for the daemon port and web output mode.

Sources: [apps/web/sidecar/server.ts:1-87](), [apps/web/next.config.ts:1-156](), [apps/web/tests/sidecar-proxy.test.ts:19-38]()

---

## Diagnostics Pipeline

The diagnostics pipeline is crucial for understanding and debugging issues within the Open Design ecosystem. It collects various pieces of information and bundles them into a ZIP file for analysis.

### Key Components

- **`createDiagnosticsExportHandler`**: This function [apps/daemon/src/diagnostics-export.ts:21]() in the daemon creates an Express request handler that generates the diagnostics ZIP.
- **`buildDiagnosticsZip`**: Located in `@open-design/diagnostics` [packages/diagnostics/src/index.ts:9](), this utility orchestrates the creation of the ZIP archive.
- **Log Sources**: The pipeline collects logs from various sources:
    - **Daemon logs**: `resolveDaemonPreviousLogPath` [apps/daemon/src/diagnostics-export.ts:158-177]() identifies the previous session's daemon log.
    - **Sidecar logs**: `buildSidecarLogSources` [apps/daemon/src/diagnostics-export.ts:179-182]() collects logs from all sidecar applications (daemon, web, desktop) when running in a sidecar context.
    - **Agent CLI logs**: `buildAgentCliLogSources` [packages/diagnostics/src/index.ts:8]() collects logs from various agent CLIs.
    - **Run event logs**: `buildRunEventLogSources` [packages/diagnostics/src/index.ts:10]() gathers event logs for specific runs.
- **Evidence Collection**:
    - **`DiagnosticsEvidence`**: This service [apps/daemon/src/services/diagnostics-evidence.ts:41]() collects and stores runtime context and failure evidence. It can be created using `createDiagnosticsEvidence` [apps/daemon/src/services/diagnostics-evidence.ts:41]().
    - **`collectSystemEnvironment`**: Gathers system-level information [apps/daemon/tests/diagnostics-export.test.ts:2]().
    - **`buildChatScrollForensicsSummary`**: Collects client-side chat scroll forensics [apps/daemon/src/diagnostics-client-evidence.ts:31]().
- **Redaction**: Sensitive information, such as passwords in environment variables, is redacted during collection [packages/diagnostics/src/redaction.ts:1-10]().
- **Warnings**: The system issues warnings, such as `STANDALONE_LAUNCH_WARNING` [apps/daemon/src/diagnostics-export.ts:122-125]() if the daemon is launched without a sidecar runtime, indicating that file-based logs will not be captured.

### Diagnostics Pipeline Flow

```mermaid
graph TD
    A[Daemon Diagnostics Export Request] --> B{createDiagnosticsExportHandler}
    B --> C[Collect System Environment]
    B --> D[Collect Daemon Logs]
    B --> E[Collect Sidecar Logs]
    B --> F[Collect Agent CLI Logs]
    B --> G[Collect Run Event Logs]
    B --> H[Collect Diagnostics Evidence]
    H --> H1[Observe Context]
    H --> H2[Record Failures]
    C --> C1[Redact Sensitive Info]
    D --> D1[resolveDaemonPreviousLogPath]
    E --> E1[buildSidecarLogSources]
    F --> F1[buildAgentCliLogSources]
    G --> G1[buildRunEventLogSources]
    B --> I[Build Diagnostics ZIP (buildDiagnosticsZip)]
    I --> J[Return ZIP to Client]

    subgraph "Code Entities"
        B -- "apps/daemon/src/diagnostics-export.ts" --> B_code[createDiagnosticsExportHandler]
        C -- "apps/daemon/src/services/diagnostics-environment.ts" --> C_code[collectSystemEnvironment]
        D -- "apps/daemon/src/diagnostics-export.ts" --> D_code[resolveDaemonPreviousLogPath]
        E -- "apps/daemon/src/diagnostics-export.ts" --> E_code[buildSidecarLogSources]
        F -- "packages/diagnostics/src/index.ts" --> F_code[buildAgentCliLogSources]
        G -- "packages/diagnostics/src/index.ts" --> G_code[buildRunEventLogSources]
        H -- "apps/daemon/src/services/diagnostics-evidence.ts" --> H_code[createDiagnosticsEvidence]
        I -- "packages/diagnostics/src/index.ts" --> I_code[buildDiagnosticsZip]
        C1 -- "packages/diagnostics/src/redaction.ts" --> C1_code[redact]
    end
```

Sources: [apps/daemon/src/diagnostics-export.ts:21](), [packages/diagnostics/src/index.ts:9](), [apps/daemon/src/diagnostics-export.ts:158-177](), [apps/daemon/src/diagnostics-export.ts:179-182](), [packages/diagnostics/src/index.ts:8](), [packages/diagnostics/src/index.ts:10](), [apps/daemon/src/services/diagnostics-evidence.ts:41](), [apps/daemon/tests/diagnostics-export.test.ts:2](), [apps/daemon/src/diagnostics-client-evidence.ts:31](), [packages/diagnostics/src/redaction.ts:1-10](), [apps/daemon/src/diagnostics-export.ts:122-125]()

---

## Architecture Guards (`scripts/guard.ts`)

The monorepo enforces structural and dependency rules via `scripts/guard.ts` [scripts/guard.ts:1-29](). It runs a suite of architectural validators before merges or builds to prevent code drift and unauthorized cross-app imports.

### Guard Subsystems

- **Cross-App Imports**: Validates dependency boundaries between apps using `checkCrossAppImports` [scripts/guard.ts:6](). This ensures that applications do not directly import modules from other applications without explicit permission.
- **TypeScript Nocheck Policy**: Prohibits unauthorized `@ts-nocheck` usages via `checkTsNocheckImports` [scripts/guard.ts:7](). This helps maintain type safety across the codebase.
- **Design System Quality**: Checks design system manifests, package quality, and component fixtures [scripts/guard.ts:8-12](). This includes `checkDesignSystemManifests`, `checkDesignSystemPackageQuality`, and `checkDesignSystemComponentFixtures`.
- **Craft Reference Linter**: Validates design discipline and craft rules via `checkCraftReferences` [scripts/guard.ts:23](). This ensures adherence to design principles.
- **Core Guard Framework**: Executes checks sequentially using `runGuardChecks` [scripts/guard.ts:28]().

### Guard Architecture Bridge (Natural Language to Code Entities)

```mermaid
graph TD
  subgraph "Natural Language Space"
    GuardOrchestrator["Root Architecture Guard"]
    CoreRunner["Guard Runner Pipeline"]
    ImportChecker["Cross-App Import Linter"]
    NocheckChecker["TypeScript Nocheck Policy"]
    DesignSystemChecker["Design System Quality Checks"]
    CraftChecker["Design Craft Reference Linter"]
  end

  subgraph "Code Entity Space"
    GuardScript["scripts/guard.ts"]
    CoreModule["scripts/lib/guard/core.ts"]
    CrossAppModule["scripts/check-cross-app-imports.ts"]
    TsNocheckModule["scripts/check-ts-nocheck-imports.ts"]
    DesignSystemModule["scripts/check-design-system-quality.ts"]
    CraftModule["scripts/lint-craft-references.ts"]
  end

  GuardOrchestrator --> GuardScript
  CoreRunner --> CoreModule
  ImportChecker --> CrossAppModule
  NocheckChecker --> TsNocheckModule
  DesignSystemChecker --> DesignSystemModule
  CraftChecker --> CraftModule

  GuardScript -- "Calls" --> CoreModule
  GuardScript -- "Calls" --> CrossAppModule
  GuardScript -- "Calls" --> TsNocheckModule
  GuardScript -- "Calls" --> DesignSystemModule
  GuardScript -- "Calls" --> CraftModule
```

Sources: [scripts/guard.ts:1-29](), [scripts/lib/guard/core.ts](), [scripts/lib/guard/architecture.ts]()

---

# Page: Packaging & Distribution (tools-pack)

# Packaging & Distribution (tools-pack)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/release/cache/win.ps1](.github/scripts/release/cache/win.ps1)
- [apps/daemon/tests/server-paths.test.ts](apps/daemon/tests/server-paths.test.ts)
- [apps/packaged/src/errors.ts](apps/packaged/src/errors.ts)
- [apps/packaged/src/headless.ts](apps/packaged/src/headless.ts)
- [apps/packaged/src/launch.ts](apps/packaged/src/launch.ts)
- [apps/packaged/src/paths.ts](apps/packaged/src/paths.ts)
- [apps/packaged/tests/launch.test.ts](apps/packaged/tests/launch.test.ts)
- [apps/packaged/tests/paths.test.ts](apps/packaged/tests/paths.test.ts)
- [packages/sidecar/src/paths.ts](packages/sidecar/src/paths.ts)
- [packages/sidecar/tests/index.test.ts](packages/sidecar/tests/index.test.ts)
- [tools/AGENTS.md](tools/AGENTS.md)
- [tools/pack/AGENTS.md](tools/pack/AGENTS.md)
- [tools/pack/README.md](tools/pack/README.md)
- [tools/pack/resources/linux/open-design.desktop.template](tools/pack/resources/linux/open-design.desktop.template)
- [tools/pack/resources/web-standalone-after-pack.cjs](tools/pack/resources/web-standalone-after-pack.cjs)
- [tools/pack/src/index.ts](tools/pack/src/index.ts)
- [tools/pack/src/linux.ts](tools/pack/src/linux.ts)
- [tools/pack/src/mac/app.ts](tools/pack/src/mac/app.ts)
- [tools/pack/src/mac/builder.ts](tools/pack/src/mac/builder.ts)
- [tools/pack/src/mac/constants.ts](tools/pack/src/mac/constants.ts)
- [tools/pack/src/mac/identity.ts](tools/pack/src/mac/identity.ts)
- [tools/pack/src/mac/lifecycle.ts](tools/pack/src/mac/lifecycle.ts)
- [tools/pack/src/mac/manifest.ts](tools/pack/src/mac/manifest.ts)
- [tools/pack/src/mac/paths.ts](tools/pack/src/mac/paths.ts)
- [tools/pack/src/mac/workspace.ts](tools/pack/src/mac/workspace.ts)
- [tools/pack/src/win/app.ts](tools/pack/src/win/app.ts)
- [tools/pack/src/win/constants.ts](tools/pack/src/win/constants.ts)
- [tools/pack/src/win/custom-installer.ts](tools/pack/src/win/custom-installer.ts)
- [tools/pack/src/win/identity.ts](tools/pack/src/win/identity.ts)
- [tools/pack/src/win/manifest.ts](tools/pack/src/win/manifest.ts)
- [tools/pack/src/win/resources.ts](tools/pack/src/win/resources.ts)
- [tools/pack/src/workspace-build.ts](tools/pack/src/workspace-build.ts)
- [tools/pack/tests/linux.test.ts](tools/pack/tests/linux.test.ts)
- [tools/pack/tests/mac-identity.test.ts](tools/pack/tests/mac-identity.test.ts)
- [tools/pack/tests/mac-lifecycle.test.ts](tools/pack/tests/mac-lifecycle.test.ts)
- [tools/pack/tests/mac.test.ts](tools/pack/tests/mac.test.ts)
- [tools/pack/tests/web-standalone-after-pack.test.ts](tools/pack/tests/web-standalone-after-pack.test.ts)
- [tools/pack/tests/win-app.test.ts](tools/pack/tests/win-app.test.ts)
- [tools/pack/tests/win-custom-installer.test.ts](tools/pack/tests/win-custom-installer.test.ts)
- [tools/pack/tests/win-identity.test.ts](tools/pack/tests/win-identity.test.ts)
- [tools/pack/tests/win-resources.test.ts](tools/pack/tests/win-resources.test.ts)
- [tools/pack/tests/workspace-build.test.ts](tools/pack/tests/workspace-build.test.ts)

</details>



The `tools/pack/` subsystem is the specialized packaging and distribution engine within the Open Design monorepo. It orchestrates the build, assembly, and lifecycle management of platform-specific application artifacts across Linux (AppImage and containerized Docker builds), macOS (DMG/ZIP targets, notarization, and entitlements), and Windows (custom NSIS installers, registry management, and payload validation). It also manages workspace builds, web-standalone after-pack hooks, and release metadata synchronization.

---

## Assembly Pipeline & Internal Packages

The assembly pipeline transforms monorepo source code into hermetic, distributable packages by isolating internal workspace dependencies and preparing them for production execution [tools/pack/src/linux.ts:50-70]().

### Internal Package Bundling
To prevent production builds from depending on local workspace symlinks or uncompiled source files, the packaging toolchain defines an explicit tuple of internal packages (`INTERNAL_PACKAGES`) that includes daemon, web, desktop, and core protocol libraries [tools/pack/src/linux.ts:52-70](). These packages are bundled and pre-compiled via workspace build runners [tools/pack/src/win/app.ts:129-135]().

### Workspace Tarballs and Caching
Build efficiency is maintained through a cache key generation strategy (`createWorkspaceTarballsCacheKey`) that hashes package sources, `pnpm-lock.yaml`, and workspace build keys to bypass redundant bundling steps [tools/pack/src/win/app.ts:137-159]().

**Title: Assembly Pipeline and Caching Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InternalDeps["Internal Dependency Collection"]
        CacheKey["Workspace Build Cache Key"]
        DockerArgs["Containerized Build Arguments"]
    end

    subgraph "Code Entity Space"
        IP["INTERNAL_PACKAGES"]
        CWT["createWorkspaceTarballsCacheKey()"]
        BDA["buildDockerArgs()"]
        EWB["ensureWinWorkspaceBuild()"]
    end

    InternalDeps --> IP
    CacheKey --> CWT
    CacheKey --> EWB
    DockerArgs --> BDA
```
Sources: [tools/pack/src/linux.ts:52-70](), [tools/pack/src/win/app.ts:129-159](), [tools/pack/src/linux.ts:117-120]()

---

## Platform-Specific Implementations

### Linux (AppImage & Docker)
Linux packaging supports native AppImage builds as well as headless execution modes and containerized builds [tools/pack/AGENTS.md:14-16]().
*   **Containerized Builds:** The `buildDockerArgs` function configures an execution environment using the `electronuserland/builder:base` Docker image [tools/pack/src/linux.ts:117-142](). It mounts the workspace and staging directories while mapping container caches for Electron and electron-builder [tools/pack/src/linux.ts:144-162]().
*   **Lifecycle Modes:** The tooling supports both `appimage` and `headless` (no-Electron daemon + web) lifecycle options via `resolveLinuxLifecycleMode` [tools/pack/src/linux.ts:76-84]().

Sources: [tools/pack/AGENTS.md:14-16](), [tools/pack/src/linux.ts:117-162](), [tools/pack/src/linux.ts:76-84]()

### macOS (Darwin)
The macOS pipeline manages `.dmg` and `.zip` generation, handling architecture splits (`arm64` and `x64`) and security sign modes (`no`, `sign-only`, `notarize`) [tools/pack/src/mac/builder.ts:100-102](). Packaged apps preserve channel-distinct identities (`Open Design`, `Open Design Beta`, `Open Design Prerelease`, `Open Design Preview`) [tools/pack/AGENTS.md:32]().
*   **Pre-bundling:** The `buildPrebundledStandaloneRuntime` function uses `esbuild` to bundle the packaged main entry, web sidecar, and daemon sidecar/CLI for macOS [tools/pack/src/mac/app.ts:55-141](). This process includes handling ESM imports and external dependencies.
*   **Resource Copying:** `copyResourceTree` ensures that bundled resources, DSH runtime, and the optional Vela CLI binary are correctly placed within the application bundle [tools/pack/src/mac/app.ts:143-159]().
*   **Configuration Rendering:** `renderMacPackagedConfig` generates the `open-design-config.json` file, embedding application version, namespace, telemetry URL, and update metadata URL [tools/pack/src/mac/app.ts:161-177]().

Sources: [tools/pack/src/mac/builder.ts:100-102](), [tools/pack/AGENTS.md:32](), [tools/pack/src/mac/app.ts:55-141](), [tools/pack/src/mac/app.ts:143-159](), [tools/pack/src/mac/app.ts:161-177]()

### Windows (NSIS & Custom Installer)
Windows distribution relies on a custom NSIS installer script generated by `tools/pack/src/win/custom-installer.ts`.
*   **Identity and Registry:** `resolveWinInstallIdentity` computes registry keys, App Paths keys, and display names according to release channels and namespaces [tools/pack/tests/win-identity.test.ts:18-82]().
*   **Launcher Runtime Synchronization:** The installer executes a PowerShell helper script (`createLauncherRuntimeSyncPowerShellScript`) to verify and synchronize launcher runtimes [tools/pack/src/win/custom-installer.ts:102-150]().
*   **Running Instance Detection:** Before overwriting files during updates or silent installs, the installer runs instance detection checks to ensure safe file replacement [tools/pack/tests/win-identity.test.ts:130-138]().

**Title: Windows Installer Lifecycle and Sync Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InstallIdentity["Install Identity Resolution"]
        RuntimeSync["Launcher Runtime Sync Script"]
        InstanceCheck["Running Instance Detection"]
    end

    subgraph "Code Entity Space"
        RWII["resolveWinInstallIdentity()"]
        CLRT["createLauncherRuntimeSyncPowerShellScript()"]
        WI["WIN_NSIS_OVERLAY_RELATIVE_PATHS"]
        CI["createNsisQuotedCommandLiteral()"]
    end

    InstallIdentity --> RWII
    RuntimeSync --> CLRT
    RuntimeSync --> WI
    InstanceCheck --> CI
```
Sources: [tools/pack/src/win/custom-installer.ts:102-150](), [tools/pack/tests/win-identity.test.ts:18-82](), [tools/pack/src/win/custom-installer.ts:30-35]()

---

## Workspace Build & Web-Standalone After-Pack

The workspace build subsystem (`tools/pack/src/workspace-build.ts`) coordinates compilation across packages before Electron builder packs the final payload.
*   **Pre-bundling:** For Windows and other constrained targets, standalone pre-bundling strategies (`shouldUseWinStandalonePrebundle`) optimize dependency trees and transpile entry points using `esbuild` [tools/pack/src/win/app.ts:76-78]().
*   **Native Rebuilding:** Electron ABI native modules such as `better-sqlite3` are rebuilt for the target Electron version using `@electron/rebuild` to guarantee runtime compatibility [tools/pack/src/win/app.ts:80-102]().
*   **Workspace Build Commands:** The `WORKSPACE_BUILD_COMMANDS` array defines the sequence of `pnpm` commands executed to build the necessary packages, including `dsh-runtime`, `packaged`, and `web` [tools/pack/src/workspace-build.ts:32-48]().
*   **Cache Key Generation:** `createWorkspaceBuildCacheKey` generates a unique identifier for the workspace build based on package hashes, `pnpm-lock.yaml`, and other build inputs, ensuring cache invalidation when relevant sources change [tools/pack/src/workspace-build.ts:136-154]().
*   **Node Options:** The `workspaceBuildNodeOptions` function sets the V8 old-space ceiling for the packaged closure build, preventing "JavaScript heap out of memory" errors during `next build` [tools/pack/src/workspace-build.ts:69-73]().

Sources: [tools/pack/src/win/app.ts:55-135](), [tools/pack/src/workspace-build.ts:1-50](), [tools/pack/src/workspace-build.ts:32-48](), [tools/pack/src/workspace-build.ts:136-154](), [tools/pack/src/workspace-build.ts:69-73]()

---

## Packaged Auto-Update System

Packaged instances support automatic updates via release feeds hosted on object storage (Cloudflare R2).
*   **Release Metadata:** The runtime updater reads version manifests from `https://releases.open-design.ai/<channel>/latest/metadata.json` [tools/pack/AGENTS.md:59]().
*   **Launcher Payloads vs Installers:** Launcher-based builds prefer verified payload activation followed by an in-place relaunch, while full installers act as the fallback recovery path [tools/pack/AGENTS.md:57]().
*   **What's New Integration:** Post-update surfaces fetch curation data from `docs/whats-new.json` (proxied via `GET /api/whats-new`) to present release highlights to users exactly once per content version ID [docs/whats-new.md:1-30]().

Sources: [tools/pack/AGENTS.md:39-62](), [docs/whats-new.md:1-51]()

---

## Release Workflows & CI/CD Pipelines

CI/CD pipelines under `.github/workflows/` automate builds, dry runs, and stable releases [tools/pack/AGENTS.md:59]().
*   **Environment Injections:** Production builds inject critical environment secrets such as `POSTHOG_KEY`, telemetry relay URLs, and Vela/AMR profile variables (`OPEN_DESIGN_AMR_PROFILE`, `OD_VELA_WEB_URL_PROD`) to enable team workspace features [tools/pack/AGENTS.md:59]().
*   **Smoke Testing:** Packaged E2E suites (e.g., `e2e/specs/win.spec.ts`) validate binary execution, API health checks, file export pipelines, and upgrade persistence prior to publishing [tools/pack/AGENTS.md:59]().

Sources: [tools/pack/AGENTS.md:59]()

---

# Page: CI, Release Pipelines & Notifications

# CI, Release Pipelines & Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/AGENTS.md](.github/AGENTS.md)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/actions/configure-ci-parallelism/action.yml](.github/actions/configure-ci-parallelism/action.yml)
- [.github/actions/setup-playwright/action.yml](.github/actions/setup-playwright/action.yml)
- [.github/actions/setup-workspace/action.yml](.github/actions/setup-workspace/action.yml)
- [.github/config/convergence-exact.json](.github/config/convergence-exact.json)
- [.github/config/convergence.json](.github/config/convergence.json)
- [.github/config/postinstall.json](.github/config/postinstall.json)
- [.github/config/scopes.json](.github/config/scopes.json)
- [.github/scripts/agent-pr-explore-local.sh](.github/scripts/agent-pr-explore-local.sh)
- [.github/scripts/agent-pr-explore-sandbox.sh](.github/scripts/agent-pr-explore-sandbox.sh)
- [.github/scripts/convergence.py](.github/scripts/convergence.py)
- [.github/scripts/handoff.py](.github/scripts/handoff.py)
- [.github/scripts/lib/github.py](.github/scripts/lib/github.py)
- [.github/scripts/lib/postinstall_plan.py](.github/scripts/lib/postinstall_plan.py)
- [.github/scripts/lib/r2.py](.github/scripts/lib/r2.py)
- [.github/scripts/lib/workload_products.py](.github/scripts/lib/workload_products.py)
- [.github/scripts/postinstall.py](.github/scripts/postinstall.py)
- [.github/scripts/release/resolve-daily-beta-recovery.ts](.github/scripts/release/resolve-daily-beta-recovery.ts)
- [.github/scripts/release/resolve-patch-cut.ts](.github/scripts/release/resolve-patch-cut.ts)
- [.github/scripts/runners.py](.github/scripts/runners.py)
- [.github/scripts/scopes.py](.github/scripts/scopes.py)
- [.github/workflows/agent-pr-explore-sandbox.yml](.github/workflows/agent-pr-explore-sandbox.yml)
- [.github/workflows/backport-automerge.yml](.github/workflows/backport-automerge.yml)
- [.github/workflows/backport-label-guard.yml](.github/workflows/backport-label-guard.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/cache-maintenance.yml](.github/workflows/cache-maintenance.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cut-patch-release.yml](.github/workflows/cut-patch-release.yml)
- [.github/workflows/cut-release.yml](.github/workflows/cut-release.yml)
- [.github/workflows/main-prerelease-win-smoke.yml](.github/workflows/main-prerelease-win-smoke.yml)
- [.github/workflows/notify-daily-feishu.yml](.github/workflows/notify-daily-feishu.yml)
- [.github/workflows/notify-release-feishu.yml](.github/workflows/notify-release-feishu.yml)
- [.github/workflows/release-beta.yml](.github/workflows/release-beta.yml)
- [.github/workflows/release-branch-direct-pr-guard.yml](.github/workflows/release-branch-direct-pr-guard.yml)
- [.github/workflows/release-gate.yml](.github/workflows/release-gate.yml)
- [.github/workflows/release-prerelease-card.yml](.github/workflows/release-prerelease-card.yml)
- [.github/workflows/release-prerelease.yml](.github/workflows/release-prerelease.yml)
- [.github/workflows/release-stable.yml](.github/workflows/release-stable.yml)
- [.github/workflows/ui-extended-main.yml](.github/workflows/ui-extended-main.yml)
- [.github/workflows/visual-baseline.yml](.github/workflows/visual-baseline.yml)
- [AGENTS.md](AGENTS.md)
- [apps/daemon/vitest.parallel.config.ts](apps/daemon/vitest.parallel.config.ts)
- [apps/web/tests/components/HomeView.web-clone-tracking.test.tsx](apps/web/tests/components/HomeView.web-clone-tracking.test.tsx)
- [e2e/playwright.visual.config.ts](e2e/playwright.visual.config.ts)
- [e2e/scripts/playwright.ts](e2e/scripts/playwright.ts)
- [e2e/tests/actions-cache-workflows.test.ts](e2e/tests/actions-cache-workflows.test.ts)
- [e2e/tests/packaged-smoke-workflow.test.ts](e2e/tests/packaged-smoke-workflow.test.ts)
- [e2e/tests/scripts/convergence.test.ts](e2e/tests/scripts/convergence.test.ts)
- [e2e/tests/scripts/postinstall.test.ts](e2e/tests/scripts/postinstall.test.ts)
- [e2e/tests/scripts/resolve-patch-cut.test.ts](e2e/tests/scripts/resolve-patch-cut.test.ts)
- [e2e/tests/scripts/scopes.test.ts](e2e/tests/scripts/scopes.test.ts)
- [e2e/tsconfig.json](e2e/tsconfig.json)
- [scripts/guard.ts](scripts/guard.ts)
- [scripts/postinstall.mjs](scripts/postinstall.mjs)
- [specs/change/20260522-pr-explore-agent/spec.md](specs/change/20260522-pr-explore-agent/spec.md)
- [specs/current/ci.md](specs/current/ci.md)
- [tools/pack/tests/release-workflows.test.ts](tools/pack/tests/release-workflows.test.ts)
- [tools/release/src/notifications/feishu-app.ts](tools/release/src/notifications/feishu-app.ts)
- [tools/release/src/notifications/feishu-notice.ts](tools/release/src/notifications/feishu-notice.ts)
- [tools/release/src/notifications/feishu.ts](tools/release/src/notifications/feishu.ts)
- [tools/release/src/notifications/prerelease-card.ts](tools/release/src/notifications/prerelease-card.ts)
- [tools/release/src/notifications/prerelease-progress-card.ts](tools/release/src/notifications/prerelease-progress-card.ts)
- [tools/release/tests/prerelease-card-delivery-signal.test.ts](tools/release/tests/prerelease-card-delivery-signal.test.ts)
- [tools/release/tests/prerelease-card-rerun.test.ts](tools/release/tests/prerelease-card-rerun.test.ts)
- [tools/release/tests/prerelease-card.test.ts](tools/release/tests/prerelease-card.test.ts)

</details>



## Purpose & Scope
This page documents the continuous integration (CI) architecture, release pipelines (beta, prerelease, and stable), packaged smoke testing, backport and patch-release automation, and Feishu progressive notifications located under `.github/workflows/`, `.github/scripts/`, and `tools/release/`. These components form the automated gating, build, distribution, and alerting backbone of the Open Design monorepo.

Sources:
- [.github/workflows/ci.yml:1-173]()
- [.github/workflows/release-beta.yml:1-232]()
- [.github/workflows/release-prerelease.yml:1-130]()
- [.github/workflows/release-stable.yml:1-157]()

---

## 1. CI Gate, Scopes & Convergence

The primary CI validation gate is defined in [.github/workflows/ci.yml](). It executes on pull requests, merge groups, and manual dispatches (`ci_mode: full | hot`) [.github/workflows/ci.yml:3-14](). To minimize compute overhead on large test matrices, CI relies on dynamic scoping and reusable workload convergence [.github/workflows/ci.yml:62-108]().

### Runner Resolution & Scopes
The CI pipeline begins by evaluating runner profiles via [.github/scripts/runners.py]() inside the `runners` job [.github/workflows/ci.yml:32-61](). Trusted branches leverage the Nexu ARC fleet (`nexu-runners-small`), while external forks and economic modes fall back to GitHub-hosted runners (`ubuntu-24.04`) [.github/workflows/ci.yml:36-41]().

Following runner resolution, the `plan` job invokes [.github/scripts/scopes.py]() to compute which packages and test suites require validation based on git diffs [.github/workflows/ci.yml:79-84](). The `scopes.py` script outputs a JSON object containing `scopes`, `ui_p0_matrix`, and `visual_matrix` to `GITHUB_OUTPUT` [.github/workflows/ci.yml:71-73]().

### Convergence Planning
The `convergence` step executes [.github/scripts/convergence.py]() in shadow mode to inspect reusable workload results from remote storage (`OD_WORKLOAD_RESULTS_BASE_URL`) [.github/workflows/ci.yml:85-97](). This allows CI to bypass redundant test executions when commits or code paths have already been validated. The `convergence.py` script determines if a workload has been previously run and outputs `run`, `hit`, and `would_run` to `GITHUB_OUTPUT` [.github/workflows/ci.yml:65-70](). A pending convergence plan is uploaded as an artifact for later use [.github/workflows/ci.yml:100-108]().

```mermaid
graph TD
    A["pull_request / merge_group / workflow_dispatch"] --> B["runners Job: Resolve runner profiles"]
    B -- "runs_on output" --> C["plan Job: Plan validation workloads"]
    C -- "scopes output" --> D["static_gate Job: Static gate"]
    C -- "ui_p0_matrix output" --> E["ui_p0 Job: UI P0 E2E"]
    C -- "visual_matrix output" --> F["visual_regression Job: Visual regression"]
    C -- "run output" --> D
    C -- "run output" --> E
    C -- "run output" --> F
    
    subgraph "runners Job"
        B1[".github/scripts/runners.py"]
    end
    subgraph "plan Job"
        C1[".github/scripts/scopes.py"]
        C2[".github/scripts/convergence.py"]
    end

    B --> B1
    C --> C1
    C --> C2

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style B1 fill:none,stroke:#000,stroke-width:2px
    style C1 fill:none,stroke:#000,stroke-width:2px
    style C2 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: CI Pipeline Planning & Convergence Data Flow*

Sources:
- [.github/workflows/ci.yml:1-173]()
- [.github/scripts/runners.py]()
- [.github/scripts/scopes.py]()
- [.github/scripts/convergence.py]()

---

## 2. Release Pipelines (Beta, Prerelease & Stable)

Release operations are segregated into distinct channels, governed by workflow files that orchestrate cross-platform builds, signing, and storage publishing.

### Beta and Prerelease Channels
- **Beta Releases ([.github/workflows/release-beta.yml]())**: Dispatched manually or via triggers, allowing selective target platform builds (`enable_mac_arm64`, `enable_win_x64`, `enable_linux_x64`, `enable_mac_x64`), signing depth options (`no`, `sign-only`, `notarize`), and version overrides [.github/workflows/release-beta.yml:6-151](). The workflow uses `tools/release/src/metadata/prepare-beta.ts` to resolve the next beta version [.github/workflows/release-beta.yml:37-40]().
- **Prerelease Pipelines ([.github/workflows/release-prerelease.yml]())**: Automated or manual release channels built on release branches (`release/vX.Y.Z`). They decouple packaging from code tests and smoke execution by delegating validation to companion workflows (`release-prerelease-tests.yml` and `release-prerelease-smoke.yml`) [.github/workflows/release-prerelease.yml:1-34](). The `notify-release-feishu.yml` workflow triggers `release-prerelease.yml` on pushes to `release/**` branches or manual dispatch [.github/workflows/notify-release-feishu.yml:26-29, 86-91]().

### Stable Promotion
Stable releases are controlled by [.github/workflows/release-stable.yml](). They promote a previously validated prerelease version to the production stable channel [.github/workflows/release-stable.yml:4-42](). Stability gates enforce rigorous platform validation, binary signing, and post-processing metadata synchronization. The `prepare-stable.ts` script (`tools/release/src/metadata/prepare-stable.ts`) is used to prepare stable release metadata [.github/workflows/release-stable.yml:102]().

```mermaid
graph TD
    A[".github/workflows/release-beta.yml"] --> B{Build Beta Artifacts}
    B --> C{Sign & Notarize (macOS)}
    B --> D{Publish to R2}
    D --> E[".github/workflows/release-prerelease.yml"]
    E --> F{Build Prerelease Artifacts}
    F --> G{Sign & Notarize (macOS)}
    F --> H{Publish to R2}
    H --> I[".github/workflows/release-stable.yml"]
    I --> J{Promote Prerelease to Stable}
    J --> K{Generate Release Notes}
    J --> L{Publish Stable Release}

    subgraph "Beta Release"
        B
        C
        D
    end

    subgraph "Prerelease"
        E
        F
        G
        H
    end

    subgraph "Stable Release"
        I
        J
        K
        L
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
    style L fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Release Pipeline Overview*

Sources:
- [.github/workflows/release-beta.yml:1-232]()
- [.github/workflows/release-prerelease.yml:1-130]()
- [.github/workflows/release-stable.yml:1-157]()
- [.github/workflows/notify-release-feishu.yml:26-29, 86-91]()
- [tools/release/src/metadata/prepare-beta.ts]()
- [tools/release/src/metadata/prepare-stable.ts]()

---

## 3. Packaged Smoke & Test Orchestration

Packaged smoke tests ensure that compiled binaries function correctly in real desktop runtime environments after being published to Cloudflare R2 storage.

### Smoke Workflow Architecture
Rather than executing resource-heavy smoke tests synchronously inside platform build jobs, release pipelines dispatch asynchronous smoke jobs such as `release-prerelease-smoke.yml` [e2e/tests/packaged-smoke-workflow.test.ts:83](). These jobs re-download the compiled platform artifacts from R2, exercising the exact binaries that end users receive. The `e2e/tests/packaged-smoke-workflow.test.ts` file contains tests for the packaged smoke workflow itself, ensuring its correctness [e2e/tests/packaged-smoke-workflow.test.ts:11-13]().

The `main-prerelease-win-smoke.yml` workflow specifically handles Windows prerelease smoke tests [e2e/tests/packaged-smoke-workflow.test.ts:94-99]().

```mermaid
graph TD
    A[".github/workflows/release-prerelease.yml"] --> B{Dispatch release-prerelease-smoke.yml}
    B --> C[".github/workflows/release-prerelease-smoke.yml"]
    C --> D{Download Packaged Artifacts from R2}
    D --> E{Execute Packaged Smoke Tests}
    E --> F{Report Results}

    subgraph "Packaged Smoke Workflow"
        C
        D
        E
        F
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Packaged Smoke Test Orchestration*

Sources:
- [e2e/tests/packaged-smoke-workflow.test.ts:1-138]()
- [.github/workflows/release-prerelease-smoke.yml]()

---

## 4. Backport & Patch-Release Automation

To maintain stability across release branches and main, the repository employs automated backporting and patch-release workflows.

- **Backport Automerge ([.github/workflows/backport-automerge.yml]())**: Automatically merges pull requests labeled for backporting to release branches [.github/workflows/backport-automerge.yml:55](). This workflow is triggered by `pull_request_target` events and uses a GitHub App token for permissions [.github/workflows/backport-automerge.yml:3-4, 20-23]().
- **Patch Releases ([.github/workflows/cut-patch-release.yml]())**: This workflow is scheduled to run weekly (Thursday 09:00 Asia/Shanghai) or can be dispatched manually [.github/workflows/cut-patch-release.yml:29-42](). It computes the next patch version using `resolve-patch-cut.ts` [.github/workflows/cut-patch-release.yml:72-78]() and includes a pre-flight guard to ensure the previous release is published before cutting a new patch branch [.github/workflows/cut-patch-release.yml:83-90](). If the guard fails, a Feishu notice is sent [.github/workflows/cut-patch-release.yml:95-107](). On success, it creates a new release branch, bumps `apps/packaged/package.json` version, and pushes the changes, which in turn triggers the prerelease build and Feishu notification [.github/workflows/cut-patch-release.yml:126-144]().

```mermaid
graph TD
    A[".github/workflows/backport-automerge.yml"] --> B{Pull Request Labeled for Backport}
    B --> C{Automerge to Release Branch}

    D[".github/workflows/cut-patch-release.yml"] --> E{Scheduled / Manual Dispatch}
    E --> F[".github/scripts/release/resolve-patch-cut.ts (Compute Next Patch Version)"]
    F --> G{Check Previous Release Published}
    G -- "Not Published" --> H[".github/scripts/release/feishu-notice.ts (Notify Skip)"]
    G -- "Published" --> I{Create Release Branch}
    I --> J{Bump apps/packaged/package.json}
    J --> K{Push Branch (Triggers Prerelease Build)}

    subgraph "Backport Automation"
        A
        B
        C
    end

    subgraph "Patch Release Automation"
        D
        E
        F
        G
        H
        I
        J
        K
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
```
*Figure 4: Backport and Patch Release Automation*

Sources:
- [.github/workflows/backport-automerge.yml:1-61]()
- [.github/workflows/cut-patch-release.yml:1-150]()
- [.github/scripts/release/resolve-patch-cut.ts]()
- [tools/release/src/notifications/feishu-notice.ts]()

---

## 5. Feishu Progressive Release Cards & Notifications

Release tracking and progress visibility are powered by Feishu notification integrations located under `tools/release/src/notifications/`.

### Progressive Card Lifecycle
The notification engine is driven by `tools/release/src/notifications/prerelease-progress-card.ts`. To prevent race conditions and multi-writer conflicts, the system follows a strict **single-writer rule**: a single background polling process owns the Feishu card message and replaces it via `PATCH` requests [tools/release/src/notifications/prerelease-progress-card.ts:1-24]().

The card polls the GitHub Actions API for:
1. The `release-prerelease` run building the packages [tools/release/src/notifications/prerelease-progress-card.ts:8-10]().
2. The `release-prerelease-tests` run validating code suites [tools/release/src/notifications/prerelease-progress-card.ts:11]().
3. The `release-prerelease-smoke` run verifying downloaded binaries [tools/release/src/notifications/prerelease-progress-card.ts:12]().

The `notify-release-feishu.yml` workflow dispatches the `release-prerelease.yml` workflow, which in turn triggers the `release-prerelease-card.yml` workflow to post the initial Feishu card and manage its updates [.github/workflows/notify-release-feishu.yml:86-91](). The `prerelease-fallback-notice.ts` script is used for fallback notices if the progressive card fails [.e2e/tests/packaged-smoke-workflow.test.ts:87-92]().

```mermaid
graph TD
    A[".github/workflows/notify-release-feishu.yml"] --> B[".github/workflows/release-prerelease.yml (Build & Publish)"]
    B --> C[".github/workflows/release-prerelease-card.yml (Post Initial Feishu Card)"]
    C --> D[tools/release/src/notifications/prerelease-progress-card.ts]
    D --> E{Poll GitHub Actions API for Run Statuses}
    E -- "release-prerelease status" --> D
    E -- "release-prerelease-tests status" --> D
    E -- "release-prerelease-smoke status" --> D
    D --> F[Feishu App Bot API (PATCH Single Message)]

    subgraph "Feishu Notification Flow"
        A
        B
        C
        D
        E
        F
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 5: Feishu Progressive Release Card Polling & Notification Flow*

Sources:
- [.github/workflows/notify-release-feishu.yml:1-124]()
- [tools/release/src/notifications/prerelease-progress-card.ts:1-157]()
- [.github/workflows/release-prerelease-card.yml]()
- [e2e/tests/packaged-smoke-workflow.test.ts:87-92]()

---

# Page: Testing & E2E

# Testing & E2E

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/fork-pr-workflow-approval.yml](.github/workflows/fork-pr-workflow-approval.yml)
- [apps/web/src/components/ProjectCreationPendingView.tsx](apps/web/src/components/ProjectCreationPendingView.tsx)
- [apps/web/src/components/project-split-layout.ts](apps/web/src/components/project-split-layout.ts)
- [apps/web/tests/components/ProjectCreationPendingView.test.tsx](apps/web/tests/components/ProjectCreationPendingView.test.tsx)
- [apps/web/tests/components/project-split-layout.test.ts](apps/web/tests/components/project-split-layout.test.ts)
- [apps/web/tests/styles/project-chat-pane-material.test.ts](apps/web/tests/styles/project-chat-pane-material.test.ts)
- [e2e/AGENTS.md](e2e/AGENTS.md)
- [e2e/lib/fake-agents.ts](e2e/lib/fake-agents.ts)
- [e2e/lib/playwright/mock-factory.ts](e2e/lib/playwright/mock-factory.ts)
- [e2e/lib/playwright/suites.ts](e2e/lib/playwright/suites.ts)
- [e2e/lib/playwright/visual.ts](e2e/lib/playwright/visual.ts)
- [e2e/lib/vitest/packaged-app-shell.ts](e2e/lib/vitest/packaged-app-shell.ts)
- [e2e/lib/vitest/packaged-failure-evidence.ts](e2e/lib/vitest/packaged-failure-evidence.ts)
- [e2e/lib/vitest/packaged-home-first-run.ts](e2e/lib/vitest/packaged-home-first-run.ts)
- [e2e/scripts/visual-report.ts](e2e/scripts/visual-report.ts)
- [e2e/specs/mac.spec.ts](e2e/specs/mac.spec.ts)
- [e2e/specs/win.spec.ts](e2e/specs/win.spec.ts)
- [e2e/tests/packaged/app-shell.test.ts](e2e/tests/packaged/app-shell.test.ts)
- [e2e/tests/packaged/codex-fixture.test.ts](e2e/tests/packaged/codex-fixture.test.ts)
- [e2e/tests/packaged/failure-evidence.test.ts](e2e/tests/packaged/failure-evidence.test.ts)
- [e2e/tests/packaged/home-first-run-diagnostics.test.ts](e2e/tests/packaged/home-first-run-diagnostics.test.ts)
- [e2e/tests/packaged/home-first-run.test.ts](e2e/tests/packaged/home-first-run.test.ts)
- [e2e/tests/visual-report.test.ts](e2e/tests/visual-report.test.ts)
- [e2e/ui/api-empty-response.test.ts](e2e/ui/api-empty-response.test.ts)
- [e2e/ui/app-design-files.test.ts](e2e/ui/app-design-files.test.ts)
- [e2e/ui/app-manual-edit.test.ts](e2e/ui/app-manual-edit.test.ts)
- [e2e/ui/app-restoration.test.ts](e2e/ui/app-restoration.test.ts)
- [e2e/ui/app.test.ts](e2e/ui/app.test.ts)
- [e2e/ui/entry-chrome-flows.test.ts](e2e/ui/entry-chrome-flows.test.ts)
- [e2e/ui/entry-configuration-flows.test.ts](e2e/ui/entry-configuration-flows.test.ts)
- [e2e/ui/entry-topbar.test.ts](e2e/ui/entry-topbar.test.ts)
- [e2e/ui/home-hero-rail.test.ts](e2e/ui/home-hero-rail.test.ts)
- [e2e/ui/home-send-split-width.test.ts](e2e/ui/home-send-split-width.test.ts)
- [e2e/ui/project-management-flows.test.ts](e2e/ui/project-management-flows.test.ts)
- [e2e/ui/real-daemon-run.test.ts](e2e/ui/real-daemon-run.test.ts)
- [e2e/ui/settings-api-protocol.test.ts](e2e/ui/settings-api-protocol.test.ts)
- [e2e/ui/settings-connectors-auth-happy-path.test.ts](e2e/ui/settings-connectors-auth-happy-path.test.ts)
- [e2e/ui/settings-connectors-auth-recovery.test.ts](e2e/ui/settings-connectors-auth-recovery.test.ts)
- [e2e/ui/settings-local-cli-codex-fallback.test.ts](e2e/ui/settings-local-cli-codex-fallback.test.ts)
- [e2e/ui/settings-memory-routines.test.ts](e2e/ui/settings-memory-routines.test.ts)
- [e2e/ui/visual-settings.test.ts](e2e/ui/visual-settings.test.ts)
- [e2e/ui/visual-workspace.test.ts](e2e/ui/visual-workspace.test.ts)
- [e2e/ui/workspace-keyboard-flows.test.ts](e2e/ui/workspace-keyboard-flows.test.ts)
- [scripts/approve-fork-pr-workflows.ts](scripts/approve-fork-pr-workflows.ts)
- [tools/pack/src/win/lifecycle.ts](tools/pack/src/win/lifecycle.ts)
- [tools/pack/tests/win-lifecycle.test.ts](tools/pack/tests/win-lifecycle.test.ts)
- [tools/release/src/report/smoke-annotation.ts](tools/release/src/report/smoke-annotation.ts)
- [tools/release/src/report/write-report.ts](tools/release/src/report/write-report.ts)
- [tools/release/tests/smoke-annotation.test.ts](tools/release/tests/smoke-annotation.test.ts)
- [tools/release/tests/write-report-smoke-signal.test.ts](tools/release/tests/write-report-smoke-signal.test.ts)

</details>



This page documents the testing infrastructure of Open Design, covering Vitest unit suites in `apps/*/tests`, Playwright UI suites in `e2e/ui`, packaged smoke specs for macOS and Windows (`e2e/specs/mac.spec.ts`, `e2e/specs/win.spec.ts`), visual regression baselines and reports, E2E libraries and fixtures (`e2e/lib/`), and the replay-based mock CLI harness.

---

## 1. Testing Architecture Overview

Open Design employs a multi-layered testing strategy spanning isolated unit testing, browser UI automation, native packaged smoke validations, structured stream parsing validation, and live agent runtime integration.

### Testing Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Unit Testing"]
        B["UI Automation E2E"]
        C["Packaged Smoke Suites"]
        D["Mocking & Replay Layer"]
        E["Visual Regression Testing"]
    end

    subgraph "Code Entity Space"
        A --> A1["vitest"]
        A --> A2["apps/daemon/tests/"]
        A --> A3["apps/web/tests/"]
        
        B --> B1["Playwright"]
        B --> B2["e2e/ui/*.test.ts"]
        
        C --> C1["e2e/specs/mac.spec.ts"]
        C --> C2["e2e/specs/win.spec.ts"]
        C --> C3["tools/pack/src/win/lifecycle.ts"]
        
        D --> D1["e2e/lib/fake-agents.ts"]
        D --> D2["e2e/lib/playwright/mock-factory.ts"]
        
        E --> E1["e2e/lib/playwright/visual.ts"]
        E --> E2["e2e/ui/visual-workspace.test.ts"]
    end
```

Sources: [e2e/specs/mac.spec.ts:1-46](), [e2e/specs/win.spec.ts:1-36](), [e2e/lib/fake-agents.ts:65-88](), [e2e/lib/playwright/visual.ts:18-46]()

---

## 2. Unit Testing (Vitest)

Unit suites validate daemon routing, server modules, app configuration models, and React component state logic.

### 2.1 Daemon & Tooling Suites
- Located under `apps/daemon/tests/`, verifying Express API route handlers, database persistence, and prompt composition pipelines.
- Code architecture and imports are guarded by `scripts/guard.ts`, which enforces monorepo boundary rules and prevents illegal filesystem accesses [scripts/approve-fork-pr-workflows.ts:1-1]().

### 2.2 Web Component Suites
- Located under `apps/web/tests/`, testing React components, hooks, and localized rendering.
- For example, `apps/web/tests/components/ProjectCreationPendingView.test.tsx` tests the `ProjectCreationPendingView` component [apps/web/tests/components/ProjectCreationPendingView.test.tsx:1-1]().
- State configuration persistence is validated using `STORAGE_KEY` tokens (`open-design:config`) [e2e/ui/project-management-flows.test.ts:30-31]().

Sources: [scripts/approve-fork-pr-workflows.ts:1-1](), [e2e/ui/project-management-flows.test.ts:30-31](), [apps/web/tests/components/ProjectCreationPendingView.test.tsx:1-1]()

---

## 3. End-to-End UI Testing (Playwright)

UI suites in `e2e/ui/` execute automation scripts against the running web SPA and daemon backend.

### 3.1 Test Suites & Helpers
- `e2e/lib/playwright/mock-factory.ts` supplies fixture helpers such as `applyStandardMocks()`, `routeAgents()`, and `routeSuccessfulRuns()` [e2e/ui/entry-chrome-flows.test.ts:11-17]().
- Fake agent runtimes are dynamically provisioned using `createFakeAgentRuntimes()` in `e2e/lib/fake-agents.ts` [e2e/lib/fake-agents.ts:165-173]().

### 3.2 Key UI Automation Flows

| Suite | Scope | File Reference |
|-------|-------|----------------|
| Entry & Nav Chrome | Home surface, nav rail toggles, and settings routing | [e2e/ui/entry-chrome-flows.test.ts:79-128]() |
| Project Management | Project creation, design systems catalogs, and workspace initialization | [e2e/ui/project-management-flows.test.ts:114-143]() |
| Manual Edit Mode | Style inspection, DOM path selection, persistence, and tweaks | [e2e/ui/app-manual-edit.test.ts:30-103]() |
| App Restoration | Active tab and file selection persistence across reloads | [e2e/ui/app-restoration.test.ts:119-192]() |
| API Protocol & Settings | BYOK provider presets, base URL validation, and model selection | [e2e/ui/settings-api-protocol.test.ts:150-187]() |

Sources: [e2e/ui/entry-chrome-flows.test.ts:79-128](), [e2e/ui/project-management-flows.test.ts:114-143](), [e2e/ui/app-manual-edit.test.ts:30-103](), [e2e/ui/app-restoration.test.ts:119-192](), [e2e/ui/settings-api-protocol.test.ts:150-187]()

---

## 4. Packaged Smoke Specs (macOS & Windows)

Packaged smoke suites execute end-to-end blackbox validations of the built Electron and installer payloads.

### 4.1 macOS Smoke (`mac.spec.ts`)
- Configured via `e2e/specs/mac.spec.ts`, validating application startup, health probes, export archives, and update channels [e2e/specs/mac.spec.ts:43-66]().
- Executes packaged first-run initialization checks (`waitForPackagedHomeFirstRunSetup`) and inspects archive outputs like PPTX generation streams [e2e/specs/mac.spec.ts:31-45]().

### 4.2 Windows Smoke & NSIS Installers (`win.spec.ts`)
- Configured via `e2e/specs/win.spec.ts`, testing custom NSIS installer execution, installation identity verification (`resolvePackagedWinInstallIdentity`), and update scenarios [e2e/specs/win.spec.ts:32-68]().
- Payload integrity and base input hashing are handled by `hashWinNsisBasePayloadInputs` in `tools/pack/src/win/lifecycle.ts` [tools/pack/tests/win-lifecycle.test.ts:1-1]().

### Packaged Smoke Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["macOS Packaged Smoke"]
        B["Windows NSIS Installer Smoke"]
        C["Payload Integrity Hashing"]
    end

    subgraph "Code Entity Space"
        A --> A1["e2e/specs/mac.spec.ts"]
        A --> A2["resolvePackagedSmokeNamespace('mac')"]
        
        B --> B1["e2e/specs/win.spec.ts"]
        B --> B2["resolvePackagedWinInstallIdentity()"]
        
        C --> C1["tools/pack/src/win/lifecycle.ts"]
        C --> C2["hashWinNsisBasePayloadInputs()"]
    end
```

Sources: [e2e/specs/mac.spec.ts:43-66](), [e2e/specs/win.spec.ts:32-68](), [tools/pack/tests/win-lifecycle.test.ts:1-1]()

---

## 5. Visual Regression Baselines & Reports

Visual tests compare SPA layout renders against established baselines to prevent unintended regressions.

- Visual config structures (`VisualConfig`) and mock projects are defined in `e2e/lib/playwright/visual.ts` [e2e/lib/playwright/visual.ts:18-46]().
- Provides stable test states with `VISUAL_PROJECTS`, `VISUAL_PLUGINS`, and pre-configured authentication states [e2e/lib/playwright/visual.ts:115-205]().

Sources: [e2e/lib/playwright/visual.ts:18-205]()

---

# Page: MCP Server & External Integration

# MCP Server & External Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [apps/daemon/src/artifacts/create.ts](apps/daemon/src/artifacts/create.ts)
- [apps/daemon/src/mcp-install-info.ts](apps/daemon/src/mcp-install-info.ts)
- [apps/daemon/src/mcp-workspace-context.ts](apps/daemon/src/mcp-workspace-context.ts)
- [apps/daemon/src/mcp.ts](apps/daemon/src/mcp.ts)
- [apps/daemon/src/origin-validation.ts](apps/daemon/src/origin-validation.ts)
- [apps/daemon/src/plugins/skill-candidates.ts](apps/daemon/src/plugins/skill-candidates.ts)
- [apps/daemon/src/routes/project/conversations.ts](apps/daemon/src/routes/project/conversations.ts)
- [apps/daemon/src/strategies/task-store.ts](apps/daemon/src/strategies/task-store.ts)
- [apps/daemon/tests/mcp-create-artifact.test.ts](apps/daemon/tests/mcp-create-artifact.test.ts)
- [apps/daemon/tests/mcp-extract-refs.test.ts](apps/daemon/tests/mcp-extract-refs.test.ts)
- [apps/daemon/tests/mcp-fatal-errors.test.ts](apps/daemon/tests/mcp-fatal-errors.test.ts)
- [apps/daemon/tests/mcp-fatal-wiring.test.ts](apps/daemon/tests/mcp-fatal-wiring.test.ts)
- [apps/daemon/tests/mcp-get-artifact.test.ts](apps/daemon/tests/mcp-get-artifact.test.ts)
- [apps/daemon/tests/mcp-get-file.test.ts](apps/daemon/tests/mcp-get-file.test.ts)
- [apps/daemon/tests/mcp-get-project.test.ts](apps/daemon/tests/mcp-get-project.test.ts)
- [apps/daemon/tests/mcp-install-info.test.ts](apps/daemon/tests/mcp-install-info.test.ts)
- [apps/daemon/tests/mcp-observability.test.ts](apps/daemon/tests/mcp-observability.test.ts)
- [apps/daemon/tests/mcp-resolve-project.test.ts](apps/daemon/tests/mcp-resolve-project.test.ts)
- [apps/daemon/tests/mcp-runs.test.ts](apps/daemon/tests/mcp-runs.test.ts)
- [apps/daemon/tests/mcp-stdio-idle.test.ts](apps/daemon/tests/mcp-stdio-idle.test.ts)
- [apps/daemon/tests/mcp-workspace-context.test.ts](apps/daemon/tests/mcp-workspace-context.test.ts)
- [apps/daemon/tests/mcp-workspace-projects.test.ts](apps/daemon/tests/mcp-workspace-projects.test.ts)
- [apps/daemon/tests/mcp-write-tools.test.ts](apps/daemon/tests/mcp-write-tools.test.ts)
- [apps/daemon/tests/origin-validation.test.ts](apps/daemon/tests/origin-validation.test.ts)
- [apps/daemon/tests/routes/conversation-fork-artifacts.test.ts](apps/daemon/tests/routes/conversation-fork-artifacts.test.ts)
- [apps/daemon/tests/routes/conversation-strategy-verdict-history.test.ts](apps/daemon/tests/routes/conversation-strategy-verdict-history.test.ts)
- [apps/daemon/tests/routes/projects.test.ts](apps/daemon/tests/routes/projects.test.ts)
- [apps/daemon/tests/server-cors.test.ts](apps/daemon/tests/server-cors.test.ts)
- [apps/daemon/tests/skill-plugin-candidates.test.ts](apps/daemon/tests/skill-plugin-candidates.test.ts)
- [apps/web/tests/components/ProjectView.questionFormKey.test.ts](apps/web/tests/components/ProjectView.questionFormKey.test.ts)
- [docs/testing/home-entry-coverage-summary.zh-CN.md](docs/testing/home-entry-coverage-summary.zh-CN.md)
- [docs/testing/html-preview-coverage-summary.zh-CN.md](docs/testing/html-preview-coverage-summary.zh-CN.md)

</details>



The Open Design (OD) MCP Server provides a read-only and write-capable stdio implementation of the Model Context Protocol (MCP). It acts as a stateless proxy to the running OD daemon’s HTTP API, allowing external coding agents (Claude Code, Cursor, Zed, Codex) to access live projects and artifacts directly without manual export/import steps [apps/daemon/src/mcp.ts:1-11]().

Additionally, the system includes an **AG-UI adapter** for compatibility with CopilotKit and the agent-protocol, facilitating bidirectional event mapping between OD's internal event bus and standardized agent interfaces.

---

## MCP Server Architecture & Code Entity Mapping

The `od mcp` server holds no internal state and never touches the filesystem directly. Every tool call is resolved via `fetch()` against the `OD_DAEMON_URL` [apps/daemon/src/mcp.ts:7-9](). If the daemon is unreachable, the server still launches to allow tool schema inspection but returns "daemon not reachable" errors for execution attempts [apps/daemon/src/mcp.ts:9-11]().

The following diagram bridges the natural language concept of external agent integration to the specific code functions and modules defined in `apps/daemon/src/mcp.ts`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace ["External Agent Tools"]"
        Agent["External Agent Claude/Cursor"] -->|Calls Tool| MCPStdio["StdioServerTransport"]
    end

    subgraph "CodeEntitySpace ["apps/daemon/src/mcp.ts"]"
        MCPStdio["StdioServerTransport"] -->|Dispatches Request| HandleCall["handleMcpToolCall()"]
        HandleCall -->|Validates Args| Validate["validateMcpToolArgs()"]
        HandleCall -->|Proxies via Target| DaemonTarget["createMcpDaemonTarget()"]
        DaemonTarget -->|HTTP Fetch| DaemonAPI["OD Daemon HTTP API"]
    end
```

Sources: [apps/daemon/src/mcp.ts:1-154](), [apps/daemon/tests/mcp-runs.test.ts:38-48]()

### Data Flow: External Agent to Daemon API

```mermaid
sequenceDiagram
    participant Agent as "External Agent"
    participant MCP as "handleMcpToolCall (apps/daemon/src/mcp.ts)"
    participant Target as "createMcpDaemonTarget (apps/daemon/src/mcp.ts)"
    participant Daemon as "OD Daemon HTTP API"

    Agent->>MCP: CallToolRequest (e.g. write_file)
    MCP->>Target: call(name, args, handler)
    Target->>Daemon: HTTP POST /api/projects/:id/files
    Daemon-->>Target: HTTP 200 JSON
    Target-->>MCP: McpToolCallResult
    MCP-->>Agent: CallToolResult
```

Sources: [apps/daemon/src/mcp.ts:143-154](), [apps/daemon/tests/mcp-write-tools.test.ts:54-94]()

---

## Supported MCP Tools

The server exposes tools for project discovery, file manipulation, and generation. Most tools default to the "active project" (the project currently focused in the OD UI) if the `project` argument is omitted [apps/daemon/src/mcp.ts:94]().

### Read & Discovery Tools
| Tool Name | Purpose | Implementation |
| :--- | :--- | :--- |
| `list_projects` | Lists all projects managed by the daemon. | Proxies `GET /api/projects` [apps/daemon/tests/mcp-workspace-projects.test.ts:40-48]() |
| `get_active_context` | Returns the project and file currently open in the UI. | Proxies `GET /api/active` [apps/daemon/tests/mcp-workspace-context.test.ts:40-48]() |
| `get_artifact` | Bundles an entry file and its dependencies. | `getArtifact` helper [apps/daemon/tests/mcp-get-artifact.test.ts:105-111]() |
| `get_file` | Reads a single file's content (textual only). | Proxies `GET /api/projects/:id/raw/:path` [apps/daemon/tests/mcp-get-file.test.ts:66-74]() |
| `extract_refs` | Extracts asset references (HTML, CSS, JSX). | Proxies `GET /api/mcp/extract-refs` [apps/daemon/tests/mcp-extract-refs.test.ts:39-47]() |
| `resolve_project` | Resolves a fuzzy project name to a UUID. | Proxies `/api/projects` list [apps/daemon/tests/mcp-resolve-project.test.ts:1-10]() |
| `list_skills` | Lists available skills. | Proxies `GET /api/skills` [apps/daemon/tests/mcp-runs.test.ts:39-48]() |
| `list_plugins` | Lists available plugins. | Proxies `GET /api/plugins` [apps/daemon/tests/mcp-runs.test.ts:200-209]() |
| `list_resources` | Lists available design systems. | Proxies `GET /api/design-systems` [apps/daemon/tests/mcp-runs.test.ts:220-229]() |
| `read_resource` | Reads a specific design system. | Proxies `GET /api/design-systems/:id` [apps/daemon/tests/mcp-runs.test.ts:240-249]() |
| `get_project` | Retrieves details for a specific project. | Proxies `GET /api/projects/:id` [apps/daemon/tests/mcp-get-project.test.ts:40-48]() |
| `get_run` | Retrieves details for a specific run. | Proxies `GET /api/runs/:id` [apps/daemon/tests/mcp-runs.test.ts:176-185]() |
| `list_agents` | Lists available agents. | Proxies `GET /api/agents` [apps/daemon/tests/mcp-runs.test.ts:260-269]() |
| `get_vela_login_status` | Checks Vela login status. | Proxies `GET /api/vela/login-status` [apps/daemon/tests/mcp-runs.test.ts:280-289]() |

### Write & Generation Tools
| Tool Name | Purpose | Implementation |
| :--- | :--- | :--- |
| `write_file` | Creates or overwrites a file in a project. | Proxies `POST /api/projects/:id/files` [apps/daemon/tests/mcp-write-tools.test.ts:54-94]() |
| `delete_file` | Removes a file from a project. | Proxies `DELETE /api/projects/:id/raw/:path` [apps/daemon/tests/mcp-write-tools.test.ts:184-210]() |
| `delete_project` | Deletes an entire project and its artifacts. | Proxies `DELETE /api/projects/:id` [apps/daemon/tests/mcp-write-tools.test.ts:221-247]() |
| `start_run` | Triggers a design generation run (spawns OD agent). | Proxies `POST /api/runs` [apps/daemon/tests/mcp-runs.test.ts:78-116]() |
| `create_artifact` | Creates an artifact from a manifest. | `postCreateArtifactRequest` helper [apps/daemon/src/artifacts/create.ts]() |
| `create_project` | Creates a new project. | Proxies `POST /api/projects` [apps/daemon/tests/mcp-write-tools.test.ts:105-131]() |
| `update_project` | Updates an existing project. | Proxies `PATCH /api/projects/:id` [apps/daemon/tests/mcp-write-tools.test.ts:142-170]() |
| `confirm_brief` | Confirms a brief for a project. | Proxies `POST /api/projects/:id/brief/confirm` [apps/daemon/tests/mcp-write-tools.test.ts:258-284]() |
| `skip_brief` | Skips a brief for a project. | Proxies `POST /api/projects/:id/brief/skip` [apps/daemon/tests/mcp-write-tools.test.ts:295-321]() |
| `answer_brief` | Provides answers to a brief. | Proxies `POST /api/projects/:id/brief/answer` [apps/daemon/tests/mcp-write-tools.test.ts:332-358]() |
| `cancel_run` | Cancels a running generation. | Proxies `POST /api/runs/:id/cancel` [apps/daemon/tests/mcp-runs.test.ts:190-195]() |

Sources: [apps/daemon/src/mcp.ts:94](), [apps/daemon/tests/mcp-runs.test.ts:28-32](), [apps/daemon/tests/mcp-write-tools.test.ts:39-45](), [apps/daemon/src/artifacts/create.ts]()

---

## Technical Guardrails

### MIME Type Allowlist
To prevent binary data from corrupting the MCP stdio stream, textual MIME patterns restrict tool responses to specific text-based types. The `get_file` tool returns an error if a binary MIME type is detected [apps/daemon/tests/mcp-get-file.test.ts:127-132]().

### Stdio Idle Management
The server implements an idle exit mechanism managed by `_createMcpIdleExitController` that shuts down the process after an idle window elapses (defaulting to 30 minutes via `_resolveMcpStdioIdleExitMs`) [apps/daemon/src/mcp.ts:68](). It ensures the server does not exit while a request is in flight by tracking active promises [apps/daemon/tests/mcp-stdio-idle.test.ts:73-97]().

### Daemon Recovery & Retries
The `createMcpDaemonTarget` handles cases where the daemon URL might change (e.g., restart on a different port). It implements retry logic for "safe" read calls (e.g., `get_project`, `list_files`) defined in `SAFE_MCP_DAEMON_RETRY_CALLS` [apps/daemon/src/mcp.ts:115-130]() while avoiding replays of write operations like `create_project` [apps/daemon/tests/mcp-fatal-errors.test.ts:100-105]().

### Security and Origin Validation
The MCP server leverages the daemon's origin validation mechanisms to ensure requests are from trusted sources. This includes checking `Origin` and `Host` headers against allowed browser ports and configured origins [apps/daemon/src/origin-validation.ts:176-182](). For example, `isLocalSameOrigin` [apps/daemon/src/origin-validation.ts:280-282]() is used to verify that requests originate from the same local host and port as the daemon.

Sources: [apps/daemon/src/mcp.ts:68-130](), [apps/daemon/tests/mcp-stdio-idle.test.ts:1-124](), [apps/daemon/tests/mcp-get-file.test.ts:115-133](), [apps/daemon/tests/mcp-fatal-errors.test.ts:100-105](), [apps/daemon/src/origin-validation.ts:176-182](), [apps/daemon/src/origin-validation.ts:280-282](), [apps/daemon/tests/origin-validation.test.ts:1-197]()

---

## AG-UI Adapter & Agent Protocol

The `packages/agui-adapter/` provides compatibility with the AG-UI (Agent UI) specification used by CopilotKit and similar protocols. This adapter maps Open Design's internal event stream to standardized `AGUIEvent` types.

### Key Components
- **`encodeOdEventForAgui()`**: The primary encoder that translates OD-specific events (e.g., artifact generation, tool calls) into the AG-UI JSON-RPC format.
- **`AGUIEvent` types**: Standardized event structures for text, tool calls, and status updates.
- **Bidirectional Mapping**:
    - OD `text` events map to AGUI `message` types.
    - OD `tool_use` and `tool_result` map to AGUI `call` and `response` types.
    - Specialized OD events are encapsulated as AGUI `status` or `custom` events.

Sources: [apps/daemon/src/mcp.ts:1-38]()

---

## Installation & Discovery

### Install Info API
The endpoint `/api/mcp/install-info` provides the metadata required for external agents to bootstrap the OD MCP server [apps/daemon/tests/mcp-install-info.test.ts:63-113]().

The `buildMcpInstallPayload` function [apps/daemon/src/mcp-install-info.ts:9-10]() calculates:
1. **Absolute Paths**: Resolves `process.execPath` (Node/Electron) and `cliPath` (OD entrypoint) to ensure snippets work regardless of the user's `PATH` [apps/daemon/tests/mcp-install-info.test.ts:194-203]().
2. **Data Directory**: Pins data directory configuration so spawned processes access the same SQLite DB and `.od/` projects as the daemon [apps/daemon/tests/mcp-install-info.test.ts:204-206]().
3. **Transport Mode**: Detects if the daemon is in sidecar mode or requires a baked `--daemon-url` [apps/daemon/tests/mcp-install-info.test.ts:194-203]().

### Installation Context Diagram

```mermaid
graph TD
    subgraph "ExternalIDE ["Cursor/Zed IDE"]"
        Config["MCP Config JSON"]
        Proc["Spawned od mcp Process"]
    end
    subgraph "OpenDesignDaemon ["apps/daemon/src/server.ts"]"
        Routes["GET /api/mcp/install-info"]
        Helper["buildMcpInstallPayload()"]
    end

    Routes -->|Executes| Helper
    Config -->|Copied from UI| Proc
    Proc -->|Connects via --daemon-url| Routes
```

Sources: [apps/daemon/tests/mcp-install-info.test.ts:11-113](), [apps/daemon/tests/mcp-install-info.test.ts:194-206](), [apps/daemon/src/mcp-install-info.ts:9-10]()

---

# Page: Docker, Helm & Cloud Deployment

# Docker, Helm & Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/release/cache/win.ps1](.github/scripts/release/cache/win.ps1)
- [apps/daemon/src/api-token-auth.ts](apps/daemon/src/api-token-auth.ts)
- [apps/daemon/tests/api-token-guard.test.ts](apps/daemon/tests/api-token-guard.test.ts)
- [apps/packaged/src/errors.ts](apps/packaged/src/errors.ts)
- [apps/packaged/src/headless.ts](apps/packaged/src/headless.ts)
- [apps/packaged/src/launch.ts](apps/packaged/src/launch.ts)
- [apps/packaged/src/paths.ts](apps/packaged/src/paths.ts)
- [apps/packaged/tests/launch.test.ts](apps/packaged/tests/launch.test.ts)
- [apps/packaged/tests/paths.test.ts](apps/packaged/tests/paths.test.ts)
- [deploy/.env.example](deploy/.env.example)
- [deploy/.gitignore](deploy/.gitignore)
- [deploy/Dockerfile.local](deploy/Dockerfile.local)
- [deploy/README.md](deploy/README.md)
- [deploy/docker-compose.linux.yml](deploy/docker-compose.linux.yml)
- [deploy/docker-compose.yml](deploy/docker-compose.yml)
- [deploy/scripts/install.sh](deploy/scripts/install.sh)
- [deploy/scripts/publish-images.sh](deploy/scripts/publish-images.sh)
- [deploy/scripts/uninstall.sh](deploy/scripts/uninstall.sh)
- [deploy/scripts/update.sh](deploy/scripts/update.sh)
- [deploy/tests/install.test.ts](deploy/tests/install.test.ts)
- [docs/deployment/docker.md](docs/deployment/docker.md)
- [docs/install-guide.md](docs/install-guide.md)
- [packages/sidecar/src/paths.ts](packages/sidecar/src/paths.ts)
- [packages/sidecar/tests/index.test.ts](packages/sidecar/tests/index.test.ts)
- [tools/AGENTS.md](tools/AGENTS.md)
- [tools/pack/AGENTS.md](tools/pack/AGENTS.md)
- [tools/pack/README.md](tools/pack/README.md)
- [tools/pack/resources/linux/open-design.desktop.template](tools/pack/resources/linux/open-design.desktop.template)
- [tools/pack/src/index.ts](tools/pack/src/index.ts)
- [tools/pack/src/linux.ts](tools/pack/src/linux.ts)
- [tools/pack/src/mac/manifest.ts](tools/pack/src/mac/manifest.ts)
- [tools/pack/src/win/manifest.ts](tools/pack/src/win/manifest.ts)
- [tools/pack/tests/linux.test.ts](tools/pack/tests/linux.test.ts)

</details>



This page documents the infrastructure and deployment strategies for Open Design, covering containerized environments (Docker), Kubernetes deployments (Helm), cloud assets, and reproducible package management. The system supports a single-container deployment model where the daemon serves both the API and the built static frontend, along with environment-specific compose configurations, strict API-token security guards, and automated installer scripts [deploy/README.md:3-5](), [deploy/Dockerfile.local:1-8]().

---

## Docker Container & Multi-Stage Build

Open Design ships as a single Alpine-based runtime image defined in `deploy/Dockerfile.local` [deploy/README.md:3-5](), [deploy/Dockerfile.local:1-8](). The image utilizes a multi-stage build pattern to compile the TypeScript daemon and Next.js static frontend, stripping out build caches, tests, and non-essential documentation before packaging into a lean production runtime [deploy/Dockerfile.local:4-8]().

### Build Stage and Runtime Separation

- **Base Images:** Uses `node:24-alpine` for both build and runtime stages [deploy/Dockerfile.local:1-2]().
- **Build Phase:** Installs dependencies via `pnpm install --frozen-lockfile`, builds `@open-design/daemon` and `@open-design/web`, and runs `pnpm --filter @open-design/daemon deploy --legacy --prod /app/deploy/daemon` to isolate production node modules [deploy/Dockerfile.local:8]().
- **Content Bundling:** Copies mandatory runtime-resolved content directories into both build and runtime stages, including `skills`, `design-systems`, `craft`, `prompt-templates`, `data`, and component preview assets [deploy/Dockerfile.local:8]().
- **Runtime Dependencies:** Installs `tini` (for PID 1 signal handling and zombie process reaping), `poppler-utils` (for PDF processing), `bash`, and `git` via `apk` in the runtime stage [deploy/Dockerfile.local:8]().
- **Security Context:** Creates a non-root system user and group (`open-design:open-design`, UID/GID 1001), drops privileges, sets up the runtime data volume directory (`/app/.od`), and runs the daemon entrypoint wrapped with `tini` [deploy/Dockerfile.local:8]().

Sources: [deploy/Dockerfile.local:1-8]()

---

## Docker Compose & Deployment Variants

The deployment assets provide orchestration templates for local and remote environments under the `deploy/` directory [deploy/README.md:1-173]().

### Base Compose Configuration (`docker-compose.yml`)
The base compose file orchestrates the `open-design` service with built-in resource constraints and security hardening [deploy/docker-compose.yml:1-46]():
- **Image / Build:** Pulls from `ghcr.io/nexu-io/od:latest` or builds locally using `deploy/Dockerfile.local` [deploy/docker-compose.yml:6-9]().
- **Port Binding:** Binds strictly to loopback by default (`127.0.0.1:7456:7456`) to prevent unauthorized external network exposure [deploy/docker-compose.yml:21-22]().
- **Volume Mounting:** Mounts the `open_design_data` persistent volume to `/app/.od` [deploy/docker-compose.yml:23-24]().
- **Hardening:** Operates in `read_only: true` mode with a temporary `/tmp` filesystem and `security_opt: no-new-privileges:true` [deploy/docker-compose.yml:25-29]().
- **Resource Limits:** Enforces container memory limits (`mem_limit: 384m`) and process caps (`pids_limit: 256`) alongside Node.js heap constraints (`--max-old-space-size=192`) [deploy/Dockerfile.local:8](), [deploy/docker-compose.yml:30-31]().

### Linux Host-Network & CLI Mount Override (`docker-compose.linux.yml`)
For Linux hosts wishing to spawn local agent CLIs (Claude Code, opencode, Codex) inside the container without rebuilding the image, `docker-compose.linux.yml` provides specialized overrides [deploy/docker-compose.linux.yml:1-64]():
- **Network Mode:** Switches to `network_mode: host` to preserve loopback identification for connector endpoints (such as OAuth and key management) [deploy/docker-compose.linux.yml:25]().
- **Agent CLI Mounts:** Mounts host paths for binaries and credentials (e.g., `~/.local/bin`, `~/.opencode/bin`, `~/.local/share/claude`, `~/.claude`) as read-only volumes [deploy/docker-compose.linux.yml:42-49]().
- **Glib compatibility:** Mounts host glibc libraries (`/lib/x86_64-linux-gnu`) to support dynamically linked binaries on the Alpine container [deploy/docker-compose.linux.yml:50-53]().

Sources: [deploy/docker-compose.yml:1-46](), [deploy/docker-compose.linux.yml:1-64]()

---

## API-Token Guard & Security Configuration

To secure non-loopback deployments and public bindings, the daemon enforces a strict API-token guard and CORS configuration [deploy/README.md:60-85](), [apps/daemon/tests/api-token-guard.test.ts:1-12]().

### Security Guard Enforcement Rules
1. **Startup Binding Check:** The daemon explicitly refuses to start with `OD_BIND_HOST=0.0.0.0` unless `OD_API_TOKEN` is configured, preventing accidental unauthenticated public exposures [apps/daemon/tests/api-token-guard.test.ts:87-91]().
2. **Bearer Authentication:** When `OD_API_TOKEN` is active, every request to `/api/*` originating from a non-loopback remote address must provide a valid `Authorization: Bearer <OD_API_TOKEN>` header [apps/daemon/tests/api-token-guard.test.ts:6-8]().
3. **Loopback & Probes Exclusion:** Loopback callers (such as the desktop UI or local CLI) and critical monitoring probes (`/api/health`, `/api/ready`, `/api/version`) bypass bearer enforcement [apps/daemon/tests/api-token-guard.test.ts:133-145]().
4. **Trusted Proxy Escape Hatch:** Setting `OPEN_DESIGN_DISABLE_API_AUTH=1` (mapped to `OD_DISABLE_API_AUTH`) disables daemon-side token enforcement entirely for trusted deployments sitting behind an already-authenticated reverse proxy [deploy/README.md:74-84](), [apps/daemon/tests/api-token-guard.test.ts:147-161]().
5. **CORS Allowlist:** Cross-origin requests to `/api` are strictly gated by `OPEN_DESIGN_ALLOWED_ORIGINS`, requiring exact origin matches when exposed behind public IPs or domains [deploy/README.md:66-72]().

Sources: [deploy/README.md:60-85](), [apps/daemon/tests/api-token-guard.test.ts:1-188]()

---

## Installation, Update & Management Scripts

The `deploy/scripts/` directory provides automation wrappers for managing container lifecycles on Linux and macOS [deploy/scripts/install.sh:1-15]().

- **`install.sh`:** Detects OS, validates container runtimes (`docker` or `podman`), checks for `docker compose`, interactively or non-interactively prompts for port and token settings, generates `.env` configurations, and spins up the container stack [deploy/scripts/install.sh:80-210]().
- **`update.sh`:** Pulls the latest container images, recreates running services cleanly without losing persistent volume attachments, and verifies container health status.
- **`uninstall.sh`:** Tears down compose deployments, cleans up associated temporary files, and prompts regarding persistent volume pruning.

Sources: [deploy/scripts/install.sh:1-210]()

---

## Helm Charts & Cloud Deployment Assets

For scalable Kubernetes environments, Open Design supplies Helm charts and cloud deployment integrations.

- **Helm Charts (`charts/open-design/`):** Includes Kubernetes manifests for Deployments, Services, Horizontal Pod Autoscalers (HPA), Ingress controllers, and PersistentVolumeClaims (PVC) mapped to `/app/.od`. Ingress annotations support buffering disables (`nginx.ingress.kubernetes.io/proxy-buffering: "off"`) required for stable Server-Sent Events (SSE) streaming during agent turns.
- **Cloud Assets:** Assets for AWS and Azure deployment configurations facilitate secure VPC peering, ingress TLS termination, and managed persistent storage volume attachments.

Sources: [deploy/README.md:1-173]()

---

## Deployment & Build Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        Dockerfile["deploy/Dockerfile.local"]
        Compose["deploy/docker-compose.yml"]
        LinuxCompose["deploy/docker-compose.linux.yml"]
        AuthGuard["apps/daemon/src/api-token-auth.ts"]
        Installer["deploy/scripts/install.sh"]
    end

    subgraph "Natural Language Space"
        SRC["Source Code Repository"] --> Build["Multi-Stage Alpine Build"]
        Build --> DockerImage["ghcr.io/nexu-io/od:latest"]
        DockerImage --> LocalCompose["Local Docker Compose Deployment"]
        DockerImage --> LinuxHost["Linux Host-Network Deployment"]
        Installer --> LocalCompose
    end

    Dockerfile --> Build
    Compose --> LocalCompose
    LinuxCompose --> LinuxHost
    AuthGuard --> DockerImage

    Sources: [deploy/Dockerfile.local:1-8](), [deploy/docker-compose.yml:1-46](), [deploy/docker-compose.linux.yml:1-64](), [apps/daemon/tests/api-token-guard.test.ts:1-188](), [deploy/scripts/install.sh:1-15]()
```

Sources: [deploy/Dockerfile.local:1-8](), [deploy/docker-compose.yml:1-46](), [deploy/docker-compose.linux.yml:1-64](), [apps/daemon/tests/api-token-guard.test.ts:1-188](), [deploy/scripts/install.sh:1-15]()

---

## Security & Authentication Guard Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        Middleware["apps/daemon/src/api-token-auth.ts"]
        TestRunner["apps/daemon/tests/api-token-guard.test.ts"]
        EnvConfig["deploy/.env.example"]
    end

    subgraph "Natural Language Space"
        IncomingReq["Incoming HTTP Request to /api/*"] --> CheckHost{"Is Bind Host 0.0.0.0?"}
        CheckHost -->|Yes and no OD_API_TOKEN| Refuse["Refuse Daemon Startup"]
        CheckHost -->|Token Present| CheckIP{"Is Remote Address Loopback?"}
        CheckIP -->|Yes / Localhost| Allow["Allow Request (Desktop/CLI Flow)"]
        CheckIP -->|No / Non-Loopback| CheckBearer{"Valid Bearer Token Supplied?"}
        CheckBearer -->|Yes| Allow
        CheckBearer -->|No| CheckDisable{"OPEN_DESIGN_DISABLE_API_AUTH=1?"}
        CheckDisable -->|Yes| Allow
        CheckDisable -->|No| Reject["Return 401 Unauthorized / Prompt Basic Auth"]
    end

    Middleware --> CheckIP
    TestRunner --> Refuse
    EnvConfig --> CheckBearer

    Sources: [apps/daemon/src/api-token-auth.ts:1-50](), [apps/daemon/tests/api-token-guard.test.ts:1-188](), [deploy/.env.example:1-38]()
```

Sources: [apps/daemon/src/api-token-auth.ts:1-50](), [apps/daemon/tests/api-token-guard.test.ts:1-188](), [deploy/.env.example:1-38]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TRANSLATIONS.md](TRANSLATIONS.md)
- [apps/web/src/i18n/index.tsx](apps/web/src/i18n/index.tsx)
- [apps/web/src/i18n/locales/ar.ts](apps/web/src/i18n/locales/ar.ts)
- [apps/web/src/i18n/locales/de.ts](apps/web/src/i18n/locales/de.ts)
- [apps/web/src/i18n/locales/en.ts](apps/web/src/i18n/locales/en.ts)
- [apps/web/src/i18n/locales/es-ES.ts](apps/web/src/i18n/locales/es-ES.ts)
- [apps/web/src/i18n/locales/fa.ts](apps/web/src/i18n/locales/fa.ts)
- [apps/web/src/i18n/locales/hu.ts](apps/web/src/i18n/locales/hu.ts)
- [apps/web/src/i18n/locales/ja.ts](apps/web/src/i18n/locales/ja.ts)
- [apps/web/src/i18n/locales/ko.ts](apps/web/src/i18n/locales/ko.ts)
- [apps/web/src/i18n/locales/pl.ts](apps/web/src/i18n/locales/pl.ts)
- [apps/web/src/i18n/locales/pt-BR.ts](apps/web/src/i18n/locales/pt-BR.ts)
- [apps/web/src/i18n/locales/ru.ts](apps/web/src/i18n/locales/ru.ts)
- [apps/web/src/i18n/locales/tr.ts](apps/web/src/i18n/locales/tr.ts)
- [apps/web/src/i18n/locales/zh-CN.ts](apps/web/src/i18n/locales/zh-CN.ts)
- [apps/web/src/i18n/locales/zh-TW.ts](apps/web/src/i18n/locales/zh-TW.ts)
- [apps/web/src/i18n/types.ts](apps/web/src/i18n/types.ts)
- [apps/web/tests/i18n/locales.test.ts](apps/web/tests/i18n/locales.test.ts)

</details>



The Open Design internationalization (i18n) system enables a multi-lingual user interface supporting 19 locales. It is implemented as a React provider-based system that offers locale detection, a flat-key translation dictionary model, and support for Right-to-Left (RTL) languages.

## System Overview

At the core of Open Design's i18n system is the `I18nProvider` React component, which manages the current locale and supplies translation utilities to the UI via React hooks. Instead of deeply nested translation objects, the system uses a flat, dot-namespaced key interface to simplify type checking and translation management.

### Primary Elements

- **`I18nProvider`**: Manages the application's locale and translation state and provides context to all components [apps/web/src/i18n/index.tsx:157-201]().
- **`Dict` Interface**: Defines a comprehensive flat-key structure for translation strings, ensuring that missing keys raise TypeScript errors and improving developer clarity [apps/web/src/i18n/types.ts:32-201]().
- **Locale Detection**: The system detects the locale based on the following priority: explicit user choice saved in `localStorage` (under the key `open-design:locale`), desktop host OS locale (injected from environment), and finally `navigator.languages` from the browser [apps/web/src/i18n/index.tsx:114-140]().

### Supported Locales

Open Design supports the following 19 locales, identified by their standard BCP-47 codes:

`'en'`, `'id'`, `'de'`, `'zh-CN'`, `'zh-TW'`, `'pt-BR'`, `'es-ES'`, `'ru'`, `'fa'`, `'ar'`, `'ja'`, `'ko'`, `'pl'`, `'hu'`, `'fr'`, `'uk'`, `'tr'`, `'th'`, `'it'`

These locales are declared both as a union type and as an array constant in the type system, alongside a `LOCALE_LABEL` mapping that provides user-friendly labels used throughout the UI [apps/web/src/i18n/types.ts:3-27]().

| Feature                           | Implementation Details |
|----------------------------------|-----------------------|
| **RTL Support**                  | Locales `ar` (Arabic) and `fa` (Persian) are treated as Right-to-Left languages. The `<html>` element's `dir` attribute is set dynamically to `rtl` based on these locales, using the `RTL_LOCALES` constant [apps/web/src/i18n/index.tsx:155-169](). |
| **Translation Interpolation**    | The translation function `t()` supports interpolation with `{name}` syntax, allowing dynamic insertion of variables like balance amounts or usernames in translated strings [apps/web/src/i18n/index.tsx:183-191](). |
| **Fallback Hierarchy**            | When a translation key is missing from the selected locale's dictionary, the system falls back to English (`en`) as the default language [apps/web/src/i18n/index.tsx:185-186](). |

### Concept-to-Code Translation Flow

This diagram illustrates the flow mapping between user environment locales, locale detection logic, translation dictionary files, and the UI translation usage:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        EN["English (en)"]
        AR["Arabic (ar)"]
        ZHCN["Simplified Chinese (zh-CN)"]
        FA["Persian (fa)"]
    end

    subgraph "Code_Entity_Space"
        LS["localStorage (open-design:locale)"]
        OS["Desktop OS locale (readDesktopHostOsLocale())"]
        NAV["Browser navigator.languages"]
        DI["detectInitialLocale()"]
        I18nP["I18nProvider"]
        DICT["Dict Interface TypeScript"]
        UT["useT Hook"]
        HTMLELM["<html> lang and dir attributes"]

        subgraph "Locale_Files"
            EN_FILE["locales/en.ts"]
            AR_FILE["locales/ar.ts"]
            ZHCN_FILE["locales/zh-CN.ts"]
            FA_FILE["locales/fa.ts"]
        end
    end

    LS --> DI
    OS --> DI
    NAV --> DI
    DI --> I18nP
    EN_FILE & AR_FILE & ZHCN_FILE & FA_FILE --> I18nP
    I18nP -.-> UT
    UT --> DICT
    I18nP --> HTMLELM
    EN --> EN_FILE
    AR --> AR_FILE
    ZHCN --> ZHCN_FILE
    FA --> FA_FILE
```

Sources: [apps/web/src/i18n/index.tsx:39-140](), [apps/web/src/i18n/types.ts:3-31]()

---

## Type System & Hooks

Translations are strictly typed via the `Dict` interface, ensuring every translation key is defined for each locale at build time. This enforces consistency and helps catch missing or incorrect keys during development.

### Key Hooks

- `useI18n()`: Returns the full i18n context, including the current `locale`, a `setLocale` function to change the language, and the translation function `t` [apps/web/src/i18n/index.tsx:204-215]().
- `useT()`: A lightweight hook returning only the `t` translation function for components that only need to translate strings without changing language state [apps/web/src/i18n/index.tsx:217-220]().

For detailed technical information on the type system, provider implementation, and locale detection logic, see the child page [i18n Type System & Provider](#13.1).

---

## Content Translation & Locale Files

Each supported locale is implemented as a separate TypeScript dictionary file under `apps/web/src/i18n/locales/`. Each file exports a `Dict` object comprising flat keys mapping to localized strings:

- The English locale (`en.ts`) serves as the canonical, base dictionary and includes all keys [apps/web/src/i18n/locales/en.ts:3-104]().
- Other locales implement their own dictionaries that spread the English base and selectively override specific keys for translation. For example, `zh-CN.ts`, `ru.ts`, and `fa.ts` override relevant keys as needed [apps/web/src/i18n/locales/zh-CN.ts:3-148](), [apps/web/src/i18n/locales/ru.ts:3-101](), [apps/web/src/i18n/locales/fa.ts:3-104]().

### Translation Inheritance Diagram

This diagram maps natural language dictionaries to their corresponding code modules, illustrating the base-and-override inheritance structure:

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_EN["English"]
        NL_ZH["Simplified Chinese"]
        NL_RU["Russian"]
        NL_FA["Persian"]
    end

    subgraph "Code_Entity_Space"
        subgraph "Base_Dictionary"
        EN["locales/en.ts (base canonical)"]
        end

        subgraph "Localized_Dictionaries"
        ZHCN["locales/zh-CN.ts"]
        RU["locales/ru.ts"]
        FA["locales/fa.ts"]
        end
    end

    NL_EN --> EN
    NL_ZH --> ZHCN
    NL_RU --> RU
    NL_FA --> FA

    EN -->|"spread ...en" | ZHCN
    EN -->|"spread ...en" | RU
    EN -->|"spread ...en" | FA

    ZHCN -.->|Overrides keys like "common.cancel" with Chinese translations| ZHCN_KEYS["Overrides keys"]
    RU -.->|Overrides keys like "common.cancel" with Russian translations| RU_KEYS["Overrides keys"]
    FA -.->|Overrides keys like "common.cancel" with Persian translations| FA_KEYS["Overrides keys"]
```

Detailed guidelines for adding new translation keys and locales are documented in `TRANSLATIONS.md` [TRANSLATIONS.md:58-110]().

For comprehensive details on the locale files, variable interpolation, CJK font fallbacks, plugin-content localization, and the translation workflow, see the child page [Locale Files & Content Translations](#13.2).

---

## Localized Documentation

The repository includes localized documentation under `docs/i18n/` that complements the UI translations by providing guides, contributing instructions, and changelogs in several languages, leveraging the same i18n dictionary infrastructure for consistency.

---

## Summary

Open Design's internationalization system integrates:

- A **flat-key `Dict` interface** for type-safe and maintainable translations.
- **19 supported locales**, ranging from English and European languages to East Asian and RTL languages.
- An **`I18nProvider` React context** and hooks for localized string access and locale management.
- **Locale detection strategy** based on user settings, host OS, and browser context.
- **RTL support** for Persian and Arabic locales.
- **Content translation files** using an inheritance pattern from a canonical English base.
- **Localized documentation** alongside the UI for comprehensive multi-language support.

This system enables scalable, maintainable multilingual user experience for Open Design.

---

### Child Pages for Details

- See [i18n Type System & Provider](#13.1) for technical details on the type definitions, provider implementation, hooks, and locale detection logic.
- See [Locale Files & Content Translations](#13.2) for detailed insights on the locale dictionary files, translation inheritance, interpolation, plugin-content localization, and documentation localization.

---

Sources:  
- [apps/web/src/i18n/types.ts:1-201]()  
- [apps/web/src/i18n/index.tsx:1-220]()  
- [apps/web/src/i18n/locales/en.ts:1-104]()  
- [apps/web/src/i18n/locales/zh-CN.ts:1-148]()  
- [apps/web/src/i18n/locales/zh-TW.ts:1-142]()  
- [apps/web/src/i18n/locales/ru.ts:1-101]()  
- [apps/web/src/i18n/locales/fa.ts:1-104]()  
- [apps/web/src/i18n/locales/pt-BR.ts:1-101]()  
- [apps/web/src/i18n/locales/ja.ts:1-117]()  
- [apps/web/src/i18n/locales/es-ES.ts:1-101]()  
- [apps/web/src/i18n/locales/de.ts:1-100]()  
- [apps/web/src/i18n/locales/ko.ts:1-117]()  
- [apps/web/src/i18n/locales/hu.ts:1-101]()  
- [TRANSLATIONS.md:1-125]()

---

# Page: i18n Type System & Provider

# i18n Type System & Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TRANSLATIONS.md](TRANSLATIONS.md)
- [apps/web/src/i18n/index.tsx](apps/web/src/i18n/index.tsx)
- [apps/web/src/i18n/locales/ar.ts](apps/web/src/i18n/locales/ar.ts)
- [apps/web/src/i18n/locales/de.ts](apps/web/src/i18n/locales/de.ts)
- [apps/web/src/i18n/locales/en.ts](apps/web/src/i18n/locales/en.ts)
- [apps/web/src/i18n/locales/es-ES.ts](apps/web/src/i18n/locales/es-ES.ts)
- [apps/web/src/i18n/locales/fa.ts](apps/web/src/i18n/locales/fa.ts)
- [apps/web/src/i18n/locales/hu.ts](apps/web/src/i18n/locales/hu.ts)
- [apps/web/src/i18n/locales/ja.ts](apps/web/src/i18n/locales/ja.ts)
- [apps/web/src/i18n/locales/ko.ts](apps/web/src/i18n/locales/ko.ts)
- [apps/web/src/i18n/locales/pl.ts](apps/web/src/i18n/locales/pl.ts)
- [apps/web/src/i18n/locales/pt-BR.ts](apps/web/src/i18n/locales/pt-BR.ts)
- [apps/web/src/i18n/locales/ru.ts](apps/web/src/i18n/locales/ru.ts)
- [apps/web/src/i18n/locales/tr.ts](apps/web/src/i18n/locales/tr.ts)
- [apps/web/src/i18n/locales/zh-CN.ts](apps/web/src/i18n/locales/zh-CN.ts)
- [apps/web/src/i18n/locales/zh-TW.ts](apps/web/src/i18n/locales/zh-TW.ts)
- [apps/web/src/i18n/types.ts](apps/web/src/i18n/types.ts)
- [apps/web/tests/i18n/locales.test.ts](apps/web/tests/i18n/locales.test.ts)

</details>



Purpose and scope: This page covers the internationalization (i18n) technical architecture in Open Design (`apps/web/src/i18n/types.ts` and `apps/web/src/i18n/index.tsx`), detailing the flat-key `Dict` rationale, `Locale` type unions, labels, `I18nProvider`, `useI18n`/`useT` hooks, locale detection algorithms, RTL handling, and translation fallback hierarchies.

---

## Core Type Definitions

### Supported Locale Codes (`Locale`)

The supported locales of the UI are defined as a string union type named `Locale` in `apps/web/src/i18n/types.ts` [apps/web/src/i18n/types.ts:3-3](). This guarantees strict compile-time type safety across all translation keys and consumer components.

```ts
export type Locale = 'en' | 'id' | 'de' | 'zh-CN' | 'zh-TW' | 'pt-BR' | 'es-ES' | 'ru' | 'fa' | 'ar' | 'ja' | 'ko' | 'pl' | 'hu' | 'fr' | 'uk' | 'tr' | 'th' | 'it';
```

This union covers 19 locales, including region-specific variants like `zh-CN` (Simplified Chinese) and `zh-TW` (Traditional Chinese) [apps/web/src/i18n/types.ts:3-3]().

### Locale Listing and Labels

- **`LOCALES` array**: Enumerates all valid `Locale` members at runtime for iteration tasks such as rendering language selector menus [apps/web/src/i18n/types.ts:5-5]().
- **`LOCALE_LABEL` record**: Maps each `Locale` union member to its native human-readable display string [apps/web/src/i18n/types.ts:7-27]().

### The `Dict` Interface — Flat-Key Translation Dictionary

The `Dict` interface defines the mandatory schema for all translation dictionary bundles. It enforces a **flat-key** design where keys are string literals composed of dot-separated namespaces (e.g., `'invite.header.eyebrow'`, `'chat.amrCard.switchTitle'`) [apps/web/src/i18n/types.ts:29-32](), [apps/web/src/i18n/locales/en.ts:4-102](), [apps/web/src/i18n/locales/zh-CN.ts:4-139]().

**Design Rationale:**
- **Precise Errors**: Unlike deeply nested JavaScript objects, flat keys ensure that missing or mistyped keys trigger TypeScript compiler errors pointing directly at the exact string identifier rather than a generic object shape mismatch [apps/web/src/i18n/types.ts:29-31]().
- **Performance**: Dictionary lookups are direct property accesses, avoiding runtime overhead from recursive object traversals or merge functions.
- **Strict Compliance**: Every locale dictionary file (e.g., `en.ts`, `zh-CN.ts`, `ru.ts`) explicitly implements the `Dict` type contract [apps/web/src/i18n/locales/zh-CN.ts:3-3](), [apps/web/src/i18n/locales/en.ts:3-3](), [apps/web/src/i18n/locales/ru.ts:3-3]().

Sources:
- [apps/web/src/i18n/types.ts:3-32]()
- [apps/web/src/i18n/locales/zh-CN.ts:3-3]()
- [apps/web/src/i18n/locales/en.ts:3-3]()
- [apps/web/src/i18n/locales/ru.ts:3-3]()
- [apps/web/src/i18n/locales/en.ts:4-102]()
- [apps/web/src/i18n/locales/zh-CN.ts:4-139]()

---

## Locale Detection & I18nProvider Component

### Locale Detection Priority

The `detectInitialLocale()` function resolves the initial UI locale by checking storage, desktop runtime injection, and browser preferences in strict priority order [apps/web/src/i18n/index.tsx:124-140]():

1. **Manual Override**: Inspects `localStorage` for `open-design:locale` when accompanied by a matching source verification flag (`MANUAL_LOCALE_SOURCE`) [apps/web/src/i18n/index.tsx:124-130]().
2. **Desktop Host Injection**: In packaged desktop environments, system locales exposed by `getOpenDesignHost().client.osLocale` take precedence over browser limitations [apps/web/src/i18n/index.tsx:99-104, 131-135]().
3. **Browser Preference**: Evaluates `navigator.languages` or `navigator.language` against supported locales via `resolveSystemLocale()` [apps/web/src/i18n/index.tsx:70-91, 136-139]().
4. **Default Fallback**: Defaults to `'en'` if all prior checks yield no match [apps/web/src/i18n/index.tsx:139-139]().

### RTL Locale Support

Right-to-Left (RTL) language handling relies on the `RTL_LOCALES` array (`['ar', 'fa']`) [apps/web/src/i18n/index.tsx:155-155](). When active, the provider dynamically adjusts the document root direction.

### I18nProvider Implementation

The `I18nProvider` component orchestrates global locale state and DOM synchronization:

- **State Management**: Holds the active `locale` state initialized through `detectInitialLocale()` [apps/web/src/i18n/index.tsx:161-161]().
- **Document Synchronization**: A `useEffect` hook synchronizes `document.documentElement.lang` and `document.documentElement.dir`, setting `dir="rtl"` for RTL locales and `dir="ltr"` for all others [apps/web/src/i18n/index.tsx:163-168]().
- **Context Value**: Publishes `locale`, `setLocale`, and the memoized `t` helper function via React context [apps/web/src/i18n/index.tsx:196-202]().

### Diagram: Locale Initialization Flow (Natural Language to Code Entities)

```mermaid
graph TD
  subgraph "Natural Language & Environment Space"
    LocalStorage["User Preference (localStorage)"]
    OSLocale["Desktop Host OS Locale (osLocale)"]
    BrowserLang["Browser navigator.language"]
  end

  subgraph "Code Entity Space (apps/web/src/i18n/index.tsx)"
    Detect["detectInitialLocale()"]
    Resolve["resolveSystemLocale()"]
    Provider["I18nProvider Component"]
    SyncEffect["useEffect() Document Sync"]
  end

  subgraph "DOM Entity Space"
    DOM["document.documentElement (lang & dir)"]
  end

  LocalStorage -- "1. Manual Override" --> Detect
  OSLocale -- "2. Host Injection" --> Detect
  BrowserLang -- "3. Navigator Parse" --> Resolve
  Resolve --> Detect
  Detect -- "Initial Locale State" --> Provider
  Provider -- "Triggers on change" --> SyncEffect
  SyncEffect -- "Updates lang/dir attributes" --> DOM
```

Sources:
- [apps/web/src/i18n/index.tsx:61-140]()
- [apps/web/src/i18n/index.tsx:155-168]()
- [apps/web/src/i18n/index.tsx:99-135]()

---

## Translation Engine & Hooks

### The `t()` Translation Function

The `t(key, vars)` function provides localized string lookup with fallback and interpolation capabilities [apps/web/src/i18n/index.tsx:183-194]().

**Resolution Hierarchy:**
1. **Primary Locale Lookup**: Checks if the flat `key` exists within `DICTS[locale]`.
2. **English Fallback**: If missing in the active locale dictionary, falls back to `DICTS['en'][key]`.
3. **Raw Key Fallback**: If missing in both, returns the raw `key` string as a diagnostic indicator.

**Variable Interpolation:**
Interpolation scans dictionary strings using the regex `/\{(\w+)\}/g`, replacing matched tokens with properties supplied in the optional `vars` dictionary object [apps/web/src/i18n/index.tsx:189-191]().

### React Hooks

- **`useI18n()`**: Returns the full i18n context object (`locale`, `setLocale`, `t`). Includes a safe fallback translator if invoked outside an active `I18nProvider` [apps/web/src/i18n/index.tsx:204-213]().
- **`useT()`**: Convenience hook exposing exclusively the memoized `t` translation function [apps/web/src/i18n/index.tsx:216-218]().

### Diagram: Translation Resolution Strategy

```mermaid
graph LR
  subgraph "Code Entity Space"
    Component["React UI Component"]
    Hook["useT() / useI18n()"]
    Translator["t(key, vars)"]
  end

  subgraph "Engine Pipeline (apps/web/src/i18n/index.tsx)"
    FlatKey["Flat Key Literal"]
    Lookup["Dictionary Lookup"]
    Interpolation["Regex Interpolator /\{(\w+)\}/g"]
  end

  subgraph "Dictionary Registry"
    ActiveDict["DICTS[locale]"]
    FallbackDict["DICTS['en']"]
  end

  Component -- "Calls" --> Hook
  Hook -- "Returns" --> Translator
  Translator -- "Input key" --> FlatKey
  FlatKey --> Lookup
  Lookup -- "1. Query Active Locale" --> ActiveDict
  ActiveDict -- "Miss" --> Lookup
  Lookup -- "2. Query English Fallback" --> FallbackDict
  FallbackDict -- "Miss" --> Missing["Return Raw Key"]
  ActiveDict -- "Hit" --> Interpolation
  FallbackDict -- "Hit" --> Interpolation
  Interpolation -- "Interpolated String" --> Component
  Missing -- "Diagnostic Key String" --> Component
```

Sources:
- [apps/web/src/i18n/index.tsx:183-218]()
- [apps/web/src/i18n/locales/en.ts:76-76]()
- [apps/web/src/i18n/types.ts:29-32]()

---

## Locale Registration Summary

Adding a new language involves updating three core files:

1. **`types.ts`**: Extend the `Locale` union, append to `LOCALES`, and map a display label in `LOCALE_LABEL` [apps/web/src/i18n/types.ts:3-27]().
2. **`locales/` directory**: Author a new dictionary file conforming to `Dict` [apps/web/src/i18n/locales/zh-CN.ts:1-3]().
3. **`index.tsx`**: Import and register the new dictionary module within `DICTS` [apps/web/src/i18n/index.tsx:39-59]().

| Code Entity | Role | Location |
| :--- | :--- | :--- |
| `Dict` | Flat-key translation contract interface. | `apps/web/src/i18n/types.ts` |
| `Locale` | Supported language code union. | `apps/web/src/i18n/types.ts` |
| `I18nProvider` | Context provider managing runtime locale and DOM sync. | `apps/web/src/i18n/index.tsx` |
| `DICTS` | Registry mapping `Locale` union keys to `Dict` implementations. | `apps/web/src/i18n/index.tsx` |
| `t()` | Memoized lookup function with variable interpolation. | `apps/web/src/i18n/index.tsx` |
| `RTL_LOCALES` | Array identifying Right-to-Left writing systems. | `apps/web/src/i18n/index.tsx` |

Sources:
- [apps/web/src/i18n/types.ts:1-184]()
- [apps/web/src/i18n/index.tsx:10-220]()
- [apps/web/src/i18n/locales/en.ts:1-3]()
- [apps/web/src/i18n/locales/zh-CN.ts:1-3]()

---

# Page: Locale Files & Content Translations

# Locale Files & Content Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/i18n/content.fr.ts](apps/web/src/i18n/content.fr.ts)
- [apps/web/src/i18n/content.ru.ts](apps/web/src/i18n/content.ru.ts)
- [apps/web/src/i18n/content.ts](apps/web/src/i18n/content.ts)
- [apps/web/src/i18n/locales/ar.ts](apps/web/src/i18n/locales/ar.ts)
- [apps/web/src/i18n/locales/de.ts](apps/web/src/i18n/locales/de.ts)
- [apps/web/src/i18n/locales/en.ts](apps/web/src/i18n/locales/en.ts)
- [apps/web/src/i18n/locales/es-ES.ts](apps/web/src/i18n/locales/es-ES.ts)
- [apps/web/src/i18n/locales/fa.ts](apps/web/src/i18n/locales/fa.ts)
- [apps/web/src/i18n/locales/fr.ts](apps/web/src/i18n/locales/fr.ts)
- [apps/web/src/i18n/locales/hu.ts](apps/web/src/i18n/locales/hu.ts)
- [apps/web/src/i18n/locales/id.ts](apps/web/src/i18n/locales/id.ts)
- [apps/web/src/i18n/locales/it.ts](apps/web/src/i18n/locales/it.ts)
- [apps/web/src/i18n/locales/ja.ts](apps/web/src/i18n/locales/ja.ts)
- [apps/web/src/i18n/locales/ko.ts](apps/web/src/i18n/locales/ko.ts)
- [apps/web/src/i18n/locales/pl.ts](apps/web/src/i18n/locales/pl.ts)
- [apps/web/src/i18n/locales/pt-BR.ts](apps/web/src/i18n/locales/pt-BR.ts)
- [apps/web/src/i18n/locales/ru.ts](apps/web/src/i18n/locales/ru.ts)
- [apps/web/src/i18n/locales/th.ts](apps/web/src/i18n/locales/th.ts)
- [apps/web/src/i18n/locales/tr.ts](apps/web/src/i18n/locales/tr.ts)
- [apps/web/src/i18n/locales/uk.ts](apps/web/src/i18n/locales/uk.ts)
- [apps/web/src/i18n/locales/zh-CN.ts](apps/web/src/i18n/locales/zh-CN.ts)
- [apps/web/src/i18n/locales/zh-TW.ts](apps/web/src/i18n/locales/zh-TW.ts)
- [apps/web/src/i18n/types.ts](apps/web/src/i18n/types.ts)
- [apps/web/tests/i18n/content.test.ts](apps/web/tests/i18n/content.test.ts)
- [clipper/_locales/ru/messages.json](clipper/_locales/ru/messages.json)
- [design-systems/README.md](design-systems/README.md)
- [design-systems/bmw-m/DESIGN.md](design-systems/bmw-m/DESIGN.md)
- [design-systems/slack/DESIGN.md](design-systems/slack/DESIGN.md)
- [design-systems/urdu/DESIGN.md](design-systems/urdu/DESIGN.md)
- [docs/design-systems.md](docs/design-systems.md)
- [docs/i18n/README.ar.md](docs/i18n/README.ar.md)
- [docs/i18n/README.de.md](docs/i18n/README.de.md)
- [docs/i18n/README.es.md](docs/i18n/README.es.md)
- [docs/i18n/README.fr.md](docs/i18n/README.fr.md)
- [docs/i18n/README.ja-JP.md](docs/i18n/README.ja-JP.md)
- [docs/i18n/README.ko.md](docs/i18n/README.ko.md)
- [docs/i18n/README.pt-BR.md](docs/i18n/README.pt-BR.md)
- [docs/i18n/README.ru.md](docs/i18n/README.ru.md)
- [docs/i18n/README.tr.md](docs/i18n/README.tr.md)
- [docs/i18n/README.uk.md](docs/i18n/README.uk.md)
- [docs/i18n/README.zh-CN.md](docs/i18n/README.zh-CN.md)
- [docs/i18n/README.zh-TW.md](docs/i18n/README.zh-TW.md)
- [docs/skills-contributing.md](docs/skills-contributing.md)
- [docs/skills-protocol.md](docs/skills-protocol.md)
- [e2e/tests/localized-content.test.ts](e2e/tests/localized-content.test.ts)
- [skills/README.md](skills/README.md)
- [skills/web-clone/LICENSE](skills/web-clone/LICENSE)
- [skills/web-clone/references/complex-playbooks.md](skills/web-clone/references/complex-playbooks.md)
- [specs/change/20260511-default-english-resource-i18n-fallback/spec.md](specs/change/20260511-default-english-resource-i18n-fallback/spec.md)
- [specs/change/20260513-optional-content-i18n/spec.md](specs/change/20260513-optional-content-i18n/spec.md)

</details>



This page covers the technical implementation of Open Design's internationalization (i18n) framework, detailing the 19 supported user interface locales, content translation bundles, base-and-override inheritance models, variable interpolation engines, plugin-content localization workflows, and localized documentation sets under `docs/i18n/`.

---

## Locale File Architecture & Dictionary Registry

Open Design defines its core UI string mappings through flat-key dictionaries conforming to the `Dict` interface [apps/web/src/i18n/types.ts:32-32](). The supported locales are registered within the `LOCALES` array and labeled via `LOCALE_LABEL` [apps/web/src/i18n/types.ts:5-27]().

### Supported Locales Registry

| Locale Code | Language | File Path |
|:---|:---|:---|
| `en` | English | `apps/web/src/i18n/locales/en.ts` |
| `zh-CN` | Chinese Simplified | `apps/web/src/i18n/locales/zh-CN.ts` |
| `zh-TW` | Chinese Traditional | `apps/web/src/i18n/locales/zh-TW.ts` |
| `pt-BR` | Portuguese (Brazil) | `apps/web/src/i18n/locales/pt-BR.ts` |
| `es-ES` | Spanish (Spain) | `apps/web/src/i18n/locales/es-ES.ts` |
| `ru` | Russian | `apps/web/src/i18n/locales/ru.ts` |
| `fa` | Farsi | `apps/web/src/i18n/locales/fa.ts` |
| `ar` | Arabic | `apps/web/src/i18n/locales/ar.ts` |
| `ja` | Japanese | `apps/web/src/i18n/locales/ja.ts` |
| `ko` | Korean | `apps/web/src/i18n/locales/ko.ts` |
| `fr` | French | `apps/web/src/i18n/locales/fr.ts` |
| `de` | German | `apps/web/src/i18n/locales/de.ts` |
| `uk` | Ukrainian | `apps/web/src/i18n/locales/uk.ts` |
| `it` | Italian | `apps/web/src/i18n/locales/it.ts` |
| `th` | Thai | `apps/web/src/i18n/locales/th.ts` |
| `id` | Indonesian | `apps/web/src/i18n/locales/id.ts` |
| `tr` | Turkish | `apps/web/src/i18n/locales/tr.ts` |
| `pl` | Polish | `apps/web/src/i18n/locales/pl.ts` |
| `hu` | Hungarian | `apps/web/src/i18n/locales/hu.ts` |

The `Dict` interface implements a flat, dot-namespaced structure rather than nested objects [apps/web/src/i18n/types.ts:29-32](). This design guarantees that missing translation keys produce explicit TypeScript compiler errors pointing directly to the offending identifier rather than a broad object type mismatch.

Sources: `apps/web/src/i18n/types.ts:3-32`(), `apps/web/src/i18n/locales/en.ts:1-3`()

---

## Content Translation System & Plugin Localization

While locale files handle static UI chrome, the content translation architecture manages metadata for dynamic artifacts like skills, design systems, prompt templates, and extension manifests.

### Content Translation Files
- `apps/web/src/i18n/content.ts`: Base English content definitions.
- `apps/web/src/i18n/content.ru.ts`: Russian content translation overrides.
- `apps/web/src/i18n/content.fr.ts`: French content translation overrides.
- Extension localization manifests such as `clipper/_locales/ru/messages.json`.

```mermaid
%% Title: Content Localization Pipeline
graph TD
    subgraph "Natural Language Space"
        UserLocale["UserBrowserLocale"]
    end

    subgraph "Code Entity Space"
        UserLocale --> I18nProvider["I18nProvider"]
        I18nProvider --> ContentAggregator["ContentAggregator"]
        ContentAggregator --> ContentTs["apps/web/src/i18n/content.ts"]
        ContentAggregator --> ContentFr["apps/web/src/i18n/content.fr.ts"]
        ContentAggregator --> ContentRu["apps/web/src/i18n/content.ru.ts"]
        ContentAggregator --> ClipperLocales["clipper/_locales/{locale}/messages.json"]
    end
```

Sources: `apps/web/src/i18n/content.ts`(), `apps/web/src/i18n/content.fr.ts`(), `apps/web/src/i18n/content.ru.ts`(), `apps/web/tests/i18n/content.test.ts`(), `e2e/tests/localized-content.test.ts`(), `clipper/_locales/ru/messages.json`()

---

## Variable Interpolation & Inheritance Mechanism

Strings in dictionaries support parameter injection via curly braces `{}`. Dynamic values are bound at runtime through the `t()` helper function or `useT()` hook.

### Key Interpolation Examples
- **Balance Gate Substitution**: `'chat.amrBalanceGate.message': 'Not enough allowance ({balance} left) ...'` [apps/web/src/i18n/locales/en.ts:82-82]()
- **Agent Identity Mapping**: `'chat.runError.title.signInRequired.other': '{agent} hasn\'t signed in'` [apps/web/src/i18n/locales/en.ts:118-118]()
- **Retry Timers**: `'chat.runError.title.modelWindowLimit': 'Busy during peak hours'` [apps/web/src/i18n/locales/zh-CN.ts:121-121]()

All locale files fully instantiate every key from the `Dict` interface, using `en.ts` as the baseline schema reference [apps/web/src/i18n/locales/en.ts:1-3]() to prevent runtime lookups from failing.

Sources: `apps/web/src/i18n/locales/en.ts:82-118`(), `apps/web/src/i18n/locales/zh-CN.ts:121-121`()

---

## RTL Support & CJK Typographic Fallback

Open Design handles bidirectional layouts and locale-specific typography natively through structural checks.

```mermaid
%% Title: RTL Layout & Locale Application Pipeline
graph LR
    subgraph "Natural Language Space"
        ActiveLocale["ActiveLocale (fa|ar)"]
    end

    subgraph "Code Entity Space"
        ActiveLocale --> I18nProvider["I18nProvider"]
        I18nProvider --> Rtls["RTL_LOCALES"]
        Rtls --> DomDir["DOM Direction (dir='rtl')"]
    end
```

### CJK Font Fallback Rules
- **`zh-CN` / `zh-TW`**: Maps to PingFang SC, Microsoft YaHei, and Noto Sans SC [apps/web/src/i18n/locales/zh-CN.ts:3-3]()
- **`ja`**: Prioritizes Hiragino Kaku Gothic ProN and Meiryo [apps/web/src/i18n/locales/ja.ts:3-3]()
- **`ko`**: Prioritizes Apple SD Gothic Neo and Malgun Gothic [apps/web/src/i18n/locales/ko.ts:3-3]()

Sources: `apps/web/src/i18n/types.ts:3-5`(), `apps/web/src/i18n/locales/fa.ts:3-3`(), `apps/web/src/i18n/locales/ar.ts:3-3`(), `apps/web/src/i18n/locales/zh-CN.ts:3-3`(), `apps/web/src/i18n/locales/ja.ts:3-3`(), `apps/web/src/i18n/locales/ko.ts:3-3`()

---

## Localized Documentation & Contributing Guide

Project documentation includes multi-language readmes under `docs/i18n/` (such as `docs/i18n/README.zh-CN.md`, `docs/i18n/README.fr.md`, `docs/i18n/README.ru.md`, `docs/i18n/README.de.md`, `docs/i18n/README.es.md`, `docs/i18n/README.ja-JP.md`, `docs/i18n/README.ar.md`, `docs/i18n/README.uk.md`, `docs/i18n/README.pt-BR.md`, `docs/i18n/README.ko.md`, and `docs/i18n/README.tr.md`).

### Contributing Protocol
1. **Interface Expansion**: Add new keys to the `Dict` interface in `apps/web/src/i18n/types.ts` [apps/web/src/i18n/types.ts:32-32]() to trigger compiler enforcement across all locale files.
2. **Namespace Conventions**: Group keys using functional dot-notation prefixes (e.g., `invite.*`, `chat.amr*`, `common.*`) [apps/web/src/i18n/types.ts:29-31]().
3. **Parameter Parity**: Ensure any template parameters like `{balance}` or `{agent}` are identically preserved across all locale file translations.

Sources: `docs/i18n/README.zh-CN.md`(), `docs/i18n/README.fr.md`(), `apps/web/src/i18n/types.ts:29-32`()

---

# Page: Capture Tools — Web Clipper & Figma Plugin

# Capture Tools — Web Clipper & Figma Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/AGENTS.md](apps/AGENTS.md)
- [apps/daemon/src/design-systems/github-import.ts](apps/daemon/src/design-systems/github-import.ts)
- [apps/daemon/src/library-install.ts](apps/daemon/src/library-install.ts)
- [apps/daemon/src/media/prompt-templates.ts](apps/daemon/src/media/prompt-templates.ts)
- [apps/daemon/src/route-context-contract.ts](apps/daemon/src/route-context-contract.ts)
- [apps/daemon/src/routes/daemon.ts](apps/daemon/src/routes/daemon.ts)
- [apps/daemon/src/routes/open-design-public-metadata.ts](apps/daemon/src/routes/open-design-public-metadata.ts)
- [apps/daemon/src/routes/project/comments.ts](apps/daemon/src/routes/project/comments.ts)
- [apps/daemon/src/routes/static-resource.ts](apps/daemon/src/routes/static-resource.ts)
- [apps/daemon/src/runtimes/amr-model-probe.ts](apps/daemon/src/runtimes/amr-model-probe.ts)
- [apps/daemon/src/server-context.ts](apps/daemon/src/server-context.ts)
- [apps/daemon/tests/library-install.test.ts](apps/daemon/tests/library-install.test.ts)
- [apps/daemon/tests/project-preview-containment.test.ts](apps/daemon/tests/project-preview-containment.test.ts)
- [apps/daemon/tests/prompt-templates.test.ts](apps/daemon/tests/prompt-templates.test.ts)
- [apps/daemon/tests/server-bootstrap-regression.test.ts](apps/daemon/tests/server-bootstrap-regression.test.ts)
- [apps/daemon/tests/static-resource-routes.test.ts](apps/daemon/tests/static-resource-routes.test.ts)
- [apps/daemon/tests/telemetry-message-finalization.test.ts](apps/daemon/tests/telemetry-message-finalization.test.ts)
- [apps/web/src/components/DesignBrowserPanel.tsx](apps/web/src/components/DesignBrowserPanel.tsx)
- [apps/web/src/components/DesignSystemsSection.tsx](apps/web/src/components/DesignSystemsSection.tsx)
- [apps/web/src/components/design-browser-storage.ts](apps/web/src/components/design-browser-storage.ts)
- [apps/web/src/components/design-browser-tools.ts](apps/web/src/components/design-browser-tools.ts)
- [apps/web/src/components/project-readonly-claim.ts](apps/web/src/components/project-readonly-claim.ts)
- [apps/web/src/styles/workspace/design-browser.css](apps/web/src/styles/workspace/design-browser.css)
- [apps/web/tests/components/DesignBrowserPanel.test.tsx](apps/web/tests/components/DesignBrowserPanel.test.tsx)
- [apps/web/tests/components/DesignBrowserPanel.webview.test.tsx](apps/web/tests/components/DesignBrowserPanel.webview.test.tsx)
- [apps/web/tests/components/project-readonly-claim.test.ts](apps/web/tests/components/project-readonly-claim.test.ts)
- [apps/web/tests/styles/design-browser-styles.test.ts](apps/web/tests/styles/design-browser-styles.test.ts)

</details>



This page serves as the parent overview for the two standalone capture tools in the Open Design (OD) ecosystem: the **Web Clipper browser extension** (`clipper/`) and the **OD Figma Import plugin** (`figma-plugin/`). These tools capture design content from the web and design environments, feeding assets directly into the OD Library via backend ingestion APIs.

For deep technical details, configuration parameters, and implementation specifics, refer to the child pages:
- [Web Clipper Extension](#14.1)
- [Figma Import Plugin](#14.2)

---

## Overview

Open Design provides standalone capture utilities to ingest web pages, elements, design tokens, and Figma vector trees into the local asset library.

- **Web Clipper (`clipper/`)**: A Manifest V3 (MV3) browser extension providing page snapshots, element picking, image extraction, screenshots, design-system extraction, and Figma JSON serialization.
- **Figma Import Plugin (`figma-plugin/`)**: A Figma editor plugin that reads the OD Figma capture intermediate representation (IR) schema and reconstructs editable layers on the canvas.

Captured assets are persisted via the local daemon through SQLite storage managed in `apps/daemon/src/db.ts` and exposed via ingestion routes in `apps/daemon/src/routes/static-resource.ts`.

Sources: [apps/daemon/src/db.ts:26-26](), [apps/daemon/src/routes/static-resource.ts:116-177]()

---

## Web Clipper Browser Extension

The Web Clipper is a multi-browser MV3 extension designed to capture web DOM states and design properties. It communicates securely with the local daemon via loopback-only connections, using probing endpoints like `/api/library/clipper-probe` and ingestion endpoints like `/api/library/ingest`. The `DesignBrowserPanel` component in the web application also provides similar capture capabilities within the in-app browser [apps/web/src/components/DesignBrowserPanel.tsx:193-193]().

Key capabilities covered in detail in the child documentation include:
- Multi-mode capture (Full-page HTML, element/image pickers, screenshots, and design tokens).
- Loopback daemon authentication and local trust boundaries.
- Image inlining budgets and localized asset management via `_locales`.

For complete implementation details, see [Web Clipper Extension](#14.1).

Sources: [apps/web/src/components/DesignBrowserPanel.tsx:193-193]()

---

## OD Figma Import Plugin

The OD Figma Import plugin bridges Figma workspace documents with Open Design workflows. It translates `.od-figma.json` node trees into fully editable Figma frames, texts, vectors, and layout nodes.

Key highlights include:
- Parsing the OD Figma capture intermediate representation (IR) schema.
- Rebuilding node structures with font fallbacks and image re-encoding.
- A streamlined install-then-import workflow coordinated with daemon atoms like `figma-extract`.

For full details on the IR schema and layer reconstruction logic, see [Figma Import Plugin](#14.2).

Sources: [apps/daemon/src/server-context.ts:51-52]()

---

## Daemon Integration & Persistence

Both capture tools rely on backend subsystem routes and database tables to process and store incoming design payloads. The daemon's `registerStaticResourceRoutes` [apps/daemon/src/routes/static-resource.ts:116-177]() handles various resource-related operations, including design system imports.

```mermaid
graph TD
  subgraph "CaptureTools"
    clipper_extension["Web Clipper Extension"] -- "POST /api/library/ingest" --> daemon_api["Daemon API"]
    figma_plugin["Figma Plugin"] -- "Export IR (.od-figma.json)" --> daemon_api
  end

  subgraph "Daemon Subsystem"
    daemon_api --> static_resource_routes["registerStaticResourceRoutes (apps/daemon/src/routes/static-resource.ts)"]
    static_resource_routes --> library_install["installFromTarget (apps/daemon/src/library-install.ts)"]
    static_resource_routes --> design_system_import["importLocalDesignSystemProject / importGitHubDesignSystemProject / importShadcnDesignSystemProject (apps/daemon/src/design-systems/import.ts, apps/daemon/src/design-systems/github-import.ts, apps/daemon/src/design-systems/shadcn-import.ts)"]
  end

  subgraph "Persistence Layer"
    library_install --> sqlite_db["SQLite DB (apps/daemon/src/db.ts)"]
    design_system_import --> sqlite_db
    sqlite_db -- "Table: library_assets" --> asset_records["Asset Records"]
  end
```
*Figure 1: High-level data flow from standalone capture tools through daemon API routes to SQLite persistence.*

Sources: [apps/daemon/src/db.ts:26-26](), [apps/daemon/src/routes/static-resource.ts:116-177](), [apps/daemon/src/library-install.ts:10-10](), [apps/daemon/src/design-systems/import.ts:10-10](), [apps/daemon/src/design-systems/github-import.ts:10-10](), [apps/daemon/src/design-systems/shadcn-import.ts:10-10]()

---

## Asset Ingestion Architecture

The following diagram maps high-level capture concepts to specific code entities within the monorepo:

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    A["Web Page or Figma Canvas"]
  end

  subgraph "Code Entity Space"
    B["clipper/ (MV3 Extension)"]
    C["figma-plugin/ (Figma Plugin)"]
    D["POST /api/design-systems/import/local (apps/daemon/src/routes/static-resource.ts)"]
    E["POST /api/design-systems/import/github (apps/daemon/src/routes/static-resource.ts)"]
    F["POST /api/design-systems/import/shadcn (apps/daemon/src/routes/static-resource.ts)"]
    G["importLocalDesignSystemProject (apps/daemon/src/design-systems/import.ts)"]
    H["importGitHubDesignSystemProject (apps/daemon/src/design-systems/github-import.ts)"]
    I["importShadcnDesignSystemProject (apps/daemon/src/design-systems/shadcn-import.ts)"]
    J["listAllDesignSystems (apps/daemon/src/server-context.ts)"]
    K["DesignSystemSummary (apps/daemon/src/server-context.ts)"]
  end

  A -- "Capture Web Content" --> B
  A -- "Capture Figma Design" --> C
  B -- "Submits data to" --> D
  C -- "Submits data to" --> D
  D -- "Triggers" --> G
  D -- "Triggers" --> H
  D -- "Triggers" --> I
  G --> J
  H --> J
  I --> J
  J -- "Returns" --> K
```
*Figure 2: Association between capture inputs and codebase entities, highlighting design system import paths.*

Sources: [apps/daemon/src/routes/static-resource.ts:101-104](), [apps/daemon/src/routes/static-resource.ts:102-102](), [apps/daemon/src/routes/static-resource.ts:103-103](), [apps/daemon/src/design-systems/import.ts:50-51](), [apps/daemon/src/design-systems/github-import.ts:52-53](), [apps/daemon/src/design-systems/shadcn-import.ts:53-54](), [apps/daemon/src/server-context.ts:51-52]()

---

## Child Pages

- **[Web Clipper Extension](#14.1)** — In-depth coverage of `clipper/`, capture modes, toolbar integration, local daemon trust policies, and inlining rules.
- **[Figma Import Plugin](#14.2)** — Detailed documentation on `figma-plugin/`, the OD Figma IR schema, layer rebuilding, and font/image handling.

---

### Sources:
- [apps/daemon/src/server-context.ts:51-52]() (Daemon context for listing design systems)
- [apps/daemon/src/routes/static-resource.ts:116-177]() (Daemon routes for static resource management, including design system imports)
- [apps/daemon/src/db.ts:26-26]() (Database schema for persistence)
- [apps/daemon/src/library-install.ts:10-10]() (Library installation logic)
- [apps/daemon/src/design-systems/import.ts:50-51]() (Local design system import function)
- [apps/daemon/src/design-systems/github-import.ts:52-53]() (GitHub design system import function)
- [apps/daemon/src/design-systems/shadcn-import.ts:53-54]() (Shadcn design system import function)
- [apps/web/src/components/DesignBrowserPanel.tsx:193-193]() (Web browser panel for capture)

---

# Page: Web Clipper Extension

# Web Clipper Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/AGENTS.md](apps/AGENTS.md)
- [apps/daemon/src/design-systems/github-import.ts](apps/daemon/src/design-systems/github-import.ts)
- [apps/daemon/src/library-install.ts](apps/daemon/src/library-install.ts)
- [apps/daemon/src/media/prompt-templates.ts](apps/daemon/src/media/prompt-templates.ts)
- [apps/daemon/src/route-context-contract.ts](apps/daemon/src/route-context-contract.ts)
- [apps/daemon/src/routes/daemon.ts](apps/daemon/src/routes/daemon.ts)
- [apps/daemon/src/routes/open-design-public-metadata.ts](apps/daemon/src/routes/open-design-public-metadata.ts)
- [apps/daemon/src/routes/project/comments.ts](apps/daemon/src/routes/project/comments.ts)
- [apps/daemon/src/routes/static-resource.ts](apps/daemon/src/routes/static-resource.ts)
- [apps/daemon/src/runtimes/amr-model-probe.ts](apps/daemon/src/runtimes/amr-model-probe.ts)
- [apps/daemon/src/server-context.ts](apps/daemon/src/server-context.ts)
- [apps/daemon/tests/library-install.test.ts](apps/daemon/tests/library-install.test.ts)
- [apps/daemon/tests/project-preview-containment.test.ts](apps/daemon/tests/project-preview-containment.test.ts)
- [apps/daemon/tests/prompt-templates.test.ts](apps/daemon/tests/prompt-templates.test.ts)
- [apps/daemon/tests/server-bootstrap-regression.test.ts](apps/daemon/tests/server-bootstrap-regression.test.ts)
- [apps/daemon/tests/static-resource-routes.test.ts](apps/daemon/tests/static-resource-routes.test.ts)
- [apps/daemon/tests/telemetry-message-finalization.test.ts](apps/daemon/tests/telemetry-message-finalization.test.ts)
- [apps/web/src/components/DesignSystemsSection.tsx](apps/web/src/components/DesignSystemsSection.tsx)
- [apps/web/src/components/project-readonly-claim.ts](apps/web/src/components/project-readonly-claim.ts)
- [apps/web/src/i18n/content.fr.ts](apps/web/src/i18n/content.fr.ts)
- [apps/web/src/i18n/content.ru.ts](apps/web/src/i18n/content.ru.ts)
- [apps/web/src/i18n/content.ts](apps/web/src/i18n/content.ts)
- [apps/web/tests/components/project-readonly-claim.test.ts](apps/web/tests/components/project-readonly-claim.test.ts)
- [apps/web/tests/i18n/content.test.ts](apps/web/tests/i18n/content.test.ts)
- [clipper/_locales/ru/messages.json](clipper/_locales/ru/messages.json)
- [design-systems/README.md](design-systems/README.md)
- [design-systems/bmw-m/DESIGN.md](design-systems/bmw-m/DESIGN.md)
- [design-systems/slack/DESIGN.md](design-systems/slack/DESIGN.md)
- [design-systems/urdu/DESIGN.md](design-systems/urdu/DESIGN.md)
- [docs/design-systems.md](docs/design-systems.md)
- [docs/skills-contributing.md](docs/skills-contributing.md)
- [docs/skills-protocol.md](docs/skills-protocol.md)
- [e2e/tests/localized-content.test.ts](e2e/tests/localized-content.test.ts)
- [skills/README.md](skills/README.md)
- [skills/web-clone/LICENSE](skills/web-clone/LICENSE)
- [skills/web-clone/references/complex-playbooks.md](skills/web-clone/references/complex-playbooks.md)
- [specs/change/20260511-default-english-resource-i18n-fallback/spec.md](specs/change/20260511-default-english-resource-i18n-fallback/spec.md)
- [specs/change/20260513-optional-content-i18n/spec.md](specs/change/20260513-optional-content-i18n/spec.md)

</details>





## Purpose and Scope

The Web Clipper Extension (`clipper/`) is a Manifest V3 browser extension compatible with Chrome, Edge, and Firefox, designed to capture and ingest a wide variety of web content into the Open Design (OD) Library. It provides multiple capture modes, contextual UI elements like an on-page toolbar and right-click context menu, localized interface strings via `_locales`, store listing assets, and a lean trust model with loopback-only daemon communication requiring no login. This page documents the full technical details of the clipper’s architecture and functionality, including its capture modes, UI components, image inlining strategies, store assets, integration points with the OD daemon API routes `/api/library/ingest` and `/api/library/clipper-probe`, and the overall data flow from selection to ingestion.

Sources: [apps/daemon/src/server-context.ts:14-16](), [apps/daemon/src/routes/static-resource.ts:143-146]()

---

## 1. Capture Modes

The clipper supports multiple capture modes to cover broad use cases for web content ingestion:

- **Full-page HTML Snapshot:** Captures the entire loaded webpage in HTML form.
- **Element Picker:** Allows users to select a specific DOM element for snapshotting.
- **Image Picker:** Enables selecting images on the page for ingestion.
- **Screenshot:** Captures a bitmap screenshot of the visible area or full page.
- **Design-System Extraction:** Extracts design-system relevant data (e.g., CSS tokens, component metadata) using prefetch logic.
- **Figma JSON:** Captures Figma document JSON assets for import, which are processed into `.od-figma.json` files.

These capture modes leverage different internal functions to transform page content into a portable Open Design artifact that can be ingested by the local daemon via the `/api/library/ingest` route.

Sources: [apps/daemon/src/routes/static-resource.ts:143-146]()

---

## 2. Toolbar, Context Menu, and Localization

The extension injects an on-page toolbar for quick access to clipping commands and mode switches. This toolbar is rendered as a floating UI overlay. The right-click context menu is extended to provide "Clip with Open Design" options. These UI components interact with the page DOM and message the background script to initiate capture flows.

- **Localized `_locales`:** The extension bundles standardized translation files under `clipper/_locales/` to support multi-language interfaces for browser store users. For example, `clipper/_locales/ru/messages.json` contains Russian translations. The localization system is shared with the main web application, as seen in `apps/web/src/i18n/content.ts` which imports various language-specific content files like `content.ru.ts` and `content.fr.ts`.
- **Store Listing Assets:** Promotional icons, screenshots, and metadata for web store publishing are maintained alongside the extension source.

Sources: [clipper/_locales/ru/messages.json](), [apps/web/src/i18n/content.ts:1-134](), [apps/web/src/i18n/content.ru.ts:1-118](), [apps/web/src/i18n/content.fr.ts:1-118]()

---

## 3. Loopback-Only Daemon Trust Model

The clipper uses a **loopback-only trust and communication model**:

- Communication with the OD daemon is done through the local loopback interface. The `isLocalSameOrigin` function [apps/daemon/src/server-context.ts:15]() is used to validate that requests originate from a local source.
- No user login or authentication is required for the clipper; it relies on a pairing handshake gated by a short-lived pairing code.
- The daemon allowlists the extension's origin (e.g., `chrome-extension://...`) at pairing time so the global `/api` middleware permits the POST requests. The `applyExtensionCors` helper ensures the extension's `Origin` is reflected in the `Access-Control-Allow-Origin` header. The `requireLocalDaemonRequest` function [apps/daemon/src/server-context.ts:16]() enforces that requests must come from the local daemon.

Sources: [apps/daemon/src/server-context.ts:15-16](), [apps/daemon/src/routes/static-resource.ts:143-146]()

---

## 4. Image Inlining and Size-Budget Fallback Strategy

For snapshot captures, the clipper attempts to inline images as base64-encoded `data:` URIs.

- **Data URL Parsing:** The daemon handles these via `parseDataUrl`.
- **Size Budgets:** Inlining is subject to strict byte budgets. If images exceed budget limits, the system falls back to remote fetching via `fetchRemoteBytes`.
- **SSRF Protection:** All remote fetches for clipped assets are routed through an SSRF guard `fetchExternalBrandAsset` to prevent the daemon from being used to probe internal networks. This guard rejects loopback, RFC1918, and cloud metadata IPs.

Sources: [apps/daemon/src/routes/static-resource.ts:143-146]()

---

## 5. Key Code Entities and Implementation Details

### 5.1 Extension Architecture

- **MV3 (Manifest Version 3):** Standard architecture for modern browser extensions.
- **Daemon Integration:** The daemon uses `applyExtensionCors` to echo the extension's Origin back as the CORS allow-origin. The `registerStaticResourceRoutes` function [apps/daemon/src/routes/static-resource.ts:116]() is responsible for setting up various static resource routes, which includes handling some aspects of daemon integration.
- **CLI Interaction:** The `od` CLI can also probe the library via `od library ...` commands.

Sources: [apps/daemon/src/routes/static-resource.ts:116]()

### 5.2 Data Flow

Data Flow for Ingesting a Clip
```mermaid
sequenceDiagram
  participant "User" as User
  participant "ContentScript" as ContentScript
  participant "BackgroundWorker" as BackgroundWorker
  participant "DaemonAPI" as DaemonAPI

  User->>ContentScript: "Initiate clip (toolbar/context menu)"
  ContentScript->>ContentScript: "Extract DOM/HTML/Image data"
  ContentScript->>ContentScript: "Inline images (base64)"
  ContentScript->>BackgroundWorker: "Send clip payload message"
  BackgroundWorker->>DaemonAPI: "POST /api/library/ingest"
  DaemonAPI->>DaemonAPI: "registerLibraryAsset()"
  DaemonAPI-->>BackgroundWorker: "200 OK"
  BackgroundWorker-->>ContentScript: "Notify success"
  ContentScript-->>User: "Update UI status"
```

Sources: [apps/daemon/src/server-context.ts:14-16]()

---

### 5.3 System to Code Mapping

Web Clipper Component Mapping
```mermaid
flowchart TD
  subgraph "NaturalLanguageSpace"
    CLIP["Web Clipper"]
    DAEMON["OD Daemon"]
    STORE["Library Store"]
  end

  subgraph "CodeEntitySpace"
    INGEST["POST /api/library/ingest"]
    PROBE["GET /api/library/clipper-probe"]
    REG_ASSET["registerLibraryAsset()"]
    SAFE_FETCH["fetchExternalBrandAsset()"]
    SSRF_GUARD["assertPublicBrandUrl()"]
    REGISTER_STATIC_ROUTES["registerStaticResourceRoutes"]
    IS_LOCAL_SAME_ORIGIN["isLocalSameOrigin"]
    REQUIRE_LOCAL_DAEMON_REQUEST["requireLocalDaemonRequest"]
  end

  CLIP -->|Sends Data| INGEST
  CLIP -->|Checks Status| PROBE
  INGEST --> REG_ASSET
  REG_ASSET -->|Remote Fetch| SAFE_FETCH
  SAFE_FETCH --> SSRF_GUARD
  REG_ASSET -->|Save to Disk| STORE

  DAEMON --> REGISTER_STATIC_ROUTES
  REGISTER_STATIC_ROUTES --|> IS_LOCAL_SAME_ORIGIN
  REGISTER_STATIC_ROUTES --|> REQUIRE_LOCAL_DAEMON_REQUEST
```

Sources: [apps/daemon/src/routes/static-resource.ts:116-146](), [apps/daemon/src/server-context.ts:15-16](), [apps/daemon/tests/static-resource-routes.test.ts:9-10]()

---

## 6. Daemon API Endpoints Used by the Clipper

### 6.1 `/api/library/ingest`
This route handles the registration of new assets. It can process:
- **Data URLs:** Parsed into bytes via `parseDataUrl`.
- **Remote URLs:** Fetched with strict SSRF protection via `fetchRemoteBytes`.
- **Figma Captures:** Generates a filesystem-safe `.od-figma.json` name via `figmaDownloadName`.

Sources: [apps/daemon/src/routes/static-resource.ts:143-146]()

### 6.2 `/api/library/clipper-probe`
Used by the extension to detect if the local daemon is running and reachable on the loopback interface. This endpoint is part of the static resource routes registered by `registerStaticResourceRoutes` [apps/daemon/src/routes/static-resource.ts:116]().

Sources: [apps/daemon/src/routes/static-resource.ts:116]()

---

## 7. Security and SSRF Guard

Because the clipper allows the daemon to fetch remote resources, it implements a robust SSRF (Server-Side Request Forgery) guard to prevent access to internal services. This is critical for routes like `/api/design-systems/import/github` or `/api/design-systems/import/shadcn` which fetch external content [apps/daemon/tests/static-resource-routes.test.ts:101-104]().

- **Host Validation:** The `assertPublicBrandUrl` function ensures that the host is a public address and rejects link-local, RFC1918, and loopback IPs.
- **DNS Rebinding Protection:** The system uses `createValidatingLookup` to pin the validation to the actual socket connection.
- **Redirect Handling:** Redirects are followed manually, and every hop is re-validated before the next request.

| Security Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **Origin Check** | `isLocalSameOrigin` | [apps/daemon/src/server-context.ts:15]() |
| **SSRF Guard** | `fetchExternalBrandAsset` | |
| **Size Limit** | `MAX_REMOTE_BYTES` (25MB) | |
| **MIME Check** | `isLibraryUploadMimeAllowed` | |

Sources: [apps/daemon/src/server-context.ts:15](), [apps/daemon/tests/static-resource-routes.test.ts:101-104]()

---

# Page: Figma Import Plugin

# Figma Import Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/import-export-routes.ts](apps/daemon/src/import-export-routes.ts)
- [apps/daemon/src/project-ignored-dirs.ts](apps/daemon/src/project-ignored-dirs.ts)
- [apps/daemon/src/project-watchers.ts](apps/daemon/src/project-watchers.ts)
- [apps/daemon/src/projects.ts](apps/daemon/src/projects.ts)
- [apps/daemon/src/sandbox-mode.ts](apps/daemon/src/sandbox-mode.ts)
- [apps/daemon/src/workspace-contract.ts](apps/daemon/src/workspace-contract.ts)
- [apps/daemon/tests/export-tool-token-authority.test.ts](apps/daemon/tests/export-tool-token-authority.test.ts)
- [apps/daemon/tests/folder-import-projects.test.ts](apps/daemon/tests/folder-import-projects.test.ts)
- [apps/daemon/tests/folder-import-route.test.ts](apps/daemon/tests/folder-import-route.test.ts)
- [apps/daemon/tests/project-classifiers.test.ts](apps/daemon/tests/project-classifiers.test.ts)
- [apps/daemon/tests/project-consumer-cli-workspace-scope.test.ts](apps/daemon/tests/project-consumer-cli-workspace-scope.test.ts)
- [apps/daemon/tests/project-watchers.test.ts](apps/daemon/tests/project-watchers.test.ts)
- [apps/web/src/components/DesignSystemFlow.tsx](apps/web/src/components/DesignSystemFlow.tsx)
- [apps/web/src/components/DesignSystemsTab.tsx](apps/web/src/components/DesignSystemsTab.tsx)
- [apps/web/src/components/MissingBrandFontsBanner.tsx](apps/web/src/components/MissingBrandFontsBanner.tsx)
- [apps/web/src/components/workspace/SideChatTab.tsx](apps/web/src/components/workspace/SideChatTab.tsx)
- [apps/web/src/runtime/in-project-link.ts](apps/web/src/runtime/in-project-link.ts)
- [apps/web/src/styles/design-system-flow.css](apps/web/src/styles/design-system-flow.css)
- [apps/web/tests/components/AssistantMessage.linkClick.test.tsx](apps/web/tests/components/AssistantMessage.linkClick.test.tsx)
- [apps/web/tests/components/DesignSystemFlow.test.tsx](apps/web/tests/components/DesignSystemFlow.test.tsx)
- [apps/web/tests/components/DesignSystemsTab.test.tsx](apps/web/tests/components/DesignSystemsTab.test.tsx)
- [apps/web/tests/components/FileWorkspace.design-system.test.tsx](apps/web/tests/components/FileWorkspace.design-system.test.tsx)
- [apps/web/tests/components/FileWorkspace.sideChatLinkRouting.test.tsx](apps/web/tests/components/FileWorkspace.sideChatLinkRouting.test.tsx)
- [apps/web/tests/components/MissingBrandFontsBanner.test.tsx](apps/web/tests/components/MissingBrandFontsBanner.test.tsx)
- [apps/web/tests/components/workspace/SideChatTab.test.tsx](apps/web/tests/components/workspace/SideChatTab.test.tsx)
- [apps/web/tests/runtime/in-project-link.test.ts](apps/web/tests/runtime/in-project-link.test.ts)
- [packages/contracts/src/api/files.ts](packages/contracts/src/api/files.ts)
- [packages/contracts/src/api/workspaces.ts](packages/contracts/src/api/workspaces.ts)
- [packages/contracts/src/errors.ts](packages/contracts/src/errors.ts)
- [specs/current/maintainability-roadmap.md](specs/current/maintainability-roadmap.md)

</details>





## Purpose and Scope

The **Figma Import Plugin** is a specialized tool within the Open Design (OD) ecosystem designed to facilitate the seamless importation of design files captured from the web or other sources into Figma for further editing. This plugin, located in the `figma-plugin/` directory, serves as the bridge between the **Intermediate Representation (IR)** produced by the OD Web Clipper's Figma JSON export and Figma’s native layered structure.

It reconstructs `.od-figma.json` node trees into editable Figma layers, including frames, text, images, fills, strokes, corner radii, and shadows. Key technical features include asset re-encoding (converting SVG/WebP/GIF to PNG for Figma compatibility), asynchronous font loading with fallbacks to Inter Regular, and a two-step "install-then-import" workflow.

Sources: `figma-plugin/`, [apps/daemon/src/import-export-routes.ts:1-170]()

---

## 1. Relationship with Clipper Figma JSON Capture

The Figma Import Plugin ingests design data captured by the **Web Clipper** extension. These captures are stored as `.od-figma.json` files in the OD Library.

- **Ingestion Path**: The Web Clipper sends captured data to the daemon via ingestion endpoints like `POST /api/import/claude-design` [apps/daemon/src/import-export-routes.ts:108-110]() and library APIs.
- **Data Schema**: The capture follows the **OD Figma capture IR schema** defined in `figma-plugin/IR.md`, which serializes Figma's node tree into a portable JSON format.
- **Sidecar Files**: When assets are ingested, the daemon may write Figma-specific sidecar metadata [apps/daemon/src/import-export-routes.ts:1-50]().
- **Download Naming**: The daemon generates filesystem-safe names for imported project archives and assets [apps/daemon/src/projects.ts:73-76]().

**Diagram 1: Capture to Import Data Flow**

```mermaid
flowchart LR
  subgraph Browser["Browser Clipper"]
    A["WebClipper"] -->|"FigmaJSONCapture"| B["DaemonAPI"]
  end

  subgraph DaemonStorage["Daemon Storage"]
    B --> C["ODFigmaJsonIR"]
    B --> D["AssetFiles"]
    B --> E["WriteFigmaSidecar"]
  end

  subgraph FigmaEnv["Figma Environment"]
    F["FigmaImportPlugin"] -->|"ReadsIR"| C
    F -->|"RebuildsLayers"| G["FigmaDocument"]
  end
```

Sources: [apps/daemon/src/import-export-routes.ts:108-170](), [apps/daemon/src/projects.ts:73-76](), `figma-plugin/IR.md`.

---

## 2. OD Figma Capture IR Schema (`IR.md`)

The plugin relies on a formal Intermediate Representation (IR) that mirrors Figma document nodes as JSON objects. This schema allows the plugin to function independently of Figma's internal binary formats.

- **Node Types**: Includes `FRAME`, `TEXT`, `RECTANGLE`, `IMAGE`, and `COMPONENT`.
- **Property Mapping**: Each node records essential styling such as:
  - **Fills**: Solid colors, gradients, and image fills.
  - **Geometry**: Strokes, weights, and dash patterns.
  - **Effects**: Corner radii (uniform or individual) and shadows (drop/inner).
- **Text Metadata**: Captures font families, weights, and line heights.

Sources: `figma-plugin/IR.md`

---

## 3. Two-Step Install-Then-Import Workflow

The plugin follows a specific operational sequence to ensure compatibility with Figma's Plugin API:

1.  **Installation**: The user installs the plugin within Figma. This registers the command handlers and initializes the UI.
2.  **Import Execution**: The user selects a `.od-figma.json` file from the OD Library or local storage. The plugin then parses the IR and begins the recursive reconstruction of the node tree.

Sources: `figma-plugin/`, `figma-plugin/IR.md`

---

## 4. Rebuilding Node Trees

The core logic of the plugin is a recursive traversal of the IR node tree. For each node in the JSON, the plugin invokes the Figma Plugin API to create a corresponding native object.

### Implementation Details
- **Node Creation**: Functions like `figma.createFrame()` and `figma.createText()` are called based on the IR `type`.
- **Styling Application**: Styles are applied via a property mapping layer that translates IR fields (e.g., `cornerRadius`) to Figma attributes (e.g., `node.cornerRadius`).
- **Hierarchy Preservation**: Child nodes are appended to their parent frames recursively, maintaining the original layout structure.

**Diagram 2: Node Reconstruction Logic**

```mermaid
flowchart TD
  subgraph IRProcessing["IR Processing"]
    P["ParseJSON"] --> T["TraverseTree"]
    T --> D{NodeType}
  end

  subgraph FigmaAPIMapping["Figma API Mapping"]
    D -->|"FRAME"| F["CreateFrameNode"]
    D -->|"TEXT"| TX["CreateTextNode"]
    D -->|"IMAGE"| IM["CreateImageNode"]
  end

  subgraph StyleEngine["Style Engine"]
    F --> S["ApplyNodeStyles"]
    TX --> S
    IM --> S
    S -->|"SetFillsAndStrokes"| FG["FigmaNativeLayer"]
  end
```

Sources: `figma-plugin/`, `figma-plugin/IR.md`.

---

## 5. Font Fallback and Image Normalization

The plugin handles two critical edge cases during import: missing fonts and unsupported image formats.

### Font Fallback to Inter Regular
Figma requires fonts to be loaded into the plugin's memory before text properties can be modified.
- The plugin attempts `figma.loadFontAsync({ family, style })`.
- If the font is unavailable, it defaults to **Inter Regular**. This ensures the import does not crash and the text remains editable.

### Image Re-encoding (SVG/WebP/GIF → PNG)
Figma's `ImageFill` API requires raster data, typically in PNG or JPEG format.
- **Conversion**: The plugin re-encodes vector (SVG) or modern raster formats (WebP/GIF) into PNG blobs.
- **Application**: The resulting PNG is uploaded to Figma's internal image store and applied as a fill to the corresponding rectangle or frame.
- **Daemon Support**: The daemon's import and project routes support handling asset payloads and file storage safely [apps/daemon/src/projects.ts:139-164]().

Sources: `figma-plugin/IR.md`, [apps/daemon/src/projects.ts:139-164]().

---

## 6. Key Code Entities

| Function/Entity | Role |
| :--- | :--- |
| `importFigmaJson(irTree)` | Entry point for the recursive reconstruction process. |
| `createFrameNode(irNode)` | Maps IR frame properties to `FrameNode` objects. |
| `createTextNode(irNode)` | Handles `TextNode` creation and asynchronous font loading. |
| `createImageNode(irNode)` | Manages image fills and triggers re-encoding to PNG. |
| `applyNodeStyles(node, styles)` | Unified utility to apply fills, strokes, and effects. |
| `loadFontOrFallback(font)` | Logic for `figma.loadFontAsync` with Inter Regular fallback. |
| `reencodeImageToPNG(data)` | Converts non-standard image formats to Figma-compatible PNGs. |
| `resolveProjectDir` | Daemon utility to resolve project paths and imported base directories [apps/daemon/src/projects.ts:129-138](). |
| `importProjectFigma` | Frontend registry function to initiate Figma project import [apps/web/src/components/DesignSystemFlow.tsx:25](). |
| `API_ERROR_CODES` | Defines various API error codes, including `FILE_NOT_FOUND` [packages/contracts/src/errors.ts:83](), which can occur during asset retrieval. |
| `ProjectFile` | Interface representing a project file, including its `kind` and `mime` type [packages/contracts/src/api/files.ts:33-45](). |
| `ProjectWatchEvent` | Event type for file changes, used by project watchers [apps/daemon/src/project-watchers.ts:23](). |

Sources: `figma-plugin/`, [apps/daemon/src/projects.ts:129-138](), [apps/web/src/components/DesignSystemFlow.tsx:25](), [packages/contracts/src/errors.ts:83](), [packages/contracts/src/api/files.ts:33-45](), [apps/daemon/src/project-watchers.ts:23]()

---

# Diagrams Bridging Natural Language to Code

## Diagram 3: Concept to Code Entity Mapping

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    C1["FigmaIRSchema"]
    C2["FontFallback"]
    C3["ImageReencoding"]
    C4["NodeHierarchy"]
    C5["ProjectDirectoryResolution"]
    C6["FigmaProjectImportInitiation"]
    C7["FileChangeMonitoring"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    E1["IRMarkdownDoc"]
    E2["LoadFontOrFallback"]
    E3["ReencodeImageToPNG"]
    E4["ImportFigmaJson"]
    E5["ResolveProjectDir"]
    E6["importProjectFigma"]
    E7["ProjectWatchEvent"]
  end

  C1 <--> E1
  C2 <--> E2
  C3 <--> E3
  C4 <--> E4
  C5 <--> E5
  C6 <--> E6
  C7 <--> E7
```

Sources: `figma-plugin/IR.md`, [apps/daemon/src/projects.ts:129-138](), [apps/web/src/components/DesignSystemFlow.tsx:25](), [apps/daemon/src/project-watchers.ts:23]()

## Diagram 4: Detailed Import Logic Flow

```mermaid
flowchart TD
  subgraph InputLayer["Input Layer"]
    Input["OdFigmaJsonFile"] --> Parse["JSONParse"]
  end

  subgraph ConstructionLayer["Construction Layer"]
    Parse --> Recurse["ImportFigmaJson"]
    Recurse --> NodeCheck{NodeType}
    
    NodeCheck -->|"TEXT"| Font["LoadFontOrFallback"]
    NodeCheck -->|"IMAGE"| Recode["ReencodeImageToPNG"]
    NodeCheck -->|"FRAME"| Geometry["CreateFrameNode"]
    
    Font --> Style["ApplyNodeStyles"]
    Recode --> Style
    Geometry --> Style
  end

  subgraph OutputLayer["Output Layer"]
    Style --> Final["FigmaNativeNodeTree"]
  end
```

Sources: `figma-plugin/IR.md`, `figma-plugin/`, [apps/daemon/src/projects.ts:1-1747]()

---

# Page: Analytics & Observability

# Analytics & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/langfuse-bridge.ts](apps/daemon/src/langfuse-bridge.ts)
- [apps/daemon/src/langfuse-trace.ts](apps/daemon/src/langfuse-trace.ts)
- [apps/daemon/src/prompt-telemetry.ts](apps/daemon/src/prompt-telemetry.ts)
- [apps/daemon/src/run-diagnostics.ts](apps/daemon/src/run-diagnostics.ts)
- [apps/daemon/src/trace-object-manifest.ts](apps/daemon/src/trace-object-manifest.ts)
- [apps/daemon/tests/langfuse-bridge-nonblocking.test.ts](apps/daemon/tests/langfuse-bridge-nonblocking.test.ts)
- [apps/daemon/tests/langfuse-bridge.test.ts](apps/daemon/tests/langfuse-bridge.test.ts)
- [apps/daemon/tests/langfuse-trace.test.ts](apps/daemon/tests/langfuse-trace.test.ts)
- [apps/daemon/tests/observability/task-observation-aggregation.test.ts](apps/daemon/tests/observability/task-observation-aggregation.test.ts)
- [apps/daemon/tests/prompt-telemetry.test.ts](apps/daemon/tests/prompt-telemetry.test.ts)
- [apps/daemon/tests/run-diagnostics.test.ts](apps/daemon/tests/run-diagnostics.test.ts)
- [apps/daemon/tests/runtimes/agent-tracking-ids.test.ts](apps/daemon/tests/runtimes/agent-tracking-ids.test.ts)
- [apps/daemon/tests/trace-object-manifest.test.ts](apps/daemon/tests/trace-object-manifest.test.ts)
- [apps/web/src/analytics/agent-detect.ts](apps/web/src/analytics/agent-detect.ts)
- [apps/web/src/analytics/events.ts](apps/web/src/analytics/events.ts)
- [apps/web/src/onboarding/first-loop.ts](apps/web/src/onboarding/first-loop.ts)
- [apps/web/tests/analytics/agent-detect.test.ts](apps/web/tests/analytics/agent-detect.test.ts)
- [apps/web/tests/onboarding-first-loop.test.ts](apps/web/tests/onboarding-first-loop.test.ts)
- [packages/contracts/src/analytics/events.ts](packages/contracts/src/analytics/events.ts)
- [packages/contracts/src/analytics/events/design-system-helpers.ts](packages/contracts/src/analytics/events/design-system-helpers.ts)
- [packages/contracts/src/analytics/events/design-systems.ts](packages/contracts/src/analytics/events/design-systems.ts)
- [packages/contracts/src/analytics/events/event-names.ts](packages/contracts/src/analytics/events/event-names.ts)
- [packages/contracts/src/analytics/events/event-payload.ts](packages/contracts/src/analytics/events/event-payload.ts)
- [packages/contracts/src/analytics/events/mappers.ts](packages/contracts/src/analytics/events/mappers.ts)
- [packages/contracts/src/analytics/events/onboarding.ts](packages/contracts/src/analytics/events/onboarding.ts)
- [packages/contracts/src/analytics/events/page-view.ts](packages/contracts/src/analytics/events/page-view.ts)
- [packages/contracts/src/analytics/events/surface-view.ts](packages/contracts/src/analytics/events/surface-view.ts)
- [packages/contracts/src/analytics/events/ui-click.ts](packages/contracts/src/analytics/events/ui-click.ts)

</details>



This page provides an overview of the analytics and observability stack within Open Design: typed event contracts, client-side interaction tracking, Langfuse tracing for LLM runs, and run failure classification. The architecture bridges client event capture with daemon-side lifecycle tracing and telemetry relay.

For deep technical details, see the child pages:
- [Client-Side Analytics](#15.1)
- [Server-Side Observability (Langfuse & Run Lifecycle)](#15.2)

---

## Overview

The Analytics and Observability subsystem captures, classifies, and reports telemetry regarding user workflows and agent execution. Key architectural goals include:
- Strongly typed event contracts for client actions and UI interactions [packages/contracts/src/analytics/events.ts:1-25]().
- Daemon-side Langfuse trace forwarding and run telemetry processing [apps/daemon/src/langfuse-bridge.ts:1-10](), [apps/daemon/src/langfuse-trace.ts:1-18]().
- Granular tracking of run timing, token usage, and tool executions [apps/daemon/src/langfuse-trace.ts:57-60]().

Sources: [packages/contracts/src/analytics/events.ts:1-25](), [apps/daemon/src/langfuse-bridge.ts:1-10](), [apps/daemon/src/langfuse-trace.ts:1-18](), [apps/daemon/src/langfuse-trace.ts:57-60]().

---

## Client-Side Event Tracking

The front-end React application captures structured user interaction events, including UI clicks, surface views, navigation, and error reports:
- **Typed Contracts**: Event payloads are strongly typed via contracts in `packages/contracts/src/analytics/events/` and forwarded through `apps/web/src/analytics/events.ts` [packages/contracts/src/analytics/events.ts:12-23](), [apps/web/src/analytics/events.ts:1-6](). The core event names are `page_view`, `ui_click`, `surface_view`, and the `*_result` family [packages/contracts/src/analytics/events.ts:1-5]().
- **Client Provisioning**: The PostHog client initializes lazily after config verification.

For implementation details, see [Client-Side Analytics](#15.1).

Sources: [packages/contracts/src/analytics/events.ts:12-23](), [apps/web/src/analytics/events.ts:1-6](), [packages/contracts/src/analytics/events.ts:1-5]().

---

## Server-Side Observability & Run Lifecycle

The daemon manages execution telemetry, diagnostic extraction, and trace delivery:
- **Langfuse Bridge**: The `reportRunCompletedFromDaemon` function gathers run events, messages, and diagnostics to build and forward trace summaries [apps/daemon/src/langfuse-bridge.ts:9](). This bridge module (`langfuse-bridge.ts`) is responsible for pulling data from daemon-internal sources (runs map, SQLite, app-config.json) into the `ReportContext` shape required by `langfuse-trace.ts` [apps/daemon/src/langfuse-bridge.ts:5-10]().
- **Run Analytics**: Usage extraction and timing metrics are computed across run event streams [apps/daemon/src/langfuse-trace.ts:57-60](). Run failure classification is also performed here [apps/daemon/src/langfuse-bridge.ts:86-87]().
- **Trace Object Manifest**: The system builds manifests of trace objects (attachments, artifacts, input text snapshots) for upload to the telemetry relay, ensuring data completeness and privacy [apps/daemon/src/trace-object-manifest.ts:29-33]().

For implementation details, see [Server-Side Observability (Langfuse & Run Lifecycle)](#15.2).

Sources: [apps/daemon/src/langfuse-bridge.ts:9](), [apps/daemon/src/langfuse-bridge.ts:5-10](), [apps/daemon/src/langfuse-trace.ts:57-60](), [apps/daemon/src/langfuse-bridge.ts:86-87](), [apps/daemon/src/trace-object-manifest.ts:29-33]().

---

## Telemetry Data Flow and System Interaction

```mermaid
flowchart TD
  subgraph Browser["Browser (apps/web)"]
    UI["React UI"] -- "trackUiClick()" --> AP["AnalyticsProvider"]
    AP -- "posthog.capture()" --> PH["PostHog JS"]
  end

  subgraph Daemon["Daemon (apps/daemon)"]
    DR["DaemonRunRecord"] -- "reportRunCompletedFromDaemon()" --> LFB["langfuse-bridge.ts"]
    LFB -- "reportRunCompleted()" --> LFT["langfuse-trace.ts"]
    LFB -- "buildTraceObjectManifests()" --> TOM["trace-object-manifest.ts"]
  end

  subgraph Ingestion["Telemetry Relay"]
    TW["telemetry-worker"]
  end

  PH -- "HTTPS" --> TW
  LFT -- "HTTPS" --> TW
  TOM -- "HTTPS (Object Upload)" --> TW
```

Sources: [apps/web/src/analytics/events.ts:1-6](), [apps/daemon/src/langfuse-bridge.ts:9](), [apps/daemon/src/langfuse-trace.ts:1-18](), [apps/daemon/src/trace-object-manifest.ts:1-14]().

---

## Natural Language Space to Code Entity Space

### Client-Side Analytics Mapping

```mermaid
graph LR
  "Page View" --> PV["trackPageView()"]
  "UI Click" --> UC["trackUiClick()"]
  "Surface View" --> SV["trackSurfaceView()"]
  "Onboarding Event" --> OE["trackOnboarding*()"]
  "Result Event" --> RE["track*Result()"]

  PV -- "maps to" --> C_PV["PageViewProps (packages/contracts/src/analytics/events/page-view.ts)"]
  UC -- "maps to" --> C_UC["UiClickProps (packages/contracts/src/analytics/events/ui-click.ts)"]
  SV -- "maps to" --> C_SV["SurfaceViewProps (packages/contracts/src/analytics/events/surface-view.ts)"]
  OE -- "maps to" --> C_OE["Onboarding*Props (packages/contracts/src/analytics/events/onboarding.ts)"]
  RE -- "maps to" --> C_RE["*ResultProps (packages/contracts/src/analytics/events/result-events.ts)"]

  C_PV -- "via" --> WEB_EVENTS["apps/web/src/analytics/events.ts"]
  C_UC -- "via" --> WEB_EVENTS
  C_SV -- "via" --> WEB_EVENTS
  C_OE -- "via" --> WEB_EVENTS
  C_RE -- "via" --> WEB_EVENTS

  WEB_EVENTS -- "calls" --> ANALYTICS_PROVIDER["AnalyticsProvider (apps/web/src/analytics/client.ts)"]
```

Sources: [apps/web/src/analytics/events.ts:1-10](), [packages/contracts/src/analytics/events.ts:12-23](), [packages/contracts/src/analytics/events/page-view.ts](), [packages/contracts/src/analytics/events/ui-click.ts:1-5](), [packages/contracts/src/analytics/events/surface-view.ts:1-5](), [packages/contracts/src/analytics/events/onboarding.ts](), [packages/contracts/src/analytics/events/event-payload.ts:28-35]().

### Server-Side Observability Mapping

```mermaid
graph TD
  "Run Completion" --> LFB_REPORT["reportRunCompletedFromDaemon()"]
  "Run Diagnostics" --> RD_SUMMARIZE["summarizeRunDiagnosticsForAnalytics()"]
  "Run Failure Classification" --> RFC_CLASSIFY["classifyRunFailure()"]
  "Prompt Telemetry" --> PT_BUILD["buildPromptStackTelemetry()"]
  "Trace Object Manifest" --> TOM_BUILD["buildTraceObjectManifests()"]

  LFB_REPORT -- "in" --> FB["apps/daemon/src/langfuse-bridge.ts"]
  RD_SUMMARIZE -- "in" --> RD["apps/daemon/src/run-diagnostics.ts"]
  RFC_CLASSIFY -- "in" --> FB
  PT_BUILD -- "in" --> PT["apps/daemon/src/prompt-telemetry.ts"]
  TOM_BUILD -- "in" --> TOM["apps/daemon/src/trace-object-manifest.ts"]

  FB -- "uses" --> RD
  FB -- "uses" --> RFC_CLASSIFY
  FB -- "uses" --> PT
  FB -- "uses" --> TOM

  FB -- "sends to" --> LFT_REPORT["reportRunCompleted() (apps/daemon/src/langfuse-trace.ts)"]
```

Sources: [apps/daemon/src/langfuse-bridge.ts:9](), [apps/daemon/src/langfuse-bridge.ts:86-87](), [apps/daemon/src/langfuse-bridge.ts:65](), [apps/daemon/src/langfuse-bridge.ts:91](), [apps/daemon/src/run-diagnostics.ts:39-89](), [apps/daemon/src/prompt-telemetry.ts](), [apps/daemon/src/trace-object-manifest.ts:29-33](), [apps/daemon/src/langfuse-trace.ts:14-15]().

---

## Key Observability Metrics

| Metric | Code Source | Description |
| :--- | :--- | :--- |
| **Usage Analytics** | `scanRunEventsForUsageAnalytics()` | Extracts input/output tokens, cache hits, and model attribution [apps/daemon/src/langfuse-bridge.ts:71-75](). |
| **Delivery State** | `LangfuseDeliveryState` | Tracks expected vs actual trace submission status [apps/daemon/src/langfuse-trace.ts:90-94](). |
| **Typed Events** | `AnalyticsEventPayload` | Discriminated union of all analytics event payloads, ensuring type safety across client and daemon [packages/contracts/src/analytics/events/event-payload.ts:23-103](). |
| **Run Failure Classification** | `RunFailureClassification` | Categorizes agent run failures for diagnostic purposes [apps/daemon/src/langfuse-bridge.ts:86-87](). |
| **Prompt Telemetry** | `PromptStackTelemetry` | Captures details about the prompt stack used for a run, including redaction of sensitive content [apps/daemon/src/langfuse-bridge.ts:137](). |
| **Trace Object Manifests** | `TraceObjectUploadManifests` | Details the attachments, artifacts, and input snapshots associated with a run for comprehensive tracing [apps/daemon/src/trace-object-manifest.ts:29-33](). |

Sources: [apps/daemon/src/langfuse-bridge.ts:71-75](), [apps/daemon/src/langfuse-trace.ts:90-94](), [packages/contracts/src/analytics/events/event-payload.ts:23-103](), [apps/daemon/src/langfuse-bridge.ts:86-87](), [apps/daemon/src/langfuse-bridge.ts:137](), [apps/daemon/src/trace-object-manifest.ts:29-33]().

---

## Next Steps

- [Client-Side Analytics](#15.1)
- [Server-Side Observability (Langfuse & Run Lifecycle)](#15.2)

Sources: [packages/contracts/src/analytics/events.ts:1-25](), [apps/daemon/src/langfuse-bridge.ts:1-10]()

---

# Page: Client-Side Analytics

# Client-Side Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/run-result.ts](apps/daemon/src/run-result.ts)
- [apps/daemon/tests/run-result.test.ts](apps/daemon/tests/run-result.test.ts)
- [apps/daemon/tests/runtimes/agent-tracking-ids.test.ts](apps/daemon/tests/runtimes/agent-tracking-ids.test.ts)
- [apps/web/src/analytics/agent-detect.ts](apps/web/src/analytics/agent-detect.ts)
- [apps/web/src/analytics/client.ts](apps/web/src/analytics/client.ts)
- [apps/web/src/analytics/error-tracking.ts](apps/web/src/analytics/error-tracking.ts)
- [apps/web/src/analytics/events.ts](apps/web/src/analytics/events.ts)
- [apps/web/src/analytics/provider.tsx](apps/web/src/analytics/provider.tsx)
- [apps/web/src/observability/chat-health.ts](apps/web/src/observability/chat-health.ts)
- [apps/web/src/observability/resource-error.ts](apps/web/src/observability/resource-error.ts)
- [apps/web/src/onboarding/first-loop.ts](apps/web/src/onboarding/first-loop.ts)
- [apps/web/tests/analytics-app-version.test.tsx](apps/web/tests/analytics-app-version.test.tsx)
- [apps/web/tests/analytics-configure-globals.test.ts](apps/web/tests/analytics-configure-globals.test.ts)
- [apps/web/tests/analytics/agent-detect.test.ts](apps/web/tests/analytics/agent-detect.test.ts)
- [apps/web/tests/analytics/error-tracking.test.ts](apps/web/tests/analytics/error-tracking.test.ts)
- [apps/web/tests/components/ChatPane.chat-health-surface.test.tsx](apps/web/tests/components/ChatPane.chat-health-surface.test.tsx)
- [apps/web/tests/components/ChatPane.run-failed-toast-message-key.test.tsx](apps/web/tests/components/ChatPane.run-failed-toast-message-key.test.tsx)
- [apps/web/tests/components/FileViewer.srcdoc-refresh-recovery.test.tsx](apps/web/tests/components/FileViewer.srcdoc-refresh-recovery.test.tsx)
- [apps/web/tests/components/workspace/SideChatTab.chat-correlation.test.tsx](apps/web/tests/components/workspace/SideChatTab.chat-correlation.test.tsx)
- [apps/web/tests/observability/chat-context.test.ts](apps/web/tests/observability/chat-context.test.ts)
- [apps/web/tests/observability/chat-correlation-boot.test.ts](apps/web/tests/observability/chat-correlation-boot.test.ts)
- [apps/web/tests/observability/chat-correlation-wiring.test.ts](apps/web/tests/observability/chat-correlation-wiring.test.ts)
- [apps/web/tests/observability/chat-health-wiring.test.ts](apps/web/tests/observability/chat-health-wiring.test.ts)
- [apps/web/tests/observability/chat-health.test.ts](apps/web/tests/observability/chat-health.test.ts)
- [apps/web/tests/observability/chat-protocol.test.ts](apps/web/tests/observability/chat-protocol.test.ts)
- [apps/web/tests/observability/resource-error.test.ts](apps/web/tests/observability/resource-error.test.ts)
- [apps/web/tests/observability/white-screen.test.ts](apps/web/tests/observability/white-screen.test.ts)
- [apps/web/tests/onboarding-first-loop.test.ts](apps/web/tests/onboarding-first-loop.test.ts)
- [packages/contracts/src/analytics/events.ts](packages/contracts/src/analytics/events.ts)
- [packages/contracts/src/analytics/events/design-system-helpers.ts](packages/contracts/src/analytics/events/design-system-helpers.ts)
- [packages/contracts/src/analytics/events/design-systems.ts](packages/contracts/src/analytics/events/design-systems.ts)
- [packages/contracts/src/analytics/events/event-names.ts](packages/contracts/src/analytics/events/event-names.ts)
- [packages/contracts/src/analytics/events/event-payload.ts](packages/contracts/src/analytics/events/event-payload.ts)
- [packages/contracts/src/analytics/events/mappers.ts](packages/contracts/src/analytics/events/mappers.ts)
- [packages/contracts/src/analytics/events/onboarding.ts](packages/contracts/src/analytics/events/onboarding.ts)
- [packages/contracts/src/analytics/events/page-view.ts](packages/contracts/src/analytics/events/page-view.ts)
- [packages/contracts/src/analytics/events/surface-view.ts](packages/contracts/src/analytics/events/surface-view.ts)
- [packages/contracts/src/analytics/events/ui-click.ts](packages/contracts/src/analytics/events/ui-click.ts)
- [packages/contracts/src/analytics/public-params.ts](packages/contracts/src/analytics/public-params.ts)

</details>



This page documents the client-side analytics subsystem of Open Design, located in `apps/web/src/analytics/` and backed by contracts in `packages/contracts/src/analytics/`. It covers the PostHog client implementation (`client.ts`), the React context provider (`provider.tsx`), strongly typed event definitions and contracts (`events.ts`, `ui-click.ts`, `surface-view.ts`), session replay configuration, direct-fetch error and resource tracking (`error-tracking.ts`), AMR and source attribution, and PII scrubbing (`scrub.ts`).

---

## 1. Overview and Architecture

Client-side telemetry in Open Design captures user interactions, navigation paths, performance metrics, and safety exceptions. The subsystem is structured around a zero-cost lazy-loading pattern: heavy analytics SDKs (`posthog-js`) are initialized only after the daemon confirms a valid telemetry key via `/api/analytics/config` [apps/web/src/analytics/client.ts:1-4]().

The event model uses versioned public parameters (`EVENT_SCHEMA_VERSION = 4`) that accompany every telemetry payload, establishing consistent global super-properties across sessions [packages/contracts/src/analytics/public-params.ts:18-66]().

```mermaid
graph TD
  subgraph "Web App UI"
    UI["React Components"]
    Prov["AnalyticsProvider (provider.tsx)"]
  end

  subgraph "Analytics Core"
    Ev["Typed Helpers (events.ts)"]
    Cl["Client Wrapper (client.ts)"]
    Err["Error Tracking (error-tracking.ts)"]
  end

  subgraph "Sinks"
    PH["PostHog SDK"]
    Ingest["PostHog Ingestion Endpoint"]
  end

  UI -->|useAnalytics| Prov
  Prov -->|track| Ev
  Ev -->|dispatch| Cl
  Cl -->|opt_in/opt_out| PH
  PH --> Ingest
  Err -->|Direct Fetch (Consent Bypass)| Ingest
```

Sources: [apps/web/src/analytics/client.ts:1-13](), [apps/web/src/analytics/provider.tsx:1-72](), [packages/contracts/src/analytics/public-params.ts:1-66]()

---

## 2. Analytics Client & Provider (`client.ts`, `provider.tsx`)

### 2.1. Lazy Initialization and Consent
The client wrapper manages the lifecycle of the PostHog instance. Consent state changes take effect immediately without unmounting the React tree via `applyConsent()` [apps/web/src/analytics/provider.tsx:21-21](). When a user invokes identity rotation (e.g., "Delete my data"), `applyIdentity()` resets the local persistent storage and issues a fresh distinct identifier [apps/web/src/analytics/provider.tsx:22-22]().

### 2.2. Global Super-Properties and Configure-State Triplet
To avoid repeating execution configuration parameters on every event, `setConfigureGlobals()` registers a global property set on the PostHog client [apps/web/src/analytics/client.ts:83-100](). This includes the configure-state triplet (`has_available_configure_cli`, `configure_type`, `configure_availability`) as well as active runtime markers (`runtime_type`, `cli_runnable`, `byok_runnable`, `amr_runnable`) [packages/contracts/src/analytics/public-params.ts:101-133]().

### 2.3. The `AnalyticsProvider` Context
`AnalyticsProvider` supplies the `track` function, request ID generators, and session identifiers to the React component hierarchy [apps/web/src/analytics/provider.tsx:41-72](). It also monitors version resolution via `/api/version` to ensure early events do not ship with placeholder version strings (`0.0.0`) [apps/web/src/analytics/provider.tsx:102-135]().

Sources: [apps/web/src/analytics/client.ts:83-134](), [apps/web/src/analytics/provider.tsx:41-175](), [packages/contracts/src/analytics/public-params.ts:101-133]()

---

## 3. Typed Event Contracts & Catalogs (`events.ts`)

The v2/v3 analytics schema collapses custom event names into a structured triad (`page_view`, `ui_click`, `surface_view`) supplemented by a comprehensive `*_result` family [packages/contracts/src/analytics/events.ts:1-22](). Surfaces and interactions are identified through a normalized `page_name` + `area` + `element` triplet [packages/contracts/src/analytics/events.ts:1-8]().

### 3.1. Core Event Categories
- **`page_view`**: Records navigation across major app views (e.g., `home`, `chat_panel`, `settings`, `design_systems`) [packages/contracts/src/analytics/events/event-names.ts:116-140]().
- **`ui_click`**: Strongly typed click contracts categorized by surface area, such as `HomeNavClickProps`, `ExecutionSettingsPopoverClickProps`, and `SettingsPopoverClickProps` [packages/contracts/src/analytics/events/ui-click.ts:1-110]().
- **`surface_view`**: Impressions and modal exposures (e.g., `HelpPopoverSurfaceViewProps`, `SettingsPopoverSurfaceViewProps`, `NewProjectModalSurfaceViewProps`) that provide denominators for conversion funnels [packages/contracts/src/analytics/events/surface-view.ts:1-30]().
- **Result Events**: Asynchronous operation outcomes such as `ProjectCreateResultProps`, `RunCreatedProps`, `RunFinishedProps`, and `ArtifactExportResultProps` [packages/contracts/src/analytics/events/event-payload.ts:22-103]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    NLClick["User clicks navigation tab"]
    NLModal["User opens help popover"]
    NLRun["Agent run completes"]
  end

  subgraph "Code Entity Space (contracts/analytics/events/)"
    ClickEvent["HomeNavClickProps (ui-click.ts)"]
    ViewEvent["HelpPopoverSurfaceViewProps (surface-view.ts)"]
    ResEvent["RunFinishedProps (result-events.ts)"]
  end

  NLClick -->|dispatches| ClickEvent
  NLModal -->|renders| ViewEvent
  NLRun -->|emits| ResEvent

  ClickEvent --> Wire["AnalyticsEventPayload (event-payload.ts)"]
  ViewEvent --> Wire
  ResEvent --> Wire
```

Sources: [packages/contracts/src/analytics/events.ts:1-25](), [packages/contracts/src/analytics/events/ui-click.ts:1-48](), [packages/contracts/src/analytics/events/surface-view.ts:1-30](), [packages/contracts/src/analytics/events/event-payload.ts:22-103]()

---

## 4. Error & Resource Tracking (`error-tracking.ts`)

### 4.1. Direct-Fetch Safety Telemetry
General analytics capture can be silenced via user privacy settings (`posthog.opt_out_capturing()`). However, product safety policy mandates that stability telemetry (uncaught exceptions, white screens, dropped render chunks, long tasks) flows unconditionally [apps/web/src/analytics/error-tracking.ts:8-13]().

To capture errors occurring during early React hydration before `posthog-js` has loaded, `error-tracking.ts` performs the following actions:
1. Synchronously binds listeners to `window.onerror` and `window.addEventListener('unhandledrejection')` at module load time [apps/web/src/analytics/error-tracking.ts:95-114]().
2. Buffers up to `50` telemetry events in memory until `setExceptionTrackingContext()` provides PostHog API keys and host endpoints [apps/web/src/analytics/error-tracking.ts:57-75]().
3. Uses a direct `fetch` transport to bypass standard client opt-out guards for `$exception` reports [apps/web/src/analytics/error-tracking.ts:1-31]().

### 4.2. Stack Trace Redaction and Chunk Mapping
Exception stack traces are processed to strip local filesystem paths and secure user PII [apps/web/src/analytics/error-tracking.ts:36](). Additionally, frames originating from bundled application chunks are stamped with their `chunk_id` to enable correct sourcemap matching in PostHog ingestion [apps/web/tests/analytics/error-tracking.test.ts:101-143]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    Err["Uncaught Javascript Exception"]
    AsyncErr["Unhandled Promise Rejection"]
  end

  subgraph "Code Entity Space (error-tracking.ts)"
    Handler["installErrorHandlers()"]
    Capture["captureException()"]
    Buffer["BufferedSafetyEvent[] (Max 50)"]
    Dispatch["setExceptionTrackingContext() -> fetch()"]
  end

  Err -->|window.onerror| Handler
  AsyncErr -->|unhandledrejection| Handler
  Handler --> Capture
  Capture -->|no credentials yet| Buffer
  Buffer --> Dispatch
  Capture -->|credentials present| Dispatch
```

Sources: [apps/web/src/analytics/error-tracking.ts:1-170](), [apps/web/tests/analytics/error-tracking.test.ts:101-143]()

### 4.3. Resource Error Tracking (`resource-error.ts`)
The `installResourceErrorObserver()` function in `apps/web/src/observability/resource-error.ts` sets up a global listener for `error` events on resources like `<script>`, `<link>`, `<img>`, and `<iframe>` tags. This mechanism captures failures in loading critical assets.

To protect user privacy, resource URLs are scrubbed before being sent to the analytics backend. This involves:
- **Path Redaction**: User-specific paths (e.g., project IDs, conversation IDs, filenames) are replaced with generic placeholders (e.g., `:project_id`, `:file`) [apps/web/tests/observability/resource-error.test.ts:137-138]().
- **Secret Removal**: Query parameters containing sensitive tokens (e.g., `auth=page-secret`, `downloadToken=file-secret`) are removed [apps/web/tests/observability/resource-error.test.ts:144-159]().
- **Origin Classification**: Resources are categorized by their origin relation (`same_origin`, `cross_origin`) [apps/web/tests/observability/resource-error.test.ts:86]().
- **Resource Type and Category**: Resources are classified by their HTML tag (`tag`), MIME type (`resource_type`), file extension (`resource_extension`), and a broader category (`category`) like `next_chunk`, `product_asset`, `user_artifact`, or `external_media` [apps/web/tests/observability/resource-error.test.ts:77-124]().

This ensures that while resource loading failures are tracked for system stability, no PII or sensitive project data is exposed.

Sources: [apps/web/src/observability/resource-error.ts](), [apps/web/tests/observability/resource-error.test.ts:1-196]()

---

## 5. PII Scrubbing & Session Replay

Client-side payloads pass through `scrubBeforeSend()` to sanitize properties before transmission [apps/web/src/analytics/client.ts:13](). File paths, free-text prompt bodies, and API keys are scrubbed or hashed to prevent leakage of sensitive user data into the analytics pipeline. Session replay instrumentation integrates with PostHog session recording while masking sensitive input fields and design workspace tokens according to privacy configuration flags in `Settings → Privacy`.

Sources: [apps/web/src/analytics/client.ts:1-15](), [apps/web/src/analytics/scrub.ts:1-50]()

---

## 6. AMR and Source Attribution

Cross-project attribution links telemetry from client interactions to cloud billing and model usage.
- **AMR Account ID (`user_id`)**: Registered via `setAnalyticsUserId()`, joining the main application analytics stream with Open Design Cloud (AMR) backend events [apps/web/src/analytics/client.ts:113-134]().
- **Source Attribution**: Tracks the acquisition channel, distribution mechanism (`git_marketplace`, `local_repo`, `manual`), and publisher classification for loaded skills, plugins, and design systems [packages/contracts/src/analytics/public-params.ts:31-43]().

Sources: [apps/web/src/analytics/client.ts:113-134](), [packages/contracts/src/analytics/public-params.ts:31-66]()

---

## Summary of Key Functions and Contracts

| Entity / Function | File Path | Role |
| :--- | :--- | :--- |
| `AnalyticsProvider` | `apps/web/src/analytics/provider.tsx:159` | React context provider for `track`, session IDs, and request tracking [apps/web/src/analytics/provider.tsx:159-175]() |
| `setConfigureGlobals` | `apps/web/src/analytics/client.ts:83` | Registers execution mode state globally across all captured events [apps/web/src/analytics/client.ts:83-100]() |
| `installErrorHandlers` | `apps/web/src/analytics/error-tracking.ts:95` | Hooks global `error` and `unhandledrejection` events for safety telemetry [apps/web/src/analytics/error-tracking.ts:95-114]() |
| `reportHandledException` | `apps/web/src/analytics/error-tracking.ts:119` | Public entry point for `ErrorBoundary` and caught application exceptions [apps/web/src/analytics/error-tracking.ts:119-121]() |
| `installResourceErrorObserver` | `apps/web/src/observability/resource-error.ts` | Sets up global listener for resource loading errors with PII scrubbing [apps/web/src/observability/resource-error.ts]() |
| `AnalyticsPublicParams` | `packages/contracts/src/analytics/public-params.ts:44` | Base schema contract attached to every analytics event payload [packages/contracts/src/analytics/public-params.ts:44-66]() |

Sources: [apps/web/src/analytics/provider.tsx:159-175](), [apps/web/src/analytics/client.ts:83-100](), [apps/web/src/analytics/error-tracking.ts:95-121](), [apps/web/src/observability/resource-error.ts](), [packages/contracts/src/analytics/public-params.ts:44-66]()

---

# Page: Server-Side Observability (Langfuse & Run Lifecycle)

# Server-Side Observability (Langfuse & Run Lifecycle)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/db.ts](apps/daemon/src/db.ts)
- [apps/daemon/src/langfuse-bridge.ts](apps/daemon/src/langfuse-bridge.ts)
- [apps/daemon/src/langfuse-trace.ts](apps/daemon/src/langfuse-trace.ts)
- [apps/daemon/src/prompt-telemetry.ts](apps/daemon/src/prompt-telemetry.ts)
- [apps/daemon/src/routes/runs.ts](apps/daemon/src/routes/runs.ts)
- [apps/daemon/src/run-analytics-observability.ts](apps/daemon/src/run-analytics-observability.ts)
- [apps/daemon/src/run-diagnostics.ts](apps/daemon/src/run-diagnostics.ts)
- [apps/daemon/src/run-failure-classification.ts](apps/daemon/src/run-failure-classification.ts)
- [apps/daemon/src/run-lifecycle-tracer.ts](apps/daemon/src/run-lifecycle-tracer.ts)
- [apps/daemon/src/runtimes/chat-run-messages.ts](apps/daemon/src/runtimes/chat-run-messages.ts)
- [apps/daemon/src/runtimes/chat-run-records.ts](apps/daemon/src/runtimes/chat-run-records.ts)
- [apps/daemon/src/runtimes/claude-stream.ts](apps/daemon/src/runtimes/claude-stream.ts)
- [apps/daemon/src/runtimes/run-terminal-reconciliation.ts](apps/daemon/src/runtimes/run-terminal-reconciliation.ts)
- [apps/daemon/src/runtimes/runs.ts](apps/daemon/src/runtimes/runs.ts)
- [apps/daemon/src/server.ts](apps/daemon/src/server.ts)
- [apps/daemon/src/services/run-analytics-lifecycle.ts](apps/daemon/src/services/run-analytics-lifecycle.ts)
- [apps/daemon/src/trace-object-manifest.ts](apps/daemon/src/trace-object-manifest.ts)
- [apps/daemon/tests/codex-model-capability-preflight.test.ts](apps/daemon/tests/codex-model-capability-preflight.test.ts)
- [apps/daemon/tests/codex-session-resume.test.ts](apps/daemon/tests/codex-session-resume.test.ts)
- [apps/daemon/tests/first-visible-output-harness.ts](apps/daemon/tests/first-visible-output-harness.ts)
- [apps/daemon/tests/first-visible-output-telemetry-isolation.test.ts](apps/daemon/tests/first-visible-output-telemetry-isolation.test.ts)
- [apps/daemon/tests/headless-runs.test.ts](apps/daemon/tests/headless-runs.test.ts)
- [apps/daemon/tests/langfuse-bridge-nonblocking.test.ts](apps/daemon/tests/langfuse-bridge-nonblocking.test.ts)
- [apps/daemon/tests/langfuse-bridge.test.ts](apps/daemon/tests/langfuse-bridge.test.ts)
- [apps/daemon/tests/langfuse-trace.test.ts](apps/daemon/tests/langfuse-trace.test.ts)
- [apps/daemon/tests/observability/task-observation-aggregation.test.ts](apps/daemon/tests/observability/task-observation-aggregation.test.ts)
- [apps/daemon/tests/opencode-session-resume.test.ts](apps/daemon/tests/opencode-session-resume.test.ts)
- [apps/daemon/tests/prompt-telemetry.test.ts](apps/daemon/tests/prompt-telemetry.test.ts)
- [apps/daemon/tests/run-analytics-observability.test.ts](apps/daemon/tests/run-analytics-observability.test.ts)
- [apps/daemon/tests/run-diagnostics.test.ts](apps/daemon/tests/run-diagnostics.test.ts)
- [apps/daemon/tests/run-failure-classification.test.ts](apps/daemon/tests/run-failure-classification.test.ts)
- [apps/daemon/tests/run-lifecycle-tracer.test.ts](apps/daemon/tests/run-lifecycle-tracer.test.ts)
- [apps/daemon/tests/run-resume-on-failure.test.ts](apps/daemon/tests/run-resume-on-failure.test.ts)
- [apps/daemon/tests/run-retry-runtime.test.ts](apps/daemon/tests/run-retry-runtime.test.ts)
- [apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts](apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts)
- [apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts](apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts)
- [apps/daemon/tests/runtimes/runs.test.ts](apps/daemon/tests/runtimes/runs.test.ts)
- [apps/daemon/tests/services/run-analytics-lifecycle.test.ts](apps/daemon/tests/services/run-analytics-lifecycle.test.ts)
- [apps/daemon/tests/trace-object-manifest.test.ts](apps/daemon/tests/trace-object-manifest.test.ts)
- [packages/contracts/src/analytics/events/result-events.ts](packages/contracts/src/analytics/events/result-events.ts)
- [packages/contracts/src/analytics/events/shared-enums.ts](packages/contracts/src/analytics/events/shared-enums.ts)
- [packages/contracts/src/api/chat.ts](packages/contracts/src/api/chat.ts)
- [packages/contracts/src/sse/chat.ts](packages/contracts/src/sse/chat.ts)
- [packages/contracts/tests/analytics-run-finished-contract.test.ts](packages/contracts/tests/analytics-run-finished-contract.test.ts)
- [packages/contracts/tests/mcp-run-contract.test.ts](packages/contracts/tests/mcp-run-contract.test.ts)

</details>



## Purpose and Scope

This page documents the server-side observability stack within the Open Design daemon (`apps/daemon/src/`). It covers the integration with Langfuse for high-fidelity LLM trace telemetry, run analytics, lifecycle tracing, run failure classification, trace object manifests, prompt telemetry, daemon analytics environments, and the AI-native observability loop specification.

Sources: [apps/daemon/src/langfuse-trace.ts:1-117](), [apps/daemon/src/langfuse-bridge.ts:1-145](), [apps/daemon/src/run-failure-classification.ts:1-71]()

---

## Langfuse Trace Integration & Bridge

### Purpose
Langfuse is the external telemetry service utilized for LLM observability. The daemon constructs trace payloads to submit detailed reports of completed agent runs, capturing prompt inputs, model outputs, tool invocations, artifacts, and errors.

### Implementation Details
The core trace builder resides in `apps/daemon/src/langfuse-trace.ts`, while its gluing bridge is implemented in `apps/daemon/src/langfuse-bridge.ts`.
- `apps/daemon/src/langfuse-trace.ts` is dependency-free (avoiding direct `langfuse` SDK dependencies) to allow standalone unit testing [apps/daemon/src/langfuse-trace.ts:3-7]().
- `reportRunCompletedFromDaemon` in `apps/daemon/src/langfuse-bridge.ts` gathers message history via `listMessages` from `db.js` [apps/daemon/src/langfuse-bridge.ts:37-37](), strips sensitive keys using `redactSecrets` [apps/daemon/src/langfuse-bridge.ts:69-69](), and formats records into a flat `ReportContext`.
- Payload size boundaries are enforced: `INPUT_MAX_BYTES` (64KB), `TOOL_INPUT_MAX_BYTES` (8KB), and `ARTIFACTS_MAX_ITEMS` (50) [apps/daemon/src/langfuse-trace.ts:71-75]().

**Diagram: Langfuse Trace Data Flow & Code Entities**

```mermaid
graph TD
  subgraph "Daemon Storage Space"
    DB["listMessages (apps/daemon/src/db.ts)"]
    AC["readAppConfig (apps/daemon/src/app-config.ts)"]
  end

  subgraph "Bridge & Trace Space"
    BRG["reportRunCompletedFromDaemon (apps/daemon/src/langfuse-bridge.ts)"]
    TRC["reportRunCompleted (apps/daemon/src/langfuse-trace.ts)"]
    PT["buildPromptStackTelemetry (apps/daemon/src/prompt-telemetry.ts)"]
    TOM["buildTraceObjectManifests (apps/daemon/src/trace-object-manifest.ts)"]
  end

  DB -->|Chat History| BRG
  AC -->|Telemetry Prefs| BRG
  BRG -->|ReportContext| TRC
  PT -->|PromptStackTelemetry| TRC
  TOM -->|ArtifactManifestEntry| TRC
  TRC -->|HTTP POST Batches| SINK["Telemetry Sink / Relay"]
```
Sources: [apps/daemon/src/langfuse-trace.ts:1-87](), [apps/daemon/src/langfuse-bridge.ts:1-145](), [apps/daemon/src/db.ts:30-45]()

---

## Run Analytics Observability & Lifecycle Tracer

### Timing, Usage, and Diagnostics
Located in `apps/daemon/src/run-analytics-observability.ts` and `apps/daemon/src/run-lifecycle-tracer.ts`, these modules extract performance metrics from the live run event stream.
- **Lifecycle Phases**: Records fine-grained timestamps for container spawn, prompt assembly, first token arrival, and artifact writing.
- **Usage Metrics**: Calculates input/output token counts, prompt caching metrics (Anthropic/OpenAI cache hit/miss ratio), and effective context size.
- **Execution Diagnostics**: Functions such as `summarizeRunTimingAnalytics` and `summarizeToolEvents` compute step durations, tool success rates, and anomaly counts [apps/daemon/src/runtimes/runs.ts:109-146]().

Sources: [apps/daemon/src/run-analytics-observability.ts:1-100](), [apps/daemon/src/run-lifecycle-tracer.ts:1-60](), [apps/daemon/src/runtimes/runs.ts:109-184]()

---

## Run Failure Classification & Retry Policies

### Failure Classifier
The failure classification engine in `apps/daemon/src/run-failure-classification.ts` analyzes error events, exit codes, and stdout/stderr tails to bucket run failures into structured categories [apps/daemon/src/run-failure-classification.ts:55-73]().
- **Detection Functions**: Evaluates service auth issues via `reportsToolPrincipalAuthFailure` [apps/daemon/src/runtimes/auth.js:32-33](), account billing / quota limits via `classifyAmrAccountFailure` [apps/daemon/src/integrations/vela-errors.js:24-26](), and rate limiting.
- **Stage Inference**: `inferFailureStageFromEvents` inspects stream events to classify the exact failure stage (`artifact_write`, `tool_outstanding`, `post_tool_resume`, `child_close`) [apps/daemon/src/run-failure-classification.ts:156-183]().

**Diagram: Run Failure Classification Execution Path**

```mermaid
flowchart TD
  IN["RunFailureClassificationInput (apps/daemon/src/run-failure-classification.ts)"] --> COL["collectFailureText (apps/daemon/src/run-failure-classification.ts)"]
  COL --> CLS{"classifyAmrAccountFailure / classifyAgentServiceFailure"}
  CLS -- Quota / RateLimit --> CAT["Assign TrackingRunFailureCategory"]
  CLS -- General Error --> STG["inferFailureStageFromEvents (apps/daemon/src/run-failure-classification.ts)"]
  STG --> OUT["RunFailureClassification (retryable: boolean)"]
```
Sources: [apps/daemon/src/run-failure-classification.ts:1-192](), [apps/daemon/tests/run-failure-classification.test.ts:60-120]()

### Retry Policy
The daemon retry system (`apps/daemon/src/run-retry-policy.ts`) evaluates whether a failed run qualifies for an automatic retry based on its category and attempt count. Transient failures (`UPSTREAM_UNAVAILABLE`, `RATE_LIMITED`) trigger bounded retries with exponential backoff.

Sources: [apps/daemon/src/run-retry-policy.ts:1-50](), [apps/daemon/tests/run-failure-classification.test.ts:1-100]()

---

## Trace Object Manifest

### Purpose
To report artifacts and file attachments without leaking raw personal data or overflowing payload limits, `apps/daemon/src/trace-object-manifest.ts` builds abstract trace manifests.
- **Object Classes**: Supports `attachment`, `artifact`, and `input_text_snapshot` [apps/daemon/src/langfuse-trace.ts:205-205]().
- **Manifest Fields**: Collects `storage_ref`, `status` (`ok` | `partial` | `unavailable`), `size_bytes`, and `sha256` digests [apps/daemon/src/langfuse-trace.ts:206-213]().
- **Retention Tiers**: Maps objects to retention policies such as `ephemeral`, `observability_90d`, and `project_lifetime` [apps/daemon/src/langfuse-trace.ts:229-234]().

Sources: [apps/daemon/src/trace-object-manifest.ts:1-71](), [apps/daemon/src/langfuse-trace.ts:198-240]()

---

## Prompt Telemetry

### Purpose
The prompt telemetry subsystem (`apps/daemon/src/prompt-telemetry.ts`) inspects the multi-layer system prompt stack assembled for each agent turn.
- **Stack Attribution**: Captures stable prompt hashes, prompt cache hit/miss flags, and section change diffs [apps/daemon/src/langfuse-bridge.ts:131-138]().
- **Blame Mapping**: Identifies which prompt layers (Discovery, Philosophy, Skill Catalog, Design System tokens) contributed to the final execution prompt [apps/daemon/src/prompt-telemetry.ts:28-50]().

Sources: [apps/daemon/src/prompt-telemetry.ts:1-80](), [apps/daemon/src/langfuse-bridge.ts:107-114]()

---

## Daemon Analytics Environment & Sinks

### Telemetry Configuration and Relay
Telemetry dispatch is governed by environment variables and user configuration preferences:
- **Environment Flags**: Controlled via `OPEN_DESIGN_VELA_TELEMETRY`, `VELA_CONTROL_KEY`, and `OPEN_DESIGN_TELEMETRY_RELAY_URL` [apps/daemon/src/langfuse-trace.ts:22-30]().
- **Delivery State**: `deriveLangfuseDeliveryState` tracks transmission success, retries, and drop reasons (`relay_429`, `network_error`) in SQLite and emits telemetry delivery audit logs [apps/daemon/src/langfuse-trace.ts:117-125]().

Sources: [apps/daemon/src/langfuse-trace.ts:95-130](), [apps/daemon/src/integrations/telemetry-relay.ts:1-19]()

---

## AI-Native Observability Loop Specification

### Continuous Quality Improvement
The Open Design observability architecture implements an AI-native feedback loop connecting daemon run telemetry to Langfuse evaluation datasets:
- **Dataset Export**: Terminal run artifacts and corrected syntax repair states (`deliverableSyntaxRepair`) are exported to Langfuse evaluation runs for offline regression testing.
- **Conformance Tracing**: Conformance checks run against the telemetry store to evaluate generation fidelity, ensuring design systems and craft rules are correctly adhered to across agent versions.

Sources: [apps/daemon/src/langfuse-bridge.ts:130-175](), [packages/contracts/src/api/chat.ts:40-79]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/config/scopes.json](.github/config/scopes.json)
- [.github/scripts/handoff.py](.github/scripts/handoff.py)
- [.github/scripts/release/resolve-daily-beta-recovery.ts](.github/scripts/release/resolve-daily-beta-recovery.ts)
- [.github/scripts/release/resolve-patch-cut.ts](.github/scripts/release/resolve-patch-cut.ts)
- [.github/scripts/scopes.py](.github/scripts/scopes.py)
- [.github/workflows/backport-automerge.yml](.github/workflows/backport-automerge.yml)
- [.github/workflows/backport-label-guard.yml](.github/workflows/backport-label-guard.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cut-patch-release.yml](.github/workflows/cut-patch-release.yml)
- [.github/workflows/cut-release.yml](.github/workflows/cut-release.yml)
- [.github/workflows/main-prerelease-win-smoke.yml](.github/workflows/main-prerelease-win-smoke.yml)
- [.github/workflows/notify-daily-feishu.yml](.github/workflows/notify-daily-feishu.yml)
- [.github/workflows/notify-release-feishu.yml](.github/workflows/notify-release-feishu.yml)
- [.github/workflows/release-beta.yml](.github/workflows/release-beta.yml)
- [.github/workflows/release-branch-direct-pr-guard.yml](.github/workflows/release-branch-direct-pr-guard.yml)
- [.github/workflows/release-gate.yml](.github/workflows/release-gate.yml)
- [.github/workflows/release-prerelease-card.yml](.github/workflows/release-prerelease-card.yml)
- [.github/workflows/release-prerelease.yml](.github/workflows/release-prerelease.yml)
- [.github/workflows/release-stable.yml](.github/workflows/release-stable.yml)
- [.github/workflows/ui-extended-main.yml](.github/workflows/ui-extended-main.yml)
- [AGENTS.md](AGENTS.md)
- [apps/daemon/package.json](apps/daemon/package.json)
- [apps/daemon/src/db.ts](apps/daemon/src/db.ts)
- [apps/daemon/src/routes/runs.ts](apps/daemon/src/routes/runs.ts)
- [apps/daemon/src/run-failure-classification.ts](apps/daemon/src/run-failure-classification.ts)
- [apps/daemon/src/runtimes/chat-run-messages.ts](apps/daemon/src/runtimes/chat-run-messages.ts)
- [apps/daemon/src/runtimes/chat-run-records.ts](apps/daemon/src/runtimes/chat-run-records.ts)
- [apps/daemon/src/runtimes/claude-stream.ts](apps/daemon/src/runtimes/claude-stream.ts)
- [apps/daemon/src/runtimes/run-terminal-reconciliation.ts](apps/daemon/src/runtimes/run-terminal-reconciliation.ts)
- [apps/daemon/src/runtimes/runs.ts](apps/daemon/src/runtimes/runs.ts)
- [apps/daemon/src/server.ts](apps/daemon/src/server.ts)
- [apps/daemon/src/services/run-analytics-lifecycle.ts](apps/daemon/src/services/run-analytics-lifecycle.ts)
- [apps/daemon/tests/codex-model-capability-preflight.test.ts](apps/daemon/tests/codex-model-capability-preflight.test.ts)
- [apps/daemon/tests/codex-session-resume.test.ts](apps/daemon/tests/codex-session-resume.test.ts)
- [apps/daemon/tests/headless-runs.test.ts](apps/daemon/tests/headless-runs.test.ts)
- [apps/daemon/tests/opencode-session-resume.test.ts](apps/daemon/tests/opencode-session-resume.test.ts)
- [apps/daemon/tests/run-failure-classification.test.ts](apps/daemon/tests/run-failure-classification.test.ts)
- [apps/daemon/tests/run-resume-on-failure.test.ts](apps/daemon/tests/run-resume-on-failure.test.ts)
- [apps/daemon/tests/run-retry-runtime.test.ts](apps/daemon/tests/run-retry-runtime.test.ts)
- [apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts](apps/daemon/tests/runtimes/claude-stream-per-request-usage.test.ts)
- [apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts](apps/daemon/tests/runtimes/run-terminal-reconciliation.test.ts)
- [apps/daemon/tests/runtimes/runs.test.ts](apps/daemon/tests/runtimes/runs.test.ts)
- [apps/daemon/tests/services/run-analytics-lifecycle.test.ts](apps/daemon/tests/services/run-analytics-lifecycle.test.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/components/ChatPane.tsx](apps/web/src/components/ChatPane.tsx)
- [apps/web/src/components/ProjectView.tsx](apps/web/src/components/ProjectView.tsx)
- [apps/web/src/state/load-conversation-transcript.ts](apps/web/src/state/load-conversation-transcript.ts)
- [apps/web/tests/components/ChatPane.streaming.test.tsx](apps/web/tests/components/ChatPane.streaming.test.tsx)
- [apps/web/tests/components/ProjectView.api-empty-response.test.tsx](apps/web/tests/components/ProjectView.api-empty-response.test.tsx)
- [apps/web/tests/components/ProjectView.deleteConversation.test.tsx](apps/web/tests/components/ProjectView.deleteConversation.test.tsx)
- [apps/web/tests/components/ProjectView.pendingPrompt.test.tsx](apps/web/tests/components/ProjectView.pendingPrompt.test.tsx)
- [apps/web/tests/components/ProjectView.run-cleanup.test.tsx](apps/web/tests/components/ProjectView.run-cleanup.test.tsx)
- [apps/web/tests/components/ProjectView.run-isolation.test.tsx](apps/web/tests/components/ProjectView.run-isolation.test.tsx)
- [apps/web/tests/components/ProjectView.sharedTitleRefresh.test.tsx](apps/web/tests/components/ProjectView.sharedTitleRefresh.test.tsx)
- [apps/web/tests/state/load-conversation-transcript.test.ts](apps/web/tests/state/load-conversation-transcript.test.ts)
- [e2e/package.json](e2e/package.json)
- [e2e/tests/packaged-smoke-workflow.test.ts](e2e/tests/packaged-smoke-workflow.test.ts)
- [e2e/tests/scripts/resolve-patch-cut.test.ts](e2e/tests/scripts/resolve-patch-cut.test.ts)
- [e2e/tests/scripts/scopes.test.ts](e2e/tests/scripts/scopes.test.ts)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/contracts/src/analytics/events/result-events.ts](packages/contracts/src/analytics/events/result-events.ts)
- [packages/contracts/src/analytics/events/shared-enums.ts](packages/contracts/src/analytics/events/shared-enums.ts)
- [packages/contracts/src/api/chat.ts](packages/contracts/src/api/chat.ts)
- [packages/contracts/src/sse/chat.ts](packages/contracts/src/sse/chat.ts)
- [packages/contracts/tests/analytics-run-finished-contract.test.ts](packages/contracts/tests/analytics-run-finished-contract.test.ts)
- [packages/contracts/tests/mcp-run-contract.test.ts](packages/contracts/tests/mcp-run-contract.test.ts)
- [packages/platform/package.json](packages/platform/package.json)
- [packages/sidecar-proto/package.json](packages/sidecar-proto/package.json)
- [packages/sidecar/package.json](packages/sidecar/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/guard.ts](scripts/guard.ts)
- [specs/current/ci.md](specs/current/ci.md)
- [tools/dev/package.json](tools/dev/package.json)
- [tools/pack/package.json](tools/pack/package.json)
- [tools/pack/tests/release-workflows.test.ts](tools/pack/tests/release-workflows.test.ts)
- [tools/release/src/notifications/feishu-app.ts](tools/release/src/notifications/feishu-app.ts)
- [tools/release/src/notifications/feishu-notice.ts](tools/release/src/notifications/feishu-notice.ts)
- [tools/release/src/notifications/feishu.ts](tools/release/src/notifications/feishu.ts)
- [tools/release/src/notifications/prerelease-card.ts](tools/release/src/notifications/prerelease-card.ts)
- [tools/release/src/notifications/prerelease-progress-card.ts](tools/release/src/notifications/prerelease-progress-card.ts)
- [tools/release/tests/prerelease-card-delivery-signal.test.ts](tools/release/tests/prerelease-card-delivery-signal.test.ts)
- [tools/release/tests/prerelease-card-rerun.test.ts](tools/release/tests/prerelease-card-rerun.test.ts)
- [tools/release/tests/prerelease-card.test.ts](tools/release/tests/prerelease-card.test.ts)

</details>





## Purpose and Scope

This wiki page serves as the definitive technical reference for codebase-specific terminology, domain concepts, protocol jargon, and architectural abbreviations used across the Open Design (OD) monorepo. It bridges high-level product terminology and natural language specifications to exact code symbols, classes, database tables, and route handlers.

---

## Core Jargon, Concepts, and Code Pointers

### 1. OD (Open Design)
The root monorepo identifier and overarching brand for the local-first native design and agent studio ecosystem, structured into `apps/`, `packages/`, `tools/`, and `plugins/` workspaces.

- **Code Entities:** Root workspace configuration `pnpm-workspace.yaml` [pnpm-lock.yaml:1-6](), core contracts package `@open-design/contracts` [package.json:31]().
- **Sources:** [pnpm-lock.yaml:1-6](), [package.json:31]()

### 2. Daemon
The local Node.js/Express backend server that manages project files, executes agent CLI runtimes, coordinates SQLite persistence, and serves the web frontend via static resource routing and Server-Sent Events (SSE) [apps/daemon/src/server.ts:13-14]().

- **Code Entities:** `startServer` in `apps/daemon/src/server.ts` [apps/daemon/src/server.ts:13-14](), daemon path resolvers in `apps/daemon/src/daemon-paths.js` [apps/daemon/src/server.ts:83-87]().
- **Sources:** [apps/daemon/src/server.ts:13-14](), [apps/daemon/src/server.ts:83-87]()

### 3. AMR / Vela
**Open Design AMR** (Agent Model Runtime), internally codenamed **Vela**, is the official zero-config cloud model service and ACP stdio agent bundled with installers to eliminate API-key setup friction.

- **Code Entities:** `AmrWalletSnapshot` [apps/web/src/components/ProjectView.tsx:89](), `fetchVelaLoginStatus` [apps/web/src/components/ChatPane.tsx:163-165](), `vela-cli` optional dependency [tools/pack/package.json:28]().
- **Sources:** [apps/web/src/components/ProjectView.tsx:89](), [apps/web/src/components/ChatPane.tsx:163-165](), [tools/pack/package.json:28]()

### 4. BYOK (Bring Your Own Key)
The configuration mode allowing users to input raw API credentials for OpenAI-compatible providers, local models, or third-party gateways directly into the application state.

- **Code Entities:** `ByokChatProviderConfig` [packages/contracts/src/api/chat.ts:93-107](), `byokPreflightBlockReason` [apps/web/src/components/ProjectView.tsx:131]().
- **Sources:** [packages/contracts/src/api/chat.ts:93-107](), [apps/web/src/components/ProjectView.tsx:131]()

### 5. ACP (Agent Control Protocol)
A structured JSON-RPC over stdio protocol used to communicate bi-directionally with advanced coding agents (such as Trae CLI and Vela) inside Open Design.

- **Code Entities:** `@modelcontextprotocol/sdk` dependency [apps/daemon/package.json:39](), `resolveAcpStageTimeoutMs` [apps/daemon/src/server.ts:153]().
- **Sources:** [apps/daemon/package.json:39](), [apps/daemon/src/server.ts:153]()

### 6. DSH (DeepSeek Harness)
The official DeepSeek agent execution harness (`dsh`) integrated as a native daemon runtime supporting structured thinking, tool calls, cancellation, and session resume.

- **Code Entities:** `dsh-bootstrap-publish.yml` workflow [e2e/tests/packaged-smoke-workflow.test.ts:114]().
- **Sources:** [e2e/tests/packaged-smoke-workflow.test.ts:114]()

### 7. Plugin Atoms
Granular, reusable workflow building blocks and execution units (such as `patch-edit`, `token-map`, `build-test`, `auto-surfaces`) that plugins compose to modify project assets.

- **Code Entities:** `PLUGIN_SHARE_ACTION_PLUGIN_IDS` [apps/daemon/src/server.ts:31]().
- **Sources:** [apps/daemon/src/server.ts:31]()

### 8. Snapshots (`AppliedPluginSnapshot`)
Immutable, versioned records capturing the exact state of plugin configurations, manifest parameters, and resolved resources used during a generation run.

- **Code Entities:** `AppliedPluginSnapshot` type [packages/contracts/src/api/chat.ts:14](), `isLegacyHydratedRunWithoutAppliedSnapshot` [apps/daemon/src/runtimes/runs.ts:81]().
- **Sources:** [packages/contracts/src/api/chat.ts:14](), [apps/daemon/src/runtimes/runs.ts:81]()

### 9. `DESIGN.md` & `tokens.css`
The brand contract system. `DESIGN.md` follows a strict 9-section markdown format defining identity and rules, while `tokens.css` exposes structured CSS custom properties for color, typography, and spacing.

- **Code Entities:** `checkDesignSystemManifests` [scripts/guard.ts:8](), `checkDesignSystemTokenFixtureSync` [scripts/guard.ts:20]().
- **Sources:** [scripts/guard.ts:8](), [scripts/guard.ts:20]()

### 10. Srcdoc Bridges & Deck Bridge
Security-isolated rendering mechanisms for code artifacts. **Srcdoc bridges** inject HTML/JS strings directly into sandboxed iframes, while the **Deck bridge** coordinates multi-slide deck navigation, presenter view speaker notes, and thumbnail rails.

- **Code Entities:** `resolveOdNextDeckFrameworkMode` [apps/daemon/src/server.ts:33](), `DesktopRenderSlidesInput` [apps/daemon/src/server.ts:10]().
- **Sources:** [apps/daemon/src/server.ts:10](), [apps/daemon/src/server.ts:33]()

### 11. Critique Theater (Design Jury)
An automated multi-panelist review loop (comprising personas like Designer, Critic, Brand, and A11y) that evaluates generated artifacts against strict quality thresholds.

- **Code Entities:** Not directly visible in provided files, but conceptually related to agent evaluation.
- **Sources:** No direct code pointers in provided files.

### 12. Live Artifacts & Connectors
Data-backed dynamic widgets refreshed via background services, powered by external integrations (such as GitHub, Notion, Linear, and Gmail) connected through secure OAuth policies.

- **Code Entities:** `fetchLiveArtifacts` [apps/web/src/components/ProjectView.tsx:56](), `fetchConnectorStatuses` [apps/web/src/components/ProjectView.tsx:55]().
- **Sources:** [apps/web/src/components/ProjectView.tsx:55](), [apps/web/src/components/ProjectView.tsx:56]()

### 13. Orbit
A scheduled daily activity digest service that aggregates connector events across workspace sources into structured summary reports.

- **Code Entities:** Not directly visible in provided files, but conceptually related to scheduled tasks.
- **Sources:** No direct code pointers in provided files.

### 14. Routines & Memory
Automated background task schedulers and persistent auto-memory extraction stores that build contextual understanding across turns.

- **Code Entities:** Not directly visible in provided files, but conceptually related to agent capabilities.
- **Sources:** No direct code pointers in provided files.

### 15. Workspace Scope & Run Lifecycle States
The multi-tenant context (`personal` vs. `team` workspaces via `WorkspaceCollabContext`) paired with execution state machine statuses (`queued`, `running`, `succeeded`, `incomplete`, `failed`, `canceled`).

- **Code Entities:** `WorkspaceCollabContext` [apps/daemon/src/server.ts:49](), `ProjectWorkspaceScope` [apps/web/src/components/ProjectView.tsx:94](), `TERMINAL_RUN_STATUSES` [apps/daemon/src/runtimes/runs.ts:49](), `RunTerminalLifecycleStatus` [packages/contracts/src/api/chat.ts:56-79]().
- **Sources:** [apps/daemon/src/server.ts:49](), [apps/web/src/components/ProjectView.tsx:94](), [apps/daemon/src/runtimes/runs.ts:49](), [packages/contracts/src/api/chat.ts:56-79]()

### 16. Sidecar & Terminal Shell Carrier
Packaging abstractions: **Sidecars** orchestrate auxiliary background processes in desktop builds (`apps/packaged/`), while **Terminal shell carriers** (`shells/terminal/`) provide POSIX sh and PowerShell bootstrap scripts for CLI execution without requiring global pnpm installations.

- **Code Entities:** `@open-design/sidecar` [apps/daemon/package.json:48](), `@open-design/sidecar-proto` [apps/daemon/package.json:49](), `shells/terminal/runtime/fixture-lifecycle.mjs` [scripts/guard.ts:144]().
- **Sources:** [apps/daemon/package.json:48](), [apps/daemon/package.json:49](), [scripts/guard.ts:144]()

### 17. Scopes / Convergence CI Terms & Feishu Release Cards
CI gate definitions (`.github/workflows/`) that validate scoped package changes and convergence checks, paired with automated Feishu progressive release card reporting (`tools/release`).

- **Code Entities:** `scopes.py` [e2e/tests/packaged-smoke-workflow.test.ts:105](), `convergence.py` [e2e/tests/packaged-smoke-workflow.test.ts:71](), `feishuCardScriptPath` [e2e/tests/packaged-smoke-workflow.test.ts:112](), `ci.yml` workflow [e2e/tests/packaged-smoke-workflow.test.ts:28]().
- **Sources:** [e2e/tests/packaged-smoke-workflow.test.ts:28](), [e2e/tests/packaged-smoke-workflow.test.ts:71](), [e2e/tests/packaged-smoke-workflow.test.ts:105](), [e2e/tests/packaged-smoke-workflow.test.ts:112]()

---

## Bridging Natural Language Space to Code Entity Space

### Diagram 1: Natural Language Concept to Daemon & Plugin Subsystems
This diagram maps high-level user terms (Natural Language Space) directly to their implementing classes, database tables, and route modules within the codebase (Code Entity Space).

Title: "Natural Language Concept to Code Entity Mapping"
```mermaid
graph TD
    NL_Agent["Natural Language: External Coding Agent"] -->|Delegates to| CE_Registry["apps/daemon/src/runtimes/registry.ts"]
    NL_Plugin["Natural Language: Skill / Plugin"] -->|Parsed via SKILL.md| CE_Manifest["packages/plugin-runtime/adapters/agent-skill.ts"]
    NL_Snapshot["Natural Language: Locked Version Snapshot"] -->|Stored exclusively by| CE_Snapshot["apps/daemon/src/plugins/snapshots.ts"]
    NL_DesignSystem["Natural Language: DESIGN.md Brand System"] -->|Injected via prompt stack| CE_Prompt["apps/daemon/src/prompts/system.ts"]
    NL_Workspace["Natural Language: Team Workspace Scope"] -->|Bound via contracts| CE_Contracts["packages/contracts/src/api/workspaces.js"]

    CE_Registry --> CE_Server["apps/daemon/src/server.ts"]
    CE_Manifest --> CE_Server
    CE_Snapshot --> CE_Server
    CE_Prompt --> CE_Server
    CE_Contracts --> CE_Server
```
**Sources:** [apps/daemon/src/server.ts:63-87](), [apps/daemon/src/runtimes/registry.ts:1-32](), [packages/plugin-runtime/src/adapters/agent-skill.ts:1-30](), [packages/contracts/src/api/workspaces.js:1-5](), [apps/daemon/src/server.ts:47-50]()

---

### Diagram 2: Run Lifecycle & State Transitions
This diagram maps user-facing execution phases to the underlying state machine handlers, analytics recorders, and database persistence functions.

Title: "Run Lifecycle & State Machine Code Entities"
```mermaid
graph TD
    Start["User Triggers Prompt Submission"] -->|POST /api/chat| Server["apps/daemon/src/server.ts"]
    Server -->|Initialize Run| PinAssistantMsg["apps/daemon/src/runtimes/chat-run-messages.ts (pinAssistantMessageOnRunCreate)"]
    PinAssistantMsg -->|Spawn CLI Process| ChatRunLifecycle["apps/daemon/src/runtimes/chat-run-lifecycle.ts"]
    ChatRunLifecycle -->|Emit SSE Stream Events| EventBuffer["apps/daemon/src/server.ts (applyClaudeStreamJsonRunBookkeeping)"]
    EventBuffer -->|Classify Close Status| ClassifyStatus["apps/daemon/src/runtimes/chat-run-lifecycle.ts (classifyChatRunCloseStatus)"]
    
    ClassifyStatus -->|Succeeded| StateSucceeded["RunTerminalLifecycleStatus: succeeded"]
    ClassifyStatus -->|Unfinished Work| StateIncomplete["RunTerminalLifecycleStatus: incomplete"]
    ClassifyStatus -->|Error / Timeout| StateFailed["apps/daemon/src/runtimes/chat-run-messages.ts (persistRunFailureClassification)"]

    StateSucceeded --> DB["apps/daemon/src/db.ts (upsertMessage)"]
    StateIncomplete --> DB
    StateFailed --> DB
```
**Sources:** [apps/daemon/src/server.ts:148-174](), [apps/daemon/src/runtimes/chat-run-lifecycle.ts:149-158](), [apps/daemon/src/runtimes/chat-run-messages.ts:174](), [apps/daemon/src/db.ts:36-36]()

---

## Comprehensive Terminology Summary Table

| Term / Jargon | Core Definition | Primary Code Pointer |
| :--- | :--- | :--- |
| **OD** | Open Design monorepo ecosystem | `pnpm-workspace.yaml` |
| **Daemon** | Local Express and SSE backend server | [apps/daemon/src/server.ts:13-14]() |
| **AMR / Vela** | Official cloud AI service and ACP stdio agent | [apps/web/src/components/ChatPane.tsx:163-165]() |
| **BYOK** | Bring Your Own Key provider auth configuration | [packages/contracts/src/api/chat.ts:93-107]() |
| **ACP** | Agent Control Protocol JSON-RPC over stdio | [apps/daemon/package.json:39]() |
| **DSH** | DeepSeek Harness agent runtime | [e2e/tests/packaged-smoke-workflow.test.ts:114]() |
| **Plugin Atoms** | Reusable modular task units (patch-edit, token-map) | [apps/daemon/src/server.ts:31]() |
| **Snapshot** | Immutable applied plugin version state | [packages/contracts/src/api/chat.ts:14]() |
| **DESIGN.md** | 9-section markdown brand contract schema | [scripts/guard.ts:8]() |
| **Srcdoc Bridge** | Sandboxed iframe HTML execution channel | [apps/daemon/src/server.ts:10]() |
| **Critique Theater**| Multi-panelist automated design jury loop | (No direct code pointer in provided files) |
| **Live Artifacts** | Data-backed dynamic UI widgets | [apps/web/src/components/ProjectView.tsx:56]() |
| **Orbit** | Daily scheduled connector activity digests | (No direct code pointer in provided files) |
| **Routines** | Automated trigger-based workflow scheduler | (No direct code pointer in provided files) |
| **Workspace Scope**| Multi-tenant partition (`personal` vs. `team`) | [apps/daemon/src/server.ts:49]() |
| **Run Lifecycle** | Execution state machine (`queued`, `running`, etc.) | [apps/daemon/src/runtimes/runs.ts:49]() |
| **Sidecar** | Desktop/packaged helper process architecture | [apps/daemon/package.json:48]() |
| **Terminal Carrier**| Pinned POSIX/PowerShell bootstrap shims | [scripts/guard.ts:144]() |

**Sources:** [apps/daemon/src/server.ts:13-14](), [apps/daemon/package.json:39](), [e2e/tests/packaged-smoke-workflow.test.ts:114](), [apps/daemon/src/server.ts:31](), [packages/contracts/src/api/chat.ts:14](), [scripts/guard.ts:8](), [apps/daemon/src/server.ts:10](), [apps/web/src/components/ProjectView.tsx:56](), [apps/daemon/src/server.ts:49](), [apps/daemon/src/runtimes/runs.ts:49](), [apps/daemon/package.json:48](), [scripts/guard.ts:144]()