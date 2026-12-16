<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 5 Lume VM Management · fetched 2026-11-13 -->

# Lume VM Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/lume/reference/http-api.mdx](docs/content/docs/lume/reference/http-api.mdx)
- [docs/content/docs/lume/reference/index.mdx](docs/content/docs/lume/reference/index.mdx)
- [libs/lume/CHANGELOG.md](libs/lume/CHANGELOG.md)
- [libs/lume/VERSION](libs/lume/VERSION)
- [libs/lume/scripts/install.sh](libs/lume/scripts/install.sh)
- [libs/lume/src/Main.swift](libs/lume/src/Main.swift)
- [scripts/docs-generators/cli-specs/lume.json](scripts/docs-generators/cli-specs/lume.json)

</details>



Lume is a Swift-based VM management tool for macOS that enables the creation, configuration, and operation of macOS and Linux virtual machines on Apple Silicon hardware [libs/lume/src/Main.swift:7-17](). It serves as a local CLI and API server [libs/lume/src/Main.swift:10-11]() supporting container registry distribution [libs/lume/scripts/install.sh:33](), unattended setup presets [scripts/docs-generators/cli-specs/lume.json:89-93](), and integration with macOS `Virtualization.framework`.

This page acts as a parent overview for Lume. For detailed technical specifications, refer to the child sections covering architecture, registries, HTTP/MCP APIs, build/release automation, and the Metal capability shim.

## Purpose and Scope

Lume provides:
- Virtual machine lifecycle management (create, start, stop, delete, clone) via command line and API [docs/content/docs/lume/reference/http-api.mdx:27-237]()
- OCI-compliant image pulling and pushing (`ghcr.io/trycua`) [scripts/docs-generators/cli-specs/lume.json:118-207]()
- HTTP API server (default port 7777) and Model Context Protocol (MCP) server for LLM-driven VM orchestration [docs/content/docs/lume/reference/http-api.mdx:19-23]()
- Unattended macOS provisioning presets (`sequoia`, `tahoe`) [scripts/docs-generators/cli-specs/lume.json:89-93]()

Lume requires Apple Silicon running macOS 15 or later.

Sources: [libs/lume/src/Main.swift:7-17](), [libs/lume/scripts/install.sh:33](), [docs/content/docs/lume/reference/http-api.mdx:19-23](), [scripts/docs-generators/cli-specs/lume.json:89-93]()

---

## Lume Ecosystem Integration

Lume bridges high-level user commands and agent requests to low-level macOS virtualization primitives.

"Natural Language / Intent" -> "Code Entity Space"

```mermaid
graph TB
    subgraph "Interface Layer"
        ["CLI Command"] --> ["Lume.main"]
        ["HTTP Client"] --> ["Server"]
        ["MCP Host"] --> ["MCPServer"]
    end
    
    subgraph "Execution Layer"
        ["Lume.main"] -- "libs/lume/src/Main.swift" --> ["executeInvocation"]
        ["Server"] --> ["LumeController"]
        ["MCPServer"] --> ["LumeController"]
        ["LumeController"] -- "lifecycle actions" --> ["VM"]
    end
    
    subgraph "Virtualization"
        ["VM"] -- "Apple Silicon" --> ["VZVirtualMachine"]
    end

    subgraph "Registry"
        ["LumeController"] -- "pull/push" --> ["ImageContainerRegistry"]
    end
```

When invoked via the CLI, `Lume` executes commands through `executeInvocation` [libs/lume/src/Main.swift:83-109]() and `LumeController`. When run as a server (`lume serve`), it exposes both REST endpoints and MCP tools [docs/content/docs/lume/reference/http-api.mdx:19-30]() backed by the same controller logic.

Sources: [libs/lume/src/Main.swift:83-109](), [docs/content/docs/lume/reference/http-api.mdx:19-30]()

---

## Core Architecture and Components

Lume's internal workspace is structured around command parsing, controller orchestration, VM runtime containment, and OCI image parsing.

"Lume Internals" -> "Code Entity Space"

```mermaid
graph TB
    subgraph "Command Parsing"
        ["Lume"] --> ["ArgumentParser"]
    end
    
    subgraph "Orchestration"
        ["LumeController"] --> ["SharedVM"]
        ["LumeController"] --> ["PullProgressTracker"]
    end
    
    subgraph "Runtime & Storage"
        ["VM"] --> ["VNCService"]
        ["VM"] --> ["VMDirectory"]
    end
    
    subgraph "Distribution"
        ["ImageContainerRegistry"] --> ["RegistryFactory"]
    end

    ["Lume"] --> ["LumeController"]
    ["LumeController"] --> ["VM"]
    ["LumeController"] --> ["ImageContainerRegistry"]
```

| Component | Responsibility |
|-----------|----------------|
| `Lume` | Root `AsyncParsableCommand` entry point and command registry configuration [libs/lume/src/Main.swift:6-17](). |
| `LumeController` | Coordinates VM creation, pulling, listing, and destruction routines. |
| `VM` | Manages the lifecycle of a `Virtualization.framework` guest instance. |
| `ImageContainerRegistry` | Handles OCI layer extraction, streaming verification, and sparse file reassembly. |

Sources: [libs/lume/src/Main.swift:6-17]()

---

## Subsections and Child Pages

For detailed technical breakdowns, refer to the child pages:

- **[Lume Architecture](#5.1)** — Swift implementation details, `LumeController`, VM lifecycle management (`DarwinVM`/`LinuxVM`), `VMDirectory`, error handling, and `Virtualization.framework` integration.
- **[HTTP API and MCP Reference](#5.3)** — Registry interaction (`ghcr.io`/GCS), OCI vs legacy manifests, `RegistryFactory`, concurrent layer downloads, sparse disk reassembly, and chunked push operations.
- **[HTTP API and MCP Reference](#5.3)** — Lume server HTTP API specification (port 7777), MCP tool definitions, request/response JSON schemas, and CLI spec generation.
- **[Unattended Setup, Build and Release](#5.4)** — Unattended configuration presets (`sequoia`/`tahoe`), `HealthCheckRunner`, `install.sh` and LaunchAgent daemon configuration, notarized release packaging, and Swift CI workflows.
- **[Lume Metal Capability Shim](#5.5)** — Experimental Metal capability shim located under `libs/lume/metal-capability-shim`, environment variables (`LUME_METAL_APPLE_FAMILY_MAX`), and usage caveats.

Sources: [libs/lume/src/Main.swift:6-17](), [libs/lume/scripts/install.sh:33](), [docs/content/docs/lume/reference/http-api.mdx:19-23]()

---

