<!-- source: DeepWiki mcp.deepwiki.com · repo leemysw/yovoice · page 3 Interfaces: CLI, HTTP API, MCP and Agent Skill · fetched 2026-11-12 -->

# Interfaces: CLI, HTTP API, MCP and Agent Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cmd/yovoice/main.go
- docs/cli.md
- docs/cli_zh.md
- internal/desktop/server.go
- internal/remote/api.go

</details>



This page provides a high-level overview of the non-GUI entrypoints exposed by yovoice [cmd/yovoice/main.go:29-58](). These interfaces allow headless execution, remote orchestration, local automation, and integration with AI coding assistants without relying on the React desktop workbench UI.

For deep technical details, implementation specifics, and parameter schemas, please refer to the child pages:
- [Command Line Interface](#3.1)
- [Remote HTTP API and MCP Server](#3.2)
- [Local API and Desktop RPC Bridge](#3.3)
- [Agent Skill](#3.4)

---

## Architecture and Interface Topology

yovoice exposes multiple orthogonal entrypoints that route commands and requests into the core `workbench.Workbench` [internal/remote/api.go:22-23]() and `desktop.Server` [internal/desktop/server.go:16-17]() layers. 

### Diagram: Interface Entrypoints and Core Execution Routes
```mermaid
graph TD
    CLI["CLI Command Execution"] -->|cmd/yovoice/main.go| WB[workbench.Workbench]
    RemoteHTTP["Remote HTTP API & MCP"] -->|internal/remote/api.go| WB
    DesktopUI["Desktop App WebView"] -->|internal/desktop/server.go| WB
    AgentSkill["Agent Skill SKILL.md"] -->|skills/yovoice| CLI
    AgentSkill -->|HTTP / MCP| RemoteHTTP
```
*Sources: [cmd/yovoice/main.go:1-70](), [internal/remote/api.go:21-34](), [internal/desktop/server.go:16-27]()*

---

## 3.1. Command Line Interface

The standalone Command Line Interface (CLI) is implemented in `cmd/yovoice` [cmd/yovoice/main.go:1-58]() and documented in `docs/cli.md` [docs/cli.md:1-116](). It provides complete headless control over model setup, voice importing, speech generation, and music score rendering.

Key capabilities include:
- **Service & Daemon Management**: Commands like `serve` and `mcp` enable running yovoice as a persistent HTTP/MCP server or a stdio-based Model Context Protocol subprocess [cmd/yovoice/main.go:29-32]().
- **Model and Voice Operations**: `setup`, `models list`, `models download`, `voices list`, and `voices import` manage local model weights and custom reference audio voices [cmd/yovoice/main.go:34-38]().
- **Headless Generation**: The `generate` command accepts text files or inline arguments, handling automatic audio conversion and output writing [cmd/yovoice/main.go:39-58]().
- **Music Score Rendering**: The `score` subcommand (`render`, `midi`, `from-midi`) processes music notation independently of the neural TTS inference engine [cmd/yovoice/main.go:40]().

For installation instructions, platform-specific binaries, flag definitions, and usage examples, see [Command Line Interface](#3.1).

*Sources: [cmd/yovoice/main.go:1-58](), [docs/cli.md:1-116]()*

---

## 3.2. Remote HTTP API and MCP Server

The remote API package (`internal/remote`) implements an authenticated HTTP server and an integrated Model Context Protocol (MCP) endpoint [internal/remote/api.go:1-52](). It is designed for secure headless deployments and remote machine orchestration.

Key design attributes:
- **Token Authentication**: Requires a minimum 32-character `YOVOICE_API_TOKEN` passed via the `Authorization: Bearer` header [internal/remote/api.go:39]() and rejects browser cross-origin requests [internal/remote/api.go:44-46]().
- **Asynchronous Task Management**: Supports submission, querying, cancellation, and downloading of generation jobs via `/v1/jobs/` and audio endpoints [internal/remote/api.go:53-64]().
- **MCP Integration**: Exposes model context protocol tools (such as score rendering and speech synthesis) via `/mcp` [internal/remote/api.go:48-51]().

### Diagram: Remote API and MCP Request Lifecycle
```mermaid
graph TD
    Client[RemoteClient] -->|Bearer Token & HTTP| Server[remote.API.ServeHTTP]
    Server -->|Auth OK & Non-Browser| Router{Request Path}
    Router -->|"/v1/generate"| Gen[remote.API.generate]
    Router -->|"/mcp"| MCP[remote.API.newMCPHandler]
    Router -->|"/v1/status"| Status[workbench.RuntimeReady]
    Gen -->|Call| WB[workbench.Workbench.Synthesize]
```
*Sources: [internal/remote/api.go:36-80](), [internal/remote/api.go:148-158]()*

For endpoint schemas, authentication rules, job states, and MCP tool declarations, see [Remote HTTP API and MCP Server](#3.2).

*Sources: [internal/remote/api.go:1-171]()*

---

## 3.3. Local API and Desktop RPC Bridge

The desktop server package (`internal/desktop`) bridges the native desktop host applications (macOS WKWebView and Windows WebView2) with the Go backend [internal/desktop/server.go:1-27](). 

Key characteristics:
- **Secured Local IPC**: Uses cookie-based secrets (`vw-...`) and strict loopback validation (`127.0.0.1`) to process frontend RPC calls (`/api/call`) [internal/desktop/server.go:55-60]() and Server-Sent Events (`/api/state-events`) [internal/desktop/server.go:90-113]().
- **Desktop RPC Methods**: Translates workbench operations and manages local API toggle settings (`localApi.enabled`, `localApi.port`) through `desktop.Server.call` [internal/desktop/server.go:35-53]().

For server configuration, IPC protocol details, and UI integration settings, see [Local API and Desktop RPC Bridge](#3.3).

*Sources: [internal/desktop/server.go:1-149]()*

---

## 3.4. Agent Skill

The Agent Skill package (`skills/yovoice`) provides standardized instructions and context templates for AI coding assistants (such as Claude Code, Cursor, and Claude Desktop) [docs/cli.md:112-116](). 

It packages CLI usage workflows, score formatting rules, and remote service connection guides, allowing AI agents to autonomously read text files, select voices, generate audio, and render musical arrangements [docs/cli.md:112-116]().

For setup instructions and agent skill definitions, see [Agent Skill](#3.4).

*Sources: [docs/cli.md:112-116]()

---

