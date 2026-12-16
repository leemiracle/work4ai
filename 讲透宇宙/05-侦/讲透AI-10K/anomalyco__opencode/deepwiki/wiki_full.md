# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/app/package.json](packages/app/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/client/package.json](packages/client/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/config/discovery.ts](packages/core/src/config/discovery.ts)
- [packages/core/src/config/plugin/compatibility.ts](packages/core/src/config/plugin/compatibility.ts)
- [packages/core/src/config/plugin/policy.ts](packages/core/src/config/plugin/policy.ts)
- [packages/core/src/config/plugin/skill-scan.ts](packages/core/src/config/plugin/skill-scan.ts)
- [packages/core/src/config/watch.ts](packages/core/src/config/watch.ts)
- [packages/core/src/managed-policy.ts](packages/core/src/managed-policy.ts)
- [packages/core/src/plugin/internal.ts](packages/core/src/plugin/internal.ts)
- [packages/core/src/plugin/module.ts](packages/core/src/plugin/module.ts)
- [packages/core/src/plugin/provider/llmgateway.ts](packages/core/src/plugin/provider/llmgateway.ts)
- [packages/core/src/plugin/sdk.ts](packages/core/src/plugin/sdk.ts)
- [packages/core/src/plugin/supervisor.ts](packages/core/src/plugin/supervisor.ts)
- [packages/core/test/config/discovery.test.ts](packages/core/test/config/discovery.test.ts)
- [packages/core/test/config/policy.test.ts](packages/core/test/config/policy.test.ts)
- [packages/core/test/config/watch.test.ts](packages/core/test/config/watch.test.ts)
- [packages/core/test/plugin/fixture.ts](packages/core/test/plugin/fixture.ts)
- [packages/core/test/plugin/module.test.ts](packages/core/test/plugin/module.test.ts)
- [packages/core/test/plugin/supervisor-reload.test.ts](packages/core/test/plugin/supervisor-reload.test.ts)
- [packages/core/test/plugin/supervisor.test.ts](packages/core/test/plugin/supervisor.test.ts)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/httpapi-codegen/package.json](packages/httpapi-codegen/package.json)
- [packages/plugin/package.json](packages/plugin/package.json)
- [packages/schema/src/config/policy.ts](packages/schema/src/config/policy.ts)
- [packages/server/package.json](packages/server/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [sdks/vscode/package.json](sdks/vscode/package.json)
- [specs/v2/README.md](specs/v2/README.md)
- [specs/v2/provider-policy.md](specs/v2/provider-policy.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the OpenCode codebase, introducing its mission as an open-source AI coding agent, the Bun workspace monorepo structure [package.json:36-42](), the v2 architecture (`cli`, `tui`, `core`, `server`, `protocol`, `client`, `schema`, `ai`), graphical clients, and public web services. 

As a parent page, this document summarizes major subsystems and links to detailed child pages:
- For package layout and directory organization, see [Repository Structure & Packages](#1.1).
- For client/server architecture, Effect runtime, and specs, see [Architecture Overview](#1.2).
- For contributor workflows, `AGENTS.md` conventions, and automation, see [Contributor Guide & Repo Automation](#1.3).

Sources: [package.json:36-42](), [package.json:126-130]()

---

## What is OpenCode

OpenCode is an open-source AI coding agent designed to provide a modular, extensible, provider-agnostic alternative to proprietary AI code assistants. It integrates with over 20 large language model providers via `@opencode/ai` [bun.lock:30-41]() and supports multiple user interfaces including a Terminal UI (`@opencode/tui`) [packages/tui/package.json:3-4](), a SolidJS web/desktop app (`@opencode/app`, `@opencode/desktop`) [packages/app/package.json:2-3](), [packages/desktop/package.json:2-4](), and editor integrations like VS Code [sdks/vscode/package.json:2-5]().

Key architectural characteristics include:
- **Effect-Based Core Runtime**: Leverages the `effect` library across `@opencode/core`, `@opencode/server`, and `@opencode/ai` for robust error handling, concurrency, and dependency injection [bun.lock:39](), [package.json:78](), [packages/core/package.json:126]().
- **Strict Protocol Contracts**: Uses `@opencode/protocol` and `@opencode/schema` to define type-safe API boundaries and generate clients via `@opencode/client` [packages/client/package.json:64](), [packages/plugin/package.json:46-48]().
- **Extensible Plugin Model**: Supports custom tools, agents, skills, and model providers through `@opencode/plugin` [packages/plugin/package.json:3]().

Sources: [bun.lock:30-41](), [package.json:78](), [packages/app/package.json:2-3](), [packages/cli/package.json:3-4](), [packages/client/package.json:64](), [packages/core/package.json:126](), [packages/desktop/package.json:2-4](), [packages/plugin/package.json:3](), [packages/tui/package.json:3-4](), [sdks/vscode/package.json:2-5]()

---

## Monorepo Structure & V2 Architecture Overview

OpenCode is organized as a Bun workspace monorepo containing numerous specialized packages under `packages/`, services under `services/`, and build automation under `script/` [package.json:9-42]().

### Diagram 1: Monorepo Package Dependencies (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq[""User Request (CLI/TUI/GUI)""]
    end

    subgraph "Code Entity Space"
        cli[""@opencode/cli (packages/cli)""]
        tui[""@opencode/tui (packages/tui)""]
        app[""@opencode/app (packages/app)""]
        desktop[""@opencode/desktop (packages/desktop)""]
        server[""@opencode/server (packages/server)""]
        protocol[""@opencode/protocol (packages/protocol)""]
        client[""@opencode/client (packages/client)""]
        schema[""@opencode/schema (packages/schema)""]
        core[""@opencode/core (packages/core)""]
        ai[""@opencode/ai (packages/ai)""]
        plugin[""@opencode/plugin (packages/plugin)""]
        ui[""@opencode/ui (packages/ui)""]
        vscode[""VSCode Extension (sdks/vscode)""]
    end

    UserReq --> cli
    UserReq --> tui
    UserReq --> app
    cli --> server
    cli --> tui
    app --> client
    app --> ui
    desktop --> app
    desktop --> client
    desktop --> ui
    client --> protocol
    protocol --> schema
    server --> core
    core --> ai
    core --> plugin
    tui --> ui
    tui --> client
    vscode --> client
```
Sources: [package.json:36-42](), [packages/app/package.json:56-87](), [packages/cli/package.json:28-53](), [packages/desktop/package.json:30-57](), [sdks/vscode/package.json:2-22]()

For a comprehensive breakdown of all packages (`ai`, `app`, `cli`, `client`, `codemode`, `core`, `desktop`, `effect-drizzle-sqlite`, `gui-plugins`, `http-recorder`, `httpapi-codegen`, `identity`, `latex`, `merman`, `patchmark`, `plugin`, `plugin-browser`, `plugins/figma`, `process-daemon`, `protocol`, `schema`, `script`, `sdk`, `server`, `session-ui`, `simulation`, `stories`, `theme`, `tui`, `ui`, `util`), services (`site`, `data`, `files`, `update`, `legacy`), `sdks/`, `patches/`, `specs/`, `salesforce/`, `nix/`, `script/` directories, see [Repository Structure & Packages](#1.1).

Sources: [package.json:36-42]()

---

## Architecture & Communication Flow

OpenCode v2 adopts a clean separation between core domain logic, transport protocols, and presentation clients. The CLI daemon or standalone server runs the Effect-based backend (`@opencode/server`), exposing an Effect HttpApi protocol (`@opencode/protocol`) consumed by TypeScript clients (`@opencode/client`) and user interfaces [packages/client/package.json:64](), [packages/cli/package.json:37]().

### Diagram 2: V2 Client-Server & Core Runtime Architecture

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction[""User Interaction & Prompts""]
    end

    subgraph "Code Entity Space"
        TUI[""@opencode/tui (packages/tui)""]
        App[""@opencode/app (packages/app)""]
        ClientLib[""@opencode/client (packages/client)""]
        ServerProc[""@opencode/server (packages/server)""]
        CoreSvc[""@opencode/core (packages/core)""]
        AIClient[""@opencode/ai (packages/ai)""]
        Schema[""@opencode/schema (packages/schema)""]
    end

    UserAction --> TUI
    UserAction --> App
    TUI --> ClientLib
    App --> ClientLib
    ClientLib -- "HTTP/SSE Protocol" --> ServerProc
    ServerProc -- "Effect Runtime Services" --> CoreSvc
    CoreSvc -- "LLM Client Requests" --> AIClient
    ClientLib -- "Type Validation" --> Schema
    CoreSvc -- "Data Structures" --> Schema
    AIClient -- "Model Schemas" --> Schema
```
Sources: [package.json:36-42](), [packages/client/package.json:64](), [packages/core/package.json:126-140]()

For detailed specifications on the CLI daemon/server process, Effect runtime layers, session state machines, and `specs/v2` guidelines, see [Architecture Overview](#1.2).

Sources: [package.json:36-42]()

---

## Contributor Workflow & Automation

Development on OpenCode is governed by strict code quality standards, automated linting via `oxlint` and `ast-grep` rules located in `script/ast-grep`, and conventions defined in `AGENTS.md` and `CONTRIBUTING.md`. The root `package.json` scripts define various linting and type-checking commands, such as `lint` [package.json:17]() and `typecheck` [package.json:23]().

For details on setting up the workspace, running test pipelines, and GitHub automation workflows (such as PR standards and issue triage), see [Contributor Guide & Repo Automation](#1.3).

Sources: [package.json:17-35]()

---

# Page: Repository Structure & Packages

# Repository Structure & Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.opencode/skills/app-e2e-tests/SKILL.md](.opencode/skills/app-e2e-tests/SKILL.md)
- [.opencode/skills/component-tests/SKILL.md](.opencode/skills/component-tests/SKILL.md)
- [.opencode/skills/tui-tests/SKILL.md](.opencode/skills/tui-tests/SKILL.md)
- [.opencode/skills/unit-tests/SKILL.md](.opencode/skills/unit-tests/SKILL.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/app/package.json](packages/app/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/handlers/debug/config.ts](packages/cli/src/commands/handlers/debug/config.ts)
- [packages/cli/src/commands/handlers/debug/redact.ts](packages/cli/src/commands/handlers/debug/redact.ts)
- [packages/cli/src/commands/handlers/plugin/inventory.ts](packages/cli/src/commands/handlers/plugin/inventory.ts)
- [packages/cli/src/commands/handlers/plugin/list.ts](packages/cli/src/commands/handlers/plugin/list.ts)
- [packages/cli/src/commands/handlers/plugin/remove.ts](packages/cli/src/commands/handlers/plugin/remove.ts)
- [packages/cli/test/debug-config.test.ts](packages/cli/test/debug-config.test.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/client/package.json](packages/client/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/test/lib/clock.ts](packages/core/test/lib/clock.ts)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/httpapi-codegen/package.json](packages/httpapi-codegen/package.json)
- [packages/plugin/package.json](packages/plugin/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/util/package.json](packages/util/package.json)
- [sdks/vscode/package.json](sdks/vscode/package.json)
- [turbo.json](turbo.json)

</details>



This page details the technical organization of the OpenCode monorepo using Bun workspaces. It covers the workspace topology, internal package categorization across `packages/`, hosted services in `services/`, and auxiliary platform directories (`sdks/`, `patches/`, `specs/`, `salesforce/`, `nix/`, `script/`).

Sources: [package.json:36-42](), [bun.lock:1-29]()

---

## Workspace Topology & Dependency Management

OpenCode is managed as a single Bun monorepo workspace. Root dependency pinning, workspace pattern globs, and catalog definitions are declared in `package.json` and locked via `bun.lock` [package.json:36-108](), [bun.lock:1-29](). The monorepo layout partitions source code into `packages/` for modular runtime libraries, CLI binaries, and frontend applications, alongside `services/` for Cloudflare-hosted microservices and backend workers [package.json:36-42]().

Internal packages leverage the `"workspace:*"` protocol to ensure sibling dependencies resolve directly to local source directories during development [bun.lock:1-186](). Third-party dependencies are centrally managed through workspace catalogs in the root `package.json` to guarantee strict version alignment across packages [package.json:43-108]().

Sources: [package.json:36-108](), [bun.lock:1-186]()

---

## The `packages/` Monorepo Subsystems

The `packages/` directory contains modular packages supporting the OpenCode ecosystem, partitioned into functional subsystems:

### AI & Core Runtime Packages
- **`packages/ai`**: Effect and promise-based LLM client abstraction layer managing network transports, structured message schemas, and provider error normalization [packages/ai/package.json:30-41]().
- **`packages/core`**: The Effect-based core runtime powering session lifecycles (`Session.Service`), configuration discovery, file operations, permissions, and tool execution engines [packages/core/package.json:1-149]().
- **`packages/util`**: Common utility functions, shared error types, logging helpers, and async primitives utilized across packages [packages/util/package.json:1-77]().
- **`packages/effect-drizzle-sqlite`**: Database utility helpers bridging Effect SQL layers with Drizzle ORM sqlite drivers [package.json:47-48]().
- **`packages/codemode`**: Sandboxed JavaScript interpreter runtime providing secure stdlib execution environments for tool calling [packages/core/package.json:115]().

Sources: [packages/ai/package.json:30-41](), [packages/core/package.json:1-149](), [packages/util/package.json:1-77](), [package.json:47-48]()

### API, Protocol & Client Packages
- **`packages/schema`**: Canonical domain data types and runtime validation schemas [package.json:91]().
- **`packages/protocol`**: Effect `HttpApi` groups defining REST and streaming API contracts between server and clients.
- **`packages/server`**: The Hono and Effect-based HTTP server process managing session routes, file sync, pseudo-terminal processes, and SSE event streaming [packages/server/package.json:1-48]().
- **`packages/client`**: Generated Effect and Promise-based clients paired with SolidJS reactive data stores for interacting with `@opencode/server` [bun.lock:172-186]().
- **`packages/httpapi-codegen`**: Code generator utility for turning protocol definitions into typed client and server bindings.

Sources: [package.json:91](), [packages/server/package.json:1-48](), [bun.lock:172-186](), [packages/plugin/package.json:45-48]()

### CLI, Terminal & UI Packages
- **`packages/cli`**: Binary entrypoint (`bin/opencode.cjs`) and command registry for daemon management, terminal pairing, and service orchestration [packages/cli/package.json:1-90]().
- **`packages/tui`**: Terminal user interface built with SolidJS and `@opentui` runtimes [packages/tui/package.json:1-79]().
- **`packages/theme`**: TUI theme schema definitions, v1-to-v2 theme migrations, and keybinding management.
- **`packages/ui`**: Shared SolidJS design system components, Tailwind CSS styling tokens, and accessible interactive primitives [packages/ui/package.json:1-151]().
- **`packages/session-ui`**: Timeline projection components, tool execution renderers, and markdown viewers used by both web and TUI clients.
- **`packages/app`**: Shared frontend application shell containing the router, prompt composer, workspaces, and view states [packages/app/package.json:1-88]().
- **`packages/desktop`**: Electron application wrapper providing main/preload/renderer process coordination, native OS menus, and PTY daemon supervision [packages/desktop/package.json:1-66]().
- **`packages/stories`**: Component documentation, story fixtures, and visual regression test harnesses.

Sources: [packages/cli/package.json:1-90](), [packages/tui/package.json:1-79](), [packages/ui/package.json:1-151](), [packages/app/package.json:1-88](), [packages/desktop/package.json:1-66]()

### Extensions, Plugins & Sandboxing Packages
- **`packages/plugin`**: Plugin host architecture providing promise and Effect APIs for writing external extensions [packages/plugin/package.json:1-103]().
- **`packages/plugin-browser`**: Browser automation extension packages for UI test and agent interaction capabilities.
- **`packages/plugins/figma`**: Figma integration plugin package for design-to-code workflows.
- **`packages/gui-plugins`**: Graphical extensions for terminal panels, SSH sessions, WSL integrations, LaTeX rendering, and Mermaid diagram generation.
- **`packages/nav-menus`**: Navigation and menu state management helpers.
- **`packages/latex` & `packages/merman`**: Document and diagram parsing/rendering modules.
- **`packages/patchmark`**: Markdown parser and processing utilities.
- **`packages/sdk`**: Public JavaScript SDK bindings for embedding OpenCode features.
- **`packages/identity`**: Authentication and identity management protocols.
- **`packages/simulation`**: Testing and simulation harness for automated agent evaluation loops.
- **`packages/http-recorder`**: Cassette-based HTTP traffic recording utility for reliable LLM and API regression tests [bun.lock:45]().
- **`packages/process-daemon`**: Rust persistent PTY and process daemon integration layer.
- **`packages/data`**: Usage data models, Drizzle schemas, and sync workers.
- **`packages/script`**: Workspace script utilities, AST-grep rule tests, and build tooling helpers.

Sources: [packages/plugin/package.json:1-103](), [bun.lock:45](), [package.json:38-42]()

Sources: [package.json:36-108](), [packages/core/package.json:1-149](), [packages/util/package.json:1-77](), [packages/plugin/package.json:1-103]()

---

## Hosted Services & Auxiliary Directories

Beyond `packages/`, the monorepo includes dedicated directories for microservices, IDE SDKs, deployment definitions, patches, and build scripts:

| Directory | Purpose & Contents |
|---|---|
| `services/site` | SolidStart marketing and documentation web application (`opencode.ai`). |
| `services/data` | Hosted analytics and usage sync worker handling PlanetScale data pipelines. |
| `services/files` | Static asset and file hosting microservice worker. |
| `services/update` | Version check, update manifest, and binary delivery worker. |
| `services/legacy` | Legacy API compatibility shim worker. |
| `sdks/` | Official editor integration SDKs, including VSCode extension packages (`sdks/vscode`) [sdks/vscode/package.json:1-108](). |
| `patches/` | Local third-party dependency patches (`.patch` files) applied to fix ecosystem compatibility issues [package.json:158-171](). |
| `specs/` | Architecture specifications and V2 system design documents (`specs/v2/*`). |
| `salesforce/`| Salesforce `force-app` integration samples and enterprise connectors. |
| `nix/` | Nix flake definitions, node_modules fixed-output derivation hashes (`nix/hashes.json`), and desktop derivations. |
| `script/` | Maintenance tasks, custom AST-grep lint rules (`script/ast-grep/`), documentation generators, and typecheck profilers [package.json:9-30](). |

Sources: [sdks/vscode/package.json:1-108](), [package.json:9-30](), [package.json:158-171]()

---

## Architecture Mapping Diagrams

### Natural Language Space to Code Entity Space: CLI and Core Runtime

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIApp["CommandLineInterface"]
        TerminalUI["TerminalUserInterface"]
        CoreRuntime["EffectCoreRuntime"]
    end

    subgraph "CodeEntitySpace"
        PkgCLI["packages/cli/src/index.ts"]
        PkgTUI["packages/tui/src/index.tsx"]
        PkgCore["packages/core/src/index.ts"]
    end

    CLIApp --> PkgCLI
    TerminalUI --> PkgTUI
    CoreRuntime --> PkgCore
```

Sources: [packages/cli/package.json:1-90](), [packages/tui/package.json:1-79](), [packages/core/package.json:1-149]()

---

### Natural Language Space to Code Entity Space: Server and Protocol Clients

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AppFrontend["ApplicationFrontend"]
        APIServer["HTTPServerProcess"]
        DataProtocol["ProtocolSchemas"]
    end

    subgraph "CodeEntitySpace"
        PkgApp["packages/app/src/index.ts"]
        PkgServer["packages/server/src/index.ts"]
        PkgProtocol["packages/protocol/src/index.ts"]
        PkgClient["packages/client/src/index.ts"]
    end

    AppFrontend --> PkgClient
    PkgClient --> PkgProtocol
    PkgProtocol --> PkgServer
    AppFrontend --> PkgApp
```

Sources: [packages/app/package.json:1-88](), [packages/server/package.json:1-48](), [packages/client/package.json:1-64]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/src/env.d.ts](packages/app/src/env.d.ts)
- [packages/cli/script/app-assets.ts](packages/cli/script/app-assets.ts)
- [packages/cli/script/build-node.ts](packages/cli/script/build-node.ts)
- [packages/cli/script/build.ts](packages/cli/script/build.ts)
- [packages/cli/script/catalog-smoke.ts](packages/cli/script/catalog-smoke.ts)
- [packages/cli/script/service-smoke.ts](packages/cli/script/service-smoke.ts)
- [packages/cli/src/app-archive.ts](packages/cli/src/app-archive.ts)
- [packages/cli/src/app-assets.ts](packages/cli/src/app-assets.ts)
- [packages/cli/src/commands/handlers/pair.ts](packages/cli/src/commands/handlers/pair.ts)
- [packages/cli/src/server-process.ts](packages/cli/src/server-process.ts)
- [packages/cli/src/services/remote-tunnel.ts](packages/cli/src/services/remote-tunnel.ts)
- [packages/cli/src/services/service-config.ts](packages/cli/src/services/service-config.ts)
- [packages/cli/src/services/service-registration.ts](packages/cli/src/services/service-registration.ts)
- [packages/cli/src/services/web-ui.ts](packages/cli/src/services/web-ui.ts)
- [packages/cli/src/virtual.d.ts](packages/cli/src/virtual.d.ts)
- [packages/cli/test/app-archive.test.ts](packages/cli/test/app-archive.test.ts)
- [packages/cli/test/service.test.ts](packages/cli/test/service.test.ts)
- [packages/cli/test/web-ui.test.ts](packages/cli/test/web-ui.test.ts)
- [packages/cli/vite.node.config.ts](packages/cli/vite.node.config.ts)
- [packages/client/src/effect/api/api.ts](packages/client/src/effect/api/api.ts)
- [packages/client/src/effect/generated/client.ts](packages/client/src/effect/generated/client.ts)
- [packages/client/src/promise/generated/client.ts](packages/client/src/promise/generated/client.ts)
- [packages/client/src/promise/generated/types.ts](packages/client/src/promise/generated/types.ts)
- [packages/client/src/solid/data.ts](packages/client/src/solid/data.ts)
- [packages/client/test/effect.test.ts](packages/client/test/effect.test.ts)
- [packages/client/test/promise.test.ts](packages/client/test/promise.test.ts)
- [packages/client/test/solid-data.test.ts](packages/client/test/solid-data.test.ts)
- [packages/client/test/solid-refresh.test.ts](packages/client/test/solid-refresh.test.ts)
- [packages/core/script/models-snapshot.ts](packages/core/script/models-snapshot.ts)
- [packages/core/script/update-models-snapshot.ts](packages/core/script/update-models-snapshot.ts)
- [packages/core/src/config/discovery.ts](packages/core/src/config/discovery.ts)
- [packages/core/src/config/plugin/compatibility.ts](packages/core/src/config/plugin/compatibility.ts)
- [packages/core/src/config/plugin/policy.ts](packages/core/src/config/plugin/policy.ts)
- [packages/core/src/config/plugin/skill-scan.ts](packages/core/src/config/plugin/skill-scan.ts)
- [packages/core/src/config/watch.ts](packages/core/src/config/watch.ts)
- [packages/core/src/filesystem/watcher-binding.ts](packages/core/src/filesystem/watcher-binding.ts)
- [packages/core/src/managed-policy.ts](packages/core/src/managed-policy.ts)
- [packages/core/src/plugin/internal.ts](packages/core/src/plugin/internal.ts)
- [packages/core/src/plugin/module.ts](packages/core/src/plugin/module.ts)
- [packages/core/src/plugin/provider/llmgateway.ts](packages/core/src/plugin/provider/llmgateway.ts)
- [packages/core/src/plugin/sdk.ts](packages/core/src/plugin/sdk.ts)
- [packages/core/src/plugin/supervisor.ts](packages/core/src/plugin/supervisor.ts)
- [packages/core/src/session.ts](packages/core/src/session.ts)
- [packages/core/src/session/message-updater.ts](packages/core/src/session/message-updater.ts)
- [packages/core/src/session/projector.ts](packages/core/src/session/projector.ts)
- [packages/core/test/config/discovery.test.ts](packages/core/test/config/discovery.test.ts)
- [packages/core/test/config/policy.test.ts](packages/core/test/config/policy.test.ts)
- [packages/core/test/config/watch.test.ts](packages/core/test/config/watch.test.ts)
- [packages/core/test/plugin/fixture.ts](packages/core/test/plugin/fixture.ts)
- [packages/core/test/plugin/module.test.ts](packages/core/test/plugin/module.test.ts)
- [packages/core/test/plugin/supervisor-reload.test.ts](packages/core/test/plugin/supervisor-reload.test.ts)
- [packages/core/test/plugin/supervisor.test.ts](packages/core/test/plugin/supervisor.test.ts)
- [packages/core/test/session-create.test.ts](packages/core/test/session-create.test.ts)
- [packages/core/test/session-projector.test.ts](packages/core/test/session-projector.test.ts)
- [packages/core/test/session-prompt.test.ts](packages/core/test/session-prompt.test.ts)
- [packages/protocol/openapi.json](packages/protocol/openapi.json)
- [packages/protocol/src/groups/session.ts](packages/protocol/src/groups/session.ts)
- [packages/protocol/test/event.test.ts](packages/protocol/test/event.test.ts)
- [packages/schema/src/config/policy.ts](packages/schema/src/config/policy.ts)
- [packages/schema/src/event-manifest.ts](packages/schema/src/event-manifest.ts)
- [packages/schema/src/session-event.ts](packages/schema/src/session-event.ts)
- [packages/schema/src/session-message.ts](packages/schema/src/session-message.ts)
- [packages/schema/test/event-manifest.test.ts](packages/schema/test/event-manifest.test.ts)
- [packages/server/src/handlers/session.ts](packages/server/src/handlers/session.ts)
- [packages/server/src/options.ts](packages/server/src/options.ts)
- [packages/server/src/process.ts](packages/server/src/process.ts)
- [packages/server/src/routes.ts](packages/server/src/routes.ts)
- [packages/server/test/options.test.ts](packages/server/test/options.test.ts)
- [packages/server/test/process.test.ts](packages/server/test/process.test.ts)
- [script/native-arch.ts](script/native-arch.ts)
- [specs/v2/README.md](specs/v2/README.md)
- [specs/v2/provider-policy.md](specs/v2/provider-policy.md)

</details>



## Purpose and Scope

This page details the high-level client/server architecture of OpenCode, explaining the CLI daemon and background server process model, the Effect-based core runtime (`packages/core`), the protocol and generated client contract (`packages/protocol`, `packages/client`), and the multiple UI clients (TUI, Web, Desktop). It also covers `specs/v2` design specifications and repository terminology.

Sources:
- [packages/server/src/routes.ts:1-110]()
- [packages/protocol/openapi.json:1-50]()

---

## Client-Server Architecture & Daemon Model

OpenCode operates via a daemonized server process architecture managed through the CLI. When a client application starts up, it inspects or spawns a background server process (`packages/server`) via route definitions and server options setup [packages/server/src/routes.ts:95-121]().

The background server process establishes SQLite database connectivity, persistent PTY channels (`PersistentPty.node`), file system watchers, and Effect HTTP routing as defined in application service nodes [packages/server/src/routes.ts:57-93]().

### Client-Server Architecture Diagram

```mermaid
graph TB
  subgraph "ClientApplications"
    TUI["packages/tui"]
    CLI["packages/cli"]
    Web["packages/app"]
    Desktop["packages/desktop"]
  end

  subgraph "ClientSDKLayer"
    Client["packages/client"]
    SDK["packages/sdk"]
  end

  subgraph "ServerProcess"
    Server["packages/server (packages/server/src/routes.ts)"]
    Routes["createRoutes (packages/server/src/routes.ts)"]
  end

  subgraph "CoreRuntime"
    Database["Database.node"]
    Session["Session.Service"]
    PluginInternal["PluginInternal (packages/core/src/plugin/internal.ts)"]
  end

  TUI --> Client
  CLI --> Client
  Web --> SDK
  Desktop --> SDK
  Client --> Server
  SDK --> Server
  Server --> Routes
  Routes --> Session
  Session --> Database
  Routes --> PluginInternal
```

Sources:
- [packages/server/src/routes.ts:57-121]()
- [packages/core/src/plugin/internal.ts:123-170]()

---

## Effect-Based Core Runtime

The core runtime (`packages/core`) is constructed around Effect services, layers, and dependency injection. Domain services such as `Session.Service`, `Config.Service`, `Tool.Service`, and `Provider.Service` are coordinated across service registries [packages/core/src/session.ts:126-170]().

Plugin internal registries wire together all ambient infrastructure, tool plugins, provider plugins, and storage layers into cohesive application graphs [packages/core/src/plugin/internal.ts:123-170]().

### Core Services Layer Composition

```mermaid
graph TD
  subgraph "RuntimeLayers"
    GlobalLayer["Global.node"]
    DatabaseLayer["Database.node"]
    BusLayer["Bus.node"]
    PluginInternal["PluginInternal.services (packages/core/src/plugin/internal.ts)"]
  end

  subgraph "ApplicationContext"
    SessionSvc["Session.Interface (packages/core/src/session.ts)"]
    ConfigSvc["Config.Service"]
    ProviderSvc["Provider.Service"]
    BusSvc["Bus.Service"]
  end

  GlobalLayer --> PluginInternal
  DatabaseLayer --> PluginInternal
  BusLayer --> PluginInternal
  PluginInternal --> SessionSvc
  PluginInternal --> ConfigSvc
  PluginInternal --> ProviderSvc
  PluginInternal --> BusSvc
```

Sources:
- [packages/core/src/session.ts:126-170]()
- [packages/core/src/plugin/internal.ts:123-170]()

---

## Protocol, Client Contract, and UI Clients

Communication between clients and the server adheres to an Effect `HttpApi` specification defined in `packages/protocol`. Canonical data types and schemas reside in schemas and generated types [packages/client/src/promise/generated/types.ts:1-50](), while `packages/client` generates type-safe consumers for remote procedure calls [packages/client/src/effect/api/api.ts:50-71](). The `openapi.json` file [packages/protocol/openapi.json:1-50]() defines the public OpenAPI contract.

The `packages/client` library provides both Effect-based [packages/client/src/effect/generated/client.ts:1-50]() and Promise-based [packages/client/src/promise/generated/client.ts:1-50]() generated clients, exposing API groups like `server`, `location`, `agent`, `session`, `model`, `file`, etc. SolidJS reactive data stores cache these API reads and consume real-time server events [packages/client/src/solid/data.ts:1-60]().

Primary UI clients include:
- **Terminal UI (`packages/tui`)**: Powered by SolidJS and `@opentui`.
- **Shared App (`packages/app`)**: Common frontend shell and virtualized timeline components utilized by web and desktop targets.
- **Desktop (`packages/desktop`)**: Electron wrapper providing persistent PTY daemons, IPC channels, and native application menus.

Sources:
- [packages/client/src/promise/generated/types.ts:1-50]()
- [packages/client/src/effect/api/api.ts:50-71]()
- [packages/protocol/openapi.json:1-50]()
- [packages/client/src/effect/generated/client.ts:1-50]()
- [packages/client/src/promise/generated/client.ts:1-50]()
- [packages/client/src/solid/data.ts:1-60]()

---

## Bridging Natural Language Space to Code Entity Space (Part 1: Daemon & Routing)

| Natural Language Concept | Code Entity / Module |
|--------------------------|---------------------|
| Server Route Factory | `createRoutes` (`packages/server/src/routes.ts`) |
| Embedded Route Factory | `createEmbeddedRoutes` (`packages/server/src/routes.ts`) |
| Session Interface | `Session.Interface` (`packages/core/src/session.ts`) |
| Session Projector | `SessionProjector` (`packages/core/src/session/projector.ts`) |
| Server Info Output | `ServerInfoOutput` (`packages/client/src/promise/generated/types.ts`) |
| Client Data Store | `DataSessionStatus` (`packages/client/src/solid/data.ts`) |

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    A["ServerRouteFactory"]
    B["EmbeddedRouteFactory"]
    C["SessionInterface"]
    D["SessionProjector"]
    E["ServerInfoOutput"]
    F["ClientDataStore"]
  end

  subgraph "CodeEntitySpace"
    A1["createRoutes (packages/server/src/routes.ts)"]
    B1["createEmbeddedRoutes (packages/server/src/routes.ts)"]
    C1["Session.Interface (packages/core/src/session.ts)"]
    D1["SessionProjector (packages/core/src/session/projector.ts)"]
    E1["ServerInfoOutput (packages/client/src/promise/generated/types.ts)"]
    F1["DataSessionStatus (packages/client/src/solid/data.ts)"]
  end

  A --- A1
  B --- B1
  C --- C1
  D --- D1
  E --- E1
  F --- F1
```

Sources:
- [packages/server/src/routes.ts:95-121]()
- [packages/core/src/session.ts:126-170]()
- [packages/core/src/session/projector.ts:1-20]()
- [packages/client/src/promise/generated/types.ts:3-10]()
- [packages/client/src/solid/data.ts:55-65]()

---

## Bridging Natural Language Space to Code Entity Space (Part 2: Location & Core Services)

| Natural Language Concept | Code Entity / Module |
|--------------------------|---------------------|
| Plugin Internal Registry | `PluginInternal` (`packages/core/src/plugin/internal.ts`) |
| Application Services Group | `applicationServices` (`packages/server/src/routes.ts`) |
| Session Creation Input | `CreateInput` (`packages/core/src/session.ts`) |
| Effect API Client Operations | `ServerApi` (`packages/client/src/effect/api/api.ts`) |
| Promise API Client Client | `ServerConnectInput` (`packages/client/src/promise/generated/client.ts`) |
| CLI Build Script | `build.ts` (`packages/cli/script/build.ts`) |

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    G["PluginInternalRegistry"]
    H["ApplicationServicesGroup"]
    I["SessionCreationInput"]
    J["EffectApiClientOperations"]
    K["PromiseApiClientClient"]
    L["CLIBuildScript"]
  end

  subgraph "CodeEntitySpace"
    G1["PluginInternal (packages/core/src/plugin/internal.ts)"]
    H1["applicationServices (packages/server/src/routes.ts)"]
    I1["CreateInput (packages/core/src/session.ts)"]
    J1["ServerApi (packages/client/src/effect/api/api.ts)"]
    K1["ServerConnectInput (packages/client/src/promise/generated/client.ts)"]
    L1["build.ts (packages/cli/script/build.ts)"]
  end

  G --- G1
  H --- H1
  I --- I1
  J --- J1
  K --- K1
  L --- L1
```

Sources:
- [packages/core/src/plugin/internal.ts:1-10]()
- [packages/server/src/routes.ts:57-93]()
- [packages/core/src/session.ts:97-99]()
- [packages/client/src/effect/api/api.ts:67-71]()
- [packages/client/src/promise/generated/client.ts:1-10]()
- [packages/cli/script/build.ts:1-25]()

---

# Page: Contributor Guide & Repo Automation

# Contributor Guide & Repo Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.opencode/skills/app-e2e-tests/SKILL.md](.opencode/skills/app-e2e-tests/SKILL.md)
- [.opencode/skills/component-tests/SKILL.md](.opencode/skills/component-tests/SKILL.md)
- [.opencode/skills/tui-tests/SKILL.md](.opencode/skills/tui-tests/SKILL.md)
- [.opencode/skills/unit-tests/SKILL.md](.opencode/skills/unit-tests/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [packages/cli/src/commands/handlers/debug/config.ts](packages/cli/src/commands/handlers/debug/config.ts)
- [packages/cli/src/commands/handlers/debug/redact.ts](packages/cli/src/commands/handlers/debug/redact.ts)
- [packages/cli/src/commands/handlers/plugin/inventory.ts](packages/cli/src/commands/handlers/plugin/inventory.ts)
- [packages/cli/src/commands/handlers/plugin/list.ts](packages/cli/src/commands/handlers/plugin/list.ts)
- [packages/cli/src/commands/handlers/plugin/remove.ts](packages/cli/src/commands/handlers/plugin/remove.ts)
- [packages/cli/test/debug-config.test.ts](packages/cli/test/debug-config.test.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/core/src/plugin/skill/opencode.md](packages/core/src/plugin/skill/opencode.md)
- [packages/core/test/lib/clock.ts](packages/core/test/lib/clock.ts)
- [packages/session-ui/component-tests/session-shell.spec.ts](packages/session-ui/component-tests/session-shell.spec.ts)
- [packages/session-ui/src/components/copy-machine.test.ts](packages/session-ui/src/components/copy-machine.test.ts)
- [packages/session-ui/src/components/copy-machine.ts](packages/session-ui/src/components/copy-machine.ts)
- [packages/session-ui/src/components/copy.ts](packages/session-ui/src/components/copy.ts)
- [packages/session-ui/src/message/paced-text-machine.test.ts](packages/session-ui/src/message/paced-text-machine.test.ts)
- [packages/session-ui/src/message/paced-text-machine.ts](packages/session-ui/src/message/paced-text-machine.ts)
- [packages/session-ui/src/tools/run-machine.test.ts](packages/session-ui/src/tools/run-machine.test.ts)
- [packages/session-ui/src/tools/run-machine.ts](packages/session-ui/src/tools/run-machine.ts)
- [packages/tui/src/component/dialog-open.tsx](packages/tui/src/component/dialog-open.tsx)
- [packages/tui/src/component/dialog-session-list.tsx](packages/tui/src/component/dialog-session-list.tsx)
- [packages/tui/src/component/prompt/autocomplete.tsx](packages/tui/src/component/prompt/autocomplete.tsx)
- [packages/tui/src/context/interactivity.tsx](packages/tui/src/context/interactivity.tsx)
- [packages/tui/src/feature-plugins/system/notifications.ts](packages/tui/src/feature-plugins/system/notifications.ts)
- [packages/tui/src/routes/session/form.tsx](packages/tui/src/routes/session/form.tsx)
- [packages/tui/src/routes/session/permission.tsx](packages/tui/src/routes/session/permission.tsx)
- [packages/tui/src/ui/dialog-prompt.tsx](packages/tui/src/ui/dialog-prompt.tsx)
- [packages/tui/src/ui/dialog-select.tsx](packages/tui/src/ui/dialog-select.tsx)
- [packages/tui/test/cli/cmd/tui/notifications.test.ts](packages/tui/test/cli/cmd/tui/notifications.test.ts)
- [packages/tui/test/cli/tui/dialog-open.test.tsx](packages/tui/test/cli/tui/dialog-open.test.tsx)
- [packages/tui/test/cli/tui/dialog-select.test.tsx](packages/tui/test/cli/tui/dialog-select.test.tsx)
- [packages/tui/test/cli/tui/form.test.tsx](packages/tui/test/cli/tui/form.test.tsx)
- [packages/tui/test/cli/tui/input-scope.test.tsx](packages/tui/test/cli/tui/input-scope.test.tsx)
- [packages/tui/test/interactivity.test.tsx](packages/tui/test/interactivity.test.tsx)
- [packages/tui/test/keymap-scope.test.tsx](packages/tui/test/keymap-scope.test.tsx)
- [specs/v2/session.md](specs/v2/session.md)
- [turbo.json](turbo.json)

</details>



## Purpose and Scope
This document covers developer workflows, repository automation, stylistic conventions, and configuration standards for the OpenCode repository. It details the core guidelines in `AGENTS.md` and `CONTRIBUTING.md`, the built-in `.opencode/` agent ecosystem, commands, skills, glossary, static analysis rules in `script/`, and GitHub automation workflows such as `pr-standards` and `duplicate-issues`.

---

## 1. Developer Workflow & Conventions (`AGENTS.md`)

OpenCode development relies on Bun as its runtime and package manager [CONTRIBUTING.md:25-25](). Repository contributors follow strict stylistic and structural guardrails to maintain monorepo health across packages like `packages/core`, `packages/cli`, `packages/server`, `packages/protocol`, and `packages/schema`.

### Branch and Commit Standards
- **Branch Naming**: Branch names must be short (at most three words) separated by hyphens. Type prefixes like `feat/` or `fix/` are disallowed [AGENTS.md:33-35](). Examples include `session-recovery`, `fix-scroll-state`, and `regenerate-sdk` [AGENTS.md:37-37]().
- **Commit Messages & PR Titles**: Commits and pull request titles must follow conventional commit formatting: `type(scope): summary` [AGENTS.md:39-41](). Valid types are `feat`, `fix`, `docs`, `chore`, `refactor`, and `test` [AGENTS.md:43-43]().

### Code Style & Functional Principles
- **Variable Binding in Effect Generators**: When writing Effect generators, developers must bind services to named variables before invoking methods, avoiding nested service yields like `yield* (yield* Foo.Service).bar()` [AGENTS.md:61-61]().
- **Destructuring and Imports**: Avoid unnecessary destructuring; use dot notation to preserve context [AGENTS.md:76-78](). Never alias imports (`import { foo as bar }`) or use star (`*`) imports; import modules by their exported namespace instead [AGENTS.md:89-93]().
- **Live V2 TUI Testing**: Developers run `bun run dev:live [directory]` to test development TUI builds against the currently elected background `opencode` server and live sessions, leveraging `opencode service status` and private credential injection [AGENTS.md:6-11]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Branch Naming Convention"]
      B["Conventional Commits Format"]
      C["Effect Generator Binding Rule"]
    end

    subgraph "Code Entity Space"
      D["AGENTS.md"]:::file
      E["CONTRIBUTING.md"]:::file
    end

    A --> D
    B --> D
    C --> D

    classDef file fill:none,stroke:#333,stroke-width:2px;
```
*Diagram 1: Mapping natural language developer conventions to repository documentation specifications.*

**Sources:** `AGENTS.md:1-93`, `CONTRIBUTING.md:1-113`

---

## 2. The `.opencode/` Workspace & Agent Configuration

The repository root houses a local `.opencode/` directory containing agent definitions, custom tools, configuration overrides, and reference pointers used when running OpenCode inside the repository itself.

### Triage Agent & Tooling
Issues are automatically managed or assisted by local agent definitions and skills. The agent ecosystem provides specialized development context, such as component tests, TUI testing protocols, and unit test guidelines stored under `.opencode/skills/`.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Triage Agent Prompt Rule"]
      B["Component Testing Guidelines"]
      C["TUI Test Automation"]
    end

    subgraph "Code Entity Space"
      D[".opencode/skills/component-tests/SKILL.md"]:::file
      E[".opencode/skills/tui-tests/SKILL.md"]:::file
      F[".opencode/skills/unit-tests/SKILL.md"]:::file
    end

    A --> D
    B --> D
    C --> E

    classDef file fill:none,stroke:#333,stroke-width:2px;
```
*Diagram 2: Association of agent skill definitions to automated verification frameworks.*

- **Workspace Integration**: Global and project configuration merges discovered `.opencode/` configuration files from ancestors to the current workspace root [packages/core/src/plugin/skill/opencode.md:80-91]().

**Sources:** `packages/core/src/plugin/skill/opencode.md:1-144`, `.opencode/skills/component-tests/SKILL.md`, `.opencode/skills/tui-tests/SKILL.md`

---

## 3. Linting, Quality Enforcement & Script Automation

Code quality checks, linter rules (including `ast-grep` and `oxlint` configurations), and script automations are hosted across package scripts and repository validation workflows.

### Verification Procedures
Contributors verify changes by running tests and typechecks directly inside the affected package workspace rather than the root using Turbo-managed pipelines [turbo.json:17-67]():
```bash
cd packages/core
bun run test
bun typecheck
```

### Protocol and Client Generation
After changing the public Protocol or Server `HttpApi`, developers must run `bun run generate` from `packages/client` [AGENTS.md:1-1](). Generated client files must never be edited directly [AGENTS.md:1-1]().

**Sources:** `AGENTS.md:1-3`, `turbo.json:1-68`

---

## 4. GitHub Automation Workflows & Repository Integrations

GitHub Actions automate issue triage, pull request standards compliance, duplicate detection, code reviews, and dependency validation across CI pipelines.

### PR Standards Workflow (`pr-standards.yml`)
The `.github/workflows/pr-standards.yml` action checks pull request titles for conventional commit prefixes and verifies linked closing issues via GitHub's GraphQL API (`closingIssuesReferences`) or body tags (`Closes #123`). Non-compliant PRs receive automated labeling and explanatory feedback comments.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Pull Request Title Validation"]
      B["Closing Issue Verification"]
      C["Duplicate Issue Detection"]
    end

    subgraph "Code Entity Space"
      D[".github/workflows/check-test.yml"]:::file
      E["turbo.json"]:::file
    end

    A --> D
    B --> D
    C --> E

    classDef file fill:none,stroke:#333,stroke-width:2px;
```
*Diagram 3: Automation workflows connecting validation policies to CI check infrastructure.*

**Sources:** `turbo.json:1-68`, `AGENTS.md:39-46`

---

# Page: Core Runtime (packages/core)

# Core Runtime (packages/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config.ts](packages/core/src/config.ts)
- [packages/core/src/config/normalize.ts](packages/core/src/config/normalize.ts)
- [packages/core/src/config/plugin/agent.ts](packages/core/src/config/plugin/agent.ts)
- [packages/core/src/config/plugin/command.ts](packages/core/src/config/plugin/command.ts)
- [packages/core/src/config/plugin/compaction.ts](packages/core/src/config/plugin/compaction.ts)
- [packages/core/src/config/plugin/reference.ts](packages/core/src/config/plugin/reference.ts)
- [packages/core/src/config/plugin/skill.ts](packages/core/src/config/plugin/skill.ts)
- [packages/core/src/flag.ts](packages/core/src/flag.ts)
- [packages/core/src/session/compaction.ts](packages/core/src/session/compaction.ts)
- [packages/core/src/session/model-request.ts](packages/core/src/session/model-request.ts)
- [packages/core/src/session/runner/llm.ts](packages/core/src/session/runner/llm.ts)
- [packages/core/src/session/runner/publish-llm-event.ts](packages/core/src/session/runner/publish-llm-event.ts)
- [packages/core/src/session/runner/step.ts](packages/core/src/session/runner/step.ts)
- [packages/core/src/session/runner/to-llm-message.ts](packages/core/src/session/runner/to-llm-message.ts)
- [packages/core/src/session/title.ts](packages/core/src/session/title.ts)
- [packages/core/src/v1/config/migrate.ts](packages/core/src/v1/config/migrate.ts)
- [packages/core/src/v1/config/provider.ts](packages/core/src/v1/config/provider.ts)
- [packages/core/src/wellknown.ts](packages/core/src/wellknown.ts)
- [packages/core/src/wellknown/plugin.ts](packages/core/src/wellknown/plugin.ts)
- [packages/core/test/config/agent.test.ts](packages/core/test/config/agent.test.ts)
- [packages/core/test/config/command.test.ts](packages/core/test/config/command.test.ts)
- [packages/core/test/config/compaction.test.ts](packages/core/test/config/compaction.test.ts)
- [packages/core/test/config/config.test.ts](packages/core/test/config/config.test.ts)
- [packages/core/test/config/normalization.test.ts](packages/core/test/config/normalization.test.ts)
- [packages/core/test/config/reload.test.ts](packages/core/test/config/reload.test.ts)
- [packages/core/test/config/skill.test.ts](packages/core/test/config/skill.test.ts)
- [packages/core/test/fixture/config-nodes.ts](packages/core/test/fixture/config-nodes.ts)
- [packages/core/test/flag.test.ts](packages/core/test/flag.test.ts)
- [packages/core/test/session-compact.test.ts](packages/core/test/session-compact.test.ts)
- [packages/core/test/session-compaction.test.ts](packages/core/test/session-compaction.test.ts)
- [packages/core/test/session-model-request-hooks.test.ts](packages/core/test/session-model-request-hooks.test.ts)
- [packages/core/test/session-model-request.test.ts](packages/core/test/session-model-request.test.ts)
- [packages/core/test/session-native-compaction.test.ts](packages/core/test/session-native-compaction.test.ts)
- [packages/core/test/session-runner-message.test.ts](packages/core/test/session-runner-message.test.ts)
- [packages/core/test/session-runner-recorded.test.ts](packages/core/test/session-runner-recorded.test.ts)
- [packages/core/test/session-runner-tool-events.test.ts](packages/core/test/session-runner-tool-events.test.ts)
- [packages/core/test/session-runner.test.ts](packages/core/test/session-runner.test.ts)
- [packages/core/test/session-step.test.ts](packages/core/test/session-step.test.ts)
- [packages/core/test/session-title.test.ts](packages/core/test/session-title.test.ts)
- [packages/core/test/wellknown.test.ts](packages/core/test/wellknown.test.ts)
- [packages/schema/src/config/agent.ts](packages/schema/src/config/agent.ts)
- [packages/schema/src/config/experimental.ts](packages/schema/src/config/experimental.ts)
- [packages/schema/src/config/flag.ts](packages/schema/src/config/flag.ts)
- [packages/schema/src/config/formatter.ts](packages/schema/src/config/formatter.ts)
- [packages/schema/src/config/lsp.ts](packages/schema/src/config/lsp.ts)

</details>



The Core Runtime (`packages/core`) is the foundational Effect-based engine powering OpenCode sessions, tool executions, AI provider integrations, configuration loading, and persistence [packages/core/package.json:1-139](). Built on top of the Effect concurrency and service model, it orchestrates lifecycle management across independent location contexts, supervising plugins [packages/core/src/plugin/supervisor.ts:124-162](), managing filesystem watchers, and coordinating the LLM execution loop [packages/core/src/session/runner/llm.ts:43-61]().

This page provides a high-level overview of the core runtime subsystems. For deep technical details, follow the links to the individual child pages below.

---

## Architecture & Service Layering

The core runtime uses Effect services and layers (`LayerNode`, `LayerMap`) to instantiate and supervise domain services [packages/core/src/plugin/internal.ts:108-158](). Services such as `Session.Service`, `Tool.Service`, `Config.Service`, and `Plugin.Service` are scoped within instance boundaries or globally shared depending on their lifecycle requirements [packages/core/src/config.ts:73-82]().

### Core Runtime Service Dependency Diagram

```mermaid
graph TB
    subgraph LocationServiceMap["Location Service Map"]
        LocationSvc["Location.Service<br/>(packages/core/src/location.ts)"]
        InstanceLayer["Instance.layer<br/>(packages/core/src/instance.ts)"]
    end

    subgraph CoreServices["Core Service Graph"]
        ConfigSvc["Config.Service<br/>(packages/core/src/config.ts)"]
        PluginSvc["Plugin.Service<br/>(packages/core/src/plugin.ts)"]
        SessionSvc["Session.Service<br/>(packages/core/src/session.ts)"]
        ToolSvc["Tool.Service<br/>(packages/core/src/tool.ts)"]
        DbSvc["Database.Service<br/>(packages/core/src/database/database.ts)"]
    end

    LocationServiceMap --> InstanceLayer
    InstanceLayer --> ConfigSvc
    ConfigSvc --> PluginSvc
    PluginSvc --> SessionSvc
    SessionSvc --> ToolSvc
    SessionSvc --> DbSvc
```

Sources: [packages/core/src/plugin/internal.ts:108-158](), [packages/core/src/config.ts:73-82]()

---

## Subsystem Overview

### 2.1. Session Model & Event Sourcing
Session management governs conversational state, message history, and durable event logs [packages/core/src/session/runner/llm.ts:63-80](). It handles project context, inbox queues, projectors, message updaters, and session forking or reverting.
- For details on the session lifecycle, durable events, and store mechanics, see [Session Model & Event Sourcing](#2.1).
- For details on the step loop and LLM execution, see [Session Runner & LLM Execution Loop](#2.1.1).
- For details on context assembly and compaction, see [Compaction & Context Management](#2.1.2).

Sources: [packages/core/src/session/runner/llm.ts:43-80]()

### 2.2. Configuration System
The configuration engine handles schema-driven validation, loading, environment variable overrides (`ConfigVariable.substitute`), normalization, v1 migration rules, and well-known path resolution for project and global settings [packages/core/src/config.ts:119-145](), [packages/core/src/v1/config/migrate.ts:113-139](). It supports substitutions for environment variables (`{env:VAR}`) and file contents (`{file:path}`) within configuration files.
- For details, see [Configuration System](#2.2).

Sources: [packages/core/src/config.ts:119-145](), [packages/core/src/v1/config/migrate.ts:113-139]()

### 2.3. Tool System & Permissions
Tools provide capabilities like reading, writing, editing, file patching, searching (`grep`, `glob`), shell execution, web fetching, search, subagents, and skills [packages/core/test/session-runner.test.ts:61-67](). Permissions evaluate tool safety and enforce user confirmations.
- For details, see [Tool System & Permissions](#2.3).

Sources: [packages/core/test/session-runner.test.ts:61-67]()

### 2.4. Agents, Skills & Commands
Agents define AI personas and execution modes (such as plan mode) [packages/core/src/config/plugin/agent.ts:75-108](). Skills discovery parses `SKILL.md` bundles, and command registries map user slash commands and subagent jobs.
- For details, see [Agents, Skills & Commands](#2.4).

Sources: [packages/core/src/config/plugin/agent.ts:75-108]()

### 2.5. Plugin System
The plugin supervisor and host manage internal registries, local plugin loading, npm package integration, and effect/promise APIs with robust supervisor reload strategies [packages/core/src/plugin/supervisor.ts:19-122](), [packages/core/src/plugin/internal.ts:108-158]().
- For details, see [Plugin System](#2.5).

Sources: [packages/core/src/plugin/supervisor.ts:19-122](), [packages/core/src/plugin/internal.ts:108-158]()

### 2.6. MCP Integration
Model Context Protocol (MCP) clients support external tool servers, OAuth authentication flows, MCP-backed web search, and interactive TUI dialogs [packages/core/src/v1/config/migrate.ts:84-111]().
- For details, see [MCP Integration](#2.6).

Sources: [packages/core/src/v1/config/migrate.ts:84-111]()

### 2.7. Filesystem, Search & Projects
The filesystem service manages file operations, ripgrep binary integration, watchers, and workspace/project location resolution [packages/core/src/config.ts:123-130]().
- For details, see [Filesystem, Search & Projects](#2.7).

Sources: [packages/core/src/config.ts:123-130]()

### 2.8. Persistence: Database & Migrations
Persistence is driven by SQLite (supporting Bun, Node, and Workerd drivers) via `drizzle-orm`, with schema migrations, v1 data migration handlers, and KV store utilities [packages/core/package.json:33-76]().
- For details, see [Persistence: Database & Migrations](#2.8).

Sources: [packages/core/package.json:33-76]()

### 2.9. CodeMode Interpreter
The CodeMode package provides a sandboxed JavaScript interpreter with custom stdlib and dynamic tool schema generation for programmatic agent execution [packages/core/test/session-runner.test.ts:104-106]().
- For details, see [CodeMode Interpreter](#2.9).

Sources: [packages/core/test/session-runner.test.ts:104-106]()

---

## Bridging Natural Language Space & Code Entities

The following diagrams associate natural language operations with their corresponding core runtime entities and files.

### Natural Language to Core Runtime Execution

```mermaid
graph LR
  subgraph NaturalLanguageSpace
    UserSession[""Start new session & execute turn""]
    UserPlugin[""Reload local plugin on file change""]
    UserConfig[""Load workspace configuration""]
  end

  subgraph CodeEntitySpace
    SessionDrain["SessionRunnerLLM.drain<br/>(packages/core/src/session/runner/llm.ts)"]
    PluginSupervisor["PluginSupervisor<br/>(packages/core/src/plugin/supervisor.ts)"]
    ConfigSvc["Config.Service<br/>(packages/core/src/config.ts)"]
  end

  UserSession --> SessionDrain
  UserPlugin --> PluginSupervisor
  UserConfig --> ConfigSvc
```

Sources: [packages/core/src/session/runner/llm.ts:63-75](), [packages/core/src/config.ts:33-36]()

### Natural Language to Advanced Compaction & Tools

```mermaid
graph LR
  subgraph NaturalLanguageSpace
    UserCompact[""Compact session context overflow""]
    UserTool[""Execute tool with permission check""]
  end

  subgraph CodeEntitySpace
    SessionCompaction["SessionCompaction.compact<br/>(packages/core/src/session/compaction.ts)"]
    ModelRequest["SessionModelRequest.Prepared<br/>(packages/core/src/session/model-request.ts)"]
  end

  UserCompact --> SessionCompaction
  UserTool --> ModelRequest
```

Sources: [packages/core/src/session/compaction.ts:71-73](), [packages/core/src/session/model-request.ts:70-79]()

---

# Page: Session Model & Event Sourcing

# Session Model & Event Sourcing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/src/composer/attachments/attachments.ts](packages/app/src/composer/attachments/attachments.ts)
- [packages/app/src/composer/attachments/destination.ts](packages/app/src/composer/attachments/destination.ts)
- [packages/app/src/composer/attachments/upload-machine.ts](packages/app/src/composer/attachments/upload-machine.ts)
- [packages/app/src/composer/attachments/uploads.test.ts](packages/app/src/composer/attachments/uploads.test.ts)
- [packages/app/src/composer/attachments/uploads.tsx](packages/app/src/composer/attachments/uploads.tsx)
- [packages/app/src/composer/editor/mention-search-machine.test.ts](packages/app/src/composer/editor/mention-search-machine.test.ts)
- [packages/app/src/composer/editor/mention-search-machine.ts](packages/app/src/composer/editor/mention-search-machine.ts)
- [packages/app/test-browser/composer-attachment-errors.test.tsx](packages/app/test-browser/composer-attachment-errors.test.tsx)
- [packages/app/test-browser/composer-attachment-ownership.test.tsx](packages/app/test-browser/composer-attachment-ownership.test.tsx)
- [packages/cli/src/shutdown-deadline.ts](packages/cli/src/shutdown-deadline.ts)
- [packages/cli/test/fixture/shutdown-hang.ts](packages/cli/test/fixture/shutdown-hang.ts)
- [packages/cli/test/shutdown-deadline.test.ts](packages/cli/test/shutdown-deadline.test.ts)
- [packages/client/src/effect/api/api.ts](packages/client/src/effect/api/api.ts)
- [packages/client/src/effect/generated/client.ts](packages/client/src/effect/generated/client.ts)
- [packages/client/src/promise/generated/client.ts](packages/client/src/promise/generated/client.ts)
- [packages/client/src/promise/generated/types.ts](packages/client/src/promise/generated/types.ts)
- [packages/client/src/solid/data.ts](packages/client/src/solid/data.ts)
- [packages/client/test/effect.test.ts](packages/client/test/effect.test.ts)
- [packages/client/test/promise.test.ts](packages/client/test/promise.test.ts)
- [packages/client/test/solid-data.test.ts](packages/client/test/solid-data.test.ts)
- [packages/client/test/solid-refresh.test.ts](packages/client/test/solid-refresh.test.ts)
- [packages/core/src/config/plugin/instruction.ts](packages/core/src/config/plugin/instruction.ts)
- [packages/core/src/file-retention.ts](packages/core/src/file-retention.ts)
- [packages/core/src/instruction-discovery.ts](packages/core/src/instruction-discovery.ts)
- [packages/core/src/mime.ts](packages/core/src/mime.ts)
- [packages/core/src/session.ts](packages/core/src/session.ts)
- [packages/core/src/session/command.ts](packages/core/src/session/command.ts)
- [packages/core/src/session/history.ts](packages/core/src/session/history.ts)
- [packages/core/src/session/inbox.ts](packages/core/src/session/inbox.ts)
- [packages/core/src/session/instruction-entry.ts](packages/core/src/session/instruction-entry.ts)
- [packages/core/src/session/instruction-state.ts](packages/core/src/session/instruction-state.ts)
- [packages/core/src/session/message-updater.ts](packages/core/src/session/message-updater.ts)
- [packages/core/src/session/projector.ts](packages/core/src/session/projector.ts)
- [packages/core/src/session/prompt.ts](packages/core/src/session/prompt.ts)
- [packages/core/src/tool-output.ts](packages/core/src/tool-output.ts)
- [packages/core/src/tool/plugin/mcp-resource.ts](packages/core/src/tool/plugin/mcp-resource.ts)
- [packages/core/src/util/which.ts](packages/core/src/util/which.ts)
- [packages/core/test/config/snapshot.test.ts](packages/core/test/config/snapshot.test.ts)
- [packages/core/test/config/tool-output.test.ts](packages/core/test/config/tool-output.test.ts)
- [packages/core/test/effect/cross-spawn-spawner.test.ts](packages/core/test/effect/cross-spawn-spawner.test.ts)
- [packages/core/test/fixture/app-execution-alias.ts](packages/core/test/fixture/app-execution-alias.ts)
- [packages/core/test/instruction-discovery.test.ts](packages/core/test/instruction-discovery.test.ts)
- [packages/core/test/instruction-state.test.ts](packages/core/test/instruction-state.test.ts)
- [packages/core/test/mime.test.ts](packages/core/test/mime.test.ts)
- [packages/core/test/session-create.test.ts](packages/core/test/session-create.test.ts)
- [packages/core/test/session-projector.test.ts](packages/core/test/session-projector.test.ts)
- [packages/core/test/session-prompt.test.ts](packages/core/test/session-prompt.test.ts)
- [packages/core/test/shell-cleanup.test.ts](packages/core/test/shell-cleanup.test.ts)
- [packages/core/test/tool-output.test.ts](packages/core/test/tool-output.test.ts)
- [packages/core/test/util/which.test.ts](packages/core/test/util/which.test.ts)
- [packages/protocol/openapi.json](packages/protocol/openapi.json)
- [packages/protocol/src/groups/session.ts](packages/protocol/src/groups/session.ts)
- [packages/protocol/test/event.test.ts](packages/protocol/test/event.test.ts)
- [packages/schema/src/event-manifest.ts](packages/schema/src/event-manifest.ts)
- [packages/schema/src/instruction-entry.ts](packages/schema/src/instruction-entry.ts)
- [packages/schema/src/session-event.ts](packages/schema/src/session-event.ts)
- [packages/schema/src/session-message.ts](packages/schema/src/session-message.ts)
- [packages/schema/test/event-manifest.test.ts](packages/schema/test/event-manifest.test.ts)
- [packages/server/src/handlers/session.ts](packages/server/src/handlers/session.ts)
- [packages/util/src/cross-spawn-spawner.ts](packages/util/src/cross-spawn-spawner.ts)
- [packages/util/src/effect/layer-node.ts](packages/util/src/effect/layer-node.ts)
- [packages/util/src/flock.ts](packages/util/src/flock.ts)
- [packages/util/src/fs-util.ts](packages/util/src/fs-util.ts)
- [packages/util/src/glob.ts](packages/util/src/glob.ts)
- [packages/util/src/teardown.ts](packages/util/src/teardown.ts)

</details>



## Purpose & Scope

The Session Model & Event Sourcing subsystem manages the lifecycle, persistence, event logs, and state projections of conversation threads in OpenCode. Built around an Effect-based service architecture within `packages/core/src/session.ts` [packages/core/src/session.ts:1-70](), the system treats sessions as event-sourced aggregates. User inputs, system messages, tool executions, and compactions are captured as durable events and projected into relational SQLite tables via Drizzle ORM.

This page provides a high-level overview of session services, durable event logging, the inbox queueing model, state projectors, message updates, forking, and history management.

For detailed coverage of specific subsystems, see:
- For the LLM execution loop, model requests, and error mapping, see [Session Runner & LLM Execution Loop](#2.1.1).
- For token budgeting, shrinking, and context compaction, see [Compaction & Context Management](#2.1.2).

Sources:
- [packages/core/src/session.ts:1-70]()

---

## Session Lifecycle & Store

Sessions are isolated conversation threads linked to projects and locations. The `Session.Service` interface defines core operations for creating, listing, viewing, forking, and removing sessions [packages/core/src/session.ts:126-144](). Sessions use unique identifiers (`SessionSchema.ID`) for ordering in UI clients [packages/client/src/promise/generated/types.ts:54](). The underlying store coordinates persistence across queries, filters, and message pagination [packages/core/src/session.ts:84]().

### Natural Language to Code Entity Mapping (Sessions)

This diagram maps high-level session concepts to their corresponding Effect services and schema definitions in `packages/core`.

Title: "Session Architecture Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        Sess[""Conversation Session""]
        Store[""Session Storage & Listing""]
        Trans[""Session Import & Export""]
    end

    subgraph "Code Entity Space"
        Svc[""Session.Interface (packages/core/src/session.ts)""]
        St[""SessionStore (packages/core/src/session/store.ts)""]
        Tbl[""SessionTable (packages/core/src/session/sql.ts)""]
    end

    Sess --- Svc
    Store --- St
    Store --- Tbl
```

Sources:
- [packages/core/src/session.ts:84-144]()
- [packages/client/src/promise/generated/types.ts:54]()

---

## Durable Event Sourcing & Projector

OpenCode sessions rely on an event-sourced architecture where state mutations are published to an event bus (`Bus.Service`) and materialized into relational tables by `SessionProjector` [packages/core/src/session/projector.ts:8-19]().

The session log replays durable session events after an optional cursor, emitting synchronization markers and supporting real-time event streaming via Server-Sent Events (SSE).

### Natural Language to Code Entity Mapping (Events)

This diagram associates event sourcing concepts with their implementation modules in the core runtime.

Title: "Event Sourcing & Projection Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        EvLog[""Durable Event Log""]
        Proj[""State Projector""]
        Updt[""Message Updater""]
    end

    subgraph "Code Entity Space"
        BusSvc[""Bus.Service (packages/core/src/bus.ts)""]
        PrjSvc[""SessionProjector (packages/core/src/session/projector.ts)""]
        UpdSvc[""SessionMessageUpdater (packages/core/src/session/message-updater.ts)""]
    end

    EvLog --- BusSvc
    Proj --- PrjSvc
    Updt --- UpdSvc
```

Sources:
- [packages/core/src/session/projector.ts:8-19]()

---

## Inbox, Queueing & Steering

The session inbox (`SessionInbox`) manages incoming prompts, synthetic inputs, compaction barriers, and moves before they are projected into active conversation history.

Admitted work can be steered, queued, or cancelled through explicit inbox methods (`steerInbox`, `queueInbox`, `cancelInbox`), allowing fine-grained control over execution flow when an agent is busy. The `SessionInboxDelivery` type defines the delivery mechanisms for inbox items [packages/client/src/promise/generated/types.ts:96]().

Sources:
- [packages/client/src/promise/generated/types.ts:96]()
- [packages/protocol/src/groups/session.ts:67-72]()

---

## Message Updater, Forking & Revert

Sessions support branching and historical rollback via forking and diffing:
- **Forking:** `session.fork` duplicates session state and copies messages up to a specific boundary message, deriving a new session record [packages/core/src/session.ts:136-138](), [packages/core/src/session/projector.ts:121-185]().
- **Diffing:** `session.diff` computes structured file diffs across turns or message ranges using snapshot and VCS integrations [packages/core/src/session.ts:166-170]().

Sources:
- [packages/core/src/session.ts:136-170]()
- [packages/core/src/session/projector.ts:121-185]()

---

## Child Pages & Detailed Documentation

- [Session Runner & LLM Execution Loop](#2.1.1) — Covers `SessionRunnerLLM` drain/step loop, model-request construction, retries, error mapping, LLM event publishing, snapshots and git integration.
- [Compaction & Context Management](#2.1.2) — Covers summary vs native compaction, context assembly, instructions discovery, token budgeting and overflow shrinking.

Sources:
- [packages/core/src/session.ts:1-170]()

---

# Page: Session Runner & LLM Execution Loop

# Session Runner & LLM Execution Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/protocols/open-responses-channel.ts](packages/ai/src/protocols/open-responses-channel.ts)
- [packages/ai/src/protocols/open-responses-continuation.ts](packages/ai/src/protocols/open-responses-continuation.ts)
- [packages/ai/src/provider-error.ts](packages/ai/src/provider-error.ts)
- [packages/ai/src/route/executor-service.ts](packages/ai/src/route/executor-service.ts)
- [packages/ai/src/route/executor.ts](packages/ai/src/route/executor.ts)
- [packages/ai/src/route/transport/websocket.ts](packages/ai/src/route/transport/websocket.ts)
- [packages/ai/src/schema/errors.ts](packages/ai/src/schema/errors.ts)
- [packages/ai/test/executor.test.ts](packages/ai/test/executor.test.ts)
- [packages/ai/test/provider-error.test.ts](packages/ai/test/provider-error.test.ts)
- [packages/ai/test/provider/open-responses-errors.test.ts](packages/ai/test/provider/open-responses-errors.test.ts)
- [packages/ai/test/schema.test.ts](packages/ai/test/schema.test.ts)
- [packages/core/src/aisdk.ts](packages/core/src/aisdk.ts)
- [packages/core/src/effect/app-node-platform.ts](packages/core/src/effect/app-node-platform.ts)
- [packages/core/src/effect/websocket-constructor.ts](packages/core/src/effect/websocket-constructor.ts)
- [packages/core/src/job.ts](packages/core/src/job.ts)
- [packages/core/src/kv.ts](packages/core/src/kv.ts)
- [packages/core/src/plugin/provider/chatgpt.ts](packages/core/src/plugin/provider/chatgpt.ts)
- [packages/core/src/plugin/provider/claude-agent/integration.ts](packages/core/src/plugin/provider/claude-agent/integration.ts)
- [packages/core/src/plugin/provider/credential-settings.ts](packages/core/src/plugin/provider/credential-settings.ts)
- [packages/core/src/plugin/provider/dynamic.ts](packages/core/src/plugin/provider/dynamic.ts)
- [packages/core/src/plugin/provider/gitlab.ts](packages/core/src/plugin/provider/gitlab.ts)
- [packages/core/src/plugin/provider/openai-context-caps.ts](packages/core/src/plugin/provider/openai-context-caps.ts)
- [packages/core/src/plugin/provider/sap-ai-core.ts](packages/core/src/plugin/provider/sap-ai-core.ts)
- [packages/core/src/plugin/provider/sdk-factory.ts](packages/core/src/plugin/provider/sdk-factory.ts)
- [packages/core/src/plugin/provider/snowflake-cortex.ts](packages/core/src/plugin/provider/snowflake-cortex.ts)
- [packages/core/src/session/background.ts](packages/core/src/session/background.ts)
- [packages/core/src/session/compaction.ts](packages/core/src/session/compaction.ts)
- [packages/core/src/session/execution.ts](packages/core/src/session/execution.ts)
- [packages/core/src/session/execution/restart.ts](packages/core/src/session/execution/restart.ts)
- [packages/core/src/session/execution/subagent-report.ts](packages/core/src/session/execution/subagent-report.ts)
- [packages/core/src/session/model-request.ts](packages/core/src/session/model-request.ts)
- [packages/core/src/session/model-transport.ts](packages/core/src/session/model-transport.ts)
- [packages/core/src/session/run-coordinator.ts](packages/core/src/session/run-coordinator.ts)
- [packages/core/src/session/runner/llm.ts](packages/core/src/session/runner/llm.ts)
- [packages/core/src/session/runner/publish-llm-event.ts](packages/core/src/session/runner/publish-llm-event.ts)
- [packages/core/src/session/runner/retry.ts](packages/core/src/session/runner/retry.ts)
- [packages/core/src/session/runner/step.ts](packages/core/src/session/runner/step.ts)
- [packages/core/src/session/runner/to-llm-message.ts](packages/core/src/session/runner/to-llm-message.ts)
- [packages/core/src/session/store.ts](packages/core/src/session/store.ts)
- [packages/core/src/session/subagent-completion.ts](packages/core/src/session/subagent-completion.ts)
- [packages/core/src/session/subagent-job.ts](packages/core/src/session/subagent-job.ts)
- [packages/core/src/session/title.ts](packages/core/src/session/title.ts)
- [packages/core/src/session/to-session-error.ts](packages/core/src/session/to-session-error.ts)
- [packages/core/src/shell.ts](packages/core/src/shell.ts)
- [packages/core/src/shell/result.ts](packages/core/src/shell/result.ts)
- [packages/core/src/shell/select.ts](packages/core/src/shell/select.ts)
- [packages/core/src/tool/plugin/image-generate.ts](packages/core/src/tool/plugin/image-generate.ts)
- [packages/core/src/tool/plugin/shell.ts](packages/core/src/tool/plugin/shell.ts)
- [packages/core/src/tool/plugin/subagent.ts](packages/core/src/tool/plugin/subagent.ts)
- [packages/core/test/aisdk.test.ts](packages/core/test/aisdk.test.ts)
- [packages/core/test/config/compaction.test.ts](packages/core/test/config/compaction.test.ts)
- [packages/core/test/config/shell.test.ts](packages/core/test/config/shell.test.ts)
- [packages/core/test/effect-app-node-platform.test.ts](packages/core/test/effect-app-node-platform.test.ts)
- [packages/core/test/job.test.ts](packages/core/test/job.test.ts)
- [packages/core/test/kv.test.ts](packages/core/test/kv.test.ts)
- [packages/core/test/plugin/provider-chatgpt.test.ts](packages/core/test/plugin/provider-chatgpt.test.ts)
- [packages/core/test/plugin/provider-snowflake-cortex.test.ts](packages/core/test/plugin/provider-snowflake-cortex.test.ts)
- [packages/core/test/session-background.test.ts](packages/core/test/session-background.test.ts)
- [packages/core/test/session-compact.test.ts](packages/core/test/session-compact.test.ts)
- [packages/core/test/session-compaction.test.ts](packages/core/test/session-compaction.test.ts)
- [packages/core/test/session-error.test.ts](packages/core/test/session-error.test.ts)
- [packages/core/test/session-execution.test.ts](packages/core/test/session-execution.test.ts)
- [packages/core/test/session-model-request-hooks.test.ts](packages/core/test/session-model-request-hooks.test.ts)
- [packages/core/test/session-model-request.test.ts](packages/core/test/session-model-request.test.ts)
- [packages/core/test/session-model-transport-live.test.ts](packages/core/test/session-model-transport-live.test.ts)
- [packages/core/test/session-model-transport.test.ts](packages/core/test/session-model-transport.test.ts)
- [packages/core/test/session-native-compaction.test.ts](packages/core/test/session-native-compaction.test.ts)
- [packages/core/test/session-run-coordinator.test.ts](packages/core/test/session-run-coordinator.test.ts)
- [packages/core/test/session-runner-message.test.ts](packages/core/test/session-runner-message.test.ts)
- [packages/core/test/session-runner-recorded.test.ts](packages/core/test/session-runner-recorded.test.ts)
- [packages/core/test/session-runner-tool-events.test.ts](packages/core/test/session-runner-tool-events.test.ts)
- [packages/core/test/session-runner.test.ts](packages/core/test/session-runner.test.ts)
- [packages/core/test/session-shell.test.ts](packages/core/test/session-shell.test.ts)
- [packages/core/test/session-step.test.ts](packages/core/test/session-step.test.ts)
- [packages/core/test/session-title.test.ts](packages/core/test/session-title.test.ts)
- [packages/core/test/shell.test.ts](packages/core/test/shell.test.ts)
- [packages/core/test/subagent-completion.test.ts](packages/core/test/subagent-completion.test.ts)
- [packages/core/test/subagent-idle-e2e.test.ts](packages/core/test/subagent-idle-e2e.test.ts)
- [packages/core/test/subagent-report.test.ts](packages/core/test/subagent-report.test.ts)
- [packages/core/test/tool-shell.test.ts](packages/core/test/tool-shell.test.ts)
- [packages/core/test/tool-subagent.test.ts](packages/core/test/tool-subagent.test.ts)
- [packages/plugin/src/effect/storage.ts](packages/plugin/src/effect/storage.ts)
- [packages/protocol/src/groups/shell.ts](packages/protocol/src/groups/shell.ts)
- [packages/schema/src/shell.ts](packages/schema/src/shell.ts)
- [packages/server/src/handlers/shell.ts](packages/server/src/handlers/shell.ts)
- [services/site/src/docs/content/mcp-servers.mdx](services/site/src/docs/content/mcp-servers.mdx)
- [services/site/src/docs/content/permissions.mdx](services/site/src/docs/content/permissions.mdx)
- [services/site/src/docs/content/tools.mdx](services/site/src/docs/content/tools.mdx)

</details>



### Purpose & Scope
This page details the implementation of the core session execution engine within OpenCode, specifically the `SessionRunnerLLM` service (`[packages/core/src/session/runner/llm.ts:1-60]()`). It covers the drain and step event-loop, model-request compilation (`[packages/core/src/session/model-request.ts:1-48]()`), transient retry logic, error mapping (`[packages/core/src/session/to-session-error.ts:1-40]()`), real-time LLM event publishing (`[packages/core/src/session/runner/publish-llm-event.ts:105-136]()`), and snapshot integration with git workflows (`[packages/core/src/snapshot.ts:1-50]()`).

---

### Drain & Step Execution Loop (`SessionRunnerLLM`)

The session execution loop is orchestrated by `SessionRunnerLLM`, which consumes items from the session inbox, manages execution steps, drives tool calls, and handles mid-stream interruptions or compactions (`[packages/core/src/session/runner/llm.ts:54-144]()`).

When a drain request is triggered via `SessionRunner.drain()`, the service evaluates pending promotable items in the session inbox (`[packages/core/src/session/runner/llm.ts:64-77]()`). Once active, it enters an uninterruptible mask loop (`advanceToStep`) that checks location liveness and synchronizes control actions like manual compactions or workspace moves (`[packages/core/src/session/runner/llm.ts:82-115]()`).

Diagram: Natural Language Space to Code Entity Space for Drain Execution
```mermaid
graph TD
  DrainTrigger["DrainTrigger"] --> Drain["SessionRunner.drain()"]
  Drain --> NextPromotable["SessionInbox.nextPromotable()"]
  NextPromotable --> AwaitActivation["Plugin.awaitActivation"]
  AwaitActivation --> AdvanceToStep["SessionRunnerLLM.advanceToStep()"]
  AdvanceToStep --> IsClosed["LocationLifecycle.isClosed()"]
  IsClosed -->|Active| Serialized["SessionInbox.serialized()"]
  Serialized --> Compact["SessionCompaction.compact()"]
  Serialized --> CompactionReq["SessionModelRequest.compaction()"]
```
Sources: `[packages/core/src/session/runner/llm.ts:54-144]()`

If an incomplete stream or interruption occurs, the runner appends continuation markers to maintain conversational continuity without re-processing completed parts (`[packages/core/src/session/runner/llm.ts:37-42]()`).

Sources: `[packages/core/src/session/runner/llm.ts:37-144]()`

---

### Model-Request Construction (`SessionModelRequest`)

Before dispatching prompts to model providers, OpenCode compiles session histories, system instructions, and tool definitions into a normalized `LLMRequest` object using `SessionModelRequest` (`[packages/core/src/session/model-request.ts:1-48]()`).

The core transcript builder (`baseTranscript`) aggregates system prompts from agent specifications, injected instruction files, and initial session metadata, then maps historical messages via `toLLMMessages` (`[packages/core/src/session/model-request.ts:106-129]()`, `[packages/core/src/session/runner/to-llm-message.ts:142-177]()`).

Diagram: Natural Language Space to Code Entity Space for Model Request Building
```mermaid
graph TD
  TranscriptAssembly["TranscriptAssembly"] --> ModelRequest["SessionModelRequest"]
  ModelRequest --> BaseTranscript["SessionModelRequest.baseTranscript()"]
  BaseTranscript --> AgentInfo["Agent.Info"]
  BaseTranscript --> SystemPrompt["SessionSystemPrompt.make()"]
  BaseTranscript --> ToLLMMessages["toLLMMessages()"]
  ToLLMMessages --> LLMRequestOutput["LLMRequest"]
```
Sources: `[packages/core/src/session/model-request.ts:106-129]()`, `[packages/core/src/session/runner/to-llm-message.ts:142-177]()`

Token limits and output budgets are dynamically computed using `outputLimit`, which evaluates model context caps, measured/estimated prompt tokens, and reserves room for final responses and summaries (`[packages/core/src/session/model-request.ts:96-104]()`). Media assets (images, audio, PDFs) are validated against model capability definitions and stripped or removed if unsupported (`[packages/core/src/session/model-request.ts:141-156]()`).

Sources: `[packages/core/src/session/model-request.ts:96-156]()`

---

### Retries, Error Mapping, and Provider Failures

When interacting with LLM providers, failures can occur due to rate limiting, context overflows, or provider internal errors. OpenCode classifies these errors to determine whether a request can be safely retried (`[packages/ai/src/provider-error.ts:72-87]()`).

Context overflows are detected via pattern matchers that inspect error messages for threshold breaches, triggering automatic or manual compaction flows (`[packages/core/src/session/compaction.ts:59-64]()`). Raw errors are mapped into standardized session error structures via `toSessionError` (`[packages/core/src/session/to-session-error.ts:1-40]()`).

Sources: `[packages/ai/src/provider-error.ts:72-87]()`, `[packages/core/src/session/compaction.ts:59-64]()`, `[packages/core/src/session/to-session-error.ts:1-40]()`

---

### LLM Event Publishing (`createLLMEventPublisher`)

During step execution, streaming responses and tool invocations emit fine-grained events via `createLLMEventPublisher` (`[packages/core/src/session/runner/publish-llm-event.ts:105-136]()`). 

The publisher maintains thread-safe synchronization between concurrent provider output processing and tool execution fibers. Two concurrency invariants govern this design:
1. **Synchronous State Marking**: State updates (such as `tool.settled` or `stepStarted`) must be marked synchronously before any `await` or `yield` to preserve atomicity under cooperative scheduling (`[packages/core/src/session/runner/publish-llm-event.ts:97-104]()`).
2. **Event Sequencing**: Cross-source ordering relies on per-source monotonic sequences rather than global locks (`[packages/core/src/session/runner/publish-llm-event.ts:97-104]()`).

Diagram: Event Publishing Architecture
```mermaid
graph TD
  LLMStreamOutput["LLMStreamOutput"] --> LLMEvent["LLMEvent"]
  LLMEvent --> Publisher["createLLMEventPublisher()"]
  Publisher -->|SessionEvent.Step.Started| BusService["Bus.Service"]
  Publisher -->|SessionEvent.Step.Streamed| BusService
  Publisher -->|Tool Execution| ToolExecute["Tool.Snapshot.execute()"]
  ToolExecute --> SessionMessage["SessionMessage"]
```
Sources: `[packages/core/src/session/runner/publish-llm-event.ts:105-144]()`

Delta text chunks are batched at regular intervals (defaulting to `100ms`) to minimize database write contention and UI re-render thrashing (`[packages/core/src/session/runner/publish-llm-event.ts:105-108]()`).

Sources: `[packages/core/src/session/runner/publish-llm-event.ts:105-160]()`

---

### Snapshots and Git Integration

To maintain project integrity across execution steps, the session runner integrates with the `Snapshot` service and local version control systems (`[packages/core/src/snapshot.ts:1-50]()`).

Before a step initiates, pending snapshots are captured asynchronously, allowing file-system modifications to be tracked and correlated with assistant turns (`[packages/core/src/session/runner/publish-llm-event.ts:25-26]()`). Working tree diffs, branch resolutions, and commit statuses are managed through git utility hooks, ensuring changes applied by tools can be audited or reverted (`[packages/core/src/snapshot.ts:1-50]()`).

Sources: `[packages/core/src/session/runner/publish-llm-event.ts:25-26]()`, `[packages/core/src/snapshot.ts:1-50]()`

---

# Page: Compaction & Context Management

# Compaction & Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/shutdown-deadline.ts](packages/cli/src/shutdown-deadline.ts)
- [packages/cli/test/fixture/shutdown-hang.ts](packages/cli/test/fixture/shutdown-hang.ts)
- [packages/cli/test/shutdown-deadline.test.ts](packages/cli/test/shutdown-deadline.test.ts)
- [packages/core/src/codemode/catalog.ts](packages/core/src/codemode/catalog.ts)
- [packages/core/src/codemode/instructions.ts](packages/core/src/codemode/instructions.ts)
- [packages/core/src/config/plugin/instruction.ts](packages/core/src/config/plugin/instruction.ts)
- [packages/core/src/instruction-discovery.ts](packages/core/src/instruction-discovery.ts)
- [packages/core/src/session/compaction.ts](packages/core/src/session/compaction.ts)
- [packages/core/src/session/context.ts](packages/core/src/session/context.ts)
- [packages/core/src/session/history.ts](packages/core/src/session/history.ts)
- [packages/core/src/session/instruction-entry.ts](packages/core/src/session/instruction-entry.ts)
- [packages/core/src/session/instruction-state.ts](packages/core/src/session/instruction-state.ts)
- [packages/core/src/session/model-request.ts](packages/core/src/session/model-request.ts)
- [packages/core/src/session/runner/llm.ts](packages/core/src/session/runner/llm.ts)
- [packages/core/src/session/runner/publish-llm-event.ts](packages/core/src/session/runner/publish-llm-event.ts)
- [packages/core/src/session/runner/step.ts](packages/core/src/session/runner/step.ts)
- [packages/core/src/session/runner/to-llm-message.ts](packages/core/src/session/runner/to-llm-message.ts)
- [packages/core/src/session/title.ts](packages/core/src/session/title.ts)
- [packages/core/src/util/which.ts](packages/core/src/util/which.ts)
- [packages/core/test/codemode.test.ts](packages/core/test/codemode.test.ts)
- [packages/core/test/codemode/catalog.test.ts](packages/core/test/codemode/catalog.test.ts)
- [packages/core/test/codemode/instructions.test.ts](packages/core/test/codemode/instructions.test.ts)
- [packages/core/test/config/compaction.test.ts](packages/core/test/config/compaction.test.ts)
- [packages/core/test/effect/cross-spawn-spawner.test.ts](packages/core/test/effect/cross-spawn-spawner.test.ts)
- [packages/core/test/fixture/app-execution-alias.ts](packages/core/test/fixture/app-execution-alias.ts)
- [packages/core/test/instruction-discovery.test.ts](packages/core/test/instruction-discovery.test.ts)
- [packages/core/test/instruction-state.test.ts](packages/core/test/instruction-state.test.ts)
- [packages/core/test/session-compact.test.ts](packages/core/test/session-compact.test.ts)
- [packages/core/test/session-compaction.test.ts](packages/core/test/session-compaction.test.ts)
- [packages/core/test/session-model-request-hooks.test.ts](packages/core/test/session-model-request-hooks.test.ts)
- [packages/core/test/session-model-request.test.ts](packages/core/test/session-model-request.test.ts)
- [packages/core/test/session-native-compaction.test.ts](packages/core/test/session-native-compaction.test.ts)
- [packages/core/test/session-runner-message.test.ts](packages/core/test/session-runner-message.test.ts)
- [packages/core/test/session-runner-recorded.test.ts](packages/core/test/session-runner-recorded.test.ts)
- [packages/core/test/session-runner-tool-events.test.ts](packages/core/test/session-runner-tool-events.test.ts)
- [packages/core/test/session-runner.test.ts](packages/core/test/session-runner.test.ts)
- [packages/core/test/session-step.test.ts](packages/core/test/session-step.test.ts)
- [packages/core/test/session-title.test.ts](packages/core/test/session-title.test.ts)
- [packages/core/test/util/which.test.ts](packages/core/test/util/which.test.ts)
- [packages/schema/src/instruction-entry.ts](packages/schema/src/instruction-entry.ts)
- [packages/util/src/cross-spawn-spawner.ts](packages/util/src/cross-spawn-spawner.ts)
- [packages/util/src/effect/layer-node.ts](packages/util/src/effect/layer-node.ts)
- [packages/util/src/flock.ts](packages/util/src/flock.ts)
- [packages/util/src/fs-util.ts](packages/util/src/fs-util.ts)
- [packages/util/src/glob.ts](packages/util/src/glob.ts)
- [packages/util/src/teardown.ts](packages/util/src/teardown.ts)

</details>



## Purpose & Scope
This page details OpenCode's context management, compaction architecture, and token lifecycle mechanisms implemented in `packages/core`. It covers the `SessionCompaction` service (`[packages/core/src/session/compaction.ts:83]()`), context assembly via `SessionModelRequest` (`[packages/core/src/session/model-request.ts:106]()`), runtime overflow recovery loops in `SessionRunnerLLM` (`[packages/core/src/session/runner/llm.ts:63]()`), instruction discovery (such as `AGENTS.md` parsing and `CodeModeInstructions` [`[packages/core/src/codemode/instructions.ts:1]()`]), and dynamic token budgeting.

---

## 1. Summary vs. Native Compaction
OpenCode supports two distinct modes of context reduction to handle long-running sessions that approach model context windows: **Summary Compaction** (local structural abstraction) and **Native Compaction** (provider-handled state caching/compaction).

The compaction engine is managed by `SessionCompaction.Service` (`[packages/core/src/session/compaction.ts:83]`), which evaluates triggers (`auto`, `overflow`, or `manual`) and produces an outcome status (`skipped`, `completed`, or `failed`) (`[packages/core/src/session/compaction.ts:59-70]`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SessionRunnerLLM.drain()"] -->|"Overflow/Limit Exceeded"| B["SessionCompaction.Service.compact()"]
        B -->|"Manual /compact"| C{Trigger Decision}
        C -->|"Summary Mode"| D["SessionModelRequest.compaction()"]
        C -->|"Native Mode"| E["SessionHistory.NativeWindow"]
        D --> F["LLMClient.Service.stream()"]
        F --> G["SessionStore.Service"]
    end
    subgraph "Natural Language Space"
        H["Manual or Automatic Trigger"] -->|"Evaluate Context Window"| I["Context Abstraction & Native Caching"]
        I -->|"Persist Structured Checkpoint"| J["Durable Session Events"]
    end
```
Sources: [`[packages/core/src/session/runner/llm.ts:130-145]()`, `[packages/core/src/session/compaction.ts:59-83]()`]

### Summary Compaction Format
When executing summary compaction, the system enforces a strict Markdown template that separates state into explicit blocks: Objective, Requirements, Decisions, Work State (Completed, Active, Blocked), Next Move, Relevant Files, and Important Context (`[packages/core/test/session-compaction.test.ts:130-138]()`).

Rules enforced during summary generation require terse, single-line bullets, exact path preservation, and the omission of transient tool outputs (`[packages/core/src/session/compaction.ts:140-151]()`).

Sources: [`[packages/core/test/session-compaction.test.ts:130-138]()`, `[packages/core/src/session/compaction.ts:140-151]()`]

---

## 2. Context Assembly & Instructions Discovery
Before an LLM request is dispatched, the session context assembler compiles system prompts, available tool inventories, discovered instructions (`AGENTS.md`), and historical message transcripts (`[packages/core/src/session/model-request.ts:106-129]()`). The `baseTranscript` function in `SessionModelRequest` is responsible for this assembly (`[packages/core/src/session/model-request.ts:106-129]()`).

### Instruction Discovery & Code Mode Integration
Instruction files like `AGENTS.md` are dynamically discovered when tools (such as the `read` tool) traverse project paths. Additionally, specialized instruction providers like `CodeModeInstructions` render dynamic catalogs (`[packages/core/src/codemode/instructions.ts:27-38]()`) with inventory budgets (`[packages/core/src/codemode/instructions.ts:78]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        AA["InstructionDiscovery.Service"] -->|"Scan AGENTS.md"| BB["SessionInboxTable"]
        CC["SessionContext.select()"] --> AA
        DD["CodeModeInstructions.render()"] --> EE["CodeModeCatalog.summarize()"]
        FF["SessionModelRequest.baseTranscript()"] --> GG["LLMRequest"]
    end
    subgraph "Natural Language Space"
        HH["Filesystem Traversal"] -->|"Discover Instructions"| II["Synthetic System Instructions"]
        II --> JJ["Assembled Prompt Payload"]
    end
```
Sources: [`[packages/core/src/session/model-request.ts:106-129]()`, `[packages/core/src/codemode/instructions.ts:27-38]()`, `[packages/core/src/codemode/instructions.ts:78]()`]

---

## 3. Token Budgeting & Output Limits
To prevent hitting maximum context limits mid-generation, `SessionModelRequest` dynamically computes output token limits based on model limits, measured input tokens, and estimated text expansions (`[packages/core/src/session/model-request.ts:96-104]()`).

The `outputLimit` function calculates the requested output tokens, considering the model's context window and the input tokens already consumed (`[packages/core/src/session/model-request.ts:96-104]()`). The output headroom formula accounts for an estimation error margin (`ESTIMATE_ERROR = 0.15`) over raw character lengths (`[packages/core/src/session/model-request.ts:58-62]()`). If the catalog provides no limit, it falls back to `OUTPUT_TOKEN_FALLBACK` (32,000 tokens), capped by `OUTPUT_TOKEN_MAX` (256,000 tokens) and floored by `OUTPUT_TOKEN_MIN` (1,024 tokens) (`[packages/core/src/session/model-request.ts:54-65]()`).

Sources: [`[packages/core/src/session/model-request.ts:54-65]()`, `[packages/core/src/session/model-request.ts:96-104]()`]

---

## 4. Overflow Shrinking & Recovery Loop
When a model rejects a prompt due to context length overflow (`isContextOverflowFailure`) (`[packages/core/src/session/compaction.ts:8]()`), the execution pipeline initiates an overflow recovery shrinkage sequence defined by `SHRINK_STEPS` (`[packages/core/src/session/compaction.ts:127]()`). This process is managed by `SessionCompaction.compact` (`[packages/core/src/session/compaction.ts:72]()`).

```mermaid
graph TD
    SessionRunnerLLM["SessionRunnerLLM.drain() (packages/core/src/session/runner/llm.ts)"] --> SessionModelRequest["SessionModelRequest (packages/core/src/session/model-request.ts)"]
    SessionModelRequest --> LLMClientStream["LLMClient.Service.stream() (packages/ai/effect)"]
    LLMClientStream -->|"ContextOverflowFailure"| SessionCompactionCompact["SessionCompaction.compact() (packages/core/src/session/compaction.ts)"]
    SessionCompactionCompact -->|"Shrink step: 0.85, 0.7, 0.5, 0.35 (SHRINK_STEPS)"| RetryRequest[Retry Request]
    RetryRequest --> SessionRunnerRetry["SessionRunnerRetry (packages/core/src/session/runner/retry.ts)"]
```
Sources: [`[packages/core/src/session/runner/llm.ts:130-145]()`, `[packages/core/src/session/compaction.ts:8]()`, `[packages/core/src/session/compaction.ts:72]()`, `[packages/core/src/session/compaction.ts:127]()`]

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config.ts](packages/core/src/config.ts)
- [packages/core/src/config/normalize.ts](packages/core/src/config/normalize.ts)
- [packages/core/src/config/plugin/agent.ts](packages/core/src/config/plugin/agent.ts)
- [packages/core/src/config/plugin/command.ts](packages/core/src/config/plugin/command.ts)
- [packages/core/src/config/plugin/compaction.ts](packages/core/src/config/plugin/compaction.ts)
- [packages/core/src/config/plugin/reference.ts](packages/core/src/config/plugin/reference.ts)
- [packages/core/src/config/plugin/skill.ts](packages/core/src/config/plugin/skill.ts)
- [packages/core/src/flag.ts](packages/core/src/flag.ts)
- [packages/core/src/plugin/warming.ts](packages/core/src/plugin/warming.ts)
- [packages/core/src/v1/config/migrate.ts](packages/core/src/v1/config/migrate.ts)
- [packages/core/src/v1/config/provider.ts](packages/core/src/v1/config/provider.ts)
- [packages/core/src/wellknown.ts](packages/core/src/wellknown.ts)
- [packages/core/src/wellknown/plugin.ts](packages/core/src/wellknown/plugin.ts)
- [packages/core/test/config/agent.test.ts](packages/core/test/config/agent.test.ts)
- [packages/core/test/config/command.test.ts](packages/core/test/config/command.test.ts)
- [packages/core/test/config/config.test.ts](packages/core/test/config/config.test.ts)
- [packages/core/test/config/normalization.test.ts](packages/core/test/config/normalization.test.ts)
- [packages/core/test/config/reload.test.ts](packages/core/test/config/reload.test.ts)
- [packages/core/test/config/skill.test.ts](packages/core/test/config/skill.test.ts)
- [packages/core/test/fixture/config-nodes.ts](packages/core/test/fixture/config-nodes.ts)
- [packages/core/test/flag.test.ts](packages/core/test/flag.test.ts)
- [packages/core/test/plugin/warming.test.ts](packages/core/test/plugin/warming.test.ts)
- [packages/core/test/wellknown.test.ts](packages/core/test/wellknown.test.ts)
- [packages/schema/src/config/agent.ts](packages/schema/src/config/agent.ts)
- [packages/schema/src/config/experimental.ts](packages/schema/src/config/experimental.ts)
- [packages/schema/src/config/flag.ts](packages/schema/src/config/flag.ts)
- [packages/schema/src/config/formatter.ts](packages/schema/src/config/formatter.ts)
- [packages/schema/src/config/lsp.ts](packages/schema/src/config/lsp.ts)
- [packages/schema/src/config/warming.ts](packages/schema/src/config/warming.ts)
- [services/site/src/docs/content/config.mdx](services/site/src/docs/content/config.mdx)
- [services/site/src/docs/content/models.mdx](services/site/src/docs/content/models.mdx)
- [services/site/src/docs/content/warming.mdx](services/site/src/docs/content/warming.mdx)

</details>



The Configuration System in OpenCode manages hierarchical loading, normalization, and merging of settings from various sources, respecting strict precedence rules. It configures AI providers, agents, tools, permissions, plugins, and UI preferences across global, project, inline, and remote scopes. This page covers hierarchical loading, the `opencode.json` schema, v1-to-v2 migration, `.well-known` resolution, directory-based config plugins (agents, commands, skills, providers), warming policies, and the CLI/TUI configuration services implemented in `packages/core` and `packages/tui`.

---

## Configuration Sources and Precedence

OpenCode supports multiple configuration sources that are merged into a unified runtime configuration. The merging respects a strict order of precedence where settings from sources with higher priority override conflicting keys from lower priority sources, but non-conflicting keys are preserved `[packages/core/src/config.ts:33-40]()`.

The precedence order of configuration sources (from lowest to highest priority):

### Configuration Sources Precedence Hierarchy
```mermaid
graph TB
    Remote["\"RemoteConfig\""]
    Global["\"GlobalConfig\""]
    Project["\"ProjectConfig\""]
    OpenCodeDir["\"OpenCodeDir\""]
    InlineEnv["\"InlineEnv\""]

    Remote --> Global
    Global --> Project
    Project --> OpenCodeDir
    OpenCodeDir --> InlineEnv
```
Sources: [packages/core/src/config.ts:33-40](), [packages/core/src/config/discovery.ts:1-40](), [packages/util/global.ts:1-40](), [packages/core/src/location.ts:1-39](), [packages/core/src/wellknown.ts:1-50]()

### Precedence Rules Summary Table

| Priority | Source | Description | Key Code Entities & Files |
|---|---|---|---|
| 5 (Highest) | Inline Config | Inline configuration or overrides | `Config.Service` `[packages/core/src/config.ts:73-73]()` |
| 4 | `.opencode` Directories | Local directories for agents, commands, plugins, and skills | `ConfigDiscovery` `[packages/core/src/config/discovery.ts:1-40]()` |
| 3 | Project Config | `opencode.json` in project root or VCS root | `Location.Service` `[packages/core/src/location.ts:1-39]()` |
| 2 | Global Config | User-wide config `~/.config/opencode/opencode.json` | `Global.Service` `[packages/util/global.ts:1-40]()` |
| 1 (Lowest) | Remote Config | Organizational defaults served via `.well-known/opencode` | `WellKnown.Service` `[packages/core/src/wellknown.ts:1-50]()` |

Sources: [packages/core/src/config.ts:73-73](), [packages/core/src/config/discovery.ts:1-40](), [packages/util/global.ts:1-40](), [packages/core/src/location.ts:1-39](), [packages/core/src/wellknown.ts:1-50]()

---

## Configuration File Locations

OpenCode maintains configuration files in platform-appropriate standardized paths abstracted via global constants in `@opencode/util/global` and tested in configuration test suites `[packages/core/test/config/config.test.ts:74-81]()`.

### Natural Language Space to Code Entity Space: Global Paths
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        GlobalPathConfig["\"Global.layerWith config\""]
        GlobalPathHome["\"Global.layerWith home\""]
    end

    subgraph "NaturalLanguageSpace"
        LinuxConfig["\"Linux: ~/.config/opencode/\""]
        LinuxHome["\"Linux: ~/.local/share/opencode/\""]
    end

    GlobalPathConfig --- LinuxConfig
    GlobalPathHome --- LinuxHome
```
Sources: [packages/core/test/config/config.test.ts:74-81](), [packages/util/global.ts:1-40]()

---

## Configuration Schema and V1 Migration

OpenCode’s configuration system evolves from legacy unstructured V1 configurations to a structured, type-safe schema managed via normalization and migration pipelines `[packages/core/src/config/normalize.ts:57-167]()`.

### Natural Language Space to Code Entity Space: Configuration Pipeline
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        ConfigService["\"Config.Service\""]
        ConfigNormalize["\"ConfigNormalize.normalize\""]
        ConfigMigrate["\"ConfigMigrateV1.migrateAgent\""]
        ConfigSchema["\"Info Schema\""]
    end

    subgraph "NaturalLanguageSpace"
        JsonFile["\"opencode.json / opencode.jsonc\""]
        LegacyV1["\"Legacy v1 Config Object\""]
    end

    JsonFile --> ConfigNormalize
    LegacyV1 --> ConfigMigrate
    ConfigMigrate --> ConfigNormalize
    ConfigNormalize --> ConfigSchema
    ConfigSchema --> ConfigService
```
Sources: [packages/core/src/config.ts:73-73](), [packages/core/src/config/normalize.ts:57-64](), [packages/core/src/v1/config/migrate.ts:36-56](), [packages/schema/src/config.ts:1-20]()

The migration module `ConfigMigrateV1` transforms legacy permission structures and provider keys into the canonical V2 schema (such as migrating `write`/`patch`/`apply_patch` to `edit`, `task` to `subagent`, and `bash` to `shell`), while `ConfigNormalize` inspects loaded JSONC documents for validity, detects conflicts, and outputs diagnostic logs `[packages/core/src/config/normalize.ts:57-167]`, `[packages/core/src/v1/config/migrate.ts:28-34]()`.
Sources: [packages/core/src/config/normalize.ts:57-167](), [packages/v1/config/migrate.ts:28-56]()

---

## Configuration Loading & Normalization Implementation

The core loading service `Config.Service` (implemented as an Effect service in `packages/core/src/config.ts`) orchestrates asynchronous layered loading, variable substitution, and parsing `[packages/core/src/config.ts:119-148]()`.

### Data Flow: Config Loading and Parsing Loop
```mermaid
graph TD
    A["\"Config.Service init\""] --> B["\"Load WellKnown & Credentials\""]
    B --> C["\"Walk filesystem roots via ConfigDiscovery\""]
    C --> D["\"Read JSONC files via FSUtil.Service.readFileStringSafe\""]
    D --> E["\"Substitute environment variables via ConfigVariable.substitute\""]
    E --> F["\"Parse and validate via ConfigNormalize.normalize\""]
    F --> G["\"Merge documents into unified Entry[] list\""]
```
Sources: [packages/core/src/config.ts:119-148]()

### Key Functions and Modules
- `Config.Service`: Defined as an Effect Context Service providing `.entries()`, `.compatibility()`, `.changes()`, and `.integration()` hooks `[packages/core/src/config.ts:33-58]()`.
- `parseInfo`: Parses JSONC strings with trailing comma support, runs `ConfigNormalize.normalize()`, and decodes against the schema `[packages/core/src/config.ts:138-148]()`.
- `loadFile`: Reads file contents safely, runs environment variable substitutions via `ConfigVariable.substitute`, and parses them `[packages/core/src/config.ts:138-149]()`.
Sources: [packages/core/src/config.ts:33-58](), [packages/core/src/config.ts:138-149](), [packages/core/src/config/variable.ts:1-17]()

---

## Wellknown Resolution & Discovery

Remote discovery and well-known configuration resolution occur through `WellKnown.Service` and `ConfigDiscovery` `[packages/core/src/wellknown.ts:1-50]()`. When projects integrate with enterprise registries or hosted endpoints, credentials are automatically injected into header lookup phases to fetch remote overrides `[packages/core/src/wellknown.ts:1-100]()`.
Sources: [packages/core/src/wellknown.ts:1-100]()

---

## Directory-Based Plugins: Agents, Skills, Commands & Providers

OpenCode supports modular configuration extensions via `.opencode` subdirectories and legacy roots (`.claude`, `.agents`). These directories load declarative resources `[packages/core/src/config/plugin/agent.ts:37-56]()`.

| Directory | Purpose | Implementation Module |
|---|---|---|
| `agents/` / `mode/` | Markdown/YAML agent definitions and prompt overrides | `ConfigAgentPlugin` `[packages/core/src/config/plugin/agent.ts:37-38]()` |
| `skills/` | Agent skill augmentations and SKILL.md parsing | `ConfigSkillPlugin` `[packages/core/src/config/plugin/skill.ts:1-10]()` |
| `commands/` | Custom slash command definitions and templates | `ConfigCommandPlugin` `[packages/core/src/config/plugin/command.ts:23-25]()` |
| `providers/` | Custom provider parameter definitions and endpoints | `ConfigProviderPlugin` `[packages/core/src/config/plugin/provider.ts:1-30]()` |

Sources: [packages/core/src/config/plugin/agent.ts:37-38](), [packages/core/src/config/plugin/skill.ts:1-10](), [packages/core/src/config/plugin/command.ts:23-25]()

---

## Warming Plugin & Configuration

The warming system (`WarmingPlugin`) ensures that LLM provider prompt caches remain active by periodically sending lightweight keep-alive pings during periods of inactivity `[packages/core/src/plugin/warming.ts:39-82]()`. It evaluates top-level configuration rules (`warming`) alongside model-specific `cache.warming` configurations, calculating optimal intervals based on cache TTLs and expiration windows `[packages/core/src/plugin/warming.ts:44-81]()`.
Sources: [packages/core/src/plugin/warming.ts:39-82]()

---

## CLI & TUI Configuration Service

The TUI and CLI interface with the configuration system through reactive contexts and settings schemas.
- Keybindings and configuration settings are managed via context layers in the TUI application lifecycle `[packages/tui/src/context/keymap.ts:1-30]()`.
- Dialog configurations expose settings categories for live runtime adjustment `[packages/tui/src/component/dialog-integration.tsx:1-100]()`.
Sources: [packages/tui/src/context/keymap.ts:1-30]()

---

# Page: Tool System & Permissions

# Tool System & Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codemode/src/extension.ts](packages/codemode/src/extension.ts)
- [packages/codemode/src/runtime/driver.ts](packages/codemode/src/runtime/driver.ts)
- [packages/codemode/src/runtime/extensions.ts](packages/codemode/src/runtime/extensions.ts)
- [packages/codemode/src/scheduler.ts](packages/codemode/src/scheduler.ts)
- [packages/codemode/test/extensions.test.ts](packages/codemode/test/extensions.test.ts)
- [packages/codemode/test/suspend.test.ts](packages/codemode/test/suspend.test.ts)
- [packages/codemode/test/tool-paths.test.ts](packages/codemode/test/tool-paths.test.ts)
- [packages/core/README.md](packages/core/README.md)
- [packages/core/perf/location.ts](packages/core/perf/location.ts)
- [packages/core/src/bus.ts](packages/core/src/bus.ts)
- [packages/core/src/codemode/execution.ts](packages/core/src/codemode/execution.ts)
- [packages/core/src/codemode/fetch.ts](packages/core/src/codemode/fetch.ts)
- [packages/core/src/codemode/tool.ts](packages/core/src/codemode/tool.ts)
- [packages/core/src/event-logger.ts](packages/core/src/event-logger.ts)
- [packages/core/src/file-mutation.ts](packages/core/src/file-mutation.ts)
- [packages/core/src/job.ts](packages/core/src/job.ts)
- [packages/core/src/permission.ts](packages/core/src/permission.ts)
- [packages/core/src/permission/saved.ts](packages/core/src/permission/saved.ts)
- [packages/core/src/permission/sql.ts](packages/core/src/permission/sql.ts)
- [packages/core/src/plugin/hooks.ts](packages/core/src/plugin/hooks.ts)
- [packages/core/src/plugin/tool-input-repair.ts](packages/core/src/plugin/tool-input-repair.ts)
- [packages/core/src/pty/ticket.ts](packages/core/src/pty/ticket.ts)
- [packages/core/src/session/background.ts](packages/core/src/session/background.ts)
- [packages/core/src/session/execution.ts](packages/core/src/session/execution.ts)
- [packages/core/src/session/execution/restart.ts](packages/core/src/session/execution/restart.ts)
- [packages/core/src/session/execution/subagent-report.ts](packages/core/src/session/execution/subagent-report.ts)
- [packages/core/src/session/instructions.ts](packages/core/src/session/instructions.ts)
- [packages/core/src/session/run-coordinator.ts](packages/core/src/session/run-coordinator.ts)
- [packages/core/src/session/store.ts](packages/core/src/session/store.ts)
- [packages/core/src/session/subagent-completion.ts](packages/core/src/session/subagent-completion.ts)
- [packages/core/src/session/subagent-job.ts](packages/core/src/session/subagent-job.ts)
- [packages/core/src/shell.ts](packages/core/src/shell.ts)
- [packages/core/src/shell/result.ts](packages/core/src/shell/result.ts)
- [packages/core/src/shell/select.ts](packages/core/src/shell/select.ts)
- [packages/core/src/tool.ts](packages/core/src/tool.ts)
- [packages/core/src/tool/html-markdown.ts](packages/core/src/tool/html-markdown.ts)
- [packages/core/src/tool/patch.txt](packages/core/src/tool/patch.txt)
- [packages/core/src/tool/plugin/edit.ts](packages/core/src/tool/plugin/edit.ts)
- [packages/core/src/tool/plugin/image-generate.ts](packages/core/src/tool/plugin/image-generate.ts)
- [packages/core/src/tool/plugin/patch.ts](packages/core/src/tool/plugin/patch.ts)
- [packages/core/src/tool/plugin/read.ts](packages/core/src/tool/plugin/read.ts)
- [packages/core/src/tool/plugin/shell.ts](packages/core/src/tool/plugin/shell.ts)
- [packages/core/src/tool/plugin/skill.ts](packages/core/src/tool/plugin/skill.ts)
- [packages/core/src/tool/plugin/subagent.ts](packages/core/src/tool/plugin/subagent.ts)
- [packages/core/src/tool/plugin/webfetch.ts](packages/core/src/tool/plugin/webfetch.ts)
- [packages/core/src/tool/plugin/websearch.ts](packages/core/src/tool/plugin/websearch.ts)
- [packages/core/src/tool/plugin/write.ts](packages/core/src/tool/plugin/write.ts)
- [packages/core/src/tool/read-filesystem.ts](packages/core/src/tool/read-filesystem.ts)
- [packages/core/src/tool/runtime.ts](packages/core/src/tool/runtime.ts)
- [packages/core/test/bus-unpersisted.test.ts](packages/core/test/bus-unpersisted.test.ts)
- [packages/core/test/bus.test.ts](packages/core/test/bus.test.ts)
- [packages/core/test/command.test.ts](packages/core/test/command.test.ts)
- [packages/core/test/config/shell.test.ts](packages/core/test/config/shell.test.ts)
- [packages/core/test/file-mutation.test.ts](packages/core/test/file-mutation.test.ts)
- [packages/core/test/fixture/html-markdown.ts](packages/core/test/fixture/html-markdown.ts)
- [packages/core/test/fixture/mcp-echo.ts](packages/core/test/fixture/mcp-echo.ts)
- [packages/core/test/fixture/tmpdir.ts](packages/core/test/fixture/tmpdir.ts)
- [packages/core/test/job.test.ts](packages/core/test/job.test.ts)
- [packages/core/test/lib/effect.ts](packages/core/test/lib/effect.ts)
- [packages/core/test/lib/permission.ts](packages/core/test/lib/permission.ts)
- [packages/core/test/lib/websearch.ts](packages/core/test/lib/websearch.ts)
- [packages/core/test/patch.test.ts](packages/core/test/patch.test.ts)
- [packages/core/test/permission.test.ts](packages/core/test/permission.test.ts)
- [packages/core/test/plugin/tool-input-repair-integration.test.ts](packages/core/test/plugin/tool-input-repair-integration.test.ts)
- [packages/core/test/pty/pty-session.test.ts](packages/core/test/pty/pty-session.test.ts)
- [packages/core/test/pty/ticket.test.ts](packages/core/test/pty/ticket.test.ts)
- [packages/core/test/session-background.test.ts](packages/core/test/session-background.test.ts)
- [packages/core/test/session-execution.test.ts](packages/core/test/session-execution.test.ts)
- [packages/core/test/session-instructions.test.ts](packages/core/test/session-instructions.test.ts)
- [packages/core/test/session-log.test.ts](packages/core/test/session-log.test.ts)
- [packages/core/test/session-remove.test.ts](packages/core/test/session-remove.test.ts)
- [packages/core/test/session-revert.test.ts](packages/core/test/session-revert.test.ts)
- [packages/core/test/session-run-coordinator.test.ts](packages/core/test/session-run-coordinator.test.ts)
- [packages/core/test/session-shell.test.ts](packages/core/test/session-shell.test.ts)
- [packages/core/test/session-view.test.ts](packages/core/test/session-view.test.ts)
- [packages/core/test/shell.test.ts](packages/core/test/shell.test.ts)
- [packages/core/test/subagent-completion.test.ts](packages/core/test/subagent-completion.test.ts)
- [packages/core/test/subagent-idle-e2e.test.ts](packages/core/test/subagent-idle-e2e.test.ts)
- [packages/core/test/subagent-report.test.ts](packages/core/test/subagent-report.test.ts)
- [packages/core/test/tool-edit.test.ts](packages/core/test/tool-edit.test.ts)
- [packages/core/test/tool-execute.test.ts](packages/core/test/tool-execute.test.ts)
- [packages/core/test/tool-html-markdown-budget.test.ts](packages/core/test/tool-html-markdown-budget.test.ts)
- [packages/core/test/tool-patch.test.ts](packages/core/test/tool-patch.test.ts)
- [packages/core/test/tool-question.test.ts](packages/core/test/tool-question.test.ts)
- [packages/core/test/tool-read-filesystem.test.ts](packages/core/test/tool-read-filesystem.test.ts)
- [packages/core/test/tool-read.test.ts](packages/core/test/tool-read.test.ts)
- [packages/core/test/tool-registry.test.ts](packages/core/test/tool-registry.test.ts)
- [packages/core/test/tool-schema.test.ts](packages/core/test/tool-schema.test.ts)
- [packages/core/test/tool-shell.test.ts](packages/core/test/tool-shell.test.ts)
- [packages/core/test/tool-skill.test.ts](packages/core/test/tool-skill.test.ts)
- [packages/core/test/tool-subagent.test.ts](packages/core/test/tool-subagent.test.ts)
- [packages/core/test/tool-todo.test.ts](packages/core/test/tool-todo.test.ts)
- [packages/core/test/tool-webfetch.test.ts](packages/core/test/tool-webfetch.test.ts)
- [packages/core/test/tool-websearch.test.ts](packages/core/test/tool-websearch.test.ts)
- [packages/core/test/tool-write.test.ts](packages/core/test/tool-write.test.ts)
- [packages/core/test/websearch.test.ts](packages/core/test/websearch.test.ts)
- [packages/protocol/src/groups/shell.ts](packages/protocol/src/groups/shell.ts)
- [packages/schema/src/config/websearch.ts](packages/schema/src/config/websearch.ts)
- [packages/schema/src/shell.ts](packages/schema/src/shell.ts)
- [packages/schema/src/tool.ts](packages/schema/src/tool.ts)
- [packages/server/src/handlers/shell.ts](packages/server/src/handlers/shell.ts)
- [packages/util/src/execute-output.test.ts](packages/util/src/execute-output.test.ts)
- [packages/util/src/execute-output.ts](packages/util/src/execute-output.ts)
- [packages/util/src/patch.ts](packages/util/src/patch.ts)
- [services/site/src/docs/content/mcp-servers.mdx](services/site/src/docs/content/mcp-servers.mdx)
- [services/site/src/docs/content/permissions.mdx](services/site/src/docs/content/permissions.mdx)
- [services/site/src/docs/content/tools.mdx](services/site/src/docs/content/tools.mdx)

</details>



## Purpose and scope

This page describes the `packages/core` tool registry and execution boundary, the built-in tool families, permission checks, and saved permissions within OpenCode. It details how tools are registered, authorized via `Permission.Service`, executed through the `Tool.Service` snapshot and runtime boundaries, and integrated with core plugins like `ReadTool.Plugin` and `ShellTool.Plugin`.

Sources: [packages/core/src/tool.ts:21-82](), [packages/core/src/tool/plugin/read.ts:32-52](), [packages/core/src/tool/plugin/shell.ts:101-145]()

---

## Tool Registry & Definition API

### Overview

`Tool.Service` is the registry-facing Effect service defined in `packages/core/src/tool.ts`. Its interface exposes `list()` and `snapshot(permissions?)`, managing tool information, pre-converted `ToolDefinition` values, namespaces, and registration errors [packages/core/src/tool.ts:44-52](). A `Snapshot` carries definitions and an `execute` function accepting session, agent, message, and tool-call identity (`ToolCall`), plus optional progress callbacks and request-specific definitions [packages/core/src/tool.ts:68-80]().

Tool execution uses the shared runtime (`packages/core/src/tool/runtime.ts`), while `Tool.Service` wraps execution with plugin hooks (`PluginHooks.Service`) and normalizes returned content and images [packages/core/src/tool.ts:84-120](). Specifically, `executeTool` catches typed `Tool.Error` failures, triggers `execute.after` hook events for success or failure, and normalizes result content [packages/core/src/tool.ts:131-160]().

**Diagram: Tool request to registered implementation bridging natural language space to code entity space**

```mermaid
flowchart TD
  LLM[""LLM Tool Call Request (Natural Language Space)""] --> Snapshot[""Tool.Service.snapshot()""]
  Snapshot --> Definitions[""ToolDefinition[] (packages/ai)""]
  Definitions --> Call[""Snapshot.execute()""]
  Call --> ToolExecute[""Tool.Service executeTool()""]
  ToolExecute --> Registered[""Registered Tool.Info (packages/core)""]
  Registered --> Hooks[""PluginHooks.Service trigger('tool', 'execute.after')""]
  Hooks --> Normalize[""normalizeContent() & normalizeImages()""]
  Normalize --> Result[""NormalizedResult (Schema.Result)""]
```

Sources: [packages/core/src/tool.ts:44-80](), [packages/core/src/tool.ts:84-160]()

### Tool Registry & Plugin Integration

Built-in tool plugins register definitions through the tool editor. For example, `ReadTool.Plugin` adds a named tool with input/output schemas and an `execute` implementation [packages/core/src/tool/plugin/read.ts:32-52](). Tests register these plugins via `registerToolPlugin` and inspect the resulting definitions [packages/core/test/tool-read.test.ts:28-40](), [packages/core/test/tool-read.test.ts:150-160]().

The test suite also demonstrates permission-sensitive definition filtering: a `read` tool definition is omitted from the advertised definitions when supplied rulesets deny `read` on `*` [packages/core/test/tool-read.test.ts:156-160](). This highlights the separation between advertised tool sets and runtime authorization.

Sources: [packages/core/src/tool/plugin/read.ts:32-52](), [packages/core/test/tool-read.test.ts:28-40](), [packages/core/test/tool-read.test.ts:150-160]()

### Built-In Tools Catalog

OpenCode provides a rich set of built-in tool plugins covering file operations, search, shell execution, web retrieval, user interaction, and delegated subagents/skills.

| Tool | Implementation file | Details established by the supplied excerpts |
|---|---|---|
| `read` | `packages/core/src/tool/plugin/read.ts` | Accepts a path with optional offset and limit; output can be file content, a text page, or a directory-list page. Authorizes reads via `FileAccess.Service` and delegates to `ReadToolFileSystem.Service`. [packages/core/src/tool/plugin/read.ts:20-57]() |
| `write` | `packages/core/src/tool/plugin/write.ts` | Built-in file writing tool plugin. [packages/core/src/tool/plugin/write.ts:1-1]() |
| `edit` | `packages/core/src/tool/plugin/edit.ts` | File editing tool; tests show a replacement flow using `FileMutation` and `Permission`. [packages/core/test/tool-edit.test.ts:25-37](), [packages/core/test/tool-edit.test.ts:120-145]() |
| `patch` | `packages/core/src/tool/plugin/patch.ts` | Patch-based file modification tool plugin. [packages/core/test/tool-patch.test.ts:28-51]() |
| `grep` | `packages/core/src/tool/plugin/grep.ts` | Codebase text search tool plugin. [packages/core/src/tool/plugin/grep.ts:1-1]() |
| `glob` | `packages/core/src/tool/plugin/glob.ts` | File pattern matching tool plugin. [packages/core/src/tool/plugin/glob.ts:1-1]() |
| `shell` / `bash` | `packages/core/src/tool/plugin/shell.ts` | Accepts command, working directory, timeout, and background flags. Spawns non-interactive shell processes via `Shell.Service`. [packages/core/src/tool/plugin/shell.ts:21-60](), [packages/core/src/shell.ts:69-87]() |
| `webfetch` | `packages/core/src/tool/plugin/webfetch.ts` | HTTP fetch retrieval tool plugin. [packages/core/src/tool/plugin/webfetch.ts:1-1]() |
| `websearch` | `packages/core/src/tool/plugin/websearch.ts` | Web search tool plugin. [packages/core/src/tool/plugin/websearch.ts:1-1]() |
| `question` | `packages/core/src/tool/plugin/question.ts` | User prompting / clarification tool plugin. [packages/core/test/tool-question.test.ts:1-1]() |
| `subagent` | `packages/core/src/tool/plugin/subagent.ts` | Delegated subagent execution tool plugin. [packages/core/test/tool-subagent.test.ts:38-38](), [packages/core/test/tool-subagent.test.ts:115-135]() |
| `skill` | `packages/core/test/tool-skill.test.ts` | Skill loader and execution tool plugin. [packages/core/test/tool-skill.test.ts:13-38]() |

Sources: [packages/core/src/tool/plugin/read.ts:20-57](), [packages/core/src/tool/plugin/shell.ts:21-60](), [packages/core/src/shell.ts:69-87](), [packages/core/test/tool-edit.test.ts:25-37](), [packages/core/test/tool-patch.test.ts:28-51](), [packages/core/test/tool-subagent.test.ts:38-38]()

---

## Permission Evaluation & Saved Permissions

### Overview & Architecture

Tool implementations receive a `Tool.Context` containing execution identity such as session, agent, message, and call IDs [packages/core/src/tool.ts:53-61](). Permission assertions are evaluated through `Permission.Service`, taking `Permission.AssertInput` structures containing actions, resources, save rules, session IDs, agents, and source metadata [packages/core/test/tool-read.test.ts:44-51](), [packages/core/src/tool/plugin/shell.ts:127-132]().

For example, `ReadTool` asserts `read` permissions on file resources, while `ShellTool` parses shell commands and asserts `shell` permissions on individual command resources [packages/core/src/tool/plugin/read.ts:68-73](), [packages/core/src/tool/plugin/shell.ts:117-132]().

**Diagram: Permission evaluation architecture bridging natural language space to code entity space**

```mermaid
flowchart TD
  Request[""Tool Call Input (Natural Language Space)""] --> Implementation[""Tool Plugin Execution (ReadTool / ShellTool)""]
  Implementation --> Assert[""Permission.Service.assert(AssertInput)""]
  Assert --> Ruleset[""Permission Ruleset Evaluation""]
  Ruleset --> Allow[""Allowed: Proceed with Tool Execution""]
  Ruleset --> Blocked[""Denied: Fail with Permission.BlockedError""]
  Saved[""PermissionSaved.Service""] -. ""Persistence & Rules Storage"" .-> Ruleset
```

Sources: [packages/core/src/tool/plugin/read.ts:62-73](), [packages/core/src/tool/plugin/shell.ts:117-132](), [packages/core/test/tool-shell.test.ts:163-173]()

### Saved Permissions & Persistence

`PermissionSaved.node` provides persistence for saved permission rules, allowing user approval decisions to persist across tool invocations and session restarts [packages/core/test/tool-shell.test.ts:163-173](). When an action is approved with a save scope (e.g., saving `*` or a resource pattern), subsequent matching assertions bypass interactive prompts.

Sources: [packages/core/test/tool-shell.test.ts:163-173]()

---

## Tool Execution Safeguards & Integrity

- **Read authorization:** `ReadTool.Plugin` invokes `access.authorizeRead` before reading paths and delegates retrieval to `ReadToolFileSystem.Service`. It subsequently discovers nearby `AGENTS.md` files for context injection [packages/core/src/tool/plugin/read.ts:94-135]().
- **Shell command scanning and timeout:** `ShellTool.Plugin` scans commands via `ShellParse.scan`, validates working directories, authorizes external paths, and handles foreground/background execution timeouts [packages/core/src/tool/plugin/shell.ts:114-142]().
- **Shell background execution & lifecycle:** The `Shell.Service` captures combined stdout/stderr to disk files and exposes control methods such as `get`, `wait`, `timeout`, `output`, and `remove` [packages/core/src/shell.ts:69-87]().
- **Error mapping and hooks:** `Tool.Service` wraps execution with `PluginHooks.Service` triggers (`execute.before`, `execute.after`) and normalizes content and media attachments [packages/core/src/tool.ts:105-160]().

Sources: [packages/core/src/tool/plugin/read.ts:94-135](), [packages/core/src/tool/plugin/shell.ts:114-142](), [packages/core/src/shell.ts:69-87](), [packages/core/src/tool.ts:105-160]()

---

## Sources

- [packages/core/src/tool.ts:21-82]()
- [packages/core/src/tool.ts:84-160]()
- [packages/core/src/tool/plugin/read.ts:20-57]()
- [packages/core/src/tool/plugin/read.ts:62-73]()
- [packages/core/src/tool/plugin/read.ts:94-135]()
- [packages/core/src/tool/plugin/shell.ts:21-60]()
- [packages/core/src/tool/plugin/shell.ts:114-142]()
- [packages/core/src/shell.ts:69-87]()
- [packages/core/test/tool-read.test.ts:28-40]()
- [packages/core/test/tool-read.test.ts:44-51]()
- [packages/core/test/tool-read.test.ts:150-160]()
- [packages/core/test/tool-edit.test.ts:25-37]()
- [packages/core/test/tool-edit.test.ts:120-145]()
- [packages/core/test/tool-patch.test.ts:28-51]()
- [packages/core/test/tool-shell.test.ts:163-173]()
- [packages/core/test/tool-subagent.test.ts:38-38]()
- [packages/core/test/tool-subagent.test.ts:115-135]()
- [packages/core/test/tool-skill.test.ts:13-38]()

---

# Page: Agents, Skills & Commands

# Agents, Skills & Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/agent.ts](packages/core/src/agent.ts)
- [packages/core/src/command.ts](packages/core/src/command.ts)
- [packages/core/src/plugin/agent.ts](packages/core/src/plugin/agent.ts)
- [packages/core/src/plugin/command.ts](packages/core/src/plugin/command.ts)
- [packages/core/src/plugin/identity.ts](packages/core/src/plugin/identity.ts)
- [packages/core/src/plugin/optimize.ts](packages/core/src/plugin/optimize.ts)
- [packages/core/src/plugin/plan.ts](packages/core/src/plugin/plan.ts)
- [packages/core/src/plugin/skill/opencode.md](packages/core/src/plugin/skill/opencode.md)
- [packages/core/src/plugin/system-prompt/anthropic.txt](packages/core/src/plugin/system-prompt/anthropic.txt)
- [packages/core/src/plugin/system-prompt/gpt-astra.txt](packages/core/src/plugin/system-prompt/gpt-astra.txt)
- [packages/core/src/plugin/system-prompt/gpt.txt](packages/core/src/plugin/system-prompt/gpt.txt)
- [packages/core/src/plugin/system-prompt/kimi.txt](packages/core/src/plugin/system-prompt/kimi.txt)
- [packages/core/src/plugin/system-prompt/meta.txt](packages/core/src/plugin/system-prompt/meta.txt)
- [packages/core/src/plugin/system-prompt/trinity.txt](packages/core/src/plugin/system-prompt/trinity.txt)
- [packages/core/src/reference.ts](packages/core/src/reference.ts)
- [packages/core/src/session/runner/prompt/system.txt](packages/core/src/session/runner/prompt/system.txt)
- [packages/core/src/session/session.ts](packages/core/src/session/session.ts)
- [packages/core/src/session/system-prompt.ts](packages/core/src/session/system-prompt.ts)
- [packages/core/src/skill.ts](packages/core/src/skill.ts)
- [packages/core/src/state.ts](packages/core/src/state.ts)
- [packages/core/src/tool/plugin/opencode.ts](packages/core/src/tool/plugin/opencode.ts)
- [packages/core/src/websearch.ts](packages/core/src/websearch.ts)
- [packages/core/test/agent.test.ts](packages/core/test/agent.test.ts)
- [packages/core/test/fixture/prompt-location.ts](packages/core/test/fixture/prompt-location.ts)
- [packages/core/test/fixtures/recordings/session-runner/openai-chat-streams-text.json](packages/core/test/fixtures/recordings/session-runner/openai-chat-streams-text.json)
- [packages/core/test/plugin/command.test.ts](packages/core/test/plugin/command.test.ts)
- [packages/core/test/plugin/identity.test.ts](packages/core/test/plugin/identity.test.ts)
- [packages/core/test/plugin/optimize.test.ts](packages/core/test/plugin/optimize.test.ts)
- [packages/core/test/plugin/plan.test.ts](packages/core/test/plugin/plan.test.ts)
- [packages/core/test/session-owned.test.ts](packages/core/test/session-owned.test.ts)
- [packages/core/test/session-skill.test.ts](packages/core/test/session-skill.test.ts)
- [packages/core/test/skill.test.ts](packages/core/test/skill.test.ts)
- [packages/core/test/state.test.ts](packages/core/test/state.test.ts)
- [packages/core/test/tool-opencode.test.ts](packages/core/test/tool-opencode.test.ts)
- [packages/schema/src/agent.ts](packages/schema/src/agent.ts)
- [packages/schema/test/agent.test.ts](packages/schema/test/agent.test.ts)
- [packages/session-ui/component-tests/session-shell.spec.ts](packages/session-ui/component-tests/session-shell.spec.ts)
- [packages/session-ui/src/components/copy-machine.test.ts](packages/session-ui/src/components/copy-machine.test.ts)
- [packages/session-ui/src/components/copy-machine.ts](packages/session-ui/src/components/copy-machine.ts)
- [packages/session-ui/src/components/copy.ts](packages/session-ui/src/components/copy.ts)
- [packages/session-ui/src/message/paced-text-machine.test.ts](packages/session-ui/src/message/paced-text-machine.test.ts)
- [packages/session-ui/src/message/paced-text-machine.ts](packages/session-ui/src/message/paced-text-machine.ts)
- [packages/session-ui/src/tools/run-machine.test.ts](packages/session-ui/src/tools/run-machine.test.ts)
- [packages/session-ui/src/tools/run-machine.ts](packages/session-ui/src/tools/run-machine.ts)

</details>



## Purpose and Scope

This page details the implementation of agents, plan mode, system prompts, skills discovery and formatting (`SKILL.md`), slash commands, and subagent session orchestration within `packages/core`. It covers how `Agent.Service` manages specialized agent behaviors and permissions [packages/core/src/agent.ts:40-47](), how plugins configure personas (`AgentPlugin.Plugin` [packages/core/src/plugin/agent.ts:52-119]() and `PlanPlugin.Plugin` [packages/core/src/plugin/plan.ts:27-94]()), how `Skill.Service` indexes and prepares local/virtual skill payloads [packages/core/src/skill.ts:115-178](), and how subagents execute nested tasks.

---

## 1. Agent Definitions & Modes

Agents define the operational persona, system prompts, tool permissions, and model configurations for LLM interactions. The core agent system is hosted in `packages/core/src/agent.ts` and initialized via plugins like `packages/core/src/plugin/agent.ts` [packages/core/src/plugin/agent.ts:52-119]().

### Agent Service & State Management

`Agent.Service` extends `State.Transformable<Editor>` to provide reactive, transacted state management for agent configurations [packages/core/src/agent.ts:40-47]().

- **`ID` & `Info`**: Agents are identified by `Agent.ID` (defaulting to `"build"` as defined in `Agent.defaultID`) and configured using the `Agent.Info` schema [packages/core/src/agent.ts:9-18]().
- **Modes**: Agents operate in distinct execution modes:
  - `primary`: Interactive top-level agent (e.g., `build`, `general`) capable of accepting direct user prompts [packages/core/src/plugin/agent.ts:56-67]().
  - `subagent`: Specialized helper agent (e.g., `explore`) invoked programmatically via subagent tools or delegated commands [packages/core/src/plugin/agent.ts:67,79](). Hidden operational agents (`compaction`, `title`, `summary`) also use primary or internal configurations [packages/core/src/plugin/agent.ts:96-117]().
- **Built-in Agents**:
  - `build`: The default general-purpose primary agent [packages/core/src/plugin/agent.ts:56-61]().
  - `general`: General-purpose subagent for multi-step parallel work [packages/core/src/plugin/agent.ts:63-72]().
  - `explore`: Specialized fast exploration agent restricted to search and read tools [packages/core/src/plugin/agent.ts:74-94]().
  - `compaction`, `title`, `summary`: Hidden system agents utilized for automated context compaction, thread naming, and pull-request style summarization [packages/core/src/plugin/agent.ts:96-117]().

### Plan Mode (`PlanPlugin.Plugin`)

Plan mode (`plan`) provides a read-only agent configuration designed for codebase exploration and planning prior to implementation [packages/core/src/plugin/plan.ts:34-41]().
- **Permissions**: Denies file edits globally except within a designated plan directory (`~/.opencode/plan/*`) [packages/core/src/plugin.ts:38-41]().
- **System Prompts & Reminders**: `PlanPlugin.Plugin` intercepts context assembly and session creation events to inject `<system-reminder>` blocks, instructing the LLM when it enters or leaves Plan mode [packages/core/src/plugin/plan.ts:14-25, 57-92]().
- **Tool Failure Interception**: Hooks into `execute.after` to catch permission blocks on write/edit/patch tools and format descriptive failure messages [packages/core/src/plugin/plan.ts:44-53]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSelectAgent["User Selects Agent / Plan Mode"]
        PlanIntent["Plan Exploration Request"]
    end

    subgraph "Code Entity Space"
        AgentService["Agent.Service<br/>(packages/core/src/agent.ts)"]
        PlanPlugin["PlanPlugin.Plugin<br/>(packages/core/src/plugin/plan.ts)"]
        StateTransform["State.Transformable<Editor><br/>(packages/core/src/state.ts)"]
        ToolHook["execute.after Hook<br/>(packages/core/src/plugin/plan.ts:44)"]
    end

    UserSelectAgent --> AgentService
    PlanIntent --> PlanPlugin
    AgentService -- "Transforms" --> StateTransform
    PlanPlugin -- "Enforces restrictions" --> ToolHook
```

**Diagram: Natural Language Agent/Plan Requests Mapped to Core Entity Services**

Sources:
- [packages/core/src/agent.ts:40-47]()
- [packages/core/src/plugin/agent.ts:52-119]()
- [packages/core/src/plugin/plan.ts:27-94]()
- [packages/core/src/state.ts:29-32]()

---

## 2. Skills Discovery & SKILL.md Format

Skills are modular domain instruction sets discovered across project, global, and built-in directories.

### SKILL.md Structure & Parsing

- **Format**: Markdown files named `SKILL.md` containing frontmatter metadata followed by markdown instructions [packages/core/test/skill.test.ts:25-33]().
- **Model Output Representation**: `Skill.prepare` scans sibling files in the skill directory (up to a sampled limit of 10 files) and formats the instruction payload into `<skill_content>` XML blocks for inclusion in the LLM context window [packages/core/src/skill.ts:40-94]().

### Skill Service & Permissions

`Skill.Service` manages registered skills through transacted state editors and integrates with policy evaluation to filter out skills prohibited by organizational or project rules [packages/core/src/skill.ts:33-35, 115-178]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        SkillPrompt["User Skill Invocation / Prompt"]
        SkillFile["SKILL.md Content"]
        PolicyRules["Organization / Project Policies"]
    end

    subgraph "Code Entity Space"
        SkillService["Skill.Service<br/>(packages/core/src/skill.ts)"]
        SkillPrepare["Skill.prepare<br/>(packages/core/src/skill.ts)"]
        PermissionEval["Permission.evaluate<br/>(packages/core/src/permission.ts)"]
        FSUtilScan["FSUtil.Service / scan<br/>(packages/util/fs-util.ts)"]
    end

    SkillPrompt --> SkillService
    SkillFile --> SkillService
    PolicyRules --> PermissionEval
    SkillService -- "Prepares LLM content" --> SkillPrepare
    SkillPrepare -- "Scans directory" --> FSUtilScan
    PermissionEval -- "Filters allowed skills" --> SkillService
```

**Diagram: Natural Language Skill References Mapped to Skill Service Execution**

Sources:
- [packages/core/src/skill.ts:33-94]()
- [packages/core/src/skill.ts:115-178]()
- [packages/core/test/skill.test.ts:25-33]()

---

## 3. Slash Commands & Command Configuration

Commands map slash inputs or configuration templates to prompt executions, model switches, or subagent tasks.

### Command Plugin & Template Evaluation

- **Command Registration**: Commands are discovered via configuration documents and plugin registrations (`packages/core/src/plugin/command.ts`).
- **Templates & Interpolation**: Command templates support arguments which are parsed and interpolated into session prompts.
- **Execution Lifecycle**: Triggering a command invokes either an inline prompt action, switches the active model/agent, or spawns a delegated subagent execution thread.

Sources:
- [packages/core/src/plugin/command.ts]()

---

## 4. Subagent Jobs and Lifetimes

Subagents execute isolated tasks within child sessions spawned by tools or delegated commands.

### Subagent Orchestration & Lifetimes

- **Subagent Tool**: The built-in subagent tool allows primary agents to delegate discrete subtasks to secondary agent instances (e.g., `general`, `explore`).
- **Child Session Isolation**: Subagents run within dedicated child session scopes, inheriting restricted or tailored permissions sets while maintaining an independent message history.
- **Completion & Return**: Upon completion, subagent outputs are summarized and returned back to the parent session's context stream.

Sources:
- [packages/core/src/plugin/agent.ts:52-119]()

---

## Summary

The agents, skills, and commands subsystem integrates extensible definitions with Effect-managed state stores. `Agent.Service` and its configuration plugins control persona permissions and modes, `PlanPlugin.Plugin` manages Plan mode restrictions, `Skill.Service` indexes and prepares `SKILL.md` documents, and subagent tools coordinate isolated multi-tier execution lifecycles [packages/core/src/agent.ts:40-47] [packages/core/src/skill.ts:115-178] [packages/core/src/plugin/plan.ts:27-94]().

Sources:
- [packages/core/src/agent.ts:40-47]()
- [packages/core/src/skill.ts:115-178]()
- [packages/core/src/plugin/plan.ts:27-94]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/handlers/plugin/add.ts](packages/cli/src/commands/handlers/plugin/add.ts)
- [packages/cli/src/mini-host.ts](packages/cli/src/mini-host.ts)
- [packages/cli/test/fixture/tmpdir.ts](packages/cli/test/fixture/tmpdir.ts)
- [packages/cli/test/mini-host.test.ts](packages/cli/test/mini-host.test.ts)
- [packages/cli/test/plugin-add.test.ts](packages/cli/test/plugin-add.test.ts)
- [packages/core/src/config/discovery.ts](packages/core/src/config/discovery.ts)
- [packages/core/src/config/plugin/compatibility.ts](packages/core/src/config/plugin/compatibility.ts)
- [packages/core/src/config/plugin/policy.ts](packages/core/src/config/plugin/policy.ts)
- [packages/core/src/config/plugin/skill-scan.ts](packages/core/src/config/plugin/skill-scan.ts)
- [packages/core/src/config/watch.ts](packages/core/src/config/watch.ts)
- [packages/core/src/managed-policy.ts](packages/core/src/managed-policy.ts)
- [packages/core/src/plugin.ts](packages/core/src/plugin.ts)
- [packages/core/src/plugin/host.ts](packages/core/src/plugin/host.ts)
- [packages/core/src/plugin/internal.ts](packages/core/src/plugin/internal.ts)
- [packages/core/src/plugin/module.ts](packages/core/src/plugin/module.ts)
- [packages/core/src/plugin/promise.ts](packages/core/src/plugin/promise.ts)
- [packages/core/src/plugin/provider/llmgateway.ts](packages/core/src/plugin/provider/llmgateway.ts)
- [packages/core/src/plugin/sdk.ts](packages/core/src/plugin/sdk.ts)
- [packages/core/src/plugin/supervisor.ts](packages/core/src/plugin/supervisor.ts)
- [packages/core/src/session/generate.ts](packages/core/src/session/generate.ts)
- [packages/core/test/config/discovery.test.ts](packages/core/test/config/discovery.test.ts)
- [packages/core/test/config/policy.test.ts](packages/core/test/config/policy.test.ts)
- [packages/core/test/config/watch.test.ts](packages/core/test/config/watch.test.ts)
- [packages/core/test/npm.test.ts](packages/core/test/npm.test.ts)
- [packages/core/test/plugin.test.ts](packages/core/test/plugin.test.ts)
- [packages/core/test/plugin/fixture.ts](packages/core/test/plugin/fixture.ts)
- [packages/core/test/plugin/host.ts](packages/core/test/plugin/host.ts)
- [packages/core/test/plugin/module.test.ts](packages/core/test/plugin/module.test.ts)
- [packages/core/test/plugin/promise-tool-cancel.test.ts](packages/core/test/plugin/promise-tool-cancel.test.ts)
- [packages/core/test/plugin/promise-tool.test.ts](packages/core/test/plugin/promise-tool.test.ts)
- [packages/core/test/plugin/provider-dynamic.test.ts](packages/core/test/plugin/provider-dynamic.test.ts)
- [packages/core/test/plugin/provider-sap-ai-core.test.ts](packages/core/test/plugin/provider-sap-ai-core.test.ts)
- [packages/core/test/plugin/supervisor-reload.test.ts](packages/core/test/plugin/supervisor-reload.test.ts)
- [packages/core/test/plugin/supervisor.test.ts](packages/core/test/plugin/supervisor.test.ts)
- [packages/core/test/session-generate.test.ts](packages/core/test/session-generate.test.ts)
- [packages/core/test/shell-retention.test.ts](packages/core/test/shell-retention.test.ts)
- [packages/plugin/src/effect/session.ts](packages/plugin/src/effect/session.ts)
- [packages/plugin/src/effect/tool.ts](packages/plugin/src/effect/tool.ts)
- [packages/plugin/src/promise/adapter.ts](packages/plugin/src/promise/adapter.ts)
- [packages/plugin/src/promise/session.ts](packages/plugin/src/promise/session.ts)
- [packages/plugin/src/promise/tool.ts](packages/plugin/src/promise/tool.ts)
- [packages/protocol/src/groups/plugin.ts](packages/protocol/src/groups/plugin.ts)
- [packages/schema/src/config/policy.ts](packages/schema/src/config/policy.ts)
- [packages/schema/src/plugin.ts](packages/schema/src/plugin.ts)
- [packages/server/src/handlers/plugin.ts](packages/server/src/handlers/plugin.ts)
- [packages/util/src/npm.ts](packages/util/src/npm.ts)
- [services/site/src/docs/content/build/plugins/effect.mdx](services/site/src/docs/content/build/plugins/effect.mdx)
- [services/site/src/docs/content/build/plugins/server.mdx](services/site/src/docs/content/build/plugins/server.mdx)
- [specs/v2/README.md](specs/v2/README.md)
- [specs/v2/provider-policy.md](specs/v2/provider-policy.md)

</details>



## Purpose and Scope

The Plugin System provides the core supervisory runtime, module loading pipeline, and host registry that enable JavaScript/TypeScript modules to customize, extend, and transform OpenCode's behavior. This page details the implementation of the core plugin supervisor (`PluginSupervisor`), the Effect-backed plugin registry service (`Plugin.Service`), Promise and Effect plugin APIs, local/npm package loading, and plugin documentation/contracts.

Sources: [packages/core/src/plugin/internal.ts:1-120](), [packages/core/src/plugin/supervisor.ts:1-248]()

---

## Core Plugin Host, Supervisor & Internal Registry

OpenCode manages plugins through a supervisory architecture split across `Plugin.Service` (which controls lifecycle scopes, batch activations, and transform hooks) and `PluginSupervisor` (which orchestrates configuration sources, built-in internal plugins, SDK contributions, and instance-bound plugins).

- **`Plugin.Service`**: This Effect service holds active plugin slots, monitors scopes via `Scope.make()`, isolates transform failures using `State.group()`, and publishes updates to the event bus (`Plugin.Event.Updated`) [packages/core/src/plugin.ts:18-50]().
- **`PluginSupervisor`**: Implemented in [packages/core/src/plugin/supervisor.ts:119-248](), it coordinates pre/post internal requirements, resolves plugin operations via `ConfigPluginSource.Operation`, and manages reloads when revisions change.
- **Internal Registry**: Located in [packages/core/src/plugin/internal.ts:1-120](), it catalogs all built-in core services (such as `Agent.Service`, `Provider.Service`, `Command.Service`, `Tool.Service`, and `KV.Service`) and default extension plugins into a unified requirements group. The `PluginInternal.guarded` set prevents certain internal plugins from being removed [packages/core/src/plugin/supervisor.ts:38]().

### Plugin Activation and Supervisor Data Flow

```mermaid
graph TD
  CPS["ConfigPluginSource.Service"]
  PSup["PluginSupervisor.layer"]
  Mod["PluginModule.make()"]
  PService["Plugin.Service"]
  PHost["PluginHost.make()"]
  KVStore["KV.Service"]
  ScopeFork["Scope.fork()"]
  PluginEffect["plugin.effect()"]

  CPS -->| "operations()" | PSup
  PSup -->| "load(operation)" | Mod
  Mod -->| "Definition" | PSup
  PSup -->| "activate(generations)" | PService
  PService -->| "hold()" | ScopeFork
  ScopeFork --> PluginEffect
  PluginEffect -->| "storage" | KVStore
```

Sources: [packages/core/src/plugin/internal.ts:1-120](), [packages/core/src/plugin/supervisor.ts:119-248](), [packages/core/src/plugin/host.ts:53-158](), [packages/core/src/plugin.ts:18-102]()

---

## Promise and Effect Plugin APIs

Plugins interact with OpenCode through two primary API wrappers: the Promise-based API (`@opencode/plugin`) and the Effect-native API (`@opencode/plugin/effect`). Both expose identical domain facades while adapting return types and execution models to the author's preferred paradigm.

- **Promise API**: Exports helper definitions (`Plugin.define`) where `setup(ctx)` receives a client-compatible context and returns an optional cleanup function [packages/plugin/src/promise/adapter.ts:17](). The `fromPromise` function [packages/plugin/src/promise/adapter.ts:1-3]() adapts Promise-based plugins to the internal Effect runtime.
- **Effect API**: Located under `@opencode/plugin/effect`, it utilizes `Scope` for resource management and returns `Effect.Effect` workflows in `effect(ctx)`.
- **Session Hooks**: Session hooks provide interception points for prompts, generation parameters, compactions, titles, HTTP transport requests, web sockets, and error retries. These are exposed through the host context [packages/core/src/plugin/host.ts:75-163]().

### Plugin API Context Structure

```mermaid
graph LR
  Def["Plugin.define()"]
  AgentDomain["ctx.agent"]
  ModelDomain["ctx.model"]
  ProviderDomain["ctx.provider"]
  SessionDomain["ctx.session"]
  ToolDomain["ctx.tool"]
  StorageDomain["ctx.storage"]
  RpcDomain["ctx.rpc"]
  IntegrationDomain["ctx.integration"]
  PermissionDomain["ctx.permission"]

  Def -->| "setup / effect" | AgentDomain
  Def -->| "setup / effect" | ModelDomain
  Def -->| "setup / effect" | ProviderDomain
  Def -->| "setup / effect" | SessionDomain
  Def -->| "setup / effect" | ToolDomain
  Def -->| "setup / effect" | StorageDomain
  Def -->| "setup / effect" | RpcDomain
  Def -->| "setup / effect" | IntegrationDomain
  Def -->| "setup / effect" | PermissionDomain
```

Sources: [packages/core/src/plugin/host.ts:53-158](), [packages/plugin/src/promise/adapter.ts:1-17]()

---

## npm and Local Plugin Loading & Module Resolution

Plugins can be loaded from three distinct sources: built-in internal registrations, local filesystem paths/modules, and remote npm packages managed by Bun.

- **Local Loading**: Local plugin paths specified in `opencode.json(c)` or discovered under `.opencode/plugins/` are resolved and loaded via dynamic imports. The `PluginModule.make()` service handles module loading [packages/core/src/plugin/supervisor.ts:125]().
- **npm Resolution**: Handled via the `Npm.Service`, supporting sanitization of specifiers (`Npm.sanitize`), git repositories (`git+https://`, `github:`), and automated caching [packages/core/test/npm.test.ts:114-154](). `Npm.isRegistryPackage` and `Npm.isInstallablePackage` determine the type of package [packages/core/test/npm.test.ts:128-154]().
- **Error Isolation**: Module loading failures are caught by `PluginSupervisor.resolve` [packages/core/src/plugin/supervisor.ts:17-117](), returning descriptive error references without halting healthy plugins or corrupting the active generation.

Sources: [packages/core/src/plugin/supervisor.ts:17-125](), [packages/core/test/npm.test.ts:114-160]()

---

## Plugin Contracts & TUI/GUI Integration

Plugins can contribute UI extensions, dialogs, routes, and keybindings to the Terminal UI (TUI) and graphical interfaces through specialized contract definitions.

- **TUI Contracts**: Plugins register custom TUI behaviors via route definitions and related helper structures. The TUI part of a plugin is exported under `./tui`.
- **GUI Contracts**: GUI parts are exported as `./gui-experimental` and run in the OpenCode Desktop application [packages/core/test/plugin.test.ts:129]().
- **RPC Contracts**: Plugins can define typed RPC contracts via `./rpc` exports, allowing other parts and clients to interact with the server-side plugin. The `rpcFromEffect` function handles conversion between Effect-based RPC and Promise-based RPC [packages/plugin/src/promise/adapter.ts:79-160]().
- **Transforms**: State mutations allow plugins to inject or filter providers and models sequentially during startup.

Sources: [packages/core/test/plugin.test.ts:113-165](), [packages/plugin/src/promise/adapter.ts:79-160]()

---

## Diagrams Bridging Natural Language to Code Entities

### Diagram 1: Plugin Supervisory Architecture Mapping

```mermaid
graph TD
  NLSupervisor["Plugin Supervisor & Activation"]
  NLLoad["Module Discovery & npm Caching"]
  NLScopes["Lifecycle & Resource Cleanup"]

  CESupervisor["PluginSupervisor.layer packages/core/src/plugin/supervisor.ts:119"]
  CEModule["PluginModule.make() packages/core/src/plugin/supervisor.ts:125"]
  CEService["Plugin.Service packages/core/src/plugin.ts:18"]
  CEScope["Scope.make() packages/core/src/plugin.ts:22"]

  NLSupervisor --> CESupervisor
  NLLoad --> CEModule
  NLSupervisor --> CEService
  NLScopes --> CEScope
```

Sources: [packages/core/src/plugin/internal.ts:1-120](), [packages/core/src/plugin/supervisor.ts:119-248](), [packages/core/src/plugin.ts:18-102]()

### Diagram 2: RPC and Stream Adapter Mapping

```mermaid
graph LR
  NLStream["Stream Conversion Adapter"]
  NLClient["Portable RPC Client Definition"]
  NLHandler["RPC Handler Registration"]

  CEStream["Plugin.Event.makeStreams packages/plugin/src/promise/adapter.ts:47"]
  CEClient["Plugin.Rpc.client packages/plugin/src/promise/adapter.ts:83"]
  CERegister["Plugin.Rpc.register packages/plugin/src/promise/adapter.ts:121"]

  NLStream --> CEStream
  NLClient --> CEClient
  NLHandler --> CERegister
```

Sources: [packages/plugin/src/promise/adapter.ts:47-160]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/credential.ts](packages/core/src/credential.ts)
- [packages/core/src/instructions/index.ts](packages/core/src/instructions/index.ts)
- [packages/core/src/integration.ts](packages/core/src/integration.ts)
- [packages/core/src/mcp/client.ts](packages/core/src/mcp/client.ts)
- [packages/core/src/mcp/connection.ts](packages/core/src/mcp/connection.ts)
- [packages/core/src/mcp/event-errors.ts](packages/core/src/mcp/event-errors.ts)
- [packages/core/src/mcp/index.ts](packages/core/src/mcp/index.ts)
- [packages/core/src/mcp/oauth.ts](packages/core/src/mcp/oauth.ts)
- [packages/core/src/mcp/pool.ts](packages/core/src/mcp/pool.ts)
- [packages/core/src/tool/AGENTS.md](packages/core/src/tool/AGENTS.md)
- [packages/core/src/tool/mcp.ts](packages/core/src/tool/mcp.ts)
- [packages/core/src/util/canonical-json.ts](packages/core/src/util/canonical-json.ts)
- [packages/core/test/credential.test.ts](packages/core/test/credential.test.ts)
- [packages/core/test/fixture/mcp.ts](packages/core/test/fixture/mcp.ts)
- [packages/core/test/instructions/index.test.ts](packages/core/test/instructions/index.test.ts)
- [packages/core/test/integration.test.ts](packages/core/test/integration.test.ts)
- [packages/core/test/mcp-events.test.ts](packages/core/test/mcp-events.test.ts)
- [packages/core/test/mcp-oauth.test.ts](packages/core/test/mcp-oauth.test.ts)
- [packages/core/test/mcp.test.ts](packages/core/test/mcp.test.ts)
- [packages/plugin/src/effect/integration.ts](packages/plugin/src/effect/integration.ts)
- [packages/plugin/src/promise/integration.ts](packages/plugin/src/promise/integration.ts)
- [packages/protocol/src/groups/integration.ts](packages/protocol/src/groups/integration.ts)
- [packages/schema/src/credential.ts](packages/schema/src/credential.ts)
- [packages/schema/src/integration.ts](packages/schema/src/integration.ts)
- [packages/schema/src/mcp-event.ts](packages/schema/src/mcp-event.ts)
- [packages/schema/src/mcp.ts](packages/schema/src/mcp.ts)
- [packages/server/src/handlers/integration.ts](packages/server/src/handlers/integration.ts)
- [packages/tui/src/component/dialog-integration.tsx](packages/tui/src/component/dialog-integration.tsx)
- [packages/tui/test/cli/cmd/tui/integration-options.test.ts](packages/tui/test/cli/cmd/tui/integration-options.test.ts)
- [packages/tui/test/cli/tui/dialog-integration.test.tsx](packages/tui/test/cli/tui/dialog-integration.test.tsx)
- [patches/@modelcontextprotocol%2Fclient@2.4.0.patch](patches/@modelcontextprotocol%2Fclient@2.4.0.patch)
- [script/upgrade-mcp-sdk.ts](script/upgrade-mcp-sdk.ts)

</details>



This page documents how OpenCode connects to Model Context Protocol (MCP) servers, manages server configurations and states, executes OAuth authentication flows, adapts MCP-backed tools, resources, and websearch, and provides interactive management via the TUI MCP dialog and GUI panels.

---

## Overview

The `Mcp` namespace (`packages/core/src/mcp/index.ts`) manages integration with external Model Context Protocol servers, allowing OpenCode agents to access external resources (files, APIs, database schemas) and execute tools exposed via MCP servers. Its responsibilities include:

- Establishing connections to local subprocesses or remote HTTP/SSE endpoints using transports from `@modelcontextprotocol/client` [packages/core/src/mcp/client.ts:6-28]().
- Maintaining per-server connection states (`connected`, `disabled`, `failed`, `needs_auth`, `pending`) to track availability and authentication requirements [packages/core/src/mcp/index.ts:51-101]().
- Converting MCP tool definitions into internal AI tools usable by agents via `McpTool` wrappers [packages/core/src/tool/mcp.ts:37-117]().
- Exposing MCP prompts, resource catalogs, and resources for session-level retrieval [packages/core/src/mcp/index.ts:67-74]().

```mermaid
graph TD
  subgraph MCP_Namespace["MCP Namespace"]
    MCPService["Mcp.Service\n(packages/core/src/mcp/index.ts:160)"]
    MCPStatus["servers()\n(packages/core/src/mcp/index.ts:161)"]
    MCPTools["tools()\n(packages/core/src/tool/mcp.ts:52)"]
    MCPResources["resourceCatalog()\n(packages/core/src/mcp/index.ts:71)"]
  end

  subgraph ClientSubsystem["Client & Transport"]
    McpConnect["McpClient.Connection\n(packages/core/src/mcp/client.ts:135)"]
  end

  subgraph OAuthSubsystem["OAuth & Credential Store"]
    McpOAuthAuthorize["McpOAuth.authorize\n(packages/core/src/mcp/oauth.ts:1)"]
    CredentialService["Credential.Service\n(packages/core/src/credential.ts:43)"]
  end

  MCPService --> MCPStatus
  MCPService --> MCPTools
  MCPService --> MCPResources
  MCPService --> McpConnect
  MCPService --> McpOAuthAuthorize
  McpOAuthAuthorize --> CredentialService
```

Sources: [packages/core/src/mcp/index.ts:67-161](), [packages/core/src/mcp/client.ts:1-38](), [packages/core/src/mcp/oauth.ts:1-34](), [packages/core/src/tool/mcp.ts:37-117](), [packages/core/src/credential.ts:43-83]()

---

## Configuration & Client Connection

MCP servers are defined under the `mcp` configuration schema. Servers fall into two primary connection types:

1. **Local Servers**: Spawned as child processes via `McpStdio.make` (`packages/core/src/mcp/stdio.ts`) which runs through the location's `Environment` spawner rather than SDK's host-bound `StdioClientTransport`. This ensures workspace-backed locations execute their MCP servers within the correct environment and sandbox [packages/core/src/mcp/stdio.ts:1-60]().
2. **Remote Servers**: Connected over HTTP or Server-Sent Events using `StreamableHTTPClientTransport` [packages/core/src/mcp/client.ts:14](), supporting absolute URLs, custom headers, and optional OAuth configuration [packages/core/src/mcp/oauth.ts:28-34]().

The connection manager coordinates startup grace periods (`STARTUP_GRACE_MS`) so that model calls waiting for still-connecting servers do not fail prematurely [packages/core/src/mcp/index.ts:126-127]().

```mermaid
stateDiagram-v2
  [*] --> pending : Connect invoked
  pending --> connected : Handshake successful
  pending --> failed : Connection timeout or error
  pending --> needs_auth : UnauthorizedError / 401
  needs_auth --> connected : OAuth flow completed
  connected --> failed : Connection dropped
```

Sources: [packages/core/src/mcp/client.ts:1-38](), [packages/core/src/mcp/index.ts:103-128](), [packages/core/src/mcp/stdio.ts:1-60]()

---

## OAuth Authentication Flows

Remote MCP servers requiring authentication trigger `McpOAuth` flows (`packages/core/src/mcp/oauth.ts`) [packages/core/src/mcp/oauth.ts:1](). When a connection attempt encounters authorization requirements or `UnauthorizedError`, the server state transitions to `needs_auth`.

- **`McpOAuth.authorize`**: Manages dynamic client registration (CIMD), PKCE code verifier generation, authorization URL construction, and loopback callback handling [packages/core/src/mcp/oauth.ts:1-34]().
- **Refresh De-duplication**: Concurrent token refreshes share a single request through internal locks to avoid race conditions [packages/core/src/credential.ts:142-157]().
- **`Credential.Service`**: Stores access and refresh tokens securely in association with the server's integration ID [packages/core/src/credential.ts:43-83]().

Sources: [packages/core/src/mcp/oauth.ts:1-34](), [packages/core/src/credential.ts:43-157](), [packages/core/test/mcp-oauth.test.ts:92-110]()

---

## MCP Tools, Prompts & Resources

Connected MCP servers expose capabilities that are dynamically mapped into OpenCode's runtime systems:

- **Tools**: Converted via `McpTool.layer` (`packages/core/src/tool/mcp.ts`) to execute remote tool calls with argument validation, session scoping, and error handling (`ToolCallError`, `NotFoundError`) [packages/core/src/tool/mcp.ts:37-117](). Discovered tools are automatically namespaced using `normalizedName` [packages/core/src/tool/mcp.ts:23-25]() and integrated with Code Mode (`codemode: true` by default) [packages/core/src/tool/mcp.ts:57]().
- **Prompts**: Retrieved via `Mcp.Interface.prompts` to populate reusable prompt templates [packages/core/src/mcp/index.ts:64-65]().
- **Resources**: Managed through `resourceCatalog`, `resources`, and `readResource` handlers on `Mcp.Interface` [packages/core/src/mcp/index.ts:67-74]().

Sources: [packages/core/src/mcp/index.ts:60-74](), [packages/core/src/tool/mcp.ts:23-153]()

---

## TUI MCP Dialog & GUI Panels

Interactive management of MCP servers is available through both terminal and graphical interfaces:

- **TUI Integration/MCP Dialog (`DialogIntegration`)**: Displays connection status, allows toggling connections, and routes auth-gated servers into authentication workflows [packages/tui/src/component/dialog-integration.tsx:99-171]().
- **GUI Session Server Panel (`SessionServerPanel`)**: Located in `packages/gui-plugins/src/details/server-panel.tsx`, it exposes service drawers for MCP servers, loaded extensions, and skills, providing realtime error visibility and status inspection.

Sources: [packages/tui/src/component/dialog-integration.tsx:99-171]()

---

## Natural Language Space to Code Entity Space Mappings

### MCP Server Connection & Tool Execution Flow

```mermaid
graph LR
  subgraph Natural_Language["Natural Language Space"]
    NL_Query["'Use the jira MCP tool to find issue 123'"]
  end

  subgraph Code_Entity_Space["Code Entity Space"]
    SessionRunner["Session.Service\n(packages/core/src/session.ts)"]
    ToolService["Tool.Service\n(packages/core/src/tool.ts)"]
    McpToolLayer["McpTool.Service\n(packages/core/src/tool/mcp.ts:35)"]
    McpInterface["Mcp.Service\n(packages/core/src/mcp/index.ts:160)"]
    McpClientConn["McpClient.Connection\n(packages/core/src/mcp/client.ts:135)"]
  end

  NL_Query --> SessionRunner
  SessionRunner --> ToolService
  ToolService -- "Registers MCP tools" --> McpToolLayer
  McpToolLayer -- "Calls" --> McpInterface
  McpInterface -- "Manages connection" --> McpClientConn
```

Sources: [packages/core/src/mcp/index.ts:160](), [packages/core/src/tool/mcp.ts:35](), [packages/core/src/mcp/client.ts:135]()

### TUI & GUI Interaction Flow

```mermaid
graph TD
  subgraph Natural_Language["User Action Space"]
    UserToggle["'Toggle MCP server connection or sign in via OAuth'"]
  end

  subgraph Code_Entity_Space["Code Entity Space"]
    DialogIntegration["DialogIntegration\n(packages/tui/src/component/dialog-integration.tsx:99)"]
    McpOAuth["McpOAuth.authorize\n(packages/core/src/mcp/oauth.ts:98)"]
    McpService["Mcp.Service\n(packages/core/src/mcp/index.ts:160)"]
    McpStdio["McpStdio\n(packages/core/src/mcp/stdio.ts)"]
  end

  UserToggle --> DialogIntegration
  DialogIntegration --> McpOAuth
  DialogIntegration --> McpService
  McpService --> McpStdio
```

Sources: [packages/tui/src/component/dialog-integration.tsx:99](), [packages/core/src/mcp/oauth.ts:98](), [packages/core/src/mcp/index.ts:160](), [packages/core/src/mcp/stdio.ts:1]()

---

## References

- MCP Core Service: [packages/core/src/mcp/index.ts]()
- MCP Client & Transport: [packages/core/src/mcp/client.ts]()
- MCP Stdio Spawner: [packages/core/src/mcp/stdio.ts]()
- MCP OAuth: [packages/core/src/mcp/oauth.ts]()
- MCP Tool Integration: [packages/core/src/tool/mcp.ts]()
- TUI Integration Dialog: [packages/tui/src/component/dialog-integration.tsx]()
- MCP Tests: [packages/core/test/mcp.test.ts](), [packages/core/test/mcp-oauth.test.ts]()

---

# Page: Filesystem, Search & Projects

# Filesystem, Search & Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config/variable.ts](packages/core/src/config/variable.ts)
- [packages/core/src/filesystem.ts](packages/core/src/filesystem.ts)
- [packages/core/src/filesystem/fff.bun.ts](packages/core/src/filesystem/fff.bun.ts)
- [packages/core/src/filesystem/fff.node.ts](packages/core/src/filesystem/fff.node.ts)
- [packages/core/src/filesystem/fff.ts](packages/core/src/filesystem/fff.ts)
- [packages/core/src/filesystem/location-watcher.ts](packages/core/src/filesystem/location-watcher.ts)
- [packages/core/src/filesystem/search.ts](packages/core/src/filesystem/search.ts)
- [packages/core/src/filesystem/watcher.ts](packages/core/src/filesystem/watcher.ts)
- [packages/core/src/git.ts](packages/core/src/git.ts)
- [packages/core/src/github-copilot/models.ts](packages/core/src/github-copilot/models.ts)
- [packages/core/src/instance.ts](packages/core/src/instance.ts)
- [packages/core/src/location-service-map.ts](packages/core/src/location-service-map.ts)
- [packages/core/src/location-services.ts](packages/core/src/location-services.ts)
- [packages/core/src/location.ts](packages/core/src/location.ts)
- [packages/core/src/modal/models.ts](packages/core/src/modal/models.ts)
- [packages/core/src/plugin/instance.ts](packages/core/src/plugin/instance.ts)
- [packages/core/src/plugin/provider/digitalocean.ts](packages/core/src/plugin/provider/digitalocean.ts)
- [packages/core/src/plugin/provider/github-copilot.ts](packages/core/src/plugin/provider/github-copilot.ts)
- [packages/core/src/plugin/provider/modal.ts](packages/core/src/plugin/provider/modal.ts)
- [packages/core/src/plugin/provider/refresh.ts](packages/core/src/plugin/provider/refresh.ts)
- [packages/core/src/plugin/vcs/git.ts](packages/core/src/plugin/vcs/git.ts)
- [packages/core/src/plugin/vcs/hg.ts](packages/core/src/plugin/vcs/hg.ts)
- [packages/core/src/project.ts](packages/core/src/project.ts)
- [packages/core/src/project/icon.ts](packages/core/src/project/icon.ts)
- [packages/core/src/project/schema.ts](packages/core/src/project/schema.ts)
- [packages/core/src/project/sql.ts](packages/core/src/project/sql.ts)
- [packages/core/src/pty.ts](packages/core/src/pty.ts)
- [packages/core/src/repository-cache.ts](packages/core/src/repository-cache.ts)
- [packages/core/src/repository.ts](packages/core/src/repository.ts)
- [packages/core/src/ripgrep.ts](packages/core/src/ripgrep.ts)
- [packages/core/src/ripgrep/binary.ts](packages/core/src/ripgrep/binary.ts)
- [packages/core/src/session/move.ts](packages/core/src/session/move.ts)
- [packages/core/src/session/revert.ts](packages/core/src/session/revert.ts)
- [packages/core/src/session/runner/model.ts](packages/core/src/session/runner/model.ts)
- [packages/core/src/snapshot.ts](packages/core/src/snapshot.ts)
- [packages/core/src/tool/plugin/glob.ts](packages/core/src/tool/plugin/glob.ts)
- [packages/core/src/tool/plugin/grep.ts](packages/core/src/tool/plugin/grep.ts)
- [packages/core/src/tool/plugin/question.ts](packages/core/src/tool/plugin/question.ts)
- [packages/core/src/util/git-executable.ts](packages/core/src/util/git-executable.ts)
- [packages/core/src/vcs.ts](packages/core/src/vcs.ts)
- [packages/core/src/vcs/patch.ts](packages/core/src/vcs/patch.ts)
- [packages/core/test/filesystem/search.test.ts](packages/core/test/filesystem/search.test.ts)
- [packages/core/test/filesystem/watcher.test.ts](packages/core/test/filesystem/watcher.test.ts)
- [packages/core/test/fixture/git.ts](packages/core/test/fixture/git.ts)
- [packages/core/test/git.test.ts](packages/core/test/git.test.ts)
- [packages/core/test/github-copilot/models.test.ts](packages/core/test/github-copilot/models.test.ts)
- [packages/core/test/instance-vanilla.test.ts](packages/core/test/instance-vanilla.test.ts)
- [packages/core/test/location-filesystem.test.ts](packages/core/test/location-filesystem.test.ts)
- [packages/core/test/location-layer.test.ts](packages/core/test/location-layer.test.ts)
- [packages/core/test/location-missing-project.test.ts](packages/core/test/location-missing-project.test.ts)
- [packages/core/test/modal/models.test.ts](packages/core/test/modal/models.test.ts)
- [packages/core/test/plugin/provider-digitalocean.test.ts](packages/core/test/plugin/provider-digitalocean.test.ts)
- [packages/core/test/plugin/provider-github-copilot.test.ts](packages/core/test/plugin/provider-github-copilot.test.ts)
- [packages/core/test/project-icon.test.ts](packages/core/test/project-icon.test.ts)
- [packages/core/test/project.test.ts](packages/core/test/project.test.ts)
- [packages/core/test/reference.test.ts](packages/core/test/reference.test.ts)
- [packages/core/test/repository-cache.test.ts](packages/core/test/repository-cache.test.ts)
- [packages/core/test/repository.test.ts](packages/core/test/repository.test.ts)
- [packages/core/test/ripgrep.test.ts](packages/core/test/ripgrep.test.ts)
- [packages/core/test/session-move.test.ts](packages/core/test/session-move.test.ts)
- [packages/core/test/snapshot.test.ts](packages/core/test/snapshot.test.ts)
- [packages/core/test/tool-search.test.ts](packages/core/test/tool-search.test.ts)
- [packages/core/test/util/git-executable.test.ts](packages/core/test/util/git-executable.test.ts)
- [packages/core/test/vcs-hg.test.ts](packages/core/test/vcs-hg.test.ts)
- [packages/core/test/vcs.test.ts](packages/core/test/vcs.test.ts)
- [packages/protocol/src/api.ts](packages/protocol/src/api.ts)
- [packages/protocol/src/client.ts](packages/protocol/src/client.ts)
- [packages/protocol/src/groups/fs.ts](packages/protocol/src/groups/fs.ts)
- [packages/protocol/src/groups/project.ts](packages/protocol/src/groups/project.ts)
- [packages/protocol/src/groups/vcs.ts](packages/protocol/src/groups/vcs.ts)
- [packages/schema/src/project.ts](packages/schema/src/project.ts)
- [packages/schema/src/vcs.ts](packages/schema/src/vcs.ts)
- [packages/server/src/handlers.ts](packages/server/src/handlers.ts)
- [packages/server/src/handlers/fs.ts](packages/server/src/handlers/fs.ts)
- [packages/server/src/handlers/project.ts](packages/server/src/handlers/project.ts)
- [packages/server/src/handlers/vcs.ts](packages/server/src/handlers/vcs.ts)
- [packages/server/test/fs.test.ts](packages/server/test/fs.test.ts)

</details>



This page covers the technical implementation of core file management, text/path search infrastructure, live file watching, and project/location/instance resolution within OpenCode's Effect-based runtime (`packages/core`).

---

## 1. Filesystem Service & Safe Resolution

The filesystem service (`packages/core/src/filesystem.ts`) provides a secure, Effect-based abstraction over host storage operations (`read`, `list`, `find`, and `write`), constraining paths within the active workspace or project directory `[packages/core/src/filesystem.ts:100-107]()`.

At service initialization, `FileSystem.Service` evaluates the canonical root directory using `Location.Service` `[packages/core/src/filesystem.ts:114-115]()`. For workspace-backed locations, host realpath probing is bypassed at boot to prevent blocking on unmounted or virtual environments; otherwise, `fs.realPath` resolves the host path while classifying errors into tagged effects such as `DirectoryNotFoundError` or `DirectoryAccessDeniedError` `[packages/core/src/filesystem.ts:117-140]()`.

Path resolution helper `resolve` verifies that input paths do not contain null bytes (`\u0000`), resolves them relative to the location directory, and checks containment via `FSUtil.contains` before executing realpath validation `[packages/core/src/filesystem.ts:141-154]()`.

### Diagram: Filesystem Read Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
  A["Client Request"] -->|"FileSystem.ReadInput"| B["FileSystem.Service.read"]
  B -->|"Path Resolution"| C["resolve(input.path)"]
  C -->|"Validation"| D{"Contains null bytes or outside root?"}
  D -- "Yes" --> E["FileSystem.NotFoundError"]
  D -- "No" --> F["fs.realPath(target.real)"]
  F --> G["fs.stat(target.real)"]
  G --> H{"Is File?"}
  H -- "No" --> E
  H -- "Yes" --> I["Return FileStream / Metadata"]

  subgraph "Code Entity Space"
    B["FileSystem.Service.read"]
    C["resolve"]
    E["NotFoundError"]
    F["fs.realPath"]
    G["fs.stat"]
    I["File"]
  end
```
Sources: `[packages/core/src/filesystem.ts:13-174]()`

---

## 2. Ripgrep & Fast Search (FileSystemSearch)

OpenCode delegates fast file and pattern searching to `Ripgrep.Service` (`packages/core/src/ripgrep.ts`) and `FileSystemSearch.Service` (`packages/core/src/filesystem/search.ts`). 

### Ripgrep Binary Execution
`Ripgrep.Service` invokes the underlying `ripgrep` binary through `environment.spawner.spawn` `[packages/core/src/ripgrep.ts:120-122]()`. It supports three primary execution modes:
- `find`: Discovers paths matching a wildcard or pattern with entry streaming (`onEntry`) `[packages/core/src/ripgrep.ts:60-61]()`.
- `glob`: Collects file paths matching glob specifications `[packages/core/src/ripgrep.ts:63-70]()`.
- `grep`: Searches file contents returning structured `Match` objects with submatches and absolute offsets `[packages/core/src/ripgrep.ts:72-81]()`.

Stdout streams are line-decoded, parsed, and checked against limits or abort signals `[packages/core/src/ripgrep.ts:128-154]()`.

### FileSystemSearch Layers
`FileSystemSearch` provides two alternative backing layers depending on capability and configuration:
1. `ripgrepLayer`: Maintains an in-memory index using `fuzzysort` prepared entries, refreshed periodically (every 10 seconds) or lazily upon search requests `[packages/core/src/filesystem/search.ts:25-114]()`. It handles home-directory scans by applying protective exclusions (`Protected.names()`) `[packages/core/src/filesystem/search.ts:60-73]()`.
2. `makeFffLayer`: Integrates the native `Fff` search library (`aiMode: true`, `disableMmapCache: true`) for high-performance indexing when available `[packages/core/src/filesystem/search.ts:116-138]()`.

### Diagram: Search Resolution Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
  A["Client Find Request"] -->|"FileSystem.FindInput"| B["FileSystemSearch.Service.find"]
  B -->|"Check Refresh Interval"| C{"Initialized & Not Expired?"}
  C -- "Yes" --> D["search(index, input)"]
  C -- "No" --> E["refresh()"]
  E --> F["scan()"]
  F --> G["ripgrep.find()"]
  G --> H["onEntry (fuzzysort.prepare)"]
  H --> I["Update Index"]
  I --> D
  D --> J["fuzzysort.go()"]
  J --> K["Map to FileSystem.Entry[]"]
  K --> L["Return FileSystem.Entry[]"]

  subgraph "Code Entity Space"
    B["FileSystemSearch.Service.find"]
    D["search"]
    E["refresh"]
    F["scan"]
    G["Ripgrep.Service.find"]
    H["fuzzysort.prepare"]
    J["fuzzysort.go"]
    K["FileSystem.Entry.make"]
  end
```
Sources: `[packages/core/src/filesystem/search.ts:53-114]`, `[packages/core/src/ripgrep.ts:83-162]()`

---

## 3. File Watchers & Native Subscriptions

Live file system updates are managed by `Watcher.Service` (`packages/core/src/filesystem/watcher.ts`), which wraps native file watching bindings (`@parcel/watcher` / Node `fs.watch`) via the `Native` service `[packages/core/src/filesystem/watcher.ts:4-13]()`.

- **Subscription Management**: Subscriptions are pooled and deduplicated using Effect's `RcMap`, matching structural watch inputs (target path, type: `file`, `entries`, or `directory`, and ignore globs) `[packages/core/src/filesystem/watcher.ts:94-127]()`.
- **Event Broadcasting**: Events are published through unbounded Effect `PubSub` queues and transformed into Effect `Stream` instances for consumers `[packages/core/src/filesystem/watcher.ts:97-146]()`.

Sources: `[packages/core/src/filesystem/watcher.ts:1-273]()`

---

## 4. Project, Location & Instance Resolution

OpenCode resolves execution contexts across repositories, workspaces, and working trees using `Project.Service` (`packages/core/src/project.ts`) and `Location.Service` (`packages/core/src/location.ts`).

### Project Resolution & Database Persistence
`Project.Service` maps absolute directories to persistent project records stored in SQLite (`ProjectTable`) `[packages/core/src/project.ts:73-74]()`. 
- `resolve`: Detects project roots (using markers like `.git`, `.hg`), handles worktree relationships, and upserts metadata atomically `[packages/core/src/project.ts:49-58]`, `[packages/core/src/project.ts:117-146]()`.
- `activate`: Throttles project activity updates (at most once per minute) to maintain recency ordering in project listings `[packages/core/src/project.ts:71-72]`, `[packages/core/src/project.ts:60-60]()`.
- `sweep`: Automatically archives projects whose known working directories no longer exist on disk `[packages/core/src/project.ts:75-76]`, `[packages/core/src/project.ts:61-61]()`.

### Diagram: Project Resolution Flow
```mermaid
graph TD
  A["AbsolutePath Input"] --> B["Project.Service.resolve"]
  B --> C["Project.root"]
  C --> D["upsertProject(db, project)"]
  D --> E["db.select(ProjectTable)"]
  E --> F{"previous.canonical exists & is gone?"}
  F -- "Yes" --> G["db.update(ProjectTable) (worktree)"]
  F -- "No" --> H{"Project.time_archived is not null?"}
  H -- "Yes" --> I["db.update(ProjectTable) (unarchive)"]
  I --> J["bus.publish(ProjectSchema.Event.Updated)"]
  G --> J
  J --> K["ProjectIcon.refresh"]
  K --> L["Return Project.Resolved"]

  subgraph "Code Entity Space"
    B["Project.Service.resolve"]
    C["Project.root"]
    D["upsertProject"]
    E["db.select"]
    G["db.update"]
    I["db.update"]
    J["bus.publish"]
    K["ProjectIcon.refresh"]
    L["Project.Resolved"]
  end
```
Sources: `[packages/core/src/project.ts:49-146]`, `[packages/core/src/location.ts:1-39]()`

---

## 5. Snapshots & Git Integration

Working tree state and version control metadata are coordinated via `Git.Service` (`packages/core/src/git.ts`) and `Snapshot.Service` (`packages/core/src/snapshot.ts`). Working trees (`WorktreeTable`) link project clones and alternate subdirectories to their owning project identifiers, enabling the system to trace context across branches, worktrees, and isolated sandboxes without redundant repository scans `[packages/core/src/project.ts:148-174]()`.

- **Repository Discovery & Operations**: `Git.Service` provides robust abstractions for repository discovery, cloning, fetching, branch checks, and tree captures `[packages/core/src/git.ts:96-177]()`.
- **Custom Git Configuration**: OpenCode injects an isolated `opencode.gitconfig` file inside `$GIT_DIR` configured with optimized indexes (`version = 4`, `manyFiles = true`, `splitIndex = false`) to accelerate status and diff operations `[packages/core/src/git.ts:21-40]()`.

Sources: `[packages/core/src/git.ts:1-181]`, `[packages/core/src/project.ts:148-174]()`

---

# Page: Persistence: Database & Migrations

# Persistence: Database & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/tsconfig.json](packages/ai/tsconfig.json)
- [packages/core/schema.json](packages/core/schema.json)
- [packages/core/script/migration.ts](packages/core/script/migration.ts)
- [packages/core/src/database/database.ts](packages/core/src/database/database.ts)
- [packages/core/src/database/migration.gen.ts](packages/core/src/database/migration.gen.ts)
- [packages/core/src/database/migration.ts](packages/core/src/database/migration.ts)
- [packages/core/src/database/migration/20260309230000_move_org_to_state.ts](packages/core/src/database/migration/20260309230000_move_org_to_state.ts)
- [packages/core/src/database/migration/20260312043431_session_message_cursor.ts](packages/core/src/database/migration/20260312043431_session_message_cursor.ts)
- [packages/core/src/database/migration/20260410174513_workspace-name.ts](packages/core/src/database/migration/20260410174513_workspace-name.ts)
- [packages/core/src/database/migration/20260427172553_slow_nightmare.ts](packages/core/src/database/migration/20260427172553_slow_nightmare.ts)
- [packages/core/src/database/migration/20260622170816_reset_v2_session_state.ts](packages/core/src/database/migration/20260622170816_reset_v2_session_state.ts)
- [packages/core/src/database/migration/20260804233008_loose_psylocke.ts](packages/core/src/database/migration/20260804233008_loose_psylocke.ts)
- [packages/core/src/database/migration/20260805200742_import_legacy_credentials.ts](packages/core/src/database/migration/20260805200742_import_legacy_credentials.ts)
- [packages/core/src/database/schema.gen.ts](packages/core/src/database/schema.gen.ts)
- [packages/core/src/database/sqlite.bun.ts](packages/core/src/database/sqlite.bun.ts)
- [packages/core/src/database/sqlite.node.ts](packages/core/src/database/sqlite.node.ts)
- [packages/core/src/database/sqlite.workerd.ts](packages/core/src/database/sqlite.workerd.ts)
- [packages/core/src/session/info.ts](packages/core/src/session/info.ts)
- [packages/core/src/session/sql.ts](packages/core/src/session/sql.ts)
- [packages/core/test/database-migration.test.ts](packages/core/test/database-migration.test.ts)
- [packages/core/test/database.test.ts](packages/core/test/database.test.ts)
- [packages/core/test/sqlite-workerd.test.ts](packages/core/test/sqlite-workerd.test.ts)
- [packages/core/tsconfig.json](packages/core/tsconfig.json)
- [packages/core/tsconfig.tests.json](packages/core/tsconfig.tests.json)
- [packages/schema/src/session.ts](packages/schema/src/session.ts)

</details>



### Purpose and Scope
This section details the persistence layer of OpenCode, implemented using SQLite across multiple JavaScript runtimes (Bun, Node.js, and Cloudflare Workers via Workerd). It covers the Effect-based Drizzle ORM integration, runtime-agnostic database drivers, transactional schema migrations, legacy credential and data upgrade pipelines, and internal key-value storage mechanisms.

---

### 1. SQLite Drivers & Multi-Runtime Abstraction

OpenCode abstracts SQLite access behind a unified Effect `SqlClient` interface, allowing the core runtime to operate seamlessly across different hosting environments:
- **Bun**: Leverages native high-performance bindings via `bun:sqlite` in `[packages/core/src/database/sqlite.bun.ts:1-13]()`.
- **Node.js**: Uses standard Node SQLite bindings in `[packages/core/src/database/sqlite.node.ts:1-13]()`.
- **Cloudflare Workerd**: Integrates with Durable Object SQLite storage in `[packages/core/src/database/sqlite.workerd.ts:1-175]()`.

The runtime selector layer in `[packages/core/src/database/database.ts:71-86]()` defines shared helpers like `layer` to wrap platform-specific execution primitives.

```mermaid
graph TD
    subgraph "Code Entity Space"
    A["Database.layer"] -->|Bun Runtime| B["sqlite.bun.ts"]
    A["Database.layer"] -->|Node.js Runtime| C["sqlite.node.ts"]
    A["Database.layer"] -->|Workerd Runtime| D["sqlite.workerd.ts"]
    B & C & D -->|Provides| E["SqlClient.SqlClient"]
    end
```
*Figure 1: Multi-runtime driver binding architecture linking platform layers to `SqlClient.SqlClient`.*

Sources:
- `packages/core/src/database/database.ts`
- `packages/core/src/database/sqlite.bun.ts`
- `packages/core/src/database/sqlite.node.ts`
- `packages/core/src/database/sqlite.workerd.ts`

---

### 2. Database Service & Pragmas (`Database.Service`)

Database initialization, locking, and connection management are encapsulated by `Database.Service` defined in `[packages/core/src/database/database.ts:26-26]()`. When a database layer is built via `Database.layer` or `Database.layerFromClient`, it applies performance-tuning pragmas and ensures fiber safety via path-keyed semaphores (`[packages/core/src/database/database.ts:35-57]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
    A["Database.layer"] -->|Resolves Path| B["databaseLayer"]
    B -->|Acquires Lock| C["Semaphore.makeUnsafe"]
    C -->|Applies Pragmas| D["PRAGMA journal_mode = WAL"]
    D -->|Executes| E["DatabaseMigration.apply"]
    E -->|Returns| F["Database.Service"]
    end
```
*Figure 2: Database initialization flow mapping `Database.layer` execution to `Database.Service`.*

Key features of `Database.Service`:
- **Pragma Tuning**: Configures Write-Ahead Logging (`WAL`), normal synchronization, a 5-second busy timeout, and cache sizing where supported (`[packages/core/src/database/database.ts:43-49]()`).
- **File Security**: Restricts database files and sidecar files (`-wal`, `-shm`) to owner-only permissions (`0o600`) on POSIX systems (`[packages/core/src/database/database.ts:90-103]()`).
- **Concurrency Control**: Prevents concurrent migration races using path-keyed mutexes via `lockFor` (`[packages/core/src/database/database.ts:63-69]()`).

Sources:
- `packages/core/src/database/database.ts:26-123`

---

### 3. Migrations & Schema Generation

OpenCode manages database schemas through generated TypeScript migration files (`[packages/core/src/database/migration.gen.ts:1-123]`) and a canonical schema initialization script (`[packages/core/src/database/schema.gen.ts:1-182]`).

```mermaid
sequenceDiagram
    participant App as "Application Bootstrap"
    participant DB as "Database.Service"
    participant Migrator as "DatabaseMigration"
    participant Table as "sqlite_master"
    
    App->>DB: "Build Database Layer"
    DB->>Table: "Inspect tables"
    Table-->>DB: "Return existing tables"
    alt Empty Database
        DB->>Migrator: "schema.up(tx)"
        Migrator->>DB: "Create all DDL tables"
        Migrator->>DB: "Seed migration tracking table"
    else Existing Installation
        DB->>Migrator: "applyOnly(db, migrations)"
        Migrator->>DB: "Check __drizzle_migrations or migration table"
        Migrator->>DB: "Run pending incremental migrations"
    end
```
*Figure 3: Database migration sequence diagram.*

- **Bootstrap vs Incremental**: If the database is completely empty, `DatabaseMigration.apply` runs the complete DDL schema snapshot (`[packages/core/src/database/schema.gen.ts:4-182]()`) and marks all migrations as completed (`[packages/core/src/database/migration.ts:34-54]()`). If legacy Drizzle migration tables (`__drizzle_migrations`) are found, they are automatically imported into the new migration tracking ledger (`[packages/core/src/database/migration.ts:62-108]()`).
- **Foreign Key Handling**: Migrations respect runtime capabilities regarding foreign key toggles, temporarily disabling or deferring them when necessary during structural alterations (`[packages/core/src/database/migration.ts:122-139]()`).

Sources:
- `packages/core/src/database/migration.ts:1-155`
- `packages/core/src/database/migration.gen.ts:1-123`
- `packages/core/src/database/schema.gen.ts:1-182`
- `packages/core/test/database-migration.test.ts:100-115`

---

### 4. Legacy Credential & Data Migration

To transition legacy authentication stores into the v2 schema, OpenCode provides dedicated upgrade migrations such as `20260805200742_import_legacy_credentials` (`[packages/core/src/database/migration/20260805200742_import_legacy_credentials.ts:34-42]()`).

- **Transformation Pipeline**: Reads legacy JSON credential files from the global data directory (`auth.json`), decodes oauth/api/well-known schemas, and inserts them into the normalized `credential` table (`[packages/core/src/database/migration/20260805200742_import_legacy_credentials.ts:46-89]()`).
- **KV Watermarking**: Persists migrated endpoints and well-known source origins into the `kv` table (`[packages/core/src/database/migration/20260805200742_import_legacy_credentials.ts:91-103]()`).

Sources:
- `packages/core/src/database/migration/20260805200742_import_legacy_credentials.ts:1-110`

---

### 5. Key-Value (KV) Store & Core Tables

OpenCode maintains a lightweight general-purpose Key-Value store backed by SQLite alongside domain-specific tables (sessions, projects, instructions) defined via Drizzle ORM in `[packages/core/src/session/sql.ts:28-170]()` and `[packages/core/schema.json:1-100]()`.

- **Schema**: The `kv` table consists of a primary text `key`, a text `value` payload, `time_created`, and `time_updated` timestamps (`[packages/core/src/database/schema.gen.ts:88-94]()`).
- **Session Tables**: Includes `session_v2`, `session_message`, `session_inbox` which provide event-sourced durability for conversational turns and tool interactions (`[packages/core/src/session/sql.ts:28-152]()`).
- **Project Tables**: The `project` table stores metadata about projects, including their ID, canonical worktree path, VCS type, name, icon, commands, and timestamps (`[packages/core/src/database/schema.gen.ts:118-134]()`). The `project_directory` table tracks directories associated projects (`[packages/core/src/database/schema.gen.ts:107-116]()`).
- **Blob Storage**: `blob` and `blob_ref` tables manage binary data (e.g., images, files) associated with session messages, allowing for efficient storage and retrieval (`[packages/core/src/database/schema.gen.ts:162-181]()`).

```mermaid
erDiagram
    "kv" {
        text key PK
        text value
        integer time_created
        integer time_updated
    }
    "session_v2" {
        text id PK
        text project_id FK
        text workspace_id
        text parent_id
        text slug
        text directory
        text path
        text title
        text version
        real cost
        integer time_created
        integer time_updated
        integer time_archived
    }
    "session_message" {
        text id PK
        text session_id FK
        text type
        integer seq
        integer time_created
        integer time_updated
        text data
    }
    "session_inbox" {
        text id PK
        text session_id FK
        text type
        text payload
        text delivery
        integer enqueued_seq
        integer time_created
    }
    "project" {
        text id PK
        text worktree
        text vcs
        text name
        text icon_url
        text icon_color
        integer time_created
        integer time_updated
        integer time_initialized
        integer time_active
        integer time_archived
        text sandboxes
        text commands
    }
    "project_directory" {
        text project_id PK,FK
        text directory PK
        text type
        text strategy
        integer time_created
    }
    "blob" {
        text hash PK
        text mime
        integer bytes
        integer width
        integer height
        blob data
        integer time_created
    }
    "blob_ref" {
        text session_id PK,FK
        text message_id PK
        text hash PK,FK
        integer seq
    }

    "session_v2" ||--o{ "session_message" : "has"
    "session_v2" ||--o{ "session_inbox" : "receives"
    "project" ||--o{ "session_v2" : "contains"
    "project" ||--o{ "project_directory" : "has"
    "session_v2" ||--o{ "blob_ref" : "references"
    "blob" ||--o{ "blob_ref" : "is_referenced_by"
```
*Figure 4: Core database schema entities and their relationships.*

Sources:
- `packages/core/schema.json:1-100`
- `packages/core/src/database/schema.gen.ts:72-182`
- `packages/core/src/session/sql.ts:28-170`

---

### 6. Effect-Drizzle-Sqlite Helpers & Testing

Database operations are executed via type-safe Drizzle ORM queries wrapped in Effect services (`EffectDrizzleSqlite`).
- **Transactions**: `db.transaction()` wraps transactional operations, automatically rolling back on Effect failure or defect (`[packages/core/src/database/migration.ts:114-121]()`).
- **Testing Helpers**: Test suites utilize in-memory SQLite instances (`:memory:`) via `@effect/sql-sqlite-bun` to execute isolated migration, concurrency, and store tests concurrently (`[packages/core/test/database-migration.test.ts:27-37]()`).

Sources:
- `packages/core/test/database-migration.test.ts:1-155`
- `packages/core/src/database/migration.ts:114-121`

---

# Page: CodeMode Interpreter

# CodeMode Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codemode/AGENTS.md](packages/codemode/AGENTS.md)
- [packages/codemode/README.md](packages/codemode/README.md)
- [packages/codemode/interpreter-support.md](packages/codemode/interpreter-support.md)
- [packages/codemode/src/codemode.ts](packages/codemode/src/codemode.ts)
- [packages/codemode/src/data.ts](packages/codemode/src/data.ts)
- [packages/codemode/src/index.ts](packages/codemode/src/index.ts)
- [packages/codemode/src/snapshot/codec.ts](packages/codemode/src/snapshot/codec.ts)
- [packages/codemode/src/stdlib/array.ts](packages/codemode/src/stdlib/array.ts)
- [packages/codemode/src/stdlib/bytes.ts](packages/codemode/src/stdlib/bytes.ts)
- [packages/codemode/src/stdlib/collections.ts](packages/codemode/src/stdlib/collections.ts)
- [packages/codemode/src/stdlib/console.ts](packages/codemode/src/stdlib/console.ts)
- [packages/codemode/src/stdlib/date.ts](packages/codemode/src/stdlib/date.ts)
- [packages/codemode/src/stdlib/json.ts](packages/codemode/src/stdlib/json.ts)
- [packages/codemode/src/stdlib/math.ts](packages/codemode/src/stdlib/math.ts)
- [packages/codemode/src/stdlib/number.ts](packages/codemode/src/stdlib/number.ts)
- [packages/codemode/src/stdlib/object.ts](packages/codemode/src/stdlib/object.ts)
- [packages/codemode/src/stdlib/regexp.ts](packages/codemode/src/stdlib/regexp.ts)
- [packages/codemode/src/stdlib/string.ts](packages/codemode/src/stdlib/string.ts)
- [packages/codemode/src/stdlib/url.ts](packages/codemode/src/stdlib/url.ts)
- [packages/codemode/src/stdlib/value.ts](packages/codemode/src/stdlib/value.ts)
- [packages/codemode/src/stdlib/web.ts](packages/codemode/src/stdlib/web.ts)
- [packages/codemode/src/tool-error.ts](packages/codemode/src/tool-error.ts)
- [packages/codemode/src/tool-runtime.ts](packages/codemode/src/tool-runtime.ts)
- [packages/codemode/src/tool-schema.ts](packages/codemode/src/tool-schema.ts)
- [packages/codemode/src/tool.ts](packages/codemode/src/tool.ts)
- [packages/codemode/test/codemode.test.ts](packages/codemode/test/codemode.test.ts)
- [packages/codemode/test/enumeration.test.ts](packages/codemode/test/enumeration.test.ts)
- [packages/codemode/test/parity.test.ts](packages/codemode/test/parity.test.ts)
- [packages/codemode/test/promise.test.ts](packages/codemode/test/promise.test.ts)
- [packages/codemode/test/signature.test.ts](packages/codemode/test/signature.test.ts)
- [packages/codemode/test/snapshot.test.ts](packages/codemode/test/snapshot.test.ts)
- [packages/codemode/test/stdlib.test.ts](packages/codemode/test/stdlib.test.ts)
- [packages/codemode/test/test262/README.md](packages/codemode/test/test262/README.md)
- [packages/codemode/test/test262/manifest.json](packages/codemode/test/test262/manifest.json)
- [packages/codemode/test/test262/skipped.txt](packages/codemode/test/test262/skipped.txt)
- [packages/core/src/codemode/catalog.ts](packages/core/src/codemode/catalog.ts)
- [packages/core/src/codemode/instructions.ts](packages/core/src/codemode/instructions.ts)
- [packages/core/src/session/context.ts](packages/core/src/session/context.ts)
- [packages/core/test/codemode.test.ts](packages/core/test/codemode.test.ts)
- [packages/core/test/codemode/catalog.test.ts](packages/core/test/codemode/catalog.test.ts)
- [packages/core/test/codemode/instructions.test.ts](packages/core/test/codemode/instructions.test.ts)

</details>



## Purpose and Scope

The `packages/codemode` package and its core integrations provide a pure, sandboxed JavaScript-like interpreter designed specifically for AI coding agents. Rather than running arbitrary Node.js or browser code with direct access to system resources, CodeMode restricts execution to a subset of ECMAScript syntax and an explicit standard library. Programs interact with the outside world exclusively through host-provided tools and extensions, bounded by hard resource limits including wall-clock timeouts, tool call counts, and output byte sizes.

Sources: `packages/codemode/README.md:1-12`, `packages/codemode/src/codemode.ts:1-167`

---

## Interpreter & Execution Model

CodeMode uses **Acorn** to parse JavaScript code according to the latest syntax accepted by Acorn, which is subsequently restricted by the interpreter allowlist [packages/codemode/interpreter-support.md:17-18](). TypeScript-only syntax is explicitly rejected rather than stripped prior to execution [packages/codemode/interpreter-support.md:17-18]().

### Execution Rules & Host Boundaries
- **Top-level Flow**: Supports top-level `await` and `return` through the program's implicit async-function scope [packages/codemode/interpreter-support.md:19](). Explicit `return`, final top-level expressions as REPL-style results, and `null` when no value is produced are fully supported [packages/codemode/interpreter-support.md:20]().
- **Data Serialization**: The host boundary operates via `JSON.stringify` rules plus a designated translation table [packages/codemode/interpreter-support.md:21-30](). Program results and tool arguments cross the boundary as serialized data: `toJSON` methods are honored, functions and `undefined` properties are omitted, `undefined` array elements and non-finite numbers become `null`, and cyclic references throw a `TypeError` [packages/codemode/interpreter-support.md:21-24]().
- **Resource Limits**: Configured via `ExecutionLimits`, enforcing timeouts (`timeoutMs`), maximum tool calls (`maxToolCalls`), and output size caps (`maxOutputBytes`) [packages/codemode/src/codemode.ts:25-38]().

| Execution Limit Option | Description | Default |
| :--- | :--- | :--- |
| `timeoutMs` | Wall-clock milliseconds before interruption | None (unlimited) [packages/codemode/src/codemode.ts:28-31]() |
| `maxToolCalls` | Maximum number of tool calls admitted by the runtime | None (unlimited) [packages/codemode/src/codemode.ts:33-33]() |
| `maxOutputBytes` | Maximum UTF-8 bytes retained from result and logs | None (unlimited) [packages/codemode/src/codemode.ts:35-38]() |

Sources: `packages/codemode/interpreter-support.md:16-53`, `packages/codemode/src/codemode.ts:22-45`

---

## Standard Library & Test262 Parity

CodeMode provides a robust standard library emulating ordinary JavaScript behaviors while retaining strict sandboxing.

- **Supported Built-ins**: `Date`, `RegExp`, `Map`, `Set`, `URL`, `URLSearchParams`, `Math`, `Number`, `JSON`, and `Console` [packages/codemode/README.md:16-17](), [packages/codemode/test/stdlib.test.ts:38-80]().
- **Test262 Parity**: Upstream ECMAScript conformance tests (`test/test262`) run verbatim against the interpreter [packages/codemode/interpreter-support.md:11-13](). Known compatibility gaps are tracked in `test/test262/skipped.txt` and checked against the support matrix [packages/codemode/interpreter-support.md:11-13](), [packages/codemode/test/test262/skipped.txt:1-59]().

Sources: `packages/codemode/interpreter-support.md:1-14`, `packages/codemode/test/stdlib.test.ts:38-80`, `packages/codemode/test/test262/skipped.txt:1-59`

---

## Tool Runtime & Schema Generation

Tools are declared using `Tool.make` and organized into hierarchical namespaces via `Namespace.make` or nested JavaScript objects [packages/codemode/README.md:55-78]().

### Tool Invocation and Hooks
Every tool call passes through an Effect-based wrapper (`ToolRuntime.hooked`) that supports execution hooks (`tool.before`, `tool.after`, `extension.before`, `extension.after`) for auditing, permission gating, and metrics tracking [packages/codemode/src/tool-runtime.ts:59-84]().

Title: "Tool Invocation Flow from Natural Language Space to Code Entity Space"
```mermaid
graph TD
  NaturalLanguageAgent[""NaturalLanguageAgent: LLM Prompt & Code Payload""] -->|"invokes tools.orders.lookup"| CodeModeInterpreter[""Interpreter: packages/codemode/src/codemode.ts""]
  CodeModeInterpreter -->|"resolves tool expression"| ToolRuntimeHooked[""ToolRuntime: packages/codemode/src/tool-runtime.ts:hooked""]
  ToolRuntimeHooked -->|"triggers tool.before"| BeforeHook[""Hooks: tool.before""]
  BeforeHook -->|"executes Tool"| ToolExecute[""Tool: packages/codemode/src/tool.ts""]
  ToolExecute -->|"returns result"| AfterHook[""Hooks: tool.after""]
```
Sources: `packages/codemode/src/tool-runtime.ts:35-84`, `packages/codemode/README.md:55-128`

### Schema and Signature Generation
`packages/codemode` converts Effect Schemas and raw JSON Schemas into compact TypeScript-like signatures with embedded JSDoc annotations for LLM consumption [packages/codemode/test/signature.test.ts:44-96]().

- `inputTypeScript(...)` renders parameter structures [packages/codemode/src/tool-schema.ts:6-13]()
- `outputTypeScript(...)` renders return types [packages/codemode/src/tool-schema.ts:6-13]()
- `jsonSchemaToTypeScript(...)` translates JSON Schema metadata (descriptions, defaults, constraints) into JSDoc comments [packages/codemode/test/signature.test.ts:72-96]()

Sources: `packages/codemode/src/tool-schema.ts:1-13`, `packages/codemode/test/signature.test.ts:44-96`

---

## Core Integration: Catalog, Instructions & Codemode Tool

The core package wraps CodeMode to inject tool definitions into agent prompts and coordinate tool discovery.

Title: "Core Catalog Summarization Flow from Natural Language Space to Code Entity Space"
```mermaid
graph TD
  NaturalLanguageAgent[""NaturalLanguageAgent: System Prompt Model Context""] -->|"queries tool catalog"| CodeModeCatalog[""Catalog: packages/core/src/codemode/catalog.ts""]
  CodeModeCatalog -->|"summarizes and prunes"| InstructionsRender[""Instructions: packages/core/src/codemode/instructions.ts""]
  InstructionsRender -->|"injects search instructions"| SessionRuntime[""Session: packages/core/src/session/context.ts""]
  SessionRuntime -->|"executes code with search builtin"| SearchBuiltin[""ToolRuntime: packages/codemode/src/tool-runtime.ts:search""]
```
Sources: `packages/codemode/src/tool-runtime.ts:92-110`, `packages/core/test/codemode/catalog.test.ts:32-147`

### Catalog Summarization and Budgeting
When an agent has access to numerous tools, the catalog can exceed token budgets. `CodeModeCatalog.summarize` calculates costs and prunes non-essential tool definitions while preserving pinned tools and namespace summaries [packages/core/test/codemode/catalog.test.ts:32-86]().

- **Inline Budgeting**: Allocates token budgets round-robin across namespaces so every namespace remains discoverable [packages/core/test/codemode/catalog.test.ts:142-147]().
- **Synchronous Search**: When the catalog is partial, instructions advise the agent to use the synchronous `search(...)` built-in function to query tool paths and signatures dynamically inside `execute` [packages/codemode/src/tool-runtime.ts:92-110]().

Sources: `packages/codemode/src/tool-runtime.ts:92-110`, `packages/core/test/codemode/catalog.test.ts:32-147`

---

# Page: AI Provider Layer

# AI Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/README.md](packages/ai/README.md)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/ai/src/effect.ts](packages/ai/src/effect.ts)
- [packages/ai/src/experimental.ts](packages/ai/src/experimental.ts)
- [packages/ai/src/image-client.ts](packages/ai/src/image-client.ts)
- [packages/ai/src/image.ts](packages/ai/src/image.ts)
- [packages/ai/src/index.ts](packages/ai/src/index.ts)
- [packages/ai/src/media-client.ts](packages/ai/src/media-client.ts)
- [packages/ai/src/media-model.ts](packages/ai/src/media-model.ts)
- [packages/ai/src/media.ts](packages/ai/src/media.ts)
- [packages/ai/src/protocols/google-images.ts](packages/ai/src/protocols/google-images.ts)
- [packages/ai/src/protocols/openai-images.ts](packages/ai/src/protocols/openai-images.ts)
- [packages/ai/src/protocols/xai-images.ts](packages/ai/src/protocols/xai-images.ts)
- [packages/ai/src/protocols/xai-video.ts](packages/ai/src/protocols/xai-video.ts)
- [packages/ai/src/protocols/zai-images.ts](packages/ai/src/protocols/zai-images.ts)
- [packages/ai/src/providers/google.ts](packages/ai/src/providers/google.ts)
- [packages/ai/src/providers/index.ts](packages/ai/src/providers/index.ts)
- [packages/ai/src/providers/xai.ts](packages/ai/src/providers/xai.ts)
- [packages/ai/src/providers/xai/videos.ts](packages/ai/src/providers/xai/videos.ts)
- [packages/ai/src/public.ts](packages/ai/src/public.ts)
- [packages/ai/src/route/media-protocol.ts](packages/ai/src/route/media-protocol.ts)
- [packages/ai/src/route/media.ts](packages/ai/src/route/media.ts)
- [packages/ai/src/speech-client.ts](packages/ai/src/speech-client.ts)
- [packages/ai/src/transcription-client.ts](packages/ai/src/transcription-client.ts)
- [packages/ai/src/utils/media-type.ts](packages/ai/src/utils/media-type.ts)
- [packages/ai/src/video-client.ts](packages/ai/src/video-client.ts)
- [packages/ai/src/video.ts](packages/ai/src/video.ts)
- [packages/ai/test/exports.test.ts](packages/ai/test/exports.test.ts)
- [packages/ai/test/image-job.test.ts](packages/ai/test/image-job.test.ts)
- [packages/ai/test/image.test.ts](packages/ai/test/image.test.ts)
- [packages/ai/test/image.types.ts](packages/ai/test/image.types.ts)
- [packages/ai/test/media.test.ts](packages/ai/test/media.test.ts)
- [packages/ai/test/promise-parity.types.ts](packages/ai/test/promise-parity.types.ts)
- [packages/ai/test/promise.test.ts](packages/ai/test/promise.test.ts)
- [packages/ai/test/provider-package.test.ts](packages/ai/test/provider-package.test.ts)
- [packages/ai/test/provider/google-images.recorded.test.ts](packages/ai/test/provider/google-images.recorded.test.ts)
- [packages/ai/test/provider/media-entrypoints.test.ts](packages/ai/test/provider/media-entrypoints.test.ts)
- [packages/ai/test/provider/meta-capabilities.test.ts](packages/ai/test/provider/meta-capabilities.test.ts)
- [packages/ai/test/provider/meta-images.recorded.test.ts](packages/ai/test/provider/meta-images.recorded.test.ts)
- [packages/ai/test/provider/openai-images.recorded.test.ts](packages/ai/test/provider/openai-images.recorded.test.ts)
- [packages/ai/test/provider/xai-images.recorded.test.ts](packages/ai/test/provider/xai-images.recorded.test.ts)
- [packages/ai/test/provider/xai-images.test.ts](packages/ai/test/provider/xai-images.test.ts)
- [packages/ai/test/provider/xai-video.recorded.test.ts](packages/ai/test/provider/xai-video.recorded.test.ts)
- [packages/ai/test/provider/zai-images.recorded.test.ts](packages/ai/test/provider/zai-images.recorded.test.ts)
- [packages/ai/test/provider/zai-images.test.ts](packages/ai/test/provider/zai-images.test.ts)
- [packages/ai/test/video.test.ts](packages/ai/test/video.test.ts)
- [packages/ai/test/video.types.ts](packages/ai/test/video.types.ts)
- [packages/core/src/aisdk-native.ts](packages/core/src/aisdk-native.ts)
- [packages/core/src/model-resolver.ts](packages/core/src/model-resolver.ts)
- [packages/core/src/provider.ts](packages/core/src/provider.ts)
- [packages/core/src/variant.ts](packages/core/src/variant.ts)
- [packages/core/test/aisdk-native.test.ts](packages/core/test/aisdk-native.test.ts)
- [packages/core/test/model-resolver.test.ts](packages/core/test/model-resolver.test.ts)
- [packages/core/test/provider.test.ts](packages/core/test/provider.test.ts)
- [packages/core/test/variant.test.ts](packages/core/test/variant.test.ts)

</details>



The AI Provider Layer provides a schema-first, Effect-based model and provider abstraction for OpenCode. It normalizes protocol differences across dozens of upstream LLM services while supporting native features such as tool streaming, reasoning effort, prompt caching, and multimodal assets [packages/ai/README.md:1-53]().

For a comprehensive breakdown, see the child pages:
- [packages/ai Library](#3.1)
- [Provider Plugins & Authentication](#3.2)
- [Model Catalog & Resolution](#3.3)

---

## Architecture & Big Picture

The provider layer bridges user intent and configuration (`opencode.json`, model metadata, and authentication credentials) to executable wire protocols and LLM endpoints.

### Natural Language to Code Entity Mapping: Model Resolution & Provider Routing

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Config[/"User Configuration & Model Selection"/]
        CatalogData[/"models.dev Catalog Snapshot"/]
        AuthCredentials[/"API Keys & OAuth Tokens"/]
    end

    subgraph "CodeEntitySpace"
        ModelResolverService["ModelResolver.Service\n(packages/core/src/model-resolver.ts)"]
        ProviderModule["Provider\n(packages/core/src/provider.ts)"]
        AISDKNativeModule["AISDKNative\n(packages/core/src/aisdk-native.ts)"]
        VariantModule["Variant\n(packages/core/src/variant.ts)"]
        RouteClient["Route\n(packages/ai/src/route/client.ts)"]
    end

    Config -.-> ModelResolverService
    CatalogData -.-> ProviderModule
    AuthCredentials -.-> ModelResolverService

    ModelResolverService --> VariantModule
    ModelResolverService --> AISDKNativeModule
    AISDKNativeModule --> ProviderModule
    ProviderModule --> RouteClient
```

Sources: [packages/ai/test/exports.test.ts:50](), [packages/ai/README.md:1-24](), [packages/core/src/model-resolver.ts:148-159]()

---

## 3.1. packages/ai Library

The `packages/ai` library is a standalone Effect and promise-based LLM client [packages/ai/README.md:6-47](). It supplies schema-first APIs for text, images, video, speech, and transcription [packages/ai/README.md:1-4](). It manages route execution, HTTP/WebSocket transports, error normalization, and testing utilities [packages/ai/README.md:6-23](). The `ai.make()` function provides a Promise-based interface [packages/ai/src/index.ts:95-96](), while `@opencode/ai/effect` offers an Effect-based API [packages/ai/src/effect.ts:8-25](). It also includes utilities for tool execution loops (`ai.loop`) [packages/ai/src/index.ts:138-148]() and structured output generation [packages/ai/src/index.ts:114-124]().

For details, see [packages/ai Library](#3.1).

### Wire Protocols & Provider Packages

Requests are lowered into provider-native payloads via runnable `Route` definitions [packages/ai/test/exports.test.ts:130-134](). The `packages/ai/src/providers` directory contains various provider implementations [packages/ai/test/exports.test.ts:20-43](). These include Amazon Bedrock, Anthropic, Google Vertex, OpenAI, Mistral, Cohere, xAI, OpenRouter, Cloudflare AI Gateway, and others [packages/ai/test/exports.test.ts:20-43](). The library also defines specific wire protocols like `OpenAIChat`, `OpenAIResponses`, `AnthropicMessages`, and `Gemini` [packages/ai/test/exports.test.ts:44-52]().

For details, see [packages/ai Library](#3.1).

---

## 3.2. Provider Plugins & Authentication

Core provider integrations in `core/src/plugin/provider/*` implement connection lifecycles, OAuth/PKCE authorization flows, and API key management for services such as OpenAI/ChatGPT Codex, GitHub Copilot, Azure OpenAI, Google Vertex, xAI, OpenCode Zen, LLM Gateways, and local Ollama instances [packages/core/src/provider.ts:30-107]().

For details, see [Provider Plugins & Authentication](#3.2).

---

## 3.3. Model Catalog & Resolution

Model discovery relies on `models.dev` snapshots and the core `Catalog` service [packages/core/src/model-resolver.ts:148-157](). The `ModelResolver` service resolves model variants, provider policies, and runtime parameters before delegating execution to `packages/ai` routes [packages/core/src/model-resolver.ts:119-157]().

For details, see [Model Catalog & Resolution](#3.3).

---

### Natural Language to Code Entity Mapping: Request Execution & Transport

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PromptInput[/"User Prompt & Chat History"/]
        ModelChoice[/"Selected Model & Effort Variant"/]
    end

    subgraph "CodeEntitySpace"
        LLMModule["LLM.generate / LLM.stream\n(packages/ai/src/llm.ts)"]
        ImageModule["Image.generate\n(packages/ai/src/image.ts)"]
        SpeechModule["Speech.generate / Speech.stream\n(packages/ai/src/speech.ts)"]
        TranscriptionModule["Transcription.transcribe\n(packages/ai/src/transcription.ts)"]
        DecisionModule["Decision.generate\n(packages/ai/src/decision.ts)"]

        AIClientService["AIClient.Service\n(packages/ai/src/ai-client.ts)"]
        RequestExecutorService["RequestExecutor.Service\n(packages/ai/src/route/executor.ts)"]
        ProtocolModule["Protocol.make\n(packages/ai/src/route/protocol.ts)"]
        RouteModule["Route.make\n(packages/ai/src/route/route.ts)"]
        WebSocketTransportModule["WebSocketTransport.makeDirect\n(packages/ai/src/route/websocket.ts)"]
    end

    PromptInput --> LLMModule
    ModelChoice --> LLMModule
    ModelChoice --> ImageModule
    ModelChoice --> SpeechModule
    ModelChoice --> TranscriptionModule
    ModelChoice --> DecisionModule

    LLMModule --> AIClientService
    ImageModule --> AIClientService
    SpeechModule --> AIClientService
    TranscriptionModule --> AIClientService
    DecisionModule --> AIClientService

    AIClientService --> RequestExecutorService
    RequestExecutorService --> ProtocolModule
    ProtocolModule --> RouteModule
    RouteModule --> WebSocketTransportModule
```

Sources: [packages/ai/src/index.ts:1-268](), [packages/ai/test/exports.test.ts:77-97](), [packages/ai/test/exports.test.ts:121-125]()

---

# Page: packages/ai Library

# packages/ai Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/README.md](packages/ai/README.md)
- [packages/ai/example/tutorial.ts](packages/ai/example/tutorial.ts)
- [packages/ai/src/decision.ts](packages/ai/src/decision.ts)
- [packages/ai/src/effect.ts](packages/ai/src/effect.ts)
- [packages/ai/src/experimental.ts](packages/ai/src/experimental.ts)
- [packages/ai/src/image-client.ts](packages/ai/src/image-client.ts)
- [packages/ai/src/image.ts](packages/ai/src/image.ts)
- [packages/ai/src/index.ts](packages/ai/src/index.ts)
- [packages/ai/src/llm.ts](packages/ai/src/llm.ts)
- [packages/ai/src/media-client.ts](packages/ai/src/media-client.ts)
- [packages/ai/src/media-model.ts](packages/ai/src/media-model.ts)
- [packages/ai/src/media.ts](packages/ai/src/media.ts)
- [packages/ai/src/protocols/google-decisions.ts](packages/ai/src/protocols/google-decisions.ts)
- [packages/ai/src/protocols/google-images.ts](packages/ai/src/protocols/google-images.ts)
- [packages/ai/src/protocols/openai-decisions.ts](packages/ai/src/protocols/openai-decisions.ts)
- [packages/ai/src/protocols/openai-images.ts](packages/ai/src/protocols/openai-images.ts)
- [packages/ai/src/protocols/system-one.ts](packages/ai/src/protocols/system-one.ts)
- [packages/ai/src/protocols/xai-images.ts](packages/ai/src/protocols/xai-images.ts)
- [packages/ai/src/protocols/xai-video.ts](packages/ai/src/protocols/xai-video.ts)
- [packages/ai/src/protocols/zai-images.ts](packages/ai/src/protocols/zai-images.ts)
- [packages/ai/src/provider-error.ts](packages/ai/src/provider-error.ts)
- [packages/ai/src/providers/google/decisions.ts](packages/ai/src/providers/google/decisions.ts)
- [packages/ai/src/public.ts](packages/ai/src/public.ts)
- [packages/ai/src/route/client.ts](packages/ai/src/route/client.ts)
- [packages/ai/src/route/executor-service.ts](packages/ai/src/route/executor-service.ts)
- [packages/ai/src/route/executor.ts](packages/ai/src/route/executor.ts)
- [packages/ai/src/route/index.ts](packages/ai/src/route/index.ts)
- [packages/ai/src/route/media-protocol.ts](packages/ai/src/route/media-protocol.ts)
- [packages/ai/src/route/media.ts](packages/ai/src/route/media.ts)
- [packages/ai/src/route/transport/http.ts](packages/ai/src/route/transport/http.ts)
- [packages/ai/src/route/transport/index.ts](packages/ai/src/route/transport/index.ts)
- [packages/ai/src/route/transport/websocket-channel.ts](packages/ai/src/route/transport/websocket-channel.ts)
- [packages/ai/src/schema/errors.ts](packages/ai/src/schema/errors.ts)
- [packages/ai/src/speech-client.ts](packages/ai/src/speech-client.ts)
- [packages/ai/src/testing.ts](packages/ai/src/testing.ts)
- [packages/ai/src/tool-history.ts](packages/ai/src/tool-history.ts)
- [packages/ai/src/tool-runtime.ts](packages/ai/src/tool-runtime.ts)
- [packages/ai/src/tool.ts](packages/ai/src/tool.ts)
- [packages/ai/src/transcription-client.ts](packages/ai/src/transcription-client.ts)
- [packages/ai/src/utils/media-type.ts](packages/ai/src/utils/media-type.ts)
- [packages/ai/src/utils/sanitize.ts](packages/ai/src/utils/sanitize.ts)
- [packages/ai/src/video-client.ts](packages/ai/src/video-client.ts)
- [packages/ai/src/video.ts](packages/ai/src/video.ts)
- [packages/ai/test/compile.test.ts](packages/ai/test/compile.test.ts)
- [packages/ai/test/decision.test.ts](packages/ai/test/decision.test.ts)
- [packages/ai/test/error-partial.test.ts](packages/ai/test/error-partial.test.ts)
- [packages/ai/test/executor.test.ts](packages/ai/test/executor.test.ts)
- [packages/ai/test/exports.test.ts](packages/ai/test/exports.test.ts)
- [packages/ai/test/fixtures/recordings/google-decision/decides-choice-score-and-predicate-questions.json](packages/ai/test/fixtures/recordings/google-decision/decides-choice-score-and-predicate-questions.json)
- [packages/ai/test/generate-object.test.ts](packages/ai/test/generate-object.test.ts)
- [packages/ai/test/image-job.test.ts](packages/ai/test/image-job.test.ts)
- [packages/ai/test/image.test.ts](packages/ai/test/image.test.ts)
- [packages/ai/test/image.types.ts](packages/ai/test/image.types.ts)
- [packages/ai/test/llm-option-types.types.ts](packages/ai/test/llm-option-types.types.ts)
- [packages/ai/test/loop-steps.test.ts](packages/ai/test/loop-steps.test.ts)
- [packages/ai/test/loop-tools.types.ts](packages/ai/test/loop-tools.types.ts)
- [packages/ai/test/loop.test.ts](packages/ai/test/loop.test.ts)
- [packages/ai/test/media.test.ts](packages/ai/test/media.test.ts)
- [packages/ai/test/promise-parity.types.ts](packages/ai/test/promise-parity.types.ts)
- [packages/ai/test/promise.test.ts](packages/ai/test/promise.test.ts)
- [packages/ai/test/provider-error.test.ts](packages/ai/test/provider-error.test.ts)
- [packages/ai/test/provider/decision.recorded.test.ts](packages/ai/test/provider/decision.recorded.test.ts)
- [packages/ai/test/provider/freeform-tools.test.ts](packages/ai/test/provider/freeform-tools.test.ts)
- [packages/ai/test/provider/google-images.recorded.test.ts](packages/ai/test/provider/google-images.recorded.test.ts)
- [packages/ai/test/provider/meta-capabilities.test.ts](packages/ai/test/provider/meta-capabilities.test.ts)
- [packages/ai/test/provider/meta-images.recorded.test.ts](packages/ai/test/provider/meta-images.recorded.test.ts)
- [packages/ai/test/provider/openai-images.recorded.test.ts](packages/ai/test/provider/openai-images.recorded.test.ts)
- [packages/ai/test/provider/pdf.recorded.test.ts](packages/ai/test/provider/pdf.recorded.test.ts)
- [packages/ai/test/provider/responses-routes.recorded.test.ts](packages/ai/test/provider/responses-routes.recorded.test.ts)
- [packages/ai/test/provider/xai-images.recorded.test.ts](packages/ai/test/provider/xai-images.recorded.test.ts)
- [packages/ai/test/provider/xai-images.test.ts](packages/ai/test/provider/xai-images.test.ts)
- [packages/ai/test/provider/xai-video.recorded.test.ts](packages/ai/test/provider/xai-video.recorded.test.ts)
- [packages/ai/test/provider/zai-images.recorded.test.ts](packages/ai/test/provider/zai-images.recorded.test.ts)
- [packages/ai/test/provider/zai-images.test.ts](packages/ai/test/provider/zai-images.test.ts)
- [packages/ai/test/recorded-scenarios.ts](packages/ai/test/recorded-scenarios.ts)
- [packages/ai/test/sanitize.test.ts](packages/ai/test/sanitize.test.ts)
- [packages/ai/test/schema.test.ts](packages/ai/test/schema.test.ts)
- [packages/ai/test/testing.test.ts](packages/ai/test/testing.test.ts)
- [packages/ai/test/tool-history.test.ts](packages/ai/test/tool-history.test.ts)
- [packages/ai/test/tool-runtime.test.ts](packages/ai/test/tool-runtime.test.ts)
- [packages/ai/test/tool.types.ts](packages/ai/test/tool.types.ts)
- [packages/ai/test/video.test.ts](packages/ai/test/video.test.ts)
- [packages/ai/test/video.types.ts](packages/ai/test/video.types.ts)
- [packages/ai/tsconfig.types.json](packages/ai/tsconfig.types.json)
- [packages/core/src/aisdk.ts](packages/core/src/aisdk.ts)
- [packages/core/src/effect/app-node-platform.ts](packages/core/src/effect/app-node-platform.ts)
- [packages/core/src/generate.ts](packages/core/src/generate.ts)
- [packages/core/src/plugin/provider/chatgpt.ts](packages/core/src/plugin/provider/chatgpt.ts)
- [packages/core/src/plugin/provider/claude-agent/integration.ts](packages/core/src/plugin/provider/claude-agent/integration.ts)
- [packages/core/src/plugin/provider/credential-settings.ts](packages/core/src/plugin/provider/credential-settings.ts)
- [packages/core/src/plugin/provider/dynamic.ts](packages/core/src/plugin/provider/dynamic.ts)
- [packages/core/src/plugin/provider/gitlab.ts](packages/core/src/plugin/provider/gitlab.ts)
- [packages/core/src/plugin/provider/openai-context-caps.ts](packages/core/src/plugin/provider/openai-context-caps.ts)
- [packages/core/src/plugin/provider/sap-ai-core.ts](packages/core/src/plugin/provider/sap-ai-core.ts)
- [packages/core/src/plugin/provider/sdk-factory.ts](packages/core/src/plugin/provider/sdk-factory.ts)
- [packages/core/src/plugin/provider/snowflake-cortex.ts](packages/core/src/plugin/provider/snowflake-cortex.ts)
- [packages/core/src/session/runner/retry.ts](packages/core/src/session/runner/retry.ts)
- [packages/core/src/session/to-session-error.ts](packages/core/src/session/to-session-error.ts)
- [packages/core/test/aisdk.test.ts](packages/core/test/aisdk.test.ts)
- [packages/core/test/generate.test.ts](packages/core/test/generate.test.ts)
- [packages/core/test/plugin/provider-chatgpt.test.ts](packages/core/test/plugin/provider-chatgpt.test.ts)
- [packages/core/test/plugin/provider-snowflake-cortex.test.ts](packages/core/test/plugin/provider-snowflake-cortex.test.ts)
- [packages/core/test/session-error.test.ts](packages/core/test/session-error.test.ts)
- [packages/schema/src/generate.ts](packages/schema/src/generate.ts)

</details>



The `packages/ai` library is a pure Effect-based, schema-first client library designed to provide a consistent, unified interface for interacting with multiple Large Language Model (LLM) providers [packages/ai/README.md:1-20](). It encapsulates provider protocol implementations, specialized route executors, robust transport layers (HTTP and WebSocket), canonical schemas for messages, options, events, and errors, as well as media handling, provider-error normalization, and testing utilities [packages/ai/src/provider-error.ts:1-116](), [packages/ai/src/route/client.ts:1-150]().

---

## Architecture & Core Components

The library leverages the `effect` ecosystem for composable, effectful computations, typed error channels, and concurrency. Key architectural boundaries include:

- **Canonical Request & Response Models (`LLMRequest`, `LLMResponse`)**: Schema-first normalized representations of model calls encompassing system instructions, messages, tool definitions, generation options, and provider overrides [packages/ai/README.md:1-20]().
- **Route Executor & Transports**: The `RequestExecutor` and transport implementations (`HttpTransport`, `WebSocketTransport`) handle HTTP/WebSocket execution, streaming framing (such as Server-Sent Events), request timeouts, and middleware injection [packages/ai/src/route/client.ts:1-180]().
- **Media, Image & Speech Clients**: Unified handling of binary assets (`Media.Asset`), image generation, video, speech, and transcription pipelines through modality-specific namespaces [packages/ai/README.md:1-20]().
- **Promise & AsyncIterable Compatibility**: Provided via `packages/ai/src/index.ts` (`ai` interface, `AI.make`), exposing a single Promise-based surface for consumers that do not run inside an Effect runtime [packages/ai/src/index.ts:47-113]().

### Request Execution Flow

```mermaid
graph TD
    subgraph "RequestSpace"
        R["LLM.request()"] --> C["LLMClient.generate() / stream()"]
    end

    subgraph "RouteAndTransport"
        C -->|resolves route| Route["RouteDefinition"]
        Route -->|builds body| Body["RouteBody.from()"]
        Body -->|prepares request| Trans["HttpTransport / WebSocketTransport"]
        Trans -->|executes via| Exec["RequestExecutor.Service"]
    end

    subgraph "ProviderAPI"
        Exec -->|sends HTTP/WS| API["External LLM Provider API"]
    end
```

Sources: [packages/ai/src/index.ts:47-113](), [packages/ai/src/route/client.ts:1-180]()

---

## Schemas & Canonical Data Models

All core data structures in `packages/ai` are defined using Effect Schema codecs. These schemas serve as the single source of truth for runtime validation, serialization, and type derivation [packages/ai/README.md:1-20]().

- **Messages & Content Parts**: Standardized roles (`system`, `user`, `assistant`, `tool`) and content parts (`TextPart`, `MediaPart`, `ToolCallPart`, `ToolResultPart`, `ReasoningPart`) [packages/ai/src/schema/index.ts:1-5]().
- **Generation & HTTP Options**: Fine-grained configuration parameters including temperature, token limits, reasoning effort, cache hints, and custom HTTP timeout definitions [packages/ai/src/schema/index.ts:1-5]().
- **Unified Events & Usage**: Streamed event types (`LLMEvent`) and normalized token usage tracking, capturing input tokens, cached tokens, reasoning tokens, and visible output tokens [packages/ai/src/schema/index.ts:1-5]().

Sources: [packages/ai/src/schema/index.ts:1-5](), [packages/ai/README.md:1-20]()

---

## Provider-Error Normalization & Resilience

The library normalizes heterogeneous provider-side errors into a typed union of `AIError` reasons (`RateLimit`, `Authentication`, `QuotaExceeded`, `ContentPolicy`, `Transport`, `ProviderInternal`, `InvalidRequest`, etc.) [packages/ai/src/provider-error.ts:1-116]().

- **Context Overflow Detection**: Regex patterns scan raw error messages and HTTP status codes (e.g. 400, 413) to classify context window exhaustion (`isContextOverflow`) so core runtime loops can trigger compaction or prompt shrinking [packages/ai/src/provider-error.ts:16-76]().
- **Retryability Evaluation**: `isRetryable()` determines whether transient network issues, rate limits, or server-side overloads are safe to repeat automatically [packages/ai/src/provider-error.ts:81-116]().

```mermaid
graph LR
    subgraph "ErrorSpace"
        Raw["Raw Provider Error / HTTP Status"] --> Classify["classifyProviderFailure()"]
        Classify --> CheckOverflow["isContextOverflow()"]
        Classify --> CheckRetry["isRetryable()"]
    end

    subgraph "AIErrorReasons"
        CheckOverflow -->|match| Overflow["InvalidRequest: context-overflow"]
        CheckRetry -->|true| Retryable["RateLimit / ProviderInternal / Transport"]
        CheckRetry -->|false| Terminal["Authentication / QuotaExceeded / ContentPolicy"]
    end
```

Sources: [packages/ai/src/provider-error.ts:1-116](), [packages/ai/test/provider-error.test.ts:1-24]()

---

## Natural Language Space to Code EntitySpace

The following diagrams associate architectural concepts and domain features with their underlying code identifiers across `packages/ai`:

### Request Routing & Execution Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["Request Routing & Compilation"]
        B["Promise Surface Wrapper"]
    end

    subgraph "CodeEntitySpace"
        AE["compileRequest (packages/ai/src/testing.ts)"]
        BE["ai.make (packages/ai/src/index.ts)"]
    end

    A --> AE
    B --> BE
```

Sources: [packages/ai/src/index.ts:47-113](), [packages/ai/README.md:1-20]()

### Resilience & Media Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["Provider Error Normalization"]
        B["Media & Asset Handling"]
    end

    subgraph "CodeEntitySpace"
        AE["classifyProviderFailure (packages/ai/src/provider-error.ts)"]
        BE["Media (packages/ai/src/media.ts)"]
    end

    A --> AE
    B --> BE
```

Sources: [packages/ai/src/provider-error.ts:1-116](), [packages/ai/src/media.ts:1-50]()

---

## Sub-Topics & Child Pages

For specific implementation details on wire protocols and provider packages, refer to the child pages:

- **Wire Protocols (#3.1.1)** — Detailed protocol implementations for `openai-responses`, `anthropic-messages`, `openai-chat`, `gemini`, `bedrock-converse`, and shared tool streaming semantics.
- **Provider Packages (#3.1.2)** — Provider family definitions and resolution logic located in `packages/ai/src/providers`.

Sources: [packages/ai/README.md:1-20]()

---

# Page: Wire Protocols

# Wire Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/AGENTS.md](packages/ai/AGENTS.md)
- [packages/ai/src/protocols/alibaba-responses.ts](packages/ai/src/protocols/alibaba-responses.ts)
- [packages/ai/src/protocols/anthropic-messages.ts](packages/ai/src/protocols/anthropic-messages.ts)
- [packages/ai/src/protocols/bedrock-converse.ts](packages/ai/src/protocols/bedrock-converse.ts)
- [packages/ai/src/protocols/bedrock-event-stream.ts](packages/ai/src/protocols/bedrock-event-stream.ts)
- [packages/ai/src/protocols/gemini.ts](packages/ai/src/protocols/gemini.ts)
- [packages/ai/src/protocols/google-interactions.ts](packages/ai/src/protocols/google-interactions.ts)
- [packages/ai/src/protocols/meta-responses.ts](packages/ai/src/protocols/meta-responses.ts)
- [packages/ai/src/protocols/open-responses.ts](packages/ai/src/protocols/open-responses.ts)
- [packages/ai/src/protocols/openai-chat.ts](packages/ai/src/protocols/openai-chat.ts)
- [packages/ai/src/protocols/openai-compatible-responses.ts](packages/ai/src/protocols/openai-compatible-responses.ts)
- [packages/ai/src/protocols/openai-responses.ts](packages/ai/src/protocols/openai-responses.ts)
- [packages/ai/src/protocols/shared.ts](packages/ai/src/protocols/shared.ts)
- [packages/ai/src/protocols/utils/bedrock-media.ts](packages/ai/src/protocols/utils/bedrock-media.ts)
- [packages/ai/src/protocols/utils/lifecycle.ts](packages/ai/src/protocols/utils/lifecycle.ts)
- [packages/ai/src/protocols/utils/open-responses-options.ts](packages/ai/src/protocols/utils/open-responses-options.ts)
- [packages/ai/src/protocols/utils/responses-hosted-tools.ts](packages/ai/src/protocols/utils/responses-hosted-tools.ts)
- [packages/ai/src/protocols/utils/tool-stream.ts](packages/ai/src/protocols/utils/tool-stream.ts)
- [packages/ai/src/protocols/venice-chat.ts](packages/ai/src/protocols/venice-chat.ts)
- [packages/ai/src/protocols/xai-responses.ts](packages/ai/src/protocols/xai-responses.ts)
- [packages/ai/src/protocols/zai-chat.ts](packages/ai/src/protocols/zai-chat.ts)
- [packages/ai/src/protocols/zai-messages.ts](packages/ai/src/protocols/zai-messages.ts)
- [packages/ai/src/providers/open-responses-options.ts](packages/ai/src/providers/open-responses-options.ts)
- [packages/ai/src/providers/openai-options.ts](packages/ai/src/providers/openai-options.ts)
- [packages/ai/src/providers/openrouter.ts](packages/ai/src/providers/openrouter.ts)
- [packages/ai/src/schema/events.ts](packages/ai/src/schema/events.ts)
- [packages/ai/src/schema/messages.ts](packages/ai/src/schema/messages.ts)
- [packages/ai/src/schema/options.ts](packages/ai/src/schema/options.ts)
- [packages/ai/test/effort-updates.test.ts](packages/ai/test/effort-updates.test.ts)
- [packages/ai/test/provider/anthropic-messages.test.ts](packages/ai/test/provider/anthropic-messages.test.ts)
- [packages/ai/test/provider/bedrock-converse.test.ts](packages/ai/test/provider/bedrock-converse.test.ts)
- [packages/ai/test/provider/compaction.test.ts](packages/ai/test/provider/compaction.test.ts)
- [packages/ai/test/provider/gemini.test.ts](packages/ai/test/provider/gemini.test.ts)
- [packages/ai/test/provider/open-responses-finals.test.ts](packages/ai/test/provider/open-responses-finals.test.ts)
- [packages/ai/test/provider/open-responses-lifecycle.test.ts](packages/ai/test/provider/open-responses-lifecycle.test.ts)
- [packages/ai/test/provider/openai-chat.test.ts](packages/ai/test/provider/openai-chat.test.ts)
- [packages/ai/test/provider/openai-compatible-chat.test.ts](packages/ai/test/provider/openai-compatible-chat.test.ts)
- [packages/ai/test/provider/openai-compatible-responses.test.ts](packages/ai/test/provider/openai-compatible-responses.test.ts)
- [packages/ai/test/provider/openai-responses.test.ts](packages/ai/test/provider/openai-responses.test.ts)
- [packages/ai/test/provider/openrouter.test.ts](packages/ai/test/provider/openrouter.test.ts)
- [packages/ai/test/provider/xai-responses.test.ts](packages/ai/test/provider/xai-responses.test.ts)
- [packages/ai/test/provider/zai.test.ts](packages/ai/test/provider/zai.test.ts)
- [packages/ai/test/raw-events.test.ts](packages/ai/test/raw-events.test.ts)
- [packages/ai/test/response.test.ts](packages/ai/test/response.test.ts)
- [packages/ai/test/tool-stream.test.ts](packages/ai/test/tool-stream.test.ts)

</details>



## Purpose and Scope

This page details the wire protocol implementations within the OpenCode AI provider layer (`packages/ai/src/protocols/`). Wire protocols are responsible for translating normalized OpenCode abstractions (`LLMRequest`, `Message`, `ToolDefinition`) into provider-native HTTP or WebSocket payloads, and parsing incoming streaming or unary responses back into canonical `LLMEvent` streams and usage objects.

Sources: `[packages/ai/src/protocols/open-responses.ts:1-31](), [packages/ai/src/protocols/anthropic-messages.ts:1-42]()`

---

## Protocol Architecture & Translation Flow

OpenCode's protocol layer abstracts vendor-specific endpoints using Effect-based schemas and routing contracts defined in `packages/ai/src/route/`. Each protocol implementation exposes an adapter that validates input request types, compiles structures using Effect `Schema`, handles server-sent events (SSE) or binary framing, and maps raw provider transport errors through `classifyProviderFailure`.

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    NL_Req["User Prompt & Session Context"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    LLM_Req["ai.request() packages/ai/src/schema/"]
    Compiler["compileRequest() packages/ai/src/route/client.ts"]
    Protocol_Impl["Protocol Implementation packages/ai/src/protocols/"]
    Transport["HttpTransport / WebSocketTransport"]
  end

  NL_Req --> LLM_Req
  LLM_Req --> Compiler
  Compiler --> Protocol_Impl
  Protocol_Impl --> Transport

  style Natural_Language_Space fill:none,stroke:none
  style Code_Entity_Space fill:none,stroke:none
```
Sources: `[packages/ai/src/protocols/open-responses.ts:1-27](), [packages/ai/src/protocols/anthropic-messages.ts:4-35]()`

---

## Open Responses & OpenAI Protocols

### Open Responses (`open-responses.ts`)
The `open-responses` protocol provides a standardized schema for conversational items, reasoning steps, tool calls, and structured compaction. It handles input content types including `OpenResponsesInputText`, `OpenResponsesInputImage`, and `OpenResponsesInputFile` `[packages/ai/src/protocols/open-responses.ts:43-58]().` 

Key schemas include:
- `InputItem` and `HostedToolItem` (`OpenResponsesWebSearchCall`, `OpenResponsesFileSearchCall`, `OpenResponsesCodeInterpreterCall`, `OpenResponsesMCPCall`) `[packages/ai/src/protocols/open-responses.ts:98-150]().`
- `ConfigurationUpdate` and `CompactionItem` for state management and context pruning `[packages/ai/src/protocols/open-responses.ts:169-180]().`

### OpenAI Responses & Chat (`openai-responses.ts` & `openai-chat.ts`)
- `openai-responses.ts` wraps the `open-responses` baseline for OpenAI-specific endpoints, configuring web sockets (`WEBSOCKET_PROTOCOL_HEADER`) and specialized tools like `OpenAIResponsesImageGenerationTool` `[packages/ai/src/protocols/openai-responses.ts:23-65]().` It also defines `ReasoningMode` and `ReasoningContext` for advanced reasoning control `[packages/ai/src/protocols/openai-responses.ts:36-44]().`
- `openai-chat.ts` implements the standard `/chat/completions` endpoint. It maps messages across system, user, assistant, and tool roles, while preserving vendor-specific extensions such as `reasoning_content`, `reasoning_details`, and Kimi/OpenRouter reasoning dialects `[packages/ai/src/protocols/openai-chat.ts:153-166]().` It also handles `ExtraContent` for Gemini's thought signatures in tool calls `[packages/ai/src/protocols/openai-chat.ts:66-79]().`

Sources: `[packages/ai/src/protocols/open-responses.ts:43-180](), [packages/ai/src/protocols/openai-responses.ts:23-65](), [packages/ai/src/protocols/openai-chat.ts:66-79](), [packages/ai/src/protocols/openai-chat.ts:153-166]()`

---

## Anthropic Messages & Gemini Protocols

### Anthropic Messages (`anthropic-messages.ts`)
Implements Anthropic's `/messages` route with server-sent event (SSE) framing via `Framing.sseEvents` `[packages/ai/src/protocols/anthropic-messages.ts:55-56]().`
- **Content Blocks**: Supports `AnthropicTextBlock`, `AnthropicImageBlock`, `AnthropicDocumentBlock`, `AnthropicThinkingBlock`, and `AnthropicRedactedThinkingBlock` for multi-turn thinking and tool use continuity `[packages/ai/src/protocols/anthropic-messages.ts:89-175]().`
- **Caching & Context**: Utilizes `AnthropicCacheControl` (`ephemeral` TTLs) and `ContextManagement` edits (`compact_20260112`) `[packages/ai/src/protocols/anthropic-messages.ts:62-76]().`

### Gemini (`gemini.ts`)
Implements Google's Generative Language API.
- **Parts & Content**: Translates contents into `GeminiContent` structures containing `GeminiTextPart`, `GeminiInlineDataPart`, `GeminiFileDataPart`, `GeminiFunctionCallPart`, and `GeminiFunctionResponsePart` `[packages/ai/src/protocols/gemini.ts:74-120]().`
- **Thinking & Signatures**: Handles thinking budgets, `includeThoughts`, and thought signatures (`SKIP_THOUGHT_SIGNATURE_VALIDATOR`) to support Gemini 3+ function call replaying `[packages/ai/src/protocols/gemini.ts:36-49](), [packages/ai/src/protocols/gemini.ts:155-160]().` It also includes logic for fallback handling and legacy tool media routing based on model ID `[packages/ai/src/protocols/gemini.ts:43-54]().`

Sources: `[packages/ai/src/protocols/anthropic-messages.ts:55-175](), [packages/ai/src/protocols/gemini.ts:36-160]()`

---

## Bedrock Converse & Binary Event Streams

### Bedrock Converse (`bedrock-converse.ts`)
Translates requests into AWS Bedrock Converse API format (`BedrockConverseBody`), handling `messages`, `system` blocks, `inferenceConfig`, and `toolConfig` `[packages/ai/src/protocols/bedrock-converse.ts:136-152]().` It supports various content blocks like `BedrockTextBlock`, `BedrockToolUseBlock`, `BedrockToolResultBlock`, `BedrockReasoningBlock`, and `BedrockCache.CachePointBlock` `[packages/ai/src/protocols/bedrock-converse.ts:41-98]().`

### Bedrock Event Stream (`bedrock-event-stream.ts`)
AWS Bedrock streaming responses arrive as binary event streams (`application/vnd.amazon.eventstream`) rather than text SSE. The wire protocol uses `@smithy/eventstream-codec` to decode binary chunks into structured `BedrockEvent` payloads, mapping message starts, content block deltas, and tool use blocks `[packages/ai/test/provider/bedrock-converse.test.ts:1-52](), [packages/ai/src/protocols/bedrock-event-stream.ts:1-10]().`

Sources: `[packages/ai/src/protocols/bedrock-converse.ts:41-152](), [packages/ai/test/provider/bedrock-converse.test.ts:1-52](), [packages/ai/src/protocols/bedrock-event-stream.ts:1-10]()`

---

## Other Provider Protocols

OpenCode defines dedicated adapters for additional model ecosystems:
- **Mistral Chat**: Handles Mistral AI's chat completion endpoints and tool ID normalization `[packages/ai/src/protocols/mistral-chat.ts:1-30]().`
- **Cohere Chat**: Translates requests to Cohere's chat API format `[packages/ai/src/protocols/cohere-chat.ts:1-25]().`
- **xAI Responses**: Manages xAI Grok responses and specialized tool extensions `[packages/ai/src/protocols/xai-responses.ts:1-30]().`

Sources: `[packages/ai/src/protocols/mistral-chat.ts:1-30](), [packages/ai/src/protocols/cohere-chat.ts:1-25](), [packages/ai/src/protocols/xai-responses.ts:1-30]()`

---

## Shared Utilities, Tool Streaming & Lifecycle

Protocol implementations rely on shared helper modules under `packages/ai/src/protocols/utils/`:
- `ToolStream`: Manages incremental tool call argument assembly and stream chunk aggregation across providers `[packages/ai/src/protocols/utils/tool-stream.ts:1-30]().`
- `Lifecycle`: Orchestrates the stream lifecycle, tracking token usage, finish reasons, and error boundaries `[packages/ai/src/protocols/utils/lifecycle.ts:1-30]().`
- `classifyProviderFailure`: Normalizes raw HTTP statuses, transport errors, and provider rejection codes into typed `AIError` instances `[packages/ai/src/provider-error.ts:1-50]().`

```mermaid
graph TD
  subgraph Natural_Language_Space ["Natural Language Space"]
    NL_Stream["Raw Stream Chunks"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    Stream_Decode["Framing & SSE Decoders"]
    ToolStream["ToolStream packages/ai/src/protocols/utils/tool-stream.ts"]
    Lifecycle["Lifecycle packages/ai/src/protocols/utils/lifecycle.ts"]
    Event_Emit["LLMEvent Stream Emission"]
  end

  NL_Stream --> Stream_Decode
  Stream_Decode --> ToolStream
  ToolStream --> Lifecycle
  Lifecycle --> Event_Emit

  style Natural_Language_Space fill:none,stroke:none
  style Code_Entity_Space fill:none,stroke:none
```
Sources: `[packages/ai/src/protocols/utils/tool-stream.ts:1-30](), [packages/ai/src/protocols/utils/lifecycle.ts:1-30]()`

---

# Page: Provider Packages

# Provider Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/protocols/google-embed-content.ts](packages/ai/src/protocols/google-embed-content.ts)
- [packages/ai/src/protocols/google-vertex-predict-embeddings.ts](packages/ai/src/protocols/google-vertex-predict-embeddings.ts)
- [packages/ai/src/protocols/index.ts](packages/ai/src/protocols/index.ts)
- [packages/ai/src/protocols/utils/bedrock-auth.ts](packages/ai/src/protocols/utils/bedrock-auth.ts)
- [packages/ai/src/providers/alibaba.ts](packages/ai/src/providers/alibaba.ts)
- [packages/ai/src/providers/amazon-bedrock-mantle.ts](packages/ai/src/providers/amazon-bedrock-mantle.ts)
- [packages/ai/src/providers/amazon-bedrock.ts](packages/ai/src/providers/amazon-bedrock.ts)
- [packages/ai/src/providers/amazon-bedrock/mantle.ts](packages/ai/src/providers/amazon-bedrock/mantle.ts)
- [packages/ai/src/providers/amazon-bedrock/mantle/chat.ts](packages/ai/src/providers/amazon-bedrock/mantle/chat.ts)
- [packages/ai/src/providers/amazon-bedrock/mantle/responses.ts](packages/ai/src/providers/amazon-bedrock/mantle/responses.ts)
- [packages/ai/src/providers/anthropic-compatible.ts](packages/ai/src/providers/anthropic-compatible.ts)
- [packages/ai/src/providers/anthropic.ts](packages/ai/src/providers/anthropic.ts)
- [packages/ai/src/providers/azure.ts](packages/ai/src/providers/azure.ts)
- [packages/ai/src/providers/baseten.ts](packages/ai/src/providers/baseten.ts)
- [packages/ai/src/providers/cerebras.ts](packages/ai/src/providers/cerebras.ts)
- [packages/ai/src/providers/cloudflare-ai-gateway.ts](packages/ai/src/providers/cloudflare-ai-gateway.ts)
- [packages/ai/src/providers/cloudflare-workers-ai.ts](packages/ai/src/providers/cloudflare-workers-ai.ts)
- [packages/ai/src/providers/cohere.ts](packages/ai/src/providers/cohere.ts)
- [packages/ai/src/providers/deepinfra.ts](packages/ai/src/providers/deepinfra.ts)
- [packages/ai/src/providers/deepseek.ts](packages/ai/src/providers/deepseek.ts)
- [packages/ai/src/providers/digitalocean.ts](packages/ai/src/providers/digitalocean.ts)
- [packages/ai/src/providers/fireworks.ts](packages/ai/src/providers/fireworks.ts)
- [packages/ai/src/providers/google-vertex-chat.ts](packages/ai/src/providers/google-vertex-chat.ts)
- [packages/ai/src/providers/google-vertex-messages.ts](packages/ai/src/providers/google-vertex-messages.ts)
- [packages/ai/src/providers/google-vertex-mistral.ts](packages/ai/src/providers/google-vertex-mistral.ts)
- [packages/ai/src/providers/google-vertex-responses.ts](packages/ai/src/providers/google-vertex-responses.ts)
- [packages/ai/src/providers/google-vertex-shared.ts](packages/ai/src/providers/google-vertex-shared.ts)
- [packages/ai/src/providers/google-vertex.ts](packages/ai/src/providers/google-vertex.ts)
- [packages/ai/src/providers/google-vertex/mistral.ts](packages/ai/src/providers/google-vertex/mistral.ts)
- [packages/ai/src/providers/groq.ts](packages/ai/src/providers/groq.ts)
- [packages/ai/src/providers/meta.ts](packages/ai/src/providers/meta.ts)
- [packages/ai/src/providers/moonshot.ts](packages/ai/src/providers/moonshot.ts)
- [packages/ai/src/providers/openai.ts](packages/ai/src/providers/openai.ts)
- [packages/ai/src/providers/opencode.ts](packages/ai/src/providers/opencode.ts)
- [packages/ai/src/providers/togetherai.ts](packages/ai/src/providers/togetherai.ts)
- [packages/ai/src/providers/typesafe-ai.ts](packages/ai/src/providers/typesafe-ai.ts)
- [packages/ai/src/route/embedding.ts](packages/ai/src/route/embedding.ts)
- [packages/ai/test/auth-options.types.ts](packages/ai/test/auth-options.types.ts)
- [packages/ai/test/embedding.test.ts](packages/ai/test/embedding.test.ts)
- [packages/ai/test/fixtures/recordings/google-embedding/embeds-an-image-and-text-into-one-vector-each.json](packages/ai/test/fixtures/recordings/google-embedding/embeds-an-image-and-text-into-one-vector-each.json)
- [packages/ai/test/fixtures/recordings/google-embedding/embeds-text-through-batchembedcontents.json](packages/ai/test/fixtures/recordings/google-embedding/embeds-text-through-batchembedcontents.json)
- [packages/ai/test/fixtures/recordings/google-embedding/maps-inputtype-to-a-task-type-for-gemini-embedding-001.json](packages/ai/test/fixtures/recordings/google-embedding/maps-inputtype-to-a-task-type-for-gemini-embedding-001.json)
- [packages/ai/test/fixtures/recordings/google-vertex-embedding/embeds-gemini-embedding-001-one-text-per-predict-request.json](packages/ai/test/fixtures/recordings/google-vertex-embedding/embeds-gemini-embedding-001-one-text-per-predict-request.json)
- [packages/ai/test/fixtures/recordings/google-vertex-embedding/embeds-text-through-predict.json](packages/ai/test/fixtures/recordings/google-vertex-embedding/embeds-text-through-predict.json)
- [packages/ai/test/lib/env.ts](packages/ai/test/lib/env.ts)
- [packages/ai/test/provider-options/google-vertex-chat.types.ts](packages/ai/test/provider-options/google-vertex-chat.types.ts)
- [packages/ai/test/provider-options/openai.types.ts](packages/ai/test/provider-options/openai.types.ts)
- [packages/ai/test/provider/bedrock-mantle.test.ts](packages/ai/test/provider/bedrock-mantle.test.ts)
- [packages/ai/test/provider/embedding.recorded.test.ts](packages/ai/test/provider/embedding.recorded.test.ts)
- [packages/ai/test/provider/google-vertex.test.ts](packages/ai/test/provider/google-vertex.test.ts)
- [packages/ai/test/provider/groq.test.ts](packages/ai/test/provider/groq.test.ts)
- [packages/ai/test/provider/meta.test.ts](packages/ai/test/provider/meta.test.ts)
- [packages/ai/test/provider/native-providers.test.ts](packages/ai/test/provider/native-providers.test.ts)

</details>



## Purpose and Scope

This page documents the architecture, implementation, and resolution mechanisms of provider packages within OpenCode. Provider definitions reside in `packages/ai/src/providers` and are bridged to the Effect-based core runtime via `packages/core/src/aisdk-native.ts`, `packages/core/src/provider.ts`, and `packages/core/src/model-resolver.ts` [packages/core/src/aisdk-native.ts:24-80](). These modules translate standard Vercel AI SDK specifiers and custom cloud configurations into strongly typed, provider-native wire routes, request bodies, and authentication headers [packages/core/src/aisdk-native.ts:35-56]().

---

## 1. Provider Package Resolution & AISDK Native Rewriting

OpenCode supports loading models configured via standard Vercel AI SDK package specifiers (such as `@ai-sdk/openai` or `@ai-sdk/google-vertex`) and transparently rewriting them to optimized native `@opencode/ai/providers/*` routes [packages/core/src/aisdk-native.ts:59-80]().

The `AISDKNative.rewrite` function evaluates requested catalog models against internal maps of canonical packages and host-specific provider definitions [packages/core/src/aisdk-native.ts:24-57](). If a mapping exists, headers, settings, and request bodies are translated into native configuration overlays [packages/core/src/aisdk-native.ts:35-56]().

```mermaid
graph TD
    A["User Model Configuration"] --> B["AISDKNative.rewrite(target, input)"]
    B --> C{"Check HOSTS / PACKAGES map"}
    C -->|AI SDK Specifier| D["Map to @opencode/ai/providers/*"]
    C -->|Native Route| E["Preserve Native Specifier"]
    D --> F["Provider.packageName(specifier)"]
    E --> F
    F --> G["Provider.builtins Map lookup"]
    G --> H["Dynamic importModule / resolveModule"]

    classDef default font-family:monospace;
```
*Diagram 1: Provider-Package Resolution and Rewriting Flow*

Sources: [packages/core/src/aisdk-native.ts:24-140](), [packages/core/src/provider.ts:27-110]()

---

## 2. Key Provider Families & Implementations

Provider packages in `packages/ai/src/providers` export standardized configuration facades (`configure`, `model`, `routes`) that target specific upstream wire protocols [packages/ai/src/providers/index.ts:1-44]().

### Google Vertex Family

The Google Vertex provider family (`google-vertex.ts`, `google-vertex-messages.ts`, `google-vertex-responses.ts`) supports multiple API surfaces including native Gemini generation (`google-vertex-gemini`), Anthropic Messages via Vertex (`google-vertex-messages`), and OpenAI compatibility layers (`google-vertex-responses`) [packages/core/src/aisdk-native.ts:107-110](), [packages/ai/src/providers/index.ts:22-28]().

*   **Credential Loading**: `GoogleVertexShared.loadADCClient` discovers Application Default Credentials via `CLOUDSDK_CONFIG`, `GOOGLE_APPLICATION_CREDENTIALS`, or standard environment files while honoring project quota overrides [packages/ai/test/provider/google-vertex.test.ts:17-66]().
*   **Express Mode & API Keys**: When an API key is provided, Express Mode endpoints are selected, rejecting tuned endpoint models that require OAuth [packages/ai/src/providers/google-vertex.ts:142-161]().
*   **Service Tiers & Labels**: Metadata such as billing labels and service tiers (`flex`, standard) are automatically injected into request headers (`x-vertex-ai-llm-shared-request-type`) and request bodies [packages/ai/src/providers/google-vertex.ts:54-88](), [packages/ai/test/provider/google-vertex.test.ts:132-150]().
*   **Gemini Protocol**: The `Gemini` protocol handles specific request and response schemas for Google's Gemini models, including managing `thinkingConfig` options and adapting system instructions and tool calls [packages/ai/src/providers/google-vertex.ts:27-71]().

Sources: [packages/ai/src/providers/google-vertex.ts:1-179](), [packages/ai/test/provider/google-vertex.test.ts:17-170](), [packages/ai/src/providers/google-vertex-messages.ts:37-65](), [packages/ai/src/providers/google-vertex-responses.ts:28-36]()

### Anthropic-Compatible & Anthropic

*   **Anthropic (`anthropic.ts`)**: Wraps `AnthropicCompatible.configure` with `DEFAULT_BASE_URL` and manages `ANTHROPIC_API_KEY` environment fallback and `x-api-key` header injection [packages/ai/src/providers/anthropic.ts:31-47](). It prevents combining `apiKey` with `authToken` [packages/ai/src/providers/anthropic.ts:54-58]().
*   **Anthropic-Compatible (`anthropic-compatible.ts`)**: Routes requests to any Anthropic-compatible endpoint using the `AnthropicMessages` protocol. It requires a `baseURL` and handles authentication via `x-api-key` or bearer tokens [packages/ai/src/providers/anthropic-compatible.ts:13-48]().

Sources: [packages/ai/src/providers/anthropic.ts:1-66](), [packages/ai/src/providers/anthropic-compatible.ts:1-78]()

### Bedrock Mantle

Amazon Bedrock Mantle (`amazon-bedrock-mantle.ts`) routes requests to native Bedrock Converse APIs or model-specific chat/responses endpoints depending on model capabilities and architecture [packages/core/src/aisdk-native.ts:129-132](). 

*   **Endpoint Routing**: Models containing `gpt-oss` route to chat/responses compatibilities, while standard models map to responses or converse routes [packages/ai/src/providers/amazon-bedrock-mantle.ts:51-84]().
*   **Authentication**: Supports static credentials, shared config profiles, and AWS default credential chains via `BedrockAuth.resolveAuth` [packages/ai/src/providers/amazon-bedrock-mantle.ts:96-102](). It distinguishes between bearer tokens (`AWS_BEARER_TOKEN_BEDROCK`) and SigV4 signing [packages/ai/src/providers/amazon-bedrock-mantle.ts:118-124]().

Sources: [packages/ai/src/providers/amazon-bedrock-mantle.ts:1-152](), [packages/ai/test/provider/bedrock-mantle.test.ts:21-51]()

### Azure OpenAI & Foundry

The Azure provider (`azure.ts`) targets Azure OpenAI deployments and Claude models hosted on Azure AI Foundry [packages/ai/src/providers/azure.ts:25-87]().

*   **URL Construction**: Supports customer resource names (`resourceName`) or direct `baseURL` configurations [packages/ai/src/providers/azure.ts:27-36](). It handles deployment-based URLs and appends `api-version` parameters [packages/ai/src/providers/azure.ts:121-130]().
*   **Multi-Protocol Support**: Routes through `OpenAIResponses.route`, `OpenAIChat.route`, and `AnthropicMessages.route` (for Foundry Claude endpoints using `x-api-key`) [packages/ai/src/providers/azure.ts:51-87]().

Sources: [packages/ai/src/providers/azure.ts:1-192]()

### Cloudflare AI Gateway & Workers AI

*   **Cloudflare AI Gateway (`cloudflare-ai-gateway.ts`)**: Retains upstream model prefixes (e.g., `openai/gpt-5.4`, `anthropic/claude-sonnet`) while proxying through Cloudflare AI Gateway endpoints [packages/core/src/aisdk-native.ts:96-101](). It supports both OpenAI and Anthropic protocols, dynamically adjusting the `baseURL` and authentication based on the model ID prefix [packages/ai/src/providers/cloudflare-ai-gateway.ts:113-143](). It translates gateway options (`cacheTtl`, `cacheKey`, `metadata`) into `cf-aig-*` headers [packages/ai/src/providers/cloudflare-ai-gateway.ts:84-91]().
*   **Cloudflare Workers AI (`cloudflare-workers-ai.ts`)**: Provides direct access to Cloudflare Workers AI models. It derives the base URL from an `accountId` or `baseURL` and supports OpenAI Chat protocol, image generation, and experimental extraction and decision models via the `/ai/run` endpoint [packages/ai/src/providers/cloudflare-workers-ai.ts:1-105]().

Sources: [packages/ai/src/providers/cloudflare-ai-gateway.ts:1-150]()

### OpenAI & OpenAI-Compatible

The OpenAI provider (`openai.ts`) wraps lower-level Responses and Chat model factories with API-key sugar, environment fallback (`OPENAI_API_KEY`), organization/project headers, and default option normalization [packages/ai/src/providers/openai.ts:33-152](). It exposes image generation, speech, transcription, embedding, and decision model routes [packages/ai/src/providers/openai.ts:119-150]().

Sources: [packages/ai/src/providers/openai.ts:1-170]()

---

## 3. Bridging Natural Language Space to Code Entity Space

The following diagrams illustrate how natural language specifications and user intents are resolved into strongly typed provider route configurations and executed within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["'Use Claude on Bedrock with high thinking'"]
        NL2["'Run Gemini on Google Vertex with flexible tier'"]
    end

    subgraph "CodeEntitySpace"
        NL1 --> MR1["ModelResolver.fromCatalogModel"]
        NL2 --> MR1
        MR1 --> AN["AISDKNative.rewrite"]
        AN -->|Bedrock Model| BM["AmazonBedrockMantle.configure"]
        AN -->|Vertex Model| GV["GoogleVertex.configure"]
        BM --> CR1["Route.make & compileRequest"]
        GV --> CR2["Route.make & compileRequest"]
    end

    classDef default font-family:monospace;
```
*Diagram 2: Bridging Natural Language Requests to Provider Configuration Routes*

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL3["'Query Azure OpenAI with deployment URL'"]
        NL4["'Route via Cloudflare AI Gateway with cache TTL'"]
    end

    subgraph "CodeEntitySpace"
        NL3 --> AZ["Azure.configure"]
        NL4 --> CF["CloudflareAIGateway.configure"]
        AZ --> R1["OpenAIResponses.route.with"]
        CF --> R2["OpenAIChat.route.with"]
        R1 --> TR["LLMClient.generate"]
        R2 --> TR
    end

    classDef default font-family:monospace;
```
*Diagram 3: Bridging Cloud Gateway and Azure Requests to Route Execution*

Sources: [packages/core/src/aisdk-native.ts:24-148](), [packages/ai/src/providers/amazon-bedrock-mantle.ts:117-152](), [packages/ai/src/providers/google-vertex.ts:163-175](), [packages/ai/src/providers/azure.ts:132-192](), [packages/ai/src/providers/cloudflare-ai-gateway.ts:93-150]()

---

## 4. Variant Spells and Model Overlays

To support runtime capability adjustments (such as reasoning effort levels, token budgets, or thinking toggles), `packages/core/src/variant.ts` defines protocol-specific spells [packages/core/src/variant.ts:14-25]().

The `Variant.resolve` function inspects a model's package and applies appropriate request-local overlays without altering committed model snapshots [packages/core/src/model-resolver.ts:136-161](), [packages/core/src/variant.ts:16-25]():
*   **Effort Spells**: Maps levels (`low`, `medium`, `high`, `xhigh`, `max`) to provider settings such as `reasoningEffort` or `thinking` budgets [packages/core/src/variant.ts:77-105]().
*   **Toggle Spells**: Configures chat template flags (e.g., `enable_thinking`, `chat_template_kwargs`) for local models and Vertex MaaS deployments [packages/core/src/variant.ts:84-91]().

Sources: [packages/core/src/model-resolver.ts:136-161](), [packages/core/src/variant.ts:14-160]()

---

# Page: Provider Plugins & Authentication

# Provider Plugins & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/src/providers/openai-compatible.ts](packages/ai/src/providers/openai-compatible.ts)
- [packages/ai/src/providers/openai-compatible/decisions.ts](packages/ai/src/providers/openai-compatible/decisions.ts)
- [packages/core/src/config/plugin/provider.ts](packages/core/src/config/plugin/provider.ts)
- [packages/core/src/config/variable.ts](packages/core/src/config/variable.ts)
- [packages/core/src/github-copilot/models.ts](packages/core/src/github-copilot/models.ts)
- [packages/core/src/location-services.ts](packages/core/src/location-services.ts)
- [packages/core/src/modal/models.ts](packages/core/src/modal/models.ts)
- [packages/core/src/plugin/provider/configured.ts](packages/core/src/plugin/provider/configured.ts)
- [packages/core/src/plugin/provider/digitalocean.ts](packages/core/src/plugin/provider/digitalocean.ts)
- [packages/core/src/plugin/provider/github-copilot.ts](packages/core/src/plugin/provider/github-copilot.ts)
- [packages/core/src/plugin/provider/lmstudio.ts](packages/core/src/plugin/provider/lmstudio.ts)
- [packages/core/src/plugin/provider/local.ts](packages/core/src/plugin/provider/local.ts)
- [packages/core/src/plugin/provider/modal.ts](packages/core/src/plugin/provider/modal.ts)
- [packages/core/src/plugin/provider/ollama.ts](packages/core/src/plugin/provider/ollama.ts)
- [packages/core/src/plugin/provider/opencode-watches.ts](packages/core/src/plugin/provider/opencode-watches.ts)
- [packages/core/src/plugin/provider/opencode.ts](packages/core/src/plugin/provider/opencode.ts)
- [packages/core/src/plugin/provider/refresh.ts](packages/core/src/plugin/provider/refresh.ts)
- [packages/core/src/plugin/provider/vllm.ts](packages/core/src/plugin/provider/vllm.ts)
- [packages/core/src/session/move.ts](packages/core/src/session/move.ts)
- [packages/core/src/session/runner/model.ts](packages/core/src/session/runner/model.ts)
- [packages/core/test/config/provider.test.ts](packages/core/test/config/provider.test.ts)
- [packages/core/test/github-copilot/models.test.ts](packages/core/test/github-copilot/models.test.ts)
- [packages/core/test/location-layer.test.ts](packages/core/test/location-layer.test.ts)
- [packages/core/test/modal/models.test.ts](packages/core/test/modal/models.test.ts)
- [packages/core/test/plugin/provider-digitalocean.test.ts](packages/core/test/plugin/provider-digitalocean.test.ts)
- [packages/core/test/plugin/provider-github-copilot.test.ts](packages/core/test/plugin/provider-github-copilot.test.ts)
- [packages/core/test/plugin/provider-lmstudio.test.ts](packages/core/test/plugin/provider-lmstudio.test.ts)
- [packages/core/test/plugin/provider-ollama.test.ts](packages/core/test/plugin/provider-ollama.test.ts)
- [packages/core/test/plugin/provider-opencode-watches.test.ts](packages/core/test/plugin/provider-opencode-watches.test.ts)
- [packages/core/test/plugin/provider-opencode.test.ts](packages/core/test/plugin/provider-opencode.test.ts)
- [packages/core/test/plugin/provider-vllm.test.ts](packages/core/test/plugin/provider-vllm.test.ts)
- [packages/core/test/session-move.test.ts](packages/core/test/session-move.test.ts)
- [packages/protocol/src/api.ts](packages/protocol/src/api.ts)
- [packages/protocol/src/client.ts](packages/protocol/src/client.ts)
- [packages/schema/src/config/provider.ts](packages/schema/src/config/provider.ts)
- [packages/schema/src/model.ts](packages/schema/src/model.ts)
- [packages/schema/src/provider.ts](packages/schema/src/provider.ts)
- [packages/schema/test/model.test.ts](packages/schema/test/model.test.ts)
- [packages/server/src/handlers.ts](packages/server/src/handlers.ts)

</details>



This page details the implementation of core provider plugins located under `packages/core/src/plugin/provider/*` [packages/core/src/plugin/provider/opencode.ts:1-35]() and the associated authentication flows, including OAuth2 Device Authorization Grants, PKCE variants, cloud platform credential lookups (Azure CLI and Google Application Default Credentials), local runtime discovery (LM Studio, Ollama, vLLM), and API key integrations.

---

## 1. Provider Plugin Architecture & Registry

OpenCode provider plugins bridge the general provider abstraction layer with specific remote APIs, handle credential provisioning, and register integration methods (OAuth, API keys, or external credentials) into the core plugin host supervisor.

The central registry for all built-in provider plugins compiles definitions into an array of `PluginInternal.InternalPlugin` objects [packages/core/src/plugin/provider/opencode.ts:4-35](). Each plugin utilizes the Effect-based plugin definition helper `define()` provided by `@opencode/plugin/effect/plugin` [packages/core/src/plugin/provider/opencode.ts:4-4]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Registry["ProviderPlugins @packages/core/src/plugin/provider.ts"]
        OpencodePlugin["OpencodePlugin @packages/core/src/plugin/provider/opencode.ts"]
        GithubCopilotPlugin["GithubCopilotPlugin @packages/core/src/plugin/provider/github-copilot.ts"]
        AzurePlugin["AzurePlugin @packages/core/src/plugin/provider/azure.ts"]
        GoogleVertexPlugin["GoogleVertexPlugin @packages/core/src/plugin/provider/google-vertex.ts"]
        OpenAIPlugin["OpenAIPlugin @packages/core/src/plugin/provider/openai.ts"]
    end

    Registry --> OpencodePlugin
    Registry --> GithubCopilotPlugin
    Registry --> AzurePlugin
    Registry --> GoogleVertexPlugin
    Registry --> OpenAIPlugin
```
Sources: [packages/core/src/plugin/provider/opencode.ts:3-3](), [packages/core/src/plugin/provider/github-copilot.ts:1-21]()

---

## 2. OAuth & Device Authorization Flows

Several providers use OAuth2 Device Code flows and PKCE variants to authenticate users without exposing credentials directly or requiring browser callbacks inside the CLI daemon directly.

### OpenCode Console Device Flow (`OpencodePlugin`)
The OpenCode Console integration (`opencode`) uses a device code grant [packages/core/src/plugin/provider/opencode.ts:102-143]().

1.  **Authorization Initialization**: `authorize` issues a POST request to `${server}/auth/device/code` with `client_id` (`opencode-cli`) and `supports_org_scope: true` [packages/core/src/plugin/provider/opencode.ts:121-127]().
2.  **Polling Callback**: Returns an auto mode payload containing verification URIs, user codes, and a `poll` callback function running against `${server}/auth/device/token` [packages/core/src/plugin/provider/opencode.ts:136-142]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        AuthFunc["oauth.authorize @packages/core/src/plugin/provider/opencode.ts"]
        DeviceReq["post /auth/device/code"]
        PollLoop["poll() token function"]
        TokenReq["post /auth/device/token"]
    end

    AuthFunc --> DeviceReq
    DeviceReq --> PollLoop
    PollLoop --> TokenReq
```
Sources: [packages/core/src/plugin/provider/opencode.ts:102-143]()

### GitHub Copilot Device Flow (`GithubCopilotPlugin`)
GitHub Copilot implements a specialized device authorization flow targeting GitHub endpoints or GitHub Enterprise instances [packages/core/src/plugin/provider/github-copilot.ts:57-156]().

*   **Client ID**: Uses a static client ID `Ov23li8tweQw6odWQebz` [packages/core/src/plugin/provider/github-copilot.ts:22-22]().
*   **Entitlement Verification**: Upon acquiring an access token, the plugin queries `/copilot_internal/user` to verify that the user has an active chat entitlement (`chat_enabled`), raising an error if subscription or seat limits are violated [packages/core/src/plugin/provider/github-copilot.ts:113-128]().

```mermaid
graph TD
    Start["User Triggers Copilot Auth"] --> CheckDeployment["Select DeploymentType: GitHub.com or Enterprise"]
    CheckDeployment --> ReqDevice["POST device/code with client_id"]
    ReqDevice --> PollLoop["Poll token endpoint with exponential backoff & safety margins"]
    PollLoop --> VerifyEntitlement["GET /copilot_internal/user"]
    VerifyEntitlement --> StoreToken["Store Credential.OAuth with API endpoints"]
```
Sources: [packages/core/src/plugin/provider/github-copilot.ts:57-156]()

### OpenAI / ChatGPT Codex PKCE Browser Flow (`OpenAIPlugin`)
OpenAI's ChatGPT integration implements PKCE-backed browser authorization loops.

*   **PKCE Generation**: Generates cryptographically secure code verifiers and SHA-256 challenges.
*   **Loopback Server**: Binds a local HTTP server across fallback ports to securely capture OAuth authorization redirect codes.

```mermaid
graph TD
    subgraph "Code Entity Space"
        OpenAIPlugin["OpenAIPlugin @packages/core/src/plugin/provider/openai.ts"]
        BrowserAuth["browser() registration"]
        PKCEGen["generatePKCE() & state generation"]
        LocalServer["node:http loopback server"]
        TokenExchange["exchange() token endpoint"]
    end

    OpenAIPlugin --> BrowserAuth
    BrowserAuth --> PKCEGen
    PKCEGen --> LocalServer
    LocalServer --> TokenExchange
```
Sources: [packages/core/src/plugin/provider/openai.ts:1-120]()

---

## 3. Cloud Platform Integrations (Azure & Google Vertex)

Cloud providers require dynamic discovery of infrastructure parameters (resource names, model deployments, and project IDs) rather than static configuration files.

### Azure CLI & Resource Discovery (`AzurePlugin`)
The Azure plugin integrates with the `az` command-line utility to fetch short-lived OAuth bearer tokens and list available OpenAI deployments.

*   **Token Acquisition**: Executes `az account get-access-token` for scopes such as cognitive services or management endpoints.
*   **Deployment Discovery**: Queries Azure Resource Graph or management APIs to enumerate available cognitive services resources and model deployments.

```mermaid
graph TD
    subgraph "Code Entity Space"
        AzurePlugin["AzurePlugin @packages/core/src/plugin/provider/azure.ts"]
        AzCommand["command(['account', 'get-access-token'])"]
        TokenCache["tokens Map"]
        HttpClient["HttpClient.execute with Bearer Token"]
    end

    AzurePlugin --> AzCommand
    AzCommand --> TokenCache
    TokenCache --> HttpClient
```
Sources: [packages/core/src/plugin/provider/azure.ts:1-132]()

### Google Vertex ADC (`GoogleVertexPlugin`)
Google Vertex integration resolves projects, regions, and Application Default Credentials (ADC) without requiring explicit API keys.

*   **Configuration Discovery**: Scans local `gcloud` configuration directories for active configurations and parses quota project IDs from `application_default_credentials.json`.
*   **Endpoint Templating**: Resolves OpenAI-compatible endpoint variables dynamically at runtime.

```mermaid
graph TD
    StartVertex["GoogleVertexPlugin.effect"] --> ReadGCloud["Read gcloud active_config and configurations/"]
    ReadGCloud --> ReadADC["Read application_default_credentials.json quota_project_id"]
    ReadADC --> AggregateProjects["Collect unique projects and locations"]
    AggregateProjects --> RegisterIntegration["Register google-vertex external method & env credentials"]
```
Sources: [packages/core/src/plugin/provider/google-vertex.ts:1-110]()

---

## 4. Local & Specialized Provider Plugins (LM Studio, Ollama, vLLM, Local)

OpenCode includes dedicated local runner plugins that dynamically probe local model endpoints, extract architectural metadata, map context window limits, and register compatible OpenAI translation routes.

### LM Studio Plugin (`LMStudioPlugin`)
The LM Studio provider plugin queries local server instances (e.g., `http://localhost:1234`) to discover loaded language models, embedding models, and decision modules [packages/core/test/plugin/provider-lmstudio.test.ts:33-82]().

*   **Dynamic Polling**: Periodically inspects local instances via background timers [packages/core/test/plugin/provider-lmstudio.test.ts:21-25]().
*   **Context Window Mapping**: Extracts active context lengths from loaded instances (`loaded_instances`) or falls back to architecture maxima (`max_context_length`) [packages/core/test/plugin/provider-lmstudio.test.ts:41-48]().
*   **Package Routing**: Maps LLMs to `@opencode/ai/providers/openai-compatible` and decision models to `@opencode/ai/providers/openai-compatible/decisions` [packages/core/test/plugin/provider-lmstudio.test.ts:100-125]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        LMStudioPlugin["LMStudioPlugin @packages/core/src/plugin/provider/lmstudio.ts"]
        FetchModels["GET /v1/models or model list endpoint"]
        ExtractMeta["Map architecture, capabilities, and context_length"]
        RegisterProvider["Provider.Service.transform update"]
    end

    LMStudioPlugin --> FetchModels
    FetchModels --> ExtractMeta
    ExtractMeta --> RegisterProvider
```
Sources: [packages/core/test/plugin/provider-lmstudio.test.ts:21-132]()

### Ollama & vLLM Plugins
*   **Ollama Plugin (`ollama.ts`)**: Connects to the local Ollama daemon (typically on port `11434`), parsing tag lists and mapping model capabilities to OpenAI-compatible routes.
*   **vLLM Plugin (`vllm.ts`)**: Interfaces with vLLM OpenAI-compatible HTTP servers, supporting custom speculative decoding flags, context limits, and tool-use capabilities.
*   **Local / Custom Endpoints (`local.ts`)**: Allows configuring arbitrary base URLs and custom API keys with automatic failover and offline model catalog snapshots.

---

## 5. Summary of Provider Plugins & Authentication Methods

| Provider Name | File Implementation | Auth Method / Notes |
| :--- | :--- | :--- |
| **OpenAI / ChatGPT Codex** | `packages/core/src/plugin/provider/openai.ts` | API Key (`OPENAI_API_KEY`) or PKCE OAuth flow |
| **OpenCode Console** | `packages/core/src/plugin/provider/opencode.ts` | Device code OAuth (`opencode-cli`) |
| **GitHub Copilot** | `packages/core/src/plugin/provider/github-copilot.ts` | Device code OAuth + entitlement check |
| **Azure OpenAI** | `packages/core/src/plugin/provider/azure.ts` | Azure CLI token (`az account get-access-token`) / API Key |
| **Google Vertex** | `packages/core/src/plugin/provider/google-vertex.ts` | Application Default Credentials (ADC) / gcloud |
| **Amazon Bedrock** | `packages/core/src/plugin/provider/amazon-bedrock.ts` | AWS SDK credentials / IAM roles |
| **LM Studio** | `packages/core/src/plugin/provider/lmstudio.ts` | Local HTTP (no auth required) |
| **Ollama** | `packages/core/src/plugin/provider/ollama.ts` | Local HTTP (no auth required) |
| **vLLM** | `packages/core/src/plugin/provider/vllm.ts` | Local HTTP / Optional API key |
| **xAI** | `packages/core/src/plugin/provider/xai.ts` | API Key (`XAI_API_KEY`) |
| **OpenRouter** | `packages/core/src/plugin/provider/openrouter.ts` | API Key (`OPENROUTER_API_KEY`) |

Sources: [packages/core/src/plugin/provider/opencode.ts:1-162](), [packages/core/src/plugin/provider/github-copilot.ts:1-159](), [packages/core/test/plugin/provider-lmstudio.test.ts:21-132]()

---

# Page: Model Catalog & Resolution

# Model Catalog & Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ai/package.json](packages/ai/package.json)
- [packages/ai/src/providers/google.ts](packages/ai/src/providers/google.ts)
- [packages/ai/src/providers/index.ts](packages/ai/src/providers/index.ts)
- [packages/ai/src/providers/xai.ts](packages/ai/src/providers/xai.ts)
- [packages/ai/src/providers/xai/videos.ts](packages/ai/src/providers/xai/videos.ts)
- [packages/ai/test/provider-package.test.ts](packages/ai/test/provider-package.test.ts)
- [packages/ai/test/provider/media-entrypoints.test.ts](packages/ai/test/provider/media-entrypoints.test.ts)
- [packages/core/src/aisdk-native.ts](packages/core/src/aisdk-native.ts)
- [packages/core/src/model-resolver.ts](packages/core/src/model-resolver.ts)
- [packages/core/src/model.ts](packages/core/src/model.ts)
- [packages/core/src/models-dev.ts](packages/core/src/models-dev.ts)
- [packages/core/src/models-dev/snapshot.txt](packages/core/src/models-dev/snapshot.txt)
- [packages/core/src/plugin/models-dev.ts](packages/core/src/plugin/models-dev.ts)
- [packages/core/src/plugin/provider.ts](packages/core/src/plugin/provider.ts)
- [packages/core/src/plugin/provider/amazon-bedrock.ts](packages/core/src/plugin/provider/amazon-bedrock.ts)
- [packages/core/src/plugin/provider/azure.ts](packages/core/src/plugin/provider/azure.ts)
- [packages/core/src/plugin/provider/cloudflare-ai-gateway.ts](packages/core/src/plugin/provider/cloudflare-ai-gateway.ts)
- [packages/core/src/plugin/provider/cloudflare-workers-ai.ts](packages/core/src/plugin/provider/cloudflare-workers-ai.ts)
- [packages/core/src/plugin/provider/google-vertex.ts](packages/core/src/plugin/provider/google-vertex.ts)
- [packages/core/src/plugin/provider/openai.ts](packages/core/src/plugin/provider/openai.ts)
- [packages/core/src/provider.ts](packages/core/src/provider.ts)
- [packages/core/src/variant.ts](packages/core/src/variant.ts)
- [packages/core/test/aisdk-native.test.ts](packages/core/test/aisdk-native.test.ts)
- [packages/core/test/catalog.test.ts](packages/core/test/catalog.test.ts)
- [packages/core/test/model-resolver.test.ts](packages/core/test/model-resolver.test.ts)
- [packages/core/test/models.test.ts](packages/core/test/models.test.ts)
- [packages/core/test/plugin/fixtures/models-dev.json](packages/core/test/plugin/fixtures/models-dev.json)
- [packages/core/test/plugin/models-dev.test.ts](packages/core/test/plugin/models-dev.test.ts)
- [packages/core/test/plugin/provider-amazon-bedrock.test.ts](packages/core/test/plugin/provider-amazon-bedrock.test.ts)
- [packages/core/test/plugin/provider-azure.test.ts](packages/core/test/plugin/provider-azure.test.ts)
- [packages/core/test/plugin/provider-cloudflare-ai-gateway.test.ts](packages/core/test/plugin/provider-cloudflare-ai-gateway.test.ts)
- [packages/core/test/plugin/provider-cloudflare-workers-ai.test.ts](packages/core/test/plugin/provider-cloudflare-workers-ai.test.ts)
- [packages/core/test/plugin/provider-gitlab.test.ts](packages/core/test/plugin/provider-gitlab.test.ts)
- [packages/core/test/plugin/provider-google-vertex.test.ts](packages/core/test/plugin/provider-google-vertex.test.ts)
- [packages/core/test/plugin/provider-openai.test.ts](packages/core/test/plugin/provider-openai.test.ts)
- [packages/core/test/provider.test.ts](packages/core/test/provider.test.ts)
- [packages/core/test/variant.test.ts](packages/core/test/variant.test.ts)

</details>



## Purpose and Scope
This page details the model catalog and resolution subsystem located within `packages/core`, explaining how OpenCode fetches, caches, normalizes, and resolves language models. It covers `models.dev` snapshot synchronization and decoding (`packages/core/src/models-dev.ts` [packages/core/src/models-dev.ts:1-153]()), built-in provider package mappings (`packages/core/src/provider.ts` [packages/core/src/provider.ts:1-107]()), AI SDK package specifier interception and native route mapping (`packages/core/src/aisdk-native.ts` [packages/core/src/aisdk-native.ts:1-111]()), the `ModelsDevPlugin` orchestration (`packages/core/src/plugin/models-dev.ts` [packages/core/src/plugin/models-dev.ts:33-82]()), the `ModelResolver` execution service (`packages/core/src/model-resolver.ts` [packages/core/src/model-resolver.ts:1-159]()), and parameter/reasoning variant generation (`packages/core/src/variant.ts` [packages/core/src/variant.ts:1-50]()).

---

## 1. models.dev Snapshot, Fetching & Normalization

The model catalog relies on a bundled fallback snapshot (`packages/core/src/models-dev/snapshot.txt` [packages/core/src/models-dev/snapshot.txt:1-1]()) combined with periodic runtime synchronization against `models.dev`. 

The `ModelsDev` module (`packages/core/src/models-dev.ts` [packages/core/src/models-dev.ts:1-153]()) defines Effect schemas for decoding untrusted JSON into strongly-typed structures (`SourceModel`, `SourceProvider`, `SourceCost`) [packages/core/src/models-dev.ts:41-126](). Unknown keys are safely ignored, and malformed model entries are skipped rather than causing failure during catalog boot [packages/core/src/models-dev.ts:22-23]().

```mermaid
graph TD
    SourceJSON["SourceJSON"] -->|"ModelsDev.normalize()" [packages/core/src/models-dev.ts:1-153]| SnapshotCollection["SnapshotCollection"]
    SnapshotCollection --> ProviderInfo["Provider.Info"]
    SnapshotCollection --> ModelInfo["Model.Info"]
    ModelInfo --> VariantResolver["Variant.resolve"]

    subgraph "NaturalLanguageSpace"
        NL1["Catalog Snapshot Sync"]
        NL2["Model Metadata Normalization"]
    end

    NL1 -.->|"implements"| SourceJSON
    NL2 -.->|"produces"| ModelInfo
```
*Sources: [packages/core/src/models-dev.ts:1-153](), [packages/core/src/models-dev/snapshot.txt:1-1](), [packages/core/test/models.test.ts:21-45]()*

---

## 2. AISDK Native Rewriting & Package Mapping

Generic Vercel AI SDK packages specified in user configuration (such as `@ai-sdk/openai`, `@ai-sdk/anthropic`, or `@ai-sdk/openai-compatible`) are intercepted and remapped to OpenCode native provider modules via `AISDKNative.rewrite()` (`packages/core/src/aisdk-native.ts` [packages/core/src/aisdk-native.ts:82-111]()).

This rewrite mechanism allows OpenCode to apply provider-specific options, custom request headers, specialized request bodies, and dedicated protocol adapters (e.g., mapping `@ai-sdk/openai` to `@opencode/ai/providers/openai`) [packages/core/src/aisdk-native.ts:113-134]().

```mermaid
graph TD
    RequestedSpecifier["RequestedSpecifier"] -->|"AISDKNative.rewrite()" [packages/core/src/aisdk-native.ts:82-111]| NativePackageRoute["NativePackageRoute"]
    NativePackageRoute --> ProviderOpenAI["@opencode/ai/providers/openai"]
    NativePackageRoute --> ProviderAnthropic["@opencode/ai/providers/anthropic"]
    NativePackageRoute --> ProviderCompatible["@opencode/ai/providers/openai-compatible"]

    subgraph "NaturalLanguageSpace"
        N1["Package Specifier Interception"]
        N2["Native Protocol Selection"]
    end

    N1 -.->|"executed by"| RequestedSpecifier
    N2 -.->|"maps to"| NativePackageRoute
```
*Sources: [packages/core/src/aisdk-native.ts:82-134](), [packages/core/test/aisdk-native.test.ts:1-30]()*

---

## 3. Catalog Service & Provider Integration

The `Provider` service registry (`packages/core/src/provider.ts` [packages/core/src/provider.ts:1-107]()) manages active provider endpoints, credential links, and built-in dynamic imports [packages/core/src/provider.ts:31-107](). 

The `ModelsDevPlugin` (`packages/core/src/plugin/models-dev.ts` [packages/core/src/plugin/models-dev.ts:33-82]()) acts as the lifecycle bridge, subscribing to refresh events from `ModelsDev.Service` [packages/core/src/plugin/models-dev.ts:72-75]() and updating both the integration credentials registry and the provider registry dynamically [packages/core/src/plugin/models-dev.ts:41-67]().

```mermaid
graph TD
    ModelsDevService["ModelsDev.Service"] -->|"ModelsDev.Event.Refreshed" [packages/core/src/plugin/models-dev.ts:72-75]| ModelsDevPlugin["ModelsDevPlugin"]
    ModelsDevPlugin -->|"integration.transform()" [packages/core/src/plugin/models-dev.ts:41-59]| IntegrationRegistry["IntegrationRegistry"]
    ModelsDevPlugin -->|"provider.transform()" [packages/core/src/plugin/models-dev.ts:60-67]| ProviderRegistry["ProviderRegistry"]

    subgraph "CodeEntitySpace"
        ModelsDevPlugin
        IntegrationRegistry
        ProviderRegistry
    end
```
*Sources: [packages/core/src/plugin/models-dev.ts:33-82](), [packages/core/src/provider.ts:31-107]()*

---

## 4. Model Resolver & Error Handling

The `ModelResolver` service (`packages/core/src/model-resolver.ts` [packages/core/src/model-resolver.ts:1-159]()) translates a catalog model and credentials into an executable `Resolved` structure. This structure contains a fully configured `LanguageModel`, selected capabilities, token budgeting limits, and pricing constraints [packages/core/src/model-resolver.ts:119-138]().

It defines structured Effect tagged errors to handle configuration and runtime initialization problems:
- `VariantUnavailableError` [packages/core/src/model-resolver.ts:24-35]()
- `UnsupportedPackageError` [packages/core/src/model-resolver.ts:37-48]()
- `ModelConfigurationError` [packages/core/src/model-resolver.ts:54-66]()
- `ModelInitializationError` [packages/core/src/model-resolver.ts:69-82]()
- `UnresolvedProviderVariablesError` [packages/core/src/model-resolver.ts:84-95]()
- `UnsupportedCompactionError` [packages/core/src/model-resolver.ts:97-108]()

*Sources: [packages/core/src/model-resolver.ts:24-138](), [packages/core/test/model-resolver.test.ts:66-123]()*

---

## 5. Variant System & Reasoning Overlays

The `Variant` module (`packages/core/src/variant.ts` [packages/core/src/variant.ts:1-50]()) computes request-local overlays for models based on model support declarations. `Variant.resolve()` inspects model capabilities and produces variants such as `low`, `medium`, `high`, `max`, or `thinking` without mutating the persistent model record [packages/core/src/model-resolver.ts:162-182]().

*Sources: [packages/core/src/model-resolver.ts:162-182](), [packages/core/src/variant.ts:1-50]()*

---

# Page: Server, Protocol & Clients

# Server, Protocol & Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/src/env.d.ts](packages/app/src/env.d.ts)
- [packages/cli/script/app-assets.ts](packages/cli/script/app-assets.ts)
- [packages/cli/script/build-node.ts](packages/cli/script/build-node.ts)
- [packages/cli/script/build.ts](packages/cli/script/build.ts)
- [packages/cli/script/catalog-smoke.ts](packages/cli/script/catalog-smoke.ts)
- [packages/cli/script/service-smoke.ts](packages/cli/script/service-smoke.ts)
- [packages/cli/src/app-archive.ts](packages/cli/src/app-archive.ts)
- [packages/cli/src/app-assets.ts](packages/cli/src/app-assets.ts)
- [packages/cli/src/commands/handlers/pair.ts](packages/cli/src/commands/handlers/pair.ts)
- [packages/cli/src/server-process.ts](packages/cli/src/server-process.ts)
- [packages/cli/src/services/remote-tunnel.ts](packages/cli/src/services/remote-tunnel.ts)
- [packages/cli/src/services/service-config.ts](packages/cli/src/services/service-config.ts)
- [packages/cli/src/services/service-registration.ts](packages/cli/src/services/service-registration.ts)
- [packages/cli/src/services/web-ui.ts](packages/cli/src/services/web-ui.ts)
- [packages/cli/src/virtual.d.ts](packages/cli/src/virtual.d.ts)
- [packages/cli/test/app-archive.test.ts](packages/cli/test/app-archive.test.ts)
- [packages/cli/test/service.test.ts](packages/cli/test/service.test.ts)
- [packages/cli/test/web-ui.test.ts](packages/cli/test/web-ui.test.ts)
- [packages/cli/vite.node.config.ts](packages/cli/vite.node.config.ts)
- [packages/client/src/effect/api/api.ts](packages/client/src/effect/api/api.ts)
- [packages/client/src/effect/generated/client.ts](packages/client/src/effect/generated/client.ts)
- [packages/client/src/promise/generated/client.ts](packages/client/src/promise/generated/client.ts)
- [packages/client/src/promise/generated/types.ts](packages/client/src/promise/generated/types.ts)
- [packages/client/src/solid/data.ts](packages/client/src/solid/data.ts)
- [packages/client/test/effect.test.ts](packages/client/test/effect.test.ts)
- [packages/client/test/promise.test.ts](packages/client/test/promise.test.ts)
- [packages/client/test/solid-data.test.ts](packages/client/test/solid-data.test.ts)
- [packages/client/test/solid-refresh.test.ts](packages/client/test/solid-refresh.test.ts)
- [packages/core/script/models-snapshot.ts](packages/core/script/models-snapshot.ts)
- [packages/core/script/update-models-snapshot.ts](packages/core/script/update-models-snapshot.ts)
- [packages/core/src/filesystem/watcher-binding.ts](packages/core/src/filesystem/watcher-binding.ts)
- [packages/core/src/session.ts](packages/core/src/session.ts)
- [packages/core/src/session/message-updater.ts](packages/core/src/session/message-updater.ts)
- [packages/core/src/session/projector.ts](packages/core/src/session/projector.ts)
- [packages/core/test/session-create.test.ts](packages/core/test/session-create.test.ts)
- [packages/core/test/session-projector.test.ts](packages/core/test/session-projector.test.ts)
- [packages/core/test/session-prompt.test.ts](packages/core/test/session-prompt.test.ts)
- [packages/protocol/openapi.json](packages/protocol/openapi.json)
- [packages/protocol/src/groups/session.ts](packages/protocol/src/groups/session.ts)
- [packages/protocol/test/event.test.ts](packages/protocol/test/event.test.ts)
- [packages/schema/src/event-manifest.ts](packages/schema/src/event-manifest.ts)
- [packages/schema/src/session-event.ts](packages/schema/src/session-event.ts)
- [packages/schema/src/session-message.ts](packages/schema/src/session-message.ts)
- [packages/schema/test/event-manifest.test.ts](packages/schema/test/event-manifest.test.ts)
- [packages/server/src/handlers/session.ts](packages/server/src/handlers/session.ts)
- [packages/server/src/options.ts](packages/server/src/options.ts)
- [packages/server/src/process.ts](packages/server/src/process.ts)
- [packages/server/src/routes.ts](packages/server/src/routes.ts)
- [packages/server/test/options.test.ts](packages/server/test/options.test.ts)
- [packages/server/test/process.test.ts](packages/server/test/process.test.ts)
- [script/native-arch.ts](script/native-arch.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of OpenCode's networking, API contract generation, and client SDK architecture. The server layer (`packages/server`) exposes an Effect-based `HttpApi` surface [packages/server/src/api.ts:1-12](), managing session lifecycles, filesystem operations, projects, plugins, and PTY terminals with Server-Sent Events (SSE) streaming. The protocol layer (`packages/protocol`) defines canonical Effect HTTP API groups and generates OpenAPI specifications (`openapi.json`) [packages/protocol/openapi.json:1-50]() used by code generation tools (`httpapi-codegen`) to produce type-safe client libraries in `packages/client` and public JavaScript SDKs in `packages/sdk`.

As a PARENT page, this document summarizes the top-level architecture. For detailed technical information, refer to the child pages:
- [packages/server](#4.1) — Server process lifecycle, routes and handlers, transport modes, and SSE event streaming.
- [Protocol & OpenAPI Contract](#4.2) — Effect HttpApi groups, openapi.json generation, and schema package canonical types.
- [Client Libraries & SDK](#4.3) — Effect and promise generated clients, solid reactive data stores, and public JavaScript SDKs.

Sources: [packages/server/src/api.ts:1-12](), [packages/protocol/openapi.json:1-50]()

---

## 4.1 packages/server

The `packages/server` package implements the core server process lifecycle, HTTP route handlers, and transport modes. It uses Effect's HTTP server capabilities to bind TCP sockets or provide in-process handlers. Route groups cover sessions, filesystem access, projects, plugins, integrations, and PTY terminals [packages/server/src/api.ts:12](). It also supports real-time event distribution via Server-Sent Events (SSE) [packages/client/src/effect/generated/client.ts:195-197]().

The server can be run in different modes, including `default`, `service`, and `stdio` [packages/cli/src/server-process.ts:23-23](). The `start` function [packages/server/src/process.ts:48-141]() initializes the HTTP server, sets up middleware like compression and CORS [packages/server/src/process.ts:74-76](), and boots the application context using `createRoutes` [packages/server/src/process.ts:99-105](). The `createRoutes` function [packages/server/src/routes.ts:85-97]() configures the server with various options, including database path, PTY settings, and file watcher enablement [packages/server/src/routes.ts:121-144]().

The `ServerOptions` schema [packages/server/src/options.ts:6-48]() defines the configurable parameters for the server, such as `hostname`, `port`, `password`, `cors`, and various feature flags for `database`, `pty`, `models`, `config`, `windows`, and `fs`.

For deep technical details on route handlers, middleware pipelines, and transport options, see [packages/server](#4.1).

Sources: [packages/server/src/api.ts:12](), [packages/client/src/effect/generated/client.ts:195-197](), [packages/cli/src/server-process.ts:23-23](), [packages/server/src/process.ts:48-141](), [packages/server/src/process.ts:74-76](), [packages/server/src/process.ts:99-105](), [packages/server/src/routes.ts:85-97](), [packages/server/src/routes.ts:121-144](), [packages/server/src/options.ts:6-48]()

---

## 4.2 Protocol & OpenAPI Contract

The `packages/protocol` package defines the canonical API surface using Effect `HttpApi` groups [packages/server/src/api.ts:1-12](). It acts as the single source of truth for request/response schemas, bridging the Effect core runtime with external consumers. The protocol definition compiles down to standard OpenAPI v3 specifications (`openapi.json`) [packages/protocol/openapi.json:1-10]() through code generation utilities (`httpapi-codegen`), ensuring strict type alignment across the stack alongside canonical types defined in the `schema` package.

The `openapi.json` file [packages/protocol/openapi.json:1-226]() details all available API endpoints, their parameters, and expected responses, including error types like `InvalidRequestError` and `UnauthorizedError`. For example, the `/api/info` endpoint [packages/protocol/openapi.json:9-49]() provides server identity and status, while `/api/pair` [packages/protocol/openapi.json:51-91]() and `/auth/connect/{code}` [packages/protocol/openapi.json:93-142]() handle client pairing. The `makeSessionGroup` function [packages/protocol/src/groups/session.ts:101-112]() defines the API endpoints related to session management, such as `session.list` [packages/protocol/src/groups/session.ts:103-120]() and `session.create` [packages/protocol/src/groups/session.ts:142-162]().

For details on API group definitions, event manifests, and openapi generation, see [Protocol & OpenAPI Contract](#4.2).

Sources: [packages/server/src/api.ts:1-12](), [packages/protocol/openapi.json:1-10](), [packages/protocol/openapi.json:1-226](), [packages/protocol/openapi.json:9-49](), [packages/protocol/openapi.json:51-91](), [packages/protocol/openapi.json:93-142](), [packages/protocol/src/groups/session.ts:101-112](), [packages/protocol/src/groups/session.ts:103-120](), [packages/protocol/src/groups/session.ts:142-162]()

---

## 4.3 Client Libraries & SDK

The `packages/client` package provides generated Effect-based and Promise-based clients (`packages/client/src/promise/generated/client.ts`, `packages/client/src/effect/generated/client.ts`) [packages/client/src/promise/generated/client.ts:1-252](), as well as reactive data stores for SolidJS frontends. It handles service discovery, connection probing, and automatic reconnection. Additionally, `packages/sdk` exposes public JavaScript SDK bindings for external integrations.

The generated client types, such as `ServerInfo`, `PairingCode`, and `SessionID`, are defined in `packages/client/src/promise/generated/types.ts` [packages/client/src/promise/generated/types.ts:3-43](). The `createData` function in `packages/client/src/solid/data.ts` [packages/client/src/solid/data.ts:64-81]() is responsible for initializing the Solid data layer, connecting to the `OpenCodeClient` and handling server events. This data layer manages the state of sessions, projects, and locations, including message history, pending actions, and permissions [packages/client/src/solid/data.ts:113-134]().

The `ServiceConfig` [packages/cli/src/services/service-config.ts:15-28]() in `packages/cli` manages the configuration for the background service, including `disabled`, `remote` access settings, `hostname`, `port`, `password`, `cors`, and `env` variables. This configuration is used by clients to discover and connect to the server. The `ServerConnection.resolve` function [packages/cli/src/services/server-connection.ts:23-57]() handles resolving the server endpoint, either by connecting to a specified `--server` [packages/cli/src/services/server-connection.ts:30-46]() or by managing a background service [packages/cli/src/services/server-connection.ts:51-56]().

For details on client generation, reactive stores, and SDK usage, see [Client Libraries & SDK](#4.3).

Sources: [packages/client/src/promise/generated/client.ts:1-252](), [packages/client/src/effect/generated/client.ts:1-5](), [packages/client/src/promise/generated/types.ts:3-43](), [packages/client/src/solid/data.ts:64-81](), [packages/client/src/solid/data.ts:113-134](), [packages/cli/src/services/service-config.ts:15-28](), [packages/cli/src/services/server-connection.ts:23-57](), [packages/cli/src/services/server-connection.ts:30-46](), [packages/cli/src/services/server-connection.ts:51-56]()

---

## Architecture and Entity Mapping

To bridge natural language concepts to the underlying codebase entities across the server, protocol, and client tiers, the following diagrams illustrate the relationship between architectural components and their corresponding code symbols.

### Server Protocol and Client Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Server Process & Lifecycle"]
        B["HTTP Route Handlers"]
        C["Protocol & OpenAPI Contract"]
        D["Generated Effect Client"]
        E["Generated Promise Client"]
        F["Solid Reactive Data Store"]
    end

    subgraph "Code Entity Space"
        ServerProcessModule["packages/server/src/process.ts"]
        ServerRoutesModule["packages/server/src/routes.ts"]
        ApiDefinitions["packages/server/src/api.ts"]
        OpenApiSpec["packages/protocol/openapi.json"]
        EffectClientGen["packages/client/src/effect/generated/client.ts"]
        PromiseClientGen["packages/client/src/promise/generated/client.ts"]
        ClientTypes["packages/client/src/promise/generated/types.ts"]
        SolidData["packages/client/src/solid/data.ts"]
    end

    A --> ServerProcessModule
    B --> ServerRoutesModule
    C --> ApiDefinitions
    C --> OpenApiSpec
    D --> EffectClientGen
    E --> PromiseClientGen
    E --> ClientTypes
    F --> SolidData

    ServerProcessModule -- "Uses createRoutes" --> ServerRoutesModule
    ServerRoutesModule -- "Defines" --> ApiDefinitions
    ApiDefinitions -- "Generates" --> OpenApiSpec
    OpenApiSpec -- "Used by httpapi-codegen to generate" --> EffectClientGen
    OpenApiSpec -- "Used by httpapi-codegen to generate" --> PromiseClientGen
    PromiseClientGen -- "Uses" --> ClientTypes
    SolidData -- "Consumes" --> EffectClientGen
    SolidData -- "Consumes" --> PromiseClientGen
```
Sources: [packages/server/src/process.ts:1-244](), [packages/server/src/routes.ts:1-198](), [packages/server/src/api.ts:1-12](), [packages/protocol/openapi.json:1-15](), [packages/client/src/effect/generated/client.ts:1-10](), [packages/client/src/promise/generated/client.ts:1-2345](), [packages/client/src/promise/generated/types.ts:1-4493](), [packages/client/src/solid/data.ts:1-2024]()

### Server Lifecycle and Configuration
```mermaid
graph TD
    subgraph "CLI"
        CliServerProcess["packages/cli/src/server-process.ts"]
        CliServiceConfig["packages/cli/src/services/service-config.ts"]
        CliServerConnection["packages/cli/src/services/server-connection.ts"]
        CliPairHandler["packages/cli/src/commands/handlers/pair.ts"]
    end

    subgraph "Server"
        ServerProcess["packages/server/src/process.ts::start"]
        ServerOptions["packages/server/src/options.ts::ServerOptions"]
        ServerRoutes["packages/server/src/routes.ts::createRoutes"]
        ServerAuth["packages/server/src/auth.ts::ServerAuth"]
    end

    CliServerProcess -- "Calls start with" --> ServerOptions
    CliServerProcess -- "Calls start" --> ServerProcess
    CliServiceConfig -- "Provides" --> ServerOptions
    CliServerConnection -- "Resolves endpoint using" --> CliServiceConfig
    CliServerConnection -- "Manages" --> ServerProcess
    CliPairHandler -- "Uses" --> CliServiceConfig
    CliPairHandler -- "Uses" --> CliServerConnection
    CliPairHandler -- "Interacts with" --> ServerAuth

    ServerProcess -- "Uses" --> ServerRoutes
    ServerRoutes -- "Configures with" --> ServerOptions
    ServerRoutes -- "Uses" --> ServerAuth
```
Sources: [packages/cli/src/server-process.ts:1-246](), [packages/cli/src/services/service-config.ts:1-363](), [packages/cli/src/services/server-connection.ts:1-109](), [packages/cli/src/commands/handlers/pair.ts:1-159](), [packages/server/src/process.ts:1-244](), [packages/server/src/options.ts:1-48](), [packages/server/src/routes.ts:1-198](), [packages/server/src/auth.ts:1-66]()

---

# Page: packages/server

# packages/server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/src/env.d.ts](packages/app/src/env.d.ts)
- [packages/cli/script/app-assets.ts](packages/cli/script/app-assets.ts)
- [packages/cli/script/build-node.ts](packages/cli/script/build-node.ts)
- [packages/cli/script/build.ts](packages/cli/script/build.ts)
- [packages/cli/script/catalog-smoke.ts](packages/cli/script/catalog-smoke.ts)
- [packages/cli/script/service-smoke.ts](packages/cli/script/service-smoke.ts)
- [packages/cli/src/app-archive.ts](packages/cli/src/app-archive.ts)
- [packages/cli/src/app-assets.ts](packages/cli/src/app-assets.ts)
- [packages/cli/src/commands/handlers/pair.ts](packages/cli/src/commands/handlers/pair.ts)
- [packages/cli/src/server-process.ts](packages/cli/src/server-process.ts)
- [packages/cli/src/services/remote-tunnel.ts](packages/cli/src/services/remote-tunnel.ts)
- [packages/cli/src/services/service-config.ts](packages/cli/src/services/service-config.ts)
- [packages/cli/src/services/service-registration.ts](packages/cli/src/services/service-registration.ts)
- [packages/cli/src/services/web-ui.ts](packages/cli/src/services/web-ui.ts)
- [packages/cli/src/virtual.d.ts](packages/cli/src/virtual.d.ts)
- [packages/cli/test/app-archive.test.ts](packages/cli/test/app-archive.test.ts)
- [packages/cli/test/service.test.ts](packages/cli/test/service.test.ts)
- [packages/cli/test/web-ui.test.ts](packages/cli/test/web-ui.test.ts)
- [packages/cli/vite.node.config.ts](packages/cli/vite.node.config.ts)
- [packages/core/script/models-snapshot.ts](packages/core/script/models-snapshot.ts)
- [packages/core/script/update-models-snapshot.ts](packages/core/script/update-models-snapshot.ts)
- [packages/core/src/effect/app-node-builder.ts](packages/core/src/effect/app-node-builder.ts)
- [packages/core/src/filesystem/watcher-binding.ts](packages/core/src/filesystem/watcher-binding.ts)
- [packages/core/src/form.ts](packages/core/src/form.ts)
- [packages/core/src/instance/service.ts](packages/core/src/instance/service.ts)
- [packages/core/src/plugin/fork-notice.ts](packages/core/src/plugin/fork-notice.ts)
- [packages/core/test/form.test.ts](packages/core/test/form.test.ts)
- [packages/protocol/src/groups/form.ts](packages/protocol/src/groups/form.ts)
- [packages/protocol/src/groups/permission.ts](packages/protocol/src/groups/permission.ts)
- [packages/schema/src/form.ts](packages/schema/src/form.ts)
- [packages/sdk/README.md](packages/sdk/README.md)
- [packages/sdk/src/effect/opencode.ts](packages/sdk/src/effect/opencode.ts)
- [packages/sdk/src/effect/workerd.ts](packages/sdk/src/effect/workerd.ts)
- [packages/sdk/src/internal/host.ts](packages/sdk/src/internal/host.ts)
- [packages/sdk/src/internal/instances.ts](packages/sdk/src/internal/instances.ts)
- [packages/sdk/src/opencode.ts](packages/sdk/src/opencode.ts)
- [packages/sdk/src/promise.ts](packages/sdk/src/promise.ts)
- [packages/sdk/src/workerd.ts](packages/sdk/src/workerd.ts)
- [packages/sdk/test/instances-effect.test.ts](packages/sdk/test/instances-effect.test.ts)
- [packages/sdk/test/instances.test.ts](packages/sdk/test/instances.test.ts)
- [packages/sdk/test/transport.test.ts](packages/sdk/test/transport.test.ts)
- [packages/server/src/handlers/form.ts](packages/server/src/handlers/form.ts)
- [packages/server/src/handlers/permission.ts](packages/server/src/handlers/permission.ts)
- [packages/server/src/middleware/form-location.ts](packages/server/src/middleware/form-location.ts)
- [packages/server/src/middleware/session-location.ts](packages/server/src/middleware/session-location.ts)
- [packages/server/src/options.ts](packages/server/src/options.ts)
- [packages/server/src/process.ts](packages/server/src/process.ts)
- [packages/server/src/routes.ts](packages/server/src/routes.ts)
- [packages/server/test/fetch.test.ts](packages/server/test/fetch.test.ts)
- [packages/server/test/options.test.ts](packages/server/test/options.test.ts)
- [packages/server/test/process.test.ts](packages/server/test/process.test.ts)
- [packages/server/test/session-form.test.ts](packages/server/test/session-form.test.ts)
- [script/native-arch.ts](script/native-arch.ts)
- [services/site/src/docs/content/plugins.mdx](services/site/src/docs/content/plugins.mdx)

</details>



## Purpose and Scope

`packages/server` implements the HTTP server daemon, Effect HTTP API routes, middleware, and request handlers for OpenCode. It manages the server process lifecycle, configures transport modes (standalone, background service, or `stdio`), builds the Effect dependency graph for core services (database, bus, sessions, filesystem, projects), and streams real-time events via Server-Sent Events (SSE).

Sources: `packages/server/src/routes.ts:95-120`(), `packages/server/src/options.ts:7-55`()

---

## Server Process Lifecycle & Initialization

The server process is launched either via the CLI `serve` command or embedded within GUI desktop apps. The entry point for starting the server process and managing its lifecycle is defined in `packages/cli/src/server-process.ts:33-46`() and `packages/server/src/process.ts:50-149`().

When invoked, the process follows this sequence:
1. Reads configuration and determines transport parameters (hostname, port, password) [`packages/cli/src/server-process.ts:70-96`]().
2. Checks for incumbent service instances using `Service.incumbent` [`packages/cli/src/server-process.ts:74-78`]().
3. Dynamically imports the server implementation from `@opencode/server/process` [`packages/cli/src/server-process.ts:84`]().
4. Compiles and runs the Effect application graph configured via `ServerOptions` [`packages/server/src/options.ts:7-55`]() and `createRoutes` [`packages/server/src/routes.ts:95-108`]().
5. Exposes lifecycle hooks and handles graceful shutdown procedures through process scope management [`packages/server/src/process.ts:83-98`]().

Title: Server Process Initialization Sequence
```mermaid
graph TD
    A["ServerProcess_run"] --> B["ServerProcess_processEffect"]
    B --> C["ServiceConfig_read"]
    C --> D["import_opencode_server_process"]
    D --> E["ServerRoutes_createRoutes"]
    E --> F["AppNodeBuilder_build"]
    F --> G["HttpServer_serve"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
Sources: `packages/cli/src/server-process.ts:33-154`(), `packages/server/src/process.ts:50-149`(), `packages/server/src/routes.ts:95-165`()

---

## Options and Transport Modes

The server supports multiple runtime transport modes controlled through CLI flags and configuration structures (`ServerOptions`) defined in `packages/server/src/options.ts:7-55`():
- **`default` (Standalone)**: Runs a private foreground server instance.
- **`service` (Background Service)**: Runs as a managed background daemon, registering its listening endpoint and reading service configurations via `ServiceConfig` [`packages/cli/src/services/service-config.ts:15-28`]().
- **`stdio`**: Communicates over standard input/output streams, clearing sensitive credentials from inherited tool environments [`packages/cli/src/server-process.ts:87-90`]().

Title: Transport Mode Resolution and Server Options
```mermaid
graph TD
    subgraph "CLI Server Process"
      ModeService["mode_service"] --> SC["ServiceConfig_options"]
      ModeStdio["mode_stdio"] --> Opts["ServerOptions"]
      ModeDefault["mode_default"] --> Opts
      SC --> Opts
    end

    subgraph "Server Package"
      Opts --> SO["ServerOptions_Schema"]
      SO --> MakeRoutes["createRoutes_options"]
    end

    style ModeService fill:none,stroke:#000,stroke-width:2px
    style ModeStdio fill:none,stroke:#000,stroke-width:2px
    style ModeDefault fill:none,stroke:#000,stroke-width:2px
    style SC fill:none,stroke:#000,stroke-width:2px
    style Opts fill:none,stroke:#000,stroke-width:2px
    style SO fill:none,stroke:#000,stroke-width:2px
    style MakeRoutes fill:none,stroke:#000,stroke-width:2px
```
Sources: `packages/cli/src/server-process.ts:23-30`(), `packages/server/src/options.ts:7-55`(), `packages/cli/src/services/service-config.ts:15-28`()

---

## Routes, API Grouping and Middleware

Routing is defined via Effect `HttpApiBuilder` and `HttpRouter` groups. `createRoutes` (`packages/server/src/routes.ts:95-108`) builds the core application service layer graph, injecting requirements such as `Database.node`, `Bus.node`, `Project.node`, `Session.node`, `FileSystemSearch.node`, and `PersistentPty.node` [`packages/server/src/routes.ts:57-92`]().

Middleware layers applied to the route handlers include:
- **`ServerAuth`**: Enforces password or token-based authentication [`packages/server/src/routes.ts:45`]().
- **`authorizationLayer`**: Validates request permissions [`packages/server/src/routes.ts:48`]().
- **`schemaErrorLayer`**: Standardizes decoding and validation error responses [`packages/server/src/routes.ts:49`]().
- **`formLocationLayer` / `sessionLocationLayer`**: Resolves execution context based on project locations or session IDs [`packages/server/src/routes.ts:52-53`]().

Title: Route Middleware and Service Injection Pipeline
```mermaid
graph TD
    Req["IncomingHTTPRequest"] --> Router["HttpRouter_HttpRouter"]
    Router --> Auth["ServerAuth_and_authorizationLayer"]
    Auth --> Loc["formLocationLayer_sessionLocationLayer"]
    Loc --> Handlers["API_Handlers_session_fs_project_pty"]
    Handlers --> Core["AppNodeBuilder_build_applicationServiceNodes"]

    style Req fill:none,stroke:#000,stroke-width:2px
    style Router fill:none,stroke:#000,stroke-width:2px
    style Auth fill:none,stroke:#000,stroke-width:2px
    style Loc fill:none,stroke:#000,stroke-width:2px
    style Handlers fill:none,stroke:#000,stroke-width:2px
    style Core fill:none,stroke:#000,stroke-width:2px
```
Sources: `packages/server/src/routes.ts:41-93`(), `packages/server/src/routes.ts:95-163`()

---

## Handlers and Domain Integrations

The server maps protocol operations to concrete core service implementations across several domain handlers:
- **Session Handlers**: Manage conversation lifecycles, message submission, inbox queues, and state projects.
- **Filesystem Handlers**: Expose file read, write, list, glob, and grep operations backed by `FileSystem.Service` and ripgrep search integration.
- **Project Handlers**: Handle workspace resolution, project discovery, activity tracking, and recency sorting via `Project.Service`.
- **Plugin & Integration Handlers**: Handle loading of npm/local plugins and credential/OAuth integrations. The plugin supervisor manages the lifecycle of plugins, including resolving, loading, and activating them based on configuration.
- **PTY Handlers**: Manage interactive terminal processes and persistent terminal tickets via `PersistentPty` and `PtyTicket`.

Sources: `packages/server/src/routes.ts:1-40`(), `packages/server/test/fetch.test.ts:22-72`()

---

## SSE Event Streaming

Real-time client synchronization relies on Server-Sent Events (SSE) powered by the core event bus (`Bus.Service`) [`packages/server/src/routes.ts:63`()]. Domain events (such as session updates, project changes, and installation notifications) are published to the bus and streamed to connected HTTP clients over long-lived SSE connections, allowing UI clients to maintain reactive state synchronicity without polling.

Sources: `packages/server/src/routes.ts:63`(), `packages/server/test/process.test.ts:93-112`()

---

# Page: Protocol & OpenAPI Contract

# Protocol & OpenAPI Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/client/script/build.ts](packages/client/script/build.ts)
- [packages/client/src/contract.ts](packages/client/src/contract.ts)
- [packages/client/src/effect/api/api.ts](packages/client/src/effect/api/api.ts)
- [packages/client/src/effect/generated/client.ts](packages/client/src/effect/generated/client.ts)
- [packages/client/src/promise/generated/client.ts](packages/client/src/promise/generated/client.ts)
- [packages/client/src/promise/generated/types.ts](packages/client/src/promise/generated/types.ts)
- [packages/client/src/solid/data.ts](packages/client/src/solid/data.ts)
- [packages/client/test/contract-identity.test.ts](packages/client/test/contract-identity.test.ts)
- [packages/client/test/effect.test.ts](packages/client/test/effect.test.ts)
- [packages/client/test/promise.test.ts](packages/client/test/promise.test.ts)
- [packages/client/test/solid-data.test.ts](packages/client/test/solid-data.test.ts)
- [packages/client/test/solid-refresh.test.ts](packages/client/test/solid-refresh.test.ts)
- [packages/core/src/session.ts](packages/core/src/session.ts)
- [packages/core/src/session/message-updater.ts](packages/core/src/session/message-updater.ts)
- [packages/core/src/session/projector.ts](packages/core/src/session/projector.ts)
- [packages/core/test/session-create.test.ts](packages/core/test/session-create.test.ts)
- [packages/core/test/session-projector.test.ts](packages/core/test/session-projector.test.ts)
- [packages/core/test/session-prompt.test.ts](packages/core/test/session-prompt.test.ts)
- [packages/http-recorder/src/cassette/model.ts](packages/http-recorder/src/cassette/model.ts)
- [packages/http-recorder/src/http/model.ts](packages/http-recorder/src/http/model.ts)
- [packages/httpapi-codegen/README.md](packages/httpapi-codegen/README.md)
- [packages/httpapi-codegen/src/index.ts](packages/httpapi-codegen/src/index.ts)
- [packages/httpapi-codegen/test/fixture.ts](packages/httpapi-codegen/test/fixture.ts)
- [packages/httpapi-codegen/test/generate.test.ts](packages/httpapi-codegen/test/generate.test.ts)
- [packages/httpapi-codegen/test/generated-consumer.ts](packages/httpapi-codegen/test/generated-consumer.ts)
- [packages/httpapi-codegen/test/generated/client-error.ts](packages/httpapi-codegen/test/generated/client-error.ts)
- [packages/httpapi-codegen/test/generated/client.ts](packages/httpapi-codegen/test/generated/client.ts)
- [packages/httpapi-codegen/test/generated/event.ts](packages/httpapi-codegen/test/generated/event.ts)
- [packages/httpapi-codegen/test/generated/session.ts](packages/httpapi-codegen/test/generated/session.ts)
- [packages/httpapi-codegen/test/generated/system.ts](packages/httpapi-codegen/test/generated/system.ts)
- [packages/httpapi-codegen/test/write.test.ts](packages/httpapi-codegen/test/write.test.ts)
- [packages/merman/src/gantt/drawing.ts](packages/merman/src/gantt/drawing.ts)
- [packages/protocol/openapi.json](packages/protocol/openapi.json)
- [packages/protocol/src/groups/session.ts](packages/protocol/src/groups/session.ts)
- [packages/protocol/test/event.test.ts](packages/protocol/test/event.test.ts)
- [packages/schema/src/event-manifest.ts](packages/schema/src/event-manifest.ts)
- [packages/schema/src/session-event.ts](packages/schema/src/session-event.ts)
- [packages/schema/src/session-message.ts](packages/schema/src/session-message.ts)
- [packages/schema/test/event-manifest.test.ts](packages/schema/test/event-manifest.test.ts)
- [packages/server/src/handlers/session.ts](packages/server/src/handlers/session.ts)

</details>



## Purpose and Scope
This document covers the technical architecture of OpenCode's v2 protocol contract layer, focusing on `packages/protocol` Effect HttpApi groups, OpenAPI v3.1 specification generation, `packages/httpapi-codegen` tooling, the canonical data models in `packages/schema`, and event manifests used for real-time synchronization.

Sources:
- [packages/protocol/openapi.json:1-7]()
- [packages/protocol/src/groups/session.ts:1-40]()

---

## 1. Canonical Types & Schema Package (`packages/schema`)
OpenCode adopts a schema-first paradigm where all domain data structures are defined using **Effect Schema**. These models serve as the single source of truth for runtime validation, serialization, and compile-time static types across both core and protocol packages.

Key aspects of canonical type definitions include:
- **Branded Identifiers**: Strongly typed IDs such as `SessionID`, `SessionMessageID`, `AgentID`, and `ProjectID` prevent accidental mixing of distinct entity references [packages/client/src/promise/generated/types.ts:17-20]().
- **Discriminated Unions**: Complex state representations (e.g., `ProviderCompaction`, `PluginSource`, `IntegrationAttemptStatus`) are modeled as discriminated unions [packages/client/src/promise/generated/types.ts:24-24](), [packages/client/src/promise/generated/types.ts:39-43](), [packages/client/src/promise/generated/types.ts:180-180]().
- **Protocol Interop**: Effect Schema handles decoding from HTTP query parameters (e.g., string-to-number or cursor decoding) and encoding back to wire formats [packages/protocol/src/groups/session.ts:101-106](), [packages/protocol/src/groups/session.ts:112-118]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Canonical Domain"
        Schema["packages/schema"]
        SessionInfo["Session.Info [packages/protocol/src/groups/session.ts:47-50]"]
        SessionInboxInfo["Session.Inbox.Info [packages/protocol/src/groups/session.ts:67-72]"]
        ServerInfo["ServerInfo [packages/client/src/promise/generated/types.ts:3-10]"]
    end

    subgraph "CodeEntitySpace: Protocol & Handlers"
        SessionHttpApiGroup["server.session [packages/protocol/src/groups/session.ts:126-127]"]
        ServerHttpApiGroup["server [packages/protocol/openapi.json:11-12]"]
        SessionHandler["SessionHandler [packages/server/src/handlers/session.ts:1-40]"]
        ClientApi["ClientApi [packages/client/src/effect/api/api.ts:67-71]"]
    end

    Schema --> SessionInfo
    Schema --> SessionInboxInfo
    Schema --> ServerInfo
    SessionInfo --> SessionHttpApiGroup
    SessionInboxInfo --> SessionHttpApiGroup
    ServerInfo --> ServerHttpApiGroup
    SessionHttpApiGroup -. "Implemented by" .-> SessionHandler
    SessionHttpApiGroup -. "Generated via codegen" .-> ClientApi
    ServerHttpApiGroup -. "Generated via codegen" .-> ClientApi
```

Sources:
- [packages/client/src/promise/generated/types.ts:3-10]()
- [packages/client/src/promise/generated/types.ts:17-20]()
- [packages/client/src/promise/generated/types.ts:24-24]()
- [packages/client/src/promise/generated/types.ts:39-43]()
- [packages/client/src/promise/generated/types.ts:180-180]()
- [packages/protocol/src/groups/session.ts:47-50]()
- [packages/protocol/src/groups/session.ts:67-72]()
- [packages/protocol/src/groups/session.ts:101-106]()
- [packages/protocol/src/groups/session.ts:112-118]()
- [packages/protocol/src/groups/session.ts:126-127]()
- [packages/protocol/openapi.json:11-12]()
- [packages/server/src/handlers/session.ts:1-40]()
- [packages/client/src/effect/api/api.ts:67-71]()

---

## 2. Effect HttpApi Groups (`packages/protocol`)
The `packages/protocol` package defines the complete RESTful and streaming API surface using **Effect HttpApi**. Endpoints are assembled into functional groups (e.g., `server.session`, `server`, `location`, `plugin`).

### Session Group Endpoint Definition
The `server.session` group (`makeSessionGroup`) defines endpoints for listing, creating, importing, exporting, and operating on agent sessions [packages/protocol/src/groups/session.ts:122-125](). Each endpoint specifies query parameter decoding, request payload schemas, and union response types with explicit error channel declarations. For example, the `session.list` endpoint defines its query parameters using `SessionsQuery` and its success response structure including `PublicSessionInfo` and cursor details [packages/protocol/src/groups/session.ts:128-145](). Server handlers map these endpoints to core services inside `packages/server`.

Sources:
- [packages/protocol/src/groups/session.ts:122-125]()
- [packages/protocol/src/groups/session.ts:128-145]()
- [packages/server/src/handlers/session.ts:1-40]()

---

## 3. OpenAPI Contract & Code Generation (`packages/httpapi-codegen`)
OpenCode avoids manual REST client maintenance by automatically generating both OpenAPI specifications and strongly typed clients directly from the Effect HttpApi definition.

### Generation Pipeline
1. **OpenAPI Spec Emission**: The server compiles the `HttpApi` definitions into an OpenAPI 3.1 contract (`openapi.json`) [packages/protocol/openapi.json:1-7](). This file contains detailed paths, parameters, responses, and schema definitions for all exposed API endpoints [packages/protocol/openapi.json:8-49]().
2. **Client Codegen (`httpapi-codegen`)**: A custom codegen tool consumes `openapi.json` to produce dual client implementations tested via integration suites [packages/client/test/promise.test.ts:4-40]():
   - **Effect Client**: Strongly typed Effect-based API stubs (`packages/client/src/effect/generated/client.ts`) [packages/client/src/effect/generated/client.ts:1-6](). These clients import types from `@opencode/schema` and define operations as `Effect` computations [packages/client/src/effect/api/api.ts:1-46]().
   - **Promise/Async Client**: Standard JavaScript/TypeScript promise-based wrappers (`packages/client/src/promise/generated/client.ts`) [packages/client/src/promise/generated/client.ts:1-236](). These provide a more traditional async/await interface.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Protocol Contract"
        HttpApiDefinitions["Effect HttpApi Definitions packages/protocol"]
        OpenApiJson["openapi.json OpenAPI 3.1 packages/protocol/openapi.json:1-7"]
    end

    subgraph "CodeEntitySpace: Codegen & Clients"
        CodegenTool["packages/httpapi-codegen"]
        EffectClientTypes["packages/client/src/effect/api/api.ts"]
        EffectClientImpl["packages/client/src/effect/generated/client.ts"]
        PromiseClientTypes["packages/client/src/promise/generated/types.ts"]
        PromiseClientImpl["packages/client/src/promise/generated/client.ts"]
    end

    HttpApiDefinitions --> OpenApiJson
    OpenApiJson --> CodegenTool
    CodegenTool --> EffectClientTypes
    CodegenTool --> EffectClientImpl
    CodegenTool --> PromiseClientTypes
    CodegenTool --> PromiseClientImpl
```

Sources:
- [packages/protocol/openapi.json:1-7]()
- [packages/protocol/openapi.json:8-49]()
- [packages/client/src/effect/api/api.ts:1-46]()
- [packages/client/src/effect/generated/client.ts:1-6]()
- [packages/client/src/promise/generated/client.ts:1-236]()
- [packages/client/src/promise/generated/types.ts:1-227]()
- [packages/client/test/promise.test.ts:4-40]()

---

## 4. Event Manifest & Real-Time Streaming
In addition to REST endpoints, the protocol defines real-time event streams via Server-Sent Events (SSE) and durable session logs.

- **Durable Event Log**: The `session.log` method allows clients to subscribe to a stream of `SessionEvent.DurableEvent`s. It replays durable events from the event store past an exclusive sequence cursor (`after`), emits a `Bus.Synced` marker upon catching up, and switches to live follow mode [packages/core/src/session.ts:165-172](), [packages/core/test/session-create.test.ts:115-119]().
- **Event Manifest**: All session-level, tool, and system events adhere to strict schema structures for reliable consumption by TUI and GUI clients. This is verified via unit tests (`packages/schema/test/event-manifest.test.ts`). The `OpenCodeEvent` type in the client library aggregates all possible event types for a unified event handling mechanism [packages/client/src/effect/api/api.ts:38-38]().

Sources:
- [packages/core/src/session.ts:165-172]()
- [packages/core/test/session-create.test.ts:115-119]()
- [packages/client/src/effect/api/api.ts:38-38]()

---

# Page: Client Libraries & SDK

# Client Libraries & SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/client/src/effect/api/api.ts](packages/client/src/effect/api/api.ts)
- [packages/client/src/effect/generated/client.ts](packages/client/src/effect/generated/client.ts)
- [packages/client/src/effect/service.ts](packages/client/src/effect/service.ts)
- [packages/client/src/promise/generated/client.ts](packages/client/src/promise/generated/client.ts)
- [packages/client/src/promise/generated/types.ts](packages/client/src/promise/generated/types.ts)
- [packages/client/src/promise/service.ts](packages/client/src/promise/service.ts)
- [packages/client/src/service-contender.ts](packages/client/src/service-contender.ts)
- [packages/client/src/service-probe.ts](packages/client/src/service-probe.ts)
- [packages/client/src/service-timing.ts](packages/client/src/service-timing.ts)
- [packages/client/src/service.ts](packages/client/src/service.ts)
- [packages/client/src/solid/data.ts](packages/client/src/solid/data.ts)
- [packages/client/test/effect.test.ts](packages/client/test/effect.test.ts)
- [packages/client/test/fixture/service-fixture.ts](packages/client/test/fixture/service-fixture.ts)
- [packages/client/test/fixture/service-timing.ts](packages/client/test/fixture/service-timing.ts)
- [packages/client/test/fixture/service.ts](packages/client/test/fixture/service.ts)
- [packages/client/test/promise-service.test.ts](packages/client/test/promise-service.test.ts)
- [packages/client/test/promise.test.ts](packages/client/test/promise.test.ts)
- [packages/client/test/service-contender-pool.test.ts](packages/client/test/service-contender-pool.test.ts)
- [packages/client/test/service-decision.test.ts](packages/client/test/service-decision.test.ts)
- [packages/client/test/service-reconnect.test.ts](packages/client/test/service-reconnect.test.ts)
- [packages/client/test/service.test.ts](packages/client/test/service.test.ts)
- [packages/client/test/solid-data.test.ts](packages/client/test/solid-data.test.ts)
- [packages/client/test/solid-refresh.test.ts](packages/client/test/solid-refresh.test.ts)
- [packages/core/src/effect/app-node-builder.ts](packages/core/src/effect/app-node-builder.ts)
- [packages/core/src/form.ts](packages/core/src/form.ts)
- [packages/core/src/instance/service.ts](packages/core/src/instance/service.ts)
- [packages/core/src/plugin/fork-notice.ts](packages/core/src/plugin/fork-notice.ts)
- [packages/core/src/session.ts](packages/core/src/session.ts)
- [packages/core/src/session/message-updater.ts](packages/core/src/session/message-updater.ts)
- [packages/core/src/session/projector.ts](packages/core/src/session/projector.ts)
- [packages/core/test/form.test.ts](packages/core/test/form.test.ts)
- [packages/core/test/session-create.test.ts](packages/core/test/session-create.test.ts)
- [packages/core/test/session-projector.test.ts](packages/core/test/session-projector.test.ts)
- [packages/core/test/session-prompt.test.ts](packages/core/test/session-prompt.test.ts)
- [packages/desktop/src/main/files/apps.ts](packages/desktop/src/main/files/apps.ts)
- [packages/protocol/openapi.json](packages/protocol/openapi.json)
- [packages/protocol/src/groups/form.ts](packages/protocol/src/groups/form.ts)
- [packages/protocol/src/groups/permission.ts](packages/protocol/src/groups/permission.ts)
- [packages/protocol/src/groups/session.ts](packages/protocol/src/groups/session.ts)
- [packages/protocol/test/event.test.ts](packages/protocol/test/event.test.ts)
- [packages/schema/src/event-manifest.ts](packages/schema/src/event-manifest.ts)
- [packages/schema/src/form.ts](packages/schema/src/form.ts)
- [packages/schema/src/session-event.ts](packages/schema/src/session-event.ts)
- [packages/schema/src/session-message.ts](packages/schema/src/session-message.ts)
- [packages/schema/test/event-manifest.test.ts](packages/schema/test/event-manifest.test.ts)
- [packages/sdk/README.md](packages/sdk/README.md)
- [packages/sdk/src/effect/opencode.ts](packages/sdk/src/effect/opencode.ts)
- [packages/sdk/src/effect/workerd.ts](packages/sdk/src/effect/workerd.ts)
- [packages/sdk/src/internal/host.ts](packages/sdk/src/internal/host.ts)
- [packages/sdk/src/internal/instances.ts](packages/sdk/src/internal/instances.ts)
- [packages/sdk/src/opencode.ts](packages/sdk/src/opencode.ts)
- [packages/sdk/src/promise.ts](packages/sdk/src/promise.ts)
- [packages/sdk/src/workerd.ts](packages/sdk/src/workerd.ts)
- [packages/sdk/test/instances-effect.test.ts](packages/sdk/test/instances-effect.test.ts)
- [packages/sdk/test/instances.test.ts](packages/sdk/test/instances.test.ts)
- [packages/sdk/test/transport.test.ts](packages/sdk/test/transport.test.ts)
- [packages/server/src/handlers/form.ts](packages/server/src/handlers/form.ts)
- [packages/server/src/handlers/permission.ts](packages/server/src/handlers/permission.ts)
- [packages/server/src/handlers/session.ts](packages/server/src/handlers/session.ts)
- [packages/server/src/middleware/form-location.ts](packages/server/src/middleware/form-location.ts)
- [packages/server/src/middleware/session-location.ts](packages/server/src/middleware/session-location.ts)
- [packages/server/test/fetch.test.ts](packages/server/test/fetch.test.ts)
- [packages/server/test/session-form.test.ts](packages/server/test/session-form.test.ts)
- [services/site/src/docs/content/plugins.mdx](services/site/src/docs/content/plugins.mdx)

</details>



The `packages/client` and `packages/sdk` packages provide client-side communication layers, generated API clients, service lifecycle management, and reactive stores for OpenCode. `packages/client` powers internal UI clients, the TUI, and the desktop app via Effect and Promise bindings, while `packages/sdk` exposes the public JavaScript/TypeScript SDK (`@opencode-ai/sdk`) for external integrations.

---

## 1. Generated Clients (`packages/client`)

The OpenCode protocol contract defined in `packages/protocol` is compiled into fully typed client interfaces using `@opencode/httpapi-codegen`. Two primary client flavors are generated: an **Effect-based client** leveraging Effect `Effect`, `Stream`, and `Schema`, and a **Promise-based client** standardizing on asynchronous functions and standard JavaScript promises.

### Effect Client vs. Promise Client

- **Effect Client (`packages/client/src/effect/generated/client.ts`)**: Integrates natively with the Effect runtime. Operations return `Effect.Effect<Output, E, R>` or `Stream.Stream<Output, E, R>`, enabling structured error handling, fiber cancellation, and dependency injection [packages/client/src/effect/generated/client.ts:1-25]().
- **Promise Client (`packages/client/src/promise/generated/client.ts`)**: Exposes standard async/await method signatures mapping to HTTP REST endpoints and Server-Sent Events (SSE) [packages/client/src/promise/generated/client.ts:1-50](). The types for these clients are defined in `packages/client/src/promise/generated/types.ts` [packages/client/src/promise/generated/types.ts:1-20]().

Diagram: Generated Clients & Protocol Code Entities
```mermaid
graph TD
  Protocol["packages/protocol/openapi.json"] -->|httpapi-codegen| Codegen["@opencode/httpapi-codegen"]
  Codegen -->|generates| EffectClient["ServerApi\n(packages/client/src/effect/generated/client.ts)"]
  Codegen -->|generates| PromiseClient["PromiseClient\n(packages/client/src/promise/generated/client.ts)"]
  Codegen -->|generates| Types["ServerInfoOutput\n(packages/client/src/promise/generated/types.ts)"]
  EffectClient -->|returns| EffectType["Effect.Effect<ServerInfoOutput, E>"]
  PromiseClient -->|returns| PromiseType["Promise<ServerConnectOutput>"]
```
Sources:
[packages/client/src/effect/generated/client.ts:1-25](),
[packages/client/src/promise/generated/client.ts:1-50](),
[packages/client/src/promise/generated/types.ts:1-20](),
[packages/protocol/openapi.json:1-50]()

---

## 2. Service Discovery, Probe & Reconnect

The client management layer (`packages/client/src/effect/service.ts`, `packages/client/src/promise/service.ts`) handles discovering, probing, spawning, and supervising the local OpenCode background daemon.

### Key Functions and Lifecycle

- **`discover()`**: Reads the local service registration file from the user's state directory (`~/.local/state/opencode` or equivalent), performs a health check, and validates version compatibility without spawning a new daemon [packages/client/src/effect/service.ts:1-30](). The Promise-based equivalent is located at `packages/client/src/promise/service.ts:1-25`().
- **`incumbent()`**: Verifies an authenticated, compatible service bound to an expected URL [packages/client/src/effect/service.ts:31-45]().
- **`ensure()`**: Idempotently ensures a healthy service is running. If missing or version-mismatched, it manages contenders via `contenderPool()` and spawns a background service (`opencode serve --service`) [packages/client/src/effect/service.ts:46-120](). The Promise-based equivalent is `packages/client/src/promise/service.ts:26-95`().
- **`stop()`**: Terminates the registered local service and handles PTY terminal handoffs (`PtyHandoff`) [packages/client/src/effect/service.ts:121-140](). The Promise-based equivalent is `packages/client/src/promise/service.ts:96-115`().

Diagram: Service Discovery Code Entity Flow
```mermaid
graph TD
  Start["Service.ensure()"] --> Read["Service.discover()"]
  Read --> Found{Service Found?}
  Found -- No --> Spawn["contenderPool()"]
  Found -- Yes --> Probe["probeResult()"]
  Probe --> Compatible{Compatible & Ready?}
  Compatible -- No --> Stop["stop()"]
  Stop --> Spawn
  Compatible -- Yes --> Reuse["Reuse Endpoint / PtyHandoff"]
  Spawn --> Register["Service Registration File"]
  Register --> Read
```
Sources:
[packages/client/src/effect/service.ts:1-140](),
[packages/client/src/promise/service.ts:1-115]()

---

## 3. Solid Reactive Data Store (`packages/client/src/solid/data.ts`)

The SolidJS data layer (`packages/client/src/solid/data.ts`) bridges server events and API reads into a reactive Solid store (`createStore`) [packages/client/src/solid/data.ts:1-55](). This store is designed for efficient UI updates by applying server events and caching API reads.

### Data Layer Architecture & Sync Queue

- **Caching & Serialization**: Caches API query results by location and session ID, ensuring that invalidated reads revalidate serially so older responses cannot commit after their replacements [packages/client/src/solid/data.ts:1-10]().
- **Event-Driven Updates**: Subscribes to `OpenCodeEvent` streams to incrementally patch session statuses, message transcripts, pending inbox items (`SessionInboxInfo`), tool executions, and permission requests [packages/client/src/solid/data.ts:61-140](). The `OpenCodeEvent` types are defined in `packages/client/src/promise/generated/types.ts` [packages/client/src/promise/generated/types.ts:150-170]().
- **Sync Serializer (`createSync`)**: Manages pending asynchronous reloads, tracking whether an invalidation occurred while a load was in flight. This mechanism ensures data consistency by preventing stale data from overwriting newer updates.

Diagram: Solid Data Store Event Flow
```mermaid
graph TD
  EventStream["OpenCodeEvent\n(packages/client/src/promise/generated/types.ts)"] -->|on / listen| CreateData["createData()\n(packages/client/src/solid/data.ts)"]
  CreateData --> StoreUpdate["createStore / reconcile"]
  StoreUpdate --> StoreState["Store State\n(session, project, location)"]
  StoreState --> SolidUI["SolidJS UI Components"]
```
Sources:
[packages/client/src/solid/data.ts:1-140](),
[packages/client/src/promise/generated/types.ts:150-170]()

---

## 4. Public JavaScript SDK (`packages/sdk`)

The `@opencode-ai/sdk` package provides the official public SDK for external TypeScript/JavaScript integrations. It wraps the OpenAPI client contract into a developer-friendly SDK.

### SDK Client Architecture

The SDK client is built upon the OpenAPI specification generated from the `packages/protocol` package [packages/protocol/openapi.json:1-100]().

- **`createOpencodeClient`**: Instantiates the SDK client with custom base URLs, request options, and header interceptors (`x-opencode-directory`, `x-opencode-workspace`).
- **Namespaced API Methods**: Exposes domains such as `session`, `auth`, `config`, `file`, `mcp`, and `pty`. For example, the `session` domain provides methods like `list`, `create`, `get`, `remove`, `prompt`, and `log` [packages/protocol/src/groups/session.ts:120-168]().
- **Async Iterables for Streaming**: Supports streaming AI token deltas and global event feeds via Server-Sent Events (SSE) mapped to async iterables.
- **Embedded SDK (`packages/sdk/src/effect/workerd.ts`)**: The SDK also provides an embedded version, `OpenCodeWorkerd`, which can run the OpenCode core runtime directly within a JavaScript environment like Cloudflare Workers. This allows for local execution of agents and models without a separate daemon process [packages/sdk/src/effect/workerd.ts:1-31]().

Sources:
[packages/protocol/openapi.json:1-100](),
[packages/protocol/src/groups/session.ts:120-168](),
[packages/sdk/src/effect/workerd.ts:1-31]()

---

## Summary of Key Source Files

| Module / Component | Path | Role |
| :----------------- | :--- | :--- |
| Effect Client Contract & Client | `packages/client/src/effect/generated/client.ts` | Effect-typed client definitions |
| Promise Client | `packages/client/src/promise/generated/client.ts` | Promise-based client methods |
| Client Types | `packages/client/src/promise/generated/types.ts` | Shared type definitions for generated clients |
| Service Discovery & Ensure | `packages/client/src/effect/service.ts` | Daemon discovery, probing, and lifecycle supervision (Effect-based) |
| Service Discovery & Ensure (Promise) | `packages/client/src/promise/service.ts` | Daemon discovery, probing, and lifecycle supervision (Promise-based) |
| Solid Reactive Data Store | `packages/client/src/solid/data.ts` | SolidJS store binding events and REST cache |
| OpenAPI Spec | `packages/protocol/openapi.json` | Canonical API specification contract |
| Session Protocol Group | `packages/protocol/src/groups/session.ts` | Defines session-related API endpoints and schemas |
| Embedded SDK (Workerd) | `packages/sdk/src/effect/workerd.ts` | Embedded OpenCode runtime for JavaScript environments |

Sources:
[packages/client/src/effect/generated/client.ts:1-25](),
[packages/client/src/promise/generated/client.ts:1-50](),
[packages/client/src/promise/generated/types.ts:1-20](),
[packages/client/src/effect/service.ts:1-140](),
[packages/client/src/promise/service.ts:1-115](),
[packages/client/src/solid/data.ts:1-140](),
[packages/protocol/openapi.json:1-100](),
[packages/protocol/src/groups/session.ts:120-168](),
[packages/sdk/src/effect/workerd.ts:1-31]()

---

# Page: CLI & Terminal Experience

# CLI & Terminal Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/commands.ts](packages/cli/src/commands/commands.ts)
- [packages/cli/src/commands/handlers/default.ts](packages/cli/src/commands/handlers/default.ts)
- [packages/cli/src/commands/handlers/serve.ts](packages/cli/src/commands/handlers/serve.ts)
- [packages/cli/src/cpu-profile.ts](packages/cli/src/cpu-profile.ts)
- [packages/cli/src/env.ts](packages/cli/src/env.ts)
- [packages/cli/src/framework/runtime.ts](packages/cli/src/framework/runtime.ts)
- [packages/cli/src/framework/spec.ts](packages/cli/src/framework/spec.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/node/index.ts](packages/cli/src/node/index.ts)
- [packages/cli/src/services/standalone.ts](packages/cli/src/services/standalone.ts)
- [packages/cli/test/cpu-profile.test.ts](packages/cli/test/cpu-profile.test.ts)
- [packages/cli/test/fixture/standalone-owner.ts](packages/cli/test/fixture/standalone-owner.ts)
- [packages/cli/test/standalone.test.ts](packages/cli/test/standalone.test.ts)
- [packages/server/src/auth.ts](packages/server/src/auth.ts)
- [packages/server/test/auth.test.ts](packages/server/test/auth.test.ts)
- [packages/tui/src/app.tsx](packages/tui/src/app.tsx)
- [packages/tui/src/component/dialog-config.tsx](packages/tui/src/component/dialog-config.tsx)
- [packages/tui/src/component/prompt/index.tsx](packages/tui/src/component/prompt/index.tsx)
- [packages/tui/src/config/index.tsx](packages/tui/src/config/index.tsx)
- [packages/tui/src/config/keybind.ts](packages/tui/src/config/keybind.ts)
- [packages/tui/src/context/data.tsx](packages/tui/src/context/data.tsx)
- [packages/tui/src/routes/session/index.tsx](packages/tui/src/routes/session/index.tsx)
- [packages/tui/src/routes/session/rows.ts](packages/tui/src/routes/session/rows.ts)
- [packages/tui/test/app-lifecycle.test.tsx](packages/tui/test/app-lifecycle.test.tsx)
- [packages/tui/test/cli/tui/data.test.tsx](packages/tui/test/cli/tui/data.test.tsx)
- [packages/tui/test/cli/tui/session-rows.test.ts](packages/tui/test/cli/tui/session-rows.test.ts)
- [packages/tui/test/config-v2.test.tsx](packages/tui/test/config-v2.test.tsx)
- [packages/util/src/session-turn.test.ts](packages/util/src/session-turn.test.ts)
- [packages/util/src/session-turn.ts](packages/util/src/session-turn.ts)

</details>



This page provides a high-level overview of the `opencode` CLI binary, its daemon/service model, supervision infrastructure, and the terminal user interface (TUI). The CLI is built on Effect CLI and Effect platform nodes, routing user commands to background server processes, local runtime handlers, or remote connections [packages/cli/src/index.ts:1-40](), [packages/cli/src/commands/commands.ts:1-70]().

As a parent page, this section covers architectural concepts and links out to detailed child pages:
- **CLI Commands & Service Management ([CLI Commands & Service Management](#5.1))** — Command registry, handlers (`default`, `serve`, `pair`, `upgrade`, `stats`, `plugin add`), background service supervision, tunneling, and build scripts.
- **TUI Architecture ([TUI Architecture](#5.2))** — SolidJS and `@opentui` runtime powering the terminal interface, app bootstrap, routes, contexts, and prompt composer [packages/tui/src/app.tsx:1-50](), [packages/tui/src/routes/session/index.tsx:1-35]().
- **ACP (Agent Client Protocol) ([ACP (Agent Client Protocol)](#5.3))** — JSON-RPC agent server implementation in `packages/cli/src/acp` for editor integrations like Zed.
- **Process Daemon & PTY ([Process Daemon & PTY](#5.4))** — Rust-based persistent PTY/process daemon (`packages/process-daemon`) supporting reliable terminal state and shell integrations.

---

## Architecture & Binary Entrypoint

The `opencode` executable bootstrap script initializes global services, observability, and error handlers using Node/Bun runtimes [packages/cli/src/index.ts:100-150](). It resolves command specifications defined via Effect CLI [packages/cli/src/commands/commands.ts:1-70]() and dispatches them to lazy-loaded handlers [packages/cli/src/index.ts:44-99]().

### Natural Language Space to Code Entity Space: CLI Routing

The following diagram bridges user commands to their corresponding implementation files and Effect handlers in the codebase:

```mermaid
graph TD
    UserCommand["Natural Language CLI Command"] -->|opencode| CLIEntry["packages/cli/src/index.ts"]
    CLIEntry --> CommandSpec["packages/cli/src/commands/commands.ts"]
    
    CommandSpec -->|Default Run| DefaultHandler["packages/cli/src/commands/handlers/default.ts"]
    CommandSpec -->|Serve / Service| ServeHandler["packages/cli/src/commands/handlers/serve.ts"]
    CommandSpec -->|Pairing & QR| PairHandler["packages/cli/src/commands/handlers/pair.ts"]
    CommandSpec -->|Upgrade / Update| UpgradeHandler["packages/cli/src/commands/handlers/upgrade.ts"]
    CommandSpec -->|ACP Protocol| AcpHandler["packages/cli/src/commands/handlers/acp.ts"]
    CommandSpec -->|Plugin Management| PluginHandler["packages/cli/src/commands/handlers/plugin/"]
    CommandSpec -->|Auth Management| AuthHandler["packages/cli/src/commands/handlers/auth/"]
    CommandSpec -->|Session Management| SessionHandler["packages/cli/src/commands/handlers/session/"]

    DefaultHandler -->|Spawns Server/TUI| TUIApp["packages/tui/src/app.tsx"]
    ServeHandler -->|Runs Daemon| ServerProc["packages/cli/src/server-process.ts"]
    ServerProc -->|Starts Server| ServerCore["packages/server/src/process.ts"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

**Sources:** [packages/cli/src/index.ts:1-150](), [packages/cli/src/commands/commands.ts:1-185]()

---

## Daemon & Service Supervision Model

The CLI manages long-running background server processes to coordinate workspace sessions, persistent PTY terminals, and API endpoints. 

- **Background Services:** The CLI automatically supervises a background daemon service when executing commands like `opencode` (default) or via explicit service commands [packages/cli/src/commands/commands.ts:14-19](). The `opencode --standalone` flag runs a private server instead of the background service [packages/cli/src/commands/commands.ts:14-19]().
- **Server Process Startup:** The server process lifecycle is orchestrated by supervision layers, initializing Effect HTTP routing, database layers, and process supervision [packages/cli/src/index.ts:124-150]().

### Natural Language Space to Code Entity Space: Daemon Supervision

```mermaid
graph LR
    UserInvocation["opencode (Default Run)"] --> Resolver["ServerConnection.resolve()"]
    Resolver --> CheckRunning{{"Is background service running?"}}
    
    CheckRunning -->|No| StartService["ServerProcess.run(mode: 'service')"]
    CheckRunning -->|Yes| ConnectClient["Connect to existing endpoint"]
    
    StartService --> ConfigRead["Config.layer"]
    ConfigRead --> ServerStart["packages/cli/src/index.ts"]
    ServerStart --> BindNetwork["packages/server/src/routes.ts"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

**Sources:** [packages/cli/src/index.ts:100-150](), [packages/cli/src/commands/commands.ts:1-70]()

---

## Terminal User Interface (TUI) Overview

The terminal user interface resides in `packages/tui` and is built on SolidJS combined with the `@opentui` rendering runtime [packages/tui/src/app.tsx:1-36](). It provides a responsive, component-driven layout featuring session management, chat transcripts, prompt composers, and dynamic status bars [packages/tui/src/routes/session/index.tsx:1-80](), [packages/tui/src/component/prompt/index.tsx:1-50]().

**Sources:** [packages/tui/src/app.tsx:1-50](), [packages/tui/src/routes/session/index.tsx:1-80]()

---

## Child Pages & Detailed Documentation

For deep technical dives into each sub-system, refer to the designated child pages:

1. **[CLI Commands & Service Management](#5.1)** — Covers the complete command registry (default, `serve`, `pair`, `upgrade`, `stats`, `plugin add`), process supervision, remote tunneling, and build scripts [packages/cli/src/commands/commands.ts:1-185]().
2. **[TUI Architecture](#5.2)** — Explores the SolidJS and `@opentui` runtime powering the terminal UI, session row rendering, prompt composer, and UI contexts (`packages/tui`) [packages/tui/src/app.tsx:1-50]().
3. **[ACP (Agent Client Protocol)](#5.3)** — Documents the JSON-RPC agent server (`packages/cli/src/acp`), session mapping, turns, permissions, and editor integrations.
4. **[Process Daemon & PTY](#5.4)** — Covers the Rust persistent PTY and process daemon (`packages/process-daemon`) and cross-platform distribution.

**Sources:** [packages/cli/src/commands/commands.ts:1-185](), [packages/tui/src/app.tsx:1-50]()

---

# Page: CLI Commands & Service Management

# CLI Commands & Service Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install](install)
- [packages/app/src/env.d.ts](packages/app/src/env.d.ts)
- [packages/cli/Dockerfile](packages/cli/Dockerfile)
- [packages/cli/bin/opencode2.cjs](packages/cli/bin/opencode2.cjs)
- [packages/cli/script/app-assets.ts](packages/cli/script/app-assets.ts)
- [packages/cli/script/build-node.ts](packages/cli/script/build-node.ts)
- [packages/cli/script/build.ts](packages/cli/script/build.ts)
- [packages/cli/script/catalog-smoke.ts](packages/cli/script/catalog-smoke.ts)
- [packages/cli/script/postinstall.mjs](packages/cli/script/postinstall.mjs)
- [packages/cli/script/service-smoke.ts](packages/cli/script/service-smoke.ts)
- [packages/cli/src/app-archive.ts](packages/cli/src/app-archive.ts)
- [packages/cli/src/app-assets.ts](packages/cli/src/app-assets.ts)
- [packages/cli/src/commands/commands.ts](packages/cli/src/commands/commands.ts)
- [packages/cli/src/commands/handlers/default.ts](packages/cli/src/commands/handlers/default.ts)
- [packages/cli/src/commands/handlers/mini.ts](packages/cli/src/commands/handlers/mini.ts)
- [packages/cli/src/commands/handlers/pair.ts](packages/cli/src/commands/handlers/pair.ts)
- [packages/cli/src/commands/handlers/run.ts](packages/cli/src/commands/handlers/run.ts)
- [packages/cli/src/commands/handlers/serve.ts](packages/cli/src/commands/handlers/serve.ts)
- [packages/cli/src/commands/handlers/uninstall.ts](packages/cli/src/commands/handlers/uninstall.ts)
- [packages/cli/src/commands/handlers/upgrade.ts](packages/cli/src/commands/handlers/upgrade.ts)
- [packages/cli/src/cpu-profile.ts](packages/cli/src/cpu-profile.ts)
- [packages/cli/src/env.ts](packages/cli/src/env.ts)
- [packages/cli/src/framework/runtime.ts](packages/cli/src/framework/runtime.ts)
- [packages/cli/src/framework/spec.ts](packages/cli/src/framework/spec.ts)
- [packages/cli/src/heap.ts](packages/cli/src/heap.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/mini.ts](packages/cli/src/mini.ts)
- [packages/cli/src/node/index.ts](packages/cli/src/node/index.ts)
- [packages/cli/src/run/noninteractive.ts](packages/cli/src/run/noninteractive.ts)
- [packages/cli/src/run/run.ts](packages/cli/src/run/run.ts)
- [packages/cli/src/server-process.ts](packages/cli/src/server-process.ts)
- [packages/cli/src/services/remote-tunnel.ts](packages/cli/src/services/remote-tunnel.ts)
- [packages/cli/src/services/retained-image.ts](packages/cli/src/services/retained-image.ts)
- [packages/cli/src/services/server-connection.ts](packages/cli/src/services/server-connection.ts)
- [packages/cli/src/services/service-config.ts](packages/cli/src/services/service-config.ts)
- [packages/cli/src/services/service-registration.ts](packages/cli/src/services/service-registration.ts)
- [packages/cli/src/services/standalone.ts](packages/cli/src/services/standalone.ts)
- [packages/cli/src/services/updater-action.ts](packages/cli/src/services/updater-action.ts)
- [packages/cli/src/services/updater.test.ts](packages/cli/src/services/updater.test.ts)
- [packages/cli/src/services/updater.ts](packages/cli/src/services/updater.ts)
- [packages/cli/src/services/web-ui.ts](packages/cli/src/services/web-ui.ts)
- [packages/cli/src/session-target.ts](packages/cli/src/session-target.ts)
- [packages/cli/src/util/io.ts](packages/cli/src/util/io.ts)
- [packages/cli/src/virtual.d.ts](packages/cli/src/virtual.d.ts)
- [packages/cli/test/app-archive.test.ts](packages/cli/test/app-archive.test.ts)
- [packages/cli/test/cpu-profile.test.ts](packages/cli/test/cpu-profile.test.ts)
- [packages/cli/test/fixture/mini-wait.ts](packages/cli/test/fixture/mini-wait.ts)
- [packages/cli/test/fixture/standalone-owner.ts](packages/cli/test/fixture/standalone-owner.ts)
- [packages/cli/test/fixture/upgrade.ts](packages/cli/test/fixture/upgrade.ts)
- [packages/cli/test/import-boundaries.test.ts](packages/cli/test/import-boundaries.test.ts)
- [packages/cli/test/mini-timeout.test.ts](packages/cli/test/mini-timeout.test.ts)
- [packages/cli/test/mini.test.ts](packages/cli/test/mini.test.ts)
- [packages/cli/test/retained-image.test.ts](packages/cli/test/retained-image.test.ts)
- [packages/cli/test/run/noninteractive.test.ts](packages/cli/test/run/noninteractive.test.ts)
- [packages/cli/test/server-connection.test.ts](packages/cli/test/server-connection.test.ts)
- [packages/cli/test/service.test.ts](packages/cli/test/service.test.ts)
- [packages/cli/test/session-target.test.ts](packages/cli/test/session-target.test.ts)
- [packages/cli/test/standalone.test.ts](packages/cli/test/standalone.test.ts)
- [packages/cli/test/updater-install.test.ts](packages/cli/test/updater-install.test.ts)
- [packages/cli/test/upgrade.test.ts](packages/cli/test/upgrade.test.ts)
- [packages/cli/test/web-ui.test.ts](packages/cli/test/web-ui.test.ts)
- [packages/cli/vite.node.config.ts](packages/cli/vite.node.config.ts)
- [packages/core/script/models-snapshot.ts](packages/core/script/models-snapshot.ts)
- [packages/core/script/update-models-snapshot.ts](packages/core/script/update-models-snapshot.ts)
- [packages/core/src/filesystem/watcher-binding.ts](packages/core/src/filesystem/watcher-binding.ts)
- [packages/server/src/auth.ts](packages/server/src/auth.ts)
- [packages/server/src/options.ts](packages/server/src/options.ts)
- [packages/server/src/process.ts](packages/server/src/process.ts)
- [packages/server/src/routes.ts](packages/server/src/routes.ts)
- [packages/server/test/auth.test.ts](packages/server/test/auth.test.ts)
- [packages/server/test/options.test.ts](packages/server/test/options.test.ts)
- [packages/server/test/process.test.ts](packages/server/test/process.test.ts)
- [packages/tui/src/mini/index.ts](packages/tui/src/mini/index.ts)
- [script/native-arch.ts](script/native-arch.ts)

</details>



This page documents the architecture of `packages/cli`, covering command-line interface parsing (`effect/cli`), command routing and execution handlers (default, `serve`, `run`, `mini`, `pair`, `upgrade`, `plugin add`, `debug`), server-process supervision, standalone/remote services, non-interactive run mode, web-ui serving, the `Updater` service, and compilation build scripts.

---

## 1. CLI Command Registry & Runtime Routing

The OpenCode CLI binary is bootstrapped via Bun [packages/cli/src/index.ts:1]() and uses `effect/cli` definitions via `Spec` wrappers [packages/cli/src/commands/commands.ts:3-38](). The root specification defines global parameters (such as `standalone`, `server`, and permission flags like `auto` and `yolo`) as well as a directory argument [packages/cli/src/commands/commands.ts:15-58]().

Command routing is mapped dynamically in `packages/cli/src/index.ts` using `Runtime.handlers`, connecting CLI AST structures (`Commands`) to lazy-loaded Effect handlers for actions such as `upgrade`, `uninstall`, `acp`, `api`, `auth`, `debug`, `mcp`, `plugin`, `models`, `stats`, `mini`, `run`, `pair`, `reload`, `session`, `service`, and `serve` [packages/cli/src/index.ts:44-99]().

```mermaid
graph TD
    EntryPoint["packages/cli/src/index.ts"] -->|Defines Schema| RootSpec["packages/cli/src/commands/commands.ts:Commands"]
    RootSpec -->|Routes via Runtime.handlers| DefaultHandler["packages/cli/src/commands/handlers/default.ts"]
    RootSpec -->|Routes via Runtime.handlers| ServeHandler["packages/cli/src/commands/handlers/serve.ts"]
    RootSpec -->|Routes via Runtime.handlers| RunHandler["packages/cli/src/commands/handlers/run.ts"]
    RootSpec -->|Routes via Runtime.handlers| MiniHandler["packages/cli/src/commands/handlers/mini.ts"]
    RootSpec -->|Routes via Runtime.handlers| PairHandler["packages/cli/src/commands/handlers/pair.ts"]
    RootSpec -->|Routes via Runtime.handlers| UpgradeHandler["packages/cli/src/commands/handlers/upgrade.ts"]

    style EntryPoint fill:none,stroke:#333,stroke-width:2px
    style RootSpec fill:none,stroke:#333,stroke-width:2px
    style DefaultHandler fill:none,stroke:#333,stroke-width:2px
    style ServeHandler fill:none,stroke:#333,stroke-width:2px
    style RunHandler fill:none,stroke:#333,stroke-width:2px
    style MiniHandler fill:none,stroke:#333,stroke-width:2px
    style PairHandler fill:none,stroke:#333,stroke-width:2px
    style UpgradeHandler fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: CLI command dispatch flow bridging natural language CLI commands to code entities.*

Sources: `packages/cli/src/commands/commands.ts` [packages/cli/src/commands/commands.ts:1-58](), `packages/cli/src/index.ts` [packages/cli/src/index.ts:1-99]()

---

## 2. Server-Process Supervision & Daemon Management

The CLI manages long-running background server processes through `ServerProcess` (`packages/cli/src/server-process.ts`) and `@opencode/server` (`packages/server/src/process.ts`). 

### Execution Modes

`ServerProcess` supports three primary modes [packages/cli/src/server-process.ts:23]():
- `default`: Standard foreground execution or ephemeral connection.
- `service`: Background supervisor mode where configuration, port bindings, and lease credentials are managed in the user state directory (`Global.Service`) [packages/cli/src/server-process.ts:63-68]().
- `stdio`: Pipe-based transport mode where server output streams over standard input/output and credentials are scrubbed from the environment [packages/cli/src/server-process.ts:87-90]().

### Supervision Lifecycle

When running in `service` mode, `ServerProcess.run` reads service configuration via `ServiceConfig.read()` [packages/cli/src/server-process.ts:70-71](), checks for incumbent server processes via `Service.incumbent` [packages/cli/src/server-process.ts:74-78](), generates or reuses authentication tokens, transforms handlers via Web UI bindings [packages/cli/src/server-process.ts:99](), and invokes `ServerProcess.start` (`packages/server/src/process.ts`) [packages/server/src/process.ts:50-54]().

```mermaid
graph TD
    ServerProcessRun["packages/cli/src/server-process.ts:ServerProcess.run"] -->|Reads Config| ServiceConfigRead["packages/cli/src/services/service-config.ts:ServiceConfig.read"]
    ServiceConfigRead -->|Inspects Incumbent| ServiceIncumbent["packages/client/effect/service.ts:Service.incumbent"]
    ServiceIncumbent -->|Launches Server| ServerProcessStart["packages/server/src/process.ts:ServerProcess.start"]
    ServerProcessStart -->|Binds Port & Routes| CreateRoutes["packages/server/src/routes.ts:createRoutes"]
    ServerProcessStart -->|Registers Daemon| ServiceRegistrationRegister["packages/cli/src/services/service-registration.ts:ServiceRegistration.register"]

    style ServerProcessRun fill:none,stroke:#333,stroke-width:2px
    style ServiceConfigRead fill:none,stroke:#333,stroke-width:2px
    style ServiceIncumbent fill:none,stroke:#333,stroke-width:2px
    style ServerProcessStart fill:none,stroke:#333,stroke-width:2px
    style CreateRoutes fill:none,stroke:#333,stroke-width:2px
    style ServiceRegistrationRegister fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Server supervision and daemon startup lifecycle mapped to underlying code entities.*

Sources: `packages/cli/src/server-process.ts` [packages/cli/src/server-process.ts:22-154](), `packages/server/src/process.ts` [packages/server/src/process.ts:47-86](), `packages/cli/src/services/service-config.ts` [packages/cli/src/services/service-config.ts:136-150]()

---

## 3. Standalone, Remote Tunnel & Web-UI Services

The `serve` command handler (`packages/cli/src/commands/handlers/serve.ts`) delegates directly to `ServerProcess.run`, mapping CLI flags (`--service`, `--stdio`, `--hostname`, `--port`, `--cors`) to process options [packages/cli/src/server-process.ts:25-30](), [packages/cli/src/commands/handlers/serve.ts:6-17]().

### Pairing & Remote Access

The `pair` command (`packages/cli/src/commands/handlers/pair.ts`) coordinates secure connections between CLI clients and remote or local servers:
1. Validates that the background service is enabled.
2. Ensures the service endpoint is active via `Service.ensure()`.
3. Requests a pairing token from the server via `client.server.pair()`.
4. Renders terminal connection URLs and a compact QR code using `uqr`.
5. If `--remote` is requested, it polls `RemoteTunnel` readiness until a secure public endpoint is established.

### Web-UI Serving

The server embeds Web UI assets through `WebUi.handler()`, transforming server requests to serve compiled frontend bundles dynamically when accessed via standard browser HTTP requests [packages/cli/src/server-process.ts:99]().

Sources: `packages/cli/src/commands/handlers/serve.ts` [packages/cli/src/commands/handlers/serve.ts:1-17](), `packages/cli/src/commands/handlers/pair.ts` [packages/cli/src/commands/handlers/pair.ts:1-101](), `packages/cli/src/server-process.ts` [packages/cli/src/server-process.ts:98-100]()

---

## 4. Non-Interactive Run Mode & Execution Handlers

In addition to the interactive TUI default command (`packages/cli/src/commands/handlers/default.ts`), the CLI provides non-interactive and lightweight execution modes:

- **`run` handler (`packages/cli/src/commands/handlers/run.ts`)**: Executes agent prompts or sessions headlessly without rendering the TUI, connecting directly to the server bus and session runner.
- **`mini` handler (`packages/cli/src/commands/handlers/mini.ts`)**: Provides a lightweight embedded prompt or micro-interface mode for rapid inline scripting and command execution.
- **`plugin` handlers (`packages/cli/src/commands/handlers/plugin/*`)**: Manages plugin installation, listing, validation, updates, and removal (`plugin add`, `plugin list`, etc.).
- **`debug` handlers (`packages/cli/src/commands/handlers/debug/*`)**: Diagnostic utilities for dumping state, inspecting configuration sources (`debug config`), listing active agents (`debug agents`), generating heap dumps (`debug heap-dump`), and printing global system paths (`debug paths`) [packages/cli/src/commands/commands.ts:126-163]().

Sources: `packages/cli/src/commands/commands.ts` [packages/cli/src/commands/commands.ts:126-163](), `packages/cli/src/commands/handlers/default.ts` [packages/cli/src/commands/handlers/default.ts:1-160]()

---

## 5. Updater Service & Build Scripts

### Updater Service (`packages/cli/src/services/updater.ts`)

The `Updater` service manages self-updates, binary acquisition, and version compatibility across multiple distribution channels. 

| Installation Method | Description |
| :--- | :--- |
| `curl` | Shell installer script execution |
| `npm` / `pnpm` / `bun` / `yarn` | Node/Bun package manager global upgrades |
| `vp` | Vite+ package management |
| `brew` | Homebrew formula upgrades |
| `winget` | Windows Package Manager (WinGet) |

The service evaluates user policies (`disable`, `notify`, `auto`) read from configuration files (`config.json`, `opencode.json`) [packages/cli/src/services/updater.ts:122-137]() and executes subprocess upgrades with captured output trimming [packages/cli/src/services/updater.ts:70-98]().

```mermaid
graph TD
    UpdaterService["packages/cli/src/services/updater.ts:Updater.Service"] -->|Reads Policy| DecodePolicy["packages/cli/src/services/updater.ts:decodePolicy"]
    UpdaterService -->|Checks for Updates| CheckAction["check()"]
    UpdaterService -->|Applies Updates| ApplyAction["apply()"]
    CheckAction -->|Determines Method| MethodEnum{Installation Method}
    ApplyAction --> MethodEnum
    MethodEnum -- "curl" --> CurlStep["Execute curl script"]
    MethodEnum -- "npm/pnpm/bun/yarn" --> PkgStep["Execute package manager command"]
    MethodEnum -- "brew" --> BrewStep["Execute brew upgrade"]
    MethodEnum -- "winget" --> WingetStep["Execute winget upgrade"]
    CurlStep --> SubprocessExec["Subprocess Execution<br/>AppProcess.Service"]
    PkgStep --> SubprocessExec
    BrewStep --> SubprocessExec
    WingetStep --> SubprocessExec
    SubprocessExec --> TrimOutput["Output Trimming<br/>conciseDetail()"]
    TrimOutput --> UpgradeErr["UpgradeError<br/>packages/cli/src/services/updater.ts"]

    style UpdaterService fill:none,stroke:#333,stroke-width:2px
    style DecodePolicy fill:none,stroke:#333,stroke-width:2px
    style CheckAction fill:none,stroke:#333,stroke-width:2px
    style ApplyAction fill:none,stroke:#333,stroke-width:2px
    style MethodEnum fill:none,stroke:#333,stroke-width:2px
    style CurlStep fill:none,stroke:#333,stroke-width:2px
    style PkgStep fill:none,stroke:#333,stroke-width:2px
    style BrewStep fill:none,stroke:#333,stroke-width:2px
    style WingetStep fill:none,stroke:#333,stroke-width:2px
    style SubprocessExec fill:none,stroke:#333,stroke-width:2px
    style TrimOutput fill:none,stroke:#333,stroke-width:2px
    style UpgradeErr fill:none,stroke:#333,stroke-width:2px
```
*Figure 3: Updater service flow, including policy evaluation and method-specific upgrade execution.*

Sources: `packages/cli/src/services/updater.ts` [packages/cli/src/services/updater.ts:1-173](), `packages/cli/script/build.ts` [packages/cli/script/build.ts:1-176]()

### Build Scripts (`packages/cli/script/build.ts` and `packages/cli/script/build-node.ts`)

The build scripts compile multi-platform standalone binaries.

#### Bun Build (`packages/cli/script/build.ts`)
This script uses Bun's native compilation target [packages/cli/script/build.ts:40-70]():
- Pre-bundles web UI assets into an app archive (`bun-app-archive.bin`) via `buildAppArchive()` [packages/cli/script/build.ts:75-76]().
- Resolves architecture-specific native bindings for `opencode-pty` (`resolveOpencodePty`) and filesystem watchers (`@parcel/watcher`) [packages/cli/script/build.ts:131-163]().
- Compiles standalone ESM bundles with bytecode generation and tree-shaking enabled [packages/cli/script/build.ts:1-176]().

Sources: `packages/cli/script/build.ts` [packages/cli/script/build.ts:1-176](), `packages/cli/src/services/updater.ts` [packages/cli/src/services/updater.ts:1-173]()

---

# Page: TUI Architecture

# TUI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin/src/tui/context.ts](packages/plugin/src/tui/context.ts)
- [packages/tui/src/app.tsx](packages/tui/src/app.tsx)
- [packages/tui/src/component/command-palette.tsx](packages/tui/src/component/command-palette.tsx)
- [packages/tui/src/component/dialog-config.tsx](packages/tui/src/component/dialog-config.tsx)
- [packages/tui/src/component/dialog-model-free.tsx](packages/tui/src/component/dialog-model-free.tsx)
- [packages/tui/src/component/dialog-model.tsx](packages/tui/src/component/dialog-model.tsx)
- [packages/tui/src/component/prompt/index.tsx](packages/tui/src/component/prompt/index.tsx)
- [packages/tui/src/component/session-tabs.tsx](packages/tui/src/component/session-tabs.tsx)
- [packages/tui/src/component/tab-pulse.tsx](packages/tui/src/component/tab-pulse.tsx)
- [packages/tui/src/config/index.tsx](packages/tui/src/config/index.tsx)
- [packages/tui/src/config/keybind.ts](packages/tui/src/config/keybind.ts)
- [packages/tui/src/config/v1/keybind.ts](packages/tui/src/config/v1/keybind.ts)
- [packages/tui/src/context/data.tsx](packages/tui/src/context/data.tsx)
- [packages/tui/src/context/keymap.tsx](packages/tui/src/context/keymap.tsx)
- [packages/tui/src/context/local.tsx](packages/tui/src/context/local.tsx)
- [packages/tui/src/context/session-tabs-model.ts](packages/tui/src/context/session-tabs-model.ts)
- [packages/tui/src/context/session-tabs.tsx](packages/tui/src/context/session-tabs.tsx)
- [packages/tui/src/context/storage.tsx](packages/tui/src/context/storage.tsx)
- [packages/tui/src/feature-plugins/home/footer.tsx](packages/tui/src/feature-plugins/home/footer.tsx)
- [packages/tui/src/feature-plugins/prompt/footer.tsx](packages/tui/src/feature-plugins/prompt/footer.tsx)
- [packages/tui/src/feature-plugins/sidebar/context.tsx](packages/tui/src/feature-plugins/sidebar/context.tsx)
- [packages/tui/src/feature-plugins/sidebar/footer.tsx](packages/tui/src/feature-plugins/sidebar/footer.tsx)
- [packages/tui/src/feature-plugins/sidebar/mcp.tsx](packages/tui/src/feature-plugins/sidebar/mcp.tsx)
- [packages/tui/src/feature-plugins/system/storybook/footer.tsx](packages/tui/src/feature-plugins/system/storybook/footer.tsx)
- [packages/tui/src/feature-plugins/system/storybook/one-cell-spinner.tsx](packages/tui/src/feature-plugins/system/storybook/one-cell-spinner.tsx)
- [packages/tui/src/feature-plugins/system/storybook/session-tabs.tsx](packages/tui/src/feature-plugins/system/storybook/session-tabs.tsx)
- [packages/tui/src/mini/catalog.shared.ts](packages/tui/src/mini/catalog.shared.ts)
- [packages/tui/src/mini/footer.command.tsx](packages/tui/src/mini/footer.command.tsx)
- [packages/tui/src/mini/footer.ts](packages/tui/src/mini/footer.ts)
- [packages/tui/src/mini/footer.view.tsx](packages/tui/src/mini/footer.view.tsx)
- [packages/tui/src/mini/runtime.boot.ts](packages/tui/src/mini/runtime.boot.ts)
- [packages/tui/src/mini/runtime.lifecycle.ts](packages/tui/src/mini/runtime.lifecycle.ts)
- [packages/tui/src/mini/runtime.ts](packages/tui/src/mini/runtime.ts)
- [packages/tui/src/mini/session.shared.ts](packages/tui/src/mini/session.shared.ts)
- [packages/tui/src/mini/stream-v2.transport.ts](packages/tui/src/mini/stream-v2.transport.ts)
- [packages/tui/src/mini/types.ts](packages/tui/src/mini/types.ts)
- [packages/tui/src/model-preference.ts](packages/tui/src/model-preference.ts)
- [packages/tui/src/plugin/api.tsx](packages/tui/src/plugin/api.tsx)
- [packages/tui/src/plugin/context.tsx](packages/tui/src/plugin/context.tsx)
- [packages/tui/src/plugin/discovery.ts](packages/tui/src/plugin/discovery.ts)
- [packages/tui/src/plugin/render.tsx](packages/tui/src/plugin/render.tsx)
- [packages/tui/src/plugin/source.ts](packages/tui/src/plugin/source.ts)
- [packages/tui/src/plugin/watch.ts](packages/tui/src/plugin/watch.ts)
- [packages/tui/src/routes/home.tsx](packages/tui/src/routes/home.tsx)
- [packages/tui/src/routes/session/composer/context.ts](packages/tui/src/routes/session/composer/context.ts)
- [packages/tui/src/routes/session/composer/index.tsx](packages/tui/src/routes/session/composer/index.tsx)
- [packages/tui/src/routes/session/composer/shell-tab.tsx](packages/tui/src/routes/session/composer/shell-tab.tsx)
- [packages/tui/src/routes/session/composer/subagents-tab.tsx](packages/tui/src/routes/session/composer/subagents-tab.tsx)
- [packages/tui/src/routes/session/composer/terminals-tab.tsx](packages/tui/src/routes/session/composer/terminals-tab.tsx)
- [packages/tui/src/routes/session/index.tsx](packages/tui/src/routes/session/index.tsx)
- [packages/tui/src/routes/session/message-navigation.ts](packages/tui/src/routes/session/message-navigation.ts)
- [packages/tui/src/routes/session/rows.ts](packages/tui/src/routes/session/rows.ts)
- [packages/tui/src/routes/session/sidebar.tsx](packages/tui/src/routes/session/sidebar.tsx)
- [packages/tui/src/theme/discovery.ts](packages/tui/src/theme/discovery.ts)
- [packages/tui/src/util/config-directories.ts](packages/tui/src/util/config-directories.ts)
- [packages/tui/src/util/marquee.ts](packages/tui/src/util/marquee.ts)
- [packages/tui/src/util/watch.ts](packages/tui/src/util/watch.ts)
- [packages/tui/test/app-lifecycle.test.tsx](packages/tui/test/app-lifecycle.test.tsx)
- [packages/tui/test/cli/cmd/tui/model-options.test.ts](packages/tui/test/cli/cmd/tui/model-options.test.ts)
- [packages/tui/test/cli/tui/command-palette.test.tsx](packages/tui/test/cli/tui/command-palette.test.tsx)
- [packages/tui/test/cli/tui/composer-keymap.test.tsx](packages/tui/test/cli/tui/composer-keymap.test.tsx)
- [packages/tui/test/cli/tui/data.test.tsx](packages/tui/test/cli/tui/data.test.tsx)
- [packages/tui/test/cli/tui/message-navigation.test.ts](packages/tui/test/cli/tui/message-navigation.test.ts)
- [packages/tui/test/cli/tui/session-rows.test.ts](packages/tui/test/cli/tui/session-rows.test.ts)
- [packages/tui/test/component/session-tabs-marquee.test.ts](packages/tui/test/component/session-tabs-marquee.test.ts)
- [packages/tui/test/component/session-tabs-mouse.test.tsx](packages/tui/test/component/session-tabs-mouse.test.tsx)
- [packages/tui/test/component/session-tabs-status.test.tsx](packages/tui/test/component/session-tabs-status.test.tsx)
- [packages/tui/test/component/tab-pulse.test.tsx](packages/tui/test/component/tab-pulse.test.tsx)
- [packages/tui/test/config-v2.test.tsx](packages/tui/test/config-v2.test.tsx)
- [packages/tui/test/config.test.tsx](packages/tui/test/config.test.tsx)
- [packages/tui/test/context/local.test.ts](packages/tui/test/context/local.test.ts)
- [packages/tui/test/context/session-tabs-model.test.ts](packages/tui/test/context/session-tabs-model.test.ts)
- [packages/tui/test/context/session-tabs.test.tsx](packages/tui/test/context/session-tabs.test.tsx)
- [packages/tui/test/context/storage.test.ts](packages/tui/test/context/storage.test.ts)
- [packages/tui/test/feature-plugins/prompt-footer.test.tsx](packages/tui/test/feature-plugins/prompt-footer.test.tsx)
- [packages/tui/test/feature-plugins/sidebar-context.test.tsx](packages/tui/test/feature-plugins/sidebar-context.test.tsx)
- [packages/tui/test/fixture/plugin/dialog-throw/tui.tsx](packages/tui/test/fixture/plugin/dialog-throw/tui.tsx)
- [packages/tui/test/fixture/plugin/slot-string/tui.tsx](packages/tui/test/fixture/plugin/slot-string/tui.tsx)
- [packages/tui/test/keymap.test.tsx](packages/tui/test/keymap.test.tsx)
- [packages/tui/test/mini/catalog.shared.test.ts](packages/tui/test/mini/catalog.shared.test.ts)
- [packages/tui/test/mini/fixture/footer-api.ts](packages/tui/test/mini/fixture/footer-api.ts)
- [packages/tui/test/mini/footer-keymap.test.tsx](packages/tui/test/mini/footer-keymap.test.tsx)
- [packages/tui/test/mini/footer.view.test.tsx](packages/tui/test/mini/footer.view.test.tsx)
- [packages/tui/test/mini/runtime.boot.test.ts](packages/tui/test/mini/runtime.boot.test.ts)
- [packages/tui/test/mini/runtime.test.ts](packages/tui/test/mini/runtime.test.ts)
- [packages/tui/test/mini/stream-v2.transport.test.ts](packages/tui/test/mini/stream-v2.transport.test.ts)
- [packages/tui/test/model-preference.test.ts](packages/tui/test/model-preference.test.ts)
- [packages/tui/test/plugin-discovery.test.ts](packages/tui/test/plugin-discovery.test.ts)
- [packages/tui/test/plugin-model.test.tsx](packages/tui/test/plugin-model.test.tsx)
- [packages/tui/test/plugin-slot-output.test.tsx](packages/tui/test/plugin-slot-output.test.tsx)
- [packages/tui/test/usage-limits.test.tsx](packages/tui/test/usage-limits.test.tsx)
- [packages/tui/test/util/marquee.test.ts](packages/tui/test/util/marquee.test.ts)
- [packages/util/src/session-turn.test.ts](packages/util/src/session-turn.test.ts)
- [packages/util/src/session-turn.ts](packages/util/src/session-turn.ts)

</details>



The Terminal User Interface (TUI) lives in `packages/tui` and combines SolidJS with the `@opentui` rendering runtime. Its architecture connects terminal rendering, client-backed reactive data, session and home routes, prompt composition, and configurable interactions `[packages/tui/src/app.tsx:3-3]()`.

> [!NOTE]
> This is a parent page. For details on dialogs, autocomplete, session tabs, and related UI elements, see [TUI Components & Dialogs](#5.2.1). For theme resolution and keybind configuration, see [TUI Theming & Keybinds](#5.2.2).

Sources: `[packages/tui/src/app.tsx:3-3]()`

---

## 1. App Bootstrap, Runtime & Routes

`packages/tui/src/app.tsx` imports the `@opentui/solid` renderer and assembles the app’s route, client, data, configuration, plugin, and UI providers. It also imports the home route and uses the route context to support navigation `[packages/tui/src/app.tsx:3-3]()`, `[packages/tui/src/app.tsx:24-60]()`, `[packages/tui/src/app.tsx:86-104]()`.

The session route is implemented by `Session` in `packages/tui/src/routes/session/index.tsx`. It consumes route data and shared contexts, then composes session-specific UI including `Composer` and transcript-related components `[packages/tui/src/routes/session/index.tsx:147-170]()`, `[packages/tui/src/routes/session/index.tsx:59-76]()`.

### Diagram: App Bootstrap and Context Topology

```mermaid
graph TD
    AppEntry["app.tsx"]
    OpenTUI["render from @opentui/solid"]
    RouteProvider["RouteProvider"]
    ClientProvider["ClientProvider"]
    DataProvider["DataProvider"]
    ConfigProvider["ConfigProvider"]
    Keymap["Keymap"]
    PluginProvider["PluginProvider"]
    HomeRoute["Home"]
    SessionRoute["Session in routes/session/index.tsx"]
    Composer["Composer"]

    AppEntry --> OpenTUI
    AppEntry --> RouteProvider
    AppEntry --> ClientProvider
    AppEntry --> DataProvider
    AppEntry --> ConfigProvider
    AppEntry --> Keymap
    AppEntry --> PluginProvider
    RouteProvider --> HomeRoute
    RouteProvider --> SessionRoute
    SessionRoute --> Composer
    DataProvider --> SessionRoute
    ConfigProvider --> SessionRoute
```

Sources: `[packages/tui/src/app.tsx:3-3]()`, `[packages/tui/src/app.tsx:24-60]()`, `[packages/tui/src/app.tsx:86-104]()`, `[packages/tui/src/routes/session/index.tsx:59-76]()`, `[packages/tui/src/routes/session/index.tsx:147-170]()`

---

## 2. Data, Configuration & Keymap Contexts

`DataProvider` builds on `@opencode/client/solid`, supplying the client API, event stream, connection state, and working directory to the reactive data store. It adds location synchronization and session-title generation behavior on top of that data layer `[packages/tui/src/context/data.tsx:1-20]()`, `[packages/tui/src/context/data.tsx:25-49]()`.

The TUI configuration schema includes settings for themes, keybind overrides, plugins, leader-key behavior, session presentation, and prompt behavior. The keybind definitions give commands names such as `session.list`, `session.new`, and `command.palette.show`; `app.tsx` also declares groups of application and session-tab binding commands `[packages/tui/src/config/index.tsx:69-88]()`, `[packages/tui/src/config/index.tsx:139-160]()`, `[packages/tui/src/config/keybind.ts:41-59]()`, `[packages/tui/src/app.tsx:117-148]()`.

For theme resolution and keybind configuration details, see [TUI Theming & Keybinds](#5.2.2).

Sources: `[packages/tui/src/context/data.tsx:1-20]()`, `[packages/tui/src/context/data.tsx:25-49]()`, `[packages/tui/src/config/index.tsx:69-88]()`, `[packages/tui/src/config/index.tsx:139-160]()`, `[packages/tui/src/config/keybind.ts:41-59]()`, `[packages/tui/src/app.tsx:117-148]()`

---

## 3. Session Rows Rendering & Prompt Composer

The session screen’s `Session` component uses the `Composer` alongside transcript, tool-display, dialog, and interaction components. Its row-building logic is separated into `createSessionRows` in `routes/session/rows.ts`, which reads messages, inputs, and pending items from `useData()` and reduces them into session rows `[packages/tui/src/routes/session/index.tsx:59-76]()`, `[packages/tui/src/routes/session/index.tsx:100-112]()`, `[packages/tui/src/routes/session/index.tsx:147-170]()`, `[packages/tui/src/routes/session/rows.ts:47-80]()`.

The prompt component exposes a `PromptRef` interface for focus, mode, content, reset, and submission operations. Its dependencies show how prompt composition connects to route, client, data, configuration, keymap, editor, attachment, history, and plugin contexts `[packages/tui/src/component/prompt/index.tsx:14-60]()`, `[packages/tui/src/component/prompt/index.tsx:75-99]()`.

### Diagram: Natural Language Prompt to TUI Code Entities

```mermaid
graph LR
    UserText["Natural language prompt"]
    Prompt["Prompt in component/prompt/index.tsx"]
    PromptInfo["PromptInfo"]
    PromptRef["PromptRef"]
    Composer["Composer in routes/session/composer"]
    Session["Session in routes/session/index.tsx"]
    Keymap["Keymap commands"]
    Data["useData"]
    Client["useClient"]

    UserText --> Prompt
    Prompt --> PromptInfo
    Prompt --> PromptRef
    Prompt --> Composer
    Composer --> Session
    Prompt --> Keymap
    Prompt --> Data
    Data --> Client
```

Sources: `[packages/tui/src/component/prompt/index.tsx:14-60]()`, `[packages/tui/src/component/prompt/index.tsx:75-99]()`, `[packages/tui/src/routes/session/index.tsx:59-76]()`, `[packages/tui/src/routes/session/index.tsx:147-170]()`, `[packages/tui/src/context/data.tsx:11-20]()`

### Diagram: Session Transcript Data to Rendered Rows

```mermaid
graph LR
    ClientEvents["client.event and client.connection"]
    DataProvider["DataProvider"]
    SessionMessages["data.session.message.list"]
    PendingItems["data.session.pending.list"]
    CreateRows["createSessionRows"]
    Reduce["reduceSessionRows"]
    SessionRows["SessionRow store"]
    SessionView["Session in routes/session/index.tsx"]

    ClientEvents --> DataProvider
    DataProvider --> SessionMessages
    DataProvider --> PendingItems
    SessionMessages --> CreateRows
    PendingItems --> CreateRows
    CreateRows --> Reduce
    Reduce --> SessionRows
    SessionRows --> SessionView
```

Sources: `[packages/tui/src/context/data.tsx:11-20]()`, `[packages/tui/src/routes/session/rows.ts:47-80]()`, `[packages/tui/src/routes/session/index.tsx:100-112]()`, `[packages/tui/src/routes/session/index.tsx:147-170]()`

For component and dialog details, see [TUI Components & Dialogs](#5.2.1).

Sources: `[packages/tui/src/routes/session/index.tsx:59-76]()`, `[packages/tui/src/routes/session/index.tsx:100-112]()`, `[packages/tui/src/routes/session/index.tsx:147-170]()`, `[packages/tui/src/routes/session/rows.ts:47-80]()`, `[packages/tui/src/component/prompt/index.tsx:14-60]()`, `[packages/tui/src/component/prompt/index.tsx:75-99]()`

---

## 4. Feature Plugins & Mini Runtime

The TUI has a plugin context and provider, with a plugin API that exposes registered routes and slots. `PluginProvider` depends on configuration, lifecycle, client, and data contexts; plugin registrations can contribute routes, slots, and markdown renderers `[packages/tui/src/plugin/context.tsx:19-35]()`, `[packages/tui/src/plugin/context.tsx:53-67]()`, `[packages/tui/src/plugin/context.tsx:86-103]()`.

The repository also has a `packages/tui/src/mini` runtime alongside the main application runtime. This page treats it as a separate TUI surface; the listed mini-runtime files and tests are the entry points for exploring that area `[packages/tui/src/app.tsx:3-3]()`.

### Diagram: Plugin Concepts and Code Entities

```mermaid
graph LR
    PluginConfig["TUI config plugins"]
    PluginProvider["PluginProvider"]
    PluginContext["PluginContext"]
    PluginAPI["createPluginContext"]
    Routes["Registration routes"]
    Slots["Registration slots"]
    Markdown["Registration markdown"]
    PluginRoute["PluginRoute and Slot"]

    PluginConfig --> PluginProvider
    PluginProvider --> PluginContext
    PluginProvider --> PluginAPI
    PluginAPI --> Routes
    PluginAPI --> Slots
    PluginAPI --> Markdown
    Routes --> PluginRoute
    Slots --> PluginRoute
```

Sources: `[packages/tui/src/config/index.tsx:47-55]()`, `[packages/tui/src/plugin/context.tsx:53-67]()`, `[packages/tui/src/plugin/context.tsx:86-103]()`, `[packages/tui/src/app.tsx:100-103]()`

For the child-page coverage of dialogs and related UI components, see [TUI Components & Dialogs](#5.2.1).

Sources: `[packages/tui/src/config/index.tsx:47-55]()`, `[packages/tui/src/plugin/context.tsx:53-67]()`, `[packages/tui/src/plugin/context.tsx:86-103]()`, `[packages/tui/src/app.tsx:100-103]()`

---

## Child Pages

- [TUI Components & Dialogs](#5.2.1)
- [TUI Theming & Keybinds](#5.2.2)

Sources: `[packages/tui/src/app.tsx:49-50]()`, `[packages/tui/src/config/index.tsx:69-88]()`, `[packages/tui/src/config/keybind.ts:41-59]()`

---

# Page: TUI Components & Dialogs

# TUI Components & Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [packages/tui/src/attention.ts](packages/tui/src/attention.ts)
- [packages/tui/src/component/dialog-debug.tsx](packages/tui/src/component/dialog-debug.tsx)
- [packages/tui/src/component/dialog-error-details.tsx](packages/tui/src/component/dialog-error-details.tsx)
- [packages/tui/src/component/dialog-experiments.tsx](packages/tui/src/component/dialog-experiments.tsx)
- [packages/tui/src/component/dialog-highlights.tsx](packages/tui/src/component/dialog-highlights.tsx)
- [packages/tui/src/component/dialog-image-preview.tsx](packages/tui/src/component/dialog-image-preview.tsx)
- [packages/tui/src/component/dialog-mcp.tsx](packages/tui/src/component/dialog-mcp.tsx)
- [packages/tui/src/component/dialog-open.tsx](packages/tui/src/component/dialog-open.tsx)
- [packages/tui/src/component/dialog-pair.tsx](packages/tui/src/component/dialog-pair.tsx)
- [packages/tui/src/component/dialog-session-list.tsx](packages/tui/src/component/dialog-session-list.tsx)
- [packages/tui/src/component/dialog-shell-output.tsx](packages/tui/src/component/dialog-shell-output.tsx)
- [packages/tui/src/component/dialog-status.tsx](packages/tui/src/component/dialog-status.tsx)
- [packages/tui/src/component/dialog-update.tsx](packages/tui/src/component/dialog-update.tsx)
- [packages/tui/src/component/dialog-workspace-file-changes.tsx](packages/tui/src/component/dialog-workspace-file-changes.tsx)
- [packages/tui/src/component/error-component.tsx](packages/tui/src/component/error-component.tsx)
- [packages/tui/src/component/fade-in-text.tsx](packages/tui/src/component/fade-in-text.tsx)
- [packages/tui/src/component/masked-text.ts](packages/tui/src/component/masked-text.ts)
- [packages/tui/src/component/panel-host.tsx](packages/tui/src/component/panel-host.tsx)
- [packages/tui/src/component/patch-diff.tsx](packages/tui/src/component/patch-diff.tsx)
- [packages/tui/src/component/prompt/autocomplete.tsx](packages/tui/src/component/prompt/autocomplete.tsx)
- [packages/tui/src/component/reconnecting.tsx](packages/tui/src/component/reconnecting.tsx)
- [packages/tui/src/component/shimmer-text.tsx](packages/tui/src/component/shimmer-text.tsx)
- [packages/tui/src/component/spinner.tsx](packages/tui/src/component/spinner.tsx)
- [packages/tui/src/component/startup-loading.tsx](packages/tui/src/component/startup-loading.tsx)
- [packages/tui/src/context/interactivity.tsx](packages/tui/src/context/interactivity.tsx)
- [packages/tui/src/context/panel.tsx](packages/tui/src/context/panel.tsx)
- [packages/tui/src/context/update-notification.tsx](packages/tui/src/context/update-notification.tsx)
- [packages/tui/src/feature-plugins/system/diff-viewer-file-tree.tsx](packages/tui/src/feature-plugins/system/diff-viewer-file-tree.tsx)
- [packages/tui/src/feature-plugins/system/diff-viewer.tsx](packages/tui/src/feature-plugins/system/diff-viewer.tsx)
- [packages/tui/src/feature-plugins/system/notifications.ts](packages/tui/src/feature-plugins/system/notifications.ts)
- [packages/tui/src/feature-plugins/system/plugins.tsx](packages/tui/src/feature-plugins/system/plugins.tsx)
- [packages/tui/src/mini/footer.form.tsx](packages/tui/src/mini/footer.form.tsx)
- [packages/tui/src/mini/footer.permission.tsx](packages/tui/src/mini/footer.permission.tsx)
- [packages/tui/src/routes/session/dialog-fork.tsx](packages/tui/src/routes/session/dialog-fork.tsx)
- [packages/tui/src/routes/session/form.tsx](packages/tui/src/routes/session/form.tsx)
- [packages/tui/src/routes/session/permission.tsx](packages/tui/src/routes/session/permission.tsx)
- [packages/tui/src/ui/dialog-alert.tsx](packages/tui/src/ui/dialog-alert.tsx)
- [packages/tui/src/ui/dialog-confirm.tsx](packages/tui/src/ui/dialog-confirm.tsx)
- [packages/tui/src/ui/dialog-export-options.tsx](packages/tui/src/ui/dialog-export-options.tsx)
- [packages/tui/src/ui/dialog-export-result.tsx](packages/tui/src/ui/dialog-export-result.tsx)
- [packages/tui/src/ui/dialog-help.tsx](packages/tui/src/ui/dialog-help.tsx)
- [packages/tui/src/ui/dialog-prompt.tsx](packages/tui/src/ui/dialog-prompt.tsx)
- [packages/tui/src/ui/dialog-select.tsx](packages/tui/src/ui/dialog-select.tsx)
- [packages/tui/src/ui/dialog.tsx](packages/tui/src/ui/dialog.tsx)
- [packages/tui/src/util/diff.ts](packages/tui/src/util/diff.ts)
- [packages/tui/test/cli/cmd/tui/notifications.test.ts](packages/tui/test/cli/cmd/tui/notifications.test.ts)
- [packages/tui/test/cli/tui/__snapshots__/inline-tool-wrap-snapshot.test.tsx.snap](packages/tui/test/cli/tui/__snapshots__/inline-tool-wrap-snapshot.test.tsx.snap)
- [packages/tui/test/cli/tui/dialog-mcp.test.tsx](packages/tui/test/cli/tui/dialog-mcp.test.tsx)
- [packages/tui/test/cli/tui/dialog-open.test.tsx](packages/tui/test/cli/tui/dialog-open.test.tsx)
- [packages/tui/test/cli/tui/dialog-select.test.tsx](packages/tui/test/cli/tui/dialog-select.test.tsx)
- [packages/tui/test/cli/tui/diff-viewer-file-tree.test.tsx](packages/tui/test/cli/tui/diff-viewer-file-tree.test.tsx)
- [packages/tui/test/cli/tui/diff-viewer.test.tsx](packages/tui/test/cli/tui/diff-viewer.test.tsx)
- [packages/tui/test/cli/tui/form.test.tsx](packages/tui/test/cli/tui/form.test.tsx)
- [packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx](packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx)
- [packages/tui/test/cli/tui/input-scope.test.tsx](packages/tui/test/cli/tui/input-scope.test.tsx)
- [packages/tui/test/cli/tui/plugins-dialog.test.tsx](packages/tui/test/cli/tui/plugins-dialog.test.tsx)
- [packages/tui/test/component/dialog-highlights.test.tsx](packages/tui/test/component/dialog-highlights.test.tsx)
- [packages/tui/test/component/dialog-shell-output.test.tsx](packages/tui/test/component/dialog-shell-output.test.tsx)
- [packages/tui/test/component/dialog-update.test.tsx](packages/tui/test/component/dialog-update.test.tsx)
- [packages/tui/test/fixture/app.ts](packages/tui/test/fixture/app.ts)
- [packages/tui/test/interactivity.test.tsx](packages/tui/test/interactivity.test.tsx)
- [packages/tui/test/keymap-scope.test.tsx](packages/tui/test/keymap-scope.test.tsx)
- [packages/tui/test/panel.test.ts](packages/tui/test/panel.test.ts)
- [packages/tui/test/session-panel.test.tsx](packages/tui/test/session-panel.test.tsx)
- [packages/tui/test/util/added-patch.test.ts](packages/tui/test/util/added-patch.test.ts)
- [specs/v2/session.md](specs/v2/session.md)

</details>



This page documents the architecture and implementation of the Terminal User Interface (TUI) components and dialog subsystems within `packages/tui`. It covers the core generic dialog controller, specialized application dialogs (`DialogSelect`, `DialogSessionList`, `DialogOpen`, `DialogMcp`, `PluginsDialog`), the prompt autocomplete engine (`Autocomplete`), session management, notification mechanisms, the diff viewer feature plugin (`DiffViewer`), and snapshot test suites.

---

## 1. Dialog System & Concrete Dialogs

The OpenCode TUI dialog system is centered on a generic modal dialog stack controlled via the `useDialog()` hook and the `DialogSelect<T>` reusable component [packages/tui/src/ui/dialog-select.tsx:138-144] [packages/tui/src/ui/dialog-select.tsx:26-123]. This system supports fuzzy search filtering, keyboard navigation, categorized sections, and user actions. It acts as the container base for multiple domain-specific dialogs that integrate closely with the client API and session state.

### Key Dialog Components and Flows

- **`DialogSelect<T>`**: A parametrized component rendering a modal selection list with optional filtering, action bindings, and category grouping [packages/tui/src/ui/dialog-select.tsx:26-123]. It uses `fuzzysort` for fuzzy matching [packages/tui/src/ui/dialog-select.tsx:8] and manages focus reconciliation and scroll positioning.

- **`DialogSessionList`**: Displays a filterable session list optionally scoped to all projects or the current working directory [packages/tui/src/component/dialog-session-list.tsx:43-112]. It supports quick switch slots, pinned sessions, deletion confirmation, and client-side session querying with debounced search [packages/tui/src/component/dialog-session-list.tsx:41].

- **`DialogOpen`**: Provides a multi-view modal interface for opening recent sessions, browsing projects, and switching git worktrees [packages/tui/src/component/dialog-open.tsx:38-120].

- **`DialogMcp`**: Manages Model Context Protocol (MCP) integrations, allowing users to inspect connection statuses, view errors via `DialogErrorDetails`, and manage authentication states [packages/tui/src/component/dialog-mcp.tsx:36-116].

- **`PluginsDialog`**: Lists TUI and server-side plugins, showing activation state, update availability, and error diagnostics [packages/tui/src/feature-plugins/system/plugins.tsx:26-81].

- **`DialogLayout` & `DialogHeader`**: Provide consistent structure, insets, and action hints across modal dialogs [packages/tui/src/ui/dialog.tsx:92-177].

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UD["DialogSystemController"] --> DS["SelectableDialogList"]
    UD --> DP["PromptInputDialog"]
  end

  subgraph "CodeEntitySpace"
    U["useDialog()"] --> DSComp["DialogSelect<T> [packages/tui/src/ui/dialog-select.tsx:138-144]"]
    DSComp --> DSL["DialogSessionList [packages/tui/src/component/dialog-session-list.tsx:27-159]"]
    DSComp --> DO["DialogOpen [packages/tui/src/component/dialog-open.tsx:38-120]"]
    DSComp --> DMCP["DialogMcp [packages/tui/src/component/dialog-mcp.tsx:36-116]"]
    DSComp --> DPlu["PluginsDialog [packages/tui/src/feature-plugins/system/plugins.tsx:26-81]"]
  end

  DSL --> API1["client.api.session.list"]
  DO --> API2["client.api.worktree.list"]
  DMCP --> API3["client.api.experimental.mcp"]
  DPlu --> API4["client.plugin.list"]
```
Sources: `packages/tui/src/ui/dialog-select.tsx:8`, `packages/tui/src/ui/dialog-select.tsx:26-123`, `packages/tui/src/ui/dialog-select.tsx:138-144`, `packages/tui/src/component/dialog-session-list.tsx:27-159`, `packages/tui/src/component/dialog-session-list.tsx:41-112`, `packages/tui/src/component/dialog-open.tsx:38-120`, `packages/tui/src/component/dialog-mcp.tsx:36-116`, `packages/tui/src/feature-plugins/system/plugins.tsx:26-81`, `packages/tui/src/ui/dialog.tsx:92-177`

---

## 2. Autocomplete Engine

The autocomplete subsystem powers inline command and reference suggestions within prompt inputs. The central component is `Autocomplete` [packages/tui/src/component/prompt/autocomplete.tsx:75-108].

### Core Mechanisms and Data Flow

- **Trigger Detection:** Uses utility indices like `mentionTriggerIndex` and `slashTriggerIndex` to detect when to activate specific autocomplete modes (references, commands, directories) [packages/tui/src/component/prompt/autocomplete.tsx:38].

- **Search & Filtering:** Combines fuzzy text matching via `fuzzysort` [packages/tui/src/component/prompt/autocomplete.tsx:9] and adaptive frecency scores from usage statistics (`useFrecency`) [packages/tui/src/component/prompt/autocomplete.tsx:99] to rank options such as file references, skills, and agents.

- **Insertion:** Inserts selected completion text into the editable prompt, tracking bounds for decorations and updates using `input.insertText()` and extmarks [packages/tui/src/component/prompt/autocomplete.tsx:171-195].

- **Reactive Positioning:** Tracks anchor renderable positions and updates the autocomplete popup as the prompt scrolls or resizes [packages/tui/src/component/prompt/autocomplete.tsx:114-133].

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NLTrigger["PromptMentionOrSlashTrigger"] --> NLSearch["AsyncFuzzySearchAndFrecencyRanking"]
  end

  subgraph "CodeEntitySpace"
    B["mentionTriggerIndex & slashTriggerIndex [packages/tui/src/component/prompt/autocomplete.tsx:38]"] --> C["Autocomplete [packages/tui/src/component/prompt/autocomplete.tsx:75-108]"]
    C --> D["fuzzysort [packages/tui/src/component/prompt/autocomplete.tsx:9]"]
    C --> E["useFrecency [packages/tui/src/component/prompt/autocomplete.tsx:99]"]
    D & E --> F["FilteredAutocompleteOptions"]
    F --> G["TextInsertionExtmarks [packages/tui/src/component/prompt/autocomplete.tsx:171-195]"]
  end
```
Sources: `packages/tui/src/component/prompt/autocomplete.tsx:9`, `packages/tui/src/component/prompt/autocomplete.tsx:38`, `packages/tui/src/component/prompt/autocomplete.tsx:75-108`, `packages/tui/src/component/prompt/autocomplete.tsx:99`, `packages/tui/src/component/prompt/autocomplete.tsx:114-133`, `packages/tui/src/component/prompt/autocomplete.tsx:171-195`

---

## 3. Diff Viewer Feature Plugin

OpenCode provides a diff viewer plugin for reviewing session or version control code differences, accessible via the TUI [packages/tui/src/feature-plugins/system/diff-viewer.tsx:91-171].

### Design Highlights

- **Modes & Sources:** Supports diff modes including branch, committed, working changes, and last session turn with base commit selection derived lazily [packages/tui/src/feature-plugins/system/diff-viewer.tsx:80-145].

- **Resource Loading:** Uses `createResource` to fetch diffs and base commit info asynchronously, caching base lookups and reacting to mode or location changes [packages/tui/src/feature-plugins/system/diff-viewer.tsx:146-171].

- **File Tree & UI:** Implements a collapsible file tree (`DiffViewerFileTree`) with selection capabilities (`DiffFileMenu`), plus patch rendering (`PatchDiff`) and image diff support (`DiffViewerImage`) [packages/tui/src/feature-plugins/system/diff-viewer.tsx:17-30].

Sources: `packages/tui/src/feature-plugins/system/diff-viewer.tsx:17-30`, `packages/tui/src/feature-plugins/system/diff-viewer.tsx:80-145`, `packages/tui/src/feature-plugins/system/diff-viewer.tsx:146-171`

---

## 4. Testing Infrastructure & Snapshot Suites

TUI components and dialog flows are tested extensively using Bun's test framework alongside SolidJS and OpenTUI test render utilities:

- **Snapshot Testing:** Tests capture terminal render output frames to verify visual consistency for prompts, dialogs, and tool wraps [packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx:111-123].

- **Component Integration Tests:** Suites such as `dialog-select.test.tsx` mount full harnesses with theme, keymap, and dialog providers to verify option filtering, ref exposure, and keyboard interaction [packages/tui/test/cli/tui/dialog-select.test.tsx:22-90].

Sources: `packages/tui/test/cli/tui/dialog-select.test.tsx:22-90`, `packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx:111-123`

---

# Page: TUI Theming & Keybinds

# TUI Theming & Keybinds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/theme/src/tui/expand.ts](packages/theme/src/tui/expand.ts)
- [packages/theme/src/tui/index.ts](packages/theme/src/tui/index.ts)
- [packages/theme/src/tui/resolve.ts](packages/theme/src/tui/resolve.ts)
- [packages/theme/src/tui/schema.ts](packages/theme/src/tui/schema.ts)
- [packages/theme/src/tui/syntax.ts](packages/theme/src/tui/syntax.ts)
- [packages/theme/src/tui/types.ts](packages/theme/src/tui/types.ts)
- [packages/theme/src/tui/v1-migrate-new-designs.ts](packages/theme/src/tui/v1-migrate-new-designs.ts)
- [packages/theme/src/tui/v1-migrate.ts](packages/theme/src/tui/v1-migrate.ts)
- [packages/tui/src/component/command-palette.tsx](packages/tui/src/component/command-palette.tsx)
- [packages/tui/src/component/model-options.tsx](packages/tui/src/component/model-options.tsx)
- [packages/tui/src/component/session-tabs.tsx](packages/tui/src/component/session-tabs.tsx)
- [packages/tui/src/component/tab-pulse.tsx](packages/tui/src/component/tab-pulse.tsx)
- [packages/tui/src/config/v1/keybind.ts](packages/tui/src/config/v1/keybind.ts)
- [packages/tui/src/context/keymap.tsx](packages/tui/src/context/keymap.tsx)
- [packages/tui/src/context/session-tabs-model.ts](packages/tui/src/context/session-tabs-model.ts)
- [packages/tui/src/context/session-tabs.tsx](packages/tui/src/context/session-tabs.tsx)
- [packages/tui/src/context/theme.tsx](packages/tui/src/context/theme.tsx)
- [packages/tui/src/feature-plugins/system/storybook/footer.tsx](packages/tui/src/feature-plugins/system/storybook/footer.tsx)
- [packages/tui/src/feature-plugins/system/storybook/one-cell-spinner.tsx](packages/tui/src/feature-plugins/system/storybook/one-cell-spinner.tsx)
- [packages/tui/src/feature-plugins/system/storybook/session-tabs.tsx](packages/tui/src/feature-plugins/system/storybook/session-tabs.tsx)
- [packages/tui/src/mini/theme.ts](packages/tui/src/mini/theme.ts)
- [packages/tui/src/routes/session/message-navigation.ts](packages/tui/src/routes/session/message-navigation.ts)
- [packages/tui/src/theme/assets/v2/opencode.json](packages/tui/src/theme/assets/v2/opencode.json)
- [packages/tui/src/theme/assets/v2/opencode2.json](packages/tui/src/theme/assets/v2/opencode2.json)
- [packages/tui/src/theme/component.ts](packages/tui/src/theme/component.ts)
- [packages/tui/src/theme/index.ts](packages/tui/src/theme/index.ts)
- [packages/tui/src/theme/v1.ts](packages/tui/src/theme/v1.ts)
- [packages/tui/src/util/marquee.ts](packages/tui/src/util/marquee.ts)
- [packages/tui/test/cli/tui/command-palette.test.tsx](packages/tui/test/cli/tui/command-palette.test.tsx)
- [packages/tui/test/cli/tui/message-navigation.test.ts](packages/tui/test/cli/tui/message-navigation.test.ts)
- [packages/tui/test/cli/tui/theme-mode.test.tsx](packages/tui/test/cli/tui/theme-mode.test.tsx)
- [packages/tui/test/component/session-tabs-marquee.test.ts](packages/tui/test/component/session-tabs-marquee.test.ts)
- [packages/tui/test/component/session-tabs-mouse.test.tsx](packages/tui/test/component/session-tabs-mouse.test.tsx)
- [packages/tui/test/component/session-tabs-status.test.tsx](packages/tui/test/component/session-tabs-status.test.tsx)
- [packages/tui/test/component/tab-pulse.test.tsx](packages/tui/test/component/tab-pulse.test.tsx)
- [packages/tui/test/config.test.tsx](packages/tui/test/config.test.tsx)
- [packages/tui/test/context/session-tabs-model.test.ts](packages/tui/test/context/session-tabs-model.test.ts)
- [packages/tui/test/context/session-tabs.test.tsx](packages/tui/test/context/session-tabs.test.tsx)
- [packages/tui/test/keymap.test.tsx](packages/tui/test/keymap.test.tsx)
- [packages/tui/test/mini/footer.test.ts](packages/tui/test/mini/footer.test.ts)
- [packages/tui/test/mini/theme.test.ts](packages/tui/test/mini/theme.test.ts)
- [packages/tui/test/theme.test.ts](packages/tui/test/theme.test.ts)
- [packages/tui/test/theme/v2/component.test.ts](packages/tui/test/theme/v2/component.test.ts)
- [packages/tui/test/theme/v2/resolve.test.ts](packages/tui/test/theme/v2/resolve.test.ts)
- [packages/tui/test/theme/v2/select.test.ts](packages/tui/test/theme/v2/select.test.ts)
- [packages/tui/test/theme/v2/types.typecheck.ts](packages/tui/test/theme/v2/types.typecheck.ts)
- [packages/tui/test/theme/v2/v1-migrate.test.ts](packages/tui/test/theme/v2/v1-migrate.test.ts)
- [packages/tui/test/util/marquee.test.ts](packages/tui/test/util/marquee.test.ts)

</details>



## Purpose & Scope

This page documents the technical implementation of the Terminal User Interface (TUI) theming and keybinding subsystems in OpenCode. It covers the `packages/theme` TUI theme schema, v1 migration rules, token resolution pipelines, the SolidJS theme context, and the `packages/tui` keybinding configuration schema centered around the leader-key model.

Sources: [packages/tui/src/context/theme.tsx:1-125](), [packages/tui/src/config/v1/keybind.ts:1-35]()

---

## Theme Schema, Resolution & V1 Migration (`packages/theme`)

The theme layer specifies structure and validation for color tokens, syntax highlighting styles, and UI surface styling.

- **Schema Definition**: The theme schema validates theme definitions to ensure structural consistency and correctness of color tokens and surface styles (`packages/theme/src/tui/schema.ts`()).
- **Resolution**: The pipeline resolves user-supplied themes by merging base themes like `opencode` with user overrides, producing a fully resolved `ResolvedTheme` object with concrete `RGBA` colors for terminal rendering (`packages/theme/src/tui/resolve.ts`()).
- **V1 Migration**: Legacy theme documents in version 1 format are automatically migrated to the v2 schema using the `migrateV1` function (`packages/theme/src/tui/v1-migrate.ts`()). This migration includes semantic mapping of legacy color tokens to the new format's hues, categorical colors, and syntax styles, as tested in `[packages/tui/test/theme/v2/v1-migrate.test.ts:1-61]()`.

### Data Flow

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserThemeReq["User specifies v1/v2 theme or custom JSON configuration"]
    end

    subgraph "Code Entity Space"
        LegacyInput["Legacy v1 Theme JSON\n(ThemeV1Json)"]
        UserThemeReq -->|Either| LegacyInput
        LegacyInput --> V1Migrate["migrateV1()\n(packages/theme/src/tui/v1-migrate.ts)"]
        UserThemeReq -->|Or Direct| ParseTheme["parseTheme()\n(packages/tui/src/theme/index.ts:69-79)"]
        V1Migrate --> ParseTheme
        ParseTheme --> ResolveThemeDoc["resolveThemeDocument()\n(packages/theme/src/tui/index.ts)"]
        ResolvedTheme["ResolvedTheme\n(packages/theme/src/tui/types.ts)"]
        ResolveThemeDoc --> ResolvedTheme
        ResolvedTheme --> ComponentTheme["createComponentTheme()\n(packages/tui/src/theme/component.ts)"]
    end
```
Sources: [packages/tui/src/context/theme.tsx:1-10](), [packages/theme/src/tui/v1-migrate.ts](), [packages/theme/src/tui/schema.ts](), [packages/theme/src/tui/resolve.ts](), [packages/tui/src/theme/index.ts:69-79](), [packages/tui/src/theme/component.ts:1-8](), [packages/tui/test/theme/v2/v1-migrate.test.ts:1-61]()

---

## Theme Context & State Management (`packages/tui/src/context/theme.tsx`)

The SolidJS theme context provides a reactive store and lifecycle management for theme state, exposed via a context (`ThemeProvider`) that wraps the TUI components (`packages/tui/src/context/theme.tsx:123-142`()).

### Core Responsibilities

- **Mode and Theme Selection**: Tracks `mode` states (`dark`, `light`, or `system`) and the currently active theme name (`store.active`) (`packages/tui/src/context/theme.tsx:113-118`()).
- **Locking and Override**: The theme mode can be pinned by user configuration to either dark or light mode (`store.lock`), otherwise it follows system preferences via renderer queries (`packages/tui/src/context/theme.tsx:135-159`()).
- **Theme Discovery and Subscription**: Uses a `ThemeSource` (e.g., file system discovery) for discovering custom theme definitions and supports dynamic refresh via `SIGUSR2` (`packages/tui/src/context/theme.tsx:63-76`()).
- **Terminal Palette Integration**: For `system` mode, queries the terminal renderer to detect the active CLI palette (16 colors) and synthesizes a matching theme. It caches and persists this palette (`packages/tui/src/context/theme.tsx:177-214`()).

### Reactive Data Flow

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        SwitchTheme["User triggers theme change (UI, config, command)"]
    end

    subgraph "Code Entity Space"
        SwitchTheme --> ThemeContext["ThemeProvider State Store\n(packages/tui/src/context/theme.tsx:113-118)"]
        ThemeContext --> DiscoverThemes["ThemeSource.discover()\n(packages/tui/src/context/theme.tsx:68-76)"]
        ThemeContext --> SetSystemTheme["setSystemTheme()\n(packages/tui/src/theme/index.ts:93-96)"]
        SetSystemTheme --> Renderer["useRenderer()\n(@opentui/solid)"]
        Renderer --> Paint["Terminal Viewport Repaint"]
    end
```
Sources: [packages/tui/src/context/theme.tsx:63-118](), [packages/tui/src/context/theme.tsx:135-214](), [packages/tui/src/theme/index.ts:93-96]()

---

## Keybind Configuration & Leader-Key Model (`packages/tui/src/config/v1/keybind.ts`)

The TUI keybinding system maps keyboard event sequences to internal action commands, supporting single and multi-key bindings with a configurable leader key mechanism (`packages/tui/src/config/v1/keybind.ts:1-35`()).

### Key Concepts

- **Binding Schema**: The keybind schema accepts simple strings (e.g., `"ctrl+x"`), objects with detailed keystroke and event modifiers (`KeyStroke`), arrays of items, or explicit `false`/`none` disabling. This is defined by `BindingValueSchema` (`packages/tui/src/config/v1/keybind.ts:28-34`()).
- **Leader Key**: A configurable leader key (default `"ctrl+x"`) acts as a prefix (`packages/tui/src/config/v1/keybind.ts:41`). After pressing the leader key, subsequent keypresses are interpreted as leader sequences within a timeout window (`leader.timeout` in `packages/tui/test/config.test.tsx:21-43`()).
- **Default Keybinds**: The `Definitions` object enumerates all recognized commands and their default key assignments, including session tab management, editor commands, application controls, and debugging aids (`packages/tui/src/config/v1/keybind.ts:45-131`()).

### Example Default Bindings

| Action | Default Binding(s) | Description |
|---|---|---|
| `leader` | `ctrl+x` | Leader key used for multi-key combos |
| `session_new` | `<leader>n` | Create a new session |
| `session_tab_next` | `ctrl+tab,alt+down` | Switch to next tab |
| `session_tab_close` | `<leader>w` | Close current tab |
| `app_exit` | `ctrl+c,ctrl+d,<leader>q` | Exit the application |

Sources: [packages/tui/src/config/v1/keybind.ts:28-131](), [packages/tui/test/config.test.tsx:21-43]()

---

## Integration Overview

Both theme and keybind systems integrate into TUI contexts enabling reactive usage:

- Themes are provided via `ThemeProvider` which resolves colors and tokens dynamically (`packages/tui/src/context/theme.tsx:123-214`()).
- Keybinds are configured via the TUI configuration schema (`packages/tui/test/config.test.tsx:79-90`) and parsed/migrated from v1 definitions (`packages/tui/src/config/v1/keybind.ts`).
- User interaction is handled by key event dispatchers that interpret keybinds, including leader sequences, and execute corresponding application commands.

```mermaid
flowchart LR
  Themes["Theme Provider\n(packages/tui/src/context/theme.tsx)"] --> TUI["TUI Components & Renderer"]
  Keybinds["Keybind Config & Parsing\n(packages/tui/src/config/v1/keybind.ts)"] --> InputHandler["Input Event Handler\n(@opentui/solid)"]
  InputHandler --> TUI
  TUI --> Renderer["Render Terminal Output"]
```
Sources: [packages/tui/src/context/theme.tsx:123-214](), [packages/tui/src/config/v1/keybind.ts:1-131](), [packages/tui/test/config.test.tsx:79-90]()

---

# Summary Table

| Aspect | Location / Module | Notes |
|---|---|---|
| Theme Schema | `packages/theme/src/tui/schema.ts` | Validation and parsing |
| V1 Migration | `packages/theme/src/tui/v1-migrate.ts` | Migrate legacy theme JSON |
| Theme Resolution | `packages/theme/src/tui/resolve.ts` | Produce resolved theme tokens |
| Theme Context Provider | `packages/tui/src/context/theme.tsx` | Reactive theme management & palette |
| Keybind Schema & Defaults | `packages/tui/src/config/v1/keybind.ts` | Key binding definitions & leader key |
| Keybind Config Resolve | `packages/tui/test/config.test.tsx` | Merge config and apply leader-timeout |

Sources:
[packages/tui/src/context/theme.tsx:1-125](),
[packages/theme/src/tui/v1-migrate.ts](),
[packages/theme/src/tui/schema.ts](),
[packages/theme/src/tui/resolve.ts](),
[packages/tui/src/config/v1/keybind.ts:1-131](),
[packages/tui/test/config.test.tsx:21-90]()

---

# Page: ACP (Agent Client Protocol)

# ACP (Agent Client Protocol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/acp/agent.ts](packages/cli/src/acp/agent.ts)
- [packages/cli/src/acp/catalog.ts](packages/cli/src/acp/catalog.ts)
- [packages/cli/src/acp/config-option.ts](packages/cli/src/acp/config-option.ts)
- [packages/cli/src/acp/connection.ts](packages/cli/src/acp/connection.ts)
- [packages/cli/src/acp/content.ts](packages/cli/src/acp/content.ts)
- [packages/cli/src/acp/elicitation.ts](packages/cli/src/acp/elicitation.ts)
- [packages/cli/src/acp/error.ts](packages/cli/src/acp/error.ts)
- [packages/cli/src/acp/permission.ts](packages/cli/src/acp/permission.ts)
- [packages/cli/src/acp/service.ts](packages/cli/src/acp/service.ts)
- [packages/cli/src/acp/sessions.ts](packages/cli/src/acp/sessions.ts)
- [packages/cli/src/acp/tool.ts](packages/cli/src/acp/tool.ts)
- [packages/cli/src/acp/translate.ts](packages/cli/src/acp/translate.ts)
- [packages/cli/src/acp/turn.ts](packages/cli/src/acp/turn.ts)
- [packages/cli/test/acp/background-turn.subprocess.test.ts](packages/cli/test/acp/background-turn.subprocess.test.ts)
- [packages/cli/test/acp/catalog.test.ts](packages/cli/test/acp/catalog.test.ts)
- [packages/cli/test/acp/compaction.test.ts](packages/cli/test/acp/compaction.test.ts)
- [packages/cli/test/acp/elicitation.test.ts](packages/cli/test/acp/elicitation.test.ts)
- [packages/cli/test/acp/error.test.ts](packages/cli/test/acp/error.test.ts)
- [packages/cli/test/acp/permission.test.ts](packages/cli/test/acp/permission.test.ts)
- [packages/cli/test/acp/prompt-content.subprocess.test.ts](packages/cli/test/acp/prompt-content.subprocess.test.ts)
- [packages/cli/test/acp/prompt.test.ts](packages/cli/test/acp/prompt.test.ts)
- [packages/cli/test/acp/session.test.ts](packages/cli/test/acp/session.test.ts)
- [packages/cli/test/acp/subprocess.ts](packages/cli/test/acp/subprocess.ts)
- [packages/cli/test/acp/translate.test.ts](packages/cli/test/acp/translate.test.ts)
- [packages/cli/test/acp/turn.test.ts](packages/cli/test/acp/turn.test.ts)
- [packages/cli/test/acp/wire-fixture.ts](packages/cli/test/acp/wire-fixture.ts)

</details>



The Agent Client Protocol (ACP) subsystem, located in `packages/cli/src/acp/`, implements a JSON-RPC-based agent server that facilitates communication between external editors/IDEs (such as Zed, JetBrains, and Neovim) and the OpenCode core. It manages session lifecycle, capability negotiation, user prompt turns, permissions, catalog fetching, and integrates with the Zed editor environment. ACP abstracts the internal OpenCode session and event model into a protocol understandable by client editors, providing robust control over AI agent-driven coding workflows.

Sources:
[packages/cli/src/acp/agent.ts:26-130](),
[packages/cli/src/acp/service.ts:50-66]()

---

## Core Architecture & Module Organization

ACP is built with a modular Effect-based architecture using the Effect library for concurrency and error management. The key modules and their responsibilities are:

- **`ACP.Agent` (`packages/cli/src/acp/agent.ts`)**: Entrypoint that instantiates the ACP agent application, registering JSON-RPC handlers for methods like `initialize`, `authenticate`, and session commands. It binds to an underlying stream and maps RPC calls into calls to the core service [packages/cli/src/acp/agent.ts:26-130]().

- **`ACPService.Interface` (`packages/cli/src/acp/service.ts`)**: Implements the main business logic for session management (create, load, resume, fork), authentication, configuration option setting, and prompt handling. It acts as a façade to the OpenCode client, catalog, sessions, and turn management [packages/cli/src/acp/service.ts:50-66]().

- **`ACPTurn.Interface` (`packages/cli/src/acp/turn.ts`)**: Controls prompt turns, handling the subscription to OpenCode events, maintaining the lifecycle of prompt requests, cancellations, and background draining. It manages concurrency and interprets event outputs into protocol messages [packages/cli/src/acp/turn.ts:32-44]().

- **`ACPTranslate` (`packages/cli/src/acp/translate.ts`)**: The translation layer responsible for folding OpenCode core events into ACP protocol outputs. It maintains turn state and provides structured outputs such as session updates, child session updates, permission requests, and form interactions [packages/cli/src/acp/translate.ts:49-83]().

- **`ACPSessions.Interface` (`packages/cli/src/acp/sessions.ts`)**: Maps ACP session identifiers to internal OpenCode sessions with associated directory contexts, tracks selections of models and modes, and manages MCP server registrations. Handles attach/detach lifecycles [packages/cli/src/acp/sessions.ts:21-32]().

- **`ACPCatalog.Interface` (`packages/cli/src/acp/catalog.ts`)**: Discovers and caches AI models, agents (modes), and commands available in the workspace, automatically reloading on update events. Provides concurrency-safe catalog reads and subscriptions [packages/cli/src/acp/catalog.ts:25-29]().

- **`ACPPermission` (`packages/cli/src/acp/permission.ts`)**: Bridges permission requests from OpenCode into ACP permission dialogs by computing file diffs previews and communicating with the client to approve or reject actions like tool executions or file modifications [packages/cli/src/acp/permission.ts:47-81]().

- **`ACPConnection.Interface` (`packages/cli/src/acp/connection.ts`)**: Handles low-level JSON-RPC message management, including writing notifications, request-permission RPCs, and tracking request completions for confirmation messages [packages/cli/src/acp/connection.ts:20-30]().

### Architecture Overview (Natural Language to Code Entity Space)

Title: ACP Architecture and Component Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    IDEUser["User initiates session or sends prompt in Editor"]
    EditorIDE["External Editor (Zed, JetBrains, Neovim)"]
  end

  subgraph "Code Entity Space"
    Agent["ACP.Agent (packages/cli/src/acp/agent.ts)"]
    Service["ACPService.Interface (packages/cli/src/acp/service.ts)"]
    Sessions["ACPSessions.Interface (packages/cli/src/acp/sessions.ts)"]
    Catalog["ACPCatalog.Interface (packages/cli/src/acp/catalog.ts)"]
    Turn["ACPTurn.Interface (packages/cli/src/acp/turn.ts)"]
    Connection["ACPConnection.Interface (packages/cli/src/acp/connection.ts)"]
    OpenCodeClient["OpenCodeClient (@opencode/client/effect)"]
  end

  IDEUser -->|Interacts| EditorIDE
  EditorIDE -->|JSON-RPC stdio stream| Agent
  Agent --> Service
  Service -->|newSession/loadSession| Sessions
  Service -->|catalog.get/reload| Catalog
  Service -->|prompt/cancel| Turn
  Sessions -->|mcp.add| OpenCodeClient
  Catalog -->|model/agent/command.list| OpenCodeClient
  Turn -->|event.subscribe| OpenCodeClient
  Connection -->|notify/request| EditorIDE
```

Sources:
[packages/cli/src/acp/agent.ts:26-130](),
[packages/cli/src/acp/service.ts:50-66](),
[packages/cli/src/acp/turn.ts:32-44](),
[packages/cli/src/acp/sessions.ts:21-32](),
[packages/cli/src/acp/catalog.ts:25-29](),
[packages/cli/src/acp/permission.ts:47-81](),
[packages/cli/src/acp/connection.ts:20-30]()

---

## Session Lifecycle & Capability Negotiation

When an external editor connects, it sends an `initialize` request that informs the ACP server about client capabilities and requests the server's capabilities and authentication methods. The ACP server responds with support information, including session management abilities and available authentication (usually a terminal-based login flow) [packages/cli/src/acp/service.ts:120-146]().

The ACP server manages sessions keyed by canonical directory paths and session IDs. The service maintains strict ownership, ensuring sessions belong to the declared working directory (validated on load) [packages/cli/src/acp/service.ts:98-104]().

### Session Management Operations

- **New Session**: Creates a new session in the specified directory, validates additional directories and MCP servers, and attaches it to internal state for tracking [packages/cli/src/acp/service.ts:53]().

- **Load Session**: Loads an existing session with paginated replay of historic messages via the underlying OpenCode client. Ensures the requested working directory matches session location [packages/cli/src/acp/service.ts:54, 98-104]().

- **Resume / Fork Session**: Allows for resuming sessions without replay and forking existing sessions to create new ones; these do not replay messages to improve performance [packages/cli/test/acp/session.test.ts:53-114]().

### Session Mapping

`ACPSessions` maintains an in-memory mapping from ACP session IDs to internal OpenCode sessions and tracks selected models and modes (agents). It handles MCP tool registrations by deduplicating per session and config [packages/cli/src/acp/sessions.ts:42-154]().

Title: ACP Session and MCP Mapping

```mermaid
graph TD
  subgraph "Code Entity Space"
    ACP["ACP Session ID & cwd"]
    Attached["ACPSessions.Attached { id, cwd, selection }"]
    SessionInfo["Session.Info (OpenCode schema)"]
    MCPReg["Registered MCP Servers per session"]

    ACP --> Attached
    Attached --> SessionInfo
    Attached --> MCPReg
  end
```

Sources:
[packages/cli/src/acp/service.ts:98-160](),
[packages/cli/src/acp/sessions.ts:42-154](),
[packages/cli/test/acp/session.test.ts:53-114]()

---

## Turn Management & Event Translation Layer

`ACPTurn` manages prompt turns by subscribing to the OpenCode core event stream and maintains state per turn using a fold over incoming events implemented in `ACPTranslate.fold` [packages/cli/src/acp/turn.ts:32-117](), [packages/cli/src/acp/translate.ts:95-137]().

### Turn Lifecycle

- When a prompt is received, `ACPTurn` opens a turn context that subscribes to events on the OpenCode client, queues permission ask requests, and tracks cancellations.
- Each event updates the turn state, producing outputs such as session updates, child session updates, permission requests, and form interactions.
- Turn cancellation triggers cleanup and draining of background tasks.
- Implements retries, compaction tracking, and child session tracking.

### Prompt Turn Flow (Natural Language to Code Entity Space)

Title: Prompt Turn Execution and Event Translation

```mermaid
graph TD
  subgraph "Natural Language Space"
    EditorPrompt["User types prompt in editor"]
    AssistantOutput["Assistant thoughts, messages & tool execution"]
  end

  subgraph "Code Entity Space"
    TurnPrompt["ACPTurn.prompt (packages/cli/src/acp/turn.ts)"]
    EventSub["OpenCodeClient.event.subscribe"]
    TranslateFold["ACPTranslate.fold (packages/cli/src/acp/translate.ts)"]
    SessionUpdate["ACPConnection.sessionUpdate"]
    PermissionAsk["ACPPermission.ask (packages/cli/src/acp/permission.ts)"]
  end

  EditorPrompt --> TurnPrompt
  TurnPrompt --> EventSub
  EventSub --> TranslateFold
  TranslateFold --> SessionUpdate
  TranslateFold --> PermissionAsk
  PermissionAsk --> SessionUpdate
  SessionUpdate --> AssistantOutput
```

Sources:
[packages/cli/src/acp/turn.ts:32-117](),
[packages/cli/src/acp/translate.ts:95-137]()

---

## Permission Handling Integration

ACP intercepts permission events (`permission.asked`) emitted by OpenCode core for sensitive tool executions or file modifications. The permissions module computes preview diffs using file system snapshots and patch parsing to help the user decide whether to allow or reject actions.

Key steps include:
- Decode the tool input and compute file diff previews for display [packages/cli/src/acp/permission.ts:47-53]().
- Compose a permission request wrapped as a `pendingToolCall` with metadata such as title and content previews [packages/cli/src/acp/permission.ts:54-69]().
- Issue a `requestPermission` RPC to the external editor client [packages/cli/src/acp/permission.ts:60-71]().
- Process user reply (`once`, `always`, `reject`), relaying the response back to the core [packages/cli/src/acp/permission.ts:72-81]().

### Permission Flow Diagram

Title: Permission Evaluation and Dispatch

```mermaid
graph TD
  subgraph "Natural Language Space"
    AgentExec["Agent attempts sensitive tool execution"]
    IDEUI["Editor UI requests permission approval from user"]
  end

  subgraph "Code Entity Space"
    Event["OpenCodeEvent: permission.asked"]
    PermissionAsk["ACPPermission.ask (packages/cli/src/acp/permission.ts)"]
    RequestRPC["ACPConnection.requestPermission"]
    UserReply["User decision (once, always, reject)"]
    ResponseSend["ACPPermission.respond (packages/cli/src/acp/permission.ts)"]
  end

  AgentExec --> Event
  Event --> PermissionAsk
  PermissionAsk --> RequestRPC
  RequestRPC --> IDEUI
  IDEUI --> UserReply
  UserReply --> ResponseSend
```

Sources:
[packages/cli/src/acp/permission.ts:47-81]()

---

## Catalog & Configuration System

The catalog subsystem tracks the available AI models, agent modes, and commands for a given working directory. It caches responses from the OpenCode client and auto-reloads on pertinent events (`model.updated`, `agent.updated`, `command.updated`).

- Uses a `Semaphore` and `SubscriptionRef` to serialize catalog reloads and propagate changes reactively [packages/cli/src/acp/catalog.ts:31-37]().
- Supports getting the current catalog snapshot, reloading on demand, and subscribing to catalog changes as a stream [packages/cli/src/acp/catalog.ts:25-29, 41-125]().
- Provides a function to find matching models based on provider ID and model ID [packages/cli/src/acp/catalog.ts:21-23]().
- Builtin commands like `compact` are statically declared and merged with dynamically loaded commands [packages/cli/src/acp/catalog.ts:9-11]().

Title: Catalog Subscription and Refresh Architecture

```mermaid
graph TD
  subgraph "Code Entity Space"
    CatalogReq["ACPCatalog.Interface.get(cwd)"]
    Cache["SubscriptionRef<Catalog>"]
    ReloadLock["Semaphore.Semaphore Lock"]
    ClientCalls["OpenCodeClient model/agent/command.list"]
    EventStream["OpenCodeClient.event.subscribe"]

    CatalogReq -->|cache hit| Cache
    CatalogReq -->|cache miss| ReloadLock
    ReloadLock --> ClientCalls
    ClientCalls --> Cache
    EventStream -->|on update events| ReloadLock
  end
```

Sources:
[packages/cli/src/acp/catalog.ts:9-11](),
[packages/cli/src/acp/catalog.ts:21-23](),
[packages/cli/src/acp/catalog.ts:25-29](),
[packages/cli/src/acp/catalog.ts:31-37](),
[packages/cli/src/acp/catalog.ts:41-125]()

---

# Summary

The ACP system in `packages/cli/src/acp` is a comprehensive JSON-RPC server implementation that exposes OpenCode's AI agent capabilities and session management to external editors. It abstracts and translates complex event streams and stateful interactions into a protocol-friendly format with full support for session lifecycle, capability negotiation, turn management, permission control with previews, and dynamic catalog integration. Leveraging Effect-based concurrency, ACP provides robust, cancellable, and concurrent interactions suited for high-performance editor integrations such as Zed.

Sources:
[packages/cli/src/acp/agent.ts:26-130](),
[packages/cli/src/acp/service.ts:50-160](),
[packages/cli/src/acp/turn.ts:32-117](),
[packages/cli/src/acp/translate.ts:95-137](),
[packages/cli/src/acp/sessions.ts:15-154](),
[packages/cli/src/acp/permission.ts:47-81](),
[packages/cli/src/acp/catalog.ts:9-125](),
[packages/cli/src/acp/connection.ts:20-30](),
[packages/cli/test/acp/session.test.ts:53-114]()

---

# Page: Process Daemon & PTY

# Process Daemon & PTY

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/persistent-pty/daemon.ts](packages/core/src/persistent-pty/daemon.ts)
- [packages/core/src/persistent-pty/index.ts](packages/core/src/persistent-pty/index.ts)
- [packages/core/test/fixture/persistent-pty-daemon.ts](packages/core/test/fixture/persistent-pty-daemon.ts)
- [packages/core/test/persistent-pty-daemon.test.ts](packages/core/test/persistent-pty-daemon.test.ts)
- [packages/core/test/persistent-pty-session.test.ts](packages/core/test/persistent-pty-session.test.ts)
- [packages/core/test/shell-daemon.test.ts](packages/core/test/shell-daemon.test.ts)
- [packages/core/test/shell-restart.test.ts](packages/core/test/shell-restart.test.ts)
- [packages/process-daemon/Cargo.lock](packages/process-daemon/Cargo.lock)
- [packages/process-daemon/Cargo.toml](packages/process-daemon/Cargo.toml)
- [packages/process-daemon/README.md](packages/process-daemon/README.md)
- [packages/process-daemon/SPEC.md](packages/process-daemon/SPEC.md)
- [packages/process-daemon/npm/index.js](packages/process-daemon/npm/index.js)
- [packages/process-daemon/npm/package.json](packages/process-daemon/npm/package.json)
- [packages/process-daemon/script/npm-packages.mjs](packages/process-daemon/script/npm-packages.mjs)
- [packages/process-daemon/src/client.rs](packages/process-daemon/src/client.rs)
- [packages/process-daemon/src/daemon.rs](packages/process-daemon/src/daemon.rs)
- [packages/process-daemon/src/daemon/server.rs](packages/process-daemon/src/daemon/server.rs)
- [packages/process-daemon/src/daemon/sweep.rs](packages/process-daemon/src/daemon/sweep.rs)
- [packages/process-daemon/src/daemon/unix.rs](packages/process-daemon/src/daemon/unix.rs)
- [packages/process-daemon/src/daemon/windows.rs](packages/process-daemon/src/daemon/windows.rs)
- [packages/process-daemon/src/protocol.rs](packages/process-daemon/src/protocol.rs)
- [packages/process-daemon/src/service.rs](packages/process-daemon/src/service.rs)
- [packages/process-daemon/src/service/pipe.rs](packages/process-daemon/src/service/pipe.rs)
- [packages/process-daemon/src/service/pipe/unix.rs](packages/process-daemon/src/service/pipe/unix.rs)
- [packages/process-daemon/src/service/pipe/windows.rs](packages/process-daemon/src/service/pipe/windows.rs)
- [packages/process-daemon/src/transport/mod.rs](packages/process-daemon/src/transport/mod.rs)
- [packages/process-daemon/src/transport/unix.rs](packages/process-daemon/src/transport/unix.rs)
- [packages/process-daemon/src/transport/windows.rs](packages/process-daemon/src/transport/windows.rs)
- [packages/process-daemon/tests/ownership.rs](packages/process-daemon/tests/ownership.rs)
- [packages/process-daemon/tests/pipe_windows.rs](packages/process-daemon/tests/pipe_windows.rs)
- [packages/process-daemon/tests/runtime.rs](packages/process-daemon/tests/runtime.rs)
- [packages/process-daemon/tests/service.rs](packages/process-daemon/tests/service.rs)
- [packages/process-daemon/tests/support/resize_fixture.rs](packages/process-daemon/tests/support/resize_fixture.rs)
- [packages/process-daemon/tests/windows-daemon.rs](packages/process-daemon/tests/windows-daemon.rs)
- [packages/server/src/handlers/persistent-pty.ts](packages/server/src/handlers/persistent-pty.ts)
- [packages/server/test/persistent-pty.test.ts](packages/server/test/persistent-pty.test.ts)

</details>



## Purpose and Scope
This page documents the architecture and implementation of `packages/process-daemon`, the Rust-based persistent PTY and process management daemon, its distribution via platform-specific npm packages (`@opencode/pty`), and its integration into OpenCode's core persistent PTY bindings (`packages/core/src/persistent-pty`), server handlers (`packages/server/src/handlers/persistent-pty.ts`), shell tooling, and desktop sidecar usage (`packages/desktop`).

---

## 1. Rust Daemon Architecture & Terminal Engine
The process daemon (`packages/process-daemon`) is a high-performance Rust service responsible for managing pseudo-terminals (PTYs) and background pipe processes, capturing input/output streams reliably across process restarts, and executing shell workloads. It leverages `portable-pty` for cross-platform PTY management and a Ghostty VT-derived terminal state engine (`links = "ghostty-vt"`) to maintain authoritative terminal state, handle ANSI escape sequences, window sizing, and screen state buffers [packages/process-daemon/Cargo.toml:1-10](), [packages/process-daemon/README.md:7-18]().

Every terminal has isolated blocking I/O and actor threads so that one terminal cannot block the service or another terminal [packages/process-daemon/README.md:9-13](). Distribution across platforms is structured via scoped npm packages managed in `packages/process-daemon/npm/package.json` [packages/process-daemon/npm/package.json:1-40]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["RustPersistentDaemon"]
        B["GhosttyTerminalEngine"]
        C["PlatformNpmDistribution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["CargoToml[\"packages/process-daemon/Cargo.toml\"]"]:::file
        E["NpmPackageJson[\"packages/process-daemon/npm/package.json\"]"]:::file
        F["DaemonServer[\"packages/process-daemon/src/daemon/server.rs\"]"]:::file
    end

    A -->|"configured by"| D
    B -->|"embedded via links"| D
    C -->|"declared in"| E
    D -->|"spawned by"| F

    classDef file fill:#none,stroke:#000,stroke-width:1px;
```

**Sources:**
- `packages/process-daemon/Cargo.toml:1-10`
- `packages/process-daemon/npm/package.json:1-40`
- `packages/process-daemon/README.md:7-18`

---

## 2. Transports & Communication Protocol
The daemon communicates with local clients over a private authenticated byte stream (Unix domain sockets or Windows named pipes) protected by an atomic registration file (`service.json`) and instance tokens [packages/process-daemon/README.md:14-25]().

### Transport Implementation
- **Windows Backend**: Uses full-duplex, overlapped byte-mode named pipes (`packages/process-daemon/src/transport/windows.rs`), rejecting remote clients and securing handles with current-user access controls [packages/process-daemon/src/transport/windows.rs:1-80](), [packages/process-daemon/README.md:73-84]().
- **Unix Backend**: Uses domain sockets with file locking and registration verification [packages/process-daemon/README.md:14-25]().
- **Server Loop**: The daemon loop coordinates incoming connections, background sweeps, and ownership handoffs (`packages/process-daemon/src/daemon/server.rs`) [packages/process-daemon/src/daemon/server.rs:21-37]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        G["NamedPipeListener"]
        H["UnixSocketListener"]
        I["WireProtocolDispatcher"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        J["WindowsTransport[\"packages/process-daemon/src/transport/windows.rs\"]"]:::file
        K["DaemonServer[\"packages/process-daemon/src/daemon/server.rs\"]"]:::file
        L["DaemonTransportSchema[\"packages/core/src/persistent-pty/daemon.ts\"]"]:::file
    end

    G --> J
    K --> J
    K -->|"dispatches"| L
    I --> L

    classDef file fill:#none,stroke:#000,stroke-width:1px;
```

**Sources:**
- `packages/process-daemon/src/transport/windows.rs:1-80`
- `packages/process-daemon/src/daemon/server.rs:21-37`
- `packages/process-daemon/README.md:14-25`

---

## 3. Core Persistent PTY Bindings & TypeScript API
OpenCode interacts with the daemon through Effect-based services in `packages/core/src/persistent-pty/index.ts` and `packages/core/src/persistent-pty/daemon.ts`.

### Key Error Classes and Types
- `UnavailableError`: The daemon could not be reached or started; the request never ran [packages/core/src/persistent-pty/index.ts:61-64]().
- `RequestError`: The daemon rejected the request or its reply was lost [packages/core/src/persistent-pty/index.ts:66-69]().
- `NotFoundError` / `ProcessNotFoundError`: Target PTY or process ID does not exist [packages/core/src/persistent-pty/index.ts:71-78]().
- `DaemonError`: Tagged error covering connect, response, registration, and protocol errors [packages/core/src/persistent-pty/daemon.ts:182-186]().

The interface exposes methods for listing, getting, creating, writing, resizing, snapshotting, and managing pipe processes (`createPipe`, `waitPipe`) [packages/core/src/persistent-pty/index.ts:129-183]().

**Sources:**
- `packages/core/src/persistent-pty/index.ts:41-183`
- `packages/core/src/persistent-pty/daemon.ts:182-190`

---

## 4. Server Handlers & Endpoints
The HTTP/Effect API surface in `packages/server/src/handlers/persistent-pty.ts` maps incoming server requests (such as `persistentPty.read`, `persistentPty.create`, `persistentPty.connectToken`, and WebSocket terminal sockets) to operations on the `PersistentPty.Service` [packages/server/src/handlers/persistent-pty.ts:26-100]().

```typescript
// Example snippet mapping persistent PTY errors in server handlers
.handle(
  "persistentPty.create",
  Effect.fn(function* (ctx) {
    return {
      data: yield* pty
        .create(ctx.params.sessionID, {
          command: ctx.payload.command,
          args: ctx.payload.args,
          cwd: ctx.payload.cwd,
          title: ctx.payload.title,
          env: ctx.payload.env,
          cols: ctx.payload.size?.cols,
          rows: ctx.payload.size?.rows,
        })
        .pipe(
          Effect.catchTags({
            "PersistentPty.InvalidCwdError": (error) =>
              new InvalidRequestError({ message: error.message, kind: "invalid_cwd", field: "cwd" }),
            "PersistentPty.UnavailableError": unavailable,
          }),
        ),
    }
  }),
)
```

**Sources:**
- `packages/server/src/handlers/persistent-pty.ts:26-94`
- `packages/server/src/handlers/persistent-pty.ts:132-157`

---

## 5. Shell Tooling, Pipes & Desktop Integration
Beyond interactive PTY terminals, the daemon manages non-interactive background commands via pipe processes (`createPipe`) where output is directed to a file path and monitored without a terminal emulator wrapper [packages/process-daemon/SPEC.md:132-146](), [packages/core/test/persistent-pty-session.test.ts:114-122]().

In the desktop application (`packages/desktop`) and CLI server processes, the daemon runs as a persistent sidecar managed through the core lifecycle bindings.

**Sources:**
- `packages/process-daemon/SPEC.md:132-146`
- `packages/core/test/persistent-pty-session.test.ts:114-122`

---

## 6. Testing and Verification
Persistent PTY behaviors, session cleanup, renames, and pipe process handoffs are verified using integration test suites in both server and core packages.

- **Server End-to-End Tests**: `packages/server/test/persistent-pty.test.ts` exercises socket connections, terminal reading, resizing, and takeover behaviors through the generated SDK [packages/server/test/persistent-pty.test.ts:20-60]().
- **Core Session Cleanup Tests**: `packages/core/test/persistent-pty-session.test.ts` ensures that deleting a session automatically cleans up its associated PTY terminals [packages/core/test/persistent-pty-session.test.ts:38-60]().

**Sources:**
- `packages/server/test/persistent-pty.test.ts:20-134`
- `packages/core/test/persistent-pty-session.test.ts:38-89`

---

# Page: Graphical Clients

# Graphical Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/e2e/regression/multi-server.spec.ts](packages/app/e2e/regression/multi-server.spec.ts)
- [packages/app/e2e/regression/settings.spec.ts](packages/app/e2e/regression/settings.spec.ts)
- [packages/app/e2e/regression/tabs.spec.ts](packages/app/e2e/regression/tabs.spec.ts)
- [packages/app/e2e/utils/mock-api.ts](packages/app/e2e/utils/mock-api.ts)
- [packages/app/e2e/utils/mock-server.ts](packages/app/e2e/utils/mock-server.ts)
- [packages/app/src/app.tsx](packages/app/src/app.tsx)
- [packages/app/src/runtime/i18n/en.ts](packages/app/src/runtime/i18n/en.ts)
- [packages/app/src/settings/experimental/experimental.tsx](packages/app/src/settings/experimental/experimental.tsx)
- [packages/app/src/settings/general/general.tsx](packages/app/src/settings/general/general.tsx)
- [packages/app/src/settings/model.test.ts](packages/app/src/settings/model.test.ts)
- [packages/app/src/settings/model.tsx](packages/app/src/settings/model.tsx)
- [packages/app/src/settings/search-catalog.ts](packages/app/src/settings/search-catalog.ts)
- [packages/app/src/settings/search-index.ts](packages/app/src/settings/search-index.ts)
- [packages/app/src/settings/search-results.test.ts](packages/app/src/settings/search-results.test.ts)
- [packages/app/src/settings/search-results.ts](packages/app/src/settings/search-results.ts)
- [packages/app/src/shell/shell.tsx](packages/app/src/shell/shell.tsx)
- [packages/app/src/shell/titlebar/inbox-model.ts](packages/app/src/shell/titlebar/inbox-model.ts)
- [packages/app/src/shell/titlebar/inbox.tsx](packages/app/src/shell/titlebar/inbox.tsx)
- [packages/app/src/shell/titlebar/project-session-row.tsx](packages/app/src/shell/titlebar/project-session-row.tsx)
- [packages/app/src/shell/titlebar/sidebar-customized.tsx](packages/app/src/shell/titlebar/sidebar-customized.tsx)
- [packages/app/src/shell/titlebar/sidebar-organized.tsx](packages/app/src/shell/titlebar/sidebar-organized.tsx)
- [packages/app/src/shell/titlebar/tab-nav.css](packages/app/src/shell/titlebar/tab-nav.css)
- [packages/app/src/shell/titlebar/tab-nav.tsx](packages/app/src/shell/titlebar/tab-nav.tsx)
- [packages/app/src/shell/titlebar/tab-strip.tsx](packages/app/src/shell/titlebar/tab-strip.tsx)
- [packages/app/src/shell/titlebar/titlebar.tsx](packages/app/src/shell/titlebar/titlebar.tsx)

</details>



This page provides an orientation to the graphical client architecture of OpenCode, centering around the SolidJS application shell (`packages/app`), shared component libraries (`packages/session-ui`, `packages/ui`), rich feature extensions (`packages/gui-plugins`), desktop packaging (`packages/desktop`), and internationalization frameworks. All graphical clients communicate with the OpenCode backend server via the generated client SDKs and share a unified reactive architecture.

For detailed technical implementations, see the corresponding child pages:
- App package & runtime shell → [App Package (Shared Frontend)](#6.1)
- Turn and message timeline rendering → [Session UI Library](#6.2)
- Reusable primitives & styling → [UI Component Library](#6.3)
- Feature extensions & panels → [GUI Plugins](#6.4)
- Electron desktop packaging & IPC → [Desktop Application](#6.5)
- Cross-package localization → [Internationalization](#6.6)

---

## Graphical Client Architecture

The graphical client architecture bridges user actions in the application shell to server-side code entities and model execution loops. It relies on a modular monorepo structure where `packages/app` serves as the central router and provider container, leveraging specialized libraries for UI primitives, session timelines, and native desktop bridges.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Browser["WebBrowserClient"]
    Desktop["packages/desktop ElectronApp"]
  end

  subgraph "SharedFrontendShell"
    AppBase["AppBaseProviders packages/app/src/app.tsx"]
    AppInterface["AppInterface packages/app/src/app.tsx"]
    Router["AppRoutes packages/app/src/shell/routes/routes.tsx"]
  end

  subgraph "SharedUIAndExtensionPackages"
    SessionUI["packages/session-ui"]
    UI["packages/ui"]
    GuiPlugins["packages/gui-plugins"]
  end

  subgraph "CodeEntitySpace"
    Client["packages/client"]
    Server["OpenCode Server"]
  end

  Browser --> AppBase
  Desktop --> AppBase
  AppBase --> AppInterface
  AppInterface --> Router
  Router --> SessionUI
  Router --> UI
  Router --> GuiPlugins
  Router --> Client
  Client --> Server
```

This architecture highlights how both browser and desktop clients bootstrap onto the same `AppBaseProviders` context layer managing themes, localization, errors, dialogs, file rendering, extensions, and queries [packages/app/src/app.tsx:51-85](). The `AppInterface` composes global UI context providers like tabs, commands, and settings, under the routing scope defined by `AppRoutes` [packages/app/src/app.tsx:91-123](). The layout engine (`Layout` in `packages/app/src/shell/shell.tsx`) coordinates sidebar peeking, panel resizing, and state persistence [packages/app/src/shell/shell.tsx:35-146](). The route components then orchestrate UI rendering by delegating to the UI primitives, session UI timelines, and GUI extensions. The client SDK handles communication to the backend server processes.

Sources: [packages/app/src/app.tsx:1-123](), [packages/app/src/shell/shell.tsx:35-146]()

---

## 6.1. App Package (Shared Frontend)

The `packages/app` package contains the primary SolidJS application shell, routing logic, and global providers. It is structured around two main exported components: `AppBaseProviders` and `AppInterface` [packages/app/src/app.tsx:51-123]().

- **`AppBaseProviders`** establishes top-level contexts including:
  - Meta tags and font injection (`MetaProvider`, `Font`) [packages/app/src/app.tsx:59-61]()
  - Theme and color scheme management (`ThemeProvider`) [packages/app/src/app.tsx:62]()
  - Localization and i18n (`LanguageProvider`, `UiI18nBridge`) [packages/app/src/app.tsx:63-64]()
  - Global error boundaries with Sentry integration [packages/app/src/app.tsx:65-71]()
  - Query client for server data caching (`QueryClientProvider`) [packages/app/src/app.tsx:72]()
  - Modal dialog contexts (`DialogProvider`) [packages/app/src/app.tsx:73]()
  - Extension runtime root (`PluginRoot`) [packages/app/src/app.tsx:74]()
  - File component rendering override (`FileComponentProvider`) [packages/app/src/app.tsx:75]()

- **`AppInterface`** defines nested UI contexts and layout providers:
  - Tabs management (`TabsProvider`) [packages/app/src/app.tsx:97]()
  - Global application state (`GlobalProvider`) [packages/app/src/app.tsx:98]()
  - Project icons and command handling (`ProjectIconsProvider`, `CommandProvider`, `DesktopCommands`) [packages/app/src/app.tsx:99-102]()
  - Voice integration (`VoiceProvider`, `VoiceOverlay`) [packages/app/src/app.tsx:103-107]()
  - Server connection and registry (`ServersProvider`) [packages/app/src/app.tsx:115]()
  - Settings state management (`SettingsProvider`) [packages/app/src/app.tsx:116]()
  - Core routes rendering (`AppRoutes`) [packages/app/src/app.tsx:118]() via Solid Router or custom router replacement

This layering ensures consistent context sharing and state isolation between core providers and route-specific UI.

For comprehensive details, see [App Package (Shared Frontend)](#6.1).

Sources: [packages/app/src/app.tsx:1-123]()

### 6.1.1. Composer & Input

The prompt composer subsystem supports complex user input handling including multi-line prompts, command submission pipelines, queued inputs, drag-and-drop file attachments, and mention/autocomplete adapters. It is shared between the new session creation flow and active session timeline inputs.

Sources: [packages/app/src/app.tsx:1-123]()

### 6.1.2. Settings & Preferences

Settings and preferences cover user configurations via dedicated UI surfaces managed through `SettingsProvider` [packages/app/src/app.tsx:116]() and defined in schema structures (`settingsSchema` in `packages/app/src/settings/model.tsx`) [packages/app/src/settings/model.tsx:13-146](). These surfaces include general app options, appearance and tab layout settings, notification flags, model selections, keybinding customization, shell integrations, workspace inventories, server connection management, experimental feature toggles, and robust fuzzy search capability.

Sources: [packages/app/src/app.tsx:1-123](), [packages/app/src/settings/model.tsx:13-182]()

---

## 6.2. Session UI Library

`packages/session-ui` provides advanced timeline rendering components. It manages projection of session events into rows, rendering of composite message parts, execution feedback UI for tools, and a performant markdown rendering pipeline supported by a dedicated worker process. This package is well-covered by Storybook fixtures and component tests to validate rendering correctness across complex session histories.

For detailed technical documentation, see [Session UI Library](#6.2).

Sources: []()

---

## 6.3. UI Component Library

The `packages/ui` package offers low-level UI primitives used throughout graphical clients. It exports widely-used components such as lists, buttons, dialogs, tab controls, and iconography, alongside SolidJS hooks and state utilities. Styling is implemented on a Tailwind CSS foundation layered with a design token system and custom themes [packages/ui/src/theme/context.tsx:1-108](). Additionally, it hosts i18n catalogs and theme resolution logic for consistent branding and localization.

For comprehensive details, see [UI Component Library](#6.3).

Sources: [packages/app/src/app.tsx:4-7]()

---

## 6.4. GUI Plugins

The `packages/gui-plugins` package contains rich feature panels and integrations that extend the base app shell capabilities. These include:

- Browser automation panels
- Terminal multiplexer tabs supporting persistent PTY sessions
- SSH and Windows Subsystem for Linux (WSL) sidecar sessions
- Pairing dialogs for collaborative workflows
- Code review and diff panels for artifact inspections
- File and artifact viewer enhancements
- Document rendering integrations for Microsoft Office and LaTeX/Merman documents
- Updater and debug panels to assist developers and users

For full technical details, see [GUI Plugins](#6.4).

Sources: []()

---

## 6.5. Desktop Application

The `packages/desktop` package packages the shared `@opencode/app` frontend into a native Electron application. It orchestrates three main Electron processes:

- **Renderer Process:** Runs the full SolidJS app UI (`packages/app`), enhanced with desktop platform context bridges.
- **Preload Process:** Exposes Electron IPC APIs safely bridging renderer and main processes.
- **Main Process:** Node.js environment managing IPC event routing, spawning and supervising a persistent PTY daemon for terminal sessions, and embedding an OpenCode server instance as a sidecar.

Electron build tooling integrates `electron-vite` for development and `electron-builder` for multi-platform packaging, including auto-update mechanisms and icon management.

```mermaid
graph TD
  subgraph "RendererProcess"
    RendererApp["packages/app Frontend"]
    PlatformBridge["Desktop Platform Context"]
  end

  subgraph "PreloadBridge"
    PreloadAPI["Electron IPC Bridge"]
  end

  subgraph "MainProcess"
    MainIndex["Main Process Entry"]
    IPCHandlers["IPC Event Handlers"]
    SidecarServer["Embedded OpenCode Server"]
    PTYDaemon["Persistent PTY Daemon"]
  end

  RendererApp --> PlatformBridge
  PlatformBridge --> PreloadAPI
  PreloadAPI --> IPCHandlers
  IPCHandlers --> MainIndex
  IPCHandlers --> SidecarServer
  IPCHandlers --> PTYDaemon
```

For complete details, see [Desktop Application](#6.5).

Sources: []()

---

## 6.6. Internationalization

Internationalization is implemented across the graphical clients spanning `packages/app`, `packages/ui`, and backend services. This system manages:

- Language catalog structures with hierarchical JSON resources and dictionaries (`packages/app/src/runtime/i18n/en.ts`) [packages/app/src/runtime/i18n/en.ts:1-50]()
- Runtime language selection and dynamic locale switching [packages/app/src/app.tsx:17]()
- RTL-aware UI layout adjustments and development tooling support
- Localized user documentation to aid global adoption

For deep technical details, see [Internationalization](#6.6).

Sources: [packages/app/src/app.tsx:17](), [packages/app/src/runtime/i18n/en.ts:1-50]()

---

# Page: App Package (Shared Frontend)

# App Package (Shared Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/component-tests/timeline-virtualizer.fixture.tsx](packages/app/component-tests/timeline-virtualizer.fixture.tsx)
- [packages/app/component-tests/timeline-virtualizer.spec.ts](packages/app/component-tests/timeline-virtualizer.spec.ts)
- [packages/app/component-tests/websearch.spec.ts](packages/app/component-tests/websearch.spec.ts)
- [packages/app/e2e/QUARANTINE.md](packages/app/e2e/QUARANTINE.md)
- [packages/app/e2e/regression/command-palette.spec.ts](packages/app/e2e/regression/command-palette.spec.ts)
- [packages/app/e2e/regression/mobile-timeline-scroll.spec.ts](packages/app/e2e/regression/mobile-timeline-scroll.spec.ts)
- [packages/app/e2e/regression/multi-server.spec.ts](packages/app/e2e/regression/multi-server.spec.ts)
- [packages/app/e2e/regression/new-session.spec.ts](packages/app/e2e/regression/new-session.spec.ts)
- [packages/app/e2e/regression/review.spec.ts](packages/app/e2e/regression/review.spec.ts)
- [packages/app/e2e/regression/session-timeline-accessibility.spec.ts](packages/app/e2e/regression/session-timeline-accessibility.spec.ts)
- [packages/app/e2e/regression/settings.spec.ts](packages/app/e2e/regression/settings.spec.ts)
- [packages/app/e2e/regression/tabs.spec.ts](packages/app/e2e/regression/tabs.spec.ts)
- [packages/app/e2e/regression/timeline-cache.spec.ts](packages/app/e2e/regression/timeline-cache.spec.ts)
- [packages/app/e2e/regression/timeline-history.spec.ts](packages/app/e2e/regression/timeline-history.spec.ts)
- [packages/app/e2e/utils/mock-api.ts](packages/app/e2e/utils/mock-api.ts)
- [packages/app/e2e/utils/mock-server.ts](packages/app/e2e/utils/mock-server.ts)
- [packages/app/e2e/utils/prompt-motion.ts](packages/app/e2e/utils/prompt-motion.ts)
- [packages/app/e2e/utils/workspace.ts](packages/app/e2e/utils/workspace.ts)
- [packages/app/src/app.tsx](packages/app/src/app.tsx)
- [packages/app/src/composer/model-chip-machine.test.ts](packages/app/src/composer/model-chip-machine.test.ts)
- [packages/app/src/composer/model-chip-machine.ts](packages/app/src/composer/model-chip-machine.ts)
- [packages/app/src/home/sessions/alt-hold.test.ts](packages/app/src/home/sessions/alt-hold.test.ts)
- [packages/app/src/home/sessions/alt-hold.ts](packages/app/src/home/sessions/alt-hold.ts)
- [packages/app/src/home/sessions/controller.tsx](packages/app/src/home/sessions/controller.tsx)
- [packages/app/src/home/sessions/records.test.ts](packages/app/src/home/sessions/records.test.ts)
- [packages/app/src/home/sessions/records.ts](packages/app/src/home/sessions/records.ts)
- [packages/app/src/home/sessions/region.tsx](packages/app/src/home/sessions/region.tsx)
- [packages/app/src/home/sessions/view.tsx](packages/app/src/home/sessions/view.tsx)
- [packages/app/src/home/start/command-palette.tsx](packages/app/src/home/start/command-palette.tsx)
- [packages/app/src/index.css](packages/app/src/index.css)
- [packages/app/src/new-session/location/dialog.css](packages/app/src/new-session/location/dialog.css)
- [packages/app/src/new-session/location/dialog.tsx](packages/app/src/new-session/location/dialog.tsx)
- [packages/app/src/new-session/location/machine.test.ts](packages/app/src/new-session/location/machine.test.ts)
- [packages/app/src/new-session/location/machine.ts](packages/app/src/new-session/location/machine.ts)
- [packages/app/src/new-session/pin-board-machine.test.ts](packages/app/src/new-session/pin-board-machine.test.ts)
- [packages/app/src/new-session/pin-board-machine.ts](packages/app/src/new-session/pin-board-machine.ts)
- [packages/app/src/new-session/route.tsx](packages/app/src/new-session/route.tsx)
- [packages/app/src/new-session/screen.tsx](packages/app/src/new-session/screen.tsx)
- [packages/app/src/new-session/view.tsx](packages/app/src/new-session/view.tsx)
- [packages/app/src/new-session/workspace/controller.test.ts](packages/app/src/new-session/workspace/controller.test.ts)
- [packages/app/src/new-session/workspace/controller.ts](packages/app/src/new-session/workspace/controller.ts)
- [packages/app/src/new-session/workspace/selector.tsx](packages/app/src/new-session/workspace/selector.tsx)
- [packages/app/src/runtime/i18n/en.ts](packages/app/src/runtime/i18n/en.ts)
- [packages/app/src/runtime/plugin/host-apis.tsx](packages/app/src/runtime/plugin/host-apis.tsx)
- [packages/app/src/runtime/server/data.test.ts](packages/app/src/runtime/server/data.test.ts)
- [packages/app/src/runtime/server/data.ts](packages/app/src/runtime/server/data.ts)
- [packages/app/src/runtime/server/errors.test.ts](packages/app/src/runtime/server/errors.test.ts)
- [packages/app/src/runtime/server/errors.ts](packages/app/src/runtime/server/errors.ts)
- [packages/app/src/runtime/server/health.test.ts](packages/app/src/runtime/server/health.test.ts)
- [packages/app/src/runtime/server/health.ts](packages/app/src/runtime/server/health.ts)
- [packages/app/src/runtime/server/runtime.tsx](packages/app/src/runtime/server/runtime.tsx)
- [packages/app/src/runtime/server/session-index.ts](packages/app/src/runtime/server/session-index.ts)
- [packages/app/src/servers/registry/row.tsx](packages/app/src/servers/registry/row.tsx)
- [packages/app/src/session/commands/rename-session.ts](packages/app/src/session/commands/rename-session.ts)
- [packages/app/src/session/resolution-machine.test.ts](packages/app/src/session/resolution-machine.test.ts)
- [packages/app/src/session/resolution-machine.ts](packages/app/src/session/resolution-machine.ts)
- [packages/app/src/session/route-error.tsx](packages/app/src/session/route-error.tsx)
- [packages/app/src/session/route.tsx](packages/app/src/session/route.tsx)
- [packages/app/src/session/screen.tsx](packages/app/src/session/screen.tsx)
- [packages/app/src/session/server-unavailable-panel.tsx](packages/app/src/session/server-unavailable-panel.tsx)
- [packages/app/src/session/session-resolution.ts](packages/app/src/session/session-resolution.ts)
- [packages/app/src/session/timeline/cold-mount.test.ts](packages/app/src/session/timeline/cold-mount.test.ts)
- [packages/app/src/session/timeline/cold-mount.ts](packages/app/src/session/timeline/cold-mount.ts)
- [packages/app/src/session/timeline/follow.ts](packages/app/src/session/timeline/follow.ts)
- [packages/app/src/session/timeline/interaction.ts](packages/app/src/session/timeline/interaction.ts)
- [packages/app/src/session/timeline/machine.test.ts](packages/app/src/session/timeline/machine.test.ts)
- [packages/app/src/session/timeline/machine.ts](packages/app/src/session/timeline/machine.ts)
- [packages/app/src/session/timeline/message-timeline.tsx](packages/app/src/session/timeline/message-timeline.tsx)
- [packages/app/src/session/timeline/turn-diff-machine.ts](packages/app/src/session/timeline/turn-diff-machine.ts)
- [packages/app/src/session/timeline/virtualizer.tsx](packages/app/src/session/timeline/virtualizer.tsx)
- [packages/app/src/settings/experimental/experimental.tsx](packages/app/src/settings/experimental/experimental.tsx)
- [packages/app/src/settings/general/general.tsx](packages/app/src/settings/general/general.tsx)
- [packages/app/src/settings/model.test.ts](packages/app/src/settings/model.test.ts)
- [packages/app/src/settings/model.tsx](packages/app/src/settings/model.tsx)
- [packages/app/src/settings/search-catalog.ts](packages/app/src/settings/search-catalog.ts)
- [packages/app/src/settings/search-index.ts](packages/app/src/settings/search-index.ts)
- [packages/app/src/settings/search-results.test.ts](packages/app/src/settings/search-results.test.ts)
- [packages/app/src/settings/search-results.ts](packages/app/src/settings/search-results.ts)
- [packages/app/src/shell/commands/dialog.css](packages/app/src/shell/commands/dialog.css)
- [packages/app/src/shell/commands/dialog.tsx](packages/app/src/shell/commands/dialog.tsx)
- [packages/app/src/shell/commands/palette.ts](packages/app/src/shell/commands/palette.ts)
- [packages/app/src/shell/commands/search.ts](packages/app/src/shell/commands/search.ts)
- [packages/app/src/shell/commands/session-search.tsx](packages/app/src/shell/commands/session-search.tsx)
- [packages/app/src/shell/layout/helpers.test.ts](packages/app/src/shell/layout/helpers.test.ts)
- [packages/app/src/shell/layout/helpers.ts](packages/app/src/shell/layout/helpers.ts)
- [packages/app/src/shell/notifications/notification.tsx](packages/app/src/shell/notifications/notification.tsx)
- [packages/app/src/shell/notifications/sound.ts](packages/app/src/shell/notifications/sound.ts)
- [packages/app/src/shell/panel-motion-machine.test.ts](packages/app/src/shell/panel-motion-machine.test.ts)
- [packages/app/src/shell/panel-motion-machine.ts](packages/app/src/shell/panel-motion-machine.ts)
- [packages/app/src/shell/routes/routes.tsx](packages/app/src/shell/routes/routes.tsx)
- [packages/app/src/shell/shell.tsx](packages/app/src/shell/shell.tsx)
- [packages/app/src/shell/state/session-preferences.ts](packages/app/src/shell/state/session-preferences.ts)
- [packages/app/src/shell/time.test.ts](packages/app/src/shell/time.test.ts)
- [packages/app/src/shell/time.ts](packages/app/src/shell/time.ts)
- [packages/app/src/shell/titlebar/inbox-model.ts](packages/app/src/shell/titlebar/inbox-model.ts)
- [packages/app/src/shell/titlebar/inbox.tsx](packages/app/src/shell/titlebar/inbox.tsx)
- [packages/app/src/shell/titlebar/project-session-row.tsx](packages/app/src/shell/titlebar/project-session-row.tsx)
- [packages/app/src/shell/titlebar/recent-sessions-model.test.ts](packages/app/src/shell/titlebar/recent-sessions-model.test.ts)
- [packages/app/src/shell/titlebar/recent-sessions-model.ts](packages/app/src/shell/titlebar/recent-sessions-model.ts)
- [packages/app/src/shell/titlebar/recent-sessions.tsx](packages/app/src/shell/titlebar/recent-sessions.tsx)
- [packages/app/src/shell/titlebar/sidebar-customized.tsx](packages/app/src/shell/titlebar/sidebar-customized.tsx)
- [packages/app/src/shell/titlebar/sidebar-organized.tsx](packages/app/src/shell/titlebar/sidebar-organized.tsx)
- [packages/app/src/shell/titlebar/sidebar-sessions.ts](packages/app/src/shell/titlebar/sidebar-sessions.ts)
- [packages/app/src/shell/titlebar/tab-nav.css](packages/app/src/shell/titlebar/tab-nav.css)
- [packages/app/src/shell/titlebar/tab-nav.tsx](packages/app/src/shell/titlebar/tab-nav.tsx)
- [packages/app/src/shell/titlebar/tab-strip.tsx](packages/app/src/shell/titlebar/tab-strip.tsx)
- [packages/app/src/shell/titlebar/titlebar.tsx](packages/app/src/shell/titlebar/titlebar.tsx)
- [packages/app/src/workspaces/files/artifact.test.ts](packages/app/src/workspaces/files/artifact.test.ts)
- [packages/app/src/workspaces/files/artifact.ts](packages/app/src/workspaces/files/artifact.ts)
- [packages/app/src/workspaces/files/content-cache-accounting.test.ts](packages/app/src/workspaces/files/content-cache-accounting.test.ts)
- [packages/app/src/workspaces/files/content-cache.ts](packages/app/src/workspaces/files/content-cache.ts)
- [packages/app/src/workspaces/files/content-machine.test.ts](packages/app/src/workspaces/files/content-machine.test.ts)
- [packages/app/src/workspaces/files/content-machine.ts](packages/app/src/workspaces/files/content-machine.ts)
- [packages/app/src/workspaces/files/model.tsx](packages/app/src/workspaces/files/model.tsx)
- [packages/app/src/workspaces/files/tree-machine.test.ts](packages/app/src/workspaces/files/tree-machine.test.ts)
- [packages/app/src/workspaces/files/tree-machine.ts](packages/app/src/workspaces/files/tree-machine.ts)
- [packages/app/src/workspaces/files/tree-store.ts](packages/app/src/workspaces/files/tree-store.ts)
- [packages/app/src/workspaces/files/types.ts](packages/app/src/workspaces/files/types.ts)
- [packages/app/src/workspaces/files/watcher.test.ts](packages/app/src/workspaces/files/watcher.test.ts)
- [packages/app/src/workspaces/files/watcher.ts](packages/app/src/workspaces/files/watcher.ts)
- [packages/app/test-browser/command-palette-search.test.ts](packages/app/test-browser/command-palette-search.test.ts)
- [packages/app/test-browser/command-palette.test.ts](packages/app/test-browser/command-palette.test.ts)
- [packages/app/test-browser/file-tree-store.test.ts](packages/app/test-browser/file-tree-store.test.ts)
- [packages/app/test-browser/server-notification-state.test.ts](packages/app/test-browser/server-notification-state.test.ts)
- [packages/app/test-browser/session-resolution.test.ts](packages/app/test-browser/session-resolution.test.ts)
- [packages/app/test-browser/solid-virtual.test.ts](packages/app/test-browser/solid-virtual.test.ts)
- [packages/protocol/src/groups/persistent-pty.ts](packages/protocol/src/groups/persistent-pty.ts)
- [packages/protocol/src/groups/pty.ts](packages/protocol/src/groups/pty.ts)
- [packages/protocol/src/groups/server.ts](packages/protocol/src/groups/server.ts)
- [packages/server/src/handlers/server.ts](packages/server/src/handlers/server.ts)
- [packages/server/src/middleware/authorization.ts](packages/server/src/middleware/authorization.ts)
- [packages/session-ui/component-tests/basic-tool.spec.ts](packages/session-ui/component-tests/basic-tool.spec.ts)
- [packages/session-ui/component-tests/read-image.fixture.tsx](packages/session-ui/component-tests/read-image.fixture.tsx)
- [packages/session-ui/component-tests/read-image.spec.ts](packages/session-ui/component-tests/read-image.spec.ts)
- [packages/ui/src/forms/typeahead/typeahead.tsx](packages/ui/src/forms/typeahead/typeahead.tsx)
- [patches/@tanstack%2Fvirtual-core@3.17.8.patch](patches/@tanstack%2Fvirtual-core@3.17.8.patch)

</details>



The `packages/app` package forms the shared frontend foundation for OpenCode client applications, including Desktop and Web. Implemented in **SolidJS**, it provides bootstrap logic, application shell components, titlebar and tabs navigation, routing, session screen orchestration, timeline virtualization, home/session lists, command palette, new-session flows, workspace file management, runtime platform abstractions, and internationalization.

---

## Purpose and Scope

This package encapsulates the high-level reactive presentation tier for OpenCode. It coordinates global state providers, multi-server connections, theme and language context, and window layout management.

As a **parent page**, this document provides a high-level architectural overview of the package. For specific implementation details on child domains, refer to:
- [Composer & Input](#6.1.1) — Prompt composer editor, submit pipeline, queueing, dropzone, and mentions shared across screens.
- [Settings & Preferences](#6.1.2) — Application settings surfaces, model management, keybinds, shell configurations, and project inventories.

Sources:
[packages/app/src/app.tsx:51-123]()

---

## Entry & Bootstrap Architecture

The application bootstrap starts in `packages/app/src/app.tsx`, where `AppBaseProviders` sets up core contexts including meta tags, fonts, themes, localization, error boundaries integrated with Sentry, query clients, and extension roots [packages/app/src/app.tsx:51-85](). The main interface container, `AppInterface`, mounts the router, tab management, global command systems, and server connection stores [packages/app/src/app.tsx:87-123]().

```mermaid
graph TD
    subgraph "BootstrapEntry"
    AppBase["AppBaseProviders"]
    AppInt["AppInterface"]
    end

    subgraph "CoreContexts"
    Meta["MetaProvider"]
    Theme["ThemeProvider"]
    Lang["LanguageProvider"]
    Query["QueryProvider"]
    Servers["ServersProvider"]
    Settings["SettingsProvider"]
    end

    AppBase --> Meta
    Meta --> Theme
    Theme --> Lang
    Lang --> Query
    Query --> Servers
    Servers --> Settings
    Settings --> AppInt
```
Sources:
[packages/app/src/app.tsx:51-123]()

---

## Shell, Titlebar, Tabs & Routes

The application shell manages the overall layout and user interface framework. The `Layout` component at `packages/app/src/shell/shell.tsx` controls the main content container, including safe-area insets, padding, and the rendering of optional vertical or horizontal tabs [packages/app/src/shell/shell.tsx:34-63](). 

The `Titlebar` component (`packages/app/src/shell/titlebar/titlebar.tsx`) implements window controls tailored for platform differences, including macOS traffic lights and Windows native caption buttons [packages/app/src/shell/titlebar/titlebar.tsx:73-100](). Routing is handled via SolidJS router configurations (`AppRoutes`) connecting views to server-bound data providers.

```mermaid
graph LR
    subgraph "ShellAndTitlebar"
    Shell["Layout"]
    Titlebar["Titlebar"]
    TabStrip["TitlebarTabStrip"]
    end

    Shell --> Titlebar
    Titlebar --> TabStrip
```
Sources:
[packages/app/src/shell/shell.tsx:34-64](), [packages/app/src/shell/titlebar/titlebar.tsx:73-100]()

---

## Session Screen & Timeline Virtualizer

The session screen acts as the main area where chat, code generation, and AI interactions happen. The `SessionScreenView` component (`packages/app/src/session/screen.tsx`) coordinates the rendering of message timelines, side panels, session headers, and interaction regions [packages/app/src/session/screen.tsx:54-69]().

The timeline interface uses virtualization techniques to efficiently render large sequences of chat messages and assistant interactions. The `MessageTimeline` component (`packages/app/src/session/timeline/message-timeline.tsx`) uses `createTimelineVirtualizer` (`packages/app/src/session/timeline/virtualizer.tsx`) to manage scrolling, item measurement, and pinned anchoring.

```mermaid
graph TD
    subgraph "SessionTimeline"
    Screen["SessionScreenView"]
    Timeline["MessageTimeline"]
    Virtualizer["createTimelineVirtualizer"]
    end

    Screen --> Timeline
    Timeline --> Virtualizer
```
Sources:
[packages/app/src/session/screen.tsx:54-69](), [packages/app/src/session/timeline/message-timeline.tsx:104-121](), [packages/app/src/session/timeline/virtualizer.tsx:144-158]()

---

## Home, Session Lists, Command Palette & New-Session

The application provides views for home inventory, recent session lists, a global command palette (`search everything`), and drafting new sessions (`new-session`). These modules integrate tightly with command registries and server data sources to allow quick navigation, search across commands, files, and sessions, and worktree creation.

For details on the composer and submit pipeline used in new-session and session screens, see [Composer & Input](#6.1.1).

Sources:
[packages/app/src/runtime/i18n/en.ts:71-125]()

---

## Workspaces, Files, Platform Abstraction & i18n

`packages/app` supports running on different platforms via a runtime platform abstraction layer. File management and workspace locations are resolved via hooks and session metadata. Internationalization is driven by translation dictionaries and language provider contexts (`packages/app/src/runtime/i18n/en.ts`).

Sources:
[packages/app/src/runtime/i18n/en.ts:1-35]()

---

## Child Pages

- [Composer & Input](#6.1.1) — Prompt composer editor, submit pipeline, queueing, attachments/dropzone, mentions, activity chips, question dock and adapters shared between new-session and session screens.
- [Settings & Preferences](#6.1.2) — App settings surfaces: general, models and provider connections, keybinds, shell, workspaces/projects, servers inventory, MCP/extensions toggles, experimental flags, search.

---

## Natural Language to Code Entity Mapping

The following diagram maps key user interaction concepts and frontend architecture terminologies to specific code entities within the `packages/app` source tree.

```mermaid
graph TD
    UserAction["UserInteraction"]
    AppShell["Layout"]
    TitlebarComp["Titlebar"]
    SessionScr["SessionScreenView"]
    TimelineComp["MessageTimeline"]
    VirtualizerComp["createTimelineVirtualizer"]

    UserAction --> AppShell
    AppShell --> TitlebarComp
    AppShell --> SessionScr
    SessionScr --> TimelineComp
    TimelineComp --> VirtualizerComp
```

| System Concept             | Code Symbol / Path                            | Role                                                  |
|---------------------------|----------------------------------------------|-------------------------------------------------------|
| UI Shell & Layout         | `Layout` (`packages/app/src/shell/shell.tsx`)        | Main layout container, tab management, padding        |
| Window Titlebar           | `Titlebar` (`packages/app/src/shell/titlebar/titlebar.tsx`) | OS-specific window controls and tab strip management   |
| Session Screen UI         | `SessionScreenView` (`packages/app/src/session/screen.tsx`) | Coordinates message timeline and side panels           |
| Timeline Renderer         | `MessageTimeline` (`packages/app/src/session/timeline/message-timeline.tsx`) | Renders chat messages with virtualization              |
| Timeline Virtualizer      | `createTimelineVirtualizer` (`packages/app/src/session/timeline/virtualizer.tsx`) | Manages virtual scrolling and item measurement         |

Sources:
[packages/app/src/shell/shell.tsx:34-164](), [packages/app/src/shell/titlebar/titlebar.tsx:73-100](), [packages/app/src/session/screen.tsx:54-69](), [packages/app/src/session/timeline/message-timeline.tsx:104-121](), [packages/app/src/session/timeline/virtualizer.tsx:144-158]()

---

# Page: Composer & Input

# Composer & Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/component-tests/components-lab.spec.ts](packages/app/component-tests/components-lab.spec.ts)
- [packages/app/component-tests/composer.spec.ts](packages/app/component-tests/composer.spec.ts)
- [packages/app/component-tests/session-question-dock.spec.ts](packages/app/component-tests/session-question-dock.spec.ts)
- [packages/app/e2e/regression/composer.spec.ts](packages/app/e2e/regression/composer.spec.ts)
- [packages/app/e2e/regression/session-queue.spec.ts](packages/app/e2e/regression/session-queue.spec.ts)
- [packages/app/e2e/regression/timeline-geometry.spec.ts](packages/app/e2e/regression/timeline-geometry.spec.ts)
- [packages/app/e2e/regression/timeline-stream.spec.ts](packages/app/e2e/regression/timeline-stream.spec.ts)
- [packages/app/e2e/utils/timeline.ts](packages/app/e2e/utils/timeline.ts)
- [packages/app/src/components-lab/browser.tsx](packages/app/src/components-lab/browser.tsx)
- [packages/app/src/components-lab/catalog.ts](packages/app/src/components-lab/catalog.ts)
- [packages/app/src/components-lab/inspector.css](packages/app/src/components-lab/inspector.css)
- [packages/app/src/composer/adapter.ts](packages/app/src/composer/adapter.ts)
- [packages/app/src/composer/attachments/attachments.ts](packages/app/src/composer/attachments/attachments.ts)
- [packages/app/src/composer/attachments/destination.ts](packages/app/src/composer/attachments/destination.ts)
- [packages/app/src/composer/attachments/upload-machine.ts](packages/app/src/composer/attachments/upload-machine.ts)
- [packages/app/src/composer/attachments/uploads.test.ts](packages/app/src/composer/attachments/uploads.test.ts)
- [packages/app/src/composer/attachments/uploads.tsx](packages/app/src/composer/attachments/uploads.tsx)
- [packages/app/src/composer/commands.tsx](packages/app/src/composer/commands.tsx)
- [packages/app/src/composer/composer-touch.stories.tsx](packages/app/src/composer/composer-touch.stories.tsx)
- [packages/app/src/composer/composer.stories.tsx](packages/app/src/composer/composer.stories.tsx)
- [packages/app/src/composer/composer.tsx](packages/app/src/composer/composer.tsx)
- [packages/app/src/composer/editor/editor.css](packages/app/src/composer/editor/editor.css)
- [packages/app/src/composer/editor/editor.tsx](packages/app/src/composer/editor/editor.tsx)
- [packages/app/src/composer/editor/interaction.ts](packages/app/src/composer/editor/interaction.ts)
- [packages/app/src/composer/editor/mention-search-machine.test.ts](packages/app/src/composer/editor/mention-search-machine.test.ts)
- [packages/app/src/composer/editor/mention-search-machine.ts](packages/app/src/composer/editor/mention-search-machine.ts)
- [packages/app/src/composer/machine.test.ts](packages/app/src/composer/machine.test.ts)
- [packages/app/src/composer/machine.ts](packages/app/src/composer/machine.ts)
- [packages/app/src/composer/model.ts](packages/app/src/composer/model.ts)
- [packages/app/src/composer/submit.test.ts](packages/app/src/composer/submit.test.ts)
- [packages/app/src/composer/submit.ts](packages/app/src/composer/submit.ts)
- [packages/app/src/home/home.standalone.stories.tsx](packages/app/src/home/home.standalone.stories.tsx)
- [packages/app/src/home/route.tsx](packages/app/src/home/route.tsx)
- [packages/app/src/new-session/composer-adapter.ts](packages/app/src/new-session/composer-adapter.ts)
- [packages/app/src/session/composer/activity-chips.css](packages/app/src/session/composer/activity-chips.css)
- [packages/app/src/session/composer/activity-chips.stories.tsx](packages/app/src/session/composer/activity-chips.stories.tsx)
- [packages/app/src/session/composer/activity-chips.tsx](packages/app/src/session/composer/activity-chips.tsx)
- [packages/app/src/session/composer/adapter.ts](packages/app/src/session/composer/adapter.ts)
- [packages/app/src/session/composer/composer-docks.stories.tsx](packages/app/src/session/composer/composer-docks.stories.tsx)
- [packages/app/src/session/composer/controller.ts](packages/app/src/session/composer/controller.ts)
- [packages/app/src/session/composer/queue-machine.test.ts](packages/app/src/session/composer/queue-machine.test.ts)
- [packages/app/src/session/composer/queue-machine.ts](packages/app/src/session/composer/queue-machine.ts)
- [packages/app/src/session/composer/queue-panel.stories.tsx](packages/app/src/session/composer/queue-panel.stories.tsx)
- [packages/app/src/session/composer/queue-panel.tsx](packages/app/src/session/composer/queue-panel.tsx)
- [packages/app/src/session/composer/queue.test.ts](packages/app/src/session/composer/queue.test.ts)
- [packages/app/src/session/composer/queue.ts](packages/app/src/session/composer/queue.ts)
- [packages/app/src/session/composer/region.tsx](packages/app/src/session/composer/region.tsx)
- [packages/app/src/session/composer/session-composer-region.tsx](packages/app/src/session/composer/session-composer-region.tsx)
- [packages/app/src/session/composer/shell-panel-machine.test.ts](packages/app/src/session/composer/shell-panel-machine.test.ts)
- [packages/app/src/session/composer/shell-panel-machine.ts](packages/app/src/session/composer/shell-panel-machine.ts)
- [packages/app/src/session/composer/shell-panel.ts](packages/app/src/session/composer/shell-panel.ts)
- [packages/app/src/session/composer/spring-height.tsx](packages/app/src/session/composer/spring-height.tsx)
- [packages/app/src/session/handoff-machine.test.ts](packages/app/src/session/handoff-machine.test.ts)
- [packages/app/src/session/handoff-machine.ts](packages/app/src/session/handoff-machine.ts)
- [packages/app/src/session/handoff.ts](packages/app/src/session/handoff.ts)
- [packages/app/src/session/question-switch.stories.tsx](packages/app/src/session/question-switch.stories.tsx)
- [packages/app/src/session/requests/question-controller.ts](packages/app/src/session/requests/question-controller.ts)
- [packages/app/src/session/requests/question-machine.test.ts](packages/app/src/session/requests/question-machine.test.ts)
- [packages/app/src/session/requests/question-machine.ts](packages/app/src/session/requests/question-machine.ts)
- [packages/app/src/session/requests/question-state.ts](packages/app/src/session/requests/question-state.ts)
- [packages/app/src/session/requests/question-switch-machine.test.ts](packages/app/src/session/requests/question-switch-machine.test.ts)
- [packages/app/src/session/requests/question-switch-machine.ts](packages/app/src/session/requests/question-switch-machine.ts)
- [packages/app/src/session/requests/session-elicitation-dock.css](packages/app/src/session/requests/session-elicitation-dock.css)
- [packages/app/src/session/requests/session-question-dock-classic.tsx](packages/app/src/session/requests/session-question-dock-classic.tsx)
- [packages/app/src/session/requests/session-question-dock-experimental.tsx](packages/app/src/session/requests/session-question-dock-experimental.tsx)
- [packages/app/src/session/requests/session-question-dock.tsx](packages/app/src/session/requests/session-question-dock.tsx)
- [packages/app/src/session/requests/session-request-tree.test.ts](packages/app/src/session/requests/session-request-tree.test.ts)
- [packages/app/src/session/requests/session-request-tree.ts](packages/app/src/session/requests/session-request-tree.ts)
- [packages/app/src/session/session-screen.stories.tsx](packages/app/src/session/session-screen.stories.tsx)
- [packages/app/src/session/story-model.tsx](packages/app/src/session/story-model.tsx)
- [packages/app/src/settings/providers/account-name.tsx](packages/app/src/settings/providers/account-name.tsx)
- [packages/app/src/settings/workspaces/project-row.tsx](packages/app/src/settings/workspaces/project-row.tsx)
- [packages/app/test-browser/composer-attachment-errors.test.tsx](packages/app/test-browser/composer-attachment-errors.test.tsx)
- [packages/app/test-browser/composer-attachment-ownership.test.tsx](packages/app/test-browser/composer-attachment-ownership.test.tsx)
- [packages/app/test-browser/composer-submit-loading.test.ts](packages/app/test-browser/composer-submit-loading.test.ts)
- [packages/core/src/file-retention.ts](packages/core/src/file-retention.ts)
- [packages/core/src/mime.ts](packages/core/src/mime.ts)
- [packages/core/src/session/command.ts](packages/core/src/session/command.ts)
- [packages/core/src/session/inbox.ts](packages/core/src/session/inbox.ts)
- [packages/core/src/session/prompt.ts](packages/core/src/session/prompt.ts)
- [packages/core/src/tool-output.ts](packages/core/src/tool-output.ts)
- [packages/core/src/tool/plugin/mcp-resource.ts](packages/core/src/tool/plugin/mcp-resource.ts)
- [packages/core/test/config/snapshot.test.ts](packages/core/test/config/snapshot.test.ts)
- [packages/core/test/config/tool-output.test.ts](packages/core/test/config/tool-output.test.ts)
- [packages/core/test/mime.test.ts](packages/core/test/mime.test.ts)
- [packages/core/test/shell-cleanup.test.ts](packages/core/test/shell-cleanup.test.ts)
- [packages/core/test/tool-output.test.ts](packages/core/test/tool-output.test.ts)
- [packages/session-ui/src/components/question-prompt-experimental.css](packages/session-ui/src/components/question-prompt-experimental.css)
- [packages/session-ui/src/components/question-prompt.css](packages/session-ui/src/components/question-prompt.css)
- [packages/stories/mocks/app/context/server-current.tsx](packages/stories/mocks/app/context/server-current.tsx)
- [packages/ui/src/components/rolling-number.css](packages/ui/src/components/rolling-number.css)
- [packages/ui/src/components/rolling-number.tsx](packages/ui/src/components/rolling-number.tsx)
- [packages/ui/src/forms/inline-input/inline-input.css](packages/ui/src/forms/inline-input/inline-input.css)

</details>



## Purpose and Scope

The Composer & Input subsystem provides the rich prompt editing interface used across both the new session screen and active session views in OpenCode (`packages/app`). It handles complex prompt composition elements including markdown token parsing, `@`-mentions for files and resources, `/`-commands, drag-and-drop file attachments, multi-modal image previews, client-side command dispatch, queue management for prompts, activity chips, and implements an extensible adapter pattern (`ComposerAdapter`). This pattern unifies session creation workflows with active session prompt steering.

This page covers the implementation details of the prompt composer editor (`[packages/app/src/composer/editor/editor.tsx:104-190]()`), the submit pipeline (`[packages/app/src/composer/submit.ts:74-185]()`), queue mechanics (`[packages/app/src/session/composer/queue.ts:35-121]()`), dropzone file handling, mentions, activity chips (`[packages/app/src/session/composer/activity-chips.tsx:51-172]()`), and adapter integrations shared between the new-session and session screens.

Sources: `[packages/app/src/composer/editor/editor.tsx:104-190]()`, `[packages/app/src/composer/submit.ts:74-185]()`, `[packages/app/src/session/composer/queue.ts:35-121]()`, `[packages/app/src/session/composer/activity-chips.tsx:51-172]()`

---

## Adapter Pattern & Model Architecture

The composer logic is decoupled from specific persistence or session backends via the `ComposerAdapter` interface, allowing reuse in both new session drafting and live session steering.

- **New Session Adapter**: Implemented to prepare a session draft in a worktree, initialize backend state using resolved directories, and start the session upon submitting the first prompt.
- **Active Session Adapter**: Interfaces directly with an active session model (`[packages/app/src/session/composer/region.tsx:58-92]()`), enabling live steering of the AI with queued or immediate prompts.

At runtime, a common **composer model** is instantiated via `createComposerModel` (`[packages/app/src/composer/model.ts:49-110]()`) to manage prompt state, selection, and control mechanisms.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      NL1["New Session Draft"]
      NL2["Worktree & Session Creation"]
      NL3["Active Session"]
      NL4["Live Prompt Steering & Queueing"]
      NL1 --> NL2
      NL3 --> NL4
    end

    subgraph "Code_Entity_Space"
      CE1["createNewSessionComposerAdapter\n(packages/app/src/new-session/composer-adapter.ts)"]
      CE2["createSessionComposerAdapter\n(packages/app/src/session/composer/adapter.ts)"]
      CE3["createComposerModel\n(packages/app/src/composer/model.ts)"]
      CE4["createComposerSubmit\n(packages/app/src/composer/submit.ts)"]
      CE5["createSessionQueue\n(packages/app/src/session/composer/queue.ts)"]
    end

    NL1 --> CE1
    NL3 --> CE2
    CE1 --> CE3
    CE2 --> CE3
    CE3 --> CE4
    NL4 --> CE5
```

*Diagram 1: Bridging Session Lifecycles to Composer Adapters and Controllers*

Sources: `[packages/app/src/composer/model.ts:49-110]()`, `[packages/app/src/session/composer/region.tsx:58-92]()`, `[packages/app/src/composer/submit.ts:74-185]()`

---

## Editor Component & Interaction State Machine

The user-facing prompt composition is managed by the `ComposerEditor` component (`[packages/app/src/composer/editor/editor.tsx:104-190]()`). This SolidJS component renders:

- A `contenteditable` div where rich markdown-like prompt text is edited.
- Attachments as badges/cards inline or below.
- A horizontally scrollable toolbar with model selectors, agent picks, delivery mode toggles, and attachment triggers.
- Popover overlays for commands and mention suggestions.

The editor's interaction state is managed by `createComposerEditor` (`[packages/app/src/composer/editor/interaction.ts:93-176]()`), which implements a deterministic state machine balancing draft prompt text, popover context (mentions and commands), and attachment drag-and-drop. It leverages filtering helpers (`useFilteredList` `[packages/app/src/composer/editor/interaction.ts:4]()`) to provide reactive, asynchronously updated suggestion lists scoped by user input.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      UI1["Type Normal Text"]
      UI2["Press '@' Mention Context"]
      UI3["Press '/' Command Menu"]
      UI4["Drag and Drop Files / Images"]
      UI1 --> UI2
      UI1 --> UI3
      UI1 --> UI4
    end

    subgraph "Code_Entity_Space"
      CS1["createComposerEditor\n(packages/app/src/composer/editor/interaction.ts)"]
      CS2["transitionComposer\n(packages/app/src/composer/suggestions/machine.ts)"]
      CS3["useFilteredList\n(packages/app/src/composer/editor/interaction.ts)"]
      CS4["ComposerEditor\n(packages/app/src/composer/editor/editor.tsx)"]
    end

    UI2 --> CS1
    UI3 --> CS1
    CS1 --> CS2
    CS2 --> CS3
    CS3 --> CS4
```

*Diagram 2: Input Events Mapped to Editor State Machine and Popovers*

Sources: `[packages/app/src/composer/editor/editor.tsx:104-190]()`, `[packages/app/src/composer/editor/interaction.ts:4]`, `[packages/app/src/composer/editor/interaction.ts:93-176]()`

---

## Submit Pipeline & Delivery Modes

Prompt submission is orchestrated by `createComposerSubmit` (`[packages/app/src/composer/submit.ts:74-185]()`). This function handles:

1. **Client-Side Slash Commands**: If the input prompt matches a local slash command, it intercepts and executes it entirely on the client without admitting the prompt to the session timeline. `[packages/app/src/composer/submit.ts:132-143]()`
2. **Prompt Cloning & Blob Resolution**: The current prompt content is cloned to avoid mutating the draft, with all inline image blobs resolved to blob URLs for optimistic rendering. `[packages/app/src/composer/submit.ts:96-118]()`
3. **Session Handoff & Dispatching**:
   - If attached to an active session adapter, it directly calls the session's prompt API, managing handoff state. `[packages/app/src/composer/submit.ts:90-94]()`
   - If a new session draft adapter, it starts the session by creating the session in the backend and sending the prompt. `[packages/app/src/composer/submit.ts:169-180]()`
4. **Delivery Modes**:
   - `"steer"`: Interrupts or guides ongoing AI generation immediately.
   - `"queue"`: Adds prompts to a queue waiting for previous ones to complete.
   - `"shell"`: Executes shell commands immediately without queueing.

Sources: `[packages/app/src/composer/submit.ts:74-185]()`

---

## Queueing & Pending Prompts

The system supports multi-prompt queueing for active sessions with an ongoing AI task. Queue management is encapsulated in `createSessionQueue` (`[packages/app/src/session/composer/queue.ts:35-121]()`).

Key capabilities include:
- **Reordering**: The queue is mutable, allowing users to reprioritize or edit prompts before sending.
- **Editing Queued Prompts**: Queued inbox items can be modified transactionally through mutation APIs. `[packages/app/src/session/composer/queue.ts:142-151]()`
- **Undoing & Cancelling**: Pending inbox items can be cancelled (`[packages/app/src/session/composer/queue.ts:150-155]()`), restoring prompt text and context back into the active composer.

Sources: `[packages/app/src/session/composer/queue.ts:35-121]()`, `[packages/app/src/session/composer/queue.ts:142-155]()`

---

## Mentions, Dropzone & Activity Chips

The editor supports `@` mentions to inject references to files, workspaces, skills, and agents (`[packages/app/src/composer/editor/interaction.ts:177-185]()`). Mention completion is managed via filtered lists driven in `createComposerEditor` (`[packages/app/src/composer/editor/interaction.ts:93-176]()`).

Additionally, active background work (such as subagents or running shell tasks) is summarized above the composer using `SessionActivityChips` (`[packages/app/src/session/composer/activity-chips.tsx:51-172]()`), rendering elapsed runtimes and stop controls.

Sources: `[packages/app/src/composer/editor/interaction.ts:93-176]`, `[packages/app/src/composer/editor/interaction.ts:177-185]`, `[packages/app/src/session/composer/activity-chips.tsx:51-172]`

---

## Integration Summary

The composer editor, submission logic, and queueing layers integrate closely with the session SDK, model and agent selectors, local draft stores, and the new session workspace resolution workflow.

Sources: `[packages/app/src/composer/model.ts:49-110]()`, `[packages/app/src/composer/submit.ts:74-185]()`

---

# Page: Settings & Preferences

# Settings & Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/e2e/regression/mcp-workspace-toggle.spec.ts](packages/app/e2e/regression/mcp-workspace-toggle.spec.ts)
- [packages/app/e2e/regression/mobile-model-pickers.spec.ts](packages/app/e2e/regression/mobile-model-pickers.spec.ts)
- [packages/app/e2e/regression/session-summary.spec.ts](packages/app/e2e/regression/session-summary.spec.ts)
- [packages/app/e2e/regression/settings-search.spec.ts](packages/app/e2e/regression/settings-search.spec.ts)
- [packages/app/e2e/utils/console.ts](packages/app/e2e/utils/console.ts)
- [packages/app/src/providers/connect/chatgpt-usage-limit.stories.tsx](packages/app/src/providers/connect/chatgpt-usage-limit.stories.tsx)
- [packages/app/src/providers/connect/chatgpt-usage-limit.tsx](packages/app/src/providers/connect/chatgpt-usage-limit.tsx)
- [packages/app/src/providers/connect/chatgpt-welcome.stories.tsx](packages/app/src/providers/connect/chatgpt-welcome.stories.tsx)
- [packages/app/src/providers/connect/chatgpt-welcome.tsx](packages/app/src/providers/connect/chatgpt-welcome.tsx)
- [packages/app/src/providers/connect/controller.ts](packages/app/src/providers/connect/controller.ts)
- [packages/app/src/providers/connect/dialog.tsx](packages/app/src/providers/connect/dialog.tsx)
- [packages/app/src/providers/connect/form-machine.test.ts](packages/app/src/providers/connect/form-machine.test.ts)
- [packages/app/src/providers/connect/form-machine.ts](packages/app/src/providers/connect/form-machine.ts)
- [packages/app/src/providers/connect/machine.test.ts](packages/app/src/providers/connect/machine.test.ts)
- [packages/app/src/providers/connect/machine.ts](packages/app/src/providers/connect/machine.ts)
- [packages/app/src/providers/connect/mcp-dialog.tsx](packages/app/src/providers/connect/mcp-dialog.tsx)
- [packages/app/src/providers/connect/mcp-sign-in.tsx](packages/app/src/providers/connect/mcp-sign-in.tsx)
- [packages/app/src/providers/connect/mcp.tsx](packages/app/src/providers/connect/mcp.tsx)
- [packages/app/src/providers/models/manage.css](packages/app/src/providers/models/manage.css)
- [packages/app/src/providers/models/manage.tsx](packages/app/src/providers/models/manage.tsx)
- [packages/app/src/providers/models/select-dialog.css](packages/app/src/providers/models/select-dialog.css)
- [packages/app/src/providers/models/select-dialog.tsx](packages/app/src/providers/models/select-dialog.tsx)
- [packages/app/src/runtime/server/global-sync/utils.test.ts](packages/app/src/runtime/server/global-sync/utils.test.ts)
- [packages/app/src/runtime/server/global-sync/utils.ts](packages/app/src/runtime/server/global-sync/utils.ts)
- [packages/app/src/servers/registry/controller.ts](packages/app/src/servers/registry/controller.ts)
- [packages/app/src/servers/registry/row-menu.tsx](packages/app/src/servers/registry/row-menu.tsx)
- [packages/app/src/session/commands/fork-dialog.tsx](packages/app/src/session/commands/fork-dialog.tsx)
- [packages/app/src/session/composer/free-limit-panel.tsx](packages/app/src/session/composer/free-limit-panel.tsx)
- [packages/app/src/session/composer/go-limit-tray.tsx](packages/app/src/session/composer/go-limit-tray.tsx)
- [packages/app/src/session/fork.ts](packages/app/src/session/fork.ts)
- [packages/app/src/session/usage-exceeded-dialogs.test.ts](packages/app/src/session/usage-exceeded-dialogs.test.ts)
- [packages/app/src/session/usage-exceeded-dialogs.tsx](packages/app/src/session/usage-exceeded-dialogs.tsx)
- [packages/app/src/settings/models/models.tsx](packages/app/src/settings/models/models.tsx)
- [packages/app/src/settings/navigation.tsx](packages/app/src/settings/navigation.tsx)
- [packages/app/src/settings/palette.ts](packages/app/src/settings/palette.ts)
- [packages/app/src/settings/providers/account-actions.ts](packages/app/src/settings/providers/account-actions.ts)
- [packages/app/src/settings/providers/console-extensions.test.ts](packages/app/src/settings/providers/console-extensions.test.ts)
- [packages/app/src/settings/providers/console-extensions.ts](packages/app/src/settings/providers/console-extensions.ts)
- [packages/app/src/settings/providers/console-link.tsx](packages/app/src/settings/providers/console-link.tsx)
- [packages/app/src/settings/providers/extensions.tsx](packages/app/src/settings/providers/extensions.tsx)
- [packages/app/src/settings/providers/providers.tsx](packages/app/src/settings/providers/providers.tsx)
- [packages/app/src/settings/route.test.ts](packages/app/src/settings/route.test.ts)
- [packages/app/src/settings/route.ts](packages/app/src/settings/route.ts)
- [packages/app/src/settings/search-empty.tsx](packages/app/src/settings/search-empty.tsx)
- [packages/app/src/settings/search-machine.test.ts](packages/app/src/settings/search-machine.test.ts)
- [packages/app/src/settings/search-machine.ts](packages/app/src/settings/search-machine.ts)
- [packages/app/src/settings/search-reveal.ts](packages/app/src/settings/search-reveal.ts)
- [packages/app/src/settings/search.css](packages/app/src/settings/search.css)
- [packages/app/src/settings/search.tsx](packages/app/src/settings/search.tsx)
- [packages/app/src/settings/servers/inventory.test.ts](packages/app/src/settings/servers/inventory.test.ts)
- [packages/app/src/settings/servers/inventory.ts](packages/app/src/settings/servers/inventory.ts)
- [packages/app/src/settings/servers/machine.test.ts](packages/app/src/settings/servers/machine.test.ts)
- [packages/app/src/settings/servers/machine.ts](packages/app/src/settings/servers/machine.ts)
- [packages/app/src/settings/servers/servers.tsx](packages/app/src/settings/servers/servers.tsx)
- [packages/app/src/settings/servers/switcher.tsx](packages/app/src/settings/servers/switcher.tsx)
- [packages/app/src/settings/servers/unavailable.tsx](packages/app/src/settings/servers/unavailable.tsx)
- [packages/app/src/settings/settings.css](packages/app/src/settings/settings.css)
- [packages/app/src/settings/shell.tsx](packages/app/src/settings/shell.tsx)
- [packages/app/src/settings/surface.tsx](packages/app/src/settings/surface.tsx)
- [packages/app/src/settings/workspaces/project-extensions.tsx](packages/app/src/settings/workspaces/project-extensions.tsx)
- [packages/app/src/settings/workspaces/project-model.ts](packages/app/src/settings/workspaces/project-model.ts)
- [packages/app/src/settings/workspaces/project.css](packages/app/src/settings/workspaces/project.css)
- [packages/app/src/settings/workspaces/project.tsx](packages/app/src/settings/workspaces/project.tsx)
- [packages/app/src/settings/workspaces/projects.tsx](packages/app/src/settings/workspaces/projects.tsx)
- [packages/app/src/shell/layout/project-icon.tsx](packages/app/src/shell/layout/project-icon.tsx)
- [packages/app/src/shell/search-list.css](packages/app/src/shell/search-list.css)
- [packages/app/src/shell/titlebar/history.ts](packages/app/src/shell/titlebar/history.ts)
- [packages/app/test-browser/provider-catalog.test.ts](packages/app/test-browser/provider-catalog.test.ts)
- [packages/gui-plugins/src/details/i18n/en.ts](packages/gui-plugins/src/details/i18n/en.ts)
- [packages/gui-plugins/src/details/popover-machine.test.ts](packages/gui-plugins/src/details/popover-machine.test.ts)
- [packages/gui-plugins/src/details/popover-machine.ts](packages/gui-plugins/src/details/popover-machine.ts)
- [packages/gui-plugins/src/details/popover.tsx](packages/gui-plugins/src/details/popover.tsx)
- [packages/gui-plugins/src/details/server-panel.tsx](packages/gui-plugins/src/details/server-panel.tsx)
- [packages/gui-plugins/src/details/service-load-machine.test.ts](packages/gui-plugins/src/details/service-load-machine.test.ts)
- [packages/gui-plugins/src/details/service-load-machine.ts](packages/gui-plugins/src/details/service-load-machine.ts)
- [packages/gui-plugins/src/microsoft-office/slide-fonts-machine.test.ts](packages/gui-plugins/src/microsoft-office/slide-fonts-machine.test.ts)
- [packages/gui-plugins/src/microsoft-office/slide-fonts-machine.ts](packages/gui-plugins/src/microsoft-office/slide-fonts-machine.ts)
- [packages/gui-plugins/src/microsoft-office/slide-fonts.ts](packages/gui-plugins/src/microsoft-office/slide-fonts.ts)
- [packages/tui/src/component/usage.tsx](packages/tui/src/component/usage.tsx)
- [packages/tui/src/util/usage-limits.ts](packages/tui/src/util/usage-limits.ts)
- [packages/tui/test/util/usage-limits.test.ts](packages/tui/test/util/usage-limits.test.ts)
- [packages/ui/src/icons/icon/additional-icons.ts](packages/ui/src/icons/icon/additional-icons.ts)
- [packages/ui/src/icons/new-icons.ts](packages/ui/src/icons/new-icons.ts)

</details>



## Purpose and Scope

This page documents the detailed implementation of the OpenCode app's settings and preferences surfaces, located primarily under `packages/app/src/settings/` [packages/app/src/settings/settings.css:1-279](). It covers the architecture and data flow of general application settings, models and provider connections, keybinds, shell integration, workspace and project inventories, servers inventory, MCP and extension toggles, experimental feature flags, and the search system incorporated into settings. This page serves as a comprehensive technical reference for developers contributing to settings-related code.

---

## 1. Settings Surface & View Routing Architecture

The settings system is centralized around the `SettingsSurfaceProvider` context (defined in `packages/app/src/settings/surface.tsx`), which manages synchronization between the application settings view and the router's location state. This provider parses URL parameters to determine the active settings scope and subpage, dispatching navigation updates accordingly.

The settings UI supports three primary scope levels:
- **Root level:** Global app preferences such as appearance, general settings, notifications, and shortcuts [packages/app/src/settings/shell.tsx:39-44]().
- **Server level:** Settings scoped to a server connection including servers inventory, providers, models, extensions, workspaces, and projects [packages/app/src/settings/shell.tsx:46-51]().
- **Project level:** Nested settings scoped within a project under a specific server, including general project options and extensions [packages/app/src/settings/shell.tsx:69-73]().

The system implements navigation guards and redirects to handle asynchronous server discovery and disconnection events gracefully via `settingsViewRedirect` [packages/app/src/settings/shell.tsx:130-137]().

```mermaid
graph TD
    A["SettingsSurfaceProvider"] --> B["useLocation"]
    A --> C["parseSettingsView"]
    C --> D["SettingsRootTab"]
    C --> E["SettingsServerTab"]
    C --> F["SettingsProjectTab"]
    B --> G["SettingsScreen"]
    G --> H["SettingsGeneral"]
    G --> I["SettingsModels"]
    G --> J["SettingsProjects"]
    G --> K["SettingsKeybinds"]

    subgraph "Code Entities"
    A
    C
    G
    end

    subgraph "Natural Language Concepts"
    D
    E
    F
    end
```
*Diagram: Settings Navigation and View Routing Architecture bridging runtime service providers to UI screen components.*

Sources: `packages/app/src/settings/surface.tsx()`, `packages/app/src/settings/shell.tsx:39-137()`

---

## 2. Servers & Workspaces Inventory Management

The settings inventory subsystem manages the enumeration and state of active servers and their projects/workspaces.

- **Servers inventory** is coordinated via `useSettingsServers` and the loaded state in `packages/app/src/settings/servers/inventory.ts` [packages/app/src/settings/shell.tsx:22](). This includes servers added directly or through external extensions (SSH, WSL, etc.).
- **Projects inventory** is obtained from the server context (`useServerCtx`), combining tracked "live" projects and synced project metadata. Deduplication prevents redundant display and avoids reactive allocations that cause unwanted eviction/reload loops.
- **`SettingsProjects`** component provides the project list UI, with support for filtering by name, directory picking, and multi-addition of projects to server context [packages/app/src/settings/shell.tsx:26]().

```mermaid
graph TD
    A["useSettingsServers"] --> C["useSettingsServersLoaded"]
    B["serverPagesConnection"] --> C
    C --> D["SettingsServerList"]
    E["useGlobal"] --> F["ServerConnection.Any"]
    F --> G["SettingsProjects"]
    G --> H["SettingsProjectGeneral"]

    subgraph "Code Entities"
    A
    C
    E
    F
    G
    end

    subgraph "Natural Language Concepts"
    D
    H
    end
```
*Diagram: Server and Project Inventory resolution and data flow.*

Sources: `packages/app/src/settings/shell.tsx:22-26()`

---

## 3. Models & Provider Connections

The models settings panel and provider integrations are managed via `SettingsModels` [packages/app/src/settings/shell.tsx:18]() and `SettingsProviders` [packages/app/src/settings/shell.tsx:17]().

- Uses Effect Schema to persist and validate model-related preferences, such as collapsed state per server scope, via the persistence mechanism [packages/app/src/providers/connect/dialog.tsx:83-87]().
- Manages filtered lists of models, grouping, and provider metadata (`useProviders`, `useIntegrations`) [packages/app/src/providers/connect/controller.ts:50-51]().
- Model visibility toggling updates the centralized models service reactively through state mutations [packages/app/src/providers/models/select-dialog.tsx:110-154]().
- Provides programmatic focus and scrolling behavior for model provider sections when navigated within the UI [packages/app/src/providers/models/select-dialog.tsx:169-178]().

```mermaid
graph TD
    A["useProviders"] --> B["useIntegrations"]
    B --> C["SettingsProviders"]
    C --> D["DialogConnectProvider"]
    D --> E["createProviderDialogController"]
    E --> F["SettingsModels"]

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    F
    end

    subgraph "Natural Language Concepts"
    D
    F
    end
```
*Diagram: Model configuration persistence and provider grouping logic.*

Sources: `packages/app/src/settings/shell.tsx:17-18()`, `packages/app/src/providers/connect/controller.ts:31-40()`, `packages/app/src/providers/models/select-dialog.tsx:110-178()`

---

## 4. Keybinds Configuration & Recorder

The keybinds settings module manages keyboard shortcut mappings and recording:
- Defines logical grouping of keybinds into groups such as General, Session, Navigation, Model and Agent, Terminal, and Prompt.
- Keyboard event recording filters only non-modifier keys and composes normalized strings reflecting platform modifier conventions [packages/app/e2e/regression/session-summary.spec.ts:30-34]().
- Generates grouped and filtered views for display in the UI and synchronizes with local persistence storage [packages/app/e2e/regression/session-summary.spec.ts:56-57]().

```mermaid
graph TD
    A["parseKeybind"] --> B["formatKeybindParts"]
    B --> C["matchKeybinds"]
    C --> D["SettingsKeybinds"]

    subgraph "Code Entities"
    A
    B
    C
    D
    end

    subgraph "Natural Language Concepts"
    D
    end
```
*Diagram: Keybind recording and filtered catalog generation pipeline.*

Sources: `packages/app/src/providers/models/select-dialog.tsx:56()`, `packages/app/e2e/regression/session-summary.spec.ts:30-63()`

---

## 5. Shell Configuration

The shell configuration is managed through general settings components, allowing users to select their preferred shell from a list of available shells.
- Generates options for the select component, including an "auto" default and distinguishing terminal-only shells.
- Shell settings can be configured globally or per project, integrating with terminal execution layers and the process daemon [packages/app/src/settings/shell.tsx:12]().

Sources: `packages/app/src/settings/shell.tsx:12()`

---

## 6. Workspaces/Projects Configuration

The settings for workspaces and projects are handled by `SettingsWorkspaces` [packages/app/src/settings/shell.tsx:24]() and `SettingsProjects` [packages/app/src/settings/shell.tsx:26]().
- **`SettingsWorkspaces`** manages destinations and tracks recently used workspaces.
- **`SettingsProjects`** lists projects associated with the current server, allowing users to manage them. It supports adding new projects and viewing project-specific settings.
- Project-specific settings are accessed via `SettingsProjectGeneral` [packages/app/src/settings/shell.tsx:31]() and `ProjectSettingsExtensions` [packages/app/src/settings/shell.tsx:32](), which are nested within the project view.

Sources: `packages/app/src/settings/shell.tsx:24-32()`

---

## 7. MCP & Extensions Toggles

The extensions tab (`SettingsExtensions`) manages Model Context Protocol (MCP) servers, plugins, and skills [packages/app/src/settings/providers/extensions.tsx:33-36]() :
- **MCP Servers:** Synchronizes server connection states (`data.location.mcp.server.sync`) across default and project-specific locations [packages/app/src/settings/providers/extensions.tsx:50-55](). Allows enabling, disabling, and reconnecting MCP servers [packages/app/src/settings/providers/extensions.tsx:65-66]().
- **Plugins:** Lists and manages extension plugins via `serverSdk.api.plugin.list` with event subscription listeners for `plugin.updated` [packages/app/src/settings/providers/extensions.tsx:70-78]().
- **Skills:** Synchronizes and lists available skills per location [packages/app/src/settings/providers/extensions.tsx:90-94]().

```mermaid
graph TD
    A["SettingsExtensions"] --> B["useMcpController"]
    B --> C["data.location.mcp.server.sync"]
    C --> D["McpServer List"]
    A --> E["serverSdk.api.plugin.list"]
    E --> F["Plugin List"]
    A --> G["data.location.skill.sync"]
    G --> H["Skill List"]

    subgraph "Code Entities"
    A
    B
    C
    E
    G
    end

    subgraph "Natural Language Concepts"
    D
    F
    H
    end
```
*Diagram: Extensions, MCP, and Skills synchronization and management pipeline.*

Sources: `packages/app/src/settings/providers/extensions.tsx:33-94()`

---

## 8. Experimental Flags

Experimental features are managed in the `SettingsExperimental` component [packages/app/src/settings/shell.tsx:14]().
- The `experimentalSettingsAvailable` flag/function determines if any experimental settings are available to be displayed.
- These settings control the visibility of new UI designs, experimental MCP capabilities, and feature toggles.

Sources: `packages/app/src/settings/shell.tsx:14()`

---

## 9. Settings Search Engine & Empty States

The settings search supports rapid filtering of settings sections, items, and commands:
- Employs `ResizeObserver` and CSS keyframe animations to measure overflow and dynamically apply CSS mask gradients serving as fade indicators on input and scroll containers [packages/app/src/settings/settings.css:93-147]().
- Integrated into settings to filter numerous sections and provide accessible fallback messaging on empty search results [packages/app/src/shell/search-list.css:107-116]().
- The `surface.search` controller manages input focus, keyboard navigation, and result highlighting within the settings screen [packages/app/src/settings/shell.tsx:83-101]().

```mermaid
graph TD
    A["SettingsScreen"] --> B["surface.search.attach"]
    B --> C["ResizeObserver"]
    C --> D["CSS Mask Gradients"]
    A --> E["search.expanded"]
    E --> F["HTMLInputElement"]

    subgraph "Code Entities"
    A
    B
    E
    F
    end

    subgraph "Natural Language Concepts"
    C
    D
    end
```
*Diagram: Search catalog integration and measurement pipeline.*

Sources: `packages/app/src/settings/settings.css:93-147()`, `packages/app/src/shell/search-list.css:107-116()`, `packages/app/src/settings/shell.tsx:83-101()`

---

## 10. Styling, Container Queries & Layout

The settings UI layout is styled with scoped CSS and utility classes, leveraging CSS container queries for responsive and complex layouts [packages/app/src/settings/settings.css:1-279]().
- Core styles reside in `packages/app/src/settings/settings.css`.
- Settings screens implement a layout with a fixed 328px sidebar for navigation tabs and a flexible content panel capped at 720px width [packages/app/src/settings/settings.css:39-60]().
- Applies shell inset variables (`--shell-inline-inset`, `--shell-top-inset`, `--shell-bottom-inset`) to position the settings screen precisely within the desktop and web app shells [packages/app/src/settings/settings.css:11-15]().

Sources: `packages/app/src/settings/settings.css:1-279()`

---

## Summary Table of Key Components

| Settings Surface         | Description                                           | Primary Location                          |
|-------------------------|-------------------------------------------------------|-------------------------------------------|
| `SettingsSurfaceProvider` | Root context provider syncing settings view with router | `packages/app/src/settings/surface.tsx`   |
| Servers Inventory       | Managing active servers including extensions            | `packages/app/src/settings/servers/inventory.ts` |
| Projects Inventory      | Projects tracked per server, with filtering & adding UI | `packages/app/src/settings/workspaces/projects.tsx` |
| Models Panel            | Model visibility, provider grouping, persisted state    | `packages/app/src/settings/models/models.tsx` |
| Keybinds Manager        | Keyboard shortcut mapping, recording, fuzzy search     | `packages/app/src/settings/keybinds/keybinds.tsx` |
| Shell Configuration     | Selecting and managing the default shell               | `packages/app/src/settings/general/general.tsx` |
| Workspaces/Projects     | Managing workspace destinations and project settings   | `packages/app/src/settings/workspaces/workspaces.tsx` |
| MCP & Extensions        | Managing MCP servers, plugins, and skills              | `packages/app/src/settings/providers/extensions.tsx` |
| Experimental Flags      | Toggling experimental features                         | `packages/app/src/settings/experimental/experimental.tsx` |
| Settings Search         | Fast search with tracking and overflow hints           | `packages/app/src/settings/shell.tsx` & CSS |
| UI Styling and Layout   | CSS container queries and utility classes for layout   | `packages/app/src/settings/settings.css` |

---

# Page: Session UI Library

# Session UI Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/README.md](packages/app/README.md)
- [packages/app/e2e/regression/patch-sticky-header.spec.ts](packages/app/e2e/regression/patch-sticky-header.spec.ts)
- [packages/app/e2e/regression/session-timeline-locale-projection.spec.ts](packages/app/e2e/regression/session-timeline-locale-projection.spec.ts)
- [packages/app/e2e/regression/session-timeline-reducer-projection.spec.ts](packages/app/e2e/regression/session-timeline-reducer-projection.spec.ts)
- [packages/app/e2e/regression/session-timeline-tool-projection.spec.ts](packages/app/e2e/regression/session-timeline-tool-projection.spec.ts)
- [packages/app/playwright.config.ts](packages/app/playwright.config.ts)
- [packages/app/src/session/timeline/controller-projection.test.ts](packages/app/src/session/timeline/controller-projection.test.ts)
- [packages/app/src/session/timeline/controller-projection.ts](packages/app/src/session/timeline/controller-projection.ts)
- [packages/app/src/session/timeline/controller.tsx](packages/app/src/session/timeline/controller.tsx)
- [packages/app/test-browser/playwright-config.test.ts](packages/app/test-browser/playwright-config.test.ts)
- [packages/core/src/plugin/websearch/exa.ts](packages/core/src/plugin/websearch/exa.ts)
- [packages/core/src/plugin/websearch/firecrawl.ts](packages/core/src/plugin/websearch/firecrawl.ts)
- [packages/core/src/plugin/websearch/index.ts](packages/core/src/plugin/websearch/index.ts)
- [packages/core/src/plugin/websearch/mcp.ts](packages/core/src/plugin/websearch/mcp.ts)
- [packages/core/src/plugin/websearch/parallel.ts](packages/core/src/plugin/websearch/parallel.ts)
- [packages/core/src/plugin/websearch/provider.ts](packages/core/src/plugin/websearch/provider.ts)
- [packages/core/src/plugin/websearch/tavily.ts](packages/core/src/plugin/websearch/tavily.ts)
- [packages/core/src/plugin/websearch/tinyfish.ts](packages/core/src/plugin/websearch/tinyfish.ts)
- [packages/core/test/plugin/websearch-fixture.ts](packages/core/test/plugin/websearch-fixture.ts)
- [packages/core/test/plugin/websearch.test.ts](packages/core/test/plugin/websearch.test.ts)
- [packages/desktop/README.md](packages/desktop/README.md)
- [packages/desktop/perf/startup.bench.ts](packages/desktop/perf/startup.bench.ts)
- [packages/session-ui/component-tests/file-media.fixture.tsx](packages/session-ui/component-tests/file-media.fixture.tsx)
- [packages/session-ui/component-tests/file-media.spec.ts](packages/session-ui/component-tests/file-media.spec.ts)
- [packages/session-ui/component-tests/markdown.fixture.tsx](packages/session-ui/component-tests/markdown.fixture.tsx)
- [packages/session-ui/component-tests/markdown.spec.ts](packages/session-ui/component-tests/markdown.spec.ts)
- [packages/session-ui/component-tests/patch-group.spec.ts](packages/session-ui/component-tests/patch-group.spec.ts)
- [packages/session-ui/component-tests/session-lifecycle.spec.ts](packages/session-ui/component-tests/session-lifecycle.spec.ts)
- [packages/session-ui/component-tests/session-message-projection.spec.ts](packages/session-ui/component-tests/session-message-projection.spec.ts)
- [packages/session-ui/component-tests/session-review-comments.spec.ts](packages/session-ui/component-tests/session-review-comments.spec.ts)
- [packages/session-ui/component-tests/session-timeline-mobile.spec.ts](packages/session-ui/component-tests/session-timeline-mobile.spec.ts)
- [packages/session-ui/component-tests/session-timeline-reasoning.spec.ts](packages/session-ui/component-tests/session-timeline-reasoning.spec.ts)
- [packages/session-ui/component-tests/session-tool-projection.spec.ts](packages/session-ui/component-tests/session-tool-projection.spec.ts)
- [packages/session-ui/component-tests/tool-disclosure.spec.ts](packages/session-ui/component-tests/tool-disclosure.spec.ts)
- [packages/session-ui/component-tests/tool-group-sticky.spec.ts](packages/session-ui/component-tests/tool-group-sticky.spec.ts)
- [packages/session-ui/component-tests/tool-group.spec.ts](packages/session-ui/component-tests/tool-group.spec.ts)
- [packages/session-ui/package.json](packages/session-ui/package.json)
- [packages/session-ui/src/components/basic-tool.css](packages/session-ui/src/components/basic-tool.css)
- [packages/session-ui/src/components/basic-tool.tsx](packages/session-ui/src/components/basic-tool.tsx)
- [packages/session-ui/src/components/file-media-machine.test.ts](packages/session-ui/src/components/file-media-machine.test.ts)
- [packages/session-ui/src/components/file-media-machine.ts](packages/session-ui/src/components/file-media-machine.ts)
- [packages/session-ui/src/components/file-media.tsx](packages/session-ui/src/components/file-media.tsx)
- [packages/session-ui/src/components/file-search.tsx](packages/session-ui/src/components/file-search.tsx)
- [packages/session-ui/src/components/file.css](packages/session-ui/src/components/file.css)
- [packages/session-ui/src/components/line-comment-styles.ts](packages/session-ui/src/components/line-comment-styles.ts)
- [packages/session-ui/src/components/line-comment.tsx](packages/session-ui/src/components/line-comment.tsx)
- [packages/session-ui/src/components/markdown-cache-machine.test.ts](packages/session-ui/src/components/markdown-cache-machine.test.ts)
- [packages/session-ui/src/components/markdown-cache-machine.ts](packages/session-ui/src/components/markdown-cache-machine.ts)
- [packages/session-ui/src/components/markdown-cache.tsx](packages/session-ui/src/components/markdown-cache.tsx)
- [packages/session-ui/src/components/markdown-worker.ts](packages/session-ui/src/components/markdown-worker.ts)
- [packages/session-ui/src/components/markdown.css](packages/session-ui/src/components/markdown.css)
- [packages/session-ui/src/components/markdown.tsx](packages/session-ui/src/components/markdown.tsx)
- [packages/session-ui/src/components/message-nav.css](packages/session-ui/src/components/message-nav.css)
- [packages/session-ui/src/components/message-part.css](packages/session-ui/src/components/message-part.css)
- [packages/session-ui/src/components/message-part.tsx](packages/session-ui/src/components/message-part.tsx)
- [packages/session-ui/src/components/session-retry.tsx](packages/session-ui/src/components/session-retry.tsx)
- [packages/session-ui/src/components/session-review-machine.test.ts](packages/session-ui/src/components/session-review-machine.test.ts)
- [packages/session-ui/src/components/session-review-machine.ts](packages/session-ui/src/components/session-review-machine.ts)
- [packages/session-ui/src/components/session-review.stories.tsx](packages/session-ui/src/components/session-review.stories.tsx)
- [packages/session-ui/src/components/session-review.tsx](packages/session-ui/src/components/session-review.tsx)
- [packages/session-ui/src/components/tool-error-card.css](packages/session-ui/src/components/tool-error-card.css)
- [packages/session-ui/src/components/tool-error-card.tsx](packages/session-ui/src/components/tool-error-card.tsx)
- [packages/session-ui/src/components/tool-status-title.css](packages/session-ui/src/components/tool-status-title.css)
- [packages/session-ui/src/message/attachment-media-machine.test.ts](packages/session-ui/src/message/attachment-media-machine.test.ts)
- [packages/session-ui/src/message/attachment-media-machine.ts](packages/session-ui/src/message/attachment-media-machine.ts)
- [packages/session-ui/src/message/current-message.tsx](packages/session-ui/src/message/current-message.tsx)
- [packages/session-ui/src/message/message-content.tsx](packages/session-ui/src/message/message-content.tsx)
- [packages/session-ui/src/pierre/file-find.ts](packages/session-ui/src/pierre/file-find.ts)
- [packages/session-ui/src/storybook/current-session-fixtures.ts](packages/session-ui/src/storybook/current-session-fixtures.ts)
- [packages/session-ui/src/timeline-next/compaction.tsx](packages/session-ui/src/timeline-next/compaction.tsx)
- [packages/session-ui/src/timeline-next/event-row.tsx](packages/session-ui/src/timeline-next/event-row.tsx)
- [packages/session-ui/src/timeline-next/events.ts](packages/session-ui/src/timeline-next/events.ts)
- [packages/session-ui/src/timeline-next/projection.test.ts](packages/session-ui/src/timeline-next/projection.test.ts)
- [packages/session-ui/src/timeline-next/projection.ts](packages/session-ui/src/timeline-next/projection.ts)
- [packages/session-ui/src/timeline-next/row.tsx](packages/session-ui/src/timeline-next/row.tsx)
- [packages/session-ui/src/timeline-next/rules.test.ts](packages/session-ui/src/timeline-next/rules.test.ts)
- [packages/session-ui/src/timeline-next/rules.ts](packages/session-ui/src/timeline-next/rules.ts)
- [packages/session-ui/src/timeline-next/status-line.tsx](packages/session-ui/src/timeline-next/status-line.tsx)
- [packages/session-ui/src/timeline-next/timeline-next.css](packages/session-ui/src/timeline-next/timeline-next.css)
- [packages/session-ui/src/timeline-next/tools/context-group.tsx](packages/session-ui/src/timeline-next/tools/context-group.tsx)
- [packages/session-ui/src/timeline-next/tools/shell.tsx](packages/session-ui/src/timeline-next/tools/shell.tsx)
- [packages/session-ui/src/timeline/detail.ts](packages/session-ui/src/timeline/detail.ts)
- [packages/session-ui/src/timeline/file-changes.stories.tsx](packages/session-ui/src/timeline/file-changes.stories.tsx)
- [packages/session-ui/src/timeline/projection.test.ts](packages/session-ui/src/timeline/projection.test.ts)
- [packages/session-ui/src/timeline/projection.ts](packages/session-ui/src/timeline/projection.ts)
- [packages/session-ui/src/timeline/research-and-agents.stories.tsx](packages/session-ui/src/timeline/research-and-agents.stories.tsx)
- [packages/session-ui/src/timeline/rows-current.test.ts](packages/session-ui/src/timeline/rows-current.test.ts)
- [packages/session-ui/src/timeline/session-timeline-row.tsx](packages/session-ui/src/timeline/session-timeline-row.tsx)
- [packages/session-ui/src/timeline/terminal-work.stories.tsx](packages/session-ui/src/timeline/terminal-work.stories.tsx)
- [packages/session-ui/src/timeline/timeline-row.stories.tsx](packages/session-ui/src/timeline/timeline-row.stories.tsx)
- [packages/session-ui/src/timeline/timeline-row.ts](packages/session-ui/src/timeline/timeline-row.ts)
- [packages/session-ui/src/tools/tool-group.stories.tsx](packages/session-ui/src/tools/tool-group.stories.tsx)
- [packages/session-ui/src/tools/tool-renderer.tsx](packages/session-ui/src/tools/tool-renderer.tsx)
- [packages/session-ui/src/v2/components/session-review-file-preview-v2.tsx](packages/session-ui/src/v2/components/session-review-file-preview-v2.tsx)
- [packages/session-ui/src/v2/components/session-review-v2.css](packages/session-ui/src/v2/components/session-review-v2.css)
- [packages/session-ui/src/v2/components/session-review-v2.tsx](packages/session-ui/src/v2/components/session-review-v2.tsx)
- [packages/session-ui/src/v2/components/sidebar-presence-machine.test.ts](packages/session-ui/src/v2/components/sidebar-presence-machine.test.ts)
- [packages/session-ui/src/v2/components/sidebar-presence-machine.ts](packages/session-ui/src/v2/components/sidebar-presence-machine.ts)
- [packages/tui/src/mini/permission.shared.ts](packages/tui/src/mini/permission.shared.ts)
- [packages/tui/src/util/permission.ts](packages/tui/src/util/permission.ts)
- [packages/tui/src/util/tool-display.ts](packages/tui/src/util/tool-display.ts)
- [packages/tui/test/mini/permission.shared.test.ts](packages/tui/test/mini/permission.shared.test.ts)
- [packages/tui/test/util/tool-display.test.ts](packages/tui/test/util/tool-display.test.ts)
- [packages/ui/src/components/text-field.css](packages/ui/src/components/text-field.css)
- [packages/ui/src/components/text-field.tsx](packages/ui/src/components/text-field.tsx)
- [packages/ui/src/i18n/en.ts](packages/ui/src/i18n/en.ts)
- [packages/ui/src/navigation/tabs/tabs.css](packages/ui/src/navigation/tabs/tabs.css)

</details>



## Purpose & Scope

This page documents the architecture and implementation of `packages/session-ui`, the dedicated component and projection library powering OpenCode's chat session timelines. It covers timeline projection algorithms, reactive row mapping, message part dispatchers, tool presentation and execution renderers, the markdown parsing pipeline (including the `packages/patchmark` markdown parser) and web worker highlighting system, as well as storybook fixtures and component testing strategies [packages/session-ui/package.json:1-91]().

---

## Timeline Projection & Row Structure

The session timeline transforms raw backend message streams into structured, renderable row types. This pipeline is managed primarily by the functions `createTimelineProjection` and `createReactiveTimelineProjection` in `packages/session-ui/src/timeline/projection.ts`. These functions collaborate closely with the `TimelineRow` data types declared in `packages/session-ui/src/timeline/projection.ts` and `packages/session-ui/src/timeline/timeline-row.ts`, encapsulating the various row types the UI renders, such as user messages, assistant parts, shell outputs, notices, and thinking indicators [packages/session-ui/src/timeline/projection.ts:98-182]().

- **Row Derivation:**  
  The function `Timeline.constructSessionMessageRows` is the core transformer that analyzes the chronological list of messages (`SessionMessageInfo[]`), the current reasoning mode (`hidden`, `compact`, or `full`), session status, and optional parameters like pending input IDs, to produce a linear ordered list of typed timeline rows [packages/session-ui/src/timeline/projection.ts:98-112]().

- **Reactive Projection:**  
  The `createReactiveTimelineProjection` wraps the row projection in Solid.js reactive primitives (`createMemo`) so that timeline row lists update efficiently as new messages or session statuses arrive, minimizing unnecessary recomputation [packages/session-ui/src/timeline/projection.ts:142-186]().

- **Row Reusability:**  
  The helper `reuseTimelineRows` compares previous and new row lists to maintain identity where possible, optimizing rendering performance by preventing reactivity from recreating elements unnecessarily [packages/session-ui/src/timeline/projection.ts:114-114]().

### Timeline Projection Pipeline (Natural Language to Code Entity Mapping)

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    NL_USER["User Prompt & Attachments"]
    NL_ASSISTANT["Assistant Reasoning & Text"]
    NL_TOOL["Tool Calls & Shell Output"]
  end

  subgraph "Code Entity Space"
    SM["SessionMessageInfo[]\n(@opencode/client/promise)"]
    TP["createTimelineProjection / createReactiveTimelineProjection\n(packages/session-ui/src/timeline/projection.ts)"]
    TR["TimelineRow\n(packages/session-ui/src/timeline/projection.ts)"]
    SR["createSessionTimelineRowRenderer\n(packages/session-ui/src/timeline/session-timeline-row.tsx)"]
  end

  NL_USER --> SM
  NL_ASSISTANT --> SM
  NL_TOOL --> SM
  SM --> TP
  TP --> TR
  TR --> SR
```

Sources:  
[packages/session-ui/src/timeline/projection.ts:98-186](),  
[packages/session-ui/src/timeline/session-timeline-row.tsx:94-115]()

---

## Message Parts & Content Display

Messages in a session are composed of multiple parts (or content elements), and each part is rendered appropriately with styles and interaction affordances.

- **User Messages:**  
  Styled with right-aligned layout and supporting multiple attachments such as images and files, user messages are encoded with CSS custom properties for mention highlighting and use truncation and copy utilities [packages/session-ui/src/components/message-part.css:1-187]().

- **Assistant Content:**  
  Assistant messages render various parts including text, reasoning steps, and tool outputs. The components `AssistantTextContent`, `AssistantReasoningContent`, and grouped tool renders handle these with expand/collapse controls and animated visibility [packages/session-ui/src/components/message-part.tsx:1-3](), [packages/session-ui/src/message/message-content.tsx:1-54]().

- **Diagnostics & Errors:**  
  Error diagnostics related to tools or shell sessions are presented inline with messages, showing error labels and contextual location markers. The `toolMetadata` and decoding functions in `packages/session-ui/src/tools/tool-renderer.tsx` filter and decode diagnostic information from tool metadata [packages/session-ui/src/tools/tool-renderer.tsx:158-188]().

Sources:  
[packages/session-ui/src/components/message-part.css:1-187](),  
[packages/session-ui/src/components/message-part.tsx:1-3](),  
[packages/session-ui/src/message/message-content.tsx:1-54](),  
[packages/session-ui/src/tools/tool-renderer.tsx:158-188]()

---

## Tool Renderers & Execution Views

Agent tools invoked during a session—such as file reads, edits, shell commands, patches, and subagents—are presented in the UI via dedicated tool renderer components gathered in `packages/session-ui/src/tools/tool-renderer.tsx`.

- **Tool Grouping and Visual Families:**  
  Tools are visually grouped by family (e.g., context reads, shell outputs, file patches). Each tool group's rendering includes headers with metadata (tool name, status), summaries, and detailed content [packages/session-ui/src/tools/tool-renderer.tsx:1-68]().

- **Shell Submessages:**  
  The component `ShellSubmessage` animates output text expansion and opacity on mount if `animate` is true, leveraging spring physics and easing curves via `solid-motion` [packages/session-ui/src/tools/tool-renderer.tsx:88-125]().

- **Error Cards:**  
  Tool executions which failed are wrapped in the `ToolErrorCard` component that displays error messages, exit codes, or stack traces [packages/session-ui/src/tools/tool-renderer.tsx:33]().

- **Basic and Generic Tool Components:**  
  Common UI patterns for tool displays reuse components like `BasicTool` and `GenericTool` from `packages/session-ui/src/components/basic-tool.tsx`, providing standard layouts and interaction primitives [packages/session-ui/src/tools/tool-renderer.tsx:29]().

### Tool Rendering Dispatch (Natural Language to Code Entity Mapping)

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    T_SHELL["Shell Command Execution"]
    T_EDIT["File Edit / Write Patch"]
    T_READ["File Read / Search"]
  end

  subgraph "Code Entity Space"
    TRN["ShellSubmessage / toolInput / toolMetadata\n(packages/session-ui/src/tools/tool-renderer.tsx)"]
    BT["BasicTool / GenericTool\n(packages/session-ui/src/components/basic-tool.tsx)"]
    SS["ShellSubmessage\n(packages/session-ui/src/tools/tool-renderer.tsx)"]
    TEC["ToolErrorCard\n(packages/session-ui/src/components/tool-error-card.tsx)"]
  end

  T_SHELL --> TRN
  T_EDIT --> TRN
  T_READ --> TRN
  TRN --> BT
  TRN --> SS
  TRN --> TEC
```

Sources:  
[packages/session-ui/src/tools/tool-renderer.tsx:29-125](),  
[packages/session-ui/src/tools/tool-renderer.tsx:158-188]()

---

## Markdown Pipeline, Worker, and Caching

Rendering rich text answers and tool outputs is powered by a robust markdown pipeline that includes sanitization, incremental streaming parsing (leveraging `packages/patchmark`), syntax highlighting via web workers, and caching.

- **Markdown Component:**  
  The main `Markdown` component is implemented in `packages/session-ui/src/components/markdown.tsx` with styles in `packages/session-ui/src/components/markdown.css`. It supports parsing GitHub-flavored Markdown, inline code spans, local file links, sanitized HTML, and embedded mermaid diagrams [packages/session-ui/src/components/markdown.tsx:1-77](), [packages/session-ui/src/components/markdown.css:1-50]().

- **Worker-based Syntax Highlighting:**  
  To avoid blocking the UI thread, syntax highlighting uses a dedicated worker running shiki with streaming updates. Functions like `highlightStreamingCode` asynchronously yield tokens to the UI for live rendering [packages/session-ui/src/components/markdown.tsx:25-32]().

- **Caching Layer:**  
  The library caches previously rendered markdown blocks and syntax-highlighted tokens keyed by content hashes, eliminating duplicate rendering on repeated session snapshots [packages/session-ui/src/components/markdown.tsx:35-41]().

Sources:  
[packages/session-ui/src/components/markdown.tsx:1-77](),  
[packages/session-ui/src/components/markdown.css:1-50]()

---

## Storybook Fixtures & Component Tests

`packages/session-ui` ensures correctness via automated component and integration tests, as well as reusable Storybook fixtures that simulate diverse message and tool scenarios [packages/session-ui/package.json:56-62]().

- **Playwright Component Tests:**  
  Under `packages/session-ui/component-tests/`, tests like `markdown.spec.ts` cover critical functionalities such as sanitization security, incremental streaming rendering, and mermaid diagram integration [packages/session-ui/component-tests/markdown.spec.ts:1-128]().

- **Timeline Row Tests:**  
  Tests like `rows-current.test.ts` validate correct derivation of timeline rows from message streams, ensuring proper row keys, active message IDs, and turn construction [packages/session-ui/src/timeline/rows-current.test.ts:1-68]().

Sources:  
[packages/session-ui/package.json:56-62](),  
[packages/session-ui/component-tests/markdown.spec.ts:1-128](),  
[packages/session-ui/src/timeline/rows-current.test.ts:1-68]()

---

## Summary

`packages/session-ui` constitutes the core UI library responsible for transforming raw session data into structured, performant, and interactive timelines. Its key responsibilities include:

- Projecting session messages into timeline rows with nuanced handling of various message types and reasoning modes [packages/session-ui/src/timeline/projection.ts:98-186]().
- Rendering message parts with rich display of text, reasoning, tool results, attachments, and diagnostics [packages/session-ui/src/message/message-content.tsx:1-54]().
- Presenting agent tool executions using grouped, stateful, animated components [packages/session-ui/src/tools/tool-renderer.tsx:1-125]().
- Supporting secure, efficient, and reactive markdown rendering with syntax highlighting offloaded to a worker thread [packages/session-ui/src/components/markdown.tsx:1-77]().
- Backing UI consistency and regression safety with storybook fixtures and comprehensive component tests [packages/session-ui/component-tests/markdown.spec.ts:1-128]().

Sources:  
All above-cited files.

---

# Page: UI Component Library

# UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/component-tests/dialog-popups.spec.ts](packages/app/component-tests/dialog-popups.spec.ts)
- [packages/app/component-tests/image-preview.spec.ts](packages/app/component-tests/image-preview.spec.ts)
- [packages/app/component-tests/input-surfaces.spec.ts](packages/app/component-tests/input-surfaces.spec.ts)
- [packages/app/src/providers/models/models.test.ts](packages/app/src/providers/models/models.test.ts)
- [packages/app/src/providers/models/models.tsx](packages/app/src/providers/models/models.tsx)
- [packages/app/src/providers/models/unpaid.tsx](packages/app/src/providers/models/unpaid.tsx)
- [packages/app/src/shell/notifications/coordinator.ts](packages/app/src/shell/notifications/coordinator.ts)
- [packages/app/src/shell/titlebar/sidebar-view-menu.tsx](packages/app/src/shell/titlebar/sidebar-view-menu.tsx)
- [packages/app/src/tips/model.ts](packages/app/src/tips/model.ts)
- [packages/app/src/tips/queue.test.ts](packages/app/src/tips/queue.test.ts)
- [packages/app/src/tips/queue.ts](packages/app/src/tips/queue.ts)
- [packages/plugin/src/gui/icon-name.ts](packages/plugin/src/gui/icon-name.ts)
- [packages/session-ui/component-tests/mermaid-preview.spec.ts](packages/session-ui/component-tests/mermaid-preview.spec.ts)
- [packages/session-ui/src/components/diagram-preview.tsx](packages/session-ui/src/components/diagram-preview.tsx)
- [packages/session-ui/src/components/image-preview.tsx](packages/session-ui/src/components/image-preview.tsx)
- [packages/session-ui/src/components/markdown-inline-code-kind.test.ts](packages/session-ui/src/components/markdown-inline-code-kind.test.ts)
- [packages/session-ui/src/components/markdown-inline-code-kind.ts](packages/session-ui/src/components/markdown-inline-code-kind.ts)
- [packages/session-ui/src/timeline/mermaid.stories.tsx](packages/session-ui/src/timeline/mermaid.stories.tsx)
- [packages/ui/script/colors.txt](packages/ui/script/colors.txt)
- [packages/ui/src/components/diagram-preview.css](packages/ui/src/components/diagram-preview.css)
- [packages/ui/src/components/diagram-preview.tsx](packages/ui/src/components/diagram-preview.tsx)
- [packages/ui/src/components/image-flight-machine.test.ts](packages/ui/src/components/image-flight-machine.test.ts)
- [packages/ui/src/components/image-flight-machine.ts](packages/ui/src/components/image-flight-machine.ts)
- [packages/ui/src/components/image-flight.test.ts](packages/ui/src/components/image-flight.test.ts)
- [packages/ui/src/components/image-flight.ts](packages/ui/src/components/image-flight.ts)
- [packages/ui/src/components/image-preview.css](packages/ui/src/components/image-preview.css)
- [packages/ui/src/components/image-preview.tsx](packages/ui/src/components/image-preview.tsx)
- [packages/ui/src/components/image-zoom-machine.test.ts](packages/ui/src/components/image-zoom-machine.test.ts)
- [packages/ui/src/components/image-zoom-machine.ts](packages/ui/src/components/image-zoom-machine.ts)
- [packages/ui/src/components/image-zoom.test.ts](packages/ui/src/components/image-zoom.test.ts)
- [packages/ui/src/components/image-zoom.ts](packages/ui/src/components/image-zoom.ts)
- [packages/ui/src/components/list.css](packages/ui/src/components/list.css)
- [packages/ui/src/components/list.tsx](packages/ui/src/components/list.tsx)
- [packages/ui/src/context/dialog-machine.test.ts](packages/ui/src/context/dialog-machine.test.ts)
- [packages/ui/src/context/dialog-machine.ts](packages/ui/src/context/dialog-machine.ts)
- [packages/ui/src/context/dialog.tsx](packages/ui/src/context/dialog.tsx)
- [packages/ui/src/feedback/toast/toast.tsx](packages/ui/src/feedback/toast/toast.tsx)
- [packages/ui/src/forms/checkbox/checkbox-compact.css](packages/ui/src/forms/checkbox/checkbox-compact.css)
- [packages/ui/src/forms/checkbox/checkbox.stories.tsx](packages/ui/src/forms/checkbox/checkbox.stories.tsx)
- [packages/ui/src/forms/checkbox/checkbox.tsx](packages/ui/src/forms/checkbox/checkbox.tsx)
- [packages/ui/src/forms/select/select.css](packages/ui/src/forms/select/select.css)
- [packages/ui/src/forms/select/select.stories.tsx](packages/ui/src/forms/select/select.stories.tsx)
- [packages/ui/src/forms/select/select.tsx](packages/ui/src/forms/select/select.tsx)
- [packages/ui/src/forms/text-input/text-input.css](packages/ui/src/forms/text-input/text-input.css)
- [packages/ui/src/forms/text-input/text-input.tsx](packages/ui/src/forms/text-input/text-input.tsx)
- [packages/ui/src/forms/textarea/textarea.css](packages/ui/src/forms/textarea/textarea.css)
- [packages/ui/src/forms/textarea/textarea.tsx](packages/ui/src/forms/textarea/textarea.tsx)
- [packages/ui/src/hooks/list-machine.test.ts](packages/ui/src/hooks/list-machine.test.ts)
- [packages/ui/src/hooks/list-machine.ts](packages/ui/src/hooks/list-machine.ts)
- [packages/ui/src/hooks/use-filtered-list.test.ts](packages/ui/src/hooks/use-filtered-list.test.ts)
- [packages/ui/src/hooks/use-filtered-list.tsx](packages/ui/src/hooks/use-filtered-list.tsx)
- [packages/ui/src/icons/catalog.ts](packages/ui/src/icons/catalog.ts)
- [packages/ui/src/navigation/menu/menu.css](packages/ui/src/navigation/menu/menu.css)
- [packages/ui/src/navigation/menu/menu.stories.tsx](packages/ui/src/navigation/menu/menu.stories.tsx)
- [packages/ui/src/navigation/menu/menu.tsx](packages/ui/src/navigation/menu/menu.tsx)
- [packages/ui/src/navigation/menu/submenu-machine.test.ts](packages/ui/src/navigation/menu/submenu-machine.test.ts)
- [packages/ui/src/navigation/menu/submenu-machine.ts](packages/ui/src/navigation/menu/submenu-machine.ts)
- [packages/ui/src/overlays/dialog/dialog.stories.tsx](packages/ui/src/overlays/dialog/dialog.stories.tsx)
- [packages/ui/src/overlays/dialog/dialog.tsx](packages/ui/src/overlays/dialog/dialog.tsx)
- [packages/ui/src/styles/index.css](packages/ui/src/styles/index.css)
- [packages/ui/src/styles/tailwind/colors.css](packages/ui/src/styles/tailwind/colors.css)
- [packages/ui/src/styles/theme.css](packages/ui/src/styles/theme.css)
- [packages/ui/src/styles/tokens/theme.css](packages/ui/src/styles/tokens/theme.css)
- [packages/ui/src/theme/color.ts](packages/ui/src/theme/color.ts)
- [packages/ui/src/theme/desktop-theme.schema.json](packages/ui/src/theme/desktop-theme.schema.json)
- [packages/ui/src/theme/resolve.ts](packages/ui/src/theme/resolve.ts)
- [packages/ui/src/theme/themes/aura.json](packages/ui/src/theme/themes/aura.json)
- [packages/ui/src/theme/themes/ayu.json](packages/ui/src/theme/themes/ayu.json)
- [packages/ui/src/theme/themes/carbonfox.json](packages/ui/src/theme/themes/carbonfox.json)
- [packages/ui/src/theme/themes/catppuccin.json](packages/ui/src/theme/themes/catppuccin.json)
- [packages/ui/src/theme/themes/dracula.json](packages/ui/src/theme/themes/dracula.json)
- [packages/ui/src/theme/themes/gruvbox.json](packages/ui/src/theme/themes/gruvbox.json)
- [packages/ui/src/theme/themes/monokai.json](packages/ui/src/theme/themes/monokai.json)
- [packages/ui/src/theme/themes/nightowl.json](packages/ui/src/theme/themes/nightowl.json)
- [packages/ui/src/theme/themes/nord.json](packages/ui/src/theme/themes/nord.json)
- [packages/ui/src/theme/themes/oc-2.json](packages/ui/src/theme/themes/oc-2.json)
- [packages/ui/src/theme/types.ts](packages/ui/src/theme/types.ts)
- [packages/ui/src/theme/v2/default-primitives.ts](packages/ui/src/theme/v2/default-primitives.ts)
- [packages/ui/src/theme/v2/foreground.ts](packages/ui/src/theme/v2/foreground.ts)
- [packages/ui/src/theme/v2/mapping.ts](packages/ui/src/theme/v2/mapping.ts)
- [packages/ui/src/theme/v2/resolve.test.ts](packages/ui/src/theme/v2/resolve.test.ts)
- [packages/ui/src/theme/v2/resolve.ts](packages/ui/src/theme/v2/resolve.ts)
- [patches/@kobalte%2Fcore@0.13.13.patch](patches/@kobalte%2Fcore@0.13.13.patch)

</details>



## Purpose & Scope

This document provides a comprehensive technical overview of `@opencode-ai/ui` (`packages/ui`), the shared UI component library for OpenCode, along with its visual catalog harness in `packages/stories`. It details the component export topology (including list, button, dialog, tabs, menus, icons, and image preview), reactive hooks like `useFilteredList` and dialog layers, the layered styling architecture with Tailwind CSS, theme tokens and the canonical `oc-2` theme definition, and internationalization (i18n) catalogs.

Sources: [packages/ui/package.json:1-80](), [packages/ui/src/styles/index.css:1-37]()

---

## Component Exports & Architecture

The `@opencode-ai/ui` package exposes a modular export structure optimized for granular imports and tree-shaking by downstream consumers such as `packages/app` and `packages/tui`.

### Key Component Modules
- **List (`./*`)**: A performant, keyboard-navigable list component supporting filtering, grouping, and active selection via `useFilteredList` [packages/ui/src/components/list.tsx:18-53](), `[packages/ui/src/hooks/use-filtered-list.tsx:14-27]()`. It supports search inputs, add-item rendering, customizable item wrappers, and sticky group headers [packages/ui/src/components/list.tsx:133-157]() `[packages/ui/src/components/list.css:187-224]()`.
- **Button & Icon Buttons**: Accessible button components built atop Kobalte primitives, providing consistent variant support, state management, and icon integration.
- **Dialog & Overlays (`./context/dialog.tsx`)**: Layered dialog and modal components managing stacking order via context providers, portal layers, focus returns, and backdrop dismissal rules [packages/ui/src/context/dialog.tsx:38-66]() `[packages/ui/src/context/dialog.tsx:168-197]()`.
- **Image Preview (`./components/image-preview.tsx`)**: High-performance image and video preview overlays featuring spring-physics flight transitions from page thumbnails, pan/zoom viewports, and animated scrims [packages/ui/src/components/image-preview.tsx:59-112]() `[packages/ui/src/components/image-preview.css:1-55]()`.
- **Menus (`./navigation/menu/*`)**: Dropdown and context menus built with floating-ui/Kobalte positioning, supporting keyboard navigation, submenus, shortcuts, badges, and checkable items [packages/ui/src/navigation/menu/menu.css:6-29]() `[packages/ui/src/navigation/menu/menu.css:202-263]()`.
- **Tabs (`./navigation/tabs/*`)**: Implements tab bars with dynamic tab closing, drag-and-drop reordering, and active tab tracking.
- **Icons (`./icons/*`)**: Organized SVG icon sets, including provider brand icons, file type icons, and generic app icons for navigation, status, and interface cues [packages/ui/src/icons/catalog.ts:4-82]().

```mermaid
graph TB
    subgraph "packages/ui Exports"
        PKG["package.json exports"]
    end

    subgraph "Core Components"
        LIST["List & FilteredList [packages/ui/src/components/list.tsx]"]
        BUTTON["Button & Icon Button"]
        DIALOG["Dialog & Overlays [packages/ui/src/context/dialog.tsx]"]
        IMAGE["Image Preview [packages/ui/src/components/image-preview.tsx]"]
        MENUS["Menus & Navigation [packages/ui/src/navigation/menu/menu.css]"]
        TABS["Tabs Navigation"]
        ICONS["Icons & Providers [packages/ui/src/icons/catalog.ts]"]
    end

    subgraph "Services & Hooks"
        HOOKS["useFilteredList [packages/ui/src/hooks/use-filtered-list.tsx]"]
        I18N["i18n Context & Catalogs"]
        THEMING["Theme Tokens & oc-2"]
    end

    PKG --> LIST
    PKG --> BUTTON
    PKG --> DIALOG
    PKG --> IMAGE
    PKG --> MENUS
    PKG --> TABS
    PKG --> ICONS
    PKG --> HOOKS
    PKG --> I18N
    PKG --> THEMING
```

Sources: [packages/ui/package.json:1-80](), [packages/ui/src/components/list.tsx:1-232](), [packages/ui/src/context/dialog.tsx:38-66](), [packages/ui/src/components/image-preview.tsx:59-112]()

---

## Hooks & State Management Architecture

Stateful interactions and logic shared across components are encapsulated in reusable reactive hooks and machine-driven contexts.

### Filtered List Hook (`useFilteredList`)
The `useFilteredList` hook provides:
- **Support for async or synchronous data**: The `items` prop accepts direct arrays or loader functions returning promises [packages/ui/src/hooks/use-filtered-list.tsx:14-16]().
- **Fuzzy Searching & Filtering**: Fast fuzzy matching across configured item keys with parent-owned query synchronization [packages/ui/src/hooks/use-filtered-list.tsx:17-26]() `[packages/ui/src/hooks/use-filtered-list.tsx:76-82]`.
- **Grouping and Sorting**: Dynamic categorization, group sorting, and item sorting via custom comparators [packages/ui/src/hooks/use-filtered-list.tsx:19-21]().
- **Keyboard Navigation**: Integration with list state machines for active item tracking, arrow keys, enter, and shortcut management [packages/ui/src/hooks/use-filtered-list.tsx:116-130]().

### Dialog Layer Context (`useDialogLayer`)
Managed in `packages/ui/src/context/dialog.tsx`, the dialog service uses a state machine stack (`createDialogStackState`) to coordinate nested modal layers, escape-key capture isolation, and focus return handling when layers dismiss [packages/ui/src/context/dialog.tsx:38-66]() `[packages/ui/src/context/dialog.tsx:126-160]()`.

Sources: [packages/ui/src/hooks/use-filtered-list.tsx:14-132](), [packages/ui/src/context/dialog.tsx:38-166]()

---

## Styling Architecture & Tailwind CSS

OpenCode’s UI library adopts a layered CSS approach combining native CSS variables, component CSS modules, and a customized Tailwind CSS setup.

### Layered CSS Structure

Defined in `packages/ui/src/styles/index.css`, styles are organized with CSS cascading layers for control over specificity and overrides [packages/ui/src/styles/index.css:1-37]():
1. `@layer theme`: Imports color palette definitions (`colors.css`) and design tokens (`theme.css`) [packages/ui/src/styles/index.css:1-5]().
2. `@layer base`: Fundamental resets, typography, scrollbar configurations, and third-party global styles (like KaTeX) [packages/ui/src/styles/index.css:6-8]().
3. `@layer components`: Component-scoped styles referring to data attributes such as `[data-component="list"]` and slots like `[data-slot="list-search"]` for encapsulation [packages/ui/src/styles/index.css:10-38]().
4. `@layer utilities`: Animation keyframes, timeline controls, and utility helper classes [packages/ui/src/styles/index.css:40-41]().

Component-specific stylesheets such as `list.css`, `menu.css`, and `image-preview.css` provide granular layout rules for complex components [packages/ui/src/components/list.css:1-257]() `[packages/ui/src/navigation/menu/menu.css:1-29]()`.

Sources: [packages/ui/src/styles/index.css:1-41](), [packages/ui/src/components/list.css:1-257]()

---

## Theme Tokens & OC-2 Theme

OpenCode maintains a centralized set of CSS design tokens exposed as native CSS variables alongside declarative themes defined in JSON.

### Theme Tokens (`theme.css`)

`theme.css` defines base typography, spacing, breakpoints, shadows, and surface colors as CSS custom properties on the `:root` selector [packages/ui/src/styles/theme.css:1-45]():
- Font families (`--font-family-sans`, `--font-family-mono`) [packages/ui/src/styles/theme.css:2-6]()
- Breakpoints and container sizing tokens [packages/ui/src/styles/theme.css:26-44]()
- Elevation shadow tokens with light-dark mode adaptation [packages/ui/src/styles/theme.css:52-90]()
- Semantic background and surface variables [packages/ui/src/styles/theme.css:95-162]()

### OC-2 Theme Schema (`oc-2.json`)

The canonical OpenCode theme (`oc-2`) is a JSON schema mapping semantic color roles and tokens into specific hex and RGBA values accommodating light and dark interfaces [packages/ui/src/theme/themes/oc-2.json:1-18]():
- Palette definitions: neutral, ink, primary brand, success, warning, error, info, interactive, and diff markers [packages/ui/src/theme/themes/oc-2.json:6-17]().
- UI overrides for text hierarchies, borders, icon opacities, and syntax highlighting [packages/ui/src/theme/themes/oc-2.json:18-48]().
- Extended v2 scale tokens covering multi-shade ranges (grey, red, orange, yellow, green, cyan, blue, purple, pink) [packages/ui/src/theme/themes/oc-2.json:50-180]().

Sources: [packages/ui/src/styles/theme.css:1-162](), [packages/ui/src/theme/themes/oc-2.json:1-180]()

---

## Visual Catalog Harness (`packages/stories`)

The monorepo includes a dedicated visual catalog harness under `packages/stories` (and embedded component story files across packages) used to test component states, interactive fixtures, and visual regressions.

### Harness Characteristics
- **Isolated Component Mounts**: Renders components in isolation with mock contexts (such as i18n, dialog layers, and theme providers).
- **Interactive Fixtures**: Validates states like filtered lists with asynchronous loaders, dialog stacking, menu sub-navigation, and spring-physics image previews.
- **Visual Regression & QA**: Used alongside Playwright and test suites to verify design system compliance across themes.

Sources: [packages/session-ui/src/components/diagram-preview.tsx:1-1](), [packages/ui/src/overlays/dialog/dialog.stories.tsx:1-1]()

---

## Summary Diagram: UI Component Library Architecture

```mermaid
graph LR
    UI["packages/ui"]

    subgraph Components
        ListComp["List [packages/ui/src/components/list.tsx]"]
        ButtonComp["Button & Icon Button"]
        DialogComp["Dialog & Overlays [packages/ui/src/context/dialog.tsx]"]
        ImageComp["Image Preview [packages/ui/src/components/image-preview.tsx]"]
        MenuComp["Menu [packages/ui/src/navigation/menu/menu.css]"]
        TabsComp["Tabs Navigation"]
    end

    subgraph Hooks & State
        FilteredListHook["useFilteredList [packages/ui/src/hooks/use-filtered-list.tsx]"]
    end

    subgraph Styling & Theming
        IndexCSS["styles/index.css"]
        ThemeCSS["styles/theme.css"]
        Oc2Json["theme/themes/oc-2.json"]
    end

    subgraph Harness
        Stories["packages/stories harness"]
    end

    UI --> ListComp
    UI --> ButtonComp
    UI --> DialogComp
    UI --> ImageComp
    UI --> MenuComp
    UI --> TabsComp
    ListComp --> FilteredListHook
    UI --> IndexCSS
    UI --> ThemeCSS
    UI --> Oc2Json
    UI --> Stories
```

Sources: [packages/ui/package.json:1-80](), [packages/ui/src/components/list.tsx:59-225](), [packages/ui/src/hooks/use-filtered-list.tsx:20-119](), [packages/ui/src/styles/theme.css:1-162](), [packages/ui/src/theme/themes/oc-2.json:1-180]()

---

## Linking Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_List["List & Search Filtering"]
        NL_Dialog["Dialog Stacking Context"]
        NL_Image["Image Flight Preview"]
        NL_Theme["Theme Tokens & OC-2 Theme"]
        NL_Stories["Visual Catalog Harness"]
    end
    
    subgraph "Code Entity Space"
        CE_List["List [packages/ui/src/components/list.tsx]"]
        CE_Hook["useFilteredList [packages/ui/src/hooks/use-filtered-list.tsx]"]
        CE_Dialog["Dialog Context [packages/ui/src/context/dialog.tsx]"]
        CE_Image["ImagePreview [packages/ui/src/components/image-preview.tsx]"]
        CE_ThemeCSS["Theme CSS [packages/ui/src/styles/theme.css]"]
        CE_Oc2["OC-2 Theme Schema [packages/ui/src/theme/themes/oc-2.json]"]
        CE_Stories["Stories Harness [packages/stories]"]
    end

    NL_List --> CE_List
    NL_List --> CE_Hook
    NL_Dialog --> CE_Dialog
    NL_Image --> CE_Image
    NL_Theme --> CE_ThemeCSS
    NL_Theme --> CE_Oc2
    NL_Stories --> CE_Stories
```

Sources: [packages/ui/src/components/list.tsx:1-232](), [packages/ui/src/hooks/use-filtered-list.tsx:1-132](), [packages/ui/src/context/dialog.tsx:38-66](), [packages/ui/src/components/image-preview.tsx:59-112](), [packages/ui/src/styles/theme.css:1-162](), [packages/ui/src/theme/themes/oc-2.json:1-180]()

---

# Page: GUI Plugins

# GUI Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/release/import-certificate.sh](.github/release/import-certificate.sh)
- [.github/release/plan-release.sh](.github/release/plan-release.sh)
- [.github/release/publish-desktop.sh](.github/release/publish-desktop.sh)
- [.github/release/publish-discord.sh](.github/release/publish-discord.sh)
- [.github/release/publish-process-daemon.sh](.github/release/publish-process-daemon.sh)
- [.github/release/sign-desktop-macos.sh](.github/release/sign-desktop-macos.sh)
- [.github/release/tag-release.sh](.github/release/tag-release.sh)
- [.github/release/with-secrets.sh](.github/release/with-secrets.sh)
- [.github/workflows/release-process-daemon.yml](.github/workflows/release-process-daemon.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [packages/app/component-tests/subagent-bar.spec.ts](packages/app/component-tests/subagent-bar.spec.ts)
- [packages/app/e2e/regression/session-header.spec.ts](packages/app/e2e/regression/session-header.spec.ts)
- [packages/app/e2e/regression/session-summary.spec.ts](packages/app/e2e/regression/session-summary.spec.ts)
- [packages/app/e2e/regression/subagent-child-navigation.spec.ts](packages/app/e2e/regression/subagent-child-navigation.spec.ts)
- [packages/app/e2e/utils/windows-menu.fixture.tsx](packages/app/e2e/utils/windows-menu.fixture.tsx)
- [packages/app/e2e/utils/windows-menu.html](packages/app/e2e/utils/windows-menu.html)
- [packages/app/src/providers/connect/controller.ts](packages/app/src/providers/connect/controller.ts)
- [packages/app/src/providers/connect/dialog.tsx](packages/app/src/providers/connect/dialog.tsx)
- [packages/app/src/providers/connect/form-machine.test.ts](packages/app/src/providers/connect/form-machine.test.ts)
- [packages/app/src/providers/connect/form-machine.ts](packages/app/src/providers/connect/form-machine.ts)
- [packages/app/src/providers/connect/machine.test.ts](packages/app/src/providers/connect/machine.test.ts)
- [packages/app/src/providers/connect/machine.ts](packages/app/src/providers/connect/machine.ts)
- [packages/app/src/providers/connect/mcp-sign-in.tsx](packages/app/src/providers/connect/mcp-sign-in.tsx)
- [packages/app/src/providers/connect/mcp.tsx](packages/app/src/providers/connect/mcp.tsx)
- [packages/app/src/session/composer/subagent-bar.tsx](packages/app/src/session/composer/subagent-bar.tsx)
- [packages/app/src/session/header/separator.tsx](packages/app/src/session/header/separator.tsx)
- [packages/app/src/session/session-identity-header.css](packages/app/src/session/session-identity-header.css)
- [packages/app/src/session/session-identity-header.tsx](packages/app/src/session/session-identity-header.tsx)
- [packages/app/src/settings/providers/account-actions.ts](packages/app/src/settings/providers/account-actions.ts)
- [packages/app/src/settings/providers/providers.tsx](packages/app/src/settings/providers/providers.tsx)
- [packages/gui-plugins/src/details/i18n/en.ts](packages/gui-plugins/src/details/i18n/en.ts)
- [packages/gui-plugins/src/details/popover-machine.test.ts](packages/gui-plugins/src/details/popover-machine.test.ts)
- [packages/gui-plugins/src/details/popover-machine.ts](packages/gui-plugins/src/details/popover-machine.ts)
- [packages/gui-plugins/src/details/popover.tsx](packages/gui-plugins/src/details/popover.tsx)
- [packages/gui-plugins/src/details/server-panel.tsx](packages/gui-plugins/src/details/server-panel.tsx)
- [packages/gui-plugins/src/details/service-load-machine.test.ts](packages/gui-plugins/src/details/service-load-machine.test.ts)
- [packages/gui-plugins/src/details/service-load-machine.ts](packages/gui-plugins/src/details/service-load-machine.ts)
- [packages/gui-plugins/src/file/context.ts](packages/gui-plugins/src/file/context.ts)
- [packages/gui-plugins/src/file/open-in-app-machine.test.ts](packages/gui-plugins/src/file/open-in-app-machine.test.ts)
- [packages/gui-plugins/src/file/open-in-app-machine.ts](packages/gui-plugins/src/file/open-in-app-machine.ts)
- [packages/gui-plugins/src/file/open-in-app.tsx](packages/gui-plugins/src/file/open-in-app.tsx)
- [packages/gui-plugins/src/file/renderer.tsx](packages/gui-plugins/src/file/renderer.tsx)
- [packages/gui-plugins/src/file/scroll-machine.test.ts](packages/gui-plugins/src/file/scroll-machine.test.ts)
- [packages/gui-plugins/src/file/scroll-machine.ts](packages/gui-plugins/src/file/scroll-machine.ts)
- [packages/gui-plugins/src/file/view.tsx](packages/gui-plugins/src/file/view.tsx)
- [packages/gui-plugins/src/microsoft-office/slide-fonts-machine.test.ts](packages/gui-plugins/src/microsoft-office/slide-fonts-machine.test.ts)
- [packages/gui-plugins/src/microsoft-office/slide-fonts-machine.ts](packages/gui-plugins/src/microsoft-office/slide-fonts-machine.ts)
- [packages/gui-plugins/src/microsoft-office/slide-fonts.ts](packages/gui-plugins/src/microsoft-office/slide-fonts.ts)
- [packages/gui-plugins/src/updater/machine.test.ts](packages/gui-plugins/src/updater/machine.test.ts)
- [packages/gui-plugins/src/updater/machine.ts](packages/gui-plugins/src/updater/machine.ts)
- [packages/gui-plugins/src/updater/main.ts](packages/gui-plugins/src/updater/main.ts)
- [packages/ui/src/icons/new-icons.ts](packages/ui/src/icons/new-icons.ts)

</details>



## Purpose and Scope

`packages/gui-plugins` provides specialized UI subsystems that extend the OpenCode chat timeline and application shell. These subsystems include browser automation interfaces, terminal emulation, SSH and WSL remote connection managers, pairing interfaces, review panels for version control system (VCS) integration and file diffs, file and artifact views with advanced rendering, Microsoft Office and LaTeX/Mermaid document rendering integrations, as well as updater and debug panels.

Sources:
[packages/app/src/session/session-identity-header.tsx:1-46]()

---

## Plugin System Integration

GUI plugins are built using the `@opencode/plugin/gui` SDK. They operate across two processes via `Plugin.define`:
- **`setup`**: Executes in the window renderer process (`packages/app/src/runtime/plugin/`), contributing panels, commands, settings pages, and UI slots.
- **`main`**: Executes once in the Electron main process (`packages/desktop/src/main/plugin`), providing typed `Ipc` contracts and Node/Electron integrations.

### Dual-Process Execution Flow

Title: "GUI Plugin Dual-Process Architecture"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserAction["User triggers command or views side panel"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        ElectronMain["ElectronMainProcess\npackages/desktop/src/main/plugin"] --> MainSetup["mainEntry\nPlugin.MainSetup"]
        WindowRenderer["WindowRendererProcess\npackages/app/src/runtime/plugin"] --> WindowSetup["windowEntry\nPlugin.Setup"]
        MainSetup -- "IpcContractSchema" --> WindowSetup
        WindowSetup -- "ctx.add" --> HostRegistry["PluginHost\npackages/app/src/session/session-identity-header.tsx"]
    end
    UserAction --> ElectronMain
    UserAction --> WindowRenderer
```
Sources:
[packages/app/src/session/session-identity-header.tsx:25-45]()

---

## Review Panels and VCS Integration

The review panel subsystem manages workspace version control, file diffs, and side region layout. It is implemented across runtime layout managers and session header components. The header components orchestrate side panel toggling, diff inspections, and view states [packages/app/src/session/session-identity-header.tsx:69-93]().

Sources:
[packages/app/src/session/session-identity-header.tsx:69-93]()

---

## Terminal, SSH, and WSL Integrations

GUI plugins incorporate terminal emulators and remote connection managers for SSH and WSL. These leverage persistent PTY streams and shell configurations queried from the server runtime. Remote targets and terminal bindings integrate into the command palette via typed command definitions.

Sources:
[packages/app/src/session/session-identity-header.tsx:140-143]()

---

## File and Artifact Views

The file and artifact viewer subsystem handles workspace file browsing, raw contents, and structured representations [packages/app/src/providers/connect/dialog.tsx:66-76](). 

### File Model and Artifact Rendering

Title: "File and Artifact View Data Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserBrowse["User selects file or artifact"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        UserBrowse --> FileModel["FileProvider\npackages/app/src/providers/connect/dialog.tsx"]
        FileModel --> ServerAPI["ServerSDKClient\npackages/app/src/providers/connect/controller.ts"]
        ServerAPI --> FileContentStore["FileContentState\npackages/app/src/providers/connect/controller.ts:63"]
        FileContentStore --> ArtifactView["ArtifactViewComponent\npackages/app/src/providers/connect/dialog.tsx:124"]
    end
```
Sources:
[packages/app/src/providers/connect/dialog.tsx:66-150](),
[packages/app/src/providers/connect/controller.ts:31-67]()

---

## Rendering Integrations: LaTeX, Mermaid, and Office Documents

Document rendering extensions handle specialized markup inside the markdown pipeline and artifact views. Mermaid diagrams are compiled into sanitized SVG strings, while LaTeX formulas and Microsoft Office documents render via dedicated view adapters.

Sources:
[packages/app/src/providers/connect/controller.ts:125-136]()

---

## Updater and Debug Panels

Diagnostic panels and update components monitor runtime application state. The updater plugin UI handles background update checks and user notifications, interacting with main-process IPC hooks. Debug panels expose event stream introspection and route-level error boundaries [packages/app/src/settings/providers/providers.tsx:75-92]().

Sources:
[packages/app/src/settings/providers/providers.tsx:75-92]()

---

## Settings and Preferences Integration

GUI plugins contribute custom configuration pages to the settings hierarchy via settings controllers and registries [packages/app/src/settings/providers/providers.tsx:50-74](). Extensions such as MCP servers and custom plugin toggles are managed through unified settings surfaces.

Sources:
[packages/app/src/settings/providers/providers.tsx:50-74]()

---

## Packaging and Build

Plugins package their GUI components using Vite build presets. This bundles code into a single distribution artifact while marking shared modules (such as `effect`, `solid-js`, and client plugins) as external dependencies.

Sources:
[packages/app/src/session/session-identity-header.css:28-34]()

---

# Page: Desktop Application

# Desktop Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/src/index.ts](packages/app/src/index.ts)
- [packages/core/src/persistent-pty/daemon.ts](packages/core/src/persistent-pty/daemon.ts)
- [packages/core/src/persistent-pty/index.ts](packages/core/src/persistent-pty/index.ts)
- [packages/core/test/fixture/persistent-pty-daemon.ts](packages/core/test/fixture/persistent-pty-daemon.ts)
- [packages/core/test/persistent-pty-daemon.test.ts](packages/core/test/persistent-pty-daemon.test.ts)
- [packages/core/test/persistent-pty-session.test.ts](packages/core/test/persistent-pty-session.test.ts)
- [packages/core/test/shell-daemon.test.ts](packages/core/test/shell-daemon.test.ts)
- [packages/core/test/shell-restart.test.ts](packages/core/test/shell-restart.test.ts)
- [packages/desktop/electron-builder.config.test.ts](packages/desktop/electron-builder.config.test.ts)
- [packages/desktop/electron-builder.config.ts](packages/desktop/electron-builder.config.ts)
- [packages/desktop/electron.vite.config.test.ts](packages/desktop/electron.vite.config.test.ts)
- [packages/desktop/electron.vite.config.ts](packages/desktop/electron.vite.config.ts)
- [packages/desktop/resources/linux/opencode-desktop.desktop](packages/desktop/resources/linux/opencode-desktop.desktop)
- [packages/desktop/src/main/env.d.ts](packages/desktop/src/main/env.d.ts)
- [packages/desktop/src/main/index.ts](packages/desktop/src/main/index.ts)
- [packages/desktop/src/main/ipc.ts](packages/desktop/src/main/ipc.ts)
- [packages/desktop/src/preload/index.ts](packages/desktop/src/preload/index.ts)
- [packages/desktop/src/preload/types.ts](packages/desktop/src/preload/types.ts)
- [packages/desktop/src/renderer/index.tsx](packages/desktop/src/renderer/index.tsx)
- [packages/server/src/handlers/persistent-pty.ts](packages/server/src/handlers/persistent-pty.ts)
- [packages/server/test/persistent-pty.test.ts](packages/server/test/persistent-pty.test.ts)

</details>



The `packages/desktop` package provides the native Electron-based desktop application wrapper for OpenCode. It embeds the shared SolidJS frontend (`packages/app`), manages IPC communication, coordinates a persistent background sidecar service (`opencode-cli`), and handles native platform features like menus, windows, deep links, auto-updates, and multi-platform packaging via `electron-vite` and `electron-builder`.

---

## Overview & Process Architecture

The desktop application execution flows across three distinct runtime environments, orchestrated from application entry through window creation and background service initialization [packages/desktop/src/main/index.ts:1-35]():

- **Main Process** (`packages/desktop/src/main/index.ts`): Performs early application configuration via `configureApplication()`, acquires the single-instance lock via `acquireApplicationLock()`, registers custom application schemes via `registerRendererScheme()`, creates early windows for instant display via `createEarlyWindow()`, probes for the sidecar CLI via `startSidecarProbe()`, and imports the desktop main module [packages/desktop/src/main/index.ts:1-37]().
- **Preload Script** (`packages/desktop/src/preload/index.ts`): Securely bridges Electron IPC and exposes native state snapshots to the renderer world via `contextBridge.exposeInMainWorld()` [packages/desktop/src/preload/types.ts:1-10](), [packages/desktop/src/preload/index.ts:26-32]().
- **Renderer Process** (`packages/desktop/src/renderer/index.tsx`): Initializes the SolidJS application shell, IPC API clients, menus, deep links, and telemetry [packages/desktop/src/renderer/index.tsx:1-23]().

### Process Architecture & Key Code Entities

```mermaid
graph TB
    subgraph "Main Process"
        configureApplication["configureApplication()"]
        acquireApplicationLock["acquireApplicationLock()"]
        registerRendererScheme["registerRendererScheme()"]
        createEarlyWindow["createEarlyWindow()"]
        startSidecarProbe["startSidecarProbe()"]
    end

    subgraph "Preload Process"
        exposeInMainWorld["contextBridge.exposeInMainWorld()"]
    end

    subgraph "Renderer Process"
        requireRendererRoot["requireRendererRoot()"]
        render["render(DesktopApp)"]
        apiClient["api (api.ts)"]
    end

    configureApplication --> acquireApplicationLock
    acquireApplicationLock --> registerRendererScheme
    registerRendererScheme --> createEarlyWindow
    createEarlyWindow --> startSidecarProbe
    startSidecarProbe --> exposeInMainWorld
    exposeInMainWorld --> requireRendererRoot
    requireRendererRoot --> render
    render --> apiClient
```

Sources:  
[packages/desktop/src/main/index.ts:1-37](), [packages/desktop/src/preload/types.ts:1-10](), [packages/desktop/src/preload/index.ts:26-32](), [packages/desktop/src/renderer/index.tsx:1-23]()

---

## IPC Layer & RPC Server

Communication between the renderer process and the main process uses `effect/rpc` over Electron IPC message ports (`MessageChannelMain`). The main process sets up an RPC server (`DesktopRpcs`) providing strongly typed endpoints across storage, window controls, files, menus, and plugins [packages/desktop/src/main/ipc.ts:3-43]().

### IPC Handler Composition and Wiring

The main process registers IPC handlers by merging multiple Effect service layers (`DesktopFiles`, `Plugins`, storage handlers, file handlers, window handlers, menu handlers) [packages/desktop/src/main/ipc.ts:27-43](). The `registerIpcHandlers` function binds message ports to web contents as windows load, handles window shortcut overrides (such as retaining `Ctrl+R` for session renaming rather than reloading), and listens for disconnect events [packages/desktop/src/main/ipc.ts:45-111]().

### IPC Data Flow and Wiring

```mermaid
sequenceDiagram
    participant Renderer as "RendererProcess (api.ts)"
    participant Preload as "PreloadBridge (index.ts)"
    participant MainIPC as "MainIPCServer (ipc.ts)"
    participant RpcHandler as "RpcServer (DesktopRpcs)"

    Renderer->>Preload: "invoke('StorageItems')"
    Preload->>MainIPC: "ipcRenderer.invoke()"
    MainIPC->>RpcHandler: "Dispatch Effect Rpc Request"
    RpcHandler-->>MainIPC: "Return Effect Success"
    MainIPC-->>Preload: "Resolve IPC Promise"
    Preload-->>Renderer: "Return Cloned Data Structure"
```

Sources:  
[packages/desktop/src/main/ipc.ts:1-111](), [packages/desktop/src/preload/index.ts:1-32]()

---

## Persistent PTY & Background Service Daemon

The desktop app coordinates background terminal processes using core persistent PTY capabilities (`PersistentPty.Interface`) and daemon transports [packages/core/src/persistent-pty/index.ts:129-183](), exposed over HTTP API server routes (`PersistentPtyHandler`) [packages/server/src/handlers/persistent-pty.ts:26-157]().

- **Daemon Management**: Manages persistent terminal sessions, output streaming, snapshot capture, resizing, and process control across CLI sidecar instances [packages/core/src/persistent-pty/index.ts:129-183]().
- **Server Handlers**: Integrates PTY read, list, create, shutdown, handoff, snapshot, and WebSocket terminal connections (`persistentPty.connect`) within the core server routing layer [packages/server/src/handlers/persistent-pty.ts:52-157]().

Sources:  
[packages/core/src/persistent-pty/index.ts:129-183](), [packages/server/src/handlers/persistent-pty.ts:26-157]()

---

## Build Configuration with electron-vite

Bundling across the three Electron processes is managed by `electron.vite.config.ts`:

- **Main Process**: Configured with ES module format, externalizing Effect packages (`effect`, `@effect/platform-node`, etc.) while bundling native dependencies like `node-pty` [packages/desktop/electron.vite.config.ts:41-65]().
- **Preload Script**: Bundled as a CommonJS `.cjs` file to satisfy Electron's preload loader requirements when sandboxing is active [packages/desktop/electron.vite.config.ts:89-103]().
- **Renderer Process**: Built using the SolidJS app plugin (`@opencode/app/vite`), injecting environment variables for channel identity (`OPENCODE_CHANNEL`), version, and test flags [packages/desktop/electron.vite.config.ts:104-134]().

### Build Pipeline Targets

```mermaid
graph TD
    subgraph "electron-vite Targets"
        MainConfig["main: src/main/index.ts (ESM)"]
        PreloadConfig["preload: src/preload/index.ts (CJS .cjs)"]
        RendererConfig["renderer: src/renderer/index.html (SolidJS App)"]
    end

    MainConfig --> OutputMain["out/main/index.js"]
    PreloadConfig --> OutputPreload["out/preload/index.cjs"]
    RendererConfig --> OutputRenderer["out/renderer/index.html"]
```

Sources:  
[packages/desktop/electron.vite.config.ts:1-134]()

---

## Packaging & electron-builder Configuration

Packaging and release channels are governed by `electron-builder.config.ts` [packages/desktop/electron-builder.config.ts:1-145]() and tested via `electron-builder.config.test.ts` [packages/desktop/electron-builder.config.test.ts:1-147]().

- **Channel Identity**: Resolves release channels (`dev`, `beta`, `prod`) to distinct application IDs (`ai.opencode.desktop.dev`, `ai.opencode.desktop.beta`, `ai.opencode.desktop`) and update feeds [packages/desktop/electron-builder.config.ts:33-47](), [packages/desktop/electron-builder.config.test.ts:15-19]().
- **Resource Optimization**: Excludes source maps, TypeScript declaration files, and unused package sub-paths from the ASAR archive to minimize startup overhead [packages/desktop/electron-builder.config.ts:81-103]().
- **Post-Pack Verification**: In the `afterPack` hook, the builder verifies that bundled CLI binaries and architecture-specific `node-pty` modules are present, non-empty, and match the target CPU architecture [packages/desktop/electron-builder.config.ts:111-145]().

Sources:  
[packages/desktop/electron-builder.config.ts:1-145](), [packages/desktop/electron-builder.config.test.ts:1-147]()

---

## Renderer Application Shell & API

The renderer entry point (`packages/desktop/src/renderer/index.tsx`) boots up window diagnostics, stylesheets, deep link handlers, native menus via `startDesktopMenu()`, and mounts the `DesktopApp` component [packages/desktop/src/renderer/index.tsx:1-23](). 

The preload script exposes native APIs (`electron`) including window bootstrap parameters, storage snapshots, plugin states, and file path resolution (`getPathForFile`) [packages/desktop/src/preload/index.ts:1-32](), [packages/desktop/src/preload/types.ts:1-10]().

Sources:  
[packages/desktop/src/renderer/index.tsx:1-23](), [packages/desktop/src/preload/index.ts:1-32](), [packages/desktop/src/preload/types.ts:1-10]()

---

## Iconography and Auto-Updater

- **Update Feeds**: Each release channel targets a dedicated update endpoint (`https://opencode.ai/update/api/${feed}/desktop/opencode/`) [packages/desktop/electron-builder.config.test.ts:53-58]().
- **Icons & Assets**: Platform icons (ICNS for macOS, ICO for Windows, PNG/desktop entries for Linux) are bundled via build resources and verified during test suites [packages/desktop/electron-builder.config.test.ts:83-114]().

Sources:  
[packages/desktop/electron-builder.config.test.ts:53-114]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/e2e/regression/multi-server.spec.ts](packages/app/e2e/regression/multi-server.spec.ts)
- [packages/app/e2e/regression/settings.spec.ts](packages/app/e2e/regression/settings.spec.ts)
- [packages/app/e2e/regression/tabs.spec.ts](packages/app/e2e/regression/tabs.spec.ts)
- [packages/app/e2e/utils/mock-api.ts](packages/app/e2e/utils/mock-api.ts)
- [packages/app/e2e/utils/mock-server.ts](packages/app/e2e/utils/mock-server.ts)
- [packages/app/src/runtime/i18n/en.ts](packages/app/src/runtime/i18n/en.ts)
- [packages/app/src/settings/experimental/experimental.tsx](packages/app/src/settings/experimental/experimental.tsx)
- [packages/app/src/settings/general/general.tsx](packages/app/src/settings/general/general.tsx)
- [packages/app/src/settings/model.test.ts](packages/app/src/settings/model.test.ts)
- [packages/app/src/settings/model.tsx](packages/app/src/settings/model.tsx)
- [packages/app/src/settings/search-catalog.ts](packages/app/src/settings/search-catalog.ts)
- [packages/app/src/settings/search-index.ts](packages/app/src/settings/search-index.ts)
- [packages/app/src/settings/search-results.test.ts](packages/app/src/settings/search-results.test.ts)
- [packages/app/src/settings/search-results.ts](packages/app/src/settings/search-results.ts)
- [packages/app/src/shell/shell.tsx](packages/app/src/shell/shell.tsx)
- [packages/app/src/shell/titlebar/inbox-model.ts](packages/app/src/shell/titlebar/inbox-model.ts)
- [packages/app/src/shell/titlebar/inbox.tsx](packages/app/src/shell/titlebar/inbox.tsx)
- [packages/app/src/shell/titlebar/project-session-row.tsx](packages/app/src/shell/titlebar/project-session-row.tsx)
- [packages/app/src/shell/titlebar/sidebar-customized.tsx](packages/app/src/shell/titlebar/sidebar-customized.tsx)
- [packages/app/src/shell/titlebar/sidebar-organized.tsx](packages/app/src/shell/titlebar/sidebar-organized.tsx)
- [packages/app/src/shell/titlebar/tab-nav.css](packages/app/src/shell/titlebar/tab-nav.css)
- [packages/app/src/shell/titlebar/tab-nav.tsx](packages/app/src/shell/titlebar/tab-nav.tsx)
- [packages/app/src/shell/titlebar/tab-strip.tsx](packages/app/src/shell/titlebar/tab-strip.tsx)
- [packages/app/src/shell/titlebar/titlebar.tsx](packages/app/src/shell/titlebar/titlebar.tsx)
- [packages/ui/src/i18n/ar.ts](packages/ui/src/i18n/ar.ts)
- [packages/ui/src/i18n/br.ts](packages/ui/src/i18n/br.ts)
- [packages/ui/src/i18n/da.ts](packages/ui/src/i18n/da.ts)
- [packages/ui/src/i18n/de.ts](packages/ui/src/i18n/de.ts)
- [packages/ui/src/i18n/es.ts](packages/ui/src/i18n/es.ts)
- [packages/ui/src/i18n/fr.ts](packages/ui/src/i18n/fr.ts)
- [packages/ui/src/i18n/ja.ts](packages/ui/src/i18n/ja.ts)
- [packages/ui/src/i18n/ko.ts](packages/ui/src/i18n/ko.ts)
- [packages/ui/src/i18n/no.ts](packages/ui/src/i18n/no.ts)
- [packages/ui/src/i18n/pl.ts](packages/ui/src/i18n/pl.ts)
- [packages/ui/src/i18n/ru.ts](packages/ui/src/i18n/ru.ts)
- [packages/ui/src/i18n/zh.ts](packages/ui/src/i18n/zh.ts)
- [packages/ui/src/i18n/zht.ts](packages/ui/src/i18n/zht.ts)

</details>



This page details the internationalization (i18n) and localization (l10n) mechanisms implemented across the OpenCode codebase. It covers how translation catalogs are managed for the `app`, `ui`, and site/console packages, the language selection and translation lookup data flow, Right-to-Left (RTL) aware development practices, and localized documentation support.

---

## Translation Catalogs

OpenCode employs translation catalogs consisting of key-value mappings, where each key corresponds to a unique identifier for a user-facing string, and the value is its localized translation per language. These catalogs exist independently in major packages that form different application layers.

### `app` Package Catalogs

The `app` package, implementing the core application UI, provides extensive multi-language translation catalogs. English is the base locale, extended by desktop-native English entries (`DESKTOP_NATIVE_ENGLISH`) [packages/app/src/runtime/i18n/en.ts:1-21]().

- **Location:** `packages/app/src/runtime/i18n/en.ts` [packages/app/src/runtime/i18n/en.ts:3]()
- **Structure:** Hierarchical dot notation reflecting UI usage context:
  - `session.location.unavailable` [packages/app/src/runtime/i18n/en.ts:22]()
  - `command.category.suggested` [packages/app/src/runtime/i18n/en.ts:35]()
  - `dialog.provider.search.placeholder` [packages/app/src/runtime/i18n/en.ts:137]()
- **Interpolation:** Strings utilize `{{variable}}` expressions for runtime substitution [packages/app/src/runtime/i18n/en.ts:133]().
- **Supported Locales:** Arabic (RTL), Simplified Chinese, Traditional Chinese, French, German, Japanese, Korean, Norwegian, Polish, Russian, Spanish, Danish, and Turkish.

Sources: [packages/app/src/runtime/i18n/en.ts:1-1450]()

---

### `ui` Package Catalogs

The shared UI component library maintains separate i18n catalogs to enable consistent translations for buttons, dialogs, diff viewers, and session change labels across frontends.

- **Location:** `packages/ui/src/i18n/en.ts`
- **Supported Locales:** Arabic (RTL), Brazilian Portuguese, Simplified Chinese, French, German, Korean, Norwegian, Spanish, and others.

Sources: [packages/ui/src/i18n/en.ts:1-128]()

---

## Language Selection & Data Flow

Language selection and translation lookup are implemented using SolidJS context APIs to provide a reactive locale context to UI components across `app`, `ui`, and console packages.

```mermaid
graph TD
    "User"["UserInteraction"] --> "LangCmds"["LanguageSelectionCommands"]
    "LangCmds" --> "LangCtx"["LanguageContextProvider useLanguage"]
    "LangCtx" --> "UIComponents"["UIComponents app, ui, console"]
    "UIComponents" -->|"Lookup keys via language.t()"| "Translations"["TranslationCatalogs"]

    subgraph "Translation Catalogs"
        "AppCatalog"["packages/app/src/runtime/i18n/en.ts"]
        "UICatalog"["packages/ui/src/i18n/en.ts"]
    end

    "UIComponents" --> "LocalizedUI"["RenderedLocalizedUI"]

    style "User" fill:#fff,stroke:#000,stroke-width:1px
    style "LangCmds" fill:#fff,stroke:#000,stroke-width:1px
    style "LangCtx" fill:#fff,stroke:#000,stroke-width:1px
    style "UIComponents" fill:#fff,stroke:#000,stroke-width:1px
    style "Translations" fill:#fff,stroke:#000,stroke-width:1px
    style "AppCatalog" fill:#fff,stroke:#000,stroke-width:1px
    style "UICatalog" fill:#fff,stroke:#000,stroke-width:1px
    style "LocalizedUI" fill:#fff,stroke:#000,stroke-width:1px
```

**Diagram: Internationalization Data Flow from User Interaction to Localized UI Rendering**

Sources: [packages/app/src/shell/titlebar/titlebar.tsx:73-77]()

---

## RTL-Aware Development

OpenCode fully supports Right-to-Left (RTL) languages such as Arabic in both `app` and console UIs, ensuring correct UI layout, text flow, and icon mirroring.

### RTL Implementation Practices

- **Catalogs:** Arabic locale dictionaries extend the base English dictionary with RTL-specific texts [packages/app/src/runtime/i18n/en.ts:1-21]().
- **CSS Directionality:** The codebase uses CSS logical properties and direction-aware selectors (`:dir(rtl)`) to handle layout mirroring and dynamic inline padding.
- **Settings State Handling:** Language switching triggers runtime chunk fetching (e.g., dynamic loading of Arabic bundles `i18n/ar.ts`) while updating the `dir="rtl"` and `lang="ar"` attributes on `document.documentElement` [packages/app/e2e/regression/settings.spec.ts:100-125]().

Sources: [packages/app/e2e/regression/settings.spec.ts:100-125]()

---

## Natural Language Space to Code Entity Mappings

The following diagrams bridge natural language strings to their corresponding translation keys and catalog files in the codebase.

```mermaid
graph TD
    "NL_ChooseDir"["NaturalLanguage: 'Choose another directory to continue this session.'"] --> "Key_SessionLocationDesc"["Key: 'session.location.description'"]
    "NL_SearchPlaceholder"["NaturalLanguage: 'Search files, commands, and sessions'"] --> "Key_PaletteSearch"["Key: 'palette.search.placeholder'"]

    "Key_SessionLocationDesc" --> "Dict_App"["DictionarySource: packages/app/src/runtime/i18n/en.ts"]
    "Key_PaletteSearch" --> "Dict_App"

    style "NL_ChooseDir" fill:#fff,stroke:#000,stroke-width:1px
    style "Key_SessionLocationDesc" fill:#fff,stroke:#000,stroke-width:1px
    style "NL_SearchPlaceholder" fill:#fff,stroke:#000,stroke-width:1px
    style "Key_PaletteSearch" fill:#fff,stroke:#000,stroke-width:1px
    style "Dict_App" fill:#fff,stroke:#000,stroke-width:1px
```

**Diagram: Mapping User-Facing Natural Language Strings to Translation Keys and Catalog Entities in the `app` Package**

Sources: [packages/app/src/runtime/i18n/en.ts:22-135]()

---

```mermaid
graph TD
    "NL_ProductDesc"["NaturalLanguage: 'Sign in to OpenCode Go, OpenCode Console, or another model provider'"] --> "EN_File"["File: packages/app/src/runtime/i18n/en.ts"]
    "NL_ProductDesc" --> "AR_File"["File: packages/app/src/runtime/i18n/ar.ts"]
    "NL_ProductDesc" --> "ZH_File"["File: packages/app/src/runtime/i18n/zh.ts"]

    style "NL_ProductDesc" fill:#fff,stroke:#000,stroke-width:1px
    style "EN_File" fill:#fff,stroke:#000,stroke-width:1px
    style "AR_File" fill:#fff,stroke:#000,stroke-width:1px
    style "ZH_File" fill:#fff,stroke:#000,stroke-width:1px
```

**Diagram: Mapping Product Description Strings to Multiple Locale Translation Files**

Sources: [packages/app/src/runtime/i18n/en.ts:57-59]()

---

# Sources

- [packages/app/src/runtime/i18n/en.ts:1-1450]()
- [packages/ui/src/i18n/en.ts:1-128]()
- [packages/app/src/shell/titlebar/titlebar.tsx:73-77]()
- [packages/app/e2e/regression/settings.spec.ts:100-125]()

---

# Page: Websites & Cloud Services

# Websites & Cloud Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release/cloudflare-token.sh](.github/release/cloudflare-token.sh)
- [.github/release/deploy-data.sh](.github/release/deploy-data.sh)
- [.github/release/deploy-files.sh](.github/release/deploy-files.sh)
- [.github/release/deploy-legacy.sh](.github/release/deploy-legacy.sh)
- [.github/release/deploy-site.sh](.github/release/deploy-site.sh)
- [.github/release/lib.sh](.github/release/lib.sh)
- [.github/release/publish-homebrew.sh](.github/release/publish-homebrew.sh)
- [.github/release/targets/data/dev/default.json](.github/release/targets/data/dev/default.json)
- [.github/release/targets/data/dev/root.json](.github/release/targets/data/dev/root.json)
- [.github/release/targets/files/dev/wrangler.json](.github/release/targets/files/dev/wrangler.json)
- [.github/release/targets/legacy/dev/root.json](.github/release/targets/legacy/dev/root.json)
- [.github/release/targets/legacy/dev/worker.json](.github/release/targets/legacy/dev/worker.json)
- [.github/release/targets/site/dev/root.json](.github/release/targets/site/dev/root.json)
- [.github/workflows/deploy-files.yml](.github/workflows/deploy-files.yml)
- [.github/workflows/deploy-site.yml](.github/workflows/deploy-site.yml)
- [.github/workflows/deploy-update.yml](.github/workflows/deploy-update.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [services/legacy/README.md](services/legacy/README.md)
- [services/legacy/cloudflare.config.ts](services/legacy/cloudflare.config.ts)
- [services/legacy/src/api.ts](services/legacy/src/api.ts)
- [services/site/script/check-client-bundle.ts](services/site/script/check-client-bundle.ts)
- [services/site/script/check-server-bundle.ts](services/site/script/check-server-bundle.ts)
- [services/site/script/fold-settings.ts](services/site/script/fold-settings.ts)
- [services/site/script/i18n-slices.ts](services/site/script/i18n-slices.ts)
- [services/site/src/app.tsx](services/site/src/app.tsx)
- [services/site/src/client/islands/changelog.ts](services/site/src/client/islands/changelog.ts)
- [services/site/src/client/islands/press.ts](services/site/src/client/islands/press.ts)
- [services/site/src/component/font/analysis.tsx](services/site/src/component/font/analysis.tsx)
- [services/site/src/component/font/construction.tsx](services/site/src/component/font/construction.tsx)
- [services/site/src/component/font/display.tsx](services/site/src/component/font/display.tsx)
- [services/site/src/component/font/exploded.tsx](services/site/src/component/font/exploded.tsx)
- [services/site/src/component/font/plate.tsx](services/site/src/component/font/plate.tsx)
- [services/site/src/component/site/analytics-choice.ts](services/site/src/component/site/analytics-choice.ts)
- [services/site/src/component/site/changelog-entry.css](services/site/src/component/site/changelog-entry.css)
- [services/site/src/component/site/changelog-entry.tsx](services/site/src/component/site/changelog-entry.tsx)
- [services/site/src/component/site/legal.tsx](services/site/src/component/site/legal.tsx)
- [services/site/src/component/site/logo-wall.tsx](services/site/src/component/site/logo-wall.tsx)
- [services/site/src/component/site/mono-fonts.ts](services/site/src/component/site/mono-fonts.ts)
- [services/site/src/component/site/preload-settings.ts](services/site/src/component/site/preload-settings.ts)
- [services/site/src/component/site/product-list.css](services/site/src/component/site/product-list.css)
- [services/site/src/component/site/products.tsx](services/site/src/component/site/products.tsx)
- [services/site/src/component/site/site-banner.tsx](services/site/src/component/site/site-banner.tsx)
- [services/site/src/component/site/site.tsx](services/site/src/component/site/site.tsx)
- [services/site/src/i18n/index.ts](services/site/src/i18n/index.ts)
- [services/site/src/routes/brand/index.tsx](services/site/src/routes/brand/index.tsx)
- [services/site/src/routes/changelog/index.tsx](services/site/src/routes/changelog/index.tsx)
- [services/site/src/routes/font/index.css](services/site/src/routes/font/index.css)
- [services/site/src/routes/index.tsx](services/site/src/routes/index.tsx)
- [services/site/src/routes/product/index.css](services/site/src/routes/product/index.css)
- [services/site/src/routes/video-editor/index.tsx](services/site/src/routes/video-editor/index.tsx)
- [services/site/src/style/ibm-plex-mono.dev.css](services/site/src/style/ibm-plex-mono.dev.css)
- [services/site/vite.config.ts](services/site/vite.config.ts)

</details>



The OpenCode public web properties and cloud services comprise a suite of Cloudflare-deployed applications, static/SolidStart sites, synchronization workflows, and supporting backend workers. These services handle marketing, user documentation, public usage and data dashboards, software release artifacts, file distribution, and legacy API shims. 

This parent page provides a high-level overview of these public web properties and edge services. Detailed technical implementations, build scripts, deployment configs, and worker mechanics are covered in the linked child pages.

**Child pages for details:**
- For marketing routes, SolidStart rendering, product/download/changelog pages, and the docs pipeline, see [Marketing & Docs Site (services/site)](#7.1).
- For usage aggregates read from R2 SQL and written to PlanetScale, Cloudflare Workflows, cron schedules, and Drizzle schemas, see [Data Site & Sync Workers](#7.2).
- For update artifacts, file storage, legacy API shimming, and GitHub release deployment workflows, see [Supporting Workers & Deployment](#7.3).

---

## Cloud Services & Architecture Overview

The codebase deploys several discrete services to Cloudflare Workers and Pages, managed via Bun build scripts and structured GitHub Actions deployment pipelines (`[.github/workflows/deploy.yml](), [.github/workflows/deploy-files.yml]()`). The ecosystem interacts as depicted below:

```mermaid
graph TB
    subgraph "Public Web Properties"
        Site["Marketing & Docs Site<br/>services/site"]
        DataSite["Data & Stats Site<br/>services/data"]
    end
    
    subgraph "Edge & Storage Workers"
        FilesWorker["Files Worker<br/>services/files"]
        UpdateWorker["Update Worker<br/>services/update"]
        LegacyWorker["Legacy API Shim<br/>services/legacy"]
    end
    
    subgraph "Cloudflare Infrastructure & Storage"
        R2["Cloudflare R2 Buckets<br/>opencode-production-files"]
        PlanetScale["PlanetScale / D1 Databases"]
        SyncWorkflow["DataSyncWorkflow<br/>Cloudflare Workflow"]
    end

    Site --> FilesWorker
    DataSite --> PlanetScale
    SyncWorkflow --> R2
    SyncWorkflow --> PlanetScale
    UpdateWorker --> PlanetScale
```

- **Marketing & Docs Site (`services/site`):** A SolidStart application deployed at `opencode.ai`, serving product descriptions, changelogs, legal pages, and the markdown documentation pipeline (`[services/site/src/app.tsx:1-96]()`, `[services/site/vite.config.ts:43-69]()`).
- **Data Site & Sync Workers (`services/data` + `packages/data`):** Public data dashboards backed by synchronization workers (`DataSyncWorkflow`) that aggregate telemetry and stats from R2 into PlanetScale or D1 databases (`[.github/workflows/deploy.yml:124-152]()`).
- **Supporting Workers (`services/files`, `services/update`, `services/legacy`):** Dedicated workers managing binary artifact distribution (`services/files`), version updates and release telemetry (`services/update`), and backward compatibility shims (`services/legacy`) (`[.github/workflows/deploy-files.yml:1-15]()`, `[.github/workflows/deploy-update.yml:1-14]()`).

Sources: `[services/site/src/app.tsx:1-96]()`, `[services/site/vite.config.ts:43-69]()`, `[.github/workflows/deploy.yml:124-152]()`, `[.github/workflows/deploy-files.yml:1-15]()`, `[.github/workflows/deploy-update.yml:1-14]()`.

---

## Natural Language to Code Entity Mapping

This diagram connects high-level cloud concepts and service names with their concrete code structures and build scripts in the monorepo:

```mermaid
graph LR
    subgraph "Natural Language Space"
        MarketingAndDocs["Marketing & Documentation"]
        TelemetrySync["Telemetry Data Sync"]
        UpdateDistribution["Release Artifacts & Updates"]
        LegacyShim["Legacy API Routing"]
    end

    subgraph "Code Entity Space"
        SiteConfig["SolidStart Config<br/>services/site/vite.config.ts"]
        DataWorkflow["Data Sync Workflow<br/>services/data"]
        UpdateService["Update Worker<br/>services/update"]
        LegacyService["Legacy Worker Config<br/>services/legacy/cloudflare.config.ts"]
    end

    MarketingAndDocs --- SiteConfig
    TelemetrySync --- DataWorkflow
    UpdateDistribution --- UpdateService
    LegacyShim --- LegacyService
```

- **Marketing & Documentation:** Built via SolidStart and Nitro with Cloudflare Module preset (`[services/site/vite.config.ts:50-62]()`).
- **Telemetry Data Sync:** Managed through scheduled Cloudflare Workers and Workflows consuming R2 metrics (`[.github/workflows/deploy.yml:124-152]()`).
- **Release Artifacts & Updates:** Deployed via restricted GitHub workflows with pinned Wrangler CLI and AWS Secrets Manager integration (`[.github/workflows/deploy-update.yml:28-112]()`).
- **Legacy API Routing:** Configured via `services/legacy/cloudflare.config.ts` and deployed with strict authorization checks (`[.github/workflows/deploy.yml:31-123]()`).

Sources: `[services/site/vite.config.ts:50-62]()`, `[.github/workflows/deploy.yml:31-152]()`, `[.github/workflows/deploy-update.yml:28-112]()`.

---

## Core Sub-Systems

### 7.1 Marketing & Docs Site (`services/site`)

The main web property at `opencode.ai` is a SolidStart application located in `services/site`. It features:
- Marketing and landing routes (`[services/site/src/routes/index.tsx:83-90]()`), product download pages (`[services/site/src/component/site/products.tsx:111-145]()`), changelogs (`[services/site/src/component/site/changelog-entry.tsx:127-156]()`), and legal documents (`[services/site/src/component/site/legal.tsx:56-117]()`).
- A markdown content pipeline for localized documentation.
- Strict bundle checks (`[services/site/script/check-client-bundle.ts:1-62]()`) ensuring development tools and server-only modules are cleanly stripped from production client bundles.

For details, see [Marketing & Docs Site (services/site)](#7.1).

Sources: `[services/site/src/routes/index.tsx:83-90]()`, `[services/site/src/component/site/products.tsx:111-145]()`, `[services/site/src/component/site/changelog-entry.tsx:127-156]()`, `[services/site/src/component/site/legal.tsx:56-117]()`, `[services/site/script/check-client-bundle.ts:1-62]().`

---

### 7.2 Data Site & Sync Workers

Located across `packages/data` and `services/data`, this sub-system aggregates, syncs, and displays usage metrics:
- Reads usage aggregates from Cloudflare R2 SQL data sources and writes normalized records to PlanetScale or D1.
- Executes synchronization via the `DataSyncWorkflow` Cloudflare Workflow and scheduled cron triggers (`[.github/workflows/deploy.yml:124-152]()`).
- Manages database schemas and migrations via Drizzle ORM.

For details, see [Data Site & Sync Workers](#7.2).

Sources: `[.github/workflows/deploy.yml:124-152]()`.

---

### 7.3 Supporting Workers & Deployment

Supporting micro-services provide edge infrastructure for the OpenCode ecosystem:
- **`services/update`:** Manages version update checks, release distribution metadata, and D1 migrations (`[.github/workflows/deploy-update.yml:1-112]()`).
- **`services/files`:** Serves static binaries and heavy media assets from R2 storage buckets (`[.github/workflows/deploy-files.yml:1-117]()`).
- **`services/legacy`:** Acts as a backward compatibility API shim (`[.github/workflows/deploy.yml:31-123]()`).
- **Deployment Pipelines:** Secured by strict two-stage build-and-deploy separation using pinned Wrangler/CF CLI binaries, OIDC token exchanges via AWS IAM roles, and secret retrieval (`[.github/release/lib.sh:1-152]()`).

For details, see [Supporting Workers & Deployment](#7.3).

Sources: `[.github/workflows/deploy.yml:31-123]()`, `[.github/workflows/deploy-files.yml:1-117]()`, `[.github/workflows/deploy-update.yml:1-112]()`, `[.github/release/lib.sh:1-152]()`.

---

# Page: Marketing & Docs Site (services/site)

# Marketing & Docs Site (services/site)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release/render-winget.sh](.github/release/render-winget.sh)
- [.github/workflows/check-docs.yml](.github/workflows/check-docs.yml)
- [services/site/script/check-client-bundle.ts](services/site/script/check-client-bundle.ts)
- [services/site/script/check-server-bundle.ts](services/site/script/check-server-bundle.ts)
- [services/site/script/fold-settings.ts](services/site/script/fold-settings.ts)
- [services/site/script/i18n-slices.ts](services/site/script/i18n-slices.ts)
- [services/site/src/app.tsx](services/site/src/app.tsx)
- [services/site/src/client/islands/changelog.ts](services/site/src/client/islands/changelog.ts)
- [services/site/src/client/islands/press.ts](services/site/src/client/islands/press.ts)
- [services/site/src/component/font/analysis.tsx](services/site/src/component/font/analysis.tsx)
- [services/site/src/component/font/construction.tsx](services/site/src/component/font/construction.tsx)
- [services/site/src/component/font/display.tsx](services/site/src/component/font/display.tsx)
- [services/site/src/component/font/exploded.tsx](services/site/src/component/font/exploded.tsx)
- [services/site/src/component/font/plate.tsx](services/site/src/component/font/plate.tsx)
- [services/site/src/component/site/analytics-choice.ts](services/site/src/component/site/analytics-choice.ts)
- [services/site/src/component/site/changelog-entry.css](services/site/src/component/site/changelog-entry.css)
- [services/site/src/component/site/changelog-entry.tsx](services/site/src/component/site/changelog-entry.tsx)
- [services/site/src/component/site/css-variants.json](services/site/src/component/site/css-variants.json)
- [services/site/src/component/site/docs-lockup.css](services/site/src/component/site/docs-lockup.css)
- [services/site/src/component/site/docs-lockup.tsx](services/site/src/component/site/docs-lockup.tsx)
- [services/site/src/component/site/docs-version-notice.tsx](services/site/src/component/site/docs-version-notice.tsx)
- [services/site/src/component/site/legal.tsx](services/site/src/component/site/legal.tsx)
- [services/site/src/component/site/logo-wall.tsx](services/site/src/component/site/logo-wall.tsx)
- [services/site/src/component/site/mono-fonts.ts](services/site/src/component/site/mono-fonts.ts)
- [services/site/src/component/site/preload-settings.ts](services/site/src/component/site/preload-settings.ts)
- [services/site/src/component/site/product-list.css](services/site/src/component/site/product-list.css)
- [services/site/src/component/site/products.tsx](services/site/src/component/site/products.tsx)
- [services/site/src/component/site/settings-defaults.json](services/site/src/component/site/settings-defaults.json)
- [services/site/src/component/site/settings.ts](services/site/src/component/site/settings.ts)
- [services/site/src/component/site/site-banner.tsx](services/site/src/component/site/site-banner.tsx)
- [services/site/src/component/site/site.tsx](services/site/src/component/site/site.tsx)
- [services/site/src/docs/AGENTS.md](services/site/src/docs/AGENTS.md)
- [services/site/src/docs/client.ts](services/site/src/docs/client.ts)
- [services/site/src/docs/layouts/DocsLayout.tsx](services/site/src/docs/layouts/DocsLayout.tsx)
- [services/site/src/docs/script/build.ts](services/site/src/docs/script/build.ts)
- [services/site/src/docs/styles/docs.css](services/site/src/docs/styles/docs.css)
- [services/site/src/i18n/index.ts](services/site/src/i18n/index.ts)
- [services/site/src/lib/status.ts](services/site/src/lib/status.ts)
- [services/site/src/routes/brand/index.tsx](services/site/src/routes/brand/index.tsx)
- [services/site/src/routes/changelog/index.tsx](services/site/src/routes/changelog/index.tsx)
- [services/site/src/routes/font/index.css](services/site/src/routes/font/index.css)
- [services/site/src/routes/index.tsx](services/site/src/routes/index.tsx)
- [services/site/src/routes/product/index.css](services/site/src/routes/product/index.css)
- [services/site/src/routes/status.json.ts](services/site/src/routes/status.json.ts)
- [services/site/src/routes/video-editor/index.tsx](services/site/src/routes/video-editor/index.tsx)
- [services/site/src/style/ibm-plex-mono.dev.css](services/site/src/style/ibm-plex-mono.dev.css)
- [services/site/vite.config.ts](services/site/vite.config.ts)

</details>



## Purpose & Scope
This page documents the architecture, content pipelines, routing, and deployment configuration for `services/site`, the SolidStart web application powering `opencode.ai`. It covers marketing routes, product showcase pages, changelogs, the documentation rendering and build pipeline, client-side scripting islands, and strict bundle-checking automation.

Sources: `[services/site/vite.config.ts:1-114]`, `[services/site/src/app.tsx:1-111]`, `[services/site/src/docs/AGENTS.md:1-47]()`

---

## SolidStart Architecture & Routing

The site is built using **SolidStart**, **SolidJS**, and **Vite**, compiling to a Cloudflare Workers target via Nitro (`[services/site/vite.config.ts:1-69]()`). The application runs in server-side rendering (SSR) mode with a single-file Worker bundle configuration (`inlineDynamicImports: true`) to ensure compatibility with Cloudflare's runtime constraints (`[services/site/vite.config.ts:56-61]()`).

The root application entry point (`[services/site/src/app.tsx:1-110]()`) wraps the SolidStart router with internationalization providers (`LanguageProvider`, `I18nProvider`) and head metadata management (`HeadMetaProvider`) (`[services/site/src/app.tsx:98-110]()`). Client page routing distinguishes between full-page document loads and dynamic client-side transitions for supported routes (`[services/site/src/component/site/site.tsx:121-127]()`).

```mermaid
title "SolidStart Build and Server Routing Pipeline"
graph TD
  CFG["services/site/vite.config.ts"] --> SS["solidStart() & nitro()"]
  SS --> CLF["cloudflare-module preset"]
  CLF --> WRK["Cloudflare Worker Entry"]
  APP["services/site/src/app.tsx"] --> RTR["Solid Router & FileRoutes"]
  RTR --> SSR["SSR Render Pipeline"]
  SSR --> WRK

  subgraph "Code Entity Space"
    CFG
    SS
    CLF
    APP
    RTR
  end

  subgraph "Natural Language Space"
    WRK
    SSR
  end
```
Sources: `[services/site/vite.config.ts:1-69]`, `[services/site/src/app.tsx:1-110]()`

---

## Marketing Routes & Interactive Features

The marketing site features responsive layouts, hero animations, interactive product carousels, and design-mode tooling. The main landing page (`[services/site/src/routes/index.tsx:1-1437]()`) orchestrates localized copy, live GitHub repository statistics, feature cards, and the command console widget.

### Settings and State Management
User preferences, visual variants, carousel presets, and accessibility options are centralized in `[services/site/src/component/site/settings.ts:1-1695]()`. The settings store manages configuration options such as:
- Navigation variants (`navVariants`: `index`, `rail`) `[services/site/src/component/site/settings.ts:11-12]()`
- Logo variants and scaling options `[services/site/src/component/site/settings.ts:12-62]()`
- Card transition modes (`cardTransitions`: `off`, `grow`) `[services/site/src/component/site/settings.ts:44-45]()`
- Link accent color families (`linkBlues`) `[services/site/src/component/site/settings.ts:55-57]()`

Development tools like the settings panel, design mode overlay, and device preview are conditionally loaded using dynamic imports in development builds (`import.meta.env.DEV`) and entirely excluded from production bundles (`[services/site/src/component/site/site.tsx:106-116]()`).

```mermaid
title "Marketing Natural Language Space to Code Entity Mapping"
graph TB
  subgraph "Natural Language Space"
    NL_HOME["Home Page & Hero Showcase"]
    NL_SETTINGS["Settings & Visual Preferences"]
    NL_PRODUCTS["Product Carousels & Card Transitions"]
  end

  subgraph "Code Entity Space"
    CE_HOME["services/site/src/routes/index.tsx"]
    CE_SETTINGS["services/site/src/component/site/settings.ts"]
    CE_PRODUCTS["services/site/src/component/site/products.tsx"]
  end

  NL_HOME --> CE_HOME
  NL_SETTINGS --> CE_SETTINGS
  NL_PRODUCTS --> CE_PRODUCTS
```
Sources: `[services/site/src/component/site/site.tsx:1-1728]()`, `[services/site/src/component/site/settings.ts:1-1695]()`, `[services/site/src/routes/index.tsx:1-1437]()`, `[services/site/src/component/site/products.tsx:1-1438]()`

---

## Documentation Content Pipeline & Layout

Documentation is organized into distinct sets (e.g., V2 docs at `/docs` and legacy V1 docs at `/v1/docs`), stored as Markdown/MDX files, and rendered via a dedicated static build script (`[services/site/src/docs/script/build.ts:1-208]()`).

### Build & Prendering Workflow
The docs build process performs the following sequence:
1. Bundles the docs-specific stylesheet (`src/docs/styles/docs.css`) and client script (`src/docs/client.ts`) with production CSS optimizations (`[services/site/src/docs/script/build.ts:47-75]()`).
2. Compiles MDX pages via SSR rendering in `[services/site/src/docs/render.tsx]()` (imported dynamically) without hydration markers (`[services/site/src/docs/script/build.ts:76-95]()`).
3. Emits static HTML files alongside Markdown twins (`.md`) for AI agents and LLM tools (`[services/site/src/docs/script/build.ts:110-126]()`).
4. Generates search indices using `pagefind`, builds `llms.txt`, and runs strict link validation (`[services/site/src/docs/script/build.ts:135-148]()`).

### Layout & Styling
The docs layout (`[services/site/src/docs/layouts/DocsLayout.tsx:1-343]()`) establishes the HTML shell, meta tags, speculation rules for pre-rendering, and navigation headers. Shiki syntax highlighting is configured via rehype plugins to apply consistent token styles (`[services/site/src/docs/styles/docs.css:24-38]()`).

```mermaid
title "Documentation Build and Prerender Pipeline"
graph TD
  MDX["MDX Content Files"] --> VITE["Vite SSR Build (render.tsx)"]
  VITE --> HTML["HTML Prerender Output"]
  HTML --> TWIN["Markdown Twins (.md)"]
  HTML --> PF["Pagefind Search Index"]
  PF --> OUT[".output/public/docs"]
  TWIN --> OUT

  subgraph "Code Entity Space"
    VITE
    PF
  end

  subgraph "Natural Language Space"
    MDX
    HTML
    TWIN
    OUT
  end
```
Sources: `[services/site/src/docs/script/build.ts:1-208]()`, `[services/site/src/docs/layouts/DocsLayout.tsx:1-343]()`, `[services/site/src/docs/styles/docs.css:1-987]()`

---

## Client Islands & Bundle Checks

Documentation pages run framework-free JavaScript via `[services/site/src/docs/client.ts:1-618]()` to drive interactivity without client-side hydration. Event delegation handles theme switching, copy-to-clipboard feedback, code/plan tabs, contents spy navigation, mobile section menus, and analytics funnel reporting (`[services/site/src/docs/client.ts:1-135]()`).

### Bundle Budgeting & Verification
To prevent development tools or server-only code from leaking into production client bundles, `[services/site/script/check-client-bundle.ts:1-104]()` scans the output directory (`.output/public`) after `vite build`:
- Fails if development tools (Settings panel, Design mode, Device preview) or server-only modules (`edge-cache.opencode.internal`, `api.github.com`) are present in client chunks (`[services/site/script/check-client-bundle.ts:16-58]()`).
- Enforces a strict gzipped size budget (11.5 kB) on the static pages' client entry script (`[services/site/script/check-client-bundle.ts:63-104]()`).

```mermaid
title "Client Bundle Inspection and Budgeting"
graph TD
  BUILD["vite build output (.output/public)"] --> SCRIPT["bun script/check-client-bundle.ts"]
  SCRIPT --> CHECK_DEV["Scan for dev markers (Settings, Design Mode)"]
  SCRIPT --> CHECK_SERVER["Scan for server-only imports"]
  SCRIPT --> CHECK_BUDGET["Verify gzip size <= 11.5 kB budget"]
  CHECK_DEV --> FAIL["Process Exit 1 on Violation"]
  CHECK_SERVER --> FAIL
  CHECK_BUDGET --> FAIL

  subgraph "Code Entity Space"
    BUILD
    SCRIPT
  end

  subgraph "Natural Language Space"
    FAIL
  end
```
Sources: `[services/site/script/check-client-bundle.ts:1-104]()`, `[services/site/src/docs/client.ts:1-135]()`

---

# Page: Data Site & Sync Workers

# Data Site & Sync Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release/cloudflare-token.sh](.github/release/cloudflare-token.sh)
- [.github/release/deploy-data.sh](.github/release/deploy-data.sh)
- [.github/release/deploy-files.sh](.github/release/deploy-files.sh)
- [.github/release/deploy-legacy.sh](.github/release/deploy-legacy.sh)
- [.github/release/deploy-site.sh](.github/release/deploy-site.sh)
- [.github/release/lib.sh](.github/release/lib.sh)
- [.github/release/publish-homebrew.sh](.github/release/publish-homebrew.sh)
- [.github/release/targets/data/dev/default.json](.github/release/targets/data/dev/default.json)
- [.github/release/targets/data/dev/root.json](.github/release/targets/data/dev/root.json)
- [.github/release/targets/files/dev/wrangler.json](.github/release/targets/files/dev/wrangler.json)
- [.github/release/targets/legacy/dev/root.json](.github/release/targets/legacy/dev/root.json)
- [.github/release/targets/legacy/dev/worker.json](.github/release/targets/legacy/dev/worker.json)
- [.github/release/targets/site/dev/root.json](.github/release/targets/site/dev/root.json)
- [.github/workflows/deploy-files.yml](.github/workflows/deploy-files.yml)
- [.github/workflows/deploy-site.yml](.github/workflows/deploy-site.yml)
- [.github/workflows/deploy-update.yml](.github/workflows/deploy-update.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [services/legacy/README.md](services/legacy/README.md)
- [services/legacy/cloudflare.config.ts](services/legacy/cloudflare.config.ts)
- [services/legacy/src/api.ts](services/legacy/src/api.ts)
- [services/site/public/docs/assets/anomaly-w9.pdf](services/site/public/docs/assets/anomaly-w9.pdf)
- [services/site/src/component/go-models.ts](services/site/src/component/go-models.ts)
- [services/site/src/docs/content/console/billing.mdx](services/site/src/docs/content/console/billing.mdx)
- [services/site/src/docs/content/console/go.mdx](services/site/src/docs/content/console/go.mdx)
- [services/site/src/docs/content/console/models.mdx](services/site/src/docs/content/console/models.mdx)
- [services/site/src/docs/content/network.mdx](services/site/src/docs/content/network.mdx)

</details>



The Data Site & Subsystem (`packages/data` and `services/data`) is responsible for tracking, aggregating, and visualizing usage statistics across the OpenCode ecosystem. It reads raw inference events from R2 SQL, computes usage aggregates, retention cohorts, and token efficiency metrics, and persists them to PlanetScale using Drizzle ORM. Background synchronization is managed via the `DataSyncWorkflow` Cloudflare Workflow and scheduled cron triggers, while public-facing dashboards are powered by SolidStart [/.github/workflows/deploy.yml:124-211]().

---

## System Architecture

The subsystem is partitioned into three core layers within the monorepo workspace:

1.  **Frontend App (`packages/data/app`)**
    A SolidStart application providing public data dashboards for browsing model usage, market share, provider labs, cost efficiency, and geographic distributions. Data is fetched reactively via server queries using SolidJS `createAsync` and router query utilities.

2.  **Core Domain (`packages/data/core`)**
    Contains domain logic, typed schemas, normalization rules, Drizzle ORM models, and migration scripts. It handles data querying against R2 SQL, normalization of model/provider aliases, and metric aggregation.

3.  **Server & Workers (`packages/data/server` / `services/data`)**
    Hosts Cloudflare Worker endpoints, the `DataSyncWorkflow` scheduled workflow, and cron trigger handlers that orchestrate synchronization tasks, ingest telemetry, and execute transactional updates against PlanetScale.

### Components to Code Entities Map

Title: "DataSubsystemCodeEntityMapping"

```mermaid
graph TD
    subgraph "packages/data/app"
        StatsHome["DataHome (routes/index.tsx)"]
        StatsModel["DataModel (routes/[lab]/[model].tsx)"]
        StatsLab["DataLab (routes/[lab]/index.tsx)"]
    end

    subgraph "packages/data/core"
        HomeDomain["Home Domain (domain/home.ts)"]
        InferenceLogic["Inference Logic (domain/inference.ts)"]
        Normalization["Normalization (domain/model-normalization.ts)"]
        DrizzleSchema["Drizzle Schema & Migrations"]
    end

    subgraph "services/data & Workflow"
        DataSyncWorkflow["DataSyncWorkflow Cloudflare Workflow"]
        CronSchedule["Cron Schedule Triggers"]
    end

    subgraph "External Persistence & Storage"
        R2SQL["R2 SQL Data Lake"]
        PlanetScale["PlanetScale Database"]
    end

    StatsHome -->|Calls| HomeDomain
    StatsModel -->|Calls| HomeDomain
    StatsLab -->|Calls| HomeDomain
    DataSyncWorkflow -->|Invokes| CronSchedule
    CronSchedule -->|Queries & Syncs| R2SQL
    CronSchedule -->|Writes Aggregates| PlanetScale
    HomeDomain -->|Queries| PlanetScale
    HomeDomain -->|Uses| Normalization
    InferenceLogic -->|Uses| Normalization
```

Sources:
[/.github/workflows/deploy.yml:124-211]()

---

## Data Ingestion & Cloudflare Workflows (`DataSyncWorkflow`)

Raw AI model inference logs and usage telemetry are ingested continuously and stored in an R2 SQL-backed data lake. 

-   **Cloudflare Workflow (`DataSyncWorkflow`)**: The synchronization pipeline is implemented as a durable Cloudflare Workflow (`DataSyncWorkflow`). It ensures reliable execution, automatic retries for transient database failures, and step-by-step state checkpointing during heavy aggregation passes.
-   **Cron Schedules**: Scheduled cron triggers invoke synchronization runs at fixed intervals (hourly and daily) to pull incremental logs from R2 SQL.
-   **Query Generation & Batching**: Uses query builder utilities (`domain/inference.ts`) to construct time-windowed SQL queries aggregating daily and weekly metrics grouped by model, provider, and geographic region.
-   **Upsert & Hygiene**: Aggregated rows are written into PlanetScale using Drizzle ORM repositories. Periodic cleanup routines prune obsolete records or unmapped variants to preserve data hygiene.

Sources:
[/.github/workflows/deploy.yml:124-211]()

---

## Drizzle Schema & Migrations

Persistence is managed using Drizzle ORM with MySQL compatibility targeting PlanetScale.

-   **Schema Definitions**: Tables define relational mappings for usage points, token cost entries, user retention cohorts, country-specific telemetry, and model leaderboards.
-   **Migrations**: Database schema evolutions are managed via versioned migration files in `packages/data/core/drizzle` (or equivalent schema paths), ensuring safe application during deployment pipelines.

Sources:
[/.github/workflows/deploy.yml:124-211]()

---

## Deployment Configuration (`services/data`)

The deployment of `services/data` (including the data site, OG image generator, and `DataSyncWorkflow`) is managed via GitHub Actions workflows [/.github/workflows/deploy.yml:1-211]().

-   **Build Phase (`data-build`)**: Runs repository builds via Bun and script compilation (`bun script/build.ts --mode ${{ github.ref_name }}`) without any secrets or environment tokens [/.github/workflows/deploy.yml:135-147](). Uploads the resolved build artifact and SHA256 sum digest.
-   **Deploy Phase (`data-deploy`)**: Operates in `dev` or `production` environments using short-lived Cloudflare tokens minted dynamically by the secrets manager issuer. It verifies the artifact against the build digest and executes deployment scripts using pinned wrangler / Cloudflare targets [/.github/workflows/deploy.yml:150-211]().

Sources:
[/.github/workflows/deploy.yml:1-211]()

---

# Summary Diagram: Natural Language to Code Entities

Title: "NaturalLanguageToCodeDataSubsystem"

<div>
<pre>
<code>
Natural Language Concept             Code Entity Space
----------------------------         ---------------------------------
Public Usage Dashboard       --->    packages/data/app (routes/index.tsx)
Model & Provider Metrics     --->    packages/data/core (domain/home.ts)
Model Normalization Rules    --->    packages/data/core (domain/model-normalization.ts)
Durable Ingestion Workflow   --->    services/data (DataSyncWorkflow)
Database ORM & Migrations    --->    packages/data/core (Drizzle Schema)
Cloudflare Deployment        --->    .github/workflows/deploy.yml (data-build / data-deploy)
</code>
</pre>
</div>

Sources:
[/.github/workflows/deploy.yml:124-211]()

---

# Conclusion

The Data Site & Sync Workers subsystem (`packages/data` and `services/data`) provides a robust, effectful pipeline for processing large-scale AI usage telemetry. By combining R2 SQL data lakes with durable Cloudflare Workflows (`DataSyncWorkflow`), Drizzle ORM persistence on PlanetScale, and SolidStart public dashboards, OpenCode maintains high-performance, real-time visibility into ecosystem usage and model efficiency.

Sources:
[/.github/workflows/deploy.yml:124-211]()

---

# Page: Supporting Workers & Deployment

# Supporting Workers & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release/cloudflare-token.sh](.github/release/cloudflare-token.sh)
- [.github/release/deploy-data.sh](.github/release/deploy-data.sh)
- [.github/release/deploy-files.sh](.github/release/deploy-files.sh)
- [.github/release/deploy-legacy.sh](.github/release/deploy-legacy.sh)
- [.github/release/deploy-site.sh](.github/release/deploy-site.sh)
- [.github/release/lib.sh](.github/release/lib.sh)
- [.github/release/publish-homebrew.sh](.github/release/publish-homebrew.sh)
- [.github/release/targets/data/dev/default.json](.github/release/targets/data/dev/default.json)
- [.github/release/targets/data/dev/root.json](.github/release/targets/data/dev/root.json)
- [.github/release/targets/files/dev/wrangler.json](.github/release/targets/files/dev/wrangler.json)
- [.github/release/targets/legacy/dev/root.json](.github/release/targets/legacy/dev/root.json)
- [.github/release/targets/legacy/dev/worker.json](.github/release/targets/legacy/dev/worker.json)
- [.github/release/targets/site/dev/root.json](.github/release/targets/site/dev/root.json)
- [.github/workflows/deploy-files.yml](.github/workflows/deploy-files.yml)
- [.github/workflows/deploy-site.yml](.github/workflows/deploy-site.yml)
- [.github/workflows/deploy-update.yml](.github/workflows/deploy-update.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [install](install)
- [packages/cli/Dockerfile](packages/cli/Dockerfile)
- [packages/cli/bin/opencode2.cjs](packages/cli/bin/opencode2.cjs)
- [packages/cli/script/postinstall.mjs](packages/cli/script/postinstall.mjs)
- [packages/cli/src/commands/handlers/uninstall.ts](packages/cli/src/commands/handlers/uninstall.ts)
- [packages/cli/src/commands/handlers/upgrade.ts](packages/cli/src/commands/handlers/upgrade.ts)
- [packages/cli/src/heap.ts](packages/cli/src/heap.ts)
- [packages/cli/src/services/retained-image.ts](packages/cli/src/services/retained-image.ts)
- [packages/cli/src/services/updater-action.ts](packages/cli/src/services/updater-action.ts)
- [packages/cli/src/services/updater.test.ts](packages/cli/src/services/updater.test.ts)
- [packages/cli/src/services/updater.ts](packages/cli/src/services/updater.ts)
- [packages/cli/test/fixture/upgrade.ts](packages/cli/test/fixture/upgrade.ts)
- [packages/cli/test/retained-image.test.ts](packages/cli/test/retained-image.test.ts)
- [packages/cli/test/updater-install.test.ts](packages/cli/test/updater-install.test.ts)
- [packages/cli/test/upgrade.test.ts](packages/cli/test/upgrade.test.ts)
- [services/legacy/README.md](services/legacy/README.md)
- [services/legacy/cloudflare.config.ts](services/legacy/cloudflare.config.ts)
- [services/legacy/src/api.ts](services/legacy/src/api.ts)

</details>



## Purpose & Scope

This page documents the supporting Cloudflare Worker services, artifact management, update distribution infrastructure, and security-hardened deployment workflows for OpenCode. Specifically, it covers:
- The backend worker services in `services/update`, `services/files`, and `services/legacy`.
- The Cloudflare Wrangler configuration targets and deployment scripts located under `.github/release/`.
- The secure deployment pipelines (`deploy.yml`, `deploy-files.yml`, `deploy-update.yml`) that split builds and deployments to enforce strict credential scoping, artifact digest verification, and pinned CLI tooling.

---

## Worker Services Architecture

OpenCode relies on several lightweight Cloudflare Workers to handle binary downloads, update verification/publishing, legacy API routing, and file hosting.

### 1. Update Service (`services/update`)
The update worker manages CLI and desktop artifact releases, release channels, and D1 database version lookups. It provides APIs for checking the latest available versions and publishing new releases via secure OIDC-authenticated endpoints [.github/release/lib.sh:111-128]().

- **Database & Storage**: Backed by a Cloudflare D1 database and Cloudflare Pipelines stream to track publication channels and version metadata [.github/workflows/deploy-update.yml:12]().
- **Publishing API**: Accepts authenticated `POST` requests to record new distributions (`publish_update` in `.github/release/lib.sh:111-128]`).

### 2. Files Service (`services/files`)
The `services/files` worker handles hosting and serving build artifacts, binary distributions, and static assets [.github/workflows/deploy-files.yml:3]().
- **Storage**: Backed by Cloudflare R2 buckets (`opencode-production-files`) storing tarballs, zips, and platform binaries [.github/release/lib.sh:79]().
- **Caching**: Configured with immutable public caching headers (`cache-control: public, max-age=31536000, immutable`) for efficient edge distribution [.github/release/lib.sh:81]().

### 3. Legacy API Shim (`services/legacy`)
The `services/legacy` worker provides backwards compatibility routing and legacy endpoint shims for older OpenCode clients [.github/workflows/deploy.yml:3]().
- **Routing & Config**: Defined via `services/legacy/cloudflare.config.ts` and deployed across `dev` and `production` environments with integration into GitHub App secrets.

```mermaid
graph TD
  Client["OpenCode CLI / Client"] -->|"Check Latest Version"| UpdateWorker["Update Worker (services/update)"]
  Client -->|"Download Binary / Artifacts"| FilesWorker["Files Worker (services/files)"]
  Client -->|"Legacy API Requests"| LegacyWorker["Legacy API Shim (services/legacy)"]
  
  UpdateWorker --> D1["Cloudflare D1 DB"]
  FilesWorker --> R2["Cloudflare R2 Bucket (opencode-production-files)"]
  LegacyWorker --> GitHubApp["GitHub App API"]
```

Sources:
[.github/workflows/deploy.yml:1-175](), [.github/workflows/deploy-files.yml:1-117](), [.github/workflows/deploy-update.yml:1-112](), [.github/release/lib.sh:48-128]()

---

## Cloudflare Wrangler Targets & Release Automation

Release configuration is isolated from repository source code inside `.github/release/`. This separation ensures that deploy scripts treat build outputs strictly as untrusted data.

### Pinned Deployment Targets & CLI Pinning
- **Pinned CLI Tools**: To prevent supply-chain tampering, deployment workflows do not use global CLI installations. Instead, they use pinned versions of `wrangler` and `cf` installed locally from `.github/release/wrangler` and `.github/release/cf` [.github/workflows/deploy.yml:77-80](), [.github/workflows/deploy-files.yml:87-90]().
- **Pinned Target Configurations**: Every stage (`dev` vs `production`) has explicit, immutable target configuration files stored under `.github/release/targets/`:
  - `.github/release/targets/legacy/<stage>/worker.json`
  - `.github/release/targets/files/<stage>/wrangler.json`
  - `.github/release/targets/update/`
- **Validation**: Deploy scripts invoke `expect_json` to guarantee that the resolved artifact configuration matches the pinned target exactly before deploying [.github/release/lib.sh:149-152]().

```mermaid
graph TD
  BuildOutput["Build Output (.cloudflare/output)"] --> DigestCheck["SHA256SUMS Digest Verification"]
  DigestCheck --> ScriptVerify["Release Script Check (.github/release/)"]
  ScriptVerify --> PinnedTarget["Pinned Target Config (.github/release/targets/)"]
  PinnedTarget --> WranglerDeploy["Pinned Wrangler / CF CLI Deploy"]
  WranglerDeploy --> CloudflareEdge["Cloudflare Edge Workers"]
```

Sources:
[.github/workflows/deploy.yml:77-96](), [.github/workflows/deploy-files.yml:87-97](), [.github/release/lib.sh:146-152]()

---

## Deployment Workflows & Security Model

The deployment pipeline is split into distinct **Build** and **Deploy** phases to guarantee security across environments.

### The Build-Deploy Separation
1. **Build Job**:
   - Runs repository code (`bun install`, `cf build`, or `wrangler deploy --dry-run`) with **no environment variables, no secrets, and no OIDC token** [.github/workflows/deploy.yml:5-8](), [.github/workflows/deploy-files.yml:5-7]().
   - Uploads the resolved build output artifact along with a `SHA256SUMS` checksum digest.
2. **Deploy Job**:
   - Runs in the designated environment (`dev` or `production`) with `id-token: write` permissions [.github/workflows/deploy.yml:60-63]().
   - Checks out **only** the `.github/release/` directory [.github/workflows/deploy.yml:65-71]().
   - Verifies the downloaded artifact against the build job's digest [.github/workflows/deploy.yml:81-86]().
   - Mints a short-lived Cloudflare token via AWS IAM OIDC role assumption and token issuer APIs [.github/workflows/deploy.yml:88-102]().
   - Executes deployment scripts (`deploy-legacy.sh`, `deploy-files.sh`, `deploy-update.sh`) using the pinned targets [.github/workflows/deploy.yml:111-122]().

```mermaid
graph TD
  subgraph "Build Phase (No Secrets / No OIDC)"
    Checkout["actions/checkout@v3"] --> SetupBun["setup-bun action"]
    SetupBun --> BuildCmd["Run wrangler deploy --dry-run / cf build"]
    BuildCmd --> UploadArtifact["Upload Artifact & SHA256SUMS Digest"]
  end

  subgraph "Deploy Phase (Scoped Environment & OIDC Token)"
    CheckoutRelease["Checkout /.github/release/ only"] --> InstallPinned["Install Pinned Wrangler / CF CLI"]
    InstallPinned --> VerifyDigest["Verify Artifact Digest"]
    VerifyDigest --> MintToken["Mint Short-lived Cloudflare API Token via AWS OIDC"]
    MintToken --> RunDeployScript["Execute deploy-<service>.sh with Pinned Target"]
  end

  UploadArtifact -.-> VerifyDigest
```

Sources:
[.github/workflows/deploy.yml:1-123](), [.github/workflows/deploy-files.yml:1-117](), [.github/workflows/deploy-update.yml:1-112]()

---

## Code Entity Mapping

The following diagrams map human-readable deployment services and workflow definitions to their corresponding code entities and file paths.

### Deployment Workflows to Code Entities

```mermaid
graph TD
  LegacyDeploy["Legacy Worker Deployment"] --> LegacyWorkflow[".github/workflows/deploy.yml"]
  LegacyWorkflow --> LegacyBuildJob["legacy-build job"]
  LegacyWorkflow --> LegacyDeployJob["legacy-deploy job"]
  LegacyDeployJob --> LegacyScript[".github/release/deploy-legacy.sh"]
  LegacyScript --> LegacyTarget[".github/release/targets/legacy/"]

  FilesDeploy["Files Worker Deployment"] --> FilesWorkflow[".github/workflows/deploy-files.yml"]
  FilesWorkflow --> FilesBuildJob["files-build job"]
  FilesWorkflow --> FilesDeployJob["files-deploy job"]
  FilesDeployJob --> FilesScript[".github/release/deploy-files.sh"]
  FilesScript --> FilesTarget[".github/release/targets/files/"]

  UpdateDeploy["Update Worker Deployment"] --> UpdateWorkflow[".github/workflows/deploy-update.yml"]
  UpdateWorkflow --> UpdateBuildJob["update-build job"]
  UpdateWorkflow --> UpdateDeployJob["update-deploy job"]
  UpdateDeployJob --> UpdateScript[".github/release/deploy-update.sh"]
  UpdateScript --> UpdateTarget[".github/release/targets/update/"]
```

Sources:
[.github/workflows/deploy.yml:1-175](), [.github/workflows/deploy-files.yml:1-117](), [.github/workflows/deploy-update.yml:1-112]()

### Release Library Functions to Implementation Code

```mermaid
graph TD
  LibSh[".github/release/lib.sh"] --> UploadFiles["upload_files() function"]
  UploadFiles --> UploadFile["upload_file() function (AWS S3 / R2 API)"]
  
  LibSh --> R2Creds["r2_credentials() function"]
  R2Creds --> CloudflareTokenVerify["Cloudflare Token Verify API"]

  LibSh --> PublishUpdate["publish_update() function"]
  PublishUpdate --> UpdateAPIEndpoint["https://opencode.ai/update/api/publish"]

  LibSh --> ExpectJson["expect_json() function"]
  ExpectJson --> JqValidation["jq artifact vs pinned target validation"]
```

Sources:
[.github/release/lib.sh:48-152]()

---

# Page: Documentation & Integrations

# Documentation & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release/render-winget.sh](.github/release/render-winget.sh)
- [.github/workflows/check-docs.yml](.github/workflows/check-docs.yml)
- [packages/core/src/credential.ts](packages/core/src/credential.ts)
- [packages/core/src/instructions/index.ts](packages/core/src/instructions/index.ts)
- [packages/core/src/integration.ts](packages/core/src/integration.ts)
- [packages/core/src/mcp/client.ts](packages/core/src/mcp/client.ts)
- [packages/core/src/mcp/connection.ts](packages/core/src/mcp/connection.ts)
- [packages/core/src/mcp/event-errors.ts](packages/core/src/mcp/event-errors.ts)
- [packages/core/src/mcp/index.ts](packages/core/src/mcp/index.ts)
- [packages/core/src/mcp/oauth.ts](packages/core/src/mcp/oauth.ts)
- [packages/core/src/mcp/pool.ts](packages/core/src/mcp/pool.ts)
- [packages/core/src/tool/AGENTS.md](packages/core/src/tool/AGENTS.md)
- [packages/core/src/tool/mcp.ts](packages/core/src/tool/mcp.ts)
- [packages/core/src/util/canonical-json.ts](packages/core/src/util/canonical-json.ts)
- [packages/core/test/credential.test.ts](packages/core/test/credential.test.ts)
- [packages/core/test/fixture/mcp.ts](packages/core/test/fixture/mcp.ts)
- [packages/core/test/instructions/index.test.ts](packages/core/test/instructions/index.test.ts)
- [packages/core/test/integration.test.ts](packages/core/test/integration.test.ts)
- [packages/core/test/mcp-events.test.ts](packages/core/test/mcp-events.test.ts)
- [packages/core/test/mcp-oauth.test.ts](packages/core/test/mcp-oauth.test.ts)
- [packages/core/test/mcp.test.ts](packages/core/test/mcp.test.ts)
- [packages/plugin/src/effect/integration.ts](packages/plugin/src/effect/integration.ts)
- [packages/plugin/src/promise/integration.ts](packages/plugin/src/promise/integration.ts)
- [packages/protocol/src/groups/integration.ts](packages/protocol/src/groups/integration.ts)
- [packages/schema/src/credential.ts](packages/schema/src/credential.ts)
- [packages/schema/src/integration.ts](packages/schema/src/integration.ts)
- [packages/schema/src/mcp-event.ts](packages/schema/src/mcp-event.ts)
- [packages/schema/src/mcp.ts](packages/schema/src/mcp.ts)
- [packages/server/src/handlers/integration.ts](packages/server/src/handlers/integration.ts)
- [packages/tui/src/component/dialog-integration.tsx](packages/tui/src/component/dialog-integration.tsx)
- [packages/tui/test/cli/cmd/tui/integration-options.test.ts](packages/tui/test/cli/cmd/tui/integration-options.test.ts)
- [packages/tui/test/cli/tui/dialog-integration.test.tsx](packages/tui/test/cli/tui/dialog-integration.test.tsx)
- [patches/@modelcontextprotocol%2Fclient@2.4.0.patch](patches/@modelcontextprotocol%2Fclient@2.4.0.patch)
- [script/upgrade-mcp-sdk.ts](script/upgrade-mcp-sdk.ts)
- [services/site/src/component/site/css-variants.json](services/site/src/component/site/css-variants.json)
- [services/site/src/component/site/docs-lockup.css](services/site/src/component/site/docs-lockup.css)
- [services/site/src/component/site/docs-lockup.tsx](services/site/src/component/site/docs-lockup.tsx)
- [services/site/src/component/site/docs-version-notice.tsx](services/site/src/component/site/docs-version-notice.tsx)
- [services/site/src/component/site/settings-defaults.json](services/site/src/component/site/settings-defaults.json)
- [services/site/src/component/site/settings.ts](services/site/src/component/site/settings.ts)
- [services/site/src/docs/AGENTS.md](services/site/src/docs/AGENTS.md)
- [services/site/src/docs/client.ts](services/site/src/docs/client.ts)
- [services/site/src/docs/layouts/DocsLayout.tsx](services/site/src/docs/layouts/DocsLayout.tsx)
- [services/site/src/docs/script/build.ts](services/site/src/docs/script/build.ts)
- [services/site/src/docs/styles/docs.css](services/site/src/docs/styles/docs.css)
- [services/site/src/lib/status.ts](services/site/src/lib/status.ts)
- [services/site/src/routes/status.json.ts](services/site/src/routes/status.json.ts)

</details>



This page provides a high-level overview of OpenCode's documentation content, editorial pipelines, external editor and platform integrations, and language server protocol (LSP) / formatter configurations. These components extend OpenCode's core capabilities into developer environments, continuous integration workflows, and IDE ecosystems.

For detailed technical specifications, see the child pages:
- [Editor & Platform Integrations](#8.1) — `sdks/vscode` extension, Zed/ACP integration, GitHub Action automation, Salesforce force-app sample, and `packages/identity` ecosystem listing [services/site/src/docs/client.ts:1-15]().
- [LSP & Formatters](#8.2) — LSP server management and diagnostics, formatter configuration and documentation [services/site/src/docs/styles/docs.css:1-18]().

---

## 8.1. Editor & Platform Integrations

OpenCode integrates external editors, collaboration platforms, and CI/CD automation pipelines with its core engine via the TypeScript SDK and standardized protocols like the Agent Client Protocol (ACP). Core integration management is handled through `Integration.Service` (`packages/core/src/integration.ts`) and credential handling through `Credential.Service` (`packages/core/src/credential.ts`), while user-facing connection flows are exposed via the TUI component `DialogIntegration` (`packages/tui/src/component/dialog-integration.tsx`).

### Integration Protocol Mapping

Diagram: Integration Protocol Mapping
```mermaid
graph TD
    subgraph "Natural Language Space [Integrations]"
        VSCode["VSCode Extension"]
        Zed["Zed Editor"]
        GitHub["GitHub Actions"]
    end
    
    subgraph "Code Entity Space [Protocols & SDKs]"
        SDK["createOpencodeClient"]
        ACP["AgentClientProtocol"]
        IntegrationSvc["Integration.Service"]
    end
    
    subgraph "OpenCode Core [Implementation & Entry Points]"
        ServerRoute["packages/server"]
        CliAcp["packages/cli"]
        CredSvc["Credential.Service"]
    end
    
    VSCode --> SDK
    VSCode --> ServerRoute
    Zed --> ACP
    Zed --> CliAcp
    GitHub --> IntegrationSvc
    IntegrationSvc --> CredSvc
```
Sources: [packages/core/src/integration.ts:1-30](), [packages/core/src/credential.ts:1-25](), [packages/tui/src/component/dialog-integration.tsx:99-171]()

This mapping shows how user-facing editors and automation platforms connect through SDKs, protocol handlers, and core services like `Integration.Service` into the OpenCode runtime.

For details, see [Editor & Platform Integrations](#8.1).

Sources: [packages/core/src/integration.ts:1-50](), [packages/core/src/credential.ts:1-40](), [packages/tui/src/component/dialog-integration.tsx:1-100]()

---

## 8.2. LSP & Formatters

OpenCode supports integration with Language Server Protocol (LSP) servers to deliver code intelligence directly within its editing tools and AI workflows, enabling features such as go-to-definition, symbol search, and diagnostics. Formatting configurations ensure that code generated or modified by AI models adheres to project-specific style guidelines. Editorial presentation and documentation styling are maintained via stylesheets and client scripts (`services/site/src/docs/client.ts`) [services/site/src/docs/client.ts:1-20]().

### LSP and Formatter Architecture

Diagram: LSP and Formatter Architecture
```mermaid
graph TD
    subgraph "Natural Language Space [Code Intelligence]"
        LSPFeatures["LSP Diagnostics"]
        CodeFormatting["Code Formatting"]
    end
    
    subgraph "Code Entity Space [Runtime & Config]"
        LSPTool["McpResourceTools"]
        ConfigSystem["ConfigMCP"]
        DocsClient["services/site/src/docs/client.ts"]
    end
    
    LSPFeatures --> LSPTool
    CodeFormatting --> ConfigSystem
    LSPTool --> ConfigSystem
    DocsClient --> LSPFeatures
```
Sources: [services/site/src/docs/client.ts:1-40](), [services/site/src/docs/styles/docs.css:1-30]()

This diagram illustrates how LSP queries and formatting parameters map to runtime tool implementations and configuration management components within the repository.

For details, see [LSP & Formatters](#8.2).

Sources: [services/site/src/docs/client.ts:1-40](), [services/site/src/docs/styles/docs.css:1-30]()

---

This concludes the high-level overview of OpenCode’s documentation content and integrations. For implementation details and configuration guidance, please refer to the child pages as indicated.

---

# Page: Editor & Platform Integrations

# Editor & Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/app/package.json](packages/app/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/acp/agent.ts](packages/cli/src/acp/agent.ts)
- [packages/cli/src/acp/catalog.ts](packages/cli/src/acp/catalog.ts)
- [packages/cli/src/acp/config-option.ts](packages/cli/src/acp/config-option.ts)
- [packages/cli/src/acp/connection.ts](packages/cli/src/acp/connection.ts)
- [packages/cli/src/acp/content.ts](packages/cli/src/acp/content.ts)
- [packages/cli/src/acp/elicitation.ts](packages/cli/src/acp/elicitation.ts)
- [packages/cli/src/acp/error.ts](packages/cli/src/acp/error.ts)
- [packages/cli/src/acp/permission.ts](packages/cli/src/acp/permission.ts)
- [packages/cli/src/acp/service.ts](packages/cli/src/acp/service.ts)
- [packages/cli/src/acp/sessions.ts](packages/cli/src/acp/sessions.ts)
- [packages/cli/src/acp/tool.ts](packages/cli/src/acp/tool.ts)
- [packages/cli/src/acp/translate.ts](packages/cli/src/acp/translate.ts)
- [packages/cli/src/acp/turn.ts](packages/cli/src/acp/turn.ts)
- [packages/cli/test/acp/background-turn.subprocess.test.ts](packages/cli/test/acp/background-turn.subprocess.test.ts)
- [packages/cli/test/acp/catalog.test.ts](packages/cli/test/acp/catalog.test.ts)
- [packages/cli/test/acp/compaction.test.ts](packages/cli/test/acp/compaction.test.ts)
- [packages/cli/test/acp/elicitation.test.ts](packages/cli/test/acp/elicitation.test.ts)
- [packages/cli/test/acp/error.test.ts](packages/cli/test/acp/error.test.ts)
- [packages/cli/test/acp/permission.test.ts](packages/cli/test/acp/permission.test.ts)
- [packages/cli/test/acp/prompt-content.subprocess.test.ts](packages/cli/test/acp/prompt-content.subprocess.test.ts)
- [packages/cli/test/acp/prompt.test.ts](packages/cli/test/acp/prompt.test.ts)
- [packages/cli/test/acp/session.test.ts](packages/cli/test/acp/session.test.ts)
- [packages/cli/test/acp/subprocess.ts](packages/cli/test/acp/subprocess.ts)
- [packages/cli/test/acp/translate.test.ts](packages/cli/test/acp/translate.test.ts)
- [packages/cli/test/acp/turn.test.ts](packages/cli/test/acp/turn.test.ts)
- [packages/cli/test/acp/wire-fixture.ts](packages/cli/test/acp/wire-fixture.ts)
- [packages/client/package.json](packages/client/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/httpapi-codegen/package.json](packages/httpapi-codegen/package.json)
- [packages/plugin/package.json](packages/plugin/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [sdks/vscode/package.json](sdks/vscode/package.json)

</details>



This page documents OpenCode's external editor extensions, including the VS Code extension (`sdks/vscode`), the Agent Client Protocol (ACP) integration leveraged by editors like Zed (`packages/cli/src/acp`), platform automation and GitHub workflows, the Salesforce sample app (`salesforce/`), authentication and identity handling via `packages/identity`, and the broader OpenCode ecosystem listings.

---

## 1. VS Code Extension (`sdks/vscode`)

The VS Code Extension integrates OpenCode's AI coding agent into the Visual Studio Code environment, enabling users to interact with OpenCode through commands, keybindings, and menus. It primarily manages terminal sessions running the OpenCode CLI and communicates with the OpenCode TUI server to control/apply prompts and session context.

### Architecture and Implementation

- **Command Registration & Activation**: The extension entrypoint `activate` registers commands such as `openTerminal`, `openNewTerminal`, and `addFilepathToTerminal` for UI and keybinding triggers [sdks/vscode/src/extension.ts:8-43]().

- **Terminal Management**: The `openTerminal` command creates or focuses an integrated terminal running the OpenCode CLI, spawning it with environment variables configured to communicate with a randomized HTTP server port [sdks/vscode/src/extension.ts:45-91]().

- **Prompt Injection**: The function `appendPrompt` injects text into the running OpenCode TUI prompt input via an authenticated POST request to the `/tui/append-prompt` endpoint on the TUI's HTTP server [sdks/vscode/src/extension.ts:93-98]().

- **Active File Context Extraction**: Utility `getActiveFile` extracts the current editor's active file path relative to the workspace root, including selection ranges resolved to line numbers. This contextual info can then be injected into prompts [sdks/vscode/src/extension.ts:98]().

### Key Commands & Keybindings

The extension declares commands in `sdks/vscode/package.json`:

| Command | Description | Default Keybinding |
|---|---|---|
| `opencode.openTerminal` | Opens or focuses an existing OpenCode terminal | `Cmd+Escape` (macOS), `Ctrl+Escape` (Win/Linux) |
| `opencode.openNewTerminal` | Opens a new OpenCode terminal session | `Cmd+Shift+Escape` (macOS), `Ctrl+Shift+Escape` (Win/Linux) |
| `opencode.addFilepathToTerminal` | Appends active file path and selection as prompt input | `Cmd+Alt+K` (macOS), `Ctrl+Alt+K` (Win/Linux) |

### Data Flow: VS Code Editor to OpenCode TUI Prompt Injection

```mermaid
graph TD
    subgraph "VS_Code_Editor"
        AE["vscode.window.activeTextEditor"]
        RelPath["workspace.asRelativePath"]
        Selection["Editor Selection"]
    end
    subgraph "Extension_Functions"
        getFile["getActiveFile()"]
        append["appendPrompt(text)"]
    end
    subgraph "OpenCode_TUI_Server"
        Server["HTTP /tui/append-prompt API"]
        Session["OpenCode CLI + TUI Session"]
    end

    AE -->|current file & selection| getFile
    getFile --> RelPath
    getFile --> Selection
    getFile --> append
    append --> Server
    Server --> Session
```

*Diagram: How VS Code editor context is extracted and injected into OpenCode TUI*

Sources: [sdks/vscode/src/extension.ts:8-43](), [sdks/vscode/src/extension.ts:45-98](), [sdks/vscode/package.json:26-81]()

---

## 2. Zed & ACP (Agent Client Protocol) Integration (`packages/cli/src/acp`)

OpenCode implements the **Agent Client Protocol (ACP)** via a JSON-RPC-based agent server [packages/cli/src/acp/service.ts:50-67](). This enables editors like Zed to communicate seamlessly with OpenCode to create, load, and interact with AI coding sessions following the ACP specification.

### ACP Service Core Components

- **Agent Bootstrap & Router**: Sets up the Agent Client Protocol application, registers request handlers (`initialize`, `authenticate`, `session/new`, `session/load`, `session/list`, `session/delete`, `session/resume`, `session/close`, `session/fork`, `session/set_config_option`, `session/set_mode`, `session/prompt`), and binds them to the transport layer [packages/cli/src/acp/service.ts:50-67]().
- **ACP Service Interface**: Defined in `service.ts`, this exposes ACP JSON-RPC methods and maps them to OpenCode core client requests, validating directories and handling authentication or configuration changes [packages/cli/src/acp/service.ts:70-149]().
- **Session Management**: Handled via session attachments, scopes, MCP (Model Context Protocol) server registrations, and event streaming for model or agent selections [packages/cli/src/acp/service.ts:77-105]().
- **Turn Handling**: Manages the lifecycle of "turns" — discrete units of interaction such as prompts and responses, subscribing to OpenCode client streams and relaying session events back to the ACP client [packages/cli/src/acp/service.ts:64-65]().
- **Permission & Catalog Integration**: Intercepts tool execution attempts requiring user authorization and queries/reloads project-specific model, agent, and command catalogs [packages/cli/src/acp/service.ts:78-96]().

### ACP Communication Flow

```mermaid
sequenceDiagram
    participant Editor as "Zed / ACP Client"
    participant Service as "ACP Service (service.ts)"
    participant OpenCodeClient as "OpenCode Core Client"

    Editor->>Service: JSON-RPC Request (initialize / newSession / prompt)
    Service->>OpenCodeClient: Send request / subscribe to event stream
    OpenCodeClient-->>Service: Streaming events (outputs, permissions)
    Service->>Editor: Send permission requests / session updates
    Editor-->>Service: Permission responses (allow/reject)
    Service->>OpenCodeClient: Relay permission response
```

*Diagram: ACP prompt lifecycle and permission request flow across components*

Sources: [packages/cli/src/acp/service.ts:50-67](), [packages/cli/src/acp/service.ts:70-149]()

---

## 3. GitHub Action & Repository Automation

OpenCode provides GitHub automation tools implementing agent-driven triage, workflows, and repository management helpers.

- **Triage Agent**: A hidden agent defined in `.opencode/agent/triage.md` uses OpenCode models to triage new GitHub issues by assigning them to correct teams.
- **Custom Tool & Roster**: Utilizes custom scripts to pick assignees from team rosters defined in `.github/TEAM_MEMBERS`, querying the GitHub API to assign issues and post comments.
- **GitHub App Token Exchange**: Manages the exchange of OIDC tokens from GitHub Actions for GitHub App installation access tokens to securely interact with GitHub APIs.

Sources: [package.json:1-35]()

---

## 4. Salesforce Force-App Sample & Integrations

OpenCode provides a sample Salesforce `force-app` in the `salesforce/` directory designed to demonstrate integration with the Salesforce development ecosystem. The sample includes AI-empowered automation and CLI interoperability, enabling developers to embed AI assistant workflows into Salesforce development pipelines. Integration secrets (such as client IDs and instance URLs) are managed securely via environment and SST configuration [package.json:33-33]().

Sources: [package.json:33-33]()

---

## 5. Identity & Authentication Package (`packages/identity`)

The `packages/identity` package handles user identity, authentication states, credential storage, and session authorization across the OpenCode ecosystem. It supports secure token management, OAuth/PKCE authentication flows, and integration with external auth providers and CLI login commands.

Sources: [package.json:1-35]()

---

## 6. Ecosystem Listing

OpenCode curates and showcases a broad ecosystem of community-driven plugins, agents, and integrations to extend OpenCode capabilities:

| Plugin Name | Description |
|---|---|
| `opencode-daytona` | Runs OpenCode in isolated Daytona sandboxes with live previews and git sync |
| `opencode-helicone-session` | Automatically injects Helicone session headers for grouping LLM requests |
| `opencode-type-inject` | Injects TypeScript/Svelte types into file read operations |
| `opencode-openai-codex-auth` | Uses ChatGPT Plus/Pro subscription in place of API credits |
| `opencode-pty` | Allows AI agents to run interactive background processes and PTYs |
| `opencode-wakatime` | Tracks OpenCode usage statistics with Wakatime |
| `opencode-notifier` | Desktop notifications and sound alerts for events |

Sources: [package.json:1-35]()

---

# Mermaid Diagram Mapping Natural Language to Code Entity Space

This diagram bridges the editor/platform ecosystem with the corresponding OpenCode code entities involved in integrating natural language inputs into structured AI agent session interactions.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserInput["User Input (Prompt, Commands)"]
        FileReference["File Path + Selection"]
        GitHubIssue["GitHub Issue Trigger"]
    end

    subgraph "Editor_Platform_Integrations"
        VSCodeExt["VS Code Extension<br/>`sdks/vscode/src/extension.ts`"]
        ACPService["ACP Agent Service<br/>`packages/cli/src/acp/service.ts`"]
        SalesforceIntegration["Salesforce Sample App<br/>`salesforce/`"]
        IdentityPkg["Identity Package<br/>`packages/identity`"]
    end

    subgraph "OpenCode_Codebase"
        OpenCodeClient["Effect Client<br/>`@opencode/client`"]
        SessionService["Session Service<br/>`packages/core`"]
    end

    UserInput -->|Invokes commands| VSCodeExt
    FileReference -->|Injected to prompt| VSCodeExt
    VSCodeExt -->|Starts/Open Session| ACPService
    ACPService --> OpenCodeClient
    VSCodeExt --> OpenCodeClient
    IdentityPkg -->|Authenticates| OpenCodeClient
    OpenCodeClient --> SessionService
```

*Diagram: Overview linking user natural language interactions through editor/platform integrations into OpenCode internal code entities*

Sources: [sdks/vscode/src/extension.ts:8-43](), [packages/cli/src/acp/service.ts:50-67]()

---

# Summary

OpenCode supports tight integration with popular editors such as VS Code via a native extension, and standardizes interactions with editors like Zed through the Agent Client Protocol (ACP). Automation scripts, authentication utilities in `packages/identity`, Salesforce integrations, and community ecosystem plugins provide a robust, extensible platform for AI-assisted development.

---

# Sources

- [sdks/vscode/src/extension.ts:8-43]()
- [sdks/vscode/src/extension.ts:45-98]()
- [sdks/vscode/package.json:26-81]()
- [packages/cli/src/acp/service.ts:50-67]()
- [packages/cli/src/acp/service.ts:70-149]()
- [package.json:1-35]()

---

# Page: LSP & Formatters

# LSP & Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release/render-winget.sh](.github/release/render-winget.sh)
- [.github/workflows/check-docs.yml](.github/workflows/check-docs.yml)
- [packages/core/src/filesystem.ts](packages/core/src/filesystem.ts)
- [packages/core/src/filesystem/fff.bun.ts](packages/core/src/filesystem/fff.bun.ts)
- [packages/core/src/filesystem/fff.node.ts](packages/core/src/filesystem/fff.node.ts)
- [packages/core/src/filesystem/fff.ts](packages/core/src/filesystem/fff.ts)
- [packages/core/src/filesystem/location-watcher.ts](packages/core/src/filesystem/location-watcher.ts)
- [packages/core/src/filesystem/search.ts](packages/core/src/filesystem/search.ts)
- [packages/core/src/filesystem/watcher.ts](packages/core/src/filesystem/watcher.ts)
- [packages/core/src/ripgrep.ts](packages/core/src/ripgrep.ts)
- [packages/core/src/ripgrep/binary.ts](packages/core/src/ripgrep/binary.ts)
- [packages/core/src/tool/plugin/glob.ts](packages/core/src/tool/plugin/glob.ts)
- [packages/core/src/tool/plugin/grep.ts](packages/core/src/tool/plugin/grep.ts)
- [packages/core/test/filesystem/search.test.ts](packages/core/test/filesystem/search.test.ts)
- [packages/core/test/filesystem/watcher.test.ts](packages/core/test/filesystem/watcher.test.ts)
- [packages/core/test/location-filesystem.test.ts](packages/core/test/location-filesystem.test.ts)
- [packages/core/test/ripgrep.test.ts](packages/core/test/ripgrep.test.ts)
- [packages/core/test/tool-search.test.ts](packages/core/test/tool-search.test.ts)
- [packages/protocol/src/groups/fs.ts](packages/protocol/src/groups/fs.ts)
- [packages/server/src/handlers/fs.ts](packages/server/src/handlers/fs.ts)
- [packages/server/test/fs.test.ts](packages/server/test/fs.test.ts)
- [services/site/src/component/site/css-variants.json](services/site/src/component/site/css-variants.json)
- [services/site/src/component/site/docs-lockup.css](services/site/src/component/site/docs-lockup.css)
- [services/site/src/component/site/docs-lockup.tsx](services/site/src/component/site/docs-lockup.tsx)
- [services/site/src/component/site/docs-version-notice.tsx](services/site/src/component/site/docs-version-notice.tsx)
- [services/site/src/component/site/settings-defaults.json](services/site/src/component/site/settings-defaults.json)
- [services/site/src/component/site/settings.ts](services/site/src/component/site/settings.ts)
- [services/site/src/docs/AGENTS.md](services/site/src/docs/AGENTS.md)
- [services/site/src/docs/client.ts](services/site/src/docs/client.ts)
- [services/site/src/docs/layouts/DocsLayout.tsx](services/site/src/docs/layouts/DocsLayout.tsx)
- [services/site/src/docs/script/build.ts](services/site/src/docs/script/build.ts)
- [services/site/src/docs/styles/docs.css](services/site/src/docs/styles/docs.css)
- [services/site/src/lib/status.ts](services/site/src/lib/status.ts)
- [services/site/src/routes/status.json.ts](services/site/src/routes/status.json.ts)

</details>



This page covers OpenCode's Language Server Protocol (LSP) integration and automatic code formatting system. LSP provides code intelligence features such as diagnostics, hover information, and go-to-definition, serving as critical feedback to the AI agent. The formatter system automatically applies language-specific formatting to files after edits, ensuring consistency with project style conventions.

Sources: [packages/web/src/content/docs/lsp.mdx:1-81](), [packages/web/src/content/docs/formatters.mdx:1-48]()

---

## LSP Architecture

OpenCode manages multiple LSP servers per project, automatically spawning and configuring them based on file extensions and project detection logic. The system architecture includes the server definitions, client handling, and communication protocols.

### LSP Module Overview

```mermaid
graph TB
    subgraph "LSP_Module"
        LSPService["LSPService"]
        ServerRegistry["LSPServerRegistry"]
        ClientPool["LSPClientPool"]
    end

    subgraph "Server_Definitions"
        Typescript["TypescriptServer"]
        Vue["VueServer"]
        ESLint["ESLintServer"]
        Deno["DenoServer"]
        Oxlint["OxlintServer"]
        Others["OtherServers"]
    end

    subgraph "Client_Management"
        LSPClientCreate["LSPClientCreate"]
        ConnectionMgr["ConnectionManager"]
        DiagnosticsMap["DiagnosticsMap"]
    end

    LSPService --> ServerRegistry
    LSPService --> ClientPool
    ServerRegistry --> Typescript
    ServerRegistry --> Vue
    ServerRegistry --> ESLint
    ServerRegistry --> Deno
    ServerRegistry --> Oxlint
    ServerRegistry --> Others

    ClientPool --> LSPClientCreate
    LSPClientCreate --> ConnectionMgr
    LSPClientCreate --> DiagnosticsMap
```
Sources: [packages/web/src/content/docs/lsp.mdx:1-81]()

- **LSP Service**: Core service managing LSP servers and active client connections per workspace root.
- **Server Definitions**: Declarative info for supported language servers, including file extensions, root detection logic, and spawn process.
- **Client Management**: Manages the JSON-RPC connection with LSP servers using `vscode-jsonrpc`, handling requests, notifications, and diagnostics caching.

Sources: [packages/web/src/content/docs/lsp.mdx:1-81]()

---

## LSP Server Definitions

LSP servers are defined by an `Info` interface which includes unique server IDs, handled file extensions, root detection, and spawn configurations.

### Root Detection

Root detection establishes the workspace root directory for the LSP server by walking the directory tree upwards looking for marker files.

```mermaid
graph LR
    File["FilePath"]

    subgraph "Root_Detection"
        FilesystemUp["FilesystemUp"]
        CheckExclusions["CheckExclusions"]
        CheckIncludes["CheckIncludes"]
        StopAt["StopAtWorkspaceRoot"]
        NearestRootFunction["NearestRoot"]
        StrictNearestRootFunction["StrictNearestRoot"]
    end

    File --> FilesystemUp
    FilesystemUp --> CheckExclusions
    CheckExclusions --> CheckIncludes
    CheckIncludes --> StopAt
    CheckIncludes --> NearestRootFunction
    CheckIncludes --> StrictNearestRootFunction
```
Sources: [packages/web/src/content/docs/lsp.mdx:14-49]()

### Auto-Download and Installation Logic

Several LSP servers support automatic downloading and installation when the user does not have them locally. All downloads respect the `disableLspDownload` feature flag configured via `OPENCODE_DISABLE_LSP_DOWNLOAD`.

Sources: [packages/web/src/content/docs/lsp.mdx:53-55]()

---

## LSP Client Communication

The client manages a JSON-RPC connection with the spawned LSP process to interact with it according to the Language Server Protocol.

### Client Initialization Lifecycle

```mermaid
sequenceDiagram
    participant LSPService as "LSPService"
    participant LSPClient as "LSPClient"
    participant ServerProc as "ServerProcess"

    LSPService->>ServerProc: "Determine root and spawn"
    ServerProc-->>LSPService: "Return ChildProcess handle"
    LSPService->>LSPClient: "Create JSON-RPC client connection"
    LSPClient->>ServerProc: "Send initialize request"
    ServerProc-->>LSPClient: "Respond with capabilities"
    LSPClient->>ServerProc: "Send initialized notification"
```
Sources: [packages/web/src/content/docs/lsp.mdx:60-65]()

### Diagnostics Handling

Diagnostics are key feedback items for the AI agent. LSP servers send diagnostics via `textDocument/publishDiagnostics` notifications and on-demand requests. OpenCode maintains `pushDiagnostics` and `pullDiagnostics` maps, deduplicating them before emitting to subscribers.

Sources: [packages/web/src/content/docs/lsp.mdx:6-6]()

---

## Code Formatting System

OpenCode supports automatic code formatting by invoking language-specific formatters on files after writes or edits.

Sources: [packages/web/src/content/docs/formatters.mdx:6-6]()

### Formatter Registry & Built-in Formatters

Formatters implement the `Formatter.Info` interface. Below is a summary of built-in formatters:

| Formatter | Extensions | Requirements |
|---|---|---|
| air | .R | `air` command available |
| biome | .js, .jsx, .ts, .tsx, .html, .css, .md, .json, .yaml | `biome.json(c)` config file |
| clang-format | .c, .cpp, .h, .hpp, .ino | `.clang-format` config file |
| cljfmt | .clj, .cljs, .cljc, .edn | `cljfmt` command available |
| dart | .dart | `dart` command available |
| gofmt | .go | `gofmt` command available |
| prettier | .js, .jsx, .ts, .tsx, .html, .css, .md, .json, .yaml | `prettier` dependency in `package.json` |
| rustfmt | .rs | `rustfmt` command available |

Sources: [packages/web/src/content/docs/formatters.mdx:14-40]()

### Formatter Execution Flow

```mermaid
graph TD
    FilePath["FilePath"]
    ExtractExt["ExtractExtension"]
    FormatterLookup["FormatterLookup"]
    RunEnabledCheck["RunEnabledCheck"]
    SpawnProcess["SpawnFormatterProcess"]

    FilePath --> ExtractExt
    ExtractExt --> FormatterLookup
    FormatterLookup --> RunEnabledCheck
    RunEnabledCheck --> SpawnProcess
```
Sources: [packages/web/src/content/docs/formatters.mdx:48-56]()

---

## Configuration

Both LSP servers and formatters are configurable in the main `opencode.json` configuration file.

### LSP Configuration

Set `"lsp": true` to enable all built-in servers, or specify individual configurations via the `lsp` object.

Sources: [packages/web/src/content/docs/lsp.mdx:78-81]()

### Formatter Configuration

Enable and customize formatters through the `formatter` section in `opencode.json`.

Sources: [packages/web/src/content/docs/formatters.mdx:60-65]()

---

## Performance & Stability Considerations

- **Diagnostics Debounce:** Diagnostic updates are debounced (approx. 150ms) to reduce UI flicker.
- **Initialization Timeout:** LSP clients time out the `initialize` request after 45s.
- **Request Timeouts:** Document and workspace diagnostic request timeouts are 5s and 10s.

Sources: [packages/web/src/content/docs/lsp.mdx:68-72]()

---

## Architecture & Code Entity Mapping

### LSP System Mapping

```mermaid
graph TD
    subgraph "LSP_System_Mapping"
        NaturalLSP["NaturalLanguageLSPManagement"]
        ServerInfo["LSPServerInfo"]
        RootDetect["RootDetectionFunctions"]
        SpawnFunc["SpawnServerProcess"]
        ClientCreate["LSPClientCreate"]
        DiagnosticsMaps["DiagnosticMaps"]
    end

    NaturalLSP -->|Defines| ServerInfo
    ServerInfo -->|Uses| RootDetect
    ServerInfo --> SpawnFunc
    SpawnFunc --> ClientCreate
    ClientCreate --> DiagnosticsMaps
```
Sources: [packages/web/src/content/docs/lsp.mdx:1-81]()

### Formatter System Mapping

```mermaid
graph TD
    subgraph "Formatter_System_Mapping"
        NaturalFormatter["NaturalLanguageFormatterExecution"]
        FormatterInfo["FormatterInfo"]
        EnabledPredicate["EnabledPredicate"]
        ExecCmd["FormatterCommandExecution"]
        FormatService["FormatService"]
    end

    NaturalFormatter --> FormatterInfo
    FormatterInfo --> EnabledPredicate
    EnabledPredicate --> ExecCmd
    FormatService --> FormatterInfo
```
Sources: [packages/web/src/content/docs/formatters.mdx:1-65]()

---

# Page: Build, Release & Quality

# Build, Release & Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/release/import-certificate.sh](.github/release/import-certificate.sh)
- [.github/release/plan-release.sh](.github/release/plan-release.sh)
- [.github/release/publish-desktop.sh](.github/release/publish-desktop.sh)
- [.github/release/publish-discord.sh](.github/release/publish-discord.sh)
- [.github/release/publish-process-daemon.sh](.github/release/publish-process-daemon.sh)
- [.github/release/sign-desktop-macos.sh](.github/release/sign-desktop-macos.sh)
- [.github/release/tag-release.sh](.github/release/tag-release.sh)
- [.github/release/with-secrets.sh](.github/release/with-secrets.sh)
- [.github/workflows/release-process-daemon.yml](.github/workflows/release-process-daemon.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.opencode/skills/app-e2e-tests/SKILL.md](.opencode/skills/app-e2e-tests/SKILL.md)
- [.opencode/skills/component-tests/SKILL.md](.opencode/skills/component-tests/SKILL.md)
- [.opencode/skills/tui-tests/SKILL.md](.opencode/skills/tui-tests/SKILL.md)
- [.opencode/skills/unit-tests/SKILL.md](.opencode/skills/unit-tests/SKILL.md)
- [packages/cli/src/commands/handlers/debug/config.ts](packages/cli/src/commands/handlers/debug/config.ts)
- [packages/cli/src/commands/handlers/debug/redact.ts](packages/cli/src/commands/handlers/debug/redact.ts)
- [packages/cli/src/commands/handlers/plugin/inventory.ts](packages/cli/src/commands/handlers/plugin/inventory.ts)
- [packages/cli/src/commands/handlers/plugin/list.ts](packages/cli/src/commands/handlers/plugin/list.ts)
- [packages/cli/src/commands/handlers/plugin/remove.ts](packages/cli/src/commands/handlers/plugin/remove.ts)
- [packages/cli/test/debug-config.test.ts](packages/cli/test/debug-config.test.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/core/test/lib/clock.ts](packages/core/test/lib/clock.ts)
- [packages/gui-plugins/src/updater/machine.test.ts](packages/gui-plugins/src/updater/machine.test.ts)
- [packages/gui-plugins/src/updater/machine.ts](packages/gui-plugins/src/updater/machine.ts)
- [packages/gui-plugins/src/updater/main.ts](packages/gui-plugins/src/updater/main.ts)
- [turbo.json](turbo.json)

</details>



This page provides a high-level overview of OpenCode's build tooling, release pipeline, and testing infrastructure. OpenCode features a robust multi-platform build system, CI/CD pipelines orchestrated via GitHub Actions and Turborepo, and a multi-channel distribution strategy that publishes standalone binaries, desktop apps, and packages across multiple distribution vectors [.github/workflows/release.yml:1-35](), [turbo.json:1-68]().

For deep technical details, see the child pages:
- [Release Pipeline & Distribution](#9.1) — release.yml workflow, version/changelog scripts, multi-platform binary builds and signing, update artifacts on R2, npm/Docker/Homebrew/winget publishing, install script, auto-updater.
- [Nix Builds](#9.2) — flake.nix outputs, node_modules fixed-output derivation and nix/hashes.json, opencode/desktop/electron derivations, nix-eval and nix-hashes workflows.
- [Testing & QA Infrastructure](#9.3) — Turbo pipelines and test workflows, bun test suites in core/cli/server/ai, http-recorder cassettes and recorded tests, Playwright e2e/component/performance suites, TUI snapshot tests, packages/stories, mock server, packages/simulation harness.

---

## Overview of Build and Quality Infrastructure

The OpenCode monorepo relies on **Bun workspaces** combined with **Turborepo** (`turbo.json`) to orchestrate builds, tests, and caching for its large set of interdependent packages. This setup allows incremental builds, transit hashing, and parallelism to optimize CI runs [turbo.json:1-68]().

Continuous Integration (CI) is implemented with GitHub Actions workflows that validate every pull request and push event with automated unit, integration, and end-to-end tests [.github/workflows/release.yml:84-100]().

```mermaid
graph TB
    subgraph "Development & CI"
        gitPush["Git Push / PR"] --> testWorkflow[".github/workflows/release.yml"]
        testWorkflow --> turboRun["Turborepo pipeline (turbo.json)"]
        turboRun --> unitTests["Bun Unit & Integration Tests (core, cli, server, ai)"]
        turboRun --> e2eTests["Playwright E2E & Component Tests"]
        turboRun --> snapshotTests["TUI snapshot tests & Storybook"]
    end

    subgraph "Release Pipeline"
        releaseTrigger[".github/workflows/release.yml"] --> planJob["plan step (.github/release/plan-release.sh)"]
        planJob --> tagJob["Tag and Release Steps"]
        tagJob --> buildCLI["CLI Binary Builds (Bun Compile)"]
        buildCLI --> signBinaries["Signing Binaries"]
        signBinaries --> publishChannels["Publishing: npm, R2, Homebrew, Docker"]
    end

    testWorkflow -.-> releaseTrigger
```
Sources: [.github/workflows/release.yml:1-100](), [turbo.json:1-68](), [.github/release/plan-release.sh:1-25]()

---

## Release Pipeline and Distribution

OpenCode's release process is governed by GitHub Actions workflows such as `.github/workflows/release.yml` and `.github/workflows/release-process-daemon.yml` [.github/workflows/release.yml:1-35](), [.github/workflows/release-process-daemon.yml:1-20](). It is triggered by push events to key branches or manually through workflow dispatch with version bump inputs [.github/workflows/release.yml:17-37]().

Key stages of this pipeline include:
- **Version bump determination and changelog generation** via plan scripts, which coordinate release channels and tags [.github/release/plan-release.sh:1-25]().
- **Multi-platform CLI binary building** using Bun's compile features, producing binaries for macOS, Linux, and Windows [.github/workflows/release.yml:1-162]().
- **Process daemon release workflows** handling Rust-based PTY binaries across multiple target architectures [.github/workflows/release-process-daemon.yml:68-90]().
- **Publishing to various package managers and artifact stores** using Cloudflare R2 and secure release workers [.github/workflows/release.yml:1-35]().

```mermaid
flowchart LR
    A[".github/workflows/release.yml"] --> B[".github/release/plan-release.sh"]
    B --> C1["models-catalog job"]
    B --> C2["verify gate (check-test.yml)"]
    C2 --> D["Tag and Build Jobs"]
    D --> E["Publish npm packages"]
    D --> F["Publish Docker images"]
    D --> G["Cloudflare R2 Artifacts"]
    G --> H["Update Server & Auto-updater"]
```
Sources: [.github/workflows/release.yml:1-162](), [.github/release/plan-release.sh:1-25](), [.github/workflows/release-process-daemon.yml:1-150]()

---

## Testing and Quality Assurance Infrastructure

The testing infrastructure leverages Turborepo pipelines (`turbo.json`) for efficient task running, caching, and dependency transit hashing across all packages [turbo.json:1-68](). 

This layered testing approach ensures all facets of the software—from low-level Effect core runtimes to interactive user interfaces and process daemons—remain stable and reliable across Linux, macOS, and Windows environments [.github/workflows/release-process-daemon.yml:68-90]().

---

## Bridging Natural Language to Code Entities

To orient readers, here are diagrams connecting natural language concepts in the build, release and QA domains to key code entities and scripts in the repo:

```mermaid
graph TD
    NL_Build["Build System Concepts"] --> BunWorkspaces["Bun Workspaces (package.json)"]
    NL_Build --> Turborepo["Turborepo Pipeline (turbo.json)"]
    NL_Build --> ReleaseWorkflow[".github/workflows/release.yml"]
    NL_Build --> DaemonWorkflow[".github/workflows/release-process-daemon.yml"]

    NL_Release["Release Planning"] --> PlanRelease[".github/release/plan-release.sh"]
    NL_Release --> ReleaseEnv["Release Environment & Secrets (.github/workflows/release.yml)"]

    subgraph "Code Entities"
        ReleaseWorkflow
        DaemonWorkflow
        Turborepo["turbo.json"]
        PlanRelease[".github/release/plan-release.sh"]
    end

    subgraph "Natural Language Concepts"
        NL_Build
        NL_Release
    end
```
Sources: [.github/workflows/release.yml:1-50](), [.github/workflows/release-process-daemon.yml:1-30](), [turbo.json:1-20](), [.github/release/plan-release.sh:1-20]()

```mermaid
graph TD
    NL_Daemon["Process Daemon Build & Test"] --> DaemonBuild[".github/workflows/release-process-daemon.yml"]
    NL_Daemon --> CargoBuild["Cargo Build & Zigbuild (packages/process-daemon)"]
    
    NL_QA["Quality Assurance Pipelines"] --> TurboPipeline["Turborepo Tasks (turbo.json)"]
    NL_QA --> CheckTest["Workflow Gate (.github/workflows/release.yml)"]

    subgraph "Code Entities"
        DaemonBuild[".github/workflows/release-process-daemon.yml"]
        TurboPipeline["turbo.json"]
        CheckTest[".github/workflows/release.yml"]
    end

    subgraph "Natural Language Concepts"
        NL_Daemon
        NL_QA
    end
```
Sources: [.github/workflows/release-process-daemon.yml:68-125](), [turbo.json:35-68](), [.github/workflows/release.yml:90-100]()

---

## Summary

OpenCode's build, release, and quality infrastructure is designed for reliability, multi-platform support, and developer productivity:
- **Build tooling**: Bun + Turborepo (`turbo.json`) for efficient task orchestration, caching, and package management [turbo.json:1-68]().
- **Release pipeline**: Structured semantic versioning, multi-platform binary builds via GitHub workflows, secure code signing, and wide distribution coverage [.github/workflows/release.yml:1-50](), [.github/workflows/release-process-daemon.yml:1-30]().
- **Testing & QA**: Comprehensive test coverage managed through Turborepo pipelines and automated check-test workflows.

For further technical deep-dives, see the related child pages listed above.

---
Sources:
[.github/workflows/release.yml:1-162](),
[turbo.json:1-68](),
[.github/workflows/release-process-daemon.yml:1-150](),
[.github/release/plan-release.sh:1-79]()

---

# Page: Release Pipeline & Distribution

# Release Pipeline & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/release/import-certificate.sh](.github/release/import-certificate.sh)
- [.github/release/plan-release.sh](.github/release/plan-release.sh)
- [.github/release/publish-desktop.sh](.github/release/publish-desktop.sh)
- [.github/release/publish-discord.sh](.github/release/publish-discord.sh)
- [.github/release/publish-process-daemon.sh](.github/release/publish-process-daemon.sh)
- [.github/release/sign-desktop-macos.sh](.github/release/sign-desktop-macos.sh)
- [.github/release/tag-release.sh](.github/release/tag-release.sh)
- [.github/release/with-secrets.sh](.github/release/with-secrets.sh)
- [.github/workflows/release-process-daemon.yml](.github/workflows/release-process-daemon.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [install](install)
- [packages/cli/Dockerfile](packages/cli/Dockerfile)
- [packages/cli/bin/opencode2.cjs](packages/cli/bin/opencode2.cjs)
- [packages/cli/script/postinstall.mjs](packages/cli/script/postinstall.mjs)
- [packages/cli/src/commands/handlers/uninstall.ts](packages/cli/src/commands/handlers/uninstall.ts)
- [packages/cli/src/commands/handlers/upgrade.ts](packages/cli/src/commands/handlers/upgrade.ts)
- [packages/cli/src/heap.ts](packages/cli/src/heap.ts)
- [packages/cli/src/services/retained-image.ts](packages/cli/src/services/retained-image.ts)
- [packages/cli/src/services/updater-action.ts](packages/cli/src/services/updater-action.ts)
- [packages/cli/src/services/updater.test.ts](packages/cli/src/services/updater.test.ts)
- [packages/cli/src/services/updater.ts](packages/cli/src/services/updater.ts)
- [packages/cli/test/fixture/upgrade.ts](packages/cli/test/fixture/upgrade.ts)
- [packages/cli/test/retained-image.test.ts](packages/cli/test/retained-image.test.ts)
- [packages/cli/test/updater-install.test.ts](packages/cli/test/updater-install.test.ts)
- [packages/cli/test/upgrade.test.ts](packages/cli/test/upgrade.test.ts)
- [packages/gui-plugins/src/updater/machine.test.ts](packages/gui-plugins/src/updater/machine.test.ts)
- [packages/gui-plugins/src/updater/machine.ts](packages/gui-plugins/src/updater/machine.ts)
- [packages/gui-plugins/src/updater/main.ts](packages/gui-plugins/src/updater/main.ts)

</details>



The release pipeline and distribution system of OpenCode is a comprehensive CI/CD architecture implemented via GitHub Actions workflows, Bun-based automation scripts, Rust toolchains for process daemons, and an Effect-based client auto-updater runtime. It coordinates semantic versioning, changelog generation, multi-platform native binary compilation, cryptographic signing, artifact publishing to Cloudflare R2, multi-channel packaging (npm, Docker, Homebrew, WinGet, and shell installers), and an integrated client-side auto-updater.

Sources:
[.github/workflows/release.yml:1-162](), [packages/cli/script/build.ts:1-40](), [.github/release/plan-release.sh:1-79]()

---

## 1. Workflow Architecture & Triggers

The core release automation is defined in `[.github/workflows/release.yml]()`. It triggers on pushes to the `beta` branch, periodic cron schedules, or manual `workflow_dispatch` events accepting semantic versioning inputs (`bump` and `version`) and reviewed release notes `[.github/workflows/release.yml:17-37]`.

Security boundaries separate build jobs (which run repository code without environment secrets or ID tokens) from signing and publishing jobs (which check out only `.github/release/` and treat binaries as static data) `[.github/workflows/release.yml:4-15]`. Publishing jobs assume an AWS IAM role (`arn:aws:iam::604439173067:role/github/opencode-release`) via GitHub OIDC `[.github/workflows/release.yml:8-10]`.

```mermaid
graph TD
    subgraph TriggerLayer["Trigger & Planning Space"]
        T1["PushRef[\"refs/heads/beta\"]"]
        T2["WorkflowDispatch[\"inputs: bump, version\"]"]
        T1 & T2 --> PlanReleaseSh["planReleaseSh[.github/release/plan-release.sh:1-80]"]
    end

    subgraph SecurityGate["Security Gate & Verification"]
        PlanReleaseSh --> TagReleaseSh["tagReleaseSh[.github/release/tag-release.sh]"]
        TagReleaseSh --> VerifyGate["verifyGate[.github/workflows/check-test.yml]"]
    end

    subgraph BuildAndPublish["Execution & Distribution"]
        VerifyGate --> BuildCli["buildCli[packages/cli/script/build.ts]"]
        VerifyGate --> BuildDesktop["buildDesktop[packages/desktop/electron-builder.config.ts]"]
        BuildCli & BuildDesktop --> PublishCli["publishCli[.github/release/publish-desktop.sh]"]
    end
```

Sources:
[.github/workflows/release.yml:1-130](), [.github/release/plan-release.sh:1-79](), [.github/CODEOWNERS:1-3]()

---

## 2. Versioning, Changelog & Tag Automation

Version planning is driven by `[.github/release/plan-release.sh]()`, which evaluates GitHub event contexts and dispatch parameters to determine the release channel (`dev`, `beta`, `latest`, or `pr`) and npm dist-tags `[.github/release/plan-release.sh:15-68]`. 

Stable releases (`latest`) enforce strict actor validation, ensuring only authorized GitHub logins (such as `thdxr`, `Hona`, and `rekram1-node`) can initiate a stable deployment, and require explicit release notes `[.github/release/plan-release.sh:23-33]`.

Sources:
[.github/release/plan-release.sh:1-79]()

---

## 3. Multi-Platform Binary Builds, Process Daemon & Signing

Binary compilation targets multiple operating systems and architectures using Bun and Rust toolchains. The process daemon release workflow `[.github/workflows/release-process-daemon.yml]()` builds the persistent PTY backend (`opencode-pty`) across `x86_64` and `aarch64` targets for Linux (GNU/musl) and macOS, ensuring protocol version alignment before packaging `[.github/workflows/release-process-daemon.yml:33-153]`.

Sources:
[.github/workflows/release-process-daemon.yml:1-153](), [packages/cli/script/build.ts:1-40]()

---

## 4. Artifact Distribution & R2 Uploads

Compiled CLI binaries, Node.js SEA executables, and Electron desktop application bundles are packaged into compressed archives (`.tar.gz` and `.zip`). These artifacts are uploaded to Cloudflare R2 storage via authenticated upload actions using short-lived tokens minted by release IAM roles rather than long-lived secrets `[.github/workflows/release.yml:11-12]`.

Sources:
[.github/workflows/release.yml:1-162]()

---

## 5. Registry Publishing: npm, Docker, Homebrew & WinGet

Verified artifacts are distributed across multiple package registries:
- **npm**: Publishes `@opencode/cli` alongside platform-specific optional binaries `[.github/workflows/release.yml:1-162]()`.
- **Docker**: Publishes multi-architecture container images to `ghcr.io/anomalyco/opencode` `[.github/workflows/release.yml:1-162]()`.
- **Homebrew & WinGet**: Updates formula manifests and package manifests for `Anomaly.OpenCode` `[packages/cli/src/services/updater.ts:51-72]()`.

Sources:
[.github/workflows/release.yml:1-162](), [packages/cli/src/services/updater.ts:51-72]()

---

## 6. Installer & Auto-Updater Runtime

Client-side installation is handled by the shell script `[install]()`, which detects the host OS, architecture, musl/libc linkage, and CPU feature flags (such as AVX2 support) to select the correct binary variant `[install:80-172]`.

Within the CLI runtime, the `Updater` service (`[packages/cli/src/services/updater.ts]()`) and associated action logic (`[packages/cli/src/services/updater-action.ts]()`) manage update checks, policy evaluation (`disable`, `notify`, `auto`), and upgrade executions (`[packages/cli/src/commands/handlers/upgrade.ts]()`).

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space: packages/cli/src/services/"]
        UpgradeHandler["upgrade.ts[Runtime.handler(Commands.commands.upgrade)]"] --> UpdaterService["updater.ts[Service Context Updater.Service]"]
        UpdaterService --> DecodePolicy["updater.ts[decodePolicy(text: string)]"]
        UpdaterService --> ActionLogic["updater-action.ts[action(current, latest, policy)]"]
        ActionLogic --> ParseVersion["updater-action.ts[parseReleaseVersion(input)]"]
        UpdaterService --> RaiseError["updater.ts[UpgradeError class]"]
    end

    subgraph ShellSpace["Shell Distribution"]
        InstallScript["install[shell installer script]"] --> DetectTarget["Detect OS, Arch, Musl, AVX2"]
    end

    ShellSpace --> CodeEntitySpace : "Bootstraps & Upgrades CLI"
```

The `decodePolicy` function reads user configurations via `jsonc-parser` to determine update behaviors (`[packages/cli/src/services/updater.ts:130-142]()`), while `action` calculates whether an upgrade is required based on strict semantic version parsing (`[packages/cli/src/services/updater-action.ts:8-14]()`).

Sources:
[install:1-208](), [packages/cli/src/services/updater.ts:111-142](), [packages/cli/src/services/updater-action.ts:1-48](), [packages/cli/src/commands/handlers/upgrade.ts:1-50]()

---

# Summary

OpenCode's release pipeline unifies GitHub Actions security boundaries, automated semantic versioning, LLM-driven release notes, and multi-channel distribution across R2, npm, Docker, and native package managers. Client-side lifecycle management is enforced through the shell installer script and the Effect-powered `Updater` service.

---

# Page: Nix Builds

# Nix Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [nix/desktop.nix](nix/desktop.nix)
- [nix/electron.nix](nix/electron.nix)
- [nix/hashes.json](nix/hashes.json)
- [nix/node_modules.nix](nix/node_modules.nix)
- [nix/opencode.nix](nix/opencode.nix)

</details>



This document details the Nix-based build infrastructure for OpenCode, providing fully reproducible builds, deterministic development shells, multi-architecture packaging for the CLI (`opencode`), and the desktop application (`opencode-desktop`). It covers the flake outputs, fixed-output derivations for `node_modules`, electron derivations, and the related CI workflows.

---

## 1. Flake Architecture & Outputs (`flake.nix`)

The entry point for the Nix build system is `flake.nix`. It defines the input dependencies, supported systems matrix, overlays, development shells, and packages using structured output attributes [flake.nix:1-72]().

### Flake Outputs and Code Entities

```mermaid
graph TB
    subgraph "Flake Definition [flake.nix]"
        inputs["inputs: nixpkgs [flake.nix:4-6]"]
        systems["systems: aarch64-linux, x86_64-linux, aarch64-darwin [flake.nix:11-15]"]
    end

    subgraph "Outputs [flake.nix:19-71]"
        devShells["devShells.default [flake.nix:20-30]"]
        overlays["overlays.default [flake.nix:32-48]"]
        packages["packages [flake.nix:50-70]"]
    end

    subgraph "Package Derivations"
        node_modules["nix/node_modules.nix [flake.nix:53-55]"]
        opencode["nix/opencode.nix [flake.nix:59-61]"]
        desktop["nix/desktop.nix [flake.nix:62-64]"]
        updater["node_modules_updater (fixed-output) [flake.nix:66-68]"]
    end

    inputs --> devShells
    inputs --> overlays
    inputs --> packages
    overlays --> opencode
    overlays --> desktop
    packages --> node_modules
    packages --> opencode
    packages --> desktop
    packages --> updater
```

- **Supported Systems**: The flake targets three primary platforms: `aarch64-linux`, `x86_64-linux`, and `aarch64-darwin` [flake.nix:11-15]().
- **Development Shells**: Provide consistent environments with essentials like `bun`, `nodejs`, `pkg-config`, `openssl`, and `git` [flake.nix:20-29]().
- **Overlays**: Allow injecting custom package definitions (`opencode`, `opencode-desktop`) that leverage the node_modules derivation [flake.nix:32-48]().
- **Packages**: Expose multiple derivations per system, notably `opencode`, `opencode-desktop`, `default` (alias to `opencode`), and a fixed-output derivation `node_modules_updater` to compute hashes [flake.nix:50-70]().

Sources:
[flake.nix:1-72]()

---

## 2. Node Modules Fixed-Output Derivation and Hashing

OpenCode manages Node.js dependencies via Bun within a fixed-output derivation (FOD), ensuring deterministic builds despite Bun's native installs being non-byte-identical across platforms [nix/node_modules.nix:21-87](). This mechanism relies on a SHA-256 hash store `nix/hashes.json` to fix output verification.

### Data Flow: Node Modules Fixed-Output Derivation

```mermaid
graph LR
    subgraph "Hash Storage"
        hashes["nix/hashes.json (Platform keyed hashes) [nix/hashes.json:1-7]"]
    end

    subgraph "Node Modules Derivation [nix/node_modules.nix]"
        platform["Host Platform (stdenvNoCC.hostPlatform.system) [nix/node_modules.nix:6-11]"]
        hash_lookup["Read Hash from hashes.json [nix/node_modules.nix:6-11]"]
        source_filter["Filter sources for build input (packages/, services/, bun.lock, package.json, patches) [nix/node_modules.nix:25-38]"]
        bun_install["Run bun install with --cpu/--os --frozen-lockfile --ignore-scripts [nix/node_modules.nix:50-63]"]
        normalization["Run canonicalize-node-modules.ts & normalize-bun-binaries.ts [nix/node_modules.nix:64]"]
        final_output["Fixed output with verified outputHash [nix/node_modules.nix:76-80]"]
    end

    platform --> hash_lookup
    hashes --> hash_lookup
    source_filter --> bun_install
    bun_install --> normalization --> final_output
    hash_lookup --> final_output
```

- **Platform-Specific Hash Lookup**: Uses the current system platform to read the stored SHA-256 hash from `nix/hashes.json` for the fixed-output derivation [nix/node_modules.nix:6-11]().
- **Source Fileset**: Restricts the derivation's inputs to necessary project directories (`packages`, `services`), lockfiles, patches, and base manifests to ensure reproducibility [nix/node_modules.nix:25-38]().
- **Bun Installation**: Invokes `bun install` with explicit CPU and OS parameters matching the platform, disabling script execution and progress output for deterministic output [nix/node_modules.nix:50-63]().
- **Output Normalization**: Runs custom scripts to canonicalize the `node_modules` tree and normalize Bun binary hashes, enforcing byte-identical outputs across machines and builds [nix/node_modules.nix:64-66]().
- **Fixed Output Hashing**: The derivation verifies the output against the stored hash, ensuring immutability and enforcing rebuilds when hashes change [nix/node_modules.nix:76-80]().

Sources:
[nix/hashes.json:1-7]()
[nix/node_modules.nix:1-87]()

---

## 3. CLI Derivation: `opencode` Package Build (`nix/opencode.nix`)

The CLI is built by `nix/opencode.nix`, which depends on the pinned `node_modules` derivation. The build compiles the main binary, patches shebangs, manages environment variables, and installs shell completions [nix/opencode.nix:17-133]().

### Build Pipeline

```mermaid
graph TD
    Configure["Configure Phase\n- Copy node_modules\n- patchShebangs [nix/opencode.nix:38-46]"] --> Build["Build Phase\n- bun build script\n[nix/opencode.nix:54-61]"]
    Build --> Install["Install Phase\n- Install binary to $out/bin/opencode\n- wrapProgram with ripgrep, sysctl, wayland\n[nix/opencode.nix:63-85]"]
    Install --> Completion["Post-Install\n- Generate & install shell completions (bash, zsh, fish)\n[nix/opencode.nix:87-112]"]
```

- **Copy & Patch**: Node modules from the fixed-output derivation are copied into the build context. The shebangs of Node.js binaries are patched for nix compatibility [nix/opencode.nix:41-44]().
- **Bun Build**: Executes the build script `./script/build.ts` which bundles the CLI into a single executable JavaScript file [nix/opencode.nix:58]().
- **Wrapping**: The resulting binary is wrapped with required dependencies including `ripgrep` and platform-specific tools (`sysctl` on Darwin, Wayland on Linux) by modifying the runtime environment variables [nix/opencode.nix:69-80]().
- **Shell Completion**: The binary is invoked with `--completions` flags to generate shell completions for bash, zsh, and fish. Additionally, a secondary binary alias `opencode2` is installed with related completions [nix/opencode.nix:87-112]().

### Environment Configuration

- Sets `OPENCODE_DISABLE_MODELS_FETCH=true` to disable model fetching during build [nix/opencode.nix:49]().
- Embeds the `MODELS_DEV_API_JSON` path from the `models-dev` package [nix/opencode.nix:48]().
- Limits Node.js old space size to 4GB via `NODE_OPTIONS` [nix/opencode.nix:53]().

Sources:
[nix/opencode.nix:1-133]()

---

## 4. Desktop & Electron Derivations (`nix/desktop.nix` and `nix/electron.nix`)

The desktop application (`opencode-desktop`) is built on top of Electron, integrating the CLI binary and packaging it for target platforms via Electron Builder [nix/desktop.nix:1-168](), [nix/electron.nix:1-10]().

### Electron Version Resolution & Prebuilt Binary

```mermaid
graph TD
    pkgJson["Read devDependencies.electron from packages/desktop/package.json [nix/desktop.nix:16-20]"] --> electronPin["electronPin"]
    electronPin --> major["Extract Electron major version (lib.versions.major) [nix/electron.nix:8]"]
    major --> pkgsElectron["Look up pkgs.electron_${major}-bin or throw error [nix/electron.nix:10]"]
```

- Reads the Electron version pin from `packages/desktop/package.json` [nix/desktop.nix:16-20]().
- Uses the Electron major version to select the matching prebuilt binary from nixpkgs [nix/electron.nix:8-10]().
- Throws an error if no build of that Electron major version exists in nixpkgs [nix/electron.nix:10]().

### Desktop Derivation Architecture

```mermaid
graph TB
    subgraph Desktop Derivation [nix/desktop.nix]
        cli["Include opencode binary and node_modules [nix/desktop.nix:25-29]"]
        electronDist["Copy electron dist to $HOME/.electron-dist [nix/desktop.nix:85-86]"]
        buildPhase["Electron build phase:\n- Build CLI distribution\n- Run bun build\n- Run electron-builder\n[nix/desktop.nix:93-117]"]
        installPhase["Install phase:\n- macOS: move .app bundle and make wrapper\n- Linux: copy unpacked resources, icons, make wrapper\n[nix/desktop.nix:121-147]"]
    end

    pkgsElectron["Prebuilt electron binary (nix/electron.nix)"] --> electronDist
    electronDist --> buildPhase
    cli --> buildPhase
    buildPhase --> installPhase
```

- **Inputs**: Passes in the `opencode` CLI binary, the normalized `node_modules`, and patches [nix/desktop.nix:25-29]().
- **Electron Distribution**: Copies the prebuilt Electron runtime to `$HOME/.electron-dist` for packaging [nix/desktop.nix:85-86]().
- **Build Phase**:
  - Copies the CLI distribution to a temporary directory with expected layout, including version embedding [nix/desktop.nix:98-108]().
  - Runs the desktop `bun run build` to compile renderer/main JavaScript bundles [nix/desktop.nix:110]().
  - Invokes `electron-builder` with custom config, disabling automatic macOS signing (`--config.mac.identity=null`) [nix/desktop.nix:111-114]().
- **Install Phase**:
  - macOS builds move the `.app` bundle to install path and wrap the executable [nix/desktop.nix:121-126]().
  - Linux builds copy resources and icons to standard XDG locations and wrap the `electron` binary with environment variables for Wayland support [nix/desktop.nix:127-146]().

### Environment & Wrapping Details

- Sets `ELECTRON_SKIP_BINARY_DOWNLOAD = 1` to prevent electron-builder from downloading Electron itself [nix/desktop.nix:64]().
- Wraps the `opencode-desktop` executable with an environment variable `ELECTRON_FORCE_IS_PACKAGED=1` [nix/desktop.nix:144]().
- For Linux, enables Wayland support flags conditionally [nix/desktop.nix:145-146]():

  ```bash
  --add-flags "'${NIXOS_OZONE_WL:+${WAYLAND_DISPLAY:+--ozone-platform-hint=auto --enable-features=WaylandWindowDecorations --enable-wayland-ime=true}}"
  ```

### Desktop Metadata

- Installs desktop entry files (`ai.opencode.desktop`) with icons at various resolutions and metadata for Linux desktop integration [nix/desktop.nix:53-61, 130-141]().

Sources:
[nix/desktop.nix:1-168]()
[nix/electron.nix:1-10]()

---

## 5. Workflows: `nix-eval` and `nix-hashes`

To maintain and verify the Nix builds, key CI or development workflows operate around evaluation and hash maintenance.

- **`nix-eval`**: Evaluates flake metadata, output structures, packages, and development shells across target systems. Failures block integration.
- **`nix-hashes`**: Computes fixed-output derivation hashes for `node_modules` across platforms (`x86_64-linux`, `aarch64-linux`, `aarch64-darwin`) using `node_modules_updater` with `fakeHash` overrides to auto-update `nix/hashes.json` [flake.nix:66-68](), [nix/hashes.json:1-7]().

Sources:
[nix/hashes.json:1-7]()
[nix/node_modules.nix:1-87]()
[flake.nix:1-72]()

---

# Summary Diagram Bridging Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Nix Build System"
        FlakeNix["flake.nix"]
        NodeModulesDerivation["node_modules.nix (FOD)"]
        NixHashes["nix/hashes.json"]
        OpencodeDerivation["opencode.nix (CLI build)"]
        DesktopDerivation["desktop.nix (Electron app)"]
    end

    subgraph "CI Workflows"
        NixEval["nix-eval workflow"]
        NixHashesWorkflow["nix-hashes workflow"]
    end

    FlakeNix --> NodeModulesDerivation
    NixHashes --> NodeModulesDerivation
    NodeModulesDerivation --> OpencodeDerivation
    OpencodeDerivation --> DesktopDerivation

    NixEval --> FlakeNix
    NixHashesWorkflow --> NodeModulesDerivation
    NixHashesWorkflow --> NixHashes
```

This diagram highlights the flow of inputs, outputs, and interactions among core Nix build components and automation routines.

Sources:
[flake.nix:1-72]()
[nix/node_modules.nix:1-87]()
[nix/hashes.json:1-7]()
[nix/opencode.nix:1-133]()
[nix/desktop.nix:1-168]()

---

# Page: Testing & QA Infrastructure

# Testing & QA Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.opencode/skills/app-e2e-tests/SKILL.md](.opencode/skills/app-e2e-tests/SKILL.md)
- [.opencode/skills/component-tests/SKILL.md](.opencode/skills/component-tests/SKILL.md)
- [.opencode/skills/tui-tests/SKILL.md](.opencode/skills/tui-tests/SKILL.md)
- [.opencode/skills/unit-tests/SKILL.md](.opencode/skills/unit-tests/SKILL.md)
- [packages/app/README.md](packages/app/README.md)
- [packages/app/e2e/regression/multi-server.spec.ts](packages/app/e2e/regression/multi-server.spec.ts)
- [packages/app/e2e/regression/settings.spec.ts](packages/app/e2e/regression/settings.spec.ts)
- [packages/app/e2e/regression/tabs.spec.ts](packages/app/e2e/regression/tabs.spec.ts)
- [packages/app/e2e/utils/mock-api.ts](packages/app/e2e/utils/mock-api.ts)
- [packages/app/e2e/utils/mock-server.ts](packages/app/e2e/utils/mock-server.ts)
- [packages/app/playwright.config.ts](packages/app/playwright.config.ts)
- [packages/app/src/runtime/i18n/en.ts](packages/app/src/runtime/i18n/en.ts)
- [packages/app/src/settings/experimental/experimental.tsx](packages/app/src/settings/experimental/experimental.tsx)
- [packages/app/src/settings/general/general.tsx](packages/app/src/settings/general/general.tsx)
- [packages/app/src/settings/model.test.ts](packages/app/src/settings/model.test.ts)
- [packages/app/src/settings/model.tsx](packages/app/src/settings/model.tsx)
- [packages/app/src/settings/search-catalog.ts](packages/app/src/settings/search-catalog.ts)
- [packages/app/src/settings/search-index.ts](packages/app/src/settings/search-index.ts)
- [packages/app/src/settings/search-results.test.ts](packages/app/src/settings/search-results.test.ts)
- [packages/app/src/settings/search-results.ts](packages/app/src/settings/search-results.ts)
- [packages/app/src/shell/shell.tsx](packages/app/src/shell/shell.tsx)
- [packages/app/src/shell/titlebar/inbox-model.ts](packages/app/src/shell/titlebar/inbox-model.ts)
- [packages/app/src/shell/titlebar/inbox.tsx](packages/app/src/shell/titlebar/inbox.tsx)
- [packages/app/src/shell/titlebar/project-session-row.tsx](packages/app/src/shell/titlebar/project-session-row.tsx)
- [packages/app/src/shell/titlebar/sidebar-customized.tsx](packages/app/src/shell/titlebar/sidebar-customized.tsx)
- [packages/app/src/shell/titlebar/sidebar-organized.tsx](packages/app/src/shell/titlebar/sidebar-organized.tsx)
- [packages/app/src/shell/titlebar/tab-nav.css](packages/app/src/shell/titlebar/tab-nav.css)
- [packages/app/src/shell/titlebar/tab-nav.tsx](packages/app/src/shell/titlebar/tab-nav.tsx)
- [packages/app/src/shell/titlebar/tab-strip.tsx](packages/app/src/shell/titlebar/tab-strip.tsx)
- [packages/app/src/shell/titlebar/titlebar.tsx](packages/app/src/shell/titlebar/titlebar.tsx)
- [packages/app/test-browser/playwright-config.test.ts](packages/app/test-browser/playwright-config.test.ts)
- [packages/cli/src/commands/handlers/debug/config.ts](packages/cli/src/commands/handlers/debug/config.ts)
- [packages/cli/src/commands/handlers/debug/redact.ts](packages/cli/src/commands/handlers/debug/redact.ts)
- [packages/cli/src/commands/handlers/plugin/inventory.ts](packages/cli/src/commands/handlers/plugin/inventory.ts)
- [packages/cli/src/commands/handlers/plugin/list.ts](packages/cli/src/commands/handlers/plugin/list.ts)
- [packages/cli/src/commands/handlers/plugin/remove.ts](packages/cli/src/commands/handlers/plugin/remove.ts)
- [packages/cli/test/debug-config.test.ts](packages/cli/test/debug-config.test.ts)
- [packages/cli/tsconfig.json](packages/cli/tsconfig.json)
- [packages/core/test/lib/clock.ts](packages/core/test/lib/clock.ts)
- [packages/desktop/README.md](packages/desktop/README.md)
- [packages/desktop/perf/startup.bench.ts](packages/desktop/perf/startup.bench.ts)
- [packages/protocol/src/simulation.ts](packages/protocol/src/simulation.ts)
- [packages/session-ui/component-tests/file-media.fixture.tsx](packages/session-ui/component-tests/file-media.fixture.tsx)
- [packages/session-ui/component-tests/file-media.spec.ts](packages/session-ui/component-tests/file-media.spec.ts)
- [packages/session-ui/component-tests/markdown.fixture.tsx](packages/session-ui/component-tests/markdown.fixture.tsx)
- [packages/session-ui/component-tests/markdown.spec.ts](packages/session-ui/component-tests/markdown.spec.ts)
- [packages/session-ui/src/components/file-media-machine.test.ts](packages/session-ui/src/components/file-media-machine.test.ts)
- [packages/session-ui/src/components/file-media-machine.ts](packages/session-ui/src/components/file-media-machine.ts)
- [packages/session-ui/src/components/file-media.tsx](packages/session-ui/src/components/file-media.tsx)
- [packages/session-ui/src/components/markdown-cache-machine.test.ts](packages/session-ui/src/components/markdown-cache-machine.test.ts)
- [packages/session-ui/src/components/markdown-cache-machine.ts](packages/session-ui/src/components/markdown-cache-machine.ts)
- [packages/session-ui/src/components/markdown-cache.tsx](packages/session-ui/src/components/markdown-cache.tsx)
- [packages/session-ui/src/components/markdown-worker.ts](packages/session-ui/src/components/markdown-worker.ts)
- [packages/session-ui/src/components/markdown.css](packages/session-ui/src/components/markdown.css)
- [packages/session-ui/src/components/markdown.tsx](packages/session-ui/src/components/markdown.tsx)
- [packages/session-ui/src/pierre/file-find.ts](packages/session-ui/src/pierre/file-find.ts)
- [packages/simulation/src/backend/index.ts](packages/simulation/src/backend/index.ts)
- [packages/simulation/src/backend/openai.ts](packages/simulation/src/backend/openai.ts)
- [packages/simulation/src/backend/simulated-provider.ts](packages/simulation/src/backend/simulated-provider.ts)
- [packages/simulation/src/frontend/actions.ts](packages/simulation/src/frontend/actions.ts)
- [packages/simulation/src/frontend/renderer.ts](packages/simulation/src/frontend/renderer.ts)
- [packages/simulation/src/frontend/semantics.ts](packages/simulation/src/frontend/semantics.ts)
- [packages/simulation/src/frontend/server.ts](packages/simulation/src/frontend/server.ts)
- [packages/simulation/src/frontend/simulation.ts](packages/simulation/src/frontend/simulation.ts)
- [packages/simulation/src/manifest.ts](packages/simulation/src/manifest.ts)
- [packages/simulation/src/protocol/index.ts](packages/simulation/src/protocol/index.ts)
- [packages/simulation/src/recording.ts](packages/simulation/src/recording.ts)
- [packages/simulation/test/actions.test.ts](packages/simulation/test/actions.test.ts)
- [packages/simulation/test/frontend-server.test.ts](packages/simulation/test/frontend-server.test.ts)
- [packages/simulation/test/openai.test.ts](packages/simulation/test/openai.test.ts)
- [packages/simulation/test/protocol.test.ts](packages/simulation/test/protocol.test.ts)
- [packages/simulation/test/recording.test.ts](packages/simulation/test/recording.test.ts)
- [packages/simulation/test/simulated-provider.test.ts](packages/simulation/test/simulated-provider.test.ts)
- [packages/tui/src/simulation/semantics.ts](packages/tui/src/simulation/semantics.ts)
- [turbo.json](turbo.json)

</details>



This page details the comprehensive testing and Quality Assurance (QA) strategy employed across the OpenCode monorepo. The strategy encompasses various testing methodologies to ensure code reliability and stability, including Turbo pipelines, Bun test suites in core modules, recorded HTTP cassettes for LLM tests, Playwright end-to-end and performance test suites, snapshot tests for the Terminal UI (TUI), Storybook component testing, a mock server for frontend API simulations, and the `packages/simulation` headless control harness for UI automation.

---

## 1. CI Workflows & Turbo Pipelines (`test.yml` & `turbo.json`)

Continuous Integration (CI) uses GitHub Actions configured in `.github/workflows/test.yml` coordinated with the Turborepo task graph in `turbo.json` to optimize test execution.

### Pipeline Structure

- **Affected Packages Detection (`affected` job):** Using the `bun x turbo ls --affected` command, the workflow determines which packages have code changes related to the current branch or PR, limiting test execution scope to only changed packages. Special handling ensures always testing the `app` and `storybook` packages when necessary [.github/workflows/test.yml:24-55]().

- **Unit Testing (`unit` job):** Runs on Linux and Windows runners, executes Bun test suites concurrently via `bun turbo test --affected`, and runs targeted test scripts like service lifecycle smoke tests. The job includes steps to verify package publishing and documentation integrity [.github/workflows/test.yml:56-140]().

- **Build Job (`build` job):** Validates TypeScript builds and compiles critical packages before publishing [.github/workflows/test.yml:141-181]().

- **E2E and UI Tests:** Conditioned on affected package detection results and typically run separately in workflows triggered by the `affected` job output.

### Turbo Tasks & Dependencies

`turbo.json` defines task dependencies so that the CLI, SDK, server, core, and other packages typecheck and test in the correct order. The `test` task depends on `transit`, a no-op transit step that folds dependencies for caching purposes. Some tasks like component tests and desktop tests run with cache disabled to ensure fresh validation [turbo.json:1-57]().

Title: Turbo CI Pipeline Flow
```mermaid
graph TD
    A["GitHubActionTrigger"] --> B["affectedJob"]
    B -->|"Affected app or Storybook changed"| D["TriggerE2EJob"]
    B -->|"Detected affected packages"| C["unitJob"]
    C -->|"run bun turbo test --affected"| E["RunBunTestSuites"]
    C -->|"run service smoke and verify scripts"| F["BuildAndPublishVerifications"]
    D -->|"Playwright test suites"| G["PlaywrightE2EAndPerformance"]
    E -.-> H["packagesCoreTest"]
    E -.-> I["packagesServerTest"]
    E -.-> J["packagesCliTest"]
    E -.-> K["packagesAiTest"]
```

Sources:
* [.github/workflows/test.yml:1-181]()
* [turbo.json:1-57]()

---

## 2. Unit & Integration Testing with Bun (`core`, `cli`, `server`, `ai`)

Each workspace package contains Bun test suites that focus on unit and integration testing. Tests leverage effect-based layers to isolate service dependencies, enabling precise control and mocking.

### Effect-Based Testing

In `core`, tests such as those for Git repository handling (`core/test/git.test.ts`) use the Effect runtime to execute side-effectful operations in a composable manner. Effect’s layering system provides dependency injection, allowing tests to provide mock layers or test-specific configurations.

This pattern ensures test repeatability without side effects leaking across runs and supports complex asynchronous behavior like LLM prompts, session event sourcing, or file watching.

Sources:
* [packages/core/src/filesystem/watcher-binding.ts:1-10]()
* [packages/server/test/process.test.ts:1-10]()
* [packages/cli/test/web-ui.test.ts:1-10]()
* [turbo.json:1-57]()

---

## 3. Recorded LLM Cassettes (`http-recorder`)

To achieve deterministic and free testing of interactions with LLM providers, OpenCode uses the `http-recorder` package to record HTTP request-response pairs ("cassettes"). These are replayed during tests to emulate API calls without external dependency.

This strategy is critical for multi-turn conversations and complex tool-call chains to keep tests fast, stable, and below API usage quotas.

The recorder hooks into HTTP providers like OpenAI, Anthropic, Gemini, and the Zen gateway, intercepting upstream calls and caching results.

Sources:
* [.github/workflows/test.yml:1-181]()

---

## 4. Mock Server & API Fixtures (`packages/app/e2e/utils/mock-server.ts`)

Frontend end-to-end and integration tests launch an Effect-based mock HTTP server defined primarily in `packages/app/e2e/utils/mock-server.ts` with helper routes and error conditions from `mock-api.ts`.

### MockServerConfig and Behavior

`MockServerConfig` specifies fixtures for sessions, projects, permissions, and providers [packages/app/e2e/utils/mock-server.ts:49-128](). It offers hooks for simulating mutations like session creation, MCP actions, OAuth flows, and shell outputs. This declarative mock server mirrors server API structures, enabling fast, reliable frontend testing without backend dependencies.

Title: Mock Server Request Flow
```mermaid
graph TD
  PT["PlaywrightTestHarness"] --> MS["MockServerConfig"]
  MS --> MA["MockApiHttpApiGroup"]
  MA -->|GET /api/session| SE["MockSessionsFixture"]
  MA -->|POST /api/session/:id/prompt| LL["MockLLMResponseGenerator"]
  MA -->|GET /api/event| SSE["SSETransport"]
  SSE --> U["SolidJSFrontendApplication"]
```

Sources:
* [packages/app/e2e/utils/mock-server.ts:1-128]()
* [packages/app/e2e/utils/mock-api.ts:1-19]()

---

## 5. Playwright E2E, Component & Performance Suites (`packages/app/playwright.config.ts`)

End-to-end (E2E) browser tests and component tests use Playwright to automate the SolidJS frontend, covering user flows, regressions, settings validations [packages/app/e2e/regression/settings.spec.ts:1-164](), tab management [packages/app/e2e/regression/tabs.spec.ts:1-120](), and markdown component behavior [packages/session-ui/component-tests/markdown.spec.ts:1-155]().

### Playwright Configuration

- The Playwright config file sets the test directory, timeout limits, and retry policies.
- It configures a web server to either reuse an existing deployment or run a local development/build server.
- Environment variables inject test fixture flags and server addresses to control behavior.
- Supports Chromium projects including touch-scroll specialized test runs.
- Integrates with CI to collect video recordings on retry failures and HTML reports [packages/app/playwright.config.ts:1-85]().

Sources:
* [packages/app/playwright.config.ts:1-85]()
* [packages/app/e2e/regression/settings.spec.ts:1-164]()
* [packages/app/e2e/regression/tabs.spec.ts:1-120]()
* [packages/session-ui/component-tests/markdown.spec.ts:1-155]()

---

## 6. TUI Snapshot Tests (`packages/tui`)

Terminal UI components are validated through snapshot tests rendering SolidJS components into virtual terminal buffers (ANSI output). These tests ensure UI consistency for inline tools, dialogs, and status badges.

One key test suite (`inline-tool-wrap-snapshot.test.tsx`) asserts correct terminal rendering for wrapping, partial failures, reminder alignments, and status indicators [packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx:1-209]().

Sources:
* [packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx:1-209]()

---

## 7. Simulation Harness (`packages/simulation`)

The `packages/simulation` package provides a headless control harness and websocket server that can drive UI rendering and input simulation for TUI applications. This enables programmatic testing and snapshotting of terminal UI states.

### Harness API and Workflow

- The `createHarness` API wraps a `CliRenderer` instance, exposing mock keyboard/mouse inputs, resize utilities, and rendering methods [packages/simulation/src/frontend/actions.ts:77-96]().
- The harness provides access to snapshot semantic nodes of UI elements for deep comparison [packages/simulation/src/frontend/actions.ts:130-147]().
- UI events like typing, clicking, focus, and arrow keys can be synthesized [packages/simulation/src/frontend/actions.ts:153-171]().

Title: Simulation Harness Architecture
```mermaid
graph TD
  A["SimulationE2ETest"] --> B["SimulationRenderer"]
  B --> C["createHarness"]
  C --> D["executeUIactions"]
  C --> E["snapshotSemanticTree"]
  D --> F["MockInputAndMockMouseInterfaces"]
  E --> G["SemanticNodesAndUITree"]
```

Sources:
* [packages/simulation/src/frontend/actions.ts:1-177]()
* [packages/simulation/test/actions.test.ts:1-10]()
* [packages/simulation/src/frontend/renderer.ts:1-10]()
* [packages/simulation/src/protocol/index.ts:1-10]()
* [packages/simulation/src/frontend/server.ts:1-10]()
* [packages/simulation/test/protocol.test.ts:1-10]()
* [packages/simulation/test/simulated-provider.test.ts:1-10]()
* [packages/simulation/test/frontend-server.test.ts:1-10]()
* [packages/simulation/src/backend/simulated-provider.ts:1-10]()
* [packages/simulation/src/backend/openai.ts:1-10]()
* [packages/simulation/src/manifest.ts:1-10]()
* [packages/simulation/src/frontend/simulation.ts:1-10]()
* [packages/simulation/test/recording.test.ts:1-10]()

---

## 8. Storybook & Component QA

UI components and dialogs across `packages/ui` and `packages/session-ui` are developed with Storybook, enabling isolated visual validation and interaction testing.

Component tests (such as markdown component tests in `packages/session-ui/component-tests/markdown.spec.ts`) assert keyboard interaction, state transitions, accessibility through ARIA annotations, styling across themes, and responsiveness [packages/session-ui/component-tests/markdown.spec.ts:1-155]().

These component tests provide feedback during development, preventing regressions and improving test coverage beyond integration tests.

Sources:
* [packages/session-ui/component-tests/markdown.spec.ts:1-155]()
* [packages/session-ui/src/components/markdown.tsx:1-225]()
* [packages/app/src/shell/shell.tsx:1-164]()
* [packages/app/src/shell/titlebar/titlebar.tsx:1-165]()
* [packages/app/src/shell/titlebar/tab-nav.tsx:1-185]()
* [packages/app/src/shell/titlebar/tab-strip.tsx:1-206]()

---

## 9. Summary Diagram: OpenCode Testing & QA Infrastructure

Title: Natural Language to Code Entities Mapping
```mermaid
graph LR
  subgraph NaturalLanguageSpace
    NL_Pipelines["Turbo CI Pipelines"]
    NL_BunTests["Bun Unit & Integration Tests"]
    NL_HttpRecorder["HTTP-Recorder LLM Cassettes"]
    NL_MockServer["Mock Server for Frontend"]
    NL_Playwright["Playwright E2E & Performance Suite"]
    NL_TUISnapshot["TUI Snapshot Tests"]
    NL_SimulationHarness["Simulation Harness for TUI"]
    NL_Storybook["Storybook Component QA"]
  end

  subgraph CodeEntitySpace
    CE_TestYml[".github/workflows/test.yml"]
    CE_Turbo["turbo.json"]
    CE_CoreTests["packages/core/test/**/*.test.ts"]
    CE_CliTests["packages/cli/test/**/*.test.ts"]
    CE_ServerTests["packages/server/test/**/*.test.ts"]
    CE_AiTests["packages/ai/test/**/*.test.ts"]
    CE_HttpRecorder["http-recorder cassettes"]
    CE_MockServer["packages/app/e2e/utils/mock-server.ts"]
    CE_MockApi["packages/app/e2e/utils/mock-api.ts"]
    CE_PlaywrightConfig["packages/app/playwright.config.ts"]
    CE_TUITests["packages/tui/test/cli/**/*.test.tsx"]
    CE_SimulationActions["packages/simulation/src/frontend/actions.ts"]
    CE_SimulationTests["packages/simulation/test/**/*.test.ts"]
    CE_StorybookUi["packages/session-ui/component-tests/markdown.spec.ts"]
  end

  NL_Pipelines --> CE_TestYml
  NL_Pipelines --> CE_Turbo
  NL_BunTests --> CE_CoreTests
  NL_BunTests --> CE_CliTests
  NL_BunTests --> CE_ServerTests
  NL_BunTests --> CE_AiTests
  NL_HttpRecorder --> CE_HttpRecorder
  NL_MockServer --> CE_MockServer
  NL_MockServer --> CE_MockApi
  NL_Playwright --> CE_PlaywrightConfig
  NL_TUISnapshot --> CE_TUITests
  NL_SimulationHarness --> CE_SimulationActions
  NL_SimulationHarness --> CE_SimulationTests
  NL_Storybook --> CE_StorybookUi
```

Sources:
* [.github/workflows/test.yml]()
* [turbo.json]()
* [packages/core/src/filesystem/watcher-binding.ts]()
* [packages/server/test/process.test.ts]()
* [packages/cli/test/web-ui.test.ts]()
* [packages/app/e2e/utils/mock-server.ts]()
* [packages/app/e2e/utils/mock-api.ts]()
* [packages/app/playwright.config.ts]()
* [packages/app/e2e/regression/settings.spec.ts]()
* [packages/app/e2e/regression/tabs.spec.ts]()
* [packages/tui/test/cli/tui/inline-tool-wrap-snapshot.test.tsx]()
* [packages/simulation/src/frontend/actions.ts]()
* [packages/simulation/test/actions.test.ts]()
* [packages/simulation/src/frontend/renderer.ts]()
* [packages/simulation/src/protocol/index.ts]()
* [packages/simulation/src/frontend/server.ts]()
* [packages/simulation/test/protocol.test.ts]()
* [packages/simulation/test/simulated-provider.test.ts]()
* [packages/simulation/test/frontend-server.test.ts]()
* [packages/simulation/src/backend/simulated-provider.ts]()
* [packages/simulation/src/backend/openai.ts]()
* [packages/simulation/src/manifest.ts]()
* [packages/simulation/src/frontend/simulation.ts]()
* [packages/simulation/test/recording.test.ts]()
* [packages/session-ui/component-tests/markdown.spec.ts]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [services/site/public/docs/assets/anomaly-w9.pdf](services/site/public/docs/assets/anomaly-w9.pdf)
- [services/site/src/component/go-models.ts](services/site/src/component/go-models.ts)
- [services/site/src/docs/content/console/billing.mdx](services/site/src/docs/content/console/billing.mdx)
- [services/site/src/docs/content/console/go.mdx](services/site/src/docs/content/console/go.mdx)
- [services/site/src/docs/content/console/models.mdx](services/site/src/docs/content/console/models.mdx)
- [services/site/src/docs/content/network.mdx](services/site/src/docs/content/network.mdx)

</details>



This page provides a high-level quick reference overview of OpenCode's provider integrations, model catalogs, pricing tiers, and configuration architecture. It serves as a parent page linking to detailed child pages that contain comprehensive technical specifications about each topic.

OpenCode integrates an extensive array of AI model providers, custom inference gateways (such as OpenCode Console and Go plans), and a structured configuration schema [services/site/src/docs/content/console/models.mdx:1-10](). This page connects these reference areas to help users and developers understand system integration points and configuration boundaries.

For in-depth technical details and full specifications, see the child pages:
- [Providers & Models Reference](#10.1) — Supported LLM providers, authentication methods including OAuth and API keys, model selection, filtering mechanisms, and provider-specific configuration guidance.
- [Configuration Schema Reference](#10.2) — Complete schema and precedence rules for OpenCode configuration files including agents, providers, plugins, tools, permissions, keybinds, network/proxy rules, and configuration loading.

---

## 10.1 Providers & Models Reference

OpenCode supports over 75 LLM providers out of the box via the `packages/ai` protocol abstraction and integration with `models.dev` [services/site/src/docs/content/console/models.mdx:1-10](). Credentials such as API keys or OAuth tokens are managed locally or through the `/connect` command [services/site/src/docs/content/console/models.mdx:12-25]().

In addition to standard third-party providers, OpenCode supports specialized inference products:
- **OpenCode Console**: Pay-as-you-go curated coding models with dedicated endpoints like `https://opencode.ai/inference/openai/v1/responses` [services/site/src/docs/content/console/models.mdx:29-41]().
- **OpenCode Go / Go Plus / Go Teams**: Subscription-based reliable access to open coding models with defined rate limits and session header tracking (`x-opencode-session`) [services/site/src/docs/content/console/go.mdx:1-118]().

Providers are configured via `opencode.json` configuration files, allowing base URL overrides, custom TLS certificates, and model whitelisting/blacklisting [services/site/src/docs/content/network.mdx:95-125]().

For full credentials management, configuration options, provider-specific hints, and model catalogs, see [Providers & Models Reference](#10.1).

Diagram: Provider and Model Resolution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ProviderAuth[""Provider Authentication & Connect""]
        ConsoleInference[""Console & Go Inference Tiers""]
    end

    subgraph "CodeEntitySpace"
        ConnectCommand["ConnectCLICommand [services/site/src/docs/content/console/models.mdx:14-25]()"]
        GoModelRegistry["GoModelRegistry [services/site/src/component/go-models.ts:14-105]()"]
        ProviderConfig["opencode.json Providers [services/site/src/docs/content/network.mdx:100-116]()"]
    end

    ProviderAuth --> ConnectCommand
    ConsoleInference --> GoModelRegistry
    ConsoleInference --> ProviderConfig
```
Sources:
- services/site/src/docs/content/console/models.mdx
- services/site/src/docs/content/console/go.mdx
- services/site/src/component/go-models.ts
- services/site/src/docs/content/network.mdx

---

## 10.2 Configuration Schema Reference

OpenCode uses a layered configuration system built around the `opencode.json` schema and environment-based service overrides [services/site/src/docs/content/network.mdx:20-30](). Configuration sources include global user directories, project-local files, environment variables (`HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY`, `NODE_EXTRA_CA_CERTS`), and remote well-known endpoints [services/site/src/docs/content/network.mdx:1-74]().

Network settings, proxy configurations, mutual TLS client certificates (`settings.tls`), and enterprise security requirements (such as handling corporate SSL inspection proxies) are fully configurable at the provider and system level [services/site/src/docs/content/network.mdx:58-125]().

Diagram: Configuration and Network Resolution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ProxyAndNetwork[""Proxy & Certificate Setup""]
        SchemaCustomization[""Schema & Provider Config""]
    end

    subgraph "CodeEntitySpace"
        NetworkEnvVars["EnvironmentVariables [services/site/src/docs/content/network.mdx:9-12]()"]
        TLSSettings["ProviderTLSSettings [services/site/src/docs/content/network.mdx:100-116]()"]
        ServiceEnvCLI["ServiceEnvCLI [services/site/src/docs/content/network.mdx:25-30]()"]
    end

    ProxyAndNetwork --> NetworkEnvVars
    ProxyAndNetwork --> TLSSettings
    ProxyAndNetwork --> ServiceEnvCLI
```
Sources:
- services/site/src/docs/content/network.mdx

For exhaustive schema definitions covering agents, providers, plugins, tools, permissions, keybinds, network settings, and migration strategies from v1 config, see [Configuration Schema Reference](#10.2).

Sources:
- services/site/src/docs/content/network.mdx

---

# Page: Providers & Models Reference

# Providers & Models Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/model.ts](packages/core/src/model.ts)
- [packages/core/src/models-dev.ts](packages/core/src/models-dev.ts)
- [packages/core/src/plugin/models-dev.ts](packages/core/src/plugin/models-dev.ts)
- [packages/core/src/plugin/provider.ts](packages/core/src/plugin/provider.ts)
- [packages/core/src/plugin/provider/amazon-bedrock.ts](packages/core/src/plugin/provider/amazon-bedrock.ts)
- [packages/core/src/plugin/provider/azure.ts](packages/core/src/plugin/provider/azure.ts)
- [packages/core/src/plugin/provider/cloudflare-ai-gateway.ts](packages/core/src/plugin/provider/cloudflare-ai-gateway.ts)
- [packages/core/src/plugin/provider/cloudflare-workers-ai.ts](packages/core/src/plugin/provider/cloudflare-workers-ai.ts)
- [packages/core/src/plugin/provider/google-vertex.ts](packages/core/src/plugin/provider/google-vertex.ts)
- [packages/core/src/plugin/provider/openai.ts](packages/core/src/plugin/provider/openai.ts)
- [packages/core/test/catalog.test.ts](packages/core/test/catalog.test.ts)
- [packages/core/test/models.test.ts](packages/core/test/models.test.ts)
- [packages/core/test/plugin/fixtures/models-dev.json](packages/core/test/plugin/fixtures/models-dev.json)
- [packages/core/test/plugin/models-dev.test.ts](packages/core/test/plugin/models-dev.test.ts)
- [packages/core/test/plugin/provider-amazon-bedrock.test.ts](packages/core/test/plugin/provider-amazon-bedrock.test.ts)
- [packages/core/test/plugin/provider-azure.test.ts](packages/core/test/plugin/provider-azure.test.ts)
- [packages/core/test/plugin/provider-cloudflare-ai-gateway.test.ts](packages/core/test/plugin/provider-cloudflare-ai-gateway.test.ts)
- [packages/core/test/plugin/provider-cloudflare-workers-ai.test.ts](packages/core/test/plugin/provider-cloudflare-workers-ai.test.ts)
- [packages/core/test/plugin/provider-gitlab.test.ts](packages/core/test/plugin/provider-gitlab.test.ts)
- [packages/core/test/plugin/provider-google-vertex.test.ts](packages/core/test/plugin/provider-google-vertex.test.ts)
- [packages/core/test/plugin/provider-openai.test.ts](packages/core/test/plugin/provider-openai.test.ts)
- [services/site/public/docs/assets/anomaly-w9.pdf](services/site/public/docs/assets/anomaly-w9.pdf)
- [services/site/src/component/go-models.ts](services/site/src/component/go-models.ts)
- [services/site/src/docs/content/console/billing.mdx](services/site/src/docs/content/console/billing.mdx)
- [services/site/src/docs/content/console/go.mdx](services/site/src/docs/content/console/go.mdx)
- [services/site/src/docs/content/console/models.mdx](services/site/src/docs/content/console/models.mdx)
- [services/site/src/docs/content/network.mdx](services/site/src/docs/content/network.mdx)

</details>



This page provides a comprehensive technical reference for OpenCode’s supported LLM providers, authentication methods, model lists, and provider-specific configuration notes. It covers the architecture around provider integration, the `models.dev` catalog snapshot synchronization, authentication workflows, configuration options, and core provider plugin implementations.

---

## 1. Provider Architecture & Catalog Loading

OpenCode manages its LLM providers and their models via an extensible Effect-based plugin architecture. The provider service combines static internal provider plugins with dynamic model snapshots retrieved from the community-curated catalog (`models.dev`) [packages/core/src/models-dev.ts:1-20]().

The `ModelsDevPlugin` synchronizes the catalog snapshot, handling integration metadata, environment variables, and populating the `Provider.Service` and `Model.Service` registries [packages/core/src/plugin/models-dev.ts:33-82]().

### Provider Plugin Registration & Catalog Sync — Bridging Natural Language and Code

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CatalogSyncAndUpdate"]
        B["ProviderConfiguration"]
        C["ModelFiltering"]
    end
    
    subgraph "CodeEntitySpace"
        D["ModelsDevPlugin<br/>packages/core/src/plugin/models-dev.ts"]
        E["ModelsDevService<br/>packages/core/src/models-dev.ts"]
        F["ProviderService<br/>Provider.Service"]
        G["ModelService<br/>Model.Service"]
    end
    
    A --> D
    B --> F
    C --> D
    D --> E
    D --> F
    D --> G
```

- `ModelsDevPlugin` initializes provider definitions and integrates dynamic snapshot data from `ModelsDev.Service` [packages/core/src/plugin/models-dev.ts:33-82]().
- `Provider.Service` and `Model.Service` maintain runtime CRUD operations over active provider definitions [packages/core/test/catalog.test.ts:39-80]().

Sources: [packages/core/src/models-dev.ts:1-20](), [packages/core/src/plugin/models-dev.ts:33-82](), [packages/core/test/catalog.test.ts:39-80]()

---

## 2. Configuration System & Options

Users configure provider and model behavior via the configuration file's `provider` section or via runtime commands in the TUI [services/site/src/docs/content/console/models.mdx:12-26]().

### Key Configuration Properties

- **`baseURL`**: Overrides the default provider API endpoint for custom proxies or gateways [packages/core/test/catalog.test.ts:47-50]().
- **`blacklist` / `whitelist`**: Controls model visibility in the `/models` TUI picker by specifying arrays of model IDs.
- **`packages`**: Selects the SDK/runtime package bindings for a provider, such as `@opencode/ai/providers/openai-compatible` [packages/core/test/catalog.test.ts:46]().

Sources: [packages/core/test/catalog.test.ts:35-80]()

---

## 3. Authentication Flows & Credentials

Authentication credentials collected via the TUI `/connect` command are securely handled through the `Credential.Service` and stored locally [packages/core/test/plugin/provider-openai.test.ts:145-155]().

OpenCode supports multiple authentication mechanisms:

1. **API Keys & Environment Variables**: Standard static key ingestion for providers like OpenAI, Anthropic, and custom endpoints [packages/core/src/plugin/models-dev.ts:41-59]().
2. **OAuth Device Flow**: Used by OpenAI/ChatGPT (`chatgpt-browser`, `chatgpt-headless`) and xAI plugins to handle loopback authentication callbacks and token refreshing [packages/core/src/plugin/provider/openai.ts:56-114]().
3. **Application Default Credentials (ADC) & CLI Integration**: 
   - `GoogleVertexPlugin` discovers projects from local `gcloud` configuration files and ADC JSON metadata [packages/core/src/plugin/provider/google-vertex.ts:61-90]().
   - `AzurePlugin` acquires bearer tokens via `az account get-access-token` and queries Azure Resource Graph for deployed models [packages/core/src/plugin/provider/azure.ts:93-119]().

Sources: [packages/core/src/plugin/provider/openai.ts:56-114](), [packages/core/src/plugin/provider/google-vertex.ts:61-90](), [packages/core/src/plugin/provider/azure.ts:93-119](), [packages/core/test/plugin/provider-openai.test.ts:145-155]()

---

## 4. Core Provider Implementations & Plugins

OpenCode aggregates numerous provider plugins defined under `packages/core/src/plugin/provider/` [packages/core/src/plugin/provider.ts:33-64](). 

### Registered Provider Plugins

| Plugin File | Core Class / Identifier | Supported Integration / Mechanism |
|---|---|---|
| `amazon-bedrock.ts` | `AmazonBedrockPlugin` | AWS credentials, IAM profiles, inference profiles [packages/core/src/plugin/models-dev.ts:11-31] |
| `azure.ts` | `AzurePlugin` | Azure CLI Entra ID & resource deployments [packages/core/src/plugin/provider/azure.ts:58-66] |
| `google-vertex.ts` | `GoogleVertexPlugin` | Google Cloud ADC, gcloud config, project resolution [packages/core/src/plugin/provider/google-vertex.ts:54-56] |
| `openai.ts` | `OpenAIPlugin` | OpenAI API keys & ChatGPT OAuth (`chatgpt-browser`, `chatgpt-headless`) [packages/core/src/plugin/provider/openai.ts:26-27] |
| `opencode.ts` | `OpencodePlugin` | Managed OpenCode Console & gateway access |

### Authentication & Credential Resolution — Bridging Natural Language and Code

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserConnectCommand"]
        B["CloudCLIAuthentication"]
        C["OAuthBrowserCallback"]
    end
    
    subgraph "CodeEntitySpace"
        D["OpenAIPlugin<br/>packages/core/src/plugin/provider/openai.ts"]
        E["AzurePlugin<br/>packages/core/src/plugin/provider/azure.ts"]
        F["GoogleVertexPlugin<br/>packages/core/src/plugin/provider/google-vertex.ts"]
        G["CredentialService<br/>Credential.Service"]
    end
    
    A --> D
    B --> E
    C --> D
    D --> G
    E --> G
    F --> G
```

Sources: [packages/core/src/plugin/provider.ts:33-64](), [packages/core/src/plugin/provider/openai.ts:26-114](), [packages/core/src/plugin/provider/azure.ts:58-66](), [packages/core/src/plugin/provider/google-vertex.ts:54-56]()

---

## 5. Model Catalog & Resolution (`models.dev` Snapshot)

OpenCode embeds and synchronizes with the `models.dev` catalog specification [packages/core/src/models-dev.ts:19-20](). The `ModelsDev` service decodes model definitions, capability flags (such as reasoning support and tool usage), token context limits, and cost structures [packages/core/src/models-dev.ts:99-125]().

- **Filtering**: Deprecated models and unsupported modalities are filtered out by `ModelsDevPlugin` [packages/core/src/plugin/models-dev.ts:86-109]().
- **Bedrock Profile Restrictions**: Specific Anthropic and Llama models on Amazon Bedrock are restricted to inference profile IDs [packages/core/src/plugin/models-dev.ts:11-31]().

Sources: [packages/core/src/models-dev.ts:99-125](), [packages/core/src/plugin/models-dev.ts:11-109]()

---

# Page: Configuration Schema Reference

# Configuration Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/config.ts](packages/core/src/config.ts)
- [packages/core/src/config/normalize.ts](packages/core/src/config/normalize.ts)
- [packages/core/src/config/plugin/agent.ts](packages/core/src/config/plugin/agent.ts)
- [packages/core/src/config/plugin/command.ts](packages/core/src/config/plugin/command.ts)
- [packages/core/src/config/plugin/compaction.ts](packages/core/src/config/plugin/compaction.ts)
- [packages/core/src/config/plugin/reference.ts](packages/core/src/config/plugin/reference.ts)
- [packages/core/src/config/plugin/skill.ts](packages/core/src/config/plugin/skill.ts)
- [packages/core/src/flag.ts](packages/core/src/flag.ts)
- [packages/core/src/plugin/warming.ts](packages/core/src/plugin/warming.ts)
- [packages/core/src/v1/config/migrate.ts](packages/core/src/v1/config/migrate.ts)
- [packages/core/src/v1/config/provider.ts](packages/core/src/v1/config/provider.ts)
- [packages/core/src/wellknown.ts](packages/core/src/wellknown.ts)
- [packages/core/src/wellknown/plugin.ts](packages/core/src/wellknown/plugin.ts)
- [packages/core/test/config/agent.test.ts](packages/core/test/config/agent.test.ts)
- [packages/core/test/config/command.test.ts](packages/core/test/config/command.test.ts)
- [packages/core/test/config/config.test.ts](packages/core/test/config/config.test.ts)
- [packages/core/test/config/normalization.test.ts](packages/core/test/config/normalization.test.ts)
- [packages/core/test/config/reload.test.ts](packages/core/test/config/reload.test.ts)
- [packages/core/test/config/skill.test.ts](packages/core/test/config/skill.test.ts)
- [packages/core/test/fixture/config-nodes.ts](packages/core/test/fixture/config-nodes.ts)
- [packages/core/test/flag.test.ts](packages/core/test/flag.test.ts)
- [packages/core/test/plugin/warming.test.ts](packages/core/test/plugin/warming.test.ts)
- [packages/core/test/wellknown.test.ts](packages/core/test/wellknown.test.ts)
- [packages/schema/src/config/agent.ts](packages/schema/src/config/agent.ts)
- [packages/schema/src/config/experimental.ts](packages/schema/src/config/experimental.ts)
- [packages/schema/src/config/flag.ts](packages/schema/src/config/flag.ts)
- [packages/schema/src/config/formatter.ts](packages/schema/src/config/formatter.ts)
- [packages/schema/src/config/lsp.ts](packages/schema/src/config/lsp.ts)
- [packages/schema/src/config/warming.ts](packages/schema/src/config/warming.ts)
- [services/site/src/docs/content/config.mdx](services/site/src/docs/content/config.mdx)
- [services/site/src/docs/content/models.mdx](services/site/src/docs/content/models.mdx)
- [services/site/src/docs/content/warming.mdx](services/site/src/docs/content/warming.mdx)

</details>



This page provides a comprehensive technical reference for the OpenCode configuration system. It explicates the schema for primary configuration files such as `opencode.json` (project and global settings), related configuration files like `tui.json` for TUI/CLI settings, and details the migration process from v1 to v2. The explanations cover the hierarchical configuration sources, schema normalization, key classes and functions involved in parsing and normalizing configuration data, and include mermaid diagrams linking user-visible concepts to core code entities.

---

## Configuration Hierarchy & Precedence

OpenCode supports hierarchical configuration loaded from various sources which are merged with well-defined precedence rules. Configuration is additive with override semantics: lower-precedence sources are merged first, then higher precedence sources override conflicting keys.

### Configuration Sources and Loading Order

- **Managed Config:** System-wide admin-controlled configs stored under platform-dependent system directories (e.g. `/etc/opencode`, `/Library/Application Support/opencode`). Highest precedence except managed macOS preferences.
- **MacOS Managed Preferences:** Enforced by MDM policies under domains like `ai.opencode.managed`, taking highest precedence.
- **Remote Config:** Organizational defaults loaded from `.well-known/opencode` manifests, fetched by `WellKnown.Service` [packages/core/src/config.ts:129-130]().
- **Global Configuration:** User-level settings, typically at `~/.config/opencode/opencode.json(c)`.
- **Custom Config Path:** Optional path specified by the environment variable `OPENCODE_CONFIG`.
- **Project Config:** Project-specific `opencode.json(c)` files found by upward directory scanning and git root detection via `Location.Service` [packages/core/src/config.ts:124-125]().
- **`.opencode` Directory:** Local configuration subdirectories for agents, commands, plugins.
- **Inline Config:** Ephemeral overrides passed via environment variable `OPENCODE_CONFIG_CONTENT`.

Each config source is loaded, variables substituted, parsed from JSONC (supporting comments and trailing commas), normalized, then merged respecting the precedence order.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Remote[".well-known/opencode"]
        Global["~/.config/opencode/opencode.json(c)"]
        Custom["OPENCODE_CONFIG"]
        Project["opencode.json(c)"]
        DotOpencode[".opencode/"]
        Inline["OPENCODE_CONFIG_CONTENT"]
        Managed["/etc/opencode"]
        MDM["ai.opencode.managed"]
    end

    subgraph "Code Entity Space"
        LoadWellknown["WellKnown.Service"]
        LoadFile["FSUtil.readFileStringSafe"]
        Substitute["ConfigVariable.substitute"]
        ParseInfo["Config.parseInfo"]
        Normalize["ConfigNormalize.normalize"]
        Service["Config.Service"]
    end

    Remote --> LoadWellknown
    Global --> LoadFile
    Custom --> LoadFile
    Project --> LoadFile
    DotOpencode --> LoadFile
    Inline --> ParseInfo
    Managed --> LoadFile
    MDM --> LoadFile

    LoadWellknown --> Normalize
    LoadFile --> Substitute --> ParseInfo
    ParseInfo --> Normalize
    Normalize --> Service
```

**Key Implementation Details:**

- **Configuration files are parsed using `jsonc-parser`** to allow comments and flexibility in formatting. Errors during parse emit warnings but do not necessarily reject the file outright (`Config.parseInfo` [packages/core/src/config.ts:138-148]()).
- **ConfigVariable substitution** replaces variables (e.g., `${HOME}`) in config file text before parsing (`ConfigVariable` [packages/core/src/config.ts:16]()).
- Diagnosed warnings and unsupported fields are collected during normalization (`ConfigNormalize.normalize` [packages/core/src/config/normalize.ts:57-66]()), and relevant logs are emitted (`Effect.logWarning` [packages/core/src/config.ts:142-145]()).
- Configurations from all sources are combined into a single in-memory `Config.Service` interface for runtime consumption [packages/core/src/config.ts:33-58]().

Sources:
- [packages/core/src/config.ts:33-151]()
- [packages/core/src/config/normalize.ts:57-66]()

---

## Core Configuration Schema & Normalization

### Schema and Canonical Representation

OpenCode’s canonical configuration schema is defined by the `Info` schema type in `@opencode/schema/config`. This schema defines allowable fields, nested structures, and validation.

- The schema describes agents, providers, commands, tools, permissions, keybindings, policies, experiments, and TUI/CLI options.
- Fields from legacy configurations (v1) are tolerated, detected, and migrated transparently.
- The normalization process produces either a normalized config or a rejection with detailed diagnostics (`ConfigNormalize.Result` [packages/core/src/config/normalize.ts:36-42]()).

### Top-Level Supported Fields (Selective Summary)

| Field          | Type                         | Description                                                    |
|----------------|------------------------------|----------------------------------------------------------------|
| `$schema`      | `string`                     | JSON Schema URI for editor validation.                         |
| `model`        | `string`                     | Default AI model to use (format: `provider/model[#variant]`). |
| `default_agent`| `string`                     | ID of the default configured agent.                           |
| `shell`        | `string`                     | Default shell program for shell tools.                        |
| `update`       | `"auto"`, `"notify"`, `"disable"` | Control update checks for CLI/server.                         |
| `permissions`  | Array of permission rules    | Ordered rules for tool permissions, describing `action`, `resource`, and `effect`. |
| `policies`     | Array of policy statements   | Enforced broader security or usage policies.                  |
| `agents`       | Map of agent configurations  | Custom or built-in agents with detailed settings.             |
| `commands`     | Map of commands              | Slash commands callable via the CLI or sessions.              |
| `providers`    | Map of provider definitions  | Authentication and endpoint details for AI service providers. |
| `plugins`      | List of plugins to load      | NPM or local plugins configurable per environment.            |
| `references`   | Map of references            | External workspace or library source references.              |
| `tui`          | TUI / CLI UI settings and keybinds | Terminal UI customization, keymaps, leader keys, timeouts.  |

The normalization merges legacy v1 fields and new v2 fields, preferring valid native v2 config when conflicts arise (`ConfigNormalize.normalize` [packages/core/src/config/normalize.ts:57-167]()).

```mermaid
graph LR
    subgraph "Natural Language Space"
        LegacyJSON["opencode.json"]
    end

    subgraph "Code Entity Space"
        NormalizeFn["ConfigNormalize.normalize"]
        MigrateAgent["ConfigMigrateV1.migrateAgent"]
        MigrateCommand["ConfigMigrateV1.migrateCommand"]
        MigrateProvider["ConfigMigrateV1.migrateProvider"]
        CanonicalInfo["Schema Info Object"]
    end

    LegacyJSON --> NormalizeFn
    NormalizeFn --> MigrateAgent
    NormalizeFn --> MigrateCommand
    NormalizeFn --> MigrateProvider
    MigrateAgent --> CanonicalInfo
    MigrateCommand --> CanonicalInfo
    MigrateProvider --> CanonicalInfo
```

**Key Functions & Classes:**

- `ConfigNormalize.normalize(input: unknown): Result` [packages/core/src/config/normalize.ts:57-64](): Normalizes raw parsed config data to canonical form with diagnostics.
- `ConfigMigrateV1.*` [packages/core/src/v1/config/migrate.ts:1-178](): Functions for migrating legacy configuration structures (agents, commands, providers, permissions).
- `Info` (schema) [packages/core/src/config.ts:8](): Defines the entire config structure validated and used at runtime.
- `Config.Service` [packages/core/src/config.ts:73-73](): Effect-based service encapsulating config access, config entries, and change events.

Sources:
- [packages/core/src/config/normalize.ts:30-167]()
- [packages/core/src/v1/config/migrate.ts:1-178]()

---

## Migration from v1 to v2 Configuration

OpenCode v2 accepts legacy v1 config formats and automatically normalizes them into the modern v2 schema. Migration happens transparently during config loading.

### Important Migration Transformations

- **Permissions:** v1 permissions grouped by tool keys (e.g., `"bash"`, `"write"`, `"task"`) are remapped to the new unified permission action names (e.g., `"shell"`, `"edit"`, `"subagent"`) using `ConfigMigrateV1.normalizeAction()` [packages/core/src/v1/config/migrate.ts:29-34]().

- **Providers:** Deprecated provider IDs such as `"azure-cognitive-services"` are mapped to new IDs like `"azure"`. The older provider configuration options are migrated with adjusted fields and package specs. `ConfigMigrateV1.migrateProvider` [packages/core/src/v1/config/migrate.ts:113-139]() handles this.

- **Agents:** The separate `agent` and `mode` properties in v1 are consolidated into a single `agents` dictionary in v2, with individual agent properties migrated and normalized accordingly. `ConfigMigrateV1.migrateAgent` [packages/core/src/v1/config/migrate.ts:36-56]() performs this.

- **Commands:** v1 command definitions are converted and merged into the v2 `commands` map with up-to-date field names and model selection. `ConfigMigrateV1.migrateCommand` [packages/core/src/v1/config/migrate.ts:58-66]() handles this.

- **Update Policy:** Legacy `autoupdate` and `autoshare` fields map to the new `update` and `share` fields with explicit variant strings (`"auto"`, `"notify"`, `"disable"`) via `ConfigNormalize.normalize` [packages/core/src/config/normalize.ts:73-99]().

### Migration Summary Diagram

```mermaid
graph TD
    LegacyConfig["LegacyConfig"]
    MigrateAgent["ConfigMigrateV1.migrateAgent"]
    MigrateCommand["ConfigMigrateV1.migrateCommand"]
    Normalize["ConfigNormalize.normalize"]
    MigrateProvider["ConfigMigrateV1.migrateProvider"]
    PermissionsMap["ConfigMigrateV1.normalizeAction"]
    V2CanonicalConfig["Info"]

    LegacyConfig --> MigrateAgent
    LegacyConfig --> MigrateCommand
    LegacyConfig --> MigrateProvider
    MigrateAgent --> PermissionsMap
    MigrateCommand --> Normalize
    MigrateProvider --> Normalize
    PermissionsMap --> Normalize
    Normalize --> V2CanonicalConfig
```

**Notes:**

- Migration does not rewrite files but produces in-memory normalized config representations.
- Unsupported or retired fields log warnings via diagnostics but do not block configuration loading.

Sources:
- [packages/core/src/v1/config/migrate.ts:1-178]()
- [packages/core/src/config/normalize.ts:57-167]()

---

## Agents Configuration

Agents define AI personas or models with tailored instructions, permissions, and behavior modes.

### Agent Fields Overview

- `system`: System prompt or instructions string.
- `model`: AI model reference string (`provider/model[#variant]`).
- `disabled`: Boolean flag to disable the agent.
- `permissions`: An array of permission rules specific to the agent.
- `mode`: `"primary"` or `"subagent"` modes defining agent behavior.

Agents can override global models or permissions, selected explicitly per session or command. The `ConfigAgentPlugin.Plugin` [packages/core/src/config/plugin/agent.ts:37-110]() is responsible for loading and transforming agent configurations.

### Agent Migration

Legacy `agent` and `mode` fields are merged to the unified `agents` dictionary with migrations applied per agent. The `ConfigNormalize.normalize` function [packages/core/src/config/normalize.ts:133-166]() handles this merging.

Sources:
- [packages/core/src/config/normalize.ts:133-166]()
- [packages/core/src/config/plugin/agent.ts:37-110]()

---

## Providers Configuration

Defines LLM API providers and authentication settings.

### Key Fields

- `package`: The JavaScript package or plugin used to integrate the provider.
- `env`: List of environment variable names to load from process environment.
- `settings`: Provider-specific endpoint or option overrides.
- `headers`: Custom HTTP headers for API calls.
- `body`: Additional request body fields for model calls.
- `models`: Named model entries with overrides or variants.

### Provider Migration

V1 configurations with deprecated provider IDs or monolithic API URLs are migrated with updated `package` and `settings` fields. `ConfigMigrateV1.migrateProvider` [packages/core/src/v1/config/migrate.ts:113-139]() handles this.

Sources:
- [packages/core/src/v1/config/migrate.ts:113-139]()
- [packages/core/src/config/normalize.ts:104-140]()

---

## Plugins Configuration

Plugins extend OpenCode functionality. Configuration supports:

- Plugin lists as strings (npm package names) or tuples `[name, options]`.
- Options for local path, NPM package, or effect plugins.
- Configuration for plugin activation or custom settings.

Plugins are loaded via the core plugin host and integrated during startup.

Sources:
- [packages/core/src/config.ts:120-135]()

---

## Tools & Permissions Configuration

### Tools

Tools are atomic operations agents invoke (e.g., `read`, `edit`, `shell`, `webfetch`, `skill`).

### Permissions

Permissions are ordered rules governing access control for tools with three main string fields:

| Field    | Description                                                               |
|----------|---------------------------------------------------------------------------|
| `action` | The tool action name (e.g., `"shell"`, `"edit"`, `"skill"`).               |
| `resource` | Value tested by the rule (e.g., paths, commands, URLs, skill IDs).       |
| `effect` | Behavior allowed (`"allow"`), denied (`"deny"`), or prompt (`"ask"`).      |

Rules apply in order; the last matching rule wins. The `ConfigAgentPlugin.Plugin` [packages/core/src/config/plugin/agent.ts:64-107]() expands and applies permissions from loaded documents.

```mermaid
graph LR
    PermissionRule["PermissionRule"]
    Action["action"]
    Resource["resource"]
    Effect["effect"]

    PermissionRule --> Action
    PermissionRule --> Effect
    PermissionRule --> Resource
```

### V1 vs V2 Differences

- V1 grouped permissions by tool; V2 unifies them in ordered arrays.
- Actions renamed: `"bash"` → `"shell"`, `"write"`/`"patch"` → `"edit"`, `"task"` → `"subagent"`. This is handled by `ConfigMigrateV1.normalizeAction` [packages/core/src/v1/config/migrate.ts:29-34]().

Sources:
- [packages/core/src/v1/config/migrate.ts:19-34]()
- [packages/core/src/config/plugin/agent.ts:64-107]()

---

## Keybinds & TUI/CLI Settings

### TUI Keybind Configuration

Stored in configuration files, keybinding configuration allows customizing terminal UI hotkeys. The structure includes:

- `leader`: Leader key, defaulting to `"ctrl+x"`.
- `leader_timeout`: Time in milliseconds to wait after leader key before expecting additional keys.
- Mapping of action names to key combinations, e.g., `"app_exit"`, `"session_new"`.

Platform-specific considerations:

- On Windows, `input_undo` automatically includes `ctrl+z` because POSIX process suspension is not supported.
- Terminal suspend is set to `"none"` on Windows platforms due to lack of support.

Sources:
- [packages/core/src/config.ts:60-70]()

---

## Summary

OpenCode’s configuration system supports a flexible, layered architecture accommodating both legacy v1 and modern v2 schema formats, is fully validated using Effect schemas, supports extensive normalization and migration routines, and allows detailed configuration of agents, providers, plugins, permissions, tools, and UI keybindings. The in-memory representation is exposed via the `Config.Service` Effect context service for use across the core runtime, CLI/TUI, and server.

Sources:
- [packages/core/src/config.ts:33-74]()
- [packages/core/src/config/normalize.ts:57-66]()
- [packages/core/src/v1/config/migrate.ts:1-178]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/app/package.json](packages/app/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/client/package.json](packages/client/package.json)
- [packages/client/src/effect/api/api.ts](packages/client/src/effect/api/api.ts)
- [packages/client/src/effect/generated/client.ts](packages/client/src/effect/generated/client.ts)
- [packages/client/src/promise/generated/client.ts](packages/client/src/promise/generated/client.ts)
- [packages/client/src/promise/generated/types.ts](packages/client/src/promise/generated/types.ts)
- [packages/client/src/solid/data.ts](packages/client/src/solid/data.ts)
- [packages/client/test/effect.test.ts](packages/client/test/effect.test.ts)
- [packages/client/test/promise.test.ts](packages/client/test/promise.test.ts)
- [packages/client/test/solid-data.test.ts](packages/client/test/solid-data.test.ts)
- [packages/client/test/solid-refresh.test.ts](packages/client/test/solid-refresh.test.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/session.ts](packages/core/src/session.ts)
- [packages/core/src/session/compaction.ts](packages/core/src/session/compaction.ts)
- [packages/core/src/session/message-updater.ts](packages/core/src/session/message-updater.ts)
- [packages/core/src/session/model-request.ts](packages/core/src/session/model-request.ts)
- [packages/core/src/session/projector.ts](packages/core/src/session/projector.ts)
- [packages/core/src/session/runner/llm.ts](packages/core/src/session/runner/llm.ts)
- [packages/core/src/session/runner/publish-llm-event.ts](packages/core/src/session/runner/publish-llm-event.ts)
- [packages/core/src/session/runner/step.ts](packages/core/src/session/runner/step.ts)
- [packages/core/src/session/runner/to-llm-message.ts](packages/core/src/session/runner/to-llm-message.ts)
- [packages/core/src/session/title.ts](packages/core/src/session/title.ts)
- [packages/core/test/config/compaction.test.ts](packages/core/test/config/compaction.test.ts)
- [packages/core/test/session-compact.test.ts](packages/core/test/session-compact.test.ts)
- [packages/core/test/session-compaction.test.ts](packages/core/test/session-compaction.test.ts)
- [packages/core/test/session-create.test.ts](packages/core/test/session-create.test.ts)
- [packages/core/test/session-model-request-hooks.test.ts](packages/core/test/session-model-request-hooks.test.ts)
- [packages/core/test/session-model-request.test.ts](packages/core/test/session-model-request.test.ts)
- [packages/core/test/session-native-compaction.test.ts](packages/core/test/session-native-compaction.test.ts)
- [packages/core/test/session-projector.test.ts](packages/core/test/session-projector.test.ts)
- [packages/core/test/session-prompt.test.ts](packages/core/test/session-prompt.test.ts)
- [packages/core/test/session-runner-message.test.ts](packages/core/test/session-runner-message.test.ts)
- [packages/core/test/session-runner-recorded.test.ts](packages/core/test/session-runner-recorded.test.ts)
- [packages/core/test/session-runner-tool-events.test.ts](packages/core/test/session-runner-tool-events.test.ts)
- [packages/core/test/session-runner.test.ts](packages/core/test/session-runner.test.ts)
- [packages/core/test/session-step.test.ts](packages/core/test/session-step.test.ts)
- [packages/core/test/session-title.test.ts](packages/core/test/session-title.test.ts)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/httpapi-codegen/package.json](packages/httpapi-codegen/package.json)
- [packages/plugin/package.json](packages/plugin/package.json)
- [packages/protocol/openapi.json](packages/protocol/openapi.json)
- [packages/protocol/src/groups/session.ts](packages/protocol/src/groups/session.ts)
- [packages/protocol/test/event.test.ts](packages/protocol/test/event.test.ts)
- [packages/schema/src/event-manifest.ts](packages/schema/src/event-manifest.ts)
- [packages/schema/src/session-event.ts](packages/schema/src/session-event.ts)
- [packages/schema/src/session-message.ts](packages/schema/src/session-message.ts)
- [packages/schema/test/event-manifest.test.ts](packages/schema/test/event-manifest.test.ts)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/src/handlers/session.ts](packages/server/src/handlers/session.ts)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [sdks/vscode/package.json](sdks/vscode/package.json)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural concepts, data structures, and jargon used throughout the OpenCode monorepo. It provides a technical reference linking domain terminology with code entities, services, Effect layers, protocol contracts, and runtime components. The goal is to clarify the intersection of high-level concepts and their concrete implementations across packages like `packages/core`, `packages/ai`, `packages/server`, `packages/tui`, and `packages/app`.

---

## 1. Effect Service and Layer Patterns

OpenCode leverages the `effect` library for structured dependency injection, asynchronous computations, and lifecycle management.

- **Effect Service**: An interface tagged by `Context.Tag` representing a service with defined behavior and state, accessed from the Effect runtime context.
  - *Implementation*: Services define both the interface and a concrete implementation layer.
  - *Example*: `Session.Interface` and `Session.Service` in [packages/core/src/session.ts:124-170]().
- **Layer**: Immutable, composable "blueprints" that produce services with lifecycle management, enabling modular and testable dependency graphs.
  - *Example of assembly and composition* in test layer groups: [packages/core/test/session-create.test.ts:46-64]().
- **LayerNode**: A utility structuring multiple layers into a group for efficient initialization and runtime scoping within app nodes.
  - *Example*: `AppNodeBuilder` uses `LayerNode.group` to assemble runtime layers [packages/core/test/session-create.test.ts:46-64]().

```mermaid
graph TD
  "AppNodeBuilder" -->|"builds with LayerNode.group"| "Database.node"
  "AppNodeBuilder" --> "Bus.node"
  "AppNodeBuilder" --> "Session.node"
  "Session.Service" -->|"resolved via Effect Context"| "SessionStore.Service"
```

Sources: [packages/core/src/session.ts:124-170](), [packages/core/test/session-create.test.ts:46-64]()

---

## 2. Session Subsystem: Inbox, Projector, Compaction, Durable Events, Steer & Handoff

The session subsystem manages conversational state, ensuring reliable event delivery, state projection, compaction, and execution control semantics.

- **Session Inbox**: A durable queue of admitted but not yet projected session inputs and synthesized messages. It ensures messages are processed in order and enables retry, steering, or fork workflows.
  - *Key delivery modes*: `steer` vs `queue` routing as defined in `SessionInboxDelivery` [packages/client/src/promise/generated/types.ts:96-96]().
  - *Key functions/classes*: `SessionInbox` management in [packages/core/src/session/projector.ts:13-16]().
- **Session Projector**: The state updater that consumes persisted durable session events from the inbox and updates session state tables such as `SessionTable` and `SessionMessageTable`. It is the authoritative source for session message histories and state.
  - *Implementation*: `SessionProjector` in [packages/core/src/session/projector.ts:1-30]().
- **Compaction**: Transforming long or costly session history into compressed summaries or specialized "native" provider context representations to fit within model context window constraints.
  - *Types of compaction*: Summary compaction (transforming messages), native compaction (provider-specific caches).
  - *TypeScript Type*: `ProviderCompaction` in [packages/client/src/promise/generated/types.ts:24-24]().
- **Durable Events**: Immutable event entries published to the event bus and persisted in the event log, backing session history, enabling event replay, synchronization, and recovery.
  - *Events*: `SessionEvent` defined and tested in [packages/core/test/session-create.test.ts:31-31]().
- **Steer**: A prompt delivery mechanism where a user message interrupts or adjusts the active execution run immediately rather than waiting behind current tool execution queues.
- **Handoff**: Passing control of an active task, execution state, or subagent context between different agents or model sessions seamlessly.

```mermaid
graph TD
  "UserInput" -->|"placed in"| "SessionInbox"
  "SessionInbox" -->|"consumed by"| "SessionProjector"
  "SessionProjector" -->|"updates"| "SessionTable"
  "SessionProjector" -->|"publishes"| "SessionEvent.DurableEvent"
```

Sources: [packages/core/src/session/projector.ts:1-16](), [packages/client/src/promise/generated/types.ts:24-96](), [packages/core/test/session-create.test.ts:31-31]()

---

## 3. Inference, Gateway & Tool Routing: Sticky Tool Grouping, Zen/Go, and Microcents

The SaaS inference gateway, tool execution engine, and billing subsystems incorporate domain-specific financial and routing concepts.

- **Sticky Tool Grouping**: Grouping tool execution calls or maintaining execution affinity so that related tool chains remain co-located on the same worker or runtime context, minimizing serialization overhead.
- **Zen / Go**: Product tiers and inference gateway modes. Zen supports full features and provider-guided frontier models with Bring-Your-Own-Key (BYOK) or managed keys. Go provides lightweight, optimized, scaled tiers targeting enhanced usage patterns.
  - *Code*: Request handler routing by tier in [packages/protocol/openapi.json:1-50]().
- **Sticky Provider**: A session-aware provider affinity tracker that routes consecutive session requests consistently to the same API provider instance, preserving cache hit ratio and minimizing cold starts.
- **Microcents**: Fine-grained integer units for fractional currency computations, with 100,000,000 microcents per USD dollar, facilitating accurate token cost accounting at scale.
  - *Code*: `Money` in [packages/core/test/session-create.test.ts:7-7]().

```mermaid
graph TD
  "APIEvent" -->|"parses"| "ZenData.list"
  "ZenData.list" -->|"controls routing with"| "StickyProviderTracker"
  "StickyProviderTracker" -->|"uses for accounting"| "Money"
```

Sources: [packages/protocol/openapi.json:1-50](), [packages/core/test/session-create.test.ts:7-7]()

---

## 4. Core Architecture & Runtime Components

- **CodeMode**: A sandboxed JavaScript interpreter environment implemented inside `packages/codemode` that permits safe programmatic script execution. It offers a filtering standard library plus dynamic runtime schema generation for embedded tool runtimes.
  - *Code Location*: `CodeMode` runtime integration in [packages/core/test/session-create.test.ts:28-30]().
- **ACP (Agent Client Protocol)**: A JSON-RPC over stdio protocol implemented in the CLI and IDE integrations including the Zed editor. It manages multi-turn session state, access permissions, agent catalogs, and serves as the basis for IDE-native LLM interaction.
  - *Code Location*: `packages/cli/src/acp`.
- **Leader Key**: A dedicated modifier key mechanism in the TUI keymap system enabling chorded shortcut sequences for efficient terminal navigation and command invocation.
  - *Found in*: `packages/tui` keybinding system and theme context.
- **FOD / node_modules hash**: Fixed-Output Derivation (FOD) hashes computed for the `node_modules` dependency tree. Used in the Nix build system and containerization to guarantee deterministic and reproducible dependency trees for builds, desktop app packaging, and offline caching.
  - *Config files*: `flake.nix`, `nix/hashes.json`, [bun.lock:1-28]().

```mermaid
graph TD
  "ClientPrompt" -->|"executes skill identified by"| "SkillInstructions"
  "SkillInstructions" -->|"loads markdown definitions into"| "QuestionTool"
  "QuestionTool" -->|"runs scripts inside"| "CodeModeEngine"
```

Sources: [packages/core/test/session-create.test.ts:28-30](), [packages/core/test/session-create.test.ts:9-9](), [bun.lock:1-28]()

---

## 5. Extensibility, Models & Ecosystem Terms

- **Catalog**: Centralized registry and metadata catalog for models and providers. It defines capabilities, pricing, variants, and provider policies for client-side resolution.
- **Variant**: Specific model variants or aliases defining behaviors such as reasoning effort, prompt styles, or experimental capabilities.
- **Skills**: Modular, markdown-defined semantic extensions (`SKILL.md` files) that expand agent behavior and intent handling in sessions. Skills are dynamically discovered and integrated into session agents.
  - *Types*: `Skill` schema in [packages/core/test/session-create.test.ts:9-9]().
- **Subagent**: Child agent tasks spawned within a session with isolated lifetimes, permissions, and capabilities for delegation of complex or multi-step user requests.
- **Patchmark**: A markdown parser used for rendering session content, particularly for displaying diffs, code highlighting, and structured patches.
- **GUI Plugins**: Extensible UI components loaded into the graphical client (`packages/app`) via `packages/gui-plugins` to provide additional functionality, such as browser automation, terminal integration, review panels, or artifact views.
  - *Code Location*: `packages/gui-plugins`.
- **Process Daemon**: A robust background service (implemented in Rust in `packages/process-daemon` and integrated via core persistent-pty bindings) providing persistent PTY and process supervision across client disconnects and desktop sidecar restarts.
- **DataSyncWorkflow**: A Cloudflare Workflow defined across `packages/data` and supporting workers that orchestrates usage aggregates read from R2 SQL and synchronized to downstream data warehouses like PlanetScale on automated schedules.

---

## Natural Language to Code Entity Mapping Diagrams

### Diagram 1: Core Runtime & Protocol Entities
```mermaid
graph TD
  subgraph Natural_Language_Space
    UserInput["User Input"]
    ReceivedEvent["Durable Event"]
    Interpreter["CodeMode Interpreter"]
    CLIProtocol["ACP Protocol"]
    KeyBinding["Leader Key"]
  end

  subgraph Code_Entity_Space
    SessionInbox["SessionInbox (packages/core/src/session/inbox.ts)"]
    SessionEvent["SessionEvent (packages/core/src/session/event.ts)"]
    CodeModeInstructionsClass["SessionStore (packages/core/test/session-create.test.ts)"]
    ACPSDK["ACP Integration (packages/cli/src/acp)"]
    LeaderKeyModel["Leader Key (packages/tui)"]
  end

  UserInput --> SessionInbox
  ReceivedEvent --> SessionEvent
  Interpreter --> CodeModeInstructionsClass
  CLIProtocol --> ACPSDK
  KeyBinding --> LeaderKeyModel
```

Sources: [packages/core/src/session/projector.ts:1-30](), [packages/core/test/session-create.test.ts:7-31]()

### Diagram 2: Gateway, Ecosystem & Infrastructure Entities
```mermaid
graph TD
  subgraph Natural_Language_Space
    InferenceProvider["Zen / Go Inference"]
    BillingUnits["Microcents"]
    SkillExtension["Skill (SKILL.md)"]
    AgentExtension["Subagent"]
    GUICustomization["GUI Plugins"]
    DependencyManagement["FOD / node_modules hash"]
    ModelRegistry["Catalog"]
    ProcessDaemonTerm["Process Daemon"]
    SyncWorkflowTerm["DataSyncWorkflow"]
  end

  subgraph Code_Entity_Space
    ZenHandler["Zen Gateway Handler (packages/protocol/openapi.json)"]
    MoneyType["Money (packages/core/test/session-create.test.ts)"]
    SkillInstructionsClass["Skill (packages/core/test/session-create.test.ts)"]
    QuestionToolClass["SessionExecution (packages/core/test/session-create.test.ts)"]
    GUIPackage["GUI Plugins (packages/gui-plugins)"]
    BunLockfile["bun.lock"]
    CatalogDependency["Catalog Service"]
    ProcessDaemonPkg["packages/process-daemon"]
    DataSyncPkg["packages/data"]
  end

  InferenceProvider --> ZenHandler
  ZenHandler --> MoneyType
  BillingUnits --> MoneyType
  SkillExtension --> SkillInstructionsClass
  AgentExtension --> QuestionToolClass
  GUICustomization --> GUIPackage
  DependencyManagement --> BunLockfile
  ModelRegistry --> CatalogDependency
  ProcessDaemonTerm --> ProcessDaemonPkg
  SyncWorkflowTerm --> DataSyncPkg
```

Sources: [packages/core/test/session-create.test.ts:7-31](), [packages/protocol/openapi.json:1-50](), [bun.lock:1-28]()

---

## Session Data Flow Diagram

```mermaid
graph TD
  UserInput["User Input (unpromoted)"] --> Inbox["Session Inbox (durable queue)"]
  SyntheticMsgs["Synthetic Messages / Controls"] --> Inbox
  Inbox --> Projector["Session Projector (event handler)"]
  Projector --> EventBus["SessionEvent Bus (durable events)"]
  EventBus --> EventLog["Event Log / DB Persistence"]
  Projector --> StateTables["SessionTable, SessionMessageTable"]
  StateTables --> ContextWindow["Context Window for LLM"]
  ContextWindow -->|compaction triggers| Compactor["Session Compaction Engine"]
  Compactor --> Inbox["adds summary / native compaction tasks to inbox"]
```

Sources: [packages/core/src/session/projector.ts:1-30](), [packages/client/src/promise/generated/types.ts:24-24](), [packages/core/test/session-create.test.ts:31-31]()

---

This glossary page connects OpenCode domain terms with the underlying code implementations to aid contributors and developers in understanding system design and codebase structure. It is continually updated as the repository evolves to maintain accuracy and coverage.