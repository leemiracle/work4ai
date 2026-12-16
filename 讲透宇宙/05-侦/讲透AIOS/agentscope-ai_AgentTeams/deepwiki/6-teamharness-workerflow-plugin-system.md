<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/AgentTeams · page 6 TeamHarness & WorkerFlow Plugin System · fetched 2026-11-16 -->

# TeamHarness & WorkerFlow Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/README.md](plugins/README.md)
- [plugins/cli/pyproject.toml](plugins/cli/pyproject.toml)
- [plugins/cli/src/agentteams_cli/__init__.py](plugins/cli/src/agentteams_cli/__init__.py)
- [plugins/cli/src/agentteams_cli/config_store.py](plugins/cli/src/agentteams_cli/config_store.py)
- [plugins/cli/src/agentteams_cli/main.py](plugins/cli/src/agentteams_cli/main.py)
- [plugins/cli/src/agentteams_cli/plugin_manager.py](plugins/cli/src/agentteams_cli/plugin_manager.py)
- [plugins/schemas/plugin.schema.json](plugins/schemas/plugin.schema.json)
- [plugins/scripts/package-plugin.rb](plugins/scripts/package-plugin.rb)
- [plugins/scripts/validate-plugin.rb](plugins/scripts/validate-plugin.rb)
- [plugins/teamharness/adapters/qwenpaw/scripts/validate-qwenpaw-plugin.rb](plugins/teamharness/adapters/qwenpaw/scripts/validate-qwenpaw-plugin.rb)
- [plugins/teamharness/loongsuite/agents.d/teamharness.json](plugins/teamharness/loongsuite/agents.d/teamharness.json)
- [plugins/teamharness/plugin.yaml](plugins/teamharness/plugin.yaml)
- [plugins/teamharness/prompts/agent/leader.md](plugins/teamharness/prompts/agent/leader.md)
- [plugins/teamharness/prompts/agent/remote-member.md](plugins/teamharness/prompts/agent/remote-member.md)
- [plugins/tests/cli/test_agentteams_plugin_cli.py](plugins/tests/cli/test_agentteams_plugin_cli.py)

</details>



The purpose of this page is to provide a high-level overview of the TeamHarness and WorkerFlow plugin frameworks within AgentTeams. It outlines how runtime-neutral plugins define agent roles, skills, and Model Context Protocol (MCP) server integrations, bridging natural language workflows with concrete code entities. 

