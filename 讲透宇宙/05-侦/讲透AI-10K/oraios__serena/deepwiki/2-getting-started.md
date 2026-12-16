<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/01-about/050_acknowledgements.md](docs/01-about/050_acknowledgements.md)
- [docs/02-usage/010_installation.md](docs/02-usage/010_installation.md)
- [docs/02-usage/020_running.md](docs/02-usage/020_running.md)
- [docs/02-usage/025_jetbrains_plugin.md](docs/02-usage/025_jetbrains_plugin.md)
- [docs/02-usage/040_workflow.md](docs/02-usage/040_workflow.md)
- [docs/02-usage/999_additional-usage.md](docs/02-usage/999_additional-usage.md)
- [docs/03-special-guides/serena_on_chatgpt.md](docs/03-special-guides/serena_on_chatgpt.md)
- [test/serena/test_cli_project_commands.py](test/serena/test_cli_project_commands.py)

</details>



This page serves as the entry point for new users setting up and running Serena. It provides a high-level overview of the sequential steps required to get the toolkit operational: installing prerequisites, configuring and connecting MCP clients, managing project workflows, and integrating custom agent frameworks. 

For detailed technical instructions, refer to the child pages:
- **Installation and Prerequisites:** [Installation and Prerequisites](#2.1)
- **Client Integration:** [Client Integration](#2.2)
- **Project Workflow:** [Project Workflow](#2.3)
- **Custom Agents and Framework Integration:** [Custom Agents and Framework Integration](#2.4)

For a deeper look into the system internals, see [System Architecture](#3).

Sources: [docs/02-usage/010_installation.md:1-9](), [docs/02-usage/020_running.md:1-15]()

---

## How Serena Works at a Glance

Serena exposes IDE-like, symbol-level code tools through a Model Context Protocol (MCP) server or direct API integrations. An LLM client calls those tools during its reasoning loop, backed either by language servers (LSP via `Solid-LSP`) or the `JetBrains` plugin backend [docs/02-usage/025_jetbrains_plugin.md:21-33]().

**High-Level Setup Flow:**

```mermaid
flowchart TD
    S1["[Step 1: Install]\nuv tool install -p 3.13 serena-agent"]
    S2["[Step 2: Connect MCP Client]\ne.g., Claude Code, VSCode, Codex"]
    S3["[Step 3: Create Project & Onboard]\nserena project create + memories"]
    S1 --> S2 --> S3
```
Sources: [docs/02-usage/010_installation.md:20-25](), [docs/02-usage/020_running.md:34-53](), [docs/02-usage/040_workflow.md:7-13]()

---

## Step 1 — Installation and Prerequisites

Serena is managed by the `uv` package manager [docs/01-about/050_acknowledgements.md:24-34](). To install the agent globally on your system, run:

```bash
uv tool install -p 3.13 serena-agent
```
[docs/02-usage/010_installation.md:23-23]()

After installation, initialize your preferred code intelligence backend using `serena init` or `serena init -b JetBrains` [docs/02-usage/010_installation.md:27-33]().

For detailed instructions on platform compatibility, pyproject.toml entry points (`serena`, `serena-agent`, `serena-hooks`), the `serena init` command, and offline dependency downloading, see [Installation and Prerequisites](#2.1).

Sources: [docs/02-usage/010_installation.md:1-51]()

---

## Step 2 — Connecting an MCP Client

The Serena MCP server is started via the command line and communicates over standard input/output streams (`stdio`) or streamable HTTP [docs/02-usage/020_running.md:34-70](). 

```bash
serena start-mcp-server [options]
```
[docs/02-usage/020_running.md:23-23]()

Clients such as Claude Code, VSCode, Codex, and ChatGPT can be configured using `serena setup` or manual JSON configuration files [docs/02-usage/030_clients.md:1-145]().

For comprehensive guides on connecting various clients, transport modes, `ClientSetupHandler` auto-registration, and utility scripts like `serena-hooks`, see [Client Integration](#2.2).

Sources: [docs/02-usage/020_running.md:19-102](), [docs/03-special-guides/serena_on_chatgpt.md:14-25]()

---

## Step 3 — Project Workflow

Serena operates around a project-based workflow where a target directory contains code and a configuration file (`.serena/project.yml`) [docs/02-usage/040_workflow.md:3-5](). 

Key phases include explicit or implicit project creation, pre-caching via `serena project index`, project activation, and onboarding via persistent project `memories` [docs/02-usage/040_workflow.md:10-13]().

For a complete walkthrough of project configuration, local overrides (`project.local.yml`), indexing, activation, and editing/planning modes, see [Project Workflow](#2.3).

Sources: [docs/02-usage/040_workflow.md:1-134]()

---

## Custom Agents and Framework Integration

Beyond the standard MCP protocol, Serena can be integrated directly into custom agent frameworks such as Agno (`SerenaAgnoToolkit`, `SerenaAgnoAgentProvider`), executed via scripts (`scripts/agno_agent.py`, `scripts/mcp_server.py`), or monitored using the GUI log viewer [docs/02-usage/025_jetbrains_plugin.md:38-56]().

For implementation details on embedding Serena tools outside MCP, see [Custom Agents and Framework Integration](#2.4).

Sources: [docs/02-usage/025_jetbrains_plugin.md:38-56]()

---

## System Component Map

The following diagrams map user-facing commands and configuration files to the internal Python classes and execution paths in the codebase.

**Diagram: Entry Points to Internal Components**

```mermaid
flowchart LR
    serenacmd["serena CLI"]
    toplevel["serena.cli:top_level"]
    startmcp["start-mcp-server\nserena.cli:start_mcp_server"]
    projcmds["project create / index\nProjectCommands"]
    factory["SerennMCPFactory\nsrc/serena/mcp.py"]
    agent["SerenaAgent\nsrc/serena/agent.py"]
    registry["ToolRegistry\nsrc/serena/tools/registry.py"]
    lsmgr["LanguageServerManager\nsrc/solidlsp/manager.py"]
    globalcfg["SerenaConfig\nsrc/serena/config/serena_config.py"]
    projcfg["ProjectConfig\nsrc/serena/config/serena_config.py"]
    ctx["SerenaAgentContext\nsrc/serena/config/context.py"]
    mode["SerenaAgentMode\nsrc/serena/config/mode.py"]
    codebase["Project Codebase"]

    serenacmd --> toplevel
    toplevel --> startmcp
    toplevel --> projcmds
    startmcp --> factory
    factory --> agent
    agent --> registry
    agent --> lsmgr
    agent --> globalcfg
    agent --> projcfg
    agent --> ctx
    agent --> mode
    lsmgr --> codebase
```
Sources: [docs/02-usage/020_running.md:1-176](), [docs/02-usage/050_configuration.md:10-15](), [test/serena/test_cli_project_commands.py:1-15]()

---

**Diagram: Client-to-Codebase Request Path**

```mermaid
flowchart LR
    client["MCP Client\ne.g., ClaudeCode, VSCode, Codex"]
    transport["Transport Layer\nstdio or streamable-http"]
    mcpfactory["SerenaMCPFactory\nsrc/serena/mcp.py"]
    agent["SerenaAgent\nsrc/serena/agent.py"]
    tool["Tool.apply()\nFindSymbolTool, ReplaceSymbolBodyTool"]
    lsmgr["LanguageServerManager\nsrc/solidlsp/manager.py"]
    ls["SolidLanguageServer\nPyrightServer, Gopls, RustAnalyzer"]
    fs["Filesystem\n.serena/project.yml, source files"]

    client -->|"MCP tool call"| transport
    transport --> mcpfactory
    mcpfactory --> agent
    agent --> tool
    tool --> lsmgr
    lsmgr --> ls
    ls --> fs
```
Sources: [docs/02-usage/020_running.md:34-70](), [docs/02-usage/030_clients.md:9-16]()

---

## Language Backend Choice

Serena supports two primary code intelligence backends:

| Backend | How to Enable | Characteristics |
|---|---|---|
| **Language servers (LSP)** | Default (`serena init`) | Uses the `Solid-LSP` framework. Supports 30+ language servers [docs/01-about/050_acknowledgements.md:24-34](). |
| **JetBrains plugin** | `serena init -b JetBrains` | Leverages IDE indexing, refactoring, external libraries, and debugging [docs/02-usage/025_jetbrains_plugin.md:38-56](). |

The backend is resolved at startup and determines how semantic tools retrieve and manipulate symbols [docs/02-usage/025_jetbrains_plugin.md:104-111]().

Sources: [docs/02-usage/010_installation.md:27-35](), [docs/02-usage/025_jetbrains_plugin.md:38-111]()

---

## Quick Command Reference

| Task | Command |
|---|---|
| Start MCP server (stdio) | `serena start-mcp-server` [docs/02-usage/020_running.md:50-50]() |
| Start MCP server (HTTP, port 9121) | `serena start-mcp-server --transport streamable-http --port 9121` [docs/02-usage/020_running.md:65-65]() |
| Create project in current directory | `serena project create` [docs/02-usage/020_running.md:133-133]() |
| Index a project | `serena project index` [docs/02-usage/020_running.md:139-139]() |
| Edit global config | `serena config edit` [docs/02-usage/020_running.md:148-148]() |
| List available contexts | `serena context list` [docs/02-usage/020_running.md:151-151]() |
| List available modes | `serena mode list` [docs/02-usage/020_running.md:160-160]() |
| Setup Claude Code | `serena setup claude-code` [docs/02-usage/030_clients.md:107-107]() |

Sources: [docs/02-usage/020_running.md:120-174](), [docs/02-usage/030_clients.md:107-107]()

---

