<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 8 CLI (`rig`) · fetched 2026-11-13 -->

# CLI (`rig`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [context7.json](context7.json)
- [docs/as-built/cli-reference.md](docs/as-built/cli-reference.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/heartbeat.ts](packages/cli/src/commands/heartbeat.ts)
- [packages/cli/src/commands/tui.ts](packages/cli/src/commands/tui.ts)
- [packages/cli/src/front-door.ts](packages/cli/src/front-door.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/version.ts](packages/cli/src/version.ts)
- [packages/cli/test/front-door.test.ts](packages/cli/test/front-door.test.ts)
- [packages/cli/test/heartbeat.test.ts](packages/cli/test/heartbeat.test.ts)
- [packages/cli/test/index.test.ts](packages/cli/test/index.test.ts)
- [packages/daemon/package.json](packages/daemon/package.json)
- [packages/daemon/src/domain/applied-launch-observation-store.ts](packages/daemon/src/domain/applied-launch-observation-store.ts)
- [packages/daemon/src/domain/permission-drift-observer.ts](packages/daemon/src/domain/permission-drift-observer.ts)
- [packages/daemon/test/applied-launch-observation-store.test.ts](packages/daemon/test/applied-launch-observation-store.test.ts)
- [packages/daemon/test/permission-drift-observer.test.ts](packages/daemon/test/permission-drift-observer.test.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [scripts/check-first-run-references.mjs](scripts/check-first-run-references.mjs)
- [scripts/check-first-run-references.test.mjs](scripts/check-first-run-references.test.mjs)

</details>



The CLI package (`packages/cli`) serves as the primary local control interface for OpenRig, exposing command-line verbs, TUI invocation, and HTTP client communication with the OpenRig daemon [docs/as-built/cli-reference.md:1-127] [packages/cli/src/index.ts:1-92]. It handles program initialization via `Commander.js` [packages/cli/src/index.ts:1-3], interactive TTY routing through the front door [packages/cli/src/front-door.ts:1-12], and remote execution across managed topologies.

Sources: `docs/as-built/cli-reference.md:1-127` [docs/as-built/cli-reference.md:1-127]`, `packages/cli/src/index.ts:1-92` [packages/cli/src/index.ts:1-92]`, `packages/cli/src/front-door.ts:1-12` [packages/cli/src/front-door.ts:1-12]()

---

## Program Architecture and Front Door

The CLI entry point [packages/cli/src/index.ts:1-1] constructs the main Commander program [packages/cli/src/index.ts:2-2], registering dozens of subcommands ranging from lifecycle management (`start`, `stop`, `daemon`) to execution (`up`, `down`, `bind`) and discovery [docs/as-built/cli-reference.md:51-76]. 

When invoked without arguments, the bare `rig` command triggers a TTY-aware front door [packages/cli/src/front-door.ts:1-12]. This mechanism evaluates both `stdin` and `stdout` streams; if either is redirected or piped, ownership is declined and the CLI falls back to printing usage instructions immediately without hanging scripts [packages/cli/src/front-door.ts:70-80]. Otherwise, it probes daemon health and routes the operator into the terminal user interface or crash-cart cockpit [packages/cli/src/front-door.ts:108-124].

Title: CLI Front-Door and Program Wiring Architecture
```mermaid
graph TD
    UserInput["User Invokes CLI"] --> Entry["packages/cli/src/index.ts"]
    Entry --> Commander["Command (commander)"]
    Commander --> BareCheck{"Bare 'rig' invocation?"}
    BareCheck -- "Yes (TTY Active)" --> FrontDoor["front-door.ts runFrontDoor()"]
    BareCheck -- "No / Subcommand" --> Subcommand["Execute Registered Command Action"]
    FrontDoor --> TTYCheck{"Streams are TTY?"}
    TTYCheck -- "Piped / Redirected" --> Fallback["Fast Usage Print & Exit"]
    TTYCheck -- "Both TTY" --> Probe["front-door.ts probeFrontDoor()"]
    Probe --> TUI["Launch TUI / packages/tui"]
```
Sources: `packages/cli/src/index.ts:1-92` [packages/cli/src/index.ts:1-92]`, `packages/cli/src/front-door.ts:1-155` [packages/cli/src/front-door.ts:1-155]()

---

## Subsystem Overview and Child Navigation

The CLI package is organized around command groups that map directly to daemon capabilities, remote HTTP endpoints, and local storage state [docs/as-built/cli-reference.md:51-76]. 

Title: CLI Verb Dispatch and Daemon Routing Architecture
```mermaid
graph LR
    CLI["CLI Binary (rig)"] --> CmdSurface["Command Surface (8.1)"]
    CLI --> Lifecycle["Daemon Lifecycle (8.2)"]
    CLI --> Introspection["Introspection Verbs (8.3)"]
    CLI --> ConfigSettings["Config & Settings (8.4)"]
    CLI --> DiscoveryClaim["Discovery & Binding (8.5)"]
    
    CmdSurface --> DaemonClient["DaemonClient HTTP Client"]
    Lifecycle --> DaemonProcess["Background Daemon Process"]
    Introspection --> PsWhoami["ps, whoami, health Endpoints"]
    ConfigSettings --> ConfigStore["ConfigStore & SettingsStore"]
    DiscoveryClaim --> ClaimService["Claim & Topology Converge"]
```
Sources: `docs/as-built/cli-reference.md:51-76` [docs/as-built/cli-reference.md:51-76]`, `packages/cli/src/index.ts:93-148` [packages/cli/src/index.ts:93-148]()

---

### 8.1 Command Surface and Daemon Client

The command surface establishes how Commander parses options, manages binary wrappers, handles network errors, and formats outputs for human operators or automated agents (`--json`) [docs/as-built/cli-reference.md:30-50]. The embedded `DaemonClient` manages HTTP communication, injecting required authentication headers and formatting requests to the Hono daemon [packages/cli/src/front-door.ts:17-21]. 

For deep technical details on argument registration, bin-wrapper logic, and TTY routing, see [Command Surface and Daemon Client](#8.1).

Sources: `docs/as-built/cli-reference.md:30-50` [docs/as-built/cli-reference.md:30-50]`, `packages/cli/src/index.ts:1-92` [packages/cli/src/index.ts:1-92]`, `packages/cli/src/front-door.ts:17-21` [packages/cli/src/front-door.ts:17-21]()

---

### 8.2 Daemon Lifecycle Commands

Verbs such as `rig start`, `rig daemon`, and `rig stop` manage the background lifecycle of the local OpenRig control plane. These commands govern start locks, bind provenance, process identification files, and graceful shutdown outcomes.

For deep technical details on daemon initialization and process coordination, see [Daemon Lifecycle Commands](#8.2).

Sources: `packages/cli/src/index.ts:5-5` [packages/cli/src/index.ts:5-5]`, `packages/cli/src/index.ts:46-46` [packages/cli/src/index.ts:46-46]()

---

### 8.3 Introspection Verbs: `ps`, `whoami`, `status`, `health`

Introspection verbs query the state of running seats, nodes, and daemon health. Commands like `rig ps` project compact seat summaries, while `whoami` inspects the active agent session context, and `health` diagnoses upstream connection or container faults [docs/as-built/cli-reference.md:66-75].

For deep technical details on introspection projections and diagnostics, see [Introspection Verbs: ps, whoami, status, health](#8.3).

Sources: `docs/as-built/cli-reference.md:66-75` [docs/as-built/cli-reference.md:66-75]`, `packages/cli/src/index.ts:28-28` [packages/cli/src/index.ts:28-28]`, `packages/cli/src/index.ts:56-57` [packages/cli/src/index.ts:56-57]`, `packages/cli/src/index.ts:73-73` [packages/cli/src/index.ts:73-73]()

---

### 8.4 Config and Settings

The `rig config` verb and settings commands interact with local configuration storage. They manage precedence rules between `ConfigStore` and `SettingsStore`, validate keys, and maintain UI settings parity.

For deep technical details on configuration hierarchies and storage precedence, see [Config and Settings](#8.4).

Sources: `packages/cli/src/index.ts:50-50` [packages/cli/src/index.ts:50-50]()

---

### 8.5 Discovery, Claim and Binding

Discovery and binding commands (`rig discover`, `rig bind`, `rig claim`) orchestrate peer discovery, session reconciliation, and topology convergence. They interface with the daemon's claim service to map unassigned workloads to available seats [docs/as-built/cli-reference.md:67-73].

For deep technical details on discovery overlays and binding convergence, see [Discovery, Claim and Binding](#8.5).

Sources: `docs/as-built/cli-reference.md:67-73` [docs/as-built/cli-reference.md:67-73]`, `packages/cli/src/index.ts:17-19` [packages/cli/src/index.ts:17-19]`, `packages/cli/src/index.ts:62-62` [packages/cli/src/index.ts:62-62]`, `packages/cli/src/index.ts:74-75` [packages/cli/src/index.ts:74-75]()

---

