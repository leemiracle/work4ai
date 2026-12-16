<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · page 5 CLI and Tooling · fetched 2026-11-13 -->

# CLI and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/cli/overview.mdx](docs/cli/overview.mdx)
- [docs/deployment/fastmcp-gateway.mdx](docs/deployment/fastmcp-gateway.mdx)
- [docs/deployment/http.mdx](docs/deployment/http.mdx)
- [docs/deployment/server-configuration.mdx](docs/deployment/server-configuration.mdx)
- [docs/getting-started/welcome.mdx](docs/getting-started/welcome.mdx)
- [docs/unify-intent.js](docs/unify-intent.js)
- [docs/v2-navigation.json](docs/v2-navigation.json)
- [fastmcp_slim/README.md](fastmcp_slim/README.md)
- [fastmcp_slim/fastmcp/cli/cli.py](fastmcp_slim/fastmcp/cli/cli.py)
- [tests/cli/test_run.py](tests/cli/test_run.py)

</details>



This page serves as the parent guide for the FastMCP command-line interface (`fastmcp`) and the `fastmcp-remote` bridge package. The CLI provides a comprehensive suite of type-safe tools for managing the entire Model Context Protocol (MCP) server and client lifecycle—ranging from local development and hot-reloading to production deployment, credential management, and cross-editor installation.

For deep technical details, implementation specifics, and advanced usage options, refer to the child pages:
- **CLI Overview (#5.1)**: Command layout, resolution rules, and general discovery patterns.
- **Running Servers (#5.2)**: Direct server execution, module mode, and reload loops.
- **Development Tools (#5.3)**: Inspector integrations, app previews, and capability reporting.
- **Installation and Deployment (#5.4)**: Client registrations (Cursor, Claude Desktop, Gemini CLI, Goose) and Prefect Horizon / gateway deployment.
- **Other CLI Commands (#5.5)**: Utility commands like `list`, `call`, `mcp-json`, and code generation (`generate-cli`).
- **fastmcp-remote Bridge (#5.6)**: Bridging stdio-only MCP hosts to remote HTTP/SSE endpoints.

---

## CLI System Architecture

The command-line interface is built using [cyclopts](https://github.com/BrianPugh/cyclopts) to provide type-safe argument parsing directly from Python function signatures [fastmcp_slim/fastmcp/cli/cli.py:1-16](). The root application entrypoint is defined in `app = cyclopts.App(name="fastmcp", ...)` [fastmcp_slim/fastmcp/cli/cli.py:41-47](), which mounts specialized sub-applications like `dev_app` [fastmcp_slim/fastmcp/cli/cli.py:141-143]() for development tooling and `auth_app` [fastmcp_slim/fastmcp/cli/cli.py:23-23]() for credential handling.

```mermaid
graph TD
    User["User Terminal"] -->|Invokes command| CycloptsApp["app = cyclopts.App() \n fastmcp_slim/fastmcp/cli/cli.py:41"]
    
    CycloptsApp -->|Subcommand| RunCmd["run() \n fastmcp_slim/fastmcp/cli/run.py"]
    CycloptsApp -->|Subcommand| DevApp["dev_app = cyclopts.App() \n fastmcp_slim/fastmcp/cli/cli.py:141"]
    CycloptsApp -->|Subcommand| InstallApp["install_app \n fastmcp_slim/fastmcp/cli/install/"]
    CycloptsApp -->|Subcommand| AuthApp["auth_app \n fastmcp_slim/fastmcp/cli/auth.py"]

    DevApp --> InspectorCmd["inspector() \n fastmcp_slim/fastmcp/cli/cli.py:146"]
    DevApp --> AppsCmd["apps() \n fastmcp_slim/fastmcp/cli/apps_dev.py"]

    RunCmd --> ServerSpec["FileSystemSource \n fastmcp/utilities/mcp_server_config/v1/sources/filesystem.py"]
    ServerSpec --> FastMCPServer["FastMCP Instance \n fastmcp/server/server.py"]
```
*Sources: [fastmcp_slim/fastmcp/cli/cli.py:41-47](), [fastmcp_slim/fastmcp/cli/cli.py:141-143](), [tests/cli/test_run.py:61-64]()

---

## 5.1 CLI Overview

The CLI Overview introduces core command routing, environment detection, and server specification (server spec) resolution. When invoking commands like `fastmcp list` or `fastmcp call`, FastMCP automatically resolves whether the target is a remote URL, a local Python file, an `mcp.json` configuration file, or an installed editor entry.

For details, see [CLI Overview](#5.1).

*Sources: [docs/cli/overview.mdx:36-84]()

---

## 5.2 Running Servers

The `fastmcp run` command executes local or configured servers with support for module paths, entrypoint object specification (e.g., `server.py:my_app`), auto-reload file watching, and project preparation via `uv` dependency resolution.

For details, see [Running Servers](#5.2).

*Sources: [tests/cli/test_run.py:20-21](), [docs/deployment/server-configuration.mdx:20-28]()

---

## 5.3 Development Tools

Development commands such as `fastmcp dev inspector` spin up local proxy servers tied to the official MCP Inspector web UI for interactive tool and resource testing. The `fastmcp dev apps` command provides a dedicated preview UI for interactive Prefab App components.

For details, see [Development Tools](#5.3).

*Sources: [fastmcp_slim/fastmcp/cli/cli.py:143-210](), [tests/cli/test_run.py:14-15]()

---

## 5.4 Installation and Deployment

FastMCP simplifies client integration by automatically writing configurations for editors and agents such as Claude Desktop, Cursor, Claude Code, Gemini CLI, and Goose. Additionally, the platform integrates with FastMCP Gateway (Prefect Horizon) for cloud-native deployments, branch previews, and OAuth authentication.

For details, see [Installation and Deployment](#5.4).

*Sources: [docs/cli/overview.mdx:23-24](), [docs/deployment/fastmcp-gateway.mdx:8-12]()

---

## 5.5 Other CLI Commands

This section covers supporting operational commands including `fastmcp list`, `fastmcp call`, `fastmcp mcp-json`, version inspection, and `generate-cli` scaffolding which translates tool schemas into standalone typed command-line applications and LLM agent instruction files (`SKILL.md`).

For details, see [Other CLI Commands](#5.5) and [generate-cli Scaffolding](#5.5.1).

*Sources: [docs/cli/overview.mdx:18-34](), [fastmcp_slim/fastmcp/cli/generate.py:1-40]()

---

## 5.6 fastmcp-remote Bridge

The `fastmcp-remote` package acts as a standalone bridge utility enabling stdio-only MCP host environments (such as legacy desktop clients) to securely communicate with remote HTTP or Server-Sent Events (SSE) MCP servers, incorporating OAuth credential exchange, custom headers, and TLS validation options.

For details, see [fastmcp-remote Bridge](#5.6).

*Sources: [fastmcp_slim/fastmcp/cli/cli.py:21-35]()

---

