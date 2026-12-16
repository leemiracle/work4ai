<!-- source: DeepWiki mcp.deepwiki.com · repo screenpipe/screenpipe · page 5 CLI & API · fetched 2026-11-19 -->

# CLI & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/screenpipe-a11y/examples/linux_debug.rs](crates/screenpipe-a11y/examples/linux_debug.rs)
- [crates/screenpipe-a11y/examples/linux_deep.rs](crates/screenpipe-a11y/examples/linux_deep.rs)
- [crates/screenpipe-audio-eval/src/bin/screenpipe_fixtures.rs](crates/screenpipe-audio-eval/src/bin/screenpipe_fixtures.rs)
- [crates/screenpipe-engine/src/analytics.rs](crates/screenpipe-engine/src/analytics.rs)
- [crates/screenpipe-engine/src/calendar_speaker_id.rs](crates/screenpipe-engine/src/calendar_speaker_id.rs)
- [crates/screenpipe-engine/src/cli/browser.rs](crates/screenpipe-engine/src/cli/browser.rs)
- [crates/screenpipe-engine/src/cli/install.rs](crates/screenpipe-engine/src/cli/install.rs)
- [crates/screenpipe-engine/src/cli/login.rs](crates/screenpipe-engine/src/cli/login.rs)
- [crates/screenpipe-engine/src/cli/pipe.rs](crates/screenpipe-engine/src/cli/pipe.rs)
- [crates/screenpipe-engine/src/cli/presets.rs](crates/screenpipe-engine/src/cli/presets.rs)
- [crates/screenpipe-engine/src/cli/survey.rs](crates/screenpipe-engine/src/cli/survey.rs)
- [crates/screenpipe-engine/src/cli_reminder.rs](crates/screenpipe-engine/src/cli_reminder.rs)
- [crates/screenpipe-engine/src/lib.rs](crates/screenpipe-engine/src/lib.rs)
- [crates/screenpipe-engine/src/resource_monitor.rs](crates/screenpipe-engine/src/resource_monitor.rs)
- [crates/screenpipe-engine/src/routes/mod.rs](crates/screenpipe-engine/src/routes/mod.rs)
- [crates/screenpipe-engine/src/routes/request_origin.rs](crates/screenpipe-engine/src/routes/request_origin.rs)
- [crates/screenpipe-engine/src/server.rs](crates/screenpipe-engine/src/server.rs)
- [crates/screenpipe-engine/src/telemetry_reporting.rs](crates/screenpipe-engine/src/telemetry_reporting.rs)
- [docs/COVERAGE.md](docs/COVERAGE.md)
- [docs/coverage/CORE.md](docs/coverage/CORE.md)
- [docs/coverage/core-engine-map.json](docs/coverage/core-engine-map.json)

</details>



This page documents Screenpipe's command-line interface and HTTP API for programmatic access to screen and audio data. The CLI provides management commands for the engine and pipes, while the HTTP API (running on port 3030 by default) exposes endpoints for searching, retrieving frames, audio transcriptions, and raw database queries.

