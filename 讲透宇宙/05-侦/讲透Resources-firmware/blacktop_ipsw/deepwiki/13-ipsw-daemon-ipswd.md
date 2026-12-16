<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 13 IPSW Daemon (ipswd) · fetched 2026-11-16 -->

# IPSW Daemon (ipswd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/server/routes/aea/aea.go](api/server/routes/aea/aea.go)
- [api/server/routes/extract/extract.go](api/server/routes/extract/extract.go)
- [api/server/routes/extract/routes.go](api/server/routes/extract/routes.go)
- [api/server/routes/info/info.go](api/server/routes/info/info.go)
- [api/server/routes/info/routes.go](api/server/routes/info/routes.go)
- [api/server/routes/ipsw/routes.go](api/server/routes/ipsw/routes.go)
- [api/server/routes/mount/mount.go](api/server/routes/mount/mount.go)
- [api/server/routes/routes.go](api/server/routes/routes.go)
- [api/server/server.go](api/server/server.go)
- [api/swagger.json](api/swagger.json)
- [internal/config/config.go](internal/config/config.go)
- [internal/daemon/daemon.go](internal/daemon/daemon.go)
- [www/static/api/swagger.json](www/static/api/swagger.json)

</details>



## Purpose and Scope

The `ipswd` daemon is a REST API service that exposes the core capabilities of the `ipsw` toolset over HTTP. Influenced by the design of `dockerd`, it allows for powerful and flexible interaction with Apple firmware analysis engines [api/swagger.json:12-13](). The daemon enables remote symbolication, automated firmware processing, and integration into larger analysis pipelines where a CLI interface is suboptimal.

This page provides a high-level overview of the daemon's architecture, its RESTful interface, and its persistence layer.

