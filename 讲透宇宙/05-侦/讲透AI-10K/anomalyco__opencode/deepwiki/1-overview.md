<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 1 Overview · fetched 2026-11-19 -->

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

