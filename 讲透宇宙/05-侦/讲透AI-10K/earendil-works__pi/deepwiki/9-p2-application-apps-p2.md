<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 9 p2 Application (apps/p2) · fetched 2026-11-19 -->

# p2 Application (apps/p2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/p2/README.md](apps/p2/README.md)
- [apps/p2/docs/p2-notes.md](apps/p2/docs/p2-notes.md)
- [apps/p2/plugins/chat/contract.ts](apps/p2/plugins/chat/contract.ts)
- [apps/p2/plugins/chat/worker.ts](apps/p2/plugins/chat/worker.ts)
- [apps/p2/plugins/conversations/contract.ts](apps/p2/plugins/conversations/contract.ts)
- [apps/p2/plugins/conversations/worker.ts](apps/p2/plugins/conversations/worker.ts)
- [apps/p2/plugins/familiar/style.css](apps/p2/plugins/familiar/style.css)
- [apps/p2/plugins/sessions/contract.web.tsx](apps/p2/plugins/sessions/contract.web.tsx)
- [apps/p2/plugins/sessions/sidebar/ListPage.tsx](apps/p2/plugins/sessions/sidebar/ListPage.tsx)
- [apps/p2/plugins/sessions/sidebar/Row.tsx](apps/p2/plugins/sessions/sidebar/Row.tsx)
- [apps/p2/plugins/sessions/sidebar/Sidebar.tsx](apps/p2/plugins/sessions/sidebar/Sidebar.tsx)
- [apps/p2/plugins/sessions/sidebar/model.ts](apps/p2/plugins/sessions/sidebar/model.ts)
- [apps/p2/plugins/sessions/sidebar/style.css](apps/p2/plugins/sessions/sidebar/style.css)
- [apps/p2/plugins/sessions/web.tsx](apps/p2/plugins/sessions/web.tsx)
- [apps/p2/plugins/subagents/tools.ts](apps/p2/plugins/subagents/tools.ts)
- [apps/p2/src/hosts/server.ts](apps/p2/src/hosts/server.ts)
- [apps/p2/src/hosts/web.ts](apps/p2/src/hosts/web.ts)
- [apps/p2/src/hosts/web/main.tsx](apps/p2/src/hosts/web/main.tsx)
- [apps/p2/src/hosts/worker.ts](apps/p2/src/hosts/worker.ts)
- [apps/p2/src/runtime/worker.ts](apps/p2/src/runtime/worker.ts)
- [apps/p2/src/web/transcript.ts](apps/p2/src/web/transcript.ts)
- [apps/p2/test/p2/conversations.test.ts](apps/p2/test/p2/conversations.test.ts)
- [apps/p2/test/p2/harness-cwd.test.ts](apps/p2/test/p2/harness-cwd.test.ts)
- [apps/p2/test/p2/harness-requests.test.ts](apps/p2/test/p2/harness-requests.test.ts)
- [apps/p2/test/p2/helpers.ts](apps/p2/test/p2/helpers.ts)
- [apps/p2/test/p2/relocate-worker.test.ts](apps/p2/test/p2/relocate-worker.test.ts)
- [apps/p2/test/p2/sidebar-model.test.ts](apps/p2/test/p2/sidebar-model.test.ts)
- [apps/p2/test/p2/telemetry-off.test.ts](apps/p2/test/p2/telemetry-off.test.ts)
- [apps/p2/test/p2/telemetry.test.ts](apps/p2/test/p2/telemetry.test.ts)
- [apps/p2/test/p2/ui-sidebar.test.ts](apps/p2/test/p2/ui-sidebar.test.ts)

</details>



## Purpose and scope

`p2` is an experimental, self-hosted Pi Durable UI built from independent Chord plugins. It runs on Chord v2 and combines a server, web client, TUI client, and session workers; its APIs, data formats, and support status may change without notice. The server and its workers have full agent and shell control on that server, so this is not server-side filesystem isolation. [apps/p2/README.md:3-10]() [apps/p2/docs/p2-notes.md:3-5]()

This parent page maps the app’s major areas and operational entry points. For component-level implementation details, see the linked child pages. [apps/p2/README.md:26-26]()

Sources: [apps/p2/README.md:3-10]() [apps/p2/README.md:26-26]() [apps/p2/docs/p2-notes.md:3-5]()

## p2 Hosts, Runtime, and Session Workers

