<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · page 5 CLI & Terminal Experience · fetched 2026-11-19 -->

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

