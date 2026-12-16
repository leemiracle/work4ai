<!-- source: DeepWiki mcp.deepwiki.com · repo mickael-kerjean/filestash · page 1 Introduction to Filestash · fetched 2026-11-19 -->

# Introduction to Filestash

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Jenkinsfile](Jenkinsfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [public/assets/helpers/loader.js](public/assets/helpers/loader.js)
- [public/assets/lib/skeleton/index.js](public/assets/lib/skeleton/index.js)
- [public/global.d.ts](public/global.d.ts)
- [server/plugin/index.go](server/plugin/index.go)
- [server/plugin/plg_authenticate_wordpress/README.md](server/plugin/plg_authenticate_wordpress/README.md)
- [server/plugin/plg_backend_samba/index.go](server/plugin/plg_backend_samba/index.go)
- [server/plugin/plg_backend_samba/readahead.go](server/plugin/plg_backend_samba/readahead.go)
- [server/plugin/plg_handler_console/generator.go](server/plugin/plg_handler_console/generator.go)
- [server/plugin/plg_handler_console/index.go](server/plugin/plg_handler_console/index.go)
- [server/plugin/plg_security_scanner/index.go](server/plugin/plg_security_scanner/index.go)
- [server/plugin/plg_video_transcoder/config.go](server/plugin/plg_video_transcoder/config.go)
- [server/plugin/plg_video_transcoder/index.go](server/plugin/plg_video_transcoder/index.go)

</details>



This document provides a high-level overview of Filestash, a modern, web-based file manager that allows users to manage their data across various storage backends through a single unified interface [README.md:3-6](). It explains the system's core architecture, key components, and design philosophy, serving as an entry point for developers who want to understand how Filestash works.

For information about installation and deployment, see [Installation and Deployment](#1.2).

Sources: [README.md:3-6]()

## What is Filestash?

Filestash is a storage-agnostic, plugin-driven file management platform [README.md:3-11](). It abstracts away the complexity of connecting to different storage providers, allowing users to access, view, edit, and share files stored in various backends including FTP, SFTP, WebDAV, S3, Git, SMB, and many more through a user-friendly web interface [README.md:6-7]().

The core philosophy guiding the project is that anything that is not a fundamental truth of the universe lives in a plugin [README.md:16](). This keeps the core lightweight and extensible [README.md:16]().

Key features include:
- **Plugin Driven Architecture**: Everything that matters is a plugin, allowing users to build or load custom extensions [README.md:26]().
- **Universal Access**: Data can be accessed via the web client or exposed over protocols like SFTP, S3, FTP, WebDAV, and MCP [README.md:27]().
- **Extensive File Apps**: Support for specialized file types ranging from photography (RAW, HEIF) to data engineering (Parquet, Avro), astronomy, and 3D models [README.md:30-41]().
- **Workflow Engine**: Automation of file events through actions like Slack notifications, webhooks, or API calls [README.md:29]().

Sources: [README.md:3-41]()

## System Architecture

Filestash is structured as a client-server application with a clear separation of concerns. The backend is written in Go, and the frontend is a handcrafted Single Page Application (SPA) [README.md:21]().

### High-Level Architecture Bridge

The following diagram maps high-level concepts to specific code entities found in the repository.

```mermaid
graph TD
    subgraph "Frontend public/"
        Skeleton["public/assets/lib/skeleton/index.js"]
        Router["public/assets/lib/skeleton/router.js"]
        Loader["public/assets/helpers/loader.js"]
    end
    
    subgraph "Server Core server/"
        Common["server/common/"]
        Hooks["server/common/plugin.go"]
        Main["cmd/main.go"]
    end
    
    subgraph "Plugin System server/plugin/"
        AuthPlugins["server/plugin/index.go"]
        BackendPlugins["server/plugin/plg_backend_samba/index.go"]
        HandlerPlugins["server/plugin/plg_handler_mcp/"]
    end

    Main --> Common
    Common --> Hooks
    Hooks --> AuthPlugins
    Hooks --> BackendPlugins
    Hooks --> HandlerPlugins
    Skeleton --> Router
    Router --> Loader
```
*Figure 1: High-level architecture mapping natural language concepts to Go and JavaScript code entities.*

Sources: [server/plugin/index.go:1-50](), [public/assets/lib/skeleton/index.js:1-15](), [public/assets/helpers/loader.js:1-30](), [README.md:10-21]()

The architecture consists of four main layers:
1. **Client Layer**: A vanilla JS frontend built on a custom "skeleton" framework [public/assets/lib/skeleton/index.js:1-15](). It uses dynamic loaders for scripts and CSS [public/assets/helpers/loader.js:3-30]().
2. **Server Core**: Go-based backend handling core routing and the plugin registry.
3. **Plugin System**: A robust system where backends, authentication methods, and handlers are registered [server/plugin/index.go:5-45]().
4. **Storage Layer**: Abstracted backends (S3, FTP, SMB, etc.) that implement the internal storage interfaces.

For details, see [System Architecture](#1.1).

Sources: [server/plugin/index.go:1-50](), [public/assets/lib/skeleton/index.js:1-15](), [public/assets/helpers/loader.js:1-30](), [README.md:10-21]()

## Plugin System and Extensibility

The core philosophy of Filestash is its plugin-driven nature. Plugins are registered in the server-side `init()` functions and linked into the main binary [server/plugin/index.go:48-50]().

### Code Entity Bridge: Plugin Registration

```mermaid
graph LR
    subgraph "Registry"
        Hooks["server/common/plugin.go"]
    end

    subgraph "Backend Plugins"
        S3["server/plugin/plg_backend_s3"]
        SFTP["server/plugin/plg_backend_sftp"]
        Local["server/plugin/plg_backend_local"]
        Git["server/plugin/plg_backend_git"]
    end

    subgraph "Specialized Handlers"
        MCP["server/plugin/plg_handler_mcp"]
        Console["server/plugin/plg_handler_console"]
        Scanner["server/plugin/plg_security_scanner/index.go"]
    end

    S3 --> Hooks
    SFTP --> Hooks
    Local --> Hooks
    Git --> Hooks
    MCP --> Hooks
    Console --> Hooks
    Scanner --> Hooks
```
*Figure 2: Plugin registration pattern linking backend modules and handlers to the core plugin hooks.*

Filestash supports a wide variety of plugin types:
- **Authentication**: LDAP, Htpasswd, WordPress, Passthrough, and Local [server/plugin/index.go:5-9]().
- **Backends**: S3, SFTP, WebDAV, Git, MySQL, NFS, Samba, and many more [server/plugin/index.go:10-30]().
- **Editors/Viewers**: CodeMirror, WOPI (Office), and specialized image/video transcoders [server/plugin/index.go:31-44]().
- **Gateways**: The MCP (Model Context Protocol) handler exposes storage to AI agents [server/plugin/index.go:34]().
- **Security**: Active protection against scanners via gzip bombs or "billions of lol" XML attacks [server/plugin/plg_security_scanner/index.go:14-16]().

Sources: [server/plugin/index.go:1-50](), [server/plugin/plg_security_scanner/index.go:1-35](), [README.md:20-22]()

## Build and Deployment

Filestash uses a `Makefile` to coordinate the build process, which includes generating code and building the Go binary with specific tags like `fts5` for search capabilities [Makefile:9-10]().

| Tool | Purpose | Source Citation |
|------|---------|-----------------|
| **Go** | Primary backend language (v1.26) | [go.mod:3](), [docker/Dockerfile:9]() |
| **Node/NPM** | Frontend dependency management and linting | [Jenkinsfile:45-50]() |
| **Make** | Build automation (`make init`, `make build`) | [Makefile:1-10]() |
| **Docker** | Containerization for deployment (multi-stage build) | [docker/Dockerfile:1-36]() |

The project supports containerized deployment via Docker and automated CI/CD via Jenkins, which runs smoke tests, frontend lints, and backend unit tests [Jenkinsfile:33-69]().

For details, see [Installation and Deployment](#1.2).

Sources: [Makefile:1-10](), [docker/Dockerfile:1-36](), [Jenkinsfile:1-82](), [go.mod:1-51]()

## Summary

Filestash is designed to be a lightweight core with a comprehensive plugin system to handle opinions and extensibility [README.md:16](). By abstracting storage and authentication, it provides a unified platform for file management, automation, and AI integration.

- [System Architecture](#1.1) — Overall model and plugin system details.
- [Installation and Deployment](#1.2) — Setting up Filestash via Docker and Make.
- [Core Server Components](#2) — Configuration and static assets.
- [File Management](#3) — Storage abstraction and upload systems.
- [File Viewers and Editors](#4) — Handling different MIME types and office docs.
- [Authentication and User Management](#5) — Session security and auth methods.
- [Administration](#6) — Admin UI and Workflow engine.
- [UI Components](#7) — Frontend framework details.
- [Advanced Features and Integrations](#8) — AI Gateway (MCP) and SDKs.

Sources: [README.md:10-23]()

---

