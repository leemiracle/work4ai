<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 7 Configuration Reference · fetched 2026-11-13 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser.test.ts](src/browser.test.ts)
- [src/browser/bridge.ts](src/browser/bridge.ts)
- [src/browser/daemon-client.test.ts](src/browser/daemon-client.test.ts)
- [src/browser/discover.ts](src/browser/discover.ts)
- [src/browser/index.ts](src/browser/index.ts)
- [src/constants.ts](src/constants.ts)
- [src/daemon-utils.ts](src/daemon-utils.ts)
- [src/daemon.test.ts](src/daemon.test.ts)
- [src/daemon.ts](src/daemon.ts)
- [src/doctor.test.ts](src/doctor.test.ts)
- [src/doctor.ts](src/doctor.ts)

</details>



This page provides a high-level reference for all configuration mechanisms in OpenCLI: the daemon endpoints that enable browser automation [src/daemon.ts:1-21](), environment variables that control runtime behavior [src/constants.ts:1-13](), and the adapter/manifest schemas that define command structures [src/doctor.ts:16-16](). 

As a PARENT page, this document outlines the configuration surfaces and links to dedicated child pages for detailed specifications.

- For daemon endpoints, auto-start behavior, and multi-profile Chrome routing, see [Daemon and Profile Configuration](#7.1).
- For environment variables, timeout defaults, and diagnostic flags, see [Environment Variables](#7.2).
- For `cli()` adapter definitions, manifest entries, and validation rules, see [Adapter and Manifest Schema](#7.3).

## Configuration Architecture Overview

OpenCLI manages configuration through three distinct tiers: runtime daemon connectivity, environment overrides, and static/dynamic adapter schemas. 

### Configuration Flow Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>OPENCLI_*"]
        Manifest["cli-manifest.json<br/>Fast Path Registry"]
        UserAdapters["User Adapters<br/>~/.opencli/clis/"]
        BuiltinAdapters["Built-in Adapters<br/>clis/"]
    end

    subgraph "Core Registry & Execution"
        Registry["Registry<br/>src/registry.ts"]
        Discovery["Discovery Engine<br/>src/discovery.ts"]
        Exec["executeCommand()<br/>src/execution.ts"]
    end

    subgraph "Runtime Connectivity"
        Daemon["Daemon<br/>localhost:19825"]
        Bridge["BrowserBridge<br/>src/browser/bridge.ts"]
        Extension["Browser Bridge Extension<br/>WebSocket/HTTP"]
    end

    Manifest -->|loadFromManifest()| Discovery
    UserAdapters -->|discoverClisFromFs()| Discovery
    BuiltinAdapters -->|discoverClisFromFs()| Discovery
    Discovery -->|registerCommand()| Registry

    Registry -->|CliCommand| Exec
    EnvVars -->|Timeouts/Flags| Exec

    Exec -->|browserSession()| Bridge
    Bridge -->|JSON-RPC| Daemon
    Daemon <-->|WebSocket| Extension
```

**Sources:** [src/discovery.ts:94-122](), [src/registry.ts:1-20](), [src/browser/bridge.ts:18-51]()

## Configuration Summary

| Configuration Surface | Primary Purpose | Scope & Storage | Key Code Reference |
| :--- | :--- | :--- | :--- |
| **Daemon Endpoints** | Micro-daemon communication between CLI and Browser Bridge extension. | Localhost TCP port `19825` [src/constants.ts:5-6]() | [src/daemon.ts:1-21]() |
| **Environment Variables** | Override timeouts, verbosity, CDP targets, and sessions. | Process Environment (`process.env`) | [src/constants.ts:1-27]() |
| **Adapter Manifest** | Fast-path caching of adapter metadata to accelerate CLI startup. | `cli-manifest.json` | [src/doctor.ts:16-16]() |
| **JS/TS Adapters** | Programmatic definitions of commands, pipelines, and schemas. | `clis/` and `~/.opencli/clis/` | [src/registry.ts:1-50]() |

**Sources:** [src/constants.ts:1-27](), [src/daemon.ts:1-21](), [src/registry.ts:1-50]()

## Daemon and Profile Configuration

The OpenCLI micro-daemon runs locally on `localhost:19825` [src/constants.ts:5-6]() to coordinate commands between the CLI execution context and the Chrome extension. It enforces strict security boundaries using custom headers (`X-OpenCLI: 1`) and origin verification [src/daemon.ts:8-16]().

For detailed information regarding HTTP/WebSocket endpoints (`/ping`, `/status`, `/logs`, `/shutdown`, `/command`, `/ext`), idle timeouts, context isolation, and `opencli profile` management, see [Daemon and Profile Configuration](#7.1).

**Sources:** [src/constants.ts:5-6](), [src/daemon.ts:8-21]()

## Environment Variables

OpenCLI behavior is adjustable via standard environment variables. These govern connection parameters, browser timeout ceilings, debug logging, and end-to-end test execution flags.

For a comprehensive catalog of variables (including `OPENCLI_PROFILE`, `OPENCLI_WINDOW`, `OPENCLI_SITE_SESSION`, `OPENCLI_CLOSE_OWNED_TAB`, `OPENCLI_SITE_SLOTS`, and `OPENCLI_CDP_ENDPOINT`) with their default values from `src/constants.ts`, see [Environment Variables](#7.2).

**Sources:** [src/constants.ts:1-27]()

## Adapter and Manifest Schema

Adapters define how websites are converted into structured CLI commands. They are registered via the `cli()` function [src/registry.ts:1-30]() and compiled into `cli-manifest.json` for fast startup.

For the complete field specifications, validation logic in `src/validate.ts`, shadowing and ejection semantics, and plugin manifest requirements, see [Adapter and Manifest Schema](#7.3).

**Sources:** [src/registry.ts:1-30](), [src/doctor.ts:16-16]()

---

### Bridge: Configuration to Code Entities

```mermaid
classDiagram
    class Registry {
        +Map<string, CliCommand> _registry
        +cli(CliOptions): CliCommand
        +getRegistry(): Map<string, CliCommand>
        +fullName(cmd: Pick<BaseCliCommand, 'site' | 'name'>): string
        +strategyLabel(cmd: CliCommand): string
        -normalizeCommand(cmd: RawCliCommand): CliCommand
    }
    class CliCommand {
        +string site
        +string name
        +Strategy strategy
        +Arg[] args
        +string source
        +boolean browser
        +string navigateBefore
        +string description
        +CommandAccess access
        +string[] columns
        +string defaultFormat
        +string modulePath
        +string sourceFile
    }
    class DaemonStatus {
        +boolean ok
        +number pid
        +number uptime
        +boolean extensionConnected
        +number memoryMB
        +number port
    }
    class ManifestEntry {
        +string site
        +string name
        +string modulePath
        +string strategy
        +string sourceFile
        +string description
        +string access
        +Arg[] args
        +string[] columns
    }
    class Discovery {
        +discoverClis(...dirs: string[]): Promise<void>
        +loadFromManifest(manifestPath: string, clisDir: string): Promise<boolean>
        +discoverClisFromFs(dir: string): Promise<void>
    }

    ManifestEntry --> Registry : loadFromManifest()
    Registry --> CliCommand : stores
    Discovery ..> Registry : registerCommand()
    Discovery ..> ManifestEntry : reads
    Registry "1" -- "1..*" CliCommand : contains
    ManifestEntry "1" -- "1" CliCommand : maps to
```

**Sources:** [src/registry.ts:1-170](), [src/discovery.ts:95-149]()

---

