# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/clack-cli-patterns/SKILL.md](.agents/skills/clack-cli-patterns/SKILL.md)
- [.agents/skills/desktop-shell/SKILL.md](.agents/skills/desktop-shell/SKILL.md)
- [.agents/skills/drag-to-reorder/SKILL.md](.agents/skills/drag-to-reorder/SKILL.md)
- [.agents/skills/openchamber-change-discipline/SKILL.md](.agents/skills/openchamber-change-discipline/SKILL.md)
- [.agents/skills/performance-engineering/SKILL.md](.agents/skills/performance-engineering/SKILL.md)
- [.agents/skills/relay-transport/SKILL.md](.agents/skills/relay-transport/SKILL.md)
- [.agents/skills/settings-ui-patterns/SKILL.md](.agents/skills/settings-ui-patterns/SKILL.md)
- [.agents/skills/sync-state-invariants/SKILL.md](.agents/skills/sync-state-invariants/SKILL.md)
- [.agents/skills/theme-system/SKILL.md](.agents/skills/theme-system/SKILL.md)
- [.agents/skills/ui-api-decoupling/SKILL.md](.agents/skills/ui-api-decoupling/SKILL.md)
- [.agents/skills/update-changelog/SKILL.md](.agents/skills/update-changelog/SKILL.md)
- [.agents/skills/writing-for-agents/SKILL.md](.agents/skills/writing-for-agents/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [changelog/index.json](changelog/index.json)
- [changelog/unreleased.md](changelog/unreleased.md)
- [package.json](package.json)
- [packages/electron/entry.mjs](packages/electron/entry.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/lib/browser/url.test.ts](packages/ui/src/lib/browser/url.test.ts)
- [packages/ui/src/lib/browser/url.ts](packages/ui/src/lib/browser/url.ts)
- [packages/vscode/CHANGELOG.md](packages/vscode/CHANGELOG.md)
- [packages/vscode/README.md](packages/vscode/README.md)
- [packages/vscode/extension.jpg](packages/vscode/extension.jpg)
- [packages/vscode/package.json](packages/vscode/package.json)
- [packages/vscode/src/opencode.ts](packages/vscode/src/opencode.ts)
- [packages/web/README.md](packages/web/README.md)
- [packages/web/package.json](packages/web/package.json)
- [packages/web/server/lib/opencode/auth-state-runtime.js](packages/web/server/lib/opencode/auth-state-runtime.js)
- [packages/web/server/lib/opencode/compatibility.js](packages/web/server/lib/opencode/compatibility.js)
- [packages/web/server/lib/opencode/compatibility.test.js](packages/web/server/lib/opencode/compatibility.test.js)
- [packages/web/server/lib/opencode/env-runtime.js](packages/web/server/lib/opencode/env-runtime.js)
- [packages/web/server/lib/opencode/env-runtime.test.js](packages/web/server/lib/opencode/env-runtime.test.js)
- [packages/web/server/lib/opencode/hmr-state-runtime.js](packages/web/server/lib/opencode/hmr-state-runtime.js)
- [packages/web/server/lib/opencode/hmr-state-runtime.test.js](packages/web/server/lib/opencode/hmr-state-runtime.test.js)
- [packages/web/server/lib/opencode/lifecycle.js](packages/web/server/lib/opencode/lifecycle.js)
- [packages/web/server/lib/opencode/lifecycle.test.js](packages/web/server/lib/opencode/lifecycle.test.js)
- [packages/web/server/lib/opencode/server-utils-runtime.js](packages/web/server/lib/opencode/server-utils-runtime.js)
- [packages/web/server/lib/opencode/server-utils-runtime.test.js](packages/web/server/lib/opencode/server-utils-runtime.test.js)
- [packages/web/server/lib/opencode/v2-install.test.js](packages/web/server/lib/opencode/v2-install.test.js)

</details>



This page introduces the OpenChamber repository: what it is, its four main deployment targets (web, desktop, VS Code, and mobile), its relationship to the OpenCode AI backend, and its supporting monorepo infrastructure and agent guidance. For more detailed discussions of the monorepo architecture, build workflows, runtime boundaries, skills system, and tooling, see [Architecture and Monorepo Structure](#1.1). For platform-specific installation, Docker, CI/CD, and development utilities, see [Installation and Deployment](#1.2).

---

## What Is OpenChamber

OpenChamber is an open-source workspace designed to run, supervise, and review AI coding work on desktop, web, VS Code, and mobile platforms [README.md:10-12](). It provides a comprehensive UI shell around the OpenCode AI backend, enabling management of model sessions, chat interactions, code reviews, and background agent tasks.

Importantly, OpenChamber itself does not execute AI inference. Instead, it interfaces with a running `opencode` process which handles model calls, session lifecycle, and tool execution. Communication with OpenCode occurs over HTTP and Server-Sent Events (SSE) or WebSockets, using the official `@opencode/client` library [package.json:125]().

The repository is managed as a Bun-based monorepo, version **2.5.0**, licensed under MIT [package.json:3-23]().

Sources: [README.md:10-12](), [package.json:3-23](), [package.json:125]()

---

## Deployment Targets

OpenChamber offers a unified user experience spanning four primary deployment targets. Each target corresponds to a dedicated monorepo package under `packages/`:

| Target              | Package                  | Key Entry Point                        | Distribution Channel                   |
|---------------------|--------------------------|--------------------------------------|--------------------------------------|
| **Web / CLI / PWA**  | `@openchamber/web`       | `bin/cli.js` → `server/index.js` [packages/web/package.json:6-9]()       | npm binary `openchamber`              |
| **Desktop** (macOS, Windows, Linux) | `@openchamber/electron`  | `dist-bundle/entry.mjs` [packages/electron/package.json:8-9]()          | Native installers (`.dmg`, `.exe`, `.AppImage`)  |
| **VS Code Extension**| `openchamber`             | `dist/extension.js` [packages/vscode/package.json:35]()                  | Published via VS Code Marketplace     |
| **Mobile** (iOS/Android) | `@openchamber/mobile`    | Capacitor shell with `MobileApp` renderer [AGENTS.md:29-30]()               | Native App Stores                     |

A shared UI library, `@openchamber/ui`, encapsulates React components, state management, styling, and design system utilities leveraged by all these surfaces [packages/ui/package.json:2-6]().

Sources: [packages/web/package.json:6-9](), [packages/electron/package.json:8-9](), [packages/vscode/package.json:35](), [packages/ui/package.json:2-6](), [AGENTS.md:29-30]()

---

## Relationship to OpenCode Backend

The OpenCode backend (`opencode` CLI) functions as the AI inference and session management engine, while OpenChamber acts as a multi-surface control panel and collaboration UI shell around it.

Key points of integration include:

- The `@openchamber/web` package provides an Express server that manages the local OpenCode process lifecycle, proxies requests, handles CLI commands, and manages lifecycle events [packages/web/package.json:6]().

- The `@openchamber/electron` desktop application bundles OpenCode binaries directly and launches the OpenChamber backend in-process without a separate sidecar [packages/electron/package.json:9-10](), [AGENTS.md:37-38]().

- The VS Code extension interacts with OpenCode running as a background service via `OpenCodeManager` [packages/vscode/src/opencode.ts:71-88]() and resolves the OpenCode CLI via PATH or configured environment [packages/vscode/CHANGELOG.md:5]().

- The repository exposes an Agent Control Tool offering a typed action allowlist interface for managing sessions, worktrees, and scheduled tasks through secure communication with OpenCode [CHANGELOG.md:83-85]().

Sources: [AGENTS.md:34-38](), [packages/electron/package.json:9-10](), [packages/vscode/src/opencode.ts:71-88](), [packages/vscode/CHANGELOG.md:5](), [CHANGELOG.md:83-85]()

---

## Supporting Infrastructure and Agent Guidance

The OpenChamber repository includes several key directories and configurations that provide building blocks, development utilities, quality enforcement, and AI agent-driven workflows:

- **`scripts/`**: Development and utility scripts for live development, testing, version bumping, changelog generation, and performance profiling [package.json:24-106]().

- **`.github/`**: CI/CD workflows automating continuous integration, release builds, and packaging pipelines.

- **`.opencode/`**: Configuration files for the managed OpenCode runtime environment, including agent prompts and LSP settings.

- **`.agents/`**: The project skill libraries live under `.agents/skills/`, containing detailed behavior definitions, checklists, and workflows that agents must load before applying changes. `AGENTS.md` serves as the root agent guide and enforces repository-wide constraints [AGENTS.md:1-23]().

- **`changelog/`**: Structured markdown files defining release notes, built and validated via scripts in `scripts/changelog` [package.json:49-50](). The `CHANGELOG.md` file is a legacy snapshot for backward compatibility [CHANGELOG.md:3]().

- **`tools/oxlint`**: Anti-slop linting rules and quality enforcement tools (`oxlint -c oxlint.anti-slop.config.ts`) aimed at maintaining code health [package.json:44]().

- **`docs/`**: MDX-based product user and technical documentation authored for end users and contributors [AGENTS.md:31]().

Sources: [AGENTS.md:1-31](), [package.json:24-106](), [CHANGELOG.md:3]()

---

## Monorepo Layout and Architecture Overview

OpenChamber is managed as a Bun-based monorepo workspace with the following structure:

```
openchamber-monorepo/
├── packages/
│   ├── ui/               # @openchamber/ui - shared React UI components and state
│   ├── web/              # @openchamber/web - Express server, CLI, web SPA
│   ├── electron/         # @openchamber/electron - Native desktop runtime shell
│   ├── vscode/           # openchamber - VS Code extension
│   └── mobile/           # @openchamber/mobile - Capacitor iOS/Android shell
├── scripts/              # Development scripts and tooling
├── .github/              # GitHub Actions CI/CD workflows
├── .opencode/            # OpenCode runtime and agent config
├── .agents/              # Agent skills and behavior libraries
├── changelog/            # Release note source markdowns
├── tools/                # Build helpers and linting tools (oxlint)
└── docs/                 # Product documentation in MDX
```

---

### Diagram: Mapping Natural Language Spaces to Code Entities

This diagram illustrates how user-facing and domain concepts in OpenChamber’s "Natural Language Space" map to specific code entities and packages in the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Chat["Chat and Messaging"]
        StateSync["State Synchronization"]
        DesktopApp["Desktop Application"]
        MobileApp["Mobile Application"]
        VSCodeExt["VS Code Extension"]
    end

    subgraph "Code Entity Space"
        UIPkg["packages/ui\n(@openchamber/ui)"]
        WebPkg["packages/web\n(@openchamber/web)"]
        ElecPkg["packages/electron\n(@openchamber/electron)"]
        MobPkg["packages/mobile\n(@openchamber/mobile)"]
        VSCodePkg["packages/vscode\n(openchamber)"]
        
        UseMsgStore["useMessageStore\n(packages/ui/src/stores)"]
        SyncStateSkill["sync-state-invariants\n(.agents/skills)"]
        ElectronMain["entry.mjs\n(packages/electron)"]
        CapacitorCore["@capacitor/core\n(packages/mobile)"]
        VSCodeExtensionEntry["extension.js\n(packages/vscode)"]
    end

    Chat --> UseMsgStore
    StateSync --> SyncStateSkill
    DesktopApp --> ElectronMain
    MobileApp --> CapacitorCore
    VSCodeExt --> VSCodeExtensionEntry

    UseMsgStore --> UIPkg
    SyncStateSkill --> UIPkg
    ElectronMain --> ElecPkg
    CapacitorCore --> MobPkg
    VSCodeExtensionEntry --> VSCodePkg
```

Sources: [package.json:8-10](), [packages/ui/package.json:2-6](), [packages/web/package.json:2-6](), [packages/electron/package.json:2-10](), [packages/vscode/package.json:1-35](), [packages/mobile/package.json:2-29](), [AGENTS.md:25-30]()

---

### Diagram: Request Flow from User to OpenCode Backend

This sequence diagram shows the typical flow of user interaction through OpenChamber's UI layers down to the OpenCode AI backend, highlighting package responsibilities and data routing.

```mermaid
sequenceDiagram
    participant User as "User (Browser / Native App)"
    participant UI as "packages/ui\n(React + Zustand)"
    participant SDK as "@opencode/client\n(opencodeClient)"
    participant WebServer as "packages/web\n(Express Server)"
    participant OpenCode as "opencode binary\n(AI Backend)"

    User->>UI: "Sends chat message"
    UI->>SDK: "Calls session.chat() API"
    SDK->>WebServer: "Performs POST /api/session/:id/chat"
    WebServer->>OpenCode: "Forward request to OpenCode backend"
    OpenCode-->>WebServer: "Streams reply (SSE or WebSocket)"
    WebServer-->>SDK: "Pushes streamed updates"
    SDK-->>UI: "Dispatch RoutedOpencodeEvents"
    UI-->>User: "Renders chat message and code diffs"

    Note over WebServer, OpenCode: "Web routes HTTP+SSE / Desktop uses similar flow"
```

Sources: [packages/ui/package.json:49](), [packages/web/package.json:30](), [packages/electron/package.json:8](), [AGENTS.md:34-36]()

---

## Technology Stack

| Layer               | Technology & Version                      |
|---------------------|-----------------------------------------|
| **Package Manager**  | Bun `1.4.3` [package.json:7]()           |
| **Language**        | TypeScript `~7.0.2`, React `^19.1.1` [package.json:109](), [packages/ui/package.json:76]() |
| **UI & Styling**     | Tailwind CSS `^4.0.0`, Zustand `^5.0.8`, Base UI `^1.4.0` [packages/ui/package.json:17,90,93]() |
| **Build & Tooling**  | Vite `^7.1.2`, oxlint `1.88.0` [package.json:67,82]() |
| **Web Server**       | Express `^5.1.0` [packages/web/package.json:42]() |
| **Desktop Shell**    | Electron `^44.9.0` [packages/electron/package.json:22]() |
| **Mobile Shell**     | Capacitor `^8.4.1` [bun.lock:115]() |
| **Terminal Integration** | `bun-pty` `0.5.1`, `node-pty` `1.2.0-beta.15` [packages/web/package.json:39,47]() |
| **AI SDK**           | `@opencode/client` `2.1.2` [package.json:133]() |

This technology stack enables OpenChamber's consistent behavior and user experience across diverse platforms.

Sources: [package.json:7,67,82,109,133](), [packages/ui/package.json:17,76,90,93](), [packages/web/package.json:39,42,47](), [packages/electron/package.json:22](), [bun.lock:115]()

---

For comprehensive treatment of architectural design, monorepo structure, runtime boundaries, project skills systems, and build tooling, please see [Architecture and Monorepo Structure](#1.1).

For detailed installation procedures, environment variables, Docker usage, CI/CD release pipelines, and developer tooling scripts, refer to [Installation and Deployment](#1.2).

---

# Page: Architecture and Monorepo Structure

# Architecture and Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/clack-cli-patterns/SKILL.md](.agents/skills/clack-cli-patterns/SKILL.md)
- [.agents/skills/communication-style/SKILL.md](.agents/skills/communication-style/SKILL.md)
- [.agents/skills/desktop-shell/SKILL.md](.agents/skills/desktop-shell/SKILL.md)
- [.agents/skills/drag-to-reorder/SKILL.md](.agents/skills/drag-to-reorder/SKILL.md)
- [.agents/skills/openchamber-change-discipline/SKILL.md](.agents/skills/openchamber-change-discipline/SKILL.md)
- [.agents/skills/performance-engineering/SKILL.md](.agents/skills/performance-engineering/SKILL.md)
- [.agents/skills/pr-review/SKILL.md](.agents/skills/pr-review/SKILL.md)
- [.agents/skills/relay-transport/SKILL.md](.agents/skills/relay-transport/SKILL.md)
- [.agents/skills/settings-ui-patterns/SKILL.md](.agents/skills/settings-ui-patterns/SKILL.md)
- [.agents/skills/sync-state-invariants/SKILL.md](.agents/skills/sync-state-invariants/SKILL.md)
- [.agents/skills/theme-system/SKILL.md](.agents/skills/theme-system/SKILL.md)
- [.agents/skills/triage-issues/SKILL.md](.agents/skills/triage-issues/SKILL.md)
- [.agents/skills/triage-issues/references/feature-facts.md](.agents/skills/triage-issues/references/feature-facts.md)
- [.agents/skills/triage-prs/SKILL.md](.agents/skills/triage-prs/SKILL.md)
- [.agents/skills/triage-prs/scripts/finish.sh](.agents/skills/triage-prs/scripts/finish.sh)
- [.agents/skills/triage-prs/scripts/prep.sh](.agents/skills/triage-prs/scripts/prep.sh)
- [.agents/skills/ui-api-decoupling/SKILL.md](.agents/skills/ui-api-decoupling/SKILL.md)
- [.agents/skills/update-changelog/SKILL.md](.agents/skills/update-changelog/SKILL.md)
- [.agents/skills/writing-for-agents/SKILL.md](.agents/skills/writing-for-agents/SKILL.md)
- [.github/DISCUSSION_TEMPLATE/ideas.yml](.github/DISCUSSION_TEMPLATE/ideas.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [.openchamber/project.json](.openchamber/project.json)
- [.opencode/agent/issue-intake.md](.opencode/agent/issue-intake.md)
- [.opencode/agent/pr-review-bot.md](.opencode/agent/pr-review-bot.md)
- [.opencode/agent/review.md](.opencode/agent/review.md)
- [.opencode/agent/summarize.md](.opencode/agent/summarize.md)
- [.opencode/commands/as-fixes.md](.opencode/commands/as-fixes.md)
- [.opencode/commands/as-follow-up.md](.opencode/commands/as-follow-up.md)
- [.opencode/commands/maintenance-review.md](.opencode/commands/maintenance-review.md)
- [.opencode/commands/rd-fixes.md](.opencode/commands/rd-fixes.md)
- [.opencode/commands/rd-follow-up.md](.opencode/commands/rd-follow-up.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [bun.lock](bun.lock)
- [changelog/index.json](changelog/index.json)
- [changelog/unreleased.md](changelog/unreleased.md)
- [oxlint.anti-slop.config.ts](oxlint.anti-slop.config.ts)
- [package.json](package.json)
- [packages/electron/entry.mjs](packages/electron/entry.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/lib/browser/url.test.ts](packages/ui/src/lib/browser/url.test.ts)
- [packages/ui/src/lib/browser/url.ts](packages/ui/src/lib/browser/url.ts)
- [packages/vscode/CHANGELOG.md](packages/vscode/CHANGELOG.md)
- [packages/vscode/package.json](packages/vscode/package.json)
- [packages/web/package.json](packages/web/package.json)
- [scripts/anti-slop.mjs](scripts/anti-slop.mjs)
- [scripts/react-doctor.mjs](scripts/react-doctor.mjs)

</details>



This page describes the physical layout and architectural governance of the OpenChamber repository: the Bun workspace configuration, platform packages, build workflows, instruction order, project skills, Oxlint lint rules, and changelog tooling. For information about deploying the resulting artifacts, see 1.2 Installation and Deployment. For details on what each platform package does at runtime, see 2. Platform Packages.

---

## Monorepo Workspace and Package Layout

The repository is a [Bun](https://bun.sh/) workspace monorepo. The root `package.json` pins the package manager version and declares workspace packages under a unified glob pattern:

| Field             | Value                                   | Sources                  |
|-------------------|-----------------------------------------|--------------------------|
| `packageManager`   | `bun@1.4.3`                             | [package.json:7]()       |
| `workspaces`       | `["packages/*", "packages/sdk/examples/*"]` | [package.json:8-11]()  |
| `engines.node`     | `>=24.14.0`                             | [package.json:12-14]()   |

All active packages live under `packages/`, accompanied by supporting infrastructure directories:

- `.agents/skills/` and `.claude/skills/`: Project skill libraries for agents and domain workflows.
- `.opencode/`: OpenCode agents, commands, and language server protocol (LSP) configurations.
- `scripts/`: Helper scripts including changelog tooling, version bumping, and dev launchers.
- `changelog/`: Raw markdown release notes source files.
- `tools/oxlint/`: Custom Oxlint anti-slop lint rules and configuration (`oxlint.anti-slop.config.ts`).
- `.github/`: CI/CD workflows and release automation.
- `docs/`: Documentation site content (outside Bun workspace).

The **monorepo directory layout** is:

```
openchamber/
├── package.json          # Root workspace config + top-level scripts
├── bun.lock              # Shared monorepo lockfile
├── AGENTS.md             # Root agent guide and instruction order
├── .agents/skills/       # Project skill library (agent & human workflows)
├── .claude/skills/       # Claude-specific skill mirrors and extensions
├── .opencode/            # OpenCode agents, commands, and configs
├── scripts/              # Helper scripts (version bump, changelog, etc)
├── changelog/            # Markdown release note source files
├── oxlint.anti-slop.config.ts # Anti-slop oxlint configuration
├── .github/              # GitHub workflows and automation
├── docs/                 # Product documentation site (non-Bun workspace)
└── packages/
    ├── ui/               # Shared React UI library and state management
    ├── web/              # Express server + Web UI + CLI frontend
    ├── electron/         # Electron native desktop shell
    ├── vscode/           # VS Code extension host and webview runtime
    ├── mobile/           # Capacitor-based mobile shell and UI
    ├── sdk/              # Guest SDK contract for third-party panels
    └── docs/             # Documentation site workspace
```

Sources: [package.json:1-14](), [bun.lock:1-7](), [AGENTS.md:23-31]()

---

## Core Agent Guide, Instruction Order, and Runtime Boundaries

OpenChamber enforces strict architectural governance to maintain code quality, runtime separation, and clear development processes via `AGENTS.md`.

### Instruction Order

Contributor agents and developers **MUST** follow this mandatory order before editing any file, ensuring consistent context and avoiding conflicted changes:

1. Follow the root `AGENTS.md` guide to understand repository goals, constraints, and workflows [AGENTS.md:13-15]().
2. Load all applicable project skills from `.agents/skills/` and `.claude/skills/` whose `description` matches the change. Any source change starts with `openchamber-change-discipline` [AGENTS.md:14-16]().
3. Read the nearest `DOCUMENTATION.md` (under `packages/**`) for each module you change, and the package `README.md` for package-level work [AGENTS.md:17-18]().
4. Follow local code and test precedent [AGENTS.md:19]().

If these sources conflict, developers and agents must stop and resolve the conflict rather than silently choosing one [AGENTS.md:21]().

### Runtime Boundary Rules

To maintain portability and architectural clarity across multiple deployment targets, runtime boundaries are strictly enforced:

| Package                | Role                                                                    | Boundary Notes                                 |
|------------------------|-------------------------------------------------------------------------|------------------------------------------------|
| `packages/ui`           | Shared React UI components, state management, runtime contracts         | Pure client code; used by Web, Desktop, VSCode, Mobile [AGENTS.md:26]() |
| `packages/web`          | Web surfaces, Express API server, OpenChamber CLI, OpenCode lifecycle    | Runs in Node/Bun environment on server [AGENTS.md:27]() |
| `packages/electron`     | Native desktop shell, Electron main & preload processes                  | Electron privileged boundary with OS access [AGENTS.md:28]() |
| `packages/vscode`       | VS Code extension host, webview, runtime bridge                         | Runs in VS Code sandbox with limited API [AGENTS.md:29]() |
| `packages/mobile`       | Capacitor shell for iOS/Android bridging to mobile web views            | Native mobile environment plus web UI [AGENTS.md:30]() |
| `packages/docs`         | Documentation site static assets and MDX content                        | Static content only, outside Bun workspace [AGENTS.md:31]() |
| `packages/sdk`          | Guest SDK types and protocol contracts for third-party extensions       | Pure types and API envelopes (`connectHost`) [AGENTS.md:32]() |
| `packages/extensions`   | App-owned SDK extensions and build registry                             | App-owned integrations [AGENTS.md:33]() |

Shared UI calls official OpenCode APIs through `@opencode/client` (OpenCode 2.x) via `opencodeClient`; wire shapes stay inside `packages/ui/src/lib/opencode/` [AGENTS.md:35](). Electron starts the OpenChamber backend in-process, never as a sidecar [AGENTS.md:37]().

Sources: [AGENTS.md:9-38]()

---

## Project Skills System and OpenCode Agents

### Project Skills Library

OpenChamber models domain logic, workflows, and instructions as *skills* in structured Markdown files located in `.agents/skills/*/SKILL.md` and `.claude/skills/` [AGENTS.md:69-72](). Each skill has YAML frontmatter with `name` and `description` fields defining its activation scope [AGENTS.md:71-72]().

Key skills include:
- `openchamber-change-discipline`: Mandatory start for any source change.
- `communication-style`: Dictates tone, plain words, and communication invariants [AGENTS.md:63-68]().
- `relay-transport`: Governs the OpenChamber Relay transport protocol.
- `desktop-shell`: Manages Electron shell specifics.
- `sync-state-invariants`: Enforces store synchronization rules.
- `triage-prs`: Manages PR queue sweeps and verdict reviews [.agents/skills/triage-prs/SKILL.md:1-46]().

### OpenCode Agents and Commands

The `.opencode/` directory contains backend agent definitions (such as `.opencode/agent/pr-review-bot.md` and `.opencode/agent/issue-intake.md`) and commands (such as `.opencode/commands/maintenance-review.md`, `.opencode/commands/rd-fixes.md`, and `.opencode/commands/as-fixes.md`) that automate routines, code reviews, and triage activities in tandem with the project skills.

Sources: [AGENTS.md:69-75](), [.agents/skills/triage-prs/SKILL.md:1-46]()

---

## Quality Control: Oxlint and Anti-Slop Enforcement

OpenChamber maintains strict code quality and anti-slop checks through specialized scripts and linters:

- **Oxlint & Anti-Slop Linting:** Configured via `tools/oxlint/oxlint.config.ts` and root `oxlint.anti-slop.config.ts`. Invoked via `bun run lint:anti-slop` [package.json:44](). The anti-slop oxlint plugin detects low-evidence typing, unjustified type assertions, `unknown`/`object`/`Record<string, unknown>` contracts, and ad-hoc `typeof` narrowing [AGENTS.md:79]().
- **Anti-slop script (`scripts/anti-slop.mjs`):** Invoked via `bun run deslop` [package.json:84]().
- **React Doctor (`scripts/react-doctor.mjs`):** Invoked via `bun run doctor` [package.json:83]() to check React and store hygiene.
- **Dead Code Detection:** Utilizes Knip via `bun run dead-code` (kept at zero findings) [package.json:82](), [AGENTS.md:79]().
- **Change Validation:** Before every commit, `bun run check:changed` must pass [AGENTS.md:79]().

Sources: [package.json:44,81-84](), [AGENTS.md:79-80]()

---

## Changelog Directory and `scripts/changelog` Tooling

Release notes are maintained as modular markdown source files in the `changelog/` directory:
- `changelog/unreleased.md` serves as the live staging area for pending release notes edited only on maintainer request [AGENTS.md:47](), [changelog/unreleased.md:1-10]().
- Root `CHANGELOG.md` is a legacy static copy for app versions up to 1.22.1 and is not regenerated automatically [CHANGELOG.md:1-4]().

Scripts in `scripts/changelog/` include:
- `build.mjs`: Compiles release notes into `changelog/index.json`.
- `check`: Validates changelog consistency via `bun run changelog:check` [package.json:50]().
- `changelog-card/generate.mjs`: Generates summary cards via `bun run changelog-card` [package.json:48]().

Sources: [AGENTS.md:47](), [CHANGELOG.md:1-4](), [package.json:48-50](), [changelog/unreleased.md:1-10]()

---

## Build Workflow and Scripts

OpenChamber leverages Bun workspace scripts for orchestration:

| Script           | Command                                                                                                   | Purpose                                  | Sources                  |
|------------------|-----------------------------------------------------------------------------------------------------------|------------------------------------------|--------------------------|
| `build`          | `bun run --sequential --filter '!@openchamber/mobile' build && bun run --cwd packages/mobile build:assets`| Build full workspace, mobile assets last | [package.json:27]()      |
| `dev`            | `node ./scripts/dev-web-hmr.mjs`                                                                            | Starts the web dev server with HMR       | [package.json:25]()      |
| `lint:anti-slop` | `oxlint -c oxlint.anti-slop.config.ts`                                                                    | Fast linting with anti-slop rule set     | [package.json:44]()      |
| `check:changed`  | `node scripts/check-changed.mjs`                                                                          | Pre-commit check for changed files       | [package.json:45]()      |
| `version:bump`   | `node scripts/bump-version.mjs`                                                                             | Synchronizes package versions            | [package.json:90]()      |

Package-level builds and checks:

| Package     | Build Command                           | Type Check Command                       | Sources                  |
|-------------|----------------------------------------|------------------------------------------|--------------------------|
| `web`       | `bun run --cwd packages/web build`     | `bun run --cwd packages/web type-check`  | [package.json:28,35]()   |
| `ui`        | `bun run --cwd packages/ui build`      | `bun run --cwd packages/ui type-check`   | [package.json:30,36]()   |
| `electron`  | `bun run --cwd packages/electron build`| `bun run --cwd packages/electron type-check` | [package.json:32,38]()   |
| `mobile`    | `bun run --cwd packages/mobile build`  | `bun run --cwd packages/mobile type-check` | [package.json:33]()      |
| `vscode`    | `bun run --cwd packages/vscode build`  | `bun run --cwd packages/vscode type-check` | [package.json:78,80]()   |

Sources: [package.json:23-106]()

---

## Data Flow and Entity Mapping

### Natural Language to Agent Instruction & Skill Resolution Flow

This diagram maps natural language instructions and task prompts to concrete code governance entities (`AGENTS.md`, `.agents/skills/`, and `tools/oxlint`).

```mermaid
graph TD
  UserTask["UserPromptOrTask"] --> AgentsMd["AGENTS.md"]
  AgentsMd --> SkillLoader["ProjectSkillsLoader\n(.agents/skills/*, .claude/skills/*)"]
  SkillLoader --> SkillMatch["SkillMatching\n(openchamber-change-discipline, relay-transport)"]
  SkillMatch --> LocalDocs["ReadNearestDocumentation\n(packages/**/DOCUMENTATION.md)"]
  LocalDocs --> RuntimeRules["EnforceRuntimeBoundaries\n(packages/ui, packages/web, packages/electron)"]
  RuntimeRules --> OxlintCheck["OxlintAntiSlopEngine\n(tools/oxlint, oxlint.anti-slop.config.ts)"]

  subgraph "NaturalLanguageSpace"
    UserTask
  end

  subgraph "CodeEntitySpace"
    AgentsMd
    SkillLoader
    SkillMatch
    LocalDocs
    RuntimeRules
    OxlintCheck
  end
```
Sources: [AGENTS.md:9-22](), [package.json:44](), [tools/oxlint/oxlint.config.ts]()

---

### Monorepo Workspace and Package Boundary Architecture

This diagram maps workspace packages and build artifacts to their underlying runtime engines and SDK clients.

```mermaid
graph TD
  WorkspaceRoot["package.json workspace root"] --> PackageUI["packages/ui"]
  WorkspaceRoot --> PackageWeb["packages/web"]
  WorkspaceRoot --> PackageElectron["packages/electron"]
  WorkspaceRoot --> PackageVSCode["packages/vscode"]
  WorkspaceRoot --> PackageMobile["packages/mobile"]
  WorkspaceRoot --> PackageSDK["packages/sdk"]

  PackageUI --> OpencodeClient["@opencode/client SDK"]
  PackageWeb --> OpencodeClient
  PackageElectron --> PackageWeb
  PackageVSCode --> PackageUI
  PackageMobile --> PackageUI

  subgraph "NaturalLanguageSpace"
    WorkspaceRoot
  end

  subgraph "CodeEntitySpace"
    PackageUI
    PackageWeb
    PackageElectron
    PackageVSCode
    PackageMobile
    PackageSDK
    OpencodeClient
  end
```
Sources: [package.json:1-14](), [packages/electron/package.json:10-17](), [packages/ui/package.json:14-91](), [packages/web/package.json:30-36]()

---

# Summary

The OpenChamber monorepo uses Bun workspace governance (`bun@1.4.3`) to coordinate its specialized runtime packages (`packages/ui`, `packages/web`, `packages/electron`, `packages/vscode`, `packages/mobile`, `packages/sdk`, `packages/docs`). Strict instruction ordering (`AGENTS.md`), project skill catalogs (`.agents/skills/`), and anti-slop lint rules (`tools/oxlint`) ensure high code quality, architectural integrity, and predictable development workflows.

Sources: Composite of all cited files and line ranges.

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/bot-help.yml](.github/workflows/bot-help.yml)
- [.github/workflows/bot-summarize.yml](.github/workflows/bot-summarize.yml)
- [.github/workflows/build-macos-arm64-dmg.yml](.github/workflows/build-macos-arm64-dmg.yml)
- [.github/workflows/docs-source.yml](.github/workflows/docs-source.yml)
- [.github/workflows/issue-intake.yml](.github/workflows/issue-intake.yml)
- [.github/workflows/label-merge-conflict.yml](.github/workflows/label-merge-conflict.yml)
- [.github/workflows/mobile-ci.yml](.github/workflows/mobile-ci.yml)
- [.github/workflows/mobile-release.yml](.github/workflows/mobile-release.yml)
- [.github/workflows/oc-integration.yml](.github/workflows/oc-integration.yml)
- [.github/workflows/oc-review.yml](.github/workflows/oc-review.yml)
- [.github/workflows/opencode-smoke.yml](.github/workflows/opencode-smoke.yml)
- [.github/workflows/opencode.yml](.github/workflows/opencode.yml)
- [.github/workflows/pr-intake.yml](.github/workflows/pr-intake.yml)
- [.github/workflows/pr-review.yml](.github/workflows/pr-review.yml)
- [.github/workflows/release-desktop-smoke.yml](.github/workflows/release-desktop-smoke.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sdk-preview.yml](.github/workflows/sdk-preview.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/vscode-extension.yml](.github/workflows/vscode-extension.yml)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [packages/docs/content/docs/de/environment.mdx](packages/docs/content/docs/de/environment.mdx)
- [packages/docs/content/docs/environment.mdx](packages/docs/content/docs/environment.mdx)
- [packages/docs/content/docs/es/environment.mdx](packages/docs/content/docs/es/environment.mdx)
- [packages/docs/content/docs/fr/environment.mdx](packages/docs/content/docs/fr/environment.mdx)
- [packages/docs/content/docs/ja/environment.mdx](packages/docs/content/docs/ja/environment.mdx)
- [packages/docs/content/docs/ko/environment.mdx](packages/docs/content/docs/ko/environment.mdx)
- [packages/docs/content/docs/pl/environment.mdx](packages/docs/content/docs/pl/environment.mdx)
- [packages/docs/content/docs/pt-br/environment.mdx](packages/docs/content/docs/pt-br/environment.mdx)
- [packages/docs/content/docs/tr/environment.mdx](packages/docs/content/docs/tr/environment.mdx)
- [packages/docs/content/docs/uk/environment.mdx](packages/docs/content/docs/uk/environment.mdx)
- [packages/docs/content/docs/zh-cn/environment.mdx](packages/docs/content/docs/zh-cn/environment.mdx)
- [packages/ui/src/components/session/sidebar/sessions/SessionTreeItem.behavior.test.tsx](packages/ui/src/components/session/sidebar/sessions/SessionTreeItem.behavior.test.tsx)
- [packages/ui/src/components/session/sidebar/sessions/SessionTreeItem.tsx](packages/ui/src/components/session/sidebar/sessions/SessionTreeItem.tsx)
- [packages/ui/src/components/ui/JsonTreeView.test.tsx](packages/ui/src/components/ui/JsonTreeView.test.tsx)
- [packages/ui/src/components/ui/JsonTreeView.tsx](packages/ui/src/components/ui/JsonTreeView.tsx)
- [packages/ui/src/lib/opencode/projection.test.ts](packages/ui/src/lib/opencode/projection.test.ts)
- [packages/ui/src/lib/opencode/projection.ts](packages/ui/src/lib/opencode/projection.ts)
- [scripts/build-builtin-extensions.mjs](scripts/build-builtin-extensions.mjs)
- [scripts/build-builtin-extensions.test.mjs](scripts/build-builtin-extensions.test.mjs)
- [scripts/bump-version.mjs](scripts/bump-version.mjs)
- [scripts/bump-version.test.mjs](scripts/bump-version.test.mjs)
- [scripts/docker-entrypoint.sh](scripts/docker-entrypoint.sh)
- [scripts/oc-dev.config.example.json](scripts/oc-dev.config.example.json)
- [scripts/oc-dev.mjs](scripts/oc-dev.mjs)
- [scripts/perf/DOCUMENTATION.md](scripts/perf/DOCUMENTATION.md)
- [scripts/perf/accessibility.mjs](scripts/perf/accessibility.mjs)
- [scripts/perf/accessibility.test.mjs](scripts/perf/accessibility.test.mjs)
- [scripts/perf/compare-runs.mjs](scripts/perf/compare-runs.mjs)
- [scripts/perf/compare-runs.test.mjs](scripts/perf/compare-runs.test.mjs)
- [scripts/perf/fixture-provider.mjs](scripts/perf/fixture-provider.mjs)
- [scripts/perf/isolated-server.mjs](scripts/perf/isolated-server.mjs)
- [scripts/perf/json-tree-view.browser.test.mjs](scripts/perf/json-tree-view.browser.test.mjs)
- [scripts/perf/metrics.mjs](scripts/perf/metrics.mjs)
- [scripts/perf/run-summary.mjs](scripts/perf/run-summary.mjs)
- [scripts/perf/scenario.mjs](scripts/perf/scenario.mjs)
- [scripts/perf/toggle-analysis.mjs](scripts/perf/toggle-analysis.mjs)
- [scripts/perf/trace-analysis.mjs](scripts/perf/trace-analysis.mjs)
- [scripts/profile-compare.mjs](scripts/profile-compare.mjs)
- [scripts/profile-composer.mjs](scripts/profile-composer.mjs)
- [scripts/profile-idle.mjs](scripts/profile-idle.mjs)
- [scripts/profile-session.mjs](scripts/profile-session.mjs)
- [scripts/profile-switch.mjs](scripts/profile-switch.mjs)
- [scripts/profile-toggle.mjs](scripts/profile-toggle.mjs)

</details>



This page covers the technical implementation, architecture, and configuration options for installing and running OpenChamber across its supported deployment targets: the **web/CLI server**, **Docker containers**, **macOS/Windows/Linux desktop application**, **VS Code extension**, and **mobile platforms**. It also details CI/CD release pipelines, reverse proxy configurations, documentation infrastructure under `packages/docs`, and local development utilities inside the `scripts/` directory.

---

## Prerequisites and Runtime Boundaries

OpenChamber uses a monorepo architecture managed by Bun and requires the **OpenCode CLI** to be installed and discoverable in the environment `PATH`. Failure to locate the OpenCode binary prevents startup of the web server, desktop sidecar, and VS Code extension [`packages/web/bin/cli.js:151-176`]().

| Deployment Target  | Core Runtime Requirements                 | Entry Point / Executable                      |
|-------------------|------------------------------------------|----------------------------------------------|
| Web / CLI Server  | Node.js ≥ 22, Bun, OpenCode CLI          | `packages/web/bin/cli.js` [`packages/web/bin/cli.js:1-220`]() |
| Desktop (Electron) | macOS (arm64/x64), Windows (NSIS), Linux (AppImage) | `packages/electron/src/main.mjs` (referenced in CI workflows) |
| VS Code Extension  | VS Code 1.85+, Extension Host             | `packages/vscode/src/extension.ts`            |
| Mobile (Capacitor) | iOS / Android SDKs, Capacitor shell      | `packages/mobile/src/index.tsx`                |

OpenChamber segments runtime modes carefully to isolate features and permissions. This separation impacts telemetry, update flows, and CLI behavior [`Dockerfile:27-64`]().

Sources: [`packages/web/bin/cli.js:144-176`](), [`Dockerfile:27-64`]()

---

## Web and CLI Installation (`packages/web`)

The `@openchamber/web` package implements the primary `openchamber` CLI, which runs an Express web server and manages the OpenCode backend lifecycle. It supports commands for serving, stopping, tunneling, updating, and diagnostics [`packages/web/bin/cli.js:25-218`]().

### Installation Methods

1. **One-Line Installer Script**  
   The `scripts/install.sh` script automates installing the web CLI and dependencies. It verifies Bun and Node availability, installs dependencies, and ensures the OpenCode CLI presence.

2. **Global Package Installation**  
   Install via NPM or Bun globally:
   ```bash
   npm install -g @openchamber/web
   # or
   bun add -g @openchamber/web
   ```
   This exposes the `openchamber` CLI command system-wide.

### CLI Command Architecture

The main entry point is `packages/web/bin/cli.js` [`packages/web/bin/cli.js:25-220`](). Important commands include:

- `openchamber serve`  
  Starts the Express server on port (default 3000). It resolves the OpenCode CLI binary and forks the backend server [`packages/web/bin/cli.js:151-176`](), [`packages/web/bin/cli.js:204`]()

- `openchamber stop`  
  Stops running OpenChamber instances by reading PID files and sending termination signals or HTTP shutdown requests [`packages/web/bin/cli.js:61-67`]().

- `openchamber tunnel`  
  Manages reverse tunnels for remote access via Cloudflare or Ngrok, loading tunnel profiles and spawning related processes [`packages/web/bin/cli.js:47-69`]().

- `openchamber update`  
  Checks and applies software updates by interacting with update API endpoints.

Common environment variables configuring behavior include:

- `OPENCHAMBER_PORT` (default `3000`)
- `OPENCHAMBER_UI_PASSWORD` (enables UI authentication)
- `OPENCODE_CONFIG_DIR` (path to OpenCode config)
- `OPENCHAMBER_HOST` (host binding, e.g., `0.0.0.0` for Docker)

Sources: [`packages/web/bin/cli.js:20-220`]()

---

## Containerized Deployment (`Dockerfile`, `docker-compose.yml`)

OpenChamber provides a production-ready Docker image built from the included `Dockerfile`, alongside an optional `docker-compose.yml` for orchestration.

### Dockerfile Multi-Stage Build

The multi-stage Docker build uses `oven/bun:1.4.3` base images [`Dockerfile:1-79`]():

- **Base + Deps stage**  
  Copies root and package manifest files and runs:
  ```bash
  bun install --frozen-lockfile --ignore-scripts
  ```
  to install dependencies without triggering lifecycle scripts [`Dockerfile:5-15`]().

- **Builder stage**  
  Copies the full source tree and builds the SDK and web packages [`Dockerfile:17-25`]():
  ```bash
  bun run --cwd packages/sdk build
  bun run build:web
  ```

- **Runtime stage**  
  Based on a fresh `oven/bun:1.4.3` image, installs system packages (`bash`, `git`, `openssh-client`, `python3`), then:

  - Deletes the base image’s `bun` user (UID 1000) and creates a new `openchamber` user for correct volume mount permissions [`Dockerfile:41-46`]().
  - Globally installs the `@opencode/cli@2.1.2` npm binary [`Dockerfile:56`]().
  - Copies Cloudflare's `cloudflared` binary for tunnel support [`Dockerfile:59`]().
  - Sets environment variables for UTF-8 locale and production mode [`Dockerfile:61-64`]().
  - Copies built node modules, server code, and assets from builder stage [`Dockerfile:68-76`]().
  - Exposes port 3000 [`Dockerfile:78`]().
  - Configures entrypoint to `scripts/docker-entrypoint.sh` [`Dockerfile:80`]().

### Docker Entrypoint Script

`scripts/docker-entrypoint.sh` initializes runtime container environment:

- Ensures `.ssh` directory exists with proper permissions.
- Generates an Ed25519 SSH key pair if missing to support SSH remote instances.
- Outputs the public SSH key for user convenience.
- Maps deprecated `UI_PASSWORD` to canonical `OPENCHAMBER_UI_PASSWORD`.
- Forces server to bind on configurable `OPENCHAMBER_HOST` (default `0.0.0.0`).
- Runs the OpenChamber web server CLI command with authentication flags if configured.

### Docker Compose Support

`docker-compose.yml` can be used to orchestrate an OpenChamber container instance with:

- Persistent volume mapping for `~/.config/opencode`
- Port `3000` mapping to host
- Environment variables for password, tunnel, and UI configuration.

### Container Startup Flow Diagram

```mermaid
graph TD
  Dockerfile["Dockerfile Multi-stage Build"]
  Entrypoint["scripts/docker-entrypoint.sh"]
  OpenChamberCLI["packages/web/bin/cli.js (OpenChamber CLI)"]
  WebServer["packages/web/server/index.js (Express Server)"]
  OpenCodeBinary["opencode CLI installed globally"]
  Cloudflared["cloudflared tunnel binary"]
  HostVolumes["Host Volume: ~/.config/opencode"]
  ExposedPort3000["Container Port 3000 Web Server HTTP"]

  Dockerfile --> Entrypoint
  Entrypoint --> OpenChamberCLI
  OpenChamberCLI --> WebServer
  Entrypoint --> OpenCodeBinary
  Entrypoint --> Cloudflared
  HostVolumes --> Entrypoint
  ExposedPort3000 --> WebServer
```

Sources: [`Dockerfile:1-79`]()

---

## CI/CD Release Workflows

The repository integrates comprehensive GitHub Actions workflows in `.github/workflows/` to automate builds, tests, packaging, and releases.

### Main Release Workflow (`release.yml`)

- Triggered by semantic version tags `v*` or manual dispatch [`.github/workflows/release.yml:3-23`]().
- Checks out repository and resolves version from tag or input [`.github/workflows/release.yml:39-53`]().
- Generates release notes using `scripts/changelog/release-notes.mjs` [`.github/workflows/release.yml:60`]().
- Creates a draft GitHub Release with changelog [`.github/workflows/release.yml:63-79`]().
- Builds all packages using Bun and Node.js (`bun run build`) [`.github/workflows/release.yml:97-102`]().
- Publishes the `@openchamber/sdk` and `@openchamber/web` packages to npm [`.github/workflows/release.yml:107-134`]().
- Builds macOS Electron app binaries for arm64 and x64 platforms, including macOS code signing with secret certificates [`.github/workflows/release.yml:135-187`]().

### Mobile Release Workflow (`mobile-release.yml`)

- Runs manually or via workflow call with parameters for version, build number, and release tag [`.github/workflows/mobile-release.yml:1-62`]().
- Uses Gradle to build Android signed APK and AAB artifacts [`.github/workflows/mobile-release.yml:111-158`]().
- Uploads Android artifacts as GitHub Release assets if configured [`.github/workflows/mobile-release.yml:168-181`]().
- Prepares and uploads iOS IPA packages to TestFlight.

### Pull Request Review Automation (`pr-review.yml`, `pr-intake.yml`)

- Automates PR safety checks, including label management and throttling bot responses [`.github/workflows/pr-review.yml:1-159`]().
- Manages PR sizes and parking comments via `pr-intake.yml` [`.github/workflows/pr-intake.yml:1-125`]().
- Ensures sensitive files (e.g., `.agents/skills/`, workflows, AGENTS.md) are not modified without careful review [`.github/workflows/pr-review.yml:142`]().

### CI/CD Workflow Diagram

```mermaid
graph LR
  subgraph CI/CD_Workflows
    ReleaseYML[".github/workflows/release.yml"]
    MobileYML[".github/workflows/mobile-release.yml"]
    PRReviewYML[".github/workflows/pr-review.yml"]
  end

  subgraph Build_Artifacts
    NpmPackage["@openchamber/web npm tarball"]
    ElectronBinaries["Electron macOS arm64/x64 builds"]
    AndroidArtifacts["Android APK/AAB"]
    GitHubRelease["GitHub Draft Release"]
  end

  ReleaseYML --> NpmPackage
  ReleaseYML --> ElectronBinaries
  MobileYML --> AndroidArtifacts
  ReleaseYML --> GitHubRelease
```

Sources: [`.github/workflows/release.yml:1-187`](), [`.github/workflows/mobile-release.yml:1-62`](), [`.github/workflows/pr-review.yml:1-159`](), [`.github/workflows/pr-intake.yml:1-125`]()

---

## Development Utilities (`scripts/`)

The `scripts/` folder hosts a collection of utilities facilitating development, testing, profiling, and release engineering.

### `scripts/oc-dev.mjs`

The main developer utility script providing an interactive terminal menu and command-line interface for common local workflows [`scripts/oc-dev.mjs:1-146`]():

- Supports building and deploying the web package (`build-deploy-web`) [`scripts/oc-dev.mjs:54`]().
- Starts the web dev server with hot module reload (`start-web-dev`) [`scripts/oc-dev.mjs:56`]().
- Manages mobile platform builds, device connections, deploys, and logs [`scripts/oc-dev.mjs:57-58`]().
- Builds and launches the Electron desktop app in dev mode [`scripts/oc-dev.mjs:59-61`]().
- Runs and installs VS Code extension host with source watching [`scripts/oc-dev.mjs:62-63`]().
- Releases version bumping and validation functionality [`scripts/oc-dev.mjs:64`]().
- Reads configuration from `~/.config/openchamber/oc-dev.json` for user preferences and remote deployment targets [`scripts/oc-dev.mjs:38-43`]().

### Hot Module Reload and Dev Servers

- Vite-based web development server setup supporting HMR and API backend separation [`scripts/perf/DOCUMENTATION.md:83`]().
- VSCode extension host development automation via dedicated scripts [`scripts/oc-dev.mjs:62`]().

### Version Bumping Script

- `scripts/bump-version.mjs` adjusts version numbers and package manifests in preparation for release tagging [`scripts/oc-dev.mjs:32`]().

### Performance Profiling Scripts

- Includes scripts for automated profiling of CPU load, memory usage, event loop latency, and streaming performance [`scripts/perf/DOCUMENTATION.md:10-23`]().
- `scripts/profile-session.mjs` automates loading a session, sending prompts through CLI, and collecting trace data for performance diagnosis.

### Development Utilities Diagram

```mermaid
graph LR
  subgraph Development_Utilities
    OCDevScript["scripts/oc-dev.mjs"]
    BumpVersion["scripts/bump-version.mjs"]
    ProfileSession["scripts/profile-session.mjs"]
  end

  OCDevScript -->|invokes| BumpVersion
  OCDevScript -->|can run| ProfileSession
```

Sources: [`scripts/oc-dev.mjs:1-146`](), [`scripts/perf/DOCUMENTATION.md:1-25`]()

---

# Summary Diagram: Natural Language to Code Entity Map (Installation and Deployment)

```mermaid
graph TB
  subgraph Natural_Language_Space
    NL_Installer["Installer Script (install.sh)"]
    NL_Docker["Docker-based Container"]
    NL_CICD["CI/CD Release and Build Pipelines"]
    NL_DevUtils["Development Utility Scripts"]
    NL_DocsSite["Documentation Site (MDX)"]
  end

  subgraph Code_Entity_Space
    Dockerfile["Dockerfile + scripts/docker-entrypoint.sh"]
    ComposeFile["docker-compose.yml"]
    ReleaseWorkflow[".github/workflows/release.yml"]
    MobileReleaseWorkflow[".github/workflows/mobile-release.yml"]
    PRReviewWorkflow[".github/workflows/pr-review.yml"]
    OCDevMjs["scripts/oc-dev.mjs"]
    BumpVersionMjs["scripts/bump-version.mjs"]
    DocsContent["packages/docs/content/docs/"]
  end

  NL_Installer --> OCDevMjs
  NL_Docker --> Dockerfile
  NL_Docker --> ComposeFile
  NL_CICD --> ReleaseWorkflow
  NL_CICD --> MobileReleaseWorkflow
  NL_CICD --> PRReviewWorkflow
  NL_DevUtils --> OCDevMjs
  NL_DevUtils --> BumpVersionMjs
  NL_DocsSite --> DocsContent
```

Sources: [`Dockerfile:1-79`](), [`.github/workflows/release.yml:1-187`](), [`.github/workflows/mobile-release.yml:1-62`](), [`.github/workflows/pr-review.yml:1-159`](), [`scripts/oc-dev.mjs:1-146`]()

---

This concludes the detailed overview and technical reference for installing, deploying, and developing OpenChamber across all supported platforms and infrastructure options.

---

# Page: Platform Packages

# Platform Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [changelog/index.json](changelog/index.json)
- [changelog/unreleased.md](changelog/unreleased.md)
- [package.json](package.json)
- [packages/electron/README.md](packages/electron/README.md)
- [packages/electron/main.mjs](packages/electron/main.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/electron/ssh-manager.mjs](packages/electron/ssh-manager.mjs)
- [packages/electron/ssh-manager.test.mjs](packages/electron/ssh-manager.test.mjs)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/App.tsx](packages/ui/src/App.tsx)
- [packages/ui/src/contexts/theme-storage.test.ts](packages/ui/src/contexts/theme-storage.test.ts)
- [packages/ui/src/contexts/theme-storage.ts](packages/ui/src/contexts/theme-storage.ts)
- [packages/ui/src/lib/runtime-switch.runtime-key.test.ts](packages/ui/src/lib/runtime-switch.runtime-key.test.ts)
- [packages/ui/src/lib/runtime-switch.test.ts](packages/ui/src/lib/runtime-switch.test.ts)
- [packages/ui/src/lib/runtime-switch.ts](packages/ui/src/lib/runtime-switch.ts)
- [packages/ui/src/stores/useQuotaStore.same-origin.test.ts](packages/ui/src/stores/useQuotaStore.same-origin.test.ts)
- [packages/vscode/CHANGELOG.md](packages/vscode/CHANGELOG.md)
- [packages/vscode/package.json](packages/vscode/package.json)
- [packages/web/package.json](packages/web/package.json)

</details>



This parent page introduces the four platform-specific deployment packages within the OpenChamber monorepo:

- **Web application** (`packages/web`) [packages/web/package.json:2-10]()
- **Desktop application** (`packages/electron`) [packages/electron/package.json:2-10]()
- **VS Code extension** (`packages/vscode`) [packages/vscode/package.json:1-41]()
- **Mobile application** (`packages/mobile`) [bun.lock:108-112]()

Each platform package wraps the shared React UI component library in `@openchamber/ui` (`packages/ui`) [packages/ui/package.json:2-3]() and provides a platform-tailored host environment, backend integration, and lifecycle management for that target.

For the common React UI layer shared across all these packages, see [Shared UI Library](#3). For the backend Express API and OpenCode integration, see [Backend Services](#5).

---

## Package Layout

The OpenChamber monorepo uses a bun workspace managing packages under `packages/*` [package.json:8-10]().

| Directory | npm Package | Published | Description |
|-----------|-------------|-----------|-------------|
| `packages/web` | `@openchamber/web` [packages/web/package.json:2-3]() | ✅ Public [packages/web/package.json:11-13]() | CLI (`bin/cli.js`), Express server (`server/index.js`), PWA, daemon mode [packages/web/package.json:6-10]() |
| `packages/electron` | `@openchamber/electron` [packages/electron/package.json:2-3]() | ❌ Private [packages/electron/package.json:4-4]() | Electron native desktop app (`main.mjs`, `entry.mjs`) [packages/electron/package.json:9-9](), [packages/electron/README.md:1-5]() |
| `packages/vscode` | `openchamber` [packages/vscode/package.json:2-2]() | ❌ Private [packages/vscode/package.json:7-7]() | VS Code extension sidebar and panels (`dist/extension.js`) [packages/vscode/package.json:35-42]() |
| `packages/mobile` | `@openchamber/mobile` [bun.lock:109-110]() | ❌ Private [bun.lock:110-110]() | Capacitor iOS/Android mobile shell (`@capacitor/core`) [bun.lock:111-119]() |
| `packages/ui` | `@openchamber/ui` [packages/ui/package.json:2-3]() | ❌ Private [packages/ui/package.json:4-4]() | Shared React component library (`src/main.tsx`) [packages/ui/package.json:6-6]() |

Sources: [package.json:8-10](), [packages/web/package.json:2-13](), [packages/electron/package.json:2-9](), [packages/vscode/package.json:1-42](), [packages/ui/package.json:2-6](), [bun.lock:108-119]()

---

## Architecture and Code Entity Mapping

The platform packages depend on the shared UI library and interact with the OpenCode AI backend via `@opencode/client` [package.json:133-134](). 

Title: Monorepo Package Dependency and Code Entity Mapping
```mermaid
graph TD
  subgraph "CodeEntitySpace[Monorepo Packages]"
    ui["packages/ui\n(@openchamber/ui)"]
    web["packages/web\n(@openchamber/web)"]
    electron["packages/electron\n(@openchamber/electron)"]
    vscode["packages/vscode\n(openchamber)"]
    mobile["packages/mobile\n(@openchamber/mobile)"]
  end

  web -->|"workspace:*"| ui
  electron -->|"workspace:*"| web
  vscode -->|"workspace:*"| ui
  mobile -->|"workspace:*"| ui

  ui -->|"@opencode/client"| opencode["OpenCodeBackend\n(native AI backend process)"]
  web -->|"server/index.js HTTP proxy"| opencode
```
Sources: [package.json:8-13](), [packages/web/package.json:34-36](), [packages/ui/package.json:15-50](), [packages/electron/package.json:13-14](), [packages/vscode/package.json:35-36]()

---

## Hosting and Runtime Execution Flow

All platform packages render the same React `@openchamber/ui` application [packages/ui/package.json:6-6]() but differ in their hosting entry points and runtime IPC or proxy shims.

Title: Platform Hosting Runtime Execution Flow
```mermaid
flowchart LR
  subgraph "PackageWeb[packages/web]"
    webCLI["bin/cli.js\n(CLI entry)"]
    webServer["server/index.js\n(Express server)"]
    webDist["dist/\n(Vite build)"]
    webCLI -->|"spawns"| webServer
    webServer -->|"serves"| webDist
  end

  subgraph "PackageElectron[packages/electron]"
    electronMain["dist-bundle/main.mjs\n(Main Process)"]
    preload["preload.mjs\n(IPC Shim)"]
    sidecarWeb["packages/web/server/index.js\n(Sidecar Server)"]
    electronMain -->|"starts sidecar"| sidecarWeb
    electronMain -.->|"bridges IPC"| preload
  end

  subgraph "PackageVscode[packages/vscode]"
    extEntry["dist/extension.js\n(ESBuild bundle)"]
    webviewDist["dist/webview/\n(Webview UI)"]
    extEntry -->|"loads UI webview"| webviewDist
  end

  subgraph "PackageMobile[packages/mobile]"
    capCore["@capacitor/core\n(Native bridge)"]
    mobileApp["MobileApp Renderer\n(React UI)"]
    capCore -->|"native communication"| mobileApp
  end

  browser["Browser / PWA"]
  elecWebview["Electron Chromium"]
  vscodeWebview["VS Code Webview"]
  mobileShell["iOS/Android Native Shell"]

  webDist --> browser
  electronMain --> elecWebview
  webviewDist --> vscodeWebview
  mobileApp --> mobileShell
```
Sources: [packages/web/package.json:6-10](), [packages/electron/package.json:8-10](), [packages/vscode/package.json:35-36](), [bun.lock:114-125]()

---

## Web Application (`packages/web`)

This foundational platform package provides a full web server runtime with CLI support. It is published as `@openchamber/web` [packages/web/package.json:2-13]().

- **CLI (`bin/cli.js`)**: Implements commands like `serve`, `stop`, `restart`, and `status`, managing the Express server lifecycle and update checks [packages/web/package.json:9-10]().
- **Express server (`server/index.js`)**: Serves UI assets, API routes such as session management, Git integration, terminals, tunnels, and skill execution.
- **PWA support**: Includes manifest, service worker, and offline capabilities via `vite-plugin-pwa` [packages/web/package.json:101-101]().
- **Daemon mode**: Supports background operation.
- **Cloudflare Tunnel integration**: Enables exposing local servers securely to the internet.
- **Update mechanism**: Self-updating support coordinated via CLI.

For details, see [Web Application](#2.1).

Sources: [packages/web/package.json:1-114]()

---

## Desktop Application (`packages/electron`)

The Electron package provides a native desktop app for macOS, Windows, and Linux [packages/electron/package.json:2-8]().

- Runs the main Electron process at `dist-bundle/main.mjs` controlling app lifecycle, native menus, system tray, and update process [packages/electron/package.json:9-16]().
- Spins up the local sidecar OpenChamber server by importing `@openchamber/web/server/index.js` in `main.mjs` [packages/electron/README.md:9-11]().
- Uses `preload.mjs` as an IPC shim exposing safe APIs between the UI and Node context [packages/electron/package.json:73-73]().
- Provides SSH remote support with `ssh-manager.mjs` [packages/electron/main.mjs:15-15]().
- Supports Mini Chat window, frameless window controls, Linux AppImage packaging, macOS menu integrations, and a browser/preview panel [packages/electron/package.json:60-167]().
- Implements self-update logic via `electron-updater` [packages/electron/package.json:16-17]().
- Includes "Open in" Linux app discovery and file associations via `linux-app-discovery.mjs` [packages/electron/main.mjs:91-96]().

For details, see [Desktop Application](#2.2).

Sources: [packages/electron/package.json:1-213](), [packages/electron/README.md:1-98](), [packages/electron/main.mjs:1-150]()

---

## VS Code Extension (`packages/vscode`)

This package delivers the integration of OpenChamber into VS Code as an extension sidebar and editor panels [packages/vscode/package.json:1-41]().

- Manages VS Code extension activation lifecycle (`dist/extension.js`) [packages/vscode/package.json:35-35]().
- Implements managers and webview panel providers: `OpenCodeManager`, `ChatViewProvider`, `AgentManagerPanelProvider`, and `SessionEditorPanelProvider`.
- Registers commands to support chat interactions, agent control, code explanation, commenting, and session management [packages/vscode/package.json:62-171]().
- Hosts the React UI inside VS Code webviews, using bridge runtimes for filesystem, Git, configuration, and system interactions to communicate with the native backend.
- Provides localization through `l10n` files under the `l10n` directory [packages/vscode/package.json:36-36]().
- Supports activation on commands and view visibility events [packages/vscode/package.json:37-42]().

For details, see [VSCode Extension](#2.3).

Sources: [packages/vscode/package.json:1-329]()

---

## Mobile Application (`packages/mobile`)

The mobile package enables OpenChamber on iOS and Android using Capacitor as a native shell [bun.lock:108-119]().

- Implements a Capacitor iOS/Android shell combining native APIs with React UI rendering (`MobileApp`) [bun.lock:114-119]().
- Manages connection onboarding workflows, including QR pairing via `@capacitor-mlkit/barcode-scanning` [bun.lock:113-113]() and persistent mobile connections (`mobileConnections.ts`).
- Supports native push notification registration and handling via `@capacitor/push-notifications` [bun.lock:117-117]().
- Handles deep linking into the app.
- Includes mobile-specific UI shells and styling (`mobile.css`) for optimized mobile experience.
- Provides a build pipeline integrating web assets and native project code.

For details, see [Mobile Application](#2.4).

Sources: [package.json:33-33](), [bun.lock:108-128]()

---

## Shared Build Commands

The monorepo root `package.json` defines coordinated build and development scripts to build each platform package and the shared UI:

| Script | Description |
|---------------------|----------------------------------------------|
| `bun run build:web` | Build the web package with Vite [package.json:28-28](). |
| `bun run build:ui` | Build the shared React UI components [package.json:30-30](). |
| `bun run build:electron` | Build the Electron desktop app bundle [package.json:32-32](). |
| `bun run build:mobile` | Build the mobile assets [package.json:33-33](). |
| `bun run vscode:build` | Build the VSCode extension bundle [package.json:78-78](). |

These scripts enable parallel incremental builds for smooth development and release workflows.

Sources: [package.json:24-106]()

---

For deep-dive documentation, please see the respective child pages:

- [Web Application](#2.1)
- [Desktop Application](#2.2)
- [VSCode Extension](#2.3)
- [Mobile Application](#2.4)

---

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/electron/preload.mjs](packages/electron/preload.mjs)
- [packages/ui/src/components/layout/ContextPanel.tsx](packages/ui/src/components/layout/ContextPanel.tsx)
- [packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx](packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx)
- [packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx](packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx)
- [packages/ui/src/contexts/ThemeSystemContext.tsx](packages/ui/src/contexts/ThemeSystemContext.tsx)
- [packages/ui/src/hooks/useOnDemandComponent.test.tsx](packages/ui/src/hooks/useOnDemandComponent.test.tsx)
- [packages/ui/src/hooks/useOnDemandComponent.ts](packages/ui/src/hooks/useOnDemandComponent.ts)
- [packages/ui/src/hooks/useWindowControlsOverlayLayout.ts](packages/ui/src/hooks/useWindowControlsOverlayLayout.ts)
- [packages/ui/src/lib/api/types.ts](packages/ui/src/lib/api/types.ts)
- [packages/ui/src/lib/desktop.ts](packages/ui/src/lib/desktop.ts)
- [packages/ui/src/lib/guests/surfaces.ts](packages/ui/src/lib/guests/surfaces.ts)
- [packages/ui/src/lib/openInApps.ts](packages/ui/src/lib/openInApps.ts)
- [packages/ui/src/lib/persistence.test.ts](packages/ui/src/lib/persistence.test.ts)
- [packages/ui/src/lib/persistence.ts](packages/ui/src/lib/persistence.ts)
- [packages/ui/src/lib/runtime-auth.test.ts](packages/ui/src/lib/runtime-auth.test.ts)
- [packages/ui/src/lib/runtime-auth.ts](packages/ui/src/lib/runtime-auth.ts)
- [packages/ui/src/lib/settings/registry.ts](packages/ui/src/lib/settings/registry.ts)
- [packages/ui/src/lib/surfaces/DOCUMENTATION.md](packages/ui/src/lib/surfaces/DOCUMENTATION.md)
- [packages/ui/src/lib/surfaces/registry.test.ts](packages/ui/src/lib/surfaces/registry.test.ts)
- [packages/ui/src/lib/surfaces/registry.ts](packages/ui/src/lib/surfaces/registry.ts)
- [packages/ui/src/stores/useOpenInAppsStore.ts](packages/ui/src/stores/useOpenInAppsStore.ts)
- [packages/ui/src/stores/useUIStore.contextPanel.test.ts](packages/ui/src/stores/useUIStore.contextPanel.test.ts)
- [packages/ui/src/stores/useUIStore.ts](packages/ui/src/stores/useUIStore.ts)
- [packages/ui/src/types/desktop.d.ts](packages/ui/src/types/desktop.d.ts)
- [packages/vscode/src/settings-registry.json](packages/vscode/src/settings-registry.json)
- [packages/web/index.html](packages/web/index.html)
- [packages/web/public/pwa-192.png](packages/web/public/pwa-192.png)
- [packages/web/public/pwa-512.png](packages/web/public/pwa-512.png)
- [packages/web/public/pwa-maskable-192.png](packages/web/public/pwa-maskable-192.png)
- [packages/web/public/pwa-maskable-512.png](packages/web/public/pwa-maskable-512.png)
- [packages/web/public/site.webmanifest](packages/web/public/site.webmanifest)
- [packages/web/server/index.js](packages/web/server/index.js)
- [packages/web/server/lib/opencode/DOCUMENTATION.md](packages/web/server/lib/opencode/DOCUMENTATION.md)
- [packages/web/server/lib/opencode/pwa-manifest-routes.js](packages/web/server/lib/opencode/pwa-manifest-routes.js)
- [packages/web/server/lib/opencode/pwa-manifest-routes.test.js](packages/web/server/lib/opencode/pwa-manifest-routes.test.js)
- [packages/web/server/lib/opencode/settings-helpers.js](packages/web/server/lib/opencode/settings-helpers.js)
- [packages/web/server/lib/opencode/settings-helpers.test.js](packages/web/server/lib/opencode/settings-helpers.test.js)
- [packages/web/server/lib/opencode/settings-registry.json](packages/web/server/lib/opencode/settings-registry.json)
- [packages/web/server/lib/opencode/static-routes-runtime.js](packages/web/server/lib/opencode/static-routes-runtime.js)
- [packages/web/server/lib/opencode/static-routes-runtime.test.js](packages/web/server/lib/opencode/static-routes-runtime.test.js)
- [packages/web/src/main.tsx](packages/web/src/main.tsx)
- [packages/web/src/runtimeConfig.test.ts](packages/web/src/runtimeConfig.test.ts)
- [packages/web/src/runtimeConfig.ts](packages/web/src/runtimeConfig.ts)
- [packages/web/vite.config.ts](packages/web/vite.config.ts)
- [vite.config.ts](vite.config.ts)

</details>



This page documents the `packages/web` package of OpenChamber, which provides the web application platform. It includes details on the Express server entry point, the Vite build configuration, PWA manifest and service worker integration, CLI commands and daemon mode, tunnel provider integration, and the update mechanism.

---

## Overview

The `packages/web` package serves as the primary web-based distribution of OpenChamber (`@openchamber/web`). It consists of a React SPA built with Vite and a corresponding Node.js/Bun Express server (`server/index.js`) [packages/web/server/index.js:4-5](). The Express server orchestrates:

- OpenCode AI process lifecycle management
- PTY terminal session handling
- Tunnel provider lifecycle (e.g., Cloudflare, Ngrok)
- User authentication and request security
- Real-time event broadcasting to clients

The web client supports Progressive Web App (PWA) functionality, including dynamic manifest generation and service worker registration for offline support and installability.

### High-Level Component Mapping (Natural Language to Code Entities)

```mermaid
graph TD
  CLI["bin/cli.js\n(CLI Entry Point)"] -->|"spawns / controls"| SERVER["server/index.js\n(Express Server Entry Point)"]
  
  subgraph "Server Runtimes"
    SERVER --> TERM["createTerminalRuntime()\n(packages/web/server/lib/terminal/runtime.js)"]
    SERVER --> LIFECYCLE["createOpenCodeLifecycleRuntime()\n(packages/web/server/lib/opencode/lifecycle.js)"]
    SERVER --> TUNNELS["createTunnelProviderRegistry()\n(packages/web/server/lib/tunnels/registry.js)"]
    SERVER --> AUTH["createUiAuth()\n(packages/web/server/lib/ui-auth/ui-auth.js)"]
    SERVER --> SEC["createRequestSecurityRuntime()\n(packages/web/server/lib/security/request-security.js)"]
  end

  SERVER -->|"proxies requests"| OPENCODE["OpenCode CLI Backend"]
```

Sources:  
[packages/web/server/index.js:1-117]()

---

## CLI and Process Management (`bin/cli.js`)

The OpenChamber CLI enables running and controlling the web server, managing tunnels, lifecycle commands, and updates. It supports daemon mode for background execution.

### CLI Commands and Implementation

| Command   | Handler Function            | Description                                       | Reference                   |
|-----------|-----------------------------|-------------------------------------------------|-----------------------------|
| `serve`     | `createServeCommand()`       | Starts the Express server, supports foreground and daemon modes | CLI entry point |
| `stop`      | Provided by `createLifecycleCommands()` | Sends shutdown signal to running daemon          | CLI entry point |
| `restart`   | Provided by `createLifecycleCommands()` | Restarts the running server instance              | CLI entry point |
| `status`    | `statusCommand()`            | Reports current running OpenChamber instances    | CLI entry point |
| `update`    | `createUpdateCommand()`      | Performs update check and install flow            | CLI entry point |
| `tunnel`    | `createTunnelCommand()`      | Manages tunnel lifecycle and configuration        | CLI entry point |

### Daemon Mode and Instance File Management

- **PID and Instance Files**  
  The CLI maintains PID files and instance metadata files to track running background server daemons using helpers like `getPidFilePath()` and `getInstanceFilePath()`. These are used for lifecycle controls like stop and restart.  
- **Liveness Checks**  
  Functions such as `isOpenchamberProcessRunning()` send signal 0 to identified PIDs to verify if the OpenChamber process is still alive.  
- **OpenCode CLI Binary Resolution**  
  `checkOpenCodeCLI()` locates the `opencode` executable by checking environment overrides `OPENCODE_BINARY` or system `PATH`, issuing warnings or errors if not found.  

Sources:  
[packages/web/server/index.js:1-117]()

---

## Express Server Architecture (`server/index.js`)

The server entry point, implemented in `server/index.js`, constructs an Express app instance that:

- Declares middleware layers, including HTTP authentication, request security, and compression [packages/web/server/index.js:4-21]().
- Registers API routes for terminal sessions, sessions, scheduled tasks, tunnel management, notifications, and update mechanics [packages/web/server/index.js:43-116]().
- Initializes runtime modules that handle core functionality.

### Key Runtime Components

| Component            | Description                                                   | Reference                         |
|----------------------|---------------------------------------------------------------|----------------------------------|
| Terminal Runtime     | Manages PTY terminal sessions with event streams (WS/SSE)     | `createTerminalRuntime()` [packages/web/server/index.js:45-45]() |
| OpenCode Lifecycle   | Manages backend OpenCode CLI process lifecycle and env         | `createOpenCodeLifecycleRuntime()` [packages/web/server/index.js:57-57]() |
| Security & Authentication | Cookie-based UI login, token validation, tunnel auth               | `createUiAuth()`, `createRequestSecurityRuntime()` [packages/web/server/index.js:15-21]() |
| Tunnel Provider Registry | Manages and multiplexes multiple tunnel providers (Cloudflare/Ngrok) | `createTunnelProviderRegistry()` [packages/web/server/index.js:18-20]() |
| Session Assist & Goals | Idle timers, recap generation, and goal state machines           | `createSessionAssistRuntime()`, `createSessionGoalRuntime()` [packages/web/server/index.js:89-90]() |
| Notification & Push  | Notification templates, browser push and APNS support          | `createNotificationEmitterRuntime()` [packages/web/server/index.js:104-104]() |

### Express Server Main Runtime Initialization

```mermaid
graph TD
  SERVER["Express Server (server/index.js)"] --> AUTH["createUiAuth()"]
  SERVER --> SEC["createRequestSecurityRuntime()"]
  SERVER --> TUNNEL_REGISTRY["createTunnelProviderRegistry()"]
  TUNNEL_REGISTRY --> CLOUDFLARE["createCloudflareTunnelProvider()"]
  TUNNEL_REGISTRY --> NGROK["createNgrokTunnelProvider()"]
  SERVER --> TERMINAL["createTerminalRuntime()"]
  SERVER --> LIFECYCLE["createOpenCodeLifecycleRuntime()"]
  SERVER --> ENV["createOpenCodeEnvRuntime()"]
  SERVER --> SESSION_ASSIST["createSessionAssistRuntime()"]
  SERVER --> SESSION_GOAL["createSessionGoalRuntime()"]
  SERVER --> NOTIFICATIONS["createNotificationEmitterRuntime()"]
```

Sources:  
[packages/web/server/index.js:1-117]()

---

## Vite Build and PWA Integration

### Vite Build Configuration (`vite.config.ts`)

- Uses the official React plugin, leveraging Babel compiler transforms.
- Custom plugin monitors changes to theme JSON files for hot module reload.
- Integrates with `vite-plugin-pwa` using an `injectManifest` strategy that feeds a custom service worker (`sw.ts`).
- Defines multiple entry points for the main web app shell, mobile app shell, and mini chat helper app.
- API requests to `/api` and `/auth` are proxied to the backend server.

Sources:  
[packages/web/server/index.js:1-117]()

### PWA Manifest and Client-Side Logic (`index.html`)

- The HTML head includes favicons and Apple touch icons.
- Contains embedded client-side JavaScript that:
  - Normalizes PWA app name and orientation preferences.
  - Stores/retrieves these preferences in `localStorage`.
  - Normalizes and applies mobile keyboard mode preferences affecting viewport meta tags.
- Links to a manifest served dynamically by the backend (`/manifest.webmanifest`) which includes app metadata and recent session shortcuts for quick access.

Sources:  
[packages/web/server/index.js:1-117]()

### Client-Side Runtime (`src/main.tsx`)

- Registers the PWA service worker in production and unregisters any service worker in development.
- Creates configured runtime APIs, including IPC, storage, session, and notification APIs.
- Detects viewport breakpoint changes to toggle the UI layout between mobile and desktop variants automatically.
- Imports UI components from `@openchamber/ui`, initializes global styles, and hydrates the React component tree.

Sources:  
[packages/web/server/index.js:1-117]()

---

## Settings Persistence and Synchronization

The web app manages persistent UI and PWA settings with normalization and synchronization between client and server.

- The `settings-helpers.js` module defines helper functions to normalize values related to theme, PWA app attributes, and keyboard preferences, enforcing maximum lengths and restricting to allowed values [packages/web/server/lib/opencode/settings-helpers.js:1-169]().
- `LocalStorage` acts as a cache for runtime settings with keys scoped per runtime [packages/ui/src/lib/persistence.ts:63-100]().
- The `OpenChamberVisualSettings.tsx` React component exposes a settings UI panel enabling users to configure PWA install name, orientation, mobile keyboard mode, and theme selection [packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx:1-167]().

Sources:  
[packages/web/server/lib/opencode/settings-helpers.js:1-169](), [packages/ui/src/lib/persistence.ts:63-100](), [packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx:1-167]()

---

## Cloudflare and Tunnel Integration

OpenChamber supports securely exposing the web server over tunnels for remote access. Tunnel management is extensively integrated both in backend runtimes and CLI commands.

### Tunnel Modes and Providers

- **Tunnel Modes:**
  - `TUNNEL_MODE_QUICK`: Ephemeral tunnels with limited lifetime [packages/web/server/index.js:33-33]().
  - `TUNNEL_MODE_MANAGED_LOCAL`: Locally managed tunnels with persistent config [packages/web/server/index.js:31-31]().
  - `TUNNEL_MODE_MANAGED_REMOTE`: Cloud-managed tunnels providing remote exposure [packages/web/server/index.js:32-32]().

- **Supported Providers:**
  - **Cloudflare**: Primary managed tunnel provider integrated via `createCloudflareTunnelProvider()` [packages/web/server/index.js:19-19]().
  - **Ngrok**: Alternative tunnel provider supported via `createNgrokTunnelProvider()` [packages/web/server/index.js:20-20]().

### Tunnel Provider Registry and Runtime

- A centralized tunnel provider registry manages registration, state, and lifecycle of active tunnels [packages/web/server/index.js:18-18]().
- The Express server uses this registry to support tunnel start/stop commands, status reporting, and authorization checks.
- Tunnel sessions are integrated with authentication such that remote clients connect with tokens issued by the tunnel session manager.

Sources:  
[packages/web/server/index.js:16-41]()

---

## Update Mechanism

OpenChamber provides an update mechanism to keep the web application and CLI components up-to-date in deployed environments.

### UpdateInfo Type and Properties

Defined in the UI desktop/web libraries (`packages/ui/src/lib/desktop.ts`), it tracks properties such as:

- `available`: Whether an update is available [packages/ui/src/lib/desktop.ts:10-10]().
- `currentVersion`: Semantic version of the currently installed build [packages/ui/src/lib/desktop.ts:12-12]().
- `version`: Target version of the available update [packages/ui/src/lib/desktop.ts:11-11]().
- `packageManager` and `updateCommand`: Information to perform the update [packages/ui/src/lib/desktop.ts:19-20]().
- `installBlocked`: Reason why direct self-installation is blocked (e.g., `service-manager`, `manual-install`, `desktop-host`) [packages/ui/src/lib/desktop.ts:28-28]().

### Update API Routes and UI

- The Express server exposes REST API endpoints for checking update availability, executing update installation via package manager, and restarting the server.
- The React update components poll these endpoints to display progress and UI affordances to users.

Sources:  
[packages/ui/src/lib/desktop.ts:9-34]()

---

## Data Flow Example: Terminal Session Creation

This sequence diagram illustrates terminal session creation and streaming within the web app backend:

```mermaid
sequenceDiagram
    participant UI as "useUIStore / TerminalAPI (packages/ui)"
    participant Server as "Express Server (packages/web/server/index.js)"
    participant PTY as "TerminalRuntime (packages/web/server/lib/terminal/runtime.js)"

    UI->>Server: POST /api/terminal/create (cwd, options)
    Server->>PTY: createSession(options)
    PTY-->>Server: { sessionId, status, cols, rows }
    Server-->>UI: { sessionId, status, cols, rows }

    UI->>Server: Connect WebSocket/SSE for sessionId
    Server->>PTY: Bind event stream to PTY output
```

- The UI requests terminal creation via a REST API call, specifying current working directory and terminal options [packages/ui/src/lib/api/types.ts:182-182]().
- The Express server delegates session creation to the PTY terminal runtime [packages/web/server/index.js:45-45]().
- The PTY runtime returns the session ID and terminal metadata [packages/ui/src/lib/api/types.ts:75-82]().
- The UI then connects to WebSocket or SSE endpoints on the server using the session ID to stream terminal output and send user input [packages/ui/src/lib/api/types.ts:184-185]().

Sources:  
[packages/web/server/index.js:45-45](), [packages/ui/src/lib/api/types.ts:75-191]()

---

Sources:  
- [packages/web/server/index.js:1-117]()  
- [packages/ui/src/lib/api/types.ts:75-191]()  
- [packages/ui/src/lib/desktop.ts:9-34]()  
- [packages/ui/src/lib/persistence.ts:63-100]()  
- [packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx:1-167]()  
- [packages/web/server/lib/opencode/settings-helpers.js:1-169]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/content/docs/desktop-browser.mdx](packages/docs/content/docs/desktop-browser.mdx)
- [packages/electron/README.md](packages/electron/README.md)
- [packages/electron/browser-panel-cookies.mjs](packages/electron/browser-panel-cookies.mjs)
- [packages/electron/browser-panel-cookies.test.mjs](packages/electron/browser-panel-cookies.test.mjs)
- [packages/electron/browser-panel-preload.cjs](packages/electron/browser-panel-preload.cjs)
- [packages/electron/browser-panel-security.mjs](packages/electron/browser-panel-security.mjs)
- [packages/electron/browser-panel-security.test.mjs](packages/electron/browser-panel-security.test.mjs)
- [packages/electron/main.mjs](packages/electron/main.mjs)
- [packages/electron/ssh-manager.mjs](packages/electron/ssh-manager.mjs)
- [packages/electron/ssh-manager.test.mjs](packages/electron/ssh-manager.test.mjs)
- [packages/electron/tray-menu.mjs](packages/electron/tray-menu.mjs)
- [packages/electron/tray-menu.test.mjs](packages/electron/tray-menu.test.mjs)
- [packages/electron/tray.mjs](packages/electron/tray.mjs)
- [packages/ui/src/App.tsx](packages/ui/src/App.tsx)
- [packages/ui/src/components/browser/BrowserPane.tsx](packages/ui/src/components/browser/BrowserPane.tsx)
- [packages/ui/src/components/browser/useWebviewFocusGuard.test.tsx](packages/ui/src/components/browser/useWebviewFocusGuard.test.tsx)
- [packages/ui/src/components/browser/useWebviewFocusGuard.ts](packages/ui/src/components/browser/useWebviewFocusGuard.ts)
- [packages/ui/src/components/layout/__tests__/issue-3175-browserCaptureRevealsPanel.test.ts](packages/ui/src/components/layout/__tests__/issue-3175-browserCaptureRevealsPanel.test.ts)
- [packages/ui/src/contexts/theme-storage.test.ts](packages/ui/src/contexts/theme-storage.test.ts)
- [packages/ui/src/contexts/theme-storage.ts](packages/ui/src/contexts/theme-storage.ts)
- [packages/ui/src/hooks/useTraySync.test.tsx](packages/ui/src/hooks/useTraySync.test.tsx)
- [packages/ui/src/hooks/useTraySync.ts](packages/ui/src/hooks/useTraySync.ts)
- [packages/ui/src/lib/browser/controlClient.test.ts](packages/ui/src/lib/browser/controlClient.test.ts)
- [packages/ui/src/lib/browser/controlClient.ts](packages/ui/src/lib/browser/controlClient.ts)
- [packages/ui/src/lib/browser/pageActions.test.ts](packages/ui/src/lib/browser/pageActions.test.ts)
- [packages/ui/src/lib/browser/pageActions.ts](packages/ui/src/lib/browser/pageActions.ts)
- [packages/ui/src/lib/openchamberEvents.test.ts](packages/ui/src/lib/openchamberEvents.test.ts)
- [packages/ui/src/lib/openchamberEvents.ts](packages/ui/src/lib/openchamberEvents.ts)
- [packages/ui/src/lib/opencode/client.status.test.ts](packages/ui/src/lib/opencode/client.status.test.ts)
- [packages/ui/src/lib/opencode/session-status.ts](packages/ui/src/lib/opencode/session-status.ts)
- [packages/ui/src/lib/runtime-switch.runtime-key.test.ts](packages/ui/src/lib/runtime-switch.runtime-key.test.ts)
- [packages/ui/src/lib/runtime-switch.test.ts](packages/ui/src/lib/runtime-switch.test.ts)
- [packages/ui/src/lib/runtime-switch.ts](packages/ui/src/lib/runtime-switch.ts)
- [packages/ui/src/lib/sidebarSessionRows.ts](packages/ui/src/lib/sidebarSessionRows.ts)
- [packages/ui/src/stores/useQuotaStore.same-origin.test.ts](packages/ui/src/stores/useQuotaStore.same-origin.test.ts)
- [packages/ui/src/sync/global-blocking-requests.test.ts](packages/ui/src/sync/global-blocking-requests.test.ts)
- [packages/ui/src/sync/global-blocking-requests.ts](packages/ui/src/sync/global-blocking-requests.ts)
- [packages/ui/src/sync/host-session-status-seed.test.ts](packages/ui/src/sync/host-session-status-seed.test.ts)
- [packages/ui/src/sync/host-session-status-seed.ts](packages/ui/src/sync/host-session-status-seed.ts)
- [packages/ui/src/sync/session-blocking-requests.test.tsx](packages/ui/src/sync/session-blocking-requests.test.tsx)
- [packages/web/server/lib/browser-control/DOCUMENTATION.md](packages/web/server/lib/browser-control/DOCUMENTATION.md)

</details>



The OpenChamber desktop application (`packages/electron`) provides a native Electron-based shell that hosts the React UI and embeds the OpenChamber server locally as a sidecar within the main Node process. It supports advanced native features including SSH remote instance management via `ElectronSshManager`, macOS menu integration, system tray state synchronization, automated self-updates, Linux AppImage support with `linux-app-discovery.mjs`, frameless window controls, Mini Chat windows, and a secure browser/preview panel backed by Chromium webviews.

---

## 1. Architecture and Process Model

The desktop app adheres to Electron's multi-process architecture, dividing responsibilities between the native host and the renderer UI.

### Main Process (`main.mjs`)

- Acts as the entry point and coordinator for Electron native services.
- Imports `@openchamber/web/server/index.js` and invokes `startWebUiServer()` to run the OpenChamber web server directly within the main Node process, avoiding separate sidecar subprocess management [packages/electron/main.mjs:1-118](), [packages/electron/README.md:7-12]().
- Manages window lifecycles, single-instance locks, early window handoffs through `early-startup.mjs`, and packaged UI protocol handling [packages/electron/README.md:13-30]().
- Handles application-wide shutdown via `server-shutdown.mjs`, bounding backend server cleanup to 35 seconds before exiting [packages/electron/README.md:76-83]().

### Preload IPC Shim (`preload.mjs`)

- Runs in the isolated renderer preload context.
- Exposes secure API surfaces under `window.__OPENCHAMBER_DESKTOP__` and `window.__OPENCHAMBER_ELECTRON__`.
- Bridges web UI calls to main process native commands via IPC (`ipcRenderer.invoke` and matching `ipcMain` handlers).
- Facilitates file system access, shell execution, window management, tray interaction, and SSH tunneling safely [packages/electron/preload.mjs:29-97](), [packages/electron/README.md:15-16]().

### Renderer Process (UI Layer)

- Renders React UI components supplied by `packages/ui` (`App.tsx`).
- Communicates with backend APIs and uses `useTraySync` to stream live session, approval, and usage snapshots to the main process tray controller [packages/ui/src/App.tsx:34-36](), [packages/ui/src/hooks/useTraySync.ts:1-100]().

### Diagram: Desktop Application Architecture Bridge

```mermaid
graph TD
    subgraph "Native Host (Code Entity Space)"
        Main["main.mjs (Main Process)"]
        Server["startWebUiServer() (Embedded Server)"]
        SSH["ElectronSshManager (ssh-manager.mjs)"]
        Tray["createTrayController (tray.mjs)"]
    end

    subgraph "IPC Bridge"
        Preload["preload.mjs (IPC Shim)"]
        IPC["ipcRenderer.invoke / ipcMain"]
    end

    subgraph "Renderer UI Layer (Natural Language Space)"
        App["App.tsx (React UI)"]
        TraySync["useTraySync.ts (Tray Sync Hook)"]
        Browser["BrowserPane.tsx (Browser View)"]
    end

    Main -->|"imports and starts"| Server
    Main -->|"manages"| SSH
    Main -->|"instantiates"| Tray
    App -->|"invokes desktop commands"| IPC
    IPC -->|"bridges via"| Preload
    Preload -->|"triggers handler in"| Main
    TraySync -->|"pushes snapshot via desktop_tray_update"| IPC
```

Sources: `[packages/electron/main.mjs:1-118]()`, `[packages/electron/README.md:7-37]()`, `[packages/ui/src/App.tsx:34-36]`, `[packages/ui/src/hooks/useTraySync.ts:1-100]()`

---

## 2. Windowing, UI Integration, and Frameless Controls

### Mini Chat Window

- A specialized compact chat window with fixed dimensions (520x760 pixels) for focused prompt interactions.
- Opened programmatically on demand through desktop runtime arguments [packages/electron/main.mjs:77-87](), [packages/ui/src/App.tsx:34-36]().

### Frameless Window Controls

- On Windows and Linux, native OS title bars are disabled in favor of frameless chrome.
- HTML title bar regions support window dragging and custom minimize (`desktop_minimize_current_window`), maximize/restore (`desktop_maximize_current_window`), and close (`desktop_close_current_window`) IPC commands [packages/electron/main.mjs:29-61]().

### System Tray Integration (`tray.mjs`)

- Implemented in `packages/electron/tray.mjs` via Electron's `Tray` and `Menu` APIs [packages/electron/tray.mjs:1-25]().
- Computes dynamic tooltips, aggregate state icons (idle, busy breathing animations, or unseen counts), and title text for pending approvals (`◆`) or errors (`▲`) [packages/electron/tray.mjs:32-56]().
- Synchronizes session status, blocking permission/form approvals, and usage data streamed from the renderer via `useTraySync` [packages/ui/src/hooks/useTraySync.ts:1-96]().

### Diagram: Tray Synchronization Flow

```mermaid
graph LR
    subgraph "Renderer State (Natural Language Space)"
        GlobalSessions["useGlobalSessionsStore"]
        BlockingReq["useGlobalBlockingRequestsStore"]
    end

    subgraph "Sync Hook (Code Entity Space)"
        TraySync["useTraySync.ts"]
    end

    subgraph "Electron Native (Code Entity Space)"
        IPC["desktop_tray_update IPC"]
        TrayCtrl["createTrayController (tray.mjs)"]
    end

    GlobalSessions -->|"reads active sessions"| TraySync
    BlockingReq -->|"reads blocking approvals"| TraySync
    TraySync -->|"invokes IPC snapshot"| IPC
    IPC -->|"updates snapshot"| TrayCtrl
```

Sources: `[packages/electron/tray.mjs:1-171]()`, `[packages/ui/src/hooks/useTraySync.ts:1-160]()`

---

## 3. SSH Remote Support (`ssh-manager.mjs`)

Remote SSH management is orchestrated by `ElectronSshManager` in `packages/electron/ssh-manager.mjs`, supporting multiplexed SSH connections and automatic port forwarding.

### Key Responsibilities

- **Command Parsing and Validation**: `parseSshCommand(raw)` splits shell arguments, validates destination parameters, and enforces strict flag whitelists while rejecting dangerous multiplexing overrides [packages/electron/ssh-manager.mjs:175-221]().
- **Multiplexed Tunnels**: Establishes SSH child processes with `ControlMaster=auto`, persistent control sockets (`ControlPersist`), and local port forwarding bound to configured IP addresses [packages/electron/ssh-manager.mjs:121-125]() [packages/electron/README.md:98-102]().
- **Windows Askpass Helper**: Generates PowerShell-backed askpass scripts on Windows to securely pass authentication credentials without blocking process creation [packages/electron/ssh-manager.mjs:136-160]().
- **Status Monitoring**: Tracks spawned SSH processes, polls health states, and emits `openchamber:ssh-instance-status` IPC events to the renderer [packages/electron/ssh-manager.mjs:40-50]().

Sources: `[packages/electron/ssh-manager.mjs:1-1702]()`

---

## 4. Linux Features and App Discovery

Linux integrations rely on XDG specifications, AppImage packaging conventions, and app discovery utilities.

### Installed App Discovery (`linux-app-discovery.mjs`)

- Scans standard XDG application directories for `.desktop` entries using `linux-app-discovery.mjs`.
- Parses metadata (`Name`, `Exec`, `Icon`) and filters entries to build an app catalog for "Open In" features [packages/electron/linux-app-discovery.mjs:91-101]().
- Supplies discovered IDE and terminal paths to main process handlers [packages/electron/main.mjs:91-96]().

### "Open In" Feature

- The renderer provides `OpenInAppButton` components allowing users to open workspaces in registered external editors or terminals via `launchExternal` IPC calls [packages/ui/src/components/desktop/OpenInAppButton.tsx:10-77]().

Sources: `[packages/electron/linux-app-discovery.mjs:54-142]()`, `[packages/electron/main.mjs:91-96]()`

---

## 5. Self-Update Mechanism

The self-update pipeline coordinates with `electron-updater` and custom update check modules [packages/electron/main.mjs:72-76]().

- **Feed Resolution**: `resolveUpdaterFeed` determines the correct distribution channels (stable, beta, nightly).
- **Capability Checks**: `assertUpdaterCapability` and `readLinuxPackageType` verify environment compatibility (e.g., writable AppImage paths on Linux).
- **Graceful Shutdown**: Update installation requests trigger `server-shutdown.mjs` to cleanly terminate backend services and SSH tunnels prior to relaunching [packages/electron/README.md:76-86]().

Sources: `[packages/electron/main.mjs:72-76]`, `[packages/electron/README.md:76-86]()`

---

## 6. macOS Menu and Browser/Preview Panel Security

### macOS Native Menu Integration

- Configures native application menus adhering to macOS HIG conventions for Edit, Window, and navigation commands [packages/electron/main.mjs:2-4]() [packages/electron/README.md:5-6]().

### Browser Panel Security (`browser-panel-security.mjs`)

- Implements `shouldAllowBrowserPanelCertificateError()` and sandbox permission rules to safely load previews and local dev servers inside Chromium webviews [packages/electron/main.mjs:103-110]().
- Renders page previews within sandboxed iframes without `allow-same-origin`, ensuring complete origin isolation from the main application shell [packages/electron/README.md:93-96]().

Sources: `[packages/electron/main.mjs:103-110]()`, `[packages/electron/README.md:93-96]()`, `[packages/electron/browser-panel-security.mjs]`

---

# Page: VSCode Extension

# VSCode Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/VSCodeApp.tsx](packages/ui/src/apps/VSCodeApp.tsx)
- [packages/ui/src/components/layout/VSCodeLayout.tsx](packages/ui/src/components/layout/VSCodeLayout.tsx)
- [packages/vscode/src/ChatViewProvider.ts](packages/vscode/src/ChatViewProvider.ts)
- [packages/vscode/src/DOCUMENTATION.md](packages/vscode/src/DOCUMENTATION.md)
- [packages/vscode/src/SessionEditorPanelProvider.ts](packages/vscode/src/SessionEditorPanelProvider.ts)
- [packages/vscode/src/bridge.ts](packages/vscode/src/bridge.ts)
- [packages/vscode/src/extension.ts](packages/vscode/src/extension.ts)
- [packages/vscode/src/opencodeConfig.config-parse.test.ts](packages/vscode/src/opencodeConfig.config-parse.test.ts)
- [packages/vscode/src/opencodeConfig.entity-v2.test.ts](packages/vscode/src/opencodeConfig.entity-v2.test.ts)
- [packages/vscode/src/opencodeConfig.providers.test.ts](packages/vscode/src/opencodeConfig.providers.test.ts)
- [packages/vscode/src/opencodeConfig.skills.test.js](packages/vscode/src/opencodeConfig.skills.test.js)
- [packages/vscode/src/opencodeConfig.ts](packages/vscode/src/opencodeConfig.ts)
- [packages/vscode/src/opencodeConfigTestHome.ts](packages/vscode/src/opencodeConfigTestHome.ts)
- [packages/vscode/src/webviewHtml.ts](packages/vscode/src/webviewHtml.ts)
- [packages/vscode/webview/api/bridge.test.ts](packages/vscode/webview/api/bridge.test.ts)
- [packages/vscode/webview/api/bridge.ts](packages/vscode/webview/api/bridge.ts)
- [packages/vscode/webview/main.tsx](packages/vscode/webview/main.tsx)
- [packages/web/server/lib/opencode/atomic-write.d.ts](packages/web/server/lib/opencode/atomic-write.d.ts)
- [packages/web/server/lib/opencode/atomic-write.js](packages/web/server/lib/opencode/atomic-write.js)
- [packages/web/server/lib/opencode/config-entity-v2.test.js](packages/web/server/lib/opencode/config-entity-v2.test.js)
- [packages/web/server/lib/opencode/mcp-folder-config.test.js](packages/web/server/lib/opencode/mcp-folder-config.test.js)
- [packages/web/server/lib/opencode/mcp.js](packages/web/server/lib/opencode/mcp.js)
- [packages/web/server/lib/opencode/providers.js](packages/web/server/lib/opencode/providers.js)
- [packages/web/server/lib/opencode/providers.test.js](packages/web/server/lib/opencode/providers.test.js)
- [packages/web/server/lib/opencode/shared.js](packages/web/server/lib/opencode/shared.js)
- [packages/web/server/lib/opencode/shared.test.js](packages/web/server/lib/opencode/shared.test.js)

</details>



## Purpose and Scope

This page documents `packages/vscode`, the OpenChamber VS Code extension. It covers:

- The activation and deactivation lifecycle of the extension host (`[packages/vscode/src/extension.ts:59-160]()`).
- The `OpenCodeManager` interface and implementation managing the OpenCode backend process lifecycle (`[packages/vscode/src/extension.ts:145-157]()`).
- The webview panel providers: `ChatViewProvider` (`[packages/vscode/src/ChatViewProvider.ts:35-155]()`), `AgentManagerPanelProvider`, and `SessionEditorPanelProvider` (`[packages/vscode/src/SessionEditorPanelProvider.ts:89-157]()`).
- Registered commands and initialization sequences.
- Internationalization and localization (`vscode.l10n.t`) (`[packages/vscode/src/extension.ts:37]()`).
- Webview bridge runtimes implementing domain-specific message dispatch for `fs`, `git`, `config`, `system`, and `settings` (`[packages/vscode/src/bridge.ts:66-175]()`, `[packages/vscode/src/DOCUMENTATION.md:1-51]()`).

Sources: `[packages/vscode/src/extension.ts:1-16]()`, `[packages/vscode/src/bridge.ts:1-25]()`, `[packages/vscode/src/DOCUMENTATION.md:1-14]()`

---

## Package Structure

The extension runtime is structured across two primary environments and a shared layout wrapper:

| Path | Runtime Environment | Purpose |
| :--- | :--- | :--- |
| `packages/vscode/src/` | Extension Host (Node.js) | Extension activation, OpenCode process management, command registration, webview providers, and bridge runtime routing. |
| `packages/vscode/webview/` | Webview (Browser) | Webview bootstrap, runtime APIs (`createVSCodeAPIs`), and client-side message bridge logic. |
| `packages/ui/src/components/layout/VSCodeLayout.tsx` | Webview React App | VS Code-specific UI layout wrapper adapting shared UI components (`[packages/ui/src/components/layout/VSCodeLayout.tsx:71-120]()`). |

The extension host entry point `src/extension.ts` compiles into `dist/extension.js`. The webview bundle is compiled into `dist/webview/` and loaded via generated HTML options (`[packages/vscode/src/webviewHtml.ts:55-176]()`).

Sources: `[packages/vscode/src/extension.ts:50-160]`, `[packages/vscode/webview/main.tsx:1-58]()`, `[packages/ui/src/components/layout/VSCodeLayout.tsx:71-85]()`

---

## Component Architecture

This diagram bridges natural language functional concepts (Natural Language Space) to exact symbols, classes, and entry points in the codebase (Code Entity Space).

```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Extension Activation & Management"]
        B["Backend Process Control"]
        C["Sidebar Chat View Provider"]
        D["Multi-Session Editor Panels"]
        E["Bridge Message Dispatcher"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        F["packages/vscode/src/extension.ts:activate()"]
        G["packages/vscode/src/opencode.ts:createOpenCodeManager()"]
        H["packages/vscode/src/ChatViewProvider.ts:ChatViewProvider"]
        I["packages/vscode/src/SessionEditorPanelProvider.ts:SessionEditorPanelProvider"]
        J["packages/vscode/src/bridge.ts:handleBridgeMessage()"]
    end

    A -->|"invokes"| F
    B -->|"instantiates"| G
    C -->|"registers"| H
    D -->|"manages"| I
    H -->|"delegatesTo"| J
    I -->|"delegatesTo"| J
```
Sources: `[packages/vscode/src/extension.ts:59-160]()`, `[packages/vscode/src/ChatViewProvider.ts:35-110]()`, `[packages/vscode/src/SessionEditorPanelProvider.ts:89-130]()`, `[packages/vscode/src/bridge.ts:66-175]()`

---

## Extension Activation and Deactivation

The VS Code extension activates upon triggering configured activation events or opening the sidebar view.

### Activation Lifecycle (`activate`)

1. **Output Channel Setup:** Creates an output channel named `OpenChamber` (`[packages/vscode/src/extension.ts:61]()`).
2. **Configuration Migration:** Clears legacy auto-set API URLs (`localhost:4768x`) from workspace configuration (`[packages/vscode/src/extension.ts:138-142]()`).
3. **OpenCodeManager Initialization:** Instantiates `OpenCodeManager` (`[packages/vscode/src/extension.ts:145]()`), configures credentials (`[packages/vscode/src/extension.ts:147]()`), and sets up project start command sources (`[packages/vscode/src/extension.ts:150-157]()`).
4. **Provider Registration:** Instantiates `ChatViewProvider`, `AgentManagerPanelProvider`, and `SessionEditorPanelProvider` (`[packages/vscode/src/extension.ts:162-180]()`).
5. **Watcher Startup:** Starts the global session event watcher via `startGlobalEventWatcher()` (`[packages/vscode/src/extension.ts:7]()`).

### Deactivation

On deactivation, background processes, active Git subprocesses (`stopGitProcesses`), and managed OpenCode instances are terminated gracefully (`[packages/vscode/src/extension.ts:12](), [packages/vscode/src/DOCUMENTATION.md:45-51]()`).

Sources: `[packages/vscode/src/extension.ts:59-160]()`, `[packages/vscode/src/DOCUMENTATION.md:45-51]()`

---

## OpenCodeManager

The `OpenCodeManager` abstracts the lifecycle of the OpenCode backend process. It supports both **Managed Mode** (spawning and monitoring the local OpenCode binary) and **External Mode** (connecting to a pre-existing server). It manages authentication headers via secure random tokens, tracks connection status (`disconnected`, `connecting`, `connected`, `error`), and exposes methods for CLI upgrades and directory switching (`[packages/vscode/src/opencode.ts:20-184]()`).

Sources: `[packages/vscode/src/extension.ts:145-157]()`, `[packages/vscode/src/opencode.ts:20-184]()`

---

## Webview Panel Providers

The extension provides three primary UI panels inside VS Code:

| Provider Class | View Type / Identifier | Multiplicity | Purpose |
| :--- | :--- | :--- | :--- |
| `ChatViewProvider` | `openchamber.chatView` | Single (Sidebar) | Sidebar chat interface, SSE proxying, and active editor file context syncing (`[packages/vscode/src/ChatViewProvider.ts:35-100]()`). |
| `AgentManagerPanelProvider` | `openchamber.agentManager` | Single (Editor Tab) | Dedicated tab for configuring and managing agents. |
| `SessionEditorPanelProvider` | `openchamber.sessionEditor` | Multiple (Editor Tabs) | Multi-session editor tabs, new session drafts, and settings panel integration (`[packages/vscode/src/SessionEditorPanelProvider.ts:89-157]()`). |

Sources: `[packages/vscode/src/ChatViewProvider.ts:35-155]()`, `[packages/vscode/src/SessionEditorPanelProvider.ts:89-174]()`

---

## Webview Bridge and Domain Runtimes

Communication between webviews and the extension host is mediated by `handleBridgeMessage` in `bridge.ts`. It delegates incoming requests to specialized domain runtimes.

This diagram bridges natural language subsystem names to their precise module routing functions in code:

```mermaid
flowchart TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL1["Permission Auto-Accept Handler"]
        NL2["Standard Git & Special Git Operations"]
        NL3["Filesystem Path & Search Runtimes"]
        NL4["Configuration & Magic Prompts"]
        NL5["System & Metadata Runtime"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CE1["bridge.ts:handlePermissionAutoAcceptBridgeMessage()"]
        CE2["bridge-git-runtime.ts:handleStandardGitBridgeMessage()"]
        CE3["bridge-fs-runtime.ts:handleFsBridgeMessage()"]
        CE4["bridge-config-runtime.ts:handleConfigBridgeMessage()"]
        CE5["bridge-system-runtime.ts:handleSystemBridgeMessage()"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
```
Sources: `[packages/vscode/src/bridge.ts:66-175]()`, `[packages/vscode/src/DOCUMENTATION.md:1-51]()`

---

## Session Activity Watcher

`startGlobalEventWatcher()` in `sessionActivityWatcher.ts` subscribes to real-time session event streams from OpenCode via Server-Sent Events (SSE), broadcasting state updates across all active webview panel instances (`[packages/vscode/src/extension.ts:6-7]()`).

Sources: `[packages/vscode/src/extension.ts:6-7]()`

---

## Webview Entry Point and Runtime API

The webview front-end bootstraps in `packages/vscode/webview/main.tsx`, reading configuration from `window.__VSCODE_CONFIG__`, initializing runtime APIs (`createVSCodeAPIs()`), and mounting the shared `VSCodeLayout` component (`[packages/vscode/webview/main.tsx:1-72]`, `[packages/ui/src/components/layout/VSCodeLayout.tsx:71-85]()`).

Sources: `[packages/vscode/webview/main.tsx:1-72]()`, `[packages/ui/src/components/layout/VSCodeLayout.tsx:71-85]()`, `[packages/vscode/webview/api/bridge.ts:1-35]()`

---

## Registered Commands

The extension registers administrative and navigation commands on activation (`[packages/vscode/src/extension.ts:130-314]()`), including `openchamber.openSidebar`, `openchamber.focusChat`, `openchamber.newSession`, and `openchamber.restartApi`.

Sources: `[packages/vscode/src/extension.ts:130-314]()`

---

## Localization (l10n)

Localization utilizes VS Code's native `vscode.l10n.t` API for UI strings across extension host components and prompts (`[packages/vscode/src/extension.ts:37]()`).

Sources: `[packages/vscode/src/extension.ts:37]()`

---

# Page: Mobile Application

# Mobile Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/mobile/README.md](packages/mobile/README.md)
- [packages/mobile/android/app/src/main/java/com/openchamber/app/ImagePastePlugin.java](packages/mobile/android/app/src/main/java/com/openchamber/app/ImagePastePlugin.java)
- [packages/mobile/android/app/src/main/java/com/openchamber/app/MainActivity.java](packages/mobile/android/app/src/main/java/com/openchamber/app/MainActivity.java)
- [packages/mobile/android/app/src/main/java/com/openchamber/app/OpenChamberWebView.java](packages/mobile/android/app/src/main/java/com/openchamber/app/OpenChamberWebView.java)
- [packages/mobile/android/app/src/main/res/layout/activity_main.xml](packages/mobile/android/app/src/main/res/layout/activity_main.xml)
- [packages/ui/src/apps/IpadSidebarResizeHandle.tsx](packages/ui/src/apps/IpadSidebarResizeHandle.tsx)
- [packages/ui/src/apps/MobileApp.tsx](packages/ui/src/apps/MobileApp.tsx)
- [packages/ui/src/apps/MobileFilesSurface.tsx](packages/ui/src/apps/MobileFilesSurface.tsx)
- [packages/ui/src/apps/MobileFullscreenSurface.tsx](packages/ui/src/apps/MobileFullscreenSurface.tsx)
- [packages/ui/src/apps/MobileWorkspaceDrawer.tsx](packages/ui/src/apps/MobileWorkspaceDrawer.tsx)
- [packages/ui/src/apps/ipadSidebarResize.ts](packages/ui/src/apps/ipadSidebarResize.ts)
- [packages/ui/src/apps/useEdgeSwipe.test.tsx](packages/ui/src/apps/useEdgeSwipe.test.tsx)
- [packages/ui/src/apps/useEdgeSwipe.ts](packages/ui/src/apps/useEdgeSwipe.ts)
- [packages/ui/src/components/layout/useSidebarPeek.ts](packages/ui/src/components/layout/useSidebarPeek.ts)
- [packages/ui/src/components/layout/zoneEscape.ts](packages/ui/src/components/layout/zoneEscape.ts)
- [packages/ui/src/components/mcp/McpDropdown.test.tsx](packages/ui/src/components/mcp/McpDropdown.test.tsx)
- [packages/ui/src/components/mcp/McpDropdown.tsx](packages/ui/src/components/mcp/McpDropdown.tsx)
- [packages/ui/src/components/session/scheduledTasksRequests.test.ts](packages/ui/src/components/session/scheduledTasksRequests.test.ts)
- [packages/ui/src/components/session/scheduledTasksRequests.ts](packages/ui/src/components/session/scheduledTasksRequests.ts)
- [packages/ui/src/components/ui/MobileOverlayPanel.tsx](packages/ui/src/components/ui/MobileOverlayPanel.tsx)
- [packages/ui/src/components/views/fileStatChange.test.ts](packages/ui/src/components/views/fileStatChange.test.ts)
- [packages/ui/src/components/views/fileStatChange.ts](packages/ui/src/components/views/fileStatChange.ts)
- [packages/ui/src/hooks/useGitComparison.test.tsx](packages/ui/src/hooks/useGitComparison.test.tsx)
- [packages/ui/src/lib/contextFileOpenGuard.test.ts](packages/ui/src/lib/contextFileOpenGuard.test.ts)
- [packages/ui/src/lib/contextFileOpenGuard.ts](packages/ui/src/lib/contextFileOpenGuard.ts)
- [packages/ui/src/lib/device.ts](packages/ui/src/lib/device.ts)
- [packages/ui/src/lib/ime.escapeSurfaces.test.ts](packages/ui/src/lib/ime.escapeSurfaces.test.ts)
- [packages/ui/src/lib/mobileBackLayers.test.ts](packages/ui/src/lib/mobileBackLayers.test.ts)
- [packages/ui/src/lib/mobileBackLayers.ts](packages/ui/src/lib/mobileBackLayers.ts)
- [packages/ui/src/lib/nativeImagePaste.test.ts](packages/ui/src/lib/nativeImagePaste.test.ts)
- [packages/ui/src/lib/nativeImagePaste.ts](packages/ui/src/lib/nativeImagePaste.ts)
- [packages/ui/src/lib/tabletLayout.test.ts](packages/ui/src/lib/tabletLayout.test.ts)
- [packages/ui/src/stores/useFilesViewTabsStore.test.ts](packages/ui/src/stores/useFilesViewTabsStore.test.ts)
- [packages/ui/src/stores/useFilesViewTabsStore.ts](packages/ui/src/stores/useFilesViewTabsStore.ts)
- [packages/ui/src/stores/useFilesViewTabsStore.windows.test.ts](packages/ui/src/stores/useFilesViewTabsStore.windows.test.ts)
- [packages/ui/src/stores/useMcpStore.ts](packages/ui/src/stores/useMcpStore.ts)
- [packages/ui/src/styles/mobile.css](packages/ui/src/styles/mobile.css)

</details>



## Purpose and Scope

The OpenChamber mobile application provides native iOS and Android shells using **Capacitor**, embedding the shared React UI (`packages/ui`) and integrating native mobile features such as connection onboarding, QR code pairing, native push notification registration, deep linking, specialized native plugins, and touch-optimized mobile UI surfaces. This package (`packages/mobile`) complements the other OpenChamber deployment targets—web, desktop (Electron), and VSCode extension—as a dedicated client for iOS and Android [packages/mobile/README.md:1-3]().

---

## Architecture & Build Pipeline

### Overview

- **Native Shells:**
  - **iOS:** Swift/Objective-C native app under `packages/mobile/ios/App/App`, managing lifecycle events, Universal Links, native push registration, and web view integration [packages/mobile/README.md:1]().
  - **Android:** Java/Kotlin and Gradle project under `packages/mobile/android/app`, integrating Capacitor, Android-specific lifecycle, and custom native components like `OpenChamberWebView.java` [packages/mobile/README.md:1,19]().
- **React UI:**
  - Developed in the shared `packages/ui` React codebase (notably `MobileApp.tsx`), which compiles into web assets served inside Capacitor web views [packages/mobile/README.md:5]().
  - Mobile-specific UI adaptations and components customize the experience for small screens and touch input [packages/mobile/README.md:13]().
- **Build Pipeline & Commands:**
  - The mobile package reuses the web build, rewriting `mobile.html` to `index.html` in `packages/mobile/dist` so native iOS/Android always launch `MobileApp` instead of the hosted surface selector [packages/mobile/README.md:5]().
  - Monorepo aliases (`mobile:build`, `mobile:sync`, `mobile:sim:dev`, etc.) coordinate asset preparation and native builds.

```mermaid
graph TD
    subgraph Build_Pipeline_and_Native_Shells
      BuildPipeline["Build Pipeline"]
      IOSApp["iOS App Shell"]
      AndroidApp["Android App Shell"]
    end

    subgraph Code_Entities
      MobileRelease[".github/workflows/mobile-release.yml"]
      PrepareAssets["packages/mobile/README.md"]
      AppDelegate["packages/mobile/ios/App/App/AppDelegate.swift"]
      AndroidGradle["packages/mobile/android/app/build.gradle"]
    end

    BuildPipeline --> MobileRelease
    BuildPipeline --> PrepareAssets
    IOSApp --> AppDelegate
    AndroidApp --> AndroidGradle
```

Sources:  
`[packages/ui/src/apps/MobileApp.tsx:1-132]()`,  
`[.github/workflows/mobile-release.yml:1-32]()`,  
`[packages/mobile/ios/App/App/AppDelegate.swift:30-120]()`,  
`[packages/mobile/android/app/build.gradle:1-5]`,
`[packages/mobile/README.md:1-36]()`

---

## Connection & Onboarding

### Connection Persistence and Management

- The mobile app manages multiple OpenChamber instance connections persistently using `mobileConnections.ts` [packages/mobile/README.md:11]().
- **Connection metadata** (ID, label, URL, last used timestamp, authentication state) is stored in browser `localStorage`.
- Sensitive authentication **tokens** are stored securely on native apps using secure storage, while hosted mobile web stores tokens in `localStorage` [packages/mobile/README.md:15]().
- Each connection maintains an ordered list of **transport candidates** for accessing the instance:
  - Direct HTTP URLs (e.g., local LAN or public remote).
  - Cloudflare-based encrypted relay tunnel endpoints [packages/mobile/README.md:11]().
- On connection, probing mechanisms iterate through transport candidates in priority order to identify the fastest reachable endpoint.

### QR Pairing & Onboarding

- Onboarding new mobile devices is supported through scanning QR codes that encode pairing payloads [packages/mobile/README.md:11]().
- Runtime camera permissions are requested dynamically as needed within the app.

```mermaid
graph TD
    subgraph Mobile_Connections_and_Onboarding
      TokenStorage["Secure Token Storage"]
      MetadataStorage["Instance Metadata Storage (localStorage)"]
      TransportCandidates["Transport Candidates (URLs + Relay Tunnels)"]
      QRPairing["QR Pairing & Discovery"]
    end

    subgraph Code_Entities_Connection
      mobileConnections["mobileConnections.ts"]
      mobileQrScan["mobileQrScan.ts"]
    end

    MetadataStorage -.-> mobileConnections
    TransportCandidates -.-> mobileConnections
    QRPairing -.-> mobileQrScan
```

Sources:  
`[packages/ui/src/apps/mobileConnections.ts:1-170]()`,  
`[packages/ui/src/apps/mobileQrScan.ts:82-131]()`,  
`[packages/ui/src/apps/MobileApp.tsx:58-60]()`,
`[packages/mobile/README.md:7-15]()`

---

## Native Push Notifications & Shortcuts

### Server-Side APNs Support

- Supports two modes of APNs push delivery:
  - **Relay mode (default):** Mobile apps send notification contents via Cloudflare relay API; the relay signs and delivers APNs notifications [packages/mobile/README.md:17]().
  - **Direct mode:** The backend server signs JWTs and calls Apple’s HTTP/2 APNs endpoint directly.
  
### Client-Side Registration & Shortcuts

- The mobile apps register for APNs device tokens using Capacitor native APIs [packages/mobile/README.md:17]().
- iOS 18 and later offer a "New OpenChamber Session" action in Shortcuts and Siri (`ios/App/App/OpenChamberAppShortcuts.swift`), opening an app session draft or returning to where the user last worked [packages/mobile/README.md:17]().
- The hook `useNativePushRegistration` orchestrates token lifecycle handling, calling backend APIs to register/unregister device tokens.

Sources:  
`[packages/web/server/lib/notifications/apns-runtime.js:1-50]()`,  
`[packages/mobile/ios/App/App/AppDelegate.swift:60-100]()`,  
`[packages/ui/src/apps/MobileApp.tsx:58-58]()`,
`[packages/mobile/README.md:17]()`

---

## Mobile UI Framework, Surfaces, and Tablet Adaptations

### Mobile Surface Concept

The mobile UI structures interaction into composable surfaces layered over the main chat interface, maintaining usability on smaller touch devices [packages/mobile/README.md:13]().

- `MobileFullscreenSurface`: Fullscreen views (Settings, Instances, Archive, Scheduled Tasks, Usage) [packages/ui/src/apps/MobileApp.tsx:75]().
- `MobileOverlayPanel`: Slide-up panels with smooth keyboard-inset-aware animations, used for modals and side content (`MobileOverlayPanel.tsx`) [packages/ui/src/components/ui/MobileOverlayPanel.tsx:10-55]().
- `MobileSessionsSheet`: A bottom drawer offering session and project browsing with grouping and swipe actions (`MobileSessionsSheet.tsx`) [packages/ui/src/apps/MobileApp.tsx:74]() [packages/mobile/README.md:13]().
- `MobileWorkspaceDrawer`: Right-edge persistent drawer with tabs for Changes, Files, Terminal, Notes, and Model Control Panel (MCP) (`MobileWorkspaceDrawer.tsx`, `MobileFilesSurface.tsx`) [packages/ui/src/apps/MobileWorkspaceDrawer.tsx:93-118]() [packages/mobile/README.md:13]().
- Edge swipes are managed via `useEdgeSwipe.ts`, which detects native-feeling left and right edge gestures to open/close drawers [packages/ui/src/apps/useEdgeSwipe.ts:3-17]().

### Tablet Layout & Foldable Handling

- The tablet layout is a live size class evaluated via `useTabletLayout` and `getDeviceInfo()` in `packages/ui/src/lib/device.ts`, rather than a static device check [packages/mobile/README.md:14]() [packages/ui/src/lib/device.ts:110-114]().
- Any surface whose short side is at least 600px gets the tablet layout [packages/mobile/README.md:14](). Foldables adapt dynamically when folded or unfolded without recreating the WebView [packages/mobile/README.md:14]().

```mermaid
graph TD
    subgraph Mobile_UI_Surfaces_and_Controls
      Shell["MobileApp Shell"]
      Sessions["MobileSessionsSheet (Session Browser)"]
      Overlay["MobileOverlayPanel (Slide-up Panel)"]
      Workspace["MobileWorkspaceDrawer (Workspace Tabs Drawer)"]
      FilesSurface["MobileFilesSurface"]
      EdgeSwipe["useEdgeSwipe.ts"]
    end

    subgraph Code_Entities_UI
      MApp["MobileApp.tsx"]
      MSheet["MobileSessionsSheet.tsx"]
      MPanel["MobileOverlayPanel.tsx"]
      MDrawer["MobileWorkspaceDrawer.tsx"]
      MFiles["MobileFilesSurface.tsx"]
      Dev["device.ts"]
    end

    Shell --> MApp
    Sessions --> MSheet
    Overlay --> MPanel
    Workspace --> MDrawer
    Workspace --> MFiles
    Workspace --> EdgeSwipe
    Dev --> MApp
```

Sources:  
`[packages/ui/src/apps/MobileApp.tsx:1-1520]()`,  
`[packages/ui/src/apps/MobileSessionsSheet.tsx]()`,  
`[packages/ui/src/components/ui/MobileOverlayPanel.tsx:1-211]()`,  
`[packages/ui/src/apps/MobileWorkspaceDrawer.tsx:1-350]()`,
`[packages/ui/src/apps/MobileFilesSurface.tsx:1-428]()`,
`[packages/ui/src/apps/useEdgeSwipe.ts:1-153]()`,
`[packages/ui/src/lib/device.ts:1-161]()`,
`[packages/mobile/README.md:13-14]()`

---

## Native Platform Integrations (Terminal, Sharing, Image Paste)

- **Terminal PTY:** The Terminal workspace surface runs its PTY on the active OpenChamber server over the shared authenticated runtime transport. On touch devices, dragging scrolls the buffer while long-pressing selects terminal text [packages/mobile/README.md:16](). Android clipboard pastes utilize a custom local `ClipboardTextPlugin` because Android WebViews reject `navigator.clipboard.readText()` [packages/mobile/README.md:16]().
- **File Sharing & Downloads:** File viewer downloads and saved message images open the native share sheet via the Web Share API on iOS and a custom `FileSharePlugin` on Android [packages/mobile/README.md:18]().
- **Android Image Paste:** Custom IME handling via `OpenChamberWebView.java`, `ImagePastePlugin.java`, and `nativeImagePaste.ts` enables seamless image paste support in Gboard within Android WebViews [packages/mobile/README.md:19]().

Sources:  
`[packages/mobile/README.md:16-19]()`

---

## Styling and Adaptations (`mobile.css`)

### Overview

The `mobile.css` stylesheet applies comprehensive mobile-targeted styles to improve layout, typography, touch targets, and input behavior across mobile devices [packages/mobile/README.md:1-3]().

### Key Style Adjustments

- Overrides semantic typography tokens under `:root.mobile-pointer:not(.desktop-runtime)` to ensure readability [packages/ui/src/styles/mobile.css:4-14]().
- Enforces minimum sizes (36px height/width) for interactive elements and buttons to optimize touch accessibility [packages/ui/src/styles/mobile.css:48-57]().
- Sets `font-size: 16px !important` on text inputs and textareas to prevent iOS Safari's automatic zoom on focus [packages/ui/src/styles/mobile.css:87-94]().
- Fixes viewport height bugs on mobile browsers using `-webkit-fill-available` and dynamic `100dvh` units with appropriate fallbacks [packages/ui/src/styles/mobile.css:146-173]().

```css
/* Example excerpt from mobile.css */
:root.mobile-pointer:not(.desktop-runtime) {
  --text-markdown: 1rem;
  --text-code: 0.875rem;
  --text-ui-header: 0.9375rem;
}

button:not([role="radio"]), .btn, [role="button"] {
  min-height: 36px;
  min-width: 36px;
}

input[type="text"], textarea {
  font-size: 16px !important; /* Prevents iOS zoom */
}
```

Sources:  
`[packages/ui/src/styles/mobile.css:1-187]()`

---

## State & Data Flow

### Session and Connection State

- State management utilizes multiple Zustand stores and React contexts:
  - `useGlobalSessionsStore` acts as the authoritative session store sourced from the OpenCode backend runtime.
  - `useFilesViewTabsStore` manages file navigation tabs per root [packages/ui/src/stores/useFilesViewTabsStore.ts:1-39]().
  - `useMcpStore` tracks Model Context Protocol (MCP) server statuses per directory [packages/ui/src/stores/useMcpStore.ts:63-103]().
- Connections and authentication token management are handled by `mobileConnections.ts` [packages/mobile/README.md:11]().
- Real-time updates from the server arrive via SSE and relay tunnel bridges feeding session and UI stores.

### Data Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant MA as MobileApp.tsx
    participant MC as mobileConnections.ts
    participant MWS as MobileWorkspaceDrawer.tsx
    participant GSS as useGlobalSessionsStore.ts
    participant MCP as useMcpStore.ts
    participant FVS as useFilesViewTabsStore.ts

    MA->>MC: Authenticate and select connection
    MWS->>MCP: Ensure MCP servers fresh for directory
    MWS->>FVS: Load files and directory routes
    GSS->>MA: Sync session data and real-time events
```

Sources:  
`[packages/ui/src/apps/MobileApp.tsx:1-1520]()`,  
`[packages/ui/src/apps/MobileWorkspaceDrawer.tsx:1-350]()`,  
`[packages/ui/src/stores/useFilesViewTabsStore.ts:1-610]()`,  
`[packages/ui/src/stores/useMcpStore.ts:1-296]()`,
`[packages/mobile/README.md:7-20]()`

---

# Summary

OpenChamber’s mobile application integrates native iOS and Android Capacitor shells with the shared React UI (`packages/ui`). It offers a full-featured client experience, including native push notifications, connection onboarding with QR scanning, multi-transport connection management, touch-optimized mobile surfaces, custom native plugins (clipboard, sharing, image paste), and dynamic tablet layout handling.

---

# References

- `packages/mobile/README.md`  
- `packages/ui/src/apps/MobileApp.tsx`  
- `packages/ui/src/apps/MobileWorkspaceDrawer.tsx`  
- `packages/ui/src/apps/MobileFilesSurface.tsx`  
- `packages/ui/src/apps/useEdgeSwipe.ts`  
- `packages/ui/src/components/ui/MobileOverlayPanel.tsx`  
- `packages/ui/src/lib/device.ts`  
- `packages/ui/src/stores/useFilesViewTabsStore.ts`  
- `packages/ui/src/stores/useMcpStore.ts`  
- `packages/ui/src/styles/mobile.css`

---

# Page: Shared UI Library

# Shared UI Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/openchamber-ui-guidance/SKILL.md](.agents/skills/openchamber-ui-guidance/SKILL.md)
- [.agents/skills/openchamber-ui-guidance/references/surfaces.md](.agents/skills/openchamber-ui-guidance/references/surfaces.md)
- [packages/ui/src/components/chat/TimelineDialog.tsx](packages/ui/src/components/chat/TimelineDialog.tsx)
- [packages/ui/src/components/chat/lib/promptPreviews.test.ts](packages/ui/src/components/chat/lib/promptPreviews.test.ts)
- [packages/ui/src/components/chat/lib/promptPreviews.ts](packages/ui/src/components/chat/lib/promptPreviews.ts)
- [packages/ui/src/components/icon/sprite.ts](packages/ui/src/components/icon/sprite.ts)
- [packages/ui/src/components/layout/Header.tsx](packages/ui/src/components/layout/Header.tsx)
- [packages/ui/src/components/layout/MainLayout.tsx](packages/ui/src/components/layout/MainLayout.tsx)
- [packages/ui/src/components/layout/SessionTabsStrip.tsx](packages/ui/src/components/layout/SessionTabsStrip.tsx)
- [packages/ui/src/components/layout/Sidebar.tsx](packages/ui/src/components/layout/Sidebar.tsx)
- [packages/ui/src/components/layout/SidebarTopBar.tsx](packages/ui/src/components/layout/SidebarTopBar.tsx)
- [packages/ui/src/components/layout/TitlebarLeftControls.test.tsx](packages/ui/src/components/layout/TitlebarLeftControls.test.tsx)
- [packages/ui/src/components/layout/TitlebarLeftControls.tsx](packages/ui/src/components/layout/TitlebarLeftControls.tsx)
- [packages/ui/src/components/ui/dialog.tsx](packages/ui/src/components/ui/dialog.tsx)
- [packages/ui/src/components/views/SettingsWindow.tsx](packages/ui/src/components/views/SettingsWindow.tsx)
- [packages/ui/src/hooks/usePageColors.ts](packages/ui/src/hooks/usePageColors.ts)
- [packages/ui/src/index.css](packages/ui/src/index.css)
- [packages/ui/src/lib/theme/themes/openchamber-dark.json](packages/ui/src/lib/theme/themes/openchamber-dark.json)
- [packages/ui/src/stores/useSessionTabsStore.test.ts](packages/ui/src/stores/useSessionTabsStore.test.ts)
- [packages/ui/src/stores/useSessionTabsStore.ts](packages/ui/src/stores/useSessionTabsStore.ts)
- [packages/ui/src/styles/design-system.css](packages/ui/src/styles/design-system.css)

</details>



This page documents `packages/ui` (`@openchamber/ui`), the shared React component library core to OpenChamber. It includes the CSS design system, the icon sprite pipeline, and the organization of components, Zustand stores, hooks, and utility libraries. This package powers the UI logic and visuals across all platform packages: web, desktop, VSCode extension, and mobile.

As a PARENT page, it provides a high-level overview and points to child pages for detailed subsystem documentation.

---

## Role in the Monorepo

The `@openchamber/ui` package is a foundational workspace dependency imported by all platform packages, enabling consistent UI components and shared logic.

Its primary concerns include:
- React components providing UI building blocks and domain-specific views.
- Zustand stores managing UI state with synchronization to backend models.
- Custom hooks simplifying access to device info, theme systems, keyboard shortcuts, and runtime APIs.
- A CSS design system built on Tailwind CSS with theming and layout utilities.
- Utility libraries aiding UI functionality and interaction patterns.

The relationships between packages are:

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        UI["\"packages/ui\n(@openchamber/ui)\""]
        Web["\"packages/web\n(server.ts / Vite)\""]
        VSCode["\"packages/vscode\n(OpenCodeManager)\""]
        Electron["\"packages/electron\n(main.mjs)\""]
        Mobile["\"packages/mobile\n(MobileApp.tsx)\""]
    end

    UI -->|"workspace dependency"| Web
    UI -->|"workspace dependency"| VSCode
    UI -->|"workspace dependency"| Electron
    UI -->|"workspace dependency"| Mobile
```

Sources: [packages/ui/package.json]()

---

## CSS Design System and Theming

`packages/ui` uses Tailwind CSS as its design foundation, extended with custom layers for branding and precise style control.

Key characteristics of the design system:
- Imports Tailwind base utilities, animation helpers, and custom stylesheets including `design-system.css`, `typography.css`, and `mobile.css` [packages/ui/src/index.css:1-5]().
- Eager inclusion of KaTeX styles to prevent layout flicker on math rendering [packages/ui/src/index.css:6-12]().
- Defines a custom `dark` variant (`@custom-variant dark`) for dark mode theming [packages/ui/src/index.css:51]().
- Global rules prevent text selection on buttons and ensure appropriate cursor styles on interactive elements [packages/ui/src/index.css:105-136]().
- Styles for text selection and CodeMirror syntax highlighting integrate tightly with the theme color scheme [packages/ui/src/index.css:178-190]().

The stylesheet import flow is:

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        IndexCSS["\"packages/ui/src/index.css\""]
        DesignSys["\"packages/ui/src/styles/design-system.css\""]
        TypoCSS["\"packages/ui/src/styles/typography.css\""]
        MobileCSS["\"packages/ui/src/styles/mobile.css\""]
        KatexCSS["\"katex/dist/katex.min.css\""]
    end

    IndexCSS --> DesignSys
    IndexCSS --> TypoCSS
    IndexCSS --> MobileCSS
    IndexCSS --> KatexCSS
```

Sources: [packages/ui/src/index.css:1-13]()

---

## Icon Sprite Pipeline

OpenChamber manages icons with an automated SVG sprite pipeline:
- Raw SVG icons live outside `packages/ui` and are compiled by the build script `scripts/generate-icon-sprite.mjs`.
- This script generates `packages/ui/src/components/icon/sprite.ts`, exporting a dictionary `iconSpriteData` containing SVG path fragments keyed by icon name [packages/ui/src/components/icon/sprite.ts:1-15]().
- The React `<Icon />` component consumes this sprite data at runtime for efficient, network-light icon rendering throughout the app.

This approach provides optimized, declarative icon usage without embedding full SVGs inline or loading separate files at runtime.

Sources: [packages/ui/src/components/icon/sprite.ts:1-15]()

---

## Core UI Subsystems and Component Architecture

The shared UI package is organized into modular subsystems with clear boundaries and reusable components:
- **App Root and Layout**: Managed via `App.tsx`, `MainLayout.tsx`, `Sidebar.tsx`, `Header.tsx`, `SessionTabsStrip.tsx`, and `TitlebarLeftControls.tsx`.
- **State & Stores**: Zustand stores (`useUIStore`, `useSessionUIStore`, `useSessionTabsStore`) handle local and remote UI state synchronization [packages/ui/src/components/layout/Header.tsx:17-19](), [packages/ui/src/components/layout/SessionTabsStrip.tsx:36]().
- **Modals & Dialogs**: Reusable dialog primitives using `@base-ui/react/dialog` and wrapper components like `DialogContent`, `SettingsWindow`, and `TimelineDialog` [packages/ui/src/components/chat/TimelineDialog.tsx:3-8](), [packages/ui/src/components/ui/dialog.tsx:2](), [packages/ui/src/components/views/SettingsWindow.tsx:2]().

The major layout components and their code entity relationships are depicted below:

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        App["\"App.tsx\""]
        MainLayout["\"MainLayout.tsx\""]
        Sidebar["\"Sidebar.tsx\""]
        Header["\"Header.tsx\""]
        SessionSidebar["\"SessionSidebar.tsx\""]
        ContextPanel["\"ContextPanel.tsx\""]
        TitlebarLeftControls["\"TitlebarLeftControls.tsx\""]
        SessionTabsStrip["\"SessionTabsStrip.tsx\""]
        SettingsWindow["\"SettingsWindow.tsx\""]
        TimelineDialog["\"TimelineDialog.tsx\""]
    end

    App --> MainLayout
    MainLayout --> Sidebar
    MainLayout --> Header
    MainLayout --> TitlebarLeftControls
    Sidebar --> SessionSidebar
    Header --> SessionTabsStrip
    MainLayout --> ContextPanel
    MainLayout --> SettingsWindow
    MainLayout --> TimelineDialog
```

Sources: 
[packages/ui/src/components/layout/MainLayout.tsx:1-50](), 
[packages/ui/src/components/layout/Sidebar.tsx:1-25](), 
[packages/ui/src/components/layout/Header.tsx:1-55](), 
[packages/ui/src/components/layout/SessionTabsStrip.tsx:1-45](), 
[packages/ui/src/components/layout/TitlebarLeftControls.tsx:1-15](), 
[packages/ui/src/components/chat/TimelineDialog.tsx:1-25](), 
[packages/ui/src/components/views/SettingsWindow.tsx:1-15]()

---

## Subsystem Child Pages

For detailed documentation and code references on specific UI areas, see these child pages:

- **[Application Root and Layout](#3.1)** — Document App.tsx, RuntimeAPIs prop, context providers, MainLayout vs VSCodeLayout, Header, NavRail, SessionTabsStrip, global error boundary, design system CSS, theme system, and device detection.
- **[Chat Interface](#3.2)** — Document ChatContainer, MessageList virtualization and turn grouping, ChatInput with draft persistence and slash commands, StatusRow, ModelControls, chat scroll/timeline controllers, autocomplete components, queued message chips, auto-review banner, DraftPresetChips, TimelineDialog, and the Work Status Panel.
- **[Session Management](#3.3)** — Document the session sidebar and its subcomponents, session folders with drag-and-drop, session pinning, SessionDialogs, DirectoryExplorerDialog, sessionEvents bus, Project Knowledge panel, scheduled task dialogs, and session retention settings.
- **[Git and Diff Views](#3.4)** — Document GitView commit/branch/history tabs, CommitSection and AI highlights, PullRequestSection and PullRequestView, gitApi abstraction, server-side git service, useGitStore polling and diff caching, DiffView, PierreDiffViewer, DiffWorkerProvider, IntegrateCommitsSection, stash/conflict dialogs, nested repo resolution, and the Walkthrough View.
- **[File Browser](#3.5)** — Document FilesView, SidebarFilesTree, content caching and file polling, CodeMirrorEditor, PlanView, DiagramView, useFilesViewTabsStore, server fs routes, inline comments, file open size guards, and drag-to-upload.
- **[Terminal](#3.6)** — Document TerminalViewport with Ghostty integration, TerminalController, touch scroll, TerminalView session lifecycle and tabs, terminalApi, useTerminalStore, the server-side terminal runtime, project actions, and the BottomTerminalDock.
- **[Context Panel, Surface Rail, and Settings](#3.7)** — Document ContextPanel.tsx, ContextPanelRail, ContextSurfaceDescriptor registry and hosted surfaces, drag-to-reorder rail, surface availability modes, embedded chat; plus SettingsView, settings metadata and search, OpenChamberPage, visual/defaults/notification/tunnel settings, Agents, Commands, Skills, MCP, Providers, Behavior, Plugins, Snippets, Remote Instances, Integrations, OpenChamber Tools, custom themes, magic prompts, and usage/quota pages.
- **[Internationalization and Localization](#3.8)** — Document the i18n subsystem: the en.ts baseline dictionary and I18nKey type contract, modular sub-dictionaries (en.settings.ts, linear-issue-picker.i18n, linear-panel.i18n), the ten-plus supported locales including tr, nl, he and ar, the i18n runtime and store, VSCode l10n files, and the localized MDX docs. Cover conventions for adding keys and new locales.

Sources: 
[packages/ui/src/components/layout/MainLayout.tsx:1-120](), 
[packages/ui/src/components/layout/Header.tsx:1-100](), 
[packages/ui/src/components/layout/SessionTabsStrip.tsx:1-50]()

---

# Page: Application Root and Layout

# Application Root and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/openchamber-ui-guidance/SKILL.md](.agents/skills/openchamber-ui-guidance/SKILL.md)
- [.agents/skills/openchamber-ui-guidance/references/surfaces.md](.agents/skills/openchamber-ui-guidance/references/surfaces.md)
- [packages/electron/preload.mjs](packages/electron/preload.mjs)
- [packages/mobile/README.md](packages/mobile/README.md)
- [packages/mobile/android/app/src/main/java/com/openchamber/app/ImagePastePlugin.java](packages/mobile/android/app/src/main/java/com/openchamber/app/ImagePastePlugin.java)
- [packages/mobile/android/app/src/main/java/com/openchamber/app/MainActivity.java](packages/mobile/android/app/src/main/java/com/openchamber/app/MainActivity.java)
- [packages/mobile/android/app/src/main/java/com/openchamber/app/OpenChamberWebView.java](packages/mobile/android/app/src/main/java/com/openchamber/app/OpenChamberWebView.java)
- [packages/mobile/android/app/src/main/res/layout/activity_main.xml](packages/mobile/android/app/src/main/res/layout/activity_main.xml)
- [packages/ui/src/components/chat/TimelineDialog.tsx](packages/ui/src/components/chat/TimelineDialog.tsx)
- [packages/ui/src/components/chat/lib/promptPreviews.test.ts](packages/ui/src/components/chat/lib/promptPreviews.test.ts)
- [packages/ui/src/components/chat/lib/promptPreviews.ts](packages/ui/src/components/chat/lib/promptPreviews.ts)
- [packages/ui/src/components/layout/Header.tsx](packages/ui/src/components/layout/Header.tsx)
- [packages/ui/src/components/layout/MainLayout.tsx](packages/ui/src/components/layout/MainLayout.tsx)
- [packages/ui/src/components/layout/SessionTabsStrip.tsx](packages/ui/src/components/layout/SessionTabsStrip.tsx)
- [packages/ui/src/components/layout/Sidebar.tsx](packages/ui/src/components/layout/Sidebar.tsx)
- [packages/ui/src/components/layout/SidebarTopBar.tsx](packages/ui/src/components/layout/SidebarTopBar.tsx)
- [packages/ui/src/components/layout/TitlebarLeftControls.test.tsx](packages/ui/src/components/layout/TitlebarLeftControls.test.tsx)
- [packages/ui/src/components/layout/TitlebarLeftControls.tsx](packages/ui/src/components/layout/TitlebarLeftControls.tsx)
- [packages/ui/src/components/session/scheduledTasksRequests.test.ts](packages/ui/src/components/session/scheduledTasksRequests.test.ts)
- [packages/ui/src/components/session/scheduledTasksRequests.ts](packages/ui/src/components/session/scheduledTasksRequests.ts)
- [packages/ui/src/components/ui/dialog.tsx](packages/ui/src/components/ui/dialog.tsx)
- [packages/ui/src/components/views/SettingsWindow.tsx](packages/ui/src/components/views/SettingsWindow.tsx)
- [packages/ui/src/contexts/ThemeSystemContext.tsx](packages/ui/src/contexts/ThemeSystemContext.tsx)
- [packages/ui/src/hooks/useGitComparison.test.tsx](packages/ui/src/hooks/useGitComparison.test.tsx)
- [packages/ui/src/hooks/usePageColors.ts](packages/ui/src/hooks/usePageColors.ts)
- [packages/ui/src/index.css](packages/ui/src/index.css)
- [packages/ui/src/lib/device.ts](packages/ui/src/lib/device.ts)
- [packages/ui/src/lib/nativeImagePaste.test.ts](packages/ui/src/lib/nativeImagePaste.test.ts)
- [packages/ui/src/lib/nativeImagePaste.ts](packages/ui/src/lib/nativeImagePaste.ts)
- [packages/ui/src/lib/openInApps.ts](packages/ui/src/lib/openInApps.ts)
- [packages/ui/src/lib/runtime-auth.test.ts](packages/ui/src/lib/runtime-auth.test.ts)
- [packages/ui/src/lib/runtime-auth.ts](packages/ui/src/lib/runtime-auth.ts)
- [packages/ui/src/lib/tabletLayout.test.ts](packages/ui/src/lib/tabletLayout.test.ts)
- [packages/ui/src/lib/theme/themes/openchamber-dark.json](packages/ui/src/lib/theme/themes/openchamber-dark.json)
- [packages/ui/src/stores/useOpenInAppsStore.ts](packages/ui/src/stores/useOpenInAppsStore.ts)
- [packages/ui/src/stores/useSessionTabsStore.test.ts](packages/ui/src/stores/useSessionTabsStore.test.ts)
- [packages/ui/src/stores/useSessionTabsStore.ts](packages/ui/src/stores/useSessionTabsStore.ts)
- [packages/ui/src/styles/design-system.css](packages/ui/src/styles/design-system.css)
- [packages/ui/src/types/desktop.d.ts](packages/ui/src/types/desktop.d.ts)
- [packages/web/src/main.tsx](packages/web/src/main.tsx)
- [packages/web/src/runtimeConfig.test.ts](packages/web/src/runtimeConfig.test.ts)
- [packages/web/src/runtimeConfig.ts](packages/web/src/runtimeConfig.ts)
- [packages/web/vite.config.ts](packages/web/vite.config.ts)
- [vite.config.ts](vite.config.ts)

</details>



This page covers the entry point of the shared UI library (`packages/ui`), the `RuntimeAPIs` prop contract, the context provider stack, layout selection logic, and structural shell components such as `MainLayout`, `Header`, `Sidebar`, `TitlebarLeftControls`, and `SessionTabsStrip`. It also documents the global error boundary, the design system CSS, the theme system, and device detection mechanisms.

---

## 1. App.tsx and Runtime Integration

The root React component for all platform deployments of OpenChamber (Web, Electron desktop, VS Code extension, and mobile Capacitor shells) is instantiated via `App`. Each platform passes an implementation of the `RuntimeAPIs` interface as a prop.

### AppProps and RuntimeAPIs Contract

```typescript
type AppProps = {
  apis: RuntimeAPIs;
};
```

The `RuntimeAPIs` interface (`[packages/ui/src/lib/api/types]()`) abstracts platform-specific operations accessible to the shared React codebase, including filesystem access, Git integration, terminal control, and window management.

Within `App`, this `apis` prop is supplied to the `RuntimeAPIProvider` React context provider and registered globally through `runtimeAPIRegistry.ts`. This allows any component or hook within the subtree to access runtime capabilities without importing host-specific modules directly.

Sources:
`[packages/ui/src/App.tsx:1-134]`, `[packages/ui/src/contexts/runtimeAPIRegistry.ts]`, `[packages/ui/src/contexts/RuntimeAPIProvider.tsx]`

---

## 2. Context Providers Hierarchy

The `App` subtree is wrapped in a strictly ordered set of React context providers.

### Root Provider Architecture

```mermaid
graph TD
    App["App (packages/ui/src/App.tsx)"] --> ErrorBoundary["ErrorBoundary (Global UI Shield)"]
    ErrorBoundary --> RuntimeAPIProvider["RuntimeAPIProvider (apis)"]
    RuntimeAPIProvider --> TooltipProvider["TooltipProvider (Radix Tooltips)"]
    TooltipProvider --> SyncProvider["SyncProvider (Realtime State Bridge)"]
    SyncProvider --> FireworksProvider["FireworksProvider (Celebration Effects)"]
    FireworksProvider --> Toaster["Toaster (Sonner Notifications)"]
    Toaster --> LayoutChoice["MainLayout / VSCodeLayout / Embedded ChatView"]
```

| Provider Component         | Source File / Module                                 | Purpose                                                                                   |
| --------------------------|----------------------------------------------------|-------------------------------------------------------------------------------------------|
| `ErrorBoundary`           | `[packages/ui/src/components/ui/ErrorBoundary.tsx]` | A global UI error boundary that catches rendering exceptions preventing entire app crash.|
| `RuntimeAPIProvider`      | `[packages/ui/src/contexts/RuntimeAPIProvider.tsx]` | Provides the platform `RuntimeAPIs` object via React context hook `useRuntimeAPIs()`.    |
| `TooltipProvider`         | `[packages/ui/src/components/ui/tooltip.tsx]`         | Supplies Radix UI tooltips for UI elements.                                              |
| `SyncProvider`            | `[packages/ui/src/sync/sync-context.tsx]`              | Manages live event streams and synchronization of session and app state.                  |
| `FireworksProvider`       | `[packages/ui/src/contexts/FireworksContext.tsx]`      | Controls celebration and task completion visual effects.                                 |
| `Toaster`                 | `[packages/ui/src/components/ui/sonner.tsx]`           | Renders global toast notifications using the Sonner library.                             |

Sources:
`[packages/ui/src/App.tsx:1-58]`, `[packages/ui/src/contexts/RuntimeAPIProvider.tsx]`, `[packages/ui/src/sync/sync-context.tsx]`

---

## 3. Layout Selection and Routing Architecture

The layout to render is chosen dynamically based on environmental cues, runtime platform, and URL query parameters.

### Layout Dispatch Flow

```mermaid
flowchart TD
    Start["App.tsx Mount"] --> CheckEmbed{"isEmbeddedSessionChat()\n(URL ?ocPanel=session-chat)"}
    CheckEmbed -- Yes --> RenderEmbed["Render Embedded ChatView"]
    CheckEmbed -- No --> CheckVSCode{"isVSCodeRuntime()?"}
    CheckVSCode -- Yes --> RenderVSCode["Render VSCodeLayout"]
    CheckVSCode -- No --> RenderMain["Render MainLayout (Desktop/Web)"]
```

- **Embedded Chat Mode**: Triggered by a session ID and query parameter `?ocPanel=session-chat`. Renders a minimal embedded `ChatView`.
- **VS Code Extension Mode**: Detected by `isVSCodeRuntime()`. Renders `VSCodeLayout` optimized for VS Code sidebars or editor views (`[packages/ui/src/components/layout/VSCodeLayout.tsx:1-138]()`).
- **Desktop/Web Main Mode**: Default fallback rendering the full `MainLayout` workspace (`[packages/ui/src/components/layout/MainLayout.tsx:103-123]()`).

Sources:
`[packages/ui/src/App.tsx:129-162]`, `[packages/ui/src/lib/desktop.ts]`, `[packages/ui/src/components/layout/MainLayout.tsx:103-123]`

---

## 4. Structural Shell: MainLayout, Header, Sidebar, TitlebarLeftControls, and SessionTabsStrip

The `MainLayout` component (`[packages/ui/src/components/layout/MainLayout.tsx:103-123]()`) forms the core workspace UI for desktop and web deployments.

### Structural Component Architecture

```mermaid
graph LR
    Sidebar["Sidebar (packages/ui/src/components/layout/Sidebar.tsx)"] -.-> SessionSidebar["SessionSidebar (session list)"]

    MainLayout["MainLayout"] --> Titlebar["TitlebarLeftControls"]
    MainLayout --> Sidebar
    MainLayout --> CenterPane["Center Pane"]
    CenterPane --> Header["Header (packages/ui/src/components/layout/Header.tsx)"]
    Header --> SessionTabsStrip["SessionTabsStrip (packages/ui/src/components/layout/SessionTabsStrip.tsx)"]
    CenterPane --> ContentArea["Active Surface (Chat, Files, Git, Terminal)"]
```

### Sidebar and Width Clamping

The `Sidebar` component (`[packages/ui/src/components/layout/Sidebar.tsx:27-160]()`) manages:
- Pointer drag resizing constrained between `SIDEBAR_MIN_WIDTH` (264px) and `SIDEBAR_MAX_WIDTH` (500px).
- Dynamic publishing of `--oc-left-sidebar-width` to root and titlebar overlays.
- Content visibility skipping when closed to optimize rendering performance.

### Header and Titlebar Controls

- `TitlebarLeftControls` (`[packages/ui/src/components/layout/TitlebarLeftControls.tsx:32-106]()`): Floats above the sidebar and header, incorporating window controls for frameless windows, app menu triggers, and the collapsible sidebar toggle button.
- `Header` (`[packages/ui/src/components/layout/Header.tsx:95-135]()`): Hosts global service indicators, project context badges, and the session tabs strip.

### SessionTabsStrip

`SessionTabsStrip` (`[packages/ui/src/components/layout/SessionTabsStrip.tsx:1-166]()`) provides:
- Sortable session tabs via `@dnd-kit/core` and `@dnd-kit/sortable`.
- Mouse wheel horizontal scrolling mapping (`scrollTabsWithWheel`).
- Unread status indicators and AI renaming pending states per tab.

Sources:
`[packages/ui/src/components/layout/MainLayout.tsx:103-123]`, `[packages/ui/src/components/layout/Sidebar.tsx:27-160]`, `[packages/ui/src/components/layout/Header.tsx:95-135]`, `[packages/ui/src/components/layout/TitlebarLeftControls.tsx:32-106]`, `[packages/ui/src/components/layout/SessionTabsStrip.tsx:1-166]`

---

## 5. Global Error Boundary and Resilience

OpenChamber wraps critical UI boundaries in `ErrorBoundary` components (`[packages/ui/src/components/ui/ErrorBoundary.tsx]()`). The root `ErrorBoundary` in `App` catches unrecoverable startup and global runtime crashes, while inner boundaries in `MainLayout` and `Sidebar` isolate panel-specific rendering faults.

Sources:
`[packages/ui/src/App.tsx:14]`, `[packages/ui/src/components/layout/MainLayout.tsx:18]`, `[packages/ui/src/components/layout/Sidebar.tsx:3]`

---

## 6. Design System CSS, Theme System, and Device Detection

### Design System and CSS Architecture

The core stylesheet `[packages/ui/src/index.css:1-150]()` combines Tailwind CSS directives with custom CSS variables defined in `[packages/ui/src/styles/design-system.css:1-125]()`. Key features include:
- OKLCH color space declarations for light and dark themes.
- Root layout height locks (`height: 100%; overflow: hidden; overscroll-behavior: none;`).
- Custom utility classes such as `--oc-scrollbar-thumb`, `oc-actions-mask`, and pixel-grid snapped line heights for streaming content.

### Theme System

Managed by `ThemeSystemProvider` (`[packages/ui/src/contexts/ThemeSystemContext.tsx:115-182]()`):
- Supports light, dark, and system theme modes.
- Manages custom theme lists and HMR theme updates via `openchamber:theme-hmr` events.
- Adds the `oc-theme-switching` class to `document.documentElement` to suppress CSS transitions and prevent flicker during theme switches.

### Device Detection

Implemented in `[packages/ui/src/lib/device.ts:92-161]`:
- `getDeviceInfo()` inspects viewport width, touch capabilities (`pointer: coarse`, `hover: none`), and user agent heuristics to classify devices into `desktop`, `tablet`, or `mobile`.
- Overrides device classification for Electron and VS Code runtimes (`isDesktopShell() || isVSCodeRuntime()`) to enforce desktop behavior.
- Injects root CSS classes (`device-mobile`, `device-tablet`, `device-desktop`, `desktop-runtime`) on `document.documentElement`.

Sources:
`[packages/ui/src/index.css:1-150]`, `[packages/ui/src/styles/design-system.css:1-125]`, `[packages/ui/src/contexts/ThemeSystemContext.tsx:115-182]`, `[packages/ui/src/lib/device.ts:92-161]`

---

# Summary Diagrams

### Natural Language to Code Entities: Application Shell Hierarchy

```mermaid
flowchart TD
    AppCode["App (packages/ui/src/App.tsx)"] --> MainLayoutCode["MainLayout (packages/ui/src/components/layout/MainLayout.tsx)"]
    MainLayoutCode --> SidebarCode["Sidebar (packages/ui/src/components/layout/Sidebar.tsx)"]
    MainLayoutCode --> TitlebarCode["TitlebarLeftControls (packages/ui/src/components/layout/TitlebarLeftControls.tsx)"]
    MainLayoutCode --> HeaderCode["Header (packages/ui/src/components/layout/Header.tsx)"]
    HeaderCode --> SessionTabsStripCode["SessionTabsStrip (packages/ui/src/components/layout/SessionTabsStrip.tsx)"]
    MainLayoutCode --> ThemeContext["ThemeSystemProvider (packages/ui/src/contexts/ThemeSystemContext.tsx)"]
```

### Natural Language to Code Entities: Runtime & Device Subsystem

```mermaid
flowchart TD
    DeviceDetect["Device Detection Module"] -->|uses| DeviceGetInfo["getDeviceInfo (packages/ui/src/lib/device.ts)"]
    ThemeEngine["Theme System"] -->|uses| ThemeProvider["ThemeSystemProvider (packages/ui/src/contexts/ThemeSystemContext.tsx)"]
    ThemeEngine -->|generates| CSSGen["CSSVariableGenerator"]
    RuntimeBridge["Runtime Integration"] -->|uses| RuntimeProvider["RuntimeAPIProvider (packages/ui/src/contexts/RuntimeAPIProvider.tsx)"]
```

---

### Sources Summary

- `[packages/ui/src/App.tsx:1-134]`
- `[packages/ui/src/contexts/runtimeAPIRegistry.ts]`
- `[packages/ui/src/contexts/RuntimeAPIProvider.tsx]`
- `[packages/ui/src/components/layout/MainLayout.tsx:103-123]`
- `[packages/ui/src/components/layout/Sidebar.tsx:27-160]`
- `[packages/ui/src/components/layout/Header.tsx:95-135]`
- `[packages/ui/src/components/layout/TitlebarLeftControls.tsx:32-106]`
- `[packages/ui/src/components/layout/SessionTabsStrip.tsx:1-166]`
- `[packages/ui/src/index.css:1-150]`
- `[packages/ui/src/styles/design-system.css:1-125]`
- `[packages/ui/src/contexts/ThemeSystemContext.tsx:115-182]`
- `[packages/ui/src/lib/device.ts:92-161]`
- `[packages/ui/src/lib/desktop.ts]`

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.create-pr-proof/salvage-after.png](.create-pr-proof/salvage-after.png)
- [.create-pr-proof/salvage-before.png](.create-pr-proof/salvage-before.png)
- [.create-pr-proof/salvage-desktop.png](.create-pr-proof/salvage-desktop.png)
- [.create-pr-proof/salvage-expanded.png](.create-pr-proof/salvage-expanded.png)
- [.create-pr-proof/salvage-keyboard.png](.create-pr-proof/salvage-keyboard.png)
- [packages/ui/src/components/chat/ChatContainer.tsx](packages/ui/src/components/chat/ChatContainer.tsx)
- [packages/ui/src/components/chat/ChatInput.tsx](packages/ui/src/components/chat/ChatInput.tsx)
- [packages/ui/src/components/chat/ChatMessage.tsx](packages/ui/src/components/chat/ChatMessage.tsx)
- [packages/ui/src/components/chat/CommandAutocomplete.tsx](packages/ui/src/components/chat/CommandAutocomplete.tsx)
- [packages/ui/src/components/chat/FileMentionAutocomplete.tsx](packages/ui/src/components/chat/FileMentionAutocomplete.tsx)
- [packages/ui/src/components/chat/MessageList.tsx](packages/ui/src/components/chat/MessageList.tsx)
- [packages/ui/src/components/chat/SkillAutocomplete.tsx](packages/ui/src/components/chat/SkillAutocomplete.tsx)
- [packages/ui/src/components/chat/SnippetAutocomplete.tsx](packages/ui/src/components/chat/SnippetAutocomplete.tsx)
- [packages/ui/src/components/chat/StatusRow.tsx](packages/ui/src/components/chat/StatusRow.tsx)
- [packages/ui/src/components/chat/components/PromptNavigatorRail.tsx](packages/ui/src/components/chat/components/PromptNavigatorRail.tsx)
- [packages/ui/src/components/chat/components/ScrollToBottomButton.tsx](packages/ui/src/components/chat/components/ScrollToBottomButton.tsx)
- [packages/ui/src/components/chat/composer/DOCUMENTATION.md](packages/ui/src/components/chat/composer/DOCUMENTATION.md)
- [packages/ui/src/components/chat/composer/editor/ComposerEditor.tsx](packages/ui/src/components/chat/composer/editor/ComposerEditor.tsx)
- [packages/ui/src/components/chat/composer/editor/__tests__/composerHeightLimit.test.ts](packages/ui/src/components/chat/composer/editor/__tests__/composerHeightLimit.test.ts)
- [packages/ui/src/components/chat/composer/editor/__tests__/documentEdits.test.ts](packages/ui/src/components/chat/composer/editor/__tests__/documentEdits.test.ts)
- [packages/ui/src/components/chat/composer/editor/__tests__/theme.test.ts](packages/ui/src/components/chat/composer/editor/__tests__/theme.test.ts)
- [packages/ui/src/components/chat/composer/editor/__tests__/writebackCompositionGuard.test.ts](packages/ui/src/components/chat/composer/editor/__tests__/writebackCompositionGuard.test.ts)
- [packages/ui/src/components/chat/composer/editor/documentEdits.ts](packages/ui/src/components/chat/composer/editor/documentEdits.ts)
- [packages/ui/src/components/chat/composer/editor/heightLimit.ts](packages/ui/src/components/chat/composer/editor/heightLimit.ts)
- [packages/ui/src/components/chat/composer/editor/theme.ts](packages/ui/src/components/chat/composer/editor/theme.ts)
- [packages/ui/src/components/chat/composer/editor/useComposerHeightLimit.ts](packages/ui/src/components/chat/composer/editor/useComposerHeightLimit.ts)
- [packages/ui/src/components/chat/composer/ui/AutocompleteRowTooltip.tsx](packages/ui/src/components/chat/composer/ui/AutocompleteRowTooltip.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerFloatingPanel.tsx](packages/ui/src/components/chat/composer/ui/ComposerFloatingPanel.tsx)
- [packages/ui/src/components/chat/composer/ui/LinkedReferenceRow.tsx](packages/ui/src/components/chat/composer/ui/LinkedReferenceRow.tsx)
- [packages/ui/src/components/chat/composerCodeHighlight.ts](packages/ui/src/components/chat/composerCodeHighlight.ts)
- [packages/ui/src/components/chat/composerHighlight.ts](packages/ui/src/components/chat/composerHighlight.ts)
- [packages/ui/src/components/chat/hooks/useChatTimelineController.ts](packages/ui/src/components/chat/hooks/useChatTimelineController.ts)
- [packages/ui/src/components/chat/hooks/useTurnRecords.ts](packages/ui/src/components/chat/hooks/useTurnRecords.ts)
- [packages/ui/src/components/chat/lib/attachSyntheticContext.test.ts](packages/ui/src/components/chat/lib/attachSyntheticContext.test.ts)
- [packages/ui/src/components/chat/lib/attachSyntheticContext.ts](packages/ui/src/components/chat/lib/attachSyntheticContext.ts)
- [packages/ui/src/components/chat/lib/messagePreview.test.ts](packages/ui/src/components/chat/lib/messagePreview.test.ts)
- [packages/ui/src/components/chat/lib/messagePreview.ts](packages/ui/src/components/chat/lib/messagePreview.ts)
- [packages/ui/src/components/chat/lib/scroll/scrollSpy.test.ts](packages/ui/src/components/chat/lib/scroll/scrollSpy.test.ts)
- [packages/ui/src/components/chat/lib/scroll/scrollSpy.ts](packages/ui/src/components/chat/lib/scroll/scrollSpy.ts)
- [packages/ui/src/components/chat/lib/scroll/timelineScrollAnchoring.test.ts](packages/ui/src/components/chat/lib/scroll/timelineScrollAnchoring.test.ts)
- [packages/ui/src/components/chat/lib/scroll/timelineScrollAnchoring.ts](packages/ui/src/components/chat/lib/scroll/timelineScrollAnchoring.ts)
- [packages/ui/src/components/chat/lib/timelineRoles.ts](packages/ui/src/components/chat/lib/timelineRoles.ts)
- [packages/ui/src/components/chat/lib/turns/liveActivity.test.ts](packages/ui/src/components/chat/lib/turns/liveActivity.test.ts)
- [packages/ui/src/components/chat/lib/turns/liveActivity.ts](packages/ui/src/components/chat/lib/turns/liveActivity.ts)
- [packages/ui/src/components/chat/lib/turns/projectTurnActivity.ts](packages/ui/src/components/chat/lib/turns/projectTurnActivity.ts)
- [packages/ui/src/components/chat/lib/turns/projectTurnRecords.test.ts](packages/ui/src/components/chat/lib/turns/projectTurnRecords.test.ts)
- [packages/ui/src/components/chat/lib/turns/projectTurnRecords.ts](packages/ui/src/components/chat/lib/turns/projectTurnRecords.ts)
- [packages/ui/src/components/chat/lib/turns/projectTurnSummary.ts](packages/ui/src/components/chat/lib/turns/projectTurnSummary.ts)
- [packages/ui/src/components/chat/lib/turns/streamingTailEntry.test.ts](packages/ui/src/components/chat/lib/turns/streamingTailEntry.test.ts)
- [packages/ui/src/components/chat/lib/turns/streamingTailEntry.ts](packages/ui/src/components/chat/lib/turns/streamingTailEntry.ts)
- [packages/ui/src/components/chat/lib/turns/timelineEntries.test.ts](packages/ui/src/components/chat/lib/turns/timelineEntries.test.ts)
- [packages/ui/src/components/chat/lib/turns/timelineEntries.ts](packages/ui/src/components/chat/lib/turns/timelineEntries.ts)
- [packages/ui/src/components/chat/lib/turns/turnProjectionCache.test.ts](packages/ui/src/components/chat/lib/turns/turnProjectionCache.test.ts)
- [packages/ui/src/components/chat/lib/turns/turnProjectionCache.ts](packages/ui/src/components/chat/lib/turns/turnProjectionCache.ts)
- [packages/ui/src/components/chat/lib/turns/windowTurns.test.ts](packages/ui/src/components/chat/lib/turns/windowTurns.test.ts)
- [packages/ui/src/components/chat/lib/turns/windowTurns.ts](packages/ui/src/components/chat/lib/turns/windowTurns.ts)
- [packages/ui/src/components/chat/message/MessageBody.tsx](packages/ui/src/components/chat/message/MessageBody.tsx)
- [packages/ui/src/components/chat/message/TimelineNotice.tsx](packages/ui/src/components/chat/message/TimelineNotice.tsx)
- [packages/ui/src/components/chat/message/parts/AssistantTextPart.tsx](packages/ui/src/components/chat/message/parts/AssistantTextPart.tsx)
- [packages/ui/src/components/chat/message/parts/ProgressiveGroup.tsx](packages/ui/src/components/chat/message/parts/ProgressiveGroup.tsx)
- [packages/ui/src/components/chat/message/parts/ReasoningPart.test.tsx](packages/ui/src/components/chat/message/parts/ReasoningPart.test.tsx)
- [packages/ui/src/components/chat/message/parts/ReasoningPart.tsx](packages/ui/src/components/chat/message/parts/ReasoningPart.tsx)
- [packages/ui/src/components/chat/message/parts/ToolPart.tsx](packages/ui/src/components/chat/message/parts/ToolPart.tsx)
- [packages/ui/src/components/chat/message/parts/WorkingPlaceholder.tsx](packages/ui/src/components/chat/message/parts/WorkingPlaceholder.tsx)
- [packages/ui/src/components/chat/useMobileAutocompleteMaxHeight.ts](packages/ui/src/components/chat/useMobileAutocompleteMaxHeight.ts)
- [packages/ui/src/components/chat/work-status/DOCUMENTATION.md](packages/ui/src/components/chat/work-status/DOCUMENTATION.md)
- [packages/ui/src/components/chat/work-status/WorkStatusContextSection.test.tsx](packages/ui/src/components/chat/work-status/WorkStatusContextSection.test.tsx)
- [packages/ui/src/components/chat/work-status/WorkStatusContextSection.tsx](packages/ui/src/components/chat/work-status/WorkStatusContextSection.tsx)
- [packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx](packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx)
- [packages/ui/src/components/chat/work-status/WorkStatusPrimaryGroup.tsx](packages/ui/src/components/chat/work-status/WorkStatusPrimaryGroup.tsx)
- [packages/ui/src/components/chat/work-status/WorkStatusSectionsDialog.tsx](packages/ui/src/components/chat/work-status/WorkStatusSectionsDialog.tsx)
- [packages/ui/src/components/chat/work-status/WorkStatusSubagentsSection.test.tsx](packages/ui/src/components/chat/work-status/WorkStatusSubagentsSection.test.tsx)
- [packages/ui/src/components/chat/work-status/WorkStatusSubagentsSection.tsx](packages/ui/src/components/chat/work-status/WorkStatusSubagentsSection.tsx)
- [packages/ui/src/components/chat/work-status/sections.test.ts](packages/ui/src/components/chat/work-status/sections.test.ts)
- [packages/ui/src/components/chat/work-status/sections.ts](packages/ui/src/components/chat/work-status/sections.ts)
- [packages/ui/src/components/desktop/OpenInAppButton.test.tsx](packages/ui/src/components/desktop/OpenInAppButton.test.tsx)
- [packages/ui/src/components/layout/ProjectActionsButton.test.tsx](packages/ui/src/components/layout/ProjectActionsButton.test.tsx)
- [packages/ui/src/components/layout/contextPanelSessionTitles.test.ts](packages/ui/src/components/layout/contextPanelSessionTitles.test.ts)
- [packages/ui/src/components/layout/contextPanelSessionTitles.ts](packages/ui/src/components/layout/contextPanelSessionTitles.ts)
- [packages/ui/src/components/layout/useProjectActionsRunner.ts](packages/ui/src/components/layout/useProjectActionsRunner.ts)
- [packages/ui/src/hooks/useAssistantStatus.test.ts](packages/ui/src/hooks/useAssistantStatus.test.ts)
- [packages/ui/src/hooks/useAssistantStatus.ts](packages/ui/src/hooks/useAssistantStatus.ts)
- [packages/ui/src/hooks/useChatTimelineScroll.ts](packages/ui/src/hooks/useChatTimelineScroll.ts)
- [packages/ui/src/hooks/useEffectiveDirectory.ts](packages/ui/src/hooks/useEffectiveDirectory.ts)
- [packages/ui/src/hooks/useQueuedMessageAutoSend.test.ts](packages/ui/src/hooks/useQueuedMessageAutoSend.test.ts)
- [packages/ui/src/hooks/useQueuedMessageAutoSend.ts](packages/ui/src/hooks/useQueuedMessageAutoSend.ts)
- [packages/ui/src/lib/codemirror/languageByExtension.test.ts](packages/ui/src/lib/codemirror/languageByExtension.test.ts)
- [packages/ui/src/lib/codemirror/languageByExtension.ts](packages/ui/src/lib/codemirror/languageByExtension.ts)
- [packages/ui/src/lib/detectDevServer.test.ts](packages/ui/src/lib/detectDevServer.test.ts)
- [packages/ui/src/lib/detectDevServer.ts](packages/ui/src/lib/detectDevServer.ts)
- [packages/ui/src/lib/linkedIssues.test.ts](packages/ui/src/lib/linkedIssues.test.ts)
- [packages/ui/src/lib/linkedIssues.ts](packages/ui/src/lib/linkedIssues.ts)
- [packages/ui/src/lib/messages/contextParts.test.ts](packages/ui/src/lib/messages/contextParts.test.ts)
- [packages/ui/src/lib/messages/contextParts.ts](packages/ui/src/lib/messages/contextParts.ts)
- [packages/ui/src/lib/opencode/subagent-run.test.ts](packages/ui/src/lib/opencode/subagent-run.test.ts)
- [packages/ui/src/lib/opencode/subagent-run.ts](packages/ui/src/lib/opencode/subagent-run.ts)
- [packages/ui/src/lib/toolHelpers.ts](packages/ui/src/lib/toolHelpers.ts)
- [packages/ui/src/stores/contextStore.ts](packages/ui/src/stores/contextStore.ts)
- [packages/ui/src/stores/globalSessions.test.ts](packages/ui/src/stores/globalSessions.test.ts)
- [packages/ui/src/stores/globalSessions.ts](packages/ui/src/stores/globalSessions.ts)
- [packages/ui/src/stores/messageQueueStore.server.test.ts](packages/ui/src/stores/messageQueueStore.server.test.ts)
- [packages/ui/src/stores/messageQueueStore.ts](packages/ui/src/stores/messageQueueStore.ts)
- [packages/ui/src/styles/typography.css](packages/ui/src/styles/typography.css)
- [packages/ui/src/sync/sanitize.test.ts](packages/ui/src/sync/sanitize.test.ts)
- [packages/ui/src/sync/sanitize.ts](packages/ui/src/sync/sanitize.ts)
- [packages/ui/src/sync/selection-store.ts](packages/ui/src/sync/selection-store.ts)
- [packages/ui/src/sync/use-sync.test.ts](packages/ui/src/sync/use-sync.test.ts)
- [packages/ui/src/sync/use-sync.ts](packages/ui/src/sync/use-sync.ts)
- [packages/web/server/lib/message-queue/DOCUMENTATION.md](packages/web/server/lib/message-queue/DOCUMENTATION.md)
- [packages/web/server/lib/message-queue/runtime.js](packages/web/server/lib/message-queue/runtime.js)
- [packages/web/server/lib/message-queue/runtime.test.js](packages/web/server/lib/message-queue/runtime.test.js)

</details>



This page documents the primary components and hooks composing the Chat Interface within the shared UI library (`packages/ui`). It encompasses the `ChatContainer` as the root layout, `MessageList` with virtualization and turn grouping, the `ChatInput` supporting draft persistence and slash commands with various autocomplete components, the `StatusRow` and `ModelControls` for assistant status and model configuration, chat scroll and timeline controllers, queued message chips, the auto-review banner, draft preset chips, the timeline dialog, and the Work Status Panel.

For detailed technical explanations of message rendering aspects, including `ChatMessage`, `MessageBody`, turn grouping contexts, various message parts and tool renderers, markdown rendering with security considerations, and the composer architecture, see [Message Rendering](#3.2.1). For session-related UI components, see [Session Management](#3.3). Details on real-time event pipeline and transports are in [Real-time Communication](#6).

---

## Component Architecture Overview

The Chat Interface is a coordinated system of React components tightly integrated with a sophisticated sync layer and the OpenCode AI backend. It optimizes for real-time streaming, draft management, command and skill execution, and rich interaction with file and session context.

```mermaid
graph TD
    ChatContainer["ChatContainer (packages/ui/src/components/chat/ChatContainer.tsx)"]
    MessageList["MessageList (packages/ui/src/components/chat/MessageList.tsx)"]
    ChatInput["ChatInput (packages/ui/src/components/chat/ChatInput.tsx)"]
    StatusRow["StatusRow (packages/ui/src/components/chat/StatusRow.tsx)"]
    ModelControls["ModelControls (packages/ui/src/components/chat/ModelControls.tsx)"]
    FileMentionAutocomplete["FileMentionAutocomplete (packages/ui/src/components/chat/FileMentionAutocomplete.tsx)"]
    CommandAutocomplete["CommandAutocomplete (packages/ui/src/components/chat/CommandAutocomplete.tsx)"]
    SkillAutocomplete["SkillAutocomplete (packages/ui/src/components/chat/SkillAutocomplete.tsx)"]
    SnippetAutocomplete["SnippetAutocomplete (packages/ui/src/components/chat/SnippetAutocomplete.tsx)"]
    PermissionCard["PermissionCard (packages/ui/src/components/chat/PermissionCard.tsx)"]
    QuestionCard["QuestionCard (packages/ui/src/components/chat/QuestionCard.tsx)"]
    TurnGroupingContext["TurnGroupingContext (packages/ui/src/components/chat/lib/turns/types.ts)"]
    ChatMessage["ChatMessage (packages/ui/src/components/chat/ChatMessage.tsx)"]
    QueuedMessageChips["QueuedMessageChips (packages/ui/src/components/chat/QueuedMessageChips.tsx)"]
    WorkStatusPanel["WorkStatusPanel (packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx)"]
    DraftPresetChips["DraftPresetChips (packages/ui/src/components/chat/DraftPresetChips.tsx)"]
    TimelineDialog["TimelineDialog (packages/ui/src/components/chat/TimelineDialog.tsx)"]

    ChatContainer --> MessageList
    ChatContainer --> ChatInput
    ChatContainer --> WorkStatusPanel
    ChatContainer --> TimelineDialog
    MessageList --> TurnGroupingContext
    TurnGroupingContext --> ChatMessage
    MessageList --> PermissionCard
    MessageList --> QuestionCard
    ChatInput --> StatusRow
    ChatInput --> ModelControls
    ChatInput --> FileMentionAutocomplete
    ChatInput --> CommandAutocomplete
    ChatInput --> SkillAutocomplete
    ChatInput --> SnippetAutocomplete
    ChatInput --> QueuedMessageChips
    ChatInput --> DraftPresetChips
```

Sources: [packages/ui/src/components/chat/ChatContainer.tsx:1-60](), [packages/ui/src/components/chat/ChatInput.tsx:1-52](), [packages/ui/src/components/chat/MessageList.tsx:1-15]()

---

## ChatContainer

`ChatContainer` is the top-level component organizing the chat interface view. It orchestrates session UI state, streaming phases, and handles blocking requests through permission and question management hooks in the sync system. It conditionally renders desktop or mobile layouts via `useChatSurfaceMode` and gathers device info to adapt behavior accordingly.

- **Blocking Requests**: It uses hooks `useScopedBlockingPermissions` and `useScopedBlockingForms` to manage permission and clarification prompts, which are surfaced inline in the timeline using `PermissionCard` and `QuestionCard` components respectively [packages/ui/src/components/chat/ChatContainer.tsx:84-102]().
- **Work Status Panel**: A floating side panel providing a comprehensive real-time overview of the current chat session status—covering metrics, pinned messages, subagents, quotas, and project-level context—is rendered alongside the main chat column [packages/ui/src/components/chat/ChatContainer.tsx:96-97]().
- **Timeline Dialog**: An advanced navigation overlay modal enabling detailed timeline browsing and management is mounted alongside for complex session explorations [packages/ui/src/components/chat/ChatContainer.tsx:61]().

The container always keeps one `ChatInput` mounted even during new session draft transitions, providing smooth UI continuity with animated transitions or instant swaps based on user preferences or reduced motion settings [packages/ui/src/components/chat/composer/DOCUMENTATION.md:10-18]().

Sources: [packages/ui/src/components/chat/ChatContainer.tsx:1-130](), [packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx:1-70]()

---

## MessageList and Timeline Virtualization

The `MessageList` component renders the chat transcript of messages with high performance through virtualization:

- It employs `@legendapp/list/react` to virtualize rendered messages, ensuring only visible parts are mounted for performance even with large conversation histories [packages/ui/src/components/chat/MessageList.tsx:2-3]().
- Messages are logically combined into **turns** by the `TurnGroupingContext`, which groups assistant and user messages and manages streaming updates within turns [packages/ui/src/components/chat/MessageList.tsx:10-13]().
- Scroll behavior (pin-to-live-edge vs free scroll) is controlled by the `useChatTimelineScroll` hook, which listens for user gestures and programmatic navigation, maintaining scroll position stability [packages/ui/src/hooks/useChatTimelineScroll.ts:40-60]().
- The `useChatTimelineController` hook manages message loading, revealing buffered timeline content on demand, and navigating to specific turns or messages.
- A modal `TimelineDialog` is provided for power-user timeline browsing and direct interaction with the full session history [packages/ui/src/components/chat/TimelineDialog.tsx:1-50]().

This virtualization and grouping approach balances UI responsiveness with rich real-time updates.

Sources: [packages/ui/src/components/chat/MessageList.tsx:1-15](), [packages/ui/src/hooks/useChatTimelineScroll.ts:1-150](), [packages/ui/src/components/chat/hooks/useChatTimelineController.ts:1-166](), [packages/ui/src/components/chat/TimelineDialog.tsx:1-50]()

---

## ChatInput and Autocomplete System

`ChatInput` is the multi-functional prompt box where users enter messages, attach files, or invoke commands. It orchestrates several subsystems:

- **Draft Persistence**: Chat drafts are saved and restored per session using persistence utilities (`chatDraftPersistence`), ensuring no lost input during session switches or reloads [packages/ui/src/components/chat/ChatInput.tsx:35-42]().
- **File Attachments**: Supports adding local files, VSCode file picking, and clipboard pastes with inline citation insertion and attachment previews [packages/ui/src/components/chat/ChatInput.tsx:49]().
- **Autocomplete Components**: The input supports context-aware completions and slash command activation:
  - Trigger `@` for `FileMentionAutocomplete`, offering fuzzy-search of workspace files and agents [packages/ui/src/components/chat/ChatInput.tsx:54]().
  - Trigger `/` for `CommandAutocomplete` and `SkillAutocomplete`, displaying slash commands and project skill actions [packages/ui/src/components/chat/ChatInput.tsx:55-56]().
  - Trigger `;` for `SnippetAutocomplete` that allows users to insert saved text snippets rapidly [packages/ui/src/components/chat/ChatInput.tsx:30]().
- **Queued Messages**: Allows submission of queued messages during ongoing assistant streaming via `QueuedMessageChips`, providing controls to reorder, edit, or remove unsent messages [packages/ui/src/components/chat/ChatInput.tsx:52]().
- **AutoReview Banner**: Integrates backend-driven review state notifications and actions, helping users approve or act on assistant outputs before send [packages/ui/src/components/chat/ChatInput.tsx:53]().
- **DraftPresetChips**: Clickable prompt presets for quick input templates or starter phrases [packages/ui/src/components/chat/ChatInput.tsx:94]().

`ChatInput` carefully manages keyboard interactions, IME composition, mobile form overlays, and large paste operations to provide a consistent, accessible experience across platforms.

Sources: [packages/ui/src/components/chat/ChatInput.tsx:1-129](), [packages/ui/src/components/chat/FileMentionAutocomplete.tsx:1-150](), [packages/ui/src/components/chat/CommandAutocomplete.tsx:1-152]()

---

## StatusRow and ModelControls

These UI elements display assistant state and allow model configuration:

- **StatusRow**: Displays a floating status chip above the composer indicating assistant activity, waiting permissions, errors, and retry attempts, keeping the user informed of AI backend status without obstructing text input [packages/ui/src/components/chat/StatusRow.tsx:1-76]().
- **ModelControls**: Enable selection among AI models, backend providers, or toggling of streaming and tool-execution settings per session or globally. These controls interact with the configuration store for dynamic model routing [packages/ui/src/components/chat/ModelControls.tsx:1-50]().

Both contribute to a responsive and controllable chat experience.

Sources: [packages/ui/src/components/chat/StatusRow.tsx:1-76](), [packages/ui/src/components/chat/ModelControls.tsx:1-50]()

---

## Scroll and Timeline Controllers

The chat interface manages scrolling and timeline state via coordinated hooks:

- `useChatTimelineScroll` tracks scroll position and mode (pinned at live edge or free scrolling), drives the showing/hiding of scroll-to-bottom UI, and differentiates between user and programmatic scrolls [packages/ui/src/hooks/useChatTimelineScroll.ts:40-60]().
- `useChatTimelineController` manages turn-based models, older message loading, timeline reveal gating to avoid flicker, and smooth navigation on various platforms.
- These hooks integrate closely with the virtualized `MessageList` for performant rendering and natural timeline navigation experiences.

Sources: [packages/ui/src/hooks/useChatTimelineScroll.ts:1-150](), [packages/ui/src/components/chat/hooks/useChatTimelineController.ts:1-166]()

---

## Autocomplete Components

Multiple autocomplete pickers enhance input composition:

- **FileMentionAutocomplete**: Provides suggestions of workspace files (recent and fuzzy matched), and agent references for `@` mention triggers.
- **CommandAutocomplete**: Lists and filters slash commands available in the current directory context, including OpenCode runtime and skill commands.
- **SkillAutocomplete**: Dedicated picker for installed agent skills, scoped to the session's effective directory.
- **SnippetAutocomplete**: Enables quick insertion of user-defined text snippets triggered by a semicolon prefix.

Each component manages keyboard and pointer interactions, debounced searching, and outside-click handling to appear transiently anchored near the cursor, aiding fast and accurate prompt composition.

Sources: [packages/ui/src/components/chat/FileMentionAutocomplete.tsx:1-177](), [packages/ui/src/components/chat/CommandAutocomplete.tsx:1-152](), [packages/ui/src/components/chat/SkillAutocomplete.tsx:1-120](), [packages/ui/src/components/chat/SnippetAutocomplete.tsx:1-80]()

---

## Queued Message Chips and Auto-Review Banner

- **QueuedMessageChips** show queued user messages awaiting send during an ongoing assistant response. They allow inline editing, reordering, cancelling, and inline interaction before final dispatch [packages/ui/src/components/chat/QueuedMessageChips.tsx:1-70]().
- **AutoReviewBanner** surfaces review states supplied by the backend, providing controls to accept, request changes, or revert messages. This improves user validation of assistant output in workflows [packages/ui/src/components/chat/AutoReviewBanner.tsx:1-50]().

Together, these components enrich the sender-assistant interaction model with buffered workflows and quality assurance.

Sources: [packages/ui/src/components/chat/QueuedMessageChips.tsx:1-70](), [packages/ui/src/components/chat/AutoReviewBanner.tsx:1-50]()

---

## DraftPresetChips

`DraftPresetChips` presents clickable starter prompts or templates in the composer, enabling users to quickly seed the input box with common or specialized queries. These chips accelerate task initiation and templated interactions [packages/ui/src/components/chat/DraftPresetChips.tsx:1-50]().

Sources: [packages/ui/src/components/chat/DraftPresetChips.tsx:1-50]()

---

## TimelineDialog

The `TimelineDialog` is a modal overlay allowing detailed timeline navigation and management within a chat session. It exposes advanced controls and an extended view of session history, especially useful for sessions with complex branching or multiple subagent runs [packages/ui/src/components/chat/TimelineDialog.tsx:1-50]().

Sources: [packages/ui/src/components/chat/TimelineDialog.tsx:1-50]()

---

## Work Status Panel

The `WorkStatusPanel` is an informational sidebar panel rendered alongside the chat transcript providing:

- Aggregated session metadata including session and directory identifiers [packages/ui/src/components/chat/work-status/DOCUMENTATION.md:1-5]().
- Branch information and session status indicators [packages/ui/src/components/chat/work-status/DOCUMENTATION.md:100-103]().
- Quota usage tracking and progress [packages/ui/src/components/chat/work-status/DOCUMENTATION.md:104-105]().
- Linked issues and pull requests data surfaced inline [packages/ui/src/components/chat/work-status/DOCUMENTATION.md:106]().
- Managed subagents, blockers, and aggregate turn activity statistics [packages/ui/src/components/chat/work-status/DOCUMENTATION.md:103-107]().

The panel auto-hides on mobile and VSCode runtimes or when conflicting UI panels are open [packages/ui/src/components/chat/work-status/DOCUMENTATION.md:45-55](). It aggregates data from shared stores, ensuring live, low-overhead updates without redundant network calls [packages/ui/src/components/chat/work-status/DOCUMENTATION.md:91-96]().

Sources: [packages/ui/src/components/chat/work-status/DOCUMENTATION.md:1-126](), [packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx:1-70]()

---

## Summary Diagram: Natural Language Concepts vs Code Entities

```mermaid
graph TD
    NL1["ChatContainer (Root View)"]
    NL2["MessageList + Virtualized Turns"]
    NL3["ChatInput (Drafts, Slash Commands)"]
    NL4["StatusRow and ModelControls"]
    NL5["Chat Scroll & Timeline Controllers"]
    NL6["Autocomplete Components"]
    NL7["Queued Message Chips & Auto-Review Banner"]
    NL8["DraftPresetChips"]
    NL9["TimelineDialog"]
    NL10["WorkStatusPanel"]

    CE1["ChatContainer (packages/ui/src/components/chat/ChatContainer.tsx)"]
    CE2["MessageList (packages/ui/src/components/chat/MessageList.tsx)"]
    CE3["ChatInput (packages/ui/src/components/chat/ChatInput.tsx)"]
    CE4["StatusRow & ModelControls (packages/ui/src/components/chat/StatusRow.tsx)"]
    CE5["useChatTimelineScroll (packages/ui/src/hooks/useChatTimelineScroll.ts)"]
    CE6["FileMentionAutocomplete & CommandAutocomplete"]
    CE7["QueuedMessageChips & AutoReviewBanner"]
    CE8["DraftPresetChips (packages/ui/src/components/chat/DraftPresetChips.tsx)"]
    CE9["TimelineDialog (packages/ui/src/components/chat/TimelineDialog.tsx)"]
    CE10["WorkStatusPanel (packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx)"]

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
    NL6 --> CE6
    NL7 --> CE7
    NL8 --> CE8
    NL9 --> CE9
    NL10 --> CE10
```

Sources: [packages/ui/src/components/chat/ChatContainer.tsx:1-60](), [packages/ui/src/components/chat/ChatInput.tsx:1-52](), [packages/ui/src/components/chat/MessageList.tsx:1-15]()

---

## Summary Diagram: High-Level Data Flow in Chat Interface

```mermaid
graph LR
    UserInput["UserInput"]
    DraftPersistence["chatDraftPersistence"]
    Autocomplete["AutocompleteComponents"]
    QueuedMessages["QueuedMessageChips"]
    MessageQueue["messageQueueStore"]
    OpenCodeClient["opencodeClient"]
    SyncSystem["useSync"]
    MessageList["MessageList"]
    WorkStatus["WorkStatusPanel"]

    UserInput --> DraftPersistence
    UserInput --> Autocomplete
    UserInput --> QueuedMessages
    QueuedMessages --> MessageQueue
    MessageQueue --> OpenCodeClient
    OpenCodeClient --> SyncSystem
    SyncSystem --> MessageList
    SyncSystem --> WorkStatus
```

Sources: [packages/ui/src/components/chat/ChatInput.tsx:35-42](), [packages/ui/src/stores/messageQueueStore.ts:1-50](), [packages/ui/src/sync/use-sync.ts:1-50]()

---

# Page: Message Rendering

# Message Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/mobileNativeChrome.ts](packages/ui/src/apps/mobileNativeChrome.ts)
- [packages/ui/src/components/chat/DiffPreview.tsx](packages/ui/src/components/chat/DiffPreview.tsx)
- [packages/ui/src/components/chat/FileAttachment.test.tsx](packages/ui/src/components/chat/FileAttachment.test.tsx)
- [packages/ui/src/components/chat/FileAttachment.tsx](packages/ui/src/components/chat/FileAttachment.tsx)
- [packages/ui/src/components/chat/MarkdownRenderer.tsx](packages/ui/src/components/chat/MarkdownRenderer.tsx)
- [packages/ui/src/components/chat/MarkdownRendererImpl.performance.test.tsx](packages/ui/src/components/chat/MarkdownRendererImpl.performance.test.tsx)
- [packages/ui/src/components/chat/MarkdownRendererImpl.test.ts](packages/ui/src/components/chat/MarkdownRendererImpl.test.ts)
- [packages/ui/src/components/chat/MarkdownRendererImpl.tsx](packages/ui/src/components/chat/MarkdownRendererImpl.tsx)
- [packages/ui/src/components/chat/PermissionCard.test.ts](packages/ui/src/components/chat/PermissionCard.test.ts)
- [packages/ui/src/components/chat/PermissionCard.tsx](packages/ui/src/components/chat/PermissionCard.tsx)
- [packages/ui/src/components/chat/composer/__tests__/dictationInsertAndSend.test.ts](packages/ui/src/components/chat/composer/__tests__/dictationInsertAndSend.test.ts)
- [packages/ui/src/components/chat/composer/comment/__tests__/useMobileCommentComposerMode.test.tsx](packages/ui/src/components/chat/composer/comment/__tests__/useMobileCommentComposerMode.test.tsx)
- [packages/ui/src/components/chat/composer/state/composerInsetReaders.test.ts](packages/ui/src/components/chat/composer/state/composerInsetReaders.test.ts)
- [packages/ui/src/components/chat/composer/state/composerInsetReaders.ts](packages/ui/src/components/chat/composer/state/composerInsetReaders.ts)
- [packages/ui/src/components/chat/composer/state/composerTailInset.test.ts](packages/ui/src/components/chat/composer/state/composerTailInset.test.ts)
- [packages/ui/src/components/chat/composer/state/composerTailInset.ts](packages/ui/src/components/chat/composer/state/composerTailInset.ts)
- [packages/ui/src/components/chat/composer/state/mobileComposerMorph.ts](packages/ui/src/components/chat/composer/state/mobileComposerMorph.ts)
- [packages/ui/src/components/chat/composer/state/useMobileComposerShell.ts](packages/ui/src/components/chat/composer/state/useMobileComposerShell.ts)
- [packages/ui/src/components/chat/composer/ui/ComposerActionButtons.test.tsx](packages/ui/src/components/chat/composer/ui/ComposerActionButtons.test.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerActionButtons.tsx](packages/ui/src/components/chat/composer/ui/ComposerActionButtons.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerAttachmentControls.tsx](packages/ui/src/components/chat/composer/ui/ComposerAttachmentControls.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerContextChips.tsx](packages/ui/src/components/chat/composer/ui/ComposerContextChips.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx](packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx)
- [packages/ui/src/components/chat/composer/ui/MobilePillComposer.test.tsx](packages/ui/src/components/chat/composer/ui/MobilePillComposer.test.tsx)
- [packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx](packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx)
- [packages/ui/src/components/chat/fileReferenceParser.ts](packages/ui/src/components/chat/fileReferenceParser.ts)
- [packages/ui/src/components/chat/hooks/useStreamingTextThrottle.ts](packages/ui/src/components/chat/hooks/useStreamingTextThrottle.ts)
- [packages/ui/src/components/chat/lib/scroll/DOCUMENTATION.md](packages/ui/src/components/chat/lib/scroll/DOCUMENTATION.md)
- [packages/ui/src/components/chat/lib/scroll/followScroll.test.ts](packages/ui/src/components/chat/lib/scroll/followScroll.test.ts)
- [packages/ui/src/components/chat/lib/scroll/followScroll.ts](packages/ui/src/components/chat/lib/scroll/followScroll.ts)
- [packages/ui/src/components/chat/lib/scroll/keyboardFollowGlide.ts](packages/ui/src/components/chat/lib/scroll/keyboardFollowGlide.ts)
- [packages/ui/src/components/chat/markdown/decorate.bidi.test.ts](packages/ui/src/components/chat/markdown/decorate.bidi.test.ts)
- [packages/ui/src/components/chat/markdown/decorate.test.ts](packages/ui/src/components/chat/markdown/decorate.test.ts)
- [packages/ui/src/components/chat/markdown/decorate.ts](packages/ui/src/components/chat/markdown/decorate.ts)
- [packages/ui/src/components/chat/markdown/inlineMarkdownImages.test.ts](packages/ui/src/components/chat/markdown/inlineMarkdownImages.test.ts)
- [packages/ui/src/components/chat/markdown/inlineMarkdownImages.ts](packages/ui/src/components/chat/markdown/inlineMarkdownImages.ts)
- [packages/ui/src/components/chat/markdown/markdownCore.test.ts](packages/ui/src/components/chat/markdown/markdownCore.test.ts)
- [packages/ui/src/components/chat/markdown/markdownCore.ts](packages/ui/src/components/chat/markdown/markdownCore.ts)
- [packages/ui/src/components/chat/markdown/markdownDocumentHtml.test.ts](packages/ui/src/components/chat/markdown/markdownDocumentHtml.test.ts)
- [packages/ui/src/components/chat/markdown/markdownImageAssets.test.ts](packages/ui/src/components/chat/markdown/markdownImageAssets.test.ts)
- [packages/ui/src/components/chat/markdown/markdownImageAssets.ts](packages/ui/src/components/chat/markdown/markdownImageAssets.ts)
- [packages/ui/src/components/chat/markdown/markdownSecurity.ts](packages/ui/src/components/chat/markdown/markdownSecurity.ts)
- [packages/ui/src/components/chat/markdown/openFenceIncremental.test.ts](packages/ui/src/components/chat/markdown/openFenceIncremental.test.ts)
- [packages/ui/src/components/chat/markdown/openFenceIncremental.ts](packages/ui/src/components/chat/markdown/openFenceIncremental.ts)
- [packages/ui/src/components/chat/markdown/provisionalPaintGeometry.test.ts](packages/ui/src/components/chat/markdown/provisionalPaintGeometry.test.ts)
- [packages/ui/src/components/chat/markdown/selectionMarkdown.test.ts](packages/ui/src/components/chat/markdown/selectionMarkdown.test.ts)
- [packages/ui/src/components/chat/markdown/selectionMarkdown.ts](packages/ui/src/components/chat/markdown/selectionMarkdown.ts)
- [packages/ui/src/components/chat/markdown/tableWidthObserver.ts](packages/ui/src/components/chat/markdown/tableWidthObserver.ts)
- [packages/ui/src/components/chat/message/TextSelectionMenu.tsx](packages/ui/src/components/chat/message/TextSelectionMenu.tsx)
- [packages/ui/src/components/chat/message/ToolOutputDialog.test.ts](packages/ui/src/components/chat/message/ToolOutputDialog.test.ts)
- [packages/ui/src/components/chat/message/ToolOutputDialog.tsx](packages/ui/src/components/chat/message/ToolOutputDialog.tsx)
- [packages/ui/src/components/chat/message/__tests__/selectionMenuPosition.test.ts](packages/ui/src/components/chat/message/__tests__/selectionMenuPosition.test.ts)
- [packages/ui/src/components/chat/message/parts/DOCUMENTATION.md](packages/ui/src/components/chat/message/parts/DOCUMENTATION.md)
- [packages/ui/src/components/chat/message/parts/HtmlRenderFrame.tsx](packages/ui/src/components/chat/message/parts/HtmlRenderFrame.tsx)
- [packages/ui/src/components/chat/message/parts/ToolPart.test.ts](packages/ui/src/components/chat/message/parts/ToolPart.test.ts)
- [packages/ui/src/components/chat/message/parts/ToolPart.text-blocks.test.tsx](packages/ui/src/components/chat/message/parts/ToolPart.text-blocks.test.tsx)
- [packages/ui/src/components/chat/message/parts/UserContextPart.tsx](packages/ui/src/components/chat/message/parts/UserContextPart.tsx)
- [packages/ui/src/components/chat/message/parts/UserTextPart.attachments.test.tsx](packages/ui/src/components/chat/message/parts/UserTextPart.attachments.test.tsx)
- [packages/ui/src/components/chat/message/parts/UserTextPart.tsx](packages/ui/src/components/chat/message/parts/UserTextPart.tsx)
- [packages/ui/src/components/chat/message/parts/VirtualizedCodeBlock.tsx](packages/ui/src/components/chat/message/parts/VirtualizedCodeBlock.tsx)
- [packages/ui/src/components/chat/message/parts/__tests__/issue-2011-react-error-31.test.ts](packages/ui/src/components/chat/message/parts/__tests__/issue-2011-react-error-31.test.ts)
- [packages/ui/src/components/chat/message/parts/attachmentCitationChips.test.tsx](packages/ui/src/components/chat/message/parts/attachmentCitationChips.test.tsx)
- [packages/ui/src/components/chat/message/parts/attachmentCitationChips.tsx](packages/ui/src/components/chat/message/parts/attachmentCitationChips.tsx)
- [packages/ui/src/components/chat/message/parts/htmlRender.test.ts](packages/ui/src/components/chat/message/parts/htmlRender.test.ts)
- [packages/ui/src/components/chat/message/parts/htmlRender.ts](packages/ui/src/components/chat/message/parts/htmlRender.ts)
- [packages/ui/src/components/chat/message/parts/htmlRenderPage.test.ts](packages/ui/src/components/chat/message/parts/htmlRenderPage.test.ts)
- [packages/ui/src/components/chat/message/parts/renderPageImages.test.ts](packages/ui/src/components/chat/message/parts/renderPageImages.test.ts)
- [packages/ui/src/components/chat/message/parts/renderPageImages.ts](packages/ui/src/components/chat/message/parts/renderPageImages.ts)
- [packages/ui/src/components/chat/message/parts/toolOutput.ts](packages/ui/src/components/chat/message/parts/toolOutput.ts)
- [packages/ui/src/components/chat/message/parts/toolRenderUtils.ts](packages/ui/src/components/chat/message/parts/toolRenderUtils.ts)
- [packages/ui/src/components/chat/message/selectionMenuPosition.ts](packages/ui/src/components/chat/message/selectionMenuPosition.ts)
- [packages/ui/src/components/chat/message/toolRenderers.test.ts](packages/ui/src/components/chat/message/toolRenderers.test.ts)
- [packages/ui/src/components/chat/message/toolRenderers.tsx](packages/ui/src/components/chat/message/toolRenderers.tsx)
- [packages/ui/src/components/chat/message/useFactsFit.ts](packages/ui/src/components/chat/message/useFactsFit.ts)
- [packages/ui/src/components/chat/permissionCardPatterns.ts](packages/ui/src/components/chat/permissionCardPatterns.ts)
- [packages/ui/src/components/chat/permissionFilePreviews.ts](packages/ui/src/components/chat/permissionFilePreviews.ts)
- [packages/ui/src/components/chat/permissionSummary.ts](packages/ui/src/components/chat/permissionSummary.ts)
- [packages/ui/src/components/code/WorkerHighlightedCode.tsx](packages/ui/src/components/code/WorkerHighlightedCode.tsx)
- [packages/ui/src/components/code/carryHighlightedLines.test.ts](packages/ui/src/components/code/carryHighlightedLines.test.ts)
- [packages/ui/src/components/code/carryHighlightedLines.ts](packages/ui/src/components/code/carryHighlightedLines.ts)
- [packages/ui/src/components/code/useWorkerHighlightedLines.ts](packages/ui/src/components/code/useWorkerHighlightedLines.ts)
- [packages/ui/src/components/comments/InlineCommentCard.tsx](packages/ui/src/components/comments/InlineCommentCard.tsx)
- [packages/ui/src/components/comments/InlineCommentInput.tsx](packages/ui/src/components/comments/InlineCommentInput.tsx)
- [packages/ui/src/components/dictation/ComposerDictation.tsx](packages/ui/src/components/dictation/ComposerDictation.tsx)
- [packages/ui/src/components/views/files/previews/useMarkdownLocalAssets.test.tsx](packages/ui/src/components/views/files/previews/useMarkdownLocalAssets.test.tsx)
- [packages/ui/src/components/views/files/previews/useMarkdownLocalAssets.ts](packages/ui/src/components/views/files/previews/useMarkdownLocalAssets.ts)
- [packages/ui/src/lib/i18n/messages/html-render.i18n.ts](packages/ui/src/lib/i18n/messages/html-render.i18n.ts)
- [packages/ui/src/lib/messages/inlineMessageLinks.test.ts](packages/ui/src/lib/messages/inlineMessageLinks.test.ts)
- [packages/ui/src/lib/messages/inlineMessageLinks.ts](packages/ui/src/lib/messages/inlineMessageLinks.ts)
- [packages/ui/src/lib/opencode/tools.test.ts](packages/ui/src/lib/opencode/tools.test.ts)
- [packages/ui/src/lib/opencode/tools.ts](packages/ui/src/lib/opencode/tools.ts)
- [packages/ui/src/lib/path-utils.test.ts](packages/ui/src/lib/path-utils.test.ts)
- [packages/ui/src/lib/path-utils.ts](packages/ui/src/lib/path-utils.ts)
- [packages/web/server/lib/markdown-image-grants/DOCUMENTATION.md](packages/web/server/lib/markdown-image-grants/DOCUMENTATION.md)
- [packages/web/server/lib/markdown-image-grants/routes.js](packages/web/server/lib/markdown-image-grants/routes.js)
- [packages/web/server/lib/markdown-image-grants/routes.test.js](packages/web/server/lib/markdown-image-grants/routes.test.js)
- [packages/web/server/lib/openchamber-control/render-page.js](packages/web/server/lib/openchamber-control/render-page.js)

</details>



This page documents the components and utilities responsible for rendering individual chat messages in the OpenChamber UI. It covers the full rendering pipeline from the top-level `ChatMessage` component through message body dispatch, part-level renderers (`AssistantTextPart`, `UserTextPart`, `ToolPart`, `ReasoningPart`, `JustificationBlock`, `ProgressiveGroup`), the `MarkdownRenderer` with Shiki and Mermaid support, security isolation layers, `MarkdownImageGallery`, `TextSelectionMenu` interactions, the `ToolOutputDialog` modal, and the underlying CodeMirror-based composer architecture.

For the message list hosting these components (virtualization, scroll management, turn grouping), see [Chat Interface (3.2)](3.2). For state management of message data, see [Session and Message State (4.1)](4.1).

---

## Component Hierarchy

The core rendering components form a hierarchy rooted at `ChatMessage`, which renders message metadata and delegates to `MessageBody` for content rendering. The body further delegates part-specific rendering depending on message role and content parts. Dialogs such as `ToolOutputDialog` are lazily loaded to optimize startup performance.

```mermaid
graph TD
  CM["ChatMessage\n(packages/ui/src/components/chat/ChatMessage.tsx)"]
  MH["MessageHeader\n(packages/ui/src/components/chat/message/MessageHeader.tsx)"]
  MB["MessageBody\n(packages/ui/src/components/chat/message/MessageBody.tsx)"]
  UMB["UserMessageBody"]
  AMB["AssistantMessageBody"]
  UTP["UserTextPart\n(packages/ui/src/components/chat/message/parts/UserTextPart.tsx)"]
  PG["ProgressiveGroup\n(packages/ui/src/components/chat/message/parts/ProgressiveGroup.tsx)"]
  ATP["AssistantTextPart\n(packages/ui/src/components/chat/message/parts/AssistantTextPart.tsx)"]
  TP["ToolPart\n(packages/ui/src/components/chat/message/parts/ToolPart.tsx)"]
  RP["ReasoningPart\n(packages/ui/src/components/chat/message/parts/ReasoningPart.tsx)"]
  JB["JustificationBlock\n(packages/ui/src/components/chat/message/parts/JustificationBlock.tsx)"]
  MR["MarkdownRenderer\n(packages/ui/src/components/chat/MarkdownRendererImpl.tsx)"]
  RTB["ReasoningTimelineBlock\n(packages/ui/src/components/chat/message/parts/ReasoningPart.tsx)"]
  TOD["ToolOutputDialog\n(packages/ui/src/components/chat/message/ToolOutputDialog.tsx)"]

  CM --> MH
  CM --> MB
  MB --> UMB
  MB --> AMB
  UMB --> UTP
  AMB --> ATP
  AMB --> PG
  PG --> TP
  PG --> RP
  PG --> JB
  ATP --> MR
  ATP --> RTB
  RP --> RTB
  JB --> RTB
  CM -->|"lazyWithChunkRecovery"| TOD
```

Sources:  
[packages/ui/src/components/chat/ChatMessage.tsx:15-112](),  
[packages/ui/src/components/chat/message/MessageBody.tsx:4-55](),  
[packages/ui/src/components/chat/message/parts/ProgressiveGroup.tsx:9-25](),  
[packages/ui/src/components/chat/message/parts/ReasoningPart.tsx:99-108]()

---

## Turn Grouping System

OpenChamber groups related user and assistant messages into **turns** representing atomic conversational exchanges. This facilitates message sequencing, UI grouping, and rendering context.

### Data Model & React Context

| Entity               | Description                                                  | Location                                                     |
|----------------------|--------------------------------------------------------------|--------------------------------------------------------------|
| `TurnRecord`         | Represents a user-assistant exchange turn with messages and activities | [chat/lib/turns/types.ts:9-12]()                             |
| `TurnActivityRecord` | Individual assistant message parts like tool calls, reasoning, justifications | [chat/message/parts/ProgressiveGroup.tsx:4]()                |
| `TurnGroupingContext`| React context providing turn metadata and UI state for message rendering | [chat/message/MessageBody.tsx:10-12]()                      |

### Activity Classification

Assistant message parts are classified by the `kind` property in the turn activity records:

- **Tool parts (`kind: 'tool'`)**: Represent external/internal tool calls and outputs. Rendered by the `ToolPart` component.
- **Reasoning parts (`kind: 'reasoning'`)**: Represent LLM internal thought traces. Rendered by the `ReasoningPart` component.
- **Justification parts (`kind: 'justification'`)**: Provide textual explanations of tooling actions. Rendered by the `JustificationBlock` component.

The `ProgressiveGroup` component coordinates rendering these assistant activities in the sequence they were emitted, preserving logical and temporal order to avoid confusing interleavings or reorders.

```mermaid
graph LR
  NL["Assistant is thinking and using tools (Natural Language)"] --- CE["TurnActivityRecord\n(packages/ui/src/components/chat/lib/turns/types.ts)"]
  CE --> K1["kind: 'tool'"]
  CE --> K2["kind: 'reasoning'"]
  CE --> K3["kind: 'justification'"]
  
  K1 --> TP["ToolPart\n(packages/ui/src/components/chat/message/parts/ToolPart.tsx)"]
  K2 --> RP["ReasoningPart\n(packages/ui/src/components/chat/message/parts/ReasoningPart.tsx)"]
  K3 --> JB["JustificationBlock\n(packages/ui/src/components/chat/message/parts/JustificationBlock.tsx)"]
```

Sources:  
[packages/ui/src/components/chat/lib/turns/types.ts:1-16](),  
[packages/ui/src/components/chat/message/parts/ProgressiveGroup.tsx:4-25, 95-110]()

---

## `ChatMessage` and `MessageBody` Entry Points

### `ChatMessage` (packages/ui/src/components/chat/ChatMessage.tsx)

- Serves as the root React component for rendering each chat message.
- Determines the message role (`user`, `assistant`, or `system`) by `deriveMessageRole()`.
- Maintains sticky metadata for streaming/incremental message rendering, preserving stable role across updates.
- Tracks and manages expanded/collapsed UI state for detailed tool output panels with a bounded cache, evicting least recently used entries.
- Filters and normalizes message parts to hide non-visible parts.
- Delegates actual message content rendering to `MessageBody`.
- Lazily loads heavy or modal components such as `ToolOutputDialog` on demand to keep bundle size small.

### `MessageBody` (packages/ui/src/components/chat/message/MessageBody.tsx)

- Dispatches rendering strategies based on message role:
  - **User messages**: Renders textual content using `UserTextPart`, optionally truncating long text with collapse/expand UI. Supports inlined agent mentions and skill slash command links for interactive navigation.
  - **Assistant messages**: Delegates to `AssistantTextPart` for textual fragments with throttled streaming updates, and renders grouped activities (tools, reasonings, justifications) inside `ProgressiveGroup`.
- Supports displaying files associated with messages and various message-local UI decorations.

Sources:  
[packages/ui/src/components/chat/ChatMessage.tsx:15-112](),  
[packages/ui/src/components/chat/message/MessageBody.tsx:4-55](),  
[packages/ui/src/components/chat/message/parts/UserTextPart.tsx:23-65](),  
[packages/ui/src/components/chat/message/parts/AssistantTextPart.tsx:24-53]()

---

## Tool Execution and Diff Rendering (`ToolPart` & `ToolOutputDialog`)

### `ToolPart` (packages/ui/src/components/chat/message/parts/ToolPart.tsx)

- Renders individual tool calls and their outputs embedded within assistant messages.
- Handles all tool states: running, completed, errored, or cancelled with UI feedback.
- Displays elapsed runtime duration using a live timer component.
- Supports interactive expansion/collapse of detailed outputs.
- Uses dynamic/lazy imports for large dependencies:
  - Pierre's `PatchDiff` React component for diff rendering.
  - Shiki syntax highlighter for code rendering.
- Shows diff previews with syntax-highlighted patches or plaintext fallback while loading lazy dependencies.
- Specialized renderer functions in `toolRenderers.tsx` provide rich, domain-specific outputs for:
  - Grep search results
  - File glob listings
  - Web fetch summaries
  - JSON inspection (via `JsonTreeView` component)
  - Mermaid diagrams for complex visualizations
- Allows full output inspection in a modal dialog via `ToolOutputDialog`.

### `ToolOutputDialog` (packages/ui/src/components/chat/message/ToolOutputDialog.tsx)

- Modal dialog showing full tool output content.
- Supports:
  - Syntax-highlighted diffs using Pierre's `PatchDiff` for edit/write tool types.
  - Mermaid diagrams with interactive pan/zoom controls and copy/download buttons.
  - Highlighted shell/batch scripts and JSON outputs rendered via `WorkerHighlightedCode` and `JsonTreeView`.
- Intelligent content rendering chosen by tool type.
- Supports closing and toggling from the parent `ToolPart`.

```mermaid
graph TD
  NL["User Request: Show full file content"] --- Dialog["ToolOutputDialog\n(packages/ui/src/components/chat/message/ToolOutputDialog.tsx)"]
  Dialog --> R1["tool: 'read' → MarkdownRenderer\n(packages/ui/src/components/chat/MarkdownRendererImpl.tsx)"]
  Dialog --> R2["tool: 'edit' → PatchDiff\n(@pierre/diffs/react)"]
  Dialog --> R3["tool: 'bash' → WorkerHighlightedCode\n(packages/ui/src/components/code/WorkerHighlightedCode.tsx)"]
```

Sources:  
[packages/ui/src/components/chat/message/parts/ToolPart.tsx:29-71](),  
[packages/ui/src/components/chat/message/toolRenderers.tsx:1-25, 120-136](),  
[packages/ui/src/components/chat/message/ToolOutputDialog.tsx:1-151]()

---

## Reasoning and Justification Blocks

OpenChamber renders internal reasoning and justification steps from the assistant separately to enhance transparency.

- **`ReasoningPart`**:
  - Renders a reasoning activity part with a concise preview and optionally expanded full content.
  - Strips markdown formatting from the summary using helper utilities.
  - Displays via the reusable `ReasoningTimelineBlock` component with timing.
- **`JustificationBlock`**:
  - Wraps a `ReasoningTimelineBlock` with a header explicitly stating "Justification".
  - Provides textual explanations linked to a tooling action.

These components enable users to see assistant thought processes and explanations inline with tool invocations.

Sources:  
[packages/ui/src/components/chat/message/parts/ReasoningPart.tsx:41-116](),  
[packages/ui/src/components/chat/message/parts/JustificationBlock.tsx:25-35]()

---

## Markdown Renderer, Security, and Image Gallery

### `MarkdownRenderer` (packages/ui/src/components/chat/MarkdownRendererImpl.tsx)

- Parses assistant markdown message contents into safe, performant HTML.
- Features:
  - Syntax highlighting powered by Shiki in a dedicated Web Worker (`markdown-worker.ts`).
  - Mermaid diagram support via `beautiful-mermaid` with SVG and ASCII fallback rendering.
  - Interactive controls for Mermaid diagrams: copy, download, zoom in/out, reset.
  - Supports file path and reference detection in code blocks for clickable navigation to workspace files.
  - Security:
    - Escapes raw HTML from assistant markdown to inert visible text to prevent XSS attacks (`escapeRawMarkdownHtml` in `markdownSecurity.ts`).
    - Sanitizes output with DOMPurify and an allowlist for safe HTML tags, forbidding script/style and other dangerous elements.
    - Requires explicit confirmation before opening external or app links.
  - Supports theming with dynamic dark/light mode styling.
- Provides decorations such as image labels, disclosure icons, and code block line wrapping toggles.

### `MarkdownImageGallery` (packages/ui/src/components/chat/MarkdownImageGallery.tsx)

- Extracts image URLs from assistant markdown content using token scanning.
- Limits the number of displayed images to prevent UI overload.
- Supports local images served via OpenChamber HTTP asset endpoints or VSCode's file system bridges.
- Applies size and security checks for safety and performance.
- Renders an interactive gallery UI below assistant messages for browsing images referenced in the text.

Sources:  
[packages/ui/src/components/chat/MarkdownRendererImpl.tsx:1-184](),  
[packages/ui/src/components/chat/markdown/markdown-worker.ts:1-170](),  
[packages/ui/src/components/chat/markdown/markdownCore.ts:1-180](),  
[packages/ui/src/components/chat/MarkdownImageGallery.tsx:1-80]()

---

## Text Selection Menu

The `TextSelectionMenu` component is an interactive overlay shown when the user selects text in chat messages:

- Enables quoting selected text into the composer for follow-up questions or clarifications.
- Supports summarizing the selection into project notes with the small AI model.
- Calculates precise positioning near the selected content with fallback placements and mobile adjustments.
- Integrates state hooks from multiple stores managing session input, inline comment drafts, UI state, projects, and effective directories.
- Manages inline comment mode with auto-growing textareas, controlled focus, and overlay rectangle painting to highlight the quoted text fragment.
- Provides accessible keyboard and pointer interactions and maintains consistency during scroll and resize.

This enhances user interaction by facilitating context extraction and chat continuations from selections.

Sources:  
[packages/ui/src/components/chat/message/TextSelectionMenu.tsx:1-146]()

---

## Composer Architecture

The message composer is a rich, controlled editor based on CodeMirror 6 with custom extensions to support OpenChamber's chat and command semantics.

- **Custom Language Injection:** Includes tokenization for user mentions (`@agent`), slash commands (`/skill`), and snippet insertions (`#`) embedded into base markdown.
- **Range and Selection Management:** Utilities ensure Unicode normalization and newline conversion correctness upon text insertion.
- **Mobile/Desktop Selection:** Platform-specific extensions control native selection and cursor behavior for a smooth editing experience.
- **Integration with Chat State:** Supports inline comment drafts, slash command autocomplete, message context chips, and reactive state for input and selection.
- **Syntax Highlighting and Interaction:** Monospaced input for code blocks, path completions, and context chips are managed within this editor architecture.

This architecture guarantees high performance, robust editing, and seamless integration with message state and AI interaction features.

Sources:  
[packages/ui/src/components/chat/composer/editor/ComposerEditor.tsx:22-37](),  
[packages/ui/src/components/chat/composer/DOCUMENTATION.md:44-120]()

---

# Summary

OpenChamber’s message rendering pipeline is a multi-layered system delivering a rich, interactive chat UI with role- and content-specific dispatch. It blends user input, complex assistant output, tool calls, reasoning, and justifications with high performance and security. Intensive operations like syntax highlighting and diagram rendering are offloaded or lazily loaded to optimize responsiveness.

Security is enforced through strict markdown sanitization, raw HTML escaping, and requiring explicit action to open external/app links. User experience is enhanced with rich previews, an image gallery, selection-driven context capture, and a custom CodeMirror-based composer with advanced autocompletion.

This architecture forms the backbone of OpenChamber’s extensible chat interface tightly integrated with the OpenCode AI backend and tooling ecosystem.

---

# References

- [ChatMessage.tsx](packages/ui/src/components/chat/ChatMessage.tsx:1-170)  
- [MessageBody.tsx](packages/ui/src/components/chat/message/MessageBody.tsx:1-137)  
- [UserTextPart.tsx](packages/ui/src/components/chat/message/parts/UserTextPart.tsx:1-154)  
- [AssistantTextPart.tsx](packages/ui/src/components/chat/message/parts/AssistantTextPart.tsx)  
- [ToolPart.tsx](packages/ui/src/components/chat/message/parts/ToolPart.tsx:1-173)  
- [ProgressiveGroup.tsx](packages/ui/src/components/chat/message/parts/ProgressiveGroup.tsx:1-164)  
- [ReasoningPart.tsx](packages/ui/src/components/chat/message/parts/ReasoningPart.tsx:1-161)  
- [JustificationBlock.tsx](packages/ui/src/components/chat/message/parts/JustificationBlock.tsx)  
- [ToolOutputDialog.tsx](packages/ui/src/components/chat/message/ToolOutputDialog.tsx:1-151)  
- [MarkdownRendererImpl.tsx](packages/ui/src/components/chat/MarkdownRendererImpl.tsx:1-184)  
- [markdown-worker.ts](packages/ui/src/components/chat/markdown/markdown-worker.ts)  
- [MarkdownImageGallery.tsx](packages/ui/src/components/chat/MarkdownImageGallery.tsx:1-80)  
- [TextSelectionMenu.tsx](packages/ui/src/components/chat/message/TextSelectionMenu.tsx:1-146)  
- [ComposerEditor.tsx](packages/ui/src/components/chat/composer/editor/ComposerEditor.tsx:1-100)

---

# Appendix: Mermaid Diagrams Bridging Natural Language & Code Entities

## Turn Activity Classification: Natural Language to Code Entities

```mermaid
graph LR
  NL["User Message / Assistant Thought & Tools (Natural Language)"] --- CE["TurnActivityRecord\n(packages/ui/src/components/chat/lib/turns/types.ts)"]
  CE --> K1["Tool Activity (kind: 'tool')"]
  CE --> K2["Reasoning Activity (kind: 'reasoning')"]
  CE --> K3["Justification Activity (kind: 'justification')"]
  K1 --> TP["ToolPart\n(packages/ui/src/components/chat/message/parts/ToolPart.tsx)"]
  K2 --> RP["ReasoningPart\n(packages/ui/src/components/chat/message/parts/ReasoningPart.tsx)"]
  K3 --> JB["JustificationBlock\n(packages/ui/src/components/chat/message/parts/JustificationBlock.tsx)"]
```

## Tool Output Dialog Content Rendering: User Intent to Code Components

```mermaid
graph TD
  NL["User Request: Show full file content"] --- Dialog["ToolOutputDialog\n(packages/ui/src/components/chat/message/ToolOutputDialog.tsx)"]
  Dialog --> R1["Tool 'read' → MarkdownRenderer\n(packages/ui/src/components/chat/MarkdownRendererImpl.tsx)"]
  Dialog --> R2["Tool 'edit' → PatchDiff\n(@pierre/diffs/react)"]
  Dialog --> R3["Tool 'bash' → WorkerHighlightedCode\n(packages/ui/src/components/code/WorkerHighlightedCode.tsx)"]
```

Sources: Same as above citations.

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/electron/opencode-cwd.mjs](packages/electron/opencode-cwd.mjs)
- [packages/electron/opencode-cwd.test.mjs](packages/electron/opencode-cwd.test.mjs)
- [packages/ui/src/apps/MobileDeleteWorktreeDialog.tsx](packages/ui/src/apps/MobileDeleteWorktreeDialog.tsx)
- [packages/ui/src/apps/MobileProjectEditSurface.tsx](packages/ui/src/apps/MobileProjectEditSurface.tsx)
- [packages/ui/src/apps/MobileSessionSwipe.test.tsx](packages/ui/src/apps/MobileSessionSwipe.test.tsx)
- [packages/ui/src/apps/MobileSessionSwipe.tsx](packages/ui/src/apps/MobileSessionSwipe.tsx)
- [packages/ui/src/apps/MobileSessionSwitcher.tsx](packages/ui/src/apps/MobileSessionSwitcher.tsx)
- [packages/ui/src/apps/MobileSessionsSheet.tsx](packages/ui/src/apps/MobileSessionsSheet.tsx)
- [packages/ui/src/apps/MobileTimelineList.tsx](packages/ui/src/apps/MobileTimelineList.tsx)
- [packages/ui/src/components/chat/fileMentionResults.test.ts](packages/ui/src/components/chat/fileMentionResults.test.ts)
- [packages/ui/src/components/chat/fileMentionResults.ts](packages/ui/src/components/chat/fileMentionResults.ts)
- [packages/ui/src/components/desktop/WindowsWindowControls.tsx](packages/ui/src/components/desktop/WindowsWindowControls.tsx)
- [packages/ui/src/components/mini-chat/MiniChatLayout.tsx](packages/ui/src/components/mini-chat/MiniChatLayout.tsx)
- [packages/ui/src/components/multirun/RunOverview.tsx](packages/ui/src/components/multirun/RunOverview.tsx)
- [packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx](packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx)
- [packages/ui/src/components/sections/openchamber/useProjectWorktrees.test.tsx](packages/ui/src/components/sections/openchamber/useProjectWorktrees.test.tsx)
- [packages/ui/src/components/sections/openchamber/useProjectWorktrees.ts](packages/ui/src/components/sections/openchamber/useProjectWorktrees.ts)
- [packages/ui/src/components/session/DirectoryExplorerDialog.tsx](packages/ui/src/components/session/DirectoryExplorerDialog.tsx)
- [packages/ui/src/components/session/SessionDialogs.tsx](packages/ui/src/components/session/SessionDialogs.tsx)
- [packages/ui/src/components/session/SessionSidebar.tsx](packages/ui/src/components/session/SessionSidebar.tsx)
- [packages/ui/src/components/session/SessionSwitcherDropdown.tsx](packages/ui/src/components/session/SessionSwitcherDropdown.tsx)
- [packages/ui/src/components/session/sidebar/DOCUMENTATION.md](packages/ui/src/components/session/sidebar/DOCUMENTATION.md)
- [packages/ui/src/components/session/sidebar/list/SessionProjectCollection.tsx](packages/ui/src/components/session/sidebar/list/SessionProjectCollection.tsx)
- [packages/ui/src/components/session/sidebar/list/useSidebarGroupStatus.test.tsx](packages/ui/src/components/session/sidebar/list/useSidebarGroupStatus.test.tsx)
- [packages/ui/src/components/session/sidebar/list/useSidebarGroupStatus.ts](packages/ui/src/components/session/sidebar/list/useSidebarGroupStatus.ts)
- [packages/ui/src/components/session/sidebar/projects/SessionGroupSection.behavior.test.tsx](packages/ui/src/components/session/sidebar/projects/SessionGroupSection.behavior.test.tsx)
- [packages/ui/src/components/session/sidebar/projects/SessionGroupSection.tsx](packages/ui/src/components/session/sidebar/projects/SessionGroupSection.tsx)
- [packages/ui/src/components/session/sidebar/projects/SessionProjectScroller.tsx](packages/ui/src/components/session/sidebar/projects/SessionProjectScroller.tsx)
- [packages/ui/src/components/session/sidebar/projects/sortableItems.tsx](packages/ui/src/components/session/sidebar/projects/sortableItems.tsx)
- [packages/ui/src/components/session/sidebar/projects/useSessionGrouping.ts](packages/ui/src/components/session/sidebar/projects/useSessionGrouping.ts)
- [packages/ui/src/components/session/sidebar/projects/useSessionProjectViewState.test.tsx](packages/ui/src/components/session/sidebar/projects/useSessionProjectViewState.test.tsx)
- [packages/ui/src/components/session/sidebar/projects/useSessionProjectViewState.ts](packages/ui/src/components/session/sidebar/projects/useSessionProjectViewState.ts)
- [packages/ui/src/components/session/sidebar/sessionSidebarRowModel.test.ts](packages/ui/src/components/session/sidebar/sessionSidebarRowModel.test.ts)
- [packages/ui/src/components/session/sidebar/sessionSidebarRowModel.ts](packages/ui/src/components/session/sidebar/sessionSidebarRowModel.ts)
- [packages/ui/src/components/session/sidebar/sessions/RunSidebarRow.tsx](packages/ui/src/components/session/sidebar/sessions/RunSidebarRow.tsx)
- [packages/ui/src/components/session/sidebar/sessions/SessionNodeItem.tsx](packages/ui/src/components/session/sidebar/sessions/SessionNodeItem.tsx)
- [packages/ui/src/components/session/sidebar/sessions/SessionTimelineRowBody.tsx](packages/ui/src/components/session/sidebar/sessions/SessionTimelineRowBody.tsx)
- [packages/ui/src/components/session/sidebar/shell/SidebarHeader.test.tsx](packages/ui/src/components/session/sidebar/shell/SidebarHeader.test.tsx)
- [packages/ui/src/components/session/sidebar/shell/SidebarHeader.tsx](packages/ui/src/components/session/sidebar/shell/SidebarHeader.tsx)
- [packages/ui/src/components/session/sidebar/utils.test.ts](packages/ui/src/components/session/sidebar/utils.test.ts)
- [packages/ui/src/components/session/sidebar/utils.tsx](packages/ui/src/components/session/sidebar/utils.tsx)
- [packages/ui/src/components/ui/MatchHighlight.tsx](packages/ui/src/components/ui/MatchHighlight.tsx)
- [packages/ui/src/components/ui/commandPaletteFilesState.test.ts](packages/ui/src/components/ui/commandPaletteFilesState.test.ts)
- [packages/ui/src/components/ui/commandPaletteFilesState.ts](packages/ui/src/components/ui/commandPaletteFilesState.ts)
- [packages/ui/src/components/ui/commandPaletteMatches.test.ts](packages/ui/src/components/ui/commandPaletteMatches.test.ts)
- [packages/ui/src/components/ui/commandPaletteMatches.ts](packages/ui/src/components/ui/commandPaletteMatches.ts)
- [packages/ui/src/components/ui/commandPaletteMessages.tsx](packages/ui/src/components/ui/commandPaletteMessages.tsx)
- [packages/ui/src/components/views/files/FileContentSearchResults.test.tsx](packages/ui/src/components/views/files/FileContentSearchResults.test.tsx)
- [packages/ui/src/components/views/files/FileContentSearchResults.tsx](packages/ui/src/components/views/files/FileContentSearchResults.tsx)
- [packages/ui/src/components/views/files/useFileContentSearch.ts](packages/ui/src/components/views/files/useFileContentSearch.ts)
- [packages/ui/src/hooks/useGlobalSessionsPolling.test.ts](packages/ui/src/hooks/useGlobalSessionsPolling.test.ts)
- [packages/ui/src/hooks/useGlobalSessionsPolling.ts](packages/ui/src/hooks/useGlobalSessionsPolling.ts)
- [packages/ui/src/lib/api/files-errors.test.ts](packages/ui/src/lib/api/files-errors.test.ts)
- [packages/ui/src/lib/debug.ts](packages/ui/src/lib/debug.ts)
- [packages/ui/src/lib/directoryPersistence.ts](packages/ui/src/lib/directoryPersistence.ts)
- [packages/ui/src/lib/messageSearch.test.ts](packages/ui/src/lib/messageSearch.test.ts)
- [packages/ui/src/lib/messageSearch.ts](packages/ui/src/lib/messageSearch.ts)
- [packages/ui/src/lib/opencode/client.fs-home.test.ts](packages/ui/src/lib/opencode/client.fs-home.test.ts)
- [packages/ui/src/lib/utils.ts](packages/ui/src/lib/utils.ts)
- [packages/ui/src/lib/worktrees/worktreeRemovalFlow.test.ts](packages/ui/src/lib/worktrees/worktreeRemovalFlow.test.ts)
- [packages/ui/src/lib/worktrees/worktreeRemovalFlow.ts](packages/ui/src/lib/worktrees/worktreeRemovalFlow.ts)
- [packages/ui/src/stores/useDirectoryStore.home-in-flight.test.ts](packages/ui/src/stores/useDirectoryStore.home-in-flight.test.ts)
- [packages/ui/src/stores/useDirectoryStore.home.test.ts](packages/ui/src/stores/useDirectoryStore.home.test.ts)
- [packages/ui/src/stores/useDirectoryStore.stale-home.test.ts](packages/ui/src/stores/useDirectoryStore.stale-home.test.ts)
- [packages/ui/src/stores/useDirectoryStore.ts](packages/ui/src/stores/useDirectoryStore.ts)
- [packages/ui/src/stores/useGlobalSessionsStore-chats-root.test.ts](packages/ui/src/stores/useGlobalSessionsStore-chats-root.test.ts)
- [packages/ui/src/stores/useGlobalSessionsStore-races.test.ts](packages/ui/src/stores/useGlobalSessionsStore-races.test.ts)
- [packages/ui/src/stores/useGlobalSessionsStore.test.ts](packages/ui/src/stores/useGlobalSessionsStore.test.ts)
- [packages/ui/src/stores/useGlobalSessionsStore.ts](packages/ui/src/stores/useGlobalSessionsStore.ts)
- [packages/ui/src/stores/usePluginsStore.test.ts](packages/ui/src/stores/usePluginsStore.test.ts)
- [packages/ui/src/stores/useProjectsStore.test.ts](packages/ui/src/stores/useProjectsStore.test.ts)
- [packages/ui/src/stores/useProjectsStore.ts](packages/ui/src/stores/useProjectsStore.ts)
- [packages/ui/src/stores/useProjectsStore.vscodeAddProject.test.ts](packages/ui/src/stores/useProjectsStore.vscodeAddProject.test.ts)
- [packages/ui/src/sync/session-directory-resolution.ts](packages/ui/src/sync/session-directory-resolution.ts)
- [packages/ui/src/sync/sync-refs.ts](packages/ui/src/sync/sync-refs.ts)
- [packages/web/bin/lib/cli-control.js](packages/web/bin/lib/cli-control.js)
- [packages/web/bin/lib/cli-control.test.js](packages/web/bin/lib/cli-control.test.js)

</details>



This page documents the session sidebar and its subcomponents, session folders with drag-and-drop, session pinning, `SessionDialogs`, `DirectoryExplorerDialog`, the `sessionEvents` event bus, the Project Knowledge panel, scheduled task dialogs, and session retention settings.

For the underlying session and message Zustand stores (session lifecycle, streaming parts, permission handling), see [Session and Message State](#4.1). For worktree creation workflows invoked from the sidebar, see [Git Worktree Integration](#3.3.1).

---

## Architecture Overview

The session management system is centered around the `SessionSidebarComponent` defined in `[packages/ui/src/components/session/SessionSidebar.tsx:70-77]()`, which serves as the orchestrator for session discovery, grouping, and lifecycle management. This component integrates with various Zustand stores to track session state, projects, UI interaction, and Git repository status. The `sessionEvents` event bus (`[packages/ui/src/components/session/SessionSidebar.tsx:6-6]()`) delivers cross-component communication to synchronize session actions and UI updates.

Key session-related UI subcomponents and utilities include session folder management with drag-and-drop support, session pinning for quick access, and multiple dialogs to handle workflows like session deletion, directory selection, and worktree moves.

**Diagram: Session Management Component Bridge**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Session Sidebar UI"]
    B["Session Deletion Dialog"]
    C["Project State Storage"]
  end

  subgraph "Code Entity Space"
    D["SessionSidebarComponent\npackages/ui/src/components/session/SessionSidebar.tsx:70-77"]
    E["SessionDialogs\npackages/ui/src/components/session/SessionDialogs.tsx:55-84"]
    F["useProjectsStore\npackages/ui/src/stores/useProjectsStore.ts:52-83"]
    G["sessionEvents\npackages/ui/src/components/session/SessionSidebar.tsx:6-6"]
  end

  A --> D
  B --> E
  C --> F
  D --> G
```

Sources: [packages/ui/src/components/session/SessionSidebar.tsx:6-77](), [packages/ui/src/components/session/SessionDialogs.tsx:55-84](), [packages/ui/src/stores/useProjectsStore.ts:52-83]()

---

## Session Hierarchy and Data Model

Sessions are arranged in a hierarchical structure combining projects, logical session groups, user-defined folders, and individual session nodes. This model supports both active and archived sessions, grouped typically by directory or project worktree. The hierarchy is maintained and projected via several dedicated stores:

- **Projects**: Represented in `useProjectsStore` (`[packages/ui/src/stores/useProjectsStore.ts:52-83]()`), projects represent root directory contexts with metadata such as color, icon, and ordering.
- **Session Groups**: Logical grouping layers, e.g., by worktree or branch, to organize sessions cohesively (`[packages/ui/src/components/session/sidebar/DOCUMENTATION.md:37-45]()`).
- **Session Folders**: User-created organizational containers within projects, managed in `useSessionFoldersStore` (`[packages/ui/src/stores/useSessionFoldersStore.ts:11-18]()`).
- **Session Nodes**: Individual session items representing active or archived conversations, managed via `useSessionStore`.

**Diagram: Session Hierarchy Layout**
```mermaid
graph TD
  P["ProjectEntry (useProjectsStore)"] --> G["SessionGroup (sidebar/types.ts)"]
  G --> FD["SessionFolder (useSessionFoldersStore)"]
  G --> SN["SessionNode (sidebar/types.ts)"]
  FD --> SN
  SN --> CH["Child SessionNode"]
```

Sources: [packages/ui/src/components/session/sidebar/DOCUMENTATION.md:37-45](), [packages/ui/src/stores/useProjectsStore.ts:52-83](), [packages/ui/src/stores/useSessionFoldersStore.ts:11-18]()

---

## SessionSidebar and UI State

`SessionSidebarComponent` (`[packages/ui/src/components/session/SessionSidebar.tsx:70-77]()`) is the main container presenting the session sidebar UI and managing user interaction for session navigation and operations. It interacts with:

- `useSessionDisplayStore` to maintain display modes, project sorting, and session grouping.
- `useProjectsStore` for the active projects and project metadata (`[packages/ui/src/components/session/SessionSidebar.tsx:129-136]()`).
- `useSessionFoldersStore` for folder management.
- `useSessionPinnedStore` to track user-pinned sessions.
- `useGitStore` to fetch and display Git repository and branch statuses (`[packages/ui/src/components/session/SessionSidebar.tsx:14-14]()`).
- `sessionEvents` for cross-component event notifications (`[packages/ui/src/components/session/SessionSidebar.tsx:6-6]()`).

Sidebar view state such as expanded projects, expanded parents, active sessions per project, and session search queries are persisted using a deferred safe local storage system (`[packages/ui/src/components/session/SessionSidebar.tsx:97-123]()`).

Sources: [packages/ui/src/components/session/SessionSidebar.tsx:6-136]()

---

## Session Folders and Drag-and-Drop

Session folders provide users with a way to organize sessions manually within projects. The `useSessionFoldersStore` manages folder creation, renaming, deletion, and membership management (`[packages/ui/src/stores/useSessionFoldersStore.ts:11-18]()`). 

The sidebar uses the `@dnd-kit` library (`[packages/ui/src/components/session/sidebar/projects/SessionProjectScroller.tsx:3-11]()`) to enable drag-and-drop for moving sessions between folders and reordering projects or worktrees. This UI behavior is implemented in components like `SessionProjectScroller` and `SessionSidebarFolderItem` (`[packages/ui/src/components/session/sidebar/projects/SessionProjectScroller.tsx:27-32]()`).

Sources: [packages/ui/src/stores/useSessionFoldersStore.ts:11-18](), [packages/ui/src/components/session/sidebar/projects/SessionProjectScroller.tsx:3-32]()

---

## Session Pinning

Session pinning lets users "pin" sessions for quick access. Pinned sessions are tracked in `useSessionPinnedStore` (`[packages/ui/src/components/session/sidebar/sessionSidebarRowModel.ts:4]()`). Pinned sessions appear prominently in the sidebar, and pinning changes emit events through the `sessionEvents` event bus to synchronize UI state. Pinning persistence is integrated with active session tracking per project.

Sources: [packages/ui/src/stores/useSessionPinnedStore.ts:1-20](), [packages/ui/src/components/session/sidebar/sessionSidebarRowModel.ts:1-10]()

---

## `SessionDialogs` and `DirectoryExplorerDialog`

Interaction with sessions often requires modal dialogs:

- **SessionDialogs**: Implemented in `[packages/ui/src/components/session/SessionDialogs.tsx:55-84]()`, handling session deletion, worktree deletion confirmation, and operations like removing remote branches or running dirty checks on Git repositories (`[packages/ui/src/components/session/SessionDialogs.tsx:59-66]()`).
- **DirectoryExplorerDialog**: Implemented in `[packages/ui/src/components/session/DirectoryExplorerDialog.tsx:57-60]()`, allowing users to browse the file system to select project directories or worktree roots, normalize paths, and resolve home directory (`~`) expansions (`[packages/ui/src/components/session/DirectoryExplorerDialog.tsx:130-140]()`).

Sources: [packages/ui/src/components/session/SessionDialogs.tsx:55-84](), [packages/ui/src/components/session/DirectoryExplorerDialog.tsx:57-140]()

---

## The `sessionEvents` Event Bus

The `sessionEvents` bus (`[packages/ui/src/components/session/SessionSidebar.tsx:6-6]()`) is a cross-component event emitter that broadcasts session lifecycle events, such as session renames, selection changes, pinned updates, and worktree modifications, ensuring decoupled components remain synchronized without complex prop threading.

Sources: [packages/ui/src/components/session/SessionSidebar.tsx:6-7]()

---

## Project Knowledge, Scheduled Tasks, and Retention Settings

- **Project Knowledge Panel**: Integrates project-based knowledge management into sessions, offering notes, todos, and memory cards linked to session clusters.
- **Scheduled Tasks Dialogs**: Configure automated session-related tasks, such as recurring session runs and status checks.
- **Session Retention Settings**: Provide configurable lifecycle policies to archive or clean up sessions after inactivity or age limits.

For details on configuration options, see related settings modules.

Sources: [packages/ui/src/components/session/sidebar/DOCUMENTATION.md:9-10]()

---

## Git Worktree Integration

Git Worktree support aligns sessions with Git branches and worktrees using `worktreeManager`, `worktreeBootstrap`, and `sessionWorktreeMove` operations (`[packages/ui/src/lib/worktrees/worktreeManager.ts:1-33]()`).

For deeper technical details on worktrees, see [Git Worktree Integration](#3.3.1).

Sources: [packages/ui/src/lib/worktrees/worktreeManager.ts:1-33]()

---

# Related Subpages

- [Git Worktree Integration](#3.3.1) — Details on worktreeManager, bootstrap, and related dialogs.
- [Session and Message State](#4.1) — In-depth discussion of the session and message Zustand stores.

---

# Page: Git Worktree Integration

# Git Worktree Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/ElectronMiniChatApp.tsx](packages/ui/src/apps/ElectronMiniChatApp.tsx)
- [packages/ui/src/components/projects/SharedTrustConfirmDialog.choices.test.tsx](packages/ui/src/components/projects/SharedTrustConfirmDialog.choices.test.tsx)
- [packages/ui/src/components/projects/SharedTrustConfirmDialog.test.tsx](packages/ui/src/components/projects/SharedTrustConfirmDialog.test.tsx)
- [packages/ui/src/components/projects/SharedTrustConfirmDialog.tsx](packages/ui/src/components/projects/SharedTrustConfirmDialog.tsx)
- [packages/ui/src/components/session/NewWorktreeDialog.behavior.test.tsx](packages/ui/src/components/session/NewWorktreeDialog.behavior.test.tsx)
- [packages/ui/src/components/session/NewWorktreeDialog.tsx](packages/ui/src/components/session/NewWorktreeDialog.tsx)
- [packages/ui/src/components/session/project-context/useProjectTodoSend.ts](packages/ui/src/components/session/project-context/useProjectTodoSend.ts)
- [packages/ui/src/components/session/sidebar/sessionWorktreeMenu.test.ts](packages/ui/src/components/session/sidebar/sessionWorktreeMenu.test.ts)
- [packages/ui/src/components/session/sidebar/sessionWorktreeMenu.ts](packages/ui/src/components/session/sidebar/sessionWorktreeMenu.ts)
- [packages/ui/src/components/session/worktreeCreateKeyboard.ts](packages/ui/src/components/session/worktreeCreateKeyboard.ts)
- [packages/ui/src/components/views/git/BranchIntegrationSection.tsx](packages/ui/src/components/views/git/BranchIntegrationSection.tsx)
- [packages/ui/src/components/views/git/BranchSelector.tsx](packages/ui/src/components/views/git/BranchSelector.tsx)
- [packages/ui/src/components/views/git/ConflictDialog.tsx](packages/ui/src/components/views/git/ConflictDialog.tsx)
- [packages/ui/src/components/views/git/HistoryCommitRow.tsx](packages/ui/src/components/views/git/HistoryCommitRow.tsx)
- [packages/ui/src/components/views/git/HistorySection.tsx](packages/ui/src/components/views/git/HistorySection.tsx)
- [packages/ui/src/components/views/git/IntegrateCommitsSection.tsx](packages/ui/src/components/views/git/IntegrateCommitsSection.tsx)
- [packages/ui/src/hooks/useDetectedWorktreeRoot.ts](packages/ui/src/hooks/useDetectedWorktreeRoot.ts)
- [packages/ui/src/hooks/useWorktreeBootstrapPending.ts](packages/ui/src/hooks/useWorktreeBootstrapPending.ts)
- [packages/ui/src/lib/git/integrateWorktreeCommits.ts](packages/ui/src/lib/git/integrateWorktreeCommits.ts)
- [packages/ui/src/lib/sharedTrustConfirmation.test.ts](packages/ui/src/lib/sharedTrustConfirmation.test.ts)
- [packages/ui/src/lib/sharedTrustConfirmation.ts](packages/ui/src/lib/sharedTrustConfirmation.ts)
- [packages/ui/src/lib/worktreeSessionCreator.test.ts](packages/ui/src/lib/worktreeSessionCreator.test.ts)
- [packages/ui/src/lib/worktrees/sessionWorktreeMove.test.ts](packages/ui/src/lib/worktrees/sessionWorktreeMove.test.ts)
- [packages/ui/src/lib/worktrees/sessionWorktreeMove.ts](packages/ui/src/lib/worktrees/sessionWorktreeMove.ts)
- [packages/ui/src/lib/worktrees/worktreeBootstrap.test.ts](packages/ui/src/lib/worktrees/worktreeBootstrap.test.ts)
- [packages/ui/src/lib/worktrees/worktreeBootstrap.ts](packages/ui/src/lib/worktrees/worktreeBootstrap.ts)
- [packages/ui/src/lib/worktrees/worktreeManager.test.ts](packages/ui/src/lib/worktrees/worktreeManager.test.ts)
- [packages/ui/src/lib/worktrees/worktreeManager.ts](packages/ui/src/lib/worktrees/worktreeManager.ts)
- [packages/ui/src/lib/worktrees/worktreeSourceBranchPreference.test.ts](packages/ui/src/lib/worktrees/worktreeSourceBranchPreference.test.ts)
- [packages/ui/src/lib/worktrees/worktreeSourceBranchPreference.ts](packages/ui/src/lib/worktrees/worktreeSourceBranchPreference.ts)
- [packages/ui/src/lib/worktrees/worktreeStatus.test.ts](packages/ui/src/lib/worktrees/worktreeStatus.test.ts)
- [packages/ui/src/lib/worktrees/worktreeStatus.ts](packages/ui/src/lib/worktrees/worktreeStatus.ts)
- [packages/ui/src/sync/session-worktree-contract.test.js](packages/ui/src/sync/session-worktree-contract.test.js)
- [packages/ui/src/sync/session-worktree-contract.ts](packages/ui/src/sync/session-worktree-contract.ts)
- [packages/ui/src/types/worktree.ts](packages/ui/src/types/worktree.ts)

</details>



## Purpose and Scope

This page documents the Git worktree subsystem within the OpenChamber Shared UI Library (`packages/ui`). It details the implementation, data flow, and components responsible for managing Git worktrees—multiple checkout directories tied to Git branches—focusing on their lifecycle, session bindings, user interactions for worktree creation, movement, and integration with GitHub and Linear issue tracking.

It covers the core modules: `worktreeManager`, `worktreeBootstrap`, `worktreeStatus`, the session worktree move flow (`sessionWorktreeMove`), main UI dialogs (`NewWorktreeDialog`, `BranchSelector`), GitHub and Linear issue pickers, the `openchamberConfig` setup commands, and the `WorktreeSectionContent` settings panel.

---

## `worktreeManager` Module

Located in `packages/ui/src/lib/worktrees/worktreeManager.ts`, `worktreeManager` is the centerpiece that orchestrates all git worktree operations and metadata state management.

### Key Responsibilities
- Interfaces with the lower-level git APIs to create, validate, list, and remove worktrees `[packages/ui/src/lib/worktrees/worktreeManager.ts:7-24]()`.
- Maintains synchronized worktree metadata in the global session UI store (`useSessionUIStore`) to enable consistent UI representation `[packages/ui/src/lib/worktrees/worktreeManager.ts:25-27]()`.
- Tracks worktree lifecycle states such as `ready`, `missing`, and `pending` `[packages/ui/src/lib/worktrees/worktreeManager.ts:46-60]`.
- Exposes utility functions for worktree path normalization, name slugification, and branch name normalization `[packages/ui/src/lib/worktrees/worktreeManager.ts:61-104]()`.
- Provides state mutation helpers like `setStoredWorktreeStatus` to update worktree readiness across the store and to session attachments `[packages/ui/src/lib/worktrees/worktreeManager.ts:105-188]()`.

### Important Functions and Types

- `createWorktree(project: ProjectRef, args): Promise<WorktreeMetadata>`  
  Creates a new git worktree for a project according to specified arguments including branch name and worktree name.

- `removeProjectWorktree(project: ProjectRef, worktree: WorktreeMetadata, options): Promise<void>`  
  Removes a worktree directory and optionally deletes associated local and remote branches.

- `getLatestWorktreeMetadata(metadata: WorktreeMetadata): WorktreeMetadata`  
  Returns the freshest stored metadata for a given worktree path by matching normalized paths `[packages/ui/src/lib/worktrees/worktreeManager.ts:70-80]()`.

- `setStoredWorktreeStatus(directory: string, status: WorktreeMetadata['worktreeStatus']): void`  
  Updates the worktree status across the session UI store and session attachments to keep UI and session metadata consistent `[packages/ui/src/lib/worktrees/worktreeManager.ts:105-188]()`.

- Helper constants and type:
  - `ProjectRef` — Object holding project `id` and `path` `[packages/ui/src/lib/worktrees/worktreeManager.ts:62]()`.
  - `WorktreeMetadata` — Shared type describing worktree properties like path, branch, status, head state, etc `[packages/ui/src/types/worktree.ts]()`.

### Data Flow and Dependencies

`worktreeManager` depends on `gitApi` for Git operations, `worktreeBootstrap` for asynchronous worktree readiness tracking, `worktreeStatus` for project root and status resolution, and `openchamberConfig` for configuration parameters. It interacts heavily with session UI stores and session worktree stores for state synchronization.

Title: "Worktree Manager Dependencies and Data Flow"
```mermaid
graph TD
    WM["worktreeManager.ts"]
    GA["gitApi.ts"]
    WB["worktreeBootstrap.ts"]
    WS["worktreeStatus.ts"]
    OC["openchamberConfig.ts"]
    WSC["worktreeSessionCreator.ts"]
    WCR["worktreeCreate.ts"]
    NWD["NewWorktreeDialog.tsx"]
    WSCONT["WorktreeSectionContent.tsx"]

    WM --> GA
    WM --> WB
    WM --> WS
    WM --> OC
    WSC --> WM
    WSC --> WCR
    WCR --> WM
    NWD --> WM
    NWD --> WB
    NWD --> OC
    WSCONT --> WM
    WSCONT --> OC
```

Sources:  
[packages/ui/src/lib/worktrees/worktreeManager.ts:1-194](),  
[packages/ui/src/lib/worktrees/worktreeStatus.ts:1-50](),  
[packages/ui/src/lib/worktrees/worktreeBootstrap.ts:1-20]()

---

## `worktreeBootstrap` and `worktreeStatus` Subsystems

### `worktreeBootstrap`

Located in `packages/ui/src/lib/worktrees/worktreeBootstrap.ts`, this subsystem manages asynchronous tracking of worktree bootstrapping—monitoring when a newly created worktree is ready for use.

- Provides functions such as `waitForWorktreeBootstrap(directory)` that listen for backend signals indicating worktree readiness.
- Manages state transitions for worktree bootstraps (e.g., `pending`, `ready`, `error`).
- The `worktreeManager` leverages this to delay certain UI or session initialization until the worktree is fully operational.

### `worktreeStatus`

Located in `packages/ui/src/lib/worktrees/worktreeStatus.ts`, this module provides utilities for:

- Resolving the canonical project root directory associated with a worktree or session directory `[packages/ui/src/lib/worktrees/worktreeStatus.ts:88-127]()`.
- Determining the root branch for a repository (commonly `main` or `master`) used as a base for new branches or worktrees `[packages/ui/src/lib/worktrees/worktreeStatus.ts:129-156]()`.
- Providing cached resolution and invalidation APIs to keep project and branch data up-to-date `[packages/ui/src/lib/worktrees/worktreeStatus.ts:28-86]()`.

These utilities assist the creation and status reporting of worktrees to ensure consistency and correctness.

Sources:  
[packages/ui/src/lib/worktrees/worktreeStatus.ts:1-50](),  
[packages/ui/src/lib/worktrees/worktreeBootstrap.ts:1-20](),  
[packages/ui/src/lib/worktrees/worktreeManager.ts:10-15]()

---

## `sessionWorktreeMove` Subsystem

The `sessionWorktreeMove` flow facilitates relocating chat sessions between worktrees, an advanced operation ensuring sessions stay correctly bound across directories.

### Implementation Details

- Defined in `packages/ui/src/lib/worktrees/sessionWorktreeMove.ts`.
- Maintains Zustand store state with `pendingSessionIds` and `requestingSessionIds` tracking moves in progress.
- Validates that sessions are idle and the source is clean before allowing move.
- Moves sessions either to existing worktrees or creates new quick worktrees on demand.
- Implements robust rollback strategy to revert partial moves on failure.
- Displays user feedback through toast notifications on success/failure.
- Exports constants for standardized user messages such as `MOVE_SUCCESS` and `MOVE_FAILURE`.

### High-Level Flow

Title: "Session Worktree Move Sequence"
```mermaid
sequenceDiagram
    participant UI as "User Interaction"
    participant SWM as "sessionWorktreeMove.ts"
    participant WTM as "worktreeManager.ts"
    participant GS as "Git & Session Store"
    participant TS as "Toast System"

    UI->>SWM: Request session move for session S
    SWM->>GS: Validate session S is idle and directory is clean
    SWM->>WTM: Create or select quick worktree if needed
    SWM->>GS: Update session directory binding to new worktree
    SWM->>TS: Show success or failure toast notification
```

Sources:  
[packages/ui/src/lib/worktrees/sessionWorktreeMove.ts:1-159](),  
[packages/ui/src/lib/worktrees/sessionWorktreeMove.test.ts:1-172]()

---

## `openchamberConfig` Module

`openchamberConfig` (`packages/ui/src/lib/openchamberConfig.ts`) manages per-project configuration aspects relevant to worktrees.

### Features

- Stores and retrieves `setup-worktree` shell commands configured to run on a worktree during creation.
- Records whether to wait for setup command completion (`waitForWorktreeSetup`).
- Provides functions to get and save these commands from a project's configuration.
- Performs runtime variable substitution for these shell commands (e.g., environment variables) before execution.

The config values are integral to automating environment setup and ensuring that users' extensions or tooling are bootstrapped when worktrees are initialized.

Sources:  
[packages/ui/src/lib/openchamberConfig.ts:1-100](),  
[packages/ui/src/lib/worktrees/worktreeManager.ts:1-2]()

---

## Session Creation Flows: `worktreeSessionCreator`

This module (`packages/ui/src/lib/worktreeSessionCreator.ts`) offers higher-level utilities to create worktrees and open sessions bound to them.

### Responsibilities

- `createQuickWorktree(project, options)` creates a worktree with sensible defaults, including generating branched names and applying setup commands.
- Waits for the worktree to become ready before initializing the session state.
- Sets up initial agent/model selections for new sessions.
- Prevents concurrent conflicting creations by internal locking.

### Creation Sequence (Simplified)

Title: "Worktree Session Creator Lifecycle"
```mermaid
sequenceDiagram
    participant NewWD as "NewWorktreeDialog.tsx"
    participant WSC as "worktreeSessionCreator.ts"
    participant OCC as "openchamberConfig.ts"
    participant WM as "worktreeManager.ts"
    participant WB as "worktreeBootstrap.ts"
    participant SS as "useSessionUIStore"

    NewWD->>WSC: Start createWorktreeSessionForNewBranch()
    WSC->>OCC: Fetch setup-worktree commands
    WSC->>WM: Create worktree (async)
    WM-->>WSC: Returns pending WorktreeMetadata
    WSC->>WB: waitForWorktreeBootstrap(worktreePath)
    WB-->>WSC: Bootstrap ready signal
    WSC->>SS: Initialize new session metadata and runtime state
```

This flow is often triggered from UI dialogs when a user creates a new worktree and starts sessions bound to it.

Sources:  
[packages/ui/src/lib/worktreeSessionCreator.ts:28-172](),  
[packages/ui/src/components/session/NewWorktreeDialog.tsx:35-37](),  
[packages/ui/src/lib/worktrees/worktreeCreate.ts:1-50]()

---

## UI Components and Dialogs

### `NewWorktreeDialog` Component

- Path: `packages/ui/src/components/session/NewWorktreeDialog.tsx`
- React dialog component enabling users to create new worktrees bound to branches `[packages/ui/src/components/session/NewWorktreeDialog.tsx:126-131]()`.
- Supports two main modes:
  - Creating a new branch and worktree.
  - Selecting an existing branch to bind a new worktree.
- Includes complex features:
  - Linking GitHub Issues or Pull Requests to the worktree, adding rich session context.
  - Integration with Linear issue picker `[packages/ui/src/components/session/NewWorktreeDialog.tsx:139-140]()`.
  - Branch name normalization and sanitization `[packages/ui/src/components/session/NewWorktreeDialog.tsx:94-115]()`.
  - Validation logic for branch names and worktree names.
  - Coordinating with runtime API hooks, store state (projects, GitHub auth, etc) `[packages/ui/src/components/session/NewWorktreeDialog.tsx:133-149]()`.
  - Automatically awaiting worktree bootstrap before enabling session creation.
  - Optionally including pull request diffs during setup.
- Also uses custom keyboard handling from `worktreeCreateKeyboard` `[packages/ui/src/components/session/NewWorktreeDialog.tsx:33]()`.

### Dialog Component Dependency Graph

Title: "New Worktree Dialog Dependencies"
```mermaid
graph LR
    NWD["NewWorktreeDialog.tsx"]
    GID["GitHubIntegrationDialog.tsx"]
    LIP["LinearIssuePickerDialog.tsx"]
    WSC["worktreeSessionCreator.ts"]
    WM["worktreeManager.ts"]

    NWD --> GID
    NWD --> LIP
    NWD --> WSC
    WSC --> WM
```

Sources:  
[packages/ui/src/components/session/NewWorktreeDialog.tsx:1-878](),  
[packages/ui/src/lib/worktreeSessionCreator.ts:1-182]()

---

### `BranchSelector`

- `BranchSelector` (`packages/ui/src/components/views/git/BranchSelector.tsx`) provides a searchable picker UI for selecting source branches during new worktree creation and branch switching.
- Implements fuzzy branch ranking via `rankByQuery`.
- Supports listing local and remote branches with filtering and instant search.

Sources:  
[packages/ui/src/components/views/git/BranchSelector.tsx:1-200]()

---

### GitHub and Linear Issue Pickers

Integration dialogs and components allow linking issues and PRs to worktrees to provide rich context.

- **GitHubIntegrationDialog**: Main dialog for picking GitHub issues or PRs to attach to sessions.
- **GitHubIssuePickerDialog** (`packages/ui/src/components/session/GitHubIssuePickerDialog.tsx`):
  - Allows searching, selecting, and parsing issue numbers/URLs.
  - Fetches contextual JSON data representing issue and comments.
  - Can trigger creation of new sessions bound to GitHub issues.

- **GitHubPrPickerDialog**:
  - Similar to issue picker, but focused on PR selection.
  - Supports PR-specific data like diffs and branch upstream info.

- **LinearIssuePickerDialog**:
  - Provides Linear issue search and selection.
  - Builds linked issue metadata and triggers backend notifications on session creation.

These picker dialogs enrich sessions with issue tracking context, enhancing project traceability.

Sources:  
[packages/ui/src/components/session/GitHubIntegrationDialog.tsx:1-179](),  
[packages/ui/src/components/session/GitHubIssuePickerDialog.tsx:1-178](),  
[packages/ui/src/components/session/GitHubPrPickerDialog.tsx:1-186]()

---

## `WorktreeSectionContent` Settings Panel

- Located at `packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx`.
- Provides a project-level UI panel to configure worktree settings:
  - Editable text area for shell commands under `setup-worktree`.
  - Toggle to enable/disable waiting for setup command completion.
  - Displays current worktrees for the active project.
- Reads and writes project config using `openchamberConfig` APIs.
- Uses `listProjectWorktrees` from `worktreeManager` to list existing worktrees.

This panel allows advanced users to customize environment setup per project.

Sources:  
[packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx:1-212]()

---

## Worktree Deletion Flow

Deletion of worktrees is managed primarily in the session dialogs:

- `SessionDialogs.tsx` handles user confirmation dialogs for deleting either sessions or entire worktrees.
- Before removal:
  - Checks if the worktree is dirty or has uncommitted changes.
  - Options to delete local Git branch and remote branches.
- Calls `removeProjectWorktree` in `worktreeManager`, which:
  - Invokes `gitApi.git.worktree.remove` `[packages/ui/src/lib/worktrees/worktreeManager.ts:115-118]()`.
  - Optionally calls `deleteRemoteBranch` for remote cleanup `[packages/ui/src/lib/worktrees/worktreeManager.ts:8]()`.
- Updates UI stores and shows feedback toast notifications.

Title: "Worktree Deletion Sequence"
```mermaid
sequenceDiagram
    participant SD as "SessionDialogs.tsx"
    participant WM as "worktreeManager.ts"
    participant GA as "gitApi.ts"

    SD->>SD: Confirm delete worktree (check dirty)
    SD->>WM: Call removeProjectWorktree(...)
    WM->>GA: Delete remote branch if requested
    WM->>GA: Remove git worktree directory
    SD->>User: Toast success or failure message
```

Sources:  
[packages/ui/src/components/session/SessionDialogs.tsx:51-150](),  
[packages/ui/src/lib/worktrees/worktreeManager.ts:10-25]()

---

## Multi-Run Integration with Worktrees

- The `useMultiRunStore` manages orchestration of parallel AI model runs.
- Each parallel run gets a dedicated Git worktree and branch to isolate workspace state.
- Uses `createQuickWorktree` from `worktreeSessionCreator` for provisioning.
- Enforces naming conventions via branch slugification.
- Setup commands are executed for each worktree as configured per project.
- The Agent Manager UI allows users to configure and launch multi-run workflows with visual status.

Sources:  
[packages/ui/src/stores/useMultiRunStore.ts:1-220](),  
[packages/ui/src/components/multirun/MultiRunLauncher.tsx:85-184]()

---

## Summary: Code Entity Map

The following diagrams bridge natural language concepts to the key code entities handling Git worktree integration.

Title: "Natural Language to Code Entity Map for Worktrees"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NW_DIALOG["Worktree Creation UI"]
        WT_MANAGER["Worktree Logic / Manager"]
        CONFIG_STORE["Project Configuration"]
        SESS_DLG["Session Deletion & Cleanup"]
        MULTI_RUN["Parallel Execution (Multi-Run)"]
    end

    subgraph "CodeEntitySpace"
        NW_DIALOG --- NWD["NewWorktreeDialog.tsx"]
        NW_DIALOG --- BS["BranchSelector.tsx"]
        WT_MANAGER --- WM["worktreeManager.ts"]
        WT_MANAGER --- WS["worktreeStatus.ts"]
        CONFIG_STORE --- OCFG["openchamberConfig.ts"]
        SESS_DLG --- SD["SessionDialogs.tsx"]
        MULTI_RUN --- MRS["useMultiRunStore.ts"]
    end

    NWD --> WM
    WM --> GA["gitApi.ts"]
    WM --> USI["useSessionUIStore"]
    SD --> WM
    MRS --> WCR["worktreeCreate.ts"]
```

Title: "Worktree Lifecycle Code Architecture"
```mermaid
graph TD
    subgraph "Initialization and Setup"
        A[NewWorktreeDialog.tsx] --> B[worktreeSessionCreator.ts]
        B --> C[worktreeManager.ts]
        C --> D[worktreeBootstrap.ts]
    end
    subgraph "Configuration and Status"
        E[WorktreeSectionContent.tsx] --> F[openchamberConfig.ts]
        C --> G[worktreeStatus.ts]
    end
```

Sources:  
[packages/ui/src/lib/worktrees/worktreeManager.ts:1-194](),  
[packages/ui/src/lib/worktrees/worktreeBootstrap.ts:1-20](),  
[packages/ui/src/lib/worktrees/worktreeStatus.ts:1-50](),  
[packages/ui/src/lib/worktrees/sessionWorktreeMove.ts:1-159](),  
[packages/ui/src/lib/worktreeSessionCreator.ts:1-182](),  
[packages/ui/src/lib/openchamberConfig.ts:1-100](),  
[packages/ui/src/components/session/NewWorktreeDialog.tsx:1-878](),  
[packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx:1-212]()

---

## References

| Topic                          | File/Path and Description                                                    |
|-------------------------------|-----------------------------------------------------------------------------|
| Worktree metadata type          | [`packages/ui/src/types/worktree.ts`]()                                     |
| Core worktree manager           | [`packages/ui/src/lib/worktrees/worktreeManager.ts`]()                      |
| Worktree bootstrap/readiness   | [`packages/ui/src/lib/worktrees/worktreeBootstrap.ts`]()                    |
| Worktree root and branch status| [`packages/ui/src/lib/worktrees/worktreeStatus.ts`]()                       |
| Session move flow               | [`packages/ui/src/lib/worktrees/sessionWorktreeMove.ts`]()                  |
| Worktree session creator        | [`packages/ui/src/lib/worktreeSessionCreator.ts`]()                         |
| Project config for setup cmds   | [`packages/ui/src/lib/openchamberConfig.ts`]()                             |
| Worktree creation dialog UI     | [`packages/ui/src/components/session/NewWorktreeDialog.tsx`]()              |
| Branch selector UI              | [`packages/ui/src/components/views/git/BranchSelector.tsx`]()               |
| GitHub issue and PR pickers     | [`packages/ui/src/components/session/GitHubIssuePickerDialog.tsx`](), [`packages/ui/src/components/session/GitHubPrPickerDialog.tsx`]() |
| Worktree settings panel         | [`packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx`]() |
| Worktree deletion dialogs       | [`packages/ui/src/components/session/SessionDialogs.tsx`]()                 |
| MultiRun store and orchestration| [`packages/ui/src/stores/useMultiRunStore.ts`]()                           |

Sources:  
[packages/ui/src/lib/worktrees/worktreeManager.ts:1-194](),  
[packages/ui/src/lib/worktrees/worktreeBootstrap.ts:1-20](),  
[packages/ui/src/lib/worktrees/worktreeStatus.ts:1-50](),  
[packages/ui/src/lib/worktrees/sessionWorktreeMove.ts:1-159](),  
[packages/ui/src/lib/worktreeSessionCreator.ts:1-182](),  
[packages/ui/src/lib/openchamberConfig.ts:1-100](),  
[packages/ui/src/components/session/NewWorktreeDialog.tsx:1-878](),  
[packages/ui/src/components/session/GitHubIssuePickerDialog.tsx:1-178](),  
[packages/ui/src/components/session/GitHubPrPickerDialog.tsx:1-186](),  
[packages/ui/src/components/sections/openchamber/WorktreeSectionContent.tsx:1-212](),  
[packages/ui/src/components/session/SessionDialogs.tsx:1-150](),  
[packages/ui/src/stores/useMultiRunStore.ts:1-220]()

---

# Page: Git and Diff Views

# Git and Diff Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/MobileChangesSurface.test.tsx](packages/ui/src/apps/MobileChangesSurface.test.tsx)
- [packages/ui/src/apps/MobileChangesSurface.tsx](packages/ui/src/apps/MobileChangesSurface.tsx)
- [packages/ui/src/components/chat/components/LiveTurnActivity.test.tsx](packages/ui/src/components/chat/components/LiveTurnActivity.test.tsx)
- [packages/ui/src/components/chat/lib/turns/types.ts](packages/ui/src/components/chat/lib/turns/types.ts)
- [packages/ui/src/components/chat/message/renderCompare.test.ts](packages/ui/src/components/chat/message/renderCompare.test.ts)
- [packages/ui/src/components/chat/message/renderCompare.ts](packages/ui/src/components/chat/message/renderCompare.ts)
- [packages/ui/src/components/ui/CodeMirrorEditor.tsx](packages/ui/src/components/ui/CodeMirrorEditor.tsx)
- [packages/ui/src/components/views/DOCUMENTATION.md](packages/ui/src/components/views/DOCUMENTATION.md)
- [packages/ui/src/components/views/DiffView.tsx](packages/ui/src/components/views/DiffView.tsx)
- [packages/ui/src/components/views/GitView.tsx](packages/ui/src/components/views/GitView.tsx)
- [packages/ui/src/components/views/PierreDiffViewer.tsx](packages/ui/src/components/views/PierreDiffViewer.tsx)
- [packages/ui/src/components/views/PlanView.tsx](packages/ui/src/components/views/PlanView.tsx)
- [packages/ui/src/components/views/git/GitHeader.tsx](packages/ui/src/components/views/git/GitHeader.tsx)
- [packages/ui/src/components/views/git/PullRequestSection.tsx](packages/ui/src/components/views/git/PullRequestSection.tsx)
- [packages/ui/src/components/views/git/SyncActions.test.tsx](packages/ui/src/components/views/git/SyncActions.test.tsx)
- [packages/ui/src/components/views/git/SyncActions.tsx](packages/ui/src/components/views/git/SyncActions.tsx)
- [packages/ui/src/components/views/turnSnapshotDiff.ts](packages/ui/src/components/views/turnSnapshotDiff.ts)
- [packages/ui/src/components/views/walkthrough/WalkthroughView.tsx](packages/ui/src/components/views/walkthrough/WalkthroughView.tsx)
- [packages/ui/src/contexts/DiffWorkerProvider.tsx](packages/ui/src/contexts/DiffWorkerProvider.tsx)
- [packages/ui/src/hooks/useNestedGitDirectory.ts](packages/ui/src/hooks/useNestedGitDirectory.ts)
- [packages/ui/src/lib/chunkLoadRecovery.test.ts](packages/ui/src/lib/chunkLoadRecovery.test.ts)
- [packages/ui/src/lib/chunkLoadRecovery.ts](packages/ui/src/lib/chunkLoadRecovery.ts)
- [packages/ui/src/lib/codemirror/flexokiTheme.ts](packages/ui/src/lib/codemirror/flexokiTheme.ts)
- [packages/ui/src/lib/gitApi.ts](packages/ui/src/lib/gitApi.ts)
- [packages/ui/src/lib/gitApiHttp.test.ts](packages/ui/src/lib/gitApiHttp.test.ts)
- [packages/ui/src/lib/gitApiHttp.ts](packages/ui/src/lib/gitApiHttp.ts)
- [packages/ui/src/lib/nestedRepositories.test.ts](packages/ui/src/lib/nestedRepositories.test.ts)
- [packages/ui/src/lib/nestedRepositories.ts](packages/ui/src/lib/nestedRepositories.ts)
- [packages/ui/src/lib/trackedItems/model.ts](packages/ui/src/lib/trackedItems/model.ts)
- [packages/ui/src/stores/useGitHubPrStatusStore.test.ts](packages/ui/src/stores/useGitHubPrStatusStore.test.ts)
- [packages/ui/src/stores/useGitHubPrStatusStore.ts](packages/ui/src/stores/useGitHubPrStatusStore.ts)
- [packages/ui/src/stores/useGitStore.test.ts](packages/ui/src/stores/useGitStore.test.ts)
- [packages/ui/src/stores/useGitStore.ts](packages/ui/src/stores/useGitStore.ts)
- [packages/ui/src/sync/__tests__/sync-context-child-discovery.test.tsx](packages/ui/src/sync/__tests__/sync-context-child-discovery.test.tsx)
- [packages/ui/src/types/bun-test.d.ts](packages/ui/src/types/bun-test.d.ts)
- [packages/vscode/src/bridge-git-runtime.test.js](packages/vscode/src/bridge-git-runtime.test.js)
- [packages/vscode/src/bridge-git-runtime.ts](packages/vscode/src/bridge-git-runtime.ts)
- [packages/vscode/src/gitService.ts](packages/vscode/src/gitService.ts)
- [packages/vscode/src/settings-files.test.ts](packages/vscode/src/settings-files.test.ts)
- [packages/vscode/webview/api/git.ts](packages/vscode/webview/api/git.ts)
- [packages/web/server/lib/git/DOCUMENTATION.md](packages/web/server/lib/git/DOCUMENTATION.md)
- [packages/web/server/lib/git/routes.js](packages/web/server/lib/git/routes.js)
- [packages/web/server/lib/git/routes.test.js](packages/web/server/lib/git/routes.test.js)
- [packages/web/server/lib/git/service.js](packages/web/server/lib/git/service.js)
- [packages/web/server/lib/git/service.test.js](packages/web/server/lib/git/service.test.js)
- [packages/web/server/lib/github/DOCUMENTATION.md](packages/web/server/lib/github/DOCUMENTATION.md)
- [packages/web/server/lib/github/auth.js](packages/web/server/lib/github/auth.js)
- [packages/web/server/lib/github/auth.test.js](packages/web/server/lib/github/auth.test.js)
- [packages/web/server/lib/github/index.js](packages/web/server/lib/github/index.js)
- [packages/web/server/lib/github/octokit.js](packages/web/server/lib/github/octokit.js)
- [packages/web/server/lib/github/octokit.test.js](packages/web/server/lib/github/octokit.test.js)
- [packages/web/server/lib/github/pr-status.js](packages/web/server/lib/github/pr-status.js)
- [packages/web/server/lib/github/pr-status.test.js](packages/web/server/lib/github/pr-status.test.js)
- [packages/web/server/lib/github/pr-summaries.js](packages/web/server/lib/github/pr-summaries.js)
- [packages/web/server/lib/github/pr-summaries.test.js](packages/web/server/lib/github/pr-summaries.test.js)
- [packages/web/server/lib/github/rate-limit.js](packages/web/server/lib/github/rate-limit.js)
- [packages/web/server/lib/github/routes.auth.test.js](packages/web/server/lib/github/routes.auth.test.js)
- [packages/web/server/lib/github/routes.js](packages/web/server/lib/github/routes.js)
- [packages/web/server/lib/github/routes.mutations.test.js](packages/web/server/lib/github/routes.mutations.test.js)
- [packages/web/server/lib/github/routes.test.js](packages/web/server/lib/github/routes.test.js)
- [packages/web/server/lib/source-control/auth-storage.js](packages/web/server/lib/source-control/auth-storage.js)
- [packages/web/server/lib/source-control/auth-storage.test.js](packages/web/server/lib/source-control/auth-storage.test.js)
- [packages/web/src/api/git.ts](packages/web/src/api/git.ts)

</details>



This leaf page documents the Git workflow panel (`GitView`) and the file diff viewer (`DiffView`) in the shared UI library (`packages/ui`), along with the underlying state store (`useGitStore`), API abstraction layers (`gitApi.ts`, `gitApiHttp.ts`), the server-side git service (`packages/web/server/lib/git/service.js`), the VS Code git runtime extension bridge (`packages/vscode/gitService.ts`), the diff rendering worker system (`DiffWorkerProvider`), and the Walkthrough View (`WalkthroughView`).

---

## Component Architecture and Code Entity Mapping

The following diagram bridges natural language feature names to their concrete code entities within the monorepo structure:

```mermaid
flowchart TD
  subgraph NL ["Feature Space"]
    GV["Git Workflow Panel"]
    SVC["Server Git Execution"]
    DV["Diff Rendering Engine"]
    PRS["Pull Request Management"]
  end

  subgraph CE ["Code Entity Space"]
    GVT["GitView.tsx"]
    CS["CommitSection.tsx"]
    GIT_SVC["service.js (Express Server)"]
    API_ABS["gitApi.ts"]
    API_HTTP["gitApiHttp.ts"]
    DVW["DiffView.tsx"]
    PDV["PierreDiffViewer.tsx"]
    DWP["DiffWorkerProvider.tsx"]
    PR_SECTION["PullRequestSection.tsx & PullRequestView.tsx"]
  end

  GV --> GVT
  GVT --> CS

  SVC --> API_ABS --> API_HTTP --> GIT_SVC

  DV --> DVW --> PDV
  PDV --> DWP

  PRS --> PR_SECTION

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:  
[packages/ui/src/components/views/GitView.tsx:48-64](),  
[packages/web/server/lib/git/service.js:1-201](),  
[packages/ui/src/lib/gitApi.ts:1-171](),  
[packages/ui/src/lib/gitApiHttp.ts:1-157](),  
[packages/ui/src/components/views/DiffView.tsx:1-147](),  
[packages/ui/src/components/views/PierreDiffViewer.tsx:1-212](),  
[packages/ui/src/contexts/DiffWorkerProvider.tsx:1-40](),  
[packages/ui/src/components/views/git/PullRequestSection.tsx:1-152]()

---

## GitView and Lifecycle Tabs

The `GitView` component (`packages/ui/src/components/views/GitView.tsx`) is the primary UI panel for Git repository management in OpenChamber. It orchestrates repository state, branch management, commit workflows, pull request integration, and history navigation through a tabbed interface.

### Directory Resolution and Tabs

- Uses `useEffectiveDirectory()` (hook) to determine the current relevant git directory, resolving nested repositories if they exist [packages/ui/src/components/views/GitView.tsx:9]().
- Maintains tab selection state persistently via `useSessionUIStore`. Tabs include:
  - `commit`
  - `branch`
  - `pr` (pull request)
  - `history`
- The tab state is saved in localStorage to remain consistent across reloads.

### Tab Responsibilities

| Tab Key  | Component / File                   | Description                                                  |
| -------- | -------------------------------- | ------------------------------------------------------------|
| commit   | `CommitSection.tsx`               | Commit staging, building and editing commit messages, AI highlights and gitmoji matching. |
| branch   | `BranchIntegrationSection.tsx`   | Branch selection, checkout, merges, rebases, status banners, operation logs. |
| pr       | `PullRequestSection.tsx`          | Pull request lifecycle management, description generation, CI checks, remote selection. |
| history  | `HistorySection.tsx`             | Commit graph and history browsing.                           |

### Commit Highlights and Gitmoji Matching

- AI-powered commit message suggestion is integrated via `generateCommitMessage` [packages/ui/src/lib/gitApi.ts:89]().
- The `matchGitmojiFromSubject` helper parses commit subject lines to map keywords to emoji (e.g., "feat:" → `:sparkles:`).
- A per-directory-per-session LRU cache stores commit snapshot drafts to improve UX.
- The cache is maintained by `rememberSnapshot(key, snapshot)` that promotes most recent snapshots and evicts oldest to maintain capacity.

### Miscellaneous

- Path normalization is performed to unify Windows-style and POSIX paths using utilities defined in the codebase [packages/ui/src/components/views/GitView.tsx:13]().
- The GitView synchronizes its internal state with `useGitStore` and commit history polling [packages/ui/src/components/views/GitView.tsx:15-23]().

Sources:  
[packages/ui/src/components/views/GitView.tsx:75-183](),  
[packages/ui/src/lib/gitApi.ts:64-80](),  
[packages/ui/src/components/views/git/CommitSection.tsx:1-187]()

---

## Server-Side Git Service and Client Abstraction

OpenChamber employs a layered architecture for Git operations, supporting web, desktop, VS Code, and mobile clients with backends executing Git commands via the server or native runtime APIs.

### Runtime Architectural Sequence for Git Operations

```mermaid
sequenceDiagram
    participant UI as "GitView / useGitStore"
    participant API as "gitApi.ts"
    participant HTTP as "gitApiHttp.ts"
    participant Server as "service.js (Express Server)"
    participant Git as "simple-git / child_process"

    UI->>API: "getGitStatus(directory)"
    alt Native Runtime (VSCode/Desktop)
        API->>API: "getRegisteredRuntimeAPIs().git.getGitStatus(directory)"
    else Web Runtime
        API->>HTTP: "REST API call"
        HTTP->>Server: "/api/git/status endpoint"
        Server->>Git: "execute git commands"
        Git-->>Server: "return results"
        Server-->>HTTP: "JSON Response"
        HTTP-->>API: "parsed GitStatus"
    end
    API-->>UI: "GitStatus result"
```

### Server Git Service (`service.js`)

- Implements core Git operations leveraging `simple-git` and direct child process calls [packages/web/server/lib/git/service.js:1-8]().
- Handles repository detection, status/diff queries, branch and worktree operations, commit staging, unstaging, and hunk application [packages/web/server/lib/git/service.test.js:30-80]().
- Maintains worktree bootstrap state with phases (`pending`, `ready`, `failed`), keyed by directory paths [packages/web/server/lib/git/service.js:33-50]().
- Supports concurrency control with active task tracking and locking mechanisms [packages/web/server/lib/git/service.js:115-135]().
- Includes logic for normalization, environment sanitization (e.g., stripping AppImage launcher env), and SSH authentication socket resolution [packages/web/server/lib/git/service.js:3]().

### VS Code Git Service (`gitService.ts`)

- Integrates with VS Code's native Git extension API to perform repository operations [packages/vscode/src/gitService.ts:1-20]().
- Implements additional direct git commands (via child_process) for advanced workflows such as worktree bootstrap and SSH socket detection [packages/vscode/src/gitService.ts:10-15]().
- Tracks worktree bootstrap states using similar constants and approaches as the server [packages/vscode/src/gitService.ts:24-42]().
- Applies retry logic on Git index locks and manages async bootstrap progress [packages/vscode/src/gitService.ts:91-120]().

Sources:  
[packages/web/server/lib/git/service.js:1-201](),  
[packages/web/server/lib/git/DOCUMENTATION.md:1-44](),  
[packages/vscode/src/gitService.ts:1-130]()

---

## useGitStore, Polling, and Diff Caching

The `useGitStore` Zustand store maintains Git repository state and synchronizes it with backends or native runtime Git APIs.

### Store Features

- Holds a map of directory paths to their Git states, encompassing:
  - `isGitRepo`
  - `status` (file status, staged/unstaged)
  - `branches`
  - `log` (commit history)
  - `identity` summaries (local/global user.name/user.email)
  - `diffCache` for file diffs
- Tracks timestamps for last data fetches and stale thresholds to control polling frequency:
  - Status stale at 5000 ms
  - Branch info stale at 30000 ms
  - Identity stale at 60000 ms
- Supports optimistic UI updates for staging/unstaging files to improve responsiveness.
- Implements a capped diff cache to limit memory consumption:
  - Max entries: 30 per directory
  - Max total cache size: 20MB
- Manages nested repository discovery for directories that contain multiple separate repos:
  - Stores discovered nested repos in `nestedReposByRoot`
  - Tracks user's selected nested repo for a root directory in `nestedRepoSelection`
- Listens to invalidation signals to refresh stale data reactively.

Sources:  
[packages/ui/src/stores/useGitStore.ts:1-80](),  
[packages/ui/src/lib/gitApiHttp.ts:10-150](),  
[packages/ui/src/components/views/GitView.tsx:20-70]()

---

## PullRequestSection and PullRequestView

The `PullRequestSection` component (`packages/ui/src/components/views/git/PullRequestSection.tsx`) provides UI support for managing GitHub Pull Requests within the GitView tab system.

### Features and Behaviors

- Periodically refreshes PR check statuses to display live CI information [packages/ui/src/components/views/git/PullRequestSection.tsx:28-36]().
- Converts PR state to visual categories (`draft`, `open`, `blocked`, `merged`, `closed`) with corresponding UI colors [packages/ui/src/components/views/git/PullRequestSection.tsx:44-64]().
- Generates pull request descriptions using `generatePullRequestDescription` helper [packages/ui/src/components/views/git/PullRequestSection.tsx:10]().
- Supports selection of merge methods: `merge`, `squash`, `rebase`.
- Integrates with GitHub authentication state and linked issue session persistence [packages/ui/src/components/views/git/PullRequestSection.tsx:20-30]().
- Displays remote selections and base branch options with fallback handling.
- Provides UI affordances for creating, opening, and managing PRs seamlessly from the Git panel.

Sources:  
[packages/ui/src/components/views/git/PullRequestSection.tsx:1-152](),  
[packages/ui/src/components/views/PullRequestView.tsx:1-150]()

---

## DiffView and PierreDiffViewer

The `DiffView` component (`packages/ui/src/components/views/DiffView.tsx`) renders file diffs in various Git contexts such as branch comparisons, commit diffs, and pull requests.

### DiffView Features

- Supports diff scope switching (all files, staged, unstaged, commit, branch, PR) [packages/ui/src/components/views/DiffView.tsx:3-8]().
- Provides nested repository selection to correctly show diffs when multiple repos exist inside a top-level directory [packages/ui/src/components/views/DiffView.tsx:10-11]().
- Adaptive viewing modes with a limit on concurrent expanded diffs in stacked mode to optimize performance [packages/ui/src/components/views/DiffView.tsx:100-107]().
- Gracefully handles binary files with a fallback placeholder.
- Includes UI elements for selecting commit comparisons, pull request comparisons, and branch comparisons [packages/ui/src/components/views/DiffView.tsx:4-8]().

### PierreDiffViewer

- Uses the `@pierre/diffs` library for virtualized, performant side-by-side or inline diff rendering [packages/ui/src/components/views/PierreDiffViewer.tsx:6-19]().
- Provides syntax highlighting (via Shiki themes), inline commenting, and hunk actions (apply, stage, revert) [packages/ui/src/components/views/PierreDiffViewer.tsx:22-34]().
- Detects and limits expensive highlighting on large files (>500KB) [packages/ui/src/components/views/PierreDiffViewer.tsx:81-82]().
- Allows partial diffs to be expanded via context expansions, requesting full-file diffs on demand [packages/ui/src/components/views/PierreDiffViewer.tsx:53-56]().
- Supports overlays for comments and interactive features [packages/ui/src/components/views/PierreDiffViewer.tsx:24-27]().

### DiffWorkerProvider

- Manages a pool of web workers dedicated to parsing and diffing file contents off the main thread [packages/ui/src/contexts/DiffWorkerProvider.tsx:1-40]().
- Coordinates requests and caching of parsed diff data.
- Improves responsiveness and UI smoothness of diff operations.

```mermaid
flowchart TD
    DV["DiffView.tsx"]
    PDV["PierreDiffViewer.tsx"]
    DWP["DiffWorkerProvider.tsx"]
    PDIFF["@pierre/diffs VirtualizedFileDiff"]
    SHIKI["Shiki Highlight Themes"]

    DV --> PDV
    PDV --> PDIFF
    PDV --> DWP
    PDV --> SHIKI
```

Sources:  
[packages/ui/src/components/views/DiffView.tsx:50-140](),  
[packages/ui/src/components/views/PierreDiffViewer.tsx:10-212](),  
[packages/ui/src/contexts/DiffWorkerProvider.tsx:1-40]()

---

## Integration and Advanced Git Dialogs

### IntegrateCommitsSection

- Part of GitView’s suite for managing commit integration workflows like merge and rebase [packages/ui/src/components/views/GitView.tsx:58]().
- Uses hooks such as `useDetectedWorktreeMetadata()` to assess current integration state.
- Provides UI elements like dropdowns and command palettes to orchestrate integration commands.
- Displays error banners and progress messages as needed during commit integration.

### Stash and Conflict Dialogs

- **StashesDialog** and **StashDialog** components handle listing, creating, applying, and popping Git stashes [packages/ui/src/components/views/GitView.tsx:61-67]().
- Confirmational modals ensure safe stash manipulation.
- **ConflictDialog** assists users in resolving merge conflicts by showing blocking reasons, conflict details, and recovery suggestions [packages/ui/src/components/views/GitView.tsx:66]().
- These dialogs integrate tightly with the active Git state in `useGitStore`.

### Nested Repository Resolution

- The `NestedRepoPicker` component supports selecting from multiple nested Git repositories inside a single workspace root [packages/ui/src/components/views/GitView.tsx:26]().
- Enables clean state management of selected repo per root directory.
- Prevents confusion when multiple git directories exist (e.g., when using nested git worktrees or submodules).

Sources:  
[packages/ui/src/components/views/GitView.tsx:45-64](),  
[packages/ui/src/components/views/git/IntegrateCommitsSection.tsx:1-70](),  
[packages/ui/src/components/views/git/StashesDialog.tsx:1-70](),  
[packages/ui/src/components/views/git/ConflictDialog.tsx:1-40](),  
[packages/ui/src/components/views/git/NestedRepoPicker.tsx:1-20]()

---

## Walkthrough View

The Walkthrough View (`WalkthroughView`) provides an AI-guided, interactive tutorial experience overlaying git diffs and commits to assist users in learning or auditing code changes.

- Uses `useWalkthroughStore` to maintain state and progress [packages/ui/src/components/views/walkthrough/WalkthroughView.tsx:1-45]().
- Includes blockers to halt progress until required user interactions are completed, such as resolving flagged diffs or commits.
- Hooks into the DOM via the CSS class `WALKTHROUGH_ACTION_CLASS` to enable click and selection handling for walkthrough steps [packages/ui/src/components/views/walkthrough/walkthroughAction.ts:1-14]().
- Tightly integrated with `DiffView` and `PierreDiffViewer` to highlight relevant diffs during tutorial steps [packages/ui/src/components/views/DiffView.tsx:75-76]().
- Facilitates onboarding and deep reviews inside the Git interface.

Sources:  
[packages/ui/src/components/views/walkthrough/WalkthroughView.tsx:1-45](),  
[packages/ui/src/components/views/DiffView.tsx:48-51](),  
[packages/ui/src/components/views/walkthrough/walkthroughAction.ts:1-14]()

---

## Summary Table of Core Components

| Concept                     | Code Entity / File                                | Role Description                                            |
|----------------------------|--------------------------------------------------|-------------------------------------------------------------|
| GitView Panel               | `GitView.tsx`                                    | Main UI tab control for Git operations                      |
| Commit Section             | `CommitSection.tsx`                              | Commit message generation, staging, commit execution         |
| Branch Integration         | `BranchIntegrationSection.tsx`                   | Branch selection, merges, rebases, operation logs            |
| Pull Request Section        | `PullRequestSection.tsx`                         | PR management, CI checks, merge strategies                    |
| Underlying Git API          | `gitApi.ts`                                      | Client-side Git API abstraction                              |
| HTTP Adapter               | `gitApiHttp.ts`                                  | REST interface to backend Git service                        |
| Server Git Service         | `service.js`                                     | Server-side git commands and logic                           |
| VS Code Git Bridge          | `gitService.ts`                                  | VS Code extension Git runtime bridge                        |
| DiffView                  | `DiffView.tsx`                                   | File diff listing and UI controls                            |
| PierreDiffViewer          | `PierreDiffViewer.tsx`                           | Virtualized, performant diff rendering                      |
| DiffWorkerProvider        | `DiffWorkerProvider.tsx`                         | Web worker pool for background diff parsing                 |
| Integrate Commits Section | `IntegrateCommitsSection.tsx`                    | Commit integration workflows UI                              |
| Stash and Conflict Dialogs | `StashesDialog.tsx`, `ConflictDialog.tsx`       | Modals for stash management and merge conflicts             |
| Nested Repo Resolver      | `NestedRepoPicker.tsx`                           | Nested repository selection UI                               |
| Walkthrough View          | `WalkthroughView.tsx`                            | AI-guided tutorial and stepper over Git diffs               |

Sources: Compiled from above citations

---

# Page: File Browser

# File Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/MobileFilesSurface.tsx](packages/ui/src/apps/MobileFilesSurface.tsx)
- [packages/ui/src/components/chat/fileReferenceStat.test.ts](packages/ui/src/components/chat/fileReferenceStat.test.ts)
- [packages/ui/src/components/chat/fileReferenceStat.ts](packages/ui/src/components/chat/fileReferenceStat.ts)
- [packages/ui/src/components/layout/SidebarFilesTree.tsx](packages/ui/src/components/layout/SidebarFilesTree.tsx)
- [packages/ui/src/components/views/FilesView.tsx](packages/ui/src/components/views/FilesView.tsx)
- [packages/ui/src/components/views/fileStatChange.test.ts](packages/ui/src/components/views/fileStatChange.test.ts)
- [packages/ui/src/components/views/fileStatChange.ts](packages/ui/src/components/views/fileStatChange.ts)
- [packages/ui/src/components/views/files/DOCUMENTATION.md](packages/ui/src/components/views/files/DOCUMENTATION.md)
- [packages/ui/src/components/views/files/previews/ImageArtifact.tsx](packages/ui/src/components/views/files/previews/ImageArtifact.tsx)
- [packages/ui/src/lib/contextFileOpenGuard.test.ts](packages/ui/src/lib/contextFileOpenGuard.test.ts)
- [packages/ui/src/lib/contextFileOpenGuard.ts](packages/ui/src/lib/contextFileOpenGuard.ts)
- [packages/ui/src/lib/i18n/messages/file-artifacts.i18n.ts](packages/ui/src/lib/i18n/messages/file-artifacts.i18n.ts)
- [packages/ui/src/stores/useFilesViewTabsStore.test.ts](packages/ui/src/stores/useFilesViewTabsStore.test.ts)
- [packages/ui/src/stores/useFilesViewTabsStore.ts](packages/ui/src/stores/useFilesViewTabsStore.ts)
- [packages/ui/src/stores/useFilesViewTabsStore.windows.test.ts](packages/ui/src/stores/useFilesViewTabsStore.windows.test.ts)
- [packages/vscode/src/bridge-fs-helpers-runtime.test.ts](packages/vscode/src/bridge-fs-helpers-runtime.test.ts)
- [packages/vscode/src/bridge-fs-helpers-runtime.ts](packages/vscode/src/bridge-fs-helpers-runtime.ts)
- [packages/vscode/src/bridge-fs-runtime.test.js](packages/vscode/src/bridge-fs-runtime.test.js)
- [packages/vscode/src/bridge-fs-runtime.ts](packages/vscode/src/bridge-fs-runtime.ts)
- [packages/vscode/src/bridge-git-process-runtime.test.ts](packages/vscode/src/bridge-git-process-runtime.test.ts)
- [packages/vscode/src/bridge-git-process-runtime.ts](packages/vscode/src/bridge-git-process-runtime.ts)
- [packages/vscode/src/managed-opencode-process.test.ts](packages/vscode/src/managed-opencode-process.test.ts)
- [packages/vscode/src/managed-opencode-process.ts](packages/vscode/src/managed-opencode-process.ts)
- [packages/vscode/src/owned-process.test.ts](packages/vscode/src/owned-process.test.ts)
- [packages/vscode/src/owned-process.ts](packages/vscode/src/owned-process.ts)
- [packages/vscode/webview/api/files.ts](packages/vscode/webview/api/files.ts)
- [packages/web/server/lib/fs/DOCUMENTATION.md](packages/web/server/lib/fs/DOCUMENTATION.md)
- [packages/web/server/lib/fs/routes.js](packages/web/server/lib/fs/routes.js)
- [packages/web/server/lib/fs/routes.test.js](packages/web/server/lib/fs/routes.test.js)
- [packages/web/server/lib/fs/search.js](packages/web/server/lib/fs/search.js)
- [packages/web/server/lib/fs/search.test.js](packages/web/server/lib/fs/search.test.js)
- [packages/web/src/api/files.test.ts](packages/web/src/api/files.test.ts)
- [packages/web/src/api/files.ts](packages/web/src/api/files.ts)

</details>



## Purpose and Scope

This page documents the file browser subsystem within the shared UI library (`packages/ui`) and its related backend implementations (`packages/web/server/lib/fs/routes.js`). The documentation covers:

- React components for directory navigation and file editing (`FilesView`, `SidebarFilesTree`) [packages/ui/src/components/views/FilesView.tsx:1-120](), [packages/ui/src/components/layout/SidebarFilesTree.tsx:1-120]().
- File content caching and polling mechanisms to detect external file modifications [packages/ui/src/components/views/FilesView.tsx:36-38]().
- Integration with `CodeMirrorEditor` for text editing with advanced features [packages/ui/src/components/views/FilesView.tsx:29-29]().
- Specialized views such as `PlanView` for markdown project plans and `DiagramEditor` for XML diagrams [packages/ui/src/components/views/FilesView.tsx:70-70]().
- State management with `useFilesViewTabsStore` for tabs and expanded folder paths [packages/ui/src/stores/useFilesViewTabsStore.ts:8-37]().
- Server filesystem API routes registered via `registerFsRoutes` [packages/web/server/lib/fs/routes.js:11-13]() and `DOCUMENTATION.md` [packages/web/server/lib/fs/DOCUMENTATION.md:12-52]().
- Inline commenting on files with contextual UI widgets [packages/ui/src/components/views/FilesView.tsx:106-106]().
- File open size guards (`LARGE_FILE_CHAR_THRESHOLD`) and binary detection (`isBinaryFile`) [packages/ui/src/components/views/FilesView.tsx:62-64]().
- Drag-to-upload support for file additions via the sidebar tree [packages/ui/src/components/layout/SidebarFilesTree.tsx:48-48]().

---

## Component Architecture

The file browser consists mainly of two UI components that share tab state management:

- **`FilesView`**: A full-panel file browser combining file tree navigation, multi-file editor tabs, file previews, and inline commenting capabilities [packages/ui/src/components/views/FilesView.tsx:1-120]().
- **`SidebarFilesTree`**: A sidebar file tree navigator focusing on directory expansion, file selection, git status integration, file filtering, and drag-and-drop upload [packages/ui/src/components/layout/SidebarFilesTree.tsx:1-120]().

Both utilize **`CodeMirrorEditor`** as the core text/code editing component [packages/ui/src/components/views/FilesView.tsx:29-29](). The **`PlanView`** component and **`DiagramEditor`** provide specialized file views [packages/ui/src/components/views/FilesView.tsx:70-70](). Tab and expanded folder state is maintained by **`useFilesViewTabsStore`** [packages/ui/src/stores/useFilesViewTabsStore.ts:8-37]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Full Panel File Management"]
        NL2["Sidebar Navigation and Tree"]
        NL3["Text and Code Editing"]
        NL4["Project Planning and Diagrams"]
    end

    subgraph "Code Entity Space"
        CE1["FilesView"]
        CE2["SidebarFilesTree"]
        CE3["CodeMirrorEditor"]
        CE4["PlanView"]
        CE5["DiagramEditor"]
        CE6["useFilesViewTabsStore"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL4 --> CE5
    CE1 --> CE6
    CE2 --> CE6
```
Sources: [packages/ui/src/components/views/FilesView.tsx:1-120](), [packages/ui/src/components/layout/SidebarFilesTree.tsx:1-120](), [packages/ui/src/components/ui/CodeMirrorEditor.tsx:1-1()]()

| Component / Store        | File Path                                  | Role                                                   |
|-------------------------|--------------------------------------------|--------------------------------------------------------|
| `FilesView`             | `packages/ui/src/components/views/FilesView.tsx`              | Full-panel file browser, editor, preview, and inline comments.   |
| `SidebarFilesTree`      | `packages/ui/src/components/layout/SidebarFilesTree.tsx`       | Sidebar file tree with git status, search, and drag-upload.        |
| `CodeMirrorEditor`      | `packages/ui/src/components/ui/CodeMirrorEditor.tsx`            | CodeMirror 6 wrapper with search, Vim support, block widgets.       |
| `PlanView`              | `packages/ui/src/components/views/PlanView.tsx`                 | Markdown-based project plan editor with AI workflow integration.     |
| `DiagramEditor`         | `packages/ui/src/components/diagram/index.tsx`                  | draw.io XML diagram editor integration.                            |
| `useFilesViewTabsStore` | `packages/ui/src/stores/useFilesViewTabsStore.ts`               | Zustand store for managing open files, expanded directories, and selection per runtime root. |

Sources: [packages/ui/src/components/views/FilesView.tsx:1-120](), [packages/ui/src/components/layout/SidebarFilesTree.tsx:1-120](), [packages/ui/src/stores/useFilesViewTabsStore.ts:8-37]()

---

## FilesView, Content Caching, and File Polling

### FilesView Component

`FilesView` is the comprehensive file browser displayed as a main panel. It integrates multiple capabilities:

- **Tabbed Multi-file Editing:** Supports opening multiple files in tabs; users can switch, close, and manage them [packages/ui/src/components/views/FilesView.tsx:1-120]().
- **File Previews:** Shows markdown previews, diagrams, images, and font previews depending on extension [packages/ui/src/components/views/FilesView.tsx:62-100]().
- **Inline Comments:** Uses `useInlineCommentController` to manage inline comments anchored to line ranges [packages/ui/src/components/views/FilesView.tsx:106-106]().
- **File Stat Polling:** Watches for external changes via `createFileContentPoller` and `hasFileStatChanged` [packages/ui/src/components/views/FilesView.tsx:36-37]().

Sources: [packages/ui/src/components/views/FilesView.tsx:36-120]()

### File Content Polling and Caching

To detect changes external to the OpenChamber UI, `FilesView` employs polling:

- The `createFileContentPoller` factory queries file metadata at intervals [packages/ui/src/components/views/FilesView.tsx:36-36]().
- File stats retrieved include `size` and `mtimeMs`.
- The `hasFileStatChanged` utility compares stats to detect changes [packages/ui/src/components/views/FilesView.tsx:37-37]().
- Content invalidation subscriptions (`subscribeToFileContentInvalidation`) keep buffers fresh [packages/ui/src/components/views/FilesView.tsx:68-68]().

Sources: [packages/ui/src/components/views/FilesView.tsx:36-68]()

---

## SidebarFilesTree and Drag-to-Upload

### SidebarFilesTree Component

The `SidebarFilesTree` component provides a traditional file tree interface in the app sidebar:

- Displays directories and files in a collapsible tree structure [packages/ui/src/components/layout/SidebarFilesTree.tsx:1-120]().
- Integrates with Git status data via `useGitStore` and `useGitStatus` [packages/ui/src/components/layout/SidebarFilesTree.tsx:45-45]().
- Supports toggling gitignored and hidden files (`useFilesViewShowGitignored`, `useDirectoryShowHidden`) [packages/ui/src/components/layout/SidebarFilesTree.tsx:55-56]().

Sources: [packages/ui/src/components/layout/SidebarFilesTree.tsx:45-56]()

### Drag-to-Upload Support

Drag-and-drop file uploads onto the sidebar file tree are supported, implementing the following logic:

- Detection checks for native files using `hasExternalFiles` [packages/ui/src/components/layout/SidebarFilesTree.tsx:99-101]().
- Files are extracted from the `DataTransfer` object via `getExternalFiles` [packages/ui/src/components/layout/SidebarFilesTree.tsx:116-125]().
- Uploads stream chunk-wise to `/api/fs/upload` [packages/web/server/lib/fs/routes.js:27-27]().
- Successful uploads trigger cache invalidation for the containing directory, refreshing the tree [packages/ui/src/components/layout/SidebarFilesTree.tsx:48-48]().

Sources: [packages/ui/src/components/layout/SidebarFilesTree.tsx:99-125](), [packages/web/server/lib/fs/routes.js:27-27]()

---

## CodeMirrorEditor and Inline Comments

### CodeMirrorEditor Component

`CodeMirrorEditor` wraps CodeMirror 6 with features including:

- Dynamic language loading (`languageByExtension`, `loadLanguageByExtension`) [packages/ui/src/components/views/FilesView.tsx:41-41]().
- Semantic theme support via `createFlexokiCodeMirrorTheme` and `shikiHighlightExtension` [packages/ui/src/components/views/FilesView.tsx:42-43]().
- Vim emulation via `syncVimMappings` [packages/ui/src/components/views/FilesView.tsx:44-44]().

Sources: [packages/ui/src/components/views/FilesView.tsx:41-44]()

### Inline Comments Integration

Inline comments in files are implemented via:

- `useInlineCommentController` hook managing comment state [packages/ui/src/components/views/FilesView.tsx:106-106]().
- `buildCodeMirrorCommentWidgets` builds gutter buttons and line highlights [packages/ui/src/components/views/FilesView.tsx:106-106]().
- `FilePreviewCommentMenu` provides context menus for comment operations [packages/ui/src/components/views/FilesView.tsx:106-106]().

Sources: [packages/ui/src/components/views/FilesView.tsx:106-106]()

---

## PlanView and DiagramView

### PlanView

`PlanView` is a dedicated UI component for markdown project plan files:

- Uses `CodeMirrorEditor` for markdown source editing [packages/ui/src/components/views/FilesView.tsx:29-29]().
- Offers toggleable rendered markdown preview with `SimpleMarkdownRenderer` [packages/ui/src/components/views/FilesView.tsx:40-40]().
- Supports inline comments similarly to source files [packages/ui/src/components/views/FilesView.tsx:106-106]().

Sources: [packages/ui/src/components/views/FilesView.tsx:29-40]()

### DiagramView

`DiagramView` is specialized for visual file types such as `.drawio` XML files:

- Embeds `DiagramEditor` to render and edit diagrammatic XML [packages/ui/src/components/views/FilesView.tsx:70-70]().
- Allows toggling between text/code view and graphical diagram view [packages/ui/src/components/views/FilesView.tsx:70-70]().

Sources: [packages/ui/src/components/views/FilesView.tsx:70-70]()

---

## Tab State: `useFilesViewTabsStore`

State for open files and folder expansion is managed by the Zustand store `useFilesViewTabsStore` [packages/ui/src/stores/useFilesViewTabsStore.ts:8-37](). It maintains scoped state per runtime root [packages/ui/src/stores/useFilesViewTabsStore.ts:15-20]().

### Features

- **Root-scoped:** Keeps separate states for different runtime or project roots [packages/ui/src/stores/useFilesViewTabsStore.ts:15-20]().
- **Persistence:** State is saved to storage with TTL support [packages/ui/src/stores/useFilesViewTabsStore.ts:183-184]().
- **Limits:** Caps max open files and expanded folder paths [packages/ui/src/stores/useFilesViewTabsStore.ts:41-46]().

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        NL1["User Actions: Open/Close File"]
        NL2["Expanded Directory Paths"]
        NL3["Persistent Storage"]
    end

    subgraph "Code Entity Space"
        CE1["useFilesViewTabsStore"]
        CE2["RootTabsState"]
        CE3["localStorage"]
    end

    NL1 --> CE1
    NL2 --> CE1
    CE1 --> CE2
    CE1 --> CE3
```
Sources: [packages/ui/src/stores/useFilesViewTabsStore.ts:1-37](), [packages/ui/src/stores/useFilesViewTabsStore.ts:183-184]()

---

## Server Filesystem Routes and API

The backend file API endpoints are registered by `registerFsRoutes` in `packages/web/server/lib/fs/routes.js` [packages/web/server/lib/fs/routes.js:11-13](). These Express routes implement workspace-bound file system operations [packages/web/server/lib/fs/DOCUMENTATION.md:1-55]().

### Core Endpoints

- `GET /api/fs/list`: Returns directory contents [packages/web/server/lib/fs/DOCUMENTATION.md:15-15]().
- `GET /api/fs/stat` and `GET /api/fs/read`: Provides file stats and content [packages/web/server/lib/fs/DOCUMENTATION.md:17-19]().
- `POST /api/fs/write`: Writes content to a file [packages/web/server/lib/fs/DOCUMENTATION.md:26-26]().
- `POST /api/fs/upload`: Streamed file uploads with size limits [packages/web/server/lib/fs/DOCUMENTATION.md:27-27]().

Sources: [packages/web/server/lib/fs/DOCUMENTATION.md:12-42]()

### Outside Workspace File Grants

To safely allow limited access to files outside configured workspace roots:

- The server provides `mintOutsideFileGrant` which issues short-lived tokens authorizing limited operations (`stat`, `read`, `raw`) [packages/web/server/lib/fs/routes.js:84-123]().

Sources: [packages/web/server/lib/fs/routes.js:84-123]()

---

## File Open Size Guards and Binary Detection

To safeguard the editor UI and improve performance:

- **File Size Validation:** Files larger than `LARGE_FILE_CHAR_THRESHOLD` are restricted from opening directly in the editor [packages/ui/src/components/views/FilesView.tsx:64-64]().
- **Binary Detection:** Helpers like `isBinaryFile()` and `looksLikeBinaryText()` evaluate file signatures [packages/ui/src/components/views/FilesView.tsx:62-62]().
- **Contextual UI Feedback:** Unsupported or large files display warnings or specialized viewers [packages/ui/src/components/views/FilesView.tsx:62-64]().

Sources: [packages/ui/src/components/views/FilesView.tsx:62-64]()

---

# Summary

The File Browser subsystem in OpenChamber integrates frontend components, state management stores, and backend file access APIs to provide robust navigation, multi-file editing, external polling, and secure filesystem operations.

Sources: [packages/ui/src/components/views/FilesView.tsx:1-120](), [packages/ui/src/components/layout/SidebarFilesTree.tsx:1-120](), [packages/web/server/lib/fs/routes.js:11-13]()

---

# Page: Terminal

# Terminal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun-patches/bun-pty@0.5.1.patch](bun-patches/bun-pty@0.5.1.patch)
- [packages/electron/early-startup.mjs](packages/electron/early-startup.mjs)
- [packages/ui/src/components/desktop/OpenInAppButton.tsx](packages/ui/src/components/desktop/OpenInAppButton.tsx)
- [packages/ui/src/components/layout/ProjectActionsButton.tsx](packages/ui/src/components/layout/ProjectActionsButton.tsx)
- [packages/ui/src/components/terminal/TerminalViewport.test.tsx](packages/ui/src/components/terminal/TerminalViewport.test.tsx)
- [packages/ui/src/components/terminal/TerminalViewport.tsx](packages/ui/src/components/terminal/TerminalViewport.tsx)
- [packages/ui/src/components/views/TerminalView.test.tsx](packages/ui/src/components/views/TerminalView.test.tsx)
- [packages/ui/src/components/views/TerminalView.tsx](packages/ui/src/components/views/TerminalView.tsx)
- [packages/ui/src/components/views/__tests__/terminalViewportRemount.test.ts](packages/ui/src/components/views/__tests__/terminalViewportRemount.test.ts)
- [packages/ui/src/lib/ghostty/DOCUMENTATION.md](packages/ui/src/lib/ghostty/DOCUMENTATION.md)
- [packages/ui/src/lib/ghostty/core.test.ts](packages/ui/src/lib/ghostty/core.test.ts)
- [packages/ui/src/lib/ghostty/core.ts](packages/ui/src/lib/ghostty/core.ts)
- [packages/ui/src/lib/ghostty/keyCodes.test.ts](packages/ui/src/lib/ghostty/keyCodes.test.ts)
- [packages/ui/src/lib/ghostty/keyCodes.ts](packages/ui/src/lib/ghostty/keyCodes.ts)
- [packages/ui/src/lib/ghostty/surface.test.ts](packages/ui/src/lib/ghostty/surface.test.ts)
- [packages/ui/src/lib/ghostty/surface.ts](packages/ui/src/lib/ghostty/surface.ts)
- [packages/ui/src/lib/terminalApi.test.ts](packages/ui/src/lib/terminalApi.test.ts)
- [packages/ui/src/lib/terminalApi.ts](packages/ui/src/lib/terminalApi.ts)
- [packages/ui/src/lib/terminalTheme.ts](packages/ui/src/lib/terminalTheme.ts)
- [packages/ui/src/stores/useTerminalStore.test.ts](packages/ui/src/stores/useTerminalStore.test.ts)
- [packages/ui/src/stores/useTerminalStore.ts](packages/ui/src/stores/useTerminalStore.ts)
- [packages/ui/src/vite-env.d.ts](packages/ui/src/vite-env.d.ts)
- [packages/web/server/lib/inherited-env.js](packages/web/server/lib/inherited-env.js)
- [packages/web/server/lib/inherited-env.test.js](packages/web/server/lib/inherited-env.test.js)
- [packages/web/server/lib/terminal/DOCUMENTATION.md](packages/web/server/lib/terminal/DOCUMENTATION.md)
- [packages/web/server/lib/terminal/runtime.js](packages/web/server/lib/terminal/runtime.js)
- [packages/web/server/lib/terminal/runtime.test.js](packages/web/server/lib/terminal/runtime.test.js)

</details>



## Purpose and Scope

This page documents the comprehensive terminal subsystem within OpenChamber, focusing on both client-side UI and server-side terminal runtime. Key topics covered include:

- The React `TerminalViewport` component integrating the Ghostty terminal emulator (`[packages/ui/src/components/terminal/TerminalViewport.tsx:1-128]()`).
- The `TerminalController` interface for interactive control (`[packages/ui/src/components/terminal/TerminalViewport.tsx:93-99]()`).
- Touch scrolling and sizing behavior on touch devices (`[packages/ui/src/components/views/TerminalView.tsx:125-129]()`).
- The session lifecycle and tab management in `TerminalView` (`[packages/ui/src/components/views/TerminalView.tsx:47-116]()`).
- The `terminalApi` module abstracting backend terminal session creation and WebSocket transport (`[packages/ui/src/lib/terminalApi.ts:1-120]()`).
- State management using `useTerminalStore` to manage terminal tabs, buffers, and lifecycle (`[packages/ui/src/stores/useTerminalStore.ts:55-72]()`).
- The server-side terminal runtime managing PTY processes using `node-pty`/`bun-pty` (`[packages/web/server/lib/terminal/runtime.js:93-120]()`).
- Integration with project actions for running predefined scripts inside terminal tabs (`[packages/ui/src/components/layout/ProjectActionsButton.tsx:1-120]()`).
- The `BottomTerminalDock`.

Sources: [packages/ui/src/components/terminal/TerminalViewport.tsx:1-128](), [packages/ui/src/components/views/TerminalView.tsx:47-129](), [packages/ui/src/lib/terminalApi.ts:1-120](), [packages/ui/src/stores/useTerminalStore.ts:55-72](), [packages/web/server/lib/terminal/runtime.js:93-120](), [packages/ui/src/components/layout/ProjectActionsButton.tsx:1-120]()

---

## Architecture Overview

The terminal system bridges the user interface, persistent state, backend terminal processes, and an advanced WASM-based terminal emulator. 

Title: Terminal Subsystem Architecture Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["Terminal User Interface"]
        PTY["Remote PTY Process / Backend"]
        State["Terminal State (tabs, buffers)"]
    end

    subgraph "Code Entity Space"
        TV["TerminalView\n(packages/ui/src/components/views/TerminalView.tsx)"]
        TVP["TerminalViewport\n(packages/ui/src/components/terminal/TerminalViewport.tsx)"]
        TS["useTerminalStore\n(packages/ui/src/stores/useTerminalStore.ts)"]
        API["terminalApi (TerminalTransport)\n(packages/ui/src/lib/terminalApi.ts)"]
        TR["TerminalRuntime\n(packages/web/server/lib/terminal/runtime.js)"]
        GT["GhosttyTerminal Emulator\n(packages/ui/src/lib/ghostty/)"]
        PA["ProjectActionsButton\n(packages/ui/src/components/layout/ProjectActionsButton.tsx)"]
    end

    UI --- TV
    PTY --- TR
    State --- TS

    TV -->|"renders"| TVP
    TV -->|"accesses"| TS
    TV -->|"calls"| API
    TVP -->|"uses wasm"| GT
    API -. "WebSocket connection" .-> TR
    PA --> TS
    PA --> API
```

- The top-level React `TerminalView` component manages terminal session tabs, connects streams, and orchestrates lifecycle (`[packages/ui/src/components/views/TerminalView.tsx:47-116]()`).
- It renders `TerminalViewport`, a low-level terminal surface backed by the `libghostty-vt` WASM terminal emulator implemented in the `ghostty` sub-lib (`[packages/ui/src/components/terminal/TerminalViewport.tsx:43-51]()`).
- `useTerminalStore` maintains terminal tabs and scrollback buffers independently of the React tree for performance (`[packages/ui/src/stores/useTerminalStore.ts:27-36]()`).
- The `terminalApi` module handles HTTP and WebSocket communication with the backend terminal runtime (`[packages/ui/src/lib/terminalApi.ts:1-120]()`).
- On the server, `TerminalRuntime` manages PTY process spawning and lifecycle (`[packages/web/server/lib/terminal/runtime.js:93-120]()`).
- `ProjectActionsButton` integrates project-specific actions to create controlled terminal sessions for build/dev commands (`[packages/ui/src/components/layout/ProjectActionsButton.tsx:22-120]()`).

Sources: [packages/ui/src/components/views/TerminalView.tsx:47-116](), [packages/ui/src/components/terminal/TerminalViewport.tsx:43-51](), [packages/ui/src/stores/useTerminalStore.ts:27-36](), [packages/ui/src/lib/terminalApi.ts:1-120](), [packages/web/server/lib/terminal/runtime.js:93-120](), [packages/ui/src/components/layout/ProjectActionsButton.tsx:22-120]()

---

## Terminal Runtime API (`terminalApi.ts`)

This module provides the client’s communication layer to the backend terminal runtime via HTTP for control and WebSocket binary-framed streams for real-time input/output (`[packages/ui/src/lib/terminalApi.ts:1-120]()`).

### Protocol Details

- WebSocket frames start with a tag byte (`1`), followed by JSON-encoded messages (`[packages/ui/src/lib/terminalApi.ts:36-114]()`).
- Client-to-server messages include `'attach'`, `'detach'`, and `'write'` (`[packages/ui/src/lib/terminalApi.ts:12-15]()`).
- Server-to-client messages include `'snapshot'`, `'output'`, `'exit'`, and `'restarted'` (`[packages/ui/src/lib/terminalApi.ts:91-105]()`).
- Terminal sessions have modes `'interactive'` or `'command'` (`[packages/ui/src/lib/terminalApi.ts:50-51]()`).
- Terminal purpose specifies session intent, defaulting to `{ type: 'terminal' }` or project actions `{ type: 'project-action', actionId, executionId }` (`[packages/ui/src/lib/terminalApi.ts:66-69]()`).
- `TerminalRequestError` extends `Error` by carrying a server error code, such as `'TERMINAL_CWD_MISSING'`, signaling a deleted working directory (`[packages/ui/src/lib/terminalApi.ts:129-137]()`).

| Message Type | Direction | Description |
|--------------|-----------|-------------|
| `hello` / `pong` | bidirectional | Connection init and heartbeat (`[packages/ui/src/lib/terminalApi.ts:91-93]()`) |
| `attach` | client→server | Bind socket to given session (`[packages/ui/src/lib/terminalApi.ts:14]()`) |
| `detach` | client→server | Unbind socket session (`[packages/ui/src/lib/terminalApi.ts:14]()`) |
| `write` | client→server | Write input to PTY (`[packages/ui/src/lib/terminalApi.ts:15]()`) |
| `snapshot` | server→client | Initial replay history (`[packages/ui/src/lib/terminalApi.ts:95-101]()`) |
| `output` | server→client | Incremental streamed output (`[packages/ui/src/lib/terminalApi.ts:102]()`) |
| `exit` | server→client | Process exit notification (`[packages/ui/src/lib/terminalApi.ts:103]()`) |
| `restarted` | server→client | Terminal restart, fresh state (`[packages/ui/src/lib/terminalApi.ts:104]()`) |

Sources: [packages/ui/src/lib/terminalApi.ts:1-120]()

---

## State Management (`useTerminalStore`)

`useTerminalStore` manages terminal tabs and scrollback buffers for each workspace directory using Zustand with persistence and devtools middleware (`[packages/ui/src/stores/useTerminalStore.ts:1-120]()`).

### Data Structures

- **`TerminalChunk`**: Represents a piece of terminal output data with raw text, optional replayable data, and bounding size information (`[packages/ui/src/stores/useTerminalStore.ts:12-24]()`).
- **`TerminalBuffer`**: Contains ordered terminal chunks, a byte length counter, and the last sequence number from the server (`[packages/ui/src/stores/useTerminalStore.ts:31-35]()`).
- **`TerminalTab`**: Represents one terminal tab with `id`, `terminalSessionId`, `lifecycle`, `purpose`, `label`, `iconKey`, and preview configurations (`[packages/ui/src/stores/useTerminalStore.ts:55-67]()`).
- **`DirectoryTerminalState`**: Encapsulates all tabs and the active tab ID for a working directory (`[packages/ui/src/stores/useTerminalStore.ts:69-72]()`).

### Important Functions

- `ensureDirectory(directory)`: Creates terminal state for a directory if not present (`[packages/ui/src/stores/useTerminalStore.ts:92]()`).
- `createTab(directory)`: Creates a new tab within a directory (`[packages/ui/src/stores/useTerminalStore.ts:99]()`).
- `setActiveTab(directory, tabId)`: Activates a tab (`[packages/ui/src/stores/useTerminalStore.ts:101]()`).
- `setTabSessionId(directory, tabId, sessionId, options?)`: Binds or releases a backend terminal session (`[packages/ui/src/stores/useTerminalStore.ts:110]()`).
- `appendToBuffer(directory, tabId, chunk, sequence?, replayData?)`: Appends terminal output chunks (`[packages/ui/src/stores/useTerminalStore.ts:114]()`).
- `reconcileServerSessions(directory, serverSessions, opts)`: Synchronizes local tabs with backend sessions (`[packages/ui/src/stores/useTerminalStore.ts:100]()`).

### Buffer Management

Scrollback buffer size is capped at 512 KiB with UTF-8 boundary-safe trimming (`[packages/ui/src/stores/useTerminalStore.ts:122-133]()`).

### Lifecycle States

| State | Description |
|-------|-------------|
| `idle` | Tab is inactive, no backend PTY session attached (`[packages/ui/src/stores/useTerminalStore.ts:43]()`) |
| `starting` | Terminal session creation requested, connecting (`[packages/ui/src/stores/useTerminalStore.ts:43]()`) |
| `running` | PTY session engaged and streaming output (`[packages/ui/src/stores/useTerminalStore.ts:43]()`) |
| `stopping` | Session closing or terminating (`[packages/ui/src/stores/useTerminalStore.ts:43]()`) |
| `exited` | Session ended but tab exists for review (`[packages/ui/src/stores/useTerminalStore.ts:43]()`) |

Sources: [packages/ui/src/stores/useTerminalStore.ts:1-133]()

---

## TerminalView and Session Lifecycle

`TerminalView` is the top-level React component for rendering the terminal UI, managing multiple tabs per directory, and orchestrating terminal sessions (`[packages/ui/src/components/views/TerminalView.tsx:47-116]()`).

### Major Responsibilities

- Maintains multiple terminal tabs per directory, automatically creating a default shell tab (`[packages/ui/src/components/views/TerminalView.tsx:47-116]()`).
- Uses `useTerminalStore` to manage tab state and buffer data (`[packages/ui/src/components/views/TerminalView.tsx:84]()`).
- Supports switching between tabs while keeping inactive tabs mounted but hidden to optimize terminal WASM emulator reuse (`[packages/ui/src/components/views/TerminalView.tsx:73-104]()`).
- Coordinates with `terminalApi` to create terminal sessions, handle input, and resize events (`[packages/ui/src/components/views/TerminalView.tsx:31-32]()`).
- Manages font preferences and themes (`[packages/ui/src/components/views/TerminalView.tsx:11-15]()`).
- Detects device input capabilities for touch scrolling and quick keys (`[packages/ui/src/components/views/TerminalView.tsx:128-129]()`).

Sources: [packages/ui/src/components/views/TerminalView.tsx:1-129]()

---

## TerminalViewport and Ghostty Integration

`TerminalViewport` is the React component rendering the terminal emulator, based on `libghostty-vt`, a WASM-based VT terminal emulator with canvas rendering (`[packages/ui/src/components/terminal/TerminalViewport.tsx:1-51]()`).

### Implementation Highlights

- Uses `React.forwardRef` exposing a `TerminalController` interface (`[packages/ui/src/components/terminal/TerminalViewport.tsx:93-99]()`).
- Receives an array of terminal chunks and replays them into the Ghostty terminal buffer (`[packages/ui/src/components/terminal/TerminalViewport.tsx:101-103]()`).
- Implements a hidden `<textarea>` for capturing keyboard input, supporting IME composition and clipboard operations (`[packages/ui/src/components/terminal/TerminalViewport.tsx:1-168]()`).
- Supports early provisional sizing using offscreen canvas text measurements before the WASM emulator loads (`[packages/ui/src/components/terminal/TerminalViewport.tsx:71-91]()`).
- Touch scroll mode disables mouse pointer events and configures terminal scrolling via touch gestures (`[packages/ui/src/components/terminal/TerminalViewport.tsx:118]()`).

Sources: [packages/ui/src/components/terminal/TerminalViewport.tsx:1-168]()

---

## Server-Side Terminal Runtime (`runtime.js`)

The backend runtime manages PTY spawning, lifecycle, session management, and WebSocket I/O for terminal sessions (`[packages/web/server/lib/terminal/runtime.js:93-120]()`).

### Key Features

- Supports up to 20 concurrent sessions (`[packages/web/server/lib/terminal/runtime.js:17]()`).
- Caps history output per session at 512 KiB (`[packages/web/server/lib/terminal/runtime.js:18]()`).
- Supports interactive and command modes (`[packages/web/server/lib/terminal/runtime.js:26-27]()`).
- Validates working directories and shells (`[packages/web/server/lib/terminal/runtime.js:37-48]()`).
- Uses `node-pty` or `bun-pty` depending on the runtime environment (`[packages/web/server/lib/terminal/runtime.test.js:175-176]()`).
- Sanitizes environment variables (stripping `NODE_CHANNEL_FD`, `ARGV0`, etc.) to prevent child process leakage (`[packages/web/server/lib/terminal/runtime.js:13-14]()`).

Title: PTY Creation and Attachment Flow
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Server as "TerminalRuntime\n(packages/web/server/lib/terminal/runtime.js)"
    participant PTY as "PtyProvider\n(node-pty / bun-pty)"

    Client->>Server: POST /api/terminal/create
    Server->>Server: Validate cwd and shell
    Server->>PTY: Spawn PTY process
    PTY-->>Server: Return PTY instance
    Server-->>Client: Return terminal session metadata
    Client->>Server: Open WebSocket & attach sessionId
    Server->>Client: Send snapshot (history & size)
    PTY->>Server: Stream PTY output
    Server->>Client: Emit WebSocket output frames
```

Sources: [packages/web/server/lib/terminal/runtime.js:1-146](), [packages/web/server/lib/terminal/DOCUMENTATION.md:1-34]()

---

## Project Actions Integration

OpenChamber's terminal supports running project actions—predefined scripts like builds or dev servers—inside dedicated terminal tabs (`[packages/ui/src/components/layout/ProjectActionsButton.tsx:22-120]()`).

### Functionality in `ProjectActionsButton`

- Resolves action commands and working directories with normalization and trust checks (`[packages/ui/src/components/layout/ProjectActionsButton.tsx:28-33]()`).
- Creates terminal tabs with specific purposes `{ type: 'project-action', actionId, executionId }` (`[packages/ui/src/stores/useTerminalStore.ts:51-53]()`).
- Observes terminal sessions to detect output URLs and announces dev server URLs (`[packages/ui/src/components/layout/ProjectActionsButton.tsx:30-33]()`).

Sources: [packages/ui/src/components/layout/ProjectActionsButton.tsx:22-120](), [packages/ui/src/stores/useTerminalStore.ts:51-53]()

---

## BottomTerminalDock

`BottomTerminalDock` mounts the `TerminalView` and provides docked terminal functionality within the app shell, managing layout and visibility.

Sources: [packages/ui/src/components/views/TerminalView.tsx:117-129]()

---

## Summary Diagrams

Title: Terminal System Mapping
```mermaid
graph TD
    UI["TerminalUI"]
    PTY["PTYProcessRemote"]
    State["TerminalState"]

    TV["TerminalView\n(packages/ui/src/components/views/TerminalView.tsx)"]
    TVP["TerminalViewport\n(packages/ui/src/components/terminal/TerminalViewport.tsx)"]
    TS["useTerminalStore\n(packages/ui/src/stores/useTerminalStore.ts)"]
    API["terminalApi\n(packages/ui/src/lib/terminalApi.ts)"]
    TR["TerminalRuntime\n(packages/web/server/lib/terminal/runtime.js)"]
    GT["GhosttyTerminalEmulator\n(packages/ui/src/lib/ghostty)"]
    PA["ProjectActionsButton\n(packages/ui/src/components/layout/ProjectActionsButton.tsx)"]

    UI --> TV
    TV --> TVP
    TV --> TS
    TV --> API
    TVP --> GT
    API -. "websocket" .-> TR
    TS --> TVP
    PA --> TS
    PA --> API
```

Title: Terminal Tab and Session Lifecycle Flow
```mermaid
stateDiagram-v2
    direction LR

    [*] --> Idle : TabCreated
    Idle --> Starting : CreateTabOrSession
    Starting --> Running : AttachAndSocketConnected
    Running --> Stopping : UserClosesOrActionEnds
    Stopping --> Exited : PtyExitEvent
    Exited --> Idle : TabClosedByUser
```

Sources: [packages/ui/src/components/views/TerminalView.tsx:1-129](), [packages/ui/src/components/terminal/TerminalViewport.tsx:1-168](), [packages/web/server/lib/terminal/runtime.js:1-146](), [packages/ui/src/stores/useTerminalStore.ts:1-133](), [packages/ui/src/lib/terminalApi.ts:1-120]()

---

# Page: Context Panel, Surface Rail, and Settings

# Context Panel, Surface Rail, and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/MobileQrScannerOverlay.tsx](packages/ui/src/apps/MobileQrScannerOverlay.tsx)
- [packages/ui/src/components/chat/composer/state/__tests__/useDraftTarget.refresh.test.tsx](packages/ui/src/components/chat/composer/state/__tests__/useDraftTarget.refresh.test.tsx)
- [packages/ui/src/components/chat/composer/state/useDraftTarget.ts](packages/ui/src/components/chat/composer/state/useDraftTarget.ts)
- [packages/ui/src/components/chat/composer/ui/DraftTargetSelectors.tsx](packages/ui/src/components/chat/composer/ui/DraftTargetSelectors.tsx)
- [packages/ui/src/components/layout/ContextPanel.tsx](packages/ui/src/components/layout/ContextPanel.tsx)
- [packages/ui/src/components/model-picker/ModelPickerList.screenReader.test.tsx](packages/ui/src/components/model-picker/ModelPickerList.screenReader.test.tsx)
- [packages/ui/src/components/model-picker/ModelPickerList.tooltip.test.tsx](packages/ui/src/components/model-picker/ModelPickerList.tooltip.test.tsx)
- [packages/ui/src/components/model-picker/ModelPickerList.tsx](packages/ui/src/components/model-picker/ModelPickerList.tsx)
- [packages/ui/src/components/multirun/ModelMultiSelect.tsx](packages/ui/src/components/multirun/ModelMultiSelect.tsx)
- [packages/ui/src/components/providers/ThemeProvider.test.tsx](packages/ui/src/components/providers/ThemeProvider.test.tsx)
- [packages/ui/src/components/providers/ThemeProvider.tsx](packages/ui/src/components/providers/ThemeProvider.tsx)
- [packages/ui/src/components/sections/agents/AgentsPage.tsx](packages/ui/src/components/sections/agents/AgentsPage.tsx)
- [packages/ui/src/components/sections/agents/AgentsSidebar.tsx](packages/ui/src/components/sections/agents/AgentsSidebar.tsx)
- [packages/ui/src/components/sections/agents/ModelSelector.tsx](packages/ui/src/components/sections/agents/ModelSelector.tsx)
- [packages/ui/src/components/sections/commands/CommandsPage.tsx](packages/ui/src/components/sections/commands/CommandsPage.tsx)
- [packages/ui/src/components/sections/commands/CommandsSidebar.tsx](packages/ui/src/components/sections/commands/CommandsSidebar.tsx)
- [packages/ui/src/components/sections/openchamber/DefaultsSettings.test.tsx](packages/ui/src/components/sections/openchamber/DefaultsSettings.test.tsx)
- [packages/ui/src/components/sections/openchamber/DefaultsSettings.tsx](packages/ui/src/components/sections/openchamber/DefaultsSettings.tsx)
- [packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx](packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx)
- [packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx](packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx)
- [packages/ui/src/components/sections/providers/CustomProviderForm.tsx](packages/ui/src/components/sections/providers/CustomProviderForm.tsx)
- [packages/ui/src/components/sections/providers/ProviderFormFields.tsx](packages/ui/src/components/sections/providers/ProviderFormFields.tsx)
- [packages/ui/src/components/sections/providers/ProviderGrid.tsx](packages/ui/src/components/sections/providers/ProviderGrid.tsx)
- [packages/ui/src/components/sections/providers/ProviderOAuthMethods.tsx](packages/ui/src/components/sections/providers/ProviderOAuthMethods.tsx)
- [packages/ui/src/components/sections/providers/ProvidersPage.test.ts](packages/ui/src/components/sections/providers/ProvidersPage.test.ts)
- [packages/ui/src/components/sections/providers/ProvidersPage.tsx](packages/ui/src/components/sections/providers/ProvidersPage.tsx)
- [packages/ui/src/components/sections/providers/custom-provider-form.test.ts](packages/ui/src/components/sections/providers/custom-provider-form.test.ts)
- [packages/ui/src/components/sections/providers/custom-provider-form.ts](packages/ui/src/components/sections/providers/custom-provider-form.ts)
- [packages/ui/src/components/sections/providers/provider-oauth.test.ts](packages/ui/src/components/sections/providers/provider-oauth.test.ts)
- [packages/ui/src/components/sections/providers/provider-oauth.ts](packages/ui/src/components/sections/providers/provider-oauth.ts)
- [packages/ui/src/components/sections/providers/providerAuth.ts](packages/ui/src/components/sections/providers/providerAuth.ts)
- [packages/ui/src/components/sections/providers/providerAvailability.ts](packages/ui/src/components/sections/providers/providerAvailability.ts)
- [packages/ui/src/components/sections/skills/SkillsPage.tsx](packages/ui/src/components/sections/skills/SkillsPage.tsx)
- [packages/ui/src/components/sections/skills/SkillsSidebar.tsx](packages/ui/src/components/sections/skills/SkillsSidebar.tsx)
- [packages/ui/src/components/sections/skills/catalog/SkillsCatalogPage.tsx](packages/ui/src/components/sections/skills/catalog/SkillsCatalogPage.tsx)
- [packages/ui/src/components/sections/skills/skillLocations.ts](packages/ui/src/components/sections/skills/skillLocations.ts)
- [packages/ui/src/components/sections/snippets/SnippetsPage.tsx](packages/ui/src/components/sections/snippets/SnippetsPage.tsx)
- [packages/ui/src/components/session/sidebar/sessions/useScrollDismissedTooltip.test.tsx](packages/ui/src/components/session/sidebar/sessions/useScrollDismissedTooltip.test.tsx)
- [packages/ui/src/components/session/sidebar/sessions/useScrollDismissedTooltip.ts](packages/ui/src/components/session/sidebar/sessions/useScrollDismissedTooltip.ts)
- [packages/ui/src/components/session/sidebar/sessions/useSessionRowMenuState.test.tsx](packages/ui/src/components/session/sidebar/sessions/useSessionRowMenuState.test.tsx)
- [packages/ui/src/components/session/sidebar/sessions/useSessionRowMenuState.ts](packages/ui/src/components/session/sidebar/sessions/useSessionRowMenuState.ts)
- [packages/ui/src/components/ui/ScrollShadow.tsx](packages/ui/src/components/ui/ScrollShadow.tsx)
- [packages/ui/src/components/ui/ScrollableOverlay.tsx](packages/ui/src/components/ui/ScrollableOverlay.tsx)
- [packages/ui/src/components/ui/command.tsx](packages/ui/src/components/ui/command.tsx)
- [packages/ui/src/components/ui/context-menu.tsx](packages/ui/src/components/ui/context-menu.tsx)
- [packages/ui/src/components/ui/dropdown-menu.tsx](packages/ui/src/components/ui/dropdown-menu.tsx)
- [packages/ui/src/components/ui/menu-window-dismiss.test.tsx](packages/ui/src/components/ui/menu-window-dismiss.test.tsx)
- [packages/ui/src/components/ui/menu-window-dismiss.ts](packages/ui/src/components/ui/menu-window-dismiss.ts)
- [packages/ui/src/components/ui/select.tsx](packages/ui/src/components/ui/select.tsx)
- [packages/ui/src/components/ui/tooltip.tsx](packages/ui/src/components/ui/tooltip.tsx)
- [packages/ui/src/components/update/OutdatedServerNotice.tsx](packages/ui/src/components/update/OutdatedServerNotice.tsx)
- [packages/ui/src/hooks/useCallableModelProviders.test.tsx](packages/ui/src/hooks/useCallableModelProviders.test.tsx)
- [packages/ui/src/hooks/useCallableModelProviders.ts](packages/ui/src/hooks/useCallableModelProviders.ts)
- [packages/ui/src/hooks/useModelLists.ts](packages/ui/src/hooks/useModelLists.ts)
- [packages/ui/src/lib/api/types.ts](packages/ui/src/lib/api/types.ts)
- [packages/ui/src/lib/desktop.ts](packages/ui/src/lib/desktop.ts)
- [packages/ui/src/lib/guests/surfaces.ts](packages/ui/src/lib/guests/surfaces.ts)
- [packages/ui/src/lib/i18n/messages/providers.i18n.ts](packages/ui/src/lib/i18n/messages/providers.i18n.ts)
- [packages/ui/src/lib/magicPrompts.ts](packages/ui/src/lib/magicPrompts.ts)
- [packages/ui/src/lib/modelDisplay.ts](packages/ui/src/lib/modelDisplay.ts)
- [packages/ui/src/lib/opencode/model.test.ts](packages/ui/src/lib/opencode/model.test.ts)
- [packages/ui/src/lib/persistence.test.ts](packages/ui/src/lib/persistence.test.ts)
- [packages/ui/src/lib/persistence.ts](packages/ui/src/lib/persistence.ts)
- [packages/ui/src/lib/settings/registry.ts](packages/ui/src/lib/settings/registry.ts)
- [packages/ui/src/lib/settings/search.ts](packages/ui/src/lib/settings/search.ts)
- [packages/ui/src/lib/surfaces/DOCUMENTATION.md](packages/ui/src/lib/surfaces/DOCUMENTATION.md)
- [packages/ui/src/lib/surfaces/registry.test.ts](packages/ui/src/lib/surfaces/registry.test.ts)
- [packages/ui/src/lib/surfaces/registry.ts](packages/ui/src/lib/surfaces/registry.ts)
- [packages/ui/src/stores/useAgentsStore.ts](packages/ui/src/stores/useAgentsStore.ts)
- [packages/ui/src/stores/useSkillsStore.test.ts](packages/ui/src/stores/useSkillsStore.test.ts)
- [packages/ui/src/stores/useSkillsStore.ts](packages/ui/src/stores/useSkillsStore.ts)
- [packages/ui/src/stores/useUIStore.contextPanel.test.ts](packages/ui/src/stores/useUIStore.contextPanel.test.ts)
- [packages/ui/src/stores/useUIStore.ts](packages/ui/src/stores/useUIStore.ts)
- [packages/vscode/src/bridge-config-runtime.test.js](packages/vscode/src/bridge-config-runtime.test.js)
- [packages/vscode/src/bridge-config-runtime.ts](packages/vscode/src/bridge-config-runtime.ts)
- [packages/vscode/src/bridge-git-generation-model.test.ts](packages/vscode/src/bridge-git-generation-model.test.ts)
- [packages/vscode/src/bridge-git-generation-model.ts](packages/vscode/src/bridge-git-generation-model.ts)
- [packages/vscode/src/bridge-settings-runtime.test.js](packages/vscode/src/bridge-settings-runtime.test.js)
- [packages/vscode/src/settings-registry.json](packages/vscode/src/settings-registry.json)
- [packages/web/server/index.js](packages/web/server/index.js)
- [packages/web/server/lib/opencode/DOCUMENTATION.md](packages/web/server/lib/opencode/DOCUMENTATION.md)
- [packages/web/server/lib/opencode/agents.js](packages/web/server/lib/opencode/agents.js)
- [packages/web/server/lib/opencode/settings-helpers.js](packages/web/server/lib/opencode/settings-helpers.js)
- [packages/web/server/lib/opencode/settings-helpers.test.js](packages/web/server/lib/opencode/settings-helpers.test.js)
- [packages/web/server/lib/opencode/settings-registry.json](packages/web/server/lib/opencode/settings-registry.json)
- [packages/web/server/lib/opencode/skill-routes.js](packages/web/server/lib/opencode/skill-routes.js)
- [packages/web/server/lib/opencode/skill-routes.test.js](packages/web/server/lib/opencode/skill-routes.test.js)
- [packages/web/server/lib/opencode/skills.js](packages/web/server/lib/opencode/skills.js)
- [packages/web/server/lib/opencode/skills.test.js](packages/web/server/lib/opencode/skills.test.js)

</details>



This page documents the **Context Panel**, its associated **Surface Rail** navigation system, and the comprehensive **Settings** architecture of OpenChamber. This subsystem provides a unified, directory-aware workspace for hosting embedded tools—such as file editors, git history, terminals, web previews, and embedded chats—alongside a robust configuration engine managing everything from AI provider credentials and model parameters to third-party integrations, custom themes, and usage quotas.

---

## Context Panel Architecture and Registry

The Context Panel serves as a dynamic container that hosts multiple interactive surfaces within a side panel. It is directory-aware and manages currently open surfaces tied to the active directory context.

### ContextSurfaceDescriptor Registry and Hosted Surfaces

Surfaces are declared and registered via a `ContextSurfaceDescriptor` type and a central registry mechanism [packages/ui/src/components/layout/ContextPanel.tsx:1-55](), [packages/ui/src/stores/useUIStore.ts:20-41](). Each descriptor includes:

- **id**: Unique string identifier used in state management and URLs.
- **icon**: The panel icon component used in the context panel rail.
- **component**: React component rendered when the surface is active.
- **availability**: Defines when the surface icon should appear in the rail. Modes include `always` or `has-content`.
- **defaultWidthFraction**: Suggested fraction of the panel width to occupy by default.
- **tabLabel**: Translatable label or function returning the label for the active tab.

Registered hosted surfaces include:
- `FilesView`: Hosts editors and file browsing [packages/ui/src/components/layout/ContextPanel.tsx:15-18]()
- `GitView` and `PullRequestView`: Git commit and PR UIs [packages/ui/src/components/layout/ContextPanel.tsx:8-18]()
- `TerminalView`: Terminal panel [packages/ui/src/components/layout/ContextPanel.tsx:9]()
- `BrowserPane`: Embedded web preview [packages/ui/src/components/layout/ContextPanel.tsx:34]()

Sources: [packages/ui/src/components/layout/ContextPanel.tsx:1-55](), [packages/ui/src/stores/useUIStore.ts:20-41]()

### Surface Availability Modes

Surfaces define their visibility in the rail based on their `availability` mode:
- **always**: Surface icon is permanently visible.
- **has-content**: Surface icon appears only when content or relevant state exists (e.g., active git changes, pending diffs, active pull requests).

Sources: [packages/ui/src/components/layout/ContextPanel.tsx:1-89]()

---

## ContextPanel, Surface Rail, and Embedded Chat

### ContextPanel and Surface Rail Components

The main React components managing the context panel and its rail are:
- **`ContextPanel.tsx`**: Renders the currently selected surface, manages panel width, tab labels, and synchronizes session/directory-specific state [packages/ui/src/components/layout/ContextPanel.tsx:1-77]().
- **`ContextPanelRail`**: Displays vertical surface icons forming the rail. It supports drag-to-reorder functionality via `SortableTabsStrip` [packages/ui/src/components/layout/ContextPanel.tsx:7]() and persists configuration in `useUIStore` under `contextPanelByDirectory` [packages/ui/src/stores/useUIStore.ts:121-134]().

```mermaid
graph TD
  subgraph "CodeEntitySpaceStateAndRail"
    UI["useUIStore<br/>packages/ui/src/stores/useUIStore.ts"]
    RAIL["ContextPanelRail"]
  end

  subgraph "CodeEntitySpacePanelContainers"
    CP["ContextPanel.tsx"]
    STRIP["SortableTabsStrip<br/>packages/ui/src/components/ui/sortable-tabs-strip.tsx"]
  end

  subgraph "CodeEntitySpaceHostedSurfaces"
    FV["FilesView"]
    GV["GitView"]
    PRV["PullRequestView"]
    TV["TerminalView"]
  end

  UI --> RAIL
  RAIL -->|"Drag-to-Reorder"| UI
  UI --> CP
  CP --> STRIP
  CP --> FV
  CP --> GV
  CP --> PRV
  CP --> TV
```
Sources: [packages/ui/src/components/layout/ContextPanel.tsx:1-77](), [packages/ui/src/stores/useUIStore.ts:121-134]()

---

## Settings View, Metadata, and Search

### `SettingsView.tsx`: Central Hub for Configuration

The settings interface provides a hierarchical vertical navigation pane grouping settings into logical domains:
- **General**: UI, appearance, chat, notifications, sessions, routing, shortcuts, voice, integrations, extensions, usage, about.
- **Projects**: Project management, remote instances, tunnels, git identities.
- **OpenCode**: Providers, agents, commands, behavior, MCP settings, plugins.
- **Content**: Magic prompts, snippets, skills.

Runtime guards dynamically hide unavailable pages based on platform and feature flags [packages/ui/src/lib/settings/search.ts:1-32]().

### Settings Metadata and Search Index

The search subsystem uses fuzzy matching against `SETTINGS_SEARCH_ITEMS` to index titles, descriptions, and keywords, filtering by runtime availability [packages/ui/src/lib/settings/search.ts:1-179]().

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL_SEARCH["UserTypesKeywords"]
  end

  subgraph "CodeEntitySpace"
    SEARCH["buildSettingsSearchResults<br/>packages/ui/src/lib/settings/search.ts"]
    META["SETTINGS_PAGE_METADATA<br/>packages/ui/src/lib/settings/metadata.ts"]
    VIEW["SettingsView.tsx"]
    PAGE["OpenChamberPage.tsx"]
  end

  NL_SEARCH --> SEARCH
  SEARCH --> META
  META --> VIEW
  VIEW --> PAGE
```
Sources: [packages/ui/src/lib/settings/search.ts:1-179](), [packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx:44-114]()

---

## Visual, Defaults, Notification, and Tunnel Settings

Visual settings encompass UI theming, font sizes, layout densities, session tab behaviors, and PWA options managed via `OpenChamberVisualSettings.tsx` [packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx:1-167]() and persisted through `persistence.ts` [packages/ui/src/lib/persistence.ts:101-160](). Notification settings configure desktop and browser alerts, web push subscriptions, and event-specific templates. Tunnel settings manage Quick and Managed Cloudflare tunnels.

Sources: [packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx:1-167](), [packages/ui/src/lib/persistence.ts:101-160]()

---

## Agents, Commands, Skills, MCP, Providers, and Behavior

- **Agents & Commands**: Encapsulate prompt-based AI automation elements, permission rules, and task-specific scripts synchronized with OpenCode backend configuration files [packages/ui/src/stores/useAgentsStore.ts]().
- **Providers**: Managed via `ProvidersPage.tsx`, abstracting configured providers, credentials, OAuth methods, API keys, and model availability [packages/ui/src/components/sections/providers/ProvidersPage.tsx:101-180](), [packages/ui/src/components/sections/providers/providerAuth.ts]().
- **Behavior**: Configures global AI response styles, behavior prompts, and response presets.

Sources: [packages/ui/src/components/sections/providers/ProvidersPage.tsx:101-180](), [packages/ui/src/components/sections/providers/providerAuth.ts]()

---

## Plugins, Snippets, Remote Instances, Integrations, and OpenChamber Tools

Extensions and tooling configurations cover third-party service connections (Claude Code, Cursor, GitHub, Linear), remote SSH instances via `RemoteInstancesPage`, snippet management, and internal debug options unified under the settings navigation system.

Sources: [packages/ui/src/components/views/SettingsView.tsx:1-136]()

---

## Custom Themes and Magic Prompts

OpenChamber supports JSON-based theme tokens injected as CSS custom properties via `ThemeSystemContext.tsx`. Magic Prompts provide predefined prompt templates (commit messages, PR descriptions, issue reviews) defined in `magicPrompts.ts` [packages/ui/src/lib/magicPrompts.ts:1-60]().

Sources: [packages/ui/src/lib/magicPrompts.ts:1-60]()

---

## Usage and Quota Pages

Token consumption, pacing, and provider-specific quota metrics are aggregated and visualized via `UsagePage.tsx` components and storage synchronization across web and VSCode clients.

Sources: [packages/ui/src/components/views/SettingsView.tsx:35-36]()

---

# Summary

This page outlined the implementation and integration of the Context Panel, Surface Rail, Settings navigation and metadata architecture, visual/notification/tunnel configurations, AI provider and agent management subsystems, custom theming, magic prompts, and usage tracking.

---

# References

- `packages/ui/src/components/layout/ContextPanel.tsx`
- `packages/ui/src/stores/useUIStore.ts`
- `packages/ui/src/components/views/SettingsView.tsx`
- `packages/ui/src/lib/settings/metadata.ts`
- `packages/ui/src/lib/settings/search.ts`
- `packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx`
- `packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx`
- `packages/ui/src/components/sections/providers/ProvidersPage.tsx`
- `packages/ui/src/components/sections/providers/providerAuth.ts`
- `packages/ui/src/lib/persistence.ts`
- `packages/ui/src/lib/magicPrompts.ts`

---

# Page: Internationalization and Localization

# Internationalization and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/lib/i18n/messages/ar.ts](packages/ui/src/lib/i18n/messages/ar.ts)
- [packages/ui/src/lib/i18n/messages/de.settings.ts](packages/ui/src/lib/i18n/messages/de.settings.ts)
- [packages/ui/src/lib/i18n/messages/de.ts](packages/ui/src/lib/i18n/messages/de.ts)
- [packages/ui/src/lib/i18n/messages/en.settings.ts](packages/ui/src/lib/i18n/messages/en.settings.ts)
- [packages/ui/src/lib/i18n/messages/en.ts](packages/ui/src/lib/i18n/messages/en.ts)
- [packages/ui/src/lib/i18n/messages/es.settings.ts](packages/ui/src/lib/i18n/messages/es.settings.ts)
- [packages/ui/src/lib/i18n/messages/es.ts](packages/ui/src/lib/i18n/messages/es.ts)
- [packages/ui/src/lib/i18n/messages/fr.settings.ts](packages/ui/src/lib/i18n/messages/fr.settings.ts)
- [packages/ui/src/lib/i18n/messages/fr.ts](packages/ui/src/lib/i18n/messages/fr.ts)
- [packages/ui/src/lib/i18n/messages/he.ts](packages/ui/src/lib/i18n/messages/he.ts)
- [packages/ui/src/lib/i18n/messages/ja.settings.ts](packages/ui/src/lib/i18n/messages/ja.settings.ts)
- [packages/ui/src/lib/i18n/messages/ja.ts](packages/ui/src/lib/i18n/messages/ja.ts)
- [packages/ui/src/lib/i18n/messages/ko.settings.ts](packages/ui/src/lib/i18n/messages/ko.settings.ts)
- [packages/ui/src/lib/i18n/messages/ko.ts](packages/ui/src/lib/i18n/messages/ko.ts)
- [packages/ui/src/lib/i18n/messages/nl.settings.ts](packages/ui/src/lib/i18n/messages/nl.settings.ts)
- [packages/ui/src/lib/i18n/messages/nl.ts](packages/ui/src/lib/i18n/messages/nl.ts)
- [packages/ui/src/lib/i18n/messages/pl.settings.ts](packages/ui/src/lib/i18n/messages/pl.settings.ts)
- [packages/ui/src/lib/i18n/messages/pl.ts](packages/ui/src/lib/i18n/messages/pl.ts)
- [packages/ui/src/lib/i18n/messages/pt-BR.settings.ts](packages/ui/src/lib/i18n/messages/pt-BR.settings.ts)
- [packages/ui/src/lib/i18n/messages/pt-BR.ts](packages/ui/src/lib/i18n/messages/pt-BR.ts)
- [packages/ui/src/lib/i18n/messages/tr.settings.ts](packages/ui/src/lib/i18n/messages/tr.settings.ts)
- [packages/ui/src/lib/i18n/messages/tr.ts](packages/ui/src/lib/i18n/messages/tr.ts)
- [packages/ui/src/lib/i18n/messages/uk.settings.ts](packages/ui/src/lib/i18n/messages/uk.settings.ts)
- [packages/ui/src/lib/i18n/messages/uk.ts](packages/ui/src/lib/i18n/messages/uk.ts)
- [packages/ui/src/lib/i18n/messages/zh-CN.settings.ts](packages/ui/src/lib/i18n/messages/zh-CN.settings.ts)
- [packages/ui/src/lib/i18n/messages/zh-CN.ts](packages/ui/src/lib/i18n/messages/zh-CN.ts)
- [packages/ui/src/lib/i18n/messages/zh-TW.settings.ts](packages/ui/src/lib/i18n/messages/zh-TW.settings.ts)
- [packages/ui/src/lib/i18n/messages/zh-TW.ts](packages/ui/src/lib/i18n/messages/zh-TW.ts)

</details>



This section documents the internationalization (`i18n`) and localization subsystem of OpenChamber. It details the baseline English dictionary, the `I18nKey` type contract, modular sub-dictionaries (`en.settings.ts`, `linear-issue-picker.i18n`, `linear-panel.i18n`), the ten-plus supported locales including `tr`, `nl`, `he`, and `ar`, the i18n runtime and store, VS Code `l10n` integration, and localized MDX documentation.

---

## 1. Baseline Dictionary and `I18nKey` Type Contract

The i18n system centers around a strict type contract defined by the baseline English dictionary `dict` object exported in `packages/ui/src/lib/i18n/messages/en.ts`. This dictionary acts as the master canonical set of all translatable UI string keys used throughout OpenChamber.

- **Baseline Dictionary (`en.ts`)**: It exports a `dict` object mapping keys to English strings [packages/ui/src/lib/i18n/messages/en.ts:31-106](). The keys cover core UI vocabulary such as session renaming actions, commit/pull request UI labels, chat live activity messages, terminal and chat context strings, language names, PWA prompts, layout tab labels, and extensive mobile onboarding and connection UI text. It incorporates modular sub-dictionaries (notably `settingsDict`, `linearIssuePickerI18n`, `referencePickerI18n`, `sessionMenuHintsI18n`, `linearPanelI18n`, `routingI18n`, `pluginPanelI18n`, `surfacePanelI18n`, `fileArtifactsI18n`, `usageStatsI18n`, `webSearchI18n`, `isolatedSpacesI18n`, `providersI18n`, `mcpGridI18n`, and `pluginsGridI18n`) for specialized UI areas [packages/ui/src/lib/i18n/messages/en.ts:1-29](). This baseline dictionary ensures a single source of truth for all supported i18n keys.

- **`I18nKey` Type**: The `I18nKey` is a TypeScript type representing the keys of the baseline `dict` object. It is imported by all non-English translation dictionaries to enforce full coverage and key consistency [packages/ui/src/lib/i18n/messages/zh-CN.ts:1-32]():

  ```typescript
  import type { I18nKey } from './en';
  export const dict: Record<I18nKey, string> = { ... };
  ```

  This approach guarantees that all locale dictionaries implement a `Record<I18nKey, string>`, catching missing or misspelled keys at compile-time, which maintains translation completeness.

Title: Natural Language Space to Code Entity Space for I18n Contracts
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        EN["English Baseline dict\n(packages/ui/src/lib/i18n/messages/en.ts)"]
        TR["Turkish locale dict\n(packages/ui/src/lib/i18n/messages/tr.ts)"]
        UK["Ukrainian locale dict\n(packages/ui/src/lib/i18n/messages/uk.ts)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        I18nKeyType["I18nKey type contract\n(packages/ui/src/lib/i18n/messages/en.ts)"]
        Runtime["i18n runtime\n(packages/ui/src/lib/i18n/runtime.ts)"]
        Store["i18n Zustand store\n(packages/ui/src/lib/i18n/store.ts)"]
    end

    EN -->|"Defines keys"| I18nKeyType
    I18nKeyType -->|"Enforces Record<I18nKey, string>"| TR
    I18nKeyType -->|"Enforces Record<I18nKey, string>"| UK
    TR -->|"Consumed by"| Runtime
    UK -->|"Consumed by"| Runtime
    Runtime -->|"Managed via"| Store
```
Sources: [packages/ui/src/lib/i18n/messages/en.ts:1-33](), [packages/ui/src/lib/i18n/messages/zh-CN.ts:1-32](), [packages/ui/src/lib/i18n/messages/uk.ts:1-32]()

---

## 2. Modular Sub-Dictionaries

To maintain manageable and logically grouped localization files, OpenChamber organizes i18n dictionaries into modular sub-dictionaries. These are composed and spread into the root locale dictionary [packages/ui/src/lib/i18n/messages/en.ts:1-29]().

- **Settings Sub-Dictionaries (`en.settings.ts` and locale variants)**: Define UI strings for various settings categories including visual behaviors, provider credentials (e.g., OpenCode Go tokens), language preferences, MCP servers, plugins, and more [packages/ui/src/lib/i18n/messages/zh-CN.settings.ts:1-115](). These are merged with the main dictionary for full coverage.

- **Specialized Sub-Dictionaries**:
  - `linear-issue-picker.i18n`: Contains strings related to the Linear issue picker modal and search interface [packages/ui/src/lib/i18n/messages/en.ts:2]()
  - `linear-panel.i18n`: Provides localized strings for the Linear workspace panel and issue linking [packages/ui/src/lib/i18n/messages/en.ts:6]()
  - `routing.i18n`, `pluginPanelI18n`, `surfacePanelI18n`, `fileArtifactsI18n`, `usageStatsI18n`, `websearch.i18n`, `isolatedSpacesI18n`, `providers.i18n`, `mcp-grid.i18n`, `plugins-grid.i18n`: Encapsulate domain-specific UI strings [packages/ui/src/lib/i18n/messages/en.ts:7-29]().

Each of these sub-dictionaries is imported and spread into the master `dict` object in `en.ts` and locale files, enabling modular, reusable, and maintainable translation management.

Title: Modular Sub-Dictionary Architecture Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Settings["Settings sub-dictionaries\n(en.settings.ts, zh-CN.settings.ts)"]
        IssuePicker["Linear Issue Picker i18n\n(linear-issue-picker.i18n)"]
        LinearPanel["Linear Panel i18n\n(linear-panel.i18n)"]
        Integration["Third-party integration i18n\n(third-party-integrations.i18n)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RootDict["Master dict object\n(en.ts, zh-CN.ts, etc)"]
    end

    Settings -->|"Spread (...) into"| RootDict
    IssuePicker -->|"Spread (...) into"| RootDict
    LinearPanel -->|"Spread (...) into"| RootDict
    Integration -->|"Referenced within settingsDict"| Settings
```
Sources: [packages/ui/src/lib/i18n/messages/en.ts:1-29](), [packages/ui/src/lib/i18n/messages/zh-CN.settings.ts:1-115](), [packages/ui/src/lib/i18n/messages/zh-CN.ts:1-78]()

---

## 3. Supported Locales and Localization Matrix

OpenChamber actively supports a comprehensive set of locales to serve a broad international audience. Each locale corresponds to a dictionary file in `packages/ui/src/lib/i18n/messages/`, strictly typed to `I18nKey` imported from the English baseline.

| Locale Code | Language Name | Dictionary File Reference |
|-------------|---------------|---------------------------|
| `en`        | English       | `en.ts` [packages/ui/src/lib/i18n/messages/en.ts:1]() |
| `de`        | German        | `de.ts` [packages/ui/src/lib/i18n/messages/de.ts:1]() |
| `fr`        | French        | `fr.ts` [packages/ui/src/lib/i18n/messages/fr.ts:1]() |
| `zh-CN`     | Chinese (Simplified) | `zh-CN.ts` [packages/ui/src/lib/i18n/messages/zh-CN.ts:1]() |
| `zh-TW`     | Chinese (Traditional) | `zh-TW.ts` [packages/ui/src/lib/i18n/messages/zh-TW.ts:1]() |
| `uk`        | Ukrainian     | `uk.ts` [packages/ui/src/lib/i18n/messages/uk.ts:1]() |
| `es`        | Spanish       | `es.ts` [packages/ui/src/lib/i18n/messages/es.ts:1]() |
| `pt-BR`     | Brazilian Portuguese | `pt-BR.ts` [packages/ui/src/lib/i18n/messages/pt-BR.ts:1]() |
| `ko`        | Korean        | `ko.ts` [packages/ui/src/lib/i18n/messages/ko.ts:1]() |
| `pl`        | Polish        | `pl.ts` [packages/ui/src/lib/i18n/messages/pl.ts:1]() |
| `ja`        | Japanese      | `ja.ts` [packages/ui/src/lib/i18n/messages/ja.ts:1]() |
| `tr`        | Turkish       | `tr.ts` |
| `nl`        | Dutch         | `nl.ts` |
| `he`        | Hebrew        | `he.ts` |
| `ar`        | Arabic        | `ar.ts` |

All locale dictionaries implement the `Record<I18nKey, string>` interface, ensuring no missing translations from the baseline key set. This guarantees safe and predictable string substitutions at runtime and prevents fallback surprises or missing label issues [packages/ui/src/lib/i18n/messages/zh-CN.ts:32](), [packages/ui/src/lib/i18n/messages/uk.ts:32]().

Sources: [packages/ui/src/lib/i18n/messages/en.ts:1-29](), [packages/ui/src/lib/i18n/messages/zh-CN.ts:1-32](), [packages/ui/src/lib/i18n/messages/uk.ts:1-32]()

---

## 4. i18n Runtime and Store

The core engine rendering localized strings dynamically to the React component tree consists of:

- **Runtime Utilities (`runtime.ts`)**: This module provides key runtime functions to translate string keys with optional parameter interpolation. It supports pluralization, fallback to English if a translation is missing, and string formatting based on runtime variables like `{count}`, `{version}`, etc. It manages the actual string lookup, parameter substitution, and caching for performance.

- **Zustand Store (`store.ts`)**: Manages the current user locale state, exposes React hooks for components to subscribe to locale changes, and persists user language preferences between sessions. This store enables React components to reactively update displayed texts when the active locale changes.

This layered approach abstracts away direct dictionary lookups, exposing hooks like `useTranslation()` or `t()`. Thus, switching locales dynamically triggers UI refreshes while guaranteeing type-safe usage of all translation keys.

Title: i18n Runtime and Store Flow
```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        ZustandStore["Zustand i18n store\n(packages/ui/src/lib/i18n/store.ts)"]
        RuntimeUtils["i18n runtime utils\n(packages/ui/src/lib/i18n/runtime.ts)"]
        ReactUI["React Component Tree/UI"]
    end

    ReactUI -->|"useTranslation() / t()"| ZustandStore
    ZustandStore -->|"Current locale dictionary"| RuntimeUtils
    RuntimeUtils -->|"Localized strings with params interpolated"| ReactUI
```
Sources: [packages/ui/src/lib/i18n/store.ts](), [packages/ui/src/lib/i18n/runtime.ts]()

---

## 5. VS Code Extension l10n Integration

OpenChamber's VS Code extension (`packages/vscode`) integrates native VS Code localization mechanisms with the shared UI i18n solution:

- **VS Code `l10n` Files**: The extension bundle includes typical VS Code localization JSON files such as `package.nls.json` (default English) and localized variants like `package.nls.tr.json` for Turkish.

- **Host-Webview Bridge**: The extension sets up synchronization of locale preferences from the native VS Code host environment to embedded React webviews (in `packages/vscode/webview/main.tsx`), using bridge modules like `packages/vscode/src/bridge.ts` and `packages/vscode/src/extension.ts`. This ensures the extension UI and the webviews share consistent locale and translation key usage, avoiding duplication of localization data and bridging native VS Code `l10n` with the React i18n store.

This design gives users a native experience with translated strings in the VS Code extension while leveraging the comprehensive shared i18n approach in React-based webviews.

Sources: [packages/vscode/src/extension.ts:1-75](), [packages/vscode/src/bridge.ts](), [packages/vscode/webview/main.tsx]()

---

## 6. Localized MDX Documentation and Contribution Conventions

- **Localized MDX Documentation**: The documentation site (`packages/docs`) supports multiple language folders reflecting the supported locales. Each locale folder contains MDX content localized to mirror the UI translation keys and content, enabling seamless documentation in user languages.

- **Adding New Translation Keys**:
  1. Add the new string key with its English value in the baseline dictionary (`en.ts` or `en.settings.ts` for settings) [packages/ui/src/lib/i18n/messages/en.ts:31-106]().
  2. The TypeScript `I18nKey` contract ensures all other locale dictionaries will require this key, allowing static type safety [packages/ui/src/lib/i18n/messages/zh-CN.ts:1-32]().
  3. Translate and add keys to other locale files accordingly to maintain completeness.

- **Adding New Locales**:
  1. Create a new locale file in `packages/ui/src/lib/i18n/messages/`, e.g., `nl.ts` or `tr.ts`.
  2. Import `I18nKey` from `en.ts` and export a `Record<I18nKey, string>` dictionary with translated keys [packages/ui/src/lib/i18n/messages/zh-CN.ts:1-32]().
  3. Add the new language name entry to the `settings.appearance.language.*` keys in `en.settings.ts` for inclusion in language dropdowns and UI [packages/ui/src/lib/i18n/messages/zh-CN.settings.ts:79-81]().
  4. Update the i18n store and locale picker to recognize the new locale.

These conventions maintain consistency, prevent runtime missing text keys, and ease future support and contributions for internationalization.

Sources: [packages/ui/src/lib/i18n/messages/en.ts:31-106](), [packages/ui/src/lib/i18n/messages/zh-CN.ts:1-32](), [packages/ui/src/lib/i18n/messages/zh-CN.settings.ts:79-81]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/chat/ModelControls.tsx](packages/ui/src/components/chat/ModelControls.tsx)
- [packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx](packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx)
- [packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx](packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx)
- [packages/ui/src/lib/opencode/client.test.ts](packages/ui/src/lib/opencode/client.test.ts)
- [packages/ui/src/lib/opencode/client.ts](packages/ui/src/lib/opencode/client.ts)
- [packages/ui/src/lib/opencode/events.test.ts](packages/ui/src/lib/opencode/events.test.ts)
- [packages/ui/src/lib/opencode/events.ts](packages/ui/src/lib/opencode/events.ts)
- [packages/ui/src/lib/sessionEvents.ts](packages/ui/src/lib/sessionEvents.ts)
- [packages/ui/src/stores/DOCUMENTATION.md](packages/ui/src/stores/DOCUMENTATION.md)
- [packages/ui/src/stores/useConfigStore.test.ts](packages/ui/src/stores/useConfigStore.test.ts)
- [packages/ui/src/stores/useConfigStore.ts](packages/ui/src/stores/useConfigStore.ts)
- [packages/ui/src/sync/DOCUMENTATION.md](packages/ui/src/sync/DOCUMENTATION.md)
- [packages/ui/src/sync/__tests__/issue-2039.test.ts](packages/ui/src/sync/__tests__/issue-2039.test.ts)
- [packages/ui/src/sync/__tests__/session-switch-resync.test.ts](packages/ui/src/sync/__tests__/session-switch-resync.test.ts)
- [packages/ui/src/sync/event-pipeline.test.ts](packages/ui/src/sync/event-pipeline.test.ts)
- [packages/ui/src/sync/event-pipeline.ts](packages/ui/src/sync/event-pipeline.ts)
- [packages/ui/src/sync/session-actions.test.ts](packages/ui/src/sync/session-actions.test.ts)
- [packages/ui/src/sync/session-actions.ts](packages/ui/src/sync/session-actions.ts)
- [packages/ui/src/sync/session-ui-store.test.js](packages/ui/src/sync/session-ui-store.test.js)
- [packages/ui/src/sync/session-ui-store.ts](packages/ui/src/sync/session-ui-store.ts)
- [packages/ui/src/sync/sync-context.tsx](packages/ui/src/sync/sync-context.tsx)

</details>



This page provides an overview of the Zustand-based store architecture in the OpenChamber `packages/ui` package. It describes which stores exist, their responsibilities, and key architectural patterns such as store splitting, selector hygiene, and the sync layer’s two-scope model managing directory-scoped and global session state. For detailed documentation of session and message state, see [Session and Message State](#4.1), and for UI and configuration state, see [UI and Configuration State](#4.2).

---

## Overview

All client-side UI state is managed using Zustand stores. The architecture divides state between **Standalone UI Stores**, which handle persisted visual preferences and configuration, and the **Sync Layer**, which connects incremental real-time session and domain data to the UI stores via an event pipeline.

The Sync Layer maintains two distinct scopes of session data:

- **Directory-scoped sync stores**: Per-directory state for sessions, messages, parts, permissions, and questions scoped to the current working directory (project or worktree). These are created lazily and backed by Server-Sent Events (SSE) or directory-scoped polling for live updates [packages/ui/src/sync/DOCUMENTATION.md:7-14]().

- **Global sessions cache**: Holds a broader, app-wide view of active and archived sessions used for the session sidebar and session retention cleanup [packages/ui/src/sync/DOCUMENTATION.md:15-24]().

This approach balances efficient live updates with comprehensive global awareness, reflecting different UI concerns [packages/ui/src/sync/DOCUMENTATION.md:7-40](), [packages/ui/src/sync/session-ui-store.ts:1-13]().

Sources:
- [packages/ui/src/sync/DOCUMENTATION.md:7-40]()
- [packages/ui/src/sync/session-ui-store.ts:1-13]()

---

## Store Inventory

| Store Name | Type | Scope | Responsibility |
|---|---|---|---|
| `useUIStore` | Standalone | Global | Manages theme, sidebar visibility, typography settings, and transient visual preferences [packages/ui/src/sync/session-ui-store.ts:64-64]() |
| `useConfigStore` | Standalone | Global | Holds AI providers, agent/model selection, TTS/STT and summarization settings [packages/ui/src/stores/useConfigStore.ts:51-66]() |
| `useInputStore` | Sync | App UI | Draft input text, attached files, synthetic parts, and input state management [packages/ui/src/sync/DOCUMENTATION.md:104-105]() |
| `useSessionUIStore` | Sync Facade | Global | Tracks active session, draft lifecycle, viewport anchors, abort prompts, and worktree metadata [packages/ui/src/sync/session-ui-store.ts:1-13]() |
| `useGlobalSessionsStore` | Sync | Global | Global authoritative session lists (active and archived) and session indexing for the sidebar UI [packages/ui/src/sync/DOCUMENTATION.md:15-24]() |
| `useDirectoryStore` | Standalone | Directory | Manages the active project directory and associated metadata [packages/ui/src/sync/session-ui-store.ts:30-30]() |
| `useSelectionStore` | Sync | App UI | Chooses models, agents, and variant selections for sessions and inputs [packages/ui/src/sync/session-ui-store.ts:92-92]() |
| `useSessionWorktreeStore` | Sync | Global | Authoritative for session-to-worktree attachments and metadata routing [packages/ui/src/sync/session-ui-store.ts:94-94]() |

Each store isolates clearly scoped concerns, facilitating modularity and performance [packages/ui/src/sync/session-ui-store.ts:1-13](), [packages/ui/src/sync/DOCUMENTATION.md:41-47](), [packages/ui/src/stores/useConfigStore.ts:51-66]().

Sources:
- [packages/ui/src/sync/session-ui-store.ts:1-13]()
- [packages/ui/src/sync/DOCUMENTATION.md:41-47]()
- [packages/ui/src/stores/useConfigStore.ts:51-66]()

---

## Store Splitting and Performance Patterns

The OpenChamber UI employs a store splitting pattern to minimize re-renders and improve responsiveness, which is critical when streaming large amounts of token data in real time:

- **Domain data stores** (sessions, messages, parts, permissions, questions) live in the sync child stores and are updated via the event pipeline [packages/ui/src/sync/DOCUMENTATION.md:7-14]().
- **Ephemeral UI state stores** (draft inputs, selections, viewport anchors) are separate and updated independently [packages/ui/src/sync/DOCUMENTATION.md:104-106]().
- **Selector hygiene** mandates that UI components subscribe only to narrowly scoped slices of a store to avoid unnecessary updates [packages/ui/src/sync/sync-context.tsx:2-4]().

Other important patterns include batched streaming updates, memory limits and eviction policies, bootstrap concurrency control via `ChildStoreManager`, and optimistic UI updates for session mutations [packages/ui/src/sync/session-actions.ts:1-5](), [packages/ui/src/sync/DOCUMENTATION.md:41-47]().

### Diagram: Event Handling to Store Update Flow

```mermaid
graph TD
    subgraph Natural_Language_Space
        EV[""SSEEventsOrWebSockets""]
        DIR[""DirectoryBootstrap""]
        INP[""UserInputAndAttachments""]
    end

    subgraph Code_Entity_Space
        SDK[""opencodeClient""]
        UIS[""useInputStore""]
        EP[""createEventPipeline""]
        CSM[""ChildStoreManager""]
    end

    EV -->|"Delivers event data"| SDK
    SDK -->|"Feeds events"| EP
    EP -->|"Updates sessions/messages"| CSM
    DIR -->|"Triggers directory store init"| CSM
    INP -->|"Manages user draft inputs"| UIS
```

Sources:
- [packages/ui/src/sync/sync-context.tsx:2-4]()
- [packages/ui/src/sync/session-actions.ts:1-5]()
- [packages/ui/src/sync/DOCUMENTATION.md:7-47]()
- [packages/ui/src/lib/opencode/client.ts:1-15]()

---

## The Sync Layer Two-Scope Model

To handle multiple open projects or worktrees efficiently, OpenChamber separates live session state into two scopes within the client:

- **Directory-scoped Sync Stores (Child Store per Directory)**: Each directory bootstraps an independent child store holding live sessions, messages, parts, permissions, questions, and session UI state relevant to that directory. These are created lazily only for directories currently opened or active in the runtime. This scope uses SSE/topic subscriptions from the backend scoped to the directory to minimize extraneous data [packages/ui/src/sync/DOCUMENTATION.md:7-14]().

- **Global Sessions Cache**: Maintains a comprehensive overview of all sessions opened at any time during application runtime with indexing for active, archived, and directory-organized sessions. This cache supports the session sidebar UI and global session retention rules [packages/ui/src/sync/DOCUMENTATION.md:15-24]().

- **Materialization and Reconciliation**: Incoming event deltas from SSE are applied through the event pipeline to directory-scoped stores using materialization, ensuring local UI consistency with the server event log [packages/ui/src/sync/sync-context.tsx:17-21]().

Sources:
- [packages/ui/src/sync/DOCUMENTATION.md:7-24]()
- [packages/ui/src/sync/sync-context.tsx:17-21]()

---

## Configuration and Environment Adaptation

The `useConfigStore` centralizes management of AI providers, model variants, agent selections, and runtime configuration. It adapts based on the runtime environment (Web, Desktop, VS Code) and interacts with persistence layers to save and load user and environment defaults [packages/ui/src/stores/useConfigStore.ts:51-66]().

- **Runtime API Bridges**: In VS Code, a webview-extension host bridge enables sync stores to call host services transparently [packages/ui/src/sync/session-ui-store.ts:42-42]().
- **Action Routing and SDK Calls**: Session and message actions, including slash command expansion and optimistic updates, are funneled through centralized functions that incorporate directory resolution and runtime key handling [packages/ui/src/sync/session-actions.ts:1-10]().

### Diagram: Configuration Resolution Flow

```mermaid
graph LR
    subgraph Natural_Language_Space
        VSC[""VSCodeRuntime""]
        WEB[""WebAPIRoutes""]
        DSK[""DesktopShell""]
    end

    subgraph Code_Entity_Space
        SUI[""useSessionUIStore""]
        ACT[""session-actions""]
        CLI[""opencodeClient""]
    end

    VSC --> SUI
    WEB --> SUI
    DSK --> SUI
    SUI --> ACT
    ACT --> CLI
```

Sources:
- [packages/ui/src/stores/useConfigStore.ts:51-66]()
- [packages/ui/src/sync/session-ui-store.ts:42-42]()
- [packages/ui/src/sync/session-actions.ts:1-10]()
- [packages/ui/src/lib/opencode/client.ts:1-15]()

---

## See Also

- [Session and Message State](#4.1) — Deep dive into sync domain stores (`useSessionStore`, `useMessageStore`), streaming batching, permission and question handling, session attention, event pipeline internals, and child store eviction.
- [UI and Configuration State](#4.2) — Detailed description of standalone UI stores (`useUIStore`, `useConfigStore`), contextual stores (`useProjectsStore`), and per-directory/global selection and display state stores.

---

Sources:
- [packages/ui/src/sync/session-ui-store.ts:1-13]()
- [packages/ui/src/sync/sync-context.tsx:1-25]()
- [packages/ui/src/sync/DOCUMENTATION.md:1-40]()
- [packages/ui/src/sync/session-actions.ts:1-15]()
- [packages/ui/src/stores/useConfigStore.ts:51-66]()
- [packages/ui/src/lib/opencode/client.ts:1-15]()

---

# Page: Session and Message State

# Session and Message State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/chat/DraftPresetChips.tsx](packages/ui/src/components/chat/DraftPresetChips.tsx)
- [packages/ui/src/components/chat/ModelControls.tsx](packages/ui/src/components/chat/ModelControls.tsx)
- [packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx](packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx)
- [packages/ui/src/components/chat/SessionErrorNotice.test.ts](packages/ui/src/components/chat/SessionErrorNotice.test.ts)
- [packages/ui/src/components/chat/SessionErrorNotice.tsx](packages/ui/src/components/chat/SessionErrorNotice.tsx)
- [packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx](packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx)
- [packages/ui/src/components/chat/components/LiveTurnActivity.tsx](packages/ui/src/components/chat/components/LiveTurnActivity.tsx)
- [packages/ui/src/components/chat/components/TurnMessageWindow.test.tsx](packages/ui/src/components/chat/components/TurnMessageWindow.test.tsx)
- [packages/ui/src/components/chat/components/TurnMessageWindow.tsx](packages/ui/src/components/chat/components/TurnMessageWindow.tsx)
- [packages/ui/src/components/chat/composer/state/__tests__/useComposerDraft.fork.test.ts](packages/ui/src/components/chat/composer/state/__tests__/useComposerDraft.fork.test.ts)
- [packages/ui/src/components/chat/composer/state/__tests__/useComposerDraft.retarget.test.ts](packages/ui/src/components/chat/composer/state/__tests__/useComposerDraft.retarget.test.ts)
- [packages/ui/src/components/chat/composer/state/useComposerDraft.ts](packages/ui/src/components/chat/composer/state/useComposerDraft.ts)
- [packages/ui/src/components/chat/lib/turns/turnMessageWindow.ts](packages/ui/src/components/chat/lib/turns/turnMessageWindow.ts)
- [packages/ui/src/components/chat/sessionErrorNoticeState.ts](packages/ui/src/components/chat/sessionErrorNoticeState.ts)
- [packages/ui/src/components/session/sidebar/list/useSidebarGroupStatus.test.tsx](packages/ui/src/components/session/sidebar/list/useSidebarGroupStatus.test.tsx)
- [packages/ui/src/components/session/sidebar/list/useSidebarGroupStatus.ts](packages/ui/src/components/session/sidebar/list/useSidebarGroupStatus.ts)
- [packages/ui/src/hooks/useGlobalSessionsPolling.test.ts](packages/ui/src/hooks/useGlobalSessionsPolling.test.ts)
- [packages/ui/src/hooks/useGlobalSessionsPolling.ts](packages/ui/src/hooks/useGlobalSessionsPolling.ts)
- [packages/ui/src/lib/opencode/client.test.ts](packages/ui/src/lib/opencode/client.test.ts)
- [packages/ui/src/lib/opencode/client.ts](packages/ui/src/lib/opencode/client.ts)
- [packages/ui/src/lib/opencode/events.test.ts](packages/ui/src/lib/opencode/events.test.ts)
- [packages/ui/src/lib/opencode/events.ts](packages/ui/src/lib/opencode/events.ts)
- [packages/ui/src/lib/opencode/messageCursor.test.ts](packages/ui/src/lib/opencode/messageCursor.test.ts)
- [packages/ui/src/lib/opencode/messageCursor.ts](packages/ui/src/lib/opencode/messageCursor.ts)
- [packages/ui/src/lib/opencode/model.ts](packages/ui/src/lib/opencode/model.ts)
- [packages/ui/src/lib/sessionEvents.ts](packages/ui/src/lib/sessionEvents.ts)
- [packages/ui/src/stores/DOCUMENTATION.md](packages/ui/src/stores/DOCUMENTATION.md)
- [packages/ui/src/stores/useConfigStore.test.ts](packages/ui/src/stores/useConfigStore.test.ts)
- [packages/ui/src/stores/useConfigStore.ts](packages/ui/src/stores/useConfigStore.ts)
- [packages/ui/src/stores/useGlobalSessionsStore-chats-root.test.ts](packages/ui/src/stores/useGlobalSessionsStore-chats-root.test.ts)
- [packages/ui/src/stores/useGlobalSessionsStore-races.test.ts](packages/ui/src/stores/useGlobalSessionsStore-races.test.ts)
- [packages/ui/src/stores/useGlobalSessionsStore.test.ts](packages/ui/src/stores/useGlobalSessionsStore.test.ts)
- [packages/ui/src/stores/useGlobalSessionsStore.ts](packages/ui/src/stores/useGlobalSessionsStore.ts)
- [packages/ui/src/sync/DOCUMENTATION.md](packages/ui/src/sync/DOCUMENTATION.md)
- [packages/ui/src/sync/__tests__/event-reducer.test.js](packages/ui/src/sync/__tests__/event-reducer.test.js)
- [packages/ui/src/sync/__tests__/interrupted-turn-tools.test.ts](packages/ui/src/sync/__tests__/interrupted-turn-tools.test.ts)
- [packages/ui/src/sync/__tests__/issue-2039.test.ts](packages/ui/src/sync/__tests__/issue-2039.test.ts)
- [packages/ui/src/sync/__tests__/materialization.test.ts](packages/ui/src/sync/__tests__/materialization.test.ts)
- [packages/ui/src/sync/__tests__/message-completion-status-poll.test.ts](packages/ui/src/sync/__tests__/message-completion-status-poll.test.ts)
- [packages/ui/src/sync/__tests__/session-switch-resync.test.ts](packages/ui/src/sync/__tests__/session-switch-resync.test.ts)
- [packages/ui/src/sync/attachment-files.test.ts](packages/ui/src/sync/attachment-files.test.ts)
- [packages/ui/src/sync/attachment-files.ts](packages/ui/src/sync/attachment-files.ts)
- [packages/ui/src/sync/directory-recovery-snapshots.test.ts](packages/ui/src/sync/directory-recovery-snapshots.test.ts)
- [packages/ui/src/sync/directory-recovery-snapshots.ts](packages/ui/src/sync/directory-recovery-snapshots.ts)
- [packages/ui/src/sync/document-attachments.test.ts](packages/ui/src/sync/document-attachments.test.ts)
- [packages/ui/src/sync/document-attachments.ts](packages/ui/src/sync/document-attachments.ts)
- [packages/ui/src/sync/event-pipeline.test.ts](packages/ui/src/sync/event-pipeline.test.ts)
- [packages/ui/src/sync/event-pipeline.ts](packages/ui/src/sync/event-pipeline.ts)
- [packages/ui/src/sync/event-reducer.test.ts](packages/ui/src/sync/event-reducer.test.ts)
- [packages/ui/src/sync/event-reducer.ts](packages/ui/src/sync/event-reducer.ts)
- [packages/ui/src/sync/input-store.test.ts](packages/ui/src/sync/input-store.test.ts)
- [packages/ui/src/sync/input-store.ts](packages/ui/src/sync/input-store.ts)
- [packages/ui/src/sync/interrupted-turn-recovery.test.ts](packages/ui/src/sync/interrupted-turn-recovery.test.ts)
- [packages/ui/src/sync/materialization.ts](packages/ui/src/sync/materialization.ts)
- [packages/ui/src/sync/session-actions.test.ts](packages/ui/src/sync/session-actions.test.ts)
- [packages/ui/src/sync/session-actions.ts](packages/ui/src/sync/session-actions.ts)
- [packages/ui/src/sync/session-cache-retention.test.ts](packages/ui/src/sync/session-cache-retention.test.ts)
- [packages/ui/src/sync/session-message-loader-lifecycle.test.ts](packages/ui/src/sync/session-message-loader-lifecycle.test.ts)
- [packages/ui/src/sync/session-message-loader.test.ts](packages/ui/src/sync/session-message-loader.test.ts)
- [packages/ui/src/sync/session-message-loader.ts](packages/ui/src/sync/session-message-loader.ts)
- [packages/ui/src/sync/session-ui-store.test.js](packages/ui/src/sync/session-ui-store.test.js)
- [packages/ui/src/sync/session-ui-store.ts](packages/ui/src/sync/session-ui-store.ts)
- [packages/ui/src/sync/streaming.test.ts](packages/ui/src/sync/streaming.test.ts)
- [packages/ui/src/sync/streaming.ts](packages/ui/src/sync/streaming.ts)
- [packages/ui/src/sync/sync-context.tsx](packages/ui/src/sync/sync-context.tsx)

</details>



## Purpose and Scope

This page documents the state management architecture for session and message state in OpenChamber. It covers key stores such as `useSessionStore` (mostly replaced by sync child stores and the global sessions store), `useMessageStore`, session types, streaming part batching, memory limits, permission and question handling, session attention states, sync stores including `session-ui-store`, `input-store`, `selection-store`, and `viewport-store`, the event pipeline with `event-reducer`, `event-pipeline`, session materialization, reconnect recovery, and the child-store/eviction system. The documentation provides detailed insight into the implementation, data flow, key functions and classes managing session lifecycle and synchronization with the OpenCode backend.

---

## 1. Core Store Architecture and Store Splitting Pattern

OpenChamber employs a layered Zustand-based state management architecture that distinctly separates **authoritative domain state** — sessions, messages, permissions, questions — from **ephemeral UI state** such as draft inputs and session selection.

Key components:

- **SyncProvider Context**  
  Exposes a `SyncRuntime` object defined in `packages/ui/src/sync/sync-context.tsx`, which contains:  
  - `ChildStoreManager` (from `packages/ui/src/sync/child-store.ts`) managing directory-scoped child stores, each maintaining live sessions, messages, parts, permissions, and related domain data scoped to a directory.  
  - `SessionMessageLoader` responsible for initial message loading, pagination, optimistic reconciliation, and caching per directory/session.

- **Store Splitting Pattern**  
  Domain data, which can update at high frequency (especially during AI token streaming), is split from ephemeral UI state such as drafts and selection to minimize React re-render overhead and improve responsiveness.

- **Directory Stores** hold domain data: sessions, messages, parts, permissions, questions, and forms scoped per directory.

- **Ephemeral UI Stores** hold UI state: current session selection, draft text, input attachments, abort signals, worktree metadata, voice state, selection state, and viewport memory.

### Diagram: Store Splitting and Runtime Context

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:RuntimeContext"
        A["SyncProvider Context"] --> B["SyncRuntime Object (sync-context.tsx)"]
    end

    subgraph "CodeEntitySpace:StoreManagers"
        B --> C["ChildStoreManager (child-store.ts)"]
        B --> D["SessionMessageLoader (session-message-loader.ts)"]
    end

    subgraph "CodeEntitySpace:DirectoryStores"
        C --> E["DirectoryStore Instance (per directory)"]
    end

    subgraph "CodeEntitySpace:EphemeralUIStores"
        G["useSessionUIStore (session-ui-store.ts)"]
        H["useInputStore (input-store.ts)"]
        I["useSelectionStore (selection-store.ts)"]
        J["useViewportStore (viewport-store.ts)"]
    end

    E -.-> G
    E -.-> H
    E -.-> I
    E -.-> J
```

This layered approach ensures performant handling of streaming token updates and frequent domain changes without blocking interactive UI features depending on ephemeral state.

Sources: [packages/ui/src/sync/sync-context.tsx:1-151](), [packages/ui/src/sync/child-store.ts:10-50](), [packages/ui/src/sync/session-ui-store.ts:1-154](), [packages/ui/src/sync/input-store.ts:1-164]()

---

## 2. Session and Message Synchronization and Two-Scope Model

OpenChamber implements **two distinct session data scopes** to balance live updates and global session management:

1. **Directory-scoped Sync Stores**  
   - Managed per directory by `ChildStoreManager`.  
   - Contain live domain data scoped to active directories: sessions, messages, parts, permissions, questions, forms.  
   - Backed by Server-Sent Events (SSE) streams or directory-scoped polling connected to the OpenCode backend.  
   - Public hooks like `useSessions()`, `getSyncSessions()`, and `getDirectoryState()` provide access.

2. **Global Sessions Cache**  
   - Managed by `useGlobalSessionsStore`.  
   - Maintains a global view of all sessions including active, archived, and unopened sessions, across all known directories.  
   - Used for UI sidebar lists, session retention policies, and global features.

The directory stores operate lazily per initialized directory and provide optimized live views, while the global store offers persistent, cold, and multi-directory coverage.

### Diagram: Session Data Scope Interaction

```mermaid
graph TD
    A["SSE / Polling Streaming"] --> B["Directory-scoped Sync Stores (ChildStoreManager)"]
    B --> C["Live Sessions/Messages/Permissions for initialized directories"]
    D["Global Sessions Store (useGlobalSessionsStore)"] --> E["All sessions: active, archived, unopened"]
    D -.-> B
    C -.-> D
```

Sources: [packages/ui/src/sync/DOCUMENTATION.md:7-40](), [packages/ui/src/sync/sync-context.tsx:8-23](), [packages/ui/src/stores/useGlobalSessionsStore.ts:1-60]()

---

## 3. Event Pipeline, Event Reducer, and Reconnect Recovery

OpenChamber’s real-time data synchronization follows an event-driven pipeline:

- **`event-pipeline.ts`**  
  - Manages transport connections (SSE, WebSocket) and incoming event translation.  
  - Normalizes raw wire events into `SyncEvent` objects.  
  - Coalesces event bursts per directory and batches them for state mutation.  
  - Employs scheduling with flush intervals (~100ms) and backpressure mechanisms.  
  - Handles reconnects, transport switching, and isolated space stream announcements.

- **`event-reducer.ts`**  
  - Processes `SyncEvent`s to immutably update directory state.  
  - Updates sessions, messages, message parts, permissions, status, and questions.  
  - Performs delta merging, detects stale or duplicate parts, and applies state patches.  
  - Integrates with permission auto-accept for VSCode runtime environments.

- **`reconnect-recovery.ts`**  
  - On reconnect or network visibility changes, identifies sessions missing full snapshots or with orphaned streaming parts.  
  - Coordinates with materialization to request backend snapshots to re-materialize consistent session state.  
  - Merges recovered snapshots back into directory stores.

### Diagram: Event Pipeline and Processing Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:EventTransport"
        A["SSE / WebSocket Stream"] --> B["createEventPipeline (event-pipeline.ts)"]
    end

    subgraph "CodeEntitySpace:EventNormalizationAndReduction"
        B --> C["Normalize & coalesce events (event-pipeline.ts)"]
        C --> D["reduceGlobalEvent / applyDirectoryEvent (event-reducer.ts)"]
    end

    subgraph "CodeEntitySpace:RecoveryAndMaterialization"
        D --> E["getReconnectCandidateSessionIds (reconnect-recovery.ts)"]
        E --> F["materializeSessionSnapshots (materialization.ts)"]
    end

    subgraph "CodeEntitySpace:Stores"
        F --> G["DirectoryStore State Update (sync-context.tsx)"]
    end
```

Sources: [packages/ui/src/sync/event-pipeline.ts:1-160](), [packages/ui/src/sync/event-reducer.ts:1-193](), [packages/ui/src/sync/reconnect-recovery.ts:1-50](), [packages/ui/src/sync/materialization.ts:1-40]()

---

## 4. Streaming Part Batching and Coalescing

AI-generated message streaming produces frequent incremental part updates, requiring efficient batching:

- Events related to streaming message parts are buffered for up to 100 ms (`FLUSH_FRAME_MS`) to coalesce multiple token updates before triggering React renders.
- When event queues experience backpressure (large queues), flush interval increases to 200 ms (`BACKPRESSURE_FLUSH_FRAME_MS`) to reduce CPU overhead.
- Event loop yielding (`STREAM_YIELD_MS = 8ms`) is employed during flushing to free UI updates.
- State tracking via `updateStreamingState()` marks which sessions and message parts are actively streaming, enabling UI streaming indicators.

This batching mitigates re-render churning and lag during ongoing token streams.

Sources: [packages/ui/src/sync/event-pipeline.ts:30-50](), [packages/ui/src/sync/sync-context.tsx:33]()

---

## 5. Sync Layer Stores

### 5.1 `useSessionUIStore` (session-ui-store.ts)

- Owns **ephemeral UI state related to sessions**:  
  - Current active session ID and worktree metadata.  
  - Draft inputs with lifecycle management including save, update, and optimistic sends.  
  - Abort tokens allowing user cancellations of sends/prompts.  
  - Session routing for message sends and forking behavior.  
  - Permission and question request/reply handling coordination.  
  - Interfaces with the authoritative `session-worktree-store` for session↔worktree attachments.  
  - Exposes actions defined in `session-actions.ts` that invoke SDK calls for session management.

### 5.2 `useInputStore` (input-store.ts)

- Holds draft input text, attached files, and synthetic context parts (e.g., system messages).  
- Manages attachment lifecycle including validation, conversion (e.g., HEIC to JPEG), and file metadata.  
- Supports integrations like VSCode draft and selection state synchronization.

### 5.3 `useSelectionStore` (selection-store.ts)

- Manages selection state per session of model, agent, and variant preferences.  
- Enables persistence and reconciliation of user choices for AI model configurations.

### 5.4 `useViewportStore` (viewport-store.ts)

- Tracks UI viewport scroll anchors and session scroll memory to restore scroll state on navigation.  
- Maintains loading indicators and flags for message fetching status.

Sources: [packages/ui/src/sync/session-ui-store.ts:1-154](), [packages/ui/src/sync/input-store.ts:1-164](), [packages/ui/src/sync/selection-store.ts:1-88](), [packages/ui/src/sync/viewport-store.ts:1-69]()

---

## 6. Memory Limits, Child Stores, and Eviction Architecture

To effectively use frontend memory and avoid bloat, OpenChamber employs limits and eviction:

| Parameter                 | Value                      | Description                                           |
|--------------------------|----------------------------|-------------------------------------------------------|
| `MAX_SESSIONS`           | 3                          | Maximum number of active sessions retaining full state in memory concurrently. |
| `DEFAULT_MESSAGE_LIMIT`  | 200                        | Number of messages fetched per session history window. |
| Background Trim Target   | ~120 messages (~60% limit) | Trimming target when background session memory is reduced. |
| `ZOMBIE_TIMEOUT`         | 10 minutes (600,000 ms)    | Time after which inactive sessions are automatically evicted from memory. |

The `ChildStoreManager` monitors these thresholds to garbage-collect inactive directory stores, prune message caches, and evict stale sessions.

Sources: [packages/ui/src/stores/types/sessionTypes.ts:50-90](), [packages/ui/src/sync/child-store.ts:10-50]()

---

## 7. Permission and Question Handling

OpenChamber integrates user permission and question workflows:

- **Permission Requests**:  
  Managed in `usePermissionStore`. Store holds pending permission requests and their status.  
  Supports automatic acceptance policies especially in VSCode environments (`processVSCodeReconciledPermissionAutoAccept`).  
  Permissions gate sensitive operations or upgraded capabilities per session.

- **Structured Questions**:  
  Modelled as `FormRequest` events linked to sessions.  
  User replies or rejections are dispatched through explicit SDK calls implemented in session actions.  
  Answers form part of logical blocking gatekeepers preventing unauthorized session progress.

This system ensures sensitive operations are user-approved and session agents pause until responses are delivered.

Sources: [packages/ui/src/sync/sync-context.tsx:60-76](), [packages/ui/src/sync/session-actions.test.ts:120-134]()

---

## 8. Session Attention States

Session statuses are tracked as `SessionStatus` objects representing attention reasons affecting UI and operations:

- States include:  
  - `idle`: no active operation running on the session.  
  - `busy`: currently processing a turn or another background task.  
  - `retry`: waiting with retry metadata after a failure.

- Special session attention reasons exist for stateful Git operations such as `merge`, `rebase`, or `cherry-pick` requiring user attention.

- Materialization identifies sessions with incomplete snapshots (e.g., missing messages or orphan deltas) or settled running tool parts to maintain consistent views.

The event reducer and materialization layers combine to generate and uphold these attention states for live session monitoring.

Sources: [packages/ui/src/sync/event-pipeline.ts:100-150](), [packages/ui/src/sync/event-reducer.ts:150-180](), [packages/ui/src/stores/types/sessionTypes.ts:1-15]()

---

## 9. Sync Stores and Materialization Workflow Summary

The collaboration of the above components forms a robust real-time synchronized session state subsystem:

- The **Event Pipeline** ingests and batches streaming events from the backend, turning them into `SyncEvent`s.  
- The **ChildStoreManager** maintains directory-scoped stores holding live session and message state.  
- **Ephemeral UI state** is independently managed to optimize interaction responsiveness.  
- Streaming part updates are batched and coalesced to reduce UI render overhead during token generation.  
- The **Event Reducer** applies immutable state patches based on events, maintaining eventual consistency.  
- **Reconnect Recovery** triggers session snapshot re-materialization to recover from partial or interrupted state.  
- **Permission and Question Handling** provide fine-grained user interaction gating on session operations.  
- **Memory Limits and Eviction Policies** protect runtime performance by managing session and message memory use.

### Diagram: Cross-Domain Entities to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL_Session["Session State and Metadata"]
        NL_Message["AI Message Stream and Parts"]
        NL_Permissions["Permission Requests and Replies"]
        NL_Questions["Structured Questions and Answers"]
        NL_Attention["Session Attention (Merge/Rebase etc)"]
    end

    subgraph "Code Modules and Stores"
        CE_SessionUI["useSessionUIStore (session-ui-store.ts)"]
        CE_Input["useInputStore (input-store.ts)"]
        CE_Selection["useSelectionStore (selection-store.ts)"]
        CE_Viewport["useViewportStore (viewport-store.ts)"]
        CE_ChildStores["ChildStoreManager & DirectoryStores (child-store.ts)"]
        CE_EventPipeline["createEventPipeline (event-pipeline.ts)"]
        CE_EventReducer["reduceGlobalEvent / applyDirectoryEvent (event-reducer.ts)"]
        CE_Materialization["materializeSessionSnapshots (materialization.ts)"]
        CE_ReconnectRecovery["getReconnectCandidateSessionIds (reconnect-recovery.ts)"]
    end

    NL_Session --> CE_ChildStores
    NL_Message --> CE_ChildStores
    NL_Permissions --> CE_ChildStores
    NL_Questions --> CE_ChildStores
    NL_Attention --> CE_EventReducer

    CE_EventPipeline --> CE_EventReducer
    CE_EventReducer --> CE_ChildStores
    CE_EventReducer --> CE_Materialization

    CE_Materialization --> CE_ChildStores
    CE_ReconnectRecovery --> CE_Materialization
    CE_ReconnectRecovery --> CE_EventPipeline

    NL_Session --> CE_SessionUI
    NL_Message --> CE_Input
    NL_Message --> CE_Selection
    NL_Message --> CE_Viewport
```

Sources: [packages/ui/src/sync/session-ui-store.ts:1-154](), [packages/ui/src/sync/input-store.ts:1-164](), [packages/ui/src/sync/selection-store.ts:1-88](), [packages/ui/src/sync/viewport-store.ts:1-69](), [packages/ui/src/sync/child-store.ts:10-50](), [packages/ui/src/sync/event-pipeline.ts:1-160](), [packages/ui/src/sync/event-reducer.ts:100-180](), [packages/ui/src/sync/materialization.ts:1-40](), [packages/ui/src/sync/reconnect-recovery.ts:1-50]()

---

# Summary

This page detailed the sophisticated event-driven architecture for OpenChamber's session and message state management:

- A robust event pipeline buffers, normalizes, and batches streaming events from backend sessions.  
- Domain state is segmented into directory-scoped child stores providing live state consistency.  
- Ephemeral UI state is split into separate stores for drafts, selections, and viewport tracking, optimizing UI responsiveness.  
- Streaming part batching reduces rendering overhead during token generation.  
- Memory use is controlled by enforced limits and eviction policies.  
- Permission and question handling facilitate user gating on sensitive interactions.  
- Session materialization and reconnect recovery enable robust fault tolerance during network disruptions.

Collectively, these constitute a critical subsystem sustaining OpenChamber's real-time conversational AI collaboration capabilities.

---

# Page: UI and Configuration State

# UI and Configuration State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/electron/opencode-cwd.mjs](packages/electron/opencode-cwd.mjs)
- [packages/electron/opencode-cwd.test.mjs](packages/electron/opencode-cwd.test.mjs)
- [packages/ui/src/apps/IpadSidebarResizeHandle.tsx](packages/ui/src/apps/IpadSidebarResizeHandle.tsx)
- [packages/ui/src/apps/MobileApp.tsx](packages/ui/src/apps/MobileApp.tsx)
- [packages/ui/src/apps/MobileFullscreenSurface.tsx](packages/ui/src/apps/MobileFullscreenSurface.tsx)
- [packages/ui/src/apps/MobileWorkspaceDrawer.tsx](packages/ui/src/apps/MobileWorkspaceDrawer.tsx)
- [packages/ui/src/apps/ipadSidebarResize.ts](packages/ui/src/apps/ipadSidebarResize.ts)
- [packages/ui/src/apps/useEdgeSwipe.test.tsx](packages/ui/src/apps/useEdgeSwipe.test.tsx)
- [packages/ui/src/apps/useEdgeSwipe.ts](packages/ui/src/apps/useEdgeSwipe.ts)
- [packages/ui/src/components/layout/ContextPanel.tsx](packages/ui/src/components/layout/ContextPanel.tsx)
- [packages/ui/src/components/layout/useSidebarPeek.ts](packages/ui/src/components/layout/useSidebarPeek.ts)
- [packages/ui/src/components/layout/zoneEscape.ts](packages/ui/src/components/layout/zoneEscape.ts)
- [packages/ui/src/components/mcp/McpDropdown.test.tsx](packages/ui/src/components/mcp/McpDropdown.test.tsx)
- [packages/ui/src/components/mcp/McpDropdown.tsx](packages/ui/src/components/mcp/McpDropdown.tsx)
- [packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx](packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx)
- [packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx](packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx)
- [packages/ui/src/components/sections/usage/UsageCard.tsx](packages/ui/src/components/sections/usage/UsageCard.tsx)
- [packages/ui/src/components/sections/usage/UsagePage.tsx](packages/ui/src/components/sections/usage/UsagePage.tsx)
- [packages/ui/src/components/sections/usage/UsageProgressBar.tsx](packages/ui/src/components/sections/usage/UsageProgressBar.tsx)
- [packages/ui/src/components/sections/usage/UsageSidebar.tsx](packages/ui/src/components/sections/usage/UsageSidebar.tsx)
- [packages/ui/src/components/session/DirectoryExplorerDialog.tsx](packages/ui/src/components/session/DirectoryExplorerDialog.tsx)
- [packages/ui/src/components/ui/MobileOverlayPanel.tsx](packages/ui/src/components/ui/MobileOverlayPanel.tsx)
- [packages/ui/src/lib/api/types.ts](packages/ui/src/lib/api/types.ts)
- [packages/ui/src/lib/debug.ts](packages/ui/src/lib/debug.ts)
- [packages/ui/src/lib/desktop.ts](packages/ui/src/lib/desktop.ts)
- [packages/ui/src/lib/directoryPersistence.ts](packages/ui/src/lib/directoryPersistence.ts)
- [packages/ui/src/lib/guests/surfaces.ts](packages/ui/src/lib/guests/surfaces.ts)
- [packages/ui/src/lib/ime.escapeSurfaces.test.ts](packages/ui/src/lib/ime.escapeSurfaces.test.ts)
- [packages/ui/src/lib/mobileBackLayers.test.ts](packages/ui/src/lib/mobileBackLayers.test.ts)
- [packages/ui/src/lib/mobileBackLayers.ts](packages/ui/src/lib/mobileBackLayers.ts)
- [packages/ui/src/lib/opencode/client.fs-home.test.ts](packages/ui/src/lib/opencode/client.fs-home.test.ts)
- [packages/ui/src/lib/persistence.test.ts](packages/ui/src/lib/persistence.test.ts)
- [packages/ui/src/lib/persistence.ts](packages/ui/src/lib/persistence.ts)
- [packages/ui/src/lib/quota/index.ts](packages/ui/src/lib/quota/index.ts)
- [packages/ui/src/lib/quota/utils.ts](packages/ui/src/lib/quota/utils.ts)
- [packages/ui/src/lib/settings/registry.ts](packages/ui/src/lib/settings/registry.ts)
- [packages/ui/src/lib/surfaces/DOCUMENTATION.md](packages/ui/src/lib/surfaces/DOCUMENTATION.md)
- [packages/ui/src/lib/surfaces/registry.test.ts](packages/ui/src/lib/surfaces/registry.test.ts)
- [packages/ui/src/lib/surfaces/registry.ts](packages/ui/src/lib/surfaces/registry.ts)
- [packages/ui/src/stores/instanceScopedStores.test.ts](packages/ui/src/stores/instanceScopedStores.test.ts)
- [packages/ui/src/stores/useDirectoryStore.home-in-flight.test.ts](packages/ui/src/stores/useDirectoryStore.home-in-flight.test.ts)
- [packages/ui/src/stores/useDirectoryStore.home.test.ts](packages/ui/src/stores/useDirectoryStore.home.test.ts)
- [packages/ui/src/stores/useDirectoryStore.stale-home.test.ts](packages/ui/src/stores/useDirectoryStore.stale-home.test.ts)
- [packages/ui/src/stores/useDirectoryStore.ts](packages/ui/src/stores/useDirectoryStore.ts)
- [packages/ui/src/stores/useMcpStore.ts](packages/ui/src/stores/useMcpStore.ts)
- [packages/ui/src/stores/usePluginsStore.test.ts](packages/ui/src/stores/usePluginsStore.test.ts)
- [packages/ui/src/stores/useProjectsStore.test.ts](packages/ui/src/stores/useProjectsStore.test.ts)
- [packages/ui/src/stores/useProjectsStore.ts](packages/ui/src/stores/useProjectsStore.ts)
- [packages/ui/src/stores/useProjectsStore.vscodeAddProject.test.ts](packages/ui/src/stores/useProjectsStore.vscodeAddProject.test.ts)
- [packages/ui/src/stores/useQuotaStore.test.ts](packages/ui/src/stores/useQuotaStore.test.ts)
- [packages/ui/src/stores/useQuotaStore.ts](packages/ui/src/stores/useQuotaStore.ts)
- [packages/ui/src/stores/useUIStore.contextPanel.test.ts](packages/ui/src/stores/useUIStore.contextPanel.test.ts)
- [packages/ui/src/stores/useUIStore.ts](packages/ui/src/stores/useUIStore.ts)
- [packages/ui/src/styles/mobile.css](packages/ui/src/styles/mobile.css)
- [packages/ui/src/sync/session-directory-resolution.ts](packages/ui/src/sync/session-directory-resolution.ts)
- [packages/ui/src/sync/sync-refs.ts](packages/ui/src/sync/sync-refs.ts)
- [packages/vscode/src/settings-registry.json](packages/vscode/src/settings-registry.json)
- [packages/web/bin/lib/cli-control.js](packages/web/bin/lib/cli-control.js)
- [packages/web/bin/lib/cli-control.test.js](packages/web/bin/lib/cli-control.test.js)
- [packages/web/server/index.js](packages/web/server/index.js)
- [packages/web/server/lib/opencode/DOCUMENTATION.md](packages/web/server/lib/opencode/DOCUMENTATION.md)
- [packages/web/server/lib/opencode/settings-helpers.js](packages/web/server/lib/opencode/settings-helpers.js)
- [packages/web/server/lib/opencode/settings-helpers.test.js](packages/web/server/lib/opencode/settings-helpers.test.js)
- [packages/web/server/lib/opencode/settings-registry.json](packages/web/server/lib/opencode/settings-registry.json)

</details>



## Purpose and Scope

This page documents the client-side state management architecture in OpenChamber, focusing on UI preferences, layout structures, AI model configurations, and supporting persistence layers. It covers `useUIStore` for theme, sidebar, and context-panel state; persistent settings mirrors; `useConfigStore` for provider/model/agent configuration and variant cycling; `contextStore`; TTS/summarization settings; `agentModelSelections`; `appearanceAutoSave`; project, directory, and session stores; auxiliary stores like `useSkillsStore`, `useQuotaStore`, and `useMcpStore`; and UI session display state. Details include implementation, data flow, interaction, and persistence strategies.

Sources: [packages/ui/src/stores/useUIStore.ts:1-161](), [packages/ui/src/stores/useConfigStore.ts:1-134](), [packages/ui/src/lib/persistence.ts:30-115]()

---

## 1. State Overview and Persistence Architecture

OpenChamber employs **Zustand** stores, particularly with the `persist` middleware, combined with safety mechanisms such as deferred safe JSON storage for managing UI, configuration, and related state across all supported platforms (web, desktop, VSCode, mobile). Core stores include:

- `useUIStore`: Manages UI state including theme, sidebar, panels.
- `useConfigStore`: Handles provider and model selections, agent-specific overrides, and TTS/Summarization settings.
- Supporting stores covering projects, directories, sessions, and auxiliary functionality.

### Persistence Architecture

- **Runtime-specific Persistence**: State is scoped and persisted per runtime instance using a unique runtime key for local storage keys. This enables distinct sessions for multiple environments.
- **Settings Mirrors**: Key settings are mirrored locally from server documents or runtime states into browser `localStorage` for fast reads and offline availability (`persistRuntimeSettingsMirror`).
- **Appearance Auto-Save**: Appearance-related settings are auto-saved with debounce to backend APIs or runtime persistent stores. Changes to theme or fonts trigger this.
- **Config Defaults Caching**: OpenChamber global defaults for AI providers and models are fetched and cached with freshness control.

### Diagram: Natural Language Space to Code Entity Space (Persistence & State)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLS_UI["User Interface & Theme Preferences"]
        NLS_Config["AI Provider & Model Configurations"]
        NLS_Mirror["Local Settings Mirror"]
    end

    subgraph "CodeEntitySpace"
        UIStore["useUIStore()"]
        ConfigStore["useConfigStore()"]
        Persistence["persistRuntimeSettingsMirror()"]
        LocalStorage["localStorage"]
        BackendAPI["PUT /api/config/settings"]
    end

    NLS_UI --> UIStore
    NLS_Config --> ConfigStore
    NLS_Mirror --> Persistence
    
    UIStore -->|"persist()"| LocalStorage
    ConfigStore -->|"persist()"| LocalStorage
    Persistence -->|"mirrored storage key"| LocalStorage
    Persistence -->|"debounced sync"| BackendAPI
```

Sources: [packages/ui/src/stores/useUIStore.ts:1-161](), [packages/ui/src/stores/useConfigStore.ts:1-134](), [packages/ui/src/lib/persistence.ts:35-115]()

---

## 2. `useUIStore` Layout, Theme, and Context Panel State

The `useUIStore` Zustand store manages a broad set of UI-related state aspects including:

- **Sidebar state**: collapsed/expanded (`sidebarCollapsed`), active section (`activeSection`), sorting preferences.
- **Context panel tabs and mode**: supports multiple tabs each with mode types such as `diff`, `walkthrough`, `file`, `context`, `chat`, `browser`, and more (`ContextPanelMode`).
- **Theme and appearance**: selected theme id and variant, use of the system theme, fonts (`uiFont`, `monoFont`), scaling, and desktop window controls.
- **Large text paste behavior**: user preference controlling how pasting large texts is handled (`LargeTextPasteBehavior`).
- **Persistence**: Synchronizes with `localStorage` and backend appearance settings.

### Sidebar State

- Collapsed (`sidebarCollapsed`) or expanded.
- Active section key (e.g., `'projects'`, `'sessions'`).
- Separate sorting orders for projects and worktrees.
- Boolean flags for grouping sessions in sidebar.

### Context Panel State

- Tabs modeled with type `ContextPanelTab` containing:
  - `id`: unique tab identifier.
  - `mode`: one of `ContextPanelMode` enums.
  - `targetPath`, `targetDirectory`: paths contextually related to the tab.
  - `dedupeKey`: key to avoid duplicate tabs.
  - Metadata such as session title fallback, read-only state, diff scope, and preview flags.
  - Each tab tracks a timestamp indicating last touched time for recency (`touchedAt`).

- Stores width and width fraction per mode as separate records.
- Widths are clamped via `clampContextEditorTreeWidth()` between 200 and 480 pixels for consistent UX.

### Theme and Appearance

- Uses `themeId`, `themeVariant` (`light` or `dark`), and `useSystemTheme` flags.
- Manages font preferences (`uiFont` and `monoFont`).
- Controls desktop window chrome: window controls position (`left` or `right`) and style (`classic` or `traffic-lights`).

### Appearance Auto-Save Mechanism

- Watches appearance-related fields for changes.
- Runs a debounced function which saves the appearance settings to backend or runtime APIs using calls like `updateDesktopSettings()`.

Sources: [packages/ui/src/stores/useUIStore.ts:1-161](), [packages/ui/src/lib/persistence.ts:35-115](), [packages/ui/src/lib/desktop.ts:80-120]()

---

## 3. `useConfigStore` Provider, Model, and Agent Selection with Variant Cycling

`useConfigStore` manages critical AI model and provider configuration, including the selection of AI models both globally and per-agent overrides, and variant cycling functionality.

### Provider and Model Metadata

- Holds the list of AI providers and their models loaded from backend or runtime.
- Tracks selected provider and model IDs (`providerId`, `modelId`), defaulting to `"opencode"` provider and `"big-pickle"` model if unspecified.

### Agent Model Selection

- Contains a map `agentModelSelections` which maps each AI agent ID to a selected provider and model combination.
- Provides function `resolveAgentModelSelection(agentId)` to get effective model selections with fallback to global defaults.

### Model Variant Cycling

- Supports cycling through available model variants per provider/model pair.
- Exposes utility functions to enumerate variants and select the next variant in a cycle.

### OpenChamber Defaults Fetching

- `fetchOpenChamberDefaults()` queries the backend for global configuration defaults.
- Employs caching with a freshness window (~5 minutes) and refreshes when the runtime environment changes (`runtimeKey`).

### TTS/Summarization and Speech Settings

- Holds Text-to-Speech (TTS) and Speech-to-Text (STT) service configurations (`sttProvider`, STT server URL, model, and language).
- Summarization settings include flags like `summarizeLastMessage` and thresholds controlling message length or age.

Sources: [packages/ui/src/stores/useConfigStore.ts:1-134](), [packages/ui/src/components/chat/ModelControls.tsx:30-102]()

---

## 4. `contextStore`, Summarization, and Voice / TTS Settings

### `contextStore`

- Facilitates resolving the current AI model and agent context for running actions.
- Works in coordination with `useConfigStore` to find the appropriate model/provider configuration based on the session, agent, or fallback global settings.

### Summarization and Voice Settings

- Summarization flags and thresholds control the triggering of session recaps after long conversations.
- Speech-to-Text and Text-to-Speech settings determine which platform (local or server) and which model implementations provide voice capabilities, surfaced through `VoiceSettings`.

Sources: [packages/ui/src/stores/useConfigStore.ts:39-80](), [packages/ui/src/components/chat/ModelControls.tsx:30-35](), [packages/ui/src/lib/desktop.ts:100-110]()

---

## 5. Project, Directory, and Global Session Stores

### `useProjectsStore`

- Manages a list of projects with metadata such as ID, directory paths, labels, colors, and icons.
- Supports project grouping modes in session navigation and sidebar display.

### `useDirectoryStore`

- Holds the currently active directory context (`lastDirectory`).
- Flags for visibility toggles such as showing hidden files (`directoryShowHidden`) or `.gitignore`-ignored files (`filesViewShowGitignored`).

### `useGlobalSessionsStore` and `useSessionDisplayStore`

- `useGlobalSessionsStore` aggregates user sessions across directories and runtimes.
- `useSessionDisplayStore` controls how sessions are sorted, grouped, and filtered visually in the sidebar (`sidebarSessionGroupingMode`, `sidebarProjectSortOrder`).

### Diagram: Natural Language Space to Code Entity Space (Directory & Projects)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLS_Proj["Project List & Metadata"]
        NLS_Dir["Active Directory & Visibility"]
        NLS_GlobalSess["Global Session Aggregator"]
    end

    subgraph "CodeEntitySpace"
        ProjectsStore["useProjectsStore()"]
        DirectoryStore["useDirectoryStore()"]
        GlobalSessionsStore["useGlobalSessionsStore()"]
        SessionDisplayStore["useSessionDisplayStore()"]
    end

    NLS_Proj --> ProjectsStore
    NLS_Dir --> DirectoryStore
    NLS_GlobalSess --> GlobalSessionsStore

    ProjectsStore <--> DirectoryStore
    GlobalSessionsStore <--> ProjectsStore
    SessionDisplayStore --> GlobalSessionsStore
```

Sources: [packages/ui/src/stores/useProjectsStore.ts](), [packages/ui/src/stores/useDirectoryStore.ts](), [packages/ui/src/stores/useGlobalSessionsStore.ts](), [packages/ui/src/stores/useSessionDisplayStore.ts](), [packages/ui/src/lib/persistence.ts:130-160]()

---

## 6. Auxiliary Stores: `useSkillsStore`, `useQuotaStore`, and `useMcpStore`

### `useSkillsStore`

- Maintains the AI skills installed or available in the system, managing conflicts and versioning.
- Powers the Skills Catalog user interface and installation workflows.

### `useQuotaStore`

- Keeps track of usage quotas and rate limit states from API providers.
- Maintains last fetched usage statistics and error flags, interfacing with billing and quota-aware UI components.

### `useMcpStore`

- Manages runtime connections and registrations with Model Context Protocol (MCP) servers.
- Stores caches tracking available runtime tools and agent states related to MCP.

Sources: [packages/ui/src/stores/useSkillsStore.ts:1-20](), [packages/ui/src/stores/useQuotaStore.ts:1-50](), [packages/ui/src/stores/useMcpStore.ts:1-50]()

---

## 7. Session Display Store

`useSessionDisplayStore` centralizes UI session sidebar state, including session grouping mode toggles, sorting orders applied to sessions and projects, and local filtering states for session lists.

Sources: [packages/ui/src/stores/useSessionDisplayStore.ts:1-50]()

---

# Page: Backend Services

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/ui/src/components/layout/ContextPanel.tsx](packages/ui/src/components/layout/ContextPanel.tsx)
- [packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx](packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx)
- [packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx](packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx)
- [packages/ui/src/lib/api/types.ts](packages/ui/src/lib/api/types.ts)
- [packages/ui/src/lib/desktop.ts](packages/ui/src/lib/desktop.ts)
- [packages/ui/src/lib/guests/surfaces.ts](packages/ui/src/lib/guests/surfaces.ts)
- [packages/ui/src/lib/persistence.test.ts](packages/ui/src/lib/persistence.test.ts)
- [packages/ui/src/lib/persistence.ts](packages/ui/src/lib/persistence.ts)
- [packages/ui/src/lib/settings/registry.ts](packages/ui/src/lib/settings/registry.ts)
- [packages/ui/src/lib/surfaces/DOCUMENTATION.md](packages/ui/src/lib/surfaces/DOCUMENTATION.md)
- [packages/ui/src/lib/surfaces/registry.test.ts](packages/ui/src/lib/surfaces/registry.test.ts)
- [packages/ui/src/lib/surfaces/registry.ts](packages/ui/src/lib/surfaces/registry.ts)
- [packages/ui/src/stores/useUIStore.contextPanel.test.ts](packages/ui/src/stores/useUIStore.contextPanel.test.ts)
- [packages/ui/src/stores/useUIStore.ts](packages/ui/src/stores/useUIStore.ts)
- [packages/vscode/README.md](packages/vscode/README.md)
- [packages/vscode/extension.jpg](packages/vscode/extension.jpg)
- [packages/vscode/src/opencode.ts](packages/vscode/src/opencode.ts)
- [packages/vscode/src/settings-registry.json](packages/vscode/src/settings-registry.json)
- [packages/web/README.md](packages/web/README.md)
- [packages/web/server/index.js](packages/web/server/index.js)
- [packages/web/server/lib/opencode/DOCUMENTATION.md](packages/web/server/lib/opencode/DOCUMENTATION.md)
- [packages/web/server/lib/opencode/auth-state-runtime.js](packages/web/server/lib/opencode/auth-state-runtime.js)
- [packages/web/server/lib/opencode/compatibility.js](packages/web/server/lib/opencode/compatibility.js)
- [packages/web/server/lib/opencode/compatibility.test.js](packages/web/server/lib/opencode/compatibility.test.js)
- [packages/web/server/lib/opencode/env-runtime.js](packages/web/server/lib/opencode/env-runtime.js)
- [packages/web/server/lib/opencode/env-runtime.test.js](packages/web/server/lib/opencode/env-runtime.test.js)
- [packages/web/server/lib/opencode/hmr-state-runtime.js](packages/web/server/lib/opencode/hmr-state-runtime.js)
- [packages/web/server/lib/opencode/hmr-state-runtime.test.js](packages/web/server/lib/opencode/hmr-state-runtime.test.js)
- [packages/web/server/lib/opencode/lifecycle.js](packages/web/server/lib/opencode/lifecycle.js)
- [packages/web/server/lib/opencode/lifecycle.test.js](packages/web/server/lib/opencode/lifecycle.test.js)
- [packages/web/server/lib/opencode/server-utils-runtime.js](packages/web/server/lib/opencode/server-utils-runtime.js)
- [packages/web/server/lib/opencode/server-utils-runtime.test.js](packages/web/server/lib/opencode/server-utils-runtime.test.js)
- [packages/web/server/lib/opencode/settings-helpers.js](packages/web/server/lib/opencode/settings-helpers.js)
- [packages/web/server/lib/opencode/settings-helpers.test.js](packages/web/server/lib/opencode/settings-helpers.test.js)
- [packages/web/server/lib/opencode/settings-registry.json](packages/web/server/lib/opencode/settings-registry.json)
- [packages/web/server/lib/opencode/v2-install.test.js](packages/web/server/lib/opencode/v2-install.test.js)

</details>



This page provides an overview of OpenChamber's server-side infrastructure components, which power the AI-assisted coding experience across multiple platforms. These backend services encompass the Express web server that exposes APIs and manages real-time communication; OpenCode process lifecycle management responsible for orchestrating the external AI backend process; the VS Code bridge layer that relays messages between the extension’s webview UI and native platform APIs; the quota provider system that tracks and enforces usage quotas for AI service providers; isolated spaces to support environment isolation; and specialized runtime modules implementing advanced features such as session assistance and agent control.

For comprehensive and in-depth technical documentation, please consult the dedicated child pages listed below:

- [Web Server API Reference](#5.1) — Detailed HTTP endpoint reference covering configuration, filesystem, Git, GitHub, terminal, notifications, tunnels, authentication, skills, session-folder management, and update routes. Also covers OpenCode proxying, lifecycle management, preview proxy, message queue runtime, and reverse-proxy design.
- [CLI and Updates](#5.2) — Documentation of the `openchamber` CLI commands (`serve`, `stop`, `restart`, `status`, `update`), daemon mode, instance tracking, package manager detection, update checks, and update dialog polling.
- [Quota Providers](#5.3) — Explains the quota provider abstraction including provider IDs, usage results, usage windows, authentication file parsing, provider fetch implementations, integration with VSCode, and pacing, tone, and time formatting utilities.
- [Session Assist and Small Model](#5.4) — Covers session assist runtime features such as idle timers, recap and suggestion generation, message freshness gating, along with the small model subsystem handling model resolution and input clamping, plus UI components and the session goals state machine.
- [Agent Control Tool and CLI](#5.5) — Describes the OpenChamber Control Service including typed action allowlists for sessions and worktrees, service validation and execution, authenticated CLI HTTP adapter routes, agent-tool adapter exposing filtered CLI actions, CLI subcommands, ephemeral loopback credentials, and session knowledge runtime.
- [Isolated Spaces](#5.6) — Details the isolated spaces subsystem including design, layouts, hardening, Docker and fake-Docker backends, release lifecycle, and related UI settings components.
- [Model Routing and Classification](#5.7) — Details the server-side routing subsystem (`packages/web/server/lib/routing`), routing page settings UI, routingApi client, and classification provider pages used for per-request model selection.

---

## Architecture Overview

OpenChamber's backend services are architected as modular runtimes integrating the external OpenCode AI backend process with UI clients across web, desktop, and VS Code platforms. The backend is primarily composed of a Node.js Express server (`packages/web/server/index.js`) that manages various runtimes for AI workflows, request handling, lifecycle orchestration, and real-time streaming.

In the VS Code extension environment, a dedicated bridge layer implemented in `packages/vscode/src/bridge.ts` handles message routing and delegates to domain-specific runtimes, enabling seamless native functionality from the webview UI.

The diagram below contextualizes these components, correlating natural language system names with code entities:

```mermaid
flowchart TD
  UI["packages/ui (React)"]

  subgraph "Web / Desktop Backend"
    WebServer["packages/web/server/index.js\n(Express app)"]
    OpenCodeProcess["OpenCode Process\n(packages/web/server/lib/opencode/lifecycle.js)"]
    CloudflareTunnel["packages/web/server/lib/tunnels/providers/cloudflare.js\n(Tunnel Provider)"]
    QuotaSystem["packages/web/server/lib/opencode/auth-state-runtime.js\n(Quota Provider System)"]
    SmallModel["packages/web/server/lib/small-model\n(Subsystem)"]
    ControlService["packages/web/server/lib/openchamber-control/service.js\n(Agent Control Service)"]
    IsolatedSpaces["packages/web/server/lib/spaces\n(Isolated Spaces Subsystem)"]
    
    WebServer --> OpenCodeProcess
    WebServer --> CloudflareTunnel
    WebServer --> QuotaSystem
    WebServer --> SmallModel
    WebServer --> ControlService
    WebServer --> IsolatedSpaces
  end

  subgraph "VS Code Extension"
    Bridge["packages/vscode/src/bridge.ts\n(Bridge Layer)"]
    OpenCodeManager["packages/vscode/src/opencode.ts\n(OpenCodeManager)"]
    VSCodeFS["packages/vscode/src/bridge-fs-runtime.ts\n(FS Bridge Runtime)"]

    Bridge --> OpenCodeManager
    Bridge --> VSCodeFS
  end

  UI --> WebServer
  UI --> Bridge
```

Sources:  
[packages/web/server/index.js:1-116](),  
[packages/vscode/src/bridge.ts:1-169](),  
[packages/ui/src/lib/api/types.ts:4-14]()

---

## Express Web Server

The Express server located at `packages/web/server/index.js` is the core backend runtime for web and desktop deployments. It provides:

- HTTP and WebSocket API endpoints supporting configuration, filesystem, Git, GitHub, terminal operations, notifications, tunnel management, authentication, skill orchestration, session-folder manipulation, and update routes.
- Lifecycle management for the OpenCode AI backend process, including spawning, monitoring, restart, and readiness detection.
- Integration with tunnel providers like Cloudflare and Ngrok for secure remote connectivity.
- Implementations of session assist features, session goal tracking, agent control API, terminal and dictation runtimes, message queueing, notification emitters, and other advanced services.
- Modular runtime pattern enabling individual features to operate as isolated components within the server.

### Server Core and Constants

The server defines key constants ensuring standardized operation, such as default listen port and health check intervals:

| Constant                | Value     | Description                                   |
|------------------------|-----------|-----------------------------------------------|
| `DEFAULT_PORT`          | `3000`    | Default HTTP server listening port            |
| `HEALTH_CHECK_INTERVAL` | `15000ms` | Interval for backend health check probes      |
| `SHUTDOWN_TIMEOUT`      | `10000ms` | Timeout duration for graceful server shutdown |

Sources:  
[packages/web/server/index.js:120-126]()

### Modular Runtime Architecture

OpenChamber backend implementations embrace a modular runtime architecture. Each feature set is encapsulated in a runtime module with a naming convention `createXYZRuntime()`. These modules register middleware, routes, event handlers, and manage internal state. This keeps the backend scalable and maintainable by isolating feature concerns.

```mermaid
flowchart LR
  Entry["packages/web/server/index.js\n(Express app)"]

  subgraph "OpenCode Lifecycle"
    Lifecycle["packages/web/server/lib/opencode/lifecycle.js\ncreateOpenCodeLifecycleRuntime()"]
    Startup["packages/web/server/lib/opencode/server-startup-runtime.js\ncreateServerStartupRuntime()"]
    Shutdown["packages/web/server/lib/opencode/shutdown-runtime.js\ncreateGracefulShutdownRuntime()"]
  end

  subgraph "Session Intelligence"
    SessionAssist["packages/web/server/lib/session-assist/runtime.js\ncreateSessionAssistRuntime()"]
    SessionGoal["packages/web/server/lib/session-goal/runtime.js\ncreateSessionGoalRuntime()"]
    SessionKnowledge["packages/web/server/lib/session-knowledge/runtime.js\ncreateSessionKnowledgeRuntime()"]
  end

  subgraph "Tunnel Management"
    TunnelRegistry["packages/web/server/lib/tunnels/registry.js\ncreateTunnelProviderRegistry()"]
    TunnelWiring["packages/web/server/lib/opencode/tunnel-wiring-runtime.js\ncreateTunnelWiringRuntime()"]
    CloudflareProvider["packages/web/server/lib/tunnels/providers/cloudflare.js\ncreateCloudflareTunnelProvider()"]
  end

  subgraph "Control and Agent Tool"
    ControlService["packages/web/server/lib/openchamber-control/service.js\ncreateOpenChamberControlService()"]
    AgentTool["packages/web/server/lib/agent-tool/runtime.js\ncreateAgentToolRuntime()"]
  end

  subgraph "Other Backend Runtimes"
    NotificationEmitter["packages/web/server/lib/notifications/emitter-runtime.js\ncreateNotificationEmitterRuntime()"]
    TerminalRuntime["packages/web/server/lib/terminal/runtime.js\ncreateTerminalRuntime()"]
    DictationRuntime["packages/web/server/lib/dictation/runtime.js\ncreateDictationRuntime()"]
    MessageQueue["packages/web/server/lib/message-queue/runtime.js\ncreateMessageQueueRuntime()"]
    SettingsRuntime["packages/web/server/lib/opencode/settings-runtime.js\ncreateSettingsRuntime()"]
  end

  Entry --> Lifecycle
  Entry --> Startup
  Entry --> Shutdown
  Entry --> SessionAssist
  Entry --> SessionGoal
  Entry --> SessionKnowledge
  Entry --> TunnelRegistry
  Entry --> TunnelWiring
  Entry --> ControlService
  Entry --> AgentTool
  Entry --> NotificationEmitter
  Entry --> TerminalRuntime
  Entry --> DictationRuntime
  Entry --> MessageQueue
  Entry --> SettingsRuntime
```

Sources:  
[packages/web/server/index.js:1-117,40-78](),  
[packages/web/server/lib/opencode/DOCUMENTATION.md:1-54]()

### Key Functional Areas

- **OpenCode Process Lifecycle Management**  
  The lifecycle runtime (`createOpenCodeLifecycleRuntime`) handles spawning the `opencode` binary process, manages health checks, handles graceful restarts, and performs directory warm-up post-startup to optimize performance on the first request [packages/web/server/lib/opencode/lifecycle.js:1-171](). For details, see [CLI and Updates](#5.2).

- **Session Assist and Goals**  
  Runtime modules support smart session features: the Session Assist runtime manages idle timers, message recap and suggestion generation; the Session Goal runtime handles AI-driven goal progress tracking, including a finite state machine for goal states [packages/web/server/index.js:89-90](). For details, see [Session Assist and Small Model](#5.4).

- **Settings and Configuration Management**  
  A dedicated settings runtime normalizes configuration and exposes REST endpoints for `PUT /api/config/settings`, managing user preferences and project-level overrides [packages/web/server/lib/opencode/DOCUMENTATION.md:26-30](). For details, see [Web Server API Reference](#5.1).

- **Terminal and Dictation Services**  
  The terminal runtime runs PTY-backed shell sessions accessible via API, supporting interactive and command modes. The dictation runtime offers speech-to-text streaming integration for voice input [packages/web/server/index.js:45-46](). For details, see [Web Server API Reference](#5.1).

- **Agent Control Service and CLI Adapter**  
  The control service runtime manages authentication and execution for session, worktree, and scheduled task actions via an allowlist model [packages/web/server/index.js:96-98](). For details, see [Agent Control Tool and CLI](#5.5).

- **Tunnels and Reverse Proxy Management**  
  A tunnel provider registry runtime manages available tunnel solutions; wiring runtimes integrate providers such as Cloudflare and Ngrok, facilitating secure external TCP/HTTP access to local services [packages/web/server/index.js:17-20](). For details, see [Web Server API Reference](#5.1).

Developers seeking detailed API routes, configurations, and endpoint descriptions should refer to the [Web Server API Reference](#5.1) and [CLI and Updates](#5.2) child pages.

Sources:  
[packages/web/server/index.js:40-90](),  
[packages/web/server/lib/opencode/lifecycle.js:1-171](),  
[packages/web/server/lib/opencode/DOCUMENTATION.md:1-30]()

---

## VS Code Bridge Layer

The VS Code extension uses a specialized backend bridge runtime implemented in `packages/vscode/src/bridge.ts` to route messages from the VS Code Webview UI to native VS Code APIs or long-running background services.

The bridge receives `BridgeRequest` messages via a generic handler, then delegates them across domain-specific runtimes:

- Filesystem operations (`bridge-fs-runtime.ts`)
- Git commands, including special Git handling (`bridge-git-runtime.ts` and `bridge-git-special-runtime.ts`)
- Configuration (`bridge-config-runtime.ts`)
- System-level APIs (`bridge-system-runtime.ts`)
- Proxy services (`bridge-proxy-runtime.ts`)
- Permission auto-accept and related policies

### Bridge Communication Flow

```mermaid
flowchart LR
  UI["VS Code Webview (Frontend)"]
  Bridge["packages/vscode/src/bridge.ts\n(handleBridgeMessage)"]
  GitStandard["packages/vscode/src/bridge-git-runtime.ts"]
  GitSpecial["packages/vscode/src/bridge-git-special-runtime.ts"]
  FS["packages/vscode/src/bridge-fs-runtime.ts"]
  Config["packages/vscode/src/bridge-config-runtime.ts"]
  System["packages/vscode/src/bridge-system-runtime.ts"]
  Proxy["packages/vscode/src/bridge-proxy-runtime.ts"]
  PermissionAutoAccept["packages/vscode/src/bridge-permission-auto-accept-runtime.ts"]

  UI -->|"BridgeRequest"| Bridge
  Bridge --> GitStandard
  Bridge --> GitSpecial
  Bridge --> FS
  Bridge --> Config
  Bridge --> System
  Bridge --> Proxy
  Bridge --> PermissionAutoAccept
```

Additionally, the bridge layer integrates with an instance of `OpenCodeManager` (from `packages/vscode/src/opencode.ts`) to handle lifecycle management of the OpenCode binary specific to the VS Code environment, including spawn, restart, and version checks [packages/vscode/src/opencode.ts:71-88]().

Sources:  
[packages/vscode/src/bridge.ts:1-169](),  
[packages/vscode/src/opencode.ts:71-88]()

---

## Quota Providers and Usage Management

OpenChamber implements a quota provider system tracking usage limits across different AI service providers to enforce access policies and alert users.

Highlights include:

- **Core Types and Models**: `QuotaProviderId`, `ProviderResult`, and `UsageWindow` types model provider identification and usage periods.
- **Authentication**: Credentials and authorization are loaded from structured files such as `auth.json`, supporting dynamic updates and per-provider auth details.
- **Fetch Functions**: Dedicated fetching functions implement quota requests for providers like Hyper, DeepSeek, OpenCode-Go, and others.
- **VS Code Mirroring**: The VS Code extension maintains a mirror of quota provider states for responsive UI presentation and synchronization.
- **Utility Libraries**: Helper utilities format pacing, tone, and time displays, enhancing the readability of quota usage in settings and session UIs.

For implementation details including models and fetch logic, see [Quota Providers](#5.3).

Sources:  
[packages/web/server/index.js:52-54,59-61](),  
[packages/ui/src/lib/desktop.ts:41-44]()

---

## Specialized Runtime Modules

Beyond core services, several specialized runtime modules enhance OpenChamber’s feature set with AI-centric and integration capabilities:

- **Small Model Subsystem**  
  Located under `packages/web/server/lib/small-model`, this subsystem manages AI model resolution chains, provider-specific authentication formats, input clamping, and exposes `/api/small-model` REST routes [packages/web/server/index.js:85](). For details, see [Session Assist and Small Model](#5.4).

- **Real-time Event Streaming**  
  Modules such as `createGlobalMessageStreamHub()` and `createMessageStreamWsRuntime()` coordinate server-sent events (SSE) and WebSocket streams. They debounce, coalesce, and proxy event streams upstream and into connected VS Code webviews, enabling a live synchronization pipeline [packages/web/server/index.js:47-55](). For details, see [Web Server API Reference](#5.1).

- **Startup Pipeline**  
  The `createStartupPipelineRuntime()` controls the ordered initialization of backend runtimes ensuring deterministic startup and dependencies among runtime modules during the server boot sequence [packages/web/server/index.js:101](). For details, see [Web Server API Reference](#5.1).

- **Isolated Spaces Subsystem**  
  The isolated spaces feature (implemented inside `packages/web/server/lib/spaces`) provides environment sandboxing for terminal sessions, filesystem isolation, and runtime hardening. It supports backends such as Docker and fake Docker for testing and secure multi-tenant use [packages/web/server/index.js:4-10](). For details, see [Isolated Spaces](#5.6).

- **Model Routing and Classification**  
  The routing subsystem (`packages/web/server/lib/routing`) handles classifier testing and dynamic model routing per request [packages/web/server/index.js:112-113](). For details, see [Model Routing and Classification](#5.7).

These runtimes form the glue that connects AI-powered features, native system integration, and user-facing capabilities of OpenChamber’s backend.

Sources:  
[packages/web/server/index.js:44-116](),  
[packages/web/server/lib/opencode/DOCUMENTATION.md:33-54]()

---

# Page: Web Server API Reference

# Web Server API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/electron/scripts/prepare-opencode-cli.mjs](packages/electron/scripts/prepare-opencode-cli.mjs)
- [packages/ui/src/components/sections/openchamber/OpenCodeCliSettings.tsx](packages/ui/src/components/sections/openchamber/OpenCodeCliSettings.tsx)
- [packages/ui/src/lib/platform.ts](packages/ui/src/lib/platform.ts)
- [packages/vscode/README.md](packages/vscode/README.md)
- [packages/vscode/extension.jpg](packages/vscode/extension.jpg)
- [packages/vscode/src/bridge-project-setup-runtime.ts](packages/vscode/src/bridge-project-setup-runtime.ts)
- [packages/vscode/src/bridge-system-runtime.test.js](packages/vscode/src/bridge-system-runtime.test.js)
- [packages/vscode/src/bridge-system-runtime.ts](packages/vscode/src/bridge-system-runtime.ts)
- [packages/vscode/src/opencode-upgrade-runtime.test.ts](packages/vscode/src/opencode-upgrade-runtime.test.ts)
- [packages/vscode/src/opencode-upgrade-runtime.ts](packages/vscode/src/opencode-upgrade-runtime.ts)
- [packages/vscode/src/opencode.ts](packages/vscode/src/opencode.ts)
- [packages/vscode/src/opencodeConfig-npm-registry.test.ts](packages/vscode/src/opencodeConfig-npm-registry.test.ts)
- [packages/vscode/src/opencodeConfig.config-parse.test.ts](packages/vscode/src/opencodeConfig.config-parse.test.ts)
- [packages/vscode/src/opencodeConfig.entity-v2.test.ts](packages/vscode/src/opencodeConfig.entity-v2.test.ts)
- [packages/vscode/src/opencodeConfig.providers.test.ts](packages/vscode/src/opencodeConfig.providers.test.ts)
- [packages/vscode/src/opencodeConfig.skills.test.js](packages/vscode/src/opencodeConfig.skills.test.js)
- [packages/vscode/src/opencodeConfig.ts](packages/vscode/src/opencodeConfig.ts)
- [packages/vscode/src/opencodeConfigTestHome.ts](packages/vscode/src/opencodeConfigTestHome.ts)
- [packages/vscode/src/project-setup.test.ts](packages/vscode/src/project-setup.test.ts)
- [packages/web/README.md](packages/web/README.md)
- [packages/web/server/lib/agent-memory/actions.js](packages/web/server/lib/agent-memory/actions.js)
- [packages/web/server/lib/agent-memory/actions.test.js](packages/web/server/lib/agent-memory/actions.test.js)
- [packages/web/server/lib/agent-memory/runtime.js](packages/web/server/lib/agent-memory/runtime.js)
- [packages/web/server/lib/agent-memory/runtime.test.js](packages/web/server/lib/agent-memory/runtime.test.js)
- [packages/web/server/lib/opencode/atomic-write.d.ts](packages/web/server/lib/opencode/atomic-write.d.ts)
- [packages/web/server/lib/opencode/atomic-write.js](packages/web/server/lib/opencode/atomic-write.js)
- [packages/web/server/lib/opencode/auth-state-runtime.js](packages/web/server/lib/opencode/auth-state-runtime.js)
- [packages/web/server/lib/opencode/bootstrap-runtime.js](packages/web/server/lib/opencode/bootstrap-runtime.js)
- [packages/web/server/lib/opencode/compatibility.js](packages/web/server/lib/opencode/compatibility.js)
- [packages/web/server/lib/opencode/compatibility.test.js](packages/web/server/lib/opencode/compatibility.test.js)
- [packages/web/server/lib/opencode/config-entity-v2.test.js](packages/web/server/lib/opencode/config-entity-v2.test.js)
- [packages/web/server/lib/opencode/core-routes.js](packages/web/server/lib/opencode/core-routes.js)
- [packages/web/server/lib/opencode/core-routes.test.js](packages/web/server/lib/opencode/core-routes.test.js)
- [packages/web/server/lib/opencode/env-runtime.js](packages/web/server/lib/opencode/env-runtime.js)
- [packages/web/server/lib/opencode/env-runtime.test.js](packages/web/server/lib/opencode/env-runtime.test.js)
- [packages/web/server/lib/opencode/feature-routes-runtime.js](packages/web/server/lib/opencode/feature-routes-runtime.js)
- [packages/web/server/lib/opencode/hmr-state-runtime.js](packages/web/server/lib/opencode/hmr-state-runtime.js)
- [packages/web/server/lib/opencode/hmr-state-runtime.test.js](packages/web/server/lib/opencode/hmr-state-runtime.test.js)
- [packages/web/server/lib/opencode/lifecycle.js](packages/web/server/lib/opencode/lifecycle.js)
- [packages/web/server/lib/opencode/lifecycle.test.js](packages/web/server/lib/opencode/lifecycle.test.js)
- [packages/web/server/lib/opencode/mcp-folder-config.test.js](packages/web/server/lib/opencode/mcp-folder-config.test.js)
- [packages/web/server/lib/opencode/mcp.js](packages/web/server/lib/opencode/mcp.js)
- [packages/web/server/lib/opencode/npm-registry-config.d.ts](packages/web/server/lib/opencode/npm-registry-config.d.ts)
- [packages/web/server/lib/opencode/npm-registry-config.js](packages/web/server/lib/opencode/npm-registry-config.js)
- [packages/web/server/lib/opencode/npm-registry-config.test.js](packages/web/server/lib/opencode/npm-registry-config.test.js)
- [packages/web/server/lib/opencode/plugin-spec.d.ts](packages/web/server/lib/opencode/plugin-spec.d.ts)
- [packages/web/server/lib/opencode/project-directory-runtime.js](packages/web/server/lib/opencode/project-directory-runtime.js)
- [packages/web/server/lib/opencode/project-directory-runtime.test.js](packages/web/server/lib/opencode/project-directory-runtime.test.js)
- [packages/web/server/lib/opencode/providers.js](packages/web/server/lib/opencode/providers.js)
- [packages/web/server/lib/opencode/providers.test.js](packages/web/server/lib/opencode/providers.test.js)
- [packages/web/server/lib/opencode/proxy-agent-wiring.test.js](packages/web/server/lib/opencode/proxy-agent-wiring.test.js)
- [packages/web/server/lib/opencode/proxy-session-upstream-timeout.test.js](packages/web/server/lib/opencode/proxy-session-upstream-timeout.test.js)
- [packages/web/server/lib/opencode/proxy.js](packages/web/server/lib/opencode/proxy.js)
- [packages/web/server/lib/opencode/proxy.test.js](packages/web/server/lib/opencode/proxy.test.js)
- [packages/web/server/lib/opencode/routes-upgrade.test.js](packages/web/server/lib/opencode/routes-upgrade.test.js)
- [packages/web/server/lib/opencode/routes.js](packages/web/server/lib/opencode/routes.js)
- [packages/web/server/lib/opencode/server-utils-runtime.js](packages/web/server/lib/opencode/server-utils-runtime.js)
- [packages/web/server/lib/opencode/server-utils-runtime.test.js](packages/web/server/lib/opencode/server-utils-runtime.test.js)
- [packages/web/server/lib/opencode/settings-runtime.js](packages/web/server/lib/opencode/settings-runtime.js)
- [packages/web/server/lib/opencode/settings-runtime.test.js](packages/web/server/lib/opencode/settings-runtime.test.js)
- [packages/web/server/lib/opencode/shared.js](packages/web/server/lib/opencode/shared.js)
- [packages/web/server/lib/opencode/shared.test.js](packages/web/server/lib/opencode/shared.test.js)
- [packages/web/server/lib/opencode/tunnel-auth.js](packages/web/server/lib/opencode/tunnel-auth.js)
- [packages/web/server/lib/opencode/upgrade-capability.js](packages/web/server/lib/opencode/upgrade-capability.js)
- [packages/web/server/lib/opencode/v2-install.d.ts](packages/web/server/lib/opencode/v2-install.d.ts)
- [packages/web/server/lib/opencode/v2-install.js](packages/web/server/lib/opencode/v2-install.js)
- [packages/web/server/lib/opencode/v2-install.test.js](packages/web/server/lib/opencode/v2-install.test.js)
- [packages/web/server/lib/projects/DOCUMENTATION.md](packages/web/server/lib/projects/DOCUMENTATION.md)
- [packages/web/server/lib/projects/project-id.js](packages/web/server/lib/projects/project-id.js)
- [packages/web/server/opencode-proxy.test.js](packages/web/server/opencode-proxy.test.js)

</details>



This document provides a comprehensive technical reference for the HTTP endpoints, middleware, and runtime components implemented in the OpenChamber web server, located primarily in `packages/web/server`. It covers the core and feature routes, services for config, filesystem, Git, GitHub, terminal, notifications, tunnels, authentication, skills, session folders, and update mechanics. Further, it details OpenCode reverse proxying, the lifecycle and environment runtimes for OpenCode backend process management, preview proxy runtime, and the reverse-proxy/relay design.

---

## Server Architecture and Startup Pipeline

OpenChamber’s server is an Express application that integrates with various client platform packages and internally manages the OpenCode AI backend. It is organized around runtime factories for modularity, extensibility, and separation of concerns. The primary runtime components coordinate terminal interfaces, real-time event streaming, authentication layers, tunnel handling, and lifecycle supervision for the OpenCode backend.

```mermaid
graph TD
  Index["packages/web/server/index.js"]
  StartupPipeline["createStartupPipelineRuntime"]
  TerminalRuntime["createTerminalRuntime"]
  MessageStreamRuntime["createMessageStreamWsRuntime"]
  UiAuth["createUiAuth"]
  TunnelAuth["createTunnelAuth"]
  LifecycleRuntime["createOpenCodeLifecycleRuntime"]

  Index -->|"initializes"| StartupPipeline
  StartupPipeline -->|"spawns"| TerminalRuntime
  StartupPipeline -->|"spawns"| MessageStreamRuntime
  Index -->|"secures via"| UiAuth
  Index -->|"secures via"| TunnelAuth
  StartupPipeline -->|"invokes lifecycle"| LifecycleRuntime
  TerminalRuntime -->|"manages pseudoterminals"| PTYBackend["node-pty or bun-pty"]
  MessageStreamRuntime -->|"proxies SSE events"| OpenCodeSSE["OpenCode Backend SSE"]
```

This architecture facilitates clean hand-offs between real-time communication, terminal management, OpenCode process lifecycle, and external client authentication.

Sources: [packages/web/server/index.js:1-116]()

---

## Core Routes and Feature Runtimes

### Core System Status and Control Routes

The core routes providing system status, diagnostics, identity, and control are registered via `registerServerStatusRoutes()` in `core-routes.js` [packages/web/server/lib/opencode/core-routes.js:54-230](). HttpResponse diagnostics are registered via `registerHttpResponseDiagnostics()` [packages/web/server/lib/opencode/core-routes.js:8-16](). Key endpoints include:

| HTTP Method | Path                       | Description                                      | Implementation Notes                                |
|-------------|----------------------------|-------------------------------------------------|----------------------------------------------------|
| GET         | `/health`                  | Returns health status, version, and server ID    | Includes cached server identity and system state   |
| GET         | `/api/version`             | Returns OpenChamber version and runtime info     | Reports server capabilities                         |
| POST        | `/api/system/shutdown`     | Requests graceful shutdown of server             | Requires UI or tunnel authentication                |
| POST        | `/api/system/dev-shutdown` | Developer-only shutdown of process group (Unix) | Issues SIGTERM and SIGKILL to the process group     |

Authentication is applied conditionally depending on request origin using `isRequestAuthorized()` [packages/web/server/lib/opencode/core-routes.js:45-52](), leveraging both UI and Tunnel auth controllers for route guards.

### Feature Routes Runtime

Feature routes serve advanced capabilities related to sessions, Git, GitHub, skills, project folders, snippets, and agent commands. The runtime created by `createFeatureRoutesRuntime()` dynamically imports and registers extensive sub-routes for modular feature expansion [packages/web/server/lib/opencode/feature-routes-runtime.js:88-123]().

These routes integrate runtime dependencies including project context, session knowledge, scheduled tasks, agent control, and permission management.

Sources: [packages/web/server/lib/opencode/core-routes.js:8-230](), [packages/web/server/lib/opencode/feature-routes-runtime.js:88-123]()

---

## Filesystem and Project Routes

Filesystem routes under `/api/fs` support robust, sandboxed file operations scoped to project directories:

- Validates directory boundaries and sanitizes paths to prevent escapes and symlink abuses
- Supports file reads, writes, directory listings, and file uploads with grant tokens for out-of-project access
- Enables fuzzy filename and symbol search with caching for efficient project indexing
- Manages project configuration via trusted roots and monitors changes to synchronize with OpenCode

These routes expose filesystem capabilities to clients while enforcing security and workspace confinement.

Sources: [packages/web/server/lib/fs/routes.js:1-115](), [packages/web/server/lib/opencode/project-directory-runtime.js:1-140]()

---

## Git, GitHub, and Session Folder APIs

### Git Operations

The server exposes git-related API routes to:

- Perform Git status, branches, diffs, and worktree manipulations
- Cache Git reads with TTL controlled by environment variables for performance
- Interact with GitHub issues and pull requests, featuring API rate limiting and state updates
- Provide session folder management tied to Git worktrees for session organization

### GitHub and Linear Integrations

- GitHub routes handle OAuth flows, issue pickers, and PR status
- Linear integration routes manage OAuth, issue views, and workflow connections
- UI events bridge issue tracking and session constructs

### Session Folder Management

- Supports folder tree structures, pinning, and metadata management
- Integrates with OpenChamber sessions and directory lifecycle for persistence

Sources: [packages/web/server/lib/fs/routes.js:95-104]()

---

## Terminal and PTY Subsystem

OpenChamber’s server supports a persistent PTY-backed terminal interface accessible from the browser and desktop clients:

- Terminal sessions created via `POST /api/terminal/create` with customizable cols, rows, shell, and environment
- Terminal input accepted per session; output streamed via WebSocket or SSE connections
- Explicitly disables compression on terminal streams to minimize latency
- Terminal runtime manages lifecycle cleanup on session idle timeouts and session closure

The PTY interface bridges node/bun PTY backends and the React UI terminal components.

Sources: [packages/web/server/index.js:3-40]()

---

## Notifications, Tunnels, Authentication, and Skills

### Notifications and Push

- Notification subsystem emits formatted messages for user tasks and system events
- Supports iOS push via APNS runtime and web push via service workers
- Integrates with UI stores for real-time notification display and user settings persistence

### Tunnel Management

- Supports tunnel providers like Cloudflare through a pluggable registry
- Manages tunnel authentication, lifecycle, and remote connectivity modes (quick and managed tunnels)
- Coordinates tunnel runtime with server listeners and public URLs for secure remote access

### Authentication and Security

- UI auth integrates cookie-based session management with middleware enforcing access control via `createUiAuth`
- Tunnel auth secures tunnel entry points using bearer tokens and session validation
- Additional layers include client pairing, passkeys, and request security for remote instances

### Skills and Catalog

- API routes manage skill discovery, installation, update, and deletion integrating skill metadata files from `.agents/skills/`
- Skill routes allow runtime UI for installing curated skills and resolving conflicts
- Works alongside built-in guest and plugin routes for expanded capabilities

Sources: [packages/web/server/lib/opencode/tunnel-auth.js:1-100]()

---

## OpenCode Backend Process Lifecycle and Environment Runtime

The OpenCode lifecycle runtime supervises the backend AI process responsible for core language model operations. It manages startup, readiness, automatic restarts, and external server discovery.

### Lifecycle Runtime

`createOpenCodeLifecycleRuntime()` manages [packages/web/server/lib/opencode/lifecycle.js:121-1570]():

- Launching OpenCode CLI processes with argument and environment resolution
- Health checking via the `/api/info` endpoint to verify readiness and version compliance
- Killing conflicting processes on the configured OpenCode port (Unix uses `lsof`, Windows uses PowerShell commands)
- Warm-up requests to recently opened project directories to pre-cache data in MCP fleets
- Hot Module Reload (HMR) synchronization for state sharing with developer tools

It enforces compatibility with only OpenCode 2.x versions by examining version info from the health check payload, rejecting older incompatible versions explicitly.

### Environment Runtime

`createOpenCodeEnvRuntime()` implements [packages/web/server/lib/opencode/env-runtime.js:45-1350]():

- Deterministic resolution of OpenCode executable paths and environment variables
- Augments `PATH` environment and handles platform-specific executable extensions
- Secure environment snapshotting on Unix (login shells) using a special marker with `env -0`
- Secure environment snapshotting on Windows via powershell and cmd processes
- Timeout enforced probes to avoid long startup delays blocking the server initialization

It caches resolved binary paths and ensures environment variables like `OPENCODE_BINARY` are set appropriately depending on runtime context (desktop, web, ssh-remote).

### Lifecycle and Environment Code-Space Mapping

```mermaid
graph TD
  LifecycleModule["packages/web/server/lib/opencode/lifecycle.js"]
  EnvModule["packages/web/server/lib/opencode/env-runtime.js"]
  FnLifecycle["createOpenCodeLifecycleRuntime"]
  FnEnv["createOpenCodeEnvRuntime"]
  FnSpawn["spawnManagedOpenCodeProcess"]
  FnHealth["waitForOpenCodeHealth"]

  LifecycleModule -->|"defines"| FnLifecycle
  EnvModule -->|"defines"| FnEnv
  FnLifecycle -->|"invokes"| FnEnv
  FnLifecycle -->|"executes"| FnSpawn
  FnLifecycle -->|"probes"| FnHealth
```

Sources: [packages/web/server/lib/opencode/lifecycle.js:121-1570](), [packages/web/server/lib/opencode/env-runtime.js:45-1350]()

---

## OpenCode Reverse Proxy and Real-Time Event Pipeline

### OpenCode Proxy Middleware

The server exposes an Express reverse proxy middleware forwarding requests transparently to the local or remote OpenCode backend API [packages/web/server/lib/opencode/proxy.js:1-1296]():

- Uses `http.Agent` or `https.Agent` via `createOpenCodeProxyAgent()` [packages/web/server/lib/opencode/proxy.js:134-138]() with connection pooling and keep-alive to prevent ephemeral port exhaustion on high concurrency connections
- Dynamically selects agent type based on the resolved target protocol (HTTP/HTTPS)
- Canonicalizes `directory` query parameters using a realpath cache to unify paths
- Decodes `x-opencode-directory` header if URI encoded
- Supports Server Sent Events (SSE) with proper backpressure handling via `createUpstreamReadSignal()` [packages/web/server/lib/opencode/proxy.js:34-52](), abort signals, and keep-alive heartbeats to maintain connection stability
- Inserts "heartbeat" comment messages in SSE streams to prevent proxy servers like Nginx from closing idle connections prematurely

### SSE Backpressure Management

The proxy module ensures writes respect writable stream backpressure and abort signals, awaiting the stream to drain before continuation to avoid memory buildup or dropped messages under load.

### Real-Time Event Stream Pipeline

- The server hosts a global SSE event hub that consumes upstream OpenCode backend events
- Broadcasts events to clients via WebSocket or SSE, supporting debounced event dispatching
- Enables proxying to VSCode extension webviews for seamless UI updates

### Proxy and Event Pipeline Code-Space Mapping

```mermaid
graph TD
  ProxyModule["packages/web/server/lib/opencode/proxy.js"]
  FnCreateSignal["createUpstreamReadSignal"]
  FnCreateAgent["createOpenCodeProxyAgent"]
  UpstreamReader["packages/web/server/lib/event-stream/upstream-reader.js"]

  ProxyModule -->|"defines"| FnCreateSignal
  ProxyModule -->|"defines"| FnCreateAgent
  FnCreateSignal -->|"guards"| UpstreamReader
```

Sources: [packages/web/server/lib/opencode/proxy.js:34-138]()

---

## Preview Proxy Runtime and Reverse-Proxy / Relay Design

OpenChamber’s advanced reverse proxy components support secure remote tunnels, preview serving, and relay transport layers:

- Relay service (`createRelayService`) manages encrypted end-to-end tunnels and handles flow scheduling with protocol codecs
- Host lock runtime (`createRelayHostLock`) prevents split-brain situations by enforcing exclusive active host claims
- Developer tunnels expose preview ports with authentication gates, facilitating remote debugging and user testing
- The reverse proxy design mandates specific server (e.g. Nginx) directives:
  - `proxy_buffering off` disables buffering for SSE and terminal websocket streams to reduce latency
  - Headers `Connection: upgrade` and `Upgrade` are forwarded to support HTTP/1.1 WebSocket upgrade mechanisms
- Relay and tunnels are integral to remote access flows, securing communication channels between desktop clients, tunnels, and web apps

Sources: [packages/web/server/lib/opencode/proxy.js:1-31]()

---

This reference page provides a thorough, code-centered understanding of OpenChamber's web server API surface, the design and flow of key runtimes, and the integration with the OpenCode AI backend and infrastructure for remote access.

# End of Web Server API Reference

---

# Page: CLI and Updates

# CLI and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/ui/UpdateDialog.tsx](packages/ui/src/components/ui/UpdateDialog.tsx)
- [packages/ui/src/stores/useAutoReviewStore.ts](packages/ui/src/stores/useAutoReviewStore.ts)
- [packages/ui/src/stores/useUpdateStore.ts](packages/ui/src/stores/useUpdateStore.ts)
- [packages/web/bin/cli-entry.js](packages/web/bin/cli-entry.js)
- [packages/web/bin/cli.js](packages/web/bin/cli.js)
- [packages/web/bin/cli.test.js](packages/web/bin/cli.test.js)
- [packages/web/bin/lib/DOCUMENTATION.md](packages/web/bin/lib/DOCUMENTATION.md)
- [packages/web/bin/lib/cli-args.js](packages/web/bin/lib/cli-args.js)
- [packages/web/bin/lib/cli-executables.js](packages/web/bin/lib/cli-executables.js)
- [packages/web/bin/lib/cli-http.js](packages/web/bin/lib/cli-http.js)
- [packages/web/bin/lib/cli-network.js](packages/web/bin/lib/cli-network.js)
- [packages/web/bin/lib/cli-paths.js](packages/web/bin/lib/cli-paths.js)
- [packages/web/bin/lib/cli-process.js](packages/web/bin/lib/cli-process.js)
- [packages/web/bin/lib/cli-settings-accessors.js](packages/web/bin/lib/cli-settings-accessors.js)
- [packages/web/bin/lib/cli-settings-accessors.test.js](packages/web/bin/lib/cli-settings-accessors.test.js)
- [packages/web/bin/lib/cli-startup.js](packages/web/bin/lib/cli-startup.js)
- [packages/web/bin/lib/cli-startup.test.js](packages/web/bin/lib/cli-startup.test.js)
- [packages/web/bin/lib/cli-tunnel-profiles.js](packages/web/bin/lib/cli-tunnel-profiles.js)
- [packages/web/bin/lib/cli-tunnel-utils.js](packages/web/bin/lib/cli-tunnel-utils.js)
- [packages/web/bin/lib/commands-connect-url.js](packages/web/bin/lib/commands-connect-url.js)
- [packages/web/bin/lib/commands-serve.js](packages/web/bin/lib/commands-serve.js)
- [packages/web/bin/lib/commands-startup.js](packages/web/bin/lib/commands-startup.js)
- [packages/web/bin/lib/commands-tunnel.js](packages/web/bin/lib/commands-tunnel.js)
- [packages/web/bin/lib/commands-update.js](packages/web/bin/lib/commands-update.js)
- [packages/web/bin/lib/commands-update.test.js](packages/web/bin/lib/commands-update.test.js)
- [packages/web/server/lib/opencode/openchamber-routes.js](packages/web/server/lib/opencode/openchamber-routes.js)
- [packages/web/server/lib/opencode/openchamber-routes.test.js](packages/web/server/lib/opencode/openchamber-routes.test.js)
- [packages/web/server/lib/opencode/tunnel-wiring-runtime.js](packages/web/server/lib/opencode/tunnel-wiring-runtime.js)
- [packages/web/server/lib/package-manager.js](packages/web/server/lib/package-manager.js)
- [packages/web/server/lib/package-manager.test.js](packages/web/server/lib/package-manager.test.js)
- [packages/web/server/lib/tunnels/DOCUMENTATION.md](packages/web/server/lib/tunnels/DOCUMENTATION.md)
- [packages/web/server/lib/tunnels/routes.js](packages/web/server/lib/tunnels/routes.js)
- [packages/web/server/lib/tunnels/routes.test.js](packages/web/server/lib/tunnels/routes.test.js)
- [scripts/install.sh](scripts/install.sh)

</details>



## Purpose and Scope

This page covers the `openchamber` command-line interface (CLI) commands for server lifecycle management, tunnel and agent control, the libraries `cli-startup` and `cli-control` for native integration and loopback operations, the daemon mode mechanism with PID and instance files, the package manager detection and update orchestration logic, and the `UpdateDialog` component including its polling flow for update status.

---

## Overview

The `openchamber` CLI is the principal interface to manage the OpenChamber web server and its runtime environment. It supports lifecycle commands (`serve`, `stop`, `restart`, `status`), update management (`update`), tunnel control, and agent/session management commands. These are orchestrated in the `packages/web/bin/cli.js` entrypoint which imports and registers all commands [packages/web/bin/cli.js:1-235]().

OpenChamber updates are checked and triggered through a combination of server-side APIs (`/api/openchamber/update-check`, `/api/openchamber/update-install`) implemented in the `registerOpenChamberRoutes` function, update logic centralized in the `package-manager.js` module, and UI components such as the `UpdateDialog` React component [packages/web/server/lib/package-manager.js:7-183](), [packages/web/server/lib/opencode/openchamber-routes.js:62-184](), [packages/ui/src/components/ui/UpdateDialog.tsx:114-190]().

The CLI's update command handles detection of the appropriate package manager (`bun`, `pnpm`, `yarn`, or `npm`), checks for newer versions, executes the update command, and manages restart if applicable [packages/web/bin/cli.js:211-232](), [packages/web/server/lib/package-manager.js:10-54]().

Sources:
- [packages/web/bin/cli.js:1-235]()
- [packages/web/server/lib/package-manager.js:7-183]()
- [packages/web/server/lib/opencode/openchamber-routes.js:62-184]()
- [packages/ui/src/components/ui/UpdateDialog.tsx:114-190]()

---

## CLI Commands

### Supported Commands

The CLI exposes a variety of commands organized in a command dictionary for modular handling:

| Command       | Description                                                                                      | Reference                               |
|---------------|------------------------------------------------------------------------------------------------|---------------------------------------|
| `serve`       | Starts the OpenChamber web server. This is the default command if none is specified.           | [packages/web/bin/cli.js:201-208]()                     |
| `stop`        | Attempts to gracefully stop running instances of the server by terminating processes or signaling HTTP shutdown endpoints. | [packages/web/bin/cli.js:210-214]()                     |
| `restart`     | Stops then restarts the server, preserving previously used command line options.                | [packages/web/bin/cli.js:210-214]()                     |
| `status`      | Displays current server instances' PID, port, and uptime information.                           | [packages/web/bin/cli.js:184-194]()                     |
| `update`      | Checks for available updates and installs the latest version using the detected package manager. | [packages/web/bin/cli.js:228-232]()                    |
| `tunnel`      | Manages lifecycle of network tunnels (such as Cloudflare or Ngrok).                            | [packages/web/bin/cli.js:216-222]()                     |
| `connect-url` | Generates quick-access URLs with QR code support for connecting OpenChamber instances.         | [packages/web/bin/cli.js:224-226]()                     |
| `session`     | Agent-related commands, including session creation, listing, and message prompts.               | [packages/web/bin/cli.js:189-190]()                     |
| `models`      | Lists available AI models and their configurations.                                            | [packages/web/bin/cli.js:190-192]()                     |
| `projects`    | Manages projects configured in the CLI.                                                        | [packages/web/bin/cli.js:192-194]()                     |
| `schedule`    | Controls scheduled tasks and automation loops.                                                | [packages/web/bin/cli.js:186-188]()                     |

### Flags for `serve`

The `serve` command supports flags parsed by the `parseArgs` function:

| Flag            | Alias | Default                 | Description                                   | Reference                        |
|-----------------|-------|-------------------------|-----------------------------------------------|---------------------------------|
| `--port`        | `-p`  | `3000`                  | TCP port to bind the webserver.                | [packages/web/bin/cli.test.js:201-212]()          |
| `--daemon`      | `-d`  | `false`                 | Legacy flag for detached server mode (currently a no-op). | [packages/web/bin/cli.test.js:201-207]()          |
| `--ui-password` | N/A   | Environment variable `OPENCHAMBER_UI_PASSWORD` | Password to restrict UI access.               | [packages/web/bin/cli.js:11-15]()                 |

Sources:
- [packages/web/bin/cli.js:11-232]()
- [packages/web/bin/cli.test.js:201-212]()

---

## Daemon Mode and Process Files

OpenChamber server instances running in daemon mode (background process) track process state through PID and instance files stored under the `run` directory inside the OpenChamber data directory, usually located at `~/.config/openchamber/run` on Unix systems. This is accessed via helper functions [packages/web/server/lib/package-manager.js:24-33](), [packages/web/bin/cli.js:61-66]().

| File Type       | Filename Pattern                  | Purpose                                          | Reference                 |
|-----------------|---------------------------------|-------------------------------------------------|---------------------------|
| PID File        | `openchamber-<port>.pid`         | Stores the integer process ID of the running server. | [packages/web/bin/cli.js:61]()              |
| Instance File   | `openchamber-<port>.json`        | JSON object storing server options including port and launch mode. | [packages/web/bin/cli.js:62]()              |

### Key PID and Instance File Functions

- `getPidFilePath(port: number): string`  
  Returns the filesystem path to the PID file for a given port, facilitating process identity checking [packages/web/bin/cli.js:61]().

- `getInstanceFilePath(port: number): string`  
  Returns the filesystem path to the instance JSON file holding server options and metadata [packages/web/bin/cli.js:62]().

- `isOpenchamberProcessRunning(port: number): Promise<boolean>`  
  Checks if the PID recorded in the PID file corresponds to a currently running process, ensuring safe lifecycle operations [packages/web/bin/cli.js:65]().

- `getOpenchamberProcessState(port: number): Promise<object|null>`  
  Retrieves detailed state information from the instance file, including stored CLI options and running status, used for status inspection and restart workflows [packages/web/bin/cli.js:66]().

Sources:
- [packages/web/server/lib/package-manager.js:24-33]()
- [packages/web/bin/cli.js:61-66]()

---

## CLI Startup and Control Libraries

### `cli-startup`

This library manages integration with the host operating system for native startup and background service management, enabling automatic launch on user login or system boot across platforms (macOS LaunchAgents, Windows Scheduled Tasks, Linux systemd units).

- It provides the `startupCommand` function which generates platform-specific commands for enabling, disabling, and querying autostart configuration [packages/web/bin/lib/cli-startup.js:1-120]().
- Manages environment snapshots to preserve CLI environment variables such as tokens and PATH [packages/web/bin/lib/cli-startup.js:82-109]().
- Supports disabling environment snapshot for minimal service environments.
- Used internally by the `openchamber startup` CLI command.

The code is defined and tested in `packages/web/bin/lib/cli-startup.js` and referenced in core CLI tests [packages/web/bin/lib/cli-startup.js:1-120](), [packages/web/bin/cli.test.js:48]().

### `cli-control`

This library handles authenticated HTTP commands sent to running OpenChamber server instances, typically over loopback:

- Provides functions to send lifecycle control commands authenticated using ephemeral tokens [packages/web/bin/cli.test.js:13]().
- Implements retries and credential covers for secure CLI-to-server interaction.
- Contains helpers for lifecycle management, including shutting down or restarting instances programmatically.
- Used internally by lifecycle CLI commands for stop/restart/status/tunnel.

Sources:
- [packages/web/bin/lib/cli-startup.js:1-120]()
- [packages/web/bin/cli.test.js:13,48]()

---

## Lifecycle Command Implementations

### Host Resolution and Environment Detection

The CLI determines network binding details using `resolveServeHost` to select host interface addresses safely, factoring in `localhost`, LAN binding, IPv4/IPv6 preference, and system platform emission [packages/web/bin/cli.js:10-15]().

The OpenCode CLI backend binary path is auto-detected or resolved explicitly by the `checkOpenCodeCLI` helper, which looks for:

- An explicit `OPENCODE_BINARY` environment variable (validated as executable path) [packages/web/bin/cli.js:159-164]().
- Otherwise looks up `opencode` on system PATH [packages/web/bin/cli.js:173-177]().
- Throws if no valid CLI is found, ensuring OpenChamber can launch or control OpenCode operations [packages/web/bin/cli.js:179-183]().

### Stop and Restart Logic

The `stop` and `restart` commands are implemented via `createLifecycleCommands` which:

- Discover all running OpenChamber instances via PID and instance files.
- Attempt graceful shutdown by issuing an authenticated HTTP POST to `/api/system/shutdown` [packages/web/bin/cli.test.js:103-107]().
- If HTTP shutdown fails, fallback to process termination via PID kill signals.
- For `restart`, once a server is stopped, it restarts using the previously recorded CLI launch options saved on disk.
- This guarantees restart conditions (e.g., port, daemon mode, options) match the former running server instance.

Sources:
- [packages/web/bin/cli.js:10-15,158-183,211-218]()
- [packages/web/bin/cli.test.js:103-107]()

---

## Update System

### Overview

OpenChamber supports self-updating through a comprehensive mechanism involving:

- Periodic version checks against a centralized update service (`https://api.openchamber.dev/v1/update/check`) with fallback to npm registry metadata verification for integrity [packages/web/server/lib/package-manager.js:26-160]().
- Supports multiple platforms, reporting platform, architecture, and app type information for tailored update detection [packages/web/server/lib/package-manager.js:127-148]().
- Detects package manager automatically (`bun`, `pnpm`, `yarn`, `npm`) for installation command support.
- Executes update commands in detached child processes to perform global package updates.
- Electron desktop uses its own native updater bridge (`electron-updater`) with restart support [packages/web/server/lib/opencode/openchamber-routes.js:148-166]().
- Mobile platforms can resolve APK and other platform-specific download URLs [packages/web/server/lib/package-manager.js:93-125]().
- Updates are exposed through CLI commands and server HTTP API.
- Update notes and changelogs are fetched from GitHub repository release assets for rich UI display.

Sources:
- [packages/web/server/lib/package-manager.js:26-183]()
- [packages/web/server/lib/opencode/openchamber-routes.js:148-166]()

### Detecting Package Managers

The `detectPackageManager` function uses multiple heuristics to find which package manager to use:

- Cached detection results to avoid redundant system calls [packages/web/server/lib/package-manager.js:21-22]().
- Checks if `bun` is installed via `bun --version`.
- Checks for `pnpm` and `yarn` executables in the system PATH.
- Defaults fallback to `npm`.
- Determines the exact update command string based on detected manager [packages/web/server/lib/package-manager.test.js:87]().

It disables auto-restart on containerized or CI environments to maintain stability during scripted runs.

Sources:
- [packages/web/server/lib/package-manager.js:21-22]()
- [packages/web/server/lib/package-manager.test.js:87]()

### Checking for Updates from API

The `checkForUpdatesFromApi` function performs a platform- and runtime-aware HTTP POST:

- Sends app type (`web`, `desktop-electron`, `vscode`, `mobile-capacitor`) [packages/web/server/lib/package-manager.js:129]().
- Device platform (`macos`, `windows`, `linux`, `android`, `ios`, `web`) [packages/web/server/lib/package-manager.js:133]().
- CPU architecture (`arm64`, `x64`) [packages/web/server/lib/package-manager.js:134]().
- Anonymous install ID, instance mode, and a usage reporting flag [packages/web/server/lib/package-manager.js:137-146]().
- Receives information about the latest version, update availability, release notes, download URLs, and suggested polling intervals [packages/web/server/lib/package-manager.js:160-181]().
- For Android mobile, resolves APK asset URLs from GitHub to provide direct download links [packages/web/server/lib/package-manager.js:174-176]().

Sources:
- [packages/web/server/lib/package-manager.js:127-183]()

---

## HTTP API Update Endpoints

OpenChamber exposes RESTful endpoints in `registerOpenChamberRoutes` (`packages/web/server/lib/opencode/openchamber-routes.js`) to support update checking and installation:

- **GET** `/api/openchamber/update-check`  
  Shows update availability and metadata, considering environment (desktop local, foreground service restrictions, user agent, runtime). Invokes Electron updater or falls back to package manager checks [packages/web/server/lib/opencode/openchamber-routes.js:120-162]().

- **POST** `/api/openchamber/update-install`  
  Starts the update installation asynchronously:
  - On Electron desktop, uses native updater with restart support [packages/web/server/lib/opencode/openchamber-routes.js:163-184]().
  - Otherwise, runs detected package manager update in a detached child process.
  - Disables auto-restart on container hosts for safety.
  - Reports install success or failure, and in Electron may trigger an async restart.

Sources:
- [packages/web/server/lib/opencode/openchamber-routes.js:120-184]()

---

## `UpdateDialog` Component and the Polling Flow

The `UpdateDialog` React component (`packages/ui/src/components/ui/UpdateDialog.tsx`) provides a comprehensive UI experience for update management across runtimes:

### Features

- Parses and displays changelog sections from Markdown-formatted release notes [packages/ui/src/components/ui/UpdateDialog.tsx:93-115,204-215]().
- Displays update availability, download progress bars, and action buttons for download and restart [packages/ui/src/components/ui/UpdateDialog.tsx:117-130]().
- Handles download and install lifecycle states (`idle`, `updating`, `restarting`, `reconnecting`, `error`) [packages/ui/src/components/ui/UpdateDialog.tsx:19-35]().
- Allows copying update commands to clipboard for manual CLI update action [packages/ui/src/components/ui/UpdateDialog.tsx:158-164]().
- Supports runtime-specific behavior for desktop, web, VS Code, and mobile [packages/ui/src/components/ui/UpdateDialog.tsx:144-149]().
- On mobile, update buttons link to external URLs (e.g., APK download or app store) [packages/ui/src/components/ui/UpdateDialog.tsx:138,198-200]().

### Polling Strategy for Web Runtime

For the web runtime, the update process includes:

1. User clicks download; triggers `installWebUpdate()` which POSTs to `/api/openchamber/update-install` [packages/ui/src/components/ui/UpdateDialog.tsx:169-173]().
2. UI periodically polls `/api/openchamber/update-check` every 2 seconds using `waitForUpdateApplied()` to detect the update application status [packages/ui/src/components/ui/UpdateDialog.tsx:188]().
3. Success condition:
   - `available` switches to false or
   - Change in `currentVersion` is observed, indicating update applied.
4. Upon success, page reloads automatically [packages/ui/src/components/ui/UpdateDialog.tsx:191]().
5. If application takes longer than expected, UI enters error state [packages/ui/src/components/ui/UpdateDialog.tsx:192-195]().

Sources:
- [packages/ui/src/components/ui/UpdateDialog.tsx:1-215]()

---

## Diagrams

### Update Orchestration Flow

This diagram maps user-visible update actions and the code modules involved in orchestrating update checks and installation.

```mermaid
flowchart LR
    subgraph "Natural_Language_Space"
        CheckUpdate["Check for Update (CLI/UI)"]
        TriggerInstall["Trigger Update Install (UI/CLI)"]
        ExecuteCmd["Execute Package Manager Update"]
    end

    subgraph "Code_Entity_Space"
        CheckApi["checkForUpdatesFromApi()"]
        InstallWebUpdate["installWebUpdate()"]
        ExecuteUpdateFunc["executeUpdate()"]
        CreateUpdateCmd["createUpdateCommand()"]
        Routes["registerOpenChamberRoutes()"]
        UpdateStore["useUpdateStore"]
        UpdateDialogComp["UpdateDialog Component"]
    end

    CheckUpdate --> UpdateStore
    UpdateStore --> CheckApi
    TriggerInstall --> InstallWebUpdate
    InstallWebUpdate --> Routes
    Routes --> ExecuteUpdateFunc
    ExecuteCmd --> CreateUpdateCmd
    CreateUpdateCmd --> ExecuteUpdateFunc

    UpdateDialogComp --> InstallWebUpdate
    UpdateDialogComp --> UpdateStore
```

Sources:  
- [packages/web/server/lib/package-manager.js:123-182]()  
- [packages/ui/src/components/ui/UpdateDialog.tsx:114-190]()  
- [packages/web/bin/cli.js:228-232]()  
- [packages/web/server/lib/opencode/openchamber-routes.js:62-184]()  
- [packages/ui/src/stores/useUpdateStore.ts:1-140]()

---

### CLI Lifecycle Mapping

This diagram relates the user CLI commands with internal functions involved in process discovery, lifecycle control, and state retrieval.

```mermaid
flowchart LR
    subgraph "Natural_Language_Space"
        StartServer["Start Server (serve)"]
        StopServer["Stop Server (stop)"]
        RestartServer["Restart Server (restart)"]
        StatusServer["Status Query (status)"]
    end

    subgraph "Code_Entity_Space"
        ServeCmd["createServeCommand()"]
        LifecycleCmds["createLifecycleCommands()"]
        StatusCmd["statusCommand()"]
        ResolveHost["resolveServeHost()"]
        PidFileFn["getPidFilePath()"]
        InstanceFileFn["getInstanceFilePath()"]
        CheckRunning["isOpenchamberProcessRunning()"]
        StateCheck["getOpenchamberProcessState()"]
    end

    StartServer --> ServeCmd
    ServeCmd --> ResolveHost
    StopServer --> LifecycleCmds
    RestartServer --> LifecycleCmds
    StatusServer --> StatusCmd
    StatusCmd --> PidFileFn
    StatusCmd --> InstanceFileFn
    LifecycleCmds --> CheckRunning
    LifecycleCmds --> StateCheck
```

Sources:  
- [packages/web/bin/cli.js:34-66,175-214]()

---

## Summary

The OpenChamber CLI provides vital lifecycle and update commands for managing the server environment, tightly integrated with system package managers and OS service configurations.

The update system is comprehensive, supporting diverse deployment targets and combining runtime detection, API-driven version checks, and UI integration for smooth version upgrades.

Supporting native libraries, the CLI manages system service registration (`cli-startup`) and secure loopback control commands (`cli-control`). Daemon processes are tracked via PID and instance files, enabling multiple CLI operations concurrently without conflicts.

The `UpdateDialog` component in the UI delivers detailed progress and changelog information, polling server update status to keep users informed and support restart after updates seamlessly.

These components together form a robust CLI and update infrastructure for reliable OpenChamber operation.

Sources:  
- [packages/web/bin/cli.js:1-235]()  
- [packages/web/bin/cli.test.js:201-212,12,48]()  
- [packages/web/server/lib/package-manager.js:1-183]()  
- [packages/web/server/lib/opencode/openchamber-routes.js:62-184]()  
- [packages/ui/src/components/ui/UpdateDialog.tsx:114-190]()  
- [packages/ui/src/stores/useUpdateStore.ts:1-180]()  
- [packages/web/bin/lib/cli-startup.js:1-120]()

---

# Page: Quota Providers

# Quota Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/assets/provider-logos/exe-dev.svg](packages/ui/src/assets/provider-logos/exe-dev.svg)
- [packages/ui/src/components/sections/usage/UsageCard.tsx](packages/ui/src/components/sections/usage/UsageCard.tsx)
- [packages/ui/src/components/sections/usage/UsagePage.tsx](packages/ui/src/components/sections/usage/UsagePage.tsx)
- [packages/ui/src/components/sections/usage/UsageProgressBar.tsx](packages/ui/src/components/sections/usage/UsageProgressBar.tsx)
- [packages/ui/src/components/sections/usage/UsageSidebar.tsx](packages/ui/src/components/sections/usage/UsageSidebar.tsx)
- [packages/ui/src/hooks/useProviderLogo.test.ts](packages/ui/src/hooks/useProviderLogo.test.ts)
- [packages/ui/src/hooks/useProviderLogo.ts](packages/ui/src/hooks/useProviderLogo.ts)
- [packages/ui/src/lib/quota/index.ts](packages/ui/src/lib/quota/index.ts)
- [packages/ui/src/lib/quota/providers/index.ts](packages/ui/src/lib/quota/providers/index.ts)
- [packages/ui/src/lib/quota/utils.ts](packages/ui/src/lib/quota/utils.ts)
- [packages/ui/src/stores/instanceScopedStores.test.ts](packages/ui/src/stores/instanceScopedStores.test.ts)
- [packages/ui/src/stores/useQuotaStore.test.ts](packages/ui/src/stores/useQuotaStore.test.ts)
- [packages/ui/src/stores/useQuotaStore.ts](packages/ui/src/stores/useQuotaStore.ts)
- [packages/ui/src/types/quota.ts](packages/ui/src/types/quota.ts)
- [packages/vscode/src/opencodeGoQuota.ts](packages/vscode/src/opencodeGoQuota.ts)
- [packages/vscode/src/quotaProviders.test.ts](packages/vscode/src/quotaProviders.test.ts)
- [packages/vscode/src/quotaProviders.ts](packages/vscode/src/quotaProviders.ts)
- [packages/web/server/lib/quota/DOCUMENTATION.md](packages/web/server/lib/quota/DOCUMENTATION.md)
- [packages/web/server/lib/quota/index.js](packages/web/server/lib/quota/index.js)
- [packages/web/server/lib/quota/providers/deepseek.js](packages/web/server/lib/quota/providers/deepseek.js)
- [packages/web/server/lib/quota/providers/deepseek.test.js](packages/web/server/lib/quota/providers/deepseek.test.js)
- [packages/web/server/lib/quota/providers/hyper.js](packages/web/server/lib/quota/providers/hyper.js)
- [packages/web/server/lib/quota/providers/hyper.test.js](packages/web/server/lib/quota/providers/hyper.test.js)
- [packages/web/server/lib/quota/providers/index.js](packages/web/server/lib/quota/providers/index.js)
- [packages/web/server/lib/quota/providers/kimi.js](packages/web/server/lib/quota/providers/kimi.js)
- [packages/web/server/lib/quota/providers/kimi.test.js](packages/web/server/lib/quota/providers/kimi.test.js)
- [packages/web/server/lib/quota/providers/opencode-go.js](packages/web/server/lib/quota/providers/opencode-go.js)
- [packages/web/server/lib/quota/providers/opencode-go.test.js](packages/web/server/lib/quota/providers/opencode-go.test.js)
- [scripts/release-workflow.test.mjs](scripts/release-workflow.test.mjs)

</details>



## Purpose and Scope

This page documents the quota provider system used in OpenChamber, describing both the backend server-side implementations and the VS Code extension mirror. It covers the definition of `QuotaProviderId`, the `ProviderResult` and `UsageWindow` data models, the reading of OpenCode's `auth.json` credentials, the per-provider quota fetching functions (e.g., Charm Hyper, DeepSeek, OpenCode Go), the VS Code `quotaProviders` mirror, utility functions for formatting pace, tone, and reset times, and the Usage settings UI components.

The quota module runs primarily on the server side (Node.js / Bun) within `packages/web/server/lib/quota/` and equivalently within the VS Code extension host in `packages/vscode/src/quotaProviders.ts`. All quota data is exposed through HTTP API endpoints for use in the UI. This page references foundational documentation in `packages/web/server/lib/quota/DOCUMENTATION.md` and cross-links related quota UI libraries.

Sources: [packages/web/server/lib/quota/DOCUMENTATION.md:1-4](), [packages/vscode/src/quotaProviders.ts:1-30]()

---

## Module Structure

The quota provider system is structured into distinct layers:

- **Public Entrypoints:**  
  The server entrypoint in `packages/web/server/index.js` imports quota API functions from `packages/web/server/lib/quota/index.js` which in turn re-export from provider registries.

- **Provider Registry:**  
  The registry in `packages/web/server/lib/quota/providers/index.js` maps provider IDs to their implementations.

- **Individual Provider Modules:**  
  Each supported provider has its own module implementing `isConfigured(auth?)` and `fetchQuota()`.

- **VS Code Mirror:**  
  The `packages/vscode/src/quotaProviders.ts` mirrors core quota fetching logic for the VS Code extension host environment.

- **UI Components & Utilities:**  
  The frontend UI components and utility functions live under `packages/ui/src/components/sections/usage/` and `packages/ui/src/lib/quota`.

```mermaid
graph TD
  ServerEntrypoint["packages/web/server/index.js"] --> QuotaIndex["packages/web/server/lib/quota/index.js"]
  QuotaIndex --> QuotaRegistry["packages/web/server/lib/quota/providers/index.js"]
  QuotaRegistry --> HyperProvider["packages/web/server/lib/quota/providers/hyper.js"]
  QuotaRegistry --> DeepSeekProvider["packages/web/server/lib/quota/providers/deepseek.js"]
  QuotaRegistry --> OpenCodeGoProvider["packages/web/server/lib/quota/providers/opencode-go.js"]
  QuotaRegistry --> ClaudeProvider["packages/web/server/lib/quota/providers/claude/index.js"]
  QuotaRegistry --> GoogleProvider["packages/web/server/lib/quota/providers/google/index.js"]
  ProvidersUtils["packages/web/server/lib/quota/utils/index.js"] --> AuthReader["packages/web/server/lib/opencode/auth.js"]
  VSCodeMirror["packages/vscode/src/quotaProviders.ts"] --> VSCodeOpenCodeGo["packages/vscode/src/opencodeGoQuota.ts"]
  VSCodeMirror --> VSCodeExeDevQuota["packages/vscode/src/exeDevQuota.ts"]
  UsageUI["packages/ui/src/components/sections/usage/UsagePage.tsx"] --> UsageCard["packages/ui/src/components/sections/usage/UsageCard.tsx"]
  UsageUI --> QuotaStore["packages/ui/src/stores/useQuotaStore.ts"]
  UsageCard --> UsageProgressBar["packages/ui/src/components/sections/usage/UsageProgressBar.tsx"]
  Utils["packages/ui/src/lib/quota/utils.ts"] --> UsageCard
```

Sources: [packages/web/server/lib/quota/index.js:1-29](), [packages/web/server/lib/quota/providers/index.js:1-37](), [packages/vscode/src/quotaProviders.ts:1-29](), [packages/ui/src/components/sections/usage/UsagePage.tsx:1-40](), [packages/ui/src/components/sections/usage/UsageCard.tsx:1-74]()

---

## Provider Registry & Dispatcher

The core registry in `packages/web/server/lib/quota/providers/index.js` maps all quota providers to their implementations by `QuotaProviderId`. It exports two key functions:

- `listConfiguredQuotaProviders()`: Iterates over the provider entries and returns an array of provider IDs where `isConfigured()` returns true, ignoring any thrown errors during checks.

- `fetchQuotaForProvider(providerId)`: Requests the quota information for a given provider by dispatching to that provider's `fetchQuota()` implementation. It maintains a `pendingFetches` map to coalesce multiple parallel requests for the same provider into a single promise, ensuring only one backend quota fetch per provider at a time.

Error handling in `fetchQuotaForProvider` guarantees that failures do not propagate unhandled but instead return a structured error result, preserving stability.

```mermaid
flowchart LR
  HTTPHandler["HTTP Route Handler"] -->|fetchQuotaForProvider(providerId)| Dispatcher["fetchQuotaForProvider"]
  Dispatcher --> PendingCheck{"pendingFetches.has(providerId)?"}
  PendingCheck -->|Yes| ReturnPending["Return existing Promise"]
  PendingCheck -->|No| LookupProvider["Fetch quota with registry[providerId].fetchQuota()"]
  LookupProvider -->|Success| Result["ProviderResult"]
  LookupProvider -->|Throw Error| ErrorResult["buildResult with error message"]

  UISettings["Settings UI"] -->|listConfiguredQuotaProviders()| ListProviders["listConfiguredQuotaProviders"]
  ListProviders --> Iterate["Object.entries(registry)"]
  Iterate --> CheckCfg["Call provider.isConfigured()"]
  CheckCfg -->|True| Collect["Add providerId to list"]
```

Sources: [packages/web/server/lib/quota/providers/index.js:197-221]()

---

## Result Data Model

Quota provider results follow a shared TypeScript model to unify consumption between server and UI.

### QuotaProviderId

A union type enumerates all supported provider IDs as defined in `packages/ui/src/types/quota.ts`:

```typescript
type QuotaProviderId =
  | 'openai'
  | 'codex'
  | 'cursor'
  | 'claude'
  | 'cline-pass'
  | 'github-copilot'
  | 'github-copilot-addon'
  | 'google'
  | 'antigravity'
  | 'kimi-for-coding'
  | 'nano-gpt'
  | 'openrouter'
  | 'zai-coding-plan'
  | 'zhipuai-coding-plan'
  | 'minimax-coding-plan'
  | 'minimax-cn-coding-plan'
  | 'ollama-cloud'
  | 'wafer'
  | 'opencode-go'
  | 'deepinfra'
  | 'deepseek'
  | 'exe-dev'
  | 'hyper'
  | 'neuralwatt'
  | 'kilo'
  | 'zenmux'
  | 'xai';
```

### UsageWindow and ProviderResult Interfaces

- **UsageWindow** represents a quota usage window (e.g., daily, 5h, credits) with fields:

  - `usedPercent` — percentage of quota consumed (0–100 or null if unknown)

  - `remainingPercent` — complement percentage unused

  - `windowSeconds` — total length of quota window in seconds

  - `resetAfterSeconds` — seconds until next quota reset from now

  - `resetAt` — absolute reset timestamp as epoch milliseconds

  - `resetAtFormatted` / `resetAfterFormatted` — derived human-readable string representations suitable for display

  - `valueLabel` — optional textual label for balance or quota (e.g., "100 credits")

  - `giftReset` — optional claimable bonus quota reset metadata

- **ProviderUsage** groups `UsageWindow` entries keyed by window name and optional nested per-model usage.

- **ProviderResult** encapsulates full fetch results:

  - `providerId`, `providerName` — identity

  - `ok` — fetch success flag

  - `configured` — credential configuration status

  - `usage` — usage data or null on error

  - `fetchedAt` — precise fetch timestamp

  - Optional `error` string and `planLabel` for subscription tier info.

These types are defined in `packages/ui/src/types/quota.ts` and mirrored in the VS Code file `packages/vscode/src/quotaProviders.ts`.

Sources: [packages/vscode/src/quotaProviders.ts:18-38](), [packages/ui/src/types/quota.ts:1-66]()

---

## Pace, Tone, and Time Formatting Utilities

For UI presentation, quota values require formatting, tone classification, and time label conversion. These utilities live in `packages/ui/src/lib/quota/utils.ts`:

- `clampPercent(value: number | null): number | null`  
  Clamp numeric inputs safely to range 0–100 or null when invalid.

- `formatPercent(value: number | null): string`  
  Render a percent number as `"NN%"` or `"-"` for null.

- `formatQuotaValueLabel(valueLabel: string | null | undefined, percent: number | null)`  
  If a textual value label exists, return it; otherwise format the percent.

- `formatQuotaResetLabel(resetAt: number | null, fallback?: string | null, timeFormatPreference?: TimeFormatPreference)`  
  Convert an epoch milliseconds timestamp to a date/time string appropriate to user's preference and locale, falling back gracefully.

- `resolveUsageTone(percent: number | null): 'safe' | 'warn' | 'critical'`  
  Map usage percent to a UI tone descriptor:

  - `critical` if usage ≥ 80%

  - `warn` if usage ≥ 50%

  - `safe` otherwise (including unknown values)

- `formatWindowLabel(label: string): string`  
  Localizes common quota window keys to readable labels using i18n keys.

These are consumed throughout quota usage UI components to deliver consistent visual cues.

Sources: [packages/ui/src/lib/quota/utils.ts:7-99]()

---

## Auth Resolution and Credential Reading

Quota providers generally authenticate using credentials stored in OpenCode's `auth.json` file:

```
~/.local/share/opencode/auth.json
```

This file contains keys, tokens, or OAuth credentials under various provider aliases and is read both server-side and in the VS Code extension mirror via core helpers:

- `readOpenCodeCredentials()` — asynchronously reads and parses the JSON auth file returning a credential map.

- `getAuthEntry(auth, aliases)` — extracts the credential entry for a provider from auth object.

- `normalizeAuthEntry(entry)` — normalizes variant credential shapes into a standard form with keys like `key` or `token`.

Quota providers reference aliases (e.g., `hyper`, `deepseek`) to find their credentials within this `auth.json`. The VS Code mirror reads the auth file directly from the user's home directory, mapping tilde expansions.

```mermaid
flowchart TD
  Start["readOpenCodeCredentials()"] --> ReadJsonFile["Read ~/.local/share/opencode/auth.json"]
  ReadJsonFile --> ParseJson["Parse JSON to Credential Map"]
  ParseJson --> GetEntry["getAuthEntry(auth, aliases)"]
  GetEntry --> NormalizeEntry["normalizeAuthEntry(entry)"]
  NormalizeEntry --> CheckCreds{"entry contains key/access/token?"}
  CheckCreds -->|Yes| Configured["Provider.isConfigured() returns true"]
  CheckCreds -->|No| Unconfigured["Provider.isConfigured() returns false"]
```

Sources: [packages/vscode/src/quotaProviders.ts:1-14](), [packages/web/server/lib/quota/providers/hyper.js:1-118]()

---

## Per-Provider Fetch Functions

Each quota provider module implements core functions:

- `isConfigured(auth?: AuthFile): boolean`  
  Checks whether the credentials needed for this provider exist and appear valid.

- `fetchQuota(): Promise<ProviderResult>`  
  Performs API calls to fetch the provider's usage quota data and returns a structured result.

Several providers are illustrative:

### Charm Hyper (`hyper`)

- **Auth:** API key under alias `hyper` in OpenCode `auth.json`.

- **Fetch:** Calls `https://hyper.charm.land/v1/credits` with bearer token.

- **Transform:** Converts the raw credits (balance) into USD values with a fixed conversion factor (0.05 USD / credit). Builds usage windows for overall "credits" and "credits_balance".

- Implementation is in `packages/web/server/lib/quota/providers/hyper.js`.

### DeepSeek (`deepseek`)

- **Auth:** API key under alias `deepseek` in OpenCode `auth.json`.

- **Fetch:** Calls `https://api.deepseek.com/user/balance`.

- **Transform:** Parses balance info for currencies USD or CNY preferentially, formats money strings, and builds a `credits_balance` window with no percent usage.

- Implementation in `packages/web/server/lib/quota/providers/deepseek.js`.

### OpenCode Go (`opencode-go`)

- **Auth:** API key from OpenCode `auth.json` under `opencode-go`.

- **Fetch:** Calls `GET https://opencode.ai/zen/go/v1/usage` with bearer token and special header `x-opencode-session: openchamber-usage`.

- **Migration:** On first use after upgrade, deletes deprecated `quota/opencode-go.json` legacy credential files to avoid stale usage data [packages/web/server/lib/quota/providers/opencode-go.js:1-14].

- Usage information is extracted into usage windows keyed by standard names.

- Implements both server-side logic and a partial mirror in VS Code extension.

More examples include `claude`, `google`, `ollama-cloud`, with many providers following the same pattern: leveraging OpenCode credentials, calling provider-specific APIs, parsing quota info, and returning normalized usage windows.

Sources: [packages/web/server/lib/quota/providers/hyper.js:1-118](), [packages/web/server/lib/quota/providers/deepseek.js:1-123](), [packages/web/server/lib/quota/DOCUMENTATION.md:20-61](), [packages/vscode/src/quotaProviders.ts:1-238]()

---

## VS Code Quota Providers Mirror

The VS Code extension hosts a mirror of the quota provider system in `packages/vscode/src/quotaProviders.ts`. This enables local quota checks within VS Code without server roundtrips.

### Features

- Reads OpenCode `auth.json` directly from the user’s home directory, expanding tilde (~) to the OS home path.

- Implements type definitions (`QuotaProviderId`, `ProviderResult`, `UsageWindow`) aligned with frontend shared types.

- Provides per-provider fetch functions such as `fetchOpenCodeGoUsage`, `fetchExeDevUsage`, `fetchOllamaCloudQuota` implementing logic similar to the server [packages/vscode/src/quotaProviders.ts:1-14], [packages/vscode/src/quotaProviders.test.ts:57]().

- Manages legacy credential cleanup (e.g., deletes deprecated OpenCode Go credentials from old files) [packages/vscode/src/quotaProviders.ts:7()].

- Uses a `pendingFetches` map to coalesce quota fetches per provider.

- The mirror covers major providers such as `hyper`, `deepseek`, `opencode-go`, `exe-dev`, and others.

---

### VS Code Quota Fetch Flow

```mermaid
flowchart TD
  UserRequest["VS Code quota fetch request for provider"] --> InitiateFetch["Check pendingFetches"]
  InitiateFetch -->|Pending| ReturnPending["Return cached promise"]
  InitiateFetch -->|Not pending| StartFetch["Call provider fetchQuota()"]
  StartFetch --> CachePromise["Store promise in pendingFetches"]
  StartFetch --> AwaitResponse["Await quota fetch result"]
  AwaitResponse --> Cleanup["Remove from pendingFetches"]
  AwaitResponse --> ReturnResult["Return ProviderResult"]
```

Sources: [packages/vscode/src/quotaProviders.ts:1-238](), [packages/vscode/src/quotaProviders.test.ts:1-169]()

---

## Usage Settings UI

The usage and quota UI in the frontend is built using React and Zustand.

### `UsagePage` Component

Main quota settings page located at `packages/ui/src/components/sections/usage/UsagePage.tsx`:

- Loads quota settings and refreshes provider usage on mount [packages/ui/src/components/sections/usage/UsagePage.tsx:63-66].

- Manages provider selection and loads quota results from `useQuotaStore` [packages/ui/src/components/sections/usage/UsagePage.tsx:45-50].

- Displays per-provider usage windows and supports toggling which providers appear in the dropdown [packages/ui/src/components/sections/usage/UsagePage.tsx:92-108].

- Groups models into families and supports enabling/disabling per-model quota windows [packages/ui/src/components/sections/usage/UsagePage.tsx:110-160].

- Integrates with desktop settings persistence [packages/ui/src/components/sections/usage/UsagePage.tsx:107].

### `UsageCard` Component

Per-window usage display card:

- Shows usage progress bar with percent used or remaining [packages/ui/src/components/sections/usage/UsageCard.tsx:32-37, 72-87].

- Formats quota labels and reset times using quota utils [packages/ui/src/components/sections/usage/UsageCard.tsx:41-44].

- Optionally show toggles and gift reset buttons [packages/ui/src/components/sections/usage/UsageCard.tsx:50-56, 65].

- Included in `packages/ui/src/components/sections/usage/UsageCard.tsx`.

```mermaid
graph TD
  UsagePage["UsagePage (packages/ui/src/components/sections/usage/UsagePage.tsx)"] --> QuotaStore["useQuotaStore (packages/ui/src/stores/useQuotaStore.ts)"]
  UsagePage --> QuotaCredentials["QuotaCredentials (packages/ui/src/components/sections/usage/QuotaCredentials.tsx)"]
  UsagePage --> UsageCard["UsageCard (packages/ui/src/components/sections/usage/UsageCard.tsx)"]
  UsageCard --> UsageProgressBar["UsageProgressBar (packages/ui/src/components/sections/usage/UsageProgressBar.tsx)"]
  UsageCard --> QuotaUtils["Quota Format Utils (packages/ui/src/lib/quota/utils.ts)"]
```

Sources: [packages/ui/src/components/sections/usage/UsagePage.tsx:1-160](), [packages/ui/src/components/sections/usage/UsageCard.tsx:1-94](), [packages/ui/src/lib/quota/utils.ts:1-99](), [packages/ui/src/stores/useQuotaStore.ts:1-50]()

---

# Summary Diagrams Bridging Natural Language and Code Entities

```mermaid
flowchart LR
  subgraph NaturalLanguage["Natural Language Space"]
    A["Quota Provider System"]
    B["Quota Usage Result"]
    C["Credential Reading & Auth"]
    D["Individual Provider Implementation"]
    E["Quota Settings UI"]
  end

  subgraph CodeEntities["Code Entity Space"]
    F[["registry\npackages/web/server/lib/quota/providers/index.js"]]
    G[["ProviderResult, UsageWindow\npackages/ui/src/types/quota.ts"]]
    H[["auth.json reading\npackages/vscode/src/quotaProviders.ts"]]
    I[["Per-Provider fetchQuota()\nmodules e.g. hyper.js, deepseek.js"]]
    J[["UsagePage, UsageCard\npackages/ui/src/components/sections/usage"]]
  end

  A --> F
  B --> G
  C --> H
  D --> I
  E --> J
```

Sources: [packages/web/server/lib/quota/providers/index.js:38-195](), [packages/ui/src/types/quota.ts:1-66](), [packages/vscode/src/quotaProviders.ts:1-15](), [packages/web/server/lib/quota/providers/hyper.js:1-118](), [packages/ui/src/components/sections/usage/UsagePage.tsx:1-42]()

```mermaid
flowchart LR
  VSCodeQuotaMirror["VSCode QuotaProviders Mirror\n(packages/vscode/src/quotaProviders.ts)"]
  ServerQuotaRegistry["Server Quota Registry\n(packages/web/server/lib/quota/providers/index.js)"]
  QuotaStore["useQuotaStore Zustand Store\n(packages/ui/src/stores/useQuotaStore.ts)"]
  UsageUI["UsagePage & UsageCard Components\n(packages/ui/src/components/sections/usage)"]
  UtilsLib["Quota Utils: format, tone, time\n(packages/ui/src/lib/quota/utils.ts)"]

  VSCodeQuotaMirror --- ServerQuotaRegistry
  QuotaStore --> ServerQuotaRegistry
  UsageUI --> QuotaStore
  UsageUI --> UtilsLib
```

Sources: [packages/vscode/src/quotaProviders.ts:1-30](), [packages/web/server/lib/quota/providers/index.js:38-195](), [packages/ui/src/stores/useQuotaStore.ts:1-40](), [packages/ui/src/components/sections/usage/UsagePage.tsx:1-50](), [packages/ui/src/lib/quota/utils.ts:1-99]()

---

# References

- The quota provider registry, dispatch, and fetch logic rest largely in `packages/web/server/lib/quota/providers/index.js`.

- Provider-specific implementations handle config and API calls under `packages/web/server/lib/quota/providers/`.

- VS Code extension providers mirror core logic in `packages/vscode/src/quotaProviders.ts`.

- Shared quota data types and UI formatters are in `packages/ui/src/types/quota.ts` and `packages/ui/src/lib/quota/utils.ts`.

- The usage settings page and cards are implemented in React components in `packages/ui/src/components/sections/usage/`.

- For more detail on server API exposure of quota data, see `packages/web/server/lib/quota/DOCUMENTATION.md`.

---

# Summary Table of Files and Responsibilities

| File Path                                                        | Role                                                                          |
|-----------------------------------------------------------------|-------------------------------------------------------------------------------|
| `packages/web/server/lib/quota/index.js`                        | Public entrypoints exposing quota fetching functions                         |
| `packages/web/server/lib/quota/providers/index.js`              | Quota provider registry and dispatcher with request coalescing               |
| `packages/web/server/lib/quota/providers/hyper.js`              | Charm Hyper quota fetch implementation                                       |
| `packages/web/server/lib/quota/providers/deepseek.js`           | DeepSeek quota provider implementation                                       |
| `packages/web/server/lib/quota/providers/opencode-go.js`        | OpenCode Go quota provider and migration logic                               |
| `packages/vscode/src/quotaProviders.ts`                         | VS Code extension host mirror of quota fetching and auth reading             |
| `packages/ui/src/types/quota.ts`                                | Shared TypeScript types defining `QuotaProviderId`, `ProviderResult`, etc.   |
| `packages/ui/src/lib/quota/utils.ts`                            | Helpers formatting quota percentages, usage tone, and reset times            |
| `packages/ui/src/stores/useQuotaStore.ts`                       | Zustand store for quota state management in frontend                         |
| `packages/ui/src/components/sections/usage/UsagePage.tsx`       | Quota usage settings page UI component                                       |
| `packages/ui/src/components/sections/usage/UsageCard.tsx`       | Quota usage card component showing individual quota windows                  |

Sources: [packages/web/server/lib/quota/index.js:1-15](), [packages/web/server/lib/quota/providers/index.js:38-195](), [packages/web/server/lib/quota/providers/hyper.js:1-30](), [packages/web/server/lib/quota/providers/deepseek.js:1-30](), [packages/web/server/lib/quota/providers/opencode-go.js:1-30](), [packages/vscode/src/quotaProviders.ts:1-35](), [packages/ui/src/types/quota.ts:1-66](), [packages/ui/src/lib/quota/utils.ts:1-99](), [packages/ui/src/stores/useQuotaStore.ts:1-40](), [packages/ui/src/components/sections/usage/UsagePage.tsx:1-50](), [packages/ui/src/components/sections/usage/UsageCard.tsx:1-30]()

---

# End of Section 5.3 Quota Providers

---

# Page: Session Assist and Small Model

# Session Assist and Small Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/chat/SessionGoalButton.tsx](packages/ui/src/components/chat/SessionGoalButton.tsx)
- [packages/ui/src/components/chat/SessionGoalDialog.tsx](packages/ui/src/components/chat/SessionGoalDialog.tsx)
- [packages/ui/src/components/chat/SessionRecapSpacer.tsx](packages/ui/src/components/chat/SessionRecapSpacer.tsx)
- [packages/ui/src/hooks/useSessionAssist.ts](packages/ui/src/hooks/useSessionAssist.ts)
- [packages/ui/src/hooks/useSessionGoal.ts](packages/ui/src/hooks/useSessionGoal.ts)
- [packages/ui/src/lib/goalObjectiveFiles.ts](packages/ui/src/lib/goalObjectiveFiles.ts)
- [packages/ui/src/lib/sessionAssistMetadata.test.ts](packages/ui/src/lib/sessionAssistMetadata.test.ts)
- [packages/ui/src/lib/sessionAssistMetadata.ts](packages/ui/src/lib/sessionAssistMetadata.ts)
- [packages/ui/src/lib/sessionForkInheritance.test.ts](packages/ui/src/lib/sessionForkInheritance.test.ts)
- [packages/ui/src/lib/sessionForkInheritance.ts](packages/ui/src/lib/sessionForkInheritance.ts)
- [packages/ui/src/lib/sessionGoalActions.ts](packages/ui/src/lib/sessionGoalActions.ts)
- [packages/ui/src/lib/sessionGoalMetadata.ts](packages/ui/src/lib/sessionGoalMetadata.ts)
- [packages/ui/src/lib/smallModel.ts](packages/ui/src/lib/smallModel.ts)
- [packages/vscode/src/bridge-git-special-runtime.test.js](packages/vscode/src/bridge-git-special-runtime.test.js)
- [packages/vscode/src/bridge-git-special-runtime.ts](packages/vscode/src/bridge-git-special-runtime.ts)
- [packages/vscode/src/git-commit-message.ts](packages/vscode/src/git-commit-message.ts)
- [packages/vscode/src/scmCommitMessage.ts](packages/vscode/src/scmCommitMessage.ts)
- [packages/web/server/lib/openchamber-sessions/fork-inheritance.js](packages/web/server/lib/openchamber-sessions/fork-inheritance.js)
- [packages/web/server/lib/openchamber-sessions/fork-inheritance.test.js](packages/web/server/lib/openchamber-sessions/fork-inheritance.test.js)
- [packages/web/server/lib/session-assist/DOCUMENTATION.md](packages/web/server/lib/session-assist/DOCUMENTATION.md)
- [packages/web/server/lib/session-assist/context.js](packages/web/server/lib/session-assist/context.js)
- [packages/web/server/lib/session-assist/context.test.js](packages/web/server/lib/session-assist/context.test.js)
- [packages/web/server/lib/session-assist/runtime.js](packages/web/server/lib/session-assist/runtime.js)
- [packages/web/server/lib/session-assist/runtime.test.js](packages/web/server/lib/session-assist/runtime.test.js)
- [packages/web/server/lib/session-goal/DOCUMENTATION.md](packages/web/server/lib/session-goal/DOCUMENTATION.md)
- [packages/web/server/lib/session-goal/runtime.js](packages/web/server/lib/session-goal/runtime.js)
- [packages/web/server/lib/session-goal/runtime.test.js](packages/web/server/lib/session-goal/runtime.test.js)
- [packages/web/server/lib/small-model/DOCUMENTATION.md](packages/web/server/lib/small-model/DOCUMENTATION.md)
- [packages/web/server/lib/small-model/client.js](packages/web/server/lib/small-model/client.js)
- [packages/web/server/lib/small-model/index.js](packages/web/server/lib/small-model/index.js)
- [packages/web/server/lib/small-model/index.test.js](packages/web/server/lib/small-model/index.test.js)
- [packages/web/server/lib/small-model/routes.js](packages/web/server/lib/small-model/routes.js)

</details>



Session Assist is a background intelligence feature that monitors user sessions and generates automated recaps and suggested next messages to assist the user. It operates on the server side using the **Small Model** subsystem, which provides low-latency, cost-effective calls to language models suitable for summarization, draft generation, and progress auditing tasks.

This page documents:

- The **Session Assist runtime** mechanics including idle timers, recap and suggestion generation, freshness gating via `forMessageID`, and settings gating.
- The **Small Model subsystem** including model resolution chains, per-provider authentication and wire formats, input clamping, and related `/api/small-model` HTTP routes.
- The **UI consumers** of session assist data: React hooks and components like `useSessionAssist`, `SessionRecapSpacer`, and `SessionSuggestionChip`.
- The **Session Goals subsystem**: a goal-driven state machine for sessions, progress auditing using the Small Model, the goal dialog UI, and the runtime integration.

---

## Session Assist Runtime

The Session Assist runtime runs in the backend server and watches session activity to generate concise **recap** summaries and next-step **suggestions**. The results are stored in the session’s metadata under `metadata.openchamber.assist`:

- `recap`: textual summary of recent progress.
- `suggestion`: suggested user message continuation.
- `forMessageID`: the session message ID that this assist data applies to, ensuring freshness.
- `generatedAt`: timestamp of generation.

### Idle Timer and Lifecycle

- The runtime listens on the global event stream for `session.status` and `message.updated` events [packages/web/server/lib/session-assist/runtime.js:79-105]().
- Upon a 60-second idle quiet window (no activity), the runtime triggers generation [packages/web/server/lib/session-assist/runtime.js:28]().
- It extracts recent session turns (up to 3 human turns back), removing injected prompts or tool payloads [packages/web/server/lib/session-assist/DOCUMENTATION.md:20-39]().
- Calls into the Small Model subsystem concurrently for recap (clamped at 320 characters) and suggestion (clamped at 500 characters) generation [packages/web/server/lib/session-assist/runtime.js:29-30]().
- Generation is cancellable and aborted if user activity resumes [packages/web/server/lib/session-assist/runtime.js:100-104]().
- Once completed, it rereads session tail messages and stores assist metadata if still valid [packages/web/server/lib/session-assist/DOCUMENTATION.md:31-36]().
- New user messages cause stale assist data to be cleared (to prevent confusion) [packages/web/server/lib/session-assist/runtime.js:3]().

### Freshness Contract (`forMessageID`)

- The `forMessageID` references the most recent completed assistant message the assist corresponds to [packages/web/server/lib/session-assist/DOCUMENTATION.md:3-5]().
- If the `forMessageID` is older than the session's idle timestamp or latest assistant message, the assist data is stale [packages/web/server/lib/session-assist/runtime.js:3]().
- Server aborts generation or discards results if the session advances.
- UI components use the same freshness checks to hide outdated assist displays.

### User Settings Gate

- The generation is gated by `sessionRecapEnabled` and `sessionSuggestionEnabled` flags from OpenChamber settings [packages/web/server/lib/session-assist/runtime.js:20-26]().
- If both are disabled, assist generation is skipped entirely.

### Key Functions and Files

- `createSessionAssistRuntime` (in `packages/web/server/lib/session-assist/runtime.js`) orchestrates event listening, timers, generation cycles, and metadata persistence [packages/web/server/lib/session-assist/runtime.js:112-134]().
- `loadAssistContext` and `buildAssistPrompt` (in `packages/web/server/lib/session-assist/context.js` and `prompt.js`) handle extraction and formatting of recent message turns for model input [packages/web/server/lib/session-assist/DOCUMENTATION.md:13-14]().
- Metadata getters and setters apply the freshness contract based on `forMessageID`.

### Session Assist Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        UserIdle["User stops typing → session idle (60s)"]
        SmallModelGen["Small Model generates recap & suggestion"]
    end

    subgraph "Code Entity Implementation"
        Runtime["createSessionAssistRuntime\n(packages/web/server/lib/session-assist/runtime.js)"]
        ContextLoad["loadAssistContext\n(packages/web/server/lib/session-assist/context.js)"]
        PromptBuild["buildAssistPrompt\n(packages/web/server/lib/session-assist/prompt.js)"]
        SmallModelCall["generateSmallModelText\n(packages/web/server/lib/small-model/index.js)"]
        MetadataPersist["persistSessionAssist\n(packages/web/server/lib/session-assist/runtime.js)"]
        EventStream["SSE /api/event streaming"]
        UIHook["useSessionAssist\n(packages/ui/src/hooks/useSessionAssist.ts)"]
        RecapComp["SessionRecapSpacer\n(packages/ui/src/components/chat/SessionRecapSpacer.tsx)"]
        SuggestionComp["SessionSuggestionChip\n(packages/ui/src/components/chat/SessionSuggestionChip.tsx)"]
    end

    UserIdle --> Runtime
    Runtime --> ContextLoad
    ContextLoad --> PromptBuild
    PromptBuild --> SmallModelCall
    SmallModelCall --> MetadataPersist
    MetadataPersist --> EventStream
    EventStream --> UIHook
    UIHook --> RecapComp
    UIHook --> SuggestionComp
```

Sources:  
[packages/web/server/lib/session-assist/runtime.js:1-134](),  
[packages/web/server/lib/session-assist/DOCUMENTATION.md:1-118](),  
[packages/ui/src/hooks/useSessionAssist.ts:1-53](),  
[packages/ui/src/components/chat/SessionRecapSpacer.tsx:1-36](),  
[packages/ui/src/components/chat/SessionSuggestionChip.tsx:1-65]()

---

## Small Model Subsystem (`lib/small-model`)

The Small Model subsystem handles calls to language models used for OpenChamber's background features such as session titles, goal auditing, session assist, and the walkthrough. It never interacts directly with providers from the client but relays calls via the running OpenCode backend (`POST /api/experimental/generate`) [packages/web/server/lib/small-model/DOCUMENTATION.md:3-7]().

### Model Resolution Chain

Model resolution follows a layered priority chain [packages/web/server/lib/small-model/DOCUMENTATION.md:58-105]():

1. **Explicit Model Override:** From OpenChamber settings (`smallModelUseDefault: false` and a non-null `smallModelOverride` string `"provider/model"`) [packages/web/server/lib/small-model/DOCUMENTATION.md:60-64]().  
2. **OpenCode Configured Model:** The small model configured for OpenCode itself at its hidden `title` agent (queried via `GET /api/agent/title`) [packages/web/server/lib/small-model/DOCUMENTATION.md:65-72]().  
3. **Session Provider's Small Model:** The newest enabled, active, text-in/text-out small model within the session's preferred provider, chosen by family priority (`gpt-luna`, `gemini-flash-lite`, `gemini-flash`, `claude-haiku`) [packages/web/server/lib/small-model/DOCUMENTATION.md:83-89]().  
4. **Fallback Across Providers:** The newest enabled small model of any provider.  
5. **OpenCode Default Model:** Last resort, the default chat model of OpenCode (`GET /api/model/default`) [packages/web/server/lib/small-model/DOCUMENTATION.md:97-100]().

This chain ensures content never leaks to unrelated providers and respects user preferences and provider capabilities [packages/web/server/lib/small-model/DOCUMENTATION.md:107-113]().

### Provider Authentication and Wire Formats

The small model calls are proxied exclusively through the running OpenCode process, which manages credentials stored in `auth.json`. The subsystem supports various providers transparently, adapting authentication and wire formats per provider [packages/web/server/lib/small-model/DOCUMENTATION.md:3-12]():

| Provider           | Auth Mechanism                   | Endpoint / Protocol                | Notes                                                  |
|--------------------|--------------------------------|----------------------------------|--------------------------------------------------------|
| GitHub Copilot     | Device OAuth token             | `/v1/messages`, `/responses`     | Uses Anthropic-style JSON protocol or OpenAI-compatible |
| OpenAI OAuth       | Refreshable JWT + ChatGPT ID    | `/backend-api/codex/responses`   | Sustains single-flight token refresh saved in `auth.json` |
| Anthropic API      | `x-api-key` header              | `/v1/messages`                   | Supports forcing one-shot tool calls                    |
| OpenAI-Compatible  | Bearer token in `Authorization` | `/chat/completions`              | Supports environment/file secret expansion              |

This layering ensures calls are proxied with provider credentials securely managed, with token refresh logic, header merging, cancellation, and timeouts handled automatically [packages/web/server/lib/small-model/index.js:17-33]().

### Input Clamping and Output Budget

To avoid exceeding model context windows, input prompts are clamped based on model-reported `context` limits (in tokens) minus an output token reserve, converted to approximate character budgets (~4 chars/token) [packages/web/server/lib/small-model/index.js:98-116]():

- Default context window: 64k tokens if unknown [packages/web/server/lib/small-model/index.js:101]().
- Output reserve tokens default: 4,000 [packages/web/server/lib/small-model/index.js:102]().
- Overflow behavior:
  - `"truncate"` (default) trims prompt tail, returning a truncated flag [packages/web/server/lib/small-model/index.js:134-147]().
  - `"error"` throws a 413 HTTP error with detailed diagnostics [packages/web/server/lib/small-model/index.js:141-146]().

Similarly, output tokens requested are capped by the model’s output limit to keep input and output budgets synchronized [packages/web/server/lib/small-model/index.js:126-131]().

### API Routes: `/api/small-model/*`

Exposes two main REST endpoints guarded by UI-auth middleware [packages/web/server/lib/small-model/DOCUMENTATION.md:12-13]():

- `GET /api/small-model`  
  Returns preview data about the resolved small model to be used, along with availability and readiness [packages/web/server/lib/small-model/DOCUMENTATION.md:27-28]().

- `POST /api/small-model/generate`  
  Accepts request JSON `{ prompt, system?, maxOutputTokens?, model?, directory? }`, calls the Small Model subsystem, and responds with `{ text, providerID, modelID, source }` [packages/web/server/lib/small-model/DOCUMENTATION.md:28-30]().

These routes handle input validation, model resolution, input clamping, retry handling for unavailability, and error translation [packages/web/server/lib/small-model/index.js:35-40]().

### Small Model Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Configuration & User Data"
        UserSettings["User settings (smallModelOverride)\n(packages/web/server/lib/small-model/index.js)"]
        AuthJSON["auth.json (OpenCode OAuth tokens)"]
        SessionMetadata["Session metadata (preferredProviderID, etc)"]
    end

    subgraph "Small Model Subsystem"
        ModelResolver["resolveSmallModel, pickSmallModelInProvider\n(packages/web/server/lib/small-model/index.js)"]
        HttpRoutes["/api/small-model, /api/small-model/generate\n(packages/web/server/lib/small-model/routes.js)"]
        ProviderProxy["getSmallModelClient\n(packages/web/server/lib/small-model/client.js)"]
        OpenCodeClient["OpenCode via POST /experimental/generate\n(@opencode/client)"]
    end

    UserSettings --> ModelResolver
    SessionMetadata --> ModelResolver
    ModelResolver --> HttpRoutes
    HttpRoutes --> ProviderProxy
    ProviderProxy --> OpenCodeClient
    AuthJSON --> ProviderProxy
```

Sources:  
[packages/web/server/lib/small-model/DOCUMENTATION.md:1-125](),  
[packages/web/server/lib/small-model/index.js:1-153](),  
[packages/web/server/lib/small-model/client.js:1-55]()

---

## UI Consumers of Session Assist Data

The server-generated session assist metadata is consumed on the client side by React components and hooks that render contextual assist elements.

### `useSessionAssist` Hook

- Subscribes to session metadata and syncs `recap`, `suggestion`, `forMessageID`, and freshness state.
- Implements freshness gating: only presents assist data if `forMessageID` matches the latest completed assistant message.
- Supplies assist fields with null values when data is stale or disabled.
- Allows components to reactively render assist UI relevantly.

### `SessionRecapSpacer` Component

- Renders the `recap` text as a subtle spacer or summary block above the latest messages.
- Helps users stay oriented within long conversations.

### `SessionSuggestionChip` Component

- Renders a clickable "chip" UI highlighting the suggested next user message.
- Clicking injects the suggestion text into the chat composer input for quick reuse.

These components listen to updates via server-sent events and client stores [packages/ui/src/hooks/useSessionAssist.ts:1-53](), [packages/ui/src/components/chat/SessionRecapSpacer.tsx:1-36](), [packages/ui/src/components/chat/SessionSuggestionChip.tsx:1-65]().

Sources:  
[packages/ui/src/hooks/useSessionAssist.ts:1-53](),  
[packages/ui/src/components/chat/SessionRecapSpacer.tsx:1-36](),  
[packages/ui/src/components/chat/SessionSuggestionChip.tsx:1-65]()

---

## Session Goals Subsystem

Session Goals are persistent, user-defined objectives attached to a session under `metadata.openchamber.goal`. The server runs a dedicated state machine and audit loop that continuously works to advance the session towards the goal [packages/web/server/lib/session-goal/DOCUMENTATION.md:3-8]().

### Goal Metadata Structure

```jsonc
{
  "id": "opaque concurrency-safe goal id",
  "objective": "text of the goal, ≤ 5000 chars",
  "objectiveFile": true/false,          // true if text stored externally
  "status": "active|paused|blocked|budgetLimited|complete",
  "tokenBudget": 1000,                  // optional token usage limit
  "tokensUsed": 0,                      // tokens committed + current in-progress
  "tokensBaseline": 0,                  // token snapshot at segment start
  "tokensCommitted": 0,                 // tokens used in closed segments
  "turnsUsed": 0,                       // auto-continuations sent count
  "auditFailStreak": 0,                 // consecutive audit failures
  "statusReason": "why the goal was settled/paused",
  "evaluationProviderID": "last audit provider",
  "evaluationModelID": "last audit model",
  "lastAccountedMessageID": "last message counted for token usage",
  "createdAt": timestamp,
  "updatedAt": timestamp
}
```

Goals are created and managed by the UI patching this metadata; the runtime only drives the goal forward [packages/web/server/lib/session-goal/DOCUMENTATION.md:31-32](). Freshness is guarded by the goal `id` to avoid stale writes [packages/web/server/lib/session-goal/DOCUMENTATION.md:13-45]().

### File-backed Objectives

For large goal texts, objectives may be stored in external server-side markdown files [packages/web/server/lib/session-goal/DOCUMENTATION.md:47-56]():

- Located at `<OPENCHAMBER_DATA_DIR>/goals/<sessionId>.md` [packages/web/server/lib/session-goal/DOCUMENTATION.md:49-50]().
- Metadata flags this with `"objectiveFile": true`.
- The UI reads/writes these files via REST API (`PUT/GET /api/goals/objective/:sessionId`) [packages/web/server/lib/session-goal/DOCUMENTATION.md:59-60]().
- The runtime reads files freshly every tick for live updates, falling back to inline text if files are missing [packages/web/server/lib/session-goal/DOCUMENTATION.md:64-66]().

### Runtime Loop and Auditing

1. Subscribes to the global SSE stream, listening for `session.status: idle` events [packages/web/server/lib/session-goal/runtime.js:87-93]().
2. After a 15s idle quiet window and verification no child sub-agent sessions are active [packages/web/server/lib/session-goal/runtime.js:55,106-109]().
3. Fetches recent messages, checking quiescence (no ongoing assistant reply).
4. Accounts token usage relative to baseline [packages/web/server/lib/session-goal/DOCUMENTATION.md:18]().
5. Calls Small Model or Jev audit to yield a progress verdict (`continue`, `complete`, `blocked`) and notes [packages/web/server/lib/session-goal/runtime.js:41-50]().
6. Parses audit verdicts and updates goal metadata counters and status accordingly.
7. If `continue`, and within limits, triggers an auto-continuation prompt injection to progress the goal [packages/web/server/lib/session-goal/runtime.js:90-120]().
8. Enforces limits on max auto-continuations and token budgets to safely cap runtime resource use [packages/web/server/lib/session-goal/runtime.js:66-70]().

### Session Goal Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Configuration & Data"
        UserSettings["settings.json (sessionGoalEnabled)\n(packages/web/server/lib/session-goal/runtime.js)"]
        GoalFiles["Goal markdown files (<data-dir>/goals/*.md)\n(packages/web/server/lib/session-goal/objectives.js)"]
        SessionMetadata["session.metadata.openchamber.goal JSON"]
        EventStream["SSE: session.status, message.updated"]
    end

    subgraph "Goal Runtime Implementation"
        GoalRuntime["createSessionGoalRuntime\n(packages/web/server/lib/session-goal/runtime.js)"]
        GoalAuditCall["Small Model audit / Jev audit\n(packages/web/server/lib/session-goal/audit.js)"]
        GoalObjectiveRW["readObjective / writeObjective\n(packages/web/server/lib/session-goal/objectives.js)"]
        GoalApiRoutes["/api/goals/objective/:sessionId\n(packages/web/server/lib/session-goal/routes.js)"]
    end

    UserSettings --> GoalRuntime
    GoalFiles --> GoalObjectiveRW
    SessionMetadata --> GoalRuntime
    EventStream --> GoalRuntime
    GoalRuntime --> GoalAuditCall
    GoalObjectiveRW --> GoalApiRoutes
```

Sources:  
[packages/web/server/lib/session-goal/runtime.js:1-125](),  
[packages/web/server/lib/session-goal/DOCUMENTATION.md:1-117](),  
[packages/web/server/lib/session-goal/objectives.js:1-61]()

---

# End of 5.4 Session Assist and Small Model

---

# Page: Agent Control Tool and CLI

# Agent Control Tool and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/sync/session-archive-batch.ts](packages/ui/src/sync/session-archive-batch.ts)
- [packages/web/server/lib/agent-tool/DOCUMENTATION.md](packages/web/server/lib/agent-tool/DOCUMENTATION.md)
- [packages/web/server/lib/agent-tool/runtime.js](packages/web/server/lib/agent-tool/runtime.js)
- [packages/web/server/lib/agent-tool/runtime.test.js](packages/web/server/lib/agent-tool/runtime.test.js)
- [packages/web/server/lib/openchamber-control/DOCUMENTATION.md](packages/web/server/lib/openchamber-control/DOCUMENTATION.md)
- [packages/web/server/lib/openchamber-control/actions.js](packages/web/server/lib/openchamber-control/actions.js)
- [packages/web/server/lib/openchamber-control/service.js](packages/web/server/lib/openchamber-control/service.js)
- [packages/web/server/lib/openchamber-control/service.test.js](packages/web/server/lib/openchamber-control/service.test.js)
- [packages/web/server/lib/openchamber-sessions/routes.js](packages/web/server/lib/openchamber-sessions/routes.js)
- [packages/web/server/lib/openchamber-sessions/routes.test.js](packages/web/server/lib/openchamber-sessions/routes.test.js)
- [packages/web/server/lib/openchamber-sessions/session-link.js](packages/web/server/lib/openchamber-sessions/session-link.js)
- [packages/web/server/lib/openchamber-sessions/session-link.test.js](packages/web/server/lib/openchamber-sessions/session-link.test.js)
- [packages/web/server/lib/opencode/managed-config-file.js](packages/web/server/lib/opencode/managed-config-file.js)
- [packages/web/server/lib/opencode/managed-config-file.test.js](packages/web/server/lib/opencode/managed-config-file.test.js)

</details>



The OpenChamber Control Service provides a typed, secure interface for managing sessions, projects, worktrees, and scheduled tasks. It enforces strict action allowlisting, parameter validation, execution invariants, and secure authenticated interaction via both the OpenChamber CLI and managed OpenCode agent tools.

---

## Overview and Architecture

The control subsystem is split into core service logic, an authenticated CLI HTTP adapter, and a managed agent-tool adapter.

### 1. OpenChamber Control Service
Implemented in `[packages/web/server/lib/openchamber-control/service.js:1-1021]()`, this module validates and executes fixed action sets covering projects, models, sessions, and scheduled tasks. It serves as the single source of truth for control operations.

### 2. CLI HTTP Adapter (`routes.js`)
Exposes control service actions as authenticated HTTP endpoints, serving the CLI and external callers with bearer token verification and request forwarding `[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:74-76]()`.

### 3. Agent Tool Adapter (`runtime.js`)
Exposes filtered tool subsets (`openchamber`, `openchamber_schedule`, `openchamber_web`, `openchamber_notify`, `openchamber_knowledge`, `openchamber_render`) to the managed OpenCode agent process `[packages/web/server/lib/agent-tool/DOCUMENTATION.md:1-57]()`.

---

### Code Entity Mapping and Relationships

```mermaid
graph LR
  CLI["OpenChamber CLI"]
  Agent["OpenCode AI Agent"]
  HTTPRoutes["routes.js\n([packages/web/server/lib/openchamber-sessions/routes.js])"]
  ControlService["createOpenChamberControlService\n([packages/web/server/lib/openchamber-control/service.js:1-1022])"]
  AgentToolRuntime["createAgentToolRuntime\n([packages/web/server/lib/agent-tool/runtime.js:1-847])"]
  ProjectKnowledge["project-knowledge.js\n([packages/web/server/lib/openchamber-control/project-knowledge.js])"]

  CLI -->|HTTP + Bearer Token| HTTPRoutes
  HTTPRoutes -->|Executes| ControlService
  Agent -->|Managed Tool Plugin| AgentToolRuntime
  AgentToolRuntime -->|Authenticated Loopback| ControlService
  ControlService --> ProjectKnowledge
```

Sources:
[packages/web/server/lib/openchamber-control/service.js:1-1021](),
[packages/web/server/lib/openchamber-sessions/routes.js:1-40](),
[packages/web/server/lib/agent-tool/runtime.js:1-846](),
[packages/web/server/lib/openchamber-control/actions.js:1-215]()

---

### Natural Language to Code Entities Mapping

```mermaid
graph TD
  NL["Natural Language Space"]
  CE["Code Entity Space"]

  NL -->|"Typed Action Allowlist"| CE_Actions["`OPENCHAMBER_CONTROL_ACTION_DEFINITIONS`\n([packages/web/server/lib/openchamber-control/actions.js:10-30])"]
  NL -->|"Scheduled Tasks Automation"| CE_Schedule["`buildScheduledTask` / `scheduledTaskService`\n([packages/web/server/lib/openchamber-control/service.js:118-147])"]
  NL -->|"Agent-Exposed Subset"| CE_AgentTool["`OPENCHAMBER_AGENT_TOOL_ACTIONS`\n([packages/web/server/lib/openchamber-control/actions.js:46-52])"]
  NL -->|"Project Knowledge Integration"| CE_Knowledge["`createProjectKnowledgeActions`\n([packages/web/server/lib/openchamber-control/project-knowledge.js])"]

  CE_Actions --> CE_Schedule
  CE_AgentTool --> CE_Actions
  CE_Actions --> CE_Knowledge
```

Sources:
[packages/web/server/lib/openchamber-control/actions.js:10-52](),
[packages/web/server/lib/openchamber-control/service.js:118-147](),
[packages/web/server/lib/openchamber-control/project-knowledge.js]()

---

## Control Service, Actions, and Allowlist

The service validates inputs against explicit definitions found in `[packages/web/server/lib/openchamber-control/actions.js:1-215]()`. Actions marked with `agentExposed: false` (such as `schedule.status`) are restricted to the CLI and blocked from agent tool injection `[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:12-15]()`.

- **Sessions**: `session.list`, `session.create`, `session.send`, `session.fork`, `session.status`, `session.messages`, `session.moveToWorktree`, `session.link` `[packages/web/server/lib/openchamber-control/actions.js:10-21]()`.
- **Schedules**: `schedule.list`, `schedule.create`, `schedule.update`, `schedule.run`, `schedule.delete`, `schedule.toggle` `[packages/web/server/lib/openchamber-control/actions.js:23-28]()`.
- **Metadata**: `projects.list`, `models.list`, `models.search`, `file.open` `[packages/web/server/lib/openchamber-control/actions.js:11-13,29]()`.

Sources:
[packages/web/server/lib/openchamber-control/actions.js:10-30](),
[packages/web/server/lib/openchamber-control/service.js:1-153](),
[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:12-27]()

---

## CLI HTTP Adapter and Routes

The authenticated CLI HTTP adapter forwards actions, preserves partial execution outputs, propagates request cancellations, and manages page responses (`render.page`) `[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:74-76]()`. It relies on Bearer tokens matching ephemeral loopback credentials to guarantee local isolation.

Sources:
[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:74-76](),
[packages/web/server/lib/openchamber-sessions/routes.js:1-66]()

---

## Agent Tool Adapter and `OPENCHAMBER_AGENT_TOOL_*` Exports

The managed agent tool runtime (`[packages/web/server/lib/agent-tool/runtime.js:1-847]`) exposes granular OpenCode tools based on exports from `[packages/web/server/lib/openchamber-control/actions.js:1-215]()`:

- `OPENCHAMBER_AGENT_TOOL_ACTIONS`: Session and project management.
- `OPENCHAMBER_SCHEDULE_ACTIONS`: Task scheduling (`openchamber_schedule`).
- `OPENCHAMBER_WEB_ACTIONS`: Browser panel automation (`openchamber_web`).
- `OPENCHAMBER_MEMORY_ACTIONS`: Cross-session memory storage (`openchamber_memory`).
- `OPENCHAMBER_KNOWLEDGE_ACTIONS`: Notes, todos, and plans (`openchamber_knowledge`).
- `OPENCHAMBER_RENDER_ACTIONS`: Dynamic UI rendering (`openchamber_render`).

Each tool is registered with `codemode: false` by default so models see them in their direct tool catalog `[packages/web/server/lib/agent-tool/DOCUMENTATION.md:81-86]()`.

Sources:
[packages/web/server/lib/agent-tool/runtime.js:1-846](),
[packages/web/server/lib/openchamber-control/actions.js:1-215](),
[packages/web/server/lib/agent-tool/DOCUMENTATION.md:1-98]()

---

## Ephemeral Loopback Credentials and Invariants

- **Credentials**: Child OpenCode processes launched by OpenChamber receive an ephemeral loopback token (`OPENCHAMBER_AGENT_TOOL_TOKEN`) and callback URL (`OPENCHAMBER_AGENT_TOOL_URL`) `[packages/web/server/lib/opencode/managed-config-file.test.js:25-27]()`.
- **Wait / Dispatch / Fork Invariants**: 
  - `wait` ensures asynchronous worktree creation or model initialization stabilizes before downstream prompts `[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:83-89]`.
  - `dispatch` sends prompts to target sessions with strict validation `[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:90-95]`.
  - `fork` branches an existing session at a precise `messageId` boundary `[packages/web/server/lib/openchamber-control/actions.js:17]()`.
- **Boolean Strictness**: Parameters like `returnResult`, `wait`, and `disabled` are strictly compared via `=== true` to avoid string ambiguity `[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:99-104]()`.

Sources:
[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:83-104](),
[packages/web/server/lib/opencode/managed-config-file.test.js:25-27]()

---

## Session-Knowledge Runtime

Project knowledge actions (`knowledge.*`) delegate to `createProjectContextRuntime`, handling notes, todos, and plans. Plans are served as file paths so agents can inspect and edit them directly `[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:26-36]()`. Modifications are safeguarded via `expected` content checks to prevent race conditions across parallel sessions.

Sources:
[packages/web/server/lib/openchamber-control/DOCUMENTATION.md:26-46](),
[packages/web/server/lib/agent-tool/runtime.test.js:108-146]()

---

# Page: Isolated Spaces

# Isolated Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/sections/openchamber/SpacePlacesSettings.tsx](packages/ui/src/components/sections/openchamber/SpacePlacesSettings.tsx)
- [packages/ui/src/components/session/spaces/NewSpaceDialog.tsx](packages/ui/src/components/session/spaces/NewSpaceDialog.tsx)
- [packages/ui/src/components/session/spaces/SpaceAccessDialog.tsx](packages/ui/src/components/session/spaces/SpaceAccessDialog.tsx)
- [packages/ui/src/components/session/spaces/spaceFailureText.ts](packages/ui/src/components/session/spaces/spaceFailureText.ts)
- [packages/ui/src/lib/i18n/messages/isolated-spaces.i18n.ts](packages/ui/src/lib/i18n/messages/isolated-spaces.i18n.ts)
- [packages/ui/src/lib/spaces/space-model-access.test.ts](packages/ui/src/lib/spaces/space-model-access.test.ts)
- [packages/ui/src/lib/spaces/space-model-access.ts](packages/ui/src/lib/spaces/space-model-access.ts)
- [packages/ui/src/lib/spaces/spaces-api.test.ts](packages/ui/src/lib/spaces/spaces-api.test.ts)
- [packages/ui/src/lib/spaces/spaces-api.ts](packages/ui/src/lib/spaces/spaces-api.ts)
- [packages/ui/src/lib/spaces/spaces-store.ts](packages/ui/src/lib/spaces/spaces-store.ts)
- [packages/web/server/lib/spaces/DOCUMENTATION.md](packages/web/server/lib/spaces/DOCUMENTATION.md)
- [packages/web/server/lib/spaces/dispatcher.js](packages/web/server/lib/spaces/dispatcher.js)
- [packages/web/server/lib/spaces/dispatcher.test.js](packages/web/server/lib/spaces/dispatcher.test.js)
- [packages/web/server/lib/spaces/host.js](packages/web/server/lib/spaces/host.js)
- [packages/web/server/lib/spaces/journey.js](packages/web/server/lib/spaces/journey.js)
- [packages/web/server/lib/spaces/journey.test.js](packages/web/server/lib/spaces/journey.test.js)
- [packages/web/server/lib/spaces/routes.js](packages/web/server/lib/spaces/routes.js)
- [packages/web/server/lib/spaces/routes.test.js](packages/web/server/lib/spaces/routes.test.js)
- [packages/web/server/lib/spaces/websocket.test.js](packages/web/server/lib/spaces/websocket.test.js)

</details>



## Purpose and Scope

The Isolated Spaces subsystem implements a secure sandboxed environment for OpenChamber agents to operate on user projects inside fully isolated containers. It enables agents to run tooling and perform operations on a copy of the project's code without risking the host machine's security or exposing private data such as credentials or environment variables. This secure isolation is critical for running AI agents safely with minimal permissions.

This page provides a comprehensive technical overview of the isolated spaces subsystem, covering:

- The design contract and staged development of isolated spaces (`docs/isolated-spaces/` DESIGN, STAGES, TESTING, and `packages/web/server/lib/spaces/DOCUMENTATION.md`)
- The server-side implementation in the `packages/web/server/lib/spaces` directory:
  - Space layout and environment (`layout.js`)
  - Hardening and container security (`hardening.js`)
  - Place backends for managing isolated space containers, including Docker (`places/docker.js`), Docker setup (`places/docker-setup.js`), registry (`places/registry.js`), and fake Docker backend for testing (`places/fake-docker.js`)
  - Gatekeeper channels for network security (`gatekeeper-channel.js`, `gatekeeper-program.cjs`)
  - Host orchestration, routing, and lifecycle (`host.js`, `journey.js`, `dispatcher.js`, `routes.js`, `manager.js`)
- The isolated spaces release lifecycle logic in the UI library (`packages/ui/src/lib/spaces/release.ts`), API clients (`spaces-api.ts`), and stores (`spaces-store.ts`)
- The isolated spaces settings UI components (`IsolatedSpacesSettings.tsx`, `SpacePlacesSettings.tsx`)

This page serves as a leaf node in the backend services documentation hierarchy to enable deep understanding of isolated spaces for maintainers, reviewers, and developers.

Sources:
- [packages/web/server/lib/spaces/DOCUMENTATION.md:1-39]()
- [docs/isolated-spaces/DESIGN.md]()
- [docs/isolated-spaces/STAGES.md]()
- [docs/isolated-spaces/TESTING.md]()

## 1. Design and Development Stages

### Design Overview

Isolated spaces provide a per-project, per-task sandbox container running an OpenChamber server and OpenCode agent tools on a fully isolated copy of the project code.

- **Space**: One isolated container holding a copy of the user's project and an agent.
- **Place**: The runtime environment where spaces execute, currently restricted to local Docker or Docker over SSH, with intentions for more (e.g., Kubernetes, Apple containers).
- **Gatekeeper**: A small adjacent container acting as the space's only network egress point, enforcing network allowlists and hiding sensitive credentials.
- **Grants**: Explicit user permissions allowing the space to access secrets or external domains. They are provided as either "uses without seeing" (hidden secrets proxied through gatekeeper) or "handed over" (available inside the space).
- **Code in/out**: Code moves into a space as a copy, never mounted. The space can commit or discard changes on completion.

The design enforces a strict boundary rule:

> Everything crossing the boundary must be explicitly authorized; the agent within cannot circumvent restrictions.

This ensures agent containment, protection of the host and secrets, and deterministic permission models. Spaces maintain read-only mounts for tooling and tamper-proof mechanisms for tokens and secrets.

### Delivery Rules and Stages

The feature is incrementally implemented through a sequence of *stages* (in `docs/isolated-spaces/STAGES.md`). Each stage is a small, self-contained change merged separately to maintain readability and verifiability. Key delivery principles include:

- The entire feature is behind a single switch (`isolatedSpacesEnabled`), ensuring no partial feature exposure (`[packages/web/server/lib/spaces/host.js:1-8]()`).
- Before merging each stage, unit tests and integration tests (escape tests verifying security guarantees) are run, and a checklist of acceptance criteria is verified (`docs/isolated-spaces/TESTING.md`).
- Developer experimentation, contract verification, and security probing happen progressively.

Early stages implemented local Docker space lifecycle management. Later stages added gatekeeper containers for network hardening, full OpenCode tooling inside a readonly tools volume, project code snapshotting, and secure code transfer back to the host repository.

Sources:
- [packages/web/server/lib/spaces/DOCUMENTATION.md:1-39]()
- [docs/isolated-spaces/DESIGN.md]()
- [docs/isolated-spaces/STAGES.md]()
- [docs/isolated-spaces/TESTING.md]()
- [packages/web/server/lib/spaces/host.js:1-8]()

## 2. Server-Side Implementation: `packages/web/server/lib/spaces`

The isolated spaces subsystem on the server side is modularized into several files responsible for layout, management, hardening, and underlying container orchestration abstractions called *places*. It is imported only when the feature switch is enabled, preserving minimal overhead otherwise (`[packages/web/server/lib/spaces/host.js:1-8]()`).

### 2.1 Layout and Environment (`layout.js`)

Defines paths, environment variables, user ids, and constants describing the space's structure and internal naming conventions.

- **Constants defining the container environment and layout:**
  - User and home directory inside the container (`SPACE_USER = '1000:1000'`, `SPACE_HOME = '/home/space'`)
  - Base work path for a space's project files inside the container (`/spaces/<spaceId>`)
  - Rules for project folder names inside the space, sanitizing host project directory names to safe container paths and avoiding collisions with hidden repos or `node_modules`.
  - Paths for:
    - Project code copy inside the space (`spaceProjectPath(spaceId, projectDirectory)`)
    - OpenChamber history sidecar git repository (`spaceHistoryPath(spaceId)`)
    - Readonly tools volume mount point (`/opt/openchamber-tools`)
    - Server port (loopback `127.0.0.1:27600`), ensuring no external exposure inside the space network
    - Gatekeeper container alias and ports for corridor and window listeners (internal network `3128`, `8080`; control channel `9099`)
  - Environment variables limits, including a strict allowlist for env passed into the container, forbidding secrets exposed as env variables.

Key functions:

```js
export function projectFolderName(projectDirectory) { ... }
export const spaceProjectPath = (spaceId, projectDirectory) => `/spaces/${spaceId}/${projectFolderName(projectDirectory)}`;
export const spaceHistoryPath = (spaceId) => `/spaces/${spaceId}/.openchamber-history.git`;
```

Sources:
- [packages/web/server/lib/spaces/layout.js]()

### 2.2 Hardening and Container Security (`hardening.js`)

Provides functions to build hardened Docker container CLI arguments for creating spaces and gatekeeper containers with strict security postures.

- Enforces:
  - Memory limits and PID limits
  - Read-only filesystem root
  - No-new-privileges security option
  - Disabled capabilities (`--cap-drop ALL`)
  - Mount options, esp. readonly mounts for tools and project volumes
  - Network creation flags: internal bridge for the space, isolated outer network only gatekeeper attached to it
  - Environment whitelisting. Forbidden environment variables like `OPENCHAMBER_UI_PASSWORD` are checked for and rejected.
  - Logging options limited to 10 MB max logs (`local` driver with `max-size=10m`, `max-file=1`)

Functions to build container creation CLI arguments:

- `buildSpaceCreateArgs({ spaceId, network, memoryBytes, ... })`: returns args for `docker create` for the space container.
- `buildGatekeeperCreateArgs({ containerName, network, image, ... })`: returns args for the isolated gatekeeper container.
- Also builds Docker network create commands: internal isolated networks for spaces and outer networks for gatekeepers (`buildSpaceNetworkArgs`, `buildGatekeeperNetworkArgs`).

Sources:
- [packages/web/server/lib/spaces/hardening.js]()

### 2.3 Place Backends: Docker and Fake Docker (`places/docker.js`, `places/fake-docker.js`, `places/registry.js`)

The *place* abstraction encapsulates the runtime environment on which spaces run. Supported places include local Docker and Docker over SSH (`DOCKER_SSH_PLACE_ID`) managed via `createDockerPlace` (`[packages/web/server/lib/spaces/host.js:34-36]()`).

- **Docker Place (`places/docker.js`)**: Manages networks, volumes, and containers. It pulls pinned images (`[packages/web/server/lib/spaces/journey.js:126-128]()`), checks daemon versions, and executes commands inside containers (`[packages/web/server/lib/spaces/host.js:80-96]()`).
- **Fake Docker Place (`places/fake-docker.js`)**: Provides an in-memory mock implementation for fast unit testing (`[packages/web/server/lib/spaces/journey.test.js:16-18]()`).
- **Place Registry (`places/registry.js`)**: Coordinates multiple place backends (`[packages/web/server/lib/spaces/host.js:36]()`).

Sources:
- [packages/web/server/lib/spaces/host.js:34-36]()
- [packages/web/server/lib/spaces/places/docker.js]()
- [packages/web/server/lib/spaces/places/registry.js]()
- [packages/web/server/lib/spaces/journey.test.js:16-18]()

## 3. Internal Architecture and Data Flow

### 3.1 Space Manager and Lifecycle (`manager.js`, `journey.js`, `host.js`)

- The **Space Manager** (`manager.js`) offers runtime APIs to create, start, stop, remove, and list spaces (`[packages/web/server/lib/spaces/host.js:27]()`).
- The **Space Journey** (`journey.js`) orchestrates the life of a space, including creation (`createRequestSchema` in `[packages/web/server/lib/spaces/journey.js:57-71]()`), startup with network configuration (`networkSchema`), progress reporting (`openchamber:space-progress` events), stop/remove, and grant management (`grantRequestSchema` in `[packages/web/server/lib/spaces/journey.js:90-105]()`).
- **Host Integration (`host.js`)**: Initializes the place, manager, dispatcher, and event stream listeners when the feature switch is active (`[packages/web/server/lib/spaces/host.js:1-39]()`).

Sources:
- [packages/web/server/lib/spaces/host.js:1-39]()
- [packages/web/server/lib/spaces/manager.js]()
- [packages/web/server/lib/spaces/journey.js:57-105]()

### 3.2 Dispatcher and HTTP Proxying (`dispatcher.js`, `routes.js`)

- The **Dispatcher** (`dispatcher.js`) proxies requests from the front-end under `/api/spaces/<id>/` or `?directory=` headers to the server inside the targeted isolated space (`[packages/web/server/lib/spaces/dispatcher.js:1-12]()`).
- It enforces strict security filters, blocking host-only routes (`HOST_ONLY_ROUTES` in `[packages/web/server/lib/spaces/dispatcher.js:55-76]()`) and sensitive workspace/preview boundaries (`REFUSED_ACROSS_BOUNDARY_ROUTES` in `[packages/web/server/lib/spaces/dispatcher.js:81-92]()`), stripping cookies/credentials, and sanitizing response headers and content types.
- **Routes (`routes.js`)**: Implements host-level control routes under `/api/openchamber/spaces` (such as switch control, place discovery, clean-up, and restart commands) (`[packages/web/server/lib/spaces/routes.js:22-80]()`).

Sources:
- [packages/web/server/lib/spaces/dispatcher.js:1-92]()
- [packages/web/server/lib/spaces/routes.js:22-80]()

### 3.3 Code Transfer: Code In and Code Out

- **Code In** (`code-in.js`): Pushes a snapshot of the user's local project directory (excluding `.gitignore` patterns) into the space.
- **Code Out** (`code-out.js`): Transfers changes back out of the space, applying work safely via quarantine fetches and patches.
- Both utilize a quarantined git history side repository (`.openchamber-history.git`) inside the space.

Sources:
- [packages/web/server/lib/spaces/code-in.js]()
- [packages/web/server/lib/spaces/code-out.js]()

### 3.4 Gatekeeper Channel and Program

- Each space runs a dedicated **Gatekeeper** container controlling network egress.
- Uses **Corridor** (HTTP CONNECT proxy for approved domains on port 443) and **Window** (request preprocessor for secrets/grants).
- Communicates via `gatekeeper-channel.js` and executes `gatekeeper-program.cjs` inside the container.

Sources:
- [packages/web/server/lib/spaces/gatekeeper-channel.js]()
- [packages/web/server/lib/spaces/gatekeeper-program.cjs]()

## 4. Release Lifecycle and UI Stores (`release.ts`, `spaces-store.ts`, `spaces-api.ts`)

- **Release (`packages/ui/src/lib/spaces/release.ts`)**: Manages feature gating and opt-in switch states.
- **API Client (`spaces-api.ts`)**: Communicates with host routes (`SPACES_ROUTE = '/api/openchamber/spaces'`), parsing responses and throwing `SpacesRequestError` on failures (`[packages/ui/src/lib/spaces/spaces-api.ts:1-58]()`).
- **Store (`spaces-store.ts`)**: Manages Zustand state for space marks, journey steps (`SpaceCreationStep` in `[packages/ui/src/lib/spaces/spaces-api.ts:122-126]()`), actions (`SpaceAction`), and access/apply dialogs (`[packages/ui/src/lib/spaces/spaces-store.ts:1-118]()`).

Sources:
- [packages/ui/src/lib/spaces/release.ts]()
- [packages/ui/src/lib/spaces/spaces-api.ts:1-126]()
- [packages/ui/src/lib/spaces/spaces-store.ts:1-118]()

## 5. Isolated Spaces Settings & Places UI

- **IsolatedSpacesSettings**: Renders the global toggle for enabling isolated spaces (`isolatedSpacesEnabled`) in Settings (`[packages/ui/src/components/sections/openchamber/IsolatedSpacesSettings.tsx]()`). Not mounted in VSCode builds by design (`[packages/web/server/lib/spaces/DOCUMENTATION.md:28]()`).
- **SpacePlacesSettings (`SpacePlacesSettings.tsx`)**: Displays place runtimes, container health, disk usage, and clean-up options (`[packages/ui/src/components/sections/openchamber/SpacePlacesSettings.tsx:1-44]()`).

Sources:
- [packages/ui/src/components/sections/openchamber/IsolatedSpacesSettings.tsx]()
- [packages/ui/src/components/sections/openchamber/SpacePlacesSettings.tsx:1-44]()
- [packages/web/server/lib/spaces/DOCUMENTATION.md:28]()

## 6. Mermaid Diagrams

### 6.1 Mapping Natural Language Concepts to Code Entities

```mermaid
graph TD
  Space["Space (container with project and agent)"]
  Place["Place (runtime environment)"]
  Gatekeeper["Gatekeeper (network proxy container)"]
  CodeIn["Code In (push code into space)"]
  CodeOut["Code Out (apply code from space)"]
  Dispatcher["Dispatcher (packages/web/server/lib/spaces/dispatcher.js)"]
  Manager["Space Manager (packages/web/server/lib/spaces/manager.js)"]
  Journey["Space Journey (packages/web/server/lib/spaces/journey.js)"]
  Host["Host Orchestration (packages/web/server/lib/spaces/host.js)"]
  SettingsUI["IsolatedSpacesSettings (packages/ui/src/components/sections/openchamber/IsolatedSpacesSettings.tsx)"]
  PlacesUI["SpacePlacesSettings (packages/ui/src/components/sections/openchamber/SpacePlacesSettings.tsx)"]
  Layout["Layout (packages/web/server/lib/spaces/layout.js)"]
  Hardening["Hardening (packages/web/server/lib/spaces/hardening.js)"]
  DockerPlace["Docker Place (packages/web/server/lib/spaces/places/docker.js)"]
  FakeDockerPlace["Fake Docker Place (packages/web/server/lib/spaces/places/fake-docker.js)"]
  Store["Spaces Store (packages/ui/src/lib/spaces/spaces-store.ts)"]
  Api["Spaces API (packages/ui/src/lib/spaces/spaces-api.ts)"]

  Space -->|runs on| Place
  Space -->|secured by| Gatekeeper
  Space -->|receives code via| CodeIn
  Space -->|sends changes via| CodeOut
  Dispatcher -->|forwards HTTP to| Space
  Manager -->|controls lifecycle of| Space, Place, Gatekeeper
  Journey -->|drives lifecycle in| Manager
  Host -->|initializes| Journey, Manager, Dispatcher
  SettingsUI -->|updates config for| Host
  PlacesUI -->|queries api via| Api
  Store -->|reads state via| Api

  Place --> DockerPlace
  Place --> FakeDockerPlace
  Space --> Layout
  Space --> Hardening
```
**Title: "Isolated Spaces Subsystem - Natural Language to Code Entities"**

Sources:
- [packages/web/server/lib/spaces/host.js:1-39]()
- [packages/web/server/lib/spaces/journey.js:1-37]()
- [packages/web/server/lib/spaces/dispatcher.js:1-20]()
- [packages/ui/src/lib/spaces/spaces-store.ts:1-118]()
- [packages/ui/src/lib/spaces/spaces-api.ts:1-58]()

### 6.2 Isolated Spaces Server and Docker Place Interactions

```mermaid
sequenceDiagram
  participant UI as UI Layer (SpacePlacesSettings.tsx)
  participant Server as Host Server (packages/web/server/lib/spaces/host.js)
  participant Manager as Space Manager (packages/web/server/lib/spaces/manager.js)
  participant Place as Docker Place (packages/web/server/lib/spaces/places/docker.js)
  participant Docker as Docker Engine CLI
  participant SpaceContainer as Space Container
  participant GatekeeperContainer as Gatekeeper Container

  UI->>Server: User enables isolatedSpacesEnabled via /api/openchamber/spaces/switch
  Server->>Manager: Read switch on startup, enable spaces
  Server->>Manager: Create space request with spec
  Manager->>Place: createSpace(spaceId, spec)
  Place->>Docker: docker network create (inner and outer)
  Place->>Docker: docker volume create work and home volumes
  Place->>Docker: docker run gatekeeper container (hardened)
  Place->>Docker: docker run space container with readonly tools volume
  Place->>Docker: docker network connect outer network to gatekeeper
  Docker->>GatekeeperContainer: Gatekeeper container startup
  Docker->>SpaceContainer: Space container startup
  Place->>Manager: Space ready
  Manager->>Server: Space available
  Server->>UI: Space available; requests proxied via dispatcher (packages/web/server/lib/spaces/dispatcher.js)
  
  SpaceContainer->>GatekeeperContainer: Network egress via gatekeeper
  UI->>Server: API requests handled by routes (packages/web/server/lib/spaces/routes.js)
```
**Title: "Isolated Spaces Server and Docker Place Interactions"**

Sources:
- [packages/web/server/lib/spaces/host.js:1-39]()
- [packages/web/server/lib/spaces/places/docker.js]()
- [packages/web/server/lib/spaces/hardening.js]()
- [packages/web/server/lib/spaces/dispatcher.js:1-50]()
- [packages/web/server/lib/spaces/routes.js:1-120]()
- [packages/ui/src/components/sections/openchamber/SpacePlacesSettings.tsx:1-44]()

## 7. Summary

The isolated spaces subsystem rigorously implements sandboxed container environments for running OpenChamber agents securely on user projects. Using Docker containers with hardened isolation, readonly tooling volumes, and gatekeeper network proxies, it prevents agents from escaping containment or accessing secrets without explicit grants.

Developed incrementally under a strict feature switch with comprehensive contract and escape tests, the subsystem provides a secure foundation for safe AI agent execution. Its modular architecture separates concerns across layout, hardening, place backends, code transfer, lifecycle management, and HTTP dispatching. The UI layer carefully manages feature gating and configuration.

Sources:
- [packages/web/server/lib/spaces/DOCUMENTATION.md:1-39]()
- [packages/web/server/lib/spaces/host.js:1-39]()

## References and Sources

- [packages/web/server/lib/spaces/DOCUMENTATION.md:1-39]()
- [packages/web/server/lib/spaces/host.js:1-39]()
- [packages/web/server/lib/spaces/journey.js:1-105]()
- [packages/web/server/lib/spaces/dispatcher.js:1-120]()
- [packages/web/server/lib/spaces/routes.js:1-120]()
- [packages/ui/src/lib/spaces/spaces-api.ts:1-126]()
- [packages/ui/src/lib/spaces/spaces-store.ts:1-118]()
- [packages/ui/src/components/sections/openchamber/SpacePlacesSettings.tsx:1-44]()
- [docs/isolated-spaces/DESIGN.md]()
- [docs/isolated-spaces/STAGES.md]()
- [docs/isolated-spaces/TESTING.md]()

---

# Page: Model Routing and Classification

# Model Routing and Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/sections/classification/ClassificationProvidersPage.tsx](packages/ui/src/components/sections/classification/ClassificationProvidersPage.tsx)
- [packages/ui/src/components/sections/classification/ClassifierTestButton.tsx](packages/ui/src/components/sections/classification/ClassifierTestButton.tsx)
- [packages/ui/src/components/sections/classification/CustomEndpointFields.tsx](packages/ui/src/components/sections/classification/CustomEndpointFields.tsx)
- [packages/ui/src/components/sections/routing/RoutingPage.tsx](packages/ui/src/components/sections/routing/RoutingPage.tsx)
- [packages/ui/src/lib/i18n/messages/routing.i18n.ts](packages/ui/src/lib/i18n/messages/routing.i18n.ts)
- [packages/ui/src/lib/routing/routingApi.test.ts](packages/ui/src/lib/routing/routingApi.test.ts)
- [packages/ui/src/lib/routing/routingApi.ts](packages/ui/src/lib/routing/routingApi.ts)
- [packages/ui/src/stores/useRoutingStore.ts](packages/ui/src/stores/useRoutingStore.ts)
- [packages/web/server/lib/routing/DOCUMENTATION.md](packages/web/server/lib/routing/DOCUMENTATION.md)
- [packages/web/server/lib/routing/defaults.js](packages/web/server/lib/routing/defaults.js)
- [packages/web/server/lib/routing/history.js](packages/web/server/lib/routing/history.js)
- [packages/web/server/lib/routing/jev.js](packages/web/server/lib/routing/jev.js)
- [packages/web/server/lib/routing/routes.http.test.js](packages/web/server/lib/routing/routes.http.test.js)
- [packages/web/server/lib/routing/routes.js](packages/web/server/lib/routing/routes.js)
- [packages/web/server/lib/routing/runtime.js](packages/web/server/lib/routing/runtime.js)
- [packages/web/server/lib/routing/runtime.test.js](packages/web/server/lib/routing/runtime.test.js)
- [packages/web/server/lib/routing/store.js](packages/web/server/lib/routing/store.js)
- [packages/web/server/lib/routing/store.test.js](packages/web/server/lib/routing/store.test.js)

</details>



## Purpose and Scope

This page documents the server-side model routing and classification subsystem located in `packages/web/server/lib/routing/` [packages/web/server/lib/routing/DOCUMENTATION.md:1-62](), the client-side `routingApi` communication layer [packages/ui/src/lib/routing/routingApi.ts:1-163](), the `RoutingPage` settings UI [packages/ui/src/components/sections/routing/RoutingPage.tsx:1-148](), and the classification providers configuration pages (`ClassificationProvidersPage`, `CustomEndpointFields`, `ClassifierTestButton`) [packages/ui/src/components/sections/classification/ClassificationProvidersPage.tsx:1-167](), [packages/ui/src/components/sections/classification/CustomEndpointFields.tsx:1-161](), [packages/ui/src/components/sections/classification/ClassifierTestButton.tsx:1-80](). 

The routing subsystem enables automatic model selection per request via the `openchamber/auto` sentinel model, delegating intent classification to TypeSafe's System One decision model (**Jev**) or compatible custom endpoints [packages/web/server/lib/routing/DOCUMENTATION.md:1-12](). It also powers the autonomous permission safety net [packages/web/server/lib/routing/DOCUMENTATION.md:5-11]().

---

## Server-Side Routing Subsystem Architecture

The server-side routing logic is structured across specialized modules within `packages/web/server/lib/routing/`:

*   `defaults.js`: Defines the `openchamber/auto` sentinel (`AUTO_MODEL_REF`), default classification endpoints (`JEV_API_URL`, `ZEN_JEV_API_URL`, `OPENROUTER_JEV_API_URL`, `VERCEL_JEV_API_URL`), prompt instructions (`ROUTING_INSTRUCTIONS`, `SAFETY_INSTRUCTIONS`), and safety categories (`SAFETY_KINDS`) [packages/web/server/lib/routing/defaults.js:1-158]().
*   `store.js`: Manages configuration persistence (`routing.json`, `routing-auth.json`, `classification.json`, `classifier-endpoint.json`) in the OpenChamber data directory, handling default overrides via `resolveEffectiveConfig` [packages/web/server/lib/routing/DOCUMENTATION.md:29-36]().
*   `jev.js`: Implements HTTP payload builders (`buildRoutingRequest`, `buildPermissionRequest`, `buildProbeRequest`), answer decoders (`decideRouting`, `decidePermission`), and `createJevClient` for network communication with timeout guards [packages/web/server/lib/routing/jev.js:1-117]().
*   `history.js`: Extracts and truncates recent conversational turns via `loadRoutingHistory` to provide context for intent classification [packages/web/server/lib/routing/DOCUMENTATION.md:39-43]().
*   `cache.js`: Implements prompt cache preservation logic (`cacheHoldCategory`, `warmWindowMs`) to prevent premature model downgrades when prompt caches are warm [packages/web/server/lib/routing/DOCUMENTATION.md:44-46]().
*   `runtime.js`: Exposes `createRoutingRuntime`, the central orchestrator managing session marking, Jev execution, fallback selection, prompt text extraction (`requestTextOf`, `attachmentHint`, `routingRequestTextOf`), and classifier testing [packages/web/server/lib/routing/runtime.js:1-635]() [packages/web/server/lib/routing/DOCUMENTATION.md:47-57]().
*   `routes.js`: Registers Express API endpoints (`/api/routing`, `/api/routing/token`, `/api/routing/classifier`, etc.) and the middleware interceptor `registerRoutingPromptRewrite` [packages/web/server/lib/routing/routes.js:1-183]() [packages/web/server/lib/routing/DOCUMENTATION.md:58-61]().

### Diagram: Natural Language Space to Code Entity Space — Request Routing Pipeline

```mermaid
graph TD
    UserPrompt[""User Natural Language Prompt + Images""] --> Rewrite[""registerRoutingPromptRewrite (packages/web/server/lib/routing/routes.js)""]
    Rewrite --> CheckSession[""isAutoSession (packages/web/server/lib/routing/runtime.js)""]
    CheckSession -->|Yes| Extract[""routingRequestTextOf / requestTextOf (packages/web/server/lib/routing/runtime.js)""]
    Extract --> History[""loadRoutingHistory (packages/web/server/lib/routing/history.js)""]
    History --> BuildReq[""buildRoutingRequest (packages/web/server/lib/routing/jev.js)""]
    BuildReq --> JevClient[""createJevClient.ask (packages/web/server/lib/routing/jev.js)""]
    JevClient --> Decide[""decideRouting (packages/web/server/lib/routing/jev.js)""]
    Decide --> CacheCheck[""cacheHoldCategory (packages/web/server/lib/routing/cache.js)""]
    CacheCheck --> SwitchModel[""OpenCode SDK Session Model/Agent Switch""]
    SwitchModel --> Proxy[""OpenCode Proxy Engine""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [packages/web/server/lib/routing/routes.js:108-183](), [packages/web/server/lib/routing/runtime.js:47-88](), [packages/web/server/lib/routing/jev.js:13-20](), [packages/web/server/lib/routing/cache.js:1-50]()*.

---

## Request Interception and Rewrite Engine

Because OpenCode 2.x manages model and agent state directly on the session while prompt bodies carry only user text, OpenChamber implements an interception layer in `registerRoutingPromptRewrite` [packages/web/server/lib/routing/routes.js:108-183]() [packages/web/server/lib/routing/DOCUMENTATION.md:65-79]().

1.  **Session Creation Filter**: When a client issues `POST /api/session` with `openchamber/auto`, the sentinel model reference is stripped from the request body so OpenCode initializes the session on its default model [packages/web/server/lib/routing/routes.js:154-158]() [packages/web/server/lib/routing/DOCUMENTATION.md:67-68]().
2.  **Model Selection Intercept**: `POST /api/session/:sessionId/model` with `openchamber/auto` is swallowed by `runtime.noteModelSelection()`. It records in process memory that the session is bound to Auto routing and returns `204 No Content` [packages/web/server/lib/routing/routes.js:160-166]() [packages/web/server/lib/routing/DOCUMENTATION.md:68-71]().
3.  **Prompt & Command Intercept**: `POST /api/session/:sessionId/prompt` and `POST /api/session/:sessionId/command` requests on routed sessions trigger `runtime.routeSend()`. This reads conversational history [packages/web/server/lib/routing/history.js](), queries Jev via `createJevClient` [packages/web/server/lib/routing/jev.js](), evaluates confidence and cache warming rules [packages/web/server/lib/routing/cache.js](), switches the underlying OpenCode session to the resolved model, variant, and agent, and then forwards the unmodified prompt [packages/web/server/lib/routing/DOCUMENTATION.md:70-74]().

### Diagram: Natural Language Space to Code Entity Space — Session Model Switch and Send Interception

```mermaid
graph TD
    ClientRequest[""Client POST /api/session/:id/model""] --> CheckModel[""isAutoModel (packages/web/server/lib/routing/defaults.js)""]
    CheckModel -->|Auto Sentinel| Swallow[""Note Model Selection & Return 204 (packages/web/server/lib/routing/runtime.js)""]
    
    ClientSend[""Client POST /api/session/:id/prompt""] --> CheckSession[""isAutoSession (packages/web/server/lib/routing/runtime.js)""]
    CheckSession -->|Routed| RouteSend[""routeSend() Execution""]
    RouteSend --> Resolve[""resolveAutoSelection()""]
    Resolve --> Apply[""OpenCode Session Model Update API""]
    Apply --> Forward[""Forward Prompt to OpenCode""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [packages/web/server/lib/routing/routes.js:154-176](), [packages/web/server/lib/routing/defaults.js:22-24](), [packages/web/server/lib/routing/runtime.js:1-635]()*.

---

## Client-Side Routing API and State Management

The client interacts with the routing subsystem through `routingApi.ts` [packages/ui/src/lib/routing/routingApi.ts:1-163]() and mirrors server state in `useRoutingStore.ts`.

*   `fetchRoutingState()`: Queries `/api/routing` and validates the response against `routingStateSchema`, returning availability, active classifier sources, token status, and routing configurations [packages/ui/src/lib/routing/routingApi.ts:70-130]().
*   `saveRoutingConfig()`: PUTs updated category mappings and fallback rules to `/api/routing` [packages/ui/src/lib/routing/routingApi.ts:132-137]().
*   `saveRoutingToken()` / `clearRoutingToken()`: Manages the user's TypeSafe API key at `/api/routing/token` [packages/ui/src/lib/routing/routingApi.ts:139-147]().
*   `saveClassifierSource()`: Updates the chosen classification provider (`zen-promo`, `zen-key`, `openrouter`, `vercel`, `typesafe`, `custom`, or `off`) via `/api/routing/classifier` [packages/ui/src/lib/routing/routingApi.ts:43-43, 149-154]().
*   `saveCustomEndpoint()` / `clearCustomEndpoint()`: Configures self-hosted System One endpoints at `/api/routing/classifier/custom` [packages/ui/src/lib/routing/routingApi.ts:156-163]().

Sources: [packages/ui/src/lib/routing/routingApi.ts:1-163]()

---

## Settings UI — Routing and Classification Providers

The settings interface provides controls for Auto mode and classification provider selection across several React components:

*   `RoutingPage.tsx`: Renders the configuration UI under Settings → Routing [packages/ui/src/components/sections/routing/RoutingPage.tsx:1-464](). It allows users to enable Auto mode, configure fallback models and thinking variants via `VariantSelect`, and manage custom task categories (`CategoryRow`) with names, descriptions, models, thinking levels, and specialized agent assignments [packages/ui/src/components/sections/routing/RoutingPage.tsx:56-148]().
*   `ClassificationProvidersPage.tsx`: Renders the provider selection interface under Settings → Providers → Classification providers [packages/ui/src/components/sections/classification/ClassificationProvidersPage.tsx:34-167](). It displays card statuses (`ready`, `notSetUp`, `off`), handles TypeSafe API key input, and manages enterprise mode restrictions.
*   `CustomEndpointFields.tsx`: Provides form fields for custom System One endpoint URL, model identifier, and optional API key [packages/ui/src/components/sections/classification/CustomEndpointFields.tsx:25-161](). It handles draft persistence and validation.
*   `ClassifierTestButton.tsx`: Executes test probe requests (`POST /api/routing/classifier/test`) against the active or draft classification endpoint, displaying round-trip latency, success status, or HTTP error codes without persisting changes [packages/ui/src/components/sections/classification/ClassifierTestButton.tsx:21-80]().

Sources: [packages/ui/src/components/sections/routing/RoutingPage.tsx:1-464](), [packages/ui/src/components/sections/classification/ClassificationProvidersPage.tsx:1-167](), [packages/ui/src/components/sections/classification/CustomEndpointFields.tsx:1-161](), [packages/ui/src/components/sections/classification/ClassifierTestButton.tsx:1-80]()

---

# Page: Real-time Communication

# Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/lib/opencode/provider-tracker.ts](packages/ui/src/lib/opencode/provider-tracker.ts)
- [packages/web/server/lib/event-stream/DOCUMENTATION.md](packages/web/server/lib/event-stream/DOCUMENTATION.md)
- [packages/web/server/lib/event-stream/directory-ws-bridge.js](packages/web/server/lib/event-stream/directory-ws-bridge.js)
- [packages/web/server/lib/event-stream/global-hub.js](packages/web/server/lib/event-stream/global-hub.js)
- [packages/web/server/lib/event-stream/global-hub.test.js](packages/web/server/lib/event-stream/global-hub.test.js)
- [packages/web/server/lib/event-stream/global-ws-bridge.js](packages/web/server/lib/event-stream/global-ws-bridge.js)
- [packages/web/server/lib/event-stream/index.js](packages/web/server/lib/event-stream/index.js)
- [packages/web/server/lib/event-stream/protocol.js](packages/web/server/lib/event-stream/protocol.js)
- [packages/web/server/lib/event-stream/protocol.test.js](packages/web/server/lib/event-stream/protocol.test.js)
- [packages/web/server/lib/event-stream/runtime.js](packages/web/server/lib/event-stream/runtime.js)
- [packages/web/server/lib/event-stream/runtime.test.js](packages/web/server/lib/event-stream/runtime.test.js)
- [packages/web/server/lib/event-stream/upstream-reader.js](packages/web/server/lib/event-stream/upstream-reader.js)
- [packages/web/server/lib/event-stream/upstream-reader.test.js](packages/web/server/lib/event-stream/upstream-reader.test.js)
- [packages/web/server/lib/opencode/startup-pipeline-runtime.js](packages/web/server/lib/opencode/startup-pipeline-runtime.js)

</details>



This page provides a high-level overview of the end-to-end real-time event pipeline and transport mechanisms connecting the OpenCode AI backend to OpenChamber clients deployed on Web, Desktop, VSCode, and Mobile platforms. For detailed deep-dives into specific real-time subsystems, refer to the child pages:
- [Event Stream Pipeline](#6.1) — covers the client SDK wrapper, server SSE runtime, WebSocket bridges, SSE consumer hooks, and VS Code proxying.
- [Notifications and Push](#6.2) — covers the notification subsystem lifecycle, push support (APNS, Web Push), visibility beacons, and settings/templates.

---

## Architecture Overview

The real-time communication layer in OpenChamber enables continuous event updates and synchronization between the OpenCode AI backend and clients. This is implemented via a hybrid transport system where the server consumes Server-Sent Events (SSE) from OpenCode and then fans out updates to connected clients using WebSockets and optionally SSE.

The server runtime separates upstream OpenCode SSE ingestion from downstream client WebSocket connections. This architecture improves scalability and robustness by creating dedicated components:

- **Upstream Reader** — continuously fetches SSE events from OpenCode.
- **Global Message Stream Hub** — maintains a shared SSE reader for global events with a bounded replay buffer.
- **WebSocket Runtime** — handles client WS connections and dispatches events from the global hub or per-directory scoped readers.
- **Client Event Pipeline** — managed by the client SDK (`createEventPipeline`), which negotiates transport, manages reconnections, coalesces deltas, and dispatches normalized events.

This layered design ensures that clients can reliably resynchronize after disconnects using replay buffers keyed by event IDs, handles directory-specific routing, and delivers a consistent real-time experience.

```mermaid
graph TD
    OpenCodeBackend["OpenCode Backend"] -- "SSE stream" --> UpstreamReader["createUpstreamSseReader"]

    subgraph Server["packages/web: Server Runtime"]
        UpstreamReader -- "Normalized Events" --> GlobalHub["createGlobalMessageStreamHub"]
        GlobalHub -- "WS & SSE fanout" --> WsRuntime["createMessageStreamWsRuntime"]
    end

    subgraph Client["packages/ui: Client SDK"]
        WsRuntime -- "WebSocket (JSON Frames)" --> EventPipeline["createEventPipeline"]
        EventPipeline -- "onEvent callbacks" --> SyncProvider["SyncProvider"]
        SyncProvider -- "dispatch events" --> ChildStoreManager["ChildStoreManager"]
    end
```
Sources: [packages/web/server/lib/event-stream/upstream-reader.js:66-82](), [packages/web/server/lib/event-stream/global-hub.js:13-183]()

---

## Event Stream Pipeline

The event stream pipeline covers the flow of real-time events from the OpenCode backend through the server runtime to frontend client stores.

### Server-Side Components

- **Upstream SSE Reader** — The `createUpstreamSseReader` function [packages/web/server/lib/event-stream/upstream-reader.js:66-82]() manages the connection to OpenCode's `/api/event` SSE stream. It tracks the latest event ID, aborts stalled connections after a configurable timeout (e.g., `DEFAULT_UPSTREAM_STALL_TIMEOUT_MS` [packages/web/server/lib/event-stream/upstream-reader.js:3]()), and automatically reconnects with exponential backoff using `Last-Event-ID` headers to avoid lost events [packages/web/server/lib/event-stream/upstream-reader.js:158-160]().
- **Global Message Stream Hub** — The `createGlobalMessageStreamHub` function [packages/web/server/lib/event-stream/global-hub.js:13-22]() builds on the upstream reader to manage subscription-based event dispatching for global events. It buffers a replay suffix of events (default up to `MESSAGE_STREAM_GLOBAL_REPLAY_LIMIT` events and `MESSAGE_STREAM_GLOBAL_REPLAY_BYTES` bytes [packages/web/server/lib/event-stream/global-hub.js:10-11]()) keyed by event IDs to support reliable client reconnection and resynchronization [packages/web/server/lib/event-stream/global-hub.js:100-118](). It also coalesces streaming deltas using `createDeltaCoalescer` [packages/web/server/lib/event-stream/global-hub.js:127]() to reduce event counts while preserving data integrity.
- **WebSocket Runtime** — The `createMessageStreamWsRuntime` function [packages/web/server/lib/opencode/startup-pipeline-runtime.js:91-103]() integrates into the server HTTP(S) layer to upgrade incoming WebSocket connections. It supports two distinct WS endpoints defined in `protocol.js`:
  - `MESSAGE_STREAM_GLOBAL_WS_PATH` (`/api/global/event/ws`) [packages/web/server/lib/event-stream/protocol.js:1]() — for global event streams, connecting clients to the shared global hub.
  - `MESSAGE_STREAM_DIRECTORY_WS_PATH` (`/api/event/ws`) [packages/web/server/lib/event-stream/protocol.js:2]() — for directory-scoped event streams, each with a dedicated upstream SSE reader for isolation.

Client WebSocket connections receive JSON-framed events via these bridges with heartbeat pings (e.g., `MESSAGE_STREAM_WS_HEARTBEAT_INTERVAL_MS` [packages/web/server/lib/event-stream/protocol.js:3]()) automatically sent to keep connections alive. The server also implements backpressure mechanisms, closing connections if `MESSAGE_STREAM_WS_MAX_BUFFERED_BYTES` is exceeded [packages/web/server/lib/event-stream/protocol.js:95-101]().

### Client-Side SDK

The client SDK wraps these transports with `createEventPipeline`, which manages:

- Automatic selection between WebSocket and SSE transports based on availability.
- Reconnection and retry logic with event replay using the last seen event ID.
- Debouncing and delta coalescing of rapid event bursts to optimize UI updates.
- Routing events by directory to relevant stores.

For comprehensive technical documentation of the full pipeline, including SDK internals, server upstream reader, global and directory WS bridges, SSE consumer hooks, and VS Code webview proxying, see the child page [Event Stream Pipeline](#6.1).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        UserExperience["Typing indicators, streaming UI updates"]
        Recovery["Connection recovery, missed event resync"]
    end

    subgraph CodeEntities["Code Entity Space"]
        UserExperience --> EventPipeline["createEventPipeline (client)"]
        EventPipeline --> Reducer["applyDirectoryEvent (store handler)"]
        
        Recovery --> ReconnectHelper["getReconnectCandidateSessionIds (reconnect-recovery.ts)"]
        ReconnectHelper --> SessionMerge["mergeBootstrapSessions (reconnect-recovery.ts)"]
    end
```
Sources: [packages/web/server/lib/event-stream/upstream-reader.js:66-82](), [packages/web/server/lib/event-stream/global-hub.js:13-183](), [packages/web/server/lib/event-stream/protocol.js:1-154](), [packages/web/server/lib/opencode/startup-pipeline-runtime.js:91-103]()

---

## Notifications and Push

Notifications in OpenChamber provide asynchronous user alerts triggered by real-time events or backend status updates. The notification subsystem integrates tightly with the event pipeline but uses specialized transports and delivery mechanisms optimized per platform.

Key aspects include:

- **Server Notifications Runtime** — The `registerNotificationRoutes` function [packages/web/server/lib/notifications/routes.js:27-56]() defines API endpoints for managing push subscriptions and sending notifications. It generates structured notification events, serializes them, and dispatches them to clients.
- **Notification Templates and Formatting** — Defines message payload formats and localization templates for consistency and customization.
- **Push Delivery Mechanisms**:
  - **APNS Support** — The `/api/push/apns-token` routes [packages/web/server/lib/notifications/routes.js:150-194]() handle Apple Push Notification Service (APNS) integration to deliver iOS push notifications via `addOrUpdateApnsToken` and `removeApnsToken`.
  - **Web Push** — The `/api/push/subscribe` routes [packages/web/server/lib/notifications/routes.js:80-145]() allow web clients to subscribe to push notifications. The service worker (`packages/web/src/sw.ts` [packages/web/src/sw.ts:1-100]()) listens for push messages and displays system notifications using `self.registration.showNotification` [packages/web/src/sw.ts:54]().
  - **Desktop IPC** — Electron (desktop) notifications are delivered via IPC to the native environment for a richer user experience.
- **Client Visibility Tracking** — The `usePushVisibilityBeacon` hook [packages/ui/src/hooks/usePushVisibilityBeacon.ts:28-115]() monitors if clients are in the foreground or background to suppress duplicate notifications and improve user experience by calling the server's `/api/push/visibility` endpoint [packages/web/server/lib/notifications/routes.js:196]().
- **Settings and Controls** — User-configurable notification preferences, channels, and templates controlled in the client UI. The `createWebNotificationsAPI` [packages/web/src/api/notifications.ts:287]() handles client-side notification logic, including deduplication [packages/web/src/api/notifications.ts:85-115]() and targeting [packages/web/src/api/notifications.ts:26-32]().

This design allows OpenChamber to provide reliable, platform-appropriate user alerts without negatively impacting essential real-time event processing.

For an in-depth exploration of the notification runtime, message formatting, push integrations, and visibility beacon utilities, see the child page [Notifications and Push](#6.2).

Sources: [packages/web/server/lib/notifications/routes.js:27-56](), [packages/web/server/lib/notifications/routes.js:150-194](), [packages/web/server/lib/notifications/routes.js:80-145](), [packages/web/src/sw.ts:1-100](), [packages/ui/src/hooks/usePushVisibilityBeacon.ts:28-115](), [packages/web/server/lib/notifications/routes.js:196](), [packages/web/src/api/notifications.ts:287](), [packages/web/src/api/notifications.ts:85-115](), [packages/web/src/api/notifications.ts:26-32]()

---

# References and Further Reading

- [Event Stream Pipeline](#6.1): for complete details of SSE bridging, WS runtimes, and client SDK usage.
- [Notifications and Push](#6.2): for notification lifecycle and push integration.
- Event Stream Module Documentation in `packages/web/server/lib/event-stream/DOCUMENTATION.md`
- Upstream SSE Reader Implementation: `packages/web/server/lib/event-stream/upstream-reader.js`
- Global Hub Implementation: `packages/web/server/lib/event-stream/global-hub.js`
- WebSocket Protocol Definitions: `packages/web/server/lib/event-stream/protocol.js`
- Server Startup Pipeline Runtime: `packages/web/server/lib/opencode/startup-pipeline-runtime.js`
- Notification Routes: `packages/web/server/lib/notifications/routes.js`
- Web Service Worker: `packages/web/src/sw.ts`
- Client Notifications API: `packages/web/src/api/notifications.ts`
- Push Visibility Beacon Hook: `packages/ui/src/hooks/usePushVisibilityBeacon.ts`

---

# Page: Event Stream Pipeline

# Event Stream Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/chat/ModelControls.tsx](packages/ui/src/components/chat/ModelControls.tsx)
- [packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx](packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx)
- [packages/ui/src/components/chat/SessionErrorNotice.test.ts](packages/ui/src/components/chat/SessionErrorNotice.test.ts)
- [packages/ui/src/components/chat/SessionErrorNotice.tsx](packages/ui/src/components/chat/SessionErrorNotice.tsx)
- [packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx](packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx)
- [packages/ui/src/components/chat/sessionErrorNoticeState.ts](packages/ui/src/components/chat/sessionErrorNoticeState.ts)
- [packages/ui/src/lib/opencode/client.test.ts](packages/ui/src/lib/opencode/client.test.ts)
- [packages/ui/src/lib/opencode/client.ts](packages/ui/src/lib/opencode/client.ts)
- [packages/ui/src/lib/opencode/events.test.ts](packages/ui/src/lib/opencode/events.test.ts)
- [packages/ui/src/lib/opencode/events.ts](packages/ui/src/lib/opencode/events.ts)
- [packages/ui/src/lib/opencode/model.ts](packages/ui/src/lib/opencode/model.ts)
- [packages/ui/src/lib/opencode/provider-tracker.ts](packages/ui/src/lib/opencode/provider-tracker.ts)
- [packages/ui/src/lib/sessionEvents.ts](packages/ui/src/lib/sessionEvents.ts)
- [packages/ui/src/stores/DOCUMENTATION.md](packages/ui/src/stores/DOCUMENTATION.md)
- [packages/ui/src/stores/useConfigStore.test.ts](packages/ui/src/stores/useConfigStore.test.ts)
- [packages/ui/src/stores/useConfigStore.ts](packages/ui/src/stores/useConfigStore.ts)
- [packages/ui/src/sync/DOCUMENTATION.md](packages/ui/src/sync/DOCUMENTATION.md)
- [packages/ui/src/sync/__tests__/event-reducer.test.js](packages/ui/src/sync/__tests__/event-reducer.test.js)
- [packages/ui/src/sync/__tests__/interrupted-turn-tools.test.ts](packages/ui/src/sync/__tests__/interrupted-turn-tools.test.ts)
- [packages/ui/src/sync/__tests__/issue-2039.test.ts](packages/ui/src/sync/__tests__/issue-2039.test.ts)
- [packages/ui/src/sync/__tests__/materialization.test.ts](packages/ui/src/sync/__tests__/materialization.test.ts)
- [packages/ui/src/sync/__tests__/message-completion-status-poll.test.ts](packages/ui/src/sync/__tests__/message-completion-status-poll.test.ts)
- [packages/ui/src/sync/__tests__/session-switch-resync.test.ts](packages/ui/src/sync/__tests__/session-switch-resync.test.ts)
- [packages/ui/src/sync/directory-recovery-snapshots.test.ts](packages/ui/src/sync/directory-recovery-snapshots.test.ts)
- [packages/ui/src/sync/directory-recovery-snapshots.ts](packages/ui/src/sync/directory-recovery-snapshots.ts)
- [packages/ui/src/sync/event-pipeline.test.ts](packages/ui/src/sync/event-pipeline.test.ts)
- [packages/ui/src/sync/event-pipeline.ts](packages/ui/src/sync/event-pipeline.ts)
- [packages/ui/src/sync/event-reducer.test.ts](packages/ui/src/sync/event-reducer.test.ts)
- [packages/ui/src/sync/event-reducer.ts](packages/ui/src/sync/event-reducer.ts)
- [packages/ui/src/sync/interrupted-turn-recovery.test.ts](packages/ui/src/sync/interrupted-turn-recovery.test.ts)
- [packages/ui/src/sync/materialization.ts](packages/ui/src/sync/materialization.ts)
- [packages/ui/src/sync/session-actions.test.ts](packages/ui/src/sync/session-actions.test.ts)
- [packages/ui/src/sync/session-actions.ts](packages/ui/src/sync/session-actions.ts)
- [packages/ui/src/sync/session-ui-store.test.js](packages/ui/src/sync/session-ui-store.test.js)
- [packages/ui/src/sync/session-ui-store.ts](packages/ui/src/sync/session-ui-store.ts)
- [packages/ui/src/sync/streaming.test.ts](packages/ui/src/sync/streaming.test.ts)
- [packages/ui/src/sync/streaming.ts](packages/ui/src/sync/streaming.ts)
- [packages/ui/src/sync/sync-context.tsx](packages/ui/src/sync/sync-context.tsx)
- [packages/web/server/lib/event-stream/DOCUMENTATION.md](packages/web/server/lib/event-stream/DOCUMENTATION.md)
- [packages/web/server/lib/event-stream/directory-ws-bridge.js](packages/web/server/lib/event-stream/directory-ws-bridge.js)
- [packages/web/server/lib/event-stream/global-hub.js](packages/web/server/lib/event-stream/global-hub.js)
- [packages/web/server/lib/event-stream/global-hub.test.js](packages/web/server/lib/event-stream/global-hub.test.js)
- [packages/web/server/lib/event-stream/global-ws-bridge.js](packages/web/server/lib/event-stream/global-ws-bridge.js)
- [packages/web/server/lib/event-stream/index.js](packages/web/server/lib/event-stream/index.js)
- [packages/web/server/lib/event-stream/protocol.js](packages/web/server/lib/event-stream/protocol.js)
- [packages/web/server/lib/event-stream/protocol.test.js](packages/web/server/lib/event-stream/protocol.test.js)
- [packages/web/server/lib/event-stream/runtime.js](packages/web/server/lib/event-stream/runtime.js)
- [packages/web/server/lib/event-stream/runtime.test.js](packages/web/server/lib/event-stream/runtime.test.js)
- [packages/web/server/lib/event-stream/upstream-reader.js](packages/web/server/lib/event-stream/upstream-reader.js)
- [packages/web/server/lib/event-stream/upstream-reader.test.js](packages/web/server/lib/event-stream/upstream-reader.test.js)
- [packages/web/server/lib/opencode/startup-pipeline-runtime.js](packages/web/server/lib/opencode/startup-pipeline-runtime.js)

</details>



This page documents the end-to-end real-time event stream pipeline essential for delivering live state synchronization from the OpenCode AI backend to the OpenChamber clients, including the React UI, VS Code extension, desktop, and mobile apps. It thoroughly covers the following components:

- The `opencodeClient` SDK wrapper that standardizes backend API access.
- Server-side event-stream runtime modules: upstream-reader, global WebSocket bridge, and directory WebSocket bridges.
- The client-side `createEventPipeline` SSE/WebSocket handler that manages connections, reconnections, and event batching.
- The dispatch process that routes normalized events through reducers to update local and global stores.
- SSE proxying to VS Code webviews via the session activity watcher.

---

## Architecture and Data Flow

The architecture consists of layered event stream runners, bridging raw backend event streams through server-side relays into client-side frameworks that keep UI state synchronized in real time and resilient to transient disconnects.

### Natural Language to Code Entity Mapping Diagram

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Stream["\"AI Generation & Streaming\""]
        NL_Sync["\"Live State Synchronization\""]
        NL_Bridge["\"IDE Webview Proxying\""]
    end

    subgraph "Code_Entity_Space"
        NL_Stream --> UpstreamReader["createUpstreamSseReader\n(packages/web/server/lib/event-stream/upstream-reader.js)"]
        UpstreamReader --> GlobalHub["createGlobalMessageStreamHub\n(packages/web/server/lib/event-stream/global-hub.js)"]
        GlobalHub --> WsRuntime["createMessageStreamWsRuntime\n(packages/web/server/lib/event-stream/runtime.js)"]
        WsRuntime --> EventPipeline["createEventPipeline\n(packages/ui/src/sync/event-pipeline.ts)"]
        EventPipeline --> ApplyDirEvent["applyDirectoryEvent\n(packages/ui/src/sync/sync-context.tsx)"]
        NL_Sync --> ApplyDirEvent
        ApplyDirEvent --> ChildStoreManager["ChildStoreManager\n(packages/ui/src/sync/child-store.ts)"]
        NL_Bridge --> GlobalEventWatcher["startGlobalEventWatcher\n(packages/vscode/src/sessionActivityWatcher.ts)"]
        GlobalEventWatcher --> ChatViewProvider["ChatViewProvider\n(packages/vscode/src/sessionActivityWatcher.ts)"]
    end
```

This diagram highlights the translation from domain terms like streaming and webview proxying into concrete code entities forming the runtime pipeline.

Sources: [packages/web/server/lib/event-stream/upstream-reader.js:66-82](), [packages/web/server/lib/event-stream/global-hub.js:20-27](), [packages/web/server/lib/event-stream/runtime.js:57-72](), [packages/ui/src/sync/event-pipeline.ts:98-101](), [packages/ui/src/sync/sync-context.tsx](), [packages/ui/src/sync/child-store.ts](), [packages/vscode/src/sessionActivityWatcher.ts]()

---

## The `opencodeClient` SDK Wrapper

OpenChamber uses a custom wrapper around the official `@opencode/client` SDK exposing a configured `opencodeClient`. This wrapper:

- Manages directory scoping of API calls via headers like `x-opencode-directory`.
- Resolves the base API URL dynamically from environment variables and runtime context (browser vs desktop) using `getRuntimeUrlResolver` [packages/ui/src/lib/runtime-url.ts]().
- Normalizes and wraps errors from the backend, enriching error objects with status codes, tags, and references.
- Projects wire formats into rich domain models (e.g., sessions, messages, parts).
- Exposes shared transport (`runtimeFetch`) with timeout and authorization enhancements.
- Caches configuration documents with TTL for performance.

The `opencodeClient` instance is embedded in the client sync runtime context, accessible for all store operations requiring backend interactions.

| Code Entity | File Path | Description |
|-------------|-----------|-------------|
| `opencodeClient` | [packages/ui/src/lib/opencode/client.ts:19]() | Configured client instance wrapping `@opencode/client` |
| `SyncSystem.sdk` | [packages/ui/src/sync/sync-context.tsx:130-140]() | The `opencodeClient` held in sync runtime for scoped calls |

Sources: [packages/ui/src/lib/opencode/client.ts:19](), [packages/ui/src/sync/sync-context.tsx:130-140](), [packages/ui/src/lib/runtime-url.ts]()

---

## Server-Side Event-Stream Runtime

The OpenChamber backend uses dedicated modules to reliably consume OpenCode's native server-sent event streams and redistribute them efficiently:

### Upstream Reader

The `createUpstreamSseReader` function [packages/web/server/lib/event-stream/upstream-reader.js:66-82]() implements the logic to connect and read from OpenCode backend SSE event sources.
- It handles stall detection with configurable timeouts (default `DEFAULT_UPSTREAM_STALL_TIMEOUT_MS` 20s) [packages/web/server/lib/event-stream/upstream-reader.js:3,73](), reconnect delays (default `DEFAULT_UPSTREAM_RECONNECT_DELAY_MS` 250 ms) [packages/web/server/lib/event-stream/upstream-reader.js:5,74](), and aborts.
- It parses SSE event envelopes using `parseSseEventEnvelope` [packages/web/server/lib/event-stream/upstream-reader.js:1,70]() and extracts payloads with `Last-Event-ID` tracking for reliable reconnections [packages/web/server/lib/event-stream/upstream-reader.js:158-159]().

### Global WebSocket Bridge

The `createGlobalMessageStreamWsBridge` function [packages/web/server/lib/event-stream/global-ws-bridge.js:1-10]() broadcasts global events (system-wide, cross-directory) over WebSocket connections to clients.
- It manages efficient multiplexing and deduplication.
- It uses `createGlobalMessageStreamHub` [packages/web/server/lib/event-stream/global-hub.js:20-27]() to manage the shared global upstream SSE hub.

### Directory WebSocket Bridge

The `acceptDirectoryMessageStreamWsConnection` function [packages/web/server/lib/event-stream/directory-ws-bridge.js:1-10]() isolates directory-scoped event streams.
- It routes selective events to clients subscribing per project or workspace directory.
- Each directory-scoped connection creates its own `createUpstreamSseReader` instance [packages/web/server/lib/event-stream/runtime.js:121-134]().

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| Upstream Reader | [packages/web/server/lib/event-stream/upstream-reader.js:66-82]() | SSE stream reader with stall & reconnect control |
| Global WS Bridge | [packages/web/server/lib/event-stream/global-ws-bridge.js:1-10]() | Global event WS distribution to clients |
| Directory WS Bridge | [packages/web/server/lib/event-stream/directory-ws-bridge.js:1-10]() | Directory-scoped WS event journey |
| `createMessageStreamWsRuntime` | [packages/web/server/lib/event-stream/runtime.js:57-72]() | Mounts the message-stream WS server and handles upgrades |

Sources: [packages/web/server/lib/event-stream/upstream-reader.js:1-270](), [packages/web/server/lib/event-stream/global-ws-bridge.js:1-10](), [packages/web/server/lib/event-stream/directory-ws-bridge.js:1-10](), [packages/web/server/lib/event-stream/runtime.js:57-72](), [packages/web/server/lib/event-stream/global-hub.js:20-27]()

---

## Client Event Pipeline — `createEventPipeline`

The core client-side event stream consumer is implemented via `createEventPipeline` in [packages/ui/src/sync/event-pipeline.ts:98-101](). This functional API manages:

- **Transport selection:** Automatically tries WebSocket; falls back to SSE if WebSocket fails or is unsupported [packages/ui/src/sync/event-pipeline.ts:92]().
- **Event buffering and debouncing:** Buffers incoming `SyncEvent`s in a batch, emitting them at most every `FLUSH_FRAME_MS` (100 ms) [packages/ui/src/sync/event-pipeline.ts:38](), throttling UI updates.
- **Backpressure handling:** When the server signals backpressure, flush interval expands to `BACKPRESSURE_FLUSH_FRAME_MS` (200 ms) [packages/ui/src/sync/event-pipeline.ts:39]() to ease load.
- **Heartbeat monitoring:** Detects silent connection loss (default timeout `DEFAULT_HEARTBEAT_TIMEOUT_MS` 30s) [packages/ui/src/sync/event-pipeline.ts:43]() and triggers reconnects.
- **Reconnect backoff:** Uses exponential backoff with caps (`RETRY_BACKOFF_CAP_VISIBLE_MS` 5s if page is visible, `RETRY_BACKOFF_CAP_HIDDEN_OR_OFFLINE_MS` 60s if hidden or offline) [packages/ui/src/sync/event-pipeline.ts:53-54]() to conserve resources.
- **Event routing:** Augments events with resolved directory keys and emits batched application-ready events.

### Important Constants

| Name | Value | Purpose |
|------|--------|---------|
| `FLUSH_FRAME_MS` | 100 ms | Normal debounce interval for event batches [packages/ui/src/sync/event-pipeline.ts:38]() |
| `BACKPRESSURE_FLUSH_FRAME_MS` | 200 ms | Debounce interval during server backpressure [packages/ui/src/sync/event-pipeline.ts:39]() |
| `DEFAULT_RECONNECT_DELAY_MS` | 250 ms | Initial reconnect delay after disconnect [packages/ui/src/sync/event-pipeline.ts:42]() |
| `DEFAULT_HEARTBEAT_TIMEOUT_MS` | 30,000 ms | Disconnect client if no events within this period [packages/ui/src/sync/event-pipeline.ts:43]() |
| `RETRY_BACKOFF_CAP_VISIBLE_MS` | 5,000 ms | Max retry delay for visible documents [packages/ui/src/sync/event-pipeline.ts:53]() |
| `RETRY_BACKOFF_CAP_HIDDEN_OR_OFFLINE_MS` | 60,000 ms | Max retry delay for hidden/offline pages [packages/ui/src/sync/event-pipeline.ts:54]() |

### High-Level Flow of `createEventPipeline`

```mermaid
sequenceDiagram
    participant Client as "UI_EventPipeline"
    participant Runtime as "EventPipeline_Runtime"
    participant Server as "OpenCode_Backend_SSE/WS"

    Client->>Runtime: "Connect (WS preferred, SSE fallback)"
    Runtime->>Server: "Establish long-lived streaming connection"
    Server-->>Runtime: "Stream event batches"
    Runtime->>Client: "Buffer events & debounce every FLUSH_FRAME_MS"
    Client->>Stores: "Dispatch normalized SyncEvents"
    Runtime->>Client: "Monitor heartbeat to detect stalls"
    Client->>Runtime: "Reconnect on lost connection or timeout"
```

This stream abstraction delivers a smooth, robust live event delivery experience adaptive to network conditions and runtime capabilities.

Sources: [packages/ui/src/sync/event-pipeline.ts:38-55](), [packages/ui/src/sync/event-pipeline.ts:98-101]()

---

## Event Dispatch and Store Reduction

Once the pipeline yields `SyncEvent`s, the client routes and reduces these events to keep UI stores current.

- **Event Normalization:** Types like `"session.status.1"` are normalized by removing numeric suffixes to consistent keys. `translateWireEvent` [packages/web/server/lib/event-stream/translate-v2.js:1-10]() is responsible for mapping OpenCode 2.x wire events onto the server's own event vocabulary.
- **Directory Resolution:** The event's directory is extracted preferentially from:
  - `event.directory` property (if present)
  - `properties.directory` field on event payload
  - Nested paths like `properties.info.directory`
  - Falls back to global if none found. This logic is encapsulated in `syncEventSessionID` and `routeWireEvent` [packages/ui/src/sync/event-pipeline.ts:20]().
- **Reducers:**
  - `applyDirectoryEvent`: Applies an event to the directory's child store, updating sessions, messages, parts, permissions, etc.
  - `reduceGlobalEvent`: Applies global events affecting global session caches and catalog slices.

These reducers ensure eventual consistency between the raw wire stream and derived client-side domain stores.

| Function/Class | File Path | Description |
|----------------|-----------|-------------|
| `applyDirectoryEvent` | [packages/ui/src/sync/sync-context.tsx]() | Routes event into directory-scoped child Zustand stores |
| `reduceGlobalEvent` | [packages/ui/src/sync/event-reducer.ts]() | Updates global caches and session statuses |
| `ChildStoreManager` | [packages/ui/src/sync/child-store.ts]() | Lives per-directory, stores domain state (session, message, part) |
| `translateWireEvent` | [packages/web/server/lib/event-stream/translate-v2.js:1-10]() | Maps OpenCode 2.x wire events to server vocabulary |

### Directory Resolution Diagram

```mermaid
flowchart TD
    Evt["SyncEvent"] --> DirFromEvent["event.directory?"]
    Evt --> DirFromProps["properties.directory?"]
    Evt --> DirFromInfoDir["properties.info.directory?"]
    DirFromEvent --> DirKey["Resolved directory"]
    DirFromProps --> DirKey
    DirFromInfoDir --> DirKey
    DirKey --> Global["if none -> Global (no directory)"]
```

Sources: [packages/ui/src/sync/sync-context.tsx](), [packages/ui/src/sync/event-reducer.ts](), [packages/ui/src/sync/child-store.ts](), [packages/ui/src/sync/event-pipeline.ts:20](), [packages/web/server/lib/event-stream/translate-v2.js:1-10]()

---

## VS Code Extension SSE Proxying

The VS Code extension integrates this pipeline by proxying the SSE event stream via extension host mechanisms.

- The **SessionActivityWatcher** subscribes to the global SSE event stream and filters events of type `"openchamber:session-status"`.
- It tracks session statuses like `idle`, `busy`, and `retry` and forwards these to the `ChatViewProvider` webview.
- Uses the VS Code webview messaging protocol by posting `openchamber:session-activity` events.
- This allows the VS Code UI to display live session runtime activity synchronously with other clients.

```mermaid
flowchart TD
  SSE_Proxy["OpenCode Backend SSE Proxy"] --> SessionWatcher["SessionActivityWatcher\n(packages/vscode/src/sessionActivityWatcher.ts)"]
  SessionWatcher --> ChatViewProvider["ChatViewProvider\n(packages/vscode/src/sessionActivityWatcher.ts)"]
  ChatViewProvider --> VSCodeWebview["VSCode Webview"]
```

Sources: [packages/vscode/src/sessionActivityWatcher.ts]()

---

# Summary

The Event Stream Pipeline is a foundational capability in OpenChamber enabling live, resilient, and efficient synchronization of runtime events from the OpenCode AI backend across diverse clients.

- The `opencodeClient` SDK wrapper efficiently exposes scoped API calls and seamless error handling.
- Server-side event stream modules relay and broadcast events globally and per directory for targeted clients.
- The client `createEventPipeline` function abstracts transport implementation with automatic fallback, heartbeat monitoring, batching, and backoff.
- Incoming events are normalized, routed by directory, and applied via reducers to update transient UI stores and persistent global caches.
- VS Code extension clients consume the event stream proxied via SSE to sync session statuses in native webviews.

This layered design ensures consistent, low-latency collaboration and insight across OpenChamber’s web, desktop, VS Code, and mobile applications.

---

# References

| Topic | Files / Code Entities |
|-|-|
| `opencodeClient` SDK wrapper and sync runtime integration | [packages/ui/src/lib/opencode/client.ts](), [packages/ui/src/sync/sync-context.tsx]() |
| Server event stream runtime modules | [packages/web/server/lib/event-stream/upstream-reader.js](), [packages/web/server/lib/event-stream/global-ws-bridge.js](), [packages/web/server/lib/event-stream/directory-ws-bridge.js](), [packages/web/server/lib/event-stream/runtime.js]() |
| Client event pipeline (`createEventPipeline`) implementation | [packages/ui/src/sync/event-pipeline.ts]() |
| Event dispatch, reducers, child stores | [packages/ui/src/sync/sync-context.tsx](), [packages/ui/src/sync/child-store.ts](), [packages/ui/src/sync/event-reducer.ts]() |
| VS Code extension SSE proxy and session activity watch | [packages/vscode/src/sessionActivityWatcher.ts]() |

Sources:  
[packages/ui/src/lib/opencode/client.ts]()  
[packages/ui/src/sync/sync-context.tsx]()  
[packages/web/server/lib/event-stream/upstream-reader.js]()  
[packages/web/server/lib/event-stream/global-ws-bridge.js]()  
[packages/web/server/lib/event-stream/directory-ws-bridge.js]()  
[packages/web/server/lib/event-stream/runtime.js]()  
[packages/ui/src/sync/event-pipeline.ts]()  
[packages/ui/src/sync/child-store.ts]()  
[packages/ui/src/sync/event-reducer.ts]()  
[packages/vscode/src/sessionActivityWatcher.ts]()

---

# Page: Notifications and Push

# Notifications and Push

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/hooks/useRoutingSync.ts](packages/ui/src/hooks/useRoutingSync.ts)
- [packages/ui/src/lib/btw.test.ts](packages/ui/src/lib/btw.test.ts)
- [packages/ui/src/lib/btw.ts](packages/ui/src/lib/btw.ts)
- [packages/ui/src/lib/sessionBtwMetadata.test.ts](packages/ui/src/lib/sessionBtwMetadata.test.ts)
- [packages/ui/src/lib/sessionBtwMetadata.ts](packages/ui/src/lib/sessionBtwMetadata.ts)
- [packages/ui/src/stores/permissionStore.test.ts](packages/ui/src/stores/permissionStore.test.ts)
- [packages/ui/src/stores/permissionStore.ts](packages/ui/src/stores/permissionStore.ts)
- [packages/ui/src/stores/utils/permissionAutoAccept.ts](packages/ui/src/stores/utils/permissionAutoAccept.ts)
- [packages/web/server/lib/notifications/DOCUMENTATION.md](packages/web/server/lib/notifications/DOCUMENTATION.md)
- [packages/web/server/lib/notifications/runtime.js](packages/web/server/lib/notifications/runtime.js)
- [packages/web/server/lib/notifications/template-runtime.js](packages/web/server/lib/notifications/template-runtime.js)
- [packages/web/server/lib/notifications/template-runtime.test.js](packages/web/server/lib/notifications/template-runtime.test.js)
- [packages/web/server/lib/notifications/trigger-runtime.test.js](packages/web/server/lib/notifications/trigger-runtime.test.js)
- [packages/web/server/lib/opencode/watcher.js](packages/web/server/lib/opencode/watcher.js)
- [packages/web/server/lib/opencode/watcher.test.js](packages/web/server/lib/opencode/watcher.test.js)
- [packages/web/server/lib/permission-auto-accept/DOCUMENTATION.md](packages/web/server/lib/permission-auto-accept/DOCUMENTATION.md)
- [packages/web/server/lib/permission-auto-accept/runtime.js](packages/web/server/lib/permission-auto-accept/runtime.js)
- [packages/web/server/lib/permission-auto-accept/runtime.test.js](packages/web/server/lib/permission-auto-accept/runtime.test.js)

</details>



## Purpose and Scope
This page documents the end-to-end notification and push subsystem of OpenChamber. It covers server-side event monitoring and template rendering (`packages/web/server/lib/notifications/runtime.js`), HTTP route endpoints for push subscriptions and visibility beacons (`packages/web/server/lib/notifications/routes.js`), the Apple Push Notification service (APNs) and relay runtime for mobile push (`packages/web/server/lib/notifications/apns-runtime.js`), the service worker and web push integration (`packages/web/src/sw.ts`), client visibility tracking (`packages/ui/src/hooks/usePushVisibilityBeacon.ts`), and user configuration (`packages/ui/src/components/sections/openchamber/NotificationSettings.tsx`).

---

## 1. Server Notification Subsystem & Message Formatting

The server-side notification runtime in `packages/web/server/lib/notifications/runtime.js` listens to OpenCode events and determines when to issue notifications for sessions. It uses an event-driven model, responding to triggers such as agent completions, errors, permission requests, and goal states.

### Core Capabilities

- **Session and Client Visibility Checks:** It queries visibility state using `isAnyInteractiveClientVisible()` and related functions. If an interactive client viewing the session is active, it suppresses redundant push notifications to mobile devices.
  [packages/web/server/lib/notifications/runtime.js:28]()

- **Message Template Resolution:** Notification message bodies use customizable templates per event type. Templates are dynamically resolved with variables like session name, messages, model, and timestamps using `resolveNotificationTemplate()`.
  [packages/web/server/lib/notifications/template-runtime.js:46-53]()

- **Message Extraction and Formatting:** Utilities normalize message content to plain text, truncate them to configured limits, and prepare the last assistant message for display via `prepareNotificationLastMessage()`.
  [packages/web/server/lib/notifications/DOCUMENTATION.md:24-25]()

- **Notification Dispatch:** Notifications are dispatched to multiple channels simultaneously:
  - Desktop notifications (`emitDesktopNotification()`)
  - Web push notifications (`sendPushToAllUiSessions()`)
  - iOS APNs notifications (`sendApnsToAllUiSessions()`)
  [packages/web/server/lib/notifications/runtime.js:24-27]()

### Important Implementation Details

- The runtime tracks a set of *pending push tags* representing distinct push message categories (e.g. `ready-<sessionId>`, `permission-<requestKey>`) per device, to compute iOS app icon badge counts. Tags are deduplicated to prevent badge inflation.
  [packages/web/server/lib/notifications/runtime.js:82-91]()

- Native iOS push notifications use a fixed set of localized titles based on event types (e.g. `Agent response is ready`, `Agent needs permission`).
  [packages/web/server/lib/notifications/runtime.js:96-104]()

- Pushes to web clients occur regardless of UI visibility because browser notifications can be surfaced without a visible window.
  [packages/web/server/lib/notifications/DOCUMENTATION.md:54]()

- A session activity probe monitors OpenCode subagent activity to avoid sending 'ready' notifications while background work is still in progress.
  [packages/web/server/lib/notifications/runtime.js:57-62]()

### Notification Trigger Flow

```mermaid
graph TD
    EventStream["OpenCode Event Stream"]
    TriggerRuntime["maybeSendPushForTrigger(payload) in runtime.js"]
    ClientVisibilityCheck["isAnyInteractiveClientVisible()"]
    PrepareMsg["prepareNotificationLastMessage()"]
    TemplateResolve["resolveNotificationTemplate()"]
    DispatchChannels{"Dispatch Notification"}
    DesktopNotify["emitDesktopNotification()"]
    WebPushNotify["sendPushToAllUiSessions()"]
    ApnsNotify["sendApnsToAllUiSessions()"]

    EventStream --> TriggerRuntime
    TriggerRuntime --> ClientVisibilityCheck
    ClientVisibilityCheck -->|No visible client| PrepareMsg
    ClientVisibilityCheck -->|Visible client| SkipNativePush
    PrepareMsg --> TemplateResolve
    TemplateResolve --> DispatchChannels
    DispatchChannels --> DesktopNotify
    DispatchChannels --> WebPushNotify
    DispatchChannels --> ApnsNotify
```

Sources:
`packages/web/server/lib/notifications/runtime.js:1-144`
`packages/web/server/lib/notifications/DOCUMENTATION.md:46-54`

---

## 2. Notification API Routes

The HTTP endpoints for managing notifications live in `packages/web/server/lib/notifications/routes.js`. These routes enable clients to manage push subscriptions, update visibility state, and stream notifications via Server-Sent Events (SSE).

### Key HTTP Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/push/vapid-public-key` | GET | Retrieves server VAPID public key for Web Push |
| `/api/push/subscribe` | POST | Register a new Web Push subscription |
| `/api/push/subscribe` | DELETE | Remove a Web Push subscription |
| `/api/push/apns-token` | POST | Register a native iOS APNs device token |
| `/api/push/apns-token` | DELETE | Remove a native iOS APNs device token |
| `/api/push/visibility` | POST | Update UI client visibility state (heartbeat) |
| `/api/push/visibility` | GET | Query current UI visibility state |
| `/api/notifications/stream` | GET | SSE stream for real-time notifications |
| `/api/session-activity` | GET | Snapshot of session activity status |
| `/api/sessions/:id/view` | POST | Mark a session as viewed by client |
| `/api/sessions/snapshot` | GET | Snapshot of all sessions |
| `/api/sessions/status` | GET | Status of all sessions |
| `/api/sessions/:id/status` | GET | Status of a specific session |
| `/api/sessions/:id/message-sent` | POST | Mark a message as sent for a session |

### Behavior Highlights

- Push subscription registration handlers validate and normalize subscription info (endpoint and keys).
  [packages/web/server/lib/notifications/DOCUMENTATION.md:9]()

- The routes integrate authorization via UI tokens to associate subscriptions/devices with authenticated UI sessions.
  [packages/web/server/lib/notifications/DOCUMENTATION.md:11-12]()

- On visibility update, clients report foreground/background status, which the server uses to gate native push dispatch.
  [packages/web/server/lib/notifications/DOCUMENTATION.md:8-9]()

### Sequence Overview

```mermaid
sequenceDiagram
    participant Client
    participant NotificationRoutes as "/api/push/*"
    participant PushRuntime as "push-runtime.js"
    participant ApnsRuntime as "apns-runtime.js"

    Client->>NotificationRoutes: "POST /api/push/subscribe"
    NotificationRoutes->>PushRuntime: "addOrUpdatePushSubscription(uiToken, subscription)"
    
    Client->>NotificationRoutes: "DELETE /api/push/subscribe"
    NotificationRoutes->>PushRuntime: "removePushSubscription(uiToken, endpoint)"

    Client->>NotificationRoutes: "POST /api/push/apns-token"
    NotificationRoutes->>ApnsRuntime: "addOrUpdateApnsToken(uiToken, deviceToken)"

    Client->>NotificationRoutes: "DELETE /api/push/apns-token"
    NotificationRoutes->>ApnsRuntime: "removeApnsToken(uiToken, deviceToken)"

    Client->>NotificationRoutes: "POST /api/push/visibility"
    NotificationRoutes->>PushRuntime: "updateUiVisibility(uiToken, visible)"
```

Sources:
`packages/web/server/lib/notifications/DOCUMENTATION.md:6-12`

---

## 3. Web Push Service Worker Usage

The client-side service worker is implemented in `packages/web/src/sw.ts`. It handles web push notifications, showing them even when the browser or PWA is not visible.

### Push Event Handling

- The `push` event extracts JSON payload from the push message.
  [packages/web/src/sw.ts:30-31]()

- It checks all client windows for visibility (`client.visibilityState` or `client.focused`).
  [packages/web/src/sw.ts:33-38]()

- If any visible/focused client exists, the notification is suppressed, preventing redundant alerts.
  [packages/web/src/sw.ts:39-40]()

- If no visible client is found, it shows the notification with title, body, icon, badge, and associated data.
  [packages/web/src/sw.ts:42-50]()

### Notification Click Handling

- On notification clicks, it tries to focus an existing client window or create a new one pointing to the pushed URL or root.
  [packages/web/src/sw.ts:52-70]()

- This promotes seamless deep linking from notifications into the app.

### Service Worker Push Handling Flow

```mermaid
graph TD
    PushEvent["'push' event listener"]
    GetClients["self.clients.matchAll({type:'window'})"]
    CheckClientVisible{"Any client visible or focused?"}
    SuppressNotify["Suppress notification"]
    ShowNotify["self.registration.showNotification()"]

    NotificationClick["'notificationclick' event"]
    FocusWindow["Focus or navigate existing client or openWindow"]

    PushEvent --> GetClients
    GetClients --> CheckClientVisible
    CheckClientVisible -->|Yes| SuppressNotify
    CheckClientVisible -->|No| ShowNotify
    ShowNotify --> NotificationClick
    NotificationClick --> FocusWindow
```

Sources:
`packages/web/src/sw.ts:28-96`

---

## 4. APNs Runtime for iOS Push

The native iOS push notification system is handled by `packages/web/server/lib/notifications/apns-runtime.js`. It abstracts the integration with Apple Push Notification service using two modes:

### Delivery Modes

- **Relay Mode (Default):**
  - The server generates an ECDSA P-256 signing keypair (`getOrCreateRelayKeypair`).
  [packages/web/server/lib/notifications/DOCUMENTATION.md:12]()
  - It sends signed payloads to a Cloudflare relay endpoint (`https://api.openchamber.dev/v1/push/send`) which manages the shared APNs key and certificate.
  [packages/web/server/lib/notifications/DOCUMENTATION.md:12]()
  - This mode requires no user configuration of APNs keys.

- **Direct Mode (Fallback):**
  - Enabled by setting environment variable `OPENCHAMBER_PUSH_RELAY_DISABLED=true`.
  [packages/web/server/lib/notifications/DOCUMENTATION.md:12]()
  - The server signs ES256 JWT tokens using Node crypto and HTTP/2.
  [packages/web/server/lib/notifications/DOCUMENTATION.md:12]()
  - Intended for advanced or self-hosting users.

### Token Management

- Device tokens are stored per UI session and platform (iOS or Android).
  [packages/web/server/lib/notifications/DOCUMENTATION.md:12]()

- Invalidated tokens are automatically purged from the token store to avoid unnecessary pushes.
  [packages/web/server/lib/notifications/DOCUMENTATION.md:12]()

### APNs Delivery Mode Diagram

```mermaid
graph TD
    SendPush["sendApnsToAllUiSessions()"]
    RelayCheck{"Is OPENCHAMBER_PUSH_RELAY_DISABLED=true?"}
    RelayMode["Sign payload, POST to Cloudflare Relay"]
    DirectMode["Sign ES256 JWT, send HTTP/2 request to APNs"]
    AppleAPNs["Apple Push Notification service"]

    SendPush --> RelayCheck
    RelayCheck -->|No| RelayMode
    RelayCheck -->|Yes| DirectMode
    RelayMode --> AppleAPNs
    DirectMode --> AppleAPNs
```

Sources:
`packages/web/server/lib/notifications/DOCUMENTATION.md:10-12`

---

## 5. Client Visibility Beacon (`usePushVisibilityBeacon`)

To optimize notification delivery, clients signal their UI visibility to the server, suppressing push when the app is active.

The React hook `usePushVisibilityBeacon` (`packages/ui/src/hooks/usePushVisibilityBeacon.ts`) implements this logic considering platform-specific behaviors:

### Behavior Overview

- **On Capacitor Native Apps (iOS/Android):**
  - Listens explicitly to native lifecycle events `App.appStateChange` from Capacitor's plugin.
  [packages/ui/src/apps/useNativePushRegistration.ts:10-11]()
  - A heartbeat repeats visibility=true while active.

- **On Web / Desktop:**
  - Listens to `document.visibilityState` and `window` focus/blur events.
  - Sends visibility updates when the page becomes visible or hidden, sending heartbeats periodically while visible.

- Visibility updates invoke the runtime API `push.setVisibility({ visible, platform })`, allowing the server to classify clients by platform and reduce unnecessary native pushes when an interactive client is present.

### Visibility Beacon Flow

```mermaid
graph TD
    Start["usePushVisibilityBeacon() initialization"]
    PlatformTest{"Is Capacitor Native App?"}
    CapacitorListener["Subscribe to App.appStateChange events"]
    WebListener["Listen to document.visibilityState, window focus/blur"]
    VisibilityUpdate["Invoke push.setVisibility({ visible, platform })"]
    Heartbeat["Send periodic heartbeat while visible"]

    Start --> PlatformTest
    PlatformTest -->|Yes| CapacitorListener
    PlatformTest -->|No| WebListener
    CapacitorListener --> VisibilityUpdate
    WebListener --> VisibilityUpdate
    VisibilityUpdate --> Heartbeat
```

Sources:
`packages/ui/src/hooks/usePushVisibilityBeacon.ts`

---

## 6. Web Notification Stream (`useWebNotificationStream`)

The `useWebNotificationStream` hook (`packages/ui/src/hooks/useWebNotificationStream.ts`) is responsible for consuming server-sent notifications and displaying them as toasts or native browser notifications.

### Behavior Overview

- **Enabled Check:** The stream is only active if enabled in options and the runtime is appropriate.
- **Event Subscription:** It subscribes to event streams and filters for notification events.
- **Settings Check:** It respects the user's `nativeNotificationsEnabled` setting from `useUIStore`.
- **Focus-Based Suppression:** If the UI is focused and requirements permit, it suppresses redundant notifications.
- **Runtime API Delivery:** Otherwise, it delegates notification delivery to registered platform APIs (`notifications.notifyAgentCompletion`).

### Web Notification Stream Flow

```mermaid
graph TD
    Start["useWebNotificationStream()"]
    EnabledCheck{"Enabled & Web Runtime?"}
    SubscribeEvents["subscribeOpenchamberEvents()"]
    NotificationEvent["'notification' event received"]
    SettingsCheck{"nativeNotificationsEnabled?"}
    FocusCheck{"UI Focused & requireHidden not false?"}
    Suppress["Suppress notification"]
    DeliverToRuntime["apis?.notifications?.notifyAgentCompletion()"]

    Start --> EnabledCheck
    EnabledCheck -->|Yes| SubscribeEvents
    EnabledCheck -->|No| End
    SubscribeEvents --> NotificationEvent
    NotificationEvent --> SettingsCheck
    SettingsCheck -->|No| End
    SettingsCheck -->|Yes| FocusCheck
    FocusCheck -->|Yes| Suppress
    FocusCheck -->|No| DeliverToRuntime
```

Sources:
`packages/ui/src/hooks/useWebNotificationStream.ts`

---

## 7. Notification Settings and Templates UI

Users configure notification preferences and message templates via UI components in `packages/ui/src/components/sections/openchamber/NotificationSettings.tsx`.

### Features

- Detects runtime environment: Desktop shell, VSCode extension, native mobile app, or web browser.

- Manages:
  - Native notifications enable/disable and permission requests.
  - Web Push subscription state and toggling.
  - Notification categories settings (completion, error, question, subtasks).
  - Message template editing: users can customize notification titles and bodies per event type using template variables.

- React state is backed by `useUIStore` with persistence via settings dump.

### Notification Settings Interaction Diagram

```mermaid
graph TD
    SettingsUI["NotificationSettings.tsx"]
    NativeNotifyPerm["Request Notification.permission"]
    WebPushSub["PushManager.subscribe() / unsubscribe()"]
    StoreState["useUIStore: notificationTemplates, nativeStatus"]
    PersistSettings["Persist settings to disk"]

    SettingsUI --> NativeNotifyPerm
    SettingsUI --> WebPushSub
    SettingsUI --> StoreState
    StoreState --> PersistSettings
```

Sources:
`packages/ui/src/components/sections/openchamber/NotificationSettings.tsx`

---

## 8. Permission Auto-Accept Notifications

The permission auto-accept runtime (`packages/web/server/lib/permission-auto-accept/runtime.js`) manages policies for how OpenChamber handles tool permissions. This system also integrates with notifications to inform the user about permission requests that require manual intervention.

### Policy Modes

Each session can have one of three permission modes:
- `ask`: Every request waits for user input.
- `safety`: Requests are accepted if the safety net (Jev) deems them safe; otherwise, they wait for the user.
- `auto`: Every request is automatically accepted.
[packages/web/server/lib/permission-auto-accept/DOCUMENTATION.md:9-14]()

### Notification Integration

- The notification trigger runtime (`packages/web/server/lib/notifications/runtime.js`) consults `getIsSessionAutoAccepting` to determine if a permission request should be suppressed because it will be auto-accepted.
  [packages/web/server/lib/notifications/runtime.js:38-65]()

- If a permission request is `held` or `failed` by the auto-accept runtime, an `openchamber:permission-auto-accept.left-for-user` event is broadcast.
  [packages/web/server/lib/permission-auto-accept/DOCUMENTATION.md:37]()

- The client-side store `usePermissionStore` (`packages/ui/src/stores/permissionStore.ts`) projects server policy and renders pending requests until authoritative replies arrive.
  [packages/web/server/lib/permission-auto-accept/DOCUMENTATION.md:48]()

### Permission Auto-Accept Flow

```mermaid
graph TD
    OpenCodeEvent["OpenCode Event: permission.asked"]
    PermissionAutoAcceptRuntime["createPermissionAutoAcceptRuntime() in runtime.js"]
    ResolveMode["Resolve Session Mode (ask, safety, auto)"]
    EvaluatePermission["evaluatePermission() if mode is 'safety'"]
    ReplyPermission["Reply to permission request"]
    BroadcastEvent["broadcastGlobalUiEvent('openchamber:permission-auto-accept.left-for-user')"]
    NotificationTriggerRuntime["createNotificationTriggerRuntime()"]
    GetIsSessionAutoAccepting["getIsSessionAutoAccepting()"]
    SuppressNotification["Suppress Notification"]
    SendNotification["Send Notification"]

    OpenCodeEvent --> PermissionAutoAcceptRuntime
    PermissionAutoAcceptRuntime --> ResolveMode
    ResolveMode -->|Mode is 'safety'| EvaluatePermission
    ResolveMode -->|Mode is 'auto'| ReplyPermission
    EvaluatePermission -->|Accepted| ReplyPermission
    EvaluatePermission -->|Held/Failed| BroadcastEvent
    ReplyPermission --> NotificationTriggerRuntime
    BroadcastEvent --> NotificationTriggerRuntime
    NotificationTriggerRuntime --> GetIsSessionAutoAccepting
    GetIsSessionAutoAccepting -->|True auto-accepted| SuppressNotification
    GetIsSessionAutoAccepting -->|False needs user input| SendNotification
```

Sources:
`packages/web/server/lib/permission-auto-accept/DOCUMENTATION.md:1-53`
`packages/web/server/lib/permission-auto-accept/runtime.js:1-120`
`packages/ui/src/stores/permissionStore.ts:1-50`

---

# Page: Authentication and Remote Access

# Authentication and Remote Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/auth/SessionAuthGate.behavior.test.tsx](packages/ui/src/components/auth/SessionAuthGate.behavior.test.tsx)
- [packages/ui/src/components/auth/SessionAuthGate.test.ts](packages/ui/src/components/auth/SessionAuthGate.test.ts)
- [packages/ui/src/components/auth/SessionAuthGate.tsx](packages/ui/src/components/auth/SessionAuthGate.tsx)
- [packages/ui/src/components/auth/sessionAuthGateState.ts](packages/ui/src/components/auth/sessionAuthGateState.ts)
- [packages/ui/src/components/chat/message/timeFormat.ts](packages/ui/src/components/chat/message/timeFormat.ts)
- [packages/ui/src/components/sections/openchamber/PasskeySettings.tsx](packages/ui/src/components/sections/openchamber/PasskeySettings.tsx)
- [packages/ui/src/components/sections/shared/SettingsSection.tsx](packages/ui/src/components/sections/shared/SettingsSection.tsx)
- [packages/ui/src/hooks/useKeybind.test.ts](packages/ui/src/hooks/useKeybind.test.ts)
- [packages/ui/src/hooks/useKeybind.ts](packages/ui/src/hooks/useKeybind.ts)
- [packages/ui/src/lib/passkeys.ts](packages/ui/src/lib/passkeys.ts)
- [packages/ui/src/lib/shortcuts.test.ts](packages/ui/src/lib/shortcuts.test.ts)
- [packages/ui/src/lib/timeFormat.ts](packages/ui/src/lib/timeFormat.ts)
- [packages/web/server/lib/notifications/push-runtime.js](packages/web/server/lib/notifications/push-runtime.js)
- [packages/web/server/lib/notifications/push-runtime.test.js](packages/web/server/lib/notifications/push-runtime.test.js)
- [packages/web/server/lib/security/request-security.js](packages/web/server/lib/security/request-security.js)
- [packages/web/server/lib/security/request-security.test.js](packages/web/server/lib/security/request-security.test.js)
- [packages/web/server/lib/tts/openai-sdk.js](packages/web/server/lib/tts/openai-sdk.js)
- [packages/web/server/lib/ui-auth/DOCUMENTATION.md](packages/web/server/lib/ui-auth/DOCUMENTATION.md)
- [packages/web/server/lib/ui-auth/session-cookie.js](packages/web/server/lib/ui-auth/session-cookie.js)
- [packages/web/server/lib/ui-auth/session-cookie.test.js](packages/web/server/lib/ui-auth/session-cookie.test.js)
- [packages/web/server/lib/ui-auth/ui-auth.js](packages/web/server/lib/ui-auth/ui-auth.js)
- [packages/web/server/lib/ui-auth/ui-auth.test.js](packages/web/server/lib/ui-auth/ui-auth.test.js)
- [packages/web/server/lib/ui-auth/ui-passkeys.js](packages/web/server/lib/ui-auth/ui-passkeys.js)

</details>



This page details the security architecture, authentication runtimes, and remote access layers of OpenChamber. It covers the `SessionAuthGate` state machine, server-side `ui-auth` and `request-security` modules, cookie-based sessions, client tokens, passkey integration, TunnelSettings for Cloudflare tunnels, the OpenChamber Relay transport, dev tunnels, SSH-based remote instances, and the desktop host switcher.

---

## SessionAuthGate State Machine and UI-Auth Runtime

The `SessionAuthGate` React component is the main gatekeeper for UI authentication, ensuring users must authenticate before accessing the main application. Its internal state machine handles session status polling and login flows.

The main states are:

- `pending`: On initial mount, the gate polls `/auth/session` to check session validity.
- `authenticated`: Session is valid, UI renders normally.
- `locked`: Session invalid or absent; prompts for password or passkey login.
- `rate-limited`: When backend returns a rate-limit error due to excessive login attempts.
- `error`: Network or unexpected errors with exponential backoff retry.

```mermaid
flowchart TD
  AppMount["App Mount"] --> CheckRuntime["isVSCodeRuntime()?"]
  CheckRuntime -- Yes --> Auth["State: authenticated"]
  CheckRuntime -- No --> FetchStat["Fetch /auth/session"]

  FetchStat -- 200 --> Auth
  FetchStat -- 401 --> Locked["State: locked"]
  FetchStat -- 429 --> RateLimited["State: rate-limited"]
  FetchStat -- 5xx/NetworkError --> Retry{"Retries < 4?"}
  
  Retry -- Yes --> FetchStat
  Retry -- No --> Error["State: error"]

  Locked --> Submit["submitPassword()"]
  Submit -- Success --> Auth
  Submit -- Failure --> Locked
```

This state machine also integrates passkey authentication flows and fallback password submission.

### UI-Auth Runtime (Backend)

The backend `ui-auth` runtime manages:

- Session cookie issuance and validation via the `oc_ui_session` cookie scoped by host and port to isolate sessions.
- Rate limiting with lockout and retry windows to mitigate brute force attempts.
- Authentication endpoints including session creation, validation, passkey registration and authentication, session resetting.
- Support for bearer client tokens, enabling trusted-device access that decouples client authentication from UI sessions.

Session cookies are scoped with `HttpOnly` and `SameSite=Lax` flags, with TTL defaults of 12 hours for regular sessions and 7 days for trusted device sessions [packages/web/server/lib/ui-auth/ui-auth.js:16-29]().

The rate limiter tracks failures keyed by client IP or a "no-ip" sentinel when unavailable and enforces a maximum attempts window with a lockout period [packages/web/server/lib/ui-auth/ui-auth.js:33-37]().

The cookie name architecture accounts for a browser security quirk where cookies are shared across ports on the same hostname. The cookie name appends the port (e.g. `oc_ui_session_3000`) when an explicit port is present, isolating sessions per instance [packages/web/server/lib/security/request-security.test.js:84-95]().

```mermaid
graph LR
  UIAuth["UI-Auth Runtime (ui-auth.js)"] -->|Issue and validate| SessionCookie["Cookie: oc_ui_session_<port>"]
  UIAuth -->|Rate limiting| RateLimiter["RateLimiter (IP + no-IP keys)"]
  UIAuth -->|Bearer tokens| ClientTokens["Trusted device client tokens (client-auth)"]
```

Sources:  
`[packages/ui/src/components/auth/SessionAuthGate.tsx:1-172]()`  
`[packages/ui/src/components/auth/sessionAuthGateState.ts:1-10]()`  
`[packages/web/server/lib/ui-auth/ui-auth.js:1-220]()`  
`[packages/web/server/lib/ui-auth/DOCUMENTATION.md]()`  
`[packages/web/server/lib/ui-auth/session-cookie.js]()`  
`[packages/web/server/lib/security/request-security.test.js:84-95]()`

---

## Request Security and Cookie-Based Sessions

The `request-security` runtime provides middleware to protect incoming HTTP requests, particularly WebSocket upgrades, with:

- Enforcement of allowed origins, including trusted packaged client origins (`openchamber-ui://app`, Capacitor WebView origins) [packages/web/server/lib/security/request-security.js:65-69]().
- Extraction of session tokens from well-scoped cookies matching the request host and port [packages/web/server/lib/security/request-security.js:71-92]().
- Rejection of unauthorized WebSocket upgrade attempts with proper HTTP error codes [packages/web/server/lib/security/request-security.js:94-124]().
- Recognition of external hosts via trusted forwarded headers (`x-forwarded-host` and `x-forwarded-proto`), supporting reverse proxy TLS termination scenarios [packages/web/server/lib/security/request-security.js:134-151]().

This ensures that cookies used for session identity are isolated per port (linking with `ui-auth` session cookie naming), and WebSocket connections from unauthorized origins are rejected to prevent CSRF or cross-origin attacks.

```mermaid
sequenceDiagram
  participant Client
  participant ServerSec as RequestSecurity
  participant UIAuth
  Client->>ServerSec: HTTP or WebSocket request with Origin / Cookie
  ServerSec->>UIAuth: Extract session cookie name (per port)
  UIAuth->>ServerSec: Validate session token
  ServerSec-->>Client: Accept or reject (401/403)
```

Sources:  
`[packages/web/server/lib/security/request-security.js:1-164]()`  
`[packages/web/server/lib/security/request-security.test.js:1-154]()`  
`[packages/web/server/lib/ui-auth/session-cookie.js]()`

---

## Passkeys Authentication

OpenChamber supports passwordless authentication using WebAuthn passkeys:

- The browser uses client APIs (`@simplewebauthn/browser`) to register and authenticate passkeys bound to the user [packages/ui/src/components/auth/SessionAuthGate.tsx:2-30]().
- Server-side facilities exist to manage passkey registration options, verify signed assertions, list registered passkeys, and revoke them [packages/web/server/lib/ui-auth/ui-auth.js:12-14]().
- Passkeys bind a credential to the user session with challenge TTLs and secure challenge issuance.
- The `SessionAuthGate` UI integrates passkey login alongside password fallback, providing a smooth user experience [packages/ui/src/components/auth/SessionAuthGate.tsx:23-30]()
- Passkey enrollment status is queried via the authentication runtime [packages/ui/src/components/auth/SessionAuthGate.tsx:26-28]().

This leverages the `ui-passkeys.js` module and associated server APIs to manage WebAuthn lifecycles securely.

Sources:  
`[packages/ui/src/components/auth/SessionAuthGate.tsx:2-30]()`  
`[packages/web/server/lib/ui-auth/ui-passkeys.js]()`  
`[packages/web/server/lib/ui-auth/DOCUMENTATION.md]()`

---

## TunnelSettings and Cloudflare Tunnels

Remote access configuration is exposed to users via the `TunnelSettings` component, allowing control over Cloudflare tunnel modes:

| Mode            | Description                                                  |
|-----------------|--------------------------------------------------------------|
| Quick Tunnel    | Ephemeral tunnels on `trycloudflare.com` for ad-hoc usage.   |
| Managed Remote  | Persistent Cloudflare-managed tunnels with configured domains.|
| Managed Local   | Local daemon controls tunnel lifecycle with custom tokens.   |

Connect links issued with tunnels embed bootstrap tokens (`BootstrapTTL`) typically ranging from 3 minutes to 24 hours, controlling initial connection time limits.

Session cookies issued within tunnel connections have their own TTL (`SessionTTL`), ranging from minutes to days, to balance security with usability.

The `TunnelSettings` UI manages these modes and related bootstrap/token lifecycle parameters.

Sources:  
`[packages/ui/src/components/sections/openchamber/TunnelSettings.tsx]()`

---

## OpenChamber Relay Transport and Dev Tunnels

OpenChamber's Relay transport enables NAT traversal and firewall bypass by relaying encrypted traffic through a hosted or self-hosted relay service:

- The Relay service (often deployed as a Cloudflare Worker) acts as a stateless message broker.
- Hosts establish outgoing WebSocket connections maintaining control and data tunnels.
- Clients connect through the relay, which multiplexes streams (HTTP, SSE, WebSocket).
- Encryption leverages ECDH key agreement with AEAD framing, ensuring end-to-end encrypted tunnels.
- The protocol handles flow control, downstream scheduling, and codec framing.
- Dev tunnels support local developer forwards and debugging, integrating with Electron's relay-dev-tunnel bridge and the server runtime.

```mermaid
graph TD
  RelayService["OpenChamber Relay Service (Cloudflare Worker)"]
  HostClient["Host Client (server/lib/relay/host-client.js)"]
  UIClient["Client Library (ui/src/lib/relay/tunnel-client.ts)"]

  HostClient -->|WebSocket Control/Data| RelayService
  UIClient -->|WebSocket| RelayService
  RelayService -.->|End-to-end encryption layer| EncryptedTunnel
  EncryptedTunnel --> Multiplexer["Tunnel Multiplexing (HTTP, SSE, WS)"]
```

This architecture enables universal connectivity across network boundaries.

Sources:  
`[packages/web/server/lib/relay/DOCUMENTATION.md]()`  
`[packages/web/server/lib/relay/service.js]()`  
`[packages/ui/src/lib/desktopHosts.ts]()`  
`[packages/electron/relay-dev-tunnel.mjs]()`  
`[packages/web/server/lib/dev-tunnel/runtime.js]()`

---

## Desktop Host Switcher, SSH Remotes, and Remote Instances

Multiple OpenChamber instances, including remote hosts, are managed via the desktop app and UI components:

- **DesktopHostSwitcher.tsx** maintains a list of known hosts with status and authentication tokens (`clientToken`) scoped per host [packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:11]().
- Hosts are probed asynchronously to check status (`desktopHostProbe`), with states including online, offline, relayed, and error.
- SSH-based remote instances leverage `desktopSshConnect()` lifecycle managing SSH config resolution, key authentication, control master processes, remote probe, OpenChamber serve startup, and port forwarding phases.

```mermaid
stateDiagram-v2
    [*] --> config_resolved : "Resolve SSH Config"
    config_resolved --> auth_check : "Verify Keys"
    auth_check --> master_connecting : "Spawn SSH ControlMaster"
    master_connecting --> remote_probe : "Check Remote Binary"
    remote_probe --> server_starting : "Run 'openchamber serve'"
    server_starting --> forwarding : "Setup Port Forwards"
    forwarding --> ready : "Tunnel Active"
    ready --> [*]
    
    state ErrorHandling {
      remote_probe --> Error : "Probe Failure"
      server_starting --> Error : "Startup Error"
    }
```

- The `RemoteInstancesPage.tsx` provides UI for onboarding, managing, and pairing remote hosts via pairing links or QR codes.
- Client tokens allow secure desktop host runtime API authentication independent of browser session cookies [packages/ui/src/components/auth/SessionAuthGate.tsx:142-162]().
- Relay-based hosts and SSH remotes coexist transparently for users through integrated host lists and status indicators.

Sources:  
`[packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:1-181]()`  
`[packages/ui/src/lib/desktopHosts.ts]()`  
`[packages/ui/src/lib/desktopSsh.ts]()`  
`[packages/ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx]()`  
`[packages/ui/src/components/auth/SessionAuthGate.tsx:142-162]()`

---

## Child Pages for Details

This page provides a high-level overview of authentication and remote access. For full technical and implementation details, see:

- **7.1 Relay and Tunnels** — Detailed documentation of the OpenChamber Relay transport internals (tunnel-host, host-client), encryption, flow control, Cloudflare Quick and Managed tunnel modes, tunnel authentication, and lifecycle of connect links.
- **7.2 Remote Instances and Host Switching** — Covers the `DesktopHostSwitcher`, probing and status management of desktop hosts, remote SSH instances, onboarding flows, runtime configuration and the `SessionAuthGate` integration.

---

# Summary Diagram

```mermaid
graph LR
  subgraph Authentication
    SessionAuthGate["SessionAuthGate (ui/src/components/auth)"]
    UiAuth["UI-Auth Runtime (web/server/lib/ui-auth)"]
    RequestSec["Request Security Middleware (web/server/lib/security)"]
    Passkeys["Passkeys (ui/src/lib/passkeys.ts)"]
  end

  subgraph Session
    CookieSessions["Cookie-Based Sessions (oc_ui_session)"]
    ClientTokens["Desktop Client Tokens (desktopHosts.ts)"]
  end

  subgraph RemoteAccess
    TunnelSettings["TunnelSettings UI (ui/src/components/sections/openchamber/TunnelSettings.tsx)"]
    RelayTransport["Relay Transport (web/server/lib/relay/, ui/src/lib/relay/)"]
    DevTunnels["Dev Tunnels (electron/relay-dev-tunnel.mjs)"]
    DesktopSwitcher["DesktopHostSwitcher (ui/src/components/desktop/DesktopHostSwitcher.tsx)"]
    RemoteInstances["RemoteInstancesPage (ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx)"]
    SSHRemote["SSH Remote Instances (lib/desktopSsh.ts)"]
  end

  SessionAuthGate --> UiAuth
  UiAuth --> CookieSessions
  SessionAuthGate --> Passkeys
  SessionAuthGate --> ClientTokens
  TunnelSettings --> RelayTransport
  RelayTransport --> DesktopSwitcher
  DesktopSwitcher --> RemoteInstances
  RemoteInstances --> SSHRemote
  RelayTransport <--> DevTunnels
```

---

**Sources:**  
- `[packages/ui/src/components/auth/SessionAuthGate.tsx:1-172]()`  
- `[packages/ui/src/components/auth/sessionAuthGateState.ts:1-10]()`  
- `[packages/web/server/lib/ui-auth/ui-auth.js:1-220]()`  
- `[packages/web/server/lib/security/request-security.js:1-164]()`  
- `[packages/ui/src/lib/passkeys.ts]()`  
- `[packages/ui/src/components/sections/openchamber/TunnelSettings.tsx]()`  
- `[packages/web/server/lib/relay/DOCUMENTATION.md]()`  
- `[packages/web/server/lib/relay/service.js]()`  
- `[packages/ui/src/lib/desktopHosts.ts]()`  
- `[packages/electron/relay-dev-tunnel.mjs]()`  
- `[packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:1-181]()`  
- `[packages/ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx]()`  
- `[packages/ui/src/lib/desktopSsh.ts]()`

---

# Page: Relay and Tunnels

# Relay and Tunnels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/mobileConnections.test.ts](packages/ui/src/apps/mobileConnections.test.ts)
- [packages/ui/src/apps/mobileConnections.ts](packages/ui/src/apps/mobileConnections.ts)
- [packages/ui/src/apps/mobileRelayFetch.test.ts](packages/ui/src/apps/mobileRelayFetch.test.ts)
- [packages/ui/src/apps/mobileRelayFetch.ts](packages/ui/src/apps/mobileRelayFetch.ts)
- [packages/ui/src/lib/relay/crypto.ts](packages/ui/src/lib/relay/crypto.ts)
- [packages/ui/src/lib/relay/handshake.ts](packages/ui/src/lib/relay/handshake.ts)
- [packages/ui/src/lib/relay/protocol.ts](packages/ui/src/lib/relay/protocol.ts)
- [packages/ui/src/lib/relay/runtime-tunnel.ts](packages/ui/src/lib/relay/runtime-tunnel.ts)
- [packages/ui/src/lib/relay/tunnel-client.test.ts](packages/ui/src/lib/relay/tunnel-client.test.ts)
- [packages/ui/src/lib/relay/tunnel-client.ts](packages/ui/src/lib/relay/tunnel-client.ts)
- [packages/ui/src/lib/relay/tunnel-codec.ts](packages/ui/src/lib/relay/tunnel-codec.ts)
- [packages/ui/src/lib/relay/tunnel-payloads.ts](packages/ui/src/lib/relay/tunnel-payloads.ts)
- [packages/web/server/lib/opencode/bootstrap-runtime.js](packages/web/server/lib/opencode/bootstrap-runtime.js)
- [packages/web/server/lib/opencode/core-routes.js](packages/web/server/lib/opencode/core-routes.js)
- [packages/web/server/lib/opencode/core-routes.test.js](packages/web/server/lib/opencode/core-routes.test.js)
- [packages/web/server/lib/opencode/feature-routes-runtime.js](packages/web/server/lib/opencode/feature-routes-runtime.js)
- [packages/web/server/lib/opencode/tunnel-auth.js](packages/web/server/lib/opencode/tunnel-auth.js)
- [packages/web/server/lib/relay/DOCUMENTATION.md](packages/web/server/lib/relay/DOCUMENTATION.md)
- [packages/web/server/lib/relay/cross-compat.test.js](packages/web/server/lib/relay/cross-compat.test.js)
- [packages/web/server/lib/relay/downstream-scheduler.js](packages/web/server/lib/relay/downstream-scheduler.js)
- [packages/web/server/lib/relay/downstream-scheduler.test.js](packages/web/server/lib/relay/downstream-scheduler.test.js)
- [packages/web/server/lib/relay/e2ee.js](packages/web/server/lib/relay/e2ee.js)
- [packages/web/server/lib/relay/flow-control.test.js](packages/web/server/lib/relay/flow-control.test.js)
- [packages/web/server/lib/relay/host-client.js](packages/web/server/lib/relay/host-client.js)
- [packages/web/server/lib/relay/host-client.test.js](packages/web/server/lib/relay/host-client.test.js)
- [packages/web/server/lib/relay/host-lock.js](packages/web/server/lib/relay/host-lock.js)
- [packages/web/server/lib/relay/host-lock.test.js](packages/web/server/lib/relay/host-lock.test.js)
- [packages/web/server/lib/relay/service.js](packages/web/server/lib/relay/service.js)
- [packages/web/server/lib/relay/service.test.js](packages/web/server/lib/relay/service.test.js)
- [packages/web/server/lib/relay/tunnel-codec.js](packages/web/server/lib/relay/tunnel-codec.js)
- [packages/web/server/lib/relay/tunnel-compression.test.js](packages/web/server/lib/relay/tunnel-compression.test.js)
- [packages/web/server/lib/relay/tunnel-host.js](packages/web/server/lib/relay/tunnel-host.js)
- [packages/web/server/lib/relay/tunnel-host.test.js](packages/web/server/lib/relay/tunnel-host.test.js)

</details>



This section documents the OpenChamber Relay and Tunnel transport mechanism designed to enable secure, multiplexed remote access to a local OpenChamber instance from clients behind NAT or without a public endpoint. It covers the host-side relay implementation, client-side interactions, Cloudflare Quick/Managed tunnel modes, tunnel authentication, and the connect-link lifecycle. This page provides in-depth explanations of the protocol layers, encryption methods, flow control, downstream scheduling, and detailed diagrams mapping natural language concepts to code entities. Familiarity with the OpenChamber backend and real-time event handling is assumed.

---

## 7.1 OpenChamber Relay Transport Overview

The **OpenChamber Relay** is a private relay service infrastructure that allows OpenChamber clients (including mobile, desktop, and web UIs) to connect to a user’s OpenChamber instance securely without the need for inbound ports or public IP addresses.

- The local OpenChamber instance creates and maintains *outbound* WebSocket connections to the relay service.
- The relay broker forwards encrypted traffic between client and host.
- Traffic is **end-to-end encrypted (E2EE)** between client and host; the relay acts purely as an opaque message transporter.
- Multiplexing supports multiple concurrent HTTP requests, Server-Sent Events (SSE), and WebSocket substreams over a single encrypted tunnel connection.

The relay employs a layered architecture:

| Layer | Description |
| :---- | :----------------------------------------------------------------------------------------- |
| 1     | Relay routing: outbound WebSocket connections, connection brokering, and host authentication |
| 2     | End-to-end encryption: authenticated encrypted channel between client and host |
| 3     | Tunnel multiplexing: multiplexed HTTP, SSE, and WebSocket substreams over the encrypted tunnel |

The host-side relay runs inside the OpenChamber web server process (`packages/web/server/lib/relay/`), supporting all deployment targets, including desktop Electron, headless servers, and CLI-based installs. Client-side relay code (`packages/ui/src/lib/relay/`) manages the initiator end for these transports. The relay broker service itself is implemented as a Cloudflare Worker within the OpenChamber website infrastructure.

Sources: [packages/web/server/lib/relay/DOCUMENTATION.md:1-10]()

### Key Host-side Components

- **`service.js`**: Relay configuration, HTTP API routes (`/api/openchamber/relay/*`), lifecycle management, and exposure of pairing candidates. [packages/web/server/lib/relay/DOCUMENTATION.md:22-22]()
- **`identity.js`**: Manages persistent signing and encryption keypairs defining the host’s identity and trust anchor used for E2EE. [packages/web/server/lib/relay/DOCUMENTATION.md:23-23]()
- **`host-client.js`**: Manages outbound relay WebSocket connections; includes one `host-control` socket for state management and one or more `host-data` sockets implementing E2EE responder handshakes with clients. [packages/web/server/lib/relay/host-client.js:1-555]()
- **`host-lock.js`**: Coordinates singleton relay host claim among multiple local OpenChamber instances sharing a data directory. [packages/web/server/lib/relay/DOCUMENTATION.md:25-25]()
- **`tunnel-host.js`**: Dispatches decrypted tunnel frames to a local loopback origin, proxying HTTP fetch and WebSocket streams. [packages/web/server/lib/relay/tunnel-host.js:1-689]()
- **`downstream-scheduler.js`**: Implements packet flow control and schedules delivery of decrypted frames with round-robin fairness. [packages/web/server/lib/relay/DOCUMENTATION.md:28-28]()
- **`e2ee.js` and `tunnel-codec.js`**: Provide the cryptographic primitives and framing logic for data encryption and tunnel codec processing. [packages/web/server/lib/relay/DOCUMENTATION.md:29-29]()

Sources: [packages/web/server/lib/relay/DOCUMENTATION.md:22-29](), [packages/web/server/lib/relay/host-client.js:1-555](), [packages/web/server/lib/relay/tunnel-host.js:1-689]()

---

## 7.2 Relay Protocol and Tunnel Codec

The relay protocol comprises three framing layers, implemented symmetrically on host and client:

- **Layer 1: Relay routing**
  WebSocket connections establish roles (`host-control`, `host-data`, `client`) and authenticate by serverId. The relay broker routes messages between clients and hosts. [packages/web/server/lib/relay/DOCUMENTATION.md:15-16]()

- **Layer 2: End-to-End Encryption (E2EE)**
  Uses ECDH key agreement combined with AEAD framing for confidentiality and integrity. Each client connection conducts an E2EE handshake establishing session keys (the host side acts as the responder). [packages/web/server/lib/relay/DOCUMENTATION.md:17-19]()

- **Layer 3: Tunnel Multiplexing**
  Multiplexes HTTP requests/responses, SSE streams, and WebSocket substreams. Frames are encoded/decoded using a custom protocol and optionally batched to optimize performance. [packages/web/server/lib/relay/DOCUMENTATION.md:20-21]()

### Tunnel Frame Types

The transport uses various frame types, identified by an enum shared by host and client code, including:

- `HttpRequest`, `HttpResponse`, `HttpBody`, `StreamEnd`, `StreamAbort`
- `WsOpen`, `WsMessage`, `WsClose`
- `Ping`, `Pong`
- `DeliveryAck`

Frames include stream IDs for multiplexing concurrent request/response pairs. Payload data is encoded as JSON or binary buffers.

Sources: [packages/ui/src/lib/relay/protocol.ts](), [packages/web/server/lib/relay/tunnel-codec.js:1-100]()

### Encoding and Batching

- `tunnel-codec.js` handles frame encode/decode. [packages/web/server/lib/relay/tunnel-codec.js:1-100]()
- Outgoing frames are batched by default within a small window (~150ms) to reduce WebSocket message overhead. [packages/ui/src/lib/relay/tunnel-client.ts:20-25]()
- Large payloads may be fragmented into multiple frames and reassembled. [packages/ui/src/lib/relay/tunnel-codec.ts:95-105]()

Sources: [packages/ui/src/lib/relay/tunnel-client.ts:20-25](), [packages/ui/src/lib/relay/tunnel-codec.ts:95-105](), [packages/web/server/lib/relay/tunnel-codec.js:1-100]()

---

## 7.3 Host Client (`host-client.js`)

The **host client** manages outbound relay connections from the local server to the relay worker:

- Maintains a persistent **control socket** with role `host-control`, which manages relay state and enumerates connected client sessions. [packages/web/server/lib/relay/host-client.js:90-110]()
- For each client, opens a **data socket** (`host-data` role) performing an E2EE responder handshake to establish encrypted communication. [packages/web/server/lib/relay/host-client.js:90-110]()
- Each data socket decrypts frames and forwards them to a corresponding `tunnel-host` instance. [packages/web/server/lib/relay/host-client.js:100-115]()
- Automatically reconnects with backoff if connections close unexpectedly. [packages/web/server/lib/relay/host-client.js:100-120]()
- Detects ghost clients to cleanup unused sockets. [packages/web/server/lib/relay/host-client.js:50-65]()
- Supports configurable batching and flow control for outgoing frames. [packages/web/server/lib/relay/host-client.js:90-100]()

### Key Functions

- `startRelayHost(options)` — initializes and manages relay connections. [packages/web/server/lib/relay/host-client.js:93-100]()
- Handshake is implemented through `createHostHandshake`. [packages/web/server/lib/relay/host-client.js:9-12]()
- Uses a `DownstreamScheduler` instance to schedule output frames fairly and according to client credits. [packages/web/server/lib/relay/host-client.js:10-15]()

### Data Flow Diagram: Host Client Components

```mermaid
flowchart TD
    subgraph HostClientModule ["packages/web/server/lib/relay/host-client.js"]
        direction TB
        Identity["identity.js"]
        ControlSocket["host-control WebSocket"]
        DataSocket["host-data WebSocket"]
        TunnelHost["tunnel-host.js Dispatcher"]
        DownstreamScheduler["downstream-scheduler.js Scheduler"]
    end

    Identity -->|SignsAuth| ControlSocket
    ControlSocket -->|CoordinatesClients| DataSocket
    DataSocket -->|DecryptsFrames| TunnelHost
    TunnelHost -->|QueuesFrames| DownstreamScheduler
```
Sources: [packages/web/server/lib/relay/host-client.js:90-110]()

---

## 7.4 Tunnel Host Dispatcher (`tunnel-host.js`)

Responsible for handling multiplexed tunnel streams on the host side:

- Receives decrypted tunnel frames from data sockets. [packages/web/server/lib/relay/tunnel-host.js:1-25]()
- Dispatches multiplexed HTTP(S) requests to a local loopback server via streaming `fetch()` calls to `http://127.0.0.1:<port>`. [packages/web/server/lib/relay/tunnel-host.js:130-160]()
- Supports WebSocket substreams by creating WebSocket clients connected to local endpoints. [packages/web/server/lib/relay/tunnel-host.js:130-160]()
- Applies strict path allowlists (e.g., `/health`, `/api/*`, `/auth/*`) and sanitizes headers (removing hop-by-hop headers). [packages/web/server/lib/relay/tunnel-host.js:25-45](), [packages/web/server/lib/relay/tunnel-host.js:50-60]()
- Maintains backpressure on reading frames if relay buffers reach 4MB to avoid overflowing memory. [packages/web/server/lib/relay/tunnel-host.js:95-105]()
- Supports explicit request abort with timeout of 15 seconds to detect stalled streams. [packages/web/server/lib/relay/tunnel-host.js:105-115]()

### Data Flow Diagram: Tunnel Host Dispatching

```mermaid
sequenceDiagram
  participant RelayHost as "tunnel-host.js"
  participant Loopback as "Local Server (127.0.0.1:<port>)"
  RelayHost->>Loopback: "HTTP fetch (streaming request bodies)"
  Loopback-->>RelayHost: "HTTP response (streamed bodies)"
  RelayHost->>Loopback: "WebSocket client connection for WS streams"
  Loopback-->>RelayHost: "WebSocket responses"
```
Sources: [packages/web/server/lib/relay/tunnel-host.js:1-174]()

---

## 7.5 End-to-End Encryption (`e2ee.js`)

The E2EE layer ensures confidentiality and integrity between clients and hosts:

- Host identity comprises a persistent ECDSA signing key and ECDH encryption keypair. [packages/web/server/lib/relay/DOCUMENTATION.md:23-23]()
- Connections are authenticated using relay authentication signatures over connection parameters to prevent spoofing. [packages/web/server/lib/relay/DOCUMENTATION.md:15-16]()
- The handshake protocol involves ephemeral ECDH key exchanges on both sides establishing AEAD session encryption keys. [packages/ui/src/lib/relay/handshake.ts:1-20]()
- AEAD encryptor and decryptor primitives manage nonce-based authenticated encryption for tunnel frames. [packages/web/server/lib/relay/e2ee.js:1-20]()
- Replay protection is provided by strictly increasing counters embedded in ciphertexts. [packages/web/server/lib/relay/e2ee.js:1-20]()
- Encrypted frames remain opaque to the relay broker, which only routes them. [packages/web/server/lib/relay/DOCUMENTATION.md:8-8]()

Sources: [packages/web/server/lib/relay/DOCUMENTATION.md:8-23](), [packages/web/server/lib/relay/e2ee.js:1-20](), [packages/ui/src/lib/relay/handshake.ts:1-20]()

---

## 7.6 Downstream Scheduler (`downstream-scheduler.js`)

This component manages flow control and frame scheduling for sending data frames downstream to clients:

- Implements TCP-style delivery credits to avoid overwhelming clients. [packages/web/server/lib/relay/downstream-scheduler.js:1-30]()
- Uses round-robin scheduling to fairly deliver frames among multiple concurrent streams. [packages/web/server/lib/relay/downstream-scheduler.js:1-30]()
- Enforces maximum chunk sizes on frame deliveries (e.g., 16 KB). [packages/web/server/lib/relay/downstream-scheduler.js:1-30]()
- Integrates with the batching layer to optimize WebSocket message emission. [packages/web/server/lib/relay/downstream-scheduler.js:1-30]()

Sources: [packages/web/server/lib/relay/downstream-scheduler.js:1-30]()

---

## 7.7 Client Side Relay Tunnel (`tunnel-client.ts`)

The client-side relay tunnel:

- Connects to the relay service via WebSocket (`role=client`). [packages/ui/src/lib/relay/tunnel-client.ts:1-10]()
- Performs the E2EE handshake as the initiator, deriving encryption keys using the host’s encryption public key. [packages/ui/src/lib/relay/tunnel-client.ts:8-15]()
- Provides a `fetch`-compatible API that proxies HTTP and SSE requests over the encrypted tunnel. [packages/ui/src/lib/relay/tunnel-client.ts:100-150]()
- Supports multiplexed WebSocket substream connections on top of the encrypted stream. [packages/ui/src/lib/relay/tunnel-client.ts:120-165]()
- Implements frame batching to reduce message overhead. [packages/ui/src/lib/relay/tunnel-client.ts:20-35]()
- Applies flow control with downstream credits and schedules outgoing frames. [packages/ui/src/lib/relay/tunnel-client.ts:30-45]()
- Supports automatic reconnect and error-handling with connection status subscriptions. [packages/ui/src/lib/relay/tunnel-client.ts:168-183]()

### Client Architecture Diagram

```mermaid
flowchart TD
  subgraph RelayTunnelClient ["packages/ui/src/lib/relay/tunnel-client.ts"]
    WS["Relay WebSocket (client role)"]
    Initiator["E2EE Initiator (handshake.ts)"]
    Mux["Tunnel Multiplexer (HTTP/SSE/WS)"]
  end

    WS -->|Handshake| Initiator
    Initiator -->|SecureStream| Mux
    Mux -->|ProxyTraffic| Application["Client UI Application"]
```
Sources: [packages/ui/src/lib/relay/tunnel-client.ts:1-197]()

---

## 7.8 Cloudflare Quick and Managed Tunnel Modes

OpenChamber supports two main tunnel service modes leveraging Cloudflare infrastructure:

- **Quick Tunnel**: Automatically provisions a temporary Cloudflare tunnel endpoint linked to the local instance, managed entirely internally. [packages/web/bin/lib/cli-tunnel-capabilities.js:1-9]()
- **Managed Tunnel**: User-configured Cloudflare tunnels with authentication, access controls, and extended TTLs. [packages/web/bin/lib/cli-tunnel-profiles.js:1-10]()

Tunnel sessions are authenticated with pairing secrets and tokens exchanged securely via the relay protocol.

Sources: [packages/web/bin/lib/cli-tunnel-capabilities.js:1-9](), [packages/web/bin/lib/cli-tunnel-profiles.js:1-10]()

---

## 7.9 Tunnel Authentication (`tunnel-auth.js`)

This module manages authentication and session lifecycle for tunnel connections:

- Generates and validates bootstrap tokens (one-time tokens for pairing and establishing tunnel sessions). [packages/web/server/lib/opencode/tunnel-auth.js:1-50]()
- Tracks active tunnel sessions in an in-memory Map keyed by session IDs. [packages/web/server/lib/opencode/tunnel-auth.js:20-80]()
- Applies rate-limiting on connect attempts to mitigate brute-force or abuse. [packages/web/server/lib/opencode/tunnel-auth.js:50-100]()
- Manages `oc_tunnel_session` cookies for session persistence on clients. [packages/web/server/lib/opencode/tunnel-auth.js:80-120]()
- Classifies request scopes as `"local"`, `"tunnel"`, or `"external"` for route protection logic [packages/web/server/lib/opencode/core-routes.js:45-52]().
- Provides middleware to enforce tunnel session authentication on tunneled routes. [packages/web/server/lib/opencode/tunnel-auth.js:100-150]()
- Integrates with UI auth and endpoint access control to secure tunnel access. [packages/web/server/lib/opencode/tunnel-auth.js:1-252]()

Sources: [packages/web/server/lib/opencode/tunnel-auth.js:1-252](), [packages/web/server/lib/opencode/core-routes.js:45-52]()

---

## 7.10 Connect-Link Lifecycle

The client-host connection lifecycle using the relay tunnel:

1. The client obtains a connect link containing the host's identity, public encryption key, and relay connection candidates. [packages/ui/src/apps/mobileConnections.ts:96-123]()
2. The client opens a WebSocket to the relay server and authenticates via a bootstrap token. [packages/ui/src/lib/relay/tunnel-client.ts:1-10]()
3. The E2EE handshake (ECDH key exchange plus AEAD framing) establishes a secure encrypted tunnel. [packages/ui/src/lib/relay/tunnel-client.ts:8-15]()
4. Multiplexed HTTP, SSE, and WebSocket connections are proxied over the encrypted tunnel to the local host. [packages/ui/src/lib/relay/tunnel-client.ts:100-165]()
5. The tunnel session remains active until disconnected or timing out after inactivity. [packages/ui/src/lib/relay/tunnel-client.ts:1-197]()
6. Clients transparently handle reconnection and session recovery on network interruptions. [packages/ui/src/lib/relay/tunnel-client.ts:168-183]()
7. The host manages concurrency via `host-lock.js`, ensuring at most a single relay host instance per data directory to prevent conflicting tunnels. [packages/web/server/lib/relay/DOCUMENTATION.md:25-26]()

Sources: [packages/ui/src/apps/mobileConnections.ts:96-123](), [packages/ui/src/lib/relay/tunnel-client.ts:1-197](), [packages/web/server/lib/relay/DOCUMENTATION.md:25-26]()

---

## Diagrams Bridging Natural Language to Code Entities

### Relay Host System High-Level Architecture

```mermaid
graph LR
  OC["OpenChamberHostInstance"] -->|Maintains| HRC["startRelayHost(host-client.js)"]
  HRC -->|Opens| CS["host-control WebSocket"]
  HRC -->|Manages| DS["host-data WebSocket"]
  DS -->|FeedsDecrypted| TH["createTunnelHost(tunnel-host.js)"]
  TH -->|ProxiesFetch| LS["LocalLoopbackServer(127.0.0.1:<port>)"]
  TH -->|ProxiesWS| LWS["LocalWebSocketEndpoints"]
  HRC -->|SchedulesFrames| DSCH["DownstreamScheduler(downstream-scheduler.js)"]
```
Sources: [packages/web/server/lib/relay/host-client.js:93-100](), [packages/web/server/lib/relay/tunnel-host.js:144-148]()

### Client Relay Tunnel Components and Flow

```mermaid
graph LR
  ClientApp -->|ProxyAPIs| RTC["createRelayTunnelClient(tunnel-client.ts)"]
  RTC -->|Connects| RWS["RelayWebSocket(clientRole)"]
  RTC -->|Handshake| E2I["createClientHandshake(handshake.ts)"]
  RTC -->|MuxCodec| TC["tunnel-codec.ts"]
  RWS -->|EncryptedFrames| RS["CloudflareWorkerRelayBroker"]
  RS -->|Forward| HDS["HostDataSocket(host-client.js)"]
  HDS -->|Responder| E2R["createHostHandshake(e2ee.js)"]
```
Sources: [packages/ui/src/lib/relay/tunnel-client.ts:1-197](), [packages/web/server/lib/relay/host-client.js:1-555]()

---

## Summary Table: Key Files and Roles

| File | Role |
| :--- | :--- |
| `packages/web/server/lib/relay/service.js` | Relay service setup, control routes, and pairing exposure |
| `packages/web/server/lib/relay/identity.js` | Host identity key management and relay signing |
| `packages/web/server/lib/relay/host-client.js` | Relay host client: manages control and data sockets |
| `packages/web/server/lib/relay/host-lock.js` | Manages singleton relay host claim per data directory |
| `packages/web/server/lib/relay/tunnel-host.js` | Tunnel multiplexing and dispatch to local loopback server |
| `packages/web/server/lib/relay/downstream-scheduler.js` | Frame flow control and scheduling for downstream delivery |
| `packages/web/server/lib/relay/e2ee.js` | Host-side end-to-end encryption and handshake |
| `packages/web/server/lib/relay/tunnel-codec.js` | Frame codec, encoding/decoding, batching |
| `packages/ui/src/lib/relay/tunnel-client.ts` | Client-side relay tunnel implementation |
| `packages/web/server/lib/opencode/tunnel-auth.js` | Tunnel session authentication and cookie management |

Sources: [packages/web/server/lib/relay/DOCUMENTATION.md:1-250]()

---

# Page: Remote Instances and Host Switching

# Remote Instances and Host Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/electron/README.md](packages/electron/README.md)
- [packages/electron/main.mjs](packages/electron/main.mjs)
- [packages/electron/ssh-manager.mjs](packages/electron/ssh-manager.mjs)
- [packages/electron/ssh-manager.test.mjs](packages/electron/ssh-manager.test.mjs)
- [packages/electron/startup-url-selection.mjs](packages/electron/startup-url-selection.mjs)
- [packages/electron/startup-url-selection.test.mjs](packages/electron/startup-url-selection.test.mjs)
- [packages/ui/src/App.tsx](packages/ui/src/App.tsx)
- [packages/ui/src/components/auth/SessionAuthGate.behavior.test.tsx](packages/ui/src/components/auth/SessionAuthGate.behavior.test.tsx)
- [packages/ui/src/components/auth/SessionAuthGate.test.ts](packages/ui/src/components/auth/SessionAuthGate.test.ts)
- [packages/ui/src/components/auth/SessionAuthGate.tsx](packages/ui/src/components/auth/SessionAuthGate.tsx)
- [packages/ui/src/components/auth/sessionAuthGateState.ts](packages/ui/src/components/auth/sessionAuthGateState.ts)
- [packages/ui/src/components/desktop/DesktopHostSwitcher.tsx](packages/ui/src/components/desktop/DesktopHostSwitcher.tsx)
- [packages/ui/src/components/desktop/DesktopInstanceMenu.tsx](packages/ui/src/components/desktop/DesktopInstanceMenu.tsx)
- [packages/ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx](packages/ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx)
- [packages/ui/src/contexts/theme-storage.test.ts](packages/ui/src/contexts/theme-storage.test.ts)
- [packages/ui/src/contexts/theme-storage.ts](packages/ui/src/contexts/theme-storage.ts)
- [packages/ui/src/hooks/useKeybind.test.ts](packages/ui/src/hooks/useKeybind.test.ts)
- [packages/ui/src/hooks/useKeybind.ts](packages/ui/src/hooks/useKeybind.ts)
- [packages/ui/src/lib/desktopCurrentHost.test.ts](packages/ui/src/lib/desktopCurrentHost.test.ts)
- [packages/ui/src/lib/desktopCurrentHost.ts](packages/ui/src/lib/desktopCurrentHost.ts)
- [packages/ui/src/lib/desktopHostStatus.test.ts](packages/ui/src/lib/desktopHostStatus.test.ts)
- [packages/ui/src/lib/desktopHostStatus.ts](packages/ui/src/lib/desktopHostStatus.ts)
- [packages/ui/src/lib/desktopHosts.test.ts](packages/ui/src/lib/desktopHosts.test.ts)
- [packages/ui/src/lib/desktopHosts.ts](packages/ui/src/lib/desktopHosts.ts)
- [packages/ui/src/lib/desktopRelayRestore.ts](packages/ui/src/lib/desktopRelayRestore.ts)
- [packages/ui/src/lib/runtime-switch.runtime-key.test.ts](packages/ui/src/lib/runtime-switch.runtime-key.test.ts)
- [packages/ui/src/lib/runtime-switch.test.ts](packages/ui/src/lib/runtime-switch.test.ts)
- [packages/ui/src/lib/runtime-switch.ts](packages/ui/src/lib/runtime-switch.ts)
- [packages/ui/src/lib/shortcuts.test.ts](packages/ui/src/lib/shortcuts.test.ts)
- [packages/ui/src/stores/useQuotaStore.same-origin.test.ts](packages/ui/src/stores/useQuotaStore.same-origin.test.ts)

</details>



This wiki page documents the remote instances and host switching subsystem within OpenChamber Desktop and UI. It details how multiple OpenChamber backend instances—local or remote—are managed, how users switch between them, the runtime configurations involved, SSH remote instance support, relay restoration processes, onboarding flows for host setup, and their integration with session authentication gating.

---

## 1. Introduction and Scope

OpenChamber’s architecture supports running multiple backend instances either locally (embedded in the Electron desktop host) or remotely, accessed over network URLs, SSH tunnels, or the OpenChamber Relay private tunneling system. Primarily utilized within the Electron desktop client and browser UI, this subsystem enables:

- Maintaining a persistent list of known desktop hosts (`DesktopHost`) [packages/ui/src/lib/desktopHosts.ts:42-57]().
- Connectivity and authentication probing to monitor host reachability and health status [packages/ui/src/lib/desktopHostStatus.ts:126-155]().
- Switching the runtime API base URL, authentication tokens, and headers to the currently selected host via `switchRuntimeEndpoint()` [packages/ui/src/lib/runtime-switch.ts:162-223]().
- Restoring private relay tunnel connections upon startup [packages/ui/src/lib/desktopRelayRestore.ts:1()]().
- Onboarding and recovery flows for host configuration.
- Managing SSH remote instances with process lifecycles and structured logging [packages/electron/ssh-manager.mjs:1-53]().
- Integrating host switching with session authentication gating (`SessionAuthGate`) [packages/ui/src/components/auth/SessionAuthGate.tsx:11]().

Sources:  
[packages/ui/src/lib/desktopHosts.ts:42-57]()  
[packages/ui/src/lib/desktopHostStatus.ts:126-155]()  
[packages/ui/src/lib/runtime-switch.ts:162-223]()  
[packages/ui/src/lib/desktopRelayRestore.ts:1]()  
[packages/electron/ssh-manager.mjs:1-53]()  
[packages/ui/src/components/auth/SessionAuthGate.tsx:11]()  

---

## 2. DesktopHostSwitcher Component

The `DesktopHostSwitcher` React component is the primary interface for viewing, selecting, and managing desktop hosts and remote instances [packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:1-51]().

### Functional Responsibilities

- **Host List Rendering**: Displays all configured hosts alongside dynamic connection status indicators and latency metrics [packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:1-63]().
- **Status Management**: Evaluates states such as `ok`, `auth`, `unreachable`, `update-recommended`, and `incompatible` using the shared status store [packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:93-141]().
- **Probing**: Periodically triggers background reachability checks against known endpoints [packages/ui/src/lib/desktopHostStatus.ts:126-155]().
- **SSH Integration**: Exposes SSH-managed remote instances with connection progress phases and status labels [packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:144-175]().
- **Runtime Endpoint Switching**: Invokes `switchRuntimeEndpoint()` to re-target API requests, client tokens, and extra headers to the chosen instance [packages/ui/src/lib/runtime-switch.ts:162-223]().

### Diagram: Natural Language Space to Code Entity Space - Host Switching Architecture

```mermaid
classDiagram
  class DesktopHostSwitcher {
    +render()
    +selectHost(hostId)
    +refreshHostStatuses()
  }

  class desktopHosts {
    +desktopHostsGet()
    +desktopHostsSet()
    +desktopHostProbe()
  }

  class desktopHostStatus {
    +getDesktopHostStatusSnapshot()
    +setDesktopHostStatus(hostId, status)
    +subscribeDesktopHostStatuses(listener)
  }

  class runtimeSwitch {
    +switchRuntimeEndpoint(options)
    +getRuntimeApiBaseUrl()
    +getRuntimeKey()
  }

  class ElectronSshManager {
    +desktopSshConnect(instanceId)
    +desktopSshDisconnect(instanceId)
    +desktopSshInstancesGet()
  }

  DesktopHostSwitcher --> desktopHosts : "reads/writes hosts via desktopHostsGet/Set"
  DesktopHostSwitcher --> desktopHostStatus : "observes status via getDesktopHostStatusSnapshot"
  DesktopHostSwitcher --> runtimeSwitch : "switches active target via switchRuntimeEndpoint"
  DesktopHostSwitcher --> ElectronSshManager : "triggers desktopSshConnect/Disconnect"

  click DesktopHostSwitcher "packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:1-51" "DesktopHostSwitcher component"
  click desktopHosts "packages/ui/src/lib/desktopHosts.ts:20-80" "desktopHosts module"
  click desktopHostStatus "packages/ui/src/lib/desktopHostStatus.ts:70-91" "desktopHostStatus store"
  click runtimeSwitch "packages/ui/src/lib/runtime-switch.ts:162-224" "runtime-switch module"
  click ElectronSshManager "packages/electron/ssh-manager.mjs:1-53" "SSH Manager"
```

Sources:  
[packages/ui/src/components/desktop/DesktopHostSwitcher.tsx:1-175]()  
[packages/ui/src/lib/desktopHosts.ts:20-80]()  
[packages/ui/src/lib/desktopHostStatus.ts:70-91]()  
[packages/ui/src/lib/runtime-switch.ts:162-223]()  
[packages/electron/ssh-manager.mjs:1-53]()  

---

## 3. Desktop Hosts Data Structures and Functions (`desktopHosts` / `desktopHostStatus` / `desktopRelayRestore`)

### Desktop Host Model

Hosts are structured via the `DesktopHost` type [packages/ui/src/lib/desktopHosts.ts:42-57]():

| Property         | Description                                                    |
|------------------|----------------------------------------------------------------|
| `id`             | Unique persistent identifier                                  |
| `label`          | User-facing friendly device name                              |
| `url`            | Legacy/UI URL or relay pseudo-URL (`relay://<serverId>`)      |
| `apiUrl`         | Direct HTTP(S) API endpoint URL                               |
| `clientToken`    | Bearer token for packaged-client API access                   |
| `requestHeaders` | Additional runtime request headers                            |
| `relay`          | Private relay connection descriptor (`DesktopHostRelay`)      |

Key utility functions in [packages/ui/src/lib/desktopHosts.ts]() include:
- `desktopHostsGet()` and `desktopHostsSet()` for persisting host configurations.
- `desktopHostProbe()` and `probeRelayDesktopHost()` for target health verification.
- `importDesktopHostPairing()` for redeeming QR/link-based pairing payloads [packages/ui/src/lib/desktopHosts.ts:99-168]().

### Host Status Store (`desktopHostStatus`)

Maintained reactively in `packages/ui/src/lib/desktopHostStatus.ts`:
- Holds an in-memory map of host IDs to `DesktopHostStatus` records (`status`, `latencyMs`, `via`) [packages/ui/src/lib/desktopHostStatus.ts:14-20]().
- Manages probe run sequences (`owningRunByHostId`) to prevent slow probes from overwriting fresher results [packages/ui/src/lib/desktopHostStatus.ts:46-54]().
- Publishes atomic snapshots via `getDesktopHostStatusSnapshot()` for `useSyncExternalStore` consumption [packages/ui/src/lib/desktopHostStatus.ts:57-75]().

Sources:  
[packages/ui/src/lib/desktopHosts.ts:42-168]()  
[packages/ui/src/lib/desktopHostStatus.ts:14-75]()  

---

## 4. RemoteInstancesPage Component and SSH Remote Instance Management

### RemoteInstancesPage UI

Located at [packages/ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx:1-81](), this page provides:
- Management of remote SSH instances and configuration parameters (ports, keys, keepalive).
- Real-time SSH connection phases (`config_resolved`, `auth_check`, `master_connecting`, `remote_probe`, `installing`, `server_starting`, `ready`, `error`) [packages/ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx:116-145]().
- Direct viewing of SSH diagnostic log streams (`desktopSshLogs`) [packages/ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx:51-56]().

### SSH Manager (`ssh-manager.mjs`)

Operating within the Electron main process [packages/electron/ssh-manager.mjs:1-53]():
- Executes and monitors `ssh` subprocesses with ControlMaster multiplexing and automatic credential helpers.
- Handles remote OpenChamber CLI detection (`REMOTE_OPENCODE_CANDIDATES`) and automated server bootstrapping over SSH [packages/electron/ssh-manager.mjs:25-38]().
- Emits IPC status notifications (`openchamber:ssh-instance-status`) consumed by renderer state hooks [packages/electron/ssh-manager.mjs:47]().

Sources:  
[packages/ui/src/components/sections/remote-instances/RemoteInstancesPage.tsx:1-81]()  
[packages/electron/ssh-manager.mjs:1-53]()  

---

## 5. Runtime Configuration and Endpoint Switching

The runtime subsystem manages dynamic environment switching without full page reloads:
- `runtime-switch.ts` tracks active state (`activeApiBaseUrl`, `activeRuntimeKey`) and dispatches `openchamber:runtime-endpoint-changed` events [packages/ui/src/lib/runtime-switch.ts:9-16]().
- `getRuntimeKey()` computes a deterministic cache key for stores based on the active endpoint or local origin [packages/ui/src/lib/runtime-switch.ts:120-141]().
- `switchRuntimeEndpoint()` reconfigures authorization headers, client tokens, and instructs the `opencodeClient` singleton to reconnect [packages/ui/src/lib/runtime-switch.ts:162-223]().

### Diagram: Natural Language Space to Code Entity Space - Runtime Endpoint Switching Flow

```mermaid
flowchart TD
  UserAction[UserSelectsHost] --> SwitchFn[switchRuntimeEndpoint]
  SwitchFn --> UpdateAuth[setRuntimeBearerToken / setRuntimeExtraHeaders]
  SwitchFn --> ReconnectClient[opencodeClient.reconnectToRuntimeBaseUrl]
  SwitchFn --> DispatchEvent[window.dispatchEvent openchamber:runtime-endpoint-changed]
  DispatchEvent --> StoreSync[Zustand Stores Reset / Resubscribe]

  click SwitchFn "packages/ui/src/lib/runtime-switch.ts:162-224" "switchRuntimeEndpoint implementation"
  click ReconnectClient "@openchamber/ui/lib/opencode/client.ts" "OpenCode client reconnect"
```

Sources:  
[packages/ui/src/lib/runtime-switch.ts:9-223]()  

---

## 6. SessionAuthGate Integration

The `SessionAuthGate` component guards unauthenticated views and embeds host switching options [packages/ui/src/components/auth/SessionAuthGate.tsx:1-31]():
- Verifies session tokens against `GET /auth/session` with transient retry logic [packages/ui/src/components/auth/SessionAuthGate.tsx:32-43]().
- Supports password authentication, trust-device persistence, and WebAuthn passkey ceremonies [packages/ui/src/components/auth/SessionAuthGate.tsx:23-30]().
- Integrates `DesktopHostSwitcherInline` to allow users to switch active backend targets directly from the login/unlock screen [packages/ui/src/components/auth/SessionAuthGate.tsx:11]().

Sources:  
[packages/ui/src/components/auth/SessionAuthGate.tsx:1-43]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [changelog/index.json](changelog/index.json)
- [changelog/unreleased.md](changelog/unreleased.md)
- [package.json](package.json)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/stores/useMultiRunStore.test.ts](packages/ui/src/stores/useMultiRunStore.test.ts)
- [packages/ui/src/stores/useMultiRunStore.ts](packages/ui/src/stores/useMultiRunStore.ts)
- [packages/ui/src/types/multirun.ts](packages/ui/src/types/multirun.ts)
- [packages/vscode/CHANGELOG.md](packages/vscode/CHANGELOG.md)
- [packages/vscode/package.json](packages/vscode/package.json)
- [packages/web/package.json](packages/web/package.json)

</details>



This page serves as the parent overview for the advanced subsystems of the OpenChamber UI package: **Multi-Run** parallel model execution, the **Keyboard Shortcut** registry and dispatcher, **Mobile UI** adaptations, **Voice, TTS, and Dictation**, the **Skills Catalog**, **Scheduled Tasks** automation, the **Agent Manager** view, guest extensions via the **OpenChamber SDK**, references and source board tracking, and integration with third-party platforms like **GitHub** and **Linear**.

These features represent key ways OpenChamber extends beyond basic chat and coding assistance, enabling parallel AI workflows, efficient UI interactions, rich mobile experiences, voice control, extensible agent behaviors, automated routines, and seamless integration with popular development tools.

For the underlying Zustand stores that manage state for these features, see [State Management](#4). For worktree mechanics utilized by Multi-Run and session orchestration, see [Git Worktree Integration](#3.3.1).

---

## 8.1 Multi-Run

Multi-Run is a capability for executing the same user prompt concurrently against multiple AI models, typically up to five at once. This allows users to perform side-by-side comparisons, benchmark models, and experiment with different model behaviors in isolation.

Each Multi-Run dispatch spawns separate git worktrees and corresponding OpenCode sessions, all grouped under a user-defined label or agent group. This isolation protects each run’s environment, ensuring runs cannot interfere with one another and simplifying state and context management. Orchestration is driven by `useMultiRunStore` [packages/ui/src/stores/useMultiRunStore.ts:149-177]().

### Multi-Run Natural Language to Code Entity Space

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_MR["Parallel Model Execution (Multi-Run)"]
        NL_WM["Worktree Isolation"]
        NL_MS["Multi-Model Selection"]
        NL_AG["Agent Group Management"]
    end
    subgraph "Code Entity Space (packages/ui)"
        MRL["MultiRunLauncher.tsx"]
        MRS["useMultiRunStore.ts"]
        MMS["ModelMultiSelect.tsx"]
        AMES["AgentManagerEmptyState.tsx"]
        AGS["useAgentGroupsStore.ts"]
    end
    NL_MR --- MRL
    NL_MR --- AMES
    NL_WM --- MRS
    NL_MS --- MMS
    NL_AG --- AGS
```

Sources:  
[packages/ui/src/components/multirun/MultiRunLauncher.tsx:1-150](),  
[packages/ui/src/stores/useMultiRunStore.ts:149-177](),  
[packages/ui/src/types/multirun.ts:1-30]()

For details, see [Multi-Run](#8.1).

---

## 8.2 Keyboard Shortcuts

OpenChamber’s keyboard shortcut subsystem structures and manages keyboard interactions via a registry of named shortcut actions and platform-adaptive shortcut combos.

- Typings like `ShortcutAction` and `ShortcutCombo` define the schema of shortcuts, supporting flexible modifier keys (e.g., `mod` maps to `Cmd` on macOS and `Ctrl` on Windows/Linux).  
- At runtime, the `useKeyboardShortcuts` hook attaches global event listeners that capture keypresses and dispatch corresponding actions only when appropriate, allowing extensible and conflict-checked shortcut execution [packages/ui/src/hooks/useKeyboardShortcuts.ts:100-138]().  
- User-facing UI components like `HelpDialog` and `CommandPalette` provide discovery, documentation, and execution interface for shortcuts [packages/ui/src/components/ui/HelpDialog.tsx:46-214]().

Sources:  
[packages/ui/src/hooks/useKeyboardShortcuts.ts:100-138](),  
[packages/ui/src/components/ui/HelpDialog.tsx:46-214]()

For details, see [Keyboard Shortcuts](#8.2).

---

## 8.3 Mobile UI

OpenChamber adapts its desktop UI paradigm to mobile platforms, supporting iOS and Android via Capacitor, and providing a touch-friendly interface optimized for smaller screens.

Core mobile-specific components include `MobileSessionStatusBar` for session grouping, `MobileAgentButton`, `MobileModelButton`, `UnifiedControlsDrawer`, and `MobileOverlayPanel`. Mobile-specific layout adaptations refine base components like `ChatInput` and the top-level `MainLayout` to ensure responsiveness and usability on touch devices.

### Mobile UI Natural Language to Code Entity Space

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_AS["Agent Selection"]
        NL_SS["Session Switcher"]
        NL_MOD["Model Selection"]
        NL_CTR["Unified Controls Drawer"]
    end
    subgraph "Code Entity Space (packages/ui)"
        MAB["MobileAgentButton.tsx"]
        MSSB["MobileSessionStatusBar.tsx"]
        MMB["MobileModelButton.tsx"]
        UCD["UnifiedControlsDrawer.tsx"]
        MOP["MobileOverlayPanel.tsx"]
    end
    NL_AS --- MAB
    NL_SS --- MSSB
    NL_MOD --- MMB
    NL_MOD --- MOP
    NL_CTR --- UCD
```

Sources:  
[packages/ui/src/components/sections/agents/ModelSelector.tsx:138-160](),  
[packages/ui/src/hooks/useKeyboardShortcuts.ts:60-68]()

For details, see [Mobile UI](#8.3).

---

## 8.4 Voice, TTS, and Dictation

Voice integration enhances OpenChamber with natural voice input and output, supporting hands-free interaction and accessibility.

- The Dictation subsystem streams speech-to-text recognition over a WebSocket STT protocol, supporting local models or OpenAI-compatible fallback servers.  
- Text-to-speech (TTS) functionality is provided both via browser-native APIs and server-side services through hooks like `useServerTTS` and `useMessageTTS`.  
- The `VoiceSettings` UI lets users configure voice features, preferred voices, and underlying endpoints.

Sources:  
[packages/ui/src/components/ui/HelpDialog.tsx:72-76]()

For details, see [Voice, TTS, and Dictation](#8.4).

---

## 8.5 Skills Catalog

The Skills Catalog is a centralized system for managing a curated collection of AI agent skills—specialized behaviors or commands that extend OpenChamber’s capabilities.

Features include searching and browsing curated remote sources (such as `ClawHub`), client stores `useSkillsStore` and `useSkillsCatalogStore`, and server-side logic for secure skill installation and conflict resolution.

Sources:  
[CHANGELOG.md:1-26]()

For details, see [Skills Catalog](#8.5).

---

## 8.6 Scheduled Tasks

Scheduled Tasks automate recurring or background jobs such as repository maintenance, session upkeep, or report generation.

System capabilities include editors and listing dialogs for task creation, support for daily, weekly, once, or cron-based schedules, execution lifecycle tracking, and project-config storage interpreting `.agents/loops` markdown loop files.

Sources:  
[changelog/index.json:1-20]()

For details, see [Scheduled Tasks](#8.6).

---

## 8.7 GitHub and Linear Integrations

OpenChamber supports third-party integrations with GitHub and Linear to interconnect AI workflows with development and issue tracking platforms.

- The GitHub integration manages OAuth authentication, rate limits, and PR status tracking via Octokit and `useGitHubPrStatusStore`.  
- The Linear integration operates via OAuth (`useLinearAuthStore`), provides `LinearIssuesView`, and supports converting issues into active chat sessions.

Sources:  
[packages/web/package.json:30-33]()

For details, see [GitHub and Linear Integrations](#8.7).

---

## 8.8 Guest Extensions and the OpenChamber SDK

OpenChamber supports user-extendable AI agent features through guest extensions implemented via the OpenChamber SDK (`@openchamber/sdk`).

The SDK defines the guest contract including manifest parsing using Zod schemas, iframe host communication via `connectHost`, and runtime protocol envelopes. On the host side, components like `PluginPane` and `GuestHosts` embed guests within UI surfaces, with built-in extensions built via `scripts/build-builtin-extensions.mjs` [package.json:31]().

Sources:  
[packages/sdk/package.json:1-55](),  
[package.json:31]()

For details, see [Guest Extensions and the OpenChamber SDK](#8.8).

---

## 8.9 References, Source Board, and Trackers

The reference system (`ReferenceBrowser`, `ReferencePreview`, `referenceSources`, `referenceCache`) provides robust document and snippet referencing across sessions. It works alongside the Source Board view, `TrackerItemView`, and server-side tracked-items services to keep track of external sources and state items.

Sources:  
[packages/ui/package.json:44-50]()

For details, see [References, Source Board, and Trackers](#8.9).

---

# Advanced Features — Overview Diagram

```mermaid
flowchart TD
    subgraph "Advanced Features (Natural Language)"
        MR["Multi-Run Parallel Model Execution"]
        KS["Keyboard Shortcuts System"]
        MUI["Mobile UI Adaptations"]
        VTD["Voice, TTS, and Dictation"]
        SC["Skills Catalog"]
        ST["Scheduled Tasks Automation"]
        GIL["GitHub and Linear Integrations"]
        AMV["Agent Manager View & Agent Groups"]
        GEX["Guest Extensions and SDK"]
        REF["References and Source Board"]
    end

    subgraph "Code Entity Space (packages/ui & stores)"
        MRL["MultiRunLauncher.tsx"]
        MRS["useMultiRunStore.ts"]
        AGS["useAgentGroupsStore.ts"]
        KSH["useKeyboardShortcuts.ts"]
        HDG["HelpDialog.tsx / CommandPalette.tsx"]
        MUIX["MobileAgentButton.tsx etc."]
        VTX["Voice/TTS modules"]
        SKC["SkillsCatalogPage & stores"]
        STS["ScheduledTasks runtime & UI"]
        GIT["GitHub & Linear stores/UI"]
        SDK["@openchamber/sdk package & host components"]
        REFB["ReferenceBrowser.tsx & Trackers"]
    end

    MR --- MRL
    MR --- MRS
    MR --- AGS
    AMV --- AGS

    KS --- KSH
    KS --- HDG

    MUI --- MUIX
    VTD --- VTX
    SC --- SKC
    ST --- STS
    GIL --- GIT
    GEX --- SDK
    REF --- REFB
```

Sources: Composite from codebase package layout.

---

For detailed, in-depth technical documentation on each topic, please navigate to the linked child pages:  
- [Multi-Run](#8.1)  
- [Keyboard Shortcuts](#8.2)  
- [Mobile UI](#8.3)  
- [Voice, TTS, and Dictation](#8.4)  
- [Skills Catalog](#8.5)  
- [Scheduled Tasks](#8.6)  
- [GitHub and Linear Integrations](#8.7)  
- [Guest Extensions and the OpenChamber SDK](#8.8)  
- [References, Source Board, and Trackers](#8.9)

# End of Advanced Features

---

# Page: Multi-Run

# Multi-Run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/model-picker/ModelPickerList.screenReader.test.tsx](packages/ui/src/components/model-picker/ModelPickerList.screenReader.test.tsx)
- [packages/ui/src/components/model-picker/ModelPickerList.tooltip.test.tsx](packages/ui/src/components/model-picker/ModelPickerList.tooltip.test.tsx)
- [packages/ui/src/components/model-picker/ModelPickerList.tsx](packages/ui/src/components/model-picker/ModelPickerList.tsx)
- [packages/ui/src/components/multirun/ModelMultiSelect.tsx](packages/ui/src/components/multirun/ModelMultiSelect.tsx)
- [packages/ui/src/components/providers/ThemeProvider.test.tsx](packages/ui/src/components/providers/ThemeProvider.test.tsx)
- [packages/ui/src/components/providers/ThemeProvider.tsx](packages/ui/src/components/providers/ThemeProvider.tsx)
- [packages/ui/src/components/sections/agents/ModelSelector.tsx](packages/ui/src/components/sections/agents/ModelSelector.tsx)
- [packages/ui/src/components/ui/ScrollShadow.tsx](packages/ui/src/components/ui/ScrollShadow.tsx)
- [packages/ui/src/components/ui/ScrollableOverlay.tsx](packages/ui/src/components/ui/ScrollableOverlay.tsx)
- [packages/ui/src/hooks/useModelLists.ts](packages/ui/src/hooks/useModelLists.ts)
- [packages/ui/src/lib/modelDisplay.ts](packages/ui/src/lib/modelDisplay.ts)
- [packages/ui/src/lib/opencode/model.test.ts](packages/ui/src/lib/opencode/model.test.ts)
- [packages/ui/src/stores/useMultiRunStore.test.ts](packages/ui/src/stores/useMultiRunStore.test.ts)
- [packages/ui/src/stores/useMultiRunStore.ts](packages/ui/src/stores/useMultiRunStore.ts)
- [packages/ui/src/types/multirun.ts](packages/ui/src/types/multirun.ts)

</details>



Multi-Run executes the same prompt against multiple AI models simultaneously, with each model running in its own isolated git worktree and OpenCode session. This document covers the `MultiRunLauncher` UI, `useMultiRunStore` orchestration, `CreateMultiRunParams`, per-model worktree and session creation, `ModelMultiSelect` and `ModelPickerList`, `BranchSelector`, `MultiRunWindow`, run fusion, model limits (`MAX_MODELS`), and the Agent Manager view with agent groups.

For background on git worktree management, see [Git Worktree Integration](#3.3.1). For general session state, see [Session and Message State](#4.1).

---

## 1. Overview and Architecture

The Multi-Run subsystem enables parallel execution of prompts across multiple models by isolated runs. Each run corresponds to a separate git worktree and OpenCode session. This isolation ensures clean state and concurrency, ideal for comparison or ensemble approaches.

Key components and flow:

- **MultiRunLauncher UI**: Collects multi-run input including group name, multiple run groups (each with prompt and selected models), optional agent selection, setup commands, file attachments, and project/branch scope.
- **useMultiRunStore**: Zustand store controlling multi-run lifecycle, with `createMultiRun` orchestrating validation, project resolution, git check, worktree and session creation per model, setup commands saving, and initial run message dispatch [packages/ui/src/stores/useMultiRunStore.ts:142-145]().
- **ModelMultiSelect & ModelPickerList**: Model selection UIs allowing multiple models selection, with searchable providers and metadata tooltips.
- **BranchSelector**: Branch dropdown selector influencing the base branch for git worktrees.
- **MultiRunWindow**: Displays results of runs side-by-side, supports run fusion.
- **Agent Manager view**: Organizes multi-run groups into agent groups, lists sessions per group, supports bulk deletion and management.

Sources: [packages/ui/src/stores/useMultiRunStore.ts:1-170]()

---

## 2. Data Types and `CreateMultiRunParams`

Important multi-run related types from `packages/ui/src/types/multirun.ts` define the input and output data shapes.

| Type | Description |
| --- | --- |
| `MultiRunModelSelection` | A selected model including `providerID`, `modelID`, optional `displayName`, and optional `variant` [packages/ui/src/types/multirun.ts:1-6](). |
| `MultiRunFileAttachment` | Attached file data with `mime`, `filename`, and public `url` [packages/ui/src/types/multirun.ts:8-12](). |
| `MultiRunGroup` | One run group with a `prompt` and list of model selections [packages/ui/src/types/multirun.ts:14-19](). |
| `MultiRunAutoFusion` | Defines a model and agent for automatic fusion of multi-run results [packages/ui/src/types/multirun.ts:21-26](). |
| `CreateMultiRunParams` | Parameters passed to `createMultiRun` in the store. Includes: `name` (group name), `groups` (array of run groups), optional `agent` string, optional `worktreeBaseBranch`, boolean `isolateRuns` indicating worktree isolation preference, optional file attachments array, and optional `setupCommands` to run in the environment [packages/ui/src/types/multirun.ts:28-42](). |
| `CreateMultiRunResult` | Returned structure including `groupSlug`, internal `groupKey`, array of new `sessionIds`, the `firstSessionId` or null, and `failedCount` for unsuccessful run creations [packages/ui/src/types/multirun.ts:44-50](). |

Sources: [packages/ui/src/types/multirun.ts:1-50]()

---

## 3. UI Components: Launcher, Model and Branch Selection, and Multi-Run Window

### 3.1. `MultiRunLauncher`

The core form for configuring and launching multi-runs.

- Collects group names, multiple run groups with individual prompts and models, agent settings, and setup commands.
- On submission, validates inputs and dispatches to `useMultiRunStore.createMultiRun` [packages/ui/src/stores/useMultiRunStore.ts:142-145]().

Sources: [packages/ui/src/stores/useMultiRunStore.ts:155-172]()

---

### 3.2. `ModelMultiSelect` and `ModelPickerList`

- **ModelMultiSelect** renders selected model chips with remove buttons, supporting multiple selections (including duplicates) identified by unique `instanceId`s [packages/ui/src/components/multirun/ModelMultiSelect.tsx:18-30]().
  - `generateInstanceId` creates unique IDs for each selection [packages/ui/src/components/multirun/ModelMultiSelect.tsx:28-30]().
  - `ModelChip` displays the model name and an instance index if the same model is selected multiple times [packages/ui/src/components/multirun/ModelMultiSelect.tsx:36-60]().
- **ModelPickerList** manages provider groupings, fuzzy search filtering, and hover tooltips (`ModelPickerRowTooltip`) showing provider attribution, capabilities (tool calling, reasoning), input/output modalities, and cost metrics [packages/ui/src/components/model-picker/ModelPickerList.tsx:1-162]().

Sources: [packages/ui/src/components/multirun/ModelMultiSelect.tsx:1-163](), [packages/ui/src/components/model-picker/ModelPickerList.tsx:1-162]()

---

### 3.3. `BranchSelector`

- Presents a dropdown with git branches and commit refs available in the current directory.
- Passes the selected branch to the multi-run create call under `worktreeBaseBranch`.

Sources: [packages/ui/src/types/multirun.ts:35-35]()

---

### 3.4. `MultiRunWindow`

- Displays multi-run execution results side-by-side.
- Supports run fusion via `autoFusion` configurations [packages/ui/src/types/multirun.ts:21-26]().

Sources: [packages/ui/src/types/multirun.ts:21-42]()

---

## 4. `useMultiRunStore` Orchestration Flow

The central orchestration of multi-run lifecycle is handled by the Zustand store `useMultiRunStore` [packages/ui/src/stores/useMultiRunStore.ts:149-155]().

It exposes `createMultiRun(params: CreateMultiRunParams)` [packages/ui/src/stores/useMultiRunStore.ts:142-145](), which performs:
1. Input validation (group name, prompts, and models) [packages/ui/src/stores/useMultiRunStore.ts:161-172]().
2. Active project directory resolution via `useProjectsStore` and `useDirectoryStore` [packages/ui/src/stores/useMultiRunStore.ts:119-134]().
3. Git repository verification via `checkIsGitRepository` [packages/ui/src/stores/useMultiRunStore.ts:15-15]().
4. Slug generation using `toGitSafeSlug`, `toModelSlug`, and `generateWorktreeNameSeed` [packages/ui/src/stores/useMultiRunStore.ts:28-44]().
5. Per-model worktree creation via `createWorktreeWithDefaults` [packages/ui/src/stores/useMultiRunStore.ts:10-10]() and OpenCode session creation via `opencodeClient.createSession` [packages/ui/src/stores/useMultiRunStore.ts:6-6]().
6. Session registration in global and directory-scoped stores via `registerMultiRunSession` [packages/ui/src/stores/useMultiRunStore.ts:48-82]().
7. Prompt dispatch via `dispatchRunPrompt` [packages/ui/src/stores/useMultiRunStore.ts:88-117]().

### `createMultiRun` Orchestration Diagram

```mermaid
flowchart TD
  A["useMultiRunStore.createMultiRun(params)"] --> B["Validate group name, prompts, models"]
  B --> C["resolveActiveProject()\n(useProjectsStore, useDirectoryStore)"]
  C --> D["checkIsGitRepository(directory)"]
  D --> E["toGitSafeSlug(groupName)"]
  E --> F["getRootBranch(directory)"]
  F --> G["resolveRootTrackingRemote(directory)"]
  G --> H{"For each group"}
  H --> I{"For each model in group.models"}
  I --> J["toModelSlug(providerID, modelID)"]
  J --> K["generateWorktreeNameSeed(groupSlug, modelSlug)"]
  K --> L["createWorktreeWithDefaults(project, args, options)\n(lib/worktrees/worktreeCreate)"]
  L --> M["opencodeClient.createSession(params, directory)\n(lib/opencode/client)"]
  M --> N["registerMultiRunSession(session, directory)\n(stores/useMultiRunStore)"]
  N --> I
  I --> H
  H --> O["saveWorktreeSetupCommands(project, commands)\n(lib/openchamberConfig)"]
  O --> P["dispatchRunPrompt(input)\n(stores/useMultiRunStore)"]
  P --> Q["Return CreateMultiRunResult"]
```

Sources: [packages/ui/src/stores/useMultiRunStore.ts:1-172]()

---

## 5. Naming Conventions and Slug Derivation

Slugs ensure run worktrees and sessions avoid name collisions:
- **Group Slug**: Sanitized slug from group name using `toGitSafeSlug` [packages/ui/src/stores/useMultiRunStore.ts:28-34]().
- **Model Slug**: Lowercase combination of provider and model IDs using `toModelSlug` [packages/ui/src/stores/useMultiRunStore.ts:36-40]().
- **Worktree Name Seed**: Combined string generated by `generateWorktreeNameSeed` [packages/ui/src/stores/useMultiRunStore.ts:42-44]().

### Slug Derivation Architecture

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    GN["User Group Name\n('Experiment Alpha')"]
    PID["Provider ID\n('openai')"]
    MID["Model ID\n('gpt-4')"]
  end

  subgraph "Code Entity Space"
    GS["toGitSafeSlug()\n(packages/ui/src/stores/useMultiRunStore.ts)"]
    MS["toModelSlug()\n(packages/ui/src/stores/useMultiRunStore.ts)"]
    WN["generateWorktreeNameSeed()\n(packages/ui/src/stores/useMultiRunStore.ts)"]
    WT["createWorktreeWithDefaults()\n(lib/worktrees/worktreeCreate.ts)"]
  end

  GN --> GS --> WN
  PID --> MS --> WN
  MID --> MS
  WN --> WT
```

Sources: [packages/ui/src/stores/useMultiRunStore.ts:28-44]()

---

## 6. Agent Manager View and Agent Groups

The Agent Manager view organizes multi-run sessions into logical groups, supporting bulk monitoring, management, and deletion through associated stores.

Sources: [packages/ui/src/stores/useMultiRunStore.ts:48-82]()

---

## 7. Constraints and Behavior Invariants

| Constraint / Invariant | Enforced Location | Notes |
|-----------------------|------------------|-------|
| Prompt required per run group | `useMultiRunStore.createMultiRun` [packages/ui/src/stores/useMultiRunStore.ts:161-172]() | Empty prompts trigger validation errors. |
| Minimum one model per group | `useMultiRunStore.createMultiRun` [packages/ui/src/stores/useMultiRunStore.ts:170-172]() | Rejects launch requests without models. |
| Session directory fallback | `registerMultiRunSession` [packages/ui/src/stores/useMultiRunStore.ts:48-55]() | Normalizes session directory if missing. |

Sources: [packages/ui/src/stores/useMultiRunStore.ts:48-172]()

---

# Page: Keyboard Shortcuts

# Keyboard Shortcuts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/ui/CommandPalette.tsx](packages/ui/src/components/ui/CommandPalette.tsx)
- [packages/ui/src/components/ui/HelpDialog.tsx](packages/ui/src/components/ui/HelpDialog.tsx)
- [packages/ui/src/components/views/SettingsView.tsx](packages/ui/src/components/views/SettingsView.tsx)
- [packages/ui/src/hooks/keyboard-shortcut-dom.test.ts](packages/ui/src/hooks/keyboard-shortcut-dom.test.ts)
- [packages/ui/src/hooks/keyboard-shortcut-dom.ts](packages/ui/src/hooks/keyboard-shortcut-dom.ts)
- [packages/ui/src/hooks/useKeyboardShortcuts.ts](packages/ui/src/hooks/useKeyboardShortcuts.ts)
- [packages/ui/src/hooks/useMiniChatKeyboardShortcuts.ts](packages/ui/src/hooks/useMiniChatKeyboardShortcuts.ts)
- [packages/ui/src/lib/shortcuts/DOCUMENTATION.md](packages/ui/src/lib/shortcuts/DOCUMENTATION.md)
- [packages/ui/src/lib/shortcuts/config.ts](packages/ui/src/lib/shortcuts/config.ts)
- [packages/ui/src/lib/shortcuts/schema.test.ts](packages/ui/src/lib/shortcuts/schema.test.ts)
- [packages/ui/src/lib/shortcuts/schema.ts](packages/ui/src/lib/shortcuts/schema.ts)

</details>



This page provides a technical overview of the keyboard shortcut subsystem in OpenChamber, implemented primarily within the `packages/ui` package under `src/lib/shortcuts/` and `src/hooks/`. It covers the core data models (`ShortcutAction`, `ShortcutCombo`, `UNASSIGNED_SHORTCUT`), the declarative schema and registry architecture, the `ShortcutDispatcher` mechanics, DOM focus guards, React integration hooks (`useKeyboardShortcuts`, `useKeybind`, `useMiniChatKeyboardShortcuts`), and UI consumers such as `HelpDialog`, `CommandPalette`, and settings views.

---

## Data Model and Binding Syntax

All shortcut-related type definitions, configuration structures, and parsing utilities reside under `packages/ui/src/lib/shortcuts/` [packages/ui/src/lib/shortcuts/DOCUMENTATION.md:19-27]().

| Type / Constant | Description |
|:----------------|:------------|
| `ShortcutCombo` | A string representing a shortcut chord or sequence of chords, e.g., `'mod+k p'` or `'mod+n'` [packages/ui/src/lib/shortcuts/config.ts:1](). |
| `UNASSIGNED_SHORTCUT` | Sentinel string `'__unassigned__'` indicating a shortcut is disabled or unassigned by user override [packages/ui/src/lib/shortcuts/config.ts:1](). |
| `ShortcutAction` | Type definition derived from `SHORTCUT_SCHEMA` entries representing individual commands [packages/ui/src/lib/shortcuts/schema.ts:14](). |
| `ShortcutActionId` | Union of all registered action identifier strings [packages/ui/src/lib/shortcuts/schema.ts:15](). |

### Binding Rules and Conventions
- **Platform-Neutral Modifiers**: The `"mod"` token evaluates to `Command` (`⌘`) on macOS and `Control` on other platforms. The `"alt"` token maps to `Option` (`⌥`) on macOS and `Alt` elsewhere [packages/ui/src/lib/shortcuts/DOCUMENTATION.md:30](). Aliases like `"cmd"`, `"command"`, `"meta"`, and `"option"` normalize automatically [packages/ui/src/lib/shortcuts/DOCUMENTATION.md:30]().
- **Chord Sequences**: Bindings support single chords or up to two space-separated chords (e.g., `"mod+k p"`), representing a leader chord followed by a completion chord [packages/ui/src/lib/shortcuts/DOCUMENTATION.md:30]().
- **Digit Prefixes**: Held `mod` plus digits (`mod+1` through `mod+0`) switch header session tabs, while held `mod+alt` plus digits switch context panel surfaces [packages/ui/src/lib/shortcuts/DOCUMENTATION.md:32]().

Sources:
[packages/ui/src/lib/shortcuts/config.ts:1-17](),
[packages/ui/src/lib/shortcuts/schema.ts:14-24](),
[packages/ui/src/lib/shortcuts/DOCUMENTATION.md:28-34]()

---

## Schema and Registry Architecture

The shortcut schema is a declarative source for all application commands, isolated from execution logic [packages/ui/src/lib/shortcuts/DOCUMENTATION.md:7-11]().

```mermaid
classDiagram
    class ShortcutConfig {
        +string id
        +ShortcutCombo defaultBinding
        +bool customizable
        +string? settingsLabelKey
        +bool? prefixStyle
    }
    class SHORTCUT_SCHEMA {
        +ShortcutConfig[] session
        +ShortcutConfig[] models
        +ShortcutConfig[] panels
        +ShortcutConfig[] navigation
        +ShortcutConfig[] application
        +ShortcutConfig[] desktop
    }
    class ShortcutRegistry {
        -Map handlers
        +register(actionId, handler)
        +unregister(actionId)
        +suspend()
    }
    class ShortcutDispatcher {
        +ShortcutRegistry registry
        +getBinding: function
        +dispatch(event): boolean
    }

    "config.ts" --> SHORTCUT_SCHEMA : "Declares grouped actions"
    SHORTCUT_SCHEMA --> ShortcutRegistry : "Populates registry state"
    ShortcutRegistry --> ShortcutDispatcher : "Invokes registered handler"
```
*Figure 1: Natural Language Space to Code Entity Space mapping for shortcut configuration, schema declaration, and dispatching.*

### Shortcut Groups and Categories
Actions are categorized into groups within `SHORTCUT_SCHEMA`:
- `session`: Session lifecycle and management (`new_chat`, `add_selection_to_chat`, `close_session_tab`) [packages/ui/src/lib/shortcuts/config.ts:27-167]().
- `models`: Model selection and variant cycling (`open_model_selector`, `cycle_agent`) [packages/ui/src/lib/shortcuts/config.ts:168-197]().
- `panels`: Surface and dock toggles (`toggle_terminal`, `toggle_sidebar`) [packages/ui/src/lib/shortcuts/config.ts:198-250]().
- `navigation`: Palette and overview navigation (`open_command_palette`, `open_timeline_dialog`) [packages/ui/src/lib/shortcuts/config.ts:251-300]().
- `application`: Global utilities (`cycle_theme`, `open_settings`) [packages/ui/src/lib/shortcuts/config.ts:301-340]().
- `desktop`: OS-level global shortcuts registered with the desktop shell (`mini_chat_global`, `quake_mode_global`) [packages/ui/src/lib/shortcuts/DOCUMENTATION.md:13]().

Sources:
[packages/ui/src/lib/shortcuts/config.ts:1-352](),
[packages/ui/src/lib/shortcuts/DOCUMENTATION.md:7-15]()

---

## Core Functions and Dispatcher Mechanics

Core utility functions and classes manage chord normalization, conflict checking, and event routing.

### Key Functions
- `normalizeCombo(combo: string): string`: Normalizes modifier order and tokens [packages/ui/src/lib/shortcuts/schema.ts:47]().
- `parseShortcut(combo: string): ParsedShortcut | undefined`: Parses a combo into structural modifiers and keys [packages/ui/src/lib/shortcuts/schema.ts:67]().
- `formatShortcutForDisplay(combo: string, unassignedLabel?: string): string`: Formats chords using platform-specific symbols (`⌘`, `⌥`, `⌃`, `⇧` on macOS) [packages/ui/src/lib/shortcuts/DOCUMENTATION.md:30]().
- `getEffectiveShortcutCombo(actionId: string, overrides?: Record<string, ShortcutCombo>): ShortcutCombo`: Resolves user overrides from the UI store against schema defaults [packages/ui/src/lib/shortcuts/schema.ts:36-53]().
- `getEffectiveShortcutPrefix(actionId: string, overrides?: Record<string, ShortcutCombo>): ShortcutCombo`: Resolves effective chord prefixes for prefix-style actions [packages/ui/src/lib/shortcuts/schema.ts:55-72]().
- `getShortcutBindingConflicts(actionId: ShortcutActionId, combo: ShortcutCombo, overrides?: Record<string, ShortcutCombo>): ShortcutBindingConflict[]`: Computes exact or prefix conflicts across the schema [packages/ui/src/lib/shortcuts/schema.ts:74-92]().

### `ShortcutDispatcher` Mechanics
The `ShortcutDispatcher` class maps incoming `KeyboardEvent` instances to registered handlers via `shortcutRegistry`. It manages active leader prefixes (e.g., `mod+k`) with a timeout window, handles fallthrough when handlers return `false`, and clears state on window blur [packages/ui/src/lib/shortcuts/DOCUMENTATION.md:23-26]().

Sources:
[packages/ui/src/lib/shortcuts/schema.ts:1-92](),
[packages/ui/src/lib/shortcuts/DOCUMENTATION.md:20-27]()

---

## DOM Guards and Event Filtering

Keyboard event handling integrates with DOM focus checks to prevent shortcut interference during text entry or modal interaction. Implemented in `packages/ui/src/hooks/keyboard-shortcut-dom.ts`:

- `hasOpenDropdown(root: ParentNode): boolean`: Detects visible dropdown or select menus [packages/ui/src/hooks/keyboard-shortcut-dom.ts:8-10]().
- `hasActiveBtwComposer(root: ParentNode): boolean`: Checks if an inline side-question composer (`[data-btw-composer="true"]`) is active [packages/ui/src/hooks/keyboard-shortcut-dom.ts:12-14]().
- `isEditableEventTarget(target: EventTarget | null): boolean`: Identifies `INPUT`, `TEXTAREA`, `SELECT`, or `contenteditable` elements [packages/ui/src/hooks/keyboard-shortcut-dom.ts:25-30]().
- `canUseDigitShortcut(event: KeyboardEvent): boolean`: Ensures digit shortcuts operate in editable targets only when `Cmd`/`Ctrl` is held and IME composition is inactive [packages/ui/src/hooks/keyboard-shortcut-dom.ts:32-37]().

Sources:
[packages/ui/src/hooks/keyboard-shortcut-dom.ts:1-37](),
[packages/ui/src/hooks/keyboard-shortcut-dom.test.ts:1-113]()

---

## React Integration Hooks

OpenChamber provides React hooks to bridge component lifecycles with the shortcut dispatcher.

```mermaid
graph TD
    Component["React Component"] --> useKeybind["useKeybind(actionId, handler)"]
    useKeybind --> Registry["shortcutRegistry.register(actionId, handler)"]
    Window["window.addEventListener('keydown')"] --> Dispatcher["ShortcutDispatcher.dispatch(event)"]
    Dispatcher --> Registry
    Registry --> Handler["Registered Handler Function"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for component-level keyboard registration and dispatch.*

### `useKeyboardShortcuts`
Installed globally at the application root [packages/ui/src/hooks/useKeyboardShortcuts.ts:70](). Instantiates the primary `ShortcutDispatcher` backed by `shortcutRegistry` [packages/ui/src/hooks/useKeyboardShortcuts.ts:92-100](). Registers core actions (`open_command_palette`, `open_timeline_dialog`, `toggle_source_board`, etc.) and manages selection toolbar actions and focus redirectors [packages/ui/src/hooks/useKeyboardShortcuts.ts:143-150]().

### `useKeybind` and `useKeybinds`
Component-scoped hooks that register handlers against `shortcutRegistry` upon mounting and clean them up on unmounting, avoiding redundant re-registrations [packages/ui/src/lib/shortcuts/DOCUMENTATION.md:25]().

### `useMiniChatKeyboardShortcuts`
Scoped specifically to Mini Chat window instances, registering model cycling (`cycle_favorite_model_forward`, `cycle_favorite_model_backward`), model selectors, and dictation toggles [packages/ui/src/hooks/useMiniChatKeyboardShortcuts.ts:12-139]().

Sources:
[packages/ui/src/hooks/useKeyboardShortcuts.ts:70-153](),
[packages/ui/src/hooks/useMiniChatKeyboardShortcuts.ts:1-139](),
[packages/ui/src/lib/shortcuts/DOCUMENTATION.md:23-26]()

---

## UI Components Consuming Keyboard Shortcuts

- **`HelpDialog`**: Renders a categorized catalog of keyboard shortcuts (`HelpDialog.tsx`), querying `getEffectiveShortcutCombo` and `formatShortcutForDisplay` to display current user overrides [packages/ui/src/components/ui/HelpDialog.tsx:1-226]().
- **`CommandPalette`**: Provides fuzzy search across commands, files, sessions, and settings, rendering effective shortcut badges alongside command titles [packages/ui/src/components/ui/CommandPalette.tsx:1-152]().
- **`SettingsView`**: Houses the dedicated Shortcuts settings page where users can record new chord bindings, inspect conflicts, and reset customizations [packages/ui/src/components/views/SettingsView.tsx:1-70]().

Sources:
[packages/ui/src/components/ui/HelpDialog.tsx:1-226](),
[packages/ui/src/components/ui/CommandPalette.tsx:1-152](),
[packages/ui/src/components/views/SettingsView.tsx:1-70]()

---

# Page: Mobile UI

# Mobile UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/IpadSidebarResizeHandle.tsx](packages/ui/src/apps/IpadSidebarResizeHandle.tsx)
- [packages/ui/src/apps/MobileApp.tsx](packages/ui/src/apps/MobileApp.tsx)
- [packages/ui/src/apps/MobileFullscreenSurface.tsx](packages/ui/src/apps/MobileFullscreenSurface.tsx)
- [packages/ui/src/apps/MobileSessionSwipe.test.tsx](packages/ui/src/apps/MobileSessionSwipe.test.tsx)
- [packages/ui/src/apps/MobileSessionSwipe.tsx](packages/ui/src/apps/MobileSessionSwipe.tsx)
- [packages/ui/src/apps/MobileSessionSwitcher.tsx](packages/ui/src/apps/MobileSessionSwitcher.tsx)
- [packages/ui/src/apps/MobileSessionsSheet.tsx](packages/ui/src/apps/MobileSessionsSheet.tsx)
- [packages/ui/src/apps/MobileTimelineList.tsx](packages/ui/src/apps/MobileTimelineList.tsx)
- [packages/ui/src/apps/MobileWorkspaceDrawer.tsx](packages/ui/src/apps/MobileWorkspaceDrawer.tsx)
- [packages/ui/src/apps/ipadSidebarResize.ts](packages/ui/src/apps/ipadSidebarResize.ts)
- [packages/ui/src/apps/mobileNativeChrome.ts](packages/ui/src/apps/mobileNativeChrome.ts)
- [packages/ui/src/apps/useEdgeSwipe.test.tsx](packages/ui/src/apps/useEdgeSwipe.test.tsx)
- [packages/ui/src/apps/useEdgeSwipe.ts](packages/ui/src/apps/useEdgeSwipe.ts)
- [packages/ui/src/components/chat/composer/__tests__/dictationInsertAndSend.test.ts](packages/ui/src/components/chat/composer/__tests__/dictationInsertAndSend.test.ts)
- [packages/ui/src/components/chat/composer/comment/__tests__/useMobileCommentComposerMode.test.tsx](packages/ui/src/components/chat/composer/comment/__tests__/useMobileCommentComposerMode.test.tsx)
- [packages/ui/src/components/chat/composer/state/composerTailInset.test.ts](packages/ui/src/components/chat/composer/state/composerTailInset.test.ts)
- [packages/ui/src/components/chat/composer/state/composerTailInset.ts](packages/ui/src/components/chat/composer/state/composerTailInset.ts)
- [packages/ui/src/components/chat/composer/state/mobileComposerMorph.ts](packages/ui/src/components/chat/composer/state/mobileComposerMorph.ts)
- [packages/ui/src/components/chat/composer/state/useMobileComposerShell.ts](packages/ui/src/components/chat/composer/state/useMobileComposerShell.ts)
- [packages/ui/src/components/chat/composer/ui/ComposerActionButtons.test.tsx](packages/ui/src/components/chat/composer/ui/ComposerActionButtons.test.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerActionButtons.tsx](packages/ui/src/components/chat/composer/ui/ComposerActionButtons.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerAttachmentControls.tsx](packages/ui/src/components/chat/composer/ui/ComposerAttachmentControls.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerContextChips.tsx](packages/ui/src/components/chat/composer/ui/ComposerContextChips.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx](packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx)
- [packages/ui/src/components/chat/composer/ui/MobilePillComposer.test.tsx](packages/ui/src/components/chat/composer/ui/MobilePillComposer.test.tsx)
- [packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx](packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx)
- [packages/ui/src/components/chat/lib/scroll/keyboardFollowGlide.ts](packages/ui/src/components/chat/lib/scroll/keyboardFollowGlide.ts)
- [packages/ui/src/components/chat/message/TextSelectionMenu.tsx](packages/ui/src/components/chat/message/TextSelectionMenu.tsx)
- [packages/ui/src/components/chat/message/__tests__/selectionMenuPosition.test.ts](packages/ui/src/components/chat/message/__tests__/selectionMenuPosition.test.ts)
- [packages/ui/src/components/chat/message/selectionMenuPosition.ts](packages/ui/src/components/chat/message/selectionMenuPosition.ts)
- [packages/ui/src/components/comments/InlineCommentCard.tsx](packages/ui/src/components/comments/InlineCommentCard.tsx)
- [packages/ui/src/components/comments/InlineCommentInput.tsx](packages/ui/src/components/comments/InlineCommentInput.tsx)
- [packages/ui/src/components/desktop/WindowsWindowControls.tsx](packages/ui/src/components/desktop/WindowsWindowControls.tsx)
- [packages/ui/src/components/dictation/ComposerDictation.tsx](packages/ui/src/components/dictation/ComposerDictation.tsx)
- [packages/ui/src/components/layout/useSidebarPeek.ts](packages/ui/src/components/layout/useSidebarPeek.ts)
- [packages/ui/src/components/layout/zoneEscape.ts](packages/ui/src/components/layout/zoneEscape.ts)
- [packages/ui/src/components/mcp/McpDropdown.test.tsx](packages/ui/src/components/mcp/McpDropdown.test.tsx)
- [packages/ui/src/components/mcp/McpDropdown.tsx](packages/ui/src/components/mcp/McpDropdown.tsx)
- [packages/ui/src/components/mini-chat/MiniChatLayout.tsx](packages/ui/src/components/mini-chat/MiniChatLayout.tsx)
- [packages/ui/src/components/multirun/RunOverview.tsx](packages/ui/src/components/multirun/RunOverview.tsx)
- [packages/ui/src/components/session/SessionSidebar.tsx](packages/ui/src/components/session/SessionSidebar.tsx)
- [packages/ui/src/components/session/SessionSwitcherDropdown.tsx](packages/ui/src/components/session/SessionSwitcherDropdown.tsx)
- [packages/ui/src/components/session/sidebar/DOCUMENTATION.md](packages/ui/src/components/session/sidebar/DOCUMENTATION.md)
- [packages/ui/src/components/session/sidebar/list/SessionProjectCollection.tsx](packages/ui/src/components/session/sidebar/list/SessionProjectCollection.tsx)
- [packages/ui/src/components/session/sidebar/projects/SessionGroupSection.behavior.test.tsx](packages/ui/src/components/session/sidebar/projects/SessionGroupSection.behavior.test.tsx)
- [packages/ui/src/components/session/sidebar/projects/SessionGroupSection.tsx](packages/ui/src/components/session/sidebar/projects/SessionGroupSection.tsx)
- [packages/ui/src/components/session/sidebar/projects/SessionProjectScroller.tsx](packages/ui/src/components/session/sidebar/projects/SessionProjectScroller.tsx)
- [packages/ui/src/components/session/sidebar/projects/sortableItems.tsx](packages/ui/src/components/session/sidebar/projects/sortableItems.tsx)
- [packages/ui/src/components/session/sidebar/projects/useSessionProjectViewState.test.tsx](packages/ui/src/components/session/sidebar/projects/useSessionProjectViewState.test.tsx)
- [packages/ui/src/components/session/sidebar/projects/useSessionProjectViewState.ts](packages/ui/src/components/session/sidebar/projects/useSessionProjectViewState.ts)
- [packages/ui/src/components/session/sidebar/sessionSidebarRowModel.test.ts](packages/ui/src/components/session/sidebar/sessionSidebarRowModel.test.ts)
- [packages/ui/src/components/session/sidebar/sessionSidebarRowModel.ts](packages/ui/src/components/session/sidebar/sessionSidebarRowModel.ts)
- [packages/ui/src/components/session/sidebar/sessions/RunSidebarRow.tsx](packages/ui/src/components/session/sidebar/sessions/RunSidebarRow.tsx)
- [packages/ui/src/components/session/sidebar/sessions/SessionNodeItem.tsx](packages/ui/src/components/session/sidebar/sessions/SessionNodeItem.tsx)
- [packages/ui/src/components/session/sidebar/sessions/SessionTimelineRowBody.tsx](packages/ui/src/components/session/sidebar/sessions/SessionTimelineRowBody.tsx)
- [packages/ui/src/components/session/sidebar/shell/SidebarHeader.test.tsx](packages/ui/src/components/session/sidebar/shell/SidebarHeader.test.tsx)
- [packages/ui/src/components/session/sidebar/shell/SidebarHeader.tsx](packages/ui/src/components/session/sidebar/shell/SidebarHeader.tsx)
- [packages/ui/src/components/ui/MobileOverlayPanel.tsx](packages/ui/src/components/ui/MobileOverlayPanel.tsx)
- [packages/ui/src/lib/ime.escapeSurfaces.test.ts](packages/ui/src/lib/ime.escapeSurfaces.test.ts)
- [packages/ui/src/lib/mobileBackLayers.test.ts](packages/ui/src/lib/mobileBackLayers.test.ts)
- [packages/ui/src/lib/mobileBackLayers.ts](packages/ui/src/lib/mobileBackLayers.ts)
- [packages/ui/src/stores/useMcpStore.ts](packages/ui/src/stores/useMcpStore.ts)
- [packages/ui/src/styles/mobile.css](packages/ui/src/styles/mobile.css)

</details>



This page documents the mobile-specific UI components, layout adaptations, and session management subsystems in the `packages/ui` shared library and mobile shell implementation. It covers session grouping and project tiles via `MobileSessionsSheet`, navigation status bars (`MobileSessionStatusBar`), action buttons (`MobileAgentButton`, `MobileModelButton`), control drawers (`UnifiedControlsDrawer`), overlay panels (`MobileOverlayPanel`), message composers (`MobilePillComposer`), status indicators (`StatusChip`), and mobile layout adaptations in `ChatInput` and `MainLayout`.

---

## 1. Overview and Architecture

When OpenChamber detects a mobile viewport or touch pointer context (`:root.mobile-pointer`), it instantiates the dedicated mobile application shell (`packages/ui/src/apps/MobileApp.tsx`) instead of the standard desktop scaffolding. This shell manages runtime bootstrapping, mobile surface navigation, push notifications, and orientation states.

```mermaid
graph TD
  subgraph "Natural Language Space"
    MobileShell["Mobile Application Shell"]
    SessionGrouping["Session Grouping & Project Tiles"]
    InputComposer["Mobile Input Composer"]
  end

  subgraph "Code Entity Space"
    MA["packages/ui/src/apps/MobileApp.tsx"]
    MSS["packages/ui/src/apps/MobileSessionsSheet.tsx"]
    MPC["packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx"]
    MOP["packages/ui/src/components/ui/MobileOverlayPanel.tsx"]
  end

  MobileShell --> MA
  MA -->|renders| MSS
  MA -->|renders| MPC
  MSS -->|manages overlay| MOP
```

Sources: [packages/ui/src/apps/MobileApp.tsx:1-133](), [packages/ui/src/apps/MobileSessionsSheet.tsx:1-144](), [packages/ui/src/components/ui/MobileOverlayPanel.tsx:1-50]()

---

## 2. Session Grouping, Project Tiles, and `MobileSessionsSheet`

The `MobileSessionsSheet` component (`packages/ui/src/apps/MobileSessionsSheet.tsx`) provides the primary mobile interface for viewing, searching, and managing sessions grouped into project buckets and worktree collections.

### Implementation and Data Flow
- **Worktree Partitioning:** Sessions are partitioned into buckets using worktree topology managers like `partitionWorktreesByRegisteredProject` and `listProjectWorktrees` [packages/ui/src/apps/MobileSessionsSheet.tsx:65-67]().
- **State Stores:** The sheet integrates with `useMobileSessionExpansionStore` and `useMobileSessionTreeStore` to track collapsed or expanded node paths on touch screens [packages/ui/src/apps/MobileSessionsSheet.tsx:75-76]().
- **Activity & Lifecycle:** Sessions are ordered using lifecycle scopes (`useSessionOrderingStore`) and display badges reflecting run status, unread states, and user prompts [packages/ui/src/apps/MobileSessionsSheet.tsx:85-94]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    GlobalSessionStore["Global Session Store"]
    ProjectStore["Project Store"]
    MobileSheet["Mobile Sessions Sheet"]
  end

  subgraph "Code Entity Space"
    GSS["stores/useGlobalSessionsStore.ts"]
    PS["stores/useProjectsStore.ts"]
    MSS["apps/MobileSessionsSheet.tsx"]
    MEXP["stores/useMobileSessionExpansionStore.ts"]
  end

  GSS --> MSS
  PS --> MSS
  MEXP --> MSS
```

Sources: [packages/ui/src/apps/MobileSessionsSheet.tsx:43-97](), [packages/ui/src/apps/MobileSessionsSheet.tsx:142-144]()

---

## 3. Mobile Input Controls: `MobilePillComposer`, `MobileAgentButton`, and `MobileModelButton`

The mobile input subsystem minimizes vertical screen footprint by collapsing the composer into a pill when the soft keyboard is hidden, expanding upon user interaction.

### `MobilePillComposer`
- Renders a compact single-line preview showing draft contents, pending attachments (`ComposerAttachmentControls`), and session goals [packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx:1-100]().
- Manages inline dictation triggers, queue action chips, and transition handlers that prevent unwanted keyboard dismissal [packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx:96-163]().

### `MobileAgentButton` and `MobileModelButton`
- **`MobileAgentButton`:** Displays the active agent name and accent color. Short taps cycle through available agents; long presses (500ms) open the agent selection panel using pointer capture flags [packages/ui/src/components/chat/MobileAgentButton.tsx:18-97]().
- **`MobileModelButton`:** Renders the current model variant with provider icons, utilizing `onPointerDownCapture` to prevent layout shifts and keyboard collapses [packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx:100-105]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    CompactComposer["Mobile Pill Composer"]
    AgentToggle["Mobile Agent Button"]
    ModelToggle["Mobile Model Button"]
  end

  subgraph "Code Entity Space"
    MPC["components/chat/composer/ui/MobilePillComposer.tsx"]
    MAB["components/chat/MobileAgentButton.tsx"]
    CF["components/chat/composer/ui/ComposerFooter.tsx"]
  end

  CF --> MPC
  CF --> MAB
```

Sources: [packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx:96-163](), [packages/ui/src/components/chat/MobileAgentButton.tsx:18-97](), [packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx:100-105]()

---

## 4. Overlay Panels, Drawers, and `MobileOverlayPanel`

### `MobileOverlayPanel`
- Implements slide-up mobile dialogs and sheets rendered via React Portals attached to `#mobile-overlay-root` [packages/ui/src/components/ui/MobileOverlayPanel.tsx:1-50]().
- Uses keyboard-safe bottom anchors and custom CSS properties like `--oc-keyboard-inset-surface` to handle viewport resizing when virtual keyboards appear.
- Emits lifecycle events (`oc:mobile-overlay-opened`, `oc:mobile-overlay-closed`) for focus restoration.

### Unified Controls Drawer
- Consolidates agent selection, model selection, and session controls into a unified panel using `MobileWorkspaceDrawer` and `MobileOverlayPanel` [packages/ui/src/apps/MobileWorkspaceDrawer.tsx:1-50]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    OverlayPanel["Mobile Overlay Panel"]
    WorkspaceDrawer["Unified Controls Drawer"]
  end

  subgraph "Code Entity Space"
    MOP["components/ui/MobileOverlayPanel.tsx"]
    MWD["apps/MobileWorkspaceDrawer.tsx"]
  end

  MWD --> MOP
```

Sources: [packages/ui/src/components/ui/MobileOverlayPanel.tsx:1-209](), [packages/ui/src/apps/MobileWorkspaceDrawer.tsx:1-100]()

---

## 5. Layout Adaptations, Typography, and `mobile.css`

The `packages/ui/src/styles/mobile.css` stylesheet activates under `(max-width: 1024px)` and `:root.mobile-pointer:not(.desktop-runtime)`:
- **Typography Scaling:** Overrides CSS variables (`--text-markdown`, `--text-code`, `--text-ui-header`, `--text-micro`) for readability on compact displays [packages/ui/src/styles/mobile.css:6-35]().
- **Touch Targets:** Enforces minimum 36px dimensions on interactive buttons (`.oc-static-tool-row`, `.btn`) [packages/ui/src/styles/mobile.css:48-57]().
- **Input Scaling:** Sets text inputs and textareas to `16px` minimum font size to prevent automatic zooming on iOS Safari [packages/ui/src/styles/mobile.css:83-89]().
- **Viewport Height:** Applies `100dvh` and `-webkit-fill-available` fallbacks to handle dynamic keyboard insets without layout freezing [packages/ui/src/styles/mobile.css:146-174]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    MobileStyles["Mobile CSS Adaptations"]
    StatusElement["Status Chip Component"]
  end

  subgraph "Code Entity Space"
    MCSS["styles/mobile.css"]
    TRB["components/session/sidebar/sessions/SessionTimelineRowBody.tsx"]
  end

  MCSS -->|applied via media queries| TRB
```

Sources: [packages/ui/src/styles/mobile.css:1-191](), [packages/ui/src/components/session/sidebar/sessions/SessionTimelineRowBody.tsx:100-105]()

---

**Sources:**
- [packages/ui/src/apps/MobileApp.tsx:1-133]()
- [packages/ui/src/apps/MobileSessionsSheet.tsx:1-144]()
- [packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx:1-163]()
- [packages/ui/src/components/chat/MobileAgentButton.tsx:18-97]()
- [packages/ui/src/components/ui/MobileOverlayPanel.tsx:1-209]()
- [packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx:100-105]()
- [packages/ui/src/styles/mobile.css:1-191]()
- [packages/ui/src/apps/MobileWorkspaceDrawer.tsx:1-100]()
- [packages/ui/src/components/session/sidebar/sessions/SessionTimelineRowBody.tsx:100-105]()

---

# Page: Voice, TTS, and Dictation

# Voice, TTS, and Dictation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/mobileNativeChrome.ts](packages/ui/src/apps/mobileNativeChrome.ts)
- [packages/ui/src/components/chat/composer/__tests__/dictationInsertAndSend.test.ts](packages/ui/src/components/chat/composer/__tests__/dictationInsertAndSend.test.ts)
- [packages/ui/src/components/chat/composer/comment/__tests__/useMobileCommentComposerMode.test.tsx](packages/ui/src/components/chat/composer/comment/__tests__/useMobileCommentComposerMode.test.tsx)
- [packages/ui/src/components/chat/composer/state/composerTailInset.test.ts](packages/ui/src/components/chat/composer/state/composerTailInset.test.ts)
- [packages/ui/src/components/chat/composer/state/composerTailInset.ts](packages/ui/src/components/chat/composer/state/composerTailInset.ts)
- [packages/ui/src/components/chat/composer/state/mobileComposerMorph.ts](packages/ui/src/components/chat/composer/state/mobileComposerMorph.ts)
- [packages/ui/src/components/chat/composer/state/useMobileComposerShell.ts](packages/ui/src/components/chat/composer/state/useMobileComposerShell.ts)
- [packages/ui/src/components/chat/composer/ui/ComposerActionButtons.test.tsx](packages/ui/src/components/chat/composer/ui/ComposerActionButtons.test.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerActionButtons.tsx](packages/ui/src/components/chat/composer/ui/ComposerActionButtons.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerAttachmentControls.tsx](packages/ui/src/components/chat/composer/ui/ComposerAttachmentControls.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerContextChips.tsx](packages/ui/src/components/chat/composer/ui/ComposerContextChips.tsx)
- [packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx](packages/ui/src/components/chat/composer/ui/ComposerFooter.tsx)
- [packages/ui/src/components/chat/composer/ui/MobilePillComposer.test.tsx](packages/ui/src/components/chat/composer/ui/MobilePillComposer.test.tsx)
- [packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx](packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx)
- [packages/ui/src/components/chat/lib/scroll/keyboardFollowGlide.ts](packages/ui/src/components/chat/lib/scroll/keyboardFollowGlide.ts)
- [packages/ui/src/components/chat/message/TextSelectionMenu.tsx](packages/ui/src/components/chat/message/TextSelectionMenu.tsx)
- [packages/ui/src/components/chat/message/__tests__/selectionMenuPosition.test.ts](packages/ui/src/components/chat/message/__tests__/selectionMenuPosition.test.ts)
- [packages/ui/src/components/chat/message/selectionMenuPosition.ts](packages/ui/src/components/chat/message/selectionMenuPosition.ts)
- [packages/ui/src/components/chat/message/timeFormat.ts](packages/ui/src/components/chat/message/timeFormat.ts)
- [packages/ui/src/components/comments/InlineCommentCard.tsx](packages/ui/src/components/comments/InlineCommentCard.tsx)
- [packages/ui/src/components/comments/InlineCommentInput.tsx](packages/ui/src/components/comments/InlineCommentInput.tsx)
- [packages/ui/src/components/dictation/ComposerDictation.tsx](packages/ui/src/components/dictation/ComposerDictation.tsx)
- [packages/ui/src/components/sections/openchamber/PasskeySettings.tsx](packages/ui/src/components/sections/openchamber/PasskeySettings.tsx)
- [packages/ui/src/components/sections/shared/SettingsSection.tsx](packages/ui/src/components/sections/shared/SettingsSection.tsx)
- [packages/ui/src/lib/passkeys.ts](packages/ui/src/lib/passkeys.ts)
- [packages/ui/src/lib/timeFormat.ts](packages/ui/src/lib/timeFormat.ts)
- [packages/web/server/lib/notifications/push-runtime.js](packages/web/server/lib/notifications/push-runtime.js)
- [packages/web/server/lib/notifications/push-runtime.test.js](packages/web/server/lib/notifications/push-runtime.test.js)
- [packages/web/server/lib/security/request-security.js](packages/web/server/lib/security/request-security.js)
- [packages/web/server/lib/security/request-security.test.js](packages/web/server/lib/security/request-security.test.js)
- [packages/web/server/lib/tts/openai-sdk.js](packages/web/server/lib/tts/openai-sdk.js)
- [packages/web/server/lib/ui-auth/DOCUMENTATION.md](packages/web/server/lib/ui-auth/DOCUMENTATION.md)
- [packages/web/server/lib/ui-auth/session-cookie.js](packages/web/server/lib/ui-auth/session-cookie.js)
- [packages/web/server/lib/ui-auth/session-cookie.test.js](packages/web/server/lib/ui-auth/session-cookie.test.js)
- [packages/web/server/lib/ui-auth/ui-auth.js](packages/web/server/lib/ui-auth/ui-auth.js)
- [packages/web/server/lib/ui-auth/ui-auth.test.js](packages/web/server/lib/ui-auth/ui-auth.test.js)
- [packages/web/server/lib/ui-auth/ui-passkeys.js](packages/web/server/lib/ui-auth/ui-passkeys.js)

</details>



The Voice, TTS, and Dictation subsystem implements comprehensive audio interaction capabilities within OpenChamber. It supports text-to-speech (TTS) playback for assistant messages, speech-to-text (STT) for voice input, and an advanced Dictation module that streams audio to transcription models with low latency. This subsystem integrates client UI components, React hooks, and a dedicated backend service that interfaces with OpenAI TTS APIs, local transcription models (`sherpa-onnx` Parakeet), and native macOS commands (e.g., `say`). It is carefully designed to overcome common browser constraints such as Safari's AudioContext unlock requirement.

---
## System Architecture

This section outlines the architecture relating to Voice Settings UI, streaming Dictation, TTS providers, server routes, and base URL resolution, including the flow of data between the frontend and backend.

```mermaid
graph TD
    subgraph "Frontend (packages/ui)"
        VS["VoiceSettings.tsx"] -- "Configures TTS/STT via useConfigStore" --> UCS["useConfigStore"]
        UMT["useMessageTTS.ts"] -- "Handles TTS playback, calls useServerTTS or useSayTTS" --> UST["useServerTTS.ts"]
        UMT -- "May summarize long text via summarize utility" --> SUM["summarize.ts"]
        UMT -- "Can fallback to browser's native speech" --> UBV["useBrowserVoice.ts"]
        
        UD["useDictation.ts"] -- "Manages dictation streaming" --> DSM["DictationStreamManager.ts"]
        DSM -- "WebSocket streaming protocol with server dictation WS handler" --> WS_S["websocket server"]
        MCP["MobilePillComposer.tsx"] -- "Triggers dictation" --> UD
        CD["ComposerDictation.tsx"] -- "Triggers dictation" --> UD
    end

    subgraph "Backend (packages/web/server)"
        RT["TTS API routes (routes.js)"] -- "POST /api/tts/speak" --> SV["TTS Service (service.js)"]
        RT -- "Dictation WS /api/dictation/ws" --> DWS["Dictation WS Handler"]
        DWS -- "Spawns/pipes audio to sherpa-onnx transcription worker" --> SON["sherpa-onnx / Parakeet TDT"]
        RT -- "POST /api/text/summarize" --> TSM["Summarization service (summarization.js)"]
        STT["STT Proxy (stt.js)"] -- "Handles OpenAI-compatible transcriptions" --> RT
    end

    UST -- "Fetch audio stream" --> RT
    SUM -- "Fetch text summaries" --> RT
    SON -- "Send transcriptions" --> DWS
    DWS -- "Send transcription frames" --> DSM
```

**Legend:**
- `VoiceSettings.tsx` is the UI for configuring voice provider and dictation model.
- `useMessageTTS.ts` orchestrates TTS playback selecting the appropriate provider.
- `useServerTTS.ts` supports remote synthesis via backend.
- `useDictation.ts` manages streaming STT sessions.
- Server-side routes implement TTS, dictation websocket, and summarization APIs.
- `sherpa-onnx` is a local transcription engine (Parakeet TDT).
- Summarization reduces long text to condensed speakable prompts.

Sources:  
[packages/ui/src/components/sections/openchamber/VoiceSettings.tsx:2-70](),  
[packages/ui/src/hooks/useMessageTTS.ts:20-85](),  
[packages/ui/src/hooks/useServerTTS.ts:30-126](),  
[packages/web/server/lib/tts/routes.js:40-170](),  
[packages/web/server/lib/tts/service.js:10-90](),  
[packages/web/server/lib/tts/stt.js:20-60](),  
[packages/ui/src/lib/voice/summarize.ts:6-32](),  
[packages/web/server/lib/text/summarization.js:10-138](),  
[packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx:14-59](),  
[packages/ui/src/components/dictation/ComposerDictation.tsx:29-56]()

---
## VoiceSettings UI and Configuration

At the user interface layer, `VoiceSettings.tsx` provides controls for users to select:

- **Voice Provider:** options include `openai` server TTS, macOS `say`, local models, or browser-native speech synthesis.
- **Dictation Model:** local Parakeet TDT English or multilingual models, Whisper variants, or cloud fallback.
- **Speech rate:** a float value controlling TTS speed (range 0.25 to 4.0).
- **TTS Input Mode:** controls how input text is handled — `raw`, `sanitized` markdown-stripped, or `summarized` via small model distillation.

These settings are stored and retrieved using `useConfigStore`.

The UI additionally supports model installation management, allowing downloading, deleting, or reinstalling local STT models via REST API endpoints `/api/dictation/status` and `/api/dictation/models`.

The local dictation models provided in the UI include:

| Model ID                | Description                        | Accuracy | Speed | Size    | Notes                         |
|-------------------------|------------------------------------|----------|-------|---------|-------------------------------|
| `parakeet-tdt-0.6b-v2-int8` | Parakeet V2 English            | 5        | 5     | 460 MB  | Best for English              |
| `parakeet-tdt-0.6b-v3-int8` | Parakeet V3 Multilingual       | 5        | 4     | 465 MB  | Best for multilingual         |
| `whisper-base-int8`         | Whisper base                   | 3        | 3     | 200 MB  | Lightweight, less accurate    |
| `whisper-tiny-int8`         | Whisper tiny                   | 2        | 4     | 115 MB  | Very lightweight             |

The install/delete buttons trigger REST interactions to download or remove models. The model states (`installed`, `downloading`, progress, and errors) are tracked and polled regularly during downloads.

Sources:   
[packages/ui/src/components/sections/openchamber/VoiceSettings.tsx:37-70](),  
[packages/ui/src/components/sections/openchamber/VoiceSettings.tsx:100-166](),  
[packages/ui/src/hooks/useMessageTTS.ts:50-73]()

---
## Text-to-Speech (TTS) Playback Hooks

### useMessageTTS

`useMessageTTS` is a React hook responsible for TTS playback on individual messages [packages/ui/src/components/chat/message/TextSelectionMenu.tsx:23-23](). Features and flow include:

- Reads voice and TTS mode configuration from `useConfigStore` (voice provider, voice id, speech rate, pitch, volume, and TTS input mode).
- Supports providers: server OpenAI TTS (`openai`, `openai-compatible`), macOS `say`, local TTS, and browser native speech synthesis.
- Optionally summarizes long text before TTS using a small model via the `summarizeForSpeech` function. This asynchronously fetches a brief plain-text summary suitable for speech.
- Sanitizes message text using `sanitizeForTTS` before speaking to remove markdown, URLs, file paths, and special characters.
- Coordinates playback lifecycle and cancellation, aggregating stop behavior across all providers.

The hook internally uses:
- `useServerTTS` for server TTS playback.
- `useSayTTS` for macOS native synthesis.
- `useLocalTTS` for local TTS models.
- `browserVoiceService` for native Web Speech API playback fallback.

### useServerTTS

`useServerTTS` is a React hook that handles server-side TTS playback by:
- Fetching MP3 audio from server endpoint `/api/tts/speak` which streams OpenAI TTS-generated audio.
- Using a shared `AudioContext` to play the streamed audio buffer, addressing iOS Safari playback restrictions (audio unlock on user gesture).
- Managing state flags like `isPlaying`, `isAvailable`, and `error`.
- Supporting configurable options such as voice, model, speed, pitch, volume, base URL, and callbacks for start/end/error.
- Caching server TTS service availability state with periodic TTL refresh.

### useBrowserVoice

This hook interacts with the browser's native Web Speech API (`SpeechSynthesis`). It is the fallback or alternative when local or server providers are unavailable or disabled.

### useSayTTS

Integrates with the macOS platform's `say` command via the backend REST endpoint `/api/tts/say/speak`. It supports language detection and voice selection to provide native speech synthesis on macOS hosts.

### TTS Provider Resolution Overview

```mermaid
graph LR
    P1["'openai' voice provider"]
    P2["'say' voice provider"]
    P3["'local' voice provider"]
    P4["'browser' voice provider"]

    H1["useServerTTS.ts"]
    H2["useSayTTS.ts"]
    H3["useLocalTTS.ts"]
    H4["browserVoiceService.ts"]

    R1["/api/tts/speak"]
    R2["/api/tts/say/speak"]
    S1["service.js"]

    P1 --> H1
    H1 -- "HTTP API" --> R1
    R1 --> S1
    P2 --> H2
    H2 -- "HTTP API" --> R2
    P3 --> H3
    P4 --> H4
```

Sources:  
[packages/ui/src/hooks/useMessageTTS.ts:20-83](),  
[packages/web/server/lib/tts/routes.js:40-170](),  
[packages/ui/src/components/chat/message/TextSelectionMenu.tsx:23-23]()

---
## Server-Side TTS Service and Base URL Resolution

The server-side TTS service is implemented in `packages/web/server/lib/tts/service.js`. Key implementation details:
- Uses the OpenAI Node SDK for TTS audio generation.
- Supports voice models such as `'gpt-4o-mini-tts'` with voices like `'coral'`, `'nova'`, `'alloy'`, etc.
- Supports providing explicit `apiKey` and `baseURL` to connect to custom OpenAI-compatible TTS endpoints.
- Streams MP3 audio buffers back to clients.
- Throws errors if no configured API key or if input text is empty.
- Implements caching and dynamic OpenAI client instantiation when API keys change.

### API Route Integration

The server exposes Express API routes in `packages/web/server/lib/tts/routes.js`:
- **POST** `/api/tts/speak`: generates speech audio from provided text using the TTS service.
- **GET** `/api/tts/status`: returns availability of TTS service and the list of voices supported.
- **POST** `/api/text/summarize`: summarizes long text to a shorter payload for TTS or notes.
- **POST** `/api/tts/say/speak`: macOS `say` command synthesis endpoint.

### Base URL Normalization and Security Checks

`packages/web/server/lib/tts/base-url.js` implements `normalizeCustomOpenAIBaseURL` that:
- Validates custom OpenAI-compatible base URLs for TTS and STT.
- Ensures URLs use HTTP or HTTPS, have no embedded credentials.
- Restricts remote URLs unless the environment variable `OPENCHAMBER_ALLOW_REMOTE_OPENAI_COMPAT_URLS` is `true`, or the runtime is desktop.
- Allows localhost URLs unconditionally.
- Strips trailing slashes and query strings.

### STT Proxy

Speech-to-text proxy functionality is implemented in `packages/web/server/lib/tts/stt.js`. Its responsibilities:
- Converts PCM audio buffers into appropriate file formats.
- Calls OpenAI-compatible `/v1/audio/transcriptions` endpoint.
- Supports custom base URLs and API keys.
- Returns transcribed text string.

Sources:  
[packages/web/server/lib/tts/service.js:10-90](),  
[packages/web/server/lib/tts/base-url.js:30-65](),  
[packages/web/server/lib/tts/stt.js:23-56](),  
[packages/web/server/lib/tts/routes.js:40-170]()

---
## Dictation Module and Streaming Protocol

The Dictation subsystem enables streaming, low-latency speech transcription integrated into chat input.

### DictationStreamManager

This client-side class manages the WebSocket-based dictation streaming protocol:
- Streams audio data in small chunks (PCM encoded).
- Frames include:
  - `start` control frame: begins a dictation session with metadata (model, language, local/remote).
  - `chunk` frame: binary payload with sequence id, volume, silence indicator, and audio samples.
  - `finish` and `cancel` frames: end or abort dictation.
- Enforces idempotency and packet sequencing for robustness to network errors.
- Supports local Parakeet models and OpenAI-compatible fallback.
- Manages reconnection, backoff, and transcription result handling.

### Streaming Data Flow

```mermaid
graph LR
    UserMic["User's Microphone"]
    UseDictation["useDictation.ts"]
    DictationManager["DictationStreamManager.ts"]
    WebSocketClient["WebSocket"]
    WebSocketServer["/api/dictation/ws"]
    DictationHandler["Dictation WS Handler"]
    ParakeetWorker["Sherpa-onnx Parakeet TDT Worker"]
    TranscriptStream["Transcribed Text Stream"]
    ChatInputUI["ChatInput.tsx Dictation UI"]

    UserMic --> UseDictation --> DictationManager --> WebSocketClient
    WebSocketClient --> WebSocketServer --> DictationHandler --> ParakeetWorker
    ParakeetWorker --> DictationHandler --> TranscriptStream --> DictationManager --> ChatInputUI
```

### useDictation Hook and ChatInput UI

- `useDictation` is a React hook exposing dictation states like `connecting`, `recording`, `transcribing`.
- Provides methods to `start()`, `stop()`, and `cancel()` dictation.
- Emits intermediate text transcription updates.
- The `ChatInput` component consumes `useDictation` and renders a dictation UI overlay that displays live transcription and controls.
- The `MobilePillComposer` component [packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx:83-84]() and `ComposerDictation` component [packages/ui/src/components/dictation/ComposerDictation.tsx:21-21]() render the microphone button and dictation overlay. The `isDictationCaptureSupported` utility [packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx:26-26]() checks for browser audio capture support.

Sources:  
[packages/ui/src/components/chat/composer/ui/MobilePillComposer.tsx:26-92](),  
[packages/ui/src/components/dictation/ComposerDictation.tsx:21-25](),  
[packages/ui/src/hooks/useDictation.ts:1-90]()

---
## Text Summarization and Sanitization

To improve TTS clarity and reduce verbosity, OpenChamber implements text sanitization and summarization:

### Sanitization
- **Markdown Stripping:** Non-speakable markdown like fenced code blocks, list markers, and inline formatting punctuation are removed or transformed.
- **URL Replacement:** Hyperlinks are replaced by the phrase "a link."
- **File Path Handling:** Removes absolute paths but retains slashes between words to preserve readability.

### summarizeText Utility
Located in `packages/web/server/lib/text/summarization.js`, it offers:
- Modes: `'tts'`, `'notification'`, and `'note'` for varied distillation needs.
- Sanitizes text by removing code snippets, markdown formatting, URLs, and special characters.
- Fallback local summarization returns best-effort short plaintext when the model provider is unavailable.
- The route `/api/text/summarize` proxies calls to this utility.

Sources:  
[packages/web/server/lib/text/summarization.js:10-138](),  
[packages/ui/src/lib/voice/summarize.ts:6-32]()

---
## Summary Table of Voice and Dictation Configuration Settings

| Setting               | Description                                                       | Source Reference                                             |
|-----------------------|-------------------------------------------------------------------|--------------------------------------------------------------|
| Voice Provider        | Chooses TTS source: `openai`, `say`, `local`, or `browser`        | [useMessageTTS.ts:20-83]()                                   |
| Speech Rate           | Controls speed multiplier (0.25 to 4.0)                           | [VoiceSettings.tsx:37-70]()                                  |
| TTS Input Mode        | `raw`, `sanitized`, or `summarized` text input for TTS            | [VoiceSettings.tsx:37-70]()                                  |
| Dictation Model       | Local Parakeet (English/multilingual), Whisper, or OpenAI fallback | [VoiceSettings.tsx:37-70]()                                  |
| Local Model Download  | UI for installing/removing local STT models                       | [VoiceSettings.tsx:100-166]()                                |

---
## Natural Language to Code Entity Mappings

### Natural Language Request to Voice Playback Path

```mermaid
graph TD
    Request["User: 'Read message aloud'"]
    VoiceSettings["VoiceSettings.tsx"]
    UseMessageTTS["useMessageTTS.ts"]
    TTSProviderDecision["Provider: openai / say / local / browser?"]
    UseServerTTS["useServerTTS.ts"]
    UseSayTTS["useSayTTS.ts"]
    UseBrowserVoice["useBrowserVoice.ts"]
    ServerRoutes["routes.js (/api/tts/speak)"]
    Service["TTS Service (service.js)"]
    AudioOutput["Audio playback"]

    Request --> VoiceSettings --> UseMessageTTS --> TTSProviderDecision
    TTSProviderDecision -->|openai| UseServerTTS --> ServerRoutes --> Service --> AudioOutput
    TTSProviderDecision -->|say| UseSayTTS --> ServerRoutes --> Service --> AudioOutput
    TTSProviderDecision -->|browser| UseBrowserVoice --> AudioOutput
```

### Dictation (Voice Input) Flow

```mermaid
graph LR
    UserMic["User's Microphone"]
    UseDictation["useDictation.ts"]
    DictationManager["DictationStreamManager.ts"]
    WebSocketClient["WebSocket"]
    WebSocketServer["/api/dictation/ws"]
    DictationHandler["Dictation WS Handler"]
    ParakeetWorker["Sherpa-onnx Parakeet TDT Worker"]
    TranscriptStream["Transcribed Text Stream"]
    ChatInputUI["ChatInput.tsx Dictation UI"]

    UserMic --> UseDictation --> DictationManager --> WebSocketClient
    WebSocketClient --> WebSocketServer --> DictationHandler --> ParakeetWorker
    ParakeetWorker --> DictationHandler --> TranscriptStream --> DictationManager --> ChatInputUI
```

Sources:  
[packages/ui/src/hooks/useMessageTTS.ts:20-83](),  
[packages/web/server/lib/tts/routes.js:40-170](),  
[packages/ui/src/components/sections/openchamber/VoiceSettings.tsx:37-70](),  
[packages/ui/src/lib/voice/summarize.ts:6-32](),  
[packages/web/server/lib/text/summarization.js:10-138](),  
[packages/web/server/lib/tts/service.js:10-90](),  
[packages/web/server/lib/tts/stt.js:23-56]()

---

# Page: Skills Catalog

# Skills Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/apps/MobileQrScannerOverlay.tsx](packages/ui/src/apps/MobileQrScannerOverlay.tsx)
- [packages/ui/src/components/sections/agents/AgentsPage.tsx](packages/ui/src/components/sections/agents/AgentsPage.tsx)
- [packages/ui/src/components/sections/agents/AgentsSidebar.tsx](packages/ui/src/components/sections/agents/AgentsSidebar.tsx)
- [packages/ui/src/components/sections/commands/CommandsPage.tsx](packages/ui/src/components/sections/commands/CommandsPage.tsx)
- [packages/ui/src/components/sections/commands/CommandsSidebar.tsx](packages/ui/src/components/sections/commands/CommandsSidebar.tsx)
- [packages/ui/src/components/sections/integrations/LinearProjectMapping.tsx](packages/ui/src/components/sections/integrations/LinearProjectMapping.tsx)
- [packages/ui/src/components/sections/projects/ProjectsSidebar.tsx](packages/ui/src/components/sections/projects/ProjectsSidebar.tsx)
- [packages/ui/src/components/sections/shared/SettingsProjectSelector.test.tsx](packages/ui/src/components/sections/shared/SettingsProjectSelector.test.tsx)
- [packages/ui/src/components/sections/shared/SettingsProjectSelector.tsx](packages/ui/src/components/sections/shared/SettingsProjectSelector.tsx)
- [packages/ui/src/components/sections/skills/SkillsPage.tsx](packages/ui/src/components/sections/skills/SkillsPage.tsx)
- [packages/ui/src/components/sections/skills/SkillsSidebar.tsx](packages/ui/src/components/sections/skills/SkillsSidebar.tsx)
- [packages/ui/src/components/sections/skills/catalog/AddCatalogDialog.tsx](packages/ui/src/components/sections/skills/catalog/AddCatalogDialog.tsx)
- [packages/ui/src/components/sections/skills/catalog/InstallSkillDialog.tsx](packages/ui/src/components/sections/skills/catalog/InstallSkillDialog.tsx)
- [packages/ui/src/components/sections/skills/catalog/SkillsCatalogPage.tsx](packages/ui/src/components/sections/skills/catalog/SkillsCatalogPage.tsx)
- [packages/ui/src/components/sections/skills/catalog/skillCatalogUrl.test.ts](packages/ui/src/components/sections/skills/catalog/skillCatalogUrl.test.ts)
- [packages/ui/src/components/sections/skills/catalog/skillCatalogUrl.ts](packages/ui/src/components/sections/skills/catalog/skillCatalogUrl.ts)
- [packages/ui/src/components/sections/skills/skillLocations.ts](packages/ui/src/components/sections/skills/skillLocations.ts)
- [packages/ui/src/components/sections/snippets/SnippetsPage.tsx](packages/ui/src/components/sections/snippets/SnippetsPage.tsx)
- [packages/ui/src/components/session/MoveChatToProjectDialog.tsx](packages/ui/src/components/session/MoveChatToProjectDialog.tsx)
- [packages/ui/src/components/update/OutdatedServerNotice.tsx](packages/ui/src/components/update/OutdatedServerNotice.tsx)
- [packages/ui/src/stores/useAgentsStore.ts](packages/ui/src/stores/useAgentsStore.ts)
- [packages/ui/src/stores/useCommandsStore.test.ts](packages/ui/src/stores/useCommandsStore.test.ts)
- [packages/ui/src/stores/useCommandsStore.ts](packages/ui/src/stores/useCommandsStore.ts)
- [packages/ui/src/stores/useSkillsCatalogStore.ts](packages/ui/src/stores/useSkillsCatalogStore.ts)
- [packages/ui/src/stores/useSkillsStore.test.ts](packages/ui/src/stores/useSkillsStore.test.ts)
- [packages/ui/src/stores/useSkillsStore.ts](packages/ui/src/stores/useSkillsStore.ts)
- [packages/vscode/src/bridge-config-runtime.test.js](packages/vscode/src/bridge-config-runtime.test.js)
- [packages/vscode/src/bridge-config-runtime.ts](packages/vscode/src/bridge-config-runtime.ts)
- [packages/vscode/src/bridge-settings-runtime.test.js](packages/vscode/src/bridge-settings-runtime.test.js)
- [packages/vscode/src/skillsCatalog.ts](packages/vscode/src/skillsCatalog.ts)
- [packages/web/server/lib/opencode/agents.js](packages/web/server/lib/opencode/agents.js)
- [packages/web/server/lib/opencode/skill-routes.js](packages/web/server/lib/opencode/skill-routes.js)
- [packages/web/server/lib/opencode/skill-routes.test.js](packages/web/server/lib/opencode/skill-routes.test.js)
- [packages/web/server/lib/opencode/skills.js](packages/web/server/lib/opencode/skills.js)
- [packages/web/server/lib/opencode/skills.test.js](packages/web/server/lib/opencode/skills.test.js)
- [packages/web/server/lib/skills-catalog/DOCUMENTATION.md](packages/web/server/lib/skills-catalog/DOCUMENTATION.md)
- [packages/web/server/lib/skills-catalog/cache.js](packages/web/server/lib/skills-catalog/cache.js)
- [packages/web/server/lib/skills-catalog/curated-sources.js](packages/web/server/lib/skills-catalog/curated-sources.js)
- [packages/web/server/lib/skills-catalog/curated-sources.test.js](packages/web/server/lib/skills-catalog/curated-sources.test.js)
- [packages/web/server/lib/skills-catalog/install.js](packages/web/server/lib/skills-catalog/install.js)
- [packages/web/server/lib/skills-catalog/source.js](packages/web/server/lib/skills-catalog/source.js)

</details>



The Skills Catalog subsystem provides a comprehensive mechanism for discovering, scanning, and installing modular AI skills into OpenChamber. It supports multiple sources, including local directories, curated Git repositories (e.g., Anthropic, OpenAI, Cursor, Matt Pocock), custom Git repositories added by users, and the **ClawHub** community registry. The system manages skill dependency resolution, path normalization across user and project scopes, and conflict resolution during installation.

Sources:
[packages/web/server/lib/skills-catalog/DOCUMENTATION.md:1-5](),
[packages/ui/src/components/sections/skills/catalog/SkillsCatalogPage.tsx:1-33]()

---

## Architecture Overview

The Skills Catalog system is split between a React-based frontend for discovery and configuration, and backend runtimes (Node.js server and VSCode extension) for performing scanning, git operations, filesystem manipulation, and skill installation.

### Core Components and Responsibilities

| Component | File Path | Responsibility |
|---|---|---|
| `SkillsCatalogPage` | [packages/ui/src/components/sections/skills/catalog/SkillsCatalogPage.tsx:149-186]() | Main React component rendering the skills catalog UI, managing source selection, skill listing, and filtering. |
| `useSkillsCatalogStore`| [packages/ui/src/stores/useSkillsCatalogStore.ts:1-25]() | Zustand store managing remote catalog metadata, loading scan results, tracking installation progress, and caching. |
| `AddCatalogDialog` | [packages/ui/src/components/sections/skills/catalog/AddCatalogDialog.tsx:1-201]() | UI dialog for adding custom Git repositories as skill sources with scan and validation. |
| `InstallSkillDialog` | [packages/ui/src/components/sections/skills/catalog/InstallSkillDialog.tsx:1-30]() | Dialog managing skill installation flow from the catalog with scope and conflict policies. |
| `useSkillsStore` | [packages/ui/src/stores/useSkillsStore.ts:161-188]() | Zustand store for managing installed skills: discovery, CRUD operations, supporting files, and selection. |
| Server Express Routes | [packages/web/server/lib/opencode/skill-routes.js:17-56]() | Express endpoints for skill CRUD, catalog fetching, scanning, and installation on the backend server. |
| Backend Skill Catalog | [packages/web/server/lib/skills-catalog/DOCUMENTATION.md:6-16]() | Backend logic for git cloning, scanning, parsing, caching, conflict resolution, and installation. |
| VSCode Skills Catalog | [packages/vscode/src/skillsCatalog.ts:23-69]() | Skills catalog logic adapted to VSCode extension runtime with git operations and skill directory management. |
| VSCode Bridge Runtime | [packages/vscode/src/bridge-config-runtime.ts:64-74]() | Bridge handler synchronizing skill state and operations between the VSCode extension host and OpenChamber server. |

Sources:
[packages/ui/src/components/sections/skills/catalog/SkillsCatalogPage.tsx:149-186](),
[packages/ui/src/stores/useSkillsCatalogStore.ts:1-25](),
[packages/ui/src/components/sections/skills/catalog/AddCatalogDialog.tsx:1-201](),
[packages/ui/src/components/sections/skills/catalog/InstallSkillDialog.tsx:1-30](),
[packages/ui/src/stores/useSkillsStore.ts:161-188](),
[packages/web/server/lib/opencode/skill-routes.js:17-56](),
[packages/web/server/lib/skills-catalog/DOCUMENTATION.md:6-16](),
[packages/vscode/src/skillsCatalog.ts:23-69](),
[packages/vscode/src/bridge-config-runtime.ts:64-74]()

---

### Data Flow: Skill Discovery and Installation

This sequence diagram illustrates the interaction between UI, client stores, and backend server during skill discovery and installation:

```mermaid
sequenceDiagram
    participant UI as "SkillsCatalogPage"
    participant Store as "useSkillsCatalogStore"
    participant Server as "registerSkillRoutes"
    participant Scanner as "scanSkillsRepository"
    participant Installer as "installSkillsFromRepository"

    UI->>Store: "loadCatalog()"
    Store->>Server: "GET /api/config/skills/catalog"
    Server-->>Store: "returns curated + custom sources"
    UI->>Store: "loadSource(sourceId)"
    Store->>Server: "POST /api/skills-catalog/scan"
    Server->>Scanner: "scanSkillsRepository({source, subpath})"
    Scanner-->>Server: "array of SkillsCatalogItem"
    Server-->>Store: "skill items"
    UI->>Store: "installSkills(selections)"
    Store->>Server: "POST /api/skills-catalog/install"
    Server->>Installer: "installSkillsFromRepository(...)"
    Installer-->>Store: "{ok:true, installed: [...]}"
```

Sources:
[packages/ui/src/components/sections/skills/catalog/SkillsCatalogPage.tsx:149-179](),
[packages/ui/src/stores/useSkillsCatalogStore.ts:1-25](),
[packages/web/server/lib/opencode/skill-routes.js:17-56](),
[packages/web/server/lib/skills-catalog/DOCUMENTATION.md:39-45]()

---

## Catalog Sources, Curated Sources, and ClawHub Integration

OpenChamber supports three main classes of skill sources:

1. **Curated Sources**
   Predefined, maintained GitHub repositories containing vetted skills, including Anthropic (`anthropics/skills`), OpenAI (`openai/skills`), Cursor (`cursor/plugins`), and Matt Pocock's collection (`mattpocock/skills`). These appear as default curated sources in the catalog UI, declared as `CURATED_SOURCES` in [packages/vscode/src/skillsCatalog.ts:70-98]() and `curated-sources.js`.

2. **ClawHub Community Registry**
   A community-driven skills registry accessed via a custom API that enables search and skill downloads via ZIP archives. The server-side backend facilitates this integration, blending community and curated content.

3. **Custom Git Repositories**
   Users can add arbitrary git repositories as skill sources using `AddCatalogDialog`. The dialog verifies repos, performs scanning, supports authentication tokens for private repos, and persists sources in desktop settings [packages/ui/src/components/sections/skills/catalog/AddCatalogDialog.tsx:1-201]().

### Parsing Git Skill Source Strings

The system supports various Git source string formats:
- Shorthand: `owner/repo[/subpath]` (e.g., `openchamber/skills`)
- HTTPS URLs: `https://github.com/owner/repo.git`
- SSH URLs: `git@github.com:owner/repo.git`

Parsing produces normalized repository URLs, names, and subpaths compatible with cloning and scanning logic [packages/vscode/src/skillsCatalog.ts:149-192]().

Sources:
[packages/vscode/src/skillsCatalog.ts:70-98](),
[packages/ui/src/components/sections/skills/catalog/AddCatalogDialog.tsx:1-201](),
[packages/vscode/src/skillsCatalog.ts:149-192]()

---

## Natural Language Space to Code Entity Space

This diagram bridges natural language "Skills Catalog" concepts with code entities in UI, stores, and backend modules:

```mermaid
graph TD
    subgraph "UI Space"
        AddCatalogDialog["AddCatalogDialog.tsx"]
        InstallSkillDialog["InstallSkillDialog.tsx"]
        SkillsCatalogPage["SkillsCatalogPage.tsx"]
    end

    subgraph "State Layer"
        useSkillsCatalogStore["useSkillsCatalogStore.ts"]
        useSkillsStore["useSkillsStore.ts"]
    end

    subgraph "Backend Runtimes"
        scanSkillsRepository["scan.js / skillsCatalog.ts"]
        installSkillsFromRepository["install.js / skillsCatalog.ts"]
        bridgeConfigRuntime["bridge-config-runtime.ts"]
    end

    SkillsCatalogPage --> useSkillsCatalogStore
    AddCatalogDialog --> useSkillsCatalogStore
    InstallSkillDialog --> useSkillsCatalogStore
    useSkillsCatalogStore --> scanSkillsRepository
    useSkillsCatalogStore --> installSkillsFromRepository
    bridgeConfigRuntime --> scanSkillsRepository
    bridgeConfigRuntime --> installSkillsFromRepository
    useSkillsStore --> bridgeConfigRuntime
```

Sources:
[packages/ui/src/components/sections/skills/catalog/SkillsCatalogPage.tsx:1-33](),
[packages/ui/src/stores/useSkillsCatalogStore.ts:1-25](),
[packages/vscode/src/skillsCatalog.ts:65-69](),
[packages/web/server/lib/skills-catalog/DOCUMENTATION.md:1-16]()

---

## Skill Installation and Conflict Resolution

### Installation Scopes and Locations

Skills are installed under directories determined by **scope** and **source**:
- **Scope**:
  - `user`: Global directory, typically `~/.config/opencode/skills` for OpenCode user skills.
  - `project`: Local project directory under `.opencode/skills` or `.agents/skills`.
- **Source**:
  - `opencode`: Standard skills directory.
  - `agents`: Skills installed within `.agents/skills` (agent-specific use).

UI components select location values mapped internally by utility functions `locationValueFrom` and `locationPartsFrom` in [packages/ui/src/components/sections/skills/skillLocations.ts:41-51](), which yield the pair `(scope, source)` to drive backend install targets.

### Conflict Handling

When installing a skill, the backend detects path conflicts if the skill directory or files already exist:
- The skill install API returns conflict details if collisions occur.
- Installation supports policies:
  - `prompt`: Ask user to resolve.
  - `skipAll`: Skip conflicting skills.
  - `overwriteAll`: Replace existing skills forcefully.
- The installation dialog UX surfaces these conflicts, allowing the user to select policies and retry.

Conflict detection and resolution logic resides in the VSCode catalog and backend install pipeline [packages/vscode/src/skillsCatalog.ts:54-68](), [packages/web/server/lib/skills-catalog/DOCUMENTATION.md:44-46]().

Sources:
[packages/ui/src/components/sections/skills/skillLocations.ts:41-51](),
[packages/vscode/src/skillsCatalog.ts:54-68](),
[packages/web/server/lib/skills-catalog/DOCUMENTATION.md:44-46]()

---

## Server-Side Logic and Caching

### Repository Scanning

The backend scanning algorithm proceeds as follows:
1. **Git clone repository** with `--filter=blob:none` in a temporary directory to minimize download size.
2. **Locate skill files** named `SKILL.md` recursively under the provided subpath or root.
3. **Parse skill files** extracting YAML frontmatter including skill `name` and `description`.
4. Validate skill names against a regex pattern supporting lowercase alphanumerics and hyphens, 1-64 characters [packages/vscode/src/skillsCatalog.ts:18-103]().
5. Aggregate and return the skill catalog items for the UI.

### Caching

To optimize performance:
- Scan results are cached in memory with a TTL (default 3 hours) [packages/web/server/lib/skills-catalog/DOCUMENTATION.md:23-26]().
- Supports concurrency lock to prevent duplicate scans.
- Results persist on disk as JSON cache to survive restarts.
- Cache keys normalize repositories and subpaths.

Sources:
[packages/vscode/src/skillsCatalog.ts:18-103](),
[packages/web/server/lib/skills-catalog/DOCUMENTATION.md:20-27]()

---

## State Management: `useSkillsStore` and `useSkillsCatalogStore`

Client-side state is split into two primary Zustand stores:
- **`useSkillsStore`**: Manages installed skills, supporting skill discovery, CRUD, and supporting file operations (read/write/delete). Resolves config directory via project or OpenCode client directory [packages/ui/src/stores/useSkillsStore.ts:28-54]().
- **`useSkillsCatalogStore`**: Manages remote skill catalog metadata, scan results, installation progress, source selection, and caching of catalog data.

Sources:
[packages/ui/src/stores/useSkillsStore.ts:28-54](),
[packages/ui/src/stores/useSkillsCatalogStore.ts:1-25]()

---

### Skill Location Mapping from UI to Store and Backend

```mermaid
graph LR
    UISelector["UISelectorNode"]
    SkillLocMapping["locationPartsFrom"]
    SkillsStore["useSkillsStore"]
    BackendPaths["installSkillsFromRepository"]

    UISelector -->|"SkillLocationValue"| SkillLocMapping
    SkillLocMapping -->|"scope and source"| SkillsStore
    SkillsStore -->|"targetPath"| BackendPaths
```

Sources:
[packages/ui/src/components/sections/skills/skillLocations.ts:41-51](),
[packages/ui/src/stores/useSkillsStore.ts:28-54]()

---

## Summary

The Skills Catalog subsystem in OpenChamber is a robust and extensible component providing:
- Interactive UI components (`SkillsCatalogPage`, `AddCatalogDialog`, `InstallSkillDialog`) for catalog browsing and skill installation.
- Client-side state stores (`useSkillsCatalogStore`, `useSkillsStore`) managing catalog metadata and installed skills.
- Backend server endpoints and logic for efficient git-based scanning, caching, and installation.
- VSCode extension integration adapting main catalog functionality to the extension environment.
- Support for curated, community (ClawHub), and user-custom Git skill sources.
- Conflict resolution policies during installation and clear scope-based skill location handling.

Sources:
[packages/web/server/lib/skills-catalog/DOCUMENTATION.md:1-50](),
[packages/ui/src/components/sections/skills/catalog/SkillsCatalogPage.tsx:1-33]()

---

# Page: Scheduled Tasks

# Scheduled Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/docs/content/docs/nl/scheduled-tasks.mdx](packages/docs/content/docs/nl/scheduled-tasks.mdx)
- [packages/docs/content/docs/scheduled-tasks.mdx](packages/docs/content/docs/scheduled-tasks.mdx)
- [packages/docs/content/docs/tr/scheduled-tasks.mdx](packages/docs/content/docs/tr/scheduled-tasks.mdx)
- [packages/ui/src/components/session/ScheduledTasksDialog.tsx](packages/ui/src/components/session/ScheduledTasksDialog.tsx)
- [packages/web/server/lib/projects/project-config.js](packages/web/server/lib/projects/project-config.js)
- [packages/web/server/lib/projects/project-config.test.js](packages/web/server/lib/projects/project-config.test.js)
- [packages/web/server/lib/scheduled-tasks/DOCUMENTATION.md](packages/web/server/lib/scheduled-tasks/DOCUMENTATION.md)
- [packages/web/server/lib/scheduled-tasks/loops.js](packages/web/server/lib/scheduled-tasks/loops.js)
- [packages/web/server/lib/scheduled-tasks/loops.test.js](packages/web/server/lib/scheduled-tasks/loops.test.js)
- [packages/web/server/lib/scheduled-tasks/runtime.js](packages/web/server/lib/scheduled-tasks/runtime.js)
- [packages/web/server/lib/scheduled-tasks/runtime.test.js](packages/web/server/lib/scheduled-tasks/runtime.test.js)
- [packages/web/server/lib/scheduled-tasks/service.js](packages/web/server/lib/scheduled-tasks/service.js)
- [packages/web/server/lib/scheduled-tasks/service.test.js](packages/web/server/lib/scheduled-tasks/service.test.js)

</details>



The scheduled tasks subsystem in OpenChamber enables server-owned automation, allowing users to orchestrate periodic or one-time AI-assisted sessions based on configurable schedules. This subsystem supports UI-driven configuration, server-side runtime execution, persistent task state tracking, and seamless integration with Git-committable “loop” Markdown files located in `.agents/loops/*.md`. It is implemented fully within the OpenChamber codebase and intentionally isolated from OpenCode internals.

---

## UI Components

OpenChamber exposes scheduled task management through two main React-based dialogs:

### ScheduledTasksDialog

This dialog displays a project-wide list of scheduled tasks, allowing users to:

- View the status, enabled state, next run time, and last execution result of tasks.
- Run tasks manually, bypassing scheduling.
- Edit, delete, or disable tasks directly from the UI.
- See visual indicators for tasks managed by `.agents/loops/*.md` loop files, which restrict UI mutations to avoid desynchronization with the canonical file.

The dialog leverages API calls to retrieve and mutate scheduled tasks and calls into service APIs for operations like manual runs [packages/ui/src/components/session/ScheduledTasksDialog.tsx:1-157]() and [packages/web/server/lib/scheduled-tasks/service.js:143-161]().

### ScheduledTaskEditorDialog

This dialog enables detailed editing of a scheduled task’s configuration, including:

- The prompt or slash-command that drives the AI session.
- The AI model provider and specific model ID.
- Optionally, the agent assigned for execution.
- Schedule settings with support for daily, weekly, once, and cron-trigger types.
- Timezone selection (IANA timezones), with the server’s local zone as default.

User inputs are normalized and validated before being submitted to the backend. The dialog interacts with the scheduledTasksApi and integrates utilities for formatting time and timezones [packages/ui/src/components/session/ScheduledTasksDialog.tsx:36-101]().

---

```mermaid
graph TD
    subgraph "UI Components"
        STD["ScheduledTasksDialog.tsx"]
        STED["ScheduledTaskEditorDialog.tsx"]
    end

    subgraph "API Layer"
        STAPI["scheduledTasksApi.ts"]
    end

    subgraph "Server Routes"
        STR["routes.js"]
    end

    STD --> STED
    STD --> STAPI
    STED --> STAPI
    STAPI --> STR
```
**Title:** "Scheduled Tasks UI Component Entity Map"  
Sources:  
- [packages/ui/src/components/session/ScheduledTasksDialog.tsx:1-157]()  
- [packages/web/server/lib/scheduled-tasks/DOCUMENTATION.md:75-81]()  
- [packages/web/server/lib/scheduled-tasks/routes.js:12-186]()  

---

## Server-Side Implementation

The server controls task persistence, schedule orchestration, execution, and reconciliation of loop files.

### Markdown Loop Files

Scheduled tasks can be defined as portable, human-readable Git-committable Markdown files in `.agents/loops/` at the project root, or alternatively in a user-scoped `~/.agents/loops` directory. Each loop file contains YAML frontmatter defining:

- `name`: task identifier (max 80 characters).
- `schedule`: a cron expression (in the loop file format) and optional timezone.
- `enabled`: boolean flag to activate or pause the task.
- `model`: AI model specification as `<providerID>/<modelID>`.
- `agent`: optional execution agent.
- The Markdown body as the prompt text.

The server parses these files, validates their content, and reconciles them with the persisted task list stored in the project config JSON. Loop file state such as `lastRunAt` or `lastStatus` is stored exclusively in the project-config storage. Changes to loop files (enable/disable toggle, deletion) require reconciliation to update persisted tasks accordingly [packages/web/server/lib/scheduled-tasks/loops.js:4-30](), [packages/web/server/lib/scheduled-tasks/DOCUMENTATION.md:97-135]().

### API Routes

The HTTP API endpoints allow CRUD operations on scheduled tasks and interaction with loop files, registered via `registerScheduledTaskRoutes`:

| Method | Path | Description |
|---|---|---|
| GET | `/api/projects/:projectId/scheduled-tasks` | List all scheduled tasks for a project, syncing loop files first. |
| PATCH | `/api/projects/:projectId/scheduled-tasks/:taskId/loop-file` | Toggle `enabled` state on a loop file task. |
| DELETE | `/api/projects/:projectId/scheduled-tasks/:taskId/loop-file` | Delete authoritative loop file to remove task. |
| POST | `/api/projects/:projectId/scheduled-tasks/:taskId/run` | Manually trigger immediate execution of a scheduled task. |

These routes tightly integrate with the scheduled-tasks service and runtime, and surface errors such as lock or validation failures clearly to clients [packages/web/server/lib/scheduled-tasks/routes.js:12-186](), [packages/web/server/lib/scheduled-tasks/service.js:10-152]().

---

### Runtime Execution Lifecycle

The core scheduled tasks runtime (`createScheduledTasksRuntime`) orchestrates task execution according to the schedule:

1.  **Occurrence Claiming**  
    In multi-instance setups (e.g., OpenChamber Desktop + CLI server), a cross-process `.json.lock` ensures only one instance executes a scheduled occurrence. This is done by atomically claiming the occurrence timestamp in the project config file under a write-lock. If lost, the claiming instance skips execution and re-arms the schedule based on the winner’s persisted `nextRunAt` [packages/web/server/lib/scheduled-tasks/DOCUMENTATION.md:12-73]().

2.  **Next Run Computation**  
    Using `computeNextRunAt`, the runtime determines the next occurrence timestamp based on the schedule type (daily, weekly, once, or cron) and the task's timezone. This computation accounts for time-slack and expired occurrences [packages/web/server/lib/scheduled-tasks/runtime.js:124-230]().

3.  **Command Parsing**  
    For prompts starting with a slash (`/`), `parseScheduledCommandPrompt` extracts the command and arguments. It supports argument substitution in goals to support command-mode automation [packages/web/server/lib/scheduled-tasks/runtime.js:75-96]().

4.  **Session Creation and Execution**  
    The runtime creates a new session for the project with the configured agent/model/prompt. If the task has goal automation enabled, a `SessionGoal` is generated and associated. The command prompt may expand arguments into goal objectives [packages/web/server/lib/scheduled-tasks/runtime.js:5-6, 98-122]().

5.  **Status and Metrics Tracking**  
    After execution, the runtime updates the task state (`lastStatus`, `lastRunAt`, `lastDurationMs`, `lastSessionId`) persistently via the project config subsystem. Failures to write status are retried once and surfaced as warnings but do not block state transitions or retries [packages/web/server/lib/projects/project-config.js:120-195](), [packages/web/server/lib/scheduled-tasks/DOCUMENTATION.md:112-130]().

---

```mermaid
sequenceDiagram
    participant L as "loops.js (Loop Files)"
    participant R as "routes.js (API)"
    participant RT as "runtime.js (Scheduler)"
    participant PC as "project-config.js (Persistence)"

    Note over L,PC: Loop reconciliation updates task list persistently

    L->>PC: reconcileLoopTasks(projectId, discoveredLoops)
    R->>RT: runNow(projectId, taskId) (manual execution)
    RT->>RT: computeNextRunAt(task, now)
    RT->>PC: acquireProjectFileLock & claimOccurrence(nextRunAt)
    RT->>PC: updateTaskState(lastStatus, nextRunAt, lastRunAt, sessionId)
    RT->>RT: createOpencodeClient() & executePrompt()
    RT->>RT: emit execution events (success, error)
```
**Title:** "Scheduled Tasks Execution Data Flow"  
Sources:  
- [packages/web/server/lib/scheduled-tasks/DOCUMENTATION.md:12-73]()  
- [packages/web/server/lib/scheduled-tasks/runtime.js:124-230]()  
- [packages/web/server/lib/projects/project-config.js:120-195]()  

---

## Schedule Types

OpenChamber’s scheduled tasks support diverse scheduling types, defined via the `schedule.kind` and detailed in `computeNextRunAt`:

| Schedule Kind | Description | Implementation Details |
|---|---|---|
| **Once** | Executes a single time at a specified date/time | Uses `DateTime.fromFormat` to parse `date` and `time` in the task timezone; past occurrences return `null`. [packages/web/server/lib/scheduled-tasks/runtime.js:195-215]() |
| **Daily** | Runs every day at one or more HH:mm times | Finds earliest time > current + slack among `schedule.times` or `schedule.time`. [packages/web/server/lib/scheduled-tasks/runtime.js:143-163]() |
| **Weekly** | Runs on specified weekdays (0=Sunday..6=Saturday) at times | Matches weekdays with times, scans up to 14 days ahead. [packages/web/server/lib/scheduled-tasks/runtime.js:165-193]() |
| **Cron** | Standard crontab expression in specified timezone | Uses `cron-parser` to compute next run occurrence. [packages/web/server/lib/scheduled-tasks/runtime.js:217-227]() |

Note that the portable Markdown loop file format only supports `cron` (expressed as a cron string in frontmatter). The UI supports the richer schedule kinds (`once`, `daily`, `weekly`) directly in the JSON API [packages/web/server/lib/scheduled-tasks/DOCUMENTATION.md:110-130]().

---

## Project Config Storage and Concurrency

Scheduled task metadata and runtime state live inside per-user project config JSON files in the OpenChamber project storage directory (~/.config/openchamber/projects). This file aggregates scheduled tasks along with other project settings [packages/web/server/lib/projects/project-config.js:13-195]().

Concurrency and cross-instance coordination mechanisms include:

-   File-based write locks (`.json.lock`) serialize mutation access when multiple server instances share the project config files.
-   An atomic claim of each scheduled occurrence uses `lastScheduledFor` to prevent duplicated execution.
-   Schedule rearming guarantees eventual consistency despite errors or race conditions.
-   Writes preserve unknown or unrelated keys, maintaining compatibility with other project config features [packages/web/server/lib/scheduled-tasks/DOCUMENTATION.md:19-65]().

---

## Integration with Session Creation

Each scheduled task run corresponds to the creation of a new AI session with the OpenCode backend:

-   The runtime translates scheduled task details into session creation requests using the `@opencode-ai/sdk` client.
-   Prompt text and optional agent/select model configure the AI session.
-   Goal-engine automation can be enabled, creating a `SessionGoal` entity for pursuit to session completion.
-   Task state is updated from execution results, including success, failure, and last session ID.
-   Manual run buttons return detailed status to the user, including concurrency errors or skipped tasks [packages/web/server/lib/scheduled-tasks/runtime.js:5-122](), [packages/web/server/lib/scheduled-tasks/service.js:143-150]().

---

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User: Configure Scheduled Tasks"]
        LoopFile[".agents/loops/*.md Loop Files"]
        UI["ScheduledTasksDialog & Editor"]
    end

    subgraph "Code Entity Space"
        Service["scheduledTaskService (service.js)"]
        Runtime["scheduledTasksRuntime (runtime.js)"]
        Routes["routes.js API handlers"]
        ProjectConfig["project-config.js Storage"]
        OpenCodeClient["@opencode-ai/sdk client"]
    end

    User --> UI
    LoopFile -. Parses YAML frontmatter .-> Service
    UI --> Routes
    Routes --> Service
    Service --> Runtime
    Runtime --> ProjectConfig
    Runtime --> OpenCodeClient
    Service --> ProjectConfig
    Routes --> ProjectConfig
```
**Title:** "Scheduled Tasks Integration: Natural Language and Code Entities"  
Sources:  
- [packages/web/server/lib/scheduled-tasks/service.js:10-152]()  
- [packages/web/server/lib/scheduled-tasks/runtime.js:1-130]()  
- [packages/web/server/lib/scheduled-tasks/routes.js:10-186]()  
- [packages/web/server/lib/projects/project-config.js:10-195]()  

---

# Summary

The OpenChamber scheduled tasks subsystem automates session creation on a flexible schedule, enabling project-level, server-managed automation that supports a range of schedule types, both UI and file configured. The subsystem combines:

-   **User-friendly UI dialogs** for task listing and editing with clear schedule and status displays.
-   **Portable Markdown loop files** for Git-syncable definitions authoritative at the file-level.
-   **A robust Node.js server runtime** that manages execution queues, concurrency, claiming, and status persistence.
-   **Fine-grained APIs and project config storage** that insulate tasks from other project metadata.
-   **Integration with the OpenCode AI backend** for session creation with prompt and agent execution.

Together, this allows OpenChamber users to define periodic or event-driven AI workflows that run consistently across local server instances with full transparency and control.

---

Sources:  
- [packages/web/server/lib/scheduled-tasks/DOCUMENTATION.md:1-130]()  
- [packages/web/server/lib/scheduled-tasks/runtime.js:1-230]()  
- [packages/web/server/lib/scheduled-tasks/service.js:10-152]()  
- [packages/web/server/lib/scheduled-tasks/routes.js:10-186]()  
- [packages/web/server/lib/scheduled-tasks/loops.js:4-30]()  
- [packages/web/server/lib/projects/project-config.js:10-195]()

---

# Page: GitHub and Linear Integrations

# GitHub and Linear Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/assets/provider-logos/claude-code.svg](packages/ui/src/assets/provider-logos/claude-code.svg)
- [packages/ui/src/components/chat/message/parts/toolPresentation.tsx](packages/ui/src/components/chat/message/parts/toolPresentation.tsx)
- [packages/ui/src/components/sections/integrations/IntegrationsPage.tsx](packages/ui/src/components/sections/integrations/IntegrationsPage.tsx)
- [packages/ui/src/components/sections/integrations/ThirdPartyIntegrationsSection.tsx](packages/ui/src/components/sections/integrations/ThirdPartyIntegrationsSection.tsx)
- [packages/ui/src/components/sections/integrations/thirdPartyPlugins.test.ts](packages/ui/src/components/sections/integrations/thirdPartyPlugins.test.ts)
- [packages/ui/src/components/sections/integrations/thirdPartyPlugins.ts](packages/ui/src/components/sections/integrations/thirdPartyPlugins.ts)
- [packages/ui/src/components/ui/ProviderLogo.tsx](packages/ui/src/components/ui/ProviderLogo.tsx)
- [packages/ui/src/components/ui/providerLogoFallback.test.ts](packages/ui/src/components/ui/providerLogoFallback.test.ts)
- [packages/ui/src/components/ui/providerLogoFallback.ts](packages/ui/src/components/ui/providerLogoFallback.ts)
- [packages/ui/src/components/views/git/PullRequestSection.tsx](packages/ui/src/components/views/git/PullRequestSection.tsx)
- [packages/ui/src/lib/i18n/messages/third-party-integrations.i18n.test.ts](packages/ui/src/lib/i18n/messages/third-party-integrations.i18n.test.ts)
- [packages/ui/src/lib/i18n/messages/third-party-integrations.i18n.ts](packages/ui/src/lib/i18n/messages/third-party-integrations.i18n.ts)
- [packages/ui/src/lib/settings/search.test.ts](packages/ui/src/lib/settings/search.test.ts)
- [packages/ui/src/lib/trackedItems/model.ts](packages/ui/src/lib/trackedItems/model.ts)
- [packages/ui/src/stores/useGitHubPrStatusStore.test.ts](packages/ui/src/stores/useGitHubPrStatusStore.test.ts)
- [packages/ui/src/stores/useGitHubPrStatusStore.ts](packages/ui/src/stores/useGitHubPrStatusStore.ts)
- [packages/web/server/lib/github/DOCUMENTATION.md](packages/web/server/lib/github/DOCUMENTATION.md)
- [packages/web/server/lib/github/auth.js](packages/web/server/lib/github/auth.js)
- [packages/web/server/lib/github/auth.test.js](packages/web/server/lib/github/auth.test.js)
- [packages/web/server/lib/github/index.js](packages/web/server/lib/github/index.js)
- [packages/web/server/lib/github/octokit.js](packages/web/server/lib/github/octokit.js)
- [packages/web/server/lib/github/octokit.test.js](packages/web/server/lib/github/octokit.test.js)
- [packages/web/server/lib/github/pr-status.js](packages/web/server/lib/github/pr-status.js)
- [packages/web/server/lib/github/pr-status.test.js](packages/web/server/lib/github/pr-status.test.js)
- [packages/web/server/lib/github/pr-summaries.js](packages/web/server/lib/github/pr-summaries.js)
- [packages/web/server/lib/github/pr-summaries.test.js](packages/web/server/lib/github/pr-summaries.test.js)
- [packages/web/server/lib/github/rate-limit.js](packages/web/server/lib/github/rate-limit.js)
- [packages/web/server/lib/github/routes.auth.test.js](packages/web/server/lib/github/routes.auth.test.js)
- [packages/web/server/lib/github/routes.js](packages/web/server/lib/github/routes.js)
- [packages/web/server/lib/github/routes.mutations.test.js](packages/web/server/lib/github/routes.mutations.test.js)
- [packages/web/server/lib/github/routes.test.js](packages/web/server/lib/github/routes.test.js)
- [packages/web/server/lib/source-control/auth-storage.js](packages/web/server/lib/source-control/auth-storage.js)
- [packages/web/server/lib/source-control/auth-storage.test.js](packages/web/server/lib/source-control/auth-storage.test.js)
- [scripts/generate-icon-sprite.mjs](scripts/generate-icon-sprite.mjs)

</details>



This page documents the third-party integrations subsystem in OpenChamber, covering GitHub authentication, Octokit instance management, rate-limiting handlers, pull request (PR) status server modules, the `useGitHubPrStatusStore` polling store, GitHub issue/PR picker dialogs, Linear OAuth authentication via `useLinearAuthStore`, the `LinearIssuesView` component, issue-to-session flow orchestration with progress reporting, and the Integrations settings page hosting GitHub, Linear, Claude Code, Command Code, and Cursor plugin management.

---

## 1. GitHub Authentication and Server Infrastructure

OpenChamber’s GitHub integration combines a secure server-side API proxy with a client-side Zustand store that orchestrates authentication state, token management, and API client provisioning.

- **Server-side Authentication** (`packages/web/server/lib/github/auth.js`)
  Handles OAuth device flow login, token refreshing, GitHub CLI token detection, and persistent login state for GitHub accounts [packages/web/server/lib/github/DOCUMENTATION.md:25-37]().

- **Octokit Client Management** (`packages/web/server/lib/github/octokit.js`)
  Provides authenticated `Octokit` instances configured with user tokens, per-request timeouts (`OCTOKIT_REQUEST_TIMEOUT_MS`), and ETag-based conditional fetch caching (`createConditionalFetch`) [packages/web/server/lib/github/octokit.js:17-83](). It supports multi-host resolution for GitHub Enterprise and `github.com` [packages/web/server/lib/github/DOCUMENTATION.md:43-46]().

- **Rate Limit and Backoff Handling** (`packages/web/server/lib/github/rate-limit.js`)
  Observes GitHub rate limit and secondary rate limit headers to track usage, log diagnostics, and apply backoff throttling to avoid request failures and API suspension [packages/web/server/lib/github/rate-limit.js:1-60]().

- **Client-side Authentication Store** (`useGitHubAuthStore.ts`)
  The UI state store tracks connection status, user data, and triggers authentication flows, syncing with the server state as users connect/disconnect accounts.

```mermaid
graph TD
  ClientStore["useGitHubAuthStore.ts"] -->|REST /api/github/auth/*| ServerRoutes["github/routes.js"]
  ServerRoutes --> AuthLib["github/auth.js"]
  AuthLib --> Octokit["createOctokit() in github/octokit.js"]
  Octokit --> RateLimit["github/rate-limit.js"]
  RateLimit -->|REST API Calls| GitHubAPI["GitHub REST API"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: GitHub Authentication and API Routing Architecture*

**Sources**:
- `packages/web/server/lib/github/DOCUMENTATION.md:25-46`()
- `packages/web/server/lib/github/octokit.js:17-83`()
- `packages/web/server/lib/github/rate-limit.js:1-60`()

---

## 2. Pull Request Status Subsystem and `useGitHubPrStatusStore`

This subsystem tracks GitHub pull request states and associated CI check runs, providing live feedback on PR mergeability within OpenChamber UI.

### Server-Side PR Status Resolver

- Implemented in `packages/web/server/lib/github/pr-status.js`, it polls GitHub for PR and check run states in the context of local git worktrees [packages/web/server/lib/github/DOCUMENTATION.md:16]().
- Uses internal caching for repository metadata such as default branches, and deduplication of check runs [packages/web/server/lib/github/pr-status.js:17-20]().
- Supports rate limit awareness and secondary rate limit backoff [packages/web/server/lib/github/pr-status.js:4]().

### REST API Routes

- In `packages/web/server/lib/github/routes.js`, canonical `/api/source-control/github/*` resources serve aggregated PR status data with caching and timeout guards (`PR_STATUS_RESOLVE_TIMEOUT_MS`) [packages/web/server/lib/github/DOCUMENTATION.md:11]().
- Additional routes manage PR context, issues, and repository upstream discovery [packages/web/server/lib/github/routes.js:27-37]().

### Client-Side Zustand Store: `useGitHubPrStatusStore`

- Manages state entries keyed by a composite of runtime, directory, branch, and remote name via `getGitHubPrStatusKey()` and `getSourceControlStatusKey()` [packages/ui/src/stores/useGitHubPrStatusStore.ts:92-93,182-185]().
- Controls polling with a concurrency limit (`PR_STATUS_REFRESH_CONCURRENCY = 4`) to avoid overwhelming network connections [packages/ui/src/stores/useGitHubPrStatusStore.ts:27-28]().
- Implements watch/unwatch patterns for UI components to subscribe to PR status updates [packages/ui/src/stores/useGitHubPrStatusStore.ts:194]().
- Uses throttling and stale request rejection to maintain fresh and efficient data updates [packages/ui/src/stores/useGitHubPrStatusStore.ts:25-32]().

```mermaid
graph TD
  UIComponent["PullRequestSection.tsx"] -->|Refresh/watch calls| PrStore["useGitHubPrStatusStore.ts"]
  PrStore -->|Acquire network slot max 4 concurrent| NetworkGate["mapWithConcurrency()"]
  NetworkGate -->|GET /api/source-control/github/change-request-status| ExpressRoute["github/routes.js"]
  ExpressRoute --> PrStatusLib["pr-status.js"]
  PrStatusLib -->|Deduplicate & aggregate check runs| GitHubAPI["GitHub REST API"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Pull Request Status Polling and Concurrency Pipeline*

**Sources**:
- `packages/ui/src/stores/useGitHubPrStatusStore.ts:25-194`()
- `packages/web/server/lib/github/pr-status.js:1-20`()
- `packages/web/server/lib/github/DOCUMENTATION.md:11-16`()
- `packages/web/server/lib/github/routes.js:27-37`()
- `packages/ui/src/components/views/git/PullRequestSection.tsx:28-30`()
- `packages/ui/src/stores/useGitHubPrStatusStore.test.ts:1-186`()

---

## 3. GitHub Issue and Pull Request Picker Dialogs with Worktree Integration

OpenChamber offers rich UI dialogs to bootstrap coding sessions from GitHub issues and PRs, integrating tightly with git worktrees for contextual development.

### GitHub Issue Picker

- Enables search by text or direct issue ID/URL.
- Displays issue summaries and metadata.
- Upon selection, issues can be linked to new worktree branches and sessions via `linkCreatedChangeRequestToCurrentSession()` [packages/ui/src/components/views/git/PullRequestSection.tsx:68-83]().

### GitHub Pull Request Picker

- Available via `BranchPullRequestPreview` and integrated into `PullRequestSection.tsx`.
- Supports direct input of PR numbers or search.
- Allows including diffs and detailed PR metadata in new sessions.

### Worktree Creation and Branch Setup

- Handled by dialog components and utility functions, which manage:
  - Branch name normalization and validation [packages/ui/src/components/views/git/PullRequestSection.tsx:137-161]().
  - Upstream remote determination for PR forks versus existing branches.
  - Creation of new git worktrees with defaults for integration.
- Worktree setup includes waiting for bootstrap and optionally creating attached sessions.

```mermaid
graph TD
  User["User"] --> PickerDialog["GitHubIssuePickerDialog or PullRequestSection.tsx"]
  PickerDialog --> RuntimeAPIs["Runtime API: sourceControl.changeRequestStatus"]
  PickerDialog --> Selection["User selects issue/PR"]
  Selection --> WorktreeDialog["NewWorktreeDialog"]
  WorktreeDialog --> WorktreeConfig["resolvePrWorktreeConfig()"]
  WorktreeDialog --> GitRemotes["Local and remote git branches"]
  WorktreeDialog --> WorktreeCreation["createWorktreeWithDefaults()"]
  WorktreeCreation --> Session["OpenChamber Session Initialization"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 3: GitHub Issue/PR to Worktree and Session Creation Flow*

**Sources**:
- `packages/ui/src/components/views/git/PullRequestSection.tsx:25-83,137-161`()

---

## 4. Linear Integration: OAuth, Issue Views, and Issue-to-Session Flow

OpenChamber integrates with the Linear issue tracking platform to support issue selection and session linkage.

### OAuth Authentication Store: `useLinearAuthStore`

- Manages OAuth tokens, selected workspace, and filtered teams.
- Clears authentication state on runtime environment resets to prevent stale credentials.

### LinearIssuesView Component

- UI component to browse Linear issues filtering by team and status.
- Hooks into authenticated workspace context.

### Linear Issue Picker and Session Flow

- `LinearIssuePickerDialog.tsx` provides UI to pick Linear issues for new session bootstrapping with branch/worktree creation.
- Session progress is reported back to Linear through the API call `postLinearSessionStarted()` after worktree and session initialization [packages/web/server/lib/linear/issues.js:1-100]().

```mermaid
graph TD
  LinearAuthStore["useLinearAuthStore"] --> WorkspaceState["Workspace & OAuth State"]
  WorkspaceState --> LinearIssuesView["LinearIssuesView.tsx"]
  User --> LinearIssuePicker["LinearIssuePickerDialog.tsx"]
  LinearIssuePicker --> WorkspaceState
  LinearIssuePicker --> WorktreeDialog["NewWorktreeDialog.tsx"]
  WorktreeDialog --> LinearProgressAPI["postLinearSessionStarted()"]
  LinearProgressAPI --> LinearAPI["Linear REST API"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 4: Linear OAuth, Issue Picker, and Session Progress Reporting Flow*

**Sources**:
- `packages/web/server/lib/linear/issues.js:1-100`()

---

## 5. Integrations Settings Page: Managing GitHub, Linear, and External Code Assistants

The **Integrations** settings page (`IntegrationsPage.tsx`) centralizes management and configuration of third-party services and AI code assistants [packages/ui/src/components/sections/integrations/IntegrationsPage.tsx:1-58]().

- Provides GitHub and Linear account connection status and token management features [packages/ui/src/components/sections/integrations/IntegrationsPage.tsx:22-24]().
- Hosts configuration management via `ThirdPartyIntegrationsSection.tsx` for:
  - **Claude Code** — plugin specifications (`@openchamber/opencode-claude`) and CLI subscription setup [packages/ui/src/lib/i18n/messages/third-party-integrations.i18n.ts:30-31]().
  - **Command Code** — command integration assets and shortcuts [packages/ui/src/assets/provider-logos/command-code.svg:1-1]().
  - **Cursor Plugin** — external IDE plugin installation and update tracking.
- Enables connect, disconnect, install, update, and refresh workflows with restart verification (`requiresRestart`) [packages/ui/src/components/sections/integrations/ThirdPartyIntegrationsSection.tsx:45-46,148-178]().

```mermaid
graph TD
  IntegrationsPage["IntegrationsPage.tsx"] --> SettingsLayout["SettingsPageLayout"]
  IntegrationsPage --> FirstPartySection["SettingsSection First-Party"]
  FirstPartySection --> GitHubIntegration["GitHubIntegration"]
  FirstPartySection --> GitLabSettings["GitLabSettings"]
  FirstPartySection --> LinearSettings["LinearSettings"]
  IntegrationsPage --> ThirdPartySection["ThirdPartyIntegrationsSection.tsx"]
  ThirdPartySection --> ClaudeCode["IntegrationCatalogCard Claude Code"]
  ThirdPartySection --> CommandCode["IntegrationCatalogCard Command Code"]
  ThirdPartySection --> CursorPlugin["IntegrationCatalogCard Cursor Plugin"]

  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 5: Integrations Settings Page Structure*

**Sources**:
- `packages/ui/src/components/sections/integrations/ThirdPartyIntegrationsSection.tsx:45-178`()
- `packages/ui/src/components/sections/integrations/IntegrationsPage.tsx:1-58`()
- `packages/ui/src/lib/i18n/messages/third-party-integrations.i18n.ts:30-31`()
- `packages/ui/src/assets/provider-logos/command-code.svg:1-1`()
- `packages/ui/src/lib/settings/search.test.ts:31-43`()

---

## Summary Table of Key Modules and Stores

| Integration Area | Key Module / Component | Description |
|---|---|---|
| GitHub Auth & API | `packages/web/server/lib/github/auth.js`, `octokit.js` | Server-side OAuth and Octokit client management |
| GitHub Rate Limits | `packages/web/server/lib/github/rate-limit.js` | Rate limit detection and backoff |
| GitHub Auth Store (Client) | `useGitHubAuthStore.ts` | Client Zustand store for auth status |
| PR Status Server | `packages/web/server/lib/github/pr-status.js` | Server-side PR state resolver and caching |
| PR Status Store (Client) | `useGitHubPrStatusStore.ts` | Client polling store with concurrency control |
| GitHub Issue/PR Picker UI | `PullRequestSection.tsx`, `BranchPullRequestPreview` | UI components for selecting issues/PRs |
| Worktree Integration | `NewWorktreeDialog.tsx` | Worktree creation and validation logic, PR branch resolution |
| Linear OAuth Store | `useLinearAuthStore.ts` | Linear OAuth and workspace store |
| Linear Issues View | `LinearIssuesView.tsx` | Displays Linear issues with filtering |
| Session Progress Reporting | `postLinearSessionStarted` | API to report Linear session start |
| Integrations Settings Page | `IntegrationsPage.tsx`, `ThirdPartyIntegrationsSection.tsx` | Central page controlling third-party connectors and assistant plugins |

**Sources Summary:**
- `packages/ui/src/stores/useGitHubPrStatusStore.ts`
- `packages/ui/src/stores/useGitHubPrStatusStore.test.ts`
- `packages/ui/src/components/views/git/PullRequestSection.tsx`
- `packages/ui/src/components/sections/integrations/ThirdPartyIntegrationsSection.tsx`
- `packages/ui/src/components/sections/integrations/IntegrationsPage.tsx`
- `packages/ui/src/lib/i18n/messages/third-party-integrations.i18n.ts`
- `packages/ui/src/lib/settings/search.test.ts`
- `packages/ui/src/assets/provider-logos/command-code.svg`
- `packages/web/server/lib/github/pr-status.js`
- `packages/web/server/lib/github/DOCUMENTATION.md`
- `packages/web/server/lib/github/octokit.js`
- `packages/web/server/lib/github/rate-limit.js`
- `packages/web/server/lib/github/routes.js`
- `packages/web/server/lib/linear/issues.js`

---

# Page: Guest Extensions and the OpenChamber SDK

# Guest Extensions and the OpenChamber SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/sdk/DOCUMENTATION.md](packages/sdk/DOCUMENTATION.md)
- [packages/sdk/examples/browser-provider-stub/panel/main.js](packages/sdk/examples/browser-provider-stub/panel/main.js)
- [packages/sdk/examples/checklist-editor/editor/main.js](packages/sdk/examples/checklist-editor/editor/main.js)
- [packages/sdk/examples/config-editor/panel/main.js](packages/sdk/examples/config-editor/panel/main.js)
- [packages/sdk/examples/git-graph-status/status/main.js](packages/sdk/examples/git-graph-status/status/main.js)
- [packages/sdk/examples/github-token/panel/main.js](packages/sdk/examples/github-token/panel/main.js)
- [packages/sdk/examples/hello-kit/panel/main.js](packages/sdk/examples/hello-kit/panel/main.js)
- [packages/sdk/examples/service-echo/panel/main.js](packages/sdk/examples/service-echo/panel/main.js)
- [packages/sdk/examples/tasks-demo/panel/attach.js](packages/sdk/examples/tasks-demo/panel/attach.js)
- [packages/sdk/examples/tasks-demo/panel/main.js](packages/sdk/examples/tasks-demo/panel/main.js)
- [packages/sdk/examples/tasks-demo/panel/page.js](packages/sdk/examples/tasks-demo/panel/page.js)
- [packages/ui/src/components/sections/extensions/extensionToasts.ts](packages/ui/src/components/sections/extensions/extensionToasts.ts)
- [packages/ui/src/lib/guests/files.test.ts](packages/ui/src/lib/guests/files.test.ts)
- [packages/ui/src/lib/guests/files.ts](packages/ui/src/lib/guests/files.ts)
- [packages/ui/src/lib/guests/updates.ts](packages/ui/src/lib/guests/updates.ts)
- [packages/web/server/lib/guests/DOCUMENTATION.md](packages/web/server/lib/guests/DOCUMENTATION.md)
- [packages/web/server/lib/guests/clone-network.test.js](packages/web/server/lib/guests/clone-network.test.js)
- [packages/web/server/lib/guests/clone.js](packages/web/server/lib/guests/clone.js)
- [packages/web/server/lib/guests/html-styles.js](packages/web/server/lib/guests/html-styles.js)
- [packages/web/server/lib/guests/html-styles.test.js](packages/web/server/lib/guests/html-styles.test.js)
- [packages/web/server/lib/guests/routes.js](packages/web/server/lib/guests/routes.js)
- [packages/web/server/lib/guests/updates.js](packages/web/server/lib/guests/updates.js)
- [packages/web/server/lib/guests/updates.test.js](packages/web/server/lib/guests/updates.test.js)

</details>



This page documents the **packages/sdk** within the OpenChamber repository, which implements the guest extension contract and SDK for integration with the OpenChamber host environments. It details the guest contract API, communication protocol envelopes, manifest parsing using Zod schemas, host-version and engine compatibility checks, guest services, UI drawing helpers, and the guest bundle build process.

Additionally, it covers the host-side components that embed and interact with guest extensions — including the `PluginPane` UI component, management of guest hosts, iframe URLs, the workspace bridge for host-guest communication, and the process for building built-in extensions (`scripts/build-builtin-extensions.mjs`).

---

## 1. Overview of the OpenChamber SDK Guest Contract

The OpenChamber SDK, exposed as the `@openchamber/sdk` package, establishes a structured contract and runtime environment between the host application and guest extensions loaded inside secure iframes. It supports:

- **Embedding Guests in iframes:** Guests run isolated in iframes and communicate asynchronously with the host.
- **Connection Layer:** Via `connectHost` function establishing a client-side iframe connection to the host.
- **Protocol Envelopes:** Typed envelopes for structured message passing.
- **Manifest Parsing:** Robust parsing of guest manifest files using Zod schemas for validation.
- **Version & Engine Checking:** Host side verifies guest manifest requirements against host runtime environment.
- **Guest Services & Surfaces:** Services for registering contributions, handling service requests, grants, and a loopback service for guest-host communication.
- **UI Helpers:** Drawing helpers to assist guests rendering UI surfaces.
- **Build Script:** `openchamber-guest-bundle` script compiles guest sources into a distributable bundle with optimized loading.

### Guest Contract Entrypoint: `@openchamber/sdk`

The `packages/sdk` exposes an API to guest developers:

- **`connectHost(iframe: HTMLIFrameElement): GuestConnection`** — Initializes and manages the client-side connection to the host environment using an iframe. [packages/sdk/src/host.ts:15]()
- **Protocol Envelope Types** — Standardized types and serialization for host-guest message envelopes. [packages/sdk/src/protocol.ts:1-1]()
- **Manifest Validators** — Zod schemas to parse and validate manifest files describing guest extension capabilities and requirements. [packages/sdk/src/index.ts:1-1]()
- **Engines Check** — Logic to assert host compatibility with guest-required versions and engines (Node, browser). [packages/sdk/src/host-version.ts:1-1]()

This package is imported by guests to bootstrap their iframe-host communication and register themselves dynamically.

Sources: `packages/sdk/DOCUMENTATION.md`(), `packages/sdk/src/host.ts`(), `packages/sdk/src/protocol.ts`(), `packages/sdk/src/index.ts`(), `packages/sdk/src/host-version.ts`()

---

## 2. Communication Layer: Host-Guest Connection and Protocol Envelopes

Guest extensions run inside an iframe and communicate through a message-based protocol using "envelopes" that wrap all host-guest messages with structured metadata and payloads.

- The **`connectHost`** function takes an HTML iframe element and sets up a reliable communication channel using `postMessage` + event listeners. [packages/sdk/src/host.ts:15]()
- **Envelope Types:** Outgoing and incoming messages use envelopes, including:
  - `GuestHandshake`, `HostHandshake`
  - `GuestRequest`, `HostResponse`
  - `GuestNotification`, `HostNotification`

This system enforces type-safe dispatching and handling of messages between guest and host.

### Guest-Host Communication Flow

```mermaid
flowchart TD
  subgraph Guest_Iframe["Guest iframe"]
    direction TB
    ConnectHost["connectHost(iframe)"]
    GuestMessageSender["Guest Message Sender"]
    GuestMessageReceiver["Guest Message Receiver"]
  end

  subgraph Host_Application["Host Application"]
    direction TB
    HostMessageSender["Host Message Sender"]
    HostMessageReceiver["Host Message Receiver"]
    GuestHostsManager["GuestHosts Management"]
    WorkspaceBridge["WorkspaceBridge Messaging"]
  end

  ConnectHost --> GuestMessageSender
  GuestMessageSender -- "postMessage(GuestEnvelope)" --> HostMessageReceiver
  HostMessageReceiver --> GuestHostsManager
  GuestHostsManager --> WorkspaceBridge
  WorkspaceBridge --> HostMessageSender
  HostMessageSender -- "postMessage(HostEnvelope)" --> GuestMessageReceiver
  GuestMessageReceiver --> ConnectHost

  style Guest_Iframe fill:#f9f,stroke:#333,stroke-width:2px
  style Host_Application fill:#ccf,stroke:#333,stroke-width:2px
```

**Data Flow:**

1. Guest calls `connectHost` passing its iframe element. [packages/sdk/src/host.ts:15]()
2. The connection listens for `message` events, deserializing envelopes. [packages/sdk/src/host.ts:15]()
3. Guests send requests or notifications wrapped in envelopes. [packages/sdk/src/protocol.ts:1-1]()
4. Host handles messages via guest host management and workspace bridge.
5. Responses and notifications flow bi-directionally.

Sources: `packages/sdk/DOCUMENTATION.md`(), `packages/sdk/src/host.ts`(), `packages/sdk/src/protocol.ts`()

---

## 3. Guest Manifest Parsing and Validation with Zod

Guest extensions are described declaratively by a **manifest file**, typically JSON or JS object, which declares:

- Guest `id`, `version`, `title`, description
- Required host `engines` (OpenChamber host version constraints)
- Supported features and contributed services
- UI surfaces provided by the guest

The SDK includes robust parsers using **Zod schemas** validating the manifest keys precisely, ensuring correctness before the extension is loaded. [packages/sdk/DOCUMENTATION.md:7]()

Example manifest keys validated:

- `id: string`
- `version: string`
- `engines: { opencode: string }` with semver ranges
- `contributes: { services?: ServiceContribution[], surfaces?: SurfaceContribution[] }`

The host uses these schemas to validate the guest manifest before loading or activating the extension.

Sources: `packages/sdk/DOCUMENTATION.md`(), `packages/sdk/src/index.ts`()

---

## 4. Host-Version and Engine Compatibility Checking

Guests declare the host engine versions they require to function correctly. [packages/sdk/DOCUMENTATION.md:13]()

- The SDK provides utilities to check the host's current engine versions against those declared by the guest manifest. [packages/sdk/src/host-version.ts:1-1]()
- Engines currently supported:
  - `opencode` (the OpenChamber host version)
  - Potentially `node`, `chrome`, etc. (user agent or runtime specifics)
- Version ranges follow semver; host rejects guests incompatible with the current engine runtime.

This ensures that guests will not run on unsupported host versions and prevents runtime errors due to API mismatches.

Sources: `packages/sdk/DOCUMENTATION.md`(), `packages/sdk/src/host-version.ts`()

---

## 5. Guest Services and Surfaces

Guests offer and consume services via a defined services protocol:

- **`Contributes.service`** — Guests declare the services they provide. [packages/sdk/DOCUMENTATION.md:19]()
- **`serviceRequest`** — Guests invoke host or other guest services asynchronously via requests. [packages/sdk/DOCUMENTATION.md:19]()
- **`grants`** — Guests request permission grants scoped for their execution. [packages/sdk/DOCUMENTATION.md:19]()
- **`loopback`** — Loopback service enables guest-host RPC calls in both directions. [packages/sdk/DOCUMENTATION.md:19]()

Services enable extension APIs for UI, data access, commands, etc.

### UI Drawing Helpers

The SDK includes helpers for drawing and managing UI surfaces, which guests can use to render consistent controls or panels within the host. These helpers are found under `@openchamber/sdk/ui`. [packages/sdk/DOCUMENTATION.md:7, 22]()

Sources: `packages/sdk/DOCUMENTATION.md`(), `packages/sdk/src/ui/DOCUMENTATION.md`()

---

## 6. Building Guest Bundles: `openchamber-guest-bundle` Script

Guests are built and bundled with a custom build script:

- `scripts/bundle-guest.ts` is the official IIFE build, exposed as the `openchamber-guest-bundle` bin. [packages/sdk/DOCUMENTATION.md:16]()
- `scripts/build-builtin-extensions.mjs` runs the build pipeline generating the built-in guest extensions. [scripts/build-builtin-extensions.mjs:1-1]()
- The guest source is compiled to minimize footprint and prepared for iframe embedding.
- Bundles include all dependencies and communication runtime.

This build process supports bundling multiple built-in extensions distributed with OpenChamber. The `Dockerfile` explicitly builds the `packages/sdk` before the main web build, ensuring its availability. [Dockerfile:23]()

Sources: `packages/sdk/DOCUMENTATION.md`(), `scripts/build-builtin-extensions.mjs`(), `Dockerfile`()

---

## 7. Host-Side Guest Extension Infrastructure

The host application integrates guest extensions via:

### PluginPane

- React UI component (`packages/ui/src/components/layout/PluginPane.tsx`) [packages/ui/src/components/layout/PluginPane.tsx:1-1]()
- Embeds guest extension iframes inside tab/side panels.
- Coordinates lifecycle and UI activation of guests.

### GuestHosts Management

- `GuestHosts` represents the iframe containers hosting guest extensions.
- Manages multiple guests, iframe lifecycle, and communication proxying.
- Guest persistence is handled by `packages/web/server/lib/guests/persist.js`. [packages/web/server/lib/guests/persist.js:1-1]()

### Guest Frame URLs and `useGuestFrameUrl`

- Helpers compute iframe URLs for guest extensions.
- Support loading guests from builtin extensions or local dev URLs.

### Workspace Bridge

- `workspace` bridge connects guest extensions with host workspace data.
- Enables guests to access the current project, files, and services.

### Work Status Panel Extension Sections

The `WorkStatusPanel` in the UI can display sections contributed by extensions. [packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx:17]()
The visibility and order of these sections are managed by `useUIStore` and resolved by `resolveWorkStatusSectionOrder`. [packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx:77-81]()

### Host-Side Guest Extension Infrastructure

```mermaid
graph TD
  HostAppUI["Host Application UI"]
  PluginPane["PluginPane.tsx"]
  GuestHostsManager["GuestHosts (iframe management)"]
  GuestFrameURLs["Guest Frame URLs"]
  WorkspaceBridge["WorkspaceBridge"]
  GuestIframes["Guest Extension Iframes"]
  WorkStatusPanel["WorkStatusPanel.tsx"]
  WorkStatusExtensionSection["WorkStatusExtensionSection.tsx"]

  HostAppUI --> PluginPane
  PluginPane --> GuestHostsManager
  GuestHostsManager --> GuestFrameURLs
  GuestHostsManager --> GuestIframes
  GuestIframes <--> WorkspaceBridge
  HostAppUI --> WorkStatusPanel
  WorkStatusPanel --> WorkStatusExtensionSection
```

Sources: `packages/ui/src/components/layout/PluginPane.tsx`(), `packages/ui/src/lib/guests/useGuestFrameUrl.ts`(), `packages/web/server/lib/guests/persist.js`(), `packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx`(), `packages/ui/src/components/chat/work-status/sections.ts`()

---

## 8. Built-in Extensions: Scripts and Automation

The repository includes scripts to build and manage built-in guest extensions shipped with OpenChamber:

- **`scripts/build-builtin-extensions.mjs`** is the entry point building all built-in guest extensions using the SDK build pipeline. [scripts/build-builtin-extensions.mjs:1-1]()
- This automation bundles and places results in the correct host directory for loading.
- Supports easy updating and versioning of core guest extensions.

Sources: `scripts/build-builtin-extensions.mjs`()

---

# Summary Table

| Area | Description | Key Files/Objects |
|---|---|---|
| Guest SDK Entrypoint | Connect guests with host via iframe with `connectHost` and envelope messaging. | `packages/sdk/src/host.ts` |
| Protocol Envelopes | Defined message envelope types for host-guest communication. | `packages/sdk/src/protocol.ts` |
| Manifest Parsing | Zod schemas parsing and validating guest extension manifests. | `packages/sdk/src/index.ts` (exports schemas) |
| Engines Check | Verify host runtime version compatibility with guest manifest engines requirements. | `packages/sdk/src/host-version.ts` |
| Guest Services and Surfaces | Services declarations, service request APIs, permissions grants, and UI drawing helpers. | `packages/sdk/DOCUMENTATION.md` (mentions `GUEST_SERVICES.md`, `src/service-providers.ts`, `src/service-surface.ts`, `src/ui/`) |
| Guest Bundle Build | Build script for bundling guest extensions for deployment and host loading. | `scripts/bundle-guest.ts`, `scripts/build-builtin-extensions.mjs` |
| Host Plugin Infrastructure | Host side embedding with `PluginPane`, managing `GuestHosts`, guest iframe URLs, workspace bridge. | `packages/ui/src/components/layout/PluginPane.tsx`, `packages/web/server/lib/guests/persist.js`, `packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx` |
| Built-in Extensions Script | Automates building and packaging the built-in guest extension bundles. | `scripts/build-builtin-extensions.mjs` |

---

# Detailed Mermaid Diagrams Linking Natural Language Space to Code Entity Space

### Diagram 1: Guest SDK Core Components

```mermaid
graph TD
  SDK_PKG["packages/sdk"]
  SDK_ENTRY["@openchamber/sdk (src/index.ts)"]
  CONNECT_HOST["connectHost (src/host.ts)"]
  PROTOCOL_ENVELOPES["Protocol Envelopes (src/protocol.ts)"]
  MANIFEST_PARSING["Manifest Parsing (src/index.ts, src/parse.ts)"]
  HOST_VERSION_CHECK["Host Version Check (src/host-version.ts)"]
  GUEST_SERVICES["Guest Services (GUEST_SERVICES.md, src/service-providers.ts, src/service-surface.ts)"]
  UI_DRAWING_HELPERS["UI Drawing Helpers (src/ui/)"]
  GUEST_BUNDLE_SCRIPT["openchamber-guest-bundle (scripts/bundle-guest.ts)"]

  SDK_PKG --> SDK_ENTRY
  SDK_ENTRY --> CONNECT_HOST
  SDK_ENTRY --> PROTOCOL_ENVELOPES
  SDK_ENTRY --> MANIFEST_PARSING
  SDK_ENTRY --> HOST_VERSION_CHECK
  SDK_ENTRY --> GUEST_SERVICES
  SDK_ENTRY --> UI_DRAWING_HELPERS
  SDK_PKG --> GUEST_BUNDLE_SCRIPT
```
Sources: `packages/sdk/DOCUMENTATION.md`(), `packages/sdk/src/index.ts`(), `packages/sdk/src/host.ts`(), `packages/sdk/src/protocol.ts`(), `packages/sdk/src/parse.ts`(), `packages/sdk/src/host-version.ts`(), `packages/sdk/src/service-providers.ts`(), `packages/sdk/src/service-surface.ts`(), `packages/sdk/src/ui/`(), `scripts/bundle-guest.ts`()

### Diagram 2: Host Embedding Guest Extensions

```mermaid
graph TD
  HOST_APP_UI["Host Application UI"]
  PLUGIN_PANE["PluginPane.tsx (packages/ui/src/components/layout/PluginPane.tsx)"]
  GUEST_HOSTS_MGR["GuestHosts (iframe management)"]
  GUEST_FRAME_URLS["Guest Frame URLs (packages/ui/src/lib/guests/frame-url.ts)"]
  WORKSPACE_BRIDGE["WorkspaceBridge (host-guest comm)"]
  GUEST_IFRAMES["Guest Extension Iframes"]
  WORK_STATUS_PANEL["WorkStatusPanel.tsx (packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx)"]
  WORK_STATUS_EXT_SECTION["WorkStatusExtensionSection.tsx (packages/ui/src/components/chat/work-status/WorkStatusExtensionSection.tsx)"]
  BUILTIN_EXT_BUILD["scripts/build-builtin-extensions.mjs"]
  GUEST_PERSIST["Guest Persistence (packages/web/server/lib/guests/persist.js)"]

  HOST_APP_UI --> PLUGIN_PANE
  PLUGIN_PANE --> GUEST_HOSTS_MGR
  GUEST_HOSTS_MGR --> GUEST_FRAME_URLS
  GUEST_HOSTS_MGR --> GUEST_IFRAMES
  GUEST_IFRAMES <--> WORKSPACE_BRIDGE
  HOST_APP_UI --> WORK_STATUS_PANEL
  WORK_STATUS_PANEL --> WORK_STATUS_EXT_SECTION
  BUILTIN_EXT_BUILD --> GUEST_IFRAMES
  GUEST_HOSTS_MGR --> GUEST_PERSIST
```
Sources: `packages/ui/src/components/layout/PluginPane.tsx`(), `packages/ui/src/lib/guests/frame-url.ts`(), `packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx`(), `packages/ui/src/components/chat/work-status/WorkStatusExtensionSection.tsx`(), `scripts/build-builtin-extensions.mjs`(), `packages/web/server/lib/guests/persist.js`()

---

# Additional Notes

- The guest manifest validation and version compatibility checks are crucial to maintain security and interoperability.
- The iframe-based protocol ensures safe isolation of guest extensions while maintaining powerful communication.
- The `PluginPane` and `GuestHosts` abstractions in the host keep the architecture clean and extensible.
- The build scripts automate producing self-contained guest bundles for host deployment.
- The robust manifest parsing tries to follow OpenCode's latest standards to synchronize behavior between host and OpenCode V2 runtime.

---

# Sources

- `packages/sdk/DOCUMENTATION.md`()
- `packages/sdk/src/host.ts`()
- `packages/sdk/src/protocol.ts`()
- `packages/sdk/src/index.ts`()
- `packages/sdk/src/parse.ts`()
- `packages/sdk/src/host-version.ts`()
- `packages/sdk/src/service-providers.ts`()
- `packages/sdk/src/service-surface.ts`()
- `packages/sdk/src/ui/`()
- `scripts/bundle-guest.ts`()
- `scripts/build-builtin-extensions.mjs`()
- `packages/ui/src/components/layout/PluginPane.tsx`()
- `packages/ui/src/lib/guests/useGuestFrameUrl.ts`()
- `packages/ui/src/lib/guests/frame-url.ts`()
- `packages/web/server/lib/guests/persist.js`()
- `packages/ui/src/components/chat/work-status/WorkStatusPanel.tsx`()
- `packages/ui/src/components/chat/work-status/sections.ts`()
- `Dockerfile`()

---

This concludes the technical documentation for guest extensions and the OpenChamber SDK.

---

# Page: References, Source Board, and Trackers

# References, Source Board, and Trackers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ui/src/components/references/DOCUMENTATION.md](packages/ui/src/components/references/DOCUMENTATION.md)
- [packages/ui/src/components/references/ReferenceBrowser.tsx](packages/ui/src/components/references/ReferenceBrowser.tsx)
- [packages/ui/src/components/references/ReferencePreview.test.tsx](packages/ui/src/components/references/ReferencePreview.test.tsx)
- [packages/ui/src/components/references/ReferencePreview.tsx](packages/ui/src/components/references/ReferencePreview.tsx)
- [packages/ui/src/components/references/referenceCache.ts](packages/ui/src/components/references/referenceCache.ts)
- [packages/ui/src/components/references/referenceSources.ts](packages/ui/src/components/references/referenceSources.ts)
- [packages/ui/src/components/sourceBoard/SourceBoardActions.tsx](packages/ui/src/components/sourceBoard/SourceBoardActions.tsx)
- [packages/ui/src/components/sourceBoard/SourceBoardView.tsx](packages/ui/src/components/sourceBoard/SourceBoardView.tsx)
- [packages/ui/src/components/views/TrackerItemView.tsx](packages/ui/src/components/views/TrackerItemView.tsx)
- [packages/ui/src/lib/i18n/messages/source-board.i18n.ts](packages/ui/src/lib/i18n/messages/source-board.i18n.ts)
- [packages/ui/src/stores/useLinearAuthStore.test.ts](packages/ui/src/stores/useLinearAuthStore.test.ts)
- [packages/web/server/lib/provider-read-cache/index.js](packages/web/server/lib/provider-read-cache/index.js)
- [packages/web/server/lib/provider-read-cache/index.test.js](packages/web/server/lib/provider-read-cache/index.test.js)
- [packages/web/server/lib/tracked-items/service.js](packages/web/server/lib/tracked-items/service.js)
- [packages/web/server/lib/tracked-items/service.test.js](packages/web/server/lib/tracked-items/service.test.js)
- [packages/web/src/api/linear.ts](packages/web/src/api/linear.ts)
- [packages/web/src/api/source-control.ts](packages/web/src/api/source-control.ts)

</details>



This page documents OpenChamber's reference system, which handles GitHub, GitLab, and Linear issues and pull requests across the application. It covers the client-side caching and browsing components (`ReferenceBrowser`, `ReferencePreview`, `referenceSources`, `referenceCache`), the Source Board full-page view and action handlers (`SourceBoardView`), the individual Tracker tab view (`TrackerItemView`), and the server-side tracked-items polling and real-time push service (`tracked-items/service.js`) alongside source-control and Linear API clients.

---

## 1. Reference System Architecture

The reference system allows users to browse, search, preview, and attach GitHub issues/pull requests, GitLab issues/merge requests, and Linear issues within the chat composer or new worktree dialogs [packages/ui/src/components/references/DOCUMENTATION.md:1-10](). 

### Caching and Stale-While-Revalidate (`referenceCache.ts`)
Lists and individual entity details are managed through specialized stale-while-revalidate caches implemented in `referenceCache.ts` [packages/ui/src/components/references/referenceCache.ts:1-14]() and `referenceSources.ts` [packages/ui/src/components/references/referenceSources.ts:1-10](). 

- **Cache Keys**: Lists are cached per key `[runtime, account or Linear workspace, project, kind, filter, search text]` [packages/ui/src/components/references/DOCUMENTATION.md:41]().
- **Freshness**: Responses older than `FRESH_MS` (60,000 ms) are re-validated in the background while immediately returning cached values to UI consumers [packages/ui/src/components/references/referenceCache.ts:20](), [packages/ui/src/components/references/DOCUMENTATION.md:41]().
- **Error Handling**: Network failures on refresh preserve the previously cached list items and surface an inline error notification rather than collapsing the UI into an empty list state [packages/ui/src/components/references/DOCUMENTATION.md:42]().
- **Eviction**: `KeyedStore` manages a bounded collection of records (default limit of 40 for lists) where keys currently subscribed by active components are protected from eviction [packages/ui/src/components/references/referenceCache.ts:95-152]().

```mermaid
graph TD
    subgraph "Natural Language Space: Reference Request Pipeline"
        A["User Opens Reference Picker"] --> B["Check List Cache Key"]
        B --> C{"Cache Fresh < 60s?"}
        C -- "Yes" --> D["Return Cached List Instantly"]
        C -- "No" --> E["Fetch Page via API & Background Revalidate"]
    end
    subgraph "Code Entity Space"
        B --> F["createListCache(limit, now) in referenceCache.ts"]
        F --> G["KeyedStore.get(key) in referenceCache.ts"]
        E --> H["fetchGitHubReferences in github-references.ts"]
        E --> I["fetchGitLabReferencePage in gitlabReferences.ts"]
    end
    
    Sources: packages/ui/src/components/references/referenceCache.ts:1-176, packages/ui/src/components/references/referenceSources.ts:1-45
```

### Source Providers (`referenceSources.ts`)
The project's repository bindings determine whether GitHub or GitLab provider logic is invoked [packages/ui/src/components/references/referenceSources.ts:1-10](). If a repository context resolves to GitLab, items are formatted through `gitlabReferences.ts` yielding provider-neutral properties (`provider: 'gitlab'`) [packages/ui/src/components/references/DOCUMENTATION.md:29-37](). Linear issues are fetched via `linear.issuesList` matching status, assignee, and priority filters [packages/ui/src/components/references/DOCUMENTATION.md:45]().

### Browsing and Previewing (`ReferenceBrowser.tsx` & `ReferencePreview.tsx`)
- **`useReferenceBrowser.ts`**: Owns the browser state including active tabs, search query filtering, item highlighting, and keyboard navigation (Arrow keys, Ctrl+N/P) [packages/ui/src/components/references/DOCUMENTATION.md:15]().
- **`ReferenceBrowser.tsx`**: Renders provider tabs, search input fields, and asynchronous loading/error/empty states [packages/ui/src/components/references/DOCUMENTATION.md:16]().
- **`ReferencePreview.tsx`**: Renders detailed item metadata, description bodies via `SimpleMarkdownRenderer`, comment streams, checks summaries, and state indicator pills [packages/ui/src/components/references/ReferencePreview.tsx:1-145]().

Sources: [packages/ui/src/components/references/DOCUMENTATION.md:1-86](), [packages/ui/src/components/references/referenceCache.ts:1-176](), [packages/ui/src/components/references/referenceSources.ts:1-147](), [packages/ui/src/components/references/ReferencePreview.tsx:1-145]()

---

## 2. Source Board View and Actions

The Source Board is a full-page view layered over the chat workspace [packages/ui/src/components/sourceBoard/SourceBoardView.tsx:1-14]() that lists repository issues, pull requests, or Linear issues for the selected project [packages/ui/src/components/sourceBoard/SourceBoardView.tsx:1-14]().

### Layout and State Persistence (`SourceBoardView.tsx`)
- **Persistence**: Once mounted, the board stays in the DOM (hidden via CSS when closed) so that user scroll positions, search filters, and half-composed replies are preserved across toggles [packages/ui/src/components/sourceBoard/SourceBoardView.tsx:88-116]().
- **Responsive Layout**: Adapts between a desktop split-pane layout (list on the left, preview panel on the right) and a mobile single-column layout via `MobileSourceBoard` [packages/ui/src/components/sourceBoard/SourceBoardView.tsx:62-128]().

### Actions and Mutations (`SourceBoardActions.tsx`)
Users can perform direct lifecycle mutations on issues and pull requests:
- **Pull Requests**: Merge (supporting merge, squash, rebase strategies), mark ready for review, close, reopen [packages/ui/src/lib/i18n/messages/source-board.i18n.ts:32-78]().
- **Issues**: Close, reopen, modify labels (`SourceBoardLabels`), assign reviewers (`SourceBoardReviewers`), or post threaded comments (`SourceBoardReply`) [packages/ui/src/components/sourceBoard/SourceBoardView.tsx:47-53]().

```mermaid
graph TD
    subgraph "Natural Language Space: Source Board Interactions"
        A["User Clicks Merge Pull Request"] --> B["Trigger Merge Confirmation Dialog"]
        B --> C["Execute API Mutation Request"]
        C --> D["Show Success Toast and Invalidate Cache"]
    end
    subgraph "Code Entity Space"
        B --> E["SourceBoardActions.tsx"]
        C --> F["sourceControlApi.mergeChangeRequest in source-control.ts"]
        D --> G["revalidateReferences in referenceCache.ts"]
    end

    Sources: packages/ui/src/components/sourceBoard/SourceBoardView.tsx:1-129, packages/ui/src/lib/i18n/messages/source-board.i18n.ts:1-60
```

Sources: [packages/ui/src/components/sourceBoard/SourceBoardView.tsx:1-129](), [packages/ui/src/lib/i18n/messages/source-board.i18n.ts:1-60]()

---

## 3. Tracker Item View (`TrackerItemView.tsx`)

Individual issues or pull requests opened as persistent context panel tabs are rendered by `TrackerItemView` [packages/ui/src/components/views/TrackerItemView.tsx:51-80]().

- **Routing & Fallback**: Parses the tab URL via `trackerTargetOfUrl()` [packages/ui/src/components/views/TrackerItemView.tsx:62](). If the current project's repository cannot resolve the link, it falls back to opening the URL in an external browser and closing the tab [packages/ui/src/components/views/TrackerItemView.tsx:65-70]().
- **Repository and Linear Items**: Delegates rendering to `RepositoryTrackerItem` or `LinearTrackerItem`, wrapping a specialized `ReferencePreview` instance equipped with full mutation toolbars, comment threads, and real-time check run listeners [packages/ui/src/components/views/TrackerItemView.tsx:72-76]().

Sources: [packages/ui/src/components/views/TrackerItemView.tsx:1-80]()

---

## 4. Server-Side Tracked-Items Service and API Clients

To maintain up-to-date statuses (e.g., CI check states, open/closed lifecycle changes) without client-side polling storms, OpenChamber relies on a server-owned service [packages/web/server/lib/tracked-items/service.js:1-10]().

### Tracked Items Service (`tracked-items/service.js`)
- **Client Interest**: Connected clients register which items they are currently displaying (`service.setInterest(connectionId, items)`) and whether their window is visible (`service.setPresence(connectionId, isVisible)`) [packages/web/server/lib/tracked-items/service.test.js:41-79]().
- **Adaptive Cadence**: Polling intervals adapt dynamically based on item state:
  - Pending CI checks poll every 30 seconds (`PENDING_CHECKS_INTERVAL_MS`) [packages/web/server/lib/tracked-items/service.js:18]().
  - Open items poll every 60 seconds (`OPEN_CHANGE_INTERVAL_MS`) [packages/web/server/lib/tracked-items/service.js:17]().
  - Settled or merged items drop to a 5-minute interval (`SETTLED_INTERVAL_MS`) or stop entirely (`Number.POSITIVE_INFINITY`) [packages/web/server/lib/tracked-items/service.js:19](), [packages/web/server/lib/tracked-items/service.js:59]().
- **Batching & Pushing**: Groups requests by provider, remote instance, and auth account, enforcing batch limits (`BATCH_LIMIT`) [packages/web/server/lib/tracked-items/service.js:37-48](). Pushes delta updates to clients only when item properties actually change [packages/web/server/lib/tracked-items/service.js:7-8]().

```mermaid
graph TD
    subgraph "Natural Language Space: Live State Background Synchronization"
        A["Client Surface Mounts Item List"] --> B["Send Interest Set to Server via WebSocket"]
        B --> C["Server Evaluates Adaptive Polling Cadence"]
        C --> D["Batch API Request to GitHub / GitLab / Linear"]
        D --> E{"State Changed?"}
        E -- "Yes" --> F["Push State Delta Event to Client"]
        E -- "No" --> G["Keep Current State and Reschedule Timer"]
    end
    subgraph "Code Entity Space"
        B --> H["trackedItems/interest.ts useTrackedItems"]
        C --> I["refreshIntervalMs in tracked-items/service.js"]
        D --> J["createTrackedItemsService readers execution"]
        F --> K["send callback in tracked-items/service.js"]
    end

    Sources: packages/web/server/lib/tracked-items/service.js:1-175, packages/web/server/lib/tracked-items/service.test.js:1-133
```

### API Clients (`source-control.ts` & `linear.ts`)
- **`source-control.ts`**: Implements `SourceControlAPI` methods for querying repositories, listing GitHub/GitLab references, fetching pull request diff contexts, and executing mutations (merge, review, comment) [packages/web/src/api/source-control.ts:1-85]().
- **`linear.ts`**: Implements Linear integration clients handling OAuth authentication exchange, team mapping (`LinearMappingResult`), issue filtering, and workflow states [packages/web/src/api/linear.ts:1-60]().

Sources: [packages/web/server/lib/tracked-items/service.js:1-175](), [packages/web/server/lib/tracked-items/service.test.js:1-133](), [packages/web/src/api/source-control.ts:1-85](), [packages/web/src/api/linear.ts:1-60]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/clack-cli-patterns/SKILL.md](.agents/skills/clack-cli-patterns/SKILL.md)
- [.agents/skills/desktop-shell/SKILL.md](.agents/skills/desktop-shell/SKILL.md)
- [.agents/skills/drag-to-reorder/SKILL.md](.agents/skills/drag-to-reorder/SKILL.md)
- [.agents/skills/openchamber-change-discipline/SKILL.md](.agents/skills/openchamber-change-discipline/SKILL.md)
- [.agents/skills/performance-engineering/SKILL.md](.agents/skills/performance-engineering/SKILL.md)
- [.agents/skills/relay-transport/SKILL.md](.agents/skills/relay-transport/SKILL.md)
- [.agents/skills/settings-ui-patterns/SKILL.md](.agents/skills/settings-ui-patterns/SKILL.md)
- [.agents/skills/sync-state-invariants/SKILL.md](.agents/skills/sync-state-invariants/SKILL.md)
- [.agents/skills/theme-system/SKILL.md](.agents/skills/theme-system/SKILL.md)
- [.agents/skills/ui-api-decoupling/SKILL.md](.agents/skills/ui-api-decoupling/SKILL.md)
- [.agents/skills/update-changelog/SKILL.md](.agents/skills/update-changelog/SKILL.md)
- [.agents/skills/writing-for-agents/SKILL.md](.agents/skills/writing-for-agents/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [bun.lock](bun.lock)
- [changelog/index.json](changelog/index.json)
- [changelog/unreleased.md](changelog/unreleased.md)
- [package.json](package.json)
- [packages/electron/entry.mjs](packages/electron/entry.mjs)
- [packages/electron/package.json](packages/electron/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/src/components/chat/ModelControls.tsx](packages/ui/src/components/chat/ModelControls.tsx)
- [packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx](packages/ui/src/components/chat/ModelControls.variant.behavior.test.tsx)
- [packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx](packages/ui/src/components/chat/__tests__/issue-2903-subagent-status-line-only.test.tsx)
- [packages/ui/src/lib/browser/url.test.ts](packages/ui/src/lib/browser/url.test.ts)
- [packages/ui/src/lib/browser/url.ts](packages/ui/src/lib/browser/url.ts)
- [packages/ui/src/lib/opencode/client.test.ts](packages/ui/src/lib/opencode/client.test.ts)
- [packages/ui/src/lib/opencode/client.ts](packages/ui/src/lib/opencode/client.ts)
- [packages/ui/src/lib/opencode/events.test.ts](packages/ui/src/lib/opencode/events.test.ts)
- [packages/ui/src/lib/opencode/events.ts](packages/ui/src/lib/opencode/events.ts)
- [packages/ui/src/lib/sessionEvents.ts](packages/ui/src/lib/sessionEvents.ts)
- [packages/ui/src/stores/DOCUMENTATION.md](packages/ui/src/stores/DOCUMENTATION.md)
- [packages/ui/src/stores/useConfigStore.test.ts](packages/ui/src/stores/useConfigStore.test.ts)
- [packages/ui/src/stores/useConfigStore.ts](packages/ui/src/stores/useConfigStore.ts)
- [packages/ui/src/sync/DOCUMENTATION.md](packages/ui/src/sync/DOCUMENTATION.md)
- [packages/ui/src/sync/__tests__/issue-2039.test.ts](packages/ui/src/sync/__tests__/issue-2039.test.ts)
- [packages/ui/src/sync/__tests__/session-switch-resync.test.ts](packages/ui/src/sync/__tests__/session-switch-resync.test.ts)
- [packages/ui/src/sync/event-pipeline.test.ts](packages/ui/src/sync/event-pipeline.test.ts)
- [packages/ui/src/sync/event-pipeline.ts](packages/ui/src/sync/event-pipeline.ts)
- [packages/ui/src/sync/session-actions.test.ts](packages/ui/src/sync/session-actions.test.ts)
- [packages/ui/src/sync/session-actions.ts](packages/ui/src/sync/session-actions.ts)
- [packages/ui/src/sync/session-ui-store.test.js](packages/ui/src/sync/session-ui-store.test.js)
- [packages/ui/src/sync/session-ui-store.ts](packages/ui/src/sync/session-ui-store.ts)
- [packages/ui/src/sync/sync-context.tsx](packages/ui/src/sync/sync-context.tsx)
- [packages/vscode/CHANGELOG.md](packages/vscode/CHANGELOG.md)
- [packages/vscode/package.json](packages/vscode/package.json)
- [packages/web/package.json](packages/web/package.json)

</details>



This glossary defines technical terms, domain-specific jargon, abbreviations, and internal architectural concepts used throughout the OpenChamber codebase. It is designed to bridge natural language concepts used in the user interface and documentation to their exact code implementations across packages.

---

## Core Concepts

### OpenChamber  
The core client application for interacting with AI assistants, managing sessions, worktrees, and providing a rich interface for coding assistance. It supports multiple deployment targets: web, desktop (Electron), VSCode extension, and mobile (Capacitor-based). OpenChamber acts as a front-end and runtime manager, orchestrating communications with the OpenCode backend AI service.

- **Monorepo Structure:** Uses Bun.js for dependency and build management, hosting packages such as `web`, `ui`, `vscode`, `electron`, `mobile`, and `sdk` [package.json:1-15]().
- **Supporting Infrastructure:** Includes configuration and instructions under `.opencode/`, skills under `.agents/skills/`, and project agents under `.agents/`.
- **Code Pointers:**  
  - `packages/web/` – Web app server and client [packages/web/package.json:1-15]()  
  - `packages/ui/` – Shared UI React component library [packages/ui/package.json:1-15]()  
  - `AGENTS.md` – Root agent concept and usage guide [AGENTS.md:1-30]()  
  - `.agents/skills/` – Project skill library definitions [.agents/skills/desktop-shell/SKILL.md:1-20]()

Sources:  
- [package.json:1-15]()  
- [AGENTS.md:1-30]()  
- [.agents/skills/desktop-shell/SKILL.md:1-20]()

---

### OpenCode  
The backend AI runtime and service that handles AI models, skills, agents, and command execution. OpenCode exposes APIs and an SDK client used by OpenChamber for session management and model communication.

- **Communication:** Via the `opencodeClient` SDK wrapper, which manages outgoing requests and processes Server-Sent Events (SSE) streams for updates [packages/ui/src/sync/sync-context.tsx:5-15]().  
- **Capabilities:** Runs skills, agents, commands, and supports the Model Context Protocol (MCP).
- **Code Pointers:**  
  - `@opencode/client` – OpenCode API client wrapper [package.json:125-135]()
  - `CHANGELOG.md` – Documenting OpenCode runtime and protocol updates [CHANGELOG.md:1-60]()

Sources:  
- [package.json:125-135]()  
- [CHANGELOG.md:1-60]()  
- [packages/ui/src/sync/sync-context.tsx:5-15]()

---

### Session  
A persistent conversational context representing a back-and-forth chat with the AI assistant.

- **Structure:** Contains a chronological sequence of messages, user and assistant turns, tool calls, and metadata (e.g., project/worktree association) [packages/ui/src/sync/sync-context.tsx:90-110]().  
- **State Management:** Divided into UI-specific state managed by `useSessionUIStore` and synchronized backend state handled by event reducers and streaming stores [packages/ui/src/sync/session-ui-store.ts:1-15]().  
- **Features:** Supports session goals, subagents, prompt context additions, and multi-run groupings.  
- **Code Pointers:**  
  - Session UI state and actions: [packages/ui/src/sync/session-ui-store.ts:1-40]()
  - Session sync architecture: [packages/ui/src/sync/DOCUMENTATION.md:1-50]()

Sources:  
- [packages/ui/src/sync/session-ui-store.ts:1-40]()  
- [packages/ui/src/sync/DOCUMENTATION.md:1-50]()

---

### Message, Part, and Turn  
- **Message:** The fundamental unit exchanged in a session. It may contain plain text, metadata, or special parts [packages/ui/src/sync/session-actions.ts:5-15]().  
- **Part:** An atomic subdivision of a message such as `UserTextPart`, `AssistantTextPart`, `ReasoningPart`, and `ToolPart`. Parts enable rich rendering and interaction.  
- **Turn:** Groups a user message and the complete assistant response including reasoning, tool interactions, and outputs. Turns aid in message grouping and visualization.  
- **Implementation:** The `TurnGroupingContext` manages grouping logic while components like `MessageBody` and part-specific renderers provide UI presentation.  
- **Code Pointers:**  
  - Message handling: [packages/ui/src/sync/session-actions.ts:5-20]()

Sources:  
- [packages/ui/src/sync/session-actions.ts:5-20]()

---

### Agent and Subagent  
- **Agent:** A configured AI persona or assistant profile created via system instructions or user configuration (`.opencode/agent/`). Agents orchestrate tasks and dialogue behavior.  
- **Subagent:** A delegated execution thread spawned by an agent to handle specialized or long-running tasks (e.g., searching, code analysis). Subagents may have isolated sessions with inherited context.  
- **Management:** Agents and subagents appear in UI elements such as the Agent Manager and can run plugins or skills.  
- **Code Pointers:**   
  - Agent guide: `AGENTS.md` [AGENTS.md:1-30]()

Sources:  
- [AGENTS.md:1-30]()  

---

### Worktree  
A Git worktree is a parallel isolated working directory and Git branch. OpenChamber leverages Git worktrees to give AI agents independent sandboxes to make changes or test scenarios without affecting the user's main branch.

- **UI:** Supports dialogs for creating (`NewWorktreeDialog`) and managing worktrees (`BranchPickerDialog`).  
- **Session Association:** Sessions are often tied to a specific worktree.  
- **Git Integration:** Uses simple-git and custom utilities to maintain status, branch management, and session to worktree bindings.  
- **Code Pointers:**  
  - Worktree features in changelog [CHANGELOG.md:70-73]()

Sources:  
- [CHANGELOG.md:70-73]()

---

## Technical Jargon & Abbreviations

| Term                | Definition                                                                                          | Code Pointer                                          |
|---------------------|---------------------------------------------------------------------------------------------------|-------------------------------------------------------|
| **SSE**             | Server-Sent Events used as the core event streaming technology to push AI assistant responses and updates. | `useEventStream` [packages/ui/src/sync/sync-context.tsx:1-20]() |
| **MCP**             | Model Context Protocol, a standard to manage context shared between AI models and external tools or data sources. | Referenced in changelog implementation notes [CHANGELOG.md:110-115]()          |
| **PWA**             | Progressive Web App deployment configuration enabling web installation and offline support.            | `packages/web/package.json` [packages/web/package.json:100-105]()                           |
| **Capacitor**       | Cross-platform mobile runtime used to wrap OpenChamber for iOS and Android native deployments.         | `packages/ui/package.json` [packages/ui/package.json:15-25]()                            |
| **Small Model**     | A lightweight, auxiliary LLM primarily for tasks like session title generation, recap, and auditing.    | `Small model` in changelog [CHANGELOG.md:20-25]()                      |
| **Managed Tunnel / Quick Tunnel** | Cloudflare-based or custom remote tunnels used for securely exposing local OpenChamber instances externally. | Referenced in changelog notes [CHANGELOG.md:70-73]()                          |
| **OpenChamber Relay** | A private relay transport protocol enabling secure communication between mobile clients and desktop/server hosts. | Relay configuration [packages/web/package.json:15-20]() |
| **Pierre**          | A specialized code diff viewer component integrated with UI for displaying rich diff visualizations.    | `@pierre/diffs` [packages/ui/package.json:50-55]()         |
| **Context Surface Rail** | The sidebar UI panel managing navigation between different "context surfaces" like Chat, Git, Diff, Terminal, Diagram, etc. | `ContextPanelRail` [packages/ui/src/sync/sync-context.tsx:30-40]() |
| **Agent Control Tool** | A typed allowlist-based service and CLI mechanism permitting programmatic management of sessions, worktrees, and scheduled tasks by AI agents. | Referenced in changelog and CLI code [CHANGELOG.md:30-35]()                    |
| **Run Fusion**      | An advanced multi-model mode that merges parallel AI model outputs into a single composite reasoning stream. | Documented in changelog [CHANGELOG.md:70-75]()                |
| **I18nKey**         | Strongly typed union of strings defining all supported internationalization keys for localization.    | Localization dictionaries [packages/vscode/package.json:35-40]() |

Sources:  
- [CHANGELOG.md:110-115]()  
- [packages/web/package.json:100-105]()  
- [packages/ui/package.json:15-25]()  
- [CHANGELOG.md:20-25]()  
- [packages/ui/package.json:50-55]()  
- [CHANGELOG.md:30-35]()  
- [packages/vscode/package.json:35-40]()

---

## System Architecture & Data Flow Diagrams

### 1. Natural Language Space to Code Entity Space: Prompt Submission Pipeline
This diagram bridges user-facing prompt composition to the exact code entities and API handlers responsible for execution.

```mermaid
graph TD
    User[""User Prompt Action""] --> ChatInput[""ChatInput.tsx (packages/ui/src/components/chat/ChatInput.tsx)""]
    ChatInput --> BuildMsg[""buildOutgoingMessage.ts""]
    BuildMsg --> Client[""opencodeClient (@opencode/client)""]
    Client --> Server[""Express Server API (packages/web/server/)""]
    Server --> Process[""OpenCode AI Backend Runtime""]
```

**Explanation:**  
The user enters a natural language prompt via `ChatInput`. This input is serialized into an outgoing message via `buildOutgoingMessage`, which transmits payloads through `@opencode/client` to the Express backend server and the OpenCode runtime.

Sources:  
- [packages/ui/src/components/chat/ChatInput.tsx:1-30]()  
- [package.json:125-135]()  
- [packages/web/package.json:1-15]()

---

### 2. Natural Language Space to Code Entity Space: Event Stream & UI Sync Pipeline
This diagram bridges real-time server events (SSE) back to state updates and rendering components.

```mermaid
graph TD
    SSE[""Server-Sent Events Stream""] --> EventPipe[""event-pipeline.ts (packages/ui/src/sync/event-pipeline.ts)""]
    EventPipe --> SyncContext[""sync-context.tsx (packages/ui/src/sync/sync-context.tsx)""]
    SyncContext --> EventReducer[""event-reducer.ts (packages/ui/src/sync/event-reducer.ts)""]
    EventReducer --> Store[""useMessageStore / useGlobalSessionsStore""]
    Store --> Renderer[""MessageBody.tsx (packages/ui/src/components/chat/message/MessageBody.tsx)""]
```

**Explanation:**  
Incoming SSE events are captured by `event-pipeline.ts`, processed through `sync-context.tsx` and `event-reducer.ts`, and committed to Zustand stores. These changes trigger re-renders in UI components like `MessageBody.tsx`.

Sources:  
- [packages/ui/src/sync/sync-context.tsx:1-40]()  
- [packages/ui/src/sync/event-pipeline.ts:1-25]()  
- [packages/ui/src/sync/event-reducer.ts:1-25]()

---

## Domain Concepts & Advanced Features

### Skill  
A reusable AI behavior or command module with a declarative definition. Skills can be installed or developed under the `.agents/skills/` directory and invoked via slash commands or as part of larger agent flows.

- **Implementation:** Skills are presented as Markdown files describing usage, with supporting code. They are registered with OpenCode and exposed via UI registries.  
- **Code Pointers:**  
  - `.agents/skills/` directory [AGENTS.md:80-90]()

Sources:  
- [AGENTS.md:80-90]()  

---

### Multi-Run  
A feature enabling parallel AI model invocation in isolated sessions and worktrees, allowing simultaneous exploration of multiple responses or reasoning paths.

- **Run Fusion:** A mode that merges parallel AI model outputs into a single composite reasoning stream [CHANGELOG.md:70-75]().
- **UI Support:** `MultiRunLauncher` component and associated stores orchestrate creation and control.  

Sources:  
- [CHANGELOG.md:70-75]()  

---

### Goal Mode & Session Goal  
Sessions can be assigned a specific **goal** expressed as a persistent intent or task for the assistant to accomplish. The goal system uses a state machine to track progress and prompt generation.

- **Auditing:** Progress is audited asynchronously by components like the Small Model runtime [packages/ui/src/sync/session-ui-store.ts:85-95]().  
- **UI:** Progress and goal status are visualized in the `WorkStatusPanel`.  

Sources:  
- [packages/ui/src/sync/session-ui-store.ts:85-95]()

---

### MCP (Model Context Protocol)  
A protocol that defines how AI models can interface with external data sources, tools, or specialized processors, enabling richer contextualized reasoning.

- **Usage:** MCP servers may be defined in various agents to connect to custom backends or analytic engines.  
- **Code Pointers:**  
  - Referenced in changelog [CHANGELOG.md:110-115]()

Sources:  
- [CHANGELOG.md:110-115]()  

---

### Server-Sent Events (SSE)  
The primary real-time streaming transport used by OpenChamber to receive AI assistant's reply tokens, tool outputs, and status events from the OpenCode backend.

- **Implementation:** Encapsulated in the `useEventStream` hook, which manages connection lifecycle, reconnection, and event routing [packages/ui/src/sync/sync-context.tsx:1-30]().  

Sources:  
- [packages/ui/src/sync/sync-context.tsx:1-30]()

---

### Session Assist  
A server-side runtime feature providing idle timers, suggested recaps, and next-step suggestions to users. It uses background AI tasks to enhance user productivity [packages/ui/src/sync/sync-context.tsx:110-120]().  

- **Implementation:** Communicates with Small Model providers, fetches suggested actions, and injects UI chips and prompts.  

Sources:  
- [packages/ui/src/sync/sync-context.tsx:110-120]()

---

### Dictation  
Speech-to-text integration allowing users to speak to the assistant in real time.

- **Implementation:** Uses a streaming WebSocket to send voice audio to either locally hosted Parakeet ONNX TDT models or OpenAI-compatible fallbacks. Managed by `DictationStreamManager`.  
- **Code Pointers:**  
  - `sherpa-onnx-node` dependency [packages/web/package.json:50-55]()

Sources:  
- [packages/web/package.json:50-55]()

---

### Draft Starter & Magic Prompts  
Utilities that inject dynamic, parameterized prompts into the chat input to help users quickly generate commonly used or structured queries.

- **Magic Prompts:** Templates with variables expanded dynamically when invoked from slash commands or UI buttons.  
- **Draft Starter:** Initial prompt content when starting a new session or message.  

Sources:  
- [packages/ui/src/sync/session-ui-store.ts:1-25]()

---

### Context Panel & ContextSurfaceDescriptor  
- **Context Panel:** Sidebar UI managing various context "surfaces" such as code editors, diff views, terminals, or diagrams.  
- **ContextSurfaceDescriptor:** Metadata registry defining available surfaces, their availability, and rendering strategies.  

Sources:  
- [packages/ui/src/sync/sync-context.tsx:30-45]()  

---

### Runtime APIs & Runtime Key  
- **Runtime APIs:** Interfaces exposed to AI agents or skills to perform operations such as file editing, terminal interaction, or git commands.  
- **Runtime Key:** An opaque token or identifier to control API access and authorize commands within sessions [packages/ui/src/sync/sync-context.tsx:125-135]().  

Sources:  
- [packages/ui/src/sync/sync-context.tsx:125-135]()  

---

### Managed Tunnel / Quick Tunnel  
Mechanisms to expose OpenChamber backend ports via Cloudflare tunnels or custom relay tunnels, enabling remote access securely outside local network constraints.

- **Managed Tunnel:** A persistent enrolled tunnel service by Cloudflare.  
- **Quick Tunnel:** A short-lived or on-demand tunnel.  
- **Code Pointers:**  
  - `OPENCHAMBER_RELAY_HOST` environment variable [packages/web/package.json:15-20]()

Sources:  
- [packages/web/package.json:15-20]()

---

### OpenChamber Relay  
A private relay protocol and transport library enabling secure and encrypted communication between mobile clients, desktop hosts, and server backends.

- **Features:** Flow control, schedulers, protocol encoding, and E2EE.  

Sources:  
- [packages/web/package.json:15-25]()

---

### PWA (Progressive Web App)  
A browser-targeted deployment enabling OpenChamber to be installable on desktop or mobile browsers with offline and background capabilities.

- **Implementation:** Uses Web Manifest, Service Worker, and caching strategies documented in `packages/web`.  
- **Code Pointers:**  
  - `vite-plugin-pwa` [packages/web/package.json:100-105]()

Sources:  
- [packages/web/package.json:100-105]()

---

### Capacitor  
An open-source native runtime wrapper enabling the mobile app builds for iOS and Android platforms.

- **Role:** Hosts the React UI inside a native shell, managing permissions, native APIs (push, keyboard, status bar).  
- **Code Pointers:**  
  - `@capacitor/core` [packages/ui/package.json:15-25]()

Sources:  
- [packages/ui/package.json:15-25]()  

---

### Snippet  
A saved reusable piece of text or code that can be inserted into the chat input or messages, often used with magic prompts or composition helpers.

Sources:  
- [CHANGELOG.md:20-25]()

---

### Pierre  
The integrated code diff viewer used in OpenChamber's diff panel and embedded in message tool parts for rich side-by-side diff inspection.

- **Implementation:** Based on `@pierre/diffs`, highly customizable diff rendering with syntax highlighting and line annotations.  
- **Code Pointers:**  
  - `@pierre/diffs` [packages/ui/package.json:50-55]()

Sources:  
- [packages/ui/package.json:50-55]()

---

### PreviewBridge  
A proxy system that enables local development servers or preview URLs to be embedded within OpenChamber’s UI (e.g., browser preview panel).

- **Implementation:** Routes requests through the backend proxy runtime, forwarding data streams transparently into the UI surface.  

Sources:  
- [CHANGELOG.md:100-105]()

---

### AGENTS.md  
A Markdown guide and specification root documenting the design, configuration, and operating instructions for OpenChamber project agents.

- **Role:** Provides canonical instructions for agent behavior and usage conventions.  
- **Location:** Root of the repository.

Sources:  
- [AGENTS.md:1-30]()

---

### Project Skills  
AI behavior modules tailored to specific project needs, built as skills under `.agents/skills/` and invoked local or server-side.

- **Definition:** Markdown skill docs with associated code and permission metadata.  
- **Management:** Skill installation and conflict resolution via the Skills Catalog UI and OpenCode skill servers.  

Sources:  
- [AGENTS.md:80-95]()  

---

### Agent Control Tool  
A backend and CLI-based interface that provides a typed allowlist of permitted actions for agents, enabling programmatic control of sessions, worktrees, and scheduled tasks.

- **Security:** Validates requests and enforces action policy.  
- **CLI Adapter:** Routes authenticated commands to OpenCode APIs.  

Sources:  
- [CHANGELOG.md:30-35]()

---

### Work Status Panel  
A UI component showing current progress, activity, and status indicators for AI session runs including subagents, tool calls, and goal completion.

Sources:  
- [CHANGELOG.md:20-25]()

---

### Project Knowledge  
The integrated knowledge base across projects consisting of notes, todos, plans, and loops that guide agents and enrich context.

- **Loop Files:** Markdown files `.agents/loops` define scheduled tasks and automation.  
- **Persistence:** Context is stored across sessions and worktrees for continuity.  

Sources:  
- [CHANGELOG.md:60-65]()

---

### Walkthrough  
A feature providing guided, stepwise explorations of diffs and code changes, facilitating review and understanding.

- **Sessions:** Use forking and side sessions to isolate walkthrough steps.  
- **Code Pointers:**  
  - Walkthrough updates in changelog [CHANGELOG.md:20-25]()

Sources:  
- [CHANGELOG.md:20-25]()

---

### /btw Side Questions  
Short for “by the way”, this command creates temporary side sessions or context forks to ask side questions without interrupting the main conversation flow.

- **Implementation:** Handled by `/btw` command parsing and session forking.  

Sources:  
- [packages/ui/src/sync/sync-context.tsx:60-70]()

---

### Linear Integration  
Third-party integration with Linear for issue tracking with OAuth, issue pickers, and workflow synchronization.

- **Features:** Issue-to-session conversion, progress reporting, and issue picker dialogs.  

Sources:  
- [CHANGELOG.md:15-20]()  

---

### I18nKey  
A strongly typed union type representing all keys used in the internationalization dictionaries.

- **Purpose:** Ensures compile-time safety for translation key usage.  
- **Dictionaries:** Spread across multiple locales including English (`en.ts`), Ukrainian, Simplified Chinese, Korean, Portuguese, Spanish, Japanese, Turkish, German, French, Traditional Chinese, and Polish.  
- **Code Pointers:**  
  - `l10n` directory [packages/vscode/package.json:30-40]()

Sources:  
- [packages/vscode/package.json:30-40]()  

---

### Guest / Manifest / Surface  
- **Guest:** External extensions or SDK clients embedded into OpenChamber as isolated UI or logic containers (hosted inside iframe or webviews).  
- **Manifest:** A JSON schema describing guest capabilities, permissions, and UI surfaces.  
- **Surface:** The framework concept for embedding guest UI components into predefined UI panels or docks inside OpenChamber.

Sources:  
- [packages/sdk/package.json:1-30]()  
- [AGENTS.md:25-35]()

---

### Isolated Space  
A strong sandboxing environment isolating data, processes, and network calls per project or user context for security and reliability.

- **Implementation:** Backend service layout and security hardening in `packages/web/server/lib/spaces`.  
- **Release lifecycle:** Managed with UI controls and lifecycle hooks.

Sources:  
- [AGENTS.md:95-105]()

---

# Summary Table of Core Terms and Code Entities

| Concept           | Description                                                                  | Relevant Files & Symbols                                                          |
|-------------------|------------------------------------------------------------------------------|----------------------------------------------------------------------------------|
| **OpenChamber**   | Client app coordinating AI-assisted coding, supporting multiple deployment targets | `packages/web/`, `packages/ui/`, `AGENTS.md`, `.agents/skills/`                  |
| **OpenCode**      | AI backend runtime and SDK client                                           | `@opencode/client` [package.json:125-135]()                                      |
| **Session**       | Persistent user-assistant conversation chunk                               | `session-ui-store.ts`, `session-actions.ts`                                      |
| **Message / Part**| Messages formed from atomic parts in a conversation turn                    | `sync-context.ts` [packages/ui/src/sync/sync-context.tsx:1-15]()                   |
| **Agent / Subagent** | AI persona and delegated task handler                                     | `AGENTS.md` [AGENTS.md:1-30]()                                                   |
| **Worktree**      | Git workspace isolation for AI operations                                  | `CHANGELOG.md` [CHANGELOG.md:70-73]()                                            |
| **Skill**         | Reusable AI behavior modules                                                | `.agents/skills/` [AGENTS.md:80-90]()                                            |
| **Multi-Run / Run Fusion** | Parallel multi-model execution and output merging                   | `CHANGELOG.md` [CHANGELOG.md:70-75]()                                            |
| **MCP**           | Model Context Protocol bridging AI and tools                               | `CHANGELOG.md` [CHANGELOG.md:110-115]()                                          |
| **SSE (Server-Sent Events)** | Core streaming event protocol                                         | `useEventStream` [packages/ui/src/sync/sync-context.tsx:1-20]()                    |
| **Session Assist**| Assistant runtime helpers for idle recaps and suggestions                  | `sync-context.ts` [packages/ui/src/sync/sync-context.tsx:110-120]()                |
| **Small Model**   | Lightweight auxiliary LLM                                                   | `CHANGELOG.md` [CHANGELOG.md:20-25]()                                            |
| **Dictation**     | Real-time speech-to-text input                                             | `sherpa-onnx-node` [packages/web/package.json:50-55]()                             |
| **Draft Starter / Magic Prompts** | Templates and helpers for prompt entry                          | `session-ui-store.ts` [packages/ui/src/sync/session-ui-store.ts:1-25]()            |
| **Context Panel / ContextSurfaceDescriptor** | UI management of multi-surface navigation                | `sync-context.ts` [packages/ui/src/sync/sync-context.tsx:30-45]()                  |
| **Agent Control Tool** | Secure programmatic agent action allowlist & CLI                       | `CHANGELOG.md` [CHANGELOG.md:30-35]()                                            |
| **Managed Tunnel / Quick Tunnel** | Remote access tunnels                                      | `OPENCHAMBER_RELAY_HOST` [packages/web/package.json:15-20]()                       |
| **OpenChamber Relay** | Private relay transport for remote client-host communications           | `packages/web/package.json` [packages/web/package.json:15-25]()                    |
| **Pierre**        | Code diff viewer component                                                  | `@pierre/diffs` [packages/ui/package.json:50-55]()                                 |

---

# End of Glossary

Sources:  
- [package.json:1-135]()  
- [CHANGELOG.md:1-115]()  
- [AGENTS.md:1-105]()  
- [packages/web/package.json:1-105]()  
- [packages/ui/package.json:1-55]()  
- [packages/vscode/package.json:1-40]()  
- [packages/ui/src/sync/sync-context.tsx:1-135]()  
- [packages/ui/src/sync/session-ui-store.ts:1-95]()  
- [packages/ui/src/sync/session-actions.ts:1-20]()  
- [packages/ui/src/sync/event-pipeline.ts:1-25]()  
- [packages/ui/src/sync/event-reducer.ts:1-25]()  
- [.agents/skills/desktop-shell/SKILL.md:1-20]()