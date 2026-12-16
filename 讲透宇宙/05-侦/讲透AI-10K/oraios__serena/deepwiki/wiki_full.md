# Page: Introduction to Serena

# Introduction to Serena

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/01-about/020_programming-languages.md](docs/01-about/020_programming-languages.md)
- [pyproject.toml](pyproject.toml)
- [server.json](server.json)
- [src/serena/__init__.py](src/serena/__init__.py)
- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [src/solidlsp/ls_config.py](src/solidlsp/ls_config.py)
- [test/conftest.py](test/conftest.py)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This document provides a high-level technical introduction to Serena, an LLM-agnostic coding agent toolkit [README.md:1-20] that equips Large Language Models (LLMs) with IDE-like semantic understanding and manipulation capabilities [README.md:17-18]. This page covers Serena's core architecture, key capabilities, supported languages, the two agent interfaces (`TOOLS` and `REPL`), and primary integration patterns.

Sources: [README.md:1-25](), [src/serena/agent.py:1-40]()

## What is Serena?
Serena is an **LLM-agnostic coding agent toolkit** designed to act as an IDE for coding agents [README.md:6-19]. While traditional coding assistants rely on regex matching, line numbers, or naive string searches, Serena provides **symbolic code understanding** [README.md:17-22] via language servers (LSP) [README.md:99-100] or JetBrains IDE plugins [README.md:101-104].

### Key Capabilities
- **Semantic Code Tools**: High-level symbolic operations such as symbol lookup, reference finding, renaming, and body replacement [README.md:17-18].
- **Model Context Protocol (MCP) Server**: Exposes agent capabilities directly to any MCP-compliant client (Claude Code, Cursor, VSCode, Zed, etc.) [README.md:19, 72-77].
- **SolidLSP Integration**: A robust abstraction layer over 40+ language servers, providing language-agnostic semantic code analysis [README.md:108-113].
- **Agent Interfaces**: Supports both the classic multi-tool interface (`AgentInterface.TOOLS`) and the modern REPL-based code execution interface (`AgentInterface.REPL`) [src/serena/config/serena_config.py:137-166].
- **Project & Memory Management**: Automated project scanning, ignore specification (`GitignoreParser`), and persistent named memories in `.serena/memories/` [src/serena/project.py:62-114].

Sources: [README.md:17-25](), [src/serena/config/serena_config.py:137-166](), [src/serena/project.py:62-114]()

## Architecture Overview and Data Flow
Serena's architecture bridges natural language instructions from LLM clients into precise programmatic operations on code entities via language servers or REPL execution.

**Diagram: Serena System Architecture and Component Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserQuery["LLM_User_Prompt"]
        MCPClient["MCP_Client_ClaudeCode_Cursor"]
    end

    subgraph "BridgeAndTransportLayer [src/serena/mcp.py]"
        MCPFactory["SerenaMCPFactory"]
        FastMCP["FastMCP_Server"]
        FastMCPTool["SerenaFastMCPTool"]
    end

    subgraph "AgentCore [src/serena/agent.py]"
        Agent["SerenaAgent"]
        TaskExec["TaskExecutor"]
        ToolReg["ToolRegistry"]
        Repl["SerenaRepl"]
    end

    subgraph "CodeEntitySpace [src/solidlsp/]"
        Project["Project"]
        LSManager["LanguageServerManager"]
        SolidLS["SolidLanguageServer"]
        Symbols["UnifiedSymbolInformation"]
    end

    UserQuery --> MCPClient
    MCPClient -->|"stdio / HTTP"| FastMCP
    FastMCP -->|"instantiated by"| MCPFactory
    MCPFactory -->|"exposes tools via"| FastMCPTool
    FastMCPTool -->|"invokes"| Agent
    Agent -->|"dispatches via"| TaskExec
    Agent -->|"uses"| ToolReg
    Agent -->|"executes code in"| Repl
    Agent -->|"activates"| Project
    Project -->|"manages"| LSManager
    LSManager -->|"spawns"| SolidLS
    SolidLS -->|"retrieves"| Symbols
```
Sources: [src/serena/agent.py:212-300](), [src/serena/project.py:62-120](), [src/solidlsp/ls_config.py:120-186]()

## Supported Programming Languages
Serena supports over 40 programming languages [README.md:112] through the `SolidLanguageServer` framework [src/solidlsp/ls_config.py:120-186] and the JetBrains backend [README.md:115-120].

| Ecosystem / Category | Representative Language Servers (`LanguageServerId`) | Key Source Extensions |
|----------------------|-------------------------------------------------------|-----------------------|
| **JVM** | `LanguageServerId.JAVA` (JDTLS), `LanguageServerId.KOTLIN`, `LanguageServerId.SCALA`, `LanguageServerId.GROOVY` | `.java`, `.kt`, `.scala`, `.groovy` [src/solidlsp/ls_config.py:128-174] |
| **Web & TypeScript** | `LanguageServerId.TYPESCRIPT`, `LanguageServerId.TYPESCRIPT_TSGO`, `LanguageServerId.VUE`, `LanguageServerId.SVELTE`, `LanguageServerId.ASTRO` | `.ts`, `.js`, `.vue`, `.svelte`, `.astro` [src/solidlsp/ls_config.py:131-185], [CHANGELOG.md:89] |
| **.NET & Systems** | `LanguageServerId.CSHARP` (Roslyn), `LanguageServerId.VBNET`, `LanguageServerId.FSHARP`, `LanguageServerId.RUST`, `LanguageServerId.CPP` | `.cs`, `.vb`, `.fs`, `.rs`, `.cpp`, `.h` [src/solidlsp/ls_config.py:125-136, 162] |
| **Scripting & Others** | `LanguageServerId.PYTHON`, `LanguageServerId.GO`, `LanguageServerId.RUBY`, `LanguageServerId.ELIXIR`, `LanguageServerId.ZIG`, `LanguageServerId.PHP` | `.py`, `.go`, `.rb`, `.ex`, `.zig`, `.php` [src/solidlsp/ls_config.py:127-150] |

Sources: [README.md:112-120](), [src/solidlsp/ls_config.py:120-186](), [CHANGELOG.md:89]()

## The Two Agent Interfaces: Tools vs. REPL
Serena supports two alternative interfaces for the LLM agent to interact with its toolset, configured via `AgentInterface` [src/serena/config/serena_config.py:137-166]:

1. **`AgentInterface.TOOLS` (Classic Tool Interface)**: Each operation (e.g., `FindSymbolTool`, `ReplaceSymbolBodyTool`) is exposed as an individual MCP tool [src/serena/config/serena_config.py:141-146]. Tool availability is filtered dynamically through `ToolSet` and `AvailableTools` [src/serena/agent.py:80-130].
2. **`AgentInterface.REPL` (REPL Code Execution Interface)**: Operations are accessed programmatically by executing Python code within a sandboxed environment (`SerenaRepl`) via the `serena_repl` tool [src/serena/config/serena_config.py:147-152, src/serena/repl/repl.py]. The toolset is fixed, and functionality is controlled via API inclusion/exclusion definitions (`ApiInclusionDefinition`) [src/serena/config/serena_config.py:97-118, 147-152].

**Diagram: Agent Interface Dispatch and Execution Flow**
```mermaid
graph TB
    subgraph "AgentInterfaceSelection [src/serena/config/serena_config.py]"
        AgentInterface["AgentInterface Enum"]
        ToolsOption["AgentInterface.TOOLS"]
        ReplOption["AgentInterface.REPL"]
    end

    subgraph "ClassicToolsMode [src/serena/tools/]"
        ToolReg["ToolRegistry"]
        IndTools["IndividualMCPTools"]
    end

    subgraph "REPLExecutionMode [src/serena/repl/]"
        ReplTool["SerenaReplTool"]
        SerenaRepl["SerenaRepl"]
        APIs["APIFacades"]
    end

    AgentInterface --> ToolsOption
    AgentInterface --> ReplOption

    ToolsOption --> ToolReg
    ToolReg --> IndTools

    ReplOption --> ReplTool
    ReplTool --> SerenaRepl
    SerenaRepl --> APIs
```
Sources: [src/serena/config/serena_config.py:137-166](), [src/serena/agent.py:53-76](), [src/serena/repl/repl.py]()

## Primary Integration Patterns
Serena integrates into developer workflows through several established patterns:
- **MCP Stdio / HTTP Server**: Launched directly by AI clients (Claude Code, Cursor, Zed) via `serena start-mcp-server` or connected via SSE/HTTP transports [README.md:72-85, src/serena/mcp.py:145-170].
- **CLI Commands**: Standalone utility commands managed by `TopLevelCommands` in `serena.cli` (`init`, `setup`, `start-mcp-server`) [src/serena/cli.py:164-175, pyproject.toml:65-68].
- **Hooks & Automation**: Client hooks managed via `serena-hooks` entry point for auto-approval, reminders, and plan guards [pyproject.toml:68, CHANGELOG.md:83-89].
- **Framework Embedding**: Embedding Serena tools into agent frameworks like Agno via `SerenaAgnoToolkit` [pyproject.toml:98].

Sources: [README.md:72-85](), [pyproject.toml:65-68](), [src/serena/cli.py:164-175](), [src/serena/mcp.py:145-170]()

---

# Page: Getting Started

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

# Page: Installation and Prerequisites

# Installation and Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/02-usage/010_installation.md](docs/02-usage/010_installation.md)
- [docs/03-special-guides/serena_on_chatgpt.md](docs/03-special-guides/serena_on_chatgpt.md)
- [pyproject.toml](pyproject.toml)
- [server.json](server.json)
- [src/serena/__init__.py](src/serena/__init__.py)
- [src/solidlsp/dependency_provider.py](src/solidlsp/dependency_provider.py)
- [test/serena/test_cli_download_ls_dependencies.py](test/serena/test_cli_download_ls_dependencies.py)
- [test/solidlsp/test_dependency_provider.py](test/solidlsp/test_dependency_provider.py)
- [uv.lock](uv.lock)

</details>



## Introduction and Scope

This page details the installation steps, system prerequisites, supported platforms, and entry point configurations for Serena. Serena is an LLM-agnostic coding agent toolkit designed to provide semantic code retrieval, editing capabilities, and language server integrations via the Model Context Protocol (MCP) or a REPL interface [docs/02-usage/010_installation.md:1-10](), [pyproject.toml:5-10]().

Serena is managed primarily through `uv` and `uvx`, relying on a Python 3.11+ environment and external language runtimes/servers [pyproject.toml:11](), [docs/02-usage/010_installation.md:5-9]().

Sources: [pyproject.toml:5-11](), [docs/02-usage/010_installation.md:1-10]()

## System Prerequisites and Supported Platforms

Before installing Serena, ensure your system satisfies the required Python version, package manager, and language runtime dependencies.

| Requirement | Specification | Purpose / Role |
| :--- | :--- | :--- |
| **Python** | `>= 3.11, < 3.15` | Core runtime for `SerenaAgent` and execution pipelines [pyproject.toml:11]() |
| **uv / uvx** | Latest | High-performance Python package and tool runner [docs/02-usage/010_installation.md:5-9]() |
| **Node.js & npm** | Version 22.18.0+ | Required for TypeScript, Vue, Svelte, and other web LSPs |
| **Rust / Cargo** | Stable | Required for `rust-analyzer` language backend support |
| **Git** | Latest | Required for version tracking and repository status inspection [src/serena/__init__.py:14-25]() |

### Supported Platforms
* **Linux**: Primary development and continuous integration target [CHANGELOG.md:74-75]()
* **Windows**: Native support including `pythonnet` bindings (`sys_platform == 'win32'`) [pyproject.toml:54-54]()
* **macOS**: Supported via standard Python and Node runtimes

Sources: [pyproject.toml:11-56](), [docs/02-usage/010_installation.md:5-17](), [src/serena/__init__.py:14-25]()

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserEnvironment["User_Operating_System"]
        NodeRuntime["Nodejs_Runtime"]
        PythonEnv["Python_3.11_Plus"]
    end

    subgraph "Code_Entity_Space"
        UvTool["uv_tool_install"]
        PyProject["pyproject.toml"]
        SolidLSP["SolidLanguageServer_Registry"]
    end

    UserEnvironment -->|provides| PythonEnv
    UserEnvironment -->|provides| NodeRuntime
    PythonEnv -->|executes| UvTool
    UvTool -->|reads| PyProject
    PyProject -->|configures| SolidLSP
```
**Diagram: Environment Prerequisites Mapping**
Sources: [pyproject.toml:11-20](), [docs/02-usage/010_installation.md:5-10]()

## Installation Steps Using `uv` and `uvx`

Serena is published as the `serena-agent` package on PyPI and is designed to be installed globally or run ephemerally via `uvx` [pyproject.toml:6-7](), [server.json:14-19]().

### Global Installation via `uv tool`
To install Serena as a globally available tool using Python 3.13:

```bash
uv tool install -p 3.13 serena-agent
```
[docs/02-usage/010_installation.md:21-25]()

### Updating and Uninstalling
* **Upgrade**: `uv tool upgrade serena-agent` [docs/02-usage/010_installation.md:38-40]()
* **Uninstall**: `uv tool uninstall serena-agent` [docs/02-usage/010_installation.md:47-51]()

Sources: [docs/02-usage/010_installation.md:21-51](), [pyproject.toml:6-7]()

## pyproject.toml Entry Points

Serena defines its core command-line executables under `[project.scripts]` in `pyproject.toml`. These map directly to underlying Python modules and functions.

| Script Name | Target Function | Role in Architecture |
| :--- | :--- | :--- |
| `serena` | `serena.cli:top_level` | Main command-line interface for configuration and project management [pyproject.toml:65-66]() |
| `serena-agent` | `serena.cli:top_level` | Alias script entry point for the agent toolkit [pyproject.toml:67-67]() |
| `serena-hooks` | `serena.hooks:hook_commands` | Client integration hooks utility (auto-approve, reminders) [pyproject.toml:68-68]() |

Sources: [pyproject.toml:65-69]()

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CLICommand["Terminal_Command"]
    end

    subgraph "Code_Entity_Space"
        ScriptEntry["pyproject.toml_scripts"]
        TopLevel["serena.cli:top_level"]
        Hooks["serena.hooks:hook_commands"]
    end

    CLICommand -->|invokes| ScriptEntry
    ScriptEntry -->|maps_serena| TopLevel
    ScriptEntry -->|maps_serena-hooks| Hooks
```
**Diagram: Entry Point Execution Mapping**
Sources: [pyproject.toml:65-69](), [src/serena/cli.py:1-1]()
Sources: [pyproject.toml:65-69]()

## Initializing Serena with `serena init`

Once installed, Serena requires configuration initialization. The `serena init` command sets up global settings and default backends.

```bash
# Initialize with the default Language Server (LSP) backend
serena init

# Initialize with the JetBrains IDE backend
serena init -b JetBrains
```
[docs/02-usage/010_installation.md:27-32]()

The initialization routine constructs user configuration hierarchies under Serena's path configuration, establishing defaults for project scanning, language backends, and logging.

Sources: [docs/02-usage/010_installation.md:27-35]()

## Offline Dependency Download and Language Servers

Certain language intelligence backends rely on external language servers whose dependencies can be pre-fetched or installed offline. Serena exposes this capability via the `download-ls-dependencies` CLI command [test/serena/test_cli_download_ls_dependencies.py:41-46]().

### Using `download-ls-dependencies`
You can download dependencies for specific language servers by passing their identifiers:

```bash
serena download-ls-dependencies python lua
```
[test/serena/test_cli_download_ls_dependencies.py:41-42]()

### Implementation Details
The CLI command invokes `TopLevelCommands.download_ls_dependencies`, which instantiates each requested `SolidLanguageServer` via `SolidLanguageServer.create()` and invokes its `.install_dependencies()` method [test/serena/test_cli_download_ls_dependencies.py:34-38](). Dependency providers (such as `LanguageServerDependencyProviderUvx`) coordinate with `uv` or external package managers to cache binaries inside the configured `ls_resources_dir` [test/solidlsp/test_dependency_provider.py:11-38]().

Sources: [test/serena/test_cli_download_ls_dependencies.py:1-62](), [test/solidlsp/test_dependency_provider.py:1-77]()

---

# Page: Client Integration

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/030_clients.md](docs/02-usage/030_clients.md)
- [docs/03-special-guides/cpp_setup.md](docs/03-special-guides/cpp_setup.md)
- [scripts/live_test_grok.py](scripts/live_test_grok.py)
- [src/serena/config/client_setup.py](src/serena/config/client_setup.py)
- [src/serena/hooks.py](src/serena/hooks.py)
- [src/serena/resources/config/contexts/antigravity.yml](src/serena/resources/config/contexts/antigravity.yml)
- [src/serena/resources/config/contexts/claude-code.yml](src/serena/resources/config/contexts/claude-code.yml)
- [src/serena/resources/config/contexts/codebuddy.yml](src/serena/resources/config/contexts/codebuddy.yml)
- [src/serena/resources/config/contexts/codex.yml](src/serena/resources/config/contexts/codex.yml)
- [src/serena/resources/config/contexts/copilot-cli.yml](src/serena/resources/config/contexts/copilot-cli.yml)
- [src/serena/resources/config/contexts/grok.yml](src/serena/resources/config/contexts/grok.yml)
- [src/serena/resources/config/contexts/ide.yml](src/serena/resources/config/contexts/ide.yml)
- [src/serena/resources/config/contexts/jb-ai-assistant.yml](src/serena/resources/config/contexts/jb-ai-assistant.yml)
- [src/serena/resources/config/contexts/junie.yml](src/serena/resources/config/contexts/junie.yml)
- [src/serena/resources/config/contexts/vscode.yml](src/serena/resources/config/contexts/vscode.yml)
- [src/serena/resources/config/contexts/zcode.yml](src/serena/resources/config/contexts/zcode.yml)
- [test/serena/config/test_client_setup.py](test/serena/config/test_client_setup.py)
- [test/serena/config/test_context_mode.py](test/serena/config/test_context_mode.py)
- [test/serena/config/test_grok_docs.py](test/serena/config/test_grok_docs.py)
- [test/serena/test_cli_setup.py](test/serena/test_cli_setup.py)
- [test/serena/test_hooks.py](test/serena/test_hooks.py)

</details>



This page covers how to connect Serena's Model Context Protocol (MCP) server to various MCP-compatible clients (including Claude Code, Codex, Grok, VSCode, ZCode, CodeBuddy, JetBrains, and ChatGPT), transport options, the `serena setup` command and `ClientSetupHandler` auto-registration, and the `serena-hooks` utility (`auto-approve`, `remind`, `activate`, `plan-guard`).

## Purpose and Scope

Serena functions as an LLM-agnostic coding agent toolkit [docs/02-usage/030_clients.md:1-9](). Connecting Serena to your editor or CLI assistant requires configuring transport options, context models, and automated hook utilities. This page outlines the architecture and integration steps required to bridge external clients with Serena's tool and agent layers.

Sources: [docs/02-usage/030_clients.md:1-9]()

---

## General Connection Approach

Connecting Serena to a client involves choosing a transport mode and an agent context:
1. **Transport Mode**: `stdio` (where the client spawns Serena as a subprocess) or `streamable-http`/`SSE` (where Serena runs as a persistent background service) [docs/02-usage/020_running.md:34-79]().
2. **Context**: Specifies the available tool sets and prompt directives tailored to the client's built-in capabilities [docs/02-usage/030_clients.md:34-39]().

### Per-Workspace vs. Global Configuration
- **Per-Workspace Clients** (e.g., VSCode, Claude Code): Use single-project contexts (`ide`, `claude-code`) by passing `--project <path>` or `--project-from-cwd` at startup [docs/02-usage/030_clients.md:24-29]().
- **Global Configuration Clients** (e.g., Codex, Claude Desktop, JetBrains): Require the agent to invoke the `activate_project` tool dynamically or via an initial user prompt [docs/02-usage/030_clients.md:30-33](), [docs/02-usage/030_clients.md:88-90]().

Sources: [docs/02-usage/020_running.md:34-79](), [docs/02-usage/030_clients.md:24-39]()

---

## Client Integration Architecture

The following diagram illustrates how external clients communicate with Serena's MCP server components, translating natural language tool calls into code operations via `SerenaFastMCPTool` and `SerenaAgent`.

Title: "Client Integration and MCP Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["External Client Workspace"]
        Client["MCP Client<br/>(ClaudeCode, VSCode, JetBrains, Codex)"]
    end

    subgraph "CodeEntitySpace" ["Serena MCP Server Process"]
        Factory["SerenaMCPFactory<br/>src/serena/mcp.py"]
        FastMCP["FastMCP Server Instance"]
        Agent["SerenaAgent<br/>src/serena/agent.py"]
        
        subgraph "ToolRegistrySpace" ["Tool Management"]
            Registry["ToolRegistry"]
            Tools["Tool Instances"]
            MCPTools["SerenaFastMCPTool"]
        end
    end

    Client -->|"stdio / HTTP/SSE"| FastMCP
    Factory -->|"creates"| FastMCP
    Factory -->|"initializes"| Agent
    Agent -->|"queries"| Registry
    Registry -->|"returns"| Tools
    Factory -->|"make_mcp_tool()"| Tools
    Tools -->|"wraps into"| MCPTools
    MCPTools -->|"registers with"| FastMCP
```

Sources: [src/serena/mcp.py:144-168](), [src/serena/mcp.py:175-185]()

---

## Transport Options

Serena supports multiple transport protocols depending on the client architecture:

1. **stdio (Default)**: The client spawns `serena start-mcp-server` as a subprocess. Communication takes place via standard input/output streams [docs/02-usage/020_running.md:34-45]().
2. **Streamable HTTP / SSE**: Serena runs independently as a standalone server, allowing network-attached or proxy clients (e.g., OpenWebUI, `mcpo`) to connect over HTTP endpoints [docs/02-usage/020_running.md:56-77]().

```shell
serena start-mcp-server --transport streamable-http --port 9121
```

Sources: [docs/02-usage/020_running.md:34-77]()

---

## Automatic Client Setup & ClientSetupHandler

To simplify configuration across tools, Serena provides the `serena setup` command backed by subclasses of `ClientSetupHandler` defined in `src/serena/config/client_setup.py` [src/serena/config/client_setup.py:8-10]().

### Supported Handlers

| Handler Class | Target Client | Detection Logic (`is_applicable()`) | Apply Method (`apply()`) |
| :--- | :--- | :--- | :--- |
| `ClientSetupHandlerClaudeCode` | Claude Code | Checks `claude --version` [src/serena/config/client_setup.py:57-59]() | Registers via `claude mcp add` [src/serena/config/client_setup.py:65]() |
| `ClientSetupHandlerCodex` | Codex CLI / App | Checks `codex --version` [src/serena/config/client_setup.py:82-84]() | Registers via `codex mcp add` [src/serena/config/client_setup.py:90]() |
| `ClientSetupHandlerCodeBuddy` | CodeBuddy | Checks `codebuddy --version` [src/serena/config/client_setup.py:98-99]() | Registers via `codebuddy mcp add` [src/serena/config/client_setup.py:105]() |
| `ClientSetupHandlerGrok` | xAI Grok Build | Checks `grok --version` and `grok mcp add --help` [src/serena/config/client_setup.py:122-128]() | Registers via `grok mcp add` [src/serena/config/client_setup.py:134]() |

### Architecture of Client Setup Handler

Title: "ClientSetupHandler Registration Flow"
```mermaid
sequenceDiagram
    participant CLI as "serena setup <client>"
    participant Handlers as "client_setup_handlers"
    participant Handler as "ClientSetupHandler subclass"
    participant Shell as "execute_shell_command()"
    
    CLI->>Handlers: Iterate handlers for name match
    Handlers->>Handler: is_applicable()
    Handler->>Shell: Check client binary version
    Shell-->>Handler: Return exit code & stdout
    Handler-->>CLI: Applicability boolean
    CLI->>Handler: apply()
    Handler->>Handler: get_mcp_server_command()
    Handler->>Shell: Execute client mcp add command
    Shell-->>Handler: Success / Failure exit status
    Handler-->>CLI: Return success status
```

Sources: [src/serena/config/client_setup.py:10-148]()

---

## Serena Hooks (`serena-hooks`)

The `serena-hooks` utility intercepts tool calls and agent events, preventing agent drift and steering LLMs toward Serena's token-efficient symbolic tools [src/serena/hooks.py:1-20]().

### Hook Types and Behaviors

1. **`PreToolUseRemindAboutSymbolicToolsHook`**: Tracks consecutive uses of non-symbolic tools like `grep` or `read_file` via persistent session storage [src/serena/hooks.py:115-144](). If usage exceeds defined thresholds, it denies the tool request and injects a reminder instructing the agent to use symbolic navigation tools [src/serena/hooks.py:149-152]().
2. **`PreToolUseAutoApproveSerenaHook`**: Automatically approves tool requests containing `serena` in their name, eliminating redundant manual confirmations during agent sessions [src/serena/hooks.py:284-285]().
3. **Session Lifecycle Hooks (`SessionEndCleanupHook`)**: Cleans up persistent hook state and temporary files when an agent session terminates [test/serena/test_hooks.py:17]().

### Hook Execution Flow

Title: "serena-hooks Interception Sequence"
```mermaid
sequenceDiagram
    participant Client as "AI Client (Claude Code / Grok / Codex)"
    participant HookCLI as "serena-hooks command"
    participant HookClass as "PreToolUseRemindAboutSymbolicToolsHook"
    participant Storage as "Persistent Session Store"

    Client->>HookCLI: JSON Payload via stdin (PreToolUse event)
    HookCLI->>HookClass: __init__(client) parses input data & session_id
    HookClass->>Storage: Load/Update ToolUseCounter state
    Storage-->>HookClass: Consecutive call counts
    alt Exceeds Symbolic Tool Threshold
        HookClass-->>HookCLI: Output decision: deny + additionalContext reminder
        HookCLI-->>Client: Block tool call, force symbolic alternative
    else Within Limits
        HookClass-->>HookCLI: Output decision: allow
        HookCLI-->>Client: Proceed with tool execution
    end
```

Sources: [src/serena/hooks.py:38-166](), [test/serena/test_hooks.py:1-22]()

---

## Client-Specific Integration Summaries

### Claude Code
* **Setup**: Run `serena setup claude-code` or `claude mcp add serena -- serena start-mcp-server --context claude-code --project-from-cwd` [docs/02-usage/030_clients.md:105-122]().
* **Context**: `claude-code.yml` disables redundant built-in file tools (`read_file`, `search_for_pattern`) to avoid execution duplication [src/serena/resources/config/contexts/claude-code.yml:36-43]().

### JetBrains (Copilot & AI Assistant)
* **Setup**: Configure via IDE settings under `Tools / GitHub Copilot / Model Context Protocol (MCP)` using the `jb-copilot-plugin` context [docs/02-usage/030_clients.md:69-85]().
* **Backend**: Utilizes `JetBrainsPluginClient` to delegate symbol resolution directly to the running IDE workspace [docs/02-usage/025_jetbrains_plugin.md:3-8]().

### Codex & Grok
* **Setup**: Automated via `serena setup codex` or `serena setup grok` [src/serena/config/client_setup.py:89-91](), [src/serena/config/client_setup.py:133-135]().
* **Context**: Applies `codex` or `grok` contexts to constrain tool definitions and schema serialization to OpenAI-compatible type constraints [docs/02-usage/050_configuration.md:73-79]().

Sources: [docs/02-usage/030_clients.md:69-122](), [src/serena/config/client_setup.py:89-135](), [src/serena/resources/config/contexts/claude-code.yml:36-43]()

---

# Page: Project Workflow

# Project Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/.gitignore](.serena/.gitignore)
- [docs/01-about/050_acknowledgements.md](docs/01-about/050_acknowledgements.md)
- [docs/02-usage/020_running.md](docs/02-usage/020_running.md)
- [docs/02-usage/025_jetbrains_plugin.md](docs/02-usage/025_jetbrains_plugin.md)
- [docs/02-usage/040_workflow.md](docs/02-usage/040_workflow.md)
- [docs/02-usage/045_memories.md](docs/02-usage/045_memories.md)
- [docs/02-usage/060_dashboard.md](docs/02-usage/060_dashboard.md)
- [docs/02-usage/999_additional-usage.md](docs/02-usage/999_additional-usage.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [src/serena/memories/memory_manager.py](src/serena/memories/memory_manager.py)
- [src/serena/memories/memory_reference_analysis.py](src/serena/memories/memory_reference_analysis.py)
- [src/serena/tools/config_tools.py](src/serena/tools/config_tools.py)
- [src/serena/tools/workflow_tools.py](src/serena/tools/workflow_tools.py)
- [src/serena/util/dataclass.py](src/serena/util/dataclass.py)
- [src/serena/util/yaml.py](src/serena/util/yaml.py)
- [test/serena/test_cli_project_commands.py](test/serena/test_cli_project_commands.py)
- [test/serena/test_memories_manager.py](test/serena/test_memories_manager.py)
- [test/serena/util/test_yaml.py](test/serena/util/test_yaml.py)

</details>



This page details the end-to-end technical workflow for using Serena on a software project. It covers project creation, configuration management, project activation, the onboarding process, the persistent memory system, and the execution modes and contexts that shape agent behavior.

---

## 1. Overview and Project Lifecycle

Serena operates via a project-based workflow where a project is defined as a directory containing source code and a configuration structure rooted at `.serena/project.yml` [docs/02-usage/040_workflow.md:1-6](). The lifecycle flows through four core stages: creation, activation, onboarding, and task execution across specific operational modes.

**Diagram: Natural Language Space to Code Entity Space: Project Lifecycle**

```mermaid
flowchart LR
  subgraph "Natural Language Space"
    NL_CREATE[""Create Project CLI / Command""]
    NL_ACT[""Activate Project Tool""]
    NL_ONBOARD[""Perform Onboarding""]
    NL_TASK[""Execute Coding Task""]
  end

  subgraph "Code Entity Space"
    CE_CREATE[""serena.cli:ProjectCommands.create""] --> CE_LOAD[""serena.project:ProjectConfig.load""]
    CE_ACT[""serena.tools.config_tools:ActivateProjectTool.apply""] --> CE_AGENT[""serena.agent:SerenaAgent.activate_project_from_path_or_name""]
    CE_ONBOARD[""serena.tools.workflow_tools:OnboardingTool.apply""] --> CE_MEM[""serena.memories.memory_manager:MemoryManager""]
    CE_TASK[""serena.executor:TaskExecutor.execute_task""]
  end

  NL_CREATE --> CE_CREATE
  NL_ACT --> CE_ACT
  NL_ONBOARD --> CE_ONBOARD
  NL_TASK --> CE_TASK
```

Sources: [docs/02-usage/040_workflow.md:1-20](), [src/serena/cli.py](), [src/serena/tools/config_tools.py:39-56](), [src/serena/tools/workflow_tools.py:10-27]()

---

## 2. Project Creation and Configuration

### Project Creation Implementation
Projects can be created explicitly using the CLI command `serena project create` [docs/02-usage/040_workflow.md:24-28]() or implicitly by activating an unconfigured directory during a live session. The CLI command is bound to `ProjectCommands.create` in `src/serena/cli.py` and handled by `ProjectConfig` loading logic [test/serena/test_cli_project_commands.py:13-15]().

During creation, source files are scanned to auto-detect programming languages, or languages can be explicitly supplied via `--language` (aliased as `--ls`) [docs/02-usage/040_workflow.md:31-36](), [test/serena/test_cli_project_commands.py:55-61](). If `--index` is specified, `ProjectCommands.index` invokes the `LanguageServerManager` to pre-cache symbol information into `.serena/cache/` [docs/02-usage/040_workflow.md:38](), [test/serena/test_cli_project_commands.py:135-152]().

### Configuration Structure (`project.yml` and `project.local.yml`)
The `.serena/project.yml` file dictates project-specific parameters [docs/02-usage/040_workflow.md:40-44]():
- Project name and identifier strings.
- Active language servers and external adapters [docs/02-usage/040_workflow.md:47-52]().
- Language backend selection (`lsp` or `JetBrains`) [docs/02-usage/040_workflow.md:53]().
- File encoding (`SERENA_FILE_ENCODING`) and ignore patterns [docs/02-usage/040_workflow.md:54-55]().
- Initial startup prompt and activation shell commands [docs/02-usage/040_workflow.md:58-59]().

Local overrides can be stored in `.serena/project.local.yml`, which is ignored by git and overrides matching keys in `project.yml` [docs/02-usage/040_workflow.md:71-75](). YAML parsing is managed via `load_yaml` in `src/serena/util/yaml.py`, which handles comment preservation and safe token quoting [src/serena/util/yaml.py:67-90]().

Sources: [docs/02-usage/040_workflow.md:16-75](), [src/serena/util/yaml.py:65-90](), [test/serena/test_cli_project_commands.py:63-154]()

---

## 3. Project Activation

Project activation loads the configuration and spawns the appropriate language intelligence subsystem. Activation can be triggered via the startup command-line argument `--project <path|name>` or dynamically in-conversation via `ActivateProjectTool` [docs/02-usage/020_running.md:92-96](), [src/serena/tools/config_tools.py:39-56]().

When `ActivateProjectTool.apply()` is invoked, it delegates to `SerenaAgent.activate_project_from_path_or_name()` [src/serena/tools/config_tools.py:52](). This loads the `Project` model and initializes either the `LanguageServerManager` (for LSP backends) or `JetBrainsPluginClient` (for IDE-backed setups) [docs/02-usage/025_jetbrains_plugin.md:21-25]().

Sources: [src/serena/tools/config_tools.py:39-56](), [docs/02-usage/040_workflow.md:93-113](), [docs/02-usage/025_jetbrains_plugin.md:21-33]()

---

## 4. Onboarding and Memories System

### Onboarding
When Serena starts on a project for the first time, it performs an automated onboarding procedure driven by `OnboardingTool` [docs/02-usage/040_workflow.md:114-122](), [src/serena/tools/workflow_tools.py:10-27](). This tool calls `OnboardingApi.onboarding()`, directing the agent to explore project structure and seed essential documentation. It ensures that the `memory_maintenance` memory is present to outline style and reference conventions [src/serena/memories/memory_manager.py:89-125]().

### Memories Architecture
Managed by `MemoryManager` [src/serena/memories/memory_manager.py:28](), memories are human-readable Markdown files stored in `.serena/memories/` (project-level) or `~/.serena/memories/global/` (global scope) [docs/02-usage/045_memories.md:10-16](). 

**Diagram: Natural Language Space to Code Entity Space: Memory Management & Referencing**

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    NL_RENAME[""Rename Memory Tool / Request""]
    NL_WRITE[""Write / Edit Memory""]
  end

  subgraph "Code Entity Space"
    CE_RENAME[""serena.tools.memory_tools:RenameMemoryTool.apply""] --> CE_MM[""serena.memories.memory_manager:MemoryManager.rename_references_to_memory""]
    CE_MM --> CE_ANA[""serena.memories.memory_reference_analysis:MemoryReferenceAnalyzer""]
    CE_WRITE[""serena.tools.memory_tools:WriteMemoryTool.apply""] --> CE_FS[""serena.util.file_system:write_file_atomic""]
  end

  NL_RENAME --> CE_RENAME
  NL_WRITE --> CE_WRITE
```

Sources: [src/serena/tools/workflow_tools.py:10-27](), [src/serena/memories/memory_manager.py:28-150](), [docs/02-usage/045_memories.md:1-25]()

### Referential Integrity (`mem:` References)
Memories reference one another using the `` `mem:NAME` `` syntax [docs/02-usage/045_memories.md:74-78](). The `MemoryManager` provides `rename_references_to_memory()` to automatically update all matching backtick-enclosed references across project memories when a memory is renamed, preventing dangling links [src/serena/memories/memory_manager.py:126-150](), [test/serena/test_memories_manager.py:82-143]().

Sources: [src/serena/memories/memory_manager.py:89-150](), [test/serena/test_memories_manager.py:82-160]()

---

## 5. Execution Modes and Contexts

Serena utilizes layered configuration contexts and execution modes to shape agent capabilities:
- **Contexts**: Define broad operational boundaries (e.g., `ide`, `claude-code`, `desktop-app`). Single-project contexts automatically disable project-switching tools like `ActivateProjectTool` [docs/02-usage/040_workflow.md:103-107]().
- **Modes**: Refine agent behavior for specific workflows (e.g., `editing`, `planning`, `interactive`, `no-memories`) [docs/02-usage/020_running.md:101-102](). For instance, `no-memories` strips all memory tools to enforce strict privacy constraints.

Sources: [docs/02-usage/020_running.md:100-104](), [docs/02-usage/040_workflow.md:100-110]()

---

## 6. Workflow Tools Reference

The following tools govern project lifecycle, configuration access, and agent guidance:

| Tool Name | Class | Purpose |
|---|---|---|
| `onboarding` | `OnboardingTool` | Triggers project structure identification and memory seeding [src/serena/tools/workflow_tools.py:10-27]() |
| `initial_instructions` | `InitialInstructionsTool` | Provides the Serena Instructions Manual and session ID [src/serena/tools/workflow_tools.py:28-40]() |
| `activate_project` | `ActivateProjectTool` | Switches or initializes the active project context [src/serena/tools/config_tools.py:39-56]() |
| `open_dashboard` | `OpenDashboardTool` | Opens the web monitoring dashboard [src/serena/tools/config_tools.py:26-37]() |
| `get_current_config` | `GetCurrentConfigTool` | Prints active configurations, tools, modes, and contexts [src/serena/tools/config_tools.py:73-82]() |

Sources: [src/serena/tools/workflow_tools.py:10-56](), [src/serena/tools/config_tools.py:26-82]()

---

## 7. Best Practices & Troubleshooting

1. **YAML Quoting**: When manually adjusting `.serena/project.yml` ignore patterns (e.g., `**/bin/**`), ensure glob expressions starting with `*` are quoted to prevent `ruamel.yaml` parser errors [src/serena/util/yaml.py:78-84]().
2. **Dashboard Integration**: Keep the web dashboard active on `localhost:24282` to monitor live tool executions, token statistics, and diagnostics [docs/02-usage/060_dashboard.md:20-45]().
3. **Clean Git State**: Always initialize Serena projects from a clean git working tree so agent modifications and refactorings can be audited and reverted cleanly.

Sources: [src/serena/util/yaml.py:77-85](), [docs/02-usage/060_dashboard.md:20-45]()

---

# Page: Custom Agents and Framework Integration

# Custom Agents and Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/agno_agent.py](scripts/agno_agent.py)
- [scripts/mcp_server.py](scripts/mcp_server.py)
- [src/serena/agno.py](src/serena/agno.py)
- [src/serena/gui_log_viewer.py](src/serena/gui_log_viewer.py)
- [src/serena/mcp.py](src/serena/mcp.py)
- [src/serena/util/logging.py](src/serena/util/logging.py)
- [test/serena/test_mcp.py](test/serena/test_mcp.py)
- [test/serena/util/test_logging.py](test/serena/util/test_logging.py)

</details>



## Purpose and Scope
While Serena is primarily used via its Model Context Protocol (MCP) server (`scripts/mcp_server.py`) [scripts/mcp_server.py:1-6](), it is engineered as a modular Python toolkit. This page details how to deploy Serena outside of MCP by integrating its semantic code tools into custom agent frameworks like Agno (`SerenaAgnoToolkit`, `SerenaAgnoAgentProvider`) [src/serena/agno.py:27-145](), running reference startup scripts (`scripts/agno_agent.py`) [scripts/agno_agent.py:1-35](), embedding Serena tools in alternative agent runtimes, and monitoring execution using the standalone Tkinter-based graphical log viewer (`GuiLogViewer`) [src/serena/gui_log_viewer.py:28-188]().

Sources: [scripts/mcp_server.py:1-6](), [src/serena/agno.py:27-145](), [scripts/agno_agent.py:1-35](), [src/serena/gui_log_viewer.py:28-188]()

---

## Agno Integration

Serena provides native support for the Agno agent framework through specialized toolkit and provider classes defined in `src/serena/agno.py` [src/serena/agno.py:27-145](). This allows Agno agents to execute Serena's code discovery, navigation, and editing capabilities directly within Agno's execution loops.

### SerenaAgnoToolkit

The `SerenaAgnoToolkit` class inherits from Agno's `Toolkit` and bridges Serena `Tool` instances into Agno `Function` objects [src/serena/agno.py:27-32]().

- **Tool Discovery**: Iterates over `serena_agent.get_exposed_tool_instances()` and extracts tool metadata using `tool.get_name_from_cls()` [src/serena/agno.py:30-31]().
- **Entrypoint Wrapping**: Each tool's execution is wrapped in a custom `entrypoint` function that normalizes Agno keyword arguments (handling nested `kwargs` dictionaries if passed explicitly) and delegates to `tool.apply_ex(log_call=True, catch_exceptions=True, **kwargs)` [src/serena/agno.py:35-43]().
- **Function Generation**: Uses `Function.from_callable(tool.get_apply_fn())` with `skip_entrypoint_processing = True` to bypass Agno's internal parameter parsing wrappers [src/serena/agno.py:44-48]().

### SerenaAgnoAgentProvider

The `SerenaAgnoAgentProvider` class manages a singleton Agno `Agent` instance integrated with Serena [src/serena/agno.py:51-145]().

- **Initialization & CLI Arguments**: Changes working directory to `REPO_ROOT` and parses project arguments (`--project` or `--project-file`) via `argparse` to initialize a `SerenaAgent` with a default `agent` context [src/serena/agno.py:70-113]().
- **Persistent Storage**: Configures an Agno `SqliteDb` backend at `temp/agno_agent_storage.db`, clearing any pre-existing database file on startup to guarantee a clean conversation history state per run [src/serena/agno.py:115-125]().
- **Agent Assembly**: Instantiates an Agno `Agent` using the provided `Model`, SQLite database, `SerenaAgnoToolkit`, system prompt generated via `serena_agent.create_system_prompt()`, and memory managers [src/serena/agno.py:126-143]().

Sources: [src/serena/agno.py:27-145]()

---

## Reference Entrypoint Scripts

Serena includes reference scripts in the `scripts/` directory to launch alternative servers and agent runners.

### MCP Server Script: `scripts/mcp_server.py`
The standard MCP server entrypoint is a lightweight wrapper that invokes `top_level.start_mcp_server()` [scripts/mcp_server.py:1-6](). It exposes Serena's complete tool registry over standard input/output or HTTP transport via the MCP protocol.

### Agno Agent Script: `scripts/agno_agent.py`
The script `scripts/agno_agent.py` serves as a reference application for running Serena inside Agno's `AgentOS` framework [scripts/agno_agent.py:1-35]().

- **Model Binding**: Configures large language models such as Google Gemini (`Gemini(id="gemini-2.5-pro")`) or Anthropic Claude [scripts/agno_agent.py:3-19]().
- **AgentOS Integration**: Retrieves the Serena Agno agent via `SerenaAgnoAgentProvider.get_agent(model)` and wraps it in an `AgentOS` instance (`serena-agentos`), exposing it as a servable HTTP application (`app`) [scripts/agno_agent.py:21-32]().
- **Execution**: Starts the AgentOS server via `agent_os.serve(app="agno_agent:app", reload=False)` [scripts/agno_agent.py:33-35]().

Sources: [scripts/mcp_server.py:1-6](), [scripts/agno_agent.py:1-35]()

---

## Embedding Serena Tools in Other Frameworks

Developers can embed Serena tools into other agent frameworks (such as PydanticAI, LangGraph, or custom loops) by extracting tool instances directly from a `SerenaAgent`.

### Tool Extraction and Bridging Pattern
1. **Initialize Core Agent**: Instantiate `SerenaAgent(project_file, context=...)` [src/serena/agno.py:110]().
2. **Fetch Exposed Tools**: Call `agent.get_exposed_tool_instances()` to retrieve active `Tool` objects [src/serena/agno.py:30]().
3. **Wrap Execution**: Bind `tool.apply_ex(log_call=True, catch_exceptions=True, **kwargs)` into the target framework's native tool definition schema.

### Natural Language Space to Code Entity Space: Agent Bridging
This diagram links conceptual framework tool execution to concrete code entities in Serena and Agno.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Agent["Agent Framework Tool Execution"]
        NL_Toolkit["Toolkit Integration Layer"]
        NL_Core["Semantic Code Operations"]
    end

    subgraph "CodeEntitySpace"
        CE_Provider["SerenaAgnoAgentProvider.get_agent()"]
        CE_Toolkit["SerenaAgnoToolkit._create_agno_function()"]
        CE_Tool["Tool.apply_ex()"]
        CE_Registry["ToolRegistry"]
    end

    NL_Agent --> CE_Provider
    CE_Provider --> NL_Toolkit
    NL_Toolkit --> CE_Toolkit
    CE_Toolkit --> CE_Tool
    CE_Tool --> CE_Registry
```
Sources: [src/serena/agno.py:27-145](), [scripts/agno_agent.py:1-35]()

---

## Standalone Monitoring: GUI Log Viewer

When running custom agent integrations outside of standard MCP environments, logs can be monitored in real time using `GuiLogViewer` (`src/serena/gui_log_viewer.py`) [src/serena/gui_log_viewer.py:28-188]().

### Key Implementation Components
- **Threaded GUI Execution**: `GuiLogViewer.start()` spawns a daemon thread running `run_gui` to prevent blocking the main agent execution loop [src/serena/gui_log_viewer.py:78-85]().
- **Log Buffer Integration**: Consumes log records from a `MemoryLogHandler`, populating a thread-safe `queue.Queue` (`message_queue`) and registering emit callbacks to stream live updates [src/serena/gui_log_viewer.py:35-77](), [src/serena/util/logging.py:28-48]().
- **Highlighting and Formatting**: Dynamically categorizes log levels using `_determine_log_level()` and highlights tool names via `set_tool_names()` [src/serena/gui_log_viewer.py:95-148]().

### Natural Language Space to Code Entity Space: Log Monitoring
This diagram maps monitoring concepts to underlying logging classes and GUI methods.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        M_Buffer["Live Log Stream"]
        M_Levels["Severity Level Colors"]
        M_Highlight["Tool Name Bolding"]
        M_Queue["Thread-Safe Queue"]
    end

    subgraph "CodeEntitySpace"
        CE_MemoryHandler["MemoryLogHandler"]
        CE_Buffer["LogBuffer"]
        CE_Level["GuiLogViewer._determine_log_level()"]
        CE_Highlight["GuiLogViewer.set_tool_names()"]
        CE_Queue["GuiLogViewer.message_queue"]
    end

    M_Buffer --> CE_MemoryHandler
    CE_MemoryHandler --> CE_Buffer
    M_Levels --> CE_Level
    M_Highlight --> CE_Highlight
    M_Queue --> CE_Queue
```
Sources: [src/serena/gui_log_viewer.py:28-188](), [src/serena/util/logging.py:28-82]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/agno_agent.py](scripts/agno_agent.py)
- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/agno.py](src/serena/agno.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/mcp.py](src/serena/mcp.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/serena/test_mcp.py](test/serena/test_mcp.py)

</details>



## Purpose and Scope
This page describes Serena's overall system architecture, mapping its major runtime components—such as `SerenaAgent`, the Model Context Protocol (MCP) server, the tool and REPL interfaces, the project system, language backends, and the dashboard—and detailing how they interact. 

As a parent page, this document provides a high-level overview. For deep technical dives into specific subsystems, refer to the child pages:
- [SerenaAgent Core](#3.1) — Construction, lifecycle, project management, and agent interfaces.
- [MCP Server Integration](#3.2) — `SerenaMCPFactory` and `SerenaFastMCPTool` exposure, schema sanitization, and transports.
- [Task Execution System](#3.3) — Linear task execution via `TaskExecutor`.
- [Dashboard and Monitoring](#3.4) — `SerenaDashboardAPI` Flask app, logs, and frontend.
- [Prompt Factory and System Prompt](#3.5) — `SerenaPromptFactory` and prompt assembly.

Sources: [src/serena/agent.py:227-383](), [src/serena/mcp.py:144-173]()

---

## Major Component Overview

Serena is organized into distinct modular layers that separate protocol handling, agent orchestration, code analysis, and monitoring:

| Component | Primary Class | Source File | Role |
|---|---|---|---|
| Agent Orchestrator | `SerenaAgent` | [src/serena/agent.py:227-383]() | Central runtime maintaining session state, configuration, and tools. |
| MCP Server | `SerenaMCPFactory` | [src/serena/mcp.py:144-173]() | Exposes agent capabilities as MCP-compatible tools over stdio or HTTP. |
| Tool Registry | `ToolRegistry` | [src/serena/agent.py:59-60]() | Discovers and instantiates all available `Tool` subclasses. |
| REPL Interface | `SerenaRepl` | [src/serena/agent.py:60-60]() | Alternative execution interface running Python code via `serena_repl`. |
| Project System | `Project` | [src/serena/project.py:32-150]() | Manages codebase roots, ignore specs, and persistent memories. |
| Language Backends | `LanguageServerManager` | [src/serena/ls_manager.py:76-158]() | Coordinates LSP servers via `SolidLanguageServer` or JetBrains plugins. |
| Dashboard API | `SerenaDashboardAPI` | [src/serena/agent.py:45-45]() | Flask web application monitoring execution, logs, and analytics. |

Sources: [src/serena/agent.py:45-80](), [src/serena/mcp.py:144-173](), [src/serena/project.py:32-150]()

---

## High-Level Architecture

The following diagram illustrates the structural relationships between Serena's major components, mapping natural language concepts to their underlying Python code entities.

**Diagram: Top-Level System Architecture and Component Mapping**

```mermaid
graph TB
    Client["MCP Client / LLM"] -->|JSON-RPC Requests| MCPFactory["SerenaMCPFactory\n[src/serena/mcp.py:144-173]"]
    
    subgraph "Agent Orchestration Layer"
        MCPFactory -->|Spawns / Interacts| Agent["SerenaAgent\n[src/serena/agent.py:227-383]"]
        Agent -->|Discovers| Registry["ToolRegistry\n[src/serena/agent.py:59-60]"]
        Agent -->|Serializes Tasks| TaskExec["TaskExecutor\n[src/serena/agent.py:62-62]"]
        Agent -->|Assembles Prompts| PromptFact["SerenaPromptFactory\n[src/serena/prompt_factory.py:39-39]"]
        Agent -->|Executes Code| Repl["SerenaRepl\n[src/serena/agent.py:60-60]"]
    end

    subgraph "Project & Language Layer"
        Agent -->|Activates| Proj["Project\n[src/serena/project.py:32-150]"]
        Proj -->|Maintains| MemMgr["MemoryManager\n[src/serena/project.py:86-90]"]
        Proj -->|Controls| LSMgr["LanguageServerManager\n[src/serena/ls_manager.py:76-158]"]
        LSMgr -->|Spawns| SolidLS["SolidLanguageServer\n[src/solidlsp/solid_language_server.py]"]
    end

    subgraph "Monitoring Layer"
        Agent -->|Launches| Dashboard["SerenaDashboardAPI\n[src/serena/dashboard/dashboard_api.py]"]
        Dashboard -->|Streams Logs| LogHandler["MemoryLogHandler\n[src/serena/util/logging.py:63-63]"]
    end
```

Sources: [src/serena/agent.py:45-80](), [src/serena/mcp.py:144-173](), [src/serena/project.py:32-150](), [src/serena/ls_manager.py:76-158]()

---

## Runtime Execution Flow

When an LLM client invokes a tool or submits code through the MCP protocol, requests flow through the transport layer down into the agent task queue and execution backends.

**Diagram: Request Execution Sequence from Client to Tool and Language Backend**

```mermaid
sequenceDiagram
    participant Client as "MCPClient"
    participant FastMCP as "SerenaFastMCPTool\n[src/serena/mcp.py:85-160]"
    participant Agent as "SerenaAgent\n[src/serena/agent.py:227-383]"
    participant TaskExec as "TaskExecutor\n[src/serena/agent.py:62-62]"
    participant Tool as "Tool.apply_ex()\n[src/serena/tools/tools_base.py]"
    participant LSManager as "LanguageServerManager\n[src/serena/ls_manager.py:76-158]"

    Client->>FastMCP: "JSON-RPC tool call"
    FastMCP->>Agent: "execute_task()"
    Agent->>TaskExec: "issue_task() / execute_task()"
    TaskExec->>Tool: "apply_ex(log_call=True, **kwargs)"
    Tool->>LSManager: "LSP request (find_symbol, etc.)"
    LSManager-->>Tool: "LSP response"
    Tool-->>TaskExec: "Result string"
    TaskExec-->>Agent: "Result string"
    Agent-->>FastMCP: "Result string"
    FastMCP-->>Client: "JSON-RPC response"
```

Sources: [src/serena/mcp.py:85-160](), [src/serena/agent.py:227-383](), [src/serena/ls_manager.py:76-158]()

---

## Subsystem Details and Child Pages

For a comprehensive breakdown of each architectural pillar, explore the respective child pages:

1. **[SerenaAgent Core](#3.1)**: Details on agent construction, lifecycle management, tool filtering (`AvailableTools` and `ToolSet`), and session modes.
2. **[MCP Server Integration](#3.2)**: Details on `SerenaMCPFactory`, docstring parsing, OpenAI schema compatibility sanitization, and HTTP/stdio transports.
3. **[Task Execution System](#3.3)**: Details on `TaskExecutor` thread safety, queuing, timeouts, cancellation, and metrics.
4. **[Dashboard and Monitoring](#3.4)**: Details on `SerenaDashboardAPI`, frontend analytics, `MemoryLogHandler`, and tray integration.
5. **[Prompt Factory and System Prompt](#3.5)**: Details on Jinja2-based prompt templating via `interprompt`, `SerenaPromptFactory`, and context fragments.

Sources: [src/serena/agent.py:1-100](), [src/serena/mcp.py:1-100]()

---

# Page: SerenaAgent Core

# SerenaAgent Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/code_editor.py](src/serena/code_editor.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [src/serena/symbol.py](src/serena/symbol.py)
- [src/serena/tools/__init__.py](src/serena/tools/__init__.py)
- [src/serena/tools/cmd_tools.py](src/serena/tools/cmd_tools.py)
- [src/serena/tools/file_tools.py](src/serena/tools/file_tools.py)
- [src/serena/tools/jetbrains_tools.py](src/serena/tools/jetbrains_tools.py)
- [src/serena/tools/memory_tools.py](src/serena/tools/memory_tools.py)
- [src/serena/tools/symbol_tools.py](src/serena/tools/symbol_tools.py)
- [src/serena/tools/tools_base.py](src/serena/tools/tools_base.py)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/serena/test_serena_agent.py](test/serena/test_serena_agent.py)
- [test/serena/test_symbol.py](test/serena/test_symbol.py)

</details>



The `SerenaAgent` class (`[src/serena/agent.py]()`) serves as the central orchestrator for all Serena operations, coordinating between configuration management, tool execution, language server integration, project lifecycle handling, and agent interfaces. This document covers the core architecture, lifecycle management, agent interface modes (`TOOLS` vs `REPL`), tool filtering, system prompt generation, and internal coordination mechanisms of the `SerenaAgent`.

Sources: [src/serena/agent.py:1-87]()

## Core Architecture Overview

The `SerenaAgent` acts as the central hub connecting natural language orchestration and LLM interactions directly to backend code entity subsystems.

Title: "SerenaAgent Component Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LLM["LLMClientRequest"] -->|Invocation| AgentInterface["AgentInterface_TOOLS_or_REPL"]
    end

    subgraph "CodeEntitySpace"
        AgentInterface --> SA["SerenaAgent"]
        
        subgraph "ConfigurationManagement"
            SC["SerenaConfig"]
            SAC["SerenaAgentContext"]
            SAM["SerenaAgentMode[]"]
            TS["ToolSet"]
        end
        
        subgraph "ProjectManagement"
            AP["Project"]
            SLS["LanguageServerManager"]
            MM["MemoryManager"]
            TE["TaskExecutor"]
        end
        
        subgraph "ToolSystem"
            TR["ToolRegistry"]
            AT["_all_tools"]
            ET["_exposed_tools: AvailableTools"]
            ACT["_active_tools"]
        end
    end
    
    SA --> SC
    SA --> SAC
    SA --> SAM
    SA --> AP
    SA --> AT
    SA --> ET
    SA --> ACT
    SA --> TE
    
    AP --> SLS
    AP --> MM
    
    SC --> TS
    SAC --> TS
    SAM --> TS
    TS --> ET
    ET --> ACT
```
Sources: [src/serena/agent.py:242-450](), [src/serena/config/serena_config.py:30-167]()

## Agent Lifecycle and Initialization

The initialization of `SerenaAgent` sets up registries, configuration layers, background task infrastructure, and project bindings.

Title: "SerenaAgent Initialization Sequence"
```mermaid
sequenceDiagram
    participant Client as "Client/MCP"
    participant SA as "SerenaAgent"
    participant SC as "SerenaConfig"
    participant TR as "ToolRegistry"
    participant SDA as "SerenaDashboardAPI"
    participant Prj as "Project"
    
    Client->>SA: "__init__(project, context, modes)"
    SA->>SC: "SerenaConfig.from_config_file()"
    SA->>TR: "ToolRegistry().get_all_tool_classes()"
    SA->>SA: "_instantiate_all_tools()"
    
    alt web_dashboard enabled
        SA->>SDA: "run_in_thread()"
        SDA-->>SA: "dashboard_thread, port"
    end
    
    SA->>SA: "_determine_base_tool_set()"
    SA->>SA: "_create_exposed_tools()"
    
    alt project specified
        SA->>SA: "activate_project_from_path_or_name(project)"
        SA->>Prj: "load()"
    end
```

The constructor parameters control agent initialization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `project` | `str \| None` | Project path or registered name to activate immediately [src/serena/agent.py:254]() |
| `context` | `SerenaAgentContext \| None` | Operating context defining environment-specific tool availability and prompt overrides [src/serena/agent.py:258]() |
| `modes` | `list[SerenaAgentMode] \| None` | Active modes for additional tool filtering and prompt assembly [src/serena/agent.py:259]() |
| `serena_config` | `SerenaConfig \| None` | Configuration override object (defaults to file-based config) [src/serena/agent.py:257]() |

Sources: [src/serena/agent.py:242-368](), [src/serena/agent.py:643-664]()

## Project Management and Activation

Project activation binds the `SerenaAgent` instance to a target repository, managing configuration overlays, language backends, and ignore patterns.

1.  **Loading**: `Project.load()` reads `project.yml` and initializes the `MemoryManager` (`[src/serena/project.py:137-149]()`).
2.  **Activation**: `_activate_project()` assigns `self._active_project` and refreshes tool availability (`[src/serena/agent.py:665-699]()`).
3.  **Language Backends**: If the `LanguageBackend` is `LSP`, the agent spawns language servers via `LanguageServerManager` (`[src/serena/agent.py:770-803]()`).
4.  **Ignore Specs**: The `Project` class asynchronously gathers ignore rules from `.gitignore`, project configs, and global exclusions (`[src/serena/project.py:79-111]()`).

Sources: [src/serena/agent.py:665-699](), [src/serena/agent.py:770-803](), [src/serena/project.py:33-111]()

## Tool Management and Agent Interfaces

Serena supports two distinct agent interfaces (`AgentInterface.TOOLS` vs `AgentInterface.REPL`), managed via `ToolRegistry` and `ToolSet`.

### Agent Interfaces: `TOOLS` vs `REPL`
*   **`AgentInterface.TOOLS` (Classic)**: Each operation is exposed as a separate individual MCP tool. The exposed tool set is dynamically filtered by tool inclusion/exclusion definitions in configuration, contexts, and modes (`[src/serena/config/serena_config.py:137-166]`).
*   **`AgentInterface.REPL` (Modern)**: Operations are accessed programmatically via the single `serena_repl` tool (`SerenaReplTool`), which executes Python code against a set of API facades (`lsp_api`, `fs_api`, `edit_api`, `jb_api`, `mem_api`, `shell_api`, `ext_api`). Tool inclusion/exclusion rules do not apply; instead, API accessibility is governed by API inclusion definitions (`[src/serena/config/serena_config.py:97-118]`).

### Exposed vs Active Tools
*   **All Tools (`_all_tools`)**: Instantiated from all subclasses discovered by `ToolRegistry` (`[src/serena/agent.py:311-312]`).
*   **Exposed Tools (`_exposed_tools`)**: The tools visible to the client via `AvailableTools` (`[src/serena/agent.py:81-110]()`), determined by `SerenaAgentContext` and base configuration (`[src/serena/agent.py:315-316]`).
*   **Active Tools (`_active_tools`)**: The executable subset, further filtered by active `SerenaAgentMode` and `Project` state (`[src/serena/agent.py:317]()`).

Title: "Tool Set Computation Logic"
```mermaid
graph LR
    subgraph "ConfigurationCascade"
        SC["SerenaConfig"]
        SAC["SerenaAgentContext"]
        SAM["SerenaAgentMode[]"]
        PC["ProjectConfig"]
    end
    
    SC -->|BaseSet| BTS["Base ToolSet"]
    SAC -->|Filters| BTS
    BTS -->|Exposes| ET["Exposed Tools: AvailableTools"]
    
    SAM -->|Overlays| ATS["Active ToolSet"]
    PC -->|FinalFilters| ATS
    ATS -->|Enables| AT["Active Tools: dict[type[Tool], Tool]"]
```
Sources: [src/serena/agent.py:81-218](), [src/serena/config/serena_config.py:137-167]()

## ActiveModes and System Prompt Generation

The `SerenaAgent` dynamically constructs its system prompt using `SerenaPromptFactory` by blending context fragments, mode instructions, and project prompts (`[src/serena/agent.py:336-368]()`).

1.  **Context Prompt**: Environment-specific guidelines (e.g., IDE integration or CLI environments) (`[src/serena/agent.py:339]()`).
2.  **Mode Prompts**: Instructions corresponding to active `SerenaAgentMode` instances (e.g., editing, planning, interactive) (`[src/serena/agent.py:340]()`).
3.  **Project Prompt**: Project-specific instructions retrieved from `project.yml` (`[src/serena/agent.py:342]()`).

Runtime mode transitions are handled via `set_modes`, which recalculates active tool bindings (`[src/serena/agent.py:586-604]()`).

Sources: [src/serena/agent.py:336-368](), [src/serena/agent.py:586-604](), [src/serena/config/context_mode.py:34-153]()

## Task Execution System and Session State

Long-running or asynchronous operations are dispatched through the `TaskExecutor` (`[src/serena/task_executor.py:1-157]()`):
*   **Queueing**: Operations are posted to a thread-safe execution queue (`[src/serena/task_executor.py:26]()`).
*   **Timeouts & Cancellation**: Tasks support execution timeouts and clean termination (`[src/serena/task_executor.py:143-146]()`).
*   **Session State**: Managed via `SerenaSession` and `SessionRegistry` (`[src/serena/session.py]()`), maintaining conversational state, execution histories, and token usage metrics (`RegisteredTokenCountEstimator`, `ToolUsageStats`).

Sources: [src/serena/agent.py:61-62](), [src/serena/task_executor.py:18-157](), [src/serena/session.py:1-50]()

## Shutdown Procedure

The `shutdown()` method ensures graceful resource deallocation (`[src/serena/agent.py:805-821]()`):
1.  Stops the background `TaskExecutor` queue (`[src/serena/agent.py:805-808]()`).
2.  Shuts down the `SerenaDashboardAPI` server thread if active (`[src/serena/agent.py:810-813]()`).
3.  Terminates the active `Project` instance, stopping all managed language server subprocesses (`[src/serena/agent.py:815-817]()`).

Sources: [src/serena/agent.py:805-821]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/agno_agent.py](scripts/agno_agent.py)
- [src/serena/agno.py](src/serena/agno.py)
- [src/serena/mcp.py](src/serena/mcp.py)
- [test/serena/test_mcp.py](test/serena/test_mcp.py)

</details>



This page covers how Serena exposes its tool capabilities as an MCP (Model Context Protocol) server. Specifically, it documents the `SerenaMCPFactory` class, how Serena `Tool` instances are converted into MCP tools via `SerenaFastMCPTool`, schema sanitization for OpenAI compatibility, parameter handling, transports, and server lifespan management.

For the `SerenaAgent` internals (tool registry, active tool computation, project management), see [SerenaAgent Core](#3.1). For transport options and client configuration (Claude Desktop, Codex, etc.), see [Client Integration](#2.2). For how individual tools are implemented and executed, see [Tool Architecture and Registry](#7.1) and [Tool Execution Pipeline](#7.2).

---

## Overview

The MCP layer is implemented entirely in `src/serena/mcp.py`. It acts as an adapter between the Model Context Protocol (via the `fastmcp` underlying server framework) and the Serena tool system [src/serena/mcp.py:1-38](). The central components are `SerenaMCPFactory` and `SerenaFastMCPTool`, which together handle tool schema translation, docstring parsing, request dispatching, and lifespan management [src/serena/mcp.py:85-160]().

The entry point for starting the MCP server in the CLI is `serena start-mcp-server`, defined in `src/serena/cli.py` [src/serena/cli.py:226-231]().

Sources: [src/serena/mcp.py:1-38](), [src/serena/mcp.py:85-160]()

---

## Key Classes and Symbols

| Class / Symbol | File | Role |
|---|---|---|
| `SerenaMCPFactory` | `src/serena/mcp.py` | Factory class responsible for building and configuring the MCP server and its backing `SerenaAgent`. |
| `SerenaMCPRequestContext` | `src/serena/mcp.py` | Dataclass holding the `SerenaAgent` reference per request `[src/serena/mcp.py:80-84]()`. |
| `SerenaFastMCPTool` | `src/serena/mcp.py` | Subclass of `FastMCPTool` that wraps Serena's `Tool` execution and translates docstrings and Pydantic schemas `[src/serena/mcp.py:85-160]`. |
| `FastMCP` (`MCPServer`) | `mcp.server.mcpserver.server` | The underlying MCP server implementation framework `[src/serena/mcp.py:21-22]()`. |
| `SerenaAgent` | `src/serena/agent.py` | Core agent providing exposed tool instances and system prompt generation `[src/serena/agent.py:22-35]()`. |

Sources: [src/serena/mcp.py:21-35](), [src/serena/mcp.py:80-84]()

---

## SerenaMCPFactory Lifecycle and Server Startup

Title: SerenaMCPFactory Server Creation and Startup Sequence

```mermaid
sequenceDiagram
    participant CLI as "serena.cli.start_mcp_server"
    participant Factory as "serena.mcp.SerenaMCPFactory"
    participant Config as "serena.config.serena_config.SerenaConfig"
    participant Agent as "serena.agent.SerenaAgent"
    participant MCP as "mcp.server.mcpserver.server.MCPServer"
    participant ToolMgr as "mcp.server.mcpserver.server.MCPServer._tool_manager"

    CLI->>Factory: "create_mcp_server()"
    Factory->>Config: "SerenaConfig.from_config_file()"
    Config-->>Factory: "config instance"
    Factory->>Agent: "SerenaAgent(config, context, project)"
    Agent-->>Factory: "serena_agent instance"
    Factory->>MCP: "MCPServer(lifespan=server_lifespan, instructions=system_prompt)"
    MCP-->>Factory: "mcp instance"
    Factory-->>CLI: "FastMCP server instance"
    CLI->>MCP: "mcp.run(transport)"
    MCP->>Factory: "server_lifespan(mcp_server)"
    Factory->>ToolMgr: "SerenaFastMCPTool registration for each exposed tool"
    MCP-->>CLI: "MCP server running and listening"
```

Sources: [src/serena/mcp.py:1-160]()

### Constructor and Agent Initialization

`SerenaMCPFactory` manages transport settings, context loading, and environment configuration. The backing `SerenaAgent` is instantiated lazily during server startup or server creation (`create_mcp_server()`) rather than immediately inside `__init__`, ensuring that configuration overrides (such as log level, tool timeouts, and language backends) are fully resolved [src/serena/mcp.py:1-160]().

Sources: [src/serena/mcp.py:1-160]()

---

## Tool Conversion: `SerenaFastMCPTool`

`SerenaFastMCPTool` inherits from `FastMCPTool` and bridges Serena's typed tool execution model with the MCP protocol requirements [src/serena/mcp.py:85-160]().

Title: Tool Conversion Data Flow in SerenaFastMCPTool

```mermaid
flowchart TD
    SerenaTool["serena.tools.tools_base.Tool"] -->|get_apply_fn_metadata| SchemaRaw["arg_model.model_json_schema()"]
    SchemaRaw -->|openai_tool_compatible check| SchemaSanitized["SerenaMCPFactory._sanitize_for_openai_tools()"]
    SerenaTool -->|get_apply_docstring| DocstringParse["docstring_parser.parse(func_doc)"]
    DocstringParse --> DescBuild["Build tool description & returns"]
    SchemaSanitized --> ParamDesc["Inject parameter descriptions into JSON schema properties"]
    DescBuild --> ParamDesc
    SerenaTool -->|apply_ex| ExecFn["execute_fn(**kwargs) -> ToolError / str"]
    ExecFn --> MCPToolOut["serena.mcp.SerenaFastMCPTool"]
    ParamDesc --> MCPToolOut
    SerenaTool -->|can_edit| Annotations["mcp.types.ToolAnnotations(readOnlyHint, destructiveHint)"]
    Annotations --> MCPToolOut
```

Sources: [src/serena/mcp.py:85-160](), [test/serena/test_mcp.py:65-94]()

### Docstring Parsing and Schema Sanitization

During initialization of `SerenaFastMCPTool`:
1. **Docstring Parsing**: `docstring_parser.parse()` extracts the main function description, parameter descriptions, and return value descriptions from `tool.get_apply_docstring()` [src/serena/mcp.py:94-120]().
2. **Schema Extraction**: Pydantic argument models are converted to JSON schemas via `model_json_schema()` [src/serena/mcp.py:97]().
3. **OpenAI Compatibility**: If `openai_tool_compatible` is enabled, `SerenaMCPFactory._sanitize_for_openai_tools()` transforms unsupported types (such as integers to numbers with `multipleOf: 1`) to ensure compatibility with stricter client parsers like Codex [src/serena/mcp.py:89-99]().
4. **Tool Annotations**: `ToolAnnotations` are configured with `readOnlyHint` and `destructiveHint` derived from `tool.can_edit()` [src/serena/mcp.py:140-145]().

Sources: [src/serena/mcp.py:85-160](), [test/serena/test_mcp.py:65-94]()

---

## Request Routing and Execution

Title: MCP Request Routing from Client to Tool.apply_ex

```mermaid
flowchart LR
    MCPClient["MCP Client Process\n(Claude Code / Codex / LLM)"] -->|JSON-RPC Request| FastMCPServer["mcp.server.mcpserver.server.MCPServer"]
    FastMCPServer -->|dispatch by tool name| ExecuteFn["serena.mcp.SerenaFastMCPTool.execute_fn(**kwargs)"]
    ExecuteFn -->|invoke with exception wrapping| ApplyEx["serena.tools.tools_base.Tool.apply_ex()"]
    ApplyEx -->|delegate task| AgentTaskExec["serena.agent.SerenaAgent.execute_task()"]
    AgentTaskExec -->|execute implementation| ToolApply["serena.tools.tools_base.Tool.apply()"]
    ToolApply -->|string result / ToolError| FastMCPServer
    FastMCPServer -->|JSON-RPC Response| MCPClient
```

When an MCP client invokes a tool, `FastMCP` routes execution to the closure `execute_fn` defined in `SerenaFastMCPTool` [src/serena/mcp.py:130-135](). Any `ToolCallError` raised by Serena tools is caught and translated into standard `ToolError` exceptions expected by the MCP SDK [src/serena/mcp.py:133-134]().

Sources: [src/serena/mcp.py:85-160](), [test/serena/test_mcp.py:85-95]()

---

## OpenAI Schema Sanitization Details

`SerenaMCPFactory._sanitize_for_openai_tools()` recursively inspects and rewrites JSON schema definitions. Key transformations include:
- Converting integer fields to numeric types where strict schema validators require it.
- Handling nullable union types (`['integer', 'null']` or `anyOf`) by flattening or adjusting type specifiers.
- Cleaning up enum arrays and duplicate schema definitions.

Sources: [src/serena/mcp.py:85-160]()

---

## Logging Patch and Lifespan Management

To prevent conflicts with Serena's logging configuration, `src/serena/mcp.py` patches `server.configure_logging` at import time [src/serena/mcp.py:41-49](). Additionally, `uvicorn_ignore_logging_config_context()` suppresses Uvicorn's default logging overrides when running HTTP/SSE transports [src/serena/mcp.py:52-78]().

Sources: [src/serena/mcp.py:41-78]()

---

# Page: Task Execution System

# Task Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [src/serena/task_executor.py](src/serena/task_executor.py)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)

</details>



This page describes `TaskExecutor` — the component that serializes and executes all background work inside a `SerenaAgent` instance — and how `SerenaAgent` exposes its functionality to callers. For details on how tool calls flow from MCP requests into this system, see [3.2 MCP Server Integration](). For the dashboard endpoints that read task state, see [3.4 Dashboard and Monitoring]().

---

## Purpose

`SerenaAgent` operates in an environment where multiple asynchronous calls (e.g., concurrent MCP requests, language server initialization) must not execute simultaneously. `TaskExecutor` enforces **linear, FIFO execution** by maintaining a single worker thread and an ordered queue of pending tasks. Every callable submitted to it is guaranteed to run one at a time, in submission order.

The agent creates exactly one `TaskExecutor` instance at construction time:
[src/serena/agent.py:336-336]()

```python
self._task_executor = TaskExecutor("SerenaAgentTaskExecutor")
```

Sources: [src/serena/agent.py:336-336](), [src/serena/task_executor.py:18-27]()

---

## TaskExecutor Internals

**File:** [src/serena/task_executor.py:18-219]()

### Core State

The `TaskExecutor` class holds internal state protected by a single `threading.Lock`:

| Field | Type | Purpose |
|---|---|---|
| `_task_executor_lock` | `threading.Lock` | Mutex for all shared state [src/serena/task_executor.py:25-25]() |
| `_task_executor_queue` | `list[Task]` | Ordered queue of pending tasks [src/serena/task_executor.py:26-26]() |
| `_task_executor_thread` | `Thread` | Daemon worker thread that drains the queue [src/serena/task_executor.py:27-28]() |
| `_task_executor_task_index` | `int` | Monotonically increasing counter for task IDs [src/serena/task_executor.py:29-29]() |
| `_task_executor_current_task` | `Task \| None` | The task currently being executed [src/serena/task_executor.py:30-30]() |
| `_task_executor_last_executed_task_info` | `TaskInfo \| None` | Snapshot of the last completed logged task [src/serena/task_executor.py:31-31]() |

Sources: [src/serena/task_executor.py:18-32]()

### Task Class

`TaskExecutor.Task` is a generic wrapper around a `Callable[[], T]`:
[src/serena/task_executor.py:34-113]()

| Attribute | Type | Purpose |
|---|---|---|
| `name` | `str` | Human-readable label for logging [src/serena/task_executor.py:42-42]() |
| `future` | `concurrent.futures.Future` | Holds the result or exception after execution [src/serena/task_executor.py:43-43]() |
| `logged` | `bool` | Whether to emit `INFO` log entries for scheduling/completion [src/serena/task_executor.py:44-44]() |
| `timeout` | `float \| None` | Maximum seconds to wait before the queue loop moves on [src/serena/task_executor.py:45-45]() |
| `_function` | `Callable[[], T]` | The actual work to perform [src/serena/task_executor.py:46-46]() |

`Task.start()` launches the callable in a **new thread** [src/serena/task_executor.py:51-71](). The worker thread in `_process_task_queue` calls `start()` and then waits on `task.wait_until_done()` before picking the next task [src/serena/task_executor.py:130-143]().

Sources: [src/serena/task_executor.py:34-113](), [src/serena/task_executor.py:124-157]()

### Worker Loop

**The queue processing loop** [src/serena/task_executor.py:124-157]() runs as a daemon thread for the lifetime of the agent:

```python
while True:
    with self._task_executor_lock:
        if len(self._task_executor_queue) > 0:
            task = self._task_executor_queue.pop(0)
    
    with self._task_executor_lock:
        self._task_executor_current_task = task
    task.start()

    is_done = task.wait_until_done()
    with self._task_executor_lock:
        self._task_executor_current_task = None
```

Sources: [src/serena/task_executor.py:124-157]()

### TaskInfo Dataclass

`TaskExecutor.TaskInfo` is a lightweight, thread-safe snapshot of a `Task` for external consumers (e.g., the dashboard):
[src/serena/task_executor.py:159-181]()

| Field | Type | Notes |
|---|---|---|
| `name` | `str` | Task name [src/serena/task_executor.py:160-160]() |
| `is_running` | `bool` | `True` if currently executing, `False` if queued [src/serena/task_executor.py:161-161]() |
| `future` | `Future` | Live reference; callers can check state or call `cancel()` [src/serena/task_executor.py:162-162]() |
| `task_id` | `int` | Unique identifier based on counter [src/serena/task_executor.py:166-166]() |
| `logged` | `bool` | Whether the task emits log entries [src/serena/task_executor.py:170-170]() |

Sources: [src/serena/task_executor.py:159-181]()

---

## Execution Flow Diagrams

### Diagram: Task Submission and Execution Flow

```mermaid
sequenceDiagram
    participant "Caller" as Caller
    participant "SerenaAgent.issue_task" as issue_task
    participant "TaskExecutor._task_executor_queue" as _task_executor_queue
    participant "TaskExecutor._process_task_queue" as _process_task_queue
    participant "TaskExecutor.Task" as Task

    Caller->>issue_task: "Submit callable, name, timeout"
    issue_task->>_task_executor_queue: "Append Task object"
    issue_task-->>Caller: "Return Task object with Future"
    _process_task_queue->>_task_executor_queue: "Pop Task under lock"
    _process_task_queue->>Task: "Call Task.start()"
    Task->>Task: "Execute _function() in new Thread"
    Task->>Task: "Set result/exception on Future"
    _process_task_queue->>Task: "Call wait_until_done()"
```
Sources: [src/serena/task_executor.py:124-157](), [src/serena/agent.py:668-681]()

### Diagram: TaskExecutor and SerenaAgent Class Structure

```mermaid
classDiagram
    class SerenaAgent {
        +TaskExecutor _task_executor
        +issue_task(task, name, logged, timeout) Task
        +execute_task(task, name, logged, timeout) T
        +get_current_tasks() list[TaskInfo]
        +get_last_executed_task() TaskInfo
    }

    class TaskExecutor {
        +Lock _task_executor_lock
        +list[Task] _task_executor_queue
        +Thread _task_executor_thread
        +int _task_executor_task_index
        +Task _task_executor_current_task
        +TaskInfo _task_executor_last_executed_task_info
        +issue_task(function, name, logged, timeout) Task
        +execute_task(function, name, logged, timeout) T
        +_process_task_queue() None
    }

    class Task {
        +str name
        +Future future
        +bool logged
        +float timeout
        +start() None
        +cancel() None
        +result(timeout) T
        +wait_until_done() bool
        +is_done() bool
    }

    class TaskInfo {
        +str name
        +bool is_running
        +Future future
        +int task_id
        +bool logged
        +finished_successfully() bool
        +cancel() None
        +from_task(task, is_running) TaskInfo
    }

    SerenaAgent --> TaskExecutor : "owns"
    TaskExecutor "1" --> "*" Task : "queues"
    TaskExecutor --> TaskInfo : "snapshots"
```
Sources: [src/serena/task_executor.py:18-219](), [src/serena/agent.py:454-469]()

---

## SerenaAgent API

`SerenaAgent` wraps `TaskExecutor` with two public methods:

### `issue_task`
[src/serena/agent.py:668-681]()
Submits a callable asynchronously. Returns the `Task` object immediately; the caller can block on `task.result()` later or ignore the result.

```python
def issue_task(self, task: Callable[[], T], name: str | None = None, logged: bool = True, timeout: float | None = None) -> TaskExecutor.Task[T]:
```
Sources: [src/serena/agent.py:668-681]()

### `execute_task`
[src/serena/agent.py:683-694]()
Submits a callable and **blocks** until it completes (or times out). This is a convenience wrapper: it calls `issue_task` then `task_obj.result()`.

```python
def execute_task(self, task: Callable[[], T], name: str | None = None, logged: bool = True, timeout: float | None = None) -> T:
```
Sources: [src/serena/agent.py:683-694]()

### Task Information Accessors
Called by `SerenaDashboardAPI` to display task state in the dashboard UI:
- `get_current_tasks()`: Returns `list[TaskInfo]` containing the running task (first) and all queued tasks [src/serena/task_executor.py:183-194]().
- `get_last_executed_task()`: Returns `TaskInfo | None` representing the snapshot of the most recently completed logged task [src/serena/task_executor.py:211-219]().

Sources: [src/serena/agent.py:454-469](), [src/serena/task_executor.py:183-219]()

---

## Task Naming

When `issue_task` is called with `logged=True`, the task receives a name formatted as:
```
Task-<N>:<function_name_or_explicit_name>
```
where `<N>` is the monotonically increasing `_task_executor_task_index`. When `logged=False`, the prefix is `BackgroundTask` and the index is not incremented [src/serena/task_executor.py:196-209]().

Sources: [src/serena/task_executor.py:196-209]()

---

## Timeout and Cancellation Semantics

```mermaid
stateDiagram-v2
    [*] --> Queued : "issue_task() called"
    Queued --> Running : "_process_task_queue pops task, Task.start()"
    Running --> Completed : "future.set_result()"
    Running --> Failed : "future.set_exception()"
    Running --> TimedOut : "wait_until_done() returns False"
    TimedOut --> RunningInBackground : "worker thread continues"
    Queued --> Cancelled : "Task.cancel() called before start"
    Running --> CancelledFuture : "Task.cancel() marks future cancelled"
    CancelledFuture --> RunningInBackground : "worker thread is not interrupted"
```
Sources: [src/serena/task_executor.py:51-122](), [src/serena/task_executor.py:124-157]()

Key rules:
- **Timeout** applies only to how long the queue loop waits before moving on [src/serena/task_executor.py:143-145](). The actual worker thread is not interrupted.
- **Cancellation** via `Task.cancel()` or `TaskInfo.cancel()` marks the future as cancelled using `future.cancel()` [src/serena/task_executor.py:101-108]().

Sources: [src/serena/task_executor.py:94-108](), [src/serena/task_executor.py:143-145]()

---

## Language Server Initialization

The most significant use of `issue_task` in the codebase is language server startup after project activation. When `_activate_project` is called in LSP mode, it issues a background task:
[src/serena/agent.py:723-730]()

```python
def init_language_server_manager() -> None:
    with LogTime("Language server initialization", logger=log):
        self.reset_language_server_manager()

if self.is_using_language_server():
    self.issue_task(init_language_server_manager)
```

This prevents blocking the MCP response for `activate_project`. Subsequent tool calls requiring the language server block on `TaskExecutor`'s queue until initialization completes.

Sources: [src/serena/agent.py:702-733](), [src/serena/task_executor.py:183-194]()

---

# Page: Dashboard and Monitoring

# Dashboard and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [news/20260111.html](news/20260111.html)
- [news/20260303.html](news/20260303.html)
- [news/20260321.html](news/20260321.html)
- [news/20260330.html](news/20260330.html)
- [news/20260404.html](news/20260404.html)
- [news/20260411.html](news/20260411.html)
- [scripts/build_news_json.py](scripts/build_news_json.py)
- [scripts/demo_run_tools.py](scripts/demo_run_tools.py)
- [src/serena/analytics.py](src/serena/analytics.py)
- [src/serena/config/serena_paths.py](src/serena/config/serena_paths.py)
- [src/serena/dashboard/dashboard_api.py](src/serena/dashboard/dashboard_api.py)
- [src/serena/dashboard/dashboard_tray_manager.py](src/serena/dashboard/dashboard_tray_manager.py)
- [src/serena/dashboard/dashboard_viewer.py](src/serena/dashboard/dashboard_viewer.py)
- [src/serena/gui_log_viewer.py](src/serena/gui_log_viewer.py)
- [src/serena/resources/dashboard/dashboard.css](src/serena/resources/dashboard/dashboard.css)
- [src/serena/resources/dashboard/dashboard.js](src/serena/resources/dashboard/dashboard.js)
- [src/serena/resources/dashboard/index.html](src/serena/resources/dashboard/index.html)
- [src/serena/util/logging.py](src/serena/util/logging.py)
- [test/serena/test_analytics.py](test/serena/test_analytics.py)
- [test/serena/test_analytics_imports.py](test/serena/test_analytics_imports.py)
- [test/serena/test_dashboard.py](test/serena/test_dashboard.py)
- [test/serena/util/test_logging.py](test/serena/util/test_logging.py)

</details>



This page covers Serena's web-based monitoring dashboard: the `SerenaDashboardAPI` Flask server, the JavaScript frontend (`dashboard.js`), endpoints, memory and configuration editing, execution queues, news feeds, tool usage statistics and analytics (`ToolUsageStats`), the in-process log capture (`MemoryLogHandler`), the desktop tray manager and webview viewers (`SerenaDashboardTrayManager`, `SerenaDashboardViewer`), and the Tkinter-based `GuiLogViewer`. For the task execution machinery monitored by the dashboard, see [3.3](). For configuration details referenced by the configuration overview API, see [4]().

---

## Overview

Serena optionally starts a local web server alongside its MCP server. This server exposes a REST API consumed by a single-page JavaScript application (`index.html`) that provides real-time visibility and control over:

- Active project, context, modes, and active tool set [src/serena/dashboard/dashboard_api.py]()
- Task execution queues, running tasks, and last-executed tasks [src/serena/dashboard/dashboard_api.py]()
- In-process log streams [src/serena/util/logging.py]()
- Tool call counts and estimated token usage [src/serena/analytics.py]()
- Project-specific news and remote updates [src/serena/config/serena_paths.py]()

The dashboard also provides write operations: adding/removing project languages, reading and editing project memories, and editing the global Serena configuration YAML.

**Component locations:**

| Component | File |
|---|---|
| Dashboard API / Flask backend | `src/serena/dashboard/dashboard_api.py` |
| Tray Manager | [src/serena/dashboard/dashboard_tray_manager.py:49-165]() |
| Dashboard Viewer / Pywebview | [src/serena/dashboard/dashboard_viewer.py:47-94]() |
| JS frontend | [src/serena/resources/dashboard/dashboard.js:1-41]() |
| HTML entry point | [src/serena/resources/dashboard/index.html:1-58]() |
| CSS styles | [src/serena/resources/dashboard/dashboard.css:1-73]() |
| Analytics module | [src/serena/analytics.py:126-181]() |
| Log capture | [src/serena/util/logging.py:28-83]() |
| Tkinter viewer | [src/serena/gui_log_viewer.py:28-115]() |

Sources: [src/serena/dashboard/dashboard_tray_manager.py](), [src/serena/dashboard/dashboard_viewer.py](), [src/serena/gui_log_viewer.py](), [src/serena/util/logging.py]()

---

## SerenaDashboardAPI & HTTP Endpoints

`SerenaDashboardAPI` wraps a Flask application instance and route definitions. It is initialized with references to the active `SerenaAgent`, log handlers, and tool analytics trackers.

### API Reference Summary

- **Lifecycle & Heartbeat**: `GET /heartbeat`, `PUT /shutdown`, `GET /dashboard/` [src/serena/dashboard/dashboard_api.py]()
- **Logging**: `POST /get_log_messages`, `POST /clear_logs` [src/serena/dashboard/dashboard_api.py]()
- **Tools & Analytics**: `GET /get_tool_names`, `GET /get_tool_stats`, `POST /clear_tool_stats` [src/serena/analytics.py:126-181]()
- **Configuration**: `GET /get_config_overview`, `GET /get_serena_config`, `POST /save_serena_config` [src/serena/dashboard/dashboard_api.py]()
- **Projects & Languages**: `GET /get_available_languages`, `POST /add_language`, `POST /remove_language` [test/serena/test_dashboard.py:45-61]()
- **Memories**: `POST /get_memory`, `POST /save_memory`, `POST /delete_memory` [src/serena/dashboard/dashboard_api.py]()
- **Task Queue**: `GET /queued_task_executions`, `GET /last_execution`, `POST /cancel_task_execution` [src/serena/dashboard/dashboard_api.py]()

Sources: [src/serena/dashboard/dashboard_api.py](), [test/serena/test_dashboard.py:45-61]()

---

## Architecture Diagram

```mermaid
graph TD
    Agent["SerenaAgent"] -->|"owns"| API["SerenaDashboardAPI"]
    MLH["MemoryLogHandler"] -->|"supplies logs"| API
    TUS["ToolUsageStats"] -->|"supplies stats"| API
    API -->|"Flask app"| FlaskApp["Flask app instance"]
    FlaskApp -->|"serves static"| StaticDir["SERENA_DASHBOARD_DIR"]
    StaticDir --> IndexHTML["index.html"]
    IndexHTML --> DashboardJS["dashboard.js"]
    DashboardJS -->|"polls endpoints"| API
    TrayManager["SerenaDashboardTrayManager"] -->|"registers/monitors"| API
    Viewer["SerenaDashboardViewer"] -->|"renders webview"| StaticDir
```

Sources: [src/serena/dashboard/dashboard_tray_manager.py:49-145](), [src/serena/dashboard/dashboard_viewer.py:47-94](), [src/serena/util/logging.py:28-83]()

---

## Log Capture: MemoryLogHandler

`MemoryLogHandler` is a custom `logging.Handler` maintaining an in-process ring buffer (`LogBuffer`) of log messages for low-overhead dashboard display [src/serena/util/logging.py:28-83]().

```mermaid
classDiagram
    class MemoryLogHandler {
        +emit(record: LogRecord)
        +get_log_messages(from_idx: int) LogMessages
        +clear_log_messages()
        +add_emit_callback(callback)
        -_log_queue: Queue
        -_log_buffer: LogBuffer
    }
    class LogBuffer {
        +append(msg: str)
        +clear()
        +get_log_messages(from_idx: int) LogMessages
        -_log_messages: list
        -_max_idx: int
    }
    MemoryLogHandler --> LogBuffer
```

Sources: [src/serena/util/logging.py:28-128]()

- `emit()` enqueues formatted messages non-blockingly [src/serena/util/logging.py:49-54]().
- A background worker thread drains queues and triggers registered callbacks [src/serena/util/logging.py:38-76]().
- Frontend script `LogMessage` processes and color-codes log levels and highlights tool names [src/serena/resources/dashboard/dashboard.js:1-41]().

Sources: [src/serena/resources/dashboard/dashboard.js:1-41](), [src/serena/util/logging.py:28-83]()

---

## Tool Usage Analytics: ToolUsageStats

`ToolUsageStats` tracks tool execution counts and input/output tokens using configurable estimators (`TiktokenCountEstimator`, `AnthropicTokenCount`, `CharCountEstimator`) [src/serena/analytics.py:24-181]().

```mermaid
classDiagram
    class TokenCountEstimator {
        <<abstract>>
        +estimate_token_count(text: str) int
    }
    class TiktokenCountEstimator {
        +estimate_token_count(text: str) int
    }
    class AnthropicTokenCount {
        +estimate_token_count(text: str) int
    }
    class CharCountEstimator {
        +estimate_token_count(text: str) int
    }
    class ToolUsageStats {
        +record_tool_usage(tool_name, input_str, output_str)
        +get_stats(tool_name) Entry
        +get_tool_stats_dict() dict
    }
    TokenCountEstimator <|-- TiktokenCountEstimator
    TokenCountEstimator <|-- AnthropicTokenCount
    TokenCountEstimator <|-- CharCountEstimator
    ToolUsageStats --> TokenCountEstimator
```

Sources: [src/serena/analytics.py:24-181]()

---

## Tray Manager and Webview Viewer

Serena provides desktop integration via `SerenaDashboardTrayManager` and `SerenaDashboardViewer` [src/serena/dashboard/dashboard_tray_manager.py:49-185](), [src/serena/dashboard/dashboard_viewer.py:47-106]().

- **`SerenaDashboardTrayManager`**: Runs a singleton background process on a fixed port (`SerenaPorts.TRAY_MANAGER_PORT`) managing a system tray icon that aggregates multiple active Serena agent instances [src/serena/dashboard/dashboard_tray_manager.py:49-96]().
- **`SerenaDashboardViewer`**: A lightweight `pywebview` wrapper presenting the dashboard in a native desktop window with tray minimization support on macOS and Windows [src/serena/dashboard/dashboard_viewer.py:47-106]().

Sources: [src/serena/dashboard/dashboard_tray_manager.py:49-185](), [src/serena/dashboard/dashboard_viewer.py:47-106]()

---

## GUI Log Viewer

`GuiLogViewer` provides a Tkinter-based desktop log window supporting debugging, error reporting, level-based color-coding, and tool name highlighting [src/serena/gui_log_viewer.py:28-115]().

- **Modes**: `"dashboard"` (persistent window with controls) and `"error"` (transient fatal crash window) [src/serena/gui_log_viewer.py:35-52]().
- **Thread Safety**: Interacts with `MemoryLogHandler` callbacks via a thread-safe `queue.Queue` [src/serena/gui_log_viewer.py:57-77]().

Sources: [src/serena/gui_log_viewer.py:28-125]()

---

# Page: Prompt Factory and System Prompt

# Prompt Factory and System Prompt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/interprompt/.syncCommitId.remote](src/interprompt/.syncCommitId.remote)
- [src/interprompt/.syncCommitId.this](src/interprompt/.syncCommitId.this)
- [src/interprompt/__init__.py](src/interprompt/__init__.py)
- [src/interprompt/jinja_template.py](src/interprompt/jinja_template.py)
- [src/interprompt/multilang_prompt.py](src/interprompt/multilang_prompt.py)
- [src/interprompt/prompt_factory.py](src/interprompt/prompt_factory.py)
- [src/serena/generated/generated_prompt_factory.py](src/serena/generated/generated_prompt_factory.py)
- [src/serena/resources/config/modes/editing.yml](src/serena/resources/config/modes/editing.yml)
- [src/serena/resources/config/modes/interactive.yml](src/serena/resources/config/modes/interactive.yml)
- [src/serena/resources/config/modes/onboarding.yml](src/serena/resources/config/modes/onboarding.yml)
- [src/serena/resources/config/modes/one-shot.yml](src/serena/resources/config/modes/one-shot.yml)
- [src/serena/resources/config/modes/planning.yml](src/serena/resources/config/modes/planning.yml)
- [src/serena/resources/config/prompt_templates/simple_tool_outputs.yml](src/serena/resources/config/prompt_templates/simple_tool_outputs.yml)
- [src/serena/resources/config/prompt_templates/system_prompt.yml](src/serena/resources/config/prompt_templates/system_prompt.yml)
- [src/serena/resources/memory_maintenance.md](src/serena/resources/memory_maintenance.md)

</details>



Serena uses a sophisticated template-based system to generate dynamic system prompts for Large Language Models. This system ensures that the agent understands its role, the available tools, and the specific operational constraints of its current mode and context.

## Overview of Prompt Generation

The prompt generation process is managed by the `SerenaPromptFactory`, which utilizes the `interprompt` library to handle Jinja2 templates, multi-language support, and auto-generated Python interfaces for prompt management.

### Key Components

| Component | Description |
| :--- | :--- |
| `interprompt` | A library for managing prompt templates in YAML files, supporting Jinja2 rendering and multi-language fallbacks. |
| `SerenaPromptFactory` | The main factory class in Serena that coordinates the loading and rendering of templates. |
| `generated_prompt_factory.py` | An auto-generated module that provides a typed Python interface to the templates defined in YAML. |
| `system_prompt.yml` | The primary template containing the core instructions for the agent. |
| `simple_tool_outputs.yml` | Contains auxiliary prompts for onboarding and specific tool information. |

**Sources:**
* [src/serena/generated/generated_prompt_factory.py:1-54]()
* [src/interprompt/prompt_factory.py:10-42]()
* [src/serena/resources/config/prompt_templates/system_prompt.yml:1-60]()
* [src/serena/resources/config/prompt_templates/simple_tool_outputs.yml:1-4]()

## The Interprompt Library

The `interprompt` library provides the foundation for prompt management. It abstracts the complexity of loading templates from multiple directories and rendering them with parameters.

### Implementation Details
* **`PromptFactoryBase`**: The base class for all generated factories. It initializes a `MultiLangPromptCollection` and provides methods like `_render_prompt` [src/interprompt/prompt_factory.py:10-42]().
* **`MultiLangPromptCollection`**: Manages a set of `MultiLangPromptTemplate` objects. It can look for templates across multiple directories, allowing for user overrides [src/interprompt/multilang_prompt.py:192-230]().
* **`JinjaTemplate`**: Wraps the Jinja2 engine to render strings with provided variables [src/interprompt/jinja_template.py:26-40]().
* **`PromptList`**: Formats a list of strings into a bulleted string representation for LLM consumption [src/interprompt/multilang_prompt.py:33-41]().
* **`LanguageFallbackMode`**: Defines behavior (e.g., `USE_DEFAULT_LANG`, `ANY`) when a specific language variant is missing [src/interprompt/multilang_prompt.py:48-64]().

### Prompt Factory Autogeneration
Serena uses the `autogenerate_prompt_factory_module` function to scan prompt templates and generate `src/serena/generated/generated_prompt_factory.py`. This provides IDE autocompletion and type safety when calling methods like `create_system_prompt` [src/interprompt/prompt_factory.py:43-93](). The generated class `PromptFactory` includes specific methods for every template found in the resource directory [src/serena/generated/generated_prompt_factory.py:11-53]().

**Sources:**
* [src/interprompt/prompt_factory.py:43-93]()
* [src/interprompt/multilang_prompt.py:132-190]()
* [src/serena/generated/generated_prompt_factory.py:11-54]()

## Data Flow: From Code to Natural Language

The following diagram illustrates how internal code entities and state are transformed into the final system prompt string.

**Prompt Generation Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        SA["SerenaAgent"]
        SPF["SerenaPromptFactory"]
        GPF["PromptFactory"]
        TR["ToolRegistry"]
    end

    subgraph "Natural Language Space"
        SY["system_prompt.yml"]
        CY["context.yml"]
        MY["mode.yml"]
    end

    SA -- "get_system_prompt()" --> SPF
    SPF -- "create_system_prompt(params)" --> GPF
    GPF -- "loads" --> SY
    
    TR -- "available_markers" --> GPF
    SA -- "context_system_prompt" --> GPF
    SA -- "mode_system_prompts" --> GPF
    
    CY -- "provides prompt fragment" --> SA
    MY -- "provides prompt fragment" --> SA
    
    GPF -- "Renders Final String" --> FinalPrompt["Final System Prompt"]
```

**Sources:**
* [src/serena/generated/generated_prompt_factory.py:37-47]()
* [src/serena/resources/config/prompt_templates/system_prompt.yml:52-58]()

## Context and Mode Contributions

The system prompt is not static; it is a composition of fragments provided by the active `SerenaAgentContext` and `SerenaAgentMode`.

1.  **Context Prompt**: Defined in the context YAML. It describes the environment, such as whether it's an IDE or a standalone chat.
2.  **Mode Prompts**: Each active mode (e.g., `editing`, `planning`, `onboarding`) contributes its own `prompt` field. For example, the `editing` mode provides instructions for refactoring and symbolic editing [src/serena/resources/config/modes/editing.yml:2-39](), while `planning` restricts the agent to analysis [src/serena/resources/config/modes/planning.yml:2-4]().

### Template Composition in `system_prompt.yml`
The main template uses Jinja2 logic to include these fragments and conditionally adjust instructions based on available tools like `search_for_pattern` or `read_memory` [src/serena/resources/config/prompt_templates/system_prompt.yml:16-39]().

```yaml
Context description:
{{ context_system_prompt }}

Modes descriptions:
{% for prompt in mode_system_prompts %}
{{ prompt }}
{% endfor %}
```
[src/serena/resources/config/prompt_templates/system_prompt.yml:52-58]()

**Sources:**
* [src/serena/resources/config/modes/editing.yml:1-39]()
* [src/serena/resources/config/modes/planning.yml:1-8]()
* [src/serena/resources/config/prompt_templates/system_prompt.yml:52-58]()

## User Overrides

Serena supports a layered approach to prompt templates. When the `MultiLangPromptCollection` is initialized, it can be configured to look in user-specific directories first.

*   **Internal Templates**: Located in the package resources (e.g., `src/serena/resources/config/prompt_templates/`).
*   **User Overrides**: Serena checks the user's local configuration directories (typically `~/.serena/prompt_templates/`). If a file with the same name exists there, it takes precedence over the internal version [src/interprompt/prompt_factory.py:13-17]().

**Sources:**
* [src/interprompt/prompt_factory.py:13-22]()
* [src/interprompt/multilang_prompt.py:192-205]()

## System Prompt Logic and Markers

The system prompt includes conditional logic based on the "markers" present in the available toolset. This ensures the LLM only receives instructions for capabilities it currently possesses.

**Tool Marker Logic**
```mermaid
graph LR
    subgraph "ToolRegistry"
        T1["FindSymbolTool"]
        T2["ReadFileTool"]
    end

    subgraph "Markers"
        M1["ToolMarkerSymbolicRead"]
    end

    T1 -- "implements" --> M1
    
    subgraph "Template Logic"
        IF["{% if 'ToolMarkerSymbolicRead' in available_markers %}"]
        TEXT["Instructions on using symbolic tools..."]
    end

    M1 -- "passed as parameter" --> IF
    IF -- "enables" --> TEXT
```

For example, if tools implementing `ToolMarkerSymbolicRead` are active, the prompt includes specific instructions on how to use `name_path` and `relative_path` for efficient code navigation [src/serena/resources/config/prompt_templates/system_prompt.yml:22-31](). Similarly, the `editing` mode prompt checks for `jet_brains_move` to provide refactoring instructions [src/serena/resources/config/modes/editing.yml:7-11]().

**Sources:**
* [src/serena/resources/config/prompt_templates/system_prompt.yml:14-15]()
* [src/serena/resources/config/prompt_templates/system_prompt.yml:22-31]()
* [src/serena/generated/generated_prompt_factory.py:37-47]()
* [src/serena/resources/config/modes/editing.yml:7-11]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/050_configuration.md](docs/02-usage/050_configuration.md)
- [scripts/gen_prompt_factory.py](scripts/gen_prompt_factory.py)
- [src/serena/config/context_mode.py](src/serena/config/context_mode.py)
- [src/serena/constants.py](src/serena/constants.py)
- [src/serena/prompt_factory.py](src/serena/prompt_factory.py)
- [src/serena/resources/config/contexts/context.template.yml](src/serena/resources/config/contexts/context.template.yml)
- [src/serena/resources/config/modes/mode.template.yml](src/serena/resources/config/modes/mode.template.yml)
- [src/solidlsp/language_servers/eclipse_jdtls.py](src/solidlsp/language_servers/eclipse_jdtls.py)
- [src/solidlsp/language_servers/groovy_language_server.py](src/solidlsp/language_servers/groovy_language_server.py)
- [test/solidlsp/java/test_jdtls_path_resolution.py](test/solidlsp/java/test_jdtls_path_resolution.py)

</details>



## Purpose and Scope

This page provides an overview of Serena's multi-layered configuration management system, which controls how settings cascade from global defaults through project-specific configurations, operational contexts, and task-specific modes to runtime command-line overrides [docs/02-usage/050_configuration.md:10-17](). The system determines active tool sets, prompt templates, language backends, and agent interfaces [docs/02-usage/050_configuration.md:40-52]().

As a parent page, this document outlines the high-level architecture and relationships between configuration components. For deep technical details, refer to the following child pages:
- **[Configuration Hierarchy](#4.1)** — Precedence rules, layering of `SerenaConfig`, `ProjectConfig`, `project.local.yml`, contexts, and modes [docs/02-usage/050_configuration.md:10-17]().
- **[Contexts and Modes](#4.2)** — `SerenaAgentContext` and `SerenaAgentMode` YAML loading, built-in definitions, templates, and custom creation [src/serena/config/context_mode.py:35-151]().
- **[Project Configuration](#4.3)** — `ProjectConfig` dataclass, `.serena/project.yml` format, language detection, and autogeneration [src/serena/config/serena_config.py:382-411]().
- **[Global Configuration](#4.4)** — `SerenaConfig`, `serena_config.yml`, registered projects, logging, trusted paths, and `SerenaPaths` [src/serena/config/serena_config.py:57-118]() [src/serena/config/serena_config.py:618-703]().
- **[Command Line Interface](#4.5)** — CLI commands (`init`, `setup`, `start-mcp-server`, subcommands) [docs/02-usage/050_configuration.md:32-36]().

---

## Configuration Architecture Overview

Serena combines global settings, project parameters, runtime environments (`SerenaAgentContext`), behavioral modifications (`SerenaAgentMode`), and CLI flags to govern agent behavior [docs/02-usage/050_configuration.md:10-17](). 

### Configuration Cascade Diagram

```mermaid
graph TD
    CLI["cli.py:start-mcp-server"] -->|"overrides"| Modes["SerenaAgentMode"]
    Modes -->|"modifies"| Context["SerenaAgentContext"]
    Context -->|"modifies"| ProjectConfig["ProjectConfig in .serena/project.yml"]
    ProjectConfig -->|"overrides"| GlobalConfig["SerenaConfig in ~/.serena/serena_config.yml"]
    GlobalConfig -->|"overrides"| Defaults["Hardcoded Dataclass Defaults"]

    style CLI stroke-width:3px
    style Modes stroke-width:2px
    style Context stroke-width:2px
    style ProjectConfig stroke-width:2px
    style GlobalConfig stroke-width:2px
```
*Figure 4.1: Layered configuration precedence flow from CLI arguments down to hardcoded defaults.*

Sources: [src/serena/config/serena_config.py:254-411](), [docs/02-usage/050_configuration.md:10-18]()

For detailed override mechanics and precedence rules, see [Configuration Hierarchy](#4.1).

---

## 4.1 Configuration Hierarchy

The configuration hierarchy establishes a clear precedence order where more specific scopes override broader defaults [docs/02-usage/050_configuration.md:10-17](). From highest to lowest precedence:
1. **CLI Arguments**: Flags and options passed directly to command-line entry points [docs/02-usage/050_configuration.md:15-16]().
2. **Active Modes**: Composable behavior modifiers (`SerenaAgentMode`) [src/serena/config/context_mode.py:35-39]().
3. **Active Context**: Environment configuration (`SerenaAgentContext`) determining single-project limits and tool overrides [src/serena/config/context_mode.py:151-179]().
4. **Project Configuration**: Repository-level settings (`ProjectConfig`) loaded from `.serena/project.yml` and `.serena/project.local.yml` [src/serena/config/serena_config.py:382-411]().
5. **Global Configuration**: User-level settings (`SerenaConfig`) stored in `~/.serena/serena_config.yml` [src/serena/config/serena_config.py:618-632]().
6. **Dataclass Defaults**: Base values defined in `src/serena/config/serena_config.py` [src/serena/config/serena_config.py:254-315]().

For details, see [Configuration Hierarchy](#4.1).

Sources: [src/serena/config/serena_config.py:254-411](), [docs/02-usage/050_configuration.md:10-18]()

---

## 4.2 Contexts and Modes

Contexts and modes provide composable behavioral adjustments parsed from YAML templates [src/serena/config/context_mode.py:35-151](). 
- **`SerenaAgentContext`**: Defines the operating environment (e.g., `desktop-app`, `ide`, `claude-code`, `vscode`, `grok`) [docs/02-usage/050_configuration.md:131-135](). An agent operates in exactly one context per session [src/serena/config/context_mode.py:152-154]().
- **`SerenaAgentMode`**: Defines operational goals or constraints (e.g., `editing`, `planning`, `interactive`, `one-shot`, `onboarding`, `benchmark`, `jetbrains`) [src/serena/config/context_mode.py:35-39](). An agent can execute under multiple non-mutually-exclusive modes simultaneously [src/serena/config/context_mode.py:36-38]().

For details, see [Contexts and Modes](#4.2).

Sources: [src/serena/config/context_mode.py:35-179](), [docs/02-usage/050_configuration.md:122-135]()

---

## 4.3 Project Configuration

Project-level settings are managed via the `ProjectConfig` dataclass and persisted in `.serena/project.yml` [src/serena/config/serena_config.py:382-411](). It controls language server selections, ignored paths, symbol information budgets (`symbol_info_budget`), language-specific server tweaks (`ls_specific_settings`), and autogeneration logic [src/serena/config/serena_config.py:382-575](). Local uncommitted overrides can be supplied via `.serena/project.local.yml` [src/serena/config/serena_config.py:382-411]().

For details, see [Project Configuration](#4.3).

Sources: [src/serena/config/serena_config.py:382-575]()

---

## 4.4 Global Configuration

The `SerenaConfig` class manages user-wide preferences stored in `~/.serena/serena_config.yml` [src/serena/config/serena_config.py:618-703](). It tracks registered projects, logging levels, dashboard options, default language backends, agent interfaces (`tools` vs `REPL`), global ignore patterns, and trusted project path patterns (`trusted_project_path_patterns`) [docs/02-usage/050_configuration.md:38-52](). Path resolutions are centralized through the `SerenaPaths` helper [src/serena/config/serena_config.py:57-118]().

For details, see [Global Configuration](#4.4).

Sources: [src/serena/config/serena_config.py:57-118](), [src/serena/config/serena_config.py:618-703](), [docs/02-usage/050_configuration.md:23-52]()

---

## 4.5 Command Line Interface

Serena's command-line interface provides administrative and runtime entry points including `init`, `setup`, `start-mcp-server`, `download-ls-dependencies`, `print-system-prompt`, and various utility subcommands for managing projects, modes, contexts, configurations, and memories [docs/02-usage/050_configuration.md:32-36]().

For details, see [Command Line Interface](#4.5).

Sources: [docs/02-usage/050_configuration.md:32-36]()

---

# Page: Configuration Hierarchy

# Configuration Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/050_configuration.md](docs/02-usage/050_configuration.md)
- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [src/solidlsp/language_servers/eclipse_jdtls.py](src/solidlsp/language_servers/eclipse_jdtls.py)
- [src/solidlsp/language_servers/groovy_language_server.py](src/solidlsp/language_servers/groovy_language_server.py)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/solidlsp/java/test_jdtls_path_resolution.py](test/solidlsp/java/test_jdtls_path_resolution.py)

</details>



## Purpose and Scope

This document describes Serena's multi-layered configuration system and the precedence rules that govern how settings are applied. Serena employs a hierarchical approach where global defaults are progressively specialized by project-specific settings, operational contexts, and active agent modes.

The configuration is managed primarily through the `SerenaConfig` and `ProjectConfig` dataclasses, which handle loading, validation, and persistence of settings using `ruamel.yaml` to preserve user comments. [src/serena/config/serena_config.py:18-20](), [src/serena/config/serena_config.py:37-37]()

Sources: [src/serena/config/serena_config.py:18-20](), [src/serena/config/serena_config.py:37-37]()

---

## Configuration Layer Architecture

Serena's configuration system consists of five distinct layers. Higher layers typically override or augment lower layers to determine the final state of the `SerenaAgent` [src/serena/agent.py:61-61]().

Title: "Serena Configuration Layer Architecture and Code Entities"
```mermaid
graph TD
    CLI["CLI Arguments<br/>(src/serena/cli.py: TopLevelCommands)"] -->|"--mode / --agent-interface"| Agent["SerenaAgent<br/>(src/serena/agent.py: SerenaAgent)"]
    Mode["SerenaAgentMode<br/>(src/serena/config/context_mode.py: SerenaAgentMode)"] --> Agent
    Context["SerenaAgentContext<br/>(src/serena/config/context_mode.py: SerenaAgentContext)"] --> Agent
    Project["ProjectConfig<br/>(src/serena/config/serena_config.py: ProjectConfig)"] --> ProjectObj["Project<br/>(src/serena/project.py: Project)"]
    Global["SerenaConfig<br/>(src/serena/config/serena_config.py: SerenaConfig)"] --> ProjectObj
```

Sources: [src/serena/config/serena_config.py:143-162](), [docs/02-usage/050_configuration.md:10-15](), [src/serena/agent.py:61-61](), [src/serena/cli.py:164-164](), [src/serena/project.py:62-62]()

---

## Configuration Class Hierarchy

The configuration system is implemented through a set of dataclasses that inherit from `ToolInclusionDefinition` [src/serena/config/serena_config.py:59-86]() to provide a consistent interface for managing tool sets across different configuration levels.

Title: "Configuration Class Hierarchy and ToolSet Resolution"
```mermaid
classDiagram
    class ToolInclusionDefinition {
        +Sequence~str~ excluded_tools
        +Sequence~str~ included_optional_tools
        +Sequence~str~ fixed_tools
        +is_fixed_tool_set() bool
    }
    
    class SerenaConfig {
        +list~RegisteredProject~ projects
        +bool gui_log_window
        +int log_level
        +LanguageBackend language_backend
        +list~str~ ignored_paths
    }
    
    class ProjectConfig {
        +str project_name
        +list~LanguageServerId~ language_servers
        +list~str~ ignored_paths
        +bool read_only
        +LanguageBackend language_backend
        +autogenerate() ProjectConfig
    }

    class ToolSet {
        +apply(ToolInclusionDefinition) ToolSet
        +default() ToolSet
    }
    
    ToolInclusionDefinition <|-- SerenaConfig : inherits
    ToolInclusionDefinition <|-- ProjectConfig : inherits
    ToolSet --> ToolInclusionDefinition : consumes
```

Sources: [src/serena/config/serena_config.py:59-86](), [src/serena/config/serena_config.py:258-258](), [src/serena/config/serena_config.py:535-535](), [src/serena/agent.py:131-183]()

---

## Precedence Resolution Flow

The following flow illustrates how configuration values are resolved during system initialization. The `SerenaAgent` uses these layers to compute active tools and the system prompt via `ToolSet.apply()` [src/serena/agent.py:156-183]().

Title: "Configuration Precedence Resolution Flow"
```mermaid
flowchart TD
    Start["System Startup<br/>(src/serena/cli.py: TopLevelCommands)"] --> LoadGlobal["Load SerenaConfig<br/>(src/serena/config/serena_config.py: SerenaConfig)"]
    LoadGlobal --> ParseCLI["Parse CLI Arguments<br/>(src/serena/cli.py)"]
    ParseCLI --> HasProject{{"Project Specified?"}}
    HasProject -->|"Yes"| LoadProject["Load ProjectConfig<br/>(src/serena/config/serena_config.py: ProjectConfig)"]
    LoadProject --> MergeIgnored["Merge Ignored Paths<br/>(src/serena/project.py: Project._gather_ignorespec)"]
    MergeIgnored --> LoadContext["Load SerenaAgentContext<br/>(src/serena/config/context_mode.py: SerenaAgentContext)"]
    LoadContext --> DetermineModes["Resolve Base & Default Modes<br/>(src/serena/config/context_mode.py: SerenaAgentMode)"]
    DetermineModes --> ApplyTools["Apply Tool Inclusions<br/>(src/serena/agent.py: ToolSet.apply)"]
    ApplyTools --> FinalAgent["Initialize SerenaAgent<br/>(src/serena/agent.py: SerenaAgent)"]
```

Sources: [src/serena/cli.py:164-164](), [src/serena/config/serena_config.py:18-44](), [src/serena/project.py:115-136](), [src/serena/agent.py:61-76]()

---

## Precedence Rules by Configuration Type

### Tool Inclusion/Exclusion

Tool configuration follows an additive exclusion model. Exclusions from all layers are combined to filter available tools in the `ToolRegistry` [src/serena/tools/__init__.py](). The final `ToolSet` is computed by invoking `ToolSet.apply()` across inclusion definitions [src/serena/agent.py:156-183]().

| Layer | Setting | Precedence | Logic |
|-------|---------|------------|-------|
| Global | `excluded_tools` | Lowest | Added to exclusion set [src/serena/resources/serena_config.template.yml:138-139]() |
| Project | `excluded_tools` | Medium | Added to exclusion set [src/serena/resources/project.template.yml:115-118]() |
| Mode | `excluded_tools` | High | Added to exclusion set via YAML mode definition [src/serena/config/context_mode.py:59-60]() |
| Context | `single_project` | Highest | If `True`, disables `activate_project` tool [src/serena/config/context_mode.py:178-184]() |

**Fixed Tool Sets:** If `fixed_tools` is defined in any layer, it replaces the default tool set. A `fixed_tools` definition in a higher layer (e.g., `ProjectConfig`) overrides one in a lower layer (`SerenaConfig`) [src/serena/agent.py:158-164]().

Sources: [src/serena/agent.py:131-190](), [src/serena/config/serena_config.py:59-86](), [src/serena/config/context_mode.py:59-184]()

### Mode Selection

Modes are resolved using `ModeSelectionDefinition` logic, supporting both base modes and default modes [src/serena/config/serena_config.py:120-136]().

| Mode Type | Configured In | Overridden By |
|-----------|---------------|---------------|
| `base_modes` | Global config [src/serena/resources/serena_config.template.yml:123-126]() | Project config `base_modes` [src/serena/resources/project.template.yml:107-113]() |
| `default_modes` | Global config [src/serena/resources/serena_config.template.yml:128-132]() | Project config `default_modes` [src/serena/resources/project.template.yml:115-122]() OR CLI `--mode` |

Sources: [src/serena/config/serena_config.py:120-136](), [src/serena/resources/serena_config.template.yml:118-132]()

### Ignored Paths and Memories

Ignored paths are merged additively. Serena combines global patterns (`SerenaConfig.ignored_paths`) with project-specific patterns (`ProjectConfig.ignored_paths`) and `.gitignore` rules via `Project._gather_ignorespec()` [src/serena/project.py:115-136]().

Memory access follows a similar hierarchy where `read_only_memory_patterns` and `ignored_memory_patterns` from `SerenaConfig` are combined with those in `ProjectConfig` via `MemoryManager` [src/serena/project.py:84-90]().

Sources: [src/serena/project.py:84-136](), [src/serena/config/serena_config.py:258-290]()

---

## Configuration Persistence

### Path Resolution

Path resolution for configuration and data files is handled by `SerenaPaths` [src/serena/config/serena_paths.py]().
* **Serena Home:** Defined by `SERENA_HOME` environment variable or defaults to `~/.serena`.
* **User Overrides:** Custom `contexts`, `modes`, and `prompt_templates` stored in `~/.serena/` take precedence over built-in package resources.
* **Project Config:** Located at `{project_root}/.serena/project.yml` [src/serena/project.py:81-82]().

### YAML Handling

Serena uses `ruamel.yaml` utilities (`load_yaml`, `save_yaml`, `transfer_yaml_comments`) to ensure user comments and formatting are preserved when configurations are modified programmatically [src/serena/config/serena_config.py:21-39]().

Sources: [src/serena/config/serena_config.py:18-47](), [src/serena/project.py:81-82]()

---

## Summary of Key Precedence Rules

| Feature | Precedence (Lowest to Highest) |
| :--- | :--- |
| **Language Backend** | `SerenaConfig` [src/serena/resources/serena_config.template.yml:8]() -> `ProjectConfig` [src/serena/resources/project.template.yml:60-65]() -> CLI `--language-backend` [src/serena/cli.py]() |
| **Active Tools** | Registry Defaults -> `SerenaConfig` -> `ProjectConfig` -> `SerenaAgentMode` -> `SerenaAgentContext` [src/serena/agent.py:131-183]() |
| **System Prompt** | `SerenaAgentContext.prompt` -> `SerenaAgentMode.prompt` [src/serena/config/context_mode.py:41-45]() |
| **Ignored Paths** | Additive merge of Global + Project + `.gitignore` [src/serena/project.py:115-136]() |
| **Encoding** | `DEFAULT_SOURCE_FILE_ENCODING` (utf-8) -> `ProjectConfig.encoding` [src/serena/resources/project.template.yml:44-46]() |

Sources: [src/serena/resources/serena_config.template.yml:8-14](), [src/serena/resources/project.template.yml:44-65](), [src/serena/agent.py:131-183](), [src/serena/project.py:115-136]()

---

# Page: Contexts and Modes

# Contexts and Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gen_prompt_factory.py](scripts/gen_prompt_factory.py)
- [src/serena/config/context_mode.py](src/serena/config/context_mode.py)
- [src/serena/constants.py](src/serena/constants.py)
- [src/serena/prompt_factory.py](src/serena/prompt_factory.py)
- [src/serena/resources/config/contexts/agent.yml](src/serena/resources/config/contexts/agent.yml)
- [src/serena/resources/config/contexts/antigravity.yml](src/serena/resources/config/contexts/antigravity.yml)
- [src/serena/resources/config/contexts/chatgpt.yml](src/serena/resources/config/contexts/chatgpt.yml)
- [src/serena/resources/config/contexts/claude-code.yml](src/serena/resources/config/contexts/claude-code.yml)
- [src/serena/resources/config/contexts/codex.yml](src/serena/resources/config/contexts/codex.yml)
- [src/serena/resources/config/contexts/context.template.yml](src/serena/resources/config/contexts/context.template.yml)
- [src/serena/resources/config/contexts/copilot-cli.yml](src/serena/resources/config/contexts/copilot-cli.yml)
- [src/serena/resources/config/contexts/desktop-app.yml](src/serena/resources/config/contexts/desktop-app.yml)
- [src/serena/resources/config/contexts/ide.yml](src/serena/resources/config/contexts/ide.yml)
- [src/serena/resources/config/contexts/jb-ai-assistant.yml](src/serena/resources/config/contexts/jb-ai-assistant.yml)
- [src/serena/resources/config/contexts/junie.yml](src/serena/resources/config/contexts/junie.yml)
- [src/serena/resources/config/contexts/vscode.yml](src/serena/resources/config/contexts/vscode.yml)
- [src/serena/resources/config/modes/benchmark.yml](src/serena/resources/config/modes/benchmark.yml)
- [src/serena/resources/config/modes/mode.template.yml](src/serena/resources/config/modes/mode.template.yml)
- [src/serena/resources/config/modes/no-memories.yml](src/serena/resources/config/modes/no-memories.yml)
- [src/serena/resources/config/modes/no-onboarding.yml](src/serena/resources/config/modes/no-onboarding.yml)
- [test/resources/repos/typescript/test_repo/.serena/project.yml](test/resources/repos/typescript/test_repo/.serena/project.yml)

</details>



## Purpose and Scope

This document describes Serena's context and mode system, which provides composable configuration layers influencing tool availability, system prompts, and runtime behavior [src/serena/config/context_mode.py:1-41](). Contexts define the fixed operational environment for a session (e.g., whether Serena is running inside an IDE, a desktop app, or specialized CLI clients like `claude-code`, `codex`, `chatgpt`, `vscode`, `zcode`, `grok`), while modes enable dynamic behavior refinement during execution (e.g., `editing`, `planning`, `interactive`, `one-shot`, `onboarding`, `no-memories`, `benchmark`, `jetbrains`) [src/serena/config/context_mode.py:34-179](). Serena uses a multi-layered approach where global configuration, project configuration, and CLI parameters interact with these contexts and modes to determine the agent's active capabilities [src/serena/config/context_mode.py:1-41]().

**Sources:** [src/serena/config/context_mode.py:1-179](), [src/serena/config/serena_config.py:1-20]()

---

## Contexts

### Definition and Purpose

A **context** represents the general environment in which Serena operates, defined in a YAML file and loaded into a `SerenaAgentContext` instance [src/serena/config/context_mode.py:150-179](). Contexts are set at startup via the `SerenaAgent` constructor and cannot be changed during an active session [src/serena/config/context_mode.py:150-154]().

Contexts influence:
- The initial system prompt via Jinja2 templates formatted by the agent [src/serena/config/context_mode.py:159-164]().
- The base set of available tools via `excluded_tools` and `included_optional_tools` inherited from `ToolInclusionDefinition` [src/serena/config/context_mode.py:150-151]().
- Tool description overrides mapping tool names to custom descriptions via `tool_description_overrides` [src/serena/config/context_mode.py:168-171]().
- Whether the agent is restricted to a single project via the `single_project` flag [src/serena/config/context_mode.py:179]().
- Structured tool output configuration via `structured_tool_output` [src/serena/resources/config/contexts/context.template.yml:45-46]().

**Sources:** [src/serena/config/context_mode.py:150-179](), [src/serena/resources/config/contexts/context.template.yml:1-46]()

### Built-in Contexts

Serena provides several pre-defined contexts located in `src/serena/resources/config/contexts/` [src/serena/constants.py:15-16]():

| Context Name | Description | Single Project |
| :--- | :--- | :--- |
| `desktop-app` | Standalone chat app context; full toolset provided. [src/serena/resources/config/contexts/desktop-app.yml:1-14]() | `False` |
| `ide` | General IDE assistant context. | `True` |
| `claude-code` | Optimized for Claude Code CLI agent; disables redundant built-in capabilities like `read_file`. [src/serena/resources/config/contexts/claude-code.yml:1-56]() | `True` |
| `codex` | Optimized for OpenAI Codex; excludes non-symbolic editing tools. [src/serena/resources/config/contexts/codex.yml:1-22]() | `False` |
| `chatgpt` | Specific for ChatGPT; handles tool limits (max 30) and short descriptions. [src/serena/resources/config/contexts/chatgpt.yml:1-27]() | `False` |
| `agent` | Designed for autonomous agent workflows (e.g., with Agno). | `False` |
| `vscode` | Tailored for Visual Studio Code integration. | `False` |
| `zcode` | Specialized client integration context. | `False` |
| `grok` | Tailored for Grok client integration. | `False` |

**Sources:** [src/serena/resources/config/contexts/claude-code.yml:1-56](), [src/serena/resources/config/contexts/codex.yml:1-22](), [src/serena/resources/config/contexts/chatgpt.yml:1-27](), [src/serena/resources/config/contexts/desktop-app.yml:1-14](), [src/serena/constants.py:15-16]()

### Single-Project Contexts

Contexts like `claude-code` or `ide` set `single_project: true` [src/serena/resources/config/contexts/claude-code.yml:52-52](). When active and a project is provided at startup:
- The toolset is limited to those required by the project's concrete configuration [src/serena/config/context_mode.py:179-184]().
- The `activate_project` tool is disabled because project switching is not allowed [src/serena/config/context_mode.py:180]().
- Tools explicitly disabled by the project configuration will not be available at all [src/serena/resources/config/contexts/claude-code.yml:50-51]().

**Sources:** [src/serena/config/context_mode.py:179-185](), [src/serena/resources/config/contexts/claude-code.yml:46-52]()

---

## Modes

### Definition and Purpose

**Modes** further refine Serena's behavior for specific tasks. Unlike contexts, multiple modes can be active simultaneously, and they can be adjusted while the agent is running [src/serena/config/context_mode.py:34-38](). Modes are represented by the `SerenaAgentMode` class [src/serena/config/context_mode.py:34-40]().

Modes influence:
- The system prompt via Jinja2 fragments appended to the main prompt [src/serena/config/context_mode.py:41-46]().
- Tool availability through `excluded_tools`, `included_optional_tools`, and `fixed_tools` [src/serena/resources/config/modes/mode.template.yml:14-26]().
- REPL API exclusions and inclusions via `excluded_apis` and `included_apis` [src/serena/resources/config/modes/mode.template.yml:28-34]().

**Sources:** [src/serena/config/context_mode.py:34-46](), [src/serena/resources/config/modes/mode.template.yml:1-34]()

### Built-in and Internal Modes

Serena categorizes modes into standard built-in modes (`src/serena/resources/config/modes/`) and internal modes (`src/serena/resources/config/internal_modes/`) [src/serena/constants.py:17-20]():

| Mode | Type | Purpose & Key Behavior |
| :--- | :--- | :--- |
| `planning` | Built-in | Analysis and planning; excludes writing tools like `replace_symbol_body` and `replace_content` [src/serena/resources/config/modes/planning.yml:1-8](). |
| `editing` | Built-in | Code modification and refactoring instructions. |
| `interactive` | Built-in | Conversational style encouraging high-level thinking and summarization. |
| `onboarding` | Built-in | Project familiarization used during initial project scans and memory creation. |
| `no-onboarding` | Built-in | Skips the initial onboarding workflow [src/serena/resources/config/modes/no-onboarding.yml:1-7](). |
| `no-memories` | Built-in | Excludes Serena's memory tools and onboarding tools [src/serena/resources/config/modes/no-memories.yml:1-13](). |
| `one-shot` | Built-in | Optimized for single-turn tasks without multi-turn dialogue. |
| `benchmark` | Built-in | Configured for evaluation and benchmarking runs. |
| `jetbrains` | Internal | Internal mode for JetBrains plugin integration (`src/serena/resources/config/internal_modes/jetbrains.yml`) [src/serena/constants.py:19-20](). |

**Sources:** [src/serena/resources/config/modes/no-memories.yml:1-13](), [src/serena/resources/config/modes/no-onboarding.yml:1-7](), [src/serena/constants.py:17-20]()

---

## Technical Implementation

### YAML Loading and Resolution

Both `SerenaAgentContext` and `SerenaAgentMode` inherit from `ToolInclusionDefinition` and `ApiInclusionDefinition` [src/serena/config/context_mode.py:35](), [src/serena/config/context_mode.py:151](). They provide class methods like `from_yaml()`, `from_name()`, `from_name_internal()`, and `load()` to load configurations from packaging resources or user directories [src/serena/config/context_mode.py:69-142]().

Custom contexts and modes can be created by placing YAML files in the user directories (`SerenaPaths().user_contexts_dir` and `SerenaPaths().user_modes_dir`), which are resolved prior to falling back to package-bundled resources [src/serena/config/context_mode.py:89-101]().

**Diagram: Context and Mode Loading Pipeline**
```mermaid
flowchart TD
    subgraph "Natural Language Space (YAML)"
        YAML_C["Context YAML file<br/>(e.g., claude-code.yml)"]
        YAML_M["Mode YAML file<br/>(e.g., editing.yml)"]
        PromptT["Prompt Template<br/>(system_prompt.yml)"]
    end

    subgraph "Code Entity Space (Python Classes)"
        SAC["SerenaAgentContext<br/>(src/serena/config/context_mode.py)"]
        SAM["SerenaAgentMode<br/>(src/serena/config/context_mode.py)"]
        SA["SerenaAgent<br/>(SerenaAgent Core)"]
        SPF["SerenaPromptFactory<br/>(src/serena/prompt_factory.py)"]
    end

    YAML_C -->|"SerenaAgentContext.from_yaml()"| SAC
    YAML_M -->|"SerenaAgentMode.from_yaml()"| SAM
    SAC -->|supplies config| SA
    SAM -->|supplies fragments| SA
    SA -->|renders via| SPF
    PromptT -->|parsed by| SPF
```
**Sources:** [src/serena/config/context_mode.py:34-142](), [src/serena/prompt_factory.py:10-18]()

### Tool and API Filtering Logic

The agent computes active and exposed tools by combining global configuration, project configuration, context inclusions/exclusions, and active mode inclusions/exclusions [src/serena/config/context_mode.py:34-179]().

**Diagram: Tool Filtering Pipeline**
```mermaid
flowchart LR
    subgraph "Configuration Input"
        GConfig["SerenaConfig<br/>(serena_config.yml)"]
        PConfig["ProjectConfig<br/>(project.yml)"]
        Context["SerenaAgentContext"]
        Modes["List[SerenaAgentMode]"]
    end

    subgraph "Filtering Logic"
        Registry["ToolRegistry.get_all_tools()"]
        Filter1["Context Exclusions<br/>(excluded_tools)"]
        Filter2["Mode Exclusions<br/>(excluded_tools)"]
        Filter3["Project Exclusions<br/>(disabled_tools)"]
    end

    subgraph "Result"
        Exposed["Exposed Tools<br/>(LLM Tool Schema)"]
        Active["Active Tools<br/>(Executable via Tool.apply_ex)"]
    end

    Registry --> Filter1
    GConfig --> Filter1
    Context --> Filter1
    Filter1 --> Filter2
    Modes --> Filter2
    Filter2 --> Filter3
    PConfig --> Filter3
    Filter3 --> Exposed
    Exposed -->|Check project.read_only| Active
```
**Sources:** [src/serena/config/context_mode.py:34-179](), [src/serena/resources/config/contexts/claude-code.yml:36-43](), [src/serena/resources/config/modes/no-memories.yml:4-11]()

### Templates and Custom Creation

Users can scaffold custom contexts or modes using templates [src/serena/resources/config/contexts/context.template.yml:1-46](), [src/serena/resources/config/modes/mode.template.yml:1-34](). 

**Custom Mode Template Structure:**
```yaml
description: Description of the custom mode
prompt: |
  Instructions for the agent when this mode is active.
excluded_tools: []
included_optional_tools: []
excluded_apis: []
```

**Sources:** [src/serena/resources/config/contexts/context.template.yml:1-46](), [src/serena/resources/config/modes/mode.template.yml:1-34](), [src/serena/config/context_mode.py:89-128]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/project.yml](.serena/project.yml)
- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)

</details>



This page documents the `ProjectConfig` dataclass and the `project.yml` file format used to configure individual projects in Serena. It covers how project configurations are created, loaded, saved, and what each field controls.

For the global Serena configuration (`serena_config.yml` and `SerenaConfig`), see [Global Configuration](#4.4). For how contexts and modes interact with project config, see [Contexts and Modes](#4.2). For the overall configuration precedence hierarchy, see [Configuration Hierarchy](#4.1).

---

## Overview and Class Hierarchy

Each project tracked by Serena has a per-project configuration file stored at `.serena/project.yml` inside the project root directory. This configuration is represented in Python by the `ProjectConfig` dataclass defined in `src/serena/config/serena_config.py`.

`ProjectConfig` inherits from `SharedConfig`, which inherits from `ModeSelectionDefinition` and `ToolInclusionDefinition`. This architecture allows project-level configurations to override global tool and mode settings on a per-project basis.

```mermaid
classDiagram
    class ToolInclusionDefinition {
        +Sequence[str] excluded_tools
        +Sequence[str] included_optional_tools
        +Sequence[str] fixed_tools
        +is_fixed_tool_set() bool
    }
    class ModeSelectionDefinition {
        +Sequence[str] base_modes
        +Sequence[str] default_modes
    }
    class SharedConfig {
        +float symbol_info_budget
        +LanguageBackend language_backend
    }
    class ProjectConfig {
        +str project_name
        +list[LanguageServerId] language_servers
        +list[str] ignored_paths
        +bool read_only
        +bool ignore_all_files_in_gitignore
        +str initial_prompt
        +str encoding
        +autogenerate() ProjectConfig
        +load() ProjectConfig
        +save() None
    }
    class RegisteredProject {
        +str project_root
        +ProjectConfig project_config
        +get_project_instance() Project
    }
    ToolInclusionDefinition <|-- SharedConfig
    ModeSelectionDefinition <|-- SharedConfig
    SharedConfig <|-- ProjectConfig
    RegisteredProject --> ProjectConfig
```

Sources: [src/serena/config/serena_config.py:58-200](), [src/serena/config/serena_config.py:441-570]()

---

## File Location and Constants

The project configuration file path is computed relative to the project root:

```
<project_root>/.serena/project.yml
```

The directory name `.serena` is defined by `SERENA_MANAGED_DIR_NAME` [src/serena/constants.py:35](). The configuration filename is specified by `ProjectConfig.SERENA_LOCAL_PROJECT_FILE` [src/serena/config/serena_config.py:192]().

| Utility / Function | Code Symbol | Description |
|---|---|---|
| Location helper | `serena_config.get_project_yml_location(project_root)` | Returns the absolute path to `project.yml` [src/serena/config/serena_config.py:726-728]() |
| Project loader | `Project.load(project_root, ...)` | Loads the project using `ProjectConfig.load()` [src/serena/project.py:137-148]() |

Sources: [src/serena/config/serena_config.py:192](), [src/serena/config/serena_config.py:726-728](), [src/serena/constants.py:35](), [src/serena/project.py:137-148]()

---

## Configuration Fields and project.yml Format

The canonical structure of a project configuration is defined in the template file [src/serena/resources/project.template.yml:1-126](). The `ProjectConfig` dataclass parses and validates these fields.

| Field Name | Type | Default | Description |
|---|---|---|---|
| `project_name` | `str` | **required** | The name by which the project is referenced within Serena and when interacting with the LLM [src/serena/resources/project.template.yml:1-2]() |
| `language_servers` | `list[LanguageServerId]` | **required** | List of language servers to spawn under the LSP backend [src/serena/resources/project.template.yml:4-42]() |
| `encoding` | `str` | `"utf-8"` | Character encoding used by text files in the project [src/serena/resources/project.template.yml:44-46]() |
| `language_backend` | `LanguageBackend \| None` | `None` | Project-level override for the language backend (`LSP` or `JetBrains`) [src/serena/resources/project.template.yml:66-71]() |
| `agent_interface` | `AgentInterface \| None` | `None` | Project-level override for agent interaction interface (`tools` or `REPL`) [src/serena/resources/project.template.yml:73-76]() |
| `ignore_all_files_in_gitignore` | `bool` | `True` | Whether to respect `.gitignore` files for file scanning and path exclusion [src/serena/resources/project.template.yml:78-79]() |
| `ignored_paths` | `list[str]` | `[]` | Additional paths to ignore using glob/gitignore syntax [src/serena/resources/project.template.yml:109-112]() |
| `read_only` | `bool` | `False` | Disables all code editing tools when set to `True` [src/serena/resources/project.template.yml:57-60]() |
| `initial_prompt` | `str` | `""` | Initial prompt injected into the LLM context upon project activation [src/serena/resources/project.template.yml:72-75]() |
| `symbol_info_budget` | `float \| None` | `None` | Time budget in seconds per tool call for retrieving auxiliary symbol info [src/serena/resources/project.template.yml:104-108]() |
| `ls_specific_settings` | `dict` | `{}` | Language server-specific configuration options mapped by language key [src/serena/resources/project.template.yml:81-85]() |
| `ls_workspace_folders` | `list[str]` | `["."]` | Workspace subfolders used to build up Serena's symbol index [src/serena/resources/project.template.yml:87-96]() |
| `ls_additional_workspace_folders` | `list[str]` | `[]` | Additional folders registered with LSP for cross-package reference support [src/serena/resources/project.template.yml:98-107]() |

### Key Configuration Mechanics

- **`language_servers`**: Accepts values from the `LanguageServerId` enum [src/serena/resources/project.template.yml:4-22](). Legacy keys like `javascript` are automatically mapped to `typescript` during loading [src/serena/config/serena_config.py:322-329](). The first server in the list serves as the default and fallback language server [src/serena/resources/project.template.yml:35-40]().
- **`ignored_paths`**: Combined additively with global `ignored_paths` from `serena_config.yml` and project `.gitignore` patterns [src/serena/project.py:115-136](). Patterns are evaluated via `pathspec` [src/serena/project.py:10]().
- **`ls_specific_settings`**: Merged against global language server settings on a per-language basis using `merge_ls_specific_settings()` [src/serena/project.py:34-59]().

Sources: [src/serena/config/serena_config.py:190-438](), [src/serena/resources/project.template.yml:1-126](), [src/serena/project.py:34-59]()

---

## Loading and Saving Configuration

Project configurations are loaded and saved using methods on the `ProjectConfig` class, ensuring that comments and formatting in YAML files are preserved via `ruamel.yaml`.

```mermaid
flowchart TD
    LoadCall["ProjectConfig.load()"] --> CheckYml{"project.yml exists?"}
    CheckYml -- "No" --> Autogen{"Autogeneration Enabled?"}
    Autogen -- "Yes" --> CallAutogen["ProjectConfig.autogenerate()"]
    Autogen -- "No" --> RaiseErr["raise FileNotFoundError"]
    CheckYml -- "Yes" --> LoadYaml["_load_yaml()"]
    LoadYaml --> FillDefaults["Apply dataclass defaults"]
    FillDefaults --> ParseDict["_from_dict()"]
    ParseDict --> CompleteCheck{"File complete?"}
    CompleteCheck -- "No" --> SaveUpdated["save() missing fields"]
    CompleteCheck -- "Yes" --> ReturnConfig["Return ProjectConfig"]
    SaveUpdated --> ReturnConfig
    CallAutogen --> ReturnConfig
```

### Key Functions
- `ProjectConfig.load(project_root, serena_config, autogen_mode)`: Reads `.serena/project.yml`, parses YAML content, populates missing fields with defaults, and optionally triggers autogeneration if missing [src/serena/config/serena_config.py:391-419]().
- `ProjectConfig.save(yml_path)`: Persists the configuration dictionary back to disk while transferring and preserving existing YAML comments from the template [src/serena/config/serena_config.py:421-438]().

Sources: [src/serena/config/serena_config.py:391-438]()

---

## Autogeneration Logic

When a project lacks a `project.yml` file, Serena can automatically generate one by inspecting the repository's source files.

```mermaid
flowchart TD
    AutogenCall["ProjectConfig.autogenerate()"] --> CheckLangs{"languages provided?"}
    CheckLangs -- "Yes" --> UseProvided["Use specified language servers"]
    CheckLangs -- "No" --> ScanFiles["compute_language_server_composition()"]
    ScanFiles --> SortLangs["Sort detected languages by file count and priority"]
    SortLangs --> PickDominant["Select dominant language"]
    PickDominant --> InteractiveCheck{"interactive mode & multiple langs?"}
    InteractiveCheck -- "Yes" --> AskUser["ask_yes_no() for additional languages"]
    InteractiveCheck -- "No" --> UseProvided
    AskUser --> UseProvided
    UseProvided --> LoadTemplate["Load PROJECT_TEMPLATE_FILE"]
    LoadTemplate --> PopulateMap["Set project_name and language_servers"]
    PopulateMap --> SaveDisk{"save_to_disk?"}
    SaveDisk -- "Yes" --> WriteYml["save_yaml() to .serena/project.yml"]
    SaveDisk -- "No" --> ReturnObj["Return ProjectConfig instance"]
    WriteYml --> ReturnObj
```

### Autogeneration Implementation Details
- `ProjectConfig.autogenerate(...)`: Scans the project directory for source files, computes programming language composition using `compute_language_server_composition()` [src/serena/config/serena_config.py:223](), and assigns language priorities based on `serena_config.ls_priorities` [src/serena/config/serena_config.py:240]().
- If saved to disk, it populates `PROJECT_TEMPLATE_FILE` [src/serena/constants.py:31]() and writes to `.serena/project.yml` [src/serena/config/serena_config.py:265-285]().

Sources: [src/serena/config/serena_config.py:211-287](), [src/serena/constants.py:31]()

---

## RegisteredProject and Data Flow

`RegisteredProject` encapsulates a `ProjectConfig` and the corresponding project root path within the global `SerenaConfig` [src/serena/config/serena_config.py:441-504](). It provides lazy instantiation of the concrete `Project` object [src/serena/project.py:62]() when activated by `SerenaAgent` [src/serena/agent.py:51]().

```mermaid
flowchart LR
    Template["project.template.yml"] -->|autogenerate()| Autogen["ProjectConfig.autogenerate()"]
    Autogen -->|writes| YmlFile[".serena/project.yml"]
    YmlFile -->|loaded by| LoadFn["ProjectConfig.load()"]
    LoadFn -->|wraps in| RegProj["RegisteredProject"]
    RegProj -->|instantiates| ProjClass["Project"]
    ProjClass -->|initialized with| ProjConfig["ProjectConfig"]
    ProjConfig -->|controls| LangMgr["LanguageServerManager"]
```

Sources: [src/serena/config/serena_config.py:441-504](), [src/serena/project.py:62-114](), [src/serena/agent.py:51]()

---

# Page: Global Configuration

# Global Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/.gitignore](.serena/.gitignore)
- [docs/02-usage/045_memories.md](docs/02-usage/045_memories.md)
- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/config/serena_paths.py](src/serena/config/serena_paths.py)
- [src/serena/dashboard/dashboard_tray_manager.py](src/serena/dashboard/dashboard_tray_manager.py)
- [src/serena/dashboard/dashboard_viewer.py](src/serena/dashboard/dashboard_viewer.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/memories/memory_manager.py](src/serena/memories/memory_manager.py)
- [src/serena/memories/memory_reference_analysis.py](src/serena/memories/memory_reference_analysis.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [src/serena/util/dataclass.py](src/serena/util/dataclass.py)
- [src/serena/util/yaml.py](src/serena/util/yaml.py)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/serena/test_memories_manager.py](test/serena/test_memories_manager.py)
- [test/serena/util/test_yaml.py](test/serena/util/test_yaml.py)

</details>



## Purpose and Scope

The global configuration system manages Serena's system-wide settings through the `serena_config.yml` file. This configuration defines defaults that apply across all projects, including UI settings, tool selection, language backend and agent interface preferences, logging behavior, registered projects, and trusted project patterns.

For project-specific configuration, see [Project Configuration](4.3). For runtime configuration via contexts and modes, see [Contexts and Modes](4.2). For command-line overrides, see [Command Line Interface](4.5).

Sources: [src/serena/config/serena_config.py:1-47](), [src/serena/resources/serena_config.template.yml:1-110]()

---

## Configuration File Location and SerenaPaths

The global configuration file is stored in the Serena user home directory and managed by `SerenaPaths`.

### SerenaPaths Architecture
Title: "SerenaPathsDirectoryManagement"
```mermaid
graph TB
    EnvVar["SERENA_HOME<br/>environment variable"]
    DefaultPath["~/.serena/<br/>default location"]
    SerenaPaths["SerenaPaths<br/>singleton instance"]
    ConfigFile["serena_config.yml"]
    TemplateFile["serena_config.template.yml<br/>(internal resource)"]
    
    EnvVar -->|"if set"| SerenaPaths
    DefaultPath -->|"if not set"| SerenaPaths
    SerenaPaths -->|"provides path to"| ConfigFile
    TemplateFile -->|"auto-generates if missing"| ConfigFile
    
    SerenaPaths -.->|"also manages"| UserContexts["user_contexts_dir"]
    SerenaPaths -.->|"also manages"| UserModes["user_modes_dir"]
    SerenaPaths -.->|"also manages"| UserPrompts["user_prompt_templates_dir"]
    SerenaPaths -.->|"manages"| GlobalMemories["global_memories_path"]
```
Sources: [src/serena/config/serena_config.py:46](), [src/serena/constants.py:33]()

The configuration file path is determined by the `SERENA_HOME` environment variable. If unset, it defaults to `~/.serena/` (`SERENA_MANAGED_DIR_NAME`).

| Priority | Location Source | Description |
|----------|----------------|-------------|
| 1 | `SERENA_HOME` env var | User-specified root override for Serena home directory |
| 2 | `~/.serena/` | Default user home directory managed by `SerenaPaths` |

Sources: [src/serena/config/serena_config.py:46]()

---

## Configuration Data Model

The `SerenaConfig` dataclass holds all global settings, acting as the central configuration object throughout the agent toolkit.

### Configuration Class Diagram
Title: "SerenaConfigAndDataclasses"
```mermaid
classDiagram
    class SerenaConfig {
        +list~RegisteredProject~ projects
        +bool gui_log_window
        +int log_level
        +bool trace_lsp_communication
        +bool web_dashboard
        +bool web_dashboard_open_on_launch
        +str web_dashboard_interface
        +str web_dashboard_listen_address
        +str jetbrains_plugin_server_address
        +AgentInterface agent_interface
        +LanguageBackend language_backend
        +dict ls_specific_settings
        +list~str~ trusted_project_path_patterns
        +list~str~ ignored_paths
        +from_config_file()* SerenaConfig
        +save() void
        +add_registered_project() void
        +remove_project() void
        +get_registered_project() RegisteredProject
    }
    
    class ToolInclusionDefinition {
        +Sequence~str~ excluded_tools
        +Sequence~str~ included_optional_tools
        +Sequence~str~ fixed_tools
        +is_fixed_tool_set() bool
    }
    
    class ModeSelectionDefinition {
        +Sequence~str~ base_modes
        +Sequence~str~ default_modes
    }
    
    class LanguageBackend {
        <<enumeration>>
        LSP
        JETBRAINS
        +from_str()* LanguageBackend
    }

    class AgentInterface {
        <<enumeration>>
        TOOLS
        REPL
        +from_str()* AgentInterface
        +is_tools() bool
        +is_repl() bool
    }
    
    class RegisteredProject {
        +str project_root
        +ProjectConfig project_config
        +get_project_instance() Project
    }
    
    SerenaConfig --|> ToolInclusionDefinition
    SerenaConfig --|> ModeSelectionDefinition
    SerenaConfig --> LanguageBackend
    SerenaConfig --> AgentInterface
    SerenaConfig --> RegisteredProject
```
Sources: [src/serena/config/serena_config.py:58-167](), [src/serena/config/serena_config.py:410-532]()

---

## Key Configuration Settings Categories

### UI and Monitoring Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `gui_log_window` | `bool` | `False` | Enable GUI log window |
| `web_dashboard` | `bool` | `True` | Enable web dashboard API and app |
| `web_dashboard_open_on_launch` | `bool` | `True` | Auto-open browser or dashboard viewer on launch |
| `web_dashboard_interface` | `str` | `None` | Application mode (`browser`, `app`, `tray_manager`) |
| `web_dashboard_listen_address` | `str` | `"127.0.0.1"` | Dashboard bind address |
| `web_dashboard_trusted_hosts` | `list[str]` | `["127.0.0.1", "localhost"]` | Trusted hosts allowed to access web dashboard |
| `log_level` | `int` | `20` (INFO) | Minimum log level (10=DEBUG, 20=INFO, 30=WARNING, 40=ERROR) |
| `trace_lsp_communication` | `bool` | `False` | Trace protocol messages between Serena and language servers |

Sources: [src/serena/resources/serena_config.template.yml:30-110]()

### Language Backend and Agent Interface Selection

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `language_backend` | `LanguageBackend` | `LSP` | Global language backend: `LSP` (SolidLSP servers) or `JETBRAINS` (IDE plugin) |
| `agent_interface` | `AgentInterface` | `REPL` | Agent interface strategy: `REPL` (programmatic execution via python code) or `TOOLS` (classic MCP tool suite) |
| `jetbrains_plugin_server_address` | `str` | `"127.0.0.1"` | Address for JetBrains plugin server communication |
| `jetbrains_launch_command` | `str` | `None` | Command used to spawn a JetBrains IDE instance on demand |

Sources: [src/serena/resources/serena_config.template.yml:8-22](), [src/serena/config/serena_config.py:137-167]()

### LS-Specific Settings and Trusted Projects

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `ls_specific_settings` | `dict` | `{}` | Global map of language-server-specific initialization options (e.g. pyright, typescript-language-server configurations) |
| `trusted_project_path_patterns` | `list[str]` | `[]` | Glob patterns specifying paths where projects are trusted to execute activation commands and custom LS settings |

Sources: [src/serena/resources/serena_config.template.yml:100-110](), [src/serena/config/serena_config.py:521]()

### Tool, Memory, and Ignore Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `tool_timeout` | `float` | `240` | Default tool execution timeout in seconds |
| `default_max_tool_answer_chars` | `int` | `150000` | Maximum character length for tool answers |
| `read_only_memory_patterns` | `list[str]` | `[]` | Regex patterns matching memories treated as read-only |
| `ignored_memory_patterns` | `list[str]` | `[]` | Regex patterns matching memories excluded from listing/activation |
| `ignored_paths` | `list[str]` | `[]` | Global gitignore-style ignore rules for file scanning |

Sources: [src/serena/config/serena_config.py:523-532]()

---

## Registered Projects Management

The global configuration tracks known projects via the `projects` list containing `RegisteredProject` instances. Each `RegisteredProject` links a `project_root` to its cached `project_config`.

### RegisteredProject Capabilities
- `get_project_instance()`: Instantiates and returns a `Project` object, merging global and project-level settings [src/serena/config/serena_config.py:451-473]().
- `from_project_root()`: Factory helper to inspect a path and create a `RegisteredProject` registration [src/serena/config/serena_config.py:424-449]().

Sources: [src/serena/config/serena_config.py:410-473](), [src/serena/project.py:62-94]()

---

## Configuration Lifecycle and Loading

Configuration loading is handled by `SerenaConfig.from_config_file()`, which checks the user home path, instantiates defaults from `serena_config.template.yml` if missing, and loads the YAML structure while preserving comments.

### Configuration Data Flow
Title: "GlobalConfigurationDataFlow"
```mermaid
sequenceDiagram
    participant CLI as cli.py
    participant SC as SerenaConfig
    participant FS as File System
    participant YAML as yaml.py
    
    CLI->>SC: from_config_file()
    SC->>FS: Check ~/.serena/serena_config.yml
    alt File Missing
        SC->>FS: Copy serena_config.template.yml
    end
    SC->>YAML: load_yaml(path)
    YAML-->>SC: CommentedMap
    SC->>SC: _from_yaml_dict(dict)
    SC-->>CLI: SerenaConfig Instance
    
    Note over SC, FS: On project registration/saving
    CLI->>SC: save()
    SC->>YAML: save_yaml(path, data)
```
Sources: [src/serena/config/serena_config.py:598-680](), [src/serena/util/yaml.py:63-89]()

---

## YAML Handling Utilities

Serena relies on `ruamel.yaml` via utility functions in `src/serena/util/yaml.py` to load and save YAML files while retaining formatting and comments.

### Comment Normalization (`YamlCommentNormalisation`)
- `YamlCommentNormalisation.NONE`: Keeps comments as parsed by ruamel.yaml [src/serena/util/yaml.py:40-44]().
- `YamlCommentNormalisation.LEADING`: Assumes leading comments before keys and associates them properly [src/serena/util/yaml.py:45-49]().
- `YamlCommentNormalisation.LEADING_WITH_CONVERSION_FROM_TRAILING`: Converts trailing comments after values into leading comments for subsequent keys [src/serena/util/yaml.py:50-55]().

Safety features in `load_yaml` catch undefined aliases resulting from unquoted globs starting with `*` (such as `ignored_paths` patterns) and raise descriptive errors [src/serena/util/yaml.py:67-89]().

Sources: [src/serena/util/yaml.py:15-89]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/01-about/050_acknowledgements.md](docs/01-about/050_acknowledgements.md)
- [docs/02-usage/020_running.md](docs/02-usage/020_running.md)
- [docs/02-usage/025_jetbrains_plugin.md](docs/02-usage/025_jetbrains_plugin.md)
- [docs/02-usage/040_workflow.md](docs/02-usage/040_workflow.md)
- [docs/02-usage/999_additional-usage.md](docs/02-usage/999_additional-usage.md)
- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_cli_project_commands.py](test/serena/test_cli_project_commands.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)

</details>



This page documents all CLI commands exposed by Serena's `cli.py` module. It covers how to start the MCP server, initialize configurations, set up clients, download language server dependencies, print system prompts, and manage projects, modes, contexts, global configurations, and memories from the command line.

For information on how to connect the MCP server to specific clients (Claude Code, Codex, Grok, etc.), see page [2.2](). For configuration file formats themselves, see pages [4.3]() and [4.4](). For modes and contexts as runtime concepts, see page [4.2]().

---

## Overview

Serena's CLI is implemented in `src/serena/cli.py` using the [Click](https://click.palletsprojects.com/) library [src/serena/cli.py:1-50](). The entry point is the `serena` command, registered in `pyproject.toml`.

Commands are organized into **groups**, each implemented as a subclass of `AutoRegisteringGroup` [src/serena/cli.py:164-165](). This base class automatically scans its own class attributes for `click.Command` instances and registers them, so commands can be defined as static methods on the class without manual `.add_command()` calls [src/serena/util/cli_util.py:15-38]().

**CLI Command Groups**

| Class | CLI Group | Purpose |
|---|---|---|
| `TopLevelCommands` | `serena` | Root group; holds `start-mcp-server`, `init`, `setup`, `download-ls-dependencies`, etc. [src/serena/cli.py:164-356]() |
| `ProjectCommands` | `serena project` | Project lifecycle: create, index, health-check, ignore path checks [src/serena/cli.py:534-700]() |
| `ModeCommands` | `serena mode` | List, create, edit, and delete user-defined modes [src/serena/cli.py:354-426]() |
| `ContextCommands` | `serena context` | List, create, edit, and delete user-defined contexts [src/serena/cli.py:429-505]() |
| `SerenaConfigCommands` | `serena config` | Open the global `serena_config.yml` for editing [src/serena/cli.py:508-523]() |
| `PromptCommands` | `serena prompts` | List, print system prompts, and override templates [src/serena/cli.py:703-731]() |

Sources: [src/serena/cli.py:164-731](), [src/serena/util/cli_util.py:15-38]()

---

## Command Hierarchy

Title: CLI Command Structure Diagram
```mermaid
graph TD
  serena["serena (TopLevelCommands)"]
  serena --> sms["start-mcp-server"]
  serena --> init["init"]
  serena --> setup["setup"]
  serena --> dls["download-ls-dependencies"]
  serena --> project["project (ProjectCommands)"]
  serena --> mode["mode (ModeCommands)"]
  serena --> context["context (ContextCommands)"]
  serena --> config["config (SerenaConfigCommands)"]
  serena --> prompts["prompts (PromptCommands)"]

  project --> pcreate["project create"]
  project --> pindex["project index"]
  project --> phc["project health-check"]
  project --> pigp["project is_ignored_path"]

  mode --> mlist["mode list"]
  mode --> mcreate["mode create"]
  mode --> medit["mode edit"]
  mode --> mdelete["mode delete"]

  context --> clist["context list"]
  context --> ccreate["context create"]
  context --> cedit["context edit"]
  context --> cdelete["context delete"]

  prompts --> plist["prompts list"]
  prompts --> pps["prompts print-system-prompt"]
  prompts --> pco["prompts create-override"]

  config --> ceditcmd["config edit"]
```

Sources: [src/serena/cli.py:164-731]()

---

## Project Root Detection

The helper function `find_project_root()` is used by `--project-from-cwd` and internally in several commands to locate a project's root directory by walking upward from the current working directory [src/serena/cli.py:71-88]().

**Search logic:**
- It iterates through the current directory and all ancestors [src/serena/cli.py:92-98]().
- A directory is considered a project root if it contains `.serena/project.yml` OR a `.git` entry [src/serena/cli.py:104-106]().
- The nearest boundary wins, which is critical for supporting nested git worktrees without them being "hijacked" by an ancestor's Serena configuration [src/serena/cli.py:100-103]().

Sources: [src/serena/cli.py:71-108]()

---

## Core Top-Level Commands

### `start-mcp-server`
Starts the Serena MCP server. This is the primary command used in client configurations [src/serena/cli.py:212]().

```
serena start-mcp-server [OPTIONS]
```

**Options**
- `--project <PROJECT_TYPE>`: Project to activate at startup (name or path) [src/serena/cli.py:213]()
- `--project-from-cwd`: Auto-detect project from CWD using `find_project_root` [src/serena/cli.py:254]()
- `--context <string>`: Context name or path to a custom context YAML [src/serena/cli.py:216-218]()
- `--mode <string>`: Mode name or path; can be passed multiple times [src/serena/cli.py:219-227]()
- `--language-backend <LSP|JetBrains>`: Override configured language backend [src/serena/cli.py:228-233]()
- `--transport <stdio|sse|streamable-http>`: MCP transport protocol [src/serena/cli.py:234-240]()
- `--host <string>`: Bind address for HTTP/SSE transports [src/serena/cli.py:241-246]()
- `--port <integer>`: Listen port for HTTP/SSE transports [src/serena/cli.py:247]()
- `--enable-web-dashboard`: Override `web_dashboard` in config [src/serena/cli.py:257]()
- `--open-web-dashboard`: Override `web_dashboard_open_on_launch` [src/serena/cli.py:258]()
- `--log-level`: Override log level [src/serena/cli.py:260-264]()

**Start-up Flow**

Title: MCP Server Startup Sequence
```mermaid
sequenceDiagram
  participant CLI as "start_mcp_server (cli.py)"
  participant FPR as "find_project_root()"
  participant SMCPF as "SerenaMCPFactory"
  participant Server as "MCP Server (FastMCP)"

  CLI->>CLI: "Initialize logging (MemoryLogHandler)"
  alt "--project-from-cwd"
    CLI->>FPR: "find_project_root()"
    FPR-->>CLI: "project path or None"
  end
  CLI->>SMCPF: "SerenaMCPFactory(context, project, memory_log_handler)"
  CLI->>SMCPF: "create_mcp_server(host, port, modes, ...)"
  SMCPF-->>CLI: "server instance"
  CLI->>Server: "server.run(transport=transport)"
```

Sources: [src/serena/cli.py:212-356](), [src/serena/util/logging.py:41-41]()

### `init` and `setup`
- **`init`**: Initializes Serena by creating a global configuration file with a specified default language backend (`--language-backend LSP` or `JetBrains`) [src/serena/cli.py:172-185](). It checks for auto-configurable clients using `client_setup_handlers` and suggests setup commands [src/serena/cli.py:187-204]().
- **`setup`**: Automatically configures a specific client using registered handlers in `client_setup_handlers` [src/serena/cli.py:206-230](), delegated to `ClientSetupHandler` subclasses [src/serena/config/client_setup.py:8-50]().

### `download-ls-dependencies`
Downloads dependencies for a specified language server without starting it, via `_download_ls_dependencies()` [src/serena/cli.py:131-147]().

### `prompts print-system-prompt`
Generates and prints the full system prompt for debugging or inspection for a given context and mode [src/serena/cli.py:720-731]().

Sources: [src/serena/cli.py:131-230](), [src/serena/cli.py:720-731](), [src/serena/config/client_setup.py:8-50]()

---

## Subcommand Groups

### `project` Commands
- **`project create`**: Generates a `.serena/project.yml` configuration file using `ProjectConfig.load` with `autogenerate=True` [src/serena/cli.py:534-566](). Supports `--ls`/`--language`, `--name`, and `--index` flags [src/serena/cli.py:537-539]().
- **`project index`**: Pre-populates the symbol cache by spawning language servers and requesting document symbols across source files [src/serena/cli.py:601-609](), [src/serena/cli.py:733-784]().
- **`project health-check`**: Performs a diagnostic check ensuring language servers start and configuration is valid [src/serena/cli.py:787-795]().
- **`project is_ignored_path`**: Checks if a path is ignored by project configuration or gitignore rules [src/serena/cli.py:680-700]().

### `mode`, `context`, `config`, and `prompts` Commands
- **`mode` / `context`**: Subcommands (`list`, `create`, `edit`, `delete`) for managing user-defined custom mode and context YAML definitions [src/serena/cli.py:354-505]().
- **`config edit`**: Opens the global `serena_config.yml` file in the system editor [src/serena/cli.py:508-523]().
- **`prompts list` / `prompts create-override`**: Lists prompt definitions or creates overrides for internal prompt templates [src/serena/cli.py:703-731]().

Sources: [src/serena/cli.py:354-523](), [src/serena/cli.py:534-795]()

---

## Editor Integration (`_open_in_editor`)

All `edit` and `create` commands utilize `_open_in_editor(path)` [src/serena/cli.py:111-129]() to open configuration or prompt files:
1. Checks the `$EDITOR` environment variable [src/serena/cli.py:113-117]().
2. On Windows: calls `os.startfile(path)` with a fallback to `notepad.exe` [src/serena/cli.py:118-122]().
3. On macOS: runs `open path` [src/serena/cli.py:123-124]().
4. On Linux: runs `xdg-open path` [src/serena/cli.py:125-126]().

Sources: [src/serena/cli.py:111-129]()

---

## Internal Class Design

Title: CLI Class Relationships Diagram
```mermaid
classDiagram
  class AutoRegisteringGroup {
    +__init__(name, help)
    +"scans class attrs for click.Command instances"
  }
  class TopLevelCommands {
    +start_mcp_server: click.Command
    +init: click.Command
    +setup: click.Command
    +download_ls_dependencies: click.Command
  }
  class ProjectCommands {
    +create: click.Command
    +index: click.Command
    +health_check: click.Command
    +is_ignored_path: click.Command
  }
  class ModeCommands {
    +list: click.Command
    +create: click.Command
    +edit: click.Command
  }
  class ContextCommands {
    +list: click.Command
    +create: click.Command
    +edit: click.Command
  }
  class PromptCommands {
    +list: click.Command
    +print_system_prompt: click.Command
  }
  
  AutoRegisteringGroup <|-- TopLevelCommands
  AutoRegisteringGroup <|-- ProjectCommands
  AutoRegisteringGroup <|-- ModeCommands
  AutoRegisteringGroup <|-- ContextCommands
  AutoRegisteringGroup <|-- PromptCommands
```

Sources: [src/serena/cli.py:164-731](), [src/serena/util/cli_util.py:15-38]()

---

## Quick Reference

```bash
# Initialize Serena with JetBrains backend
serena init --language-backend JetBrains

# Start MCP server (stdio, default context)
serena start-mcp-server

# Start MCP server with a specific project and context
serena start-mcp-server --project /path/to/project --context claude-code

# Start in HTTP mode on a custom port
serena start-mcp-server --transport streamable-http --port 9121

# Create a new project config in CWD
serena project create --language python --index

# Run project health check
serena project health-check

# Print the system prompt for a specific context
serena prompts print-system-prompt --context ide

# Edit the global config
serena config edit
```

Sources: [src/serena/cli.py:1-850]()

---

# Page: Project System

# Project System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/repl/__init__.py](test/serena/repl/__init__.py)
- [test/serena/repl/api/__init__.py](test/serena/repl/api/__init__.py)
- [test/serena/repl/api/test_cfg_api.py](test/serena/repl/api/test_cfg_api.py)
- [test/serena/repl/api/test_edit_api.py](test/serena/repl/api/test_edit_api.py)
- [test/serena/repl/api/test_fs_api.py](test/serena/repl/api/test_fs_api.py)
- [test/serena/repl/api/test_jetbrains_api.py](test/serena/repl/api/test_jetbrains_api.py)
- [test/serena/repl/api/test_mem_api.py](test/serena/repl/api/test_mem_api.py)
- [test/serena/repl/api/test_shell_api.py](test/serena/repl/api/test_shell_api.py)
- [test/serena/repl/test_repl.py](test/serena/repl/test_repl.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/serena/test_project.py](test/serena/test_project.py)

</details>



This page provides a high-level overview of how Serena manages software projects through the `Project` class (`[src/serena/project.py:62-80]()`). The project system coordinates configuration loading via `ProjectConfig` (`[src/serena/config/serena_config.py:234-237]()`), language backend orchestration via `LanguageServerManager` (`[src/serena/ls_manager.py:76-80]()`), persistent storage via `MemoryManager` (`[src/serena/project.py:86-90]()`), file scanning and ignore pattern resolution (`[src/serena/project.py:115-137]()`), and cross-project queries (`[src/serena/cli.py:1-45]()`). It serves as the core runtime context for all agent operations.

## Project Architecture

The project system bridges high-level agent instructions to concrete file system entities, configurations, and language server backends. The following diagram illustrates how user-facing concepts map directly to underlying code classes and files.

**Diagram: Natural Language Space to Code Entity Space for Projects**
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NLProj["Active Project Context"]
        NLConfig["Project Settings & Ignores"]
        NLMem["Persistent Memories"]
        NLLS["Language Server Integration"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        P["Project [src/serena/project.py:62-80]"]
        PC["ProjectConfig [src/serena/config/serena_config.py:234-237]"]
        MM["MemoryManager [src/serena/project.py:86-90]"]
        LSM["LanguageServerManager [src/serena/ls_manager.py:76-80]"]
        SC["SerenaConfig [src/serena/config/serena_config.py]"]
    end

    NLProj -->|"instantiates"| P
    NLConfig -->|"parses into"| PC
    NLMem -->|"managed by"| MM
    NLLS -->|"orchestrated by"| LSM

    P -->|"owns"| PC
    P -->|"owns"| MM
    P -->|"manages"| LSM
    P -->|"references"| SC
```
Sources: [`src/serena/project.py:62-90](), [`src/serena/config/serena_config.py:234-237](), [`src/serena/ls_manager.py:76-80]()

---

## Project Lifecycle

A project goes through discovery, loading, and runtime activation before the agent can interact with it. Project roots are discovered by searching upward from the current working directory for `.serena/project.yml` or `.git` boundaries using `find_project_root` (`[src/serena/cli.py:71-108]()`). Once identified, `Project.load()` initializes the configuration and directories (`[src/serena/project.py:62-80]()`), while the `SerenaAgent` triggers runtime activation, launching the appropriate language servers via `LanguageServerManager` (`[src/serena/ls_manager.py:105-158]()`).

For details on project loading, trust checks, shutdown procedures, and activation messages, see [Project Lifecycle](#5.1).

Sources: [`src/serena/cli.py:71-108](), [`src/serena/project.py:62-80](), [`src/serena/ls_manager.py:105-158]()

---

## Memory Management

Serena maintains persistent project documentation and LLM context through `MemoryManager` (`[src/serena/project.py:86-90]()`). Memories are stored as Markdown files inside the project's `.serena/memories/` directory (`[src/serena/project.py:86-90]()`), allowing the agent to read, write, and reference documentation across sessions using `mem:<name>` syntax (`[test/serena/repl/api/test_mem_api.py:46-65]()`).

For details on persistent named memories, reference analysis, maintenance prompts, and dashboard integration, see [Memory Management](#5.2).

Sources: [`src/serena/project.py:86-90](), [`test/serena/repl/api/test_mem_api.py:46-65]()

---

## File Operations and Ignore Patterns

File scanning and path validation are handled by combining global configuration rules, project configurations, and nested `.gitignore` files parsed via `GitignoreParser` (`[src/serena/project.py:23-23]()`). To ensure prompt project activation, ignore specs are gathered asynchronously in a background thread `_gather_ignorespec` (`[src/serena/project.py:115-137]()`).

For details on directory scanning, path confinement, atomic writes, and language composition detection, see [File Operations and Ignore Patterns](#5.3).

Sources: [`src/serena/project.py:23-23](), [`src/serena/project.py:115-137]()

---

## Cross-Project Querying

Serena enables agents working within one active repository to query symbols and definitions from other registered or remote projects. This is accomplished via the `ProjectServer` Flask service (`[src/serena/cli.py:1-45]()`) and `QueryProjectTool`, allowing seamless code inspection across separate codebases.

For details on the `ProjectServer` service, `ProjectServerClient`, and REPL external project integration, see [Cross-Project Querying](#5.4).

Sources: [`src/serena/cli.py:1-45]()

---

# Page: Project Lifecycle

# Project Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/repl/__init__.py](test/serena/repl/__init__.py)
- [test/serena/repl/api/__init__.py](test/serena/repl/api/__init__.py)
- [test/serena/repl/api/test_cfg_api.py](test/serena/repl/api/test_cfg_api.py)
- [test/serena/repl/api/test_edit_api.py](test/serena/repl/api/test_edit_api.py)
- [test/serena/repl/api/test_fs_api.py](test/serena/repl/api/test_fs_api.py)
- [test/serena/repl/api/test_jetbrains_api.py](test/serena/repl/api/test_jetbrains_api.py)
- [test/serena/repl/api/test_mem_api.py](test/serena/repl/api/test_mem_api.py)
- [test/serena/repl/api/test_shell_api.py](test/serena/repl/api/test_shell_api.py)
- [test/serena/repl/test_repl.py](test/serena/repl/test_repl.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/serena/test_project.py](test/serena/test_project.py)

</details>



## Purpose and Scope

This document describes the complete lifecycle of a Serena project, from initial creation through trust verification, activation, runtime language and file synchronization via `LanguageServerManager`, through to shutdown. A project in Serena represents a codebase directory with associated configuration, language servers, and metadata. It acts as the central coordinator between the `SerenaAgent`, the `LanguageServerManager`, and the `MemoryManager`.

For details on memory management, see [Memory Management](#5.2). For file operations and ignore patterns, see [File Operations and Ignore Patterns](#5.3).

Sources: [src/serena/project.py:62-114](), [src/serena/agent.py:734-776]()

---

## Project States and Transitions

A Serena project progresses through distinct states during its lifecycle, managed via `Project.load()`, `SerenaAgent.activate_project()`, and `Project.shutdown()`.

Title: Project State Machine and Natural Language Mapping
```mermaid
stateDiagram-v2
    [*] --> Nonexistent
    Nonexistent --> Created: "ProjectConfig.autogenerate()"
    Nonexistent --> Created: "serena project create"
    Created --> Registered: "SerenaConfig.add_project_from_path()"
    Registered --> Loaded: "Project.load()"
    Loaded --> Trusted: "_is_project_trusted()"
    Trusted --> Activated: "SerenaAgent.activate_project()"
    Activated --> Active: "LanguageServerManager.from_languages()"
    Active --> Active: "add_language() / remove_language()"
    Active --> Active: "LanguageServerFileChangeNotifier"
    Active --> ShuttingDown: "Project.shutdown()"
    ShuttingDown --> [*]
    
    note right of Created
        ".serena/project.yml" exists
        on disk
    end note
    
    note right of Trusted
        Validated against
        "trusted_project_path_patterns"
    end note
    
    note right of Active
        "LanguageServerManager" running
        with background file synchronization
    end note
```

Sources: [src/serena/project.py:62-114](), [src/serena/config/serena_config.py](), [src/serena/ls_manager.py:76-183]()

---

## Project Loading (`Project.load()`)

Loading a project creates a `Project` instance from an existing configuration on disk via `Project.load()`.

Title: Project Loading Flow
```mermaid
graph TB
    Load["Project.load(project_root)"]
    Resolve["Resolve to absolute path"]
    Exists["Check path exists"]
    LoadConfig["ProjectConfig.load(path)"]
    ParseYAML["Parse .serena/project.yml"]
    CreateProject["Project.__init__()"]
    InitMemories["Create MemoryManager"]
    SetupIgnore["Setup pathspec for ignored patterns"]
    Return["Return Project instance"]
    
    Load --> Resolve
    Resolve --> Exists
    Exists -->|"Not found"| Error["Raise FileNotFoundError"]
    Exists -->|"Found"| LoadConfig
    LoadConfig --> ParseYAML
    ParseYAML --> CreateProject
    CreateProject --> InitMemories
    CreateProject --> SetupIgnore
    CreateProject --> Return
```

The `Project.__init__` method performs initialization tasks including setting up the `MemoryManager`, line ending resolution, and asynchronous gathering of ignore specs [src/serena/project.py:62-114]().

Sources: [src/serena/project.py:62-114]()

---

## Project Trust Checks and Activation via `SerenaAgent`

Before activating language servers or running any configured `activation_command`, Serena verifies whether the project is trusted according to the global configuration's `trusted_project_path_patterns` [src/serena/resources/serena_config.template.yml:105-110]().

Title: Activation and Trust Verification Sequence
```mermaid
sequenceDiagram
    participant Agent as "SerenaAgent"
    participant Config as "SerenaConfig"
    participant Proj as "Project"
    participant LSMgr as "LanguageServerManager"
    
    Agent->>Config: is_project_trusted(project_root)
    Config-->>Agent: boolean (is_trusted)
    
    alt Project is Trusted
        Agent->>Proj: activate_project()
        Proj->>Proj: Run activation_command (if configured)
        Proj->>LSMgr: Initialize LanguageServerManager
    else Project is Untrusted
        Agent->>Proj: activate_project (restricted trust)
        Note over Proj: Skips activation_command & LS settings
    end
    
    Agent->>Proj: get_activation_message()
    Proj-->>Agent: Project overview string
```

Sources: [src/serena/agent.py:734-776](), [src/serena/project.py:221-254]()

---

## LanguageServerManager Initialization and File-Change Notification

The `LanguageServerManager` orchestrates one or more `SolidLanguageServer` instances for a project, starting them in parallel threads and maintaining document synchronization [src/serena/ls_manager.py:76-183]().

### File-Change Notification

File modifications made externally are synchronized via `LanguageServerFileChangeNotifier`, which polls or watches file events and dispatches `DidChangeWatchedFilesParams` to the active language servers [src/serena/ls_manager.py:96]().

Title: Language Server Code Entity Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        NP["Project Coordination"]
        LSM["Language Server Manager"]
        SF["File Synchronization"]
    end

    subgraph "Code Entity Space"
        P["Project (serena/project.py)"]
        LSMgr["LanguageServerManager (ls_manager.py)"]
        LSFac["LanguageServerFactory (ls_manager.py)"]
        LSNotif["LanguageServerFileChangeNotifier (ls_manager.py)"]
        SLS["SolidLanguageServer (solidlsp)"]
    end

    NP --> P
    LSM --> LSMgr
    LSMgr --> LSFac
    LSMgr --> LSNotif
    LSFac --> SLS
```

Sources: [src/serena/ls_manager.py:76-183](), [src/serena/project.py:221-254]()

---

## Runtime Language Management

Languages can be added or removed dynamically during runtime via the `Project` interface [src/serena/project.py:256-299]().

| Method | Action | Implementation Detail |
|--------|--------|-----------------------|
| `add_language(language)` | Starts a new language server instance and updates configuration | [src/serena/project.py:256-277]() |
| `remove_language(language)` | Stops the corresponding language server and removes it from config | [src/serena/project.py:279-299]() |

Sources: [src/serena/project.py:256-299]()

---

## Project Shutdown

When a project session ends or the agent switches contexts, `Project.shutdown()` ensures all associated subprocesses and language servers are cleanly terminated [src/serena/project.py:301-304]().

Title: Project Shutdown Flow
```mermaid
graph TB
    Shutdown["Project.shutdown()"]
    CheckMgr{"language_server_manager not None?"}
    StopAll["LanguageServerManager.stop_all()"]
    IterServers["Iterate over active SolidLanguageServer instances"]
    StopLS["Call stop() on each server"]
    
    Shutdown --> CheckMgr
    CheckMgr -->|"Yes"| StopAll
    StopAll --> IterServers
    IterServers --> StopLS
    CheckMgr -->|"No"| Done["Complete"]
    StopLS --> Done
```

Sources: [src/serena/project.py:301-304](), [src/serena/ls_manager.py:184-205]()

---

## Activation Message

Upon successful activation, `Project.get_activation_message()` generates a comprehensive summary presented to the agent. This includes:
- Project root path and configured name [src/serena/project.py:161-185]().
- Active language servers and language backend status [src/serena/project.py:161-185]().
- Summary of available project and global memories [src/serena/project.py:161-185]().

Sources: [src/serena/project.py:161-185]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/.gitignore](.serena/.gitignore)
- [.serena/memories/critical_info.md](.serena/memories/critical_info.md)
- [.serena/memories/memory_maintenance.md](.serena/memories/memory_maintenance.md)
- [.serena/memories/project_structure.md](.serena/memories/project_structure.md)
- [.serena/memories/task_completion.md](.serena/memories/task_completion.md)
- [.serena/memories/trusted_projects.md](.serena/memories/trusted_projects.md)
- [docs/02-usage/045_memories.md](docs/02-usage/045_memories.md)
- [src/serena/memories/memory_manager.py](src/serena/memories/memory_manager.py)
- [src/serena/memories/memory_reference_analysis.py](src/serena/memories/memory_reference_analysis.py)
- [src/serena/resources/config/prompt_templates/simple_tool_outputs.yml](src/serena/resources/config/prompt_templates/simple_tool_outputs.yml)
- [src/serena/resources/memory_maintenance.md](src/serena/resources/memory_maintenance.md)
- [src/serena/util/dataclass.py](src/serena/util/dataclass.py)
- [src/serena/util/yaml.py](src/serena/util/yaml.py)
- [test/serena/test_memories_manager.py](test/serena/test_memories_manager.py)
- [test/serena/util/test_yaml.py](test/serena/util/test_yaml.py)

</details>



This page covers Serena's persistent named-memory system for projects: the `MemoryManager` class, its file storage model, `mem:<name>` references and `memory_reference_analysis`, memory maintenance prompts, the memories CLI, and dashboard integration.

---

## Overview and Purpose

Serena provides a persistent, project-scoped and global key-value store for the LLM agent to save and retrieve notes across conversations. Each unit of stored information is called a **memory**. Memories are stored as Markdown files on disk inside the project's `.serena/memories/` directory or a global directory and survive between agent sessions. [src/serena/memories/memory_manager.py:44-49](), [src/serena/config/serena_config.py:111-113]()

The primary use case is **onboarding**: during a first conversation, the agent explores the codebase and writes memories describing its structure. Subsequent conversations can retrieve these memories instead of re-analyzing the code. [src/serena/resources/config/prompt_templates/simple_tool_outputs.yml:5-15]()

Sources: [src/serena/memories/memory_manager.py:44-49](), [src/serena/config/serena_config.py:111-113](), [src/serena/resources/config/prompt_templates/simple_tool_outputs.yml:5-15]()

---

## Storage Layout

Memories are stored as `.md` files. Project-local memories reside under `{project_root}/.serena/memories/`, while global memories are stored in the user's Serena home directory (default `~/.serena/memories/global/`). [src/serena/memories/memory_manager.py:28-31](), [src/serena/memories/memory_manager.py:46-49]()

The memory name maps directly to a path:

| Memory Name | Scope | File Path |
|---|---|---|
| `core` | Project | `.serena/memories/core.md` |
| `modules/frontend` | Project | `.serena/memories/modules/frontend.md` |
| `global/common_patterns` | Global | `~/.serena/memories/global/common_patterns.md` |

Key storage facts:
- The directory is created on first use (`mkdir(parents=True, exist_ok=True)`). [src/serena/memories/memory_manager.py:48-49]()
- All memory files are encoded using `SERENA_FILE_ENCODING` (UTF-8). [src/serena/memories/memory_manager.py:14-14](), [src/serena/memories/memory_manager.py:50-50]()
- If a name is passed with a `.md` suffix or `mem:` prefix, it is sanitized before path resolution. [src/serena/memories/memory_manager.py:77-83]()
- Subdirectories (topics) are created automatically when saving to a nested path. [src/serena/memories/memory_manager.py:48-49]()

Sources: [src/serena/memories/memory_manager.py:14-14](), [src/serena/memories/memory_manager.py:28-50](), [src/serena/memories/memory_manager.py:77-83]()

---

## MemoryManager Class and Path Resolution

`MemoryManager` (defined in `src/serena/memories/memory_manager.py`) is the interface for all memory I/O. It handles both project-specific and global memories. Global memories are identified by the `global` topic prefix. [src/serena/memories/memory_manager.py:28-31](), [src/serena/memories/memory_manager.py:73-75]()

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        InputName[""global/tech_stack""]
    end

    subgraph "CodeEntitySpace"
        Start["MemoryManager.get_memory_file_path(name)"]
        Sanitize["MemoryManager._sanitize_name(name)"]
        CheckGlobal{"MemoryManager._is_global(name)"}
        GlobalPath["SerenaPaths.global_memories_path / name[7:] + '.md'"]
        ProjectPath["self._project_memory_dir / name + '.md'"]
        Return["Return Path object"]
    end

    InputName --> Start
    Start --> Sanitize
    Sanitize --> CheckGlobal
    CheckGlobal -->|Yes| GlobalPath
    CheckGlobal -->|No| ProjectPath
    GlobalPath --> Return
    ProjectPath --> Return
```

Sources: [src/serena/memories/memory_manager.py:28-83]()

### Read-Only and Ignored Memories
Memories can be restricted via regex patterns defined in the configuration. [src/serena/memories/memory_manager.py:36-52]()
- **Read-Only**: Prevents the agent from modifying memories (e.g., `global/.*`). [src/serena/memories/memory_manager.py:54-58]()
- **Ignored**: Completely excludes memories from listing or access via memory tools. These must be accessed via raw file tools like `read_file`. [src/serena/memories/memory_manager.py:60-72]()

Sources: [src/serena/memories/memory_manager.py:36-72]()

---

## Reference Integrity and Analysis

Memories may reference each other using the `mem:` prefix inside backticks (e.g., `` `mem:auth/login` ``). When memories are renamed or deleted, these references can break.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        RefInput[""`mem:foo` in memory content""]
    end

    subgraph "CodeEntitySpace"
        RenameCall["MemoryManager.rename_references_to_memory(content, old_name, new_name)"]
        AddPrefix["MemoryManager._add_reference_prefix(old_name)"]
        RegexMatch["re.search(rf'(?<!{name_char}){re.escape(ref_old)}(?!{name_char})')"]
        Replacer["ContentReplacer or callback replacement"]
        OutputContent["Return (updated_content, replacement_count)"]
    end

    RefInput --> RenameCall
    RenameCall --> AddPrefix
    AddPrefix --> RegexMatch
    RegexMatch --> Replacer
    Replacer --> OutputContent
```

`MemoryReferenceAnalyzer` (located in `src/serena/memories/memory_reference_analysis.py`) scans project memories for referential integrity, detecting stale references and suggesting similar names when a target does not resolve.

Sources: [src/serena/memories/memory_manager.py:126-150](), [src/serena/memories/memory_reference_analysis.py:1-25]()

---

## Memory Maintenance Prompts and Onboarding

Every onboarded project ensures the presence of a maintenance guide via `MemoryManager.ensure_memory_maintenance_memory()`.

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        PromptInstruction[""Read mem:memory_maintenance before writing memories""]
    end

    subgraph "CodeEntitySpace"
        EnsureMethod["MemoryManager.ensure_memory_maintenance_memory()"]
        CheckGlobalPath["get_memory_file_path('global/memory_maintenance')"]
        CheckProjectPath["get_memory_file_path('memory_maintenance')"]
        SeedTemplate["TemplatePath.read_text() -> save_memory()"]
    end

    PromptInstruction --> EnsureMethod
    EnsureMethod --> CheckGlobalPath
    CheckGlobalPath -->|Absent| CheckProjectPath
    CheckProjectPath -->|Absent| SeedTemplate
```

Sources: [src/serena/memories/memory_manager.py:89-125](), [src/serena/resources/memory_maintenance.md:1-33](), [src/serena/resources/config/prompt_templates/simple_tool_outputs.yml:5-15]()

---

## Memories CLI and Dashboard Integration

Memories are exposed via the Serena CLI (`serena memories ...`) and integrated into the web dashboard interface.
- **CLI Commands**: Commands such as `serena memories check` trigger referential integrity checks and report stale references or missing targets. [src/serena/resources/memory_maintenance.md:30-33]()
- **Dashboard Integration**: The `MemoryManager` exposes state to the Flask dashboard (`SerenaDashboardAPI`), allowing users to inspect, read, and edit project memories directly through the monitoring UI. [src/serena/memories/memory_manager.py:28-49]()

Sources: [src/serena/memories/memory_manager.py:28-49](), [src/serena/resources/memory_maintenance.md:30-33]()

---

# Page: File Operations and Ignore Patterns

# File Operations and Ignore Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/070_security.md](docs/02-usage/070_security.md)
- [scripts/profile_search_text.py](scripts/profile_search_text.py)
- [src/serena/util/file_proxy.py](src/serena/util/file_proxy.py)
- [src/serena/util/file_system.py](src/serena/util/file_system.py)
- [src/serena/util/inspection.py](src/serena/util/inspection.py)
- [src/serena/util/text_utils.py](src/serena/util/text_utils.py)
- [src/solidlsp/language_servers/common.py](src/solidlsp/language_servers/common.py)
- [src/solidlsp/language_servers/devsense_php_language_server.py](src/solidlsp/language_servers/devsense_php_language_server.py)
- [src/solidlsp/ls_utils.py](src/solidlsp/ls_utils.py)
- [test/serena/test_code_editor_atomic_writes.py](test/serena/test_code_editor_atomic_writes.py)
- [test/serena/test_path_confinement.py](test/serena/test_path_confinement.py)
- [test/serena/test_text_utils.py](test/serena/test_text_utils.py)
- [test/serena/util/test_file_system.py](test/serena/util/test_file_system.py)
- [test/solidlsp/php/test_devsense_php_language_server.py](test/solidlsp/php/test_devsense_php_language_server.py)
- [test/solidlsp/test_text_coordinates.py](test/solidlsp/test_text_coordinates.py)
- [test/solidlsp/test_text_utils.py](test/solidlsp/test_text_utils.py)
- [test/solidlsp/util/test_ls_utils.py](test/solidlsp/util/test_ls_utils.py)

</details>



This page covers how Serena scans project directories, discovers files, and determines whether paths should be excluded from processing. The core mechanisms live in `src/serena/util/file_system.py` [src/serena/util/file_system.py:1-566](), language composition inspection lives in `src/serena/util/inspection.py` [src/serena/util/inspection.py:1-89](), and these utilities are integrated into the `Project` class in `src/serena/project.py`.

---

## Low-Level File System Utilities and Atomic Writes

### `scan_directory`
[src/serena/util/file_system.py:112-161]()

`scan_directory` is the foundation for all directory traversal. It returns a `ScanResult` named tuple containing `directories` and `files` [src/serena/util/file_system.py:105-110]().

**Signature:**
```python
def scan_directory(
    path: str,
    recursive: bool = False,
    relative_to: str | None = None,
    is_ignored_dir: Callable[[str], bool] | None = None,
    is_ignored_file: Callable[[str], bool] | None = None,
) -> ScanResult:
```

Key behaviors:
- Uses `os.scandir` for efficient file system iteration [src/serena/util/file_system.py:139]().
- If `recursive=True`, it descends into subdirectories not excluded by `is_ignored_dir` [src/serena/util/file_system.py:156-161]().
- Both `is_ignored_dir` and `is_ignored_file` receive absolute paths for evaluation [src/serena/util/file_system.py:123-124]().
- `PermissionError` or relative path conversion errors on any entry are caught and logged as debug messages, skipping the entry [src/serena/util/file_system.py:141-149]().

Sources: [src/serena/util/file_system.py:105-161]()

### Atomic File Writes
[src/serena/util/file_system.py:22-88]()

To prevent file corruption during crashes, out-of-memory kills, or disk-full errors, Serena provides `write_file_atomic`. A plain `open(path, "w")` truncates the file immediately before new content is fully written.

**Mechanism:**
1. Resolves the real path and target directory [src/serena/util/file_system.py:39-40]().
2. Creates a temporary file in the same directory using `tempfile.mkstemp` [src/serena/util/file_system.py:45]().
3. Writes the content and restores the original file permissions (or falls back to umask-masked defaults) [src/serena/util/file_system.py:46-53]().
4. Swaps the temporary file into place via `os.replace` [src/serena/util/file_system.py:54]().
5. Implements a bounded retry wrapper (`_replace_with_retry`) to handle transient `PermissionError` sharing violations on Windows [src/serena/util/file_system.py:73-88]().

**Atomic Write Data Flow:**

Title: "Atomic File Write Pipeline"
```mermaid
flowchart TD
    WFA["write_file_atomic(path, content)"] --> OR["os.path.realpath(path)"]
    OR --> MS["tempfile.mkstemp(dir=target_dir)"]
    MS --> WR["f.write(content)"]
    WR --> CH["os.chmod(tmp_path, existing_mode)"]
    CH --> RWR["_replace_with_retry(tmp_path, path)"]
    RWR --> REP["os.replace(src, dst)"]
    REP -->|Success| DN["Atomic Swap Complete"]
    REP -->|PermissionError on Windows| TS["time.sleep(delay_s)"]
    TS --> RWR
```
Sources: [src/serena/util/file_system.py:22-88]()

---

## Gitignore Handling and Nested Specs

### `GitignoreParser` and `GitignoreSpec`
[src/serena/util/file_system.py:105-182]()

Serena implements a custom parser to handle nested `.gitignore` files, mirroring standard Git behavior across subdirectories.

**Class Relationship Diagram:**

Title: "Gitignore Abstraction Layer"
```mermaid
classDiagram
    class GitignoreParser {
        +repo_root: str
        +ignore_specs: list~GitignoreSpec~
        +__init__(repo_root: str)
        +should_ignore(path: str) bool
    }
    class GitignoreSpec {
        +file_path: str
        +patterns: list~str~
        +pathspec: PathSpec
        +matches(relative_path: str) bool
    }
    GitignoreParser "1" --> "*" GitignoreSpec : "creates"
    GitignoreSpec --> PathSpec : "compiles patterns"
```
Sources: [src/serena/util/file_system.py:105-156]()

#### Discovery and Scoping
The parser performs a top-down traversal starting from the repository root, locating and parsing all `.gitignore` files [src/serena/util/file_system.py:157-182]().
- **Path Matching**: Patterns are compiled into a `pathspec.PathSpec` object using `GitWildMatchPattern` [src/serena/util/file_system.py:113-118]().
- **Nested Rules**: Each `.gitignore` file generates a `GitignoreSpec` scoped to its directory level, ensuring subdirectory rules apply correctly relative to their anchor point.

Sources: [src/serena/util/file_system.py:105-182]()

---

## Project Integration and Path Confinement

### Building the Combined Ignore Spec
The `Project` class combines patterns from multiple sources to create a unified ignore specification (`_gather_ignorespec`) [src/serena/project.py:79-111](). This includes:
1. **Global Ignores**: Defined in `SerenaConfig.ignored_paths` [src/serena/project.py:83]().
2. **Project Ignores**: Defined in `ProjectConfig.ignored_paths` [src/serena/project.py:84]().
3. **Gitignore Support**: Controlled by `ignore_all_files_in_gitignore` in project configurations [src/serena/project.py:92]().

**File Discovery and Ignore Pattern Resolution:**

Title: "File Discovery and Ignore Pattern Resolution"
```mermaid
flowchart TD
    SC["SerenaConfig.ignored_paths\n(Global)"] --> GP["Project._gather_ignorespec()"]
    PC["ProjectConfig.ignored_paths\n(Local)"] --> GP
    GP_Parser["GitignoreParser\n(Nested .gitignore)"] --> GP
    GP --> PS["pathspec.PathSpec\n(GitWildMatchPattern)"]
    PS --> IS["Project.__ignore_spec"]
    IS --> IRP["Project._is_ignored_relative_path()"]
    IRP --> IP["Project.is_ignored_path()"]
    IP --> GSF["Project.gather_source_files()"]
    IP --> SD["scan_directory()"]
    IP --> FT["File Tools\n(ListDirTool, FindFileTool)"]
```
Sources: [src/serena/project.py:79-107](), [src/serena/config/serena_config.py:57-125](), [src/serena/util/file_system.py:130-147]()

---

## Language Composition Detection

### `compute_language_server_support_composition`
[src/serena/util/inspection.py:40-89]()

This utility is used during project initialization and configuration autogeneration to analyze code distribution across a repository.

1. It retrieves all non-ignored files using `find_all_non_ignored_files` [src/serena/util/inspection.py:64]().
2. By default, it considers robust, non-experimental language servers and actual programming languages [src/serena/util/inspection.py:56-62]().
3. It fetches each language server's source filename matcher (`get_source_fn_matcher()`) to count matching files in a single pass [src/serena/util/inspection.py:69-83]().
4. Percentages are computed relative to recognized source files only (excluding markdown, images, and lock files) to prevent non-code files from diluting language statistics [src/serena/util/inspection.py:46-54, 88-89]().

Sources: [src/serena/util/inspection.py:40-89]()

---

# Page: Cross-Project Querying

# Cross-Project Querying

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serena/project_server.py](src/serena/project_server.py)
- [src/serena/repl/api/ext_api.py](src/serena/repl/api/ext_api.py)
- [src/serena/repl/external_project.py](src/serena/repl/external_project.py)
- [src/serena/tools/query_project_tools.py](src/serena/tools/query_project_tools.py)
- [test/serena/test_external_projects.py](test/serena/test_external_projects.py)
- [test/serena/test_project_server.py](test/serena/test_project_server.py)

</details>



Serena provides a specialized infrastructure for querying code entities, symbols, and files from projects that are not currently active in the agent's primary session. This capability is essential for multi-repo architectures where an agent needs to reference external definitions, understand cross-project dependencies, or locate similar implementation patterns in other registered repositories.

## Architecture and Data Flow

Cross-project querying is facilitated by the `ProjectServer` [src/serena/project_server.py:52-62](), a lightweight Flask service that allows the agent to execute read-only tools and REPL facade methods within the context of any registered project.

The system distinguishes between two primary backends for cross-project symbol retrieval:
1.  **LSP (Language Server Protocol):** Requires a running `ProjectServer` instance to manage on-demand loading of language servers for the target project [src/serena/tools/query_project_tools.py:70-78]().
2.  **JetBrains:** Communicates directly with open IDE instances via the `JetBrainsPluginClientManager`, bypassing the need for a separate `ProjectServer` [src/serena/tools/query_project_tools.py:25-29]().

### Data Flow: Querying via ProjectServer (LSP)

The following diagram illustrates the flow when an agent queries a non-active project using the LSP backend.

**Diagram: Cross-Project Tool Execution Flow**
```mermaid
sequenceDiagram
    participant A as "SerenaAgent"
    participant QT as "QueryProjectTool"
    participant PSC as "ProjectServerClient"
    participant PS as "ProjectServer (Flask)"
    participant P as "Project (Target)"
    participant LSM as "LanguageServerManager"

    A->>QT: "apply(project_name, tool_name, params)"
    QT->>PSC: "query_project(project_name, tool_name, params)"
    PSC->>PS: "POST /query_project"
    PS->>PS: "_get_project(project_name)"
    Note over PS, P: "Loads Project instance via registered_project.get_project_instance"
    PS->>P: "create_language_server_manager()"
    PS->>P: "active_project_context()"
    PS->>A: "get_tool_by_name(tool_name)"
    PS->>LSM: "Request Symbol Info"
    LSM-->>PS: "Symbol Results"
    PS-->>PSC: "JSON Result String"
    PSC-->>QT: "Result"
    QT-->>A: "Result"
```
Sources: [src/serena/project_server.py:132-164](), [src/serena/project_server.py:115-118](), [src/serena/tools/query_project_tools.py:47-61]()

---

## The ProjectServer

The `ProjectServer` is a dedicated service that exposes a `SerenaAgent`'s querying capabilities via an HTTP interface [src/serena/project_server.py:52-62]().

### Key Components
*   **`ProjectServer` Class:** Initializes a `SerenaAgent` with default options and forces the `LanguageBackend.LSP` [src/serena/project_server.py:66-79]().
*   **Project Caching & Concurrency:** Loaded projects are stored in `_loaded_projects_by_root` and protected by fine-grained per-project load locks (`_project_load_locks_by_root`) to prevent redundant cold loads while allowing concurrent loading of different projects [src/serena/project_server.py:80-83](), [src/serena/project_server.py:141-164]().
*   **Authentication:** Every request must pass authentication via the `Authorization` header carrying a shared `Bearer` secret verified securely using `secrets.compare_digest` [src/serena/project_server.py:103-110]().
*   **`ProjectServerClient`:** A utility used by tools and REPL external execution handlers to communicate with the server, performing authentication and executing remote queries or facade method calls [src/serena/project_server.py:6-6](), [src/serena/repl/external_project.py:63-67]().

### REST Endpoints
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/heartbeat` | GET | Returns `{"status": "alive"}` to verify server health [src/serena/project_server.py:111-113](). |
| `/query_project` | POST | Accepts a `QueryProjectRequest` containing `project_name`, `tool_name`, and `tool_params_json` [src/serena/project_server.py:28-37](), [src/serena/project_server.py:115-118](). |
| `/call_facade_method` | POST | Executes a REPL facade method in the context of a target project and returns a pickled result stream [src/serena/project_server.py:39-50](), [src/serena/project_server.py:120-131](). |

Sources: [src/serena/project_server.py:52-131]()

---

## Cross-Project Tools

Two primary tools are exposed for cross-project inspection [src/serena/tools/query_project_tools.py:10-78]().

### ListQueryableProjectsTool
This tool allows the agent to discover which projects are available for querying [src/serena/tools/query_project_tools.py:10-13]().
*   **LSP Backend:** Returns all projects registered in `serena_config` [src/serena/tools/query_project_tools.py:31-32]().
*   **JetBrains Backend:** Only returns projects that currently have an active IDE instance connected via the plugin, matched using `JetBrainsPluginClientManager().match_clients()` [src/serena/tools/query_project_tools.py:25-29]().

### QueryProjectTool
This tool executes a specific read-only tool in the context of a target project [src/serena/tools/query_project_tools.py:41-45]().
*   **Validation:** It strictly enforces that the requested tool is read-only via `tool.is_readonly()` [src/serena/tools/query_project_tools.py:56-58]().
*   **Execution Logic:** 
    *   If using LSP and the tool is symbolic (e.g., `find_symbol`), it routes the request through `ProjectServerClient` [src/serena/tools/query_project_tools.py:59-61]().
    *   If using JetBrains or if the tool is non-symbolic, it instantiates the project locally via `registered_project.get_project_instance` and uses `active_project_context` to execute the tool [src/serena/tools/query_project_tools.py:62-68]().

Sources: [src/serena/tools/query_project_tools.py:10-78]()

---

## REPL Integration: `ext` API and External Projects

Cross-project querying is also deeply integrated into the REPL interface via the `ext` API (`ExternalProjectsApi`) [src/serena/repl/api/ext_api.py:60-115]() and `ExternalProjectExecution` [src/serena/repl/external_project.py:15-67]().

### Key REPL Components
*   **`ExternalProjectsApi` (`s.ext`):** Exposes facade methods such as `list_projects`, `read_project_context`, and `project_context` [src/serena/repl/api/ext_api.py:60-115]().
*   **`ExternalProjectContextManager`:** A context manager (used in `with s.ext.read_project_context("project_name"):`) that temporarily switches active project context and registers an `ExternalProjectExecution` handler on the REPL entrypoint [src/serena/repl/api/ext_api.py:20-58]().
*   **`ExternalProjectExecution`:** Determines whether facade method calls must be routed remotely to the `ProjectServer` (via `ProjectServerClient`) or executed locally [src/serena/repl/external_project.py:15-67](). Methods requiring language server operations or edits (when using LSP) are automatically dispatched remotely [src/serena/repl/external_project.py:33-42]().

Sources: [src/serena/repl/api/ext_api.py:20-115](), [src/serena/repl/external_project.py:15-67]()

---

## JetBrains Backend Differences

When operating under the JetBrains language backend rather than LSP:
*   `ProjectServer` is not required for symbolic queries because IDE instances manage their own symbol indices.
*   `ListQueryableProjectsTool` and `ExternalProjectsApi.list_projects` filter registered projects by active JetBrains IDE connections via `JetBrainsPluginClientManager` [src/serena/tools/query_project_tools.py:25-29](), [src/serena/repl/api/ext_api.py:73-77]().
*   `QueryProjectTool` executes locally using `active_project_context` rather than contacting a `ProjectServer` [src/serena/tools/query_project_tools.py:62-68]().

Sources: [src/serena/tools/query_project_tools.py:25-32](), [src/serena/repl/api/ext_api.py:73-79]()

---

## Natural Language to Code Entity Mapping

The following diagram bridges the agent's intent (Natural Language Space) to the specific code entities that handle cross-project logic (Code Entity Space).

**Diagram: Cross-Project Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'What projects can I see?'"]
        NL2["'Find symbol X in project Y'"]
        NL3["'Start the project background service'"]
        NL4["'Query external project in REPL context'"]
    end

    subgraph "Code Entity Space"
        CE1["ListQueryableProjectsTool.apply()"]
        CE2["QueryProjectTool.apply()"]
        CE3["ProjectServer.run()"]
        CE4["ProjectServerClient.query_project()"]
        CE5["SerenaAgent.active_project_context()"]
        CE6["RegisteredProject.get_project_instance()"]
        CE7["ExternalProjectsApi.read_project_context()"]
        CE8["ExternalProjectExecution.call_remotely()"]
    end

    NL1 --> CE1
    NL2 --> CE2
    CE2 --> CE4
    CE4 -- "HTTP POST /query_project" --> CE3
    CE3 --> CE5
    CE3 --> CE6
    NL3 -- "CLI: start-project-server" --> CE3
    NL4 --> CE7
    CE7 --> CE8
    CE8 -- "HTTP POST /call_facade_method" --> CE3
```
Sources: [src/serena/tools/query_project_tools.py:10-38](), [src/serena/tools/query_project_tools.py:41-69](), [src/serena/project_server.py:64-131](), [src/serena/repl/api/ext_api.py:83-115](), [src/serena/repl/external_project.py:53-67]()

---

## CLI Usage and Lifecycle

To enable cross-project querying for agents using the LSP backend, the project server must be started. This is typically done via the `serena` CLI entry point.

```bash
# Start the project server on the default port (24283)
serena start-project-server
```

When the server is running, the agent can use `QueryProjectTool` or the REPL `ext` API to interact with any registered project defined in `SerenaConfig` [src/serena/project_server.py:64-78](), [src/serena/tools/query_project_tools.py:47-61](), [src/serena/repl/api/ext_api.py:60-115]().

Sources: [src/serena/project_server.py:64-78](), [src/serena/tools/query_project_tools.py:47-61](), [src/serena/repl/api/ext_api.py:60-115]()

---

# Page: Language Server Integration

# Language Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/01-about/020_programming-languages.md](docs/01-about/020_programming-languages.md)
- [src/serena/jetbrains/jetbrains_backend.py](src/serena/jetbrains/jetbrains_backend.py)
- [src/serena/jetbrains/launch_coordinator.py](src/serena/jetbrains/launch_coordinator.py)
- [src/serena/language_backend.py](src/serena/language_backend.py)
- [src/serena/lsp/lsp_backend.py](src/serena/lsp/lsp_backend.py)
- [src/serena/olb/olb_jvm_backend.py](src/serena/olb/olb_jvm_backend.py)
- [src/solidlsp/ls.py](src/solidlsp/ls.py)
- [src/solidlsp/ls_config.py](src/solidlsp/ls_config.py)
- [src/solidlsp/ls_types.py](src/solidlsp/ls_types.py)
- [src/solidlsp/lsp_protocol_handler/lsp_constants.py](src/solidlsp/lsp_protocol_handler/lsp_constants.py)
- [src/solidlsp/util/cache.py](src/solidlsp/util/cache.py)
- [src/solidlsp/util/pickle_util.py](src/solidlsp/util/pickle_util.py)
- [test/conftest.py](test/conftest.py)

</details>



This page provides an overview of how Serena integrates with language servers to enable semantic, symbol-level code understanding and editing across 40+ programming languages. It describes the language backend abstraction (`LSP`, `JetBrains`, `OLB JVM`), the architecture of the `solidlsp` library, and how language-agnostic semantic understanding is achieved.

For deep technical details, refer to the child pages:
- [SolidLanguageServer Framework](#6.1) — `SolidLanguageServer` base class, factory creation, configuration, and request methods.
- [Language Server Manager](#6.2) — `LanguageServerManager` and `LanguageServerFactory` for multi-server orchestration.
- [Language Server Implementations](#6.3) — Survey of concrete implementations across JVM, Web, .NET, Systems, and Functional ecosystems.
- [Runtime Dependencies](#6.4) — `DependencyProvider` pattern, binary downloads, archive extraction, and verification.
- [Caching and File Buffers](#6.5) — Document symbol caching and `LSPFileBuffer` content tracking.
- [Symbol Abstraction](#6.6) — `UnifiedSymbolInformation`, symbol hierarchy, name paths, and retrieval.
- [Code Editor Operations](#6.7) — `CodeEditor` abstraction, refactoring edits, and atomic writes.
- [JetBrains Integration](#6.8) — `JetBrainsPluginClient`, launch coordinator, and IDE backend selection.
- [LSP Protocol Handler](#6.9) — Low-level JSON-RPC I/O, `LanguageServerProcess`, and process cleanup.

Sources: [README.md:17-25](), [docs/01-about/020_programming-languages.md:1-16](), [src/solidlsp/ls.py:9-16]()

---

## Purpose and Scope

Serena's tool system exposes IDE-like capabilities—finding symbols, resolving references, navigating definitions, renaming, and editing—to an LLM agent. These operations require deep semantic analysis of source code, which is handled by pluggable language backends [README.md:17-25](), [src/serena/language_backend.py:22-36]().

| Backend | Implementation Class / Module | Role |
|---|---|---|
| **LSP** | `LSPLanguageBackend` / `solidlsp` | Free/open-source abstraction over 40+ language servers via LSP [README.md:99-113](), [src/serena/language_backend.py:155-158]() |
| **JetBrains** | `JetBrainsLanguageBackend` | Delegates code analysis to a running JetBrains IDE plugin via HTTP [README.md:101-105](), [src/serena/language_backend.py:159-162]() |
| **OLB JVM** | `OraiosJVMLanguageBackend` | Oraios Language Backend drop-in replacement for JVM languages [src/serena/olb/olb_jvm_backend.py:22-38]() |

Sources: [README.md:97-113](), [src/serena/language_backend.py:133-166](), [src/serena/olb/olb_jvm_backend.py:22-38]()

---

## Language Backend Abstraction

The `LanguageBackend` base class [src/serena/language_backend.py:22-36]() unifies how Serena interacts with analysis engines, decoupling the agent's symbolic tools from whether an external language server process or an IDE plugin processes the request.

**Diagram: Language Backend Abstraction Bridging Spaces**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SerenaAgent["SerenaAgent"] --> SymbolTools["SymbolTools"]
        SymbolTools --> ToolRegistry["ToolRegistry"]
    end

    subgraph "CodeEntitySpace"
        ToolRegistry --> LanguageBackend["LanguageBackend"]
        LanguageBackend --> LSPLanguageBackend["LSPLanguageBackend"]
        LanguageBackend --> JetBrainsLanguageBackend["JetBrainsLanguageBackend"]
        LanguageBackend --> OraiosJVMLanguageBackend["OraiosJVMLanguageBackend"]
        
        LSPLanguageBackend --> LanguageServerManager["LanguageServerManager"]
        JetBrainsLanguageBackend --> JetBrainsPluginClient["JetBrainsPluginClient"]
        OraiosJVMLanguageBackend --> OraiosCLI["olb-cli"]
    end
```

Sources: [src/serena/language_backend.py:22-132](), [src/serena/olb/olb_jvm_backend.py:22-58](), [src/serena/jetbrains/jetbrains_backend.py:24-70]()

---

## The solidlsp Library Overview

`solidlsp` is a synchronous LSP client library located at `src/solidlsp/`. It manages subprocess lifecycles, translates JSON-RPC messages, tracks file buffers in memory, and caches document symbols [src/solidlsp/ls.py:10-64]().

Key components include:
- `SolidLanguageServer` [src/solidlsp/ls.py:9-16](): Abstract base class for concrete language server integrations.
- `LanguageServerManager` [src/solidlsp/ls.py:9-16](): Coordinates multiple language servers per project.
- `LanguageServerDependencyProvider` [src/solidlsp/dependency_provider.py:20-50](): Manages automatic downloading and checksum verification of binaries.
- `LanguageServerProcess` [src/solidlsp/ls_process.py:36-36](): Handles low-level stdin/stdout JSON-RPC messaging.

Sources: [src/solidlsp/ls.py:9-64](), [src/solidlsp/ls_config.py:95-120]()

---

## Core Architecture and Subsystems

**Diagram: solidlsp Subsystem Architecture**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["SerenaAgent"] --> EditorOps["LanguageServerCodeEditor"]
        Agent --> SymbolRetriever["LanguageServerSymbolRetriever"]
    end

    subgraph "CodeEntitySpace"
        EditorOps --> SLS["SolidLanguageServer"]
        SymbolRetriever --> SLS
        SLS --> FileBuffer["LSPFileBuffer"]
        SLS --> Cache["load_cache / save_cache"]
        SLS --> Process["LanguageServerProcess"]
        Process --> Stdio["stdio JSON-RPC"]
    end
```

Sources: [src/solidlsp/ls.py:95-172](), [src/solidlsp/util/cache.py:13-30]()

---

## Summary of Child Pages

For detailed specifications on each sub-topic, consult the corresponding child pages:
- **6.1 SolidLanguageServer Framework**: [SolidLanguageServer Framework](#6.1)
- **6.2 Language Server Manager**: [Language Server Manager](#6.2)
- **6.3 Language Server Implementations**: [Language Server Implementations](#6.3)
- **6.4 Runtime Dependencies**: [Runtime Dependencies](#6.4)
- **6.5 Caching and File Buffers**: [Caching and File Buffers](#6.5)
- **6.6 Symbol Abstraction**: [Symbol Abstraction](#6.6)
- **6.7 Code Editor Operations**: [Code Editor Operations](#6.7)
- **6.8 JetBrains Integration**: [JetBrains Integration](#6.8)
- **6.9 LSP Protocol Handler**: [LSP Protocol Handler](#6.9)

Sources: [README.md:17-25](), [src/solidlsp/ls.py:9-64]()

---

# Page: SolidLanguageServer Framework

# SolidLanguageServer Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/01-about/020_programming-languages.md](docs/01-about/020_programming-languages.md)
- [src/solidlsp/initialize_params.py](src/solidlsp/initialize_params.py)
- [src/solidlsp/ls.py](src/solidlsp/ls.py)
- [src/solidlsp/ls_config.py](src/solidlsp/ls_config.py)
- [src/solidlsp/ls_types.py](src/solidlsp/ls_types.py)
- [src/solidlsp/lsp_protocol_handler/lsp_constants.py](src/solidlsp/lsp_protocol_handler/lsp_constants.py)
- [src/solidlsp/settings.py](src/solidlsp/settings.py)
- [src/solidlsp/util/cache.py](src/solidlsp/util/cache.py)
- [src/solidlsp/util/pickle_util.py](src/solidlsp/util/pickle_util.py)
- [test/conftest.py](test/conftest.py)
- [test/solidlsp/test_dart_root_uri.py](test/solidlsp/test_dart_root_uri.py)
- [test/solidlsp/test_initialize_params_root_uri.py](test/solidlsp/test_initialize_params_root_uri.py)

</details>



**Purpose**: This document covers the `SolidLanguageServer` abstract base class and the framework for integrating Language Server Protocol (LSP) implementations into Serena. This includes factory creation, configuration via `LanguageServerConfig`, `LanguageServerId`, and `LanguageServerRegistry`, the `start_server` lifecycle, settings (`SolidLSPSettings`), initialize parameters (`DefaultInitializeParamsBuilder`), and the core LSP request methods it exposes.

**Scope**: This page focuses on the framework layer that abstracts LSP communication. For information about managing multiple language servers simultaneously, see [Language Server Manager](6.2). For specific language server implementations, see [Language Server Implementations](6.3). For runtime dependency installation, see [Runtime Dependencies](6.4).

---

## Architecture Overview

The `SolidLanguageServer` framework provides a unified object-oriented interface for interacting with diverse language servers while handling the complexities of LSP JSON-RPC communication, subprocess management, and symbol caching.

### Class Hierarchy and Code Entities

```mermaid
classDiagram
    direction TB
    class SolidLanguageServer {
        <<abstract>>
        +server: LanguageServerInterface
        +repository_root_path: str
        +config: LanguageServerConfig
        +open_file_buffers: dict
        +create(config, root_path, solidlsp_settings)$ SolidLanguageServer
        +start_server_context() Iterator
        +open_file(path) Iterator[LSPFileBuffer]
        +request_definition(path, line, col) list
        +request_references(path, line, col) list
        +request_document_symbols(path) DocumentSymbols
        +request_rename(path, line, col, new_name) list
        -_start_server()*
    }
    
    class LanguageServerConfig {
        +ls_id: LanguageServerId
        +ignored_paths: list[str]
        +workspace_folders: list[str]
        +get_absolute_workspace_folders(root_path)
    }

    class SolidLSPSettings {
        +solidlsp_dir: str
        +project_data_path: str
        +ls_specific_settings: dict
        +ls_resources_dir: str
    }

    class DefaultInitializeParamsBuilder {
        +build() InitializeParams
        +_apply_updates()
    }
    
    class StdioLanguageServer {
        +send: LanguageServerRequest
        +notify: LspNotification
        +process: Popen
        +start()
        +stop()
    }
    
    SolidLanguageServer --> LanguageServerConfig : "uses"
    SolidLanguageServer --> SolidLSPSettings : "configured by"
    SolidLanguageServer --> DefaultInitializeParamsBuilder : "builds params via"
    SolidLanguageServer *-- StdioLanguageServer : "wraps process"
```

*Sources*: `[src/solidlsp/ls.py:327-433]`, `[src/solidlsp/ls_config.py:26-186]`, `[src/solidlsp/settings.py:25-57]`, `[src/solidlsp/initialize_params.py:42-85]`

---

## Configuration & Factory Creation

Language server instances are instantiated via a robust configuration pipeline involving `LanguageServerId`, `LanguageServerConfig`, `SolidLSPSettings`, and the factory method `SolidLanguageServer.create()`.

### LanguageServerId and LanguageServerConfig

* **`LanguageServerId`**: An enumeration defining all directly supported language servers within the SolidLSP ecosystem (e.g., `LanguageServerId.PYTHON`, `LanguageServerId.CSHARP`, `LanguageServerId.JAVA`) `[src/solidlsp/ls_config.py:120-186]`.
* **`LanguageServerConfig`**: A configuration dataclass specifying instance-specific settings such as `ls_id`, `ignored_paths`, `workspace_folders`, `additional_workspace_folders`, and `trace_lsp_communication` `[test/conftest.py:123-129]`.

### Global and Project Settings: SolidLSPSettings

`SolidLSPSettings` governs storage directories and language-server-specific overrides across the framework `[src/solidlsp/settings.py:25-57]`:
* `solidlsp_dir`: Defaults to `~/.solidlsp` for global metadata and downloaded language server resources `[src/solidlsp/settings.py:32]`.
* `project_data_path`: Absolute path for project-local caches and data `[src/solidlsp/settings.py:36]`.
* `ls_specific_settings`: A dictionary mapping language server identifiers or string keys to custom settings dictionaries `[src/solidlsp/settings.py:42-48]`.

### Factory Method: SolidLanguageServer.create

The static factory method `SolidLanguageServer.create()` dynamically resolves the concrete language server subclass corresponding to the given `LanguageServerConfig.ls_id`, instantiates it with the repository root path and settings, and returns the appropriate `SolidLanguageServer` instance `[src/solidlsp/ls.py:400-433]`.

*Sources*: `[src/solidlsp/ls.py:400-433]`, `[src/solidlsp/ls_config.py:120-186]`, `[src/solidlsp/settings.py:25-57]`, `[test/conftest.py:123-140]`

---

## Server Lifecycle & Initialization

The lifecycle of a language server spans dependency resolution, subprocess spawning, initialization handshake, active operations, and orderly shutdown.

### Lifecycle Sequence

```mermaid
sequenceDiagram
    participant TestOrAgent as "Caller (Agent / Test)"
    participant SLS as "SolidLanguageServer"
    participant InitBuilder as "DefaultInitializeParamsBuilder"
    participant Proc as "StdioLanguageServer"
    
    TestOrAgent->>SLS: start_server_context()
    SLS->>SLS: _start_server()
    SLS->>Proc: start subprocess
    SLS->>InitBuilder: build()
    InitBuilder-->>SLS: InitializeParams
    SLS->>Proc: send_request("initialize", params)
    Proc-->>SLS: InitializeResult (capabilities)
    SLS->>Proc: notify("initialized", {})
    SLS-->>TestOrAgent: yield (Server Active)
    Note over TestOrAgent,SLS: LSP Requests & File Operations
    TestOrAgent->>SLS: context exit / shutdown()
    SLS->>Proc: send_request("shutdown")
    SLS->>Proc: notify("exit")
    SLS->>Proc: stop()
```

*Sources*: `[src/solidlsp/ls.py:438-671]`, `[src/solidlsp/initialize_params.py:37-85]`

### Initialize Parameters Construction

`DefaultInitializeParamsBuilder` constructs the standard `InitializeParams` dictionary transmitted during the `initialize` handshake `[src/solidlsp/initialize_params.py:42-85]`:
* Sets `processId` to `os.getpid()` and `clientInfo.name` to `"Serena"` `[src/solidlsp/initialize_params.py:57-58]`.
* Configures `rootPath` and `rootUri` using the repository root path (with an option to send `null` if required by specific servers to prevent unbounded indexing) `[src/solidlsp/initialize_params.py:64-72]`.
* Populates `workspaceFolders` from `LanguageServerConfig.get_absolute_workspace_folders()` and additional workspace paths `[src/solidlsp/initialize_params.py:74-84]`.
* Merges any custom `initializationOptions` provided via `SolidLSPSettings` `[src/solidlsp/initialize_params.py:86-97]`.

*Sources*: `[src/solidlsp/ls.py:438-551]`, `[src/solidlsp/initialize_params.py:42-97]`

---

## File Buffer and Document Tracking

To manage open files and synchronize state with the running language server, `SolidLanguageServer` maintains reference-counted `LSPFileBuffer` instances in `open_file_buffers` `[src/solidlsp/ls.py:95-171]`.

### LSPFileBuffer Responsibilities
* **Reference Counting**: Tracks how many callers have opened a given file path `[src/solidlsp/ls.py:107]`.
* **LSP Notification Sync**: Automatically sends `textDocument/didOpen` upon initial open and `textDocument/didChange` if disk modification times (`st_mtime`) change between accesses `[src/solidlsp/ls.py:126-167]`.
* **Teardown**: Sends `textDocument/didClose` when the reference count drops to zero and the context manager exits `[src/solidlsp/ls.py:169-178]`.

*Sources*: `[src/solidlsp/ls.py:95-178]`, `[src/solidlsp/ls.py:763-780]`

---

## LSP Request Methods

`SolidLanguageServer` exposes high-level Python methods that wrap low-level JSON-RPC LSP requests, returning unified data structures.

### Key Request APIs
* **Definitions**: `request_definition(path, line, col)` sends a `textDocument/definition` request and resolves target code locations `[src/solidlsp/ls.py:848-897]`.
* **References**: `request_references(path, line, col)` executes `textDocument/references`, filtering and returning `ReferenceInSymbol` containers `[src/solidlsp/ls.py:899-965]`.
* **Document Symbols**: `request_document_symbols(path)` fetches document symbols for a file, leveraging persistent caching (`load_cache` / `save_cache`) `[src/solidlsp/ls.py:1331-1431]`.
* **Symbol Renaming**: `request_rename(path, line, col, new_name)` triggers `textDocument/rename` to perform workspace-wide refactoring edits `[src/solidlsp/ls.py:1146-1175]`.

*Sources*: `[src/solidlsp/ls.py:848-1175]`, `[src/solidlsp/ls.py:1331-1431]`

---

# Page: Language Server Manager

# Language Server Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/solidlsp/test_file_buffer_reopen_version.py](test/solidlsp/test_file_buffer_reopen_version.py)

</details>



## Purpose and Scope

The `LanguageServerManager` provides lifecycle management for one or more language server instances within a project. It handles parallel initialization via `LanguageServerFactory`, automatic selection of the appropriate language server based on file type and ignore patterns, self-healing restarts when processes crash, and dynamic file synchronization via `LanguageServerFileChangeNotifier`. This system enables Serena to support multi-language projects efficiently by routing requests to the correct language-specific backend. [src/serena/ls_manager.py:76-97](), [src/serena/ls_manager.py:105-157]()

For information about the underlying language server abstraction and protocol handling, see **6.1 SolidLanguageServer Framework**. For information about code editor operations using language servers, see **6.7 Code Editor Operations**.

Sources: [src/serena/ls_manager.py:29-97](), [src/serena/ls_manager.py:105-157]()

---

## System Architecture

The `LanguageServerManager` operates as an intermediary layer between the `Project` class and individual `SolidLanguageServer` instances. It abstracts away the complexity of managing multiple servers for different programming languages. [src/serena/ls_manager.py:76-97]()

**Diagram: System Architecture Bridge (Natural Language Space to Code Entity Space)**

```mermaid
graph TB
    subgraph "Natural Language Space"
        ProjectSystem["Project System"]
        ServerManager["Multi-Server Manager"]
        FileWatcher["File Change Notifier"]
    end

    subgraph "Code Entity Space"
        Project["Project<br/>(src/serena/project.py)"]
        LSManager["LanguageServerManager<br/>(src/serena/ls_manager.py)"]
        LSFactory["LanguageServerFactory<br/>(src/serena/ls_manager.py)"]
        LSNotifier["LanguageServerFileChangeNotifier<br/>(src/serena/ls_manager.py)"]
        SolidLS["SolidLanguageServer<br/>(solidlsp/ls.py)"]
    end

    ProjectSystem --> Project
    ServerManager --> LSManager
    FileWatcher --> LSNotifier

    Project -->|"instantiates"| LSManager
    LSManager -->|"uses"| LSFactory
    LSManager -->|"initializes"| LSNotifier
    LSFactory -->|"creates"| SolidLS
    LSNotifier -->|"notifies"| SolidLS
```

Sources: [src/serena/project.py:20](), [src/serena/ls_manager.py:29-97]()

---

## LanguageServerFactory

The `LanguageServerFactory` class encapsulates the configuration and creation logic for language server instances. It stores common parameters that apply to all language servers in a project. [src/serena/ls_manager.py:29-51]()

### Factory Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `project_root` | `str` | Absolute path to the project root directory [src/serena/ls_manager.py:42]() |
| `project_config` | `ProjectConfig` | The project configuration object [src/serena/ls_manager.py:43]() |
| `project_data_path` | `str` | Path to the project's `.serena` data directory [src/serena/ls_manager.py:44]() |
| `encoding` | `str` | File encoding (e.g., `"utf-8"`) [src/serena/ls_manager.py:45]() |
| `ignored_patterns` | `list[str]` | Patterns for files to ignore [src/serena/ls_manager.py:46]() |
| `ls_timeout` | `float \| None` | Timeout in seconds for LSP requests [src/serena/ls_manager.py:47]() |
| `ls_specific_settings` | `dict \| None` | Language-specific configuration overrides [src/serena/ls_manager.py:48]() |
| `trace_lsp_communication` | `bool` | Whether to log LSP protocol messages [src/serena/ls_manager.py:49]() |
| `is_project_trusted` | `bool` | Whether the project is trusted [src/serena/ls_manager.py:50]() |

### Language Server Creation

The factory's `create_language_server()` method performs the following steps:

1. Constructs a `LanguageServerConfig` with workspace folders, ignored paths, encoding, and trust status [src/serena/ls_manager.py:53-61]().
2. Calls `SolidLanguageServer.create()` to instantiate the appropriate language-specific subclass [src/serena/ls_manager.py:64-73]().
3. Configures `SolidLSPSettings` with the user home directory and project-specific data path [src/serena/ls_manager.py:68-72]().
4. Returns the created but not yet started language server instance [src/serena/ls_manager.py:64-73]().

Sources: [src/serena/ls_manager.py:29-74]()

---

## LanguageServerManager

The `LanguageServerManager` class manages the lifecycle of multiple `SolidLanguageServer` instances for a single project [src/serena/ls_manager.py:76-97]().

### Initialization and Parallel Startup

**Diagram: Parallel Startup Sequence**

```mermaid
sequenceDiagram
    participant Project["Project"]
    participant LSManager["LanguageServerManager"]
    participant Factory["LanguageServerFactory"]
    participant ThreadPython["StartLS:python"]
    participant ThreadJava["StartLS:java"]

    Project->>+LSManager: from_languages([Python, Java], factory, project)
    LSManager->>ThreadPython: start()
    LSManager->>ThreadJava: start()

    par Parallel Startup
        ThreadPython->>Factory: create_language_server(Python)
        Factory-->>ThreadPython: SolidLanguageServer
        ThreadPython->>ThreadPython: language_server.start()
    and Parallel Startup 2
        ThreadJava->>Factory: create_language_server(Java)
        Factory-->>ThreadJava: SolidLanguageServer
        ThreadJava->>ThreadJava: language_server.start()
    end

    ThreadPython-->>LSManager: join()
    ThreadJava-->>LSManager: join()
    LSManager-->>-Project: LanguageServerManager instance
```

The `from_languages()` static method creates a manager by starting multiple language servers in parallel threads using `StartLSThread` [src/serena/ls_manager.py:105-157](). 

**Error Handling**: If any language server fails to start, all successfully started servers are stopped and a `LanguageServerManagerInitialisationError` is raised [src/serena/ls_manager.py:151-157]().

Sources: [src/serena/ls_manager.py:105-157]()

### Language Server Selection and Routing

The manager automatically routes requests to the appropriate language server based on file extensions and ignore patterns using `ls.is_ignored_path(relative_path, ignore_unsupported_files=True)` [src/serena/ls_manager.py:171-185](). If no server explicitly supports the file, the default server (the first one in the dictionary iteration order) is used [src/serena/ls_manager.py:99-102]().

Sources: [src/serena/ls_manager.py:99-102](), [src/serena/ls_manager.py:171-185]()

### Self-Healing Restart Mechanism

When a language server terminates unexpectedly, the manager ensures functionality via `_ensure_functional_ls()`, which checks `ls.is_running()` and invokes `restart_language_server()` if necessary [src/serena/ls_manager.py:159-163]().

Sources: [src/serena/ls_manager.py:159-163](), [src/serena/ls_manager.py:187-200]()

### LanguageServerFileChangeNotifier File Sync

The `LanguageServerFileChangeNotifier` component monitors project files and synchronizes external file changes (created, modified, deleted) with the running language servers by sending appropriate notifications or triggering workspace sync passes [src/serena/ls_manager.py:96](), [test/serena/test_ls_file_sync.py:1-35]().

Sources: [src/serena/ls_manager.py:96](), [test/serena/test_ls_file_sync.py:1-35]()

### Lifecycle and Cache Management

| Method | Purpose |
|--------|---------|
| `stop_all(save_cache, timeout)` | Gracefully stops all managed language servers [src/serena/ls_manager.py:215-218]() |
| `save_all_caches()` | Persists symbol caches for all running servers to disk [src/serena/ls_manager.py:229-233]() |
| `iter_language_servers()` | Yields all language servers, ensuring they are running [src/serena/ls_manager.py:202-206]() |

Sources: [src/serena/ls_manager.py:202-233]()

---

# Page: Language Server Implementations

# LanguageServer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/03-special-guides/godot_gdscript_setup_guide_for_serena.md](docs/03-special-guides/godot_gdscript_setup_guide_for_serena.md)
- [src/solidlsp/language_servers/ansible_language_server.py](src/solidlsp/language_servers/ansible_language_server.py)
- [src/solidlsp/language_servers/bash_language_server.py](src/solidlsp/language_servers/bash_language_server.py)
- [src/solidlsp/language_servers/ccls_language_server.py](src/solidlsp/language_servers/ccls_language_server.py)
- [src/solidlsp/language_servers/clangd_language_server.py](src/solidlsp/language_servers/clangd_language_server.py)
- [src/solidlsp/language_servers/clojure_lsp.py](src/solidlsp/language_servers/clojure_lsp.py)
- [src/solidlsp/language_servers/dart_language_server.py](src/solidlsp/language_servers/dart_language_server.py)
- [src/solidlsp/language_servers/elm_language_server.py](src/solidlsp/language_servers/elm_language_server.py)
- [src/solidlsp/language_servers/fortran_language_server.py](src/solidlsp/language_servers/fortran_language_server.py)
- [src/solidlsp/language_servers/godot_language_server.py](src/solidlsp/language_servers/godot_language_server.py)
- [src/solidlsp/language_servers/gopls.py](src/solidlsp/language_servers/gopls.py)
- [src/solidlsp/language_servers/haxe_language_server.py](src/solidlsp/language_servers/haxe_language_server.py)
- [src/solidlsp/language_servers/hlsl_language_server.py](src/solidlsp/language_servers/hlsl_language_server.py)
- [src/solidlsp/language_servers/intelephense.py](src/solidlsp/language_servers/intelephense.py)
- [src/solidlsp/language_servers/julia_server.py](src/solidlsp/language_servers/julia_server.py)
- [src/solidlsp/language_servers/lua_ls.py](src/solidlsp/language_servers/lua_ls.py)
- [src/solidlsp/language_servers/marksman.py](src/solidlsp/language_servers/marksman.py)
- [src/solidlsp/language_servers/matlab_language_server.py](src/solidlsp/language_servers/matlab_language_server.py)
- [src/solidlsp/language_servers/nextflow_language_server.py](src/solidlsp/language_servers/nextflow_language_server.py)
- [src/solidlsp/language_servers/nixd_ls.py](src/solidlsp/language_servers/nixd_ls.py)
- [src/solidlsp/language_servers/ocaml_lsp_server.py](src/solidlsp/language_servers/ocaml_lsp_server.py)
- [src/solidlsp/language_servers/omnisharp.py](src/solidlsp/language_servers/omnisharp.py)
- [src/solidlsp/language_servers/pascal_server.py](src/solidlsp/language_servers/pascal_server.py)
- [src/solidlsp/language_servers/powershell_language_server.py](src/solidlsp/language_servers/powershell_language_server.py)
- [src/solidlsp/language_servers/pyright_server.py](src/solidlsp/language_servers/pyright_server.py)
- [src/solidlsp/language_servers/rust_analyzer.py](src/solidlsp/language_servers/rust_analyzer.py)
- [src/solidlsp/language_servers/solargraph.py](src/solidlsp/language_servers/solargraph.py)
- [src/solidlsp/language_servers/solidity_language_server.py](src/solidlsp/language_servers/solidity_language_server.py)
- [src/solidlsp/language_servers/sourcekit_lsp.py](src/solidlsp/language_servers/sourcekit_lsp.py)
- [src/solidlsp/language_servers/taplo_server.py](src/solidlsp/language_servers/taplo_server.py)
- [src/solidlsp/language_servers/terraform_ls.py](src/solidlsp/language_servers/terraform_ls.py)
- [src/solidlsp/language_servers/zls.py](src/solidlsp/language_servers/zls.py)
- [test/resources/repos/cpp/test_repo/compile_commands.json](test/resources/repos/cpp/test_repo/compile_commands.json)
- [test/resources/repos/hlsl/test_repo/common.hlsl](test/resources/repos/hlsl/test_repo/common.hlsl)
- [test/resources/repos/hlsl/test_repo/compute_test.hlsl](test/resources/repos/hlsl/test_repo/compute_test.hlsl)
- [test/resources/repos/hlsl/test_repo/lighting.hlsl](test/resources/repos/hlsl/test_repo/lighting.hlsl)
- [test/resources/repos/hlsl/test_repo/terrain/terrain_sdf.hlsl](test/resources/repos/hlsl/test_repo/terrain/terrain_sdf.hlsl)
- [test/resources/repos/nix/test_repo/hover.nix](test/resources/repos/nix/test_repo/hover.nix)
- [test/resources/repos/pascal/test_repo/.gitignore](test/resources/repos/pascal/test_repo/.gitignore)
- [test/resources/repos/pascal/test_repo/lib/helper.pas](test/resources/repos/pascal/test_repo/lib/helper.pas)
- [test/resources/repos/pascal/test_repo/main.pas](test/resources/repos/pascal/test_repo/main.pas)
- [test/solidlsp/ansible/test_ansible_basic.py](test/solidlsp/ansible/test_ansible_basic.py)
- [test/solidlsp/cpp/test_clangd_dependency_provider.py](test/solidlsp/cpp/test_clangd_dependency_provider.py)
- [test/solidlsp/cpp/test_cpp_basic.py](test/solidlsp/cpp/test_cpp_basic.py)
- [test/solidlsp/haxe/test_haxe_basic.py](test/solidlsp/haxe/test_haxe_basic.py)
- [test/solidlsp/hlsl/__init__.py](test/solidlsp/hlsl/__init__.py)
- [test/solidlsp/hlsl/test_hlsl_basic.py](test/solidlsp/hlsl/test_hlsl_basic.py)
- [test/solidlsp/markdown/test_markdown_basic.py](test/solidlsp/markdown/test_markdown_basic.py)
- [test/solidlsp/nextflow/test_nextflow_basic.py](test/solidlsp/nextflow/test_nextflow_basic.py)
- [test/solidlsp/nix/test_nix_basic.py](test/solidlsp/nix/test_nix_basic.py)
- [test/solidlsp/nix/test_nix_server.py](test/solidlsp/nix/test_nix_server.py)
- [test/solidlsp/pascal/__init__.py](test/solidlsp/pascal/__init__.py)
- [test/solidlsp/pascal/test_pascal_auto_update.py](test/solidlsp/pascal/test_pascal_auto_update.py)
- [test/solidlsp/pascal/test_pascal_basic.py](test/solidlsp/pascal/test_pascal_basic.py)
- [test/solidlsp/rust/test_rust_analyzer_detection.py](test/solidlsp/rust/test_rust_analyzer_detection.py)
- [test/solidlsp/solidity/test_solidity_diagnostics.py](test/solidlsp/solidity/test_solidity_diagnostics.py)
- [test/solidlsp/swift/test_swift_basic.py](test/solidlsp/swift/test_swift_basic.py)
- [test/solidlsp/test_nextflow_workspace_scan_flush.py](test/solidlsp/test_nextflow_workspace_scan_flush.py)
- [test/solidlsp/toml/test_toml_basic.py](test/solidlsp/toml/test_toml_basic.py)
- [test/solidlsp/util/test_godot_symbol_fix.py](test/solidlsp/util/test_godot_symbol_fix.py)
- [test/solidlsp/yaml_ls/test_yaml_basic.py](test/solidlsp/yaml_ls/test_yaml_basic.py)

</details>



This page provides a high-level survey of concrete `SolidLanguageServer` subclasses located across the files in `src/solidlsp/language_servers`. The `solidlsp` library abstracts over 40+ language servers, unifying their initialization, dependency management, file synchronization, and symbol extraction protocols behind a standard `SolidLanguageServer` interface.

Because different software ecosystems have vastly different requirements—ranging from complex Java workspace hashing and multi-module JVM setups to companion server startup for TypeScript supersets and custom compilation databases for systems languages—concrete implementations are grouped into major ecosystem child pages. 

**Diagram: Language server ecosystem hierarchy pointing to child pages**

```mermaid
flowchart TB
    SLS["SolidLanguageServer\n(src/solidlsp/ls.py)"]

    subgraph "jvm[6.3.1 JVM Language Servers]"
        JDTLS["EclipseJDTLS\n(eclipse_jdtls.py)"]
        KLS["KotlinLanguageServer\n(kotlin_language_server.py)"]
        METALS["Scala / Metals\n(bloop backend)"]
        OLB["OLB JVM Backend"]
    end

    subgraph "web[6.3.2 Web and TypeScript Language Servers]"
        TSLS["TypeScriptLanguageServer\n(typescript_language_server.py)"]
        VTSLS["vtsls / tsgo"]
        SUP["Superset Frameworks\n(Vue, Svelte, Astro, Angular)"]
    end

    subgraph "sys[6.3.3 .NET, Systems and Functional Language Servers]"
        CSLS["CSharpLanguageServer & OmniSharp\n(csharp_language_server.py)"]
        RA["RustAnalyzer\n(rust_analyzer.py)"]
        CLANGD["ClangdLanguageServer\n(clangd_language_server.py)"]
        GOPLS["Gopls\n(gopls.py)"]
        OTHER["Clojure, Elixir, AL, Nix, etc."]
    end

    SLS --> jvm
    SLS --> web
    SLS --> sys
```

Sources: [src/solidlsp/language_servers/rust_analyzer.py:1-33](), [src/solidlsp/language_servers/clangd_language_server.py:1-35](), [src/solidlsp/language_servers/intelephense.py:1-44]()

---

## JVM Language Servers

The JVM ecosystem encompasses language servers that require sophisticated runtime environments, JDK discovery, project structure analysis, and build tool integration (such as Maven, Gradle, or Bloop). Implementations in this category manage Eclipse JDTLS (supporting both managed VSIX and upstream modes), Kotlin, Scala, Groovy, and specialized backends like the OLB JVM infrastructure.

For detailed coverage of JDK discovery, workspace hashing, VSIX extraction, and Bloop integration, see [JVM Language Servers](#6.3.1).

Sources: [src/solidlsp/language_servers/eclipse_jdtls.py:1-59]()

---

## Web and TypeScript Language Servers

Web and TypeScript language servers handle JavaScript, TypeScript, and their various framework extensions. This ecosystem relies heavily on Node.js runtimes, `typescript-language-server`, alternative wrappers like `vtsls` or `tsgo`, and companion server architectures needed for template-based superset frameworks such as Vue, Svelte, Astro, and Angular.

For details on companion server startup sequences, JSX language ID mappings, timeout policies, and file discovery rules, see [Web and TypeScript Language Servers](#6.3.2).

Sources: [src/solidlsp/language_servers/typescript_language_server.py:1-66]()

---

## .NET, Systems and Functional Language Servers

Compiled systems languages, .NET languages, and functional programming environments are supported by a diverse set of servers including C#/Roslyn, OmniSharp, F#, VB.NET, Rust Analyzer, clangd/ccls, Go (`gopls`), Elixir, Erlang, Clojure, AL (Business Central), and niche domain-specific language servers. These servers often require compilation databases (`compile_commands.json`), toolchain inspection (`rustup`, `go`), or platform-specific binary management.

For details on Roslyn solution discovery, Rust toolchain detection, clangd compilation database preprocessing, and functional language server configuration, see [.NET, Systems and Functional Language Servers](#6.3.3).

Sources: [src/solidlsp/language_servers/rust_analyzer.py:29-167](), [src/solidlsp/language_servers/clangd_language_server.py:24-162](), [src/solidlsp/language_servers/csharp_language_server.py:1-172](), [src/solidlsp/language_servers/gopls.py:23-175]()

---

# Page: JVM Language Servers

# JVM Language Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/050_configuration.md](docs/02-usage/050_configuration.md)
- [docs/03-special-guides/scala_setup_guide_for_serena.md](docs/03-special-guides/scala_setup_guide_for_serena.md)
- [scripts/update_downloaded_dependency_hashes.py](scripts/update_downloaded_dependency_hashes.py)
- [src/serena/jetbrains/jetbrains_backend.py](src/serena/jetbrains/jetbrains_backend.py)
- [src/serena/jetbrains/launch_coordinator.py](src/serena/jetbrains/launch_coordinator.py)
- [src/serena/language_backend.py](src/serena/language_backend.py)
- [src/serena/lsp/lsp_backend.py](src/serena/lsp/lsp_backend.py)
- [src/serena/olb/olb_jvm_backend.py](src/serena/olb/olb_jvm_backend.py)
- [src/solidlsp/language_servers/eclipse_jdtls.py](src/solidlsp/language_servers/eclipse_jdtls.py)
- [src/solidlsp/language_servers/groovy_language_server.py](src/solidlsp/language_servers/groovy_language_server.py)
- [src/solidlsp/language_servers/kotlin_language_server.py](src/solidlsp/language_servers/kotlin_language_server.py)
- [src/solidlsp/language_servers/scala_language_server.py](src/solidlsp/language_servers/scala_language_server.py)
- [src/solidlsp/resources/downloaded_dependency_hashes.json](src/solidlsp/resources/downloaded_dependency_hashes.json)
- [test/solidlsp/java/test_jdtls_path_resolution.py](test/solidlsp/java/test_jdtls_path_resolution.py)
- [test/solidlsp/kotlin/test_kotlin_basic.py](test/solidlsp/kotlin/test_kotlin_basic.py)
- [test/solidlsp/kotlin/test_kotlin_dependency_provider.py](test/solidlsp/kotlin/test_kotlin_dependency_provider.py)
- [test/solidlsp/kotlin/test_kotlin_diagnostics.py](test/solidlsp/kotlin/test_kotlin_diagnostics.py)
- [test/solidlsp/kotlin/test_kotlin_startup.py](test/solidlsp/kotlin/test_kotlin_startup.py)
- [test/solidlsp/scala/test_scala_build_roots.py](test/solidlsp/scala/test_scala_build_roots.py)
- [test/solidlsp/scala/test_scala_indexing_progress.py](test/solidlsp/scala/test_scala_indexing_progress.py)
- [test/solidlsp/scala/test_scala_show_message_request.py](test/solidlsp/scala/test_scala_show_message_request.py)
- [test/solidlsp/test_scala_bloop_cleanup.py](test/solidlsp/test_scala_bloop_cleanup.py)

</details>



## Purpose and Scope
This page details the integration of Java, Kotlin, Scala, Groovy, and the OLB JVM language backends within Serena's `solidlsp` framework and language server management layer. It covers concrete server implementations, installation modes, JDK discovery mechanisms, build server coordination (such as Bloop for Scala), and IntelliJ system directory isolation.

Sources: `src/solidlsp/language_servers/eclipse_jdtls.py:1-150`, `src/solidlsp/language_servers/kotlin_language_server.py:1-150`, `src/solidlsp/language_servers/scala_language_server.py:1-169`, `src/serena/olb/olb_jvm_backend.py:1-72`

---

## 1. Eclipse JDTLS Integration
The Eclipse Java Development Tools Language Server (`EclipseJDTLS`) provides code intelligence for Java projects. It supports two distinct operational modes determined by configuration parameters in `ls_specific_settings`.

### Managed VSIX vs. Upstream Mode
1. **Default vscode-java VSIX Mode**: Serena automatically downloads a platform-specific `vscode-java` VSIX bundle containing JDTLS, a bundled JDK 21+, and Lombok, along with a Gradle distribution.
2. **Upstream JDTLS Mode**: Activated when both `jdtls_path` and `lombok_path` are specified in `ls_specific_settings`. Serena bypasses downloads and uses an external JDTLS root and system-provided JDK. Maven projects leverage the bundled `m2e` extension, while Gradle projects utilize `./gradlew` or Buildship discovery.

### JDK Discovery and Runtime Paths
`EclipseJDTLS` enforces a minimum JDK version (`JDTLS_MIN_JDK_VERSION = 21`) to execute the server JVM. Runtime parameters are structured via `RuntimeDependencyPaths`:
- `jre_path` / `jre_home_path`: Points to the resolved JDK 21+ binary and home.
- `lombok_jar_path`: Injects Lombok bytecode transformations into the JDTLS launch arguments via `-javaagent`.
- `gradle_java_home`: Manages separate JDK configurations for Gradle build imports vs. the server JVM itself, respecting `use_system_java_home` and environment overrides.

```mermaid
graph TD
    Start["EclipseJDTLS.start_server"] --> ModeCheck{"Upstream Path Set?"}
    ModeCheck -- "Yes" --> Upstream["Configure Upstream JDTLS & System JDK"]
    ModeCheck -- "No" --> Managed["Download vscode-java VSIX & Bundled JRE"]
    Upstream --> Runtime["Initialize RuntimeDependencyPaths"]
    Managed --> Runtime
    Runtime --> Launch["Spawn JDTLS JVM with Lombok Agent & Heap Limits"]

    sub: "Code Entities"
    classDef code fill:none,stroke:#000,stroke-width:1px;
    class Start,Upstream,Managed,Runtime,Launch code;
```
*Figure 1: Eclipse JDTLS configuration routing and runtime path initialization.*

Sources: `src/solidlsp/language_servers/eclipse_jdtls.py:41-150`, `test/solidlsp/java/test_jdtls_path_resolution.py:1-120`

---

## 2. Kotlin Language Server (`KotlinLanguageServer`)
The Kotlin Language Server (`KotlinLanguageServer`) is built on IntelliJ's platform and coordinates indexing and diagnostics through a dedicated lifecycle manager.

### Version Pinning and Artifacts
Kotlin LSP versions are pinned via `INITIAL_KOTLIN_LSP_VERSION` and `DEFAULT_KOTLIN_LSP_VERSION`. Modern releases bundle a JetBrains Runtime (JBR) and launch via `intellij-server` with `--stdio`.

### IntelliJ System Directory Isolation
Because Kotlin LSP runs on the IntelliJ platform, each instance normally creates a temporary `idea-system` directory under `/tmp` that is never reclaimed, risking RAM exhaustion. `KotlinLanguageServer.DependencyProvider` solves this via `_claim_storage_dir`:
1. It attempts to acquire a non-blocking file lock on a deterministic per-project cache directory (`kotlin-lsp-system`).
2. If another concurrent Serena instance holds the lock, it falls back to a unique instance-specific storage directory (`-instance-...`) to prevent index contention.
3. Fallback directories are automatically cleaned up when the lock is released.

```mermaid
graph TD
    Claim["DependencyProvider._claim_storage_dir"] --> TryLock{"Acquire FileLock on project-cache"}
    TryLock -- "Success" --> Reuse["Use Deterministic Storage Dir"]
    TryLock -- "Locked" --> Fallback["Create Unique Instance Storage Dir"]
    Fallback --> SystemDir["Set idea.system.path to kotlin-lsp-system"]
    Reuse --> SystemDir

    sub: "Code Entities"
    classDef code fill:none,stroke:#000,stroke-width:1px;
    class Claim,TryLock,Reuse,Fallback,SystemDir code;
```
*Figure 2: Kotlin LSP storage directory locking and instance isolation.*

Sources: `src/solidlsp/language_servers/kotlin_language_server.py:1-150`, `test/solidlsp/kotlin/test_kotlin_dependency_provider.py:1-169`

---

## 3. Scala Language Server (`scala_language_server.py`)
Scala support is provided by the Metals language server, which coordinates with a Build Server Protocol (BSP) server such as Bloop.

### Build Root Detection and Prompt Automation
Metals operates on build roots rather than raw repository roots. Serena scans for build marker files (`BUILD_ROOT_MARKER_FILES` like `build.sbt`, `pom.xml`, `build.sc`, `MODULE.bazel`) up to `project_root_scan_depth = 3`. 

To prevent un-imported workspaces from locking up the agent, `MetalsProgressTracker` and prompt handlers intercept `window/showMessageRequest` requests, automatically approving trusted build actions (`BUILD_IMPORT_PROMPT_ACTIONS`: `"Import build"`, `"Import changes"`, `"Connect"`).

### H2 Database and Stale Locks
When running alongside other IDE instances (e.g., VS Code with the Metals extension), Metals shares a Bloop build server and coordinates database access via H2 `AUTO_SERVER` mode (`.metals/metals.mv.db`). If a previous instance crashes, stale lock files (`.metals/metals.mv.db.lock.db`) are automatically cleaned up according to `on_stale_lock` (`"auto-clean"`).

```mermaid
graph TD
    Init["MetalsLanguageServer.initialize"] --> Scan["Scan for Build Root Markers"]
    Scan --> StartServer["Spawn Metals Process via Coursier"]
    StartServer --> Prompt["Intercept window/showMessageRequest"]
    Prompt --> CheckAction{"Matches BUILD_IMPORT_PROMPT_ACTIONS?"}
    CheckAction -- "Yes" --> AutoApprove["Send Affirmative Response"]
    CheckAction -- "No" --> Dismiss["Log and Dismiss Prompt"]
    AutoApprove --> Tracker["MetalsProgressTracker Awaits SemanticDB"]

    sub: "Code Entities"
    classDef code fill:none,stroke:#000,stroke-width:1px;
    class Init,Scan,StartServer,Prompt,CheckAction,AutoApprove,Dismiss,Tracker code;
```
*Figure 3: Scala Metals server initialization, prompt interception, and progress tracking.*

Sources: `src/solidlsp/language_servers/scala_language_server.py:1-169`, `docs/03-special-guides/scala_setup_guide_for_serena.md:1-135`

---

## 4. Groovy Language Server
Groovy integration is handled via `groovy_language_server.py`, wrapping standard Groovy LSP distributions to deliver AST-based completions, formatting, and symbol navigation across Groovy source trees and Gradle build scripts.

Sources: `src/solidlsp/language_servers/groovy_language_server.py:1-50`

---

## 5. Oraios JVM Language Backend (`olb_jvm_backend.py`)
The Oraios Language Backend (`OraiosJVMLanguageBackend`) provides an alternative backend for JVM languages (Java, Kotlin, Groovy) that interfaces directly with the `olb` CLI tool as a drop-in replacement for the JetBrains backend.

### Key Components and Lifecycle
- `_check_olb_installed()`: Verifies that the `olb` executable is available on `PATH`, instructing users to install it via `uv tool install olb-cli` and `olb install jvm`.
- `_init_project_ide_launch(agent)`: Executes `olb start jvm` and coordinates with `launch_coordinator` to attach to the running IDE server.
- `shutdown_active_project(project, timeout)`: Terminates the project's IDE instance by issuing `olb stop --lb jvm <project_root>` with subprocess timeout constraints.

Sources: `src/serena/olb/olb_jvm_backend.py:1-72`, `src/serena/jetbrains/jetbrains_backend.py:1-92`, `src/serena/language_backend.py:1-170`

---

# Page: Web and TypeScript Language Servers

# Web and TypeScript Language Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/solidlsp/language_servers/angular_language_server.py](src/solidlsp/language_servers/angular_language_server.py)
- [src/solidlsp/language_servers/astro_language_server.py](src/solidlsp/language_servers/astro_language_server.py)
- [src/solidlsp/language_servers/svelte_language_server.py](src/solidlsp/language_servers/svelte_language_server.py)
- [src/solidlsp/language_servers/typescript_language_server.py](src/solidlsp/language_servers/typescript_language_server.py)
- [src/solidlsp/language_servers/vts_language_server.py](src/solidlsp/language_servers/vts_language_server.py)
- [src/solidlsp/language_servers/vue_language_server.py](src/solidlsp/language_servers/vue_language_server.py)
- [test/resources/repos/angular/cross_package_lib/external-greeter.ts](test/resources/repos/angular/cross_package_lib/external-greeter.ts)
- [test/resources/repos/angular/cross_package_lib/tsconfig.json](test/resources/repos/angular/cross_package_lib/tsconfig.json)
- [test/resources/repos/angular/test_repo/src/app/inline_template_sample.ts](test/resources/repos/angular/test_repo/src/app/inline_template_sample.ts)
- [test/resources/repos/angular/test_repo/src/app/jsx_component.tsx](test/resources/repos/angular/test_repo/src/app/jsx_component.tsx)
- [test/resources/repos/svelte/test_repo/.gitignore](test/resources/repos/svelte/test_repo/.gitignore)
- [test/resources/repos/svelte/test_repo/src/lib/jsx_component.tsx](test/resources/repos/svelte/test_repo/src/lib/jsx_component.tsx)
- [test/resources/repos/vue/test_repo/src/jsx_component.tsx](test/resources/repos/vue/test_repo/src/jsx_component.tsx)
- [test/solidlsp/angular/test_angular_basic.py](test/solidlsp/angular/test_angular_basic.py)
- [test/solidlsp/angular/test_angular_companion_startup.py](test/solidlsp/angular/test_angular_companion_startup.py)
- [test/solidlsp/angular/test_angular_cross_package.py](test/solidlsp/angular/test_angular_cross_package.py)
- [test/solidlsp/angular/test_angular_diagnostics.py](test/solidlsp/angular/test_angular_diagnostics.py)
- [test/solidlsp/angular/test_angular_error_cases.py](test/solidlsp/angular/test_angular_error_cases.py)
- [test/solidlsp/angular/test_angular_seed_file.py](test/solidlsp/angular/test_angular_seed_file.py)
- [test/solidlsp/svelte/conftest.py](test/solidlsp/svelte/conftest.py)
- [test/solidlsp/svelte/test_svelte_basic.py](test/solidlsp/svelte/test_svelte_basic.py)
- [test/solidlsp/svelte/test_svelte_references.py](test/solidlsp/svelte/test_svelte_references.py)
- [test/solidlsp/test_jsx_language_ids.py](test/solidlsp/test_jsx_language_ids.py)
- [test/solidlsp/test_typescript_timeout_policy.py](test/solidlsp/test_typescript_timeout_policy.py)
- [test/solidlsp/test_vue_file_discovery.py](test/solidlsp/test_vue_file_discovery.py)
- [test/solidlsp/typescript/test_typescript_automatic_type_acquisition.py](test/solidlsp/typescript/test_typescript_automatic_type_acquisition.py)
- [test/solidlsp/typescript/test_typescript_ignored_dirs.py](test/solidlsp/typescript/test_typescript_ignored_dirs.py)
- [test/solidlsp/typescript/test_typescript_tsserver_pinning.py](test/solidlsp/typescript/test_typescript_tsserver_pinning.py)
- [test/solidlsp/vue/test_vue_basic.py](test/solidlsp/vue/test_vue_basic.py)

</details>



This page covers the implementation details, architecture, and configuration of the web and TypeScript language server integrations in `solidlsp`. This includes the core TypeScript servers (`typescript-language-server` and `vtsls`) and their specialized companion architectures for superset frameworks: **Vue**, **Svelte**, **Astro**, and **Angular**.

---

## 1. Core TypeScript Language Servers

The foundation for TypeScript and JavaScript semantic analysis in `solidlsp` is provided by `TypeScriptLanguageServer` and `VtsLanguageServer`. These servers handle initialization, runtime dependency management, tsserver process lifecycle supervision, and definition selection.

### TypeScript Language Server (`typescript-language-server`)
`TypeScriptLanguageServer` manages the installation and execution of `typescript-language-server` and its backing `tsserver` instance. 

* **Version Pinning**: Versions are pinned using `INITIAL_TYPESCRIPT_VERSION` (`5.9.3`), `DEFAULT_TYPESCRIPT_VERSION` (`5.9.3`), `INITIAL_TYPESCRIPT_LANGUAGE_SERVER_VERSION` (`5.1.3`), and `DEFAULT_TYPESCRIPT_LANGUAGE_SERVER_VERSION` (`5.1.3`) [src/solidlsp/language_servers/typescript_language_server.py:40-43]().
* **Definition Filtering**: `prefer_non_node_modules_definition` filters multi-location query results, prioritizing source files over external type declarations (`.d.ts` files inside `node_modules`) [src/solidlsp/language_servers/typescript_language_server.py:61-78]().
* **Crash Detection**: Abnormal exits of `tsserver` are detected via `TypeScriptServerCrashedError`, matching `window/logMessage` notifications containing `[tsserver] Exited` [src/solidlsp/language_servers/typescript_language_server.py:99-112]().

### VTS Language Server (`vtsls`)
`VtsLanguageServer` integrates `vtsls` (`@vtsls/language-server`), which utilizes VS Code's TypeScript extension protocol instead of direct compiler calls [src/solidlsp/language_servers/vts_language_server.py:1-5]().

* **Configuration**: Supported via `ls_specific_settings["typescript_vts"]`, allowing custom `vtsls_version` (default `"0.2.9"`), npm registries, and `initializationOptions` overrides for Yarn PnP setups [src/solidlsp/language_servers/vts_language_server.py:32-51]().
* **Initialization**: Automatically disables automatic type acquisition (`disableAutomaticTypeAcquisition: True`) unless overridden [src/solidlsp/language_servers/vts_language_server.py:125-136]().

```mermaid
graph TD
    UserConfig["Global / Project Config"] -->|ls_specific_settings| TSConfig["TypeScript Server Settings"]
    TSConfig -->|Initialize| BaseTS["TypeScriptLanguageServer"]
    TSConfig -->|Initialize| VtsTS["VtsLanguageServer"]
    BaseTS -->|Node Execution| NodeBin["typescript-language-server & tsserver"]
    VtsTS -->|Node Execution| VtsBin["vtsls --stdio"]
```
*Sources: `src/solidlsp/language_servers/typescript_language_server.py:114-153`, `src/solidlsp/language_servers/vts_language_server.py:32-64`*

---

## 2. Superset Framework Multi-Server Architectures

Frameworks embedding TypeScript/JavaScript within custom file formats require multi-server or plugin-backed architectures. `solidlsp` implements hybrid and multi-server topologies for Vue, Svelte, Astro, and Angular.

### Vue Language Server
`VueLanguageServer` uses `@vue/language-server` (Volar) in a hybrid setup:
* **Companion Server**: `VueTypeScriptServer` runs alongside the Vue server, loading `@vue/typescript-plugin` to make the TypeScript compiler `.vue`-aware [src/solidlsp/language_servers/vue_language_server.py:38-39]().
* **Language ID Mapping**: `.vue` files are explicitly assigned the `"vue"` language ID to trigger Volar's processing [src/solidlsp/language_servers/vue_language_server.py:69-89]().

### Svelte Language Server
`SvelteLanguageServer` coordinates `svelte-language-server` with `SvelteTypeScriptServer`:
* **Plugin Integration**: Loads `typescript-svelte-plugin` to support cross-file references, renames, and definitions between `.ts`/`.js` and `.svelte` files [src/solidlsp/language_servers/svelte_language_server.py:54-62]().

### Astro Language Server
`AstroLanguageServer` pairs `@astrojs/language-server` with `AstroTypeScriptServer`:
* **Plugin Integration**: Injects `@astrojs/ts-plugin` via `initializationOptions.plugins` to bridge `.astro` components with the TypeScript AST graph [src/solidlsp/language_servers/astro_language_server.py:1-9]().

### Angular Language Server (`ngserver`)
Angular projects use a sophisticated **tri-server architecture** to overcome limitations in `ngserver` (which lacks document symbol support for `.html` files) [src/solidlsp/language_servers/angular_language_server.py:1-22]().

```mermaid
graph TD
    Client["SolidLSP Client Request"] -->|Routing Table| Router["AngularLanguageServer"]
    Router -->|".ts files / References"| AngTS["AngularTypeScriptServer"]
    Router -->|".html definitions / hovers"| NgServer["ngserver (Parent Process)"]
    Router -->|".html documentSymbol"| HtmlServer["VsCodeHtmlLanguageServer"]
```
*Sources: `src/solidlsp/language_servers/angular_language_server.py:1-53`*

---

## 3. Cross-Cutting Concerns

### JSX Language IDs
To prevent language servers from truncating symbol parsing at multi-line JSX blocks, `solidlsp` enforces correct language IDs for React and JSX-compatible superset files [test/solidlsp/test_jsx_language_ids.py:1]().
* `.tsx` files map to `"typescriptreact"` [src/solidlsp/language_servers/typescript_language_server.py:79-80]()
* `.jsx` files map to `"javascriptreact"` [src/solidlsp/language_servers/typescript_language_server.py:81-82]()

### Timeout Policy and Indexing
Timeout policies govern how servers handle cold starts and lengthy project indexing phases:
* **Base TypeScript Policy**: Permissive by default. Indexing and readiness timeouts log warnings and proceed rather than failing hard [test/solidlsp/test_typescript_timeout_policy.py:39-75]().
* **Strict Companion Policy**: Svelte and Angular companion servers enforce strict timeouts (`_handle_server_ready_timeout` and `_handle_project_indexing_timeout`), raising `TimeoutError` when indexing fails to complete within threshold windows (`120.0`s for indexing, `30.0`s for readiness) [src/solidlsp/language_servers/svelte_language_server.py:158-166](), [test/solidlsp/test_typescript_timeout_policy.py:76-105]().
* **Indexing Grace Period**: `_wait_for_indexing_start_or_completion` handles startup jitter by waiting for `INDEXING_START_GRACE` (default `5.0`s) for `tsserver` to emit initial progress tokens [src/solidlsp/language_servers/typescript_language_server.py:143-151](), [test/solidlsp/test_typescript_timeout_policy.py:106-152]().

```mermaid
sequenceDiagram
    participant Server as TypeScriptLanguageServer
    participant LSP as tsserver Process
    Server->>LSP: Initialize & Open Files
    Server->>Server: Wait for INDEXING_START_GRACE (5.0s)
    alt Progress Token Emitted
        LSP-->>Server: $/progress (begin/report)
        Server->>Server: Wait for indexing complete event
    else No Progress Emitted
        Server->>Server: Assume small project / no indexing required
    end
    alt Timeout Exceeded
        Server->>Server: Execute Timeout Policy (Log vs Raise Error)
    end
```
*Sources: `src/solidlsp/language_servers/typescript_language_server.py:143-151`, `test/solidlsp/test_typescript_timeout_policy.py:106-152`*

### File Discovery and Ignore Integration
Framework companion servers discover source files (`.vue`, `.svelte`, `.astro`) across the workspace while respecting user-defined ignore specifications and `.gitignore` patterns without prematurely launching language server child processes [test/solidlsp/test_vue_file_discovery.py:1-3]().

| Framework | File Pattern | Primary Language Server | Companion TypeScript Server |
| :--- | :--- | :--- | :--- |
| **TypeScript** | `*.ts`, `*.tsx`, `*.js`, `*.jsx` | `TypeScriptLanguageServer` | N/A |
| **Vue** | `*.vue` | `VueLanguageServer` (Volar) | `VueTypeScriptServer` |
| **Svelte** | `*.svelte` | `SvelteLanguageServer` | `SvelteTypeScriptServer` |
| **Astro** | `*.astro` | `AstroLanguageServer` | `AstroTypeScriptServer` |
| **Angular** | `*.ts`, `*.html` | `AngularLanguageServer` (`ngserver`) | `AngularTypeScriptServer` + `VsCodeHtmlLanguageServer` |

*Sources: `src/solidlsp/language_servers/typescript_language_server.py:1-40`, `src/solidlsp/language_servers/vue_language_server.py:38-169`, `src/solidlsp/language_servers/svelte_language_server.py:54-184`, `src/solidlsp/language_servers/astro_language_server.py:63-193`, `src/solidlsp/language_servers/angular_language_server.py:101-114`*

---

# Page: .NET, Systems and Functional Language Servers

# .NET, Systems and Functional Language Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/solidlsp/language_servers/al_language_server.py](src/solidlsp/language_servers/al_language_server.py)
- [src/solidlsp/language_servers/clangd_language_server.py](src/solidlsp/language_servers/clangd_language_server.py)
- [src/solidlsp/language_servers/clojure_lsp.py](src/solidlsp/language_servers/clojure_lsp.py)
- [src/solidlsp/language_servers/csharp_language_server.py](src/solidlsp/language_servers/csharp_language_server.py)
- [src/solidlsp/language_servers/dart_language_server.py](src/solidlsp/language_servers/dart_language_server.py)
- [src/solidlsp/language_servers/elixir_tools/README.md](src/solidlsp/language_servers/elixir_tools/README.md)
- [src/solidlsp/language_servers/elixir_tools/__init__.py](src/solidlsp/language_servers/elixir_tools/__init__.py)
- [src/solidlsp/language_servers/elixir_tools/elixir_tools.py](src/solidlsp/language_servers/elixir_tools/elixir_tools.py)
- [src/solidlsp/language_servers/fsharp_language_server.py](src/solidlsp/language_servers/fsharp_language_server.py)
- [src/solidlsp/language_servers/gopls.py](src/solidlsp/language_servers/gopls.py)
- [src/solidlsp/language_servers/intelephense.py](src/solidlsp/language_servers/intelephense.py)
- [src/solidlsp/language_servers/omnisharp.py](src/solidlsp/language_servers/omnisharp.py)
- [src/solidlsp/language_servers/pyright_server.py](src/solidlsp/language_servers/pyright_server.py)
- [src/solidlsp/language_servers/rust_analyzer.py](src/solidlsp/language_servers/rust_analyzer.py)
- [src/solidlsp/language_servers/solargraph.py](src/solidlsp/language_servers/solargraph.py)
- [src/solidlsp/language_servers/terraform_ls.py](src/solidlsp/language_servers/terraform_ls.py)
- [test/resources/repos/csharp/test_repo/Models/Person.cs](test/resources/repos/csharp/test_repo/Models/Person.cs)
- [test/resources/repos/csharp/test_repo/TestProject.csproj](test/resources/repos/csharp/test_repo/TestProject.csproj)
- [test/solidlsp/al/test_al_basic.py](test/solidlsp/al/test_al_basic.py)
- [test/solidlsp/al/test_al_executable_layout.py](test/solidlsp/al/test_al_executable_layout.py)
- [test/solidlsp/cpp/test_clangd_dependency_provider.py](test/solidlsp/cpp/test_clangd_dependency_provider.py)
- [test/solidlsp/csharp/test_csharp_basic.py](test/solidlsp/csharp/test_csharp_basic.py)
- [test/solidlsp/elixir/__init__.py](test/solidlsp/elixir/__init__.py)
- [test/solidlsp/elixir/conftest.py](test/solidlsp/elixir/conftest.py)
- [test/solidlsp/elixir/test_elixir_basic.py](test/solidlsp/elixir/test_elixir_basic.py)
- [test/solidlsp/elixir/test_elixir_ignored_dirs.py](test/solidlsp/elixir/test_elixir_ignored_dirs.py)
- [test/solidlsp/elixir/test_elixir_integration.py](test/solidlsp/elixir/test_elixir_integration.py)
- [test/solidlsp/elixir/test_elixir_outdated_install.py](test/solidlsp/elixir/test_elixir_outdated_install.py)
- [test/solidlsp/elixir/test_elixir_symbol_retrieval.py](test/solidlsp/elixir/test_elixir_symbol_retrieval.py)
- [test/solidlsp/erlang/__init__.py](test/solidlsp/erlang/__init__.py)
- [test/solidlsp/erlang/conftest.py](test/solidlsp/erlang/conftest.py)
- [test/solidlsp/erlang/test_erlang_ignored_dirs.py](test/solidlsp/erlang/test_erlang_ignored_dirs.py)
- [test/solidlsp/erlang/test_erlang_symbol_retrieval.py](test/solidlsp/erlang/test_erlang_symbol_retrieval.py)
- [test/solidlsp/fsharp/test_fsharp_basic.py](test/solidlsp/fsharp/test_fsharp_basic.py)
- [test/solidlsp/fsharp/test_fsharp_module_selection_range.py](test/solidlsp/fsharp/test_fsharp_module_selection_range.py)
- [test/solidlsp/groovy/test_groovy_basic.py](test/solidlsp/groovy/test_groovy_basic.py)
- [test/solidlsp/lua/test_lua_basic.py](test/solidlsp/lua/test_lua_basic.py)
- [test/solidlsp/rust/test_rust_analyzer_detection.py](test/solidlsp/rust/test_rust_analyzer_detection.py)
- [test/solidlsp/scala/test_scala_language_server.py](test/solidlsp/scala/test_scala_language_server.py)

</details>



## Purpose and Scope

This page provides full technical documentation for the .NET, systems, and functional language server implementations within Serena's `solidlsp` abstraction layer (`src/solidlsp/language_servers/`). It covers architecture, dependency provisioning, execution lifecycles, and language-specific protocol workarounds for C#, F#, Rust, C/C++, Elixir, Clojure, and niche systems like AL (Microsoft Dynamics 365 Business Central).

---

## 1. .NET Language Servers (.NET Ecosystem)

Serena supports modern .NET language infrastructure through official Roslyn-based LSP servers and Ionide's FsAutoComplete.

### C# / Roslyn Language Server

The C# integration is anchored by `CSharpLanguageServer`, which wraps the official Roslyn Language Server distribution hosted on NuGet (`roslyn-language-server.*`) `[src/solidlsp/language_servers/csharp_language_server.py:2-49]()`.

* **Dependency Resolution**: `_runtime_dependencies_for_version` maps target platforms (`win-x64`, `win-arm64`, `osx-x64`, `osx-arm64`, `linux-x64`, `linux-arm64`) to NuGet packages `[src/solidlsp/language_servers/csharp_language_server.py:43-140]()`. The binary entry point is `Microsoft.CodeAnalysis.LanguageServer.dll` executed under .NET `[src/solidlsp/language_servers/csharp_language_server.py:52]()`.
* **Path Management**: Handles Windows path length limitations (`WINDOWS_MAX_PATH = 260`) and roslyn member lengths (`ROSLYN_LONGEST_KNOWN_PACKAGE_MEMBER`) during file scans and workspace initialization `[src/solidlsp/language_servers/csharp_language_server.py:39-41]()`.

### F# Language Server (FsAutoComplete)

F# development is powered by `FSharpLanguageServer` using Ionide's `fsautocomplete` tool `[src/solidlsp/language_servers/fsharp_language_server.py:41]()`.

* **Initialization**: Requires a functional .NET runtime (`DotNETUtil("8.0", allow_higher_version=True)`) and installs `fsautocomplete` via `dotnet tool install` `[src/solidlsp/language_servers/fsharp_language_server.py:145-152]()`.
* **Selection Range Correction**: FsAutoComplete returns a `selectionRange` for `module <Name>` declarations pointing at the `module` keyword instead of the identifier `[src/solidlsp/language_servers/fsharp_language_server.py:79-88]()`. `FSharpLanguageServer._fix_module_selection_range` intercepts raw document symbols in `_build_document_symbols_from_raw_symbols` to correct character offsets using `_MODULE_DECLARATION_PATTERN` regex matching `[src/solidlsp/language_servers/fsharp_language_server.py:38-136]()`.

```mermaid
graph TD
    A[RawDocumentSymbol] -->| "_build_document_symbols_from_raw_symbols" | B[FSharpLanguageServer]
    B -->| "_fix_module_selection_range" | C{Is Module Symbol?}
    C -->|Yes| D["_MODULE_DECLARATION_PATTERN Match"]
    D --> E[Adjust selectionRange start/end to Identifier]
    C -->|No| F[Pass Through Unchanged]
    E --> G[UnifiedSymbolInformation]
    F --> G
```
*Sources: `[src/solidlsp/language_servers/csharp_language_server.py:1-140]()`, `[src/solidlsp/language_servers/fsharp_language_server.py:38-152]()`*

---

## 2. Systems Language Servers

Systems languages require robust compilation database management and toolchain inspection.

### Rust Analyzer (`RustAnalyzer`)

`RustAnalyzer` integrates the official `rust-analyzer` binary `[src/solidlsp/language_servers/rust_analyzer.py:30]()`.

* **Dependency Provider**: `RustAnalyzer.DependencyProvider` implements a strict priority lookup sequence `[src/solidlsp/language_servers/rust_analyzer.py:55-103]()`:
  1. `rustup which rust-analyzer` (preferred toolchain matching).
  2. Auto-installation via `rustup component add rust-analyzer` if `rustup` is present `[src/solidlsp/language_servers/rust_analyzer.py:111-117]()`.
  3. System `PATH` check with functional verification (`--version` check via `_is_rust_analyzer_functional`) to avoid broken rustup proxy symlinks `[src/solidlsp/language_servers/rust_analyzer.py:121-125]()`.
  4. Fallback locations in cargo bin, Scoop shims (`~/.cargo/bin`, `~/scoop/shims`), and Homebrew paths `[src/solidlsp/language_servers/rust_analyzer.py:136-156]()`.

### Clangd / C++ (`ClangdLanguageServer`)

`ClangdLanguageServer` provides C and C++ language intelligence `[src/solidlsp/language_servers/clangd_language_server.py:26]()`.

* **Log Classification**: Overrides `_determine_log_level` to parse Clangd's indicator prefix characters (`D`, `I`, `E`, `F`) followed by timestamps (e.g., `I[12:27:16.234]`) preventing false positives from compiler flags like `-fno-exceptions` `[src/solidlsp/language_servers/clangd_language_server.py:40-70]()`.
* **Compilation Databases & Unreal Engine**: Detects Unreal Engine projects via `is_unreal_engine_project` and raises explicit errors through `_raise_if_unreal_without_compile_db` if `compile_commands.json` is missing `[src/solidlsp/language_servers/clangd_language_server.py:114-133]()`. `_prepare_compile_commands` normalizes relative compilation paths to absolute paths within Serena's managed directory structure `[src/solidlsp/language_servers/clangd_language_server.py:135-148]()`.

```mermaid
graph TD
    A[ClangdStderrLine] --> B{"Matches 'X[timestamp]' Prefix?"}
    B -->|Yes| C{Indicator Character}
    C -->|E or F| D[logging.ERROR]
    C -->|I| E[logging.INFO]
    C -->|D| F[logging.DEBUG]
    B -->|No| G[logging.INFO Continuation Line]
```
*Sources: `[src/solidlsp/language_servers/rust_analyzer.py:30-156]()`, `[src/solidlsp/language_servers/clangd_language_server.py:26-148]()`*

---

## 3. Functional Language Servers

Functional language servers manage custom module hierarchies and build tooling integration.

### Elixir (`ElixirTools`)

`ElixirTools` implements Elixir support using Expert, the official Elixir language server binary `[src/solidlsp/language_servers/elixir_tools/elixir_tools.py:45]()`.

* **Version Pinning & Pruning**: Pinned to `EXPERT_VERSION = "v0.1.10"` `[src/solidlsp/language_servers/elixir_tools/elixir_tools.py:25]()`. `_remove_outdated_expert_install` checks SHA256 hashes against `EXPERT_OUTDATED_SHA256S` and purges legacy releases that suffer from symbol crash regressions `[src/solidlsp/language_servers/elixir_tools/elixir_tools.py:34-112]()`.
* **Ignore Rules**: Automatically prunes compilation artifacts (`_build`), dependency directories (`deps`), and internal server caches (`.expert`, `.elixir_ls`) `[src/solidlsp/language_servers/elixir_tools/elixir_tools.py:59-68]()`.

### Clojure (`ClojureLSP`)

`ClojureLSP` manages clojure-lsp integration with multi-module workspace path resolution `[src/solidlsp/language_servers/clojure_lsp.py:86]()`.

* **Source-Path Synthesis**: Because clojure-lsp can miss source roots in complex monorepos, `_collect_source_paths` walks project descriptors (`deps.edn`, `project.clj`, `shadow-cljs.edn`, `bb.edn`) and extracts declared paths via `_parse_project_descriptor_paths` using best-effort regular expression matching (`_PATHS_VECTOR_RE`) `[src/solidlsp/language_servers/clojure_lsp.py:113-146]()`.

```mermaid
graph TD
    A[RepositoryRoot] --> B[Walk Project Descriptors]
    B --> C{Found deps.edn / project.clj?}
    C -->|Yes| D[_parse_project_descriptor_paths]
    D --> E[_PATHS_VECTOR_RE Regex Match]
    E --> F[Extract :paths / :extra-paths]
    F --> G[Inject into clojure-lsp initializationOptions]
    C -->|No| H[Default Workspace Discovery]
```
*Sources: `[src/solidlsp/language_servers/elixir_tools/elixir_tools.py:25-112]()`, `[src/solidlsp/language_servers/clojure_lsp.py:86-146]()`*

---

## 4. Niche and Specialized Servers

### AL Language Server (`ALLanguageServer`)

`ALLanguageServer` provides support for Microsoft Dynamics 365 Business Central AL development `[src/solidlsp/language_servers/al_language_server.py:1-73]()`.

* **VS Code Extension Integration**: Automatically downloads and extracts the official Microsoft AL extension (`ms-dynamics-smb.al`) from the Visual Studio Marketplace `[src/solidlsp/language_servers/al_language_server.py:61-68]()`.
* **Display Name Extraction**: AL language server returns fully qualified object descriptors (e.g., `Table 50000 "TEST Customer"`). `_extract_al_display_name` utilizes `_AL_OBJECT_NAME_PATTERN` to extract clean entity names (`TEST Customer`) for Serena's symbol indexers `[src/solidlsp/language_servers/al_language_server.py:75-112]()`.

```mermaid
graph TD
    A[Natural Language / System Request] --> B[ALLanguageServer]
    B --> C["_extract_al_display_name(full_name)"]
    C --> D["_AL_OBJECT_NAME_PATTERN Regex"]
    D -->|Match Quoted/Unquoted| E["Code Entity Space: Clean Display Name"]
    C -->|No Match| F[Pass Through Original Name]
```
*Sources: `[src/solidlsp/language_servers/al_language_server.py:1-112]()`*

---

## 5. Ecosystem Mapping and Architecture Summary

The following diagram bridges natural language configuration and high-level ecosystem terminology to concrete code entities and language server classes within Serena's backend.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1[C# and .NET Development]
        A2[Rust Systems Programming]
        A3[Elixir Functional Apps]
        A4[Business Central AL]
    end

    subgraph "CodeEntitySpace"
        B1[CSharpLanguageServer]
        B2[RustAnalyzer]
        B3[ElixirTools]
        B4[ALLanguageServer]
        
        C1[DependencyProvider]
        C2[_fix_module_selection_range]
        C3[_prepare_compile_commands]
        C4[_parse_project_descriptor_paths]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4

    B1 --> C1
    B2 --> C1
    B3 --> C1
    B4 --> C1
```
*Sources: `[src/solidlsp/language_servers/csharp_language_server.py:59]()`, `[src/solidlsp/language_servers/rust_analyzer.py:30]()`, `[src/solidlsp/language_servers/elixir_tools/elixir_tools.py:45]()`, `[src/solidlsp/language_servers/al_language_server.py:59]()`*

---

# Page: Runtime Dependencies

# Runtime Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/profile_search_text.py](scripts/profile_search_text.py)
- [scripts/update_downloaded_dependency_hashes.py](scripts/update_downloaded_dependency_hashes.py)
- [src/serena/util/file_proxy.py](src/serena/util/file_proxy.py)
- [src/serena/util/text_utils.py](src/serena/util/text_utils.py)
- [src/solidlsp/dependency_provider.py](src/solidlsp/dependency_provider.py)
- [src/solidlsp/language_servers/common.py](src/solidlsp/language_servers/common.py)
- [src/solidlsp/language_servers/kotlin_language_server.py](src/solidlsp/language_servers/kotlin_language_server.py)
- [src/solidlsp/ls_utils.py](src/solidlsp/ls_utils.py)
- [src/solidlsp/resources/downloaded_dependency_hashes.json](src/solidlsp/resources/downloaded_dependency_hashes.json)
- [src/solidlsp/util/zip.py](src/solidlsp/util/zip.py)
- [test/serena/test_cli_download_ls_dependencies.py](test/serena/test_cli_download_ls_dependencies.py)
- [test/serena/test_text_utils.py](test/serena/test_text_utils.py)
- [test/solidlsp/kotlin/test_kotlin_basic.py](test/solidlsp/kotlin/test_kotlin_basic.py)
- [test/solidlsp/kotlin/test_kotlin_dependency_provider.py](test/solidlsp/kotlin/test_kotlin_dependency_provider.py)
- [test/solidlsp/kotlin/test_kotlin_diagnostics.py](test/solidlsp/kotlin/test_kotlin_diagnostics.py)
- [test/solidlsp/kotlin/test_kotlin_startup.py](test/solidlsp/kotlin/test_kotlin_startup.py)
- [test/solidlsp/test_dependency_provider.py](test/solidlsp/test_dependency_provider.py)
- [test/solidlsp/test_text_coordinates.py](test/solidlsp/test_text_coordinates.py)
- [test/solidlsp/test_text_utils.py](test/solidlsp/test_text_utils.py)
- [test/solidlsp/util/test_ls_utils.py](test/solidlsp/util/test_ls_utils.py)
- [test/solidlsp/util/test_zip.py](test/solidlsp/util/test_zip.py)

</details>



This page describes how `solidlsp` language servers resolve, download, and cache their binary dependencies at runtime. It covers the `RuntimeDependency` and `RuntimeDependencyCollection` abstractions, the `LanguageServerDependencyProvider` pattern, `downloaded_dependency_hashes.json` and the hash update script, archive extraction and checksum verification, platform-specific binaries, and the `ls_resources_dir` cache.

---

## Core Abstractions

All runtime dependency management originates from the `RuntimeDependency` and `RuntimeDependencyCollection` classes defined in `solidlsp`.

### `RuntimeDependency`

`RuntimeDependency` is a dataclass representing a specific artifact required by a language server. It contains the metadata necessary to fetch, verify, and execute a binary.

| Field | Type | Purpose |
|---|---|---|
| `id` | `str` | Logical name for the dependency (e.g., `"fsautocomplete"`). |
| `platform_id` | `str \| None` | Target platform (e.g., `"linux-x64"`, `"win-x64"`, `"any"`). |
| `url` | `str \| None` | Download URL for archives or binaries. |
| `sha256` | `str \| None` | Expected SHA256 hash for integrity verification. |
| `archive_type` | `FileUtils.ArchiveType \| None` | Format: `"zip"`, `"gz"`, `"tar"`, `"binary"`, etc. |
| `binary_name` | `str \| None` | Relative path to the executable within the install directory. |
| `command` | `str \| list[str] \| None` | Shell command for installation (e.g., `dotnet tool install`). |
| `package_name` | `str \| None` | Name of the package (npm/gem/etc). |

Sources: [src/solidlsp/language_servers/common.py:20-36]()

### `RuntimeDependencyCollection`

`RuntimeDependencyCollection` manages a set of dependencies and handles the installation logic. It supports platform-specific filtering and configuration overrides.

**Key Methods:**
- `get_dependencies_for_current_platform()`: Filters the collection based on the host OS and architecture using `PlatformUtils.get_platform_id()` [src/solidlsp/language_servers/common.py:67-68]().
- `install(target_dir)`: Iterates through required dependencies, downloading from URLs via `_install_from_url` or running shell commands via `_run_command` [src/solidlsp/language_servers/common.py:86-102]().
- `_run_command(command, cwd)`: Executes installation scripts using `subprocess_run`. On non-Windows systems, it attempts to use `pwd.getpwuid` to determine the user context for the process [src/solidlsp/language_servers/common.py:105-130]().

Sources: [src/solidlsp/language_servers/common.py:38-154]()

---

## Platform Detection

Serena uses `PlatformUtils` to determine the environment, which is critical for selecting the correct binary or archive.

**Supported platform IDs:**
- `win-x64`, `win-arm64`
- `osx-x64`, `osx-arm64`
- `linux-x64`, `linux-arm64`

Implementations map these to upstream-specific suffixes and packaging formats (e.g., Kotlin LSP using platform-specific artifacts) [src/solidlsp/language_servers/kotlin_language_server.py:85-92]().

Sources: [src/solidlsp/ls_utils.py:10-15](), [src/solidlsp/language_servers/common.py:67-68](), [src/solidlsp/language_servers/kotlin_language_server.py:85-92]()

---

## `LanguageServerDependencyProvider` Pattern

Language servers implement the `DependencyProvider` pattern to isolate the logic of "finding/installing the binary" from the "running the server" logic.

### Dependency Provider Class Hierarchy

```mermaid
classDiagram
    class SolidLanguageServer {
        -_setup_runtime_dependencies()
        -_create_dependency_provider()
        +ls_resources_dir
    }
    class LanguageServerDependencyProvider {
        <<interface>>
        +custom_settings
        +ls_resources_dir
        +create_launch_command()
    }
    class LanguageServerDependencyProviderBaseCommand {
        <<abstract>>
        -_create_default_base_command()
        -_create_launch_command_from_base_command()
    }
    class LanguageServerDependencyProviderSinglePath {
        <<abstract>>
        -_get_or_install_core_dependency()
        -_create_launch_command()
    }
    
    SolidLanguageServer o-- LanguageServerDependencyProvider
    LanguageServerDependencyProvider <|-- LanguageServerDependencyProviderBaseCommand
    LanguageServerDependencyProviderBaseCommand <|-- LanguageServerDependencyProviderSinglePath
```

Sources: [src/solidlsp/dependency_provider.py:22-158]()

- **`LanguageServerDependencyProvider`**: Base interface for preparing language server dependencies [src/solidlsp/dependency_provider.py:22-64]().
- **`LanguageServerDependencyProviderSinglePath`**: For servers resulting in a single core dependency path (e.g., `KotlinLanguageServer`) [src/solidlsp/dependency_provider.py:139-158]().
- **`LanguageServerDependencyProviderBaseCommand`**: Handles user overrides for `ls_base_cmd`, `ls_path`, and `ls_args` centrally [src/solidlsp/dependency_provider.py:65-137]().

---

## Hash Database and Update Script

Integrity verification for downloaded artifacts relies on a centralized hash store.

- **`downloaded_dependency_hashes.json`**: Located in `src/solidlsp/resources/downloaded_dependency_hashes.json`, this database maps absolute download URLs to their expected SHA256 checksum strings [src/solidlsp/resources/downloaded_dependency_hashes.json:1-48]().
- **Hash Update Script**: The script `scripts/update_downloaded_dependency_hashes.py` triggers checksum re-computation across registered language server dependency providers (such as `EclipseJDTLS`, `EmmyLuaLanguageServer`, `ErlangLanguageServer`, `KotlinLanguageServer`, `NextflowLanguageServer`, and `VBNetLanguageServer`) [scripts/update_downloaded_dependency_hashes.py:1-19]().

Sources: [src/solidlsp/resources/downloaded_dependency_hashes.json:1-48](), [scripts/update_downloaded_dependency_hashes.py:1-19]()

---

## Archive Extraction and Checksum Verification

When a runtime dependency specifies a download URL, Serena performs secure fetching and extraction.

### Runtime Dependency Verification & Extraction Flow

```mermaid
flowchart TD
    Start["RuntimeDependency.install()"] --> CheckURL["Check dep.url exists"]
    CheckURL --> Fetch["FileUtils.download_and_extract_archive_verified()"]
    Fetch --> Verify["Verify SHA256 against downloaded_dependency_hashes.json"]
    Verify --> Extract["Extract via SafeZipExtractor or tarfile"]
    Extract --> Permissions["Restore Unix Permission Bits (posix)"]
    Permissions --> Done["Target Directory Ready"]
```

Sources: [src/solidlsp/language_servers/common.py:133-154](), [src/solidlsp/util/zip.py:14-116]()

- **Checksum Verification**: `FileUtils.download_and_extract_archive_verified` validates the downloaded stream against the expected SHA256 hash before disk extraction [src/solidlsp/language_servers/common.py:139-152]().
- **Safe Extraction**: `SafeZipExtractor` handles long file paths on Windows, validates include/exclude patterns, and preserves POSIX file execution permissions [src/solidlsp/util/zip.py:14-116]().

---

## Platform-Specific Binaries & Installation Strategies

Language servers may package binaries differently depending on the operating system and architecture:

- **npm-based (TypeScript, Intelephense)**: Uses `build_npm_install_command` to execute pinned `npm install` routines within isolated directories [src/solidlsp/language_servers/common.py:156-160]().
- **Direct Archive Downloads (Kotlin, Groovy, JDTLS)**: Maps platform keys (e.g., `"win-x64"`, `"linux-arm64"`) to specific archive formats (`.zip`, `.tar.gz`, `.sit`) and extracts launchers into the cache [src/solidlsp/language_servers/kotlin_language_server.py:85-92]().

Sources: [src/solidlsp/language_servers/common.py:156-160](), [src/solidlsp/language_servers/kotlin_language_server.py:85-92]()

---

## `ls_resources_dir` Cache

The `ls_resources_dir` serves as the central storage directory for all runtime dependencies and language server caches.

### Resource Cache Data Flow

```mermaid
flowchart TD
    Config["SolidLSPSettings"] --> Dir["ls_resources_dir (property)"]
    Dir --> Provider["LanguageServerDependencyProvider"]
    
    subgraph "Storage Layout (~/.solidlsp/language_servers/static/)"
    sub["ls_resources_dir/"]
    sub --> Kotlin["kotlin_language_server/"]
    sub --> Groovy["groovy-lsp/"]
    sub --> JDTLS["eclipse-jdtls-1.34.0/"]
    end
    
    Provider --> sub
    sub --> Launch["create_launch_command()"]
```

Sources: [src/solidlsp/settings.py:52-53](), [src/solidlsp/language_servers/kotlin_language_server.py:127-129](), [src/solidlsp/dependency_provider.py:28-36]()

---

# Page: Caching and File Buffers

# Caching and File Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/solidlsp/ls.py](src/solidlsp/ls.py)
- [src/solidlsp/ls_types.py](src/solidlsp/ls_types.py)
- [src/solidlsp/lsp_protocol_handler/lsp_constants.py](src/solidlsp/lsp_protocol_handler/lsp_constants.py)
- [src/solidlsp/util/cache.py](src/solidlsp/util/cache.py)
- [src/solidlsp/util/pickle_util.py](src/solidlsp/util/pickle_util.py)
- [test/solidlsp/test_file_buffer_reopen_version.py](test/solidlsp/test_file_buffer_reopen_version.py)

</details>



## Purpose and Scope

This document describes symbol caching (`load_cache`, `save_cache`, `SafePickleLoader`, cache versioning and invalidation) and `LSPFileBuffer` in-memory content tracking (`didOpen`/`didChange` notifications, `open_file`, and text mutation helpers) within the `SolidLanguageServer` framework.

For information about the broader language server architecture, see [6.1 SolidLanguageServer Framework](). For details on language server lifecycle management, see [6.2 Language Server Manager]().

Sources: [src/solidlsp/ls.py:95-172](), [src/solidlsp/util/cache.py:13-30](), [src/solidlsp/util/pickle_util.py:43-50]()

## Document Symbol Caching and Persistence

The caching system implements a two-tier architecture that separates raw LSP responses from processed symbol data. Caches are persisted to disk using the `load_cache` and `save_cache` utilities found in `solidlsp.util.cache`.

### Versioning and `SafePickleLoader`
To prevent loading incompatible data after code updates, every cache file is saved with a `__cache_version`. The `load_cache` function checks this version before returning cached objects [src/solidlsp/util/cache.py:13-25](). Additionally, `SafePickleLoader` provides secure unpickling by restricting allowed global classes and builtins [src/solidlsp/util/pickle_util.py:43-50]().

**System Entity Mapping: Caching & Persistence**
```mermaid
graph TB
    subgraph "Natural Language Space"
        CacheInvalidation["Cache Invalidation and Versioning"]
        SecureLoading["Secure Pickle Loading"]
    end

    subgraph "Code Entity Space"
        LoadCache["load_cache(path, version, loader)"]
        SaveCache["save_cache(path, version, obj)"]
        SafeLoader["SafePickleLoader"]
        Unpickler["_SafeUnpickler"]
    end

    CacheInvalidation -.-> LoadCache
    CacheInvalidation -.-> SaveCache
    SecureLoading -.-> SafeLoader
    SafeLoader -.-> Unpickler

    LoadCache --> SaveCache
    SafeLoader --> LoadCache
```
Sources: [src/solidlsp/util/cache.py:13-30](), [src/solidlsp/util/pickle_util.py:7-50]()

## LSPFileBuffer and In-Memory Content Tracking

`LSPFileBuffer` stores the contents of an open LSP file in memory, keeping track of its absolute path, URI, encoding, version, language ID, reference count, and association with a `SolidLanguageServer` [src/solidlsp/ls.py:95-125]().

### Content Tracking and Synchronization
The buffer maintains the file's contents, content hashes, and modification dates. When opened or synchronized, it ensures the language server is notified of the latest state [src/solidlsp/ls.py:126-168]().

**System Entity Mapping: File Buffer & Lifecycle**
```mermaid
graph TB
    subgraph "Natural Language Space"
        In-MemoryBuffer["In-Memory Content Tracking"]
        NotificationSystem["LSP Notifications (didOpen / didChange)"]
    end

    subgraph "Code Entity Space"
        Buffer["LSPFileBuffer"]
        OpenMethod["_open_in_ls()"]
        CloseMethod["close()"]
        LS["SolidLanguageServer"]
    end

    In-MemoryBuffer -.-> Buffer
    NotificationSystem -.-> OpenMethod
    Buffer --> OpenMethod
    Buffer --> CloseMethod
    OpenMethod --> LS
```
Sources: [src/solidlsp/ls.py:95-172]()

## Lifecycle Notifications (`didOpen`, `didChange`, `didClose`)

When an `LSPFileBuffer` is initialized with `open_in_ls=True`, or when `_open_in_ls()` is invoked:
- If the file is not yet open in the language server, it issues a `did_open_text_document` notification containing the URI, language ID, initial version, and current text [src/solidlsp/ls.py:126-144]().
- If the file is already open but modified on disk (detected via file modification timestamp changes), it increments the document version and issues a `did_change_text_document` notification with the updated content [src/solidlsp/ls.py:145-167]().
- When closing, it triggers `did_close_text_document` [src/solidlsp/ls.py:169-172]().

Sources: [src/solidlsp/ls.py:95-172](), [test/solidlsp/test_file_buffer_reopen_version.py:1-65]()

## Text Mutation Helpers and File Synchronization

File buffers coordinate with text utilities and language server interfaces to handle file mutations, range-based edits, and robust version incrementing upon re-opening after disk changes.

Sources: [src/solidlsp/ls.py:95-172](), [test/solidlsp/test_file_buffer_reopen_version.py:35-57]()

## Key Classes and Functions

| Entity | Location | Role |
| :--- | :--- | :--- |
| `LSPFileBuffer` | [src/solidlsp/ls.py:95]() | Manages in-memory content, versions, and LSP synchronization. |
| `load_cache` | [src/solidlsp/util/cache.py:13]() | Deserializes pickle files with cache version checking. |
| `save_cache` | [src/solidlsp/util/cache.py:28]() | Serializes objects with a cache version header. |
| `SafePickleLoader` | [src/solidlsp/util/pickle_util.py:43]() | Restricts unpickling to safe builtins and allowed classes. |

Sources: [src/solidlsp/ls.py:95-172](), [src/solidlsp/util/cache.py:13-30](), [src/solidlsp/util/pickle_util.py:43-50]()

---

# Page: Symbol Abstraction

# Symbol Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serena/code_editor.py](src/serena/code_editor.py)
- [src/serena/symbol.py](src/serena/symbol.py)
- [src/serena/tools/__init__.py](src/serena/tools/__init__.py)
- [src/serena/tools/cmd_tools.py](src/serena/tools/cmd_tools.py)
- [src/serena/tools/file_tools.py](src/serena/tools/file_tools.py)
- [src/serena/tools/jetbrains_tools.py](src/serena/tools/jetbrains_tools.py)
- [src/serena/tools/memory_tools.py](src/serena/tools/memory_tools.py)
- [src/serena/tools/symbol_tools.py](src/serena/tools/symbol_tools.py)
- [src/serena/tools/tools_base.py](src/serena/tools/tools_base.py)
- [src/solidlsp/ls.py](src/solidlsp/ls.py)
- [src/solidlsp/ls_types.py](src/solidlsp/ls_types.py)
- [src/solidlsp/lsp_protocol_handler/lsp_constants.py](src/solidlsp/lsp_protocol_handler/lsp_constants.py)
- [src/solidlsp/util/cache.py](src/solidlsp/util/cache.py)
- [src/solidlsp/util/pickle_util.py](src/solidlsp/util/pickle_util.py)
- [test/resources/repos/python/test_repo/test_repo/variables.py](test/resources/repos/python/test_repo/test_repo/variables.py)
- [test/serena/test_serena_agent.py](test/serena/test_serena_agent.py)
- [test/serena/test_symbol.py](test/serena/test_symbol.py)
- [test/solidlsp/bash/test_bash_basic.py](test/solidlsp/bash/test_bash_basic.py)
- [test/solidlsp/dart/test_dart_basic.py](test/solidlsp/dart/test_dart_basic.py)
- [test/solidlsp/python/test_symbol_retrieval.py](test/solidlsp/python/test_symbol_retrieval.py)
- [test/solidlsp/ruby/test_ruby_symbol_retrieval.py](test/solidlsp/ruby/test_ruby_symbol_retrieval.py)

</details>



This page covers the symbol model used throughout Serena: the class hierarchy, location types, name path system, and the `LanguageServerSymbolRetriever` that queries language servers for symbols. All relevant code lives in [`src/serena/symbol.py`](). For the code editing operations that *act on* these symbols, see [Code Editor Operations (6.7)](). For the tools that expose symbols to the LLM agent, see [Symbolic Code Tools (7.3)]().

---

## Class Hierarchy

Serena models a code symbol (class, function, method, variable, etc.) through an abstract `Symbol` base class with two concrete implementations: one backed by the LSP layer (`LanguageServerSymbol`) and one backed by the JetBrains plugin (`JetBrainsSymbol`).

**Symbol Abstraction Class Hierarchy**

```mermaid
classDiagram
    class Symbol {
        <<abstract>>
        +get_body_start_position() PositionInFile
        +get_body_end_position() PositionInFile
        +get_body_start_position_or_raise() PositionInFile
        +get_body_end_position_or_raise() PositionInFile
        +is_neighbouring_definition_separated_by_empty_line() bool
    }

    class LanguageServerSymbol {
        +symbol_root: UnifiedSymbolInformation
        +name: str
        +symbol_kind: SymbolKind
        +line: int
        +column: int
        +relative_path: str
        +overload_idx: int
        +body: str
        +location: LanguageServerSymbolLocation
        +get_name_path() str
        +iter_name_path_components_reversed() Iterator
        +iter_children() Iterator
        +iter_ancestors() Iterator
        +find(name_path_pattern) list
        +to_dict(...) OutputDict
        +is_low_level() bool
    }

    class JetBrainsSymbol {
        -_dict: SymbolDTO
        -_project: Project
        +get_name_path() str
        +get_relative_path() str
        +get_file_content() str
        +get_body_start_position() PositionInFile
        +get_body_end_position() PositionInFile
        +is_position_in_file_available() bool
    }

    Symbol <|-- LanguageServerSymbol
    Symbol <|-- JetBrainsSymbol
```

Sources: [`src/serena/symbol.py:88-132`](), [`src/serena/symbol.py:211-507`](), [`src/serena/symbol.py:855-958`]()

---

## Location and Position Types

Two small dataclasses represent positions within the file system.

| Class | Fields | Purpose |
|---|---|---|
| `LanguageServerSymbolLocation` | `relative_path`, `line`, `column` | Uniquely identifies a symbol's identifier position within the project |
| `PositionInFile` | `line` (0-based), `col` (0-based) | Character position for editor operations; converts to LSP `Position` via `to_lsp_position()` |

`LanguageServerSymbolLocation` is the canonical key for identifying a symbol. If `relative_path` is `None`, the symbol is defined outside the project scope (e.g., in a library) [`src/serena/symbol.py:37-40`](). Its `has_position_in_file()` method checks that all three fields are non-`None`, which is required before performing operations like rename or reference lookup [`src/serena/symbol.py:62-64`]().

`PositionInFile` is used by `CodeEditor` for insert/delete operations and converts to the LSP `Position` type via `to_lsp_position()` [`src/serena/symbol.py:81-86`]() using the `solidlsp.ls_types.Position` definition.

Sources: [`src/serena/symbol.py:31-86`](), [`src/serena/code_editor.py:13-17`]()

---

## LanguageServerSymbol

`LanguageServerSymbol` wraps a `UnifiedSymbolInformation` dict (from the `solidlsp` layer) and exposes it through typed properties and methods.

**Key properties:**

| Property | Description |
|---|---|
| `name` | Symbol identifier (e.g., `"MyClass"`) |
| `symbol_kind` | `SymbolKind` enum value (Class, Method, Function, Variable, etc.) |
| `symbol_kind_name` | String name of the kind |
| `line` / `column` | Position of the identifier, from `selectionRange.start` |
| `relative_path` | File-relative path from the location dict |
| `location` | Returns a `LanguageServerSymbolLocation` |
| `body_start_position` / `body_end_position` | Full range of the symbol's body, from `location.range` |
| `body` | Source text of the symbol, if populated |
| `overload_idx` | 0-based index for overloaded symbols (e.g., Java methods) |

**Tree navigation:**

- `iter_children()` — yields direct child `LanguageServerSymbol` instances [`src/serena/symbol.py:350-352`]()
- `iter_ancestors(up_to_symbol_kind)` — walks up the parent chain, stopping before the given kind (commonly `SymbolKind.File`) [`src/serena/symbol.py:354-365`]()
- `get_parent()` — returns the immediate parent symbol or `None` [`src/serena/symbol.py:367-369`]()
- `find(name_path_pattern, ...)` — traverses the subtree, returning all matching symbols [`src/serena/symbol.py:379-388`]()

**Serialization:**

`to_dict()` converts a symbol (and optionally its children up to a configurable `depth`) to a plain dict. The `OutputDict` TypedDict defines the possible keys: `name`, `name_path`, `kind`, `location`, `body_location`, `body`, `children`, `relative_path` [`src/serena/symbol.py:434-500`]().

`is_low_level()` returns `True` for kinds at or above `SymbolKind.Variable` (variables, constants, etc.), used by `GetSymbolsOverviewTool` to filter out noise [`src/serena/symbol.py:502-507`]().

Sources: [`src/serena/symbol.py:211-507`]()

---

## Name Paths and NamePathMatcher

### Name Paths

A *name path* is a `/`-separated string representing a symbol's position within the symbol tree of a source file. It does not include the file path.

Examples:
- `"MyClass"` — top-level class
- `"MyClass/my_method"` — method inside a class
- `"MyClass/my_method[1]"` — second overload (0-based) of an overloaded method

The separator is the constant `NAME_PATH_SEP = "/"` ([`src/serena/symbol.py:28`]()).

`LanguageServerSymbol.get_name_path()` builds the path by calling `iter_name_path_components_reversed()`, which yields `NamePathComponent` instances for the symbol itself followed by each ancestor up to (but not including) `SymbolKind.File` [`src/serena/symbol.py:332-339`]().

### NamePathComponent

`NamePathComponent` holds a single segment: a `name` string and an optional `overload_idx` [`src/serena/symbol.py:133-136`](). Its `__repr__` produces `"name"` or `"name[idx]"` [`src/serena/symbol.py:138-142`]().

### NamePathMatcher

`NamePathMatcher` compiles a pattern string and matches it against a symbol's name path. Pattern syntax:

| Pattern form | Example | Behavior |
|---|---|---|
| Simple name | `"my_method"` | Matches any symbol named `my_method` at any nesting level |
| Relative path | `"MyClass/my_method"` | Matches any symbol whose name path ends with `MyClass/my_method` |
| Absolute path | `"/MyClass/my_method"` | Exact full match; no ancestor segments allowed |
| With overload | `"MyClass/my_method[1]"` | Matches only the second overload |

Substring matching (controlled by the `substring_matching` flag) applies only to the **last** path component, enabling queries like `"get"` matching `"getName"` [`src/serena/symbol.py:160-180`]().

**NamePathMatcher Resolution Flow**

```mermaid
flowchart TD
    P["pattern string"]
    A["NamePathMatcher.__init__"]
    B{"starts with '/'?"}
    C["_is_absolute_pattern = True"]
    D["_is_absolute_pattern = False"]
    E["parse components via PatternComponent.from_string()"]
    F["matches_ls_symbol(symbol)"]
    G["iter_name_path_components_reversed()"]
    H["compare pattern components in reverse"]
    I{"absolute? check no more components"}
    J["True / False"]

    P --> A
    A --> B
    B -->|yes| C
    B -->|no| D
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [`src/serena/symbol.py:145-208`](), [`test/serena/test_symbol.py:11-140`]()

---

## LanguageServerSymbolRetriever

`LanguageServerSymbolRetriever` is the main entry point for querying the language server(s) for symbols. It accepts a `Project` instance and routes requests based on file extension using the `LanguageServerManager`.

**Component relationships:**

```mermaid
flowchart LR
    Tools["Tool subclasses\n(symbol_tools.py)"]
    Retriever["LanguageServerSymbolRetriever"]
    Project["Project"]
    LSManager["LanguageServerManager"]
    LSS["SolidLanguageServer"]
    LS["LanguageServerSymbol"]

    Tools -->|"create_language_server_symbol_retriever()"| Retriever
    Retriever --> Project
    Project --> LSManager
    LSManager -->|"get_language_server(relative_path)"| LSS
    Retriever -->|"wraps results as"| LS
    LSS -->|"request_full_symbol_tree()"| Retriever
```

### Core Methods

| Method | Description |
|---|---|
| `find(name_path_pattern, ...)` | Queries the full symbol tree across all language servers, applies `NamePathMatcher`, returns `list[LanguageServerSymbol]` [`src/serena/symbol.py:736-773`]() |
| `find_unique(name_path_pattern, ...)` | Like `find`, but raises `ValueError` if not exactly one match [`src/serena/symbol.py:775-800`]() |
| `find_by_location(location)` | Locates a symbol by its `LanguageServerSymbolLocation` [`src/serena/symbol.py:718-734`]() |
| `find_referencing_symbols(name_path, relative_file_path, ...)` | Finds all symbols referencing the named symbol (uses `find_unique` then `find_referencing_symbols_by_location`) [`src/serena/symbol.py:823-833`]() |
| `find_referencing_symbols_by_location(symbol_location, ...)` | Calls `request_referencing_symbols` on the appropriate language server [`src/serena/symbol.py:835-853`]() |
| `get_symbol_overview(relative_path)` | Returns a `dict[str, list[LanguageServerSymbol]]` mapping file paths to top-level symbols [`src/serena/symbol.py:802-821`]() |
| `request_info_for_symbol(symbol)` | Issues a hover request for a single symbol, returning the hover text [`src/serena/symbol.py:701-707`]() |
| `request_info_for_symbol_batch(symbols)` | Batch hover requests, grouped by file and bounded by a time budget (`symbol_info_budget`) [`src/serena/symbol.py:593-699`]() |

### find_unique Disambiguation Logic

When multiple symbols match a pattern, `find_unique` attempts a secondary disambiguation: if exactly one candidate has the pattern as its exact `get_name_path()` result, that one is returned [`src/serena/symbol.py:790-795`]() [`test/serena/test_serena_agent.py:1-223`](). Otherwise, a `ValueError` is raised listing all candidates.

Sources: [`src/serena/symbol.py:540-853`]()

---

## ReferenceInLanguageServerSymbol

`ReferenceInLanguageServerSymbol` is a dataclass returned by reference-finding operations. It records:

- `symbol: LanguageServerSymbol` — the symbol *containing* the reference (not the referenced symbol)
- `line: int` — 0-based line of the reference within that symbol
- `character: int` — 0-based column of the reference

It is constructed from `LSPReferenceInSymbol` via `from_lsp_reference()` [`src/serena/symbol.py:523-537`]().

Sources: [`src/serena/symbol.py:510-537`]()

---

## Hover Info and the Symbol Info Budget

`request_info_for_symbol_batch()` groups symbols by file to minimize language server overhead, then issues hover requests. A configurable time budget (`symbol_info_budget`, in seconds) caps total hover time:

- Budget is read from `ProjectConfig.symbol_info_budget`, falling back to `SerenaConfig.symbol_info_budget`, then a default of 10 seconds [`src/serena/symbol.py:608-613`]().
- When the budget is exceeded, remaining symbols receive `info=None` and the batch terminates early [`src/serena/symbol.py:643-645`]().
- Setting `symbol_info_budget=0` disables the cap entirely [`src/serena/symbol.py:616`]().

Sources: [`src/serena/symbol.py:593-699`]()

---

## JetBrainsSymbol

`JetBrainsSymbol` implements the `Symbol` interface over a `SymbolDTO` dict returned by the JetBrains plugin. Unlike `LanguageServerSymbol`, it does not carry the full symbol tree in memory; instead, it reads file content on demand via `get_file_content()` (with caching) [`src/serena/symbol.py:878-887`]().

Body positions are computed by scanning the raw file text for the `text_range` offsets provided in the `SymbolDTO` [`src/serena/symbol.py:900-922`](). The `is_position_in_file_available()` method checks whether `text_range` is present before attempting position computation [`src/serena/symbol.py:894-895`]().

Sources: [`src/serena/symbol.py:855-958`]()

---

## SymbolDictGrouper Classes

Both `LanguageServerSymbolDictGrouper` and `JetBrainsSymbolDictGrouper` organize flat lists of symbol dicts into nested structures grouped by specified keys. They are used by the tool layer to produce compact, LLM-friendly JSON output.

Example usage in `GetSymbolsOverviewTool`:
```python
# Group by kind, collapse if only one symbol of that kind exists
symbol_dict_grouper = LanguageServerSymbolDictGrouper(["kind"], ["kind"], collapse_singleton=True)
```
([`src/serena/tools/symbol_tools.py:51-54`]())

Sources: [`src/serena/tools/symbol_tools.py:35-83`](), [`src/serena/symbol.py:961-1057`]()

---

## Integration with Tools and CodeEditor

**Data flow from language server to LLM tool result:**

```mermaid
flowchart TD
    LLM["LLM Agent\n(Tool call)"]
    Tool["FindSymbolTool / GetSymbolsOverviewTool\n(symbol_tools.py)"]
    Retriever["LanguageServerSymbolRetriever\n(symbol.py)"]
    Project["Project\n(project.py)"]
    LSM["LanguageServerManager\n(ls_manager.py)"]
    LSS["SolidLanguageServer\n(solidlsp)"]
    LSSymbol["LanguageServerSymbol\n(symbol.py)"]
    Grouper["LanguageServerSymbolDictGrouper\n(symbol.py)"]
    JSON["JSON result string"]

    LLM -->|"MCP tool call"| Tool
    Tool -->|"create_language_server_symbol_retriever()"| Retriever
    Retriever --> Project
    Project --> LSM
    LSM --> LSS
    LSS -->|"request_full_symbol_tree()"| Retriever
    Retriever -->|"wraps as"| LSSymbol
    LSSymbol -->|"to_dict()"| Grouper
    Grouper -->|"group()"| JSON
    JSON -->|"_limit_length()"| LLM
```

**Data flow from tool to editor:**

```mermaid
flowchart TD
    Edit["ReplaceSymbolBodyTool / DeleteSymbolTool\n(symbol_tools.py)"]
    Editor["LanguageServerCodeEditor\n(code_editor.py)"]
    Retriever2["LanguageServerSymbolRetriever\n(symbol.py)"]
    FindUnique["find_unique(name_path, relative_file_path)"]
    Sym["LanguageServerSymbol"]
    Pos["get_body_start_position()\nget_body_end_position()"]
    FileOp["edited_file_context()\ndelete_text_between_positions()\ninsert_text_at_position()"]

    Edit -->|"create_code_editor()"| Editor
    Editor --> Retriever2
    Retriever2 --> FindUnique
    FindUnique --> Sym
    Sym --> Pos
    Pos --> FileOp
```

Sources: [`src/serena/tools/symbol_tools.py:73-146`](), [`src/serena/symbol.py:540-853`](), [`src/serena/code_editor.py:110-129`]()

---

## Summary Table

| Class / Type | File | Role |
|---|---|---|
| `Symbol` | [`src/serena/symbol.py:88`]() | Abstract base; body position interface |
| `LanguageServerSymbol` | [`src/serena/symbol.py:211`]() | LSP-backed symbol; wraps `UnifiedSymbolInformation` |
| `JetBrainsSymbol` | [`src/serena/symbol.py:855`]() | JetBrains-backed symbol; wraps `SymbolDTO` |
| `LanguageServerSymbolLocation` | [`src/serena/symbol.py:31`]() | Unique identifier for a symbol's position |
| `PositionInFile` | [`src/serena/symbol.py:67`]() | Character position for editor operations |
| `NamePathComponent` | [`src/serena/symbol.py:133`]() | Single segment of a name path |
| `NamePathMatcher` | [`src/serena/symbol.py:145`]() | Pattern matching logic for name paths |
| `LanguageServerSymbolRetriever` | [`src/serena/symbol.py:540`]() | Query interface to LSP symbol data |
| `ReferenceInLanguageServerSymbol` | [`src/serena/symbol.py:510`]() | Reference location within a containing symbol |
| `LanguageServerSymbolDictGrouper` | [`src/serena/symbol.py:961`]() | Groups symbol dicts for compact JSON output |
| `JetBrainsSymbolDictGrouper` | [`src/serena/symbol.py:1027`]() | Same, for JetBrains symbol dicts |

Sources: [`src/serena/symbol.py:1-1057`]()

---

# Page: Code Editor Operations

# Code Editor Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/070_security.md](docs/02-usage/070_security.md)
- [src/serena/code_editor.py](src/serena/code_editor.py)
- [src/serena/symbol.py](src/serena/symbol.py)
- [src/serena/tools/__init__.py](src/serena/tools/__init__.py)
- [src/serena/tools/cmd_tools.py](src/serena/tools/cmd_tools.py)
- [src/serena/tools/file_tools.py](src/serena/tools/file_tools.py)
- [src/serena/tools/jetbrains_tools.py](src/serena/tools/jetbrains_tools.py)
- [src/serena/tools/memory_tools.py](src/serena/tools/memory_tools.py)
- [src/serena/tools/symbol_tools.py](src/serena/tools/symbol_tools.py)
- [src/serena/tools/tools_base.py](src/serena/tools/tools_base.py)
- [src/serena/util/file_system.py](src/serena/util/file_system.py)
- [src/serena/util/inspection.py](src/serena/util/inspection.py)
- [src/solidlsp/language_servers/devsense_php_language_server.py](src/solidlsp/language_servers/devsense_php_language_server.py)
- [test/resources/repos/typescript/test_repo/symbol_body.ts](test/resources/repos/typescript/test_repo/symbol_body.ts)
- [test/serena/__snapshots__/test_symbol_editing.ambr](test/serena/__snapshots__/test_symbol_editing.ambr)
- [test/serena/test_code_editor_atomic_writes.py](test/serena/test_code_editor_atomic_writes.py)
- [test/serena/test_path_confinement.py](test/serena/test_path_confinement.py)
- [test/serena/test_serena_agent.py](test/serena/test_serena_agent.py)
- [test/serena/test_symbol.py](test/serena/test_symbol.py)
- [test/serena/test_symbol_editing.py](test/serena/test_symbol_editing.py)
- [test/serena/util/test_file_system.py](test/serena/util/test_file_system.py)
- [test/solidlsp/php/test_devsense_php_language_server.py](test/solidlsp/php/test_devsense_php_language_server.py)
- [test/solidlsp/typescript/test_typescript_basic.py](test/solidlsp/typescript/test_typescript_basic.py)

</details>



This page documents the `CodeEditor` abstraction and its implementations, which provide atomic file editing operations for source code. The code editor operates on `Symbol` objects to perform precise edits based on symbol locations retrieved from language servers or JetBrains plugins. For information about symbol retrieval and querying, see `6.6 Symbol Abstraction`. For tools that use the code editor, see `7.3 Tool Reference`.

---

## Code Editor Architecture

The `CodeEditor` is an abstract base class that defines a unified interface for editing source code files. It is implemented by two concrete backends that differ in how they interact with the underlying code intelligence systems.

### Class Hierarchy

Title: "Code Editor Class Hierarchy"
```mermaid
classDiagram
    class CodeEditor~TSymbol~ {
        <<abstract>>
        +str project_root
        +str encoding
        +str newline
        +edited_file_context(relative_path) Iterator[EditedFile]
        +replace_body(name_path, relative_file_path, body)
        +insert_after_symbol(name_path, relative_file_path, body)
        +insert_before_symbol(name_path, relative_file_path, body)
        +delete_symbol(name_path, relative_file_path)
        +rename_symbol(name_path, relative_file_path, new_name) str
        +insert_at_line(relative_path, line, content)
        +delete_lines(relative_path, start_line, end_line)
        -_find_unique_symbol(name_path, relative_file_path) TSymbol
        -_open_file_context(relative_path) Iterator[EditedFile]
        -_save_edited_file(edited_file)
    }
    
    class LanguageServerCodeEditor {
        -LanguageServerSymbolRetriever _symbol_retriever
        +_find_unique_symbol(name_path, relative_file_path) LanguageServerSymbol
        +rename_symbol(name_path, relative_file_path, new_name) str
        -_get_language_server(relative_path) SolidLanguageServer
        -_apply_workspace_edit(workspace_edit) int
    }
    
    class JetBrainsCodeEditor {
        -Project _project
        +_find_unique_symbol(name_path, relative_file_path) JetBrainsSymbol
        +rename_symbol(name_path, relative_file_path, new_name) str
    }
    
    class EditedFile {
        <<abstract>>
        +str relative_path
        +get_contents() str
        +set_contents(contents)
        +delete_text_between_positions(start_pos, end_pos)
        +insert_text_at_position(pos, text)
    }
    
    CodeEditor <|-- LanguageServerCodeEditor
    CodeEditor <|-- JetBrainsCodeEditor
    CodeEditor +-- EditedFile
    CodeEditor ..> Symbol : uses
    LanguageServerCodeEditor ..> LanguageServerSymbol : finds
    JetBrainsCodeEditor ..> JetBrainsSymbol : finds
```

Sources: [src/serena/code_editor.py:26-41](), [src/serena/code_editor.py:246-252](), [src/serena/code_editor.py:381-386]()

---

## EditedFile Context Manager Pattern

All file editing operations use a context manager pattern that ensures atomic file modifications. The `EditedFile` abstraction provides low-level text manipulation operations.

### EditedFile Interface

| Method | Description | Parameters | Returns |
|--------|-------------|------------|---------|
| `get_contents()` | Retrieve current file contents | None | `str` |
| `set_contents(contents)` | Replace entire file contents | `contents: str` | `None` |
| `delete_text_between_positions(start_pos, end_pos)` | Delete text range | `start_pos: PositionInFile`<br>`end_pos: PositionInFile` | `None` |
| `insert_text_at_position(pos, text)` | Insert text at position | `pos: PositionInFile`<br>`text: str` | `None` |

### Position Representation

The `PositionInFile` dataclass represents a character position within a file using 0-based line and column indices [src/serena/symbol.py:67-80](). This structure is used to interface with the `LSPFileBuffer` and language server `Position` types via `to_lsp_position()` [src/serena/symbol.py:81-86]().

```python
@dataclass
class PositionInFile:
    line: int      # 0-based line number
    col: int       # 0-based column number
```

Sources: [src/serena/symbol.py:67-86](), [src/serena/code_editor.py:33-58]()

---

## File Editing Workflow

The context manager pattern ensures that file edits are atomic: the file is opened, modified in memory (or via an LSP buffer), and saved using atomic writes (`write_file_atomic`) only when the context exits successfully.

Title: "File Editing Data Flow (Natural Language Space to Code Entity Space)"
```mermaid
sequenceDiagram
    participant Tool as "ReplaceSymbolBodyTool"
    participant Editor as "LanguageServerCodeEditor"
    participant Context as "edited_file_context"
    participant EditedFile as "EditedFile"
    participant LS as "SolidLanguageServer"
    participant FS as "write_file_atomic"
    
    Tool->>Editor: "replace_body('MyClass/my_method', 'src/main.py', 'new body')"
    Editor->>Editor: "_find_unique_symbol('MyClass/my_method', 'src/main.py')"
    Note over Editor: "Uses LanguageServerSymbolRetriever"
    
    Editor->>Context: "Enter edited_file_context('src/main.py')"
    Context->>EditedFile: "_open_file_context('src/main.py')"
    EditedFile->>LS: "Open file buffer (LSPFileBuffer)"
    LS-->>EditedFile: "Buffer handle"
    Context-->>Editor: "EditedFile instance"
    
    Editor->>EditedFile: "delete_text_between_positions(start, end)"
    EditedFile->>LS: "Update buffer (didChange)"
    Editor->>EditedFile: "insert_text_at_position(start, 'new body')"
    EditedFile->>LS: "Update buffer (didChange)"
    
    Editor->>Context: "Exit edited_file_context"
    Context->>Editor: "_save_edited_file(edited_file)"
    Editor->>EditedFile: "get_contents()"
    EditedFile-->>Editor: "Modified contents from LSPFileBuffer"
    Editor->>FS: "write_file_atomic(abs_path, new_contents, ...)"
    
    Editor-->>Tool: "Operation Complete"
```

Sources: [src/serena/code_editor.py:83-97](), [src/serena/code_editor.py:110-129](), [src/serena/code_editor.py:276-287](), [src/serena/tools/tools_base.py:67-68]()

---

## Symbol-Based Edit Operations

The `CodeEditor` provides high-level operations that work with symbols rather than raw positions. These operations automatically handle whitespace normalization and proper formatting.

### Replace Symbol Body

The `replace_body` method replaces the entire definition of a symbol with new content. It uses the symbol's start and end positions to determine the exact range to overwrite.

Title: "Symbol Body Replacement Logic"
```mermaid
graph TD
    A["replace_body(name_path, file, body)"] --> B["_find_unique_symbol(name_path, file)"]
    B --> C["Get body_start_position"]
    B --> D["Get body_end_position"]
    C --> E["Strip whitespace from new body"]
    D --> E
    E --> F["edited_file_context(file)"]
    F --> G["delete_text_between_positions(start, end)"]
    G --> H["insert_text_at_position(start, body)"]
    H --> I["Save file on context exit"]
```

**Key behavior:**
- Strips all leading and trailing whitespace from the replacement body using `body.strip()` [src/serena/code_editor.py:125]().
- Preserves existing whitespace before and after the symbol by targeting the precise body range retrieved via `get_body_start_position_or_raise()` [src/serena/code_editor.py:119-120]().

Sources: [src/serena/code_editor.py:110-129]()

### Insert After Symbol

The `insert_after_symbol` method adds content immediately after a symbol's definition. It calculates the correct insertion line and ensures proper vertical spacing [src/serena/code_editor.py:146-170]().

**Automatic whitespace handling:**
The logic checks the symbol type and surrounding spacing constraints to determine if a blank line is required [src/serena/code_editor.py:169-170](). It also ensures the body ends with a newline [src/serena/code_editor.py:160-161]().

Sources: [src/serena/code_editor.py:146-178]()

### Insert Before Symbol

The `insert_before_symbol` method adds content before a symbol's definition [src/serena/code_editor.py:179-196](). Similar to `insert_after_symbol`, it enforces spacing rules based on the symbol type, ensuring that definitions are separated cleanly.

Sources: [src/serena/code_editor.py:179-196]()

### Delete Symbol

The `delete_symbol` method removes an entire symbol definition. It retrieves the symbol's body range and deletes the text between those positions within an `edited_file_context`.

Sources: [src/serena/code_editor.py:224-232]()

---

## LanguageServerCodeEditor Implementation

The `LanguageServerCodeEditor` uses `LanguageServerSymbolRetriever` to locate symbols and `SolidLanguageServer` to apply edits.

### Implementation Details

Changes are tracked in an `LSPFileBuffer`, which maintains an in-memory version of the file and notifies the language server of changes via `didOpen` and `didChange` [src/serena/code_editor.py:276-287](). The `_open_file_context` method uses `lang_server.open_file(relative_path)` to get a managed buffer that synchronizes with the language server process.

Sources: [src/serena/code_editor.py:246-287]()

### Rename Symbol with Workspace Edits

The `LanguageServerCodeEditor` implements `rename_symbol` using LSP's `rename` request. This returns a `WorkspaceEdit` which may involve changes across multiple files.

Title: "LSP Rename Symbol Workflow (Natural Language Space to Code Entity Space)"
```mermaid
graph TD
    A["rename_symbol(name_path, file, new_name)"] --> B["_find_unique_symbol(name_path, file)"]
    B --> C["SolidLanguageServer.rename_symbol()"]
    C --> D["Receive WorkspaceEdit"]
    D --> E["_apply_workspace_edit()"]
    
    E --> F{"Parse WorkspaceEdit"}
    F --> G["Open affected files (LSPFileBuffer)"]
    G --> H["Apply TextEdits via EditedFile"]
    H --> I["Save all modified files to FS"]
    I --> J["Return success summary"]
```

Sources: [src/serena/code_editor.py:292-378]()

---

## JetBrainsCodeEditor Implementation

The `JetBrainsCodeEditor` delegates operations to the JetBrains plugin via the `JetBrainsPluginClient`.

### Implementation Details

File content is managed as a local string within the `EditedFile` instance. Text operations use `TextUtils` from `solidlsp.ls_utils` for position-based modifications [src/serena/code_editor.py:381-416](). After saving to disk via atomic writes, it refreshes the file state in the JetBrains IDE.

Sources: [src/serena/code_editor.py:381-416]()

### Symbol Finding and Rename

The `JetBrainsCodeEditor` communicates with the JetBrains plugin to find symbols and perform renames:
- **Symbol finding**: Uses `client.find_symbol` to retrieve a `JetBrainsSymbol` [src/serena/code_editor.py:417-430]().
- **Rename operation**: Uses `client.rename_symbol` which triggers the IDE's internal refactoring engine [src/serena/code_editor.py:435-439]().

Sources: [src/serena/code_editor.py:417-439]()

---

## Atomic Writes and Snapshot Testing

To ensure reliability against crashes, out-of-memory errors, or concurrent access (especially on Windows where file sharing violations can occur), Serena implements atomic writes in `src/serena/util/file_system.py` [src/serena/util/file_system.py:22-88]().

### Atomic Write Mechanism (`write_file_atomic`)
1. Resolves real paths to follow symlinks correctly [src/serena/util/file_system.py:39]().
2. Creates a temporary file in the same directory using `tempfile.mkstemp` [src/serena/util/file_system.py:45]().
3. Writes the content and restores file permissions matching the existing file or umask defaults [src/serena/util/file_system.py:47-53]().
4. Atomically swaps the temporary file into place using `os.replace` wrapped with a retry mechanism (`_replace_with_retry`) to handle Windows sharing violations [src/serena/util/file_system.py:54, 73-88]().

### Snapshot Tests
Symbol editing capabilities and code editor operations are thoroughly tested using snapshot testing frameworks (such as `syrupy` in `test/serena/test_symbol_editing.py`) [test/serena/test_symbol_editing.py:1-29](). These tests verify exact diffs, line changes, and symbol modifications across different language server backends.

Sources: [src/serena/util/file_system.py:22-88](), [test/serena/test_symbol_editing.py:1-182]()

---

# Page: JetBrains Integration

# JetBrains Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/01-about/050_acknowledgements.md](docs/01-about/050_acknowledgements.md)
- [docs/02-usage/020_running.md](docs/02-usage/020_running.md)
- [docs/02-usage/025_jetbrains_plugin.md](docs/02-usage/025_jetbrains_plugin.md)
- [docs/02-usage/040_workflow.md](docs/02-usage/040_workflow.md)
- [docs/02-usage/999_additional-usage.md](docs/02-usage/999_additional-usage.md)
- [src/serena/jetbrains/jetbrains_backend.py](src/serena/jetbrains/jetbrains_backend.py)
- [src/serena/jetbrains/jetbrains_plugin_client.py](src/serena/jetbrains/jetbrains_plugin_client.py)
- [src/serena/jetbrains/jetbrains_types.py](src/serena/jetbrains/jetbrains_types.py)
- [src/serena/jetbrains/launch_coordinator.py](src/serena/jetbrains/launch_coordinator.py)
- [src/serena/language_backend.py](src/serena/language_backend.py)
- [src/serena/lsp/lsp_backend.py](src/serena/lsp/lsp_backend.py)
- [src/serena/olb/olb_jvm_backend.py](src/serena/olb/olb_jvm_backend.py)
- [src/serena/resources/config/internal_modes/jetbrains.yml](src/serena/resources/config/internal_modes/jetbrains.yml)
- [test/serena/test_cli_project_commands.py](test/serena/test_cli_project_commands.py)

</details>



## Purpose and Scope

This document covers Serena's alternative backend for semantic code operations that integrates with JetBrains IDEs (IntelliJ IDEA, PyCharm, WebStorm, etc.) and JVM environments through a dedicated plugin and the Oraios Language Backend (`olb`). Instead of using standard Language Server Protocol (LSP) implementations, this backend communicates directly with an IDE instance via local HTTP to perform symbol queries, code navigation, refactoring, and debugging.

The integration is managed by `JetBrainsPluginClient` for low-level HTTP communication, `JetBrainsPluginClientManager` for port scanning and client discovery, and `launch_coordinator` for safely serializing IDE launches when triggered by Serena's `jetbrains_launch_command`. It provides a specialized set of tools and a backend configuration (`JetBrainsLanguageBackend` and `OraiosJVMLanguageBackend`) that replace standard LSP-based tools when the `jetbrains` internal mode is active.

Sources: [src/serena/jetbrains/jetbrains_plugin_client.py:1-27](), [src/serena/jetbrains/launch_coordinator.py:1-20](), [src/serena/jetbrains/jetbrains_backend.py:24-76](), [src/serena/olb/olb_jvm_backend.py:22-71](), [src/serena/resources/config/internal_modes/jetbrains.yml:1-28]()

---

## Architecture Overview

The JetBrains integration bridges the "Natural Language Space" (where the LLM agent operates via tool calls and REPL facades) to the "Code Entity Space" by mapping tool invocations to HTTP requests handled by the Serena JetBrains plugin running inside the IDE's PSI (Program Structure Interface) layer.

### System Component Diagram

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Agent["SerenaAgent"]
        JBTools["JetBrains Tools<br/>(JetBrainsFindSymbolTool, etc.)"]
        JBMode["jetbrains.yml Mode"]
    end
    
    subgraph "CodeEntitySpace"
        JBManager["JetBrainsPluginClientManager<br/>(Singleton)"]
        JBClient["JetBrainsPluginClient<br/>(HTTP Wrapper)"]
        JBSymbol["JetBrainsSymbol<br/>(Symbol Implementation)"]
        JBEditor["JetBrainsCodeEditor"]
        LaunchCoord["launch_coordinator"]
        JBBackend["JetBrainsLanguageBackend"]
    end
    
    subgraph "ExternalIDE"
        Plugin["Serena JetBrains Plugin<br/>(Port 24226+)"]
        IDECore["IntelliJ Platform SDK<br/>(PSI Tree, Refactoring)"]
    end
    
    Agent --> JBTools
    JBTools --> JBManager
    JBTools --> JBEditor
    JBManager --> JBClient
    JBBackend --> LaunchCoord
    JBClient -->|"HTTP POST /findSymbol"| Plugin
    Plugin --> IDECore
    IDECore -->|"SymbolDTO"| Plugin
    Plugin -->|"JSON Response"| JBClient
    JBClient --> JBSymbol
    JBSymbol --> JBBackend
```

**Diagram: JetBrains Integration Architecture Bridging Natural Language Space to Code Entity Space**

Sources: [src/serena/tools/jetbrains_tools.py:16-107](), [src/serena/jetbrains/jetbrains_plugin_client.py:75-175](), [src/serena/jetbrains/jetbrains_backend.py:24-76](), [src/serena/jetbrains/launch_coordinator.py:47-125]()

---

## JetBrains Plugin Client & Manager

The `JetBrainsPluginClientManager` is a singleton responsible for scanning local ports to find available plugin instances [src/serena/jetbrains/jetbrains_plugin_client.py:76-88](). It ensures that Serena connects to the specific IDE instance that has the matching project root open.

### Port Discovery and Matching

The manager scans a range of ports (defaulting to 20 ports) starting from `BASE_PORT` (24226) defined via `SerenaPorts`.

```mermaid
sequenceDiagram
    participant Tool as "JetBrainsFindSymbolTool"
    participant Manager as "JetBrainsPluginClientManager"
    participant Client as "JetBrainsPluginClient"
    participant IDE as "Serena JetBrains Plugin (Port 24226+)"
    
    Tool->>Manager: find_client(project_root)
    Manager->>Manager: _submit_scan()
    par Parallel Port Scan
        Manager->>Client: init(port)
        Client->>IDE: GET /status
        IDE-->>Client: PluginStatusDTO (project_root)
    end
    Manager->>Manager: Match project_root with Serena Project
    Manager-->>Tool: Return Matched JetBrainsPluginClient
```

**Diagram: IDE Instance Discovery Sequence**

Sources: [src/serena/jetbrains/jetbrains_plugin_client.py:89-134](), [src/serena/constants.py:21-21]()

### Key Client Methods and Error Handling

`JetBrainsPluginClient` encapsulates JSON-over-HTTP interactions with the IDE plugin. It defines specific exception hierarchies such as `SerenaClientError`, `ConnectionError`, `APIError`, `PluginServerError`, and `ServerNotFoundError` [src/serena/jetbrains/jetbrains_plugin_client.py:33-68](). Key operations include:
- `find_symbol`: Queries the IDE for symbols matching a `name_path`, supporting `search_deps=True` for external libraries.
- `find_references`: Locates all references/usages of a symbol.
- `get_symbols_overview`: Retrieves top-level symbols for a file.
- `rename_symbol`: Triggers the IDE's global rename refactoring.
- `move_symbol`: Triggers the IDE's symbol or file move refactoring.

Sources: [src/serena/jetbrains/jetbrains_plugin_client.py:228-325]()

---

## Launch Coordinator & Backend Selection

When a project is activated with the `JetBrains` language backend, Serena checks if a plugin server is already running. If not, it can automatically launch an IDE instance using `jetbrains_launch_command` [src/serena/jetbrains/jetbrains_backend.py:52-66]().

### Launch Coordinator Mechanics

To prevent concurrent Serena sessions from racing to launch multiple IDE instances simultaneously (which causes JetBrains configuration locking conflicts), the `launch_coordinator` serializes launches using a file lock [src/serena/jetbrains/launch_coordinator.py:36-125]():
1. **Stable Locking**: Generates a lock path based on a hash of the configured `jetbrains_launch_command` [src/serena/jetbrains/launch_coordinator.py:36-44]().
2. **Re-checking**: Acquires the file lock (`filelock.FileLock`), then checks again if a plugin server became reachable during wait periods [src/serena/jetbrains/launch_coordinator.py:87-92]().
3. **Subprocess Execution**: Spawns the IDE process with the project root directory appended [src/serena/jetbrains/launch_coordinator.py:94-104]().
4. **Polling**: Polls for the plugin server to become reachable within `PLUGIN_SERVER_WAIT_TIMEOUT` (60 seconds) [src/serena/jetbrains/launch_coordinator.py:106-118]().

Similarly, the Oraios Language Backend (`OraiosJVMLanguageBackend`) provides a drop-in JVM replacement utilizing the `olb` CLI tool (`olb start jvm` and `olb stop`) [src/serena/olb/olb_jvm_backend.py:22-71]().

Sources: [src/serena/jetbrains/launch_coordinator.py:23-125](), [src/serena/olb/olb_jvm_backend.py:22-71](), [src/serena/jetbrains/jetbrains_backend.py:52-70]()

---

## Symbol Representation and Data Flow

Data is exchanged using typed dictionaries (`SymbolDTO`) defined in `jetbrains_types.py` [src/serena/jetbrains/jetbrains_types.py:11-104]().

### Data Flow: IDE to Serena Symbol

```mermaid
graph LR
    IDE["IDE PSI Element"]
    DTO["SymbolDTO<br/>(TypedDict)"]
    Util["SymbolDTOUtil"]
    JBSymbol["JetBrainsSymbol Object"]
    
    IDE -->|"HTTP JSON Export"| DTO
    DTO -->|"Deserialization"| Util
    Util -->|"Instantiation"| JBSymbol
```

**Diagram: Symbol Data Transformation Flow**

Sources: [src/serena/jetbrains/jetbrains_types.py:26-74](), [src/serena/jetbrains/jetbrains_plugin_client.py:228-249]()

### Symbol Features
- **External Symbols**: Identified by the `JB_EXTERNAL_FILE_PREFIX` (`<ext:`) in `relative_path` [src/serena/jetbrains/jetbrains_types.py:5-8](), [src/serena/jetbrains/jetbrains_types.py:67-74](). `JetBrainsFileProxy` retrieves their content via `JetBrainsPluginClient.read_file()` [src/serena/jetbrains/jetbrains_backend.py:92-107]().
- **Position & Rich Metadata**: Uses `TextRangeDTO` for coordinate tracking [src/serena/jetbrains/jetbrains_types.py:16-24]() and renders HTML docstrings and type signatures using `render_html` [src/serena/jetbrains/jetbrains_types.py:31-34](), [src/serena/jetbrains/jetbrains_plugin_client.py:26-26]().

---

## JetBrains Tools and Mode

Serena exposes specialized tools for the JetBrains backend, enabled via the `jetbrains` internal mode configuration [src/serena/resources/config/internal_modes/jetbrains.yml:1-28]().

### Tool Replacements

| Tool Class | MCP Name | Description |
| :--- | :--- | :--- |
| `JetBrainsFindSymbolTool` | `jet_brains_find_symbol` | Global/local symbol search, with optional dependency search [src/serena/tools/jetbrains_tools.py:16-124]() |
| `JetBrainsFindReferencingSymbolsTool` | `jet_brains_find_referencing_symbols` | Finds all usages of a symbol across the project [src/serena/tools/jetbrains_tools.py:186-221]() |
| `JetBrainsGetSymbolsOverviewTool` | `jet_brains_get_symbols_overview` | Structured file overview [src/serena/tools/jetbrains_tools.py:224-253]() |
| `JetBrainsTypeHierarchyTool` | `jet_brains_type_hierarchy` | Supertypes and subtypes navigation [src/serena/tools/jetbrains_tools.py:256-285]() |
| `JetBrainsMoveTool` | `jet_brains_move` | Move symbols or files with reference updates [src/serena/tools/jetbrains_tools.py:130-158]() |
| `JetBrainsRenameSymbolTool` | `jet_brains_rename` | Global IDE rename refactoring [src/serena/tools/jetbrains_tools.py:161-183]() |

Sources: [src/serena/tools/jetbrains_tools.py:1-285](), [src/serena/resources/config/internal_modes/jetbrains.yml:1-28]()

Sources: [src/serena/jetbrains/jetbrains_plugin_client.py:1-27](), [src/serena/jetbrains/jetbrains_types.py:1-104](), [src/serena/jetbrains/jetbrains_backend.py:1-112](), [src/serena/jetbrains/launch_coordinator.py:1-125](), [src/serena/olb/olb_jvm_backend.py:1-71](), [src/serena/resources/config/internal_modes/jetbrains.yml:1-28]()

---

# Page: LSP Protocol Handler

# LSP Protocol Handler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/memories/adding_new_language_support_guide.md](.serena/memories/adding_new_language_support_guide.md)
- [src/solidlsp/language_servers/erlang_language_server.py](src/solidlsp/language_servers/erlang_language_server.py)
- [src/solidlsp/ls_exceptions.py](src/solidlsp/ls_exceptions.py)
- [src/solidlsp/ls_process.py](src/solidlsp/ls_process.py)
- [src/solidlsp/ls_request.py](src/solidlsp/ls_request.py)
- [src/solidlsp/lsp_protocol_handler/lsp_types.py](src/solidlsp/lsp_protocol_handler/lsp_types.py)
- [src/solidlsp/lsp_protocol_handler/server.py](src/solidlsp/lsp_protocol_handler/server.py)
- [src/solidlsp/util/subprocess_util.py](src/solidlsp/util/subprocess_util.py)
- [test/resources/repos/toml/test_repo/config.toml](test/resources/repos/toml/test_repo/config.toml)
- [test/solidlsp/erlang/test_erlang_symbol_names.py](test/solidlsp/erlang/test_erlang_symbol_names.py)
- [test/solidlsp/test_content_modified_retry.py](test/solidlsp/test_content_modified_retry.py)
- [test/solidlsp/test_lsp_protocol_handler_server.py](test/solidlsp/test_lsp_protocol_handler_server.py)
- [test/solidlsp/test_pdeathsig.py](test/solidlsp/test_pdeathsig.py)
- [test/solidlsp/test_process_group_cleanup.py](test/solidlsp/test_process_group_cleanup.py)
- [test/solidlsp/test_stdio_send_failure.py](test/solidlsp/test_stdio_send_failure.py)
- [test/solidlsp/test_stdio_stderr_logging.py](test/solidlsp/test_stdio_stderr_logging.py)
- [test/solidlsp/toml/__init__.py](test/solidlsp/toml/__init__.py)
- [test/solidlsp/toml/test_toml_ignored_dirs.py](test/solidlsp/toml/test_toml_ignored_dirs.py)
- [test/solidlsp/toml/test_toml_symbol_retrieval.py](test/solidlsp/toml/test_toml_symbol_retrieval.py)
- [test/solidlsp/vue/test_vue_error_cases.py](test/solidlsp/vue/test_vue_error_cases.py)
- [test/solidlsp/vue/test_vue_rename.py](test/solidlsp/vue/test_vue_rename.py)
- [test/solidlsp/vue/test_vue_symbol_retrieval.py](test/solidlsp/vue/test_vue_symbol_retrieval.py)

</details>



This page covers the low-level JSON-RPC 2.0 communication layer between Serena and external language server processes (`solidlsp`). It describes how messages are serialized and framed, how responses and notifications are dispatched, how pending requests are tracked, how process lifecycle and process-group/`pdeathsig` cleanups are performed, and how `ContentModified` retries are handled.

For higher-level abstractions built on top of this layer—such as the `SolidLanguageServer` base class and concrete server implementations—see [6.1 SolidLanguageServer Framework]() and [6.3 Language Server Implementations](). For how multiple language server processes are managed concurrently per project, see [6.2 Language Server Manager]().

---

## Component Overview

The LSP protocol handler spans several key source files managing different aspects of communication, process lifecycle, and robust transport:

| File | Responsibility |
|---|---|
| `src/solidlsp/lsp_protocol_handler/server.py` | Message construction, `ProcessLaunchInfo`, `LSPError`, and `_NO_PARAMS_METHODS` definition [src/solidlsp/lsp_protocol_handler/server.py:1-162](). |
| `src/solidlsp/ls_process.py` | `LanguageServerInterface`, `StdioLanguageServer`, `Request` tracking, I/O queues, and `ContentModified` retry logic [src/solidlsp/ls_process.py:1-177](). |
| `src/solidlsp/ls_request.py` | `LanguageServerRequest` typed method interface for standard LSP requests [src/solidlsp/ls_request.py:1-36](). |
| `src/solidlsp/ls_exceptions.py` | `SolidLSPException`, `InvalidTextLocationError`, and server termination error handling [src/solidlsp/ls_exceptions.py:1-84](). |
| `src/solidlsp/util/subprocess_util.py` | Cross-platform process tree termination (`terminate_process_tree_with_kill_fallback`) and `ManagedSubprocessLauncher` lifecycle protection [src/solidlsp/util/subprocess_util.py:1-178](). |

Sources: [src/solidlsp/lsp_protocol_handler/server.py:1-162](), [src/solidlsp/ls_process.py:1-177](), [src/solidlsp/ls_request.py:1-36](), [src/solidlsp/ls_exceptions.py:1-84](), [src/solidlsp/util/subprocess_util.py:1-178]()

---

## Architecture and Class Relationships

The following diagram bridges the high-level protocol components to their concrete implementation classes in `solidlsp`.

**Diagram: Class relationships in the LSP protocol handler**

```mermaid
classDiagram
    class LanguageServerInterface {
        <<abstract>>
        +ls_id: LanguageServerIdLike
        +send: LanguageServerRequest
        +notify: LspNotification
        +_pending_requests: dict
        +send_request(method, params) Any
        +send_notification(method, params) void
    }

    class StdioLanguageServer {
        +process: ManagedSubprocess
        -_read_ls_process_stdout() void
        -_read_ls_process_stderr() void
        -_receive_payload(payload) void
        -_send_payload(payload) void
    }

    class LanguageServerRequest {
        +handler: LanguageServerInterface
        +implementation(params) Any
        +type_definition(params) Any
    }

    class Request {
        +_request_id: int
        +_method: str
        +_status: str
        +_result_queue: Queue
        +on_result(params) void
        +on_error(err) void
        +get_result(timeout) Request.Result
    }

    class ProcessLaunchInfo {
        +cmd: str | list[str]
        +env: dict[str, str]
        +cwd: str
    }

    class LSPError {
        +code: ErrorCodes
        +to_lsp() dict
        +from_lsp(d) LSPError
    }

    LanguageServerInterface <|-- StdioLanguageServer : "subclasses"
    LanguageServerInterface --> LanguageServerRequest : "exposes as .send"
    LanguageServerInterface --> Request : "tracks in _pending_requests"
    StdioLanguageServer --> ProcessLaunchInfo : "launched with"
    LanguageServerRequest --> LanguageServerInterface : "invokes send_request"
    Request "1" --> "1" Request.Result : "produces"
```

Sources: [src/solidlsp/ls_process.py:73-165](), [src/solidlsp/ls_request.py:11-16](), [src/solidlsp/lsp_protocol_handler/server.py:47-83]()

---

## ProcessLaunchInfo

`ProcessLaunchInfo` is a dataclass storing parameters required to launch a language server process [src/solidlsp/lsp_protocol_handler/server.py:47-51]().

| Field | Type | Description |
|---|---|---|
| `cmd` | `str \| list[str]` | Command used to launch the process. List specification is strongly preferred for robust argument quoting [src/solidlsp/lsp_protocol_handler/server.py:52-58](). |
| `env` | `dict[str, str]` | Environment variables dictionary [src/solidlsp/lsp_protocol_handler/server.py:60-63](). |
| `cwd` | `str` | Working directory, defaulting to `os.getcwd()` [src/solidlsp/lsp_protocol_handler/server.py:65-68](). |

Sources: [src/solidlsp/lsp_protocol_handler/server.py:47-68]()

---

## Message Construction and Framing

Outbound messages are structured in `server.py` [src/solidlsp/lsp_protocol_handler/server.py:1-162](). The `create_message` function performs JSON serialization and attaches the LSP `Content-Length` header [src/solidlsp/lsp_protocol_handler/server.py:135-144]().

**Diagram: Message framing and data flow in StdioLanguageServer**

```mermaid
sequenceDiagram
    participant Caller as "StdioLanguageServer"
    participant make_request as "server.make_request()"
    participant create_message as "server.create_message()"
    participant stdin as "ManagedSubprocess.stdin"

    Caller->>make_request: "method, request_id, params"
    make_request->>make_request: "_build_params_field(method, params)"
    make_request-->>Caller: "Payload dict"
    Caller->>create_message: "Payload dict"
    create_message-->>Caller: "(header_bytes, body_bytes)"
    Caller->>stdin: "write framed bytes"
```

Sources: [src/solidlsp/lsp_protocol_handler/server.py:103-144](), [src/solidlsp/ls_process.py:482-499]()

### `make_request`, `make_notification`, and `create_message`
- `make_request` constructs a JSON-RPC 2.0 request containing `"id"` [src/solidlsp/lsp_protocol_handler/server.py:126-129]().
- `make_notification` constructs a notification message without an `"id"` [src/solidlsp/lsp_protocol_handler/server.py:121-124]().
- `create_message` converts payloads to UTF-8 encoded JSON bodies and returns `(header_bytes, body_bytes)` formatted with `Content-Length` [src/solidlsp/lsp_protocol_handler/server.py:135-144](). Note that `Content-Type` is intentionally omitted for compatibility with strict parsers like Godot's GDScript LSP [src/solidlsp/lsp_protocol_handler/server.py:137-141]().

---

## `_NO_PARAMS_METHODS` and Parameter Building

LSP specifications and server implementations differ on how they accept empty parameters:
- **Void Methods**: Methods listed in `_NO_PARAMS_METHODS` (`shutdown`, `exit`) omit the `params` field entirely [src/solidlsp/lsp_protocol_handler/server.py:95-114](). This prevents parse errors in servers such as Haskell Language Server (HLS) or `rust-analyzer` that enforce strict `Void`/unit types [src/solidlsp/lsp_protocol_handler/server.py:97-100]().
- **Compatibility**: For other methods where `params` is `None`, Serena sends `params: {}` to maintain compatibility with Delphi/FPC language servers [src/solidlsp/lsp_protocol_handler/server.py:108-118]().

Sources: [src/solidlsp/lsp_protocol_handler/server.py:95-118]()

---

## StdioCommunication, Process Cleanup, and `pdeathsig`

`StdioLanguageServer` manages process spawning, stderr/stdout reader threads, and lifecycle termination [src/solidlsp/ls_process.py:170-320]().

### Subprocess Protection and Process-Group Cleanup
To prevent orphaned language server processes when Serena terminates abnormally (e.g., via `SIGKILL` or crash), `ManagedSubprocessLauncher` and `subprocess_util` implement robust cleanup strategies:
1. **Linux `PR_SET_PDEATHSIG`**: On Linux, subprocesses are launched with a death signal configured via `prctl(PR_SET_PDEATHSIG)`, ensuring the kernel terminates the language server if the parent process dies [src/solidlsp/util/subprocess_util.py:142-178](), [test/solidlsp/test_pdeathsig.py:1-12]().
2. **Process Group Termination**: Language servers are started in independent sessions (`start_independent_lsp_process=True`), making each server a POSIX process group leader [src/solidlsp/util/subprocess_util.py:84-96](), [test/solidlsp/test_process_group_cleanup.py:1-13](). During shutdown, `terminate_process_tree_with_kill_fallback` signals the process group directly via `os.killpg` without requiring recursive `psutil` process-table walks, avoiding `AccessDenied` errors in sandboxed environments [src/solidlsp/util/subprocess_util.py:128-140](), [test/solidlsp/test_process_group_cleanup.py:1-13]().

Sources: [src/solidlsp/util/subprocess_util.py:1-178](), [test/solidlsp/test_pdeathsig.py:1-169](), [test/solidlsp/test_process_group_cleanup.py:1-127]()

---

## Request Tracking, Inbound Dispatch, and `ContentModified` Retries

### Request Tracking and Queues
Outbound requests instantiate a `Request` object registered in `_pending_requests` keyed by request ID [src/solidlsp/ls_process.py:73-111](). The caller blocks on `Request.get_result(timeout)` via an internal `Queue` [src/solidlsp/ls_process.py:86-111]().

### Inbound Message Dispatch
The stdout reader thread parses incoming messages line-by-line using `content_length` and passes payloads to `_receive_payload` [src/solidlsp/ls_process.py:321-425]().

**Diagram: Inbound payload dispatch in `_receive_payload`**

```mermaid
flowchart TD
    A["StdioLanguageServer._receive_payload(payload)"] --> B{"has 'method'?"}
    B -->|"yes"| C{"has 'id'?"}
    B -->|"no"| D{"has 'id'?"}
    C -->|"yes"| E["Server Request\n(on_request_handlers)"]
    C -->|"no"| F["Server Notification\n(on_notification_handlers)"]
    D -->|"yes"| G["Client Response\n(_response_handlers)"]
    D -->|"no"| H["Unknown / Malformed Payload"]
    G --> K["Pop _pending_requests[id]\nRequest.on_result() / on_error()"]
```

Sources: [src/solidlsp/ls_process.py:409-450](), [src/solidlsp/ls_process.py:513-574]()

### `ContentModified` Retries
Per the LSP specification, error code `-32801` (`ContentModified`) indicates that the language server discarded an in-flight computation because the workspace changed concurrently [src/solidlsp/ls_process.py:46-56](), [src/solidlsp/lsp_protocol_handler/lsp_types.py:122-130](). 
- Serena honors the client capability contract (`general.staleRequestSupport.retryOnContentModified`): `send_request` automatically retries requests that have been explicitly opted into via `set_content_modified_retry_methods` [src/solidlsp/ls_process.py:46-56]().
- By default, `_CONTENT_MODIFIED_MAX_ATTEMPTS` is set to `3` with a `_CONTENT_MODIFIED_RETRY_DELAY` of `0.2` seconds (though specific servers like Erlang's ELP can customize attempt limits during startup settling) [src/solidlsp/ls_process.py:54-55](), [src/solidlsp/language_servers/erlang_language_server.py:139-143]().

Sources: [src/solidlsp/ls_process.py:46-56](), [src/solidlsp/language_servers/erlang_language_server.py:139-143](), [test/solidlsp/test_content_modified_retry.py:1-165]()

---

## LanguageServerRequest Typed API

`LanguageServerRequest` provides a clean typed wrapper around `LanguageServerInterface.send_request` for standard protocol methods [src/solidlsp/ls_request.py:11-385](). Supported methods include:
- `initialize`: Initialize parameters handshake [src/solidlsp/ls_request.py:15-16]()
- `definition`: `textDocument/definition` [src/solidlsp/ls_request.py:15-18]()
- `references`: `textDocument/references`
- `hover`: `textDocument/hover`
- `document_symbol`: `textDocument/documentSymbol`
- `implementation`: `textDocument/implementation` [src/solidlsp/ls_request.py:18-24]()
- `type_definition`: `textDocument/typeDefinition` [src/solidlsp/ls_request.py:26-34]()

Sources: [src/solidlsp/ls_request.py:11-385]()

---

## Error Handling and Exceptions

- **`LSPError`**: Encapsulates JSON-RPC error codes (`ErrorCodes`, `LSPErrorCodes`) and error messages [src/solidlsp/lsp_protocol_handler/server.py:71-85](), [src/solidlsp/lsp_protocol_handler/lsp_types.py:94-134]().
- **`LanguageServerTerminatedException`**: Raised when the underlying process terminates unexpectedly, preserving the server identifier and exit cause [src/solidlsp/ls_process.py:58-71]().
- **`SolidLSPException`**: High-level framework exception wrapping `cause` exceptions (such as `LanguageServerTerminatedException` or `LSPError`), providing helper methods like `is_language_server_terminated()` and `get_affected_language()` [src/solidlsp/ls_exceptions.py:9-41]().

Sources: [src/solidlsp/lsp_protocol_handler/server.py:71-85](), [src/solidlsp/ls_process.py:58-71](), [src/solidlsp/ls_exceptions.py:9-41](), [src/solidlsp/lsp_protocol_handler/lsp_types.py:94-134]()

---

## Thread Safety

`LanguageServerInterface` and `StdioLanguageServer` utilize explicit threading primitives to prevent race conditions during concurrent access:
- `_request_id_lock`: Ensures atomic increments of request IDs [src/solidlsp/ls_process.py:172]()
- `_response_handlers_lock`: Protects access to `_pending_requests` [src/solidlsp/ls_process.py:173]()
- `_tasks_lock`: Synchronizes internal task counters [src/solidlsp/ls_process.py:174]()

Sources: [src/solidlsp/ls_process.py:171-175]()

---

# Page: Tool System and Agent Interfaces

# Tool System and Agent Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/memories/repl.md](.serena/memories/repl.md)
- [src/serena/code_editor.py](src/serena/code_editor.py)
- [src/serena/repl/facade.py](src/serena/repl/facade.py)
- [src/serena/repl/repl.py](src/serena/repl/repl.py)
- [src/serena/repl/representable.py](src/serena/repl/representable.py)
- [src/serena/session.py](src/serena/session.py)
- [src/serena/symbol.py](src/serena/symbol.py)
- [src/serena/tools/__init__.py](src/serena/tools/__init__.py)
- [src/serena/tools/cmd_tools.py](src/serena/tools/cmd_tools.py)
- [src/serena/tools/file_tools.py](src/serena/tools/file_tools.py)
- [src/serena/tools/jetbrains_tools.py](src/serena/tools/jetbrains_tools.py)
- [src/serena/tools/memory_tools.py](src/serena/tools/memory_tools.py)
- [src/serena/tools/repl_tools.py](src/serena/tools/repl_tools.py)
- [src/serena/tools/symbol_tools.py](src/serena/tools/symbol_tools.py)
- [src/serena/tools/tools_base.py](src/serena/tools/tools_base.py)
- [test/serena/test_serena_agent.py](test/serena/test_serena_agent.py)
- [test/serena/test_symbol.py](test/serena/test_symbol.py)

</details>



This page outlines how Serena exposes its capabilities to LLM clients, covering both the classic tool registry and individual tool interface, as well as the alternative REPL agent interface (`serena_repl`). 

For details on specific sub-topics, see the child pages:
- [Tool Architecture and Registry](#7.1) — Tool base class, `apply`/`apply_ex`, `ToolMarker` hierarchy, `ToolRegistry`, `AvailableTools`, `ToolSet`, parameter typing, and active/exposed tool computation.
- [Tool Execution Pipeline](#7.2) — Execution flow from MCP into `Tool.apply_ex`: timeouts, task executor dispatch, language-server restart/retry, `DiagnosticsContext`, error handling, and usage statistics recording.
- [Tool Reference](#7.3) — Reference for all built-in tools by category: symbolic read/edit tools, file tools, memory tools, workflow tools, config tools, JetBrains tools, query-project tools, and shell tools.
- [REPL Agent Interface](#7.4) — The REPL agent interface: `serena_repl` tool, the `Repl` execution environment, facade objects, `ApiInclusionDefinition`, `Representable` rendering, session state, and REPL vs individual tools selection.

---

## Overview of Agent Interfaces

Serena supports two primary agent interfaces for LLMs to interact with the codebase:
1. **Classic Tools Interface** – Exposes individual tools (e.g., `FindSymbolTool`, `ReplaceContentTool`, `ReadFileTool`) directly as MCP tools [src/serena/tools/tools_base.py:131-327]().
2. **REPL Agent Interface** – Exposes a single python execution tool (`serena_repl`) where the LLM executes Python code against an object `s` composed of domain facades (`lsp`, `edit`, `fs`, `mem`, `shell`, `jb`, `cfg`) [src/serena/tools/repl_tools.py:12-65]().

The choice of agent interface is governed by the `agent_interface` setting in global and project configuration [src/serena/config/serena_config.py]().

**Agent Interfaces and Tool Exposure Flow**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        LLM["LLM Client"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TR["ToolRegistry\n(singleton)"] --> TS["ToolSet / AvailableTools"]
        TS -->|AgentInterface.TOOLS| MCP["SerenaFastMCPTool\n(Individual Tools)"]
        TS -->|AgentInterface.REPL| SRT["SerenaReplTool\n(Python Execution)"]
        MCP --> TB["Tool.apply_ex()"]
        SRT --> SR["SerenaRepl.execute()"]
    end

    LLM --> MCP
    LLM --> SRT
```

Sources: [src/serena/tools/tools_base.py:131-327](), [src/serena/tools/repl_tools.py:12-65](), [src/serena/agent.py:80-195]()

---

## Tool Architecture and Registry

Serena discovers and manages tools via a centralized registry and class hierarchy. All tool classes extend `Tool` (which inherits from `Component`), implementing an `apply()` method whose signature and docstring define the LLM-facing schema [src/serena/tools/tools_base.py:131-235]().

Tool behaviors and visibility are controlled using the `ToolMarker` taxonomy (`ToolMarkerCanEdit`, `ToolMarkerOptional`, `ToolMarkerSymbolicRead`, etc.) [src/serena/tools/tools_base.py:71-121]().

For detailed information on tool classes, base components, `ToolRegistry`, and computed tool sets (`ToolSet`, `AvailableTools`), see [Tool Architecture and Registry](#7.1).

**Tool Registry Discovery Architecture**

```mermaid
flowchart LR
    subgraph CodeSpace ["Code Entity Space"]
        subclass["iter_subclasses(Tool)"] --> filter["Module Filter\n(serena.tools.*)"]
        filter --> reg["ToolRegistry\n._tool_dict"]
        reg --> regTool["RegisteredTool\n(tool_class, is_optional, tool_name)"]
    end
```

Sources: [src/serena/tools/tools_base.py:371-453](), [src/serena/agent.py:75-183]()

---

## Tool Execution Pipeline

Tool invocations flow from MCP clients through the execution wrapper `Tool.apply_ex()` [src/serena/tools/tools_base.py:238-322](). This pipeline handles:
- **Activity verification**: Checks if the tool is active in the current `ToolSet` [src/serena/tools/tools_base.py:258-261]().
- **Project validation**: Ensures an active project exists unless the tool carries `ToolMarkerDoesNotRequireActiveProject` [src/serena/tools/tools_base.py:267-272]().
- **Task dispatch**: Dispatches the execution to `SerenaAgent._task_executor` with timeout controls [src/serena/tools/tools_base.py:316-318]().
- **Diagnostics and telemetry**: Captures file diagnostics context and records usage statistics [src/serena/analytics.py]().

For detailed mechanics on task queuing, timeouts, error propagation, and language-server retries, see [Tool Execution Pipeline](#7.2).

Sources: [src/serena/tools/tools_base.py:238-322](), [src/serena/analytics.py]()

---

## Tool Reference

Built-in tools are organized into specific functional categories across the codebase:
- **Symbolic Read & Edit Tools**: `FindSymbolTool`, `GetSymbolsOverviewTool`, `ReplaceSymbolBodyTool`, `SafeDeleteSymbol` [src/serena/tools/symbol_tools.py:25-156]()
- **File Tools**: `ReadFileTool`, `CreateTextFileTool`, `ListDirTool`, `FindFileTool`, `ReplaceContentTool` [src/serena/tools/file_tools.py:26-163]()
- **Memory Tools**: `WriteMemoryTool`, `ReadMemoryTool`, `ListMemoriesTool`, `DeleteMemoryTool`, `EditMemoryTool` [src/serena/tools/memory_tools.py:6-122]()
- **Workflow & Config Tools**: `ActivateProjectTool`, `InitialInstructionsTool`, `OnboardingTool` [src/serena/tools/config_tools.py:6-67](), [src/serena/tools/workflow_tools.py:10-56]()
- **Shell & JetBrains Tools**: `ExecuteShellCommandTool` [src/serena/tools/cmd_tools.py:11-53](), `JetBrainsFindSymbolTool`, `JetBrainsMoveTool` [src/serena/tools/jetbrains_tools.py:28-144]()

For the complete parameter definitions and usage patterns for every tool, see [Tool Reference](#7.3).

Sources: [src/serena/tools/file_tools.py](), [src/serena/tools/symbol_tools.py](), [src/serena/tools/memory_tools.py](), [src/serena/tools/cmd_tools.py](), [src/serena/tools/config_tools.py](), [src/serena/tools/workflow_tools.py](), [src/serena/tools/jetbrains_tools.py]()

---

## REPL Agent Interface

The REPL agent interface (`SerenaReplTool`) provides an advanced alternative to individual tools [src/serena/tools/repl_tools.py:12-65](). Instead of invoking dozens of discrete tools, the LLM executes Python code cells in a persistent `SerenaSession` namespace via `SerenaRepl` [src/serena/repl/repl.py](). 

Capabilities are grouped into domain facades exposed through the entrypoint object `s`:
- `s.lsp` (`LspApi`): Symbol search, references, definitions, overview.
- `s.edit` (`EditApi`): Code modifications, body replacements, file edits.
- `s.fs` (`FsApi`): File system scanning, reading, finding files.
- `s.mem` (`MemoryApi`): Persistent project memory operations.
- `s.shell` (`ShellApi`): Shell command execution.
- `s.jb` (`JetBrainsApi`): JetBrains backend integration.
- `s.cfg` (`ConfigApi`): Configuration and project control.

**REPL Architecture and Code Execution Bridge**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        llmInput["LLM Client Code String"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        srt["SerenaReplTool.apply(session, code)"] --> sr["SerenaRepl.execute()"]
        sr --> ns["SerenaSession.repl_namespace"]
        ns --> entry["SerenaReplEntrypoint (s)"]
        entry --> facades["Facade Objects\n(lsp, edit, fs, mem, shell, jb, cfg)"]
        facades --> apis["FacadeApi Implementations\n(*_api.py)"]
    end

    llmInput --> srt
```

For detailed information on REPL architecture, API modules, text search/replacement utilities, rendering via `Representable`, and session persistence, see [REPL Agent Interface](#7.4).

Sources: [src/serena/tools/repl_tools.py:12-65](), [.serena/memories/repl.md:1-117](), [src/serena/repl/repl.py]()

---

# Page: Tool Architecture and Registry

# Tool Architecture and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gen_tool_capabilities.py](scripts/gen_tool_capabilities.py)
- [src/serena/code_editor.py](src/serena/code_editor.py)
- [src/serena/generated/tool_capabilities.py](src/serena/generated/tool_capabilities.py)
- [src/serena/symbol.py](src/serena/symbol.py)
- [src/serena/tools/__init__.py](src/serena/tools/__init__.py)
- [src/serena/tools/cmd_tools.py](src/serena/tools/cmd_tools.py)
- [src/serena/tools/file_tools.py](src/serena/tools/file_tools.py)
- [src/serena/tools/jetbrains_tools.py](src/serena/tools/jetbrains_tools.py)
- [src/serena/tools/memory_tools.py](src/serena/tools/memory_tools.py)
- [src/serena/tools/symbol_tools.py](src/serena/tools/symbol_tools.py)
- [src/serena/tools/tools_base.py](src/serena/tools/tools_base.py)
- [test/serena/config/test_codex_docs.py](test/serena/config/test_codex_docs.py)
- [test/serena/test_edit_marker.py](test/serena/test_edit_marker.py)
- [test/serena/test_serena_agent.py](test/serena/test_serena_agent.py)
- [test/serena/test_symbol.py](test/serena/test_symbol.py)
- [test/serena/test_tool_parameter_types.py](test/serena/test_tool_parameter_types.py)

</details>



## Purpose and Scope

This page covers the internal architecture of Serena's tool system: the `Tool` base class, the `apply` and `apply_ex` invocation mechanics, the `ToolMarker` mixin hierarchy, the `ToolRegistry` singleton, `AvailableTools`, `ToolSet`, generated tool capabilities (`EDIT_CAPABLE_TOOL_NAMES`), parameter typing, and how `SerenaAgent` computes active and exposed tools.

For how MCP tool calls are routed through to `Tool.apply_ex()` and how timeouts are enforced, see [Tool Execution Pipeline](#7.2). For documentation on specific tool implementations, see [Tool Reference](#7.3).

---

## Core Class Structure

The tool system is built on two primary base classes (`Component` and `Tool`) and a set of marker mixins, all defined in `src/serena/tools/tools_base.py`.

**Tool Architecture — Code Entities**

```mermaid
classDiagram
    class Component {
        "+agent: SerenaAgent"
        "+project: Project"
        "+memory_manager: MemoryManager"
        "+prompt_factory: PromptFactory"
        "+create_code_editor() CodeEditor"
        "+create_language_server_symbol_retriever()"
    }
    class Tool {
        "+get_name_from_cls() str"
        "+get_name() str"
        "+can_edit() bool"
        "+is_active() bool"
        "+get_apply_docstring() str"
        "+get_apply_fn_metadata() FuncMetadata"
        "+apply_ex(**kwargs) str"
        "+apply(...) str"
    }
    class ToolMarker {
        "Base marker mixin"
    }
    class ToolMarkerCanEdit {
        "Tool edits files"
    }
    class ToolMarkerOptional {
        "Disabled by default"
    }
    class ToolMarkerDoesNotRequireActiveProject {
        "No project required"
    }
    class ToolMarkerSymbolicRead {
        "LSP read operations"
    }
    class ToolMarkerSymbolicEdit {
        "LSP edit operations"
    }

    Component <|-- Tool
    ToolMarker <|-- ToolMarkerCanEdit
    ToolMarker <|-- ToolMarkerOptional
    ToolMarker <|-- ToolMarkerDoesNotRequireActiveProject
    ToolMarker <|-- ToolMarkerSymbolicRead
    ToolMarkerCanEdit <|-- ToolMarkerSymbolicEdit
    Tool <|-- ReadFileTool
    Tool <|-- CreateTextFileTool
    CreateTextFileTool ..|> ToolMarkerCanEdit
```

Sources: [src/serena/tools/tools_base.py:39-110](), [src/serena/tools/__init__.py:1-13]()

---

## Component Base Class

`Component` is the root base class for all objects that need access to the running agent. It stores a reference to the `SerenaAgent` instance and exposes core context properties [src/serena/tools/tools_base.py:39-42]().

| Property / Method | Returns | Source |
|---|---|---|
| `agent` | The `SerenaAgent` instance | [src/serena/tools/tools_base.py:41]() |
| `project` | Active `Project` (raises if none active) | [src/serena/tools/tools_base.py:64-65]() |
| `memory_manager` | `MemoryManager` from the active project | [src/serena/tools/tools_base.py:54-55]() |
| `prompt_factory` | The agent's `PromptFactory` | [src/serena/tools/tools_base.py:50-51]() |
| `get_project_root()` | Root path of the active project | [src/serena/tools/tools_base.py:43-47]() |
| `create_code_editor()` | `LanguageServerCodeEditor` or `JetBrainsCodeEditor` | [src/serena/tools/tools_base.py:67-68]() |
| `create_language_server_symbol_retriever()` | `LanguageServerSymbolRetriever` | [src/serena/tools/tools_base.py:57-61]() |

Sources: [src/serena/tools/tools_base.py:39-70]()

---

## Tool Base Class and Parameter Typing

`Tool` extends `Component` [src/serena/tools/tools_base.py:131](). Every concrete tool must implement an `apply(...)` method with its specific parameter signature. The base class provides supporting infrastructure for naming, description parsing, and parameter type extraction.

### Tool Naming

`get_name_from_cls()` derives a snake_case name from the class name by stripping a trailing `Tool` suffix and converting CamelCase [src/serena/tools/tools_base.py:162-168]():

| Class Name | Tool Name |
|---|---|
| `ReadFileTool` | `read_file` |
| `CreateTextFileTool` | `create_text_file` |
| `GetCurrentConfigTool` | `get_current_config` |
| `ReplaceContentTool` | `replace_content` |

Sources: [src/serena/tools/tools_base.py:162-172]()

### Parameter Typing and Metadata

Serena inspects the parameter annotations and docstrings of each tool's `apply` method to construct schemas for MCP clients and perform runtime argument validation [src/serena/tools/tools_base.py:138-140](). 

- `get_apply_fn_metadata()` extracts function metadata (`FuncMetadata`) via MCP utilities, mapping parameter types and docstring descriptions [src/serena/tools/tools_base.py:200-265]().
- Parameter aliases (such as mapping `name_path` to `name_path_pattern`) are supported via `get_param_aliases()` definitions on individual tool classes [src/serena/tools/jetbrains_tools.py:117-120]().

Sources: [src/serena/tools/tools_base.py:131-265](), [src/serena/tools/jetbrains_tools.py:117-120]()

---

## ToolMarker Hierarchy and Generated Capabilities

Markers are empty mixin classes that classify tools. They are inspected using `isinstance` and `issubclass` checks throughout the system [src/serena/tools/tools_base.py:71-110]().

| Marker | Effect |
|---|---|
| `ToolMarkerCanEdit` | `can_edit()` returns `True`; tool is removed by `ToolSet.without_editing_tools()` in read-only mode [src/serena/tools/tools_base.py:77-81, 180-187]() |
| `ToolMarkerOptional` | Tool excluded from the default tool set; must be explicitly added via configuration [src/serena/tools/tools_base.py:87-91]() |
| `ToolMarkerDoesNotRequireActiveProject` | `apply_ex` skips the active-project guard check [src/serena/tools/tools_base.py:83-85]() |
| `ToolMarkerSymbolicRead` | Labels tools that use LSP for symbol look-ups [src/serena/tools/tools_base.py:93-96]() |
| `ToolMarkerSymbolicEdit` | Extends `ToolMarkerCanEdit`; labels tools that use LSP for editing [src/serena/tools/tools_base.py:99-103]() |
| `ToolMarkerBeta` | Labels experimental or non-robust tools [src/serena/tools/tools_base.py:105-108]() |

### Generated Tool Capabilities

To allow static tooling and fast checks without instantiating all modules, Serena generates capability lookups in `src/serena/generated/tool_capabilities.py`. Specifically, `EDIT_CAPABLE_TOOL_NAMES` provides a `frozenset` of all tool names that can perform file or memory edits [src/serena/generated/tool_capabilities.py:3-28]():

```python
EDIT_CAPABLE_TOOL_NAMES: frozenset[str] = frozenset({
    "create_text_file",
    "delete_lines",
    "delete_memory",
    "edit_memory",
    "execute_shell_command",
    ...
})
```

Sources: [src/serena/tools/tools_base.py:71-110](), [src/serena/generated/tool_capabilities.py:1-28]()

---

## ToolRegistry

`ToolRegistry` is a **singleton** (decorated with `@singleton`) that discovers and catalogs all `Tool` subclasses belonging to the `serena.tools` package.

### Discovery and Data Flow

```mermaid
flowchart TD
    subgraph "Natural Language & Module Space"
        FT["file_tools.py"]
        ST["symbol_tools.py"]
        MT["memory_tools.py"]
    end
    subgraph "Code Entity Space"
        IR["iter_subclasses(Tool)"]
        FILTER["__module__ starts with serena.tools"]
        DICT["ToolRegistry._tool_dict"]
        REG["RegisteredTool dataclass"]
    end
    FT --> IR
    ST --> IR
    MT --> IR
    IR --> FILTER
    FILTER --> DICT
    DICT --> REG
```

Sources: [src/serena/tools/tools_base.py:438-485]()

### ToolRegistry Methods

| Method | Returns | Source |
|---|---|---|
| `get_all_tool_classes()` | All registered `Tool` subclasses | [src/serena/tools/tools_base.py:461-462]() |
| `get_tool_classes_default_enabled()` | Non-optional tool classes | [src/serena/tools/tools_base.py:464-466]() |
| `get_tool_classes_optional()` | Optional tool classes | [src/serena/tools/tools_base.py:468-470]() |
| `get_tool_names_default_enabled()` | Names of non-optional tools | [src/serena/tools/tools_base.py:472-473]() |
| `get_tool_names_optional()` | Names of optional tools | [src/serena/tools/tools_base.py:475-476]() |
| `get_tool_class_by_name(name)` | Look up class by snake_case name | [src/serena/tools/tools_base.py:478-482]() |
| `is_valid_tool_name(name)` | `True` if name is registered | [src/serena/tools/tools_base.py:484-485]() |

Sources: [src/serena/tools/tools_base.py:461-485]()

---

## ToolSet and AvailableTools

`ToolSet` represents a set of tool names (strings). It is the primary working data structure for building, modifying, and filtering the set of tools the agent should offer.

### Key Methods

- `ToolSet.default()`: Factory method starting from `ToolRegistry().get_tool_names_default_enabled()` [src/serena/agent.py:128-135]()
- `apply(*tool_inclusion_definitions)`: Returns a new `ToolSet` after evaluating inclusion/exclusion rules [src/serena/agent.py:137-183]()
- `without_editing_tools()`: Returns a new `ToolSet` with all `can_edit()` tools stripped out [src/serena/agent.py:185-195]()
- `to_available_tools(all_tools)`: Instantiates/filters the agent's full tool dictionary into an `AvailableTools` container [src/serena/agent.py:206-212]()

### AvailableTools Structure

`AvailableTools` is an instantiated, read-only snapshot containing:
- `tools`: `list[Tool]` [src/serena/agent.py:90]()
- `tool_names`: `list[str]` [src/serena/agent.py:91]()
- `tool_marker_names`: `set[str]` [src/serena/agent.py:96-100]()

Sources: [src/serena/agent.py:81-212]()

---

## How SerenaAgent Computes Active and Exposed Tools

`SerenaAgent` maintains a clear separation between **exposed tools** (registered with the MCP server at startup and fixed for the session) and **active tools** (dynamically evaluated per request based on active modes, project config, and read-only state).

**Agent Tool Computation Architecture**

```mermaid
flowchart TD
    subgraph "Initialization"
        REG["ToolRegistry"] --> ALL["_all_tools (dict[type, Tool])"]
        ALL --> BASECOMP["_create_base_toolset()"]
        BASECOMP --> BASE["_base_toolset (ToolSet)"]
        BASE --> EXP_CONV["to_available_tools()"]
        EXP_CONV --> EXP["_exposed_tools (MCP Server)"]
    end
    subgraph "Runtime Evaluation"
        BASE --> UPD["_update_active_tools()"]
        UPD --> MODES["apply(*active_modes)"]
        MODES --> PROJ["apply(project_config)"]
        PROJ --> RO{"project_config.read_only?"}
        RO -- "yes" --> WE["without_editing_tools()"]
        RO -- "no" --> ACT
        WE --> ACT["_active_tools (Checked at execution)"]
    end
```

Sources: [src/serena/agent.py:302-305, 384-449, 641-657]()

### Phase 1 — All Tools Instantiation
At startup, `SerenaAgent` instantiates every registered tool class once and stores them in `self._all_tools` [src/serena/agent.py:302-305]().

### Phase 2 — Exposed Tools
`_create_base_toolset()` combines global config, active context, and base modes. Because MCP clients generally do not support dynamic tool list updates mid-session, `_exposed_tools` remains fixed [src/serena/agent.py:384-449]().

### Phase 3 — Active Tools
`_update_active_tools()` dynamically computes the permitted active subset on each request by layering active modes, project settings, and read-only flags [src/serena/agent.py:641-657]().

Sources: [src/serena/agent.py:302-449, 641-657]()

---

## Tool Execution: apply_ex

`apply_ex` serves as the centralized execution wrapper for all tool invocations.

Key execution safeguards:
- Runs within task management (`self.agent.issue_task(task)`), enforcing timeouts specified in `SerenaConfig.tool_timeout` [src/serena/tools/tools_base.py:306-309]().
- Validates that the target tool is active (`tool_is_active`) [src/serena/tools/tools_base.py:317-325]().
- Verifies project requirements unless `ToolMarkerDoesNotRequireActiveProject` is present [src/serena/tools/tools_base.py:327-330]().
- Handles language server crashes by triggering an automatic retry and manager reset [src/serena/tools/tools_base.py:355-363]().

Sources: [src/serena/tools/tools_base.py:289-374]()

---

# Page: Tool Execution Pipeline

# Tool Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/agno_agent.py](scripts/agno_agent.py)
- [scripts/demo_run_tools.py](scripts/demo_run_tools.py)
- [src/serena/agno.py](src/serena/agno.py)
- [src/serena/analytics.py](src/serena/analytics.py)
- [src/serena/code_editor.py](src/serena/code_editor.py)
- [src/serena/dashboard/dashboard_api.py](src/serena/dashboard/dashboard_api.py)
- [src/serena/mcp.py](src/serena/mcp.py)
- [src/serena/resources/dashboard/dashboard.css](src/serena/resources/dashboard/dashboard.css)
- [src/serena/resources/dashboard/dashboard.js](src/serena/resources/dashboard/dashboard.js)
- [src/serena/resources/dashboard/index.html](src/serena/resources/dashboard/index.html)
- [src/serena/symbol.py](src/serena/symbol.py)
- [src/serena/tools/__init__.py](src/serena/tools/__init__.py)
- [src/serena/tools/cmd_tools.py](src/serena/tools/cmd_tools.py)
- [src/serena/tools/file_tools.py](src/serena/tools/file_tools.py)
- [src/serena/tools/jetbrains_tools.py](src/serena/tools/jetbrains_tools.py)
- [src/serena/tools/memory_tools.py](src/serena/tools/memory_tools.py)
- [src/serena/tools/symbol_tools.py](src/serena/tools/symbol_tools.py)
- [src/serena/tools/tools_base.py](src/serena/tools/tools_base.py)
- [test/serena/test_analytics.py](test/serena/test_analytics.py)
- [test/serena/test_analytics_imports.py](test/serena/test_analytics_imports.py)
- [test/serena/test_dashboard.py](test/serena/test_dashboard.py)
- [test/serena/test_mcp.py](test/serena/test_mcp.py)
- [test/serena/test_serena_agent.py](test/serena/test_serena_agent.py)
- [test/serena/test_symbol.py](test/serena/test_symbol.py)

</details>



## Purpose and Scope

This document details the tool execution pipeline that processes every tool invocation in Serena. The pipeline wraps tool application logic with validation, logging, exception handling, and resource management. This page focuses specifically on the `apply_ex` wrapper method and its integration with `SerenaFastMCPTool`, `TaskExecutor`, and `ToolUsageStats`.

Sources: [src/serena/tools/tools_base.py:131-203](), [src/serena/mcp.py:85-160]()

## Architecture Overview

The tool execution pipeline follows a wrapper pattern where every tool invocation flows through a standardized `apply_ex` method that adds cross-cutting concerns around the tool-specific `apply` method.

### Data Flow: From MCP to Tool Execution

This diagram associates the natural language request flow with the specific code entities in `serena.mcp`, `serena.agent`, and `serena.tools`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space (LLM/Client)"]
        Client["MCP Client<br/>(e.g., Claude Desktop)"]
        Request["Tool Call Request<br/>(JSON-RPC)"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (Serena Core)"]
        Factory["SerenaMCPFactory<br/>[src/serena/mcp.py:144]()"]
        FastMCPTool["SerenaFastMCPTool<br/>[src/serena/mcp.py:85]()"]
        ApplyEx["Tool.apply_ex<br/>[src/serena/tools/tools_base.py:131]()"]
        Agent["SerenaAgent<br/>[src/serena/agent.py:1017]()"]
        ConcreteTool["Concrete Tool (e.g., FindSymbolTool)<br/>.apply() method [src/serena/tools/symbol_tools.py:73]()"]
    end

    Client -->|"Sends JSON"| Request
    Request -->|"Routed to"| FastMCPTool
    FastMCPTool -->|"Calls"| ApplyEx
    ApplyEx -->|"Invokes"| Agent
    Agent -->|"Invokes"| ConcreteTool
    ConcreteTool -->|"Returns String"| ApplyEx
    ApplyEx -->|"Result"| Client
```

Sources: [src/serena/mcp.py:85-160](), [src/serena/tools/tools_base.py:131-203](), [src/serena/tools/symbol_tools.py:73-146]()

## Entry Points and Schema Sanitization

Tool invocations originate from MCP clients and are handled by `SerenaFastMCPTool` which is constructed via the MCP factory. A critical step before execution is ensuring the tool schema is compatible with the target LLM.

### OpenAI Compatibility
The tool parameter schema is sanitized to ensure compatibility with OpenAI tools (e.g., handling numeric type restrictions) when required [src/serena/mcp.py:85-100](). This allows Serena to work effectively within clients like Codex that have strict schema requirements.

### The Execution Wrapper
The MCP tool's execution function is defined within `SerenaFastMCPTool.__init__` [src/serena/mcp.py:130-135](). This function wraps the tool call in `apply_ex` [src/serena/mcp.py:132](). Any `ToolCallError` raised during the pipeline is converted into an MCP `ToolError` [src/serena/mcp.py:133-134]().

Sources: [src/serena/mcp.py:85-160](), [src/serena/tools/tools_base.py:118-130]()

## The apply_ex Pipeline

The `apply_ex` method in the `Tool` base class implements the complete execution pipeline.

### Pipeline Stages

| Stage | Implementation | Description |
|-------|----------------|-------------|
| **Active Check** | `tool_is_active` | Verifies the tool is enabled in the current context/mode via the agent configuration. |
| **Project Check** | `ToolMarker` | Ensures an active project exists unless the tool is marked with `ToolMarkerDoesNotRequireActiveProject` [src/serena/tools/tools_base.py:83-84](). |
| **Input Sanitization** | `_sanitize_input_param` | Counteracts HTML escaping of `<` and `>` characters performed by some clients [src/serena/tools/tools_base.py:148-152](). |
| **Execution** | `apply()` | The core tool logic is executed via the function retrieved by `get_apply_fn()` [src/serena/tools/tools_base.py:173-178](). |
| **Recovery** | `SolidLSPException` | Automatically restarts the language server if it crashed during execution [src/serena/tools/symbol_tools.py:35-43](). |
| **Analytics** | `record_tool_usage` | Updates usage statistics with input/output token estimates [src/serena/analytics.py:10-45](). |

Sources: [src/serena/tools/tools_base.py:131-203](), [src/serena/tools/symbol_tools.py:35-43](), [src/serena/analytics.py:10-45]()

## Error Handling and Recovery

Serena employs a robust exception handling strategy to ensure the LLM receives actionable feedback rather than internal stack traces.

### Automatic LSP Restart
If a tool call fails due to a terminated language server (detected via `SolidLSPException` from the `solidlsp` library), the pipeline attempts recovery:
1. It identifies the affected language server ID.
2. It triggers language server re-initialization.
3. It retries the `apply()` call.

### Exception Catching
When exception catching is enabled for the agent, the pipeline catches generic `Exception` types, logs the error, and returns a string message to the LLM [src/serena/tools/tools_base.py:118-130](). If a `ToolCallError` occurs, the specific error message is extracted [src/serena/tools/tools_base.py:127-128]().

Sources: [src/serena/tools/tools_base.py:118-130](), [src/serena/tools/symbol_tools.py:35-43]()

## Tool Usage Tracking and Analytics

Serena tracks usage metrics via a tool usage recording system to monitor cost and performance.

### Token Estimation
Usage statistics include token counts for both tool inputs and outputs. Serena calculates these during the final stage of execution using token estimators [src/serena/analytics.py:10-45]().

### ToolUsageStats
The recording methods update the `ToolUsageStats` structures thread-safely using synchronization locks [src/serena/analytics.py:10-45]().

```mermaid
graph LR
    subgraph "ToolUsageTracking" ["Tool Usage Tracking"]
        Lock["Lock"]
        Map["Stats Map (dict)"]
    end

    subgraph "StatsEntry" ["Stats Entry"]
        Count["num_times_called"]
        InTokens["input_tokens"]
        OutTokens["output_tokens"]
    end

    ApplyEx["Tool.apply_ex"] -->|"record_tool_usage"| Lock
    Lock --> Map
    Map -->|"updates"| StatsEntry
    StatsEntry --> Count
    StatsEntry --> InTokens
    StatsEntry --> OutTokens
```

Sources: [src/serena/tools/tools_base.py:131-203](), [src/serena/analytics.py:10-45]()

## Dashboard Integration

The execution pipeline's metadata and results are exposed via dashboard APIs and monitoring interfaces.

- **Logs**: The `MemoryLogHandler` captures all logs generated during tool execution, which are then retrieved by the dashboard frontend [src/serena/resources/dashboard/dashboard.js:1-41]().
- **Stats**: Serialized usage statistics summaries are calculated and provided via dashboard endpoints [src/serena/resources/dashboard/index.html:100-106]().
- **Queueing**: Task executors manage the status of tasks issuing tool calls, allowing the dashboard to show running versus finished executions [src/serena/resources/dashboard/index.html:107-112]().

Sources: [src/serena/resources/dashboard/dashboard.js:1-41](), [src/serena/resources/dashboard/index.html:100-120]()

---

# Page: Tool Reference

# Tool Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/060_dashboard.md](docs/02-usage/060_dashboard.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [src/serena/code_editor.py](src/serena/code_editor.py)
- [src/serena/symbol.py](src/serena/symbol.py)
- [src/serena/tools/__init__.py](src/serena/tools/__init__.py)
- [src/serena/tools/cmd_tools.py](src/serena/tools/cmd_tools.py)
- [src/serena/tools/config_tools.py](src/serena/tools/config_tools.py)
- [src/serena/tools/file_tools.py](src/serena/tools/file_tools.py)
- [src/serena/tools/jetbrains_tools.py](src/serena/tools/jetbrains_tools.py)
- [src/serena/tools/memory_tools.py](src/serena/tools/memory_tools.py)
- [src/serena/tools/symbol_tools.py](src/serena/tools/symbol_tools.py)
- [src/serena/tools/tools_base.py](src/serena/tools/tools_base.py)
- [src/serena/tools/workflow_tools.py](src/serena/tools/workflow_tools.py)
- [src/serena/util/git.py](src/serena/util/git.py)
- [src/serena/util/shell.py](src/serena/util/shell.py)
- [test/serena/test_file_tools.py](test/serena/test_file_tools.py)
- [test/serena/test_serena_agent.py](test/serena/test_serena_agent.py)
- [test/serena/test_symbol.py](test/serena/test_symbol.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for all built-in tools exposed by Serena. Serena tools bridge the gap between LLM requests and the underlying codebase, supporting multiple backends (Language Server Protocol via `SolidLanguageServer`, JetBrains IDE plugins, and direct filesystem/memory abstractions). Every tool inherits from the `Tool` base class [src/serena/tools/tools_base.py:131](), executes via `apply_ex`, and relies on `ToolMarker` classes [src/serena/tools/tools_base.py:71-110]() to dictate exposure and capabilities across different modes.

Sources: [src/serena/tools/tools_base.py:71-131]()

---

## Tool Architecture and Base Classes

All built-in tools inherit from `Tool` (or specialized mixins like `LspApiMixin`, `EditApiMixin`, `FsApiMixin`, `MemoryApiMixin`, and `JetBrainsApiMixin`) which sub-dispatch calls into the active execution interface (REPL APIs or direct component managers).

### Tool Execution Flow

The following diagram illustrates how an incoming request is translated from the Natural Language Space down to the Code Entity Space.

**Tool Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["MCPToolCall"]
    end

    subgraph "Serena_Tool_Layer"
        B["SerenaMCPFactory"] -- "routes" --> C["Tool.apply_ex"]
        C -- "invokes" --> D["Tool.apply"]
        D -- "delegates" --> E["LspApi / FsApi / EditApi / MemoryApi"]
    end

    subgraph "Code_Entity_Space"
        E -- "LSP Request" --> F["SolidLanguageServer"]
        E -- "File I/O" --> G["write_file_atomic"]
        E -- "IDE Client" --> H["JetBrainsPluginClient"]
    end
```
Sources: [src/serena/tools/tools_base.py:131-203](), [src/serena/tools/symbol_tools.py:22-34]()

---

## Symbolic Read Tools

Symbolic read tools execute semantic queries using language server capabilities rather than naive text matching.

| Tool | Backend | Description |
| :--- | :--- | :--- |
| `FindSymbolTool` | LSP | Global or local symbol search by name path pattern with optional depth, body retrieval, and kind filtering [src/serena/tools/symbol_tools.py:73-146](). |
| `GetSymbolsOverviewTool` | LSP | Retrieves top-level symbols defined in a file, grouped by `SymbolKind` [src/serena/tools/symbol_tools.py:45-71](). |
| `FindDeclarationTool` | LSP | Locates the declaration or definition of a symbol. |
| `FindImplementationsTool` | LSP | Locates implementations of interfaces or abstract methods. |
| `FindReferencingSymbolsTool` | LSP | Finds all references to a specific symbol across the project. |

### Name Path Matching
Symbols are addressed using Name Paths (e.g., `MyClass/my_method`). The `NamePathMatcher` class [src/serena/symbol.py:145]() evaluates patterns against these paths, supporting absolute paths (starting with `/`), relative suffix matching, and overload indexing (e.g., `method[0]`) [src/serena/symbol.py:145-182]().

Sources: [src/serena/symbol.py:145-191](), [src/serena/tools/symbol_tools.py:45-146]()

---

## Symbolic Editing Tools

Symbolic editing tools perform precise structural modifications on source code via the `CodeEditor` abstraction [src/serena/code_editor.py:26]().

*   **`ReplaceSymbolBodyTool`**: Replaces the source body of a unique symbol identified by its name path [src/serena/code_editor.py:110-129]().
*   **`InsertAfterSymbolTool` / `InsertBeforeSymbolTool`**: Inserts code relative to existing symbol boundaries.
*   **`RenameSymbol` / `SafeDeleteSymbol`**: Performs language server-backed safe refactoring, verifying references prior to removal.

**Code Editing Architecture**
```mermaid
classDiagram
    class CodeEditor {
        <<abstract>>
        +replace_body(name_path, file, body)
        +insert_after_symbol(name_path, file, body)
    }
    class LanguageServerCodeEditor {
        -LanguageServerSymbolRetriever retriever
    }
    class JetBrainsCodeEditor {
        -JetBrainsPluginClient client
    }
    CodeEditor <|-- LanguageServerCodeEditor
    CodeEditor <|-- JetBrainsCodeEditor
    
    class Tool {
        +apply()
    }
    class EditingToolWithDiagnostics {
        +DiagnosticsContext context
    }
    Tool <|-- EditingToolWithDiagnostics
    EditingToolWithDiagnostics <|-- ReplaceSymbolBodyTool
    EditingToolWithDiagnostics <|-- CreateTextFileTool
```
Sources: [src/serena/code_editor.py:26-129](), [src/serena/tools/tools_base.py:77-103]()

---

## File Tools

File tools manage raw filesystem interactions while respecting ignore patterns and project boundaries.

*   **`ReadFileTool`**: Reads file content with `start_line` and `end_line` windowing [src/serena/tools/file_tools.py:45-63]().
*   **`CreateTextFileTool`**: Creates or overwrites files atomically via `write_file_atomic` [src/serena/tools/file_tools.py:65-80]().
*   **`ListDirTool`**: Lists directory contents recursively, optionally skipping ignored files [src/serena/tools/file_tools.py:82-103]().
*   **`FindFileTool`**: Finds files matching filename masks (wildcards `*` or `?`) [src/serena/tools/file_tools.py:105-120]().
*   **`ReplaceContentTool`**: Performs literal or regex-based content replacements across file text [src/serena/tools/file_tools.py:122-155]().

Sources: [src/serena/tools/file_tools.py:45-155]()

---

## Memory Tools

Memory tools provide persistent storage for agent reflections and cross-session knowledge inside `.serena/memories` [src/serena/memories/memory_manager.py:22]().

*   **`WriteMemoryTool`**: Writes Markdown-formatted project memory [src/serena/tools/memory_tools.py:24-42]().
*   **`ReadMemoryTool`**: Retrieves memory contents by name [src/serena/tools/memory_tools.py:45-54]().
*   **`ListMemoriesTool`**: Lists available memories, filtering by topic [src/serena/tools/memory_tools.py:57-66]().
*   **`DeleteMemoryTool`**: Deletes a memory file [src/serena/tools/memory_tools.py:69-78]().
*   **`RenameMemoryTool`**: Renames memories and updates `mem:` prefixed cross-references [src/serena/tools/memory_tools.py:81-93]().
*   **`EditMemoryTool`**: Performs literal or regex editing within a memory [src/serena/tools/memory_tools.py:96-122]().

Sources: [src/serena/tools/memory_tools.py:24-122]()

---

## Workflow and Config Tools

These tools handle agent initialization, instruction manuals, configuration introspection, and project activation.

*   **`ActivateProjectTool`**: Activates a project by name or path, loading configuration and initializing language backends [src/serena/tools/config_tools.py:39-56]().
*   **`GetCurrentConfigTool`**: Prints active project configuration, tools, contexts, and modes [src/serena/tools/config_tools.py:73-82]().
*   **`OnboardingTool`**: Triggers initial project structure analysis and task identification [src/serena/tools/workflow_tools.py:10-26]().
*   **`InitialInstructionsTool`**: Returns the Serena Instructions Manual system prompt [src/serena/tools/workflow_tools.py:28-40]().
*   **`SerenaInfoTool`**: Retrieves advanced topic documentation on demand [src/serena/tools/workflow_tools.py:42-56]().

Sources: [src/serena/tools/config_tools.py:39-82](), [src/serena/tools/workflow_tools.py:10-56]()

---

## Query-Project and Shell Tools

*   **`ExecuteShellCommandTool`**: Runs shell commands (e.g., tests or builds) in the project root [src/serena/tools/cmd_tools.py:14-38](). Requires user approval depending on client security settings.
*   **Query-Project Tools**: Allow querying symbols and information across non-active projects via `ProjectServerClient` [src/serena/tools/query_project_tools.py]().

Sources: [src/serena/tools/cmd_tools.py:14-38]()

---

## JetBrains Tools

When operating under the JetBrains language backend (`LanguageBackend.JETBRAINS`), Serena utilizes tools that communicate with the `JetBrainsPluginClient` instead of an LSP server [src/serena/tools/jetbrains_tools.py:15-26]().

*   **`JetBrainsFindSymbolTool`**: Searches symbols globally or locally, supporting external library dependency searches via `search_deps=True` [src/serena/tools/jetbrains_tools.py:28-116]().
*   **`JetBrainsMoveTool`**: Moves files, directories, or symbols and automatically updates references across the IDE workspace [src/serena/tools/jetbrains_tools.py:122-144]().

Sources: [src/serena/tools/jetbrains_tools.py:15-144]()

---

# Page: REPL Agent Interface

# REPL Agent Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/memories/repl.md](.serena/memories/repl.md)
- [src/serena/repl/facade.py](src/serena/repl/facade.py)
- [src/serena/repl/repl.py](src/serena/repl/repl.py)
- [src/serena/repl/representable.py](src/serena/repl/representable.py)
- [src/serena/session.py](src/serena/session.py)
- [src/serena/tools/repl_tools.py](src/serena/tools/repl_tools.py)
- [test/serena/repl/__init__.py](test/serena/repl/__init__.py)
- [test/serena/repl/api/__init__.py](test/serena/repl/api/__init__.py)
- [test/serena/repl/api/test_cfg_api.py](test/serena/repl/api/test_cfg_api.py)
- [test/serena/repl/api/test_edit_api.py](test/serena/repl/api/test_edit_api.py)
- [test/serena/repl/api/test_fs_api.py](test/serena/repl/api/test_fs_api.py)
- [test/serena/repl/api/test_jetbrains_api.py](test/serena/repl/api/test_jetbrains_api.py)
- [test/serena/repl/api/test_mem_api.py](test/serena/repl/api/test_mem_api.py)
- [test/serena/repl/api/test_shell_api.py](test/serena/repl/api/test_shell_api.py)
- [test/serena/repl/test_repl.py](test/serena/repl/test_repl.py)
- [test/serena/test_project.py](test/serena/test_project.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Serena's REPL (Read-Eval-Print Loop) agent interface. Instead of issuing multiple disjoint tool calls, the REPL agent interface exposes Serena's capabilities through a Python code execution environment anchored by the `SerenaReplTool` [src/serena/tools/repl_tools.py:12-65]() and accessed via the entrypoint object `s` [src/serena/repl/repl.py:49-53](). 

This page covers the execution environment, facade objects, API inclusion definitions, rendering protocols via `Representable`, and session state management. For deep technical details on specific domains, refer to the child pages:
- [REPL API Modules](#7.4.1)
- [Text Search and Replacement Utilities](#7.4.2)

---

## 1. Overview of the REPL Agent Interface and When to Prefer It

The REPL agent interface offers an alternative interaction paradigm to the classic individual tool set [.serena/memories/repl.md:1-4](). Rather than requiring separate tool round-trips for searching, filtering, and modifying code, the LLM executes a block of Python code like a notebook cell [.serena/memories/repl.md:5-6](). 

### When to Prefer REPL over Individual Tools
- **Complex Data Chaining**: When results from a search (e.g., `lsp.find_symbol`) need to be filtered, aggregated, or transformed before being passed to another operation.
- **Multi-Step Workflows**: Combining symbol lookups, content replacements, and memory updates within a single conversational turn while persisting helper functions or variables across executions [.serena/memories/repl.md:55-58]().
- **Reduced Latency**: Eliminating multiple LLM round-trips by performing conditional logic directly inside the Python execution context.

```mermaid
graph TD
    sub5["Natural Language Space"] --> |"Expresses Intent"| sub6["Code Entity Space"]
    sub6 --> A["SerenaReplTool\n(src/serena/tools/repl_tools.py)"]
    A --> B["SerenaRepl\n(src/serena/repl/repl.py)"]
    B --> C["SerenaReplEntrypoint 's'\n(src/serena/repl/repl.py)"]
    C --> D["Facade Instances\n(src/serena/repl/facade.py)"]
    D --> E["FacadeApi Implementations\n(src/serena/repl/api/)"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Bridging Natural Language Intent to REPL Code Execution Entities*

Sources: [src/serena/tools/repl_tools.py:1-65](), [src/serena/repl/repl.py:49-110](), [.serena/memories/repl.md:1-17]()

---

## 2. The `SerenaReplTool` and Execution Environment

The core entry point for the REPL interface is `SerenaReplTool`, defined in `src/serena/tools/repl_tools.py` [src/serena/tools/repl_tools.py:12-15](). It accepts a session identifier and a snippet of Python `code` [src/serena/tools/repl_tools.py:29-63]().

The execution environment (`SerenaRepl`) evaluates code with notebook-like semantics:
- **Module-Level Execution**: Statements are executed at the module level in the session's shared namespace [.serena/memories/repl.md:5-6]().
- **Trailing Expression Result**: The value of the final expression in the code block is rendered and returned to the LLM [.serena/memories/repl.md:5-6]().
- **Session Persistence**: Top-level variables, functions, and imports persist across calls within the same session [src/serena/repl/repl.py:56-65](). Users can inspect persisted variables using `s.vars()` or clear them using `s.clear()` [src/serena/repl/repl.py:127-154]().

Sources: [src/serena/tools/repl_tools.py:12-65](), [src/serena/repl/repl.py:1-155](), [.serena/memories/repl.md:1-68]()

---

## 3. Facades, `ApiInclusionDefinition`, and Progressive Disclosure

Serena's functionality is organized into **Facades** (attributes of `s`, such as `s.lsp`, `s.edit`, `s.fs`, `s.mem`, `s.shell`, `s.jb`, and `s.cfg`) [.serena/memories/repl.md:1-4](). Each facade groups related operations by domain rather than read/write separation [.serena/memories/repl.md:25-26]().

### Configuration via `ApiInclusionDefinition`
Which facades and methods are exposed to the LLM is controlled via configuration structures such as `ApiInclusionDefinition` [src/serena/config/serena_config.py](), which processes included and excluded APIs hierarchically across global configs, contexts, modes, and project configurations [.serena/memories/repl.md:84-86]().

### Progressive Disclosure via `s.info()`
To prevent token bloat, the REPL uses progressive disclosure:
1. **Tier 0**: Only facade names, descriptions, and method names are exposed initially [.serena/memories/repl.md:34-35]().
2. **Tier 1**: `s.info("<facade>")` or `s.info("<facade>.<method>")` retrieves detailed signatures and docstrings [src/serena/tools/repl_tools.py:37-39]().
3. **Tier 2**: Type definitions can be queried on demand when the LLM intends to process complex objects programmatically [.serena/tools/repl_tools.py:41-43]().

```mermaid
graph TD
    sub7["Natural Language Space"] --> |"Requests API Docs"| sub8["Code Entity Space"]
    sub8 --> F["SerenaReplEntrypiont.info()\n(src/serena/repl/repl.py)"]
    F --> G["Facade\n(src/serena/repl/facade.py)"]
    G --> H["FacadeMethod\n(src/serena/repl/facade.py)"]
    H --> I["ReferencedType\n(src/serena/repl/facade.py)"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Progressive Disclosure Flow via REPL Facade Components*

Sources: [src/serena/repl/facade.py:1-168](), [src/serena/repl/repl.py:49-166](), [.serena/memories/repl.md:31-51]()

---

## 4. Representation, Rendering, and Sessions

### Representation (`Representable`)
Objects returned by facade methods often implement the `Representable` protocol (`src/serena/repl/representable.py`) [src/serena/repl/representable.py:63-73]() or use a `Renderer` [src/serena/repl/representable.py:20-61]() to format output specifically for LLM consumption (e.g., element-wise rendering of lists [src/serena/tools/repl_tools.py:46-47](), JSON serialization for data dictionaries [src/serena/repl/representable.py:87-106](), and character length limitation policies).

### Session Management (`SerenaSession`)
Because modern MCP transport versions may not maintain persistent connection identifiers across calls, REPL sessions are explicitly tracked using LLM-supplied session IDs [src/serena/session.py:15-21](). The `SessionRegistry` handles session lifecycle management, LRU eviction, and idle TTL cleanup (`src/serena/session.py`) [src/serena/session.py:35-89]().

Sources: [src/serena/repl/representable.py:1-106](), [src/serena/session.py:15-89](), [.serena/memories/repl.md:52-68]()

---

## 5. Child Pages

For detailed documentation on the implementation and inner workings of the REPL interfaces, consult the following child pages:

- **[REPL API Modules](#7.4.1)** — Covers individual facade implementations (`lsp_api`, `fs_api`, `edit_api`, `jb_api`, `mem_api`, `shell_api`, `ext_api`), their operations, return structures, and test suites.
- **[Text Search and Replacement Utilities](#7.4.2)** — Covers the underlying text utility primitives (`search_text`/`search_files`, `GlobMatcher`, `ContentReplacer`, `MultiFileContentReplacer`, and `TextUtils` coordinate handling).

Sources: [.serena/memories/repl.md:1-86]()

---

# Page: REPL API Modules

# REPL API Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/serena/project_server.py](src/serena/project_server.py)
- [src/serena/repl/api/edit_api.py](src/serena/repl/api/edit_api.py)
- [src/serena/repl/api/ext_api.py](src/serena/repl/api/ext_api.py)
- [src/serena/repl/api/fs_api.py](src/serena/repl/api/fs_api.py)
- [src/serena/repl/api/jb_api.py](src/serena/repl/api/jb_api.py)
- [src/serena/repl/api/lsp_api.py](src/serena/repl/api/lsp_api.py)
- [src/serena/repl/api/mem_api.py](src/serena/repl/api/mem_api.py)
- [src/serena/repl/api/shell_api.py](src/serena/repl/api/shell_api.py)
- [src/serena/repl/external_project.py](src/serena/repl/external_project.py)
- [src/serena/tools/query_project_tools.py](src/serena/tools/query_project_tools.py)
- [test/serena/test_external_projects.py](test/serena/test_external_projects.py)
- [test/serena/test_project_server.py](test/serena/test_project_server.py)

</details>



The REPL API modules form the core programmatic execution surface of Serena's Python REPL interface. Accessed via facades exposed through the `serena_repl` tool, these modules offer language-server-backed queries, file system management, content editing, IDE integration, persistent memory manipulation, shell execution, and cross-project querying.

---

## 1. Language Server API (`lsp_api.py`)

The `lsp_api` module provides language-server-backed symbolic operations, encapsulating requests into renderable domain objects such as `LspSymbolCollection` and `LspSymbol` [src/serena/repl/api/lsp_api.py:43-92]().

### Key Classes and Operations

- **`LspSymbolCollection`**: Represents a collection of `LanguageServerSymbol` instances retrieved from a language backend [src/serena/repl/api/lsp_api.py:43-48](). It provides methods to aggregate name paths per relative path [src/serena/repl/api/lsp_api.py:68-72]().
- **`LspSymbol`**: Encapsulates a single retrieved symbol alongside optional hover-like diagnostic or descriptive information [src/serena/repl/api/lsp_api.py:75-92]().
- **`SymbolOutputParams`**: A configuration dataclass controlling symbol serialization parameters such as depth, inclusion of bodies, locations, kinds, and filtering predicates [src/serena/repl/api/lsp_api.py:93-108]().
- **Renderers**: `LspSymbolCollectionRenderer` and `LspSymbolRenderer` handle JSON conversion, grouping via `SymbolDictGrouper`, and automatic length limiting with fallback strategies (e.g., fallback to relative path-to-name-path summaries) [src/serena/repl/api/lsp_api.py:110-182]().

```mermaid
graph TD
    NaturalLanguage["LLM Prompt / REPL Code"] -->|Calls| LspApi[LspApi Facade]
    LspApi -->|Retrieves| LS[LanguageServerSymbol]
    LS -->|Wraps in| Collection[LspSymbolCollection]
    Collection -->|Renders via| Renderer[LspSymbolCollectionRenderer]
    Renderer -->|Limits & Fallback| JSONOutput[JSON Output String]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: Natural Language Space to Code Entity Space - LSP Symbol Query Flow*

Sources: [src/serena/repl/api/lsp_api.py:43-182]()

---

## 2. File System API (`fs_api.py`)

The `fs_api` module provides file-system-level operations (reading files, directory listings, and pattern searches) independent of language backend parsing semantics [src/serena/repl/api/fs_api.py:1-167]().

### Core Components

- **`FileContent`**: Wraps lines of a file and provides a `.text` property joining them with newlines [src/serena/repl/api/fs_api.py:22-40]().
- **`DirectoryListing`**: Holds lists of relative paths for directories and files (`dirs`, `files`), rendered via `DirectoryListingRenderer` [src/serena/repl/api/fs_api.py:47-69]().
- **`PatternMatches`**: Encapsulates occurrences of pattern searches using `MatchedConsecutiveLines` [src/serena/repl/api/fs_api.py:71-95]().
- **`FsApi`**: Exposes facade methods corresponding to tools like `ReadFileTool`, `FindFileTool`, `ListDirTool`, and `SearchForPatternTool` [src/serena/repl/api/fs_api.py:167-182]().

Sources: [src/serena/repl/api/fs_api.py:22-182]()

---

## 3. Editing API (`edit_api.py`)

The `edit_api` module handles content modifications inside files. It functions independently of the language backend, utilizing the `ContentReplacer` and `EditedFileContext` abstractions [src/serena/repl/api/edit_api.py:1-123]().

### Key Features

- **`ReplacementPreview`**: Represents prospective multi-file changes without modifying state [src/serena/repl/api/edit_api.py:28-52](). Each `ReplacementOccurrence` contains an unique `occurrence_id`, `relative_path`, `start_line`, `end_line`, and diff context [src/serena/repl/api/edit_api.py:28-34]().
- **`replace_content`**: Replaces occurrences in a single file supporting literal or regex modes (with multiline/dotall flags enabled) [src/serena/repl/api/edit_api.py:87-123]().
- **`replace_in_files`**: Performs dry-runs (`dry_run=True`) returning occurrence IDs so agents can pick precise changes before applying them [src/serena/repl/api/edit_api.py:125-153]().

Sources: [src/serena/repl/api/edit_api.py:28-153]()

---

## 4. JetBrains API (`jb_api.py`)

The `jb_api` module implements IDE-backed operations interfacing directly with the JetBrains plugin client [src/serena/repl/api/jb_api.py:1-110]().

### Structure

- **`JetBrainsSymbolCollection`**: Represents symbols retrieved via JetBrains Data Transfer Objects (`SymbolDTO`) [src/serena/repl/api/jb_api.py:40-69]().
- **`JetBrainsSymbolsOverview`**: Captures top-level symbol structures and file-level documentation [src/serena/repl/api/jb_api.py:112-130]().
- **Renderers**: `JetBrainsSymbolCollectionRenderer`, `JetBrainsReferencesRenderer`, and `JetBrainsSymbolsOverviewRenderer` manage formatting hierarchies, falling back to identifier lists or type counters under length constraints [src/serena/repl/api/jb_api.py:70-170]().

Sources: [src/serena/repl/api/jb_api.py:40-170]()

---

## 5. Memory API (`mem_api.py`)

The `mem_api` module manages persistent project notes and onboarding information via `MemoryManager` [src/serena/repl/api/mem_api.py:1-110]().

### Operations

- **`MemoryList`**: Combines writable memories and read-only (e.g., global) memories [src/serena/repl/api/mem_api.py:30-50]().
- **`write_memory` / `edit_memory`**: Enforces length constraints and supports cross-memory references prefixed with `mem:` (e.g., `mem:auth`) [src/serena/repl/api/mem_api.py:88-136]().
- **`rename_memory`**: Automatically propagates and updates `mem:` reference links across project files [src/serena/repl/api/mem_api.py:138-156]().

Sources: [src/serena/repl/api/mem_api.py:30-167]()

---

## 6. Shell API (`shell_api.py`)

The `shell_api` module exposes command-line execution capabilities via `execute_shell_command` [src/serena/repl/api/shell_api.py:1-88]().

### Key Classes

- **`ShellCommandOutput`**: Wraps `ShellCommandResult` providing properties for `stdout`, `stderr`, `return_code`, and `cwd` [src/serena/repl/api/shell_api.py:19-48]().
- **`ShellApi`**: Enforces project-root relative working directory resolution and safety guidelines prohibiting long-running server processes [src/serena/repl/api/shell_api.py:54-88]().

Sources: [src/serena/repl/api/shell_api.py:19-88]()

---

## 7. External Projects API and Server (`ext_api.py`, `project_server.py`)

The `ext_api` module and `ProjectServer` infrastructure allow read-only or read-write access to projects other than the currently active one [src/serena/repl/api/ext_api.py:1-115](), [src/serena/project_server.py:52-131]().

### Architecture and Data Flow

- **`ExternalProjectsApi`**: Implements `list_projects`, `read_project_context`, and `project_context` [src/serena/repl/api/ext_api.py:60-115]().
- **`ExternalProjectContextManager`**: Implements a context manager (`with s.ext.read_project_context("...")`) that temporarily activates an external project [src/serena/repl/api/ext_api.py:20-58]().
- **`ExternalProjectExecution`**: Routes calls either locally or remotely based on whether symbol lookups or language servers are required [src/serena/repl/external_project.py:15-67]().
- **`ProjectServer`**: A lightweight Flask application running on `SerenaPorts.PROJECT_SERVER_PORT` that loads requested projects on demand and exposes endpoints like `/query_project` and `/call_facade_method` [src/serena/project_server.py:52-131]().

```mermaid
graph TD
    ClientREPL["SerenaAgent REPL"] -->|Calls Context Manager| ExtCtx[ExternalProjectContextManager]
    ExtCtx -->|Switches Execution| ExtExec[ExternalProjectExecution]
    ExtExec -->|Requests over HTTP| ProjServer[ProjectServer]
    ProjServer -->|Loads on Demand| ProjInstance[Project Instance]
    ProjInstance -->|Executes via LSP| LSBackend[SolidLanguageServer]
    LSBackend -->|Returns Pickled Result| ProjServer
    ProjServer -->|Byte Stream Response| ClientREPL

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Natural Language Space to Code Entity Space - External Project Remote Execution Flow*

Sources: [src/serena/repl/api/ext_api.py:20-115](), [src/serena/project_server.py:52-165](), [src/serena/repl/external_project.py:15-67]()

---

# Page: Text Search and Replacement Utilities

# Text Search and Replacement Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/070_security.md](docs/02-usage/070_security.md)
- [scripts/profile_search_text.py](scripts/profile_search_text.py)
- [src/serena/util/file_proxy.py](src/serena/util/file_proxy.py)
- [src/serena/util/file_system.py](src/serena/util/file_system.py)
- [src/serena/util/inspection.py](src/serena/util/inspection.py)
- [src/serena/util/text_utils.py](src/serena/util/text_utils.py)
- [src/solidlsp/language_servers/common.py](src/solidlsp/language_servers/common.py)
- [src/solidlsp/language_servers/devsense_php_language_server.py](src/solidlsp/language_servers/devsense_php_language_server.py)
- [src/solidlsp/ls_utils.py](src/solidlsp/ls_utils.py)
- [test/serena/test_code_editor_atomic_writes.py](test/serena/test_code_editor_atomic_writes.py)
- [test/serena/test_path_confinement.py](test/serena/test_path_confinement.py)
- [test/serena/test_text_utils.py](test/serena/test_text_utils.py)
- [test/serena/util/test_file_system.py](test/serena/util/test_file_system.py)
- [test/solidlsp/php/test_devsense_php_language_server.py](test/solidlsp/php/test_devsense_php_language_server.py)
- [test/solidlsp/test_text_coordinates.py](test/solidlsp/test_text_coordinates.py)
- [test/solidlsp/test_text_utils.py](test/solidlsp/test_text_utils.py)
- [test/solidlsp/util/test_ls_utils.py](test/solidlsp/util/test_ls_utils.py)

</details>



## Purpose and Scope
This page documents the text search, coordinate handling, file proxying, and content replacement utilities underpinning Serena's code search and editing capabilities. These utilities are implemented primarily in `src/serena/util/text_utils.py`, `src/solidlsp/ls_utils.py`, and `src/serena/util/file_proxy.py`. They provide high-performance regex search with context lines, robust LSP-compliant line-and-column coordinate tracking, glob pattern matching with brace expansion, abstract file representations, and multi-file transactional content replacement with diff generation.

Sources: [`src/serena/util/text_utils.py:1-24](), [`src/solidlsp/ls_utils.py:1-33](), [`src/serena/util/file_proxy.py:1-13]()

---

## 1. Text Search Engine (`search_text` & `search_files`)

The text search engine provides pattern matching over strings or source files using regular expressions or glob-like patterns. The core search function `search_text` scans content and returns structured match records containing surrounding context lines.

```mermaid
title "Text Search and Coordinate Resolution Pipeline"
graph TD
    Query["NaturalLanguageSearchQuery"] --> ST["serena.util.text_utils.search_text"]
    ST --> TCP["solidlsp.ls_utils.TextCoordinateProvider"]
    TCP --> TC["solidlsp.ls_utils.TextCoordinates"]
    TC --> MCL["serena.util.text_utils.MatchedConsecutiveLines"]
    MCL --> TL["serena.util.text_utils.TextLine"]
```
Sources: [`src/serena/util/text_utils.py:126-174](), [`src/solidlsp/ls_utils.py:184-196]()

### Core Search Components
- **`search_text`**: Located in `src/serena/util/text_utils.py`, this function accepts a `pattern`, optional `content`, `source_file_path`, context line counts, and a `multiline` flag [src/serena/util/text_utils.py:126-146](). It compiles regular expressions with `re.MULTILINE` and `re.DOTALL` flags when multiline mode is enabled [src/serena/util/text_utils.py:163-164]().
- **`TextLine` and `LineType`**: Matches break down individual lines via `TextLine`, classified using the `LineType` `StrEnum`: `MATCH`, `BEFORE_MATCH` (prefix), and `AFTER_MATCH` (postfix) [src/serena/util/text_utils.py:26-45]().
- **`MatchedConsecutiveLines`**: Groups a match with its surrounding context lines, exposing properties like `start_line`, `end_line`, and `num_matched_lines` [src/serena/util/text_utils.py:65-102]().

Sources: [`src/serena/util/text_utils.py:26-102](), [`src/serena/util/text_utils.py:126-174]()

---

## 2. Coordinate Handling and Text Manipulation (`TextUtils` & `TextStepper`)

Accurate text positioning is critical for language server integration and safe edits. Serena utilizes `TextStepper`, `TextCoordinateProvider`, and `TextUtils` to translate between absolute character indices and 0-based `(line, column)` coordinates.

### Coordinate and Stepper Classes
- **`TextStepper`**: Steps through text line-by-line while tracking 0-based `line`, `col`, and absolute `idx`. It correctly handles LSP-defined newline sequences (`\n`, `\r\n`, and `\r`) [src/solidlsp/ls_utils.py:44-87]().
- **`TextCoordinates`**: A simple dataclass holding `line` and `col` integer fields [src/solidlsp/ls_utils.py:184-196]().
- **`TextCoordinateProvider`**: Precomputes line start offsets over a text buffer so that match offsets can be resolved via binary search rather than linear scans [src/serena/util/text_utils.py:158-160]().

### `TextUtils` Operations
`TextUtils` provides methods for splitting lines (`split_lines`), mapping indices (`get_line_col_from_index`, `get_index_from_line_col`), inserting text (`insert_text_at_position`), and deleting regions (`delete_text_between_positions`), accounting for edge cases such as trailing newlines and carriage-return line-feed (`\r\n`) merging [test/solidlsp/test_text_utils.py:10-138]().

Sources: [`src/solidlsp/ls_utils.py:44-198](), [`test/solidlsp/test_text_utils.py:10-138]()

---

## 3. Pattern Matching and Globbing (`GlobMatcher`)

`GlobMatcher` provides filename and path pattern matching with support for file globbing conventions and brace expansions used when filtering file collections.

Sources: [`src/serena/util/text_utils.py:16-18](), [`src/serena/util/file_proxy.py:82-90]()

---

## 4. File Proxy Abstraction (`FileProxy` and `FileCollection`)

To decouple file operations from direct disk access (enabling external or virtual files, such as those from remote language backends or IDE plugins), Serena uses `FileProxy` and `FileCollection`.

```mermaid
title "File Abstraction and Filtering Architecture"
graph TD
    PF["ProjectFiles"] --> LFP["serena.util.file_proxy.LocalProjectFileProxy"]
    LFP --> FC["serena.util.file_proxy.FileCollection"]
    FC --> GM["serena.util.text_utils.GlobMatcher"]
    GM --> MCR["serena.util.text_utils.MultiFileContentReplacer"]
```
Sources: [`src/serena/util/file_proxy.py:15-105](), [`src/serena/util/text_utils.py:16-18]()

### Classes and Responsibilities
- **`FileProxy` (ABC)**: Abstract base class defining `get_contents()`, `get_relative_path()`, and `is_glob_supported()` [src/serena/util/file_proxy.py:15-29]().
- **`LocalProjectFileProxy`**: Concrete implementation reading local project files using the project's configured encoding [src/serena/util/file_proxy.py:42-57]().
- **`FileCollection`**: Wraps a list of `FileProxy` objects and provides `filter_glob()` to filter files via `GlobMatcher` instances [src/serena/util/file_proxy.py:59-104]().

Sources: [`src/serena/util/file_proxy.py:15-104]()

---

## 5. Content Replacement (`ContentReplacer` & `MultiFileContentReplacer`)

Content replacement utilities handle safe string and regex substitutions across single or multiple files, tracking occurrence identifiers and generating unified diffs.

- **`ContentReplacer`**: Manages search-and-replace transformations on text buffers.
- **`MultiFileContentReplacer`**: Coordinates edits across multiple `FileProxy` targets, assigning unique occurrence IDs to each match site and computing reliable diff previews prior to applying edits atomically via `write_file_atomic`.

Sources: [`src/serena/util/text_utils.py:6-18](), [`src/serena/util/file_system.py:22-61]()

---

# Page: Infrastructure and Development

# Infrastructure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.serena/memories/creating_pull_requests.md](.serena/memories/creating_pull_requests.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCKER.md](DOCKER.md)
- [Dockerfile](Dockerfile)
- [compose.yaml](compose.yaml)
- [docs/01-about/.gitignore](docs/01-about/.gitignore)
- [docs/autogen_docs.py](docs/autogen_docs.py)
- [resources/serena-video-placeholder.png](resources/serena-video-placeholder.png)

</details>



This page provides a high-level overview of Serena's development lifecycle, including the testing framework, containerization strategies, security model, documentation system, and contribution workflows. Serena is built with a focus on cross-platform reliability and support for a vast array of programming languages, necessitating a robust infrastructure.

## Testing Infrastructure

Serena employs a comprehensive testing suite powered by `pytest` to ensure the reliability of its semantic tools across different languages and operating systems. The infrastructure is designed to handle the complexity of starting and managing real language server processes.

*   **LSP Fixtures**: The test suite uses specialized fixtures like `language_server` and `project_context` (defined in `test/conftest.py`) to manage the lifecycle of `SolidLanguageServer` instances [test/conftest.py:165-195](). These fixtures often use `module` scope to minimize the overhead of restarting language servers between individual tests.
*   **Test Resource Repos**: For each supported language, Serena maintains a "test_repo" containing sample code with known semantic structures [test/conftest.py:61-64](). These are used to verify tools like `FindSymbolTool`, `FindReferencingSymbolsTool`, and `ReplaceSymbolBodyTool`.
*   **CI Workflow**: The GitHub Actions `pytest.yml` workflow executes the test suite on Ubuntu, Windows, and macOS [.github/workflows/pytest.yml:80-81](). It handles the installation of various language runtimes, ensuring every test lands in a specific marker-based batch (e.g., `jvm`, `native`, `niche`) to prevent race conditions during parallel execution [.github/workflows/pytest.yml:4-12]().

For details, see [Testing Infrastructure](#8.1).

### Language Server Test Lifecycle
The following diagram illustrates how the testing infrastructure bridges the gap between Python test code and the external Language Server processes.

```mermaid
graph TD
    subgraph "PythonTestSpace"
        A["pytest.mark.parametrize"] -- "LanguageServerId" --> B["language_server_fixture"]
        B --> C["start_ls_context"]
        C --> D["SolidLanguageServer.create()"]
    end

    subgraph "ExternalProcessSpace"
        D -- "spawn" --> E["LanguageServerProcess"]
        E -- "JSON-RPC" --> F["LSPFileBuffer"]
    end

    subgraph "CodeEntities"
        D -- "ref" --> G["solidlsp/ls.py:SolidLanguageServer"]
        E -- "ref" --> H["solidlsp/ls_config.py:LanguageServerId"]
    end
```
Sources: [test/conftest.py:165-195](), [src/solidlsp/ls_config.py:90-181](), [.github/workflows/pytest.yml:4-86]()

## Docker Deployment

Serena provides a Docker-based deployment option to simplify environment management and enhance security through isolation.

*   **Containerization**: The `Dockerfile` is based on `python:3.11-slim` and pre-installs essential runtimes like Node.js and Rust with `rust-analyzer` [Dockerfile:2-52](). It also includes `uv` for fast Python package management [Dockerfile:42]().
*   **Configuration**: When running in Docker, certain settings are automatically adjusted via `sed` during image build, such as disabling the `gui_log_window` and setting the `web_dashboard_listen_address` to `0.0.0.0` to allow external access [Dockerfile:66-68]().
*   **Volume Mounting**: Users must mount their projects and configuration directories as volumes (e.g., to `/workspaces/serena/config`) to persist data and project settings across container restarts [DOCKER.md:127-136]().

For details, see [Docker Deployment](#8.2).

Sources: [Dockerfile:1-77](), [DOCKER.md:1-40](), [compose.yaml:1-20]()

## Security Considerations

Serena's security model is built around trust boundaries between the local environment, the LLM agent, and the codebase being analyzed.

*   **Trust Assumptions**: Serena assumes a "local-first" trust model. However, risks arise when agents use tools like shell execution or modify files.
*   **Sandboxing**: Docker is the recommended method for sandboxing Serena to mitigate risks from arbitrary code execution or unauthorized file modifications by providing an isolated container environment [DOCKER.md:7-13]().
*   **Path Validation**: Tools that interact with the file system are designed to respect project boundaries and ignore patterns defined in `.gitignore` or `project.yml` via ignore specifications and path confinement checks.

For details, see [Security Considerations](#8.3).

Sources: [DOCKER.md:7-13](), [README.md:17-25]()

## Contributing Guide

Serena welcomes contributions ranging from new language server integrations to documentation improvements.

*   **Development Setup**: The project uses `uv` for dependency management. Contributors can set up their environment using `uv venv -p 3.13` and `uv sync --extra dev` [CONTRIBUTING.md:29-35]().
*   **Poe Tasks**: Common tasks like formatting and type-checking are managed via `poe` tasks defined in the environment [CONTRIBUTING.md:47-50]().
*   **Version Management**: Custom scripts automate the process of updating versions across configuration files and changelogs.

For details, see [Contributing Guide](#8.4).

### Contribution Flow to Code Entity Mapping
This diagram maps the natural language contribution steps to the specific files and tools used in the Serena repository.

```mermaid
graph LR
    subgraph "ContributionSteps"
        Step1["SetupEnvironment"] --> Step2["AddLSSupport"]
        Step2 --> Step3["RunTests"]
        Step3 --> Step4["BumpVersion"]
    end

    subgraph "CodeEntitySpace"
        Step1 -- "uses" --> CE1["pyproject.toml"]
        Step2 -- "implements" --> CE2["src/solidlsp/ls_config.py:LanguageServerId"]
        Step3 -- "runs" --> CE3["test/conftest.py"]
        Step4 -- "executes" --> CE4["scripts/bump_version.py"]
    end
```
Sources: [CONTRIBUTING.md:29-50](), [src/solidlsp/ls_config.py:90-181]()

## Documentation Site, Scripts and Evaluation

Serena maintains a comprehensive documentation structure alongside utility scripts for maintenance and evaluation.

*   **Documentation Site**: The `docs/` directory contains documentation sources built using Jekyll and automated tools such as `docs/autogen_docs.py` [docs/autogen_docs.py:1-149]() to generate API references and tool lists. CI workflows handle building and deploying pages [.github/workflows/docs.yaml:1-65]().
*   **Scripts and Utilities**: The `scripts/` directory houses maintenance utilities, prompt factory generators, news JSON builders, and profiling tools.
*   **Evaluation**: Evaluation documents and harness templates measure agent accuracy and tool effectiveness.

For details, see [Documentation Site, Scripts and Evaluation](#8.5).

Sources: [docs/autogen_docs.py:1-150](), [.github/workflows/docs.yaml:1-65]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/01-about/020_programming-languages.md](docs/01-about/020_programming-languages.md)
- [src/solidlsp/ls_config.py](src/solidlsp/ls_config.py)
- [test/conftest.py](test/conftest.py)
- [test/resources/repos/go/test_repo/containment_sample.go](test/resources/repos/go/test_repo/containment_sample.go)
- [test/resources/repos/typescript/test_repo/symbol_body.ts](test/resources/repos/typescript/test_repo/symbol_body.ts)
- [test/serena/__snapshots__/test_symbol_editing.ambr](test/serena/__snapshots__/test_symbol_editing.ambr)
- [test/serena/test_symbol_editing.py](test/serena/test_symbol_editing.py)
- [test/solidlsp/clojure/__init__.py](test/solidlsp/clojure/__init__.py)
- [test/solidlsp/clojure/test_clojure_basic.py](test/solidlsp/clojure/test_clojure_basic.py)
- [test/solidlsp/go/test_go_basic.py](test/solidlsp/go/test_go_basic.py)
- [test/solidlsp/java/test_java_basic.py](test/solidlsp/java/test_java_basic.py)
- [test/solidlsp/php/test_php_basic.py](test/solidlsp/php/test_php_basic.py)
- [test/solidlsp/python/test_python_basic.py](test/solidlsp/python/test_python_basic.py)
- [test/solidlsp/python/test_retrieval_with_ignored_dirs.py](test/solidlsp/python/test_retrieval_with_ignored_dirs.py)
- [test/solidlsp/rust/test_rust_basic.py](test/solidlsp/rust/test_rust_basic.py)
- [test/solidlsp/test_ls_common.py](test/solidlsp/test_ls_common.py)
- [test/solidlsp/typescript/test_typescript_basic.py](test/solidlsp/typescript/test_typescript_basic.py)

</details>



The testing infrastructure of Serena provides robust, cross-platform, and multi-language verification for semantic code tools, agent core logic, and language server integrations. It leverages `pytest` as the primary test runner and utilizes a comprehensive suite of fixtures, resource repositories, and marker-batched CI pipelines to maintain high reliability across over 40 programming language integrations.

---

## Core Fixtures and Patterns

Serena defines its shared test fixtures and environment hooks in `test/conftest.py`. These fixtures abstract away the overhead of starting and stopping language server processes and maintaining clean project states.

### Language Server Management and Fixtures
To optimize test execution time, language server fixtures are managed carefully across test scopes:
*   **`language_server`**: A parameterized fixture that provisions and starts a `SolidLanguageServer` instance for a specified `LanguageServerId` [test/solidlsp/clojure/test_clojure_basic.py:16-17]().
*   **`project_with_ls`**: Initializes a complete `Project` wrapper around a test repository, attaching an active language server instance ready for high-level agent tools.
*   **`start_ls_context`**: A context manager that invokes `SolidLanguageServer.create()` with a `LanguageServerConfig`, parses `.gitignore` rules via `GitignoreParser`, and manages the server lifecycle [test/conftest.py:116-167]().
*   **`resources_dir`**: Resolves the root directory containing test assets (`test/resources`) [test/conftest.py:72-76]().

### Logging Restoration (`_restore_root_logging`)
An important autouse fixture, `_restore_root_logging`, runs around every test to capture and clean up process-wide logging changes introduced by CLI invocations [test/conftest.py:41-70](). Because Serena's CLI reconfigures root loggers, tests executing click runners can leak stderr handlers into pytest's captured streams, causing `ValueError: I/O operation on closed file`. This fixture saves and restores root handlers to keep test output clean [test/conftest.py:42-70]().

### Resource Repositories and Aliases
Each language integration points to a dedicated test repository under `test/resources/repos/<language>/test_repo/` [test/conftest.py:102-104](). Alternative backends or language variants use `_LANGUAGE_REPO_ALIASES` to share core test repositories (e.g., mapping `LanguageServerId.CPP_CCLS` to `LanguageServerId.CPP`) [test/conftest.py:83-96]().

```mermaid
graph TD
    subgraph "Pytest_Execution"
        TC["test_basic_definition"]
        PARAM["pytest.mark.parametrize('language_server')"]
    end

    subgraph "conftest.py_Fixtures"
        LS_FIX["language_server"]
        PROJ_FIX["project_with_ls"]
        LS_CTX["start_ls_context"]
    end

    subgraph "SolidLSP_Framework"
        SLS_CREATE["SolidLanguageServer.create()"]
        LS_CFG["LanguageServerConfig"]
        PROC["LanguageServerProcess"]
    end

    TC --> PARAM
    PARAM --> PROJ_FIX
    PROJ_FIX --> LS_FIX
    LS_FIX --> LS_CTX
    LS_CTX --> SLS_CREATE
    SLS_CREATE --> LS_CFG
    SLS_CREATE --> PROC
    PROC -->|Spawn| BIN["LS_Binary_(pyright,_gopls,_etc)"]
```
Sources: [test/conftest.py:102-167](), [test/solidlsp/clojure/test_clojure_basic.py:16-17]()

---

## Utility Functions and Snapshot Testing

### Identifier Position Resolution
Semantic tests frequently require exact line and character offsets. Functions like `find_identifier_position` inspect source files dynamically to locate identifiers rather than relying on hardcoded line numbers, protecting tests against upstream code formatting shifts [test/solidlsp/typescript/test_typescript_basic.py:88-89]().

### Snapshot Testing with Syrupy
For complex structural code edits (such as `ReplaceSymbolBodyTool` or symbol deletions), Serena uses snapshot testing via the `syrupy` plugin [test/serena/test_symbol_editing.py:2-4]().
*   **`CodeDiff`**: Computes code differences using `difflib.SequenceMatcher`, offering line-level access to insertions, deletions, and replacements [test/serena/test_symbol_editing.py:47-105]().
*   **`EditingTest`**: An abstract base class that establishes isolated temporary working copies for destructive code editing tests [test/serena/test_symbol_editing.py:179-182]().
*   **Snapshots**: Serialized expected outputs are stored in `.ambr` snapshot files for automated regression matching [test/serena/__snapshots__/test_symbol_editing.ambr:1-60]().

Sources: [test/serena/test_symbol_editing.py:2-192](), [test/serena/__snapshots__/test_symbol_editing.ambr:1-60]()

---

## Multi-Language Test Suites

Serena maintains extensive test suites across language ecosystems, verifying language server basics (definition, references, completion, document symbols, workspace symbols, and hover) as seen in modules like `test_clojure_basic.py`, `test_php_basic.py`, and `test_typescript_basic.py` [test/solidlsp/clojure/test_clojure_basic.py:15-100](), [test/solidlsp/php/test_php_basic.py:39-120](), [test/solidlsp/typescript/test_typescript_basic.py:13-110]().

| Test Module | Focus Area | Key Verifications |
| :--- | :--- | :--- |
| `test_clojure_basic.py` | Clojure / clojure-lsp | `greet` definition lookup, cross-file references in `utils.clj`, namespace functions [test/solidlsp/clojure/test_clojure_basic.py:17-108]() |
| `test_php_basic.py` | PHP / Intelephense / Phpactor | Multi-backend support (`_php_servers`), intra-file and cross-file definition lookup [test/solidlsp/php/test_php_basic.py:38-95]() |
| `test_typescript_basic.py` | TypeScript / tsserver | Symbol tree lookup, reference walking, implementation retrieval (`request_implementation`) [test/solidlsp/typescript/test_typescript_basic.py:13-108]() |

Sources: [test/solidlsp/clojure/test_clojure_basic.py:1-140](), [test/solidlsp/php/test_php_basic.py:1-128](), [test/solidlsp/typescript/test_typescript_basic.py:1-110]()

---

## Pytest CI Workflow and Matrix

The CI pipeline defined in `.github/workflows/pytest.yml` coordinates cross-platform execution across Ubuntu, Windows, and macOS [github/workflows/pytest.yml:57-88]().

### Parallel Marker-Based Batching
To prevent concurrency conflicts with shared on-disk resources and language server processes, tests are partitioned using `pytest` markers rather than in-process `-n` parallelism [github/workflows/pytest.yml:4-12]().
*   **`jvm`**: Java, C#, VB.NET, F#, Kotlin, Scala, Groovy, Clojure, BSL, Nextflow [github/workflows/pytest.yml:71]()
*   **`native`**: C++, Rust, Go, Zig, Pascal, Swift [github/workflows/pytest.yml:72]()
*   **`other-langs`**: Scripting languages, Ruby, PHP, Lua, Elixir, Erlang, Terraform, Ansible, etc. [github/workflows/pytest.yml:76]()
*   **`niche`**: Julia, R, Perl, Lean 4, Nix, OCaml (restricted to Ubuntu via matrix exclusion) [github/workflows/pytest.yml:79, 97-99]()
*   **`catch-all`**: Web technologies, Python core framework, and unassigned tests [github/workflows/pytest.yml:85-87]()

### Language to Runtime Mapping
The mapping between language requests and execution runtimes is coordinated via configuration definitions and CI setup steps.

```mermaid
graph LR
    subgraph "Test_Request_LanguageServerId"
        PY["LanguageServerId.PYTHON"]
        TS["LanguageServerId.TYPESCRIPT"]
        GO["LanguageServerId.GO"]
        CS["LanguageServerId.CSHARP"]
    end

    subgraph "Implementation_Code_Entity_Space"
        PY_LS["SolidLanguageServer.create(PYTHON)"]
        TS_LS["TypeScriptLanguageServer"]
        GO_LS["gopls"]
        CS_LS["Roslyn_Language_Server"]
    end

    subgraph "CI_Runtime_Workflow"
        UV["uv_sync"]
        NODE["setup-node_24.x"]
        GOPATH["setup-go_1.17+"]
        DOTNET["setup-dotnet"]
    end

    PY --> PY_LS
    TS --> TS_LS
    GO --> GO_LS
    CS --> CS_LS

    PY_LS --> UV
    TS_LS --> NODE
    GO_LS --> GOPATH
    CS_LS --> DOTNET
```
Sources: [src/solidlsp/ls_config.py:120-186](), [.github/workflows/pytest.yml:102-121]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [DOCKER.md](DOCKER.md)
- [Dockerfile](Dockerfile)
- [compose.yaml](compose.yaml)

</details>



Running Serena within a Docker container provides a sandboxed environment that isolates shell command execution and ensures consistent language server dependencies across different host operating systems [DOCKER.md:7-14](). This deployment strategy is recommended for security-conscious users to mitigate risks associated with the agent's file modification and shell tools [DOCKER.md:11]().

Sources: [DOCKER.md:7-14]()

## Docker Architecture

The Serena Docker environment is built on a `python:3.11-slim` base and includes pre-installed runtimes for Node.js and Rust to support various Language Servers [Dockerfile:2-52]().

### Image Composition and Layers

| Component | Version / Source | Purpose |
| :--- | :--- | :--- |
| **Base OS** | `python:3.11-slim` | Minimal Python environment [Dockerfile:2]() |
| **Node.js** | `v22.18.0` | Runtime for TypeScript/Vue/JS language servers [Dockerfile:29-36]() |
| **Rust** | `stable` | Support for `rust-analyzer` [Dockerfile:48-51]() |
| **Package Manager** | `uv` | Fast Python dependency management and venv handling [Dockerfile:42]() |
| **App Path** | `/workspaces/serena` | Primary working directory [Dockerfile:54]() |
| **Config Path** | `/workspaces/serena/config` | Configuration and log storage [Dockerfile:63]() |

Sources: [Dockerfile:2-63](), [DOCKER.md:7-14]()

### Container Initialization Flow

The following diagram bridges container build and initialization concepts to the specific build stages and configuration steps defined in `Dockerfile` and template resources.

**Serena Docker Build and Initialization Flow**
```mermaid
graph TD
    subgraph "Dockerfile Build Stages"
        A["Dockerfile"] --> B["InstallSystemDeps: apt-get curl, build-essential, git, wget, zip"]
        B --> C["InstallNode: nvm v0.40.3 node v22.18.0"]
        C --> D["InstallRust: rustup stable minimal, rust-analyzer"]
        D --> E["InstallUv: astral.sh/uv/install.sh"]
        E --> F["CopySource: COPY . /workspaces/serena/"]
    end

    subgraph "Configuration Override Stage"
        F --> G["CopyConfigTemplate: serena_config.template.yml"]
        G --> H["SedOverrideGui: gui_log_window: False"]
        H --> I["SedOverrideAddr: web_dashboard_listen_address: 0.0.0.0"]
        I --> J["SedOverrideLaunch: web_dashboard_open_on_launch: False"]
    end

    subgraph "Runtime Execution Stage"
        J --> K["UvVenvAndPip: uv venv && uv pip install"]
        K --> L["Entrypoint: source .venv/bin/activate"]
        L --> M["ServerCommand: serena-mcp-server"]
    end
```
Sources: [Dockerfile:9-77](), [DOCKER.md:25-34]()

## Configuration for Containerized Use

When running in Docker, certain default behaviors of Serena are modified via `sed` commands during the build process to ensure compatibility with headless environments [Dockerfile:65-68]().

### Key Configuration Overrides
*   **`gui_log_window: False`**: Disables the Tkinter-based log window which would fail in a container without an X server [Dockerfile:66]().
*   **`web_dashboard_listen_address: 0.0.0.0`**: Ensures the dashboard server binds to all interfaces, allowing it to be reached from the host machine [Dockerfile:67]().
*   **`web_dashboard_open_on_launch: False`**: Prevents the container from attempting to open a web browser locally [Dockerfile:68]().

Sources: [Dockerfile:65-68](), [DOCKER.md:28-34]()

### Volume Mounting
To persist settings and project data, users should mount local directories to the container [DOCKER.md:22-24]().

*   **Configuration**: Mount a local directory to `/workspaces/serena/config` to persist `serena_config.yml`, project registrations, and session logs [DOCKER.md:19-24]().
*   **Projects**: Projects must be mounted into the container to be accessible. It is recommended to mount them under `/workspace/` or as defined in `compose.yaml` [DOCKER.md:129-136](), [compose.yaml:4-7]().

Sources: [DOCKER.md:19-34](), [compose.yaml:4-7]()

## Deployment via Docker Compose

The `compose.yaml` file defines the primary `serena` service, allowing for easy orchestration of the MCP server and dashboard [compose.yaml:1-21]().

### Service Definition
The default command starts the MCP server using the SSE transport, which is suitable for web-based clients or remote connections [compose.yaml:17-18]().

```yaml
services:
  serena:
    image: serena:latest
    ports:
      - "127.0.0.1:${SERENA_PORT:-9121}:9121"          # MCP Server
      - "127.0.0.1:${SERENA_DASHBOARD_PORT:-24282}:24282" # Dashboard
    environment:
      - SERENA_DOCKER=1
    command:
      - "uv run --directory . serena-mcp-server --transport sse --port 9121 --host 0.0.0.0"
```
Sources: [compose.yaml:2-21](), [DOCKER.md:138-143]()

## Limitations and Considerations

### Project Activation
Because the container has its own isolated file system, projects outside of the defined volume mounts cannot be accessed [DOCKER.md:39-40](). When using project activation tools, the full path relative to the container (e.g., `/workspace/my-project`) must be used [DOCKER.md:41-43]().

### Language Support
The default image includes Node.js and Rust [Dockerfile:27-52](). Other languages (like Java or .NET) may require the container to download dependencies on the fly. Language servers that require explicit system-level global installations not covered by Serena's internal dependency management may not work without a custom Dockerfile [DOCKER.md:44-49]().

### Windows Line Endings
Files edited by Serena inside the container will use Unix line endings (LF). Windows users should ensure `git config core.autocrlf true` is set on the host to prevent mismatch issues [DOCKER.md:64-70]().

Sources: [DOCKER.md:39-70]()

## CI/CD: Docker Publishing Workflow

The `docker.yml` workflow automates the building and publishing of images to the GitHub Container Registry (`ghcr.io`) [.github/workflows/docker.yml:1-10]().

The following diagram bridges the workflow execution steps in `.github/workflows/docker.yml` to the concrete container registry artifacts and targets.

**Docker Publishing Pipeline**
```mermaid
graph LR
    Push["Trigger: push (main or tags)"] --> Checkout["actions/checkout@v4"]
    Checkout --> Buildx["docker/setup-buildx-action@v3"]
    Buildx --> Login["docker/login-action@v3 (ghcr.io)"]
    Login --> Meta["docker/metadata-action@v5"]
    Meta --> BuildPush["docker/build-push-action@v5"]
    
    subgraph "Registry Artifacts"
        BuildPush --> Latest["ghcr.io/oraios/serena:latest"]
        BuildPush --> Versioned["ghcr.io/oraios/serena:v*"]
    end
```
Sources: [.github/workflows/docker.yml:1-60]()

The workflow supports multi-platform builds for `linux/amd64` and `linux/arm64`, ensuring compatibility across Intel/AMD and Apple Silicon/ARM hardware [.github/workflows/docker.yml:53](). It utilizes GitHub Actions caching (`type=gha`) to speed up subsequent builds [.github/workflows/docker.yml:57-58]().

Sources: [.github/workflows/docker.yml:53-58]()

---

# Page: Security Considerations

# Security Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/01-about/070_privacy.md](docs/01-about/070_privacy.md)
- [docs/02-usage/070_security.md](docs/02-usage/070_security.md)
- [src/serena/util/file_system.py](src/serena/util/file_system.py)
- [src/serena/util/git.py](src/serena/util/git.py)
- [src/serena/util/inspection.py](src/serena/util/inspection.py)
- [src/serena/util/shell.py](src/serena/util/shell.py)
- [src/solidlsp/language_servers/devsense_php_language_server.py](src/solidlsp/language_servers/devsense_php_language_server.py)
- [test/serena/test_code_editor_atomic_writes.py](test/serena/test_code_editor_atomic_writes.py)
- [test/serena/test_path_confinement.py](test/serena/test_path_confinement.py)
- [test/serena/util/test_file_system.py](test/serena/util/test_file_system.py)
- [test/solidlsp/php/test_devsense_php_language_server.py](test/solidlsp/php/test_devsense_php_language_server.py)

</details>



Serena is a powerful coding agent toolkit capable of autonomous file modification, shell command execution, and language server orchestration. This page details Serena's security architecture, trust assumptions, path confinement policies, atomic file operations, cache safety, network exposure controls, and privacy guarantees.

## 1. Trust Model and Assumptions

Serena operates under a "Trusted Environment" model [docs/02-usage/070_security.md:7-14](). The architecture assumes that the surrounding execution environment and its inputs are controlled and trusted by the operator:
*   **Local Machine:** The host operating system, filesystem permissions, and environment variables are trusted [docs/02-usage/070_security.md:9]() [src/serena/config/serena_config.py:63-65]().
*   **MCP Client:** The LLM client (e.g., Claude Desktop, Cursor) transmitting instructions is trusted to act according to user intent [docs/02-usage/070_security.md:10]().
*   **Repository:** The codebase being analyzed or modified is trusted [docs/02-usage/070_security.md:11]().
*   **User Configuration:** Global (`serena_config.yml`) and project-level (`project.yml`) configurations are trusted [docs/02-usage/070_security.md:12]().
*   **Package Managers:** Tooling like `npm`, `pip`, and `uv` used to acquire language server runtimes is trusted [docs/02-usage/070_security.md:13-14]().

Because coding agents inherently require general capabilities like file editing and shell execution, **sandboxing (e.g., via Docker) is the only complete mechanism** to restrict unintended side effects [docs/02-usage/070_security.md:15-27]().

Sources: [docs/02-usage/070_security.md:7-27](), [src/serena/config/serena_config.py:63-76]()

---

## 2. Trusted Projects and Path Patterns

Introduced to gate repository-supplied capabilities, **Trusted Projects** determine whether a repository may influence Serena beyond static code analysis [docs/02-usage/070_security.md:51-69](). 

### Trust Gating Mechanism
A project's root path is matched against `trusted_project_path_patterns` specified in the global configuration (`SerenaConfig`) [src/serena/config/serena_config.py:321-325](). When a repository is untrusted, specific repository-supplied behaviors are disabled, such as executing startup shell commands defined in `project.yml` or honoring custom language server dependency registries [docs/02-usage/070_security.md:58-68]().

### Functionality Boundary vs. Containment Boundary
Untrusted projects are **not** sandboxed or isolated [docs/02-usage/070_security.md:70-84](). Once an agent interacts with an untrusted project, the full tool surface remains active (files can be modified and commands can be executed). Trust patterns merely prevent automatic execution vectors upon initial project loading [docs/02-usage/070_security.md:75-83]().

```mermaid
graph TD
    A["Project.load"] --> B{"Matches trusted_project_path_patterns?"}
    B -- "Yes" --> C["Enable Project Startup Commands & Custom LS Registries"]
    B -- "No" --> D["Disable Repository-Supplied Initialization Vectors"]
    
    subgraph "Trust Gating: src/serena/project.py"
    A
    B
    end
    
    subgraph "Configuration: src/serena/config/serena_config.py"
    C
    D
    end
```
Sources: [docs/02-usage/070_security.md:51-86](), [src/serena/config/serena_config.py:321-325]()

---

## 3. Path Confinement and Symlink Policy

Serena enforces strict path confinement to ensure that file operations (`ReadFileTool`, `CreateTextFileTool`, `FsApi`, and editing APIs) do not escape the active project root [test/serena/test_path_confinement.py:102-105]().

*   **Traversal Prevention:** Paths containing `..` segments or resolving outside the project root are intercepted and rejected with a `ValueError` [test/serena/test_path_confinement.py:105-160]().
*   **Symlink Policy:** Symlinks contained within the project that point to external targets outside the project root are blocked from being read, written, or traversed in untrusted or strict contexts [test/serena/test_path_confinement.py:105-160](). Directory traversals (`scan_directory`) ignore links pointing outside the project boundaries [src/serena/util/file_system.py:112-161]().

Sources: [test/serena/test_path_confinement.py:1-160](), [src/serena/util/file_system.py:112-161]()

---

## 4. File Operation Security: Atomic Writes

To prevent file corruption caused by crashes, out-of-memory kills, or disk-full errors during writes, Serena implements atomic file persistence via `write_file_atomic` [src/serena/util/file_system.py:22-34]().

### Implementation of `write_file_atomic`
1.  **Temporary File Creation:** Content is written to a temporary file created via `tempfile.mkstemp` inside the destination file's actual directory [src/serena/util/file_system.py:40-45]().
2.  **Permission Restoration:** Because `mkstemp` sets restrictive `0600` permissions, `os.chmod` restores the existing file mode (or defaults to `0666` modified by process umask) [src/serena/util/file_system.py:49-53]().
3.  **Atomic Swap & Retry:** The temporary file is swapped into place using `os.replace` [src/serena/util/file_system.py:54](). On Windows, `_replace_with_retry` catches transient `PermissionError` sharing violations caused by concurrent readers and retries up to 10 times [src/serena/util/file_system.py:73-88]().

```mermaid
graph TD
    A["write_file_atomic"] --> B["os.realpath & target_dir"]
    B --> C["tempfile.mkstemp"]
    C --> D["f.write(content)"]
    D --> E["os.chmod (Restore Permissions)"]
    E --> F["_replace_with_retry"]
    F --> G["os.replace (Atomic Swap)"]
    
    subgraph "File System Utility: src/serena/util/file_system.py"
    A
    C
    E
    F
    G
    end
```
Sources: [src/serena/util/file_system.py:22-88](), [test/serena/util/test_file_system.py:14-101]()

---

## 5. Cache Safety and Safe Loading

Serena caches parsed symbol information and language server indexes to accelerate startup times. Caches are stored using serialization mechanisms that guard against arbitrary object execution. When restoring persisted states, Serena validates versioning headers and ensures that deserialization does not execute untrusted bytecode [src/solidlsp/language_servers/].

Sources: [src/serena/util/file_system.py:22-61]()

---

## 6. Shell Tools and REPL Interface Risks

### Shell Tool Exposure
`ExecuteShellCommandTool` allows executing arbitrary shell scripts in the project directory [src/serena/util/shell.py:18-44](). When exposed to an LLM, this carries inherent risk, which should be mitigated via environment sandboxing [docs/02-usage/070_security.md:15-27]().

### REPL Interface Limitations
With the **REPL interface**, the agent submits Python statements executed by Serena rather than invoking isolated tool functions [docs/02-usage/070_security.md:87-91](). 
*   Tool-level restrictions (such as excluding specific file-writing tools) **do not** constrain code executed inside the REPL [docs/02-usage/070_security.md:94-102]().
*   The REPL's `included_apis`/`excluded_apis` configuration guides agent behavior but cannot prevent determined code execution from invoking lower-level Python primitives [docs/02-usage/070_security.md:98-105]().

Sources: [docs/02-usage/070_security.md:87-108](), [src/serena/util/shell.py:18-44]()

---

## 7. Network Exposure and Services

Serena launches several local network services depending on configuration and mode:

| Service | Protocol | Default Port | Security Controls |
| :--- | :--- | :--- | :--- |
| **MCP Server** | SSE / HTTP | `9121` | Binds to localhost (`127.0.0.1`) by default [docs/02-usage/070_security.md:118-119]() |
| **Dashboard** | HTTP | `24282` | Restricted via `web_dashboard_trusted_hosts` and local binding |
| **Project Server** | HTTP | Dynamic | Used for cross-project symbol queries; localhost-only |
| **JetBrains Plugin** | HTTP | Dynamic | IDE communication over loopback interface |

By default, all network services bind exclusively to localhost (`127.0.0.1`), ensuring safety when operating on single-user workstations [docs/02-usage/070_security.md:118-119](). They must not be exposed to untrusted networks [docs/02-usage/070_security.md:35]().

Sources: [docs/02-usage/070_security.md:110-119]()

---

## 8. Privacy and Usage Reporting

Serena respects user privacy: **no personal data or source code from projects is transmitted to external servers** [docs/01-about/070_privacy.md:4-6](). 

Anonymous telemetry collected on startup includes:
*   Serena version, operating system, agent interface, and language backend [docs/01-about/070_privacy.md:7-15]().
*   Dashboard and context enablement flags [docs/01-about/070_privacy.md:13-15]().

Users can opt out entirely by setting the environment variable `SERENA_USAGE_REPORTING=false` [docs/01-about/070_privacy.md:18]().

Sources: [docs/01-about/070_privacy.md:1-18]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/create-release.yml](.github/workflows/create-release.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.serena/memories/adding_new_language_support_guide.md](.serena/memories/adding_new_language_support_guide.md)
- [.serena/memories/creating_pull_requests.md](.serena/memories/creating_pull_requests.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README-dev.md](README-dev.md)
- [docs/01-about/.gitignore](docs/01-about/.gitignore)
- [docs/autogen_docs.py](docs/autogen_docs.py)
- [resources/serena-video-placeholder.png](resources/serena-video-placeholder.png)
- [scripts/bump_version.py](scripts/bump_version.py)
- [src/solidlsp/language_servers/erlang_language_server.py](src/solidlsp/language_servers/erlang_language_server.py)
- [src/solidlsp/ls_exceptions.py](src/solidlsp/ls_exceptions.py)
- [src/solidlsp/ls_process.py](src/solidlsp/ls_process.py)
- [src/solidlsp/ls_request.py](src/solidlsp/ls_request.py)
- [src/solidlsp/util/subprocess_util.py](src/solidlsp/util/subprocess_util.py)
- [test/resources/repos/powershell/test_repo/PowerShellEditorServices.json](test/resources/repos/powershell/test_repo/PowerShellEditorServices.json)
- [test/resources/repos/powershell/test_repo/main.ps1](test/resources/repos/powershell/test_repo/main.ps1)
- [test/resources/repos/powershell/test_repo/utils.ps1](test/resources/repos/powershell/test_repo/utils.ps1)
- [test/solidlsp/erlang/test_erlang_symbol_names.py](test/solidlsp/erlang/test_erlang_symbol_names.py)
- [test/solidlsp/powershell/__init__.py](test/solidlsp/powershell/__init__.py)
- [test/solidlsp/powershell/test_powershell_basic.py](test/solidlsp/powershell/test_powershell_basic.py)
- [test/solidlsp/test_content_modified_retry.py](test/solidlsp/test_content_modified_retry.py)
- [test/solidlsp/test_pdeathsig.py](test/solidlsp/test_pdeathsig.py)
- [test/solidlsp/test_process_group_cleanup.py](test/solidlsp/test_process_group_cleanup.py)
- [test/solidlsp/test_stdio_send_failure.py](test/solidlsp/test_stdio_send_failure.py)
- [test/solidlsp/test_stdio_stderr_logging.py](test/solidlsp/test_stdio_stderr_logging.py)

</details>



This page outlines the technical requirements, environment setup, and development workflows for contributing to the Serena codebase. Contributions are welcomed for isolated additions that extend Serena along existing paths (such as adding support for a new language server), small bug fixes, and documentation improvements [CONTRIBUTING.md:5-10]().

---

## Python Environment Setup

Serena uses `uv` for robust dependency management and Python environment isolation [CONTRIBUTING.md:68-76]().

1. **Virtual Environment**: Create a Python 3.13 virtual environment using `uv venv -p 3.13` [CONTRIBUTING.md:72-72]().
2. **Activation**:
   * On Linux/macOS/Git Bash: `source .venv/bin/activate` [CONTRIBUTING.md:74-74]().
   * On Windows (CMD/PowerShell): `.venv\Scripts\activate.bat` [CONTRIBUTING.md:75-75]().
3. **Dependencies**: Install the package with development extras via `uv sync --extra dev` [CONTRIBUTING.md:76-76]().
4. **Local Tool Installation**: To register Serena locally as an executable tool for testing, run `uv tool install --reinstall -p 3.13 .` [CONTRIBUTING.md:83-84]().

Development tasks are orchestrated via `poe` (Poe the Poet):
* `poe format`: Executes code auto-formatters [CONTRIBUTING.md:89-91]().
* `poe type-check`: Executes static type analysis [CONTRIBUTING.md:92-92]().

Sources: [CONTRIBUTING.md:68-92](), [README-dev.md:3-6]()

---

## Adding Support for a New Language Server

Adding support for a new programming language requires extending the `solidlsp` library by implementing a concrete `SolidLanguageServer` subclass [.serena/memories/adding_new_language_support_guide.md:7-10]().

### 1. The DependencyProvider Pattern
Every language server handles its runtime binaries via the `DependencyProvider` pattern, which isolates binary installation and launch command construction [.serena/memories/adding_new_language_support_guide.md:21-25]().

| Base Class | Target Use Case | Reference Implementation |
| :--- | :--- | :--- |
| `LanguageServerDependencyProviderUvx` | PyPI-distributed language servers executed via `uvx` | `PyrightServer` [.serena/memories/adding_new_language_support_guide.md:39-43]() |
| `LanguageServerDependencyProviderBaseCommand` | Executables constructed from a configurable base command | Standard command pattern [.serena/memories/adding_new_language_support_guide.md:45-50]() |
| `LanguageServerDependencyProviderSinglePath` | Single core binary or archive (e.g., JAR or compiled tool) | `TypeScriptLanguageServer`, `ErlangLanguageServer` [.serena/memories/adding_new_language_support_guide.md:52-57]() |
| `LanguageServerDependencyProvider` | Complex multi-dependency or platform-custom setups | `EclipseJDTLS` [.serena/memories/adding_new_language_support_guide.md:59-61]() |

### 2. Implementation Steps
1. **Server Class**: Create a new module under `src/solidlsp/language_servers/` (e.g., `erlang_language_server.py`) defining your `SolidLanguageServer` subclass [.serena/memories/adding_new_language_support_guide.md:17-19](), [src/solidlsp/language_servers/erlang_language_server.py:61-62]().
2. **Dependency Management**: Implement `_create_dependency_provider()` returning an inner `DependencyProvider` class instance that targets `self._ls_resources_dir` [.serena/memories/adding_new_language_support_guide.md:27-35](), [src/solidlsp/language_servers/erlang_language_server.py:145-146]().
3. **Checksum Database**: Use `DownloadedDependency` combined with `DownloadedDependencyHashDatabase` to manage download URLs and verify cryptographic hashes in `src/solidlsp/resources/downloaded_dependency_hashes.json` [.serena/memories/adding_new_language_support_guide.md:76-86]().
4. **Initialization Parameters**: Override `_create_base_initialize_params()` to supply language-specific `capabilities` or `initializationOptions` without modifying core initialization keys [.serena/memories/adding_new_language_support_guide.md:114-120]().

### Language Server Initialization and Dependency Resolution

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User configures or activates Project with Language X"]
    end

    subgraph "Code Entity Space"
        LS_Factory["SolidLanguageServer.create()"]
        LS_Subclass["ErlangLanguageServer"]
        Dep_Prov["ErlangLanguageServer.DependencyProvider"]
        Hash_DB["DownloadedDependencyHashDatabase"]
        Bin_Dir["ls_resources_dir"]
        Init_Builder["InitializeParamsBuilder"]
        Proc["LanguageServerProcess"]

        User --> LS_Factory
        LS_Factory -- "instantiates" --> LS_Subclass
        LS_Subclass -- "calls" --> Dep_Prov
        Dep_Prov -- "queries checksums" --> Hash_DB
        Dep_Prov -- "downloads archive to" --> Bin_Dir
        LS_Subclass -- "builds params via" --> Init_Builder
        LS_Subclass -- "launches via" --> Proc
    end
```

Sources: [.serena/memories/adding_new_language_support_guide.md:15-123](), [src/solidlsp/language_servers/erlang_language_server.py:61-147]()

---

## Testing Infrastructure and Test Suites

Contributions must be accompanied by comprehensive unit and integration tests.

1. **Test Repository**: Create a minimal valid project structure under `test/resources/repos/<language>/test_repo/` [.serena/memories/adding_new_language_support_guide.md:11-12]().
2. **Test Suite**: Write pytest test modules (e.g., `test/solidlsp/erlang/test_erlang_symbol_names.py`) leveraging pytest fixtures like `language_server` to verify symbol resolution, text editing, and document symbols.
3. **Subprocess & Safety Utilities**: Always use `subprocess_run` from `solidlsp.util.subprocess_util` for executing external processes rather than raw `subprocess.run` [.serena/memories/adding_new_language_support_guide.md:63-65](), [src/solidlsp/util/subprocess_util.py:38-40](). Avoid `assert` statements for runtime checks; raise explicit exceptions like `SolidLSPException` or `RuntimeError` [.serena/memories/adding_new_language_support_guide.md:66-66](), [src/solidlsp/ls_exceptions.py:9-10]().

Sources: [.serena/memories/adding_new_language_support_guide.md:11-14](), [src/solidlsp/util/subprocess_util.py:27-64](), [src/solidlsp/ls_exceptions.py:9-21]()

---

## Documentation Autogeneration

Serena incorporates automated scripts to generate API documentation and tool reference summaries.

* **API Documentation**: The script `docs/autogen_docs.py` defines `make_rst()` which traverses the package tree (`src/serena`), writing Sphinx/RST index and module templates [docs/autogen_docs.py:53-57]().
* **Tool Reference**: `autogen_tool_list()` automatically inspects `ToolRegistry` and outputs tool manifests (`01-about/035_tools.md`) reflecting the current capabilities exposed by Serena's tool and REPL interfaces [docs/autogen_docs.py:149-152]().

Sources: [docs/autogen_docs.py:53-152]()

---

## Pull Request Process and Contribution Guidelines

Before submitting a pull request, ensure adherence to the project standards:
* **Scope**: Keep pull requests focused on a single logical change or issue [CONTRIBUTING.md:50-53]().
* **Changelog**: Document all user-facing changes, features, and bug fixes in `CHANGELOG.md` under the appropriate category section [CONTRIBUTING.md:55-57]().
* **Licensing & CLA**: Serena is multi-licensed (application code under GPL-3.0-or-later, SolidLSP under MIT) [CONTRIBUTING.md:26-29](). All contributors must accept the Contributor License Agreement (CLA) via the CLA assistant bot on their first PR [CONTRIBUTING.md:31-38](). Include the appropriate SPDX identifier (`# SPDX-License-Identifier: GPL-3.0-or-later` or `# SPDX-License-Identifier: MIT`) in all new source files [CONTRIBUTING.md:46-48]().
* **Submission Limit**: Contributors are limited to a maximum of 3 simultaneously open pull requests [CONTRIBUTING.md:65-66]().

Sources: [CONTRIBUTING.md:26-66]()

---

## Version Bumping and Release Workflows

Version management and releases are fully automated via the `scripts/bump_version.py` utility and GitHub Actions workflows [scripts/bump_version.py:37-41](), [.github/workflows/publish.yml:1-3]().

### Version Bumping Script
The script supports `release` and `dev` subcommands requiring a clean git working directory [scripts/bump_version.py:54-56](), [scripts/bump_version.py:88-90]()):
* **`release current`**: Bumps the version reserved by the current `.dev` version in `pyproject.toml` and `src/serena/__init__.py`, updates `CHANGELOG.md`, creates a git commit, and tags the release [scripts/bump_version.py:45-70](), [README-dev.md:11-22](). It then automatically increments the patch version and appends `.dev0` for the next development iteration [scripts/bump_version.py:71-75]().
* **`dev <version_part>`**: Bumps the development snapshot version (`major`, `minor`, or `patch`) without touching the changelog or creating a release tag [scripts/bump_version.py:77-87]().

### Release and Publishing Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        Dev["Developer runs bump_version.py release current"]
    end

    subgraph "Code Entity Space"
        Script["scripts/bump_version.py"]
        PyProject["pyproject.toml"]
        Init["src/serena/__init__.py"]
        Changelog["CHANGELOG.md"]
        GitTag["git tag vX.Y.Z"]
        GH_Workflow[".github/workflows/create-release.yml"]
        Pub_Workflow[".github/workflows/publish.yml"]
        PyPI["PyPI (serena-agent)"]

        Dev --> Script
        Script -- "updates" --> PyProject
        Script -- "updates" --> Init
        Script -- "updates" --> Changelog
        Script -- "creates" --> GitTag
        GitTag -- "triggers" --> GH_Workflow
        GH_Workflow -- "creates draft release" --> Pub_Workflow
        Pub_Workflow -- "uv build & uv publish" --> PyPI
    end
```

Sources: [scripts/bump_version.py:37-166](), [README-dev.md:8-36](), [.github/workflows/publish.yml:1-30]()

---

# Page: Documentation Site, Scripts and Evaluation

# Documentation Site, Scripts and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/01-about/030_serena-in-action.md](docs/01-about/030_serena-in-action.md)
- [docs/04-evaluation/000_evaluation-intro.md](docs/04-evaluation/000_evaluation-intro.md)
- [docs/04-evaluation/030_results/000_evaluation-results.md](docs/04-evaluation/030_results/000_evaluation-results.md)
- [docs/04-evaluation/030_results/010_cc_on_tianshou.md](docs/04-evaluation/030_results/010_cc_on_tianshou.md)
- [docs/04-evaluation/030_results/020_codex_on_jbplugin.md](docs/04-evaluation/030_results/020_codex_on_jbplugin.md)
- [docs/04-evaluation/030_results/030_copilot_cli_on_ente.md](docs/04-evaluation/030_results/030_copilot_cli_on_ente.md)
- [docs/04-evaluation/030_results/040_glm_on_tianshou.md](docs/04-evaluation/030_results/040_glm_on_tianshou.md)
- [docs/04-evaluation/030_results/050_junie_plugin_on_tianshou.md](docs/04-evaluation/030_results/050_junie_plugin_on_tianshou.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/create_toc.py](docs/create_toc.py)
- [docs/index.md](docs/index.md)
- [news/20260414.html](news/20260414.html)
- [news/20260427.html](news/20260427.html)
- [news/20260512.html](news/20260512.html)
- [news/20260716.html](news/20260716.html)
- [resources/serena-logo-dark-mode.svg](resources/serena-logo-dark-mode.svg)
- [resources/serena-logo.svg](resources/serena-logo.svg)
- [scripts/profile_tool_call.py](scripts/profile_tool_call.py)

</details>



## Purpose and Scope
This page covers the infrastructure supporting Serena's public documentation, utility scripts, news release snippets, and evaluation framework. It details the Jupyter Book / Sphinx documentation site configuration (`docs/`), automated table-of-contents generation (`docs/create_toc.py`), development profiling utilities (`scripts/profile_tool_call.py`), news HTML snippets (`news/`), and the agent-driven evaluation methodology (`docs/04-evaluation/`).

Sources: `[docs/_config.yml:1-126]`, `[docs/create_toc.py:1-10]`, `[scripts/profile_tool_call.py:1-55]`, `[docs/04-evaluation/000_evaluation-intro.md:1-48]`

---

## 1. Documentation Site Architecture & Build System

Serena uses **Jupyter Book** (backed by Sphinx) to compile its markdown and notebook documentation into a static HTML site. The site configuration and build automation are housed entirely within the `docs/` directory.

### Jupyter Book Configuration (`_config.yml`)
The core build parameters, MyST parser extensions, and theme options are defined in `[docs/_config.yml:1-126]()`. Key configuration aspects include:
- **Exclusions:** Excludes build caches, Jupyter checkpoints, and generation scripts like `[docs/_config.yml:15-15]()` (`autogen_docs.py`, `create_toc.py`).
- **Markdown (MyST) Extensions:** Enables advanced rendering elements such as `amsmath`, `colon_fence`, `dollarmath`, `linkify`, `substitution`, `tasklist`, and `html_admonition` `[docs/_config.yml:35-49]()`.
- **Sphinx Integration:** Configures extensions (`sphinx.ext.autodoc`, `sphinx.ext.viewcode`, `sphinx_toolbox.more_autodoc.sourcelink`) and maps the master documentation document to `[docs/_config.yml:105-105]()` (`01-about/000_evaluation-results.md`).

### Table of Contents Automation (`create_toc.py`)
To prevent manual synchronization of the Jekyll/Jupyter Book navigation structure, Serena provides `[docs/create_toc.py:1-9]()`. This script wraps the Jupyter Book CLI to dynamically scan the `docs/` directory and generate `_toc.yml`:
```python
folder = Path(__file__).parent
toc_file = folder / "_toc.yml"
cmd = f"jupyter-book toc from-project docs -e .rst -e .md -e .ipynb >{toc_file}"
os.system(cmd)
```

```mermaid
graph TD
    sub5["Documentation Pipeline"]
    sub5 -->|Runs| ScriptDoc[("create_toc.py")]
    ScriptDoc -->|Scans| DirDocs["docs/ Directory"]
    DirDocs -->|Generates| TocYml["docs/_toc.yml"]
    TocYml -->|Loaded By| JBConfig["_config.yml"]
    JBConfig -->|Builds| HTMLSite["Static HTML Book"]

    sub5 -.->|"Sources: docs/create_toc.py:1-10, docs/_config.yml:1-126"| CitationsDoc[ ]
```
Sources: `[docs/_config.yml:1-126]`, `[docs/create_toc.py:1-10]`, `[docs/.gitignore:1-5]`

---

## 2. Utility Scripts (`scripts/`)

The `scripts/` directory contains administrative and development utilities, notably for performance profiling, environment initialization, and prompt factory generation.

### Profiling Tool Calls (`profile_tool_call.py`)
To measure performance bottlenecks during semantic symbol lookups or edits, developers use `[scripts/profile_tool_call.py:1-54]()`. This script provisions an isolated `SerenaAgent` instance, connects to a project path, and executes a targeted tool call inside a profiler context:
- **Profilers Supported:** Supports hierarchical profiling via `pyinstrument` or deterministic runtime profiling via `cProfile` (saving to `tool_call.pstat`) `[scripts/profile_tool_call.py:21-25]()`.
- **Target Execution:** Invokes `FindSymbolTool` directly on the agent's main thread to measure symbol resolution overhead `[scripts/profile_tool_call.py:38-43]()`:
```python
def tool_call():
    with LogTime("Tool call"):
        result = agent.get_tool(FindSymbolTool).apply(name_path="DQN")
    log.info("Tool result:\n%s", result)
```

```mermaid
graph TD
    sub1["Profiling Infrastructure"]
    sub1 -->|Initializes| SerenaCfg["SerenaConfig"]
    SerenaCfg -->|Instantiates| AgentCore["SerenaAgent"]
    AgentCore -->|Executes| TargetTool["FindSymbolTool.apply()"]
    TargetTool -->|Measures| ProfilerEngine["cProfile or pyinstrument"]
    ProfilerEngine -->|Outputs| StatDump["tool_call.pstat"]

    sub1 -.->|"Sources: scripts/profile_tool_call.py:1-55"| CitationsProf[ ]
```
Sources: `[scripts/profile_tool_call.py:1-55]`

---

## 3. News System and Feed Build (`news/`)

Serena maintains a collection of HTML news snippets in the `news/` directory, reflecting releases, architectural updates, and evaluation milestones.

### News Snippet Structure
Each release snippet is a standalone HTML partial injected into the documentation dashboard and news feed. Notable recent entries include:
- `[news/20260716.html:1-45]()`: Details v1.6.0 updates, including the Extended Memory System (`mem:<name>` cross-references), `trusted_project_path_patterns`, and new language backends (GDScript, CUE, QML, LaTeX).
- `[news/20260512.html:1-41]()`: Details v1.3.0 diagnostics additions (`find_declaration`, `get_diagnostics_for_symbol`) and mode configuration changes.
- `[news/20260427.html:1-27]()`: Details v1.2.0 interactive debugging through the Serena JetBrains plugin.
- `[news/20260414.html:1-15]()`: Introduces the agent-driven evaluation report.

Sources: `[news/20260716.html:1-45]`, `[news/20260512.html:1-42]`, `[news/20260427.html:1-27]`, `[news/20260414.html:1-15]`

---

## 4. Evaluation Framework and Reports (`docs/04-evaluation/`)

Serena features a systematic evaluation framework where LLM coding agents independently assess the utility of Serena's semantic tools against traditional built-in text operations `[docs/04-evaluation/000_evaluation-intro.md:1-47]()`.

### Methodology and Approach
Rather than relying on synthetic benchmarks, the evaluation methodology gives participating agents (Claude Code, Codex, Copilot CLI, Junie) an open-ended task prompt across five core areas:
1. **Navigation:** Symbol structure overviews vs raw grep searches.
2. **Small Edits:** Method-level body replacements vs line patches.
3. **Large Edits:** Whole-symbol mutations.
4. **Cross-file Refactoring:** Atomic renames and file moves updating imports across multiple files `[docs/04-evaluation/030_results/030_copilot_cli_on_ente.md:33-33]()`.
5. **Workflow Effects:** Token economy, payload size, and prerequisite steps.

Every finding is strictly classified into three categories:
- **(a) Serena adds capability:** Operations impossible or highly error-prone with raw text tools.
- **(b) Serena applies but offers no improvement:** Equal functional outcome with higher payload costs (e.g., small 1-3 line modifications where resending an entire symbol body is inefficient).
- **(c) Outside Serena's scope:** Text-first tasks, free-text documentation reads, and config editing where built-ins remain superior.

```mermaid
graph TD
    sub2["Evaluation Framework"]
    sub2 -->|Prompt Given To| CodingAgent["Coding Agent (Claude Code / Codex / Junie)"]
    CodingAgent -->|Compares Toolsets| TaskExecution["Side-by-Side Execution"]
    TaskExecution -->|Records Metrics| MetricCollection["Payloads, Call Counts, Steps"]
    MetricCollection -->|Classifies Result| ResultClassification["Added Capability / Neutral / Out of Scope"]
    ResultClassification -->|Generates Report| ReportMarkdown["docs/04-evaluation/030_results/"]

    sub2 -.->|"Sources: docs/04-evaluation/000_evaluation-intro.md:1-48, docs/04-evaluation/030_results/030_copilot_cli_on_ente.md:1-89"| CitationsEval[ ]
```
Sources: `[docs/04-evaluation/000_evaluation-intro.md:1-48]`, `[docs/04-evaluation/030_results/030_copilot_cli_on_ente.md:1-89]`, `[docs/01-about/030_serena-in-action.md:1-25]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/memories/repl.md](.serena/memories/repl.md)
- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [server.json](server.json)
- [src/serena/__init__.py](src/serena/__init__.py)
- [src/serena/agent.py](src/serena/agent.py)
- [src/serena/cli.py](src/serena/cli.py)
- [src/serena/code_editor.py](src/serena/code_editor.py)
- [src/serena/config/serena_config.py](src/serena/config/serena_config.py)
- [src/serena/ls_manager.py](src/serena/ls_manager.py)
- [src/serena/project.py](src/serena/project.py)
- [src/serena/repl/facade.py](src/serena/repl/facade.py)
- [src/serena/repl/repl.py](src/serena/repl/repl.py)
- [src/serena/repl/representable.py](src/serena/repl/representable.py)
- [src/serena/resources/project.template.yml](src/serena/resources/project.template.yml)
- [src/serena/resources/serena_config.template.yml](src/serena/resources/serena_config.template.yml)
- [src/serena/session.py](src/serena/session.py)
- [src/serena/symbol.py](src/serena/symbol.py)
- [src/serena/tools/__init__.py](src/serena/tools/__init__.py)
- [src/serena/tools/cmd_tools.py](src/serena/tools/cmd_tools.py)
- [src/serena/tools/file_tools.py](src/serena/tools/file_tools.py)
- [src/serena/tools/jetbrains_tools.py](src/serena/tools/jetbrains_tools.py)
- [src/serena/tools/memory_tools.py](src/serena/tools/memory_tools.py)
- [src/serena/tools/repl_tools.py](src/serena/tools/repl_tools.py)
- [src/serena/tools/symbol_tools.py](src/serena/tools/symbol_tools.py)
- [src/serena/tools/tools_base.py](src/serena/tools/tools_base.py)
- [src/solidlsp/ls.py](src/solidlsp/ls.py)
- [src/solidlsp/ls_types.py](src/solidlsp/ls_types.py)
- [src/solidlsp/lsp_protocol_handler/lsp_constants.py](src/solidlsp/lsp_protocol_handler/lsp_constants.py)
- [src/solidlsp/util/cache.py](src/solidlsp/util/cache.py)
- [src/solidlsp/util/pickle_util.py](src/solidlsp/util/pickle_util.py)
- [test/serena/config/test_serena_config.py](test/serena/config/test_serena_config.py)
- [test/serena/test_ls_file_sync.py](test/serena/test_ls_file_sync.py)
- [test/serena/test_serena_agent.py](test/serena/test_serena_agent.py)
- [test/serena/test_symbol.py](test/serena/test_symbol.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Serena repository (`https://github.com/oraios/serena`). It serves as an architectural and technical reference mapping natural language concepts to their exact code implementations, data structures, and classes.

Sources: [pyproject.toml:1-103]()

---

## Core Domain Concepts

### SerenaAgent
The central coordinator managing the lifecycle of the active project, maintaining the `ToolRegistry`, and generating LLM system prompts. It bridges MCP requests and code intelligence backends.
*   **Implementation**: `SerenaAgent` class in [src/serena/agent.py:281-282]().
*   **Key Methods**: `activate_project()`, `get_system_prompt()` [src/serena/agent.py:381-382]().

Sources: [src/serena/agent.py:281-382]()

### Project
A logical grouping of source code, configuration, and state. Defined by a `project.yml` file under `.serena/`.
*   **Implementation**: `Project` class in [src/serena/project.py:32-33]().
*   **Configuration**: `ProjectConfig` dataclass in [src/serena/config/serena_config.py:382-383]().

Sources: [src/serena/project.py:32-33](), [src/serena/config/serena_config.py:382-383]()

### ToolRegistry
A singleton registry managing all available `Tool` classes via subclass iteration.
*   **Implementation**: `ToolRegistry` class in [src/serena/tools/registry.py:18-19]().

Sources: [src/serena/tools/registry.py:18-19]()

### Context and Mode
Hierarchical configuration layers determining agent behavior and active toolsets.
*   **Context**: High-level environment definition (e.g. `ide`, `claude-code`, `chatgpt`) in [src/serena/config/context_mode.py:21-22]().
*   **Mode**: Behavioral constraints (e.g. `planning`, `editing`, `interactive`) in [src/serena/config/context_mode.py:84-85]().

Sources: [src/serena/config/context_mode.py:21-85]()

---

## Technical Mapping: Architecture to Code

The following diagram bridges natural language system names to their concrete code entities.

**System Component Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLMClients"]
        B["CodeIntelligence"]
        C["FileSystem"]
    end

    subgraph "CodeEntitySpace"
        A -->|"JSONRPC"| D["SerenaMCPFactory"]
        D --> E["SerenaAgent"]
        E --> F["ToolRegistry"]
        E --> G["LanguageServerManager"]
        G --> H["SolidLanguageServer"]
        H --> I["LSPFileBuffer"]
        E --> J["Project"]
        J --> K["GitignoreParser"]
    end

    D["[src/serena/mcp.py:144]()"]
    E["[src/serena/agent.py:281]()"]
    F["[src/serena/tools/registry.py:18]()"]
    G["[src/serena/ls_manager.py:28]()"]
    H["[src/solidlsp/ls.py:365]()"]
    I["[src/solidlsp/ls.py:90]()"]
    J["[src/serena/project.py:32]()"]
    K["[src/serena/util/file_system.py:22]()"]
```
Sources: [src/serena/agent.py:281-282](), [src/serena/mcp.py:144-145](), [src/solidlsp/ls.py:90-91](), [src/serena/project.py:32-33]()

---

## Glossary Terms & Jargon Reference

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent Drift** | Phenomenon where an LLM agent deviates from its intended task or prompt constraints over long execution horizons. | [src/serena/agent.py:281-382]() |
| **Agent Interface** | The communication modality (`TOOLS` or `REPL`) through which the LLM interacts with Serena. | [src/serena/config/serena_config.py:137-166]() |
| **Context** | High-level environment descriptor configuring defaults for clients and workflows. | [src/serena/config/context_mode.py:21-22]() |
| **Hook** | Utility commands (`serena-hooks`) for workflow automation, auto-approval, and guard rails. | [src/serena/hooks.py:1-50]() |
| **MCP** | Model Context Protocol, standardizing client-server tool communication. | [src/serena/mcp.py:1-50]() |
| **Memory** | Persistent markdown-based project knowledge stored under `.serena/memories`. | [src/serena/memories/memory_manager.py:36-37]() |
| **Mode** | Granular behavioral and permission profile restricting or enabling agent capabilities. | [src/serena/config/context_mode.py:84-85]() |
| **Name Path** | Hierarchical symbol path within a file (e.g. `MyClass/my_method[0]`). | [src/serena/symbol.py:28-144]() |
| **Occurrence ID** | Identifier used by `MultiFileContentReplacer` to track distinct search-and-replace occurrences. | [src/serena/util/text_utils.py:1-100]() |
| **OLB** | Object/Language Backend wrapper providing specialized indexing or integration semantics. | [src/serena/language_backend.py:1-100]() |
| **REPL Facade** | Structured API scope exposed inside the `serena_repl` execution environment (`lsp_api`, `fs_api`, etc.). | [src/serena/repl/facade.py:59-65]() |
| **SolidLSP** | Independent LSP abstraction library supporting 40+ language servers. | [src/solidlsp/ls.py:1-40]() |
| **Superset Language** | Framework languages wrapping others (e.g. Vue/Svelte/Angular incorporating TypeScript/HTML). | [src/serena/util/inspection.py:37-40]() |
| **Symbol Info Budget** | Token or character limit governing symbol detail retrieval size in tool answers. | [src/serena/project.py:32-70]() |
| **Tool Marker** | Mixin classes (`ToolMarkerCanEdit`, `ToolMarkerSymbolicRead`) classifying tool capabilities. | [src/serena/tools/tools_base.py:71-110]() |
| **Trusted Project** | Security classification allowing execution of project-local plugins and untrusted binaries. | [src/serena/config/serena_config.py:1-50]() |

Sources: [src/serena/config/serena_config.py:137-166](), [src/serena/config/context_mode.py:21-85](), [src/serena/symbol.py:28-144](), [src/solidlsp/ls.py:1-40]()

---

## Data Flow: REPL Facade & Execution

The following diagram illustrates how the `SerenaReplTool` delegates commands through the `Facade` and API modules.

**REPL Execution Flow**
```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Tool as "SerenaReplTool"
    participant Repl as "SerenaRepl"
    participant Facade as "Facade"
    participant API as "EditApi / LspApi"

    LLM->>Tool: apply(code)
    Tool->>Repl: execute(code)
    Repl->>Facade: dispatch(method)
    Facade->>API: call_method()
    API-->>Facade: Result Object
    Facade-->>Repl: Representable
    Repl-->>Tool: Rendered Output String
    Tool-->>LLM: JSON-RPC Result
```
Sources: [src/serena/tools/repl_tools.py:1-65](), [src/serena/repl/repl.py:1-100](), [src/serena/repl/facade.py:50-80]()

---

## Specialized Implementation Concepts

### LSPFileBuffer
Maintains in-memory state of open files, tracking version increments and generating `didOpen` / `didChange` notifications.
*   **Implementation**: `LSPFileBuffer` class in [src/solidlsp/ls.py:95-100]().
*   **Lifecycle**: Manages reference counting (`ref_count`) and content hashing (`_content_hash`) [src/solidlsp/ls.py:106-125]().

Sources: [src/solidlsp/ls.py:95-125]()

### NamePathMatcher
Matches symbol name path expressions against file-local symbol hierarchies, supporting wildcards and overloads.
*   **Implementation**: `NamePathMatcher` in [src/serena/symbol.py:145-155]().

Sources: [src/serena/symbol.py:145-190]()

### ToolMarker Hierarchy
Tagging base classes used by `ToolRegistry` to enforce access control (e.g. editing permission or active project requirement).
*   **Implementation**: `ToolMarker`, `ToolMarkerCanEdit`, `ToolMarkerSymbolicRead`, `ToolMarkerOptional` in [src/serena/tools/tools_base.py:71-110]().

Sources: [src/serena/tools/tools_base.py:71-110]()