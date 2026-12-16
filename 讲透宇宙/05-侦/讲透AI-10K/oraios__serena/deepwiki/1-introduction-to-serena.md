<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · page 1 Introduction to Serena · fetched 2026-11-19 -->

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

