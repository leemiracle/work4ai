<!-- source: DeepWiki mcp.deepwiki.com · repo OrchestratorInc/agent-orchestrator · page 2 Backend Daemon · fetched 2026-11-16 -->

# Backend Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/go.mod](backend/go.mod)
- [backend/go.sum](backend/go.sum)
- [backend/internal/config/config.go](backend/internal/config/config.go)
- [backend/internal/config/config_test.go](backend/internal/config/config_test.go)
- [backend/internal/daemon/tracker_intake_wiring.go](backend/internal/daemon/tracker_intake_wiring.go)
- [backend/internal/httpd/log.go](backend/internal/httpd/log.go)
- [backend/internal/httpd/log_test.go](backend/internal/httpd/log_test.go)
- [backend/internal/httpd/recover.go](backend/internal/httpd/recover.go)
- [backend/internal/httpd/server.go](backend/internal/httpd/server.go)
- [backend/internal/httpd/server_test.go](backend/internal/httpd/server_test.go)
- [backend/internal/runfile/rename_windows.go](backend/internal/runfile/rename_windows.go)
- [backend/internal/runfile/runfile.go](backend/internal/runfile/runfile.go)
- [backend/internal/runfile/runfile_test.go](backend/internal/runfile/runfile_test.go)
- [backend/internal/service/systeminstall/agentplans.go](backend/internal/service/systeminstall/agentplans.go)
- [backend/internal/service/systeminstall/agentplans_test.go](backend/internal/service/systeminstall/agentplans_test.go)
- [backend/internal/service/systeminstall/systeminstall.go](backend/internal/service/systeminstall/systeminstall.go)
- [backend/internal/service/systeminstall/systeminstall_test.go](backend/internal/service/systeminstall/systeminstall_test.go)
- [backend/internal/workspacewatch/descriptors_test.go](backend/internal/workspacewatch/descriptors_test.go)
- [backend/main.go](backend/main.go)
- [frontend/src/docs/content/configuration/index.mdx](frontend/src/docs/content/configuration/index.mdx)
- [frontend/src/docs/content/configuration/projects.mdx](frontend/src/docs/content/configuration/projects.mdx)
- [frontend/src/docs/content/plugins/index.mdx](frontend/src/docs/content/plugins/index.mdx)
- [frontend/src/docs/content/plugins/trackers/github.mdx](frontend/src/docs/content/plugins/trackers/github.mdx)
- [frontend/src/docs/content/plugins/trackers/index.mdx](frontend/src/docs/content/plugins/trackers/index.mdx)
- [frontend/src/main/daemon-owner.test.ts](frontend/src/main/daemon-owner.test.ts)
- [frontend/src/main/daemon-owner.ts](frontend/src/main/daemon-owner.ts)
- [frontend/src/shared/daemon-attach.test.ts](frontend/src/shared/daemon-attach.test.ts)
- [frontend/src/shared/daemon-attach.ts](frontend/src/shared/daemon-attach.ts)
- [frontend/src/shared/daemon-discovery.test.ts](frontend/src/shared/daemon-discovery.test.ts)
- [frontend/src/shared/daemon-discovery.ts](frontend/src/shared/daemon-discovery.ts)
- [frontend/src/shared/daemon-launch.test.ts](frontend/src/shared/daemon-launch.test.ts)
- [frontend/src/shared/daemon-launch.ts](frontend/src/shared/daemon-launch.ts)

</details>



This section provides a high-level overview of the Backend Daemon, a core Go service forming the local backend for the Orchestrator.inc desktop and mobile applications. The daemon exposes an HTTP API to local clients, manages session lifecycles, coordinates storage, and orchestrates internal domain logic and services. It acts as a loopback-only sidecar, binding exclusively to 127.0.0.1 or localhost for security and access control.

The purpose of this page is to introduce the major subsystems and architectural roles of the daemon, serving as a parent entry point linking to detailed child pages covering HTTP API routing, session management, storage design, chat and project services, source control observer, terminal multiplexing, CLI interface, and integration with agent adapters.