This is a parent page. For deep technical details, see the child pages:
- [Plugin Architecture & Skills](#6.1)
- [Runtime Adapters (QwenPaw & Claude Code)](#6.2)

---

## Overview

The **TeamHarness Plugin System** is a runtime-neutral framework designed to standardize agent behavior, skill sets, and communication protocols across different LLM runtimes (e.g., QwenPaw, Claude Code, and OpenClaw). It provides a unified schema for defining team roles, coordination skills, and Model Context Protocol (MCP) server integrations.

TeamHarness acts as a bridge between the high-level "Natural Language Space" of team coordination (how agents should talk and share files) and the "Code Entity Space" of specific runtime implementations. It ensures that whether an agent is running in a Python-based QwenPaw environment or a Node.js environment, it follows the same `plugin.yaml` specification [plugins/schemas/plugin.schema.json:1-19]() and utilizes core coordination skills [plugins/scripts/validate-plugin.rb:61-73]().

The system is managed locally via the `agentteams` CLI [plugins/cli/src/agentteams_cli/main.py:51-91](), which handles installation, updating, and uninstallation of plugin packages under the `.agentteams/` directory [plugins/cli/src/agentteams_cli/config_store.py:11-32]().

### Key Components

*   **`plugin.yaml`**: The central manifest defining metadata, versioning, skills, and MCP server configurations [plugins/schemas/plugin.schema.json:1-19]().
*   **Skill Roles**: Defines specific behaviors for different team positions such as `leader` [plugins/teamharness/prompts/agent/leader.md:1-40]() and `remote-member` [plugins/teamharness/prompts/agent/remote-member.md:1-33]().
*   **Skill System**: A collection of markdown-based instructions and scripts for communication, file-sharing, project-management, and task delegation [plugins/scripts/validate-plugin.rb:61-73]().
*   **Runtime Adapters**: Specialized packages that translate neutral TeamHarness assets into runtime-specific formats (e.g., the `qwenpaw` adapter) [plugins/scripts/validate-plugin.rb:89-94]().
*   **WorkerFlow**: A specialized plugin extending TeamHarness for high-concurrency worker orchestration, utilizing the same `plugin.yaml` structure but optimized for worker-specific runtimes [plugins/README.md:1-123]().

Sources: [plugins/schemas/plugin.schema.json:1-19](), [plugins/scripts/validate-plugin.rb:61-94](), [plugins/cli/src/agentteams_cli/main.py:51-91](), [plugins/cli/src/agentteams_cli/config_store.py:11-32](), [plugins/README.md:1-123](), [plugins/teamharness/prompts/agent/leader.md:1-40](), [plugins/teamharness/prompts/agent/remote-member.md:1-33]()

---

## System Information Flow

The following diagram illustrates how the TeamHarness configuration flows from the neutral manifest into a runtime-specific environment using the build and validation pipeline, bridging natural language assets to code execution entities.

### TeamHarness Adaptation Flow
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        N1["plugin.yaml"] --> N2["TEAMS.md"]
        N1 --> N3["leader.md"]
        N1 --> N4["worker.md"]
    end

    subgraph "Code-Entity-Space"
        C1["validate-plugin.rb"] --> C2["package-plugin.rb"]
        C2 --> C3["teamharness.tar.gz"]
        C4["agentteams_cli/main.py"] -->|"extracts"| C3
        C4 -->|"calls"| C5["scripts/install.sh"]
        C5 -->|"dispatches to"| C6["adapters/qwenpaw/plugin.py"]
    end
```
Sources: [plugins/scripts/package-plugin.rb:1-75](), [plugins/scripts/validate-plugin.rb:1-99](), [plugins/cli/src/agentteams_cli/main.py:13-50](), [plugins/README.md:83-99]()

---

## Plugin Architecture & Skills

TeamHarness organizes agent capabilities into modular "Skills." Each skill contains a `SKILL.md` file providing the LLM with operational constraints and tool usage instructions [plugins/scripts/validate-plugin.rb:70](). 

The `plugin.yaml` manifest is validated via `plugins/scripts/validate-plugin.rb` against the schema defined in `plugins/schemas/plugin.schema.json` [plugins/scripts/validate-plugin.rb:43-45](). Lifecycle management is handled by `agentteams_cli/plugin_manager.py` [plugins/cli/src/agentteams_cli/plugin_manager.py:1-185]().

For detailed information on plugin schema structures, skill roles (`leader`, `worker`, `manager`, `remote-member`), and bundled MCP server tools, see [Plugin Architecture & Skills](#6.1).

Sources: [plugins/cli/src/agentteams_cli/plugin_manager.py:1-185](), [plugins/scripts/validate-plugin.rb:43-73](), [plugins/schemas/plugin.schema.json:1-19]()

---

## Runtime Adapters

Because different agent runtimes have distinct plugin architectures, TeamHarness relies on adapter subsystems to translate neutral assets into runtime-native formats. The adapter scripts and configurations reside under `adapters/` in the plugin structure [plugins/README.md:83-88]().

For detailed instructions on packaging runtime-neutral plugins into QwenPaw (`plugin.json`, `plugin.py`, validation scripts) and Claude Code formats, see [Runtime Adapters (QwenPaw & Claude Code)](#6.2).

Sources: [plugins/README.md:83-88](), [plugins/tests/cli/test_agentteams_plugin_cli.py:81-100]()

---

## MCP Server Integration

TeamHarness and WorkerFlow bundle **Model Context Protocol (MCP)** servers to expose specialized tools (such as taskflow, roomflow, and messaging tools) via a standardized JSON-RPC interface [plugins/teamharness/mcp/server.py:28-36]() (referenced via manifest configurations [plugins/scripts/validate-plugin.rb:77-85]()).

### Tool Mapping Entity Diagram
```mermaid
classDiagram
    class CLI["agentteams_cli/main.py"] {
        +cmd_plugin_install()
        +cmd_plugin_list()
    }
    class Manifest["plugin.yaml"] {
        +metadata
        +mcp.servers
        +skills
        +adapters
    }
    class MCPServer["mcp/server.py"] {
        +health
        +message
        +roomflow
        +filesync
        +taskflow
    }
    class Lifecycle["scripts/install.sh"] {
        +install()
        +uninstall()
    }

    CLI --> Manifest : "validates via"
    Manifest --> MCPServer : "configures"
    Manifest --> Lifecycle : "triggers"
    Lifecycle --> Adapter["adapters/qwenpaw/plugin.py"] : "installs"
```
Sources: [plugins/cli/src/agentteams_cli/main.py:51-91](), [plugins/scripts/validate-plugin.rb:77-85](), [plugins/schemas/plugin.schema.json:1-19]()

---

