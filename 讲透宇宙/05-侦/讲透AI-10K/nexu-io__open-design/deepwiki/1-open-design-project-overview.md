<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 1 Open Design — Project Overview · fetched 2026-11-19 -->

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