For detailed information, see:
- **Daemon Architecture and Configuration**: [Daemon Architecture and Configuration](#13.1) — Explain daemon structure, configuration files, service management, and deployment.
- **REST API Endpoints**: [REST API Endpoints](#13.2) — Document available API routes including kernel symbolication, DSC operations, IPSW info, extraction, mount, diff, idev, macho, download, img4, dtree, ota, pongo, sepfw, mdevs, and symbolicate endpoints.
- **Database Integration**: [Database Integration](#13.3) — Explain SQLite and PostgreSQL support, schema, data persistence, the symbols server, and `/syms` API routes streaming IPSW symbols as JSONL.

Sources: [api/swagger.json:12-13](), [api/server/server.go:1-19]()

---

## Architecture Overview

The `ipswd` server is built using the Gin web framework [api/server/server.go:66]() and organizes its functionality into distinct route groups under the `/v1` base path [api/server/server.go:96-97](). It acts as a bridge between the HTTP networking layer (`server.Server`) and the internal daemon logic (`daemon.daemon`) [internal/daemon/daemon.go:22-26](). The server is initialized via a `Config` struct that defines network listeners, debug modes, and data paths for signatures and PEM databases [api/server/server.go:45-54]().

The following diagram illustrates how the `Server` entity coordinates between incoming REST requests and underlying code entities:

**ipswd Logic Flow**
```mermaid
graph TD
    subgraph "NetworkingLayer [api/server/server.go]"
        "Server"["server.Server"]
        "Engine"["gin.Engine"]
    end

    subgraph "RouteHandlers [api/server/routes]"
        "SymsRoutes"["routes/syms"]
        "AeaRoutes"["routes/aea"]
        "MountRoutes"["routes/mount"]
        "ExtractRoutes"["routes/extract"]
        "IpswRoutes"["routes/ipsw"]
        "InfoRoutes"["routes/info"]
        "DiffRoutes"["routes/diff"]
        "DownloadRoutes"["routes/download"]
        "DscRoutes"["routes/dsc"]
        "IdevRoutes"["routes/idev"]
        "KernelRoutes"["routes/kernel"]
        "MachoRoutes"["routes/macho"]
        "DaemonRoutes"["routes/daemon"]
        "DeviceListRoutes"["routes/devicelist"]
    end

    subgraph "InternalDaemon [internal/daemon/daemon.go]"
        "DaemonImpl"["daemon.daemon"]
        "SetupDB"["daemon.setupDB()"]
    end

    "Server" --> "Engine"
    "Engine" --> "SymsRoutes"
    "Engine" --> "AeaRoutes"
    "Engine" --> "MountRoutes"
    "Engine" --> "ExtractRoutes"
    "Engine" --> "IpswRoutes"
    "Engine" --> "InfoRoutes"
    "Engine" --> "DiffRoutes"
    "Engine" --> "DownloadRoutes"
    "Engine" --> "DscRoutes"
    "Engine" --> "IdevRoutes"
    "Engine" --> "KernelRoutes"
    "Engine" --> "MachoRoutes"
    "Engine" --> "DaemonRoutes"
    "Engine" --> "DeviceListRoutes"
    "DaemonImpl" --> "Server"
    "DaemonImpl" --> "SetupDB"
```
Sources: [api/server/server.go:45-107](), [internal/daemon/daemon.go:22-92](), [api/server/routes/routes.go:5-16]()

---

## Core Capabilities

The daemon exposes modular route groups that encapsulate complex parsing, download, mounting, and extraction features of `ipsw`. For instance, the `/aea` route group provides endpoints like `/aea/fcs-keys/{key}` to retrieve base64-decoded PEM bytes for Apple Encrypted Archive decryption [api/server/routes/aea/aea.go:18-69](). Other endpoints handle Dyld Shared Cache (DSC) analysis, kernel symbolication, and firmware extraction.

The `/mount` route group allows mounting DMGs from IPSW files, supporting various DMG types like `app`, `sys`, `fs`, `exc`, `rdisk`, and `rosetta` [api/server/routes/mount/mount.go:35-50](). The `/extract` route group provides functionality to extract specific components such as Dyld Shared Caches (`/extract/dsc`), DMGs (`/extract/dmg`), kernelcaches (`/extract/kernel`), keybags (`/extract/kbag`), and files matching a pattern (`/extract/pattern`) [api/server/routes/extract/routes.go:11-256](). The `/ipsw` route group offers endpoints to query IPSW filesystem information, including file listings (`/ipsw/fs/files`), entitlements (`/ipsw/fs/ents`), and `launchd` configurations (`/ipsw/fs/launchd`) [api/server/routes/ipsw/routes.go:10-89]().

For detailed documentation on all available API routes, see [REST API Endpoints](#13.2).

Sources: [api/server/routes/aea/aea.go:1-70](), [api/server/routes/mount/mount.go:35-50](), [api/server/routes/extract/routes.go:11-256](), [api/server/routes/ipsw/routes.go:10-89]()

---

## Database Integration

`ipswd` relies on a persistent storage layer to manage symbols, metadata, and state. Configuration allows for flexible backend selection via the `database` struct [internal/config/config.go:24-34](). Supported drivers include SQLite, PostgreSQL, and in-memory databases [internal/daemon/daemon.go:34-59]().

The following diagram associates configuration structures with database driver initialization code entities:

**Database Initialization Flow**
```mermaid
graph LR
    subgraph "ConfigEntities [internal/config/config.go]"
        "Config"["config.Config"]
        "DBConfig"["config.database"]
    end

    subgraph "DaemonLayer [internal/daemon/daemon.go]"
        "Daemon"["daemon.daemon"]
        "SetupDB"["daemon.setupDB()"]
    end

    subgraph "DatabaseDrivers [internal/db]"
        "SqliteDriver"["db.NewSqlite()"]
        "PostgresDriver"["db.NewPostgres()"]
        "MemoryDriver"["db.NewInMemory()"]
    end

    "Config" --> "DBConfig"
    "DBConfig" --> "Daemon"
    "Daemon" --> "SetupDB"
    "SetupDB" --> "SqliteDriver"
    "SetupDB" --> "PostgresDriver"
    "SetupDB" --> "MemoryDriver"
```
Sources: [internal/config/config.go:24-40](), [internal/daemon/daemon.go:33-67]()

For detailed schema design, persistence mechanics, and symbols server streaming, see [Database Integration](#13.3).

---

## Deployment and Configuration

The daemon is configured via a centralized `Config` struct that supports both environment variables (prefixed with `IPSW_`) and configuration files [internal/config/config.go:73-92](). It handles network listeners across TCP ports or Unix domain sockets, automatically applying appropriate defaults such as `/var/snap/ipswd/common/ipsw.sock` when executing inside a Snap package container [internal/config/config.go:48-63](). Lifecycle management incorporates graceful shutdowns using context signals (`signal.NotifyContext`) to allow active connections to drain safely [api/server/server.go:77-137]().

For detailed instructions on configuration files, service management, and containerized deployment, see [Daemon Architecture and Configuration](#13.1).

Sources: [internal/config/config.go:42-92](), [api/server/server.go:77-138]()

---