---

## Daemon Purpose and Scope

The daemon is responsible for:

- **HTTP API Server:** Provides RESTful and websocket endpoints consumed by Electron/React UI, mobile companion, and CLI, handling requests related to sessions, projects, chats, reviews, terminals, installation, and lifecycle control.

- **Domain & Services Coordination:** Implements business logic of session lifecycle, project/workspace modeling, source control integration, agent switching, and system prerequisite installation.

- **Storage Management:** Encapsulates durable state persistence using SQLite (via sqlc-generated queries), including migration/versioning workflows and domain entities representing sessions, reviews, PRs, usage records, and terminals.

- **Lifecycle & Supervision:** Manages controlled startup, graceful shutdown, inactivity and signal monitoring, and interaction with the supervising Electron process.

- **Security & Environment:** Runs as a loopback-local trusted service, consuming configuration from environment variables with sane defaults and validating settings for agent compatibility and telemetry.

The daemon anchors the local developer workflow by coordinating agent adapters, worktrees, and terminals, exposing a robust HTTP API, and managing session state for multi-agent orchestration.

---

## Process Lifecycle and Configuration

The daemon is started either standalone (e.g., `go run .` in development) or via the `ao` CLI. Its main entrypoint is in `backend/main.go`, which delegates to the daemon package entry `daemon.Run()` [backend/main.go:1-18](). 

At startup, it loads immutable configuration via `internal/config`:

- Binds the HTTP server to a loopback address (`127.0.0.1`) at a configured port (default 3001). 
- Applies request and shutdown timeouts.
- Controls telemetry (events, remote PostHog reporting).
- Validates agent adapter selection (`AO_AGENT`) for compatibility.
- Sets paths for persistent storage (`AO_DATA_DIR`) and a handshake file (`running.json`) used by the desktop supervisor to discover and manage the daemon process [backend/internal/config/config.go:1-149]().

The daemon is designed to refuse to bind publicly and to protect itself by only permitting local connections, preserving the user’s security boundary.

---

## HTTP API Server

The daemon embeds an HTTP server that multiplexes multiple API surfaces:

- REST API handlers (JSON, OpenAPI-based)
- Health probes for readiness and liveness
- Terminal multiplexing via a custom /mux protocol
- Control routes for shutdown and agent management

This HTTP server is implemented in the `internal/httpd` package, particularly the `Server` struct in `server.go`. `Server` encapsulates listen binding, lifecycle management, and serves a chi router configured with all endpoint handlers and middleware [backend/internal/httpd/server.go:1-177]().

Key features:

- Binds configured TCP port on loopback (`127.0.0.1:<port>`). If the port is in use by a non-AO process, it falls back silently to an ephemeral port to avoid conflicts and hangs [internal/httpd/server.go:44-77]().
- Exposes `/healthz` and `/readyz` endpoints reporting status, PID and daemon identity info, verified by frontend and supervisor to confirm the daemon is live and healthy [internal/httpd/server_test.go:19-133]().
- Supports graceful shutdown triggered via POST `/shutdown` or OS signals, bounded by a configured timeout to avoid hanging [internal/httpd/server.go:88-160]().
- Implements structured logging of every HTTP request with error capture and telemetry event emission for 5xx errors [internal/httpd/log.go:1-137]().
- Shares identical handler logic for loopback and optional LAN listeners, maintaining consistency for mobile and desktop clients [internal/httpd/server.go:83-86]().