For information about the embedded server lifecycle and configuration, see [Desktop Application](#3). For AI integration patterns using the API, see [AI Integration](#4).

---

## Overview

Screenpipe exposes two primary interfaces for developers:

1.  **CLI** (`screenpipe` binary or `npx screenpipe`) - Core engine control (`screenpipe record`), pipe management (`screenpipe pipe`), and status monitoring (`screenpipe status`) [crates/screenpipe-engine/src/cli/mod.rs:153-164]().
2.  **HTTP API** (embedded Axum server on port 3030) - REST and WebSocket endpoints for querying captured data via `AppState` [crates/screenpipe-engine/src/server.rs:5-175]().

The engine and server are started via the `record` command, which initializes vision, audio, and the Axum-based HTTP server [crates/screenpipe-engine/src/server.rs:5-45]().

### Diagram: CLI and API Topology to Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI_SYS["Screenpipe CLI Binary"]
        API_SYS["Local HTTP API Server"]
        PIPE_SYS["Pipe Manager Service"]
    end

    subgraph "Code Entity Space"
        CLI_MOD["crates/screenpipe-engine/src/cli/mod.rs"]
        SERVER_RS["crates/screenpipe-engine/src/server.rs"]
        PIPE_RS["crates/screenpipe-engine/src/cli/pipe.rs"]
        APP_STATE["server::AppState"]
    end

    CLI_SYS --> CLI_MOD
    API_SYS --> SERVER_RS
    PIPE_SYS --> PIPE_RS
    SERVER_RS --> APP_STATE
```

**CLI and API Topology to Code Entities**

Sources: [crates/screenpipe-engine/src/server.rs:134-175](), [crates/screenpipe-engine/src/lib.rs:5-60](), [crates/screenpipe-engine/src/cli/mod.rs:153-174](), [crates/screenpipe-engine/src/cli/pipe.rs:15-25]()

---

## CLI Installation & Commands

The Screenpipe CLI is the primary way to interact with the engine outside of the GUI. It includes periodic nudges and update checks to ensure users are on the latest version [crates/screenpipe-engine/src/cli_reminder.rs:16-57](). The CLI wrapper (`packages/cli/screenpipe/lib/cli.js`) handles spawning the native binary and forwarding signals [packages/cli/screenpipe/lib/cli.js:11-83](). Telemetry for CLI usage is collected via PostHog, with options to disable it via environment variables [crates/screenpipe-engine/src/analytics.rs:158-189]().

The CLI supports subcommands such as `record`, `pipe`, `login`, `logout`, `status`, and `survey`. For details on installation, subcommands, login flows, and pipe management, see [CLI Installation & Commands](#5.1).

Sources: [crates/screenpipe-engine/src/cli/mod.rs:174-310](), [crates/screenpipe-engine/src/cli_reminder.rs:16-57](), [crates/screenpipe-engine/src/analytics.rs:158-189](), [crates/screenpipe-engine/src/cli/login.rs:64-143](), [crates/screenpipe-engine/src/cli/pipe.rs:15-25]()

---

## HTTP API

The embedded HTTP server is built with Axum and manages state through the `AppState` struct [crates/screenpipe-engine/src/server.rs:134-175](). It exposes REST endpoints under `crates/screenpipe-engine/src/routes/` such as `/search`, `/frames`, `/audio`, `/raw_sql`, `/speakers`, and `/elements` [crates/screenpipe-engine/src/server.rs:24-68]().

Authentication is handled via bearer tokens resolved through `auth_key` and environment variables [crates/screenpipe-engine/src/cli/pipe.rs:21-29](). Intelligence features like calendar-assisted speaker identification are also supported [crates/screenpipe-engine/src/calendar_speaker_id.rs:81-147](). For full endpoint documentation and streaming websockets, see [HTTP API](#5.2).

### Diagram: HTTP API Routing to Route Handlers

```mermaid
graph LR
    subgraph "Natural Language Space"
        SEARCH_REQ["Search Request"]
        AUDIO_REQ["Audio Control Request"]
        MEETING_REQ["Meeting Management"]
    end

    subgraph "Code Entity Space"
        SEARCH_ROUTE["routes::search::search"]
        AUDIO_ROUTE["routes::audio::start_audio"]
        MEETING_ROUTE["routes::meetings::list_meetings_handler"]
        AXUM_SERVER["server::AppState"]
    end

    SEARCH_REQ --> SEARCH_ROUTE
    AUDIO_REQ --> AUDIO_ROUTE
    MEETING_REQ --> MEETING_ROUTE
    SEARCH_ROUTE --> AXUM_SERVER
    AUDIO_ROUTE --> AXUM_SERVER
    MEETING_ROUTE --> AXUM_SERVER
```

**HTTP API Routing to Route Handlers**

Sources: [crates/screenpipe-engine/src/server.rs:24-88](), [crates/screenpipe-engine/src/routes/mod.rs:5-44](), [crates/screenpipe-engine/src/calendar_speaker_id.rs:81-147]()

---

## Component Registry

Screenpipe uses a registry system to manage reusable components and AI presets. The `presets.rs` module handles the IO and validation for AI configurations across providers like OpenAI, Anthropic, and Ollama [crates/screenpipe-engine/src/cli/presets.rs:5-39](). It enforces strict validation for provider keys and atomic writes to configuration files.

For details on component systems, `registry.json`, and registration commands, see [Component Registry](#5.3).

Sources: [crates/screenpipe-engine/src/cli/presets.rs:5-39]()

---

## Browser Extension

The browser extension integrates with Screenpipe to capture web-specific context and interact with the local API. It uses a WebSocket bridge to stream events to the engine and supports executing JavaScript within active tabs while managing authentication tokens securely.

For details on the browser extension, WebSocket bridges, and reconnect policies, see [Browser Extension](#5.4).

Sources: [crates/screenpipe-engine/src/server.rs:80-83]()

---

## Enterprise SDK

The enterprise SDK (`@screenpipe/sdk`) provides high-level abstractions for embedding Screenpipe in commercial applications across Electron, Swift, Tauri, and Node.js. It leverages `TelemetryContext` to tag events with enterprise identifiers like `customer_id` and `deployment_id` [crates/screenpipe-engine/src/telemetry_context.rs:56-76](), and integrates resource monitoring and leak detection via `ResourceTelemetryReporter` [crates/screenpipe-engine/src/resource_monitor.rs:155-174]().

For details, see [Enterprise SDK](#5.5).

Sources: [crates/screenpipe-engine/src/lib.rs:52-55](), [crates/screenpipe-engine/src/resource_monitor.rs:155-174]()

---

