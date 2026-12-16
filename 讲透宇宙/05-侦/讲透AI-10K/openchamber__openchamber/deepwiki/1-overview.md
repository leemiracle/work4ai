<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · page 1 Overview · fetched 2026-11-19 -->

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

