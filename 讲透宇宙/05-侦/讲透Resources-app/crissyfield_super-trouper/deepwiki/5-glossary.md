<!-- source: DeepWiki mcp.deepwiki.com · repo crissyfield/super-trouper · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [internal/frida/manager.go](internal/frida/manager.go)

</details>



## Purpose and Scope

This page provides formal technical definitions for core concepts, domain entities, architectural abstractions, and CGO interop primitives used across the `super-trouper` codebase. Each entry details its role, operational semantics, and relevant code pointers.

Sources: [README.md:1-175](), [AGENTS.md:1-42]()

---

## Core Concepts & System Architecture Definitions

### Model Context Protocol (MCP)
An open protocol enabling coding agents to securely interact with local tools and data sources. In Super Trouper, the MCP server operates exclusively over standard input/output (`STDIO`) transport [README.md:15] and registers tool groups initialized via `internal/mcpserver/server.go` [AGENTS.md:20].

Sources: [README.md:15](), [AGENTS.md:20]()

### Frida
A dynamic code instrumentation toolkit for native apps [README.md:13]. Super Trouper embeds Frida Core through static linking [README.md:28], interfacing with its event loops, device managers, and script engines via CGO.

Sources: [README.md:13](), [README.md:28]()

### Frida Core DevKit
The precompiled native library distribution (e.g., version 17.23.3) providing `frida-core.h` and `libfrida-core.a` [AGENTS.md:5,14]. It is linked at build time using `CGO_CFLAGS` and `CGO_LDFLAGS` [README.md:67-69].

Sources: [README.md:28](), [AGENTS.md:5-14]()

### Opaque Handles
String identifiers used by MCP tools to reference active runtime entities (such as devices, sessions, scripts, and pattern projects) without exposing native memory pointers [README.md:19, AGENTS.md:22]. State maps guarded by `MCPServer.mu` map these handles to their respective underlying structs [AGENTS.md:22].

Sources: [README.md:19](), [AGENTS.md:22]()

### Evaluator
A persistent per-session runtime environment built from an embedded TypeScript template (`internal/frida/assets/evaluator.ts`) and compiled via `Manager.BuildScript` [AGENTS.md:24]. It manages wire-format requests and responses for dynamic script execution and memory manipulation [AGENTS.md:24].

Sources: [AGENTS.md:24]()

### CodeShare
The Frida CodeShare catalog integration (`codeshare_search`, `codeshare_popular`, `codeshare_project`) allowing coding agents to discover, browse, and fetch community instrumentation scripts [README.md:17-18,141-143].

Sources: [README.md:17-18,141-143]()

```mermaid
graph TD
    "CodingAgent" -->|"MCP Tools STDIO"| "MCPServer[internal/mcpserver/server.go]"
    "MCPServer" -->|"Opaque Handles"| "Device[internal/frida/device.go]"
    "Device" -->|"Session Attach"| "Evaluator[internal/frida/evaluator.ts]"
    "MCPServer" -->|"Catalog Queries"| "CodeShareClient"
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Core Concepts.*

Sources: [README.md:15](), [AGENTS.md:20-22](), [internal/frida/manager.go:1-570]()

---

## CGO & Native Interoperability Definitions

### `newCancellable`
A CGO helper function defined in `internal/frida/utils.go` [AGENTS.md:23] that bridges a Go `context.Context` to a native GLib `GCancellable` instance, enabling proper operation cancellation across the C boundary.

Sources: [AGENTS.md:23]()

### `consumeGError`
A CGO utility function defined in `internal/frida/utils.go` [AGENTS.md:23] that inspects a native `GError` pointer returned by Frida/GLib C APIs, extracts the error message, frees the native structure, and wraps it into a standard Go error using `%w` formatting.

Sources: [AGENTS.md:23]()

### Library Initialization & Reference Counting
Library lifecycle management (`acquireLibrary` and `releaseLibrary`) implemented in `internal/frida/library.go` [AGENTS.md:23]. It ensures that the underlying Frida core library is initialized exactly once and reference-counted across manager instances.

Sources: [AGENTS.md:23]()

```mermaid
graph TD
    "GoContext" -->|"newCancellable"| "GCancellable[internal/frida/utils.go]"
    "C_API_Call" -->|"Returns GError*"| "consumeGError[internal/frida/utils.go]"
    "ManagerLifecycle" -->|"acquireLibrary / releaseLibrary"| "LibraryRefCnt[internal/frida/library.go]"
```
*Figure 2: CGO and Native Interoperability Entity Space.*

Sources: [AGENTS.md:23]()

---

## Workspace & Storage Definitions

### Workspace Root
The shared package project root resolved by `WorkspaceRoot` (`internal/frida/manager.go:153-171`), defaulting to `os.UserCacheDir()/super-trouper/frida/<Frida version>/` [AGENTS.md:25]. It houses temporary script builds, installed npm packages, and persistent pattern projects.

Sources: [AGENTS.md:25](), [internal/frida/manager.go:153-171]()

### Pattern Projects
Persistent Hexpat/pat analysis projects stored under `patterns/<handle>/` inside the workspace root [AGENTS.md:25]. They support compilation against specific target ABIs (`Process.platform` and `Process.arch`) and module caching [AGENTS.md:26].

Sources: [AGENTS.md:25-26]()

### PackageManager & Compiler
Lazy subsystems managed by `Manager` (`internal/frida/manager.go:35-37`) that coordinate npm package installation and script compilation (`frida-compile`) using `workspaceMu` for concurrency safety [AGENTS.md:25-26].

Sources: [AGENTS.md:25-26](), [internal/frida/manager.go:28-38]()