The HTTP API and controllers are explored in detail on the child page [HTTP API & Controllers](#2.1).

---

### HTTP Server Lifecycle Diagram

```mermaid
flowchart TD
  subgraph "Daemon Lifecycle"
    A[Start daemon, load config]
    B[Bind loopback port (default 127.0.0.1:3001)]
    C{Is port free?}
    C -- No --> D[Bind ephemeral port]
    C -- Yes --> E[Start HTTP server]
    E --> F[Serve requests]
    F --> G{Shutdown signal?}
    G -- Yes --> H[Graceful shutdown with timeout]
    H --> I[Cleanup run-file]
    I --> J[Exit process]
    G -- No --> F
  end

  A --> B --> C
  D --> E
```

Sources: backend/internal/httpd/server.go:22-178, backend/internal/httpd/server_test.go:19-133

---

## Domain and Services Overview

The daemon hosts multiple domain services that encapsulate major business logic areas like:

- **Session Manager:** Orchestrates lifecycle of coding sessions including spawning, restoring, killing, and agent switching. Integrates PR/SCM reactions and interface transitions.

- **Projects & Workspaces:** Manages project metadata, integrations with Git worktrees, workspace registration, and outbound contracts.

- **SCM, PRs, Reviews:** Tracks source control changes, integrates with GitHub provider, manages PR claiming and review workflows.

- **Chat Service:** Handles conversation state, chat controller coordination, chat spawn lifecycles, and ports interfaces.

- **Terminals & Runtimes:** Manages terminal multiplexing, protocol dispatch, and platform-specific terminal runtimes (tmux, ConPTY, shell terminals).

- **System Installation:** Installs system prerequisites and agent harnesses from a fixed allowlist, ensuring safe and controlled system operations.

- **Storage Layer:** A SQLite-backed persistence layer that stores data for sessions, reviews, projects, terminals, and usage. Migration and domain model management is centralized here.

This multi-service architecture is designed for modularity and clear boundaries between domain concerns.

For details see child pages:

- [Session Manager & Lifecycle](#2.2)
- [Storage Layer (SQLite)](#2.3)
- [Chat Service & Conversations](#2.4)
- [Projects, Workspaces & Git Worktrees](#2.5)
- [SCM, PRs, Reviews & Trackers](#2.6)
- [Terminals & Runtimes](#2.7)
- [System Installation Service](#2.9) <!-- Not explicitly listed but implied by systeminstall -->

---

### Domain Service to Code Package Mapping Diagram

```mermaid
graph LR
  UI["Electron/React UI"] -->|calls HTTP| HTTPd["internal/httpd.Server"]
  HTTPd -->|routes to| SessionMgr["sessionmanager.Manager (spawn/restore/switch)"]
  HTTPd --> ProjectSrv["Project Service"]
  HTTPd --> ChatSrv["Chat Service"]
  HTTPd --> SCM["SCM Observer & GitHub provider"]
  HTTPd --> TerminalMgr["Terminal Manager & Runtime mux"]
  HTTPd --> SysInstall["systeminstall.Service"]
  HTTPd --> Storage["SQLite Storage Layer"]

  subgraph "Backend packages"
    SessionMgr
    ProjectSrv
    ChatSrv
    SCM
    TerminalMgr
    SysInstall
    Storage
  end
```

Sources: backend/internal/httpd/server.go, backend/internal/service/systeminstall/systeminstall.go, backend/internal/config/config.go

---

## Storage Layer (SQLite)

The daemon uses SQLite as its primary durable state backend:

- Encapsulated in the `storage` directory (referenced in child page [Storage Layer (SQLite)](#2.3))
- Applies strict schema migrations and burn versions to manage schema evolution
- Implements sqlc-generated query interfaces for sessions, PRs, reviews, usage stats, and shell terminals
- Models domain entities used by services like the session manager and review system

Storage setup occurs early, and the `DataDir` config path ensures SQLite files are suitably isolated per user, with WAL and locking configured.

---

## Telemetry and Logging

The daemon implements structured logging and telemetry tied to HTTP requests and key internal events:

- Logs every HTTP request with method, path, status, bytes transferred, duration and remote address via a middleware wrapping `chi` [internal/httpd/log.go]().
- Emits telemetry events on HTTP 5xx errors to PostHog with fingerprinting, grouping error kinds and codes, and forwarding to Sentry optionally
- Supplies configuration for telemetry toggles, remote sinks, Sentry DSN, and app version stamping [internal/config/config.go]()

---

## CLI Integration

Although the backend daemon primarily runs as a trusted loopback service, it is also integrated with the `ao` CLI command implemented with Cobra:

- CLI commands wrap daemon control: start, stop, status, spawning sessions and projects, accessing browser and review UIs.
- E2E container-based tests cover CLI and daemon interaction.
- CLI code resides outside the daemon package (see [CLI (`ao`)](#2.8) child page for details).

---

## Daemon Identity and Attach Logic

The daemon exposes `/healthz` and `/readyz` endpoints that provide JSON status reports including:

- Daemon service name (hardcoded to "agent-orchestrator-daemon")
- Process ID and identity info such as executable path and working directories.
- Optional AppImage path if running within an AppImage launcher.

This enables the Electron supervisor and other clients to:

- Detect if a daemon is already running on the expected port
- Confirm if the daemon is ready to serve
- Avoid spawning a duplicate daemon when one exists
- Fall back to ephemeral port binding if the configured port is taken by another process [frontend/src/shared/daemon-attach.ts]().

---

### Daemon Attach Decision Diagram

```mermaid
flowchart TD
  A[Check running.json handshake file]
  B[Parse handshake to get PID and port]
  C{Is PID alive?}
  D[HTTP /healthz probe to port]
  E{Probe returned valid AO daemon?}
  F{Daemon ready (/readyz)?}
  G[Attach to existing daemon]
  H[Spawn new daemon]

  A --> B --> C
  C -- No --> H
  C -- Yes --> D --> E
  E -- No --> H
  E -- Yes --> F
  F -- Yes --> G
  F -- No --> "Reported error" --> H
```

Sources: frontend/src/shared/daemon-attach.ts, backend/internal/httpd/server.go

---

## Child Pages

This overview links to comprehensive child pages that detail each major backend subsystem:

- [HTTP API & Controllers](#2.1) — HTTP router, OpenAPI spec, auth, controllers for sessions, projects, reviews, browser, mobile, LAN listener, schema codegen.
- [Session Manager & Lifecycle](#2.2) — sessionmanager.Manager lifecycle flows including spawn, restore, kill, switch; activity signals; PR/SCM reactions.
- [Storage Layer (SQLite)](#2.3) — SQL schema migrations, sqlc queries, session/PR/review/usage/shell-terminal stores, domain models.
- [Chat Service & Conversations](#2.4) — chat controller/service, conversation store, chat interfaces, chat spawn paths.
- [Projects, Workspaces & Git Worktrees](#2.5) — project service, workspace registration, git worktree adapter.
- [SCM, PRs, Reviews & Trackers](#2.6) — SCM observer, GitHub provider, PR claiming, review service, issue trackers.
- [Terminals & Runtimes](#2.7) — terminal manager, protocol multiplexing, tmux and ConPTY runtimes, shell terminal service.
- [CLI (`ao`)](#2.8) — Cobra CLI commands for managing the daemon and orchestrator operations.

---

# Summary

The Backend Daemon is the heart of Orchestrator.inc’s local backend, implementing a loopback HTTP API server, domain services for session and project orchestration, persistent storage, and lifecycle management. It shields core domain logic behind modular service packages, coordinates tightly with Electron and CLI clients, and offers robust telemetry and install safety.

For full technical implementation details, please explore the linked child pages focused on the individual subsystems within the backend daemon.

---

Sources:

- backend/main.go:1-18  
- backend/internal/config/config.go:1-149  
- backend/internal/httpd/server.go:1-178  
- backend/internal/httpd/server_test.go:19-133  
- backend/internal/httpd/log.go:1-137  
- backend/internal/service/systeminstall/systeminstall.go:1-172  
- frontend/src/shared/daemon-attach.ts:1-143

---