The server host accepts HTTP and WebSocket connections, loads server facets, and routes `session:` hosts to session workers. `startServer` accepts configuration including the data directory, port, plugin selection, web serving, development mode, and worker idle timeout. [apps/p2/src/hosts/server.ts:1-1] [apps/p2/src/hosts/server.ts:84-108] [apps/p2/src/hosts/server.ts:143-151]()

For the host and runtime boundaries, worker lifecycle, development supervisor, reload, migration, and cloud bundle, see [p2 Hosts, Runtime, and Session Workers](#9.1). [apps/p2/src/hosts/server.ts:1-1] [apps/p2/docs/p2-notes.md:70-71]()

Sources: [apps/p2/src/hosts/server.ts:1-1]() [apps/p2/src/hosts/server.ts:84-108]() [apps/p2/src/hosts/server.ts:143-151]() [apps/p2/docs/p2-notes.md:70-71]()

## p2 Plugin Architecture

The server’s plugin selection defaults to built-ins, and `P2Server.reload` builds plugins and rolls them out to the server and running workers. The web client starts with a core facet and plugin-provided web scripts; Chord’s web surface builds and serves the page bundle. [apps/p2/src/hosts/server.ts:84-91] [apps/p2/src/hosts/server.ts:110-118] [apps/p2/src/hosts/web/main.tsx:1-5] [apps/p2/src/hosts/web/main.tsx:84-89]()

For the `@p2/app/v1` API, facets, contracts, schemas, loading, and the built-in plugin suite, see [p2 Plugin Architecture](#9.2). [apps/p2/src/hosts/server.ts:59-66]()

Sources: [apps/p2/src/hosts/server.ts:59-66]() [apps/p2/src/hosts/server.ts:84-91]() [apps/p2/src/hosts/server.ts:110-118]() [apps/p2/src/hosts/web/main.tsx:1-5]() [apps/p2/src/hosts/web/main.tsx:84-89]()

## p2 Web UI

The web client is a React page started by `startP2Page`. It connects to the server’s `/chord` WebSocket route, starts the Chord page runtime with p2’s API modules and core facet, and renders the app through the `Slot` named `app`. [apps/p2/src/hosts/web/main.tsx:64-89] [apps/p2/src/hosts/web/main.tsx:106-123]()

Web pages follow plugin scripts and can apply plugin updates in place; a change to the base bundle requires a page reload. For the React client, layout, chat, composer, transcript, rendering, and mobile behavior, see [p2 Web UI](#9.3). [apps/p2/src/hosts/web/main.tsx:1-5] [apps/p2/docs/p2-notes.md:50-55]()

Sources: [apps/p2/src/hosts/web/main.tsx:1-5]() [apps/p2/src/hosts/web/main.tsx:64-89]() [apps/p2/src/hosts/web/main.tsx:106-123]() [apps/p2/docs/p2-notes.md:50-55]()

## p2 TUI Client

The TUI launcher polls p2’s own TUI bundle. Its downloaded facets run in a locked-down Node worker on the visitor’s machine; the trusted bootstrap handles permission drops before importing the bundle. The documented design accepts denial of service and uses V8 limits and a watchdog as mitigations, rather than an OS sandbox. [apps/p2/docs/p2-notes.md:14-19] [apps/p2/docs/p2-notes.md:60-63]()

For the TUI client, worker runtime, sandbox boundary, transport, and client API, see [p2 TUI Client](#9.4). [apps/p2/docs/p2-notes.md:14-19]()

Sources: [apps/p2/docs/p2-notes.md:14-19]() [apps/p2/docs/p2-notes.md:60-63]()

## p2 Sessions, Conversations, and Tree

The sessions UI composes session data with conversation trees, subagent information, search, projects, and status. Its sidebar displays conversations as a tree beneath a session and subagents as a list. [apps/p2/plugins/sessions/web.tsx:1-3] [apps/p2/plugins/sessions/web.tsx:45-55] [apps/p2/plugins/sessions/sidebar/Row.tsx:1-5]()

The chat worker connects conversations to the durable harness and updates worker status as work starts or ends. For session lifecycle, conversations, branching, search, sharing, and workflows, see [p2 Sessions, Conversations, and Tree](#9.5). [apps/p2/plugins/chat/worker.ts:49-59] [apps/p2/plugins/chat/worker.ts:170-183]()

Sources: [apps/p2/plugins/sessions/web.tsx:1-3]() [apps/p2/plugins/sessions/web.tsx:45-55]() [apps/p2/plugins/sessions/sidebar/Row.tsx:1-5]() [apps/p2/plugins/chat/worker.ts:49-59]() [apps/p2/plugins/chat/worker.ts:170-183]()

## p2 Agents, Subagents, and Tools

The app’s chat worker integrates with `@earendil-works/pi-durable` and the p2 worker API. The conversations plugin exposes a tool for messaging and managing other top-level sessions, while the subagents plugin defines persistent background tasks and message delivery. [apps/p2/plugins/chat/worker.ts:5-21] [apps/p2/plugins/conversations/worker.ts:57-89] [apps/p2/plugins/subagents/tools.ts:1-3] [apps/p2/plugins/subagents/tools.ts:43-58]()

For agent execution, subagents, tools, nested calls, and locations, see [p2 Agents, Subagents, and Tools](#9.6). [apps/p2/plugins/conversations/worker.ts:57-89] [apps/p2/plugins/subagents/tools.ts:43-58]()

Sources: [apps/p2/plugins/chat/worker.ts:5-21]() [apps/p2/plugins/conversations/worker.ts:57-89]() [apps/p2/plugins/subagents/tools.ts:1-3]() [apps/p2/plugins/subagents/tools.ts:43-58]()

## p2 Environments and Gondolin Sandboxes

Execution environments and Gondolin sandboxing are part of the p2 plugin suite. The app documentation identifies remote environments and SSH key management as owner-facing features; the detailed configuration and sandbox implementation are covered in the environment child page. [apps/p2/README.md:98-100]()

For environment configuration, remote SSH environments, and Gondolin, see [p2 Environments and Gondolin Sandboxes](#9.7). [apps/p2/README.md:98-100]()

Sources: [apps/p2/README.md:98-100]()

## p2 Terminals and Ghostty

The server accepts HTTP and WebSocket connections, and p2 documents an optional `P2_TERMINAL_DAEMON` setting for a local `pi-env` daemon binary. The terminal plugin and its rendering and streaming details are covered in the child page. [apps/p2/src/hosts/server.ts:1-1] [apps/p2/docs/p2-notes.md:37-37]()

For terminal services, Ghostty rendering, and PTY streaming, see [p2 Terminals and Ghostty](#9.8). [apps/p2/docs/p2-notes.md:37-37]()

Sources: [apps/p2/src/hosts/server.ts:1-1]() [apps/p2/docs/p2-notes.md:37-37]()

## p2 Files, Artifacts, and Workspace

The server host imports Chord’s `filesFacet`; p2 also documents a data directory that contains server and session data. File operations, artifacts, and workspace behavior are covered in the child page. [apps/p2/src/hosts/server.ts:9-15] [apps/p2/docs/p2-notes.md:28-30]()

For upload and download, workspace files, artifact previews, and archive or migration workflows, see [p2 Files, Artifacts, and Workspace](#9.9). [apps/p2/src/hosts/server.ts:9-15] [apps/p2/docs/p2-notes.md:28-30]()

Sources: [apps/p2/src/hosts/server.ts:9-15]() [apps/p2/docs/p2-notes.md:28-30]()

## p2 Radius, Owner Access, and MCP

The data directory includes configuration files such as `auth.json`, `radius.json`, and `mcp.json`. The app supports owner sign-in and owner links; its README distinguishes owner access from guest sharing and documents Radius as a separate authenticated transport. [apps/p2/docs/p2-notes.md:28-37] [apps/p2/README.md:35-47] [apps/p2/README.md:73-77]()

For Radius integration, owner access, port forwarding, and the p2 MCP plugin, see [p2 Radius, Owner Access, and MCP](#9.10). [apps/p2/README.md:73-77]()

Sources: [apps/p2/docs/p2-notes.md:28-37]() [apps/p2/README.md:35-47]() [apps/p2/README.md:73-77]()

## p2 Discord Bridge and macOS App

The README describes Discord setup through the UI and linking a session to a channel. The Discord bridge and the Swift macOS wrapper are covered in [p2 Discord Bridge and macOS App](#9.11). [apps/p2/README.md:102-103]()

Sources: [apps/p2/README.md:102-103]()

## p2 Operational Overview

The documented local run uses Node 22.19 or later, the monorepo’s installed dependencies and model data, and `npm start` from `apps/p2`. By default, p2 listens on `127.0.0.1:8788` and stores data in `~/.pi/p2`; `P2_FAKE=1` selects a fake provider for demos, but tools still operate on real files. [apps/p2/README.md:12-25]()

A new browser user signs in with the startup token. The server listens on loopback; exposing the UI through a tunnel or reverse proxy requires configuring allowed hostnames and using an owner link. [apps/p2/README.md:23-25] [apps/p2/README.md:53-67]()

Sources: [apps/p2/README.md:12-25]() [apps/p2/README.md:23-25]() [apps/p2/README.md:53-67]()

### Environment Variables

| Variable | Default | Meaning |
|---|---|---|
| `P2_DATA_DIR` | `~/.pi/p2` | Data directory containing `server/`, `sessions/<id>/`, and configuration files including `settings.json`, `models.json`, `envs.json`, `projects.json`, `mcp.json`, `mcp-auth.json`, `auth.json`, `radius.json`, and `forwards.json`. [apps/p2/docs/p2-notes.md:28-30]() |
| `PORT` | `8788` | Listen port; p2 listens on loopback by default. [apps/p2/docs/p2-notes.md:28-31]() |
| `P2_FAKE` | unset | Set to `1` to use the faux provider for demos and tests. [apps/p2/docs/p2-notes.md:28-32]() |
| `P2_IDLE_MS` | `300000` | Idle time before a session worker stops. [apps/p2/docs/p2-notes.md:33-33]() |
| `P2_PROVIDER`, `P2_MODEL` | unset | Default model for new sessions after the `settings.json` default; provide both or neither. [apps/p2/docs/p2-notes.md:34-34]() |
| `P2_RADIUS` | unset | Set to `0` to disable the outbound Radius brain connection. [apps/p2/docs/p2-notes.md:35-35]() |
| `PI_RADIUS_GATEWAY` | production Radius | Gateway selected by `npm run radius:login`. [apps/p2/docs/p2-notes.md:36-36]() |
| `P2_TERMINAL_DAEMON` | unset | Optional local `pi-env` daemon binary; otherwise release or development builds from `packages/env` are used. [apps/p2/docs/p2-notes.md:37-37]() |

Sources: [apps/p2/docs/p2-notes.md:28-37]()

### Development Workflow

`npm run dev` watches plugins and supervises runtime restarts. Under `npm start`, code changes take effect only after a restart. The README points to the development notes for development mode and testing. [apps/p2/docs/p2-notes.md:70-71] [apps/p2/README.md:23-26]()

For the development supervisor, reload, data migration, and cloud bundle workflow, see [p2 Hosts, Runtime, and Session Workers](#9.1). [apps/p2/docs/p2-notes.md:64-71]()

Sources: [apps/p2/docs/p2-notes.md:64-71]() [apps/p2/README.md:23-26]()

### HTTP Routes

The HTTP and WebSocket server is implemented in `src/hosts/server.ts`. The web page connects through `/chord`; the web host serves the page, plugin scripts under `/_chord/web/…`, and the base bundle at `/_chord/web/base`. The TUI launcher polls `/__p2_tui`. [apps/p2/src/hosts/server.ts:1-1] [apps/p2/src/hosts/web/main.tsx:64-89] [apps/p2/docs/p2-notes.md:47-63] [apps/p2/docs/p2-notes.md:60-63]()

The sign-in flow uses the startup token, and owner links are opened at `/owner`. [apps/p2/README.md:23-23] [apps/p2/README.md:66-71]()

Sources: [apps/p2/src/hosts/server.ts:1-1]() [apps/p2/src/hosts/web/main.tsx:64-89]() [apps/p2/docs/p2-notes.md:47-63]() [apps/p2/docs/p2-notes.md:60-63]() [apps/p2/README.md:23-23]() [apps/p2/README.md:66-71]()

### Data Directories

The default data directory is `~/.pi/p2`, configurable through `P2_DATA_DIR`. The documented layout includes `server/` and `sessions/<id>/`, plus application settings and credentials such as `auth.json`, `radius.json`, and `mcp.json`. [apps/p2/docs/p2-notes.md:28-30]()

The server resolves its data directory from `ServerOptions.dataDir`, then `P2_DATA_DIR`, then the default under the user’s home directory. [apps/p2/src/hosts/server.ts:143-151]()

Sources: [apps/p2/docs/p2-notes.md:28-30]() [apps/p2/src/hosts/server.ts:143-151]()

## p2 Architecture Diagram

Title: p2 request and session architecture

```mermaid
flowchart LR
    browser["Web browser"] -->|"WebSocket /chord"| server["src/hosts/server.ts startServer"]
    tui["TUI launcher"] -->|"TUI bundle /__p2_tui"| server
    server -->|"web surface"| web["src/hosts/web/main.tsx startP2Page"]
    server -->|"session: host routing"| workers["src/hosts/session-workers.ts SessionWorkers"]
    workers --> chat["plugins/chat/worker.ts"]
    chat --> durable["@earendil-works/pi-durable Harness"]
    chat --> sessions["plugins/sessions/contract.ts Sessions"]
    chat --> conversations["plugins/conversations/contract.ts Conversations"]
    server --> plugins["src/hosts/plugins.ts createP2Plugins"]
    plugins --> api["@p2/app/v1"]
    server --> data["P2_DATA_DIR"]
```

Sources: [apps/p2/src/hosts/server.ts:1-1]() [apps/p2/src/hosts/server.ts:17-29]() [apps/p2/src/hosts/server.ts:59-75]() [apps/p2/src/hosts/web/main.tsx:64-89]() [apps/p2/plugins/chat/worker.ts:5-21]() [apps/p2/plugins/chat/worker.ts:49-59]() [apps/p2/plugins/conversations/contract.ts:71-106]() [apps/p2/docs/p2-notes.md:28-30]()

## p2 Code Entity Map

Title: p2 product areas and code entry points

```mermaid
flowchart TD
    app["apps/p2"] --> server["src/hosts/server.ts startServer"]
    app --> web["src/hosts/web/main.tsx startP2Page"]
    app --> sessionWorkers["src/hosts/session-workers.ts SessionWorkers"]
    app --> plugins["plugins/"]
    app --> runtime["src/runtime/"]
    server --> reload["P2Server.reload"]
    server --> webSurface["Chord webSurface"]
    web --> appSlot["Slot name app"]
    plugins --> chat["plugins/chat/worker.ts"]
    plugins --> conversations["plugins/conversations/worker.ts"]
    conversations --> broker["ConversationBroker"]
    conversations --> contract["Conversations"]
    plugins --> subagents["plugins/subagents/tools.ts"]
    subagents --> reporter["p2.subagent-reporter"]
    app --> dataDir["P2_DATA_DIR"]
    dataDir --> serverDir["server/"]
    dataDir --> sessionsDir["sessions/<id>/"]
```

Sources: [apps/p2/src/hosts/server.ts:84-118]() [apps/p2/src/hosts/server.ts:143-151]() [apps/p2/src/hosts/server.ts:59-75]() [apps/p2/src/hosts/web/main.tsx:106-123]() [apps/p2/plugins/chat/worker.ts:170-183]() [apps/p2/plugins/conversations/contract.ts:71-106]() [apps/p2/plugins/conversations/worker.ts:123-130]() [apps/p2/plugins/subagents/tools.ts:43-58]() [apps/p2/plugins/subagents/tools.ts:159-165]() [apps/p2/docs/p2-notes.md:28-30]()

## Further p2 topics

- For the plugin system and built-in plugin tour, see [p2 Plugin Architecture](#9.2). [apps/p2/src/hosts/server.ts:59-66]()
- For the React client, see [p2 Web UI](#9.3). [apps/p2/src/hosts/web/main.tsx:64-89]()
- For the sandboxed terminal client, see [p2 TUI Client](#9.4). [apps/p2/docs/p2-notes.md:14-19]()
- For sessions and conversation history, see [p2 Sessions, Conversations, and Tree](#9.5). [apps/p2/plugins/sessions/sidebar/Row.tsx:1-5]()
- For agents, subagents, and tools, see [p2 Agents, Subagents, and Tools](#9.6). [apps/p2/plugins/subagents/tools.ts:43-58]()
- For execution environments, see [p2 Environments and Gondolin Sandboxes](#9.7). [apps/p2/README.md:98-100]()
- For terminals, see [p2 Terminals and Ghostty](#9.8). [apps/p2/docs/p2-notes.md:37-37]()
- For files and artifacts, see [p2 Files, Artifacts, and Workspace](#9.9). [apps/p2/src/hosts/server.ts:9-15]()
- For Radius, owner access, and MCP, see [p2 Radius, Owner Access, and MCP](#9.10). [apps/p2/README.md:73-77]()
- For Discord and the macOS wrapper, see [p2 Discord Bridge and macOS App](#9.11). [apps/p2/README.md:102-103]()

Sources: [apps/p2/src/hosts/server.ts:59-66]() [apps/p2/src/hosts/web/main.tsx:64-89]() [apps/p2/docs/p2-notes.md:14-19]() [apps/p2/plugins/sessions/sidebar/Row.tsx:1-5]() [apps/p2/plugins/subagents/tools.ts:43-58]() [apps/p2/README.md:98-100]() [apps/p2/docs/p2-notes.md:37-37]() [apps/p2/src/hosts/server.ts:9-15]() [apps/p2/README.md:73-77]() [apps/p2/README.md:102-103]()

---

